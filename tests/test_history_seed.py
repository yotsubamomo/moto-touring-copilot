"""ING-2 (Issue #80): building a history store from an existing trip manifest (`seed_store` and
`python -m moto_copilot.history seed`; SPEC-ING v1 §6.2 AC(10), AC(11), CL-ING-3; DD-ING-11).

The manifest, the GPX folder, the reserved-hash file and the store are all written under `tmp_path`
by the tests. Every GPX is synthetic (`tests/history_synthetic.py`: coordinates next to 10 deg N,
20 deg E, times in 2030) and every file name starts with `synthetic-`. Trip ids and hashes are
invented or computed from these synthetic bytes. The command is never run on any other path.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import history_synthetic as H
from moto_copilot.history import store as S
from moto_copilot.history.__main__ import main
from moto_copilot.history.ledger import parse_store
from moto_copilot.history.reading import content_sha256, read_upload
from moto_copilot.history.store import ProfileStore, SeedRefused, UpdateRefused, seed_store

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
NOW = dt.datetime(2030, 7, 1, 1, 0, 0, tzinfo=dt.timezone.utc)
HEX64 = re.compile(r"[0-9a-fA-F]{64}")

PACE = {"synthetic-pace-a.gpx": H.curved_gpx(1, 9000.0),
        "synthetic-pace-b.gpx": H.curved_gpx(2, 9000.0, turn_deg_per_km=200.0),
        "synthetic-pace-c.gpx": H.curved_gpx(3, 12000.0)}
NON_PACE = {"synthetic-holdout-a.gpx": H.curved_gpx(4, 9000.0),
            "synthetic-holdout-b.gpx": H.curved_gpx(5, 10000.0),
            "synthetic-excluded-a.gpx": H.curved_gpx(6, 11000.0),
            "synthetic-excluded-b.gpx": b"not xml: a broken ride that was excluded"}
TRIPS = [
    {"trip_id": "T001", "source_file": "synthetic-pace-a.gpx", "trip_role": "pace", "role_status": "confirmed",
     "route_id": "R01"},
    {"trip_id": "T002", "source_file": "synthetic-holdout-a.gpx", "trip_role": "holdout", "role_status": "confirmed"},
    {"trip_id": "T004", "source_file": "synthetic-pace-b.gpx", "trip_role": "pace"},
    {"trip_id": "T005", "source_file": "synthetic-excluded-a.gpx", "trip_role": "excluded", "role_status": "confirmed"},
    {"trip_id": "T006", "source_file": "synthetic-holdout-b.gpx", "trip_role": "holdout", "role_status": "confirmed"},
    {"trip_id": "T009", "source_file": "synthetic-pace-c.gpx", "trip_role": "pace", "role_status": "confirmed"},
    {"trip_id": "T010", "source_file": "synthetic-excluded-b.gpx", "trip_role": "test_ride", "role_status": "confirmed"},
]
NON_PACE_IDS = {"T002": "synthetic-holdout-a.gpx", "T005": "synthetic-excluded-a.gpx",
                "T006": "synthetic-holdout-b.gpx", "T010": "synthetic-excluded-b.gpx"}


class Case:
    """One synthetic seed set-up under `tmp_path`."""

    def __init__(self, tmp_path: Path, *, trips=None, pace=None, reserved="lower"):
        self.root = tmp_path
        self.gpx_dir = tmp_path / "synthetic-gpx"
        self.gpx_dir.mkdir()
        for name, data in {**NON_PACE, **(PACE if pace is None else pace)}.items():
            (self.gpx_dir / name).write_bytes(data)
        self.manifest = tmp_path / "synthetic-manifest.json"
        self.manifest.write_text(json.dumps({"trips": TRIPS if trips is None else trips}), encoding="utf-8")
        self.store = tmp_path / "synthetic-store"
        self.store.mkdir()
        self.reserved = None
        if reserved is not None:
            entries = [{"trip_id": trip_id, "content_sha256": content_sha256(NON_PACE[name])}
                       for trip_id, name in NON_PACE_IDS.items()]
            if reserved == "upper":
                for entry in entries:
                    entry["content_sha256"] = entry["content_sha256"].upper()
            self.write_reserved({"format": "moto-reserved-hashes/1", "entries": entries})

    def write_reserved(self, document) -> None:
        self.reserved = self.root / "synthetic-reserved.json"
        raw = document if isinstance(document, bytes) else json.dumps(document).encode("utf-8")
        self.reserved.write_bytes(raw)

    def seed(self):
        return seed_store(self.store, trip_manifest=self.manifest, gpx_dir=self.gpx_dir,
                          reserved_hashes=self.reserved, now=NOW)

    def argv(self) -> list[str]:
        out = ["seed", "--trip-manifest", str(self.manifest), "--gpx-dir", str(self.gpx_dir), "--store", str(self.store)]
        return out + (["--reserved-hashes", str(self.reserved)] if self.reserved is not None else [])


def store_state(case: Case):
    return parse_store((case.store / "store.json").read_bytes())


# ================================================================ watching what is touched

_OPENED: list | None = None


def _audit(event: str, args: tuple) -> None:
    if _OPENED is not None and event == "open" and isinstance(args[0], (str, os.PathLike)):
        _OPENED.append(("open", Path(args[0]).name.casefold()))


sys.addaudithook(_audit)


class Touches:
    """Records the file names opened (audit hook), stat-ed (`os.stat`, `os.lstat`, so also every
    `Path.stat`, `exists`, `is_file`) and asked for a short name, while active."""

    def __init__(self, monkeypatch):
        import moto_copilot.ingest.__main__ as ingest_main
        self.events: list[tuple[str, str]] = []
        for owner, name in ((os, "stat"), (os, "lstat"), (ingest_main, "short_name")):
            real = getattr(owner, name)

            def spy(path, *args, _real=real, _name=name, **kwargs):
                if isinstance(path, (str, os.PathLike)):
                    self.events.append((_name, Path(path).name.casefold()))
                return _real(path, *args, **kwargs)

            monkeypatch.setattr(owner, name, spy)

    def __enter__(self):
        global _OPENED
        _OPENED = []
        return self

    def __exit__(self, *exc):
        global _OPENED
        self.events += _OPENED
        _OPENED = None
        return False

    def names(self, kind: str | None = None) -> set[str]:
        return {name for event, name in self.events if kind is None or event == kind}


def _non_pace_names() -> set[str]:
    return {name.casefold() for name in NON_PACE}


# ================================================================ AC(10) the seed

def test_ac10_seed_maps_the_roles_keeps_the_trip_ids_and_builds_user_01(tmp_path):
    case = Case(tmp_path)
    store = case.seed()
    assert isinstance(store, ProfileStore)
    state = store_state(case)
    assert [(e.trip_id, e.trip_role, e.origin) for e in state.trips] == [
        ("T001", "pace", "seed"), ("T002", "holdout", "seed"), ("T004", "pace", "seed"),
        ("T005", "excluded", "seed"), ("T006", "holdout", "seed"), ("T009", "pace", "seed"),
        ("T010", "excluded", "seed")]
    by_id = {e.trip_id: e for e in state.trips}
    for trip_id, name in (("T001", "synthetic-pace-a.gpx"), ("T004", "synthetic-pace-b.gpx"),
                          ("T009", "synthetic-pace-c.gpx")):
        read = read_upload(PACE[name])
        assert (by_id[trip_id].content_sha256, by_id[trip_id].track_sha256) == (read.content_sha256, read.track_sha256)
    for trip_id, name in NON_PACE_IDS.items():
        assert by_id[trip_id].content_sha256 == content_sha256(NON_PACE[name])
        assert by_id[trip_id].track_sha256 is None
    assert state.pace_version == "user-01"
    current = store.current()
    assert current.header["trip_ids"] == ["T001", "T004", "T009"]
    assert {row["trip_id"] for row in current.rows} == {"T001", "T004", "T009"}
    assert all(row["route_id"] is None for row in current.rows)
    assert sorted(p.name for p in (case.store / "gpx").iterdir()) == sorted(
        f"{content_sha256(data)}.gpx" for data in PACE.values())
    assert sorted(p.name for p in (case.store / "pace").iterdir()) == ["user-01.json"]
    assert store.status() == S.StoreStatus(pace=3, holdout=2, excluded=2, unknown_hash=0)
    for trip_id in NON_PACE_IDS:
        with pytest.raises(ValueError):
            store.tracks([trip_id])
    # later uploads: the reserved files are skipped, a new file is numbered after T010
    result = store.update([NON_PACE["synthetic-holdout-a.gpx"], H.curved_gpx(7, 9000.0),
                           NON_PACE["synthetic-excluded-b.gpx"]], now=NOW + dt.timedelta(days=1))
    assert result.verdicts == ("reserved", "accepted", "reserved") and result.skipped_reserved == 2
    assert store_state(case).pace_trip_ids == ("T001", "T004", "T009", "T011")


def test_ac10_without_reserved_hashes_the_non_pace_hashes_are_unknown(tmp_path):
    case = Case(tmp_path, reserved=None)
    store = case.seed()
    state = store_state(case)
    assert [e.content_sha256 for e in state.trips if e.trip_role != "pace"] == [None] * 4
    assert store.status() == S.StoreStatus(pace=3, holdout=2, excluded=2, unknown_hash=4)


@pytest.mark.parametrize("reserved", ["lower", None])
def test_ac10_non_pace_entries_are_never_opened_stat_or_hashed(tmp_path, monkeypatch, reserved):
    case = Case(tmp_path, reserved=reserved)
    with Touches(monkeypatch) as touches:
        case.seed()
    assert not touches.names() & _non_pace_names(), touches.names() & _non_pace_names()
    # the watch does see the files that are touched: every pace entry is opened, stat-ed and named
    pace = {name.casefold() for name in PACE}
    assert pace <= touches.names("open") and pace <= touches.names("lstat")
    if os.name == "nt":
        assert touches.names("short_name") == pace


def test_ac10_the_watch_sees_an_open_and_a_stat_of_a_non_pace_file(tmp_path, monkeypatch):
    case = Case(tmp_path)
    target = case.gpx_dir / "synthetic-holdout-a.gpx"
    with Touches(monkeypatch) as touches:
        target.exists()
        target.read_bytes()
    assert {("stat", target.name), ("open", target.name)} <= set(touches.events)


def _reserved_document(change) -> object:
    entries = [{"trip_id": trip_id, "content_sha256": content_sha256(NON_PACE[name])}
               for trip_id, name in NON_PACE_IDS.items()]
    document = {"format": "moto-reserved-hashes/1", "entries": entries}
    return change(document, entries)


BAD_RESERVED = {
    "missing entry": lambda d, e: (e.pop(), d)[1],
    "extra unknown trip": lambda d, e: (e.append({"trip_id": "T099", "content_sha256": "a" * 64}), d)[1],
    "extra pace trip": lambda d, e: (e.append({"trip_id": "T001", "content_sha256": "a" * 64}), d)[1],
    "trip listed twice": lambda d, e: (e.append(dict(e[0])), d)[1],
    "63 characters": lambda d, e: (e[0].update(content_sha256=e[0]["content_sha256"][:63]), d)[1],
    "65 characters": lambda d, e: (e[0].update(content_sha256=e[0]["content_sha256"] + "a"), d)[1],
    "not hexadecimal": lambda d, e: (e[0].update(content_sha256="g" * 64), d)[1],
    "a number": lambda d, e: (e[0].update(content_sha256=7), d)[1],
    "null hash": lambda d, e: (e[0].update(content_sha256=None), d)[1],
    "trip id not text": lambda d, e: (e[0].update(trip_id=2), d)[1],
    "entry extra key": lambda d, e: (e[0].update(source_file="synthetic-x.gpx"), d)[1],
    "entry missing key": lambda d, e: (e[0].pop("content_sha256"), d)[1],
    "other format": lambda d, e: (d.update(format="moto-reserved-hashes/2"), d)[1],
    "top extra key": lambda d, e: (d.update(note="x"), d)[1],
    "entries not a list": lambda d, e: (d.update(entries={}), d)[1],
    "same hash twice": lambda d, e: (e[1].update(content_sha256=e[0]["content_sha256"].upper()), d)[1],
    "not json": lambda d, e: b"{",
    "duplicate key": lambda d, e: b'{"format": "moto-reserved-hashes/1", "format": "x", "entries": []}',
    "not utf-8": lambda d, e: b'\xff\xfe{}',
}


@pytest.mark.parametrize("case_name", sorted(BAD_RESERVED))
def test_ac10_reserved_hash_problems_refuse_before_any_gpx_file_is_opened(tmp_path, monkeypatch, case_name):
    case = Case(tmp_path)
    case.write_reserved(_reserved_document(BAD_RESERVED[case_name]))
    with Touches(monkeypatch) as touches:
        with pytest.raises(SeedRefused) as caught:
            case.seed()
    assert caught.value.reason == "reserved_hashes" and caught.value.__cause__ is None
    gpx_names = {name.casefold() for name in (*PACE, *NON_PACE)}
    assert not touches.names() & gpx_names                      # no GPX opened, stat-ed or named
    assert list(case.store.iterdir()) == []


def test_ac10_a_missing_reserved_hash_file_is_refused(tmp_path):
    case = Case(tmp_path, reserved=None)
    case.reserved = tmp_path / "synthetic-absent.json"
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "reserved_hashes"


@pytest.mark.parametrize("index", [0, 1])
def test_ac10_a_role_status_other_than_confirmed_refuses(tmp_path, monkeypatch, index):
    trips = [dict(trip) for trip in TRIPS]
    trips[index]["role_status"] = "provisional"                 # a pace entry, then a holdout entry
    case = Case(tmp_path, trips=trips)
    with Touches(monkeypatch) as touches:
        with pytest.raises(SeedRefused) as caught:
            case.seed()
    assert caught.value.reason == "role_status"
    assert not touches.names() & {name.casefold() for name in (*PACE, *NON_PACE)}
    assert list(case.store.iterdir()) == []


# ---------------------------------------------------------------- CL-ING-12 (W-ING-SEED-FIX)
# `role_status` refuses only as a `provisional` mark (any letter case, surrounding white space) or
# a value that is not text. A manifest of the real shape has a free-text `role_status` on every
# entry; the texts here are synthetic and are not copies of any real value.

SYNTHETIC_STATUS = ("synthetic: role assigned by a rule", "synthetic: role kept from an earlier list")
REFUSED_STATUS = {"provisional": "provisional", "Provisional": "Provisional", "PROVISIONAL": "PROVISIONAL",
                  "spaced-provisional": " provisional\n", "null": None, "zero": 0, "true": True, "list": [],
                  "object": {}}
WHERE = {"pace": "T004", "holdout": "T002", "other-role": "T010"}

_LISTED: list | None = None


def _audit_listing(event: str, args: tuple) -> None:
    if _LISTED is not None and event in ("os.listdir", "os.scandir") and isinstance(args[0], (str, os.PathLike)):
        _LISTED.append(Path(args[0]).name.casefold())


sys.addaudithook(_audit_listing)


class Listings:
    """Records the names of the folders listed (`os.listdir`, `os.scandir`) while active."""

    def __enter__(self):
        global _LISTED
        _LISTED = []
        self.names: list[str] = _LISTED
        return self

    def __exit__(self, *exc):
        global _LISTED
        _LISTED = None
        return False


def real_shape_trips(target: str | None = None, status=None) -> list[dict]:
    """`TRIPS` with a free-text `role_status` on every entry (two different synthetic texts, none
    equal to `confirmed` or `provisional`); the entry `target`, when given, gets `status` instead."""
    trips = []
    for n, trip in enumerate(TRIPS):
        trip = dict(trip, role_status=SYNTHETIC_STATUS[n % 2])
        if trip["trip_id"] == target:
            trip["role_status"] = status
        trips.append(trip)
    return trips


def test_cl_ing_12_a_real_shape_manifest_with_free_text_role_status_seeds(tmp_path, monkeypatch):
    trips = real_shape_trips()
    assert {trip["role_status"] for trip in trips} == set(SYNTHETIC_STATUS)
    assert all("role_status" in trip for trip in trips)
    case = Case(tmp_path, trips=trips)
    with Touches(monkeypatch) as touches, Listings() as listings:
        store = case.seed()
    state = store_state(case)
    assert state.pace_version == "user-01"
    assert [(e.trip_id, e.trip_role) for e in state.trips] == [
        ("T001", "pace"), ("T002", "holdout"), ("T004", "pace"), ("T005", "excluded"), ("T006", "holdout"),
        ("T009", "pace"), ("T010", "excluded")]
    assert store.status() == S.StoreStatus(pace=3, holdout=2, excluded=2, unknown_hash=0)
    assert store.current().header["trip_ids"] == ["T001", "T004", "T009"]
    assert not touches.names() & _non_pace_names(), touches.names() & _non_pace_names()
    assert {name.casefold() for name in PACE} <= touches.names("open")
    assert case.gpx_dir.name.casefold() in listings.names       # the listing watch does see a listing


def test_cl_ing_12_the_command_seeds_a_real_shape_manifest_and_prints_counts_only(tmp_path, capsys):
    case = Case(tmp_path, trips=real_shape_trips())
    assert main(case.argv()) == 0
    out, err = capsys.readouterr()
    assert out == "seeded | pace: 3 | holdout: 2 | excluded: 2 | unknown hash: 0 | pace_version: user-01\n"
    assert err == ""
    _scan(out, case)
    assert store_state(case).pace_version == "user-01"


@pytest.mark.parametrize("where", sorted(WHERE))
@pytest.mark.parametrize("name", list(REFUSED_STATUS))
def test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched(
        tmp_path, monkeypatch, name, where):
    case = Case(tmp_path, trips=real_shape_trips(WHERE[where], REFUSED_STATUS[name]))
    with Touches(monkeypatch) as touches, Listings() as listings:
        with pytest.raises(SeedRefused) as caught:
            case.seed()
    assert caught.value.reason == "role_status" and caught.value.__cause__ is None
    gpx_names = {name.casefold() for name in (*PACE, *NON_PACE)}
    assert not touches.names() & gpx_names                      # no GPX opened, stat-ed or named
    assert case.reserved.name.casefold() not in touches.names()    # the reserved-hash file is not opened
    assert case.gpx_dir.name.casefold() not in listings.names      # the GPX folder is not listed
    assert list(case.store.iterdir()) == []


def test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2(tmp_path, capsys):
    case = Case(tmp_path, trips=real_shape_trips(WHERE["holdout"], "Provisional"))
    assert main(case.argv()) == 2
    out, err = capsys.readouterr()
    assert out == "refused: role_status\n"
    _scan(out + err, case)
    assert list(case.store.iterdir()) == []


def test_cl_ing_12_the_order_of_the_checks_is_unchanged(tmp_path):
    case = Case(tmp_path, trips=real_shape_trips(WHERE["pace"], "provisional"))
    (case.store / "synthetic-old.txt").write_bytes(b"x")           # store folder not empty
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "store_folder"
    (case.store / "synthetic-old.txt").unlink()
    trips = real_shape_trips(WHERE["pace"], "provisional")
    case.manifest.write_text(json.dumps({"trips": [*trips, dict(trips[0])]}), encoding="utf-8")   # trip id twice
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "manifest"
    assert list(case.store.iterdir()) == []


def test_ac10_the_store_folder_must_exist_and_be_empty(tmp_path):
    case = Case(tmp_path)
    (case.store / "synthetic-old.txt").write_bytes(b"x")
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "store_folder"
    assert [p.name for p in case.store.iterdir()] == ["synthetic-old.txt"]
    case.store = tmp_path / "synthetic-missing"
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "store_folder" and not case.store.exists()


def test_ac10_manifest_problems_are_refused_before_any_gpx_file_is_opened(tmp_path, monkeypatch):
    case = Case(tmp_path)
    case.manifest.unlink()
    with pytest.raises(SeedRefused) as caught:
        case.seed()
    assert caught.value.reason == "manifest"
    for trips, reason in (
            ([dict(TRIPS[0], source_file="synthetic-absent.gpx"), *TRIPS[1:]], "pace_entries"),
            ([dict(TRIPS[0], source_file="SYNTHETIC-PACE-A.GPX"), *TRIPS[1:]], "pace_entries"),
            ([*TRIPS, dict(TRIPS[1], trip_id="T011", source_file="synthetic-pace-a.gpx")], "manifest"),
            ([*TRIPS, dict(TRIPS[0])], "manifest")):
        case.manifest.write_text(json.dumps({"trips": trips}), encoding="utf-8")
        with Touches(monkeypatch) as touches:
            with pytest.raises(SeedRefused) as caught:
                case.seed()
        assert caught.value.reason == reason
        assert not touches.names("open") & {name.casefold() for name in (*PACE, *NON_PACE)}
        assert not touches.names() & _non_pace_names()
        assert list(case.store.iterdir()) == []


PACE_PROBLEMS = {
    "not a gpx file": ({"synthetic-pace-b.gpx": b"<not a gpx"}, SeedRefused, "pace_unreadable"),
    "too short": ({"synthetic-pace-b.gpx": H.curved_gpx(2, 3000.0)}, SeedRefused, "pace_unreadable"),
    "no timed point": ({"synthetic-pace-b.gpx": H.gpx_bytes(H.ride(9000.0), with_time=False)}, SeedRefused,
                       "pace_unreadable"),
    "same bytes as another pace file": ({"synthetic-pace-b.gpx": PACE["synthetic-pace-a.gpx"]}, SeedRefused,
                                        "pace_duplicate"),
    "same track as another pace file": ({"synthetic-pace-b.gpx": H.curved_gpx(1, 9000.0, style="pretty")},
                                        SeedRefused, "pace_duplicate"),
    "same bytes as a reserved file": ({"synthetic-pace-b.gpx": NON_PACE["synthetic-holdout-a.gpx"]}, SeedRefused,
                                      "pace_duplicate"),
    "no timed segment at all": ({name: H.curved_gpx(n, 9000.0, every_s=20) for n, name in enumerate(PACE)},
                                UpdateRefused, "no_timed_segment"),
}


@pytest.mark.parametrize("problem", sorted(PACE_PROBLEMS))
def test_ac10_a_bad_pace_file_refuses_the_whole_run_and_writes_nothing(tmp_path, problem):
    change, error, reason = PACE_PROBLEMS[problem]
    case = Case(tmp_path, pace={**PACE, **change})
    manifest = case.manifest.read_bytes()
    with pytest.raises(error) as caught:
        case.seed()
    assert caught.value.reason == reason and caught.value.__cause__ is None
    assert list(case.store.iterdir()) == []
    assert case.manifest.read_bytes() == manifest


# ================================================================ CL-ING-3

def test_cl_ing_3_upper_case_reserved_hashes_are_stored_in_lower_case_and_still_match(tmp_path):
    case = Case(tmp_path, reserved="upper")
    assert re.search(r"[0-9A-F]{64}", case.reserved.read_text(encoding="utf-8"))
    store = case.seed()
    text = (case.store / "store.json").read_text(encoding="utf-8")
    hashes = re.findall(r'"content_sha256": "([^"]+)"', text)
    assert len(hashes) == 7 and all(re.fullmatch(r"[0-9a-f]{64}", value) for value in hashes)
    for trip_id, name in NON_PACE_IDS.items():
        assert f'"{content_sha256(NON_PACE[name])}"' in text
    result = store.update(list(NON_PACE.values()), now=NOW + dt.timedelta(days=1))
    assert result.verdicts == ("reserved",) * 4 and result.skipped_reserved == 4 and result.added == 0


# ================================================================ the command

def _scan(text: str, case: Case) -> None:
    for part in (str(case.root), case.root.name, "synthetic-", *[content_sha256(d) for d in (*PACE.values(), *NON_PACE.values())]):
        assert part.casefold() not in text.casefold(), part
    assert HEX64.search(text) is None and re.search(r"T[0-9]{3}", text) is None, text


def test_ac10_the_command_prints_counts_only(tmp_path, capsys):
    case = Case(tmp_path)
    assert main(case.argv()) == 0
    out, err = capsys.readouterr()
    assert out == "seeded | pace: 3 | holdout: 2 | excluded: 2 | unknown hash: 0 | pace_version: user-01\n"
    assert err == ""
    _scan(out, case)
    assert store_state(case).pace_version == "user-01"


@pytest.mark.parametrize("problem", ["reserved", "pace", "store"])
def test_ac10_the_command_refuses_with_exit_code_2_and_prints_no_name(tmp_path, capsys, problem):
    if problem == "pace":
        case = Case(tmp_path, pace={**PACE, "synthetic-pace-b.gpx": b"<not a gpx"})
    else:
        case = Case(tmp_path)
    if problem == "reserved":
        case.write_reserved(_reserved_document(BAD_RESERVED["missing entry"]))
    elif problem == "store":
        (case.store / "synthetic-old.txt").write_bytes(b"x")
    assert main(case.argv()) == 2
    out, err = capsys.readouterr()
    assert out == {"reserved": "refused: reserved_hashes\n", "pace": "refused: pace_unreadable\n",
                   "store": "refused: store_folder\n"}[problem]
    _scan(out + err, case)


def test_ac10_the_command_needs_the_subcommand_and_its_arguments(capsys):
    for argv in ([], ["seed"], ["other"]):
        with pytest.raises(SystemExit) as caught:
            main(argv)
        assert caught.value.code == 2
    capsys.readouterr()


def _run_module(argv: list[str]) -> subprocess.CompletedProcess:
    code = ("import runpy, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            f"sys.argv = ['moto_copilot.history'] + {argv!r}\n"
            "runpy.run_module('moto_copilot.history', run_name='__main__', alter_sys=True)\n")
    return subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, cwd=str(SRC_DIR))


def test_ac10_python_dash_m_runs_the_seed(tmp_path):
    case = Case(tmp_path)
    done = _run_module(case.argv())
    assert done.returncode == 0, done.stderr
    assert done.stdout.startswith("seeded | pace: 3 |") and done.stderr == ""
    _scan(done.stdout, case)
    second = tmp_path / "synthetic-second"
    second.mkdir()
    other = Case(second)
    other.write_reserved(b"{")
    refused = _run_module(other.argv())
    assert refused.returncode == 2 and refused.stdout == "refused: reserved_hashes\n"


# ================================================================ AC(11) for the seed

def test_ac11_the_seed_deletes_and_overwrites_nothing(tmp_path, monkeypatch):
    import shutil
    case = Case(tmp_path)
    removed, replaced = [], []
    for owner, name in ((os, "remove"), (os, "unlink"), (os, "rmdir"), (os, "rename"), (shutil, "rmtree"),
                        (Path, "unlink"), (Path, "rmdir"), (Path, "rename")):
        real = getattr(owner, name)

        def spy(*args, _real=real, _name=name, **kwargs):
            removed.append(f"{_name}:{Path(args[0]).name}")
            return _real(*args, **kwargs)

        monkeypatch.setattr(owner, name, spy)
    real_replace = os.replace

    def replace(src, dst, *args, **kwargs):
        replaced.append(Path(dst).name)
        return real_replace(src, dst, *args, **kwargs)

    monkeypatch.setattr(os, "replace", replace)
    inputs = H.snapshot(case.root)
    case.seed()
    after = H.snapshot(case.root)
    assert all(after[name] == data for name, data in inputs.items())   # manifest, GPX, reserved file intact
    assert removed == ["remove:store.lock"] and replaced == ["store.json"]
