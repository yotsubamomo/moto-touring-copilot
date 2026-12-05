"""SPEC-VAL VAL-2 (Issue #31): the fuel tool (`sources.fuel`, FU-1 to FU-8), rule 2
(`validator.rule2`, R2-1) and the evidence E-8 and E-9.

Every value here is invented: synthetic route and checkpoint IDs (`RS-00000000a1` and so on), round
segment lengths, placeholder end coordinates near (0, 0) that are not a place, synthetic station
references (`SYN-ST-A`), a synthetic plan day (2026-11-21) and made-up opening hours. ETAs come
from `pace.compute_eta` with the synthetic pace table of tests/test_eta.py, except where a test says
it writes the ETA records by hand (to reach times with more than six fraction digits). Expected
values are worked out by hand from the Spec and written down before the call.
"""
from __future__ import annotations

import ast
import copy
import itertools
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

import test_eta
import test_plan_con1 as con1
import test_plan_con2 as con2
import test_validator_val1 as val1
from moto_copilot import plan, validator
from moto_copilot.contracts import validate_eta_output, validate_route_catalog
from moto_copilot.pace import compute_eta
from moto_copilot.plan.texts import TX_REASON
from moto_copilot.sources import FuelComputation, compute_fuel_plan
from moto_copilot.sources import fuel as fuel_module
from moto_copilot.validator import judge_rule2, plan_status

SOURCES_DIR = con1.SRC_DIR / "moto_copilot" / "sources"
VALIDATOR_DIR = con1.SRC_DIR / "moto_copilot" / "validator"

TZ8 = timezone(timedelta(hours=8))
COMPUTED = datetime(2026, 11, 18, 9, 0, tzinfo=TZ8)
SENTINEL = "SENTINEL7731"


def at(h: int, m: int, s: int = 0, us: int = 0) -> datetime:
    return datetime(2026, 11, 21, h, m, s, us, tzinfo=TZ8)


DEPART = at(8, 0)
ALL_DAY = [(at(0, 0), at(23, 59, 59))]

# ================================================================ synthetic route catalogs

OW, RT, ONE, AT0, SOLO = ("RS-00000000a1", "RS-00000000b2", "RS-00000000c3", "RS-00000000d4",
                          "RS-00000000e5")


def catalog(route_id: str, parts, checkpoints, trip_type: str = "one_way"):
    """A contract-2 route catalog of one route: (route, route_segments, checkpoints)."""
    segments, cum = [], 0.0
    for i, (category, length) in enumerate(parts):
        cum += length
        segments.append({"route_id": route_id, "seg_index": i, "length_m": length,
                         "cum_length_m": cum, "seg_category": category, "end_lat": 0.0,
                         "end_lon": 0.001 * (i + 1)})
    route = {"route_id": route_id, "name": "合成路線（測試）", "n_segments": len(parts),
             "total_length_m": cum, "source_trip_id": None, "route_source": "routing",
             "snapshot_id": "SN-" + route_id[3:], "trip_type": trip_type,
             "category_scheme": test_eta.SCHEME, "catalog_version": "catalog-test"}
    cps = [{"checkpoint_id": f"{route_id}-CP{n:02d}", "route_id": route_id, "kind": kind,
            "after_seg_count": count, "name": name, "station_ref": ref}
           for n, (kind, count, ref, name) in enumerate(checkpoints, start=1)]
    return route, segments, cps


def one_way():
    """S81: CP03 (station) and CP04 (waypoint) share boundary 2, the station numbered first; CP05
    is a station that the plans below leave unplanned."""
    return catalog(OW, [("C1", 12000.0), ("C2", 30000.0), ("C1", 18000.0), ("C3", 40000.0)], [
        ("start", 0, None, None),
        ("fuel_station", 1, "SYN-ST-A", "合成加油站甲"),
        ("fuel_station", 2, "SYN-ST-B", None),
        ("waypoint", 2, None, "合成途經點"),
        ("fuel_station", 3, "SYN-ST-C", "合成加油站丙"),
        ("end", 4, None, None),
    ])


def round_trip():
    """S21: SYN-ST-A lies on the outbound leg (CP02, boundary 1) and on the return leg (CP05,
    boundary 5); the turnaround is CP04 at boundary 3; CP03 is a waypoint."""
    return catalog(RT, [("C1", 20000.0), ("C2", 25000.0), ("C3", 15000.0), ("C3", 15000.0),
                        ("C2", 25000.0), ("C1", 20000.0)], [
        ("start", 0, None, None),
        ("fuel_station", 1, "SYN-ST-A", "合成加油站甲"),
        ("waypoint", 2, None, "合成途經點"),
        ("turnaround", 3, None, None),
        ("fuel_station", 5, "SYN-ST-A", "合成加油站甲"),
        ("end", 6, None, None),
    ], trip_type="round_trip")


def single_leg(length: float = 40800.0):
    return catalog(ONE, [("C1", length)], [("start", 0, None, None), ("end", 1, None, None)])


def station_at_start():
    return catalog(AT0, [("C1", 10000.0), ("C1", 20000.0)], [
        ("start", 0, None, None),
        ("fuel_station", 0, "SYN-ST-A", "合成加油站甲"),
        ("end", 2, None, None),
    ])


def solo():
    return catalog(SOLO, [("C1", 10000.0), ("C1", 10000.0)], [
        ("start", 0, None, None),
        ("fuel_station", 1, "SYN-ST-A", "合成加油站甲"),
        ("end", 2, None, None),
    ])


def cid(route_id: str, n: int) -> str:
    return f"{route_id}-CP{n:02d}"


def eta_for(cat, *, breaks=(), c3: bool = True, depart: datetime = DEPART,
            plan_id: str = "P0-20261121-0800"):
    """The contract-4 ETA of `cat` from pace.compute_eta (C3 has no pace when `c3` is False)."""
    route, segments, cps = cat
    header, categories = test_eta.pace_table(c3_speed=30.0 if c3 else None)
    return compute_eta(route, segments, cps, header, categories, plan_id=plan_id,
                       departure_time=depart, breaks=list(breaks), computed_at=COMPUTED)


def hours_for(*refs, intervals=ALL_DAY) -> dict:
    return {ref: list(intervals) for ref in refs}


def labels(cat) -> dict:
    return {c["checkpoint_id"]: plan.checkpoint_label(c["name"], c["kind"], c["checkpoint_id"])
            for c in cat[2]}


# ================================================================ E-8 helpers


def embed(fuel_plan: dict, route_id: str, rule2: dict | None = None) -> dict:
    """A synthetic PlanResult (tests/test_plan_con2.py) whose candidates carry `fuel_plan` (and
    `rule2` as rule 2's result, with the status recomputed by ST-1)."""
    r = con2.plan_result()
    ac = r["adopted_conditions"]
    ac.update(route_id=route_id, breaks=[], refuel_stops=[])
    r["route"]["route_id"] = route_id
    r["route"]["snapshot_id"] = "SN-" + route_id[3:]
    r["route"]["turnaround_checkpoint_id"] = cid(route_id, 4)
    for cand in r["candidates"]:
        cand["fuel_plan"] = copy.deepcopy(fuel_plan)
        if rule2 is not None:
            cand["rule_results"][1] = copy.deepcopy(rule2)
            cand["plan_status"] = plan_status(cand["rule_results"])
    return r


def e8(comp: FuelComputation, route_id: str) -> FuelComputation:
    """E-8: the FuelPlan passes plan.validate_plan_response inside a synthetic PlanResult."""
    assert plan.validate_plan_response(embed(comp.plan, route_id)) == []
    return comp


def fuel(cat, planned=(), *, eta=None, hours=None, tank=12.0, consumption=4.0, reserve=20.0,
         start=50.0, station_evidence="EV-STATION") -> FuelComputation:
    route, segments, cps = cat
    header, rows = eta if eta is not None else eta_for(cat)
    comp = compute_fuel_plan(
        route_segments=segments, checkpoints=cps, eta_header=header, eta_rows=rows,
        refuel_checkpoint_ids=list(planned), tank_capacity_l=tank,
        consumption_l_per_100km=consumption, reserve_pct=reserve, start_fuel_pct=start,
        station_hours=hours if hours is not None else hours_for("SYN-ST-A", "SYN-ST-B", "SYN-ST-C"),
        profile_evidence_id="EV-PROFILE", station_evidence_id=station_evidence)
    assert isinstance(comp, FuelComputation)
    return e8(comp, route["route_id"])


def r2(comp: FuelComputation, cat, detail: str | None = None) -> dict:
    """Rule 2 of `comp`; E-8: the RuleResult passes plan.validate_rule_result."""
    rr = judge_rule2(comp, eta_unknown_detail=detail, checkpoint_labels=labels(cat),
                     evidence_ids=["EV-ETA", "EV-PROFILE", "EV-STATION"])
    assert plan.validate_rule_result(rr) == []
    return rr


def ids(comp: FuelComputation) -> list[str]:
    return [c["checkpoint_id"] for c in comp.plan["checkpoints"]]


def row(comp: FuelComputation, checkpoint_id: str) -> dict:
    return next(c for c in comp.plan["checkpoints"] if c["checkpoint_id"] == checkpoint_id)


def arrival_at(eta, count: int) -> tuple[str, str]:
    header, rows = eta
    r = next(x for x in rows if x["seg_index"] == count - 1)
    return r["eta_typ"], r["eta_safe"]


def half_up(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


DETAIL = "高曲率（連續彎道）的路段配速資料還差 2 個路段"


# ================================================================ AC(1) the list (FU-1, FU-2; S81, S21)


def test_the_synthetic_catalogs_and_etas_conform_to_contracts_2_and_4():
    for cat in (one_way(), round_trip(), single_leg(), station_at_start(), solo()):
        route, segments, cps = cat
        assert validate_route_catalog([route], segments, cps) == []
        header, rows = eta_for(cat)
        assert header["status"] == "ok"
        pace = test_eta.pace_table()
        assert validate_eta_output([header], rows, [route], segments, cps, *pace) == []
    route, segments, cps = round_trip()
    header, rows = eta_for(round_trip(), c3=False)
    assert header["status"] == "unknown"
    assert validate_eta_output([header], rows, [route], segments, cps,
                               *test_eta.pace_table(c3_speed=None)) == []


def test_s81_one_way_lists_start_planned_stations_and_end_only():
    cat = one_way()
    eta = eta_for(cat)
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], eta=eta)
    assert ids(comp) == [cid(OW, 1), cid(OW, 2), cid(OW, 3), cid(OW, 6)]  # no waypoint, no CP05
    assert [c["kind"] for c in comp.plan["checkpoints"]] == ["start", "fuel_station", "fuel_station",
                                                             "end"]
    assert [c["refuel_planned"] for c in comp.plan["checkpoints"]] == [False, True, True, False]
    assert [c["station_status"] for c in comp.plan["checkpoints"]] == [
        "NOT_APPLICABLE", "OPEN", "OPEN", "NOT_APPLICABLE"]
    assert [c["station_evidence_id"] for c in comp.plan["checkpoints"]] == [
        None, "EV-STATION", "EV-STATION", None]
    start = comp.plan["checkpoints"][0]
    assert start["arrival_typ"] is None and start["arrival_safe"] is None  # FU-2
    for n, count in ((2, 1), (3, 2), (6, 4)):
        r = row(comp, cid(OW, n))
        assert (r["arrival_typ"], r["arrival_safe"]) == arrival_at(eta, count)


def test_unplanned_stations_and_waypoints_are_never_listed():
    comp = fuel(one_way(), [], start=100.0)
    assert ids(comp) == [cid(OW, 1), cid(OW, 6)]
    assert comp.closed == comp.hours_unknown == comp.below_reserve == ()


def test_s21_round_trip_lists_the_same_station_twice_with_different_ids():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], tank=10.0, consumption=5.0, start=40.0)
    assert ids(comp) == [cid(RT, 1), cid(RT, 2), cid(RT, 4), cid(RT, 5), cid(RT, 6)]
    kinds = {c["checkpoint_id"]: c["kind"] for c in comp.plan["checkpoints"]}
    assert kinds[cid(RT, 2)] == kinds[cid(RT, 5)] == "fuel_station"
    assert kinds[cid(RT, 4)] == "turnaround"
    refs = {c["checkpoint_id"]: c["station_ref"] for c in cat[2]}
    assert refs[cid(RT, 2)] == refs[cid(RT, 5)] == "SYN-ST-A"
    assert row(comp, cid(RT, 2))["arrival_typ"] != row(comp, cid(RT, 5))["arrival_typ"]
    # 4.0 L at the start; -1.0 to CP02 (3.0), refill 10; -2.0 to the turnaround (8.0); -2.0 to CP05
    # (6.0), refill 10; -1.0 to the end (9.0).
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [4.0, 3.0, 8.0, 6.0, 9.0]
    assert [c["fuel_on_arrival_pct"] for c in comp.plan["checkpoints"]] == [40.0, 30.0, 80.0, 60.0,
                                                                            90.0]
    assert r2(comp, cat)["reason_code"] == "R2_FUEL_OK"


def test_round_trip_lists_the_turnaround_without_planned_stations():
    comp = fuel(round_trip(), [], tank=10.0, consumption=5.0, start=100.0)
    assert ids(comp) == [cid(RT, 1), cid(RT, 4), cid(RT, 6)]
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [10.0, 7.0, 4.0]


def test_only_one_of_the_two_passes_of_a_station_planned():
    comp = fuel(round_trip(), [cid(RT, 5)], tank=10.0, consumption=5.0, start=100.0)
    assert ids(comp) == [cid(RT, 1), cid(RT, 4), cid(RT, 5), cid(RT, 6)]


def test_fu2_the_arrival_is_before_the_break_taken_there():
    cat = one_way()
    breaks = [{"after_checkpoint_id": cid(OW, 2), "duration_s": 600}]
    plain, with_break = eta_for(cat), eta_for(cat, breaks=breaks)
    a, b = fuel(cat, [cid(OW, 2), cid(OW, 3)], eta=plain), fuel(cat, [cid(OW, 2), cid(OW, 3)],
                                                               eta=with_break)
    assert row(a, cid(OW, 2))["arrival_typ"] == row(b, cid(OW, 2))["arrival_typ"]
    later = datetime.fromisoformat(row(b, cid(OW, 3))["arrival_typ"])
    assert later - datetime.fromisoformat(row(a, cid(OW, 3))["arrival_typ"]) == timedelta(seconds=600)


def test_travel_order_is_the_checkpoint_number_not_the_input_order():
    route, segments, cps = one_way()
    expected = fuel((route, segments, cps), [cid(OW, 2), cid(OW, 3)])
    eta = eta_for((route, segments, cps))
    for order in itertools.islice(itertools.permutations(range(len(cps))), 0, 720, 97):
        shuffled = (route, list(reversed(segments)), [cps[i] for i in order])
        got = fuel(shuffled, [cid(OW, 3), cid(OW, 2)], eta=eta)
        assert got == expected


# ================================================================ AC(2) FU-3, FU-4 by hand


def test_fu3_fu4_fuel_use_equals_the_hand_computation():
    lengths = [12345.6, 30000.4, 17654.3, 40001.7]
    cat = catalog(OW, [("C1", lengths[0]), ("C2", lengths[1]), ("C1", lengths[2]),
                       ("C3", lengths[3])], [
        ("start", 0, None, None), ("fuel_station", 1, "SYN-ST-A", None),
        ("fuel_station", 2, "SYN-ST-B", None), ("waypoint", 2, None, None),
        ("fuel_station", 3, "SYN-ST-C", None), ("end", 4, None, None)])
    tank, cons, reserve, start = 13.5, 3.7, 18.5, 61.3
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], tank=tank, consumption=cons, reserve=reserve,
                start=start, hours={"SYN-ST-A": ALL_DAY, "SYN-ST-B": []})  # B is CLOSED: no refill
    # Written by hand from FU-3 and FU-4:
    used = [d / 1000 * cons / 100 for d in (lengths[0], lengths[1], lengths[2] + lengths[3])]
    f0 = start / 100 * tank
    f1 = f0 - used[0]           # CP02, OPEN: refill to the tank
    f2 = tank - used[1]         # CP03, CLOSED: no refill
    f3 = f2 - used[2]           # end
    hand = [f0, f1, f2, f3]
    assert ids(comp) == [cid(OW, 1), cid(OW, 2), cid(OW, 3), cid(OW, 6)]
    assert [row(comp, c)["station_status"] for c in ids(comp)] == [
        "NOT_APPLICABLE", "OPEN", "CLOSED", "NOT_APPLICABLE"]
    assert comp.leg_distance_m[0] is None and comp.leg_fuel_l[0] is None
    assert comp.leg_distance_m[1:] == pytest.approx(
        [lengths[0], lengths[1], lengths[2] + lengths[3]], abs=1e-9)
    assert comp.leg_fuel_l[1:] == pytest.approx(used, abs=1e-9)
    assert comp.unrounded_fuel_l == pytest.approx(hand, abs=1e-9)
    assert comp.plan["reserve_l"] == pytest.approx(tank * reserve / 100, abs=1e-9)
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [half_up(v) for v in hand]
    assert [c["fuel_on_arrival_pct"] for c in comp.plan["checkpoints"]] == [
        half_up(v / tank * 100) for v in hand]
    assert all(type(c["fuel_on_arrival_pct"]) is float for c in comp.plan["checkpoints"])
    assert (comp.plan["tank_capacity_l"], comp.plan["consumption_l_per_100km"],
            comp.plan["reserve_pct"]) == (tank, cons, reserve)


def test_fu3_the_distance_is_the_catalog_polyline_between_listed_checkpoints():
    # Only the start and the end are listed: one leg over all four segments (100 km), not split by
    # the waypoint or the unplanned stations.
    comp = fuel(one_way(), [], tank=12.0, consumption=4.0, start=100.0)
    assert comp.leg_distance_m == (None, 100000.0)
    assert comp.leg_fuel_l == (None, 4.0)
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [12.0, 8.0]


def test_fu4_the_fuel_on_arrival_can_be_negative_and_is_not_clamped():
    comp = fuel(single_leg(100000.0), [], tank=12.0, consumption=20.0, start=50.0)  # 6 - 20
    assert comp.unrounded_fuel_l == (6.0, -14.0)
    assert row(comp, cid(ONE, 2))["fuel_on_arrival_l"] == -14.0
    assert comp.below_reserve == (cid(ONE, 2),)


# ================================================================ AC(3) opening hours (FU-4, FU-6; S9)


def _station_window(eta, count: int) -> tuple[datetime, datetime]:
    typ, safe = arrival_at(eta, count)
    return datetime.fromisoformat(typ), datetime.fromisoformat(safe)


@pytest.mark.parametrize("before, after, status", [
    (timedelta(hours=1), timedelta(hours=1), "OPEN"),
    (timedelta(0), timedelta(0), "OPEN"),                 # open = arrival_typ, close = arrival_safe
    (timedelta(0), timedelta(seconds=-1), "CLOSED"),      # arrival_safe 1 s after closing
    (timedelta(seconds=-1), timedelta(0), "CLOSED"),      # arrival_typ 1 s before opening
])
def test_window_inside_the_hours_is_open_and_refills_otherwise_closed(before, after, status):
    cat = solo()
    eta = eta_for(cat)
    typ, safe = _station_window(eta, 1)
    comp = fuel(cat, [cid(SOLO, 2)], eta=eta, hours={"SYN-ST-A": [(typ - before, safe + after)]},
                tank=12.0, consumption=4.0, start=50.0)
    assert row(comp, cid(SOLO, 2))["station_status"] == status
    # 6.0 L; -0.4 to the station (5.6); OPEN refills to 12.0, CLOSED keeps 5.6; -0.4 to the end.
    end = 11.6 if status == "OPEN" else 5.2
    assert comp.unrounded_fuel_l == pytest.approx([6.0, 5.6, end], abs=1e-12)
    assert comp.closed == ((cid(SOLO, 2),) if status == "CLOSED" else ())
    code = r2(comp, cat)["reason_code"]
    assert code == ("R2_FUEL_OK" if status == "OPEN" else "R2_STATION_CLOSED")


def test_a_window_split_over_two_intervals_is_closed():
    eta = eta_for(solo())
    typ, safe = _station_window(eta, 1)
    middle = typ + (safe - typ) / 2
    comp = fuel(solo(), [cid(SOLO, 2)], eta=eta,
                hours={"SYN-ST-A": [(typ - timedelta(hours=1), middle), (middle, safe + timedelta(hours=1))]})
    assert row(comp, cid(SOLO, 2))["station_status"] == "CLOSED"


def test_an_empty_interval_list_is_closed_all_day_with_evidence():
    comp = fuel(solo(), [cid(SOLO, 2)], hours={"SYN-ST-A": []})
    r = row(comp, cid(SOLO, 2))
    assert (r["station_status"], r["station_evidence_id"]) == ("CLOSED", "EV-STATION")
    assert comp.hours_unknown == ()


@pytest.mark.parametrize("hours", [{"SYN-ST-A": None}, {}, {"SYN-ST-OTHER": ALL_DAY}])
def test_s9_no_hours_is_unknown_and_every_later_fuel_value_is_null(hours):
    cat = one_way()
    hours = dict(hours, **{"SYN-ST-B": ALL_DAY})
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], hours=hours, tank=12.0, consumption=4.0, start=50.0)
    a, b, end = row(comp, cid(OW, 2)), row(comp, cid(OW, 3)), row(comp, cid(OW, 6))
    assert (a["station_status"], a["station_evidence_id"]) == ("UNKNOWN", None)
    assert a["fuel_on_arrival_l"] == 5.5 and a["fuel_on_arrival_pct"] == 46.0  # 6 - 0.48 = 5.52
    assert b["station_status"] == "OPEN"  # its status is known; its fuel is not
    for later in (b, end):
        assert later["fuel_on_arrival_l"] is None and later["fuel_on_arrival_pct"] is None
    assert comp.unrounded_fuel_l == pytest.approx([6.0, 5.52, None, None])
    assert comp.hours_unknown == (cid(OW, 2),) and comp.below_reserve == ()
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"], rr["reason_class"]) == (
        "UNKNOWN", "R2_STATION_HOURS_UNKNOWN", "NO_SOURCE")
    assert rr["reason"] == "合成加油站甲沒有營業時間的資料。"


def test_s9_v8_rejects_a_fuel_value_after_an_unknown_station():
    comp = fuel(one_way(), [cid(OW, 2)], hours={})
    bad = copy.deepcopy(comp.plan)
    bad["checkpoints"][-1]["fuel_on_arrival_l"] = 1.0
    assert any(m.startswith("V-8") for m in plan.validate_plan_response(embed(bad, OW)))


def test_unknown_station_without_a_name_is_labelled_with_its_id():
    cat = one_way()
    comp = fuel(cat, [cid(OW, 3)], hours={"SYN-ST-A": ALL_DAY})
    assert r2(comp, cat)["reason"] == f"加油站（{cid(OW, 3)}）沒有營業時間的資料。"


def test_eta_unknown_makes_every_planned_station_unknown_and_later_fuel_null():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], eta=eta_for(cat, c3=False), tank=10.0,
                consumption=5.0, start=40.0)
    assert comp.eta_unknown is True
    for c in comp.plan["checkpoints"]:
        assert c["arrival_typ"] is None and c["arrival_safe"] is None
    assert [c["station_status"] for c in comp.plan["checkpoints"]] == [
        "NOT_APPLICABLE", "UNKNOWN", "NOT_APPLICABLE", "UNKNOWN", "NOT_APPLICABLE"]
    # The hours are known, so the station evidence is still named (FU-7), but no station is OPEN.
    assert row(comp, cid(RT, 2))["station_evidence_id"] == "EV-STATION"
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [4.0, 3.0, None, None, None]
    assert comp.hours_unknown == () and comp.closed == ()
    rr = r2(comp, cat, DETAIL)
    assert (rr["reason_code"], rr["reason_class"]) == ("R2_ETA_UNKNOWN", "UPSTREAM_UNKNOWN")
    assert rr["reason"] == f"無法估計抵達時間：{DETAIL}。"


def test_eta_unknown_without_planned_stations_keeps_the_fuel_and_is_still_unknown():
    cat = round_trip()
    comp = fuel(cat, [], eta=eta_for(cat, c3=False), tank=10.0, consumption=5.0, start=100.0)
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [10.0, 7.0, 4.0]
    assert r2(comp, cat, DETAIL)["reason_code"] == "R2_ETA_UNKNOWN"  # never PASS without an ETA


def test_an_open_station_after_an_unknown_one_does_not_bring_the_fuel_back():
    comp = fuel(round_trip(), [cid(RT, 2), cid(RT, 5)], hours={"SYN-ST-A": None}, tank=10.0,
                consumption=5.0, start=40.0)
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [4.0, 3.0, None, None, None]
    assert comp.hours_unknown == (cid(RT, 2), cid(RT, 5))


def _hand_eta(typ: str, safe: str) -> tuple[dict, list[dict]]:
    """ETA records written by hand in the record shapes of contract 4 (the time strings carry more
    fraction digits than a datetime keeps; the numbers are placeholders, not a pace computation)."""
    header = {"plan_id": "P0-20261121-0800", "route_id": SOLO,
              "departure_time": "2026-11-21T08:00:00+08:00", "status": "ok", "unknown_reason": None,
              "margin_coeff": 0.15, "breaks": [], "pace_version": "user-03",
              "catalog_version": "catalog-test", "computed_at": "2026-11-18T09:00:00+08:00"}
    rows = [{"plan_id": "P0-20261121-0800", "seg_index": 0, "typ_seg_time_s": 600.0,
             "stop_allow_s": 30.0, "break_time_s": 0, "eta_typ": typ, "eta_safe": safe},
            {"plan_id": "P0-20261121-0800", "seg_index": 1, "typ_seg_time_s": 600.0,
             "stop_allow_s": 30.0, "break_time_s": 0, "eta_typ": "2026-11-21T08:21:00+08:00",
             "eta_safe": "2026-11-21T08:24:00+08:00"}]
    return header, rows


@pytest.mark.parametrize("typ, safe, status", [
    ("2026-11-21T08:10:00+08:00", "2026-11-21T08:11:30.0000000+08:00", "OPEN"),
    ("2026-11-21T08:10:00+08:00", "2026-11-21T08:11:30.0000001+08:00", "CLOSED"),
    ("2026-11-21T08:09:59.9999999+08:00", "2026-11-21T08:11:00+08:00", "CLOSED"),
    ("2026-11-21T08:10:00.000000000000+08:00", "2026-11-21T08:11:29.999999999+08:00", "OPEN"),
])
def test_station_window_is_compared_exactly_beyond_microseconds(typ, safe, status):
    comp = fuel(solo(), [cid(SOLO, 2)], eta=_hand_eta(typ, safe),
                hours={"SYN-ST-A": [(at(8, 10), at(8, 11, 30))]})
    r = row(comp, cid(SOLO, 2))
    assert r["station_status"] == status
    assert (r["arrival_typ"], r["arrival_safe"]) == (typ, safe)  # written as given, not cut


def test_opening_hours_in_another_timezone_are_the_same_instants():
    eta = eta_for(solo())
    typ, safe = _station_window(eta, 1)
    utc = timezone.utc
    comp = fuel(solo(), [cid(SOLO, 2)], eta=eta,
                hours={"SYN-ST-A": [(typ.astimezone(utc), safe.astimezone(utc))]})
    assert row(comp, cid(SOLO, 2))["station_status"] == "OPEN"
    comp = fuel(solo(), [cid(SOLO, 2)], eta=eta,
                hours={"SYN-ST-A": [(typ.astimezone(utc), (safe - timedelta(seconds=1)).astimezone(utc))]})
    assert row(comp, cid(SOLO, 2))["station_status"] == "CLOSED"


# ================================================================ AC(4) missing profile (FU-5); no full tank


@pytest.mark.parametrize("tank, consumption, missing, text", [
    (None, 4.0, ("tank_capacity_l",), "油箱容量"),
    (12.0, None, ("consumption_l_per_100km",), "平均油耗"),
    (None, None, ("tank_capacity_l", "consumption_l_per_100km"), "油箱容量與平均油耗"),
])
def test_fu5_a_missing_profile_value_gives_null_fuel_and_profile_incomplete(tank, consumption,
                                                                          missing, text):
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2)], tank=tank, consumption=consumption, start=0.0)
    assert comp.profile_missing == missing
    assert comp.plan["reserve_l"] is None
    assert (comp.plan["tank_capacity_l"], comp.plan["consumption_l_per_100km"]) == (tank, consumption)
    for c in comp.plan["checkpoints"]:
        assert c["fuel_on_arrival_l"] is None and c["fuel_on_arrival_pct"] is None
    assert comp.unrounded_fuel_l == (None, None, None)
    assert comp.below_reserve == ()
    assert row(comp, cid(OW, 2))["station_status"] == "OPEN"  # hours and ETA still checked
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"], rr["reason_class"]) == (
        "UNKNOWN", "R2_PROFILE_INCOMPLETE", "MISSING_INPUT")
    assert rr["reason"] == f"Rider Profile 缺少{text}。"
    assert rr["manual_check_guidance"] == plan.guidance(2, "MISSING_INPUT")


def test_no_full_tank_is_assumed_a_start_of_zero_starts_from_zero():
    cat = single_leg(10000.0)
    comp = fuel(cat, [], tank=12.0, consumption=4.0, start=0.0)
    assert comp.unrounded_fuel_l == pytest.approx([0.0, -0.4], abs=1e-12)
    assert [c["fuel_on_arrival_l"] for c in comp.plan["checkpoints"]] == [0.0, -0.4]
    assert [c["fuel_on_arrival_pct"] for c in comp.plan["checkpoints"]] == [0.0, -3.3]
    rr = r2(comp, cat)
    assert rr["reason_code"] == "R2_BELOW_RESERVE"
    assert rr["reason"] == "抵達終點時的剩餘油量 -0.4 公升，低於安全保留油量 2.4 公升。"


@pytest.mark.parametrize("start, liters", [(50.0, 6.0), (100, 12.0), (12.5, 1.5)])
def test_the_start_fuel_is_the_given_share_of_the_tank(start, liters):
    comp = fuel(single_leg(), [], tank=12.0, start=start)
    assert comp.plan["checkpoints"][0]["fuel_on_arrival_l"] == liters


def test_fu7_litres_and_percent_are_rounded_half_up_on_one_decimal():
    # 52.5 % of 10 L = 5.25 L: DF-6 half up gives 5.3 (half to even would give 5.2); the percent is
    # 52.5. 1 km at 25 L/100 km uses 0.25 L, so the end has 5.0 L (50.0 %).
    comp = fuel(single_leg(1000.0), [], tank=10.0, consumption=25.0, reserve=10.0, start=52.5)
    start, end = comp.plan["checkpoints"]
    assert (start["fuel_on_arrival_l"], start["fuel_on_arrival_pct"]) == (5.3, 52.5)
    assert (end["fuel_on_arrival_l"], end["fuel_on_arrival_pct"]) == (5.0, 50.0)
    comp = fuel(single_leg(1000.0), [], tank=10.0, consumption=27.5, reserve=10.0, start=0.0)
    assert comp.plan["checkpoints"][1]["fuel_on_arrival_l"] == -0.3  # -0.275 -> -0.3
    assert comp.plan["checkpoints"][1]["fuel_on_arrival_pct"] == -2.8  # -2.75 -> -2.8


def test_the_reserve_is_the_given_share_of_the_tank():
    assert fuel(single_leg(), [], tank=15.0, reserve=10).plan["reserve_l"] == 1.5


# ================================================================ AC(5) R2-1 (5.2; SD-11)


def computation(rows, *, below=(), closed=(), hours_unknown=(), eta_unknown=False, missing=(),
                reserve_l=2.4) -> FuelComputation:
    """A FuelComputation made by hand, for R2-1 orders that compute_fuel_plan cannot produce (a
    CLOSED station together with an unknown ETA)."""
    plan_dict = {"reserve_pct": 20.0, "reserve_l": reserve_l, "tank_capacity_l": 12.0,
                 "consumption_l_per_100km": 4.0, "profile_evidence_id": "EV-PROFILE",
                 "checkpoints": rows}
    n = len(rows)
    return FuelComputation(plan_dict, tuple(below), tuple(closed), tuple(hours_unknown),
                           eta_unknown, tuple(missing), (None,) * n, (None,) * n, (None,) * n)


def fcp(n: int, kind: str, status: str = "NOT_APPLICABLE", liters=6.0, arrival=True) -> dict:
    t = (lambda hm: f"2026-11-21T{hm}:00+08:00")
    return {"checkpoint_id": cid(SOLO, n), "kind": kind,
            "arrival_typ": t("08:10") if arrival and kind != "start" else None,
            "arrival_safe": t("08:12") if arrival and kind != "start" else None,
            "fuel_on_arrival_pct": None if liters is None else liters / 12 * 100,
            "fuel_on_arrival_l": liters, "refuel_planned": kind == "fuel_station",
            "station_status": status, "station_evidence_id": None}


def test_r2_fuel_ok_with_planned_stations():
    cat = one_way()
    rr = r2(fuel(cat, [cid(OW, 2), cid(OW, 3)]), cat)
    assert (rr["result"], rr["reason_code"], rr["reason_class"], rr["manual_check_guidance"]) == (
        "PASS", "R2_FUEL_OK", None, None)
    assert rr["reason"] == ("每個檢查點的剩餘油量都不低於安全保留油量 2.4 公升，"
                            "計畫加油站的抵達時段都在營業時間內。")
    assert rr["evidence_ids"] == ["EV-ETA", "EV-PROFILE", "EV-STATION"]


def test_r2_fuel_ok_without_planned_stations_leaves_the_station_clause_out():
    cat = one_way()
    rr = r2(fuel(cat, [], start=100.0), cat)
    assert rr["reason_code"] == "R2_FUEL_OK"
    assert rr["reason"] == "每個檢查點的剩餘油量都不低於安全保留油量 2.4 公升。"


def test_r2_below_reserve_names_the_first_checkpoint_below():
    cat = round_trip()
    # 2.0 L at the start, reserve 2.0 L; both passes of SYN-ST-A are CLOSED (no refill): -1.0 to
    # CP02 (1.0), -2.0 to the turnaround (-1.0), -2.0 to CP05 (-3.0), -1.0 to the end (-4.0).
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], tank=10.0, consumption=5.0, start=20.0,
                hours={"SYN-ST-A": []})
    assert comp.unrounded_fuel_l == (2.0, 1.0, -1.0, -3.0, -4.0)
    assert comp.below_reserve == (cid(RT, 2), cid(RT, 4), cid(RT, 5), cid(RT, 6))
    assert comp.closed == (cid(RT, 2), cid(RT, 5))
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_BELOW_RESERVE")
    assert rr["reason"] == "抵達合成加油站甲時的剩餘油量 1.0 公升，低於安全保留油量 2.0 公升。"


def test_r2_station_closed_names_the_first_closed_station_and_its_window():
    cat = round_trip()
    eta = eta_for(cat)
    typ, safe = _station_window(eta, 1)
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], eta=eta, tank=10.0, consumption=5.0, start=100.0,
                hours={"SYN-ST-A": [(at(0, 0), typ)]})  # closes as CP02 is reached: both CLOSED
    assert comp.closed == (cid(RT, 2), cid(RT, 5)) and comp.below_reserve == ()
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_STATION_CLOSED")
    first = row(comp, cid(RT, 2))
    assert rr["reason"] == (f"抵達合成加油站甲的時段 {plan.fmt_time(first['arrival_typ'])}–"
                            f"{plan.fmt_time(first['arrival_safe'])} 有部分不在營業時間內。")


def test_r2_below_reserve_and_another_station_without_hours_is_fail():
    cat = one_way()
    # 1.2 L at the start (10 %), reserve 2.4 L: CP02 is reached with 0.72 L (below), CP03 has no hours.
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], start=10.0, hours={"SYN-ST-A": ALL_DAY})
    assert comp.below_reserve == (cid(OW, 2),) and comp.hours_unknown == (cid(OW, 3),)
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_BELOW_RESERVE")


def test_r2_below_reserve_comes_before_closed():
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], start=10.0,
                hours={"SYN-ST-A": ALL_DAY, "SYN-ST-B": []})
    assert comp.below_reserve and comp.closed
    assert r2(comp, cat)["reason_code"] == "R2_BELOW_RESERVE"


def test_r2_closed_and_eta_unknown_together_is_fail():
    comp = computation([fcp(1, "start", arrival=False), fcp(2, "fuel_station", "CLOSED"),
                        fcp(3, "end")], closed=[cid(SOLO, 2)], eta_unknown=True)
    rr = r2(comp, solo(), DETAIL)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_STATION_CLOSED")


def test_r2_below_reserve_and_eta_unknown_together_is_fail():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2)], eta=eta_for(cat, c3=False), tank=10.0, consumption=5.0,
                start=20.0)
    assert comp.eta_unknown and comp.below_reserve == (cid(RT, 2),)
    assert r2(comp, cat, DETAIL)["reason_code"] == "R2_BELOW_RESERVE"


def test_r2_eta_unknown_and_missing_profile_together_is_eta_unknown():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2)], eta=eta_for(cat, c3=False), tank=None)
    assert comp.eta_unknown and comp.profile_missing == ("tank_capacity_l",)
    rr = r2(comp, cat, DETAIL)
    assert (rr["reason_code"], rr["reason_class"]) == ("R2_ETA_UNKNOWN", "UPSTREAM_UNKNOWN")


def test_r2_eta_unknown_and_station_hours_unknown_together_is_eta_unknown():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2)], eta=eta_for(cat, c3=False), hours={})
    assert comp.eta_unknown and comp.hours_unknown == (cid(RT, 2),)
    assert r2(comp, cat, DETAIL)["reason_code"] == "R2_ETA_UNKNOWN"


def test_r2_missing_profile_comes_before_hours_unknown():
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2)], consumption=None, hours={})
    assert comp.profile_missing and comp.hours_unknown
    assert r2(comp, cat)["reason_code"] == "R2_PROFILE_INCOMPLETE"


def test_r2_hours_unknown_names_the_first_station_without_hours():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], hours={}, tank=10.0, consumption=5.0, start=100.0)
    assert comp.hours_unknown == (cid(RT, 2), cid(RT, 5))
    assert r2(comp, cat)["reason"] == "合成加油站甲沒有營業時間的資料。"


def test_r2_every_result_is_reachable_and_valid():
    seen = set()
    cat = one_way()
    rt = round_trip()
    seen.add(r2(fuel(cat, [cid(OW, 2)]), cat)["reason_code"])
    seen.add(r2(fuel(cat, [cid(OW, 2)], start=10.0), cat)["reason_code"])
    seen.add(r2(fuel(cat, [cid(OW, 2)], hours={"SYN-ST-A": []}, start=100.0), cat)["reason_code"])
    seen.add(r2(fuel(cat, [cid(OW, 2)], hours={}), cat)["reason_code"])
    seen.add(r2(fuel(cat, [cid(OW, 2)], tank=None), cat)["reason_code"])
    seen.add(r2(fuel(rt, [], eta=eta_for(rt, c3=False), start=100.0), rt, DETAIL)["reason_code"])
    assert seen == {code for code, e in plan.REASON_CODES.items() if e.rule_id == 2}


# ================================================================ AC(6) unrounded comparison


def test_3_96_litres_against_a_4_0_reserve_is_fail_although_both_show_4_0():
    cat = single_leg(40800.0)
    # 30 % of 20 L = 6.0 L; 40.8 km x 5 L/100 km = 2.04 L; 3.96 L on arrival; reserve 20 % = 4.0 L.
    comp = fuel(cat, [], tank=20.0, consumption=5.0, reserve=20.0, start=30.0)
    end = row(comp, cid(ONE, 2))
    assert end["fuel_on_arrival_l"] == 4.0 and comp.plan["reserve_l"] == 4.0  # equal when rounded
    assert comp.unrounded_fuel_l[1] == pytest.approx(3.96, abs=1e-12)
    assert comp.below_reserve == (cid(ONE, 2),)
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_BELOW_RESERVE")
    assert rr["reason"] == "抵達終點時的剩餘油量 4.0 公升，低於安全保留油量 4.0 公升。"


def test_exactly_the_reserve_is_not_below_it():
    cat = single_leg(40000.0)  # 6.0 - 2.0 = 4.0 L, reserve 4.0 L: not below
    comp = fuel(cat, [], tank=20.0, consumption=5.0, reserve=20.0, start=30.0)
    assert comp.below_reserve == ()
    assert r2(comp, cat)["reason_code"] == "R2_FUEL_OK"


def test_the_comparison_is_exact_not_in_floating_point():
    # 6 % of 12 L = 0.72 L; three legs of 1000 m at 4 L/100 km (0.04 L each, two CLOSED stations
    # in between, so no refill) leave 0.60 L, exactly the reserve of 5 % of 12 L: not below. The
    # same steps in plain floats end at 0.5999999999999999, below 0.6.
    cat = catalog(ONE, [("C1", 1000.0)] * 3, [
        ("start", 0, None, None), ("fuel_station", 1, "SYN-ST-A", None),
        ("fuel_station", 2, "SYN-ST-B", None), ("end", 3, None, None)])
    comp = fuel(cat, [cid(ONE, 2), cid(ONE, 3)], tank=12, consumption=4, reserve=5, start=6,
                hours={"SYN-ST-A": [], "SYN-ST-B": []})
    naive = 6 / 100 * 12
    for _ in range(3):
        naive -= 1000.0 / 1000 * 4 / 100
    assert naive < 12 * 5 / 100
    assert comp.below_reserve == ()
    assert comp.unrounded_fuel_l[-1] == 0.6 == comp.plan["reserve_l"]


def test_the_start_is_never_compared_with_the_reserve():
    cat = single_leg(1.0)
    comp = fuel(cat, [], tank=20.0, consumption=5.0, reserve=20.0, start=19.0)  # 3.8 L < 4.0 L
    assert comp.below_reserve == (cid(ONE, 2),)  # only the end, which is also below
    comp = fuel(station_at_start(), [cid(AT0, 2)], tank=20.0, consumption=5.0, reserve=20.0,
                start=100.0)
    assert comp.below_reserve == ()


# ================================================================ AC(7) a planned station at the start


def test_a_planned_station_at_the_start_with_a_low_start_fuel_is_fail():
    cat = station_at_start()
    eta = eta_for(cat)
    comp = fuel(cat, [cid(AT0, 2)], eta=eta, tank=12.0, consumption=4.0, reserve=20.0, start=10.0)
    station = row(comp, cid(AT0, 2))
    # Reached with the starting fuel (1.2 L < 2.4 L), at the departure time, before any refill.
    assert station["fuel_on_arrival_l"] == 1.2
    assert station["arrival_typ"] == station["arrival_safe"] == eta[0]["departure_time"]
    assert station["station_status"] == "OPEN"
    assert comp.below_reserve == (cid(AT0, 2),)
    rr = r2(comp, cat)
    assert (rr["result"], rr["reason_code"]) == ("FAIL", "R2_BELOW_RESERVE")
    assert row(comp, cid(AT0, 3))["fuel_on_arrival_l"] == 10.8  # refilled, then 30 km


# ================================================================ AC(8) refuel_checkpoint_ids


@pytest.mark.parametrize("planned", [
    [cid(OW, 1)], [cid(OW, 4)], [cid(OW, 6)],              # start, waypoint, end
    [cid(RT, 2)],                                          # a station of another route
    [cid(OW, 99)], [cid(OW, 2), cid(OW, 2)], [SENTINEL],
])
def test_refuel_ids_must_be_fuel_stations_of_this_route(planned):
    with pytest.raises(ValueError):
        fuel(one_way(), planned)


def test_the_turnaround_is_not_a_station():
    with pytest.raises(ValueError):
        fuel(round_trip(), [cid(RT, 4)])


@pytest.mark.parametrize("planned", [cid(OW, 2), {cid(OW, 2)}, [7731], None])
def test_refuel_ids_must_be_a_list_of_str(planned):
    route, segments, cps = one_way()
    header, rows = eta_for(one_way())
    with pytest.raises(TypeError):
        compute_fuel_plan(route_segments=segments, checkpoints=cps, eta_header=header,
                          eta_rows=rows, refuel_checkpoint_ids=planned, tank_capacity_l=12.0,
                          consumption_l_per_100km=4.0, reserve_pct=20.0, start_fuel_pct=50.0,
                          station_hours={}, profile_evidence_id="EV-PROFILE",
                          station_evidence_id="EV-STATION")


# ================================================================ FU-8 and malformed input


def call(cat=None, eta=None, **overrides):
    cat = cat or one_way()
    route, segments, cps = cat
    header, rows = eta if eta is not None else eta_for(cat)
    kwargs = dict(route_segments=segments, checkpoints=cps, eta_header=header, eta_rows=rows,
                  refuel_checkpoint_ids=[cid(route["route_id"], 2)], tank_capacity_l=12.0,
                  consumption_l_per_100km=4.0, reserve_pct=20.0, start_fuel_pct=50.0,
                  station_hours=hours_for("SYN-ST-A", "SYN-ST-B"), profile_evidence_id="EV-PROFILE",
                  station_evidence_id="EV-STATION")
    kwargs.update(overrides)
    return compute_fuel_plan(**kwargs)


@pytest.mark.parametrize("overrides, error", [
    ({"reserve_pct": 0}, ValueError), ({"reserve_pct": 100}, ValueError),
    ({"reserve_pct": -1.0}, ValueError), ({"reserve_pct": None}, TypeError),
    ({"reserve_pct": True}, TypeError), ({"reserve_pct": "20"}, TypeError),
    ({"reserve_pct": float("nan")}, ValueError), ({"reserve_pct": float("inf")}, ValueError),
    ({"start_fuel_pct": -0.1}, ValueError), ({"start_fuel_pct": 100.1}, ValueError),
    ({"start_fuel_pct": None}, TypeError), ({"start_fuel_pct": False}, TypeError),
    ({"tank_capacity_l": 0}, ValueError), ({"tank_capacity_l": -12.0}, ValueError),
    ({"tank_capacity_l": True}, TypeError), ({"tank_capacity_l": float("inf")}, ValueError),
    ({"consumption_l_per_100km": 0.0}, ValueError), ({"consumption_l_per_100km": "4"}, TypeError),
    ({"profile_evidence_id": None}, ValueError), ({"profile_evidence_id": "EV-profile"}, ValueError),
    ({"station_evidence_id": "STATION"}, ValueError),
    ({"station_evidence_id": None}, ValueError),            # a planned station has hours
    ({"station_hours": None}, TypeError), ({"station_hours": [("SYN-ST-A", ALL_DAY)]}, TypeError),
    ({"station_hours": {"SYN-ST-A": ALL_DAY[0]}}, TypeError),
    ({"station_hours": {"SYN-ST-A": [(at(9, 0),)]}}, ValueError),
    ({"station_hours": {"SYN-ST-A": [(at(9, 0), at(9, 0))]}}, ValueError),
    ({"station_hours": {"SYN-ST-A": [(at(10, 0), at(9, 0))]}}, ValueError),
    ({"station_hours": {"SYN-ST-A": [(datetime(2026, 11, 21, 6), at(9, 0))]}}, ValueError),
    ({"station_hours": {"SYN-ST-A": [("2026-11-21T06:00:00+08:00", at(9, 0))]}}, TypeError),
    ({"station_hours": {7731: ALL_DAY}}, TypeError), ({"station_hours": {"": ALL_DAY}}, TypeError),
    ({"eta_rows": "rows"}, TypeError), ({"eta_header": None}, TypeError),
    ({"route_segments": []}, ValueError), ({"checkpoints": {}}, TypeError),
])
def test_fu8_and_malformed_arguments_are_errors(overrides, error):
    with pytest.raises(error):
        call(**overrides)


def test_station_evidence_may_be_none_when_no_planned_station_has_hours():
    comp = call(station_evidence_id=None, station_hours={})
    assert row(comp, cid(OW, 2))["station_evidence_id"] is None
    assert call(station_evidence_id=None, refuel_checkpoint_ids=[]).plan["checkpoints"][0][
        "station_evidence_id"] is None


def _mutated(cat, change):
    route, segments, cps = copy.deepcopy(cat)
    change(segments, cps)
    return route, segments, cps


@pytest.mark.parametrize("change, error", [
    (lambda s, c: s[1].update(seg_index=1.0), TypeError),
    (lambda s, c: s[1].update(seg_index=True), TypeError),
    (lambda s, c: s[1].update(seg_index=5), ValueError),                # a gap
    (lambda s, c: s.append(dict(s[0])), ValueError),                    # repeated seg_index
    (lambda s, c: s[0].update(length_m=0.0), ValueError),
    (lambda s, c: s[0].update(length_m=True), TypeError),
    (lambda s, c: s[0].update(length_m=float("nan")), ValueError),
    (lambda s, c: s[0].update(route_id=RT), ValueError),                # two routes
    (lambda s, c: s[0].pop("length_m"), ValueError),
    (lambda s, c: c[1].update(after_seg_count=1.0), TypeError),
    (lambda s, c: c[1].update(after_seg_count=True), TypeError),
    (lambda s, c: c[1].update(after_seg_count=9), ValueError),
    (lambda s, c: c[2].update(after_seg_count=0), ValueError),          # goes back in travel order
    (lambda s, c: c[0].update(kind="waypoint"), ValueError),            # no start
    (lambda s, c: c[5].update(after_seg_count=3), ValueError),          # end not at n
    (lambda s, c: c.append(dict(c[5], checkpoint_id=cid(OW, 7))), ValueError),   # two ends
    (lambda s, c: c[1].update(station_ref=None), TypeError),            # station without ref
    (lambda s, c: c[3].update(station_ref="SYN-ST-X"), ValueError),     # waypoint with ref
    (lambda s, c: c[1].update(kind="depot"), ValueError),
    (lambda s, c: c[1].update(checkpoint_id=cid(RT, 2)), ValueError),   # another route's ID
    (lambda s, c: c[1].update(checkpoint_id=cid(OW, 1)), ValueError),   # repeated ID
    (lambda s, c: c[1].update(checkpoint_id=f"{OW}-CP001"), ValueError),  # repeated number
    (lambda s, c: c[1].update(route_id=RT), ValueError),
    (lambda s, c: c[1].pop("station_ref"), ValueError),
    (lambda s, c: c.__setitem__(1, [1, 2]), TypeError),
])
def test_malformed_catalogs_are_errors(change, error):
    cat = _mutated(one_way(), change)
    with pytest.raises(error):
        call(cat=cat, eta=eta_for(one_way()))


def test_a_turnaround_at_an_end_of_the_route_is_an_error():
    cat = _mutated(round_trip(), lambda s, c: c[3].update(after_seg_count=6))
    with pytest.raises(ValueError):
        call(cat=cat, eta=eta_for(round_trip()))


def _eta_change(change):
    header, rows = copy.deepcopy(eta_for(one_way()))
    change(header, rows)
    return header, rows


@pytest.mark.parametrize("change, error", [
    (lambda h, r: h.update(route_id=RT), ValueError),
    (lambda h, r: h.update(status="partial"), ValueError),
    (lambda h, r: h.update(departure_time="2026-11-21T08:00:00Z"), ValueError),
    (lambda h, r: h.update(departure_time="2026-02-30T08:00:00+08:00"), ValueError),
    (lambda h, r: h.update(plan_id=""), TypeError),
    (lambda h, r: h.pop("status"), ValueError),
    (lambda h, r: r.pop(0), ValueError),                                       # CP02's row missing
    (lambda h, r: r.append(dict(r[0])), ValueError),                           # CP02's row twice
    (lambda h, r: r[0].update(plan_id="P-other"), ValueError),
    (lambda h, r: r[0].update(seg_index=0.0), TypeError),
    (lambda h, r: r[2].update(seg_index=True), TypeError),
    (lambda h, r: r[0].update(eta_typ=None), ValueError),
    (lambda h, r: r[0].update(eta_safe="2026-11-21 08:30:00+08:00"), ValueError),
    (lambda h, r: r[0].update(eta_typ=r[0]["eta_safe"], eta_safe=r[0]["eta_typ"]), ValueError),
    (lambda h, r: r[1].pop("eta_typ"), ValueError),
    (lambda h, r: r.append("row"), TypeError),
])
def test_malformed_etas_are_errors(change, error):
    with pytest.raises(error):
        call(eta=_eta_change(change))


def test_an_unknown_eta_reads_no_row_times():
    cat = round_trip()
    header, rows = eta_for(cat, c3=False)
    assert all(r["eta_typ"] is None for r in rows)
    comp = call(cat=cat, eta=(header, rows), refuel_checkpoint_ids=[cid(RT, 2)])
    assert comp.eta_unknown is True


def test_inputs_are_not_changed_and_outputs_are_new():
    cat = one_way()
    eta = eta_for(cat)
    hours = hours_for("SYN-ST-A", "SYN-ST-B")
    planned = [cid(OW, 3), cid(OW, 2)]
    before = copy.deepcopy((cat, eta, hours, planned))
    a = fuel(cat, planned, eta=eta, hours=hours)
    b = fuel(cat, planned, eta=eta, hours=hours)
    assert (cat, eta, hours, planned) == before
    assert a == b and a.plan is not b.plan and a.plan["checkpoints"][0] is not b.plan["checkpoints"][0]
    a.plan["checkpoints"].clear()
    assert b.plan["checkpoints"]


def test_values_too_large_to_write_are_a_fixed_error():
    cat = single_leg(1e300)
    with pytest.raises(ValueError) as info:
        call(cat=cat, eta=eta_for(single_leg()), refuel_checkpoint_ids=[])
    assert info.value.__cause__ is None and info.value.__context__ is None


# ================================================================ judge_rule2 input checks


GOOD_ROWS = [fcp(1, "start", arrival=False), fcp(2, "fuel_station", "OPEN"), fcp(3, "end")]
SOLO_LABELS = labels(solo())


def j(comp, detail=None, lab=None, evidence=("EV-ETA",)):
    return judge_rule2(comp, eta_unknown_detail=detail,
                       checkpoint_labels=SOLO_LABELS if lab is None else lab,
                       evidence_ids=list(evidence))


def test_a_hand_made_computation_that_holds_together_is_judged():
    assert j(computation(copy.deepcopy(GOOD_ROWS)))["reason_code"] == "R2_FUEL_OK"


@pytest.mark.parametrize("make, error", [
    (lambda: None, TypeError),
    (lambda: {"plan": {}}, TypeError),
    (lambda: computation(GOOD_ROWS)._replace(plan=[]), TypeError),
    (lambda: computation(GOOD_ROWS)._replace(eta_unknown=1), TypeError),
    (lambda: computation(GOOD_ROWS)._replace(below_reserve=cid(SOLO, 3)), TypeError),
    (lambda: computation(GOOD_ROWS, below=[cid(SOLO, 1)]), ValueError),     # the start
    (lambda: computation(GOOD_ROWS, below=[cid(SOLO, 9)]), ValueError),
    (lambda: computation(GOOD_ROWS, below=[cid(SOLO, 3), cid(SOLO, 3)]), ValueError),
    (lambda: computation(GOOD_ROWS, closed=[cid(SOLO, 2)]), ValueError),     # not CLOSED
    (lambda: computation(GOOD_ROWS, hours_unknown=[cid(SOLO, 2)]), ValueError),
    (lambda: computation([GOOD_ROWS[0], fcp(2, "fuel_station", "CLOSED"), GOOD_ROWS[2]]),
     ValueError),                                                             # CLOSED not listed
    (lambda: computation([GOOD_ROWS[0], fcp(2, "fuel_station", "UNKNOWN"), GOOD_ROWS[2]]),
     ValueError),                                                             # UNKNOWN unexplained
    (lambda: computation([GOOD_ROWS[0], fcp(2, "fuel_station", "CLOSED", arrival=False),
                          GOOD_ROWS[2]], closed=[cid(SOLO, 2)]), ValueError),
    (lambda: computation(GOOD_ROWS, missing=["tank_capacity_l"]), ValueError),   # reserve not null
    (lambda: computation(GOOD_ROWS, missing=["consumption_l_per_100km", "tank_capacity_l"],
                         reserve_l=None), ValueError),
    (lambda: computation(GOOD_ROWS, missing=["fuel"], reserve_l=None), ValueError),
    (lambda: computation(GOOD_ROWS, reserve_l=None), ValueError),
    (lambda: computation(GOOD_ROWS, reserve_l=float("nan")), ValueError),
    (lambda: computation(GOOD_ROWS, reserve_l=True), ValueError),
    (lambda: computation([GOOD_ROWS[0], GOOD_ROWS[0]]), ValueError),
    (lambda: computation([{"checkpoint_id": cid(SOLO, 1)}]), TypeError),
])
def test_a_computation_that_does_not_hold_together_is_an_error(make, error):
    with pytest.raises(error):
        j(make())


@pytest.mark.parametrize("kwargs, error", [
    ({"detail": DETAIL}, ValueError),                     # ETA known but a detail given
    ({"lab": []}, TypeError),
    ({"evidence": ("EV-ETA", "EV-ETA")}, ValueError),
])
def test_judge_rule2_argument_errors(kwargs, error):
    with pytest.raises(error):
        j(computation(copy.deepcopy(GOOD_ROWS)), **kwargs)


@pytest.mark.parametrize("detail", [None, "", 7731])
def test_eta_unknown_needs_a_detail(detail):
    with pytest.raises(ValueError):
        j(computation(copy.deepcopy(GOOD_ROWS), eta_unknown=True), detail=detail)


def test_the_label_of_the_named_checkpoint_is_required():
    comp = computation([GOOD_ROWS[0], fcp(2, "fuel_station", "UNKNOWN"), GOOD_ROWS[2]],
                       hours_unknown=[cid(SOLO, 2)])
    with pytest.raises(ValueError):
        j(comp, lab={cid(SOLO, 3): "終點"})
    with pytest.raises(ValueError):
        j(comp, lab={cid(SOLO, 2): ""})


def test_judge_rule2_does_not_change_the_computation():
    comp = computation(copy.deepcopy(GOOD_ROWS), below=[cid(SOLO, 3)])
    before = copy.deepcopy(comp)
    rr = j(comp)
    assert rr["reason_code"] == "R2_BELOW_RESERVE" and comp == before


def test_rule2_reads_the_lists_not_the_rounded_numbers():
    # The FuelPlan shows 4.0 against 4.0, but the unrounded list says below: FAIL.
    rows = [fcp(1, "start", arrival=False, liters=6.0), fcp(2, "end", liters=4.0)]
    comp = computation(rows, below=[cid(SOLO, 2)], reserve_l=4.0)
    assert j(comp, lab={cid(SOLO, 2): "終點"})["reason_code"] == "R2_BELOW_RESERVE"
    comp = computation(rows, reserve_l=4.0)
    assert j(comp, lab={cid(SOLO, 2): "終點"})["reason_code"] == "R2_FUEL_OK"


# ================================================================ R1-31-01: a broken computation is never PASS


def _good() -> FuelComputation:
    """A computation from compute_fuel_plan that rule 2 judges R2_FUEL_OK (the R1 reproduction's
    starting point): single leg, 20 L tank, 5 L/100 km, reserve 20 %, full start."""
    comp = fuel(single_leg(), [], tank=20, consumption=5, reserve=20, start=100)
    assert r2(comp, single_leg())["reason_code"] == "R2_FUEL_OK"
    return comp


def _broken(change) -> FuelComputation:
    comp = copy.deepcopy(_good())
    change(comp.plan["checkpoints"])
    return comp


@pytest.mark.parametrize("value", [None, float("nan"), float("inf"), True, "合成字串", {"l": 1.0}],
                         ids=["None", "nan", "inf", "True", "str", "dict"])
def test_r1_31_01_a_broken_end_fuel_value_is_an_error_not_pass(value):
    """The reviewer's six end values: rule 2 must refuse, never R2_FUEL_OK."""
    comp = _broken(lambda rows: rows[-1].update(fuel_on_arrival_l=value))
    with pytest.raises((TypeError, ValueError)) as info:
        r2(comp, single_leg())
    assert info.value.__cause__ is None and info.value.__context__ is None


def test_r1_31_01_reproduction_a_null_end_with_null_percent_is_an_error():
    comp = _broken(lambda rows: rows[-1].update(fuel_on_arrival_l=None, fuel_on_arrival_pct=None))
    assert plan.validate_plan_response(embed(comp.plan, ONE)) == []  # the Schema does not catch it
    with pytest.raises(ValueError):
        r2(comp, single_leg())


@pytest.mark.parametrize("change", [
    lambda rows: rows.clear(),                                        # empty checkpoints
    lambda rows: rows[-1].update(station_status="SOMETIMES"),         # undefined status
    lambda rows: rows[-1].update(kind=["end"]),                       # kind is a list
], ids=["empty", "status", "kind-list"])
def test_r1_31_01_the_reviewers_further_cases_are_errors(change):
    with pytest.raises((TypeError, ValueError)):
        r2(_broken(change), single_leg())


def _station_comp() -> FuelComputation:
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)])
    assert r2(comp, cat)["reason_code"] == "R2_FUEL_OK"
    return comp


@pytest.mark.parametrize("change, error", [
    (lambda r: r[1].update(station_status="NOT_APPLICABLE"), ValueError),   # station without status
    (lambda r: r[0].update(station_status="OPEN"), ValueError),             # start with a status
    (lambda r: r[1].update(station_status=None), ValueError),
    (lambda r: r[1].update(kind="waypoint"), ValueError),                   # waypoint listed
    (lambda r: r[1].update(kind=None), ValueError),
    (lambda r: r[1].update(refuel_planned=False), ValueError),
    (lambda r: r[0].update(refuel_planned=1), ValueError),
    (lambda r: r[0].update(arrival_typ=r[1]["arrival_typ"], arrival_safe=r[1]["arrival_safe"]),
     ValueError),                                                           # start with an arrival
    (lambda r: r[1].update(arrival_safe=None), ValueError),                 # one of two arrivals
    (lambda r: r[1].update(arrival_typ="2026-02-30T08:00:00+08:00"), ValueError),
    (lambda r: r[1].update(arrival_typ=7731), ValueError),
    (lambda r: r[2].update(fuel_on_arrival_pct=None), ValueError),          # litres without percent
    (lambda r: r[2].update(fuel_on_arrival_pct=float("nan")), ValueError),
    (lambda r: r[2].update(fuel_on_arrival_pct=False), ValueError),
    (lambda r: r[0].update(fuel_on_arrival_l=None, fuel_on_arrival_pct=None), ValueError),  # start
    (lambda r: r[1].update(fuel_on_arrival_l=None, fuel_on_arrival_pct=None), ValueError),  # station
    (lambda r: r[1].update(fuel_on_arrival_l=-float("inf")), ValueError),
    (lambda r: r.reverse(), ValueError),                                    # not in travel order
    (lambda r: r.insert(1, dict(r[0])), ValueError),                        # repeated checkpoint
    (lambda r: r.pop(0), ValueError),                                       # no start
    (lambda r: r.pop(), ValueError),                                        # no end
    (lambda r: r.append(dict(r[-1], checkpoint_id=cid(OW, 7))), ValueError),  # two ends
    (lambda r: r[1].update(checkpoint_id=cid(RT, 2)), ValueError),          # another route
    (lambda r: r[1].update(checkpoint_id="CP02"), ValueError),
    (lambda r: r[1].pop("refuel_planned"), TypeError),
    (lambda r: r.__setitem__(1, None), TypeError),
])
def test_r1_31_01_every_field_rule_2_relies_on_is_checked(change, error):
    comp = copy.deepcopy(_station_comp())
    change(comp.plan["checkpoints"])
    with pytest.raises(error):
        r2(comp, one_way())


def test_r1_31_01_an_unknown_station_nothing_explains_is_an_error_even_with_null_fuel_after_it():
    # Every row is well formed and the fuel is null after the UNKNOWN station as FU-4 says, but
    # neither hours_unknown nor eta_unknown explains the UNKNOWN: an error, not R2_FUEL_OK.
    rows = [fcp(1, "start", arrival=False), fcp(2, "fuel_station", "UNKNOWN"),
            fcp(3, "end", liters=None)]
    with pytest.raises(ValueError):
        j(computation(rows))
    assert j(computation(copy.deepcopy(rows), hours_unknown=[cid(SOLO, 2)]))["reason_code"] == (
        "R2_STATION_HOURS_UNKNOWN")


@pytest.mark.parametrize("order", [("fuel_station", "start", "end"), ("start", "end", "fuel_station")],
                         ids=["start-not-first", "end-not-last"])
def test_r1_31_01_start_first_and_end_last(order):
    rows = []
    for n, kind in enumerate(order, start=1):
        r = fcp(n, kind, "OPEN" if kind == "fuel_station" else "NOT_APPLICABLE",
                arrival=kind != "start")
        rows.append(r)
    with pytest.raises(ValueError):
        j(computation(rows))


@pytest.mark.parametrize("kind", ["waypoint", "depot"])
def test_r1_31_01_a_row_of_another_kind_with_valid_fields_is_an_error(kind):
    comp = copy.deepcopy(_station_comp())
    rows = comp.plan["checkpoints"]
    rows.insert(3, dict(rows[3], checkpoint_id=cid(OW, 4), kind=kind))  # between CP03 and the end
    with pytest.raises(ValueError):
        r2(comp, one_way())


def test_r1_31_01_a_fuel_value_after_an_unknown_station_is_an_error():
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2), cid(OW, 3)], hours={"SYN-ST-B": ALL_DAY})  # CP02 UNKNOWN
    assert r2(comp, cat)["reason_code"] == "R2_STATION_HOURS_UNKNOWN"
    bad = copy.deepcopy(comp)
    bad.plan["checkpoints"][-1].update(fuel_on_arrival_l=9.0, fuel_on_arrival_pct=75.0)
    with pytest.raises(ValueError):
        r2(bad, cat)


def test_r1_31_01_a_fuel_value_with_a_missing_profile_value_is_an_error():
    cat = one_way()
    comp = fuel(cat, [cid(OW, 2)], tank=None)
    assert r2(comp, cat)["reason_code"] == "R2_PROFILE_INCOMPLETE"
    bad = copy.deepcopy(comp)
    bad.plan["checkpoints"][0].update(fuel_on_arrival_l=6.0, fuel_on_arrival_pct=50.0)
    with pytest.raises(ValueError):
        r2(bad, cat)


@pytest.mark.parametrize("reserve", [0, 0.0, -2.4])
def test_r1_31_01_a_reserve_that_is_not_positive_is_an_error(reserve):
    comp = copy.deepcopy(_station_comp())
    comp.plan["reserve_l"] = reserve
    with pytest.raises(ValueError):
        r2(comp, one_way())


def test_r1_31_01_lists_out_of_travel_order_are_an_error():
    cat = round_trip()
    comp = fuel(cat, [cid(RT, 2), cid(RT, 5)], tank=10.0, consumption=5.0, start=20.0,
                hours={"SYN-ST-A": []})
    assert r2(comp, cat)["reason_code"] == "R2_BELOW_RESERVE"
    for field in ("below_reserve", "closed"):
        bad = comp._replace(**{field: tuple(reversed(getattr(comp, field)))})
        with pytest.raises(ValueError):
            r2(bad, cat)


def test_r1_31_01_unknown_propagation_and_eta_unknown_are_still_accepted():
    """The checks do not reject what FU-4 and FU-5 produce: null after an UNKNOWN station, null
    everywhere with a missing profile value, an ETA unknown with null arrivals, and the hand-made
    CLOSED station with an unknown ETA (C-8)."""
    cat, rt = one_way(), round_trip()
    assert r2(fuel(cat, [cid(OW, 2), cid(OW, 3)], hours={}), cat)["result"] == "UNKNOWN"
    assert r2(fuel(cat, [cid(OW, 2)], tank=None, consumption=None), cat)["result"] == "UNKNOWN"
    assert r2(fuel(rt, [cid(RT, 2), cid(RT, 5)], eta=eta_for(rt, c3=False)), rt,
              DETAIL)["reason_code"] == "R2_ETA_UNKNOWN"
    comp = computation([fcp(1, "start", arrival=False), fcp(2, "fuel_station", "CLOSED"),
                        fcp(3, "end")], closed=[cid(SOLO, 2)], eta_unknown=True)
    assert r2(comp, solo(), DETAIL)["reason_code"] == "R2_STATION_CLOSED"


# ================================================================ AC(9) E-8 with the whole PlanResult


def test_e8_a_plan_result_with_val2_fuel_plans_and_rule2_results_passes_validation():
    cat = one_way()
    r = con2.plan_result()
    r["adopted_conditions"].update(route_id=OW, breaks=[], refuel_stops=[])
    r["route"].update(route_id=OW, snapshot_id="SN-" + OW[3:], trip_type="one_way",
                      turnaround_checkpoint_id=None, leg_length_diff_pct=None,
                      leg_length_diff_flag=None)
    feasible = fuel(cat, [cid(OW, 2), cid(OW, 3)])
    conditional = fuel(cat, [cid(OW, 2), cid(OW, 3)], hours={"SYN-ST-A": ALL_DAY})
    for cand, comp in zip(r["candidates"], (feasible, conditional)):
        cand["fuel_plan"] = comp.plan
        cand["rule_results"][1] = r2(comp, cat)
        cand["plan_status"] = plan_status(cand["rule_results"])
    assert [c["plan_status"] for c in r["candidates"]] == ["FEASIBLE", "CONDITIONAL"]
    assert plan.validate_plan_response(r) == []   # V-4, V-5, V-8, V-11 among them


def test_e8_an_infeasible_rule2_result_in_a_plan_result_passes_validation():
    cat = one_way()
    r = con2.infeasible_result()
    r["adopted_conditions"].update(route_id=OW, breaks=[], refuel_stops=[])
    r["route"].update(route_id=OW, snapshot_id="SN-" + OW[3:])
    comp = fuel(cat, [cid(OW, 2)], start=10.0)
    for cand in r["candidates"]:
        cand["fuel_plan"] = comp.plan
        cand["rule_results"][1] = r2(comp, cat)
        cand["plan_status"] = plan_status(cand["rule_results"])
    r["infeasibility_report"]["fail_counts"] = validator.fail_counts(
        [c for c in r["candidates"] if c["round_index"] == 1])
    assert plan.validate_plan_response(r) == []


# ================================================================ errors echo no value (DD-VAL-3)


def _error_cases():
    yield lambda: call(reserve_pct=7731.0)
    yield lambda: call(start_fuel_pct=-7731)
    yield lambda: call(tank_capacity_l=-7731.5)
    yield lambda: call(refuel_checkpoint_ids=[SENTINEL])
    yield lambda: call(refuel_checkpoint_ids=[f"{OW}-CP77"])
    yield lambda: call(profile_evidence_id=SENTINEL)
    yield lambda: call(station_evidence_id="EV-" + SENTINEL.lower())
    yield lambda: call(station_hours={SENTINEL: [(at(7, 31), at(7, 31))]})
    yield lambda: call(station_hours={"SYN-ST-A": [(datetime(2026, 7, 31, 7, 31, 31), at(9, 0))]})
    yield lambda: call(station_hours={SENTINEL: SENTINEL})
    yield lambda: call(eta=_eta_change(lambda h, r: h.update(departure_time="7731-02-30T07:31:00+08:00")))
    yield lambda: call(eta=_eta_change(lambda h, r: h.update(status=SENTINEL)))
    yield lambda: call(eta=_eta_change(lambda h, r: h.update(route_id=SENTINEL)))
    yield lambda: call(eta=_eta_change(lambda h, r: r[0].update(eta_typ="7731-07-31T07:31:31+08:00")))
    yield lambda: call(cat=_mutated(one_way(), lambda s, c: s[0].update(length_m=-7731.0)),
                       eta=eta_for(one_way()))
    yield lambda: call(cat=_mutated(one_way(), lambda s, c: c[1].update(kind=SENTINEL)),
                       eta=eta_for(one_way()))
    yield lambda: call(cat=_mutated(one_way(), lambda s, c: c[1].update(checkpoint_id=SENTINEL)),
                       eta=eta_for(one_way()))
    yield lambda: call(cat=_mutated(one_way(), lambda s, c: c[1].update(after_seg_count=7731)),
                       eta=eta_for(one_way()))
    yield lambda: call(cat=single_leg(7.731e300), eta=eta_for(single_leg()), refuel_checkpoint_ids=[])
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS)), detail=SENTINEL)
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), eta_unknown=True), detail=7731)
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), below=[SENTINEL]))
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), missing=[SENTINEL], reserve_l=None))
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), reserve_l=7731e300 * 7731e300))
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), below=[cid(SOLO, 3)], reserve_l=7.731e300))
    yield lambda: j(computation([GOOD_ROWS[0], dict(fcp(2, "fuel_station", "CLOSED"),
                                                     arrival_typ="7731-02-30T07:31:00+08:00"),
                                 GOOD_ROWS[2]], closed=[cid(SOLO, 2)]))
    yield lambda: j(computation(copy.deepcopy(GOOD_ROWS), below=[cid(SOLO, 3)]),
                    lab={cid(SOLO, 3): SENTINEL + " 24.7731, 120.7731"})  # V-9 in the self-check
    yield lambda: j(computation([dict(GOOD_ROWS[0], station_status=SENTINEL)] + GOOD_ROWS[1:]))
    yield lambda: j(computation([dict(GOOD_ROWS[0], kind=SENTINEL)] + GOOD_ROWS[1:]))
    yield lambda: j(computation(GOOD_ROWS[:2] + [dict(GOOD_ROWS[2], fuel_on_arrival_l=SENTINEL)]))
    yield lambda: j(computation(GOOD_ROWS[:2] + [dict(GOOD_ROWS[2], fuel_on_arrival_l=7731.5e400)]))
    yield lambda: j(computation([dict(GOOD_ROWS[0], checkpoint_id=SENTINEL)] + GOOD_ROWS[1:]))
    yield lambda: j(computation(GOOD_ROWS[:1] + [dict(GOOD_ROWS[1],
                                                       arrival_typ="7731-02-30T07:31:00+08:00")]
                                + GOOD_ROWS[2:]))
    yield lambda: j(computation(GOOD_ROWS, reserve_l=-7731.0))
    yield lambda: getattr(validator, SENTINEL)


ERROR_CASES = list(_error_cases())


@pytest.mark.parametrize("case", ERROR_CASES, ids=[f"case{i:02d}" for i in range(len(ERROR_CASES))])
def test_errors_do_not_echo_input_values(case):
    with pytest.raises((TypeError, ValueError, AttributeError)) as info:
        case()
    assert info.value.__cause__ is None and info.value.__context__ is None  # no chain is kept
    text = val1._chain_text(info.value)
    for needle in (SENTINEL, SENTINEL.lower(), "7731", "07:31", "7:31:31", "CP77"):
        assert needle not in text


# ================================================================ AC(9) E-9 imports (DD-VAL-2; AB-7)

FUEL_ALLOWED_EXACT = {"moto_copilot.contracts.validate.checkpoint_arrival"}


def _fuel_violations(names: list[str], own: str | None = None) -> list[str]:
    """`sources/fuel.py`: the standard library, `moto_copilot.plan` and checkpoint_arrival only.
    `own` also allows the sources package's own module (for `sources/__init__.py`)."""
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "moto_copilot":
            if not (name.startswith("moto_copilot.plan.") or name == "moto_copilot.plan"
                    or name in FUEL_ALLOWED_EXACT or (own and name.startswith(own + "."))):
                bad.append(name)
        elif top == "__future__":
            continue
        elif top in val1.FORBIDDEN_TOP or top not in sys.stdlib_module_names:
            bad.append(name)
    return bad


def test_the_fuel_import_checker_catches_what_it_must():
    source = """
from __future__ import annotations
import math, re
from fractions import Fraction
from ..plan import fmt_liters
from ..plan.schema import CHECKPOINT_ID
from ..contracts.validate import checkpoint_arrival
from ..contracts.validate import validate_eta_output
from ..contracts import schemas
from ..validator import judge_rule2
from .. import planner, routing, routes, pace, ingest
import anthropic, httpx, requests, jsonschema, socket, logging
import urllib.request
"""
    names = val1._imports(source, "moto_copilot.sources.fuel")
    assert sorted(_fuel_violations(names)) == sorted([
        "moto_copilot.contracts.validate.validate_eta_output", "moto_copilot.contracts.schemas",
        "moto_copilot.validator.judge_rule2", "moto_copilot.planner", "moto_copilot.routing",
        "moto_copilot.routes", "moto_copilot.pace", "moto_copilot.ingest", "anthropic", "httpx",
        "requests", "jsonschema", "socket", "logging", "urllib.request"])


def test_e9_ast_fuel_imports_only_what_dd_val_2_allows():
    source = (SOURCES_DIR / "fuel.py").read_text(encoding="utf-8")
    names = val1._imports(source, "moto_copilot.sources.fuel")
    assert "moto_copilot.contracts.validate.checkpoint_arrival" in names
    assert _fuel_violations(names) == []
    assert val1._io_violations(source) == []


def test_e9_ast_sources_package_imports_only_its_fuel_module():
    source = (SOURCES_DIR / "__init__.py").read_text(encoding="utf-8")
    names = val1._imports(source, "moto_copilot.sources.__init__")
    assert names and _fuel_violations(names, own="moto_copilot.sources.fuel") == []
    assert all(n.startswith("moto_copilot.sources.fuel.") for n in names)
    assert val1._io_violations(source) == []
    assert {"__init__.py", "fuel.py"} <= {p.name for p in SOURCES_DIR.glob("*.py")}  # SPEC-SRC CL-SRC-1 (2)
    assert {p.name for p in SOURCES_DIR.glob("*.py")} <= {"__init__.py", "fuel.py", "cwa.py", "road_events.py",
                                                          "forecast.py", "dusk.py", "stations.py"}  # DD-SRC-9


@pytest.mark.parametrize("filename", ["rule2.py", "__init__.py"])
def test_e9_ast_rule2_and_the_validator_package_import_only_what_dd_val_2_allows(filename):
    source = (VALIDATOR_DIR / filename).read_text(encoding="utf-8")
    names = val1._imports(source, f"moto_copilot.validator.{filename[:-3]}")
    assert names, filename
    assert val1._violations(names) == [], filename
    assert not any(n.startswith("moto_copilot.sources") for n in names)
    assert val1._io_violations(source) == [], filename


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


def test_e9_python_isolated_import_validator_loads_no_sources_planner_llm_or_http():
    report = _fresh("import moto_copilot.validator as v\n"
                    "f = v.judge_rule2\n"
                    "assert f.__module__ == 'moto_copilot.validator.rule2'\n"
                    "from moto_copilot.validator import *\n")
    assert "moto_copilot.validator.rule2" in report["added"]
    for name in report["added"]:
        assert not any(name == f or name.startswith(f + ".") for f in val1.RUNTIME_FORBIDDEN), name


def test_e9_python_isolated_bare_import_validator_loads_no_rule_module():
    report = _fresh("import moto_copilot.validator\n")
    assert "moto_copilot.validator.rule2" not in report["added"]
    assert [n for n in report["added"] if n.startswith("moto_copilot.")
            and not n.startswith("moto_copilot.validator")] == []


SOURCES_FORBIDDEN = ("anthropic", "openai", "moto_copilot.planner", "moto_copilot.validator",
                     "moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace",
                     "moto_copilot.ingest", "experiments", "http", "urllib.request", "urllib3",
                     "requests", "httpx", "aiohttp", "socket", "ssl")


def test_e9_python_isolated_import_sources_loads_no_planner_llm_or_http():
    report = _fresh("import moto_copilot.sources as s\nfrom moto_copilot.sources import *\n")
    assert {"moto_copilot.sources", "moto_copilot.sources.fuel",
            "moto_copilot.contracts.validate"} <= set(report["added"])
    for name in report["added"]:
        assert not any(name == f or name.startswith(f + ".") for f in SOURCES_FORBIDDEN), name


def test_package_exports():
    from moto_copilot.validator import rule2
    assert validator.judge_rule2 is rule2.judge_rule2
    assert "judge_rule2" in validator.__all__ and "judge_rule2" in dir(validator)
    assert fuel_module.compute_fuel_plan is compute_fuel_plan
    assert fuel_module.FuelComputation is FuelComputation


# ================================================================ E-7 wording


@pytest.mark.parametrize("path", [SOURCES_DIR / "fuel.py", SOURCES_DIR / "__init__.py",
                                  VALIDATOR_DIR / "rule2.py", VALIDATOR_DIR / "__init__.py",
                                  Path(__file__)])
def test_e7_wording(path):
    assert con1._wording_violations(path.read_text(encoding="utf-8"), con1.SPEC_5_5) == [], path.name


def test_the_module_docstring_states_the_known_behaviours():
    doc = fuel_module.__doc__
    for phrase in ("planned station at the start", "one average", "polyline", "never assumes a full tank"):
        assert phrase in doc
    assert ast.get_docstring(ast.parse((VALIDATOR_DIR / "rule2.py").read_text(encoding="utf-8")))
