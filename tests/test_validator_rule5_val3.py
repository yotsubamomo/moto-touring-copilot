"""SPEC-VAL VAL-3 (Issue #32): rule 5, the traceability check (R5-1 to R5-6; SPEC-001 4.10, 5.2,
7.7, S20), its RuleResult and Rule5Attempt, and the evidence E-8 and E-9.

Every value here is invented: a synthetic plan day (2026-11-21), round clock times, synthetic
route and checkpoint IDs, synthetic place names, and the synthetic PlanResult builders of
tests/test_plan_con2.py. Road numbers such as 台 9 線 are only text patterns; none of it is a ride,
a route that was planned, or a real station. Expected values are worked out by hand from the Spec
and written down before the call.

The value sets of the synthetic candidate and route summary (R5-1, DF-1 to DF-6):

- times: 08:00 (departure), 11:00 (eta_typ_end), 11:30 (eta_safe_end), 17:00 (time_limit),
  09:00, 09:10, 10:00, 10:15 (fuel checkpoint arrivals);
- minutes: 330 (time_margin_s 19800);
- percentages: 73 (ridden_share_pct, DF-3 only); 1, 1.3 (leg_length_diff_pct); 25, 25.0
  (reserve_pct); 100, 100.0; 61, 61.3; 56, 55.5; 44, 44.4 (fuel_on_arrival_pct);
- kilometres: 84.0 (distance_m 84000);
- litres: 3.0 (reserve_l), 12.0 (tank), 3.5 (consumption), 12.0, 7.4, 6.7, 5.3 (fuel_on_arrival_l).

None of them is a 5.4 setting (70, 90, 2, 20 percent; 15, 90 minutes; 1 km), so a setting that
passes passes as a setting.
"""
from __future__ import annotations

import ast
import copy
import json
import subprocess
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
import test_validator_val1 as val1
from moto_copilot import plan, validator
from moto_copilot.plan import fmt_km, fmt_minutes, fmt_time
from moto_copilot.plan.texts import (
    TX_EXPL_LIST_SEPARATOR,
    TX_EXPL_RULE_ITEM,
    TX_EXPL_S1,
    TX_EXPL_S2A,
    TX_EXPL_S2B,
    TX_EXPL_S3,
    TX_EXPL_S3R,
    TX_EXPL_S4,
    TX_EXPL_S5,
    TX_REASON,
    checkpoint_label,
)
from moto_copilot.validator import Rule5Check, check_traceability, rule5_attempt, rule5_result
from moto_copilot.validator import rule5 as rule5_module

VALIDATOR_DIR = con1.SRC_DIR / "moto_copilot" / "validator"
SENTINEL = "SENTINEL7731"
TZ8 = timezone(timedelta(hours=8))
CHECKED = "2026-11-21T07:01:00+08:00"
PASS_CHECK = Rule5Check("PASS", ())

# ================================================================ synthetic inputs


def _fcp(n, kind, arrival, pct, liters, refuel, status, evidence_id):
    return {"checkpoint_id": con2.cp(n), "kind": kind,
            "arrival_typ": arrival and con2.t(arrival[0]),
            "arrival_safe": arrival and con2.t(arrival[1]), "fuel_on_arrival_pct": pct,
            "fuel_on_arrival_l": liters, "refuel_planned": refuel, "station_status": status,
            "station_evidence_id": evidence_id}


def fuel_plan() -> dict:
    return {
        "reserve_pct": 25.0, "reserve_l": 3.0, "tank_capacity_l": 12.0,
        "consumption_l_per_100km": 3.5, "profile_evidence_id": "EV-PROFILE",
        "checkpoints": [
            _fcp(1, "start", None, 100.0, 12.0, False, "NOT_APPLICABLE", None),
            _fcp(2, "fuel_station", ("09:00", "09:10"), 61.25, 7.35, True, "OPEN", "EV-STATION"),
            _fcp(3, "turnaround", ("10:00", "10:15"), 55.5, 6.66, False, "NOT_APPLICABLE", None),
            _fcp(5, "end", ("11:00", "11:30"), 44.4, 5.33, False, "NOT_APPLICABLE", None),
        ],
    }


def candidate(**overrides) -> dict:
    """The recommended candidate: departure 08:00, ETA 11:00 / 11:30, limit 17:00, margin 19800 s."""
    c = con2.candidate(0, "08:00")
    c["fuel_plan"] = fuel_plan()
    c.update(overrides)
    return c


def route_summary(**overrides) -> dict:
    r = con2.route_summary()
    r.update({"distance_m": 84000, "road_names": ["台 9 線", "縣道 136"], "ridden_share_pct": 73,
              "leg_length_diff_pct": 1.3, "leg_length_diff_flag": False})
    r.update(overrides)
    return r


def check(text, cand=None, route=None, masks=()) -> Rule5Check:
    out = check_traceability(text, candidate=candidate() if cand is None else cand,
                             route_summary=route_summary() if route is None else route,
                             mask_names=list(masks))
    assert isinstance(out, Rule5Check) and isinstance(out.untraceable, tuple)
    ok(rule5_result(out))  # E-8 on every check made in this file
    return out


def ok(rr: dict) -> dict:
    """E-8: every RuleResult rule 5 returns passes plan.validate_rule_result."""
    assert plan.validate_rule_result(rr) == []
    return rr


def untraceable(text, **kwargs) -> tuple[str, ...]:
    out = check(text, **kwargs)
    assert out.result == ("FAIL" if out.untraceable else "PASS")
    return out.untraceable


# ================================================================ AC(1) the fixed template (TX-EXPL, DF)


def template(cand: dict, route: dict, station_labels=(), unknown_rules=()) -> str:
    """The fixed template of SPEC-PLN AS-3, built in this test from CON-1's TX-EXPL texts and DF
    formats only (the composition itself is SPEC-PLN's; this is the test's stand-in)."""
    parts = [TX_EXPL_S1.format(plan_status=cand["plan_status"])]
    if cand["eta_typ_end"] is not None and cand["eta_safe_end"] is not None:
        parts.append(TX_EXPL_S2A.format(
            departure=fmt_time(cand["departure_time"]), eta_typ=fmt_time(cand["eta_typ_end"]),
            eta_safe=fmt_time(cand["eta_safe_end"]), time_limit=fmt_time(cand["time_limit"]),
            margin=fmt_minutes(cand["time_margin_s"])))
    else:
        parts.append(TX_EXPL_S2B.format(departure=fmt_time(cand["departure_time"])))
    roads = list(dict.fromkeys(route["road_names"]))
    if roads:
        parts.append(TX_EXPL_S3R.format(distance_km=fmt_km(route["distance_m"]),
                                        roads=TX_EXPL_LIST_SEPARATOR.join(roads)))
    else:
        parts.append(TX_EXPL_S3.format(distance_km=fmt_km(route["distance_m"])))
    if station_labels:
        parts.append(TX_EXPL_S4.format(names=TX_EXPL_LIST_SEPARATOR.join(station_labels)))
    if unknown_rules:
        parts.append(TX_EXPL_S5.format(rules=TX_EXPL_LIST_SEPARATOR.join(
            TX_EXPL_RULE_ITEM.format(n=n) for n in unknown_rules)))
    return "".join(parts)


NAMED_STATION = "合成加油站"
UNNAMED_STATION = checkpoint_label(None, "fuel_station", con2.cp(2))  # 加油站（RS-…-CP02）


def test_ac1_template_text_passes():
    text = template(candidate(), route_summary(), [NAMED_STATION])
    assert text == ("計畫狀態：FEASIBLE。建議出發時間 08:00，典型抵達 11:00，保守抵達 11:30；"
                    "時間限制 17:00，餘裕 330 分鐘。路線約 84.0 公里，主要道路：台 9 線、縣道 136。"
                    "加油安排：在合成加油站加滿。")
    assert check(text, masks=[NAMED_STATION]) == PASS_CHECK


@pytest.mark.parametrize("eta_known", [True, False])
@pytest.mark.parametrize("roads", [["台 9 線", "縣道 136"], ["台9線", "台9線", "投71線"], []])
@pytest.mark.parametrize("stations", [(), (NAMED_STATION,), (UNNAMED_STATION,),
                                      ("台9線加油站", NAMED_STATION)])
@pytest.mark.parametrize("unknown_rules", [(), (2, 4)])
def test_ac1_every_tested_template_shape_passes(eta_known, roads, stations, unknown_rules):
    """S1, S2a or S2b, S3r or S3, with or without S4 and S5: 48 shapes, every one PASS. The 12
    whose S4 names an unnamed station by its TX-CPLABEL label pass because rule 5 masks the
    checkpoint IDs of the candidate's fuel plan (CL-VAL-7; decision-20261121-issue32-qda 8.1,
    which resolved BLOCKED-32-1)."""
    cand = candidate(plan_status="CONDITIONAL" if unknown_rules else "FEASIBLE")
    if not eta_known:
        cand.update(eta_typ_end=None, eta_safe_end=None, time_margin_s=None)
        for row in cand["fuel_plan"]["checkpoints"]:
            row.update(arrival_typ=None, arrival_safe=None)
    route = route_summary(road_names=list(roads))
    masks = [s for s in stations if s != UNNAMED_STATION]  # checkpoint names (AS-4)
    assert check(template(cand, route, stations, unknown_rules), cand, route, masks) == PASS_CHECK


@pytest.mark.parametrize("distance_m", [0, 999, 12345, 12350, 84049, 84050, 1_000_000])
@pytest.mark.parametrize("eta_safe, margin_s", [
    ("11:30:00", 19800), ("11:30:59.999999", 19740), ("16:59:01", 59), ("17:00:00", 0),
    ("16:58:00.0000001", 119),
])
def test_ac1_template_passes_for_the_tested_distances_and_margins(distance_m, eta_safe, margin_s):
    """The template's numbers come from the same DF formats rule 5 compares with: DF-5 half up,
    DF-1 drops seconds, DF-2 floors (fractions of SC-1 times beyond microseconds included)."""
    cand = candidate(eta_safe_end=f"{con2.DAY}T{eta_safe}+08:00", time_margin_s=margin_s)
    route = route_summary(distance_m=distance_m)
    assert check(template(cand, route), cand, route) == PASS_CHECK


# ================================================================ AC(2) every R5-3 form


AC2_CASES = [
    # (c) times: one minute off fails; the hour is padded to two digits
    ("保守抵達 11:30。", ()),
    ("保守抵達 11:31。", ("11:31",)),
    ("8:00 出發，9:10 抵達加油站。", ()),
    ("08:01 出發。", ("08:01",)),
    ("10:15 到折返點。", ()),
    ("24:00 之前。", ("24:00",)),
    # digits next to the time: not a time (R5-3 (c)); the digits are left over (CL-VAL-5 (v))
    ("代碼 123:45 與 12:345。", ("123", "45", "12", "345")),
    # (e) minutes: one minute off fails
    ("餘裕 330 分鐘。", ()),
    ("餘裕 331 分鐘。", ("331 分鐘",)),
    ("餘裕 329分鐘。", ("329分鐘",)),
    ("餘裕 330.0 分鐘。", ("330.0 分鐘",)),
    # (d) percentages: 73 against 73.0; DF-3 and DF-4 where R5-1 gives both
    ("約 73% 的里程。", ()),
    ("約 73.0% 的里程。", ("73.0%",)),
    ("里程相差約 1.3%。", ()),
    ("里程相差約 1%。", ()),
    ("里程相差約 1.30%。", ("1.30%",)),
    ("保留 25% 與 25.0 %。", ()),
    ("剩 61% 或 61.3%。", ()),
    ("剩 61.25%。", ("61.25%",)),
    ("剩 61.2%。", ("61.2%",)),
    # (g) litres
    ("剩 7.4 公升。", ()),
    ("剩 7.5 公升。", ("7.5 公升",)),
    ("油箱 12.0L，油耗 3.5 公升，保留 3.0 公升。", ()),
    ("油箱 12L。", ("12L",)),
    ("保留 3 公升。", ("3 公升",)),
    ("剩 7.35 公升。", ("7.35 公升",)),
    ("型號 12LX。", ("12",)),  # L followed by a letter is not a litre; 12 is left over
    # (f) kilometres
    ("路線約 84.0 公里。", ()),
    ("路線約 84 公里。", ("84 公里",)),
    ("路線約 84.0km。", ()),
    ("路線約 84.0 KM，或 84.0Km。", ()),
    ("路線約 84.1 公里。", ("84.1 公里",)),
    ("約 85.0 KM，或 85.0Km、85.0km。", ("85.0 KM", "85.0Km", "85.0km")),
    # (a) never traceable: hours, dates, 點, Chinese numerals with a unit
    ("騎 2 小時。", ("2 小時",)),
    ("騎 1.5 個小時。", ("1.5 個小時",)),
    ("2026-11-21 出發。", ("2026-11-21",)),
    ("11 月 21 日出發。", ("11 月 21 日",)),
    ("11/21 出發。", ("11/21",)),
    ("11 點出發。", ("11 點",)),
    ("三點半出發。", ("三點",)),
    ("休息十五分鐘。", ("十五分鐘",)),
    ("約七十%。", ("七十%",)),
    ("加兩公升。", ("兩公升",)),
    ("約一百公里。", ("一百公里",)),
    # (b) 5.4 settings only
    ("偏移不超過 200 公尺。", ()),
    ("取樣 100 米、接近 50 公尺。", ()),
    ("偏移 150 公尺。", ("150 公尺",)),
    ("偏移 200.0 公尺。", ("200.0 公尺",)),
    ("快照 30 天內重用。", ()),
    ("快照 31 天。", ("31 天",)),
    ("停留 3 秒到 180 秒。", ()),
    ("停留 4 秒。", ("4 秒",)),
    ("降雨機率 70% 以上。", ()),
    ("90%、2%、20%。", ()),
    ("21%。", ("21%",)),
    ("每 90 分鐘休息 15 分鐘。", ()),
    ("休息 16 分鐘。", ("16 分鐘",)),
    ("至少 1 公里。", ()),
    ("至少 1.0 公里。", ("1.0 公里",)),
]


@pytest.mark.parametrize("text, expected", AC2_CASES, ids=[f"ac2-{i:02d}" for i in range(len(AC2_CASES))])
def test_ac2_each_r5_3_form(text, expected):
    assert untraceable(text) == expected


def test_ac2_kilometres_12_3_against_12():
    route = route_summary(distance_m=12345)  # DF-5: 12.3
    assert untraceable("路線約 12.3 公里。", route=route) == ()
    assert untraceable("路線約 12 公里。", route=route) == ("12 公里",)
    assert untraceable("路線約 12.4 公里。", route=route_summary(distance_m=12350)) == ()
    assert untraceable("路線約 12.3 公里。", route=route_summary(distance_m=12350)) == ("12.3 公里",)


def test_ac2_hours_dates_and_chinese_numerals_fail_even_when_the_value_exists():
    """11:00 and 330 are in the value sets; written in a never-traceable form they still fail."""
    assert untraceable("11 點抵達。") == ("11 點",)
    assert untraceable("11 月 30 日。") == ("11 月 30 日",)
    assert untraceable("三百三十分鐘。") == ("三百三十分鐘",)


def test_ac2_null_gives_no_value():
    """R5-1: null fields give nothing, so the same text fails without them."""
    cand = candidate(eta_typ_end=None, eta_safe_end=None, time_margin_s=None)
    # 11:00 and 11:30 are still the end checkpoint's arrival times; the margin is gone
    assert untraceable("11:00、11:30、330 分鐘。", cand=cand) == ("330 分鐘",)
    cand["fuel_plan"]["checkpoints"][3].update(arrival_typ=None, arrival_safe=None)
    assert untraceable("11:00、11:30、10:15。", cand=cand) == ("11:00", "11:30")
    cand["fuel_plan"].update(reserve_pct=None, reserve_l=None)
    assert untraceable("25%、3.0 公升。", cand=cand) == ("25%", "3.0 公升")
    assert untraceable("73%。", route=route_summary(ridden_share_pct=None)) == ("73%",)
    assert untraceable("1.3%。", route=route_summary(leg_length_diff_pct=None)) == ("1.3%",)


@pytest.mark.parametrize("margin", [-1, -60, -19800])
def test_ac2_a_negative_margin_gives_no_minutes(margin):
    assert untraceable("餘裕 0 分鐘、1 分鐘、330 分鐘。", cand=candidate(time_margin_s=margin)) == (
        "0 分鐘", "1 分鐘", "330 分鐘")


def test_ac2_zero_margin_gives_zero_minutes():
    assert untraceable("餘裕 0 分鐘。", cand=candidate(time_margin_s=0)) == ()
    assert untraceable("餘裕 0 分鐘。", cand=candidate(time_margin_s=59)) == ()
    assert untraceable("餘裕 1 分鐘。", cand=candidate(time_margin_s=59)) == ("1 分鐘",)


def test_ac2_only_the_recommended_candidate_and_the_route_are_sources():
    """Values of the other parts of the result (engine time, another candidate) are not sources."""
    other = con2.candidate(0, "08:15")
    assert untraceable("08:15 出發。") == ("08:15",)
    assert untraceable("08:15 出發。", cand=other) == ()
    assert untraceable("7200 秒。") == ("7200 秒",)  # engine_time_s of the route summary


# ================================================================ AC(3) numbers without a unit


def test_ac3_rule_and_sequence_numbers_do_not_affect_the_result():
    """CL-VAL-5 (v): rule numbers 1 to 5 after 規則 and the bare setting 0.20 do not affect the
    result; every other number without a unit (a sequence number, a count) is untraceable."""
    assert untraceable("需要自行確認：規則 1、規則 4。第 2 站加油，經過 3 個檢查點，第 12 段。") == (
        "2", "3", "12")
    assert untraceable("規則 2 與第 2 站；路線約 12 公里。") == ("2", "12 公里")
    # RS-0a1b2c3d4e-CP02 is a checkpoint ID of the candidate's fuel plan, so it is masked (CL-VAL-7)
    assert untraceable("RS-0a1b2c3d4e-CP02、0.20、8 趟。") == ("8",)
    assert untraceable("需要自行確認：規則 1、規則 4。預設的餘裕係數 0.20。") == ()
    assert untraceable("規則1、規則 5。") == ()
    assert untraceable("規則 6、規則 12、規則 -1、規則 1.5。") == ("6", "12", "-1", "1.5")
    assert untraceable("係數 0.2、0.200、-0.20、10.20。") == ("0.2", "0.200", "-0.20", "10.20")


# ================================================================ AC(4) R5-4 road writings and masking


@pytest.mark.parametrize("text", ["走台 9 線。", "走臺9線。", "走台9線。", "走 臺 9 線。", "走臺 9線。"])
def test_ac4_the_same_road_written_differently_passes(text):
    assert untraceable(text, route=route_summary(road_names=["台9線"])) == ()


@pytest.mark.parametrize("text, fragment", [
    ("走台7甲線。", "台7甲線"),
    ("走國道 3 號。", "國道 3 號"),
    ("走投71線。", "投71線"),
    ("走縣道 118。", "縣道 118"),
])
def test_ac4_other_roads_fail(text, fragment):
    assert untraceable(text, route=route_summary(road_names=["台9線"])) == (fragment,)


@pytest.mark.parametrize("names, passing, failing", [
    (["國道 3 號"], "國道3號", "國道 5 號"),                       # P1
    (["台 9 甲線"], "臺9甲線", "台 9 乙線"),                       # P2
    (["縣道 118 線"], "縣道118", "縣道 119"),                      # P3 (a prefix of a name passes)
    (["縣道 118 線"], "縣道 118 線", "縣道 118 甲線"),             # P3
    (["市道 12 線"], "市道12線", "市道 13"),                       # P4
    (["鄉道投 71 線"], "鄉道投71線", "鄉道 投 72 線"),            # P5
    (["鄉道投 71 線"], "鄉道", "鄉道 72"),                         # P5 without a number
    (["投 71 線"], "投71線", "南71線"),                            # P6
])
def test_ac4_each_road_pattern_passes_and_fails(names, passing, failing):
    route = route_summary(road_names=names)
    assert untraceable(f"經{passing}。", route=route) == ()
    assert len(untraceable(f"經{failing}。", route=route)) == 1


def test_ac4_a_road_found_by_one_pattern_is_counted_once():
    """台9線 matches P2 and P6; the fragment is replaced after P2, so it is counted once."""
    assert untraceable("走台9線。", route=route_summary(road_names=[])) == ("台9線",)
    assert untraceable("走縣道118線。", route=route_summary(road_names=[])) == ("縣道118線",)


def test_ac4_digits_inside_a_masked_road_name_are_not_values():
    route = route_summary(road_names=["合成 12 公里路"])
    assert untraceable("主要道路：合成 12 公里路。", route=route) == ()
    assert untraceable("主要道路：合成 12 公里路，另 12 公里。", route=route) == ("12 公里",)
    assert untraceable("主要道路：合成 12 公里路。") == ("12 公里",)  # not a road name here


def test_ac4_a_masked_road_name_is_not_a_road_writing():
    """台 9 線 written word for word as a road name is masked before the road patterns run."""
    route = route_summary(road_names=["台 9 線"])
    assert untraceable("主要道路：台 9 線。", route=route) == ()


def test_ac4_a_checkpoint_name_in_mask_names_is_not_a_road_writing():
    text = "加油安排：在台9線加油站加滿。"
    route = route_summary(road_names=["縣道 136"])
    assert untraceable(text, route=route, masks=["台9線加油站"]) == ()
    assert untraceable(text, route=route) == ("台9線",)


def test_r5_2_longest_name_first():
    text = "在路 5 公里處休息。"
    assert untraceable(text, masks=["路", "路 5 公里處"]) == ()
    assert untraceable(text, masks=["路 5 公里處", "路"]) == ()
    assert untraceable(text, masks=["路"]) == ("5 公里",)
    text = "在路段 5 公里處休息。"  # CL-VAL-6: 路 alone has one character and is not used
    assert untraceable(text, masks=["路段", "路段 5 公里處"]) == ()
    assert untraceable(text, masks=["路段 5 公里處", "路段"]) == ()
    assert untraceable(text, masks=["路段"]) == ("5 公里",)


def test_r5_2_empty_names_are_skipped():
    assert untraceable("另 12 公里。", masks=[""]) == ("12 公里",)
    assert untraceable("另 12 公里。", route=route_summary(road_names=["", "台 9 線"])) == ("12 公里",)


def test_r5_2_mask_names_are_normalised_too():
    route = route_summary(road_names=["縣道 136"])  # 台9線 is not a road name here
    assert untraceable("在台9線加油站加滿。", route=route, masks=["台９線加油站"]) == ()
    assert untraceable("在台９線加油站加滿。", route=route, masks=["台9線加油站"]) == ()
    assert untraceable("在台9線加油站加滿。", route=route) == ("台9線",)
    route = route_summary(road_names=["合成１２公里路"])  # a road name with full-width digits
    assert untraceable("主要道路：合成12公里路。", route=route) == ()


# ================================================================ AC(5) S20, the road part


S20_ROADS = ["台 9 線", "縣道 136", "投71線"]


@pytest.mark.parametrize("planner_text, expected", [
    ("沿臺9線北上，再接縣道136。", ()),
    # 投 71 線 is no road writing (P6 needs the digits next to 投); its 71 is left over
    ("沿台9線、投 71 線與縣道 136 走。", ("71",)),
    ("沿台9線、投71線與縣道 136 走。", ()),
    ("沿台9線轉國道 1 號。", ("國道 1 號",)),
    ("沿台9線轉台 3 線，再走縣道 137。", ("台 3 線", "縣道 137")),
])
def test_ac5_s20_every_road_writing_of_the_displayed_text_is_a_road_name(planner_text, expected):
    route = route_summary(road_names=S20_ROADS)
    cand = candidate()
    shown = template(cand, route) + planner_text  # the final output (7.7 step 3)
    assert untraceable(template(cand, route), cand=cand, route=route) == ()
    assert untraceable(shown, cand=cand, route=route) == expected


def test_ac5_s20_without_road_names_any_road_writing_fails():
    route = route_summary(road_names=[])
    cand = candidate()
    assert untraceable(template(cand, route), cand=cand, route=route) == ()
    assert untraceable(template(cand, route) + "走台 9 線。", cand=cand, route=route) == ("台 9 線",)


# ================================================================ AC(6) full-width digits


@pytest.mark.parametrize("text, expected", [
    ("１０：１５ 到折返點。", ()),
    ("１０：１６ 到折返點。", ("10:16",)),
    ("約 ７３％ 的里程。", ()),
    ("約 ７３．０％ 的里程。", ("73.0%",)),
    ("油箱 １２．０Ｌ。", ()),
    ("路線約 ８４．０ｋｍ。", ()),
    ("餘裕 ３３０分鐘。", ()),
    ("走 臺　９　線。", ()),
    ("走 國道３號。", ("國道3號",)),
])
def test_ac6_full_width_is_normalised_before_comparing(text, expected):
    assert untraceable(text) == expected


# ================================================================ AC(7) Rule5Attempt and order


def test_ac7_untraceable_values_are_in_order_of_appearance():
    """The fragments are found in R5-4, R5-3 order (road, date, Chinese numeral, time, km) but are
    recorded in the order they appear in the text."""
    text = "全長 12 公里，2026-11-21 經國道 3 號，9:99 抵達，約七十%。"
    expected = ("12 公里", "2026-11-21", "國道 3 號", "9:99", "七十%")
    got = check(text)
    assert got == Rule5Check("FAIL", expected)
    row = rule5_attempt(2, "planner", got, CHECKED)
    assert row["untraceable_values"] == list(expected)


def test_ac7_rule5_attempt_fields_follow_4_10():
    got = check("全長 12 公里。")
    row = rule5_attempt(1, "template", got, CHECKED)
    assert list(row) == ["attempt", "text_origin", "result", "untraceable_values", "checked_at"]
    assert row == {"attempt": 1, "text_origin": "template", "result": "FAIL",
                   "untraceable_values": ["12 公里"], "checked_at": CHECKED}
    assert type(row["untraceable_values"]) is list
    passed = rule5_attempt(3, "final_output", PASS_CHECK, "2026-11-21T07:01:00.1234567+08:00")
    assert passed == {"attempt": 3, "text_origin": "final_output", "result": "PASS",
                      "untraceable_values": [], "checked_at": "2026-11-21T07:01:00.1234567+08:00"}


def test_ac7_untraceable_values_is_a_new_list_each_time():
    got = check("全長 12 公里。")
    a, b = (rule5_attempt(1, "template", got, CHECKED) for _ in range(2))
    a["untraceable_values"].append("x")
    assert b["untraceable_values"] == ["12 公里"] and got.untraceable == ("12 公里",)


@pytest.mark.parametrize("attempt", [1, 2, 3])
@pytest.mark.parametrize("origin", ["template", "planner", "final_output"])
def test_ac7_every_attempt_and_origin_is_accepted(attempt, origin):
    assert rule5_attempt(attempt, origin, PASS_CHECK, CHECKED)["attempt"] == attempt


@pytest.mark.parametrize("value, expected", [
    (datetime(2026, 11, 21, 7, 1, tzinfo=TZ8), "2026-11-21T07:01:00+08:00"),
    (datetime(2026, 11, 20, 23, 1, 0, 250000, tzinfo=timezone.utc), "2026-11-21T07:01:00.250000+08:00"),
    ("2026-11-21T07:01:00+08:00", "2026-11-21T07:01:00+08:00"),
])
def test_ac7_checked_at_is_written_in_sc1(value, expected):
    assert rule5_attempt(1, "template", PASS_CHECK, value)["checked_at"] == expected


@pytest.mark.parametrize("kwargs, error", [
    (dict(attempt=0), ValueError), (dict(attempt=4), ValueError), (dict(attempt=True), TypeError),
    (dict(attempt=1.0), TypeError), (dict(attempt="1"), TypeError),
    (dict(text_origin="planner_regenerated"), ValueError), (dict(text_origin="TEMPLATE"), ValueError),
    (dict(text_origin=None), ValueError),
    (dict(checked_at=datetime(2026, 11, 21, 7, 1)), ValueError),
    (dict(checked_at="2026-02-30T07:01:00+08:00"), ValueError),
    (dict(checked_at="2026-11-21T07:01:00+00:00"), ValueError),
    (dict(checked_at="2026-11-21T07:01:00+08:00\n"), ValueError),
    (dict(checked_at=date(2026, 11, 21)), TypeError),
    (dict(checked_at=None), TypeError),
    (dict(checked_at=datetime(1, 1, 1, tzinfo=timezone(timedelta(hours=9)))), ValueError),
    (dict(check=("PASS", ())), TypeError),
    (dict(check=Rule5Check("PASS", ("12 公里",))), ValueError),
    (dict(check=Rule5Check("FAIL", ())), ValueError),
    (dict(check=Rule5Check("UNKNOWN", ())), ValueError),
    (dict(check=Rule5Check("FAIL", ("",))), ValueError),
    (dict(check=Rule5Check("FAIL", "12 公里")), TypeError),
    (dict(check=Rule5Check("FAIL", (12,))), TypeError),
])
def test_ac7_malformed_attempt_arguments_are_errors(kwargs, error):
    args = dict(attempt=1, text_origin="template", check=Rule5Check("FAIL", ("12 公里",)),
                checked_at=CHECKED)
    args.update(kwargs)
    with pytest.raises(error):
        rule5_attempt(**args)


# ================================================================ R5-5 the RuleResult


def test_r5_5_rule_results():
    assert ok(rule5_result(PASS_CHECK)) == {
        "rule_id": 5, "result": "PASS", "reason_class": None, "reason_code": "R5_TRACEABLE",
        "reason": TX_REASON["R5_TRACEABLE"], "evidence_ids": [], "manual_check_guidance": None}
    failed = ok(rule5_result(check("12 公里、13 公里、台 3 線。")))
    assert failed == {
        "rule_id": 5, "result": "FAIL", "reason_class": None, "reason_code": "R5_UNTRACEABLE",
        "reason": "說明文字中有 3 個數值或道路寫法找不到來源。", "evidence_ids": [],
        "manual_check_guidance": None}


@pytest.mark.parametrize("bad, error", [
    (("PASS", ()), TypeError), (Rule5Check("PASS", ("x",)), ValueError),
    (Rule5Check("FAIL", ()), ValueError), (Rule5Check("UNKNOWN", ()), ValueError),
    (Rule5Check(None, ()), ValueError), (None, TypeError), ({"result": "PASS"}, TypeError),
])
def test_r5_5_a_check_that_does_not_hold_together_is_an_error(bad, error):
    with pytest.raises(error):
        rule5_result(bad)


def test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text():
    # NFKC writes ， as ,; the , does not follow a digit, so 12 公里 is a value fragment (CL-VAL-9)
    assert untraceable("１０：１６，縣道 118 ，１２ 公里。") == ("10:16", "縣道 118 ", "12 公里")
    assert untraceable("１０：１６，縣道 118 ， １２ 公里。") == ("10:16", "縣道 118 ", "12 公里")


# ================================================================ fail closed: input that cannot be checked


def _bad_candidates():
    def c(**overrides):
        return candidate(**overrides)

    def fp(change):
        cand = candidate()
        change(cand["fuel_plan"])
        return cand

    def row(change):
        cand = candidate()
        change(cand["fuel_plan"]["checkpoints"][1])
        return cand

    yield c(departure_time=None), ValueError
    yield c(departure_time="2026-11-21T08:00:00"), ValueError
    yield c(departure_time="2026-11-21T08:00:00+09:00"), ValueError
    yield c(departure_time=datetime(2026, 11, 21, 8, 0, tzinfo=TZ8)), ValueError
    yield c(time_limit="2026-02-30T17:00:00+08:00"), ValueError
    yield c(eta_safe_end=7731), ValueError
    yield c(time_margin_s=True), TypeError
    yield c(time_margin_s=19800.0), TypeError
    yield c(time_margin_s="19800"), TypeError
    yield c(fuel_plan=None), TypeError
    yield fp(lambda f: f.update(reserve_pct=float("nan"))), ValueError
    yield fp(lambda f: f.update(reserve_l=float("inf"))), ValueError
    yield fp(lambda f: f.update(tank_capacity_l=True)), TypeError
    yield fp(lambda f: f.update(consumption_l_per_100km="3.5")), TypeError
    yield fp(lambda f: f.update(checkpoints="none")), TypeError
    yield fp(lambda f: f.update(checkpoints={"a": 1})), TypeError
    yield fp(lambda f: f.pop("reserve_l")), ValueError
    yield fp(lambda f: f["checkpoints"].append(None)), TypeError
    yield row(lambda r: r.update(fuel_on_arrival_pct=float("-inf"))), ValueError
    yield row(lambda r: r.update(fuel_on_arrival_l=False)), TypeError
    yield row(lambda r: r.update(arrival_typ="09:00")), ValueError
    yield row(lambda r: r.pop("arrival_safe")), ValueError
    yield row(lambda r: r.update(fuel_on_arrival_l=1e300)), ValueError  # DF-6 cannot write it
    yield c(time_limit="0001-01-01T00:00:00+08:00"), ValueError  # DF-1 cannot convert it
    cand = candidate()
    del cand["eta_typ_end"]
    yield cand, ValueError
    yield None, TypeError
    yield [("departure_time", con2.t("08:00"))], TypeError


def _bad_routes():
    def r(**overrides):
        return route_summary(**overrides)

    yield r(distance_m=84000.0), TypeError
    yield r(distance_m=True), TypeError
    yield r(distance_m=None), ValueError
    yield r(distance_m=10 ** 400), ValueError
    yield r(ridden_share_pct=73.0), TypeError
    yield r(ridden_share_pct=False), TypeError
    yield r(leg_length_diff_pct=float("nan")), ValueError
    yield r(leg_length_diff_pct="1.3"), TypeError
    yield r(road_names="台 9 線"), TypeError
    yield r(road_names=[9]), TypeError
    yield r(road_names=None), TypeError
    yield r(road_names={"台 9 線"}), TypeError
    route = route_summary()
    del route["road_names"]
    yield route, ValueError
    yield None, TypeError


@pytest.mark.parametrize("cand, error", list(_bad_candidates()))
def test_a_candidate_that_cannot_be_checked_is_an_error_never_pass(cand, error):
    with pytest.raises(error):
        check_traceability("沒有數值的文字。", candidate=cand, route_summary=route_summary(),
                           mask_names=[])


@pytest.mark.parametrize("route, error", list(_bad_routes()))
def test_a_route_summary_that_cannot_be_checked_is_an_error_never_pass(route, error):
    with pytest.raises(error):
        check_traceability("沒有數值的文字。", candidate=candidate(), route_summary=route,
                           mask_names=[])


@pytest.mark.parametrize("text", [None, 7731, b"12 km", ["12 公里"], bytearray(b"x")])
def test_a_text_that_is_not_a_str_is_an_error_never_pass(text):
    with pytest.raises(TypeError):
        check_traceability(text, candidate=candidate(), route_summary=route_summary(), mask_names=[])


@pytest.mark.parametrize("masks", [None, "台9線加油站", {"台9線加油站"}, ["台9線加油站", 7731],
                                   (b"x",), {"a": "b"}])
def test_mask_names_must_be_a_list_or_tuple_of_str(masks):
    with pytest.raises(TypeError):
        check_traceability("沒有數值的文字。", candidate=candidate(), route_summary=route_summary(),
                           mask_names=masks)


def test_mask_names_is_keyword_only_and_required():
    with pytest.raises(TypeError):
        check_traceability("x", candidate(), route_summary(), [])  # noqa
    with pytest.raises(TypeError):
        check_traceability("x", candidate=candidate(), route_summary=route_summary())  # noqa


def test_a_text_without_values_passes_and_an_empty_text_passes():
    assert check("今天天氣不錯，路上小心。") == PASS_CHECK
    assert check("") == PASS_CHECK


def test_negative_fuel_is_a_value_written_with_its_sign():
    """DF-6 of a negative value keeps the sign, and so does the number of CL-VAL-5 (iii): the
    signed text is traceable, the unsigned one is not (C-4 of #31: negative fuel is written as it
    is). Before CL-VAL-5 the signed text failed because only 0.4 was compared."""
    cand = candidate()
    cand["fuel_plan"]["checkpoints"][3]["fuel_on_arrival_l"] = -0.4
    assert untraceable("剩 -0.4 公升。", cand=cand) == ()
    assert untraceable("剩 \u22120.4 公升。", cand=cand) == ()  # the minus sign read as -
    assert untraceable("剩 0.4 公升。", cand=cand) == ("0.4 公升",)


def test_inputs_are_not_changed_and_the_check_is_repeatable():
    cand, route, masks = candidate(), route_summary(), ["台9線加油站"]
    before = copy.deepcopy((cand, route, masks))
    first = check_traceability("12 公里，台 3 線。", candidate=cand, route_summary=route,
                               mask_names=masks)
    second = check_traceability("12 公里，台 3 線。", candidate=cand, route_summary=route,
                                mask_names=masks)
    assert (cand, route, masks) == before
    assert first == second == Rule5Check("FAIL", ("12 公里", "台 3 線"))


def test_the_text_may_hold_u_fffc():
    """CL-VAL-5 (i): a U+FFFC of the text is untraceable, recorded as its code point."""
    assert untraceable("\ufffc12 公里\ufffc") == ("U+FFFC", "12 公里", "U+FFFC")


# ================================================================ errors echo no value (DD-VAL-3)


def _error_cases():
    def tr(text="x", cand=None, route=None, masks=()):
        return lambda: check_traceability(text, candidate=candidate() if cand is None else cand,
                                          route_summary=route_summary() if route is None else route,
                                          mask_names=masks)

    yield tr(text=SENTINEL.encode())
    yield tr(cand=candidate(departure_time=SENTINEL))
    yield tr(cand=candidate(departure_time="7731-02-30T07:31:00+08:00"))
    yield tr(cand=candidate(eta_safe_end=datetime(2026, 7, 31, 7, 31, 31)))
    yield tr(cand=candidate(time_margin_s=7731.5))
    yield tr(cand=candidate(time_margin_s=SENTINEL))
    yield tr(cand=candidate(time_limit="0001-01-01T07:31:31+08:00"))
    c = candidate()
    c["fuel_plan"]["reserve_pct"] = SENTINEL
    yield tr(cand=c)
    c = candidate()
    c["fuel_plan"]["checkpoints"][1]["fuel_on_arrival_l"] = 7731e300 * 7731e300
    yield tr(cand=c)
    c = candidate()
    c["fuel_plan"]["checkpoints"][1]["fuel_on_arrival_pct"] = 7.731e300
    yield tr(cand=c)
    c = candidate()
    c["fuel_plan"]["checkpoints"][1]["arrival_typ"] = "7731-07-31T07:31:31+08:00x"
    yield tr(cand=c)
    yield tr(route=route_summary(distance_m=7731 * 10 ** 400))
    yield tr(route=route_summary(distance_m=7731.5))
    yield tr(route=route_summary(ridden_share_pct=SENTINEL))
    yield tr(route=route_summary(road_names=[SENTINEL, 7731]))
    yield tr(route=route_summary(road_names=SENTINEL))
    yield tr(masks=SENTINEL)
    yield tr(masks=[SENTINEL, 7731])
    yield tr(masks={SENTINEL})
    yield lambda: rule5_result(Rule5Check(SENTINEL, ()))
    yield lambda: rule5_result(Rule5Check("PASS", (SENTINEL,)))
    yield lambda: rule5_result((SENTINEL, ()))
    yield lambda: rule5_attempt(7731, "template", PASS_CHECK, CHECKED)
    yield lambda: rule5_attempt(1, SENTINEL, PASS_CHECK, CHECKED)
    yield lambda: rule5_attempt(1, "template", PASS_CHECK, SENTINEL)
    yield lambda: rule5_attempt(1, "template", PASS_CHECK, "7731-02-30T07:31:31+08:00")
    yield lambda: rule5_attempt(1, "template", PASS_CHECK, datetime(2026, 7, 31, 7, 31, 31))
    yield lambda: rule5_attempt(1, "template", PASS_CHECK,
                                datetime(1, 1, 1, 7, 31, 31, tzinfo=timezone(timedelta(hours=9))))
    yield lambda: rule5_attempt(1, "template", Rule5Check("FAIL", (SENTINEL, 7731)), CHECKED)
    yield lambda: getattr(validator, SENTINEL)


ERROR_CASES = list(_error_cases())


@pytest.mark.parametrize("case", ERROR_CASES, ids=[f"case{i:02d}" for i in range(len(ERROR_CASES))])
def test_errors_do_not_echo_input_values(case):
    with pytest.raises((TypeError, ValueError, AttributeError)) as info:
        case()
    assert info.value.__cause__ is None and info.value.__context__ is None  # no chain is kept
    text = val1._chain_text(info.value)
    for needle in (SENTINEL, SENTINEL.lower(), "7731", "07:31", "7:31:31"):
        assert needle not in text


def test_untraceable_fragments_are_output_data_not_error_messages():
    """An untraceable fragment is returned in the check (and goes only into rule5_log); it is not
    an exception. The RuleResult's reason gives only the count."""
    got = check(f"{SENTINEL} 7731 公里。")
    assert got == Rule5Check("FAIL", ("7731", "7731 公里"))  # CL-VAL-5 (v) on the sentinel
    assert "7731" not in rule5_result(got)["reason"]


# ================================================================ AC(8) E-8 with the whole PlanResult


def _result_with(text: str, log: list[dict], kind: str = "plan") -> dict:
    r = con2.plan_result() if kind == "plan" else con2.output_validation_error_result()
    r["route"] = route_summary()
    r["candidates"][0]["fuel_plan"] = fuel_plan()
    if kind == "plan":
        r["explanation"]["text"] = text
    r["rule5_log"] = log
    return r


def test_e8_a_plan_result_with_the_rule5_result_and_log_passes_validation():
    r = _result_with("", [])
    cand, route = r["candidates"][0], r["route"]
    assert r["recommended_plan_id"] == cand["plan_id"]
    masks = [NAMED_STATION]
    text = template(cand, route, [NAMED_STATION])
    first = check_traceability(text, candidate=cand, route_summary=route, mask_names=masks)
    planner = check_traceability("沿臺9線北上，約 2 小時。", candidate=cand, route_summary=route,
                                 mask_names=masks)
    final = check_traceability(text, candidate=cand, route_summary=route, mask_names=masks)
    assert (first.result, planner.result, final.result) == ("PASS", "FAIL", "PASS")
    r["explanation"].update(text=text, planner_text=None, planner_text_status="rejected",
                            rule5=rule5_result(final))
    r["rule5_log"] = [rule5_attempt(1, "template", first, CHECKED),
                      rule5_attempt(2, "planner", planner, CHECKED),
                      rule5_attempt(3, "final_output", final, datetime(2026, 11, 21, 7, 1, 5, tzinfo=TZ8))]
    assert plan.validate_plan_response(r) == []   # V-4, V-9, V-14 among them
    assert r["rule5_log"][1]["untraceable_values"] == ["2 小時"]


def test_e8_an_attached_planner_text_passes_validation():
    r = _result_with("", [])
    cand, route = r["candidates"][0], r["route"]
    text = template(cand, route)
    extra = "沿臺9線北上，11:30 前回到出發點。"
    checks = [check_traceability(t, candidate=cand, route_summary=route, mask_names=[])
              for t in (text, extra, text + extra)]
    assert [c.result for c in checks] == ["PASS", "PASS", "PASS"]
    r["explanation"].update(text=text, planner_text=extra, planner_text_status="attached",
                            rule5=rule5_result(checks[2]))
    r["rule5_log"] = [rule5_attempt(i + 1, o, c, CHECKED)
                      for i, (o, c) in enumerate(zip(("template", "planner", "final_output"), checks))]
    assert plan.validate_plan_response(r) == []


def test_e8_an_output_validation_error_with_a_failed_template_passes_validation():
    r = _result_with("", [], kind="output_validation_error")
    failed = check_traceability("路線約 85.0 公里。", candidate=r["candidates"][0],
                                route_summary=r["route"], mask_names=[])
    r["rule5_log"] = [rule5_attempt(1, "template", failed, CHECKED)]
    assert r["rule5_log"][0]["untraceable_values"] == ["85.0 公里"]
    assert plan.validate_plan_response(r) == []


def test_e8_a_failed_rule5_result_cannot_be_the_explanations_rule5():
    """V-14: explanation.rule5 must be the PASS; a FAIL from rule5_result is rejected there."""
    r = _result_with("計畫狀態：FEASIBLE。", [])
    assert plan.validate_plan_response(r) == []
    r["explanation"]["rule5"] = rule5_result(check("12 公里。"))
    assert any(m.startswith("V-14") for m in plan.validate_plan_response(r))


# ================================================================ AC(8) E-9 imports (DD-VAL-2; AB-7)


@pytest.mark.parametrize("filename", ["rule5.py", "__init__.py"])
def test_e9_ast_rule5_and_the_validator_package_import_only_what_dd_val_2_allows(filename):
    source = (VALIDATOR_DIR / filename).read_text(encoding="utf-8")
    names = val1._imports(source, f"moto_copilot.validator.{filename[:-3]}")
    assert names, filename
    assert val1._violations(names) == [], filename
    assert not any(n.startswith("moto_copilot.sources") for n in names)
    assert val1._io_violations(source) == [], filename


def test_e9_rule5_is_loaded_lazily_by_the_package():
    source = (VALIDATOR_DIR / "__init__.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    top_level = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert all("rule5" not in ast.dump(n) for n in top_level)  # only inside __getattr__
    for name in ("Rule5Check", "check_traceability", "rule5_result", "rule5_attempt"):
        assert validator._LAZY[name] == "rule5"
        assert name in validator.__all__ and name in dir(validator)
        assert getattr(validator, name) is getattr(rule5_module, name)


def _fresh(code: str) -> dict:
    full = ("import json, sys\n"
            f"sys.path.insert(0, {str(con1.SRC_DIR)!r})\n"
            "before = set(sys.modules)\n" + code +
            "print(json.dumps({'isolated': sys.flags.isolated, 'added': sorted(set(sys.modules) - before)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", full], capture_output=True, text=True,
                          check=True, cwd=con1.SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report


def test_e9_python_isolated_import_validator_and_rule5_load_no_planner_llm_sources_or_http():
    report = _fresh("import moto_copilot.validator as v\n"
                    "f = v.check_traceability\n"
                    "assert f.__module__ == 'moto_copilot.validator.rule5'\n"
                    "from moto_copilot.validator import *\n")
    assert "moto_copilot.validator.rule5" in report["added"]
    for name in report["added"]:
        assert not any(name == f or name.startswith(f + ".") for f in val1.RUNTIME_FORBIDDEN), name


def test_e9_python_isolated_bare_import_validator_does_not_load_rule5():
    report = _fresh("import moto_copilot.validator\n")
    assert "moto_copilot.validator.rule5" not in report["added"]
    assert [n for n in report["added"] if n.startswith("moto_copilot.")
            and not n.startswith("moto_copilot.validator")] == []


def test_c5_rule3_import_alone_still_loads_the_standard_library_only():
    """#30 C-5: tests/test_rule3.py is not changed; its runtime check is repeated here for the
    package with rule 5 in it."""
    report = _fresh("import moto_copilot.validator.rule3\n")
    for name in report["added"]:
        top = name.split(".")[0]
        if top == "moto_copilot":
            assert name in ("moto_copilot", "moto_copilot.validator", "moto_copilot.validator.rule3"), name
        else:
            assert top in sys.stdlib_module_names, name


# ================================================================ R5-6 and E-7


def test_r5_6_the_module_docstring_states_the_limits():
    doc = rule5_module.__doc__
    assert "pattern matching" in doc
    assert "does not claim to find every error" in doc


@pytest.mark.parametrize("path", [VALIDATOR_DIR / "rule5.py", VALIDATOR_DIR / "__init__.py",
                                  Path(__file__)])
def test_e7_wording(path):
    assert con1._wording_violations(path.read_text(encoding="utf-8"), con1.SPEC_5_5) == [], path.name


# ================================================================ decision-20261121-issue32-qda: CL-VAL-2 to CL-VAL-6
#
# R-32-3: every probe of the R1 record (issue-32-c1-r1.md section 5) fails, and the listed
# reverse cases pass. R-32-4: every fixed template shape passes under the new rules.

R1_PROBES = [
    # QDA-32-01 / CL-VAL-2: a road writing or a masked road name followed by a unit
    ("縣道 118 公里。", dict(road_names=["縣道118"]), (), ("￼公里",)),
    ("縣道118 公里。", dict(road_names=["縣道118"]), (), ("￼ 公里",)),
    # QDA-32-03 / CL-VAL-4: an incomplete road number
    ("經縣道 11。", dict(road_names=["縣道118線"]), (), ("縣道 11",)),
    # QDA-32-04 / CL-VAL-5 (i), (ii): format characters, U+FFFC, digits of other scripts
    ("999​公里", {}, (), ("999", "U+200B", "￼公里")),
    ("999­公里", {}, (), ("999", "U+00AD", "￼公里")),
    ("999⁠公里", {}, (), ("999", "U+2060", "￼公里")),
    ("999￼公里", {}, (), ("999", "U+FFFC", "￼公里")),
    ("٩٩٩ 公里", {}, (), ("٩٩٩", "￼ 公里")),
    ("९९९ 公里", {}, (), ("९९९", "￼ 公里")),
    # QDA-32-04 / CL-VAL-5 (iv): unit writings (999 is in no value set)
    ("999 kM", {}, (), ("999 kM",)),
    ("999 Liters", {}, (), ("999 Liters",)),
    # QDA-32-04 / CL-VAL-5 (iii): the sign and the whole number (the sources are positive)
    ("-330 分鐘", {}, (), ("-330 分鐘",)),
    ("-12.3 公里", dict(distance_m=12345), (), ("-12.3 公里",)),
    ("-7.4 公升", {}, (), ("-7.4 公升",)),
    ("1.30 天", {}, (), ("1.30 天",)),
    # QDA-32-05 / CL-VAL-6: names that do not qualify for masking
    ("999 公里", {}, (" ",), ("999 公里",)),
    ("999 公里", {}, ("公里",), ("999 公里",)),
    ("999%", {}, ("%",), ("999%",)),
    ("999 L", {}, ("L",), ("999 L",)),
    ("999 公里", {}, ("999",), ("999 公里",)),
]


@pytest.mark.parametrize("text, route_changes, masks, expected", R1_PROBES,
                         ids=[f"probe-{i:02d}" for i in range(len(R1_PROBES))])
def test_r_32_3_every_r1_probe_fails(text, route_changes, masks, expected):
    assert untraceable(text, route=route_summary(**route_changes), masks=masks) == expected


def test_r_32_3_the_sources_of_the_signed_probes_are_positive():
    """The signed probes fail although 330, 12.3 and 7.4 are values: the sign is compared too."""
    assert untraceable("330 分鐘、7.4 公升。") == ()
    assert untraceable("12.3 公里。", route=route_summary(distance_m=12345)) == ()


REVERSE_PASSES = [
    ("走縣道 136 線。", dict(road_names=["縣道136"]), ()),
    ("約 12.3 km。", dict(distance_m=12345), ()),
    ("約 12.3 KM。", dict(distance_m=12345), ()),
    ("需要自行確認：規則 4。", {}, ()),
    ("預設的餘裕係數 0.20。", {}, ()),
    ("走鄉道。", dict(road_names=["鄉道投 71 線"]), ()),
    ("加油安排：在台9線加油站加滿。", dict(road_names=["縣道 136"]), ("台9線加油站",)),
]


@pytest.mark.parametrize("text, route_changes, masks", REVERSE_PASSES,
                         ids=[f"reverse-{i}" for i in range(len(REVERSE_PASSES))])
def test_r_32_3_reverse_cases_pass(text, route_changes, masks):
    assert untraceable(text, route=route_summary(**route_changes), masks=masks) == ()


@pytest.mark.parametrize("names, writing, traceable", [
    (["縣道118線"], "縣道 11", False),
    (["縣道118線"], "縣道 118", True),
    (["縣道118線"], "縣道118線", True),
    (["縣道136"], "縣道 136 線", True),
    (["台9甲線"], "台9線", False),
    (["台9線（中橫公路）"], "台9線", True),
    (["台19線"], "台9線", False),
    (["台9線"], "台9甲線", False),
    (["國道 3 號"], "國道 3 號", True),
    (["國道 31 號"], "國道 3 號", False),
    (["市道 12 線"], "市道 12", True),
    (["市道 12 線"], "市道 1", False),
    (["鄉道投 71 線"], "鄉道", True),
    (["縣道 136"], "鄉道", False),
    (["南投71線"], "投71線", True),     # P6 finds 投71線; 南 before it is no digit
    (["投71線"], "南71線", False),
    (["12台9線"], "台9線", False),          # an ASCII digit just before the occurrence
    (["縣道118甲線"], "縣道 118", False),    # 甲 just after the occurrence
    (["台 9"], "台9線", False),             # 線 is dropped only for P3 to P5
    (["縣道 118、縣道 11"], "縣道 11", True),  # the second occurrence has the boundaries
])
def test_cl_val_4_road_writings_match_with_boundaries(names, writing, traceable):
    expected = () if traceable else (writing,)
    assert untraceable(f"經{writing}。", route=route_summary(road_names=names)) == expected


@pytest.mark.parametrize("name, qualifies", [
    ("台9線加油站", True), ("合成加油站", True), ("台 9 線", True), ("合成 12 公里路", True),
    ("Hilltop", True), ("  合成站  ", True),
    ("", False), (" ", False), ("站", False), ("公里", False), ("%", False), ("L", False),
    ("999", False), ("12 公里", False), ("3 km", False), ("（12）", False), ("1.5 L", False),
    ("10 分鐘", False), ("5 min", False), ("km m", False), ("k m", False), ("k.m", False),
])
def test_cl_val_6_names_that_qualify_for_masking(name, qualifies):
    """A name is used for masking only when it qualifies; a name that does not is not an error."""
    text = f"在{name.strip()} 999 公里處。" if name.strip() else "在 999 公里處。"
    got = untraceable(text, masks=[name])
    assert ("999 公里" in got) is True  # a qualifying name never hides the value after it
    assert rule5_module.is_mask_eligible(name) is qualifies
    assert validator.is_mask_eligible(name) is qualifies


def test_cl_val_6_a_qualifying_name_is_masked_and_one_that_does_not_is_not():
    assert untraceable("在合成站休息。", masks=["合成站"]) == ()
    assert untraceable("在 12 公里休息。", masks=["12 公里"]) == ("12 公里",)
    assert untraceable("主要道路：台 9 線。", route=route_summary(road_names=["  台 9 線  "])) == ()
    assert untraceable("在合成 12 站休息。", masks=["  合成 12 站  "]) == ()  # the name is stripped
    assert untraceable("在合成 12 站休息。", masks=["合成 13 站"]) == ("12",)


@pytest.mark.parametrize("text, expected", [
    ("￼公里", ("U+FFFC", "￼公里")),
    ("在合成站 公里。", ("￼ 公里",)),
    ("在合成站%。", ("￼%",)),
    ("在合成站 km。", ("￼ km",)),
    ("在合成站 KM。", ("￼ KM",)),
    ("在合成站 Liters。", ("￼ Liters",)),
    ("在合成站 min。", ("￼ min",)),
    ("在合成站 hrs。", ("￼ hrs",)),
    ("在合成站 m。", ("￼ m",)),
    ("在合成站 l。", ("￼ l",)),
    ("在合成站點餐。", ("￼點",)),
    ("在合成站 morning。", ()),
    ("在合成站 lunch。", ()),
    ("在合成站休息。", ()),
])
def test_cl_val_2_a_masked_name_followed_by_a_unit_is_untraceable(text, expected):
    assert untraceable(text, masks=["合成站"]) == expected


@pytest.mark.parametrize("text, expected", [
    ("​", ("U+200B",)),
    ("a­b⁠c﻿", ("U+00AD", "U+2060", "U+FEFF")),
    ("", ("U+E000",)),            # private use (Co)
    ("\U000e0001", ("U+E0001",)),       # language tag (Cf)
    ("͸", ("U+0378",)),            # unassigned (Cn)
    ("٩٣ 與 ๑", ("٩٣", "๑")),
    ("約 １２．３ 公里。", ("12.3 公里",)),  # full-width digits are ASCII after NFKC
])
def test_cl_val_5_i_ii_characters_and_other_digits(text, expected):
    assert untraceable(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("+330 分鐘。", ("+330 分鐘",)),
    ("−330 分鐘。", ("−330 分鐘",)),
    ("1,200 公尺。", ("1,200 公尺",)),
    ("330.0 分鐘。", ("330.0 分鐘",)),
    ("剩 7.4 升。", ()),
    ("剩 7.4 l。", ()),
    ("剩 7.4 litres。", ()),
    ("剩 7.4 Litre。", ()),
    ("約 84.0 千米。", ()),
    ("約 84.0 Km。", ()),
    ("餘裕 330 分。", ()),
    ("餘裕 330 min。", ()),
    ("餘裕 330 mins。", ()),
    ("餘裕 330 minutes。", ()),
    ("偏移 200 m。", ()),
    ("偏移 200 meters。", ()),
    ("偏移 150 metres。", ("150 metres",)),
    ("騎 2 h。", ("2 h",)),
    ("騎 2 hr。", ("2 hr",)),
    ("騎 3 hours。", ("3 hours",)),
    ("2 hp。", ("2",)),                 # h followed by a letter is no unit; 2 is left over
    ("330 minx。", ("330",)),
])
def test_cl_val_5_iii_iv_number_and_unit_writings(text, expected):
    assert untraceable(text) == expected


def test_cl_val_3_fragments_are_recorded_in_order_of_appearance_in_the_normalised_text():
    text = "１２ 公里，​經縣道 11，第 3 站，在合成站 公里。"
    assert untraceable(text, route=route_summary(road_names=["縣道118線"]), masks=["合成站"]) == (
        "12 公里", "U+200B", "縣道 11", "3", "￼ 公里")


@pytest.mark.parametrize("eta_known", [True, False])
@pytest.mark.parametrize("roads", [["台 9 線", "縣道 136"], ["台9線", "投71線"], ["鄉道投 71 線"], [],
                                   ["61"], ["61", "台 9 線"]])
@pytest.mark.parametrize("stations", [(), (NAMED_STATION,), ("台9線加油站", NAMED_STATION),
                                      ("合成 12 公里站",), (UNNAMED_STATION,),
                                      (UNNAMED_STATION, NAMED_STATION)])
@pytest.mark.parametrize("unknown_rules", [(), (1,), (2, 4), (1, 2, 3, 4)])
@pytest.mark.parametrize("distance_m, margin_s", [(84000, 19800), (12345, 0), (0, 59), (999, 119)])
def test_r_32_4_every_fixed_template_shape_passes_under_the_new_rules(
        eta_known, roads, stations, unknown_rules, distance_m, margin_s):
    """TX-EXPL S1 to S5 (S2a and S2b, S3 and S3r, with and without S4, with and without S5) in the
    DF formats, with named stations (AS-4 masks the checkpoint names), unnamed stations named by
    their TX-CPLABEL label (CL-VAL-7) and road names without a letter (CL-VAL-8): 1152 shapes,
    every one PASS."""
    cand = candidate(plan_status="CONDITIONAL" if unknown_rules else "FEASIBLE",
                     time_margin_s=margin_s)
    if not eta_known:
        cand.update(eta_typ_end=None, eta_safe_end=None, time_margin_s=None)
        for row in cand["fuel_plan"]["checkpoints"]:
            row.update(arrival_typ=None, arrival_safe=None)
    route = route_summary(road_names=list(roads), distance_m=distance_m)
    masks = [s for s in stations if s != UNNAMED_STATION]  # the label is no checkpoint name
    assert check(template(cand, route, stations, unknown_rules), cand, route, masks) == PASS_CHECK


def test_blocked_32_1_resolved_a_template_naming_an_unnamed_station_by_its_id_passes():
    """BLOCKED-32-1, resolved by decision-20261121-issue32-qda 8.1 (CL-VAL-7): TX-CPLABEL names a
    fuel station whose name is null 加油站（{checkpoint_id}）; rule 5 masks the checkpoint IDs of
    the candidate's fuel plan, so the template passes."""
    cand, route = candidate(), route_summary()
    text = template(cand, route, [UNNAMED_STATION])
    assert "加油站（RS-0a1b2c3d4e-CP02）" in text
    assert untraceable(text, cand=cand, route=route) == ()


# ================================================================ decision-20261121-issue32-qda 8: CL-VAL-7 to CL-VAL-9


@pytest.mark.parametrize("text, expected", [
    ("在 RS-0a1b2c3d4e-CP05 結束。", ()),          # the end checkpoint of the fuel plan
    ("路線 RS-0a1b2c3d4e，快照 SN-0a1b2c3d4e，折返點 RS-0a1b2c3d4e-CP03。", ()),
    ("在 RS-0a1b2c3d4e-CP04 休息。", ("04",)),    # not a checkpoint of the fuel plan
    ("在 RS-0a1b2c3d4e-CP09 休息。", ("09",)),
    ("在 RS-ffffffff00-CP02 休息。", ("00", "02")),  # another route: only its letters are left
    ("RS-0a1b2c3d4e-CP02 12 公里。", ("12 公里",)),
])
def test_cl_val_7_identifiers_of_the_checked_structures_are_masked(text, expected):
    assert untraceable(text) == expected


def test_cl_val_7_identifiers_are_masked_without_the_eligibility_test():
    route = route_summary(snapshot_id=None, turnaround_checkpoint_id=None)
    # without the snapshot in the route summary its digits are left over (the - is the sign of 0)
    assert untraceable("快照 SN-0a1b2c3d4e。", route=route) == ("-0", "1", "2", "3", "4")
    # CP04 is no fuel checkpoint: it is masked only as the route summary's turnaround checkpoint
    assert untraceable("折返點 RS-0a1b2c3d4e-CP04。", route=route) == ("04",)
    turn = route_summary(turnaround_checkpoint_id="RS-0a1b2c3d4e-CP04")
    assert untraceable("折返點 RS-0a1b2c3d4e-CP04。", route=turn) == ()


@pytest.mark.parametrize("where, value, error", [
    ("checkpoint", "RS-0a1b2c3d4e-CPX", ValueError), ("checkpoint", None, ValueError),
    ("checkpoint", 7731, ValueError), ("checkpoint", "rs-0a1b2c3d4e-CP02", ValueError),
    ("route_id", "RS-0A1B2C3D4E", ValueError), ("route_id", None, ValueError),
    ("snapshot_id", "SN-xyz", ValueError), ("snapshot_id", 12, ValueError),
    ("turnaround_checkpoint_id", "RS-0a1b2c3d4e", ValueError),
    ("turnaround_checkpoint_id", "RS-0a1b2c3d4e-CP03\n", ValueError),
])
def test_cl_val_7_identifiers_must_match_their_pattern(where, value, error):
    cand, route = candidate(), route_summary()
    if where == "checkpoint":
        cand["fuel_plan"]["checkpoints"][1]["checkpoint_id"] = value
    else:
        route[where] = value
    with pytest.raises(error):
        check_traceability("沒有數值的文字。", candidate=cand, route_summary=route, mask_names=[])


def test_cl_val_7_a_missing_identifier_field_is_an_error():
    cand = candidate()
    del cand["fuel_plan"]["checkpoints"][0]["checkpoint_id"]
    with pytest.raises(ValueError):
        check_traceability("x", candidate=cand, route_summary=route_summary(), mask_names=[])
    route = route_summary()
    del route["snapshot_id"]
    with pytest.raises(ValueError):
        check_traceability("x", candidate=candidate(), route_summary=route, mask_names=[])


def test_cl_val_8_road_names_are_masked_without_the_eligibility_test():
    route = route_summary(road_names=["61"])
    assert not validator.is_mask_eligible("61")
    assert untraceable("主要道路：61。", route=route) == ()
    assert untraceable("走 61 分鐘。", route=route) == ("\ufffc 分鐘",)   # CL-VAL-2
    assert untraceable("主要道路：61。") == ("61",)                       # not a road name here
    assert untraceable("主要道路：61。", masks=["61"]) == ("61",)          # a caller name must qualify
    assert untraceable("主要道路：61。", route=route_summary(road_names=["  61  "])) == ()  # stripped


@pytest.mark.parametrize("text, expected", [
    ("距離，12.3 公里。", ()),                      # NFKC: ,12.3 公里; the , follows no digit
    ("距離，12 公里。", ("12 公里",)),
    ("距離、12.3 公里。", ()),
    ("約 1,200 公里。", ("1,200 公里",)),
    ("約 1.30 天。", ("1.30 天",)),
    ("約 12,3 公里。", ("12", "3")),                # 3 follows a , that follows a digit
    ("約 12.3.4 公里。", ("12.3", "4")),         # 4 follows a . that follows a digit
])
def test_cl_val_9_numbers_after_punctuation(text, expected):
    assert untraceable(text, route=route_summary(distance_m=12345)) == expected


@pytest.mark.parametrize("name, eligible", [
    ("合成加油站", True), ("  合成站  ", True), ("台9線加油站", True), ("Ｈｉｌｌ", True),
    ("101", False), ("", False), ("站", False), ("12 公里", False), ("ｋｍ", False),
])
def test_is_mask_eligible(name, eligible):
    assert validator.is_mask_eligible(name) is eligible


@pytest.mark.parametrize("name", [None, 101, b"name", ["合成站"]])
def test_is_mask_eligible_rejects_a_name_that_is_not_a_str(name):
    with pytest.raises(TypeError) as info:
        validator.is_mask_eligible(name)
    assert info.value.__context__ is None and "101" not in val1._chain_text(info.value)
    assert str(info.value) == "name must be a str"  # the module's fixed message
