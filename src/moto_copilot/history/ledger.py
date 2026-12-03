"""The trip list of the history store and the merge of uploads into it (SPEC-ING v1, DD-ING-4,
DD-ING-5, DD-ING-11).

Store file (`store.json`, DD-ING-4): strict UTF-8 JSON without duplicate keys,

    {"format": "moto-history-store/1", "pace_version": null | "user-NN", "trips": [entry, ...]}
    entry = {"trip_id", "trip_role", "content_sha256", "track_sha256", "origin"}   (closed key set)

- `trip_id` matches `T[0-9]{3}` and is unique; `trips` are in `trip_id` order;
- `trip_role` is `pace`, `holdout` or `excluded`; `origin` is `seed` or `upload`, and `upload` is
  only ever `pace`;
- a `pace` entry has both hashes, 64 lower-case hexadecimal characters each;
- a `holdout` or `excluded` entry has no `track_sha256`; its `content_sha256` is 64 hexadecimal
  characters, or null for a `seed` entry whose hash is unknown;
- the non-null `content_sha256` values are unique (compared without letter case), and so are the
  `track_sha256` values of the `pace` entries;
- `pace_version` is null or matches `user-[0-9]{2,}`, and it is null exactly when there is no
  `pace` entry (checked when the file is read or written; a `StoreState` in memory may lack its
  version until the caller has built the pace table).

Anything else refuses the whole file with `StoreFormatError` (a fixed message and a rule code, no
value). The file holds no file name, path, date, time or coordinate. `dump_store` writes fixed
bytes (fixed key order, indent 2, final newline); reading them back and writing again gives the
same bytes.

Merge (`plan_merge`, DD-ING-5, DD-ING-2, CL-ING-1, CL-ING-2): the uploads of a batch are processed
in increasing `content_sha256` order (input position on a tie), and each verdict is reported at the
upload's input position, so every order of the same batch gives the same outcome. Each upload is, in
this order of checks: `reserved` (same bytes as a `holdout` or `excluded` entry), `content` (same
bytes as another entry or as an upload processed earlier), unreadable (its reason code), `track`
(same track as a `pace` entry or as an upload accepted earlier), or accepted. Comparing bytes needs
no parsing, so it comes before the reason code. Accepted uploads are numbered in increasing
`content_sha256` order from one past the largest `trip_id` number of all roles; existing entries
never change. Past `T999` the whole batch is refused (`MergeRefused("trip_id_exhausted")`).

Nothing here opens a file, reads an environment variable, makes a network request or writes a log.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

from .reading import REASONS, UploadRead

STORE_FORMAT = "moto-history-store/1"
STORE_KEYS = ("format", "pace_version", "trips")
ENTRY_KEYS = ("trip_id", "trip_role", "content_sha256", "track_sha256", "origin")
ROLES = ("pace", "holdout", "excluded")
RESERVED_ROLES = ("holdout", "excluded")
ORIGINS = ("seed", "upload")
ACCEPTED = "accepted"
DUPLICATES = ("reserved", "content", "track")
"""The duplicate verdicts of `plan_merge`. All of them count as skipped; `reserved` also counts as
`skipped_reserved` (DD-ING-2)."""
MAX_TRIP_NUMBER = 999
MERGE_REASONS = ("trip_id_exhausted",)

RULES = ("encoding", "json", "duplicate_key", "keys", "format", "type", "trip_id", "trip_role",
         "origin", "hash", "duplicate_trip_id", "order", "duplicate_hash", "pace_version",
         "pace_version_mismatch", "role_status")
"""The rule codes a `StoreFormatError` can name. A code names the broken rule, never a value."""

_TRIP_ID = re.compile(r"T[0-9]{3}")
_PACE_VERSION = re.compile(r"user-[0-9]{2,}")
_LOWER_HEX64 = re.compile(r"[0-9a-f]{64}")
_HEX64 = re.compile(r"[0-9a-fA-F]{64}")


class StoreFormatError(ValueError):
    """The trip list or a seed entry breaks a rule of DD-ING-4. Fixed message, no value."""

    def __init__(self, rule: str):
        if rule not in RULES:
            raise ValueError("unknown store format rule")
        self.rule = rule
        super().__init__(f"the history store trip list is not in the expected format (rule: {rule})")

    def __repr__(self) -> str:
        return f"StoreFormatError(rule={self.rule!r})"


class MergeRefused(Exception):
    """The whole batch is refused (DD-ING-5). Fixed message, no value."""

    def __init__(self, reason: str):
        if reason not in MERGE_REASONS:
            raise ValueError("unknown merge refusal")
        self.reason = reason
        super().__init__(f"the uploads cannot be merged into the trip list (reason: {reason})")

    def __repr__(self) -> str:
        return f"MergeRefused(reason={self.reason!r})"


def _full(pattern: re.Pattern, value) -> bool:
    return isinstance(value, str) and pattern.fullmatch(value) is not None


@dataclass(frozen=True, repr=False)
class TripEntry:
    """One entry of the trip list. Construction checks the rules of one entry (DD-ING-4)."""

    trip_id: str
    trip_role: str
    content_sha256: str | None
    track_sha256: str | None
    origin: str

    def __post_init__(self) -> None:
        if not _full(_TRIP_ID, self.trip_id):
            raise StoreFormatError("trip_id")
        if not isinstance(self.trip_role, str) or self.trip_role not in ROLES:
            raise StoreFormatError("trip_role")
        if not isinstance(self.origin, str) or self.origin not in ORIGINS:
            raise StoreFormatError("origin")
        if self.origin == "upload" and self.trip_role != "pace":
            raise StoreFormatError("origin")
        if self.trip_role == "pace":
            if not (_full(_LOWER_HEX64, self.content_sha256) and _full(_LOWER_HEX64, self.track_sha256)):
                raise StoreFormatError("hash")
        else:
            if self.track_sha256 is not None:
                raise StoreFormatError("hash")
            if self.content_sha256 is None:
                if self.origin != "seed":
                    raise StoreFormatError("hash")
            elif not _full(_HEX64, self.content_sha256):
                raise StoreFormatError("hash")

    @property
    def number(self) -> int:
        return int(self.trip_id[1:])

    def to_json(self) -> dict:
        return {key: getattr(self, key) for key in ENTRY_KEYS}

    def __repr__(self) -> str:
        return (f"TripEntry(trip_role={self.trip_role!r}, origin={self.origin!r}, "
                f"content_sha256={'present' if self.content_sha256 else 'absent'}, "
                f"track_sha256={'present' if self.track_sha256 else 'absent'})")


@dataclass(frozen=True, repr=False)
class StoreState:
    """The trip list and the current pace version. Construction checks every rule of DD-ING-4 except
    "`pace_version` is null exactly when there is no `pace` entry", which `parse_store` and
    `dump_store` check (the caller sets the version once the pace table exists, DD-ING-7)."""

    pace_version: str | None
    trips: tuple[TripEntry, ...] = ()

    def __post_init__(self) -> None:
        if isinstance(self.trips, (str, bytes, Mapping)) or not isinstance(self.trips, Iterable):
            raise StoreFormatError("type")
        trips = tuple(self.trips)
        object.__setattr__(self, "trips", trips)
        if not all(isinstance(entry, TripEntry) for entry in trips):
            raise StoreFormatError("type")
        if self.pace_version is not None and not _full(_PACE_VERSION, self.pace_version):
            raise StoreFormatError("pace_version")
        for before, after in zip(trips, trips[1:]):
            if before.trip_id == after.trip_id:
                raise StoreFormatError("duplicate_trip_id")
            if before.trip_id > after.trip_id:
                raise StoreFormatError("order")
        contents = [entry.content_sha256.lower() for entry in trips if entry.content_sha256 is not None]
        tracks = [entry.track_sha256 for entry in trips if entry.trip_role == "pace"]
        if len(set(contents)) != len(contents) or len(set(tracks)) != len(tracks):
            raise StoreFormatError("duplicate_hash")

    @property
    def pace_trip_ids(self) -> tuple[str, ...]:
        return tuple(entry.trip_id for entry in self.trips if entry.trip_role == "pace")

    def count(self, role: str) -> int:
        return sum(1 for entry in self.trips if entry.trip_role == role)

    def __repr__(self) -> str:
        unknown = sum(1 for entry in self.trips if entry.content_sha256 is None)
        return (f"StoreState(pace_version={'set' if self.pace_version else 'none'}, "
                f"pace={self.count('pace')}, holdout={self.count('holdout')}, "
                f"excluded={self.count('excluded')}, unknown_hash={unknown})")


def _check_version_matches(state: StoreState) -> None:
    if (state.pace_version is None) != (not state.pace_trip_ids):
        raise StoreFormatError("pace_version_mismatch")


def _no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    out: dict = {}
    for key, value in pairs:
        if key in out:
            raise StoreFormatError("duplicate_key")
        out[key] = value
    return out


def _no_constant(_name: str):
    raise StoreFormatError("json")


def parse_store(raw: bytes) -> StoreState:
    """The trip list of a `store.json`, or `StoreFormatError` for the whole file (DD-ING-4)."""
    if not isinstance(raw, bytes):
        raise TypeError("the store file must be given as bytes")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise StoreFormatError("encoding") from None
    try:
        document = json.loads(text, object_pairs_hook=_no_duplicate_keys, parse_constant=_no_constant)
    except StoreFormatError as error:
        raise StoreFormatError(error.rule) from None
    except (ValueError, RecursionError):
        raise StoreFormatError("json") from None
    if not isinstance(document, dict) or set(document) != set(STORE_KEYS):
        raise StoreFormatError("keys")
    if document["format"] != STORE_FORMAT:
        raise StoreFormatError("format")
    if not isinstance(document["trips"], list):
        raise StoreFormatError("type")
    entries = []
    for item in document["trips"]:
        if not isinstance(item, dict) or set(item) != set(ENTRY_KEYS):
            raise StoreFormatError("keys")
        entries.append(TripEntry(**{key: item[key] for key in ENTRY_KEYS}))
    state = StoreState(document["pace_version"], tuple(entries))
    _check_version_matches(state)
    return state


def dump_store(state: StoreState) -> bytes:
    """The fixed bytes of a `store.json` (DD-ING-4): fixed key order, indent 2, final newline."""
    if not isinstance(state, StoreState):
        raise TypeError("dump_store needs a StoreState")
    _check_version_matches(state)
    document = {"format": STORE_FORMAT, "pace_version": state.pace_version,
                "trips": [entry.to_json() for entry in state.trips]}
    return (json.dumps(document, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


@dataclass(frozen=True, repr=False)
class MergePlan:
    """The outcome of `plan_merge`, by input position (no file name).

    `verdicts[i]` is `ACCEPTED`, one of `DUPLICATES` or one of `REASONS`; `trip_ids[i]` is the new
    `trip_id` of an accepted upload, otherwise None. `added` are the new entries in `trip_id` order
    and `state` is the merged trip list with the unchanged `pace_version` (the caller builds the
    pace table and sets the new version, DD-ING-6, DD-ING-7). Without an accepted upload `state`
    is the input state itself.
    """

    verdicts: tuple[str, ...]
    trip_ids: tuple[str | None, ...]
    added: tuple[TripEntry, ...]
    state: StoreState

    @property
    def n_added(self) -> int:
        return len(self.added)

    @property
    def skipped(self) -> int:
        return sum(1 for verdict in self.verdicts if verdict in DUPLICATES)

    @property
    def skipped_reserved(self) -> int:
        return sum(1 for verdict in self.verdicts if verdict == "reserved")

    @property
    def unreadable(self) -> dict[str, int]:
        return {reason: sum(1 for verdict in self.verdicts if verdict == reason) for reason in REASONS}

    def __repr__(self) -> str:
        unreadable = ", ".join(f"{reason}={n}" for reason, n in self.unreadable.items())
        return (f"MergePlan(inputs={len(self.verdicts)}, added={self.n_added}, skipped={self.skipped}, "
                f"skipped_reserved={self.skipped_reserved}, {unreadable})")


def plan_merge(state: StoreState, reads: Sequence[UploadRead]) -> MergePlan:
    """Decide every upload of one batch and number the accepted ones (DD-ING-5). Pure function."""
    if not isinstance(state, StoreState):
        raise TypeError("plan_merge needs a StoreState")
    reads = tuple(reads)
    if not all(isinstance(read, UploadRead) for read in reads):
        raise TypeError("plan_merge needs UploadRead values")
    known_content = {entry.content_sha256.lower(): entry.trip_role
                     for entry in state.trips if entry.content_sha256 is not None}
    known_track = {entry.track_sha256 for entry in state.trips if entry.trip_role == "pace"}
    seen_content: set[str] = set()
    accepted_track: set[str] = set()
    verdicts: list[str] = [""] * len(reads)
    accepted: list[int] = []
    # CL-ING-1: the batch is processed in increasing content_sha256 order (input position on a tie),
    # so every order of the same batch gives the same outcome; verdicts are reported by position.
    for index in sorted(range(len(reads)), key=lambda i: (reads[i].content_sha256, i)):
        read = reads[index]
        content = read.content_sha256
        # CL-ING-2: reserved -> content -> unreadable -> track -> accepted.
        if known_content.get(content) in RESERVED_ROLES:
            verdict = "reserved"
        elif content in known_content or content in seen_content:
            verdict = "content"
        elif read.reason is not None:
            verdict = read.reason
        elif read.track_sha256 in known_track or read.track_sha256 in accepted_track:
            verdict = "track"
        else:
            verdict = ACCEPTED
            accepted_track.add(read.track_sha256)
            accepted.append(index)
        seen_content.add(content)
        verdicts[index] = verdict

    if not accepted:
        return MergePlan(tuple(verdicts), (None,) * len(reads), (), state)
    first = max((entry.number for entry in state.trips), default=0) + 1
    if first + len(accepted) - 1 > MAX_TRIP_NUMBER:
        raise MergeRefused("trip_id_exhausted")
    trip_ids: list[str | None] = [None] * len(reads)
    added = []
    for offset, index in enumerate(sorted(accepted, key=lambda i: reads[i].content_sha256)):
        trip_id = f"T{first + offset:03d}"
        trip_ids[index] = trip_id
        added.append(TripEntry(trip_id, "pace", reads[index].content_sha256, reads[index].track_sha256, "upload"))
    merged = StoreState(state.pace_version, state.trips + tuple(added))
    return MergePlan(tuple(verdicts), tuple(trip_ids), tuple(added), merged)


def seed_state(entries: Iterable[Mapping]) -> StoreState:
    """The trip list built from the entries of an existing trip manifest (DD-ING-11), in memory.

    Each entry is a mapping with `trip_id`, the manifest's `trip_role`, optionally `role_status`,
    and the hashes `content_sha256` and `track_sha256` (only `pace` entries have a track hash; a
    non-`pace` entry's content hash is null when unknown). Other keys (such as `source_file`) are
    ignored and never copied. Roles: `pace` -> `pace`, `holdout` -> `holdout`, any other ->
    `excluded`; `trip_id` is kept as it is; `origin` is `seed`. The list is refused as a whole with
    `StoreFormatError` when any entry (of any role) has a `role_status` that is not text, or whose
    text, stripped and case-folded, is `provisional` (rule `role_status`, CL-ING-12), or when it
    breaks DD-ING-4 (two `pace` entries with the same bytes or track included). Any other
    `role_status` text, or none, is not a reason to refuse: `role_status` is free text that is not
    read further, and it is not evidence that the roles are confirmed (the caller binds the
    confirmed manifest by its hash). The returned state has no `pace_version` yet.
    """
    if isinstance(entries, (str, bytes, Mapping)):
        raise StoreFormatError("type")
    built = []
    for item in entries:
        if not isinstance(item, Mapping):
            raise StoreFormatError("type")
        if "role_status" in item:
            status = item["role_status"]
            if not isinstance(status, str) or status.strip().casefold() == "provisional":
                raise StoreFormatError("role_status")
        role = item.get("trip_role")
        if not isinstance(role, str) or not role:
            raise StoreFormatError("trip_role")
        mapped = role if role in ("pace", "holdout") else "excluded"
        built.append(TripEntry(item.get("trip_id"), mapped, item.get("content_sha256"),
                               item.get("track_sha256"), "seed"))
    built.sort(key=lambda entry: entry.trip_id)
    return StoreState(None, tuple(built))
