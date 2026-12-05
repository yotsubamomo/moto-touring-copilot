"""SPEC-APP v1 APP-4: the end-to-end integration of the two entry points (Issue #42).

Headless Streamlit AppTest of `app/demo.py` and `app/main.py` (no server is started by these tests),
plus AST and subprocess checks. Everything is synthetic: the demo backend's synthetic inputs and its
scripted Planner replies (`DemoTransport`). Every test runs under the network guard and the
`anthropic.Anthropic` construction counter of `tests/app_support.py` (E-4, with the loopback-only
socketpair of CL-APP-8); no real API, no LLM and no network is used. The Planner replies are
scripts: the screens only show how the program handles those replies; they are not a language
model's behaviour, not a real trip and not AB-1, AB-9, E1 Lite or E2.

- AC(1): every demo case, loaded and planned (and answered) through `app/demo.py`; wrappers count
  `run.start_plan`, `run.continue_plan`, the `LlmPlanner` steps and `DemoTransport.send`, and the
  stored outcome is the very object the backend returned. The screen of each case is checked
  against the APP-2 and APP-3 rules (with R-41-APP4-1, R-41-APP4-2 and R-40-APP4-1).
- AC(2): `app/main.py` with several inputs: always TX-APP-NOT-READY, no `start_plan`, no file.
- AC(3): one session, two cases, fields changed in between (SS-4, SS-5, SS-7).
- AC(4): the wording scan of every screen (`FORBIDDEN_WORDING`; the negation of 「警特報」 only).
- R-39-APP4-1: an audit hook (`sys.addaudithook`) in a child process observes every `open` and
  file-changing event of a full demo and product run; the only writes are the DM-2 directory and
  the known `tempfile` probe file (CL-APP-5).
- R-40-APP4-4: every Streamlit callback of `app/` is listed; the SPEC-APP one processes no input.
- E-4, E-8, E-9 for this module.
"""
from __future__ import annotations

import ast
import builtins
import io
import json
import math
import os
import re
import socket
import subprocess
import sys
from datetime import datetime, time
from pathlib import Path

import pytest

from app_support import (
    APP_DIR,
    PLUS8,
    ROOT,
    SRC_DIR,
    NetworkUsed,
    app_test,
    apptest_socketpair,
    loopback_socketpair,
    no_network_no_llm,
    walk,
)
from moto_copilot import plan as PLAN
from moto_copilot.plan import fmt_km, fmt_pct, fmt_time, texts as plan_texts
from moto_copilot.plan.tables import CHECKPOINT_KIND_LABELS
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm.steps import LlmPlanner

import mtc_app.backend as BE
import mtc_app.form as F
import mtc_app.page as P
import mtc_app.session as S
import mtc_app.texts as T
import mtc_demo.backend as DB
from mtc_demo import cases as C
from mtc_demo.fixtures import DEMO_DAY
from mtc_demo.scripted import DemoTransport

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
COORD_SENTINEL = "0.1234, 0.5678"          # CL-APP-12 (R-40-APP4-3): a new sentinel near 0°N, 0°E
THIS_FILE = Path(__file__)

# DM-4: case -> (outcome type, result_kind, plan status, planner_text_status, answers of the one
# round of questions). The answers are those of DM-4 (3), (4); `break-blocked` replies with the
# optional direction question left empty (DM-4 (13)).
EXPECTED = {
    "feasible-attached": (RUN.PlanOutcome, "plan", "FEASIBLE", "attached", None),
    "conditional-rejected": (RUN.PlanOutcome, "plan", "CONDITIONAL", "rejected", None),
    "round-trip-break-direction": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", {0: "回程"}),
    "one-round-several-questions": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached",
                                    {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"}),
    "replan-found": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", None),
    "replan-infeasible": (RUN.PlanOutcome, "infeasible", None, None, None),
    "not-in-gazetteer": (RUN.PlanOutcome, "route_error", None, None, None),
    "snapshot-missing": (RUN.PlanOutcome, "route_error", None, None, None),
    "evaluation-failed": (RUN.PlanOutcome, "evaluation_failed", None, None, None),
    "preparation-failed": (RUN.PreparationFailed, None, None, None, None),
    "planner-unavailable": (RUN.PlannerUnavailable, None, None, None, None),
    "refuel-unsupported": (RUN.RefuelUnsupported, None, None, None, None),
    "break-blocked": (RUN.BreakBlocked, None, None, None, {}),
    "form-blocked": (RUN.FormBlocked, None, None, None, None),
    "target-gpx": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", None),
    "coverage-zero": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", None),
    "default-margin": (RUN.PlanOutcome, "plan", "CONDITIONAL", "attached", None),
}
CASE_IDS = [c.case_id for c in C.CASES]


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test (and every AppTest run) of this module: `no_network_no_llm` with the
    loopback-only socketpair of `tests/app_support.py` (CL-APP-8, R-40-APP4-1); the demo's clock is
    fixed."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    yield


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


def test_e4_cl_app8_the_socketpair_connects_only_to_itself_and_an_apptest_is_under_the_guard():
    if sys.platform == "win32":
        assert socket.socketpair is loopback_socketpair
    a, b = socket.socketpair()
    try:
        a.sendall(b"x")
        assert b.recv(1) == b"x"
    finally:
        a.close()
        b.close()
    at = app_test("demo.py").run()
    import anthropic
    assert anthropic.Anthropic.__name__ == "CountingAnthropic"
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    with pytest.raises(NetworkUsed):
        loopback_socketpair(socket.AF_INET6)
    assert not at.exception


def test_r40_app4_3_the_new_sentinel_is_a_coordinate_pair_near_zero():
    assert PLAN.has_coordinate_pair(COORD_SENTINEL) and PLAN.has_coordinate_pair("0.5678 0.1234")
    assert all(abs(float(v)) < 1 for v in COORD_SENTINEL.split(", "))


# ================================================================ helpers

def kind(node) -> str:
    return type(node).__name__


def plain(text: str) -> str:
    """A markdown text with its backslash escapes removed (what the reader sees)."""
    return re.sub(r"\\(.)", r"\1", text)


def text_of(node):
    for name in ("value", "body", "label"):
        try:
            found = getattr(node, name)
        except Exception:  # noqa: BLE001 - a node without that field
            continue
        if isinstance(found, str):
            return plain(found)
    return None


def nodes(at) -> list:
    return list(walk(at._tree))


SKIP_KINDS = ("ElementTree", "Block", "Tab", "Column", "Expander", "SpecialBlock")


def frame_cells(frame) -> list[list[str]]:
    return [[plain(str(v)) for v in row] for row in frame.values.tolist()]


def frame_columns(frame) -> list[str]:
    return [plain(str(c)) for c in frame.columns]


def visible(node) -> list[str]:
    """Every visible string under `node`: texts, labels, options, metric values, table columns and
    cells, expander and tab labels (unescaped)."""
    out = []
    for n in walk(node):
        k = kind(n)
        if k in ("Table", "Dataframe"):
            out += frame_columns(n.value)
            out += [cell for row in frame_cells(n.value) for cell in row]
            continue
        if k == "Metric":
            out += [plain(str(n.label)), plain(str(n.value))]
            continue
        for name in ("label", "value", "body", "placeholder", "help"):
            try:
                value = getattr(n, name)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(value, str):
                out.append(plain(value))
        try:
            options = n.options
        except Exception:  # noqa: BLE001
            options = None
        if isinstance(options, (list, tuple)):
            out += [plain(str(o)) for o in options]
    return out


def page_text(at) -> str:
    return "\n".join(visible(at._tree))


def texts(node, wanted: str) -> list[str]:
    return [text_of(n) for n in walk(node) if kind(n) == wanted and text_of(n) is not None]


def metrics(node) -> dict[str, str]:
    return metrics_of(walk(node))


def metrics_of(found) -> dict[str, str]:
    return {plain(str(n.label)): plain(str(n.value)) for n in found if kind(n) == "Metric"}


def frames(node, wanted=("Table", "Dataframe")) -> list:
    return [n.value for n in walk(node) if kind(n) in wanted]


def badges(node) -> list[str]:
    """The `st.badge` elements (Markdown nodes `:<colour>-badge[...]`), in page order."""
    return [n.value for n in walk(node) if kind(n) == "Markdown" and "-badge[" in (n.value or "")]


def badge(spec: tuple[str, str]) -> str:
    text, color = spec
    return f":{color}-badge[{text}]"


def before_tabs(at) -> list:
    every = nodes(at)
    first = [i for i, n in enumerate(every) if kind(n) == "Tab"][0]
    return every[:first]


def stored(at, key):
    """A session state value, read through the `mtc_app.session` constant (CL-APP-11, R-40-APP4-2)."""
    try:
        return at.session_state[key]
    except KeyError:
        return None


def time_or_dash(value) -> str:
    return "—" if value is None else fmt_time(value)


def margin_oracle(seconds) -> str:
    """CL-APP-16, computed here: 「{floor(s/60)} 分」, or the overrun rounded up 「-{ceil(-s/60)} 分」."""
    if seconds is None:
        return "—"
    if seconds < 0:
        return f"-{math.ceil(-seconds / 60)} 分"
    return f"{seconds // 60} 分"


def recommended(result: dict) -> dict:
    (found,) = [c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    return found


def last_round(result: dict) -> list[dict]:
    if not result["candidates"]:
        return []
    top = max(c["round_index"] for c in result["candidates"])
    return [c for c in result["candidates"] if c["round_index"] == top]


def break_label_oracle(result: dict, item: dict) -> str:
    """CL-APP-15, computed here from the result only: refuel -> fuel station; the kind of a fuel plan
    checkpoint or the turnaround; a rider's own break -> waypoint; otherwise TX-APP-CP-UNKNOWN."""
    cid = item["after_checkpoint_id"]
    if item["purpose"] == "refuel":
        return f"{CHECKPOINT_KIND_LABELS['fuel_station']}（{cid}）"
    stated = {cp["checkpoint_id"]: cp["kind"] for c in result["candidates"] for cp in c["fuel_plan"]["checkpoints"]}
    if result["route"] is not None and result["route"]["turnaround_checkpoint_id"] is not None:
        stated[result["route"]["turnaround_checkpoint_id"]] = "turnaround"
    found = stated.get(cid)
    if found is None and item["origin"] in ("free_text", "clarification"):
        found = "waypoint"
    if found is None:
        return f"檢查點（{cid}）"
    return plan_texts.checkpoint_label(None, found, cid)


# ---------------------------------------------------------------- the wrappers (AC(1))

@pytest.fixture
def traced(monkeypatch):
    """Counts (and the returned objects) of `run.start_plan` and `run.continue_plan`, the three
    `LlmPlanner` steps, `DemoTransport.send` (counts only; no text is kept), `LlmPlanner()` and
    `backend.new_context`."""
    seen = {"start_plan": [], "continue_plan": 0, "returned": [], "steps": [], "send": 0, "planners": 0,
            "contexts": 0}
    start, cont = RUN.start_plan, RUN.continue_plan

    def start_plan(form, ctx):
        seen["start_plan"].append(form)
        out = start(form, ctx)
        seen["returned"].append(out)
        return out

    def continue_plan(pending, answers, ctx):
        seen["continue_plan"] += 1
        out = cont(pending, answers, ctx)
        seen["returned"].append(out)
        return out

    monkeypatch.setattr(RUN, "start_plan", start_plan)
    monkeypatch.setattr(RUN, "continue_plan", continue_plan)
    for step in ("understand", "replan", "explain"):
        real = getattr(LlmPlanner, step)

        def wrapper(self, request, _real=real, _step=step):
            assert type(self) is LlmPlanner
            seen["steps"].append(_step)
            return _real(self, request)

        monkeypatch.setattr(LlmPlanner, step, wrapper)
    real_init = LlmPlanner.__init__

    def init(self, transport):
        assert type(transport) is DemoTransport
        seen["planners"] += 1
        real_init(self, transport)

    monkeypatch.setattr(LlmPlanner, "__init__", init)
    real_send = DemoTransport.send

    def send(self, system, user_text):
        seen["send"] += 1
        return real_send(self, system, user_text)

    monkeypatch.setattr(DemoTransport, "send", send)
    for backend in (DB.DemoBackend, BE.ProductBackend):
        real_context = backend.new_context

        def new_context(self, *, request_id, now, _real=real_context):
            seen["contexts"] += 1
            return _real(self, request_id=request_id, now=now)

        monkeypatch.setattr(backend, "new_context", new_context)
    yield seen


def demo_run(case_id: str, *, answer: bool = True):
    """`app/demo.py`: load the case, press 「規劃」 and (when asked) answer and reply once."""
    at = app_test("demo.py").run()
    assert not at.exception
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    if answer and isinstance(stored(at, S.OUTCOME), RUN.Clarification):
        reply_with(at, EXPECTED[case_id][4])
    return at


def reply_with(at, answers: dict):
    request_id = stored(at, S.PENDING_CTX).request_id
    for number, choice in answers.items():
        (radio,) = [r for r in at.radio if r.key == S.question_key(request_id, number)]
        radio.set_value(choice)
    at.run()
    (button,) = [b for b in at.button if (b.key or "").endswith("-reply")]
    button.click().run()
    assert not at.exception
    return at


# ================================================================ the screen checks

STATUS_TEXTS = [text for text, _ in T.STATUS_LABELS.values()]
HEADER = [badge(T.LABEL_SNAPSHOT), badge(T.LABEL_SIMULATED)]
ALLOWED_AFTER_HEADER = ({badge(spec) for spec in T.STATUS_LABELS.values()}
                        | {f":gray-badge[{text}]" for text in T.ROUTE_SOURCE_LABELS.values()}
                        | {badge(T.LABEL_SNAPSHOT)})
TYPE_CELL = re.compile(r"^:violet-badge\[模擬\] (" + "|".join(re.escape(t) for t, _ in T.SOURCE_TYPE_LABELS.values())
                       + r")$")


def check_badges(at, header: list[str] | None = None) -> None:
    """R-41-APP4-1, R-41-APP4-2 (CL-APP-17): the header's badges come first (the demo's two by
    default); every later `st.badge` is an RS-2, RS-3 or RS-5 label; a badge inside a table cell is
    only in the evidence table's 「來源類型」 column, and in the demo it is always 「模擬」 with the
    stated type beside it."""
    header = HEADER if header is None else header
    found = badges(at._tree)
    assert found[:len(header)] == header, found[:len(header)]
    rest = found[len(header):]
    assert all(b in ALLOWED_AFTER_HEADER for b in rest), [b for b in rest if b not in ALLOWED_AFTER_HEADER]
    for frame in frames(at._tree):
        columns = frame_columns(frame)
        assert not any("-badge[" in c for c in columns)
        for row in frame_cells(frame):
            for column, cell in zip(columns, row):
                if "-badge[" in cell:
                    assert column == T.LABEL_EV_TYPE, (column, cell)
        if T.LABEL_EV_TYPE in columns:
            j = columns.index(T.LABEL_EV_TYPE)
            for row in frame_cells(frame):
                assert TYPE_CELL.match(row[j]), row[j]


FORBIDDEN_WORDING = ("P90", "p90", "百分位", "分位數", "Google Maps", "Google 地圖", "谷歌", "已驗證", "經過驗證",
                     "驗證過", "已證實", "只留在", "不寫入磁碟", "不會寫入磁碟", "只在記憶體", "這台電腦", "只在你的電腦",
                     "本機", "LLM 的表現", "語言模型的表現", "實驗結果顯示", "E1 Lite", "AB-1", "官方", "比導航準確",
                     "更準確")
WARNING_NEGATION = re.compile(r"不是[^。]*警特報")


def check_wording(strings: str) -> None:
    """AC(4), E-7: none of `FORBIDDEN_WORDING`; 「警特報」 only inside 「不是…警特報」."""
    for word in FORBIDDEN_WORDING:
        assert word not in strings, word
    for line in strings.splitlines():
        if "警特報" in line:
            assert WARNING_NEGATION.search(line), line[:60]


def check_no_location(strings: str) -> None:
    """H-2, E-3: no coordinate pair, no GPX file name and no path on the screen."""
    for line in strings.splitlines():
        assert not PLAN.has_coordinate_pair(line), line[:40]
        assert not PLAN.has_gpx_name(line), line[:40]
    assert ".gpx" not in strings.lower() and ":\\" not in strings


def check_demo_frame(at, case) -> None:
    """Common to every demo screen: no exception and no TX-APP-INTERNAL; the banner; the fixed
    date and its TX-APP-DEMO-DATE caption (CL-APP-9, R-40-APP4-1); the badges; the wording."""
    assert not at.exception
    assert T.TX_APP_INTERNAL not in [text_of(e) for e in at.error]
    assert T.TX_APP_DEMO_BANNER in [text_of(i) for i in at.info]
    field = at.date_input(key=F.K_DATE)
    assert field.value == case.preset.plan_date == DEMO_DAY and field.proto.disabled is True
    every = nodes(at)
    i = [k for k, n in enumerate(every) if kind(n) == "DateInput"][0]
    assert kind(every[i + 1]) == "Caption" and text_of(every[i + 1]) == T.TX_APP_DEMO_DATE
    check_badges(at)
    strings = page_text(at)
    check_wording(strings)
    check_no_location(strings)


def check_no_plan(at) -> None:
    """D13, D14, S3, CR-C2 (RS-1): no status text, no 「最晚的可行出發時間」, no candidate table."""
    strings = page_text(at)
    for status in STATUS_TEXTS:
        assert status not in strings, status
    assert T.TX_APP_CARD_DEPART not in strings and T.TITLE_CANDIDATES not in strings
    assert not frames(at._tree, ("Dataframe",))


def check_plan(at, result: dict, meta, text_status: str, case) -> None:
    """RS-1, RS-3, RS-4, RS-6, RS-13, RS-14, RS-18 on the page of a `plan`."""
    rec = recommended(result)
    trip, validation = at.tabs[0], at.tabs[1]
    assert badge(T.STATUS_LABELS[rec["plan_status"]]) in badges(trip)
    route = metrics_of(before_tabs(at))
    assert route[T.LABEL_DISTANCE] == fmt_km(result["route"]["distance_m"])
    cards = metrics(trip)
    assert cards[T.TX_APP_CARD_DEPART] == fmt_time(rec["departure_time"])
    assert cards[T.LABEL_CARD_TYP] == time_or_dash(rec["eta_typ_end"])
    assert cards[T.LABEL_CARD_SAFE] == time_or_dash(rec["eta_safe_end"])
    assert cards[T.LABEL_CARD_MARGIN] == margin_oracle(rec["time_margin_s"])
    captions = texts(trip, "Caption")
    markdowns = texts(trip, "Markdown")
    explanation = result["explanation"]
    assert plain(explanation["text"]) in [plain(m) for m in markdowns]
    if text_status == "attached":
        assert explanation["planner_text"] in markdowns and T.TX_PLANNER_SUPPLEMENT in captions
    else:
        assert T.TX_PLANNER_SUPPLEMENT not in captions
        scripted = [json.loads(reply)["text"] for reply in case.script.explain]
        assert scripted and not any(s in page_text(at) for s in scripted)          # CR-C3
    if rec["plan_status"] == "CONDITIONAL":
        warning = "\n".join(texts(trip, "Warning"))
        unknown = [r for r in rec["rule_results"] if r["result"] == "UNKNOWN"]
        assert unknown and all(r["manual_check_guidance"] in warning for r in unknown)
    assert (plan_texts.TX_DEFAULT_MARGIN in captions) is (meta == "default")
    share = result["route"]["ridden_share_pct"]
    coverage = (plan_texts.TX_COVERAGE_NULL if share is None else plan_texts.TX_COVERAGE_ZERO if share == 0
                else plan_texts.TX_COVERAGE_POSITIVE.format(ridden_share_pct=fmt_pct(share)))
    assert coverage in texts(trip, "Info")
    assert T.TX_APP_WEATHER_NONE in texts(trip, "Info")
    fuel = [f for f in frames(trip) if T.LABEL_FUEL_STATUS in frame_columns(f)]
    assert len(fuel) == 1
    assert (T.LABEL_FUEL_LEG in frame_columns(fuel[0])) is (result["route"]["trip_type"] == "round_trip")
    assert badge(T.STATUS_LABELS["PASS"]) in badges(validation)                       # RS-18
    assert explanation["rule5"]["result"] == "PASS"
    check_candidates(at, result)
    check_breaks(at, result)


def check_candidates(at, result: dict) -> None:
    """RS-16 with CL-APP-16 (R-41-APP4-1): the last round's margins as the oracle computes them."""
    (frame,) = frames(at.tabs[1], ("Dataframe",))
    columns = frame_columns(frame)
    rows = frame_cells(frame)
    candidates = sorted(last_round(result), key=lambda c: c["departure_time"])
    assert len(rows) == len(candidates)
    depart, margin = columns.index(T.LABEL_CAND_DEPART), columns.index(T.LABEL_CARD_MARGIN)
    for row, candidate in zip(rows, candidates):
        assert row[depart] == fmt_time(candidate["departure_time"])
        assert row[margin] == margin_oracle(candidate["time_margin_s"])


def condition_rows(at) -> dict[str, str]:
    for frame in frames(at.tabs[0], ("Table",)):
        rows = frame_cells(frame)
        if rows and len(rows[0]) == 2 and T.LABEL_ROW_DATA_MODE in [r[0] for r in rows]:
            return dict(map(tuple, rows))
    raise AssertionError("no table of the adopted conditions")


def check_breaks(at, result: dict) -> None:
    """RS-12 with CL-APP-15 (R-41-APP4-1): the label of every break as the oracle computes it."""
    items = result["adopted_conditions"]["breaks"]
    shown = condition_rows(at)[T.LABEL_ROW_BREAKS]
    if not items:
        assert shown == T.TX_NO_BREAK
        return
    parts = []
    for item in items:
        minutes = item["duration_s"] // 60
        what = "休息" if item["purpose"] == "rest" else "加油停留"
        parts.append(f"{break_label_oracle(result, item)}：{minutes} 分鐘（{what}）")
    assert shown == "、".join(parts)


def check_infeasible(at, result: dict) -> None:
    """RS-7 (CR-D1, CR-D2) with RS-16, CL-APP-15, CL-APP-16."""
    trip, validation = at.tabs[0], at.tabs[1]
    assert badge(T.STATUS_LABELS["INFEASIBLE"]) in badges(trip)
    report = result["infeasibility_report"]
    assert plain(report["summary"]) in texts(trip, "Error")
    assert T.TX_APP_INF_POINTER in texts(trip, "Caption")
    assert T.TX_APP_CARD_DEPART not in page_text(at)
    assert f"**{T.TX_NOT_VALID}**" in texts(validation, "Markdown")
    assert T.TX_APP_REP_METHOD in texts(validation, "Caption") and T.TX_APP_ALT_NOTE in texts(validation, "Caption")
    for alternative in report["alternatives"]:
        assert alternative["text"] in "\n".join(texts(validation, "Markdown"))
    check_candidates(at, result)
    check_breaks(at, result)


def check_route_error(at, result: dict) -> None:
    """RS-8 (CR-R2): the message and its actions as they are; no route, no plan."""
    error = result["route_error"]
    area = [n for n in before_tabs(at) if kind(n) == "Error"]
    assert [text_of(e) for e in area] == [error["message"]]
    listed = "\n".join(text_of(n) or "" for n in before_tabs(at) if kind(n) == "Markdown")
    assert f"**{T.TX_WHAT_TO_DO}**" in listed and all(a in listed for a in error["actions"])
    for number in (0, 1):
        assert T.TX_NO_ROUTE in texts(at.tabs[number], "Info")
    assert T.LABEL_DISTANCE not in [plain(str(n.label)) for n in nodes(at) if kind(n) == "Metric"]
    check_no_plan(at)


def check_evaluation_failed(at, result: dict) -> None:
    """RS-9 (CR-C2): TX_EVALUATION_FAILED in both tabs; the route block; no plan."""
    for number in (0, 1):
        assert plan_texts.TX_EVALUATION_FAILED in texts(at.tabs[number], "Error")
    assert T.LABEL_DISTANCE in [plain(str(n.label)) for n in before_tabs(at) if kind(n) == "Metric"]
    assert result["evaluation"]["failure"] not in page_text(at)
    check_no_plan(at)


def below_text_area(at) -> list[str]:
    every = nodes(at)
    start = [i for i, n in enumerate(every) if kind(n) == "TextArea"][0]
    end = [i for i, n in enumerate(every) if kind(n) == "DateInput"][0]
    return [text_of(n) for n in every[start + 1:end] if kind(n) == "Error"]


def check_not_a_plan(at, outcome) -> None:
    """SS-8 and FI-5: the outcomes that are not a plan."""
    if isinstance(outcome, RUN.PreparationFailed):
        for number in (0, 1):
            assert texts(at.tabs[number], "Error") == [outcome.message]
    elif isinstance(outcome, (RUN.PlannerUnavailable, RUN.RefuelUnsupported, RUN.BreakBlocked)):
        messages = [outcome.message] if isinstance(outcome, RUN.PlannerUnavailable) else list(outcome.messages)
        assert below_text_area(at) == messages
        for number in (0, 1):
            assert texts(at.tabs[number], "Info") == [T.TX_APP_NO_PLAN]
    elif isinstance(outcome, RUN.FormBlocked):
        errors = [text_of(e) for e in at.error]
        assert errors and errors[0].startswith(T.TX_APP_FIELD_SUMMARY)
        messages = [e.message for e in outcome.errors if e.message is not None]
        assert messages and all(m in below_text_area(at) for m in messages)
        for number in (0, 1):
            assert texts(at.tabs[number], "Info") == [T.TX_APP_IDLE]
    else:
        raise AssertionError("an outcome this check does not know")
    check_no_plan(at)


# ================================================================ AC(1): every demo case end to end

def test_ac1_the_cases_are_every_demo_case_and_cover_the_17_items_of_dm4():
    assert sorted(EXPECTED) == sorted(CASE_IDS) and len(CASE_IDS) == 17 == len(set(CASE_IDS))
    kinds = {(v[0], v[1]) for v in EXPECTED.values()}
    assert {(RUN.PlanOutcome, k) for k in ("plan", "infeasible", "route_error", "evaluation_failed")} <= kinds
    assert {RUN.PreparationFailed, RUN.PlannerUnavailable, RUN.RefuelUnsupported, RUN.BreakBlocked,
            RUN.FormBlocked} <= {v[0] for v in EXPECTED.values()}


@pytest.mark.parametrize("case_id", CASE_IDS)
def test_ac1_every_demo_case_end_to_end_through_the_real_backend(case_id, traced):
    """SAPP-AC2: load, 「規劃」 (and the one reply), then the screen of APP-2 and APP-3; every step went
    through `run`, `LlmPlanner` and `DemoTransport.send`, and the outcome is the backend's own."""
    expected_type, result_kind, status, text_status, answers = EXPECTED[case_id]
    case = C.case_by_id(case_id)
    at = demo_run(case_id)
    outcome = stored(at, S.OUTCOME)
    # --- the outcome came from the backend (not built by the test)
    assert len(traced["start_plan"]) == 1 and traced["contexts"] == 1
    assert traced["continue_plan"] == (1 if answers is not None else 0)
    if expected_type is RUN.FormBlocked:
        assert outcome is None                                       # FormBlocked keeps the (no) result
        assert isinstance(traced["returned"][-1], RUN.FormBlocked)
        assert traced["steps"] == [] and traced["send"] == 0          # S26: no Planner call
    else:
        assert outcome is traced["returned"][-1] and isinstance(outcome, expected_type)
        assert traced["steps"] and traced["steps"][0] == "understand"
        assert traced["send"] == len(traced["steps"]) <= 4            # one send per step (RN-3)
    if answers is not None:
        assert isinstance(traced["returned"][0], RUN.Clarification)
    assert traced["planners"] == 1
    assert sum(isinstance(traced["returned"][-1], t) for t in RUN.OUTCOME_TYPES) == 1
    form = traced["start_plan"][0]
    assert form.plan_date == DEMO_DAY and form.data_mode == "snapshot"          # CL-APP-9, FI-7
    # --- the screen
    check_demo_frame(at, case)
    assert stored(at, S.PENDING) is None and stored(at, S.PENDING_CTX) is None
    if expected_type is not RUN.PlanOutcome:
        check_not_a_plan(at, traced["returned"][-1])
        return
    result = outcome.result
    assert PLAN.validate_plan_response(result) == []
    assert result["result_kind"] == result_kind
    meta = stored(at, S.RESULT_META)
    assert meta == DB.DemoBackend(case_id).margin_basis()
    if result_kind == "plan":
        assert recommended(result)["plan_status"] == status
        assert result["explanation"]["planner_text_status"] == text_status
        check_plan(at, result, meta, text_status, case)
    elif result_kind == "infeasible":
        check_infeasible(at, result)
    elif result_kind == "route_error":
        check_route_error(at, result)
    else:
        check_evaluation_failed(at, result)


@pytest.mark.parametrize("case_id", ["replan-infeasible", "replan-found"])
def test_r41_app4_1_negative_margins_end_to_end(case_id, traced):
    """R-41-APP4-1: the candidate table shows the negative margin of CL-APP-16 (−117 s -> 「-2 分」)."""
    at = demo_run(case_id)
    result = stored(at, S.OUTCOME).result
    negative = [c for c in last_round(result) if c["time_margin_s"] is not None and c["time_margin_s"] < 0]
    assert [c["time_margin_s"] for c in negative] == [-117]
    (frame,) = frames(at.tabs[1], ("Dataframe",))
    columns, rows = frame_columns(frame), frame_cells(frame)
    row = [r for r in rows if r[columns.index(T.LABEL_CAND_DEPART)] == fmt_time(negative[0]["departure_time"])]
    assert row and row[0][columns.index(T.LABEL_CARD_MARGIN)] == "-2 分"
    assert T.TX_APP_INTERNAL not in [text_of(e) for e in at.error]


def test_r41_app4_1_the_system_break_of_replan_infeasible_is_an_unknown_checkpoint(traced):
    """R-41-APP4-1 (CL-APP-15): a break whose kind the result does not state is 「檢查點（{id}）」."""
    at = demo_run("replan-infeasible")
    result = stored(at, S.OUTCOME).result
    (item,) = result["adopted_conditions"]["breaks"]
    assert item["origin"] == "replan"
    assert condition_rows(at)[T.LABEL_ROW_BREAKS].startswith(
        T.TX_APP_CP_UNKNOWN.format(checkpoint_id=item["after_checkpoint_id"]) + "：")


def test_ac1_the_screen_checks_catch_what_they_must():
    with pytest.raises(AssertionError):
        check_wording("保守估計是 P90")
    with pytest.raises(AssertionError):
        check_wording("這是官方的警特報")
    check_wording("降雨機率的提醒不是氣象署的警特報。")
    with pytest.raises(AssertionError):
        check_no_location("示範 " + COORD_SENTINEL)
    with pytest.raises(AssertionError):
        check_no_location("示範路線.gpx")
    assert margin_oracle(-117) == "-2 分" and margin_oracle(-60) == "-1 分" and margin_oracle(479) == "7 分"
    assert TYPE_CELL.match(":violet-badge[模擬] 本地衍生資料") and not TYPE_CELL.match(":gray-badge[本地衍生資料]")


# ================================================================ AC(2): app/main.py

MAIN_INPUTS = {
    "nothing": {},
    "valid": {"text": "從示範車站出發，經示範山莊到示範山頂來回。", "earliest": time(6, 0), "deadline": time(17, 0),
              "fuel": 80.0, "trip": "來回"},
    "invalid": {"text": "從示範路 12 號出發。" + COORD_SENTINEL, "fuel": 12.34, "trip": "單向"},
    "gpx-path": {"text": "", "earliest": time(6, 0), "deadline": time(17, 0), "fuel": 50.0,
                 "gpx": "C:\\some\\where.gpx"},
    "snapshot-on": {"text": "從示範車站出發到示範山頂。", "earliest": time(6, 0), "deadline": time(5, 0),
                    "fuel": 100.0, "snapshot": True},
}


@pytest.mark.parametrize("name", sorted(MAIN_INPUTS))
def test_ac2_main_any_input_is_not_ready_with_no_start_plan_and_no_file(name, traced, monkeypatch):
    """AC(2), BE-2, SS-1 (1), H-1: whatever the fields hold, 「規劃」 shows TX-APP-NOT-READY; no form,
    no context, no Planner, no transport, no `start_plan` and no `open` of any kind."""
    values = MAIN_INPUTS[name]
    at = app_test("main.py").run()
    assert not at.exception
    if "text" in values:
        at.text_area(key=F.K_TEXT).input(values["text"])
    if "earliest" in values:
        at.time_input(key=F.K_EARLIEST).set_value(values["earliest"])
    if "deadline" in values:
        at.time_input(key=F.K_DEADLINE).set_value(values["deadline"])
    if "fuel" in values:
        at.number_input(key=F.K_FUEL).set_value(values["fuel"])
    if "trip" in values:
        at.radio(key=F.K_TRIP).set_value(values["trip"])
    if "gpx" in values:
        at.text_input(key=F.K_GPX).input(values["gpx"])
    if "snapshot" in values:
        at.toggle(key=F.K_SNAPSHOT).set_value(values["snapshot"])
    at.run()
    opened = []
    real = {"builtins": builtins.open, "io": io.open, "os": os.open}

    def spy(original):
        def opener(*args, **kwargs):
            opened.append(1)
            return original(*args, **kwargs)
        return opener

    monkeypatch.setattr(builtins, "open", spy(real["builtins"]))
    monkeypatch.setattr(io, "open", spy(real["io"]))
    monkeypatch.setattr(os, "open", spy(real["os"]))
    at.button(key=F.K_PLAN).click().run()
    monkeypatch.setattr(builtins, "open", real["builtins"])
    monkeypatch.setattr(io, "open", real["io"])
    monkeypatch.setattr(os, "open", real["os"])
    assert not at.exception and opened == []
    assert traced["start_plan"] == [] and traced["continue_plan"] == 0 and traced["contexts"] == 0
    assert traced["planners"] == 0 and traced["send"] == 0 and traced["steps"] == []
    expected = T.TX_APP_NOT_READY.format(items="、".join(n for _, n in BE.COMPONENTS))
    for number in (0, 1):
        assert texts(at.tabs[number], "Warning") == [expected]
    outcome = stored(at, S.OUTCOME)
    assert isinstance(outcome, S.NotReady) and outcome.items == BE.COMPONENT_CODES
    assert at.get("status") == [] and [text_of(e) for e in at.error] == []
    strings = page_text(at)
    assert "模擬" not in strings and T.TX_APP_DEMO_BANNER not in strings
    check_badges(at, [badge(T.LABEL_SNAPSHOT if values.get("snapshot") else T.LABEL_LIVE)])   # PG-3, no 「模擬」
    check_wording(strings)
    check_no_plan(at)


def test_ac2_h1_the_product_entry_never_reaches_a_planner_or_a_paid_client(traced, no_network_no_llm):
    at = app_test("main.py").run()
    for _ in range(3):
        at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    assert traced["planners"] == 0 and traced["start_plan"] == [] and traced["contexts"] == 0
    assert traced["send"] == 0 and no_network_no_llm == []


# ================================================================ AC(3): one session, two cases

def explanation_text(case_id: str) -> str:
    return json.loads(C.case_by_id(case_id).script.explain[0])["text"]


def test_ac3_two_cases_in_one_session_stale_cancel_and_replace(traced):
    """SS-4, SS-5, SS-7 in one session: a result, a changed field (stale), the plan again (replaced),
    a FormBlocked (kept and stale), a second case (cleared), a clarification cancelled by a changed
    field, the plan and the reply (replaced by the second case's result)."""
    at = app_test("demo.py").run()
    first = explanation_text("feasible-attached")
    second = explanation_text("round-trip-break-direction")
    assert first != second
    # (1) case A planned
    at.selectbox(key=P.K_DEMO_SELECT).set_value("feasible-attached").run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    a = stored(at, S.OUTCOME)
    assert isinstance(a, RUN.PlanOutcome) and a is traced["returned"][-1]
    assert first in texts(at.tabs[0], "Markdown") and not at.warning
    # (2) a field changed: stale, the old result kept (SS-5)
    at.number_input(key=F.K_FUEL).set_value(70.0).run()
    stale = T.TX_APP_STALE.format(reason=T.TX_APP_STALE_FIELDS.format(fields=T.STALE_FIELD_NAMES["fuel"]))
    assert stale in [text_of(w) for w in at.warning]
    assert stored(at, S.OUTCOME) is a and first in texts(at.tabs[0], "Markdown")
    assert badges(at._tree)[:2] == HEADER
    # (3) planned again: a new result replaces it, no stale notice
    at.button(key=F.K_PLAN).click().run()
    a2 = stored(at, S.OUTCOME)
    assert a2 is traced["returned"][-1] and a2 is not a and len(traced["start_plan"]) == 2
    assert traced["start_plan"][-1].start_fuel_pct == 70.0
    assert stale not in [text_of(w) for w in at.warning]
    # (4) a FormBlocked keeps the result and marks it stale (SS-4)
    at.text_area(key=F.K_TEXT).input("從示範路 12 號出發，經示範山莊到示範山頂來回。").run()
    at.button(key=F.K_PLAN).click().run()
    assert isinstance(traced["returned"][-1], RUN.FormBlocked)
    assert stored(at, S.OUTCOME) is a2 and first in texts(at.tabs[0], "Markdown")
    blocked = T.TX_APP_STALE.format(reason=T.TX_APP_STALE_FIELDS.format(fields=T.STALE_FIELD_NAMES["free_text"]))
    assert blocked in [text_of(w) for w in at.warning]
    assert [text_of(e) for e in at.error][0].startswith(T.TX_APP_FIELD_SUMMARY)
    # (5) case B loaded: the result is cleared (PG-4); planned: a clarification
    at.selectbox(key=P.K_DEMO_SELECT).set_value("round-trip-break-direction").run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    assert stored(at, S.OUTCOME) is None and texts(at.tabs[0], "Info") == [T.TX_APP_IDLE]
    at.button(key=F.K_PLAN).click().run()
    clarification = stored(at, S.OUTCOME)
    assert isinstance(clarification, RUN.Clarification) and stored(at, S.PENDING) is clarification.pending
    assert [r for r in at.radio if (r.key or "").startswith("mtc-clarify-")]
    # (6) a field changed while it is pending: cancelled (SS-7), continue_plan not called
    at.number_input(key=F.K_FUEL).set_value(25.0).run()
    assert T.TX_APP_CLARIFY_CANCELLED in [text_of(w) for w in at.warning]
    assert not [r for r in at.radio if (r.key or "").startswith("mtc-clarify-")]
    assert stored(at, S.PENDING) is None and stored(at, S.OUTCOME) is None and traced["continue_plan"] == 0
    for number in (0, 1):
        assert texts(at.tabs[number], "Info") == [T.TX_APP_IDLE]
    # (7) planned again and answered: case B's result replaces everything
    at.button(key=F.K_PLAN).click().run()
    assert isinstance(stored(at, S.OUTCOME), RUN.Clarification)
    reply_with(at, {0: "回程"})
    b = stored(at, S.OUTCOME)
    assert isinstance(b, RUN.PlanOutcome) and b is traced["returned"][-1] and traced["continue_plan"] == 1
    assert b.result["route"]["trip_type"] == "round_trip" and recommended(b.result)["plan_status"] == "CONDITIONAL"
    shown = texts(at.tabs[0], "Markdown")
    assert second in shown and first not in shown
    assert not [text_of(w) for w in at.warning if T.TX_APP_STALE.split("{")[0] in text_of(w)]
    assert T.TX_APP_CLARIFY_CANCELLED not in [text_of(w) for w in at.warning]
    check_demo_frame(at, C.case_by_id("round-trip-break-direction"))
    # (8) a third case replaces B with an infeasible result
    at.selectbox(key=P.K_DEMO_SELECT).set_value("replan-infeasible").run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    c = stored(at, S.OUTCOME)
    assert c is traced["returned"][-1] and c.result["result_kind"] == "infeasible"
    assert second not in page_text(at)
    check_infeasible(at, c.result)
    assert not at.exception


# ================================================================ R-40-APP4-4 (CL-APP-13): the callbacks of app/

CALLBACK_ARGS = ("on_click", "on_change", "on_submit", "on_select")
SPEC_APP_FILES = ([APP_DIR / "main.py", APP_DIR / "demo.py"] + sorted((APP_DIR / "mtc_app").glob("*.py"))
                  + sorted((APP_DIR / "mtc_demo").glob("*.py")))


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def all_callbacks() -> list[tuple[str, str, str]]:
    found = []
    for path in sorted(APP_DIR.rglob("*.py")):
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.keyword) and node.arg in CALLBACK_ARGS:
                found.append((path.relative_to(APP_DIR).as_posix(), node.arg, ast.unparse(node.value)))
    return found


def test_r40_app4_4_every_callback_of_app_is_listed():
    """The full list (worklog): the SPEC-APP files have one callback; the other four are the frozen
    UI-0 Skeleton's (`app/ui0_mock_app.py`, SPEC-UI0), which no SPEC-APP entry imports (E-9), and the
    `on_select="ignore"` of its dataframe is not a callback."""
    assert sorted(all_callbacks()) == [
        ("mtc_app/page.py", "on_click", "_load_case"),
        ("ui0_mock_app.py", "on_change", "apply_scenario"),
        ("ui0_mock_app.py", "on_click", "on_clarify_reply"),
        ("ui0_mock_app.py", "on_click", "on_plan"),
        ("ui0_mock_app.py", "on_click", "on_update_profile"),
        ("ui0_mock_app.py", "on_select", "'ignore'"),
    ]
    spec_app = {p.relative_to(APP_DIR).as_posix() for p in SPEC_APP_FILES}
    assert [c for c in all_callbacks() if c[0] in spec_app] == [("mtc_app/page.py", "on_click", "_load_case")]


def test_r40_app4_4_the_case_loader_processes_no_input():
    """CL-APP-13: `page._load_case` reads only the selected case code (a key) and the synthetic preset;
    it builds no `PlanForm`, `PlanContext` or input type and calls no backend or `run`."""
    tree = ast.parse(_read(APP_DIR / "mtc_app" / "page.py"))
    (func,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_load_case"]
    called = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Call):
            f = node.func
            called.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None))
    assert called <= {"get", "len", "clear_result", "trip_label"}, called
    forbidden = {"PlanForm", "PlanContext", "compose", "new_context", "start_plan", "continue_plan", "plan",
                 "app_errors", "current_values", "backend", "run"}
    names = {n.id for n in ast.walk(func) if isinstance(n, ast.Name)} | \
            {n.attr for n in ast.walk(func) if isinstance(n, ast.Attribute)}
    assert not names & forbidden, names & forbidden
    reads = [n for n in ast.walk(func) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "get"]
    assert len(reads) == 1 and ast.unparse(reads[0]) == "ss.get(K_DEMO_SELECT)"


@pytest.mark.parametrize("case_id", CASE_IDS)
def test_r40_app4_4_loading_any_case_calls_no_backend(case_id, traced):
    at = app_test("demo.py").run()
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    assert not at.exception and stored(at, S.DEMO_CASE) == case_id
    assert traced["start_plan"] == [] and traced["contexts"] == 0 and traced["planners"] == 0
    assert traced["send"] == 0 and stored(at, S.OUTCOME) is None


# ================================================================ R-39-APP4-1 (CL-APP-5): no other write

AUDIT_SCRIPT = r'''
import json, os, socket, sys, tempfile, types
ROOT = os.path.normcase(os.path.normpath(sys.argv[1]))
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "app"), os.path.join(ROOT, "tests")]
sys.dont_write_bytecode = True
import app_support
def refuse(*args, **kwargs):
    raise app_support.NetworkUsed("network use in the audit run")
socket.socket.connect = refuse
socket.create_connection = refuse
if sys.platform == "win32":
    socket.socketpair = app_support.loopback_socketpair
made = []
class CountingAnthropic:
    def __init__(self, *args, **kwargs):
        made.append(1)
fake = types.ModuleType("anthropic"); fake.Anthropic = CountingAnthropic; sys.modules["anthropic"] = fake
from streamlit.testing.v1 import AppTest
import mtc_app.form as F, mtc_app.page as P, mtc_app.session as S
import moto_copilot.planner.run as RUN
import mtc_demo.backend as DB
from mtc_demo import cases as C
CHANGING = {"os.mkdir", "os.rename", "os.replace", "os.remove", "os.rmdir", "os.truncate", "os.chmod",
            "os.link", "os.symlink", "os.chown", "os.utime", "shutil.copyfile", "shutil.copymode",
            "shutil.copystat", "shutil.copytree", "shutil.move", "shutil.rmtree", "tempfile.mkdtemp",
            "tempfile.mkstemp"}
ANSWERS = json.loads(sys.argv[2])
EVENTS, PHASE = [], [None]
def norm(p):
    return os.path.normcase(os.path.normpath(os.fsdecode(p))) if isinstance(p, (str, bytes, os.PathLike)) else ""
def owner():
    names, f = [], sys._getframe(2)
    while f is not None:
        names.append(norm(f.f_code.co_filename)); f = f.f_back
    importing = any(n.startswith("<frozen importlib") for n in names)
    for n in names:
        if n.startswith(os.path.join(ROOT, "app") + os.sep):
            return "app", importing
    for n in names:
        if n.startswith(os.path.join(ROOT, "src") + os.sep):
            return "src", importing
    return "library", importing
def hook(event, args):
    if PHASE[0] is None:
        return
    if event == "open":
        path, mode, flags = (list(args) + [None, None, None])[:3]
        write = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
            isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND)))
        excl = isinstance(flags, int) and bool(flags & os.O_EXCL)
        EVENTS.append((PHASE[0], "open", norm(path), write, excl, owner()))
    elif event in CHANGING:
        EVENTS.append((PHASE[0], event, norm(args[0]) if args else "", True, False, owner()))
tempfile.tempdir = None          # the probe of tempfile runs again, inside the observed run
sys.addaudithook(hook)
results = {"exceptions": 0, "outcomes": []}
DB._default_clock = lambda: __import__("datetime").datetime(2026, 11, 21, 20, 0,
                                                             tzinfo=__import__("datetime").timezone(
                                                                 __import__("datetime").timedelta(hours=8)))
PHASE[0] = "demo"
at = AppTest.from_file(os.path.join(ROOT, "app", "demo.py"), default_timeout=120).run()
for case in C.CASES:
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case.case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    at.button(key=F.K_PLAN).click().run()
    outcome = at.session_state[S.OUTCOME] if S.OUTCOME in at.session_state else None
    if isinstance(outcome, RUN.Clarification):
        rid = at.session_state[S.PENDING_CTX].request_id
        for number, choice in ANSWERS.get(case.case_id, {}).items():
            [r for r in at.radio if r.key == S.question_key(rid, int(number))][0].set_value(choice)
        at.run()
        [b for b in at.button if (b.key or "").endswith("-reply")][0].click().run()
        outcome = at.session_state[S.OUTCOME] if S.OUTCOME in at.session_state else None
    results["exceptions"] += len(at.exception)
    results["outcomes"].append(type(outcome).__name__)
PHASE[0] = "main-load"
main = AppTest.from_file(os.path.join(ROOT, "app", "main.py"), default_timeout=120).run()
PHASE[0] = "main-plan"
main.text_area(key=F.K_TEXT).input("從示範車站出發到示範山頂。")
main.text_input(key=F.K_GPX).input("C:\\some\\where.gpx").run()
main.button(key=F.K_PLAN).click().run()
main.button(key=F.K_PLAN).click().run()
results["exceptions"] += len(main.exception)
PHASE[0] = None
tmp = norm(tempfile.gettempdir())
removed = {p for _, e, p, *_ in EVENTS if e == "os.remove"}
def where(event, path, excl):
    if path.startswith(os.path.join(tmp, "mtc-demo-")):
        return "dm2"
    if os.path.dirname(path) == tmp and ((event == "open" and excl) or event == "os.remove") and path in removed:
        return "tempfile-probe"
    return "other"
writes = {}
reads = {"app-or-src-outside-dm2": 0, "python-source-by-introspection": 0, "private-or-gpx": 0,
         "main-plan-by-app-or-src": 0, "main-plan-any": 0}
for phase, event, path, write, excl, (who, importing) in EVENTS:
    base = os.path.basename(path)
    rel = path[len(ROOT) + 1:] if path.startswith(ROOT + os.sep) else ""
    if base.endswith(".gpx") or base == ".env" or rel.split(os.sep)[0] == "data":
        reads["private-or-gpx"] += 1
    if phase == "main-plan":
        reads["main-plan-any"] += 1
        if who in ("app", "src") and not importing and not base.endswith(".py"):
            reads["main-plan-by-app-or-src"] += 1
    if write:
        key = "|".join((phase, event, where(event, path, excl), who))
        writes[key] = writes.get(key, 0) + 1
    elif who in ("app", "src") and not importing and where(event, path, excl) != "dm2":
        if base.endswith(".py"):           # linecache / inspect reading source code for a stack
            reads["python-source-by-introspection"] += 1
        else:
            reads["app-or-src-outside-dm2"] += 1
results.update(writes=writes, reads=reads, anthropic=len(made))
print("AUDIT " + json.dumps(results, sort_keys=True))
'''


@pytest.fixture(scope="module")
def audit():
    """The child process of R-39-APP4-1 (its audit hook cannot leak into this test process)."""
    answers = {k: {str(n): a for n, a in v[4].items()} for k, v in EXPECTED.items() if v[4]}
    out = subprocess.run([sys.executable, "-I", "-B", "-c", AUDIT_SCRIPT, str(ROOT), json.dumps(answers)],
                         capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT), timeout=600)
    assert out.returncode == 0, out.stderr[-600:]
    (line,) = [line for line in out.stdout.splitlines() if line.startswith("AUDIT ")]
    return json.loads(line[len("AUDIT "):])


def test_r39_app4_1_the_audit_run_went_through_every_case_and_the_product_entry(audit):
    assert audit["exceptions"] == 0 and audit["anthropic"] == 0
    assert len(audit["outcomes"]) == 17
    assert audit["outcomes"].count("PlanOutcome") == 12 and "Clarification" not in audit["outcomes"]
    assert audit["outcomes"].count("NoneType") == 1                              # form-blocked: no result


def test_r39_app4_1_the_only_writes_are_dm2_and_the_tempfile_probe(audit):
    """CL-APP-5: every file-changing event of the whole run is in the DM-2 directory (`mtc-demo-`)
    or is the `tempfile` probe file (made with O_EXCL in the system temporary directory and removed
    at once); nothing is written by the product entry."""
    places = {key.split("|")[2] for key in audit["writes"]}
    assert places <= {"dm2", "tempfile-probe"}, audit["writes"]
    assert any(key.startswith("demo|tempfile.mkdtemp|dm2") for key in audit["writes"])
    assert any(key.startswith("demo|open|dm2") for key in audit["writes"])
    assert not [key for key in audit["writes"] if key.startswith("main")]


def test_r39_app4_1_no_private_file_and_no_read_outside_dm2_and_main_opens_nothing(audit):
    reads = audit["reads"]
    assert reads["private-or-gpx"] == 0
    assert reads["app-or-src-outside-dm2"] == 0
    assert reads["main-plan-by-app-or-src"] == 0


# ================================================================ HT-2, E-8, E-9

def test_ht2_the_entries_do_not_change_sys_path():
    for path in (APP_DIR / "main.py", APP_DIR / "demo.py"):
        source = _read(path)
        assert "sys.path" not in source and "import sys" not in source, path.name


FORBIDDEN_NAMES = {"SpendAuthorization", "AnthropicTransport", "ValhallaClient", "Anthropic", "getenv", "environ",
                   "secrets", "dotenv", "unsafe_allow_html", "exception", "logging", "print", "urlopen", "httpx",
                   "requests"}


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


def test_e8_no_spec_app_file_names_a_paid_client_a_secret_or_a_log():
    for path in SPEC_APP_FILES:
        found = set(_names(ast.parse(_read(path)))) & FORBIDDEN_NAMES
        assert not found, (path.name, found)


def test_e8_mtc_demo_writes_only_through_dm2():
    """DD-APP-5, DM-2: the file-system calls of `mtc_demo` are the DM-2 directory, its `empty`
    subdirectory and its removal at exit (the snapshots go through `routing.SnapshotStore`)."""
    calls = []
    for path in sorted((APP_DIR / "mtc_demo").glob("*.py")):
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in (
                    "mkdtemp", "mkstemp", "mkdir", "makedirs", "write_text", "write_bytes", "NamedTemporaryFile",
                    "rmtree", "remove", "unlink", "rename", "replace", "open", "touch", "copyfile"):
                calls.append((path.name, ast.unparse(node)))
    assert calls == [("fixtures.py", "shutil.rmtree(path, ignore_errors=True)"),
                     ("fixtures.py", "tempfile.mkdtemp(prefix='mtc-demo-')"),
                     ("fixtures.py", "empty.mkdir()")]


def test_e8_this_module_builds_no_paid_client_and_uses_the_session_constants():
    """H-1 and R-40-APP4-2 for this test module itself: no paid client is named, and session state is
    read only through `mtc_app.session` constants (no literal key)."""
    source = _read(THIS_FILE)
    tree = ast.parse(source)
    found = set(_names(tree)) & {"SpendAuthorization", "AnthropicTransport", "ValhallaClient"}
    assert not found
    literals = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    keys = {S.OUTCOME, S.PENDING, S.PENDING_CTX, S.SUBMITTED, S.RESULT_META, S.DEMO_CASE}
    assert not literals & keys
    from app_support import assert_committed_lf  # the committed bytes are LF (TI-APP-EOL-1)

    assert_committed_lf(THIS_FILE)
    assert_committed_lf(ROOT / "tests" / "app_support.py")


E9_SCRIPT = r"""
import sys
sys.path[:0] = [{src!r}, {app!r}]
import importlib
for name in {modules!r}:
    importlib.import_module(name)
bad = [m for m in sorted(sys.modules) if any(m == f or m.startswith(f + ".") for f in {forbidden!r})
       or m.startswith("ui0_") or m.startswith("experiments")]
print("BAD", bad)
"""
E9_APP = ["anthropic", "moto_copilot.planner.llm", "mtc_demo", "ui0_mock_app", "ui0_scenarios", "ui0_texts",
          "ui0_guard", "experiments"]


def _loaded_after(modules, forbidden) -> str:
    script = E9_SCRIPT.format(src=str(SRC_DIR), app=str(APP_DIR), modules=list(modules), forbidden=list(forbidden))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout


def test_e9_the_product_side_loads_no_llm_no_demo_no_skeleton():
    assert "BAD []" in _loaded_after(["mtc_app.page", "mtc_app.backend", "mtc_app.texts", "mtc_app.results"], E9_APP)


def test_e9_the_demo_side_loads_no_anthropic_no_skeleton_no_experiments():
    assert "BAD []" in _loaded_after(["mtc_app.page", "mtc_demo.backend"], ["anthropic", "experiments"])


def test_e9_the_check_catches_what_it_must():
    out = _loaded_after(["mtc_app.page", "mtc_demo.backend"], E9_APP)
    assert "BAD []" not in out and "mtc_demo" in out
