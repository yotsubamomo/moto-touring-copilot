"""SPEC-VAL VAL-1 (Issue #30): RuleResult (RR-1), rules 1 and 4 (R1-1, R1-2, R4-1), plan status and
ranking (ST-1 to ST-6), and the evidence E-8 and E-9.

Every value here is invented: a synthetic plan day (2026-11-21), round clock times and the synthetic
PlanResult builders of tests/test_plan_con2.py. None of it is a place, a ride or a real forecast.
Expected values are worked out by hand from the Spec and written down before the call.
"""
from __future__ import annotations

import ast
import copy
import itertools
import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import jsonschema
import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
from moto_copilot import plan
from moto_copilot import validator
from moto_copilot.plan import schema as S
from moto_copilot.plan import tables
from moto_copilot.plan.texts import TX_REASON
from moto_copilot.validator import (
    CONDITIONAL,
    FEASIBLE,
    INFEASIBLE,
    NO_CANDIDATES,
    Rule1Outcome,
    RuleResultInvalid,
    best_status,
    evaluation_record,
    fail_counts,
    judge_rule1,
    judge_rule4,
    make_rule_result,
    plan_status,
    rank_key,
    recommend,
    representative_failure,
)
from moto_copilot.validator import results as results_module

VALIDATOR_DIR = con1.SRC_DIR / "moto_copilot" / "validator"
VAL1_FILES = ("__init__.py", "results.py", "rules.py", "status.py")

TZ8 = timezone(timedelta(hours=8))
DAY = date(2026, 11, 21)
SENTINEL = "SENTINEL7731"


def at(h: int, m: int, s: int = 0, us: int = 0, day: int = 21) -> datetime:
    return datetime(2026, 11, day, h, m, s, us, tzinfo=TZ8)


def ok(rr: dict) -> dict:
    """E-8: every RuleResult the validator returns passes plan.validate_rule_result."""
    assert plan.validate_rule_result(rr) == []
    return rr


def r1(**overrides) -> Rule1Outcome:
    kwargs = dict(eta_status="ok", eta_safe_end=at(16, 0), latest_arrival=at(17, 0),
                  civil_dusk=at(17, 10), dusk_unknown_class=None, trip_type="one_way",
                  eta_unknown_detail=None, evidence_ids=["EV-ETA", "EV-DUSK"])
    kwargs.update(overrides)
    out = judge_rule1(**kwargs)
    assert isinstance(out, Rule1Outcome)
    ok(out.rule_result)
    return out


def r4(**overrides) -> dict:
    kwargs = dict(source_available=True, n_events=0, plan_date=DAY, evidence_ids=["EV-ROAD"])
    kwargs.update(overrides)
    return ok(judge_rule4(**kwargs))


def _chain_text(exc: BaseException) -> str:
    """The message, args and repr of an exception and of every exception in its chain."""
    parts, seen = [], set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        parts += [str(exc), repr(exc.args), repr(exc)]
        exc = exc.__cause__ or exc.__context__
    return "\n".join(parts)


# ================================================================ AC(1) rule 1 (R1-1, R1-2; 5.2)

DETAIL = "高曲率（連續彎道）的路段配速資料還差 2 個路段"


def test_rule1_pass():
    out = r1()
    assert out.rule_result == {
        "rule_id": 1, "result": "PASS", "reason_class": None, "reason_code": "R1_WITHIN_LIMIT",
        "reason": "保守抵達時間 16:00 不晚於時間限制 17:00。", "evidence_ids": ["EV-ETA", "EV-DUSK"],
        "manual_check_guidance": None}
    assert out.time_limit == at(17, 0)
    assert out.time_margin_s == 3600


def test_rule1_fail_over_latest_arrival():
    out = r1(eta_safe_end=at(17, 20))
    assert out.rule_result["result"] == "FAIL"
    assert out.rule_result["reason_code"] == "R1_OVER_LATEST_ARRIVAL"
    assert out.rule_result["reason"] == "保守抵達時間 17:20 晚於最晚抵達終點時間 17:00。"
    assert out.rule_result["reason_class"] is None and out.rule_result["manual_check_guidance"] is None
    assert out.time_limit == at(17, 0) and out.time_margin_s == -1200


def test_rule1_fail_over_civil_dusk():
    out = r1(eta_safe_end=at(16, 50), civil_dusk=at(16, 40))
    assert out.rule_result["result"] == "FAIL"
    assert out.rule_result["reason_code"] == "R1_OVER_CIVIL_DUSK"
    assert out.rule_result["reason"] == "保守抵達時間 16:50 晚於民用暮光終 16:40。"
    assert out.time_limit == at(16, 40) and out.time_margin_s == -600


@pytest.mark.parametrize("reason_class", ["SOURCE_ERROR", "NO_SOURCE"])
def test_rule1_unknown_dusk_unavailable(reason_class):
    out = r1(eta_safe_end=at(16, 30), civil_dusk=None, dusk_unknown_class=reason_class,
             evidence_ids=["EV-ETA"])
    rr = out.rule_result
    assert (rr["result"], rr["reason_code"], rr["reason_class"]) == (
        "UNKNOWN", "R1_DUSK_UNAVAILABLE", reason_class)
    assert rr["reason"] == "取不到民用暮光終的資料；保守抵達時間 16:30 不晚於最晚抵達終點時間 17:00。"
    assert rr["manual_check_guidance"] == "查詢當日的民用暮光終時間，確認保守抵達時間在天黑之前。"
    assert out.time_limit == at(17, 0) and out.time_margin_s == 1800  # 7.6: latest arrival


@pytest.mark.parametrize("dusk, cls", [(at(17, 10), None), (None, "NO_SOURCE"), (None, "SOURCE_ERROR")])
def test_rule1_unknown_eta(dusk, cls):
    out = r1(eta_status="unknown", eta_safe_end=None, eta_unknown_detail=DETAIL, civil_dusk=dusk,
             dusk_unknown_class=cls, evidence_ids=["EV-ETA"])
    rr = out.rule_result
    assert (rr["result"], rr["reason_code"], rr["reason_class"]) == (
        "UNKNOWN", "R1_ETA_UNKNOWN", "UPSTREAM_UNKNOWN")
    assert rr["reason"] == f"無法估計抵達時間：{DETAIL}。"
    assert rr["manual_check_guidance"] == (
        "系統無法估計抵達時間，這條規則無法判定。請自行估計騎乘時間後再決定是否出發。")
    assert out.time_margin_s is None
    assert out.time_limit == (at(17, 0) if dusk is None else min(dusk, at(17, 0)))


@pytest.mark.parametrize("reason_class", ["SOURCE_ERROR", "NO_SOURCE"])
def test_d8_unknown_dusk_and_over_latest_arrival_is_fail(reason_class):
    """D8 (DESIGN §8 item 8; Q17): FAIL comes before UNKNOWN."""
    out = r1(eta_safe_end=at(17, 0, 1), civil_dusk=None, dusk_unknown_class=reason_class)
    assert out.rule_result["result"] == "FAIL"
    assert out.rule_result["reason_code"] == "R1_OVER_LATEST_ARRIVAL"
    assert out.time_limit == at(17, 0) and out.time_margin_s == -1


def test_d16_round_trip_is_judged_on_the_return_to_the_start():
    """D16 (DESIGN §8 item 16): a synthetic round-trip ETA. The turnaround (after segment 2) is
    reached at 15:40 conservatively, inside the limit; the end (the starting point) at 17:25, after
    it. eta_safe_end is the last segment's eta_safe, as the candidate field defines it (4.5)."""
    eta_rows = [{"seg_index": i, "eta_safe": at(*hm)} for i, hm in
                enumerate([(14, 10), (15, 0), (15, 40), (16, 30), (17, 25)])]
    turnaround_arrival = eta_rows[2]["eta_safe"]
    latest = at(17, 0)
    assert turnaround_arrival <= latest  # the turnaround alone would pass
    out = r1(trip_type="round_trip", eta_safe_end=eta_rows[-1]["eta_safe"], latest_arrival=latest,
             civil_dusk=at(17, 15))
    rr = out.rule_result
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R1_OVER_LATEST_ARRIVAL")
    assert rr["reason"] == "保守抵達時間 17:25 晚於最晚回到出發點時間 17:00。"
    assert out.time_margin_s == -1500
    # The turnaround's arrival given as eta_safe_end would pass: rule 1 depends on what it is given,
    # and the caller gives the end.
    assert r1(trip_type="round_trip", eta_safe_end=turnaround_arrival, latest_arrival=latest,
              civil_dusk=at(17, 15)).rule_result["result"] == "PASS"


@pytest.mark.parametrize("eta, latest, dusk, code", [
    (at(17, 0), at(17, 0), at(17, 30), "R1_WITHIN_LIMIT"),           # equal to the latest arrival
    (at(16, 40), at(17, 0), at(16, 40), "R1_WITHIN_LIMIT"),          # equal to the civil dusk
    (at(17, 0), at(17, 0), at(17, 0), "R1_WITHIN_LIMIT"),            # equal to both
    (at(17, 0, 0, 1), at(17, 0), at(17, 30), "R1_OVER_LATEST_ARRIVAL"),  # one microsecond over
    (at(16, 40, 0, 1), at(17, 0), at(16, 40), "R1_OVER_CIVIL_DUSK"),
    (at(17, 30), at(17, 0), at(16, 40), "R1_OVER_LATEST_ARRIVAL"),   # over both: latest arrival first
])
def test_rule1_boundaries(eta, latest, dusk, code):
    assert r1(eta_safe_end=eta, latest_arrival=latest, civil_dusk=dusk).rule_result["reason_code"] == code


def test_rule1_equal_to_latest_arrival_with_unknown_dusk_is_unknown_not_pass_or_fail():
    out = r1(eta_safe_end=at(17, 0), civil_dusk=None, dusk_unknown_class="NO_SOURCE")
    assert out.rule_result["result"] == "UNKNOWN" and out.time_margin_s == 0


@pytest.mark.parametrize("cls", [None, "MISSING_INPUT", "UPSTREAM_UNKNOWN", "", "no_source", 1])
def test_unknown_dusk_without_an_allowed_class_is_an_error(cls):
    with pytest.raises(ValueError):
        judge_rule1(eta_status="ok", eta_safe_end=at(16, 0), latest_arrival=at(17, 0),
                    civil_dusk=None, dusk_unknown_class=cls, trip_type="one_way",
                    eta_unknown_detail=None, evidence_ids=[])


def test_unknown_dusk_without_a_class_is_an_error_even_when_the_eta_is_unknown():
    with pytest.raises(ValueError):
        judge_rule1(eta_status="unknown", eta_safe_end=None, latest_arrival=at(17, 0),
                    civil_dusk=None, dusk_unknown_class=None, trip_type="one_way",
                    eta_unknown_detail=DETAIL, evidence_ids=[])


def test_known_dusk_with_a_class_is_an_error():
    with pytest.raises(ValueError):
        r1(dusk_unknown_class="NO_SOURCE")


@pytest.mark.parametrize("eta, latest, dusk, margin", [
    (at(16, 59, 59, 999999), at(17, 0), at(18, 0), 0),         # 0.000001 s: floor is 0
    (at(16, 59, 58, 500000), at(17, 0), at(18, 0), 1),         # 1.5 s -> 1
    (at(16, 0, 0, 1), at(17, 0), at(18, 0), 3599),             # 3599.999999 s -> 3599
    (at(17, 0, 0, 1), at(17, 0), at(18, 0), -1),               # -0.000001 s -> -1
    (at(17, 0, 0, 500000), at(17, 0), at(18, 0), -1),          # -0.5 s -> -1
    (at(17, 0, 1), at(17, 0), at(18, 0), -1),
    (at(17, 0, 1, 1), at(17, 0), at(18, 0), -2),               # -1.000001 s -> -2
    (at(17, 0, 0, 250000, day=23), at(17, 0), at(18, 0), -172801),  # two days later
    (at(16, 10, 30, 900000), at(17, 0), at(16, 40), 1769),     # the limit is the dusk
])
def test_r1_2_time_margin_is_the_exact_floor(eta, latest, dusk, margin):
    out = r1(eta_safe_end=eta, latest_arrival=latest, civil_dusk=dusk)
    assert out.time_margin_s == margin and type(out.time_margin_s) is int
    assert out.time_limit == min(latest, dusk)


def test_r1_2_other_timezones_give_the_same_instants():
    utc = timezone.utc
    out = r1(eta_safe_end=datetime(2026, 11, 21, 8, 30, tzinfo=utc),            # 16:30 +08:00
             latest_arrival=datetime(2026, 11, 21, 9, 0, tzinfo=utc),            # 17:00 +08:00
             civil_dusk=datetime(2026, 11, 21, 18, 40, tzinfo=timezone(timedelta(hours=10))))
    assert out.time_limit == at(16, 40) and out.time_margin_s == 600
    assert out.rule_result["reason"] == "保守抵達時間 16:30 不晚於時間限制 16:40。"  # DF-1 in +08:00


NAIVE = datetime(2026, 11, 21, 16, 0)


@pytest.mark.parametrize("field", ["eta_safe_end", "latest_arrival", "civil_dusk"])
def test_r1_2_a_time_without_timezone_is_an_error(field):
    with pytest.raises(ValueError):
        r1(**{field: NAIVE})


@pytest.mark.parametrize("field", ["eta_safe_end", "latest_arrival", "civil_dusk"])
@pytest.mark.parametrize("value", ["2026-11-21T16:00:00+08:00", DAY, 1_700_000_000])
def test_rule1_times_must_be_datetimes(field, value):
    with pytest.raises(TypeError):
        r1(**{field: value})


@pytest.mark.parametrize("overrides", [
    dict(eta_status="OK"), dict(eta_status=None), dict(eta_status=""), dict(eta_status=["ok"]),
    dict(eta_safe_end=None),                                   # ok without an ETA
    dict(eta_unknown_detail=DETAIL),                           # ok with an unknown detail
    dict(eta_status="unknown", eta_unknown_detail=DETAIL),     # unknown with an ETA
    dict(eta_status="unknown", eta_safe_end=None),             # unknown without a detail
    dict(eta_status="unknown", eta_safe_end=None, eta_unknown_detail=""),
    dict(trip_type="loop"), dict(trip_type=None), dict(trip_type=["one_way"]),
    dict(evidence_ids="EV-ETA"), dict(evidence_ids=["EV-ETA", "EV-ETA"]), dict(evidence_ids=None),
    dict(evidence_ids={"EV-ETA"}),
])
def test_rule1_malformed_input_is_an_error(overrides):
    with pytest.raises((TypeError, ValueError)):
        r1(**overrides)


def test_rule1_bad_evidence_id_fails_the_self_check():
    with pytest.raises(RuleResultInvalid):
        r1(evidence_ids=["ev-eta"])


def test_rule1_does_not_change_its_inputs_and_returns_new_lists():
    evidence = ["EV-ETA", "EV-DUSK"]
    out = r1(evidence_ids=evidence)
    assert evidence == ["EV-ETA", "EV-DUSK"]
    assert out.rule_result["evidence_ids"] == evidence and out.rule_result["evidence_ids"] is not evidence


def test_rule1_every_code_is_reachable_and_valid():
    seen = {r1().rule_result["reason_code"],
            r1(eta_safe_end=at(17, 20)).rule_result["reason_code"],
            r1(eta_safe_end=at(17, 5), civil_dusk=at(17, 1), latest_arrival=at(17, 30)).rule_result["reason_code"],
            r1(civil_dusk=None, dusk_unknown_class="NO_SOURCE").rule_result["reason_code"],
            r1(eta_status="unknown", eta_safe_end=None, eta_unknown_detail=DETAIL).rule_result["reason_code"]}
    assert seen == {c for c, e in tables.REASON_CODES.items() if e.rule_id == 1}


# ================================================================ AC(2) rule 4 (R4-1)


def test_rule4_pass_with_a_source_and_no_event():
    rr = r4()
    assert rr == {"rule_id": 4, "result": "PASS", "reason_class": None, "reason_code": "R4_NO_EVENT",
                  "reason": "事件來源中沒有這條路線在 2026-11-21 的封閉或管制事件。",
                  "evidence_ids": ["EV-ROAD"], "manual_check_guidance": None}


@pytest.mark.parametrize("n", [1, 3])
def test_rule4_fail_with_events(n):
    rr = r4(n_events=n)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R4_ROAD_EVENT")
    assert rr["reason"] == f"路線上有 {n} 筆封閉或管制事件。"


def test_rule4_unknown_without_a_source_is_not_pass():
    rr = r4(source_available=False, evidence_ids=[])
    assert rr["result"] == "UNKNOWN" and rr["result"] != "PASS"
    assert (rr["reason_code"], rr["reason_class"]) == ("R4_NO_SOURCE", "NO_SOURCE")
    assert rr["reason"] == "沒有可用的路況事件來源。" and rr["evidence_ids"] == []
    assert rr["manual_check_guidance"] == "出發前到公路主管機關的路況資訊，確認沿線有沒有封閉或管制。"


@pytest.mark.parametrize("evidence", [["EV-ROAD"], ("EV-ROAD",)])
def test_rule4_no_source_with_evidence_is_an_error(evidence):
    with pytest.raises(ValueError):
        judge_rule4(source_available=False, n_events=0, plan_date=DAY, evidence_ids=evidence)


def test_rule4_no_source_with_events_is_an_error():
    with pytest.raises(ValueError):
        judge_rule4(source_available=False, n_events=1, plan_date=DAY, evidence_ids=[])


@pytest.mark.parametrize("overrides", [
    dict(source_available=1), dict(source_available=None), dict(source_available="yes"),
    dict(n_events=True), dict(n_events=1.0), dict(n_events=-1), dict(n_events=None),
    dict(plan_date=datetime(2026, 11, 21, 8, 0, tzinfo=TZ8)), dict(plan_date="2026-02-30"),
    dict(plan_date="2026/11/21"), dict(plan_date="2026-11-21\n"), dict(plan_date=None),
    dict(evidence_ids="EV-ROAD"), dict(evidence_ids=["EV-ROAD", "EV-ROAD"]),
])
def test_rule4_malformed_input_is_an_error(overrides):
    with pytest.raises((TypeError, ValueError)):
        r4(**overrides)


def test_rule4_plan_date_as_a_string():
    assert r4(plan_date="2026-11-21")["reason"] == r4()["reason"]


# ================================================================ AC(3) RR-1 (S4, S5)

CLASSES_BY_CODE = {code: sorted(e.reason_classes) for code, e in tables.REASON_CODES.items()}
ALL_CODE_CLASS = [(code, cls) for code, classes in CLASSES_BY_CODE.items() for cls in (classes or [None])]
# 5.3, word for word (S4); the same texts are checked against SPEC-001 in test_plan_con1.
GUIDE = {
    (1, "SOURCE_ERROR"): "查詢當日的民用暮光終時間，確認保守抵達時間在天黑之前。",
    (1, "NO_SOURCE"): "查詢當日的民用暮光終時間，確認保守抵達時間在天黑之前。",
    (2, "NO_SOURCE"): "出發前確認這個加油站當天的營業時間，或先在起點加滿。",
    (2, "MISSING_INPUT"): "在 Rider Profile 補上油箱容量與平均油耗後重新規劃。",
    (3, "OUT_OF_COVERAGE"): "出發前查看氣象署的最新預報，確認抵達時段的降雨機率。",
    (3, "SOURCE_ERROR"): "出發前查看氣象署的最新預報，確認抵達時段的降雨機率。",
    (3, "NO_SOURCE"): "出發前查看氣象署的最新預報，確認抵達時段的降雨機率。",  # R3_AREA_UNMAPPED (WX-3)
    (4, "NO_SOURCE"): "出發前到公路主管機關的路況資訊，確認沿線有沒有封閉或管制。",
    (1, "UPSTREAM_UNKNOWN"): "系統無法估計抵達時間，這條規則無法判定。請自行估計騎乘時間後再決定是否出發。",
    (2, "UPSTREAM_UNKNOWN"): "系統無法估計抵達時間，這條規則無法判定。請自行估計騎乘時間後再決定是否出發。",
    (3, "UPSTREAM_UNKNOWN"): "系統無法估計抵達時間，這條規則無法判定。請自行估計騎乘時間後再決定是否出發。",
}


@pytest.fixture
def no_backstop(monkeypatch):
    """Turns off the DD-VAL-4 self-check, so a test shows that RR-1's own checks reject the input."""
    monkeypatch.setattr(results_module, "validate_rule_result", lambda obj: [])


def mk(code: str, reason_class=None, evidence=("EV-ETA",)) -> dict:
    entry = tables.REASON_CODES[code]
    if entry.result == "UNKNOWN" and reason_class is None:
        reason_class = CLASSES_BY_CODE[code][0]
    return ok(make_rule_result(entry.rule_id, code, "合成的判定原因。", list(evidence), reason_class))


def test_the_table_has_22_codes():
    # R1_DUSK_UNAVAILABLE has two classes; R3_AREA_UNMAPPED is added by SPEC-WX WX-3
    assert len(ALL_CODE_CLASS) == 23 and len(CLASSES_BY_CODE) == 22


@pytest.mark.parametrize("code, cls", ALL_CODE_CLASS)
def test_s4_s5_every_code_and_class(code, cls):
    entry = tables.REASON_CODES[code]
    rr = ok(make_rule_result(entry.rule_id, code, "合成的判定原因。", ["EV-ETA"], cls))
    assert list(rr) == ["rule_id", "result", "reason_class", "reason_code", "reason", "evidence_ids",
                        "manual_check_guidance"]
    assert (rr["rule_id"], rr["result"], rr["reason_code"]) == (entry.rule_id, entry.result, code)
    if entry.result == "UNKNOWN":
        assert rr["reason_class"] == cls
        assert rr["manual_check_guidance"] == GUIDE[(entry.rule_id, cls)]
    else:
        assert rr["reason_class"] is None and rr["manual_check_guidance"] is None


@pytest.mark.parametrize("code", ["R3_UNMAPPED", "R9_ANYTHING", "r1_within_limit", "", None, 1,
                                  ("R1_WITHIN_LIMIT",)])
def test_a_code_not_in_tb2_is_an_error(code):
    with pytest.raises(ValueError):
        make_rule_result(3 if code == "R3_UNMAPPED" else 1, code, "合成。", [], "NO_SOURCE")


@pytest.mark.parametrize("rule_id, code", [(2, "R1_WITHIN_LIMIT"), (5, "R4_NO_EVENT"), (0, "R1_WITHIN_LIMIT")])
def test_a_rule_that_is_not_the_codes_rule_is_an_error(rule_id, code, no_backstop):
    with pytest.raises(ValueError) as info:
        make_rule_result(rule_id, code, "合成。", [])
    assert not isinstance(info.value, RuleResultInvalid)


@pytest.mark.parametrize("rule_id", [True, 1.0, "1", None])
def test_rule_id_must_be_an_int(rule_id):
    with pytest.raises(TypeError):
        make_rule_result(rule_id, "R1_WITHIN_LIMIT", "合成。", [])


@pytest.mark.parametrize("code, cls", [
    ("R1_DUSK_UNAVAILABLE", "MISSING_INPUT"), ("R1_DUSK_UNAVAILABLE", "UPSTREAM_UNKNOWN"),
    ("R1_ETA_UNKNOWN", "NO_SOURCE"), ("R2_STATION_HOURS_UNKNOWN", "MISSING_INPUT"),
    ("R2_PROFILE_INCOMPLETE", "NO_SOURCE"), ("R3_OUT_OF_COVERAGE", "SOURCE_ERROR"),
    ("R4_NO_SOURCE", "SOURCE_ERROR"), ("R4_NO_SOURCE", "UNKNOWN_CLASS"), ("R4_NO_SOURCE", ""),
    ("R4_NO_SOURCE", None),                                    # UNKNOWN without a class
    ("R1_WITHIN_LIMIT", "NO_SOURCE"), ("R4_ROAD_EVENT", "NO_SOURCE"),  # PASS/FAIL with a class
    ("R5_TRACEABLE", "NO_SOURCE"),
])
def test_a_reason_class_that_does_not_fit_the_code_is_an_error(code, cls, no_backstop):
    """RR-1 rejects the class itself, before the DD-VAL-4 self-check (disabled here) would."""
    entry = tables.REASON_CODES[code]
    with pytest.raises(ValueError) as info:
        make_rule_result(entry.rule_id, code, "合成。", [], cls)
    assert not isinstance(info.value, RuleResultInvalid)


@pytest.mark.parametrize("reason, error", [("", ValueError), (None, TypeError), (1, TypeError),
                                           (["合成。"], TypeError)])
def test_reason_must_be_a_non_empty_str(reason, error):
    with pytest.raises(error):
        make_rule_result(1, "R1_WITHIN_LIMIT", reason, [])


@pytest.mark.parametrize("evidence, error", [
    ("EV-ETA", TypeError), (b"EV-ETA", TypeError), ({"EV-ETA"}, TypeError), ({"EV-ETA": 1}, TypeError),
    (None, TypeError), (["EV-ETA", 1], TypeError), (["EV-ETA", "EV-DUSK", "EV-ETA"], ValueError),
])
def test_evidence_ids_must_be_an_ordered_list_without_repeats(evidence, error):
    with pytest.raises(error):
        make_rule_result(1, "R1_WITHIN_LIMIT", "合成。", evidence)


def test_evidence_ids_keep_the_given_order_in_a_new_list():
    given = ("EV-DUSK", "EV-ETA")
    rr = mk("R1_WITHIN_LIMIT", evidence=given)
    assert rr["evidence_ids"] == ["EV-DUSK", "EV-ETA"] and isinstance(rr["evidence_ids"], list)
    source = ["EV-ROAD"]
    rr = make_rule_result(4, "R4_NO_EVENT", "合成。", source)
    rr["evidence_ids"].append("EV-ETA")
    assert source == ["EV-ROAD"]


@pytest.mark.parametrize("reason, evidence", [
    ("位置 24.1234, 120.5678 附近。", ["EV-ETA"]),        # V-9 in the reason
    ("合成。", ["EV-eta"]),                               # evidence ID pattern (V-1)
    ("合成。", ["XX-ETA"]),
])
def test_dd_val_4_the_self_check_rejects(reason, evidence):
    with pytest.raises(RuleResultInvalid) as info:
        make_rule_result(1, "R1_WITHIN_LIMIT", reason, evidence)
    assert info.value.violations and all(m.startswith("V-") for m in info.value.violations)
    assert "24.1234" not in _chain_text(info.value)


def test_dd_val_4_the_self_check_is_always_called(monkeypatch):
    calls = []

    def fake(obj):
        calls.append(copy.deepcopy(obj))
        return ["V-4: reason_code: synthetic violation"]

    monkeypatch.setattr(results_module, "validate_rule_result", fake)
    with pytest.raises(RuleResultInvalid):
        make_rule_result(1, "R1_WITHIN_LIMIT", "合成。", [])
    with pytest.raises(RuleResultInvalid):
        judge_rule4(source_available=False, n_events=0, plan_date=DAY, evidence_ids=[])
    assert len(calls) == 2 and calls[1]["reason_code"] == "R4_NO_SOURCE"


# ================================================================ AC(4) ST-1 (7.2; D7)

REP = {  # one code of each result for each of rules 1 to 4
    1: {"PASS": "R1_WITHIN_LIMIT", "FAIL": "R1_OVER_CIVIL_DUSK", "UNKNOWN": "R1_DUSK_UNAVAILABLE"},
    2: {"PASS": "R2_FUEL_OK", "FAIL": "R2_BELOW_RESERVE", "UNKNOWN": "R2_STATION_HOURS_UNKNOWN"},
    3: {"PASS": "R3_NO_ALERT_IN_RANGE", "FAIL": "R3_ALERT_IN_RANGE", "UNKNOWN": "R3_FORECAST_UNAVAILABLE"},
    4: {"PASS": "R4_NO_EVENT", "FAIL": "R4_ROAD_EVENT", "UNKNOWN": "R4_NO_SOURCE"},
}


def rules_for(results: tuple[str, str, str, str]) -> list[dict]:
    return [mk(REP[k + 1][res], evidence=() if REP[k + 1][res] == "R4_NO_SOURCE" else ("EV-ETA",))
            for k, res in enumerate(results)]


@pytest.mark.parametrize("results", list(itertools.product(("PASS", "FAIL", "UNKNOWN"), repeat=4)),
                         ids="-".join)
def test_st1_every_combination(results):
    expected = "INFEASIBLE" if "FAIL" in results else "CONDITIONAL" if "UNKNOWN" in results else "FEASIBLE"
    rules = rules_for(results)
    assert plan_status(rules) == expected
    assert plan_status(list(reversed(rules))) == expected


@pytest.mark.parametrize("failing", [1, 2, 4])
def test_d7_rule3_unknown_and_another_fail_is_infeasible(failing):
    results = ["PASS", "PASS", "UNKNOWN", "PASS"]
    results[failing - 1] = "FAIL"
    assert plan_status(rules_for(tuple(results))) == INFEASIBLE


def test_d7_with_the_rule_1_judgement():
    rule1 = r1(eta_safe_end=at(17, 20)).rule_result
    rules = [rule1, mk("R2_FUEL_OK"), mk("R3_FORECAST_UNAVAILABLE"), r4()]
    assert plan_status(rules) == INFEASIBLE


def _all_pass() -> list[dict]:
    return rules_for(("PASS",) * 4)


@pytest.mark.parametrize("change", [
    lambda rs: rs[:3],                                    # one missing
    lambda rs: rs[:3] + [rs[0]],                          # rule 1 twice, rule 4 missing
    lambda rs: rs + [rs[3]],                              # rule 4 twice
    lambda rs: rs + [mk("R5_TRACEABLE", evidence=())],    # a rule 5 result
    lambda rs: rs[:3] + [mk("R5_TRACEABLE", evidence=())],
    lambda rs: [],
])
def test_st1_missing_or_repeated_rules_are_an_error(change):
    with pytest.raises(ValueError):
        plan_status(change(_all_pass()))


def test_st1_a_result_that_does_not_pass_the_checks_is_an_error():
    rules = rules_for(("PASS", "PASS", "UNKNOWN", "PASS"))
    rules[2] = {**rules[2], "result": "PASS"}  # an UNKNOWN code relabelled PASS
    with pytest.raises(ValueError):
        plan_status(rules)
    rules = _all_pass()
    rules[0] = {**rules[0], "reason": ""}
    with pytest.raises(ValueError):
        plan_status(rules)


@pytest.mark.parametrize("value", [None, "PASS", {"rule_id": 1}, [None, None, None, None], 4])
def test_st1_wrong_types_are_an_error(value):
    with pytest.raises((TypeError, ValueError)):
        plan_status(value)


# ================================================================ candidates for ST-2 to ST-6


def cand(hm: str, results=("PASS",) * 4, round_index: int = 0, *, frac: str = "") -> dict:
    """A synthetic Candidate (4.5) built from con2.candidate with its rule_results replaced."""
    c = con2.candidate(round_index, hm)
    if frac:
        c["departure_time"] = c["departure_time"].replace(":00+08:00", f":00.{frac}+08:00")
        c["plan_id"] += "-" + frac
    c["rule_results"] = rules_for(tuple(results))
    c["plan_status"] = plan_status(c["rule_results"])
    return c


F = ("PASS",) * 4
C = ("PASS", "PASS", "UNKNOWN", "PASS")
C2 = ("UNKNOWN", "PASS", "PASS", "UNKNOWN")
X1 = ("FAIL", "PASS", "PASS", "PASS")
X2 = ("FAIL", "FAIL", "PASS", "PASS")
X3 = ("FAIL", "FAIL", "UNKNOWN", "FAIL")


def pid(c: dict | None) -> str | None:
    return None if c is None else c["plan_id"]


# ================================================================ AC(5) ST-2 (7.3; D1 to D6)


def test_rank_key_levels():
    assert rank_key(cand("08:00", F))[0] == 2
    assert rank_key(cand("08:00", C))[0] == 1
    assert rank_key(cand("08:15", F)) > rank_key(cand("08:00", F))
    assert rank_key(cand("08:00", F)) > rank_key(cand("09:00", C))
    with pytest.raises(ValueError):
        rank_key(cand("08:00", X1))


def test_d1_two_feasible_take_the_later():
    assert pid(recommend([cand("08:00", F), cand("08:15", F)])) == pid(cand("08:15", F))


def test_d2_a_later_conditional_loses_to_an_earlier_feasible():
    assert pid(recommend([cand("08:00", F), cand("09:30", C)])) == pid(cand("08:00", F))


def test_d3_only_conditional_take_the_latest_and_keep_its_unknown_rules():
    chosen = recommend([cand("08:00", C), cand("08:45", C2), cand("08:30", C)])
    assert pid(chosen) == pid(cand("08:45", C2))
    unknown = [rr for rr in chosen["rule_results"] if rr["result"] == "UNKNOWN"]
    assert [rr["rule_id"] for rr in unknown] == [1, 4]
    assert all(rr["reason_class"] and rr["manual_check_guidance"] for rr in unknown)


def test_d4_the_latest_candidate_over_the_limit_is_not_chosen():
    late = cand("09:00", F)
    late["rule_results"][0] = r1(eta_safe_end=at(17, 20)).rule_result
    late["plan_status"] = plan_status(late["rule_results"])
    assert late["plan_status"] == INFEASIBLE
    assert pid(recommend([cand("08:00", F), late, cand("08:30", C)])) == pid(cand("08:00", F))


def test_d5_all_infeasible_recommends_none():
    assert recommend([cand("08:00", X1), cand("08:15", X2), cand("08:30", X3)]) is None
    assert recommend([]) is None


POOL = [cand("08:00", F), cand("08:15", C), cand("08:30", F), cand("08:45", X1), cand("09:00", C2)]


@pytest.mark.parametrize("order", list(itertools.permutations(range(len(POOL)))))
def test_d6_the_order_does_not_change_the_choice(order):
    assert pid(recommend([POOL[i] for i in order])) == pid(cand("08:30", F))


def test_st2_same_rank_key_is_an_error():
    with pytest.raises(ValueError):
        recommend([cand("08:00", F), cand("08:00", F, round_index=1)])
    with pytest.raises(ValueError):  # 08:00:00.1 and 08:00:00.10 are the same instant
        recommend([cand("08:00", C, frac="1"), cand("08:00", C, frac="10")])


def test_st2_same_departure_different_status_is_not_a_tie():
    assert pid(recommend([cand("08:00", C), cand("08:00", F, round_index=1)])) == pid(
        cand("08:00", F, round_index=1))


def test_st2_fractions_beyond_microseconds_are_kept():
    """SC-1 allows any number of fraction digits; datetime keeps six (R1-29-01)."""
    a, b = cand("08:00", F, frac="0000001"), cand("08:00", F, frac="0000002")
    assert pid(recommend([b, a])) == pid(b) and pid(recommend([a, b])) == pid(b)
    assert rank_key(b) > rank_key(a)
    assert pid(recommend([cand("08:00", F, frac="9999999"), cand("08:00", F, frac="99999991")])) \
        == pid(cand("08:00", F, frac="99999991"))


def test_st2_agrees_with_v12_on_fractions():
    """SVAL-AC2: the recommendation passes V-12 when only the seventh fraction digit differs."""
    r = con2.plan_result()
    a, b = cand("08:00", F, frac="0000001"), cand("08:00", F, frac="0000002")
    r["candidates"] = [a, b]
    r["recommended_plan_id"] = recommend([a, b])["plan_id"]
    assert plan.validate_plan_response(r) == []
    r["recommended_plan_id"] = a["plan_id"]
    assert any(m.startswith("V-12") for m in plan.validate_plan_response(r))


@pytest.mark.parametrize("departure", [
    "2026-11-21T08:00:00", "2026-11-21T08:00:00+09:00", "2026-11-21T00:00:00Z",
    "2026-02-30T08:00:00+08:00", "2026-11-21T24:00:00+08:00", "2026-11-21T08:00:00+08:00\n",
    "", None, datetime(2026, 11, 21, 8, 0, tzinfo=TZ8), 1,
])
def test_st2_departure_must_be_a_real_sc1_string(departure):
    bad = cand("08:00", F)
    bad["departure_time"] = departure
    with pytest.raises(ValueError):
        recommend([bad])
    with pytest.raises(ValueError):
        rank_key(bad)


@pytest.mark.parametrize("status", ["CONDITIONAL", "INFEASIBLE", "feasible", None, "NO_CANDIDATES"])
def test_a_mislabelled_candidate_is_an_error_everywhere(status):
    bad = cand("08:00", F)  # rule_results give FEASIBLE
    bad["plan_status"] = status
    for function in (recommend, best_status, representative_failure):
        with pytest.raises(ValueError):
            function([bad])
    with pytest.raises(ValueError):
        rank_key(bad)


def test_st2_returns_a_copy_and_leaves_the_input_alone():
    pool = [cand("08:00", F), cand("08:15", F)]
    before = copy.deepcopy(pool)
    chosen = recommend(pool)
    assert chosen == pool[1] and chosen is not pool[1]
    chosen["rule_results"].clear()
    assert pool == before


@pytest.mark.parametrize("value", [None, "abc", {"plan_status": "FEASIBLE"}, [None], [["x"]]])
def test_st_functions_reject_wrong_containers(value):
    for function in (recommend, representative_failure, fail_counts, best_status):
        with pytest.raises((TypeError, ValueError)):
            function(value)


# ================================================================ AC(6) ST-3 (7.5; S11)


def test_s11_fewest_fail_rules_first():
    pool = [cand("08:00", X1), cand("08:15", X2), cand("09:00", X3)]
    assert pid(representative_failure(pool)) == pid(cand("08:00", X1))


def test_s11_tie_takes_the_latest():
    pool = [cand("08:00", X1), cand("09:15", X2), cand("08:30", ("PASS", "PASS", "PASS", "FAIL")),
            cand("08:15", X1)]
    assert pid(representative_failure(pool)) == pid(cand("08:30", ("PASS", "PASS", "PASS", "FAIL")))


S11_POOL = [cand("08:00", X1), cand("08:15", X2), cand("08:30", X1), cand("08:45", X3)]


@pytest.mark.parametrize("order", list(itertools.permutations(range(len(S11_POOL)))))
def test_s11_the_order_does_not_change_the_choice(order):
    assert pid(representative_failure([S11_POOL[i] for i in order])) == pid(cand("08:30", X1))


def test_st3_unknown_rules_do_not_count_as_fail():
    # X3 has three FAILs and one UNKNOWN; a two-FAIL candidate departs earlier and still wins.
    assert pid(representative_failure([cand("09:00", X3), cand("08:00", X2)])) == pid(cand("08:00", X2))


def test_st3_no_candidates_is_none():
    assert representative_failure([]) is None


@pytest.mark.parametrize("other", [F, C])
def test_st3_a_candidate_that_is_not_infeasible_is_an_error(other):
    with pytest.raises(ValueError):
        representative_failure([cand("08:00", X1), cand("08:15", other)])


def test_st3_a_full_tie_is_an_error():
    with pytest.raises(ValueError):
        representative_failure([cand("08:00", X1), cand("08:00", ("PASS", "FAIL", "PASS", "PASS"), 1)])


def test_st3_returns_a_copy():
    pool = [cand("08:00", X1)]
    before = copy.deepcopy(pool)
    chosen = representative_failure(pool)
    assert chosen == pool[0] and chosen is not pool[0]
    chosen["plan_id"] = "changed"
    assert pool == before


# ================================================================ AC(7) ST-4, ST-5, ST-6


def test_st4_fail_counts():
    assert fail_counts([]) == {"rule_1": 0, "rule_2": 0, "rule_3": 0, "rule_4": 0}
    pool = [cand("08:00", X1), cand("08:15", X2), cand("08:30", X3), cand("08:45", C)]
    assert fail_counts(pool) == {"rule_1": 3, "rule_2": 2, "rule_3": 0, "rule_4": 1}
    assert fail_counts([cand("08:00", F), cand("08:15", C2)]) == {
        "rule_1": 0, "rule_2": 0, "rule_3": 0, "rule_4": 0}


def test_st4_counts_need_well_formed_rule_results():
    bad = cand("08:00", X1)
    bad["rule_results"] = bad["rule_results"][:3]
    with pytest.raises(ValueError):
        fail_counts([bad])


@pytest.mark.parametrize("pool, expected", [
    ([], NO_CANDIDATES),
    ([cand("08:00", X1)], INFEASIBLE),
    ([cand("08:00", X1), cand("08:15", C)], CONDITIONAL),
    ([cand("08:00", C), cand("08:15", X2), cand("08:30", F)], FEASIBLE),
    ([cand("08:30", F), cand("08:00", C)], FEASIBLE),
])
def test_st5_best_status(pool, expected):
    assert best_status(pool) == expected


EVAL_VALIDATOR = jsonschema.Draft202012Validator(S.EVALUATION)


@pytest.mark.parametrize("total, evaluated, failure, completed", [
    (5, 5, None, True),
    (0, 0, None, True),
    (48, 48, None, True),
    (5, 2, "評估在出發時間 08:30 的規則判定失敗或中止。", False),
    (5, 0, "評估在路線目錄的準備失敗或中止。", False),
])
def test_st6_evaluation_record(total, evaluated, failure, completed):
    rec = evaluation_record(total, evaluated, failure)
    assert rec == {"candidates_total": total, "candidates_evaluated": evaluated,
                   "completed": completed, "failure": failure, "step_min": 15}
    assert list(EVAL_VALIDATOR.iter_errors(rec)) == []


@pytest.mark.parametrize("args, error", [
    ((5, 4, None), ValueError),                    # complete but not every candidate evaluated
    ((5, 6, None), ValueError), ((5, 6, "失敗。"), ValueError),
    ((-1, 0, "失敗。"), ValueError), ((5, -1, "失敗。"), ValueError),
    ((True, 1, None), TypeError), ((5.0, 5, None), TypeError), ((5, 5.0, None), TypeError),
    ((5, 2, ""), ValueError), ((5, 2, 1), TypeError), ((5, 2, ["失敗"]), TypeError),
])
def test_st6_malformed_input_is_an_error(args, error):
    with pytest.raises(error):
        evaluation_record(*args)


def test_st6_in_an_evaluation_failed_result_passes_v2_v3():
    r = con2.evaluation_failed_result()
    r["evaluation"] = evaluation_record(r["evaluation"]["candidates_total"],
                                        r["evaluation"]["candidates_evaluated"],
                                        r["evaluation"]["failure"])
    assert plan.validate_plan_response(r) == []


# ================================================================ AC(8) E-8 and SVAL-AC2


def sc1(value: datetime) -> str:
    return value.astimezone(TZ8).isoformat()


def judged_candidate(hm: str, *, eta: datetime | None, dusk: datetime | None, events: int | None,
                     rule2: str = "R2_FUEL_OK", rule3: str = "R3_NO_ALERT_IN_RANGE") -> dict:
    """A candidate whose rule results, time fields and status come from VAL-1's functions; rules 2
    and 3 (VAL-2, W-VAL-R3) are made with make_rule_result."""
    c = con2.candidate(0, hm)
    out = r1(eta_status="ok" if eta else "unknown", eta_safe_end=eta,
             eta_unknown_detail=None if eta else DETAIL, civil_dusk=dusk,
             dusk_unknown_class=None if dusk else "NO_SOURCE", trip_type="round_trip",
             evidence_ids=["EV-ETA", "EV-DUSK"] if dusk else ["EV-ETA"])
    rule4 = r4(source_available=events is not None, n_events=events or 0,
               evidence_ids=["EV-ROAD"] if events is not None else [])
    rr2 = mk(rule2, evidence=("EV-ETA", "EV-PROFILE"))
    rr3 = mk(rule3)
    c.update({
        "eta_safe_end": sc1(eta) if eta else None, "eta_typ_end": sc1(eta - timedelta(minutes=20)) if eta else None,
        "time_limit": sc1(out.time_limit), "time_margin_s": out.time_margin_s,
        "rule_results": [out.rule_result, rr2, rr3, rule4],
    })
    c["plan_status"] = plan_status(c["rule_results"])
    return c


def test_e8_sval_ac2_a_plan_result_built_with_val1_passes_validation():
    cands = [
        judged_candidate("08:00", eta=at(15, 10, 30, 250000), dusk=at(17, 10), events=0),   # FEASIBLE
        judged_candidate("08:15", eta=at(15, 25), dusk=None, events=0),                     # CONDITIONAL
        judged_candidate("08:30", eta=at(15, 40), dusk=at(17, 10), events=None),            # CONDITIONAL
        judged_candidate("08:45", eta=None, dusk=at(17, 10), events=0),                     # CONDITIONAL
        judged_candidate("09:00", eta=at(17, 20), dusk=at(17, 10), events=2),               # INFEASIBLE
    ]
    assert [c["plan_status"] for c in cands] == [FEASIBLE, CONDITIONAL, CONDITIONAL, CONDITIONAL,
                                                  INFEASIBLE]
    r = con2.plan_result()
    r["candidates"] = cands
    r["recommended_plan_id"] = recommend(cands)["plan_id"]
    r["evaluation"] = evaluation_record(len(cands), len(cands), None)
    r["replan_rounds"][0].update(candidates_evaluated=len(cands), best_status=best_status(cands))
    assert r["recommended_plan_id"] == cands[0]["plan_id"]
    assert plan.validate_plan_response(r) == []   # V-4, V-5, V-11, V-12, V-15 among them
    for c in cands:
        for rr in c["rule_results"]:
            ok(rr)


def test_e8_sval_ac2_an_infeasible_result_built_with_val1_passes_validation():
    r = con2.infeasible_result()
    last = [judged_candidate("08:00", eta=at(17, 20), dusk=at(17, 10), events=0),
            judged_candidate("08:15", eta=at(17, 35), dusk=at(17, 10), events=1)]
    for c in last:
        c["round_index"] = 1
        c["plan_id"] = c["plan_id"].replace("P0-", "P1-")
    first = [c for c in r["candidates"] if c["round_index"] == 0]
    r["candidates"] = first + last
    assert recommend(last) is None and best_status(last) == INFEASIBLE
    report = r["infeasibility_report"]
    report["fail_counts"] = fail_counts(last)
    report["representative"] = {"plan_id": representative_failure(last)["plan_id"]}
    r["evaluation"] = evaluation_record(len(last), len(last), None)
    r["replan_rounds"][1].update(candidates_evaluated=len(last), best_status=best_status(last))
    assert report["fail_counts"] == {"rule_1": 2, "rule_2": 0, "rule_3": 0, "rule_4": 1}
    assert report["representative"]["plan_id"] == last[0]["plan_id"]
    assert plan.validate_plan_response(r) == []


def test_sval_ac2_st1_agrees_with_v11():
    r = con2.plan_result()
    c = r["candidates"][1]
    assert c["plan_status"] == plan_status(c["rule_results"])
    c["plan_status"] = FEASIBLE
    assert any(m.startswith("V-11") for m in plan.validate_plan_response(r))


# ================================================================ errors echo no value (DD-VAL-3)

S_TIME = datetime(2026, 7, 31, 7, 31, 31)  # naive; its digits must not appear in any message


def _error_cases():
    yield lambda: make_rule_result(1, SENTINEL, "合成。", [])
    yield lambda: make_rule_result(1, "R1_DUSK_UNAVAILABLE", "合成。", [], SENTINEL)
    yield lambda: make_rule_result(1, "R1_WITHIN_LIMIT", "合成。", [SENTINEL, SENTINEL])
    yield lambda: make_rule_result(1, "R1_WITHIN_LIMIT", SENTINEL + " 24.7731, 120.7731", [])
    yield lambda: make_rule_result(1, "R1_WITHIN_LIMIT", "合成。", ["EV-" + SENTINEL.lower()])
    yield lambda: r1(eta_status=SENTINEL)
    yield lambda: r1(trip_type=SENTINEL)
    yield lambda: r1(civil_dusk=None, dusk_unknown_class=SENTINEL)
    yield lambda: r1(eta_safe_end=S_TIME)
    yield lambda: r1(latest_arrival=SENTINEL)
    yield lambda: r1(eta_status="unknown", eta_safe_end=None, eta_unknown_detail=SENTINEL + " 24.7731, 120.7731")
    yield lambda: r4(plan_date=SENTINEL)
    yield lambda: r4(plan_date="7731-02-30")
    yield lambda: r4(n_events=-7731)
    yield lambda: r4(source_available=False, evidence_ids=[SENTINEL])
    bad = cand("08:00", F)
    bad["departure_time"] = "7731-02-30T07:31:00+08:00"
    yield lambda: recommend([bad])
    bad2 = cand("08:00", F)
    bad2["plan_status"] = SENTINEL
    yield lambda: best_status([bad2])
    bad3 = cand("08:00", F)
    bad3["rule_results"][0]["reason"] = "/home/" + SENTINEL  # V-9: starts like a path
    yield lambda: plan_status(bad3["rule_results"])
    yield lambda: evaluation_record(7731, 7732, None)
    yield lambda: evaluation_record(7731, 1, 7731)
    yield lambda: getattr(validator, SENTINEL)


ERROR_CASES = list(_error_cases())


@pytest.mark.parametrize("case", ERROR_CASES, ids=[f"case{i:02d}" for i in range(len(ERROR_CASES))])
def test_errors_do_not_echo_input_values(case):
    with pytest.raises((TypeError, ValueError, AttributeError)) as info:
        case()
    assert info.value.__cause__ is None and info.value.__context__ is None  # no chain is kept
    text = _chain_text(info.value)
    for needle in (SENTINEL, SENTINEL.lower(), "7731", "07:31", "7:31:31", "24.7731"):
        assert needle not in text


# ================================================================ E-9 imports (DD-VAL-2; AB-7)

ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.validator")
FORBIDDEN_TOP = {"anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib",
                 "socket", "ssl", "jsonschema", "experiments", "logging", "os", "pathlib", "io",
                 "subprocess", "importlib", "builtins", "pickle", "shutil", "tempfile", "asyncio"}
FORBIDDEN_NAMES = {"open", "print", "exec", "eval", "compile", "__import__", "breakpoint", "input"}
FORBIDDEN_ATTRIBUTES = {"write", "write_text", "write_bytes", "writelines", "open", "mkdir",
                        "makedirs", "unlink", "remove", "rename", "touch", "import_module",
                        "basicConfig", "getLogger"}


def _imports(source: str, module: str) -> list[str]:
    """Module names imported by a module of moto_copilot.validator (relative imports resolved; for
    `from X import Y` the name is X.Y, so `from moto_copilot import planner` is caught)."""
    package = module.split(".")[:-1]
    names = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                prefix = ".".join(package[: len(package) - (node.level - 1)])
                base = f"{prefix}.{base}" if base else prefix
            names += [f"{base}.{alias.name}" for alias in node.names]
    return names


def _violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in ALLOWED_PROJECT):
                bad.append(name)
        elif top == "__future__":
            continue
        elif top in FORBIDDEN_TOP or top not in sys.stdlib_module_names:
            bad.append(name)
    return bad


def _io_violations(source: str) -> list[str]:
    bad = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            bad.append(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRIBUTES:
            bad.append("." + node.attr)
    return bad


def test_the_import_checker_catches_what_it_must():
    source = """
from __future__ import annotations
import re, math, copy, datetime
from ..plan import guidance
from ..plan.texts import TX_REASON
from .results import make_rule_result
from . import rule3
from moto_copilot import planner
from .. import sources, routing, routes, pace, ingest
from ..contracts import validate
from moto_copilot.planner.llm import x
import anthropic, httpx, requests, jsonschema
import urllib.request, http.client, socket
import experiments.e1_lite
import logging
x = open("f")
print(x)
"""
    names = _imports(source, "moto_copilot.validator.rules")
    assert sorted(_violations(names)) == sorted([
        "moto_copilot.planner", "moto_copilot.sources", "moto_copilot.routing", "moto_copilot.routes",
        "moto_copilot.pace", "moto_copilot.ingest", "moto_copilot.contracts.validate",
        "moto_copilot.planner.llm.x", "anthropic", "httpx", "requests", "jsonschema",
        "urllib.request", "http.client", "socket", "experiments.e1_lite", "logging"])
    assert "moto_copilot.plan.guidance" in names and "moto_copilot.validator.results.make_rule_result" in names
    assert sorted(_io_violations(source)) == ["open", "print"]


@pytest.mark.parametrize("filename", VAL1_FILES)
def test_e9_ast_val1_modules_import_only_what_dd_val_2_allows(filename):
    source = (VALIDATOR_DIR / filename).read_text(encoding="utf-8")
    names = _imports(source, f"moto_copilot.validator.{filename[:-3]}")
    assert names, filename
    assert _violations(names) == [], filename
    assert _io_violations(source) == [], filename


def test_e9_val1_modules_exist_and_rule3_is_still_standard_library_only():
    assert {p.name for p in VALIDATOR_DIR.glob("*.py")} >= set(VAL1_FILES) | {"rule3.py"}
    names = _imports((VALIDATOR_DIR / "rule3.py").read_text(encoding="utf-8"), "moto_copilot.validator.rule3")
    assert [n for n in names if n.split(".")[0] not in sys.stdlib_module_names | {"__future__"}] == []


RUNTIME_FORBIDDEN = ("anthropic", "openai", "moto_copilot.planner", "moto_copilot.sources",
                     "moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace",
                     "moto_copilot.ingest", "experiments", "http", "urllib.request", "urllib3",
                     "requests", "httpx", "aiohttp", "socket", "ssl")


def test_e9_fresh_isolated_interpreter_loads_nothing_forbidden():
    """E-9: `python -I` (no PYTHON* variables, no user site, no script or current directory on the
    path; the source directory is put on sys.path by the code itself). First the bare import, then
    every public name of the package (which loads results, rules and status)."""
    code = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(con1.SRC_DIR)!r})\n"
        "before = set(sys.modules)\n"
        "import moto_copilot.validator as v\n"
        "bare = sorted(set(sys.modules) - before)\n"
        "names = [getattr(v, n) for n in v.__all__]\n"
        "from moto_copilot.validator import *\n"
        "full = sorted(set(sys.modules) - before)\n"
        "print(json.dumps({'isolated': sys.flags.isolated, 'bare': bare, 'full': full,"
        " 'file': v.__file__}))\n"
    )
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=con1.SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    assert Path(report["file"]).resolve() == VALIDATOR_DIR / "__init__.py"
    assert {"moto_copilot.validator.results", "moto_copilot.validator.rules",
            "moto_copilot.validator.status", "moto_copilot.plan"} <= set(report["full"])
    for name in report["bare"] + report["full"]:
        assert not any(name == f or name.startswith(f + ".") for f in RUNTIME_FORBIDDEN), name


def test_rule3_import_alone_still_loads_no_plan_module():
    code = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(con1.SRC_DIR)!r})\n"
        "before = set(sys.modules)\n"
        "import moto_copilot.validator.rule3\n"
        "print(json.dumps(sorted(set(sys.modules) - before)))\n"
    )
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=con1.SRC_DIR)
    added = json.loads(done.stdout)
    assert [n for n in added if n.startswith("moto_copilot.") and not n.startswith("moto_copilot.validator")] == []
    assert "jsonschema" not in added


def test_package_exports():
    from moto_copilot.validator import results, rules, status
    assert validator.make_rule_result is results.make_rule_result
    assert validator.judge_rule1 is rules.judge_rule1 and validator.judge_rule4 is rules.judge_rule4
    for name in ("plan_status", "rank_key", "recommend", "representative_failure", "fail_counts",
                 "best_status", "evaluation_record"):
        assert getattr(validator, name) is getattr(status, name)
    assert set(validator.__all__) <= set(dir(validator))
    with pytest.raises(AttributeError):
        validator.not_a_name  # noqa: B018


# ================================================================ E-7 wording


@pytest.mark.parametrize("filename", VAL1_FILES)
def test_e7_wording(filename):
    source = (VALIDATOR_DIR / filename).read_text(encoding="utf-8")
    assert con1._wording_violations(source, con1.SPEC_5_5) == [], filename


def test_e7_this_test_file_wording():
    assert con1._wording_violations(Path(__file__).read_text(encoding="utf-8"), con1.SPEC_5_5) == []
