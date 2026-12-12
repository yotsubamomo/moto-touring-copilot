"""SPEC-APP v1 APP-2: the page, the inputs, the flow and the session state (Issue #40).

Headless Streamlit AppTest of `app/main.py` and `app/demo.py` (no server is started), plus AST and
subprocess checks. Everything is synthetic: the demo backend's synthetic inputs and scripted
Planner replies (`DemoTransport`), and the test backends below. Every test runs under the network
guard and the `anthropic.Anthropic` construction counter of `tests/app_support.py` (E-4); no real
API, no LLM and no network is used. The Planner replies are scripts: they only show how the program
handles those replies.
"""
from __future__ import annotations

import ast
import builtins
import dataclasses
import html
import io
import json
import os
import pickle
import re
import socket
import subprocess
import sys
from datetime import date, datetime, time
from pathlib import Path

import pytest
import streamlit as st
from streamlit.runtime.scriptrunner_utils import exceptions as script_exceptions

from app_support import (
    APP_DIR,
    PLUS8,
    ROOT,
    SRC_DIR,
    STUB,
    NetworkUsed,
    app_test,
    apptest_socketpair,
    loopback_socketpair,
    no_network_no_llm,
    page_strings,
    stub_test,
    walk,
)
from moto_copilot.plan import tables, texts as plan_texts
from moto_copilot.plan.tables import CATEGORY_NAMES, DEADLINE_LABELS
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm.steps import LlmPlanner

import mtc_app.backend as BE
import mtc_app.form as F
import mtc_app.page as P
import mtc_app.session as S
import mtc_app.texts as T
import mtc_demo.backend as DB
from mtc_demo import cases as C
from mtc_demo.backend import DemoBackend
from mtc_demo.scripted import DemoScript, DemoTransport

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

NOW = datetime(2026, 11, 21, 20, 0, tzinfo=PLUS8)
SECRET = "ZQX-APP2-SECRET 24.1234, 120.5678 C:\\rider\\ride.gpx"
MTC_APP_DIR = APP_DIR / "mtc_app"
APP2_MODULES = [MTC_APP_DIR / name for name in ("texts.py", "form.py", "session.py", "page.py")]
ENTRIES = [APP_DIR / "main.py", APP_DIR / "demo.py"]
APP2_FILES = APP2_MODULES + ENTRIES
DOCS = ROOT / "docs"
RECORD = DOCS / "governance" / "records" / "decisions" / "derivation-spec-app.md"
QDA39 = DOCS / "governance" / "records" / "decisions" / "decision-20261121-issue39-qda.md"
DELTA = DOCS / "ui" / "UI_CR01_DELTA.md"
UI_DESIGN = DOCS / "ui" / "UI_DESIGN.md"
DECISION_TABLE = DOCS / "cr" / "CR-01-appendix" / "ui0_decision_table.md"
PROTOTYPE = ROOT / "prototype" / "index.html"
ROUND_SEVERAL = {0: "示範車站", 1: "來回", 2: "示範山莊", 3: "去程"}


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 for every test (and every AppTest run) of this module (`no_network_no_llm` with the
    loopback-only socketpair of `tests/app_support.py`); the demo's clock is fixed."""
    monkeypatch.setattr(DB, "_default_clock", lambda: NOW)
    STUB.clear()
    yield
    STUB.clear()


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


def test_e4_the_socketpair_of_the_event_loop_connects_only_to_itself():
    if sys.platform == "win32":
        assert socket.socketpair is loopback_socketpair
    a, b = socket.socketpair()
    try:
        a.sendall(b"x")
        assert b.recv(1) == b"x"
        if sys.platform == "win32":
            assert a.getpeername()[0] == "127.0.0.1" and a.getpeername() == b.getsockname()
    finally:
        a.close()
        b.close()
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    with pytest.raises(NetworkUsed):
        loopback_socketpair(socket.AF_INET6)


def test_e4_an_apptest_run_is_under_the_guard():
    at = demo_at()
    import anthropic
    assert getattr(anthropic, "Anthropic").__name__ == "CountingAnthropic"
    with pytest.raises(NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    assert not at.exception


# ================================================================ helpers

class CountingTransport(DemoTransport):
    """The demo transport, counting its calls (S26: none for FormBlocked)."""

    made: list = []

    def __init__(self, script):
        super().__init__(script)
        CountingTransport.made.append(self)

    def total(self) -> int:
        return sum(self.calls.values())


@pytest.fixture
def counting(monkeypatch):
    CountingTransport.made = []
    monkeypatch.setattr(DB, "DemoTransport", CountingTransport)
    yield CountingTransport.made


@pytest.fixture
def calls(monkeypatch):
    """Counts of `run.start_plan`, `run.continue_plan` and the arguments they were given."""
    seen = {"start_plan": [], "continue_plan": []}
    start, cont = RUN.start_plan, RUN.continue_plan

    def start_plan(form, ctx):
        seen["start_plan"].append((form, ctx))
        return start(form, ctx)

    def continue_plan(pending, answers, ctx):
        seen["continue_plan"].append((pending, dict(answers), ctx))
        return cont(pending, answers, ctx)

    monkeypatch.setattr(RUN, "start_plan", start_plan)
    monkeypatch.setattr(RUN, "continue_plan", continue_plan)
    yield seen


def main_at():
    at = app_test("main.py").run()
    assert not at.exception
    return at


def demo_at(case_id: str | None = None):
    at = app_test("demo.py").run()
    if case_id is not None:
        load(at, case_id)
    assert not at.exception
    return at


def load(at, case_id: str):
    at.selectbox(key=P.K_DEMO_SELECT).set_value(case_id).run()
    at.button(key=P.K_DEMO_LOAD).click().run()
    return at


def plan(at):
    at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    return at


def get(at, key):
    try:
        return at.session_state[key]
    except KeyError:
        return None


def has(at, key) -> bool:
    return get(at, key) is not None


def nodes(at) -> list:
    return list(walk(at._tree))


def kind(node) -> str:
    return type(node).__name__


def value(node):
    """The text value of a node (None for a node without one, or whose value is not text)."""
    try:
        found = node.value
    except Exception:  # noqa: BLE001 - a node without a value
        return None
    return found if isinstance(found, str) else None


def label(node):
    try:
        return node.label
    except Exception:  # noqa: BLE001
        return None


def index(found: list, predicate) -> int:
    hits = [i for i, n in enumerate(found) if predicate(n)]
    assert hits, "element not found"
    return hits[0]


def texts_of(at, kind_name: str) -> list[str]:
    return [value(n) for n in nodes(at) if kind(n) == kind_name]


def in_tab(at, number: int, kind_name: str) -> list[str]:
    return [value(n) for n in walk(at.tabs[number]) if kind(n) == kind_name]


def badges(at) -> list[str]:
    return [value(n) for n in nodes(at) if kind(n) == "Markdown" and "-badge[" in (value(n) or "")]


def clarify_radios(at):
    return [r for r in at.radio if (r.key or "").startswith("mtc-clarify-")]


def clarify_numbers(at):
    return [r for r in at.number_input if (r.key or "").startswith("mtc-clarify-")]


def reply(at):
    keys = [b.key for b in at.button if (b.key or "").endswith("-reply")]
    assert len(keys) == 1
    at.button(key=keys[0]).click().run()
    assert not at.exception
    return at


def answer(at, answers: dict):
    radios = clarify_radios(at)
    for number, choice in answers.items():
        radios[number].set_value(choice)
    return at


def outcome(at):
    return get(at, S.OUTCOME)


def below_text_area(at, text: str) -> bool:
    """The text is in an element after the trip description field and before the date field."""
    found = nodes(at)
    start = index(found, lambda n: kind(n) == "TextArea")
    end = index(found, lambda n: kind(n) == "DateInput")
    return any(text in (value(n) or "") for n in found[start + 1:end] if kind(n) in ("Error", "Caption"))


# ================================================================ AC(1): app/main.py

def test_ac1_main_page_order_pg1():
    at = plan(main_at())
    found = nodes(at)
    order = [
        index(found, lambda n: kind(n) == "Title" and value(n) == T.TX_APP_TITLE),
        index(found, lambda n: kind(n) == "Markdown" and value(n) == ":gray-badge[真實 API]"),
        index(found, lambda n: kind(n) == "Expander" and label(n) == T.TX_PROFILE_TITLE),
        index(found, lambda n: kind(n) == "Header" and value(n) == T.LABEL_PLANNER),
        index(found, lambda n: kind(n) == "TextArea"),
        index(found, lambda n: kind(n) == "Button" and label(n) == T.LABEL_PLAN_BUTTON),
        index(found, lambda n: kind(n) == "Tab" and label(n) == "Trip Result"),
        index(found, lambda n: kind(n) == "Tab" and label(n) == "Validation & Replanning"),
    ]
    assert order == sorted(order)


def test_ac1_main_has_no_demo_banner_no_demo_controls_and_no_simulated_label():
    at = plan(main_at())
    everything = page_strings(at)
    assert T.TX_APP_DEMO_BANNER not in everything and T.TX_APP_DEMO_CASE not in everything
    assert "模擬" not in everything
    assert at.selectbox.len == 0 and T.TX_APP_DEMO_LOAD not in [b.label for b in at.button]
    assert badges(at) == [":gray-badge[真實 API]"]


def test_ac1_main_profile_block_pf3_pf4_pf5():
    at = main_at()
    expander = [e for e in at.expander if e.label == T.TX_PROFILE_TITLE]
    assert len(expander) == 1 and expander[0].proto.expanded is True          # PF-1
    inside = [value(n) for n in walk(expander[0])]
    assert T.TX_APP_PROFILE_NOT_SET in inside and T.TX_ING_NO_STORE in inside       # PF-3, DD-ING-12 (3)
    assert T.TX_U7 in inside
    everything = page_strings(at)
    assert T.TX_U6_NO_GPX not in everything                                     # PF-3
    assert at.get("file_uploader") == [] and "更新 Profile" not in everything   # PF-4
    assert at.metric.len == 0
    vocab = [e for e in at.expander if e.label == T.TX_VOCABULARY_TITLE][0]
    assert T.TX_APP_VOCAB_NOT_SET in [value(n) for n in walk(vocab)]           # PF-6


@pytest.mark.parametrize("filled", [False, True])
def test_ac1_main_plan_is_not_ready_with_no_backend_call_and_no_file_opened(monkeypatch, calls, filled):
    contexts = []
    real_context = BE.ProductBackend.new_context

    def new_context(self, *, request_id, now):
        contexts.append(1)
        return real_context(self, request_id=request_id, now=now)

    monkeypatch.setattr(BE.ProductBackend, "new_context", new_context)
    at = main_at()
    if filled:
        at.text_area(key=F.K_TEXT).input("從示範車站出發到示範山頂。")
        at.time_input(key=F.K_EARLIEST).set_value(time(6, 0))
        at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
        at.number_input(key=F.K_FUEL).set_value(80.0)
        at.text_input(key=F.K_GPX).input("C:\\some\\where.gpx").run()
    opened = []
    real_open, real_io_open, real_os_open = builtins.open, io.open, os.open

    def spy(real):
        def opener(*args, **kwargs):
            opened.append(1)
            return real(*args, **kwargs)
        return opener

    monkeypatch.setattr(builtins, "open", spy(real_open))
    monkeypatch.setattr(io, "open", spy(real_io_open))
    monkeypatch.setattr(os, "open", spy(real_os_open))
    plan(at)
    assert opened == []
    assert calls["start_plan"] == [] and contexts == []
    expected = T.TX_APP_NOT_READY.format(items="、".join(name for _, name in BE.COMPONENTS))
    assert in_tab(at, 0, "Warning") == [expected] and in_tab(at, 1, "Warning") == [expected]
    assert len(BE.COMPONENTS) == 7 and all(name in expected for _, name in BE.COMPONENTS)
    assert isinstance(outcome(at), S.NotReady) and outcome(at).items == BE.COMPONENT_CODES
    assert at.get("status") == [] and texts_of(at, "Error") == []             # no form check, no run


# ================================================================ AC(2): app/demo.py

def test_ac2_demo_has_the_simulated_label_the_banner_and_the_controls():
    at = demo_at()
    assert ":violet-badge[模擬]" in badges(at)
    found = nodes(at)
    simulated = index(found, lambda n: value(n) == ":violet-badge[模擬]")
    banner = index(found, lambda n: kind(n) == "Info" and value(n) == T.TX_APP_DEMO_BANNER)
    select = index(found, lambda n: kind(n) == "Selectbox")
    profile = index(found, lambda n: kind(n) == "Expander" and label(n) == T.TX_PROFILE_TITLE)
    assert simulated < banner < select < profile                                # PG-4
    box = at.selectbox(key=P.K_DEMO_SELECT)
    assert box.label == T.TX_APP_DEMO_CASE
    assert box.options == [c.label for c in C.CASES]
    assert at.button(key=P.K_DEMO_LOAD).label == T.TX_APP_DEMO_LOAD
    assert T.TX_APP_DEMO_SCRIPT in texts_of(at, "Caption")
    assert T.TX_APP_DEMO_SNAPSHOT in texts_of(at, "Caption") and T.TX_APP_DEMO_GPX in texts_of(at, "Caption")
    toggle = at.toggle(key=F.K_SNAPSHOT)                                         # FI-7
    assert toggle.value is True and toggle.proto.disabled is True
    assert at.text_input(key=F.K_GPX).proto.disabled is True                    # FI-6


def test_fi7_the_demo_snapshot_switch_stays_on_and_fi6_the_path_is_the_cases():
    from streamlit.testing.v1.errors import AppTestError
    at = demo_at("target-gpx")
    with pytest.raises(AppTestError):                                     # disabled, as in a browser
        at.toggle(key=F.K_SNAPSHOT).set_value(False)
    with pytest.raises(AppTestError):
        at.text_input(key=F.K_GPX).input("C:\\other\\path.gpx")
    at.session_state[F.K_SNAPSHOT] = False                                # even if a value arrives
    at.session_state[F.K_GPX] = "C:\\other\\path.gpx"
    at.run()
    assert at.toggle(key=F.K_SNAPSHOT).value is True
    assert at.text_input(key=F.K_GPX).value == DemoBackend("target-gpx").form_extras().target_gpx_label
    assert ":blue-badge[資料快照]" in badges(at)


def _date_caption_follows_the_date_input(at) -> bool:
    found = nodes(at)
    date = index(found, lambda n: kind(n) == "DateInput")
    return kind(found[date + 1]) == "Caption" and value(found[date + 1]) == T.TX_APP_DEMO_DATE


def test_r40_3_the_demo_date_is_fixed_to_the_first_case_before_a_case_is_loaded():
    from streamlit.testing.v1.errors import AppTestError
    at = demo_at()
    field = at.date_input(key=F.K_DATE)
    assert field.value == C.CASES[0].preset.plan_date and field.proto.disabled is True
    assert _date_caption_follows_the_date_input(at)
    assert T.TX_APP_DEMO_DATE == "示範模式的合成資料只對應這一天，日期固定。"
    with pytest.raises(AppTestError):                                     # disabled, as in a browser
        field.set_value(date(2026, 12, 1))
    at.session_state[F.K_DATE] = date(2026, 12, 1)                        # even if a value arrives
    at.run()
    assert at.date_input(key=F.K_DATE).value == C.CASES[0].preset.plan_date


def test_r40_3_the_demo_date_is_the_loaded_cases_date_and_reaches_the_plan_form(calls):
    at = plan(demo_at("feasible-attached"))
    preset = C.case_by_id("feasible-attached").preset
    assert at.date_input(key=F.K_DATE).value == preset.plan_date
    assert at.date_input(key=F.K_DATE).proto.disabled is True
    assert calls["start_plan"][0][0].plan_date == preset.plan_date
    assert _date_caption_follows_the_date_input(at)


def test_r40_3_the_product_date_is_editable_today_and_has_no_demo_caption():
    at = main_at()
    field = at.date_input(key=F.K_DATE)
    assert field.proto.disabled is False
    assert field.value == datetime.now(PLUS8).date()                      # ProductBackend.now() (FI-1)
    assert T.TX_APP_DEMO_DATE not in page_strings(at)
    field.set_value(date(2026, 12, 1)).run()
    assert at.date_input(key=F.K_DATE).value == date(2026, 12, 1)


def test_r40_3_the_date_follows_the_current_choice_with_synthetic_dates():
    first, second = C.CASES[0], C.CASES[1]
    other_day = dataclasses.replace(second.preset, plan_date=date(2026, 11, 29))
    STUB["backend"] = StubBackend(inner=DemoBackend(first.case_id))
    STUB["demo"] = P.DemoPanel((P.DemoChoice(first.case_id, first.label, first.preset),
                                P.DemoChoice(second.case_id, second.label, other_day)))
    at = stub_test().run()
    assert at.date_input(key=F.K_DATE).value == first.preset.plan_date        # nothing loaded: the first
    at.session_state[S.DEMO_CASE] = second.case_id
    at.run()
    assert at.date_input(key=F.K_DATE).value == date(2026, 11, 29)           # the session's case
    at.session_state[S.DEMO_CASE] = "not-a-case"
    at.run()
    assert at.exception                                                       # fail closed (PG-5 in the entry)


def test_r40_3_a_stub_without_demo_controls_starts_at_backend_now():
    STUB["backend"] = StubBackend(inner=DemoBackend("feasible-attached"))
    at = stub_test().run()
    assert at.date_input(key=F.K_DATE).value == NOW.date() and at.date_input(key=F.K_DATE).proto.disabled is False


@pytest.mark.parametrize("case", C.CASES, ids=lambda c: c.case_id)
def test_ac2_loading_a_case_fills_the_fields_with_its_preset_and_does_not_plan(calls, case):
    at = demo_at(case.case_id)
    preset = case.preset
    assert at.text_area(key=F.K_TEXT).value == preset.free_text
    assert at.date_input(key=F.K_DATE).value == preset.plan_date
    assert at.time_input(key=F.K_EARLIEST).value == preset.earliest_departure
    assert at.time_input(key=F.K_DEADLINE).value == preset.latest_arrival
    assert at.number_input(key=F.K_FUEL).value == preset.start_fuel_pct
    assert at.radio(key=F.K_TRIP).value == F.trip_label(preset.trip_type)
    label_of_case = DemoBackend(case.case_id).form_extras().target_gpx_label
    assert at.text_input(key=F.K_GPX).value == (label_of_case or "")
    assert at.toggle(key=F.K_SNAPSHOT).value is True
    assert get(at, S.DEMO_CASE) == case.case_id
    assert calls["start_plan"] == [] and outcome(at) is None                    # no plan
    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE]


def test_ac2_loading_clears_the_result_and_the_clarification():
    at = plan(demo_at("one-round-several-questions"))
    assert isinstance(outcome(at), RUN.Clarification) and has(at, S.PENDING)
    load(at, "feasible-attached")
    for key in S.RESULT_KEYS:
        assert get(at, key) is None
    assert [n for n in nodes(at) if kind(n) == "ChatMessage"] == []


def test_ac2_profile_with_enough_data_pf2():
    at = demo_at("feasible-attached")
    summary = DemoBackend("feasible-attached").profile_summary()
    metrics = {m.label: m.value for m in at.metric}
    assert metrics == {T.LABEL_METRIC_TRIPS: str(summary.n_trips),
                       T.LABEL_METRIC_SEGMENTS: str(summary.n_segments),
                       T.LABEL_METRIC_KM: "54.0"}
    table = [t for t in at.table if list(t.value.columns) == [T.LABEL_COL_CATEGORY, T.LABEL_COL_SEGMENTS,
                                                               T.LABEL_COL_TRIPS, T.LABEL_COL_ENOUGH]][0]
    rows = table.value.to_dict("records")
    assert rows == [{T.LABEL_COL_CATEGORY: CATEGORY_NAMES[c.category], T.LABEL_COL_SEGMENTS: str(c.n_segments),
                     T.LABEL_COL_TRIPS: str(c.n_trips), T.LABEL_COL_ENOUGH: "足夠"} for c in summary.categories]
    expander = [e for e in at.expander if e.label == T.TX_PROFILE_TITLE][0]
    assert expander.proto.expanded is False                                    # PF-1
    inside = [value(n) for n in walk(expander)]
    assert T.TX_U6_ALL_ENOUGH in inside and T.TX_U7 in inside
    assert T.TX_ING_DEMO_NO_UPLOAD in inside                                    # DD-ING-12 (3)
    assert at.get("file_uploader") == []
    assert [w for w in inside if isinstance(w, str) and "的路段還不夠" in w] == []


def test_ac2_profile_with_a_short_category_pf2():
    at = demo_at("default-margin")
    summary = DemoBackend("default-margin").profile_summary()
    short = [c for c in summary.categories if not c.sufficient]
    assert [c.category for c in short] == ["C3"]
    expected = ("高曲率（連續彎道）的路段還不夠（目前 1 段，需要 2 段）。路線含有這類路段時，"
                "系統無法估計抵達時間，會如實顯示 UNKNOWN。再上傳含有這類路段的行程就可以補上。")
    assert texts_of(at, "Warning") == [expected]
    assert T.TX_U6_ALL_ENOUGH not in page_strings(at)
    rows = [t for t in at.table if T.LABEL_COL_ENOUGH in t.value.columns][0].value.to_dict("records")
    assert [r[T.LABEL_COL_ENOUGH] for r in rows] == ["足夠", "足夠", "不足"]


# ---------------------------------------------------------------- test backends (synthetic)

class StubBackend:
    """A test backend of the BE-1 seam with fixed answers (synthetic)."""

    mode = "demo"

    def __init__(self, *, summary=None, inner=None, context=None, vocabulary=None):
        self._summary, self._inner, self._context = summary, inner, context
        self._vocabulary = vocabulary

    def readiness(self):
        return ()

    def profile_summary(self):
        return self._summary

    def vocabulary_names(self):
        return self._vocabulary

    def margin_basis(self):
        return self._inner.margin_basis() if self._inner else "loo_rule"

    def form_extras(self):
        return self._inner.form_extras() if self._inner else BE.FormExtras(None, None)

    def now(self):
        return NOW

    def new_context(self, *, request_id, now):
        return self._context(request_id=request_id, now=now)


def _no_trip_summary():
    header = {"pace_version": "synthetic-0", "n_trips": 0, "trip_ids": [], "min_segments": 2,
              "category_scheme": "curv-tercile-20-60"}
    categories = [{"seg_category": c, "n_segments": 0} for c in ("C1", "C2", "C3")]
    return BE.profile_summary_from(header, categories, None)


def test_ac2_pf2_no_trips_uses_the_first_u6_text_and_none_shows_a_dash():
    STUB["backend"] = StubBackend(summary=_no_trip_summary())
    at = stub_test().run()
    assert not at.exception
    assert T.TX_U6_NO_GPX in texts_of(at, "Info")
    assert {m.label: m.value for m in at.metric}[T.LABEL_METRIC_KM] == "—"
    rows = [t for t in at.table if T.LABEL_COL_TRIPS in t.value.columns][0].value.to_dict("records")
    assert [r[T.LABEL_COL_TRIPS] for r in rows] == ["—", "—", "—"]
    assert texts_of(at, "Warning") == []


def test_pf6_the_vocabulary_names_only():
    at = demo_at()
    vocab = [e for e in at.expander if e.label == T.TX_VOCABULARY_TITLE][0]
    tables_in = [n for n in walk(vocab) if kind(n) == "Table"]
    assert tables_in[0].value.to_dict("records") == [{"名稱": n} for n in DemoBackend().vocabulary_names()]


# ================================================================ AC(3): FI-2 (R-37-APP-1)

@pytest.fixture
def forms(monkeypatch):
    """The `start_fuel_pct` of every `PlanForm` the page makes (FI-4)."""
    made = []
    real = F.PlanForm

    def plan_form(**kwargs):
        made.append(kwargs["start_fuel_pct"])
        return real(**kwargs)

    monkeypatch.setattr(F, "PlanForm", plan_form)
    yield made


@pytest.mark.parametrize("fuel", [12.3, 12, 0, 100])
def test_ac3_fuel_with_at_most_one_decimal_reaches_the_plan_form_unchanged(forms, calls, fuel):
    at = demo_at("feasible-attached")
    at.number_input(key=F.K_FUEL).set_value(fuel).run()
    plan(at)
    assert forms == [fuel] and type(forms[0]) is float                          # not rounded
    assert len(calls["start_plan"]) == 1
    assert calls["start_plan"][0][0].start_fuel_pct == fuel
    assert T.TX_APP_FE_FUEL_PRECISION not in page_strings(at)


def test_ac3_fuel_with_two_decimals_is_a_field_error_and_does_not_reach_the_plan_form(forms, calls):
    at = demo_at("feasible-attached")
    at.number_input(key=F.K_FUEL).set_value(12.34).run()
    assert at.number_input(key=F.K_FUEL).value == 12.34                        # 1.67.0 keeps it
    plan(at)
    assert forms == [] and calls["start_plan"] == []
    errors = texts_of(at, "Error")
    assert any(T.TX_APP_FE_FUEL_PRECISION in e for e in errors)              # summary and field
    assert len([e for e in errors if T.TX_APP_FE_FUEL_PRECISION in e]) == 2


@pytest.mark.parametrize("fuel", [100.1, -0.1])
def test_ac3_fuel_out_of_range_is_reset_by_the_widget_and_never_reaches_the_plan_form(forms, calls, fuel):
    at = demo_at("feasible-attached")
    at.number_input(key=F.K_FUEL).set_value(fuel).run()
    assert at.number_input(key=F.K_FUEL).value is None                         # 1.67.0: reset to the default
    plan(at)
    assert fuel not in forms and forms == [None]                               # None goes on (FI-2)
    assert outcome(at) is None                                                  # FormBlocked
    errors = texts_of(at, "Error")
    assert any(T.TX_APP_FE["start_fuel_missing"] in e for e in errors)        # check_form's code


def test_ac3_fi2_the_check_itself():
    for good in (None, 0, 0.0, 12, 12.3, 99.9, 100, 100.0):
        assert F.fuel_is_valid(good), good
    for bad in (12.34, 0.05, 100.1, -0.1, 101, float("nan"), float("inf"), True, "12", 1e-7):
        assert not F.fuel_is_valid(bad), bad


# ================================================================ AC(4): FI-3

def test_ac4_the_deadline_label_follows_the_trip_type_and_keeps_its_value():
    at = demo_at("feasible-attached")
    at.radio(key=F.K_TRIP).set_value(None).run()
    assert at.time_input(key=F.K_DEADLINE).label == "期限"
    assert T.TX_DEADLINE_UNSET_NOTE in texts_of(at, "Caption")
    at.time_input(key=F.K_DEADLINE).set_value(time(16, 45)).run()
    at.radio(key=F.K_TRIP).set_value("來回").run()
    assert at.time_input(key=F.K_DEADLINE).label == DEADLINE_LABELS["round_trip"]
    assert at.time_input(key=F.K_DEADLINE).value == time(16, 45)
    assert T.TX_DEADLINE_UNSET_NOTE not in texts_of(at, "Caption")
    at.radio(key=F.K_TRIP).set_value("單向").run()
    assert at.time_input(key=F.K_DEADLINE).label == DEADLINE_LABELS["one_way"]
    assert at.time_input(key=F.K_DEADLINE).value == time(16, 45)


def test_ac4_u9_under_the_deadline_after_a_start_anchor_result():
    at = plan(demo_at("feasible-attached"))
    result = outcome(at).result
    assert result["adopted_conditions"]["route_request"]["origin"]["kind"] == "start_anchor"
    found = nodes(at)
    deadline = index(found, lambda n: kind(n) == "TimeInput" and n.key == F.K_DEADLINE)
    fuel = index(found, lambda n: kind(n) == "NumberInput" and n.key == F.K_FUEL)
    u9 = index(found, lambda n: kind(n) == "Caption" and value(n) == T.TX_U9)
    assert deadline < u9 < fuel


def test_ac4_no_u9_before_a_result_or_for_another_origin():
    at = demo_at("replan-found")
    assert T.TX_U9 not in page_strings(at)
    plan(at)
    origin = outcome(at).result["adopted_conditions"]["route_request"]["origin"]
    assert origin["kind"] != "start_anchor"
    assert T.TX_U9 not in texts_of(at, "Caption")


# ================================================================ AC(5): FI-4, FI-5

def test_ac5_form_blocked_u2_under_the_field_summary_on_top_no_planner_call(counting, calls):
    at = demo_at("form-blocked")
    marker = "ZQXMARK"
    at.text_area(key=F.K_TEXT).input(f"從示範路 12 號出發 {marker}，經示範山莊到示範山頂來回。").run()
    plan(at)
    assert len(calls["start_plan"]) == 1
    assert sum(t.total() for t in counting) == 0                               # S26
    found = nodes(at)
    header = index(found, lambda n: kind(n) == "Header" and value(n) == T.LABEL_PLANNER)
    summary = index(found, lambda n: kind(n) == "Error" and T.TX_APP_FIELD_SUMMARY in value(n))
    text_area = index(found, lambda n: kind(n) == "TextArea")
    assert header < summary < text_area
    assert plan_texts.TX_INPUT_GUARD in value(found[summary])
    assert below_text_area(at, plan_texts.TX_INPUT_GUARD)
    for node in found:
        if kind(node) in ("Error", "Warning", "Info", "Caption"):
            assert marker not in (value(node) or "") and "12 號" not in (value(node) or "")
    shown = "\n".join(s for n in found if kind(n) != "TextArea" for s in [str(getattr(n, "proto", ""))])
    assert marker not in shown
    assert outcome(at) is None                                                  # FormBlocked is not stored


def test_ac5_the_file_name_guard_uses_its_message():
    at = demo_at("feasible-attached")
    at.text_area(key=F.K_TEXT).input("從示範車站出發，參考 ride_0001.gpx 的路線。").run()
    plan(at)
    assert below_text_area(at, plan_texts.TX_GUARD_FILE)
    assert "ride_0001" not in "\n".join(texts_of(at, "Error"))


def test_ac5_form_blocked_keeps_the_current_result_ss4():
    at = plan(demo_at("feasible-attached"))
    first = outcome(at)
    assert isinstance(first, RUN.PlanOutcome)
    at.text_area(key=F.K_TEXT).input("從示範路 12 號出發。").run()
    plan(at)
    assert outcome(at) is first
    assert any("行程描述" in w for w in texts_of(at, "Warning"))               # stale (SS-5)


def test_ac5_app_level_errors_fi4_no_plan_form(forms, calls):
    at = demo_at("feasible-attached")
    at.time_input(key=F.K_EARLIEST).set_value(None)
    at.time_input(key=F.K_DEADLINE).set_value(None).run()
    plan(at)
    assert forms == [] and calls["start_plan"] == []
    errors = texts_of(at, "Error")
    summary = [e for e in errors if T.TX_APP_FIELD_SUMMARY in e]
    assert len(summary) == 1
    assert T.TX_APP_FE_DEPARTURE in summary[0]
    assert T.TX_APP_FE_DEADLINE.format(deadline_label="期限") in summary[0]
    assert T.TX_APP_FE_DEPARTURE in errors and T.TX_APP_FE_DEADLINE.format(deadline_label="期限") in errors


def test_ac5_date_missing_is_a_field_error(calls):
    STUB["backend"] = StubBackend(inner=DemoBackend("feasible-attached"))    # editable date (FI-1)
    at = stub_test().run()
    at.time_input(key=F.K_EARLIEST).set_value(time(6, 0))
    at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
    at.date_input(key=F.K_DATE).set_value(None).run()
    plan(at)
    assert T.TX_APP_FE_DATE in texts_of(at, "Error") and calls["start_plan"] == []


def test_ac5_other_fm2_codes_show_their_fixed_texts():
    at = demo_at("feasible-attached")
    at.radio(key=F.K_TRIP).set_value("來回")
    at.time_input(key=F.K_DEADLINE).set_value(time(5, 0)).run()
    plan(at)
    expected = T.TX_APP_FE["deadline_not_after_departure"].format(deadline_label=DEADLINE_LABELS["round_trip"])
    assert expected in texts_of(at, "Error")
    at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
    at.text_area(key=F.K_TEXT).input("").run()
    plan(at)
    assert T.TX_APP_FE["no_route_input"] in texts_of(at, "Error")
    at.text_area(key=F.K_TEXT).input("示範" * 501).run()
    plan(at)
    assert T.TX_APP_FE["free_text_too_long"].format(n=1000) in texts_of(at, "Error")


def test_ac5_form_errors_cover_every_fm2_code():
    from moto_copilot.planner.form import FORM_ERROR_CODES, FormError
    for code in FORM_ERROR_CODES:
        message = "固定訊息" if code in ("free_text_blocked", "free_text_has_file_name") else None
        (error,) = F.form_errors([FormError(code, message)], "期限")
        assert error.field in F.SLOT_FIELDS and error.text
        assert error.text == message or message is None


def test_fi4_the_plan_form_is_composed_as_fi4_says(calls):
    at = plan(demo_at("target-gpx"))
    form, ctx = calls["start_plan"][0]
    preset = C.case_by_id("target-gpx").preset
    assert form.plan_date == preset.plan_date
    assert form.earliest_departure == datetime.combine(preset.plan_date, preset.earliest_departure, tzinfo=PLUS8)
    assert form.latest_arrival.utcoffset().total_seconds() == 8 * 3600
    assert form.free_text is None                                              # "" -> None
    assert form.target_gpx_ref == DemoBackend("target-gpx").form_extras().target_gpx_ref
    assert form.target_gpx_turnaround_km is None and form.data_mode == "snapshot"
    assert form.trip_type == "round_trip"
    assert ctx.now == NOW                                                      # R-39-APP2-1
    assert len(ctx.request_id) == 32 and int(ctx.request_id, 16) >= 0
    assert isinstance(outcome(at), RUN.PlanOutcome)


def test_fi4_the_trip_description_is_not_trimmed(calls):
    at = demo_at("feasible-attached")
    text = "  " + C.case_by_id("feasible-attached").preset.free_text + "  "
    at.text_area(key=F.K_TEXT).input(text).run()
    plan(at)
    assert calls["start_plan"][0][0].free_text == text


# ================================================================ AC(6): SS-3 (R-38-APP-1)

def test_ac6_the_clarification_block_shows_the_request_as_it_is():
    at = plan(demo_at("one-round-several-questions"))
    clarification = outcome(at)
    assert isinstance(clarification, RUN.Clarification)
    questions = clarification.request["questions"]
    radios = clarify_radios(at)
    assert [r.label for r in radios] == [q["text"] for q in questions]
    assert [r.options for r in radios] == [q["options"] for q in questions]
    assert [r.value for r in radios] == [None] * len(questions)
    chat = [n for n in nodes(at) if kind(n) == "ChatMessage"]
    assert len(chat) == 1
    inside = [value(n) for n in walk(chat[0])]
    assert T.TX_APP_CLARIFY_INTRO in inside
    assert T.TX_CLARIFY_BUTTON in [label(n) for n in walk(chat[0])]
    assert get(at, S.PENDING) is clarification.pending                           # the same object
    assert get(at, S.PENDING_CTX).request_id in radios[0].key
    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE]                              # SS-8


def test_ac6_a_required_question_left_empty_is_incomplete_and_continue_plan_is_not_called(calls):
    at = plan(demo_at("one-round-several-questions"))
    answer(at, {0: "示範車站"})                                                   # trip type missing
    reply(at)
    assert calls["continue_plan"] == []
    assert T.TX_APP_CLARIFY_INCOMPLETE in texts_of(at, "Error")
    assert isinstance(outcome(at), RUN.Clarification) and has(at, S.PENDING)


def test_ac6_optional_questions_may_stay_empty(calls):
    at = plan(demo_at("one-round-several-questions"))
    answer(at, {0: "示範車站", 1: "來回"})
    reply(at)
    assert len(calls["continue_plan"]) == 1
    assert calls["continue_plan"][0][1] == {0: "示範車站", 1: "來回"}
    assert isinstance(outcome(at), RUN.BreakBlocked)                             # CQ-4 not answered
    assert not has(at, S.PENDING) and not has(at, S.PENDING_CTX)


def test_ac6_item4_one_round_several_questions_gives_the_dm4_result(calls, monkeypatch):
    _no_pickle(monkeypatch)
    at = plan(demo_at("one-round-several-questions"))
    clarification = outcome(at)
    pending, ctx = clarification.pending, get(at, S.PENDING_CTX)
    answer(at, ROUND_SEVERAL)
    reply(at)
    (given_pending, given_answers, given_ctx), = calls["continue_plan"]
    assert given_pending is pending and given_ctx is ctx                        # unchanged, same process
    assert given_answers == ROUND_SEVERAL and all(type(k) is int for k in given_answers)
    final = outcome(at)
    assert isinstance(final, RUN.PlanOutcome) and final.result_kind == "plan"
    result = final.result
    assert result["adopted_conditions"]["route_request"]["trip_type"] == "round_trip"
    rider = [b for b in result["adopted_conditions"]["breaks"] if b["purpose"] == "rest"]
    assert len(rider) == 1 and rider[0]["after_checkpoint_id"] < result["route"]["turnaround_checkpoint_id"]
    assert not has(at, S.PENDING) and [n for n in nodes(at) if kind(n) == "ChatMessage"] == []
    assert st.get_option("runner.enforceSerializableSessionState") is False


def test_ac6_item3_the_direction_question_gives_the_dm4_result(calls, monkeypatch):
    _no_pickle(monkeypatch)
    at = plan(demo_at("round-trip-break-direction"))
    assert [r.options for r in clarify_radios(at)] == [["去程", "回程", "不安排這段休息"]]
    answer(at, {0: "回程"})
    reply(at)
    result = outcome(at).result
    assert result["result_kind"] == "plan"
    turnaround = result["route"]["turnaround_checkpoint_id"]
    rider = [b for b in result["adopted_conditions"]["breaks"] if b["purpose"] == "rest"]
    assert len(rider) == 1 and rider[0]["origin"] == "clarification" and rider[0]["after_checkpoint_id"] > turnaround
    plan_id = result["recommended_plan_id"]
    recommended = [c for c in result["candidates"] if c["plan_id"] == plan_id][0]
    stations = [c for c in recommended["fuel_plan"]["checkpoints"] if c["kind"] == "fuel_station"]
    assert len(stations) == 2 and stations[0]["checkpoint_id"] < turnaround < stations[1]["checkpoint_id"]


def _no_pickle(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("pickle was used")

    for name in ("dumps", "dump", "loads", "load", "Pickler", "Unpickler"):
        monkeypatch.setattr(pickle, name, refuse)


def _minutes_backend():
    """A synthetic backend whose scripted UNDERSTAND gives a break without its minutes (CQ-6)."""
    inner = DemoBackend("replan-found")
    quote = "在示範山頂休息一下"
    reply_json = json.dumps({
        "trip_type": "round_trip", "origin": {"ref_id": "DEMO-ORIGIN"},
        "destination": {"ref_id": "DEMO-DEST", "entry_ref_id": None}, "via": [{"ref_id": "DEMO-VIA"}],
        "route_text": None, "unresolved_names": [], "rest_policy": "none", "conflicts": [],
        "refuel_requests": [],
        "break_requests": [{"place": "DEMO-DEST", "direction": None, "duration_min": None, "source_text": quote}],
    }, ensure_ascii=False)

    def context(*, request_id, now):
        ctx = inner.new_context(request_id=request_id, now=now)
        script = DemoScript(understand=(reply_json,), explain=(json.dumps({"text": "計畫狀態。"}),))
        return dataclasses.replace(ctx, planner=LlmPlanner(DemoTransport(script)))

    return StubBackend(inner=inner, context=context), "從示範車站出發，經示範山莊到示範山頂來回，" + quote + "。"


def test_ac6_a_minutes_question_is_a_required_whole_number(calls):
    backend, text = _minutes_backend()
    STUB["backend"] = backend
    at = stub_test().run()
    at.text_area(key=F.K_TEXT).input(text)
    at.date_input(key=F.K_DATE).set_value(C.DEMO_DAY)        # the synthetic inputs' day (APP-1 C-7)
    at.time_input(key=F.K_EARLIEST).set_value(time(6, 0))
    at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
    at.number_input(key=F.K_FUEL).set_value(80.0)
    at.toggle(key=F.K_SNAPSHOT).set_value(True).run()                  # the synthetic snapshots
    plan(at)
    clarification = outcome(at)
    assert isinstance(clarification, RUN.Clarification)
    questions = clarification.request["questions"]
    numbers = clarify_numbers(at)
    assert [q["options"] for q in questions] == [None] and len(numbers) == 1
    assert numbers[0].label == questions[0]["text"]
    assert numbers[0].proto.min == 1 and numbers[0].proto.max == 600 and numbers[0].value is None
    reply(at)
    assert calls["continue_plan"] == [] and T.TX_APP_CLARIFY_INCOMPLETE in texts_of(at, "Error")
    clarify_numbers(at)[0].set_value(25).run()
    reply(at)
    assert calls["continue_plan"][0][1] == {0: 25} and type(calls["continue_plan"][0][1][0]) is int
    result = outcome(at).result
    assert result["result_kind"] in ("plan", "infeasible")
    rider = [b for b in result["adopted_conditions"]["breaks"] if b["purpose"] == "rest"]
    assert [(b["duration_s"], b["origin"]) for b in rider] == [(1500, "clarification")]


def test_ss3_the_required_rule():
    assert S.is_required({"topic": "start_point", "options": ["a"]})
    assert S.is_required({"topic": "trip_type", "options": ["a"]})
    assert S.is_required({"topic": "other", "options": None})
    assert not S.is_required({"topic": "other", "options": ["a", "b"]})


def test_ss3_a_second_clarification_is_a_program_error(monkeypatch):
    at = plan(demo_at("round-trip-break-direction"))
    clarification = outcome(at)
    monkeypatch.setattr(RUN, "continue_plan", lambda pending, answers, ctx: clarification)
    answer(at, {0: "回程"})
    reply(at)
    assert T.TX_APP_INTERNAL in texts_of(at, "Error")
    for key in S.RESULT_KEYS:
        assert get(at, key) is None


# ================================================================ AC(7): SS-7

def test_ac7_changing_a_field_while_a_clarification_is_pending_cancels_it(calls):
    at = plan(demo_at("one-round-several-questions"))
    assert has(at, S.PENDING)
    at.number_input(key=F.K_FUEL).set_value(55.0).run()
    assert T.TX_APP_CLARIFY_CANCELLED in texts_of(at, "Warning")
    assert [n for n in nodes(at) if kind(n) == "ChatMessage"] == [] and clarify_radios(at) == []
    for key in S.RESULT_KEYS:
        assert get(at, key) is None
    assert calls["continue_plan"] == []
    assert not any(w.startswith("結果已過期") for w in texts_of(at, "Warning"))


# ================================================================ AC(8): SS-5

def test_ac8_changing_a_field_after_a_result_marks_it_stale_and_keeps_it():
    at = plan(demo_at("feasible-attached"))
    first = outcome(at)
    assert isinstance(first, RUN.PlanOutcome)
    assert not any(w.startswith("結果已過期") for w in texts_of(at, "Warning"))
    at.number_input(key=F.K_FUEL).set_value(55.0).run()
    stale = T.TX_APP_STALE.format(reason=T.TX_APP_STALE_FIELDS.format(fields="出發油量"))
    found = nodes(at)
    position = index(found, lambda n: kind(n) == "Warning" and value(n) == stale)
    tabs = index(found, lambda n: kind(n) == "Tab")
    assert position < tabs                                                       # PG-1 (7)
    assert outcome(at) is first                                                  # the old result stays
    assert ":blue-badge[資料快照]" in badges(at)
    at.text_area(key=F.K_TEXT).input("從示範出發點出發，到示範山頂來回。")
    at.radio(key=F.K_TRIP).set_value("單向").run()
    stale = T.TX_APP_STALE.format(reason=T.TX_APP_STALE_FIELDS.format(fields="行程描述、出發油量、行程型態"))
    assert stale in texts_of(at, "Warning")
    at.time_input(key=F.K_DEADLINE).set_value(time(16, 0)).run()
    assert any(DEADLINE_LABELS["one_way"] in w for w in texts_of(at, "Warning"))
    at.text_area(key=F.K_TEXT).input(C.case_by_id("feasible-attached").preset.free_text)
    at.radio(key=F.K_TRIP).set_value(None)
    at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
    at.number_input(key=F.K_FUEL).set_value(80.0).run()
    assert not any(w.startswith("結果已過期") for w in texts_of(at, "Warning"))   # equal again


def test_ss5_changed_fields_in_form_order():
    before = F.FieldValues("a", date(2026, 11, 22), time(6), time(17), 80.0, None, "", True)
    after = F.FieldValues("b", date(2026, 11, 23), time(7), time(18), 81.0, "round_trip", "x", False)
    assert F.changed_fields(before, after) == ("行程描述", "日期", "最早可出發時間", "最晚回到出發點時間",
                                               "出發油量", "行程型態", "目標路線 GPX", "Snapshot Mode")
    assert repr(after) == "FieldValues()"


# ================================================================ AC(9): SS-8

@pytest.mark.parametrize("case_id, kind_name, messages", [
    ("planner-unavailable", RUN.PlannerUnavailable, (plan_texts.TX_PLANNER_UNAVAILABLE,)),
    ("refuel-unsupported", RUN.RefuelUnsupported,
     (plan_texts.TX_REFUEL_UNSUPPORTED.format(source_text="在示範加油站乙加油"),)),
])
def test_ac9_outcomes_shown_under_the_trip_description(case_id, kind_name, messages):
    at = plan(demo_at(case_id))
    assert isinstance(outcome(at), kind_name)
    for message in messages:
        assert below_text_area(at, message)
    assert in_tab(at, 0, "Info") == [T.TX_APP_NO_PLAN] and in_tab(at, 1, "Info") == [T.TX_APP_NO_PLAN]
    assert at.get("status")[0].label == T.TX_APP_STEPS_DONE                    # SS-6


def test_ac9_break_blocked_after_the_reply():
    at = plan(demo_at("break-blocked"))
    reply(at)                                                                   # the direction left empty
    assert isinstance(outcome(at), RUN.BreakBlocked)
    assert below_text_area(at, plan_texts.TX_BREAK_UNPLACEABLE.format(source_text=C.BREAK_QUOTE))
    assert in_tab(at, 0, "Info") == [T.TX_APP_NO_PLAN] and in_tab(at, 1, "Info") == [T.TX_APP_NO_PLAN]


def test_ac9_preparation_failed_in_both_tabs():
    at = plan(demo_at("preparation-failed"))
    assert isinstance(outcome(at), RUN.PreparationFailed)
    message = outcome(at).message
    assert in_tab(at, 0, "Error") == [message] and in_tab(at, 1, "Error") == [message]
    assert not below_text_area(at, message)
    statuses = [p for p in ("FEASIBLE", "CONDITIONAL", "INFEASIBLE") if p in page_strings(at)]
    assert statuses == []


def test_ss6_the_progress_collapses_into_one_line_and_shows_no_percentage():
    at = plan(demo_at("feasible-attached"))
    (status,) = at.get("status")
    assert status.label == T.TX_APP_STEPS_DONE and status.proto.expanded is False
    assert [value(n) for n in walk(status) if kind(n) == "Markdown"] == [T.TX_APP_STEPS]
    assert "%" not in T.TX_APP_STEPS and "%" not in T.TX_APP_STEPS_RUNNING


def test_ss8_idle_without_a_result_and_the_apptwo_result_place():
    at = demo_at("feasible-attached")
    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE] and in_tab(at, 1, "Info") == [T.TX_APP_IDLE]
    plan(at)
    assert isinstance(outcome(at), RUN.PlanOutcome)
    assert T.TX_APP_IDLE not in in_tab(at, 0, "Info") and T.TX_APP_IDLE not in in_tab(at, 1, "Info")


# ================================================================ AC(10): ER-1 to ER-4

def _no_secret(at):
    assert "ZQX-APP2-SECRET" not in page_strings(at)
    for key in S.RESULT_KEYS + (S.DEMO_CASE,):
        assert not isinstance(get(at, key), BaseException)


def test_ac10_an_exception_of_start_plan_shows_only_the_internal_text(monkeypatch):
    at = plan(demo_at("one-round-several-questions"))
    assert has(at, S.PENDING)

    def boom(form, ctx):
        raise RuntimeError(SECRET)

    monkeypatch.setattr(RUN, "start_plan", boom)
    plan(at)
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    _no_secret(at)
    for key in S.RESULT_KEYS:
        assert get(at, key) is None
    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE]
    assert not at.exception


def test_er1_an_exception_of_continue_plan_shows_only_the_internal_text(monkeypatch):
    at = plan(demo_at("round-trip-break-direction"))

    def boom(pending, answers, ctx):
        raise ValueError(SECRET)

    monkeypatch.setattr(RUN, "continue_plan", boom)
    answer(at, {0: "回程"})
    reply(at)
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    _no_secret(at)
    for key in S.RESULT_KEYS:
        assert get(at, key) is None


def test_er1_an_exception_of_new_context_shows_only_the_internal_text(monkeypatch):
    def boom(self, *, request_id, now):
        raise TypeError(SECRET)

    monkeypatch.setattr(DB.DemoBackend, "new_context", boom)
    at = plan(demo_at("feasible-attached"))
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    _no_secret(at)


def test_er1_a_plan_result_invalid_is_a_program_error(monkeypatch):
    def boom(form, ctx):
        raise RUN.PlanResultInvalid(["V-1"])

    monkeypatch.setattr(RUN, "start_plan", boom)
    at = plan(demo_at("feasible-attached"))
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    assert "V-1" not in page_strings(at)


def test_er1_an_exception_of_the_result_area_shows_only_the_internal_text(monkeypatch):
    def boom(result, meta, **kwargs):
        raise KeyError(SECRET)

    monkeypatch.setattr(P, "render_plan_result", boom)
    at = plan(demo_at("feasible-attached"))
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    _no_secret(at)
    for key in S.RESULT_KEYS:
        assert get(at, key) is None
    assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE]


def test_er1_an_unknown_outcome_is_a_program_error(monkeypatch):
    monkeypatch.setattr(RUN, "start_plan", lambda form, ctx: object())
    at = plan(demo_at("feasible-attached"))
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    assert outcome(at) is None


def test_er4_no_retry_after_an_exception(monkeypatch):
    tries = []

    def boom(form, ctx):
        tries.append(1)
        raise RuntimeError(SECRET)

    monkeypatch.setattr(RUN, "start_plan", boom)
    plan(demo_at("feasible-attached"))
    assert tries == [1]


# ================================================================ AC(11): PG-3, PG-5

def test_ac11_pg3_the_data_mode_label():
    assert P.data_mode_label({"adopted_conditions": {"data_mode": "snapshot"}}, False) == T.LABEL_SNAPSHOT
    assert P.data_mode_label({"adopted_conditions": {"data_mode": "live"}}, True) == T.LABEL_LIVE
    assert P.data_mode_label(None, True) == T.LABEL_SNAPSHOT
    assert P.data_mode_label(None, False) == T.LABEL_LIVE
    with pytest.raises(ValueError):
        P.data_mode_label({"adopted_conditions": {"data_mode": "other"}}, True)
    assert T.LABEL_SNAPSHOT == ("資料快照", "blue") and T.LABEL_LIVE == ("真實 API", "gray")
    assert T.LABEL_SIMULATED == ("模擬", "violet")


def test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after():
    at = main_at()
    assert badges(at) == [":gray-badge[真實 API]"]
    at.toggle(key=F.K_SNAPSHOT).set_value(True).run()
    assert badges(at) == [":blue-badge[資料快照]"]
    at = plan(demo_at("feasible-attached"))
    assert outcome(at).result["adopted_conditions"]["data_mode"] == "snapshot"
    assert badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]


def _raising_render(*args, **kwargs):
    raise RuntimeError(SECRET)


@pytest.mark.parametrize("entry", ["main.py", "demo.py"])
def test_ac11_pg5_an_exception_of_the_page_shows_only_the_internal_text(monkeypatch, entry):
    monkeypatch.setattr(P, "render", _raising_render)
    at = app_test(entry).run()
    assert not at.exception
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    assert "ZQX-APP2-SECRET" not in page_strings(at) and "RuntimeError" not in page_strings(at)


def test_ac11_pg5_a_bad_demo_case_shows_only_the_internal_text(monkeypatch):
    at = app_test("demo.py")
    at.session_state[S.DEMO_CASE] = "not-a-case"
    at.run()
    assert not at.exception and texts_of(at, "Error") == [T.TX_APP_INTERNAL]


def test_ac11_pg5_streamlit_control_exceptions_are_not_caught():
    for name in ("RerunException", "StopException", "ScriptControlException"):
        cls = getattr(script_exceptions, name)
        assert issubclass(cls, BaseException) and not issubclass(cls, Exception), name


def test_ac11_pg5_a_rerun_passes_through_the_entry(monkeypatch):
    real = P.render
    seen = []

    def render(backend, demo=None):
        seen.append(1)
        if len(seen) == 1:
            st.rerun()
        return real(backend, demo=demo)

    monkeypatch.setattr(P, "render", render)
    at = app_test("main.py").run()
    assert len(seen) == 2 and texts_of(at, "Error") == [] and not at.exception
    assert [t.value for t in at.title] == [T.TX_APP_TITLE]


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
    return {s for s in found if len(s) > 1 and not re.fullmatch(r"[A-Z_]+", s)}   # codes are not texts


def test_e7_no_plan_text_is_copied_into_the_app_modules():
    plan_strings = _plan_strings()
    assert "單向" in plan_strings and plan_texts.TX_INPUT_GUARD in plan_strings
    for path in APP2_FILES:
        copied = _module_strings(path) & plan_strings
        assert not copied, (path.name, copied)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_e7_the_da_texts_are_word_for_word_the_record():
    record = _read(RECORD)
    da = [T.TX_APP_NOT_READY, T.TX_APP_PROFILE_NOT_SET, T.TX_APP_PROFILE_UPLOAD_PENDING, T.TX_APP_VOCAB_NOT_SET,
          T.TX_APP_INTERNAL, T.TX_APP_NO_PLAN, T.TX_APP_OUTPUT_ERROR, T.TX_APP_FIELD_SUMMARY, T.TX_APP_FE_DATE,
          T.TX_APP_FE_DEPARTURE, T.TX_APP_FE_DEADLINE, T.TX_APP_FE_FUEL_PRECISION, T.TX_APP_CLARIFY_INTRO,
          T.TX_APP_CLARIFY_INCOMPLETE, T.TX_APP_CLARIFY_CANCELLED, T.TX_APP_STALE, T.TX_APP_STALE_FIELDS,
          T.TX_APP_STEPS_RUNNING, T.TX_APP_STEPS, T.TX_APP_STEPS_DONE, T.TX_APP_CARD_DEPART,
          T.TX_APP_ROUND_ARRIVAL, T.TX_APP_SELF_CHECK, T.TX_APP_NO_SOURCE, T.TX_APP_SNAPSHOT_AT,
          T.TX_APP_REP_METHOD, T.TX_APP_ALT_NOTE, T.TX_APP_WEATHER_NONE, T.TX_APP_DEMO_BANNER,
          T.TX_APP_DEMO_CASE, T.TX_APP_DEMO_LOAD, T.TX_APP_DEMO_SCRIPT, T.TX_APP_DEMO_SNAPSHOT,
          T.TX_APP_DEMO_GPX, T.TX_APP_TITLE]
    for text in da:
        assert text in record, text
    for code, text in T.TX_APP_FE.items():
        if code == "turnaround_without_gpx":                     # written once for both codes
            assert f"`{code}`、`turnaround_invalid`：{text}" in record
        else:
            assert f"`{code}`：{text}" in record, code
    for code, text in T.TX_APP_STOP.items():
        assert f"`{code}`：{text}" in record, code
    for code in ("OPEN", "CLOSED", "UNKNOWN"):
        assert f"`{code}`「{T.TX_APP_STATION[code]}」" in record, code
    assert "`NOT_APPLICABLE` 改為「不適用」" in record and T.TX_APP_STATION["NOT_APPLICABLE"] == "不適用"
    for code, name in T.TX_APP_MISSING.items():
        assert f"`{code}`「{name}」" in record, code
    assert list(T.TX_APP_MISSING) == list(BE.COMPONENT_CODES)


def test_e7_the_c_and_g3_texts_are_word_for_word_their_sources():
    delta, table, design = _read(DELTA), _read(DECISION_TABLE), _read(UI_DESIGN)
    prototype = html.unescape(_read(PROTOTYPE))
    for text in (T.TX_U3, T.TX_U6_NO_GPX, T.TX_U6_CATEGORY_SHORT, T.TX_U6_ALL_ENOUGH, T.TX_U7, T.TX_U9):
        assert text in delta, text
    for text in (T.TX_U3, T.TX_U6_NO_GPX, T.TX_U6_CATEGORY_SHORT, T.TX_U6_ALL_ENOUGH, T.TX_U7):
        assert text in table, text
    assert f"「{T.TX_U9}」" in delta and f"「{T.TX_U9}」" in table
    for text in (T.TX_DEADLINE_UNSET_NOTE, T.TX_CLARIFY_BUTTON, T.TX_PLANNER_SUPPLEMENT, T.TX_NOT_VALID,
                 T.TX_NO_ROUTE, T.TX_WHAT_TO_DO, T.TX_PROFILE_TITLE, T.TX_VOCABULARY_TITLE):
        assert text in delta, text
    assert f"欄位標示為「{T.TX_DEADLINE_UNSET_LABEL}」" in delta
    assert "「路線引擎」「目標路線 GPX」「示範路線」" in delta and tuple(T.ROUTE_SOURCE_LABELS.values()) == (
        "路線引擎", "目標路線 GPX", "示範路線")
    for text, color in T.STATUS_LABELS.values():
        assert f"| {text} |" in design and f"| {color} |" in design, text
    for text, color in (T.LABEL_SIMULATED, T.LABEL_SNAPSHOT, T.LABEL_LIVE):
        assert f"| {text} |" in design and color in design
    assert all(name in design for name in T.TAB_NAMES)
    assert f"「{T.TX_APP_IDLE}」" in delta and T.TX_APP_INF_POINTER in prototype
    record = _read(RECORD)
    assert T.LABEL_FUEL in record and T.LABEL_GPX in record and "回覆並繼續規劃" in record


def test_e7_u6_replacement_touches_only_the_three_places():
    text = T.u6_category_short("中曲率（一般彎道）", 7, 30)
    assert text.startswith("中曲率（一般彎道）的路段還不夠（目前 7 段，需要 30 段）。")
    assert "UNKNOWN" in text and "〈類別〉" not in text and " N " not in text


FORBIDDEN_WORDING = ("P90", "百分位", "警特報", "Google Maps", "已驗證", "經過驗證", "只留在", "不寫入磁碟",
                     "只在記憶體", "這台電腦", "只在你的電腦", "LLM 的表現", "實驗結果顯示")


def test_e7_no_forbidden_wording_in_the_page_texts():
    # CL-CONF-8 (decision-20261203-issue85-qda §3): 「警特報」 only inside 「不是…警特報」 (as check_wording).
    for path in APP2_FILES:
        for text in _module_strings(path):
            for word in FORBIDDEN_WORDING:
                if word != "警特報":
                    assert word not in text, (path.name, word)
            assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text), (path.name, "警特報")
    assert "也不是實驗結果" in T.TX_APP_DEMO_BANNER                             # the negation only


# ================================================================ E-8: imports and forbidden names

STDLIB = set(sys.stdlib_module_names) - {"logging", "socket", "urllib", "http", "pickle", "subprocess",
                                          "shelve", "marshal", "tempfile", "shutil", "ftplib", "smtplib"}
APP_ALLOWED = {"streamlit", "moto_copilot.plan", "moto_copilot.planner.run", "moto_copilot.planner.form",
               "moto_copilot.planner.types", "moto_copilot.planner.profile"}


def _imports(path: Path):
    package = path.parent.name
    for node in ast.walk(ast.parse(_read(path))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, None
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                module = package + ("." + module if module else "")
            yield module, {a.name for a in node.names}


def _allowed(path: Path, module: str, names) -> bool:
    """DD-APP-3 with CL-APP-1 for the APP-2 files: no `moto_copilot.pace` (only backend.py may)."""
    top = module.split(".")[0]
    if module == "__future__" or top in STDLIB:
        return True
    if module in APP_ALLOWED or module.startswith("moto_copilot.plan."):
        return True
    if module == "mtc_app" or module.startswith("mtc_app."):
        return True
    if path.name == "demo.py" and (module == "mtc_demo" or module.startswith("mtc_demo.")):
        return True
    if path == APP_DIR / "main.py" and module == "moto_copilot.product.backend":
        # CL-CONF-11 (decision-20261204-issue86-qda §3): DD-CONF-1, DD-CONF-15 (1); only these two names.
        return names is not None and names <= {"ENTRY_ENV_FILE", "load_backend"}
    return False


def test_e8_dd_app3_the_imports_of_the_app2_files():
    seen = 0
    for path in APP2_FILES:
        for module, names in _imports(path):
            seen += 1
            assert _allowed(path, module, names), (path.name, module)
            assert not module.startswith("moto_copilot.pace"), (path.name, module)
            assert not module.startswith("moto_copilot.planner.llm"), (path.name, module)
            assert not module.startswith(("anthropic", "experiments", "ui0_", "moto_copilot.ingest",
                                          "moto_copilot.routing")), (path.name, module)
    assert seen > 20


def test_e8_cl_app1_only_backend_imports_pace_and_only_two_names():
    for path in sorted(MTC_APP_DIR.glob("*.py")) + ENTRIES:
        for module, names in _imports(path):
            if module == "moto_copilot.pace" or module.startswith("moto_copilot.pace."):
                assert path.name == "backend.py" and path.parent.name == "mtc_app", path
                assert names == {"timed_rows", "classify"}


def test_e8_the_import_check_catches_what_it_must():
    page = MTC_APP_DIR / "page.py"
    assert not _allowed(page, "moto_copilot.pace", {"timed_rows"})
    assert not _allowed(page, "mtc_demo.backend", {"DemoBackend"})
    assert not _allowed(APP_DIR / "main.py", "mtc_demo", None)
    assert not _allowed(page, "moto_copilot.planner.llm.steps", {"LlmPlanner"})
    assert not _allowed(page, "logging", None) and not _allowed(page, "pickle", None)
    assert not _allowed(page, "ui0_mock_app", None) and not _allowed(page, "anthropic", None)
    assert _allowed(APP_DIR / "demo.py", "mtc_demo.backend", {"DemoBackend"})


FORBIDDEN_NAMES = {"open", "write_text", "write_bytes", "print", "getenv", "environ", "putenv", "secrets",
                   "exception", "unsafe_allow_html", "dotenv", "logging", "success", "html", "components",
                   "SpendAuthorization", "AnthropicTransport", "ValhallaClient", "exec", "eval", "pickle",
                   "deepcopy", "today", "utcnow", "capture_locals", "excepthook", "TracebackException",
                   "format_exc", "print_exc"}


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


def test_e8_dd_app5_no_forbidden_name():
    for path in APP2_FILES:
        source = _read(path)
        found = set(_names(ast.parse(source))) & FORBIDDEN_NAMES
        assert not found, (path.name, found)
        for word in ("SpendAuthorization", "AnthropicTransport", "ValhallaClient", "st.secrets", "os.environ",
                     "unsafe_allow_html", "st.exception", "dotenv", "urllib", "httpx", "subprocess"):
            assert word not in source, (path.name, word)


def test_e8_r39_app2_1_the_only_clock_is_backend_now():
    for path in APP2_FILES:
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "now":
                assert isinstance(node.func.value, ast.Name) and node.func.value.id == "backend", path.name
            if isinstance(node, ast.Attribute) and node.attr in ("time", "monotonic", "perf_counter"):
                assert not (isinstance(node.value, ast.Name) and node.value.id == "time"), path.name


def test_e8_er2_no_input_type_is_built_in_an_except_block():
    built = {"DuskInput", "StationInputs", "RoadEventsInput", "Rule3Input", "RiderProfile", "PlaceVocabulary",
             "PaceInputs", "PlanForm", "PlanContext", "compose", "new_context"}
    handlers = 0
    for path in APP2_FILES:
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.ExceptHandler):
                handlers += 1
                assert node.name is None, path.name                              # the exception is not bound
                assert isinstance(node.type, ast.Name) and node.type.id == "Exception", path.name
                for inner in ast.walk(node):
                    if isinstance(inner, ast.Call):
                        func = inner.func
                        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                        assert name not in built, (path.name, name)
                assert [type(s).__name__ for s in node.body] in (["Assign"], ["Return"]), path.name
    assert handlers >= 5


def test_e8_ss4_outcomes_are_recognised_only_with_isinstance():
    for path in APP2_FILES:
        source = _read(path)
        for word in ("__name__", "type(outcome)", "__class__", "object.__setattr__", "delattr"):
            assert word not in source, (path.name, word)
        assert re.search(r"\brepr\(", source) is None, path.name
        assert re.search(r"^\s*del\s", source, re.MULTILINE) is None, path.name


def test_e8_the_new_files_use_lf():
    """The committed bytes are LF, whatever the checkout's line endings (TI-APP-EOL-1)."""
    from app_support import assert_committed_lf

    files = APP2_FILES + [ROOT / "tests" / "app_support.py", Path(__file__)]
    for path in files:
        assert_committed_lf(path)


def test_e8_the_entries_are_a_few_lines():
    for path in ENTRIES:
        body = ast.parse(_read(path)).body
        assert len([n for n in body if isinstance(n, ast.FunctionDef)]) == 1
        assert len(body) <= 8


# ================================================================ R-40-2 (CL-APP-6): the UI-0 scan and its checks

UI0_FILES = ["ui0_guard.py", "ui0_mock_app.py", "ui0_scenarios.py", "ui0_texts.py"]
SPEC_APP_FILES = ENTRIES + sorted(MTC_APP_DIR.glob("*.py")) + sorted((APP_DIR / "mtc_demo").glob("*.py"))
UI0_WORDING = ("P90", "百分位", "分位數", "這台電腦", "只留在", "本機", "Google Maps")


def test_r40_2_the_ui0_scan_is_exactly_the_four_skeleton_files():
    import test_ui0_skeleton as UI0
    assert [p.name for p in UI0.APP_SOURCES] == UI0_FILES
    assert all(p.parent == APP_DIR for p in UI0.APP_SOURCES)
    assert [p.name for p, _ in UI0.parsed_sources()] == UI0_FILES
    line = [l for l in _read(ROOT / "tests" / "test_ui0_skeleton.py").splitlines() if l.startswith("APP_SOURCES")]
    assert line == ['APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))']


def test_r40_2_the_spec_app_files_cover_every_non_skeleton_app_file():
    every = sorted(APP_DIR.rglob("*.py"))
    others = [p for p in every if not p.name.startswith("ui0_")]
    assert sorted(SPEC_APP_FILES) == others and len(others) >= 12


def test_r40_2_no_open_print_exec_or_eval_call():
    for path in SPEC_APP_FILES:
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"open", "print", "exec", "eval"}, (path.name, node.func.id)


def test_r40_2_no_st_success():
    for path in SPEC_APP_FILES:
        for node in ast.walk(ast.parse(_read(path))):
            if isinstance(node, ast.Attribute):
                assert node.attr not in {"success", "balloons", "chat_input"}, (path.name, node.attr)


def test_r40_2_no_forbidden_wording():
    # CL-CONF-8 (decision-20261203-issue85-qda §3): 「警特報」 only inside 「不是…警特報」 (as check_wording).
    for path in SPEC_APP_FILES:
        for text in _module_strings(path):
            for word in UI0_WORDING + FORBIDDEN_WORDING:
                if word != "警特報":
                    assert word not in text, (path.name, word)
            assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text), (path.name, "警特報")
            if "警特報" in text:
                assert "不是氣象署的警特報" in text, path.name


def test_r40_2_the_checks_catch_what_they_must():
    bad = ast.parse("import streamlit as st\nopen('x')\nst.success('y')\nprint(1)\n")
    calls = [n.func.id for n in ast.walk(bad) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    assert {"open", "print"} <= set(calls)
    assert "success" in {n.attr for n in ast.walk(bad) if isinstance(n, ast.Attribute)}
    assert any(w in "保守估計是 P90" for w in UI0_WORDING)


# ================================================================ E-9: what an import loads (C-8)

E9_SCRIPT = r"""
import sys
sys.path[:0] = [{src!r}, {app!r}]
import importlib
for name in {modules!r}:
    importlib.import_module(name)
loaded = sorted(sys.modules)
bad = [m for m in loaded if any(m == f or m.startswith(f + ".") for f in {forbidden!r})
       or m.startswith("ui0_") or m.startswith("experiments")]
print("BAD", bad)
print("HAS_PAGE", "mtc_app.page" in sys.modules)
"""
E9_FORBIDDEN_APP = ["anthropic", "moto_copilot.planner.llm", "mtc_demo", "ui0_mock_app", "ui0_scenarios",
                    "ui0_texts", "ui0_guard", "experiments"]


def _entry_imports(path: Path) -> list[str]:
    found = []
    for node in ast.parse(_read(path)).body:
        if isinstance(node, ast.ImportFrom) and node.module != "__future__":
            found.append(node.module)
            found.extend(f"{node.module}.{a.name}" for a in node.names
                         if (APP_DIR / node.module.replace(".", "/") / f"{a.name}.py").exists())
        elif isinstance(node, ast.Import):
            found.extend(a.name for a in node.names)
    return found


def _loaded_after(modules, forbidden):
    script = E9_SCRIPT.format(src=str(SRC_DIR), app=str(APP_DIR), modules=list(modules), forbidden=list(forbidden))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout


def test_e9_importing_mtc_app_page_and_the_main_entry_loads_no_llm_no_demo_no_skeleton():
    modules = ["mtc_app.page"] + _entry_imports(APP_DIR / "main.py")
    assert "mtc_app.page" in modules and "mtc_app.backend" in modules
    out = _loaded_after(modules, E9_FORBIDDEN_APP)
    assert "BAD []" in out and "HAS_PAGE True" in out


def test_e9_importing_the_demo_entry_loads_no_anthropic_no_skeleton_and_no_experiments():
    modules = _entry_imports(APP_DIR / "demo.py")
    assert "mtc_demo.backend" in modules and "mtc_app.page" in modules
    out = _loaded_after(modules, ["anthropic", "experiments"])
    assert "BAD []" in out


def test_e9_the_check_catches_what_it_must():
    out = _loaded_after(["mtc_app.page", "mtc_demo.backend"], E9_FORBIDDEN_APP)
    assert "BAD []" not in out and "mtc_demo" in out
