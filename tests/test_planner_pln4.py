"""PLN-4 (SPEC-PLN v1, section 6.4; R-29-PLN4-1, R-30-PLN4-1, R-35-PLN4-1, R-34-PLN4-1, R-34-PLN45-1,
C-7 of #30, C-12 of #31, TI-VAL-RSV-1, C-2/C-6/C-11 of #35, R-34-PLN-1, CL-PLN-10, CL-PLN-11, NC-34-3):
replanning (`planner.replan`; RP-1 to RP-7).

Everything is synthetic (E-3): the route, the pace table, the stations, the Rider Profile, the dusk,
the road events, the evidence and rule 3 are the synthetic inputs of tests/test_planner_pln3.py
(positions made by formula near 0 deg N, 0 deg E, open ocean; `SYN-ST-*` stations; `Synthetic *`
names). The Planner's REPLAN step is a scripted fake (PD-INJ); no language model is involved (the
real step is PLN-5). No test opens a network connection and no language model client is made (E-4).
The results show what the program does on these synthetic cases only; they are not results of a
language model, of AB-1, AB-9 or of E2.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import json
import re
import socket
import subprocess
import sys
import types
import unicodedata

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
import test_planner_pln2 as pln2
import test_planner_pln3 as pln3
from moto_copilot import plan
from moto_copilot import planner as planner_package
from moto_copilot.plan import DEADLINE_LABELS, texts
from moto_copilot.planner import evaluate as E
from moto_copilot.planner import replan as R
from moto_copilot.planner import types as T
from moto_copilot.planner.breaks import map_rider_breaks, refuel_breaks
from moto_copilot.planner.evaluate import PreparedRoute
from moto_copilot.planner.guard import has_high_precision_decimal
from moto_copilot.planner.replan import ReplanResult, plan_rounds
from moto_copilot.planner.types import (
    BreakRequest,
    DuskInput,
    ReplanChange,
    ReplanInput,
    ReplanOutput,
    RoadEventsInput,
    StepFailure,
)
from moto_copilot.validator import best_status as val_best_status
from moto_copilot.validator import fail_counts as val_fail_counts
from moto_copilot.validator import make_rule_result
from moto_copilot.validator import representative_failure as val_representative_failure

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
REPLAN_PY = SRC_DIR / "moto_copilot" / "planner" / "replan.py"
at, DAY, NOW, DUSK, ev = pln3.at, pln3.DAY, pln3.NOW, pln3.DUSK, pln3.ev
SECRET = "SECRET-PLN4-24.1234, 120.5678 /home/rider/ride.gpx C:\\rider\\a.gpx"


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-4 test")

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


# ================================================================ the scripted Planner (PD-INJ)

class ScriptedPlanner:
    """A fake `PlannerSteps`: REPLAN gives the scripted outputs in order (an Exception is raised);
    it records each ReplanInput. UNDERSTAND and EXPLAIN are not used by PLN-4."""

    def __init__(self, *outputs):
        self.outputs = list(outputs)
        self.requests: list = []

    def understand(self, request):
        raise AssertionError("PLN-4 does not call UNDERSTAND")

    def explain(self, request):
        raise AssertionError("PLN-4 does not call EXPLAIN")

    def replan(self, request):
        self.requests.append(request)
        if not self.outputs:
            raise AssertionError("REPLAN was called more often than scripted")
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def change(kind: str, cid: str, to_min=None) -> ReplanChange:
    return ReplanChange(kind=kind, checkpoint_id=cid, to_duration_min=to_min)


def proposal(*changes) -> ReplanOutput:
    return ReplanOutput(tuple(changes))


FAIL3 = make_rule_result(3, "R3_ALERT_IN_RANGE", "合成的規則 3 結果。", ["EV-FORECAST"])


def all_infeasible():
    """Rule 3 FAIL for every candidate, so no round has a usable candidate (the loop goes on)."""
    return pln3.rule3_input(pln3.Rule3Stub(result=FAIL3))


def go(prepared, planner, **overrides) -> ReplanResult:
    args = {"planner": planner, "rule3": pln3.rule3_input(), "earliest_departure": at(6),
            "latest_arrival": at(9), "plan_date": DAY, "breaks": [], "refuel_stops": [],
            "profile": pln3.profile(), "start_fuel_pct": 80.0,
            "dusk": DuskInput(DUSK, None, ev("EV-DUSK")), "stations": pln3.station_inputs(),
            "road_events": RoadEventsInput(False, (), None), "computed_at": NOW}
    args.update(overrides)
    return plan_rounds(prepared, **args)


@pytest.fixture
def round_trip(tmp_path):
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    return resolved, pln3.prepared_of(resolved)


def cps(prepared: PreparedRoute) -> dict[str, str]:
    """The checkpoints of the synthetic round trip by role (checked against their kinds)."""
    records = prepared.records()[2]
    roles = ("start", "fs_out", "via_out", "fs_both_out", "turn", "fs_both_ret", "via_ret", "end")
    kinds = ("start", "fuel_station", "waypoint", "fuel_station", "turnaround", "fuel_station", "waypoint",
             "end")
    assert [c["kind"] for c in records] == list(kinds)
    return {role: c["checkpoint_id"] for role, c in zip(roles, records)}


def rest(cid: str, minutes: int, origin: str) -> dict:
    return {"after_checkpoint_id": cid, "duration_s": minutes * 60, "purpose": "rest", "origin": origin}


def refuel(prepared, cid: str, origin: str) -> tuple[list[dict], list[dict]]:
    route, _, checkpoints = prepared.records()
    stops = [{"checkpoint_id": cid, "origin": origin}]
    return list(refuel_breaks(stops, route, checkpoints, 10)), stops


@pytest.fixture
def evals(monkeypatch):
    """Records every `evaluate_round` call made by `planner.replan` (the round and its arrangement)."""
    log = []
    real = R.evaluate_round

    def spy(prepared, **kwargs):
        log.append({"round_index": kwargs["round_index"], "breaks": copy.deepcopy(kwargs["breaks"]),
                    "refuel_stops": copy.deepcopy(kwargs["refuel_stops"])})
        return real(prepared, **kwargs)

    monkeypatch.setattr(R, "evaluate_round", spy)
    return log


def plan_result(kind: str, resolved, prepared, result: ReplanResult, start_fuel: float = 80.0) -> dict:
    """A synthetic PlanResult shell around the rounds (E-8 style); it is not the PLN-6 assembly."""
    r = con2.plan_result()
    r["adopted_conditions"].update({
        "route_id": prepared.route_id, "plan_date": DAY.isoformat(),
        "earliest_departure": "2026-11-22T06:00:00+08:00", "latest_arrival": "2026-11-22T09:00:00+08:00",
        "start_fuel_pct": start_fuel, "breaks": result.breaks(), "refuel_stops": result.refuel_stops(),
        "conflicts": [], "requested_at": "2026-11-21T20:00:00+08:00"})
    last = result.last
    r.update({"result_kind": kind, "route": pln3._route_summary(resolved, prepared),
              "evaluation": last.evaluation(), "candidates": result.candidates(),
              "replan_rounds": result.round_records(),
              "evidence": [ev("EV-ETA", "local_derived"), ev("EV-PROFILE", "local_config"), ev("EV-ROUTE"),
                           ev("EV-DUSK"), ev("EV-STATION"), ev("EV-ROAD"), ev("EV-FORECAST")],
              "created_at": "2026-11-21T20:00:00+08:00"})
    r["evidence"][1]["snapshot_at"] = None
    if kind == "plan":
        r["recommended_plan_id"] = last.recommended["plan_id"]
    else:
        r.update({"recommended_plan_id": None, "explanation": None, "rule5_log": []})
    if kind == "infeasible":                                   # a synthetic report, not AS-5 (PLN-6)
        candidates = last.candidates
        counts = val_fail_counts(candidates)
        usable = any(c["plan_status"] != "INFEASIBLE" for c in candidates)   # only in the wrong-kind shells
        representative = candidates[0] if usable else val_representative_failure(candidates)
        r["infeasibility_report"] = {
            "summary": texts.TX_INF_SUMMARY.format(n=len(candidates)) + "".join(
                texts.TX_INF_RULE.format(rule_id=k, count=counts[f"rule_{k}"]) for k in (1, 2, 3, 4)
                if counts[f"rule_{k}"]),
            "fail_counts": counts, "representative": {"plan_id": representative["plan_id"]},
            "alternatives": [{"text": texts.TX_ALT[x["rule_id"]], "verified": False, "auto_executed": False}
                             for x in representative["rule_results"] if x["result"] == "FAIL"]}
    return r


KIND_OF_STOP = {"found": "plan", "max_replans": "infeasible", "no_valid_change": "infeasible",
                "not_materially_different": "infeasible", None: "evaluation_failed"}


def assert_valid(resolved, prepared, result: ReplanResult, start_fuel: float = 80.0) -> dict:
    """The rounds fit a PlanResult of the matching kind (CL-CON-1, V-13 after R-29-1, E-8 style)."""
    r = plan_result(KIND_OF_STOP[result.stop_reason], resolved, prepared, result, start_fuel)
    assert plan.validate_plan_response(r) == []
    return r


def stops_of(result: ReplanResult) -> list:
    return [rec["stop_reason"] for rec in result.round_records()]


# ================================================================ AC(4): a valid add_refuel turns rule 2 from FAIL to PASS

def test_ac4_a_valid_add_refuel_turns_rule2_from_fail_to_pass_and_is_found(round_trip, evals, monkeypatch):
    """Start fuel 21 %: the synthetic tank reaches the second station above the reserve but not the end.
    With a refuel at that station rule 2 passes; the round is `found` (rule 4 has no source:
    CONDITIONAL). The fuel computation is recomputed by `compute_fuel_plan` in the new round (C-12)."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    fuel_calls, rule2_calls = [], []
    real_fuel, real_rule2 = E.compute_fuel_plan, E.judge_rule2

    def fuel(**kwargs):
        out = real_fuel(**kwargs)
        fuel_calls.append((kwargs["refuel_checkpoint_ids"], out))
        return out

    def rule2(computation, **kwargs):
        rule2_calls.append(computation)
        return real_rule2(computation, **kwargs)

    monkeypatch.setattr(E, "compute_fuel_plan", fuel)
    monkeypatch.setattr(E, "judge_rule2", rule2)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])))
    result = go(prepared, planner, start_fuel_pct=21.0)
    assert result.stop_reason == "found" and result.found and len(result.rounds) == 2
    r0, r1 = result.rounds
    rule2_of = lambda c: next(x for x in c["rule_results"] if x["rule_id"] == 2)  # noqa: E731
    assert r0.best_status == "INFEASIBLE"
    assert all(rule2_of(c)["result"] == "FAIL" and rule2_of(c)["reason_code"] == "R2_BELOW_RESERVE"
               for c in r0.candidates)
    assert all(rule2_of(c)["result"] == "PASS" for c in r1.candidates)
    assert r1.best_status == "CONDITIONAL" and r1.recommended is not None
    assert result.refuel_stops() == [{"checkpoint_id": cp["fs_both_out"], "origin": "replan"}]
    assert result.breaks() == [{"after_checkpoint_id": cp["fs_both_out"], "duration_s": 600, "purpose": "refuel",
                                "origin": "replan"}]
    assert evals[1]["refuel_stops"] == result.refuel_stops() and evals[1]["breaks"] == result.breaks()
    n = r0.candidates_evaluated
    assert [ids for ids, _ in fuel_calls] == [[]] * n + [[cp["fs_both_out"]]] * n
    assert [id(c) for c in rule2_calls] == [id(out) for _, out in fuel_calls]   # the very computations
    assert all(rule2_calls[i] is not rule2_calls[n + i] for i in range(n))      # recomputed, not reused
    assert_valid(resolved, prepared, result, start_fuel=21.0)


# ================================================================ AC(1): D11, every RP-3 refusal ends early

def _base_arrangement(prepared):
    """Rider breaks (free_text outbound, clarification return), a rider refuel stop (free_text), a
    default break at the turnaround and one at the return station (rider_profile)."""
    cp = cps(prepared)
    rider_refuel_breaks, rider_stops = refuel(prepared, cp["fs_out"], "free_text")
    breaks = rider_refuel_breaks + [rest(cp["via_out"], 20, "free_text"), rest(cp["turn"], 15, "rider_profile"),
                                    rest(cp["fs_both_ret"], 15, "rider_profile"),
                                    rest(cp["via_ret"], 25, "clarification")]
    return breaks, rider_stops


ILLEGAL = {
    # RP-3: the checkpoint must be on this route
    "not_on_the_route": lambda cp: [change("add_break", cp["route"] + "-CP99", 10)],
    "another_route": lambda cp: [change("add_break", "RS-0000000000-CP03", 10)],
    # add_refuel
    "add_refuel_not_a_station": lambda cp: [change("add_refuel", cp["via_out"])],
    "add_refuel_turnaround": lambda cp: [change("add_refuel", cp["turn"])],
    "add_refuel_already_a_refuel_stop": lambda cp: [change("add_refuel", cp["fs_out"])],
    "add_refuel_on_a_break": lambda cp: [change("add_refuel", cp["fs_both_ret"])],
    "add_refuel_start": lambda cp: [change("add_refuel", cp["start"])],
    "add_refuel_end": lambda cp: [change("add_refuel", cp["end"])],
    # remove_refuel: only planner / replan
    "remove_refuel_of_the_rider": lambda cp: [change("remove_refuel", cp["fs_out"])],
    "remove_refuel_where_there_is_none": lambda cp: [change("remove_refuel", cp["fs_both_out"])],
    # add_break
    "add_break_start": lambda cp: [change("add_break", cp["start"], 10)],
    "add_break_end": lambda cp: [change("add_break", cp["end"], 10)],
    "add_break_on_a_rider_break": lambda cp: [change("add_break", cp["via_out"], 30)],
    "add_break_on_a_default_break": lambda cp: [change("add_break", cp["turn"], 30)],
    "add_break_on_a_refuel_break": lambda cp: [change("add_break", cp["fs_out"], 30)],
    # remove_break / change_break_duration: only rest breaks of rider_profile / replan
    "remove_break_of_the_rider_free_text": lambda cp: [change("remove_break", cp["via_out"])],
    "remove_break_of_the_rider_clarification": lambda cp: [change("remove_break", cp["via_ret"])],
    "remove_break_refuel_break": lambda cp: [change("remove_break", cp["fs_out"])],
    "remove_break_where_there_is_none": lambda cp: [change("remove_break", cp["fs_both_out"])],
    "shorten_a_rider_break": lambda cp: [change("change_break_duration", cp["via_out"], 5)],
    "lengthen_a_rider_break": lambda cp: [change("change_break_duration", cp["via_ret"], 60)],
    "change_a_refuel_break": lambda cp: [change("change_break_duration", cp["fs_out"], 30)],
    "change_where_there_is_none": lambda cp: [change("change_break_duration", cp["fs_both_out"], 30)],
    # one change per checkpoint
    "two_changes_on_one_checkpoint": lambda cp: [change("remove_break", cp["turn"]),
                                                 change("add_break", cp["turn"], 20)],
    "remove_break_then_add_refuel_on_one_station": lambda cp: [change("remove_break", cp["fs_both_ret"]),
                                                               change("add_refuel", cp["fs_both_ret"])],
    "the_same_legal_change_twice": lambda cp: [change("change_break_duration", cp["turn"], 30),
                                               change("change_break_duration", cp["turn"], 30)],
    "the_same_add_refuel_twice": lambda cp: [change("add_refuel", cp["fs_both_out"]),
                                             change("add_refuel", cp["fs_both_out"])],
    # one illegal change refuses the whole proposal, also after legal ones
    "legal_then_illegal": lambda cp: [change("add_refuel", cp["fs_both_out"]),
                                      change("remove_break", cp["turn"]),
                                      change("remove_break", cp["via_out"])],
}


@pytest.mark.parametrize("case", sorted(ILLEGAL))
def test_ac1_d11_each_illegal_proposal_ends_with_no_valid_change_and_is_not_evaluated(round_trip, evals, case):
    resolved, prepared = round_trip
    cp = cps(prepared)
    cp["route"] = prepared.route_id
    breaks, stops = _base_arrangement(prepared)
    planner = ScriptedPlanner(proposal(*ILLEGAL[case](cp)))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
    assert result.stop_reason == "no_valid_change" and not result.found
    assert len(result.rounds) == 1 and len(evals) == 1 and result.replan_calls == 1   # not evaluated
    assert stops_of(result) == ["no_valid_change"]
    assert result.breaks() == breaks                       # S12: the arrangement of the last evaluated round
    assert result.refuel_stops() == stops
    assert_valid(resolved, prepared, result)


@pytest.mark.parametrize("one", [lambda cid: change("remove_break", cid),
                                 lambda cid: change("change_break_duration", cid, 30)],
                         ids=["remove_break", "change_break_duration"])
def test_ac1_the_refuel_break_of_a_system_refuel_stop_is_not_a_changeable_break(round_trip, evals, one):
    """RP-3: `remove_break` and `change_break_duration` touch only `rest` breaks; a refuel break of
    origin `replan` is changed only through `remove_refuel`."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    breaks, stops = refuel(prepared, cp["fs_both_out"], "replan")
    planner = ScriptedPlanner(proposal(one(cp["fs_both_out"])))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
    assert result.stop_reason == "no_valid_change" and len(evals) == 1
    assert_valid(resolved, prepared, result)


def test_rp7_a_break_that_is_not_whole_minutes_is_an_error_not_a_rounded_value(round_trip, evals):
    """CL-PLN-18 (R-36-1; first written for RP-7): a 90-second break is refused at the entry
    (fail closed, fixed message) instead of being rounded down for the Planner; no round is
    evaluated."""
    _, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal())
    with pytest.raises(ValueError) as caught:
        go(prepared, planner, rule3=all_infeasible(),
           breaks=[{"after_checkpoint_id": cp["turn"], "duration_s": 90, "purpose": "rest",
                    "origin": "rider_profile"}])
    assert planner.requests == [] and "90" not in str(caught.value)
    assert evals == []                                                     # added by R-36-2


NOT_WHOLE_MINUTES = {"90_s": 90, "61_s": 61, "3601_s": 3601, "0_s": 0, "minus_60_s": -60, "float_120": 120.0,
                     "bool": True, "str_120": "120", "none": None}


@pytest.mark.parametrize("usable_round_0", [True, False], ids=["round_0_usable", "round_0_needs_replan"])
@pytest.mark.parametrize("case", sorted(NOT_WHOLE_MINUTES) + ["missing_key", "rider_free_text_90_s",
                                                               "refuel_break_90_s"])
def test_r36_2_a_break_that_is_not_a_whole_number_of_minutes_is_refused_at_the_entry(
        round_trip, evals, monkeypatch, usable_round_0, case):
    """R-36-2 (i), CL-PLN-18: whether or not round 0 would need REPLAN, an arrangement with a break
    that is not a positive multiple of 60 seconds is refused before anything runs: the Planner is
    asked 0 times and no candidate is evaluated (no ETA is computed). The message has no value and
    no chain, also when the entry is called while the caller handles another exception."""
    _, prepared = round_trip
    cp = cps(prepared)
    etas = []
    real_eta = E.compute_eta
    monkeypatch.setattr(E, "compute_eta", lambda *a, **k: etas.append(1) or real_eta(*a, **k))
    stops = []
    if case in NOT_WHOLE_MINUTES:
        breaks = [rest(cp["via_out"], 20, "free_text"),
                  {"after_checkpoint_id": cp["turn"], "duration_s": NOT_WHOLE_MINUTES[case], "purpose": "rest",
                   "origin": "rider_profile"}]
    elif case == "missing_key":
        breaks = [{"after_checkpoint_id": cp["turn"], "purpose": "rest", "origin": "rider_profile"}]
    elif case == "rider_free_text_90_s":
        breaks = [{"after_checkpoint_id": cp["via_out"], "duration_s": 90, "purpose": "rest", "origin": "free_text"}]
    else:
        stops = [{"checkpoint_id": cp["fs_both_out"], "origin": "replan"}]
        breaks = [{"after_checkpoint_id": cp["fs_both_out"], "duration_s": 90, "purpose": "refuel",
                   "origin": "replan"}]
    planner = ScriptedPlanner(proposal())
    rule3 = pln3.rule3_input() if usable_round_0 else all_infeasible()
    try:
        raise KeyError(SECRET)
    except KeyError:
        with pytest.raises(ValueError) as caught:
            go(prepared, planner, rule3=rule3, breaks=breaks, refuel_stops=stops)
    error = caught.value
    assert str(error) == "every break must last a whole number of minutes (CL-PLN-18)"
    assert error.__context__ is None and error.__cause__ is None
    assert planner.requests == [] and evals == [] and etas == []


def test_r36_2_the_same_arrangements_in_whole_minutes_work_as_before(round_trip, evals):
    """R-36-2 (ii): positive multiples of 60 pass the entry (here 1, 2 and 60 minutes) and reach the
    ReplanInput as whole minutes, unchanged."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    breaks = [rest(cp["via_out"], 1, "free_text"), rest(cp["turn"], 2, "rider_profile"),
              rest(cp["via_ret"], 60, "clarification")]
    planner = ScriptedPlanner(StepFailure("replan", "refusal"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks)
    assert len(evals) == 1 and evals[0]["breaks"] == breaks
    assert [(b.checkpoint_id, b.duration_min) for b in planner.requests[0].breaks] == [
        (cp["via_out"], 1), (cp["turn"], 2), (cp["via_ret"], 60)]
    assert result.breaks() == breaks
    assert_valid(resolved, prepared, result)


def test_r36_2_cl_pln_17_the_turnaround_and_checkpoints_at_its_position(tmp_path, monkeypatch):
    """R-36-2 (iii), CL-PLN-17: on a round trip the turnaround itself and the checkpoints before it in
    travel order are `outbound`; the ones after it are `return`, also a return checkpoint at the very
    position of the turnaround. The synthetic catalog is moved so that the outbound station CP04 and
    the return station CP06 both share the turnaround's position (CN-2 order: outbound, turnaround,
    return)."""
    real = E.build_catalog

    def stations_at_the_turnaround(*args, **kwargs):
        catalog = real(*args, **kwargs)
        position = catalog.checkpoints[4]["after_seg_count"]                # the turnaround
        catalog.checkpoints[3]["after_seg_count"] = position                # outbound station
        catalog.checkpoints[5]["after_seg_count"] = position                # return station
        return catalog

    monkeypatch.setattr(E, "build_catalog", stations_at_the_turnaround)
    prepared = pln3.prepared_of(pln3.routing_resolved(tmp_path))
    monkeypatch.setattr(E, "build_catalog", real)
    records = prepared.records()[2]
    turn = records[4]
    assert turn["kind"] == "turnaround"
    assert records[3]["after_seg_count"] == turn["after_seg_count"] == records[5]["after_seg_count"]
    planner = ScriptedPlanner(StepFailure("replan", "refusal"))
    go(prepared, planner, rule3=all_infeasible())
    legs = [(c.checkpoint_id, c.kind, c.leg) for c in planner.requests[0].checkpoints]
    assert [leg for _, _, leg in legs] == ["outbound"] * 5 + ["return"] * 3
    assert legs[4] == (turn["checkpoint_id"], "turnaround", "outbound")
    assert legs[3][1:] == ("fuel_station", "outbound") and legs[5][1:] == ("fuel_station", "return")


def test_ac1_the_same_changes_without_the_illegal_one_are_applied(round_trip, evals):
    """Control for `legal_then_illegal`: the first two changes alone are legal and give round 1."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    breaks, stops = _base_arrangement(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"]), change("remove_break", cp["turn"])),
                              StepFailure("replan", "refusal"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
    assert len(result.rounds) == 2 and len(evals) == 2 and stops_of(result) == [None, "no_valid_change"]
    assert cp["turn"] not in {b["after_checkpoint_id"] for b in evals[1]["breaks"]}
    assert {s["checkpoint_id"] for s in evals[1]["refuel_stops"]} == {cp["fs_out"], cp["fs_both_out"]}
    assert_valid(resolved, prepared, result)


@pytest.mark.parametrize("hours", [{"SYN-ST-OUT": pln3.ALL_DAY},                         # no key
                                   {"SYN-ST-OUT": pln3.ALL_DAY, "SYN-ST-BOTH": None}],   # None: no data
                         ids=["no_key", "none"])
def test_ac1_add_refuel_at_a_station_without_opening_hours_data_is_refused(round_trip, evals, hours):
    """7.8 「有資料的加油站」: FU-6 `None` or no key is no data."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])))
    result = go(prepared, planner, start_fuel_pct=21.0, stations=pln3.station_inputs(hours=hours))
    assert result.stop_reason == "no_valid_change" and len(evals) == 1
    assert_valid(resolved, prepared, result, start_fuel=21.0)


def test_ac1_add_refuel_at_a_station_known_closed_that_day_is_legal(round_trip, evals):
    """FU-6: an empty list is data (closed that day), so the proposal is legal; rule 2 then judges
    the closed station (the refuel stop is not dropped)."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])), StepFailure("replan", "refusal"))
    result = go(prepared, planner, start_fuel_pct=21.0,
                stations=pln3.station_inputs(hours={"SYN-ST-OUT": pln3.ALL_DAY, "SYN-ST-BOTH": []}))
    assert len(evals) == 2 and evals[1]["refuel_stops"] == [{"checkpoint_id": cp["fs_both_out"], "origin": "replan"}]
    assert result.rounds[1].best_status == "INFEASIBLE"
    assert stops_of(result) == [None, "no_valid_change"]
    assert_valid(resolved, prepared, result, start_fuel=21.0)


@pytest.mark.parametrize("where", ["start", "end"])
def test_r34_pln4_1_add_refuel_at_a_station_at_position_0_or_n_is_refused(tmp_path, monkeypatch, evals, where):
    """R-34-PLN4-1 (QDA-34-04): the target of `add_refuel` must have `after_seg_count` neither 0 nor n
    (contract 4: no break at the start or the end). The synthetic catalog is moved so that a
    `fuel_station` with opening-hours data sits at position 0 or n."""
    real = E.build_catalog

    def station_at_an_end(*args, **kwargs):
        catalog = real(*args, **kwargs)
        n = catalog.route["n_segments"]
        if where == "start":
            catalog.checkpoints[1]["after_seg_count"] = 0          # SYN-ST-OUT at the start
        else:
            for i in (5, 6):                                       # SYN-ST-BOTH (return) and via at the end
                catalog.checkpoints[i]["after_seg_count"] = n
        return catalog

    monkeypatch.setattr(E, "build_catalog", station_at_an_end)
    resolved = pln3.routing_resolved(tmp_path)
    prepared = pln3.prepared_of(resolved)
    monkeypatch.setattr(E, "build_catalog", real)
    records = prepared.records()[2]
    target = records[1] if where == "start" else records[5]
    assert target["kind"] == "fuel_station"
    assert target["after_seg_count"] == (0 if where == "start" else prepared.n_segments)
    planner = ScriptedPlanner(proposal(change("add_refuel", target["checkpoint_id"])))
    result = go(prepared, planner, rule3=all_infeasible())
    assert result.stop_reason == "no_valid_change" and len(evals) == 1


def test_r34_pln4_1_the_same_station_inside_the_route_is_accepted(round_trip, evals):
    """Control: the same kind of change at a station with 0 < after_seg_count < n is legal."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_out"])), StepFailure("replan", "refusal"))
    result = go(prepared, planner, rule3=all_infeasible())
    assert len(evals) == 2 and evals[1]["refuel_stops"] == [{"checkpoint_id": cp["fs_out"], "origin": "replan"}]


def _mutated(output, name, value):
    object.__setattr__(output, name, value)
    return output


class _SubOutput(ReplanOutput):
    __slots__ = ()


MALFORMED = {
    "none": lambda cp: None,
    "dict": lambda cp: {"changes": [{"kind": "add_refuel", "checkpoint_id": cp["fs_both_out"],
                                     "to_duration_min": None}]},
    "list_of_changes": lambda cp: [change("add_refuel", cp["fs_both_out"])],
    "explain_output_type": lambda cp: T.ExplainOutput("合成"),
    "changes_made_a_list": lambda cp: _mutated(proposal(change("add_refuel", cp["fs_both_out"])), "changes",
                                               [change("add_refuel", cp["fs_both_out"])]),
    "a_change_that_is_a_dict": lambda cp: _mutated(proposal(), "changes",
                                                   ({"kind": "add_refuel", "checkpoint_id": cp["fs_both_out"],
                                                     "to_duration_min": None},)),
    "kind_changed": lambda cp: proposal(_mutated(change("remove_break", cp["turn"]), "kind", "move_break")),
    "a_change_that_only_looks_like_one": lambda cp: _mutated(proposal(), "changes", (types.SimpleNamespace(
        kind="change_break_duration", checkpoint_id=cp["turn"], to_duration_min=30),)),
    "checkpoint_not_a_str": lambda cp: proposal(_mutated(change("add_refuel", cp["fs_both_out"]),
                                                         "checkpoint_id", 4)),
    "add_break_without_length": lambda cp: proposal(_mutated(change("add_break", cp["via_out"], 10),
                                                             "to_duration_min", None)),
    "add_break_length_0": lambda cp: proposal(_mutated(change("add_break", cp["via_out"], 10),
                                                       "to_duration_min", 0)),
    "add_break_length_601": lambda cp: proposal(_mutated(change("add_break", cp["via_out"], 10),
                                                         "to_duration_min", 601)),
    "add_break_length_bool": lambda cp: proposal(_mutated(change("add_break", cp["via_out"], 10),
                                                          "to_duration_min", True)),
    "add_break_length_float": lambda cp: proposal(_mutated(change("add_break", cp["via_out"], 10),
                                                           "to_duration_min", 10.0)),
    "remove_with_a_length": lambda cp: proposal(_mutated(change("remove_break", cp["turn"]),
                                                         "to_duration_min", 10)),
    "a_subclass_of_replan_output": lambda cp: _SubOutput((change("add_refuel", cp["fs_both_out"]),)),
    "the_step_raises": lambda cp: RuntimeError(SECRET),
}


@pytest.mark.parametrize("case", sorted(MALFORMED))
def test_ac1_a_malformed_planner_output_ends_with_no_valid_change(round_trip, evals, case):
    """Fail closed on malformed injected Planner output (RP-2, C-11 of #35): anything but a well-formed
    `ReplanOutput` is refused, and nothing of a raised exception is kept (DD-PLN-5)."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(MALFORMED[case](cp))
    result = go(prepared, planner, start_fuel_pct=21.0, breaks=[rest(cp["turn"], 15, "rider_profile")])
    assert result.stop_reason == "no_valid_change" and len(evals) == 1 and result.replan_calls == 1
    out = [result.round_records(), result.candidates(), repr(result), result.breaks(), result.refuel_stops()]
    assert not any("SECRET" in s for s in pln3.strings_of(out))
    assert_valid(resolved, prepared, result, start_fuel=21.0)


@pytest.mark.parametrize("field", ["changes", "kind", "checkpoint_id", "to_duration_min"])
def test_r1_36_01_a_planner_output_with_a_deleted_field_ends_with_no_valid_change(round_trip, evals, field):
    """R1-36-01: a `ReplanOutput` without `changes`, or a `ReplanChange` without one of its fields
    (removed with `object.__delattr__`), refuses the whole proposal (`no_valid_change`): no further
    round, no change of the proposal applied (a legal change comes first), nothing kept. The public
    entry is called while the caller handles an exception that holds a sensitive sentinel; nothing
    gets out, and if anything did, the sentinel would have to be in none of `str`, `args`,
    `__cause__`, `__context__`."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    legal = change("add_break", cp["fs_both_out"], 8)
    damaged = change("add_break", cp["turn"], 8)
    output = proposal(legal, damaged)
    object.__delattr__(output if field == "changes" else damaged, field)
    planner = ScriptedPlanner(output)
    try:
        raise RuntimeError(SECRET)
    except RuntimeError:
        try:
            result = go(prepared, planner, rule3=all_infeasible())
        except Exception as error:  # noqa: BLE001 - must not happen; checked for leaks before failing
            leaked = [str(error), *map(str, error.args), repr(error.__cause__), repr(error.__context__)]
            assert not any("SECRET" in text for text in leaked)
            raise AssertionError("plan_rounds raised for a damaged Planner output") from None
    assert result.stop_reason == "no_valid_change" and len(evals) == 1 and result.replan_calls == 1
    assert result.breaks() == [] and result.refuel_stops() == []          # nothing applied
    assert stops_of(result) == ["no_valid_change"]
    out = [result.round_records(), result.candidates(), repr(result)]
    assert not any("SECRET" in s for s in pln3.strings_of(out))
    assert_valid(resolved, prepared, result)


def test_r1_36_01_an_unexpected_internal_error_leaves_with_no_chain(round_trip, monkeypatch):
    """R1-36-01 (`_no_chain`): any exception that leaves `plan_rounds` has no `__cause__` and no
    `__context__`, not only TypeError and ValueError. Exercised by forcing an internal KeyError."""
    _, prepared = round_trip

    def broken(*args, **kwargs):
        raise KeyError("internal")

    monkeypatch.setattr(R, "_replan_input", broken)
    try:
        raise RuntimeError(SECRET)
    except RuntimeError:
        with pytest.raises(KeyError) as caught:
            go(prepared, ScriptedPlanner(), rule3=all_infeasible())
    assert caught.value.__context__ is None and caught.value.__cause__ is None
    assert not caught.value.__suppress_context__


NOT_DIFFERENT = {
    "no_changes": lambda cp: [],
    "same_length": lambda cp: [change("change_break_duration", cp["turn"], 15)],
}


@pytest.mark.parametrize("case", sorted(NOT_DIFFERENT))
def test_ac1_d11_a_proposal_with_no_material_difference_ends_and_is_not_evaluated(round_trip, evals, case):
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(*NOT_DIFFERENT[case](cp)))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=[rest(cp["turn"], 15, "rider_profile")])
    assert result.stop_reason == "not_materially_different"
    assert len(result.rounds) == 1 and len(evals) == 1 and stops_of(result) == ["not_materially_different"]
    assert_valid(resolved, prepared, result)


def test_ac1_d11_not_materially_different_in_the_second_replan(round_trip, evals):
    """RP-5 compares with the round before: round 1 adds a replan break; round 2 asks to change it to
    the length it already has."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_break", cp["fs_both_out"], 30)),
                              proposal(change("change_break_duration", cp["fs_both_out"], 30)))
    result = go(prepared, planner, rule3=all_infeasible())
    assert stops_of(result) == [None, "not_materially_different"] and len(evals) == 2
    assert result.breaks() == [rest(cp["fs_both_out"], 30, "replan")]
    assert_valid(resolved, prepared, result)


def test_rp5_moving_a_default_break_is_a_material_difference(round_trip, evals):
    """RP-5 counts (checkpoint, length, purpose): the same length at another checkpoint differs."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("remove_break", cp["turn"]), change("add_break", cp["via_out"], 15)),
                              StepFailure("replan", "invalid_output"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=[rest(cp["turn"], 15, "rider_profile")])
    assert len(evals) == 2 and evals[1]["breaks"] == [rest(cp["via_out"], 15, "replan")]


# ================================================================ AC(2): D12, at most two replans

def test_ac2_d12_after_two_replans_there_is_no_third_and_the_stop_is_max_replans(round_trip, evals):
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_break", cp["fs_both_out"], 20)),
                              proposal(change("change_break_duration", cp["fs_both_out"], 40)),
                              proposal(change("remove_break", cp["fs_both_out"])))          # never asked
    result = go(prepared, planner, rule3=all_infeasible())
    assert result.stop_reason == "max_replans" and result.replan_calls == 2 and len(planner.requests) == 2
    assert len(result.rounds) == 3 and [e["round_index"] for e in evals] == [0, 1, 2]
    assert stops_of(result) == [None, None, "max_replans"]
    assert [r.best_status for r in result.rounds] == ["INFEASIBLE"] * 3
    assert len(planner.outputs) == 1
    assert_valid(resolved, prepared, result)


# ================================================================ AC(3): S51, S84, rider breaks and refuel stops are kept

def test_ac3_s51_s84_rider_breaks_and_refuel_stops_survive_every_round_and_system_refuel_can_be_replaced(
        round_trip, evals):
    """The rider's breaks come from PLN-2's `map_rider_breaks` (BreakRequest with `place_kind`,
    NC-34-3); the rider's refuel stop is origin `free_text`. Round 1 lengthens a default break and adds
    a system refuel stop; round 2 replaces that refuel stop by another station and removes the
    default break. After every round the rider's parts are there with the same checkpoint and
    length; the system refuel stop was removed and replaced (S84)."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    route, _, checkpoints = prepared.records()
    request = {"trip_type": "round_trip", "via": [{"kind": "landmark", "ref_id": "SYN-VIA-A",
                                                   "name": "Synthetic via A", "entry_ref_id": None}]}
    rider = list(map_rider_breaks([
        BreakRequest(place_kind="via", place="SYN-VIA-A", direction="outbound", duration_s=1200,
                     source_text="去程在 Synthetic via A 休息 20 分鐘", origin="free_text"),
        BreakRequest(place_kind="via", place="SYN-VIA-A", direction="return", duration_s=1500,
                     source_text="回程休息", origin="clarification")], request, route, checkpoints))
    assert [(b["after_checkpoint_id"], b["origin"]) for b in rider] == [(cp["via_out"], "free_text"),
                                                                        (cp["via_ret"], "clarification")]
    rider_refuel_breaks, rider_stops = refuel(prepared, cp["fs_out"], "free_text")
    breaks = rider_refuel_breaks + rider + [rest(cp["turn"], 15, "rider_profile")]
    planner = ScriptedPlanner(
        proposal(change("change_break_duration", cp["turn"], 30), change("add_refuel", cp["fs_both_out"])),
        proposal(change("remove_refuel", cp["fs_both_out"]), change("add_refuel", cp["fs_both_ret"]),
                 change("remove_break", cp["turn"])))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=rider_stops)
    assert result.stop_reason == "max_replans" and len(evals) == 3
    kept = rider + rider_refuel_breaks
    for logged in evals:
        by_cid = {b["after_checkpoint_id"]: b for b in logged["breaks"]}
        for b in kept:
            assert by_cid[b["after_checkpoint_id"]] == b                      # same checkpoint, length, origin
        assert {"checkpoint_id": cp["fs_out"], "origin": "free_text"} in logged["refuel_stops"]
    assert [sorted(s["checkpoint_id"] for s in e["refuel_stops"] if s["origin"] == "replan") for e in evals] == [
        [], [cp["fs_both_out"]], [cp["fs_both_ret"]]]                      # system refuel removed and replaced
    assert [next((b["duration_s"] for b in e["breaks"] if b["after_checkpoint_id"] == cp["turn"]), None)
            for e in evals] == [900, 1800, None]
    # the ReplanInput tells the Planner which parts it may change
    first = planner.requests[0]
    changeable = {(b.checkpoint_id, b.purpose): b.changeable for b in first.breaks}
    assert changeable == {(cp["fs_out"], "refuel"): False, (cp["via_out"], "rest"): False,
                          (cp["turn"], "rest"): True, (cp["via_ret"], "rest"): False}
    assert [(s.checkpoint_id, s.origin, s.changeable) for s in first.refuel_stops] == [
        (cp["fs_out"], "free_text", False)]
    second = planner.requests[1]
    assert [(s.checkpoint_id, s.origin, s.changeable) for s in second.refuel_stops] == [
        (cp["fs_out"], "free_text", False), (cp["fs_both_out"], "replan", True)]
    # a refuel break is changed only through its refuel stop, also when the stop is a system one
    assert [(b.checkpoint_id, b.purpose, b.origin, b.changeable) for b in second.breaks
            if b.purpose == "refuel"] == [(cp["fs_out"], "refuel", "free_text", False),
                                          (cp["fs_both_out"], "refuel", "replan", False)]
    assert_valid(resolved, prepared, result)


def test_rp4_br5_the_refuel_break_has_the_profile_refuel_duration(round_trip, evals):
    """BR-5 / OQ-3: the refuel break that `add_refuel` adds lasts `refuel_duration_min * 60`; RP-7 gives
    the Planner the same value."""
    _, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])), StepFailure("replan", "refusal"))
    go(prepared, planner, rule3=all_infeasible(), profile=pln3.profile(refuel_duration_min=12))
    assert planner.requests[0].refuel_duration_min == 12
    assert evals[1]["breaks"] == [{"after_checkpoint_id": cp["fs_both_out"], "duration_s": 720, "purpose": "refuel",
                                   "origin": "replan"}]
    assert [(b.duration_min, b.changeable) for b in planner.requests[1].breaks] == [(12, False)]


def test_ac3_a_planner_refuel_stop_may_be_removed(round_trip, evals):
    """SPEC-001 4.1: a refuel stop of origin `planner` (first plan, W-PLN-ACQ) is a system one."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    stops = [{"checkpoint_id": cp["fs_both_out"], "origin": "planner"}]
    breaks = [{"after_checkpoint_id": cp["fs_both_out"], "duration_s": 600, "purpose": "refuel",
               "origin": "replan"}]
    planner = ScriptedPlanner(proposal(change("remove_refuel", cp["fs_both_out"])), StepFailure("replan", "budget"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
    assert len(evals) == 2 and evals[1]["refuel_stops"] == [] and evals[1]["breaks"] == []


def test_ac3_h4_a_change_that_would_touch_a_rider_part_is_never_applied(round_trip, evals):
    """Defence in depth: even if a refused change passed RP-3, the rider parts are compared after
    applying (ValueError, no round). Exercised by forcing `_apply` to drop the rider break."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    real_apply = R._apply

    def dropping(route, stations, before, changes, refuel_min):
        after, records = real_apply(route, stations, before, changes, refuel_min)
        after.breaks.pop(cp["via_out"])
        return after, records

    planner = ScriptedPlanner(proposal(change("add_break", cp["fs_both_out"], 20)))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(R, "_apply", dropping)
        with pytest.raises(ValueError) as caught:
            go(prepared, planner, rule3=all_infeasible(), breaks=[rest(cp["via_out"], 20, "free_text")])
    assert len(evals) == 1 and "SYN" not in str(caught.value) and caught.value.__context__ is None


# ================================================================ AC(5): ReplanRound by RP-6, TX-CHG word for word

def test_ac5_replan_rounds_by_rp6_and_the_change_summary_word_for_word(round_trip, evals):
    resolved, prepared = round_trip
    cp = cps(prepared)
    sys_breaks, sys_stops = refuel(prepared, cp["fs_both_out"], "replan")
    breaks = sys_breaks + [rest(cp["turn"], 15, "rider_profile"), rest(cp["via_ret"], 15, "rider_profile")]
    planner = ScriptedPlanner(
        proposal(change("remove_refuel", cp["fs_both_out"]), change("add_refuel", cp["fs_both_ret"]),
                 change("add_break", cp["via_out"], 20), change("remove_break", cp["turn"]),
                 change("change_break_duration", cp["via_ret"], 25)),
        StepFailure("replan", "truncated"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=sys_stops)
    records = result.round_records()
    assert [r["round_index"] for r in records] == [0, 1]
    assert records[0]["changes"] == [] and records[0]["change_summary"] is None
    assert records[1]["changes"] == [
        {"kind": "remove_refuel", "checkpoint_id": cp["fs_both_out"], "from_duration_s": 600, "to_duration_s": None},
        {"kind": "add_refuel", "checkpoint_id": cp["fs_both_ret"], "from_duration_s": None, "to_duration_s": None},
        {"kind": "add_break", "checkpoint_id": cp["via_out"], "from_duration_s": None, "to_duration_s": 1200},
        {"kind": "remove_break", "checkpoint_id": cp["turn"], "from_duration_s": 900, "to_duration_s": None},
        {"kind": "change_break_duration", "checkpoint_id": cp["via_ret"], "from_duration_s": 900,
         "to_duration_s": 1500}]
    # TX-CHG (SPEC-CON 4.4(b)) written out here, not taken from plan.texts
    assert records[1]["change_summary"] == ("取消在Synthetic Station Both的加油。"
                                            "在Synthetic Station Both加油。"
                                            "在Synthetic via A休息 20 分鐘。"
                                            "取消在折返點的休息。"
                                            "Synthetic via A的休息由 15 分鐘改為 25 分鐘。")
    for record, evaluation in zip(records, result.rounds):
        assert record["candidates_evaluated"] == evaluation.candidates_evaluated == len(evaluation.candidates)
        assert record["best_status"] == val_best_status(evaluation.candidates)
    assert [r["stop_reason"] for r in records] == [None, "no_valid_change"]
    assert set(records[1]) == {"round_index", "changes", "change_summary", "candidates_evaluated", "best_status",
                               "stop_reason"}
    assert evals[1]["refuel_stops"] == [{"checkpoint_id": cp["fs_both_ret"], "origin": "replan"}]
    assert sorted((b["after_checkpoint_id"], b["duration_s"], b["purpose"], b["origin"]) for b in evals[1]["breaks"]) \
        == sorted([(cp["via_out"], 1200, "rest", "replan"), (cp["fs_both_ret"], 600, "refuel", "replan"),
                   (cp["via_ret"], 1500, "rest", "rider_profile")])
    assert [b["after_checkpoint_id"] for b in result.breaks()] == [cp["via_out"], cp["fs_both_ret"], cp["via_ret"]]
    assert_valid(resolved, prepared, result)


def test_ac5_each_tx_chg_piece_alone(round_trip):
    """One change per proposal: the summary is exactly that TX-CHG piece (nothing between pieces)."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    expected = {
        "add_refuel": ([], [], change("add_refuel", cp["fs_both_out"]), "在Synthetic Station Both加油。"),
        "add_break": ([], [], change("add_break", cp["turn"], 7), "在折返點休息 7 分鐘。"),
        "remove_break": ([rest(cp["turn"], 15, "replan")], [], change("remove_break", cp["turn"]),
                         "取消在折返點的休息。"),
        "change_break_duration": ([rest(cp["turn"], 15, "replan")], [],
                                  change("change_break_duration", cp["turn"], 600),
                                  "折返點的休息由 15 分鐘改為 600 分鐘。"),
    }
    for kind, (breaks, stops, one, text) in expected.items():
        planner = ScriptedPlanner(proposal(one), StepFailure("replan", "refusal"))
        result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
        assert result.round_records()[1]["change_summary"] == text, kind


# ================================================================ AC(6): no coordinate and no LM-6 key in the ReplanInput

LM6_KEYS = pln3.FORBIDDEN_KEYS          # LM-6's list (same set as tests/test_planner_pln3.py)
_DRIVE = re.compile(r"[A-Za-z]:[\\/]")


def _views(text: str):
    """LM-6 checks the text and the view without Cf, Co, Cn, M* and S* characters (CL-PLN-7, CL-PLN-8)."""
    yield text
    yield "".join(ch for ch in text if unicodedata.category(ch) not in ("Cf", "Co", "Cn")
                  and unicodedata.category(ch)[0] not in ("M", "S"))


def lm6_problems(request) -> list[str]:
    """The same forbidden list as LM-6 (PLN-5 owns LM-6; this test applies its list): keys, coordinate
    pairs, high-precision decimals, `.gpx`, drive letters and paths."""
    data = dataclasses.asdict(request)
    problems = [f"key:{k}" for k in pln3._keys(data) if k in LM6_KEYS]
    for text in pln3.strings_of(data):
        for view in _views(text):
            if plan.has_coordinate_pair(view) or has_high_precision_decimal(view):
                problems.append("coordinates")
            if plan.has_gpx_name(view) or ".gpx" in view.casefold():
                problems.append("gpx")
            if _DRIVE.search(view) or any(plan.starts_like_path(word) for word in view.split()):
                problems.append("path")
    return problems


def test_ac6_the_lm6_checker_catches_what_it_must():
    good = ReplanInput(round_index=0, trip_type="one_way", deadline_label="期限", candidates=(), checkpoints=(),
                       breaks=(), refuel_stops=(), refuel_duration_min=10)
    assert lm6_problems(good) == []
    for label in ("24.1234, 120.5678", "120.123456", "ride.gpx", "C:\\x", "/home/x", "x \u200b/home/x", "RIDE.GPX"):
        bad = dataclasses.replace(good, checkpoints=(T.ReplanCheckpoint(checkpoint_id="X-CP01", kind="start",
                                                                        label=label, leg="outbound",
                                                                        distance_km="0.0"),))
        assert lm6_problems(bad), label

    @dataclasses.dataclass
    class WithKey:
        lat: float
    assert lm6_problems(WithKey(0.5)) == ["key:lat"]


def test_ac6_the_replan_input_has_no_coordinate_and_no_lm6_key_and_follows_rp7(round_trip):
    resolved, prepared = round_trip
    cp = cps(prepared)
    breaks, stops = _base_arrangement(prepared)
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])), StepFailure("replan", "refusal"))
    result = go(prepared, planner, rule3=all_infeasible(), breaks=breaks, refuel_stops=stops)
    assert len(planner.requests) == 2
    route, segments, checkpoints = prepared.records()
    coordinates = {repr(s[k]) for s in segments for k in ("end_lat", "end_lon") if abs(s[k]) > 1e-5}
    coordinates |= {repr(v) for leg in resolved.route.legs for p in leg.points[:5] for v in (p.lat, p.lon)
                    if abs(v) > 1e-5}
    assert len(coordinates) > 10
    for request, evaluation in zip(planner.requests, result.rounds):
        assert type(request) is ReplanInput                                  # R-34-PLN45-1: PLN-2's type
        assert lm6_problems(request) == []
        blob = json.dumps(dataclasses.asdict(request), ensure_ascii=False)
        assert not any(c in blob for c in coordinates)
        assert repr(request).startswith("ReplanInput(round_index=")
        # RP-7, field by field
        assert request.round_index == evaluation.round_index and request.trip_type == "round_trip"
        assert request.deadline_label == DEADLINE_LABELS["round_trip"] == "最晚回到出發點時間"
        assert request.refuel_duration_min == 10
        assert len(request.candidates) == evaluation.candidates_evaluated
        for rc, c in zip(request.candidates, evaluation.candidates):
            assert rc.departure == plan.fmt_time(c["departure_time"]) and rc.plan_status == c["plan_status"]
            assert rc.eta_safe_end == plan.fmt_time(c["eta_safe_end"])
            assert [(x.rule_id, x.reason_code) for x in rc.fail_rules] == [
                (r["rule_id"], r["reason_code"]) for r in c["rule_results"] if r["result"] == "FAIL"]
            assert [(x.rule_id, x.reason_code) for x in rc.unknown_rules] == [
                (r["rule_id"], r["reason_code"]) for r in c["rule_results"] if r["result"] == "UNKNOWN"]
        cum = {s["seg_index"]: s["cum_length_m"] for s in segments}
        labels = prepared.checkpoint_labels()
        assert [(c.checkpoint_id, c.kind, c.label, c.leg, c.distance_km) for c in request.checkpoints] == [
            (x["checkpoint_id"], x["kind"], labels[x["checkpoint_id"]],
             "outbound" if i <= 4 else "return",
             plan.fmt_km(0 if x["after_seg_count"] == 0 else cum[x["after_seg_count"] - 1]))
            for i, x in enumerate(checkpoints)]
    assert [c.distance_km for c in planner.requests[0].checkpoints] == ["0.0", "1.0", "1.0", "2.0", "3.1", "4.1",
                                                                        "4.1", "6.1"]
    assert [(b.checkpoint_id, b.duration_min, b.purpose, b.origin) for b in planner.requests[0].breaks] == [
        (cp["fs_out"], 10, "refuel", "free_text"), (cp["via_out"], 20, "rest", "free_text"),
        (cp["turn"], 15, "rest", "rider_profile"), (cp["fs_both_ret"], 15, "rest", "rider_profile"),
        (cp["via_ret"], 25, "rest", "clarification")]


def test_ac6_the_replan_input_of_a_one_way_route_is_all_outbound(tmp_path):
    resolved = pln3.routing_resolved(tmp_path, "one_way")
    prepared = pln3.prepared_of(resolved)
    planner = ScriptedPlanner(StepFailure("replan", "refusal"))
    go(prepared, planner, rule3=all_infeasible())
    request = planner.requests[0]
    assert request.trip_type == "one_way" and request.deadline_label == "最晚抵達終點時間"
    assert {c.leg for c in request.checkpoints} == {"outbound"} and lm6_problems(request) == []


# ================================================================ AC(7): StepFailure -> no_valid_change

@pytest.mark.parametrize("reason", T.STEP_FAILURE_REASONS)
def test_ac7_a_step_failure_ends_with_no_valid_change(round_trip, evals, reason):
    resolved, prepared = round_trip
    planner = ScriptedPlanner(StepFailure("replan", reason))
    result = go(prepared, planner, start_fuel_pct=21.0)
    assert result.stop_reason == "no_valid_change" and len(evals) == 1 and result.replan_calls == 1
    assert stops_of(result) == ["no_valid_change"]
    assert_valid(resolved, prepared, result, start_fuel=21.0)


def test_ac7_a_step_failure_in_the_second_replan(round_trip, evals):
    resolved, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(proposal(change("add_break", cp["turn"], 10)), StepFailure("replan", "api_error"))
    result = go(prepared, planner, rule3=all_infeasible())
    assert stops_of(result) == [None, "no_valid_change"] and len(evals) == 2 and result.replan_calls == 2
    assert result.breaks() == [rest(cp["turn"], 10, "replan")]                # S12: the last evaluated round
    assert_valid(resolved, prepared, result)


# ================================================================ R-29-PLN4-1: CL-CON-1 for each end

def test_r29_pln4_1_each_end_reason_and_evaluation_failed_pass_v13(round_trip):
    resolved, prepared = round_trip
    cp = cps(prepared)
    cases = {
        "found": go(prepared, ScriptedPlanner()),                                              # round 0 usable
        "max_replans": go(prepared, ScriptedPlanner(proposal(change("add_break", cp["turn"], 10)),
                                                    proposal(change("add_break", cp["via_out"], 10))),
                          rule3=all_infeasible()),
        "no_valid_change": go(prepared, ScriptedPlanner(StepFailure("replan", "refusal")), rule3=all_infeasible()),
        "not_materially_different": go(prepared, ScriptedPlanner(proposal()), rule3=all_infeasible()),
        None: go(prepared, ScriptedPlanner(), rule3=pln3.rule3_input(pln3.Rule3Stub(raise_at=3))),
    }
    for stop, result in cases.items():
        assert result.stop_reason == stop
        r = assert_valid(resolved, prepared, result)
        assert r["replan_rounds"][-1]["stop_reason"] == stop
        assert all(rec["stop_reason"] is None for rec in r["replan_rounds"][:-1])
        # the same rounds with a result_kind that does not fit are refused by V-13
        wrong = {"found": "infeasible", None: "infeasible"}.get(stop, "evaluation_failed")
        bad = plan_result(wrong, resolved, prepared, result)
        assert any("V-13" in v for v in plan.validate_plan_response(bad)), stop
    assert len(cases["max_replans"].rounds) == 3
    assert cases["found"].replan_calls == 0 and cases[None].replan_calls == 0


# ================================================================ R-35-PLN4-1: found only for a completed round

def test_r35_pln4_1_a_round_that_fails_after_usable_candidates_is_not_found(round_trip, evals):
    """Round 1 evaluates four CONDITIONAL candidates and then fails: its `best_status` is CONDITIONAL,
    but the result is an evaluation failure (no stop reason) and no further REPLAN is asked."""
    resolved, prepared = round_trip
    cp = cps(prepared)
    stub = pln3.Rule3Stub()
    round0 = go(prepared, ScriptedPlanner(StepFailure("replan", "refusal")), start_fuel_pct=21.0)
    n = round0.rounds[0].candidates_evaluated
    stub.raise_at = n + 5
    planner = ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"])), proposal())
    evals.clear()
    result = go(prepared, planner, start_fuel_pct=21.0, rule3=pln3.rule3_input(stub))
    last = result.last
    assert last.failure is not None and last.candidates_evaluated == 4
    assert last.best_status == "CONDITIONAL"                                # partial round: still not found
    assert result.stop_reason is None and not result.found and result.evaluation_failed
    assert stops_of(result) == [None, None] and result.replan_calls == 1 and len(evals) == 2
    assert result.round_records()[1]["best_status"] == "CONDITIONAL"
    assert_valid(resolved, prepared, result, start_fuel=21.0)


def test_r35_pln4_1_round_0_failing_asks_no_replan(round_trip, evals):
    resolved, prepared = round_trip
    planner = ScriptedPlanner(proposal())
    result = go(prepared, planner, rule3=pln3.rule3_input(pln3.Rule3Stub(raise_at=1)))
    assert result.evaluation_failed and result.stop_reason is None and planner.requests == []
    assert result.round_records()[0]["best_status"] == "NO_CANDIDATES" and len(evals) == 1
    assert_valid(resolved, prepared, result)


def test_r35_pln4_1_an_ev4_failure_gives_an_evaluation_failure_with_round_0(round_trip, monkeypatch):
    resolved, _ = round_trip
    monkeypatch.setattr(E, "compute_ridden_share", pln3._raising)
    prepared = pln3.prepared_of(resolved)
    assert prepared.failure is not None
    planner = ScriptedPlanner()
    result = go(prepared, planner)
    assert result.evaluation_failed and stops_of(result) == [None] and planner.requests == []
    assert_valid(resolved, prepared, result)


def test_ti_val_rsv_1_a_subnormal_reserve_is_an_evaluation_failure_not_a_replan(round_trip):
    """TI-VAL-RSV-1: PLN-3 reports it as an evaluation failure; PLN-4 does not replan it, never PASS."""
    resolved, prepared = round_trip
    planner = ScriptedPlanner()
    result = go(prepared, planner, profile=pln3.profile(reserve_pct=5e-324))
    assert result.evaluation_failed and result.stop_reason is None and planner.requests == []


# ================================================================ R-30-PLN4-1, C-7 of #30: only validator.recommend / best_status

def test_r30_pln4_1_found_is_decided_by_validator_recommend_on_complete_candidates(round_trip, monkeypatch):
    resolved, prepared = round_trip
    seen = []
    real = R.recommend

    def spy(candidates):
        seen.append(copy.deepcopy(candidates))
        return real(candidates)

    monkeypatch.setattr(R, "recommend", spy)
    result = go(prepared, ScriptedPlanner())
    assert result.found and len(seen) == 1
    assert all(len(c) == 11 and len(c["rule_results"]) == 4 for c in seen[0])
    assert seen[0] == result.rounds[0].candidates

    monkeypatch.setattr(R, "recommend", lambda candidates: None)       # recommend decides, nothing else
    planner = ScriptedPlanner(StepFailure("replan", "refusal"))
    result = go(prepared, planner)
    assert result.stop_reason == "no_valid_change" and result.rounds[0].best_status == "CONDITIONAL"


def test_r30_pln4_1_the_best_status_of_each_round_is_validator_best_status(round_trip, monkeypatch):
    resolved, prepared = round_trip
    cp = cps(prepared)
    calls = []
    real = E.best_status
    monkeypatch.setattr(E, "best_status", lambda c: calls.append(1) or real(c))
    result = go(prepared, ScriptedPlanner(proposal(change("add_refuel", cp["fs_both_out"]))), start_fuel_pct=21.0)
    assert calls and [r["best_status"] for r in result.round_records()] == ["INFEASIBLE", "CONDITIONAL"]


def test_r30_pln4_1_the_module_ranks_nothing():
    tree = ast.parse(REPLAN_PY.read_text(encoding="utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not {"sorted", "max", "min", "rank_key", "representative_failure", "plan_status"} & names
    assert not {"sort", "rank_key"} & attributes
    assert "recommend" in names


# ================================================================ C-2, C-12, C-6 of #35 and #31

def test_c2_c12_every_eta_and_fuel_computation_comes_from_evaluate_round():
    """C-2 of #35: no ETA except through PLN-3; C-12 of #31: no FuelComputation is made or edited here."""
    source = REPLAN_PY.read_text(encoding="utf-8")
    names = pln2._imports(source, "moto_copilot.planner.replan")
    assert "moto_copilot.planner.evaluate.evaluate_round" in names
    assert not any(n.startswith(("moto_copilot.pace", "moto_copilot.sources", "moto_copilot.routes",
                                 "moto_copilot.contracts")) for n in names)
    words = {n.id for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Name)}
    assert not {"compute_eta", "guarded_eta", "compute_fuel_plan", "judge_rule2", "FuelComputation"} & words


@pytest.mark.parametrize("field,value", [
    ("breaks", None), ("breaks", ({"after_checkpoint_id": SECRET},)), ("breaks", [SECRET]),
    ("refuel_stops", [{"checkpoint_id": SECRET, "origin": "replan"}]),
    ("refuel_stops", "x"), ("start_fuel_pct", None), ("start_fuel_pct", float("nan")),
    ("profile", None), ("stations", None), ("rule3", None), ("planner", object()), ("planner", None)])
def test_c6_malformed_arguments_raise_before_anything_runs_and_echo_nothing(round_trip, evals, field, value):
    """C-6 of #35: malformed arrangements and a missing start fuel raise (fixed message, no chain); they
    never become a plan and the Planner is not asked."""
    _, prepared = round_trip
    planner = ScriptedPlanner()
    try:
        raise KeyError(SECRET)
    except KeyError:
        with pytest.raises((TypeError, ValueError)) as caught:
            if field == "planner":
                go(prepared, value)
            else:
                go(prepared, planner, **{field: value})
    assert "SECRET" not in str(caught.value) and caught.value.__context__ is None
    assert caught.value.__cause__ is None and all("SECRET" not in str(a) for a in caught.value.args)
    assert planner.requests == []
    assert all(e["round_index"] == 0 for e in evals) and len(evals) <= 1


def test_c6_a_prepared_route_is_required():
    with pytest.raises(TypeError):
        plan_rounds(object(), planner=ScriptedPlanner(), rule3=None, earliest_departure=at(6), latest_arrival=at(9),
                    plan_date=DAY, breaks=[], refuel_stops=[], profile=pln3.profile(), start_fuel_pct=80.0,
                    dusk=None, stations=pln3.station_inputs(), road_events=None, computed_at=NOW)


def test_the_inputs_are_copied_and_the_caller_cannot_change_a_result(round_trip):
    _, prepared = round_trip
    cp = cps(prepared)
    breaks = [rest(cp["turn"], 15, "rider_profile")]
    original = copy.deepcopy(breaks)
    planner = ScriptedPlanner(StepFailure("replan", "refusal"))
    result = go(prepared, planner, breaks=breaks, rule3=all_infeasible())
    assert breaks == original
    result.breaks()[0]["duration_s"] = 1
    result.round_records()[0]["stop_reason"] = "found"
    assert result.breaks() == original and result.round_records()[0]["stop_reason"] == "no_valid_change"
    with pytest.raises(AttributeError):
        result.stop_reason = "found"
    with pytest.raises(TypeError):
        ReplanResult(object(), rounds=(), records=(), stop_reason=None, replan_calls=0, breaks=(), stops=())
    assert repr(result) == "ReplanResult(n_rounds=1, stop_reason='no_valid_change', replan_calls=1)"


def test_dd_con_2_nothing_of_the_input_values_is_in_the_result_repr_or_errors(round_trip):
    _, prepared = round_trip
    cp = cps(prepared)
    planner = ScriptedPlanner(RuntimeError(SECRET))
    result = go(prepared, planner, breaks=[rest(cp["via_out"], 20, "free_text")], rule3=all_infeasible())
    assert result.stop_reason == "no_valid_change"
    for text in [repr(result)] + list(pln3.strings_of([result.round_records(), result.candidates()])):
        assert "SECRET" not in text and not plan.has_coordinate_pair(text) and not plan.has_gpx_name(text)
    assert "RS-" not in repr(result)


# ================================================================ E-9 (CL-PLN-11): isolation

# DD-PLN-3 as used by PLN-4: `plan`, `validator`, and the planner's own modules.
PLN4_ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.validator", "moto_copilot.planner.breaks",
                        "moto_copilot.planner.evaluate", "moto_copilot.planner.profile",
                        "moto_copilot.planner.types")
CL_PLN_11_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request",
                       "http.client", "socket", "ssl", "experiments", "moto_copilot.planner.llm")


def _pln4_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in PLN4_ALLOWED_PROJECT):
                bad.append(name)
        elif top in pln2.FORBIDDEN_STDLIB or top not in sys.stdlib_module_names:
            bad.append(name)
    return bad


def test_e9_the_pln4_import_checker_catches_what_it_must():
    source = ("from ..routes import build_catalog\nfrom ..routing import get_route\nfrom ..pace import compute_eta\n"
              "from ..sources import compute_fuel_plan\nfrom .llm import steps\nfrom . import llm\n"
              "import anthropic, os, httpx\nfrom .evaluate import evaluate_round\nfrom ..plan import texts\n")
    names = pln2._imports(source, "moto_copilot.planner.replan")
    assert sorted(_pln4_violations(names)) == sorted([
        "moto_copilot.routes.build_catalog", "moto_copilot.routing.get_route", "moto_copilot.pace.compute_eta",
        "moto_copilot.sources.compute_fuel_plan", "moto_copilot.planner.llm.steps", "moto_copilot.planner.llm",
        "anthropic", "os", "httpx"])


def test_e9_ast_replan_imports_only_what_dd_pln_3_allows():
    """E-9 by AST (DD-PLN-2, DD-PLN-3, DD-PLN-4): no LLM, HTTP, `routing`, `routes`, `pace`, `sources`,
    `ingest`, `contracts` or `experiments` import; no file, log, print or environment use."""
    source = REPLAN_PY.read_text(encoding="utf-8")
    names = pln2._imports(source, "moto_copilot.planner.replan")
    assert names and _pln4_violations(names) == []
    assert pln2._io_violations(source) == []


def test_e9_python_isolated_import_of_replan_loads_no_llm_and_no_http():
    """CL-PLN-11: a fresh `python -I -c "import moto_copilot.planner.replan"`. The package is not
    installed, so the child puts `src` on `sys.path` itself before the import (`-I` leaves neither the
    script directory nor the current directory on it). `evaluate` and what it loads (`routes`, `pace`,
    `validator`, `sources`) may be there."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner.replan\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    loaded = report["modules"]
    assert {"moto_copilot.planner.replan", "moto_copilot.planner.evaluate"} <= set(loaded)
    for name in CL_PLN_11_FORBIDDEN:
        assert not any(n == name or n.startswith(name + ".") for n in loaded), name


def test_e9_the_package_import_still_does_not_load_replan():
    """CL-PLN-10: `import moto_copilot.planner` loads only `form`, `guard` and `plan`."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner\n"
            "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert "moto_copilot.planner.replan" not in loaded and "moto_copilot.planner.evaluate" not in loaded


def test_r34_the_new_names_are_in_the_all_of_replan_and_not_in_the_package():
    assert sorted(R.__all__) == sorted(["CHANGEABLE_BREAK_ORIGINS", "CHANGEABLE_REFUEL_ORIGINS", "ReplanResult",
                                        "plan_rounds"])
    assert all(hasattr(R, name) for name in R.__all__)
    assert R.CHANGEABLE_BREAK_ORIGINS == ("rider_profile", "replan")
    assert R.CHANGEABLE_REFUEL_ORIGINS == ("planner", "replan")
    assert not hasattr(planner_package, "plan_rounds")


def test_r34_pln45_1_the_replan_types_are_the_ones_of_planner_types():
    """R-34-PLN45-1: no second definition of the REPLAN input and output types."""
    tree = ast.parse(REPLAN_PY.read_text(encoding="utf-8"))
    classes = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    assert not {"ReplanInput", "ReplanCandidate", "ReplanCheckpoint", "ReplanBreak", "ReplanRefuelStop",
                "ReplanChange", "ReplanOutput", "RuleCode"} & classes
    for name in ("ReplanInput", "ReplanCandidate", "ReplanCheckpoint", "ReplanBreak", "ReplanRefuelStop",
                 "ReplanChange", "ReplanOutput"):
        assert getattr(R, name) is getattr(T, name)


def test_e7_wording():
    source = REPLAN_PY.read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == []
    lowered = source.lower()
    for phrase in ("percentile", "p90", "official warning", "google", "only on your", "only on the user",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee"):
        assert phrase not in lowered, phrase


@pytest.mark.parametrize("path", ["src/moto_copilot/planner/replan.py", "tests/test_planner_pln4.py"])
def test_lf_line_endings(path):
    """LF in the committed bytes (same check as tests/test_planner_pln3.py, R1-34-03)."""
    pln3.test_lf_line_endings(path)
