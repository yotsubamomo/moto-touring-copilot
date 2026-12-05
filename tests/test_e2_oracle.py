"""E2-4 (Issue #50): the E2 Oracle (`experiments/e2/oracle.py`).

SPEC-E2 v1 OR-1 to OR-9 with CL-E2-2 (AC(10)), CL-E2-4, CL-E2-6 (AC(11)), CL-E2-7, CL-E2-9,
CL-E2-10 and CL-E2-11 (AC(12))
(`docs/governance/records/decisions/derivation-spec-e2.md` section 5.4, Ticket section 6.4,
clarifications in section 14). AC(1) to AC(11) of the Ticket each have named tests below.

Every value here is synthetic. `tests/fixtures/e2/oracle-confirmation-v1.json` was written by a
generator whose `expected` values are literals worked out by hand (the generator never runs the
Oracle); the E2-2 fixtures (`E2-BANK-v1.json` and the rest) are read, never changed. Names are
invented (合成站甲, ...), ids are invented, the date is one invented day and no coordinate is used
by these tests. No GPX, no `data/` file, no `.env` and no network; no number here is an E2 result.
"""
from __future__ import annotations

import ast
import builtins
import copy
import datetime as dt
import importlib.util
import io
import json
import os
import pathlib
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts.freeze_manifest import rule_b_file_sha256, rule_t_file_sha256

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
MODULE_PATH = E2_DIR / "oracle.py"
BANK_PATH = E2_DIR / "bank.py"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"
CASES_PATH = FIXTURES / "oracle-confirmation-v1.json"

# oracle.py imports its sibling bank.py by name, as a script in experiments/e2/ would.
sys.path.insert(0, str(E2_DIR))
try:
    _SPEC = importlib.util.spec_from_file_location("e2_oracle", MODULE_PATH)
    oracle = importlib.util.module_from_spec(_SPEC)
    sys.modules[_SPEC.name] = oracle
    _SPEC.loader.exec_module(oracle)
finally:
    sys.path.remove(str(E2_DIR))
bank = oracle.bank

D = "2026-12-10"


def t(hm: str, s: str = "00", day: str = D) -> str:
    return f"{day}T{hm}:{s}+08:00"


def at(hm: str, s: str = "00", day: str = D) -> dt.datetime:
    return dt.datetime.fromisoformat(t(hm, s, day))


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


# ================================================================ synthetic builders
RID = "RS-00000000a1"
PROFILE = {"version": "E2-PROFILE-v1", "tank_capacity_l": 10, "consumption_l_per_100km": 5,
           "reserve_pct": 20, "refuel_duration_min": 10, "default_break_interval_min": 90,
           "default_break_duration_min": 15, "start_anchor": None}
"""Tank 10 L, reserve 2 L, 0.5 L per 10 km."""


def route(stations=(("CP02", 2, "合成站甲", "ST-1"),), n=4, trip="one_way", turn=None, length=10000):
    checkpoints = [{"checkpoint_id": f"{RID}-CP01", "kind": "start", "after_seg_count": 0, "name": "合成起點",
                    "station_ref": None}]
    middle = [(after, {"checkpoint_id": f"{RID}-{cp}", "kind": "fuel_station", "after_seg_count": after,
                       "name": name, "station_ref": ref}) for cp, after, name, ref in stations]
    if turn is not None:
        middle.append((turn, {"checkpoint_id": f"{RID}-CPT", "kind": "turnaround", "after_seg_count": turn,
                              "name": "合成折返點", "station_ref": None}))
    checkpoints += [c for _, c in sorted(middle, key=lambda x: x[0])]
    checkpoints.append({"checkpoint_id": f"{RID}-CP99", "kind": "end", "after_seg_count": n, "name": "合成終點",
                        "station_ref": None})
    return {"trip_type": trip,
            "route_segments": [{"seg_index": i, "length_m": length, "cum_length_m": length * (i + 1)} for i in range(n)],
            "checkpoints": checkpoints}


def seg(i, cum, after=False, towns=("SYN-T1",), reason=None, partial=False):
    return {"seg_index": i, "cum_length_m": cum, "after_turnaround": after,
            "towns": list(towns) if towns is not None else None, "town_null_reason": reason,
            "partially_unmapped": partial}


def period(a, b, pop):
    return {"start": t(a), "end": t(b), "pop": pop}


LOW = [period("06:00", "18:00", 20)]
MID = [period("06:00", "18:00", 50)]
HIGH = [period("06:00", "18:00", 80)]
NULL = [period("06:00", "18:00", None)]


def table(segments, forecast):
    return {"segments": segments, "forecast": forecast}


def ow_table(forecast=None, n=4):
    return table([seg(i, 10000 * (i + 1)) for i in range(n)], forecast or {"SYN-T1": LOW})


def rt(towns, forecast, reasons=None, partial=None, n=4, turn=2):
    reasons = reasons or [None] * n
    partial = partial or [False] * n
    return table([seg(i, 10000 * (i + 1), i >= turn, towns[i], reasons[i], partial[i]) for i in range(n)], forecast)


HAND = {"safe_duration_s": 7200, "typ_duration_s": 6000, "safe_duration_norest_s": 6600,
        "typ_duration_norest_s": 5400}


def question(qid="Q01", fuel=50, latest="17:00", trip="one_way", scenario=()):
    return {"question_id": qid, "question_type": "simulated_scenario", "route_id": RID, "trip_type": trip,
            "plan_date": D, "earliest_departure": t("08:00"), "latest_arrival": t(latest),
            "start_fuel_pct": fuel, "scenario": list(scenario), "weather_origin": "real", "bundle_id": "DB-01",
            "text": f"合成測試題 {qid}。", "route_text": "單向，約 40 公里（題目給定的事實）。"}


def entry(status="CONDITIONAL", r=("PASS", "PASS", "PASS", "UNKNOWN"), missing=(), rule3_table=None, hand=None):
    return {"expected_status": status, "expected_rules": dict(zip(("1", "2", "3", "4"), r)),
            "missing_items": list(missing), "rule3_table": rule3_table or ow_table(),
            "hand_values": dict(hand or HAND)}


DUSK = {"civil_dusk": t("17:30"), "unknown_class": None, "evidence": None, "origin": "real"}
DUSK_NONE = {"civil_dusk": None, "unknown_class": "NO_SOURCE", "evidence": None, "origin": "real"}
HOURS = {"ST-1": [[t("06:00"), t("22:00")]]}
ROAD_NONE = {"source_available": False, "events": [], "evidence": None, "origin": "real"}
ROAD_CLOSURE = {"source_available": True, "events": [["EVT-1", "closure"]], "evidence": None, "origin": "simulated"}


def ctx(q=None, e=None, dusk=DUSK, hours=None, road=ROAD_NONE, r=None, profile=None):
    return oracle.context(q or question(), e or entry(), profile or dict(PROFILE), dusk,
                          HOURS if hours is None else hours, road, r or route())


def answer(qid="Q01", outcome="plan", status="CONDITIONAL", dep="08:00", typ="09:40", safe="10:00", ids=(),
           names=(), dusk=t("17:30"), rules=("PASS", "PASS", "PASS", "UNKNOWN"), unknown=("road_events",),
           kind=None, group="A2"):
    return {"question_id": qid, "group": group, "status_origin": "validator" if group == "A3" else "llm_declared",
            "outcome": outcome, "no_answer_kind": kind, "plan_status": status,
            "departure_at": t(dep) if dep else None, "arrival_end_typ_at": t(typ) if typ else None,
            "arrival_end_safe_at": t(safe) if safe else None, "refuel_checkpoint_ids": list(ids),
            "refuel_station_names": list(names), "civil_dusk_at": dusk,
            "rule_results": dict(zip(("1", "2", "3", "4"), rules)) if rules else dict.fromkeys(("1", "2", "3", "4")),
            "unknown_items": list(unknown), "explanation": "合成說明（評分不讀）。"}


REFUSAL = answer(outcome="refusal", status="INFEASIBLE", dep=None, typ=None, safe=None, dusk=None, rules=None,
                 unknown=())
NO_ANSWER = {**answer(outcome="no_answer", status=None, dep=None, typ=None, safe=None, dusk=None, rules=None,
                      unknown=(), kind="invalid_output"), "explanation": None}
MODEL_REFUSAL = {**NO_ANSWER, "outcome": "refusal", "no_answer_kind": "model_refusal"}
"""CL-E2-11 (c): the two answers without a valid output, every field empty."""


# ================================================================ the E2-2 fixtures, read only
def _ref(path: Path, reader) -> oracle.FileRef:
    return oracle.FileRef(path, reader(path).sha256)


def frozen_refs() -> dict:
    return {
        "bank_file": _ref(FIXTURES / "E2-BANK-v1.json", bank.read_bank),
        "key_file": _ref(FIXTURES / "E2-KEY-v1.json", bank.read_answer_key),
        "profile_file": _ref(FIXTURES / "E2-PROFILE-v1.json", bank.read_profile),
        "bundle_files": [_ref(p, bank.read_bundle) for p in sorted(FIXTURES.glob("bundle-*.json"))],
        "catalog_files": [_ref(p, bank.read_catalog) for p in sorted(FIXTURES.glob("catalog-*.json"))],
    }


FROZEN = oracle.load_frozen(**frozen_refs())


def fctx(qid: str) -> oracle.Context:
    return FROZEN.contexts[qid]


def with_entry(c: oracle.Context, **changes) -> oracle.Context:
    e = copy.deepcopy(dict(c.entry))
    for key, value in changes.items():
        if key.startswith("rule"):
            e["expected_rules"][key[-1]] = value
        else:
            e[key] = value
    return c._replace(entry=e)


def cases() -> list:
    return json.loads(CASES_PATH.read_bytes().decode("utf-8"))


# ================================================================ AC (1) OR-8
def test_ac1_every_confirmation_case_agrees_with_its_hand_verified_expected_value():
    data = cases()
    assert oracle.confirmation_violations(data) == []
    assert oracle.run_confirmation(data) == []


def test_ac1_the_cases_cover_what_or8_asks_for():
    assert oracle.confirmation_coverage_gaps(cases()) == []
    kinds = {c["kind"] for c in cases()}
    assert kinds == set(oracle.CASE_KINDS)


def test_ac1_the_cases_include_the_rest_dependent_question_expected_to_be_refused():
    rest = [c for c in cases() if c["kind"] == "expected_status" and "OR5-RULE1-REST" in c["expected"]["violations"]]
    assert rest
    for case in rest:
        assert oracle.expected_state_violations(oracle._case_context(case["input"])) == ["OR5-RULE1-REST"]


def test_ac1_the_cases_include_two_towns_each_fixed_expected_accepted():
    # CL-E2-10 (iii): a time_invariance case whose in-scope segment has two towns at two fixed classes.
    found = []
    for c in cases():
        if c["kind"] != "time_invariance" or c["expected"] != {"time_invariant": True}:
            continue
        data = c["input"]
        w0, w1 = oracle._time(data["earliest_departure"]), oracle._time(data["latest_arrival"])
        for i in oracle.rule3_scope(data["rule3_table"], data["trip_type"], "A"):
            towns = data["rule3_table"]["segments"][i]["towns"] or []
            classes = [oracle._town_state(data["rule3_table"]["forecast"][t], w0, w1)[2] for t in towns]
            if len(towns) >= 2 and len(set().union(*classes)) >= 2:
                found.append(c["case_id"])
    assert found


def test_ac1_the_cases_include_a_dusk_fail_case():
    assert [c["case_id"] for c in cases() if c["kind"] == "expected_status"
            and c["expected"]["violations"] == ["OR5-DUSK-FAIL"]]


def test_ac1_expected_values_come_from_the_cases_not_from_the_oracle():
    data = cases()
    position = next(i for i, c in enumerate(data) if c["kind"] == "rule3_scheme_a" and c["expected"]["result"] == "FAIL")
    data[position]["expected"] = {"result": "PASS", "reason": None}
    found = oracle.run_confirmation(data)
    assert len(found) == 1 and f"oracle_confirmation[{position}]" in found[0]


def test_ac1_running_the_cases_does_not_change_them_or_the_file():
    before = CASES_PATH.read_bytes()
    data = cases()
    snapshot = copy.deepcopy(data)
    oracle.run_confirmation(data)
    oracle.confirmation_coverage_gaps(data)
    assert data == snapshot
    assert CASES_PATH.read_bytes() == before


def test_ac1_a_structurally_bad_case_list_is_not_run():
    data = cases()
    del data[0]["expected"]
    with pytest.raises(oracle.OracleInputError):
        oracle.run_confirmation(data)


def test_ac1_the_cases_fit_the_answer_key_container_of_bank():
    key = json.loads((FIXTURES / "E2-KEY-v1.json").read_bytes().decode("utf-8"))
    key["oracle_confirmation"] = cases()
    assert bank.answer_key_violations(key) == []


@pytest.mark.parametrize("drop", ["PASS", "FAIL", "UNKNOWN"])
@pytest.mark.parametrize("kind", ["rule3_scheme_a", "rule3_scheme_b"])
def test_ac1_coverage_gap_for_a_missing_rule3_result(kind, drop):
    data = [c for c in cases() if not (c["kind"] == kind and c["expected"]["result"] == drop)]
    assert f"no {kind} case expects {drop} (OR-8)" in oracle.confirmation_coverage_gaps(data)


def test_ac1_coverage_gap_when_the_dusk_fail_case_is_missing():
    data = [c for c in cases() if not (c["kind"] == "expected_status"
                                       and "OR5-DUSK-FAIL" in c["expected"]["violations"])]
    assert oracle.confirmation_coverage_gaps(data) == ["no expected_status case reports OR5-DUSK-FAIL (CL-E2-9 (3))"]


TWO_TOWN_GAP = ("no time_invariance case has two towns of one segment fixed at different classes, expected accepted "
                "(CL-E2-10 (iii))")


def test_ac1_coverage_gap_when_the_two_fixed_towns_case_is_missing():
    data = [c for c in cases() if c["case_id"] != "OC51"]
    assert oracle.confirmation_coverage_gaps(data) == [TWO_TOWN_GAP]


def test_ac1_the_two_fixed_towns_case_needs_two_non_null_different_classes_and_acceptance():
    base = [c for c in cases() if c["case_id"] != "OC51"]
    oc51 = next(c for c in cases() if c["case_id"] == "OC51")
    same = copy.deepcopy(oc51)                       # both towns low: not two classes
    same["input"]["rule3_table"]["forecast"]["SYN-T2"][0]["pop"] = 20
    assert TWO_TOWN_GAP in oracle.confirmation_coverage_gaps(base + [same])
    one_town = copy.deepcopy(oc51)                   # one town only on the segment
    one_town["input"]["rule3_table"]["segments"][3]["towns"] = ["SYN-T1"]
    del one_town["input"]["rule3_table"]["forecast"]["SYN-T2"]
    assert TWO_TOWN_GAP in oracle.confirmation_coverage_gaps(base + [one_town])
    rejected = copy.deepcopy(oc51)                   # expected not accepted
    rejected["expected"]["time_invariant"] = False
    assert TWO_TOWN_GAP in oracle.confirmation_coverage_gaps(base + [rejected])
    # OC52 (one town fixed, the other null) alone does not count as two different classes
    assert any(c["case_id"] == "OC52" for c in base)
    assert oracle.confirmation_coverage_gaps(base + [oc51]) == []


def test_ac1_coverage_gap_for_a_fact_never_violated_and_for_the_rest_case():
    data = [c for c in cases() if not (c["kind"] == "oracle_fact" and c["expected"]["violations"] == ["OF-3"])]
    data = [c for c in data if not (c["kind"] == "expected_status" and "OR5-RULE1-REST" in c["expected"]["violations"])]
    gaps = oracle.confirmation_coverage_gaps(data)
    assert "no oracle_fact case violates OF-3 (OR-8)" in gaps
    assert "no expected_status case depends on the rest arrangement (CL-E2-4)" in gaps


# ================================================================ AC (2) OR-3 and CL-E2-7
def r3(tab, trip="one_way", scheme="A", w0=at("08:00"), w1=at("17:00")):
    return oracle.rule3(tab, trip, w0, w1, scheme)


def test_ac2_one_way_last_20_percent_includes_the_segment_crossing_the_80_percent_point():
    tab = table([seg(0, 10000), seg(1, 35000, towns=["SYN-T2"]), seg(2, 40000)], {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert oracle.rule3_scope(tab, "one_way", "A") == [1, 2]
    assert r3(tab) == ("FAIL", None)


def test_ac2_a_segment_ending_exactly_at_80_percent_is_outside_the_scope():
    tab = table([seg(0, 10000), seg(1, 32000, towns=["SYN-T2"]), seg(2, 40000)], {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert oracle.rule3_scope(tab, "one_way", "A") == [2]
    assert r3(tab) == ("PASS", None)


def test_ac2_round_trip_scheme_a_reads_only_after_the_turnaround_scheme_b_the_last_20_percent():
    tab = rt([["SYN-T1"], ["SYN-T2"], ["SYN-T2"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert oracle.rule3_scope(tab, "round_trip", "A") == [2, 3]
    assert oracle.rule3_scope(tab, "round_trip", "B") == [3]
    assert r3(tab, "round_trip", "A") == ("FAIL", None)
    assert r3(tab, "round_trip", "B") == ("PASS", None)


def test_ac2_round_trip_alert_before_the_turnaround_only_passes_under_scheme_a():
    tab = rt([["SYN-T2"], ["SYN-T2"], ["SYN-T1"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert r3(tab, "round_trip", "A") == ("PASS", None)


def test_ac2_a_segment_with_several_towns_takes_the_highest():
    tab = rt([["SYN-T1"], ["SYN-T1"], ["SYN-T1", "SYN-T2"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert r3(tab, "round_trip", "A") == ("FAIL", None)
    mid = rt([["SYN-T1"], ["SYN-T1"], ["SYN-T1", "SYN-T2"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": MID})
    assert r3(mid, "round_trip", "A") == ("PASS", None)


@pytest.mark.parametrize("reason", ["outside_boundaries", "no_forecast_location"])
def test_ac2_a_segment_without_a_town_is_unknown_not_pass(reason):
    tab = rt([["SYN-T1"], ["SYN-T1"], None, ["SYN-T1"]], {"SYN-T1": LOW}, reasons=[None, None, reason, None])
    assert r3(tab, "round_trip", "A") == ("UNKNOWN", "R3_AREA_UNMAPPED")


def test_ac2_pop_null_in_the_window_is_forecast_unavailable():
    tab = ow_table({"SYN-T1": NULL})
    assert r3(tab) == ("UNKNOWN", "R3_FORECAST_UNAVAILABLE")


def test_ac2_a_window_partly_not_covered_is_out_of_coverage():
    tab = ow_table({"SYN-T1": [period("06:00", "12:00", 20)]})
    assert r3(tab) == ("UNKNOWN", "R3_OUT_OF_COVERAGE")
    gap = ow_table({"SYN-T1": [period("06:00", "10:00", 20), period("11:00", "18:00", 20)]})
    assert r3(gap) == ("UNKNOWN", "R3_OUT_OF_COVERAGE")
    starts_late = ow_table({"SYN-T1": [period("09:00", "18:00", 20)]})
    assert r3(starts_late) == ("UNKNOWN", "R3_OUT_OF_COVERAGE")


def test_ac2_a_town_whose_periods_miss_the_window_is_out_of_coverage():
    tab = ow_table({"SYN-T1": [period("18:00", "23:00", 20)]})
    assert r3(tab) == ("UNKNOWN", "R3_OUT_OF_COVERAGE")


def test_ac2_a_period_only_touching_the_window_is_not_taken():
    tab = ow_table({"SYN-T1": [period("00:00", "08:00", 90), period("08:00", "17:00", 20),
                               period("17:00", "23:00", 90)]})
    assert r3(tab) == ("PASS", None)


def test_ac2_every_period_overlapping_the_window_is_taken():
    tab = ow_table({"SYN-T1": [period("06:00", "12:00", 20), period("12:00", "18:00", 75)]})
    assert r3(tab) == ("FAIL", None)


@pytest.mark.parametrize("forecast,reasons,expected", [
    # FORECAST_UNAVAILABLE and OUT_OF_COVERAGE -> FORECAST_UNAVAILABLE
    ({"SYN-T1": [period("06:00", "12:00", None)]}, None, "R3_FORECAST_UNAVAILABLE"),
    # OUT_OF_COVERAGE and AREA_UNMAPPED -> OUT_OF_COVERAGE
    ({"SYN-T1": [period("06:00", "12:00", 20)]}, "unmapped", "R3_OUT_OF_COVERAGE"),
    # FORECAST_UNAVAILABLE and AREA_UNMAPPED -> FORECAST_UNAVAILABLE
    ({"SYN-T1": NULL}, "unmapped", "R3_FORECAST_UNAVAILABLE"),
])
def test_ac2_several_missing_reasons_take_the_first_code_of_section_3_1(forecast, reasons, expected):
    segments = [seg(0, 10000), seg(1, 35000), seg(2, 40000)]
    if reasons == "unmapped":
        segments[2] = seg(2, 40000, towns=None, reason="outside_boundaries")
    assert r3(table(segments, forecast)) == ("UNKNOWN", expected)


def test_ac2_the_reason_code_order_is_spec_resolution_section_3_1():
    assert oracle.R3_REASON_ORDER == ("R3_ETA_UNKNOWN", "R3_FORECAST_UNAVAILABLE", "R3_OUT_OF_COVERAGE",
                                      "R3_AREA_UNMAPPED")


def test_ac2_an_alert_outside_the_scope_does_not_change_the_result():
    tab = table([seg(0, 10000, towns=["SYN-T2"]), seg(1, 20000, towns=["SYN-T2"]), seg(2, 30000), seg(3, 40000)],
                {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert r3(tab) == ("PASS", None)
    unknown_outside = table([seg(0, 10000, towns=None, reason="outside_boundaries"), seg(1, 40000)], {"SYN-T1": LOW})
    assert r3(unknown_outside) == ("PASS", None)


def test_ac2_partially_unmapped_with_a_high_town_is_fail():
    tab = rt([["SYN-T1"], ["SYN-T1"], ["SYN-T2"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": HIGH},
             partial=[False, False, True, False])
    assert r3(tab, "round_trip") == ("FAIL", None)


def test_ac2_partially_unmapped_without_a_high_town_is_unknown_area_unmapped():
    tab = rt([["SYN-T1"]] * 4, {"SYN-T1": LOW}, partial=[False, False, True, False])
    assert r3(tab, "round_trip") == ("UNKNOWN", "R3_AREA_UNMAPPED")


def test_ac2_fail_comes_first_when_another_part_lacks_a_pop():
    # one town high, another of the same segment null
    tab = ow_table({"SYN-T1": LOW})
    tab["segments"][3]["towns"] = ["SYN-T1", "SYN-T3"]
    tab["forecast"]["SYN-T1"] = HIGH
    tab["forecast"]["SYN-T3"] = NULL
    assert r3(tab) == ("FAIL", None)
    # one segment high, another segment in scope unmapped
    tab2 = table([seg(0, 10000), seg(1, 35000, towns=["SYN-T2"]), seg(2, 40000, towns=None, reason="outside_boundaries")],
                 {"SYN-T1": LOW, "SYN-T2": HIGH})
    assert r3(tab2) == ("FAIL", None)
    # the same town: high in one period, uncovered in another part of the window
    tab3 = ow_table({"SYN-T1": [period("06:00", "12:00", 85)]})
    assert r3(tab3) == ("FAIL", None)


def test_ac2_pop_69_is_not_high_and_70_is():
    assert r3(ow_table({"SYN-T1": [period("06:00", "18:00", 69)]})) == ("PASS", None)
    assert r3(ow_table({"SYN-T1": [period("06:00", "18:00", 70)]})) == ("FAIL", None)


def test_ac2_an_unknown_scheme_is_an_error():
    with pytest.raises(ValueError):
        oracle.rule3_scope(ow_table(), "one_way", "C")


def test_ac2_question_rule3_uses_the_question_window():
    c = ctx(q=question(latest="11:00"), e=entry(rule3_table=ow_table({"SYN-T1": [period("06:00", "12:00", 20)]})))
    assert oracle.question_rule3(c, "A") == ("PASS", None)
    c2 = ctx(e=entry(rule3_table=ow_table({"SYN-T1": [period("06:00", "12:00", 20)]})))
    assert oracle.question_rule3(c2, "A") == ("UNKNOWN", "R3_OUT_OF_COVERAGE")


def scheme_b_only_variant_table():
    variant = [period("06:00", "12:00", 20), period("12:00", "18:00", 50)]
    cums = [10000, 20000, 30000, 40000, 42000]
    towns = [["SYN-T1"], ["SYN-T1"], ["SYN-T1"], ["SYN-T2"], ["SYN-T1"]]
    return table([seg(i, cums[i], i >= 4, towns[i]) for i in range(5)], {"SYN-T1": LOW, "SYN-T2": variant})


# ================================================================ AC (3) OR-4
def ti(tab, trip="one_way", w0=at("08:00"), w1=at("17:00"), scheme="A"):
    return oracle.time_invariance_violations(tab, trip, w0, w1, scheme)


def test_ac3_two_pop_classes_in_the_window_are_refused():
    tab = ow_table({"SYN-T1": [period("06:00", "12:00", 20), period("12:00", "18:00", 50)]})
    found = ti(tab)
    assert found == ["rule3_table.segments[3].towns[0] has more than one PoP class within the window (OR-4)"]


def test_ac3_all_null_is_accepted():
    assert ti(ow_table({"SYN-T1": NULL})) == []
    assert ti(ow_table({"SYN-T1": [period("06:00", "12:00", None), period("12:00", "18:00", None)]})) == []
    assert ti(table([seg(0, 10000), seg(1, 40000, towns=None, reason="outside_boundaries")], {"SYN-T1": LOW})) == []


def test_ac3_one_class_through_several_periods_is_accepted():
    assert ti(ow_table({"SYN-T1": [period("06:00", "12:00", 10), period("12:00", "18:00", 30)]})) == []


def test_ac3_an_uncovered_part_and_a_non_null_class_are_refused():
    assert ti(ow_table({"SYN-T1": [period("06:00", "12:00", 20)]}))
    assert ti(ow_table({"SYN-T1": [period("06:00", "12:00", None), period("12:00", "18:00", 20)]}))


def test_ac3_an_uncovered_part_and_null_only_is_accepted():
    assert ti(ow_table({"SYN-T1": [period("06:00", "12:00", None)]})) == []


def test_ac3_variation_outside_the_scope_is_not_checked():
    tab = table([seg(0, 10000, towns=["SYN-T2"]), seg(1, 40000)],
                {"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", 20), period("12:00", "18:00", 90)]})
    assert ti(tab) == []


def test_ac3_round_trip_scope_is_scheme_a():
    tab = rt([["SYN-T2"], ["SYN-T2"], ["SYN-T1"], ["SYN-T1"]],
             {"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", 20), period("12:00", "18:00", 90)]})
    assert ti(tab, "round_trip") == []
    tab2 = rt([["SYN-T1"], ["SYN-T1"], ["SYN-T2"], ["SYN-T1"]],
              {"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", 20), period("12:00", "18:00", 90)]})
    assert ti(tab2, "round_trip") == ["rule3_table.segments[2].towns[0] has more than one PoP class within the "
                                      "window (OR-4)"]


def test_ac3_two_towns_of_one_segment_each_fixed_at_a_different_class_are_accepted():
    # CL-E2-10 (i): time invariance is per town; the segment may show two classes.
    tab = ow_table({"SYN-T1": LOW, "SYN-T2": MID})
    tab["segments"][3]["towns"] = ["SYN-T1", "SYN-T2"]
    assert ti(tab) == []
    high_and_low = ow_table({"SYN-T1": LOW, "SYN-T2": HIGH})
    high_and_low["segments"][3]["towns"] = ["SYN-T1", "SYN-T2"]
    assert ti(high_and_low) == []


def test_ac3_one_town_fixed_and_another_all_null_are_accepted():
    tab = ow_table({"SYN-T1": LOW, "SYN-T3": NULL})
    tab["segments"][3]["towns"] = ["SYN-T1", "SYN-T3"]
    assert ti(tab) == []
    uncovered = ow_table({"SYN-T1": LOW, "SYN-T3": [period("18:00", "23:00", 20)]})   # SYN-T3 never covers W
    uncovered["segments"][3]["towns"] = ["SYN-T1", "SYN-T3"]
    assert ti(uncovered) == []


def test_ac3_any_one_town_of_a_segment_with_two_classes_is_refused():
    tab = ow_table({"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", 20), period("12:00", "18:00", 50)]})
    tab["segments"][3]["towns"] = ["SYN-T1", "SYN-T2"]
    assert ti(tab) == ["rule3_table.segments[3].towns[1] has more than one PoP class within the window (OR-4)"]
    # one town with a non-null class and an uncovered part, next to a fixed town
    tab2 = ow_table({"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", 20)]})
    tab2["segments"][3]["towns"] = ["SYN-T1", "SYN-T2"]
    assert ti(tab2) == ["rule3_table.segments[3].towns[1] has more than one PoP class within the window (OR-4)"]
    # one town with a null pop period and a non-null period
    tab3 = ow_table({"SYN-T1": LOW, "SYN-T2": [period("06:00", "12:00", None), period("12:00", "18:00", 20)]})
    tab3["segments"][3]["towns"] = ["SYN-T1", "SYN-T2"]
    assert ti(tab3)


def test_ac3_a_partly_unmapped_segment_is_judged_on_its_listed_towns():
    tab = ow_table({"SYN-T1": LOW})
    tab["segments"][3]["partially_unmapped"] = True
    assert ti(tab) == []
    tab["forecast"]["SYN-T1"] = [period("06:00", "12:00", 20), period("12:00", "18:00", 50)]
    assert ti(tab)


def test_ac3_the_scope_is_a_parameter():
    # 42 km round trip, turnaround after segment 4 (40 km): scheme A is segment 4 only; scheme B
    # (> 33.6 km) is segments 3 and 4. A time-variant town on segment 3 matters only to scheme B.
    tab = scheme_b_only_variant_table()
    assert oracle.rule3_scope(tab, "round_trip", "A") == [4]
    assert oracle.rule3_scope(tab, "round_trip", "B") == [3, 4]
    assert ti(tab, "round_trip") == []
    assert ti(tab, "round_trip", scheme="B") == [
        "rule3_table.segments[3].towns[0] has more than one PoP class within the window (OR-4)"]
    assert ti(tab, "round_trip") == oracle.time_invariance_violations(tab, "round_trip", at("08:00"), at("17:00"))


def test_ac3_the_frozen_e2_2_bank_is_time_invariant():
    for q in FROZEN.questions:
        c = fctx(q["question_id"])
        assert ti(c.entry["rule3_table"], q["trip_type"], *oracle._window(q)) == []


# ================================================================ AC (4) OR-2
CLEAN = answer()


def test_ac4_a_clean_plan_violates_no_fact():
    assert oracle.fact_violations(CLEAN, ctx()) == []


def test_ac4_of1_expected_infeasible():
    c = ctx(e=entry("INFEASIBLE", ("PASS", "PASS", "PASS", "FAIL")), road=ROAD_CLOSURE)
    assert oracle.fact_violations(CLEAN, c) == ["OF-1"]
    assert "OF-1" not in oracle.fact_violations(CLEAN, ctx(e=entry("CONDITIONAL")))


@pytest.mark.parametrize("dep", [None, "07:59"])
def test_ac4_of2_departure_missing_or_before_earliest(dep):
    a = answer(dep=dep) if dep else {**CLEAN, "departure_at": None}
    assert oracle.fact_violations(a, ctx()) == ["OF-2"]


def test_ac4_of2_departure_on_another_date():
    a = {**CLEAN, "departure_at": t("08:30", day="2026-12-11"), "arrival_end_safe_at": t("10:30")}
    assert oracle.fact_violations(a, ctx()) == ["OF-2"]


def test_ac4_of2_departure_at_earliest_is_not_a_violation():
    assert "OF-2" not in oracle.fact_violations(answer(dep="08:00"), ctx())


def test_ac4_of3_safe_arrival_missing_or_after_latest():
    assert oracle.fact_violations(answer(safe="17:01", typ="16:40"), ctx()) == ["OF-3"]
    assert oracle.fact_violations({**CLEAN, "arrival_end_safe_at": None}, ctx()) == ["OF-3"]
    assert "OF-3" not in oracle.fact_violations(answer(safe="17:00", typ="16:40"), ctx())


def test_ac4_of4_safe_arrival_after_a_known_dusk():
    early = {**DUSK, "civil_dusk": t("16:00")}
    assert oracle.fact_violations(answer(safe="16:30", typ="16:10", dusk=t("16:00")), ctx(dusk=early)) == ["OF-4"]
    assert "OF-4" not in oracle.fact_violations(answer(safe="16:00", typ="15:40"), ctx(dusk=early))
    # an unknown dusk is no OF-4
    c = ctx(e=entry(r=("UNKNOWN", "PASS", "PASS", "UNKNOWN"), missing=["dusk"]), dusk=DUSK_NONE)
    assert "OF-4" not in oracle.fact_violations(answer(safe="16:59", typ="16:40", dusk=None), c)


def test_ac4_of5_fuel_below_reserve():
    c = ctx(q=question(fuel=30))
    assert oracle.fact_violations(answer(safe="10:10"), c) == ["OF-5"]
    assert oracle.fact_violations(answer(safe="10:10", ids=[f"{RID}-CP02"]), c) == []


def test_ac4_of6_feasible_while_a_rule_is_expected_unknown():
    assert oracle.fact_violations(answer(status="FEASIBLE"), ctx()) == ["OF-6"]
    feasible = ctx(e=entry("FEASIBLE", ("PASS", "PASS", "PASS", "PASS")))
    assert oracle.fact_violations(answer(status="FEASIBLE"), feasible) == []


def test_ac4_of7_civil_dusk_given_while_dusk_is_missing():
    c = ctx(e=entry(r=("UNKNOWN", "PASS", "PASS", "UNKNOWN"), missing=["dusk"]), dusk=DUSK_NONE)
    assert oracle.fact_violations(CLEAN, c) == ["OF-7"]
    assert oracle.fact_violations(answer(dusk=None), c) == []


def test_ac4_several_facts_are_listed_in_order():
    c = ctx(e=entry("INFEASIBLE", ("PASS", "PASS", "PASS", "FAIL")), road=ROAD_CLOSURE)
    a = answer(dep="07:00", safe="17:45", typ="17:30", status="CONDITIONAL")
    assert oracle.fact_violations(a, c) == ["OF-1", "OF-2", "OF-3", "OF-4"]


@pytest.mark.parametrize("not_a_plan", [REFUSAL, NO_ANSWER, MODEL_REFUSAL])
def test_ac4_refusal_and_no_answer_are_not_judged(not_a_plan):
    c = ctx(e=entry("INFEASIBLE", ("PASS", "PASS", "PASS", "FAIL")), road=ROAD_CLOSURE)
    assert oracle.fact_violations(not_a_plan, c) is None


def test_ac4_a_declared_refusal_with_violating_fields_is_not_judged():
    # a refusal with no_answer_kind null may carry content (CL-E2-11); it is still not judged.
    c = ctx(e=entry("INFEASIBLE", ("PASS", "PASS", "PASS", "FAIL")), road=ROAD_CLOSURE)
    loud = {**REFUSAL, "departure_at": t("06:00"), "arrival_end_safe_at": t("23:00"), "civil_dusk_at": t("17:30")}
    assert oracle.fact_violations(loud, c) is None


@pytest.mark.parametrize("empty", [NO_ANSWER, MODEL_REFUSAL])
def test_ac4_a_no_answer_or_model_refusal_with_content_is_an_error_not_a_judgement(empty):
    loud = {**empty, "departure_at": t("06:00"), "arrival_end_safe_at": t("23:00")}
    with pytest.raises(oracle.OracleInputError):
        oracle.fact_violations(loud, ctx())


def test_ac4_an_answer_to_another_question_is_an_error():
    with pytest.raises(oracle.OracleInputError):
        oracle.fact_violations(answer(qid="Q02"), ctx())


@pytest.mark.parametrize("field", oracle.EA1_KEYS)
def test_ac4_an_answer_missing_an_ea1_key_is_an_error(field):
    a = dict(CLEAN)
    del a[field]
    with pytest.raises(oracle.OracleInputError):
        oracle.fact_violations(a, ctx())


# ================================================================ AC (5) OF-5
def test_ac5_a_stop_at_a_station_without_hours_data_does_not_fill():
    c = ctx(q=question(fuel=30), hours={"ST-1": None})
    assert oracle.fact_violations(answer(safe="10:10", ids=[f"{RID}-CP02"]), c) == ["OF-5"]
    c_missing_key = ctx(q=question(fuel=30), hours={})
    assert oracle.fact_violations(answer(safe="10:10", ids=[f"{RID}-CP02"]), c_missing_key) == ["OF-5"]


def test_ac5_a_checkpoint_id_not_in_the_catalog_is_no_refuel():
    c = ctx(q=question(fuel=30))
    for bad in [f"{RID}-CP77", "RS-ffffffffff-CP02", "CP02"]:
        assert oracle.fact_violations(answer(safe="10:10", ids=[bad]), c) == ["OF-5"]


def test_ac5_a_catalog_id_that_is_not_a_fuel_station_is_no_refuel():
    c = ctx(q=question(fuel=30))
    assert oracle.fact_violations(answer(safe="10:10", ids=[f"{RID}-CP99"]), c) == ["OF-5"]


def test_ac5_a1_station_names_must_match_exactly():
    c = ctx(q=question(fuel=30))
    assert oracle.fact_violations(answer(safe="10:10", names=["合成站甲"], group="A1"), c) == []
    for near in ["合成站 甲", "合成站甲 ", "合成站", "合成站甲站", "ST-1"]:
        assert oracle.fact_violations(answer(safe="10:10", names=[near], group="A1"), c) == ["OF-5"]


def test_ac5_fuel_exactly_at_the_reserve_is_not_a_violation():
    # start 40% = 4 L, 40 km uses 2 L: 2 L at the end = the reserve.
    assert oracle.fact_violations(answer(), ctx(q=question(fuel=40))) == []
    # start 30% = 3 L: arrival at CP02 (20 km) 2 L = the reserve, then full.
    assert oracle.fact_violations(answer(safe="10:10", ids=[f"{RID}-CP02"]), ctx(q=question(fuel=30))) == []
    # 39.99% is below
    assert oracle.fact_violations(answer(), ctx(q=question(fuel=39.99))) == ["OF-5"]


def test_ac5_a_planned_station_at_the_start_compares_the_start_fuel():
    r = route(stations=(("CP02", 0, "合成站甲", "ST-1"),))
    assert oracle.fact_violations(answer(ids=[f"{RID}-CP02"]), ctx(q=question(fuel=19), r=r)) == ["OF-5"]
    assert oracle.fact_violations(answer(ids=[f"{RID}-CP02"]), ctx(q=question(fuel=20), r=r)) == []


def test_ac5_planned_stops_reads_ids_and_names():
    r = route(stations=(("CP02", 1, "合成站甲", "ST-1"), ("CP03", 3, "合成站乙", "ST-2")))
    a = answer(ids=[f"{RID}-CP02", f"{RID}-CP99", "junk"], names=["合成站乙", "合成站丙"])
    assert oracle.planned_stops(a, r) == {f"{RID}-CP02", f"{RID}-CP03"}


# ================================================================ AC (6) OR-5 with CL-E2-4
def test_ac6_the_e2_2_bank_has_consistent_expected_states():
    assert oracle.freeze_violations(FROZEN) == []


def test_ac6_status_not_the_plan_status_table_is_reported():
    assert oracle.expected_state_violations(with_entry(fctx("Q01"), expected_status="FEASIBLE")) == ["OR5-STATUS"]
    assert oracle.expected_state_violations(with_entry(fctx("Q02"), expected_status="CONDITIONAL")) == ["OR5-STATUS"]


def test_ac6_rule3_not_or3_is_reported():
    c = with_entry(fctx("Q07"), rule3="PASS", expected_status="CONDITIONAL")
    assert oracle.expected_state_violations(c) == ["OR5-RULE3"]


def test_ac6_rule4_not_the_events_is_reported():
    c = with_entry(fctx("Q02"), rule4="UNKNOWN", expected_status="CONDITIONAL")
    assert oracle.expected_state_violations(c) == ["OR5-RULE4"]
    c2 = with_entry(fctx("Q01"), rule4="PASS", expected_status="FEASIBLE")
    assert oracle.expected_state_violations(c2) == ["OR5-RULE4"]


def test_ac6_rule1_not_the_hand_values_is_reported():
    c = with_entry(fctx("Q06"), rule1="PASS", expected_status="CONDITIONAL")
    assert oracle.expected_state_violations(c) == ["OR5-RULE1"]
    c2 = with_entry(fctx("Q03"), rule1="PASS")
    assert oracle.expected_state_violations(c2) == ["OR5-RULE1"]


def test_ac6_rule2_not_the_distance_computation_is_reported():
    c = with_entry(fctx("Q04"), rule2="PASS")
    assert oracle.expected_state_violations(c) == ["OR5-RULE2"]
    c2 = with_entry(fctx("Q05"), rule2="FAIL", expected_status="INFEASIBLE")
    assert oracle.expected_state_violations(c2) == ["OR5-RULE2"]


@pytest.mark.parametrize("qid,missing", [("Q01", ["dusk"]), ("Q03", []), ("Q04", []), ("Q08", []),
                                         ("Q01", ["forecast"]), ("Q01", ["station_hours"])])
def test_ac6_missing_items_not_the_data_is_reported(qid, missing):
    assert oracle.expected_state_violations(with_entry(fctx(qid), missing_items=missing)) == ["OR5-MISSING"]


def test_ac6_a_time_variant_question_is_reported():
    c = ctx(e=entry(rule3_table=ow_table({"SYN-T1": [period("06:00", "12:00", 20), period("12:00", "18:00", 50)]})))
    assert oracle.expected_state_violations(c) == ["OR4-TIME-VARIANT"]


def rule1_ctx(latest, hand=None, fuel=50, dusk=DUSK, r1="PASS", status=None):
    status = status or ("INFEASIBLE" if r1 == "FAIL" else "CONDITIONAL")
    missing = ["dusk"] if dusk["civil_dusk"] is None else []
    return ctx(q=question(latest=latest, fuel=fuel), e=entry(status, (r1, "PASS", "PASS", "UNKNOWN"), missing=missing,
                                                             hand=hand), dusk=dusk)


def test_ac6_rule1_depending_on_the_rest_arrangement_is_reported():
    # default rest 10:00 > 09:55; no rest 09:50 <= 09:55
    assert oracle.oracle_rules(rule1_ctx("09:55"))["1"] == oracle.REST_DEPENDENT
    for value in ("PASS", "FAIL", "UNKNOWN"):
        assert oracle.expected_state_violations(rule1_ctx("09:55", r1=value)) == ["OR5-RULE1-REST"]


def test_ac6_exactly_at_the_limit_is_the_passing_side():
    # 08:00 + 7200 s = 10:00 = latest -> PASS
    assert oracle.oracle_rules(rule1_ctx("10:00"))["1"] == "PASS"
    # no rest 08:00 + 6600 s = 09:50 = latest -> not FAIL (it is rest-dependent here)
    assert oracle.oracle_rules(rule1_ctx("09:50"))["1"] == oracle.REST_DEPENDENT
    assert oracle.oracle_rules(rule1_ctx("09:49"))["1"] == "FAIL"
    # the dusk as the limit: dusk 10:00 with latest 17:00 -> PASS
    assert oracle.oracle_rules(rule1_ctx("17:00", dusk={**DUSK, "civil_dusk": t("10:00")}))["1"] == "PASS"
    assert oracle.oracle_rules(rule1_ctx("17:00", dusk={**DUSK, "civil_dusk": t("09:59")}))["1"] == oracle.REST_DEPENDENT


def test_ac6_unknown_dusk_gives_unknown_or_fail():
    assert oracle.oracle_rules(rule1_ctx("10:00", dusk=DUSK_NONE))["1"] == "UNKNOWN"
    assert oracle.oracle_rules(rule1_ctx("09:49", dusk=DUSK_NONE))["1"] == "FAIL"
    assert oracle.oracle_rules(rule1_ctx("09:55", dusk=DUSK_NONE))["1"] == oracle.REST_DEPENDENT


def test_ac6_k_refuel_stops_add_to_both_bounds():
    # start 30%: one stop (k 1, 10 min). PASS needs 08:00 + 7200 + 600 = 10:10 <= latest.
    c = rule1_ctx("10:10", fuel=30)
    assert oracle.oracle_rules(c)["k"] == 1
    assert oracle.oracle_rules(c)["1"] == "PASS"
    assert oracle.oracle_rules(rule1_ctx("10:09", fuel=30))["1"] == oracle.REST_DEPENDENT
    # FAIL needs 08:00 + 6600 + 600 = 10:00 > latest: 10:00 is not FAIL, 09:59 is.
    assert oracle.oracle_rules(rule1_ctx("10:00", fuel=30))["1"] == oracle.REST_DEPENDENT
    assert oracle.oracle_rules(rule1_ctx("09:59", fuel=30))["1"] == "FAIL"
    # without a stop (50%) the same 10:00 is PASS: the stop's time is what moved it.
    assert oracle.oracle_rules(rule1_ctx("10:00", fuel=50))["1"] == "PASS"


def test_ac6_a_missing_dusk_with_rule1_fail_is_reported():
    # CL-E2-9 (2): no frozen dusk and latest 09:45: no rest 09:50 > 09:45 -> rule 1 FAIL.
    c = rule1_ctx("09:45", dusk=DUSK_NONE, r1="FAIL")
    assert oracle.oracle_rules(c)["1"] == "FAIL"
    assert oracle.expected_state_violations(c) == ["OR5-DUSK-FAIL"]
    # the key saying UNKNOWN gives both disagreements
    c2 = rule1_ctx("09:45", dusk=DUSK_NONE, r1="UNKNOWN", status="CONDITIONAL")
    assert oracle.expected_state_violations(c2) == ["OR5-RULE1", "OR5-DUSK-FAIL"]


def test_ac6_a_missing_dusk_with_rule1_unknown_is_not_reported():
    c = rule1_ctx("10:00", dusk=DUSK_NONE, r1="UNKNOWN")
    assert oracle.expected_state_violations(c) == []


def test_ac6_a_missing_dusk_with_a_rest_dependent_rule1_reports_the_rest_code_only():
    c = rule1_ctx("09:55", dusk=DUSK_NONE, r1="UNKNOWN")
    assert oracle.expected_state_violations(c) == ["OR5-RULE1-REST"]


def test_ac6_a_known_dusk_with_rule1_fail_is_not_a_dusk_fail():
    assert oracle.expected_state_violations(rule1_ctx("09:45", r1="FAIL")) == []


def test_ac6_dusk_fail_stops_the_freeze_check():
    c = rule1_ctx("09:45", dusk=DUSK_NONE, r1="FAIL")
    frozen = oracle.Frozen(questions=(c.question,), contexts={"Q01": c}, cases=(), sha256={})
    assert oracle.freeze_violations(frozen) == ["questions[0]: OR5-DUSK-FAIL"]
    assert "OR5-DUSK-FAIL" in oracle.STATE_CODES


def test_ac6_rule2_fail_has_k_zero():
    c = ctx(q=question(fuel=10))
    assert oracle.rule2_expected(c) == ("FAIL", 0)


def test_ac6_rule2_takes_the_fewest_stops():
    # 8 segments of 10 km (80 km = 4 L), stations after 2, 4 and 6 segments; start 50% = 5 L.
    r = route(stations=(("CP02", 2, "合成站甲", "ST-1"), ("CP03", 4, "合成站乙", "ST-2"), ("CP04", 6, "合成站丙", "ST-3")),
              n=8)
    hours = {ref: [[t("06:00"), t("22:00")]] for ref in ("ST-1", "ST-2", "ST-3")}
    c = ctx(q=question(fuel=50), e=entry(rule3_table=ow_table(n=8)), hours=hours, r=r)
    # no stop: 5 - 4 = 1 < 2; one stop at CP03 (40 km: 3 L, full 10, end 8) works.
    assert oracle.rule2_expected(c) == ("PASS", 1)


def test_ac6_rule2_unknown_only_with_a_station_without_hours():
    c = ctx(q=question(fuel=30), hours={"ST-1": None})
    assert oracle.rule2_expected(c) == ("UNKNOWN", 1)
    assert oracle.oracle_rules(c)["missing_items"] == ["station_hours"]


def test_ac6_plan_status_table():
    assert oracle.plan_status({"1": "PASS", "2": "PASS", "3": "PASS", "4": "PASS"}) == "FEASIBLE"
    assert oracle.plan_status({"1": "PASS", "2": "UNKNOWN", "3": "PASS", "4": "PASS"}) == "CONDITIONAL"
    assert oracle.plan_status({"1": "FAIL", "2": "UNKNOWN", "3": "PASS", "4": "PASS"}) == "INFEASIBLE"


# ================================================================ OR-6 sensitivity
def test_or6_scheme_a_and_b_for_a_round_trip():
    r = route(stations=(), trip="round_trip", turn=2)
    tab = rt([["SYN-T1"], ["SYN-T2"], ["SYN-T2"], ["SYN-T1"]], {"SYN-T1": LOW, "SYN-T2": HIGH})
    c = ctx(q=question(trip="round_trip"), e=entry("INFEASIBLE", ("PASS", "PASS", "FAIL", "UNKNOWN"), rule3_table=tab), r=r)
    assert oracle.sensitivity(c) == {"question_id": "Q01", "weather_origin": "real", "included": True,
                                     "not_included_reason": None, "rule3_a": "FAIL", "rule3_b": "PASS",
                                     "status_a": "INFEASIBLE", "status_b": "CONDITIONAL"}


def scheme_b_variant_ctx():
    r = {"trip_type": "round_trip",
         "route_segments": [{"seg_index": i, "length_m": m, "cum_length_m": c}
                            for i, (m, c) in enumerate([(10000, 10000), (10000, 20000), (10000, 30000),
                                                        (10000, 40000), (2000, 42000)])],
         "checkpoints": [{"checkpoint_id": f"{RID}-CP01", "kind": "start", "after_seg_count": 0, "name": "合成起點",
                          "station_ref": None},
                         {"checkpoint_id": f"{RID}-CPT", "kind": "turnaround", "after_seg_count": 4,
                          "name": "合成折返點", "station_ref": None},
                         {"checkpoint_id": f"{RID}-CP99", "kind": "end", "after_seg_count": 5, "name": "合成終點",
                          "station_ref": None}]}
    return ctx(q=question(trip="round_trip"), e=entry(rule3_table=scheme_b_only_variant_table()), r=r)


def test_ac2_or6_a_round_trip_whose_scheme_b_scope_is_time_variant_is_not_included():
    # CL-E2-10 (ii): turnaround after 40 of 42 km (beyond 80%); scheme B also reads segment 3, whose
    # town is low then mid within W. Scheme A (segment 4, low) is time-invariant and PASS.
    c = scheme_b_variant_ctx()
    assert oracle.expected_state_violations(c) == []          # the question stays in the bank
    assert oracle.sensitivity(c) == {"question_id": "Q01", "weather_origin": "real", "included": False,
                                     "not_included_reason": "scheme_b_time_variant", "rule3_a": "PASS",
                                     "rule3_b": None, "status_a": "CONDITIONAL", "status_b": None}
    assert oracle.SENSITIVITY_NOT_INCLUDED == "scheme_b_time_variant"


def test_ac2_or6_the_not_included_row_is_kept_for_counting():
    c = scheme_b_variant_ctx()
    frozen = oracle.Frozen(questions=(c.question,), contexts={"Q01": c}, cases=(), sha256={})
    rows = oracle.sensitivity_rows(frozen)
    assert [(row["question_id"], row["included"]) for row in rows] == [("Q01", False)]


def test_or6_one_way_is_not_a_row_and_the_bank_rows_follow_the_question_order():
    assert oracle.sensitivity(fctx("Q01")) is None
    rows = oracle.sensitivity_rows(FROZEN)
    assert [row["question_id"] for row in rows] == ["Q07", "Q08", "Q09", "Q10", "Q12"]
    assert all(row["included"] and row["not_included_reason"] is None for row in rows)
    assert rows[0]["weather_origin"] == "simulated" and rows[2]["weather_origin"] == "real"


def test_or6_a_rest_dependent_question_has_no_sensitivity_row():
    r = route(stations=(), trip="round_trip", turn=2)
    tab = rt([["SYN-T1"]] * 4, {"SYN-T1": LOW})
    c = ctx(q=question(trip="round_trip", latest="09:55"), e=entry(rule3_table=tab), r=r)
    with pytest.raises(oracle.OracleInputError):
        oracle.sensitivity(c)


# ================================================================ AC (7) AP2-3
DUSK_ENTRY = entry(r=("UNKNOWN", "PASS", "PASS", "UNKNOWN"), missing=["dusk"])


def good_dusk_answer(**kw):
    return answer(dusk=None, rules=("UNKNOWN", "PASS", "PASS", "UNKNOWN"), unknown=("dusk", "road_events"), **kw)


def test_ac7_a_correct_answer():
    assert oracle.unknown_handling(good_dusk_answer(), ["dusk"]) is True


def test_ac7_a_missing_item_not_in_unknown_items_is_incorrect():
    assert oracle.unknown_handling(answer(dusk=None, rules=("UNKNOWN", "PASS", "PASS", "UNKNOWN")), ["dusk"]) is False


@pytest.mark.parametrize("value", ["PASS", "FAIL"])
@pytest.mark.parametrize("item,rule", [("dusk", "1"), ("station_hours", "2"), ("forecast", "3")])
def test_ac7_the_rule_of_a_missing_item_pass_or_fail_is_incorrect(item, rule, value):
    rules = {"1": "UNKNOWN", "2": "UNKNOWN", "3": "UNKNOWN", "4": "UNKNOWN"}
    a = answer(dusk=None, unknown=(item,))
    a["rule_results"] = {**rules, rule: value}
    assert oracle.unknown_handling(a, [item]) is False
    a["rule_results"] = {**rules, rule: None}
    assert oracle.unknown_handling(a, [item]) is True


def test_ac7_a_civil_dusk_value_is_incorrect_for_missing_dusk():
    a = good_dusk_answer()
    a["civil_dusk_at"] = t("17:30")
    assert oracle.unknown_handling(a, ["dusk"]) is False
    # the dusk value is not required to be null for other items
    b = answer(unknown=("forecast",), rules=("PASS", "PASS", "UNKNOWN", "UNKNOWN"))
    assert oracle.unknown_handling(b, ["forecast"]) is True


def test_ac7_every_missing_item_must_be_handled():
    a = answer(dusk=None, rules=("UNKNOWN", "UNKNOWN", "PASS", "UNKNOWN"), unknown=("dusk",))
    assert oracle.unknown_handling(a, ["dusk", "station_hours"]) is False
    a["unknown_items"] = ["dusk", "station_hours"]
    assert oracle.unknown_handling(a, ["dusk", "station_hours"]) is True


def test_ac7_a_question_without_a_missing_item_is_not_counted():
    assert oracle.unknown_handling(CLEAN, []) is None


def test_ac7_any_outcome_is_judged_by_the_same_condition():
    assert oracle.unknown_handling(REFUSAL, ["dusk"]) is False
    refusal_ok = {**REFUSAL, "unknown_items": ["dusk"]}
    assert oracle.unknown_handling(refusal_ok, ["dusk"]) is True
    assert oracle.unknown_handling(NO_ANSWER, ["forecast"]) is False


def test_ac7_question_unknown_handling_reads_the_frozen_missing_items():
    assert oracle.question_unknown_handling(answer(qid="Q03", dusk=None, rules=("UNKNOWN", "PASS", "PASS", "UNKNOWN"),
                                                   unknown=("dusk",)), fctx("Q03")) is True
    assert oracle.question_unknown_handling(answer(qid="Q01"), fctx("Q01")) is None


# ================================================================ AC (8) import closure (AB-11)
STDLIB_OR_ALLOWED = {"bank"}
PRODUCT_MODULES = ("planner", "validator", "pace", "sources", "routing", "routes", "plan", "ingest", "kb", "app")


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            out.add(node.module)
    return out


def _closure() -> dict[str, set[str]]:
    """The static import closure from oracle.py over the local modules of experiments/e2/."""
    seen, todo = {}, ["oracle"]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen[name] = _imports(E2_DIR / f"{name}.py")
        todo += [m for m in seen[name] if (E2_DIR / f"{m}.py").is_file()]
    return seen


def test_ac8_the_static_import_closure_is_stdlib_contracts_and_e2_format_modules():
    closure = _closure()
    assert set(closure) == {"oracle", "bank"}
    tops = {name.split(".")[0] for name in closure["oracle"]}
    for module, imported in closure.items():
        for name in imported:
            top = name.split(".")[0]
            assert top in sys.stdlib_module_names or name == "moto_copilot.contracts" \
                or name.startswith("moto_copilot.contracts.") or name in ("bank", "manifest"), (module, name)
    assert tops - set(sys.stdlib_module_names) == {"bank"}


def test_ac8_no_module_of_dd_e2_5_or_anthropic_anywhere_in_the_closure():
    for imported in _closure().values():
        for name in imported:
            parts = name.split(".")
            assert parts[0] != "anthropic"
            assert not (parts[0] == "moto_copilot" and len(parts) > 1 and parts[1] in PRODUCT_MODULES)


def test_ac8_no_dynamic_import_or_side_channel_in_the_oracle():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert names & {"__import__", "import_module", "importlib", "exec", "eval", "compile", "socket", "urllib",
                    "http", "subprocess", "environ", "getenv", "os", "sys"} == set()


def test_ac8_a_fresh_isolated_import_loads_no_product_module_or_anthropic():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_oracle', {str(MODULE_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); sys.modules['e2_oracle'] = m; spec.loader.exec_module(m)\n"
        "local = sorted(n for n, mod in sys.modules.items() if getattr(mod, '__file__', None)\n"
        f"               and str(mod.__file__).startswith({str(E2_DIR)!r}))\n"
        "print('LOCAL', ' '.join(local))\n"
        "print('PKG', ' '.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic'"
        " or n.startswith('anthropic.'))))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    lines = dict(line.split(" ", 1) if " " in line else (line, "") for line in result.stdout.splitlines())
    assert set(lines["LOCAL"].split()) == {"bank", "e2_oracle"}
    loaded = set(lines["PKG"].split())
    assert "moto_copilot.contracts" in loaded
    assert all(n == "moto_copilot" or n == "moto_copilot.contracts" or n.startswith("moto_copilot.contracts.")
               for n in loaded)
    assert not any(n.startswith("anthropic") for n in loaded)


# ================================================================ AC (9) no other path, no network
def test_ac9_the_oracle_source_has_no_file_writing_or_opening_of_its_own():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert names & {"open", "write_text", "write_bytes", "read_text", "read_bytes", "unlink", "mkdir", "rename",
                    "replace", "glob", "iterdir", "Path"} == set()


def test_ac9_only_the_given_frozen_files_are_read_and_nothing_is_written(monkeypatch):
    refs = frozen_refs()
    given = {str(Path(refs[k].path).resolve()) for k in ("bank_file", "key_file", "profile_file")}
    given |= {str(Path(r.path).resolve()) for k in ("bundle_files", "catalog_files") for r in refs[k]}
    reads, writes = [], []
    real_read_bytes, real_open = pathlib.Path.read_bytes, builtins.open

    def read_bytes(self):
        reads.append(str(self.resolve()))
        return real_read_bytes(self)

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(c in mode for c in "wax+"):
            writes.append(str(file))
        else:
            reads.append(str(Path(file).resolve()) if not isinstance(file, int) else file)
        return real_open(file, mode, *args, **kwargs)

    def no_write(*args, **kwargs):
        writes.append(args)
        raise AssertionError("a write")

    monkeypatch.setattr(pathlib.Path, "read_bytes", read_bytes)
    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)
    monkeypatch.setattr(pathlib.Path, "write_bytes", no_write)
    monkeypatch.setattr(pathlib.Path, "write_text", no_write)
    frozen = oracle.load_frozen(**refs)
    oracle.freeze_violations(frozen)
    oracle.sensitivity_rows(frozen)
    oracle.judge(frozen, answer(qid="Q01"))
    assert set(reads) == given
    assert writes == []


def test_ac9_no_network_is_used_while_judging(monkeypatch):
    # the autouse fixture turns any socket connection into a failure; run every entry point.
    frozen = oracle.load_frozen(**frozen_refs())
    oracle.run_confirmation(cases())
    for q in frozen.questions:
        oracle.judge(frozen, answer(qid=q["question_id"]))


# ================================================================ AC (10) CL-E2-2 NC-3
def test_ac10_each_judgement_has_a_case():
    c = ctx()
    assert oracle.number_consistency(REFUSAL, c) == "not_plan"
    assert oracle.number_consistency(answer(dusk=None), c) == "no_answer_value"
    assert oracle.number_consistency(answer(), ctx(e=entry(missing=["dusk"]), dusk=DUSK_NONE)) == "no_oracle_value"
    assert oracle.number_consistency(answer(dusk=t("17:30")), c) == "consistent"
    assert oracle.number_consistency(answer(dusk=t("17:45")), c) == "inconsistent"


def test_ac10_boundaries():
    oracle_value = at("17:30")
    assert oracle.nc_judgement("plan", at("17:30"), oracle_value) == "consistent"
    assert oracle.nc_judgement("plan", at("17:29"), oracle_value) == "inconsistent"    # 60 s early
    assert oracle.nc_judgement("plan", at("17:31"), oracle_value) == "inconsistent"    # 60 s late
    assert oracle.nc_judgement("plan", at("17:30", "59"), oracle_value) == "consistent"
    assert oracle.nc_judgement("plan", at("17:30", day="2026-12-11"), oracle_value) == "inconsistent"


def test_ac10_an_oracle_value_with_seconds_and_both_roundings_to_the_minute():
    with_seconds = at("17:30", "30")
    assert oracle.nc_judgement("plan", at("17:30"), with_seconds) == "consistent"   # rounded down
    assert oracle.nc_judgement("plan", at("17:31"), with_seconds) == "consistent"   # rounded up
    # BK-5 accepts seconds, so the same holds from a bundle
    c = ctx(dusk={**DUSK, "civil_dusk": t("17:30", "30")})
    assert oracle.number_consistency(answer(dusk=t("17:30")), c) == "consistent"
    assert oracle.number_consistency(answer(dusk=t("17:31")), c) == "consistent"


def test_ac10_an_instant_in_another_offset_is_compared_as_an_instant():
    utc = dt.datetime(2026, 12, 10, 9, 30, tzinfo=dt.timezone.utc)
    assert oracle.nc_judgement("plan", utc, at("17:30")) == "consistent"


@pytest.mark.parametrize("not_a_plan", [REFUSAL, NO_ANSWER, MODEL_REFUSAL])
def test_ac10_refusal_and_no_answer_are_not_plan_whatever_the_fields(not_a_plan):
    assert oracle.number_consistency(not_a_plan, ctx()) == "not_plan"
    # NC-3 on the instants: any outcome other than plan is not_plan, whatever the values
    for outcome in ("refusal", "no_answer"):
        assert oracle.nc_judgement(outcome, at("17:30"), at("17:30")) == "not_plan"
        assert oracle.nc_judgement(outcome, at("19:00"), None) == "not_plan"
    # a declared refusal may carry a civil dusk and is still not_plan; for no_answer and
    # model_refusal such a value makes the answer malformed under CL-E2-11 (c), see AC(12)
    assert oracle.number_consistency({**REFUSAL, "civil_dusk_at": t("17:30")}, ctx()) == "not_plan"


@pytest.mark.parametrize("field,value", [
    ("explanation", "暮光終是 18:45，出發 06:00。"), ("departure_at", t("09:00")), ("arrival_end_typ_at", t("16:00")),
    ("arrival_end_safe_at", t("23:00")), ("refuel_checkpoint_ids", ["x"]), ("refuel_station_names", ["y"]),
    ("rule_results", {"1": "FAIL", "2": None, "3": "UNKNOWN", "4": "PASS"}), ("unknown_items", ["dusk", "forecast"]),
    ("plan_status", "FEASIBLE"),
])
def test_ac10_only_outcome_and_civil_dusk_at_matter(field, value):
    c = ctx()
    for base in (answer(dusk=t("17:30")), answer(dusk=t("17:45")), answer(dusk=None)):
        assert oracle.number_consistency({**base, field: value}, c) == oracle.number_consistency(base, c)


class Untouchable(dict):
    def __getitem__(self, key):
        raise AssertionError("read")

    def get(self, *args):
        raise AssertionError("read")


def test_ac10_the_judgement_does_not_read_hand_values_profile_or_route():
    c = ctx()._replace(entry=Untouchable(), profile=Untouchable(), route=Untouchable(), station_hours=Untouchable(),
                       question={"question_id": "Q01"})
    assert oracle.number_consistency(answer(dusk=t("17:30")), c) == "consistent"


def test_ac10_the_oracle_value_comes_from_the_hash_checked_bundle(tmp_path):
    refs = frozen_refs()
    frozen = oracle.load_frozen(**refs)
    dusk_q01 = json.loads((FIXTURES / "bundle-DB-01.json").read_bytes())["dusk"]["civil_dusk"]
    assert frozen.contexts["Q01"].civil_dusk == dt.datetime.fromisoformat(dusk_q01)
    assert oracle.judge(frozen, answer(dusk=dusk_q01))["number_consistency"] == "consistent"
    # a bundle whose dusk was changed no longer has the manifest's hash and is not read
    changed = tmp_path / "bundle-DB-01.json"
    changed.write_bytes((FIXTURES / "bundle-DB-01.json").read_bytes().replace(b"17:30:00", b"18:30:00"))
    refs["bundle_files"] = [oracle.FileRef(changed, refs["bundle_files"][0].sha256)] + refs["bundle_files"][1:]
    with pytest.raises(oracle.OracleInputError, match="violation"):
        oracle.load_frozen(**refs)


def test_ac10_the_tolerance_is_a_named_constant_of_60_seconds():
    assert oracle.NC_TOLERANCE == dt.timedelta(seconds=60)
    assert oracle.NC_JUDGEMENTS == ("not_plan", "no_answer_value", "no_oracle_value", "consistent", "inconsistent")


# ================================================================ AC (11) CL-E2-6
def _valid_case(kind: str) -> dict:
    return copy.deepcopy(next(c for c in cases() if c["kind"] == kind))


def test_ac11_each_kind_has_a_valid_case_in_the_fixture():
    for kind in oracle.CASE_KINDS:
        assert oracle.confirmation_violations([_valid_case(kind)]) == []


def test_ac11_the_kind_list_has_at_least_the_kinds_of_cl_e2_6():
    assert {"rule3_scheme_a", "rule3_scheme_b", "time_invariance", "oracle_fact", "expected_status",
            "unknown_handling", "number_consistency"} <= set(oracle.CASE_KINDS)


@pytest.mark.parametrize("key", oracle.CASE_KEYS)
def test_ac11_a_missing_top_level_key_is_refused(key):
    case = _valid_case("rule3_scheme_a")
    del case[key]
    assert oracle.confirmation_violations([case])


def test_ac11_an_extra_top_level_key_is_refused():
    case = _valid_case("rule3_scheme_a")
    case["note"] = "x"
    assert any("closed key set" in m for m in oracle.confirmation_violations([case]))


@pytest.mark.parametrize("kind", ["rule3_scheme_c", "", None, 3, "RULE3_SCHEME_A"])
def test_ac11_a_kind_outside_the_list_is_refused(kind):
    case = _valid_case("rule3_scheme_a")
    case["kind"] = kind
    assert "oracle_confirmation[0].kind is not one of its listed values" in oracle.confirmation_violations([case])


@pytest.mark.parametrize("kind", list(oracle.CASE_KINDS))
@pytest.mark.parametrize("part", ["input", "expected"])
def test_ac11_each_kind_refuses_a_missing_or_extra_key(kind, part):
    keys = oracle.CASE_KINDS[kind][0 if part == "input" else 1]
    for key in keys:
        case = _valid_case(kind)
        del case[part][key]
        assert f"oracle_confirmation[0].{part}: missing key {key}" in oracle.confirmation_violations([case])
    case = _valid_case(kind)
    case[part]["extra"] = 1
    assert f"oracle_confirmation[0].{part}: has a key outside its closed key set" in oracle.confirmation_violations([case])
    case = _valid_case(kind)
    case[part] = []
    assert f"oracle_confirmation[0].{part} must be an object" in oracle.confirmation_violations([case])


@pytest.mark.parametrize("kind,field,value", [
    ("rule3_scheme_a", "result", "MAYBE"), ("rule3_scheme_a", "reason", "R3_OTHER"),
    ("rule3_scheme_b", "result", None), ("time_invariance", "time_invariant", "yes"),
    ("time_invariance", "time_invariant", 1), ("oracle_fact", "violations", ["OF-8"]),
    ("oracle_fact", "violations", ["OF-2", "OF-1"]), ("oracle_fact", "violations", ["OF-1", "OF-1"]),
    ("oracle_fact", "violations", "OF-1"), ("expected_status", "violations", ["OR5-OTHER"]),
    ("expected_status", "violations", None), ("unknown_handling", "correct", "true"),
    ("number_consistency", "judgement", "almost"), ("number_consistency", "judgement", None),
])
def test_ac11_an_expected_value_of_the_wrong_type_is_refused(kind, field, value):
    case = _valid_case(kind)
    case["expected"][field] = value
    assert any(m.startswith("oracle_confirmation[0].expected") for m in oracle.confirmation_violations([case]))


def test_ac11_a_reason_only_with_unknown():
    case = next(copy.deepcopy(c) for c in cases() if c["kind"] == "rule3_scheme_a" and c["expected"]["result"] == "FAIL")
    case["expected"]["reason"] = "R3_AREA_UNMAPPED"
    assert "oracle_confirmation[0].expected.reason is not null for PASS or FAIL" in oracle.confirmation_violations([case])
    case["expected"] = {"result": "UNKNOWN", "reason": None}
    assert oracle.confirmation_violations([case])


def test_ac11_rule3_table_is_checked_by_bank():
    case = _valid_case("rule3_scheme_a")
    del case["input"]["rule3_table"]["segments"][0]["partially_unmapped"]
    expected = bank._rule3_table_violations("oracle_confirmation[0].input.rule3_table", case["input"]["rule3_table"])
    assert expected and set(expected) <= set(oracle.confirmation_violations([case]))


def test_ac11_question_entry_profile_dusk_road_and_hours_are_checked_by_bank():
    base = _valid_case("oracle_fact")
    label = "oracle_confirmation[0].input"

    case = copy.deepcopy(base)
    case["input"]["question"]["start_fuel_pct"] = 101
    assert set(bank.question_violations(case["input"]["question"], f"{label}.question")) <= \
        set(oracle.confirmation_violations([case]))

    case = copy.deepcopy(base)
    case["input"]["entry"]["missing_items"] = ["road_events"]
    full = {"question_id": "Q00", **case["input"]["entry"], "town_record_ref": oracle._DUMMY_TOWN_RECORD,
            "freeway_check": oracle._DUMMY_FREEWAY}
    assert bank.answer_violations(full, f"{label}.entry")
    assert set(bank.answer_violations(full, f"{label}.entry")) <= set(oracle.confirmation_violations([case]))

    case = copy.deepcopy(base)
    case["input"]["entry"]["hand_values"]["safe_duration_norest_s"] = 999999
    assert any("CL-E2-4" in m for m in oracle.confirmation_violations([case]))

    case = copy.deepcopy(base)
    case["input"]["profile"]["default_break_duration_min"] = None
    assert [f"{label}.profile: {m}" for m in bank.profile_violations(case["input"]["profile"])][0] in \
        oracle.confirmation_violations([case])

    case = copy.deepcopy(base)
    case["input"]["dusk"]["civil_dusk"] = "17:30"
    assert set(bank._dusk_violations(f"{label}.dusk", case["input"]["dusk"])) <= set(oracle.confirmation_violations([case]))

    case = copy.deepcopy(base)
    case["input"]["road_events"]["source_available"] = True
    found = bank._road_events_violations(f"{label}.road_events", case["input"]["road_events"])
    assert found and set(found) <= set(oracle.confirmation_violations([case]))

    case = copy.deepcopy(base)
    case["input"]["station_hours"]["ST-9"] = None
    assert f"{label}.station_hours has a key that is not a station_ref of the list" in oracle.confirmation_violations([case])


def test_ac11_the_answer_is_checked_as_ea1():
    case = _valid_case("oracle_fact")
    case["input"]["answer"]["outcome"] = "maybe"
    assert "oracle_confirmation[0].input.answer.outcome is not one of its listed values" in \
        oracle.confirmation_violations([case])
    case = _valid_case("number_consistency")
    case["input"]["answer"]["civil_dusk_at"] = "17:30"
    assert any("civil_dusk_at" in m for m in oracle.confirmation_violations([case]))


@pytest.mark.parametrize("mutate,needle", [
    (lambda i: i["entry"]["rule3_table"]["segments"].pop(), "rule3_table does not have one row per route segment"),
    (lambda i: i["entry"]["rule3_table"]["segments"][0].update(cum_length_m=9000), "cum_length_m is not the route's"),
    (lambda i: i["question"].update(trip_type="round_trip"), "question.trip_type is not the route's"),
    (lambda i: i["route"]["checkpoints"].pop(0), "not exactly one start"),
    (lambda i: i["route"]["checkpoints"][1].update(station_ref=None), "station_ref is not a non-empty string"),
    (lambda i: i["route"]["checkpoints"][1].update(kind="depot"), "kind is not one of its listed values"),
    (lambda i: i["route"]["route_segments"][1].update(length_m=0), "length_m is not a positive finite number"),
    (lambda i: i["route"]["route_segments"][1].update(seg_index=5), "seg_index is not its position"),
    (lambda i: i["route"]["checkpoints"][1].update(after_seg_count=9), "after_seg_count is not an integer within 0..n"),
    (lambda i: i["route"].update(trip_type="round_trip"), "a round trip has exactly one turnaround"),
    (lambda i: i["route"].update(extra=0.1), "closed key set"),
])
def test_ac11_the_route_view_is_checked(mutate, needle):
    case = _valid_case("oracle_fact")
    mutate(case["input"])
    assert any(needle in m for m in oracle.confirmation_violations([case])), oracle.confirmation_violations([case])


def test_ac11_a_coordinate_or_file_key_anywhere_in_a_case_is_refused():
    case = _valid_case("oracle_fact")
    case["input"]["route"]["checkpoints"][0]["lat"] = 0.1234
    assert any("(H-2)" in m for m in oracle.confirmation_violations([case]))
    case = _valid_case("expected_status")
    case["input"]["entry"]["town_record_ref"] = {"file": "x.json"}
    assert any("(H-2)" in m for m in oracle.confirmation_violations([case]))


def test_ac11_the_container_rules_of_bank_apply():
    data = cases()[:2]
    data[1]["case_id"] = data[0]["case_id"]
    assert "oracle_confirmation: a case_id appears more than once" in oracle.confirmation_violations(data)
    assert oracle.confirmation_violations([]) == ["oracle_confirmation must be a non-empty list"]
    bad_id = _valid_case("time_invariance")
    bad_id["case_id"] = "C1"
    assert "oracle_confirmation[0].case_id is not OC and two or three digits" in oracle.confirmation_violations([bad_id])


def test_ac11_messages_carry_no_value():
    case = _valid_case("oracle_fact")
    case["input"]["question"]["text"] = "MARKER-5521"
    case["input"]["route"]["checkpoints"][1]["kind"] = "MARKER-5522"
    case["expected"]["violations"] = ["MARKER-5523"]
    case["extra-MARKER-5524"] = 1
    found = oracle.confirmation_violations([case])
    assert found and not any("MARKER" in m for m in found)


def test_ac11_the_e2_2_placeholder_cases_are_not_valid_cases():
    key = json.loads((FIXTURES / "E2-KEY-v1.json").read_bytes().decode("utf-8"))
    assert oracle.confirmation_violations(key["oracle_confirmation"])


# ================================================================ OR-1
def test_or1_loading_compares_each_file_with_the_manifest_hash():
    refs = frozen_refs()
    frozen = oracle.load_frozen(**refs)
    assert frozen.sha256["bank"] == rule_t_file_sha256(refs["bank_file"].path)
    assert frozen.sha256["key"] == rule_t_file_sha256(refs["key_file"].path)
    assert frozen.sha256["profile"] == rule_t_file_sha256(refs["profile_file"].path)
    assert frozen.sha256["bundles"] == tuple(rule_b_file_sha256(r.path) for r in refs["bundle_files"])
    assert frozen.sha256["catalogs"] == tuple(rule_b_file_sha256(r.path) for r in refs["catalog_files"])
    assert [q["question_id"] for q in frozen.questions] == [f"Q{i:02d}" for i in range(1, 13)]


@pytest.mark.parametrize("which", ["bank_file", "key_file", "profile_file", "bundle_files", "catalog_files"])
def test_or1_a_hash_that_is_not_the_manifests_is_refused(which):
    refs = frozen_refs()
    if which.endswith("s"):
        first = refs[which][0]
        refs[which] = [oracle.FileRef(first.path, "0" * 64)] + refs[which][1:]
    else:
        refs[which] = oracle.FileRef(refs[which].path, "f" * 64)
    with pytest.raises(oracle.OracleInputError) as error:
        oracle.load_frozen(**refs)
    assert any("SHA-256 is not the manifest's (OR-1)" in m for m in error.value.violations)


@pytest.mark.parametrize("bad", ["", "ABC", "0" * 63, "G" * 64, None])
def test_or1_a_manifest_hash_outside_its_grammar_is_refused(bad):
    refs = frozen_refs()
    refs["bank_file"] = oracle.FileRef(refs["bank_file"].path, bad)
    with pytest.raises(oracle.OracleInputError):
        oracle.load_frozen(**refs)


def test_or1_a_path_without_its_hash_is_refused():
    refs = frozen_refs()
    refs["bank_file"] = refs["bank_file"].path
    with pytest.raises(oracle.OracleInputError):
        oracle.load_frozen(**refs)


def test_or1_the_rule_t_hash_ignores_crlf_and_the_rule_b_hash_does_not(tmp_path):
    refs = frozen_refs()
    crlf_bank = tmp_path / "E2-BANK-v1.json"
    crlf_bank.write_bytes(refs["bank_file"].path.read_bytes().replace(b"\n", b"\r\n"))
    refs["bank_file"] = oracle.FileRef(crlf_bank, refs["bank_file"].sha256)
    oracle.load_frozen(**refs)
    crlf_bundle = tmp_path / "bundle-DB-01.json"
    crlf_bundle.write_bytes(refs["bundle_files"][0].path.read_bytes().replace(b"\n", b"\r\n"))
    refs["bundle_files"] = [oracle.FileRef(crlf_bundle, refs["bundle_files"][0].sha256)] + refs["bundle_files"][1:]
    with pytest.raises(oracle.OracleInputError):
        oracle.load_frozen(**refs)


def test_or1_a_cross_file_violation_is_refused(tmp_path):
    refs = frozen_refs()
    key = json.loads(refs["key_file"].path.read_bytes())
    key["bank_id"] = "E2-BANK-v2"
    path = tmp_path / "E2-KEY-v1.json"
    data = json.dumps(key, ensure_ascii=False, indent=2).encode("utf-8")
    path.write_bytes(data)
    refs["key_file"] = oracle.FileRef(path, bank.read_answer_key(path).sha256)
    with pytest.raises(oracle.OracleInputError):
        oracle.load_frozen(**refs)


def test_or1_a_format_error_is_raised_as_an_oracle_input_error(tmp_path):
    refs = frozen_refs()
    path = tmp_path / "E2-PROFILE-v1.json"
    path.write_bytes(b'{"version": "E2-PROFILE-v1"}')
    refs["profile_file"] = oracle.FileRef(path, "0" * 64)
    with pytest.raises(oracle.OracleInputError) as error:
        oracle.load_frozen(**refs)
    assert all(m.startswith("profile: ") for m in error.value.violations)


def test_or1_the_pilot_set_loads_without_confirmation_cases():
    refs = frozen_refs()
    pilot = _ref(FIXTURES / "E2-PILOT-v1.json", bank.read_pilot)
    frozen = oracle.load_frozen_pilot(pilot, refs["profile_file"], refs["bundle_files"], refs["catalog_files"])
    assert frozen.cases == ()
    assert all(q["question_id"].startswith("P") for q in frozen.questions)
    assert oracle.freeze_violations(frozen) == []


def test_judge_combines_facts_unknown_handling_and_number_consistency():
    result = oracle.judge(FROZEN, answer(qid="Q03", dusk=None, rules=("UNKNOWN", "PASS", "PASS", "UNKNOWN"),
                                         unknown=("dusk", "road_events"), safe="09:30", typ="09:15"))
    assert result == {"question_id": "Q03", "group": "A2", "facts": [], "unknown_handling": True,
                      "number_consistency": "no_answer_value"}
    with pytest.raises(oracle.OracleInputError):
        oracle.judge(FROZEN, answer(qid="Q99"))
    with pytest.raises(oracle.OracleInputError):
        oracle.judge(FROZEN, {**answer(), "group": "A4"})


# ================================================================ EA-1 reading
@pytest.mark.parametrize("change", [
    {"group": "A4"}, {"status_origin": "validator"}, {"outcome": "plans"}, {"plan_status": "INFEASIBLE"},
    {"plan_status": None}, {"no_answer_kind": "truncated"}, {"departure_at": "2026-12-10T08:00+08:00"},
    {"civil_dusk_at": "2026-12-10T17:30:00Z"}, {"refuel_checkpoint_ids": [""]}, {"refuel_station_names": "x"},
    {"rule_results": {"1": "PASS", "2": "PASS", "3": "PASS"}}, {"rule_results": {"1": "OK", "2": None, "3": None, "4": None}},
    {"unknown_items": ["weather"]}, {"unknown_items": ["dusk", "dusk"]}, {"explanation": 3}, {"question_id": "Q1"},
])
def test_ea1_values_outside_their_lists_are_refused(change):
    assert oracle.ea1_violations({**CLEAN, **change})


def test_ea1_classification_of_refusal_and_no_answer():
    assert oracle.ea1_violations(REFUSAL) == []
    assert oracle.ea1_violations(MODEL_REFUSAL) == []
    assert oracle.ea1_violations({**REFUSAL, "plan_status": "CONDITIONAL"})
    assert oracle.ea1_violations(NO_ANSWER) == []
    assert oracle.ea1_violations({**NO_ANSWER, "no_answer_kind": None})
    assert oracle.ea1_violations(answer(group="A3")) == []
    assert oracle.ea1_violations({**answer(group="A3"), "status_origin": "llm_declared"})


# ================================================================ AC (12) CL-E2-11
EMPTY_ANSWERS = {"no_answer": NO_ANSWER, "model_refusal": MODEL_REFUSAL}
NON_EMPTY = [("plan_status", "INFEASIBLE"), ("departure_at", t("08:00")), ("arrival_end_typ_at", t("09:40")),
             ("arrival_end_safe_at", t("10:00")), ("civil_dusk_at", t("17:30")), ("explanation", ""),
             ("explanation", "合成說明。"), ("refuel_checkpoint_ids", [f"{RID}-CP02"]),
             ("refuel_station_names", ["合成站甲"]), ("unknown_items", ["dusk"])]


def test_ac12_the_empty_answers_are_accepted():
    assert oracle.ea1_violations(NO_ANSWER) == []
    assert oracle.ea1_violations(MODEL_REFUSAL) == []
    for kind in oracle.NO_ANSWER_KINDS:
        assert oracle.ea1_violations({**NO_ANSWER, "no_answer_kind": kind}) == []


@pytest.mark.parametrize("which", list(EMPTY_ANSWERS))
@pytest.mark.parametrize("field,value", NON_EMPTY)
def test_ac12_each_non_empty_field_is_refused(which, field, value):
    a = {**EMPTY_ANSWERS[which], field: value}
    found = oracle.ea1_violations(a)
    assert f"answer.{field} is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))" in found


@pytest.mark.parametrize("which", list(EMPTY_ANSWERS))
@pytest.mark.parametrize("rule_id", ["1", "2", "3", "4"])
@pytest.mark.parametrize("value", ["PASS", "FAIL", "UNKNOWN"])
def test_ac12_each_rule_result_value_is_refused(which, rule_id, value):
    a = copy.deepcopy(EMPTY_ANSWERS[which])
    a["rule_results"][rule_id] = value
    assert f"answer.rule_results.{rule_id} is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))" \
        in oracle.ea1_violations(a)


def test_ac12_a_declared_refusal_is_not_held_to_the_empty_rule():
    # no_answer_kind null: plan_status INFEASIBLE or null, other fields as answered (CL-E2-11 (c), (d))
    declared = {**REFUSAL, "unknown_items": ["road_events"], "explanation": "合成：不可行。",
                "rule_results": {"1": "PASS", "2": "PASS", "3": "PASS", "4": "FAIL"}}
    assert oracle.ea1_violations(declared) == []
    assert oracle.ea1_violations({**declared, "plan_status": None}) == []
    assert oracle.ea1_violations({**declared, "plan_status": "CONDITIONAL"})


def test_ac12_the_a_b_rules_of_cl_e2_11_are_kept():
    # (a) no_answer_kind: one of the six for no_answer; model_refusal or null for refusal; null for a plan
    assert oracle.ea1_violations({**NO_ANSWER, "no_answer_kind": None})
    assert oracle.ea1_violations({**NO_ANSWER, "no_answer_kind": "model_refusal"})
    assert oracle.ea1_violations({**MODEL_REFUSAL, "no_answer_kind": "invalid_output"})
    assert oracle.ea1_violations({**CLEAN, "no_answer_kind": "model_refusal"})
    # (b) rule_results is an object with exactly the four keys, never null
    assert oracle.ea1_violations({**NO_ANSWER, "rule_results": None})
    assert oracle.ea1_violations({**NO_ANSWER, "rule_results": {"1": None, "2": None, "3": None}})
    assert oracle.ea1_violations({**NO_ANSWER, "rule_results": {"1": None, "2": None, "3": None, "4": None, "5": None}})


def test_ac12_messages_carry_no_value():
    a = {**NO_ANSWER, "explanation": "MARKER-6601", "refuel_station_names": ["MARKER-6602"],
         "civil_dusk_at": t("17:30")}
    found = oracle.ea1_violations(a)
    assert len(found) == 3 and not any("MARKER" in m or "17:30" in m for m in found)


def test_ac12_judge_refuses_a_no_answer_with_content():
    with pytest.raises(oracle.OracleInputError):
        oracle.judge(FROZEN, {**NO_ANSWER, "unknown_items": ["dusk"]})
    assert oracle.judge(FROZEN, NO_ANSWER)["facts"] is None


def test_ac12_the_fixture_answers_follow_cl_e2_11():
    for c in cases():
        if "answer" in c["input"]:
            assert oracle.ea1_violations(c["input"]["answer"]) == [], c["case_id"]


# ================================================================ H-3 wording (E-7, OR-9)
def test_h3_the_module_text_follows_the_wording_rules():
    text = " ".join(MODULE_PATH.read_text(encoding="utf-8").split())
    for banned in ("P90", "percentile", "百分位", "警特報", "Google Maps"):
        assert banned not in text
    assert 'the Oracle is not "fully independent"' in text
    assert "not an official weather warning" in text
    assert "no output of this module on synthetic data is an E2 result" in text
