"""WX-3 (Issue #66; SPEC-WX v1 section 6.3 (5) to (7)): the planner side of the per-segment weather:
`Rule3Input.weather` and `Rule3Input.area_evidence` (`planner.types`), the cross-check of the weather
in the evaluation (`planner.evaluate`), and `EV-AREA` in the PlanResult (`planner.run`).

Everything is synthetic (H-2): the routes, the pace table, the stations and the scripted Planner are
the synthetic ones of tests/test_planner_pln3.py and tests/test_integration_pln.py (positions made
by formula a few kilometres from 0 deg N, 0 deg E, open ocean). The weather provider below is a
stand-in written here: it makes up rain probabilities per segment and fills the WeatherSegment
fields from the very `Rule3Context` it is given; it is not WX-4's product provider and no forecast
or boundary file is read. No test opens a network connection, reads `data/` or `.env`, or creates an
LLM client. The results show what the program does with these synthetic inputs only.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import socket
import subprocess
import sys
import types

import pytest

import test_integration_pln as I
import test_plan_con1 as con1
import test_planner_pln3 as pln3
from moto_copilot import plan
from moto_copilot.plan import tables, texts
from moto_copilot.planner import evaluate as E
from moto_copilot.planner import types as T
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import Rule3Input, check_tool_evidence
from moto_copilot.validator import judge_rule3, make_rule_result

SRC_DIR = con1.SRC_DIR
VALIDATOR_DIR = SRC_DIR / "moto_copilot" / "validator"
RULE3_PY = VALIDATOR_DIR / "rule3.py"
# SHA-256 of validator/rule3.py (CRLF -> LF) at the start of WX-3 (HEAD a9dadf6); WX-3 AC(6) and
# SPEC-WX section 6.0 forbid changing it.
RULE3_PY_SHA256 = "cb1b3482ac6be7befb7b7be6b1ac0b78da5776cfdd14c656b6d818ec58cb1bc9"

ev, at, DAY = pln3.ev, pln3.at, pln3.DAY
SECRET = "SECRET-WX3 24.1234, 120.5678 /home/rider/ride.gpx"
PERIOD = ("2026-11-22T06:00:00+08:00", "2026-11-22T18:00:00+08:00")


# ================================================================ no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_CLIENTS: list[int] = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a WX-3 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    _CLIENTS.clear()
    yield
    assert _CLIENTS == [], "an anthropic.Anthropic client was created"


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ the synthetic weather provider

_CODES = {"PASS": ("R3_NO_ALERT_IN_RANGE", None), "FAIL": ("R3_ALERT_IN_RANGE", None),
          "UNKNOWN": ("R3_FORECAST_UNAVAILABLE", "SOURCE_ERROR")}


def outbound_count(context) -> int | None:
    if context.trip_type == "one_way":
        return None
    return next(c["after_seg_count"] for c in context.checkpoints if c["kind"] == "turnaround")


class WeatherWorld:
    """A stand-in rule 3 provider. `pop(i, n)` is segment i's made-up rain probability (an int or
    None). `evaluate` and `weather` compute from the same context; `tamper(weather, context)` and
    `result` change what is returned, to make the cross-check's cases."""

    def __init__(self, pop=None, *, tamper=None, result=None, k_shift=0, raise_in=None,
                 evidence_ids=("EV-FORECAST", "EV-AREA")):
        self.pop = pop if pop is not None else (lambda i, n: 10)
        self.evidence_ids = list(evidence_ids)
        self.tamper, self.result, self.k_shift, self.raise_in = tamper, result, k_shift, raise_in
        self.calls: list[tuple[str, object]] = []

    def _computed(self, context):
        n = len(context.route_segments)
        rows = {row["seg_index"]: row for row in context.eta_segments}
        unknown = context.eta_header["status"] == "unknown"
        pops = [None if unknown else self.pop(i, n) for i in range(n)]
        classes = [None if p is None else tables.pop_class_of(p) for p in pops]
        k = outbound_count(context)
        if k is not None:
            k += self.k_shift
        outcome = judge_rule3([s["cum_length_m"] for s in context.route_segments], context.trip_type,
                              classes, k)
        segments = []
        for i, p in enumerate(pops):
            has = p is not None
            segments.append({
                "seg_index": i, "arrival_typ": rows[i]["eta_typ"], "arrival_safe": rows[i]["eta_safe"],
                "pop_pct": p, "pop_class": classes[i],
                "forecast_period_start": PERIOD[0] if has else None,
                "forecast_period_end": PERIOD[1] if has else None,
                "forecast_resolution_h": 12 if has else None,
                "in_rule3_range": outcome.in_range[i],
                "evidence_id": "EV-FORECAST" if has else None})
        return segments, outcome

    def evaluate(self, context):
        self.calls.append(("evaluate", context))
        if self.raise_in == "evaluate":
            raise RuntimeError(SECRET)
        if self.result is not None:
            return copy.deepcopy(self.result)
        _, outcome = self._computed(context)
        if context.eta_header["status"] == "unknown":
            code, cls = "R3_ETA_UNKNOWN", "UPSTREAM_UNKNOWN"
            reason = texts.TX_REASON[code].format(eta_unknown_detail="合成的細節")
        else:
            code, cls = _CODES[outcome.result]
            reason = texts.TX_REASON[code]
        return make_rule_result(3, code, reason, self.evidence_ids, cls)

    def weather(self, context):
        self.calls.append(("weather", context))
        if self.raise_in == "weather":
            raise RuntimeError(SECRET)
        segments, _ = self._computed(context)
        if self.tamper is not None:
            segments = self.tamper(segments, context)
        return segments


def rule3_of(world: WeatherWorld, *, area=True, forecast=True) -> Rule3Input:
    return Rule3Input(world.evaluate, ev("EV-FORECAST") if forecast else None, weather=world.weather,
                      area_evidence=ev("EV-AREA") if area else None)


@pytest.fixture
def one_way(tmp_path):
    resolved = pln3.routing_resolved(tmp_path, "one_way")
    return resolved, pln3.prepared_of(resolved)


round_trip = pln3.round_trip


def first_failure(prepared) -> str:
    return texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_RULES.format(time="06:00"))


def assert_refused(prepared, world: WeatherWorld) -> None:
    """WX-3 (6): a weather that does not agree gives no candidate (EV-8, the PLN-3 handling)."""
    result = pln3.run(prepared, rule3=rule3_of(world))
    assert result.candidates == [] and result.candidates_evaluated == 0
    assert result.failure == first_failure(prepared)
    assert result.recommended is None and not result.completed
    assert "SECRET" not in result.failure and "24.1234" not in repr(result)


# ================================================================ scope (5), planner.types: Rule3Input

def test_rule3_input_keeps_its_two_argument_form_and_the_new_fields_default_to_none():
    r3 = Rule3Input(lambda ctx: {}, ev("EV-FORECAST"))
    assert r3.weather is None and r3.area_evidence is None
    assert Rule3Input(lambda ctx: {}, None).weather is None
    assert [f.name for f in T.Rule3Input.__dataclass_fields__.values()] == [
        "evaluate", "evidence", "weather", "area_evidence"]
    with pytest.raises(TypeError):
        Rule3Input()  # pylint: disable=no-value-for-parameter
    with pytest.raises(TypeError):
        Rule3Input(lambda ctx: {})  # `evidence` still has no default (TL-4)


def test_rule3_input_checks_weather_and_area_evidence():
    world = WeatherWorld()
    r3 = rule3_of(world)
    assert r3.weather == world.weather and r3.area_evidence == ev("EV-AREA")
    for bad in ("weather", 3, [world.weather]):
        with pytest.raises(TypeError):
            Rule3Input(world.evaluate, None, weather=bad)
    for bad in (ev("EV-FORECAST"), ev("EV-DUSK")):              # TL-5: the code of its own source
        with pytest.raises(ValueError):
            Rule3Input(world.evaluate, None, area_evidence=bad)
    broken = ev("EV-AREA")
    broken["snapshot_at"] = None                                  # fails plan.validate_evidence
    with pytest.raises(ValueError):
        Rule3Input(world.evaluate, None, area_evidence=broken)
    with pytest.raises(TypeError):
        Rule3Input(world.evaluate, None, area_evidence=[ev("EV-AREA")])
    given = ev("EV-AREA")
    r3 = Rule3Input(world.evaluate, None, area_evidence=given)
    given["coverage"] = SECRET
    assert r3.area_evidence["coverage"] == "合成的涵蓋範圍"          # a deep copy (TL-5)
    with pytest.raises(AttributeError):
        r3.area_evidence = None  # frozen
    assert repr(r3) == "Rule3Input(has_evidence=False, has_weather=False, has_area_evidence=True)"
    assert repr(rule3_of(world)) == ("Rule3Input(has_evidence=True, has_weather=True, "
                                     "has_area_evidence=True)")


def test_tl5_snapshot_mode_refuses_a_live_api_area_evidence():
    dusk = T.DuskInput(pln3.DUSK, None, ev("EV-DUSK"))
    stations = T.StationInputs([], "v", {}, None)
    road = T.RoadEventsInput(False, (), None)
    live_area = Rule3Input(lambda ctx: {}, None, area_evidence=_live("EV-AREA"))
    assert check_tool_evidence("live", dusk, stations, road, live_area) is None
    with pytest.raises(ValueError, match="live_api"):
        check_tool_evidence("snapshot", dusk, stations, road, live_area)
    snap_area = Rule3Input(lambda ctx: {}, None, area_evidence=ev("EV-AREA"))
    assert check_tool_evidence("snapshot", dusk, stations, road, snap_area) is None
    none_area = Rule3Input(lambda ctx: {}, None)
    assert check_tool_evidence("snapshot", dusk, stations, road, none_area) is None


def _live(evidence_id: str) -> dict:
    row = ev(evidence_id)
    row.update(source_type="live_api", snapshot_at=None, fetched_at="2026-11-21T09:00:00+08:00")
    return row


# ================================================================ AC(3): weather in the candidates

def test_ac3_without_weather_the_candidates_keep_an_empty_list(round_trip):
    _, prepared = round_trip
    result = pln3.run(prepared)
    assert result.completed and all(c["weather"] == [] for c in result.candidates)


@pytest.mark.parametrize("trip", ["round_trip", "one_way"])
def test_ac3_a_rule3_input_with_weather_gives_every_candidate_its_weather(trip, tmp_path):
    resolved = pln3.routing_resolved(tmp_path, trip)
    prepared = pln3.prepared_of(resolved)
    world = WeatherWorld(lambda i, n: 5 + i)
    result = pln3.run(prepared, rule3=rule3_of(world))
    assert result.completed and result.candidates
    n = prepared.n_segments
    _, segments, checkpoints = prepared.records()
    for cand in result.candidates:
        weather = cand["weather"]
        assert [s["seg_index"] for s in weather] == list(range(n))
        assert plan.validate.validate_weather_segments(weather, n) == []
        assert [s["pop_pct"] for s in weather] == [5 + i for i in range(n)]
        k = None if trip == "one_way" else next(c["after_seg_count"] for c in checkpoints
                                                if c["kind"] == "turnaround")
        expected = judge_rule3([s["cum_length_m"] for s in segments], trip,
                               [s["pop_class"] for s in weather], k)
        assert [s["in_rule3_range"] for s in weather] == list(expected.in_range)
        assert any(expected.in_range) and not all(expected.in_range)
        assert cand["rule_results"][2]["result"] == expected.result
    assert len(world.calls) == 2 * len(result.candidates)


def test_ac3_both_calls_get_the_very_same_rule3_context(round_trip):
    _, prepared = round_trip
    world = WeatherWorld()
    result = pln3.run(prepared, rule3=rule3_of(world))
    pairs = list(zip(world.calls[0::2], world.calls[1::2]))
    assert len(pairs) == len(result.candidates)
    for (first, c1), (second, c2) in pairs:
        assert (first, second) == ("evaluate", "weather")
        assert c1 is c2 and type(c1) is T.Rule3Context


def test_ac3_arrival_times_are_the_eta_rows(round_trip, spy_eta):
    _, prepared = round_trip
    result = pln3.run(prepared, rule3=rule3_of(WeatherWorld()))
    assert len(spy_eta) == len(result.candidates)
    for cand, (header, rows) in zip(result.candidates, spy_eta):
        assert header["plan_id"] == cand["plan_id"]
        assert [(s["arrival_typ"], s["arrival_safe"]) for s in cand["weather"]] == [
            (r["eta_typ"], r["eta_safe"]) for r in sorted(rows, key=lambda r: r["seg_index"])]


@pytest.fixture
def spy_eta(monkeypatch):
    log = []
    real = E.compute_eta

    def eta(*args, **kwargs):
        out = real(*args, **kwargs)
        log.append(copy.deepcopy(out))
        return out
    monkeypatch.setattr(E, "compute_eta", eta)
    return log


def test_ac3_dd_wx_5_fail_first_and_unknown_from_the_weather(round_trip):
    """In-range HIGH_ALERT gives FAIL even when other in-range segments have no rain probability;
    no HIGH_ALERT with an in-range null gives UNKNOWN; a null is never LOW."""
    _, prepared = round_trip
    n, k = prepared.n_segments, prepared._position[prepared.turnaround_checkpoint_id]
    fail = pln3.run(prepared, rule3=rule3_of(WeatherWorld(
        lambda i, n: None if i == n - 1 else (80 if i == k else 10)))).candidates[0]
    assert fail["rule_results"][2]["result"] == "FAIL" and fail["plan_status"] == "INFEASIBLE"
    unknown = pln3.run(prepared, rule3=rule3_of(WeatherWorld(
        lambda i, n: None if i == n - 1 else 10))).candidates[0]
    assert unknown["rule_results"][2]["result"] == "UNKNOWN"
    last = unknown["weather"][-1]
    assert last["pop_pct"] is None and last["pop_class"] is None and last["evidence_id"] is None
    outbound_alert = pln3.run(prepared, rule3=rule3_of(WeatherWorld(
        lambda i, n: 90 if i == 0 else 10))).candidates[0]
    assert outbound_alert["weather"][0]["pop_class"] == "HIGH_ALERT"
    assert outbound_alert["weather"][0]["in_rule3_range"] is False
    assert outbound_alert["rule_results"][2]["result"] == "PASS"


def test_ac3_an_unknown_eta_gives_null_arrivals_and_null_rain(round_trip):
    resolved, _ = round_trip
    header, categories = pln3.build_pace_table(pln3.rte.derived_rows(), sorted(pln3.rte.TRIP_CURVATURES),
                                               pace_version="user-02", min_segments=10,
                                               built_at=pln3.rte.BUILT)
    prepared = pln3.prepared_of(resolved, pace=pln3.pace_inputs(header, categories))
    cand = pln3.run(prepared, rule3=rule3_of(WeatherWorld())).candidates[0]
    assert cand["eta_safe_end"] is None
    assert all(s["arrival_typ"] is None and s["arrival_safe"] is None and s["pop_pct"] is None
               for s in cand["weather"])
    assert cand["rule_results"][2]["reason_code"] == "R3_ETA_UNKNOWN"


def test_ac3_the_weather_list_is_a_copy(round_trip):
    _, prepared = round_trip
    kept = []

    def keep(weather, context):
        kept.append(weather)
        return weather
    result = pln3.run(prepared, rule3=rule3_of(WeatherWorld(tamper=keep)))
    before = result.candidates[0]["weather"]
    kept[0][0]["pop_pct"] = 99
    kept[0].append({"seg_index": 999})
    assert result.candidates[0]["weather"] == before


# ---------------------------------------------------------------- AC(3): every disagreement is refused

def _flip_range(index_of):
    def tamper(weather, context):
        i = index_of(len(weather))
        weather[i]["in_rule3_range"] = not weather[i]["in_rule3_range"]
        return weather
    return tamper


@pytest.mark.parametrize("where", ["first", "last", "turnaround"])
def test_ac3_a_wrong_in_rule3_range_is_refused(round_trip, where):
    _, prepared = round_trip
    k = prepared._position[prepared.turnaround_checkpoint_id]
    index = {"first": lambda n: 0, "last": lambda n: n - 1, "turnaround": lambda n: k}[where]
    assert_refused(prepared, WeatherWorld(tamper=_flip_range(index)))


@pytest.mark.parametrize("shift", [1, -1])
def test_ac3_a_range_from_another_outbound_count_is_refused(round_trip, shift):
    """The range uses the turnaround's `after_seg_count` as k (SPEC-WX WX-3 (6), WX-4)."""
    _, prepared = round_trip
    assert_refused(prepared, WeatherWorld(k_shift=shift))


def test_ac3_a_one_way_range_that_is_not_the_last_20_percent_is_refused(one_way):
    _, prepared = one_way
    assert pln3.run(prepared, rule3=rule3_of(WeatherWorld())).completed
    assert_refused(prepared, WeatherWorld(tamper=_flip_range(lambda n: 0)))
    assert_refused(prepared, WeatherWorld(tamper=_flip_range(lambda n: n - 1)))


@pytest.mark.parametrize("given,weather_gives", [
    ("R3_NO_ALERT_IN_RANGE", "FAIL"), ("R3_ALERT_IN_RANGE", "PASS"),
    ("R3_FORECAST_UNAVAILABLE", "PASS"), ("R3_NO_ALERT_IN_RANGE", "UNKNOWN"),
    ("R3_AREA_UNMAPPED", "FAIL")])
def test_ac3_a_rule3_status_that_the_weather_does_not_give_is_refused(round_trip, given, weather_gives):
    _, prepared = round_trip
    pops = {"PASS": lambda i, n: 10, "FAIL": lambda i, n: 10 if i < n - 1 else 75,
            "UNKNOWN": lambda i, n: 10 if i < n - 1 else None}[weather_gives]
    entry = tables.REASON_CODES[given]
    cls = sorted(entry.reason_classes)[0] if entry.reason_classes else None
    result = make_rule_result(3, given, texts.TX_REASON[given], ["EV-FORECAST"], cls)
    assert_refused(prepared, WeatherWorld(pops, result=result))
    # the same weather with the matching status is accepted
    assert pln3.run(prepared, rule3=rule3_of(WeatherWorld(pops))).completed


def test_ac3_r3_area_unmapped_with_the_weather_that_gives_unknown_is_accepted(round_trip):
    """AC(4) through the evaluation: an R3_AREA_UNMAPPED RuleResult with an in-range null."""
    _, prepared = round_trip
    pops = lambda i, n: 10 if i < n - 1 else None  # noqa: E731
    rr = make_rule_result(3, "R3_AREA_UNMAPPED", texts.TX_REASON["R3_AREA_UNMAPPED"],
                          ["EV-FORECAST", "EV-AREA"], "NO_SOURCE")
    result = pln3.run(prepared, rule3=rule3_of(WeatherWorld(pops, result=rr)))
    assert result.completed
    cand = result.candidates[0]
    assert cand["rule_results"][2] == rr and cand["plan_status"] == "CONDITIONAL"
    assert plan.validate_rule_result(cand["rule_results"][2]) == []


def _shift(text: str, minutes: int) -> str:
    from datetime import datetime, timedelta
    return (datetime.fromisoformat(text) + timedelta(minutes=minutes)).isoformat()


@pytest.mark.parametrize("change", ["typ_earlier", "safe_later", "typ_and_safe", "both_null",
                                    "fraction", "other_segment"])
def test_ac3_arrival_times_that_are_not_the_etas_are_refused(round_trip, change):
    _, prepared = round_trip

    def tamper(weather, context):
        s = weather[1]
        if change == "typ_earlier":
            s["arrival_typ"] = _shift(s["arrival_typ"], -1)
        elif change == "safe_later":
            s["arrival_safe"] = _shift(s["arrival_safe"], 1)
        elif change == "typ_and_safe":
            s["arrival_typ"], s["arrival_safe"] = _shift(s["arrival_typ"], 5), _shift(s["arrival_safe"], 5)
        elif change == "both_null":
            s["arrival_typ"] = s["arrival_safe"] = None
        elif change == "fraction":                      # the same instant written differently
            s["arrival_typ"] = s["arrival_typ"].replace("+08:00", ".0+08:00")
        else:
            s["arrival_typ"], s["arrival_safe"] = weather[2]["arrival_typ"], weather[2]["arrival_safe"]
        return weather
    assert_refused(prepared, WeatherWorld(tamper=tamper))


def test_ac3_changing_the_context_does_not_change_what_the_weather_is_checked_against(round_trip):
    """H-4: the cross-check reads new records of the prepared route and the evaluation's own ETA
    rows, not the context the provider was given (which it may change)."""
    _, prepared = round_trip

    def tamper(weather, context):
        context.eta_segments[1]["eta_typ"] = _shift(context.eta_segments[1]["eta_typ"], -30)
        weather[1]["arrival_typ"] = context.eta_segments[1]["eta_typ"]
        return weather
    assert_refused(prepared, WeatherWorld(tamper=tamper))

    def stretch(weather, context):
        for s in context.route_segments:
            s["cum_length_m"] *= 0.5
        return weather
    assert pln3.run(prepared, rule3=rule3_of(WeatherWorld(tamper=stretch))).completed


@pytest.mark.parametrize("change", [
    "drop_last", "add_one", "empty", "swap_index", "not_a_list", "tuple", "dict_item",
    "list_subclass", "dict_subclass_item", "bad_class",
    "class_without_pct", "extra_field", "period_order", "zero_hours", "not_forecast", "nan_pct",
    "typ_after_safe", "coordinates"])
def test_ac3_weather_that_does_not_pass_the_checks_is_refused(round_trip, change):
    _, prepared = round_trip

    def tamper(weather, context):
        s = weather[0]
        if change == "drop_last":
            return weather[:-1]
        if change == "add_one":
            return weather + [dict(weather[-1], seg_index=len(weather))]
        if change == "empty":
            return []
        if change == "swap_index":
            weather[0]["seg_index"], weather[1]["seg_index"] = 1, 0
        elif change == "not_a_list":
            return {"weather": weather}
        elif change == "tuple":
            return tuple(weather)
        elif change == "dict_item":
            weather[0] = list(s.items())
        elif change == "list_subclass":                 # only a plain list of plain dicts
            return _SubList(weather)
        elif change == "dict_subclass_item":
            weather[0] = _SubDict(s)
        elif change == "bad_class":
            s["pop_class"] = "MEDIUM"
        elif change == "class_without_pct":
            s.update(pop_pct=None, forecast_period_start=None, forecast_period_end=None,
                     forecast_resolution_h=None, evidence_id=None)
        elif change == "extra_field":
            s["town_code"] = "99900001"
        elif change == "period_order":
            s["forecast_period_start"], s["forecast_period_end"] = PERIOD[1], PERIOD[0]
        elif change == "zero_hours":
            s["forecast_resolution_h"] = 0
        elif change == "not_forecast":
            s["evidence_id"] = "EV-AREA"
        elif change == "nan_pct":
            s["pop_pct"] = float("nan")
        elif change == "typ_after_safe":
            s["arrival_typ"], s["arrival_safe"] = s["arrival_safe"], s["arrival_typ"]
        else:
            s["evidence_id"] = None
            s["forecast_period_start"] = "24.12345, 120.56789"
        return weather
    assert_refused(prepared, WeatherWorld(tamper=tamper))


class _SubList(list):
    pass


class _SubDict(dict):
    pass


@pytest.mark.parametrize("where", ["weather", "evaluate"])
def test_ac3_an_exception_of_the_provider_keeps_nothing(round_trip, where):
    _, prepared = round_trip
    assert_refused(prepared, WeatherWorld(raise_in=where))


def test_ac3_the_cross_check_is_ev8_at_the_candidate_that_disagrees(round_trip):
    """Earlier candidates evaluated in full are kept (EV-8); the disagreeing one is not output."""
    _, prepared = round_trip
    count = [0]

    def tamper(weather, context):
        count[0] += 1
        if count[0] == 3:
            weather[0]["in_rule3_range"] = not weather[0]["in_rule3_range"]
        return weather
    result = pln3.run(prepared, rule3=rule3_of(WeatherWorld(tamper=tamper)))
    assert result.candidates_evaluated == 2 and not result.completed
    assert result.failure == texts.TX_EVAL_FAIL.format(step=texts.TX_STEP_RULES.format(time="06:30"))


# ================================================================ scope (7), run.py: EV-AREA in the result

def _world_context(tmp_path, world, **changes):
    transport = I.ScriptedTransport(I.plain_reply(), I.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = I.context(transport, tmp_path=tmp_path, rule3=rule3_of(world, **changes))
    return transport, ctx


def test_scope7_run_adds_ev_area_and_the_result_passes_with_weather(tmp_path):
    transport, ctx = _world_context(tmp_path, WeatherWorld(lambda i, n: 20))
    outcome = start_plan(I.form(free_text=I.TEXT_PLAIN), ctx)
    assert type(outcome) is PlanOutcome
    result = outcome.result
    assert plan.validate_plan_response(result) == []
    I.assert_no_coordinates(result)
    ids = [e["evidence_id"] for e in result["evidence"]]
    assert ids[-2:] == ["EV-FORECAST", "EV-AREA"]
    assert result["evidence"][-1] == ev("EV-AREA")
    assert result["candidates"]
    for cand in result["candidates"]:
        assert len(cand["weather"]) > 0
        assert cand["rule_results"][2]["evidence_ids"] == ["EV-FORECAST", "EV-AREA"]
    assert result["result_kind"] == "plan"


def test_scope7_without_area_evidence_there_is_no_ev_area(tmp_path):
    _, ctx = _world_context(tmp_path, WeatherWorld(evidence_ids=["EV-FORECAST"]), area=False)
    assert ctx.rule3.area_evidence is None
    result = start_plan(I.form(free_text=I.TEXT_PLAIN), ctx).result
    assert plan.validate_plan_response(result) == []
    assert "EV-AREA" not in [e["evidence_id"] for e in result["evidence"]]
    assert all(c["weather"] for c in result["candidates"])


def test_scope7_without_weather_the_result_is_as_before(tmp_path):
    transport = I.ScriptedTransport(I.plain_reply(), I.explain_reply("計畫狀態：CONDITIONAL。"))
    result = start_plan(I.form(free_text=I.TEXT_PLAIN),
                        I.context(transport, tmp_path=tmp_path)).result   # pln3's stub, no weather
    assert plan.validate_plan_response(result) == []
    assert "EV-AREA" not in [e["evidence_id"] for e in result["evidence"]]
    assert all(c["weather"] == [] for c in result["candidates"])


def test_scope7_snapshot_mode_with_a_live_api_area_evidence_raises_before_understand(tmp_path):
    world = WeatherWorld()
    transport = I.ScriptedTransport(I.plain_reply())
    r3 = Rule3Input(world.evaluate, ev("EV-FORECAST"), weather=world.weather,
                    area_evidence=_live("EV-AREA"))
    ctx = I.context(transport, tmp_path=tmp_path, rule3=r3)
    with pytest.raises(ValueError) as error:
        start_plan(I.form(free_text=I.TEXT_PLAIN), ctx)
    assert "TL-5" in str(error.value)
    assert transport.sent == [] and world.calls == []
    live = start_plan(I.form(free_text=I.TEXT_PLAIN, data_mode="live"),
                      I.context(I.ScriptedTransport(I.plain_reply()), tmp_path=tmp_path / "live",
                                rule3=r3))
    assert type(live) is PlanOutcome   # the live mode accepts it; the route error is the resolver's


def test_scope7_v5_a_weather_that_points_to_a_missing_forecast_evidence_is_not_a_plan(tmp_path):
    """V-5: the weather's EV-FORECAST must be an Evidence of the result; without it the result does
    not pass and the run raises (AS-7), it is never returned as a plan."""
    _, ctx = _world_context(tmp_path, WeatherWorld(evidence_ids=["EV-AREA"]), forecast=False)
    with pytest.raises(I.PlanResultInvalid) as error:
        start_plan(I.form(free_text=I.TEXT_PLAIN), ctx)
    assert "V-5" in str(error.value)
    assert not any(f"V-{n}" in str(error.value) for n in (1, 4, 17, 18, 19, 20))


# ================================================================ AC(6): validator

def _rule_t_sha256(path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def test_ac6_validator_rule3_is_unchanged():
    assert _rule_t_sha256(RULE3_PY) == RULE3_PY_SHA256


def test_ac6_the_validator_does_not_import_the_planner():
    for path in sorted(VALIDATOR_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                name = ("." * node.level) + (node.module or "")
                assert "planner" not in name, (path.name, name)
            elif isinstance(node, ast.Import):
                assert not any("planner" in a.name for a in node.names), path.name
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.validator as v\n"
            "[getattr(v, n) for n in v.__all__]\n"
            "print(json.dumps(sorted(m for m in sys.modules if m.startswith('moto_copilot'))))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                          check=True, cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert not any(m.startswith("moto_copilot.planner") for m in loaded), loaded


def test_the_evaluation_uses_judge_rule3_of_the_validator_for_the_cross_check():
    source = (SRC_DIR / "moto_copilot" / "planner" / "evaluate.py").read_text(encoding="utf-8")
    assert "judge_rule3(" in source and "validate_weather_segments(" in source
    assert E.judge_rule3 is judge_rule3


# ================================================================ AC(7): wording of the changed modules

@pytest.mark.parametrize("name", ["types.py", "evaluate.py", "run.py"])
def test_ac7_wording_of_the_planner_modules(name):
    source = (SRC_DIR / "moto_copilot" / "planner" / name).read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == [], name
    assert "official warning" not in source.lower()
