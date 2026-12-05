"""PLN-3 (SPEC-PLN v1, section 6.3; R-29-PLN3-1, R-30-PLN3-1, C-6/C-7 of #30, C-2/C-10/C-12 of #31,
TI-VAL-RSV-1, R-34-PLN-1, CL-PLN-11, NC-34-3): preparing the adopted route and evaluating the
candidate departures (`planner.evaluate`; EV-1 to EV-9, DD-PLN-5).

Everything is synthetic (E-3, H-2):
- The routes are the synthetic geometry of tests/test_integration_rte.py (positions made by formula
  a few kilometres from 0 deg N, 0 deg E, open ocean). The routing routes are synthetic engine
  replies (the engine double of tests/test_routing_engine.py) stored in a SnapshotStore in pytest's
  tmp_path and read back by a synthetic resolver through `get_route` in Snapshot Mode; the target
  GPX routes are GPX bytes generated in the test.
- The pace table is built in the test from the synthetic derived segment table of
  tests/test_integration_rte.py; stations (`SYN-ST-...`), names (`Synthetic ...`), the Rider
  Profile, the dusk, the road events, the evidence and rule 3 (an injected stub) are invented.

No test opens a network connection and no language model client is made (E-4). The results show
what the program does on these synthetic cases only.
"""
from __future__ import annotations

import ast
import copy
import json
import math
import socket
import subprocess
import sys
import types
from datetime import date, datetime, timedelta, timezone

import pytest

import test_integration_rte as rte
import test_plan_con1 as con1
import test_plan_con2 as con2
import test_planner_pln2 as pln2
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot.contracts.validate import checkpoint_arrival, validate_eta_output
from moto_copilot.pace import build_pace_table
from moto_copilot.plan import texts
from moto_copilot.planner import evaluate as E
from moto_copilot.planner.breaks import arrange_round0, map_rider_breaks, refuel_breaks
from moto_copilot.planner.evaluate import (
    EvaluationError,
    PreparationFailed,
    PreparedRoute,
    RoundEvaluation,
    candidate_departures,
    candidate_plan_id,
    eta_unknown_detail,
    evaluate_round,
    guarded_eta,
    prepare_route,
)
from moto_copilot.planner.profile import RiderProfile
from moto_copilot.planner.types import (
    BreakRequest,
    DuskInput,
    PaceInputs,
    ResolvedRoute,
    RoadEventsInput,
    Rule3Input,
    StationInputs,
)
from moto_copilot.routes import CatalogError, CoverageError, compute_ridden_share
from moto_copilot.routing import (
    AdoptedRoute,
    RouteFailure,
    SnapshotStore,
    TargetGpxRequest,
    ValhallaClient,
    get_route,
)
from moto_copilot.validator import make_rule_result, plan_status, recommend

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
EVALUATE_PY = SRC_DIR / "moto_copilot" / "planner" / "evaluate.py"

PLUS8 = timezone(timedelta(hours=8))
DAY = date(2026, 11, 22)
NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
DUSK = datetime(2026, 11, 22, 17, 20, tzinfo=PLUS8)
SECRET = "SECRET-RULE3-24.1234, 120.5678 /home/rider/ride.gpx"
LATEST_CLAIM = "最晚的可行出發時間"


def at(h: int, m: int = 0, s: int = 0) -> datetime:
    return datetime(2026, 11, 22, h, m, s, tzinfo=PLUS8)


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-3 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    _ANTHROPIC_CLIENTS.clear()
    yield
    assert _ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"


def test_e4_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(_NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()


def test_e4_the_anthropic_client_counter_is_in_effect():
    import anthropic
    anthropic.Anthropic()
    assert _ANTHROPIC_CLIENTS == [1]
    _ANTHROPIC_CLIENTS.clear()


# ================================================================ synthetic inputs

def ev(evidence_id: str, source_type: str = "snapshot") -> dict:
    row = {"evidence_id": evidence_id, "source": "合成的來源", "source_type": source_type,
           "fetched_at": None, "snapshot_at": None, "built_at": None, "version": "synthetic-1",
           "coverage": "合成的涵蓋範圍", "simulated": source_type == "simulated"}
    field = {"snapshot": "snapshot_at", "local_derived": "built_at"}.get(source_type)
    if field:
        row[field] = "2026-11-21T09:00:00+08:00"
    return row


PACE = rte.the_pace_table()   # synthetic: built from the synthetic derived segment table


def pace_inputs(header=None, categories=None, tracks=None) -> PaceInputs:
    h, c = copy.deepcopy(PACE)
    return PaceInputs(h if header is None else header, c if categories is None else categories,
                      rte.TRACKS if tracks is None else tracks)


ALL_DAY = [(at(0), at(23, 59))]


def station_inputs(hours=None, evidence=True, stations=None) -> StationInputs:
    if hours is None:
        hours = {"SYN-ST-BOTH": ALL_DAY, "SYN-ST-OUT": ALL_DAY}
    return StationInputs(rte.STATIONS if stations is None else stations, rte.VERSION, hours,
                         ev("EV-STATION") if evidence else None)


def profile(**overrides) -> RiderProfile:
    values = {"version": "profile-synthetic-1", "tank_capacity_l": 12.0,
              "consumption_l_per_100km": 3.5, "reserve_pct": 20, "refuel_duration_min": 10,
              "default_break_interval_min": 90, "default_break_duration_min": 15,
              "start_anchor": None}
    values.update(overrides)
    return RiderProfile(**values)


_UNSET = object()


class Rule3Stub:
    """An injected rule 3 (W-VAL-R3 is not built): PASS, or an exception at the k-th call."""

    def __init__(self, raise_at=None, result=_UNSET):
        self.calls = []
        self.raise_at = raise_at
        self.result = result

    def __call__(self, context):
        self.calls.append(context)
        if self.raise_at is not None and len(self.calls) == self.raise_at:
            raise RuntimeError(SECRET)
        if self.result is not _UNSET:
            return self.result
        return make_rule_result(3, "R3_NO_ALERT_IN_RANGE", "合成的規則 3 結果。", ["EV-FORECAST"])


def rule3_input(stub=None) -> Rule3Input:
    return Rule3Input(stub if stub is not None else Rule3Stub(), ev("EV-FORECAST"))


def run(prepared, **overrides) -> RoundEvaluation:
    args = {"rule3": rule3_input(), "round_index": 0, "earliest_departure": at(6),
            "latest_arrival": at(17), "plan_date": DAY, "breaks": [], "refuel_stops": [],
            "profile": profile(), "start_fuel_pct": 80.0,
            "dusk": DuskInput(DUSK, None, ev("EV-DUSK")), "stations": station_inputs(),
            "road_events": RoadEventsInput(False, (), None), "computed_at": NOW}
    args.update(overrides)
    return evaluate_round(prepared, **args)


# ---------------------------------------------------------------- synthetic routes and resolver

WAYPOINTS = {"round_trip": {"outbound": [rte.VIA_A], "return": [rte.VIA_A]},
             "one_way": {"outbound": [rte.VIA_A]}}


def store_route(tmp_path, trip_type: str) -> SnapshotStore:
    """A synthetic engine reply adopted and stored once in tmp_path (the engine double)."""
    store = SnapshotStore(tmp_path)
    if trip_type == "round_trip":
        engine = eng.round_trip_engine(out=eng.route_body(rte.OUT), back=eng.route_body(rte.ENGINE_BACK),
                                       out_trace=eng.trace_body(rte.OUT),
                                       back_trace=eng.trace_body(rte.ENGINE_BACK))
    else:
        engine = eng.one_way_engine(points=rte.OUT, route=eng.route_body(rte.OUT),
                                    trace=eng.trace_body(rte.OUT))
    assert isinstance(eng.plan(engine, store, eng.engine_request(trip_type)), AdoptedRoute)
    return store


def snapshot_resolver(store: SnapshotStore):
    """A synthetic resolver (PD-INJ): the route request's trip type, Snapshot Mode, no engine."""
    def resolve(route_request: dict, data_mode: str):
        assert data_mode == "snapshot"
        trip_type = route_request["trip_type"]
        route = get_route(eng.engine_request(trip_type), store=store,
                          client=ValhallaClient(eng.refusing_transport), snapshot_mode=True)
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, store.load(route.snapshot_id), copy.deepcopy(WAYPOINTS[trip_type]))
    return resolve


def routing_resolved(tmp_path, trip_type: str = "round_trip") -> ResolvedRoute:
    resolve = snapshot_resolver(store_route(tmp_path, trip_type))
    resolved = resolve({"trip_type": trip_type, "via": []}, "snapshot")
    assert type(resolved) is ResolvedRoute
    return resolved


def gpx_resolved(trip_type: str) -> ResolvedRoute:
    points = rte.OUT if trip_type == "one_way" else rte.OUT + rte.GPX_BACK
    route = get_route(TargetGpxRequest(trip_type, data=eng.gpx(points)), store=eng.Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    assert isinstance(route, AdoptedRoute) and route.route_source == "target_gpx"
    return ResolvedRoute(route, None, None)


def prepared_of(resolved: ResolvedRoute, **kwargs) -> PreparedRoute:
    name = rte.ROUTE_NAME if resolved.route.route_source == "routing" else None
    args = {"pace": pace_inputs(), "stations": station_inputs(), "name": name}
    args.update(kwargs)
    prepared = prepare_route(resolved, **args)
    assert type(prepared) is PreparedRoute
    return prepared


@pytest.fixture
def round_trip(tmp_path):
    resolved = routing_resolved(tmp_path, "round_trip")
    return resolved, prepared_of(resolved)


def of_kind(prepared: PreparedRoute, kind: str) -> list[dict]:
    return [c for c in prepared.records()[2] if c["kind"] == kind]


# ---------------------------------------------------------------- spies

@pytest.fixture
def spy(monkeypatch):
    """Wraps the tools `planner.evaluate` calls (by its module names) and records the calls."""
    log = {"order": [], "checked_routes": [], "eta_routes": [], "etas": [], "fuel": [],
           "rule2": [], "recommend": [], "best_status": [], "built": []}
    real = {name: getattr(E, name) for name in ("check_category_scheme", "compute_eta",
                                                "compute_fuel_plan", "judge_rule2", "recommend",
                                                "best_status", "build_catalog")}

    def check(catalog, header):
        log["order"].append("check")
        log["checked_routes"].append(catalog.route)
        return real["check_category_scheme"](catalog, header)

    def eta(route, segments, checkpoints, header, categories, **kwargs):
        log["order"].append("eta")
        log["eta_routes"].append(route)
        out = real["compute_eta"](route, segments, checkpoints, header, categories, **kwargs)
        log["etas"].append((copy.deepcopy(out), copy.deepcopy((route, segments, checkpoints, header,
                                                               categories))))
        return out

    def fuel(**kwargs):
        out = real["compute_fuel_plan"](**kwargs)
        log["fuel"].append(out)
        return out

    def rule2(computation, **kwargs):
        log["rule2"].append((computation, kwargs))
        return real["judge_rule2"](computation, **kwargs)

    def rec(candidates):
        log["recommend"].append(copy.deepcopy(candidates))
        return real["recommend"](candidates)

    def best(candidates):
        log["best_status"].append(copy.deepcopy(candidates))
        return real["best_status"](candidates)

    def built(*args, **kwargs):
        out = real["build_catalog"](*args, **kwargs)
        log["built"].append(out)
        return out

    monkeypatch.setattr(E, "check_category_scheme", check)
    monkeypatch.setattr(E, "compute_eta", eta)
    monkeypatch.setattr(E, "compute_fuel_plan", fuel)
    monkeypatch.setattr(E, "judge_rule2", rule2)
    monkeypatch.setattr(E, "recommend", rec)
    monkeypatch.setattr(E, "best_status", best)
    monkeypatch.setattr(E, "build_catalog", built)
    return log


def strings_of(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings_of(k)
            yield from strings_of(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings_of(v)


def outputs_of(result: RoundEvaluation) -> list:
    """Everything a round evaluation gives out, for the leak and claim scans."""
    return [result.candidates, result.evaluation(), result.round_record(), repr(result),
            result.failure, result.best_status, result.recommended]


# ================================================================ AC(1): the two route sources

def test_ac1_round_trip_snapshot_mode_route_from_a_synthetic_resolver(tmp_path, spy):
    store = store_route(tmp_path, "round_trip")
    resolve = snapshot_resolver(store)
    resolved = resolve({"trip_type": "round_trip", "via": []}, "snapshot")
    route = resolved.route
    assert route.route_source == "routing" and route.trip_type == "round_trip"
    assert resolved.snapshot == store.load(route.snapshot_id)          # ResolvedRoute.snapshot = store.load(...)
    prepared = prepare_route(resolved, pace=pace_inputs(), stations=station_inputs(), name=rte.ROUTE_NAME)
    assert type(prepared) is PreparedRoute
    assert (prepared.route_id, prepared.route_source, prepared.trip_type) == (route.route_id, "routing",
                                                                              "round_trip")
    assert spy["built"][0].route["name"] == rte.ROUTE_NAME           # RT-1 name passed through
    assert [c["name"] for c in of_kind(prepared, "waypoint")] == ["Synthetic via A"] * 2
    result = run(prepared)
    assert result.completed and result.candidates_evaluated == result.candidates_total == 44
    assert sorted(p.name for p in tmp_path.iterdir()) == [f"{route.snapshot_id}.json"]  # nothing else written


@pytest.mark.parametrize("trip_type", ["round_trip", "one_way"])
def test_ac1_target_gpx_bytes_generated_in_the_test(trip_type, spy):
    resolved = gpx_resolved(trip_type)
    prepared = prepare_route(resolved, pace=pace_inputs(), stations=station_inputs(), name=None)
    assert type(prepared) is PreparedRoute and prepared.route_source == "target_gpx"
    assert prepared.records()[0]["name"] == "目標路線 GPX"
    assert (prepared.turnaround_checkpoint_id is None) == (trip_type == "one_way")
    result = run(prepared)
    assert result.completed and result.candidates_evaluated == 44


def test_ac1_a_target_gpx_route_with_a_name_is_preparation_failed():
    resolved = gpx_resolved("round_trip")
    assert prepare_route(resolved, pace=pace_inputs(), stations=station_inputs(),
                         name="ride.gpx") == PreparationFailed(texts.TX_EVALUATION_FAILED)


# ================================================================ AC(2): EV-3, the guard before every ETA

def test_ac2_the_guard_runs_before_every_eta_on_the_same_records(round_trip, spy):
    _, prepared = round_trip
    result = run(prepared)
    n = result.candidates_total
    assert spy["order"] == ["check", "eta"] * n                       # counted: checks == ETAs == candidates
    assert len(spy["etas"]) == n == 44
    for checked, used in zip(spy["checked_routes"], spy["eta_routes"]):
        assert checked is used                                        # the same record goes to compute_eta
    assert len({id(r) for r in spy["eta_routes"]}) == n               # a new catalog every time (EV-2)


def test_ac2_guarded_eta_also_checks_first(round_trip, spy):
    _, prepared = round_trip
    header, rows = guarded_eta(prepared, plan_id="P0-AR2", departure_time=at(6), breaks=[],
                               computed_at=NOW)
    assert spy["order"] == ["check", "eta"] and header["breaks"] == []
    r, s, c = prepared.records()
    h, cat = prepared.pace()
    assert validate_eta_output([header], rows, [r], s, c, h, cat) == []


@pytest.mark.parametrize("scheme", ["curv-tercile-81-251", "not-a-scheme"])
def test_ac2_a_catalog_with_another_category_scheme_fails_with_no_candidate_and_no_eta(
        tmp_path, monkeypatch, spy, scheme):
    real = E.build_catalog

    def other_scheme(*args, **kwargs):
        catalog = real(*args, **kwargs)
        catalog.route["category_scheme"] = scheme                     # RI-1 (differs) / RI-3 (not SG-5)
        return catalog

    monkeypatch.setattr(E, "build_catalog", other_scheme)
    prepared = prepared_of(routing_resolved(tmp_path))
    spy["order"].clear()
    stub = Rule3Stub()
    result = run(prepared, rule3=rule3_input(stub))
    assert not result.completed
    assert result.candidates == [] and result.candidates_evaluated == 0
    assert spy["order"] == ["check"] and spy["etas"] == [] and stub.calls == []   # no ETA, nothing after
    assert result.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_ETA.format(time="06:00"))
    assert result.best_status == "NO_CANDIDATES" and result.recommended is None
    assert result.evaluation() == {"candidates_total": 44, "candidates_evaluated": 0, "completed": False,
                                   "failure": result.failure, "step_min": 15}
    with pytest.raises(EvaluationError) as raised:
        guarded_eta(prepared, plan_id="P0-AR2", departure_time=at(6), breaks=[], computed_at=NOW)
    assert raised.value.__cause__ is None and raised.value.__context__ is None
    assert spy["etas"] == []


def test_ac2_a_pace_header_changed_after_preparation_does_not_reach_the_guard(round_trip):
    resolved, _ = round_trip
    pace = pace_inputs()
    prepared = prepared_of(resolved, pace=pace)
    pace.header["category_scheme"] = "curv-tercile-81-251"            # the caller's dict, after EV-2
    assert run(prepared).completed


# ================================================================ AC(3): EV-2, the frozen copy

def test_ac3_changing_the_route_catalog_dicts_after_preparation_changes_nothing(tmp_path, spy):
    resolved = routing_resolved(tmp_path)
    baseline = run(prepared_of(resolved)).candidates
    prepared = prepared_of(resolved)
    catalog = spy["built"][-1]                                        # the object build_catalog returned
    records_before = prepared.records()
    catalog.route["category_scheme"] = "curv-tercile-81-251"
    catalog.route["n_segments"] = 99
    for segment in catalog.route_segments:
        segment["length_m"] *= 10
        segment["seg_category"] = "C3"
    for checkpoint in catalog.checkpoints:
        checkpoint["kind"] = "waypoint"
        checkpoint["name"] = "changed"
    catalog.route_segments[0].clear()
    after = run(prepared)
    assert after.completed and after.candidates == baseline
    assert prepared.records() == records_before
    first = prepared.records()
    first[0]["n_segments"] = 1
    first[1][0]["length_m"] = 0
    assert prepared.records() == records_before                       # every read is new


def test_ac3_a_candidate_taken_out_and_changed_does_not_change_the_round(round_trip):
    _, prepared = round_trip
    result = run(prepared)
    taken = result.candidates
    taken[0]["plan_status"] = "FEASIBLE"
    taken[0]["rule_results"].clear()
    assert result.candidates[0]["rule_results"] and result.candidates != taken


# ================================================================ AC(4): EV-5, D9

def test_ac4_d9_more_than_40_candidates_are_all_evaluated(round_trip, spy):
    _, prepared = round_trip
    stub = Rule3Stub()
    result = run(prepared, rule3=rule3_input(stub), earliest_departure=at(6), latest_arrival=at(17))
    departures = [datetime.fromisoformat(c["departure_time"]) for c in result.candidates]
    assert result.candidates_total == result.candidates_evaluated == len(departures) == 44 > 40
    assert departures == [at(6) + timedelta(minutes=15 * k) for k in range(44)]
    assert departures[-1] < at(17) <= departures[-1] + timedelta(minutes=15)
    assert len(stub.calls) == len(spy["etas"]) == 44
    assert result.evaluation()["completed"] is True
    assert len({c["plan_id"] for c in result.candidates}) == 44


@pytest.mark.parametrize("earliest, latest, expected", [
    (at(6, 7, 30), at(6, 50), [at(6, 7, 30), at(6, 22, 30), at(6, 37, 30)]),
    (at(6), at(7), [at(6), at(6, 15), at(6, 30), at(6, 45)]),        # 07:00 itself is not a candidate
    (at(6), at(6, 0, 1), [at(6)]),
])
def test_ac4_the_last_candidate_is_before_latest_arrival(earliest, latest, expected):
    got = candidate_departures(earliest, latest)
    assert list(got) == expected and got[-1] < latest <= got[-1] + timedelta(minutes=15)
    assert all(d.utcoffset() == timedelta(hours=8) for d in got)


def test_ac4_departures_in_another_offset_are_given_in_plus_8():
    utc = timezone.utc
    got = candidate_departures(datetime(2026, 11, 21, 22, 0, tzinfo=utc), datetime(2026, 11, 21, 22, 30, tzinfo=utc))
    assert got == (at(6), at(6, 15)) and all(str(d.tzinfo) == "UTC+08:00" for d in got)


@pytest.mark.parametrize("earliest, latest", [(at(7), at(7)), (at(8), at(7)),
                                              (datetime(2026, 11, 22, 6), at(7)), ("06:00", at(7))])
def test_ac4_a_window_that_is_not_one_is_an_error(earliest, latest):
    with pytest.raises((TypeError, ValueError)):
        candidate_departures(earliest, latest)


# ================================================================ AC(5): EV-6, EV-9

def test_ac5_rules_1_to_4_each_have_a_result_and_every_eta_passes_validate_eta_output(round_trip, spy):
    _, prepared = round_trip
    result = run(prepared)
    for (header, rows), (route, segments, checkpoints, ph, pc) in spy["etas"]:   # EV-9
        assert validate_eta_output([header], rows, [route], segments, checkpoints, ph, pc) == []
    keys = {"plan_id", "round_index", "departure_time", "eta_typ_end", "eta_safe_end", "time_limit",
            "time_margin_s", "plan_status", "rule_results", "fuel_plan", "weather"}
    for cand, ((header, rows), _) in zip(result.candidates, spy["etas"]):
        assert set(cand) == keys
        assert [r["rule_id"] for r in cand["rule_results"]] == [1, 2, 3, 4]
        for rr in cand["rule_results"]:
            assert plan.validate_rule_result(rr) == []
        assert cand["plan_status"] == plan_status(cand["rule_results"])
        assert cand["weather"] == [] and cand["round_index"] == 0
        assert cand["plan_id"] == header["plan_id"]
        assert cand["eta_typ_end"] == rows[-1]["eta_typ"] and cand["eta_safe_end"] == rows[-1]["eta_safe"]
        assert cand["time_limit"] == "2026-11-22T17:00:00+08:00"        # min(dusk 17:20, latest 17:00)
        limit = datetime.fromisoformat(cand["time_limit"])
        safe = datetime.fromisoformat(cand["eta_safe_end"])
        assert cand["time_margin_s"] == math.floor((limit - safe).total_seconds())
        assert cand["rule_results"][0]["evidence_ids"] == ["EV-ETA", "EV-DUSK"]
        assert cand["rule_results"][1]["evidence_ids"] == ["EV-ETA", "EV-PROFILE"]   # no planned station
        assert cand["rule_results"][3]["reason_code"] == "R4_NO_SOURCE"
        assert cand["rule_results"][3]["evidence_ids"] == []
        assert cand["plan_status"] == "CONDITIONAL"
        assert cand["fuel_plan"]["profile_evidence_id"] == "EV-PROFILE"


def test_ac5_evidence_and_rule4_with_a_source_and_events(round_trip):
    _, prepared = round_trip
    out_station = next(c for c in of_kind(prepared, "fuel_station") if c["station_ref"] == "SYN-ST-OUT")
    cid = out_station["checkpoint_id"]
    stops = [{"checkpoint_id": cid, "origin": "replan"}]
    breaks = list(refuel_breaks(stops, *prepared.records()[::2], 10))
    with_events = run(prepared, breaks=breaks, refuel_stops=stops, dusk=DuskInput(None, "NO_SOURCE", None),
                      road_events=RoadEventsInput(True, (("SYN-EV-1", "closure"),), ev("EV-ROAD")))
    cand = with_events.candidates[0]
    assert cand["rule_results"][0]["evidence_ids"] == ["EV-ETA"]             # no dusk evidence
    assert cand["rule_results"][0]["reason_code"] == "R1_DUSK_UNAVAILABLE"
    assert cand["rule_results"][1]["evidence_ids"] == ["EV-ETA", "EV-PROFILE", "EV-STATION"]
    assert cand["rule_results"][3]["reason_code"] == "R4_ROAD_EVENT"
    assert cand["rule_results"][3]["evidence_ids"] == ["EV-ROAD"]
    assert cand["time_limit"] == "2026-11-22T17:00:00+08:00"
    assert with_events.best_status == "INFEASIBLE" and with_events.recommended is None
    no_events = run(prepared, road_events=RoadEventsInput(True, (), ev("EV-ROAD")),
                    stations=station_inputs(evidence=False))
    assert no_events.candidates[0]["rule_results"][3]["reason_code"] == "R4_NO_EVENT"
    assert no_events.best_status == "FEASIBLE"
    assert no_events.recommended["plan_id"] == "P0-20261122-1645"   # the latest FEASIBLE departure


def test_ac5_the_time_limit_is_the_earlier_of_dusk_and_latest_arrival(round_trip):
    _, prepared = round_trip
    cand = run(prepared, dusk=DuskInput(at(16), None, ev("EV-DUSK")), latest_arrival=at(17)).candidates[0]
    assert cand["time_limit"] == "2026-11-22T16:00:00+08:00"
    safe = datetime.fromisoformat(cand["eta_safe_end"])
    assert cand["time_margin_s"] == math.floor((at(16) - safe).total_seconds())


def _break_free(prepared):
    return guarded_eta(prepared, plan_id="P0-AR2", departure_time=at(6), breaks=[], computed_at=NOW)


def _arranged(prepared, requests, trip_type):
    route, _, checkpoints = prepared.records()
    request = {"trip_type": trip_type, "via": [{"kind": "landmark", "ref_id": "SYN-VIA-A",
                                                "name": "Synthetic via A", "entry_ref_id": None}]}
    rider = map_rider_breaks(requests, request, route, checkpoints)
    header, rows = _break_free(prepared)
    return list(arrange_round0(rider_breaks=rider, refuel_stops=[], route=route, checkpoints=checkpoints,
                               rest_policy="default", default_break_interval_min=90,
                               default_break_duration_min=15, refuel_duration_min=10, eta_header=header,
                               eta_segments=rows))


def _assert_break_in_eta(prepared, breaks, spy, cid, duration_s):
    plain = run(prepared, latest_arrival=at(6, 1)).candidates[0]
    spy["etas"].clear()
    rested = run(prepared, breaks=breaks, latest_arrival=at(6, 1)).candidates[0]
    (header, rows), _ = spy["etas"][0]
    assert header["breaks"] == [{"after_checkpoint_id": cid, "duration_s": duration_s}]
    position = {c["checkpoint_id"]: c["after_seg_count"] for c in prepared.records()[2]}[cid]
    for row in rows:
        assert row["break_time_s"] == (duration_s if row["seg_index"] >= position else 0)
    delta = (datetime.fromisoformat(rested["eta_typ_end"]) - datetime.fromisoformat(plain["eta_typ_end"]))
    assert abs(delta.total_seconds() - duration_s) <= 1                 # eta_typ holds the break


def test_ac5_s46_a_break_at_the_waypoint_of_a_one_way_route_is_in_eta_typ(tmp_path, spy):
    prepared = prepared_of(routing_resolved(tmp_path, "one_way"))
    request = BreakRequest(place_kind="via", place="SYN-VIA-A", direction=None, duration_s=900,
                           source_text="在合成途經點休息 15 分鐘", origin="free_text")
    breaks = _arranged(prepared, [request], "one_way")
    (waypoint,) = of_kind(prepared, "waypoint")
    assert breaks == [{"after_checkpoint_id": waypoint["checkpoint_id"], "duration_s": 900,
                       "purpose": "rest", "origin": "free_text"}]
    _assert_break_in_eta(prepared, breaks, spy, waypoint["checkpoint_id"], 900)


def test_ac5_s47_a_break_at_the_turnaround_is_in_eta_typ(round_trip, spy):
    _, prepared = round_trip
    request = BreakRequest(place_kind="turnaround", place="turnaround", direction=None, duration_s=1200,
                           source_text="折返點休息 20 分鐘", origin="free_text")
    breaks = _arranged(prepared, [request], "round_trip")
    assert breaks[0]["after_checkpoint_id"] == prepared.turnaround_checkpoint_id
    _assert_break_in_eta(prepared, breaks, spy, prepared.turnaround_checkpoint_id, 1200)


@pytest.mark.parametrize("origin", ["free_text", "clarification"])   # S65 written; S67 answered 「回程」
def test_ac5_s65_s67_a_return_break_maps_to_the_return_waypoint_and_is_in_eta_typ(round_trip, spy, origin):
    _, prepared = round_trip
    request = BreakRequest(place_kind="via", place="SYN-VIA-A", direction="return", duration_s=600,
                           source_text="回程在合成途經點休息", origin=origin)
    breaks = _arranged(prepared, [request], "round_trip")
    outbound, back = of_kind(prepared, "waypoint")
    assert breaks == [{"after_checkpoint_id": back["checkpoint_id"], "duration_s": 600, "purpose": "rest",
                       "origin": origin}]
    assert back["after_seg_count"] > of_kind(prepared, "turnaround")[0]["after_seg_count"]
    _assert_break_in_eta(prepared, breaks, spy, back["checkpoint_id"], 600)


def test_ac5_s21_both_station_checkpoints_and_the_turnaround_of_the_route_summary(round_trip):
    _, prepared = round_trip
    both = [c for c in of_kind(prepared, "fuel_station") if c["station_ref"] == "SYN-ST-BOTH"]
    stops = [{"checkpoint_id": c["checkpoint_id"], "origin": "replan"} for c in both]
    route, _, checkpoints = prepared.records()
    breaks = list(refuel_breaks(stops, route, checkpoints, 10))
    cand = run(prepared, breaks=breaks, refuel_stops=stops).candidates[0]
    rows = [r for r in cand["fuel_plan"]["checkpoints"] if r["kind"] == "fuel_station"]
    assert [r["checkpoint_id"] for r in rows] == [c["checkpoint_id"] for c in both]
    assert len({r["checkpoint_id"] for r in rows}) == 2 and all(r["station_status"] == "OPEN" for r in rows)
    kinds = {c["checkpoint_id"]: c["kind"] for c in checkpoints}
    assert kinds[prepared.turnaround_checkpoint_id] == "turnaround"          # RouteSummary's turnaround
    assert [r["kind"] for r in cand["fuel_plan"]["checkpoints"]] == ["start", "fuel_station", "turnaround",
                                                                     "fuel_station", "end"]


# ================================================================ C-6 (#30): D16, the end of a round trip

def test_c6_a_round_trip_is_judged_on_its_return_to_the_start(round_trip, spy):
    _, prepared = round_trip
    header, rows = _break_free(prepared)
    (turnaround,) = of_kind(prepared, "turnaround")
    _, turn_safe = checkpoint_arrival(header, rows, turnaround)
    end_safe = rows[-1]["eta_safe"]
    deadline = at(6, 5)
    assert datetime.fromisoformat(turn_safe) <= deadline < datetime.fromisoformat(end_safe)
    result = run(prepared, latest_arrival=deadline, dusk=DuskInput(DUSK, None, None))
    (cand,) = result.candidates
    assert cand["eta_safe_end"] == end_safe                               # the ETA's last segment
    assert cand["rule_results"][0]["reason_code"] == "R1_OVER_LATEST_ARRIVAL"
    assert cand["plan_status"] == "INFEASIBLE" and cand["time_margin_s"] < 0
    assert result.recommended is None


# ================================================================ C-2, C-10, C-12 (#31); C-7 (#30)

def test_c2_rule2_gets_the_label_of_every_checkpoint_of_the_route(round_trip, spy):
    _, prepared = round_trip
    out_station = next(c for c in of_kind(prepared, "fuel_station") if c["station_ref"] == "SYN-ST-OUT")
    stops = [{"checkpoint_id": out_station["checkpoint_id"], "origin": "replan"}]
    route, _, checkpoints = prepared.records()
    breaks = list(refuel_breaks(stops, route, checkpoints, 10))
    result = run(prepared, breaks=breaks, refuel_stops=stops,
                 stations=station_inputs(hours={"SYN-ST-BOTH": ALL_DAY}))     # SYN-ST-OUT: no hours
    for _, kwargs in spy["rule2"]:
        assert kwargs["checkpoint_labels"] == {
            c["checkpoint_id"]: plan.checkpoint_label(c["name"], c["kind"], c["checkpoint_id"])
            for c in checkpoints}
    rule2 = result.candidates[0]["rule_results"][1]
    assert rule2["reason_code"] == "R2_STATION_HOURS_UNKNOWN"
    assert rule2["reason"] == texts.TX_REASON["R2_STATION_HOURS_UNKNOWN"].format(cp="Synthetic Station Out")


def test_c10_c12_rule2_gets_the_very_fuel_computation_of_compute_fuel_plan(round_trip, spy):
    _, prepared = round_trip
    result = run(prepared)
    assert len(spy["fuel"]) == len(spy["rule2"]) == result.candidates_evaluated
    for made, (given, _) in zip(spy["fuel"], spy["rule2"]):
        assert given is made
    for cand, made in zip(result.candidates, spy["fuel"]):
        assert cand["fuel_plan"] == made.plan


def test_c7_and_r30_status_functions_get_complete_candidates_and_recommend_chooses(round_trip, spy):
    _, prepared = round_trip
    result = run(prepared, road_events=RoadEventsInput(True, (), ev("EV-ROAD")))
    chosen = result.recommended
    assert chosen == recommend(result.candidates) and chosen["plan_id"] == "P0-20261122-1645"
    status = result.best_status
    assert status == "FEASIBLE"
    for given in spy["recommend"] + spy["best_status"]:
        assert given and all(len(c) == 11 and len(c["rule_results"]) == 4 for c in given)
    assert len(spy["recommend"]) == 1


def test_r30_the_plan_id_comes_from_the_departure_datetime():
    assert candidate_plan_id(0, at(6, 7, 30)) == "P0-20261122-0607"
    assert candidate_plan_id(2, datetime(2026, 11, 21, 22, 45, 59, 999999, tzinfo=timezone.utc)) == \
        "P2-20261122-0645"
    for bad in ((3, at(6)), (-1, at(6)), (True, at(6)), (0, datetime(2026, 11, 22, 6))):
        with pytest.raises((TypeError, ValueError)):
            candidate_plan_id(*bad)


def test_r30_plan_id_and_departure_time_of_candidates_with_seconds(round_trip):
    _, prepared = round_trip
    result = run(prepared, round_index=1, earliest_departure=at(6, 7, 30), latest_arrival=at(6, 30))
    assert [(c["plan_id"], c["departure_time"]) for c in result.candidates] == [
        ("P1-20261122-0607", "2026-11-22T06:07:30+08:00"), ("P1-20261122-0622", "2026-11-22T06:22:30+08:00")]


def test_r30_the_module_never_sorts_candidates_or_uses_rank_key():
    tree = ast.parse(EVALUATE_PY.read_text(encoding="utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert "rank_key" not in names | attributes
    assert "sorted" not in names and "sort" not in attributes
    for function in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):   # max/min: EV-7's k only
        used = {n.id for n in ast.walk(function) if isinstance(n, ast.Name)} & {"max", "min"}
        assert not used or function.name == "eta_unknown_detail", function.name
    calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "recommend" in calls


# ================================================================ EV-7: an unknown ETA

def test_ev7_an_unknown_eta_names_the_route_categories_without_pace(round_trip):
    resolved, _ = round_trip
    header, categories = build_pace_table(rte.derived_rows(), sorted(rte.TRIP_CURVATURES),
                                          pace_version="user-02", min_segments=10, built_at=rte.BUILT)
    assert all(c["speed_kmh"] is None and c["n_segments"] == 6 for c in categories)
    prepared = prepared_of(resolved, pace=pace_inputs(header, categories))
    used = {s["seg_category"] for s in prepared.records()[1]}
    assert used == {"C1", "C2"}                                             # C3 is not on this route
    detail = "；".join(f"{plan.CATEGORY_NAMES[c]}的路段配速資料還差 4 個路段" for c in ("C1", "C2"))
    cand = run(prepared).candidates[0]
    assert cand["eta_typ_end"] is None and cand["eta_safe_end"] is None and cand["time_margin_s"] is None
    r1, r2 = cand["rule_results"][:2]
    assert (r1["reason_code"], r2["reason_code"]) == ("R1_ETA_UNKNOWN", "R2_ETA_UNKNOWN")
    assert r1["reason"] == r2["reason"] == f"無法估計抵達時間：{detail}。"
    assert cand["plan_status"] == "CONDITIONAL"


def test_ev7_eta_unknown_detail_counts_k_with_a_floor_of_one():
    header = {"min_segments": 2}
    categories = [{"seg_category": "C1", "speed_kmh": 40.0, "n_segments": 6},
                  {"seg_category": "C2", "speed_kmh": None, "n_segments": 5},
                  {"seg_category": "C3", "speed_kmh": None, "n_segments": 0}]
    segments = [{"seg_category": c} for c in ("C3", "C1", "C2")]
    assert eta_unknown_detail(header, categories, segments) == (
        f"{plan.CATEGORY_NAMES['C2']}的路段配速資料還差 1 個路段；{plan.CATEGORY_NAMES['C3']}的路段配速資料還差 2 個路段")
    with pytest.raises(ValueError):
        eta_unknown_detail(header, categories, [{"seg_category": "C1"}])


# ================================================================ AC(6): EV-8, D10, S3

@pytest.mark.parametrize("k", [1, 3, 44])
def test_ac6_rule3_raising_at_the_kth_candidate_is_an_evaluation_failure(round_trip, spy, k):
    _, prepared = round_trip
    stub = Rule3Stub(raise_at=k)
    result = run(prepared, rule3=rule3_input(stub))
    departure = at(6) + timedelta(minutes=15 * (k - 1))
    assert result.failure == texts.TX_EVAL_FAIL.format(
        step=texts.TX_STEP_RULES.format(time=plan.fmt_time(departure)))
    assert plan.fmt_time(departure) in result.failure
    assert result.candidates_evaluated == len(result.candidates) == k - 1
    assert len(stub.calls) == k and len(spy["etas"]) == k                 # stopped at the k-th
    assert not result.completed and result.recommended is None and spy["recommend"] == []
    record = result.evaluation()
    assert (record["completed"], record["candidates_total"], record["candidates_evaluated"]) == (False, 44, k - 1)
    assert result.round_record()["stop_reason"] is None
    for text in strings_of(outputs_of(result)):
        assert LATEST_CLAIM not in text and "SECRET" not in text and "RuntimeError" not in text
        assert not plan.has_coordinate_pair(text) and not plan.has_gpx_name(text)


def _raising(*args, **kwargs):
    raise RuntimeError(SECRET)


@pytest.mark.parametrize("name, step", [
    ("check_category_scheme", texts.TX_STEP_ETA), ("compute_eta", texts.TX_STEP_ETA),
    ("validate_eta_output", texts.TX_STEP_ETA), ("compute_fuel_plan", texts.TX_STEP_FUEL),
    ("judge_rule1", texts.TX_STEP_RULES), ("judge_rule2", texts.TX_STEP_RULES),
    ("judge_rule4", texts.TX_STEP_RULES), ("plan_status", texts.TX_STEP_RULES),
])
def test_ac6_a_failing_step_is_named_with_the_departure(round_trip, monkeypatch, name, step):
    _, prepared = round_trip
    monkeypatch.setattr(E, name, _raising)
    result = run(prepared)
    assert result.failure == texts.TX_EVAL_FAIL.format(step=step.format(time="06:00"))
    assert result.candidates == [] and result.recommended is None and result.best_status == "NO_CANDIDATES"
    assert "SECRET" not in repr(result) and "SECRET" not in json.dumps(result.round_record())


def test_ac6_an_eta_that_does_not_pass_validate_eta_output_is_a_failure(round_trip, monkeypatch):
    _, prepared = round_trip
    monkeypatch.setattr(E, "validate_eta_output", lambda *a, **k: ["eta_headers: synthetic violation"])
    result = run(prepared)
    assert result.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_ETA.format(time="06:00"))


@pytest.mark.parametrize("bad", [
    make_rule_result(2, "R2_FUEL_OK", "合成。", []),                         # not rule 3
    {"rule_id": 3, "result": "PASS"},                                       # not a RuleResult
    "PASS", None,
])
def test_ac6_a_rule3_result_that_is_not_a_rule3_ruleresult_is_a_failure(round_trip, bad):
    _, prepared = round_trip
    result = run(prepared, rule3=rule3_input(Rule3Stub(result=bad)))
    assert result.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_RULES.format(time="06:00"))
    assert result.candidates == []


def test_ac6_rule3_gets_copies_and_its_result_is_copied(round_trip):
    _, prepared = round_trip
    shared = make_rule_result(3, "R3_NO_ALERT_IN_RANGE", "合成的規則 3 結果。", ["EV-FORECAST"])
    stub = Rule3Stub(result=shared)
    result = run(prepared, rule3=rule3_input(stub), latest_arrival=at(6, 30))
    context = stub.calls[0]
    assert context.trip_type == "round_trip" and context.plan_date == DAY
    assert list(context.checkpoints) == prepared.records()[2]
    context.route["n_segments"] = 0
    shared["reason"] = "changed"
    assert result.candidates[0]["rule_results"][2]["reason"] == "合成的規則 3 結果。"
    assert run(prepared, latest_arrival=at(6, 30)).completed


def test_ti_val_rsv_1_a_subnormal_reserve_is_an_evaluation_failure_never_a_pass(round_trip):
    """TI-VAL-RSV-1 (known, not fixed here): `judge_rule2` rejects the `compute_fuel_plan` output of
    `reserve_pct = 5e-324` (its `reserve_l` underflows to 0.0). EV-8 makes it an evaluation failure."""
    _, prepared = round_trip
    result = run(prepared, profile=profile(reserve_pct=5e-324))
    assert result.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_RULES.format(time="06:00"))
    assert result.candidates == [] and result.recommended is None


def test_ac6_no_exception_object_or_chain_is_kept(round_trip, monkeypatch):
    _, prepared = round_trip
    monkeypatch.setattr(E, "compute_eta", _raising)
    result = run(prepared)
    for value in (result.failure, result.candidates, result.evaluation(), result.round_record()):
        assert "RuntimeError" not in repr(value) and "SECRET" not in repr(value)
    with pytest.raises(EvaluationError) as raised:
        try:
            raise KeyError(SECRET)
        except KeyError:
            guarded_eta(prepared, plan_id="P0-AR2", departure_time=at(6), breaks=[], computed_at=NOW)
    error = raised.value
    assert error.__cause__ is None and error.__context__ is None and "SECRET" not in str(error)
    assert error.args == ("no ETA could be computed with the prepared route (EV-3)",)


# ================================================================ AC(7): TL-4

def test_ac7_without_the_rule3_input_the_evaluation_does_not_start(round_trip, spy):
    _, prepared = round_trip
    args = {"round_index": 0, "earliest_departure": at(6), "latest_arrival": at(17), "plan_date": DAY,
            "breaks": [], "refuel_stops": [], "profile": profile(), "start_fuel_pct": 80.0,
            "dusk": DuskInput(DUSK, None, None), "stations": station_inputs(),
            "road_events": RoadEventsInput(False, (), None), "computed_at": NOW}
    with pytest.raises(TypeError):
        evaluate_round(prepared, **args)                                  # no default for rule3
    for bad in (None, Rule3Stub(), lambda ctx: None, rule3_input().evaluate):
        with pytest.raises(TypeError, match="Rule3Input"):
            evaluate_round(prepared, rule3=bad, **args)
    assert spy["order"] == [] and spy["fuel"] == []


# ================================================================ R-29-PLN3-1 / CL-PLN-2

def test_r29_a_catalog_that_cannot_be_built_is_preparation_failed(round_trip):
    resolved, _ = round_trip
    broken = [dict(s) for s in rte.STATIONS]
    del broken[0]["lat"]                                                   # FP-1: a broken station
    result = prepare_route(resolved, pace=pace_inputs(), stations=station_inputs(stations=broken),
                           name=rte.ROUTE_NAME)
    assert type(result) is PreparationFailed and result.message == texts.TX_EVALUATION_FAILED
    assert repr(result) == "PreparationFailed()"


@pytest.mark.parametrize("change", ["scheme", "no_scheme", "no_name", "raising"])
def test_r29_every_ev1_failure_is_preparation_failed_and_keeps_nothing(round_trip, monkeypatch, change):
    resolved, _ = round_trip
    header, categories = copy.deepcopy(PACE)
    name = rte.ROUTE_NAME
    if change == "scheme":
        header["category_scheme"] = "curv-tercile-x"                       # SegmentingError
    elif change == "no_scheme":
        del header["category_scheme"]
    elif change == "no_name":
        name = None                                                        # a routing route needs RT-1
    else:
        monkeypatch.setattr(E, "build_catalog", _raising)
    result = prepare_route(resolved, pace=pace_inputs(header, categories), stations=station_inputs(),
                           name=name)
    assert result == PreparationFailed(texts.TX_EVALUATION_FAILED)
    assert "SECRET" not in repr(result) and not hasattr(result, "__dict__")


def test_r29_preparation_failed_holds_only_the_u17_text():
    with pytest.raises(ValueError):
        PreparationFailed("another text")
    failed = PreparationFailed(texts.TX_EVALUATION_FAILED)
    with pytest.raises(AttributeError):
        failed.message = "x"


class _BadPoint:
    lat = float("nan")
    lon = 0.0


def test_r29_an_ev4_failure_is_an_evaluation_failure_with_round_0_and_no_candidate(round_trip, spy):
    resolved, _ = round_trip
    tracks = dict(rte.TRACKS)
    tracks["T901"] = [_BadPoint()]
    with pytest.raises(CoverageError):
        compute_ridden_share(resolved.route, PACE[0]["trip_ids"], tracks)   # the real failure
    prepared = prepared_of(resolved, pace=pace_inputs(tracks=tracks))
    assert prepared.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_COVERAGE)
    assert prepared.ridden_share_pct is None
    result = run(prepared)
    assert spy["order"] == [] and spy["fuel"] == []
    assert result.failure == prepared.failure and result.candidates == []
    assert result.candidates_total == len(candidate_departures(at(6), at(17))) == 44
    assert result.round_record() == {"round_index": 0, "changes": [], "change_summary": None,
                                     "candidates_evaluated": 0, "best_status": "NO_CANDIDATES",
                                     "stop_reason": None}
    assert result.evaluation()["completed"] is False and result.recommended is None
    with pytest.raises(EvaluationError):
        guarded_eta(prepared, plan_id="P0-AR2", departure_time=at(6), breaks=[], computed_at=NOW)


def test_r29_ev4_value_is_the_one_of_compute_ridden_share_with_the_pace_trips(round_trip):
    resolved, prepared = round_trip
    expected = compute_ridden_share(resolved.route, PACE[0]["trip_ids"], rte.TRACKS).ridden_share_pct
    assert prepared.ridden_share_pct == expected == 50 and prepared.failure is None


def test_r29_rounds_count_their_candidates_and_have_no_stop_reason(round_trip):
    _, prepared = round_trip
    r0 = run(prepared, latest_arrival=at(7))
    r1 = run(prepared, round_index=1, latest_arrival=at(7), rule3=rule3_input(Rule3Stub(raise_at=3)))
    for r, evaluated in ((r0, 4), (r1, 2)):
        assert r.candidates_total == 4 and r.candidates_evaluated == len(r.candidates) == evaluated
    change = [{"kind": "remove_break", "checkpoint_id": prepared.turnaround_checkpoint_id,
               "from_duration_s": 900, "to_duration_s": None}]
    assert r0.round_record()["stop_reason"] is None
    record1 = r1.round_record(changes=change, change_summary="取消在折返點的休息。")
    assert record1["stop_reason"] is None and record1["candidates_evaluated"] == 2
    assert all(c["plan_id"].startswith("P1-") and c["round_index"] == 1 for c in r1.candidates)
    with pytest.raises(ValueError):
        r0.round_record(changes=change, change_summary="x")
    with pytest.raises(ValueError):
        r1.round_record()


# ---------------------------------------------------------------- embedded in a synthetic PlanResult (E-8 style)

def _route_summary(resolved, prepared) -> dict:
    legs = resolved.route.legs
    out_m, back_m = legs[0].distance_m, legs[1].distance_m
    diff = float(plan.fmt_pct1(abs(out_m - back_m) / ((out_m + back_m) / 2) * 100))
    return {"route_id": prepared.route_id, "route_source": "routing", "snapshot_id": resolved.route.snapshot_id,
            "trip_type": "round_trip", "distance_m": out_m + back_m,
            "engine_time_s": sum(leg["engine_time_s"] for leg in resolved.snapshot["legs"]),
            "road_names": [n for leg in legs for n in leg.road_names], "freeway_check": "pass",
            "leg_length_diff_pct": diff, "leg_length_diff_flag": diff > 2,
            "turnaround_checkpoint_id": prepared.turnaround_checkpoint_id,
            "ridden_share_pct": prepared.ridden_share_pct, "route_evidence_id": "EV-ROUTE"}


def _plan_result(kind, resolved, prepared, rounds, breaks, stops) -> dict:
    r = con2.plan_result()
    adopted = r["adopted_conditions"]
    adopted.update({"route_id": prepared.route_id, "plan_date": DAY.isoformat(),
                    "earliest_departure": "2026-11-22T06:00:00+08:00",
                    "latest_arrival": "2026-11-22T17:00:00+08:00", "start_fuel_pct": 80.0,
                    "breaks": copy.deepcopy(breaks), "refuel_stops": copy.deepcopy(stops), "conflicts": [],
                    "requested_at": "2026-11-21T20:00:00+08:00"})
    records = [rd.round_record() for rd in rounds]
    last = rounds[-1]
    r.update({"result_kind": kind, "route": _route_summary(resolved, prepared),
              "evaluation": last.evaluation(), "candidates": [c for rd in rounds for c in rd.candidates],
              "replan_rounds": records,
              "evidence": [ev("EV-ETA", "local_derived"), ev("EV-PROFILE", "local_config"), ev("EV-ROUTE"),
                           ev("EV-DUSK"), ev("EV-STATION"), ev("EV-ROAD"), ev("EV-FORECAST")],
              "created_at": "2026-11-21T20:00:00+08:00"})
    r["evidence"][1]["snapshot_at"] = None
    if kind == "plan":
        records[-1]["stop_reason"] = "found"                               # written by RP-1 (PLN-4)
        r["recommended_plan_id"] = last.recommended["plan_id"]
    else:
        r.update({"recommended_plan_id": None, "explanation": None, "rule5_log": []})
    return r


def test_r29_round_results_fit_a_plan_result_of_both_kinds(round_trip):
    resolved, prepared = round_trip
    both = [c for c in of_kind(prepared, "fuel_station") if c["station_ref"] == "SYN-ST-BOTH"][:1]
    stops = [{"checkpoint_id": c["checkpoint_id"], "origin": "replan"} for c in both]
    route, _, checkpoints = prepared.records()
    breaks = list(refuel_breaks(stops, route, checkpoints, 10))
    args = {"breaks": breaks, "refuel_stops": stops, "road_events": RoadEventsInput(True, (), ev("EV-ROAD"))}
    done = run(prepared, **args)
    result = _plan_result("plan", resolved, prepared, [done], breaks, stops)
    assert plan.validate_plan_response(result) == []
    failed = run(prepared, rule3=rule3_input(Rule3Stub(raise_at=5)), **args)
    result = _plan_result("evaluation_failed", resolved, prepared, [failed], breaks, stops)
    assert plan.validate_plan_response(result) == []
    assert result["evaluation"]["failure"] == texts.TX_EVAL_FAIL.format(
        step=texts.TX_STEP_RULES.format(time="07:00"))
    assert not any(LATEST_CLAIM in s for s in strings_of(result))


def test_r29_round_0_with_no_candidate_fits_an_evaluation_failed_result(round_trip, monkeypatch):
    resolved, prepared = round_trip
    monkeypatch.setattr(E, "check_category_scheme", _raising)
    failed = run(prepared)
    result = _plan_result("evaluation_failed", resolved, prepared, [failed], [], [])
    assert plan.validate_plan_response(result) == []
    assert result["replan_rounds"][0]["best_status"] == "NO_CANDIDATES"


# ================================================================ argument checks (fail closed, no value echoed)

def test_breaks_and_refuel_stops_are_checked_before_anything_runs(round_trip, spy):
    _, prepared = round_trip
    route, _, checkpoints = prepared.records()
    station = of_kind(prepared, "fuel_station")[0]["checkpoint_id"]
    start = of_kind(prepared, "start")[0]["checkpoint_id"]
    waypoint = of_kind(prepared, "waypoint")[0]["checkpoint_id"]

    def brk(cid, purpose="rest", duration=600, origin="rider_profile"):
        return {"after_checkpoint_id": cid, "duration_s": duration, "purpose": purpose, "origin": origin}

    cases = [
        ([brk(start)], []),                                              # at position 0
        ([brk(SECRET)], []),                                             # not on the route
        ([brk(waypoint), brk(waypoint)], []),                            # twice on one checkpoint
        ([brk(waypoint, duration=0)], []), ([brk(waypoint, duration=1.5)], []),
        ([brk(waypoint, origin="planner")], []),
        ([], [{"checkpoint_id": station, "origin": "replan"}]),           # refuel stop without its break
        ([brk(station, purpose="refuel")], []),                          # refuel break without its stop
        ([brk(station, purpose="refuel", origin="replan")], [{"checkpoint_id": waypoint, "origin": "replan"}]),
        ([{**brk(waypoint), "extra": 1}], []), ("x", []), ([], "x"),
    ]
    for breaks, stops in cases:
        with pytest.raises((TypeError, ValueError)) as raised:
            run(prepared, breaks=breaks, refuel_stops=stops)
        assert "SECRET" not in str(raised.value) and route["route_id"] not in str(raised.value)
    assert spy["order"] == []


@pytest.mark.parametrize("position", ["start", "end"])
def test_a_break_after_a_breakable_checkpoint_at_position_0_or_n_is_refused(tmp_path, monkeypatch, spy,
                                                                            position):
    """Contract 4: no break at the start or the end, also after a waypoint there (WP-4 keeps a
    waypoint that maps to an end at that position)."""
    real = E.build_catalog

    def waypoint_at_an_end(*args, **kwargs):
        catalog = real(*args, **kwargs)
        waypoint = next(c for c in catalog.checkpoints if c["kind"] == "waypoint")
        waypoint["after_seg_count"] = 0 if position == "start" else catalog.route["n_segments"]
        return catalog

    monkeypatch.setattr(E, "build_catalog", waypoint_at_an_end)
    prepared = prepared_of(routing_resolved(tmp_path))
    cid = next(c for c in prepared.records()[2]
               if c["kind"] == "waypoint" and c["after_seg_count"] in (0, prepared.n_segments))["checkpoint_id"]
    spy["order"].clear()
    with pytest.raises(ValueError):
        run(prepared, breaks=[{"after_checkpoint_id": cid, "duration_s": 600, "purpose": "rest",
                               "origin": "free_text"}])
    assert spy["order"] == []


@pytest.mark.parametrize("share", [101, -1, 50.0, True, "50"])
def test_r29_a_coverage_value_that_is_not_an_int_0_to_100_is_an_ev4_failure(round_trip, monkeypatch, share):
    resolved, _ = round_trip
    monkeypatch.setattr(E, "compute_ridden_share",
                        lambda *a, **k: types.SimpleNamespace(ridden_share_pct=share))
    prepared = prepared_of(resolved)
    assert prepared.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_COVERAGE)
    assert prepared.ridden_share_pct is None


def test_failed_round_builds_round_0_with_no_candidate_for_a_failure_found_by_the_caller(round_trip):
    _, prepared = round_trip
    failed = E.failed_round(prepared, round_index=0, earliest_departure=at(6), latest_arrival=at(7),
                            step_text=texts.TX_STEP_CATALOG)                  # BR-1's mismatch
    assert failed.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_CATALOG)
    assert (failed.candidates, failed.candidates_total, failed.recommended) == ([], 4, None)
    assert failed.round_record()["best_status"] == "NO_CANDIDATES"
    eta_step = texts.TX_STEP_ETA.format(time="06:00")
    assert E.failed_round(prepared, round_index=0, earliest_departure=at(6), latest_arrival=at(7),
                          step_text=eta_step).failure == texts.TX_EVAL_FAIL.format(step=eta_step)
    for bad in (SECRET, texts.TX_STEP_ETA.format(time="09:00"), texts.TX_STEP_ETA, None):
        with pytest.raises((TypeError, ValueError)) as raised:
            E.failed_round(prepared, round_index=0, earliest_departure=at(6), latest_arrival=at(7),
                           step_text=bad)
        assert "SECRET" not in str(raised.value)


@pytest.mark.parametrize("field, value", [
    ("start_fuel_pct", None), ("start_fuel_pct", float("nan")), ("start_fuel_pct", 101),
    ("start_fuel_pct", True), ("plan_date", "2026-11-22"), ("profile", None), ("round_index", 3),
    ("dusk", None), ("stations", None), ("road_events", None),
    ("computed_at", datetime(2026, 11, 21, 20)), ("latest_arrival", at(6)),
])
def test_the_other_inputs_are_checked_before_anything_runs(round_trip, spy, field, value):
    _, prepared = round_trip
    with pytest.raises((TypeError, ValueError)):
        run(prepared, **{field: value})
    assert spy["order"] == []


def test_argument_errors_have_no_chain_even_inside_a_handler(round_trip):
    _, prepared = round_trip
    with pytest.raises(ValueError) as raised:
        try:
            raise KeyError(SECRET)
        except KeyError:
            run(prepared, start_fuel_pct=None)
    assert raised.value.__context__ is None and raised.value.__cause__ is None


def test_only_this_module_makes_prepared_routes_and_round_evaluations(round_trip):
    _, prepared = round_trip
    with pytest.raises(TypeError):
        PreparedRoute(object(), route_id="RS-0000000000")
    with pytest.raises(TypeError):
        RoundEvaluation(object(), round_index=0, candidates_total=1, candidates=(), failure=None)
    with pytest.raises(AttributeError):
        prepared.failure = None
    result = run(prepared, latest_arrival=at(6, 30))
    with pytest.raises(AttributeError):
        result.failure = None
    for bad in (None, object(), prepared.catalog()):
        with pytest.raises(TypeError):
            run(bad)
    with pytest.raises(TypeError):
        prepare_route(prepared, pace=pace_inputs(), stations=station_inputs(), name=None)


# ================================================================ H-2, DD-PLN-5: nothing of the geometry leaks

FORBIDDEN_KEYS = {"lat", "lon", "lng", "latitude", "longitude", "points", "shape", "polyline", "end_lat",
                  "end_lon", "trip_ids", "tracks", "path", "file"}                      # LM-6's list


def _keys(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from _keys(v)
    elif isinstance(value, list):
        for v in value:
            yield from _keys(v)


def test_h2_no_coordinate_reaches_a_candidate_a_record_or_a_repr(round_trip):
    resolved, prepared = round_trip
    result = run(prepared)
    _, segments, _ = prepared.records()
    values = [s[k] for s in segments for k in ("end_lat", "end_lon")]
    values += [v for leg in resolved.route.legs for p in leg.points[:5] for v in (p.lat, p.lon)]
    coordinates = {repr(v) for v in values if abs(v) > 1e-5}   # 0.0 (the synthetic origin) is too common
    assert len(coordinates) > 10
    texts_out = list(strings_of(outputs_of(result))) + [repr(prepared), repr(PreparationFailed(
        texts.TX_EVALUATION_FAILED)), str(EvaluationError())]
    for text in texts_out:
        assert not plan.has_coordinate_pair(text) and not plan.has_gpx_name(text)
        assert not any(c in text for c in coordinates)
    assert not FORBIDDEN_KEYS & set(_keys(result.candidates + [result.evaluation(), result.round_record()]))
    blob = json.dumps(result.candidates)
    assert not any(c in blob for c in coordinates)
    assert repr(prepared).startswith("PreparedRoute(route_id=") and "end_lat" not in repr(prepared)


# ================================================================ E-9 (CL-PLN-11): isolation

# DD-PLN-3 as used by PLN-3: `plan`, `validator`, `sources`, the `routes` names of SPEC-PLN section 2,
# `pace.compute_eta`, `contracts.validate.validate_eta_output` and the planner's own modules.
PLN3_ALLOWED_PROJECT = (
    "moto_copilot.plan", "moto_copilot.validator", "moto_copilot.sources",
    "moto_copilot.routes.RouteCatalog", "moto_copilot.routes.build_catalog",
    "moto_copilot.routes.check_category_scheme", "moto_copilot.routes.compute_ridden_share",
    "moto_copilot.pace.compute_eta", "moto_copilot.contracts.validate.validate_eta_output",
    "moto_copilot.planner.breaks", "moto_copilot.planner.profile", "moto_copilot.planner.types")
CL_PLN_11_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request",
                       "http.client", "socket", "ssl", "experiments", "moto_copilot.planner.llm")


def _pln3_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in PLN3_ALLOWED_PROJECT):
                bad.append(name)
        elif top in pln2.FORBIDDEN_STDLIB or top not in sys.stdlib_module_names:
            bad.append(name)
    return bad


def test_e9_the_pln3_import_checker_catches_what_it_must():
    source = ("from ..routes import segment_route, build_catalog\nfrom ..routing import get_route\n"
              "from ..routes.rebuild import rebuild_catalog\nfrom ..ingest import gpx\nfrom .llm import steps\n"
              "from ..pace import compute_eta, load_pace_table\nimport anthropic, os\n")
    names = pln2._imports(source, "moto_copilot.planner.evaluate")
    assert sorted(_pln3_violations(names)) == sorted([
        "moto_copilot.routes.segment_route", "moto_copilot.routing.get_route",
        "moto_copilot.routes.rebuild.rebuild_catalog", "moto_copilot.ingest.gpx",
        "moto_copilot.planner.llm.steps", "moto_copilot.pace.load_pace_table", "anthropic", "os"])


def test_e9_ast_evaluate_imports_only_what_dd_pln_3_allows():
    """E-9 by AST (DD-PLN-2, DD-PLN-3, DD-PLN-4, DD-PLN-5): no LLM, HTTP, `routing`, `ingest` or
    `experiments` import; no file, log or environment use; the catalog only through `build_catalog`
    (no `segment_route`, no `rebuild_catalog`)."""
    source = EVALUATE_PY.read_text(encoding="utf-8")
    names = pln2._imports(source, "moto_copilot.planner.evaluate")
    assert names and _pln3_violations(names) == []
    assert pln2._io_violations(source) == []
    words = {n.id for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Name)}
    assert not {"segment_route", "rebuild_catalog", "get_route"} & words


def test_e9_python_isolated_import_of_evaluate_loads_no_llm_and_no_http():
    """CL-PLN-11: a fresh `python -I -c "import moto_copilot.planner.evaluate"`. The package is not
    installed, so the child puts `src` on `sys.path` itself before the import (`-I` leaves neither
    the script directory nor the current directory on it). `routes`, `pace`, `validator` (and what
    they load) may be there, because PLN-3 uses them."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner.evaluate\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    loaded = report["modules"]
    assert {"moto_copilot.planner.evaluate", "moto_copilot.routes", "moto_copilot.pace",
            "moto_copilot.validator"} <= set(loaded)
    for name in CL_PLN_11_FORBIDDEN + ("moto_copilot.routing.http_transport",):
        assert not any(n == name or n.startswith(name + ".") for n in loaded), name


def test_e9_the_package_import_still_does_not_load_evaluate():
    """CL-PLN-10: `import moto_copilot.planner` loads only `form`, `guard` and `plan`."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner\n"
            "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert "moto_copilot.planner.evaluate" not in loaded and "moto_copilot.routes" not in loaded


def test_r34_the_new_names_are_in_the_all_of_evaluate():
    assert sorted(E.__all__) == sorted([
        "CANDIDATE_STEP", "EvaluationError", "PreparationFailed", "PreparedRoute", "RoundEvaluation",
        "candidate_departures", "candidate_plan_id", "eta_unknown_detail", "evaluate_round", "failed_round",
        "guarded_eta", "prepare_route"])
    assert all(hasattr(E, name) for name in E.__all__)
    import moto_copilot.planner as package
    assert not hasattr(package, "evaluate_round")


def test_e7_wording():
    source = EVALUATE_PY.read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == []
    lowered = source.lower()
    for phrase in ("percentile", "p90", "official warning", "google", "only on your", "only on the user",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee"):
        assert phrase not in lowered, phrase


@pytest.mark.parametrize("path", ["src/moto_copilot/planner/evaluate.py", "tests/test_planner_pln3.py"])
def test_lf_line_endings(path):
    """LF in the committed bytes (same check as tests/test_planner_pln2.py, R1-34-03): a tracked
    file's index entry is `i/lf` and its blob has no CR; a file not tracked yet is checked on its
    working-tree bytes."""
    working = (ROOT / path).read_bytes()
    assert b"\r" not in working.replace(b"\r\n", b"\n"), "a lone CR in the working tree"
    tracked = pln2._git("ls-files", "--error-unmatch", "--", path)
    if tracked.returncode != 0:
        assert tracked.returncode == 1 and b"did not match" in tracked.stderr, tracked.stderr
        assert b"\r" not in working, "a file that is not tracked yet must be LF"
        return
    eol = pln2._git("ls-files", "--eol", "--", path)
    assert eol.returncode == 0 and eol.stdout.split()[0] == b"i/lf", eol.stdout
    blob = pln2._git("show", f":{path}")
    assert blob.returncode == 0 and blob.stdout and b"\r" not in blob.stdout
