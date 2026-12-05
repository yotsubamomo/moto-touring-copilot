"""E2D-2: the frozen-data assembly program `experiments/e2_data/build_data.py` (W-E2-DATA's program).

Contract: `docs/governance/records/decisions/derivation-e2-stage2-data.md` section 3.6, AC(1) to AC(5),
and CL-S2-8 (AC(6)). Each AC has tests named `test_acN_...`.

Everything here is synthetic and written in this file, in pytest's temporary directory:
- two route snapshots made with `routing.build_snapshot` (a one-way line A of 5 km and a round trip B of
  3 km out and back), metres east and north of 22.013579 N, 118.246802 E: open sea, chosen inside
  the bounds SRC-6 keeps stations in (so the synthetic stations can be near the routes) and far from
  any land;
- a station snapshot made with SRC-6's `convert_cpc` from five invented records (`合成加油站…`;
  the CPC dataset labels in it are the product's fixed format text, the data is not CPC's);
- two invented townships (codes 999000xx, counties `合成南縣`, `合成北縣`), the `SegmentTowns` of each
  route mapped onto them with WX-1, an invented civil dusk reply (format of `A-B0062-001`), an
  invented township forecast snapshot (format of SRC-4) and a road event scenario file (SRC-3).

No test opens a network connection, reads an environment variable of the program, a GPX file,
`data/`, `.env`, `../e2-freeze-data/`, `../cwa-probe-raw/` or any real frozen file. The only real
files read are tracked ones: the station snapshot `stations-cpc-20261128.json` (its SHA-256 and that it
builds) and the E1 manifest `FM-20261120-01.json` (its `category_scheme`). Nothing here is an E2
result.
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
import socket
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from moto_copilot.contracts.freeze_manifest import rule_b_sha256
from moto_copilot.planner.rule3_provider import FORECAST_SOURCE, make_forecast_evidence
from moto_copilot.planner.weather import dusk_county_names, dusk_for_route
from moto_copilot.routes.segmenting import segment_route
from moto_copilot.routes.towns import load_town_areas, map_segments, segment_towns_to_json
from moto_copilot.routing import SnapshotStore, build_snapshot
from moto_copilot.routing.adoption import FREEWAY_CHECK_METHOD
from moto_copilot.sources import dusk as src_dusk
from moto_copilot.sources import road_events as src_road
from moto_copilot.sources import stations as src_stations
from moto_copilot.sources.forecast import (
    ForecastLocation,
    ForecastPeriod,
    ForecastSnapshot,
    ForecastSource,
    snapshot_to_json,
)

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "experiments" / "e2_data" / "build_data.py"
sys.path.insert(0, str(MODULE.parent))
try:
    import build_data as B  # noqa: E402
finally:
    sys.path.remove(str(MODULE.parent))
bank, fz, R = B.bank, B.freeze_e2, B._runner

TAIPEI = dt.timezone(dt.timedelta(hours=8))
DAY, DAY2, DAY3 = "2026-12-10", "2026-12-11", "2026-12-12"
LAT0, LON0 = 22.013579, 118.246802
M_PER_DEG = 6_371_000.0 * 3.141592653589793 / 180
SOUTH, NORTH = "99900001", "99900002"
COUNTY = {SOUTH: ("99901", "合成南縣"), NORTH: ("99902", "合成北縣")}
NAMES = {"A": "合成港口 → 合成燈塔", "B": "合成灣 → 合成岬"}
AREA_SOURCE = "合成的鄉鎮界線（測試用）"
DUSK_FETCHED_AT = "2026-11-28T10:15:30+08:00"
FORECAST_SET = "F-D0047-021"     # a 3-hour township dataset id of the closed table (sources.forecast)
COUNTY_SET = "F-D0047-089"       # a county dataset id
COORDINATE_TEXT = ("22.01", "118.24", "118.25", "22.0136")


# ================================================================ no network

class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an E2D-2 test")
    for name in ("connect", "connect_ex"):
        monkeypatch.setattr(socket.socket, name, refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.fixture(autouse=True)
def repository_freeze_directories_untouched():
    """H-2: no test writes into the repository's experiments/e2/freeze/ or experiments/freeze/."""
    e2, e1 = ROOT / "experiments" / "e2" / "freeze", ROOT / "experiments" / "freeze"
    before = (e2.exists(), sorted(p.name for p in e1.iterdir()))
    yield
    assert (e2.exists(), sorted(p.name for p in e1.iterdir())) == before


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ the synthetic world

def at(x_m: float, y_m: float) -> tuple[float, float]:
    return (LAT0 + y_m / M_PER_DEG, LON0 + x_m / M_PER_DEG)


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


def leg(direction, points, length):
    return {"direction": direction, "request": {"note": "synthetic request"}, "shape": encode6(points),
            "distance_m": int(length), "engine_time_s": int(length / 10), "road_names": ["合成海線"], "warnings": [],
            "has_highway": False, "freeway_check": "pass", "freeway_check_method": FREEWAY_CHECK_METHOD,
            "endpoint_offset_m": {"start": 0.0, "end": 0.0}, "via_offset_m": [],
            "fetched_at": "2026-11-28T09:00:00+08:00"}


def route_snapshot(key: str) -> dict:
    if key == "A":
        legs, trip = [leg("outbound", line(0, 0, 5000, 0), 5000)], "one_way"
    else:
        legs, trip = [leg("outbound", line(0, 0, 3000, 0), 3000), leg("return", line(3000, 30, 0, 30), 3000)], "round_trip"
    return build_snapshot(request_key=hashlib.sha256(f"synthetic {key}".encode()).hexdigest(), trip_type=trip,
                          routing_params={"costing": "motorcycle"}, engine_name="synthetic-engine",
                          engine_version="0.0.0-synthetic", map_data_date=None, legs=legs)


def areas_bytes(retrieved: str = "2026-11-28") -> bytes:
    """Two invented townships: a strip south and a strip north of y = 15 m, x = -2 km to 8 km."""
    def ring(y0, y1):
        corners = [at(-2000, y0), at(8000, y0), at(8000, y1), at(-2000, y1), at(-2000, y0)]
        return [[lon, lat] for lat, lon in corners]
    towns = [{"town_code": code, "town_name": f"合成{label}鄉", "county_code": COUNTY[code][0],
              "county_name": COUNTY[code][1], "polygons": [[ring(y0, y1)]]}
             for code, label, (y0, y1) in ((SOUTH, "南", (-2000, 15)), (NORTH, "北", (15, 2000)))]
    source = {"dataset": "SYNTHETIC test townships", "resource_url": "SYNTHETIC", "raw_sha256": "c3" * 32,
              "retrieved": retrieved, "license": "SYNTHETIC", "layer": "SYNTHETIC", "ignored_layers": []}
    return json.dumps({"format": "moto-town-areas/1", "source": source, "towns": towns}, ensure_ascii=False).encode()


CPC_FIELDS = src_stations.FIELDS


def cpc_record(ref, name, x, y, hours, *, freeway=0, operating="營業中"):
    record = {field: "" for field in CPC_FIELDS}
    lat, lon = at(x, y)
    record.update({"站代號": ref, "類別": "合成", "站名": name, "縣市": "合成縣", "營業中": operating,
                   "國道高速公路": freeway, "經度": round(lon, 6), "緯度": round(lat, 6), "營業時間": hours})
    return record


STATION_RECORDS = [
    cpc_record("ST-A1", "合成加油站甲", 2000, 15, "06:00-22:00"),
    cpc_record("ST-B1", "合成加油站乙", 1000, 15, "24小時"),
    cpc_record("ST-C1", "合成加油站丙", 60000, 0, ""),                       # far from both routes; no hours data
    cpc_record("ST-D1", "合成服務區丁", 3000, 5, "24小時", freeway=1),       # a freeway station: FP-2
    cpc_record("ST-E1", "合成加油站戊", 4000, 10, "07:00-21:00", operating="3"),  # state unknown: no hours data
]


def stations_bytes() -> bytes:
    raw = json.dumps(STATION_RECORDS, ensure_ascii=False).encode("utf-8")
    snapshot = src_stations.convert_cpc(raw, retrieved=dt.date(2026, 11, 28))
    return src_stations.snapshot_to_json(snapshot).encode("utf-8")


def dusk_reply(counties=None) -> bytes:
    counties = counties if counties is not None else {
        "合成南縣": [(DAY, "17:31"), (DAY2, "-")],
        "合成北縣": [(DAY, "17:29:30"), (DAY2, "17:30")],
    }
    location = [{"CountyName": name, "time": [{"Date": d, "EndCivilTwilightTime": v} for d, v in days]}
                for name, days in counties.items()]
    return json.dumps({"success": "true", "records": {"locations": {"location": location}}},
                      ensure_ascii=False).encode("utf-8")


def forecast_snapshot(level: str = "township", pops=None) -> ForecastSnapshot:
    pops = pops or {SOUTH: 20, NORTH: 80}
    dataset = FORECAST_SET if level == "township" else COUNTY_SET
    start = dt.datetime.fromisoformat(f"{DAY}T00:00:00+08:00")
    locations = []
    for code, pop in sorted(pops.items()):
        periods = tuple(ForecastPeriod(start + dt.timedelta(hours=h), start + dt.timedelta(hours=h + 3), pop, dataset)
                        for h in range(0, 72, 3))
        locations.append(ForecastLocation(code, f"合成{code[-1]}鄉", periods))
    source = ForecastSource(dataset, dt.datetime(2026, 12, 9, 5, 0, tzinfo=TAIPEI), "d4" * 32)
    return ForecastSnapshot(level, (source,), tuple(locations))


def scenario_bytes(route_a: str, route_b: str, events=None) -> bytes:
    events = events if events is not None else [("RE-001-01", "closure", route_a, DAY),
                                                ("RE-001-02", "control", route_b, DAY)]
    return json.dumps({"scenario_id": "RE-001", "events": [
        {"event_id": e, "kind": k, "route_id": r, "date": d, "source": "simulated", "citation": None}
        for e, k, r, d in events]}).encode("utf-8")


def question(qid, key, bundle, scenario, origin, day=DAY, routes=None):
    trip = "one_way" if key == "A" else "round_trip"
    return {"question_id": qid, "question_type": "simulated_scenario", "route_id": routes[key], "trip_type": trip,
            "plan_date": day, "earliest_departure": f"{day}T08:00:00+08:00", "latest_arrival": f"{day}T17:00:00+08:00",
            "start_fuel_pct": 80, "scenario": scenario, "weather_origin": origin, "bundle_id": bundle,
            "text": f"合成題目 {qid}：沿合成海線騎一趟。", "route_text": "合成的路線描述（題目給定）。"}


# bundle id -> (route, forecast origin, road scenario file?, the questions' (id, scenario, plan date))
BUNDLES = {
    "DB-01": ("A", "real", False, [("Q01", [], DAY), ("Q02", ["low_fuel"], DAY)]),
    "DB-02": ("A", "real", True, [("Q03", ["closure"], DAY)]),
    "DB-03": ("A", "simulated", False, [("Q04", ["rule3_alert"], DAY)]),
    "DB-04": ("B", "real", False, [("Q05", [], DAY)]),
    "DB-05": ("B", "real", True, [("Q06", ["control", "missing_forecast"], DAY)]),
    "DB-06": ("A", "real", False, [("Q07", ["missing_dusk"], DAY2)]),
    "DB-07": ("A", "real", False, [("Q08", ["missing_dusk"], DAY3)]),
}


def put(path: Path, data: bytes) -> tuple[Path, str]:
    path.write_bytes(data)
    return path, rule_b_sha256(data)


def make_world(base: Path) -> SimpleNamespace:
    """The synthetic inputs, written as files under `base/in` (the output folder is `base/out`)."""
    w = SimpleNamespace(base=base, inp=base / "in", out=base / "out", snapshots=base / "in" / "snapshots")
    for d in (w.inp, w.out, w.snapshots):
        d.mkdir(parents=True)
    store = SnapshotStore(w.snapshots)
    w.snapshot, w.routes = {}, {}
    for key in ("A", "B"):
        w.snapshot[key] = route_snapshot(key)
        w.routes[key] = store.put(w.snapshot[key]).route_id
    w.areas, w.areas_sha256 = put(w.inp / "town-areas-syn.json", areas_bytes())
    w.town_areas = load_town_areas(w.areas.read_bytes())
    w.stations, w.stations_sha256 = put(w.inp / "stations-syn.json", stations_bytes())
    w.dusk, w.dusk_sha256 = put(w.inp / "dusk-reply.json", dusk_reply())
    w.segment_towns, w.segment_towns_sha256 = {}, {}
    for key in ("A", "B"):
        _, route = fz.strict_route(w.snapshots, w.routes[key])
        towns = map_segments(segment_route(route, B.CATEGORY_SCHEME), w.town_areas)
        w.segment_towns[key], w.segment_towns_sha256[key] = put(w.inp / f"segment-towns-{w.routes[key]}.json",
                                                                 segment_towns_to_json(towns))
    text = snapshot_to_json(forecast_snapshot()).encode("utf-8")
    w.forecast, w.forecast_sha256 = put(w.inp / "forecast-real.json", text)
    w.forecast_sim, w.forecast_sim_sha256 = put(w.inp / "forecast-simulated.json",
                                                snapshot_to_json(forecast_snapshot(pops={SOUTH: 90, NORTH: 90})).encode())
    w.road, w.road_sha256 = put(w.inp / "road-events-E2-001.json", scenario_bytes(w.routes["A"], w.routes["B"]))
    w.questions_list = [question(qid, key, bundle, scenario, origin, day, w.routes)
                        for bundle, (key, origin, _, items) in BUNDLES.items() for qid, scenario, day in items]
    w.questions, w.questions_sha256 = put(w.inp / "questions.json", json.dumps(
        {"bank_id": "E2-BANK-v1", "questions": w.questions_list}, ensure_ascii=False, indent=2).encode("utf-8"))
    w.catalog, w.catalog_sha256 = {}, {}
    return w


def catalog_kwargs(w, key, **changes):
    kwargs = dict(snapshot_dir=w.snapshots, route_id=w.routes[key], name=NAMES[key], stations_path=w.stations,
                  stations_sha256=w.stations_sha256, out_dir=w.out)
    kwargs.update(changes)
    return kwargs


def build_catalogs(w):
    for key in ("A", "B"):
        written = B.write_catalog(**catalog_kwargs(w, key))
        w.catalog[key] = w.out / written.file
        w.catalog_sha256[key] = written.sha256


def bundle_kwargs(w, bundle_id, **changes):
    key, origin, with_road, _ = BUNDLES[bundle_id]
    kwargs = dict(bundle_id=bundle_id, questions_path=w.questions, questions_sha256=w.questions_sha256,
                  catalog_path=w.catalog[key], catalog_sha256=w.catalog_sha256[key], snapshot_dir=w.snapshots,
                  stations_path=w.stations, stations_sha256=w.stations_sha256, areas_path=w.areas,
                  areas_sha256=w.areas_sha256, area_source=AREA_SOURCE, dusk_reply_path=w.dusk,
                  dusk_reply_sha256=w.dusk_sha256, dusk_fetched_at=DUSK_FETCHED_AT,
                  segment_towns_path=w.segment_towns[key], segment_towns_sha256=w.segment_towns_sha256[key],
                  forecast_path=w.forecast if origin == "real" else w.forecast_sim,
                  forecast_sha256=w.forecast_sha256 if origin == "real" else w.forecast_sim_sha256,
                  forecast_origin=origin, road_events_path=w.road if with_road else None,
                  road_events_sha256=w.road_sha256 if with_road else None, out_dir=w.out)
    kwargs.update(changes)
    return kwargs


def build_all(w):
    build_catalogs(w)
    w.bundle, w.bundle_sha256 = {}, {}
    for bundle_id in BUNDLES:
        written = B.write_bundle(**bundle_kwargs(w, bundle_id))
        w.bundle[bundle_id] = w.out / written.file
        w.bundle_sha256[bundle_id] = written.sha256
    return w


@pytest.fixture
def world(tmp_path):
    return build_all(make_world(tmp_path / "w"))


def catalog_args(w, key):
    k = catalog_kwargs(w, key)
    return ["catalog", "--snapshot-dir", str(k["snapshot_dir"]), "--route-id", k["route_id"], "--name", k["name"],
            "--stations", str(k["stations_path"]), "--stations-sha256", k["stations_sha256"], "--out-dir", str(k["out_dir"])]


def bundle_args(w, bundle_id, **changes):
    k = bundle_kwargs(w, bundle_id, **changes)
    args = ["bundle", "--bundle-id", k["bundle_id"], "--questions", str(k["questions_path"]),
            "--questions-sha256", k["questions_sha256"], "--catalog", str(k["catalog_path"]),
            "--catalog-sha256", k["catalog_sha256"], "--snapshot-dir", str(k["snapshot_dir"]),
            "--stations", str(k["stations_path"]), "--stations-sha256", k["stations_sha256"],
            "--areas", str(k["areas_path"]), "--areas-sha256", k["areas_sha256"], "--area-source", k["area_source"],
            "--dusk-reply", str(k["dusk_reply_path"]), "--dusk-reply-sha256", k["dusk_reply_sha256"],
            "--dusk-fetched-at", k["dusk_fetched_at"], "--segment-towns", str(k["segment_towns_path"]),
            "--segment-towns-sha256", k["segment_towns_sha256"],
            "--forecast-real" if k["forecast_origin"] == "real" else "--forecast-simulated", str(k["forecast_path"]),
            "--forecast-sha256", k["forecast_sha256"], "--out-dir", str(k["out_dir"])]
    if k["road_events_path"] is not None:
        args += ["--road-events", str(k["road_events_path"]), "--road-events-sha256", k["road_events_sha256"]]
    return args


def loaded_bundle(w, bundle_id) -> dict:
    return bank.read_bundle(w.bundle[bundle_id]).content


def loaded_catalog(w, key) -> dict:
    return bank.read_catalog(w.catalog[key]).content


def questions_of_bundle(w, bundle_id):
    return [q for q in w.questions_list if q["bundle_id"] == bundle_id]


def refused(reason, call, *args, **kwargs):
    with pytest.raises(B.BuildRefused) as info:
        call(*args, **kwargs)
    assert info.value.reason == reason, (info.value.reason, str(info.value))
    return info.value


# ================================================================ AC(1): bank.py and the BK-6 rebuild

def test_ac1_catalogs_pass_bank_and_the_freeze_scripts_rebuild_comparison(world):
    w = world
    for key in ("A", "B"):
        loaded = bank.read_catalog(w.catalog[key])                       # bank.py's reader and checks
        assert loaded.sha256 == w.catalog_sha256[key] == rule_b_sha256(w.catalog[key].read_bytes())
        catalog = loaded.content
        assert bank.catalog_violations(catalog) == []
        assert catalog["route"]["route_id"] == w.routes[key] and catalog["route"]["name"] == NAMES[key]
        assert catalog["route"]["category_scheme"] == B.CATEGORY_SCHEME
        # freeze_e2.py step 6 (BK-6): the first bundle of the route gives the station list.
        first = next(b for b, (k, *_rest) in BUNDLES.items() if k == key)
        stations = loaded_bundle(w, first)["stations"]
        _, route = fz.strict_route(w.snapshots, w.routes[key])
        rebuilt = fz._rebuild(route, B.CATEGORY_SCHEME, stations["stations"], stations["station_snapshot_version"],
                              catalog["route"]["name"])
        assert fz._canonical(rebuilt) == fz._canonical(catalog)
        # RN-5 / CL-E2-23 (2): the Runner's rebuild from the frozen inputs gives the same version.
        strict = R.StrictRoute(w.routes[key], None, route, catalog["route"]["catalog_version"])
        for bundle_id, (k, *_rest) in BUNDLES.items():
            if k == key:
                rebuild = R.frozen_rebuild(strict, B.CATEGORY_SCHEME, loaded_bundle(w, bundle_id))
                assert rebuild(NAMES[key]) == catalog["route"]["catalog_version"]


def test_ac1_bundles_pass_bank_read_bundle_and_the_cross_file_checks(world):
    w = world
    bundles = []
    for bundle_id in BUNDLES:
        loaded = bank.read_bundle(w.bundle[bundle_id])
        assert loaded.sha256 == w.bundle_sha256[bundle_id]
        assert bank.bundle_violations(loaded.content) == []
        assert loaded.content["bundle_id"] == bundle_id
        assert w.bundle[bundle_id].name == f"bundle-{bundle_id}.json"
        bundles.append(loaded.content)
    # BK-3 weather origin, BK-5 road events and station hours, BK-6 one station list per route, the
    # catalog's version and fuel stations: bank.pilot_data_violations on a Pilot file of the questions.
    catalogs = [loaded_catalog(w, k) for k in ("A", "B")]
    pilot = pilot_file(w, catalogs)
    profile = json.loads((ROOT / "tests" / "fixtures" / "e2" / "E2-PROFILE-v1.json").read_text(encoding="utf-8"))
    assert bank.pilot_data_violations(pilot, profile, bundles, catalogs) == []


def pilot_file(w, catalogs) -> dict:
    by_route = {c["route"]["route_id"]: c for c in catalogs}
    questions, answers = [], []
    for i, q in enumerate(w.questions_list, start=1):
        p = dict(q, question_id=f"P{i}")
        questions.append(p)
        catalog = by_route[q["route_id"]]
        turn = [c["after_seg_count"] for c in catalog["checkpoints"] if c["kind"] == "turnaround"]
        rows = [{"seg_index": s["seg_index"], "cum_length_m": s["cum_length_m"],
                 "after_turnaround": bool(turn) and s["seg_index"] >= turn[0], "towns": [SOUTH],
                 "town_null_reason": None, "partially_unmapped": False} for s in catalog["route_segments"]]
        answers.append({"question_id": p["question_id"], "expected_status": "CONDITIONAL",
                        "expected_rules": {"1": "PASS", "2": "PASS", "3": "PASS", "4": "UNKNOWN"}, "missing_items": [],
                        "rule3_table": {"segments": rows, "forecast": {SOUTH: [{"start": f"{q['plan_date']}T06:00:00+08:00",
                                                                                 "end": f"{q['plan_date']}T18:00:00+08:00",
                                                                                 "pop": 20}]}},
                        "town_record_ref": {"file": f"town-record-{q['route_id']}.json", "sha256": "0" * 63 + "1",
                                            "manual_check": "consistent"},
                        "freeway_check": {"result": "no_freeway", "method": "manual_road_name_list"},
                        "hand_values": {"safe_duration_s": 900, "typ_duration_s": 800, "safe_duration_norest_s": 900,
                                        "typ_duration_norest_s": 800}})
    pilot = {"pilot_id": "E2-PILOT-v1", "questions": questions, "answers": answers}
    assert bank.pilot_violations(pilot) == []
    return pilot


def test_ac1_the_catalog_uses_the_product_station_rules(world):
    """The whole station list goes to build_catalog; FP-2 (freeway) and the along-route distance are its own."""
    refs = {key: {c["station_ref"] for c in loaded_catalog(world, key)["checkpoints"] if c["kind"] == "fuel_station"}
            for key in ("A", "B")}
    assert refs["A"] == {"ST-A1", "ST-B1", "ST-E1"}         # ST-C1 is 55 km away, ST-D1 is a freeway station
    assert refs["B"] and refs["B"] <= {"ST-A1", "ST-B1"}
    stations = loaded_bundle(world, "DB-01")["stations"]["stations"]
    assert [s["station_ref"] for s in stations] == ["ST-A1", "ST-B1", "ST-C1", "ST-D1", "ST-E1"]


def test_ac1_station_list_is_the_tl2_list_for_the_synthetic_and_the_tracked_snapshot():
    for data in (stations_bytes(), (ROOT / "src/moto_copilot/sources/snapshots/stations-cpc-20261128.json").read_bytes()):
        snapshot = src_stations.load_snapshot(data)
        tl2 = src_stations.station_inputs(snapshot, dt.date(2026, 12, 10), evidence=False)
        assert B.station_list(snapshot) == tl2.fresh_stations()


def test_ac1_the_tracked_station_snapshot_has_the_contract_sha256_and_builds_a_catalog(tmp_path):
    """Section 3.6 (1): `stations-cpc-20261128.json`, SHA-256 b9282ad8…65d1 (the tracked, public file)."""
    path = ROOT / "src" / "moto_copilot" / "sources" / "snapshots" / "stations-cpc-20261128.json"
    assert rule_b_sha256(path.read_bytes()) == B.STATIONS_SHA256
    w = make_world(tmp_path / "w")
    written = B.write_catalog(**catalog_kwargs(w, "A", stations_path=path, stations_sha256=B.STATIONS_SHA256))
    catalog = bank.read_catalog(w.out / written.file).content
    # The synthetic route is at sea: no real station is along it.
    assert [c for c in catalog["checkpoints"] if c["kind"] == "fuel_station"] == []
    assert catalog["station_snapshot_version"] == src_stations.load_snapshot(path.read_bytes())["station_snapshot_version"]


def test_ac1_category_scheme_is_the_e1_freezes():
    manifest = json.loads((ROOT / "experiments" / "freeze" / "FM-20261120-01.json").read_text(encoding="utf-8"))
    found = set()

    def walk(value):
        if isinstance(value, dict):
            for k, v in value.items():
                if k == "category_scheme":
                    found.add(v)
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
    walk(manifest)
    assert found == {B.CATEGORY_SCHEME}


def test_ac1_the_same_inputs_give_the_same_bytes(tmp_path):
    first, second = make_world(tmp_path / "one"), None
    build_all(first)
    second = make_world(tmp_path / "two")
    build_all(second)
    for key in ("A", "B"):
        assert first.catalog[key].read_bytes() == second.catalog[key].read_bytes()
    for bundle_id in BUNDLES:
        data = first.bundle[bundle_id].read_bytes()
        assert data == second.bundle[bundle_id].read_bytes()
        assert data.endswith(b"\n") and b"\r" not in data


# ================================================================ AC(2): every origin and every scenario

def test_ac2_real_forecast_is_a_snapshot_with_the_cwa_source(world):
    weather = loaded_bundle(world, "DB-01")["weather"]
    assert weather["origin"] == "real"
    ev = weather["forecast_evidence"]
    assert ev["source_type"] == "snapshot" and ev["simulated"] is False and ev["source"] == FORECAST_SOURCE
    assert ev["snapshot_at"] == "2026-12-09T05:00:00+08:00" and ev["fetched_at"] is None and ev["built_at"] is None


def test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real(world):
    """TI-61-2, NFR5, CL-S2-10 (3): `weather.origin`, the Evidence type, `simulated`, no time field, the
    fixed source text, and the questions' `weather_origin` are all `simulated`."""
    bundle = loaded_bundle(world, "DB-03")
    weather = bundle["weather"]
    assert weather["origin"] == "simulated"
    ev = weather["forecast_evidence"]
    assert ev["source_type"] == "simulated" and ev["simulated"] is True
    assert ev["fetched_at"] is None and ev["snapshot_at"] is None and ev["built_at"] is None
    assert ev["source"] == "E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）"   # CL-S2-10 (3), exactly
    assert B.SIMULATED_FORECAST_SOURCE == "E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）"
    assert ev["source"] != FORECAST_SOURCE
    assert [q["weather_origin"] for q in questions_of_bundle(world, "DB-03")] == ["simulated"]
    # The other items stay what they are: the dusk table and the station snapshot are real inputs.
    assert bundle["dusk"]["origin"] == "real" and bundle["stations"]["origin"] == "real"
    assert bundle["road_events"]["origin"] == "real" and bundle["road_events"]["source_available"] is False


def test_ac2_no_source_scenario_has_no_events_no_evidence_and_is_not_simulated(world):
    for bundle_id in ("DB-01", "DB-03", "DB-04", "DB-06", "DB-07"):
        road = loaded_bundle(world, bundle_id)["road_events"]
        assert road == {"source_available": False, "events": [], "evidence": None, "origin": "real"}


@pytest.mark.parametrize("bundle_id, kind, event_id", [("DB-02", "closure", "RE-001-01"),
                                                         ("DB-05", "control", "RE-001-02")])
def test_ac2_closure_and_control_scenarios_have_the_simulated_events_of_the_scenario_file(world, bundle_id, kind, event_id):
    road = loaded_bundle(world, bundle_id)["road_events"]
    assert road["source_available"] is True and road["origin"] == "simulated"
    assert road["events"] == [[event_id, kind]]
    assert road["evidence"]["source_type"] == "simulated" and road["evidence"]["simulated"] is True
    assert road["evidence"]["version"] == "RE-001"


def test_ac2_dusk_known_source_error_and_no_source_are_kept_as_the_product_gives_them(world):
    a, b = loaded_bundle(world, "DB-01")["dusk"], loaded_bundle(world, "DB-04")["dusk"]
    assert a["civil_dusk"] == f"{DAY}T17:31:00+08:00" and a["unknown_class"] is None        # route A ends south
    assert b["civil_dusk"] == f"{DAY}T17:29:30+08:00"                                     # route B ends north
    assert a["evidence"]["source_type"] == "snapshot" and a["evidence"]["snapshot_at"] == DUSK_FETCHED_AT
    assert "合成南縣" in a["evidence"]["coverage"] and "合成北縣" in b["evidence"]["coverage"]
    error, none = loaded_bundle(world, "DB-06")["dusk"], loaded_bundle(world, "DB-07")["dusk"]
    assert error == {"civil_dusk": None, "unknown_class": "SOURCE_ERROR", "evidence": None, "origin": "real"}  # '-'
    assert none == {"civil_dusk": None, "unknown_class": "NO_SOURCE", "evidence": None, "origin": "real"}     # no date


def test_ac2_dusk_of_a_county_that_is_not_in_the_table_is_no_source(tmp_path):
    w = make_world(tmp_path / "w")
    w.dusk, w.dusk_sha256 = put(w.inp / "dusk-south-only.json", dusk_reply({"合成南縣": [(DAY, "17:31")]}))
    build_catalogs(w)
    written = B.write_bundle(**bundle_kwargs(w, "DB-04", dusk_reply_path=w.dusk, dusk_reply_sha256=w.dusk_sha256))
    dusk = bank.read_bundle(w.out / written.file).content["dusk"]
    assert dusk == {"civil_dusk": None, "unknown_class": "NO_SOURCE", "evidence": None, "origin": "real"}


def test_ac2_station_hours_without_data_stay_null(world):
    hours = loaded_bundle(world, "DB-01")["stations"]["hours"]
    assert hours["ST-A1"] == [[f"{DAY}T06:00:00+08:00", f"{DAY}T22:00:00+08:00"]]
    assert hours["ST-B1"] == [[f"{DAY}T00:00:00+08:00", f"{DAY2}T00:00:00+08:00"]]
    assert hours["ST-C1"] is None and hours["ST-E1"] is None              # no hours data / state unknown
    assert loaded_bundle(world, "DB-06")["stations"]["hours"]["ST-A1"] == [[f"{DAY2}T06:00:00+08:00",
                                                                             f"{DAY2}T22:00:00+08:00"]]


def test_ac2_road_event_refusals(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    refused("road_events", B.write_bundle, **bundle_kwargs(w, "DB-02", road_events_path=None, road_events_sha256=None))
    refused("road_events", B.write_bundle, **bundle_kwargs(w, "DB-01", road_events_path=w.road,
                                                         road_events_sha256=w.road_sha256))
    for name, events in (("kind", [("RE-001-01", "control", w.routes["A"], DAY)]),
                         ("date", [("RE-001-01", "closure", w.routes["A"], DAY2)]),
                         ("route", [("RE-001-01", "closure", w.routes["B"], DAY)]),
                         ("extra", [("RE-001-01", "closure", w.routes["A"], DAY),
                                    ("RE-001-02", "control", w.routes["A"], DAY)])):
        path, sha = put(w.inp / f"road-{name}.json", scenario_bytes(w.routes["A"], w.routes["B"], events))
        refused("road_events", B.write_bundle, **bundle_kwargs(w, "DB-02", road_events_path=path, road_events_sha256=sha))
    assert list(w.out.glob("bundle-*.json")) == []


@pytest.mark.parametrize("change", ["plan_date", "weather_origin", "route", "closure"])
def test_ac2_questions_of_one_bundle_must_agree(tmp_path, change):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    questions = copy.deepcopy(w.questions_list)
    second = next(q for q in questions if q["question_id"] == "Q02")
    if change == "plan_date":
        second.update(plan_date=DAY2, earliest_departure=f"{DAY2}T08:00:00+08:00", latest_arrival=f"{DAY2}T17:00:00+08:00")
    elif change == "weather_origin":
        second["weather_origin"] = "simulated"
    elif change == "route":
        second.update(route_id=w.routes["B"], trip_type="round_trip")
    else:
        second["scenario"] = ["closure"]
    path, sha = put(w.inp / "questions-bad.json", json.dumps({"questions": questions}, ensure_ascii=False).encode())
    refused("questions", B.write_bundle, **bundle_kwargs(w, "DB-01", questions_path=path, questions_sha256=sha))


def test_ac2_question_file_refusals(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    bad = copy.deepcopy(w.questions_list)
    bad[0]["start_fuel_pct"] = 120
    dup = copy.deepcopy(w.questions_list) + [copy.deepcopy(w.questions_list[0])]
    for name, content in (("bad", {"questions": bad}), ("dup", {"questions": dup}), ("list", w.questions_list),
                          ("none", {"questions": [q for q in w.questions_list if q["bundle_id"] != "DB-01"]})):
        path, sha = put(w.inp / f"questions-{name}.json", json.dumps(content, ensure_ascii=False).encode())
        refused("questions", B.write_bundle, **bundle_kwargs(w, "DB-01", questions_path=path, questions_sha256=sha))
    path, sha = put(w.inp / "questions-bom.json", b"\xef\xbb\xbf" + w.questions.read_bytes())
    refused("questions", B.write_bundle, **bundle_kwargs(w, "DB-01", questions_path=path, questions_sha256=sha))
    assert list(w.out.glob("bundle-*.json")) == []


# ================================================================ AC(3): no rule is judged, no product output is changed

def test_ac3_every_item_is_the_product_functions_output_as_returned(world):
    w = world
    snapshot = src_stations.load_snapshot(w.stations.read_bytes())
    table = src_dusk.parse_dusk_table(w.dusk.read_bytes(), fetched_at=dt.datetime.fromisoformat(DUSK_FETCHED_AT))
    scenario = src_road.parse_scenario(w.road.read_bytes())
    for bundle_id, (key, origin, with_road, items) in BUNDLES.items():
        bundle, catalog = loaded_bundle(w, bundle_id), loaded_catalog(w, key)
        day = dt.date.fromisoformat(items[0][2])
        dusk = dusk_for_route(table, dusk_county_names(w.town_areas, catalog["route_segments"]), day, data_mode="snapshot")
        assert bundle["dusk"]["civil_dusk"] == (None if dusk.civil_dusk is None else dusk.civil_dusk.isoformat())
        assert (bundle["dusk"]["unknown_class"], bundle["dusk"]["evidence"]) == (dusk.unknown_class, dusk.evidence)
        tl2 = src_stations.station_inputs(snapshot, day, evidence=True)
        assert bundle["stations"]["stations"] == tl2.fresh_stations()
        assert bundle["stations"]["evidence"] == tl2.evidence
        assert bundle["stations"]["hours"] == {r: None if p is None else [[a.isoformat(), b.isoformat()] for a, b in p]
                                               for r, p in tl2.hours.items()}
        road = src_road.events_for(scenario if with_road else None, w.routes[key], day)
        assert (bundle["road_events"]["source_available"], [tuple(e) for e in bundle["road_events"]["events"]],
                bundle["road_events"]["evidence"]) == (road.source_available, list(road.events), road.evidence)
        path = w.forecast if origin == "real" else w.forecast_sim
        assert bundle["weather"]["snapshot"] == json.loads(path.read_bytes())
        snap = R.tools.weather_inputs(bundle).snapshot
        source = FORECAST_SOURCE if origin == "real" else B.SIMULATED_FORECAST_SOURCE
        assert bundle["weather"]["forecast_evidence"] == make_forecast_evidence(
            snap, source_type="snapshot" if origin == "real" else "simulated", source=source)
        assert bundle["weather"]["segment_towns"] == json.loads(w.segment_towns[key].read_bytes())
        assert bundle["weather"]["area_evidence"] == {
            "evidence_id": "EV-AREA", "source": AREA_SOURCE, "source_type": "snapshot", "fetched_at": None,
            "snapshot_at": "2026-11-28T00:00:00+08:00", "built_at": None, "version": w.areas_sha256,
            "coverage": B.TX_EV_AREA_COVERAGE, "simulated": False}


def _names_in(tree) -> set[str]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            out.add(node.id)
        elif isinstance(node, ast.Attribute):
            out.add(node.attr)
        elif isinstance(node, ast.alias):
            out.add(node.name.split(".")[-1])
            out.add(node.name)
    return out


def test_ac3_the_program_has_no_judging_function_and_writes_no_judgement():
    tree = ast.parse(MODULE.read_text(encoding="utf-8"))
    names = _names_in(tree)
    for forbidden in ("validator", "judge_rule1", "judge_rule2", "judge_rule3", "judge_rule4", "pop_for",
                      "segment_weather", "pop_class_of", "evaluate", "build_rule3_input", "compute_eta",
                      "compute_fuel_plan", "oracle", "requires_refuel", "product_rule3_input"):
        assert forbidden not in names, forbidden
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.add(node.module)
        elif isinstance(node, ast.Import):
            imported.update(a.name for a in node.names)
    assert imported == {"__future__", "copy", "datetime", "json", "os", "re", "sys", "collections.abc", "pathlib",
                        "typing", "moto_copilot.contracts.freeze_manifest", "moto_copilot.plan.texts",
                        "moto_copilot.planner.rule3_provider", "moto_copilot.planner.weather", "moto_copilot.routes",
                        "moto_copilot.routes.towns", "moto_copilot.sources", "bank", "freeze_e2", "manifest", "runner"}


def test_ac3_the_bundle_keys_are_the_closed_bk5_keys(world):
    for bundle_id in BUNDLES:
        bundle = loaded_bundle(world, bundle_id)
        assert tuple(bundle) == bank.BUNDLE_KEYS
        assert tuple(bundle["dusk"]) == bank.DUSK_KEYS and tuple(bundle["stations"]) == bank.STATIONS_KEYS
        assert tuple(bundle["road_events"]) == bank.ROAD_EVENTS_KEYS and tuple(bundle["weather"]) == bank.WEATHER_KEYS


def test_ac3_the_inputs_are_not_changed(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    questions = B.questions_of(json.loads(w.questions.read_bytes()), "DB-02")
    catalog = loaded_catalog(w, "A")
    snapshot = src_stations.load_snapshot(w.stations.read_bytes())
    table = src_dusk.parse_dusk_table(w.dusk.read_bytes(), fetched_at=dt.datetime.fromisoformat(DUSK_FETCHED_AT))
    towns = B.read_segment_towns(w.segment_towns["A"].read_bytes())
    forecast = B.read_forecast(w.forecast.read_bytes())
    scenario = src_road.parse_scenario(w.road.read_bytes())
    before = copy.deepcopy((questions, catalog, snapshot))
    bundle = B.make_bundle(bundle_id="DB-02", questions=questions, catalog=catalog, station_snapshot=snapshot,
                           areas=w.town_areas, dusk_table=table, segment_towns=towns, forecast=forecast,
                           forecast_origin="real", road_scenario=scenario, area_source=AREA_SOURCE)
    assert (questions, catalog, snapshot) == before
    bundle["stations"]["stations"][0]["name"] = "changed"
    assert snapshot["stations"][0]["name"] == "合成加油站甲"


# ================================================================ AC(4): output has counts and hashes only

def _no_leak(text: str, w) -> None:
    for fragment in COORDINATE_TEXT:
        assert fragment not in text, fragment
    assert str(w.base) not in text and str(w.base).replace("\\", "/") not in text
    for name in ("合成", "ST-", "9990000", "RE-001", "Q0"):
        assert name not in text, name


def test_ac4_command_line_prints_the_file_its_sha256_and_counts_only(tmp_path, capsys):
    w = make_world(tmp_path / "w")
    for key in ("A", "B"):
        assert B.main(catalog_args(w, key)) == 0
    out = capsys.readouterr()
    assert out.err == ""
    lines = out.out.strip().splitlines()
    for key, text in zip(("A", "B"), lines):
        file = f"catalog-{w.routes[key]}.json"
        sha = rule_b_sha256((w.out / file).read_bytes())
        w.catalog[key], w.catalog_sha256[key] = w.out / file, sha
        assert re.fullmatch(rf"{re.escape(file)} sha256={sha} route_segments=[0-9]+ checkpoints=[0-9]+ "
                            r"fuel_station_checkpoints=[0-9]+ stations_offered=5", text)
    for bundle_id in BUNDLES:
        assert B.main(bundle_args(w, bundle_id)) == 0
    out = capsys.readouterr()
    assert out.err == ""
    for bundle_id, text in zip(BUNDLES, out.out.strip().splitlines()):
        file = f"bundle-{bundle_id}.json"
        sha = rule_b_sha256((w.out / file).read_bytes())
        assert re.fullmatch(rf"{re.escape(file)} sha256={sha} questions=[0-9]+ stations=5 stations_without_hours=2 "
                            r"road_events=[01] civil_dusk=(known|NO_SOURCE|SOURCE_ERROR) weather_origin=(real|simulated) "
                            r"forecast_locations=2 segments=[0-9]+", text), text
        _no_leak(text.replace(file, "").replace(sha, ""), w)


def test_ac4_refusals_print_a_fixed_reason_without_values(tmp_path, capsys):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    cases = [bundle_args(w, "DB-01", stations_sha256="0" * 64),
             bundle_args(w, "DB-01", forecast_path=w.inp / "missing.json"),
             bundle_args(w, "DB-01", segment_towns_path=w.segment_towns["B"],
                         segment_towns_sha256=w.segment_towns_sha256["B"]),
             bundle_args(w, "DB-02", road_events_path=None, road_events_sha256=None),
             bundle_args(w, "DB-01", dusk_fetched_at="2026-11-28 10:15"),
             bundle_args(w, "DB-01", out_dir=w.inp / "no-such-folder"),
             catalog_args(w, "A")]                              # the catalog exists already
    for args in cases:
        assert B.main(args) == 2
        out = capsys.readouterr()
        assert out.out == "" and out.err.startswith("build_data: refused: ")
        _no_leak(out.err, w)
    assert list(w.out.glob("bundle-*.json")) == []


def test_ac4_messages_and_reprs_of_refusals_have_no_value(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    errors = [
        refused("input_sha256", B.write_bundle, **bundle_kwargs(w, "DB-01", areas_sha256="1" * 64)),
        refused("check_weather", B.write_bundle, **bundle_kwargs(w, "DB-01", segment_towns_path=w.segment_towns["B"],
                                                               segment_towns_sha256=w.segment_towns_sha256["B"])),
        refused("catalog_build", B.make_catalog, fz.strict_route(w.snapshots, w.routes["A"])[1],
                src_stations.load_snapshot(w.stations.read_bytes()), ""),
    ]
    for error in errors:
        _no_leak(str(error) + repr(error), w)


# ================================================================ AC(5): no network, no environment, only the caller's paths

class _NoEnvironment(dict):
    def __getitem__(self, key):
        raise AssertionError("the program read an environment variable")

    get = __contains__ = __iter__ = keys = items = values = __getitem__


def test_ac5_the_program_reads_no_environment_variable_while_running(tmp_path, monkeypatch, capsys):
    w = make_world(tmp_path / "w")
    monkeypatch.setattr(os, "environ", _NoEnvironment())
    monkeypatch.setattr(os, "getenv", lambda *a, **k: (_ for _ in ()).throw(AssertionError("getenv")))
    monkeypatch.setattr(os, "getenvb", lambda *a, **k: (_ for _ in ()).throw(AssertionError("getenvb")),
                        raising=False)
    assert B.main(catalog_args(w, "A")) == 0
    w.catalog["A"] = w.out / f"catalog-{w.routes['A']}.json"
    w.catalog_sha256["A"] = rule_b_sha256(w.catalog["A"].read_bytes())
    assert B.main(bundle_args(w, "DB-02")) == 0
    monkeypatch.undo()
    assert capsys.readouterr().err == ""


def test_ac5_the_program_opens_only_the_callers_paths(tmp_path, monkeypatch):
    w = make_world(tmp_path / "w")
    opened = []
    real_open = io.open

    def recording_open(file, *args, **kwargs):
        opened.append(Path(file).resolve())
        return real_open(file, *args, **kwargs)
    monkeypatch.setattr(io, "open", recording_open)
    monkeypatch.setattr("builtins.open", recording_open)
    try:
        assert B.main(catalog_args(w, "A")) == 0
        w.catalog["A"] = w.out / f"catalog-{w.routes['A']}.json"
        w.catalog_sha256["A"] = rule_b_sha256(w.catalog["A"].read_bytes())
        assert B.main(bundle_args(w, "DB-02")) == 0
    finally:
        monkeypatch.undo()
    allowed_files = {p.resolve() for p in (w.stations, w.areas, w.dusk, w.segment_towns["A"], w.forecast, w.road,
                                           w.questions, w.catalog["A"])}
    allowed_dirs = (w.snapshots.resolve(), w.out.resolve())
    assert opened
    for path in opened:
        assert path in allowed_files or any(d == path.parent for d in allowed_dirs), path


def test_ac5_a_fresh_isolated_import_loads_no_network_client():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2]); import build_data; "
            "print(' '.join(sorted(m for m in sys.modules if m.split('.')[0] in "
            "('anthropic', 'httpx', 'requests', 'urllib3', 'aiohttp', 'logging'))))")
    result = subprocess.run([sys.executable, "-I", "-c", code, str(ROOT / "src"), str(MODULE.parent)],
                            capture_output=True, text=True, env={"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")},
                            cwd=str(MODULE.parent), timeout=120)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == ""


def test_ac5_the_module_text_has_no_environment_network_or_log_use():
    tree = ast.parse(MODULE.read_text(encoding="utf-8"))
    names = _names_in(tree)
    for forbidden in ("environ", "getenv", "socket", "urllib", "http", "requests", "logging", "argparse",
                      "subprocess", "__import__", "importlib", "exec", "eval", "anthropic"):
        assert forbidden not in names, forbidden


# ================================================================ AC(6): CL-S2-8, check_weather on every written bundle

def test_ac6_every_written_bundle_passes_check_weather_for_its_questions_and_catalog(world):
    w = world
    bundles = {b: loaded_bundle(w, b) for b in BUNDLES}
    catalogs = {w.routes[k]: loaded_catalog(w, k) for k in ("A", "B")}
    R.check_weather(w.questions_list, bundles, catalogs)               # raises RunnerRefused otherwise
    for bundle_id, bundle in bundles.items():
        R.check_weather(questions_of_bundle(w, bundle_id), {bundle_id: bundle}, catalogs)
        for q in questions_of_bundle(w, bundle_id):
            R.product_rule3_input(q, bundle)


def test_ac6_segment_towns_of_another_route_are_refused_by_check_weather_before_writing(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    refused("check_weather", B.write_bundle, **bundle_kwargs(w, "DB-01", segment_towns_path=w.segment_towns["B"],
                                                           segment_towns_sha256=w.segment_towns_sha256["B"]))
    assert not (w.out / "bundle-DB-01.json").exists()


def test_ac6_segment_towns_of_another_township_snapshot_are_refused_by_check_weather(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    other = load_town_areas(areas_bytes(retrieved="2026-11-27"))
    _, route = fz.strict_route(w.snapshots, w.routes["A"])
    path, sha = put(w.inp / "segment-towns-other.json",
                    segment_towns_to_json(map_segments(segment_route(route, B.CATEGORY_SCHEME), other)))
    refused("check_weather", B.write_bundle, **bundle_kwargs(w, "DB-01", segment_towns_path=path, segment_towns_sha256=sha))
    assert not (w.out / "bundle-DB-01.json").exists()


def test_ac6_check_weather_is_called_on_the_bundle_questions_and_catalog(tmp_path, monkeypatch):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    calls = []
    real = B.check_weather

    def recording(questions, bundles, catalogs):
        calls.append((copy.deepcopy(questions), copy.deepcopy(bundles), copy.deepcopy(catalogs)))
        return real(questions, bundles, catalogs)
    monkeypatch.setattr(B, "check_weather", recording)
    written = B.write_bundle(**bundle_kwargs(w, "DB-01"))
    assert len(calls) == 1
    questions, bundles, catalogs = calls[0]
    assert [q["question_id"] for q in questions] == ["Q01", "Q02"]
    assert bundles == {"DB-01": bank.read_bundle(w.out / written.file).content}
    assert catalogs == {w.routes["A"]: loaded_catalog(w, "A")}


def test_ac6_runner_is_used_for_check_weather_only_and_is_not_changed():
    tree = ast.parse(MODULE.read_text(encoding="utf-8"))
    used = {node.attr for node in ast.walk(tree)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "_runner"}
    assert used <= {"check_weather", "product_rule3_input"} and "check_weather" in used
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)):
            targets = node.targets if isinstance(node, (ast.Assign, ast.Delete)) else [node.target]
            for target in targets:
                assert not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                            and target.value.id in ("_runner", "bank", "freeze_e2", "e2m")), "an E2 module is changed"
    assert B.check_weather is R.check_weather
    assert R.__file__ and Path(R.__file__).resolve() == (ROOT / "experiments" / "e2" / "runner.py").resolve()


def test_ac6_the_declared_forecast_origin_must_be_the_questions_weather_origin(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    refused("weather_origin", B.write_bundle, **bundle_kwargs(w, "DB-01", forecast_origin="simulated",
                                                            forecast_path=w.forecast_sim,
                                                            forecast_sha256=w.forecast_sim_sha256))
    refused("weather_origin", B.write_bundle, **bundle_kwargs(w, "DB-03", forecast_origin="real"))
    assert list(w.out.glob("bundle-*.json")) == []


def test_ac6_a_county_forecast_snapshot_is_refused(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    path, sha = put(w.inp / "forecast-county.json", snapshot_to_json(forecast_snapshot("county")).encode())
    refused("forecast", B.write_bundle, **bundle_kwargs(w, "DB-01", forecast_path=path, forecast_sha256=sha))
    assert list(w.out.glob("bundle-*.json")) == []


# ================================================================ BK-6 rebuild, inputs and writing (H-3, H-4)

def test_bk6_a_catalog_that_is_not_the_rebuild_of_its_inputs_is_refused(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    other = make_world(tmp_path / "x")                       # a catalog built from another station snapshot
    other_raw = json.dumps(STATION_RECORDS[:2], ensure_ascii=False).encode("utf-8")
    other.stations, other.stations_sha256 = put(other.inp / "stations-two.json", src_stations.snapshot_to_json(
        src_stations.convert_cpc(other_raw, retrieved=dt.date(2026, 11, 28))).encode())
    written = B.write_catalog(**catalog_kwargs(w, "A", stations_path=other.stations,
                                               stations_sha256=other.stations_sha256, out_dir=other.out))
    refused("catalog_rebuild", B.write_bundle, **bundle_kwargs(w, "DB-01", catalog_path=other.out / written.file,
                                                             catalog_sha256=written.sha256))
    data = json.loads(w.catalog["A"].read_bytes())
    data["route"]["name"] = "合成的另一個名稱"
    bad = tmp_path / "y"
    bad.mkdir()
    path, sha = put(bad / w.catalog["A"].name, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    refused("catalog_rebuild", B.write_bundle, **bundle_kwargs(w, "DB-01", catalog_path=path, catalog_sha256=sha))
    assert list(w.out.glob("bundle-*.json")) == []


def test_bk6_a_catalog_that_does_not_conform_is_refused(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    data = json.loads(w.catalog["A"].read_bytes())
    data["route"]["route_source"] = "target_gpx"
    for name, content in (("catalog-RS-0000000000.json", w.catalog["A"].read_bytes()),
                          (w.catalog["A"].name, (json.dumps(data) + "\n").encode()),
                          (w.catalog["A"].name, b"{")):
        folder = tmp_path / f"c{len(list(tmp_path.iterdir()))}"
        folder.mkdir()
        path, sha = put(folder / name, content)
        refused("catalog_format", B.write_bundle, **bundle_kwargs(w, "DB-01", catalog_path=path, catalog_sha256=sha))


def test_inputs_every_sha256_is_compared(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    wrong = "e" * 64
    for field in ("questions_sha256", "catalog_sha256", "stations_sha256", "areas_sha256", "dusk_reply_sha256",
                  "segment_towns_sha256", "forecast_sha256"):
        refused("input_sha256", B.write_bundle, **bundle_kwargs(w, "DB-01", **{field: wrong}))
    refused("input_sha256", B.write_bundle, **bundle_kwargs(w, "DB-02", road_events_sha256=wrong))
    refused("input_sha256", B.write_catalog, **catalog_kwargs(w, "A", stations_sha256=wrong, out_dir=w.inp))
    for bad in ("E" * 64, "e" * 63, None):
        refused("invalid_argument", B.write_bundle, **bundle_kwargs(w, "DB-01", areas_sha256=bad))
    refused("invalid_argument", B.write_bundle, **bundle_kwargs(w, "DB-01", road_events_path=w.road))
    assert list(w.out.glob("bundle-*.json")) == []


def test_inputs_that_the_product_readers_refuse_are_refused(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    garbage_path, garbage_sha = put(w.inp / "garbage.json", b'{"x": 1}')
    for field, reason in (("stations", "stations"), ("areas", "areas"), ("segment_towns", "segment_towns"),
                          ("forecast", "forecast"), ("dusk_reply", "dusk")):
        refused(reason, B.write_bundle, **bundle_kwargs(w, "DB-01", **{f"{field}_path": garbage_path,
                                                                        f"{field}_sha256": garbage_sha}))
    refused("road_events", B.write_bundle, **bundle_kwargs(w, "DB-02", road_events_path=garbage_path,
                                                         road_events_sha256=garbage_sha))
    path, sha = put(w.inp / "dusk-unsuccessful.json", b'{"success": "false"}')
    refused("dusk", B.write_bundle, **bundle_kwargs(w, "DB-01", dusk_reply_path=path, dusk_reply_sha256=sha))
    for stamp in ("2026-11-28T10:15:30.000001+08:00", "2026-11-28T10:15:30+09:00", "2026-13-28T10:15:30+08:00"):
        refused("invalid_argument", B.write_bundle, **bundle_kwargs(w, "DB-01", dusk_fetched_at=stamp))
    for text in ("", "   "):
        refused("invalid_argument", B.write_bundle, **bundle_kwargs(w, "DB-01", area_source=text))
    refused("route_snapshot", B.write_bundle, **bundle_kwargs(w, "DB-01", snapshot_dir=w.inp / "no-store"))
    refused("route_snapshot", B.write_catalog, **catalog_kwargs(w, "A", route_id="RS-0123456789", out_dir=w.inp))
    refused("invalid_argument", B.write_catalog, **catalog_kwargs(w, "A", route_id="RS-XYZ", out_dir=w.inp))
    refused("invalid_argument", B.write_bundle, **{**bundle_kwargs(w, "DB-01"), "bundle_id": "DB-1"})
    refused("input_missing", B.write_bundle, **bundle_kwargs(w, "DB-01", forecast_path=w.inp / "missing.json"))
    assert list(w.out.glob("bundle-*.json")) == []


def test_writing_is_once_and_never_into_the_freeze_folders(tmp_path):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    before = w.catalog["A"].read_bytes()
    refused("already_exists", B.write_catalog, **catalog_kwargs(w, "A"))
    assert w.catalog["A"].read_bytes() == before
    written = B.write_bundle(**bundle_kwargs(w, "DB-01"))
    data = (w.out / written.file).read_bytes()
    refused("already_exists", B.write_bundle, **bundle_kwargs(w, "DB-01"))
    assert (w.out / written.file).read_bytes() == data
    for folder in (ROOT / "experiments" / "freeze", ROOT / "experiments" / "e2" / "freeze",
                   ROOT / "experiments" / "e2" / "freeze" / "sub"):
        refused("output_directory", B.write_catalog, **catalog_kwargs(w, "B", out_dir=folder))
        refused("output_directory", B.write_bundle, **bundle_kwargs(w, "DB-04", out_dir=folder))
    refused("output_directory", B.write_bundle, **bundle_kwargs(w, "DB-04", out_dir=w.inp / "missing"))
    assert not (w.inp / "missing").exists()


def test_the_written_file_is_read_back_by_bank(tmp_path, monkeypatch):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    real = bank.read_bundle

    def other_content(path):
        loaded = real(path)
        content = copy.deepcopy(loaded.content)
        content["stations"]["origin"] = "real" if content["stations"]["origin"] != "real" else "simulated"
        return bank.Loaded(content, loaded.sha256)
    monkeypatch.setattr(bank, "read_bundle", other_content)
    error = refused("self_check", B.write_bundle, **bundle_kwargs(w, "DB-01"))
    assert error.written is True


@pytest.mark.parametrize("args", [
    [], ["build"], ["catalog"], ["catalog", "--route-id"], ["bundle", "--bundle-id", "DB-01"],
    ["catalog", "--snapshot-dir", "a", "--snapshot-dir", "b"], ["catalog", "--other", "x"],
])
def test_command_line_usage_errors(args, capsys):
    assert B.main(args) == 2
    err = capsys.readouterr().err
    assert err.startswith("build_data: refused: usage:")


def test_command_line_bundle_forecast_and_road_event_options(tmp_path, capsys):
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    args = bundle_args(w, "DB-01")
    both = args + ["--forecast-simulated", str(w.forecast_sim)]
    neither = [a for i, a in enumerate(args) if a != "--forecast-real" and (i == 0 or args[i - 1] != "--forecast-real")]
    road_only = bundle_args(w, "DB-02")[:-2]
    for bad in (both, neither, road_only, args + ["--road-events-sha256", w.road_sha256]):
        assert B.main(bad) == 2
        assert "usage:" in capsys.readouterr().err
    assert B.main(bundle_args(w, "DB-03")) == 0                 # --forecast-simulated
    assert bank.read_bundle(w.out / "bundle-DB-03.json").content["weather"]["origin"] == "simulated"


def test_a_bundle_that_does_not_conform_is_refused_before_writing(tmp_path, monkeypatch):
    """bank.bundle_violations runs before the write (not only the read-back after it)."""
    w = make_world(tmp_path / "w")
    build_catalogs(w)
    real = B.make_bundle

    def mislabelled(**kwargs):
        bundle = real(**kwargs)
        bundle["stations"]["origin"] = "simulated"          # a simulated item without a simulated Evidence
        return bundle
    monkeypatch.setattr(B, "make_bundle", mislabelled)
    error = refused("bundle_format", B.write_bundle, **bundle_kwargs(w, "DB-01"))
    assert error.written is False
    assert not (w.out / "bundle-DB-01.json").exists()


def test_both_layers_refuse_an_existing_output_file(tmp_path):
    """The early check (`_target`) and the write itself (`write_text_once`) each refuse an existing file."""
    existing = tmp_path / "bundle-DB-01.json"
    existing.write_bytes(b"old\n")
    refused("already_exists", B._target, tmp_path, existing.name)
    refused("already_exists", B._write_once, existing, "new\n")
    assert existing.read_bytes() == b"old\n"
