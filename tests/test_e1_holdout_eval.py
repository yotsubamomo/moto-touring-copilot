"""E1-6 (Issue #22): the isolated holdout evaluation `experiments/e1_lite/holdout_eval.py`.

SPEC-E1 IS-1 to IS-7, E1-6 AC(1) to AC(7); CL-E1-1 (R-22-1 to R-22-3), CL-E1-4 (R-22-4), CL-E1-6
(R-22-5), CL-E1-7 (R-22-6), CL-E1-16 (R-22-7), CL-E1-18 (R-22-8, R-22-9), CL-E1-19 (R-22-10, R-22-11),
CL-E1-20 (R-22-12), CL-E1-22 (R-22-14 to R-22-17), CL-E1-23 (R-22-19, R-22-20); R2-22-01 and the FA
ruling ruling-20261119-issue22-c1 (cycle 2). The unpaired surrogates in landmark names and sources are
invented synthetic values written as JSON escapes.

Everything here is synthetic. The GPX files are generated zig-zag tracks near 0 deg N, 0 deg E with
placeholder times in the year 2000, written to pytest's temporary directory. Trip codes (T1xx pace,
T2xx holdout, T301 excluded, T401 another role) are invented and are not the real holdout list. The
holdout tracks reuse the generated pace geometry (T201, T203) or that geometry moved 20 km south
(T202), so that one is unfamiliar. The two "landmarks" are invented names at invented positions next
to one generated track. The freeze manifest is produced by E1-3 (`freeze.py`) from rows that
`ingest.build_rows` built from the synthetic GPX; the "repository" (plan and FM-6 code) is synthetic
too. Every input and output lives in pytest's temporary directory; nothing is written to
`experiments/freeze/`. No test opens a network connection. Which files are opened is observed with a
Python audit hook on the "open" event and with a counting `read_gpx`; which entries are stat-ed with
spies on `os.stat`, `os.lstat` and the short-name lookup. Any number seen here is not an E1 Lite result.
"""
from __future__ import annotations

import ast
import dataclasses
import datetime as dt
import errno
import importlib.util
import io
import json
import math
import os
import re
import shutil
import socket
import stat
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.contracts import validate_derived_segments, validate_public_private_pair
from moto_copilot.ingest import IngestParams, build_rows, read_gpx, to_public
from moto_copilot.ingest import __main__ as ingest_cli
import moto_copilot.pace.table as pace_table

REPO_ROOT = Path(__file__).resolve().parents[1]
E1_DIR = REPO_ROOT / "experiments" / "e1_lite"
MODULE_PATH = E1_DIR / "holdout_eval.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up
    spec.loader.exec_module(module)
    return module


# holdout_eval.py imports its sibling geometry.py (E1-5) by name, as a script in experiments/e1_lite/ would.
sys.path.insert(0, str(E1_DIR))
try:
    he = _load("e1_lite_holdout_eval", MODULE_PATH)
finally:
    sys.path.remove(str(E1_DIR))
freeze_mod = _load("e1_lite_freeze_for_holdout", E1_DIR / "freeze.py")
REAL_EVALUATE = he.evaluate

TAIPEI = dt.timezone(dt.timedelta(hours=8))
NOW = dt.datetime(2026, 11, 19, 9, 0, tzinfo=TAIPEI)
EVAL_NOW = dt.datetime(2026, 11, 19, 10, 0, tzinfo=TAIPEI)
EARTH_RADIUS_M = 6_371_000.0
M_PER_DEG = EARTH_RADIUS_M * math.pi / 180.0
PACE_IDS = [f"T1{n:02d}" for n in range(1, 10)]   # nine synthetic pace trips
HOLDOUT_IDS = ["T201", "T202", "T203"]
EXCLUDED_ID, OTHER_ID = "T301", "T401"
ALL_IDS = PACE_IDS + HOLDOUT_IDS + [EXCLUDED_ID, OTHER_ID]
MANIFEST_ID = "FM-20261119-01"
PLAN_ID = "E1-AP-v1"
PLAN_TEXT = "# Synthetic plan\n\nplan_id: E1-AP-v1\n\nA synthetic analysis plan for the tests.\n"
GPX_NAME = {t: f"synthetic-{t.lower()}.gpx" for t in ALL_IDS}
NOT_OPENED = {GPX_NAME[EXCLUDED_ID], GPX_NAME[OTHER_ID]}
# holdout trip -> (pace geometry it reuses, metres moved north)
HOLDOUT_GEOMETRY = {"T201": (2, 0.0), "T202": (5, -20000.0), "T203": (7, 0.0)}


# --- isolation of every test ---------------------------------------------------------------
@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


_OPENED: list[str] | None = None
_OPEN_MODES: list[tuple[str, str]] | None = None


def _audit(event: str, args: tuple) -> None:
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
        if _OPENED is not None:
            _OPENED.append(path)
        if _OPEN_MODES is not None:
            _OPEN_MODES.append((path, args[1] if isinstance(args[1], str) else ""))


sys.addaudithook(_audit)


@pytest.fixture
def opened():
    """The absolute paths of every file opened while the fixture is active."""
    global _OPENED
    _OPENED = []
    try:
        yield _OPENED
    finally:
        _OPENED = None


@pytest.fixture
def open_modes():
    """(path, mode) of every file opened with a mode string while the fixture is active."""
    global _OPEN_MODES
    _OPEN_MODES = []
    try:
        yield _OPEN_MODES
    finally:
        _OPEN_MODES = None


@pytest.fixture
def gpx_reads(monkeypatch):
    """The paths `holdout_eval` passes to `read_gpx` (the counter of AC(2))."""
    seen: list[str] = []
    real = he.read_gpx

    def counting(path):
        seen.append(Path(path).name)
        return real(path)

    monkeypatch.setattr(he, "read_gpx", counting)
    return seen


# --- synthetic tracks and GPX -----------------------------------------------------------------
def _track(trip_no: int) -> list[tuple[float, float, dt.datetime]]:
    """A zig-zag track of about 24 km near 0 N 0 E, one point per second (as in test_e1_freeze.py)."""
    speed = 14.0 + (trip_no % 5) * 1.5
    turns = [0.4, 2.0, 6.0, 1.0, 4.0, 9.0]
    start = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(days=trip_no)
    x = y = dist = 0.0
    heading, sign, second, stopped = 90.0, 1, 0, False
    points = [(0.0, 0.0, start)]
    while dist < 24000.0:
        if not stopped and dist >= 10000.0:
            for _ in range(20 + trip_no):
                second += 1
                points.append((x, y, start + dt.timedelta(seconds=second)))
            stopped = True
        turn = turns[(int(dist // 1000) + trip_no) % len(turns)]
        sign = -sign
        heading += sign * turn
        x += speed * math.sin(math.radians(heading))
        y += speed * math.cos(math.radians(heading))
        dist += speed
        second += 1
        points.append((x, y, start + dt.timedelta(seconds=second)))
    return [(math.degrees(py / EARTH_RADIUS_M), math.degrees(px / EARTH_RADIUS_M), t) for px, py, t in points]


def _holdout_track(trip_id: str) -> list[tuple[float, float, dt.datetime]]:
    pace_no, north_m = HOLDOUT_GEOMETRY[trip_id]
    shift = dt.timedelta(days=100 + int(trip_id[1:]))
    return [(lat + north_m / M_PER_DEG, lon, t + shift) for lat, lon, t in _track(pace_no)]


def _gpx_text(points) -> str:
    body = "".join(f'<trkpt lat="{lat:.7f}" lon="{lon:.7f}"><time>{t.strftime("%Y-%m-%dT%H:%M:%SZ")}</time></trkpt>'
                   for lat, lon, t in points)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<gpx version="1.1" creator="synthetic-test" xmlns="http://www.topografix.com/GPX/1/1">'
            f"<trk><trkseg>{body}</trkseg></trk></gpx>\n")


def _landmarks_bytes() -> bytes:
    """Two invented landmarks 30 m north of T201's track at about 3.5 km and 20.5 km along it."""
    points = _holdout_track("T201")
    cum = [0.0]
    for (a_lat, a_lon, _), (b_lat, b_lon, _) in zip(points, points[1:]):
        cum.append(cum[-1] + math.hypot((b_lat - a_lat) * M_PER_DEG, (b_lon - a_lon) * M_PER_DEG))
    marks = []
    for name, at in (("Synthetic Landmark A", 3500.0), ("Synthetic Landmark B", 20500.0)):
        i = min(range(len(points)), key=lambda k: abs(cum[k] - at))
        marks.append({"name": name, "lat": points[i][0] + 30.0 / M_PER_DEG, "lon": points[i][1],
                      "source": "invented for the tests"})
    return (json.dumps({"landmarks": marks}, indent=2) + "\n").encode("utf-8")


def _trip_manifest(entries=None) -> dict:
    trips = [{"trip_id": t, "source_file": GPX_NAME[t], "trip_role": "pace"} for t in PACE_IDS]
    trips += [{"trip_id": t, "source_file": GPX_NAME[t], "trip_role": "holdout"} for t in HOLDOUT_IDS]
    trips += [{"trip_id": EXCLUDED_ID, "source_file": GPX_NAME[EXCLUDED_ID], "trip_role": "excluded"},
              {"trip_id": OTHER_ID, "source_file": GPX_NAME[OTHER_ID], "trip_role": "candidate"}]
    return {"trips": trips if entries is None else entries}


def _make_repo(root: Path) -> None:
    """A synthetic repository: only the FM-6 scope (all names inside FG-8) and a plan file."""
    files = {
        "src/moto_copilot/ingest/__init__.py": b"x = 1\n",
        "src/moto_copilot/pace/__init__.py": b"z = 4\n",
        "src/moto_copilot/contracts/__init__.py": b"a = 5\n",
        "src/moto_copilot/contracts/schemas.py": b"b = 6\n",
        "src/moto_copilot/contracts/validate.py": b"c = 7\n",
        "src/moto_copilot/contracts/freeze_manifest.py": b"d = 8\n",
        "experiments/e1_lite/holdout_eval.py": b"e = 9\n",
        fm.PLAN_PATH: PLAN_TEXT.encode("utf-8"),
    }
    for relative, data in files.items():
        path = root.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def _freeze(base: Path, out: str, manifest_id: str, landmarks: Path | None, *, rows_path: Path) -> Path:
    """E1-3 writes the two tables into base/out and the manifest into base/manifests."""
    (base / out).mkdir()
    manifest_path = base / "manifests" / f"{manifest_id}.json"
    freeze_mod.freeze(derived_path=rows_path, trip_manifest_path=base / "trips.json", out_dir=base / out,
                      research_number=1, plan_path=base.joinpath("repo", *fm.PLAN_PATH.split("/")),
                      plan_id=PLAN_ID, manifest_id=manifest_id, manifest_path=manifest_path,
                      landmarks_path=landmarks, landmarks_basis=None if landmarks is None else "public12",
                      data_origin="synthetic", repo_root=base / "repo", now=NOW)
    return manifest_path


@pytest.fixture(scope="module")
def base(tmp_path_factory) -> Path:
    """Built once: synthetic GPX, trip manifest, repository, landmark file and two E1-3 freezes (with
    and without a landmark file). Each test works on its own copy."""
    root = tmp_path_factory.mktemp("holdout_base")
    gpx = root / "gpx"
    gpx.mkdir()
    rows: list[dict] = []
    for n, trip_id in enumerate(PACE_IDS, start=1):
        (gpx / GPX_NAME[trip_id]).write_text(_gpx_text(_track(n)), encoding="utf-8")
        points, without_time = read_gpx(gpx / GPX_NAME[trip_id])
        assert without_time == 0
        trip_rows, _ = build_rows(points, trip_id=trip_id, trip_role="pace", route_id=None)
        assert trip_rows
        rows += trip_rows
    for trip_id in HOLDOUT_IDS:
        (gpx / GPX_NAME[trip_id]).write_text(_gpx_text(_holdout_track(trip_id)), encoding="utf-8")
    for n, trip_id in ((8, EXCLUDED_ID), (9, OTHER_ID)):
        (gpx / GPX_NAME[trip_id]).write_text(_gpx_text(_track(n)), encoding="utf-8")
    (root / "trips.json").write_text(json.dumps(_trip_manifest()) + "\n", encoding="utf-8")
    rows_path = root / "rebuild" / "derived_segments_private.json"
    rows_path.parent.mkdir()
    rows_path.write_text(json.dumps({"derived_segments": rows}) + "\n", encoding="utf-8")
    _make_repo(root / "repo")
    (root / "landmarks").mkdir()
    (root / "landmarks" / "landmarks.json").write_bytes(_landmarks_bytes())
    (root / "manifests").mkdir()
    _freeze(root, "frozen", MANIFEST_ID, root / "landmarks" / "landmarks.json", rows_path=rows_path)
    _freeze(root, "frozen_nolm", "FM-20261119-02", None, rows_path=rows_path)
    return root


class Workspace:
    """A copy of the base under tmp_path, and an empty archive folder."""

    def __init__(self, root: Path):
        self.root = root
        self.gpx = root / "gpx"
        self.trips = root / "trips.json"
        self.repo = root / "repo"
        self.frozen = root / "frozen"
        self.frozen_nolm = root / "frozen_nolm"
        self.manifest = root / "manifests" / f"{MANIFEST_ID}.json"
        self.manifest_nolm = root / "manifests" / "FM-20261119-02.json"
        self.landmarks = root / "landmarks" / "landmarks.json"
        self.archive_dir = root / "archive"
        self.archive_dir.mkdir()
        self.archive = self.archive_dir / he.ARCHIVE_FILE
        self.opened_record = self.archive_dir / he.OPENED_FILE

    def kwargs(self, **overrides) -> dict:
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, gpx_dir=self.gpx,
                    trip_manifest_path=self.trips, landmarks_path=self.landmarks, archive_dir=self.archive_dir,
                    repo_root=self.repo, now=EVAL_NOW)
        args.update(overrides)
        return args

    def run(self, **overrides) -> "he.HoldoutResult":
        return REAL_EVALUATE(**self.kwargs(**overrides))

    def argv(self) -> list[str]:
        return ["--manifest", str(self.manifest), "--frozen-dir", str(self.frozen), "--gpx-dir", str(self.gpx),
                "--trip-manifest", str(self.trips), "--landmarks", str(self.landmarks),
                "--archive-dir", str(self.archive_dir)]

    def write_trips(self, obj) -> None:
        self.trips.write_text(json.dumps(obj) + "\n", encoding="utf-8")

    def trip_entries(self) -> list[dict]:
        return json.loads(self.trips.read_text(encoding="utf-8"))["trips"]

    def manifest_obj(self) -> dict:
        return json.loads(self.manifest.read_text(encoding="utf-8"))

    def snapshot(self) -> dict[str, bytes]:
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in sorted(self.root.rglob("*"))
                if p.is_file()}


@pytest.fixture
def ws(base, tmp_path, monkeypatch) -> Workspace:
    """The copy; the command line (`main`) resolves the plan and the FM-6 code in the synthetic
    repository of the copy and records EVAL_NOW (the API default would be this repository)."""
    root = tmp_path / "ws"
    shutil.copytree(base, root)
    workspace = Workspace(root)
    real = REAL_EVALUATE
    monkeypatch.setattr(he, "evaluate", lambda **kw: real(**{"repo_root": workspace.repo, "now": EVAL_NOW, **kw}))
    return workspace


def _gpx_opened(opened: list[str], ws: Workspace) -> list[str]:
    gpx = os.path.normcase(str(ws.gpx.resolve()))
    return [Path(p).name for p in opened if os.path.dirname(p) == gpx]


def _no_private_text(text: str, ws: Workspace) -> None:
    """No trip id, file name, path, coordinate, date or time in a message or an output."""
    assert re.search(r"T[0-9]{3}", text) is None
    assert ".gpx" not in text.lower() and "landmarks.json" not in text and "trips.json" not in text
    assert str(ws.root) not in text and str(ws.root.parent) not in text
    assert re.search(r"[0-9]+\.[0-9]+", text) is None          # no decimal number (no coordinate)
    assert re.search(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None and re.search(r"[0-9]{1,2}:[0-9]{2}", text) is None


def refused(ws: Workspace, opened, gpx_reads, reason: str, *, archive_before: bytes | None = None,
            opened_before: bytes | None = None, **overrides) -> "he.HoldoutRefused":
    """AC(2): refused before any GPX file is opened (stage before_gpx); no archive and no opened
    record is written, and any that existed keeps its bytes."""
    opened.clear()
    gpx_reads.clear()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run(**overrides)
    error = info.value
    assert error.reason == reason, str(error)
    assert error.stage == "before_gpx" and error.opened is False
    assert _gpx_opened(opened, ws) == []
    assert gpx_reads == []
    for path, before in ((ws.archive, archive_before), (ws.opened_record, opened_before)):
        if before is None:
            assert not os.path.lexists(path)
        else:
            assert path.read_bytes() == before
    assert not os.path.lexists(_partial(ws.archive)) and not os.path.lexists(_partial(ws.opened_record))
    _no_private_text(str(error), ws)
    return error


def _partial(final: Path) -> Path:
    return final.with_name(final.name + ".partial")


def _holdout_names() -> set[str]:
    return {GPX_NAME[t] for t in HOLDOUT_IDS}


# --- AC (1): a synthetic run ----------------------------------------------------------------
def test_ac1_a_synthetic_run_writes_the_archive_with_every_is5_field(ws, opened, gpx_reads):
    result = ws.run()
    archive_bytes = ws.archive.read_bytes()
    archive = fm.parse_strict_json(archive_bytes)
    manifest = ws.manifest_obj()
    assert set(archive) == {"format", "title", "manifest_id", "manifest_sha256", "ingest_version", "holdout",
                            "created_at", "data_origin", "derived_segments", "trips"}
    assert archive["format"] == "e1-holdout-archive/1"
    assert archive["manifest_id"] == manifest["manifest_id"] == MANIFEST_ID
    assert archive["manifest_sha256"] == fm.rule_t_file_sha256(ws.manifest)
    assert archive["ingest_version"] == IngestParams().ingest_version == manifest["derived_segments"]["ingest_version"]
    assert archive["holdout"] == {"count": 3, "list_sha256": fm.holdout_list_sha256(HOLDOUT_IDS)}
    assert archive["holdout"]["list_sha256"] == manifest["holdout"]["list_sha256"]
    assert archive["created_at"] == "2026-11-19T10:00:00+08:00"
    assert archive["data_origin"] == "synthetic"
    assert archive["title"] == "SYNTHETIC \N{EM DASH} not an E1 Lite result"
    assert result.archive == archive
    assert (result.holdout_trips, result.reference_trips) == (3, 9)


def test_ac1_the_holdout_rows_pass_contract_1_private_public_and_pair(ws):
    ws.run()
    rows = fm.parse_strict_json(ws.archive.read_bytes())["derived_segments"]
    assert rows and {r["trip_id"] for r in rows} == set(HOLDOUT_IDS)
    assert {r["trip_role"] for r in rows} == {"holdout"}
    public = to_public(rows)
    assert validate_derived_segments(rows, "private") == []
    assert validate_derived_segments(public, "public") == []
    assert validate_public_private_pair(public, rows) == []
    # the rows are the frozen IngestParams() rows of the synthetic GPX
    for trip_id in HOLDOUT_IDS:
        points, _ = read_gpx(ws.gpx / GPX_NAME[trip_id])
        expected, _ = build_rows(points, trip_id=trip_id, trip_role="holdout", route_id=None)
        assert [r for r in rows if r["trip_id"] == trip_id] == expected


def test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips(ws):
    ws.run()
    archive = fm.parse_strict_json(ws.archive.read_bytes())
    trips = {t["trip_id"]: t for t in archive["trips"]}
    assert [t["trip_id"] for t in archive["trips"]] == sorted(HOLDOUT_IDS)
    params = IngestParams()
    references = [he.geometry.trimmed_track(read_gpx(ws.gpx / GPX_NAME[t])[0], params) for t in PACE_IDS]
    for trip_id in HOLDOUT_IDS:
        track = he.geometry.trimmed_track(read_gpx(ws.gpx / GPX_NAME[trip_id])[0], params)
        assert trips[trip_id]["overlap"] == he.geometry.overlap(track, references)
        assert trips[trip_id]["overlap"]["familiarity"] in ("familiar", "unfamiliar")  # R-22-7, CL-E1-16
    assert trips["T201"]["overlap"]["familiarity"] == "familiar"
    assert trips["T202"]["overlap"]["familiarity"] == "unfamiliar"
    # RE-2, RE-3: T201 passes both invented landmarks, more than 15 km apart; the others pass none
    assert trips["T202"]["segments"] == [] and trips["T203"]["segments"] == []
    (segment,) = trips["T201"]["segments"]
    assert (segment["from"], segment["to"]) == ("Synthetic Landmark A", "Synthetic Landmark B")
    assert segment["along_m"] >= 15000.0
    track = he.geometry.trimmed_track(read_gpx(ws.gpx / GPX_NAME["T201"])[0], params)
    sub = track.points[segment["start_index"]:segment["end_index"] + 1]
    assert [(p["lat"], p["lon"]) for p in segment["points"]] == [(p.lat, p.lon) for p in sub]
    assert all(p["time"].endswith("+08:00") for p in segment["points"])
    expected = he.geometry.segment_rows(track, {k: segment[k] for k in ("from", "to", "start_index", "end_index")},
                                        trip_id="T201", trip_role="holdout", route_id=None)
    assert {k: segment[k] for k in expected} == expected   # RE-6 rows and actual times
    assert validate_derived_segments(segment["rows"], "public") == []
    assert {r["trip_role"] for r in segment["rows"]} == {"holdout"}
    assert b"invented for the tests" not in ws.archive.read_bytes()   # CL-E1-18: `source` is not copied


def test_ac1_without_a_landmark_file_there_are_no_segments(ws):
    ws.run(manifest_path=ws.manifest_nolm, frozen_dir=ws.frozen_nolm, landmarks_path=None)
    archive = fm.parse_strict_json(ws.archive.read_bytes())
    assert all(t["segments"] == [] for t in archive["trips"])
    assert archive["manifest_id"] == "FM-20261119-02"


def test_ac1_route_id_of_the_trip_manifest_is_carried_into_the_rows(ws):
    entries = ws.trip_entries()
    for e in entries:
        if e["trip_id"] == "T201":
            e["route_id"] = "R07"
    ws.write_trips({"trips": entries})
    ws.run()
    rows = fm.parse_strict_json(ws.archive.read_bytes())["derived_segments"]
    assert {r["route_id"] for r in rows if r["trip_id"] == "T201"} == {"R07"}
    assert {r["route_id"] for r in rows if r["trip_id"] != "T201"} == {None}


# --- R-22-1, R-22-3: the hash rules ------------------------------------------------------------
def test_r22_1_archive_is_lf_only_and_the_printed_hash_is_rule_b(ws, capsys):
    capsys.readouterr()
    assert he.main(ws.argv()) == 0
    out = capsys.readouterr().out
    data = ws.archive.read_bytes()
    assert b"\r" not in data
    assert f"archive sha256: {fm.rule_b_sha256(data)}" in out.splitlines()
    assert fm.parse_strict_json(data)["manifest_sha256"] == fm.rule_t_file_sha256(ws.manifest)


def test_r22_3_a_crlf_manifest_still_passes_and_records_the_same_hash(ws, base, tmp_path):
    ws.run()
    lf_hash = fm.parse_strict_json(ws.archive.read_bytes())["manifest_sha256"]
    other = tmp_path / "ws_crlf"
    shutil.copytree(base, other)
    crlf = Workspace(other)
    data = crlf.manifest.read_bytes()
    assert b"\r\n" not in data
    crlf.manifest.write_bytes(data.replace(b"\n", b"\r\n"))
    crlf.run()
    assert fm.parse_strict_json(crlf.archive.read_bytes())["manifest_sha256"] == lf_hash == fm.rule_t_sha256(data)


# --- AC (2): every refusal before any GPX file is opened ----------------------------------
def _rewrite_manifest(ws: Workspace, change) -> None:
    obj = ws.manifest_obj()
    change(obj)
    ws.manifest.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def _append(path: Path, data: bytes) -> None:
    path.write_bytes(path.read_bytes() + data)


def _flip_newlines(path: Path) -> None:
    """LF to CR LF, or CR LF to LF (create_pace_table writes the platform's newline)."""
    data = path.read_bytes()
    path.write_bytes(data.replace(b"\r\n", b"\n") if b"\r\n" in data else data.replace(b"\n", b"\r\n"))


FREEZE_TAMPERING = {
    "manifest_extra_key": lambda ws: _rewrite_manifest(ws, lambda m: m.update(extra=1)),
    "manifest_missing_key": lambda ws: _rewrite_manifest(ws, lambda m: m.pop("holdout")),
    "manifest_not_json": lambda ws: ws.manifest.write_bytes(b"{not json"),
    "manifest_missing": lambda ws: ws.manifest.unlink(),
    "research_table_byte": lambda ws: _append(ws.frozen / "research-01.json", b" "),
    "research_table_newlines": lambda ws: _flip_newlines(ws.frozen / "research-01.json"),
    "derived_table_newlines": lambda ws: _flip_newlines(ws.frozen / "derived-public-01.json"),
    "research_table_missing": lambda ws: (ws.frozen / "research-01.json").unlink(),
    "derived_table_byte": lambda ws: _append(ws.frozen / "derived-public-01.json", b" "),
    "derived_table_missing": lambda ws: (ws.frozen / "derived-public-01.json").unlink(),
    "plan_byte": lambda ws: _append(ws.repo.joinpath(*fm.PLAN_PATH.split("/")), b"x"),
    "code_byte": lambda ws: _append(ws.repo / "experiments" / "e1_lite" / "holdout_eval.py", b"#"),
    "code_extra_file": lambda ws: (ws.repo / "experiments" / "e1_lite" / "extra.py").write_bytes(b"f = 1\n"),
    "manifest_pace_version_user": lambda ws: _rewrite_manifest(
        ws, lambda m: m["research_pace"].update(pace_version="user-01")),
}


@pytest.mark.parametrize("case", sorted(FREEZE_TAMPERING))
def test_ac2_a_manifest_or_freeze_check_that_fails_refuses_before_any_gpx(ws, opened, gpx_reads, case):
    FREEZE_TAMPERING[case](ws)
    refused(ws, opened, gpx_reads, "freeze_verification")


def test_ac2_r22_5_a_manifest_with_1e999_is_refused_before_any_gpx(ws, opened, gpx_reads):
    text = ws.manifest.read_text(encoding="utf-8")
    changed, n = re.subn(r'("margin_coeff": )[0-9.]+', r"\g<1>1e999", text)
    assert n == 1
    ws.manifest.write_text(changed, encoding="utf-8")
    refused(ws, opened, gpx_reads, "freeze_verification")


def test_ac2_ingest_version_differs_from_the_manifest(ws, opened, gpx_reads, monkeypatch):
    monkeypatch.setattr(he, "IngestParams", lambda: dataclasses.replace(IngestParams(), ingest_version="ingest-b1-2"))
    refused(ws, opened, gpx_reads, "ingest_version")


def _with_trip(ws: Workspace, which: str, **changes) -> None:
    entries = ws.trip_entries()
    for e in entries:
        if e["trip_id"] == which:
            e.update(changes)
    ws.write_trips({"trips": entries})


TRIP_MANIFEST_CASES = {
    "holdout_count": ("holdout_list", lambda ws: ws.write_trips({"trips": ws.trip_entries() + [
        {"trip_id": "T204", "source_file": "synthetic-t204.gpx", "trip_role": "holdout"}]})),
    "holdout_count_fewer": ("holdout_list", lambda ws: ws.write_trips(
        {"trips": [e for e in ws.trip_entries() if e["trip_id"] != "T203"]})),
    "holdout_hash": ("holdout_list", lambda ws: _with_trip(ws, "T203", trip_id="T204")),
    "holdout_in_pace_table": ("holdout_in_pace_table", lambda ws: _with_trip(ws, "T101", trip_role="holdout")),
    "pace_trip_excluded": ("pace_trip_not_pace", lambda ws: _with_trip(ws, "T101", trip_role="excluded")),
    "pace_trip_missing": ("pace_trip_not_pace", lambda ws: ws.write_trips(
        {"trips": [e for e in ws.trip_entries() if e["trip_id"] != "T101"]})),
    "duplicate_trip": ("trip_manifest", lambda ws: ws.write_trips({"trips": ws.trip_entries() + [
        {"trip_id": "T101", "source_file": "synthetic-t101.gpx", "trip_role": "pace"}]})),
    "entry_without_source": ("trip_manifest", lambda ws: _with_trip(ws, "T301", source_file="")),
    "route_id_not_text": ("trip_manifest", lambda ws: _with_trip(ws, "T201", route_id=7)),
    "route_id_not_contract_1": ("trip_manifest", lambda ws: _with_trip(ws, "T201", route_id="route-7")),
    "not_a_list": ("trip_manifest", lambda ws: ws.write_trips({"trips": {}})),
    "trip_manifest_1e999": ("input_unreadable", lambda ws: ws.trips.write_text(
        ws.trips.read_text(encoding="utf-8")[:-2] + ', "x": 1e999}\n', encoding="utf-8")),
    "trip_manifest_duplicate_key": ("input_unreadable", lambda ws: ws.trips.write_text(
        ws.trips.read_text(encoding="utf-8")[:-2] + ', "trips": []}\n', encoding="utf-8")),
    "trip_manifest_missing": ("input_missing", lambda ws: ws.trips.unlink()),
}


@pytest.mark.parametrize("case", sorted(TRIP_MANIFEST_CASES))
def test_ac2_trip_manifest_checks_refuse_before_any_gpx(ws, opened, gpx_reads, case):
    reason, change = TRIP_MANIFEST_CASES[case]
    change(ws)
    refused(ws, opened, gpx_reads, reason)


def test_ac2_the_manifests_holdout_count_differs_from_the_entries(ws, opened, gpx_reads):
    """The list hash still matches; only the manifest's count is off."""
    _rewrite_manifest(ws, lambda m: m["holdout"].update(count=2))
    refused(ws, opened, gpx_reads, "holdout_list")


def test_ac4_an_archive_that_appears_during_the_run_is_not_overwritten(ws, monkeypatch):
    """The archive is created with create-only semantics, not only checked beforehand."""
    real = he.geometry.overlap

    def overlap_then_race(track, references):
        if not ws.archive.exists():
            ws.archive.write_bytes(b"written by someone else")
        return real(track, references)

    monkeypatch.setattr(he.geometry, "overlap", overlap_then_race)
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.reason == "archive_name_exists" and info.value.stage == "holdout_opened"
    assert he.ARCHIVE_NAME_EXISTS in info.value.notes
    assert ws.archive.read_bytes() == b"written by someone else"
    assert ws.opened_record.exists() and not os.path.lexists(_partial(ws.archive))


def test_cl_e1_16_a_null_familiarity_writes_no_archive(ws, monkeypatch):
    """Defensive: with references the overlap is never null; if it were, nothing is written."""
    monkeypatch.setattr(he.geometry, "overlap", lambda track, references: {
        "n_samples": 1, "n_near": None, "overlap_pct": None, "familiarity": None})
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.reason == "evaluation_failed" and info.value.stage == "holdout_opened"
    assert not ws.archive.exists() and ws.opened_record.exists()


def test_ac2_the_archive_exists_already(ws, opened, gpx_reads):
    ws.archive.write_bytes(b"earlier")
    refused(ws, opened, gpx_reads, "archive_exists", archive_before=b"earlier")


@pytest.mark.parametrize("where", ["missing", "frozen", "frozen_child", "manifests", "experiments_freeze"])
def test_ac2_the_archive_folder_must_exist_and_not_be_a_frozen_folder(ws, opened, gpx_reads, where):
    places = {"missing": ws.root / "nowhere", "frozen": ws.frozen, "frozen_child": ws.frozen / "sub",
              "manifests": ws.manifest.parent, "experiments_freeze": ws.repo / "experiments" / "freeze"}
    target = places[where]
    if where in ("frozen_child", "experiments_freeze"):
        target.mkdir(parents=True)
    before = ws.snapshot()
    opened.clear()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run(archive_dir=target)
    assert info.value.reason == "archive_directory" and info.value.opened is False
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert ws.snapshot() == before


def test_ac2_the_real_experiments_freeze_folder_is_refused_without_touching_it(ws, opened, gpx_reads):
    target = REPO_ROOT / "experiments" / "freeze"
    existed = target.exists()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run(archive_dir=target)
    assert info.value.reason in ("archive_directory",) and info.value.opened is False
    assert target.exists() == existed and gpx_reads == []


# R-22-2, R-22-3, R-22-5: the landmark file
def test_ac2_r22_3_a_landmark_file_byte_change_refuses(ws, opened, gpx_reads):
    _append(ws.landmarks, b" ")
    refused(ws, opened, gpx_reads, "landmarks")


def test_ac2_r22_3_a_landmark_file_given_when_the_manifest_has_none(ws, opened, gpx_reads):
    refused(ws, opened, gpx_reads, "landmarks", manifest_path=ws.manifest_nolm, frozen_dir=ws.frozen_nolm)


def test_ac2_r22_2_no_landmark_file_given_when_the_manifest_records_one(ws, opened, gpx_reads):
    refused(ws, opened, gpx_reads, "landmarks", landmarks_path=None)


def test_ac2_r22_2_the_landmark_bytes_used_are_the_verified_bytes(ws, opened, gpx_reads, monkeypatch):
    """The file changes right after verify_landmarks_file passed: the parsed bytes are hashed again."""
    real = fm.verify_landmarks_file

    def verify_then_change(manifest, path):
        real(manifest, path)
        if path is not None:
            _append(Path(path), b" ")

    monkeypatch.setattr(fm, "verify_landmarks_file", verify_then_change)
    refused(ws, opened, gpx_reads, "landmarks")


def test_ac2_r22_2_a_missing_landmark_file(ws, opened, gpx_reads):
    ws.landmarks.unlink()
    refused(ws, opened, gpx_reads, "landmarks")


def _lm(**item) -> dict:
    return {"name": "A", "lat": 0.5, "lon": 0.5, "source": "x", **item}


def _lm_file(items) -> bytes:
    return (json.dumps({"landmarks": items}) + "\n").encode("utf-8")


LANDMARK_CONTENT = {  # R-22-9: every refusal class of CL-E1-18
    "top_level_array": ("landmarks", _lm_file([_lm()])[len(b'{"landmarks": '):-2] + b"\n"),
    "no_landmarks_key": ("landmarks", b'{"marks": [{"name": "A", "lat": 0.5, "lon": 0.5, "source": "x"}]}\n'),
    "landmarks_not_an_array": ("landmarks", b'{"landmarks": {"name": "A", "lat": 0.5, "lon": 0.5, "source": "x"}}\n'),
    "extra_top_key": ("landmarks", b'{"landmarks": [{"name": "A", "lat": 0.5, "lon": 0.5, "source": "x"}], "other": 1}\n'),
    "empty_array": ("landmarks", b'{"landmarks": []}\n'),
    "item_not_an_object": ("landmarks", _lm_file([_lm(), ["A", 0.5, 0.5, "x"]])),
    "item_extra_key": ("landmarks", _lm_file([_lm(osm_id=7)])),
    "item_missing_key": ("landmarks", _lm_file([{k: v for k, v in _lm().items() if k != "source"}])),
    "name_empty": ("landmarks", _lm_file([_lm(name="")])),
    "name_not_text": ("landmarks", _lm_file([_lm(name=7)])),
    "name_twice": ("landmarks", _lm_file([_lm(), _lm(lat=0.6)])),
    "source_empty": ("landmarks", _lm_file([_lm(source="")])),
    "source_not_text": ("landmarks", _lm_file([_lm(source=None)])),
    "lat_text": ("landmarks", _lm_file([_lm(lat="0.5")])),
    "lon_text": ("landmarks", _lm_file([_lm(lon="0.5")])),
    "lat_bool": ("landmarks", _lm_file([_lm(lat=True)])),
    "lon_bool": ("landmarks", _lm_file([_lm(lon=False)])),
    "lat_null": ("landmarks", _lm_file([_lm(lat=None)])),
    "lon_null": ("landmarks", _lm_file([_lm(lon=None)])),
    "lat_above_90": ("landmarks", _lm_file([_lm(lat=90.0001)])),
    "lat_below_minus_90": ("landmarks", _lm_file([_lm(lat=-91)])),
    "lon_above_180": ("landmarks", _lm_file([_lm(lon=180.5)])),
    "lon_below_minus_180": ("landmarks", _lm_file([_lm(lon=-181)])),
    "overflowing_number": ("input_unreadable",
                           b'{"landmarks": [{"name": "A", "lat": 1e999, "lon": 0.5, "source": "x"}]}\n'),
    "nan_literal": ("input_unreadable", b'{"landmarks": [{"name": "A", "lat": NaN, "lon": 0.5, "source": "x"}]}\n'),
    "duplicate_top_key": ("input_unreadable", b'{"landmarks": [], "landmarks": []}\n'),
    "duplicate_item_key": ("input_unreadable",
                           b'{"landmarks": [{"name": "A", "name": "B", "lat": 0.5, "lon": 0.5, "source": "x"}]}\n'),
    "bom": ("input_unreadable", b"\xef\xbb\xbf" + _lm_file([_lm()])),
}


def _freeze_with_landmarks(ws: Workspace, name: str, content: bytes,
                           manifest_id: str = "FM-20261119-03") -> tuple[Path, Path, Path]:
    """E1-3 freezes the synthetic rows with this landmark file (it hashes it, never parses it)."""
    folder = ws.root / f"lm_{name}"
    folder.mkdir()
    (folder / "landmarks.json").write_bytes(content)
    manifest = _freeze(ws.root, f"frozen_{name}", manifest_id, folder / "landmarks.json",
                       rows_path=ws.root / "rebuild" / "derived_segments_private.json")
    return manifest, ws.root / f"frozen_{name}", folder / "landmarks.json"


@pytest.mark.parametrize("case", sorted(LANDMARK_CONTENT))
def test_ac2_r22_5_landmark_content_is_checked_before_any_gpx(ws, opened, gpx_reads, case):
    """R-22-9: the landmark file's hash matches (E1-3 froze these very bytes), but its content breaks
    CL-E1-18: refused before any GPX file is opened, with no archive and no opened record."""
    reason, content = LANDMARK_CONTENT[case]
    manifest, frozen, landmarks = _freeze_with_landmarks(ws, "case", content)
    refused(ws, opened, gpx_reads, reason, manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks)


def test_r22_9_landmarks_at_the_coordinate_end_points_and_with_integers_are_accepted(ws, opened, gpx_reads):
    """CL-E1-18 item 3: the end points are inside the range, integer literals are JSON numbers, and the
    list order has no meaning; the run passes the checks before opening and completes."""
    items = [_lm(name="North pole", lat=90, lon=-180), _lm(name="South pole", lat=-90.0, lon=180.0),
             _lm(name="Origin", lat=0, lon=0)]
    results = []
    for n, order in enumerate((items, items[::-1])):
        manifest, frozen, landmarks = _freeze_with_landmarks(ws, f"ends{n}", _lm_file(order), f"FM-20261119-1{n}")
        archive_dir = ws.root / f"archive_ends{n}"
        archive_dir.mkdir()
        ws.run(manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks, archive_dir=archive_dir)
        archive = fm.parse_strict_json((archive_dir / he.ARCHIVE_FILE).read_bytes())
        results.append(archive["trips"])
    assert results[0] == results[1]


def test_r22_7_an_empty_research_trip_ids_is_refused_before_any_gpx(ws, opened, gpx_reads, monkeypatch):
    """CL-E1-16 item 3. A research pace table with no trip does not pass E1-2 (contract 3 and the
    derived rows' trip set), so the verified header is replaced here by one whose trip_ids is empty."""
    real = fm.verify_freeze

    def empty_trips(manifest, frozen_dir, repo_root):
        verified = real(manifest, frozen_dir, repo_root)
        return dataclasses.replace(verified, pace_header=dict(verified.pace_header, trip_ids=[]))

    monkeypatch.setattr(fm, "verify_freeze", empty_trips)
    refused(ws, opened, gpx_reads, "no_reference_trips")


# IS-3 / CL-B1-11: the entries to open
def test_ac2_a_holdout_entry_not_named_exactly_as_listed(ws, opened, gpx_reads):
    _with_trip(ws, "T201", source_file=GPX_NAME["T201"].upper())
    refused(ws, opened, gpx_reads, "gpx_entries")


def test_ac2_a_holdout_entry_in_a_sub_folder(ws, opened, gpx_reads):
    (ws.gpx / "sub").mkdir()
    shutil.move(ws.gpx / GPX_NAME["T201"], ws.gpx / "sub" / GPX_NAME["T201"])
    _with_trip(ws, "T201", source_file=f"sub/{GPX_NAME['T201']}")
    refused(ws, opened, gpx_reads, "gpx_entries")


def test_ac2_a_missing_holdout_file(ws, opened, gpx_reads):
    (ws.gpx / GPX_NAME["T202"]).unlink()
    refused(ws, opened, gpx_reads, "gpx_entries")


@pytest.mark.parametrize("trip_id", ["T201", "T105"])
def test_ac2_an_entry_with_a_second_hard_link_is_refused(ws, opened, gpx_reads, trip_id):
    os.link(ws.gpx / GPX_NAME[trip_id], ws.root / "alias-elsewhere.gpx")
    refused(ws, opened, gpx_reads, "gpx_entries")


@pytest.mark.parametrize("trip_id", ["T202", "T103"])
@pytest.mark.parametrize("kind", ["symlink", "reparse_point", "directory"])
def test_ac2_an_entry_that_is_a_link_or_not_a_regular_file_is_refused(ws, opened, gpx_reads, monkeypatch,
                                                                      trip_id, kind):
    """Creating a symbolic link needs a privilege this machine may lack, so os.lstat's answer for the
    entry is replaced; every other path gets the real answer."""
    real_lstat = os.lstat
    target = os.path.normcase(str((ws.gpx / GPX_NAME[trip_id]).resolve()))

    def fake_lstat(path, *args, **kwargs):
        if os.path.normcase(str(Path(path).resolve())) != target:
            return real_lstat(path, *args, **kwargs)
        if kind == "symlink":
            return os.stat_result((stat.S_IFLNK | 0o777, 0, 0, 1, 0, 0, 0, 0, 0, 0))
        if kind == "directory":
            return os.stat_result((stat.S_IFDIR | 0o755, 0, 0, 1, 0, 0, 0, 0, 0, 0), {"st_file_attributes": 0})
        return os.stat_result((stat.S_IFREG | 0o644, 0, 0, 1, 0, 0, 0, 0, 0, 0), {"st_file_attributes": 0x400})

    monkeypatch.setattr(os, "lstat", fake_lstat)
    refused(ws, opened, gpx_reads, "gpx_entries")


@pytest.mark.parametrize("other", [EXCLUDED_ID, OTHER_ID, "pace_outside_the_table"])
def test_ac2_an_entry_to_open_named_by_an_entry_not_opened_is_refused(ws, opened, gpx_reads, other):
    """Another spelling of a holdout file (letter case, trailing space, NTFS stream suffix) named by the
    excluded entry, an entry of another role, or a pace entry (T110) that is not in the research table."""
    if other == "pace_outside_the_table":
        ws.write_trips({"trips": ws.trip_entries() + [
            {"trip_id": "T110", "source_file": GPX_NAME["T201"].upper() + " ", "trip_role": "pace"}]})
    else:
        _with_trip(ws, other, source_file=GPX_NAME["T201"] + "::$DATA")
    refused(ws, opened, gpx_reads, "gpx_entries")


def test_ac2_two_entries_to_open_naming_one_file(ws, opened, gpx_reads):
    _with_trip(ws, "T203", source_file=GPX_NAME["T201"])
    refused(ws, opened, gpx_reads, "gpx_entries")


def test_ac2_a_short_name_of_an_entry_to_open_named_by_another_entry(ws, opened, gpx_reads, monkeypatch):
    target = GPX_NAME["T201"]
    monkeypatch.setattr(ingest_cli, "short_name", lambda path: "SYNTHE~1.GPX" if Path(path).name == target else None)
    _with_trip(ws, EXCLUDED_ID, source_file="synthe~1.gpx")
    refused(ws, opened, gpx_reads, "gpx_entries")


def test_ac2_a_missing_gpx_folder(ws, opened, gpx_reads):
    refused(ws, opened, gpx_reads, "gpx_entries", gpx_dir=ws.root / "no_gpx_here")


# --- AC (3): entries that are not opened are never opened or stat-ed ---------------------------
def test_ac3_excluded_and_other_entries_are_never_opened_or_stat_ed(ws, opened, gpx_reads, monkeypatch):
    ws.write_trips({"trips": ws.trip_entries() + [
        {"trip_id": "T110", "source_file": "synthetic-t110.gpx", "trip_role": "pace"}]})  # pace, not in the table
    (ws.gpx / "synthetic-t110.gpx").write_text(_gpx_text(_track(4)), encoding="utf-8")
    asked: list[str] = []
    real_stat, real_lstat, real_short = os.stat, os.lstat, ingest_cli.short_name

    def spy_stat(path, *args, **kwargs):
        asked.append(Path(os.fsdecode(path)).name if not isinstance(path, int) else "")
        return real_stat(path, *args, **kwargs)

    def spy_lstat(path, *args, **kwargs):
        asked.append(Path(os.fsdecode(path)).name)
        return real_lstat(path, *args, **kwargs)

    def spy_short(path):
        asked.append(Path(path).name)
        return real_short(path)

    monkeypatch.setattr(os, "stat", spy_stat)
    monkeypatch.setattr(os, "lstat", spy_lstat)
    monkeypatch.setattr(ingest_cli, "short_name", spy_short)
    opened.clear()
    ws.run()
    never = NOT_OPENED | {"synthetic-t110.gpx"}
    assert never.isdisjoint(asked)
    assert never.isdisjoint(_gpx_opened(opened, ws))
    assert never.isdisjoint(gpx_reads)
    expected = [GPX_NAME[t] for t in PACE_IDS] + [GPX_NAME[t] for t in HOLDOUT_IDS]
    assert gpx_reads == expected                 # IS-3: the reference trips first, then the holdout trips
    assert sorted(_gpx_opened(opened, ws)) == sorted(expected)  # each opened exactly once


def test_ac3_only_the_research_tables_pace_trips_are_references(ws, gpx_reads, monkeypatch):
    """A pace entry that is not in the research pace table is not opened and is not a reference."""
    seen = []
    real = he.geometry.overlap

    def spy(track, references):
        references = list(references)
        seen.append(len(references))
        return real(track, references)

    monkeypatch.setattr(he.geometry, "overlap", spy)
    ws.write_trips({"trips": ws.trip_entries() + [
        {"trip_id": "T110", "source_file": "synthetic-t110.gpx", "trip_role": "pace"}]})
    ws.run()
    assert seen == [9, 9, 9]
    assert "synthetic-t110.gpx" not in gpx_reads


# --- AC (4): the second run --------------------------------------------------------------
def test_ac4_a_second_run_is_refused_before_any_gpx_and_the_archive_is_unchanged(ws, opened, gpx_reads):
    ws.run()
    first = ws.archive.read_bytes()
    gpx_reads.clear()
    opened.clear()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run(now=EVAL_NOW + dt.timedelta(hours=1))
    refused_error = info.value
    assert refused_error.reason == "archive_exists" and refused_error.stage == "before_gpx"
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert ws.archive.read_bytes() == first


def test_ac4_the_command_line_refuses_the_second_run_too(ws, capsys):
    assert he.main(ws.argv()) == 0
    first = ws.archive.read_bytes()
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "archive_exists" in captured.err
    _no_private_text(captured.err, ws)
    assert ws.archive.read_bytes() == first


# --- R-22-10, R-22-11: the opened record (CL-E1-19) ----------------------------------------------
OPENED_KEYS = {"format", "manifest_id", "manifest_sha256", "holdout", "created_at", "data_origin"}


def test_r22_11a_a_successful_run_leaves_the_opened_record_and_the_archive(ws):
    ws.run()
    assert sorted(p.name for p in ws.archive_dir.iterdir()) == sorted([he.ARCHIVE_FILE, he.OPENED_FILE])
    data = ws.opened_record.read_bytes()
    record = fm.parse_strict_json(data)
    archive = fm.parse_strict_json(ws.archive.read_bytes())
    assert set(record) == OPENED_KEYS
    assert record["format"] == "e1-holdout-opened/1"
    assert record["manifest_sha256"] == archive["manifest_sha256"] == fm.rule_t_file_sha256(ws.manifest)
    assert record["manifest_id"] == archive["manifest_id"] and record["holdout"] == archive["holdout"]
    assert record["created_at"] == archive["created_at"] and record["data_origin"] == archive["data_origin"]
    assert b"\r" not in data
    text = data.decode("utf-8")
    assert text.count(record["created_at"]) == 1
    _no_private_text(text.replace(record["created_at"], ""), ws)   # the run's own time is the only date-time


def test_r22_11a_the_opened_record_is_written_before_the_first_holdout_gpx(ws, monkeypatch, gpx_reads):
    seen = []
    real = he._points

    def spy(gpx_dir, entry):
        seen.append((entry.trip_role, ws.opened_record.exists()))
        return real(gpx_dir, entry)

    monkeypatch.setattr(he, "_points", spy)
    ws.run()
    assert [exists for role, exists in seen if role == "pace"] == [False] * len(PACE_IDS)
    assert [exists for role, exists in seen if role == "holdout"] == [True] * len(HOLDOUT_IDS)


def test_r22_11b_an_opened_record_alone_refuses_before_any_gpx(ws, opened, gpx_reads, capsys):
    ws.opened_record.write_bytes(b"an earlier opened record")
    refused(ws, opened, gpx_reads, "holdout_already_opened", opened_before=b"an earlier opened record")
    opened.clear()
    gpx_reads.clear()
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and "holdout_already_opened" in captured.err
    assert captured.err.startswith("refused (no GPX file was opened): ")
    _no_private_text(captured.err, ws)
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert ws.opened_record.read_bytes() == b"an earlier opened record" and not ws.archive.exists()


def test_r22_11c_an_unreadable_pace_gpx_fails_with_no_holdout_gpx_opened(ws, opened, gpx_reads, capsys):
    (ws.gpx / GPX_NAME["T104"]).write_bytes(b"<gpx><trk><trkseg><trkpt lat=")  # unreadable synthetic GPX
    opened.clear()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.stage == "pace_only" and info.value.reason == "evaluation_failed"
    assert _holdout_names().isdisjoint(_gpx_opened(opened, ws)) and _holdout_names().isdisjoint(gpx_reads)
    assert GPX_NAME["T104"] in gpx_reads
    assert not ws.opened_record.exists() and not ws.archive.exists()
    _no_private_text(str(info.value), ws)
    opened.clear()
    gpx_reads.clear()
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.err.startswith("refused after opening pace GPX files only (no holdout GPX file was opened): ")
    _no_private_text(captured.err, ws)
    assert _holdout_names().isdisjoint(_gpx_opened(opened, ws))
    assert not ws.opened_record.exists() and not ws.archive.exists()


def _unreadable_holdout(ws, monkeypatch):
    (ws.gpx / GPX_NAME["T203"]).write_bytes(b"<gpx><trk><trkseg><trkpt lat=")  # unreadable synthetic GPX


def _rows_breaking_contract_1(ws, monkeypatch):
    real = he.build_rows
    monkeypatch.setattr(he, "build_rows", lambda points, **kw: (
        [dict(r, length_m=-1.0) for r in real(points, **kw)[0]], real(points, **kw)[1]))


def _archive_write_failure(ws, monkeypatch):
    """Through the real writer: 128 bytes of the archive's staging file are written, then ENOSPC.
    Returns the staging file's sizes when it was removed (the evidence that bytes were written)."""
    _fault_on_staging(monkeypatch, he.ARCHIVE_FILE, "write")
    return _staging_sizes_at_removal(monkeypatch, he.ARCHIVE_FILE + ".partial")


@pytest.mark.parametrize("cause, reason", [(_unreadable_holdout, "evaluation_failed"),
                                           (_rows_breaking_contract_1, "contract_violation"),
                                           (_archive_write_failure, "write_failed")],
                         ids=["unreadable_holdout_gpx", "rows_break_contract_1", "archive_write_failure"])
def test_r22_11d_a_failure_after_opening_holdout_gpx_keeps_the_opened_record_and_blocks_a_rerun(
        ws, opened, gpx_reads, capsys, monkeypatch, cause, reason):
    sizes = cause(ws, monkeypatch)
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.stage == "holdout_opened" and info.value.reason == reason and info.value.opened is True
    if reason == "write_failed":
        assert sizes == [128] and not os.path.lexists(_partial(ws.archive))   # a real partial write, removed
    _no_private_text(str(info.value), ws)
    assert ws.opened_record.exists() and not ws.archive.exists()
    record = ws.opened_record.read_bytes()
    # the same arguments again: refused before any GPX file is opened, the opened record unchanged
    refused(ws, opened, gpx_reads, "holdout_already_opened", opened_before=record)
    opened.clear()
    gpx_reads.clear()
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.err.startswith("refused (no GPX file was opened): ") and "holdout_already_opened" in captured.err
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert ws.opened_record.read_bytes() == record and not ws.archive.exists()


def test_r22_11e_an_opened_record_that_cannot_be_written_opens_no_holdout_gpx(ws, opened, gpx_reads, monkeypatch):
    """The opened record appears after the IS-2 check: write_text_once refuses, no holdout GPX is opened."""
    real = he.geometry.trimmed_track

    def appear(points, params):
        if not ws.opened_record.exists():
            ws.opened_record.write_bytes(b"appeared during the run")
        return real(points, params)

    monkeypatch.setattr(he.geometry, "trimmed_track", appear)
    opened.clear()
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.stage == "pace_only" and info.value.reason == "opened_record_failed"
    assert _holdout_names().isdisjoint(gpx_reads) and _holdout_names().isdisjoint(_gpx_opened(opened, ws))
    assert ws.opened_record.read_bytes() == b"appeared during the run" and not ws.archive.exists()


def test_r22_10_the_stage_is_one_of_three_and_the_texts_suggest_nothing():
    assert he.STAGE_PREFIX.keys() == {"before_gpx", "pace_only", "holdout_opened"}
    with pytest.raises(ValueError):
        he.HoldoutRefused("x", "y", stage="opened")
    phrases = [prefix for prefix, _ in he.STAGE_PREFIX.values()] + [
        n for _, base in he.STAGE_PREFIX.values() for n in base] + [
        getattr(he, name) for name in dir(he) if name.isupper() and isinstance(getattr(he, name), str)
        and name.endswith(("_LEFT", "_EXISTS", "_MISMATCH", "_RECORD", "_REMOVED", "_STAYS", "_WARNING", "ARCHIVE"))]
    for text in phrases:  # facts only: nothing tells anyone to delete, clear or run again (AR-22-1 to AR-22-5)
        assert not re.search(r"delete|clear|rerun|run again|retry|remove the|try again", text.lower()), text
    holdout = he.HoldoutRefused("write_failed", "m", stage="holdout_opened", notes=(he.NO_ARCHIVE,))
    assert he.stage_text(holdout) == ("failed after opening holdout GPX files (no archive was written; the opened "
                                      "record stays in the archive folder)")


def _calls(tree, owner: str, names: set[str]) -> list[ast.Call]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr in names and isinstance(n.func.value, ast.Name) and n.func.value.id == owner]


def test_r22_17c_deletion_only_touches_staging_names_and_final_names_are_only_linked(ws, monkeypatch, open_modes):
    """AST: no os.rename, os.replace, shutil, truncate; the one removal call is os.unlink inside
    _remove_staging, and the one creation of a final name is os.link inside _publish. Runtime: every
    removal is of a `.partial` name, every link creates a final name, and no final name is ever
    opened for writing, appending or update (a success and a failure run)."""
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not _calls(tree, "os", {"rename", "replace", "renames", "remove", "rmdir", "removedirs", "truncate",
                                   "ftruncate"})
    assert "truncate" not in attrs and "shutil" not in {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) and "shutil" in ast.dump(n) for n in ast.walk(tree))
    functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    unlinks = _calls(tree, "os", {"unlink"})
    assert len(unlinks) == 1 and unlinks[0] in list(ast.walk(functions["_remove_staging"]))
    assert [c for c in ast.walk(tree) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
            and c.func.attr == "unlink"] == unlinks                       # no Path.unlink either
    links = _calls(tree, "os", {"link"})
    assert len(links) == 1 and links[0] in list(ast.walk(functions["_publish"]))

    removed, linked = [], []
    real_unlink, real_link = os.unlink, os.link
    monkeypatch.setattr(os, "unlink", lambda path, *a, **k: (removed.append(Path(path).name), real_unlink(path, *a, **k))[1])
    monkeypatch.setattr(os, "link", lambda src, dst, *a, **k: (linked.append((Path(src).name, Path(dst).name)),
                                                                real_link(src, dst, *a, **k))[1])
    ws.run()
    finals = {he.OPENED_FILE, he.ARCHIVE_FILE}
    assert removed == [he.OPENED_FILE + ".partial", he.ARCHIVE_FILE + ".partial"]
    assert linked == [(n + ".partial", n) for n in (he.OPENED_FILE, he.ARCHIVE_FILE)]
    written = {Path(path).name.lower() for path, mode in open_modes if set(mode) & set("wax+")}
    assert written.isdisjoint({n.lower() for n in finals})
    assert {n.lower() + ".partial" for n in finals} <= written


# --- R-22-16, R-22-17: publication through the staging names (CL-E1-22) ---------------------------
REAL_PATH_OPEN = Path.open


class _FaultyHandle:
    """Wraps the real handle of a staging file. `fail`: write (128 bytes are written and flushed,
    then ENOSPC), flush or close (after every byte was written)."""

    def __init__(self, handle, fail: str):
        self.handle, self.fail = handle, fail

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.handle.close()
        if self.fail == "close" and exc[0] is None:
            raise OSError(errno.EIO, "synthetic close failure")
        return False

    def write(self, data):
        if self.fail == "write":
            self.handle.write(data[:128])
            self.handle.flush()
            raise OSError(errno.ENOSPC, "synthetic disk full")
        return self.handle.write(data)

    def flush(self):
        self.handle.flush()
        if self.fail == "flush":
            raise OSError(errno.EIO, "synthetic flush failure")

    def fileno(self):
        return self.handle.fileno()


def _fault_on_staging(mp, final_name: str, fail: str) -> None:
    """A fault in the staging file of `final_name`: write, flush or close through the handle, fsync
    through os.fsync on that file's descriptor (after every byte was written and flushed)."""
    staging = final_name + ".partial"
    handles = {}

    def open_with_fault(path, mode="r", *args, **kwargs):
        handle = REAL_PATH_OPEN(path, mode, *args, **kwargs)
        if Path(path).name == staging and mode == "xb":
            handles["fd"] = handle.fileno()
            return _FaultyHandle(handle, fail) if fail in ("write", "flush", "close") else handle
        return handle

    mp.setattr(Path, "open", open_with_fault)
    if fail == "fsync":
        real_fsync = os.fsync

        def fsync(fd):
            real_fsync(fd)
            if fd == handles.get("fd"):
                raise OSError(errno.EIO, "synthetic fsync failure")

        mp.setattr(os, "fsync", fsync)


def _link_fault(mp, final_name: str, kind: str) -> None:
    """os.link to `final_name` fails: `unsupported` (an OSError of a folder without hard links) or
    `appears` (the final name appears after the IS-2 check, so the real link raises FileExistsError)."""
    real_link = os.link

    def link(src, dst, *args, **kwargs):
        if Path(dst).name == final_name:
            if kind == "unsupported":
                raise OSError(getattr(errno, "EOPNOTSUPP", errno.EPERM), "synthetic: no hard links here")
            Path(dst).write_bytes(b"not written by this run")
        return real_link(src, dst, *args, **kwargs)

    mp.setattr(os, "link", link)


def _unlink_fault(mp, staging_name: str, sizes: list | None = None) -> None:
    """os.unlink of `staging_name` fails (records the staging file's size at that moment)."""
    real_unlink = os.unlink

    def unlink(path, *args, **kwargs):
        if Path(path).name == staging_name:
            if sizes is not None:
                sizes.append(os.path.getsize(path))
            raise PermissionError(errno.EACCES, "synthetic: cannot remove")
        return real_unlink(path, *args, **kwargs)

    mp.setattr(os, "unlink", unlink)


def _staging_sizes_at_removal(mp, staging_name: str) -> list:
    sizes: list = []
    real_unlink = os.unlink

    def unlink(path, *args, **kwargs):
        if Path(path).name == staging_name:
            sizes.append(os.path.getsize(path))
        return real_unlink(path, *args, **kwargs)

    mp.setattr(os, "unlink", unlink)
    return sizes


def _rerun_is_refused(ws, opened, gpx_reads, capsys, reason: str) -> None:
    """R-22-16: the same arguments again, API and CLI: refused before any GPX file is opened, and the
    files in the archive folder keep their bytes."""
    before = {p.name: p.read_bytes() for p in ws.archive_dir.iterdir()}
    for attempt in ("api", "cli"):
        opened.clear()
        gpx_reads.clear()
        capsys.readouterr()
        if attempt == "api":
            with pytest.raises(he.HoldoutRefused) as info:
                ws.run()
            assert info.value.reason == reason and info.value.stage == "before_gpx"
        else:
            assert he.main(ws.argv()) == 2
            err = capsys.readouterr().err
            assert err.startswith("refused (no GPX file was opened): ") and reason in err
            _no_private_text(err, ws)
        assert _gpx_opened(opened, ws) == [] and gpx_reads == []
        assert {p.name: p.read_bytes() for p in ws.archive_dir.iterdir()} == before


def _archive_failure(ws, capsys, reason: str, notes: tuple) -> str:
    """Run the CLI once with the fault in place; it fails after opening holdout GPX files."""
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    expected = "failed after opening holdout GPX files (" + "; ".join(notes + (he.OPENED_STAYS,)) + "): "
    assert captured.err.startswith(expected) and f"({reason})" in captured.err, captured.err
    _no_private_text(captured.err, ws)
    return captured.err


@pytest.mark.parametrize("fail", ["write", "flush", "fsync", "close"])
def test_r22_16ab_an_archive_staging_fault_leaves_no_archive_and_blocks_a_rerun(ws, opened, gpx_reads, capsys,
                                                                               fail):
    """(a) 128 bytes written then ENOSPC; (b) flush, fsync, close failing after the bytes are written."""
    with pytest.MonkeyPatch.context() as mp:
        _fault_on_staging(mp, he.ARCHIVE_FILE, fail)
        sizes = _staging_sizes_at_removal(mp, he.ARCHIVE_FILE + ".partial")
        _archive_failure(ws, capsys, "write_failed", (he.NO_ARCHIVE,))
    assert sizes and (sizes[0] == 128 if fail == "write" else sizes[0] > 128)  # bytes were in the staging file
    assert not os.path.lexists(ws.archive) and not os.path.lexists(_partial(ws.archive))
    record = fm.parse_strict_json(ws.opened_record.read_bytes())
    assert record["format"] == "e1-holdout-opened/1"
    _rerun_is_refused(ws, opened, gpx_reads, capsys, "holdout_already_opened")


@pytest.mark.parametrize("kind, reason, note", [("unsupported", "write_failed", "NO_ARCHIVE"),
                                                ("appears", "archive_name_exists", "ARCHIVE_NAME_EXISTS")])
def test_r22_16c_an_archive_link_failure(ws, opened, gpx_reads, capsys, kind, reason, note):
    with pytest.MonkeyPatch.context() as mp:
        _link_fault(mp, he.ARCHIVE_FILE, kind)
        _archive_failure(ws, capsys, reason, (getattr(he, note),))
    assert not os.path.lexists(_partial(ws.archive)) and ws.opened_record.exists()
    if kind == "appears":
        assert ws.archive.read_bytes() == b"not written by this run"   # not changed
        _rerun_is_refused(ws, opened, gpx_reads, capsys, "archive_exists")
    else:
        assert not os.path.lexists(ws.archive)
        _rerun_is_refused(ws, opened, gpx_reads, capsys, "holdout_already_opened")


def test_r22_16d_an_archive_write_failure_whose_staging_cannot_be_removed(ws, opened, gpx_reads, capsys):
    with pytest.MonkeyPatch.context() as mp:
        _fault_on_staging(mp, he.ARCHIVE_FILE, "write")
        _unlink_fault(mp, he.ARCHIVE_FILE + ".partial")
        _archive_failure(ws, capsys, "write_failed", (he.NO_ARCHIVE, he.ARCHIVE_STAGING_LEFT))
    assert not os.path.lexists(ws.archive)
    assert _partial(ws.archive).stat().st_size == 128 and ws.opened_record.exists()
    _rerun_is_refused(ws, opened, gpx_reads, capsys, "holdout_already_opened")


def test_r22_16e_an_archive_published_whose_staging_cannot_be_removed_is_a_success(ws, opened, gpx_reads, capsys):
    with pytest.MonkeyPatch.context() as mp:
        _unlink_fault(mp, he.ARCHIVE_FILE + ".partial")
        capsys.readouterr()
        assert he.main(ws.argv()) == 0
        captured = capsys.readouterr()
    data = ws.archive.read_bytes()
    fm.parse_strict_json(data)
    assert captured.out.splitlines() == ["holdout trips: 3", "reference pace trips: 9",
                                         f"archive sha256: {fm.rule_b_sha256(data)}"]
    assert captured.err.splitlines() == ["warning: the archive's staging name was not removed"]
    assert _partial(ws.archive).read_bytes() == data      # the same complete bytes under two names
    _rerun_is_refused(ws, opened, gpx_reads, capsys, "archive_exists")


@pytest.mark.parametrize("case", ["partial_write", "partial_write_staging_left", "link_unsupported",
                                  "staging_not_removed"])
def test_r22_16f_an_opened_record_publication_failure_opens_no_holdout_gpx(ws, opened, gpx_reads, capsys, case):
    notes = {"partial_write": (he.NO_OPENED_RECORD,), "link_unsupported": (he.NO_OPENED_RECORD,),
             "partial_write_staging_left": (he.NO_OPENED_RECORD, he.OPENED_STAGING_LEFT),
             "staging_not_removed": (he.OPENED_STAGING_NOT_REMOVED,)}[case]
    with pytest.MonkeyPatch.context() as mp:
        if case == "partial_write":
            _fault_on_staging(mp, he.OPENED_FILE, "write")
        elif case == "partial_write_staging_left":
            _fault_on_staging(mp, he.OPENED_FILE, "write")
            _unlink_fault(mp, he.OPENED_FILE + ".partial")
        elif case == "link_unsupported":
            _link_fault(mp, he.OPENED_FILE, "unsupported")
        else:
            _unlink_fault(mp, he.OPENED_FILE + ".partial")
        opened.clear()
        gpx_reads.clear()
        capsys.readouterr()
        assert he.main(ws.argv()) == 2
        captured = capsys.readouterr()
    expected = ("refused after opening pace GPX files only (no holdout GPX file was opened; "
                + "; ".join(notes) + "): ")
    assert captured.err.startswith(expected) and "(opened_record_failed)" in captured.err, captured.err
    _no_private_text(captured.err, ws)
    assert _holdout_names().isdisjoint(gpx_reads) and _holdout_names().isdisjoint(_gpx_opened(opened, ws))
    assert len(gpx_reads) == len(PACE_IDS) and not os.path.lexists(ws.archive)
    if case == "staging_not_removed":
        assert ws.opened_record.exists() and _partial(ws.opened_record).exists()
        _rerun_is_refused(ws, opened, gpx_reads, capsys, "holdout_already_opened")
    elif case == "partial_write_staging_left":
        assert not os.path.lexists(ws.opened_record) and _partial(ws.opened_record).stat().st_size == 128
        _rerun_is_refused(ws, opened, gpx_reads, capsys, "opened_staging_exists")
    else:
        assert not os.path.lexists(ws.opened_record) and not os.path.lexists(_partial(ws.opened_record))
        with pytest.MonkeyPatch.context() as mp:   # the API reports the same stage
            if case == "partial_write":
                _fault_on_staging(mp, he.OPENED_FILE, "write")
            else:
                _link_fault(mp, he.OPENED_FILE, "unsupported")
            gpx_reads.clear()
            with pytest.raises(he.HoldoutRefused) as info:
                ws.run()
        assert info.value.stage == "pace_only" and info.value.notes == notes
        assert _holdout_names().isdisjoint(gpx_reads)


def test_r22_16g_an_archive_that_does_not_verify_after_publication(ws, opened, gpx_reads, capsys):
    with pytest.MonkeyPatch.context() as mp:
        real = fm.rule_b_file_sha256
        mp.setattr(fm, "rule_b_file_sha256",
                   lambda path: "0" * 64 if Path(path).name == he.ARCHIVE_FILE else real(path))
        _archive_failure(ws, capsys, "archive_mismatch", (he.ARCHIVE_MISMATCH,))
    assert ws.archive.exists() and not os.path.lexists(_partial(ws.archive))
    fm.parse_strict_json(ws.archive.read_bytes())         # complete, and not changed
    _rerun_is_refused(ws, opened, gpx_reads, capsys, "archive_exists")


def test_r22_17a_a_success_leaves_two_final_names_with_one_link_each(ws, capsys, monkeypatch):
    events = []
    real_fsync, real_link = os.fsync, os.link
    monkeypatch.setattr(os, "fsync", lambda fd: (events.append("fsync"), real_fsync(fd))[1])
    monkeypatch.setattr(os, "link", lambda src, dst: (events.append(f"link {Path(dst).name}"), real_link(src, dst))[1])
    capsys.readouterr()
    assert he.main(ws.argv()) == 0
    out = capsys.readouterr()
    assert out.err == ""
    assert events == ["fsync", f"link {he.OPENED_FILE}", "fsync", f"link {he.ARCHIVE_FILE}"]
    assert sorted(p.name for p in ws.archive_dir.iterdir()) == sorted([he.ARCHIVE_FILE, he.OPENED_FILE])
    for final in (ws.archive, ws.opened_record):
        assert os.stat(final).st_nlink == 1
        assert b"\r" not in final.read_bytes() and final.read_bytes().endswith(b"}\n")
    assert out.out.splitlines()[-1] == f"archive sha256: {fm.rule_b_file_sha256(ws.archive)}"


@pytest.mark.parametrize("name", ["e1-holdout-archive.json", "e1-holdout-opened.json",
                                  "e1-holdout-archive.json.partial", "e1-holdout-opened.json.partial"])
def test_r22_17b_each_of_the_four_names_alone_refuses_before_any_gpx(ws, opened, gpx_reads, capsys, name):
    (ws.archive_dir / name).write_bytes(b"left from an earlier run")
    reason = {"e1-holdout-archive.json": "archive_exists", "e1-holdout-opened.json": "holdout_already_opened",
              "e1-holdout-archive.json.partial": "archive_staging_exists",
              "e1-holdout-opened.json.partial": "opened_staging_exists"}[name]
    _rerun_is_refused(ws, opened, gpx_reads, capsys, reason)
    assert sorted(p.name for p in ws.archive_dir.iterdir()) == [name]   # nothing is cleared


# --- Cycle 2: R2-22-01 (FA ruling issue22-c1 §3.2) and CL-E1-23 (R-22-19, R-22-20) -------------------
def _landmarks_with(names: dict[str, str] | None = None, sources: dict[str, str] | None = None) -> bytes:
    """The two invented landmarks of _landmarks_bytes() (A and B lie on T201's selected segment), with
    names or sources replaced, written as pure ASCII JSON (non-ASCII and surrogates as escapes)."""
    marks = json.loads(_landmarks_bytes())["landmarks"]
    for mark in marks:
        old = mark["name"]
        mark["name"] = (names or {}).get(old, old)
        mark["source"] = (sources or {}).get(old, mark["source"])
    data = (json.dumps({"landmarks": marks}, ensure_ascii=True) + "\n").encode("ascii")
    return data


def _recording(mp, holder, name: str) -> list:
    """Record the exception types raised by the real function `holder.name` (it still runs)."""
    raised: list = []
    real = getattr(holder, name)

    def wrapper(*args, **kwargs):
        try:
            return real(*args, **kwargs)
        except Exception as error:
            raised.append(type(error))
            raise

    mp.setattr(holder, name, wrapper)
    return raised


@pytest.mark.parametrize("names, sources", [({"Synthetic Landmark A": "Synthetic Landmark \ud800"}, None),
                                            ({"Synthetic Landmark B": "Synthetic Landmark \udfff"}, None),
                                            (None, {"Synthetic Landmark A": "invented \ud800 source"})],
                         ids=["name_lone_high_surrogate", "name_lone_low_surrogate", "source_lone_surrogate"])
def test_r22_20_a_landmark_string_with_a_surrogate_is_refused_before_any_gpx(ws, opened, gpx_reads, capsys,
                                                                            names, sources):
    """CL-E1-23 (R-22-19, R-22-20; FA closure evidence item 1 as changed by decision-20261119-issue22-qda3
    §4): the bytes are pure ASCII, E1-3 freezes them (hash only), and the landmark lies on the segment
    T201 selects; still refused before any GPX file is opened, with no opened record and no archive."""
    content = _landmarks_with(names, sources)
    assert content.isascii() and b"\\ud" in content
    manifest, frozen, landmarks = _freeze_with_landmarks(ws, "surrogate", content)
    parsed = fm.parse_strict_json(content)["landmarks"]                  # the strict parser accepts it
    track = he.geometry.trimmed_track(read_gpx(ws.gpx / GPX_NAME["T201"])[0], IngestParams())
    used = {n for s_ in he.geometry.select_segments(he.geometry.landmark_passes(
        track, [{k: m[k] for k in ("name", "lat", "lon")} for m in parsed])) for n in (s_["from"], s_["to"])}
    assert {m["name"] for m in parsed} == used                            # both landmarks would be used
    refused(ws, opened, gpx_reads, "landmarks", manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks)
    argv = ["--manifest", str(manifest), "--frozen-dir", str(frozen), "--gpx-dir", str(ws.gpx),
            "--trip-manifest", str(ws.trips), "--landmarks", str(landmarks), "--archive-dir", str(ws.archive_dir)]
    opened.clear()
    gpx_reads.clear()
    capsys.readouterr()
    assert he.main(argv) == 2
    err = capsys.readouterr().err
    assert err.startswith("refused (no GPX file was opened): ") and "(landmarks)" in err
    _no_private_text(err, ws)
    assert "Synthetic" not in err and "\\ud" not in err.lower() and not any(0xD800 <= ord(c) <= 0xDFFF for c in err)
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert sorted(p_.name for p_ in ws.archive_dir.iterdir()) == []


def test_r22_20_paired_escapes_and_non_ascii_names_are_accepted(ws):
    """CL-E1-23 item 1: a paired escape is one scalar value (U+1F600); non-ASCII text conforms. Both
    names reach the archive (T201's segment) and the archive parses strictly."""
    pair = chr(0xD83D) + chr(0xDE00)          # json.dumps writes it as the escape pair \ud83d\ude00
    chinese = "\u5408\u6210\u5730\u6a19\u4e59"   # an invented non-ASCII name
    content = _landmarks_with({"Synthetic Landmark A": f"Synthetic {pair} A", "Synthetic Landmark B": chinese})
    assert content.isascii() and b"\\ud83d\\ude00" in content
    manifest, frozen, landmarks = _freeze_with_landmarks(ws, "paired", content)
    ws.run(manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks)
    archive = fm.parse_strict_json(ws.archive.read_bytes())
    (segment,) = {t["trip_id"]: t for t in archive["trips"]}["T201"]["segments"]
    assert (segment["from"], segment["to"]) == ("Synthetic \U0001F600 A", chinese)


def _nonfinite_into_the_archive(mp):
    """An upstream result with a non-finite number: the real overlap result gets n_near = NaN."""
    real = he.geometry.overlap
    mp.setattr(he.geometry, "overlap", lambda track, references: dict(real(track, references), n_near=float("nan")))
    return ValueError


def _unencodable_into_the_archive(mp):
    """An upstream result with an unencodable string: the real segment selection gets a surrogate name."""
    real = he.geometry.select_segments
    mp.setattr(he.geometry, "select_segments",
               lambda passes: [dict(s_, to="Synthetic \ud800") for s_ in real(passes)])
    return UnicodeEncodeError


ARCHIVE_TEXT_FAULTS = {"nonfinite_number": _nonfinite_into_the_archive,
                       "unencodable_string": _unencodable_into_the_archive}


@pytest.mark.parametrize("entry", sorted(ARCHIVE_TEXT_FAULTS))
def test_r2_22_01_an_archive_content_that_cannot_be_written_fails_with_the_holdout_stage(
        ws, base, tmp_path, opened, gpx_reads, capsys, entry):
    """FA closure evidence item 2 (and the encoding entry): the failure is raised by the module's own
    json.dumps (allow_nan=False) or str.encode; result 1 of the FA ruling, then a refused rerun."""
    with pytest.MonkeyPatch.context() as mp:
        expected = ARCHIVE_TEXT_FAULTS[entry](mp)
        dumps = _recording(mp, he.json, "dumps")
        encoded = _recording(mp, he, "_encoded")
        with pytest.raises(he.HoldoutRefused) as info:
            ws.run()
    error = info.value
    assert encoded == [expected] and (dumps == [ValueError] if expected is ValueError else dumps == [])
    assert error.stage == "holdout_opened" and error.reason == "write_failed" and error.notes == (he.NO_ARCHIVE,)
    assert error.__cause__ is None and error.__context__ is None          # no exception holding the content
    _no_private_text(str(error), ws)
    assert "nan" not in str(error).lower() and "Synthetic" not in str(error)
    assert not os.path.lexists(ws.archive) and not os.path.lexists(_partial(ws.archive))
    assert ws.opened_record.exists() and not os.path.lexists(_partial(ws.opened_record))
    assert _holdout_names() <= set(gpx_reads)
    _rerun_is_refused(ws, opened, gpx_reads, capsys, "holdout_already_opened")
    # the CLI on a fresh copy, same fault: it says the holdout GPX files were opened and no archive written
    shutil.copytree(base, tmp_path / "ws_cli")
    other = Workspace(tmp_path / "ws_cli")
    with pytest.MonkeyPatch.context() as mp:
        ARCHIVE_TEXT_FAULTS[entry](mp)
        mp.setattr(he, "evaluate", lambda **kw: REAL_EVALUATE(**{"repo_root": other.repo, "now": EVAL_NOW, **kw}))
        capsys.readouterr()
        assert he.main(other.argv()) == 2
        captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("failed after opening holdout GPX files (no archive was written; the opened "
                                   "record stays in the archive folder): holdout evaluation refused (write_failed)")
    _no_private_text(captured.err, other)
    assert "failed (" not in captured.err and "nan" not in captured.err.lower() and "Synthetic" not in captured.err
    assert other.opened_record.exists() and not os.path.lexists(other.archive)


def _unencodable_into_the_opened_record(mp):
    real = fm.read_manifest
    mp.setattr(fm, "read_manifest", lambda path: dataclasses.replace(real(path), sha256="\udfff" * 64))
    return UnicodeEncodeError


def _nonfinite_into_the_opened_record(mp):
    real = fm.read_manifest
    mp.setattr(fm, "read_manifest", lambda path: dataclasses.replace(real(path), sha256=float("inf")))
    return ValueError


OPENED_TEXT_FAULTS = {"unencodable_string": _unencodable_into_the_opened_record,
                      "nonfinite_number": _nonfinite_into_the_opened_record}


@pytest.mark.parametrize("entry", sorted(OPENED_TEXT_FAULTS))
def test_r2_22_01_an_opened_record_content_that_cannot_be_written_opens_no_holdout_gpx(
        ws, opened, gpx_reads, capsys, entry):
    """FA closure evidence item 3: the value read_manifest gives (only used in the opened record and
    the archive) is replaced by an unencodable string or a non-finite number; the module's own
    str.encode or json.dumps fails: stage pace_only, no holdout GPX file opened, no opened record."""
    for attempt in ("api", "cli"):
        opened.clear()
        gpx_reads.clear()
        with pytest.MonkeyPatch.context() as mp:
            expected = OPENED_TEXT_FAULTS[entry](mp)
            encoded = _recording(mp, he, "_encoded")
            if attempt == "api":
                with pytest.raises(he.HoldoutRefused) as info:
                    ws.run()
            else:
                capsys.readouterr()
                assert he.main(ws.argv()) == 2
                err = capsys.readouterr().err
        assert encoded == [expected]
        if attempt == "api":
            error = info.value
            assert error.stage == "pace_only" and error.reason == "opened_record_failed"
            assert error.notes == (he.NO_OPENED_RECORD,) and error.__context__ is None and error.__cause__ is None
            _no_private_text(str(error), ws)
        else:
            assert err.startswith("refused after opening pace GPX files only (no holdout GPX file was opened; no "
                                  "opened record was written): holdout evaluation refused (opened_record_failed)")
            _no_private_text(err, ws)
            assert "inf" not in err.lower() and not any(0xD800 <= ord(c) <= 0xDFFF for c in err)
        assert gpx_reads == [GPX_NAME[t] for t in PACE_IDS]
        assert _holdout_names().isdisjoint(_gpx_opened(opened, ws))
        assert sorted(p_.name for p_ in ws.archive_dir.iterdir()) == []


NET_FAULTS = {  # FA ruling §3.2 item 4: any other exception inside evaluate leaves with its stage
    "before_gpx": ("_check_roles", "before_gpx", ()),
    "pace_only": ("_encoded", "pace_only", ("no opened record was written",)),
    "holdout_opened": ("validate_public_private_pair", "holdout_opened", ("no archive was written",)),
}


@pytest.mark.parametrize("where", sorted(NET_FAULTS))
def test_r2_22_01_any_other_failure_leaves_with_the_stage_reached(ws, opened, gpx_reads, capsys, monkeypatch,
                                                                  where):
    name, stage, notes = NET_FAULTS[where]

    def unexpected(*args, **kwargs):
        raise RuntimeError("synthetic unexpected failure /a/path T201 1.5")

    monkeypatch.setattr(he, name, unexpected)
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    error = info.value
    assert (error.reason, error.stage, error.notes) == ("unexpected_failure", stage, notes)
    assert str(error) == "holdout evaluation refused (unexpected_failure): RuntimeError"
    assert error.__context__ is None and error.__cause__ is None
    if stage == "before_gpx":
        assert gpx_reads == []
    elif stage == "pace_only":
        assert _holdout_names().isdisjoint(gpx_reads) and not os.path.lexists(ws.opened_record)
    else:
        assert _holdout_names() <= set(gpx_reads) and ws.opened_record.exists() and not ws.archive.exists()
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    err = capsys.readouterr().err
    assert "failed (" not in err
    if stage == "holdout_opened":   # the opened record from the API run refuses this one before any GPX
        assert err.startswith("refused (no GPX file was opened): ") and "(holdout_already_opened)" in err
    else:
        assert err.startswith(he.stage_text(error) + ": ") and "(unexpected_failure): RuntimeError" in err
    _no_private_text(err, ws)


# --- AC (5): no pace table, frozen folders unchanged ----------------------------------------------
FORBIDDEN = {"create_pace_table", "build_pace_table", "loo_folds", "margin_from_residuals"}


def test_ac5_the_module_neither_imports_nor_calls_the_pace_table_builders():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names |= {alias.name for alias in node.names} | {alias.asname for alias in node.names if alias.asname}
            assert not (node.module or "").startswith("moto_copilot.pace")
        elif isinstance(node, ast.Import):
            names |= {alias.name.split(".")[-1] for alias in node.names}
            assert not any(alias.name.startswith("moto_copilot.pace") for alias in node.names)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
    assert FORBIDDEN.isdisjoint(names)
    assert "metrics" not in names     # E1-4 is used only through E1-5
    assert {"json.load", "json.loads"}.isdisjoint(
        {f"{n.value.id}.{n.attr}" for n in ast.walk(tree) if isinstance(n, ast.Attribute)
         and isinstance(n.value, ast.Name)})                       # R-22-5, R-22-6: no other JSON parser


def _replace_builders(monkeypatch, forbidden) -> dict[str, int]:
    """R-22-12, CL-E1-20: every name, in every loaded module, bound to one of the four function objects
    (by identity) is replaced. Returns how many bindings were replaced per module name."""
    originals = {id(getattr(pace_table, name)) for name in FORBIDDEN}
    replaced: dict[str, int] = {}
    for module_name, module in list(sys.modules.items()):
        namespace = getattr(module, "__dict__", None)
        if not isinstance(namespace, dict):
            continue
        for attr, value in list(namespace.items()):
            if id(value) in originals and callable(value):
                monkeypatch.setattr(module, attr, forbidden)
                replaced[module_name] = replaced.get(module_name, 0) + 1
    return replaced


def test_ac5_a_run_calls_no_pace_table_builder(ws, monkeypatch):
    called: list[str] = []

    def forbidden(*args, **kwargs):
        called.append("called")
        raise AssertionError("a pace table builder was called")

    five = {"moto_copilot.pace": sys.modules["moto_copilot.pace"], "moto_copilot.pace.table": pace_table,
            "metrics": he.geometry.metrics, "geometry": he.geometry, he.__name__: he}
    present = {name: sum(1 for attr in FORBIDDEN if getattr(module, attr, None) is getattr(pace_table, attr))
               for name, module in five.items()}
    replaced = _replace_builders(monkeypatch, forbidden)
    assert {name: replaced.get(name, 0) for name in five} == present
    assert present["moto_copilot.pace"] == present["moto_copilot.pace.table"] == 4 and present["metrics"] >= 3
    ws.run()
    assert ws.archive.exists()
    assert called == []


def test_ac5_the_frozen_folders_keep_their_content_and_bytes(ws):
    before = ws.snapshot()
    ws.run()
    after = ws.snapshot()
    assert set(after) - set(before) == {f"archive/{he.ARCHIVE_FILE}",       # AC(6), R-22-11 (a): only the
                                        f"archive/{he.OPENED_FILE}"}        # archive and the opened record
    assert {k: v for k, v in after.items() if k in before} == before   # frozen folders, GPX, inputs unchanged


# --- AC (6): standard output and where the archive goes --------------------------------------------
def test_ac6_standard_output_has_counts_and_the_archive_hash_only(ws, capsys):
    capsys.readouterr()
    assert he.main(ws.argv()) == 0
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines == ["holdout trips: 3", "reference pace trips: 9",
                     f"archive sha256: {fm.rule_b_file_sha256(ws.archive)}"]
    assert captured.err == ""
    _no_private_text("\n".join(lines[:2]), ws)
    assert re.fullmatch(r"archive sha256: [0-9a-f]{64}", lines[2])


def test_ac6_the_command_line_with_its_defaults_on_a_freeze_of_this_repository(ws, capsys, monkeypatch):
    """`main` unpatched: the plan path and the FM-6 code resolve in this repository (the API default).
    E1-3 freezes the synthetic rows with this repository's plan and code into pytest's temporary
    directory; the holdout evaluation then verifies the same plan and code."""
    monkeypatch.setattr(he, "evaluate", REAL_EVALUATE)
    (ws.root / "frozen_here").mkdir()
    manifest = ws.root / "manifests" / "FM-20261119-04.json"
    freeze_mod.freeze(derived_path=ws.root / "rebuild" / "derived_segments_private.json", trip_manifest_path=ws.trips,
                      out_dir=ws.root / "frozen_here", research_number=1,
                      plan_path=REPO_ROOT.joinpath(*fm.PLAN_PATH.split("/")), plan_id=PLAN_ID,
                      manifest_id="FM-20261119-04", manifest_path=manifest, landmarks_path=None,
                      landmarks_basis=None, data_origin="synthetic", repo_root=REPO_ROOT, now=NOW)
    argv = ["--manifest", str(manifest), "--frozen-dir", str(ws.root / "frozen_here"), "--gpx-dir", str(ws.gpx),
            "--trip-manifest", str(ws.trips), "--no-landmarks", "--archive-dir", str(ws.archive_dir)]
    capsys.readouterr()
    assert he.main(argv) == 0
    captured = capsys.readouterr()
    assert captured.out.splitlines() == ["holdout trips: 3", "reference pace trips: 9",
                                         f"archive sha256: {fm.rule_b_file_sha256(ws.archive)}"]
    archive = fm.parse_strict_json(ws.archive.read_bytes())
    assert archive["manifest_id"] == "FM-20261119-04" and archive["data_origin"] == "synthetic"
    assert re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+08:00", archive["created_at"])


@pytest.mark.parametrize("case", ["holdout_hash", "pace_trip_excluded", "trip_manifest_1e999"])
def test_ac6_a_refusal_on_the_command_line_shows_no_private_value(ws, capsys, case):
    TRIP_MANIFEST_CASES[case][1](ws)
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("refused (no GPX file was opened): holdout evaluation refused (")
    _no_private_text(captured.err, ws)


@pytest.mark.parametrize("argv_change", [
    lambda a: a + ["--trips", "T201"],                          # an unknown option and a trip id
    lambda a: a + ["T201"],                                     # an extra value
    lambda a: [x for x in a if x != "--landmarks" and not x.endswith("landmarks.json")],  # neither landmark option
    lambda a: a + ["--no-landmarks"],                           # both landmark options
    lambda a: a[2:],                                            # --manifest missing
])
def test_ac6_argument_errors_do_not_echo_values(ws, argv_change):
    err, out = io.StringIO(), io.StringIO()
    with redirect_stderr(err), redirect_stdout(out), pytest.raises(SystemExit) as info:
        he.main(argv_change(ws.argv()))
    assert info.value.code == 2
    assert out.getvalue() == ""
    assert err.getvalue().startswith("refused (invalid_arguments): ")
    _no_private_text(err.getvalue(), ws)
    assert not ws.archive.exists()


def test_ac6_a_failure_after_opening_writes_no_archive_and_says_so(ws, capsys, opened, gpx_reads):
    (ws.gpx / GPX_NAME["T203"]).write_bytes(b"<gpx><trk><trkseg><trkpt lat=")  # unreadable synthetic GPX
    capsys.readouterr()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.err.startswith("failed after opening holdout GPX files (no archive was written; the opened "
                                   "record stays in the archive folder): ")
    _no_private_text(captured.err, ws)
    assert not ws.archive.exists() and ws.opened_record.exists()
    record = ws.opened_record.read_bytes()
    # R-22-11 (d): the second call with the same arguments is refused before any GPX file is opened
    opened.clear()
    gpx_reads.clear()
    assert he.main(ws.argv()) == 2
    captured = capsys.readouterr()
    assert captured.err.startswith("refused (no GPX file was opened): ") and "holdout_already_opened" in captured.err
    _no_private_text(captured.err, ws)
    assert _gpx_opened(opened, ws) == [] and gpx_reads == []
    assert not ws.archive.exists() and ws.opened_record.read_bytes() == record


def test_ac6_rows_that_break_contract_1_write_no_archive(ws, monkeypatch):
    real = he.build_rows

    def broken(points, **kwargs):
        rows, report = real(points, **kwargs)
        return [dict(r, length_m=-1.0) for r in rows], report

    monkeypatch.setattr(he, "build_rows", broken)
    with pytest.raises(he.HoldoutRefused) as info:
        ws.run()
    assert info.value.reason == "contract_violation" and info.value.stage == "holdout_opened"
    _no_private_text(str(info.value), ws)
    assert not ws.archive.exists() and ws.opened_record.exists()


# --- AC (7): data_origin ------------------------------------------------------------------------
def test_ac7_data_origin_comes_from_the_manifest(ws, base, tmp_path):
    """The archive's data_origin and title follow the verified manifest. Here a second, separate copy
    of the synthetic workspace has its manifest relabelled `real` inside pytest's temporary directory
    to show that the value is carried, not fixed; that copy is never published and its content is
    synthetic. (Nothing is deleted to run again: each run has its own archive folder.)"""
    ws.run()
    assert fm.parse_strict_json(ws.archive.read_bytes())["data_origin"] == ws.manifest_obj()["data_origin"]
    shutil.copytree(base, tmp_path / "ws_real")
    other = Workspace(tmp_path / "ws_real")
    _rewrite_manifest(other, lambda m: m.update(data_origin="real"))
    other.run()
    assert fm.parse_strict_json(other.opened_record.read_bytes())["data_origin"] == "real"
    archive = fm.parse_strict_json(other.archive.read_bytes())
    assert archive["data_origin"] == "real" and archive["title"] == "E1 Lite holdout archive"


# --- R-22-4, R-22-6: the frozen files and the manifest only through E1-2 ---------------------------
def test_r22_4_r22_6_the_frozen_files_are_read_once_through_e1_2(ws, opened, monkeypatch):
    calls: list[str] = []
    for name in ("read_manifest", "verify_freeze", "verify_landmarks_file"):
        real = getattr(fm, name)

        def spy(*args, _real=real, _name=name, **kwargs):
            calls.append(_name)
            return _real(*args, **kwargs)

        monkeypatch.setattr(fm, name, spy)
    opened.clear()
    ws.run()
    assert calls == ["read_manifest", "verify_freeze", "verify_landmarks_file"]
    counts = {name: sum(1 for p in opened if Path(p).name == os.path.normcase(name))
              for name in (ws.manifest.name, "research-01.json", "derived-public-01.json")}
    assert counts == {ws.manifest.name: 1, "research-01.json": 1, "derived-public-01.json": 1}


def test_r22_4_the_reference_trips_are_the_verified_headers_trip_ids(ws, gpx_reads, monkeypatch):
    real = fm.verify_freeze

    def fewer(manifest, frozen_dir, repo_root):
        verified = real(manifest, frozen_dir, repo_root)
        return dataclasses.replace(verified, pace_header=dict(verified.pace_header, trip_ids=PACE_IDS[:4]))

    monkeypatch.setattr(fm, "verify_freeze", fewer)
    ws.run()
    assert gpx_reads[:4] == [GPX_NAME[t] for t in PACE_IDS[:4]]
    assert len(gpx_reads) == 4 + len(HOLDOUT_IDS)


def test_the_module_file_name_fits_fg_8():
    assert re.fullmatch(r"[a-z_]+([0-9][a-z_]*)?", MODULE_PATH.stem)
