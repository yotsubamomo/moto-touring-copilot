"""WX-4 (Issue #67; SPEC-WX v1 section 6.4 scope (2), (3), CL-WX-7, CL-WX-10): `planner.rule3_provider`,
the product provider of rule 3 and of the per-segment weather (`build_rule3_input`,
`make_forecast_evidence`), on its own and through WX-3's `planner.evaluate.evaluate_round` and
`planner.run.start_plan`.

Everything is synthetic: the forecast snapshots, segment towns, contexts and Evidence are made up
here or in tests/test_planner_weather.py; the routes, pace table, stations and scripted Planner are
the synthetic ones of tests/test_planner_pln3.py and tests/test_integration_pln.py (positions made
by formula a few kilometres from 0 deg N, 0 deg E, open ocean); the township squares around them are
made up in this file and are no real boundary. No test opens a network connection, reads `data/`,
`.env` or any boundary or forecast file, or creates an LLM client. The results show what the program
does with these synthetic inputs only.
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
from datetime import date

import pytest

import test_integration_pln as I
import test_integration_rte as rte
import test_plan_con1 as con1
import test_planner_pln3 as pln3
import test_planner_weather as WT
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot.plan import texts
from moto_copilot.pace import build_pace_table
from moto_copilot.plan.validate import validate_weather_segments
from moto_copilot.planner import rule3_provider as P
from moto_copilot.planner.rule3_provider import build_rule3_input, make_forecast_evidence
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import Rule3Context, Rule3Input
from moto_copilot.routes import segment_route
from moto_copilot.routes.towns import map_segments, matches
from moto_copilot.routing import ValhallaClient, get_route
from moto_copilot.validator import judge_rule3

no_network_no_llm = WT.no_network_no_llm   # the same autouse guard as the weather tests

SRC_DIR = con1.SRC_DIR
PROVIDER_PY = SRC_DIR / "moto_copilot" / "planner" / "rule3_provider.py"
LLM_DIR = SRC_DIR / "moto_copilot" / "planner" / "llm"
RID, DAY, stamp, window = WT.RID, WT.DAY, WT.stamp, WT.window
snap, three_hourly, loc, area, towns_of, eta = WT.snap, WT.three_hourly, WT.loc, WT.area, WT.towns_of, WT.eta
SHORT, LONG, COUNTY_SHORT = WT.SHORT, WT.LONG, WT.COUNTY_SHORT


def test_the_network_guard_is_in_effect():
    import socket
    with pytest.raises(AssertionError):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ synthetic contexts

def code(i: int) -> str:
    return f"999001{i:02d}"


def world(spec, *, trip="one_way", k=None, status="ok"):
    """One segment per item of `spec`: an int pop, None (a blank value), "OOC" (the arrival is
    after the forecast's coverage), "UNMAPPED" (no township), "MISSING" (a township that is not in
    the forecast) or ("PARTIAL", pop) (some test points unmapped). Each segment has its own
    township; every arrival is 07:00 to 07:30. Returns (snapshot, segment towns, context)."""
    areas, locations = [], []
    for i, item in enumerate(spec):
        c = code(i)
        if item == "UNMAPPED":
            areas.append(area(i, (), tested=11, unmapped=11))
            continue
        if item == "MISSING":
            areas.append(area(i, (c,)))
            continue
        if isinstance(item, tuple):
            areas.append(area(i, (c,), tested=11, unmapped=3))
            item = item[1]
        else:
            areas.append(area(i, (c,)))
        locations.append(three_hourly(c, [10, 10] if item == "OOC" else [item] * 8))
    if not locations:
        locations.append(three_hourly(code(99), [10] * 8))
    snapshot = snap(*locations)
    towns = towns_of(*areas)
    return snapshot, towns, context_of(towns, len(spec), trip=trip, k=k, status=status)


def context_of(towns, n, *, trip="one_way", k=None, status="ok", **changes):
    route = {"route_id": RID, "n_segments": n}
    segments = [{"seg_index": i, "route_id": RID, "cum_length_m": cum, "end_lat": lat, "end_lon": lon,
                 "seg_category": "C1"} for i, (cum, lat, lon) in enumerate(towns.segment_ends)]
    checkpoints = [{"checkpoint_id": "CP-S", "kind": "start", "after_seg_count": 0}]
    if trip == "round_trip":
        checkpoints.append({"checkpoint_id": "CP-T", "kind": "turnaround", "after_seg_count": k})
    checkpoints.append({"checkpoint_id": "CP-E", "kind": "end", "after_seg_count": n})
    arrivals = [(None, None) if status == "unknown" else window(7, 7.5)] * n
    header, rows = eta(*arrivals, status=status)
    values = {"route": route, "route_segments": segments, "checkpoints": checkpoints, "eta_header": header,
              "eta_segments": rows, "trip_type": trip, "plan_date": DAY}
    values.update(changes)
    return Rule3Context(**values)


def area_evidence(towns, **changes) -> dict:
    row = {"evidence_id": "EV-AREA", "source": "合成的鄉鎮界線檔", "source_type": "snapshot",
           "fetched_at": None, "snapshot_at": "2031-01-01T00:00:00+08:00", "built_at": None,
           "version": towns.areas_version, "coverage": texts.TX_EV_AREA_COVERAGE, "simulated": False}
    row.update(changes)
    return row


def provider(snapshot, towns, source_type="snapshot") -> Rule3Input:
    return build_rule3_input(snapshot, towns, forecast_evidence=make_forecast_evidence(snapshot, source_type=source_type),
                             area_evidence=area_evidence(towns))


def judged(spec, **kw):
    snapshot, towns, ctx = world(spec, **kw)
    r3 = provider(snapshot, towns)
    return r3.evaluate(ctx), r3.weather(ctx), ctx


# ================================================================ scope (2): the result and its code

@pytest.mark.parametrize("spec, result, code_", [
    ([10, 20, 30, 40, 50], "PASS", "R3_NO_ALERT_IN_RANGE"),
    ([10, 20, 30, 40, 70], "FAIL", "R3_ALERT_IN_RANGE"),
    ([10, 20, 30, 40, None], "UNKNOWN", "R3_FORECAST_UNAVAILABLE"),
    ([10, 20, 30, 40, "OOC"], "UNKNOWN", "R3_OUT_OF_COVERAGE"),
    ([10, 20, 30, 40, "UNMAPPED"], "UNKNOWN", "R3_AREA_UNMAPPED"),
    ([10, 20, 30, 40, "MISSING"], "UNKNOWN", "R3_AREA_UNMAPPED"),
    ([10, 20, 30, 40, ("PARTIAL", 30)], "UNKNOWN", "R3_AREA_UNMAPPED"),
    ([10, 20, 30, 40, ("PARTIAL", 90)], "FAIL", "R3_ALERT_IN_RANGE"),    # AC(1): FAIL priority
])
def test_scope2_the_rule_result_its_code_text_class_and_evidence(spec, result, code_):
    rule, weather, ctx = judged(spec)
    assert plan.validate_rule_result(rule) == []
    assert (rule["rule_id"], rule["result"], rule["reason_code"]) == (3, result, code_)
    assert rule["reason"] == texts.TX_REASON[code_]
    assert rule["evidence_ids"] == ["EV-FORECAST", "EV-AREA"]
    entry = plan.reason_code_entry(code_)
    if result == "UNKNOWN":
        assert rule["reason_class"] in entry.reason_classes
        assert rule["manual_check_guidance"] == plan.guidance(3, rule["reason_class"])
    else:
        assert rule["reason_class"] is None and rule["manual_check_guidance"] is None
    outcome = judge_rule3([s["cum_length_m"] for s in ctx.route_segments], "one_way",
                          [s["pop_class"] for s in weather])
    assert outcome.result == result and [s["in_rule3_range"] for s in weather] == list(outcome.in_range)


def test_scope2_the_reason_classes_are_those_of_tb_2():
    expected = {"R3_OUT_OF_COVERAGE": "OUT_OF_COVERAGE", "R3_FORECAST_UNAVAILABLE": "SOURCE_ERROR",
                "R3_AREA_UNMAPPED": "NO_SOURCE"}
    for spec, code_ in (([None], "R3_FORECAST_UNAVAILABLE"), (["OOC"], "R3_OUT_OF_COVERAGE"),
                        (["UNMAPPED"], "R3_AREA_UNMAPPED")):
        rule, _, _ = judged(spec)
        assert (rule["reason_code"], rule["reason_class"]) == (code_, expected[code_])


# ================================================================ AC(2): the range

@pytest.mark.parametrize("where", [0, 1, 2, 3])
def test_ac2_one_way_a_high_alert_outside_the_last_20_percent_does_not_count(where):
    spec = [10] * 5
    spec[where] = 95
    rule, weather, _ = judged(spec)
    assert rule["result"] == "PASS"
    assert [s["in_rule3_range"] for s in weather] == [False, False, False, False, True]
    assert weather[where]["pop_class"] == "HIGH_ALERT"


def test_ac2_one_way_a_missing_value_outside_the_range_does_not_count():
    rule, _, _ = judged([None, "OOC", "UNMAPPED", "MISSING", 20])
    assert rule["result"] == "PASS"


@pytest.mark.parametrize("k, result", [(3, "FAIL"), (4, "PASS")])
def test_ac2_round_trip_the_outbound_count_is_the_turnaround_after_seg_count(k, result):
    # segment 3 is HIGH_ALERT; with k = 3 it is after the turnaround, with k = 4 it is not
    rule, weather, _ = judged([95, 95, 95, 95, 10, 10], trip="round_trip", k=k)
    assert rule["result"] == result
    assert [s["in_rule3_range"] for s in weather] == [i >= k for i in range(6)]


def test_ac2_round_trip_outbound_high_alerts_do_not_count():
    rule, _, _ = judged([95, 95, 95, 10, 10, 10], trip="round_trip", k=3)
    assert rule["result"] == "PASS"


@pytest.mark.parametrize("checkpoints", [
    [{"kind": "start", "after_seg_count": 0}, {"kind": "end", "after_seg_count": 6}],
    [{"kind": "turnaround", "after_seg_count": 3}, {"kind": "turnaround", "after_seg_count": 3}],
    [{"kind": "turnaround", "after_seg_count": True}],
    [{"kind": "turnaround", "after_seg_count": 6}],          # judge_rule3 needs 0 < k < n
    [{"kind": "turnaround", "after_seg_count": 0}],
])
def test_ac2_a_round_trip_without_one_usable_turnaround_is_refused(checkpoints):
    snapshot, towns, _ = world([10] * 6, trip="round_trip", k=3)
    ctx = context_of(towns, 6, trip="round_trip", k=3, checkpoints=checkpoints)
    r3 = provider(snapshot, towns)
    for call in (r3.evaluate, r3.weather):
        with pytest.raises(ValueError) as error:
            call(ctx)
        assert str(error.value).startswith("rule3_provider: ")
        assert error.value.__cause__ is None and error.value.__context__ is None


# ================================================================ AC(3): the fixed order of the reasons

@pytest.mark.parametrize("tail, code_", [
    (["OOC", "UNMAPPED", None], "R3_FORECAST_UNAVAILABLE"),     # all three in the range
    (["UNMAPPED", None, "OOC"], "R3_FORECAST_UNAVAILABLE"),
    (["UNMAPPED", "OOC", 10], "R3_OUT_OF_COVERAGE"),
    (["MISSING", ("PARTIAL", 20), 10], "R3_AREA_UNMAPPED"),
])
def test_ac3_the_first_reason_of_the_fixed_order_in_the_range(tail, code_):
    rule, _, _ = judged([None, None, None] + tail, trip="round_trip", k=3)
    assert (rule["result"], rule["reason_code"]) == ("UNKNOWN", code_)


def test_ac3_a_high_alert_in_the_range_wins_over_every_missing_value():
    rule, _, _ = judged([10, 10, 10, "OOC", None, 80], trip="round_trip", k=3)
    assert (rule["result"], rule["reason_code"]) == ("FAIL", "R3_ALERT_IN_RANGE")


# ================================================================ an unknown ETA (CL-WX-14 K-3, K-4)

def test_an_unknown_eta_without_the_detail_gives_null_weather_and_evaluate_refuses():
    """CL-WX-14 K-3: `R3_ETA_UNKNOWN`'s text needs the context's `eta_unknown_detail`; without it
    `evaluate` raises a fixed-message ValueError (fail closed) and never writes another text."""
    snapshot, towns, ctx = world([10] * 6, trip="round_trip", k=3, status="unknown")
    assert ctx.eta_unknown_detail is None
    r3 = provider(snapshot, towns)
    weather = r3.weather(ctx)
    assert all(s["arrival_typ"] is None and s["pop_pct"] is None and s["evidence_id"] is None for s in weather)
    assert validate_weather_segments(weather, 6) == []
    with pytest.raises(ValueError, match="eta_unknown_detail") as error:
        r3.evaluate(ctx)
    assert str(error.value).startswith("rule3_provider: ") and error.value.__cause__ is None


DETAIL = "合成類別的路段配速資料還差 3 個路段；另一合成類別的路段配速資料還差 1 個路段"


def test_k3_an_unknown_eta_with_the_detail_is_r3_eta_unknown_with_the_template():
    snapshot, towns, ctx = world([95] * 6, trip="round_trip", k=3, status="unknown")
    ctx = context_of(towns, 6, trip="round_trip", k=3, status="unknown", eta_unknown_detail=DETAIL)
    r3 = provider(snapshot, towns)
    rule = r3.evaluate(ctx)
    assert plan.validate_rule_result(rule) == []
    assert (rule["result"], rule["reason_code"], rule["reason_class"]) == ("UNKNOWN", "R3_ETA_UNKNOWN",
                                                                           "UPSTREAM_UNKNOWN")
    assert rule["reason"] == texts.TX_REASON["R3_ETA_UNKNOWN"].format(eta_unknown_detail=DETAIL)
    assert rule["reason"] == f"無法估計抵達時間：{DETAIL}。"
    assert rule["manual_check_guidance"] == plan.guidance(3, "UPSTREAM_UNKNOWN")
    assert rule["evidence_ids"] == ["EV-FORECAST", "EV-AREA"]
    assert all(s["pop_pct"] is None for s in r3.weather(ctx))           # never the 95 of the forecast


def test_k4_through_evaluate_round_rule_3_has_rule_1s_detail(tmp_path):
    """CL-WX-14 K-2, K-4: an ETA made unknown by a pace table with too few segments (the EV-7 case
    of tests/test_planner_pln3.py); rule 3's text holds exactly the detail of rule 1's."""
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    header, categories = build_pace_table(rte.derived_rows(), sorted(rte.TRIP_CURVATURES),
                                          pace_version="user-02", min_segments=10, built_at=rte.BUILT)
    assert all(c["speed_kmh"] is None for c in categories)
    prepared = pln3.prepared_of(resolved, pace=pln3.pace_inputs(header, categories))
    towns = map_segments(segment_route(resolved.route, header["category_scheme"]), town_areas())
    route, segments, _ = prepared.records()
    assert matches(towns, route, segments)
    round_ = pln3.run(prepared, rule3=provider(day_snapshot(10, 80), towns))
    assert round_.completed and round_.failure is None and round_.candidates
    prefix = "無法估計抵達時間："
    for cand in round_.candidates:
        r1, r2, r3_ = cand["rule_results"][:3]
        assert (r1["reason_code"], r3_["reason_code"]) == ("R1_ETA_UNKNOWN", "R3_ETA_UNKNOWN")
        assert (r3_["result"], r3_["reason_class"]) == ("UNKNOWN", "UPSTREAM_UNKNOWN")
        assert r3_["reason"] == r1["reason"] == r2["reason"]
        assert r3_["reason"].startswith(prefix) and r3_["reason"][len(prefix):-1]
        assert all(s["pop_pct"] is None and s["arrival_typ"] is None for s in cand["weather"])
        assert validate_weather_segments(cand["weather"], prepared.n_segments) == []


def test_k2_an_ok_eta_passes_no_detail(tmp_path, monkeypatch):
    seen = []
    real = Rule3Context.__post_init__

    def spy(self):
        real(self)
        seen.append(self.eta_unknown_detail)

    monkeypatch.setattr(Rule3Context, "__post_init__", spy)
    prepared, towns = route_inputs(tmp_path, "round_trip")
    round_ = pln3.run(prepared, rule3=provider(day_snapshot(10, 20), towns))
    assert round_.completed and seen and set(seen) == {None}


# ================================================================ K-1: Rule3Context.eta_unknown_detail

def test_k1_the_field_is_last_with_a_default_and_old_constructions_are_unchanged():
    _, towns, ctx = world([10] * 3, status="unknown")
    names = [f for f in Rule3Context.__dataclass_fields__]
    assert names[-1] == "eta_unknown_detail" and len(names) == 8
    positional = Rule3Context(ctx.route, ctx.route_segments, ctx.checkpoints, ctx.eta_header, ctx.eta_segments,
                              ctx.trip_type, ctx.plan_date)
    assert positional.eta_unknown_detail is None
    assert Rule3Context(ctx.route, ctx.route_segments, ctx.checkpoints, ctx.eta_header, ctx.eta_segments,
                        ctx.trip_type, ctx.plan_date, DETAIL).eta_unknown_detail == DETAIL
    assert repr(positional) == repr(context_of(towns, 3, status="unknown", eta_unknown_detail=DETAIL))
    assert DETAIL not in repr(context_of(towns, 3, status="unknown", eta_unknown_detail=DETAIL))


@pytest.mark.parametrize("value, kind", [(3, TypeError), (b"x", TypeError), (["x"], TypeError),
                                         ("", ValueError), ("合成\n細節", ValueError), ("合成\t細節", ValueError),
                                         ("\x7f", ValueError), ("合成\x85細節", ValueError)])
def test_k1_a_detail_that_is_not_a_non_empty_text_without_control_characters_is_refused(value, kind):
    _, towns, _ = world([10] * 3, status="unknown")
    with pytest.raises(kind):
        context_of(towns, 3, status="unknown", eta_unknown_detail=value)


def test_k1_a_detail_with_an_ok_eta_is_refused():
    _, towns, _ = world([10] * 3)
    assert context_of(towns, 3).eta_unknown_detail is None
    with pytest.raises(ValueError, match="ok"):
        context_of(towns, 3, eta_unknown_detail=DETAIL)
    assert context_of(towns, 3, status="unknown", eta_unknown_detail=DETAIL).eta_unknown_detail == DETAIL


# ================================================================ AC(4): only township snapshots

def test_ac4_a_county_snapshot_is_refused():
    county = snap(three_hourly(code(0), [10] * 8, dataset=COUNTY_SHORT), datasets=(COUNTY_SHORT,), level="county")
    _, towns, _ = world([10])
    township = snap(three_hourly(code(0), [10] * 8))
    with pytest.raises(ValueError, match="township"):
        build_rule3_input(county, towns, forecast_evidence=make_forecast_evidence(township, source_type="snapshot"),
                          area_evidence=area_evidence(towns))
    with pytest.raises(ValueError, match="township"):
        make_forecast_evidence(county, source_type="snapshot")


# ================================================================ AC(5): DD-WX-7

@pytest.mark.parametrize("change", ["route_id", "n_segments", "cum_length_m", "end_lat", "end_lon"])
def test_ac5_segment_towns_of_another_route_are_refused(change):
    snapshot, towns, ctx = world([10] * 5)
    route, segments = dict(ctx.route), [dict(s) for s in ctx.route_segments]
    if change == "route_id":
        route["route_id"] = "RS-9999999999"
    elif change == "n_segments":
        route["n_segments"] = 6
    else:
        segments[2][change] = segments[2][change] + (1.0 if change == "cum_length_m" else 1e-7)
    other = context_of(towns, 5, route=route, route_segments=segments)
    assert not matches(towns, other.route, other.route_segments)
    r3 = provider(snapshot, towns)
    for call in (r3.evaluate, r3.weather):
        with pytest.raises(ValueError, match="DD-WX-7") as error:
            call(other)
        assert "RS-" not in str(error.value) and "0.000" not in str(error.value)


def test_ac5_a_context_of_another_type_is_refused():
    snapshot, towns, ctx = world([10])
    r3 = provider(snapshot, towns)
    with pytest.raises(TypeError):
        r3.evaluate({"route": ctx.route})


# ================================================================ scope (3): EV-FORECAST

def test_scope3_ev_forecast_of_one_source():
    snapshot = snap(three_hourly(code(0), [10] * 8))
    ev = make_forecast_evidence(snapshot, source_type="snapshot")
    assert ev == {"evidence_id": "EV-FORECAST", "source": P.FORECAST_SOURCE, "source_type": "snapshot",
                  "fetched_at": None, "snapshot_at": WT.SNAP_AT[0].isoformat(), "built_at": None,
                  "version": f"{SHORT} 回應 SHA-256 {'a' * 64}",
                  "coverage": "預報涵蓋 2026-11-22 00:00–2026-11-23 00:00；預報時段 3 小時一筆。",
                  "simulated": False}
    assert plan.validate_evidence(ev) == []
    assert P.FORECAST_SOURCE == "中央氣象署鄉鎮天氣預報的降雨機率"
    assert ev["coverage"] == texts.TX_EV_FORECAST_COVERAGE.format(start="2026-11-22 00:00",
                                                                  end="2026-11-23 00:00", h="3")


def test_scope3_ev_forecast_of_two_sources_takes_the_earliest_snapshot_at_and_lists_both():
    snapshot = snap(loc(code(0), (0, 3, 10), (3, 3, 10), (6, 6, 20, LONG), (12, 12, 30, LONG)),
                    loc(code(1), (21, 3, 10), (24, 12, 5, LONG)), datasets=(SHORT, LONG))
    ev = make_forecast_evidence(snapshot, source_type="snapshot")
    assert ev["snapshot_at"] == WT.SNAP_AT[1].isoformat()            # 08:30 is earlier than 09:00
    assert ev["version"] == f"{SHORT} 回應 SHA-256 {'a' * 64}；{LONG} 回應 SHA-256 {'b' * 64}"
    assert ev["coverage"] == "預報涵蓋 2026-11-22 00:00–2026-11-23 12:00；預報時段 3、12 小時一筆。"
    assert plan.validate_evidence(ev) == []


@pytest.mark.parametrize("source_type, field", [("live_api", "fetched_at"), ("snapshot", "snapshot_at"),
                                                ("simulated", None)])
def test_scope3_ev_forecast_by_source_type(source_type, field):
    snapshot = snap(three_hourly(code(0), [10] * 8))
    ev = make_forecast_evidence(snapshot, source_type=source_type, source="合成的模擬預報")
    assert plan.validate_evidence(ev) == []
    assert ev["source"] == "合成的模擬預報" and ev["simulated"] is (source_type == "simulated")
    for name in ("fetched_at", "snapshot_at", "built_at"):
        assert ev[name] == (WT.SNAP_AT[0].isoformat() if name == field else None)
    _, towns, _ = world([10])
    r3 = build_rule3_input(snapshot, towns, forecast_evidence=ev, area_evidence=area_evidence(towns))
    assert r3.evidence == ev and r3.evidence is not ev


@pytest.mark.parametrize("change", [
    {"coverage": "預報涵蓋 2026-11-22 00:00–2026-11-24 00:00；預報時段 3 小時一筆。"},
    {"snapshot_at": "2026-11-21T09:00:01+08:00"},
    {"version": "F-D0047-021 回應 SHA-256 " + "c" * 64},
    {"source_type": "local_derived", "snapshot_at": None, "built_at": "2026-11-21T09:00:00+08:00"},
    {"source_type": "live_api"},
    {"source": ""},
    {"evidence_id": "EV-AREA"},
    {"simulated": True},
    {"extra": 1},
])
def test_scope3_an_ev_forecast_that_is_not_this_snapshots_is_refused(change):
    snapshot = snap(three_hourly(code(0), [10] * 8))
    _, towns, _ = world([10])
    ev = dict(make_forecast_evidence(snapshot, source_type="snapshot"), **change)
    with pytest.raises(ValueError):
        build_rule3_input(snapshot, towns, forecast_evidence=ev, area_evidence=area_evidence(towns))
    with pytest.raises(TypeError):
        build_rule3_input(snapshot, towns, forecast_evidence=[ev], area_evidence=area_evidence(towns))


def test_scope3_make_forecast_evidence_refuses_wrong_arguments():
    snapshot = snap(three_hourly(code(0), [10] * 8))
    for bad in ("local_derived", "local_config", None):
        with pytest.raises(ValueError):
            make_forecast_evidence(snapshot, source_type=bad)
    with pytest.raises(ValueError):
        make_forecast_evidence(snapshot, source_type="snapshot", source="")
    with pytest.raises(TypeError):
        make_forecast_evidence({"level": "township"}, source_type="snapshot")


# ================================================================ AC(12), CL-WX-10: EV-AREA

@pytest.mark.parametrize("changes", [
    {"source_type": "live_api", "snapshot_at": None, "fetched_at": "2031-01-01T00:00:00+08:00"},
    {"source_type": "local_derived", "snapshot_at": None, "built_at": "2031-01-01T00:00:00+08:00"},
    {"source_type": "simulated", "snapshot_at": None, "simulated": True},
    {"source_type": "local_config", "snapshot_at": None},
])
def test_ac12_an_area_evidence_that_is_not_a_snapshot_is_refused(changes):
    snapshot, towns, _ = world([10])
    ev = area_evidence(towns, **changes)
    assert plan.validate_evidence(ev) == []          # a valid Evidence, refused for its source type
    with pytest.raises(ValueError, match="CL-WX-10"):
        build_rule3_input(snapshot, towns, forecast_evidence=make_forecast_evidence(snapshot, source_type="snapshot"),
                          area_evidence=ev)


@pytest.mark.parametrize("changes", [{"version": "d" * 64}, {"coverage": "合成的涵蓋範圍"},
                                     {"evidence_id": "EV-FORECAST"}, {"snapshot_at": None}])
def test_ac12_an_area_evidence_of_another_township_snapshot_or_text_is_refused(changes):
    snapshot, towns, _ = world([10])
    with pytest.raises(ValueError):
        build_rule3_input(snapshot, towns, forecast_evidence=make_forecast_evidence(snapshot, source_type="snapshot"),
                          area_evidence=area_evidence(towns, **changes))


def test_ac12_a_snapshot_area_evidence_is_kept_as_a_copy():
    snapshot, towns, _ = world([10])
    given = area_evidence(towns)
    r3 = build_rule3_input(snapshot, towns, forecast_evidence=make_forecast_evidence(snapshot, source_type="snapshot"),
                           area_evidence=given)
    assert r3.area_evidence == given and r3.area_evidence is not given
    for bad in (None, [given]):
        with pytest.raises(TypeError):
            build_rule3_input(snapshot, towns, forecast_evidence=make_forecast_evidence(snapshot, source_type="snapshot"),
                              area_evidence=bad)
    with pytest.raises(TypeError):
        build_rule3_input(snapshot, {"route_id": RID}, forecast_evidence={}, area_evidence=given)


# ================================================================ the two callables agree (scope (2))

def test_scope2_evaluate_and_weather_agree_and_give_new_plain_objects():
    snapshot, towns, ctx = world([10, 50, "OOC", None, 80, 20], trip="round_trip", k=3)
    r3 = provider(snapshot, towns)
    first, second = r3.weather(ctx), r3.weather(ctx)
    assert first == second and first is not second and first[0] is not second[0]
    assert type(first) is list and all(type(s) is dict for s in first)
    assert validate_weather_segments(first, 6) == []
    assert r3.evaluate(ctx) == r3.evaluate(ctx)
    outcome = judge_rule3([s["cum_length_m"] for s in ctx.route_segments], "round_trip",
                          [s["pop_class"] for s in first], 3)
    assert r3.evaluate(ctx)["result"] == outcome.result == "FAIL"
    assert [s["arrival_typ"] for s in first] == [r["eta_typ"] for r in ctx.eta_segments]
    first[0]["pop_pct"] = 99
    assert r3.weather(ctx)[0]["pop_pct"] == 10


def test_the_reprs_show_counts_only():
    snapshot, towns, _ = world([10, 20])
    r3 = provider(snapshot, towns)
    assert repr(r3) == "Rule3Input(has_evidence=True, has_weather=True, has_area_evidence=True)"
    assert repr(r3.evaluate.__self__) == "Rule3Provider(n_segments=2)"


# ================================================================ AC(6): end to end through evaluate_round

GRID_X = 1500.0      # the two synthetic townships meet 1500 m east of 0 deg N, 0 deg E
WEST, EAST = "99900301", "99900302"
TOWN_GRID = [(WEST, "合成西鄉", "99903", "合成縣丁", (-2000.0, -2000.0, GRID_X, 2000.0)),
             (EAST, "合成東鄉", "99903", "合成縣丁", (GRID_X, -2000.0, 5000.0, 2000.0))]


def town_areas():
    return WT.load_town_areas(WT.areas_bytes(TOWN_GRID))


def route_inputs(tmp_path, trip):
    tmp_path.mkdir(parents=True, exist_ok=True)
    resolved = pln3.routing_resolved(tmp_path, trip)
    prepared = pln3.prepared_of(resolved)
    segmented = segment_route(resolved.route, pln3.PACE[0]["category_scheme"])
    towns = map_segments(segmented, town_areas())
    route, segments, _ = prepared.records()
    assert matches(towns, route, segments)                         # DD-WX-7 holds for this route
    return prepared, towns


def day_snapshot(west, east, *, with_east=True):
    locations = [three_hourly(WEST, [west] * 8)]
    if with_east:
        locations.append(three_hourly(EAST, [east] * 8))
    return snap(*locations)


@pytest.mark.parametrize("trip", ["round_trip", "one_way"])
@pytest.mark.parametrize("east, with_east, result, code_", [
    (20, True, "PASS", "R3_NO_ALERT_IN_RANGE"),
    (80, True, "FAIL", "R3_ALERT_IN_RANGE"),
    (20, False, "UNKNOWN", "R3_AREA_UNMAPPED"),
])
def test_ac6_through_evaluate_round(tmp_path, trip, east, with_east, result, code_):
    prepared, towns = route_inputs(tmp_path, trip)
    snapshot = day_snapshot(10, east, with_east=with_east)
    r3 = provider(snapshot, towns)
    round_ = pln3.run(prepared, rule3=r3)
    assert round_.completed and round_.failure is None and round_.candidates
    n = prepared.n_segments
    for cand in round_.candidates:
        weather, rule = cand["weather"], cand["rule_results"][2]
        assert validate_weather_segments(weather, n) == []           # Schema, V-17 to V-20
        assert plan.validate_rule_result(rule) == []
        assert (rule["result"], rule["reason_code"]) == (result, code_)
        assert any(s["in_rule3_range"] for s in weather) and not all(s["in_rule3_range"] for s in weather)
        assert {s["evidence_id"] for s in weather} <= {"EV-FORECAST", None}
    assert any(s["pop_pct"] == 10 for s in round_.candidates[0]["weather"])   # the west township


def test_ac6_segment_towns_of_another_route_make_the_round_an_evaluation_failure(tmp_path):
    prepared, _ = route_inputs(tmp_path / "rt", "round_trip")
    _, towns = route_inputs(tmp_path / "ow", "one_way")
    r3 = provider(day_snapshot(10, 20), towns)
    round_ = pln3.run(prepared, rule3=r3)
    assert round_.candidates == [] and not round_.completed
    assert round_.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_RULES.format(time="06:00"))


def _plan_result(tmp_path, east=20):
    store = I.store_route(tmp_path / "store")
    route = get_route(eng.engine_request("round_trip"), store=store, client=ValhallaClient(eng.refusing_transport),
                      snapshot_mode=True)
    towns = map_segments(segment_route(route, I.the_pace().header["category_scheme"]), town_areas())
    snapshot = day_snapshot(10, east)
    r3 = provider(snapshot, towns)
    transport = I.ScriptedTransport(I.plain_reply(), I.explain_reply("計畫狀態：CONDITIONAL。"))
    outcome = start_plan(I.form(free_text=I.TEXT_PLAIN), I.context(transport, store=store, rule3=r3))
    assert type(outcome) is PlanOutcome
    return outcome.result, towns, snapshot


def test_ac6_the_plan_result_passes_with_the_product_provider(tmp_path):
    result, _, snapshot = _plan_result(tmp_path)
    assert plan.validate_plan_response(result) == []                   # V-5: EV-FORECAST and EV-AREA exist
    evidence = {e["evidence_id"]: e for e in result["evidence"]}
    assert evidence["EV-FORECAST"] == make_forecast_evidence(snapshot, source_type="snapshot")
    assert evidence["EV-AREA"]["source_type"] == "snapshot"
    assert result["candidates"]
    for cand in result["candidates"]:
        assert cand["weather"] and cand["rule_results"][2]["evidence_ids"] == ["EV-FORECAST", "EV-AREA"]


# ================================================================ AC(8): no place in the outputs

def test_ac8_no_coordinate_township_or_county_in_the_outputs(tmp_path):
    result, towns, _ = _plan_result(tmp_path)
    I.assert_no_coordinates(result)
    text = json.dumps(result, ensure_ascii=False)
    for code_, name, ccode, cname, _ in TOWN_GRID:
        for secret in (code_, name, ccode, cname):
            assert secret not in text
    for cum, lat, lon in towns.segment_ends:
        for value in (lat, lon):
            if abs(value) > 1e-6:          # the start at 0 deg N, 0 deg E is written as 0.0
                assert repr(value) not in text and f"{value:.6f}" not in text
    for polygon in WT.square(*TOWN_GRID[1][4]):
        for lon, lat in polygon:
            assert repr(lon) not in text and repr(lat) not in text


def test_ac8_error_messages_hold_no_route_or_place():
    snapshot, towns, ctx = world([10] * 3)
    r3 = provider(snapshot, towns)
    other = context_of(towns_of(area(0), area(1), area(2), route_id="RS-1111111111"), 3,
                       route={"route_id": "RS-1111111111", "n_segments": 3})
    with pytest.raises(ValueError) as error:
        r3.evaluate(other)
    for secret in ("RS-", code(0), "0.0001", "0.0003"):
        assert secret not in str(error.value)


# ================================================================ imports, R-S9, wording

def _imports(path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            out.append("." * node.level + (node.module or ""))
        elif isinstance(node, ast.Import):
            out.extend(a.name for a in node.names)
    return out


def test_the_provider_imports_no_llm_or_http_client():
    assert sorted(_imports(PROVIDER_PY)) == sorted([
        "__future__", "..plan.display", "..plan.tables", "..plan.texts", "..routes.towns",
        "..sources.forecast", "..validator", ".types", ".weather"])
    code_ = ("import json, sys\n"
             f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
             "import moto_copilot.planner.rule3_provider\n"
             "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code_], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert not [m for m in loaded if m.startswith("moto_copilot.planner.llm") or m == "anthropic"
                or m in ("http.client", "urllib.request", "moto_copilot.routing.http_transport",
                         "moto_copilot.sources.cwa")]


def test_r_s9_planner_llm_does_not_import_the_new_modules():
    for path in sorted(LLM_DIR.glob("*.py")):
        for name in _imports(path):
            assert "weather" not in name and "rule3_provider" not in name, (path.name, name)
    code_ = ("import json, sys\n"
             f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
             "import moto_copilot.planner.llm, moto_copilot.planner.llm.prompts\n"
             "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code_], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert "moto_copilot.planner.weather" not in loaded and "moto_copilot.planner.rule3_provider" not in loaded


def test_wording_of_the_module():
    assert con1._wording_violations(PROVIDER_PY.read_text(encoding="utf-8"), "") == []


def test_the_result_is_the_same_for_the_same_input():
    a = judged([10, 50, None, 80, 20], trip="round_trip", k=2)
    b = judged([10, 50, None, 80, 20], trip="round_trip", k=2)
    assert a[0] == b[0] and a[1] == b[1]


def test_plan_date_is_not_needed_but_the_context_type_is_checked():
    snapshot, towns, ctx = world([10])
    r3 = provider(snapshot, towns)
    other = context_of(towns, 1, plan_date=date(2031, 1, 1))
    assert r3.evaluate(other) == r3.evaluate(ctx)
