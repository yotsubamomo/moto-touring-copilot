"""CONF-3 (SPEC-CONF v1 section 6.3; DD-CONF-11): the product's route tools
`moto_copilot.product.route_tools` (`ProductRouteTools`, `placeholder_tools`).

Everything is synthetic (section 6.0, H-2, CL-CONF-3). The world is the CONF-1 world of
tests/product_synthetic.py, written under each test's `tmp_path`: invented positions next to 10 deg N,
20 deg E (open sea, far from Taiwan), invented 2030 times, `合成...` names, the synthetic history store
(`user-01`), a synthetic dusk table, township file, `township` forecast snapshot and road event
scenario (simulated, as every scenario is). The one route is a synthetic engine reply (the engine
double of tests/test_routing_engine.py) adopted and stored once in the world's route snapshot folder;
the target route GPX is bytes generated here. The fuel stations are the tracked station snapshot the
product loads (`Components`); none of them is near this route. Some tests write their own township
file, forecast or scenario into the world before the components are loaded.

A plan runs `planner.run.start_plan` with the product's resolver and route tools and `LlmPlanner`
over the scripted transport of tests/test_integration_pln.py (whose autouse guard also applies here:
no socket connection, no Anthropic client). These results show what the program does with synthetic
inputs and scripted replies only; they are not the language model's behaviour, not results on real
files or ride data and not results of E1 Lite or E2.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import io
import json
import os
import subprocess
import sys
from collections.abc import Mapping
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import product_synthetic as P
import test_integration_pln as integ
import test_routing_engine as eng
from test_integration_pln import no_network_no_llm  # noqa: F401 - the autouse E-4 guard
from moto_copilot.history.store import ProfileStore
from moto_copilot.plan.texts import TX_EV_AREA_COVERAGE
from moto_copilot.planner.form import PlanForm
from moto_copilot.planner.llm import prompts
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.rule3_provider import make_forecast_evidence
from moto_copilot.planner.run import PlanContext, PlanOutcome, start_plan
from moto_copilot.planner.types import (
    ResolvedRoute,
    RouteTools,
    Rule3Input,
    StationInputs,
    check_tool_evidence,
)
from moto_copilot.planner.weather import dusk_county_names, dusk_for_route
from moto_copilot.product import route_tools as RT
from moto_copilot.product.components import load_components
from moto_copilot.product.config import load_config
from moto_copilot.product.resolver import GpxHolder, ProductResolver
from moto_copilot.product.route_tools import (
    AREA_SOURCE,
    PLACEHOLDER_RULE3,
    ROUTE_TOOLS_FAILED,
    ProductRouteTools,
    placeholder_tools,
)
from moto_copilot.routes import towns
from moto_copilot.routes.segmenting import segment_route
from moto_copilot.routing import AdoptedRoute, EngineRouteRequest, SnapshotStore
from moto_copilot.sources import dusk as _dusk
from moto_copilot.sources import forecast as _forecast
from moto_copilot.sources import road_events as _road_events
from moto_copilot.sources.stations import station_inputs

ROOT = Path(__file__).resolve().parents[1]
ROUTE_TOOLS_FILE = ROOT / "src" / "moto_copilot" / "product" / "route_tools.py"
SECRET = "SECRET-CONF3 24.1234, 120.5678 C:\\rider\\home.gpx 合成住家 99900101 合成縣甲"
STORED_AT = datetime(2030, 4, 25, 9, 0, tzinfo=P.TAIPEI)
TEXT = "從合成地標甲到合成地標乙，單程，整趟不休息。"
COUNTY_B = "合成縣乙"


def moment(h: int, m: int = 0) -> datetime:
    return datetime(2030, 5, 2, h, m, tzinfo=P.TAIPEI)


# ================================================================ the synthetic route (10 N, 20 E)

ANCHORS = P.anchors_doc()["anchors"]
START, END = ANCHORS[P.PLACE_A], ANCHORS[P.PLACE_B]       # (10.01, 20.02) -> (10, 20.04)


def line(a: Mapping, b: Mapping, n: int = 24) -> list[tuple[float, float]]:
    return [(a["lat"] + (b["lat"] - a["lat"]) * i / n, a["lon"] + (b["lon"] - a["lon"]) * i / n)
            for i in range(n + 1)]


def place(code: str) -> dict:
    return {"kind": "landmark", "ref_id": code, "name": P.NAMES[code], "entry_ref_id": None}


def route_request() -> dict:
    """The RouteRequest UNDERSTAND gives for TEXT (SPEC-001 4.1)."""
    return {"trip_type": "one_way", "origin": place(P.PLACE_A), "destination": place(P.PLACE_B),
            "via": [], "target_gpx_ref": None, "target_gpx_turnaround_km": None}


def store_route(store: SnapshotStore) -> AdoptedRoute:
    """The synthetic engine reply of the one-way route, adopted and stored once."""
    rr = route_request()
    points = line(START, END)
    positions = {"outbound": [{"ref_id": P.PLACE_A, "role": "origin", **START},
                              {"ref_id": P.PLACE_B, "role": "destination", **END}]}
    engine = eng.FakeEngine(routes=[eng.reply(eng.route_body(points, names=("合成公路", "合成支線")))],
                            traces=[eng.reply(eng.trace_body(points, names=("合成公路",)))])
    request = EngineRouteRequest(trip_type="one_way", origin=rr["origin"], destination=rr["destination"],
                                 via=[], definitions={P.PLACE_A: dict(START), P.PLACE_B: dict(END)},
                                 positions=positions)
    got = eng.plan(engine, store, request, now=STORED_AT)
    assert isinstance(got, AdoptedRoute)
    return got


# ================================================================ the synthetic files

def towns_doc(*towns) -> dict:
    """A township file of rectangles lat 9.95..10.05 x [lon0, lon1]: (code, name, county code,
    county name, lon0, lon1)."""
    document = P.town_areas_doc()
    document["towns"] = [{"town_code": code, "town_name": name, "county_code": county_code,
                          "county_name": county, "polygons": [[[[lon0, 9.95], [lon1, 9.95], [lon1, 10.05],
                                                                [lon0, 10.05], [lon0, 9.95]]]]}
                         for code, name, county_code, county, lon0, lon1 in towns]
    return document


TOWN_1 = ("99900101", "合成鄉一", "99901", P.COUNTY)
WHOLE = towns_doc(TOWN_1 + (19.95, 20.15))                              # the whole route in town 1
WEST_ONLY = towns_doc(TOWN_1 + (19.95, 20.03))                          # the route's end is in no town
TWO_COUNTIES = towns_doc(TOWN_1 + (19.95, 20.03), ("99900201", "合成鄉丙", "99902", COUNTY_B, 20.03, 20.15))


def forecast_bytes(pop, *, first_hour: int = 0, n: int = 8, code: str = "99900101") -> bytes:
    """A synthetic `township` snapshot: one township, n 3-hour periods from `first_hour`, all with
    the rain probability `pop`."""
    dataset = "F-D0047-001"
    start = moment(first_hour)
    periods = tuple(_forecast.ForecastPeriod(start + timedelta(hours=3 * k), start + timedelta(hours=3 * (k + 1)),
                                             pop, dataset) for k in range(n))
    snapshot = _forecast.ForecastSnapshot(
        "township", (_forecast.ForecastSource(dataset, datetime(2030, 5, 1, 5, 0, tzinfo=P.TAIPEI), "a" * 64),),
        (_forecast.ForecastLocation(code, "合成鄉一", periods),))
    return _forecast.snapshot_to_json(snapshot).encode("utf-8")


def scenario_doc(route_id: str, kind: str = "closure") -> dict:
    return {"scenario_id": "RE-903",
            "events": [{"event_id": "RE-903-01", "kind": kind, "route_id": route_id,
                        "date": P.PLAN_DATE.isoformat(), "source": "simulated", "citation": None}]}


class World:
    """One CONF-1 world with the stored route; files can be replaced before `components()`."""

    def __init__(self, folder: Path, template: Path):
        self.files = P.World(folder, template)
        self.store = SnapshotStore(self.files.path("route_snapshots"))
        self.route = store_route(self.store)
        self.files.write("town_areas", P.dumps(WHOLE))
        self.files.write("forecast", forecast_bytes(10))

    def set(self, *, towns=None, forecast=None, scenario="keep"):
        if towns is not None:
            self.files.write("town_areas", P.dumps(towns))
        if forecast is not None:
            self.files.write("forecast", forecast)
        if scenario is None:
            self.files.write_config(road_events=None)
        elif scenario != "keep":
            self.files.write("road_events", P.dumps(scenario))
        return self

    def components(self):
        return load_components(load_config(self.files.config_path), now=P.NOW)


@pytest.fixture
def world(tmp_path, tmp_path_factory):
    return World(tmp_path / "conf", P.store_template(tmp_path_factory))


def resolved_of(c) -> ResolvedRoute:
    got = ProductResolver(c.snapshot_store, c.anchors, c.vocabulary, GpxHolder())(route_request(), "snapshot")
    assert type(got) is ResolvedRoute
    return got


def form(**changes) -> PlanForm:
    values = {"plan_date": P.PLAN_DATE, "earliest_departure": moment(6), "latest_arrival": moment(17),
              "start_fuel_pct": 80.0, "trip_type": None, "free_text": TEXT, "target_gpx_ref": None,
              "target_gpx_turnaround_km": None, "data_mode": "snapshot"}
    values.update(changes)
    return PlanForm(**values)


# ================================================================ a plan through the product chain

def understand_reply(**changes) -> str:
    return integ.understand_reply(trip_type="one_way", origin={"ref_id": P.PLACE_A},
                                  destination={"ref_id": P.PLACE_B, "entry_ref_id": None}, via=[],
                                  break_requests=[], rest_policy="none", **changes)


def later(system, user_text) -> str:
    """EXPLAIN gets a short text; REPLAN proposes no change (the run then stops, no_valid_change)."""
    if system == prompts.EXPLAIN_SYSTEM:
        return integ.explain_reply("計畫狀態：CONDITIONAL。")
    return json.dumps({"changes": []})


def context(c, transport, *, holder=None, route_tools="product") -> PlanContext:
    tools = placeholder_tools()
    return PlanContext(profile=c.profile, vocabulary=c.vocabulary, planner=LlmPlanner(transport),
                       resolve_route=ProductResolver(c.snapshot_store, c.anchors, c.vocabulary,
                                                     holder if holder is not None else GpxHolder()),
                       pace=c.pace_inputs(), dusk=tools.dusk, stations=tools.stations,
                       road_events=tools.road_events, rule3=tools.rule3, request_id="REQ-CONF3-1",
                       now=P.NOW, route_tools=ProductRouteTools(c) if route_tools == "product" else route_tools)


def plan(c, **form_changes) -> dict:
    transport = integ.ScriptedTransport(understand_reply(), later, later)
    outcome = start_plan(form(**form_changes), context(c, transport))
    assert type(outcome) is PlanOutcome
    return integ.outcome_result(outcome)


def rows_of(result: dict) -> dict:
    return {row["evidence_id"]: row for row in result["evidence"]}


def rule(candidate: dict, rule_id: int) -> dict:
    found = [r for r in candidate["rule_results"] if r["rule_id"] == rule_id]
    assert len(found) == 1
    return found[0]


def round0(result: dict) -> list[dict]:
    candidates = [c for c in result["candidates"] if c["round_index"] == 0]
    assert candidates
    return candidates


# ================================================================ AC(4): the tools are the sources of this route

@pytest.mark.parametrize("data_mode", ["snapshot", "live"])
def test_ac4_the_tools_are_the_sources_computed_for_this_route(world, data_mode):
    c = world.components()
    resolved = resolved_of(c)
    tools = ProductRouteTools(c)(resolved, form(data_mode=data_mode))
    assert type(tools) is RouteTools
    scheme = c.pace_inputs().header["category_scheme"]
    segmented = segment_route(resolved.route, scheme)
    # dusk: dusk_for_route of the end point's county, always snapshot (the table is a file)
    direct = dusk_for_route(c.dusk_table, dusk_county_names(c.town_areas, segmented.segments), P.PLAN_DATE,
                            data_mode="snapshot")
    assert tools.dusk == direct
    assert tools.dusk.civil_dusk == moment(18, 40) and tools.dusk.unknown_class is None
    assert tools.dusk.evidence["source_type"] == "snapshot" and tools.dusk.evidence["fetched_at"] is None
    assert tools.dusk.evidence["snapshot_at"] == "2030-05-01T05:00:00+08:00"
    # fuel stations: station_inputs of the product's station snapshot
    assert tools.stations == station_inputs(c.stations_snapshot, P.PLAN_DATE, evidence=True)
    assert tools.stations.evidence["evidence_id"] == "EV-STATION"
    # road events: the default scenario has no event on this route -> no source
    assert tools.road_events == _road_events.no_source()
    # rule 3: EV-FORECAST of the snapshot and EV-AREA of the township file
    assert tools.rule3.evidence == make_forecast_evidence(c.forecast, source_type="snapshot")
    assert tools.rule3.weather is not None
    area = tools.rule3.area_evidence
    town_bytes = world.files.path("town_areas").read_bytes()
    assert area == {"evidence_id": "EV-AREA", "source": AREA_SOURCE, "source_type": "snapshot",
                    "fetched_at": None, "snapshot_at": "2030-01-01T00:00:00+08:00", "built_at": None,
                    "version": hashlib.sha256(town_bytes).hexdigest(), "coverage": TX_EV_AREA_COVERAGE,
                    "simulated": False}
    assert area["version"] == c.town_areas.version
    assert AREA_SOURCE == "內政部國土測繪中心 鄉鎮市區界線（1140318 版）"
    check_tool_evidence("snapshot", tools.dusk, tools.stations, tools.road_events, tools.rule3)


def test_ac4_a_scenario_event_on_this_route_gives_the_simulated_source(world):
    world.set(scenario=scenario_doc(world.route.route_id, "control"))
    c = world.components()
    tools = ProductRouteTools(c)(resolved_of(c), form())
    assert tools.road_events == _road_events.events_for(c.road_events, world.route.route_id, P.PLAN_DATE)
    assert tools.road_events.source_available is True
    assert tools.road_events.events == (("RE-903-01", "control"),)
    assert tools.road_events.evidence["source_type"] == "simulated"
    assert tools.road_events.evidence["simulated"] is True


def test_ac4_without_a_scenario_file_rule_4_is_unknown_and_no_plan_is_feasible(world):
    world.set(scenario=None)
    c = world.components()
    assert c.road_events is None
    assert ProductRouteTools(c)(resolved_of(c), form()).road_events == _road_events.no_source()
    result = plan(c)
    assert "EV-ROAD" not in rows_of(result)
    for candidate in result["candidates"]:
        assert rule(candidate, 4)["result"] == "UNKNOWN"
        assert candidate["plan_status"] != "FEASIBLE"


def test_ac4_a_simulated_event_reaches_the_plan_result_with_its_mark(world):
    world.set(scenario=scenario_doc(world.route.route_id, "closure"))
    result = plan(world.components())
    road = rows_of(result)["EV-ROAD"]
    assert road["source_type"] == "simulated" and road["simulated"] is True and road["version"] == "RE-903"
    first = round0(result)[0]
    assert rule(first, 4)["result"] == "FAIL" and "EV-ROAD" in rule(first, 4)["evidence_ids"]


@pytest.mark.parametrize("pop, expected, pop_class", [(10, "PASS", "LOW"), (40, "PASS", "MEDIUM"),
                                                      (80, "FAIL", "HIGH_ALERT")])
def test_ac4_rule_3_follows_the_pop_class_of_the_forecast(world, pop, expected, pop_class):
    world.set(forecast=forecast_bytes(pop))
    result = plan(world.components())
    rows = rows_of(result)
    assert rows["EV-AREA"]["source"] == AREA_SOURCE and rows["EV-FORECAST"]["source_type"] == "snapshot"
    assert rows["EV-DUSK"]["source_type"] == "snapshot"
    for candidate in round0(result):
        weather = candidate["weather"]
        assert weather and [w["seg_index"] for w in weather] == list(range(len(weather)))
        in_range = [w for w in weather if w["in_rule3_range"]]
        assert in_range and all(w["pop_pct"] == pop and w["pop_class"] == pop_class for w in weather)
        assert all(w["evidence_id"] == "EV-FORECAST" for w in weather)
        assert rule(candidate, 3)["result"] == expected
        assert rule(candidate, 3)["reason_code"] == ("R3_ALERT_IN_RANGE" if expected == "FAIL"
                                                     else "R3_NO_ALERT_IN_RANGE")
        assert rule(candidate, 1)["result"] == "PASS"            # the bound dusk 18:40
    # V-17 to V-20 (the weather rules) are part of the check outcome_result made: no violation
    assert integ.plan.validate_plan_response(result) == []


def _rule3_unknown(result: dict) -> set[str]:
    codes = set()
    for candidate in round0(result):
        r3 = rule(candidate, 3)
        assert r3["result"] == "UNKNOWN"
        codes.add(r3["reason_code"])
        assert candidate["weather"]
        assert all(w["pop_pct"] is None for w in candidate["weather"] if w["in_rule3_range"])
    return codes


def test_ac4_a_route_end_in_no_township_is_r3_area_unmapped(world):
    world.set(towns=WEST_ONLY)
    result = plan(world.components())
    assert _rule3_unknown(result) == {"R3_AREA_UNMAPPED"}
    for candidate in round0(result):
        assert rule(candidate, 1)["result"] == "UNKNOWN"         # the end point has no county: no dusk
    assert "EV-DUSK" not in rows_of(result)


def test_ac4_an_arrival_outside_the_forecast_is_r3_out_of_coverage(world):
    world.set(forecast=forecast_bytes(10, first_hour=18, n=2))
    assert _rule3_unknown(plan(world.components())) == {"R3_OUT_OF_COVERAGE"}


def test_ac4_a_route_over_two_counties_is_unknown_d31(world):
    world.set(towns=TWO_COUNTIES)
    c = world.components()
    tools = ProductRouteTools(c)(resolved_of(c), form())
    assert tools.dusk == _dusk.no_source()                       # 合成縣乙 is not in the dusk table
    result = plan(c)
    codes = _rule3_unknown(result)
    assert codes and codes <= {"R3_AREA_UNMAPPED", "R3_OUT_OF_COVERAGE", "R3_FORECAST_UNAVAILABLE"}
    for candidate in round0(result):
        assert candidate["plan_status"] != "FEASIBLE"


def test_ac4_the_target_gpx_route_gets_its_tools_too(world):
    data = eng.gpx(line(START, END))
    holder = GpxHolder()
    ref = holder.put(data)
    c = world.components()
    transport = integ.ScriptedTransport(integ.gpx_reply(), later, later)
    f = form(free_text=None, target_gpx_ref=ref, trip_type="one_way")
    result = integ.outcome_result(start_plan(f, context(c, transport, holder=holder)))
    rows = rows_of(result)
    assert result["route_error"] is None, result["route_error"]
    assert result["route"]["route_source"] == "target_gpx"
    assert rows["EV-ROUTE"]["source"] == "目標路線 GPX"
    assert rows["EV-AREA"]["source"] == AREA_SOURCE and rows["EV-DUSK"]["source_type"] == "snapshot"
    assert all(candidate["weather"] for candidate in round0(result))


# ================================================================ the placeholders (DD-CONF-11 (6))

def test_the_placeholders_have_no_value_and_no_evidence():
    tools = placeholder_tools()
    assert type(tools) is RouteTools
    assert tools.dusk == _dusk.no_source() and tools.road_events == _road_events.no_source()
    assert tools.stations == StationInputs((), RT.PLACEHOLDER_STATIONS_VERSION, {}, None)
    assert tools.rule3.evidence is None and tools.rule3.area_evidence is None and tools.rule3.weather is None
    check_tool_evidence("snapshot", tools.dusk, tools.stations, tools.road_events, tools.rule3)
    with pytest.raises(RuntimeError) as caught:
        tools.rule3.evaluate(object())
    assert str(caught.value) == PLACEHOLDER_RULE3


def test_the_placeholder_rule3_is_never_evaluated_in_a_product_plan(world, monkeypatch):
    calls = []

    def counting(context):
        calls.append(context)
        raise RuntimeError(PLACEHOLDER_RULE3)

    monkeypatch.setattr(RT, "_placeholder_evaluate", counting)
    c = world.components()
    transport = integ.ScriptedTransport(understand_reply(), later, later)
    ctx = context(c, transport)
    assert ctx.rule3.evaluate is counting
    result = integ.outcome_result(start_plan(form(), ctx))
    assert calls == [] and rule(round0(result)[0], 3)["result"] == "PASS"


# ================================================================ errors (fail closed, fixed, no chain)

def assert_fixed(error, kind, message=ROUTE_TOOLS_FAILED):
    assert type(error) is kind and str(error) == message and error.args == (message,)
    assert error.__cause__ is None and error.__context__ is None and error.__suppress_context__ is False
    for secret in (SECRET, "99900101", "合成縣甲", "合成鄉", "RS-", "20.0", "10.0"):
        assert secret not in str(error)


def test_wrong_arguments_and_the_repr(world):
    c = world.components()
    with pytest.raises(TypeError):
        ProductRouteTools(None)
    with pytest.raises(TypeError):
        ProductRouteTools(object())
    tools = ProductRouteTools(c)
    assert repr(tools) == "ProductRouteTools()"
    resolved = resolved_of(c)
    with pytest.raises(TypeError):
        tools(route_request(), form())
    with pytest.raises(TypeError):
        tools(resolved, {"plan_date": P.PLAN_DATE})
    with pytest.raises(AttributeError):
        tools.extra = 1


@pytest.mark.parametrize("missing", ["forecast", "towns", "dusk"])
def test_a_component_that_is_not_ready_fails_closed(world, missing):
    if missing == "forecast":
        world.files.write("forecast", P.forecast_bytes("county"))   # not a township snapshot
    elif missing == "towns":
        world.files.write("town_areas", b"{}")
    else:
        world.files.write("dusk", b"{}")
    c = world.components()
    assert ("rule3" if missing != "dusk" else "sources") in c.readiness()
    resolved = resolved_of(c)
    with pytest.raises(RuntimeError) as caught:
        ProductRouteTools(c)(resolved, form())
    assert_fixed(caught.value, RuntimeError)
    # through the run: an error, never an Outcome
    transport = integ.ScriptedTransport(understand_reply(), later)
    outcome = None
    with pytest.raises(RuntimeError) as caught:
        outcome = start_plan(form(), context(c, transport))
    assert outcome is None
    assert_fixed(caught.value, RuntimeError, "PlanContext.route_tools failed (DD-CONF-10)")
    assert transport.steps() == ["understand"]


def test_a_pace_table_that_changed_after_the_readiness_check_fails_closed(world, tmp_path):
    c = world.components()
    resolved = resolved_of(c)
    ctx_pace = c.pace_inputs()
    ProfileStore.open(world.files.path("profile_store")).update([P.another_ride()], now=P.STORE_NOW)
    with pytest.raises(RuntimeError) as caught:
        ProductRouteTools(c)(resolved, form())
    assert_fixed(caught.value, RuntimeError)
    assert ctx_pace.header["pace_version"] == "user-01"


@pytest.mark.parametrize("raised, kind", [(ValueError(SECRET), ValueError), (TypeError(SECRET), TypeError),
                                          (KeyError(SECRET), LookupError), (IndexError(SECRET), LookupError),
                                          (OSError(SECRET), RuntimeError), (ZeroDivisionError(SECRET), RuntimeError),
                                          (RuntimeError(SECRET), RuntimeError)])
@pytest.mark.parametrize("where", ["segment_route", "map_segments", "dusk_for_route", "build_rule3_input"])
def test_a_failure_inside_is_a_fixed_error_of_the_same_builtin_kind(world, monkeypatch, raised, kind, where):
    def failing(*args, **kwargs):
        raise raised

    monkeypatch.setattr(RT, where, failing)
    c = world.components()
    with pytest.raises(kind) as caught:
        ProductRouteTools(c)(resolved_of(c), form())
    assert_fixed(caught.value, kind)


def test_a_towns_error_with_the_route_id_is_not_passed_on(world, monkeypatch):
    """`routes.towns` errors may carry the route_id (its own documented form); the tools' error does
    not (DD-CONF-11 (7))."""
    real = RT.map_segments
    seen = []

    def failing(segmented, areas):
        seen.append(real(segmented, areas))
        raise towns.TownsError(towns.INVALID_ROUTE, f"{segmented.route_id}: the legs do not cover the segment records")

    monkeypatch.setattr(RT, "map_segments", failing)
    c = world.components()
    resolved = resolved_of(c)
    with pytest.raises(ValueError) as caught:
        ProductRouteTools(c)(resolved, form())
    assert seen and type(caught.value) is ValueError
    assert_fixed(caught.value, ValueError)
    assert resolved.route.route_id not in str(caught.value)


# ================================================================ AC(6): no file, no network, no environment

ALLOWED_IMPORTS = {"__future__", "moto_copilot.plan.texts", "moto_copilot.planner.form",
                   "moto_copilot.planner.rule3_provider", "moto_copilot.planner.types",
                   "moto_copilot.planner.weather", "moto_copilot.routes.segmenting", "moto_copilot.routes.towns",
                   "moto_copilot.sources", "moto_copilot.product.components"}
FORBIDDEN_NAMES = {"open", "print", "os", "environ", "getenv", "putenv", "socket", "logging", "logger",
                   "subprocess", "write_bytes", "write_text", "urllib", "http", "requests", "anthropic",
                   "Path", "pathlib", "input", "exec", "eval", "__import__", "importlib", "shutil", "tempfile"}


def test_ac6_route_tools_imports_and_names():
    tree = ast.parse(ROUTE_TOOLS_FILE.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = {0: "", 1: "moto_copilot.product.", 2: "moto_copilot."}[node.level]
            imported.add((base + (node.module or "")).rstrip("."))
    assert imported == ALLOWED_IMPORTS
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
        {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert used & FORBIDDEN_NAMES == set()


def test_ac6_importing_route_tools_loads_no_llm_network_or_log_module():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import moto_copilot.product.route_tools; "
            "print('\\n'.join(sorted(sys.modules)))")
    done = subprocess.run([sys.executable, "-I", "-c", code, str(ROOT / "src")], capture_output=True, text=True,
                          timeout=120, cwd=str(ROOT / "tests"))
    assert done.returncode == 0, done.stderr[-400:]
    loaded = set(done.stdout.split())
    assert "moto_copilot.product.route_tools" in loaded
    for name in loaded:
        assert not name.startswith(("anthropic", "moto_copilot.planner.llm", "moto_copilot.app", "experiments",
                                    "moto_copilot.routing.http_transport", "moto_copilot.sources.cwa")), name
        assert name not in {"socket", "ssl", "http.client", "urllib.request", "logging"}, name


class _NoEnvironment(dict):
    def __getitem__(self, key):
        raise AssertionError("the environment was read")

    get = __contains__ = __iter__ = keys = items = values = copy = __getitem__


def test_ac6_a_call_writes_no_file_and_reads_no_environment(world, monkeypatch):
    c = world.components()
    resolved = resolved_of(c)
    before = {p: p.read_bytes() for p in sorted(world.files.folder.rglob("*")) if p.is_file()}
    real_open = builtins.open

    def read_only_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wax+"):
            raise AssertionError("a file was opened for writing")
        return real_open(file, mode, *args, **kwargs)

    def refuse(*args, **kwargs):
        raise AssertionError("a file or the environment was changed or read")

    with monkeypatch.context() as m:
        m.setattr(builtins, "open", read_only_open)
        m.setattr(io, "open", read_only_open)
        m.setattr(os, "environ", _NoEnvironment())
        m.setattr(os, "getenv", refuse)
        m.setattr(os, "putenv", refuse)
        for name in ("remove", "unlink", "rename", "replace", "mkdir", "makedirs", "rmdir"):
            m.setattr(os, name, refuse)
        for name in ("write_bytes", "write_text", "touch", "mkdir", "unlink", "rename", "replace"):
            m.setattr(Path, name, refuse)
        tools = ProductRouteTools(c)(resolved, form())
    assert type(tools) is RouteTools
    after = {p: p.read_bytes() for p in sorted(world.files.folder.rglob("*")) if p.is_file()}
    assert after == before


def test_ac6_no_rule_input_holds_a_coordinate_in_its_repr(world):
    c = world.components()
    text = repr(ProductRouteTools(c)(resolved_of(c), form()))
    assert "10.0" not in text and "20.0" not in text and "合成" not in text and "999" not in text
    assert "RS-" not in text and "EV-" not in text
