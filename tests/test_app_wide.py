"""CR-02 MVP+ Wide (commit C): the page of SPEC-APP v1.1 §14.1 and the texts of §14.6.

`docs/governance/records/decisions/derivation-mvp-plus-impl.md` §2.2 and §5.1: Wide PG-1 (every
element in Mission Input or Trip Result, and the order inside each zone the same as PG-1), the order
of AC-11 inside the zones, V-1 (the operations, AppTest part) and V-2 (Wide part), the idle art of
CL-MVP-1, TX-APP-IDLE and TX-APP-NO-PLAN of §14.6, and the ninth pair of R-41-1. Only the demo entry
`app/demo.py` with synthetic data; no real API, no LLM, no network and no private data (the network
guard of `tests/app_support.py` is on for every test).
"""
from __future__ import annotations

import ast
import html

import pytest

from app_support import APP_DIR, ROOT, app_test, apptest_socketpair, assert_committed_lf, no_network_no_llm, walk
from moto_copilot.planner import run as RUN

import mtc_app.form as F
import mtc_app.page as P
import mtc_app.session as S
import mtc_app.texts as T
import mtc_app.visual as V
import mtc_demo.backend as DB
import test_app_results as TR
from test_app_visual import component_of, html_nodes, section_14_6

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

PAGE_PY = APP_DIR / "mtc_app" / "page.py"
DELTA = ROOT / "docs" / "ui" / "UI_CR01_DELTA.md"
PROTOTYPE = ROOT / "prototype" / "index.html"
G3_IDLE = "尚未規劃。填好上方的條件後按「規劃」。"                         # prototype/index.html, unchanged
OLD_NO_PLAN = "這次沒有產生計畫，原因見上方的訊息。"
VISUAL_RESULT = ("clock", "day", "mission", "matrix")


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test (as `test_app_results.guard`); the demo clock is fixed."""
    monkeypatch.setattr(DB, "_default_clock", lambda: TR.NOW)
    yield


# ================================================================ helpers

def main_block(at):
    return list(at._tree.children.values())[0]


def page_parts(at) -> tuple[list, object, list]:
    """(the three header columns, the brand strip, the two zones) of the Wide page."""
    parts = list(main_block(at).children.values())
    assert [TR.kind(p) for p in parts] == ["Block", "Html", "Block"]
    header = list(parts[0].children.values())
    zones = list(parts[2].children.values())
    assert [TR.kind(c) for c in header] == ["Column"] * 3
    assert [TR.kind(c) for c in zones] == ["Column"] * 2
    return header, parts[1], zones


def zones(at):
    return page_parts(at)[2]


def kinds_in(node) -> list[str]:
    return [TR.kind(n) for n in walk(node)]


def first(node, test) -> int:
    for i, n in enumerate(walk(node)):
        if test(n):
            return i
    raise AssertionError("not found")


def is_button(key):
    return lambda n: TR.kind(n) == "Button" and n.key == key


def texts_of(node, kind: str) -> list[str]:
    return [TR.text_of(n) for n in walk(node) if TR.kind(n) == kind]


def demo_loaded(case_id: str):
    at = app_test("demo.py").run()
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    assert not at.exception
    return at


def plan(at):
    at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    return at


def stale_warnings(node) -> list[str]:
    return [w for w in texts_of(node, "Warning") if w.startswith("結果已過期")]


# ================================================================ PG-1 (Wide), §14.1

def test_wide_the_page_is_set_to_the_wide_layout():
    tree = ast.parse(PAGE_PY.read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "set_page_config"]
    assert len(calls) == 1
    layout = {k.arg: k.value.value for k in calls[0].keywords if isinstance(k.value, ast.Constant)}
    assert layout["layout"] == "wide"


def test_wide_pg1_the_header_row_the_strip_and_the_two_zones():
    at = app_test("demo.py").run()
    assert not at.exception
    (mark, name, tags), strip, (mission, result) = page_parts(at)
    assert html_nodes(mark) == [V.STYLE + V.brand_logo()]
    assert texts_of(name, "Title") == [T.TX_APP_TITLE] and kinds_in(name) == ["Column", "Title"]
    assert [n.value for n in walk(tags) if TR.kind(n) == "Markdown"] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]
    assert strip.value == V.STYLE + V.brand_strip()
    assert not [b for b in html_nodes(at._tree) if component_of(b) == "band"]          # no Centered band
    children = list(mission.children.values())                                       # one bordered container
    assert len(children) == 1 and TR.kind(children[0]) == "Block" and "border: true" in str(children[0].proto)
    assert "Tab" not in kinds_in(mission) and "TextArea" in kinds_in(mission)
    assert "TextArea" not in kinds_in(result) and "Button" not in kinds_in(result)
    assert kinds_in(result).count("Tab") == 2


def test_wide_pg1_the_order_inside_mission_input_is_pg1():
    at = TR.demo_plan("feasible-attached")
    mission = zones(at)[0]
    select = first(mission, lambda n: TR.kind(n) == "Selectbox" and n.key == P.K_DEMO_SELECT)   # PG-4
    planner = first(mission, lambda n: TR.kind(n) == "Header" and TR.text_of(n) == T.LABEL_PLANNER)  # (3)
    text = first(mission, lambda n: TR.kind(n) == "TextArea")
    button = first(mission, is_button(F.K_PLAN))
    status = first(mission, lambda n: TR.kind(n) == "Status")                       # (4) SS-6
    route = first(mission, lambda n: TR.kind(n) == "Metric" and n.label == T.LABEL_DISTANCE)   # (6) RS-3
    assert select < planner < text < button < status < route
    assert "Metric" not in [TR.kind(n) for n in walk(zones(at)[1]) if getattr(n, "label", None) == T.LABEL_DISTANCE]


def test_wide_pg1_the_order_inside_trip_result_is_pg1_and_the_stale_notice_is_above_the_tabs():
    at = TR.demo_plan("feasible-attached")
    before = TR.stored(at, S.OUTCOME)
    at.number_input(key=F.K_FUEL).set_value(55.0).run()
    mission, result = zones(at)
    stale = T.TX_APP_STALE.format(reason=T.TX_APP_STALE_FIELDS.format(fields="出發油量"))
    assert stale_warnings(result) == [stale] and stale_warnings(mission) == []           # (7) in Trip Result
    notice = first(result, lambda n: TR.kind(n) == "Warning" and TR.text_of(n) == stale)
    tabs = first(result, lambda n: TR.kind(n) == "Tab")
    assert notice < tabs                                                              # (7) before (8)
    assert TR.stored(at, S.OUTCOME) is before                                         # kept, not recomputed
    assert [component_of(b) for b in html_nodes(at.tabs[0])] == ["clock", "day"]


# ================================================================ V-1 (AppTest part), Wide

def test_v1_1_plan_shows_the_clock_the_four_cards_and_the_window_in_trip_result():
    at = TR.demo_plan("feasible-attached")
    result = zones(at)[1]
    assert [component_of(b) for b in html_nodes(result)] == ["clock", "day", "mission", "matrix"]
    labels = [n.label for n in walk(at.tabs[0]) if TR.kind(n) == "Metric"]
    assert labels == [T.TX_APP_CARD_DEPART, T.LABEL_CARD_TYP, T.LABEL_CARD_SAFE, T.LABEL_CARD_MARGIN]
    assert not [b for b in html_nodes(at._tree) if component_of(b) == "idle"]


def test_v1_2_3_a_changed_field_marks_the_result_stale_and_planning_again_clears_it():
    at = TR.demo_plan("feasible-attached")
    first_outcome = TR.stored(at, S.OUTCOME)
    at.number_input(key=F.K_FUEL).set_value(55.0).run()
    assert len(stale_warnings(zones(at)[1])) == 1 and TR.stored(at, S.OUTCOME) is first_outcome
    plan(at)
    assert stale_warnings(at._tree) == []
    assert TR.stored(at, S.OUTCOME) is not first_outcome
    assert isinstance(TR.stored(at, S.OUTCOME), RUN.PlanOutcome)
    assert [component_of(b) for b in html_nodes(at.tabs[0])] == ["clock", "day"]


def test_v1_4_5_clarification_and_the_route_block_are_in_mission_input():
    at = plan(demo_loaded("one-round-several-questions"))
    assert isinstance(TR.stored(at, S.OUTCOME), RUN.Clarification)
    mission, result = zones(at)
    assert "ChatMessage" in kinds_in(mission) and "ChatMessage" not in kinds_in(result)
    assert texts_of(at.tabs[0], "Info") == [T.TX_APP_IDLE]                          # SS-8
    assert not [b for b in html_nodes(at._tree) if component_of(b) == "idle"]       # an outcome: no idle art
    [b for b in at.button if (b.key or "").endswith("-reply")][0].click().run()      # nothing answered
    assert T.TX_APP_CLARIFY_INCOMPLETE in texts_of(zones(at)[0], "Error")
    at = TR.demo_plan("one-round-several-questions")
    assert isinstance(TR.stored(at, S.OUTCOME), RUN.PlanOutcome)
    mission = zones(at)[0]
    button = first(mission, is_button(F.K_PLAN))
    route = first(mission, lambda n: TR.kind(n) == "Metric" and n.label == T.LABEL_DISTANCE)   # (6) after (5)
    assert button < route and [component_of(b) for b in html_nodes(at.tabs[0])] == ["clock", "day"]


@pytest.mark.parametrize("case_id, order", [("replan-found", ["mission", "matrix"]),          # RS-15
                                            ("replan-infeasible", ["matrix", "mission"])])    # RS-7
def test_v1_6_replanning_shows_the_record_the_matrix_and_mission_validation(case_id, order):
    at = TR.demo_plan(case_id)
    assert [component_of(b) for b in html_nodes(at.tabs[1])] == order
    assert T.TITLE_REPLAN in [TR.text_of(n) for n in walk(at.tabs[1])]
    assert all(component_of(b) in VISUAL_RESULT for b in html_nodes(zones(at)[1]))


def test_v1_no_plan_shows_the_new_no_plan_text_in_both_tabs():
    at = plan(demo_loaded("planner-unavailable"))
    assert isinstance(TR.stored(at, S.OUTCOME), RUN.PlannerUnavailable)
    assert texts_of(at.tabs[0], "Info") == [T.TX_APP_NO_PLAN] and texts_of(at.tabs[1], "Info") == [T.TX_APP_NO_PLAN]
    assert [component_of(b) for b in html_nodes(zones(at)[1])] == []                 # no idle art, no visual


def test_v1_a_route_error_draws_no_visual_component():
    at = plan(demo_loaded("snapshot-missing"))
    assert [component_of(b) for b in html_nodes(zones(at)[1])] == []
    assert [component_of(b) for b in html_nodes(at._tree)] == ["logo", "strip"]


# ================================================================ CL-MVP-1: the idle art

def test_cl_mvp_1_the_idle_art_comes_before_tx_app_idle_only_without_an_outcome():
    at = app_test("demo.py").run()
    assert TR.stored(at, S.OUTCOME) is None
    items = TR.leaves(at.tabs[0])
    assert [component_of(v) if k == "Html" else (k, v) for k, v in items] == ["idle", ("Info", T.TX_APP_IDLE)]
    assert html_nodes(at.tabs[0]) == [V.STYLE + V.idle_art()] and html_nodes(at.tabs[1]) == []
    assert texts_of(at.tabs[1], "Info") == [T.TX_APP_IDLE]
    at = demo_loaded("feasible-attached")                                             # loading is no outcome
    assert TR.stored(at, S.OUTCOME) is None and html_nodes(at.tabs[0]) == [V.STYLE + V.idle_art()]
    plan(at)
    assert isinstance(TR.stored(at, S.OUTCOME), RUN.PlanOutcome)
    assert not [b for b in html_nodes(at._tree) if component_of(b) == "idle"]


# ================================================================ §14.6: TX-APP-IDLE, TX-APP-NO-PLAN

def test_s14_6_the_two_texts_are_word_for_word_the_record_and_the_delta():
    assert T.TX_APP_IDLE == "尚未規劃。填好 Trip Planner 的條件後按「規劃」。"
    assert T.TX_APP_NO_PLAN == "這次沒有產生計畫，原因見 Trip Planner 的訊息。"
    record, delta = section_14_6(), DELTA.read_text(encoding="utf-8")
    for text in (T.TX_APP_IDLE, T.TX_APP_NO_PLAN):
        assert f"「{text}」" in record and f"「{text}」" in delta, text
    assert G3_IDLE in html.unescape(PROTOTYPE.read_text(encoding="utf-8"))          # the G3 prototype keeps its words
    assert G3_IDLE != T.TX_APP_IDLE and OLD_NO_PLAN != T.TX_APP_NO_PLAN


def test_r41_1_the_ninth_pair_is_strictly_inside_the_c_and_g3_text_test():
    """derivation-mvp-plus-impl §2.2: the ninth pair of R-41-1 is one line of
    `test_e7_the_c_and_g3_texts_are_word_for_word_their_sources` only (as `test_cl_conf_11_…`)."""
    page = (ROOT / "tests" / "test_app_page.py").read_bytes().decode("utf-8").replace("\r\n", "\n")
    lines = page.split("\n")
    name = "test_e7_the_c_and_g3_texts_are_word_for_word_their_sources"
    function = {n.name: n for n in ast.parse(page).body if isinstance(n, ast.FunctionDef)}[name]
    assert len(TR.AUTHORIZED_LINES) == 9
    old, new = TR.AUTHORIZED_LINES[8]
    body = "\n".join(lines[function.lineno:function.end_lineno]) + "\n"
    assert page.count(new) == 1 and new in body and old not in page
    for text in (old, new):
        assert text.endswith("\n") and text.count("\n") == 1
        assert text.startswith("    assert ") and not text.lstrip().startswith("def "), text


def test_the_changed_files_use_lf():
    for path in (PAGE_PY, APP_DIR / "mtc_app" / "texts.py", ROOT / "tests" / "test_app_wide.py"):
        assert_committed_lf(path)
