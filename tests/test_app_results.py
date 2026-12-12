"""SPEC-APP v1 APP-3: the presentation of the results, `app/mtc_app/results.py` (Issue #41).

Headless Streamlit AppTest (no server is started) of `app/demo.py` and of the result area alone
(`tests/app_support.py` `result_test`), plus AST and subprocess checks. Everything is synthetic: the
demo backend's synthetic inputs and scripted Planner replies (`DemoTransport`), and PlanResult dicts
made from them. Every test runs under the network guard, the loopback-only socketpair and the
`anthropic.Anthropic` construction counter of `tests/app_support.py` (E-4, CL-APP-8); no real API, no
LLM and no network is used. The Planner replies are scripts: they only show how the program handles
those replies. Session state is read only through the constants of `mtc_app.session` (CL-APP-11).
"""
from __future__ import annotations

import ast
import copy
import html
import re
import socket
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from app_support import (
    APP_DIR,
    PLUS8,
    RESULTS,
    ROOT,
    SRC_DIR,
    NetworkUsed,
    app_test,
    apptest_socketpair,
    loopback_socketpair,
    no_network_no_llm,
    node_strings,
    page_strings,
    preset_form,
    result_test,
    walk,
)
from moto_copilot import plan
from moto_copilot.plan import (
    fmt_km,
    fmt_liters,
    fmt_minutes,
    fmt_pct,
    fmt_pct1,
    fmt_time,
    tables,
    texts as plan_texts,
    validate_plan_response,
)
from moto_copilot.plan.display import DATETIME_PATTERN
from moto_copilot.planner import run as RUN
from moto_copilot.planner.assemble import route_error as make_route_error

import mtc_app.form as F
import mtc_app.page as P
import mtc_app.results as R
import mtc_app.session as S
import mtc_app.texts as T
import mtc_app.visual as V
import mtc_demo.backend as DB
from mtc_demo.backend import DemoBackend

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
# R-40-APP3-5 (CL-APP-12): the new coordinate-style sentinel is near 0°N, 0°E.
COORD_SENTINEL = "0.1234, 0.5678"
SECRET = "ZQX-APP3-SECRET " + COORD_SENTINEL
UNTRACEABLE = "ZQX-APP3-UNTRACEABLE " + COORD_SENTINEL
DOCS = ROOT / "docs"
RECORD = DOCS / "governance" / "records" / "decisions" / "derivation-spec-app.md"
QDA40 = DOCS / "governance" / "records" / "decisions" / "decision-20261121-issue40-qda.md"
QDA39 = DOCS / "governance" / "records" / "decisions" / "decision-20261121-issue39-qda.md"
DELTA = DOCS / "ui" / "UI_CR01_DELTA.md"
UI_FLOW = DOCS / "ui" / "UI_FLOW.md"
PROTOTYPE = ROOT / "prototype" / "index.html"
RESULTS_PY = APP_DIR / "mtc_app" / "results.py"
TEXTS_PY = APP_DIR / "mtc_app" / "texts.py"
PAGE_PY = APP_DIR / "mtc_app" / "page.py"
ANSWERS = {"round-trip-break-direction": {0: "回程"},
           "one-round-several-questions": {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"}}
STATUS_TEXTS = [text for text, _ in T.STATUS_LABELS.values()]


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test (and every AppTest run) of this module: `no_network_no_llm` with the
    loopback-only socketpair of `tests/app_support.py` (CL-APP-8, R-40-APP3-3); the demo's clock is
    fixed."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    RESULTS.clear()
    yield
    RESULTS.clear()


# ================================================================ E-4

def test_e4_the_network_guard_is_in_effect():
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()


def test_e4_the_anthropic_client_counter_is_in_effect(no_network_no_llm):
    import anthropic
    anthropic.Anthropic()
    assert no_network_no_llm == [1]
    no_network_no_llm.clear()


def test_e4_the_socketpair_connects_only_to_itself_and_an_apptest_is_under_the_guard():
    if sys.platform == "win32":
        assert socket.socketpair is loopback_socketpair
    at = demo_plan("feasible-attached")
    import anthropic
    assert anthropic.Anthropic.__name__ == "CountingAnthropic"
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    assert not at.exception


def test_r40_app3_5_the_new_sentinel_is_a_coordinate_pair_near_zero():
    assert plan.has_coordinate_pair(COORD_SENTINEL) and plan.has_coordinate_pair("0.5678 0.1234")
    assert all(abs(float(v)) < 1 for v in COORD_SENTINEL.split(", "))


# ================================================================ helpers

_RESULTS_CACHE: dict = {}


def demo_result(case_id: str) -> tuple[dict, str]:
    """The PlanResult of one demo case through `run.start_plan` (and `continue_plan`), with the
    backend's `margin_basis()`; a deep copy each time."""
    if case_id not in _RESULTS_CACHE:
        backend = DemoBackend(case_id, clock=lambda: NOW)
        ctx = backend.new_context(request_id="a" * 32, now=backend.now())
        outcome = RUN.start_plan(preset_form(backend.case.preset, backend.form_extras()), ctx)
        if isinstance(outcome, RUN.Clarification):
            outcome = RUN.continue_plan(outcome.pending, ANSWERS[case_id], ctx)
        assert isinstance(outcome, RUN.PlanOutcome)
        _RESULTS_CACHE[case_id] = (outcome.result, backend.margin_basis())
    result, meta = _RESULTS_CACHE[case_id]
    return copy.deepcopy(result), meta


def show(result: dict, meta=None, mode: str = "demo", *, fails: bool = False):
    """The result area alone (route area and two tabs) for one PlanResult dict; it must draw without
    an exception, or (`fails=True`) it must raise (fail closed)."""
    RESULTS.clear()
    RESULTS.update(result=result, meta=meta, mode=mode)
    at = result_test().run()
    assert bool(at.exception) is fails, [e.value for e in at.exception][:1]
    return at


def show_case(case_id: str):
    result, meta = demo_result(case_id)
    at = show(result, meta)
    assert not at.exception
    return at, result, meta


def demo_plan(case_id: str):
    """`app/demo.py`: load the case, press 「規劃」 and answer the questions of DM-4 (3), (4)."""
    at = app_test("demo.py").run()
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    if isinstance(stored(at, S.OUTCOME), RUN.Clarification):
        for number, answer in ANSWERS[case_id].items():
            key = S.question_key(at.session_state[S.PENDING_CTX].request_id, number)
            widget = [r for r in at.radio if r.key == key]
            widget[0].set_value(answer)
        at.run()
        [b for b in at.button if (b.key or "").endswith("-reply")][0].click().run()
    assert not at.exception
    return at


def stored(at, key):
    """A session state value through the `mtc_app.session` constant (CL-APP-11); None when absent."""
    try:
        return at.session_state[key]
    except KeyError:
        return None


def plain(text: str) -> str:
    """A markdown text with its backslash escapes removed (what the reader sees)."""
    return re.sub(r"\\(.)", r"\1", text)


def kind(node) -> str:
    return type(node).__name__


def text_of(node):
    for name in ("value", "body", "label"):
        try:
            found = getattr(node, name)
        except Exception:  # noqa: BLE001 - a node without that field
            continue
        if isinstance(found, str):
            return plain(found)
    return None


def leaves(node) -> list[tuple[str, object]]:
    """(kind, text or DataFrame) of every element under `node`, in page order."""
    out = []
    for n in walk(node):
        k = kind(n)
        if k in ("Table", "Dataframe"):
            out.append((k, n.value))
        elif k == "Metric":
            out.append((k, (n.label, n.value)))
        elif k not in ("ElementTree", "Block", "Tab", "Column", "Expander", "SpecialBlock"):
            value = text_of(n)
            if value is not None:
                out.append((k, value))
    return out


def area_strings(at) -> str:
    """Every visible string of the page or of `show` (texts, labels, metric values, table columns and
    cells, expander labels), unescaped."""
    found = []
    for n in walk(at._tree):
        k = kind(n)
        if k in ("Table", "Dataframe"):
            found += [plain(str(c)) for c in n.value.columns]
            found += [" ".join(row) for row in table_rows(n.value)]
        elif k == "Metric":
            found += [n.label, n.value]
        elif k == "Expander":
            found.append(n.label)
        else:
            value = text_of(n)
            if value is not None:
                found.append(value)
    return "\n".join(found)


def everything(at) -> str:
    """`area_strings` and every node's protobuf text (for ASCII markers that must appear nowhere)."""
    return area_strings(at) + "\n" + "\n".join(s for n in walk(at._tree) for s in node_strings(n))


def tab(at, number: int):
    return at.tabs[number]


def kinds_texts(at, number: int, wanted: str) -> list[str]:
    return [v for k, v in leaves(tab(at, number)) if k == wanted]


def route_area(at):
    """The route area of `show` (an `st.empty()` before the tabs): its leaves, in page order."""
    every = list(walk(at._tree))
    first_tab = [i for i, n in enumerate(every) if kind(n) == "Tab"][0]
    out = []
    for n in every[:first_tab]:
        k = kind(n)
        if k == "Metric":
            out.append((k, (n.label, n.value)))
        elif k in ("Table", "Dataframe"):
            out.append((k, n.value))
        elif k not in ("ElementTree", "Block", "Tab", "Column", "Expander", "SpecialBlock"):
            value = text_of(n)
            if value is not None:
                out.append((k, value))
    return out


def table_rows(frame) -> list[list[str]]:
    return [[plain(str(v)) for v in row] for row in frame.values.tolist()]


def table_columns(frame) -> list[str]:
    return [plain(str(c)) for c in frame.columns]


def tables_in(at, number: int) -> list:
    return [v for k, v in leaves(tab(at, number)) if k in ("Table", "Dataframe")]


def badges_in(items) -> list[str]:
    return [v for k, v in items if k == "Markdown" and isinstance(v, str) and "-badge[" in v]


def recommended(result: dict) -> dict:
    return R.recommended(result)


def valid(result: dict) -> dict:
    problems = validate_plan_response(result)
    assert not problems, problems
    return result


# ================================================================ AC(1): RS-1

NO_STATUS_KINDS = ("route_error", "evaluation_failed", "output_validation_error")


def output_validation_error_result() -> dict:
    """RS-10: the demo's `plan` result changed into the shape of `output_validation_error` (D13,
    D14), and valid by `validate_plan_response`."""
    result, _ = demo_result("feasible-attached")
    result["result_kind"] = "output_validation_error"
    result["explanation"] = None
    return valid(result)


def assert_no_plan_display(strings: str, at, number_of_tabs: int = 2) -> None:
    """D13, D14, S3, CR-C2: no RS-2 status text, no 「最晚的可行出發時間」, no candidate table and no
    rule results."""
    for status in STATUS_TEXTS:
        assert status not in strings, status
    assert T.TX_APP_CARD_DEPART not in strings
    for name in T.RULE_NAMES.values():
        assert name not in strings, name
    assert T.TITLE_CANDIDATES not in strings and T.LABEL_CAND_ISSUES not in strings
    assert not [n for n in walk(at._tree) if kind(n) == "Dataframe"]
    assert not [n for n in walk(at._tree) if kind(n) == "Metric" and n.label in (
        T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN)]


@pytest.mark.parametrize("case_id, status", [("feasible-attached", "FEASIBLE"),
                                             ("conditional-rejected", "CONDITIONAL")])
def test_ac1_rs1_a_plan_shows_its_status_the_route_block_the_trip_result_and_rule_results(case_id, status):
    at = demo_plan(case_id)
    result = at.session_state[S.OUTCOME].result
    assert result["result_kind"] == "plan" and recommended(result)["plan_status"] == status
    label, color = T.STATUS_LABELS[status]
    assert badges_in(leaves(tab(at, 0)))[0] == f":{color}-badge[{label}]"
    assert any(k == "Metric" and v[0] == T.LABEL_DISTANCE for k, v in leaves(at._tree))
    validation = [v for k, v in leaves(tab(at, 1)) if k == "Markdown"]
    for n in (1, 2, 3, 4, 5):
        assert f"**{T.RULE_NAMES[n]}**" in validation
    assert not at.exception


def test_ac1_rs1_infeasible_shows_infeasible_and_the_route_block():
    at = demo_plan("replan-infeasible")
    result = at.session_state[S.OUTCOME].result
    assert result["result_kind"] == "infeasible"
    label, color = T.STATUS_LABELS["INFEASIBLE"]
    assert badges_in(leaves(tab(at, 0)))[0] == f":{color}-badge[{label}]"
    assert any(k == "Metric" and v[0] == T.LABEL_DISTANCE for k, v in leaves(at._tree))
    for status in ("FEASIBLE 可行", "CONDITIONAL 有條件可行"):
        assert status not in "\n".join(str(v) for _, v in leaves(tab(at, 0)))
    assert T.TX_APP_CARD_DEPART not in page_strings(at)


@pytest.mark.parametrize("case_id, kind_", [("not-in-gazetteer", "route_error"),
                                            ("evaluation-failed", "evaluation_failed")])
def test_ac1_rs1_route_error_and_evaluation_failed_show_no_plan(case_id, kind_):
    at = demo_plan(case_id)
    result = at.session_state[S.OUTCOME].result
    assert result["result_kind"] == kind_
    strings = area_strings(at)
    assert_no_plan_display(strings, at)
    if kind_ == "route_error":
        assert T.LABEL_DISTANCE not in [v[0] for k, v in leaves(at._tree) if k == "Metric"]
    else:
        assert plan_texts.TX_EVALUATION_FAILED in kinds_texts(at, 0, "Error")
        assert plan_texts.TX_EVALUATION_FAILED in kinds_texts(at, 1, "Error")


def test_ac1_rs1_rs10_output_validation_error_shows_no_plan():
    result = output_validation_error_result()
    at = show(result, "loo_rule")
    assert not at.exception
    assert_no_plan_display(area_strings(at), at)
    assert kinds_texts(at, 0, "Error") == [T.TX_APP_OUTPUT_ERROR]
    assert kinds_texts(at, 1, "Error") == [T.TX_APP_OUTPUT_ERROR]
    subheaders = kinds_texts(at, 0, "Subheader")
    assert subheaders == [T.TITLE_CONDITIONS, T.TITLE_SOURCES]
    assert any(k == "Metric" and v[0] == T.LABEL_DISTANCE for k, v in route_area(at))   # the route block
    assert result["explanation"] is None and T.TITLE_EXPLANATION not in subheaders
    assert recommended(result)["plan_status"] == "FEASIBLE"                            # kept internally


def test_rs1_an_unknown_result_kind_or_a_bad_plan_status_fails_closed():
    result, meta = demo_result("feasible-attached")
    result["result_kind"] = "something_else"
    show(result, meta, fails=True)
    result, meta = demo_result("feasible-attached")
    for c in result["candidates"]:
        c["plan_status"] = "INFEASIBLE"
    show(result, meta, fails=True)


# ================================================================ AC(2): RS-3, RS-5

def test_ac2_rs3_the_route_block_is_delta_section_6():
    at, result, _ = show_case("feasible-attached")
    route = result["route"]
    items = route_area(at)
    texts = [v for k, v in items if isinstance(v, str)]
    assert texts[0] == "來回，示範出發點 → 示範山莊 → 示範山頂"
    assert ("Metric", (T.LABEL_DISTANCE, fmt_km(route["distance_m"]))) in items
    assert f"**{T.LABEL_ROAD_NAMES}**" in texts
    assert "\n".join(f"- {n}" for n in route["road_names"]) in texts                  # all, in order
    assert ":gray-badge[路線引擎]" in texts and ":blue-badge[資料快照]" in texts
    assert ("Caption", T.TX_APP_SNAPSHOT_AT.format(time="2026-11-20 09:00")) in items
    assert route["leg_length_diff_flag"] is True
    assert ("Info", plan_texts.TX_LEG_LENGTH_DIFF.format(leg_length_diff_pct=fmt_pct1(route["leg_length_diff_pct"]))) \
        in items and fmt_pct1(route["leg_length_diff_pct"]) == "2.5"
    assert ("Caption", plan_texts.TX_RIGHT_OF_WAY_ROUTING) in items
    shown = "\n".join(str(v) for _, v in items)
    assert str(route["engine_time_s"]) not in shown                                    # CR-R1
    assert route["snapshot_id"] not in shown and route["route_id"] not in shown
    assert not plan.has_coordinate_pair(shown)


def test_ac2_rs3_target_gpx_has_no_snapshot_label():
    at, result, _ = show_case("target-gpx")
    assert result["route"]["route_source"] == "target_gpx"
    items = route_area(at)
    texts = [v for k, v in items if isinstance(v, str)]
    assert texts[0] == "來回，目標路線 GPX"
    assert ":gray-badge[目標路線 GPX]" in texts
    assert not any("資料快照" in t for t in texts)
    assert ("Caption", plan_texts.TX_RIGHT_OF_WAY_GPX_OR_TRIP) in items
    assert f"**{T.LABEL_ROAD_NAMES}**" not in texts                                    # no road names
    assert result["adopted_conditions"]["route_request"]["target_gpx_ref"] not in area_strings(at)


def _route_evidence(result) -> dict:
    return [e for e in result["evidence"] if e["evidence_id"] == result["route"]["route_evidence_id"]][0]


def test_ac2_rs5_b_a_live_plan_that_reuses_an_older_snapshot_has_the_label():
    """RS-5 (b): not produced by any v1 entry; a synthetic dict (unit test)."""
    result, meta = demo_result("feasible-attached")
    result["adopted_conditions"]["data_mode"] = "live"
    assert _route_evidence(result)["snapshot_at"] < result["adopted_conditions"]["requested_at"]
    assert R.snapshot_label_time(result) == (True, "2026-11-20 09:00")
    at = show(result, meta)
    assert ":blue-badge[資料快照]" in [v for k, v in route_area(at)]
    later, _ = demo_result("feasible-attached")
    later["adopted_conditions"]["data_mode"] = "live"
    _route_evidence(later)["snapshot_at"] = "2026-11-21T21:00:00+08:00"
    assert R.snapshot_label_time(later) == (False, None)
    assert ":blue-badge[資料快照]" not in [v for k, v in route_area(show(later, meta))]
    gpx, _ = demo_result("target-gpx")
    assert R.snapshot_label_time(gpx) == (False, None)
    odd, _ = demo_result("feasible-attached")
    odd["adopted_conditions"]["data_mode"] = "other"
    with pytest.raises(ValueError):
        R.snapshot_label_time(odd)


def test_ac2_rs3_a_road_destination_shows_its_entry_and_one_way_has_no_leg_note():
    result, meta = demo_result("conditional-rejected")
    assert result["route"]["trip_type"] == "one_way" and result["route"]["leg_length_diff_flag"] is None
    result["adopted_conditions"]["route_request"]["destination"] = {
        "kind": "road", "ref_id": "DEMO-ROAD", "name": "示範公路一號", "entry_ref_id": "DEMO-ROAD-N"}
    at = show(result, meta)
    texts = [v for k, v in route_area(at) if isinstance(v, str)]
    assert texts[0] == "單向，示範車站 → 示範山莊 → 示範公路一號（DEMO-ROAD-N）"
    assert not [k for k, v in route_area(at) if k == "Info"]


# ================================================================ AC(3): RS-4

TRIP_ORDER_KINDS = ("Markdown", "Warning", "Caption", "Metric", "Info", "Subheader", "Table")


def test_ac3_rs4_the_order_of_trip_result_is_delta_section_8_and_conditional_items_are_on_top():
    at, result, _ = show_case("conditional-rejected")
    candidate = recommended(result)
    items = leaves(tab(at, 0))
    assert items[0] == ("Markdown", ":yellow-badge[CONDITIONAL 有條件可行]")
    unknown = [r for r in candidate["rule_results"] if r["result"] == "UNKNOWN"]
    assert [r["rule_id"] for r in unknown] == [4]
    expected = (f"**{T.TX_CHECK_TITLE.format(n=1)}**\n\n1. "
                f"{T.TX_ITEM.format(label=T.RULE_NAMES[4], value=unknown[0]['manual_check_guidance'])}")
    assert items[1] == ("Warning", expected)
    assert unknown[0]["manual_check_guidance"] == tables.guidance(4, unknown[0]["reason_class"])
    assert items[2] == ("Caption", T.TX_APP_SELF_CHECK)
    metrics = [v for k, v in items if k == "Metric"]
    assert metrics == [(T.TX_APP_CARD_DEPART, fmt_time(candidate["departure_time"])),
                       (T.LABEL_CARD_TYP, fmt_time(candidate["eta_typ_end"])),
                       (T.LABEL_CARD_SAFE, fmt_time(candidate["eta_safe_end"])),
                       (T.LABEL_CARD_MARGIN, f"{fmt_minutes(candidate['time_margin_s'])} 分")]   # CL-APP-16
    order = [v for k, v in items if k in ("Caption", "Markdown", "Info", "Subheader")]
    marks = [plan_texts.TX_ETA_NOTE, R.route_summary(result), plan_texts.TX_COVERAGE_POSITIVE.format(
        ridden_share_pct=fmt_pct(result["route"]["ridden_share_pct"])), T.TITLE_EXPLANATION,
        T.TITLE_CONDITIONS, T.TITLE_FUEL, T.TITLE_WEATHER, T.TITLE_SOURCES]
    positions = [order.index(m) for m in marks]
    assert positions == sorted(positions)
    assert T.TX_APP_ROUND_ARRIVAL not in order                                          # one way
    assert plan_texts.TX_DEFAULT_MARGIN not in order


def test_ac3_rs4_feasible_has_no_items_to_check_and_round_trip_cards_have_their_caption():
    at, result, _ = show_case("feasible-attached")
    items = leaves(tab(at, 0))
    assert not [k for k, _ in items if k == "Warning"]
    assert [v for k, v in items if k == "Caption"].count(T.TX_APP_ROUND_ARRIVAL) == 2
    assert R.route_summary(result) == "來回，6.1 公里，示範公路一號、示範公路二號"   # three at most, no repeats


def test_ac3_rs4_the_default_margin_sentence_only_with_margin_basis_default():
    at, _, meta = show_case("default-margin")
    assert meta == "default"
    captions = kinds_texts(at, 0, "Caption")
    assert plan_texts.TX_DEFAULT_MARGIN in captions
    assert captions.index(plan_texts.TX_DEFAULT_MARGIN) == captions.index(plan_texts.TX_ETA_NOTE) + 1
    at2, _, meta2 = show_case("feasible-attached")
    assert meta2 == "loo_rule" and plan_texts.TX_DEFAULT_MARGIN not in kinds_texts(at2, 0, "Caption")


def test_ac3_rs4_the_three_coverage_sentences():
    at, result, _ = show_case("feasible-attached")
    assert result["route"]["ridden_share_pct"] == 50
    assert plan_texts.TX_COVERAGE_POSITIVE.format(ridden_share_pct="50") in kinds_texts(at, 0, "Info")
    at0, result0, _ = show_case("coverage-zero")
    assert result0["route"]["ridden_share_pct"] == 0
    assert plan_texts.TX_COVERAGE_ZERO in kinds_texts(at0, 0, "Info")
    none, meta = demo_result("feasible-attached")
    none["route"]["ridden_share_pct"] = None
    assert plan_texts.TX_COVERAGE_NULL in kinds_texts(show(valid(none), meta), 0, "Info")


def test_ac3_rs4_a_card_without_a_value_shows_a_dash():
    result, meta = demo_result("feasible-attached")
    candidate = recommended(result)
    candidate["eta_typ_end"] = candidate["eta_safe_end"] = candidate["time_margin_s"] = None
    metrics = [v for k, v in leaves(tab(show(result, meta), 0)) if k == "Metric"]
    assert [v for _, v in metrics[1:]] == ["—", "—", "—"]


# ================================================================ AC(4): RS-6 (CL-APP-2, R-39-APP3-1)

def test_ac4_rs6_attached_shows_the_template_then_the_planner_text_and_its_caption():
    at, result, _ = show_case("feasible-attached")
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "attached"
    # TI-APP-TEST-1 (CONF-4 AC(8)): the two texts differ, so the order check below tells them apart.
    assert explanation["planner_text"] and explanation["planner_text"] != explanation["text"]
    items = [(k, v) for k, v in leaves(tab(at, 0)) if k in ("Subheader", "Markdown", "Caption")]
    start = items.index(("Subheader", T.TITLE_EXPLANATION))
    assert items[start + 1:start + 4] == [("Markdown", explanation["text"]),
                                          ("Markdown", explanation["planner_text"]),
                                          ("Caption", T.TX_PLANNER_SUPPLEMENT)]


def test_ac4_rs6_rejected_shows_no_rejected_text_and_no_notice():
    at, result, _ = show_case("conditional-rejected")
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "rejected" and explanation["planner_text"] is None
    strings = area_strings(at)
    assert "23:59" not in strings                                       # the scripted reply rule 5 rejected
    assert T.TX_PLANNER_SUPPLEMENT not in strings and "固定模板" not in strings
    items = [(k, v) for k, v in leaves(tab(at, 0)) if k in ("Subheader", "Markdown", "Caption")]
    start = items.index(("Subheader", T.TITLE_EXPLANATION))
    assert items[start + 1] == ("Markdown", explanation["text"])
    assert items[start + 2] == ("Subheader", T.TITLE_CONDITIONS)


def test_rs6_citations_are_listed_under_the_explanation_and_an_unknown_status_fails_closed():
    result, meta = demo_result("feasible-attached")
    result["explanation"]["citations"] = [{"doc_id": "KB-1", "title": "示範出處", "locator": "第 1 節"},
                                          {"doc_id": "KB-2", "title": "示範出處二", "locator": None}]
    texts = kinds_texts(show(result, meta), 0, "Markdown")
    assert f"**{T.LABEL_CITATIONS}**" in texts and "- 示範出處、第 1 節\n- 示範出處二" in texts
    result["explanation"]["planner_text_status"] = "unknown"
    show(result, meta, fails=True)


# ================================================================ AC(5): RS-7 (CR-D1, CR-D2)

def test_ac5_rs7_infeasible_trip_result():
    at, result, _ = show_case("replan-infeasible")
    report = result["infeasibility_report"]
    items = leaves(tab(at, 0))
    assert items[0] == ("Markdown", ":red-badge[INFEASIBLE 不可行]")
    clock, day = V.departure_clock(result), V.daylight_window(result)          # Amendment 1 (§12.1)
    assert items[1] == ("Error", report["summary"]) and clock and day
    assert items[2] == ("Html", plain(V.STYLE + clock)) and items[3] == ("Html", plain(V.STYLE + day))
    assert items[4] == ("Caption", T.TX_APP_INF_POINTER)
    assert kinds_texts(at, 0, "Subheader") == [T.TITLE_CONDITIONS, T.TITLE_SOURCES]


def test_ac5_rs7_infeasible_validation_has_the_representative_the_method_and_the_alternatives():
    at, result, _ = show_case("replan-infeasible")
    report = result["infeasibility_report"]
    representative = R._candidate(result, report["representative"]["plan_id"])
    items = leaves(tab(at, 1))
    texts = [v for _, v in items if isinstance(v, str)]
    assert texts[0] == T.TX_INF_SUMMARY_LABEL + report["summary"]
    last = R.last_round(result)
    # D12 (SPEC-APP v1.1 §14.4): the Validation Matrix, right after the summary, replaces the caption
    # and the FAIL counts' table: its title holds the caption, its rows are rules 1 to 4 with their
    # names, every cell is that candidate's rule result, and each row's FAIL count is `fail_counts`.
    (matrix,) = [v for k, v in items if k == "Html" and "VALIDATION MATRIX・" in v]
    assert texts.index(matrix) == 1 and len(last) == 44
    assert f"<b>{T.TX_FAIL_COUNTS_CAPTION.format(n=len(last))}</b>" in matrix
    for n in (1, 2, 3, 4):
        cells = re.findall(rf'data-plan="([^"]*)" data-dep="[^"]*" data-rule="{n}" data-res="(\w+)"', matrix)
        assert cells == [(html.escape(str(c["plan_id"])), [r["result"] for r in c["rule_results"]
                                                              if r["rule_id"] == n][0]) for c in last]
        row = re.search(rf'<span class="rg-r">{re.escape(T.RULE_NAMES[n])}</span>.*?<span class="rg-tot">FAIL (\d+)',
                        matrix)
        assert row and int(row.group(1)) == report["fail_counts"][f"rule_{n}"] == [r for _, r in cells].count("FAIL")
    heading = T.TX_REPRESENTATIVE_HEADING.format(label=T.TX_REPRESENTATIVE, time=fmt_time(representative["departure_time"]))
    i = texts.index(heading)
    assert texts[i + 1:i + 4] == [":red-badge[INFEASIBLE 不可行]", f"**{T.TX_NOT_VALID}**", T.TX_APP_REP_METHOD]
    j = texts.index(T.TITLE_ALTERNATIVES)
    assert texts[j + 1] == "\n".join(f"- {a['text']}" for a in report["alternatives"])
    assert texts[j + 2] == T.TX_APP_ALT_NOTE
    assert T.TX_RULES_HEADING.format(which=T.TX_REPRESENTATIVE, time=fmt_time(representative["departure_time"])) in texts
    candidates = [f for f in tables_in(at, 1) if T.LABEL_CAND_TAG in table_columns(f)][0]
    tags = [row[-1] for row in table_rows(candidates)]
    assert tags.count(T.TX_REPRESENTATIVE) == 1 and T.TX_TAG_RECOMMENDED not in tags
    assert T.TITLE_FINAL not in texts                                                   # RS-18: plan only
    assert T.TX_APP_STOP["max_replans"] in texts


def test_ac5_rs7_without_a_representative_no_counts_and_no_representative():
    result, meta = demo_result("replan-infeasible")
    result["infeasibility_report"]["representative"] = None
    at = show(result, meta)
    texts = [v for _, v in leaves(tab(at, 1)) if isinstance(v, str)]
    assert not any(t.startswith("各規則的 FAIL 統計") for t in texts)
    assert T.TX_REPRESENTATIVE + "：" not in "\n".join(texts) and T.TX_NOT_VALID not in "\n".join(texts)
    assert T.TITLE_ALTERNATIVES in texts and T.TX_APP_ALT_NOTE in texts


# ================================================================ AC(6): RS-8 (CR-R2, S15)

ROUTE_ERRORS = [("not_in_gazetteer", None, ("示範小鎮",)), ("routing_unavailable", None, ()),
                ("highway_in_route", None, ()), ("snapshot_missing", None, ()),
                ("target_gpx_invalid", None, ()), ("target_gpx_not_round_trip", "end_not_at_start", ()),
                ("target_gpx_not_round_trip", "turnaround_unconfirmed", ()),
                ("not_in_gazetteer", None, ())]          # TI-PLN-UX-1: the empty quote of U-16 as it is


def route_error_result(code, case, unresolved) -> dict:
    result, _ = demo_result("not-in-gazetteer")
    result["route_error"] = make_route_error(code, case, unresolved)
    return valid(result)


@pytest.mark.parametrize("code, case, unresolved", ROUTE_ERRORS)
def test_ac6_rs8_each_route_error_shows_its_message_and_actions_and_no_route(code, case, unresolved):
    result = route_error_result(code, case, unresolved)
    error = result["route_error"]
    at = show(result, "loo_rule")
    assert not at.exception
    items = route_area(at)
    assert items == [("Error", error["message"]), ("Markdown", f"**{T.TX_WHAT_TO_DO}**"),
                     ("Markdown", "\n".join(f"- {a}" for a in error["actions"]))]
    assert kinds_texts(at, 0, "Info") == [T.TX_NO_ROUTE] and kinds_texts(at, 1, "Info") == [T.TX_NO_ROUTE]
    assert kinds_texts(at, 0, "Subheader") == [T.TITLE_CONDITIONS]
    strings = area_strings(at)
    assert T.LABEL_DISTANCE not in strings and T.LABEL_ROAD_NAMES not in strings
    assert re.search(r"\d 公里", strings) is None and not [r for r in result["route_error"]["actions"] if "公里" in r
                                                       and re.search(r"\d 公里", r)]
    for name in ("示範公路一號", "示範公路二號"):
        assert name not in strings
    assert_no_plan_display(strings, at)
    if not unresolved and code == "not_in_gazetteer":
        assert "「」" in error["message"]                                              # U-16 unchanged


def test_ac6_rs8_the_demo_route_errors_through_the_page():
    for case_id, code in (("not-in-gazetteer", "not_in_gazetteer"), ("snapshot-missing", "snapshot_missing")):
        at = demo_plan(case_id)
        result = at.session_state[S.OUTCOME].result
        assert result["route_error"]["code"] == code
        errors = [plain(e.value) for e in at.error]
        assert result["route_error"]["message"] in errors
        assert T.TX_WHAT_TO_DO in plain(page_strings(at))
        assert in_tabs(at) == [T.TX_NO_ROUTE, T.TX_NO_ROUTE]


def in_tabs(at) -> list[str]:
    return [plain(v) for number in (0, 1) for v in
            [n.value for n in walk(at.tabs[number]) if kind(n) == "Info"]]


# ================================================================ AC(7): RS-11

def test_ac7_rs11_in_the_demo_every_row_is_simulated_with_the_stated_type_beside_it():
    at, result, _ = show_case("feasible-attached")
    texts = kinds_texts(at, 0, "Caption")
    assert T.TX_SOURCES_DEMO_CAPTION in texts
    frame = [f for f in tables_in(at, 0) if T.LABEL_EV_TYPE in table_columns(f)][0]
    assert table_columns(frame) == [T.LABEL_EV_ID, T.LABEL_EV_SOURCE, T.LABEL_EV_TYPE, T.LABEL_EV_TIME,
                                    T.LABEL_EV_VERSION, T.LABEL_EV_COVERAGE]
    rows = table_rows(frame)
    assert len(rows) == len(result["evidence"])
    for row, evidence in zip(rows, result["evidence"]):
        assert row[0] == evidence["evidence_id"] and row[1] == evidence["source"]
        assert row[2] == f":violet-badge[模擬] {T.SOURCE_TYPE_LABELS[evidence['source_type']][0]}"
        times = [evidence[f] for f in tables.SOURCE_TIME_FIELDS if evidence[f] is not None]
        assert row[3] == (fmt_time(times[0]) if times else "—")
        assert row[4] == (evidence["version"] or "—") and row[5] == evidence["coverage"]
    stated = {e["source_type"] for e in result["evidence"]}
    assert {"local_derived", "local_config", "snapshot", "simulated"} <= stated       # AS-6 types


def test_ac7_rs11_the_product_mode_labels_follow_source_type():
    result, meta = demo_result("feasible-attached")
    at = show(result, meta, mode="product")
    assert T.TX_SOURCES_DEMO_CAPTION not in kinds_texts(at, 0, "Caption")
    frame = [f for f in tables_in(at, 0) if T.LABEL_EV_TYPE in table_columns(f)][0]
    expected = {"local_derived": ":gray-badge[本地衍生資料]", "local_config": ":gray-badge[本地設定檔]",
                "snapshot": ":blue-badge[資料快照]", "simulated": ":violet-badge[模擬]",
                "live_api": ":gray-badge[真實 API]"}
    for row, evidence in zip(table_rows(frame), result["evidence"]):
        assert row[2] == expected[evidence["source_type"]]
    live = {"evidence_id": "EV-X", "source": "示範", "source_type": "live_api", "fetched_at": NOW.isoformat(),
            "snapshot_at": None, "built_at": None, "version": None, "coverage": "示範", "simulated": False}
    assert R.source_type_cell(live, "product") == expected["live_api"]
    flagged = dict(live, simulated=True)
    assert R.source_type_cell(flagged, "product") == ":violet-badge[模擬]"
    with pytest.raises(ValueError):
        R.source_type_cell(live, "other")


# ================================================================ AC(8): RS-13 (CR-C4; CL-APP-4, R-39-APP3-2)

def fuel_frame(at):
    return [f for f in tables_in(at, 0) if T.LABEL_FUEL_STATUS in table_columns(f)][0]


def test_ac8_rs13_a_round_trip_station_is_one_row_outbound_and_one_row_return():
    at, result, _ = show_case("round-trip-break-direction")
    candidate = recommended(result)
    checkpoints = candidate["fuel_plan"]["checkpoints"]
    frame = fuel_frame(at)
    assert table_columns(frame) == [T.LABEL_FUEL_CHECKPOINT, T.LABEL_FUEL_LEG, T.LABEL_FUEL_WINDOW,
                                    T.LABEL_FUEL_LEFT, T.LABEL_FUEL_REFUEL, T.LABEL_FUEL_STATUS]
    rows = table_rows(frame)
    stations = [(row, cp) for row, cp in zip(rows, checkpoints) if cp["kind"] == "fuel_station"]
    assert [row[1] for row, _ in stations] == ["去程", "回程"]
    for row, cp in stations:
        assert row[0] == plan.checkpoint_label(None, "fuel_station", cp["checkpoint_id"])
        assert row[0] == f"加油站（{cp['checkpoint_id']}）"
        assert row[4] == "加油" and row[5] == "營業中"
    assert result["adopted_conditions"]["refuel_stops"] == [
        {"checkpoint_id": cp["checkpoint_id"], "origin": "replan"} for _, cp in stations]
    # Travel order (RS-13; recorded in the worklog): the arrivals do not go back in time and the
    # turnaround splits the outbound and return legs.
    arrivals = [cp["arrival_typ"] for cp in checkpoints if cp["arrival_typ"] is not None]
    assert arrivals == sorted(arrivals)
    turn = [i for i, cp in enumerate(checkpoints) if cp["kind"] == "turnaround"][0]
    assert [row[1] for row in rows] == ["去程"] * (turn + 1) + ["回程"] * (len(rows) - turn - 1)


def test_ac8_rs13_the_columns_follow_the_g3_table():
    at, result, _ = show_case("feasible-attached")
    candidate = recommended(result)
    captions = kinds_texts(at, 0, "Caption")
    assert T.TX_FUEL_CAPTION.format(reserve_pct=fmt_pct(candidate["fuel_plan"]["reserve_pct"])) in captions
    rows = table_rows(fuel_frame(at))
    for row, cp in zip(rows, candidate["fuel_plan"]["checkpoints"]):
        assert row[0] == plan.checkpoint_label(None, cp["kind"], cp["checkpoint_id"])
        window = "—" if cp["arrival_typ"] is None else f"{fmt_time(cp['arrival_typ'])}–{fmt_time(cp['arrival_safe'])}"
        assert row[2] == window
        assert row[3] == f"{fmt_pct(cp['fuel_on_arrival_pct'])}%（{fmt_liters(cp['fuel_on_arrival_l'])} 公升）"
        assert row[4] == "不加油" and row[5] == "不適用"                               # NOT_APPLICABLE
    one_way = fuel_frame(show_case("conditional-rejected")[0])
    assert T.LABEL_FUEL_LEG not in table_columns(one_way)


def test_rs13_unknown_values_fail_closed_or_show_a_dash():
    result, meta = demo_result("feasible-attached")
    candidate = recommended(result)
    candidate["fuel_plan"]["checkpoints"][1]["fuel_on_arrival_pct"] = None
    candidate["fuel_plan"]["checkpoints"][1]["fuel_on_arrival_l"] = None
    candidate["fuel_plan"]["reserve_pct"] = None
    at = show(result, meta)
    assert table_rows(fuel_frame(at))[1][3] == "—"
    assert not [c for c in kinds_texts(at, 0, "Caption") if c.startswith("加油安排。")]
    candidate["fuel_plan"]["checkpoints"][1]["station_status"] = "MAYBE"
    show(result, meta, fails=True)
    result2, _ = demo_result("feasible-attached")
    result2["route"]["turnaround_checkpoint_id"] = "RS-none"
    show(result2, meta, fails=True)


# ================================================================ AC(9): RS-14 (replaced by SPEC-CONF DD-CONF-12)
#
# The demo has no weather segments, so its screens are as RS-14 says; the weather table itself is tested
# in tests/test_app_weather.py (CONF-4).

def test_ac9_rs14_no_rain_probability_and_no_high_rain_alert():
    for case_id in ("feasible-attached", "conditional-rejected", "round-trip-break-direction"):
        at, result, _ = show_case(case_id)
        assert recommended(result)["weather"] == []
        strings = area_strings(at)
        assert T.TX_APP_WEATHER_NONE in kinds_texts(at, 0, "Info")
        assert "高降雨機率提醒" not in strings and plan_texts.TX_OUTBOUND_HIGH_RAIN not in strings
        assert re.search(r"降雨機率[^。\n]*\d+ ?%", strings) is None                        # no probability value
        # The words appear only in TX-APP-WEATHER-NONE and in the result's own rule reasons (RS-15).
        rest = strings.replace(T.TX_APP_WEATHER_NONE, "")
        for c in result["candidates"]:
            for r in c["rule_results"]:
                rest = rest.replace(r["reason"], "")
        assert "降雨機率" not in rest
    result, meta = demo_result("feasible-attached")
    recommended(result)["weather"] = [{"seg_index": 0}]
    show(result, meta, fails=True)                         # DD-CONF-12: a segment without its fields fails closed


# ================================================================ AC(10): RS-19 (R-PLN-APP-3)

def test_ac10_rs19_untraceable_values_and_reason_codes_never_appear():
    result, meta = demo_result("conditional-rejected")
    result["rule5_log"][1]["untraceable_values"] = [UNTRACEABLE]
    at = show(result, meta)
    assert not at.exception
    strings = area_strings(at)
    assert "ZQX-APP3-UNTRACEABLE" not in everything(at) and not plan.has_coordinate_pair(strings)
    for candidate in result["candidates"]:
        for rule in candidate["rule_results"]:
            assert rule["reason_code"] not in strings
    assert result["explanation"]["rule5"]["reason_code"] not in strings
    assert result["status_origin"] not in strings
    assert result["adopted_conditions"]["free_text"] not in strings


def test_ac10_rs19_through_the_page_no_rule5_log_and_no_raw_changes():
    at = demo_plan("round-trip-break-direction")
    result = at.session_state[S.OUTCOME].result
    strings = everything(at)
    assert result["rule5_log"] and "final_output" not in strings and "untraceable" not in strings
    for rnd in result["replan_rounds"]:
        for change in rnd["changes"]:
            assert change["kind"] not in strings
    codes = {r["reason_code"] for c in result["candidates"] for r in c["rule_results"]}
    assert codes and not [c for c in codes if c in strings]


def test_rs19_evaluation_failure_text_is_not_shown():
    at, result, _ = show_case("evaluation-failed")
    assert result["evaluation"]["failure"] and result["evaluation"]["failure"] not in area_strings(at)


# ================================================================ AC(11): NFR1, every time, distance and percentage

def _fields(value, key=None):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _fields(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _fields(v, key)
    else:
        yield key, value


def allowed(result: dict) -> dict[str, set[str]]:
    times, pcts, kms, minutes, liters = set(), set(), set(), set(), set()
    for key, value in _fields(result):
        if isinstance(value, str) and re.match(DATETIME_PATTERN, value):
            times.add(fmt_time(value))
        if isinstance(value, bool) or not isinstance(value, (int, float)) or key is None:
            continue
        if "pct" in key:
            pcts |= {fmt_pct(value), fmt_pct1(value)}
        if key == "distance_m":
            kms.add(fmt_km(value))
        if key.endswith("_s"):
            minutes.add(f"{fmt_minutes(value)} 分" if value >= 0 else f"-{fmt_minutes(-value + 59)} 分")
        if key.endswith("_l"):
            liters.add(fmt_liters(value))
    return {"time": times, "pct": pcts, "km": kms, "minutes": minutes, "liters": liters}


def expected_daylight_title(result: dict) -> tuple[str, int]:
    """Amendment 1 (derivation-mvp-plus-impl §12.2; SPEC-APP v1.1 §14.11 CL-MVP-7): the Daylight Window
    title TX-VIS-DAY and how many times it must be shown. Its two zoom bounds are recomputed here from
    the result's fields under CR AC-4 (the 15-minute grid, 15 minutes on each side, covering every time
    drawn), without `mtc_app.visual` or `tests/test_app_visual.py`. n is 0 without a recommended or
    representative candidate."""
    from datetime import timedelta

    def at(value: str) -> datetime:
        return datetime.fromisoformat(value)

    def floor15(t: datetime) -> datetime:
        m = (t.hour * 60 + t.minute) // 15 * 15
        return t.replace(hour=m // 60, minute=m % 60, second=0, microsecond=0)

    def ceil15(t: datetime) -> datetime:
        f = floor15(t)
        return f if f == t else f + timedelta(minutes=15)

    candidates = result.get("candidates") or []
    report = result.get("infeasibility_report")
    if result.get("recommended_plan_id") is not None:
        shown_id = result["recommended_plan_id"]
    elif report is not None and report.get("representative") is not None:
        shown_id = report["representative"]["plan_id"]
    else:
        return T.TX_VIS_DAY, 0
    (shown,) = [c for c in candidates if c["plan_id"] == shown_id]
    top = max(c["round_index"] for c in candidates)
    last = sorted((c for c in candidates if c["round_index"] == top), key=lambda c: c["departure_time"])
    others = [c for c in last if c is not shown and c.get("eta_safe_end")
              and [r["result"] for r in c["rule_results"] if r["rule_id"] == 1] == ["FAIL"]][:3]
    drawn = [shown] + others
    starts = [at(c["departure_time"]) for c in drawn]
    ends = [at(c[k]) for c in drawn for k in ("eta_typ_end", "eta_safe_end") if c.get(k)]
    ends += [at(v) for v in (shown.get("time_limit"), result["adopted_conditions"].get("latest_arrival")) if v]
    ends = ends or starts
    z0 = floor15(min(starts)) - timedelta(minutes=15)
    z1 = ceil15(max(ends)) + timedelta(minutes=15)
    return T.TX_VIS_DAY.format(**{"from": fmt_time(z0), "to": fmt_time(z1)}), 1


@pytest.mark.parametrize("case_id", ["feasible-attached", "conditional-rejected", "round-trip-break-direction",
                                     "replan-infeasible", "target-gpx", "default-margin", "evaluation-failed",
                                     "not-in-gazetteer"])
def test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field(case_id):
    at, result, _ = show_case(case_id)
    ok = allowed(result)
    strings = area_strings(at)
    title, n = expected_daylight_title(result)                         # Amendment 1 (§12.2, CL-MVP-7)
    prefix = T.TX_VIS_DAY.split("{from}")[0]
    assert strings.count(prefix) == strings.count(title) == n
    if n == 1:
        strings = strings.replace(title, "")
    bodies = [node.value for node in walk(at._tree) if kind(node) == "Html"]    # Amendment 2 (§13.2, CL-MVP-8)
    assert all(body.startswith(V.STYLE) and body.count("<style") == 1 for body in bodies)
    assert strings.count(V.STYLE) == len(bodies)
    strings = strings.replace(V.STYLE, "")
    found = 0
    for token in re.findall(r"(?<!\d)(\d{2}:\d{2})(?!\d)", strings):
        assert token in ok["time"], token
        found += 1
    for token in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)%", strings):
        assert token in ok["pct"], token
        found += 1
    for token in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?) 公里", strings):
        assert token in ok["km"] or token in ok["liters"], token
        found += 1
    for label, value in [v for k, v in leaves(at._tree) if k == "Metric"]:
        if label == T.LABEL_DISTANCE:
            assert value == fmt_km(result["route"]["distance_m"])
        elif label == T.LABEL_CARD_MARGIN:
            assert value in ok["minutes"] | {"—"}
        else:
            assert value in ok["time"] | {"—"}, (label, value)
        found += 1
    for frame in [v for k, v in leaves(at._tree) if k == "Dataframe"]:
        rows = table_rows(frame)
        by_time = {fmt_time(c["departure_time"]): c for c in R.last_round(result)}
        for row in rows:
            candidate = by_time[row[0]]
            assert row[3] == R.margin_text(candidate["time_margin_s"])
            assert row[1] == R._time_or_none(candidate["eta_typ_end"])
            assert row[2] == R._time_or_none(candidate["eta_safe_end"])
    assert found > 0


# ================================================================ RS-12 (CL-APP-7; U-22; CR-B2)

def condition_table(at) -> list[list[str]]:
    frames = [f for f in tables_in(at, 0) if len(f.columns) == 2 and T.LABEL_ROW_DATA_MODE in
              [plain(str(r[0])) for r in f.values.tolist()]]
    return table_rows(frames[0])


def test_rs12_the_adopted_conditions():
    at, result, _ = show_case("round-trip-break-direction")
    rows = dict(map(tuple, condition_table(at)))
    conditions = result["adopted_conditions"]
    assert list(rows) == ["日期", "最早可出發時間", "最晚回到出發點時間", "出發油量", "行程型態", "起點", "目的地或公路",
                          "途經點", "路線來源", "休息策略", "休息安排", "補給安排", "資料模式"]
    assert rows["日期"] == "2026-11-22" and rows["最早可出發時間"] == fmt_time(conditions["earliest_departure"])
    assert rows["最晚回到出發點時間"] == fmt_time(conditions["latest_arrival"]) and rows["出發油量"] == "21%"
    assert rows["行程型態"] == "來回" and rows["起點"] == "示範車站" and rows["途經點"] == "示範山莊"
    assert rows["路線來源"] == "路線引擎" and rows["休息策略"] == plan_texts.TX_REST_POLICY["default"]
    breaks = conditions["breaks"]
    assert [b["purpose"] for b in breaks] == ["refuel", "refuel", "rest"]
    assert rows["休息安排"] == "、".join([
        f"加油站（{breaks[0]['after_checkpoint_id']}）：10 分鐘（加油停留）",
        f"加油站（{breaks[1]['after_checkpoint_id']}）：10 分鐘（加油停留）",
        "途經點：20 分鐘（休息）"])                                       # the rider's break is at a waypoint
    assert rows["補給安排"] == "、".join(f"加油站（{s['checkpoint_id']}）" for s in conditions["refuel_stops"])
    assert rows["資料模式"] == "Snapshot Mode（固定的資料快照）"


def test_rs12_without_breaks_or_refuel_and_conflicts_above_the_table():
    result, meta = demo_result("feasible-attached")
    result["adopted_conditions"]["conflicts"] = [{"field": "plan_date", "free_text_value": "明天",
                                                  "adopted": "form", "message": "示範的衝突提示。"}]
    at = show(result, meta)
    rows = dict(map(tuple, condition_table(at)))
    assert rows["休息安排"] == "沒有休息" and rows["補給安排"] == "不加油"
    assert rows["休息策略"] == plan_texts.TX_REST_POLICY["none"]
    items = leaves(tab(at, 0))
    i = items.index(("Subheader", T.TITLE_CONDITIONS))
    assert items[i + 1] == ("Info", "示範的衝突提示。")


def test_rs12_the_checkpoint_kind_of_a_break():
    kinds = {"C-T": "turnaround", "C-S": "fuel_station"}
    assert R._break_label({"after_checkpoint_id": "C-R", "purpose": "refuel", "origin": "replan"}, kinds) == "加油站（C-R）"
    assert R._break_label({"after_checkpoint_id": "C-T", "purpose": "rest", "origin": "replan"}, kinds) == "折返點"
    assert R._break_label({"after_checkpoint_id": "C-S", "purpose": "rest", "origin": "rider_profile"},
                          kinds) == "加油站（C-S）"
    assert R._break_label({"after_checkpoint_id": "C-W", "purpose": "rest", "origin": "clarification"}, kinds) == "途經點"
    assert R._break_label({"after_checkpoint_id": "C-W", "purpose": "rest", "origin": "free_text"}, kinds) == "途經點"
    # CL-APP-15 (R-41-2): a system break whose kind the result does not state is TX-APP-CP-UNKNOWN.
    for origin in ("replan", "rider_profile"):
        assert R._break_label({"after_checkpoint_id": "C-U", "purpose": "rest", "origin": origin},
                              kinds) == "檢查點（C-U）"
    assert T.TX_APP_CP_UNKNOWN == "檢查點（{checkpoint_id}）"


def test_r41_2_the_system_break_of_replan_infeasible_is_an_unknown_checkpoint():
    at, result, _ = show_case("replan-infeasible")
    (item,) = result["adopted_conditions"]["breaks"]
    assert item["origin"] == "replan" and item["purpose"] == "rest"
    cid = item["after_checkpoint_id"]
    assert cid not in R._kinds(result)                                     # the result states no kind
    rows = dict(map(tuple, condition_table(at)))
    assert rows["休息安排"] == f"檢查點（{cid}）：{fmt_minutes(item['duration_s'])} 分鐘（休息）"


def test_rs12_a_route_error_has_unknown_values_as_a_dash():
    result = route_error_result("not_in_gazetteer", None, ("示範小鎮",))
    result["adopted_conditions"]["route_request"]["trip_type"] = None
    at = show(result, "loo_rule")
    rows = dict(map(tuple, condition_table(at)))
    assert rows["期限"] == fmt_time(result["adopted_conditions"]["latest_arrival"])
    assert rows["行程型態"] == "—" and rows["路線來源"] == "—"


# ================================================================ RS-15 to RS-18

def test_rs15_an_unknown_rule_has_the_four_items_and_the_self_check():
    at, result, _ = show_case("conditional-rejected")
    rule = [r for r in recommended(result)["rule_results"] if r["rule_id"] == 4][0]
    texts = kinds_texts(at, 1, "Markdown")
    assert f"**{T.LABEL_MISSING_ITEM}**：{T.RULE_NAMES[4]}：{rule['reason']}" in texts
    assert f"**{T.LABEL_REASON}**：{tables.REASON_CLASSES[rule['reason_class']]}：{rule['reason']}" in texts
    assert rule["evidence_ids"] == [] and f"**{T.LABEL_SOURCE_AND_TIME}**：{T.TX_APP_NO_SOURCE}" in texts
    assert f"**{T.LABEL_GUIDANCE}**：{rule['manual_check_guidance']}" in texts
    assert T.TX_APP_SELF_CHECK in kinds_texts(at, 1, "Caption")
    assert ":gray-badge[UNKNOWN 無法判定]" in texts and texts.count(":green-badge[PASS 通過]") == 4  # 1-3 and 5
    sources, meta = demo_result("conditional-rejected")
    rule4 = [r for r in recommended(sources)["rule_results"] if r["rule_id"] == 4][0]
    rule4["evidence_ids"] = ["EV-STATION", "EV-ETA"]
    texts2 = kinds_texts(show(sources, meta), 1, "Markdown")
    assert f"**{T.LABEL_SOURCE_AND_TIME}**：示範用的合成資料（—）、個人配速表與路線目錄（09:00）" in texts2


def test_rs16_rs17_rs18_the_validation_tab_of_a_plan():
    at, result, _ = show_case("round-trip-break-direction")
    texts = [v for _, v in leaves(tab(at, 1)) if isinstance(v, str)]
    candidate = recommended(result)
    order = [T.TX_RULES_HEADING.format(which=T.TX_RECOMMENDED_CANDIDATE, time=fmt_time(candidate["departure_time"])),
             T.TITLE_FINAL, T.TX_CANDIDATES_CAPTION, T.TITLE_REPLAN, T.TX_REPLAN_CAPTION,
             T.TX_APP_STOP[result["replan_rounds"][-1]["stop_reason"]]]
    positions = [texts.index(t) for t in order]
    assert positions == sorted(positions)
    final = texts.index(T.TITLE_FINAL)
    assert texts[final + 1:final + 3] == [f"**{T.RULE_NAMES[5]}**", ":green-badge[PASS 通過]"]
    frames = tables_in(at, 1)
    candidates = [f for f in frames if T.LABEL_CAND_TAG in table_columns(f)][0]
    assert table_columns(candidates) == [T.LABEL_CAND_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE,
                                         T.LABEL_CARD_MARGIN, T.LABEL_CAND_STATUS, T.LABEL_CAND_ISSUES, T.LABEL_CAND_TAG]
    rows = table_rows(candidates)
    last = R.last_round(result)
    assert {c["round_index"] for c in last} == {1} and len(rows) == len(last)          # the last round only
    assert [r[0] for r in rows] == sorted(r[0] for r in rows)
    assert [r[-1] for r in rows].count(T.TX_TAG_RECOMMENDED) == 1
    row = rows[[c["plan_id"] for c in last].index(candidate["plan_id"])]
    assert row[4] == "CONDITIONAL 有條件可行" and row[5] == "4（UNKNOWN）"
    replan = [f for f in frames if T.LABEL_ROUND_CHANGES in table_columns(f)][0]
    assert table_columns(replan) == [T.LABEL_ROUND, T.LABEL_ROUND_CHANGES, T.LABEL_ROUND_EVALUATED, T.LABEL_ROUND_BEST]
    assert table_rows(replan) == [
        [str(r["round_index"]), "—" if r["round_index"] == 0 else r["change_summary"], str(r["candidates_evaluated"]),
         T.STATUS_LABELS[r["best_status"]][0]] for r in result["replan_rounds"]]


def test_rs16_the_expander_and_no_row_selection():
    at, _, _ = show_case("feasible-attached")
    expanders = [n for n in walk(at._tree) if kind(n) == "Expander"]
    assert [e.label for e in expanders] == [T.TITLE_CANDIDATES]
    frame = [n for n in walk(at._tree) if kind(n) == "Dataframe"][0]
    assert list(frame.proto.selection_mode) == []                       # on_select="ignore": no row selection


@pytest.mark.parametrize("seconds, shown", [(-117, "-2 分"), (-60, "-1 分"), (-61, "-2 分"), (0, "0 分"),
                                            (479, "7 分"), (None, "—")])
def test_r41_3_the_time_margin_cl_app_16(seconds, shown):
    """CL-APP-16: 「{n} 分」; a negative margin is the overrun rounded up; None is 「—」 (DF-2 unchanged)."""
    assert R.margin_text(seconds) == shown


def test_r41_3_a_margin_that_is_not_an_int_fails_closed():
    for bad in (True, 1.5, "60"):
        with pytest.raises(TypeError):
            R.margin_text(bad)
    with pytest.raises(ValueError):
        fmt_minutes(-1)                                                    # DF-2 itself is unchanged


@pytest.mark.parametrize("case_id", ["replan-infeasible", "replan-found"])
def test_r41_3_the_demo_cases_with_a_negative_margin_render_without_the_internal_text(case_id):
    at = demo_plan(case_id)
    assert T.TX_APP_INTERNAL not in [plain(e.value) for e in at.error]
    result = stored(at, S.OUTCOME).result
    negative = [c for c in R.last_round(result) if c["time_margin_s"] is not None and c["time_margin_s"] < 0]
    assert [c["time_margin_s"] for c in negative] == [-117]
    frame = [n.value for n in walk(at._tree) if kind(n) == "Dataframe"][0]
    row = [r for r in table_rows(frame) if r[0] == fmt_time(negative[0]["departure_time"])][0]
    assert row[3] == "-2 分"


DEMO_PLAN_CASES = ["feasible-attached", "conditional-rejected", "round-trip-break-direction", "replan-found",
                   "replan-infeasible", "target-gpx", "default-margin", "coverage-zero", "evaluation-failed",
                   "not-in-gazetteer", "snapshot-missing"]


@pytest.mark.parametrize("case_id", DEMO_PLAN_CASES)
def test_r41_1_after_the_header_every_badge_is_one_rs2_rs3_or_rs5_requires(case_id):
    """CL-APP-14 (ii): in app/demo.py after 「規劃」, the first two badges are the header's (PG-3) and every
    other badge is a status label (RS-2), a route source label (RS-3) or the snapshot label (RS-5)."""
    at = demo_plan(case_id)
    result = stored(at, S.OUTCOME).result
    found = [n.value for n in walk(at._tree) if kind(n) == "Markdown" and "-badge[" in (n.value or "")]
    assert found[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]
    allowed = {f":{color}-badge[{text}]" for text, color in T.STATUS_LABELS.values()}
    allowed |= {f":gray-badge[{text}]" for text in T.ROUTE_SOURCE_LABELS.values()}
    allowed |= {":blue-badge[資料快照]"}
    rest = found[2:]
    assert all(b in allowed for b in rest), [b for b in rest if b not in allowed]
    if result["result_kind"] in ("plan", "infeasible"):
        assert rest and rest[0] == f":gray-badge[{T.ROUTE_SOURCE_LABELS[result['route']['route_source']]}]"
        assert any(b in {f":{c}-badge[{t}]" for t, c in T.STATUS_LABELS.values()} for b in rest)
    if result["result_kind"] == "plan":
        assert T.TX_APP_IDLE not in [plain(n.value) for n in walk(at.tabs[0]) if kind(n) == "Info"]
    if result["result_kind"] in NO_STATUS_KINDS:
        assert not [b for b in rest if b in {f":{c}-badge[{t}]" for t, c in T.STATUS_LABELS.values()}]


# R-41-1 (CL-APP-14 (i), CL-APP-22): tests/test_app_page.py differs from its APP-2 version (635b077,
# SHA-256 below) only in the three authorized changes, and the two lines of ING-3
# (decision-20261203-issue81-qda, CL-ING-7). It pins the content, not the line endings (the
# LF check does): CRLF is read as LF first; a lone CR is kept, so it fails.
# CL-CONF-9 (decision-20261203-issue85-qda-2): the last two pairs are the CL-CONF-8 bodies of CONF-4.
APP2_PAGE_TEST_SHA256 = "7ffad655527add0f7e905c7e44e9056f58f1c7b1a124f52909cd87670515ba98"
AUTHORIZED_LINES = (
    ('    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE] and in_tab(at, 1, "Info") == [T.TX_APP_IDLE]\n\n\n',
     '    assert T.TX_APP_IDLE not in in_tab(at, 0, "Info") and T.TX_APP_IDLE not in in_tab(at, 1, "Info")\n\n\n'),
    ('    assert badges(at) == [":blue-badge[資料快照]", ":violet-badge[模擬]"]\n',
     '    assert badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]\n'),
    ('    for path in APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]:\n'
     '        assert b"\\r\\n" not in path.read_bytes(), path.name\n',
     '    """The committed bytes are LF, whatever the checkout\'s line endings (TI-APP-EOL-1)."""\n'
     '    from app_support import assert_committed_lf\n'
     '\n'
     '    files = APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]\n'
     '    for path in files:\n'
     '        assert_committed_lf(path)\n'),
    ('    assert T.TX_APP_PROFILE_NOT_SET in inside and T.TX_APP_PROFILE_UPLOAD_PENDING in inside\n',
     '    assert T.TX_APP_PROFILE_NOT_SET in inside and T.TX_ING_NO_STORE in inside       # PF-3, DD-ING-12 (3)\n'),
    ('    assert T.TX_APP_PROFILE_UPLOAD_PENDING in inside\n',
     '    assert T.TX_ING_DEMO_NO_UPLOAD in inside                                    # DD-ING-12 (3)\n'),
    ('    for path in APP2_FILES:\n'
     '        for text in _module_strings(path):\n'
     '            for word in FORBIDDEN_WORDING:\n'
     '                assert word not in text, (path.name, word)\n',
     '    # CL-CONF-8 (decision-20261203-issue85-qda §3): 「警特報」 only inside 「不是…警特報」 (as check_wording).\n'
     '    for path in APP2_FILES:\n'
     '        for text in _module_strings(path):\n'
     '            for word in FORBIDDEN_WORDING:\n'
     '                if word != "警特報":\n'
     '                    assert word not in text, (path.name, word)\n'
     '            assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text), (path.name, "警特報")\n'),
    ('    for path in SPEC_APP_FILES:\n'
     '        for text in _module_strings(path):\n'
     '            for word in UI0_WORDING + FORBIDDEN_WORDING:\n'
     '                assert word not in text, (path.name, word)\n',
     '    # CL-CONF-8 (decision-20261203-issue85-qda §3): 「警特報」 only inside 「不是…警特報」 (as check_wording).\n'
     '    for path in SPEC_APP_FILES:\n'
     '        for text in _module_strings(path):\n'
     '            for word in UI0_WORDING + FORBIDDEN_WORDING:\n'
     '                if word != "警特報":\n'
     '                    assert word not in text, (path.name, word)\n'
     '            assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text), (path.name, "警特報")\n'),
    ('    if path.name == "demo.py" and (module == "mtc_demo" or module.startswith("mtc_demo.")):\n'
     '        return True\n'
     '    return False\n',
     '    if path.name == "demo.py" and (module == "mtc_demo" or module.startswith("mtc_demo.")):\n'
     '        return True\n'
     '    if path == APP_DIR / "main.py" and module == "moto_copilot.product.backend":\n'
     '        # CL-CONF-11 (decision-20261204-issue86-qda §3): DD-CONF-1, DD-CONF-15 (1); only these two names.\n'
     '        return names is not None and names <= {"ENTRY_ENV_FILE", "load_backend"}\n'
     '    return False\n'),
    # SPEC-APP v1.1 §14.6 (CR-02 MVP+ Wide, derivation-mvp-plus-impl §2.2): TX-APP-IDLE is now checked
    # word for word in UI_CR01_DELTA §15; the G3 prototype keeps its own words.
    ('    assert T.TX_APP_IDLE in prototype and T.TX_APP_INF_POINTER in prototype\n',
     '    assert f"「{T.TX_APP_IDLE}」" in delta and T.TX_APP_INF_POINTER in prototype\n'),
)


def test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines():
    import difflib
    import hashlib
    current = (ROOT / "tests" / "test_app_page.py").read_bytes().decode("utf-8").replace("\r\n", "\n")
    restored = current
    for old, new in AUTHORIZED_LINES:
        assert current.count(new) == 1 and old not in current
        restored = restored.replace(new, old, 1)
    assert hashlib.sha256(restored.encode("utf-8")).hexdigest() == APP2_PAGE_TEST_SHA256
    matcher = difflib.SequenceMatcher(None, restored.split("\n"), current.split("\n"), autojunk=False)
    changed = [i1 + 1 for tag, i1, _, _, _ in matcher.get_opcodes() if tag != "equal"]
    assert changed == [321, 511, 1045, 1160, 1291, 1307, 1310, 1346, 1448, 1496, 1499]   # the starting lines in the APP-2 text


def test_r41_1_the_page_test_still_passes_in_full():
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_app_page.py"],
                         capture_output=True, text=True, cwd=str(ROOT), timeout=900)
    assert out.returncode == 0, out.stdout[-600:]
    assert re.search(r"\b\d+ passed\b", out.stdout) and " failed" not in out.stdout


def test_rs17_no_candidates_and_an_unknown_stop_reason():
    result, meta = demo_result("replan-infeasible")
    result["replan_rounds"][0]["best_status"] = "NO_CANDIDATES"
    rows = R.replan_rows(result)
    assert rows[0][T.LABEL_ROUND_BEST] == T.TX_NO_CANDIDATES
    result["replan_rounds"][-1]["stop_reason"] = "other"
    show(result, meta, fails=True)
    result["replan_rounds"][-1]["stop_reason"] = "max_replans"
    result["replan_rounds"][0]["best_status"] = "MAYBE"
    with pytest.raises(KeyError):
        R.replan_rows(result)


# ================================================================ ER-1 through the page; H-2

def test_er1_an_exception_inside_the_results_shows_only_the_internal_text(monkeypatch):
    def boom(*args, **kwargs):
        raise KeyError(SECRET)

    monkeypatch.setattr(R, "render_trip_plan", boom)
    at = demo_plan("feasible-attached")
    assert [plain(e.value) for e in at.error] == [T.TX_APP_INTERNAL]
    strings = everything(at)
    assert "ZQX-APP3-SECRET" not in strings and not plan.has_coordinate_pair(area_strings(at))
    for key in S.RESULT_KEYS:
        assert stored(at, key) is None
    assert in_tabs(at) == [T.TX_APP_IDLE, T.TX_APP_IDLE]
    assert T.LABEL_DISTANCE not in [n.label for n in walk(at._tree) if kind(n) == "Metric"]   # route area emptied


def test_er1_the_page_calls_the_results_module():
    assert P.render_plan_result is R.render_plan_result


@pytest.mark.parametrize("case_id", ["feasible-attached", "round-trip-break-direction", "replan-infeasible",
                                     "target-gpx", "not-in-gazetteer", "evaluation-failed", "coverage-zero"])
def test_h2_no_coordinate_gpx_name_or_path_in_the_result_area(case_id):
    at, result, _ = show_case(case_id)
    strings = area_strings(at)
    for line in strings.splitlines():
        assert not plan.has_coordinate_pair(line), line[:40]
        assert not plan.has_gpx_name(line), line[:40]
    assert ".gpx" not in strings.lower()


def test_md_escapes_markdown_and_shows_the_text_literally():
    text = "示範 *a* _b_ [c](d) `e` $f$ <g> :red[h] 1. 2026-11-22 16:45 \\ #"
    escaped = R.md(text)
    assert plain(escaped) == text
    for special in "*_[]()`$<>:#\\.-":
        assert special not in re.sub(r"\\.", "", escaped), special
    assert R.md("一\n二") == "一 二"
    with pytest.raises(TypeError):
        R.md(None)


# ================================================================ E-7: texts and wording

def _module_strings(path: Path) -> set[str]:
    return {n.value for n in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def _plan_strings() -> set[str]:
    found = set()
    for module in (plan_texts, tables):
        for name in dir(module):
            if name.startswith("_"):
                continue
            item = getattr(module, name)
            if isinstance(item, type):
                continue
            if isinstance(item, str):
                found.add(item)
            elif hasattr(item, "values") and callable(item.values):
                for entry in item.values():
                    if isinstance(entry, str):
                        found.add(entry)
                    elif isinstance(entry, tuple):
                        found.update(e for e in entry if isinstance(e, str))
    # codes and field names (for example `snapshot_at` of SOURCE_TIME_FIELDS) are not texts
    return {s for s in found if len(s) > 1 and not re.fullmatch(r"[A-Z_]+|[a-z_]+", s)}


def test_e7_no_plan_text_is_copied_into_results_or_texts():
    plan_strings = _plan_strings()
    assert "去程" in plan_strings and "途經點" in plan_strings and "起點" in plan_strings
    for path in (RESULTS_PY, TEXTS_PY):
        copied = _module_strings(path) & plan_strings
        assert not copied, (path.name, copied)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_e7_r40_app3_2_the_cl_app_7_texts_are_word_for_word_the_record():
    qda = _read(QDA40)
    quoted = [T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN, T.LABEL_DISTANCE,
              T.TITLE_EXPLANATION, T.TITLE_CONDITIONS, T.TITLE_FUEL, T.TITLE_WEATHER, T.TITLE_SOURCES,
              T.TITLE_CANDIDATES, T.TITLE_REPLAN, T.TITLE_FINAL, T.LABEL_CITATIONS, *T.RULE_NAMES.values(),
              T.LABEL_MISSING_ITEM, T.LABEL_REASON, T.LABEL_SOURCE_AND_TIME, T.LABEL_GUIDANCE, T.LABEL_EV_ID,
              T.LABEL_EV_SOURCE, T.LABEL_EV_TYPE, T.LABEL_EV_TIME, T.LABEL_EV_VERSION, T.LABEL_EV_COVERAGE,
              "日期", "最早可出發時間", "出發油量", "行程型態", "起點", T.LABEL_ROW_DESTINATION, "途經點",
              T.LABEL_ROW_ROUTE_SOURCE, T.LABEL_ROW_REST_POLICY, T.LABEL_ROW_BREAKS, T.LABEL_ROW_REFUELS,
              T.LABEL_ROW_DATA_MODE, T.TX_NO_BREAK, T.TX_NO_REFUEL, *T.DATA_MODE_VALUES.values(),
              T.LABEL_CAND_DEPART, T.LABEL_CAND_STATUS, T.LABEL_CAND_ISSUES, T.LABEL_CAND_TAG,
              T.TX_TAG_RECOMMENDED, T.TX_REPRESENTATIVE, T.LABEL_FAIL_RULE, T.LABEL_FAIL_COUNT, T.LABEL_ROUND,
              T.LABEL_ROUND_CHANGES, T.LABEL_ROUND_EVALUATED, T.LABEL_ROUND_BEST, T.TX_NO_CANDIDATES]
    for text in quoted:
        assert f"「{text}」" in qda, text
    for text in (T.TX_CHECK_TITLE, T.TX_SOURCES_DEMO_CAPTION, T.TX_CANDIDATES_CAPTION, T.TX_FAIL_COUNTS_CAPTION,
                 T.TX_REPLAN_CAPTION):
        assert text in qda, text
    assert "「{checkpoint_label}：{fmt_minutes(duration_s)}（休息）」或「（加油停留）」" in qda   # CL-APP-7
    record = _read(RECORD)                                                 # CL-APP-16 adds 「分鐘」
    assert "「{checkpoint_label}：{fmt_minutes(duration_s)} 分鐘（休息）」或「（加油停留）」" in record
    assert T.TX_BREAK_REST == "{label}：{minutes} 分鐘（休息）" and T.TX_BREAK_REFUEL == "{label}：{minutes} 分鐘（加油停留）"
    assert "「{fmt_minutes(time_margin_s)} 分」" in record and "「-{fmt_minutes(−time_margin_s + 59)} 分」" in record
    assert T.TX_MARGIN == "{minutes} 分" and T.TX_MARGIN_NEGATIVE == "-{minutes} 分"
    assert "TX-APP-CP-UNKNOWN「檢查點（{checkpoint_id}）」" in record and T.TX_APP_CP_UNKNOWN == "檢查點（{checkpoint_id}）"
    assert "「{規則編號}（FAIL）」" in qda and T.TX_CAND_ISSUE == "{rule_id}（{result}）"


def test_e7_r39_app3_2_the_cl_app_4_texts_are_word_for_word_the_record():
    record = _read(RECORD)
    assert "「加油安排。安全保留油量 {reserve_pct}%，來自 Rider Profile。」" in record
    assert T.TX_FUEL_CAPTION == "加油安排。安全保留油量 {reserve_pct}%，來自 Rider Profile。"
    for text in (T.LABEL_FUEL_CHECKPOINT, T.LABEL_FUEL_LEG, T.LABEL_FUEL_WINDOW, T.LABEL_FUEL_LEFT,
                 T.LABEL_FUEL_REFUEL, T.LABEL_FUEL_STATUS, T.TX_REFUEL_YES, T.TX_REFUEL_NO):
        assert f"「{text}」" in record, text
    assert "「（{fmt_liters(fuel_on_arrival_l)} 公升）」" in record and T.TX_FUEL_LITERS == "（{liters} 公升）"
    assert T.TX_APP_STATION["NOT_APPLICABLE"] == "不適用"
    assert "「加油站（{checkpoint_id}）」" in _read(QDA39)


def test_e7_the_rs_texts_are_word_for_word_the_record_and_g3():
    record = _read(RECORD)
    for code, (text, color) in T.SOURCE_TYPE_LABELS.items():
        assert f"`{code}`「{text}」{color}" in record, code
    assert "「Planner 的補充說明」" in record and T.TX_PLANNER_SUPPLEMENT == "Planner 的補充說明"
    prototype = html.unescape(_read(PROTOTYPE))
    for n, name in T.RULE_NAMES.items():
        assert f'{n}: "{name}"' in prototype
    assert T.TX_CHECK_TITLE.replace("{n}", "${unknown.length}") in prototype
    for title in (T.TITLE_EXPLANATION, T.TITLE_CONDITIONS, T.TITLE_FUEL, T.TITLE_WEATHER, T.TITLE_SOURCES,
                  T.TITLE_REPLAN, T.TITLE_FINAL):
        assert f"<h3>{title}</h3>" in prototype, title
    assert f"<summary>{T.TITLE_CANDIDATES}（共" in prototype
    for column in (T.LABEL_EV_ID, T.LABEL_EV_SOURCE, T.LABEL_EV_TYPE, T.LABEL_EV_TIME, T.LABEL_EV_COVERAGE,
                   T.LABEL_FUEL_CHECKPOINT, T.LABEL_FUEL_WINDOW, T.LABEL_FUEL_LEFT, T.LABEL_FUEL_REFUEL,
                   T.LABEL_FUEL_STATUS, T.LABEL_CAND_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN,
                   T.LABEL_CAND_STATUS, T.LABEL_CAND_ISSUES, T.LABEL_FAIL_RULE, T.LABEL_FAIL_COUNT, T.LABEL_ROUND,
                   T.LABEL_ROUND_CHANGES, T.LABEL_ROUND_EVALUATED, T.LABEL_ROUND_BEST):
        assert f'<th scope="col">{column}</th>' in prototype, column
    assert T.TX_FUEL_CAPTION.replace("{reserve_pct}", "${MOCK.reservePct}") in prototype
    assert T.TX_FAIL_COUNTS_CAPTION.replace("{n}", "${res.candidates.length}") in prototype
    assert T.TX_REPLAN_CAPTION in prototype
    for text in ("沒有休息", "不加油", "Snapshot Mode（固定的資料快照）", "一般模式", "原因摘要：", "替代方案", "這不是有效的建議",
                 "逐條規則結果：", "推薦的候選", "出發前要確認的事項"):
        assert text in prototype, text
    for row in ("日期", "最早可出發時間", "出發油量", "休息安排", "補給安排", "資料模式"):
        assert f'["{row}"' in prototype, row
    flow = _read(UI_FLOW)
    for item in (T.LABEL_MISSING_ITEM, T.LABEL_REASON, T.LABEL_SOURCE_AND_TIME, T.LABEL_GUIDANCE):
        assert item in flow, item
    delta = _read(DELTA)
    assert T.LABEL_ROAD_NAMES in delta and "「路線引擎」「目標路線 GPX」「示範路線」" in delta and T.TX_REPRESENTATIVE in delta


FORBIDDEN_WORDING = ("P90", "百分位", "分位數", "警特報", "Google Maps", "已驗證", "經過驗證", "只留在", "不寫入磁碟",
                     "只在記憶體", "這台電腦", "只在你的電腦", "本機", "LLM 的表現", "實驗結果顯示", "官方")


def test_e7_no_forbidden_wording_in_results_or_texts():
    # CL-CONF-8 (decision-20261203-issue85-qda §3): 「警特報」 only inside 「不是…警特報」 (as check_wording).
    for path in (RESULTS_PY, TEXTS_PY):
        for text in _module_strings(path):
            for word in FORBIDDEN_WORDING:
                if word != "警特報":
                    assert word not in text, (path.name, word)
            assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text), (path.name, "警特報")


def test_e7_the_screens_have_no_forbidden_wording():
    for case_id in ("feasible-attached", "conditional-rejected", "replan-infeasible", "evaluation-failed"):
        strings = area_strings(show_case(case_id)[0])
        for word in FORBIDDEN_WORDING:
            assert word not in strings, (case_id, word)


# ================================================================ E-8: imports and forbidden names

STDLIB = set(sys.stdlib_module_names) - {"logging", "socket", "urllib", "http", "pickle", "subprocess",
                                          "shelve", "marshal", "tempfile", "shutil", "ftplib", "smtplib"}
FORBIDDEN_NAMES = {"open", "write_text", "write_bytes", "print", "getenv", "environ", "putenv", "secrets",
                   "exception", "unsafe_allow_html", "dotenv", "logging", "success", "html", "components",
                   "SpendAuthorization", "AnthropicTransport", "ValhallaClient", "exec", "eval", "pickle",
                   "deepcopy", "today", "utcnow", "now", "capture_locals", "excepthook", "TracebackException",
                   "format_exc", "print_exc", "session_state", "on_click", "on_change", "reason_code_entry",
                   "rerun", "rule5_log", "untraceable_values", "reason_code", "status_origin"}


def _names(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            yield node.id
        elif isinstance(node, ast.Attribute):
            yield node.attr
        elif isinstance(node, ast.keyword) and node.arg:
            yield node.arg
        elif isinstance(node, ast.alias):
            yield node.name.split(".")[-1]


RS19_FIELDS = {"rule5_log", "untraceable_values", "reason_code", "status_origin", "engine_time_s", "free_text",
               "failure", "changes", "text_origin"}


def _field_reads(tree):
    """The keys `results.py` reads: `x["key"]` and `x.get("key")`."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
            yield node.slice.value
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
              and node.args and isinstance(node.args[0], ast.Constant)):
            yield node.args[0].value


def test_e8_dd_app3_the_imports_of_results():
    seen = []
    for node in ast.walk(ast.parse(_read(RESULTS_PY))):
        if isinstance(node, ast.Import):
            seen += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            seen.append(("." * node.level) + (node.module or ""))
    assert seen
    for module in seen:
        top = module.split(".")[0]
        assert (module == "__future__" or top in STDLIB or module == "streamlit" or module == "."
                or module == "moto_copilot.plan" or module.startswith("moto_copilot.plan.")), module
        assert not module.startswith(("moto_copilot.pace", "moto_copilot.planner", "mtc_demo", "anthropic",
                                      "experiments", "ui0_", "moto_copilot.ingest", "moto_copilot.routing"))


def test_e8_dd_app5_rs19_no_forbidden_name_no_except_no_callback_and_no_session_state():
    tree = ast.parse(_read(RESULTS_PY))
    found = set(_names(tree)) & FORBIDDEN_NAMES
    assert not found, found
    reads = set(_field_reads(tree))
    assert {"route", "candidates", "explanation", "planner_text"} <= reads                # the check reads
    assert not reads & RS19_FIELDS, reads & RS19_FIELDS
    assert not [n for n in ast.walk(tree) if isinstance(n, (ast.ExceptHandler, ast.Try))]   # ER-1 is the page's
    source = _read(RESULTS_PY)
    for word in ("SpendAuthorization", "AnthropicTransport", "ValhallaClient", "st.secrets", "os.environ",
                 "unsafe_allow_html", "st.exception", "dotenv", "urllib", "httpx", "subprocess", "st.success"):
        assert word not in source, word
    assert re.search(r'"R[1-5]_[A-Z_]+"', source) is None                                # H-4: no reason code
    assert re.search(r"\brepr\(|\bisinstance\(outcome", source) is None


def test_e8_cl_app13_no_callback_in_app_processes_input():
    """CL-APP-13: the only callback of `app/` is the demo's case loader of APP-2 (unchanged)."""
    callbacks = []
    for path in sorted(APP_DIR.rglob("*.py")):
        if path.name.startswith("ui0_"):
            continue
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.keyword) and node.arg in ("on_click", "on_change", "on_submit", "on_select"):
                callbacks.append((path.name, ast.unparse(node.value)))
    assert callbacks == [("page.py", "_load_case")]


def test_e8_the_page_changes_only_the_result_place():
    tree = ast.parse(_read(PAGE_PY))
    assert "render_plan_result" not in [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    imports = [n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "results"]
    assert len(imports) == 1 and imports[0].level == 1 and [a.name for a in imports[0].names] == ["render_plan_result"]


def test_e8_the_new_files_use_lf():
    """The committed bytes are LF, whatever the checkout's line endings (TI-APP-EOL-1)."""
    from app_support import assert_committed_lf

    for path in (RESULTS_PY, TEXTS_PY, PAGE_PY, ROOT / "tests" / "app_support.py", Path(__file__)):
        assert_committed_lf(path)


# ================================================================ E-9

E9_SCRIPT = r"""
import sys
sys.path[:0] = [{src!r}, {app!r}]
import importlib
for name in {modules!r}:
    importlib.import_module(name)
bad = [m for m in sorted(sys.modules) if any(m == f or m.startswith(f + ".") for f in {forbidden!r})
       or m.startswith("ui0_") or m.startswith("experiments")]
print("BAD", bad)
print("HAS_RESULTS", "mtc_app.results" in sys.modules)
"""
E9_FORBIDDEN = ["anthropic", "moto_copilot.planner.llm", "mtc_demo", "ui0_mock_app", "ui0_scenarios", "ui0_texts",
                "ui0_guard", "experiments"]


def _loaded_after(modules, forbidden) -> str:
    script = E9_SCRIPT.format(src=str(SRC_DIR), app=str(APP_DIR), modules=list(modules), forbidden=list(forbidden))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout


def test_e9_importing_the_page_and_the_main_entry_loads_the_results_and_nothing_forbidden():
    out = _loaded_after(["mtc_app", "mtc_app.page", "mtc_app.texts", "mtc_app.backend", "streamlit"], E9_FORBIDDEN)
    assert "BAD []" in out and "HAS_RESULTS True" in out
    out = _loaded_after(["mtc_app.results"], E9_FORBIDDEN)
    assert "BAD []" in out


def test_e9_importing_the_demo_entry_loads_no_anthropic_no_skeleton_and_no_experiments():
    out = _loaded_after(["mtc_app", "mtc_app.page", "mtc_demo", "mtc_demo.backend"], ["anthropic", "experiments"])
    assert "BAD []" in out and "HAS_RESULTS True" in out


def test_e9_the_check_catches_what_it_must():
    out = _loaded_after(["mtc_app.page", "mtc_demo.backend"], E9_FORBIDDEN)
    assert "BAD []" not in out and "mtc_demo" in out
