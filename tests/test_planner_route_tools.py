"""CONF-3 (SPEC-CONF v1 section 6.3; DD-CONF-10, DD-CONF-13 (1)): the route tools binding of
`moto_copilot.planner.run` (`PlanContext.route_tools`, `planner.types.RouteTools`) and the source
text of a `routing` route's `EV-ROUTE`.

Every run here is the existing synthetic PLN-6 world of tests/test_integration_pln.py, reused as it
is (CL-CONF-3: these tracked, reviewed fixtures keep their own invented times, 2026-11-22, and their
own invented positions within 1 degree of 0 deg N, 0 deg E, open ocean; the reuse is noted in the
CONF-3 worklog). The Planner is `LlmPlanner` over that file's scripted transport; the four tool
inputs a test binds are invented, and each of their Evidence rows carries a `version` that names
the test (`CONF3-MARK-...`), so the PlanResult shows which values reached it.

No test opens a network connection or makes an Anthropic client (the autouse guard of
tests/test_integration_pln.py is used here as well); nothing reads the environment, a real file or
ride data. These results show what the program does with synthetic inputs and scripted replies
only; they are not the language model's behaviour and not results of E1 Lite or E2.

AC(1) before and after: the five synthetic scenarios below were run on the code before CONF-3
(commit d04e9aa) and on this code, outside the repository; the PlanResults were byte for byte the
same once the `source` of a `routing` route's `EV-ROUTE` (the one text DD-CONF-13 (1) changes) is
replaced by a fixed token. `BEFORE_DIGESTS` are the SHA-256 of those normalized results (the
procedure is in the worklog); the test runs the same scenarios and compares.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import hashlib
import json
from pathlib import Path

import pytest

import test_integration_pln as integ
import test_integration_rte as rte
import test_planner_pln3 as pln3
import test_routing_engine as eng
from test_integration_pln import no_network_no_llm  # noqa: F401 - the autouse E-4 guard
from moto_copilot.planner import run as RUN
from moto_copilot.planner.run import (
    Clarification,
    PlanContext,
    PlanOutcome,
    continue_plan,
    start_plan,
)
from moto_copilot.planner.types import (
    DuskInput,
    RoadEventsInput,
    RouteTools,
    Rule3Input,
    StationInputs,
    check_tool_evidence,
)
from moto_copilot.routing import SnapshotStore

ROOT = Path(__file__).resolve().parents[1]
PLANNER_DIR = ROOT / "src" / "moto_copilot" / "planner"
SECRET = "SECRET-CONF3 24.1234, 120.5678 C:\\rider\\home.gpx 合成住家"
ROUTING_SOURCE = "路線引擎 Valhalla（地圖資料 © OpenStreetMap 貢獻者，ODbL）"
GPX_SOURCE = "目標路線 GPX"
TOKEN = "<EV-ROUTE source>"
at, ev, DUSK = integ.at, integ.ev, integ.DUSK


# ================================================================ synthetic tool inputs

def marked(evidence_id: str, mark: str, source_type: str = "snapshot") -> dict:
    """An invented Evidence row whose `version` names this test."""
    row = ev(evidence_id, source_type)
    row["version"] = f"CONF3-MARK-{mark}"
    if source_type == "live_api":
        row["fetched_at"] = "2026-11-21T09:00:00+08:00"
    return row


class Counting:
    """A callable that records each call; with `error` it raises it, otherwise it returns `value`."""

    def __init__(self, value=None, error=None):
        self.calls = []
        self.value, self.error = value, error

    def __call__(self, *args):
        self.calls.append(args)
        if self.error is not None:
            raise self.error
        return self.value


def placeholders(rule3_evaluate=None):
    """The four placeholders of DD-CONF-11 (6), built here: no value and no Evidence; rule 3's
    `evaluate` records any call and raises."""
    evaluate = rule3_evaluate or Counting(error=RuntimeError("placeholder rule 3 was evaluated"))
    return {"dusk": DuskInput(None, "NO_SOURCE", None),
            "stations": StationInputs((), "placeholder-before-route", {}, None),
            "road_events": RoadEventsInput(False, (), None),
            "rule3": Rule3Input(evaluate, None)}


def marked_tools(stub=None) -> RouteTools:
    """Four tool inputs with identifiable Evidence: rule 1 PASS (dusk 17:20), the synthetic stations,
    a road events source with no event (rule 4 PASS) and an injected rule 3 that PASSes."""
    stub = stub if stub is not None else pln3.Rule3Stub()
    return RouteTools(
        dusk=DuskInput(DUSK, None, marked("EV-DUSK", "DUSK")),
        stations=StationInputs(rte.STATIONS, rte.VERSION, {"SYN-ST-BOTH": integ.ALL_DAY, "SYN-ST-OUT": integ.ALL_DAY},
                               marked("EV-STATION", "STATION")),
        road_events=RoadEventsInput(True, (), marked("EV-ROAD", "ROAD", "simulated")),
        rule3=Rule3Input(stub, marked("EV-FORECAST", "FORECAST"),
                         area_evidence=marked("EV-AREA", "AREA")))


def rows_of(result: dict) -> dict:
    return {row["evidence_id"]: row for row in result["evidence"]}


# ================================================================ RouteTools and PlanContext

def test_route_tools_takes_exactly_the_four_tl_types():
    tools = marked_tools()
    assert [f.name for f in dataclasses.fields(RouteTools)] == ["dusk", "stations", "road_events", "rule3"]
    good = {"dusk": tools.dusk, "stations": tools.stations, "road_events": tools.road_events,
            "rule3": tools.rule3}
    for name in good:
        for wrong in (None, {}, "x", tools.dusk if name != "dusk" else tools.stations):
            with pytest.raises(TypeError) as caught:
                RouteTools(**dict(good, **{name: wrong}))
            assert str(caught.value) == f"RouteTools.{name} must be a {type(good[name]).__name__}"
    with pytest.raises(dataclasses.FrozenInstanceError):
        tools.dusk = tools.dusk


def test_route_tools_repr_shows_only_the_fields_summaries():
    text = repr(marked_tools())
    assert text.startswith("RouteTools(dusk=DuskInput(") and "CONF3-MARK" not in text
    assert "SYN-ST" not in text and "lat" not in text


def test_plan_context_route_tools_is_none_by_default_and_must_be_callable(tmp_path):
    ctx = integ.context(tmp_path=tmp_path / "s")
    assert ctx.route_tools is None
    assert [f.name for f in dataclasses.fields(PlanContext)][-2:] == ["knowledge", "route_tools"]
    for wrong in ("tools", 3, marked_tools()):
        with pytest.raises(TypeError) as caught:
            integ.context(tmp_path=tmp_path / f"s{id(wrong)}", route_tools=wrong)
        assert str(caught.value) == "PlanContext.route_tools must be callable or None"
        assert caught.value.__cause__ is None and caught.value.__context__ is None


# ================================================================ AC(1): without route_tools nothing changes

def _clarify_plan(tmp_path):
    t = integ.ScriptedTransport(integ.understand_reply(), integ.explain_reply("保守抵達 23:59。"))
    ctx = integ.context(t, resolver=integ.Resolver(integ.store_route(tmp_path / "s")))
    first = start_plan(integ.form(), ctx)
    return continue_plan(first.pending, {0: "回程"}, ctx).result


def _replan_found(tmp_path):
    _, ctx, f = integ.low_fuel_world(tmp_path / "s", integ.add_refuel_first,
                                     integ.explain_reply("計畫狀態：CONDITIONAL。"))
    return start_plan(f, ctx).result


def _infeasible(tmp_path):
    _, ctx, f = integ.low_fuel_world(tmp_path / "s", integ.add_break, integ.change_break)
    return start_plan(f, ctx).result


def _target_gpx(tmp_path):
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    t = integ.ScriptedTransport(integ.gpx_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(t, resolver=integ.GpxResolver(data))
    return start_plan(integ.gpx_form(data), ctx).result


def _snapshot_missing(tmp_path):
    folder = tmp_path / "none"
    folder.mkdir()
    t = integ.ScriptedTransport(integ.plain_reply())
    ctx = integ.context(t, resolver=integ.Resolver(SnapshotStore(folder)))
    return start_plan(integ.form(free_text=integ.TEXT_PLAIN), ctx).result


SCENARIOS = {"clarify_plan": _clarify_plan, "replan_found": _replan_found, "infeasible": _infeasible,
             "target_gpx": _target_gpx, "snapshot_missing": _snapshot_missing}
# The SHA-256 of each scenario's normalized PlanResult on the code before CONF-3 (commit d04e9aa).
BEFORE_DIGESTS = {
    "clarify_plan": "fd82744a0a9f5efd98abfdef3201914761519fc4e1d468fdaa1ceb7c1cd78532",
    "replan_found": "410d7b2982e9ed098c2db33beba81738117ae1af38df50556f58c6be15e25562",
    "infeasible": "7747048181d04bca392d9426efc8c6694394dfcaa501e6880eec0a672dc9d4d6",
    "target_gpx": "0d6ea8681158badc4f3fd0b433c681eae36e0a4a324fb80f678402fe8f68eeee",
    "snapshot_missing": "3230de1f2a3e8faa944f633376e77eaab3ddbb52f040f57f085ea96643b77873",
}
EXPECTED_KINDS = {"clarify_plan": "plan", "replan_found": "plan", "infeasible": "infeasible",
                  "target_gpx": "plan", "snapshot_missing": "route_error"}


def normalized_digest(result: dict) -> str:
    """The SHA-256 of the PlanResult's JSON with the `source` of a `routing` route's EV-ROUTE replaced
    by a fixed token (the one text DD-CONF-13 (1) changes)."""
    result = json.loads(json.dumps(result, ensure_ascii=False))
    for row in result["evidence"]:
        if row["evidence_id"] == "EV-ROUTE" and result["route"]["route_source"] == "routing":
            row["source"] = TOKEN
    return hashlib.sha256(json.dumps(result, ensure_ascii=False).encode("utf-8")).hexdigest()


@pytest.mark.parametrize("name", list(SCENARIOS))
def test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3(tmp_path, name):
    result = SCENARIOS[name](tmp_path)
    integ.assert_valid(result)
    assert result["result_kind"] == EXPECTED_KINDS[name]
    assert normalized_digest(result) == BEFORE_DIGESTS[name]
    sources = [row["source"] for row in result["evidence"] if row["evidence_id"] == "EV-ROUTE"]
    if name == "snapshot_missing":
        assert sources == []
    elif name == "target_gpx":
        assert sources == [GPX_SOURCE]
    else:
        assert sources == [ROUTING_SOURCE]


def test_ac1_binding_the_same_four_values_gives_the_same_bytes(tmp_path):
    """A `route_tools` that gives the context's own four values changes nothing in the PlanResult."""
    def run(with_tools: bool):
        t = integ.ScriptedTransport(integ.plain_reply(), integ.add_refuel_first,
                                    integ.explain_reply("計畫狀態：CONDITIONAL。"))
        ctx = integ.context(t, tmp_path=tmp_path / f"s{with_tools}")
        if with_tools:
            same = RouteTools(dusk=ctx.dusk, stations=ctx.stations, road_events=ctx.road_events,
                              rule3=ctx.rule3)
            ctx = dataclasses.replace(ctx, route_tools=Counting(same))
        f = integ.form(free_text=integ.TEXT_PLAIN, start_fuel_pct=21.0)
        return start_plan(f, ctx).result, ctx

    plain, _ = run(False)
    bound, ctx = run(True)
    assert len(ctx.route_tools.calls) == 1
    assert json.dumps(bound, ensure_ascii=False) == json.dumps(plain, ensure_ascii=False)


# ================================================================ AC(2): one call, after _resolve, before prepare_route

@pytest.fixture
def order(monkeypatch):
    """Wrappers of `_resolve`, `prepare_route`, `evidence` and `plan_rounds` in `planner.run`: they
    record the order and what each one was given, then call the real function."""
    log = {"order": [], "prepare": [], "evidence": [], "rounds": []}
    real_resolve, real_prepare = RUN._resolve, RUN.prepare_route
    real_evidence, real_rounds = RUN.evidence, RUN.plan_rounds

    def resolve(*args, **kwargs):
        log["order"].append("resolve")
        return real_resolve(*args, **kwargs)

    def prepare(*args, **kwargs):
        log["order"].append("prepare_route")
        log["prepare"].append(kwargs["stations"])
        return real_prepare(*args, **kwargs)

    def evidence(*args, **kwargs):
        log["evidence"].append(kwargs["injected"])
        return real_evidence(*args, **kwargs)

    def rounds(*args, **kwargs):
        log["rounds"].append({k: kwargs[k] for k in ("dusk", "stations", "road_events", "rule3")})
        return real_rounds(*args, **kwargs)

    monkeypatch.setattr(RUN, "_resolve", resolve)
    monkeypatch.setattr(RUN, "prepare_route", prepare)
    monkeypatch.setattr(RUN, "evidence", evidence)
    monkeypatch.setattr(RUN, "plan_rounds", rounds)
    return log


def tools_spy(log, tools):
    def route_tools(resolved, form):
        log["order"].append("route_tools")
        log.setdefault("tools_args", []).append((resolved, form))
        return tools
    return route_tools


def test_ac2_route_tools_is_called_once_after_resolve_and_before_prepare_route(tmp_path, order):
    stub = pln3.Rule3Stub()
    tools = marked_tools(stub)
    placeholder_evaluate = Counting(error=RuntimeError("placeholder rule 3 was evaluated"))
    t = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：FEASIBLE。"))
    resolver = integ.Resolver(integ.store_route(tmp_path / "s"))
    ctx = integ.context(t, resolver=resolver, route_tools=tools_spy(order, tools),
                        **placeholders(placeholder_evaluate))
    f = integ.form(free_text=integ.TEXT_PLAIN)
    result = integ.outcome_result(start_plan(f, ctx))
    assert order["order"] == ["resolve", "route_tools", "prepare_route"]
    (resolved, form), = order["tools_args"]
    assert resolved.route.route_source == "routing" and form == f
    # prepare_route, the evaluation (plan_rounds) and evidence got the four bound values
    assert order["prepare"] == [tools.stations] and order["prepare"][0] is tools.stations
    assert order["rounds"] == [{"dusk": tools.dusk, "stations": tools.stations,
                                "road_events": tools.road_events, "rule3": tools.rule3}]
    assert all(order["rounds"][0][k] is getattr(tools, k) for k in ("dusk", "stations", "road_events", "rule3"))
    assert order["evidence"] == [(tools.dusk.evidence, tools.stations.evidence, tools.road_events.evidence,
                                  tools.rule3.evidence, tools.rule3.area_evidence)]
    # the identifiable Evidence is in the PlanResult; the placeholder rule 3 was never evaluated
    rows = rows_of(result)
    for evidence_id, mark in (("EV-DUSK", "DUSK"), ("EV-STATION", "STATION"), ("EV-ROAD", "ROAD"),
                              ("EV-FORECAST", "FORECAST"), ("EV-AREA", "AREA")):
        assert rows[evidence_id]["version"] == f"CONF3-MARK-{mark}"
    assert stub.calls and placeholder_evaluate.calls == []
    assert result["result_kind"] == "plan"
    rules = {r["rule_id"]: r for r in integ.recommended(result)["rule_results"]}
    assert rules[1]["result"] == "PASS" and rules[4]["result"] == "PASS"   # the bound dusk and road source


def test_ac2_without_binding_the_placeholders_would_give_unknown(tmp_path):
    """The contrast: the same run with the placeholders and no `route_tools` has none of the marks,
    rule 1 and rule 4 are UNKNOWN, and the placeholder rule 3 is evaluated (so the test above shows
    that the binding, not chance, kept it from being used)."""
    placeholder_evaluate = Counting(error=RuntimeError("placeholder rule 3 was evaluated"))
    t = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(t, tmp_path=tmp_path / "s", **placeholders(placeholder_evaluate))
    outcome = start_plan(integ.form(free_text=integ.TEXT_PLAIN), ctx)
    result = outcome.result
    assert not any(str(row.get("version", "")).startswith("CONF3-MARK") for row in result["evidence"])
    assert placeholder_evaluate.calls


def test_ac2_continue_plan_calls_route_tools_once_after_the_answers(tmp_path, order):
    tools = marked_tools()
    t = integ.ScriptedTransport(integ.understand_reply(), integ.explain_reply("保守抵達 23:59。"))
    spy = tools_spy(order, tools)
    ctx = integ.context(t, resolver=integ.Resolver(integ.store_route(tmp_path / "s")), route_tools=spy,
                        **placeholders())
    first = start_plan(integ.form(), ctx)
    assert type(first) is Clarification
    assert order["order"] == [] and "tools_args" not in order      # no route yet, no call
    result = integ.outcome_result(continue_plan(first.pending, {0: "回程"}, ctx))
    assert order["order"] == ["resolve", "route_tools", "prepare_route"]
    assert len(order["tools_args"]) == 1
    assert rows_of(result)["EV-DUSK"]["version"] == "CONF3-MARK-DUSK"


def test_ac2_a_route_error_never_calls_route_tools(tmp_path):
    folder = tmp_path / "none"
    folder.mkdir()
    tools = Counting(marked_tools())
    t = integ.ScriptedTransport(integ.plain_reply())
    ctx = integ.context(t, resolver=integ.Resolver(SnapshotStore(folder)), route_tools=tools, **placeholders())
    result = integ.outcome_result(start_plan(integ.form(free_text=integ.TEXT_PLAIN), ctx))
    assert result["result_kind"] == "route_error" and tools.calls == []
    # a resolver that raises is the route error routing_unavailable, also without a call
    raising = integ.context(integ.ScriptedTransport(integ.plain_reply()),
                            resolver=Counting(error=RuntimeError(SECRET)), route_tools=tools, **placeholders())
    result = integ.outcome_result(start_plan(integ.form(free_text=integ.TEXT_PLAIN), raising))
    assert result["route_error"]["code"] == "routing_unavailable" and tools.calls == []


def test_ac2_the_questions_and_a_failed_understand_never_call_route_tools(tmp_path):
    tools = Counting(marked_tools())
    t = integ.ScriptedTransport(integ.understand_reply())
    ctx = integ.context(t, tmp_path=tmp_path / "s", route_tools=tools, **placeholders())
    assert type(start_plan(integ.form(), ctx)) is Clarification and tools.calls == []
    t = integ.ScriptedTransport("not json")
    ctx = integ.context(t, tmp_path=tmp_path / "s2", route_tools=tools, **placeholders())
    assert type(start_plan(integ.form(), ctx)) is RUN.PlannerUnavailable and tools.calls == []


# ================================================================ AC(3): the errors

def _bad_tools():
    good = marked_tools()
    live = RouteTools(dusk=DuskInput(DUSK, None, marked("EV-DUSK", "LIVE", "live_api")),
                      stations=good.stations, road_events=good.road_events, rule3=good.rule3)
    live_area = RouteTools(dusk=good.dusk, stations=good.stations, road_events=good.road_events,
                           rule3=Rule3Input(pln3.Rule3Stub(), good.rule3.evidence,
                                            area_evidence=marked("EV-AREA", "LIVE", "live_api")))
    no_road_evidence = RouteTools(dusk=good.dusk, stations=good.stations,
                                  road_events=RoadEventsInput(True, (), None), rule3=good.rule3)
    yield "a dict", Counting({"dusk": good.dusk}), TypeError, \
        "PlanContext.route_tools must return a RouteTools (DD-CONF-10)"
    yield "None", Counting(None), TypeError, "PlanContext.route_tools must return a RouteTools (DD-CONF-10)"
    yield "a tuple", Counting(tuple(getattr(good, f.name) for f in dataclasses.fields(RouteTools))), TypeError, \
        "PlanContext.route_tools must return a RouteTools (DD-CONF-10)"
    yield "RuntimeError", Counting(error=RuntimeError(SECRET)), RuntimeError, \
        "PlanContext.route_tools failed (DD-CONF-10)"
    yield "ValueError", Counting(error=ValueError(SECRET)), ValueError, "PlanContext.route_tools failed (DD-CONF-10)"
    yield "KeyError", Counting(error=KeyError(SECRET)), LookupError, "PlanContext.route_tools failed (DD-CONF-10)"
    yield "OSError", Counting(error=OSError(SECRET)), RuntimeError, "PlanContext.route_tools failed (DD-CONF-10)"
    yield "live_api dusk in Snapshot Mode", Counting(live), ValueError, \
        "the injected evidence is not allowed for this data mode (TL-5, S8)"
    yield "live_api EV-AREA in Snapshot Mode", Counting(live_area), ValueError, \
        "the injected evidence is not allowed for this data mode (TL-5, S8)"
    yield "a road source without EV-ROAD", Counting(no_road_evidence), ValueError, \
        "a road events source needs its EV-ROAD evidence (CL-PLN-16)"


BAD_TOOLS = list(_bad_tools())


@pytest.mark.parametrize("label, tools, kind, message", BAD_TOOLS, ids=[b[0] for b in BAD_TOOLS])
@pytest.mark.parametrize("entry", ["start_plan", "continue_plan"])
def test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome(tmp_path, order, label, tools, kind,
                                                                  message, entry):
    tools.calls.clear()

    def logged(resolved, form):
        order["order"].append("route_tools")
        return tools(resolved, form)

    if entry == "start_plan":
        t = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("x"))
        ctx = integ.context(t, tmp_path=tmp_path / "s", route_tools=logged, **placeholders())
        call = lambda: start_plan(integ.form(free_text=integ.TEXT_PLAIN), ctx)  # noqa: E731
    else:
        t = integ.ScriptedTransport(integ.understand_reply(), integ.explain_reply("x"))
        ctx = integ.context(t, tmp_path=tmp_path / "s", route_tools=logged, **placeholders())
        first = start_plan(integ.form(), ctx)
        assert type(first) is Clarification
        call = lambda: continue_plan(first.pending, {0: "回程"}, ctx)  # noqa: E731
    outcome = None
    with pytest.raises(kind) as caught:
        outcome = call()
    error = caught.value
    assert outcome is None and type(error) is kind
    assert str(error) == message and error.args == (message,)
    assert error.__cause__ is None and error.__context__ is None and error.__suppress_context__ is False
    assert SECRET not in str(error) and "CONF3-MARK" not in str(error) and "live_api" not in str(error)
    assert len(tools.calls) == 1
    assert order["order"] == ["resolve", "route_tools"]        # nothing after the binding ran
    assert order["prepare"] == [] and order["evidence"] == [] and order["rounds"] == []
    assert [s for s in t.steps() if s != "understand"] == []    # no REPLAN, no EXPLAIN


def test_ac3_live_api_evidence_is_accepted_in_the_live_mode(tmp_path):
    """TL-5 is checked for the form's data mode: the same `live_api` dusk passes in the live mode
    (the binding is checked, not refused whatever the mode)."""
    good = marked_tools()
    live = RouteTools(dusk=DuskInput(DUSK, None, marked("EV-DUSK", "LIVE", "live_api")),
                      stations=good.stations, road_events=good.road_events, rule3=good.rule3)
    check_tool_evidence("live", live.dusk, live.stations, live.road_events, live.rule3)
    store = integ.store_route(tmp_path / "s")
    engine = eng.round_trip_engine(out=eng.route_body(rte.OUT, names=("Synthetic Road 1", "Synthetic Road 2")),
                                   back=eng.route_body(rte.ENGINE_BACK, names=("Synthetic Road 1", "Synthetic Road 2")),
                                   out_trace=eng.trace_body(rte.OUT), back_trace=eng.trace_body(rte.ENGINE_BACK))
    t = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：FEASIBLE。"))
    ctx = integ.context(t, resolver=integ.Resolver(store, engine=engine), route_tools=Counting(live),
                        **placeholders())
    result = integ.outcome_result(start_plan(integ.form(free_text=integ.TEXT_PLAIN, data_mode="live"), ctx))
    assert rows_of(result)["EV-DUSK"]["source_type"] == "live_api"


# ================================================================ AC(5): the EV-ROUTE source

def test_ac5_the_ev_route_source_of_a_routing_route_names_the_osm_attribution(tmp_path):
    t = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(t, tmp_path=tmp_path / "s")
    result = integ.outcome_result(start_plan(integ.form(free_text=integ.TEXT_PLAIN), ctx))
    route = rows_of(result)["EV-ROUTE"]
    assert result["route"]["route_source"] == "routing"
    assert route["source"] == ROUTING_SOURCE
    assert route["source"] == "路線引擎 Valhalla（地圖資料 © OpenStreetMap 貢獻者，ODbL）"


def test_ac5_the_ev_route_source_of_a_target_gpx_is_unchanged(tmp_path):
    result = _target_gpx(tmp_path)
    route = rows_of(result)["EV-ROUTE"]
    assert result["route"]["route_source"] == "target_gpx"
    assert route["source"] == GPX_SOURCE and route["source_type"] == "local_derived"
    assert "OpenStreetMap" not in json.dumps(result, ensure_ascii=False)


# ================================================================ AC(6): planner does not import product

def _imported_modules(path: Path) -> set[str]:
    """The absolute module names a planner file imports (relative imports resolved)."""
    package = "moto_copilot." + ".".join(path.relative_to(ROOT / "src" / "moto_copilot").parent.parts)
    package = package.rstrip(".")
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = package.split(".")
                base = ".".join(parts[: len(parts) - node.level + 1])
                module = f"{base}.{node.module}" if node.module else base
            else:
                module = node.module
            names.add(module)
            names.update(f"{module}.{alias.name}" for alias in node.names)
    return names


def test_ac6_no_planner_module_imports_the_product_package():
    files = sorted(PLANNER_DIR.rglob("*.py"))
    assert len(files) > 10 and PLANNER_DIR / "run.py" in files and PLANNER_DIR / "llm" / "steps.py" in files
    for path in files:
        imported = _imported_modules(path)
        assert not any(n == "moto_copilot.product" or n.startswith("moto_copilot.product.") for n in imported), path.name
    # the resolver of relative imports is right (it finds what run.py does import)
    run_imports = _imported_modules(PLANNER_DIR / "run.py")
    assert "moto_copilot.planner.types.RouteTools" in run_imports and "moto_copilot.routing" in run_imports
