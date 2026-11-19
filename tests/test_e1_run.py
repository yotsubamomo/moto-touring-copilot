"""E1-7 (Issue #23): the E1 run program `experiments/e1_lite/run_e1.py` and the end-to-end synthetic chain.

SPEC-E1 E1-7 AC(1) to AC(7); AP-12, RE-4, FM-8, IS-1, DD-E1-2, DD-E1-3; R-23-1 to R-23-18 (CL-E1-1, CL-E1-4,
CL-E1-6, CL-E1-7, CL-E1-8, CL-E1-9, CL-E1-15 to CL-E1-19, CL-E1-22, CL-E1-23).

Everything here is synthetic. The GPX files are generated zig-zag tracks next to 0 deg N, 0 deg E (open ocean)
with placeholder times in the year 2000, written to pytest's temporary directory (the same generator as
tests/test_e1_holdout_eval.py). Trip codes (T1xx pace, T2xx holdout, T301 excluded) are invented and are not the
real holdout list. The four "landmarks" are invented names at invented positions 30 m north of two generated
tracks. The routing engine is a transport double that answers with routes built here from the synthetic
tracks (shapes encoded here, road names and versions invented); an autouse fixture makes every socket call
fail. The rows come from the `ingest` rebuild (its CLI) of the synthetic GPX, the freeze manifest from E1-3
(`freeze.py`), the archive from E1-6 (`holdout_eval.py`, loaded only by the tests); the "repository" (plan and
FM-6 code) is synthetic too. Every input and output lives in pytest's temporary directory; nothing is written
to `experiments/freeze/`. Any number seen here is not an E1 Lite result.
"""
from __future__ import annotations

import ast
import dataclasses
import datetime as dt
import importlib.util
import inspect
import json
import math
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams
from moto_copilot.ingest import __main__ as ingest_cli
from moto_copilot.ingest.segments import haversine_m
from moto_copilot.pace import create_pace_table
from moto_copilot.routing import VALHALLA_ENDPOINT, HttpResponse, TransportError, decode_polyline6
from moto_copilot.routing import http_transport

REPO_ROOT = Path(__file__).resolve().parents[1]
E1_DIR = REPO_ROOT / "experiments" / "e1_lite"
MODULE_PATH = E1_DIR / "run_e1.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up
    spec.loader.exec_module(module)
    return module


# run_e1.py imports its siblings geometry.py and metrics.py by name, as a script in experiments/e1_lite/ would.
sys.path.insert(0, str(E1_DIR))
try:
    run = _load("e1_lite_run_e1", MODULE_PATH)
    he = _load("e1_lite_holdout_eval_for_run", E1_DIR / "holdout_eval.py")   # E1-6, only in the tests
finally:
    sys.path.remove(str(E1_DIR))
freeze_mod = _load("e1_lite_freeze_for_run", E1_DIR / "freeze.py")
metrics, geometry = run.metrics, run.geometry
REAL = {name: getattr(run, name) for name in ("pace_geometry", "engine_pairs", "fetch_engine_times", "report")}

TAIPEI = dt.timezone(dt.timedelta(hours=8))
NOW = dt.datetime(2026, 11, 19, 9, 0, tzinfo=TAIPEI)
EVAL_NOW = dt.datetime(2026, 11, 19, 10, 0, tzinfo=TAIPEI)
GEO_NOW = dt.datetime(2026, 11, 19, 11, 0, tzinfo=TAIPEI)
EARTH_RADIUS_M = 6_371_000.0
M_PER_DEG = EARTH_RADIUS_M * math.pi / 180.0
PACE_IDS = [f"T1{n:02d}" for n in range(1, 10)]   # nine synthetic pace trips: margin_basis loo_rule
HOLDOUT_IDS = ["T201", "T202", "T203"]
EXCLUDED_ID = "T301"
ALL_IDS = PACE_IDS + HOLDOUT_IDS + [EXCLUDED_ID]
MANIFEST_ID = "FM-20261119-01"
PLAN_ID = "E1-AP-v1"
PLAN_TEXT = "# Synthetic plan\n\nplan_id: E1-AP-v1\n\nA synthetic analysis plan for the tests.\n"
GPX_NAME = {t: f"synthetic-{t.lower()}.gpx" for t in ALL_IDS}
HOLDOUT_GEOMETRY = {"T201": (2, 0.0), "T202": (5, -20000.0), "T203": (7, 0.0)}  # pace geometry, metres north
# landmark name -> (generated geometry it lies beside, metres along that track); 30 m north of the track
LANDMARK_PLACES = {"Synthetic Landmark A": (2, 3500.0), "Synthetic Landmark B": (2, 20500.0),
                   "Synthetic Landmark C": (4, 3500.0), "Synthetic Landmark D": (4, 20500.0)}
LM_A, LM_B, LM_C, LM_D = sorted(LANDMARK_PLACES)
# the fake engine's routes: along a generated geometry, or with a 2 km detour (RE-5 then fails)
ROUTE_PLAN = {(LM_A, LM_B): ("along", 2, 1500), (LM_A, LM_D): ("along", 4, 1400), (LM_C, LM_B): ("detour", 4, 1600)}


# --- isolation of every test ---------------------------------------------------------------
@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


_OPENED: list[str] | None = None


def _audit(event: str, args: tuple) -> None:
    if event == "open" and _OPENED is not None and isinstance(args[0], (str, bytes, os.PathLike)):
        _OPENED.append(os.path.normcase(os.path.abspath(os.fsdecode(args[0]))))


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
def gpx_reads(monkeypatch):
    """The file names `run_e1` passes to `read_gpx` (the counter of AC(5))."""
    seen: list[str] = []
    real = run.read_gpx

    def counting(path):
        seen.append(Path(path).name)
        return real(path)

    monkeypatch.setattr(run, "read_gpx", counting)
    return seen


# --- synthetic tracks, GPX and landmarks --------------------------------------------------------
def _raw_track(trip_no: int) -> list[tuple[float, float, dt.datetime]]:
    """A zig-zag track of about 24 km near 0 N 0 E, one point per second (as in test_e1_holdout_eval.py)."""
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


def _holdout_track(trip_id: str):
    pace_no, north_m = HOLDOUT_GEOMETRY[trip_id]
    shift = dt.timedelta(days=100 + int(trip_id[1:]))
    return [(lat + north_m / M_PER_DEG, lon, t + shift) for lat, lon, t in _raw_track(pace_no)]


def _gpx_text(points) -> str:
    body = "".join(f'<trkpt lat="{lat:.7f}" lon="{lon:.7f}"><time>{t.strftime("%Y-%m-%dT%H:%M:%SZ")}</time></trkpt>'
                   for lat, lon, t in points)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<gpx version="1.1" creator="synthetic-test" xmlns="http://www.topografix.com/GPX/1/1">'
            f"<trk><trkseg>{body}</trkseg></trk></gpx>\n")


def _along(points) -> list[float]:
    cum = [0.0]
    for (a_lat, a_lon, _), (b_lat, b_lon, _) in zip(points, points[1:]):
        cum.append(cum[-1] + math.hypot((b_lat - a_lat) * M_PER_DEG, (b_lon - a_lon) * M_PER_DEG))
    return cum


def _landmark_positions() -> dict[str, tuple[float, float]]:
    out = {}
    for name, (trip_no, at) in LANDMARK_PLACES.items():
        points = _raw_track(trip_no)
        cum = _along(points)
        i = min(range(len(points)), key=lambda k: abs(cum[k] - at))
        out[name] = (points[i][0] + 30.0 / M_PER_DEG, points[i][1])
    return out


def _landmarks_bytes() -> bytes:
    marks = [{"name": name, "lat": lat, "lon": lon, "source": "invented for the tests"}
             for name, (lat, lon) in _landmark_positions().items()]
    return (json.dumps({"landmarks": marks}, indent=2) + "\n").encode("utf-8")


def _trip_manifest(pace_ids) -> dict:
    trips = [{"trip_id": t, "source_file": GPX_NAME[t], "trip_role": "pace"} for t in pace_ids]
    trips += [{"trip_id": t, "source_file": GPX_NAME[t], "trip_role": "holdout"} for t in HOLDOUT_IDS]
    trips += [{"trip_id": EXCLUDED_ID, "source_file": GPX_NAME[EXCLUDED_ID], "trip_role": "excluded"}]
    return {"trips": trips}


def _make_repo(root: Path) -> None:
    """A synthetic repository: only the FM-6 scope (all names inside FG-8) and a plan file."""
    files = {
        "src/moto_copilot/ingest/__init__.py": b"x = 1\n",
        "src/moto_copilot/pace/__init__.py": b"z = 4\n",
        "src/moto_copilot/contracts/__init__.py": b"a = 5\n",
        "src/moto_copilot/contracts/schemas.py": b"b = 6\n",
        "src/moto_copilot/contracts/validate.py": b"c = 7\n",
        "src/moto_copilot/contracts/freeze_manifest.py": b"d = 8\n",
        "experiments/e1_lite/run_e1.py": b"e = 9\n",
        fm.PLAN_PATH: PLAN_TEXT.encode("utf-8"),
    }
    for relative, data in files.items():
        path = root.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def _freeze(base: Path, out: str, manifest_id: str, landmarks: Path | None) -> Path:
    """E1-3 writes the two tables into base/out and the manifest into base/manifests."""
    (base / out).mkdir()
    (base / "manifests").mkdir(exist_ok=True)
    manifest_path = base / "manifests" / f"{manifest_id}.json"
    freeze_mod.freeze(derived_path=base / "rebuild" / "derived_segments_private.json",
                      trip_manifest_path=base / "trips.json", out_dir=base / out, research_number=1,
                      plan_path=base.joinpath("repo", *fm.PLAN_PATH.split("/")), plan_id=PLAN_ID,
                      manifest_id=manifest_id, manifest_path=manifest_path, landmarks_path=landmarks,
                      landmarks_basis=None if landmarks is None else "public12", data_origin="synthetic",
                      repo_root=base / "repo", now=NOW)
    return manifest_path


def _build_inputs(root: Path, pace_ids, *, after_sources=None) -> None:
    """Synthetic GPX, the trip manifest, the `ingest` rebuild through its CLI (only pace entries are
    opened), the synthetic repository, the landmark file and the E1-3 freeze. `after_sources` runs once
    the GPX files are written, before the rebuild."""
    _write_sources(root, pace_ids)
    if after_sources is not None:
        after_sources()
    assert ingest_cli.main(["--gpx-dir", str(root / "gpx"), "--out", str(root / "rebuild"),
                            "--manifest", str(root / "trips.json")]) == 0
    _make_repo(root / "repo")
    (root / "landmarks").mkdir()
    (root / "landmarks" / "landmarks.json").write_bytes(_landmarks_bytes())
    _freeze(root, "frozen", MANIFEST_ID, root / "landmarks" / "landmarks.json")


def _write_sources(root: Path, pace_ids) -> None:
    gpx = root / "gpx"
    gpx.mkdir(parents=True)
    for n, trip_id in enumerate(pace_ids, start=1):
        (gpx / GPX_NAME[trip_id]).write_text(_gpx_text(_raw_track(n)), encoding="utf-8")
    for trip_id in HOLDOUT_IDS:
        (gpx / GPX_NAME[trip_id]).write_text(_gpx_text(_holdout_track(trip_id)), encoding="utf-8")
    (gpx / GPX_NAME[EXCLUDED_ID]).write_text(_gpx_text(_raw_track(9)), encoding="utf-8")
    (root / "trips.json").write_text(json.dumps(_trip_manifest(pace_ids)) + "\n", encoding="utf-8")


# --- the routing engine double ----------------------------------------------------------------------
def _encode6(points) -> str:
    """An independent Valhalla polyline6 encoder (the product only decodes)."""
    out, plat, plon = [], 0, 0
    for lat, lon in points:
        ilat, ilon = round(lat * 1e6), round(lon * 1e6)
        for delta in (ilat - plat, ilon - plon):
            value = ~(delta << 1) if delta < 0 else delta << 1
            while value >= 0x20:
                out.append(chr((0x20 | (value & 0x1F)) + 63))
                value >>= 5
            out.append(chr(value + 63))
        plat, plon = ilat, ilon
    return "".join(out)


def _length_km(points) -> float:
    return sum(haversine_m(*a, *b) for a, b in zip(points, points[1:])) / 1000


def _route_reply(points, time_s: float) -> dict:
    shape = _encode6(points)
    km = _length_km(decode_polyline6(shape))
    maneuvers = [
        {"type": 1, "begin_street_names": ["Synthetic Road 1"], "street_names": ["Synthetic Road 1"], "length": km / 2,
         "time": time_s / 2, "begin_shape_index": 0, "end_shape_index": len(points) // 2},
        {"type": 10, "street_names": ["Synthetic Road 2"], "length": km / 2, "time": time_s / 2,
         "begin_shape_index": len(points) // 2, "end_shape_index": len(points) - 1},
        {"type": 4, "length": 0.0, "time": 0.0, "begin_shape_index": len(points) - 1, "end_shape_index": len(points) - 1},
    ]
    summary = {"length": km, "time": time_s, "has_highway": False, "has_toll": False, "has_ferry": False}
    return {"trip": {"legs": [{"maneuvers": maneuvers, "summary": dict(summary), "shape": shape}],
                     "summary": summary, "status": 0, "units": "kilometers"}}


def _trace_reply(shape: str) -> dict:
    km = _length_km(decode_polyline6(shape))
    return {"edges": [{"names": ["Synthetic Road 1"], "length": km / 2, "road_class": "primary"},
                      {"names": ["Synthetic Road 2"], "length": km / 2, "road_class": "secondary"}],
            "units": "kilometers"}


STATUS = {"version": "0.0.0-synthetic", "tileset_last_modified": 1762300800}


def _route_points(pair: tuple[str, str], positions: dict) -> list[tuple[float, float]]:
    """A route for the pair built from the synthetic geometry: along the generated track between the
    track points nearest the two landmarks, or that line with a 2 km detour to the north halfway."""
    kind, trip_no, _time = ROUTE_PLAN[pair]
    raw = [(lat, lon) for lat, lon, _ in _raw_track(trip_no)]
    near = [min(range(len(raw)), key=lambda k: haversine_m(*raw[k], *positions[name])) for name in pair]
    i, j = sorted(near)
    line = raw[i:j + 1:10] + [raw[j]]
    if near[0] > near[1]:
        line = line[::-1]
    line = [positions[pair[0]]] + line + [positions[pair[1]]]   # starts and ends at the two landmarks
    if kind == "detour":
        mid = len(line) // 2
        line = line[:mid] + [(line[mid][0] + 2000.0 / M_PER_DEG, line[mid][1])] + line[mid + 1:]
    return line


class FakeEngine:
    """Transport double: answers route, trace_attributes and status requests from the synthetic plan,
    and records every call. `fail` maps a pair to an HTTP status or an exception for its route request."""

    def __init__(self, landmarks: dict[str, tuple[float, float]], fail=None):
        self.landmarks = landmarks
        self.by_position = {pos: name for name, pos in landmarks.items()}
        self.fail = fail or {}
        self.calls: list[tuple[str, str, dict]] = []

    def __call__(self, url, body, headers):
        assert url.startswith(VALHALLA_ENDPOINT + "/")
        action = url[len(VALHALLA_ENDPOINT) + 1:]
        payload = json.loads(body.decode("utf-8"))
        self.calls.append((action, url, payload))
        if action == "status":
            return HttpResponse(200, json.dumps(STATUS).encode("utf-8"))
        if action == "trace_attributes":
            return HttpResponse(200, json.dumps(_trace_reply(payload["encoded_polyline"])).encode("utf-8"))
        assert action == "route"
        pair = tuple(self.by_position[(loc["lat"], loc["lon"])] for loc in payload["locations"])
        failure = self.fail.get(pair)
        if isinstance(failure, BaseException):
            raise failure
        if isinstance(failure, int):
            return HttpResponse(failure, b"{}")
        reply = _route_reply(_route_points(pair, self.landmarks), ROUTE_PLAN[pair][2])
        return HttpResponse(200, json.dumps(reply).encode("utf-8"))

    def actions(self) -> list[str]:
        return [c[0] for c in self.calls]


# --- the bases (built once) and the per-test workspaces -----------------------------------------------
@pytest.fixture(scope="module")
def base(tmp_path_factory) -> Path:
    """Built once: synthetic GPX, trip manifest, `ingest` rebuild, repository, landmark file, E1-3 freeze."""
    root = tmp_path_factory.mktemp("run_base")
    _build_inputs(root, PACE_IDS)
    return root


class Workspace:
    """A copy of a base under tmp_path, with the paths of the chain."""

    def __init__(self, root: Path):
        self.root = root
        self.gpx = root / "gpx"
        self.trips = root / "trips.json"
        self.repo = root / "repo"
        self.frozen = root / "frozen"
        self.manifest = root / "manifests" / f"{MANIFEST_ID}.json"
        self.landmarks = root / "landmarks" / "landmarks.json"
        self.private = root / "private"
        self.archive_dir = root / "archive"
        self.snapshots = root / "snapshots"
        self.public_out = root / "public_out"
        self.private_out = root / "private_out"
        for folder in (self.private, self.archive_dir, self.snapshots, self.public_out, self.private_out):
            folder.mkdir(exist_ok=True)
        self.geometry = self.private / "pace-geometry.json"
        self.pairs = self.private / "engine-pairs.json"
        self.engine_times = self.private / "engine-times.json"
        self.archive = self.archive_dir / he.ARCHIVE_FILE
        self.sha: dict[str, str] = {}

    # the four subcommands and E1-6 (API), with the synthetic repository and fixed times
    def pace_geometry(self, **kw):
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, gpx_dir=self.gpx,
                    trip_manifest_path=self.trips, landmarks_path=self.landmarks, out_path=self.geometry,
                    repo_root=self.repo, now=GEO_NOW)
        args.update(kw)
        return REAL["pace_geometry"](**args)

    def holdout(self, **kw):
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, gpx_dir=self.gpx,
                    trip_manifest_path=self.trips, landmarks_path=self.landmarks, archive_dir=self.archive_dir,
                    repo_root=self.repo, now=EVAL_NOW)
        args.update(kw)
        return he.evaluate(**args)

    def engine_pairs(self, **kw):
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, geometry_path=self.geometry,
                    geometry_sha256=self.sha.get("geometry"), archive_path=self.archive,
                    archive_sha256=self.sha.get("archive"), out_path=self.pairs, repo_root=self.repo)
        args.update(kw)
        return REAL["engine_pairs"](**args)

    def fetch(self, transport, **kw):
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, landmarks_path=self.landmarks,
                    pairs_path=self.pairs, pairs_sha256=self.sha.get("pairs"), snapshot_dir=self.snapshots,
                    out_path=self.engine_times, transport=transport, repo_root=self.repo)
        args.update(kw)
        return REAL["fetch_engine_times"](**args)

    def report(self, **kw):
        args = dict(manifest_path=self.manifest, frozen_dir=self.frozen, geometry_path=self.geometry,
                    geometry_sha256=self.sha.get("geometry"), archive_path=self.archive,
                    archive_sha256=self.sha.get("archive"), engine_times_path=self.engine_times,
                    engine_times_sha256=self.sha.get("engine_times"), snapshot_dir=self.snapshots,
                    public_dir=self.public_out, private_dir=self.private_out, repo_root=self.repo)
        args.update(kw)
        return REAL["report"](**args)

    def engine(self, **kw) -> FakeEngine:
        return FakeEngine(_landmark_positions(), **kw)

    def chain(self, *, through: str = "fetch", pace_only: bool = False):
        """Run the chain up to `through` (geometry, holdout, pairs, fetch); returns the fake engine."""
        self.sha["geometry"] = self.pace_geometry().geometry_sha256
        if through == "geometry":
            return None
        if pace_only:
            self.sha["archive"] = None
        else:
            self.sha["archive"] = self.holdout().archive_sha256
        if through == "holdout":
            return None
        self.sha["pairs"] = self.engine_pairs(archive_path=None if pace_only else self.archive,
                                              archive_sha256=self.sha["archive"]).pairs_sha256
        if through == "pairs":
            return None
        engine = self.engine()
        self.sha["engine_times"] = self.fetch(engine).engine_times_sha256
        return engine

    def files(self, *folders: Path) -> dict[str, bytes]:
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for folder in folders for p in sorted(folder.rglob("*")) if p.is_file()}


def _ws(source: Path, target: Path) -> Workspace:
    shutil.copytree(source, target)
    return Workspace(target)


@pytest.fixture(scope="module")
def chained(base, tmp_path_factory) -> Path:
    """Built once from the base: pace-geometry, E1-6, engine-pairs and fetch-engine-times (fake engine)."""
    root = tmp_path_factory.mktemp("run_chained") / "ws"
    workspace = _ws(base, root)
    workspace.chain()
    (root / "sha.json").write_text(json.dumps(workspace.sha) + "\n", encoding="utf-8")
    return root


@pytest.fixture
def ws(base, tmp_path) -> Workspace:
    return _ws(base, tmp_path / "ws")


@pytest.fixture
def cws(chained, tmp_path) -> Workspace:
    """A copy of the chained base: every input of `report` exists."""
    workspace = _ws(chained, tmp_path / "ws")
    workspace.sha = json.loads((workspace.root / "sha.json").read_text(encoding="utf-8"))
    return workspace


def _results(ws: Workspace) -> dict:
    return fm.parse_strict_json((ws.public_out / run.RESULTS_JSON).read_bytes())


def _no_output(ws: Workspace) -> None:
    assert list(ws.public_out.iterdir()) == [] and list(ws.private_out.iterdir()) == []


def _no_private_text(text: str, ws: Workspace) -> None:
    """No trip id, file name, path, coordinate, date or time in a message."""
    assert re.search(r"T[0-9]{3}", text) is None
    assert ".gpx" not in text.lower() and ".json" not in text
    assert str(ws.root) not in text and str(ws.root.parent) not in text
    assert re.search(r"[0-9]+\.[0-9]+", text) is None
    assert re.search(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None and re.search(r"[0-9]{1,2}:[0-9]{2}", text) is None
    assert "Synthetic Landmark" not in text


def _refused(call, reason: str | None = None) -> "run.RunRefused":
    with pytest.raises(run.RunRefused) as info:
        call()
    if reason is not None:
        assert info.value.reason == reason, str(info.value)
    return info.value


def _rewrite(path: Path, data: bytes) -> str:
    path.write_bytes(data)
    return fm.rule_b_sha256(data)


def _json_rewrite(path: Path, change) -> str:
    """Change a private JSON input, write it back as E1 writes it, and return its new SHA-256 (rule B)."""
    doc = json.loads(path.read_bytes())
    change(doc)
    data = (json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    return _rewrite(path, data)


# === AC(1): the end-to-end synthetic integration ============================================================
def test_ac1_the_synthetic_chain_from_gpx_to_the_report(tmp_path, opened, monkeypatch):
    """SE1-AC2: synthetic GPX (9 pace, 3 holdout, 1 excluded) -> the `ingest` rebuild (its CLI, only pace
    entries opened) -> E1-3 -> E1-2 -> pace-geometry -> E1-6 -> engine-pairs -> fetch-engine-times (fake
    engine) -> report. Every step is the real program; no intermediate file is hand-written."""
    root = tmp_path / "e2e"
    _build_inputs(root, PACE_IDS, after_sources=opened.clear)   # observe the rebuild, not the GPX writing
    gpx_dir = os.path.normcase(str((root / "gpx").resolve()))
    rebuild_opened = {Path(p).name for p in opened if os.path.dirname(p) == gpx_dir}
    assert rebuild_opened == {GPX_NAME[t] for t in PACE_IDS}               # ingest opened only the pace trips
    ws = Workspace(root)
    loaded = fm.read_manifest(ws.manifest)                                  # E1-2 on the E1-3 output
    verified = fm.verify_freeze(loaded.manifest, ws.frozen, ws.repo)
    assert verified.pace_header["margin_basis"] == "loo_rule" and verified.pace_header["trip_ids"] == PACE_IDS
    rebuilt: list[str] = []                                                  # R-23-20 (a): the comparison runs
    real_build_rows = run.build_rows
    monkeypatch.setattr(run, "build_rows", lambda points, **kw: rebuilt.append(kw["trip_id"]) or
                        real_build_rows(points, **kw))
    engine = ws.chain()
    assert sorted(rebuilt) == PACE_IDS
    assert sorted(p.name for p in ws.archive_dir.iterdir()) == [he.ARCHIVE_FILE, he.OPENED_FILE]  # E1-6, CL-E1-19
    result = ws.report()
    results = _results(ws)
    assert result.results == results
    assert results["data_origin"] == "synthetic" and results["title"] == "SYNTHETIC \N{EM DASH} not an E1 Lite result"
    md = (ws.public_out / run.RESULTS_MD).read_text(encoding="utf-8")
    assert md.splitlines()[0] == "# SYNTHETIC \N{EM DASH} not an E1 Lite result"
    # two comparisons, five groups, the familiarity layers, AP-7, H1, the routing-engine column, not compared
    for dataset in ("pace_loo", "holdout"):
        summary = results[dataset]["summary"]
        assert set(summary["layers"]) == {"all", "familiar", "unfamiliar"}
        for layer in summary["layers"].values():
            assert set(layer["comparisons"]) == {"moving", "ride"}
            for groups in layer["comparisons"].values():
                assert set(groups) == {"all", "C1", "C2+C3", "C2", "C3"}
            assert set(layer["not_compared"]) == {"n_trips", "reasons"}
        assert results[dataset]["ap7"]["margin_basis"] == "loo_rule"
    assert summary["layers"]["all"]["n_trips"] == 3
    assert results["pace_loo"]["summary"]["layers"]["all"]["n_trips"] == 9
    assert {"familiar", "unfamiliar"} == {k for k, v in results["pace_loo"]["summary"]["layers"].items()
                                          if k != "all" and v["n_trips"] > 0}
    assert results["pace_loo"]["h1"]["verdict"] in ("supported", "not_supported", "insufficient_trips")
    column = results["route_engine"]
    assert column["status"] == "RUN" and set(column["cells"]) == {"pace_loo", "holdout"}
    for cells in column["cells"].values():
        assert set(cells) == {"moving", "ride"}
    pace_cell = column["cells"]["pace_loo"]["moving"]
    assert pace_cell["not_compared"]["reasons"] == {"route_differs_from_trip": 1}   # the detour (RE-5)
    assert pace_cell["n_segments"] >= 2 and column["cells"]["holdout"]["moving"]["n_segments"] == 1
    assert results["snapshot_ids"] and all(re.fullmatch(r"SN-[0-9a-f]{10}", s) for s in results["snapshot_ids"])
    assert set(engine.actions()) == {"route", "trace_attributes", "status"}
    for note in (run.NOTE_TRIP, run.NOTE_CONSERVATIVE, run.NOTE_ENGINE, run.NOTE_SYNTHETIC):
        assert note in results["notes"] and note in md


def test_ac1_the_command_line_runs_the_four_subcommands(cws, monkeypatch, capsys):
    """The same chain through `main` (AC(7) on every subcommand): the real transport is replaced by the
    double; standard output has counts and SHA-256 values only."""
    for path in (cws.geometry, cws.pairs, cws.engine_times):
        path.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()
    for name in ("pace_geometry", "engine_pairs", "fetch_engine_times", "report"):
        real = REAL[name]
        extra = {"repo_root": cws.repo} if name != "pace_geometry" else {"repo_root": cws.repo, "now": GEO_NOW}
        monkeypatch.setattr(run, name, lambda real=real, extra=extra, **kw: real(**{**kw, **extra}))
    engine = cws.engine()
    monkeypatch.setattr(http_transport, "https_transport", engine)
    common = ["--manifest", str(cws.manifest), "--frozen-dir", str(cws.frozen)]
    line = re.compile(r"[a-z][a-z0-9 ]*: ([0-9]+|[0-9a-f]{64})")

    def call(argv) -> dict[str, str]:
        capsys.readouterr()
        assert run.main(argv) == 0
        out, err = capsys.readouterr()
        assert err == ""
        lines = out.splitlines()
        assert lines and all(line.fullmatch(l_) for l_ in lines), out
        return dict(l_.split(": ", 1) for l_ in lines)

    g = call(["pace-geometry", *common, "--gpx-dir", str(cws.gpx), "--trip-manifest", str(cws.trips),
              "--landmarks", str(cws.landmarks), "--out", str(cws.geometry)])
    assert g == {"pace trips": "9", "segments": g["segments"], "geometry sha256": fm.rule_b_file_sha256(cws.geometry)}
    p = call(["engine-pairs", *common, "--geometry", str(cws.geometry), "--geometry-sha256", g["geometry sha256"],
              "--archive", str(cws.archive), "--archive-sha256", cws.sha["archive"], "--out", str(cws.pairs)])
    assert p == {"pairs": "3", "pairs sha256": fm.rule_b_file_sha256(cws.pairs)}
    f = call(["fetch-engine-times", *common, "--landmarks", str(cws.landmarks), "--pairs", str(cws.pairs),
              "--pairs-sha256", p["pairs sha256"], "--snapshot-dir", str(cws.snapshots), "--out", str(cws.engine_times)])
    assert f["pairs"] == "3" and f["snapshots"] == "3" and f["route errors"] == "0"
    r = call(["report", *common, "--geometry", str(cws.geometry), "--geometry-sha256", g["geometry sha256"],
              "--archive", str(cws.archive), "--archive-sha256", cws.sha["archive"],
              "--engine-times", str(cws.engine_times), "--engine-times-sha256", f["engine times sha256"],
              "--snapshot-dir", str(cws.snapshots), "--public-dir", str(cws.public_out),
              "--private-dir", str(cws.private_out)])
    assert set(r) == {"pace trips", "holdout trips", "results json sha256", "results markdown sha256",
                      "trip details sha256"}
    assert r["results json sha256"] == fm.rule_b_file_sha256(cws.public_out / run.RESULTS_JSON)
    assert all(c[1].startswith(VALHALLA_ENDPOINT + "/") for c in engine.calls)


# === AC(2), R-23-3: tampering stops the report before any output =========================================
def _flip_inside(path: Path) -> None:
    """Change one byte that is not a newline (a JSON space or a letter), keeping the file's length."""
    data = bytearray(path.read_bytes())
    for i, b in enumerate(data):
        if b in b"ab":
            data[i] = ord("b") if b == ord("a") else ord("a")
            break
    else:
        raise AssertionError("no byte to change")
    path.write_bytes(bytes(data))


def _tamper_manifest(ws):
    data = ws.manifest.read_bytes()
    ws.manifest.write_bytes(data.replace(b'"format"', b' "format"', 1))   # still valid JSON, another rule-T hash


TAMPER = {
    "manifest": (_tamper_manifest, "manifest_hash_mismatch"),
    "research_pace_table": (lambda ws: _flip_inside(ws.frozen / "research-01.json"), "freeze_verification"),
    "derived_segment_table": (lambda ws: _flip_inside(ws.frozen / "derived-public-01.json"), "freeze_verification"),
    "plan": (lambda ws: ws.repo.joinpath(*fm.PLAN_PATH.split("/")).write_bytes(PLAN_TEXT.replace("tests", "test").encode()),
             "freeze_verification"),
    "code_file": (lambda ws: (ws.repo / "src/moto_copilot/pace/__init__.py").write_bytes(b"z = 5\n"), "freeze_verification"),
    "code_file_added": (lambda ws: (ws.repo / "experiments/e1_lite/extra.py").write_bytes(b"y = 1\n"), "freeze_verification"),
    "geometry_file": (lambda ws: _flip_inside(ws.geometry), "hash_mismatch"),
    "archive": (lambda ws: _flip_inside(ws.archive), "hash_mismatch"),
    "engine_time_file": (lambda ws: _flip_inside(ws.engine_times), "hash_mismatch"),
    "route_snapshot": (lambda ws: _flip_inside(sorted(ws.snapshots.iterdir())[0]), "snapshot"),
}


@pytest.mark.parametrize("case", sorted(TAMPER))
def test_ac2_any_changed_byte_stops_the_report_before_any_output(cws, opened, case):
    change, reason = TAMPER[case]
    change(cws)
    opened.clear()
    error = _refused(cws.report, reason)
    _no_output(cws)
    _no_private_text(str(error), cws)
    gpx_dir = os.path.normcase(str(cws.gpx.resolve()))
    assert not [p for p in opened if os.path.dirname(p) == gpx_dir]      # report opens no GPX file


def test_ac2_a_user_pace_table_is_refused_s34_s45(cws):
    """S34, S45: a user- table in the place of the research table is refused, whether the manifest names
    it (format check) or the research file is replaced by one with its hash recorded (not_research)."""
    # (1) the manifest names a user- table: not a format-1 manifest
    manifest = json.loads(cws.manifest.read_bytes())
    manifest["research_pace"]["pace_version"] = "user-01"
    cws.manifest.write_text(json.dumps(manifest) + "\n", encoding="utf-8")
    error = _refused(cws.report, "freeze_verification")
    assert "invalid_manifest" in str(error)
    _no_output(cws)


def test_ac2_a_research_file_holding_a_user_table_is_not_research(cws, tmp_path):
    """The research file holds a user- table (built by `pace.create_pace_table`) and the manifest records
    its hash: FM-8 item 3 refuses it as not a research- table (SB2-T10)."""
    rows = fm.parse_strict_json((cws.frozen / "derived-public-01.json").read_bytes())["derived_segments"]
    user_dir = tmp_path / "user"
    user_dir.mkdir()
    path, _header, _categories = create_pace_table(user_dir, rows, PACE_IDS, kind="user", min_segments=30, built_at=NOW)
    data = Path(path).read_bytes()
    (cws.frozen / "research-01.json").write_bytes(data)
    manifest = json.loads(cws.manifest.read_bytes())
    manifest["research_pace"]["sha256"] = fm.rule_b_sha256(data)
    cws.manifest.unlink()
    fm.write_manifest_once(cws.manifest, manifest)
    error = _refused(cws.report, "freeze_verification")
    assert "not_research" in str(error)
    _no_output(cws)


def test_r23_3_crlf_copies_of_the_plan_a_code_file_and_the_manifest_give_the_same_results(cws, tmp_path):
    """R-23-3, CL-E1-1: the plan, a file of the FM-6 scope and the manifest saved with CRLF (rule T) give
    the same public results, byte for byte."""
    cws.report()
    before = {name: (cws.public_out / name).read_bytes() for name in (run.RESULTS_JSON, run.RESULTS_MD)}
    for path in (cws.repo.joinpath(*fm.PLAN_PATH.split("/")), cws.repo / "src/moto_copilot/pace/__init__.py", cws.manifest):
        data = path.read_bytes()
        assert b"\r" not in data
        path.write_bytes(data.replace(b"\n", b"\r\n"))
    public2, private2 = tmp_path / "pub2", tmp_path / "priv2"
    public2.mkdir()
    private2.mkdir()
    cws.report(public_dir=public2, private_dir=private2)
    assert {name: (public2 / name).read_bytes() for name in before} == before


@pytest.mark.parametrize("which", ["geometry", "archive"])
def test_r23_3_a_geometry_file_or_archive_saved_with_crlf_stops(cws, which):
    """Rule B for the geometry file and the archive: only LF -> CRLF still stops the report."""
    path = cws.geometry if which == "geometry" else cws.archive
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    _refused(cws.report, "hash_mismatch")
    _no_output(cws)


# === AC(3): one command reproduces the public results ==========================================================
def test_ac3_two_reports_of_the_same_inputs_have_the_same_bytes(cws, tmp_path):
    first = cws.report()
    public2, private2 = tmp_path / "pub2", tmp_path / "priv2"
    public2.mkdir()
    private2.mkdir()
    second = cws.report(public_dir=public2, private_dir=private2)
    for name in (run.RESULTS_JSON, run.RESULTS_MD):
        assert (cws.public_out / name).read_bytes() == (public2 / name).read_bytes()
    assert (cws.private_out / run.DETAILS_FILE).read_bytes() == (private2 / run.DETAILS_FILE).read_bytes()
    assert (first.results_json_sha256, first.results_md_sha256) == (second.results_json_sha256, second.results_md_sha256)


def test_ac3_each_output_is_written_once(cws):
    cws.report()
    before = cws.files(cws.public_out, cws.private_out)
    _refused(cws.report, "output_exists")
    assert cws.files(cws.public_out, cws.private_out) == before


# === AC(4), R-23-2: the public results hold aggregates only ===========================================================
def _coordinates(ws: Workspace) -> set[str]:
    """Every synthetic coordinate value the inputs hold, as the strings JSON and the Markdown could show."""
    values = set()
    for lat, lon in _landmark_positions().values():
        values |= {repr(lat), repr(lon), f"{lat:.2f}", f"{lon:.6f}"}
    geometry_doc = json.loads(ws.geometry.read_bytes())
    for trip in geometry_doc["trips"]:
        for segment in trip["segments"]:
            for p in segment["points"][::25]:
                values |= {repr(p["lat"]), repr(p["lon"])}
    return {v for v in values if len(v) > 6}


def test_ac4_the_public_results_have_no_trip_id_coordinate_time_file_name_path_or_pass_order(cws):
    cws.report()
    manifest = json.loads(cws.manifest.read_bytes())
    for name in (run.RESULTS_JSON, run.RESULTS_MD):
        data = (cws.public_out / name).read_bytes()
        assert b"\r" not in data                                           # R-23-2: UTF-8, LF only
        text = data.decode("utf-8")
        assert re.search(r"T[0-9]{3}", text) is None                       # no trip id
        assert '"lat"' not in text and '"lon"' not in text and "points" not in text
        assert not [v for v in _coordinates(cws) if v in text]             # no coordinate of any input
        stamps = set(re.findall(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]+\+08:00", text))
        assert stamps == {manifest["created_at"]}                           # only the manifest's created_at
        assert re.search(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", text.replace(manifest["created_at"], "")) is None
        assert str(cws.root) not in text and str(cws.root.parent) not in text and "\\" not in text
        for file_name in [*GPX_NAME.values(), "landmarks.json", "trips.json", "research-01.json",
                          "derived-public-01.json", he.ARCHIVE_FILE, he.OPENED_FILE, cws.geometry.name,
                          cws.pairs.name, cws.engine_times.name, f"{MANIFEST_ID}.json", ".gpx"]:
            assert file_name not in text
        assert "Synthetic Landmark" not in text                            # no landmark, so no pass order
        assert MANIFEST_ID in text and fm.rule_t_file_sha256(cws.manifest) in text and cws.sha["archive"] in text
    results = _results(cws)
    assert results["manifest"] == {"manifest_id": MANIFEST_ID, "sha256": fm.rule_t_file_sha256(cws.manifest),
                                   "created_at": manifest["created_at"]}
    assert results["archive_sha256"] == cws.sha["archive"] == fm.rule_b_file_sha256(cws.archive)
    engine_doc = json.loads(cws.engine_times.read_bytes())
    assert results["snapshot_ids"] == sorted(e["snapshot_id"] for e in engine_doc["pairs"])   # all three were used
    for note in (run.NOTE_TRIP, run.NOTE_TIMED, run.NOTE_SAME_TRIPS, run.NOTE_SMALL, run.NOTE_CONSERVATIVE,
                 run.AP7_PLAN_NOTE, run.NOTE_FAMILIARITY, run.NOTE_ENGINE, run.NOTE_ENGINE_DEFINITIONS, run.NOTE_H1,
                 run.NOTE_NOT_RUN, run.NOTE_SYNTHETIC):
        assert note in results["notes"]


def test_ac4_the_per_trip_details_go_to_the_private_folder_only(cws):
    cws.report()
    assert sorted(p.name for p in cws.public_out.iterdir()) == [run.RESULTS_JSON, run.RESULTS_MD]
    assert sorted(p.name for p in cws.private_out.iterdir()) == [run.DETAILS_FILE]
    details = fm.parse_strict_json((cws.private_out / run.DETAILS_FILE).read_bytes())
    assert {t["trip_id"] for t in details["trips"]} == set(PACE_IDS) | set(HOLDOUT_IDS)
    assert details["title"] == run.SYNTHETIC_TITLE and details["data_origin"] == "synthetic"


@pytest.mark.parametrize("where", ["same", "public_inside_private", "private_inside_public", "archive", "frozen",
                                   "freeze_directory"])
def test_ac4_outputs_go_to_two_different_folders_outside_the_frozen_and_archive_folders(cws, where):
    nested = cws.private_out / "pub"
    nested.mkdir()
    places = {"same": dict(private_dir=cws.public_out), "public_inside_private": dict(public_dir=nested),
              "private_inside_public": dict(public_dir=cws.private_out, private_dir=nested),
              "archive": dict(public_dir=cws.archive_dir), "frozen": dict(private_dir=cws.frozen)}
    if where == "freeze_directory":
        folder = cws.repo / "experiments" / "freeze"
        folder.mkdir(parents=True)
        places[where] = dict(public_dir=folder)
    before = cws.files(cws.archive_dir, cws.frozen)
    _refused(lambda: cws.report(**places[where]), "output_location")
    assert cws.files(cws.archive_dir, cws.frozen) == before
    assert not (cws.public_out / run.RESULTS_JSON).exists()


# === AC(5), IS-1: pace-geometry opens only the pace trips of the research table ============================================
def test_ac5_pace_geometry_opens_only_the_pace_entries(ws, opened, gpx_reads, monkeypatch):
    stat_calls: list[str] = []
    for name in ("stat", "lstat"):
        real = getattr(os, name)

        def spy(path, *a, real=real, **k):
            if isinstance(path, (str, bytes, os.PathLike)):
                stat_calls.append(os.path.basename(os.fsdecode(path)))
            return real(path, *a, **k)
        monkeypatch.setattr(os, name, spy)
    result = ws.pace_geometry()
    monkeypatch.undo()
    gpx_dir = os.path.normcase(str(ws.gpx.resolve()))
    names = {Path(p).name for p in opened if os.path.dirname(p) == gpx_dir}
    assert names == {GPX_NAME[t] for t in PACE_IDS} and sorted(gpx_reads) == sorted(GPX_NAME[t] for t in PACE_IDS)
    others = {GPX_NAME[t] for t in HOLDOUT_IDS + [EXCLUDED_ID]}
    assert not others & set(stat_calls)                                  # never stat-ed either
    assert result.pace_trips == 9
    doc = fm.parse_strict_json(ws.geometry.read_bytes())
    assert [t["trip_id"] for t in doc["trips"]] == PACE_IDS
    assert doc["manifest_sha256"] == fm.rule_t_file_sha256(ws.manifest)      # R-23-1
    assert doc["title"] == run.SYNTHETIC_TITLE and doc["data_origin"] == "synthetic"
    assert b"\r" not in ws.geometry.read_bytes()                              # R-23-2


def test_ac5_there_is_no_parameter_for_a_holdout_gpx_file():
    """IS-1: neither the command line nor the API of any subcommand takes a holdout GPX file."""
    parser = run._parser()
    subs = next(a for a in parser._actions if isinstance(a, run.argparse._SubParsersAction)).choices
    options = {name: {o for a in p._actions for o in a.option_strings} for name, p in subs.items()}
    assert options["pace-geometry"] == {"-h", "--help", "--manifest", "--frozen-dir", "--gpx-dir", "--trip-manifest",
                                        "--landmarks", "--no-landmarks", "--out"}
    for name in ("engine-pairs", "fetch-engine-times", "report"):
        assert "--gpx-dir" not in options[name] and not any("holdout" in o or "gpx" in o for o in options[name])
    assert set(inspect.signature(run.pace_geometry).parameters) == {
        "manifest_path", "frozen_dir", "gpx_dir", "trip_manifest_path", "landmarks_path", "out_path", "repo_root", "now"}


def test_ac5_a_trip_manifest_naming_a_pace_trip_not_in_the_table_or_breaking_ingest_checks_is_refused(ws, opened, gpx_reads):
    trips = json.loads(ws.trips.read_bytes())
    trips["trips"] = [t for t in trips["trips"] if t["trip_id"] != "T105"]   # a research-table trip is missing
    ws.trips.write_text(json.dumps(trips) + "\n", encoding="utf-8")
    opened.clear()
    error = _refused(ws.pace_geometry, "trip_manifest")
    assert error.stage == "before_gpx" and gpx_reads == [] and not ws.geometry.exists()
    _no_private_text(str(error), ws)


def test_ac5_a_trip_manifest_that_is_not_strict_json_is_refused(ws, gpx_reads):
    ws.trips.write_bytes(ws.trips.read_bytes().replace(b'"trips"', b'"trips": [], "trips"', 1))  # a duplicate key
    _refused(ws.pace_geometry, "input_unreadable")
    assert gpx_reads == [] and not ws.geometry.exists()


def test_ac5_a_pace_gpx_that_cannot_be_read_fails_after_opening_without_a_geometry_file(ws):
    (ws.gpx / GPX_NAME["T104"]).write_text("<gpx", encoding="utf-8")
    error = _refused(ws.pace_geometry, "evaluation_failed")
    assert error.stage == "pace_opened" and not ws.geometry.exists()


@pytest.mark.parametrize("where", ["exists", "frozen", "manifests", "freeze_directory", "no_folder"])
def test_pace_geometry_output_location(ws, gpx_reads, where):
    places = {"exists": ws.geometry, "frozen": ws.frozen / "g.json", "manifests": ws.manifest.parent / "g.json",
              "freeze_directory": ws.repo / "experiments" / "freeze" / "g.json", "no_folder": ws.root / "none" / "g.json"}
    if where == "exists":
        ws.geometry.write_bytes(b"{}\n")
    if where == "freeze_directory":
        (ws.repo / "experiments" / "freeze").mkdir()
    before = ws.files(ws.frozen, ws.manifest.parent)
    error = _refused(lambda: ws.pace_geometry(out_path=places[where]))
    assert error.reason in ("output_exists", "output_location") and error.stage == "before_gpx"
    assert gpx_reads == [] and ws.files(ws.frozen, ws.manifest.parent) == before


def test_pace_geometry_checks_the_freeze_before_any_gpx(ws, gpx_reads):
    _flip_inside(ws.frozen / "research-01.json")
    error = _refused(ws.pace_geometry, "freeze_verification")
    assert error.stage == "before_gpx" and gpx_reads == [] and not ws.geometry.exists()


def test_pace_geometry_refuses_another_ingest_version(ws, gpx_reads, monkeypatch):
    monkeypatch.setattr(run, "IngestParams", lambda: dataclasses.replace(IngestParams(), ingest_version="ingest-b1-9"))
    _refused(ws.pace_geometry, "ingest_version")
    assert gpx_reads == [] and not ws.geometry.exists()


# === AC(6), RE-4, H-1: fetch-engine-times ====================================================================
def test_ac6_each_route_request_holds_only_the_two_landmark_positions(cws):
    for path in (cws.engine_times,):
        path.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()
    engine = cws.engine()
    result = cws.fetch(engine)
    positions = _landmark_positions()
    pairs = [(e["from"], e["to"]) for e in json.loads(cws.pairs.read_bytes())["pairs"]]
    routes = [c for c in engine.calls if c[0] == "route"]
    assert [tuple(engine.by_position[(l_["lat"], l_["lon"])] for l_ in c[2]["locations"]) for c in routes] == pairs
    for _, _, body in routes:
        assert set(body) == {"locations", "costing", "costing_options", "units"}
        assert len(body["locations"]) == 2
        assert [set(l_) for l_ in body["locations"]] == [{"lat", "lon", "type"}] * 2
        assert {(l_["lat"], l_["lon"]) for l_ in body["locations"]} <= set(positions.values())
    shapes = set()
    for action, _, body in engine.calls:
        if action == "trace_attributes":
            shapes.add(body["encoded_polyline"])
            assert set(body) == {"encoded_polyline", "costing", "shape_match", "filters"}
        if action == "status":
            assert body == {}
    replied = {_encode6(_route_points(pair, positions)) for pair in pairs}
    assert shapes == replied                                               # only the engine's own shapes are sent
    assert result.pairs == 3 and result.snapshots == 3 and result.route_errors == 0
    doc = fm.parse_strict_json(cws.engine_times.read_bytes())
    for entry in doc["pairs"]:
        snapshot = fm.parse_strict_json((cws.snapshots / f"{entry['snapshot_id']}.json").read_bytes())
        outbound = [leg for leg in snapshot["legs"] if leg["direction"] == "outbound"]
        assert entry["engine_time_s"] == outbound[0]["engine_time_s"] == ROUTE_PLAN[(entry["from"], entry["to"])][2]
        assert entry["snapshot_sha256"] == fm.rule_b_file_sha256(cws.snapshots / f"{entry['snapshot_id']}.json")
    assert doc["manifest_sha256"] == fm.rule_t_file_sha256(cws.manifest) and doc["title"] == run.SYNTHETIC_TITLE


def _many_landmarks_ws(ws: Workspace, n_pairs: int) -> tuple[Path, Path, Path, str, dict]:
    """A freeze with nine invented landmarks and a pairs file of `n_pairs` distinct pairs (written here in
    the pairs-file format, bound to that freeze's manifest)."""
    marks = [{"name": f"Synthetic Point {k}", "lat": 0.001 * k, "lon": 0.002 * k, "source": "invented"} for k in range(1, 10)]
    folder = ws.root / "lm_many"
    folder.mkdir()
    (folder / "landmarks.json").write_bytes((json.dumps({"landmarks": marks}) + "\n").encode("utf-8"))
    manifest = _freeze(ws.root, "frozen_many", "FM-20261119-05", folder / "landmarks.json")
    names = [m["name"] for m in marks]
    pairs = sorted((a, b) for a in names for b in names if a != b)[:n_pairs]
    doc = {"format": run.PAIRS_FORMAT, "title": run.SYNTHETIC_TITLE, "manifest_id": "FM-20261119-05",
           "manifest_sha256": fm.rule_t_file_sha256(manifest), "data_origin": "synthetic", "geometry_sha256": "0" * 64,
           "archive_sha256": None, "pairs": [{"from": a, "to": b} for a, b in pairs]}
    pairs_path = ws.private / f"pairs-{n_pairs}.json"
    sha = _rewrite(pairs_path, (json.dumps(doc, sort_keys=True) + "\n").encode("utf-8"))
    return manifest, ws.root / "frozen_many", folder / "landmarks.json", sha, {"pairs_path": pairs_path}


class Recorder:
    """A transport that records the requests and answers every route request with HTTP 500 (a route error)."""

    def __init__(self):
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, url, body, headers):
        self.calls.append((url, json.loads(body.decode("utf-8"))))
        return HttpResponse(500, b"{}")


def test_ac6_more_than_30_pairs_stop_before_any_request(ws):
    manifest, frozen, landmarks, sha, extra = _many_landmarks_ws(ws, 31)
    transport = Recorder()
    error = _refused(lambda: ws.fetch(transport, manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks,
                                      pairs_sha256=sha, **extra), "too_many_pairs")
    assert error.stage == "before_requests" and transport.calls == []
    assert not ws.engine_times.exists() and list(ws.snapshots.iterdir()) == []


def test_ac6_thirty_pairs_are_sent_once_each_and_nothing_is_retried(ws):
    """RE-4: 30 pairs are allowed; each pair gets exactly one route request; an HTTP error is recorded as
    the route error code, not retried, and nothing is stored."""
    manifest, frozen, landmarks, sha, extra = _many_landmarks_ws(ws, 30)
    transport = Recorder()
    result = ws.fetch(transport, manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks,
                      pairs_sha256=sha, **extra)
    routes = [body for url, body in transport.calls if url.endswith("/route")]
    assert len(routes) == 30 == len({tuple((l_["lat"], l_["lon"]) for l_ in b["locations"]) for b in routes})
    assert [url for url, _ in transport.calls if not url.endswith("/route")] == []
    assert (result.pairs, result.snapshots, result.route_errors) == (30, 0, 30)
    doc = fm.parse_strict_json(ws.engine_times.read_bytes())
    assert {e["route_error"] for e in doc["pairs"]} == {"routing_unavailable"}
    assert list(ws.snapshots.iterdir()) == []


def test_ac6_an_unreachable_engine_is_not_retried(cws):
    cws.engine_times.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()
    engine = cws.engine(fail={(LM_A, LM_B): TransportError("unreachable"), (LM_A, LM_D): 503})
    result = cws.fetch(engine)
    routes = [c for c in engine.calls if c[0] == "route"]
    assert len(routes) == 3                                                 # one per pair, never a second one
    doc = fm.parse_strict_json(cws.engine_times.read_bytes())
    codes = {(e["from"], e["to"]): e.get("route_error") for e in doc["pairs"]}
    assert codes == {(LM_A, LM_B): "routing_unavailable", (LM_A, LM_D): "routing_unavailable", (LM_C, LM_B): None}
    assert (result.snapshots, result.route_errors) == (1, 2)


def test_ac6_there_is_no_endpoint_parameter_and_no_env_variable_is_read():
    parser = run._parser()
    subs = next(a for a in parser._actions if isinstance(a, run.argparse._SubParsersAction)).choices
    for p in subs.values():
        for action in p._actions:
            for option in action.option_strings:
                assert not any(word in option for word in ("url", "endpoint", "host", "proxy", "server"))
    for function in (run.fetch_engine_times, run._fetch_engine_times):
        assert not any(word in name for name in inspect.signature(function).parameters
                       for word in ("url", "endpoint", "host", "proxy"))
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)} | \
            {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    assert not names & {"environ", "getenv", "putenv", "environb"}
    assert "endpoint" not in {kw.arg for n in ast.walk(tree) if isinstance(n, ast.Call) for kw in n.keywords}


ENV = {"HTTPS_PROXY": "https://proxy.invalid:8443", "HTTP_PROXY": "http://proxy.invalid", "ALL_PROXY": "socks5://proxy.invalid",
       "NO_PROXY": "", "VALHALLA_ENDPOINT": "https://other.invalid", "VALHALLA_URL": "https://other.invalid",
       "ROUTING_ENDPOINT": "https://other.invalid", "MOTO_ROUTING_ENDPOINT": "https://other.invalid",
       "SSL_CERT_FILE": "none.pem"}


def test_ac6_h1_env_variables_do_not_change_the_endpoint(cws, monkeypatch, capsys):
    cws.engine_times.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()
    for key, value in ENV.items():
        monkeypatch.setenv(key, value)
    engine = cws.engine()
    monkeypatch.setattr(http_transport, "https_transport", engine)         # the real transport is the only one used
    real = REAL["fetch_engine_times"]
    monkeypatch.setattr(run, "fetch_engine_times", lambda **kw: real(**{**kw, "repo_root": cws.repo}))
    argv = ["fetch-engine-times", "--manifest", str(cws.manifest), "--frozen-dir", str(cws.frozen), "--landmarks",
            str(cws.landmarks), "--pairs", str(cws.pairs), "--pairs-sha256", cws.sha["pairs"], "--snapshot-dir",
            str(cws.snapshots), "--out", str(cws.engine_times)]
    assert run.main(argv) == 0
    assert engine.calls and {c[1].rsplit("/", 1)[0] for c in engine.calls} == {VALHALLA_ENDPOINT}
    assert {c[1] for c in engine.calls} <= {f"{VALHALLA_ENDPOINT}/{a}" for a in ("route", "trace_attributes", "status")}


def test_ac6_a_pair_whose_landmark_is_missing_or_a_changed_pairs_file_stops_before_any_request(cws):
    cws.engine_times.unlink()
    engine = cws.engine()
    sha = _json_rewrite(cws.pairs, lambda d: d["pairs"].append({"from": "Synthetic Landmark Z", "to": LM_A}) or
                        d["pairs"].sort(key=lambda p: (p["from"], p["to"])))
    _refused(lambda: cws.fetch(engine, pairs_sha256=sha), "pairs")
    assert engine.calls == [] and not cws.engine_times.exists()
    _flip_inside(cws.pairs)
    _refused(lambda: cws.fetch(engine, pairs_sha256=sha), "hash_mismatch")
    assert engine.calls == []


def test_ac6_a_store_error_stops_and_writes_no_engine_time_file(cws, monkeypatch):
    cws.engine_times.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()

    def broken(*a, **k):
        raise RuntimeError("a synthetic store error")
    engine = cws.engine()
    monkeypatch.setattr(run, "get_route", broken)
    error = _refused(lambda: cws.fetch(engine), "fetch_failed")
    assert error.stage == "requests_sent" and not cws.engine_times.exists()
    assert "snapshot" in run.stage_text(error)


# === AC(7): standard output; argument errors echo no value =====================================================
@pytest.mark.parametrize("argv_change", ["unknown_option", "unknown_command", "missing_value", "two_choices",
                                         "archive_without_sha"])
def test_ac7_argument_errors_do_not_echo_values(cws, capsys, argv_change):
    secret = str(cws.root / "T205-synthetic-2000-01-01T00:00.gpx")
    argv = {"unknown_option": ["report", "--secret-flag", secret],
            "unknown_command": [secret],
            "missing_value": ["pace-geometry", "--manifest"],
            "two_choices": ["pace-geometry", "--manifest", secret, "--frozen-dir", secret, "--gpx-dir", secret,
                            "--trip-manifest", secret, "--landmarks", secret, "--no-landmarks", "--out", secret],
            "archive_without_sha": ["engine-pairs", "--manifest", secret, "--frozen-dir", secret, "--geometry", secret,
                                    "--geometry-sha256", "0" * 64, "--archive", secret, "--out", secret]}[argv_change]
    capsys.readouterr()
    try:
        code = run.main(argv)
    except SystemExit as exit_:
        code = exit_.code
    assert code == 2
    out, err = capsys.readouterr()
    assert out == "" and err
    assert secret not in err and "T205" not in err and "secret" not in err and str(cws.root) not in err


def test_ac7_a_refusal_on_the_command_line_names_the_rule_only(cws, capsys, monkeypatch):
    real = REAL["report"]
    monkeypatch.setattr(run, "report", lambda **kw: real(**{**kw, "repo_root": cws.repo}))
    _flip_inside(cws.geometry)
    argv = ["report", "--manifest", str(cws.manifest), "--frozen-dir", str(cws.frozen), "--geometry", str(cws.geometry),
            "--geometry-sha256", cws.sha["geometry"], "--pace-only", "--no-engine-times",
            "--public-dir", str(cws.public_out), "--private-dir", str(cws.private_out)]
    capsys.readouterr()
    assert run.main(argv) == 2
    out, err = capsys.readouterr()
    assert out == "" and err.startswith("refused (nothing was written): ") and "hash_mismatch" in err
    _no_private_text(err, cws)
    _no_output(cws)


# === R-23-5: strict JSON for every input (1e999) ===============================================================
@pytest.mark.parametrize("which", ["geometry", "archive", "engine_times", "pairs"])
def test_r23_5_an_overflowing_number_in_a_json_input_is_refused_before_any_output(cws, which):
    path = {"geometry": cws.geometry, "archive": cws.archive, "engine_times": cws.engine_times, "pairs": cws.pairs}[which]
    data = path.read_bytes()
    changed = re.sub(rb'"along_m":[0-9.]+', b'"along_m":1e999', data, count=1) if which in ("geometry", "archive") \
        else data.replace(b'"data_origin":"synthetic"', b'"data_origin":"synthetic","x":1e999', 1)
    assert changed != data
    sha = _rewrite(path, changed)
    if which == "pairs":
        cws.engine_times.unlink()
        engine = cws.engine()
        _refused(lambda: cws.fetch(engine, pairs_sha256=sha), "input_unreadable")
        assert engine.calls == [] and not cws.engine_times.exists()
        return
    key = {"geometry": "geometry_sha256", "archive": "archive_sha256", "engine_times": "engine_times_sha256"}[which]
    _refused(lambda: cws.report(**{key: sha}), "input_unreadable")
    _no_output(cws)


# === R-23-7, R-23-12, R-23-13: domain errors and null familiarity stop =============================================
def test_r23_12_13_a_null_familiarity_stops_pace_geometry_before_the_geometry_file(ws, monkeypatch):
    real = geometry.overlap
    monkeypatch.setattr(geometry, "overlap", lambda track, refs: dict(real(track, refs), familiarity=None))
    error = _refused(ws.pace_geometry, "familiarity")
    assert error.stage == "pace_opened" and not ws.geometry.exists() and list(ws.private.iterdir()) == []


@pytest.mark.parametrize("which, value", [("geometry", None), ("geometry", "missing"), ("archive", None),
                                          ("archive", "unclassified")])
def test_r23_12_13_a_null_or_missing_familiarity_stops_the_report_before_any_output(cws, which, value):
    path = cws.geometry if which == "geometry" else cws.archive

    def change(doc):
        overlap = doc["trips"][1]["overlap"]
        if value == "missing":
            del overlap["familiarity"]
        else:
            overlap["familiarity"] = value
    sha = _json_rewrite(path, change)
    key = "geometry_sha256" if which == "geometry" else "archive_sha256"
    kw = {key: sha}
    if which == "geometry":   # the engine-time file is bound to the geometry hash; the familiarity check comes first
        kw.update(engine_times_path=None, engine_times_sha256=None, snapshot_dir=None)
    _refused(lambda: cws.report(**kw), "familiarity")
    _no_output(cws)


def test_r23_7_an_e1_4_domain_error_stops_the_report_and_is_not_relabelled(cws, monkeypatch):
    """CL-E1-8, R-23-7: an error of E1-4 leaves the report with no output; nothing becomes not compared."""
    def broken(*a, **k):
        raise ValueError("trip T101 seg 0: synthetic domain error")
    monkeypatch.setattr(metrics, "holdout_comparison", broken)
    error = _refused(cws.report, "unexpected_failure")
    assert "ValueError" in str(error) and "T101" not in str(error)
    _no_output(cws)


# === R-23-8 to R-23-11: AP-7 by margin_basis, both branches with E1-3 tables ==========================================
_FORBIDDEN_AP7 = re.compile(r"(guarantee[sd]? (that )?at most two|at most two trips (are|fall) outside[,.]|"
                            r"is guaranteed|always at most)", re.IGNORECASE)


def _check_ap7_wording(ap7: dict) -> None:
    for text in (ap7["note"], ap7["plan_note"], ap7.get("margin_coeff_note", "")):
        assert _FORBIDDEN_AP7.search(text) is None
        assert "P90" not in text or "not P90" in text
        for word in ("percentile", "coverage"):
            for m in re.finditer(word, text):
                assert re.search(r"(not a |no |not any )$", text[:m.start()]), text


def test_r23_8_to_11_loo_rule_branch(cws):
    cws.report()
    results = _results(cws)
    header = json.loads((cws.frozen / "research-01.json").read_bytes())["pace_header"]
    manifest = json.loads(cws.manifest.read_bytes())
    assert header["margin_basis"] == manifest["research_pace"]["margin_basis"] == "loo_rule"   # E1-3 table
    pace, holdout = results["pace_loo"]["ap7"], results["holdout"]["ap7"]
    for ap7 in (pace, holdout):
        assert ap7["margin_basis"] == "loo_rule" and ap7["margin_coeff"] == manifest["research_pace"]["margin_coeff"]
        assert ap7["plan_note"] == run.AP7_PLAN_NOTE and "CL-E1-9" in ap7["plan_note"] and "E1-AP-v1" in ap7["plan_note"]
        assert "margin_coeff_note" not in ap7
        _check_ap7_wording(ap7)
    assert pace["by_construction"] is True and pace["note"] == metrics.AP7_NOTE_PACE_LOO_RULE
    assert holdout["by_construction"] is False and holdout["note"] == metrics.AP7_NOTE_HOLDOUT
    assert pace["n_trips"] == 9 and "n_within" in pace
    md = (cws.public_out / run.RESULTS_MD).read_text(encoding="utf-8")
    assert metrics.AP7_NOTE_PACE_LOO_RULE in md and run.AP7_PLAN_NOTE in md and run.AP7_DEFAULT_COEFF_NOTE not in md


@pytest.fixture(scope="module")
def small(tmp_path_factory) -> Path:
    """Seven synthetic pace trips: fewer than eight counted folds, so E1-3 writes margin_basis default."""
    root = tmp_path_factory.mktemp("run_small")
    _build_inputs(root, PACE_IDS[:7])
    return root


def test_r23_8_to_11_default_branch_pace_only(small, tmp_path):
    ws = _ws(small, tmp_path / "ws")
    ws.sha["geometry"] = ws.pace_geometry().geometry_sha256
    ws.report(archive_path=None, archive_sha256=None, engine_times_path=None, engine_times_sha256=None, snapshot_dir=None)
    results = _results(ws)
    manifest = json.loads(ws.manifest.read_bytes())
    assert manifest["research_pace"]["margin_basis"] == "default"                  # E1-3 table, not rewritten
    ap7 = results["pace_loo"]["ap7"]
    assert ap7["margin_basis"] == "default" and ap7["by_construction"] is False
    assert ap7["note"] == metrics.AP7_NOTE_PACE_DEFAULT and ap7["margin_coeff_note"] == run.AP7_DEFAULT_COEFF_NOTE
    assert ap7["plan_note"] == run.AP7_PLAN_NOTE
    assert "computed from" not in ap7["margin_coeff_note"] and "preset default" in ap7["margin_coeff_note"]
    assert re.search(r"(?<!not )(was )?(computed|derived) from (these|the) (same )?(trips|residuals)", ap7["note"]) is None
    _check_ap7_wording(ap7)
    assert results["holdout"] == {"status": "NOT RUN", "reason": run.HOLDOUT_NOT_RUN}
    assert results["archive_sha256"] is None
    assert results["route_engine"] == {"status": "NOT RUN", "reason": run.ENGINE_NOT_RUN}
    md = (ws.public_out / run.RESULTS_MD).read_text(encoding="utf-8")
    assert run.AP7_DEFAULT_COEFF_NOTE in md and "NOT RUN" in md and md.startswith("# SYNTHETIC")


def test_r23_9_the_pace_comparison_is_the_research_tables_own_leave_one_out(cws, monkeypatch):
    """R-23-9: the rows, trip_ids and min_segments of the verified freeze; no option changes them."""
    calls = []
    real_loo = metrics.loo_comparison

    def spy(rows, trip_ids, *, min_segments):
        calls.append((len(rows), list(trip_ids), min_segments))
        return real_loo(rows, trip_ids, min_segments=min_segments)
    monkeypatch.setattr(metrics, "loo_comparison", spy)
    cws.report()
    n_rows = len(fm.parse_strict_json((cws.frozen / "derived-public-01.json").read_bytes())["derived_segments"])
    assert calls == [(n_rows, PACE_IDS, 30)]
    results = _results(cws)
    loaded = fm.read_manifest(cws.manifest)
    verified = fm.verify_freeze(loaded.manifest, cws.frozen, cws.repo)
    loo = metrics.loo_comparison(verified.derived_rows, verified.pace_header["trip_ids"],
                                 min_segments=verified.pace_header["min_segments"])
    familiarity = {t["trip_id"]: t["overlap"]["familiarity"] for t in json.loads(cws.geometry.read_bytes())["trips"]}
    assert results["pace_loo"]["summary"] == json.loads(json.dumps(metrics.summarize(loo, familiarity=familiarity)))
    assert verified.pace_header["min_segments"] == 30
    parser = run._parser()
    subs = next(a for a in parser._actions if isinstance(a, run.argparse._SubParsersAction)).choices
    report_options = {o for a in subs["report"]._actions for o in a.option_strings}
    assert not any(word in o for o in report_options for word in ("trip", "min", "segments", "margin", "method"))


# === R-23-14, CL-E1-17: the routing-engine cells ===============================================================
def _segment(trip_id: str, compared: bool = True, e: float = 0.1, m: float = -0.05, reason=None) -> dict:
    errors = {"engine_vs_moving": e, "engine_vs_ride": e - 0.2, "m1_moving_vs_moving": m, "m1_ride_vs_ride": m + 0.1}
    return {"trip_id": trip_id, "compared": compared, "reason": reason, "errors": errors if compared else None}


def test_r23_14_a_cell_of_two_trips_has_counts_only():
    segments = [_segment("TA"), _segment("TA", e=0.3), _segment("TB", e=-0.2)]
    cells = run.engine_cells(segments, n_trips=5)
    for cell in cells.values():
        assert cell == {"n_segments": 3, "n_trips": 2, "not_compared": {"n_segments": 0, "reasons": {},
                                                                         "n_trips_without_compared_segment": 3}}


def test_r23_14_a_cell_of_three_trips_has_mape_and_mean_signed_error():
    segments = [_segment("TA", e=0.1, m=-0.1), _segment("TA", e=0.3, m=0.2), _segment("TB", e=-0.2, m=0.0),
                _segment("TC", e=0.0, m=0.1)]
    cells = run.engine_cells(segments, n_trips=3)
    moving = cells["moving"]
    assert (moving["n_segments"], moving["n_trips"]) == (4, 3)
    assert moving["models"]["engine"]["mape_pct"] == pytest.approx((0.1 + 0.3 + 0.2 + 0.0) / 4 * 100)
    assert moving["models"]["engine"]["mean_signed_error_pct"] == pytest.approx((0.1 + 0.3 - 0.2 + 0.0) / 4 * 100)
    assert moving["models"]["m1"]["mape_pct"] == pytest.approx((0.1 + 0.2 + 0.0 + 0.1) / 4 * 100)
    assert moving["models"]["m1"]["mean_signed_error_pct"] == pytest.approx((-0.1 + 0.2 + 0.0 + 0.1) / 4 * 100)
    ride = cells["ride"]
    assert ride["models"]["engine"]["mean_signed_error_pct"] == pytest.approx((-0.1 + 0.1 - 0.4 - 0.2) / 4 * 100)
    assert set(moving["models"]["m1"]) == {"mape_pct", "mean_signed_error_pct"}   # RE-8: no MAE


def test_r23_14_a_segment_not_compared_is_in_neither_engine_nor_m1():
    compared = [_segment("TA", e=0.1, m=-0.1), _segment("TB", e=0.3, m=0.2), _segment("TC", e=-0.2, m=0.0)]
    extra = [_segment("TD", compared=False, reason="route_differs_from_trip"),
             _segment("TA", compared=False, reason="route_error:highway_in_route"),
             _segment("TE", compared=False, reason="subtrack_has_untimed_segments")]
    with_extra = run.engine_cells(compared + extra, n_trips=6)
    alone = run.engine_cells(compared, n_trips=6)
    for definition in ("moving", "ride"):
        assert with_extra[definition]["models"] == alone[definition]["models"]
        assert with_extra[definition]["not_compared"] == {
            "n_segments": 3, "n_trips_without_compared_segment": 3,
            "reasons": {"route_differs_from_trip": 1, "route_error:highway_in_route": 1,
                        "subtrack_has_untimed_segments": 1}}


def test_r23_14_the_report_takes_route_errors_and_mismatches_out_of_both(cws):
    """In the chain, C->B has a detour (RE-5) and here A->D gets a route error (RE-4): neither enters the
    engine or M1 numbers; the familiarity boundary is described with CL-E1-15."""
    cws.engine_times.unlink()
    shutil.rmtree(cws.snapshots)
    cws.snapshots.mkdir()
    cws.sha["engine_times"] = cws.fetch(cws.engine(fail={(LM_A, LM_D): 500})).engine_times_sha256
    cws.report()
    results = _results(cws)
    details = fm.parse_strict_json((cws.private_out / run.DETAILS_FILE).read_bytes())["segments"]
    pace = [s for s in details if s["dataset"] == "pace_loo"]
    reasons = {(s["from"], s["to"]): s["reason"] for s in pace if not s["compared"]}
    assert set(reasons.values()) == {"route_differs_from_trip", "route_error:routing_unavailable"}
    cell = results["route_engine"]["cells"]["pace_loo"]["moving"]
    compared = [s for s in pace if s["compared"]]
    assert cell["n_segments"] == len(compared) and all((s["from"], s["to"]) == (LM_A, LM_B) for s in compared)
    assert cell["not_compared"]["n_segments"] == len(pace) - len(compared)
    assert "models" not in cell                                            # one trip: counts only
    assert results["snapshot_ids"] == sorted({s["snapshot_id"] for s in details if s["compared"] or
                                              s["reason"] == "route_differs_from_trip"})
    assert any("CL-E1-15" in note for note in results["notes"])


def test_r23_14_the_chain_has_a_pace_cell_with_errors_when_three_trips_are_compared(cws):
    """With the fake engine's routes, three pace trips (A->B once, A->D twice) are compared: the pace cell
    has MAPE and mean signed error, engine and M1 on the same segments."""
    cws.report()
    results = _results(cws)
    details = fm.parse_strict_json((cws.private_out / run.DETAILS_FILE).read_bytes())["segments"]
    compared = [s for s in details if s["dataset"] == "pace_loo" and s["compared"]]
    cell = results["route_engine"]["cells"]["pace_loo"]
    assert len({s["trip_id"] for s in compared}) == 3 and len(compared) == 3
    for definition, (engine_key, m1_key) in run.ENGINE_DEFINITIONS.items():
        models = cell[definition]["models"]
        for name, key in (("engine", engine_key), ("m1", m1_key)):
            assert models[name]["mape_pct"] == pytest.approx(
                sum(abs(s["errors"][key]) for s in compared) / len(compared) * 100)
            assert models[name]["mean_signed_error_pct"] == pytest.approx(
                sum(s["errors"][key] for s in compared) / len(compared) * 100)
    assert "models" not in results["route_engine"]["cells"]["holdout"]["moving"]   # one holdout trip: counts only
    for s in compared:
        assert s["errors"]["engine_vs_moving"] == pytest.approx((s["engine_time_s"] - s["actual_moving_s"]) / s["actual_moving_s"])


# === R-23-15, R-23-16, R-23-18: the landmark file (the same cases as E1-6) =====================================
def _lm(**overrides) -> dict:
    item = {"name": "A", "lat": 0.5, "lon": 0.5, "source": "x"}
    item.update(overrides)
    return item


def _lm_file(items) -> bytes:
    return (json.dumps({"landmarks": items}) + "\n").encode("utf-8")


LANDMARK_CONTENT = {  # R-22-9 (as tests/test_e1_holdout_eval.py): every refusal class of CL-E1-18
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
    "overflowing_number": ("input_unreadable", b'{"landmarks": [{"name": "A", "lat": 1e999, "lon": 0.5, "source": "x"}]}\n'),
    "nan_literal": ("input_unreadable", b'{"landmarks": [{"name": "A", "lat": NaN, "lon": 0.5, "source": "x"}]}\n'),
    "duplicate_top_key": ("input_unreadable", b'{"landmarks": [], "landmarks": []}\n'),
    "duplicate_item_key": ("input_unreadable",
                           b'{"landmarks": [{"name": "A", "name": "B", "lat": 0.5, "lon": 0.5, "source": "x"}]}\n'),
    "bom": ("input_unreadable", b"\xef\xbb\xbf" + _lm_file([_lm()])),
}


def _landmarks_with(names: dict[str, str] | None = None, sources: dict[str, str] | None = None) -> bytes:
    """The four invented landmarks, with names or sources replaced, as pure ASCII JSON (escapes)."""
    marks = json.loads(_landmarks_bytes())["landmarks"]
    for mark in marks:
        old = mark["name"]
        mark["name"] = (names or {}).get(old, old)
        mark["source"] = (sources or {}).get(old, mark["source"])
    return (json.dumps({"landmarks": marks}, ensure_ascii=True) + "\n").encode("ascii")


SURROGATE_CONTENT = {  # R-22-20, CL-E1-23
    "name_lone_high_surrogate": _landmarks_with({LM_A: "Synthetic Landmark \ud800"}),
    "name_lone_low_surrogate": _landmarks_with({LM_B: "Synthetic Landmark \udfff"}),
    "source_lone_surrogate": _landmarks_with(sources={LM_A: "invented \ud800 source"}),
}


def _freeze_with_landmarks(ws: Workspace, name: str, content: bytes, manifest_id: str = "FM-20261119-03"):
    """E1-3 freezes the synthetic rows with this landmark file (it hashes it, never parses it)."""
    folder = ws.root / f"lm_{name}"
    folder.mkdir()
    (folder / "landmarks.json").write_bytes(content)
    manifest = _freeze(ws.root, f"frozen_{name}", manifest_id, folder / "landmarks.json")
    return manifest, ws.root / f"frozen_{name}", folder / "landmarks.json"


def _landmark_refusals(ws: Workspace, opened, gpx_reads, reason: str, manifest: Path, frozen: Path,
                       landmarks: Path) -> None:
    """R-23-15, R-23-16: pace-geometry and fetch-engine-times both refuse the file before any GPX file is
    opened, any request is sent or any output is written."""
    before = ws.files(ws.private, ws.snapshots)
    opened.clear()
    gpx_reads.clear()
    error = _refused(lambda: ws.pace_geometry(manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks), reason)
    assert error.stage == "before_gpx"
    gpx_dir = os.path.normcase(str(ws.gpx.resolve()))
    assert not [p for p in opened if os.path.dirname(p) == gpx_dir] and gpx_reads == []
    _no_private_text(str(error), ws)
    pairs = {"format": run.PAIRS_FORMAT, "title": run.SYNTHETIC_TITLE, "manifest_id": "FM-20261119-03",
             "manifest_sha256": fm.rule_t_file_sha256(manifest), "data_origin": "synthetic",
             "geometry_sha256": "0" * 64, "archive_sha256": None, "pairs": []}
    pairs_path = ws.root / "lm_pairs.json"
    sha = _rewrite(pairs_path, (json.dumps(pairs, sort_keys=True) + "\n").encode("utf-8"))
    transport = Recorder()
    error = _refused(lambda: ws.fetch(transport, manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks,
                                      pairs_path=pairs_path, pairs_sha256=sha), reason)
    assert error.stage == "before_requests" and transport.calls == []
    _no_private_text(str(error), ws)
    assert ws.files(ws.private, ws.snapshots) == before


@pytest.mark.parametrize("case", sorted(LANDMARK_CONTENT) + sorted(SURROGATE_CONTENT))
def test_r23_15_16_18_landmark_content_is_checked_before_any_gpx_request_or_output(ws, opened, gpx_reads, case):
    reason, content = LANDMARK_CONTENT.get(case) or ("landmarks", SURROGATE_CONTENT[case])
    manifest, frozen, landmarks = _freeze_with_landmarks(ws, "case", content)
    _landmark_refusals(ws, opened, gpx_reads, reason, manifest, frozen, landmarks)


def test_r23_15_a_landmark_file_that_does_not_match_the_manifest_is_refused(ws, opened, gpx_reads):
    data = ws.landmarks.read_bytes()
    ws.landmarks.write_bytes(data.replace(b"\n", b"\r\n"))                  # rule B: only the newlines changed
    _landmark_refusals(ws, opened, gpx_reads, "landmarks", ws.manifest, ws.frozen, ws.landmarks)
    ws.landmarks.write_bytes(data)
    error = _refused(lambda: ws.pace_geometry(landmarks_path=None), "landmarks")  # the manifest records a file
    assert error.stage == "before_gpx" and gpx_reads == []


def test_r23_15_16_end_points_integers_and_any_order_are_accepted(ws):
    items = [_lm(name="North pole", lat=90, lon=-180), _lm(name="South pole", lat=-90.0, lon=180.0),
             _lm(name="Origin", lat=0, lon=0)]
    results = []
    for n, order in enumerate((items, items[::-1])):
        manifest, frozen, landmarks = _freeze_with_landmarks(ws, f"ends{n}", _lm_file(order), f"FM-20261119-1{n}")
        out = ws.private / f"g{n}.json"
        ws.pace_geometry(manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks, out_path=out)
        results.append(fm.parse_strict_json(out.read_bytes())["trips"])
    assert results[0] == results[1]


def test_r23_18_paired_escapes_and_non_ascii_names_are_accepted(ws):
    pair = chr(0xD83D) + chr(0xDE00)          # json.dumps writes it as an escape pair (U+1F600)
    chinese = "".join(chr(c) for c in (0x5408, 0x6210, 0x5730, 0x6A19, 0x4E59))   # an invented non-ASCII name
    names = {LM_A: f"Synthetic {pair} A", LM_B: chinese, LM_C: f"Synthetic {pair} C", LM_D: f"{chinese} D"}
    content = _landmarks_with(names)
    assert content.isascii() and b"\\ud83d\\ude00" in content
    manifest, frozen, landmarks = _freeze_with_landmarks(ws, "paired", content)
    ws.pace_geometry(manifest_path=manifest, frozen_dir=frozen, landmarks_path=landmarks)   # accepted
    doc = fm.parse_strict_json(ws.geometry.read_bytes())                                  # strictly parsed
    used = {n for t in doc["trips"] for s in t["segments"] for n in (s["from"], s["to"])}
    assert used and used <= set(json.loads(json.dumps(list(names.values()))))   # the pair is one scalar value
    assert any(chr(0x1F600) in n for n in used) and any(chinese in n for n in used)


def test_r23_16_run_e1_imports_neither_holdout_eval_nor_cr01_checks():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module or "")
            imported |= {f"{node.module}.{alias.name}" for alias in node.names}
    assert not [name for name in imported if "holdout_eval" in name or "cr01" in name]
    code = ("import sys; sys.path[:0] = [sys.argv[1]]; import run_e1; "
            "print(sorted(m for m in sys.modules if 'holdout_eval' in m or 'cr01' in m or 'routing_landmarks' in m "
            "or m.endswith('http_transport')))")
    env = {k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP")}
    env["PYTHONPATH"] = str(REPO_ROOT / "src")
    out = subprocess.run([sys.executable, "-c", code, str(E1_DIR)], capture_output=True, text=True, env=env,
                         check=True, timeout=120).stdout
    assert out.strip() == "[]"                         # importing run_e1 loads no network module either


# === R-23-17: the archive folder ==================================================================================
def test_r23_17_the_opened_record_is_not_an_archive(cws):
    opened_record = cws.archive_dir / he.OPENED_FILE
    error = _refused(lambda: cws.report(archive_path=opened_record, archive_sha256=fm.rule_b_file_sha256(opened_record),
                                        engine_times_path=None, engine_times_sha256=None, snapshot_dir=None),
                     "archive_format")
    _no_output(cws)
    _no_private_text(str(error), cws)


def test_r23_17_no_subcommand_writes_deletes_or_moves_anything_in_the_archive_folder(cws):
    before = cws.files(cws.archive_dir)
    assert sorted(Path(k).name for k in before) == [he.ARCHIVE_FILE, he.OPENED_FILE]
    cws.report()
    for name in ("pairs2.json",):
        cws.engine_pairs(out_path=cws.private / name)
    _refused(lambda: cws.engine_pairs(out_path=cws.archive_dir / "pairs.json"), "output_location")
    _refused(lambda: cws.report(public_dir=cws.archive_dir), "output_location")
    assert cws.files(cws.archive_dir) == before


def test_r23_17_an_archive_of_another_manifest_or_holdout_list_is_refused(cws):
    sha = _json_rewrite(cws.archive, lambda d: d.update(manifest_sha256="0" * 64))
    _refused(lambda: cws.report(archive_sha256=sha), "manifest_hash_mismatch")
    sha = _json_rewrite(cws.archive, lambda d: d.update(manifest_sha256=fm.rule_t_file_sha256(cws.manifest),
                                                         holdout={"count": 2, "list_sha256": "0" * 64}))
    _refused(lambda: cws.report(archive_sha256=sha), "binding_mismatch")
    _no_output(cws)


# === bindings between the private inputs (FM-8, CL-E1-1) ============================================================
def test_the_engine_time_file_must_match_the_geometry_archive_and_pairs(cws):
    original = cws.engine_times.read_bytes()
    extra = {"from": LM_D, "to": LM_A, "route_error": "routing_unavailable"}
    for change in (lambda d: d["pairs"].pop(),                    # a pair missing
                   lambda d: d["pairs"].append(extra),            # a pair these segments do not need
                   lambda d: d.update(archive_sha256=None),       # made without the archive
                   lambda d: d.update(geometry_sha256="0" * 64)):  # made for another geometry file
        cws.engine_times.write_bytes(original)
        sha = _json_rewrite(cws.engine_times, change)
        _refused(lambda: cws.report(engine_times_sha256=sha), "binding_mismatch")
        _no_output(cws)


def test_pace_only_with_engine_times_marks_the_holdout_cells_not_run(cws):
    """--pace-only with an engine-time file made without the archive: the holdout part of the
    routing-engine column is NOT RUN, like the holdout section."""
    pairs, times = cws.private / "pairs-pace.json", cws.private / "times-pace.json"
    pairs_sha = cws.engine_pairs(archive_path=None, archive_sha256=None, out_path=pairs).pairs_sha256
    times_sha = cws.fetch(cws.engine(), pairs_path=pairs, pairs_sha256=pairs_sha, out_path=times).engine_times_sha256
    cws.report(archive_path=None, archive_sha256=None, engine_times_path=times, engine_times_sha256=times_sha)
    results = _results(cws)
    assert results["holdout"] == {"status": "NOT RUN", "reason": run.HOLDOUT_NOT_RUN}
    cells = results["route_engine"]["cells"]
    assert cells["holdout"] == {"status": "NOT RUN", "reason": run.HOLDOUT_NOT_RUN}
    assert cells["pace_loo"]["moving"]["n_trips"] == 3
    assert run.HOLDOUT_NOT_RUN in (cws.public_out / run.RESULTS_MD).read_text(encoding="utf-8")


def test_an_output_that_appears_after_the_checks_is_not_overwritten(cws, monkeypatch):
    """Written with E1-2 `write_text_once` ("x" mode): even when a file appears between the checks and
    the writing, it is not overwritten."""
    sentinel = b"an existing file\n"
    (cws.public_out / run.RESULTS_JSON).write_bytes(sentinel)
    monkeypatch.setattr(run, "_check_output_file", lambda *a, **k: None)
    _refused(cws.report, "write_failed")
    assert (cws.public_out / run.RESULTS_JSON).read_bytes() == sentinel


def test_ap7_takes_margin_basis_from_the_header_never_from_the_coefficient():
    """R-20-4 at the report level: a loo_rule header whose coefficient happens to be 0.20 keeps loo_rule."""
    trips = [{"trip_id": f"T9{n}", "compared": True, "groups": {"all": {"actual_ride_s": 100.0, "m1_ride_s": 100.0}}}
             for n in range(3)]
    out = run._ap7({"dataset": "holdout", "trips": trips}, {"margin_coeff": 0.2, "margin_basis": "loo_rule"})
    assert out["margin_basis"] == "loo_rule" and "margin_coeff_note" not in out and out["n_within"] == 3
    out = run._ap7({"dataset": "holdout", "trips": trips}, {"margin_coeff": 0.15, "margin_basis": "default"})
    assert out["margin_basis"] == "default" and out["margin_coeff_note"] == run.AP7_DEFAULT_COEFF_NOTE


def test_a_route_snapshot_with_other_bytes_or_another_engine_time_is_refused(cws):
    """CL-E1-1 (rule B for snapshots): a snapshot rewritten with other whitespace is still a valid snapshot,
    but its file SHA-256 is not the recorded one; an engine time in the engine-time file that is not the
    snapshot's outbound engine_time_s is refused too."""
    path = sorted(cws.snapshots.iterdir())[0]
    data = path.read_bytes()
    path.write_bytes((json.dumps(json.loads(data), indent=1) + "\n").encode("utf-8"))
    _refused(cws.report, "snapshot")
    _no_output(cws)
    path.write_bytes(data)
    sha = _json_rewrite(cws.engine_times, lambda d: d["pairs"][0].update(engine_time_s=d["pairs"][0]["engine_time_s"] + 1))
    _refused(lambda: cws.report(engine_times_sha256=sha), "snapshot")
    _no_output(cws)


def test_a_geometry_file_of_other_trips_is_refused(cws):
    sha = _json_rewrite(cws.geometry, lambda d: d["trips"].pop())
    _refused(lambda: cws.report(geometry_sha256=sha, engine_times_path=None, engine_times_sha256=None,
                                snapshot_dir=None), "binding_mismatch")
    _no_output(cws)


def test_landmarks_null_has_no_routing_engine_column(base, tmp_path):
    """G-10: with `landmarks: null` the engine column says the coordinates were not provided at the freeze,
    and an engine-time file is not accepted."""
    ws = _ws(base, tmp_path / "ws")
    manifest = _freeze(ws.root, "frozen_nolm", "FM-20261119-02", None)
    ws.manifest, ws.frozen = manifest, ws.root / "frozen_nolm"
    ws.sha["geometry"] = ws.pace_geometry(landmarks_path=None).geometry_sha256
    doc = fm.parse_strict_json(ws.geometry.read_bytes())
    assert all(t["segments"] == [] for t in doc["trips"])
    _refused(lambda: ws.pace_geometry(out_path=ws.private / "g2.json"), "landmarks")   # a file with null: refused
    ws.report(archive_path=None, archive_sha256=None, engine_times_path=None, engine_times_sha256=None, snapshot_dir=None)
    results = _results(ws)
    assert results["route_engine"] == {"status": "not_compared", "reason": run.ENGINE_LANDMARKS_NULL}
    assert results["snapshot_ids"] == []
    other_public, other_private = ws.root / "pub2", ws.root / "priv2"
    other_public.mkdir()
    other_private.mkdir()
    dummy = ws.private / "times.json"
    dummy.write_bytes(b"{}\n")
    _refused(lambda: ws.report(archive_path=None, archive_sha256=None, engine_times_path=dummy,
                               engine_times_sha256=fm.rule_b_file_sha256(dummy), public_dir=other_public,
                               private_dir=other_private), "landmarks")
    assert list(other_public.iterdir()) == [] and list(other_private.iterdir()) == []


# === E-7: wording of the program and its outputs ===================================================================
def test_e7_wording_of_the_module_and_the_public_results(cws):
    cws.report()
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))   # the module's texts: its string constants
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    texts = [chr(10).join(strings), (cws.public_out / run.RESULTS_MD).read_text(encoding="utf-8")]
    for text in texts:
        for m in re.finditer(r"P90", text):
            assert re.search(r"(not|no) (call(ed)? )?$", text[max(0, m.start() - 12):m.start()]) or \
                "not P90" in text[max(0, m.start() - 8):m.end()], text[m.start() - 60:m.end() + 20]
        for m in re.finditer(r"percentile", text):
            assert re.search(r"(not a|not any|no) $", text[max(0, m.start() - 8):m.start()]), text[m.start() - 60:m.end()]
        for m in re.finditer(r"coverage", text):
            assert re.search(r"no $", text[max(0, m.start() - 3):m.start()]), text[m.start() - 60:m.end()]
        for m in re.finditer(r"validated", text):
            assert text[max(0, m.start() - 4):m.start()] == "not ", text[m.start() - 60:m.end()]
        for m in re.finditer(r"more accurate", text):
            assert "no claim" in text[max(0, m.start() - 60):m.start()].lower(), text[m.start() - 80:m.end()]
    md = texts[1]
    assert md.count("E1 Lite result") == md.count("not an E1 Lite result")      # never claimed to be one


# === R1-23-01 (R-23-17): no subcommand writes into a holdout archive folder ============================================
def _archive_place(cws: Workspace, where: str) -> Path:
    """An output folder in, below or spelled differently from the archive folder of the chain."""
    sub = cws.archive_dir / "sub"
    sub.mkdir(exist_ok=True)
    return {"folder": cws.archive_dir, "subfolder": sub, "dotdot": sub / ".." / "sub" / "..",
            "letter_case": Path(str(cws.archive_dir).upper()) if os.name == "nt" else cws.archive_dir}[where]


PLACES = ["folder", "subfolder", "dotdot", "letter_case"]


@pytest.mark.parametrize("where", PLACES)
def test_r1_23_01_pace_geometry_does_not_write_into_an_archive_folder(cws, gpx_reads, where):
    before = cws.files(cws.archive_dir)
    error = _refused(lambda: cws.pace_geometry(out_path=_archive_place(cws, where) / "geometry.json"), "output_location")
    assert error.stage == "before_gpx" and gpx_reads == []
    assert cws.files(cws.archive_dir) == before
    _no_private_text(str(error), cws)


@pytest.mark.parametrize("which", ["out", "snapshot_dir"])
@pytest.mark.parametrize("where", PLACES)
def test_r1_23_01_fetch_engine_times_does_not_write_into_an_archive_folder(cws, which, where):
    """The engine-time file and the snapshot folder (SnapshotStore writes SN-*.json there), refused before
    any request; the two archive final names and the folder's files are unchanged."""
    cws.engine_times.unlink()
    before = cws.files(cws.archive_dir)
    place = _archive_place(cws, where)
    kw = {"out_path": place / "engine-times.json"} if which == "out" else {"snapshot_dir": place}
    engine = cws.engine()
    error = _refused(lambda: cws.fetch(engine, **kw), "output_location")
    assert error.stage == "before_requests" and engine.calls == []
    assert cws.files(cws.archive_dir) == before and not cws.engine_times.exists()


@pytest.mark.parametrize("where", PLACES)
def test_r1_23_01_engine_pairs_and_report_without_an_archive_input_do_not_write_into_one(cws, where):
    """R-23-17 holds whether or not the archive is an input (--pace-only)."""
    before = cws.files(cws.archive_dir)
    place = _archive_place(cws, where)
    _refused(lambda: cws.engine_pairs(archive_path=None, archive_sha256=None, out_path=place / "pairs.json"),
             "output_location")
    for kw in ({"public_dir": place}, {"private_dir": place}):
        _refused(lambda: cws.report(archive_path=None, archive_sha256=None, engine_times_path=None,
                                    engine_times_sha256=None, snapshot_dir=None, **kw), "output_location")
    assert cws.files(cws.archive_dir) == before
    _no_output(cws)


@pytest.mark.parametrize("name", ["e1-holdout-opened.json", "e1-holdout-archive.json.partial",
                                  "e1-holdout-opened.json.partial"])
def test_r1_23_01_a_folder_with_any_of_the_four_archive_names_is_an_archive_folder(cws, gpx_reads, name):
    """CL-E1-19, CL-E1-22: a folder left with only the opened record or a staging name is an archive folder
    too; nothing is written into it."""
    folder = cws.root / "other_archive"
    folder.mkdir()
    (folder / name).write_bytes(b"{}\n")
    _refused(lambda: cws.pace_geometry(out_path=folder / "geometry.json"), "output_location")
    assert sorted(p.name for p in folder.iterdir()) == [name] and gpx_reads == []
    assert run.ARCHIVE_FOLDER_NAMES == (he.ARCHIVE_FILE, he.OPENED_FILE, he.ARCHIVE_FILE + he.PARTIAL_SUFFIX,
                                        he.OPENED_FILE + he.PARTIAL_SUFFIX)        # the names E1-6 writes


# === R1-23-02 (H-3): a failure while writing says what may have been written ===========================================
def _failing_writer(monkeypatch, fail_on: int, *, partial: bool = True) -> list[str]:
    """Replace E1-2 `write_text_once` (as run_e1 reaches it) by one that, on its `fail_on`-th call,
    creates the file with its first 10 bytes and raises OSError; other calls are the real writer."""
    calls: list[str] = []
    real = fm.write_text_once

    def writer(path, text):
        calls.append(Path(path).name)
        if len(calls) == fail_on:
            if partial:
                with Path(path).open("xb") as handle:
                    handle.write(text.encode("utf-8")[:10])
            raise OSError("a synthetic write failure")
        return real(path, text)
    monkeypatch.setattr(run.fm, "write_text_once", writer)
    return calls


def _report_cli(cws: Workspace, monkeypatch, capsys) -> str:
    real = REAL["report"]
    monkeypatch.setattr(run, "report", lambda **kw: real(**{**kw, "repo_root": cws.repo}))
    argv = ["report", "--manifest", str(cws.manifest), "--frozen-dir", str(cws.frozen), "--geometry", str(cws.geometry),
            "--geometry-sha256", cws.sha["geometry"], "--archive", str(cws.archive), "--archive-sha256",
            cws.sha["archive"], "--engine-times", str(cws.engine_times), "--engine-times-sha256",
            cws.sha["engine_times"], "--snapshot-dir", str(cws.snapshots), "--public-dir", str(cws.public_out),
            "--private-dir", str(cws.private_out)]
    capsys.readouterr()
    assert run.main(argv) == 2
    out, err = capsys.readouterr()
    assert out == ""
    _no_private_text(err, cws)
    return err


def test_r1_23_02_a_failure_of_the_first_output_says_it_may_exist(cws, monkeypatch, capsys):
    calls = _failing_writer(monkeypatch, 1)
    err = _report_cli(cws, monkeypatch, capsys)
    assert "nothing was written" not in err and "no " + "output" not in err.replace("no other output", "")
    assert err.startswith(run.STAGE_TEXT["writing"]) and run.OUTPUT_MAY_EXIST in err and run.NOTHING_EARLIER in err
    assert calls == [run.RESULTS_JSON]                                     # not retried, nothing else written
    assert (cws.public_out / run.RESULTS_JSON).read_bytes() and len((cws.public_out / run.RESULTS_JSON).read_bytes()) == 10
    assert not (cws.public_out / run.RESULTS_MD).exists() and list(cws.private_out.iterdir()) == []


def test_r1_23_02_a_failure_of_a_later_output_says_the_earlier_ones_exist(cws, monkeypatch, capsys):
    calls = _failing_writer(monkeypatch, 2)
    err = _report_cli(cws, monkeypatch, capsys)
    assert "nothing was written" not in err
    assert run.EARLIER_WRITTEN in err and run.OUTPUT_MAY_EXIST in err and run.NOTHING_EARLIER not in err
    assert calls == [run.RESULTS_JSON, run.RESULTS_MD]
    assert fm.parse_strict_json((cws.public_out / run.RESULTS_JSON).read_bytes())["format"] == run.RESULTS_FORMAT
    assert len((cws.public_out / run.RESULTS_MD).read_bytes()) == 10 and list(cws.private_out.iterdir()) == []


@pytest.mark.parametrize("how", ["raises", "differs"])
def test_r1_23_02_a_read_back_failure_says_the_output_does_not_verify(cws, monkeypatch, how):
    real = fm.rule_b_file_sha256

    def read_back(path):
        if Path(path).name == run.DETAILS_FILE:
            if how == "raises":
                raise OSError("a synthetic read failure")
            return "0" * 64
        return real(path)
    monkeypatch.setattr(run.fm, "rule_b_file_sha256", read_back)
    error = _refused(cws.report, "write_failed")
    assert error.stage == "writing" and run.OUTPUT_UNVERIFIED in error.notes and run.EARLIER_WRITTEN in error.notes
    text = run.stage_text(error)
    assert "nothing was written" not in text
    assert (cws.private_out / run.DETAILS_FILE).exists()                  # not removed


def test_r1_23_02_a_geometry_write_failure_is_not_reported_as_no_geometry_file(ws, monkeypatch):
    """pace-geometry shares the writer: a failure while writing is never "no geometry file was written"."""
    _failing_writer(monkeypatch, 1)
    error = _refused(lambda: ws.pace_geometry(), "write_failed")
    assert error.stage == "writing" and run.PACE_GPX_OPENED in error.notes and run.OUTPUT_MAY_EXIST in error.notes
    assert "no geometry file was written" not in run.stage_text(error) and ws.geometry.exists()


def test_r1_23_02_every_other_writer_call_reports_the_writing_stage(cws, monkeypatch):
    """engine-pairs and fetch-engine-times share the writer too."""
    _failing_writer(monkeypatch, 1)
    error = _refused(lambda: cws.engine_pairs(out_path=cws.private / "pairs-new.json"), "write_failed")
    assert error.stage == "writing" and "nothing was written" not in run.stage_text(error)
    _failing_writer(monkeypatch, 1)
    error = _refused(lambda: cws.fetch(cws.engine(), out_path=cws.private / "times-new.json"), "write_failed")
    assert error.stage == "writing" and run.SNAPSHOTS_KEPT in error.notes
    assert "no engine-time file was written" not in run.stage_text(error)


# === CL-E1-24 (R-23-19, R-23-20): pace-geometry binds the geometry to the frozen rows =======================================
def _rewrite_gpx(ws: Workspace, trip_id: str, change=None, *, text_change=None) -> None:
    """Write the trip's synthetic GPX again with its points changed, or its text changed, same file name."""
    points = _raw_track(PACE_IDS.index(trip_id) + 1)
    text = _gpx_text(change(points) if change else points)
    (ws.gpx / GPX_NAME[trip_id]).write_text(text_change(text) if text_change else text, encoding="utf-8",
                                            newline="")


def _moved(points):
    out = list(points)
    lat, lon, t = out[700]
    out[700] = (lat + 25.0 / M_PER_DEG, lon, t)          # one point 25 m north
    return out


def _delayed(points):
    return points[:700] + [(lat, lon, t + dt.timedelta(seconds=40)) for lat, lon, t in points[700:]]


@pytest.mark.parametrize("change", ["position", "time"])
def test_r23_20_b_a_changed_pace_gpx_is_refused_after_opening_without_any_output(ws, gpx_reads, monkeypatch, capsys, change):
    _rewrite_gpx(ws, "T104", _moved if change == "position" else _delayed)
    before = ws.files(ws.private)
    error = _refused(ws.pace_geometry, "rebuild_mismatch")
    assert error.stage == "pace_opened" and not ws.geometry.exists() and ws.files(ws.private) == before
    assert GPX_NAME["T104"] in gpx_reads                                  # refused after opening
    real = REAL["pace_geometry"]
    monkeypatch.setattr(run, "pace_geometry", lambda **kw: real(**{**kw, "repo_root": ws.repo, "now": GEO_NOW}))
    argv = ["pace-geometry", "--manifest", str(ws.manifest), "--frozen-dir", str(ws.frozen), "--gpx-dir", str(ws.gpx),
            "--trip-manifest", str(ws.trips), "--landmarks", str(ws.landmarks), "--out", str(ws.geometry)]
    capsys.readouterr()
    assert run.main(argv) == 2
    out, err = capsys.readouterr()
    assert out == "" and err.startswith("refused after opening pace GPX files (no geometry file was written)")
    assert "rebuild_mismatch" in err and "1 pace trip" in err
    _no_private_text(err.replace("1 pace trip", ""), ws)
    assert not ws.geometry.exists() and ws.files(ws.private) == before


def test_r23_20_c_a_changed_route_id_is_refused(ws, gpx_reads):
    trips = json.loads(ws.trips.read_bytes())
    for t in trips["trips"]:
        if t["trip_id"] == "T103":
            t["route_id"] = "R01"                                          # a valid route_id; frozen rows have none
    ws.trips.write_text(json.dumps(trips) + "\n", encoding="utf-8")
    assert ingest_cli.load_manifest(ws.trips)                               # it still passes the ingest checks
    error = _refused(ws.pace_geometry, "rebuild_mismatch")
    assert error.stage == "pace_opened" and not ws.geometry.exists()


def test_r23_20_d_bytes_that_do_not_change_the_rows_pass(ws, tmp_path):
    """Whitespace and CRLF in a GPX file change its bytes but not its points: the comparison passes and the
    geometry file is byte for byte the one of the untouched file (it binds content, not bytes)."""
    first = ws.pace_geometry(out_path=ws.private / "g1.json")
    _rewrite_gpx(ws, "T102", text_change=lambda text: text.replace("><trkpt", ">\r\n    <trkpt").replace("\n", "\r\n")
                 .replace("\r\r\n", "\r\n"))
    data = (ws.gpx / GPX_NAME["T102"]).read_bytes()
    assert b"\r\n    <trkpt" in data
    second = ws.pace_geometry(out_path=ws.private / "g2.json")
    assert (ws.private / "g1.json").read_bytes() == (ws.private / "g2.json").read_bytes()
    assert first.geometry_sha256 == second.geometry_sha256


def test_r23_20_e_each_pace_gpx_is_read_once_and_its_points_feed_the_geometry(ws, gpx_reads, monkeypatch):
    compared: dict[str, object] = {}
    trimmed: list[object] = []
    real_build_rows, real_trimmed = run.build_rows, geometry.trimmed_track

    def build_spy(points, **kw):
        compared[kw["trip_id"]] = points
        return real_build_rows(points, **kw)

    def trimmed_spy(points, params):
        trimmed.append(points)
        return real_trimmed(points, params)
    monkeypatch.setattr(run, "build_rows", build_spy)
    monkeypatch.setattr(geometry, "trimmed_track", trimmed_spy)
    ws.pace_geometry()
    assert sorted(gpx_reads) == sorted(GPX_NAME[t] for t in PACE_IDS)       # once each
    assert sorted(compared) == PACE_IDS and len(trimmed) == len(PACE_IDS)
    assert all(any(p is q for q in trimmed) for p in compared.values())     # the very points that were compared


def _nudged(points):
    out = list(points)
    lat, lon, t = out[701]
    out[701] = (lat, lon + 0.05 / M_PER_DEG, t)         # 5 cm east: one value changes by one step of 0.1
    return out


def test_r23_20_b_a_change_of_a_few_centimetres_is_refused_with_no_tolerance(ws):
    """CL-E1-24 (1): no numeric tolerance. The rebuilt rows of the nudged track differ from the frozen ones
    by 0.1 in one value (ingest writes one decimal), and that is already unequal."""
    _rewrite_gpx(ws, "T104", _nudged)
    rebuilt = run.to_public(run.build_rows(run.read_gpx(ws.gpx / GPX_NAME["T104"])[0], trip_id="T104",
                                           trip_role="pace", route_id=None)[0])
    frozen = [r for r in fm.parse_strict_json((ws.frozen / "derived-public-01.json").read_bytes())["derived_segments"]
              if r["trip_id"] == "T104"]
    assert len(rebuilt) == len(frozen) and rebuilt != frozen
    differences = [abs(a[k] - b[k]) for a, b in zip(rebuilt, frozen) for k in a
                   if isinstance(a[k], float) and a[k] != b[k]]
    assert differences and max(differences) == pytest.approx(0.1)        # the smallest step ingest writes
    _refused(ws.pace_geometry, "rebuild_mismatch")
    assert not ws.geometry.exists()


def test_r1_23_01_the_folder_of_a_renamed_archive_copy_is_not_written_either(cws):
    """The archive given to report or engine-pairs may have another name in a folder without E1-6's
    names: its folder is still not written into (R-23-17)."""
    folder = cws.root / "archive_copy"
    folder.mkdir()
    copy = folder / "holdout-copy.json"
    shutil.copy(cws.archive, copy)
    for kw in ({"public_dir": folder}, {"private_dir": folder}):
        _refused(lambda: cws.report(archive_path=copy, **kw), "output_location")
    _refused(lambda: cws.engine_pairs(archive_path=copy, out_path=folder / "pairs.json"), "output_location")
    assert sorted(p.name for p in folder.iterdir()) == ["holdout-copy.json"]
