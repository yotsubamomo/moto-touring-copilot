"""CON-2 (Issue #29; SPEC-CON v1 SC-1 to SC-7, V-1 to V-16; SPEC-001 S1 to S10, S16): the Plan
Schema and the cross-field checks of `moto_copilot.plan`.

Every object here is made up: synthetic route and checkpoint IDs, synthetic place names, times on a
synthetic day. No test opens a GPX, reads `data/`, makes a network request or calls an LLM.
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import subprocess
import sys

import jsonschema
import pytest

import test_plan_con1 as con1
from moto_copilot import plan
from moto_copilot.contracts import schemas as contract_schemas
from moto_copilot.plan import schema as S
from moto_copilot.plan import tables, texts
from moto_copilot.plan import validate as V
from moto_copilot.plan.validate import (
    validate_evidence,
    validate_plan_response,
    validate_rule_result,
)

# ================================================================ synthetic objects

RID = "RS-0a1b2c3d4e"
SNAP = "SN-0a1b2c3d4e"
DAY = "2026-11-21"


def cp(n: int, route_id: str = RID) -> str:
    return f"{route_id}-CP{n:02d}"


def t(hm: str) -> str:
    return f"{DAY}T{hm}:00+08:00"


def _evidence() -> list[dict]:
    def ev(evidence_id, source_type, time_field=None, version=None):
        row = {"evidence_id": evidence_id, "source": "合成的來源", "source_type": source_type,
               "fetched_at": None, "snapshot_at": None, "built_at": None, "version": version,
               "coverage": "合成的涵蓋範圍", "simulated": source_type == "simulated"}
        if time_field:
            row[time_field] = "2026-11-20T09:00:00+08:00"
        return row
    return [
        ev("EV-ETA", "local_derived", "built_at", "research-01"),
        ev("EV-PROFILE", "local_config", None, "profile-synthetic-1"),
        ev("EV-ROUTE", "snapshot", "snapshot_at", "合成引擎 1.0"),
        ev("EV-DUSK", "snapshot", "snapshot_at"),
        ev("EV-STATION", "snapshot", "snapshot_at"),
        ev("EV-ROAD", "simulated"),
    ]


_RULE_EVIDENCE = {1: ["EV-ETA", "EV-DUSK"], 2: ["EV-ETA", "EV-PROFILE", "EV-STATION"],
                  3: ["EV-ETA"], 4: ["EV-ROAD"], 5: []}


def rr(code: str, reason_class: str | None = None) -> dict:
    entry = tables.REASON_CODES[code]
    unknown = entry.result == "UNKNOWN"
    if unknown and reason_class is None:
        reason_class = sorted(entry.reason_classes)[0]
    evidence = [] if code == "R4_NO_SOURCE" else list(_RULE_EVIDENCE[entry.rule_id])
    text = None
    if unknown:  # a class outside TB-3 (a wrong case) keeps the text of the code's first class
        fallback = (entry.rule_id, sorted(entry.reason_classes)[0])
        text = tables.GUIDANCE.get((entry.rule_id, reason_class), tables.GUIDANCE[fallback])
    return {
        "rule_id": entry.rule_id, "result": entry.result,
        "reason_class": reason_class if unknown else None, "reason_code": code,
        "reason": "合成的判定原因。", "evidence_ids": evidence, "manual_check_guidance": text,
    }


PASS_CODES = ("R1_WITHIN_LIMIT", "R2_FUEL_OK", "R3_NO_ALERT_IN_RANGE", "R4_NO_EVENT")
UNKNOWN4_CODES = ("R1_WITHIN_LIMIT", "R2_FUEL_OK", "R3_NO_ALERT_IN_RANGE", "R4_NO_SOURCE")
FAIL1_CODES = ("R1_OVER_LATEST_ARRIVAL", "R2_FUEL_OK", "R3_NO_ALERT_IN_RANGE", "R4_NO_EVENT")


def _fcp(n, kind, arrival, pct, liters, refuel, status, evidence_id):
    return {"checkpoint_id": cp(n), "kind": kind, "arrival_typ": arrival and t(arrival[0]),
            "arrival_safe": arrival and t(arrival[1]), "fuel_on_arrival_pct": pct,
            "fuel_on_arrival_l": liters, "refuel_planned": refuel, "station_status": status,
            "station_evidence_id": evidence_id}


def fuel_plan() -> dict:
    return {
        "reserve_pct": 20.0, "reserve_l": 2.4, "tank_capacity_l": 12.0,
        "consumption_l_per_100km": 3.5, "profile_evidence_id": "EV-PROFILE",
        "checkpoints": [
            _fcp(1, "start", None, 100.0, 12.0, False, "NOT_APPLICABLE", None),
            _fcp(2, "fuel_station", ("09:00", "09:10"), 70.0, 8.4, True, "OPEN", "EV-STATION"),
            _fcp(3, "turnaround", ("10:00", "10:15"), 80.0, 9.6, False, "NOT_APPLICABLE", None),
            _fcp(5, "end", ("11:00", "11:30"), 60.0, 7.2, False, "NOT_APPLICABLE", None),
        ],
    }


def _status(codes) -> str:
    results = [tables.REASON_CODES[c].result for c in codes]
    return "INFEASIBLE" if "FAIL" in results else "CONDITIONAL" if "UNKNOWN" in results else "FEASIBLE"


def candidate(round_index: int, hm: str, codes=PASS_CODES, eta_safe: str = "11:30",
              time_limit: str = "17:00") -> dict:
    margin = (int(time_limit[:2]) * 60 + int(time_limit[3:]) - int(eta_safe[:2]) * 60
              - int(eta_safe[3:])) * 60
    return {
        "plan_id": f"P{round_index}-20261121-{hm.replace(':', '')}", "round_index": round_index,
        "departure_time": t(hm), "eta_typ_end": t("11:00"), "eta_safe_end": t(eta_safe),
        "time_limit": t(time_limit), "time_margin_s": margin, "plan_status": _status(codes),
        "rule_results": [rr(c) for c in codes], "fuel_plan": fuel_plan(), "weather": [],
    }


def place(kind, ref_id, name, entry=None) -> dict:
    return {"kind": kind, "ref_id": ref_id, "name": name, "entry_ref_id": entry}


def adopted(route_id: str | None = RID, trip_type: str | None = "round_trip") -> dict:
    return {
        "request_id": "REQ-synthetic-1", "route_id": route_id,
        "route_request": {
            "trip_type": trip_type,
            "origin": place("start_anchor", "anchor-1", "合成出發錨點"),
            "destination": place("road", "road-x", "合成公路", "road-x-north"),
            "via": [place("landmark", "lm-1", "合成地標")],
            "target_gpx_ref": None, "target_gpx_turnaround_km": None,
        },
        "plan_date": DAY, "earliest_departure": t("08:00"), "latest_arrival": t("17:00"),
        "start_fuel_pct": 100.0, "free_text": "合成的行程描述：走台 9 線到合成公路。",
        "breaks": [
            {"after_checkpoint_id": cp(2), "duration_s": 600, "purpose": "refuel", "origin": "replan"},
            {"after_checkpoint_id": cp(3), "duration_s": 900, "purpose": "rest",
             "origin": "rider_profile"},
        ],
        "rest_policy": "default",
        "refuel_stops": [{"checkpoint_id": cp(2), "origin": "replan"}],
        "conflicts": [{"field": "trip_type", "free_text_value": "單向", "adopted": "form",
                       "message": "行程描述中的「單向」和表單的行程型態不同，系統採用表單的值。"}],
        "data_mode": "snapshot", "requested_at": t("07:00"),
    }


def route_summary() -> dict:
    return {
        "route_id": RID, "route_source": "routing", "snapshot_id": SNAP, "trip_type": "round_trip",
        "distance_m": 84000, "engine_time_s": 7200, "road_names": ["台 9 線", "縣道 136"],
        "freeway_check": "pass", "leg_length_diff_pct": 1.5, "leg_length_diff_flag": False,
        "turnaround_checkpoint_id": cp(3), "ridden_share_pct": 73, "route_evidence_id": "EV-ROUTE",
    }


def replan_round(index: int, stop=None, best="FEASIBLE", evaluated=2, changes=None) -> dict:
    changes = changes if changes is not None else []
    return {"round_index": index, "changes": changes,
            "change_summary": "取消在折返點的休息。" if changes else None,
            "candidates_evaluated": evaluated, "best_status": best, "stop_reason": stop}


def attempt(n, origin, result="PASS", untraceable=()) -> dict:
    return {"attempt": n, "text_origin": origin, "result": result,
            "untraceable_values": list(untraceable), "checked_at": t("07:01")}


def plan_result() -> dict:
    """result_kind = plan: a FEASIBLE 08:00 and a CONDITIONAL 08:15 candidate; 08:00 is recommended
    (FEASIBLE ranks above CONDITIONAL even when the other departs later; 7.3)."""
    c1, c2 = candidate(0, "08:00"), candidate(0, "08:15", UNKNOWN4_CODES)
    return {
        "plan_schema_version": "0.2", "result_kind": "plan", "adopted_conditions": adopted(),
        "route": route_summary(), "route_error": None,
        "evaluation": {"candidates_total": 2, "candidates_evaluated": 2, "completed": True,
                       "failure": None, "step_min": 15},
        "candidates": [c1, c2], "recommended_plan_id": c1["plan_id"],
        "replan_rounds": [replan_round(0, stop="found")],
        "explanation": {"text": "計畫狀態：FEASIBLE。", "planner_text": None,
                        "planner_text_status": "not_generated", "rule5": rr("R5_TRACEABLE"),
                        "citations": []},
        "rule5_log": [attempt(1, "template"), attempt(2, "final_output")],
        "infeasibility_report": None, "evidence": _evidence(), "status_origin": "validator",
        "created_at": t("07:01"),
    }


REMOVE_BREAK = {"kind": "remove_break", "checkpoint_id": cp(3), "from_duration_s": 900,
                "to_duration_s": None}


def infeasible_result() -> dict:
    """Two rounds, every candidate INFEASIBLE (rule 1 FAIL, negative margins)."""
    r = plan_result()
    fail = dict(codes=FAIL1_CODES, eta_safe="17:20")
    cands = [candidate(0, "08:00", **fail), candidate(0, "08:15", **fail),
             candidate(1, "08:00", **fail)]
    r.update({
        "result_kind": "infeasible", "candidates": cands, "recommended_plan_id": None,
        "evaluation": {"candidates_total": 1, "candidates_evaluated": 1, "completed": True,
                       "failure": None, "step_min": 15},
        "replan_rounds": [replan_round(0, best="INFEASIBLE"),
                          replan_round(1, stop="no_valid_change", best="INFEASIBLE", evaluated=1,
                                       changes=[dict(REMOVE_BREAK)])],
        "explanation": None, "rule5_log": [],
        "infeasibility_report": {
            "summary": "最後一輪評估的 1 個出發時間都不可行。規則 1 不通過的有 1 個。",
            "fail_counts": {"rule_1": 1, "rule_2": 0, "rule_3": 0, "rule_4": 0},
            "representative": {"plan_id": cands[2]["plan_id"]},
            "alternatives": [{"text": texts.TX_ALT[1], "verified": False, "auto_executed": False}],
        },
    })
    r["adopted_conditions"]["breaks"] = r["adopted_conditions"]["breaks"][:1]
    return r


def route_error_result() -> dict:
    ac = adopted(route_id=None, trip_type=None)
    ac.update({"breaks": [], "refuel_stops": [], "conflicts": []})
    ac["route_request"]["destination"] = None
    return {
        "plan_schema_version": "0.2", "result_kind": "route_error", "adopted_conditions": ac,
        "route": None,
        "route_error": {"code": "not_in_gazetteer",
                        "message": texts.ROUTE_ERROR_TEXTS["not_in_gazetteer"].message.format(
                            unresolved="合成地名"),
                        "actions": [texts.ROUTE_ERROR_TEXTS["not_in_gazetteer"].actions],
                        "unresolved": ["合成地名"]},
        "evaluation": None, "candidates": [], "recommended_plan_id": None, "replan_rounds": [],
        "explanation": None, "rule5_log": [], "infeasibility_report": None, "evidence": [],
        "status_origin": "validator", "created_at": t("07:01"),
    }


def evaluation_failed_result() -> dict:
    r = plan_result()
    r.update({
        "result_kind": "evaluation_failed", "candidates": r["candidates"][:1],
        "evaluation": {"candidates_total": 2, "candidates_evaluated": 1, "completed": False,
                       "failure": "評估在出發時間 08:15 的規則判定失敗或中止。", "step_min": 15},
        "recommended_plan_id": None, "explanation": None, "rule5_log": [],
        "replan_rounds": [replan_round(0, evaluated=1)],
    })
    return r


def output_validation_error_result() -> dict:
    r = plan_result()
    r.update({"result_kind": "output_validation_error", "explanation": None,
              "rule5_log": [attempt(1, "template", "FAIL", ["12.5"])]})
    return r


def clarification() -> dict:
    return {"request_id": "REQ-synthetic-2", "questions": [
        {"topic": "trip_type", "text": texts.TX_Q_TRIP, "options": [texts.TX_OPT_ONE, texts.TX_OPT_ROUND]},
        {"topic": "break_duration", "text": "行程描述中的這段休息沒有寫要休息多久：「合成休息」。請輸入休息的分鐘數。",
         "options": None},
    ]}


def _retarget(r: dict, route_id: str) -> dict:
    return json.loads(json.dumps(r, ensure_ascii=False).replace(RID, route_id))


def target_gpx_result() -> dict:
    r = _retarget(plan_result(), "RG-0a1b2c3d4e")
    r["route"].update({"route_source": "target_gpx", "snapshot_id": None, "freeway_check": None,
                       "engine_time_s": None, "leg_length_diff_pct": None,
                       "leg_length_diff_flag": None})
    rq = r["adopted_conditions"]["route_request"]
    rq.update({"origin": None, "destination": None, "via": [], "target_gpx_ref": "ab" * 32,
               "target_gpx_turnaround_km": 21.5})
    route_ev = next(e for e in r["evidence"] if e["evidence_id"] == "EV-ROUTE")
    route_ev.update({"source_type": "local_derived", "snapshot_at": None,
                     "built_at": "2026-11-21T07:00:00+08:00"})
    return r


def trip_result() -> dict:
    r = _retarget(plan_result(), "R01")
    r["route"].update({"route_source": "trip", "snapshot_id": None, "freeway_check": None,
                       "engine_time_s": None, "leg_length_diff_pct": None,
                       "leg_length_diff_flag": None})
    return r


def one_way_result() -> dict:
    r = plan_result()
    r["adopted_conditions"]["route_request"]["trip_type"] = "one_way"
    r["route"].update({"trip_type": "one_way", "leg_length_diff_pct": None,
                       "leg_length_diff_flag": None, "turnaround_checkpoint_id": None})
    return r


BUILDERS = {
    "plan": plan_result, "infeasible": infeasible_result, "route_error": route_error_result,
    "evaluation_failed": evaluation_failed_result,
    "output_validation_error": output_validation_error_result,
}

MESSAGE = re.compile(r"^V-(1[0-6]|[1-9]): [^:]+: [^:]+$")


def _ids(messages: list[str]) -> set[str]:
    return {m.split(":", 1)[0] for m in messages}


def _assert_shape(messages: list[str]) -> None:
    for m in messages:
        assert MESSAGE.match(m), m


def _rejected(obj, vid: str) -> list[str]:
    messages = validate_plan_response(obj)
    assert messages, f"expected {vid}"
    assert vid in _ids(messages), messages
    _assert_shape(messages)
    return messages


# ================================================================ AC(1): S1, every kind passes


@pytest.mark.parametrize("kind", list(BUILDERS))
def test_each_result_kind_passes(kind):
    r = BUILDERS[kind]()
    assert r["result_kind"] == kind
    assert validate_plan_response(r) == []


def test_every_result_kind_of_the_schema_has_a_passing_case():
    assert set(BUILDERS) == set(S.RESULT_KINDS)


@pytest.mark.parametrize("builder", [target_gpx_result, trip_result, one_way_result])
def test_other_route_shapes_pass(builder):
    assert validate_plan_response(builder()) == []


def test_clarification_request_passes():
    assert validate_plan_response(clarification()) == []


def test_plan_response_is_one_of_the_two():
    both = {**plan_result(), "questions": clarification()["questions"]}
    assert "V-1" in _ids(validate_plan_response(both))
    for bad in (None, [], "x", 3, {}, {"questions": []}):
        messages = validate_plan_response(bad)
        assert messages and _ids(messages) == {"V-1"}, bad


def _drop(path: tuple):
    def mutate(r):
        target = r
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]
    return mutate


MISSING = [
    ("plan_schema_version",), ("evidence",), ("adopted_conditions", "request_id"),
    ("adopted_conditions", "route_request", "via"), ("candidates", 0, "rule_results", 0, "reason"),
    ("candidates", 0, "fuel_plan", "checkpoints", 1, "station_status"), ("route", "road_names"),
    ("explanation", "rule5"), ("evaluation", "step_min"), ("replan_rounds", 0, "stop_reason"),
    ("evidence", 0, "coverage"), ("rule5_log", 0, "checked_at"),
]


@pytest.mark.parametrize("path", MISSING, ids=lambda p: "/".join(map(str, p)))
def test_a_missing_required_field_is_rejected(path):
    r = plan_result()
    _drop(path)(r)
    messages = _rejected(r, "V-1")
    where = "/".join(map(str, path[:-1])) or "(root)"
    assert f"V-1: {where}: missing required property {path[-1]}" in messages


def test_a_missing_field_of_a_clarification_is_rejected():
    c = clarification()
    del c["questions"][0]["text"]
    assert validate_plan_response(c) == ["V-1: questions/0: missing required property text"]


EXTRA = [(), ("adopted_conditions",), ("adopted_conditions", "route_request"),
         ("adopted_conditions", "breaks", 0), ("route",), ("candidates", 0),
         ("candidates", 0, "rule_results", 1), ("candidates", 0, "fuel_plan"),
         ("candidates", 0, "fuel_plan", "checkpoints", 0), ("evaluation",), ("explanation",),
         ("explanation", "rule5"), ("replan_rounds", 0), ("evidence", 2), ("rule5_log", 0)]


@pytest.mark.parametrize("path", EXTRA, ids=lambda p: "/".join(map(str, p)) or "(root)")
def test_an_extra_field_is_rejected(path):
    r = plan_result()
    target = r
    for key in path:
        target = target[key]
    target["note"] = "x"
    messages = _rejected(r, "V-1")
    where = "/".join(map(str, path)) or "(root)"
    assert f"V-1: {where}: has a property that the Schema does not list" in messages


WRONG_TYPES = [
    (("adopted_conditions", "start_fuel_pct"), "100"),
    (("adopted_conditions", "start_fuel_pct"), True),
    (("adopted_conditions", "start_fuel_pct"), float("nan")),
    (("adopted_conditions", "start_fuel_pct"), float("inf")),
    (("candidates", 0, "round_index"), 0.0),
    (("candidates", 0, "round_index"), False),
    (("candidates", 0, "rule_results", 0, "rule_id"), True),
    (("candidates", 0, "time_margin_s"), 19800.0),
    (("evaluation", "completed"), "true"),
    (("evaluation", "completed"), 1),
    (("candidates", 0, "fuel_plan", "checkpoints", 0, "refuel_planned"), 0),
    (("route", "distance_m"), 84000.5),
    (("route", "road_names"), "台 9 線"),
    (("route", "road_names"), ("台 9 線",)),
    (("candidates",), {}),
    (("explanation",), "說明"),
    (("adopted_conditions", "free_text"), 3),
    (("evidence", 0, "simulated"), None),
    (("created_at",), None),
]


@pytest.mark.parametrize("path,value", WRONG_TYPES, ids=lambda x: repr(x)[:40])
def test_a_wrong_type_is_rejected(path, value):
    r = plan_result()
    target = r
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    _rejected(r, "V-1")


DATETIME_FIELDS = [("created_at",), ("adopted_conditions", "earliest_departure"),
                   ("candidates", 0, "eta_safe_end"), ("evidence", 0, "built_at"),
                   ("candidates", 0, "fuel_plan", "checkpoints", 1, "arrival_typ")]
BAD_DATETIMES = ["2026-11-21T08:00:00", "2026-11-21T08:00:00+09:00", "2026-11-21T00:00:00Z",
                 "2026-11-21T08:00:00+00:00", "2026-11-21T08:00:00+08:00\n",
                 "2026-11-21 08:00:00+08:00", "2026-11-21T08:00+08:00",
                 "2026-02-30T08:00:00+08:00", "2026-11-21T24:00:00+08:00",
                 "2026-11-21T08:60:00+08:00", "２０２６-11-21T08:00:00+08:00", ""]


@pytest.mark.parametrize("path", DATETIME_FIELDS, ids=lambda p: "/".join(map(str, p)))
@pytest.mark.parametrize("value", BAD_DATETIMES, ids=repr)
def test_a_datetime_without_the_plus_8_offset_or_that_does_not_exist_is_rejected(path, value):
    r = plan_result()
    target = r
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    _rejected(r, "V-1")


def test_a_date_that_does_not_exist_is_rejected():
    for value in ("2026-02-30", "2026-13-01", "2026-11-21\n", "2026-11-21T00:00:00+08:00",
                  "20261121", "2026/11/21"):
        r = plan_result()
        r["adopted_conditions"]["plan_date"] = value
        messages = _rejected(r, "V-1")
        assert all(m.startswith("V-1: adopted_conditions/plan_date: ") for m in messages), messages
    r = plan_result()
    r["adopted_conditions"]["plan_date"] = "2026-02-30"
    assert validate_plan_response(r) == [
        "V-1: adopted_conditions/plan_date: not a real date or date and time"]


def test_real_times_with_fractions_and_a_leap_day_pass():
    r = plan_result()
    r["created_at"] = "2028-02-29T23:59:59.999999+08:00"
    r["rule5_log"][0]["checked_at"] = "2026-11-21T07:01:00.5+08:00"
    assert validate_plan_response(r) == []


# ================================================================ SC-1, SC-2, SC-6, SC-7 details


ID_CASES = [
    (("adopted_conditions", "route_id"), "RS-0A1B2C3D4E", False),
    (("adopted_conditions", "route_id"), RID + "\n", False),
    (("route", "snapshot_id"), "SN-0a1b2c3d4", False),
    (("adopted_conditions", "breaks", 1, "after_checkpoint_id"), RID + "-CP3", False),
    (("adopted_conditions", "route_request", "target_gpx_ref"), "AB" * 32, False),
    (("adopted_conditions", "request_id"), "x" * 65, False),
    (("adopted_conditions", "request_id"), "", False),
    (("adopted_conditions", "request_id"), "REQ\n", False),
    (("adopted_conditions", "request_id"), "REQ\x00", False),
    (("adopted_conditions", "request_id"), "REQ\x85", False),
    (("adopted_conditions", "request_id"), "x" * 64, True),
    (("adopted_conditions", "request_id"), "需求-1", True),
    (("adopted_conditions", "route_request", "via", 0, "ref_id"), "", False),
    (("adopted_conditions", "route_request", "destination", "entry_ref_id"), "e\t1", False),
    (("candidates", 0, "rule_results", 0, "evidence_ids", 0), "EV-eta", False),
    (("candidates", 0, "rule_results", 0, "evidence_ids", 0), "EV-ETA\n", False),
    (("route", "route_evidence_id"), "ROUTE", False),
]


@pytest.mark.parametrize("path,value,ok", ID_CASES, ids=lambda x: repr(x)[:40])
def test_sc1_id_patterns(path, value, ok):
    r = plan_result()
    target = r
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    if path[-1] == "target_gpx_ref":  # make the rest consistent so only the pattern can fail
        r = target_gpx_result()
        r["adopted_conditions"]["route_request"]["target_gpx_ref"] = value
    messages = validate_plan_response(r)
    if ok:
        assert messages == []
    else:
        assert "V-1" in _ids(messages)


def test_sc1_patterns_are_the_contract_and_table_patterns():
    assert S.ROUTE_ID["pattern"] == contract_schemas.ROUTE_ID_PATTERN
    assert S.CHECKPOINT_ID["pattern"] == contract_schemas.CHECKPOINT_ID_PATTERN
    assert S.SNAPSHOT_ID["pattern"] == contract_schemas.SNAPSHOT_ID_PATTERN
    assert S.EVIDENCE_ID["pattern"] == tables.EVIDENCE_ID_PATTERN
    assert S.DATETIME["pattern"] == plan.DATETIME_PATTERN == (
        r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00$(?!\n)")
    assert S.DATE["pattern"] == r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$(?!\n)"
    assert S.TARGET_GPX_REF_PATTERN == r"^[0-9a-f]{64}$(?!\n)"


SC_VALUE_CASES = [
    # (builder, path, value, accepted)
    (plan_result, ("adopted_conditions", "conflicts", 0, "adopted"), "free_text", False),
    (infeasible_result, ("infeasibility_report", "alternatives", 0, "verified"), True, False),
    (infeasible_result, ("infeasibility_report", "alternatives", 0, "auto_executed"), True, False),
    (infeasible_result, ("infeasibility_report", "alternatives", 0, "verified"), 0, False),
    (plan_result, ("evaluation", "step_min"), 30, False),
    (plan_result, ("plan_schema_version",), "0.3", False),
    (plan_result, ("candidates", 0, "rule_results", 0, "reason_code"), "R3_UNMAPPED", False),
    (plan_result, ("candidates", 0, "rule_results", 0, "reason_class"), "OTHER", False),
    (plan_result, ("rule5_log", 0, "attempt"), 4, False),
    (plan_result, ("rule5_log", 0, "attempt"), 0, False),
    (plan_result, ("rule5_log", 0, "result"), "UNKNOWN", False),
    (plan_result, ("candidates", 0, "round_index"), 3, False),
    (plan_result, ("adopted_conditions", "start_fuel_pct"), 100.5, False),
    (plan_result, ("adopted_conditions", "start_fuel_pct"), -0.1, False),
    (plan_result, ("adopted_conditions", "start_fuel_pct"), 0, True),
    (plan_result, ("adopted_conditions", "breaks", 1, "duration_s"), 0, False),
    (plan_result, ("adopted_conditions", "route_request", "target_gpx_turnaround_km"), 0, False),
    (plan_result, ("adopted_conditions", "free_text"), "", True),
    (plan_result, ("adopted_conditions", "free_text"), None, True),
    (plan_result, ("explanation", "text"), "", False),
    (plan_result, ("candidates", 0, "rule_results", 0, "reason"), "", False),
    (plan_result, ("route", "road_names"), [""], False),
    (plan_result, ("route", "leg_length_diff_pct"), -1.0, False),
    (plan_result, ("candidates", 0, "fuel_plan", "checkpoints", 3, "fuel_on_arrival_pct"), -5.0,
     True),
    (plan_result, ("candidates", 0, "fuel_plan", "checkpoints", 0, "kind"), "waystation", False),
    (plan_result, ("candidates", 0, "fuel_plan", "checkpoints", 0, "station_status"), "open", False),
    (plan_result, ("status_origin",), "llm_declared", True),
    (plan_result, ("status_origin",), "planner", False),
    (plan_result, ("adopted_conditions", "data_mode"), "offline", False),
    (plan_result, ("adopted_conditions", "rest_policy"), "none", True),
    (plan_result, ("adopted_conditions", "rest_policy"), "never", False),
    (plan_result, ("replan_rounds", 0, "best_status"), "NO_CANDIDATES", True),
    (plan_result, ("replan_rounds", 0, "stop_reason"), "done", False),
]


@pytest.mark.parametrize("builder,path,value,accepted", SC_VALUE_CASES,
                         ids=[f"{c[0].__name__}-{'/'.join(map(str, c[1]))}-{c[2]!r}"
                              for c in SC_VALUE_CASES])
def test_sc2_sc6_values(builder, path, value, accepted):
    r = builder()
    target = r
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    messages = validate_plan_response(r)
    if accepted:
        assert messages == [], messages
    else:
        assert "V-1" in _ids(messages), messages


def test_sc6_counts():
    r = plan_result()
    r["candidates"][0]["rule_results"].pop()
    assert "V-1: candidates/0/rule_results: breaks minItems 4" in validate_plan_response(r)
    r = plan_result()
    r["candidates"][0]["rule_results"].append(rr("R5_TRACEABLE"))
    assert "V-1: candidates/0/rule_results: breaks maxItems 4" in validate_plan_response(r)
    r = infeasible_result()
    r["replan_rounds"] += [replan_round(2), replan_round(2)]
    assert "V-1: replan_rounds: breaks maxItems 3" in validate_plan_response(r)


def test_sc7_clarification_shape():
    for mutate in (lambda c: c.update(questions=[]),
                   lambda c: c["questions"][0].update(topic="break_location"),
                   lambda c: c["questions"][0].update(options=[]),
                   lambda c: c["questions"][0].update(options=[""]),
                   lambda c: c["questions"][0].update(options="單向"),
                   lambda c: c["questions"][0].update(text=""),
                   lambda c: c.update(request_id=None)):
        c = clarification()
        mutate(c)
        assert "V-1" in _ids(validate_plan_response(c))
    for topic in S.QUESTION_TOPICS:
        c = clarification()
        c["questions"][0]["topic"] = topic
        assert validate_plan_response(c) == []
    assert S.QUESTION_TOPICS == ("start_point", "entry_side", "trip_type", "break_duration", "other")


# ================================================================ AC(3): SC-3, AC(4): SC-4


@pytest.mark.parametrize("item", [{}, {"seg_index": 0}, "x", None, 0, []], ids=repr)
def test_sc3_weather_with_any_item_is_rejected(item):
    """SPEC-WX WX-3 replaces SC-3: an item that is not a WeatherSegment is a V-1 violation."""
    r = plan_result()
    r["candidates"][1]["weather"] = [item]
    assert any(m.startswith("V-1: candidates/1/weather/0") for m in validate_plan_response(r))


def test_sc3_weather_is_an_empty_list():
    assert plan_result()["candidates"][0]["weather"] == []
    assert S.CANDIDATE["properties"]["weather"] == {"type": "array", "items": S.WEATHER_SEGMENT}
    r = plan_result()
    r["candidates"][0]["weather"] = None
    assert "V-1" in _ids(validate_plan_response(r))


@pytest.mark.parametrize("value,ok", [(73, True), (0, True), (100, True), (None, True),
                                      (73.5, False), (101, False), (-1, False), (73.0, False),
                                      (True, False), ("73", False), (float("nan"), False)],
                         ids=repr)
def test_sc4_ridden_share_pct(value, ok):
    r = plan_result()
    r["route"]["ridden_share_pct"] = value
    messages = validate_plan_response(r)
    if ok:
        assert messages == []
    else:
        assert messages and all(m.startswith("V-1: route/ridden_share_pct: ") for m in messages)


def test_sc4_messages_name_the_broken_bound():
    r = plan_result()
    r["route"]["ridden_share_pct"] = 101
    assert validate_plan_response(r) == ["V-1: route/ridden_share_pct: breaks maximum 100"]
    r["route"]["ridden_share_pct"] = 73.5
    assert validate_plan_response(r) == ["V-1: route/ridden_share_pct: wrong type, expected integer"]


# ================================================================ AC(5): SC-5


NOT_OUTPUT = [
    (plan_result, ("candidates", 0), "time_limit_basis", "latest_arrival"),
    (plan_result, ("candidates", 0, "rule_results", 0), "overrun_s", 60),
    (infeasible_result, ("infeasibility_report", "representative"), "label",
     "representative_failure"),
    (infeasible_result, ("infeasibility_report", "representative"), "basis", "fewest_fail"),
    (plan_result, ("explanation",), "origin", "template"),
    (plan_result, ("adopted_conditions",), "unplaced_breaks", []),
]


@pytest.mark.parametrize("builder,path,field,value", NOT_OUTPUT,
                         ids=[f"{c[0].__name__}-{c[2]}" for c in NOT_OUTPUT])
def test_sc5_a_field_that_is_not_output_is_rejected(builder, path, field, value):
    r = builder()
    target = r
    for key in path:
        target = target[key]
    target[field] = value
    where = "/".join(map(str, path))
    assert validate_plan_response(r) == [
        f"V-1: {where}: has a property that the Schema does not list"]


def test_sc5_list_matches_the_schema():
    owners = {"Candidate": S.CANDIDATE, "RuleResult": S.RULE_RESULT, "Explanation": S.EXPLANATION,
              "PlanRequest": S.PLAN_REQUEST,
              "InfeasibilityReport.representative":
                  S.INFEASIBILITY_REPORT["properties"]["representative"]["anyOf"][0]}
    assert len(S.NOT_OUTPUT_FIELDS) == 6
    for owner, field in S.NOT_OUTPUT_FIELDS:
        assert field not in owners[owner]["properties"]
        assert owners[owner]["additionalProperties"] is False


# ================================================================ SCON-AC2: Schema vs SPEC-001 4.1-4.13


SPEC = con1.SPEC


def _table_after(section: str, label: str | None) -> list[list[str]]:
    lines = section.splitlines()
    start = 0 if label is None else next(i for i, line in enumerate(lines) if line.startswith(label))
    table = []
    for line in lines[start + 1:]:
        if line.startswith("|"):
            table.append(line)
        elif table:
            break
    return con1._rows("\n".join(table))


def _spec_fields(heading: str, end: str, label: str | None) -> set[str]:
    section = con1._section(SPEC, heading, end)
    names = set()
    for row in _table_after(section, label):
        match = re.fullmatch(r"`([a-z_0-9.\[\]]+)`", row[0])
        if match:
            names.add(match.group(1))
    return names


def _props(schema: dict) -> set[str]:
    return set(schema["properties"])


SPEC_OBJECTS = [
    ("### 4.1", "### 4.2", None, S.PLAN_REQUEST, set()),  # unplaced_breaks is deleted there
    ("### 4.1", "### 4.2", "**RouteRequest**", S.ROUTE_REQUEST, set()),
    ("### 4.1", "### 4.2", "**PlaceRef**", S.PLACE_REF, set()),
    ("### 4.1", "### 4.2", "**BreakArrangement**", S.BREAK_ARRANGEMENT, set()),
    ("### 4.1", "### 4.2", "**RefuelStop**", S.REFUEL_STOP, set()),
    ("### 4.1", "### 4.2", "**ConflictNotice**", S.CONFLICT_NOTICE, set()),
    ("### 4.3", "### 4.4", None, S.PLAN_RESULT, set()),
    ("### 4.4", "### 4.5", None, S.EVALUATION, set()),
    ("### 4.5", "### 4.6", None, S.CANDIDATE, {"time_limit_basis"}),
    ("### 4.6", "### 4.7", None, S.RULE_RESULT, {"overrun_s"}),
    ("### 4.7", "### 4.8", "**FuelPlan**", S.FUEL_PLAN, set()),
    ("### 4.7", "### 4.8", "**FuelCheckpoint**", S.FUEL_CHECKPOINT, set()),
    ("### 4.9", "### 4.10", "**ReplanRound**", S.REPLAN_ROUND, set()),
    ("### 4.9", "### 4.10", "**ArrangementChange**", S.ARRANGEMENT_CHANGE, set()),
    ("### 4.10", "### 4.11", "**Explanation**", S.EXPLANATION, {"origin"}),
    ("### 4.10", "### 4.11", "**Rule5Attempt**", S.RULE5_ATTEMPT, set()),
    ("### 4.11", "### 4.12", None, S.EVIDENCE, set()),
    ("### 4.12", "### 4.13", None, S.ROUTE_SUMMARY, set()),
    ("### 4.13", "### 4.14", None, S.ROUTE_ERROR, set()),
]


@pytest.mark.parametrize("heading,end,label,schema,not_output", SPEC_OBJECTS,
                         ids=[f"{c[0][4:]}-{(c[2] or 'table').strip('*')}" for c in SPEC_OBJECTS])
def test_every_spec_field_is_in_the_schema_or_listed_as_not_output(heading, end, label, schema,
                                                                    not_output):
    """SCON-AC2: the fields of each SPEC-001 4.x table are exactly the Schema's fields plus the
    SC-5 fields; every object is closed and requires all of its fields."""
    fields = _spec_fields(heading, end, label)
    assert fields, (heading, label)
    assert fields == _props(schema) | not_output, (heading, label)
    assert set(schema["required"]) == _props(schema)
    assert schema["additionalProperties"] is False


def test_nested_spec_fields():
    clar = _spec_fields("### 4.2", "### 4.3", None)
    assert clar == {"request_id", "questions", "questions[].topic", "questions[].text",
                    "questions[].options"}
    assert _props(S.CLARIFICATION_REQUEST) == {"request_id", "questions"}
    assert _props(S.CLARIFICATION_QUESTION) == {"topic", "text", "options"}
    inf = _spec_fields("### 4.10", "### 4.11", "**InfeasibilityReport**")
    assert inf == {"summary", "fail_counts", "representative", "representative.plan_id",
                   "representative.label", "representative.basis", "alternatives"}
    report = S.INFEASIBILITY_REPORT
    assert _props(report) == {"summary", "fail_counts", "representative", "alternatives"}
    assert _props(report["properties"]["representative"]["anyOf"][0]) == {"plan_id"}
    assert _props(report["properties"]["fail_counts"]) == {"rule_1", "rule_2", "rule_3", "rule_4"}
    assert _props(report["properties"]["alternatives"]["items"]) == {"text", "verified",
                                                                     "auto_executed"}
    citation_line = next(line for line in con1._section(SPEC, "### 4.10", "### 4.11").splitlines()
                         if line.startswith("**Citation**"))
    assert set(re.findall(r"`([a-z_]+)`", citation_line)) == _props(S.CITATION)


def test_enumerations_come_from_the_tables():
    rp = S.RULE_RESULT["properties"]
    assert rp["reason_code"]["enum"] == list(tables.REASON_CODES)
    assert "R3_AREA_UNMAPPED" in rp["reason_code"]["enum"]  # SPEC-WX WX-3
    assert rp["reason_class"]["anyOf"][0]["enum"] == list(tables.REASON_CLASSES)
    assert S.EVIDENCE["properties"]["source_type"]["enum"] == list(tables.SOURCE_TYPES)
    assert S.EVALUATION["properties"]["step_min"] == {"type": "integer",
                                                      "const": tables.CANDIDATE_STEP_MIN}
    assert S.PLAN_RESULT["properties"]["plan_schema_version"] == {"const": tables.PLAN_SCHEMA_VERSION}
    assert set(S.CHANGE_KINDS) == set(texts.TX_CHG) == {
        "add_refuel", "remove_refuel", "add_break", "remove_break", "change_break_duration"}
    assert set(S.CONFLICT_FIELDS) == {"trip_type", "target_gpx_ref", "plan_date",
                                      "earliest_departure", "latest_arrival", "start_fuel_pct"}
    assert set(S.CONFLICT_FIELDS) - {"target_gpx_ref"} == set(texts.CONFLICT_FIELD_LABELS)
    assert S.ROUTE_ERROR_KINDS == texts.ROUTE_ERROR_CODES
    assert set(S.CHECKPOINT_KINDS) == {"start", "fuel_station", "waypoint", "end", "turnaround"}
    assert S.ROUTE_SUMMARY["properties"]["route_source"]["enum"] == contract_schemas.ROUTE_SOURCES
    assert S.ROUTE_SUMMARY["properties"]["trip_type"]["enum"] == contract_schemas.TRIP_TYPES


def test_schemas_are_valid_2020_12_schemas():
    for name in dir(S):
        value = getattr(S, name)
        if name.isupper() and isinstance(value, dict):
            jsonschema.Draft202012Validator.check_schema(value)


def test_changing_the_public_schema_dicts_does_not_change_validation():
    """H-4: the validators hold private copies, so a caller cannot loosen them at run time."""
    saved = copy.deepcopy(S.WEATHER_SEGMENT)
    try:
        S.WEATHER_SEGMENT["required"].clear()
        S.WEATHER_SEGMENT["additionalProperties"] = True
        r = plan_result()
        r["candidates"][0]["weather"] = [{"seg_index": 0}]
        assert "V-1" in _ids(validate_plan_response(r))
    finally:
        S.WEATHER_SEGMENT.clear()
        S.WEATHER_SEGMENT.update(saved)
    assert S.WEATHER_SEGMENT == saved and S.WEATHER_SEGMENT["additionalProperties"] is False


# ================================================================ AC(2): V-2 to V-16


def _set(path, value):
    def mutate(r):
        target = r
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return mutate


def _seq(*mutations):
    def mutate(r):
        for m in mutations:
            m(r)
    return mutate


def _rr_at(i, j, code, reason_class=None):
    return _set(("candidates", i, "rule_results", j), rr(code, reason_class))


def _fuel(i, k, **values):
    def mutate(r):
        r["candidates"][i]["fuel_plan"]["checkpoints"][k].update(values)
    return mutate


def _route(**values):
    return lambda r: r["route"].update(values)


def _ev(evidence_id, **values):
    def mutate(r):
        next(e for e in r["evidence"] if e["evidence_id"] == evidence_id).update(values)
    return mutate


VIOLATIONS = [
    # ---------------------------------------------------------------- V-2 (S2; H-4)
    ("V-2", plan_result, _set(("recommended_plan_id",), None)),
    ("V-2", plan_result, _set(("explanation",), None)),
    ("V-2", plan_result, _set(("route",), None)),
    ("V-2", plan_result, _set(("evaluation",), None)),
    ("V-2", plan_result, _set(("replan_rounds",), [])),
    ("V-2", plan_result, _set(("adopted_conditions", "route_request", "trip_type"), None)),
    ("V-2", plan_result, _set(("route_error",), route_error_result()["route_error"])),
    ("V-2", infeasible_result, _set(("infeasibility_report",), None)),
    ("V-2", infeasible_result, _set(("recommended_plan_id",), "P1-20261121-0800")),
    ("V-2", output_validation_error_result, _set(("explanation",), plan_result()["explanation"])),
    ("V-2", output_validation_error_result, _set(("recommended_plan_id",), None)),
    ("V-2", evaluation_failed_result, _set(("recommended_plan_id",), "P0-20261121-0800")),
    ("V-2", route_error_result, _set(("route_error",), None)),
    ("V-2", route_error_result, _set(("route",), route_summary())),
    ("V-2", route_error_result, _set(("evaluation",), plan_result()["evaluation"])),
    ("V-2", route_error_result, _set(("candidates",), [candidate(0, "08:00")])),
    ("V-2", route_error_result, _set(("replan_rounds",), [replan_round(0, stop="found")])),
    ("V-2", route_error_result, _set(("rule5_log",), [attempt(1, "template")])),
    ("V-2", route_error_result, _set(("adopted_conditions", "route_id"), RID)),
    # ---------------------------------------------------------------- V-3 (S3; H-4)
    ("V-3", plan_result, _set(("evaluation", "candidates_evaluated"), 1)),
    ("V-3", plan_result, _set(("evaluation", "failure"), "評估在路線目錄的準備失敗或中止。")),
    ("V-3", plan_result, _seq(_set(("evaluation", "completed"), False),
                              _set(("evaluation", "failure"), "評估在路線目錄的準備失敗或中止。"))),
    ("V-3", infeasible_result, _set(("evaluation", "completed"), False)),
    ("V-3", evaluation_failed_result, _set(("evaluation", "completed"), True)),
    ("V-3", evaluation_failed_result, _set(("evaluation", "failure"), None)),
    # ---------------------------------------------------------------- V-4 (S4, S5)
    ("V-4", plan_result, _rr_at(1, 0, "R1_DUSK_UNAVAILABLE", "MISSING_INPUT")),  # AC(6)
    ("V-4", plan_result, _set(("candidates", 1, "rule_results", 3, "manual_check_guidance"),
                              tables.guidance(4, "NO_SOURCE")[:-1])),  # AC(6): one character short
    ("V-4", plan_result, _set(("candidates", 1, "rule_results", 3, "manual_check_guidance"), None)),
    ("V-4", plan_result, _set(("candidates", 1, "rule_results", 3, "reason_class"), None)),
    ("V-4", plan_result, _set(("candidates", 1, "rule_results", 3, "manual_check_guidance"),
                              tables.guidance(2, "NO_SOURCE"))),
    ("V-4", plan_result, _set(("candidates", 0, "rule_results", 0, "rule_id"), 2)),
    ("V-4", plan_result, _set(("candidates", 0, "rule_results", 0, "result"), "FAIL")),
    ("V-4", plan_result, _set(("candidates", 0, "rule_results", 0, "reason_class"), "NO_SOURCE")),
    ("V-4", plan_result, _set(("candidates", 0, "rule_results", 0, "manual_check_guidance"),
                              tables.guidance(1, "NO_SOURCE"))),
    ("V-4", plan_result, _rr_at(0, 1, "R1_WITHIN_LIMIT")),  # rules 1, 1, 3, 4
    ("V-4", plan_result, _rr_at(0, 3, "R5_TRACEABLE")),  # rule 5 among rules 1 to 4
    ("V-4", plan_result, _set(("explanation", "rule5", "result"), "UNKNOWN")),
    ("V-4", plan_result, _set(("explanation", "rule5", "reason_code"), "R4_NO_EVENT")),
    # ---------------------------------------------------------------- V-5 (S6)
    ("V-5", plan_result, _set(("candidates", 0, "rule_results", 0, "evidence_ids"), ["EV-NONE"])),
    ("V-5", plan_result, _set(("explanation", "rule5", "evidence_ids"), ["EV-NONE"])),
    ("V-5", plan_result, _set(("candidates", 1, "fuel_plan", "profile_evidence_id"), "EV-NONE")),
    ("V-5", plan_result, _fuel(0, 1, station_evidence_id="EV-NONE")),
    ("V-5", plan_result, _route(route_evidence_id="EV-NONE")),
    ("V-5", plan_result, lambda r: r["evidence"].append(dict(r["evidence"][0]))),
    ("V-5", plan_result, lambda r: r["evidence"].pop(1)),  # EV-PROFILE is still referenced
    # ---------------------------------------------------------------- V-6 (S7; H-3)
    ("V-6", plan_result, _ev("EV-DUSK", fetched_at=t("06:00"))),
    ("V-6", plan_result, _ev("EV-DUSK", snapshot_at=None)),
    ("V-6", plan_result, _ev("EV-ETA", built_at=None)),
    ("V-6", plan_result, _ev("EV-ETA", snapshot_at=t("06:00"))),
    ("V-6", plan_result, _ev("EV-PROFILE", version=None)),
    ("V-6", plan_result, _ev("EV-PROFILE", built_at=t("06:00"))),
    ("V-6", plan_result, _ev("EV-ROAD", simulated=False)),
    ("V-6", plan_result, _ev("EV-ROAD", snapshot_at=t("06:00"))),
    ("V-6", plan_result, _ev("EV-STATION", simulated=True)),
    # ---------------------------------------------------------------- V-7 (S8; H-3)
    ("V-7", plan_result, _ev("EV-DUSK", source_type="live_api", snapshot_at=None,
                             fetched_at=t("06:00"))),
    ("V-7", plan_result, _seq(_set(("adopted_conditions", "data_mode"), "live"),
                              _ev("EV-ETA", source_type="live_api", built_at=None,
                                  fetched_at=t("06:00")))),
    ("V-7", plan_result, _seq(_set(("adopted_conditions", "data_mode"), "live"),
                              _ev("EV-PROFILE", source_type="live_api", fetched_at=t("06:00")))),
    # ---------------------------------------------------------------- V-8 (S9; H-4)
    ("V-8", plan_result, _fuel(0, 2, kind="waypoint")),
    ("V-8", plan_result, _fuel(0, 2, checkpoint_id=cp(1))),  # out of route order
    ("V-8", plan_result, _fuel(0, 3, checkpoint_id=cp(3))),  # repeated number
    ("V-8", plan_result, _fuel(0, 2, checkpoint_id=cp(3, "RS-ffffffffff"))),
    ("V-8", plan_result, _fuel(0, 1, station_status="UNKNOWN")),  # later fuel is not null
    ("V-8", plan_result, _seq(_fuel(0, 1, station_status="UNKNOWN"),
                              _fuel(0, 2, fuel_on_arrival_pct=None, fuel_on_arrival_l=None),
                              _fuel(0, 3, fuel_on_arrival_pct=None))),  # liters still a value
    ("V-8", plan_result, _fuel(0, 2, station_status="OPEN")),
    ("V-8", plan_result, _fuel(0, 0, station_status="UNKNOWN")),
    ("V-8", plan_result, _fuel(0, 3, refuel_planned=True)),
    # ---------------------------------------------------------------- V-9: AC(7) has its own test
    # ---------------------------------------------------------------- V-10 (S16)
    ("V-10", plan_result, _route(snapshot_id=None)),
    ("V-10", plan_result, _route(freeway_check="fail")),
    ("V-10", plan_result, _route(freeway_check=None)),
    ("V-10", plan_result, _route(engine_time_s=None)),
    ("V-10", plan_result, _route(leg_length_diff_pct=None)),
    ("V-10", plan_result, _route(leg_length_diff_flag=None)),
    ("V-10", plan_result, _route(leg_length_diff_pct=2.5)),  # flag stays false
    ("V-10", plan_result, _route(leg_length_diff_pct=2.0, leg_length_diff_flag=True)),
    ("V-10", plan_result, _route(turnaround_checkpoint_id=None)),
    ("V-10", plan_result, _set(("adopted_conditions", "route_request", "target_gpx_ref"), "ab" * 32)),
    ("V-10", one_way_result, _route(leg_length_diff_pct=1.0, leg_length_diff_flag=False)),
    ("V-10", one_way_result, _route(turnaround_checkpoint_id=cp(3))),
    ("V-10", target_gpx_result, _set(("adopted_conditions", "route_request", "target_gpx_ref"),
                                     None)),
    ("V-10", target_gpx_result, _route(snapshot_id=SNAP)),
    ("V-10", target_gpx_result, _route(freeway_check="pass")),
    ("V-10", target_gpx_result, _route(engine_time_s=3600)),
    ("V-10", target_gpx_result, _route(leg_length_diff_pct=1.0, leg_length_diff_flag=False)),
    ("V-10", trip_result, _route(snapshot_id=SNAP)),
    ("V-10", trip_result, _route(freeway_check="fail")),
    ("V-10", trip_result, _route(engine_time_s=3600)),
    ("V-10", trip_result, _set(("adopted_conditions", "route_request", "target_gpx_ref"), "ab" * 32)),
    # ---------------------------------------------------------------- V-11 (7.2; H-4)
    ("V-11", plan_result, _set(("candidates", 1, "plan_status"), "FEASIBLE")),
    ("V-11", plan_result, _set(("candidates", 0, "plan_status"), "CONDITIONAL")),
    ("V-11", infeasible_result, _set(("candidates", 2, "plan_status"), "CONDITIONAL")),
    ("V-11", plan_result, _seq(_rr_at(1, 1, "R2_BELOW_RESERVE"))),  # FAIL + UNKNOWN, CONDITIONAL
    # ---------------------------------------------------------------- V-12 (7.3)
    ("V-12", plan_result, _set(("recommended_plan_id",), "P0-20261121-0815")),  # CONDITIONAL
    ("V-12", plan_result, _set(("recommended_plan_id",), "P0-20261121-0900")),  # no candidate
    ("V-12", plan_result, lambda r: r["candidates"].append(candidate(0, "08:30"))),  # later FEASIBLE
    ("V-12", output_validation_error_result,
     _set(("recommended_plan_id",), "P0-20261121-0815")),
    ("V-12", plan_result, _seq(  # the recommended candidate is INFEASIBLE
        _set(("candidates", 0), candidate(0, "08:00", FAIL1_CODES, eta_safe="17:20")),
        _set(("candidates", 1), candidate(0, "08:15", FAIL1_CODES, eta_safe="17:20")))),
    ("V-12", infeasible_result, _seq(  # recommended from round 0 while round 1 is the last
        _set(("candidates", 0), candidate(0, "08:00")),
        _set(("result_kind",), "plan"), _set(("recommended_plan_id",), "P0-20261121-0800"),
        _set(("infeasibility_report",), None),
        _set(("explanation",), plan_result()["explanation"]))),
    ("V-12", infeasible_result, _set(("candidates", 2), candidate(1, "08:00"))),  # usable, last round
    # ---------------------------------------------------------------- V-13 (4.9)
    ("V-13", plan_result, _set(("candidates", 1, "plan_id"), "P0-20261121-0800")),
    ("V-13", plan_result, _set(("candidates", 1, "round_index"), 1)),
    ("V-13", infeasible_result, _set(("replan_rounds", 1, "round_index"), 2)),
    ("V-13", infeasible_result, _set(("replan_rounds", 0, "stop_reason"), "found")),
    ("V-13", infeasible_result, _set(("replan_rounds", 0, "changes"), [dict(REMOVE_BREAK)])),
    ("V-13", infeasible_result, _set(("replan_rounds", 0, "change_summary"), "取消在折返點的休息。")),
    ("V-13", infeasible_result, _set(("replan_rounds", 1, "changes"), [])),
    ("V-13", infeasible_result, _set(("replan_rounds", 1, "change_summary"), None)),
    # ---------------------------------------------------------------- V-14 (4.10)
    ("V-14", plan_result, _set(("explanation", "planner_text"), "合成的 Planner 說明。")),
    ("V-14", plan_result, _set(("explanation", "planner_text_status"), "attached")),
    ("V-14", plan_result, _seq(_set(("explanation", "planner_text_status"), "rejected"),
                               _set(("explanation", "planner_text"), "合成的 Planner 說明。"))),
    ("V-14", plan_result, _set(("explanation", "rule5"), rr("R5_UNTRACEABLE"))),
    ("V-14", plan_result, _set(("explanation", "rule5"), rr("R4_NO_EVENT"))),
    # ---------------------------------------------------------------- V-15 (4.5; H-4)
    ("V-15", plan_result, _set(("candidates", 0, "time_margin_s"), 19801)),
    ("V-15", plan_result, _set(("candidates", 0, "time_margin_s"), None)),
    ("V-15", plan_result, _set(("candidates", 0, "eta_safe_end"), None)),
    ("V-15", infeasible_result, _set(("candidates", 0, "time_margin_s"), 1200)),  # sign
    ("V-15", plan_result, _set(("candidates", 0, "eta_safe_end"), f"{DAY}T11:30:00.5+08:00")),
    # ---------------------------------------------------------------- V-16 (4.1)
    ("V-16", plan_result, _set(("adopted_conditions", "route_id"), "RS-ffffffffff")),
    ("V-16", plan_result, _set(("adopted_conditions", "breaks", 1, "after_checkpoint_id"),
                               cp(3, "RS-ffffffffff"))),
    ("V-16", plan_result, _set(("adopted_conditions", "refuel_stops", 0, "checkpoint_id"),
                               cp(2, "R01"))),
    ("V-16", plan_result, _set(("adopted_conditions", "breaks", 1, "after_checkpoint_id"), cp(2))),
    ("V-16", plan_result, lambda r: r["adopted_conditions"]["breaks"].pop(0)),  # stop, no break
    ("V-16", plan_result, lambda r: r["adopted_conditions"]["refuel_stops"].clear()),
    ("V-16", plan_result, lambda r: r["adopted_conditions"]["refuel_stops"].append(
        {"checkpoint_id": cp(2), "origin": "planner"})),
    ("V-16", plan_result, _set(("adopted_conditions", "breaks", 1, "purpose"), "refuel")),
    ("V-16", plan_result, _set(("adopted_conditions", "latest_arrival"), t("08:00"))),
    ("V-16", plan_result, _set(("adopted_conditions", "latest_arrival"), t("07:45"))),
    ("V-16", plan_result, _set(("adopted_conditions", "route_request", "via", 0, "entry_ref_id"),
                               "lm-1-east")),
    ("V-16", plan_result, _set(("adopted_conditions", "route_request", "origin", "entry_ref_id"),
                               "anchor-east")),
    ("V-16", route_error_result, lambda r: r["adopted_conditions"]["breaks"].append(
        {"after_checkpoint_id": cp(3), "duration_s": 900, "purpose": "rest", "origin": "free_text"})),
]


@pytest.mark.parametrize("vid,builder,mutate", VIOLATIONS,
                         ids=[f"{v[0]}-{i}" for i, v in enumerate(VIOLATIONS)])
def test_each_cross_check_rejects_its_violation(vid, builder, mutate):
    r = builder()
    assert validate_plan_response(r) == []
    mutate(r)
    assert "V-1" not in _ids(validate_plan_response(r)), "the case must be Schema-valid"
    _rejected(r, vid)


def test_every_cross_check_has_violation_cases():
    covered = {vid for vid, _, _ in VIOLATIONS} | {"V-9"}
    assert covered == {f"V-{n}" for n in range(2, 17)}


PASSES = [
    # (V-ID the case exercises, builder, mutation that keeps the object valid)
    ("V-2", route_error_result, lambda r: None),  # trip_type may be null only here
    ("V-2", infeasible_result, lambda r: None),
    ("V-3", evaluation_failed_result, lambda r: None),
    ("V-3", evaluation_failed_result, _set(("evaluation", "candidates_evaluated"), 0)),
    ("V-4", plan_result, _rr_at(1, 0, "R1_DUSK_UNAVAILABLE", "SOURCE_ERROR")),
    ("V-4", plan_result, _rr_at(1, 0, "R1_DUSK_UNAVAILABLE", "NO_SOURCE")),
    ("V-4", plan_result, _rr_at(1, 1, "R2_PROFILE_INCOMPLETE")),
    ("V-4", plan_result, _rr_at(1, 2, "R3_ETA_UNKNOWN")),
    ("V-5", plan_result, lambda r: r["evidence"].reverse()),
    ("V-5", route_error_result, lambda r: None),  # no evidence at all
    ("V-6", plan_result, _seq(_set(("adopted_conditions", "data_mode"), "live"),
                              _ev("EV-DUSK", source_type="live_api", snapshot_at=None,
                                  fetched_at=t("06:00")))),
    ("V-6", plan_result, _ev("EV-ROAD", version="road-scenario-1")),
    ("V-7", plan_result, _seq(_set(("adopted_conditions", "data_mode"), "live"),
                              _ev("EV-STATION", source_type="live_api", snapshot_at=None,
                                  fetched_at=t("06:00")))),
    ("V-8", plan_result, _seq(_fuel(0, 1, station_status="UNKNOWN"),  # the station keeps its value
                              _fuel(0, 2, fuel_on_arrival_pct=None, fuel_on_arrival_l=None),
                              _fuel(0, 3, fuel_on_arrival_pct=None, fuel_on_arrival_l=None))),
    ("V-8", plan_result, _fuel(0, 1, station_status="CLOSED", refuel_planned=False)),
    ("V-8", plan_result, _set(("candidates", 0, "fuel_plan", "checkpoints"), [])),
    ("V-10", plan_result, _route(leg_length_diff_pct=2.0, leg_length_diff_flag=False)),
    ("V-10", plan_result, _route(leg_length_diff_pct=2.1, leg_length_diff_flag=True)),
    ("V-10", plan_result, _route(ridden_share_pct=None, road_names=[], engine_time_s=0)),
    ("V-10", target_gpx_result, lambda r: None),
    ("V-10", trip_result, lambda r: None),
    ("V-10", one_way_result, lambda r: None),
    ("V-11", infeasible_result, lambda r: None),
    ("V-12", plan_result, _seq(_set(("candidates", 1), candidate(0, "08:15")),  # two FEASIBLE:
                               _set(("recommended_plan_id",), "P0-20261121-0815"))),  # the latest
    ("V-12", plan_result, lambda r: r["candidates"].append(  # same rank, same time: either one
        {**candidate(0, "08:00"), "plan_id": "P0-20261121-0800-b"})),
    ("V-12", plan_result, lambda r: r["candidates"].append(  # INFEASIBLE later one is ignored
        candidate(0, "09:00", FAIL1_CODES, eta_safe="17:20"))),
    ("V-13", infeasible_result, lambda r: None),
    ("V-14", plan_result, _seq(_set(("explanation", "planner_text_status"), "attached"),
                               _set(("explanation", "planner_text"), "合成的 Planner 說明。"))),
    ("V-14", plan_result, _set(("explanation", "planner_text_status"), "rejected")),
    ("V-15", infeasible_result, lambda r: None),  # negative margin
    ("V-15", plan_result, _seq(_set(("candidates", 0, "eta_safe_end"), f"{DAY}T16:59:59.5+08:00"),
                               _set(("candidates", 0, "time_margin_s"), 0))),
    ("V-15", plan_result, _seq(_set(("candidates", 0, "eta_safe_end"), f"{DAY}T17:00:00.5+08:00"),
                               _set(("candidates", 0, "time_margin_s"), -1))),
    ("V-15", plan_result, _seq(_set(("candidates", 0, "eta_safe_end"), None),
                               _set(("candidates", 0, "time_margin_s"), None))),
    ("V-16", plan_result, _set(("adopted_conditions", "route_request", "destination",
                                "entry_ref_id"), None)),
    ("V-16", plan_result, lambda r: (r["adopted_conditions"]["breaks"].pop(0),
                                     r["adopted_conditions"]["refuel_stops"].clear())),
]


@pytest.mark.parametrize("vid,builder,mutate", PASSES,
                         ids=[f"{v[0]}-{i}" for i, v in enumerate(PASSES)])
def test_each_cross_check_accepts_its_passing_case(vid, builder, mutate):
    r = builder()
    mutate(r)
    assert validate_plan_response(r) == []


def test_every_cross_check_has_a_passing_case():
    assert {vid for vid, _, _ in PASSES} | {"V-9"} == {f"V-{n}" for n in range(2, 17)}


def test_ac6_messages():
    r = plan_result()
    _rr_at(1, 0, "R1_DUSK_UNAVAILABLE", "MISSING_INPUT")(r)
    assert validate_plan_response(r) == [
        "V-4: candidates/1/rule_results/0/reason_class: "
        "not a reason class that TB-2 allows for the reason_code",
        "V-4: candidates/1/rule_results/0/manual_check_guidance: "
        "TB-3 has no guidance for the rule and reason class",
    ]
    r = plan_result()
    r["candidates"][1]["rule_results"][3]["manual_check_guidance"] = tables.guidance(4, "NO_SOURCE")[1:]
    assert validate_plan_response(r) == [
        "V-4: candidates/1/rule_results/3/manual_check_guidance: not the fixed guidance of TB-3"]


def test_cross_checks_run_only_on_a_schema_valid_object():
    r = plan_result()
    r["recommended_plan_id"] = None  # V-2
    r["created_at"] = "x"  # V-1
    assert _ids(validate_plan_response(r)) == {"V-1"}


# ================================================================ AC(7): V-9 (S10; H-2)


REJECTED_STRINGS = [
    "24.1234, 120.5678", "起點在 24.1234, 120.5678 附近", "120.5678 24.1234", "24.123/120.567",
    "24.123、120.567", "24.1234,120.5678", "-24.1234, -120.5678", "２４．１２３４，１２０．５６７８",
    "C:\\x.gpx", "C:\\x", "d:\\合成\\a.txt", "/home/x", "\\\\server\\share", " /home/x",
    "合成.gpx", "合成.GPX", "a.Gpx 檔", "／home／x",
]
ACCEPTED_STRINGS = [
    "台 9 線", "國道 3 號", "台 9 線 120.5 公里處", "12.5, 30.25", "24.12, 120.56", "24.1234",
    "124.1234, 120.5678", "95.1234, 100.5678", "路線約 84.0 公里。", "台 9 線/台 14 線",
    "合成 GPX 路線", "C: 合成", "https 合成", "請改用 Snapshot Mode。", "x/home",
]


@pytest.mark.parametrize("text", REJECTED_STRINGS, ids=repr)
@pytest.mark.parametrize("path", [("explanation", "text"), ("route", "road_names", 0),
                                  ("candidates", 1, "rule_results", 2, "reason"),
                                  ("adopted_conditions", "free_text"),
                                  ("evidence", 3, "coverage")],
                         ids=lambda p: "/".join(map(str, p)))
def test_v9_rejects_coordinates_gpx_and_paths(text, path):
    r = plan_result()
    _set(path, text)(r)
    messages = _rejected(r, "V-9")
    assert all(m.startswith(f"V-9: {'/'.join(map(str, path))}: ") for m in messages), messages


@pytest.mark.parametrize("text", ACCEPTED_STRINGS, ids=repr)
def test_v9_accepts_road_names_and_other_text(text):
    r = plan_result()
    r["explanation"]["text"] = text
    r["route"]["road_names"] = [text]
    assert validate_plan_response(r) == []


def test_v9_scans_clarifications_rule_results_and_evidence():
    c = clarification()
    c["questions"][1]["text"] = "休息地點 24.1234, 120.5678"
    assert validate_plan_response(c) == ["V-9: questions/1/text: contains a coordinate pair"]
    one = rr("R4_NO_EVENT")
    one["reason"] = "/home/x"
    assert validate_rule_result(one) == ["V-9: reason: starts like a file path"]
    ev = _evidence()[0]
    ev["source"] = "合成.gpx"
    assert validate_evidence(ev) == ["V-9: source: contains .gpx"]


def test_v9_names_each_problem():
    r = plan_result()
    r["explanation"]["text"] = "C:\\24.1234, 120.5678.gpx"
    assert validate_plan_response(r) == [
        "V-9: explanation/text: contains a coordinate pair",
        "V-9: explanation/text: contains .gpx",
        "V-9: explanation/text: starts like a file path",
    ]


# ================================================================ validate_rule_result, validate_evidence


def test_validate_rule_result():
    for code in tables.REASON_CODES:
        entry = tables.REASON_CODES[code]
        for reason_class in sorted(entry.reason_classes) or [None]:
            assert validate_rule_result(rr(code, reason_class)) == [], code
    bad = rr("R1_DUSK_UNAVAILABLE", "SOURCE_ERROR")
    bad["reason_class"] = "MISSING_INPUT"
    assert _ids(validate_rule_result(bad)) == {"V-4"}
    short = rr("R2_STATION_HOURS_UNKNOWN")
    short["manual_check_guidance"] = short["manual_check_guidance"][:-1]
    assert validate_rule_result(short) == [
        "V-4: manual_check_guidance: not the fixed guidance of TB-3"]
    unmapped = rr("R3_FORECAST_UNAVAILABLE")
    unmapped.update(reason_code="R3_AREA_UNMAPPED", reason_class="NO_SOURCE")
    assert validate_rule_result(unmapped) == []  # SPEC-WX WX-3: in TB-2, (3, NO_SOURCE) guidance
    unmapped.update(reason_code="R3_UNMAPPED")
    assert validate_rule_result(unmapped) == ["V-1: reason_code: not one of the allowed values"]
    extra = rr("R4_NO_EVENT")
    extra["overrun_s"] = 3
    assert validate_rule_result(extra) == ["V-1: (root): has a property that the Schema does not list"]
    assert validate_rule_result(None) == ["V-1: (root): wrong type, expected object"]


def test_validate_evidence():
    for ev in _evidence():
        assert validate_evidence(ev) == [], ev["evidence_id"]
    live = {**_evidence()[3], "source_type": "live_api", "snapshot_at": None, "fetched_at": t("06:00")}
    assert validate_evidence(live) == []
    eta_live = {**_evidence()[0], "source_type": "live_api", "built_at": None,
                "fetched_at": t("06:00")}
    assert validate_evidence(eta_live) == [
        "V-7: source_type: the pace table and the Rider Profile are never live_api"]
    sim = {**_evidence()[5], "simulated": False}
    assert validate_evidence(sim) == ["V-6: simulated: must be true exactly when source_type is simulated"]
    config = {**_evidence()[1], "version": None}
    assert validate_evidence(config) == ["V-6: version: must have a value for the source_type (TB-4)"]
    two = {**_evidence()[2], "built_at": t("06:00")}
    assert validate_evidence(two) == ["V-6: built_at: must be null for the source_type (TB-4)"]


# ================================================================ AC(8): no value in any message (DD-CON-2)

SENTINEL = "SENTINEL7731"


def _deep(builder, path, value):
    r = builder()
    _set(path, value)(r)
    return r


def _extra(builder, path, key, value):
    r = builder()
    target = r
    for k in path:
        target = target[k]
    target[key] = value
    return r


def _plan_result_with_sentinel_duplicates():
    r = plan_result()
    for i in (0, 1):
        r["candidates"][i]["plan_id"] = SENTINEL
    r["recommended_plan_id"] = SENTINEL
    return r


def _plan_result_with_sentinel_fuel():
    r = plan_result()
    _seq(_fuel(0, 1, station_status="UNKNOWN"), _fuel(0, 2, fuel_on_arrival_pct=7731.5))(r)
    return r


SENTINEL_CASES = [
    lambda: _extra(plan_result, (), SENTINEL, SENTINEL),
    lambda: _extra(plan_result, ("candidates", 0), SENTINEL, 7731),
    lambda: _extra(plan_result, ("candidates", 0, "fuel_plan", "checkpoints", 0), SENTINEL, None),
    lambda: _extra(plan_result, (), 7731, SENTINEL),
    lambda: _extra(plan_result, (), ("SENTINEL", 7731), 1),
    lambda: _deep(plan_result, ("result_kind",), SENTINEL),
    lambda: _deep(plan_result, ("adopted_conditions", "request_id"), SENTINEL + "\n"),
    lambda: _deep(plan_result, ("adopted_conditions", "route_id"), "RS-" + SENTINEL),
    lambda: _deep(plan_result, ("adopted_conditions", "plan_date"), "7731-02-30"),
    lambda: _deep(plan_result, ("created_at",), "7731-02-30T08:00:00+08:00"),
    lambda: _deep(plan_result, ("created_at",), SENTINEL),
    lambda: _deep(plan_result, ("adopted_conditions", "start_fuel_pct"), 7731),
    lambda: _deep(plan_result, ("adopted_conditions", "start_fuel_pct"), SENTINEL),
    lambda: _deep(plan_result, ("adopted_conditions", "start_fuel_pct"), float("nan")),
    lambda: _deep(plan_result, ("route", "ridden_share_pct"), 7731.5),
    lambda: _deep(plan_result, ("route", "ridden_share_pct"), -7731),
    lambda: _deep(plan_result, ("route", "distance_m"), -7731),
    lambda: _deep(plan_result, ("candidates", 0, "rule_results", 0, "reason_code"), "R3_" + SENTINEL),
    lambda: _deep(plan_result, ("candidates", 1, "rule_results", 3, "manual_check_guidance"),
                  SENTINEL),
    lambda: _deep(plan_result, ("candidates", 0, "rule_results", 0, "evidence_ids"),
                  ["EV-SENTINEL7731"]),
    lambda: _deep(plan_result, ("candidates", 0, "rule_results", 0, "evidence_ids"), [SENTINEL]),
    _plan_result_with_sentinel_duplicates,
    lambda: _deep(plan_result, ("recommended_plan_id",), SENTINEL),
    lambda: _deep(plan_result, ("explanation", "text"), SENTINEL + " 24.7731, 120.7731"),
    lambda: _deep(plan_result, ("explanation", "text"), "C:\\" + SENTINEL + ".gpx"),
    lambda: _deep(plan_result, ("explanation", "text"), "/" + SENTINEL),
    lambda: _deep(plan_result, ("candidates", 0, "time_margin_s"), 7731),
    lambda: _deep(plan_result, ("candidates", 0, "weather"), [{SENTINEL: 7731}]),
    lambda: _deep(plan_result, ("adopted_conditions", "conflicts", 0, "adopted"), SENTINEL),
    lambda: _deep(plan_result, ("route", "leg_length_diff_pct"), 7731.0),
    _plan_result_with_sentinel_fuel,
    lambda: _deep(plan_result, ("route", "route_evidence_id"), "EV-SENTINEL7731"),
    lambda: _deep(plan_result, ("adopted_conditions", "breaks", 1, "after_checkpoint_id"),
                  "RS-ffffffffff-CP77"),
    lambda: _deep(plan_result, ("candidates", 0, "fuel_plan", "checkpoints", 2, "checkpoint_id"),
                  "RS-ffffffffff-CP77"),
    lambda: _deep(plan_result, ("adopted_conditions", "route_request", "via", 0, "entry_ref_id"),
                  SENTINEL),
    lambda: _deep(plan_result, ("adopted_conditions", "route_request", "via", 0, "ref_id"),
                  SENTINEL + "\x00"),
    lambda: _deep(plan_result, ("evidence", 3, "fetched_at"), "7731-01-01T00:00:00+08:00"),
    lambda: _deep(plan_result, ("candidates", 0, "rule_results"), [SENTINEL]),
    lambda: _deep(route_error_result, ("route_error", "code"), SENTINEL),
    lambda: _deep(route_error_result, ("adopted_conditions", "route_id"), "RS-7731773177"),
    lambda: SENTINEL,
    lambda: 7731,
    lambda: [SENTINEL],
    lambda: {SENTINEL: 7731},
    lambda: {"questions": [{"topic": SENTINEL, "text": SENTINEL, "options": [SENTINEL, ""]}],
             "request_id": SENTINEL + "\n"},
    lambda: {**clarification(), SENTINEL: 1},
]




def _assert_no_sentinel(messages: list[str]) -> None:
    assert messages
    for m in messages:
        assert "SENTINEL" not in m and "7731" not in m, m


@pytest.mark.parametrize("make", SENTINEL_CASES, ids=[f"case-{i}" for i in range(len(SENTINEL_CASES))])
def test_messages_do_not_echo_the_checked_value(make):
    messages = validate_plan_response(make())
    _assert_no_sentinel(messages)


def test_rule_result_and_evidence_messages_do_not_echo_the_checked_value():
    cases = [
        (validate_rule_result, {**rr("R4_NO_EVENT"), "reason_code": SENTINEL}),
        (validate_rule_result, {**rr("R4_NO_EVENT"), SENTINEL: 7731}),
        (validate_rule_result, {**rr("R4_NO_SOURCE"), "manual_check_guidance": SENTINEL}),
        (validate_rule_result, {**rr("R4_NO_SOURCE"), "reason_class": SENTINEL}),
        (validate_rule_result, {**rr("R4_NO_EVENT"), "reason": "24.7731, 120.7731 " + SENTINEL}),
        (validate_rule_result, {**rr("R4_NO_EVENT"), "rule_id": 7731}),
        (validate_rule_result, SENTINEL),
        (validate_evidence, {**_evidence()[0], "source_type": SENTINEL}),
        (validate_evidence, {**_evidence()[0], "evidence_id": SENTINEL}),
        (validate_evidence, {**_evidence()[0], "snapshot_at": "7731-01-01T00:00:00+08:00"}),
        (validate_evidence, {**_evidence()[0], "source": "/" + SENTINEL}),
        (validate_evidence, {**_evidence()[5], "simulated": False, "source": SENTINEL}),
        (validate_evidence, [7731]),
    ]
    for function, obj in cases:
        _assert_no_sentinel(function(obj))


def test_no_function_raises_for_odd_input():
    odd = [None, True, 7731, 7731.5, float("nan"), SENTINEL, b"x", [], [None], {}, {None: None},
           {7731: SENTINEL}, set(), object(), {"result_kind": "plan"}, {"questions": None}]
    for obj in odd:
        for function in (validate_plan_response, validate_rule_result, validate_evidence):
            messages = function(obj)
            assert isinstance(messages, list) and messages, (function.__name__, obj)
            assert all(isinstance(m, str) and m.startswith("V-1: ") for m in messages)


def test_every_message_has_the_v_id_path_rule_shape():
    for vid, builder, mutate in VIOLATIONS:
        r = builder()
        mutate(r)
        _assert_shape(validate_plan_response(r))


# ================================================================ AC(9): imports, files, logging (CON-1 AC(6))


@pytest.mark.parametrize("name", ["schema.py", "validate.py"])
def test_con2_modules_pass_the_con1_static_checks(name):
    path = con1.PLAN_DIR / name
    assert path in con1._plan_modules()  # CON-1's parametrized checks cover the file too
    source = path.read_text(encoding="utf-8")
    assert con1._import_violations(con1._plan_imports(source, f"moto_copilot.plan.{path.stem}")) == []
    assert con1._io_violations(source) == []


def test_con2_imports_are_what_dd_con_1_allows():
    names = con1._plan_imports((con1.PLAN_DIR / "schema.py").read_text(encoding="utf-8"),
                               "moto_copilot.plan.schema")
    assert {n.rsplit(".", 1)[0] for n in names if n.startswith("moto_copilot.")} <= {
        "moto_copilot.contracts.schemas", "moto_copilot.plan.display", "moto_copilot.plan.tables",
        "moto_copilot.plan.texts", "moto_copilot.plan"}
    names = con1._plan_imports((con1.PLAN_DIR / "validate.py").read_text(encoding="utf-8"),
                               "moto_copilot.plan.validate")
    tops = {n.split(".")[0] for n in names}
    assert tops <= {"__future__", "copy", "math", "re", "unicodedata", "collections", "datetime",
                    "jsonschema", "moto_copilot"}


def test_importing_plan_loads_the_con2_modules_and_nothing_forbidden():
    code = (
        "import json, sys\n"
        "before = set(sys.modules)\n"
        "import moto_copilot.plan as plan\n"
        "r = plan.validate_plan_response(None)\n"
        "print(json.dumps({'added': sorted(set(sys.modules) - before), 'r': r}))\n"
    )
    env = {**os.environ, "PYTHONPATH": str(con1.SRC_DIR)}
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env,
                          check=True, cwd=con1.SRC_DIR)
    report = json.loads(done.stdout)
    added = set(report["added"])
    assert {"moto_copilot.plan.schema", "moto_copilot.plan.validate", "jsonschema"} <= added
    for name in added:
        assert not any(name == f or name.startswith(f + ".") for f in con1.RUNTIME_FORBIDDEN), name
    assert report["r"] == ["V-1: (root): wrong type, expected object"]


@pytest.mark.parametrize("name", ["schema.py", "validate.py"])
def test_con2_wording_follows_e7(name):
    source = (con1.PLAN_DIR / name).read_text(encoding="utf-8")
    assert con1._wording_violations(source, con1.SPEC_5_5) == []


def test_package_exports_the_con2_names():
    assert plan.validate_plan_response is V.validate_plan_response
    assert plan.validate_rule_result is V.validate_rule_result
    assert plan.validate_evidence is V.validate_evidence
    assert plan.schema is S and plan.validate is V
    for name in ("validate_plan_response", "validate_rule_result", "validate_evidence", "schema",
                 "validate"):
        assert name in plan.__all__


def test_the_number_and_integer_types():
    for value, integer, number in [(1, True, True), (-3, True, True), (1.0, False, True),
                                   (True, False, False), (False, False, False),
                                   (float("nan"), False, False), (float("inf"), False, False),
                                   (-math.inf, False, False), ("1", False, False),
                                   (None, False, False), (10 ** 30, True, True)]:
        assert V._is_integer(None, value) is integer, value
        assert V._is_number(None, value) is number, value


# ================================================================ correction of R1 cycle 1 (Issue #29)
# R1-29-01, R1-29-02, R1-29-03 (audit/issue-29-c1-r1.md) and R-29-1 to R-29-3
# (decision-20261120-issue29-qda.md; derivation-spec-con.md 13, CL-CON-1 and CL-CON-2).


def _frac(hms: str, fraction: str) -> str:
    return f"{DAY}T{hms}.{fraction}+08:00"


# ---------------------------------------------------------------- R1-29-01: exact times


def test_r1_29_01_reviewer_probes():
    """The four probes of the R1 record: fractions below one microsecond decide V-15, V-12, V-16."""
    r = plan_result()
    r["candidates"][0].update(time_limit=_frac("17:00:00", "0000001"),
                              eta_safe_end=_frac("17:00:00", "0000002"), time_margin_s=-1)
    assert validate_plan_response(r) == []
    r["candidates"][0]["time_margin_s"] = 0
    assert validate_plan_response(r) == [
        "V-15: candidates/0/time_margin_s: must be floor(time_limit - eta_safe_end) in seconds"]
    r = plan_result()
    r["candidates"][1] = candidate(0, "08:00")
    r["candidates"][0].update(departure_time=_frac("08:00:00", "0000001"), plan_id="P0-a")
    r["candidates"][1].update(departure_time=_frac("08:00:00", "0000002"), plan_id="P0-b")
    r["recommended_plan_id"] = "P0-a"
    assert validate_plan_response(r) == [
        "V-12: recommended_plan_id: the last round has a candidate that ranks higher (7.3)"]
    r["recommended_plan_id"] = "P0-b"
    assert validate_plan_response(r) == []
    r = plan_result()
    r["adopted_conditions"].update(earliest_departure=_frac("08:00:00", "0000001"),
                                   latest_arrival=_frac("08:00:00", "0000002"))
    assert validate_plan_response(r) == []
    r["adopted_conditions"]["latest_arrival"] = _frac("08:00:00", "00000010")  # equal value
    assert "V-16" in _ids(validate_plan_response(r))


@pytest.mark.parametrize("limit,eta,margin", [
    (_frac("17:00:00", "5"), _frac("17:00:00", "49999999999999999999"), 0),
    (_frac("17:00:00", "49999999999999999999"), _frac("17:00:00", "5"), -1),
    (_frac("17:00:01", "0"), _frac("17:00:00", "9" * 40), 0),
    (_frac("17:00:00", "9" * 40), _frac("17:00:01", "0"), -1),
    (_frac("17:00:00", "1" + "0" * 30), _frac("17:00:00", "1"), 0),  # equal fractions
    (t("17:00"), _frac("16:59:59", "0" * 30 + "1"), 0),
    (t("17:00"), _frac("17:00:00", "0" * 30 + "1"), -1),
    (f"{DAY}T00:00:00+08:00", "2026-11-20T23:59:59.5+08:00", 0),  # across midnight
    ("2026-11-22T17:00:00+08:00", t("16:59"), 86460),
])
def test_v15_floor_is_exact_for_any_fraction(limit, eta, margin):
    r = plan_result()
    r["candidates"][0].update(time_limit=limit, eta_safe_end=eta, time_margin_s=margin)
    assert validate_plan_response(r) == []
    r["candidates"][0]["time_margin_s"] = margin + 1
    assert _ids(validate_plan_response(r)) == {"V-15"}


def test_v12_v16_compare_long_fractions_exactly():
    long_a, long_b = "1" * 5000 + "1", "1" * 5000 + "2"  # longer than an int may be printed
    r = plan_result()
    r["candidates"][1] = candidate(0, "08:00")
    r["candidates"][0].update(departure_time=_frac("08:00:00", long_a), plan_id="P0-a")
    r["candidates"][1].update(departure_time=_frac("08:00:00", long_b), plan_id="P0-b")
    r["recommended_plan_id"] = "P0-a"
    assert _ids(validate_plan_response(r)) == {"V-12"}
    r["recommended_plan_id"] = "P0-b"
    assert validate_plan_response(r) == []
    r = plan_result()
    r["adopted_conditions"].update(earliest_departure=_frac("08:00:00", long_b),
                                   latest_arrival=_frac("08:00:00", long_a))
    assert _ids(validate_plan_response(r)) == {"V-16"}


def test_long_fractions_are_real_datetimes():
    r = plan_result()
    r["created_at"] = _frac("07:01:00", "7" * 6000)
    assert validate_plan_response(r) == []
    r["created_at"] = "2026-02-30T07:01:00." + "7" * 6000 + "+08:00"
    assert validate_plan_response(r) == ["V-1: created_at: not a real date or date and time"]


def test_instant_keys():
    assert V._instant(t("08:00")) == (V._instant(_frac("08:00:00", "000"))[0], "")
    assert V._instant(_frac("08:00:00", "10")) == V._instant(_frac("08:00:00", "1"))
    assert V._instant(_frac("08:00:00", "05")) < V._instant(_frac("08:00:00", "5"))
    assert V._instant(_frac("08:00:00", "12")) < V._instant(_frac("08:00:00", "2"))
    assert V._instant(_frac("08:00:00", "9" * 30)) < V._instant(t("08:00")[:16] + ":01+08:00")
    assert V._floor_seconds_between(t("08:00"), t("07:59")) == 60


# ---------------------------------------------------------------- R1-29-02: step_min is an int


@pytest.mark.parametrize("value,ok", [(15, True), (15.0, False), (True, False), ("15", False),
                                      (30, False), (None, False), (15.5, False)], ids=repr)
def test_r1_29_02_step_min_is_the_int_15(value, ok):
    r = plan_result()
    r["evaluation"]["step_min"] = value
    messages = validate_plan_response(r)
    if ok:
        assert messages == []
    else:
        assert messages and all(m.startswith("V-1: evaluation/step_min: ") for m in messages)
    assert validate_plan_response(json.loads(json.dumps(r))) == messages


def test_step_min_15_0_after_a_json_round_trip():
    r = plan_result()
    r["evaluation"]["step_min"] = 15.0
    again = json.loads(json.dumps(r))
    assert again["evaluation"]["step_min"] == 15.0
    assert validate_plan_response(again) == [
        "V-1: evaluation/step_min: wrong type, expected integer"]


# ---------------------------------------------------------------- R1-29-03: never raises


HUGE = 10 ** 5000


class _Hostile:
    """An object whose repr, str, equality and hash all raise."""

    def __repr__(self):
        raise RuntimeError("SENTINEL7731")

    __str__ = __repr__

    def __eq__(self, other):
        raise RuntimeError("SENTINEL7731")

    def __hash__(self):
        raise RuntimeError("SENTINEL7731")


def _nested(depth: int, leaf, kind=list):
    value = leaf
    for _ in range(depth):
        value = [value] if kind is list else {"k": value}
    return value


def _probe_objects():
    cases = []
    for path in [("created_at",), ("result_kind",), ("adopted_conditions", "start_fuel_pct"),
                 ("candidates", 0, "rule_results", 0, "rule_id"), ("route", "ridden_share_pct"),
                 ("evaluation", "step_min"), ("candidates", 0, "weather"),
                 ("adopted_conditions", "route_request", "via", 0, "kind")]:
        for value in (HUGE, -HUGE, _Hostile(), _nested(5000, 1), _nested(5000, 1, dict)):
            cases.append(_deep(plan_result, path, value))
    cases.append(_extra(plan_result, (), HUGE, 1))
    cases.append(_extra(plan_result, ("candidates", 0), HUGE, HUGE))
    cases.append(_extra(plan_result, (), "SENTINEL7731", _Hostile()))
    cases += [HUGE, -HUGE, _Hostile(), {HUGE: HUGE}, _nested(100000, 1), _nested(100000, 1, dict),
              {"questions": [{"topic": HUGE, "text": HUGE, "options": [HUGE]}], "request_id": HUGE},
              {**clarification(), "request_id": _Hostile()}]
    return cases


def test_r1_29_03_reviewer_probes():
    for function, obj, key in [(validate_plan_response, plan_result(), "created_at"),
                               (validate_rule_result, rr("R4_NO_EVENT"), "rule_id"),
                               (validate_evidence, _evidence()[0], "source")]:
        obj[key] = HUGE
        messages = function(obj)
        assert messages and all(m.startswith("V-1: ") for m in messages), function.__name__
        _assert_no_sentinel(messages)


def test_r1_29_03_no_public_validator_raises():
    rule_cases = [{**rr("R4_NO_EVENT"), key: value} for key in ("rule_id", "reason", "reason_code",
                                                              "evidence_ids")
                  for value in (HUGE, _Hostile(), _nested(5000, 1))]
    evidence_cases = [{**_evidence()[0], key: value} for key in ("source", "simulated", "built_at")
                      for value in (HUGE, _Hostile(), _nested(5000, 1, dict))]
    plan_cases = _probe_objects()
    for function, cases in [(validate_plan_response, plan_cases),
                            (validate_rule_result, rule_cases + plan_cases[-8:]),
                            (validate_evidence, evidence_cases + plan_cases[-8:])]:
        for obj in cases:
            messages = function(obj)
            assert isinstance(messages, list) and messages, function.__name__
            assert all(isinstance(m, str) and m.startswith("V-1: ") for m in messages)
            _assert_no_sentinel(messages)


def test_uncheckable_is_one_fixed_message():
    assert validate_plan_response(_nested(100000, 1)) == [V.UNCHECKABLE]
    assert V.UNCHECKABLE == "V-1: (root): the object cannot be checked against the Schema"
    for function in (validate_plan_response, validate_rule_result, validate_evidence):
        assert function.__name__ in function.__qualname__
        assert "Never raises" in function.__doc__


def test_a_huge_int_in_an_unbounded_field_is_checked_without_echo():
    r = plan_result()
    r["candidates"][0]["time_margin_s"] = HUGE
    assert validate_plan_response(r) == [
        "V-15: candidates/0/time_margin_s: must be floor(time_limit - eta_safe_end) in seconds"]
    r = plan_result()
    r["route"]["distance_m"] = HUGE
    assert validate_plan_response(r) == []


# ---------------------------------------------------------------- R-29-1: V-13 and CL-CON-1


def _three_round_infeasible(stop):
    r = infeasible_result()
    r["replan_rounds"][1]["stop_reason"] = None
    third = replan_round(2, stop=stop, best="INFEASIBLE", evaluated=1, changes=[dict(REMOVE_BREAK)])
    r["replan_rounds"].append(third)
    r["candidates"].append(candidate(2, "08:00", FAIL1_CODES, eta_safe="17:20"))
    r["infeasibility_report"]["representative"]["plan_id"] = "P2-20261121-0800"
    return r


def _stop(stop, k=-1):
    return lambda r: r["replan_rounds"][k].update(stop_reason=stop)


CL_CON_1_VIOLATIONS = [
    # (a) plan and output_validation_error end with found
    ("a", plan_result, _stop(None), "must be found for the result_kind"),
    ("a", plan_result, _stop("max_replans"), "must be found for the result_kind"),
    ("a", plan_result, _stop("no_valid_change"), "must be found for the result_kind"),
    ("a", output_validation_error_result, _stop(None), "must be found for the result_kind"),
    ("a", output_validation_error_result, _stop("not_materially_different"),
     "must be found for the result_kind"),
    # (b) infeasible: max_replans exactly with 3 rounds; the other two only with 1 or 2
    ("b", infeasible_result, _stop("max_replans"), "max_replans only after 3 rounds"),
    ("b", infeasible_result, _stop(None),
     "must be max_replans, no_valid_change or not_materially_different for the result_kind"),
    ("b", infeasible_result, _stop("found"),
     "must be max_replans, no_valid_change or not_materially_different for the result_kind"),
    ("b", lambda: _three_round_infeasible("no_valid_change"), lambda r: None,
     "after 3 rounds it must be max_replans"),
    ("b", lambda: _three_round_infeasible("not_materially_different"), lambda r: None,
     "after 3 rounds it must be max_replans"),
    # (c) evaluation_failed: null on every round
    ("c", evaluation_failed_result, _stop("found"),
     "must be null when result_kind is evaluation_failed"),
    ("c", evaluation_failed_result, _stop("no_valid_change"),
     "must be null when result_kind is evaluation_failed"),
    # (d) found needs a usable candidate in the last round
    ("d", plan_result, lambda r: [c.update(candidate(0, c["departure_time"][11:16], FAIL1_CODES,
                                                     eta_safe="17:20")) for c in r["candidates"]],
     "found needs a candidate that is not INFEASIBLE in the last round"),
    ("d", infeasible_result, _stop("found"),
     "found needs a candidate that is not INFEASIBLE in the last round"),
]


@pytest.mark.parametrize("part,builder,mutate,rule", CL_CON_1_VIOLATIONS,
                         ids=[f"{c[0]}-{i}" for i, c in enumerate(CL_CON_1_VIOLATIONS)])
def test_r_29_1_v13_rejects(part, builder, mutate, rule):
    r = builder()
    mutate(r)
    messages = validate_plan_response(r)
    k = len(r["replan_rounds"]) - 1
    assert f"V-13: replan_rounds/{k}/stop_reason: {rule}" in messages, messages
    _assert_shape(messages)


CL_CON_1_PASSES = [
    ("a", plan_result, lambda r: None),
    ("a", output_validation_error_result, lambda r: None),
    ("b", infeasible_result, lambda r: None),  # 2 rounds, no_valid_change
    ("b", infeasible_result, _stop("not_materially_different")),
    ("b", lambda: _three_round_infeasible("max_replans"), lambda r: None),
    ("b", lambda: {**infeasible_result(), "replan_rounds": [replan_round(
        0, stop="no_valid_change", best="INFEASIBLE", evaluated=2)],
        "candidates": infeasible_result()["candidates"][:2]}, lambda r: r[
        "infeasibility_report"]["representative"].update(plan_id="P0-20261121-0815")),
    ("c", evaluation_failed_result, lambda r: None),
    ("c", evaluation_failed_result, lambda r: r.update(  # stopped before the first candidate
        candidates=[], replan_rounds=[replan_round(0, best="NO_CANDIDATES", evaluated=0)],
        evaluation={**r["evaluation"], "candidates_evaluated": 0})),
    ("d", plan_result, lambda r: r["candidates"][1].update(  # one usable candidate is enough
        candidate(0, "08:15", FAIL1_CODES, eta_safe="17:20"))),
]


@pytest.mark.parametrize("part,builder,mutate", CL_CON_1_PASSES,
                         ids=[f"{c[0]}-{i}" for i, c in enumerate(CL_CON_1_PASSES)])
def test_r_29_1_v13_accepts(part, builder, mutate):
    r = builder()
    mutate(r)
    assert validate_plan_response(r) == []


def test_r_29_1_every_part_has_both_cases():
    assert {c[0] for c in CL_CON_1_VIOLATIONS} == {c[0] for c in CL_CON_1_PASSES} == set("abcd")


def test_r_29_1_earlier_rounds_stay_null():
    r = _three_round_infeasible("max_replans")
    r["replan_rounds"][1]["stop_reason"] = "no_valid_change"
    assert validate_plan_response(r) == [
        "V-13: replan_rounds/1/stop_reason: only the last round has a value"]


# ---------------------------------------------------------------- R-29-2: the three predicates


PREDICATE_CASES = [
    # text, has_coordinate_pair, has_gpx_name, starts_like_path
    ("24.1234, 120.5678", True, False, False),
    ("120.5678 24.1234", True, False, False),
    ("２４．１２３４，１２０．５６７８", True, False, False),
    ("24.123、120.567", True, False, False),
    ("12.5, 30.25", False, False, False),
    ("台 9 線 120.5 公里處", False, False, False),
    ("124.1234, 120.5678", False, False, False),
    ("ride.gpx", False, True, False),
    ("RIDE.GPX", False, True, False),
    ("合成．ＧＰＸ", False, True, False),
    ("合成 GPX 路線", False, False, False),
    ("/home/x", False, False, True),
    ("  /home/x", False, False, True),
    ("／home／x", False, False, True),
    ("\\\\server\\share", False, False, True),
    ("C:\\Users\\x", False, False, True),
    ("ｃ：＼x", False, False, True),
    ("C:/x", False, False, False),
    ("去程 /tmp/a 休息", False, False, False),
    ("x/home", False, False, False),
    ("台 9 線", False, False, False),
    ("國道 3 號", False, False, False),
    ("", False, False, False),
    ("C:\\24.1234, 120.5678.gpx", True, True, True),
]


@pytest.mark.parametrize("text,coordinate,gpx,path", PREDICATE_CASES, ids=repr)
def test_r_29_2_predicates(text, coordinate, gpx, path):
    assert plan.has_coordinate_pair(text) is coordinate
    assert plan.has_gpx_name(text) is gpx
    assert plan.starts_like_path(text) is path
    problems = (["contains a coordinate pair"] * coordinate + ["contains .gpx"] * gpx
                + ["starts like a file path"] * path)
    assert V._privacy_problems(text) == problems  # V-9 is these three, in this order


def test_r_29_2_predicates_apply_nfkc_themselves():
    import unicodedata
    for text, *_ in PREDICATE_CASES:
        norm = unicodedata.normalize("NFKC", text)
        for f in (plan.has_coordinate_pair, plan.has_gpx_name, plan.starts_like_path):
            assert f(text) is f(norm), (f.__name__, text)


def test_r_29_2_predicates_are_exported_and_reject_non_strings_without_echo():
    for name in ("has_coordinate_pair", "has_gpx_name", "starts_like_path"):
        function = getattr(plan, name)
        assert function is getattr(V, name) and name in plan.__all__
        for bad in (None, 7731, b"SENTINEL7731", ["SENTINEL7731"]):
            with pytest.raises(TypeError) as error:
                function(bad)
            assert str(error.value) == f"{name} takes a str"
            assert "SENTINEL" not in repr(error.value.args) and "7731" not in str(error.value)


def test_r_29_2_v9_calls_the_public_predicates(monkeypatch):
    calls = []
    for name in ("has_coordinate_pair", "has_gpx_name", "starts_like_path"):
        real = getattr(V, name)
        monkeypatch.setattr(V, name, lambda text, _r=real, _n=name: calls.append(_n) or _r(text))
    assert validate_plan_response(plan_result()) == []
    assert set(calls) == {"has_coordinate_pair", "has_gpx_name", "starts_like_path"}


# ---------------------------------------------------------------- R-29-3: TX_GUARD_FILE


DECISION_QDA = con1.ROOT / "docs" / "governance" / "records" / "decisions" / \
    "decision-20261120-issue29-qda.md"


def test_r_29_3_tx_guard_file_is_verbatim():
    row = next(line for line in DECISION_QDA.read_text(encoding="utf-8").splitlines()
               if line.startswith("| R-29-3 |"))
    quoted = re.findall(r"「([^」]+)」", row)
    assert quoted == [texts.TX_GUARD_FILE]
    assert texts.TX_GUARD_FILE == (
        "行程描述中有看起來像檔案名稱或檔案路徑的內容，系統沒有送出這段文字。"
        "請刪除這段內容後重新規劃；目標路線 GPX 請另外以檔案提供。")
    assert "{" not in texts.TX_GUARD_FILE and texts.TX_GUARD_FILE == texts.TX_GUARD_FILE.strip()


def test_r_29_3_tx_guard_file_follows_e7_and_the_other_texts_are_unchanged():
    assert con1._wording_violations(f'X = "{texts.TX_GUARD_FILE}"', con1.SPEC_5_5) == []
    assert con1._wording_violations((con1.PLAN_DIR / "texts.py").read_text(encoding="utf-8"),
                                    con1.WORDING_ALLOWED) == []
    public = {n for n in dir(texts) if n.isupper() and not n.startswith("_")}
    assert public - con1.TEXT_CONSTANT_NAMES == set()
    assert "TX_GUARD_FILE" in public
