"""PLN-2 (SPEC-PLN v1, section 6.2; R-29-PLN2-1, R-33-PLN2-1): the types (`planner.types`,
`planner.profile`; PD-PRO, PD-VOC, PD-IO, PD-INJ, TL-1 to TL-5), the reading of the Planner's
UNDERSTAND output and the one round of questions (`planner.understand`; UN-1 to UN-8, CQ-1 to
CQ-9) and the mapping and arranging of breaks (`planner.breaks`; BR-1 to BR-5, AR-1 to AR-3).

The Planner is not called: every UNDERSTAND output is written in the test (PD-INJ). All data is
synthetic: invented public-style place names, invented codes and times, an invented route catalog.
No ride data, no real address, no network, no language model.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import json
import socket
import subprocess
import sys
import types
from datetime import date, datetime, timedelta, timezone

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
from moto_copilot import plan
from moto_copilot.plan import texts
from moto_copilot.planner import breaks as B
from moto_copilot.planner import profile as P
from moto_copilot.planner import types as T
from moto_copilot.planner import understand as U
from moto_copilot.planner.breaks import BreakArrangementError, arrange_round0, map_rider_breaks, refuel_breaks
from moto_copilot.planner.form import PlanForm, check_form
from moto_copilot.planner.guard import check_free_text
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary, RiderProfile
from moto_copilot.planner.types import (
    BreakBlocked,
    BreakRequest,
    Clarification,
    DestinationChoice,
    PlaceChoice,
    PlannerBreakRequest,
    PlannerConflict,
    RefuelUnsupported,
    StepFailure,
    UnderstandOutput,
)
from moto_copilot.planner.understand import RouteNotResolved, Understood, apply_answers, interpret

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
PLANNER_DIR = SRC_DIR / "moto_copilot" / "planner"
PLN2_FILES = ("types.py", "profile.py", "understand.py", "breaks.py")

PLUS8 = timezone(timedelta(hours=8))
DAY = date(2026, 11, 21)
GPX_REF = "0123456789abcdef" * 4
RID = con2.RID


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-2 test")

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


# ================================================================ synthetic vocabulary and inputs

ANCHOR = PlaceOption("SA-1", "start_anchor", "合成出發錨點")
LM_A = PlaceOption("LM-A", "landmark", "合成山莊", aliases=("山莊",))
LM_B = PlaceOption("LM-B", "landmark", "合成湖")
LM_C = PlaceOption("LM-C", "landmark", "合成寺")
ROAD = PlaceOption("RD-1", "road", "合成公路", entries=(("RD-1-N", "合成公路北口"), ("RD-1-S", "合成公路南口")))
VOCAB = PlaceVocabulary((LM_A, LM_B, LM_C, ROAD))

TEXT = "從出發錨點經合成山莊去合成湖，回程在合成山莊休息 20 分鐘，在合成寺休息，來回。"


def profile(**changes) -> RiderProfile:
    values = dict(version="profile-synthetic-1", tank_capacity_l=12.0, consumption_l_per_100km=3.0,
                  reserve_pct=20, refuel_duration_min=10, default_break_interval_min=90,
                  default_break_duration_min=15, start_anchor=ANCHOR)
    values.update(changes)
    return RiderProfile(**values)


def form(**changes) -> PlanForm:
    values = dict(plan_date=DAY, earliest_departure=datetime(2026, 11, 21, 8, tzinfo=PLUS8),
                  latest_arrival=datetime(2026, 11, 21, 17, tzinfo=PLUS8), start_fuel_pct=80.0,
                  trip_type=None, free_text=TEXT, target_gpx_ref=None,
                  target_gpx_turnaround_km=None, data_mode="snapshot")
    values.update(changes)
    return PlanForm(**values)


def out(**changes) -> UnderstandOutput:
    values = dict(trip_type="round_trip", origin=PlaceChoice("SA-1"),
                  destination=DestinationChoice("LM-B", None), via=(PlaceChoice("LM-A"),),
                  route_text=None, unresolved_names=(), break_requests=(), rest_policy="default",
                  conflicts=(), refuel_requests=())
    values.update(changes)
    return UnderstandOutput(**values)


def brk(place, direction=None, minutes=20, text="休息 20 分鐘") -> PlannerBreakRequest:
    return PlannerBreakRequest(place=place, direction=direction, duration_min=minutes, source_text=text)


def run(o, f=None, vocabulary=VOCAB, p=None, request_id="REQ-pln2-1"):
    return interpret(o, form=f if f is not None else form(), vocabulary=vocabulary,
                     profile=p if p is not None else profile(), request_id=request_id)


INVALID = StepFailure("understand", "invalid_output")


def clar(result) -> Clarification:
    """E-8: every ClarificationRequest of these tests passes `plan.validate_plan_response`."""
    assert type(result) is Clarification, result
    request = result.request
    assert plan.validate_plan_response(request) == []
    assert {q["topic"] for q in request["questions"]} <= set(plan.schema.QUESTION_TOPICS)
    return result


def questions(result) -> list[dict]:
    return clar(result).request["questions"]


def understood(result) -> Understood:
    assert type(result) is Understood, result
    return result


# ---------------------------------------------------------------- synthetic route catalog

def cp(n: int) -> str:
    return con2.cp(n)


def catalog(layout, n: int, trip_type: str = "round_trip"):
    """Contract 2 route and checkpoint records (no segment records; nothing here reads them).
    `layout` is a list of (kind, after_seg_count) in travel order; ids are CP01, CP02, ..."""
    route = {"route_id": RID, "name": "合成路線", "n_segments": n, "total_length_m": 1000.0 * n,
             "source_trip_id": None, "route_source": "routing", "snapshot_id": con2.SNAP,
             "trip_type": trip_type, "category_scheme": "curv-tercile-10-20", "catalog_version": "cat-1"}
    checkpoints = [{"checkpoint_id": cp(i + 1), "route_id": RID, "kind": kind, "after_seg_count": pos,
                    "name": None, "station_ref": f"ST-{i}" if kind == "fuel_station" else None}
                   for i, (kind, pos) in enumerate(layout)]
    return route, checkpoints


# Round trip via LM-A: CP03 outbound waypoint, CP04 turnaround, CP05 return waypoint.
ROUND = [("start", 0), ("fuel_station", 2), ("waypoint", 3), ("turnaround", 4), ("waypoint", 5),
         ("fuel_station", 6), ("end", 8)]
# One way via LM-A: CP03 waypoint.
ONE_WAY = [("start", 0), ("fuel_station", 2), ("waypoint", 3), ("fuel_station", 5), ("end", 8)]


def eta(route, times, status="ok", breaks=None):
    """A contract 4 ETA header and rows with only the fields `arrange_round0` reads plus the ids."""
    header = {"plan_id": "P0-20261121-0800", "route_id": route["route_id"], "status": status,
              "breaks": [] if breaks is None else breaks}
    rows = [{"plan_id": "P0-20261121-0800", "seg_index": k,
             "typ_seg_time_s": None if status == "unknown" else t, "stop_allow_s":
             None if status == "unknown" else 0.0} for k, t in enumerate(times)]
    return header, rows


def arrange(route, checkpoints, times, *, rider=(), refuel=(), policy="default", interval=60,
            duration=15, status="ok"):
    header, rows = eta(route, times, status)
    return arrange_round0(rider_breaks=list(rider), refuel_stops=list(refuel), route=route,
                          checkpoints=checkpoints, rest_policy=policy,
                          default_break_interval_min=interval, default_break_duration_min=duration,
                          refuel_duration_min=10, eta_header=header, eta_segments=rows)


def at(breaks) -> list[tuple[str, int, str, str]]:
    return [(b["after_checkpoint_id"], b["duration_s"], b["purpose"], b["origin"]) for b in breaks]


# ================================================================ AC(1): UN-1, UN-2 -> invalid_output

@pytest.mark.parametrize("change", [
    pytest.param(dict(origin=PlaceChoice("LM-X")), id="origin-not-in-vocabulary"),
    pytest.param(dict(origin=PlaceChoice("RD-1")), id="origin-is-a-road"),
    pytest.param(dict(origin=PlaceChoice("RD-1-N")), id="origin-is-a-road-entry"),
    pytest.param(dict(destination=DestinationChoice("LM-X", None)), id="destination-not-in-vocabulary"),
    pytest.param(dict(destination=DestinationChoice("SA-1", None)), id="destination-is-the-start-anchor"),
    pytest.param(dict(destination=DestinationChoice("RD-1-S", None)), id="destination-is-a-road-entry"),
    pytest.param(dict(destination=DestinationChoice("LM-B", "RD-1-N")), id="landmark-with-an-entry"),
    pytest.param(dict(destination=DestinationChoice("RD-1", "RD-1-X")), id="entry-not-in-the-vocabulary"),
    pytest.param(dict(destination=DestinationChoice("RD-1", "LM-A")), id="entry-not-of-that-road"),
    pytest.param(dict(via=(PlaceChoice("RD-1"),)), id="via-is-a-road"),
    pytest.param(dict(via=(PlaceChoice("SA-1"),)), id="via-is-the-start-anchor"),
    pytest.param(dict(via=(PlaceChoice("LM-A"), PlaceChoice("LM-X"))), id="via-not-in-vocabulary"),
])
def test_ac1_un1_every_kind_of_code_error_is_invalid_output(change):
    assert run(out(**change)) == INVALID


def test_ac1_un1_the_start_anchor_code_without_a_start_anchor_is_invalid_output():
    assert run(out(), p=profile(start_anchor=None)) == INVALID
    assert type(run(out())) is Understood  # the same output with the anchor is fine


def test_ac1_un1_codes_are_checked_even_with_a_target_gpx():
    """UN-1 is a rule on the output as a whole; with a target GPX the places are only not used."""
    f = form(target_gpx_ref=GPX_REF, trip_type="round_trip")
    assert run(out(via=(PlaceChoice("LM-X"),)), f=f) == INVALID
    assert type(run(out(), f=f)) is Understood


@pytest.mark.parametrize("change", [
    pytest.param(dict(break_requests=(brk("LM-A", "return", text="休息 25 分鐘"),)), id="source_text"),
    pytest.param(dict(conflicts=(PlannerConflict("latest_arrival", "傍晚前"),)), id="free_text_value"),
    pytest.param(dict(route_text="走台 9 線"), id="route_text"),
    pytest.param(dict(unresolved_names=("合成村",)), id="unresolved_names"),
    pytest.param(dict(refuel_requests=("在合成站加油",)), id="refuel_requests"),
    pytest.param(dict(break_requests=(brk("LM-A", "return", text=""),)), id="empty-quote"),
    pytest.param(dict(unresolved_names=("",)), id="empty-unresolved-name"),
])
def test_ac1_un2_every_quote_field_that_is_not_a_substring_is_invalid_output(change):
    assert run(out(**change)) == INVALID


def test_ac1_un2_the_quote_is_compared_with_the_text_before_nfkc():
    text = "回程在合成山莊休息 ２０ 分鐘。"  # full-width digits in the description
    f = form(free_text=text, trip_type="round_trip")
    assert run(out(break_requests=(brk("LM-A", "return", text="休息 20 分鐘"),)), f=f) == INVALID
    ok = run(out(break_requests=(brk("LM-A", "return", text="休息 ２０ 分鐘"),)), f=f)
    assert understood(ok).break_requests[0].source_text == "休息 ２０ 分鐘"


def test_ac1_un2_no_quote_is_possible_without_a_trip_description():
    f = form(free_text=None, target_gpx_ref=GPX_REF, trip_type="round_trip")
    assert type(run(out(), f=f)) is Understood
    assert run(out(break_requests=(brk(U.TURNAROUND, text="休息"),)), f=f) == INVALID


def test_r29_pln2_1_quoting_slash_b_from_a_slash_b_is_invalid_output():
    """The AC of R-29-PLN2-1: 「/b」 quoted from the middle of 「a/b」."""
    text = "回程在合成山莊休息 20 分鐘 a/b"
    f = form(free_text=text)
    assert check_form(f).ok  # 「a/b」 does not start like a path, so GD lets the text through
    for field_name, change in (
            ("source_text", dict(break_requests=(brk("LM-A", "return", text="/b"),))),
            ("free_text_value", dict(conflicts=(PlannerConflict("plan_date", "/b"),))),
            ("route_text", dict(route_text="/b")),
            ("unresolved_names", dict(unresolved_names=("/b",))),
            ("refuel_requests", dict(refuel_requests=("/b",)))):
        assert run(out(**change), f=f) == INVALID, field_name
    assert type(run(out(break_requests=(brk("LM-A", "return", text="a/b"),)), f=f)) is Understood


def test_r29_pln2_1_a_quote_with_a_coordinate_pair_is_invalid_output():
    """The whole description has no coordinate pair (924.1234 is out of range), but the quote
    「24.1234, 120.5678」 taken from inside it has one."""
    text = "在合成山莊 924.1234, 120.5678 休息 20 分鐘"
    f = form(free_text=text)
    assert check_form(f).ok and not plan.has_coordinate_pair(text)
    quote = "24.1234, 120.5678"
    assert quote in text and plan.has_coordinate_pair(quote)
    assert run(out(break_requests=(brk("LM-A", "return", text=quote),)), f=f) == INVALID
    assert type(run(out(break_requests=(brk("LM-A", "return", text="休息 20 分鐘"),)), f=f)) is Understood


def test_r29_pln2_1_a_quote_with_a_gpx_name_is_invalid_output():
    """With U+0307 after the x, NFKC composes 「ẋ」, so the whole description has no `.gpx` (the
    CL-PLN-9 limit of GD); the quote cut before the mark has one."""
    text = "合成山莊 ride.gpẋ 休息 20 分鐘"
    f = form(free_text=text)
    assert check_form(f).ok and not plan.has_gpx_name(text)
    assert run(out(refuel_requests=("ride.gpx",)), f=f) == INVALID
    assert run(out(route_text="ride.gpx"), f=f) == INVALID


def test_r33_pln2_1_a_zero_width_quote_is_judged_by_the_original_un2a():
    """R-33-PLN2-1: a quote with a zero-width space that becomes the start of a path once it is
    removed is judged by UN-2a as defined: the three `plan` predicates on the quote as it is, with
    no GD-7 stripped view. (A description that GD would block for this is stopped by GD at the
    input: the second half.)"""
    text = "回程在合成山莊休息 20 分鐘 去程​/tmp"  # stuck to other text: GD lets it through
    f = form(free_text=text)
    assert check_form(f).ok
    quote = "​/tmp"
    assert quote in text
    assert not plan.starts_like_path(quote)          # the original definition: not a path start
    assert plan.starts_like_path(quote.replace("​", ""))  # a stripped view would say it is
    result = run(out(unresolved_names=(), route_text=quote), f=f)
    assert type(result) is Understood                # judged by the original definition
    assert run(out(route_text="/tmp"), f=f) == INVALID  # without the zero-width space it is a path
    blocked = "回程在合成山莊休息 20 分鐘 ​/tmp"
    assert check_free_text(blocked) and not check_form(form(free_text=blocked)).ok


def test_ac1_a_malformed_output_is_invalid_output():
    o = out()
    object.__setattr__(o, "via", [PlaceChoice("LM-A")])  # a list after construction
    assert run(o) == INVALID
    o = out()
    object.__setattr__(o, "rest_policy", "sometimes")
    assert run(o) == INVALID
    b = brk("LM-A", "return")
    o = out(break_requests=(b,))
    object.__setattr__(b, "duration_min", 0)
    assert run(o) == INVALID
    for thing in (None, {}, "UnderstandOutput", 42, out):
        assert run(thing) == INVALID


def test_ac1_a_step_failure_of_understand_is_passed_through():
    for reason in T.STEP_FAILURE_REASONS:
        assert run(StepFailure("understand", reason)) == StepFailure("understand", reason)
    assert run(StepFailure("explain", "refusal")) == INVALID
    corrupted = StepFailure("understand", "refusal")
    object.__setattr__(corrupted, "reason", "anything")
    assert run(corrupted) == INVALID


# ================================================================ AC(2): S19 and UN-3

def test_ac2_s19_every_ref_id_of_the_result_is_in_the_vocabulary_or_the_start_anchor():
    result = understood(run(out(destination=DestinationChoice("RD-1", "RD-1-S"),
                                via=(PlaceChoice("LM-A"), PlaceChoice("LM-C")))))
    rr = result.route_request
    places = [rr["origin"], rr["destination"], *rr["via"]]
    known = VOCAB.all_ref_ids() | {ANCHOR.ref_id}
    for place in places:
        assert place["ref_id"] in known
    assert rr["origin"] == {"kind": "start_anchor", "ref_id": "SA-1", "name": "合成出發錨點",
                            "entry_ref_id": None}
    assert rr["destination"] == {"kind": "road", "ref_id": "RD-1", "name": "合成公路",
                                 "entry_ref_id": "RD-1-S"}
    assert [p["name"] for p in rr["via"]] == ["合成山莊", "合成寺"]  # names from the vocabulary
    assert rr["destination"]["entry_ref_id"] in {ref for ref, _ in ROAD.entries}


def test_ac2_s19_a_landmark_origin_takes_its_kind_and_name_from_the_vocabulary():
    rr = understood(run(out(origin=PlaceChoice("LM-C")))).route_request
    assert rr["origin"] == {"kind": "landmark", "ref_id": "LM-C", "name": "合成寺", "entry_ref_id": None}


def test_ac2_s19_the_form_trip_type_wins_and_a_conflict_notice_is_made():
    text = "這趟單向，從出發錨點經合成山莊去合成湖。"
    f = form(free_text=text, trip_type="round_trip")
    result = understood(run(out(trip_type="one_way", conflicts=(PlannerConflict("trip_type", "單向"),)), f=f))
    assert result.route_request["trip_type"] == "round_trip"
    assert result.conflicts == [{"field": "trip_type", "free_text_value": "單向", "adopted": "form",
                                 "message": "行程描述中的「單向」和表單的行程型態不同，系統採用表單的值。"}]


def test_ac2_un3_no_notice_without_the_planners_quote_or_without_a_difference():
    text = "這趟單向，從出發錨點經合成山莊去合成湖。"
    f = form(free_text=text, trip_type="round_trip")
    no_quote = understood(run(out(trip_type="one_way"), f=f))
    assert no_quote.route_request["trip_type"] == "round_trip" and no_quote.conflicts == []
    same = understood(run(out(trip_type="round_trip", conflicts=(PlannerConflict("trip_type", "單向"),)), f=f))
    assert same.conflicts == []
    no_form = understood(run(out(trip_type="one_way", conflicts=(PlannerConflict("trip_type", "單向"),)),
                             f=form(free_text=text)))
    assert no_form.route_request["trip_type"] == "one_way" and no_form.conflicts == []


def test_ac2_un3_the_planners_trip_type_is_used_when_the_form_has_none():
    assert understood(run(out(trip_type="one_way"))).route_request["trip_type"] == "one_way"


@pytest.mark.parametrize("field_name,label", [("plan_date", "日期"), ("earliest_departure", "最早可出發時間"),
                                               ("latest_arrival", "期限"), ("start_fuel_pct", "出發油量")])
def test_ac2_other_conflicts_use_tx_conflict_with_the_field_label(field_name, label):
    text = "傍晚前回到合成湖。"
    result = understood(run(out(conflicts=(PlannerConflict(field_name, "傍晚前"),)), f=form(free_text=text)))
    assert result.conflicts == [{"field": field_name, "free_text_value": "傍晚前", "adopted": "form",
                                 "message": f"行程描述中的「傍晚前」和表單的{label}不同，系統採用表單的值。"}]


# ================================================================ AC(3): UN-4, UN-5, UN-7

def test_ac3_un4_a_target_gpx_route_ignores_the_planners_places_and_notes_the_route_text():
    text = "走合成公路到合成湖，在折返點休息 20 分鐘。"
    f = form(free_text=text, target_gpx_ref=GPX_REF, target_gpx_turnaround_km=12.5, trip_type="round_trip")
    result = understood(run(out(route_text="走合成公路到合成湖", unresolved_names=("合成湖",),
                                break_requests=(brk(U.TURNAROUND, text="在折返點休息 20 分鐘"),)), f=f))
    rr = result.route_request
    assert (rr["origin"], rr["destination"], rr["via"]) == (None, None, [])
    assert (rr["target_gpx_ref"], rr["target_gpx_turnaround_km"]) == (GPX_REF, 12.5)
    assert result.conflicts == [{
        "field": "target_gpx_ref", "free_text_value": "走合成公路到合成湖", "adopted": "form",
        "message": "行程描述中的「走合成公路到合成湖」描述了路線；這次使用目標路線 GPX 的路線，不使用行程描述中的路線。"}]
    assert [(b.place, b.duration_s, b.origin) for b in result.break_requests] == [(U.TURNAROUND, 1200, "free_text")]


def test_ac3_un4_with_a_target_gpx_a_break_can_only_be_at_the_turnaround():
    text = "在合成山莊休息 20 分鐘。"
    round_trip = form(free_text=text, target_gpx_ref=GPX_REF, trip_type="round_trip")
    qs = questions(run(out(break_requests=(brk("LM-A", "return", text="在合成山莊休息 20 分鐘"),)), f=round_trip))
    assert qs == [{"topic": "other", "text": texts.TX_BREAK_PLACE_QUESTION.format(source_text="在合成山莊休息 20 分鐘"),
                   "options": [texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK]}]
    one_way = form(free_text=text, target_gpx_ref=GPX_REF, trip_type="one_way")
    qs = questions(run(out(break_requests=(brk(U.TURNAROUND, text="在合成山莊休息 20 分鐘"),)), f=one_way))
    assert [q["options"] for q in qs] == [[texts.TX_OPT_NO_BREAK]]


def test_ac3_un4_the_route_text_without_a_target_gpx_makes_no_notice():
    text = "走合成公路到合成湖。"
    assert understood(run(out(route_text="走合成公路到合成湖"), f=form(free_text=text))).conflicts == []


@pytest.mark.parametrize("change,unresolved", [
    pytest.param(dict(unresolved_names=("合成村",)), ("合成村",), id="unresolved-name"),
    pytest.param(dict(destination=None), (), id="no-destination"),
    pytest.param(dict(destination=None, unresolved_names=("合成村", "合成橋")), ("合成村", "合成橋"), id="both"),
])
def test_ac3_un5_not_in_gazetteer_comes_before_every_question(change, unresolved):
    text = "從合成村經合成橋出發，休息一下。"
    o = out(trip_type=None, origin=None, break_requests=(brk("LM-C", minutes=None, text="休息一下"),), **change)
    result = run(o, f=form(free_text=text), p=profile(default_break_duration_min=None))
    assert type(result) is RouteNotResolved
    assert result.unresolved == unresolved
    assert result.route_request["destination"] is None or result.route_request["destination"]["ref_id"] == "LM-B"
    assert result.rest_policy == "default"


def test_ac3_un5_does_not_apply_with_a_target_gpx():
    text = "去合成村。"
    f = form(free_text=text, target_gpx_ref=GPX_REF, trip_type="one_way")
    assert type(run(out(destination=None, unresolved_names=("合成村",)), f=f)) is Understood


def test_ac3_un7_a_refuel_request_is_refuel_unsupported_with_one_message_each():
    text = "在合成站加油，回程在合成北站加滿。"
    result = run(out(refuel_requests=("在合成站加油", "在合成北站加滿"), trip_type=None, origin=None),
                 f=form(free_text=text))
    assert type(result) is RefuelUnsupported
    assert result.messages == (
        "目前還不支援在行程描述中指定加油的地點：「在合成站加油」。系統沒有產生計畫。請刪除這段描述後重新規劃；加油安排會依油量檢查的結果提出。",
        "目前還不支援在行程描述中指定加油的地點：「在合成北站加滿」。系統沒有產生計畫。請刪除這段描述後重新規劃；加油安排會依油量檢查的結果提出。",
    )


def test_un5_comes_before_un7_in_the_un_order():
    """QDA-34-01, CL-PLN-13 (1) (decision-20261121-issue34-r1-qda 2.2): UN-5 before UN-7."""
    text = "去合成村，在合成站加油。"
    result = run(out(unresolved_names=("合成村",), refuel_requests=("在合成站加油",)), f=form(free_text=text))
    assert type(result) is RouteNotResolved


# ================================================================ AC(4): S18 and CQ-1 to CQ-3

def test_ac4_s18_topics_are_the_five_values_and_options_come_from_the_vocabulary_or_profile():
    text = "去合成公路，休息一下。"
    o = out(trip_type=None, origin=None, destination=DestinationChoice("RD-1", None),
            break_requests=(brk("LM-A", minutes=None, text="休息一下"),))
    qs = questions(run(o, f=form(free_text=text), p=profile(default_break_interval_min=None)))
    # start, entry, trip type, the break's direction (trip type asked too), its length, CQ-7
    assert [q["topic"] for q in qs] == ["start_point", "entry_side", "trip_type", "other", "break_duration",
                                        "other"]
    assert qs[0] == {"topic": "start_point", "text": texts.TX_Q_START,
                     "options": ["合成出發錨點", "合成山莊", "合成湖", "合成寺"]}
    assert qs[1] == {"topic": "entry_side", "text": "要從「合成公路」的哪一端進入？請選擇進入的位置。",
                     "options": ["合成公路北口", "合成公路南口"]}
    assert qs[2] == {"topic": "trip_type", "text": texts.TX_Q_TRIP, "options": ["單向", "來回"]}
    names = {ANCHOR.name} | {o.name for o in VOCAB.options} | {n for _, n in ROAD.entries}
    assert set(qs[0]["options"]) | set(qs[1]["options"]) <= names


def test_ac4_cq1_without_a_start_anchor_offers_the_landmarks_only():
    qs = questions(run(out(origin=None), p=profile(start_anchor=None)))
    assert qs[0]["options"] == ["合成山莊", "合成湖", "合成寺"]


def test_cq9_no_question_goes_on_to_route_resolution():
    result = understood(run(out()))
    assert result.route_request == {
        "trip_type": "round_trip", "origin": {"kind": "start_anchor", "ref_id": "SA-1", "name": "合成出發錨點", "entry_ref_id": None},
        "destination": {"kind": "landmark", "ref_id": "LM-B", "name": "合成湖", "entry_ref_id": None},
        "via": [{"kind": "landmark", "ref_id": "LM-A", "name": "合成山莊", "entry_ref_id": None}],
        "target_gpx_ref": None, "target_gpx_turnaround_km": None}
    assert (result.default_break_interval_min, result.default_break_duration_min) == (90, 15)


# ================================================================ AC(5): S46 to S52, S65 to S67, S82, S83, S85

S_TEXT = "回程在合成山莊休息 20 分鐘"


def test_ac5_s46_a_waypoint_break_on_a_one_way_trip_is_mapped_to_its_waypoint():
    result = understood(run(out(trip_type="one_way", break_requests=(brk("LM-A", "return", text=S_TEXT),)),
                            f=form(free_text=S_TEXT)))
    (b,) = result.break_requests
    assert (b.place, b.direction, b.duration_s, b.origin) == ("LM-A", None, 1200, "free_text")
    route, cps = catalog(ONE_WAY, 8, "one_way")
    assert at(map_rider_breaks(result.break_requests, result.route_request, route, cps)) == \
        [(cp(3), 1200, "rest", "free_text")]


def test_ac5_s46_a_waypoint_break_with_a_direction_on_a_round_trip():
    text = "去程在合成山莊休息 20 分鐘"
    result = understood(run(out(break_requests=(brk("LM-A", "outbound", text=text),)), f=form(free_text=text)))
    route, cps = catalog(ROUND, 8)
    assert at(map_rider_breaks(result.break_requests, result.route_request, route, cps)) == \
        [(cp(3), 1200, "rest", "free_text")]


@pytest.mark.parametrize("place", [U.TURNAROUND, "LM-B"])
def test_ac5_s47_a_turnaround_break_is_mapped_to_the_turnaround(place):
    text = "在合成湖休息 20 分鐘"
    result = understood(run(out(break_requests=(brk(place, text=text),)), f=form(free_text=text)))
    assert result.break_requests[0].place == U.TURNAROUND
    route, cps = catalog(ROUND, 8)
    assert at(map_rider_breaks(result.break_requests, result.route_request, route, cps)) == \
        [(cp(4), 1200, "rest", "free_text")]


@pytest.mark.parametrize("place", ["LM-C", None, "anything", U.TURNAROUND])
def test_ac5_s48_a_break_that_cannot_be_mapped_is_asked_with_the_rule_3_options(place):
    text = "在合成寺休息 20 分鐘"
    trip = "one_way" if place == U.TURNAROUND else "round_trip"
    result = run(out(trip_type=trip, break_requests=(brk(place, text=text),)), f=form(free_text=text))
    qs = questions(result)
    expected = ["合成山莊"] + ([texts.TX_OPT_TURNAROUND] if trip == "round_trip" else []) + [texts.TX_OPT_NO_BREAK]
    assert qs[0] == {"topic": "other", "text": texts.TX_BREAK_PLACE_QUESTION.format(source_text=text),
                     "options": expected}
    assert qs[0]["text"] == ("行程描述中的這段休息，系統沒有辦法對到這次行程的地點：「在合成寺休息 20 分鐘」。"
                             "請從下列選項選擇休息的地點，或選擇不安排這段休息。")


def test_ac5_s49_no_break_cancels_only_that_break():
    text = "在合成寺休息 20 分鐘，回程在合成山莊休息 15 分鐘"
    o = out(break_requests=(brk("LM-C", text="在合成寺休息 20 分鐘"),
                            brk("LM-A", "return", minutes=15, text="回程在合成山莊休息 15 分鐘")))
    result = clar(run(o, f=form(free_text=text)))
    assert len(result.request["questions"]) == 2  # place, then its direction (TX-Q-DIR-PLACE)
    done = understood(apply_answers(result.pending, {0: texts.TX_OPT_NO_BREAK}))
    assert [(b.place, b.direction, b.duration_s, b.origin) for b in done.break_requests] == \
        [("LM-A", "return", 900, "free_text")]
    assert done.rest_policy == "default"


def test_ac5_s50_unknown_trip_type_has_no_turnaround_option():
    text = "在合成湖休息 20 分鐘"
    qs = questions(run(out(trip_type=None, break_requests=(brk("LM-B", text=text),)), f=form(free_text=text)))
    assert [q["topic"] for q in qs] == ["trip_type", "other", "other"]
    assert qs[1]["options"] == ["合成山莊", texts.TX_OPT_NO_BREAK]
    assert texts.TX_OPT_TURNAROUND not in qs[1]["options"]
    assert qs[2]["text"] == texts.TX_Q_DIR_PLACE.format(source_text=text)


def test_ac5_s52_no_break_requests_means_no_question_and_no_keyword_guess():
    text = "不休息，晚餐前回到家。"
    result = understood(run(out(break_requests=()), f=form(free_text=text)))
    assert result.break_requests == () and result.rest_policy == "default"  # UN-8: the Planner's value
    none = understood(run(out(rest_policy="none"), f=form(free_text=text)))
    assert none.rest_policy == "none"


def test_ac5_s65_a_return_break_is_mapped_to_the_return_waypoint():
    result = understood(run(out(break_requests=(brk("LM-A", "return", text=S_TEXT),)), f=form(free_text=S_TEXT)))
    route, cps = catalog(ROUND, 8)
    assert at(map_rider_breaks(result.break_requests, result.route_request, route, cps)) == \
        [(cp(5), 1200, "rest", "free_text")]


def test_ac5_s66_s67_a_round_trip_waypoint_break_without_direction_is_asked_then_mapped():
    text = "在合成山莊休息 20 分鐘"
    result = clar(run(out(break_requests=(brk("LM-A", None, text=text),)), f=form(free_text=text)))
    assert result.request["questions"] == [{
        "topic": "other", "text": texts.TX_BREAK_DIRECTION_QUESTION.format(source_text=text),
        "options": ["去程", "回程", "不安排這段休息"]}]
    done = understood(apply_answers(result.pending, {0: "回程"}))
    (b,) = done.break_requests
    assert (b.place, b.direction, b.origin) == ("LM-A", "return", "clarification")
    route, cps = catalog(ROUND, 8)
    assert at(map_rider_breaks(done.break_requests, done.route_request, route, cps)) == \
        [(cp(5), 1200, "rest", "clarification")]


def test_ac5_s82_rest_policy_none_has_no_rider_profile_break():
    route, cps = catalog(ROUND, 8)
    result = arrange(route, cps, [1800.0] * 8, policy="none", interval=None, duration=None)
    assert result == ()
    result = arrange(route, cps, [1800.0] * 8, policy="none")
    assert all(b["origin"] != "rider_profile" for b in result)


def test_ac5_s83_cancelling_every_rider_break_keeps_the_default_breaks():
    text = "在合成寺休息 20 分鐘"
    pending = clar(run(out(break_requests=(brk("LM-C", text=text),)), f=form(free_text=text))).pending
    done = understood(apply_answers(pending, {0: texts.TX_OPT_NO_BREAK}))
    assert done.break_requests == () and done.rest_policy == "default"
    route, cps = catalog(ROUND, 8)
    rider = map_rider_breaks(done.break_requests, done.route_request, route, cps)
    result = arrange(route, cps, [1800.0] * 8, rider=rider, interval=done.default_break_interval_min,
                     duration=done.default_break_duration_min)
    assert result and all(b["origin"] == "rider_profile" for b in result)
    assert cp(4) in [b["after_checkpoint_id"] for b in result]


def test_ac5_s85_trip_type_and_direction_in_one_round():
    text = "在合成山莊休息 20 分鐘"
    result = clar(run(out(trip_type=None, break_requests=(brk("LM-A", None, text=text),)), f=form(free_text=text)))
    qs = result.request["questions"]
    assert [q["topic"] for q in qs] == ["trip_type", "other"]
    assert qs[1]["text"] == texts.TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN.format(source_text=text)
    assert qs[1]["text"].startswith("（選擇來回時才需要回答）")
    one_way = understood(apply_answers(result.pending, {0: "單向", 1: "回程"}))
    assert one_way.route_request["trip_type"] == "one_way"
    assert [(b.place, b.direction, b.origin) for b in one_way.break_requests] == [("LM-A", None, "free_text")]
    unanswered = understood(apply_answers(result.pending, {0: "單向"}))  # 「選擇來回時才需要回答」
    assert [(b.place, b.direction) for b in unanswered.break_requests] == [("LM-A", None)]
    round_trip = understood(apply_answers(result.pending, {0: "來回", 1: "去程"}))
    assert [(b.place, b.direction, b.origin) for b in round_trip.break_requests] == \
        [("LM-A", "outbound", "clarification")]
    assert type(apply_answers(result.pending, {0: "來回"})) is BreakBlocked  # needed, not answered


def test_ac5_s85_a_planner_direction_is_not_kept_when_the_trip_is_answered_one_way():
    text = "回程在合成山莊休息 20 分鐘"
    result = clar(run(out(trip_type=None, break_requests=(brk("LM-A", "return", text=text),)), f=form(free_text=text)))
    assert [q["topic"] for q in result.request["questions"]] == ["trip_type"]  # the direction is known
    one_way = understood(apply_answers(result.pending, {0: "單向"}))
    assert [(b.place, b.direction, b.origin) for b in one_way.break_requests] == [("LM-A", None, "free_text")]
    round_trip = understood(apply_answers(result.pending, {0: "來回"}))
    assert [(b.place, b.direction, b.origin) for b in round_trip.break_requests] == [("LM-A", "return", "free_text")]


def test_ac5_cq6_a_break_without_a_length_is_asked_and_answered_in_minutes():
    text = "回程在合成山莊休息一下"
    result = clar(run(out(break_requests=(brk("LM-A", "return", minutes=None, text=text),)), f=form(free_text=text)))
    assert result.request["questions"] == [{"topic": "break_duration",
                                            "text": texts.TX_Q_BDUR.format(source_text=text), "options": None}]
    done = understood(apply_answers(result.pending, {0: 25}))
    assert [(b.duration_s, b.origin) for b in done.break_requests] == [(1500, "clarification")]


def test_ac5_cq7_missing_profile_settings_are_asked_when_the_defaults_may_apply():
    qs = questions(run(out(), p=profile(default_break_interval_min=None, default_break_duration_min=None)))
    assert qs == [{"topic": "break_duration", "text": texts.TX_Q_DDUR, "options": None},
                  {"topic": "other", "text": texts.TX_Q_DINT, "options": None}]
    p = profile(default_break_interval_min=None)
    pending = clar(run(out(), p=p)).pending
    done = understood(apply_answers(pending, {0: 75}))
    assert (done.default_break_interval_min, done.default_break_duration_min) == (75, 15)
    assert p.default_break_interval_min is None  # not written back


def test_ac5_cq7_not_asked_when_a_rider_break_stays_or_rest_policy_is_none():
    text = "回程在合成山莊休息 20 分鐘"
    p = profile(default_break_interval_min=None, default_break_duration_min=None)
    assert type(run(out(break_requests=(brk("LM-A", "return", text=text),)), f=form(free_text=text), p=p)) is Understood
    assert type(run(out(rest_policy="none"), p=p)) is Understood
    # a break that can still be cancelled: the defaults may apply, so CQ-7 is asked
    qs = questions(run(out(break_requests=(brk("LM-A", None, text=text),)), f=form(free_text=text), p=p))
    assert [q["text"] for q in qs][1:] == [texts.TX_Q_DDUR, texts.TX_Q_DINT]


# ================================================================ AC(6): CQ-8

def _pending_all():
    text = "去合成公路，在合成寺休息一下"
    o = out(trip_type=None, origin=None, destination=DestinationChoice("RD-1", None),
            break_requests=(brk("LM-C", minutes=None, text="在合成寺休息一下"),))
    result = clar(run(o, f=form(free_text=text), p=profile(default_break_interval_min=None)))
    # 0 start, 1 entry, 2 trip, 3 place, 4 direction, 5 duration, 6 default interval
    assert [q["topic"] for q in result.request["questions"]] == \
        ["start_point", "entry_side", "trip_type", "other", "other", "break_duration", "other"]
    return result.pending


FULL = {0: "合成湖", 1: "合成公路南口", 2: "來回", 3: "合成山莊", 4: "回程", 5: 30, 6: 80}


def test_ac6_cq8_full_answers():
    done = understood(apply_answers(_pending_all(), FULL))
    rr = done.route_request
    assert rr["origin"]["ref_id"] == "LM-B" and rr["destination"]["entry_ref_id"] == "RD-1-S"
    assert rr["trip_type"] == "round_trip"
    assert [(b.place, b.direction, b.duration_s, b.origin) for b in done.break_requests] == \
        [("LM-A", "return", 1800, "clarification")]
    assert done.default_break_interval_min == 80


@pytest.mark.parametrize("number", [0, 1, 2, 5, 6])
def test_ac6_cq8_an_unanswered_required_question_is_a_value_error(number):
    answers = {k: v for k, v in FULL.items() if k != number}
    with pytest.raises(ValueError, match=f"question {number} must be answered"):
        apply_answers(_pending_all(), answers)


@pytest.mark.parametrize("number,value", [(0, "合成村"), (1, "合成公路東口"), (2, "環狀"), (3, "合成村"),
                                          (4, "兩程"), (5, 0), (5, 601), (5, True), (5, "30"), (5, 30.0),
                                          (6, -1), (0, 1)])
def test_ac6_cq8_an_answer_outside_its_options_or_range_is_a_value_error(number, value):
    with pytest.raises(ValueError) as caught:
        apply_answers(_pending_all(), {**FULL, number: value})
    if type(value) is str:
        assert value not in str(caught.value)
    assert caught.value.__context__ is None and caught.value.__cause__ is None


def test_ac6_cq8_an_answer_to_no_question_is_a_value_error():
    for key in (7, -1, "0"):
        with pytest.raises(ValueError, match="refers to no question"):
            apply_answers(_pending_all(), {**FULL, key: "合成湖"})
    with pytest.raises(ValueError, match="refers to no question"):
        apply_answers(_pending_all(), {True: "合成公路南口"})  # a bool is not a question number


def test_ac6_cq8_an_unanswered_break_question_is_break_blocked_with_u12():
    answers = {k: v for k, v in FULL.items() if k != 3}
    result = apply_answers(_pending_all(), answers)
    assert type(result) is BreakBlocked
    assert result.messages == (
        "行程描述中的這段休息仍然沒有辦法排入：「在合成寺休息一下」。系統沒有產生計畫。"
        "請把休息的地點改成這次行程指定的途經點（來回行程也可以是折返點），或刪除這段休息後重新規劃。",)
    answers = {k: v for k, v in FULL.items() if k != 4}  # place answered, direction needed (round trip)
    assert type(apply_answers(_pending_all(), answers)) is BreakBlocked


def test_ac6_cq8_no_break_in_the_direction_question_cancels_the_break_for_any_trip_type():
    for trip in ("單向", "來回"):
        done = understood(apply_answers(_pending_all(), {**FULL, 2: trip, 4: texts.TX_OPT_NO_BREAK}))
        assert done.break_requests == ()


def test_ac6_cq8_every_blocked_break_gets_its_own_message():
    text = "在合成寺休息 20 分鐘，在合成湖邊休息 10 分鐘"
    o = out(break_requests=(brk("LM-C", text="在合成寺休息 20 分鐘"), brk("XX", minutes=10, text="在合成湖邊休息 10 分鐘")))
    result = clar(run(o, f=form(free_text=text)))
    blocked = apply_answers(result.pending, {})
    assert type(blocked) is BreakBlocked and len(blocked.messages) == 2
    assert "「在合成寺休息 20 分鐘」" in blocked.messages[0] and "「在合成湖邊休息 10 分鐘」" in blocked.messages[1]


def test_ac6_cq8_answering_the_turnaround_option():
    text = "在合成寺休息 20 分鐘"
    pending = clar(run(out(break_requests=(brk("LM-C", text=text),)), f=form(free_text=text))).pending
    done = understood(apply_answers(pending, {0: texts.TX_OPT_TURNAROUND}))
    assert [(b.place, b.direction, b.origin) for b in done.break_requests] == [(U.TURNAROUND, None, "clarification")]


def test_ac6_the_pending_plan_is_not_changed_by_applying_answers():
    pending = _pending_all()
    before = copy.deepcopy(pending._route_request)
    apply_answers(pending, FULL)
    assert pending._route_request == before
    assert type(apply_answers(pending, {**FULL, 3: texts.TX_OPT_NO_BREAK})) is Understood


# ================================================================ AC(7): BR-1 to BR-5

def _requests(*items):
    return tuple(BreakRequest(place_kind="turnaround" if p == U.TURNAROUND else "via", place=p, direction=d,
                              duration_s=s, source_text=t, origin=o)
                 for p, d, s, t, o in items)


def _rr(trip="round_trip", via=("LM-A",)):
    return {"trip_type": trip, "origin": None, "destination": None,
            "via": [{"kind": "landmark", "ref_id": r, "name": r, "entry_ref_id": None} for r in via],
            "target_gpx_ref": None, "target_gpx_turnaround_km": None}


def test_ac7_br2_a_waypoint_at_the_start_or_end_is_break_blocked_not_moved():
    for layout, direction in (
            ([("start", 0), ("waypoint", 0), ("turnaround", 4), ("waypoint", 8), ("end", 8)], "outbound"),
            ([("start", 0), ("waypoint", 0), ("turnaround", 4), ("waypoint", 8), ("end", 8)], "return")):
        route, cps = catalog(layout, 8)
        result = map_rider_breaks(_requests(("LM-A", direction, 600, "回程在合成山莊休息", "free_text")),
                                  _rr(), route, cps)
        assert type(result) is BreakBlocked
        assert result.messages == ("行程描述中的這段休息對到路線的起點或終點，系統沒有辦法在那裡安排休息："
                                   "「回程在合成山莊休息」。系統沒有產生計畫。請改在其他途經點休息，或刪除這段休息後重新規劃。",)


def test_ac7_br2_any_endpoint_break_blocks_the_whole_arrangement():
    route, cps = catalog([("start", 0), ("waypoint", 0), ("turnaround", 4), ("waypoint", 6), ("end", 8)], 8)
    result = map_rider_breaks(_requests(("LM-A", "outbound", 600, "去程休息", "free_text"),
                                        ("LM-A", "return", 600, "回程休息", "free_text")), _rr(), route, cps)
    assert type(result) is BreakBlocked and len(result.messages) == 1 and "「去程休息」" in result.messages[0]


@pytest.mark.parametrize("origins,merged", [(("free_text", "clarification"), "free_text"),
                                            (("clarification", "free_text"), "free_text"),
                                            (("clarification", "clarification"), "clarification"),
                                            (("free_text", "free_text"), "free_text")])
def test_ac7_br3_two_breaks_on_one_checkpoint_are_merged(origins, merged):
    route, cps = catalog(ROUND, 8)
    result = map_rider_breaks(_requests(("LM-A", "return", 600, "a", origins[0]),
                                        (U.TURNAROUND, None, 300, "b", "free_text"),
                                        ("LM-A", "return", 900, "c", origins[1])), _rr(), route, cps)
    assert at(result) == [(cp(4), 300, "rest", "free_text"), (cp(5), 1500, "rest", merged)]


def test_ac7_br1_via_k_and_reversed_via_on_the_return_leg():
    layout = [("start", 0), ("waypoint", 1), ("waypoint", 2), ("turnaround", 4), ("waypoint", 6),
              ("waypoint", 7), ("end", 8)]
    route, cps = catalog(layout, 8)
    rr = _rr(via=("LM-A", "LM-C"))
    got = map_rider_breaks(_requests(("LM-A", "outbound", 60, "a", "free_text"), ("LM-C", "outbound", 120, "b", "free_text"),
                                     ("LM-A", "return", 180, "c", "free_text"), ("LM-C", "return", 240, "d", "free_text")),
                           rr, route, cps)
    assert at(got) == [(cp(2), 60, "rest", "free_text"), (cp(3), 120, "rest", "free_text"),
                       (cp(5), 240, "rest", "free_text"), (cp(6), 180, "rest", "free_text")]


@pytest.mark.parametrize("layout,trip,reason", [
    ([("start", 0), ("turnaround", 4), ("waypoint", 6), ("end", 8)], "round_trip", "waypoint_count"),
    ([("start", 0), ("waypoint", 2), ("waypoint", 6), ("end", 8)], "round_trip", "turnaround_count"),
    ([("start", 0), ("waypoint", 2), ("turnaround", 4), ("turnaround", 5), ("waypoint", 6), ("end", 8)],
     "round_trip", "turnaround_count"),
    ([("start", 0), ("waypoint", 2), ("waypoint", 3), ("end", 8)], "one_way", "waypoint_count"),
    ([("start", 0), ("waypoint", 2), ("turnaround", 4), ("end", 8)], "one_way", "turnaround_on_one_way"),
])
def test_ac7_br1_a_catalog_that_does_not_fit_is_an_internal_error(layout, trip, reason):
    route, cps = catalog(layout, 8, trip)
    with pytest.raises(BreakArrangementError) as caught:
        map_rider_breaks((), _rr(trip), route, cps)
    assert caught.value.reason == reason


def test_ac7_br1_trip_type_mismatch_and_bad_requests_raise():
    route, cps = catalog(ROUND, 8)
    with pytest.raises(BreakArrangementError):
        map_rider_breaks((), _rr("one_way"), route, cps)
    for bad in (_requests(("LM-C", "return", 60, "x", "free_text")),      # not a via code
                _requests(("LM-A", None, 60, "x", "free_text")),          # round trip, no direction
                _requests(("LM-A", "return", None, "x", "free_text")),    # no length
                ({"place": "LM-A"},)):
        with pytest.raises((TypeError, ValueError)):
            map_rider_breaks(bad, _rr(), route, cps)


def test_ac7_br5_one_refuel_break_per_refuel_stop():
    route, cps = catalog(ROUND, 8)
    got = refuel_breaks([{"checkpoint_id": cp(6), "origin": "replan"},
                         {"checkpoint_id": cp(2), "origin": "free_text"}], route, cps, 10)
    assert at(got) == [(cp(2), 600, "refuel", "free_text"), (cp(6), 600, "refuel", "replan")]


@pytest.mark.parametrize("stops", [
    [{"checkpoint_id": cp(3), "origin": "replan"}],                           # a waypoint
    [{"checkpoint_id": cp(2), "origin": "replan"}, {"checkpoint_id": cp(2), "origin": "replan"}],
    [{"checkpoint_id": cp(2), "origin": "planner"}],                          # no BreakArrangement origin
    [{"checkpoint_id": cp(2), "origin": "replan", "extra": 1}],
    [{"checkpoint_id": "RS-0a1b2c3d4e-CP99", "origin": "replan"}],
])
def test_ac7_br5_a_bad_refuel_stop_raises(stops):
    route, cps = catalog(ROUND, 8)
    with pytest.raises((TypeError, ValueError)):
        refuel_breaks(stops, route, cps, 10)


def test_ac7_br5_a_refuel_stop_at_the_start_raises():
    route, cps = catalog([("fuel_station", 0), ("start", 0), ("turnaround", 4), ("end", 8)], 8)
    with pytest.raises(ValueError, match="start or the end"):
        refuel_breaks([{"checkpoint_id": cp(1), "origin": "replan"}], route, cps, 10)


# ================================================================ AC(8): AR-1, AR-2

FUEL5 = [("start", 0), ("fuel_station", 1), ("fuel_station", 2), ("fuel_station", 3), ("fuel_station", 4),
         ("fuel_station", 5), ("end", 6)]


def test_ac8_s25_the_same_inputs_give_the_same_rider_profile_breaks_after_checkpoints():
    route, cps = catalog(ROUND, 8)
    first = arrange(route, cps, [1500.0, 1700.0, 1900.0, 1100.0, 2100.0, 900.0, 1300.0, 1600.0])
    second = arrange(route, cps, [1500.0, 1700.0, 1900.0, 1100.0, 2100.0, 900.0, 1300.0, 1600.0])
    assert first == second and first
    ids = {c["checkpoint_id"]: c for c in cps}
    for b in first:
        assert b["origin"] == "rider_profile" and b["purpose"] == "rest" and b["duration_s"] == 900
        c = ids[b["after_checkpoint_id"]]
        assert c["kind"] in B.RESTABLE_KINDS and 0 < c["after_seg_count"] < route["n_segments"]


def test_ac8_s41_the_turnaround_has_one_default_break_on_a_round_trip():
    route, cps = catalog(ROUND, 8)
    result = arrange(route, cps, [60.0] * 8)  # never reaches the interval
    assert at(result) == [(cp(4), 900, "rest", "rider_profile")]


def test_ac8_s41_a_rider_break_means_no_default_break():
    route, cps = catalog(ROUND, 8)
    rider = [{"after_checkpoint_id": cp(5), "duration_s": 1200, "purpose": "rest", "origin": "free_text"}]
    assert at(arrange(route, cps, [3600.0] * 8, rider=rider)) == [(cp(5), 1200, "rest", "free_text")]
    assert at(arrange(route, cps, [3600.0] * 8, rider=rider, interval=None, duration=None)) == \
        [(cp(5), 1200, "rest", "free_text")]


def test_ac8_s41_missing_settings_are_a_cq7_question():
    qs = questions(run(out(), p=profile(default_break_duration_min=None)))
    assert qs == [{"topic": "break_duration", "text": texts.TX_Q_DDUR, "options": None}]


def test_ac8_reset_after_placing_a_default_break():
    route, cps = catalog(FUEL5, 6, "one_way")
    # 30 min per segment, interval 60: due after segment 2, placed at position 2, reset; again at 4
    assert at(arrange(route, cps, [1800.0] * 6)) == [(cp(3), 900, "rest", "rider_profile"),
                                                      (cp(5), 900, "rest", "rider_profile")]


def test_ac8_reset_at_a_refuel_stop():
    route, cps = catalog(FUEL5, 6, "one_way")
    got = arrange(route, cps, [1800.0] * 6, refuel=[{"checkpoint_id": cp(2), "origin": "replan"}])
    # the refuel break at position 1 resets the sum: the defaults move to positions 3 and 5
    assert at(got) == [(cp(2), 600, "refuel", "replan"), (cp(4), 900, "rest", "rider_profile"),
                       (cp(6), 900, "rest", "rider_profile")]


def test_ac8_reset_at_a_checkpoint_that_already_has_a_break():
    layout = [("start", 0), ("fuel_station", 1), ("fuel_station", 2), ("turnaround", 3), ("fuel_station", 4),
              ("fuel_station", 5), ("end", 6)]
    route, cps = catalog(layout, 6)
    # position 2 gets a default; the turnaround's default at 3 resets the sum; the next is at 5, not 4
    assert at(arrange(route, cps, [1800.0] * 6)) == [(cp(3), 900, "rest", "rider_profile"),
                                                      (cp(4), 900, "rest", "rider_profile"),
                                                      (cp(6), 900, "rest", "rider_profile")]


def test_ac8_eta_unknown_places_no_accumulated_default_break():
    """QDA-34-05, CL-PLN-13 (4) (decision-20261121-issue34-r1-qda 2.6): AC(8) limits AR-2 only;
    the AR-1 (2) turnaround default break stays when the ETA is unknown."""
    route, cps = catalog(FUEL5, 6, "one_way")
    assert arrange(route, cps, [1800.0] * 6, status="unknown") == ()
    route, cps = catalog(ROUND, 8)  # the turnaround break of AR-1 (2) needs no accumulation
    assert at(arrange(route, cps, [1800.0] * 8, status="unknown")) == [(cp(4), 900, "rest", "rider_profile")]


def test_ac8_no_checkpoint_before_the_end_places_nothing_and_is_not_an_error():
    route, cps = catalog([("start", 0), ("end", 4)], 4, "one_way")
    assert arrange(route, cps, [7200.0] * 4) == ()


def test_ac8_the_first_breakable_checkpoint_in_travel_order_and_never_at_the_start():
    layout = [("fuel_station", 0), ("start", 0), ("fuel_station", 2), ("waypoint", 2), ("end", 4)]
    route, cps = catalog(layout, 4, "one_way")
    assert at(arrange(route, cps, [3600.0] * 4)) == [(cp(3), 900, "rest", "rider_profile")]


def test_ac8_missing_settings_when_the_defaults_apply_raise():
    route, cps = catalog(ROUND, 8)
    for interval, duration in ((None, 15), (60, None)):
        with pytest.raises(ValueError, match="CQ-7"):
            arrange(route, cps, [1800.0] * 8, interval=interval, duration=duration)


@pytest.mark.parametrize("damage", ["breaks", "rows", "route", "status", "time", "order"])
def test_ac8_an_eta_that_cannot_be_used_raises(damage):
    route, cps = catalog(FUEL5, 6, "one_way")
    header, rows = eta(route, [1800.0] * 6)
    if damage == "breaks":
        header["breaks"] = [{"after_checkpoint_id": cp(2), "duration_s": 60}]
    elif damage == "rows":
        rows = rows[:-1]
    elif damage == "route":
        header["route_id"] = "R01"
    elif damage == "status":
        header["status"] = "partial"
    elif damage == "time":
        rows[2]["typ_seg_time_s"] = float("nan")
    else:
        rows[0], rows[1] = rows[1], rows[0]
    with pytest.raises(ValueError):
        arrange_round0(rider_breaks=[], refuel_stops=[], route=route, checkpoints=cps, rest_policy="default",
                       default_break_interval_min=60, default_break_duration_min=15, refuel_duration_min=10,
                       eta_header=header, eta_segments=rows)


def test_ac8_the_output_of_compute_eta_is_accepted():
    """AR-2 takes t_k from one `pace.compute_eta` without breaks: a synthetic catalog and pace table."""
    from moto_copilot.pace import compute_eta
    route, cps = catalog(FUEL5, 6, "one_way")
    segments = [{"route_id": RID, "seg_index": k, "length_m": 25000.0, "cum_length_m": 25000.0 * (k + 1),
                 "seg_category": "C2", "end_lat": 0.0, "end_lon": 0.0} for k in range(6)]
    header = {"pace_version": "research-01", "method": "median_unweighted", "category_scheme": "curv-tercile-10-20",
              "ingest_version": "ingest-synthetic", "min_segments": 1, "n_trips": 1, "trip_ids": ["T001"],
              "margin_coeff": 0.2, "margin_basis": "default", "built_at": "2026-11-20T09:00:00+08:00"}
    categories = [{"pace_version": "research-01", "seg_category": c, "speed_kmh": 50.0, "stop_ratio": 0.0,
                   "n_segments": 3} for c in ("C1", "C2", "C3")]
    eta_header, eta_rows = compute_eta(route, segments, cps, header, categories, plan_id="P0-20261121-0800",
                                       departure_time=datetime(2026, 11, 21, 8, tzinfo=PLUS8), breaks=[],
                                       computed_at=datetime(2026, 11, 21, 7, tzinfo=PLUS8))
    got = arrange_round0(rider_breaks=[], refuel_stops=[], route=route, checkpoints=cps, rest_policy="default",
                         default_break_interval_min=60, default_break_duration_min=15, refuel_duration_min=10,
                         eta_header=eta_header, eta_segments=eta_rows)
    assert at(got) == [(cp(3), 900, "rest", "rider_profile"), (cp(5), 900, "rest", "rider_profile")]  # 30 min each


def test_ac8_arrange_does_not_change_its_inputs():
    route, cps = catalog(ROUND, 8)
    rider = [{"after_checkpoint_id": cp(5), "duration_s": 1200, "purpose": "rest", "origin": "free_text"}]
    before = copy.deepcopy((route, cps, rider))
    result = arrange(route, cps, [3600.0] * 8, rider=rider)
    result[0]["duration_s"] = 1
    assert (route, cps, rider) == before


@pytest.mark.parametrize("rider", [
    [{"after_checkpoint_id": cp(2), "duration_s": 600, "purpose": "rest", "origin": "free_text"}],     # fuel station
    [{"after_checkpoint_id": cp(1), "duration_s": 600, "purpose": "rest", "origin": "free_text"}],     # start
    [{"after_checkpoint_id": cp(5), "duration_s": 600, "purpose": "rest", "origin": "rider_profile"}],
    [{"after_checkpoint_id": cp(5), "duration_s": 0, "purpose": "rest", "origin": "free_text"}],
    [{"after_checkpoint_id": cp(5), "duration_s": 600, "purpose": "refuel", "origin": "free_text"}],
])
def test_ac8_rider_breaks_that_are_not_from_map_rider_breaks_raise(rider):
    route, cps = catalog(ROUND, 8)
    with pytest.raises((TypeError, ValueError)):
        arrange(route, cps, [1800.0] * 8, rider=rider)


# ================================================================ E-8: the results fit Plan Schema

def test_e8_understood_and_arranged_breaks_fit_a_plan_result():
    """Not a PlanResult of PLN-2 (PLN-6 builds those): the route request, the conflicts and the
    breaks produced here are put into the synthetic PlanResult of CON-2, which must still pass."""
    text = "這趟單向，回程在合成山莊休息 20 分鐘。"
    result = understood(run(out(trip_type="one_way", conflicts=(PlannerConflict("trip_type", "單向"),),
                                break_requests=(brk("LM-A", "return", text="回程在合成山莊休息 20 分鐘"),)),
                            f=form(free_text=text, trip_type="round_trip")))
    route, cps = catalog(ROUND, 8)
    rider = map_rider_breaks(result.break_requests, result.route_request, route, cps)
    breaks = arrange(route, cps, [1800.0] * 8, rider=rider)
    pr = con2.plan_result()
    ac = pr["adopted_conditions"]
    ac.update(route_request=result.route_request, conflicts=result.conflicts, breaks=list(breaks),
              refuel_stops=[], free_text=text, rest_policy=result.rest_policy)
    assert plan.validate_plan_response(pr) == []


# ================================================================ PD-PRO, PD-VOC

def test_pd_pro_requires_every_field_and_checks_values():
    with pytest.raises(TypeError):
        RiderProfile(version="v")  # no defaults
    for change in (dict(version=""), dict(reserve_pct=0), dict(reserve_pct=100), dict(reserve_pct=float("nan")),
                   dict(reserve_pct=True), dict(refuel_duration_min=0), dict(refuel_duration_min=1.5),
                   dict(refuel_duration_min=True), dict(default_break_interval_min=0),
                   dict(default_break_duration_min=2.0), dict(tank_capacity_l=0), dict(tank_capacity_l=float("inf")),
                   dict(consumption_l_per_100km=-1.0), dict(start_anchor=LM_A), dict(start_anchor="SA-1")):
        with pytest.raises((TypeError, ValueError)):
            profile(**change)
    p = profile(tank_capacity_l=None, consumption_l_per_100km=None, default_break_interval_min=None,
                default_break_duration_min=None, start_anchor=None)
    assert p.reserve_pct == 20 and p.refuel_duration_min == 10


def test_pd_voc_place_options_and_vocabulary():
    for args, kw in ((("", "landmark", "x"), {}), (("A\n", "landmark", "x"), {}), (("A" * 65, "landmark", "x"), {}),
                     (("A", "lake", "x"), {}), (("A", "landmark", ""), {}), (("A", "road", "x"), {}),
                     (("A", "landmark", "x"), dict(entries=(("E", "e"),))), (("A", "landmark", "x"), dict(aliases=("",))),
                     (("A", "road", "x"), dict(entries=(("E",),)))):
        with pytest.raises((TypeError, ValueError)):
            PlaceOption(*args, **kw)
    assert PlaceOption("A" * 64, "landmark", "x").ref_id == "A" * 64
    with pytest.raises(ValueError, match="unique"):
        PlaceVocabulary((LM_A, PlaceOption("LM-A", "landmark", "另一個")))
    with pytest.raises(ValueError, match="unique"):
        PlaceVocabulary((ROAD, PlaceOption("RD-1-N", "landmark", "合成北口")))
    with pytest.raises(ValueError):
        PlaceVocabulary((ANCHOR,))
    assert VOCAB.get("LM-A") is LM_A and VOCAB.get("RD-1-N") is None and VOCAB.get(1) is None
    assert VOCAB.landmarks == (LM_A, LM_B, LM_C)
    assert VOCAB.all_ref_ids() == {"LM-A", "LM-B", "LM-C", "RD-1", "RD-1-N", "RD-1-S"}


def test_pd_voc_the_start_anchor_must_not_reuse_a_vocabulary_ref_id():
    with pytest.raises(ValueError, match="PD-VOC"):
        run(out(), p=profile(start_anchor=PlaceOption("LM-A", "start_anchor", "合成出發錨點")))


def test_question_options_must_be_distinct():
    """CL-PLN-13 (3): twin names are now refused when the vocabulary is built (the assertion of
    the first version, a ValueError from `interpret`, is replaced; see the worklog)."""
    with pytest.raises(ValueError, match="CL-PLN-13"):
        PlaceVocabulary((LM_A, PlaceOption("LM-A2", "landmark", "合成山莊"), LM_B))
    with pytest.raises(ValueError, match="not distinct"):  # the internal assertion stays
        U._question("place", "other", "x", ["a", "a"], [1, 2])


@pytest.mark.parametrize("via,breaks", [
    pytest.param(("LM-A", "LM-C", "LM-A"), (("LM-A", "return"),), id="break-at-the-twice-listed-landmark"),
    pytest.param(("LM-A", "LM-C", "LM-A"), (("LM-C", "return"),), id="break-at-another-landmark"),
    pytest.param(("LM-A", "LM-A"), (), id="no-break"),
    pytest.param(("LM-A", "LM-A"), ((None, None),), id="break-without-a-place"),
])
def test_a_via_code_listed_twice_is_invalid_output(via, breaks):
    """CL-PLN-13 (2), R-34-5: a via code listed twice is `invalid_output` on every path (the
    first version accepted it when no break pointed at it; that assertion is replaced)."""
    text = "回程在合成山莊休息 20 分鐘"
    o = out(via=tuple(PlaceChoice(r) for r in via),
            break_requests=tuple(brk(p, d, text=text) for p, d in breaks))
    assert run(o, f=form(free_text=text)) == INVALID
    with pytest.raises(ValueError, match="distinct"):
        map_rider_breaks((), _rr(via=("LM-A", "LM-A")), *catalog(
            [("start", 0), ("waypoint", 1), ("waypoint", 2), ("turnaround", 4), ("waypoint", 6),
             ("waypoint", 7), ("end", 8)], 8))


# ================================================================ R1-34-01, CL-PLN-12: the reserved code

def test_r34_3_the_r1_p6_vocabulary_is_refused_when_it_is_built():
    """R1 4 P-6: a landmark coded `turnaround` is refused by the constructor (fixed message)."""
    with pytest.raises(ValueError, match="CL-PLN-12") as caught:
        PlaceOption("turnaround", "landmark", "Synthetic waypoint")
    assert "Synthetic waypoint" not in str(caught.value) and caught.value.__context__ is None
    with pytest.raises(ValueError, match="CL-PLN-12"):
        PlaceOption("RD-9", "road", "合成二號公路", entries=(("turnaround", "合成二號公路北口"),))
    corrupted = PlaceOption("LM-Z", "landmark", "Synthetic waypoint")
    object.__setattr__(corrupted, "ref_id", "turnaround")
    with pytest.raises(ValueError, match="CL-PLN-12"):
        PlaceVocabulary((corrupted, PlaceOption("DEST", "landmark", "Synthetic destination")))
    assert PlaceOption("Turnaround", "landmark", "x").ref_id == "Turnaround"  # exact comparison
    assert U.TURNAROUND == P.RESERVED_REF_ID == "turnaround"


def test_r34_3_a_start_anchor_coded_turnaround_is_refused():
    with pytest.raises(ValueError, match="CL-PLN-12"):
        PlaceOption("turnaround", "start_anchor", "合成出發錨點")
    anchor = PlaceOption("SA-9", "start_anchor", "合成出發錨點")
    object.__setattr__(anchor, "ref_id", "turnaround")
    with pytest.raises(ValueError, match="CL-PLN-12"):
        profile(start_anchor=anchor)
    p = profile(start_anchor=PlaceOption("SA-9", "start_anchor", "合成出發錨點"))
    object.__setattr__(p.start_anchor, "ref_id", "turnaround")
    with pytest.raises(ValueError, match="CL-PLN-12"):
        P.check_vocabulary_for_profile(VOCAB, p)
    with pytest.raises(ValueError, match="CL-PLN-12"):
        run(out(), p=p)


@pytest.mark.parametrize("trip,answers,expected", [
    pytest.param("round_trip", {0: "合成山莊", 1: texts.TX_OPT_OUTBOUND}, ("via", "LM-A", 3, "waypoint"), id="via-outbound"),
    pytest.param("round_trip", {0: "合成山莊", 1: texts.TX_OPT_RETURN}, ("via", "LM-A", 5, "waypoint"), id="via-return"),
    pytest.param("round_trip", {0: texts.TX_OPT_TURNAROUND}, ("turnaround", U.TURNAROUND, 4, "turnaround"), id="turnaround"),
    pytest.param("one_way", {0: "合成山莊"}, ("via", "LM-A", 3, "waypoint"), id="one-way-via"),
])
def test_r34_4_the_chosen_place_keeps_its_category_to_the_checkpoint(trip, answers, expected):
    """R-34-4, R-34-8 (ii): normal constructors -> clarification -> the chosen place -> the
    checkpoint of that place (a waypoint for a waypoint, the turnaround for 折返點)."""
    text = "找個地方休息 20 分鐘"
    pending = clar(run(out(trip_type=trip, break_requests=(brk(None, text=text),)), f=form(free_text=text))).pending
    done = understood(apply_answers(pending, answers))
    (b,) = done.break_requests
    kind, place, n, cp_kind = expected
    assert (b.place_kind, b.place, b.origin) == (kind, place, "clarification")
    route, cps = catalog(ROUND if trip == "round_trip" else ONE_WAY, 8, trip)
    (placed,) = map_rider_breaks(done.break_requests, done.route_request, route, cps)
    assert placed["after_checkpoint_id"] == cp(n)
    assert {c["checkpoint_id"]: c["kind"] for c in cps}[placed["after_checkpoint_id"]] == cp_kind


def test_r34_4_a_category_that_does_not_fit_its_place_is_an_internal_error_not_a_move():
    route, cps = catalog(ROUND, 8)
    for kind, place in (("turnaround", "LM-A"), ("via", U.TURNAROUND), ("lake", "LM-A"), ("via", "")):
        with pytest.raises((TypeError, ValueError)):
            BreakRequest(place_kind=kind, place=place, direction="return", duration_s=60, source_text="x",
                         origin="free_text")
    for kind, place in (("turnaround", "LM-A"), ("via", U.TURNAROUND), ("via", "LM-C"), (None, "LM-A"),
                        ("via", "哨兵-地標")):
        br = BreakRequest(place_kind="via", place="LM-A", direction="return", duration_s=60, source_text="x",
                          origin="free_text")
        object.__setattr__(br, "place_kind", kind)
        object.__setattr__(br, "place", place)
        with pytest.raises(ValueError, match="BreakRequest") as caught:  # a fixed message, no echo
            map_rider_breaks((br,), _rr(), route, cps)
        assert place not in str(caught.value) and caught.value.__context__ is None


# ================================================================ CL-PLN-13 (3): names

@pytest.mark.parametrize("options", [
    pytest.param((LM_A, PlaceOption("LM-Y", "landmark", "合成山莊")), id="two-landmarks"),
    pytest.param((LM_A, PlaceOption("RD-Y", "road", "合成山莊", entries=(("RD-Y-1", "合成北口"),))), id="landmark-and-road"),
    pytest.param((PlaceOption("RD-Y", "road", "合成二號公路", entries=(("RD-Y-1", "合成口"), ("RD-Y-2", "合成口"))),),
                 id="entries-of-one-road"),
] + [pytest.param((PlaceOption("LM-Y", "landmark", t),), id=f"name-is-fixed-{i}")
     for i, t in enumerate(sorted(P.FIXED_OPTION_TEXTS))]
  + [pytest.param((PlaceOption("RD-Y", "road", "合成二號公路", entries=(("RD-Y-1", t),)),), id=f"entry-is-fixed-{i}")
     for i, t in enumerate(sorted(P.FIXED_OPTION_TEXTS))])
def test_r34_6_vocabulary_names_must_be_distinct_and_not_fixed_options(options):
    with pytest.raises(ValueError, match="CL-PLN-13"):
        PlaceVocabulary(options)


def test_r34_6_the_fixed_option_texts_are_the_six_tx_opt_texts():
    assert P.FIXED_OPTION_TEXTS == {texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK, texts.TX_OPT_OUTBOUND,
                                    texts.TX_OPT_RETURN, texts.TX_OPT_ONE, texts.TX_OPT_ROUND}
    two_roads = PlaceVocabulary((PlaceOption("RD-Y", "road", "合成二號公路", entries=(("RD-Y-1", "北口"),)),
                                 PlaceOption("RD-Z", "road", "合成三號公路", entries=(("RD-Z-1", "北口"),))))
    assert len(two_roads.options) == 2  # entry names need only differ within one road


@pytest.mark.parametrize("name", ["合成山莊", "合成公路"] + sorted(P.FIXED_OPTION_TEXTS))
def test_r34_6_the_start_anchor_name_must_not_be_a_place_name_or_a_fixed_option(name):
    p = profile(start_anchor=PlaceOption("SA-1", "start_anchor", name))
    with pytest.raises(ValueError, match="CL-PLN-13"):
        P.check_vocabulary_for_profile(VOCAB, p)
    with pytest.raises(ValueError, match="CL-PLN-13"):
        run(out(), p=p)  # interpret calls it first


def test_r34_6_check_vocabulary_for_profile():
    assert P.check_vocabulary_for_profile(VOCAB, profile()) is None
    assert P.check_vocabulary_for_profile(VOCAB, profile(start_anchor=None)) is None
    for args in ((list(VOCAB.options), profile()), (VOCAB, None)):
        with pytest.raises(TypeError):
            P.check_vocabulary_for_profile(*args)
    with pytest.raises(ValueError, match="PD-VOC"):
        P.check_vocabulary_for_profile(VOCAB, profile(start_anchor=PlaceOption("LM-A", "start_anchor", "合成錨點")))
    changed = PlaceVocabulary((PlaceOption("LM-Q", "landmark", "合成甲"), PlaceOption("LM-R", "landmark", "合成乙")))
    object.__setattr__(changed.options[1], "name", "合成甲")
    with pytest.raises(ValueError, match="CL-PLN-13"):
        P.check_vocabulary_for_profile(changed, profile())
    moved = PlaceVocabulary((PlaceOption("LM-Q", "landmark", "合成甲"),))
    object.__setattr__(moved.options[0], "ref_id", "LM-S")
    with pytest.raises(ValueError, match="changed"):
        P.check_vocabulary_for_profile(moved, profile())
    assert "check_vocabulary_for_profile" in P.__all__


# ================================================================ R1-34-02, CL-PLN-14: reprs

def test_r34_7_no_pd_io_or_intermediate_repr_shows_an_unchecked_string():
    s = "哨兵字串-R34"
    ev = _ev("EV-DUSK")
    ev["coverage"] = s
    things = [
        PlaceChoice(s), DestinationChoice(s, s), brk(s, text=s), PlannerConflict("plan_date", s),
        out(origin=PlaceChoice(s), destination=DestinationChoice(s, s), via=(PlaceChoice(s),), route_text=s,
            unresolved_names=(s,), break_requests=(brk(s, text=s),), conflicts=(PlannerConflict("trip_type", s),),
            refuel_requests=(s,)),
        T.UnderstandForm(trip_type=None, plan_date=s, earliest_departure=s, latest_arrival=s, start_fuel_pct=1.0,
                         has_target_gpx=False),
        BreakRequest(place_kind="via", place=s, direction=None, duration_s=60, source_text=s, origin="free_text"),
        T.ReplanCandidate(departure=s, plan_status="FEASIBLE", fail_rules=(), unknown_rules=(), eta_safe_end=s),
        T.ReplanCheckpoint(checkpoint_id=s, kind="waypoint", label=s, leg="outbound", distance_km=s),
        T.ReplanBreak(checkpoint_id=s, duration_min=1, purpose="rest", origin="replan", changeable=True),
        T.ReplanRefuelStop(checkpoint_id=s, origin="replan", changeable=True),
        T.ReplanChange(kind="remove_break", checkpoint_id=s, to_duration_min=None),
        T.ExplainInput(plan_status="FEASIBLE", departure=s, eta_typ=s, eta_safe=s, time_limit=s, margin_min=s,
                       distance_km=s, road_names=(s,), refuel_names=(s,), unknown_rules=(), deadline_label=s,
                       trip_type_label=s),
        T.ExplainOutput(s), T.DuskInput(DUSK_AT, None, ev), T.RoadEventsInput(True, ((s, "closure"),), None),
        T.Rule3Input(lambda ctx: {}, None), T.StationInputs([], s, {}, None),
    ]
    things.append(T.ReplanInput(round_index=0, trip_type="one_way", deadline_label=s, candidates=[things[7]],
                                checkpoints=[things[8]], breaks=[things[9]], refuel_stops=[things[10]],
                                refuel_duration_min=10))
    things.append(T.ReplanOutput([things[11]]))
    for thing in things:
        assert s not in repr(thing), type(thing).__name__
    text = f"{s} 找個地方休息一下"
    result = run(out(break_requests=(brk(None, minutes=None, text=f"{s} 找個地方休息一下"),)), f=form(free_text=text))
    pending = clar(result).pending
    assert all(s not in repr(x) for x in (result, pending, *pending._drafts, *pending._questions))


def test_n34_01_a_step_failure_with_a_deleted_field_is_invalid_output():
    for name in ("step", "reason"):
        broken = StepFailure("understand", "refusal")
        object.__delattr__(broken, name)
        assert run(broken) == INVALID


# ================================================================ PD-IO

def test_pd_io_step_failure_and_the_lm9_shapes():
    for args in (("plan", "refusal"), ("understand", "timeout"), (1, "refusal")):
        with pytest.raises((TypeError, ValueError)):
            StepFailure(*args)
    for kw in (dict(duration_min=0), dict(duration_min=601), dict(duration_min=True), dict(duration_min=1.0),
               dict(direction="both"), dict(place=1), dict(source_text=None)):
        values = dict(place="LM-A", direction=None, duration_min=10, source_text="x")
        values.update(kw)
        with pytest.raises((TypeError, ValueError)):
            PlannerBreakRequest(**values)
    for kw in (dict(trip_type="loop"), dict(rest_policy="never"), dict(via=(("LM-A",),)), dict(via="LM-A"),
               dict(conflicts=(PlannerConflict("trip_type", "x"), "x")), dict(origin="SA-1")):
        with pytest.raises((TypeError, ValueError)):
            out(**kw)
    with pytest.raises(ValueError):
        PlannerConflict("target_gpx_ref", "x")  # LM-9: not a Planner conflict field
    assert out(via=[PlaceChoice("LM-A")]).via == (PlaceChoice("LM-A"),)
    assert T.understand_output_problem(out()) is False and T.understand_output_problem(None) is True


def test_pd_io_replan_and_explain_shapes():
    T.ReplanChange(kind="add_break", checkpoint_id=cp(3), to_duration_min=10)
    T.ReplanChange(kind="remove_break", checkpoint_id=cp(3), to_duration_min=None)
    for kw in (dict(kind="add_break", to_duration_min=None), dict(kind="remove_break", to_duration_min=10),
               dict(kind="move_break", to_duration_min=None), dict(kind="add_break", to_duration_min=601)):
        with pytest.raises((TypeError, ValueError)):
            T.ReplanChange(checkpoint_id=cp(3), **kw)
    assert T.ReplanOutput([]).changes == ()
    T.ExplainOutput("計畫狀態：FEASIBLE。")
    for text in ("", "字" * 601, None):
        with pytest.raises((TypeError, ValueError)):
            T.ExplainOutput(text)
    rc = T.RuleCode(4, "R4_NO_SOURCE")
    with pytest.raises(ValueError):
        T.RuleCode(4, "R3_UNMAPPED")
    ex = T.ExplainInput(plan_status="CONDITIONAL", departure="08:00", eta_typ="12:00", eta_safe="12:30",
                        time_limit="17:00", margin_min="270", distance_km="84.0", road_names=["台 9 線"],
                        refuel_names=[], unknown_rules=[rc], deadline_label="最晚回到出發點時間", trip_type_label="來回")
    assert ex.road_names == ("台 9 線",)
    cand = T.ReplanCandidate(departure="08:00", plan_status="INFEASIBLE", fail_rules=[T.RuleCode(1, "R1_OVER_LATEST_ARRIVAL")],
                             unknown_rules=[], eta_safe_end="17:30")
    ri = T.ReplanInput(round_index=0, trip_type="round_trip", deadline_label="最晚回到出發點時間", candidates=[cand],
                       checkpoints=[T.ReplanCheckpoint(checkpoint_id=cp(3), kind="waypoint", label="合成山莊", leg="outbound",
                                                       distance_km="12.3")],
                       breaks=[T.ReplanBreak(checkpoint_id=cp(3), duration_min=20, purpose="rest", origin="free_text",
                                             changeable=False)],
                       refuel_stops=[], refuel_duration_min=10)
    assert type(ri.candidates) is tuple
    T.UnderstandInput(free_text=TEXT, form=T.UnderstandForm(trip_type=None, plan_date="2026-11-21",
                                                            earliest_departure="08:00", latest_arrival="17:00",
                                                            start_fuel_pct=80.0, has_target_gpx=False),
                      vocabulary=list(VOCAB.options), start_anchor=ANCHOR)
    with pytest.raises(ValueError):
        T.UnderstandInput(free_text=TEXT, form=T.UnderstandForm(trip_type=None, plan_date="2026-11-21",
                                                                earliest_departure="08:00", latest_arrival="17:00",
                                                                start_fuel_pct=80.0, has_target_gpx=False),
                          vocabulary=[ANCHOR], start_anchor=None)


def test_pd_io_planner_steps_is_a_protocol_a_fake_can_implement():
    class FakePlanner:
        calls = 0

        def understand(self, request):
            FakePlanner.calls += 1
            return out()

        def replan(self, request):
            return StepFailure("replan", "not_configured")

        def explain(self, request):
            return StepFailure("explain", "not_configured")

    planner = FakePlanner()
    result = run(planner.understand(None))
    assert type(result) is Understood and FakePlanner.calls == 1
    assert {"understand", "replan", "explain"} <= set(dir(T.PlannerSteps))


# ================================================================ PD-INJ, TL-1 to TL-5

def _ev(evidence_id, source_type="snapshot"):
    row = next(copy.deepcopy(e) for e in con2._evidence() if e["evidence_id"] == "EV-DUSK")
    row["evidence_id"] = evidence_id
    row["source_type"] = source_type
    row["simulated"] = source_type == "simulated"
    row["snapshot_at"] = "2026-11-20T09:00:00+08:00" if source_type == "snapshot" else None
    row["fetched_at"] = "2026-11-20T09:00:00+08:00" if source_type == "live_api" else None
    assert plan.validate_evidence(row) == [], row
    return row


DUSK_AT = datetime(2026, 11, 21, 17, 30, tzinfo=PLUS8)


def test_tl1_dusk_input():
    assert T.DuskInput(DUSK_AT, None, _ev("EV-DUSK")).civil_dusk == DUSK_AT
    assert T.DuskInput(None, "NO_SOURCE", None).unknown_class == "NO_SOURCE"
    for args in ((None, None, None), (None, "OUT_OF_COVERAGE", None), (DUSK_AT, "SOURCE_ERROR", None),
                 (datetime(2026, 11, 21, 17), None, None), (DUSK_AT, None, _ev("EV-STATION")),
                 (DUSK_AT, None, {"evidence_id": "EV-DUSK"})):
        with pytest.raises((TypeError, ValueError)):
            T.DuskInput(*args)


def test_tl2_station_inputs_copy_and_hours():
    station = {"station_ref": "ST-1", "name": "合成加油站", "lat": 0.5, "lon": 0.5, "on_freeway": False}
    hours = {"ST-1": [(datetime(2026, 11, 21, 6, tzinfo=PLUS8), datetime(2026, 11, 21, 22, tzinfo=PLUS8))],
             "ST-2": None, "ST-3": []}
    s = T.StationInputs([station], "station-snap-1", hours, _ev("EV-STATION"))
    station["name"] = "changed"
    fresh = s.fresh_stations()
    assert type(fresh) is list and type(fresh[0]) is dict and fresh[0]["name"] == "合成加油站"
    fresh[0]["name"] = "again"
    assert s.fresh_stations()[0]["name"] == "合成加油站" and fresh is not s.fresh_stations()
    assert s.hours["ST-2"] is None and s.hours["ST-3"] == ()
    assert "0.5" not in repr(s)
    end = datetime(2026, 11, 21, 6, tzinfo=PLUS8)
    for bad in ({"ST-1": [(end, end)]}, {"ST-1": [(datetime(2026, 11, 21, 6), end)]}, {"ST-1": "06-22"},
                {1: None}, []):
        with pytest.raises((TypeError, ValueError)):
            T.StationInputs([station], "v", bad, None)
    with pytest.raises((TypeError, ValueError)):
        T.StationInputs([station], "", {}, None)
    with pytest.raises(TypeError):
        T.StationInputs(("ST-1",), "v", {}, None)


def test_tl3_road_events_input():
    assert T.RoadEventsInput(False, (), None).events == ()
    assert T.RoadEventsInput(True, [("EV1", "closure")], _ev("EV-ROAD", "simulated")).events == (("EV1", "closure"),)
    for args in ((False, [("EV1", "closure")], None), (False, (), _ev("EV-ROAD")), (True, [("EV1", "jam")], None),
                 (True, [("", "closure")], None), ("yes", (), None), (True, [("EV1",)], None)):
        with pytest.raises((TypeError, ValueError)):
            T.RoadEventsInput(*args)


def test_tl4_rule3_input_has_no_default_and_the_context_is_a_copy():
    with pytest.raises(TypeError):
        T.Rule3Input()  # pylint: disable=no-value-for-parameter
    with pytest.raises(TypeError):
        T.Rule3Input(None, None)
    r3 = T.Rule3Input(lambda ctx: {}, _ev("EV-FORECAST"))
    with pytest.raises(ValueError):
        T.Rule3Input(lambda ctx: {}, _ev("EV-DUSK"))
    route, cps = catalog(ROUND, 8)
    segments = [{"seg_index": 0, "end_lat": 0.123456, "end_lon": 0.654321}]
    ctx = T.Rule3Context(route, segments, cps, {"status": "ok"}, [], "round_trip", DAY)
    segments[0]["end_lat"] = 9.0
    assert ctx.route_segments[0]["end_lat"] == 0.123456 and "0.123456" not in repr(ctx)
    assert callable(r3.evaluate)


def test_tl5_check_tool_evidence_refuses_live_api_in_snapshot_mode():
    dusk = T.DuskInput(DUSK_AT, None, _ev("EV-DUSK", "live_api"))
    stations = T.StationInputs([], "v", {}, None)
    road = T.RoadEventsInput(False, (), None)
    r3 = T.Rule3Input(lambda ctx: {}, None)
    assert T.check_tool_evidence("live", dusk, stations, road, r3) is None
    with pytest.raises(ValueError, match="live_api"):
        T.check_tool_evidence("snapshot", dusk, stations, road, r3)
    assert T.check_tool_evidence("snapshot", T.DuskInput(DUSK_AT, None, _ev("EV-DUSK")), stations, road, r3) is None
    with pytest.raises(ValueError):
        T.check_tool_evidence("offline", dusk, stations, road, r3)
    with pytest.raises(TypeError):
        T.check_tool_evidence("live", None, stations, road, r3)


def _adopted(source="routing"):
    from moto_copilot.routing import AdoptedRoute
    if source == "routing":
        return AdoptedRoute(route_id=RID, route_source="routing", trip_type="round_trip", snapshot_id=con2.SNAP,
                            target_gpx_ref=None, turnaround_m=None, turnaround_source=None, legs=())
    return AdoptedRoute(route_id="RG-0a1b2c3d4e", route_source="target_gpx", trip_type="one_way", snapshot_id=None,
                        target_gpx_ref=GPX_REF, turnaround_m=None, turnaround_source=None, legs=())


def test_pd_inj_resolved_route_and_pace_inputs():
    snapshot = {"snapshot_id": con2.SNAP, "legs": [{"shape": "secret-polyline-0.123456"}]}
    r = T.ResolvedRoute(_adopted(), snapshot, {"outbound": [{"name": "合成山莊", "lat": 0.1, "lon": 0.2}]})
    assert repr(r) == f"ResolvedRoute(route_id={RID!r}, route_source='routing')"
    assert T.ResolvedRoute(_adopted("target_gpx"), None, None).waypoints is None
    for args in ((_adopted(), None, {}), (_adopted(), snapshot, None), (_adopted("target_gpx"), snapshot, None),
                 (_adopted(), {"snapshot_id": "SN-ffffffffff"}, {}), ("route", None, None)):
        with pytest.raises((TypeError, ValueError)):
            T.ResolvedRoute(*args)
    pace = T.PaceInputs({"pace_version": "research-01"}, [{"seg_category": "C1"}], {"T001": [(0.123456, 0.654321)]})
    assert "0.123456" not in repr(pace) and type(pace.categories) is tuple
    for args in (([], [], {}), ({}, [1], {}), ({}, [], [("T001", [])]), ({}, [], {1: []})):
        with pytest.raises(TypeError):
            T.PaceInputs(*args)


# ================================================================ no echo, no chain, reprs (DD-CON-2)

SENTINEL = "哨兵字串-QX7"


def test_errors_and_reprs_do_not_echo_the_trip_description_or_values():
    text = f"{SENTINEL} 回程在合成山莊休息一下"
    f = form(free_text=text)
    result = run(out(break_requests=(brk("LM-A", "return", minutes=None, text=f"{SENTINEL} 回程在合成山莊休息一下"),)), f=f)
    c = clar(result)
    for thing in (c, c.pending, out(route_text=SENTINEL), brk("LM-A", text=SENTINEL),
                  BreakRequest(place_kind="via", place="LM-A", direction=None, duration_s=60, source_text=SENTINEL,
                               origin="free_text"),
                  PlannerConflict("trip_type", SENTINEL), RefuelUnsupported((SENTINEL,)), BreakBlocked((SENTINEL,)),
                  T.UnderstandInput(free_text=SENTINEL, form=T.UnderstandForm(
                      trip_type=None, plan_date="2026-11-21", earliest_departure="08:00", latest_arrival="17:00",
                      start_fuel_pct=80.0, has_target_gpx=False), vocabulary=(), start_anchor=None)):
        assert SENTINEL not in repr(thing), type(thing)
    done = apply_answers(c.pending, {0: 20})
    assert SENTINEL not in repr(done)
    for call in (lambda: apply_answers(c.pending, {0: SENTINEL}),
                 lambda: apply_answers(c.pending, {1: SENTINEL}),
                 lambda: PlaceOption(SENTINEL + "\n", "landmark", "x"),
                 lambda: PlaceOption("A", SENTINEL, "x"),
                 lambda: profile(version=SENTINEL * 0),
                 lambda: StepFailure("understand", SENTINEL),
                 lambda: T.RuleCode(1, SENTINEL),
                 lambda: T.DuskInput(None, SENTINEL, None),
                 lambda: run(out(), f=form(free_text=f"{SENTINEL} 合成路 12 號"))):
        with pytest.raises((TypeError, ValueError)) as caught:
            call()
        assert SENTINEL not in str(caught.value) and SENTINEL not in repr(caught.value.args)
        assert caught.value.__cause__ is None and caught.value.__context__ is None


def test_the_route_not_resolved_and_understood_reads_are_copies():
    text = "去合成村。"
    r = run(out(unresolved_names=("合成村",)), f=form(free_text=text))
    r.route_request["via"].clear()
    assert r.route_request["via"] and "合成村" not in repr(r)
    u = understood(run(out()))
    u.route_request["origin"]["name"] = "x"
    assert u.route_request["origin"]["name"] == "合成出發錨點"
    c = clar(run(out(origin=None)))
    c.request["questions"].clear()
    assert c.request["questions"]


def test_interpret_checks_its_arguments():
    for kw in (dict(form=None), dict(vocabulary=list(VOCAB.options)), dict(profile=None), dict(request_id=""),
               dict(request_id="x" * 65)):
        args = dict(form=form(), vocabulary=VOCAB, profile=profile(), request_id="REQ-1")
        args.update(kw)
        with pytest.raises((TypeError, ValueError)):
            interpret(out(), **args)
    with pytest.raises(ValueError, match="check_form"):
        run(out(), f=form(start_fuel_pct=None))


# ================================================================ AC(9): E-9 isolation

FORBIDDEN_STDLIB = {"logging", "os", "pathlib", "io", "shutil", "tempfile", "socket", "ssl", "urllib", "http",
                    "ftplib", "smtplib", "subprocess", "importlib", "builtins", "pickle", "shelve", "sqlite3",
                    "glob", "fileinput", "asyncio", "multiprocessing", "sys", "ctypes", "threading"}
FORBIDDEN_NAMES = {"open", "print", "exec", "eval", "compile", "__import__", "breakpoint", "input", "globals",
                   "locals", "vars"}
FORBIDDEN_ATTRIBUTES = {"write", "write_text", "write_bytes", "writelines", "open", "mkdir", "makedirs", "unlink",
                        "remove", "rename", "touch", "import_module", "basicConfig", "getLogger", "environ",
                        "getenv", "putenv"}
# DD-PLN-3 as used by PLN-2: `plan`, the planner modules, and only `AdoptedRoute` / `RouteFailure`
# of `routing` (imported inside a function or under TYPE_CHECKING).
PLN2_ALLOWED_PROJECT = ("moto_copilot.plan", "moto_copilot.planner.form", "moto_copilot.planner.guard",
                        "moto_copilot.planner.profile", "moto_copilot.planner.types",
                        "moto_copilot.planner.understand", "moto_copilot.routing.AdoptedRoute",
                        "moto_copilot.routing.RouteFailure", "moto_copilot.kb.store")
LLM_OR_HTTP = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "http", "urllib", "socket", "ssl",
               "moto_copilot.planner.llm")


def _imports(source: str, module: str) -> list[str]:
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
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in PLN2_ALLOWED_PROJECT):
                bad.append(name)
        elif top in FORBIDDEN_STDLIB or top not in sys.stdlib_module_names:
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


def test_e9_the_import_checker_catches_what_it_must():
    source = ("from ..plan import texts\nfrom .types import BreakRequest\nfrom ..routing import AdoptedRoute\n"
              "from ..routing import get_route\nfrom .. import routes, pace, validator\nfrom .llm import steps\n"
              "import anthropic, httpx, os, logging\nx = open('f')\nprint(os.environ)\n")
    names = _imports(source, "moto_copilot.planner.breaks")
    assert sorted(_violations(names)) == sorted(["moto_copilot.routing.get_route", "moto_copilot.routes",
                                                 "moto_copilot.pace", "moto_copilot.validator",
                                                 "moto_copilot.planner.llm.steps", "anthropic", "httpx", "os",
                                                 "logging"])
    assert sorted(_io_violations(source)) == [".environ", "open", "print"]


@pytest.mark.parametrize("filename", PLN2_FILES)
def test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows(filename):
    source = (PLANNER_DIR / filename).read_text(encoding="utf-8")
    names = _imports(source, f"moto_copilot.planner.{filename[:-3]}")
    assert names, filename
    assert _violations(names) == [], filename
    assert _io_violations(source) == [], filename
    assert not any(n == f or n.startswith(f + ".") for n in names for f in LLM_OR_HTTP), filename


@pytest.mark.parametrize("filename", PLN2_FILES)
def test_e7_wording(filename):
    source = (PLANNER_DIR / filename).read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == [], filename
    lowered = source.lower()
    for phrase in ("percentile", "p90", "official warning", "google", "only on your", "only on the user",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee"):
        assert phrase not in lowered, (filename, phrase)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


@pytest.mark.parametrize("path", [f"src/moto_copilot/planner/{name}" for name in PLN2_FILES]
                         + ["tests/test_planner_pln2.py"])
def test_lf_line_endings(path):
    """The committed bytes are LF (R1-34-03). The check reads Git, not the checkout, so it holds
    in a checkout with `core.autocrlf=true` (CRLF in the working tree): for a tracked file, the
    index entry must be `i/lf` (`git ls-files --eol`) and its blob (`git show :<path>`) must have
    no CR; the working tree may only have the CRLF that the checkout added (no lone CR). A file
    that is not tracked yet is checked on its working-tree bytes, which are what `git add` will
    take; it is never skipped. Any other Git failure fails the test."""
    working = (ROOT / path).read_bytes()
    assert b"\r" not in working.replace(b"\r\n", b"\n"), "a lone CR in the working tree"
    tracked = _git("ls-files", "--error-unmatch", "--", path)
    if tracked.returncode != 0:
        assert tracked.returncode == 1 and b"did not match" in tracked.stderr, tracked.stderr
        assert b"\r" not in working, "a file that is not tracked yet must be LF"
        return
    eol = _git("ls-files", "--eol", "--", path)
    assert eol.returncode == 0 and eol.stdout.split()[0] == b"i/lf", eol.stdout
    blob = _git("show", f":{path}")
    assert blob.returncode == 0 and blob.stdout and b"\r" not in blob.stdout


def _fresh(code: str) -> dict:
    full = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "before = set(sys.modules)\n" + code +
            "print(json.dumps({'isolated': sys.flags.isolated, 'all': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", full], capture_output=True, text=True, check=True, cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    return report


def test_e9_python_isolated_import_of_the_package():
    report = _fresh("import moto_copilot.planner\n")
    assert "anthropic" not in report["all"]
    assert not any(n.startswith("moto_copilot.planner.llm") for n in report["all"])


def test_e9_python_isolated_pln2_modules_load_no_llm_and_no_routing():
    report = _fresh(
        "import moto_copilot.planner.types, moto_copilot.planner.profile\n"
        "import moto_copilot.planner.understand, moto_copilot.planner.breaks\n")
    loaded = report["all"]
    assert {"moto_copilot.planner.types", "moto_copilot.planner.understand", "moto_copilot.planner.breaks"} <= set(loaded)
    assert "anthropic" not in loaded
    assert not any(n.startswith("moto_copilot.planner.llm") for n in loaded)
    for name in ("moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace", "moto_copilot.validator",
                 "moto_copilot.sources", "urllib.request", "http.client", "socket", "ssl"):
        assert name not in loaded, name


def test_e9_python_isolated_a_full_interpretation_loads_no_llm():
    report = _fresh(
        "from datetime import date, datetime, timedelta, timezone\n"
        "from moto_copilot.planner.form import PlanForm\n"
        "from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary, RiderProfile\n"
        "from moto_copilot.planner import types as T, understand as U\n"
        "z = timezone(timedelta(hours=8))\n"
        "f = PlanForm(plan_date=date(2026, 11, 21), earliest_departure=datetime(2026, 11, 21, 8, tzinfo=z),"
        " latest_arrival=datetime(2026, 11, 21, 17, tzinfo=z), start_fuel_pct=50.0, trip_type=None,"
        " free_text='去合成湖', target_gpx_ref=None, target_gpx_turnaround_km=None, data_mode='live')\n"
        "v = PlaceVocabulary((PlaceOption('LM-B', 'landmark', '合成湖'),))\n"
        "p = RiderProfile(version='v', tank_capacity_l=None, consumption_l_per_100km=None, reserve_pct=20,"
        " refuel_duration_min=10, default_break_interval_min=90, default_break_duration_min=15,"
        " start_anchor=None)\n"
        "o = T.UnderstandOutput(trip_type='one_way', origin=None, destination=T.DestinationChoice('LM-B', None),"
        " via=(), route_text=None, unresolved_names=(), break_requests=(), rest_policy='default', conflicts=(),"
        " refuel_requests=())\n"
        "r = U.interpret(o, form=f, vocabulary=v, profile=p, request_id='REQ-1')\n"
        "assert type(r) is T.Clarification\n")
    assert "anthropic" not in report["all"]
    assert not any(n.startswith("moto_copilot.planner.llm") for n in report["all"])


# CL-PLN-11 point 2: the request side of HTTP, LLM clients, `experiments` and the LLM part of the
# planner; plus the packages of DD-PLN-3 that no PLN-2 module uses at import time.
CL_PLN_11_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request",
                       "http.client", "socket", "ssl", "experiments", "moto_copilot.planner.llm")
PLN2_NOT_LOADED = ("moto_copilot.routing", "moto_copilot.routes", "moto_copilot.pace", "moto_copilot.validator",
                   "moto_copilot.sources")


@pytest.mark.parametrize("module", [name[:-3] for name in PLN2_FILES])
def test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation(module):
    """CL-PLN-11 point 2, one fresh `python -I -c "import moto_copilot.planner.<module>"` per new
    module. The package is not installed, so the child puts `src` on `sys.path` itself before the
    import (`-I` leaves neither the script directory nor the current directory on it). The child
    reports `sys.flags.isolated` and its `sys.modules`; no forbidden module (or submodule) may be
    there."""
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
    for name in CL_PLN_11_FORBIDDEN + PLN2_NOT_LOADED:
        assert not any(n == name or n.startswith(name + ".") for n in loaded), (module, name)


def test_the_pln1_package_exports_are_unchanged():
    """BLOCKED-34-1: `planner/__init__.py` is not changed by PLN-2 (see the worklog)."""
    import moto_copilot.planner as pkg
    assert not hasattr(pkg, "interpret")
    assert dataclasses.is_dataclass(U.Understood)
