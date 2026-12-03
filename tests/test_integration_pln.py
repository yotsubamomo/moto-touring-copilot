"""PLN-6 (SPEC-PLN v1, section 6.6; SPLN-AC2): the entry point `moto_copilot.planner.run`, the result
assembly `moto_copilot.planner.assemble`, and the synthetic G-PLN integration.

Follow-ups covered (each named in its test): R-29-PLN6-1, R-29-PLN6-2, R-30-PLN6-1, R-32-PLN6-1 to
R-32-PLN6-5, R-34-PLN6-1, R-34-PLN6-2, R-35-PLN6-1 to R-35-PLN6-4, R-36-PLN6-1, R-37-PLN6-1,
CL-PLN-2, CL-PLN-3, CL-PLN-4, CL-PLN-10, CL-PLN-11, CL-PLN-15, CL-PLN-16, CL-PLN-18, CL-PLN-22.

Every step runs for real: the form check (PLN-1), UNDERSTAND through `LlmPlanner` over a scripted
transport, the interpretation and the one round of questions (PLN-2), the synthetic resolver over
`routing.get_route` (PLN-3 AC(1): synthetic engine replies stored in a SnapshotStore in pytest's
tmp_path and read back in Snapshot Mode; or GPX bytes generated here), `routes.build_catalog` and
`routes.compute_ridden_share` (PLN-3), the break mapping and round 0 (PLN-2), the evaluation with
`pace.compute_eta` behind the guard (PLN-3), the replanning (PLN-4), the validator's rules and
rule 5 (SPEC-VAL) and the assembly (PLN-6).

Everything is synthetic (E-3, H-2): the routes are the synthetic geometry of
tests/test_integration_rte.py (positions made by formula a few kilometres from 0 deg N, 0 deg E,
open ocean); the pace table is built here with `pace.build_pace_table` from the synthetic derived
segment table of that file; the vocabulary (`Synthetic ...` places), the stations (`SYN-ST-*`),
the opening hours, the dusk, the road events (no source), the evidence, the Rider Profile and
rule 3 (an injected stub; W-VAL-R3 is not built) are invented.

The Planner is `LlmPlanner(ScriptedTransport)` only (LM-11, R-37-PLN6-1): the replies are scripted
JSON texts. No test opens a network connection and no `anthropic.Anthropic` is made (E-4); no
`SpendAuthorization` is made. These results show what the program does with these synthetic
inputs and scripted replies only. They are not the language model's behaviour, not results of
AB-1, AB-9 or E2, and not results on real ride data.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import hashlib
import json
import re
import socket
import subprocess
import sys
import traceback
import types
from datetime import datetime

import pytest

import test_integration_rte as rte
import test_plan_con1 as con1
import test_planner_pln2 as pln2
import test_planner_pln3 as pln3
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot import planner as planner_package
from moto_copilot.pace import build_pace_table  # the test builds the synthetic pace table (AC(1))
from moto_copilot.plan import fmt_km, fmt_minutes, fmt_pct, fmt_time, texts
from moto_copilot.planner import assemble as A
from moto_copilot.planner import evaluate as E
from moto_copilot.planner import run as RUN
from moto_copilot.planner.form import FormError, PlanForm
from moto_copilot.planner.guard import has_high_precision_decimal
from moto_copilot.planner.llm import prompts
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.llm.transport import TransportFailure
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary
from moto_copilot.planner.run import (
    BreakBlocked,
    Clarification,
    FormBlocked,
    PendingRun,
    PlanContext,
    PlanOutcome,
    PlannerUnavailable,
    PlanResultInvalid,
    PreparationFailed,
    RefuelUnsupported,
    continue_plan,
    start_plan,
)
from moto_copilot.planner.types import (
    DuskInput,
    ExplainInput,
    ExplainOutput,
    PaceInputs,
    ResolvedRoute,
    RoadEventsInput,
    RuleCode,
    StationInputs,
    StepFailure,
)
from moto_copilot.routes import compute_ridden_share
from moto_copilot.routing import (
    AdoptedRoute,
    acquired_at,
    RouteFailure,
    SnapshotStore,
    TargetGpxRequest,
    ValhallaClient,
    get_route,
)
from moto_copilot.validator import best_status as val_best_status
from moto_copilot.validator import check_traceability, make_rule_result
from moto_copilot.validator import fail_counts as val_fail_counts

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
PLANNER_DIR = SRC_DIR / "moto_copilot" / "planner"
NEW_MODULES = ("assemble", "run")
at, DAY, NOW, DUSK, ev = pln3.at, pln3.DAY, pln3.NOW, pln3.DUSK, pln3.ev
SECRET = "SECRET-PLN6-24.1234, 120.5678 /home/rider/ride.gpx C:\\rider\\a.gpx"
LATEST_CLAIM = "最晚的可行出發時間"
SYSTEMS = {prompts.UNDERSTAND_SYSTEM: "understand", prompts.REPLAN_SYSTEM: "replan",
           prompts.EXPLAIN_SYSTEM: "explain"}


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []
_TRANSPORTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0. At the end of
    each test, every text given to a scripted transport passes LM-6 (S22, AC(5)) and no transport
    got more than one plan's calls (RN-3, AC(6))."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-6 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    _ANTHROPIC_CLIENTS.clear()
    _TRANSPORTS.clear()
    yield
    assert _ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"
    for transport in _TRANSPORTS:
        assert_lm6(transport)
        assert_rn3(transport)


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


# ================================================================ the scripted transport (LM-11)

class ScriptedTransport:
    """LM-11: gives the scripted replies in order and records every (system, user_text). A reply
    may be a str, a `TransportFailure`, an Exception (raised), or a function of (system, user_text)
    that returns the reply (for a REPLAN reply that names the route's own checkpoint codes)."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent: list[tuple[str, str]] = []
        _TRANSPORTS.append(self)

    def send(self, system, user_text):
        self.sent.append((system, user_text))
        if not self.replies:
            raise AssertionError("send was called more often than scripted")
        reply = self.replies.pop(0)
        if callable(reply) and not isinstance(reply, TransportFailure):
            reply = reply(system, user_text)
        if isinstance(reply, Exception):
            raise reply
        return reply

    def steps(self) -> list[str]:
        return [SYSTEMS[system] for system, _ in self.sent]

    def payloads(self, step: str) -> list[dict]:
        return [json.loads(text) for system, text in self.sent if SYSTEMS[system] == step]


def _coordinate_texts() -> frozenset[str]:
    """The written synthetic coordinates (the leading digits of each non-zero latitude and
    longitude of the geometry, the stations and the via), for the leak scans."""
    values = [v for p in rte.OUT[::25] + rte.ENGINE_BACK[::10] for v in p]
    values += [s[k] for s in rte.STATIONS for k in ("lat", "lon")] + [rte.VIA_A["lat"], rte.VIA_A["lon"]]
    return frozenset(f"{v:.6f}" for v in values if abs(v) >= 1e-4)


COORDINATE_TEXTS = _coordinate_texts()


def assert_lm6(transport: ScriptedTransport) -> None:
    """AC(5), S22: every text given to the transport passes LM-6 (the checks of
    `planner.llm.privacy`, which PLN-5 applies before sending) and has no coordinate of the
    synthetic geometry."""
    for system, text in transport.sent:
        assert system in SYSTEMS
        assert not serialized_problem(text)
        assert not outgoing_problem(json.loads(text))
        for written in COORDINATE_TEXTS:
            assert written not in text


def assert_rn3(transport: ScriptedTransport) -> None:
    """AC(6), RN-3: at most 4 calls, at most 1 UNDERSTAND, 2 REPLAN and 1 EXPLAIN."""
    steps = transport.steps()
    assert len(steps) <= 4
    assert steps.count("understand") <= 1 and steps.count("replan") <= 2 and steps.count("explain") <= 1


def test_e4_the_lm6_and_rn3_checks_catch_what_they_must():
    bad = ScriptedTransport()
    bad.sent.append((prompts.EXPLAIN_SYSTEM, json.dumps({"x": "24.1234, 120.5678"})))
    with pytest.raises(AssertionError):
        assert_lm6(bad)
    many = ScriptedTransport()
    many.sent += [(prompts.REPLAN_SYSTEM, "{}")] * 3
    with pytest.raises(AssertionError):
        assert_rn3(many)
    _TRANSPORTS.clear()


# ================================================================ the synthetic world

VIA_POSITION = rte.VIA_A          # the WP-1 position of the via (name "Synthetic via A")
ORIGIN = PlaceOption("SYN-ORIGIN", "landmark", "Synthetic origin", aliases=("合成起點廣場",))
VIA = PlaceOption("SYN-VIA-A", "landmark", "Synthetic via A")
DEST = PlaceOption("SYN-DEST", "landmark", "Synthetic destination")
VOCAB = PlaceVocabulary((ORIGIN, VIA, DEST))
WAYPOINTS = {"round_trip": {"outbound": [VIA_POSITION], "return": [VIA_POSITION]},
             "one_way": {"outbound": [VIA_POSITION]}}

TEXT = "從Synthetic origin出發，經Synthetic via A到Synthetic destination，在Synthetic via A休息 20 分鐘。"
BREAK_QUOTE = "在Synthetic via A休息 20 分鐘"
TEXT_PLAIN = "從Synthetic origin出發，經Synthetic via A到Synthetic destination來回，整趟不休息。"


def the_pace(tracks=None, categories=None) -> PaceInputs:
    """AC(1): the pace table built with `pace.build_pace_table` from the synthetic derived segment
    table (tests/test_integration_rte.py), with the synthetic tracks of its trips."""
    header, built = build_pace_table(rte.derived_rows(), sorted(rte.TRIP_CURVATURES),
                                     pace_version="user-01", min_segments=2, built_at=rte.BUILT)
    return PaceInputs(header, built if categories is None else categories,
                      rte.TRACKS if tracks is None else tracks)


def store_route(directory, trip_type="round_trip", *, out_names=("Synthetic Road 1", "Synthetic Road 2"),
                back_names=("Synthetic Road 1", "Synthetic Road 2")) -> SnapshotStore:
    """A synthetic engine reply adopted and stored once (the engine double of
    tests/test_routing_engine.py); its road names are the given synthetic names."""
    directory.mkdir(parents=True, exist_ok=True)
    store = SnapshotStore(directory)
    if trip_type == "round_trip":
        engine = eng.round_trip_engine(out=eng.route_body(rte.OUT, names=out_names),
                                       back=eng.route_body(rte.ENGINE_BACK, names=back_names),
                                       out_trace=eng.trace_body(rte.OUT),
                                       back_trace=eng.trace_body(rte.ENGINE_BACK))
    else:
        engine = eng.one_way_engine(points=rte.OUT, route=eng.route_body(rte.OUT, names=out_names),
                                    trace=eng.trace_body(rte.OUT))
    assert isinstance(eng.plan(engine, store, eng.engine_request(trip_type)), AdoptedRoute)
    return store


class Resolver:
    """The synthetic resolver (PD-INJ; PLN-3 AC(1)): it checks that the route request is the
    vocabulary's synthetic one and reads the route through `routing.get_route` in Snapshot Mode
    (no engine call), or, with `engine`, in the normal mode against the engine double."""

    def __init__(self, store, *, waypoints=None, engine=None):
        self.store, self.engine = store, engine
        self.waypoints = WAYPOINTS if waypoints is None else waypoints
        self.calls: list[tuple[dict, str]] = []

    def __call__(self, route_request, data_mode):
        self.calls.append((copy.deepcopy(route_request), data_mode))
        assert route_request["origin"]["ref_id"] == "SYN-ORIGIN"
        assert route_request["destination"]["ref_id"] == "SYN-DEST"
        assert [p["ref_id"] for p in route_request["via"]] == ["SYN-VIA-A"]
        assert route_request["target_gpx_ref"] is None
        trip_type = route_request["trip_type"]
        if self.engine is not None:
            route = eng.plan(self.engine, self.store, eng.engine_request(trip_type))
        else:
            assert data_mode == "snapshot"
            route = get_route(eng.engine_request(trip_type), store=self.store,
                              client=ValhallaClient(eng.refusing_transport), snapshot_mode=True)
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, self.store.load(route.snapshot_id),
                             copy.deepcopy(self.waypoints[trip_type]))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class GpxResolver:
    """A target route GPX given as bytes generated here, through `routing.get_route`."""

    def __init__(self, data: bytes):
        self.data = data
        self.calls = 0

    def __call__(self, route_request, data_mode):
        self.calls += 1
        assert route_request["target_gpx_ref"] == sha(self.data)
        assert route_request["origin"] is None and route_request["destination"] is None
        route = get_route(TargetGpxRequest(route_request["trip_type"], data=self.data,
                                           turnaround_km=route_request["target_gpx_turnaround_km"]),
                          store=eng.Untouchable(), client=ValhallaClient(eng.refusing_transport))
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, None, None)


def form(**changes) -> PlanForm:
    values = {"plan_date": DAY, "earliest_departure": at(6), "latest_arrival": at(17),
              "start_fuel_pct": 80.0, "trip_type": None, "free_text": TEXT, "target_gpx_ref": None,
              "target_gpx_turnaround_km": None, "data_mode": "snapshot"}
    values.update(changes)
    return PlanForm(**values)


def understand_reply(**changes) -> str:
    reply = {"trip_type": "round_trip", "origin": {"ref_id": "SYN-ORIGIN"},
             "destination": {"ref_id": "SYN-DEST", "entry_ref_id": None}, "via": [{"ref_id": "SYN-VIA-A"}],
             "route_text": None, "unresolved_names": [],
             "break_requests": [{"place": "SYN-VIA-A", "direction": None, "duration_min": 20,
                                 "source_text": BREAK_QUOTE}],
             "rest_policy": "default", "conflicts": [], "refuel_requests": []}
    reply.update(changes)
    return json.dumps(reply, ensure_ascii=False)


def plain_reply(**changes) -> str:
    """UNDERSTAND of TEXT_PLAIN: a round trip with no break and `rest_policy = none`."""
    return understand_reply(break_requests=[], rest_policy="none", **changes)


def explain_reply(text: str) -> str:
    return json.dumps({"text": text}, ensure_ascii=False)


ALL_DAY = pln3.ALL_DAY


def context(transport=None, *, resolver=None, store=None, tmp_path=None, **changes) -> PlanContext:
    if resolver is None:
        resolver = Resolver(store if store is not None else store_route(tmp_path))
    values = {"profile": pln3.profile(), "vocabulary": VOCAB,
              "planner": LlmPlanner(transport if transport is not None else ScriptedTransport()),
              "resolve_route": resolver, "pace": the_pace(),
              "dusk": DuskInput(DUSK, None, ev("EV-DUSK")), "stations": pln3.station_inputs(),
              "road_events": RoadEventsInput(False, (), None), "rule3": pln3.rule3_input(),
              "request_id": "REQ-PLN6-1", "now": NOW}
    values.update(changes)
    return PlanContext(**values)


def strings_of(value):
    yield from pln3.strings_of(value)


def assert_valid(result: dict) -> None:
    """E-8: every PlanResult and ClarificationRequest passes `plan.validate_plan_response`."""
    assert plan.validate_plan_response(result) == []


def assert_no_coordinates(value) -> None:
    """H-2: no key of LM-6's list and no coordinate-like string anywhere in a result."""
    assert not (set(pln3._keys(value)) & set(pln3.FORBIDDEN_KEYS))
    for s in strings_of(value):
        assert not plan.has_coordinate_pair(s)
        assert not has_high_precision_decimal(s) or "1.23456" in s  # the synthetic test name only
        assert not plan.has_gpx_name(s) and not plan.starts_like_path(s)
    every = list(strings_of(value))
    for written in COORDINATE_TEXTS:
        assert not any(written in s for s in every)


def outcome_result(outcome) -> dict:
    assert type(outcome) is PlanOutcome
    result = outcome.result
    assert_valid(result)
    assert_no_coordinates(result)
    return result


def recommended(result: dict) -> dict:
    found = [c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    assert len(found) == 1
    return found[0]


def last_round(result: dict) -> list[dict]:
    last = result["replan_rounds"][-1]["round_index"]
    return [c for c in result["candidates"] if c["round_index"] == last]


# ---------------------------------------------------------------- the spies

@pytest.fixture
def spy(monkeypatch):
    """Records the calls of the steps the run goes through (by the names the modules use)."""
    log = {"interpret": [], "apply_answers": [], "map_rider_breaks": [], "arrange_round0": [],
           "prepare_route": [], "plan_rounds": [], "build_catalog": [], "compute_eta": [],
           "check_category_scheme": [], "compute_ridden_share": [], "guarded_eta": [],
           "check_traceability": [], "representative_failure": [], "check_form": [],
           "check_vocabulary_for_profile": []}

    def wrap(module, name):
        real = getattr(module, name)

        def wrapper(*args, **kwargs):
            try:
                kept = copy.deepcopy((args, kwargs))
            except Exception:  # noqa: BLE001 - objects that cannot be copied are kept as they are
                kept = (args, kwargs)
            log[name].append(kept)
            out = real(*args, **kwargs)
            log.setdefault("out:" + name, []).append(out)
            return out
        monkeypatch.setattr(module, name, wrapper)

    for name in ("interpret", "apply_answers", "map_rider_breaks", "arrange_round0", "prepare_route",
                 "plan_rounds", "guarded_eta", "check_form", "check_vocabulary_for_profile"):
        wrap(RUN, name)
    for name in ("build_catalog", "compute_eta", "check_category_scheme", "compute_ridden_share"):
        wrap(E, name)
    for name in ("check_traceability", "representative_failure"):
        wrap(A, name)
    return log


# ================================================================ AC(1): the integration (SPLN-AC2)

def test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan(tmp_path, spy):
    """AC(1): start_plan -> Clarification (round trip, a break at the via with no direction) ->
    continue_plan (回程) -> plan (rule 4 UNKNOWN -> CONDITIONAL), through every step."""
    transport = ScriptedTransport(understand_reply(), explain_reply("保守抵達 23:59。"))
    store = store_route(tmp_path)
    resolver = Resolver(store)
    ctx = context(transport, resolver=resolver)

    first = start_plan(form(), ctx)
    assert type(first) is Clarification
    request = first.request
    assert_valid(request)
    assert request == {"request_id": "REQ-PLN6-1", "questions": [{
        "topic": "other", "options": ["去程", "回程", "不安排這段休息"],
        "text": "行程描述中的這段休息，地點在去程與回程都會經過：「" + BREAK_QUOTE
                + "」。請選擇要排在去程或回程，或選擇不安排這段休息。"}]}
    assert type(first.pending) is PendingRun
    assert transport.steps() == ["understand"] and resolver.calls == []

    second = continue_plan(first.pending, {0: "回程"}, ctx)
    result = outcome_result(second)
    assert result["result_kind"] == "plan"
    assert transport.steps() == ["understand", "explain"]          # no second UNDERSTAND (RN-2)

    # every step ran (PLN-1 to PLN-5, SPEC-VAL, routes)
    for name in ("check_form", "check_vocabulary_for_profile", "interpret", "apply_answers",
                 "prepare_route", "map_rider_breaks", "guarded_eta", "arrange_round0", "plan_rounds",
                 "build_catalog", "compute_ridden_share", "check_category_scheme", "compute_eta",
                 "check_traceability"):
        assert spy[name], name
    assert len(spy["compute_eta"]) == len(spy["check_category_scheme"]) == 1 + 44  # AR-2 + 44 candidates
    assert len(resolver.calls) == 1 and resolver.calls[0][1] == "snapshot"

    # the rider's break: at the return waypoint, origin clarification, in eta_typ
    adopted = result["adopted_conditions"]
    assert len(adopted["breaks"]) == 1
    rider = adopted["breaks"][0]
    assert rider["duration_s"] == 1200 and rider["purpose"] == "rest" and rider["origin"] == "clarification"
    rec = recommended(result)
    assert rec["plan_status"] == "CONDITIONAL"
    rules = {r["rule_id"]: r for r in rec["rule_results"]}
    assert rules[4]["result"] == "UNKNOWN" and rules[4]["reason_code"] == "R4_NO_SOURCE"
    assert [rules[n]["result"] for n in (1, 2, 3)] == ["PASS", "PASS", "PASS"]
    mapped_args = spy["map_rider_breaks"][0][0]
    route_record, catalog_checkpoints = mapped_args[2], mapped_args[3]
    turnaround = [c for c in catalog_checkpoints if c["kind"] == "turnaround"][0]
    waypoint = [c for c in catalog_checkpoints if c["checkpoint_id"] == rider["after_checkpoint_id"]][0]
    assert waypoint["kind"] == "waypoint" and waypoint["name"] == "Synthetic via A"
    order = [c["checkpoint_id"] for c in catalog_checkpoints]
    assert order.index(waypoint["checkpoint_id"]) > order.index(turnaround["checkpoint_id"])  # return leg
    eta_calls = [kw for _, kw in spy["compute_eta"]]
    assert eta_calls[0]["breaks"] == []                                   # AR-2's break-free ETA
    assert all(kw["breaks"] == [{"after_checkpoint_id": waypoint["checkpoint_id"], "duration_s": 1200}]
               for kw in eta_calls[1:])                                    # eta_typ has the break
    free_header, free_rows = spy["out:guarded_eta"][0]                    # the 06:00 ETA without breaks
    first_candidate = [c for c in result["candidates"] if c["plan_id"] == "P0-20261122-0600"][0]
    free_end = free_rows[-1]
    gap = (datetime.fromisoformat(first_candidate["eta_typ_end"])
           - datetime.fromisoformat(free_end["eta_typ"])).total_seconds()
    assert gap == 1200                                                     # S65, S67: in eta_typ
    # ridden_share_pct = compute_ridden_share
    resolved = spy["prepare_route"][0][0][0]
    share = compute_ridden_share(resolved.route, ["T901", "T902", "T903"], rte.TRACKS).ridden_share_pct
    assert result["route"]["ridden_share_pct"] == share and type(share) is int

    # rule 5: the template passes, the Planner text is rejected and not in the explanation (S13)
    explanation = result["explanation"]
    assert explanation["planner_text"] is None and explanation["planner_text_status"] == "rejected"
    assert "23:59" not in json.dumps(explanation, ensure_ascii=False)
    assert [(e["attempt"], e["text_origin"], e["result"]) for e in result["rule5_log"]] == [
        (1, "template", "PASS"), (2, "planner", "FAIL"), (3, "final_output", "PASS")]
    assert result["rule5_log"][1]["untraceable_values"] == ["23:59"]
    assert explanation["rule5"]["result"] == "PASS"
    assert explanation["text"].startswith("計畫狀態：CONDITIONAL。")
    assert explanation["citations"] == []


# ================================================================ AC(2): the other paths

def low_fuel_world(tmp_path, *replies, **changes):
    """A round trip with no break and 21 % start fuel: rule 2 FAILs at the end in round 0 (2.52 L,
    6.1 km at 3.5 L/100 km, reserve 2.4 L)."""
    transport = ScriptedTransport(plain_reply(), *replies)
    ctx = context(transport, tmp_path=tmp_path, **changes)
    return transport, ctx, form(free_text=TEXT_PLAIN, start_fuel_pct=21.0)


def _replan_checkpoints(user_text: str) -> list[dict]:
    return json.loads(user_text)["checkpoints"]


def add_refuel(system, user_text) -> str:
    """REPLAN: add a refuel stop at every fuel station strictly inside the route."""
    cps = _replan_checkpoints(user_text)
    end = cps[-1]["distance_km"]
    changes = [{"kind": "add_refuel", "checkpoint_id": c["checkpoint_id"], "to_duration_min": None}
               for c in cps if c["kind"] == "fuel_station" and c["distance_km"] not in ("0.0", end)]
    assert changes
    return json.dumps({"changes": changes})


def add_refuel_first(system, user_text) -> str:
    cps = _replan_checkpoints(user_text)
    end = cps[-1]["distance_km"]
    first = [c for c in cps if c["kind"] == "fuel_station" and c["distance_km"] not in ("0.0", end)][0]
    return json.dumps({"changes": [{"kind": "add_refuel", "checkpoint_id": first["checkpoint_id"],
                                    "to_duration_min": None}]})


def add_break(system, user_text) -> str:
    waypoint = [c for c in _replan_checkpoints(user_text) if c["kind"] == "waypoint"][0]
    return json.dumps({"changes": [{"kind": "add_break", "checkpoint_id": waypoint["checkpoint_id"],
                                    "to_duration_min": 5}]})


def change_break(system, user_text) -> str:
    waypoint = [c for c in _replan_checkpoints(user_text) if c["kind"] == "waypoint"][0]
    return json.dumps({"changes": [{"kind": "change_break_duration",
                                    "checkpoint_id": waypoint["checkpoint_id"], "to_duration_min": 10}]})


def test_ac2_infeasible_then_one_legal_replan_then_found(tmp_path):
    transport, ctx, f = low_fuel_world(tmp_path, add_refuel_first, explain_reply("計畫狀態：CONDITIONAL。"))
    result = outcome_result(start_plan(f, ctx))
    assert result["result_kind"] == "plan"
    assert transport.steps() == ["understand", "replan", "explain"]
    rounds = result["replan_rounds"]
    assert [r["best_status"] for r in rounds] == ["INFEASIBLE", "CONDITIONAL"]
    assert [r["stop_reason"] for r in rounds] == [None, "found"]
    assert rounds[1]["changes"][0]["kind"] == "add_refuel"
    adopted = result["adopted_conditions"]
    assert adopted["refuel_stops"] == [{"checkpoint_id": rounds[1]["changes"][0]["checkpoint_id"],
                                        "origin": "replan"}]
    assert [b["purpose"] for b in adopted["breaks"]] == ["refuel"]          # S12: the last round
    assert adopted["breaks"][0]["duration_s"] == 600
    rec = recommended(result)
    assert rec["round_index"] == 1 and rec["rule_results"][1]["result"] == "PASS"
    assert result["explanation"]["planner_text_status"] == "attached"
    assert "加油安排：在" in result["explanation"]["text"]


def test_ac2_two_replans_still_infeasible_with_the_representative_and_tx_alt(tmp_path, spy):
    transport, ctx, f = low_fuel_world(tmp_path, add_break, change_break)
    result = outcome_result(start_plan(f, ctx))
    assert result["result_kind"] == "infeasible"
    assert transport.steps() == ["understand", "replan", "replan"]        # no EXPLAIN, no third REPLAN
    assert [r["stop_reason"] for r in result["replan_rounds"]] == [None, None, "max_replans"]
    report = result["infeasibility_report"]
    last = last_round(result)
    assert report["representative"]["plan_id"] in {c["plan_id"] for c in last}
    assert spy["representative_failure"] and spy["representative_failure"][-1][0][0] == last
    assert report["alternatives"] == [{"text": "提高出發油量後重新規劃，或改走沿線有加油站的路線。",
                                       "verified": False, "auto_executed": False}]
    counts = val_fail_counts(last)
    assert report["fail_counts"] == counts and counts["rule_2"] == len(last)
    assert report["summary"] == f"最後一輪評估的 {len(last)} 個出發時間都不可行。" + "".join(
        f"規則 {n} 不通過的有 {counts[f'rule_{n}']} 個。" for n in (1, 2, 3, 4) if counts[f"rule_{n}"])
    assert result["explanation"] is None and result["recommended_plan_id"] is None
    assert result["rule5_log"] == []


def test_ac6_rn3_a_plan_with_two_replans_and_an_explanation_makes_four_calls(tmp_path):
    transport, ctx, f = low_fuel_world(tmp_path, add_break, add_refuel_first,
                                       explain_reply("計畫狀態：CONDITIONAL。"))
    result = outcome_result(start_plan(f, ctx))
    assert result["result_kind"] == "plan"
    assert transport.steps() == ["understand", "replan", "replan", "explain"]
    assert len(transport.sent) == 4


@pytest.mark.parametrize("k", [1, 5])
def test_ac2_r29_pln6_1_evaluation_failed_by_rule3_raising(tmp_path, k):
    stub = pln3.Rule3Stub(raise_at=k)
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    ctx = context(transport, tmp_path=tmp_path, rule3=pln3.rule3_input(stub))
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "去程"}, ctx))
    assert result["result_kind"] == "evaluation_failed"
    assert transport.steps() == ["understand"]                            # no EXPLAIN
    evaluation = result["evaluation"]
    assert evaluation["completed"] is False and evaluation["candidates_evaluated"] == k - 1
    assert evaluation["failure"] == texts.TX_EVAL_FAIL.format(
        step=texts.TX_STEP_RULES.format(time=fmt_time(at(6) + (k - 1) * E.CANDIDATE_STEP)))
    assert [r["stop_reason"] for r in result["replan_rounds"]] == [None]
    assert result["replan_rounds"][0]["best_status"] == ("NO_CANDIDATES" if k == 1 else "CONDITIONAL")
    assert result["recommended_plan_id"] is None and result["explanation"] is None
    assert not any(LATEST_CLAIM in s or "SECRET" in s for s in strings_of(result))


def test_ac2_r35_pln6_1_an_ar2_eta_failure_is_evaluation_failed_at_the_earliest_departure(tmp_path, spy):
    """CL-PLN-15: the break-free ETA of AR-2 goes through `guarded_eta`; a pace table whose
    categories do not give an ETA makes it fail before round 0."""
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    ctx = context(transport, tmp_path=tmp_path, pace=the_pace(categories=[]))
    first = start_plan(form(earliest_departure=at(6, 7, 30)), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "evaluation_failed"
    assert result["evaluation"]["failure"] == texts.TX_EVAL_FAIL.format(
        step=texts.TX_STEP_ETA.format(time="06:07"))
    assert result["evaluation"]["candidates_evaluated"] == 0 and result["candidates"] == []
    assert result["replan_rounds"][0]["best_status"] == "NO_CANDIDATES"
    assert len(spy["guarded_eta"]) == 1 and spy["guarded_eta"][0][1]["breaks"] == []
    assert spy["guarded_eta"][0][1]["departure_time"] == at(6, 7, 30)
    assert spy["arrange_round0"] == [] and spy["plan_rounds"] == []
    assert result["adopted_conditions"]["breaks"] == []
    assert transport.steps() == ["understand"]


def test_ac2_r35_pln6_1_an_ev4_failure_is_kept_and_no_ar2_eta_is_computed(tmp_path, spy):
    tracks = dict(rte.TRACKS)
    tracks["T901"] = [pln3._BadPoint()]
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    ctx = context(transport, tmp_path=tmp_path, pace=the_pace(tracks=tracks))
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "evaluation_failed"
    assert result["evaluation"]["failure"] == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_COVERAGE)
    assert result["route"]["ridden_share_pct"] is None
    assert spy["guarded_eta"] == [] and spy["compute_eta"] == [] and spy["map_rider_breaks"] == []


def test_ac2_a_catalog_that_does_not_fit_the_request_is_evaluation_failed_at_the_catalog_step(tmp_path):
    """BR-1: the resolver gave no waypoint, so the catalog has no `waypoint` checkpoint for the via."""
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    resolver = Resolver(store_route(tmp_path), waypoints={"round_trip": {"outbound": [], "return": []}})
    ctx = context(transport, resolver=resolver)
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "evaluation_failed"
    assert result["evaluation"]["failure"] == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_CATALOG)


def test_ac2_r29_pln6_1_a_catalog_that_cannot_be_built_is_preparation_failed(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    stations = StationInputs([{"station_ref": "SYN-ST-BROKEN"}], rte.VERSION, {}, ev("EV-STATION"))
    ctx = context(transport, tmp_path=tmp_path, stations=stations)
    first = start_plan(form(), ctx)
    outcome = continue_plan(first.pending, {0: "回程"}, ctx)
    assert type(outcome) is PreparationFailed
    assert outcome.message == texts.TX_EVALUATION_FAILED
    assert outcome == PreparationFailed(texts.TX_EVALUATION_FAILED) and repr(outcome) == "PreparationFailed()"
    assert transport.steps() == ["understand"]


# ---------------------------------------------------------------- route errors (S14, S15)

ROUTE_ERROR_5_5 = {   # SPEC-001 5.5, written here word for word (not taken from plan.texts)
    "routing_unavailable": ("系統無法產生可採用的路線。",
                            "請檢查起訖點與途經點，或改用已有的路線快照／目標 GPX。如果是路線服務暫時無法使用，請稍後再試。"),
    "highway_in_route": ("路線服務回傳的路線沒有通過國道檢查，系統不採用這條路線。",
                         "增加途經點讓路線避開國道；或提供目標路線 GPX。"),
    "snapshot_missing": ("Snapshot Mode 只使用已保存的路線快照，這個行程沒有對應的快照。",
                         "關閉 Snapshot Mode 後重新規劃；或改成有快照的行程。"),
    "target_gpx_invalid": ("目標路線 GPX 無法當成路線使用：讀不到軌跡點、路線太短，或點與點之間的距離太遠。",
                           "確認檔案路徑與內容；改用記錄較密的 GPX；或改用行程描述。"),
    "end_not_at_start": ("這個 GPX 不是來回的路線：終點沒有回到起點。", "請改選單向，或提供含回程的 GPX。"),
    "turnaround_unconfirmed": ("系統無法確認這個 GPX 的折返點：軌跡不是明確的去回同路，而且沒有指定折返位置，或指定的位置不在軌跡的範圍內。",
                               "指定折返位置（距起點的公里數，大於 0、小於軌跡總長）；或改選單向。"),
}


def assert_route_error(result: dict, code: str, text_key: str, unresolved=()) -> None:
    """S14 (4.13) and S15: no route, no evaluation, empty lists, the 5.5 text word for word; no
    distance and no road name anywhere; the Planner's output is not used as a route."""
    assert result["result_kind"] == "route_error"
    message, actions = ROUTE_ERROR_5_5[text_key] if text_key in ROUTE_ERROR_5_5 else text_key
    assert result["route_error"] == {"code": code, "message": message, "actions": [actions],
                                     "unresolved": list(unresolved)}
    for name in ("route", "evaluation", "recommended_plan_id", "explanation", "infeasibility_report"):
        assert result[name] is None
    for name in ("candidates", "replan_rounds", "rule5_log", "evidence"):
        assert result[name] == []
    adopted = result["adopted_conditions"]
    assert adopted["route_id"] is None and adopted["breaks"] == [] and adopted["refuel_stops"] == []
    every = " ".join(strings_of(result))
    assert re.search(r"[0-9][0-9.]*\s*公里", every) is None and "Synthetic Road" not in every
    assert "distance" not in json.dumps(result)


def gpx_form(data: bytes, trip_type="round_trip", **changes) -> PlanForm:
    return form(free_text=None, target_gpx_ref=sha(data), trip_type=trip_type, **changes)


def gpx_reply() -> str:
    return understand_reply(trip_type=None, origin=None, destination=None, via=[], break_requests=[])


def test_ac2_route_error_not_in_gazetteer_from_un5(tmp_path):
    text = "從Synthetic origin出發，經合成不存在的小鎮到Synthetic destination來回。"
    transport = ScriptedTransport(understand_reply(unresolved_names=["合成不存在的小鎮"], break_requests=[],
                                                   route_text="從Synthetic origin出發"))
    resolver = Resolver(store_route(tmp_path))
    result = outcome_result(start_plan(form(free_text=text), context(transport, resolver=resolver)))
    assert_route_error(result, "not_in_gazetteer",
                       ("行程描述中的「合成不存在的小鎮」不在目前支援的公路與地標清單內，系統沒有產生路線。",
                        "改用清單內的公路或地標重新描述；或提供目標路線 GPX。"),
                       unresolved=["合成不存在的小鎮"])
    assert resolver.calls == [] and transport.steps() == ["understand"]


def test_ac2_route_error_snapshot_missing_from_an_empty_store(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    (tmp_path / "empty").mkdir()
    ctx = context(transport, store=SnapshotStore(tmp_path / "empty"))
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert_route_error(result, "snapshot_missing", "snapshot_missing")


@pytest.mark.parametrize("code, body", [
    ("highway_in_route", {"has_highway": True}),
    ("routing_unavailable", {"warnings": [{"code": 1, "text": "synthetic warning"}]}),
])
def test_ac2_route_errors_of_the_engine_in_the_normal_mode(tmp_path, code, body):
    engine = eng.round_trip_engine(out=eng.route_body(rte.OUT, **body), back=eng.route_body(rte.ENGINE_BACK),
                                   out_trace=eng.trace_body(rte.OUT), back_trace=eng.trace_body(rte.ENGINE_BACK))
    transport = ScriptedTransport(understand_reply(), explain_reply("x"))
    ctx = context(transport, resolver=Resolver(SnapshotStore(tmp_path), engine=engine))
    first = start_plan(form(data_mode="live"), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert_route_error(result, code, code)
    assert list(tmp_path.iterdir()) == []                                 # nothing was stored


@pytest.mark.parametrize("case, points", [
    ("target_gpx_invalid", [rte.OUT[0]]),
    ("end_not_at_start", rte.OUT),
    ("turnaround_unconfirmed", rte.OUT + rte.ENGINE_BACK),
])
def test_ac2_s14_route_errors_of_the_target_gpx_with_both_not_round_trip_texts(case, points):
    data = eng.gpx(points)
    transport = ScriptedTransport(gpx_reply())
    resolver = GpxResolver(data)
    result = outcome_result(start_plan(gpx_form(data), context(transport, resolver=resolver)))
    code = "target_gpx_invalid" if case == "target_gpx_invalid" else "target_gpx_not_round_trip"
    assert_route_error(result, code, case)
    assert resolver.calls == 1


@pytest.mark.parametrize("bad", ["raises", "none", "a dict", "unknown code", "unknown case", "other trip type",
                                 "foreign route id"])
def test_ac2_a_resolver_that_fails_or_misbehaves_is_routing_unavailable(tmp_path, bad):
    """DD-PLN-5: an exception, an unusable result, or a route that is not the request's is a fixed
    route error; nothing of it is kept."""
    store = store_route(tmp_path)
    good = Resolver(store)

    def resolver(route_request, data_mode):
        if bad == "raises":
            raise RuntimeError(SECRET)
        if bad == "none":
            return None
        if bad == "a dict":
            return {"route": SECRET}
        if bad == "unknown code":
            return RouteFailure("break_not_placeable")
        if bad == "unknown case":
            return RouteFailure("target_gpx_not_round_trip", "loop")
        if bad == "foreign route id":
            got = good(dict(route_request, trip_type="round_trip"), data_mode)
            return ResolvedRoute(dataclasses.replace(got.route, trip_type="one_way", route_id="RS-0000000000",
                                                     legs=got.route.legs[:1]), got.snapshot, got.waypoints)
        return good(dict(route_request, trip_type="round_trip"), data_mode)

    transport = ScriptedTransport(plain_reply(trip_type="one_way"))
    result = outcome_result(start_plan(form(free_text=TEXT_PLAIN), context(transport, resolver=resolver)))
    assert_route_error(result, "routing_unavailable", "routing_unavailable")
    assert "SECRET" not in json.dumps(result)


# ---------------------------------------------------------------- the outcomes that are not a PlanResult

class CountingPlanner:
    """A counting fake PlannerSteps (PLN-1 AC(2) is proven here: a blocked form calls nothing)."""

    def __init__(self):
        self.calls = []

    def understand(self, request):
        self.calls.append("understand")
        raise AssertionError("UNDERSTAND must not be called")

    def replan(self, request):
        self.calls.append("replan")
        raise AssertionError("REPLAN must not be called")

    def explain(self, request):
        self.calls.append("explain")
        raise AssertionError("EXPLAIN must not be called")


@pytest.mark.parametrize("text", ["從中正路 123 號出發到Synthetic destination", "在 24.1234, 120.5678 休息",
                                  "123 號 5 樓出發", "讀 ride.gpx 的路線"])
def test_ac2_s26_form_blocked_calls_no_planner(tmp_path, text):
    transport = ScriptedTransport()
    counting = CountingPlanner()
    for planner in (LlmPlanner(transport), counting):
        resolver = Resolver(store_route(tmp_path / str(id(planner))))
        outcome = start_plan(form(free_text=text), context(planner=planner, resolver=resolver))
        assert type(outcome) is FormBlocked
        assert outcome.codes in (("free_text_blocked",), ("free_text_has_file_name",))
        assert all(type(e) is FormError for e in outcome.errors)
        assert outcome.errors[0].message in (texts.TX_INPUT_GUARD, texts.TX_GUARD_FILE)
        assert resolver.calls == []
        assert text not in repr(outcome) and "123" not in repr(outcome)
    assert transport.sent == [] and counting.calls == []


def test_ac2_form_blocked_returns_every_error_and_no_start_fuel_means_no_plan(tmp_path):
    transport = ScriptedTransport()
    outcome = start_plan(form(start_fuel_pct=None, latest_arrival=at(5)), context(transport, tmp_path=tmp_path))
    assert type(outcome) is FormBlocked
    assert outcome.codes == ("start_fuel_missing", "deadline_not_after_departure")
    assert transport.sent == []


@pytest.mark.parametrize("reply", [TransportFailure("refusal"), TransportFailure("budget"),
                                   "not json", RuntimeError(SECRET)])
def test_ac2_planner_unavailable_when_understand_fails(tmp_path, reply):
    transport = ScriptedTransport(reply)
    resolver = Resolver(store_route(tmp_path))
    outcome = start_plan(form(), context(transport, resolver=resolver))
    assert type(outcome) is PlannerUnavailable
    assert outcome.message == "系統目前無法處理這段行程描述，這次沒有產生計畫。請稍後再試。"
    assert resolver.calls == [] and transport.steps() == ["understand"]
    assert repr(outcome) == "PlannerUnavailable()"


def test_ac2_planner_unavailable_for_an_output_that_breaks_un1(tmp_path):
    transport = ScriptedTransport(understand_reply(origin={"ref_id": "SYN-NOT-THERE"}))
    outcome = start_plan(form(), context(transport, tmp_path=tmp_path))
    assert type(outcome) is PlannerUnavailable


def test_r37_pln6_1_privacy_block_at_understand_is_planner_unavailable_and_nothing_is_sent(tmp_path):
    vocabulary = PlaceVocabulary((ORIGIN, VIA, DEST, PlaceOption("SYN-X", "landmark", "Synthetic ride.gpx")))
    transport = ScriptedTransport()
    outcome = start_plan(form(), context(transport, tmp_path=tmp_path, vocabulary=vocabulary))
    assert type(outcome) is PlannerUnavailable and transport.sent == []


def test_r37_pln6_1_an_understand_step_that_raises_is_planner_unavailable(tmp_path):
    class Raising(CountingPlanner):
        def understand(self, request):
            raise RuntimeError(SECRET)
    outcome = start_plan(form(), context(planner=Raising(), tmp_path=tmp_path))
    assert type(outcome) is PlannerUnavailable


def stations_with(*extra, hours=None) -> StationInputs:
    stations = copy.deepcopy(rte.STATIONS) + [dict(s) for s in extra]
    all_hours = {s["station_ref"]: ALL_DAY for s in stations}
    if hours is not None:
        all_hours.update(hours)
    return StationInputs(stations, rte.VERSION, all_hours, ev("EV-STATION"))


def station(ref, name, x, y=-100.0) -> dict:
    return {"station_ref": ref, "name": name, **rte.at_xy(x, y), "on_freeway": False}


def test_r37_pln6_1_privacy_block_at_replan_is_no_valid_change(tmp_path):
    stations = StationInputs([station("SYN-ST-DEC", "Synthetic Station 1.23456", 1900)], rte.VERSION,
                             {"SYN-ST-DEC": ALL_DAY}, ev("EV-STATION"))
    transport, ctx, f = low_fuel_world(tmp_path, stations=stations)
    result = outcome_result(start_plan(f, ctx))
    assert result["result_kind"] == "infeasible"
    assert result["replan_rounds"][-1]["stop_reason"] == "no_valid_change"
    assert transport.steps() == ["understand"]                            # the REPLAN input was not sent


def test_r37_pln6_1_privacy_block_at_explain_is_not_generated(tmp_path):
    store = store_route(tmp_path, out_names=("Synthetic Road 1.23456", "Synthetic Road 2"))
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, store=store)
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "plan"
    assert result["explanation"]["planner_text_status"] == "not_generated"
    assert [e["text_origin"] for e in result["rule5_log"]] == ["template", "final_output"]
    assert transport.steps() == ["understand"]


@pytest.mark.parametrize("reply", [TransportFailure("refusal"), "no json at all", RuntimeError(SECRET),
                                   json.dumps({"text": ""})])
def test_lm8_an_explain_failure_is_not_generated_and_the_plan_stays(tmp_path, reply):
    transport = ScriptedTransport(understand_reply(), reply)
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "plan"
    assert result["explanation"]["planner_text_status"] == "not_generated"
    assert result["explanation"]["planner_text"] is None
    assert [e["attempt"] for e in result["rule5_log"]] == [1, 2]


def test_ac2_refuel_unsupported(tmp_path):
    text = TEXT + "在Synthetic via A加油。"
    transport = ScriptedTransport(understand_reply(refuel_requests=["在Synthetic via A加油"]))
    resolver = Resolver(store_route(tmp_path))
    outcome = start_plan(form(free_text=text), context(transport, resolver=resolver))
    assert type(outcome) is RefuelUnsupported
    assert outcome.messages == ("目前還不支援在行程描述中指定加油的地點：「在Synthetic via A加油」。系統沒有產生計畫。"
                                "請刪除這段描述後重新規劃；加油安排會依油量檢查的結果提出。",)
    assert resolver.calls == []


def test_ac2_break_blocked_when_the_direction_question_is_not_answered(tmp_path):
    transport = ScriptedTransport(understand_reply())
    resolver = Resolver(store_route(tmp_path))
    ctx = context(transport, resolver=resolver)
    first = start_plan(form(), ctx)
    outcome = continue_plan(first.pending, {}, ctx)
    assert type(outcome) is BreakBlocked
    assert outcome.messages == ("行程描述中的這段休息仍然沒有辦法排入：「" + BREAK_QUOTE + "」。系統沒有產生計畫。"
                                "請把休息的地點改成這次行程指定的途經點（來回行程也可以是折返點），或刪除這段休息後重新規劃。",)
    assert resolver.calls == [] and transport.steps() == ["understand"]


def test_cq8_a_missing_answer_is_an_error_not_an_outcome(tmp_path):
    transport = ScriptedTransport(understand_reply(trip_type=None, break_requests=[]))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    assert type(first) is Clarification
    with pytest.raises(ValueError):
        continue_plan(first.pending, {}, ctx)


# ---------------------------------------------------------------- output_validation_error (D13, D14)

def _gate_inputs(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    return result, recommended(result), result["route"]


class ExplainSpy:
    def __init__(self, output):
        self.output, self.calls = output, []

    def __call__(self, request):
        self.calls.append(request)
        return self.output


def _explain_request(candidate, route) -> ExplainInput:
    template = A.compose_template(candidate, route, [])
    return A.explain_input(candidate, route, template, route["trip_type"])


def test_ac2_d13_the_gate_given_a_failing_template_is_output_validation_error(tmp_path):
    """AS-4 unit test: a template that does not pass rule 5 stops the gate; EXPLAIN is not asked."""
    result, candidate, route = _gate_inputs(tmp_path)
    explain = ExplainSpy(ExplainOutput("計畫狀態：CONDITIONAL。"))
    gate = A.rule5_gate("計畫狀態：CONDITIONAL。建議出發時間 23:59。", candidate=candidate, route=route,
                        masks=(), explain=explain, request=_explain_request(candidate, route),
                        checked_at=NOW)
    assert gate.passed is False and gate.explanation is None and explain.calls == []
    assert [(e["text_origin"], e["result"], e["untraceable_values"]) for e in gate.rule5_log] == [
        ("template", "FAIL", ["23:59"])]
    built = A.plan_result(result_kind="output_validation_error",
                          adopted_conditions=result["adopted_conditions"], route=route,
                          route_error_record=None, evaluation=result["evaluation"],
                          candidates=result["candidates"], recommended_plan_id=candidate["plan_id"],
                          replan_rounds=result["replan_rounds"], explanation=gate.explanation,
                          rule5_log=gate.rule5_log, infeasibility=None, evidence_rows=result["evidence"],
                          created_at=NOW)
    assert_valid(built)
    assert built["explanation"] is None and built["recommended_plan_id"] == candidate["plan_id"]


def test_ac2_d13_a_failing_final_check_is_output_validation_error(tmp_path, monkeypatch):
    """AS-4 (3): with the template and the Planner text passing, a final check that fails (INV-J
    makes it impossible with the real checker; forced here) still stops the result."""
    _, candidate, route = _gate_inputs(tmp_path)
    real = A.check_traceability
    calls = []

    def third_fails(text, **kwargs):
        calls.append(text)
        out = real(text, **kwargs)
        return out if len(calls) < 3 else out._replace(result="FAIL", untraceable=("forced",))
    monkeypatch.setattr(A, "check_traceability", third_fails)
    template = A.compose_template(candidate, route, [])
    gate = A.rule5_gate(template.text, candidate=candidate, route=route, masks=(),
                        explain=ExplainSpy(ExplainOutput("計畫狀態：CONDITIONAL。")),
                        request=_explain_request(candidate, route), checked_at=NOW)
    assert gate.passed is False and gate.explanation is None
    assert [e["text_origin"] for e in gate.rule5_log] == ["template", "planner", "final_output"]
    assert calls[2] == template.text + "計畫狀態：CONDITIONAL。"


def test_ac3_d13_d14_end_to_end_a_template_that_fails_is_output_validation_error(tmp_path, monkeypatch):
    """D13: no status is shown, the recommended plan is kept inside, no new evaluation, no EXPLAIN.
    The template is forced to fail (it cannot fail by CL-PLN-4; a failure is a program error)."""
    real = A.compose_template

    def broken(candidate, route, checkpoints):
        good = real(candidate, route, checkpoints)
        return A.Template(good.text + "第 9 段。", good.road_names, good.refuel_names, good.unknown_rules)
    monkeypatch.setattr(RUN, "compose_template", broken)
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "output_validation_error"
    assert result["explanation"] is None and result["recommended_plan_id"] is not None
    assert len(result["replan_rounds"]) == 1 and transport.steps() == ["understand"]
    assert [(e["text_origin"], e["result"]) for e in result["rule5_log"]] == [("template", "FAIL")]
    assert "第 9 段" not in json.dumps({k: v for k, v in result.items() if k != "rule5_log"}, ensure_ascii=False)


def test_as3_s2b_when_the_end_eta_is_unknown(tmp_path):
    """S2b: a pace table whose categories have no speed (fewer segments than `min_segments`) gives
    ETAs of `status = unknown`; the template says no arrival time can be estimated (no time is
    made up), and EXPLAIN gets null times."""
    header, categories = build_pace_table(rte.derived_rows(), sorted(rte.TRIP_CURVATURES),
                                          pace_version="user-02", min_segments=7, built_at=rte.BUILT)
    assert all(c["speed_kmh"] is None for c in categories)
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path, pace=PaceInputs(header, categories, rte.TRACKS))
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "plan"
    rec = recommended(result)
    assert rec["eta_typ_end"] is None and rec["eta_safe_end"] is None and rec["time_margin_s"] is None
    expected = (f"計畫狀態：CONDITIONAL。建議出發時間 {fmt_time(rec['departure_time'])}；無法估計抵達時間。"
                f"路線約 {fmt_km(result['route']['distance_m'])} 公里，主要道路：Synthetic Road 1、Synthetic Road 2。"
                "需要自行確認：" + "、".join(f"規則 {r['rule_id']}" for r in rec["rule_results"]
                                        if r["result"] == "UNKNOWN") + "。")
    assert result["explanation"]["text"] == expected
    sent = transport.payloads("explain")[0]
    assert sent["eta_typ"] is None and sent["eta_safe"] is None and sent["margin_min"] is None
    assert [u["rule_id"] for u in sent["unknown_rules"]] == [r["rule_id"] for r in rec["rule_results"]
                                                              if r["result"] == "UNKNOWN"]


@pytest.mark.parametrize("step", ["raises", "deleted text", "empty text", "a step failure", "other object"])
def test_as4_an_explain_step_without_a_usable_text_is_not_generated(tmp_path, step):
    _, candidate, route = _gate_inputs(tmp_path)

    def explain(request):
        if step == "raises":
            raise RuntimeError(SECRET)
        if step == "a step failure":
            return StepFailure("explain", "refusal")
        if step == "other object":
            return {"text": "計畫狀態：CONDITIONAL。"}
        out = ExplainOutput("計畫狀態：CONDITIONAL。")
        if step == "deleted text":
            object.__delattr__(out, "text")
        else:
            object.__setattr__(out, "text", "")
        return out

    template = A.compose_template(candidate, route, [])
    gate = A.rule5_gate(template.text, candidate=candidate, route=route, masks=(), explain=explain,
                        request=_explain_request(candidate, route), checked_at=NOW)
    assert gate.passed is True and gate.explain_calls == 1
    assert gate.explanation["planner_text_status"] == "not_generated"
    assert [e["text_origin"] for e in gate.rule5_log] == ["template", "final_output"]
    assert "SECRET" not in repr(gate) and "SECRET" not in json.dumps(gate.rule5_log)


@pytest.mark.parametrize("planner_text", ["/home/rider 出發。", "ride.gpx 的路線。"])
def test_as7_a_planner_text_that_rule5_passes_but_v9_refuses_raises_and_returns_nothing(tmp_path, planner_text):
    """AS-7 (fail closed): rule 5 checks values and road writings only, so such a text would be
    attached; V-9 then refuses the result and no partial result is returned (C-14 of the worklog)."""
    transport = ScriptedTransport(understand_reply(), explain_reply(planner_text))
    ctx = context(transport, tmp_path=tmp_path)
    pending = start_plan(form(), ctx).pending
    with pytest.raises(PlanResultInvalid) as caught:
        continue_plan(pending, {0: "回程"}, ctx)
    assert caught.value.violation_ids == ("V-9",)
    assert "rider" not in str(caught.value) and caught.value.__context__ is None


# ================================================================ AC(3): S2, S12, S20; AC(4): H-4

def test_ac3_s2_every_result_kind_has_the_4_3_shape(tmp_path):
    """S2: V-2 is part of `validate_plan_response`, run on every result of this file
    (`outcome_result`); here the five kinds are listed with their fields."""
    shapes = {"plan": (True, True, True, True, False), "infeasible": (True, True, False, False, True),
              "evaluation_failed": (True, True, False, False, False),
              "output_validation_error": (True, True, True, False, False),
              "route_error": (False, False, False, False, False)}
    transport, ctx, f = low_fuel_world(tmp_path)
    transport.replies.append(TransportFailure("refusal"))
    result = outcome_result(start_plan(f, ctx))
    kind = result["result_kind"]
    present = tuple(result[n] is not None for n in ("route", "evaluation", "recommended_plan_id",
                                                    "explanation", "infeasibility_report"))
    assert kind == "infeasible" and present == shapes[kind]
    assert result["evaluation"]["completed"] is True


def test_ac3_s12_adopted_conditions_are_the_last_round_and_nothing_else_changed(tmp_path):
    transport, ctx, f = low_fuel_world(tmp_path, add_break, add_refuel_first, explain_reply("計畫狀態：CONDITIONAL。"))
    result = outcome_result(start_plan(f, ctx))
    adopted = result["adopted_conditions"]
    rounds = result["replan_rounds"]
    kinds = sorted((b["purpose"], b["origin"]) for b in adopted["breaks"])
    assert kinds == [("refuel", "replan"), ("rest", "replan")]
    assert adopted["refuel_stops"][0]["checkpoint_id"] == rounds[2]["changes"][0]["checkpoint_id"]
    assert adopted["earliest_departure"] == "2026-11-22T06:00:00+08:00"
    assert adopted["latest_arrival"] == "2026-11-22T17:00:00+08:00"
    assert adopted["plan_date"] == "2026-11-22" and adopted["start_fuel_pct"] == 21.0
    assert adopted["route_id"] == result["route"]["route_id"] and adopted["free_text"] == TEXT_PLAIN
    assert adopted["requested_at"] == "2026-11-21T20:00:00+08:00" and adopted["data_mode"] == "snapshot"
    assert adopted["route_request"]["trip_type"] == "round_trip"


def test_ac3_s20_the_coverage_and_leg_difference_are_the_route_summary_values(tmp_path, spy):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    route = result["route"]
    resolved = spy["prepare_route"][0][0][0]
    out_m, back_m = (leg.distance_m for leg in resolved.route.legs)
    expected = float(plan.fmt_pct1(abs(out_m - back_m) / ((out_m + back_m) / 2) * 100))
    assert route["leg_length_diff_pct"] == expected and route["leg_length_diff_flag"] == (expected > 2)
    assert route["distance_m"] == out_m + back_m
    assert route["engine_time_s"] == sum(leg["engine_time_s"] for leg in resolved.snapshot["legs"])
    assert route["road_names"] == [n for leg in resolved.route.legs for n in leg.road_names]
    ev_route = [e for e in result["evidence"] if e["evidence_id"] == "EV-ROUTE"][0]
    assert ev_route["snapshot_at"] == acquired_at(resolved.snapshot).astimezone(pln3.PLUS8).isoformat()
    assert route["ridden_share_pct"] == compute_ridden_share(resolved.route, ["T901", "T902", "T903"],
                                                             rte.TRACKS).ridden_share_pct
    # the 5.5 sentences written with these values are traceable to the route summary (S20)
    rec = recommended(result)
    for sentence in (texts.TX_COVERAGE_POSITIVE.format(ridden_share_pct=fmt_pct(route["ridden_share_pct"])),
                     texts.TX_LEG_LENGTH_DIFF.format(leg_length_diff_pct=plan.fmt_pct1(route["leg_length_diff_pct"]))):
        assert check_traceability(sentence, candidate=rec, route_summary=route, mask_names=()).result == "PASS"
    # the road writings of the displayed text are road names of the route (S20, 7.7)
    assert "主要道路：Synthetic Road 1、Synthetic Road 2。" in result["explanation"]["text"]


@pytest.mark.parametrize("planner_text", ["計畫狀態：FEASIBLE。", "FEASIBLE", "這個計畫是 INFEASIBLE，不要出發。",
                                          "計畫狀態：FEASIBLE。規則 4 是 PASS。"])
def test_ac4_h4_planner_text_cannot_change_any_status(tmp_path, planner_text):
    worlds = []
    for text in (planner_text, "計畫狀態：CONDITIONAL。"):
        transport = ScriptedTransport(understand_reply(), explain_reply(text))
        ctx = context(transport, tmp_path=tmp_path / str(len(worlds)))
        worlds.append(outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx)))
    changed, plain = worlds
    assert changed["result_kind"] == plain["result_kind"] == "plan"
    assert changed["candidates"] == plain["candidates"]
    assert changed["recommended_plan_id"] == plain["recommended_plan_id"]
    assert changed["replan_rounds"] == plain["replan_rounds"]
    assert changed["explanation"]["text"] == plain["explanation"]["text"]
    assert changed["explanation"]["text"].startswith("計畫狀態：CONDITIONAL。")
    assert recommended(changed)["plan_status"] == "CONDITIONAL"
    assert changed["explanation"]["rule5"] == plain["explanation"]["rule5"]


# ================================================================ follow-ups

def test_r29_pln6_2_the_producer_invariants_of_c6(tmp_path):
    transport, ctx, f = low_fuel_world(tmp_path, add_break, change_break)
    result = outcome_result(start_plan(f, ctx))
    last = last_round(result)
    assert result["infeasibility_report"]["representative"]["plan_id"] in {c["plan_id"] for c in last}
    counts = {f"rule_{n}": sum(1 for c in last for r in c["rule_results"]
                                if r["rule_id"] == n and r["result"] == "FAIL") for n in (1, 2, 3, 4)}
    assert result["infeasibility_report"]["fail_counts"] == counts == val_fail_counts(last)
    for rnd in result["replan_rounds"]:
        mine = [c for c in result["candidates"] if c["round_index"] == rnd["round_index"]]
        assert rnd["candidates_evaluated"] == len(mine) and rnd["best_status"] == val_best_status(mine)
    route = result["route"]
    assert route["trip_type"] == result["adopted_conditions"]["route_request"]["trip_type"]
    assert route["route_id"][3:] == route["snapshot_id"][3:] and route["route_id"].startswith("RS-")
    for c in result["candidates"]:
        kinds = [cp["kind"] for cp in c["fuel_plan"]["checkpoints"]]
        assert kinds[0] == "start" and kinds[-1] == "end"


def test_r30_pln6_1_the_template_departure_is_df1_of_the_departure_time(tmp_path, spy):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    f = form(earliest_departure=at(6, 0, 30))
    result = outcome_result(continue_plan(start_plan(f, ctx).pending, {0: "回程"}, ctx))
    rec = recommended(result)
    assert rec["departure_time"].endswith(":30+08:00")
    assert f"建議出發時間 {fmt_time(rec['departure_time'])}，" in result["explanation"]["text"]


def test_r30_pln6_1_the_modules_never_rank_or_use_rank_key():
    for module in NEW_MODULES:
        tree = ast.parse((PLANNER_DIR / f"{module}.py").read_text(encoding="utf-8"))
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not {"rank_key", "recommend", "max", "min"} & names, module
        assert "sort" not in attrs, module


def expected_template(rec: dict, route: dict, roads: str | None, stations: str | None) -> str:
    """AS-3, written here from SPEC-CON 4.4(b) word for word (not taken from plan.texts)."""
    text = f"計畫狀態：{rec['plan_status']}。"
    text += (f"建議出發時間 {fmt_time(rec['departure_time'])}，典型抵達 {fmt_time(rec['eta_typ_end'])}，"
             f"保守抵達 {fmt_time(rec['eta_safe_end'])}；時間限制 {fmt_time(rec['time_limit'])}，"
             f"餘裕 {fmt_minutes(rec['time_margin_s'])} 分鐘。")
    km = fmt_km(route["distance_m"])
    text += f"路線約 {km} 公里，主要道路：{roads}。" if roads else f"路線約 {km} 公里。"
    if stations:
        text += f"加油安排：在{stations}加滿。"
    unknown = [r["rule_id"] for r in rec["rule_results"] if r["result"] == "UNKNOWN"]
    if rec["plan_status"] == "CONDITIONAL":
        text += "需要自行確認：" + "、".join(f"規則 {n}" for n in unknown) + "。"
    return text


def test_r32_pln6_1_the_template_and_the_mask_names(tmp_path, spy):
    anchor = PlaceOption("SYN-HOME", "start_anchor", "Synthetic start anchor")
    profile = pln3.profile(start_anchor=anchor)
    transport = ScriptedTransport(understand_reply(), explain_reply("第 7 段的風景很好。"))
    ctx = context(transport, tmp_path=tmp_path, profile=profile)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    rec = recommended(result)
    assert result["explanation"]["text"] == expected_template(rec, result["route"],
                                                              "Synthetic Road 1、Synthetic Road 2", None)
    # CL-VAL-5 (v): the leftover digit 7 rejects the Planner text; the template is shown as it is
    assert result["explanation"]["planner_text_status"] == "rejected"
    assert result["rule5_log"][1]["untraceable_values"] == ["7"]
    assert "第 7 段" not in result["explanation"]["text"]
    # the mask names: vocabulary names and aliases, the start anchor's name, the checkpoint names
    masks = {kw["mask_names"] for _, kw in spy["check_traceability"]}
    assert len(masks) == 1
    checkpoint_names = [c["name"] for c in spy["map_rider_breaks"][0][0][3] if c["name"] is not None]
    allowed = {"Synthetic origin", "合成起點廣場", "Synthetic via A", "Synthetic destination",
               "Synthetic start anchor"} | set(checkpoint_names)
    (used,) = masks
    assert set(used) <= allowed and {"Synthetic origin", "合成起點廣場", "Synthetic start anchor"} <= set(used)
    assert not any("風景" in m for m in used)
    # the untraceable values are neither shown nor sent: EXPLAIN was the last call, and no text
    # given to the transport has the Planner's text
    assert transport.steps() == ["understand", "explain"]
    assert not any("風景" in text for _, text in transport.sent)
    shown = json.dumps({k: v for k, v in result.items() if k != "rule5_log"}, ensure_ascii=False)
    assert "風景" not in shown


def planned_stations_world(tmp_path, stations, **store_names):
    transport = ScriptedTransport(plain_reply(), add_refuel, explain_reply("計畫狀態：CONDITIONAL。"))
    store = store_route(tmp_path, **store_names)
    ctx = context(transport, store=store, stations=stations)
    return transport, ctx


def test_r32_pln6_2_r32_pln6_5_stations_named_or_labelled_and_the_template_passes(tmp_path, spy):
    """CL-PLN-3, CL-PLN-4 point 2: names that are null, `101`, `合成站12` and with 「數字＋單位」 are
    named by their code label; an eligible name is named; the template passes (R-32-PLN6-3)."""
    stations = StationInputs([station("SYN-ST-N0", None, 900), station("SYN-ST-101", "101", 1100),
                              station("SYN-ST-12", "合成站12", 1900), station("SYN-ST-KM", "合成站 5 公里", 2100),
                              station("SYN-ST-OK", "Synthetic Station Good", 2600)],
                             rte.VERSION, {r: ALL_DAY for r in ("SYN-ST-N0", "SYN-ST-101", "SYN-ST-12",
                                                               "SYN-ST-KM", "SYN-ST-OK")}, ev("EV-STATION"))
    transport, ctx = planned_stations_world(tmp_path, stations)
    result = outcome_result(start_plan(form(free_text=TEXT_PLAIN, start_fuel_pct=21.0), ctx))
    assert result["result_kind"] == "plan"
    rec = recommended(result)
    planned = [row["checkpoint_id"] for row in rec["fuel_plan"]["checkpoints"] if row["refuel_planned"]]
    assert len(planned) == 5
    catalog = {c["checkpoint_id"]: c for c in spy["map_rider_breaks"][0][0][3]}
    names = []
    for cid in planned:
        name = catalog[cid]["name"]
        names.append(name if name == "Synthetic Station Good" else f"加油站（{cid}）")
    assert result["explanation"]["text"] == expected_template(rec, result["route"],
                                                              "Synthetic Road 1、Synthetic Road 2",
                                                              "、".join(names))
    assert result["rule5_log"][0]["result"] == "PASS"
    explain = transport.payloads("explain")[0]
    assert explain["refuel_names"] == names                               # CL-PLN-4 point 4
    assert explain["road_names"] == ["Synthetic Road 1", "Synthetic Road 2"]


@pytest.mark.parametrize("out_names, back_names", [
    (("330", "1"), ("00", "84.0")),                 # R-32-PLN6-5, the listed names
    (("2", "6.1"), ("16", "57")),                   # equal to this plan's margin, distance and times
])
def test_r32_pln6_5_digit_only_road_names_and_the_template_passes(tmp_path, out_names, back_names):
    transport = ScriptedTransport(understand_reply(), explain_reply("主要道路是 330 公里。"))
    store = store_route(tmp_path, out_names=out_names, back_names=back_names)
    ctx = context(transport, store=store)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    rec = recommended(result)
    roads = "、".join(out_names + back_names)
    assert result["explanation"]["text"] == expected_template(rec, result["route"], roads, None)
    assert [(e["text_origin"], e["result"]) for e in result["rule5_log"]] == [
        ("template", "PASS"), ("planner", "FAIL"), ("final_output", "PASS")]
    assert result["explanation"]["planner_text_status"] == "rejected"     # a road name with a unit
    assert transport.payloads("explain")[0]["road_names"] == list(out_names + back_names)
    if out_names == ("2", "6.1"):
        assert f"餘裕 {fmt_minutes(rec['time_margin_s'])} 分鐘" == "餘裕 2 分鐘"
        assert fmt_km(result["route"]["distance_m"]) == "6.1"


def test_r32_pln6_5_an_unusable_road_name_gives_s3_and_no_road_names_to_explain(tmp_path):
    store = store_route(tmp_path, out_names=("Synthetic Road 1", "合成路 2 公里"))
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, store=store)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    rec = recommended(result)
    assert result["explanation"]["text"] == expected_template(rec, result["route"], None, None)
    assert "主要道路" not in result["explanation"]["text"]
    assert transport.payloads("explain")[0]["road_names"] == []
    assert result["explanation"]["planner_text_status"] == "attached"
    # R-32-PLN6-5: both pass -> final_output passes
    assert [e["result"] for e in result["rule5_log"]] == ["PASS", "PASS", "PASS"]
    assert result["explanation"]["planner_text"] == "計畫狀態：CONDITIONAL。"


def test_r34_pln6_2_a_vocabulary_that_does_not_fit_the_profile_raises_before_understand(tmp_path):
    clash = PlaceOption("SYN-HOME", "start_anchor", "Synthetic origin")    # a place name (CL-PLN-13)
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, tmp_path=tmp_path, profile=pln3.profile(start_anchor=clash))
    with pytest.raises(ValueError) as caught:
        start_plan(form(), ctx)
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert "Synthetic origin" not in str(caught.value)
    assert transport.sent == []


def test_r35_pln6_2_a_road_source_without_ev_road_raises_before_understand(tmp_path):
    transport = ScriptedTransport(understand_reply())
    road = RoadEventsInput(True, (), None)
    with pytest.raises(ValueError, match="CL-PLN-16"):
        start_plan(form(), context(transport, tmp_path=tmp_path, road_events=road))
    assert transport.sent == []


def test_tl5_live_evidence_in_snapshot_mode_raises_before_understand(tmp_path):
    transport = ScriptedTransport(understand_reply())
    dusk = DuskInput(DUSK, None, ev("EV-DUSK", "live_api") | {"fetched_at": "2026-11-21T09:00:00+08:00"})
    with pytest.raises(ValueError):
        start_plan(form(), context(transport, tmp_path=tmp_path, dusk=dusk))
    assert transport.sent == []


@pytest.mark.parametrize("missing", ["tank_capacity_l", "consumption_l_per_100km"])
def test_r35_pln6_4_a_profile_without_tank_or_consumption_has_no_feasible_candidate(tmp_path, missing):
    road = RoadEventsInput(True, (), ev("EV-ROAD", "simulated"))
    worlds = {}
    for name, profile in (("full", pln3.profile()), ("missing", pln3.profile(**{missing: None}))):
        transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：好。"))
        ctx = context(transport, tmp_path=tmp_path / name, profile=profile, road_events=road)
        worlds[name] = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    assert recommended(worlds["full"])["plan_status"] == "FEASIBLE"       # the control
    full = worlds["full"]
    assert full["explanation"]["text"] == expected_template(recommended(full), full["route"],
                                                            "Synthetic Road 1、Synthetic Road 2", None)
    assert "需要自行確認" not in full["explanation"]["text"]               # S5 only for CONDITIONAL
    result = worlds["missing"]
    assert result["result_kind"] == "plan"
    assert all(c["plan_status"] != "FEASIBLE" for c in result["candidates"])
    for c in result["candidates"]:
        rule2 = c["rule_results"][1]
        assert rule2["result"] == "UNKNOWN" and rule2["reason_code"] == "R2_PROFILE_INCOMPLETE"
    assert "需要自行確認：規則 2。" in result["explanation"]["text"]
    road_evidence = [e for e in result["evidence"] if e["evidence_id"] == "EV-ROAD"][0]
    assert road_evidence["simulated"] is True and road_evidence["source_type"] == "simulated"  # NFR5


def test_r35_pln6_3_and_r37_pln6_1_by_ast():
    """No `pace` import and no `compute_eta` name (R-35-PLN6-3); no `SpendAuthorization`,
    `AnthropicTransport` or `planner.llm` (R-37-PLN6-1)."""
    for module in NEW_MODULES:
        source = (PLANNER_DIR / f"{module}.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported = pln2._imports(source, f"moto_copilot.planner.{module}")
        assert not any(n == "moto_copilot.pace" or n.startswith("moto_copilot.pace.") for n in imported)
        assert not any(n.startswith("moto_copilot.planner.llm") for n in imported)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
            {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        assert not {"compute_eta", "SpendAuthorization", "AnthropicTransport", "LlmPlanner"} & names


def test_r36_pln6_1_round_0_comes_only_from_arrange_round0_and_a_refused_arrangement_raises(tmp_path, monkeypatch, spy):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    pending = start_plan(form(), ctx).pending
    outcome_result(continue_plan(pending, {0: "回程"}, ctx))
    (args, kwargs), = spy["plan_rounds"]
    (_, arranged_kwargs), = spy["arrange_round0"]
    assert kwargs["breaks"] == [dict(b) for b in RUN.arrange_round0(**arranged_kwargs)]
    assert kwargs["refuel_stops"] == []
    # a break that is not whole minutes would be refused by plan_rounds: a program error, no outcome
    real = RUN.arrange_round0

    def odd(**kw):
        return tuple(dict(b, duration_s=b["duration_s"] + 1) for b in real(**kw))
    monkeypatch.setattr(RUN, "arrange_round0", odd)
    transport2 = ScriptedTransport(understand_reply())
    ctx2 = context(transport2, tmp_path=tmp_path / "2")
    with pytest.raises(ValueError, match="CL-PLN-18") as caught:
        continue_plan(start_plan(form(), ctx2).pending, {0: "回程"}, ctx2)
    assert caught.value.__context__ is None


def test_a_target_gpx_round_trip_plan_without_a_trip_description(spy):
    """C-9 of #37: with a target GPX alone, UNDERSTAND gets an empty text; the route is the GPX's."""
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    transport = ScriptedTransport(gpx_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, resolver=GpxResolver(data))
    result = outcome_result(start_plan(gpx_form(data), ctx))
    assert result["result_kind"] == "plan"
    assert transport.payloads("understand")[0]["free_text"] == ""
    route = result["route"]
    assert route["route_source"] == "target_gpx" and route["snapshot_id"] is None
    assert route["engine_time_s"] is None and route["leg_length_diff_pct"] is None
    resolved = spy["prepare_route"][0][0][0]
    assert spy["prepare_route"][0][1]["name"] is None
    assert route["distance_m"] == int(round(sum(leg.distance_m for leg in resolved.route.legs)))
    ev_route = [e for e in result["evidence"] if e["evidence_id"] == "EV-ROUTE"][0]
    assert ev_route["source"] == "目標路線 GPX" and ev_route["source_type"] == "local_derived"
    assert ev_route["built_at"] == "2026-11-21T20:00:00+08:00" and ev_route["coverage"] == "來回"
    # AR-1: the default break at the turnaround (no rider break, rest_policy default)
    turnaround = route["turnaround_checkpoint_id"]
    assert any(b["after_checkpoint_id"] == turnaround and b["origin"] == "rider_profile"
               for b in result["adopted_conditions"]["breaks"])
    assert result["adopted_conditions"]["route_request"]["target_gpx_ref"] == sha(data)


def test_as6_the_evidence_of_a_routing_plan(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    rows = {e["evidence_id"]: e for e in result["evidence"]}
    assert list(rows) == ["EV-ETA", "EV-PROFILE", "EV-ROUTE", "EV-DUSK", "EV-STATION", "EV-FORECAST"]
    assert rows["EV-ETA"] == {"evidence_id": "EV-ETA", "source": "個人配速表與路線目錄",
                              "source_type": "local_derived", "fetched_at": None, "snapshot_at": None,
                              "built_at": "2026-11-20T09:00:00+08:00", "version": "user-01",
                              "coverage": rows["EV-ETA"]["coverage"], "simulated": False}
    assert rows["EV-ETA"]["coverage"].startswith("配速行程 3 趟；路線目錄 cat-")
    assert rows["EV-ETA"]["coverage"].endswith("，6 個路段")
    assert rows["EV-PROFILE"]["source_type"] == "local_config" and rows["EV-PROFILE"]["version"] == "profile-synthetic-1"
    assert rows["EV-PROFILE"]["coverage"] == "騎士設定檔"
    route = rows["EV-ROUTE"]
    assert route["source"] == "路線引擎 Valhalla（地圖資料 © OpenStreetMap 貢獻者，ODbL）" and route["source_type"] == "snapshot"
    assert route["coverage"] == "Synthetic origin → Synthetic via A → Synthetic destination；來回"
    assert route["version"].startswith("0.0.0-synthetic；圖資日期 ")
    assert result["explanation"]["citations"] == []


def test_rt1_the_routing_route_is_named_with_the_display_names(tmp_path, spy):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    assert spy["prepare_route"][0][1]["name"] == "Synthetic origin → Synthetic via A → Synthetic destination"
    assert spy["build_catalog"][0][1]["name"] == "Synthetic origin → Synthetic via A → Synthetic destination"


@pytest.mark.parametrize("written, flag", [("2.0", False), ("2.1", True), ("1.9", False)])
def test_as2_the_leg_difference_flag_is_decided_on_the_stored_value(tmp_path, spy, monkeypatch, written, flag):
    """AS-2: the flag is `stored > 2` on the DF-4 value as stored (2.0 is not flagged)."""
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    resolved, prepared = spy["prepare_route"][0][0][0], spy["out:prepare_route"][0]
    monkeypatch.setattr(A, "fmt_pct1", lambda value: written)
    summary = A.route_summary(resolved, prepared)
    assert summary["leg_length_diff_pct"] == float(written) and summary["leg_length_diff_flag"] is flag


# ================================================================ unit tests of the assembly

def test_route_error_records_for_every_code():
    for code in ("routing_unavailable", "highway_in_route", "snapshot_missing", "target_gpx_invalid"):
        message, actions = ROUTE_ERROR_5_5[code]
        assert A.route_error(code) == {"code": code, "message": message, "actions": [actions], "unresolved": []}
    for case in ("end_not_at_start", "turnaround_unconfirmed"):
        message, actions = ROUTE_ERROR_5_5[case]
        assert A.route_error("target_gpx_not_round_trip", case)["message"] == message
    record = A.route_error("not_in_gazetteer", unresolved=["甲地", "乙地"])
    assert record["message"].startswith("行程描述中的「甲地、乙地」不在") and record["unresolved"] == ["甲地", "乙地"]
    for bad in (("break_not_placeable", None), ("target_gpx_not_round_trip", None),
                ("target_gpx_not_round_trip", "loop")):
        with pytest.raises(ValueError):
            A.route_error(*bad)


def test_plan_result_invalid_names_only_the_v_ids(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    fields = {"result_kind": "plan", "adopted_conditions": result["adopted_conditions"],
              "route": result["route"], "route_error_record": None, "evaluation": result["evaluation"],
              "candidates": result["candidates"], "recommended_plan_id": result["recommended_plan_id"],
              "replan_rounds": result["replan_rounds"],
              "explanation": dict(result["explanation"], text="SECRET /home/rider/ride.gpx"),
              "rule5_log": result["rule5_log"], "infeasibility": None, "evidence_rows": result["evidence"],
              "created_at": NOW}
    with pytest.raises(PlanResultInvalid) as caught:
        A.plan_result(**fields)
    assert caught.value.violation_ids == ("V-9",)
    assert "SECRET" not in str(caught.value) and "home" not in str(caught.value)
    assert caught.value.__context__ is None


def test_route_summary_of_a_target_gpx_rounds_half_up():
    assert A._half_up_int(1234.5) == 1235 and A._half_up_int(1234.49) == 1234 and A._half_up_int(2.5) == 3


def test_infeasibility_report_refuses_a_usable_candidate(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    result = outcome_result(continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx))
    with pytest.raises(ValueError):
        A.infeasibility_report(result["candidates"])


# ================================================================ the entry point and its objects

def test_r34_pln6_1_run_is_the_entry_point_with_every_outcome_type():
    from moto_copilot.planner import evaluate, types as planner_types
    expected = {"start_plan", "continue_plan", "FormBlocked", "PlannerUnavailable", "RefuelUnsupported",
                "BreakBlocked", "Clarification", "PlanOutcome", "PreparationFailed"}
    assert expected <= set(RUN.__all__)
    assert all(hasattr(RUN, name) for name in RUN.__all__)
    assert RUN.PreparationFailed is evaluate.PreparationFailed
    assert RUN.Clarification is not planner_types.Clarification            # CL-PLN-23
    assert {"Clarification", "PendingRun"} <= set(RUN.__all__)             # R-38-3 (vi)
    assert RUN.RefuelUnsupported is planner_types.RefuelUnsupported
    assert RUN.BreakBlocked is planner_types.BreakBlocked
    assert set(RUN.OUTCOME_TYPES) == {RUN.FormBlocked, RUN.PlannerUnavailable, RUN.RefuelUnsupported,
                                      RUN.BreakBlocked, RUN.Clarification, RUN.PreparationFailed,
                                      RUN.PlanOutcome}
    assert not hasattr(planner_package, "start_plan") and not hasattr(planner_package, "PlanOutcome")


def test_r34_pln6_1_this_file_imports_the_entry_point_from_run_not_from_the_package():
    tree = ast.parse((ROOT / "tests" / "test_integration_pln.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "moto_copilot.planner":
            assert {a.name for a in node.names} <= {"assemble", "evaluate", "run", "types"}


def test_assemble_all_lists_only_existing_names():
    assert all(hasattr(A, name) for name in A.__all__)
    assert {"rule5_gate", "plan_result", "PlanResultInvalid", "compose_template", "route_summary"} <= set(A.__all__)


def test_only_run_makes_plan_outcomes_and_pending_runs():
    with pytest.raises(TypeError):
        PlanOutcome(object(), {})
    with pytest.raises(TypeError):
        PendingRun(object(), None, None, None, None)
    with pytest.raises(ValueError):
        PlannerUnavailable("other text")
    with pytest.raises(TypeError):
        FormBlocked(())


def test_outcomes_are_read_only_and_give_copies(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    outcome = continue_plan(first.pending, {0: "回程"}, ctx)
    taken = outcome.result
    taken["result_kind"] = "infeasible"
    assert outcome.result_kind == "plan" and outcome.result["result_kind"] == "plan"
    with pytest.raises(AttributeError):
        outcome._result = {}
    with pytest.raises(AttributeError):
        first.pending._form = None


def test_cl_pln_14_reprs_show_no_input(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    outcome = continue_plan(first.pending, {0: "回程"}, ctx)
    for obj in (ctx, first, first.pending, outcome):
        text = repr(obj)
        for word in ("Synthetic", "休息", "REQ-PLN6", "RS-", "2026"):
            assert word not in text, (type(obj).__name__, word)


def test_continue_plan_needs_the_context_of_start_plan(tmp_path):
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, tmp_path=tmp_path)
    pending = start_plan(form(), ctx).pending
    other_vocab = PlaceVocabulary((ORIGIN, VIA, DEST, PlaceOption("SYN-OTHER", "landmark", "Synthetic other")))
    with pytest.raises(ValueError):
        continue_plan(pending, {0: "回程"}, context(transport, tmp_path=tmp_path / "x", vocabulary=other_vocab))
    with pytest.raises(ValueError):
        continue_plan(pending, {0: "回程"}, context(transport, tmp_path=tmp_path / "y",
                                                     profile=pln3.profile(reserve_pct=25)))
    with pytest.raises(TypeError):
        continue_plan(object(), {0: "回程"}, ctx)


@pytest.mark.parametrize("field, value", [
    ("profile", None), ("vocabulary", VOCAB.options), ("planner", object()), ("resolve_route", "x"),
    ("pace", {}), ("dusk", None), ("stations", None), ("road_events", None), ("rule3", None),
    ("request_id", ""), ("now", NOW.replace(tzinfo=None)),
])
def test_the_context_is_checked_when_it_is_built(tmp_path, field, value):
    with pytest.raises((TypeError, ValueError)):
        context(tmp_path=tmp_path, **{field: value})


def test_errors_of_the_entry_points_have_no_chain_and_echo_nothing(tmp_path):
    ctx = context(tmp_path=tmp_path)
    for call in (lambda: start_plan(SECRET, ctx), lambda: start_plan(form(), SECRET),
                 lambda: continue_plan(SECRET, {}, ctx)):
        try:
            raise KeyError(SECRET)
        except KeyError:
            with pytest.raises(TypeError) as caught:
                call()
        assert caught.value.__context__ is None and caught.value.__cause__ is None
        assert "SECRET" not in str(caught.value) and "SECRET" not in repr(caught.value.args)


def test_tl4_without_rule3_no_plan_starts(tmp_path):
    with pytest.raises(TypeError):
        context(tmp_path=tmp_path, rule3=None)



# ================================================================ #38 cycle 1: R1-38-01, R1-38-02, R-38-1 to R-38-4

def _caught(call):
    """Calls `call` while a caller exception (with the sentinel) is being handled; returns the
    error it raised."""
    try:
        raise RuntimeError(SECRET)
    except RuntimeError:
        try:
            call()
        except Exception as error:  # noqa: BLE001 - the error under test
            return error
    raise AssertionError("an error was expected")


def assert_fixed(error, kind, *, sentinel=SECRET) -> None:
    """R1-38-01, R1-38-02: the error keeps its kind, its message has no input, and nothing is
    chained (also with a caller exception pending)."""
    assert isinstance(error, kind), type(error)
    formatted = "".join(traceback.format_exception(error))
    for piece in (sentinel, "24.1234", "/home/rider", "ride.gpx"):
        assert piece not in str(error) and piece not in repr(error.args)
        assert piece not in formatted                                     # R2-38-01: the fifth surface
    assert error.__cause__ is None and error.__context__ is None


def test_r1_38_01_a_malformed_tool_built_at_through_start_plan_is_a_fixed_error():
    """The reproduction of R1 3.1 through the real `start_plan` exit: the pace header's `built_at`
    is a sentinel; `datetime.fromisoformat` would word it."""
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    pace = the_pace()
    header = dict(pace.header, built_at=SECRET)
    transport = ScriptedTransport(gpx_reply())
    ctx = context(transport, resolver=GpxResolver(data), pace=PaceInputs(header, pace.categories, pace.tracks))
    error = _caught(lambda: start_plan(gpx_form(data), ctx))
    assert_fixed(error, ValueError)
    assert "ISO 8601" in str(error)
    assert transport.steps() == ["understand"]


@pytest.mark.parametrize("call", ["start_plan", "continue_plan", "route_error", "plan_result", "rule5_gate"])
def test_r1_38_01_an_unknown_keyword_is_a_fixed_type_error(call):
    target = {"start_plan": start_plan, "continue_plan": continue_plan, "route_error": A.route_error,
              "plan_result": A.plan_result, "rule5_gate": A.rule5_gate}[call]
    error = _caught(lambda: target(**{SECRET: None}))
    assert_fixed(error, TypeError)
    assert str(error).endswith("failed (TypeError); the details are not shown")


def test_r1_38_01_errors_of_other_modules_keep_their_kind_and_get_a_fixed_message(tmp_path, monkeypatch):
    """A configuration or program error of another module keeps its builtin kind; its message is
    replaced by a fixed one that names the step (CL-PLN-13, CQ-8, CL-PLN-18)."""
    def secret_value_error(*args, **kwargs):
        raise ValueError(SECRET)
    for name, call in (("check_vocabulary_for_profile", "start"), ("check_tool_evidence", "start"),
                       ("apply_answers", "continue"), ("plan_rounds", "continue")):
        with monkeypatch.context() as patch:
            patch.setattr(RUN, name, secret_value_error)
            transport = ScriptedTransport(understand_reply())
            ctx = context(transport, tmp_path=tmp_path / name)
            if call == "start":
                error = _caught(lambda: start_plan(form(), ctx))
            else:
                patch.undo()
                pending = start_plan(form(), ctx).pending
                patch.setattr(RUN, name, secret_value_error)
                error = _caught(lambda: continue_plan(pending, {0: "回程"}, ctx))
        assert_fixed(error, ValueError)
        assert {"check_vocabulary_for_profile": "CL-PLN-13", "check_tool_evidence": "TL-5",
                "apply_answers": "CQ-8", "plan_rounds": "CL-PLN-18"}[name] in str(error)


def test_r1_38_01_a_foreign_lookup_error_keeps_a_builtin_kind(tmp_path, monkeypatch):
    def secret_key_error(*args, **kwargs):
        raise KeyError(SECRET)
    monkeypatch.setattr(RUN, "route_summary", secret_key_error)
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, tmp_path=tmp_path)
    pending = start_plan(form(), ctx).pending
    error = _caught(lambda: continue_plan(pending, {0: "回程"}, ctx))
    assert_fixed(error, LookupError)


def test_r1_38_01_plan_result_invalid_keeps_its_v_ids_through_the_entry_point(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("/home/rider 出發。"))
    ctx = context(transport, tmp_path=tmp_path)
    pending = start_plan(form(), ctx).pending
    error = _caught(lambda: continue_plan(pending, {0: "回程"}, ctx))
    assert type(error) is PlanResultInvalid and error.violation_ids == ("V-9",)
    assert_fixed(error, ValueError, sentinel="/home/rider")


def _valid_outcomes(tmp_path):
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    clarification = start_plan(form(), ctx)
    outcome = continue_plan(clarification.pending, {0: "回程"}, ctx)
    blocked = start_plan(form(free_text="中正路 123 號"), ctx)
    return ctx, clarification, outcome, blocked


def test_r1_38_02_constructors_and_setters_are_behind_the_boundary(tmp_path):
    ctx, clarification, outcome, blocked = _valid_outcomes(tmp_path)
    template = A.Template("x", (), (), ())
    calls = {
        "PlanContext()": (lambda: PlanContext(), TypeError),
        "PlanContext(bad keyword)": (lambda: PlanContext(**{SECRET: 1}), TypeError),
        "PlanContext(bad request_id)": (lambda: context(tmp_path=tmp_path / "x", request_id="\x00" + SECRET),
                                        ValueError),
        "FormBlocked(sentinel)": (lambda: FormBlocked(SECRET), TypeError),
        "FormBlocked(bad keyword)": (lambda: FormBlocked(**{SECRET: 1}), TypeError),
        "PlannerUnavailable(sentinel)": (lambda: PlannerUnavailable(SECRET), ValueError),
        "PlannerUnavailable.message =": (lambda: setattr(PlannerUnavailable(texts.TX_PLANNER_UNAVAILABLE),
                                                         "message", SECRET), AttributeError),
        "PlanOutcome(...)": (lambda: PlanOutcome(SECRET, {}), TypeError),
        "PlanOutcome._result =": (lambda: setattr(outcome, "_result", SECRET), AttributeError),
        "PendingRun(...)": (lambda: PendingRun(SECRET, None, None, None, None), TypeError),
        "PendingRun._form =": (lambda: setattr(clarification.pending, "_form", SECRET), AttributeError),
        "Clarification(...)": (lambda: RUN.Clarification(SECRET, SECRET), TypeError),
        "Clarification.pending =": (lambda: setattr(clarification, "pending", SECRET), AttributeError),
        "FormBlocked.errors =": (lambda: setattr(blocked, "errors", SECRET), AttributeError),
        "PlanContext.now =": (lambda: setattr(ctx, "now", SECRET), AttributeError),
        "PlanContext.<unknown> =": (lambda: setattr(ctx, SECRET, 1), (TypeError, AttributeError)),
        "Template.text =": (lambda: setattr(template, "text", SECRET), AttributeError),
        "Template(bad arity)": (lambda: A.Template(SECRET), TypeError),
        "Rule5Gate.passed =": (lambda: setattr(A.Rule5Gate(True, None, [], 0), "passed", SECRET),
                               AttributeError),
    }
    for label, (call, kind) in calls.items():
        error = _caught(call)
        assert_fixed(error, kind)
        assert error.__context__ is None and error.__cause__ is None, label


def test_r38_3_i_ii_the_clarification_of_a_run_is_run_clarification_with_a_pending_run(tmp_path):
    from moto_copilot.planner import types as planner_types
    transport = ScriptedTransport(understand_reply(), explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    assert type(first) is RUN.Clarification and type(first) is not planner_types.Clarification
    assert isinstance(first, RUN.Clarification) and type(first.pending) is PendingRun
    assert_valid(first.request)
    taken = first.request
    taken["questions"].clear()                                            # a copy at each read
    assert first.request["questions"] and first.request is not first.request
    result = outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert result["result_kind"] == "plan"


def test_r38_3_iii_continue_plan_refuses_anything_that_is_not_a_pending_run(tmp_path, spy):
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, tmp_path=tmp_path)
    first = start_plan(form(), ctx)
    pln2_clarification = spy["out:interpret"][0]                     # PLN-2's own result
    pln2_pending = pln2_clarification.pending
    for value in (pln2_pending, pln2_clarification, first, None, SECRET, {"pending": SECRET}):
        error = _caught(lambda: continue_plan(value, {0: "回程"}, ctx))
        assert_fixed(error, TypeError)
        assert str(error) == "continue_plan takes the PendingRun of a planner.run.Clarification"


def test_r38_3_iv_apply_answers_refuses_a_pending_run(tmp_path):
    from moto_copilot.planner.understand import apply_answers
    transport = ScriptedTransport(understand_reply())
    first = start_plan(form(), context(transport, tmp_path=tmp_path))
    with pytest.raises(TypeError, match="apply_answers takes a PendingPlan"):
        apply_answers(first.pending, {0: "回程"})


def test_r38_3_v_the_repr_of_run_clarification_shows_no_question_or_trip_text(tmp_path):
    text = TEXT.replace("休息 20 分鐘", "休息 20 分鐘SENTINELTEXT")
    reply = understand_reply(break_requests=[{"place": "SYN-VIA-A", "direction": None, "duration_min": 20,
                                              "source_text": BREAK_QUOTE + "SENTINELTEXT"}])
    transport = ScriptedTransport(reply)
    first = start_plan(form(free_text=text), context(transport, tmp_path=tmp_path))
    assert type(first) is RUN.Clarification
    assert "SENTINELTEXT" in json.dumps(first.request, ensure_ascii=False)
    for shown in (repr(first), repr(first.pending), str(first)):
        assert "SENTINELTEXT" not in shown and "Synthetic" not in shown and "休息" not in shown
    assert repr(first) == "Clarification(n_questions=1)"



# ================================================================ #38 cycle 1, correction 2: R2-38-01, R-38-5 to R-38-7

def _raising_ids():
    yield "V-2"
    raise ValueError(SECRET)


@pytest.mark.parametrize("case", ["unknown keyword", "too few", "too many", "iterable raises",
                                  "not iterable"])
def test_r2_38_01_the_plan_result_invalid_constructor_is_behind_the_boundary(case):
    """R2 3: the public constructor of `PlanResultInvalid`, called directly while a caller exception
    is pending; `str`, `repr(args)`, `__cause__`, `__context__` and the formatted traceback."""
    call, kind = {
        "unknown keyword": (lambda: PlanResultInvalid(**{SECRET: None}), TypeError),
        "too few": (lambda: PlanResultInvalid(), TypeError),
        "too many": (lambda: PlanResultInvalid(SECRET, SECRET), TypeError),
        "iterable raises": (lambda: PlanResultInvalid(_raising_ids()), ValueError),
        "not iterable": (lambda: PlanResultInvalid(12345.6789), TypeError),
    }[case]
    error = _caught(call)
    assert_fixed(error, kind)
    assert str(error).startswith("PlanResultInvalid.__init__ failed")


def test_r2_38_01_plan_result_invalid_keeps_only_v_ids_when_it_is_built():
    error = PlanResultInvalid(["V-9", "V-2", "V-9", SECRET, 7])
    assert error.violation_ids == ("V-2", "V-9") and SECRET not in str(error)
    assert str(error) == "the plan result does not conform: V-2, V-9"


def test_r2_38_01_plan_result_invalid_keeps_its_class_and_v_ids_through_start_plan():
    """The normal AS-7 exit through `start_plan` (a target GPX plan goes to the result without
    questions); `continue_plan` is covered by `test_r1_38_01_plan_result_invalid_keeps_…`."""
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    transport = ScriptedTransport(gpx_reply(), explain_reply("/home/rider 出發。"))
    ctx = context(transport, resolver=GpxResolver(data))
    error = _caught(lambda: start_plan(gpx_form(data), ctx))
    assert type(error) is PlanResultInvalid and error.violation_ids == ("V-9",)
    assert_fixed(error, ValueError, sentinel="/home/rider")


def _classes_of_38():
    """Every class that `planner.run` and `planner.assemble` define (found at run time, not listed
    by hand; re-exported classes of other modules are not theirs, CL-PLN-24)."""
    import inspect
    found = []
    for module in (RUN, A):
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ == module.__name__ and cls not in found:
                found.append(cls)
    return found


def test_r2_38_01_every_class_of_38_has_every_public_and_dunder_function_behind_the_boundary():
    classes = _classes_of_38()
    names = {cls.__qualname__ for cls in classes}
    assert {"PlanResultInvalid", "Template", "Rule5Gate", "FormBlocked", "PlannerUnavailable",
            "PlanOutcome", "PendingRun", "Clarification", "PlanContext"} <= names
    unguarded = []
    for cls in classes:
        for name, value in cls.__dict__.items():
            dunder = name.startswith("__") and name.endswith("__")
            if name.startswith("_") and not dunder:
                continue
            if isinstance(value, types.FunctionType) and not getattr(value, "_planner_run_boundary", False):
                unguarded.append(f"{cls.__qualname__}.{name}")
    assert unguarded == []


@pytest.mark.parametrize("cls", _classes_of_38(), ids=lambda c: c.__qualname__)
def test_r2_38_01_every_class_of_38_refuses_an_unknown_keyword_with_a_fixed_error(cls):
    error = _caught(lambda: cls(**{SECRET: None}))
    assert_fixed(error, TypeError)


def test_r38_6_the_re_exported_outcome_classes_are_the_classes_of_pln2_and_pln3():
    from moto_copilot.planner import evaluate, types as planner_types
    assert RUN.BreakBlocked is planner_types.BreakBlocked
    assert RUN.RefuelUnsupported is planner_types.RefuelUnsupported
    assert RUN.PreparationFailed is evaluate.PreparationFailed
    assert not {RUN.BreakBlocked, RUN.RefuelUnsupported, RUN.PreparationFailed} & set(_classes_of_38())


def test_r38_6_the_re_exported_outcomes_built_by_the_product_show_no_sentinel(tmp_path):
    """R-38-6: the three re-exported Outcomes as `start_plan` and `continue_plan` build them; their
    `repr` (and, for `PreparationFailed`, its message) show no sentinel of the trip description or
    of the tool inputs. The quoted trip text in the U-12 and TX-REFUEL-UNSUPPORTED messages is the
    5.5 text by design and is checked word for word elsewhere."""
    mark = "SENTINELRX"
    # RefuelUnsupported
    text = TEXT + f"在Synthetic via A加油{mark}。"
    transport = ScriptedTransport(understand_reply(refuel_requests=[f"在Synthetic via A加油{mark}"]))
    refuel = start_plan(form(free_text=text), context(transport, tmp_path=tmp_path / "r"))
    assert type(refuel) is RUN.RefuelUnsupported and mark not in repr(refuel)
    # BreakBlocked
    reply = understand_reply(break_requests=[{"place": "SYN-VIA-A", "direction": None, "duration_min": 20,
                                              "source_text": BREAK_QUOTE + mark}])
    transport = ScriptedTransport(reply)
    ctx = context(transport, tmp_path=tmp_path / "b")
    first = start_plan(form(free_text=TEXT.replace("20 分鐘", "20 分鐘" + mark)), ctx)
    blocked = continue_plan(first.pending, {}, ctx)
    assert type(blocked) is RUN.BreakBlocked and mark not in repr(blocked)
    # PreparationFailed, with the sentinel in a malformed station input
    stations = StationInputs([{"station_ref": "SYN-ST-BROKEN", "name": mark + SECRET}], rte.VERSION, {},
                             ev("EV-STATION"))
    transport = ScriptedTransport(understand_reply())
    ctx = context(transport, tmp_path=tmp_path / "p", stations=stations)
    failed = continue_plan(start_plan(form(), ctx).pending, {0: "回程"}, ctx)
    assert type(failed) is RUN.PreparationFailed
    for shown in (repr(failed), failed.message):
        assert mark not in shown and "24.1234" not in shown


# ================================================================ E-9 (CL-PLN-11): isolation

PLN6_ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.validator", "moto_copilot.routing.acquired_at",
                        "moto_copilot.routing.RouteFailure", "moto_copilot.planner.assemble",
                        "moto_copilot.planner.breaks", "moto_copilot.planner.evaluate",
                        "moto_copilot.planner.form", "moto_copilot.planner.profile",
                        "moto_copilot.planner.replan", "moto_copilot.planner.types",
                        "moto_copilot.planner.understand", "moto_copilot.kb.store",
                        "moto_copilot.planner.kb_query")
CL_PLN_11_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request",
                       "http.client", "socket", "ssl", "experiments", "moto_copilot.planner.llm")


def _pln6_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in PLN6_ALLOWED_PROJECT):
                bad.append(name)
        elif top in pln2.FORBIDDEN_STDLIB or top not in sys.stdlib_module_names:
            bad.append(name)
    return bad


def test_e9_the_pln6_import_checker_catches_what_it_must():
    source = ("from ..pace import compute_eta\nfrom ..routing import get_route\nfrom ..routes import build_catalog\n"
              "from .llm import steps\nfrom . import llm\nimport anthropic, os\nfrom ..sources import x\n"
              "from .run import start_plan\nfrom ..plan import texts\nfrom ..routing import acquired_at\n")
    names = pln2._imports(source, "moto_copilot.planner.assemble")
    assert sorted(_pln6_violations(names)) == sorted([
        "moto_copilot.pace.compute_eta", "moto_copilot.routing.get_route", "moto_copilot.routes.build_catalog",
        "moto_copilot.planner.llm.steps", "moto_copilot.planner.llm", "anthropic", "os",
        "moto_copilot.sources.x", "moto_copilot.planner.run.start_plan"])


@pytest.mark.parametrize("module", NEW_MODULES)
def test_e9_ast_the_new_modules_import_only_what_dd_pln_3_allows(module):
    """E-9 by AST (DD-PLN-2, DD-PLN-3, DD-PLN-4): no LLM, HTTP, `pace`, `routes`, `sources`, `ingest`,
    `contracts` or `experiments` import; no file, log, print or environment use."""
    source = (PLANNER_DIR / f"{module}.py").read_text(encoding="utf-8")
    names = pln2._imports(source, f"moto_copilot.planner.{module}")
    assert names and _pln6_violations(names) == []
    assert pln2._io_violations(source) == []


@pytest.mark.parametrize("module", NEW_MODULES)
def test_e9_python_isolated_import_loads_no_llm_and_no_http(module):
    """CL-PLN-11: a fresh `python -I -c "import moto_copilot.planner.<module>"`. The package is not
    installed, so the child puts `src` on `sys.path` itself before the import (`-I` leaves neither
    the script directory nor the current directory on it)."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            f"import moto_copilot.planner.{module}\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    loaded = report["modules"]
    assert f"moto_copilot.planner.{module}" in loaded
    for name in CL_PLN_11_FORBIDDEN:
        assert not any(n == name or n.startswith(name + ".") for n in loaded), name


def test_e9_the_package_import_still_loads_only_form_guard_and_plan():
    """CL-PLN-10: `import moto_copilot.planner` does not load `run` or `assemble`."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner\n"
            "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert "moto_copilot.planner.run" not in loaded and "moto_copilot.planner.assemble" not in loaded
    assert "anthropic" not in loaded and "moto_copilot.planner.llm" not in loaded


@pytest.mark.parametrize("module", NEW_MODULES)
def test_e7_wording(module):
    source = (PLANNER_DIR / f"{module}.py").read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == []
    lowered = source.lower()
    for phrase in ("percentile", "p90", "official warning", "google", "only on your", "only on the user",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee", "最晚的可行"):
        assert phrase not in lowered, phrase


@pytest.mark.parametrize("path", ["src/moto_copilot/planner/assemble.py", "src/moto_copilot/planner/run.py",
                                  "tests/test_integration_pln.py"])
def test_lf_line_endings(path):
    """LF in the committed bytes (same check as tests/test_planner_pln3.py, R1-34-03)."""
    pln3.test_lf_line_endings(path)
