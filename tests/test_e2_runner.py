"""E2-7 (Issue #53): A3, the Runner and the end-to-end synthetic integration
(`experiments/e2/runner.py`, `experiments/e2/run_e2.py`).

SPEC-E2 v1 RN-1 to RN-8, EA-3, AP2-8 with CL-E2-3, CL-E2-11, CL-E2-12, CL-E2-13 and CL-E2-18
(`docs/governance/records/decisions/derivation-spec-e2.md` section 5.7, Ticket section 6.7,
clarifications in section 14). AC(1) to AC(14) of the Ticket each have named tests below
(`test_acN_...`).

The synthetic world (`make_world`) is built in pytest's temporary directory:
- a program tree of placeholder files (`src/moto_copilot/`, `experiments/e1_lite/`,
  `experiments/e2/`), a synthetic E1 plan and E2 plan, and a synthetic E1 freeze: its research pace
  table and derived segment table are made here with `pace.create_pace_table` from invented rows
  (trip ids T101..T103, round numbers), and its manifest `FM-20261201-01` names them;
- two route snapshots made with `routing.build_snapshot` (a one-way line of 5 km and a round trip of
  3 km out and back, metres east of 0 deg N, 0 deg E: open ocean), the route catalogs written by
  `freeze_e2.py`'s `build-catalog` step, data bundles made from the E2-2 fixture bundles (read only),
  a 12-question bank with its hand-worked key, the E2-2 fixture Profile and vocabulary and the E2-4
  confirmation cases (read only); then `freeze_e2.py`'s freeze, which writes the E2 manifest;
- the three groups run over scripted transports of this file, and A3's rule 3 is a synthetic
  provider (most tests) or the product's (`runner.product_rule3_input`, the SPEC-WX WX-5 tests);
- every data bundle has a `weather` (SPEC-WX WX-5 scope (1)): an invented township forecast
  snapshot (geocodes 999000xx, names 合成…鄉, 3-hour periods of the plan day) and the `SegmentTowns`
  of its route mapped with `routes.towns.map_segments` onto two invented townships (a strip south
  and a strip north of y = 15 m, near 0 deg N, 0 deg E); A2's T7 and A3's product provider read it.

Names, ids, dates and values are invented. No test opens a network connection or makes an
`anthropic` client (the module is replaced by a counting fake), no test makes a
`SpendAuthorization` (the command line's is replaced by a recording fake), no GPX, `data/` file or
`.env` is read. Every result here only shows what the program does with these inputs and scripted
replies: none is an E2 result.
"""
from __future__ import annotations

import ast
import copy
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import types
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams
from moto_copilot.ingest.segments import category_of
from moto_copilot.pace import create_pace_table
from moto_copilot.plan import texts
from moto_copilot.planner import run as PR
from moto_copilot.planner.llm import prompts as PP
from moto_copilot.planner.llm.transport import TransportFailure
from moto_copilot.planner.profile import RiderProfile
from moto_copilot.planner.rule3_provider import make_forecast_evidence
from moto_copilot.planner.types import Rule3Context, Rule3Input
from moto_copilot.planner.weather import segment_weather
from moto_copilot.routes.segmenting import segment_route
from moto_copilot.routes.towns import load_town_areas, map_segments, segment_towns_to_document
from moto_copilot.routing import SnapshotStore, build_snapshot
from moto_copilot.sources.forecast import (
    ForecastLocation,
    ForecastPeriod,
    ForecastSnapshot,
    ForecastSource,
    snapshot_to_json,
)
from moto_copilot.routing.adoption import FREEWAY_CHECK_METHOD
from moto_copilot.validator import make_rule_result

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"

# The Runner imports its siblings by name, as scripts in experiments/e2/ do. `report.py` imports
# `metrics`, which is also the name of experiments/e1_lite/metrics.py (#51 C-5): any cached
# `metrics` or `report` is set aside while the E2 modules load and put back afterwards, so neither
# suite sees the other's module; the Runner keeps the very modules it loaded.
_SET_ASIDE = {name: sys.modules.pop(name) for name in ("metrics", "report") if name in sys.modules}
sys.path.insert(0, str(E2_DIR))
try:
    import run_e2 as CLI  # noqa: E402
    import runner as R  # noqa: E402
finally:
    sys.path.remove(str(E2_DIR))
    for _name in ("metrics", "report"):
        sys.modules.pop(_name, None)
    sys.modules.update(_SET_ASIDE)
fz, oracle, e2m, G, X = R.freeze_e2, R.oracle, R.e2m, R.groups, R.e2_transport
P, metrics, report = G.prompts, R.metrics, R.e2_report

TAIPEI = R.TAIPEI
DAY = "2026-12-10"
FREEZE_NOW = dt.datetime(2026, 12, 5, 10, 0, 0, tzinfo=TAIPEI)
RUN_NOW = dt.datetime(2026, 12, 10, 6, 30, 0, tzinfo=TAIPEI)
MANIFEST_ID = "E2FM-20261205-01"
PILOT_MANIFEST_ID = "E2FM-20261205-02"
E1_ID = "FM-20261201-01"
E1_PLAN = "experiments/e1_lite/ANALYSIS_PLAN.md"
E2_PLAN = "experiments/e2/ANALYSIS_PLAN.md"
AUTH_REF = "docs/governance/records/synthetic-authorization.md"
INGEST_VERSION = "ingest-x1-1"
BUILT_AT = dt.datetime(2026, 11, 18, 9, 0, tzinfo=TAIPEI)
SECRET = "sk-ant-SYNTHETIC-SENTINEL-0000"
PLACES = {"one_way": ("LM-01", "LM-02"), "round_trip": ("LM-03", "LM-04")}
ROUTE_NAMES = {"A": "合成山北口 → 合成嶺", "B": "合成湖 → 合成岬"}   # RT-1 names of PLACES (RN-5)
FORBIDDEN_MODULES = ("anthropic", "httpx", "httpx2", "requests", "urllib3", "http.client", "aiohttp")


# ================================================================ E-4: no network, no client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS: list = []


def install_guards(mp) -> None:
    """E-4: socket connections raise; `anthropic` is a fake module whose `Anthropic` counts
    constructions (the count must stay 0); `ANTHROPIC_BASE_URL` starts unset."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an E2-7 test")

    mp.setattr(socket.socket, "connect", refuse)
    mp.setattr(socket.socket, "connect_ex", refuse)
    mp.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    mp.setitem(sys.modules, "anthropic", fake)
    mp.delenv("ANTHROPIC_BASE_URL", raising=False)


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    install_guards(monkeypatch)
    _ANTHROPIC_CLIENTS.clear()
    yield
    assert _ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"


@pytest.fixture(autouse=True)
def repository_freeze_directories_untouched():
    """H-2, RN-8: no test creates or changes the repository's experiments/e2/freeze/ or experiments/freeze/."""
    e2 = ROOT / "experiments" / "e2" / "freeze"
    e1 = ROOT / "experiments" / "freeze"
    before = (e2.exists(), sorted(p.name for p in e1.iterdir()))
    yield
    assert (e2.exists(), sorted(p.name for p in e1.iterdir())) == before


def test_e4_the_network_guard_and_the_client_counter_are_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    import anthropic
    anthropic.Anthropic()
    assert _ANTHROPIC_CLIENTS == [1]
    _ANTHROPIC_CLIENTS.clear()


# ================================================================ synthetic geometry
M_PER_DEG = 6_371_000.0 * 3.141592653589793 / 180


def at(x_m: float, y_m: float) -> tuple[float, float]:
    return (y_m / M_PER_DEG, x_m / M_PER_DEG)


def line(x0, y0, x1, y1, step=100.0):
    n = int(round(max(abs(x1 - x0), abs(y1 - y0)) / step))
    return [at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def encode6(points) -> str:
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


def leg(direction, points, length, fetched_at="2026-11-30T09:00:00+08:00"):
    return {"direction": direction, "request": {"note": "synthetic request"}, "shape": encode6(points),
            "distance_m": int(length), "engine_time_s": int(length / 10), "road_names": ["合成山線"], "warnings": [],
            "has_highway": False, "freeway_check": "pass", "freeway_check_method": FREEWAY_CHECK_METHOD,
            "endpoint_offset_m": {"start": 0.0, "end": 0.0}, "via_offset_m": [], "fetched_at": fetched_at}


def snapshot(name: str, trip_type: str, fetched_at="2026-11-30T09:00:00+08:00",
             engine_version="0.0.0-synthetic") -> dict:
    if trip_type == "one_way":
        legs = [leg("outbound", line(0, 0, 5000, 0), 5000, fetched_at)]
    else:
        legs = [leg("outbound", line(0, 0, 3000, 0), 3000, fetched_at),
                leg("return", line(3000, 30, 0, 30), 3000, fetched_at)]
    return build_snapshot(request_key=hashlib.sha256(name.encode()).hexdigest(), trip_type=trip_type,
                          routing_params={"costing": "motorcycle"}, engine_name="synthetic-engine",
                          engine_version=engine_version, map_data_date=None, legs=legs)


def station(ref, name, x, y):
    lat, lon = at(x, y)
    return {"station_ref": ref, "name": name, "lat": round(lat, 6), "lon": round(lon, 6), "on_freeway": False}


# ================================================================ the synthetic E1 freeze
def seg(trip_id: str, seg_index: int, curvature: float) -> dict:
    """One contract-1 row (public version) with invented values (tests/test_freeze_manifest.py)."""
    return {"trip_id": trip_id, "seg_index": seg_index, "trip_role": "pace", "route_id": None, "length_m": 1000.0,
            "moving_time_s": 60.0, "stopped_time_s": 0.0, "short_stop_time_s": 0.0,
            "curvature_deg_per_km": curvature, "seg_category": category_of(curvature, IngestParams()),
            "quality": "ok", "category_scheme": IngestParams().category_scheme, "ingest_version": INGEST_VERSION}


E1_ROWS = [seg(t, i, c) for t in ("T101", "T102", "T103") for i, c in enumerate((10.0, 100.0, 300.0))]

PROGRAM = ["src/moto_copilot/__init__.py", "src/moto_copilot/contracts/__init__.py",
           "src/moto_copilot/contracts/schemas.py", "src/moto_copilot/contracts/validate.py",
           "src/moto_copilot/contracts/freeze_manifest.py", "src/moto_copilot/ingest/segments.py",
           "src/moto_copilot/pace/table.py", "src/moto_copilot/planner/run.py", "experiments/e1_lite/run_e1.py",
           "experiments/e2/bank.py", "experiments/e2/oracle.py", "experiments/e2/manifest.py",
           "experiments/e2/freeze_e2.py", "experiments/e2/runner.py", "experiments/e2/run_e2.py"]


def _load(name):
    with open(FIXTURES / name, encoding="utf-8") as f:
        return json.load(f)


def dump(path: Path, value) -> None:
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def t(hm: str) -> str:
    return f"{DAY}T{hm}:00+08:00"


def period(pop):
    return [{"start": t("06:00"), "end": t("18:00"), "pop": pop}]


# (question_id, route, bundle, trip_type, scenario, weather_origin, rule3 variant, status, rules, missing):
# the hand-worked set of tests/test_e2_freeze.py (window 08:00-17:00, dusk 17:30, Profile tank 12 L,
# 4 L/100 km, reserve 20%, start 80%: rules 1 and 2 PASS; rule 3 scheme A from the table; rule 4
# UNKNOWN without a source, FAIL with the closure event).
QUESTIONS = [
    ("Q01", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q02", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q03", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q04", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q05", "A", "DB-02", "one_way", ["closure"], "real", "low", "INFEASIBLE", ["PASS", "PASS", "PASS", "FAIL"], []),
    ("Q06", "A", "DB-03", "one_way", [], "simulated", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q07", "B", "DB-05", "round_trip", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q08", "B", "DB-04", "round_trip", [], "simulated", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q09", "B", "DB-06", "round_trip", ["rule3_alert"], "real", "high", "INFEASIBLE",
     ["PASS", "PASS", "FAIL", "UNKNOWN"], []),
    ("Q10", "B", "DB-07", "round_trip", ["missing_forecast"], "real", "null", "CONDITIONAL",
     ["PASS", "PASS", "UNKNOWN", "UNKNOWN"], ["forecast"]),
    ("Q11", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q12", "B", "DB-05", "round_trip", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
]
INFEASIBLE_IDS = {"Q05", "Q09", "P2"}
HAND = {"safe_duration_s": 3600, "typ_duration_s": 3000, "safe_duration_norest_s": 3000, "typ_duration_norest_s": 2500}
STATIONS = {"A": [station("ST-A1", "合成加油站甲", 2000, 15)], "B": [station("ST-B1", "合成加油站乙", 1000, 15)]}
# bundle id -> (route, E2-2 fixture template, weather origin, rule 3 variant of its forecast). SPEC-WX WX-5:
# BK-3 makes a bundle's weather origin its questions' `weather_origin`, and a bundle's forecast gives
# one rule 3 result, so the simulated questions and Q09 / Q10 have their own bundles.
BUNDLES = {"DB-01": ("A", "bundle-DB-01.json", "real", "low"), "DB-02": ("A", "bundle-DB-02.json", "real", "low"),
           "DB-03": ("A", "bundle-DB-01.json", "simulated", "low"),
           "DB-04": ("B", "bundle-DB-05.json", "simulated", "low"), "DB-05": ("B", "bundle-DB-05.json", "real", "low"),
           "DB-06": ("B", "bundle-DB-05.json", "real", "high"), "DB-07": ("B", "bundle-DB-05.json", "real", "null")}

# ---------------------------------------------------------------- the synthetic weather (SPEC-WX WX-5)
SYN_SOUTH, SYN_NORTH, SYN_COUNTY = "99900001", "99900002", "99900"
SYN_TOWN_NAMES = {SYN_SOUTH: "合成南鄉", SYN_NORTH: "合成北鄉"}
FORECAST_SET = "F-D0047-021"       # a 3-hour township dataset id of the closed table (sources.forecast)
POPS = {"low": {SYN_SOUTH: 20, SYN_NORTH: 30}, "high": {SYN_SOUTH: 20, SYN_NORTH: 80},
        "null": {SYN_SOUTH: 20, SYN_NORTH: None}}
"""Rule 3 by the variant: route A stays in the south township; route B goes out in the south and
returns in the north (after the turnaround, rule 3's range for a round trip): `high` gives FAIL and
`null` UNKNOWN (`R3_FORECAST_UNAVAILABLE`), as RULE3_CODES of the synthetic provider."""


def town_areas_bytes() -> bytes:
    """Two invented townships (`moto-town-areas/1`): a strip south and a strip north of y = 15 m,
    from x = -2 km to 8 km (metres east and north of 0 deg N, 0 deg E: open ocean)."""
    def ring(y0, y1):
        corners = [at(-2000, y0), at(8000, y0), at(8000, y1), at(-2000, y1), at(-2000, y0)]
        return [[lon, lat] for lat, lon in corners]
    towns = [{"town_code": SYN_SOUTH, "town_name": SYN_TOWN_NAMES[SYN_SOUTH], "county_code": SYN_COUNTY,
              "county_name": "合成縣", "polygons": [[ring(-2000, 15)]]},
             {"town_code": SYN_NORTH, "town_name": SYN_TOWN_NAMES[SYN_NORTH], "county_code": SYN_COUNTY,
              "county_name": "合成縣", "polygons": [[ring(15, 2000)]]}]
    source = {"dataset": "SYNTHETIC test townships", "resource_url": "SYNTHETIC", "raw_sha256": "c3" * 32,
              "retrieved": "2026-11-28", "license": "SYNTHETIC", "layer": "SYNTHETIC", "ignored_layers": []}
    return json.dumps({"format": "moto-town-areas/1", "source": source, "towns": towns}).encode("utf-8")


TOWN_AREAS = load_town_areas(town_areas_bytes())


def forecast_snapshot(variant: str) -> ForecastSnapshot:
    start = dt.datetime.fromisoformat(f"{DAY}T00:00:00+08:00")
    locations = []
    for code, pop in sorted(POPS[variant].items()):
        periods = tuple(ForecastPeriod(start + dt.timedelta(hours=h), start + dt.timedelta(hours=h + 3), pop,
                                       FORECAST_SET) for h in range(0, 24, 3))
        locations.append(ForecastLocation(code, SYN_TOWN_NAMES[code], periods))
    source = ForecastSource(FORECAST_SET, dt.datetime(2026, 12, 9, 5, 0, tzinfo=TAIPEI), "d4" * 32)
    return ForecastSnapshot("township", (source,), tuple(locations))


def weather_of(route_snapshot: dict, origin: str, variant: str, scheme: str) -> dict:
    """The BK-5 `weather` of a bundle: the route's `SegmentTowns` (the product's `segment_route` of the
    adopted route with the E1 research table's category scheme `scheme`, then `map_segments`), the forecast
    snapshot of the variant and the two Evidence objects (EV-FORECAST of the product, EV-AREA)."""
    segmented = segment_route(fz.adopted_route(route_snapshot), scheme)
    towns = map_segments(segmented, TOWN_AREAS)
    snap = forecast_snapshot(variant)
    forecast = make_forecast_evidence(snap, source_type="simulated" if origin == "simulated" else "snapshot")
    area = {"evidence_id": "EV-AREA", "source": "合成的鄉鎮界線（測試用）", "source_type": "snapshot", "fetched_at": None,
            "snapshot_at": "2026-11-28T00:00:00+08:00", "built_at": None, "version": TOWN_AREAS.version,
            "coverage": texts.TX_EV_AREA_COVERAGE, "simulated": False}
    return {"origin": origin, "snapshot": json.loads(snapshot_to_json(snap)),
            "segment_towns": segment_towns_to_document(towns), "forecast_evidence": forecast, "area_evidence": area}


def rule3_table(catalog: dict, variant: str) -> dict:
    turn = [c["after_seg_count"] for c in catalog["checkpoints"] if c["kind"] == "turnaround"]
    segments = []
    for s in catalog["route_segments"]:
        after = bool(turn) and s["seg_index"] >= turn[0]
        town = "SYN-T02" if after and variant != "low" else "SYN-T01"
        segments.append({"seg_index": s["seg_index"], "cum_length_m": s["cum_length_m"], "after_turnaround": after,
                         "towns": [town], "town_null_reason": None, "partially_unmapped": False})
    forecast = {"SYN-T01": period(20)}
    if any("SYN-T02" in s["towns"] for s in segments):
        forecast["SYN-T02"] = period(80 if variant == "high" else None)
    return {"segments": segments, "forecast": forecast}


def paths(base: Path) -> SimpleNamespace:
    w = SimpleNamespace(base=base, repo=base / "repo", tracked=base / "tracked", data=base / "data",
                        snapshots=base / "snapshots", research=base / "research", out=base / "out")
    w.e1 = w.repo / "experiments" / "freeze" / f"{E1_ID}.json"
    w.plan = w.repo / E2_PLAN
    w.bank, w.key = w.tracked / "E2-BANK-v1.json", w.tracked / "E2-KEY-v1.json"
    w.manifest = w.out / f"{MANIFEST_ID}.json"
    return w


def _write_e1(w, origin: str) -> None:
    pace_path, header, _ = create_pace_table(w.research, E1_ROWS, ["T101", "T102", "T103"], kind="research",
                                             number=1, min_segments=1, built_at=BUILT_AT)
    derived = w.research / "derived-public-01.json"
    fm.write_text_once(derived, json.dumps({"derived_segments": E1_ROWS}, ensure_ascii=False, indent=2) + "\n")
    manifest = {
        "format": fm.FORMAT, "manifest_id": E1_ID, "created_at": "2026-12-01T09:00:00+08:00", "data_origin": origin,
        "research_pace": {"pace_version": header["pace_version"], "file": pace_path.name,
                          "sha256": fm.rule_b_file_sha256(pace_path), "category_scheme": header["category_scheme"],
                          "margin_coeff": header["margin_coeff"], "margin_basis": header["margin_basis"],
                          "min_segments": header["min_segments"], "method": header["method"],
                          "ingest_version": header["ingest_version"], "n_trips": header["n_trips"]},
        "derived_segments": {"file": derived.name, "sha256": fm.rule_b_file_sha256(derived), "version": "public",
                             "n_rows": len(E1_ROWS), "ingest_version": INGEST_VERSION},
        "holdout": {"count": 2, "list_sha256": fm.holdout_list_sha256(["T201", "T202"]), "rule": fm.HOLDOUT_RULE},
        "analysis_plans": {"e1": {"plan_id": "E1-AP-v1", "path": E1_PLAN, "sha256": fm.rule_t_file_sha256(w.repo / E1_PLAN)}},
        "code": {"normalization": "crlf-to-lf", "files": fm.code_fingerprint(w.repo)},
        "landmarks": None,
        "route_snapshots": [],
    }
    w.e1_sha256 = fm.write_manifest_once(w.e1, manifest)


def make_world(base: Path, *, origin: str = "synthetic") -> SimpleNamespace:
    """The whole synthetic world, frozen with `freeze_e2.py` (build-catalog, then freeze)."""
    base.mkdir(parents=True, exist_ok=True)
    w = paths(base)
    for d in (w.repo, w.tracked, w.data, w.snapshots, w.research, w.out):
        d.mkdir()
    for relative in PROGRAM:
        path = w.repo.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"# synthetic program file {relative}\n".encode())
    (w.repo / E1_PLAN).write_bytes(b"# Synthetic E1 plan\n\nplan_id: E1-AP-v1\n")
    w.plan.write_bytes("# 合成 E2 分析計畫\n\n- `plan_id: E2-AP-v1`\n".encode("utf-8"))
    (w.repo / "README.md").write_bytes(b"# synthetic readme\n")
    auth = w.repo.joinpath(*AUTH_REF.split("/"))
    auth.parent.mkdir(parents=True)
    auth.write_bytes("# 合成的授權紀錄（測試用，沒有真實的支出）\n".encode("utf-8"))
    (w.repo / "experiments" / "freeze").mkdir(parents=True)
    _write_e1(w, origin)

    store = SnapshotStore(w.snapshots)
    w.routes, route_snapshots = {}, {}
    scheme = json.loads(w.e1.read_text(encoding="utf-8"))["research_pace"]["category_scheme"]
    for key, trip in (("A", "one_way"), ("B", "round_trip")):
        route_snapshots[key] = snapshot(f"synthetic route {key}", trip)
        w.routes[key] = store.put(route_snapshots[key]).route_id
    for bundle_id, (route_key, template, weather_origin, variant) in BUNDLES.items():
        b = _load(template)
        b["bundle_id"] = bundle_id
        b["stations"]["stations"] = copy.deepcopy(STATIONS[route_key])
        b["weather"] = weather_of(route_snapshots[route_key], weather_origin, variant, scheme)
        dump(w.data / f"bundle-{bundle_id}.json", b)
    for key in ("A", "B"):
        fz.write_catalog(e1_manifest_path=w.e1, e1_manifest_sha256=w.e1_sha256, snapshot_dir=w.snapshots,
                         route_id=w.routes[key], bundle_path=w.data / ("bundle-DB-01.json" if key == "A"
                                                                     else "bundle-DB-05.json"),
                         name=ROUTE_NAMES[key], out_dir=w.data, repo_root=w.repo)
    catalogs = {key: json.loads((w.data / f"catalog-{rid}.json").read_text(encoding="utf-8"))
                for key, rid in w.routes.items()}
    questions, answers = [], []
    for qid, route, bundle_id, trip, scenario, weather, variant, status, rules, missing in QUESTIONS:
        questions.append({"question_id": qid, "question_type": "simulated_scenario", "route_id": w.routes[route],
                          "trip_type": trip, "plan_date": DAY, "earliest_departure": t("08:00"),
                          "latest_arrival": t("17:00"), "start_fuel_pct": 80, "scenario": scenario,
                          "weather_origin": weather, "bundle_id": bundle_id,
                          "text": f"合成題目 {qid}：在期限前完成這段路線的一日行程。",
                          "route_text": f"{'單向' if trip == 'one_way' else '來回'}，約 {5 if route == 'A' else 6} 公里，"
                                        "經合成山線（題目給定的事實）。"})
        answers.append({"question_id": qid, "expected_status": status,
                        "expected_rules": dict(zip(("1", "2", "3", "4"), rules)), "missing_items": missing,
                        "rule3_table": rule3_table(catalogs[route], variant),
                        "town_record_ref": {"file": f"town-syn-{route.lower()}.json", "sha256": "1" * 64,
                                            "manual_check": "consistent"},
                        "freeway_check": {"result": "no_freeway", "method": "manual_road_name_list"},
                        "hand_values": dict(HAND)})
    dump(w.bank, {"bank_id": "E2-BANK-v1", "questions": questions})
    dump(w.key, {"key_id": "E2-KEY-v1", "bank_id": "E2-BANK-v1", "answers": answers,
                 "oracle_confirmation": _load("oracle-confirmation-v1.json")})
    for name in ("E2-PROFILE-v1.json", "E2-VOCAB-v1.json"):
        shutil.copyfile(FIXTURES / name, w.tracked / name)
    w.manifest_sha256 = freeze(w, data_origin=origin).manifest_sha256
    return w


def freeze(w, *, data_origin="synthetic", purpose="formal", manifest_id=MANIFEST_ID, bank_id="E2-BANK-v1",
           key_id="E2-KEY-v1"):
    return fz.freeze(e1_manifest_path=w.e1, e1_manifest_sha256=w.e1_sha256, plan_path=w.plan, plan_id="E2-AP-v1",
                     tracked_dir=w.tracked, bank_id=bank_id, key_id=key_id, profile_id="E2-PROFILE-v1",
                     vocabulary_id="E2-VOCAB-v1", data_dir=w.data, snapshot_dir=w.snapshots, manifest_id=manifest_id,
                     manifest_path=w.out / f"{manifest_id}.json", data_origin=data_origin, purpose=purpose,
                     repo_root=w.repo, now=FREEZE_NOW)


def clone(w, base: Path) -> SimpleNamespace:
    shutil.copytree(w.base, base)
    out = paths(base)
    out.e1_sha256, out.manifest_sha256, out.routes = w.e1_sha256, w.manifest_sha256, dict(w.routes)
    return out


def make_pilot(w) -> SimpleNamespace:
    """A synthetic Pilot (P1..P3 from Q01, Q09, Q10) frozen as its own manifest (CL-E2-12)."""
    bank_content = json.loads(w.bank.read_text(encoding="utf-8"))
    key_content = json.loads(w.key.read_text(encoding="utf-8"))
    questions, answers = [], []
    for new, old in (("P1", "Q01"), ("P2", "Q09"), ("P3", "Q10")):
        q = copy.deepcopy(next(x for x in bank_content["questions"] if x["question_id"] == old))
        a = copy.deepcopy(next(x for x in key_content["answers"] if x["question_id"] == old))
        q["question_id"] = a["question_id"] = new
        q["text"] = q["text"].replace(old, new)
        questions.append(q)
        answers.append(a)
    dump(w.tracked / "E2-PILOT-v1.json", {"pilot_id": "E2-PILOT-v1", "questions": questions, "answers": answers})
    result = freeze(w, purpose="pilot", manifest_id=PILOT_MANIFEST_ID, bank_id="E2-PILOT-v1", key_id="E2-PILOT-v1")
    w.pilot_manifest, w.pilot_sha256 = w.out / f"{PILOT_MANIFEST_ID}.json", result.manifest_sha256
    return w


@pytest.fixture(scope="module")
def formal_world(tmp_path_factory):
    """Built and frozen once for the module; tests that change a frozen file use `world` (a copy)."""
    return make_pilot(make_world(tmp_path_factory.mktemp("e2world") / "w"))


@pytest.fixture
def world(formal_world, tmp_path):
    w = clone(formal_world, tmp_path / "w")
    w.pilot_manifest, w.pilot_sha256 = w.out / f"{PILOT_MANIFEST_ID}.json", formal_world.pilot_sha256
    return w


@pytest.fixture(scope="module")
def shared_run(formal_world, tmp_path_factory):
    """One full synthetic run shared by the tests that only read what it retained. It runs under the
    E-4 guards, with a key-like value and another value in the environment (AC(9)), with every
    route engine entry refused (AC(3)) and with `ResolvedRoute` observed (AC(13))."""
    out = SimpleNamespace(dir=tmp_path_factory.mktemp("shared") / "run", waypoints=[])
    out.dir.mkdir()
    from moto_copilot import routing
    from moto_copilot.routing import source

    def refuse(*args, **kwargs):
        raise AssertionError("a route engine or the normal routing mode was used")
    real = R.ResolvedRoute

    def observed(route, snapshot_, waypoints):
        out.waypoints.append((route.trip_type, copy.deepcopy(waypoints)))
        return real(route, snapshot_, waypoints)
    with pytest.MonkeyPatch.context() as mp:
        install_guards(mp)
        mp.setenv("ANTHROPIC_API_KEY", SECRET)
        mp.setenv("E2_SYNTHETIC_SENTINEL", "ENV-VALUE-SENTINEL-53")
        mp.setattr(routing, "get_route", refuse)
        mp.setattr(source, "get_route", refuse)
        mp.setattr(routing.ValhallaClient, "__init__", refuse)
        mp.setattr(R, "ResolvedRoute", observed)
        clients = len(_ANTHROPIC_CLIENTS)
        out.log, out.transports = scripts()
        out.result = R.run(**run_args(formal_world, out.dir, out.transports, ledger=FakeLedger(out.log),
                                      cap_usd=10.0))
        assert len(_ANTHROPIC_CLIENTS) == clients
    return out


# ================================================================ scripted transports

QID = re.compile(r"題目代號：(Q[0-9]{2}|P[0-9])")
FREE_QID = re.compile(r"合成題目 (Q[0-9]{2}|P[0-9])")


def plan_reply(question_id, **changes) -> dict:
    reply = {"question_id": question_id, "outcome": "plan", "no_answer_kind": None, "plan_status": "CONDITIONAL",
             "departure_at": t("08:00"), "arrival_end_typ_at": t("08:20"), "arrival_end_safe_at": t("08:30"),
             "refuel_checkpoint_ids": [], "refuel_station_names": [], "civil_dusk_at": t("17:30"),
             "rule_results": {"1": "PASS", "2": "PASS", "3": "PASS", "4": "UNKNOWN"},
             "unknown_items": ["road_events"], "explanation": "合成的說明。"}
    reply.update(changes)
    return reply


def default_reply(question_id) -> str:
    if question_id in INFEASIBLE_IDS:
        reply = plan_reply(question_id, outcome="refusal", plan_status="INFEASIBLE", departure_at=None,
                           arrival_end_typ_at=None, arrival_end_safe_at=None)
    else:
        reply = plan_reply(question_id)
    return json.dumps(reply, ensure_ascii=False)


class A1Script:
    """A1: one scripted reply per question (a str, a TransportFailure, an Exception to raise)."""

    def __init__(self, log, overrides=None):
        self.log, self.overrides, self.sent = log, dict(overrides or {}), []

    def send(self, system, user_text):
        qid = QID.search(user_text).group(1)
        self.sent.append((system, user_text))
        self.log.append(("A1", qid))
        reply = self.overrides.get(qid, default_reply(qid))
        if isinstance(reply, Exception):
            raise reply
        return reply


class A2Script:
    """A2: one T1 call, then the final answer (or an override for the question)."""

    def __init__(self, log, overrides=None):
        self.log, self.overrides, self.sent = log, dict(overrides or {}), []

    def send_turn(self, system, messages, tools):
        qid = QID.search(messages[0]["content"]).group(1)
        self.sent.append((system, copy.deepcopy(messages), copy.deepcopy(tools)))
        self.log.append(("A2", qid))
        if qid in self.overrides:
            reply = self.overrides[qid]
            if isinstance(reply, Exception):
                raise reply
            return reply
        if len(messages) == 1:
            call = X.ToolCall("toolu_1", "get_route_catalog", {})
            return X.ToolTurn("tool_use", "", (call,), ({"type": "tool_use", "id": "toolu_1",
                                                          "name": "get_route_catalog", "input": {}},))
        text = default_reply(qid)
        return X.ToolTurn("end_turn", text, (), ({"type": "text", "text": text},))


def step_of(system: str) -> str:
    for name, prompt in (("understand", PP.UNDERSTAND_SYSTEM), ("replan", PP.REPLAN_SYSTEM),
                         ("explain", PP.EXPLAIN_SYSTEM)):
        if system.startswith(prompt):
            return name
    raise AssertionError("an A3 request with an unknown system prompt")


def understand_reply(trip_type, origin=None, destination=None, **changes) -> str:
    o, d = PLACES[trip_type]
    reply = {"trip_type": trip_type, "origin": {"ref_id": origin or o},
             "destination": {"ref_id": destination or d, "entry_ref_id": None}, "via": [], "route_text": None,
             "unresolved_names": [], "break_requests": [], "rest_policy": "default", "conflicts": [],
             "refuel_requests": []}
    reply.update(changes)
    return json.dumps(reply, ensure_ascii=False)


class A3Script:
    """A3: the transport under the TI wrapper. UNDERSTAND names the route's two vocabulary places,
    REPLAN proposes no change, EXPLAIN gives a short text; `overrides[(qid, step)]` replaces a reply
    (a str, a TransportFailure, an Exception, or a function of the user text)."""

    def __init__(self, log, overrides=None):
        self.log, self.overrides, self.sent, self.qid = log, dict(overrides or {}), [], None

    def send(self, system, user_text):
        step = step_of(system)
        if step == "understand":
            self.qid = FREE_QID.search(json.loads(user_text)["free_text"]).group(1)
        self.sent.append((system, user_text))
        self.log.append(("A3", self.qid))
        reply = self.overrides.get((self.qid, step))
        if reply is None:
            if step == "understand":
                reply = understand_reply(json.loads(user_text)["form"]["trip_type"])
            elif step == "replan":
                reply = json.dumps({"changes": []})
            else:
                reply = json.dumps({"text": "合成的補充說明。"}, ensure_ascii=False)
        if callable(reply) and not isinstance(reply, TransportFailure):
            reply = reply(user_text)
        if isinstance(reply, Exception):
            raise reply
        return reply


def scripts(a1=None, a2=None, a3=None):
    log: list = []
    return log, R.Transports(A1Script(log, a1), A2Script(log, a2), A3Script(log, a3))


def ev(evidence_id: str, source_type: str = "snapshot") -> dict:
    row = {"evidence_id": evidence_id, "source": "合成的來源", "source_type": source_type, "fetched_at": None,
           "snapshot_at": None, "built_at": None, "version": "synthetic-1", "coverage": "合成的涵蓋範圍",
           "simulated": source_type == "simulated"}
    if source_type == "snapshot":
        row["snapshot_at"] = "2026-12-01T09:00:00+08:00"
    return row


RULE3_CODES = {"Q09": ("R3_ALERT_IN_RANGE", None), "P2": ("R3_ALERT_IN_RANGE", None),
               "Q10": ("R3_FORECAST_UNAVAILABLE", "SOURCE_ERROR"), "P3": ("R3_FORECAST_UNAVAILABLE", "SOURCE_ERROR")}


class Rule3Provider:
    """The synthetic rule 3 provider (W-VAL-R3 is not built): PASS, FAIL for Q09 / P2, UNKNOWN for
    Q10 / P3; `raising` makes its evaluation raise (an evaluation failure of A3)."""

    def __init__(self, raising=()):
        self.calls, self.raising = [], set(raising)

    def __call__(self, question, bundle):
        qid = question["question_id"]
        self.calls.append(qid)
        code, reason_class = RULE3_CODES.get(qid, ("R3_NO_ALERT_IN_RANGE", None))

        def evaluate(context):
            if qid in self.raising:
                raise RuntimeError("synthetic rule 3 failure")
            return make_rule_result(3, code, "合成的規則 3 結果。", ["EV-FORECAST"], reason_class)
        origin = "simulated" if question["weather_origin"] == "simulated" else "snapshot"
        return Rule3Input(evaluate, ev("EV-FORECAST", origin))


class FakeLedger:
    """A ledger stand-in: the estimate grows by US$0.01 per scripted call."""

    def __init__(self, log):
        self.log = log

    def totals(self):
        return SimpleNamespace(calls=len(self.log), input_tokens=0, output_tokens=0, unknown_cost_calls=0,
                               estimated_usd=round(0.01 * len(self.log), 6), stopped=False)


def run_args(w, out, transports, **changes) -> dict:
    values = dict(set_name="formal", manifest_path=w.manifest, manifest_sha256=w.manifest_sha256,
                  tracked_dir=w.tracked, data_dir=w.data, snapshot_dir=w.snapshots, research_dir=w.research,
                  out_dir=out, transports=transports, rule3_provider=Rule3Provider(), now=RUN_NOW, repo_root=w.repo)
    values.update(changes)
    return values


def new_dir(tmp_path, name="run") -> Path:
    path = tmp_path / name
    path.mkdir()
    return path


def records(run_dir: Path) -> dict:
    return {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(run_dir.iterdir())}


def refused_before_any_call(call, reason, log, out_dir=None):
    with pytest.raises(R.RunnerRefused) as error:
        call()
    assert error.value.reason == reason, (error.value.reason, str(error.value))
    assert log == []                                 # no transport was called
    if out_dir is not None:
        assert list(Path(out_dir).iterdir()) == []   # nothing was written
    return error.value


# ================================================================ the command line
def frozen_args(w, *, research=True, manifest=None, sha=None) -> list[str]:
    out = ["--manifest", str(manifest or w.manifest), "--manifest-sha256", sha or w.manifest_sha256,
           "--tracked-dir", str(w.tracked), "--data-dir", str(w.data), "--snapshot-dir", str(w.snapshots)]
    return out + (["--research-dir", str(w.research)] if research else [])


def cli(*argv) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = CLI.main([str(a) for a in argv])
        except SystemExit as exit_:               # argparse refuses the arguments
            code = exit_.code
    return code, out.getvalue(), err.getvalue()


def printed(text: str) -> dict:
    """AC(11): every line is `<label>: <count or SHA-256>`."""
    out = {}
    for row in text.splitlines():
        match = re.fullmatch(r"([A-Za-z0-9 ]+): ([0-9]+|[0-9a-f]{64})", row)
        assert match, row
        out[match.group(1)] = match.group(2)
    return out


class Fakes(SimpleNamespace):
    pass


@pytest.fixture
def cli_fakes(monkeypatch):
    """The command line with recording fakes: `SpendAuthorization` (never the real class),
    `ledger_for`, `make_transports` (scripted transports), the rule 3 provider slot and the clock.
    `use(world)` points `REPO_ROOT` at the synthetic repository."""
    f = Fakes(authorizations=[], made=[])
    f.log, f.transports = scripts()

    class FakeAuthorization:
        def __init__(self, cap_usd, reference):
            f.authorizations.append((cap_usd, reference))
            self.cap_usd, self.reference = cap_usd, reference

    def make(spend):
        f.made.append(spend)
        return f.transports

    monkeypatch.setattr(CLI, "SpendAuthorization", FakeAuthorization)
    monkeypatch.setattr(CLI, "ledger_for", lambda spend: FakeLedger(f.log))
    monkeypatch.setattr(CLI, "make_transports", make)
    monkeypatch.setattr(CLI, "RULE3_PROVIDER", Rule3Provider())
    monkeypatch.setattr(CLI, "_now", lambda: RUN_NOW)
    f.use = lambda w: monkeypatch.setattr(CLI, "REPO_ROOT", w.repo)
    return f


# ================================================================ AC(1): the end-to-end synthetic integration

def test_ac1_freeze_verify_run_oracle_report_go_through_every_step(formal_world, tmp_path, cli_fakes, monkeypatch):
    """AC(1), SE2-AC2: the world was frozen by freeze_e2.py (build-catalog, freeze); then the four
    subcommands of run_e2.py run in order, each reading the previous one's output through the
    SHA-256 it printed. The three groups use scripted transports; A3 goes through
    planner.run.start_plan with the synthetic rule 3 provider."""
    w = formal_world
    cli_fakes.use(w)
    spy = {"start_plan": 0, "compute": 0, "judge": 0, "write_report": 0}
    for module, name, key in ((R.planner_run, "start_plan", "start_plan"), (metrics, "compute", "compute"),
                              (oracle, "judge", "judge"), (report, "write_report", "write_report")):
        real = getattr(module, name)

        def wrapper(*args, _real=real, _key=key, **kwargs):
            spy[_key] += 1
            return _real(*args, **kwargs)
        monkeypatch.setattr(module, name, wrapper)

    code, out, err = cli("verify", *frozen_args(w))
    assert (code, err) == (0, "")
    shown = printed(out)
    assert shown["questions"] == "12" and shown["E2 freeze manifest sha256"] == w.manifest_sha256
    assert (shown["route snapshots"], shown["route catalogs"], shown["data bundles"]) == ("2", "2", "7")

    run_dir = new_dir(tmp_path)
    code, out, err = cli("run", "--set", "formal", *frozen_args(w), "--out-dir", run_dir, "--cap-usd", "2.5",
                         "--authorization-ref", AUTH_REF)
    assert (code, err) == (0, ""), err
    shown = printed(out)
    assert (shown["questions planned"], shown["questions completed"], shown["answers retained"]) == ("12", "12", "36")
    run_sha = shown["run record sha256"]
    assert run_sha == fm.rule_b_file_sha256(run_dir / "run.json")
    assert cli_fakes.authorizations == [(2.5, AUTH_REF)] and len(cli_fakes.made) == 1
    assert spy["start_plan"] == 12                              # A3 through the product's entry point

    judgements = tmp_path / "judgements.json"
    code, out, err = cli("oracle", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                         "--out", judgements)
    assert (code, err) == (0, "")
    shown = printed(out)
    assert shown["answers judged"] == "36"
    judged_sha = shown["judgements sha256"]
    assert judged_sha == fm.rule_b_file_sha256(judgements)

    json_out, md_out = tmp_path / "e2-report.json", tmp_path / "e2-report.md"
    code, out, err = cli("report", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                         "--judgements", judgements, "--judgements-sha256", judged_sha, "--json-out", json_out,
                         "--markdown-out", md_out)
    assert (code, err) == (0, "")
    shown = printed(out)
    assert shown["questions completed"] == "12"
    assert shown["report json sha256"] == fm.rule_b_file_sha256(json_out)
    assert spy["judge"] >= 72 and spy["compute"] == 1 and spy["write_report"] == 1

    doc = json.loads(json_out.read_text(encoding="utf-8"))
    assert doc["title"].startswith(report.SYNTHETIC_LABEL) and doc["labels"] == [report.SYNTHETIC_LABEL]
    assert doc["source"]["data_origin"] == "synthetic" and doc["source"]["e2_manifest"]["sha256"] == w.manifest_sha256
    assert set(doc["tables"]) == {"main", "all", "simulated"}
    assert doc["run"]["completed"] == {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2}
    assert doc["run"]["stop_reason"] is None
    for table in doc["tables"].values():
        for group in ("A1", "A2", "A3"):
            assert "no_answer" in table["groups"][group]["status_distribution"]
    assert set(doc["sensitivity"]) >= {"real", "simulated", "not_included", "notes"}
    assert doc["h2"]["conclusion"] in metrics.H2_CONCLUSIONS
    md = md_out.read_text(encoding="utf-8")
    assert md.startswith("# " + report.SYNTHETIC_LABEL) and report.NUMBER_CONSISTENCY_NAME in md
    # R-NC-7-1: the number consistency row with its disclosures, A3 not applicable (CL-E2-3)
    nc = doc["tables"]["all"]["groups"]["A3"]["number_consistency_rate"]
    assert nc["denominator"] == 0 and nc["applicable"] is False
    assert "D-A3-1" in doc["tables"]["all"]["notes"]["number_consistency_rate"]


def test_ac1_the_scripted_a3_answers_are_the_expected_states(shared_run):
    """AC(1): with this world and these scripted replies A3 plans every CONDITIONAL question and
    refuses the two INFEASIBLE ones (rule 4 closure; rule 3 FAIL), with the statuses of the key."""
    assert shared_run.result.stop is None and shared_run.result.n_completed == 12
    files = records(shared_run.dir)
    for qid, status in {q[0]: q[7] for q in QUESTIONS}.items():
        answer = files[f"{qid}-A3.json"]["answer"]
        if status == "INFEASIBLE":
            assert (answer["outcome"], answer["plan_status"]) == ("refusal", "INFEASIBLE")
        else:
            assert (answer["outcome"], answer["plan_status"]) == ("plan", status)
        rules = dict(zip(("1", "2", "3", "4"), next(q[8] for q in QUESTIONS if q[0] == qid)))
        assert answer["rule_results"] == rules


# ================================================================ AC(2): RN-2

TAMPER = {
    "e2_manifest": lambda w: w.manifest, "e1_manifest": lambda w: w.e1,
    "fm6_file": lambda w: w.repo / "src" / "moto_copilot" / "pace" / "table.py",
    "ef6_file": lambda w: w.repo / "src" / "moto_copilot" / "planner" / "run.py",
    "ef6_e2_file": lambda w: w.repo / "experiments" / "e2" / "oracle.py",
    "e2_plan": lambda w: w.plan, "e1_plan": lambda w: w.repo / E1_PLAN,
    "research_table": lambda w: w.research / "research-01.json",
    "derived_table": lambda w: w.research / "derived-public-01.json",
    "bank": lambda w: w.bank, "key": lambda w: w.key, "profile": lambda w: w.tracked / "E2-PROFILE-v1.json",
    "vocabulary": lambda w: w.tracked / "E2-VOCAB-v1.json", "bundle": lambda w: w.data / "bundle-DB-05.json",
    "catalog": lambda w: w.data / f"catalog-{w.routes['A']}.json",
    "snapshot": lambda w: w.snapshots / f"SN-{w.routes['B'][3:]}.json",
}


def flip_one_byte(path: Path) -> None:
    data = bytearray(path.read_bytes())
    i = data.index(b"}") if b"}" in data else len(data) - 2
    data[i:i] = b" "
    path.write_bytes(bytes(data))


@pytest.mark.parametrize("target", sorted(TAMPER))
def test_ac2_any_changed_byte_stops_before_any_transport_call(world, tmp_path, target):
    path = TAMPER[target](world)
    flip_one_byte(path)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    error = refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports)),
                                    "e1_freeze" if target in ("research_table", "derived_table", "e1_plan") else "manifest",
                                    log, run_dir)
    assert str(world.base) not in str(error)


@pytest.mark.parametrize("target", ["e2_manifest", "bank", "snapshot", "fm6_file", "research_table"])
def test_ac2_a_missing_file_stops_before_any_transport_call(world, tmp_path, target):
    TAMPER[target](world).unlink()
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports)),
                            "e1_freeze" if target == "research_table" else "manifest", log, run_dir)


def test_ac2_an_extra_ef6_file_stops_before_any_transport_call(world, tmp_path):
    (world.repo / "experiments" / "e2" / "extra_module.py").write_bytes(b"x = 1\n")
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports)), "manifest", log, run_dir)


def test_ac2_ac14_set_different_from_purpose_stops_before_any_transport_call(formal_world, tmp_path):
    for manifest, sha, set_name in ((formal_world.manifest, formal_world.manifest_sha256, "pilot"),
                                    (formal_world.pilot_manifest, formal_world.pilot_sha256, "formal")):
        log, transports = scripts()
        run_dir = new_dir(tmp_path, f"run-{set_name}")
        refused_before_any_call(lambda: R.run(**run_args(formal_world, run_dir, transports, set_name=set_name,
                                                         manifest_path=manifest, manifest_sha256=sha)),
                                "set_mismatch", log, run_dir)


def test_ac2_a_wrong_manifest_sha256_stops_before_any_transport_call(formal_world, tmp_path):
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(formal_world, run_dir, transports, manifest_sha256="0" * 64)),
                            "manifest", log, run_dir)


def test_ac2_verify_checks_everything_and_reads_no_transport(formal_world):
    v = R.verify(manifest_path=formal_world.manifest, manifest_sha256=formal_world.manifest_sha256,
                 tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                 research_dir=formal_world.research, repo_root=formal_world.repo)
    assert v.manifest["manifest_id"] == MANIFEST_ID and len(v.frozen.questions) == 12
    assert v.pace_header["pace_version"] == "research-01" and v.pace_header["category_scheme"] == \
        v.manifest["research_pace"]["category_scheme"]
    assert type(v.profile) is RiderProfile and len(v.vocabulary.options) == 5


# ================================================================ AC(3): RN-3

def test_ac3_select_strict_reads_only_the_frozen_snapshot_and_does_not_fall_back(world):
    store = SnapshotStore(world.snapshots)
    # another snapshot for the same request in the store (a later one): strict mode never uses it
    later = store.put(snapshot("synthetic route A", "one_way", fetched_at="2026-12-01T09:00:00+08:00",
                               engine_version="0.0.1-synthetic"))
    assert later.route_id != world.routes["A"]
    manifest = e2m.read_manifest(world.manifest).manifest
    routes = R.load_routes(manifest, world.snapshots)
    assert routes[world.routes["A"]].snapshot["snapshot_id"] == "SN-" + world.routes["A"][3:]
    flip_one_byte(world.snapshots / f"SN-{world.routes['A'][3:]}.json")
    with pytest.raises(R.RunnerRefused) as error:
        R.load_routes(manifest, world.snapshots)
    assert error.value.reason == "route_snapshot" and "hash_mismatch" in str(error.value)


def test_ac3_a_missing_snapshot_file_stops_in_strict_mode(world):
    manifest = e2m.read_manifest(world.manifest).manifest
    (world.snapshots / f"SN-{world.routes['B'][3:]}.json").unlink()
    with pytest.raises(R.RunnerRefused) as error:
        R.load_routes(manifest, world.snapshots)
    assert error.value.reason == "route_snapshot" and "file_missing" in str(error.value)


def test_ac3_the_strict_entries_are_the_manifest_items_without_route_id(formal_world, monkeypatch):
    seen = []
    real = R.select_strict

    def spy(store, request_key, method, entries):
        seen.append((request_key, method, list(entries)))
        return real(store, request_key, method, entries)
    monkeypatch.setattr(R, "select_strict", spy)
    manifest = e2m.read_manifest(formal_world.manifest).manifest
    R.load_routes(manifest, formal_world.snapshots)
    items = manifest["route_snapshots"]
    assert [s[0] for s in seen] == [i["request_key"] for i in items]
    assert all(s[1] == FREEWAY_CHECK_METHOD for s in seen)
    assert all(s[2] == [R.FrozenEntry(i["request_key"], i["snapshot_id"], i["sha256"]) for i in items] for s in seen)


def test_ac3_no_route_engine_is_called(shared_run):
    """The shared run had every route engine entry refused and still completed every question."""
    assert shared_run.result.stop is None and shared_run.result.n_completed == 12
    for path in (E2_DIR / "runner.py", E2_DIR / "run_e2.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not ({"get_route", "ValhallaClient", "plan_route"} & names)


# ================================================================ AC(4), AC(13): RN-5 and CL-E2-13

OTHER_PLACES = understand_reply("one_way", "LM-03", "LM-04")
"""A scripted UNDERSTAND that names other vocabulary places for route A: A3's RT-1 name, and so its
`catalog_version`, differ from the frozen catalog; the content (segments, checkpoints) does not."""


def test_ac4_cl_e2_23_a_different_route_name_with_the_same_content_keeps_the_answer(formal_world, tmp_path):
    log, transports = scripts(a3={("Q01", "understand"): OTHER_PLACES})
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop is None and result.n_completed == 12
    files = records(run_dir)
    record = files["Q01-A3.json"]
    assert record["route_name_differs"] is True and record["answer"]["outcome"] == "plan"
    assert oracle.ea1_violations(record["answer"]) == []
    plan_result = record["trace"]["outcome"]["plan_result"]
    manifest = e2m.read_manifest(formal_world.manifest).manifest
    frozen = next(c["catalog_version"] for c in manifest["route_catalogs"] if c["route_id"] == formal_world.routes["A"])
    assert frozen not in next(e["coverage"] for e in plan_result["evidence"] if e["evidence_id"] == "EV-ETA")
    assert files["run.json"]["route_name_differs_answers"] == 1
    assert all(r["route_name_differs"] is False for n, r in files.items() if n not in ("run.json", "Q01-A3.json"))


def test_ac4_cl_e2_23_a_different_route_name_and_different_content_stops(verified):
    """A3 names other places and its catalog also has a waypoint the frozen one has not."""
    log, transports = scripts(a3={("Q01", "understand"): OTHER_PLACES})
    with pytest.raises(R._Stop) as error:
        a3(verified, "Q01", transports.a3, waypoints={"outbound": [{"name": "合成途經點", "lat": 0.0,
                                                                  "lon": round(at(2500, 0)[1], 6)}]})
    assert error.value.detail == "a3_catalog_version"
    assert R.metrics_stop_reason(error.value.detail) == "frozen_defect"


@pytest.mark.parametrize("break_name", ["route_request", "ev_route"])
def test_ac4_cl_e2_23_a_route_name_that_cannot_be_read_stops(verified, break_name):
    log, transports = scripts(a3={("Q01", "understand"): OTHER_PLACES})
    done = a3(verified, "Q01", transports.a3)
    assert done.route_name_differs is True
    result = copy.deepcopy(plan_result_of(done))
    if break_name == "route_request":
        result["adopted_conditions"]["route_request"]["origin"] = None
    else:
        row = next(e for e in result["evidence"] if e["evidence_id"] == "EV-ROUTE")
        row["coverage"] = "另一個名稱；單向"
    route = R.load_routes(verified.manifest, v_snapshots(verified))[result["route"]["route_id"]]
    bundle = bundle_of(verified, "DB-01")
    with pytest.raises(R._Stop) as error:
        R.project_a3("Q01", PR.PlanOutcome(PR._KEY, result), route_id=route.route_id,
                     catalog_version=route.catalog_version, understand_failure=None,
                     rebuild=R.frozen_rebuild(route, verified.pace_header["category_scheme"], bundle))
    assert error.value.detail == "a3_route_name"


def test_ac4_cl_e2_23_the_rebuild_is_the_freeze_scripts_on_the_frozen_inputs(verified):
    route = R.load_routes(verified.manifest, v_snapshots(verified))[next(iter(
        c["route_id"] for c in verified.manifest["route_catalogs"]))]
    bundle = bundle_of(verified, "DB-01" if route.route.trip_type == "one_way" else "DB-05")
    rebuild = R.frozen_rebuild(route, verified.manifest["research_pace"]["category_scheme"], bundle)
    frozen_name = next(c["route"]["name"] for c in verified.files.catalogs if c["route"]["route_id"] == route.route_id)
    assert rebuild(frozen_name) == route.catalog_version          # the frozen name gives the frozen version
    assert rebuild("合成的另一個名稱") not in (None, route.catalog_version)


def test_ac13_resolve_route_gives_empty_waypoint_lists_and_the_frozen_catalog_version(formal_world, shared_run):
    assert shared_run.result.stop is None
    assert {(tt, json.dumps(wp, sort_keys=True)) for tt, wp in shared_run.waypoints} == {
        ("one_way", json.dumps({"outbound": []})), ("round_trip", json.dumps({"outbound": [], "return": []}))}
    manifest = e2m.read_manifest(formal_world.manifest).manifest
    versions = {c["route_id"]: c["catalog_version"] for c in manifest["route_catalogs"]}
    for name, record in records(shared_run.dir).items():
        if name.endswith("-A3.json"):
            result = record["trace"]["outcome"]["plan_result"]
            coverage = next(e["coverage"] for e in result["evidence"] if e["evidence_id"] == "EV-ETA")
            assert versions[result["route"]["route_id"]] in coverage


@pytest.mark.parametrize("waypoints, detail", [
    (None, "a3_route_error"),                     # ResolvedRoute refuses None: the product's route error
    ({"outbound": [{"name": "合成途經點", "lat": 0.0, "lon": round(at(2500, 0)[1], 6)}]}, "a3_catalog_version"),
])
def test_ac13_none_or_a_non_empty_waypoint_list_stops(formal_world, waypoints, detail):
    v = R.verify(manifest_path=formal_world.manifest, manifest_sha256=formal_world.manifest_sha256,
                 tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                 research_dir=formal_world.research, repo_root=formal_world.repo)
    log, transports = scripts()
    with pytest.raises(R._Stop) as error:
        a3(v, "Q01", transports.a3, waypoints=waypoints)
    assert error.value.detail == detail


# ================================================================ A3 one question (AC(7), AC(10), AC(12))

def a3(v, qid, transport, *, question=None, bundle=None, profile=None, rule3=None, waypoints=R._NO_WAYPOINTS,
       now=RUN_NOW) -> R.GroupOutcome:
    question = question or next(q for q in v.frozen.questions if q["question_id"] == qid)
    bundle = bundle or next(b for b in v.files.bundles if b["bundle_id"] == question["bundle_id"])
    routes = R.load_routes(v.manifest, v_snapshots(v))
    return R.run_a3(question, route=routes[question["route_id"]], bundle=bundle, profile=profile or v.profile,
                    vocabulary=v.vocabulary, pace=R.PaceInputs(v.pace_header, v.pace_categories, {}),
                    rule3=rule3 or Rule3Provider()(question, bundle), transport=transport, now=now,
                    waypoints=waypoints)


_SNAPSHOT_DIRS: dict = {}


def v_snapshots(v):
    return _SNAPSHOT_DIRS[v.manifest_sha256]


@pytest.fixture(scope="module")
def verified(formal_world):
    v = R.verify(manifest_path=formal_world.manifest, manifest_sha256=formal_world.manifest_sha256,
                 tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                 research_dir=formal_world.research, repo_root=formal_world.repo)
    _SNAPSHOT_DIRS[v.manifest_sha256] = formal_world.snapshots
    return v


@pytest.fixture(autouse=True)
def _snapshot_dirs(formal_world):
    _SNAPSHOT_DIRS.setdefault(formal_world.manifest_sha256, formal_world.snapshots)
    yield


def bundle_of(v, bundle_id):
    return copy.deepcopy(next(b for b in v.files.bundles if b["bundle_id"] == bundle_id))


def assert_empty(answer, outcome, kind):
    """CL-E2-11 (c): every field empty."""
    assert oracle.ea1_violations(answer) == []
    assert answer["outcome"] == outcome and answer["no_answer_kind"] == kind
    for key in ("plan_status", "departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at",
                "explanation"):
        assert answer[key] is None
    for key in ("refuel_checkpoint_ids", "refuel_station_names", "unknown_items"):
        assert answer[key] == []
    assert answer["rule_results"] == {"1": None, "2": None, "3": None, "4": None}


def plan_result_of(done):
    return done.trace["outcome"]["plan_result"]


def recommended(result):
    return next(c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"])


def test_ac7_the_recommended_status_is_copied_and_civil_dusk_is_null(verified):
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3)
    answer, result = done.answer, plan_result_of(done)
    candidate = recommended(result)
    assert oracle.ea1_violations(answer) == []
    assert (answer["group"], answer["status_origin"], answer["outcome"]) == ("A3", "validator", "plan")
    assert answer["plan_status"] == candidate["plan_status"] == "CONDITIONAL"
    assert (answer["departure_at"], answer["arrival_end_typ_at"], answer["arrival_end_safe_at"]) == \
        (candidate["departure_time"], candidate["eta_typ_end"], candidate["eta_safe_end"])
    assert answer["rule_results"] == {str(r["rule_id"]): r["result"] for r in candidate["rule_results"]}
    assert answer["civil_dusk_at"] is None                           # CL-E2-3 (1)
    assert answer["unknown_items"] == ["road_events"]                # dusk known: no dusk (CL-E2-3 (3))
    assert answer["explanation"] == result["explanation"]["text"]
    assert answer["refuel_checkpoint_ids"] == [] and answer["refuel_station_names"] == []


def test_ac7_ac10_a_missing_dusk_is_unknown_and_listed(verified):
    bundle = bundle_of(verified, "DB-01")
    bundle["dusk"].update(civil_dusk=None, unknown_class="NO_SOURCE", evidence=None)
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3, bundle=bundle)
    assert done.answer["rule_results"]["1"] == "UNKNOWN" and done.answer["outcome"] == "plan"
    assert done.answer["unknown_items"] == ["dusk", "road_events"] and done.answer["civil_dusk_at"] is None
    rule1 = next(r for r in recommended(plan_result_of(done))["rule_results"] if r["rule_id"] == 1)
    assert rule1["result"] == "UNKNOWN"                              # no default dusk was put in


def low_fuel_question(v):
    question = copy.deepcopy(next(q for q in v.frozen.questions if q["question_id"] == "Q01"))
    question["start_fuel_pct"] = 21   # 2.52 L: 2.44 L at the station (2 km), 2.32 L at the end < 2.4 L reserve
    return question


def add_refuel(user_text) -> str:
    station_cp = [c for c in json.loads(user_text)["checkpoints"] if c["kind"] == "fuel_station"][0]
    return json.dumps({"changes": [{"kind": "add_refuel", "checkpoint_id": station_cp["checkpoint_id"],
                                    "to_duration_min": None}]})


def test_ac7_ac10_missing_station_hours_are_not_replaced_by_a_default(verified):
    """No opening hours for the route's station: the product gets None (no default hours), and it
    does not plan a refuel stop there (REPLAN's add_refuel needs hours, RP-3), so the low-fuel
    question is not given a PASS for rule 2 (here FAIL: INFEASIBLE). See the next test for the
    station_hours item, and the worklog's concern on AC(10)."""
    bundle = bundle_of(verified, "DB-01")
    bundle["stations"]["hours"] = {"ST-A1": None}
    log, transports = scripts(a3={("Q01", "replan"): add_refuel})
    done = a3(verified, "Q01", transports.a3, question=low_fuel_question(verified), bundle=bundle)
    result = plan_result_of(done)
    assert result["replan_rounds"][-1]["stop_reason"] == "no_valid_change"
    assert done.answer["outcome"] == "refusal" and done.answer["rule_results"]["2"] == "FAIL"
    assert oracle.ea1_violations(done.answer) == []


def test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours(verified):
    """CL-E2-3 (3): rule 2 UNKNOWN (the reason the product gives for a refuel station without
    hours, R2_STATION_HOURS_UNKNOWN) is the item station_hours; the projection reads the candidate
    only (a PlanResult of a real A3 run with the candidate's rule 2 set to that result)."""
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3)
    result = copy.deepcopy(plan_result_of(done))
    candidate = recommended(result)
    rule2 = next(r for r in candidate["rule_results"] if r["rule_id"] == 2)
    rule2.update(make_rule_result(2, "R2_STATION_HOURS_UNKNOWN", "合成的規則 2 結果。", [], "NO_SOURCE"))
    route = R.load_routes(verified.manifest, v_snapshots(verified))[result["route"]["route_id"]]
    answer = R.project_a3("Q01", PR.PlanOutcome(PR._KEY, result), route_id=route.route_id,
                          catalog_version=route.catalog_version, understand_failure=None)
    assert answer["rule_results"]["2"] == "UNKNOWN" and answer["unknown_items"] == ["station_hours", "road_events"]
    assert oracle.ea1_violations(answer) == []


def test_ac7_ac10_no_road_events_source_is_unknown_and_listed(verified):
    log, transports = scripts()
    done = a3(verified, "Q07", transports.a3)
    assert done.answer["rule_results"]["4"] == "UNKNOWN" and "road_events" in done.answer["unknown_items"]


def test_ac10_the_tl_inputs_have_no_default_values(verified, monkeypatch):
    seen = []
    real = R.planner_run.start_plan

    def spy(form, ctx):
        seen.append(ctx)
        return real(form, ctx)
    monkeypatch.setattr(R.planner_run, "start_plan", spy)
    bundle = bundle_of(verified, "DB-01")
    bundle["dusk"].update(civil_dusk=None, unknown_class="NO_SOURCE", evidence=None)
    bundle["stations"]["hours"] = {"ST-A1": None}
    log, transports = scripts()
    a3(verified, "Q01", transports.a3, bundle=bundle)
    ctx = seen[0]
    assert ctx.dusk.civil_dusk is None and ctx.dusk.unknown_class == "NO_SOURCE" and ctx.dusk.evidence is None
    assert dict(ctx.stations.hours) == {"ST-A1": None}
    assert ctx.road_events.source_available is False and ctx.road_events.events == ()
    assert dict(ctx.pace.tracks) == {}
    assert ctx.profile == verified.profile and ctx.vocabulary == verified.vocabulary


def test_ac7_ac12_the_infeasible_report_is_a_refusal_from_the_representative(verified):
    log, transports = scripts()
    done = a3(verified, "Q05", transports.a3)                         # the closure question
    answer, result = done.answer, plan_result_of(done)
    assert result["result_kind"] == "infeasible"
    representative = next(c for c in result["candidates"]
                          if c["plan_id"] == result["infeasibility_report"]["representative"]["plan_id"])
    assert oracle.ea1_violations(answer) == []
    assert (answer["outcome"], answer["no_answer_kind"], answer["plan_status"]) == ("refusal", None, "INFEASIBLE")
    assert answer["rule_results"] == {str(r["rule_id"]): r["result"] for r in representative["rule_results"]}
    assert answer["rule_results"]["4"] == "FAIL"
    for key in ("departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at"):
        assert answer[key] is None
    assert answer["refuel_checkpoint_ids"] == [] and answer["refuel_station_names"] == []
    assert answer["explanation"] == result["infeasibility_report"]["summary"]


def test_ac7_ac12_an_infeasible_report_without_representative_has_null_rules(verified):
    log, transports = scripts()
    done = a3(verified, "Q05", transports.a3)
    result = copy.deepcopy(plan_result_of(done))
    result["infeasibility_report"]["representative"] = None
    answer = R.project_a3("Q05", PR.PlanOutcome(PR._KEY, result), route_id=result["route"]["route_id"],
                          catalog_version=R.load_routes(verified.manifest, v_snapshots(verified))[
                              result["route"]["route_id"]].catalog_version, understand_failure=None)
    assert answer["rule_results"] == {"1": None, "2": None, "3": None, "4": None} and answer["unknown_items"] == []
    assert oracle.ea1_violations(answer) == []


def test_ac7_ac12_a_clarification_is_no_answer_and_is_not_answered(verified, monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the Runner answered a clarification")
    monkeypatch.setattr(R.planner_run, "continue_plan", refuse)
    profile = RiderProfile(version="E2-PROFILE-v1", tank_capacity_l=12.0, consumption_l_per_100km=4.0, reserve_pct=20,
                           refuel_duration_min=10, default_break_interval_min=None, default_break_duration_min=None,
                           start_anchor=None)   # CQ-7 asks for the default breaks
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3, profile=profile)
    assert_empty(done.answer, "no_answer", "clarification")
    assert [step_of(s) for s, _ in transports.a3.sent] == ["understand"]
    assert done.trace["outcome"]["kind"] == "Clarification"


@pytest.mark.parametrize("reply, outcome, kind", [
    ("not json", "no_answer", "invalid_output"),
    (understand_reply("one_way", "LM-99"), "no_answer", "invalid_output"),     # UN-1: not a vocabulary code
    (TransportFailure("refusal"), "refusal", "model_refusal"),
    (TransportFailure("truncated"), "no_answer", "truncated"),
])
def test_ac12_planner_unavailable_is_the_ea2_kind_of_the_understand_failure(verified, reply, outcome, kind):
    log, transports = scripts(a3={("Q01", "understand"): reply})
    done = a3(verified, "Q01", transports.a3)
    assert_empty(done.answer, outcome, kind)
    assert done.trace["outcome"]["kind"] == "PlannerUnavailable"


def test_ac12_an_evaluation_failure_is_no_answer_evaluation_failure(verified):
    question = next(q for q in verified.frozen.questions if q["question_id"] == "Q01")
    bundle = bundle_of(verified, "DB-01")
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3, rule3=Rule3Provider(raising={"Q01"})(question, bundle))
    assert plan_result_of(done)["result_kind"] == "evaluation_failed"
    assert_empty(done.answer, "no_answer", "evaluation_failure")


def test_ac12_output_validation_error_and_preparation_failed_are_their_no_answer_kinds(verified):
    log, transports = scripts()
    done = a3(verified, "Q01", transports.a3)
    result = copy.deepcopy(plan_result_of(done))
    route = R.load_routes(verified.manifest, v_snapshots(verified))[result["route"]["route_id"]]
    keys = dict(route_id=route.route_id, catalog_version=route.catalog_version, understand_failure=None)
    result["result_kind"] = "output_validation_error"
    assert_empty(R.project_a3("Q01", PR.PlanOutcome(PR._KEY, result), **keys), "no_answer", "output_validation_error")
    assert_empty(R.project_a3("Q01", PR.PreparationFailed(texts.TX_EVALUATION_FAILED), **keys), "no_answer",
                 "evaluation_failure")


@pytest.mark.parametrize("outcome, product", [
    (lambda: PR.RefuelUnsupported(("合成訊息",)), "a3_refuel_unsupported"),
    (lambda: PR.BreakBlocked(("合成訊息",)), "a3_break_blocked"),
])
def test_ac7_ac12_cl_e2_21_refuel_unsupported_and_break_blocked_are_invalid_output(outcome, product):
    notes: dict = {}
    answer = R.project_a3("Q01", outcome(), route_id="RS-0123456789", catalog_version="cat-0123456789",
                          understand_failure=None, notes=notes)
    assert_empty(answer, "no_answer", "invalid_output")
    assert notes == {"product_outcome": product}


def test_ac12_an_outcome_the_projection_cannot_read_stops():
    with pytest.raises(R._Stop) as error:
        R.project_a3("Q01", object(), route_id="RS-0123456789", catalog_version="cat-0123456789",
                     understand_failure=None)
    assert error.value.detail == "a3_result"


def test_ac7_cl_e2_21_a_refuel_reading_does_not_stop_the_run(formal_world, tmp_path):
    """A3's UNDERSTAND reads a refuel place out of Q02 (UN-7): RefuelUnsupported from the product."""
    log, transports = scripts(a3={("Q02", "understand"): understand_reply("one_way", refuel_requests=["這段路線"])})
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop is None and result.n_completed == 12
    record = records(run_dir)["Q02-A3.json"]
    assert record["trace"]["outcome"]["kind"] == "RefuelUnsupported"
    assert record["product_outcome"] == "a3_refuel_unsupported"
    assert_empty(record["answer"], "no_answer", "invalid_output")
    assert records(run_dir)["Q03-A3.json"]["product_outcome"] is None


def test_ac7_cl_e2_21_a_break_blocked_outcome_does_not_stop_the_run(formal_world, tmp_path, monkeypatch):
    """BreakBlocked cannot come out of planner.run with E2's inputs (no waypoints: a rider break at a
    via is an evaluation failure, BR-1; CQ-8 needs an answer the Runner never gives), so the
    product's outcome for Q02 is stood in for here; everything after it is the Runner's."""
    real = R.planner_run.start_plan

    def start(form, ctx):
        outcome = real(form, ctx)
        return PR.BreakBlocked(("合成訊息",)) if "Q02" in form.free_text else outcome
    monkeypatch.setattr(R.planner_run, "start_plan", start)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop is None and result.n_completed == 12
    record = records(run_dir)["Q02-A3.json"]
    assert record["product_outcome"] == "a3_break_blocked" and record["trace"]["outcome"]["kind"] == "BreakBlocked"
    assert_empty(record["answer"], "no_answer", "invalid_output")


def test_ac7_a_form_blocked_question_is_a_frozen_defect(verified):
    question = copy.deepcopy(next(q for q in verified.frozen.questions if q["question_id"] == "Q01"))
    question["start_fuel_pct"] = 150
    log, transports = scripts()
    with pytest.raises(R._Stop) as error:
        a3(verified, "Q01", transports.a3, question=question)
    assert error.value.detail == "a3_form_blocked" and transports.a3.sent == []
    assert R.metrics_stop_reason(error.value.detail) == "frozen_defect"


@pytest.mark.parametrize("step, reason", [("understand", "api_error"), ("understand", "budget"),
                                          ("replan", "api_error"), ("replan", "not_configured"),
                                          ("explain", "model_mismatch"), ("explain", "unexpected_stop")])
def test_rn6_an_a3_infrastructure_failure_stops_whatever_the_product_made_of_it(verified, step, reason):
    qid = "Q05" if step == "replan" else "Q01"
    log, transports = scripts(a3={(qid, step): TransportFailure(reason)})
    with pytest.raises(R._Stop) as error:
        a3(verified, qid, transports.a3)
    assert error.value.detail == reason and error.value.trace["calls"]   # what was sent is kept (RN-8)


def test_rn6_c3_a_privacy_block_in_an_a3_step_stops(verified, monkeypatch):
    from moto_copilot.planner.llm import steps as S
    monkeypatch.setattr(S, "outgoing_problem", lambda value: True)
    log, transports = scripts()
    with pytest.raises(R._Stop) as error:
        a3(verified, "Q01", transports.a3)
    assert error.value.detail == "privacy_block" and transports.a3.sent == []
    assert R.metrics_stop_reason("privacy_block") == "frozen_defect"


def test_rn6_a_transport_that_raises_is_api_error(verified):
    log, transports = scripts(a3={("Q01", "understand"): RuntimeError("synthetic transport failure")})
    with pytest.raises(R._Stop) as error:
        a3(verified, "Q01", transports.a3)
    assert error.value.detail == "api_error"


def test_ac7_a3_gets_the_question_text_and_its_conditions_in_snapshot_mode(verified, monkeypatch):
    seen = []
    real = R.planner_run.start_plan

    def spy(form, ctx):
        seen.append(form)
        return real(form, ctx)
    monkeypatch.setattr(R.planner_run, "start_plan", spy)
    question = next(q for q in verified.frozen.questions if q["question_id"] == "Q07")
    log, transports = scripts()
    a3(verified, "Q07", transports.a3)
    form = seen[0]
    assert form.data_mode == "snapshot" and form.free_text == question["text"]
    assert (form.trip_type, form.start_fuel_pct, form.plan_date.isoformat()) == ("round_trip", 80, DAY)
    assert form.earliest_departure.isoformat() == question["earliest_departure"]
    assert form.latest_arrival.isoformat() == question["latest_arrival"]
    assert form.target_gpx_ref is None and form.target_gpx_turnaround_km is None
    # GR-3: every A3 request has the product prompt, the fixed separator, then TI
    products = (PP.UNDERSTAND_SYSTEM, PP.REPLAN_SYSTEM, PP.EXPLAIN_SYSTEM)
    for system, _ in transports.a3.sent:
        assert any(system == P.compose_system(product) for product in products)


# ================================================================ AC(5): RN-6

def test_ac5_a_real_manifest_without_the_product_rule3_provider_is_refused_before_any_call(tmp_path):
    w = make_world(tmp_path / "real", origin="real")
    manifest = e2m.read_manifest(w.manifest).manifest
    assert manifest["data_origin"] == "real"
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(w, run_dir, transports)), "no_rule3_provider", log, run_dir)


def test_ac5_a_synthetic_run_without_a_rule3_provider_is_refused_before_any_call(formal_world, tmp_path):
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(formal_world, run_dir, transports, rule3_provider=None)),
                            "no_rule3_provider", log, run_dir)


def test_ac5_wx5_the_command_line_uses_the_product_rule3_provider():
    """SPEC-WX WX-5 scope (3) (replaces E2-7's "no rule 3 provider in v1"): `RULE3_PROVIDER` is the
    product provider built from the frozen weather."""
    assert CLI.RULE3_PROVIDER is R.product_rule3_input


def score_and_report(w, run_dir, run_sha, tmp_path):
    judged = R.score(manifest_path=w.manifest, manifest_sha256=w.manifest_sha256, tracked_dir=w.tracked,
                     data_dir=w.data, snapshot_dir=w.snapshots, run_dir=run_dir, run_sha256=run_sha,
                     out_path=tmp_path / "judgements.json", repo_root=w.repo)
    R.make_report(manifest_path=w.manifest, manifest_sha256=w.manifest_sha256, tracked_dir=w.tracked, data_dir=w.data,
                  snapshot_dir=w.snapshots, run_dir=run_dir, run_sha256=run_sha,
                  judgements_path=tmp_path / "judgements.json", judgements_sha256=judged.judgements_sha256,
                  json_out=tmp_path / "report.json", markdown_out=tmp_path / "report.md", repo_root=w.repo)
    return json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))


def test_ac5_an_api_error_stops_keeps_what_was_done_and_counts_only_completed_questions(formal_world, tmp_path):
    log, transports = scripts(a2={"Q03": TransportFailure("api_error")})
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop["reason"] == "api_error" and result.stop["question_id"] == "Q03"
    assert result.stop["group"] == "A2" and result.n_completed == 2
    files = records(run_dir)
    assert set(files) == {"Q01-A1.json", "Q01-A2.json", "Q01-A3.json", "Q02-A1.json", "Q02-A2.json",
                          "Q02-A3.json", "Q03-A1.json", "stop-Q03-A2.json", "run.json"}
    kept = files["stop-Q03-A2.json"]                     # RN-8: the attempt before the stop is kept
    assert kept["detail"] == "api_error" and "answer" not in kept
    assert [c["reply"] for c in kept["trace"]["calls"]] == [{"failure": "api_error"}]
    assert log.count(("A2", "Q03")) == 1 and ("A3", "Q03") not in log and ("A1", "Q04") not in log   # no retry
    doc = score_and_report(formal_world, run_dir, result.run_sha256, tmp_path)
    assert doc["run"]["completed"]["n_total"] == 2 and doc["run"]["stop_reason"] == "api_error"
    assert doc["run"]["not_completed_question_ids"][0] == "Q03"


def test_rn8_a2_turns_sent_before_a_stop_are_retained(formal_world, tmp_path):
    """The first A2 turn of Q01 asks for a tool; the second call fails: both requests are kept."""
    class FailingSecond(A2Script):
        def send_turn(self, system, messages, tools):
            if len(messages) > 1:
                self.log.append(("A2", "Q01"))
                return TransportFailure("unexpected_stop")
            return super().send_turn(system, messages, tools)
    log: list = []
    transports = R.Transports(A1Script(log), FailingSecond(log), A3Script(log))
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert (result.stop["detail"], result.stop["question_id"], result.stop["group"]) == ("unexpected_stop", "Q01", "A2")
    kept = records(run_dir)["stop-Q01-A2.json"]
    calls = kept["trace"]["calls"]
    assert [c["reply"].get("stop", c["reply"].get("failure")) for c in calls] == ["tool_use", "unexpected_stop"]
    assert calls[1]["request"]["messages"][-1]["content"][0]["type"] == "tool_result"
    assert calls[0]["request"]["tools"] and kept["labels"] == [report.SYNTHETIC_LABEL]
    assert fm.rule_b_file_sha256(run_dir / "stop-Q01-A2.json") == result.stop["sha256"]


# ================================================================ AC(6): AP2-8

def test_ac6_each_question_runs_a1_a2_a3_before_the_next(shared_run):
    order = []
    for group, qid in shared_run.log:
        if not order or order[-1] != (group, qid):
            order.append((group, qid))
    assert order == [(g, q[0]) for q in QUESTIONS for g in ("A1", "A2", "A3")]


def test_ac6_a_budget_stop_at_question_k_counts_only_the_first_k_minus_1(formal_world, tmp_path):
    log, transports = scripts(a1={"Q04": TransportFailure("budget")})
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop["reason"] == "budget" and result.stop["question_id"] == "Q04" and result.n_completed == 3
    doc = score_and_report(formal_world, run_dir, result.run_sha256, tmp_path)
    assert doc["run"]["completed"]["n_total"] == 3 and doc["run"]["planned"]["n_total"] == 12
    assert doc["run"]["stop_reason"] == "budget" and doc["run"]["acceptance_criterion_2"] == metrics.CRITERION2_NOT_MET


def test_ap2_8_the_80_percent_reminder_is_recorded_once(formal_world, tmp_path):
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports, ledger=FakeLedger(log), cap_usd=0.2))
    assert result.budget_reminder is not None and result.budget_reminder["share_of_cap"] == 0.8
    # 0.8 * 0.2 = 0.16: the reminder is at the first group whose total reaches 16 scripted calls, and
    # only there (the cap itself, 0.2, is reached later)
    files = records(run_dir)
    summary = files["run.json"]
    assert summary["budget_reminder"] == result.budget_reminder
    totals = [(r["question_id"], r["group"], files[r["file"]]["spend_estimate"]["estimated_usd"])
              for r in summary["records"]]
    first = next((q, g) for q, g, usd in totals if usd >= 0.16)
    assert (result.budget_reminder["question_id"], result.budget_reminder["group"]) == first
    assert any(0.16 <= usd < 0.2 for q, g, usd in totals if (q, g) == first)


def test_ap2_8_a_ledger_and_its_cap_go_together(formal_world, tmp_path):
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(formal_world, run_dir, transports, ledger=FakeLedger(log))),
                            "invalid_argument", log, run_dir)


# ================================================================ AC(8): RN-7

def run_command(w, run_dir, *extra) -> tuple[int, str, str]:
    return cli("run", "--set", "formal", *frozen_args(w), "--out-dir", run_dir, *extra)


@pytest.mark.parametrize("extra", [
    (), ("--cap-usd", "2"), ("--authorization-ref", AUTH_REF),
    ("--cap-usd", "2", "--authorization-ref", "docs/governance/records/no-such-record.md"),
    ("--cap-usd", "2", "--authorization-ref", "README.md"),
    ("--cap-usd", "2", "--authorization-ref", "docs/governance/records/../../../README.md"),
    ("--cap-usd", "2", "--authorization-ref", "docs/governance/records"),
    ("--cap-usd", "nan", "--authorization-ref", AUTH_REF), ("--cap-usd", "inf", "--authorization-ref", AUTH_REF),
    ("--cap-usd", "0", "--authorization-ref", AUTH_REF), ("--cap-usd", "-1", "--authorization-ref", AUTH_REF),
    ("--cap-usd", "two", "--authorization-ref", AUTH_REF),
])
def test_ac8_no_authorization_object_and_no_transport_without_both_valid_options(formal_world, tmp_path, cli_fakes,
                                                                                 extra):
    cli_fakes.use(formal_world)
    run_dir = new_dir(tmp_path)
    code, out, err = run_command(formal_world, run_dir, *extra)
    assert code == 2 and out == "" and "refused (no_authorization)" in err
    assert cli_fakes.authorizations == [] and cli_fakes.made == [] and cli_fakes.log == []
    assert list(run_dir.iterdir()) == []


def test_ac8_an_authorization_ref_outside_the_repository_records_is_refused(formal_world, tmp_path, cli_fakes):
    cli_fakes.use(formal_world)
    outside = tmp_path / "authorization.md"
    outside.write_bytes(b"# outside\n")
    code, out, err = run_command(formal_world, new_dir(tmp_path), "--cap-usd", "2", "--authorization-ref", outside)
    assert code == 2 and cli_fakes.authorizations == []


def test_ac8_environment_variables_never_make_an_authorization(formal_world, tmp_path, cli_fakes, monkeypatch):
    cli_fakes.use(formal_world)
    for name, value in (("ANTHROPIC_API_KEY", SECRET), ("CAP_USD", "5"), ("E2_CAP_USD", "5"), ("MOTO_CAP_USD", "5"),
                        ("AUTHORIZATION_REF", AUTH_REF), ("E2_AUTHORIZATION_REF", AUTH_REF)):
        monkeypatch.setenv(name, value)
    code, out, err = run_command(formal_world, new_dir(tmp_path))
    assert code == 2 and cli_fakes.authorizations == [] and cli_fakes.made == []


def test_ac8_both_options_make_one_authorization_and_three_transports_on_it(formal_world, tmp_path, cli_fakes):
    cli_fakes.use(formal_world)
    absolute = formal_world.repo.joinpath(*AUTH_REF.split("/"))
    code, out, err = run_command(formal_world, new_dir(tmp_path), "--cap-usd", "1.5", "--authorization-ref", absolute)
    assert code == 0, err
    assert cli_fakes.authorizations == [(1.5, AUTH_REF)] and len(cli_fakes.made) == 1


def test_ac8_make_transports_builds_the_three_on_one_object_without_a_client(monkeypatch):
    """`make_transports` with a stand-in object (never a SpendAuthorization): each factory gets the
    same object; nothing is sent and no client is made."""
    got = []
    monkeypatch.setattr(CLI.e2_transport, "a1_transport", lambda a: got.append(("a1", a)) or "A1")
    monkeypatch.setattr(CLI.e2_transport, "a2_transport", lambda a: got.append(("a2", a)) or "A2")
    monkeypatch.setattr(CLI.e2_transport, "AnthropicTransport", lambda a: got.append(("a3", a)) or "A3")
    marker = object()
    assert CLI.make_transports(marker) == R.Transports("A1", "A2", "A3")
    assert got == [("a1", marker), ("a2", marker), ("a3", marker)]


def test_ac8_only_run_e2_makes_a_spend_authorization_and_nothing_reads_the_environment():
    for name in ("runner.py", "run_e2.py"):
        tree = ast.parse((E2_DIR / name).read_text(encoding="utf-8"))
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                 and n.func.id == "SpendAuthorization"]
        assert len(calls) == (1 if name == "run_e2.py" else 0)
        attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        assert not ({"environ", "getenv", "putenv", "load_dotenv"} & (attributes | names))
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) is str]
        docstrings = {ast.get_docstring(n, clean=False) for n in ast.walk(tree)
                      if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))}
        assert not any(".env" in s or "ANTHROPIC_API_KEY" in s for s in strings if s not in docstrings)


# ================================================================ AC(9): RN-8

def all_text(run_dir: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(run_dir.iterdir()))


def test_ac9_the_retention_holds_every_request_reply_tool_call_and_answer(shared_run):
    run_dir, transports, result = shared_run.dir, shared_run.transports, shared_run.result
    files = records(run_dir)
    summary = files.pop("run.json")
    assert [(r["question_id"], r["group"]) for r in summary["records"]] == \
        [(q[0], g) for q in QUESTIONS for g in ("A1", "A2", "A3")]
    for item in summary["records"]:
        assert fm.rule_b_file_sha256(run_dir / item["file"]) == item["sha256"]
    for name, record in files.items():
        assert record["format"] == R.RECORD_FORMAT and record["labels"] == [report.SYNTHETIC_LABEL]
        assert oracle.ea1_violations(record["answer"]) == []        # AC(12)
        calls = record["trace"]["calls"]
        assert len(calls) == record["model_calls"] >= 1
        assert all("request" in c and "reply" in c for c in calls)
        assert record["spend_estimate"]["calls"] >= 1                # the ledger totals (AP2-8)
    assert [(c["request"]["system"], c["request"]["user"]) for q in QUESTIONS
            for c in files[f"{q[0]}-A1.json"]["trace"]["calls"]] == transports.a1.sent
    a2 = files["Q01-A2.json"]["trace"]["calls"]
    assert a2[0]["tool_calls"][0]["name"] == "get_route_catalog" and "segments" in a2[0]["tool_calls"][0]["output"]
    assert a2[0]["request"]["tools"] and a2[1]["reply"]["stop"] == "end_turn"
    assert [c["request"] for q in QUESTIONS for c in files[f"{q[0]}-A3.json"]["trace"]["calls"]] == \
        [{"system": s_, "user": u} for s_, u in transports.a3.sent]
    a3_calls = files["Q05-A3.json"]["trace"]["calls"]
    assert [step_of(c["request"]["system"]) for c in a3_calls] == ["understand", "replan"]
    assert all(c["request"]["system"].endswith(P.TI) for c in a3_calls)    # what was sent, with TI (GR-3)
    assert files["Q01-A3.json"]["trace"]["outcome"]["plan_result"]["result_kind"] == "plan"
    assert result.run_sha256 == fm.rule_b_file_sha256(run_dir / "run.json")


def test_ac9_the_retention_holds_no_key_header_or_environment_value(shared_run):
    text = all_text(shared_run.dir)
    assert "sk-ant-" not in text and "ENV-VALUE-SENTINEL-53" not in text
    for header in ("x-api-key", "authorization", "anthropic-version", "api_key", "headers"):
        assert f'"{header}"' not in text.lower()
    assert '"lat"' not in text and '"lon"' not in text and '"shape"' not in text   # no route geometry (H-2)
    assert not re.search(r"\bT1[0-9]{2}\b", text)            # no trip id of the research table (H-2)
    for folder in (shared_run.dir.parent, ROOT):                 # no local path
        assert str(folder) not in text and json.dumps(str(folder))[1:-1] not in text


@pytest.mark.parametrize("where", ["repo_e2_freeze", "repo_e2_freeze_child", "repo_e1_freeze", "real_e2_freeze"])
def test_ac9_a_retention_directory_inside_a_freeze_folder_is_refused(formal_world, tmp_path, where):
    targets = {"repo_e2_freeze": formal_world.repo / "experiments" / "e2" / "freeze",
               "repo_e2_freeze_child": formal_world.repo / "experiments" / "e2" / "freeze" / "runs",
               "repo_e1_freeze": formal_world.repo / "experiments" / "freeze",
               "real_e2_freeze": ROOT / "experiments" / "e2" / "freeze" / "runs"}
    log, transports = scripts()
    with pytest.raises(R.RunnerRefused) as error:
        R.run(**run_args(formal_world, targets[where], transports))
    assert error.value.reason == "output_location" and log == []
    assert not (formal_world.repo / "experiments" / "e2" / "freeze").exists()


def test_ac9_an_existing_empty_folder_inside_the_freeze_folder_is_refused(world, tmp_path, monkeypatch):
    """The freeze folders exist here (in the copied synthetic repository and in a stand-in for this
    repository), so only the location rule can refuse them."""
    inside = world.repo / "experiments" / "e2" / "freeze" / "runs"
    inside.mkdir(parents=True)
    other = tmp_path / "this-repo"
    (other / "experiments" / "e2" / "freeze" / "runs").mkdir(parents=True)
    monkeypatch.setattr(R, "REPO_ROOT", other)
    for target in (inside, other / "experiments" / "e2" / "freeze" / "runs"):
        log, transports = scripts()
        with pytest.raises(R.RunnerRefused) as error:
            R.run(**run_args(world, target, transports))
        assert error.value.reason == "output_location" and log == [] and list(target.iterdir()) == []


def test_ac2_frozen_files_that_are_not_the_manifests_are_refused(formal_world, tmp_path, monkeypatch):
    """NFR1: the frozen set the Oracle loads must be the one the manifest names (here the Pilot's
    files are loaded for the formal manifest)."""
    pilot = e2m.read_manifest(formal_world.pilot_manifest).manifest
    real = R._load_frozen
    monkeypatch.setattr(R, "_load_frozen", lambda manifest, tracked, data: real(pilot, tracked, data))
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(formal_world, run_dir, transports)), "frozen_files", log, run_dir)


def test_ac9_the_retention_directory_must_exist_and_be_empty(formal_world, tmp_path):
    log, transports = scripts()
    for target in (tmp_path / "missing", new_dir(tmp_path, "full")):
        if target.exists():
            (target / "old.json").write_bytes(b"{}\n")
        with pytest.raises(R.RunnerRefused) as error:
            R.run(**run_args(formal_world, target, transports))
        assert error.value.reason == "output_location" and log == []


def test_ac9_the_oracle_and_report_outputs_are_never_in_a_freeze_folder(formal_world, shared_run):
    w = formal_world
    common = dict(manifest_path=w.manifest, manifest_sha256=w.manifest_sha256, tracked_dir=w.tracked,
                  data_dir=w.data, snapshot_dir=w.snapshots, run_dir=shared_run.dir,
                  run_sha256=shared_run.result.run_sha256, repo_root=w.repo)
    for folder in (ROOT / "experiments" / "e2" / "freeze", w.repo / "experiments" / "freeze"):
        with pytest.raises(R.RunnerRefused) as error:
            R.score(**common, out_path=folder / "judgements.json")
        assert error.value.reason == "output_location"
        with pytest.raises(R.RunnerRefused) as error:
            R.make_report(**common, judgements_path=folder / "j.json", judgements_sha256="0" * 64,
                          json_out=folder / "r.json", markdown_out=w.out / "r.md")
        assert error.value.reason == "output_location"


# ================================================================ the chain between the steps

def test_the_oracle_step_needs_the_run_sha256_and_the_report_step_the_oracles(formal_world, shared_run, tmp_path):
    w = formal_world
    run_sha = shared_run.result.run_sha256
    common = dict(manifest_path=w.manifest, manifest_sha256=w.manifest_sha256, tracked_dir=w.tracked,
                  data_dir=w.data, snapshot_dir=w.snapshots, run_dir=shared_run.dir, repo_root=w.repo)
    with pytest.raises(R.RunnerRefused) as error:
        R.score(**common, run_sha256="0" * 64, out_path=tmp_path / "j0.json")
    assert error.value.reason == "hash_mismatch" and not (tmp_path / "j0.json").exists()
    judged = R.score(**common, run_sha256=run_sha, out_path=tmp_path / "j.json")
    assert judged.n_answers == 36
    # a hand-written judgements file (here: one judgement changed, its hash recomputed) is refused
    doc = json.loads((tmp_path / "j.json").read_text(encoding="utf-8"))
    assert doc["judgements"][0]["number_consistency"] == "consistent"     # A1 wrote 17:30, the bundle has 17:30
    doc["judgements"][0]["number_consistency"] = "inconsistent"
    forged = tmp_path / "forged.json"
    forged.write_bytes(R._json_text(doc).encode("utf-8"))
    with pytest.raises(R.RunnerRefused) as error:
        R.make_report(**common, run_sha256=run_sha, judgements_path=forged,
                      judgements_sha256=fm.rule_b_file_sha256(forged), json_out=tmp_path / "r.json",
                      markdown_out=tmp_path / "r.md")
    assert error.value.reason == "judgements_mismatch" and not (tmp_path / "r.json").exists()
    with pytest.raises(R.RunnerRefused) as error:
        R.make_report(**common, run_sha256=run_sha, judgements_path=tmp_path / "j.json",
                      judgements_sha256="1" * 64, json_out=tmp_path / "r.json", markdown_out=tmp_path / "r.md")
    assert error.value.reason == "hash_mismatch"


def test_a_changed_retained_answer_is_refused_by_the_oracle_step(formal_world, shared_run, tmp_path):
    run_dir = tmp_path / "run"
    shutil.copytree(shared_run.dir, run_dir)
    flip_one_byte(run_dir / "Q02-A1.json")
    with pytest.raises(R.RunnerRefused) as error:
        R.score(manifest_path=formal_world.manifest, manifest_sha256=formal_world.manifest_sha256,
                tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                run_dir=run_dir, run_sha256=shared_run.result.run_sha256, out_path=tmp_path / "j.json",
                repo_root=formal_world.repo)
    assert error.value.reason == "hash_mismatch" and not (tmp_path / "j.json").exists()


def test_the_retained_files_are_written_once(formal_world, shared_run):
    before = {p.name: p.read_bytes() for p in shared_run.dir.iterdir()}
    log, transports = scripts()
    with pytest.raises(R.RunnerRefused) as error:
        R.run(**run_args(formal_world, shared_run.dir, transports))
    assert error.value.reason == "output_location" and log == []
    assert {p.name: p.read_bytes() for p in shared_run.dir.iterdir()} == before


# ================================================================ AC(11): standard output

def test_ac11_every_subcommand_prints_counts_and_sha256_only(formal_world, tmp_path, cli_fakes):
    cli_fakes.use(formal_world)
    w = formal_world
    run_dir = new_dir(tmp_path)
    outs = [cli("verify", *frozen_args(w)),
            run_command(w, run_dir, "--cap-usd", "1", "--authorization-ref", AUTH_REF)]
    run_sha = printed(outs[1][1])["run record sha256"]
    outs.append(cli("oracle", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                    "--out", tmp_path / "j.json"))
    judged = printed(outs[2][1])["judgements sha256"]
    outs.append(cli("report", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                    "--judgements", tmp_path / "j.json", "--judgements-sha256", judged,
                    "--json-out", tmp_path / "r.json", "--markdown-out", tmp_path / "r.md"))
    for code, out, err in outs:
        assert code == 0 and err == ""
        printed(out)
        for secret in (str(tmp_path), "Q01", "合成", "RS-", "E2FM-", DAY):
            assert secret not in out


def test_ac11_a_refusal_or_a_stop_is_on_standard_error_without_values(formal_world, tmp_path, cli_fakes):
    cli_fakes.use(formal_world)
    code, out, err = cli("verify", *frozen_args(formal_world, sha="f" * 64))
    assert code == 2 and out == "" and err.startswith("refused (manifest)")
    assert str(tmp_path) not in err and str(formal_world.base) not in err
    cli_fakes.transports.a1.overrides["Q02"] = TransportFailure("api_error")
    code, out, err = run_command(formal_world, new_dir(tmp_path), "--cap-usd", "1", "--authorization-ref", AUTH_REF)
    assert code == 0 and printed(out)["questions completed"] == "1"
    assert err.startswith("stopped (api_error)") and "Q02" not in err
    code, out, err = cli("verify", "--manifest", "x", "--bogus", "secret-value")
    assert code == 2 and "secret-value" not in err


# ================================================================ AC(12): every answer passes ea1_violations

def test_ac12_every_answer_of_every_group_passes_ea1_violations(formal_world, tmp_path):
    a1 = {"Q02": TransportFailure("refusal"), "Q03": "not json", "Q04": TransportFailure("truncated")}
    a3 = {("Q06", "understand"): "not json", ("Q07", "understand"): TransportFailure("refusal")}
    log, transports = scripts(a1=a1, a3=a3)
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop is None
    files = records(run_dir)
    kinds = {(r["answer"]["group"], r["answer"]["question_id"]): (r["answer"]["outcome"], r["answer"]["no_answer_kind"])
             for n, r in files.items() if n != "run.json"}
    for record in (r for n, r in files.items() if n != "run.json"):
        assert oracle.ea1_violations(record["answer"]) == []
    assert kinds[("A1", "Q02")] == ("refusal", "model_refusal") and kinds[("A1", "Q03")] == ("no_answer", "invalid_output")
    assert kinds[("A1", "Q04")] == ("no_answer", "truncated")
    assert kinds[("A3", "Q06")] == ("no_answer", "invalid_output") and kinds[("A3", "Q07")] == ("refusal", "model_refusal")
    doc = score_and_report(formal_world, run_dir, result.run_sha256, tmp_path)
    assert doc["run"]["completed"]["n_total"] == 12


def test_ac12_a_malformed_answer_is_never_retained(formal_world, tmp_path, monkeypatch):
    real = G.complete_answer

    def broken(answer, group):
        out = real(answer, group)
        out["unknown_items"] = ["not-an-item"]
        return out
    monkeypatch.setattr(G, "complete_answer", broken)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop["detail"] == "answer_shape" and result.n_records == 0


# ================================================================ AC(14): the Pilot (CL-E2-12)

def test_ac14_a_pilot_runs_three_questions_by_three_groups(formal_world, tmp_path):
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports, set_name="pilot",
                              manifest_path=formal_world.pilot_manifest, manifest_sha256=formal_world.pilot_sha256))
    assert (result.n_planned, result.n_completed, result.n_records, result.stop) == (3, 3, 9, None)
    files = records(run_dir)
    assert files["run.json"]["labels"] == [report.SYNTHETIC_LABEL, report.PILOT_LABEL]
    assert {n for n in files if n != "run.json"} == {f"P{i}-{g}.json" for i in (1, 2, 3) for g in ("A1", "A2", "A3")}
    judged = R.score(manifest_path=formal_world.pilot_manifest, manifest_sha256=formal_world.pilot_sha256,
                     tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                     run_dir=run_dir, run_sha256=result.run_sha256, out_path=tmp_path / "pj.json",
                     repo_root=formal_world.repo)
    R.make_report(manifest_path=formal_world.pilot_manifest, manifest_sha256=formal_world.pilot_sha256,
                  tracked_dir=formal_world.tracked, data_dir=formal_world.data, snapshot_dir=formal_world.snapshots,
                  run_dir=run_dir, run_sha256=result.run_sha256, judgements_path=tmp_path / "pj.json",
                  judgements_sha256=judged.judgements_sha256, json_out=tmp_path / "pr.json",
                  markdown_out=tmp_path / "pr.md", repo_root=formal_world.repo)
    doc = json.loads((tmp_path / "pr.json").read_text(encoding="utf-8"))
    assert report.PILOT_LABEL in doc["title"] and doc["h2"] is None
    assert doc["run"]["acceptance_criterion_2"] == metrics.CRITERION2_NOT_APPLICABLE


def test_ac14_the_pilot_retention_is_never_in_the_freeze_folder(formal_world):
    log, transports = scripts()
    with pytest.raises(R.RunnerRefused) as error:
        R.run(**run_args(formal_world, ROOT / "experiments" / "e2" / "freeze", transports, set_name="pilot",
                         manifest_path=formal_world.pilot_manifest, manifest_sha256=formal_world.pilot_sha256))
    assert error.value.reason == "output_location" and log == []


def test_ac14_the_command_line_runs_the_pilot_with_set_pilot(formal_world, tmp_path, cli_fakes):
    cli_fakes.use(formal_world)
    run_dir = new_dir(tmp_path)
    code, out, err = cli("run", "--set", "pilot", *frozen_args(formal_world, manifest=formal_world.pilot_manifest,
                                                               sha=formal_world.pilot_sha256),
                         "--out-dir", run_dir, "--cap-usd", "1", "--authorization-ref", AUTH_REF)
    assert code == 0, err
    assert printed(out)["answers retained"] == "9"
    code, out, err = cli("run", "--set", "formal", *frozen_args(formal_world, manifest=formal_world.pilot_manifest,
                                                                sha=formal_world.pilot_sha256),
                         "--out-dir", new_dir(tmp_path, "r2"), "--cap-usd", "1", "--authorization-ref", AUTH_REF)
    assert code == 2 and "refused (set_mismatch)" in err


# ================================================================ #49 C-9: the vocabulary against the fixed option texts

@pytest.mark.parametrize("name", [texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK, texts.TX_OPT_ROUND])
def test_c9_a_vocabulary_name_equal_to_a_fixed_option_text_is_refused_before_any_call(world, tmp_path, name):
    vocab = json.loads((world.tracked / "E2-VOCAB-v1.json").read_text(encoding="utf-8"))
    vocab["options"][0]["name"] = name
    dump(world.tracked / "E2-VOCAB-v1.json", vocab)
    (world.manifest).unlink()
    world.manifest_sha256 = freeze(world).manifest_sha256      # bank.py does not compare option texts (D-48-19)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports)), "vocabulary", log, run_dir)


def test_c9_the_fixture_vocabulary_builds_a_place_vocabulary():
    vocabulary = R.vocabulary_object(_load("E2-VOCAB-v1.json"))
    assert [o.ref_id for o in vocabulary.options] == ["LM-01", "LM-02", "LM-03", "LM-04", "RD-01"]
    assert vocabulary.get("RD-01").entries == (("RD-01-N", "合成山線北端"), ("RD-01-S", "合成山線南端"))


# ================================================================ #51 C-3, #52 C-3: the stop reasons

def test_c3_every_stop_reason_maps_to_metrics_stop_reasons():
    for reason in G.STOP_REASONS:
        assert R.metrics_stop_reason(reason) in metrics.STOP_REASONS
    for detail in ("a3_catalog_version", "a3_route_name", "a3_route_error", "a3_form_blocked",
                   "a3_error", "a3_result", "answer_shape", "rule3_provider", "privacy_block"):
        assert R.metrics_stop_reason(detail) == "frozen_defect"
    assert set(R.STEP_STOP_REASONS) == set(G.STOP_REASONS)


def test_c3_a_privacy_block_of_a1_stops_the_run(formal_world, tmp_path, monkeypatch):
    monkeypatch.setattr(G, "text_problem", lambda text: "合成題目 Q02" in text)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop["detail"] == "privacy_block" and result.stop["reason"] == "frozen_defect"
    assert result.stop["question_id"] == "Q02" and ("A1", "Q02") not in log


# ================================================================ import closure, wording, module names

def _fresh_import(*names: str, prelude: str = "") -> tuple[int, set[str], str]:
    code = (
        "import sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        + prelude
        + "".join(f"import {n}\n" for n in names)
        + "print(' '.join(sorted(sys.modules)))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env, cwd=str(ROOT))
    return result.returncode, set(result.stdout.split()), result.stderr


def test_import_closure_loads_no_anthropic_and_no_http_client():
    code, loaded, err = _fresh_import("run_e2", "runner")
    assert code == 0, err
    assert not {n for n in loaded for f in FORBIDDEN_MODULES if n == f or n.startswith(f + ".")}
    assert {"runner", "run_e2", "metrics", "report", "groups", "transport"} <= loaded


def test_c5_runner_fails_closed_when_another_metrics_module_is_cached():
    prelude = "import types\nfake = types.ModuleType('metrics')\nfake.__file__ = 'elsewhere/metrics.py'\n" \
              "sys.modules['metrics'] = fake\n"
    code, loaded, err = _fresh_import("runner", prelude=prelude)
    assert code != 0 and "ImportError" in err


def test_anthropic_is_never_imported_by_the_runner_modules():
    for name in ("runner.py", "run_e2.py"):
        tree = ast.parse((E2_DIR / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert not any(a.name.split(".")[0] == "anthropic" for a in node.names)
            if isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] != "anthropic"


def test_e7_the_module_texts_follow_the_wording_rules():
    for name in ("runner.py", "run_e2.py"):
        text = (E2_DIR / name).read_text(encoding="utf-8")
        assert "P90" not in text and "百分位" not in text and "percentile" not in text.lower()
        assert "官方警特報" not in text and "Google Maps" not in text
        assert "validated" not in text.replace("not validated", "")
        assert "only on the user's machine" not in text and "只留在" not in text
        assert "SYNTHETIC — not an E2 result" in text or name == "run_e2.py"


# ================================================================ E2-9 (Issue #58): A3's not_in_gazetteer (CL-E2-24)
#
# CL-E2-24 (2): A3's `route_error` with the code `not_in_gazetteer` of UN-5 (UNDERSTAND named a
# place outside the vocabulary, or no destination) is an unusable reading of the question, like
# CL-E2-21: `no_answer` `invalid_output` with the empty fields of CL-E2-11 (c), the record keeps
# `product_outcome = a3_not_in_gazetteer`, and the run does not stop. Every other route error
# still stops the run as a frozen defect (EA-3, RN-6). The readings are scripted replies; the
# place name quoted is a part of the synthetic question text.

NOT_IN_VOCABULARY = "這段路線"            # a substring of every synthetic question text (UN-2)


def gazetteer_reply(*, unresolved=(NOT_IN_VOCABULARY,), destination="default") -> str:
    reply = json.loads(understand_reply("one_way"))
    reply["unresolved_names"] = list(unresolved)
    if destination is None:
        reply["destination"] = None
    return json.dumps(reply, ensure_ascii=False)


def gazetteer_result(verified, **reply) -> dict:
    """A real UN-5 PlanResult of Q02 (`route_error` `not_in_gazetteer`), from the product."""
    log, transports = scripts(a3={("Q02", "understand"): gazetteer_reply(**reply)})
    done = a3(verified, "Q02", transports.a3)
    return copy.deepcopy(plan_result_of(done))


def project_route_error(result, notes=None):
    return R.project_a3("Q02", PR.PlanOutcome(PR._KEY, result), route_id="RS-0123456789",
                        catalog_version="cat-0123456789", understand_failure=None, notes=notes)


@pytest.mark.parametrize("reply", [
    {"unresolved": (NOT_IN_VOCABULARY,)},                  # a place outside the vocabulary
    {"unresolved": (), "destination": None},               # no destination
], ids=["unresolved_name", "no_destination"])
def test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output(verified, reply):
    """AC(i) on one question: the product's own UN-5 result through `run_a3`."""
    log, transports = scripts(a3={("Q02", "understand"): gazetteer_reply(**reply)})
    done = a3(verified, "Q02", transports.a3)
    result = plan_result_of(done)
    assert result["result_kind"] == "route_error" and result["route_error"]["code"] == "not_in_gazetteer"
    assert result["route_error"]["unresolved"] == list(reply["unresolved"])
    assert done.trace["outcome"]["kind"] == "PlanOutcome" and done.trace["resolver_calls"] == 0
    assert_empty(done.answer, "no_answer", "invalid_output")          # passes oracle.ea1_violations
    assert done.product_outcome == "a3_not_in_gazetteer" and done.route_name_differs is False
    assert [step_of(s) for s, _ in transports.a3.sent] == ["understand"]   # nothing is answered or retried


def test_e2_9_ac1_the_projection_of_not_in_gazetteer_keeps_the_real_outcome(verified):
    notes: dict = {}
    answer = project_route_error(gazetteer_result(verified), notes)
    assert_empty(answer, "no_answer", "invalid_output")
    assert notes == {"product_outcome": "a3_not_in_gazetteer"}


def test_e2_9_ac1_a_not_in_gazetteer_reading_does_not_stop_the_run(formal_world, tmp_path):
    """AC(i) end to end: Q02's A3 reads a name outside the vocabulary; the run completes 12
    questions, Q02's A3 record keeps the real outcome, and the oracle and report steps take it."""
    log, transports = scripts(a3={("Q02", "understand"): gazetteer_reply()})
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop is None and result.n_completed == 12
    files = records(run_dir)
    record = files["Q02-A3.json"]
    assert record["product_outcome"] == "a3_not_in_gazetteer"
    kept = record["trace"]["outcome"]
    assert kept["kind"] == "PlanOutcome" and kept["plan_result"]["result_kind"] == "route_error"
    assert kept["plan_result"]["route_error"]["code"] == "not_in_gazetteer"
    assert_empty(record["answer"], "no_answer", "invalid_output")
    assert not any(n.startswith("stop-") for n in files)
    others = [r["product_outcome"] for n, r in files.items() if n not in ("run.json", "Q02-A3.json")]
    assert others == [None] * 35
    assert ("A1", "Q03") in log                                      # the next question ran
    doc = score_and_report(formal_world, run_dir, result.run_sha256, tmp_path)
    assert doc["run"]["completed"]["n_total"] == 12 and doc["run"]["stop_reason"] is None


OTHER_ROUTE_ERRORS = [(code, None) for code in texts.ROUTE_ERROR_CODES
                      if code not in ("not_in_gazetteer", "target_gpx_not_round_trip")]
OTHER_ROUTE_ERRORS += [("target_gpx_not_round_trip", "end_not_at_start"),
                       ("target_gpx_not_round_trip", "turnaround_unconfirmed")]


def test_e2_9_the_other_route_error_codes_are_the_five_of_spec_001():
    assert {code for code, _ in OTHER_ROUTE_ERRORS} == set(texts.ROUTE_ERROR_CODES) - {"not_in_gazetteer"}


@pytest.mark.parametrize("reply", [{"unresolved": (NOT_IN_VOCABULARY,)}, {"unresolved": (), "destination": None}],
                         ids=["unresolved_name", "no_destination"])
@pytest.mark.parametrize("code, case", OTHER_ROUTE_ERRORS)
def test_e2_9_ac2_every_other_route_error_code_stops(verified, code, case, reply):
    """AC(ii) on the projection: a UN-5 PlanResult (either reading) whose record has another code
    (that code's own record, with the unresolved names kept): only the code decides."""
    result = gazetteer_result(verified, **reply)
    unresolved = result["route_error"]["unresolved"]
    result["route_error"] = PR.route_error(code, case)
    result["route_error"]["unresolved"] = unresolved
    notes: dict = {}
    with pytest.raises(R._Stop) as error:
        project_route_error(result, notes)
    assert error.value.detail == "a3_route_error" and notes == {}


@pytest.mark.parametrize("change", [
    lambda r: r.update(route_error=None),
    lambda r: r["route_error"].pop("code"),
    lambda r: r["route_error"].update(code=None),
    lambda r: r["route_error"].update(unresolved=None),
    lambda r: r["adopted_conditions"]["route_request"].pop("destination"),
    lambda r: r.pop("adopted_conditions"),
], ids=["no_record", "no_code", "code_null", "unresolved_null", "no_destination_key", "no_adopted_conditions"])
def test_e2_9_ac2_a_route_error_that_cannot_be_read_stops(verified, change):
    result = gazetteer_result(verified)
    change(result)
    with pytest.raises(R._Stop) as error:
        project_route_error(result)
    assert error.value.detail == "a3_route_error"


def test_e2_9_ac2_a_not_in_gazetteer_that_is_not_un5_stops(verified):
    """`not_in_gazetteer` with no unresolved name and a destination is not UN-5's reading (only a
    resolver could give it): a frozen defect like the other route errors."""
    result = gazetteer_result(verified)
    result["route_error"] = PR.route_error("not_in_gazetteer")
    assert result["adopted_conditions"]["route_request"]["destination"] is not None
    with pytest.raises(R._Stop) as error:
        project_route_error(result)
    assert error.value.detail == "a3_route_error"


@pytest.mark.parametrize("code, case", OTHER_ROUTE_ERRORS + [("not_in_gazetteer", None)])
def test_e2_9_ac2_another_route_error_of_the_product_stops_the_run(formal_world, tmp_path, monkeypatch, code, case):
    """AC(ii) end to end: Q02's A3 reads the question normally, then the route resolution gives a
    route failure (through the product's own `_resolve`): the run stops at Q02's A3 as a frozen
    defect, what was sent is kept in the stop file, Q02 is not counted and nothing runs after it.
    A `not_in_gazetteer` from the resolver is not UN-5's reading and stops as well."""
    log, transports = scripts()
    real = R._FrozenResolver.__call__

    def resolve(self, route_request, data_mode):
        if transports.a3.qid == "Q02":
            self.calls += 1
            return PR.RouteFailure(code, case)
        return real(self, route_request, data_mode)
    monkeypatch.setattr(R._FrozenResolver, "__call__", resolve)
    run_dir = new_dir(tmp_path)
    result = R.run(**run_args(formal_world, run_dir, transports))
    assert result.stop["detail"] == "a3_route_error" and result.stop["reason"] == "frozen_defect"
    assert result.stop["question_id"] == "Q02" and result.stop["group"] == "A3" and result.n_completed == 1
    files = records(run_dir)
    assert "Q02-A3.json" not in files and "Q02-A1.json" in files and "Q02-A2.json" in files
    kept = files["stop-Q02-A3.json"]
    assert kept["detail"] == "a3_route_error" and "answer" not in kept
    assert kept["trace"]["outcome"]["plan_result"]["route_error"]["code"] == code
    assert kept["trace"]["resolver_calls"] == 1
    assert ("A1", "Q03") not in log                                  # nothing after the stop


def test_e2_9_ac2_the_product_route_error_of_a_resolver_exception_still_stops(verified):
    """AC(ii): the resolver raising is the product's `routing_unavailable` (the E2-7 AC(13) case)."""
    log, transports = scripts()
    with pytest.raises(R._Stop) as error:
        a3(verified, "Q01", transports.a3, waypoints=None)
    assert error.value.detail == "a3_route_error"
    assert error.value.trace["outcome"]["plan_result"]["route_error"]["code"] == "routing_unavailable"


def test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes():
    """AC(iii) with CL-E2-16 (2): E2-9 changes neither prompt file (rule T SHA-256)."""
    assert fm.rule_t_file_sha256(E2_DIR / "prompts.py") == \
        "d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c"
    assert fm.rule_t_file_sha256(ROOT / "src" / "moto_copilot" / "planner" / "llm" / "prompts.py") == \
        "de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3"


# ================================================================ SPEC-WX WX-5 (SPEC-E2 v2: TI-E2-T7, TI-E2-R3)
# AC(2): the end-to-end synthetic run with A3 on the product rule 3 provider and A2 calling T7;
# AC(3): RN-6 for a missing weather, a county snapshot and SegmentTowns that do not match;
# AC(4): the Oracle's import closure and inputs; AC(5): manifest.py unchanged; AC(6): no API call
# (the E-4 guards of this file are autouse; no SpendAuthorization is made). All values synthetic.

class A2WeatherScript(A2Script):
    """A2: one turn with T1 and T7 (departure 08:00, no breaks), then the final answer."""

    T7_INPUT = {"departure_at": t("08:00"), "rest_breaks": [], "refuel_checkpoint_ids": []}

    def send_turn(self, system, messages, tools):
        if len(messages) != 1:
            return super().send_turn(system, messages, tools)
        qid = QID.search(messages[0]["content"]).group(1)
        self.sent.append((system, copy.deepcopy(messages), copy.deepcopy(tools)))
        self.log.append(("A2", qid))
        calls = (X.ToolCall("toolu_1", "get_route_catalog", {}), X.ToolCall("toolu_2", "get_weather", dict(self.T7_INPUT)))
        content = tuple({"type": "tool_use", "id": c.id, "name": c.name, "input": c.input} for c in calls)
        return X.ToolTurn("tool_use", "", calls, content)


def _t7_expected(v, question, inp):
    """`segment_weather` on T2's ETA for `inp` (no breaks), computed here from the frozen files."""
    bundle = bundle_of(v, question["bundle_id"])
    catalog = next(c for c in v.files.catalogs if c["route"]["route_id"] == question["route_id"])
    weather = R.tools.weather_inputs(bundle)
    departure = dt.datetime.fromisoformat(inp["departure_at"])
    header, rows = R.tools.compute_eta(catalog["route"], catalog["route_segments"], catalog["checkpoints"],
                                       v.pace_header, list(v.pace_categories), plan_id="x", departure_time=departure,
                                       breaks=[], computed_at=departure)
    return header, rows, catalog, weather, segment_weather(header, rows, weather.segment_towns, weather.snapshot)


def _weather_check(candidate_weather, question, v):
    """A3's WeatherSegments equal `segment_weather` for their own arrival times (the frozen weather)."""
    weather = R.tools.weather_inputs(bundle_of(v, question["bundle_id"]))
    unknown = all(w["arrival_typ"] is None for w in candidate_weather)
    header = {"status": "unknown" if unknown else "ok", "route_id": question["route_id"]}
    rows = [{"seg_index": w["seg_index"], "eta_typ": w["arrival_typ"], "eta_safe": w["arrival_safe"]}
            for w in candidate_weather]
    expected = segment_weather(header, rows, weather.segment_towns, weather.snapshot)
    assert [(w["pop_pct"], w["pop_class"], w["forecast_period_start"], w["forecast_period_end"],
             w["forecast_resolution_h"], w["evidence_id"]) for w in candidate_weather] == \
        [(e.pop_pct, e.pop_class, e.forecast_period_start, e.forecast_period_end, e.forecast_resolution_h,
          e.evidence_id) for e in expected]


def test_wx5_ac2_freeze_verify_run_oracle_report_with_the_product_provider_and_t7(formal_world, verified, tmp_path,
                                                                                    cli_fakes, monkeypatch):
    """WX-5 AC(2), SWX-AC2: the command line's own provider (the product's, from the frozen weather) for
    A3 and a scripted A2 that calls T7; then the Oracle and the report steps."""
    w = formal_world
    cli_fakes.use(w)
    monkeypatch.setattr(CLI, "RULE3_PROVIDER", R.product_rule3_input)
    log, transports = scripts()
    transports = transports._replace(a2=A2WeatherScript(log))
    monkeypatch.setattr(CLI, "make_transports", lambda spend: transports)
    monkeypatch.setattr(CLI, "ledger_for", lambda spend: FakeLedger(log))
    built = []
    real_build = R.build_rule3_input

    def spy(*args, **kwargs):
        built.append(1)
        return real_build(*args, **kwargs)
    monkeypatch.setattr(R, "build_rule3_input", spy)
    run_dir = new_dir(tmp_path)
    code, out, err = cli("run", "--set", "formal", *frozen_args(w), "--out-dir", run_dir, "--cap-usd", "2.5",
                         "--authorization-ref", AUTH_REF)
    assert (code, err) == (0, ""), err
    shown = printed(out)
    assert (shown["questions planned"], shown["questions completed"], shown["answers retained"]) == ("12", "12", "36")
    assert len(built) == 12 + 12                    # check_weather once per question, then A3 once per question
    kept = records(run_dir)
    questions = {q["question_id"]: q for q in verified.frozen.questions}
    expected_rule3 = {qid: rules[2] for qid, _, _, _, _, _, _, _, rules, _ in QUESTIONS}
    for qid, question in questions.items():
        a2 = kept[f"{qid}-A2.json"]["trace"]["calls"][0]["tool_calls"]
        (t7,) = [c for c in a2 if c["name"] == "get_weather"]
        _, _, _, _, expected = _t7_expected(verified, question, A2WeatherScript.T7_INPUT)
        assert t7["is_error"] is False
        assert t7["output"]["segments"] == [{"seg_index": e.seg_index, "pop_pct": e.pop_pct, "pop_class": e.pop_class,
                                             "forecast_period_start": e.forecast_period_start,
                                             "forecast_period_end": e.forecast_period_end,
                                             "forecast_resolution_h": e.forecast_resolution_h,
                                             "null_reason": e.null_reason} for e in expected]
        a3 = kept[f"{qid}-A3.json"]
        assert a3["answer"]["rule_results"]["3"] == expected_rule3[qid], qid
        result = a3["trace"]["outcome"]["plan_result"]
        assert any(e["evidence_id"] == "EV-AREA" for e in result["evidence"])
        assert result["candidates"]
        for candidate in result["candidates"]:
            assert len(candidate["weather"]) == len(t7["output"]["segments"])
            _weather_check(candidate["weather"], question, verified)
    for qid in ("Q09", "Q10"):
        rule3 = recommended_or_representative(kept[f"{qid}-A3.json"]["trace"]["outcome"]["plan_result"])
        assert rule3["reason_code"] == {"Q09": "R3_ALERT_IN_RANGE", "Q10": "R3_FORECAST_UNAVAILABLE"}[qid]
        assert rule3["evidence_ids"] == ["EV-FORECAST", "EV-AREA"]
    run_sha = shown["run record sha256"]
    judgements = tmp_path / "judgements.json"
    code, out, err = cli("oracle", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                         "--out", judgements)
    assert (code, err) == (0, "") and printed(out)["answers judged"] == "36"
    code, out, err = cli("report", *frozen_args(w, research=False), "--run-dir", run_dir, "--run-sha256", run_sha,
                         "--judgements", judgements, "--judgements-sha256", printed(out)["judgements sha256"],
                         "--json-out", tmp_path / "r.json", "--markdown-out", tmp_path / "r.md")
    assert (code, err) == (0, "") and printed(out)["questions completed"] == "12"
    assert json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))["labels"] == [report.SYNTHETIC_LABEL]
    text = all_text(run_dir)
    for value in (SYN_SOUTH, SYN_NORTH, *SYN_TOWN_NAMES.values(), "合成縣"):
        assert value not in text                     # DD-WX-8: no township or county in what was retained


def recommended_or_representative(result) -> dict:
    """Rule 3's RuleResult of the recommended candidate, or of the infeasible report's representative."""
    plan_id = result["recommended_plan_id"] or result["infeasibility_report"]["representative"]["plan_id"]
    candidate = next(c for c in result["candidates"] if c["plan_id"] == plan_id)
    return next(r for r in candidate["rule_results"] if r["rule_id"] == 3)


def test_wx5_swx_ac2_t7_and_the_a3_provider_give_the_same_values_for_the_same_eta(verified):
    """SWX-AC2: for every question, T7 (A2) and the product provider's `weather` (A3) on one ETA give
    the same per-segment values; the product provider is the one the Runner builds."""
    inp = {"departure_at": t("09:00"), "rest_breaks": [], "refuel_checkpoint_ids": []}
    for question in verified.frozen.questions:
        header, rows, catalog, weather, _ = _t7_expected(verified, question, inp)
        bundle = bundle_of(verified, question["bundle_id"])
        dusk, stations, road = R.tools.tl_inputs(bundle)
        box = R.tools.Toolbox(question=question, catalog=catalog, profile=verified.files.profile,
                              pace_header=verified.pace_header, pace_categories=verified.pace_categories, dusk=dusk,
                              stations=stations, road_events=road, weather=weather)
        t7 = box.run("get_weather", inp).content["segments"]
        rule3 = R.product_rule3_input(question, bundle)
        context = Rule3Context(catalog["route"], catalog["route_segments"], catalog["checkpoints"], header, rows,
                               question["trip_type"], dt.date.fromisoformat(question["plan_date"]))
        a3 = rule3.weather(context)
        assert [(s["seg_index"], s["pop_pct"], s["pop_class"], s["forecast_period_start"], s["forecast_period_end"],
                 s["forecast_resolution_h"]) for s in t7] == \
            [(s["seg_index"], s["pop_pct"], s["pop_class"], s["forecast_period_start"], s["forecast_period_end"],
              s["forecast_resolution_h"]) for s in a3]
        assert rule3.evidence == bundle["weather"]["forecast_evidence"]
        assert rule3.area_evidence == bundle["weather"]["area_evidence"]
        assert rule3.evaluate(context)["rule_id"] == 3


def _refrozen(world, change, manifest_id="E2FM-20261205-03"):
    """`change(bundles)` edits the bundle files of a cloned world, which is then frozen again."""
    bundles = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in world.data.glob("bundle-*.json")}
    change(bundles)
    for name, bundle in bundles.items():
        (world.data / name).unlink()
        dump(world.data / name, bundle)
    result = freeze(world, manifest_id=manifest_id)
    return world.out / f"{manifest_id}.json", result.manifest_sha256


def _set(bundle_name, path, value):
    def change(bundles):
        target = bundles[bundle_name]
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return change


def test_wx5_ac3_rn6_a_bundle_without_weather_stops_run_before_any_call(world, tmp_path):
    manifest, sha = _refrozen(world, _set("bundle-DB-06.json", ["weather"], None))
    for provider in (Rule3Provider(), R.product_rule3_input):
        log, transports = scripts()
        run_dir = new_dir(tmp_path, f"run-{len(str(provider))}")
        error = refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports, manifest_path=manifest,
                                                                 manifest_sha256=sha, rule3_provider=provider)),
                                        "no_weather", log, run_dir)
        assert "DB-06" not in str(error) and "Q09" not in str(error)


@pytest.mark.parametrize("field", ["end_lat", "end_lon", "cum_length_m"])
def test_wx5_ac3_rn6_segment_towns_that_do_not_match_the_catalog_stop_run_before_any_call(world, tmp_path, field):
    def change(bundles):
        row = bundles["bundle-DB-05.json"]["weather"]["segment_towns"]["segments"][1]
        row[field] = row[field] + 0.0001
    manifest, sha = _refrozen(world, change)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    error = refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports, manifest_path=manifest,
                                                             manifest_sha256=sha)), "weather", log, run_dir)
    assert not re.search(r"[0-9]+\.[0-9]{3,}", str(error))


@pytest.mark.parametrize("case", ["route_id", "forecast_evidence", "area_version", "unreadable_snapshot"])
def test_wx5_ac3_rn6_frozen_weather_the_product_refuses_stops_run_before_any_call(world, tmp_path, case):
    other = None

    def change(bundles):
        nonlocal other
        weather = bundles["bundle-DB-01.json"]["weather"]
        if case == "route_id":
            weather["segment_towns"]["route_id"] = world.routes["B"]
        elif case == "forecast_evidence":
            weather["forecast_evidence"]["coverage"] = "合成的另一段涵蓋說明。"
        elif case == "area_version":
            weather["area_evidence"]["version"] = "e5" * 32
        else:
            weather["snapshot"]["locations"][0]["periods"][0]["pop"] = 101
    manifest, sha = _refrozen(world, change)
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(world, run_dir, transports, manifest_path=manifest,
                                                     manifest_sha256=sha)), "weather", log, run_dir)


def test_wx5_ac3_a_county_snapshot_is_refused_by_the_freeze_and_by_the_runner(world, verified):
    south = forecast_snapshot("low").locations[0]
    periods = tuple(ForecastPeriod(p.start, p.end, p.pop, "F-D0047-089") for p in south.periods)   # a county dataset
    source = ForecastSource("F-D0047-089", dt.datetime(2026, 12, 9, 5, tzinfo=TAIPEI), "d4" * 32)
    county = json.loads(snapshot_to_json(ForecastSnapshot("county", (source,), (ForecastLocation(SYN_SOUTH, "合成南鄉",
                                                                                                 periods),))))
    with pytest.raises(fz.FreezeRefused) as refused:
        _refrozen(world, _set("bundle-DB-01.json", ["weather", "snapshot"], county))
    assert refused.value.reason == "frozen_data"
    found = fz.bank.bundle_violations(json.loads((world.data / "bundle-DB-01.json").read_text(encoding="utf-8")))
    assert found == ["bundle.weather.snapshot.level is not township (DD-WX-9, DD-SRC-5)"]
    question = next(q for q in verified.frozen.questions if q["question_id"] == "Q01")
    bundle = bundle_of(verified, "DB-01")
    bundle["weather"]["snapshot"] = county           # past the format check: the Runner still refuses it
    with pytest.raises(ValueError):
        R.product_rule3_input(question, bundle)
    with pytest.raises(ValueError):
        R.tools.weather_inputs(bundle)
    bundles = {b["bundle_id"]: b for b in verified.files.bundles}
    bundles["DB-01"] = bundle
    catalogs = {c["route"]["route_id"]: c for c in verified.files.catalogs}
    with pytest.raises(R.RunnerRefused) as error:
        R.check_weather([question], bundles, catalogs)
    assert error.value.reason == "weather"


def test_wx5_bk3_a_weather_origin_that_is_not_the_questions_is_refused(verified):
    question = next(q for q in verified.frozen.questions if q["question_id"] == "Q06")      # simulated, DB-03
    bundles = {b["bundle_id"]: b for b in verified.files.bundles}
    catalogs = {c["route"]["route_id"]: c for c in verified.files.catalogs}
    R.check_weather([question], bundles, catalogs)
    wrong = dict(question, weather_origin="real")
    with pytest.raises(ValueError):
        R.product_rule3_input(wrong, bundles["DB-03"])
    with pytest.raises(R.RunnerRefused) as error:
        R.check_weather([wrong], bundles, catalogs)
    assert error.value.reason == "weather"
    assert bundles["DB-03"]["weather"]["forecast_evidence"]["source_type"] == "simulated"   # NFR5


def test_wx5_rn6_a_real_manifest_runs_only_with_the_product_provider(tmp_path):
    """RN-6 (WX-5 scope (3)): a `real` manifest (synthetic data in pytest's folder, labelled real only
    to test the rule) is refused with a synthetic provider and is not refused with the product's."""
    w = make_world(tmp_path / "real", origin="real")
    log, transports = scripts()
    run_dir = new_dir(tmp_path)
    refused_before_any_call(lambda: R.run(**run_args(w, run_dir, transports)), "no_rule3_provider", log, run_dir)
    run_dir = new_dir(tmp_path, "run-product")
    result = R.run(**run_args(w, run_dir, transports, rule3_provider=R.product_rule3_input))
    assert result.stop is None and result.n_completed == 12 and log


def test_wx5_ac4_the_oracle_import_closure_and_inputs_are_unchanged():
    code = ("import sys\n"
            f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
            f"sys.path.insert(0, {str(E2_DIR)!r})\n"
            "import oracle\n"
            "print(' '.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic')))\n")
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    loaded = set(subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                                cwd=str(ROOT), check=True).stdout.split())
    assert loaded and all(n == "moto_copilot" or n.startswith("moto_copilot.contracts") for n in loaded)
    for name in ("moto_copilot.planner.weather", "moto_copilot.routes.towns", "moto_copilot.sources.forecast",
                 "moto_copilot.planner.rule3_provider"):
        assert name not in loaded
    text = (E2_DIR / "oracle.py").read_text(encoding="utf-8")
    assert not re.search(r"[\"']weather[\"']", text)          # the Oracle never reads the bundle's weather
    assert "rule3_table" in text


def test_wx5_ac4_the_oracle_judges_the_same_whatever_the_frozen_weather(world, verified, tmp_path):
    """OR-3 reads `rule3_table`: the same answers get the same judgements with another frozen weather."""
    manifest, sha = _refrozen(world, _set("bundle-DB-06.json", ["weather", "snapshot", "locations", 1, "periods", 3,
                                                                "pop"], 10))
    w2 = R.verify(manifest_path=manifest, manifest_sha256=sha, tracked_dir=world.tracked, data_dir=world.data,
                  snapshot_dir=world.snapshots, research_dir=world.research, repo_root=world.repo)
    answers = [G.complete_answer(json.loads(default_reply(q["question_id"])), "A1") for q in verified.frozen.questions]
    before = [oracle.judge(verified.frozen, a) for a in answers]
    after = [oracle.judge(w2.frozen, a) for a in answers]
    assert before == after


def test_wx5_ac5_manifest_py_is_the_first_stage_bytes():
    assert fm.rule_t_file_sha256(E2_DIR / "manifest.py") == \
        "3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8"


def test_wx5_ac5_the_bundles_with_weather_are_recorded_as_data_bundles_by_rule_b(formal_world):
    manifest = e2m.read_manifest(formal_world.manifest).manifest
    names = sorted(i["file"] for i in manifest["data_bundles"])
    assert names == sorted(f"bundle-{b}.json" for b in BUNDLES)
    for item in manifest["data_bundles"]:
        assert item["sha256"] == fm.rule_b_file_sha256(formal_world.data / item["file"])


def test_wx5_r1_53_01_frozen_rebuild_and_the_new_names_are_exported():
    assert {"frozen_rebuild", "product_rule3_input", "check_weather"} <= set(R.__all__)
    assert all(hasattr(R, name) for name in R.__all__)


def test_wx5_ac6_the_runner_and_the_command_line_load_no_anthropic_or_http_client():
    code = ("import sys\n"
            f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
            f"sys.path.insert(0, {str(E2_DIR)!r})\n"
            "import run_e2\n"
            "print(' '.join(sorted(sys.modules)))\n")
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    loaded = set(subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                                cwd=str(ROOT), check=True).stdout.split())
    assert "moto_copilot.planner.rule3_provider" in loaded and "moto_copilot.planner.weather" in loaded
    assert not {n for n in loaded for f in FORBIDDEN_MODULES if n == f or n.startswith(f + ".")}
