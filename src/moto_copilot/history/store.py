"""The rider's history store: saving uploads, rebuilding the user- pace table and reading it back
(SPEC-ING v1, DD-ING-5 to DD-ING-11).

A store is a folder that the caller names; there is no default location (DD-ING-8). It holds

    store.json             the trip list and the current pace version (`ledger`, DD-ING-4)
    gpx/<sha256>.gpx       the original bytes of every `pace` trip, named by their SHA-256
    rows/<user-NN>.json    {"format": "moto-history-rows/1", "pace_version", "derived_segments"}:
                           the public derived segment table each pace table was built from
    pace/<user-NN>.json    the pace table (`pace.create_pace_table`)
    store.lock             only while an update runs

`holdout` and `excluded` trips keep only their trip id, role and (when known) content hash: no
file of theirs is ever opened, hashed or stat-ed here, and they give no row (DD-ING-6, DD-ING-11).

Update (DD-ING-5 to DD-ING-7). `store.lock` is created exclusively first (it exists ->
`StoreBusy`, nothing written) and removed at the end, success or not. The batch is merged with
`ledger.plan_merge`; without an accepted upload nothing is written. Otherwise the public rows of
every `pace` trip are rebuilt with the default `IngestParams` (the stored bytes of the trips already
in the list, checked against their hash, and the new uploads), checked with the data contract and
built into a pace table in memory: `no_timed_segment` or `invalid_rows` refuses the update before
anything is written. Then, in this order: `gpx/` (exclusive creation; an existing file must hold the
same bytes), `rows/` (exclusive creation; an existing file of that version must hold the same
bytes), `pace/` (`pace.create_pace_table`, which numbers the version as the largest user- number in
`pace/` plus 1) and last `store.json` (a temporary file in the same folder, then `os.replace`).
`store.json` changes only in that last step, so a failure before it leaves the trip list and the
current version as they were. Files left by a failed update are neither deleted nor overwritten,
and nothing here repairs a store. A later successful update builds a larger version and makes the
store consistent again only in two cases: the failure was at the `os.replace` step, or it left no
file that has the next version's name and other bytes. After a failure at the pace step
(`rows/<user-NN>.json` written, `pace/<user-NN>.json` not), `current` still returns the earlier
table; a retry with the same files reuses the byte-identical rows and succeeds, while a different
batch gives `StoreInconsistent("rows")` and writes nothing. A partly written `gpx/`, `rows/` or
`pace/` file makes the updates or reads that use it fail closed. Those two situations (a different
batch after a failure at the pace step, and a partly written file) need the manual steps of SPEC-ING
CL-ING-5; the program does not carry them out.

Reading (`current`, DD-ING-7) fails closed: `store.lock` -> `StoreBusy`; a null version -> None;
otherwise the latest user- table in `pace/` (`pace.latest_user_pace_table`) must be the version in
`store.json`, its `trip_ids` must be the `pace` trips of the list, and the rows file of that version
must hold exactly those trips and pass the data contract; anything else -> `StoreInconsistent` and
no table at all.

Nothing is deleted or overwritten, apart from replacing `store.json` and removing `store.lock`.
Nothing here reads an environment variable, makes a network request or writes a log. Errors carry a
fixed message and a constant code, never a file name, path, hash, trip id, coordinate or time, and
no chained exception; `repr` holds counts only.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from ..contracts import validate_derived_segments, validate_pace_table
from ..ingest import build_rows, to_public
from ..pace import build_pace_table, create_pace_table, latest_user_pace_table, load_pace_table, timed_rows
from .ledger import MergeRefused, StoreFormatError, StoreState, dump_store, parse_store, plan_merge, seed_state
from .reading import REASONS, UploadRead, read_upload, trimmed_track

MIN_SEGMENTS = 30
"""The fewest timed segments a category needs for a speed (DESIGN.md §6.1, DELTA §3.3; provisional)."""

STORE_FILE = "store.json"
LOCK_FILE = "store.lock"
GPX_DIR = "gpx"
ROWS_DIR = "rows"
PACE_DIR = "pace"
SUBDIRS = (GPX_DIR, ROWS_DIR, PACE_DIR)
ROWS_FORMAT = "moto-history-rows/1"
ROWS_KEYS = ("format", "pace_version", "derived_segments")
RESERVED_FORMAT = "moto-reserved-hashes/1"

REFUSALS = ("no_timed_segment", "trip_id_exhausted", "invalid_rows")
"""The reasons of `UpdateRefused` (DD-ING-9)."""

SEED_REFUSALS = ("store_folder", "manifest", "role_status", "reserved_hashes", "pace_entries",
                 "pace_unreadable", "pace_duplicate")
"""The reasons of `SeedRefused` (DD-ING-11)."""

CHECKS = ("missing", "gpx", "rows", "pace_table", "version", "trip_ids")
"""The codes of `StoreInconsistent`: which check failed. A code names a check, never a value."""

_USER_VERSION_FILE = re.compile(r"(research|user)-([0-9]{2,})\.json")  # the pattern `pace` numbers by
_HEX64 = re.compile(r"[0-9a-fA-F]{64}")
_PACE = "pace"


# ================================================================ errors (DD-ING-9)

class StoreBusy(Exception):
    """`store.lock` exists: an update is running (or one ended without removing it)."""

    def __init__(self):
        super().__init__("the history store is being updated")

    def __repr__(self) -> str:
        return "StoreBusy()"


class StoreInconsistent(Exception):
    """The store's files do not agree with each other; no table is returned (fail closed)."""

    def __init__(self, check: str):
        if check not in CHECKS:
            raise ValueError("unknown store check")
        self.check = check
        super().__init__(f"the history store is not consistent (check: {check})")

    def __repr__(self) -> str:
        return f"StoreInconsistent(check={self.check!r})"


class UpdateRefused(Exception):
    """The update is cancelled before anything is written (DD-ING-6, DD-ING-5)."""

    def __init__(self, reason: str):
        if reason not in REFUSALS:
            raise ValueError("unknown update refusal")
        self.reason = reason
        super().__init__(f"the history store was not updated (reason: {reason})")

    def __repr__(self) -> str:
        return f"UpdateRefused(reason={self.reason!r})"


class SeedRefused(Exception):
    """`seed_store` refuses the whole run; the store folder is left as it was (DD-ING-11)."""

    def __init__(self, reason: str):
        if reason not in SEED_REFUSALS:
            raise ValueError("unknown seed refusal")
        self.reason = reason
        super().__init__(f"the history store was not seeded (reason: {reason})")

    def __repr__(self) -> str:
        return f"SeedRefused(reason={self.reason!r})"


def _io_error(action: str) -> OSError:
    return OSError(f"the history store could not be {action}")


# ================================================================ results

@dataclass(frozen=True, repr=False)
class UpdateResult:
    """Counts of one update and the verdict of every input by its position (DD-ING-9).

    `verdicts[i]` is `ledger.ACCEPTED`, a duplicate kind (`reserved`, `content`, `track`) or a reason
    code of `reading.REASONS`. `pace_version` is the new version, or None when nothing was added.
    """

    verdicts: tuple[str, ...]
    added: int
    skipped: int
    skipped_reserved: int
    unreadable: Mapping[str, int]
    pace_version: str | None

    def __repr__(self) -> str:
        unreadable = ", ".join(f"{reason}={self.unreadable[reason]}" for reason in REASONS)
        return (f"UpdateResult(inputs={len(self.verdicts)}, added={self.added}, skipped={self.skipped}, "
                f"skipped_reserved={self.skipped_reserved}, {unreadable}, "
                f"new_version={'yes' if self.pace_version else 'no'})")


@dataclass(frozen=True, repr=False)
class CurrentPace:
    """The current pace table: `header`, `categories` and the public `rows` it was built from."""

    header: dict
    categories: list
    rows: list

    def __repr__(self) -> str:
        return f"CurrentPace(trips={len(self.header.get('trip_ids', ()))}, categories={len(self.categories)}, rows={len(self.rows)})"


@dataclass(frozen=True)
class StoreStatus:
    """Counts only: trips per role and trips whose content hash is unknown."""

    pace: int
    holdout: int
    excluded: int
    unknown_hash: int


# ================================================================ small helpers

def _check_now(now) -> None:
    if not isinstance(now, dt.datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be a timezone-aware datetime")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_bytes(path: Path) -> bytes:
    with path.open("rb") as handle:
        return handle.read()


def _write_new(path: Path, data: bytes) -> None:
    """Create `path` exclusively and write `data`. An existing file is never touched."""
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


def _publish(path: Path, data: bytes, check: str) -> None:
    """Exclusive creation; an existing file must already hold exactly `data` (it is then kept)."""
    if path.exists():
        if _read_bytes(path) != data:
            raise StoreInconsistent(check)
        return
    _write_new(path, data)


def _strict_json(raw: bytes):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError("duplicate key")
            out[key] = value
        return out

    def constant(_name):
        raise ValueError("constant")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)


def _dump_rows(pace_version: str, rows: list[dict]) -> bytes:
    document = {"format": ROWS_FORMAT, "pace_version": pace_version, "derived_segments": rows}
    return (json.dumps(document, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


def _next_user_number(pace_dir: Path) -> int:
    """The number `pace.create_pace_table` gives the next user- version in `pace_dir`."""
    numbers = [int(match.group(2)) for match in
               (_USER_VERSION_FILE.fullmatch(name) for name in os.listdir(pace_dir))
               if match and match.group(1) == "user"]
    return max(numbers, default=0) + 1


def _require_empty_folder(directory: Path) -> None:
    try:
        exists, entries = directory.is_dir(), None
        if exists:
            entries = os.listdir(directory)
    except OSError:
        raise _io_error("read") from None
    if not exists:
        raise FileNotFoundError("the history store folder must exist")
    if entries:
        raise FileExistsError("the history store folder must be empty")


@dataclass(frozen=True)
class _Prepared:
    """Everything one update writes, computed before the first write."""

    pace_version: str
    pace_trip_ids: tuple[str, ...]
    rows: list
    rows_bytes: bytes
    new_gpx: tuple[tuple[str, bytes], ...]


# ================================================================ the store

class ProfileStore:
    """One history store folder (see the module text). Construct with `create` or `open`."""

    def __init__(self, directory: Path, *, _token: object = None):
        if _token is not _TOKEN:
            raise TypeError("use ProfileStore.create or ProfileStore.open")
        self._dir = directory

    def __repr__(self) -> str:
        return "ProfileStore()"

    # ---------------------------------------------------------------- opening
    @classmethod
    def create(cls, directory) -> "ProfileStore":
        """A new, empty store in `directory`, which must exist and be empty."""
        path = Path(directory)
        _require_empty_folder(path)
        try:
            for name in SUBDIRS:
                (path / name).mkdir()
            _write_new(path / STORE_FILE, dump_store(StoreState(None, ())))
        except OSError:
            raise _io_error("created") from None
        return cls(path, _token=_TOKEN)

    @classmethod
    def open(cls, directory) -> "ProfileStore":
        """An existing store. A `store.json` that breaks DD-ING-4 -> `StoreFormatError`."""
        path = Path(directory)
        if not (path / STORE_FILE).is_file():
            raise FileNotFoundError("the folder holds no history store")
        if not all((path / name).is_dir() for name in SUBDIRS):
            raise StoreInconsistent("missing")
        store = cls(path, _token=_TOKEN)
        store._read_state()
        return store

    # ---------------------------------------------------------------- reading
    def _read_state(self) -> StoreState:
        try:
            raw = _read_bytes(self._dir / STORE_FILE)
        except FileNotFoundError:
            raise StoreInconsistent("missing") from None
        except OSError:
            raise _io_error("read") from None
        try:
            return parse_store(raw)
        except StoreFormatError as error:
            raise StoreFormatError(error.rule) from None

    def _refuse_if_busy(self) -> None:
        if (self._dir / LOCK_FILE).exists():
            raise StoreBusy()

    def status(self) -> StoreStatus:
        """Trips per role and trips with an unknown content hash (counts only)."""
        self._refuse_if_busy()
        state = self._read_state()
        return StoreStatus(pace=state.count("pace"), holdout=state.count("holdout"),
                           excluded=state.count("excluded"),
                           unknown_hash=sum(1 for entry in state.trips if entry.content_sha256 is None))

    def current(self) -> CurrentPace | None:
        """The current pace table, or None before the first one (DD-ING-7). Fails closed."""
        self._refuse_if_busy()
        return self._current_of(self._read_state())

    def _current_of(self, state: StoreState) -> CurrentPace | None:
        version = state.pace_version
        if version is None:
            return None
        pace_ids = list(state.pace_trip_ids)
        try:
            latest = latest_user_pace_table(self._dir / PACE_DIR)
            if latest is None or latest.name != f"{version}.json":
                raise StoreInconsistent("version")
            header, categories = load_pace_table(latest)
        except StoreInconsistent:
            raise
        except (ValueError, KeyError, TypeError, OSError):
            raise StoreInconsistent("pace_table") from None
        if not isinstance(header, dict) or header.get("pace_version") != version:
            raise StoreInconsistent("version")
        if header.get("trip_ids") != sorted(pace_ids):
            raise StoreInconsistent("trip_ids")
        rows = self._read_rows(version)
        if {row.get("trip_id") for row in rows} != set(pace_ids):
            raise StoreInconsistent("trip_ids")
        try:
            violations = validate_pace_table(header, categories, rows)
        except (ValueError, KeyError, TypeError):
            raise StoreInconsistent("pace_table") from None
        if violations:
            raise StoreInconsistent("pace_table")
        return CurrentPace(header, list(categories), rows)

    def _read_rows(self, version: str) -> list[dict]:
        try:
            document = _strict_json(_read_bytes(self._dir / ROWS_DIR / f"{version}.json"))
        except (OSError, ValueError, RecursionError):
            raise StoreInconsistent("rows") from None
        if (not isinstance(document, dict) or set(document) != set(ROWS_KEYS)
                or document["format"] != ROWS_FORMAT or not isinstance(document["derived_segments"], list)):
            raise StoreInconsistent("rows")
        if document["pace_version"] != version:
            raise StoreInconsistent("version")
        rows = document["derived_segments"]
        if not all(isinstance(row, dict) for row in rows):
            raise StoreInconsistent("rows")
        try:
            violations = validate_derived_segments(rows, "public")
        except (ValueError, KeyError, TypeError):
            raise StoreInconsistent("rows") from None
        if violations or any(row.get("trip_role") != _PACE for row in rows):
            raise StoreInconsistent("rows")
        return rows

    def _stored_read(self, content_sha256: str) -> UploadRead:
        """The saved GPX of a `pace` trip, read again after checking its bytes against its hash."""
        try:
            data = _read_bytes(self._dir / GPX_DIR / f"{content_sha256}.gpx")
        except FileNotFoundError:
            raise StoreInconsistent("gpx") from None
        except OSError:
            raise _io_error("read") from None
        if _sha256(data) != content_sha256:
            raise StoreInconsistent("gpx")
        read = read_upload(data)
        if not read.readable:
            raise StoreInconsistent("gpx")
        return read

    def tracks(self, trip_ids: Iterable[str]) -> dict:
        """`trip_id` -> every point of the cleaned and trimmed track (DD-ING-10, `reading.trimmed_track`).

        Only trips of the current pace table are accepted; any other trip id (a holdout or excluded
        trip included) refuses the whole request with `ValueError`.
        """
        if isinstance(trip_ids, (str, bytes)):
            raise TypeError("trip_ids must be a collection of trip ids")
        wanted = list(trip_ids)
        self._refuse_if_busy()
        state = self._read_state()
        current = self._current_of(state)
        allowed = set(current.header["trip_ids"]) if current is not None else set()
        if not all(isinstance(trip_id, str) and trip_id in allowed for trip_id in wanted):
            raise ValueError("a requested trip is not a trip of the current pace table")
        by_id = {entry.trip_id: entry for entry in state.trips}
        return {trip_id: trimmed_track(self._stored_read(by_id[trip_id].content_sha256).points)
                for trip_id in dict.fromkeys(wanted)}

    # ---------------------------------------------------------------- updating
    def update(self, datas: Sequence[bytes], *, now: dt.datetime) -> UpdateResult:
        """Merge one batch of uploaded files and rebuild the pace table (DD-ING-5 to DD-ING-7)."""
        _check_now(now)
        if isinstance(datas, (bytes, bytearray, str)):
            raise TypeError("datas must be a sequence of uploads")
        datas = list(datas)
        if not all(isinstance(data, (bytes, bytearray)) for data in datas):
            raise TypeError("every upload must be given as bytes")
        with self._lock():
            state = self._read_state()
            reads = [read_upload(bytes(data)) for data in datas]
            try:
                plan = plan_merge(state, reads)
            except MergeRefused:
                raise UpdateRefused("trip_id_exhausted") from None
            result = dict(verdicts=plan.verdicts, added=plan.n_added, skipped=plan.skipped,
                          skipped_reserved=plan.skipped_reserved, unreadable=plan.unreadable)
            if not plan.added:
                return UpdateResult(**result, pace_version=None)
            fresh = {trip_id: (bytes(datas[index]), reads[index])
                     for index, trip_id in enumerate(plan.trip_ids) if trip_id is not None}
            version = self._commit(plan.state, fresh, now)
        return UpdateResult(**result, pace_version=version)

    def _lock(self):
        return _Lock(self._dir / LOCK_FILE)

    def _commit(self, state: StoreState, fresh: Mapping[str, tuple[bytes, UploadRead]], now: dt.datetime) -> str:
        """Write the files of one update in the order of DD-ING-7 and return the new version."""
        prepared = self._prepare(state, fresh, now)
        try:
            for name, data in prepared.new_gpx:
                _publish(self._dir / GPX_DIR / name, data, "gpx")
            _publish(self._dir / ROWS_DIR / f"{prepared.pace_version}.json", prepared.rows_bytes, "rows")
        except OSError:
            raise _io_error("written") from None
        try:
            _, header, _ = create_pace_table(self._dir / PACE_DIR, prepared.rows, list(prepared.pace_trip_ids),
                                             kind="user", min_segments=MIN_SEGMENTS, built_at=now)
        except FileExistsError:
            raise StoreInconsistent("version") from None
        except OSError:
            raise _io_error("written") from None
        except ValueError:
            raise UpdateRefused("invalid_rows") from None
        if header["pace_version"] != prepared.pace_version:
            raise StoreInconsistent("version")
        self._replace_store_file(dump_store(StoreState(prepared.pace_version, state.trips)))
        return prepared.pace_version

    def _prepare(self, state: StoreState, fresh: Mapping[str, tuple[bytes, UploadRead]],
                 now: dt.datetime) -> _Prepared:
        """The rows of every `pace` trip, the checks of DD-ING-6 and the files to write. Writes nothing."""
        pace_ids = state.pace_trip_ids
        by_id = {entry.trip_id: entry for entry in state.trips}
        reads = {trip_id: (fresh[trip_id][1] if trip_id in fresh else self._stored_read(by_id[trip_id].content_sha256))
                 for trip_id in pace_ids}
        rows = _rows_for(reads)
        try:
            number = _next_user_number(self._dir / PACE_DIR)
        except OSError:
            raise _io_error("read") from None
        version = f"user-{number:02d}"
        _check_buildable(rows, pace_ids, version, now)
        rows_bytes = _dump_rows(version, rows)
        rows_path = self._dir / ROWS_DIR / f"{version}.json"
        new_gpx = tuple((f"{by_id[trip_id].content_sha256}.gpx", fresh[trip_id][0]) for trip_id in pace_ids
                        if trip_id in fresh)
        try:
            if (self._dir / PACE_DIR / f"{version}.json").exists():
                raise StoreInconsistent("version")
            if rows_path.exists() and _read_bytes(rows_path) != rows_bytes:
                raise StoreInconsistent("rows")
            for name, data in new_gpx:
                target = self._dir / GPX_DIR / name
                if target.exists() and _read_bytes(target) != data:
                    raise StoreInconsistent("gpx")
        except OSError:
            raise _io_error("read") from None
        return _Prepared(version, pace_ids, rows, rows_bytes, new_gpx)

    def _replace_store_file(self, data: bytes) -> None:
        """Write the new `store.json` to a temporary file in the same folder, then `os.replace`."""
        try:
            handle, temporary = tempfile.mkstemp(prefix="store.json.", suffix=".tmp", dir=self._dir)
            with os.fdopen(handle, "wb") as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            os.replace(temporary, self._dir / STORE_FILE)
        except OSError:
            raise _io_error("written") from None


_TOKEN = object()


class _Lock:
    """`store.lock`, created exclusively on entry (exists -> `StoreBusy`) and removed on exit."""

    def __init__(self, path: Path):
        self._path = path

    def __enter__(self):
        try:
            os.close(os.open(self._path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except FileExistsError:
            raise StoreBusy() from None
        except OSError:
            raise _io_error("locked") from None
        return self

    def __exit__(self, *exc) -> bool:
        try:
            os.remove(self._path)
        except OSError:
            if exc[0] is None:
                raise _io_error("unlocked") from None
        return False


# ================================================================ rows and the pace table in memory

def _rows_for(reads: Mapping[str, UploadRead]) -> list[dict]:
    """The public rows of the given `pace` trips in `trip_id` order, with the default `IngestParams`."""
    rows: list[dict] = []
    for trip_id in sorted(reads):
        private, _ = build_rows(list(reads[trip_id].points), trip_id=trip_id, trip_role=_PACE, route_id=None)
        if not private:
            raise UpdateRefused("invalid_rows")
        rows += to_public(private)
    return rows


def _check_buildable(rows: list[dict], pace_trip_ids: Sequence[str], pace_version: str, now: dt.datetime) -> None:
    """Refuse (`UpdateRefused`) unless the rows pass the data contract and give a pace table (DD-ING-6)."""
    if validate_derived_segments(rows, "public"):
        raise UpdateRefused("invalid_rows")
    try:
        timed = timed_rows(rows, list(pace_trip_ids))
    except ValueError:
        raise UpdateRefused("invalid_rows") from None
    if not timed:
        raise UpdateRefused("no_timed_segment")
    try:
        header, categories = build_pace_table(rows, list(pace_trip_ids), pace_version=pace_version,
                                              min_segments=MIN_SEGMENTS, built_at=now)
    except ValueError:
        raise UpdateRefused("invalid_rows") from None
    if validate_pace_table(header, categories, rows):
        raise UpdateRefused("invalid_rows")


# ================================================================ seed (DD-ING-11)

def _load_reserved_hashes(path: Path, non_pace_ids: list[str]) -> dict[str, str]:
    """`trip_id` -> lower-case content hash of every non-`pace` entry (CL-ING-3), or `SeedRefused`."""
    try:
        document = _strict_json(_read_bytes(path))
    except (OSError, ValueError, RecursionError):
        raise SeedRefused("reserved_hashes") from None
    if (not isinstance(document, dict) or set(document) != {"format", "entries"}
            or document["format"] != RESERVED_FORMAT or not isinstance(document["entries"], list)):
        raise SeedRefused("reserved_hashes")
    hashes: dict[str, str] = {}
    for item in document["entries"]:
        if not isinstance(item, dict) or set(item) != {"trip_id", "content_sha256"}:
            raise SeedRefused("reserved_hashes")
        trip_id, value = item["trip_id"], item["content_sha256"]
        if not isinstance(trip_id, str) or trip_id in hashes:
            raise SeedRefused("reserved_hashes")
        if not isinstance(value, str) or _HEX64.fullmatch(value) is None:
            raise SeedRefused("reserved_hashes")
        hashes[trip_id] = value.lower()
    if set(hashes) != set(non_pace_ids) or len(set(hashes.values())) != len(hashes):
        raise SeedRefused("reserved_hashes")
    return hashes


def seed_store(directory, *, trip_manifest, gpx_dir, reserved_hashes=None, now: dt.datetime) -> ProfileStore:
    """Build a store from an existing trip manifest and its GPX folder (DD-ING-11).

    In order: the store folder must exist and be empty; the manifest is loaded (`ingest`'s
    `load_manifest`); no entry (of any role) may have a `role_status` that is not text, or whose
    text, stripped and case-folded, is `provisional` (CL-ING-12; any other text, or none, is not
    a reason to refuse). `role_status` is free text and is not evidence that the roles are
    confirmed: the caller must first check that the manifest's hash is the one of the manifest
    whose roles were confirmed, and not run otherwise. Then the reserved-hash file, when given,
    must list every non-`pace` entry exactly once (any letter case, kept in lower case); the
    manifest's `pace` entries must pass `select_pace_trips` and `check_pace_entries` before any GPX
    file is opened; then only the `pace` entries are opened, under their exact listed names. Non-`pace`
    entries are never opened, hashed or stat-ed: their hash comes from the reserved-hash file only,
    or is null. An unreadable or too short `pace` file, two `pace` files with the same bytes or
    track, or a `pace` file with the bytes of a reserved entry refuses the whole run, and nothing is
    written to the folder. Otherwise the first user- pace table is built (DD-ING-6, DD-ING-7).
    """
    # Only the seed needs the manifest helpers of the ingest command; the app never loads them.
    from ..ingest.__main__ import ManifestError, check_pace_entries, load_manifest, select_pace_trips

    _check_now(now)
    folder, gpx_folder = Path(directory), Path(gpx_dir)
    try:
        _require_empty_folder(folder)
    except OSError:
        raise SeedRefused("store_folder") from None
    try:
        trips = load_manifest(Path(trip_manifest))
    except ManifestError:
        raise SeedRefused("manifest") from None
    for trip in trips:
        if "role_status" in trip:
            status = trip["role_status"]
            if not isinstance(status, str) or status.strip().casefold() == "provisional":
                raise SeedRefused("role_status")
    non_pace = [trip["trip_id"] for trip in trips if trip["trip_role"] != _PACE]
    hashes = {} if reserved_hashes is None else _load_reserved_hashes(Path(reserved_hashes), non_pace)
    try:
        chosen, _ = select_pace_trips(trips, None)
        check_pace_entries(gpx_folder, chosen, trips)
    except ManifestError:
        raise SeedRefused("pace_entries") from None

    fresh: dict[str, tuple[bytes, UploadRead]] = {}
    for trip in chosen:
        try:
            data = _read_bytes(gpx_folder / trip["source_file"])
        except OSError:
            raise SeedRefused("pace_unreadable") from None
        read = read_upload(data)
        if not read.readable:
            raise SeedRefused("pace_unreadable")
        fresh[trip["trip_id"]] = (data, read)
    entries = []
    for trip in trips:
        entry = {"trip_id": trip["trip_id"], "trip_role": trip["trip_role"]}
        if "role_status" in trip:
            entry["role_status"] = trip["role_status"]
        if trip["trip_role"] == _PACE:
            read = fresh[trip["trip_id"]][1]
            entry.update(content_sha256=read.content_sha256, track_sha256=read.track_sha256)
        else:
            entry.update(content_sha256=hashes.get(trip["trip_id"]), track_sha256=None)
        entries.append(entry)
    try:
        state = seed_state(entries)
    except StoreFormatError as error:
        raise SeedRefused("pace_duplicate" if error.rule == "duplicate_hash" else "manifest") from None
    rows = _rows_for({trip_id: pair[1] for trip_id, pair in fresh.items()})
    _check_buildable(rows, state.pace_trip_ids, "user-01", now)

    store = ProfileStore.create(folder)
    with store._lock():
        store._commit(state, fresh, now)
    return store
