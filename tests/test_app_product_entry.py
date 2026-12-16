"""CONF-5 (SPEC-CONF v1 section 6.5): the page with the formal entry's `ConfiguredBackend`
(DD-CONF-8, DD-CONF-9, DD-CONF-14, DD-CONF-15, DD-CONF-18; R-42-CONF-1, TI-APP-ERR-2, CL-APP-13, E-9).

Headless Streamlit AppTest (no server). The page is `mtc_app.page.render` with the backend that
`moto_copilot.product.backend.load_backend` makes from a synthetic configuration, either through
`STUB` of tests/app_support.py or through `app/main.py --config <path>` itself (DD-CONF-15 (1),
CL-CONF-11; `sys.argv` set by the test). Every run of `app/main.py --config` has
`moto_copilot.product.backend.ENTRY_ENV_FILE` replaced by a `.env` under `tmp_path` with the fake key
(and the fake key set in the environment), and `load_backend` replaced by a recording wrapper that
only adds the scripted `client_factory` and the synthetic clock: the repository's own `.env` is never
opened here. `st.cache_resource` is cleared before and after each test.

Everything is synthetic (section 6.0, CL-CONF-3): the CONF-1/CONF-3 world of
tests/product_synthetic.py and tests/test_product_route_tools.py under each test's `tmp_path`
(invented positions next to 10 deg N, 20 deg E, invented 2030 times, `合成...` names, a one-way route
stored once by the synthetic engine double, and a round trip stored the same way here), a `.env` under
`tmp_path` with the fake key `sk-test-not-a-key`, and target route GPX bytes generated here. The
Planner's replies come from an injected fake client of `AnthropicTransport` (`client_factory`) that
answers by step with scripted texts: they show what the program does with those replies, not the
language model's behaviour, and nothing here is a result on real files, of E1 Lite or of E2. The
network guard and the `anthropic.Anthropic` counter of tests/app_support.py are on for every test.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, time
from pathlib import Path

import pytest

import product_synthetic as P
import test_integration_pln as integ
import test_product_route_tools as RTT
import test_routing_engine as eng
from app_support import (
    APP_DIR,
    ROOT,
    SRC_DIR,
    STUB,
    apptest_socketpair,
    no_network_no_llm,
    page_strings,
    stub_test,
    walk,
)
from moto_copilot.planner import run as RUN
from moto_copilot.planner.llm import budget, explain_kb, prompts
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem
from moto_copilot.product import backend as B
from moto_copilot.product.keys import API_KEY_NAME
from moto_copilot.routing import AdoptedRoute, EngineRouteRequest, SnapshotStore

import mtc_app.backend as BE
import mtc_app.form as F
import mtc_app.page as PG
import mtc_app.results as R
import mtc_app.session as S
import mtc_app.texts as T

assert no_network_no_llm and apptest_socketpair  # the fixtures are used by `guard` below

KEY = API_KEY_NAME
SECRET = "SECRET-CONF5 合成私人資料夾"
TEXT_ONE_WAY = "從合成地標甲到合成地標乙，單程，整趟不休息。"
TEXT_ROUND = "從合成地標甲到合成地標乙，來回，整趟不休息。"
TEXT_ROAD = "從合成地標甲到合成公路，由合成北口進入，單程，整趟不休息。"
CHANGED_APP_FILES = [APP_DIR / "mtc_app" / name for name in ("backend.py", "form.py", "page.py", "results.py",
                                                             "session.py", "texts.py")]
CHANGED_APP_FILES += [APP_DIR / "mtc_demo" / "backend.py", APP_DIR / "main.py"]


@pytest.fixture(autouse=True)
def guard(apptest_socketpair, monkeypatch):
    """E-4 (network guard and the client counter) for every test; no key or endpoint value of the
    developer's environment; an empty STUB before and after."""
    for name in (KEY, "ANTHROPIC_BASE_URL"):
        monkeypatch.setenv(name, "unset-by-the-test")
        monkeypatch.delenv(name)
    STUB.clear()
    yield apptest_socketpair
    STUB.clear()
    assert apptest_socketpair == []


@pytest.fixture(autouse=True)
def snapshot_fixed_formal_entry(monkeypatch):
    """CONF-5 的測試是 DD-CONF-9 False 分支的證據；True 分支在 tests/test_product_live_routing.py（CL-CONF-16）。"""
    monkeypatch.setattr(B.ConfiguredBackend, "live_routing", False)


# ================================================================ the synthetic world and the fake client

def store_round_trip(store: SnapshotStore) -> AdoptedRoute:
    """The synthetic engine reply of the round trip 甲 -> 乙 -> 甲, adopted and stored once."""
    out = RTT.line(RTT.START, RTT.END)
    back = list(reversed(out))
    a = {"ref_id": P.PLACE_A, **RTT.START}
    b = {"ref_id": P.PLACE_B, **RTT.END}
    positions = {"outbound": [dict(a, role="origin"), dict(b, role="destination")],
                 "return": [dict(b, role="destination"), dict(a, role="origin")]}
    engine = eng.FakeEngine(routes=[eng.reply(eng.route_body(out, names=("合成公路", "合成支線"))),
                                    eng.reply(eng.route_body(back, names=("合成支線", "合成公路")))],
                            traces=[eng.reply(eng.trace_body(out, names=("合成公路",))),
                                    eng.reply(eng.trace_body(back, names=("合成公路",)))])
    request = EngineRouteRequest(trip_type="round_trip", origin=RTT.place(P.PLACE_A),
                                 destination=RTT.place(P.PLACE_B), via=[],
                                 definitions={P.PLACE_A: dict(RTT.START), P.PLACE_B: dict(RTT.END)},
                                 positions=positions)
    got = eng.plan(engine, store, request, now=RTT.STORED_AT)
    assert isinstance(got, AdoptedRoute)
    return got


class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class _Obj:
    def __init__(self, **fields) -> None:
        self.__dict__.update(fields)


class FakeClient:
    """The injected client: UNDERSTAND gets the next scripted reply, EXPLAIN a short text and REPLAN
    no change; every request is recorded."""

    def __init__(self, log: list, understand: list) -> None:
        self.log, self.understand = log, understand
        self.base_url = _URL()
        self.messages = self

    def create(self, **kwargs):
        self.log.append(kwargs)
        system = kwargs["system"]
        if system == prompts.UNDERSTAND_SYSTEM:
            reply = self.understand.pop(0)
        elif system == prompts.EXPLAIN_SYSTEM:
            reply = integ.explain_reply("計畫狀態：CONDITIONAL。")
        elif system == explain_kb.EXPLAIN_KB_SYSTEM:
            reply = json.dumps({"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": []}, ensure_ascii=False)
        else:
            reply = json.dumps({"changes": []})
        usage = _Obj(input_tokens=1000, output_tokens=100, cache_creation_input_tokens=None,
                     cache_read_input_tokens=None)
        return _Obj(model=budget.MODEL, stop_reason="end_turn", content=[_Obj(type="text", text=reply)], usage=usage)


def understand(trip_type: str = "one_way", **changes) -> str:
    values = {"trip_type": trip_type, "origin": {"ref_id": P.PLACE_A},
              "destination": {"ref_id": P.PLACE_B, "entry_ref_id": None}, "via": [], "break_requests": [],
              "rest_policy": "none"}
    values.update(changes)
    return integ.understand_reply(**values)


class Entry:
    """One world, its backend (made by `load_backend` with a `.env` under `tmp_path`) and the fake
    client's log."""

    def __init__(self, tmp_path: Path, tmp_path_factory, *, replies=(), road_events=None, key=True,
                 config: bytes | None = None):
        self.world = RTT.World(tmp_path / "conf", P.store_template(tmp_path_factory))
        store_round_trip(self.world.store)
        self.world.set(scenario=None if road_events is None else road_events)
        self.world.files.write_config(planner={"cap_usd": 3.0, "reference": P.REFERENCE})
        if config is not None:
            self.world.files.config_path.write_bytes(config)
        self.env = tmp_path / "synthetic.env"
        self.env.write_text(f"{KEY}={P.FAKE_KEY}\n" if key else "SYN_CONF5_OTHER=1\n", encoding="utf-8")
        self.log: list = []
        self.understand = list(replies)
        self.factory_calls: list = []

        def factory(**options):
            self.factory_calls.append(options)
            return FakeClient(self.log, self.understand)

        self.factory = factory
        self.backend = B.load_backend(self.world.files.config_path, env_file=self.env, client_factory=factory,
                                      clock=lambda: P.NOW)

    def page(self):
        STUB["backend"] = self.backend
        at = stub_test().run()
        assert not at.exception
        return at

    def user_texts(self) -> list[str]:
        return [request["messages"][0]["content"] for request in self.log]


@pytest.fixture
def entry_of(tmp_path, tmp_path_factory):
    def make(**kwargs) -> Entry:
        return Entry(tmp_path, tmp_path_factory, **kwargs)
    return make


LOAD_BACKEND = B.load_backend           # the real one, before any test replaces it


@pytest.fixture
def via_main(monkeypatch):
    """`app/main.py` with `sys.argv` = `argv` (section 6.2 of decision-20261204-issue86-qda, H-1):
    `ENTRY_ENV_FILE` is the world's `.env` under `tmp_path`, the fake key is set in the environment,
    and `load_backend` is a wrapper that records its arguments and the backend it returns and adds
    only the scripted `client_factory` and the synthetic clock. `st.cache_resource` is cleared before
    and after."""
    import streamlit as st

    from app_support import app_test

    st.cache_resource.clear()
    seen: list[dict] = []

    def run(entry, argv):
        if entry is not None:
            monkeypatch.setattr(B, "ENTRY_ENV_FILE", entry.env)
            monkeypatch.setenv(KEY, P.FAKE_KEY)

            def load_backend(config_path, *, env_file=None, client_factory=None, clock=None):
                backend = LOAD_BACKEND(config_path, env_file=env_file, client_factory=entry.factory,
                                       clock=lambda: P.NOW)
                seen.append({"config": config_path, "env_file": env_file, "backend": backend})
                return backend

            monkeypatch.setattr(B, "load_backend", load_backend)
        monkeypatch.setattr(sys, "argv", list(argv))
        at = app_test("main.py").run()
        assert not at.exception
        return at

    yield run, seen
    st.cache_resource.clear()


def config_argv(entry) -> list[str]:
    return ["main.py", "--config", str(entry.world.files.config_path)]


@pytest.fixture
def calls(monkeypatch):
    """`run.start_plan` and `run.continue_plan` with their arguments."""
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


# ================================================================ AppTest helpers

def nodes(at) -> list:
    return list(walk(at._tree))


def kind(node) -> str:
    return type(node).__name__


def value(node):
    try:
        found = node.value
    except Exception:  # noqa: BLE001 - a node without a value
        return None
    return found if isinstance(found, str) else None


def texts_of(at, kind_name: str) -> list[str]:
    return [value(n) for n in nodes(at) if kind(n) == kind_name]


def session_values(at) -> dict:
    """Every session value, the widget states included (as tests/test_app_profile_upload.py does)."""
    state = {str(k): v for k, v in at.session_state.items()}
    inner = at.session_state._state._state
    for name in ("_old_state", "_new_session_state"):
        state.update({f"{name}:{k}": v for k, v in getattr(inner, name).items()})
    assert state
    return state


def get(at, key):
    try:
        return at.session_state[key]
    except KeyError:
        return None


def fill(at, text: str = TEXT_ONE_WAY, *, fuel=80.0, gpx: str | None = None):
    at.text_area(key=F.K_TEXT).input(text)
    at.date_input(key=F.K_DATE).set_value(P.PLAN_DATE)
    at.time_input(key=F.K_EARLIEST).set_value(time(6, 0))
    at.time_input(key=F.K_DEADLINE).set_value(time(17, 0))
    at.number_input(key=F.K_FUEL).set_value(fuel)
    if gpx is not None:
        at.text_input(key=F.K_GPX).input(gpx)
    at.run()
    assert not at.exception
    return at


def plan(at):
    at.button(key=F.K_PLAN).click().run()
    assert not at.exception
    return at


def result_of(at) -> dict:
    outcome = get(at, S.OUTCOME)
    assert isinstance(outcome, RUN.PlanOutcome), type(outcome)
    return outcome.result


def recommended(result: dict) -> dict:
    found = [c for c in result["candidates"] if c["plan_id"] == result["recommended_plan_id"]]
    assert len(found) == 1
    return found[0]


def table_cells(container) -> list[str]:
    """Every cell of every `st.table` under the container."""
    found = []
    for node in walk(container):
        if kind(node) == "Table":
            found += [str(cell) for cell in node.value.to_numpy().ravel()]
    return found


def route_area_strings(at) -> list[str]:
    """Every string before the first tab (the route block and the route error are there)."""
    found = nodes(at)
    end = [i for i, n in enumerate(found) if kind(n) == "Tab"][0]
    return [value(n) for n in found[:end] if value(n) is not None]


def check_wording(text: str) -> None:
    """DD-CONF-19 and CL-CONF-8 on one string of the page."""
    for word in ("P90", "百分位", "分位數", "Google Maps", "只留在", "這台電腦", "已驗證"):
        assert word not in text, word
    assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text)


# ================================================================ AC(3), AC(2): end to end

def test_ac3_a_one_way_and_a_round_trip_plan_end_to_end(entry_of, calls, capsys):
    entry = entry_of(replies=[understand("one_way"), understand("round_trip")])
    assert entry.backend.readiness() == ()
    two_plans(entry, entry.page(), entry.backend, calls, capsys)


def test_ac3_ac2_ac1_through_main_config(entry_of, calls, capsys, via_main):
    """Section 6.2 (CL-CONF-11): the same two plans through `app/main.py --config <path>`; one
    backend for the process (`st.cache_resource`), so one Planner for both plans (AC(2)); the key
    file is the replaced `ENTRY_ENV_FILE` (H-1)."""
    run, seen = via_main
    entry = entry_of(replies=[understand("one_way"), understand("round_trip")])
    at = run(entry, config_argv(entry))
    assert len(seen) == 1
    backend = seen[0]["backend"]
    assert seen[0]["config"] == str(entry.world.files.config_path) and seen[0]["env_file"] == entry.env
    assert type(backend) is B.ConfiguredBackend and backend.readiness() == ()
    two_plans(entry, at, backend, calls, capsys)
    assert len(seen) == 1                                                  # no second backend


def two_plans(entry, at, backend, calls, capsys) -> None:
    """AC(3), AC(2), AC(1): a one-way and a round trip plan on the page `at` with `backend`."""
    at = fill(at)
    assert texts_of(at, "Caption").count(T.TX_CONF_SNAPSHOT_ONLY) == 1
    plan(at)
    first = result_of(at)
    at.text_area(key=F.K_TEXT).input(TEXT_ROUND).run()
    plan(at)
    second = result_of(at)
    assert [r["route"]["trip_type"] for r in (first, second)] == ["one_way", "round_trip"]
    for result in (first, second):
        assert result["result_kind"] == "plan" and result["route"]["route_source"] == "routing"
        assert result["adopted_conditions"]["data_mode"] == "snapshot"
        candidate = recommended(result)
        assert candidate["plan_status"] == "CONDITIONAL"
        rules = {r["rule_id"]: r["result"] for r in candidate["rule_results"]}
        assert sorted(rules) == [1, 2, 3, 4] and rules[4] == "UNKNOWN"
        assert all(rules[n] in ("PASS", "FAIL", "UNKNOWN") for n in (1, 2, 3))
        weather = candidate["weather"]
        assert weather and all(w["pop_pct"] == 10 and w["pop_class"] == "LOW" for w in weather)
        assert rules[3] == "PASS"                                        # rule 3 agrees with the table
    # the page of the second plan: the route block, the weather table and the rule results
    route = route_area_strings(at)
    assert ":blue-badge[資料快照]" in route and T.TX_CONF_OSM in route
    trip = [n for n in walk(at.tabs[0])]
    frames = [n for n in trip if kind(n) == "Dataframe"]
    assert len(frames) == 2                                              # the two groups of DD-CONF-12
    shown = "\n".join(str(f.value) for f in frames)
    assert T.TX_WX_CLASSES["LOW"] in shown and T.TX_WX_UNKNOWN not in shown
    assert T.TX_CONF_HORIZON in [value(n) for n in trip]
    validation = "\n".join(page_strings(at).splitlines())
    assert T.RULE_NAMES[4] in validation
    # AC(2): one Planner for both plans; the usage is the ledger's
    (form1, ctx1), (form2, ctx2) = calls["start_plan"]
    assert ctx1.planner is ctx2.planner is backend.new_context(request_id="X", now=P.NOW).planner
    assert ctx1.planner._transport._ledger is budget.ledger_for(backend._authorization)
    assert backend.usage() == budget.ledger_for(backend._authorization).totals()
    assert backend.usage().calls == len(entry.log) >= 4
    assert entry.factory_calls == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]
    # LM-6: every user_text the client got passes planner.llm.privacy
    for text in entry.user_texts():
        assert not serialized_problem(text) and not outgoing_problem(json.loads(text))
    systems = [request["system"] for request in entry.log]
    assert set(systems) <= {prompts.UNDERSTAND_SYSTEM, prompts.REPLAN_SYSTEM, explain_kb.EXPLAIN_KB_SYSTEM}
    assert systems.count(prompts.UNDERSTAND_SYSTEM) == 2 and systems.count(explain_kb.EXPLAIN_KB_SYSTEM) >= 2
    assert all(r["explanation"] is not None for r in (first, second))
    # AC(1): the fake key is nowhere on the page, in the session state or in the output
    everything = page_strings(at)
    assert P.FAKE_KEY not in everything
    for key, stored in session_values(at).items():
        assert P.FAKE_KEY not in repr(stored) and P.FAKE_KEY not in str(stored), key
    out, err = capsys.readouterr()
    assert P.FAKE_KEY not in out + err
    for text in everything.splitlines():
        check_wording(text)


# ================================================================ AC(4)

def test_ac4_a_broken_configuration_lists_every_component_with_knowledge(entry_of, calls):
    entry = entry_of(config=b"{")
    at = plan(fill(entry.page()))
    names = [BE.COMPONENTS[i][1] for i in range(7)] + [T.TX_CONF_MISSING["knowledge"]]
    expected = T.TX_APP_NOT_READY.format(items=T.TX_APP_MISSING_SEPARATOR.join(names))
    assert [value(n) for n in walk(at.tabs[0]) if kind(n) == "Warning"] == [expected]
    assert get(at, S.OUTCOME).items == B.COMPONENT_CODES and calls["start_plan"] == []
    assert T.TX_CONF_MISSING["knowledge"] == "說明用的知識庫"


def test_ac4_only_knowledge_missing_is_named_with_its_text(entry_of, calls):
    entry = entry_of()
    entry.world.files.write("knowledge", b"{")
    entry.backend = B.load_backend(entry.world.files.config_path, env_file=entry.env, clock=lambda: P.NOW)
    assert entry.backend.readiness() == ("knowledge",)
    at = plan(fill(entry.page()))
    expected = T.TX_APP_NOT_READY.format(items="說明用的知識庫")
    assert [value(n) for n in walk(at.tabs[1]) if kind(n) == "Warning"] == [expected]
    assert calls["start_plan"] == []


@pytest.mark.parametrize("argv", [["main.py"], ["main.py", "--other", "x"], ["main.py", "--configx", "y"]])
def test_ac4_main_without_config_is_v1(calls, via_main, argv):
    """Section 6.2 AC(4): without `--config`, `app/main.py` is v1 (TX-APP-NOT-READY, no `start_plan`,
    no `load_backend`); other arguments are ignored and `--config` is not abbreviated."""
    run, seen = via_main
    at = plan(fill(run(None, argv)))
    v1 = BE.ProductBackend().readiness()
    assert get(at, S.OUTCOME).items == v1 and len(v1) == 7
    names = [dict(BE.COMPONENTS)[code] for code in v1]
    expected = T.TX_APP_NOT_READY.format(items=T.TX_APP_MISSING_SEPARATOR.join(names))
    assert [value(n) for n in walk(at.tabs[0]) if kind(n) == "Warning"] == [expected]
    assert calls["start_plan"] == [] and seen == []
    assert not at.toggle(key=F.K_SNAPSHOT).proto.disabled                   # v1 keeps FI-1


# ================================================================ D-95 (W-DEFAULT-TEXT): `--default-text`

DEFAULT_TEXT = "從合成地標甲出發，騎到合成地標乙，再原路回到合成地標甲。"


def test_d95_main_without_default_text_starts_with_an_empty_trip_description(via_main):
    run, seen = via_main
    at = run(None, ["main.py"])
    assert at.text_area(key=F.K_TEXT).value == "" and seen == []


@pytest.mark.parametrize("with_config", [False, True])
def test_d95_default_text_fills_the_trip_description_on_the_first_load(entry_of, calls, via_main, with_config):
    run, seen = via_main
    entry = entry_of() if with_config else None
    argv = (config_argv(entry) if with_config else ["main.py"]) + ["--default-text", DEFAULT_TEXT]
    at = run(entry, argv)
    assert at.text_area(key=F.K_TEXT).value == DEFAULT_TEXT
    assert len(seen) == (1 if with_config else 0) and calls["start_plan"] == []
    for key in (F.K_EARLIEST, F.K_DEADLINE, F.K_FUEL, F.K_TRIP):                 # no other field is filled
        assert get(at, key) is None, key
    assert at.text_input(key=F.K_GPX).value == ""


def test_d95_default_text_never_replaces_what_the_rider_typed(via_main):
    run, _ = via_main
    at = run(None, ["main.py", "--default-text", DEFAULT_TEXT])
    at.text_area(key=F.K_TEXT).input("騎士自己寫的合成行程。").run()
    assert not at.exception and at.text_area(key=F.K_TEXT).value == "騎士自己寫的合成行程。"
    at.text_area(key=F.K_TEXT).input("").run()                                   # cleared stays cleared
    at.run()
    assert not at.exception and at.text_area(key=F.K_TEXT).value == ""


def test_d95_default_text_does_not_overwrite_a_value_already_in_the_session(monkeypatch):
    from app_support import app_test

    monkeypatch.setattr(sys, "argv", ["main.py", "--default-text", DEFAULT_TEXT])
    at = app_test("main.py")
    at.session_state[F.K_TEXT] = "已經在 session 裡的合成文字。"
    at.run()
    assert not at.exception and at.text_area(key=F.K_TEXT).value == "已經在 session 裡的合成文字。"


def test_d95_default_text_is_not_abbreviated(via_main):
    run, _ = via_main
    at = run(None, ["main.py", "--default", DEFAULT_TEXT])
    assert at.text_area(key=F.K_TEXT).value == ""


# ================================================================ D-96 (W-DEFAULT-FIELDS): the other `--default-*`

FIELD_KEYS = (F.K_TEXT, F.K_DATE, F.K_EARLIEST, F.K_DEADLINE, F.K_FUEL, F.K_TRIP, F.K_SNAPSHOT)
ALL_DEFAULTS = ["--default-text", DEFAULT_TEXT, "--default-date", "2026-12-16", "--default-earliest", "08:00",
                "--default-deadline", "17:00", "--default-fuel", "100", "--default-trip-type", "來回",
                "--default-snapshot", "on"]


def field_values(at) -> dict:
    return {F.K_TEXT: at.text_area(key=F.K_TEXT).value, F.K_DATE: at.date_input(key=F.K_DATE).value,
            F.K_EARLIEST: at.time_input(key=F.K_EARLIEST).value, F.K_DEADLINE: at.time_input(key=F.K_DEADLINE).value,
            F.K_FUEL: at.number_input(key=F.K_FUEL).value, F.K_TRIP: at.radio(key=F.K_TRIP).value,
            F.K_SNAPSHOT: at.toggle(key=F.K_SNAPSHOT).value, F.K_GPX: at.text_input(key=F.K_GPX).value}


def nothing_planned(at, calls) -> None:
    assert calls["start_plan"] == [] and calls["continue_plan"] == []
    for key in (S.OUTCOME, S.SUBMITTED, S.PENDING):
        assert get(at, key) is None, key
    assert texts_of(at, "Error") == []


def test_d96_the_trip_type_options_are_the_page_labels():
    assert F.TRIP_OPTIONS == ("單向", "來回")


@pytest.mark.parametrize("with_config", [False, True])
def test_d96_default_fields_fill_every_field_on_the_first_load(entry_of, calls, via_main, with_config):
    run, seen = via_main
    entry = entry_of() if with_config else None
    at = run(entry, (config_argv(entry) if with_config else ["main.py"]) + ALL_DEFAULTS)
    got = field_values(at)
    assert got == {F.K_TEXT: DEFAULT_TEXT, F.K_DATE: date(2026, 12, 16), F.K_EARLIEST: time(8, 0),
                   F.K_DEADLINE: time(17, 0), F.K_FUEL: 100.0, F.K_TRIP: "來回", F.K_SNAPSHOT: True, F.K_GPX: ""}
    assert type(got[F.K_FUEL]) is float and F.fuel_is_valid(got[F.K_FUEL])
    assert at.time_input(key=F.K_DEADLINE).label == F.deadline_label("round_trip")
    assert at.toggle(key=F.K_SNAPSHOT).proto.disabled is with_config             # DD-CONF-9 when configured
    assert len(seen) == (1 if with_config else 0)
    nothing_planned(at, calls)
    current = F.FieldValues(free_text=DEFAULT_TEXT, plan_date=date(2026, 12, 16), earliest=time(8, 0),
                            deadline=time(17, 0), fuel=100.0, trip_type="round_trip", gpx="", snapshot=True)
    assert not F.app_errors(current)                                             # FI-2, FI-4 accept them


def test_d96_snapshot_off_is_set_unless_the_backend_fixes_the_switch(entry_of, calls, via_main):
    run, _ = via_main
    at = run(None, ["main.py", "--default-snapshot", "ON"])
    assert at.toggle(key=F.K_SNAPSHOT).value is True
    at = run(None, ["main.py", "--default-snapshot", "off"])
    assert at.toggle(key=F.K_SNAPSHOT).value is False
    entry = entry_of()
    at = run(entry, config_argv(entry) + ["--default-snapshot", "off"])       # fixed on: not set
    toggle = at.toggle(key=F.K_SNAPSHOT)
    assert toggle.value is True and toggle.proto.disabled is True
    nothing_planned(at, calls)


def test_d96_without_the_arguments_the_fields_start_as_before(via_main):
    run, _ = via_main
    got = field_values(run(None, ["main.py"]))
    assert got[F.K_TEXT] == "" and got[F.K_GPX] == "" and got[F.K_SNAPSHOT] is False
    for key in (F.K_EARLIEST, F.K_DEADLINE, F.K_FUEL, F.K_TRIP):
        assert got[key] is None, key


@pytest.mark.parametrize("bad", [
    {"date": "2026/12/16", "earliest": "8點", "deadline": "25:00", "fuel": "abc", "trip-type": "round_trip",
     "snapshot": "yes"},
    {"date": "2026-02-30", "earliest": "08:00:00", "deadline": "17:60", "fuel": "100.5", "trip-type": "來回 ",
     "snapshot": ""},
    {"date": "20261216", "earliest": "0800", "deadline": "", "fuel": "12.34", "trip-type": "", "snapshot": "1"},
    {"date": "２０２６-１２-１６", "earliest": "24:00", "deadline": "17:00 ", "fuel": "nan", "trip-type": "單",
     "snapshot": "true"},
    {"date": "2026-12-16T08:00", "earliest": "8:0", "deadline": "x", "fuel": "-1", "trip-type": "one_way",
     "snapshot": "o"},
])
def test_d96_a_value_in_another_form_is_ignored_without_an_error(calls, via_main, bad):
    run, _ = via_main
    before = field_values(run(None, ["main.py"]))
    argv = ["main.py"]
    for name, text in bad.items():
        argv += ["--default-" + name, text]
    at = run(None, argv)
    assert field_values(at) == before
    nothing_planned(at, calls)


def test_d96_defaults_do_not_overwrite_values_already_in_the_session(monkeypatch):
    from app_support import app_test

    monkeypatch.setattr(sys, "argv", ["main.py"] + ALL_DEFAULTS)
    at = app_test("main.py")
    kept = {F.K_TEXT: "已經在 session 裡的合成文字。", F.K_DATE: date(2030, 1, 2), F.K_EARLIEST: time(6, 15),
            F.K_DEADLINE: time(18, 45), F.K_FUEL: 55.5, F.K_TRIP: "單向", F.K_SNAPSHOT: False}
    for key, stored in kept.items():
        at.session_state[key] = stored
    at.run()
    assert not at.exception
    got = field_values(at)
    assert {key: got[key] for key in kept} == kept


def test_d96_defaults_never_replace_what_the_rider_changed(via_main):
    run, _ = via_main
    at = run(None, ["main.py"] + ALL_DEFAULTS)
    at.time_input(key=F.K_EARLIEST).set_value(time(9, 30))
    at.number_input(key=F.K_FUEL).set_value(None)                                # cleared stays cleared
    at.radio(key=F.K_TRIP).set_value("單向")
    at.toggle(key=F.K_SNAPSHOT).set_value(False)
    at.run()
    at.run()
    assert not at.exception
    got = field_values(at)
    assert (got[F.K_EARLIEST], got[F.K_FUEL], got[F.K_TRIP], got[F.K_SNAPSHOT]) == (time(9, 30), None, "單向", False)
    assert got[F.K_DEADLINE] == time(17, 0)


def test_d96_no_session_state_default_value_warning(calls, via_main, monkeypatch):
    """Streamlit 1.67.0 logs "created with a default value but also had its value set via the Session
    State API" when a widget's `default_value` is not None while its key was set through the Session
    State API (`policies.check_session_state_rules`). Every prefilled field gets None there."""
    from streamlit.elements.lib import policies

    seen: dict = {}
    original = policies.check_session_state_rules

    def record(default_value, key, writes_allowed=True):
        seen.setdefault(key, []).append(default_value)
        return original(default_value=default_value, key=key, writes_allowed=writes_allowed)

    monkeypatch.setattr(policies, "check_session_state_rules", record)
    run, _ = via_main
    at = run(None, ["main.py"] + ALL_DEFAULTS)
    for key in FIELD_KEYS:
        assert seen.get(key) and all(found is None for found in seen[key]), key
    assert "Session State API" not in page_strings(at)
    nothing_planned(at, calls)


def test_d96_the_new_arguments_are_not_abbreviated(via_main):
    run, _ = via_main
    at = run(None, ["main.py", "--default-fu", "80", "--default-trip", "來回", "--default-snap", "on"])
    got = field_values(at)
    assert got[F.K_FUEL] is None and got[F.K_TRIP] is None and got[F.K_SNAPSHOT] is False


def test_ac4_main_with_a_broken_configuration_lists_all_eight(entry_of, calls, via_main):
    run, seen = via_main
    entry = entry_of(config=b"{")
    at = plan(fill(run(entry, config_argv(entry))))
    names = [BE.COMPONENTS[i][1] for i in range(7)] + [T.TX_CONF_MISSING["knowledge"]]
    expected = T.TX_APP_NOT_READY.format(items=T.TX_APP_MISSING_SEPARATOR.join(names))
    assert [value(n) for n in walk(at.tabs[0]) if kind(n) == "Warning"] == [expected]
    assert get(at, S.OUTCOME).items == B.COMPONENT_CODES and calls["start_plan"] == []
    assert len(seen) == 1 and seen[0]["env_file"] == entry.env
    assert str(entry.world.files.config_path) not in page_strings(at)        # DD-CONF-2: no path shown


# ================================================================ AC(5): the target route GPX by path

def gpx_file(tmp_path: Path) -> tuple[Path, bytes]:
    data = eng.gpx(RTT.line(RTT.START, RTT.END))
    folder = tmp_path / "合成私人資料夾"
    folder.mkdir()
    path = folder / "合成目標路線.gpx"
    path.write_bytes(data)
    return path, data


def fi6_own_state(key: str) -> bool:
    """CL-CONF-12: the FI-6 element's own state only: its user key `K_GPX` and the widget id Streamlit
    keeps for the same element (`$$ID-<hash>-K_GPX`), in the session state or its inner states."""
    name = key.split(":", 1)[1] if key.startswith(("_old_state:", "_new_session_state:")) else key
    return name == F.K_GPX or re.fullmatch(r"\$\$ID-[0-9a-f]+-" + re.escape(F.K_GPX), name) is not None


def test_cl_conf_12_the_exclusion_is_only_the_fi6_element():
    assert fi6_own_state(F.K_GPX) and fi6_own_state(f"_old_state:{F.K_GPX}")
    assert fi6_own_state(f"_new_session_state:$$ID-0123abcd-{F.K_GPX}")
    for other in (F.K_GPX + "_copy", "copy_" + F.K_GPX, f"_old_state:{F.K_GPX}x", S.SUBMITTED, F.K_TEXT,
                  f"$$ID-0123abcd-{F.K_GPX}_copy"):
        assert not fi6_own_state(other), other


@pytest.mark.parametrize("through", ["stub", "main"])
def test_ac5_a_target_gpx_path_reaches_the_plan_as_its_sha256_only(entry_of, calls, tmp_path, via_main, through):
    path, data = gpx_file(tmp_path)
    entry = entry_of(replies=[integ.gpx_reply()])
    at = entry.page() if through == "stub" else via_main[0](entry, config_argv(entry))
    at.radio(key=F.K_TRIP).set_value("單向")
    at = plan(fill(at, "", gpx=str(path)))
    (form, ctx), = calls["start_plan"]
    assert form.target_gpx_ref == hashlib.sha256(data).hexdigest()
    result = result_of(at)
    assert result["route"]["route_source"] == "target_gpx"
    others = "\n".join(s for n in nodes(at) if kind(n) != "TextInput" for s in _node_strings(n))
    others += "\n".join(table_cells(at.tabs[0]) + table_cells(at.tabs[1]))
    # (the Profile uploader's own `type: ".gpx"` is PG-4's, so the check is on the name and the folder)
    for part in ("合成私人資料夾", "合成目標路線", str(tmp_path), tmp_path.name):
        assert part not in others, part
    assert json.dumps(result, ensure_ascii=False).find("合成目標路線") == -1
    excluded = []
    for key, stored in session_values(at).items():
        if fi6_own_state(key):                                           # CL-CONF-12: the field's own text
            assert type(stored) is str and stored == str(path), key
            excluded.append(key)
            continue
        assert not isinstance(stored, (bytes, bytearray)), key
        for part in ("合成私人資料夾", "合成目標路線", ".gpx", str(tmp_path)):
            assert part not in repr(stored) and part not in str(stored), (key, part)
    assert F.K_GPX in excluded
    submitted = get(at, S.SUBMITTED)
    assert submitted.gpx == hashlib.sha256(str(path).encode("utf-8")).hexdigest()


def _node_strings(node) -> list[str]:
    from app_support import node_strings
    return node_strings(node)


@pytest.mark.parametrize("case", ["missing", "too-large", "folder"])
def test_ac5_an_unreadable_path_shows_the_fixed_text_and_does_not_plan(entry_of, calls, tmp_path, monkeypatch, case):
    entry = entry_of(replies=[understand()])
    path, _ = gpx_file(tmp_path)
    if case == "missing":
        path = path.with_name("missing.gpx")
    elif case == "too-large":
        monkeypatch.setattr(B, "MAX_FILE_BYTES", 10)
    else:
        path = path.parent
    at = plan(fill(entry.page(), gpx=str(path)))
    assert calls["start_plan"] == [] and entry.log == []
    errors = texts_of(at, "Error")
    assert len([e for e in errors if T.TX_CONF_GPX_UNREADABLE in e]) == 2       # the summary and the field
    found = nodes(at)
    field = [i for i, n in enumerate(found) if kind(n) == "TextInput"][0]
    assert value(found[field + 1]) == T.TX_CONF_GPX_UNREADABLE                  # FI-5: right under the field
    assert get(at, S.OUTCOME) is None


# ================================================================ AC(6): Snapshot Mode fixed on

def test_ac6_the_switch_is_fixed_on_with_the_snapshot_only_note(entry_of):
    entry = entry_of()
    at = entry.page()
    toggle = at.toggle(key=F.K_SNAPSHOT)
    assert toggle.value is True and toggle.proto.disabled is True
    found = nodes(at)
    place = [i for i, n in enumerate(found) if kind(n) == "Toggle"][0]
    assert value(found[place + 1]) == T.TX_CONF_SNAPSHOT_ONLY
    assert ":blue-badge[資料快照]" in texts_of(at, "Markdown")                   # PG-3 before a result
    at.session_state[F.K_SNAPSHOT] = False
    at.run()
    assert at.toggle(key=F.K_SNAPSHOT).value is True                             # set on again


def test_ac6_snapshot_missing_is_followed_by_the_note_and_ac10_the_entry_is_named(entry_of, calls):
    reply = understand(destination={"ref_id": P.ROAD, "entry_ref_id": P.ROAD_N})
    entry = entry_of(replies=[reply])
    at = plan(fill(entry.page(), TEXT_ROAD))
    result = result_of(at)
    assert result["result_kind"] == "route_error" and result["route_error"]["code"] == "snapshot_missing"
    route = route_area_strings(at)
    actions = [i for i, s in enumerate(route) if s.startswith("- ")]
    assert route[-1] == T.TX_CONF_SNAPSHOT_ONLY and actions and actions[-1] < len(route) - 1
    cells = table_cells(at.tabs[0])
    assert "合成公路（進入端：合成北口）" in cells                              # AC(10): the entry's name
    assert not any(P.ROAD_N in c for c in cells)


def test_ac10_the_entry_name_and_its_v1_form():
    road = {"kind": "road", "ref_id": P.ROAD, "name": "合成公路", "entry_ref_id": P.ROAD_N}
    names = {P.ROAD_N: "合成北口"}
    assert R._place_name(road, names.get) == "合成公路（進入端：合成北口）"
    assert R._place_name(road) == T.TX_ENTRY.format(name="合成公路", entry=P.ROAD_N)        # v1
    assert R._place_name(road, lambda ref: None) == T.TX_ENTRY.format(name="合成公路", entry=P.ROAD_N)
    assert R._place_name(road, lambda ref: "") == T.TX_ENTRY.format(name="合成公路", entry=P.ROAD_N)
    landmark = {"kind": "landmark", "ref_id": P.PLACE_A, "name": "合成地標甲", "entry_ref_id": None}
    assert R._place_name(landmark, names.get) == "合成地標甲" and R._place_name(None, names.get) == R.NONE
    assert T.TX_CONF_ENTRY == "{name}（進入端：{entry}）"


def test_ac6_v1_and_the_demo_keep_their_switch():
    class V1Like:
        pass

    assert F.snapshot_fixed(BE.ProductBackend(), None) is False                  # v1: FI-1
    assert F.snapshot_fixed(V1Like(), None) is False
    assert F.snapshot_fixed(BE.ProductBackend(), object()) is True              # the demo: FI-7
    assert PG.snapshot_only(BE.ProductBackend(), None) is False
    from mtc_demo.backend import DemoBackend
    demo = DemoBackend()
    assert demo.live_routing is False and PG.snapshot_only(demo, object()) is False
    assert demo.read_target_gpx("C:\\anything") == demo.form_extras()
    assert BE.ProductBackend().read_target_gpx("C:\\anything") == BE.FormExtras(None, None)
    assert BE.ProductBackend().place_name(P.ROAD_N) is None


# ================================================================ AC(7): R-42-CONF-1 (AppTest part)

def test_ac7_the_formal_fuel_field_has_no_range_and_shows_the_value_as_it_is(entry_of):
    at = entry_of().page()
    field = at.number_input(key=F.K_FUEL)
    assert field.proto.has_min is False and field.proto.has_max is False
    assert field.proto.format == F.FUEL_FORMAT_FORMAL == "%g"


@pytest.mark.parametrize("fuel", [100.1, -0.1, 12.34])
def test_ac7_a_value_the_field_shows_but_fi2_refuses_is_not_planned(entry_of, calls, fuel):
    entry = entry_of(replies=[understand()])
    at = fill(entry.page(), fuel=fuel)
    assert at.number_input(key=F.K_FUEL).value == fuel                          # kept as shown
    plan(at)
    assert calls["start_plan"] == [] and entry.log == []
    errors = texts_of(at, "Error")
    assert len([e for e in errors if T.TX_APP_FE_FUEL_PRECISION in e]) == 2


@pytest.mark.parametrize("fuel", [55.5, 80, 0, 100])
def test_ac7_the_value_shown_is_the_value_planned(entry_of, calls, fuel):
    entry = entry_of(replies=[understand()])
    at = plan(fill(entry.page(), fuel=fuel))
    (form, _), = calls["start_plan"]
    assert form.start_fuel_pct == fuel == at.number_input(key=F.K_FUEL).value
    assert result_of(at)["adopted_conditions"]["start_fuel_pct"] == fuel


# ================================================================ AC(8): TI-APP-ERR-2

def _planned(entry_of):
    entry = entry_of(replies=[understand(), understand(), understand()])
    at = plan(fill(entry.page()))
    assert get(at, S.OUTCOME) is not None
    return entry, at


def _only_internal(at) -> None:
    assert texts_of(at, "Error") == [T.TX_APP_INTERNAL]
    for key in S.RESULT_KEYS:
        assert get(at, key) is None
    assert SECRET not in page_strings(at)
    assert T.LABEL_DISTANCE not in [getattr(n, "label", None) for n in nodes(at) if kind(n) == "Metric"]


def test_ac8_an_exception_while_reading_the_gpx_shows_only_the_internal_text(entry_of, monkeypatch):
    entry, at = _planned(entry_of)

    def boom(self, path_text):
        raise KeyError(SECRET)

    monkeypatch.setattr(B.ConfiguredBackend, "read_target_gpx", boom)
    at.number_input(key=F.K_FUEL).set_value(70.0).run()
    _only_internal(plan(at))


def test_ac8_an_exception_of_new_context_shows_only_the_internal_text(entry_of, monkeypatch):
    entry, at = _planned(entry_of)

    def boom(self, *, request_id, now):
        raise KeyError(SECRET)

    monkeypatch.setattr(B.ConfiguredBackend, "new_context", boom)
    at.number_input(key=F.K_FUEL).set_value(70.0).run()
    _only_internal(plan(at))


def test_ac8_an_exception_of_the_entry_name_shows_only_the_internal_text(entry_of, monkeypatch):
    entry = entry_of(replies=[understand(destination={"ref_id": P.ROAD, "entry_ref_id": P.ROAD_N})])

    def boom(self, ref_id):
        raise KeyError(SECRET)

    monkeypatch.setattr(B.ConfiguredBackend, "place_name", boom)
    at = plan(fill(entry.page(), TEXT_ROAD))
    _only_internal(at)


def test_ac8_an_exception_of_the_snapshot_mode_note_shows_only_the_internal_text(entry_of, monkeypatch):
    entry, at = _planned(entry_of)

    def boom(backend, demo):
        raise KeyError(SECRET)

    monkeypatch.setattr(PG, "snapshot_only", boom)
    at.run()
    _only_internal(at)


# ================================================================ AC(9), AC(11): CL-APP-13, DD-APP-5, E-9

def test_ac9_cl_app13_no_new_element_has_a_callback():
    found = []
    for path in CHANGED_APP_FILES:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.keyword) and node.arg in ("on_click", "on_change", "on_submit", "on_select"):
                found.append((path.name, node.arg))
    assert found == [("page.py", "on_click")]                                   # PG-4's load button only


def test_ac11_app_reads_no_file_no_environment_and_no_secret():
    for path in sorted(APP_DIR.rglob("*.py")):
        if path.name.startswith("ui0_"):
            continue
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        assert "open" not in calls, path.name
        attrs = {(n.value.id, n.attr) for n in ast.walk(tree)
                 if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        assert not attrs & {("os", "environ"), ("os", "getenv"), ("st", "secrets")}, path.name
        imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        imported |= {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        assert not any("dotenv" in m for m in imported), path.name
        if path.name != "main.py":
            assert not any(m.startswith("moto_copilot.product") for m in imported), path.name


E9 = r"""
import sys
sys.path[:0] = [{src!r}, {app!r}]
import importlib
for name in {modules!r}:
    importlib.import_module(name)
bad = [m for m in sorted(sys.modules) if any(m == f or m.startswith(f + ".") for f in {forbidden!r})
       or m.startswith("ui0_")]
print("BAD", bad)
print("HAS_BACKEND", "moto_copilot.product.backend" in sys.modules)
"""


def _loaded_after(modules, forbidden) -> str:
    script = E9.format(src=str(SRC_DIR), app=str(APP_DIR), modules=list(modules), forbidden=list(forbidden))
    out = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, text=True, cwd=str(ROOT),
                         timeout=180)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout


def test_ac11_e9_importing_mtc_app_page_loads_no_product_no_llm_no_anthropic():
    out = _loaded_after(["mtc_app.page", "mtc_app.form", "mtc_app.session", "mtc_app.results"],
                        ["moto_copilot.product", "moto_copilot.planner.llm", "anthropic"])
    assert "BAD []" in out


def test_ac11_e9_the_main_entry_imports_load_no_anthropic():
    imports = []
    for node in ast.parse((APP_DIR / "main.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.ImportFrom) and node.module != "__future__":
            imports.append(node.module)
        elif isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
    assert "moto_copilot.product.backend" in imports and "mtc_app" in imports
    out = _loaded_after(imports, ["anthropic", "mtc_demo", "experiments"])
    assert "BAD []" in out and "HAS_BACKEND True" in out              # section 6.2 AC(11): really loaded


def test_cl_conf_11_the_eighth_pair_is_strictly_inside_allowed():
    """Section 3.5: the eighth pair of R-41-1 is the `_allowed` rule of `app/main.py` only."""
    import test_app_results

    page = (ROOT / "tests" / "test_app_page.py").read_bytes().decode("utf-8").replace("\r\n", "\n")
    lines = page.split("\n")
    function = {n.name: n for n in ast.parse(page).body if isinstance(n, ast.FunctionDef)}["_allowed"]
    assert len(test_app_results.AUTHORIZED_LINES) == 9
    old, new = test_app_results.AUTHORIZED_LINES[7]
    body = "\n".join(lines[function.lineno:function.end_lineno]) + "\n"       # after the def line
    assert page.count(new) == 1 and new in body
    for text in (old, new):
        assert text.endswith("\n")
        for line in text[:-1].split("\n"):
            assert line.startswith("    ") and not line.lstrip().startswith("def "), line


def test_cl_conf_11_allowed_lets_only_main_import_the_two_names():
    import test_app_page

    main, page = APP_DIR / "main.py", APP_DIR / "mtc_app" / "page.py"
    allowed = test_app_page._allowed
    assert not allowed(page, "moto_copilot.product.backend", {"load_backend"})
    assert not allowed(main, "moto_copilot.product.components", {"load_components"})
    assert not allowed(main, "moto_copilot.product", {"backend"})
    assert not allowed(main, "moto_copilot.product.backend", None)
    assert not allowed(main, "moto_copilot.product.backend", {"load_backend", "ConfiguredBackend"})
    assert not allowed(APP_DIR / "demo.py", "moto_copilot.product.backend", {"load_backend"})
    assert allowed(main, "moto_copilot.product.backend", {"load_backend", "ENTRY_ENV_FILE"})
    assert allowed(main, "moto_copilot.product.backend", {"load_backend"})


def test_ac11_e9_the_check_catches_what_it_must():
    assert "BAD []" not in _loaded_after(["moto_copilot.planner.llm.steps"], ["moto_copilot.planner.llm"])


# ================================================================ AC(15), the Profile block of the formal entry

def test_ac15_the_profile_block_shows_the_store_summary(entry_of):
    entry = entry_of()
    at = entry.page()
    assert entry.backend.profile_summary() is None
    metrics = [n for n in nodes(at) if kind(n) == "Metric"]
    assert [m.value for m in metrics[:2]] == ["3", str(BE.summary_from_store(entry.backend.profile_store()).n_segments)]
    assert at.get("file_uploader") != []                                         # the store's upload element
    assert T.TX_ING_NO_STORE not in page_strings(at)


def test_the_new_texts_are_word_for_word_dd_conf18():
    assert T.TX_CONF_SNAPSHOT_ONLY == ("正式入口目前只使用已保存的路線快照（Snapshot Mode），不向路線服務取得新的路線；"
                                       "沒有快照的行程會顯示路線錯誤。")
    assert T.TX_CONF_GPX_UNREADABLE == "讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。"
    assert T.TX_CONF_GPX_LABEL == B.GPX_LABEL == "已讀取指定的目標路線 GPX"
    for text in (T.TX_CONF_SNAPSHOT_ONLY, T.TX_CONF_GPX_UNREADABLE, T.TX_CONF_GPX_LABEL, T.TX_CONF_ENTRY,
                 T.TX_CONF_MISSING["knowledge"]):
        check_wording(text)


def test_the_new_test_files_use_lf():
    from app_support import assert_committed_lf

    for path in (Path(__file__), ROOT / "tests" / "test_product_backend.py",
                 SRC_DIR / "moto_copilot" / "product" / "keys.py", SRC_DIR / "moto_copilot" / "product" / "backend.py"):
        assert_committed_lf(path)
