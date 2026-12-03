"""ING-2 (Issue #80): the history store, the Profile update and reading it back (SPEC-ING v1, §6.2
AC(1) to AC(9), AC(11), AC(12); DD-ING-5 to DD-ING-10). The seed command is in
`tests/test_history_seed.py`.

All GPX bytes are synthetic and built in memory (`tests/history_synthetic.py`): coordinates next to
10 deg N, 20 deg E and times in 2030. Every store folder is under `tmp_path`; no `.gpx` file is read
from or added to the repository.
"""
from __future__ import annotations

import ast
import dataclasses
import datetime as dt
import io
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import history_synthetic as H
from moto_copilot.contracts import validate_derived_segments
from moto_copilot.history import store as S
from moto_copilot.history.ledger import StoreFormatError, StoreState, TripEntry, dump_store, parse_store
from moto_copilot.history.reading import REASONS, content_sha256, read_upload, trimmed_track
from moto_copilot.history.store import (MIN_SEGMENTS, CurrentPace, ProfileStore, StoreBusy, StoreInconsistent,
                                        UpdateRefused, UpdateResult)
from moto_copilot.ingest import build_rows, read_gpx, to_public
from moto_copilot.pace import build_pace_table, compute_eta

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
HISTORY_DIR = SRC_DIR / "moto_copilot" / "history"
UTC = dt.timezone.utc
NOW = dt.datetime(2030, 6, 1, 1, 0, 0, tzinfo=UTC)
HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def later(days: int) -> dt.datetime:
    return NOW + dt.timedelta(days=days)


def small(n: int, **kwargs) -> bytes:
    """A usable synthetic ride of 9 km (about 5 timed segments)."""
    return H.curved_gpx(n, 9000.0, **kwargs)


def big(n: int, rate: float = 0.0, speed: float = 25.0, stop_s: int = 0) -> bytes:
    """A synthetic ride of 44 km (40 segments after trimming), one curvature, an optional short stop."""
    return H.curved_gpx(n, 44000.0, turn_deg_per_km=rate, speed=speed,
                        stop_at_m=20000.0 if stop_s else None, stop_s=stop_s)


def sparse(n: int) -> bytes:
    """A synthetic ride recorded every 20 s: every segment is suspect, none is a timed segment."""
    return H.curved_gpx(n, 9000.0, every_s=20)


def big_batch() -> list[bytes]:
    """Three rides in three curvature categories, with other speeds and stops (DD-ING-6 test data)."""
    return [big(1, 0.0, 25.0), big(2, 200.0, 20.0, stop_s=60), big(3, 500.0, 15.0, stop_s=90)]


def new_store(tmp_path, name: str = "synthetic-store") -> ProfileStore:
    folder = tmp_path / name
    folder.mkdir()
    return ProfileStore.create(folder)


def folder_of(store: ProfileStore) -> Path:
    return store._dir


def state_of(store: ProfileStore) -> StoreState:
    return parse_store((folder_of(store) / "store.json").read_bytes())


def write_state(store: ProfileStore, state: StoreState) -> None:
    """Replace `store.json` as a seed would have written it (test set-up only)."""
    (folder_of(store) / "store.json").write_bytes(dump_store(state))


def expected_rows(datas_by_id: dict[str, bytes]) -> list[dict]:
    """Public rows rebuilt independently: `read_gpx`, `build_rows` with the real trip id, `to_public`."""
    rows = []
    for trip_id in sorted(datas_by_id):
        points, _ = read_gpx(io.BytesIO(datas_by_id[trip_id]))
        private, _ = build_rows(points, trip_id=trip_id, trip_role="pace", route_id=None)
        rows += to_public(private)
    return rows


def ids_by_hash(datas: list[bytes], first: int = 1) -> dict[str, bytes]:
    """The trip ids an empty list gives a batch of new files: in increasing content hash order."""
    ordered = sorted(datas, key=content_sha256)
    return {f"T{first + k:03d}": data for k, data in enumerate(ordered)}


# ================================================================ AC(1) create and open

def test_ac1_create_refuses_a_missing_or_non_empty_folder(tmp_path):
    with pytest.raises(FileNotFoundError) as caught:
        ProfileStore.create(tmp_path / "synthetic-missing")
    assert not (tmp_path / "synthetic-missing").exists()
    assert str(tmp_path) not in str(caught.value)
    for content in ("file", "folder"):
        folder = tmp_path / f"synthetic-{content}"
        folder.mkdir()
        if content == "file":
            (folder / "synthetic-note.txt").write_bytes(b"x")
        else:
            (folder / "synthetic-sub").mkdir()
        before = sorted(p.name for p in folder.iterdir())
        with pytest.raises(FileExistsError) as caught:
            ProfileStore.create(folder)
        assert sorted(p.name for p in folder.iterdir()) == before
        assert str(folder) not in str(caught.value)
    (tmp_path / "synthetic-a-file").write_bytes(b"")
    with pytest.raises(FileNotFoundError):
        ProfileStore.create(tmp_path / "synthetic-a-file")


def test_ac1_create_makes_an_empty_store_that_opens(tmp_path):
    store = new_store(tmp_path)
    folder = folder_of(store)
    assert sorted(p.name for p in folder.iterdir()) == ["gpx", "pace", "rows", "store.json"]
    assert all((folder / name).is_dir() and not any((folder / name).iterdir()) for name in ("gpx", "rows", "pace"))
    assert (folder / "store.json").read_bytes() == dump_store(StoreState(None, ()))
    opened = ProfileStore.open(folder)
    assert opened.current() is None and opened.tracks([]) == {}
    assert opened.status() == S.StoreStatus(pace=0, holdout=0, excluded=0, unknown_hash=0)
    assert repr(opened) == "ProfileStore()"
    with pytest.raises(TypeError):
        ProfileStore(folder)


BAD_STORE_FILES = {
    "not json": b"{",
    "not utf-8": '{"format": "moto-history-store/1", "pace_version": null, "trips": [], "x": "é"}'.encode("latin-1"),
    "extra key": b'{"format": "moto-history-store/1", "pace_version": null, "trips": [], "extra": 1}\n',
    "duplicate key": b'{"format": "moto-history-store/1", "pace_version": null, "pace_version": null, "trips": []}\n',
    "other format": b'{"format": "moto-history-store/2", "pace_version": null, "trips": []}\n',
    "version without pace trip": b'{"format": "moto-history-store/1", "pace_version": "user-01", "trips": []}\n',
}


@pytest.mark.parametrize("case", sorted(BAD_STORE_FILES))
def test_ac1_open_refuses_a_store_json_that_breaks_the_format(tmp_path, case):
    store = new_store(tmp_path)
    (folder_of(store) / "store.json").write_bytes(BAD_STORE_FILES[case])
    with pytest.raises(StoreFormatError) as caught:
        ProfileStore.open(folder_of(store))
    assert caught.value.__cause__ is None and str(tmp_path) not in str(caught.value)
    with pytest.raises(StoreFormatError):
        store.current()


def test_ac1_open_refuses_a_folder_without_a_store(tmp_path):
    with pytest.raises(FileNotFoundError):
        ProfileStore.open(tmp_path)
    store = new_store(tmp_path)
    (folder_of(store) / "rows").rmdir()
    with pytest.raises(StoreInconsistent):
        ProfileStore.open(folder_of(store))


# ================================================================ AC(2) the first update

def test_ac2_the_first_update_writes_hash_named_pace_files_rows_pace_table_and_store_json(tmp_path):
    store = new_store(tmp_path)
    datas = big_batch()
    result = store.update(datas, now=NOW)
    assert isinstance(result, UpdateResult)
    assert result.verdicts == ("accepted",) * 3 and result.added == 3 and result.skipped == 0
    assert result.skipped_reserved == 0 and dict(result.unreadable) == {reason: 0 for reason in REASONS}
    assert result.pace_version == "user-01"
    folder = folder_of(store)
    gpx = {p.name: p.read_bytes() for p in (folder / "gpx").iterdir()}
    assert gpx == {f"{content_sha256(data)}.gpx": data for data in datas}
    assert sorted(p.name for p in (folder / "rows").iterdir()) == ["user-01.json"]
    assert sorted(p.name for p in (folder / "pace").iterdir()) == ["user-01.json"]
    assert sorted(p.name for p in folder.iterdir()) == ["gpx", "pace", "rows", "store.json"]
    state = state_of(store)
    assert state.pace_version == "user-01"
    by_id = ids_by_hash(datas)
    assert [(e.trip_id, e.trip_role, e.origin, e.content_sha256) for e in state.trips] == [
        (trip_id, "pace", "upload", content_sha256(data)) for trip_id, data in by_id.items()]
    assert all(e.track_sha256 == read_upload(by_id[e.trip_id]).track_sha256 for e in state.trips)
    rows_file = json.loads((folder / "rows" / "user-01.json").read_text(encoding="utf-8"))
    assert list(rows_file) == ["format", "pace_version", "derived_segments"]
    assert rows_file["format"] == "moto-history-rows/1" and rows_file["pace_version"] == "user-01"
    pace_file = json.loads((folder / "pace" / "user-01.json").read_text(encoding="utf-8"))
    assert pace_file["pace_header"]["pace_version"] == "user-01"
    assert not (folder / "store.lock").exists()


def test_ac2_the_pace_table_equals_build_pace_table_on_the_same_rows(tmp_path):
    store = new_store(tmp_path)
    datas = big_batch()
    store.update(datas, now=NOW)
    current = store.current()
    assert isinstance(current, CurrentPace)
    by_id = ids_by_hash(datas)
    rows = expected_rows(by_id)
    assert current.rows == rows and validate_derived_segments(rows, "public") == []
    assert all("start_time" not in row for row in current.rows)
    header, categories = build_pace_table(rows, sorted(by_id), pace_version="other", min_segments=MIN_SEGMENTS,
                                          built_at=later(5))
    skip = ("pace_version", "built_at")
    assert {k: v for k, v in current.header.items() if k not in skip} == {k: v for k, v in header.items() if k not in skip}
    assert ([{k: v for k, v in c.items() if k != "pace_version"} for c in current.categories]
            == [{k: v for k, v in c.items() if k != "pace_version"} for c in categories])
    assert current.header["min_segments"] == MIN_SEGMENTS == 30
    # the comparison is not vacuous: every category has a speed, the speeds differ, a stop ratio is above 0
    speeds = [c["speed_kmh"] for c in current.categories]
    assert None not in speeds and len(set(speeds)) == 3
    assert any(c["stop_ratio"] > 0 for c in current.categories)
    assert current.header["trip_ids"] == sorted(by_id) and current.header["pace_version"] == "user-01"


# ================================================================ AC(3) a second update

def test_ac3_a_new_file_and_a_renamed_old_one_build_user_02_and_keep_the_trip_ids(tmp_path):
    store = new_store(tmp_path)
    first = [small(1), small(2), small(3)]
    store.update(first, now=NOW)
    before_state = state_of(store)
    before_files = H.snapshot(folder_of(store))
    new = small(4)
    result = store.update([first[1], new], now=later(1))     # the old file under another name: same bytes
    assert result.verdicts == ("content", "accepted") and result.added == 1 and result.skipped == 1
    assert result.pace_version == "user-02"
    state = state_of(store)
    assert state.trips[:3] == before_state.trips                # existing ids and values unchanged
    assert [(e.trip_id, e.content_sha256) for e in state.trips[3:]] == [("T004", content_sha256(new))]
    after = H.snapshot(folder_of(store))
    for name, data in before_files.items():
        if name != "store.json":
            assert after[name] == data, name                   # nothing written before is changed
    assert set(after) - set(before_files) == {f"gpx/{content_sha256(new)}.gpx", "rows/user-02.json",
                                              "pace/user-02.json"}
    assert store.current().header["trip_ids"] == ["T001", "T002", "T003", "T004"]
    assert store.current().rows == expected_rows({**ids_by_hash(first), "T004": new})


def test_ac3_only_duplicates_add_nothing_and_change_no_byte(tmp_path):
    store = new_store(tmp_path)
    first = [small(1), small(2)]
    store.update(first, now=NOW)
    before = H.snapshot(folder_of(store))
    same_track = H.curved_gpx(1, 9000.0, style="pretty")      # same points, other bytes
    assert content_sha256(same_track) != content_sha256(first[0])
    result = store.update([first[0], same_track, first[1]], now=later(1))
    assert result.verdicts == ("content", "track", "content")
    assert result.added == 0 and result.skipped == 3 and result.pace_version is None
    assert H.snapshot(folder_of(store)) == before
    assert store.current().header["pace_version"] == "user-01"


def test_ac3_unreadable_files_are_counted_and_not_stored(tmp_path):
    store = new_store(tmp_path)
    result = store.update([b"not xml", small(1), H.curved_gpx(2, 3000.0),
                           H.gpx_bytes(H.ride(9000.0), with_time=False)], now=NOW)
    assert result.verdicts == ("not_gpx", "accepted", "too_short", "no_timed_points")
    assert dict(result.unreadable) == {"too_large": 0, "not_gpx": 1, "no_timed_points": 1, "too_short": 1}
    assert [p.name for p in (folder_of(store) / "gpx").iterdir()] == [f"{content_sha256(small(1))}.gpx"]


# ================================================================ AC(4) reserved entries

def reserved_store(tmp_path, holdout: bytes, excluded: bytes, *, upper: bool = False) -> ProfileStore:
    store = new_store(tmp_path)
    hold = content_sha256(holdout)
    write_state(store, StoreState(None, (
        TripEntry("T003", "holdout", hold.upper() if upper else hold, None, "seed"),
        TripEntry("T005", "holdout", None, None, "seed"),
        TripEntry("T007", "excluded", content_sha256(excluded), None, "seed"))))
    return store


@pytest.mark.parametrize("upper", [False, True])
def test_ac4_files_with_the_bytes_of_reserved_entries_are_skipped_and_never_stored(tmp_path, upper):
    held, dropped, new = small(1), small(2), small(3)
    store = reserved_store(tmp_path, held, dropped, upper=upper)
    result = store.update([held, new, dropped], now=NOW)
    assert result.verdicts == ("reserved", "accepted", "reserved")
    assert result.skipped == 2 and result.skipped_reserved == 2 and result.added == 1
    folder = folder_of(store)
    assert [p.name for p in (folder / "gpx").iterdir()] == [f"{content_sha256(new)}.gpx"]
    state = state_of(store)
    assert state.pace_trip_ids == ("T008",)                     # numbered after T007, the largest of all roles
    assert [(e.trip_id, e.trip_role) for e in state.trips] == [("T003", "holdout"), ("T005", "holdout"),
                                                                ("T007", "excluded"), ("T008", "pace")]
    current = store.current()
    assert current.header["trip_ids"] == ["T008"]
    assert {row["trip_id"] for row in current.rows} == {"T008"}
    for trip_id in ("T003", "T005", "T007"):
        with pytest.raises(ValueError) as caught:
            store.tracks([trip_id])
        assert trip_id not in str(caught.value)
    with pytest.raises(ValueError):
        store.tracks(["T008", "T003"])
    assert list(store.tracks(["T008"])) == ["T008"]


# ================================================================ AC(5) failures between the steps

def _fail_on(monkeypatch, step: str, *, at_call: int = 1):
    """Make one write step fail with an OSError (a full disk, a removed drive)."""
    calls = {"n": 0}
    if step in ("gpx", "rows"):
        real = S._write_new

        def failing(path, data):
            if path.parent.name == step:
                calls["n"] += 1
                if calls["n"] == at_call:
                    raise OSError("synthetic failure")
            return real(path, data)

        monkeypatch.setattr(S, "_write_new", failing)
    elif step == "pace_table":
        def failing(*args, **kwargs):
            raise OSError("synthetic failure")

        monkeypatch.setattr(S, "create_pace_table", failing)
    elif step == "replace":
        def failing(*args, **kwargs):
            raise OSError("synthetic failure")

        monkeypatch.setattr(os, "replace", failing)
    else:
        raise ValueError(step)


@pytest.mark.parametrize("step", ["gpx", "rows", "pace_table", "replace"])
def test_ac5_a_failure_at_any_step_leaves_store_json_and_the_current_table_unchanged(tmp_path, monkeypatch, step):
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    previous = store.current()
    before_json = (folder_of(store) / "store.json").read_bytes()
    batch = [small(2), small(3)]
    with monkeypatch.context() as patch:
        _fail_on(patch, step, at_call=2 if step == "gpx" else 1)  # gpx: the second new file fails
        with pytest.raises(OSError) as caught:
            store.update(batch, now=later(1))
    assert str(caught.value) == "the history store could not be written" and caught.value.__cause__ is None
    assert (folder_of(store) / "store.json").read_bytes() == before_json
    assert not (folder_of(store) / "store.lock").exists()
    if step == "replace":
        # the new pace table exists but store.json does not name it: never a mixed state
        assert (folder_of(store) / "pace" / "user-02.json").exists()
        with pytest.raises(StoreInconsistent) as inconsistent:
            store.current()
        assert inconsistent.value.check == "version"
    else:
        assert store.current() == previous
    # the next update of the same files succeeds and the store is consistent again
    result = store.update(batch, now=later(2))
    assert result.added == 2
    current = store.current()
    assert current.header["pace_version"] == result.pace_version == ("user-03" if step == "replace" else "user-02")
    assert current.header["trip_ids"] == ["T001", "T002", "T003"]
    assert current.rows == expected_rows({"T001": small(1), **ids_by_hash(batch, first=2)})
    assert sorted(store.tracks(["T001", "T002", "T003"])) == ["T001", "T002", "T003"]


def test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed(tmp_path, monkeypatch):
    """The rows file a failed update left for version N holds other trips than a different batch:
    it is neither overwritten nor used. The update refuses and changes nothing (worklog C-1)."""
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    with monkeypatch.context() as patch:
        _fail_on(patch, "pace_table")
        with pytest.raises(OSError):
            store.update([small(2)], now=later(1))
    before = H.snapshot(folder_of(store))
    with pytest.raises(StoreInconsistent) as caught:
        store.update([H.curved_gpx(3, 12000.0)], now=later(2))
    assert caught.value.check == "rows"
    assert H.snapshot(folder_of(store)) == before
    assert store.current().header["pace_version"] == "user-01"


def test_ac5_a_refused_update_writes_nothing(tmp_path):
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    write_state(store, dataclasses.replace(state_of(store), trips=state_of(store).trips + tuple(
        TripEntry(f"T{n:03d}", "holdout", None, None, "seed") for n in (998,))))
    before = H.snapshot(folder_of(store))
    with pytest.raises(UpdateRefused) as caught:
        store.update([small(2), small(3)], now=later(1))
    assert caught.value.reason == "trip_id_exhausted"
    assert H.snapshot(folder_of(store)) == before


# ================================================================ AC(6) the lock

def test_ac6_a_lock_makes_every_read_and_update_busy_and_nothing_is_written(tmp_path):
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    (folder_of(store) / "store.lock").write_bytes(b"")
    before = H.snapshot(folder_of(store))
    for call in (lambda: store.update([small(2)], now=later(1)), store.current, store.status,
                 lambda: store.tracks(["T001"])):
        with pytest.raises(StoreBusy) as caught:
            call()
        assert str(caught.value) == "the history store is being updated"
    assert H.snapshot(folder_of(store)) == before               # the existing lock is not removed either
    (folder_of(store) / "store.lock").unlink()
    assert store.current().header["pace_version"] == "user-01"


def test_ac6_the_lock_exists_during_an_update_and_is_removed_after_success_and_failure(tmp_path, monkeypatch):
    store = new_store(tmp_path)
    lock = folder_of(store) / "store.lock"
    seen = []
    real = S.read_upload

    def watching(data, **kwargs):
        seen.append(lock.exists())
        return real(data, **kwargs)

    monkeypatch.setattr(S, "read_upload", watching)
    store.update([small(1)], now=NOW)
    assert seen and all(seen) and not lock.exists()
    other = new_store(tmp_path, "synthetic-other")
    with pytest.raises(UpdateRefused):
        other.update([sparse(5)], now=NOW)
    assert not (folder_of(other) / "store.lock").exists()
    with monkeypatch.context() as patch:
        _fail_on(patch, "replace")
        with pytest.raises(OSError):
            store.update([small(2)], now=later(1))
    assert not lock.exists()
    store.update([], now=later(2))
    assert not lock.exists()


# ================================================================ AC(7) consistency of what is read

def _two_version_store(tmp_path) -> ProfileStore:
    store = new_store(tmp_path)
    store.update([small(1), small(2)], now=NOW)
    return store


def test_ac7_an_orphan_newer_pace_table_is_inconsistent(tmp_path):
    store = _two_version_store(tmp_path)
    pace_dir = folder_of(store) / "pace"
    document = json.loads((pace_dir / "user-01.json").read_text(encoding="utf-8"))
    document["pace_header"]["pace_version"] = "user-02"
    document["pace_header"]["built_at"] = "2030-06-02T09:00:00+08:00"
    for category in document["pace_categories"]:
        category["pace_version"] = "user-02"
    (pace_dir / "user-02.json").write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(StoreInconsistent) as caught:
        store.current()
    assert caught.value.check == "version"
    with pytest.raises(StoreInconsistent):
        store.tracks(["T001"])


def _edit_json(path: Path, change) -> None:
    document = json.loads(path.read_text(encoding="utf-8"))
    change(document)
    path.write_text(json.dumps(document), encoding="utf-8")


CORRUPTIONS = {
    "header trip_ids": ("pace/user-01.json", lambda d: d["pace_header"].update(trip_ids=["T001"]), "trip_ids"),
    "header pace_version": ("pace/user-01.json", lambda d: d["pace_header"].update(pace_version="user-09"), "pace_table"),
    "category speed": ("pace/user-01.json", lambda d: d["pace_categories"][0].update(speed_kmh=-1.0), "pace_table"),
    "rows version": ("rows/user-01.json", lambda d: d.update(pace_version="user-09"), "version"),
    "rows format": ("rows/user-01.json", lambda d: d.update(format="moto-history-rows/2"), "rows"),
    "rows extra key": ("rows/user-01.json", lambda d: d.update(extra=1), "rows"),
    "rows of one trip only": ("rows/user-01.json",
                              lambda d: d.update(derived_segments=[r for r in d["derived_segments"]
                                                                   if r["trip_id"] == "T001"]), "trip_ids"),
    "rows of another trip": ("rows/user-01.json",
                             lambda d: [r.update(trip_id="T009") for r in d["derived_segments"]
                                        if r["trip_id"] == "T002"], "trip_ids"),
    "rows break contract 1": ("rows/user-01.json",
                              lambda d: d["derived_segments"][0].update(length_m="long"), "rows"),
}


@pytest.mark.parametrize("case", sorted(CORRUPTIONS))
def test_ac7_a_pace_table_or_rows_file_that_disagrees_is_inconsistent(tmp_path, case):
    store = _two_version_store(tmp_path)
    name, change, check = CORRUPTIONS[case]
    _edit_json(folder_of(store) / name, change)
    with pytest.raises(StoreInconsistent) as caught:
        store.current()
    assert caught.value.check == check
    assert str(caught.value) == f"the history store is not consistent (check: {check})"


@pytest.mark.parametrize("damage", ["missing rows", "missing pace table", "broken pace json"])
def test_ac7_a_missing_or_broken_file_is_inconsistent(tmp_path, damage):
    store = _two_version_store(tmp_path)
    folder = folder_of(store)
    if damage == "missing rows":
        (folder / "rows" / "user-01.json").unlink()
    elif damage == "missing pace table":
        (folder / "pace" / "user-01.json").unlink()
    else:
        (folder / "pace" / "user-01.json").write_bytes(b"{")
    with pytest.raises(StoreInconsistent):
        store.current()


@pytest.mark.parametrize("damage", ["changed", "missing"])
def test_ac7_changed_stored_gpx_bytes_make_tracks_and_the_next_update_fail(tmp_path, damage):
    store = _two_version_store(tmp_path)
    target = folder_of(store) / "gpx" / f"{state_of(store).trips[0].content_sha256}.gpx"
    if damage == "changed":
        target.write_bytes(target.read_bytes().replace(b"synthetic", b"Synthetic", 1))
    else:
        target.unlink()
    with pytest.raises(StoreInconsistent) as caught:
        store.tracks([state_of(store).trips[0].trip_id])
    assert caught.value.check == "gpx"
    before = H.snapshot(folder_of(store))
    with pytest.raises(StoreInconsistent) as caught:
        store.update([small(3)], now=later(1))
    assert caught.value.check == "gpx"
    assert H.snapshot(folder_of(store)) == before
    assert store.current().header["pace_version"] == "user-01"   # the table itself is still consistent


# ================================================================ AC(8) no pace table and UNKNOWN categories

def test_ac8_without_a_timed_segment_the_update_is_refused_and_nothing_written(tmp_path):
    store = new_store(tmp_path)
    before = H.snapshot(folder_of(store))
    read = read_upload(sparse(1))
    assert read.readable and all(row["quality"] == "suspect" for row in read.rows)
    with pytest.raises(UpdateRefused) as caught:
        store.update([sparse(1), sparse(2)], now=NOW)
    assert caught.value.reason == "no_timed_segment" and caught.value.__cause__ is None
    assert H.snapshot(folder_of(store)) == before and store.current() is None


def test_ac8_a_file_without_timed_segments_joins_an_existing_table(tmp_path):
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    result = store.update([sparse(2)], now=later(1))
    assert result.added == 1 and result.pace_version == "user-02"
    assert store.current().header["trip_ids"] == ["T001", "T002"]


def _route(categories: list[str]) -> tuple[dict, list[dict], list[dict]]:
    segments = [{"route_id": "R90", "seg_index": i, "length_m": 1000.0, "cum_length_m": 1000.0 * (i + 1),
                 "seg_category": category, "end_lat": 10.0, "end_lon": 20.0 + 0.01 * (i + 1)}
                for i, category in enumerate(categories)]
    route = {"route_id": "R90", "name": "synthetic route", "n_segments": len(categories),
             "total_length_m": 1000.0 * len(categories), "catalog_version": "catalog-synthetic"}
    checkpoints = [{"checkpoint_id": "R90-CP01", "route_id": "R90", "kind": "start", "after_seg_count": 0},
                   {"checkpoint_id": "R90-CP09", "route_id": "R90", "kind": "end",
                    "after_seg_count": len(categories)}]
    return route, segments, checkpoints


def test_ac8_one_file_with_one_sufficient_category_builds_a_table_and_other_categories_are_unknown(tmp_path):
    store = new_store(tmp_path)
    store.update([big(1)], now=NOW)                             # one straight ride: one category only
    current = store.current()
    with_speed = [c["seg_category"] for c in current.categories if c["speed_kmh"] is not None]
    assert len(with_speed) == 1
    assert [c["n_segments"] for c in current.categories if c["seg_category"] == with_speed[0]] == [40]
    without = [c["seg_category"] for c in current.categories if c["speed_kmh"] is None]
    assert len(without) == 2 and all(c["stop_ratio"] is None for c in current.categories
                                     if c["seg_category"] in without)
    kwargs = dict(plan_id="P-SYN", departure_time=later(30), breaks=[], computed_at=later(29))
    header, rows = compute_eta(*_route([with_speed[0], without[0], with_speed[0]]), current.header,
                               current.categories, **kwargs)
    assert header["status"] == "unknown" and all(row["eta_typ"] is None and row["eta_safe"] is None for row in rows)
    header, rows = compute_eta(*_route([with_speed[0]] * 3), current.header, current.categories, **kwargs)
    assert header["status"] == "ok" and all(row["eta_safe"] is not None for row in rows)


# ================================================================ AC(9) tracks

def test_ac9_tracks_are_the_trimmed_tracks_of_the_stored_files(tmp_path):
    store = new_store(tmp_path)
    datas = [H.curved_gpx(1, 9000.0, stop_at_m=4000.0, stop_s=120), small(2)]
    store.update(datas, now=NOW)
    store.update([small(3)], now=later(1))
    by_id = {**ids_by_hash(datas), "T003": small(3)}
    got = store.tracks(["T003", "T001", "T002", "T001"])
    assert list(got) == ["T003", "T001", "T002"]
    for trip_id, data in by_id.items():
        points, _ = read_gpx(io.BytesIO(data))
        assert got[trip_id] == trimmed_track(points)
        assert len(got[trip_id]) < len(points)                  # both ends trimmed
    stopped = got[[t for t, d in by_id.items() if d == datas[0]][0]]
    assert any(a.lat == b.lat and a.lon == b.lon for a, b in zip(stopped, stopped[1:]))  # standing points kept


@pytest.mark.parametrize("request_ids", [["T004"], ["T001", "T999"], [1], [None], ["t001"]])
def test_ac9_tracks_accepts_only_trips_of_the_current_table(tmp_path, request_ids):
    store = new_store(tmp_path)
    store.update([small(1), small(2)], now=NOW)
    with pytest.raises(ValueError) as caught:
        store.tracks(request_ids)
    assert str(caught.value) == "a requested trip is not a trip of the current pace table"
    with pytest.raises(TypeError):
        store.tracks("T001")


# ================================================================ AC(11) nothing deleted or overwritten

class _Removals:
    """Records every delete, rename and replace while active (and lets them happen)."""

    def __init__(self, monkeypatch):
        self.removed: list[str] = []
        self.replaced: list[tuple[str, str]] = []
        for owner, name in ((os, "remove"), (os, "unlink"), (os, "rmdir"), (os, "rename"), (shutil, "rmtree"),
                            (Path, "unlink"), (Path, "rmdir"), (Path, "rename")):
            real = getattr(owner, name)

            def spy(*args, _real=real, _name=name, **kwargs):
                self.removed.append(f"{_name}:{Path(args[0]).name}")
                return _real(*args, **kwargs)

            monkeypatch.setattr(owner, name, spy)
        real_replace = os.replace

        def replace(src, dst, *args, **kwargs):
            self.replaced.append((Path(src).name, Path(dst).name))
            return real_replace(src, dst, *args, **kwargs)

        monkeypatch.setattr(os, "replace", replace)


@pytest.mark.parametrize("target", ["gpx", "rows"])
def test_ac11_a_file_already_at_a_target_name_with_other_bytes_is_never_overwritten(tmp_path, target):
    store = new_store(tmp_path)
    store.update([small(1)], now=NOW)
    new = small(2)
    name = {"gpx": f"gpx/{content_sha256(new)}.gpx", "rows": "rows/user-02.json"}[target]
    (folder_of(store) / name).write_bytes(b"synthetic leftover")
    before = H.snapshot(folder_of(store))
    with pytest.raises(StoreInconsistent) as caught:
        store.update([new], now=later(1))
    assert caught.value.check == target
    assert H.snapshot(folder_of(store)) == before


def test_ac11_no_file_is_deleted_or_overwritten_except_store_json_and_the_lock(tmp_path, monkeypatch):
    folder = tmp_path / "synthetic-store"
    folder.mkdir()
    watch = _Removals(monkeypatch)
    store = ProfileStore.create(folder)
    steps = [lambda: store.update([small(1), small(2), b"not xml"], now=NOW),
             lambda: store.update([small(1)], now=later(1)),
             lambda: store.update([small(3), H.curved_gpx(2, 9000.0, style="pretty")], now=later(2)),
             lambda: store.update([sparse(9)], now=later(3)),
             lambda: store.current(), lambda: store.tracks(["T001", "T003"]), lambda: store.status()]
    for step in steps:
        before = H.snapshot(folder)
        step()
        after = H.snapshot(folder)
        for name, data in before.items():
            if name != "store.json":
                assert after.get(name) == data, name            # never deleted, never rewritten
    # a failing update is checked the same way
    before = H.snapshot(folder)
    with monkeypatch.context() as patch:
        _fail_on(patch, "pace_table")
        with pytest.raises(OSError):
            store.update([small(4)], now=later(4))
    assert all(H.snapshot(folder).get(name) == data for name, data in before.items())
    assert set(watch.removed) == {"remove:store.lock"}
    assert len(watch.removed) == 5                               # one lock per update that took it
    assert {dst for _, dst in watch.replaced} == {"store.json"}
    assert all(re.fullmatch(r"store\.json\..+\.tmp", src) for src, _ in watch.replaced)
    assert len(watch.replaced) == 3                              # one per update that added a trip


# ================================================================ AC(12) imports, environment, network, messages

def _imports(path: Path) -> list[tuple[int, str]]:
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found += [(0, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found.append((node.level, node.module or ""))
    return found


def _absolute(level: int, name: str) -> str:
    if level == 0:
        return name
    package = ["moto_copilot", "history"][:3 - level]
    return ".".join(package + ([name] if name else []))


ALLOWED_OURS = ("moto_copilot.ingest", "moto_copilot.pace", "moto_copilot.contracts", "moto_copilot.history")
FORBIDDEN_TOP = ("logging", "http", "urllib", "socket", "ssl", "subprocess", "shutil", "requests", "httpx",
                 "anthropic", "openai", "streamlit", "dotenv")


@pytest.mark.parametrize("name", ["store.py", "__main__.py"])
def test_ac12_imports_by_ast(name):
    found = _imports(HISTORY_DIR / name)
    assert found
    for level, module in found:
        target = _absolute(level, module)
        top = target.split(".")[0]
        if top == "moto_copilot":
            assert target.startswith(ALLOWED_OURS), target
            if target.startswith("moto_copilot.ingest.__main__"):
                assert name == "store.py"                       # only the seed needs it (DD-ING-1)
        else:
            assert top in sys.stdlib_module_names, target
        assert top not in FORBIDDEN_TOP, target


def test_ac12_store_has_no_environment_log_network_print_or_other_delete_by_ast():
    tree = ast.parse((HISTORY_DIR / "store.py").read_text(encoding="utf-8"))
    attrs = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)]
    calls = [node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)]
    for banned in ("environ", "getenv", "putenv", "getLogger", "urlopen", "unlink", "rmdir", "rmtree", "rename",
                   "truncate", "write_text", "write_bytes", "system", "popen"):
        assert banned not in attrs, banned
    assert attrs.count("remove") == 1 and attrs.count("replace") == 1   # the lock, and store.json
    for banned in ("print", "open", "exec", "eval", "input", "__import__"):
        assert banned not in calls, banned
    main_tree = ast.parse((HISTORY_DIR / "__main__.py").read_text(encoding="utf-8"))
    main_attrs = {node.attr for node in ast.walk(main_tree) if isinstance(node, ast.Attribute)}
    assert not main_attrs & {"environ", "getenv", "getLogger", "remove", "unlink", "write_text", "write_bytes"}


def _fresh_import(statement: str) -> tuple[list[str], list[str]]:
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.contracts, moto_copilot.pace, moto_copilot.ingest\n"
            "before = set(sys.modules)\n"
            f"{statement}\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules),"
            " 'new': sorted(set(sys.modules) - before)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=str(SRC_DIR))
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report["modules"], report["new"]


FORBIDDEN_LOADED = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib.request",
                    "socket", "ssl", "logging", "streamlit", "dotenv", "moto_copilot.planner", "moto_copilot.app",
                    "moto_copilot.kb", "moto_copilot.validator", "moto_copilot.routing", "moto_copilot.routes",
                    "moto_copilot.sources", "moto_copilot.plan", "experiments", "app")


@pytest.mark.parametrize("module", ["moto_copilot.history.store", "moto_copilot.history.__main__"])
def test_ac12_python_isolated_closure(module):
    """Beyond what `contracts`, `pace` and `ingest` load themselves, only the standard library and
    `history` are loaded; `ingest.__main__` is not even loaded until `seed_store` runs."""
    modules, new = _fresh_import(f"import {module}")
    assert module in new
    ours = sorted(m for m in modules if m.split(".")[0] == "moto_copilot")
    assert all(m == "moto_copilot" or m.startswith(ALLOWED_OURS) for m in ours), ours
    assert "moto_copilot.ingest.__main__" not in modules
    outside = [m for m in new if m.split(".")[0] not in sys.stdlib_module_names
               and not m.startswith("moto_copilot.history")]
    assert outside == [], outside
    for name in FORBIDDEN_LOADED:
        assert not any(m == name or m.startswith(name + ".") for m in modules), name


_EVENTS: list | None = None


def _audit(event: str, args: tuple) -> None:
    if _EVENTS is not None and (event.startswith("socket.") or event in ("subprocess.Popen", "os.system",
                                                                         "urllib.Request", "os.putenv",
                                                                         "os.unsetenv")):
        _EVENTS.append(event)


sys.addaudithook(_audit)


class _EnvironWatch:
    """Counts reads of `os.environ` (and so `os.getenv`) while it is active."""

    def __init__(self, monkeypatch):
        self.count = 0
        cls = type(os.environ)
        for name in ("__getitem__", "get", "__contains__", "__iter__", "keys", "items", "copy"):
            real = getattr(cls, name)

            def spy(*args, _real=real, **kwargs):
                self.count += 1
                return _real(*args, **kwargs)

            monkeypatch.setattr(cls, name, spy)


def test_ac12_running_the_store_reads_no_environment_variable_and_makes_no_network_request(tmp_path, monkeypatch):
    folder = tmp_path / "synthetic-store"
    folder.mkdir()
    datas = [small(1), small(2), b"not xml"]
    global _EVENTS
    watch = _EnvironWatch(monkeypatch)
    _EVENTS = []
    try:
        store = ProfileStore.create(folder)
        store.update(datas, now=NOW)
        store.update([small(3)], now=later(1))
        current = store.current()
        tracks = store.tracks(["T001"])
        status = store.status()
        empty = tmp_path / "synthetic-empty"
        empty.mkdir()
        with pytest.raises(UpdateRefused):
            ProfileStore.create(empty).update([sparse(7)], now=later(2))
        reopened = ProfileStore.open(folder)
        text = repr(store) + repr(current) + repr(status) + repr(reopened)
    finally:
        events, _EVENTS = _EVENTS, None
        environ_reads = watch.count
    assert events == [] and environ_reads == 0
    assert current is not None and tracks and text


def test_ac12_the_watchers_see_an_environment_read_and_a_socket(monkeypatch):
    global _EVENTS
    watch = _EnvironWatch(monkeypatch)
    _EVENTS = []
    try:
        os.environ.get("PATH")
        import socket
        socket.getaddrinfo("localhost", None)
    finally:
        events, _EVENTS = _EVENTS, None
    assert watch.count >= 1 and any(event.startswith("socket.") for event in events)


def _private_parts(tmp_path: Path, datas: list[bytes]) -> list[str]:
    hashes = [content_sha256(data) for data in datas] + [read_upload(d).track_sha256 for d in datas]
    return [str(tmp_path), tmp_path.name, "synthetic-", "2030", "10.0", "20.0", *[h for h in hashes if h]]


def test_ac12_errors_and_reprs_hold_no_path_or_value(tmp_path, monkeypatch):
    datas = [small(1), small(2)]
    store = new_store(tmp_path)
    store.update(datas, now=NOW)
    caught: list[BaseException] = []

    def collect(call):
        try:
            call()
        except Exception as error:  # noqa: BLE001 - every error is inspected below
            caught.append(error)
        else:
            raise AssertionError("expected an error")

    collect(lambda: ProfileStore.create(tmp_path / "synthetic-missing"))
    collect(lambda: ProfileStore.create(folder_of(store)))
    collect(lambda: ProfileStore.open(tmp_path / "synthetic-missing"))
    collect(lambda: store.tracks(["T001", "T777"]))
    collect(lambda: new_store(tmp_path, "synthetic-x").update([sparse(3)], now=NOW))
    with monkeypatch.context() as patch:
        _fail_on(patch, "replace")
        collect(lambda: store.update([small(4)], now=later(1)))
    collect(store.current)                                          # the orphan user-02 left above
    (folder_of(store) / "store.lock").write_bytes(b"")
    collect(store.current)
    (folder_of(store) / "store.lock").unlink()
    gpx = next((folder_of(store) / "gpx").iterdir())
    gpx.write_bytes(gpx.read_bytes() + b" ")
    collect(lambda: store.update([small(5)], now=later(2)))
    collect(lambda: store.update([small(5)], now=dt.datetime(2030, 6, 1)))   # a naive time
    assert {type(error).__name__ for error in caught} >= {"FileNotFoundError", "FileExistsError", "ValueError",
                                                           "UpdateRefused", "OSError", "StoreInconsistent",
                                                           "StoreBusy"}
    parts = _private_parts(tmp_path, datas + [small(3), small(4), small(5)])
    for error in caught:
        text = str(error) + repr(error)
        assert not any(part in text for part in parts), (type(error).__name__, text)
        assert HEX64.search(text) is None and re.search(r"T[0-9]{3}", text) is None, text
        assert error.__cause__ is None and (error.__context__ is None or error.__suppress_context__), text
    result = store.update([], now=later(3))
    for value in (store, result, UpdateResult(("accepted",), 1, 0, 0, {r: 0 for r in REASONS}, "user-01")):
        assert not any(part in repr(value) for part in parts)
