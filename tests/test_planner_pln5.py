"""PLN-5 (SPEC-PLN v1, section 6.5; R-29-PLN5-1, R-33-PLN5-1 with CL-PLN-8 and CL-PLN-9,
R-32-PLN5-1, R-32-PLN5-2, R-34-PLN5-1, R-34-PLN45-1, R-36-PLN5-1, C-4/C-5/C-9/C-12 of #36,
R-34-PLN-1, CL-PLN-10, CL-PLN-11): the Planner's language model interface (`planner.llm`; LM-1 to
LM-11).

No test calls a language model or opens a network connection (E-4): every step goes through the
scripted transport of this file or through `AnthropicTransport` with a fake `client_factory`
that returns a fake client; the `anthropic` module is replaced by a fake whose `Anthropic` counts
constructions, and the count stays 0. All data is synthetic (E-3): invented public-style names,
invented codes and times, and the synthetic route of tests/test_planner_pln3.py (positions made by
formula near 0 deg N, 0 deg E). The results show what the program does with these scripted replies
only; they are not results of a language model, of AB-1, AB-9 or of E2, and they say nothing about
how well the prompts work with the real model (W-PLN-LIVE, NOT RUN).
"""
from __future__ import annotations

import ast
import dataclasses
import json
import math
import socket
import subprocess
import sys
import types
from datetime import date

import pytest

import test_plan_con1 as con1
import test_plan_con2 as con2
import test_planner_pln2 as pln2
import test_planner_pln3 as pln3
import test_planner_pln4 as pln4
from moto_copilot import plan
from moto_copilot import planner as planner_package
from moto_copilot.plan import DEADLINE_LABELS, TRIP_TYPE_LABELS
from moto_copilot.planner import guard
from moto_copilot.planner import types as T
from moto_copilot.planner import understand as U
from moto_copilot.planner.llm import budget as B
from moto_copilot.planner.llm import privacy as PV
from moto_copilot.planner.llm import prompts as PR
from moto_copilot.planner.llm import steps as S
from moto_copilot.planner.llm import transport as TR
from moto_copilot.planner.llm.budget import SpendAuthorization
from moto_copilot.planner.llm.steps import LlmPlanner, explain_payload, replan_payload, understand_payload
from moto_copilot.planner.llm.transport import AnthropicTransport, TransportFailure
from moto_copilot.planner.profile import PlaceOption
from moto_copilot.planner.types import (
    ExplainInput,
    ExplainOutput,
    ReplanBreak,
    ReplanCandidate,
    ReplanCheckpoint,
    ReplanInput,
    ReplanOutput,
    ReplanRefuelStop,
    RuleCode,
    StepFailure,
    UnderstandForm,
    UnderstandInput,
    UnderstandOutput,
)

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
LLM_DIR = SRC_DIR / "moto_copilot" / "planner" / "llm"
LLM_FILES = ("__init__.py", "budget.py", "privacy.py", "prompts.py", "steps.py", "transport.py")
NEW_FILES = tuple(f"src/moto_copilot/planner/llm/{f}" for f in LLM_FILES) + ("tests/test_planner_pln5.py",)
SECRET = "SECRET-PLN5-24.1234, 120.5678 /home/rider/ride.gpx C:\\rider\\a.gpx"
STEPS = ("understand", "replan", "explain")


# ================================================================ E-4: no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


_ANTHROPIC_CLIENTS = []


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """E-4: `socket.socket.connect` and `socket.create_connection` raise; `anthropic` is a fake
    module whose `Anthropic` counts every construction, and the count must stay 0. The tests set
    `ANTHROPIC_BASE_URL` themselves; it starts unset."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a PLN-5 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            _ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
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


# ================================================================ the scripted transport (LM-11)

class ScriptedTransport:
    """LM-11: gives the scripted replies in order (an Exception is raised) and records every
    (system, user_text) it was given."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent: list[tuple[str, str]] = []

    def send(self, system, user_text):
        self.sent.append((system, user_text))
        if not self.replies:
            raise AssertionError("send was called more often than scripted")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


# ---------------------------------------------------------------- fake SDK objects (no SDK)

class FakeURL:
    def __init__(self, scheme="https", host="api.anthropic.com", port=None):
        self.scheme, self.host, self.port = scheme, host, port


@dataclasses.dataclass
class FakeUsage:
    input_tokens: object = 100
    output_tokens: object = 50
    cache_creation_input_tokens: object = None
    cache_read_input_tokens: object = None


@dataclasses.dataclass
class FakeBlock:
    type: str
    text: object = None


class FakeResponse:
    def __init__(self, text="{}", *, model="claude-sonnet-5-5", stop_reason="end_turn", usage=None,
                 content=None):
        self.model = model
        self.stop_reason = stop_reason
        self.usage = FakeUsage() if usage is None else usage
        self.content = [FakeBlock("text", text)] if content is None else content


class FakeMessages:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls: list[dict] = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if not self.responses:
            raise AssertionError("messages.create was called more often than scripted")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FakeClient:
    def __init__(self, responses=(), base_url=None):
        self.messages = FakeMessages(responses)
        self.base_url = FakeURL() if base_url is None else base_url


class Factory:
    """A fake `client_factory` (C-12): counts every client construction and its arguments."""

    def __init__(self, *responses, client=None):
        self.client = FakeClient(responses) if client is None else client
        self.calls: list[dict] = []

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return self.client


def auth(cap=3.0) -> SpendAuthorization:
    return SpendAuthorization(cap, "synthetic test authorization (no real call)")


def anthropic_planner(*responses, cap=3.0):
    factory = Factory(*responses)
    transport = AnthropicTransport(auth(cap), client_factory=factory)
    return LlmPlanner(transport), transport, factory


# ---------------------------------------------------------------- synthetic inputs and replies

VOCAB_OPTIONS = pln2.VOCAB.options  # 合成山莊, 合成湖, 合成寺, 合成公路 (with two entries)


def understand_input(free_text=pln2.TEXT, vocabulary=VOCAB_OPTIONS, anchor=pln2.ANCHOR, **form) -> UnderstandInput:
    values = dict(trip_type=None, plan_date="2026-11-21", earliest_departure="08:00",
                  latest_arrival="17:00", start_fuel_pct=80.0, has_target_gpx=False)
    values.update(form)
    return UnderstandInput(free_text=free_text, form=UnderstandForm(**values), vocabulary=vocabulary,
                           start_anchor=anchor)


def replan_input(label="合成檢查點", **changes) -> ReplanInput:
    values = dict(
        round_index=0, trip_type="round_trip", deadline_label=DEADLINE_LABELS["round_trip"],
        candidates=(ReplanCandidate(departure="08:00", plan_status="INFEASIBLE",
                                    fail_rules=(RuleCode(2, "R2_BELOW_RESERVE"),),
                                    unknown_rules=(RuleCode(4, "R4_NO_SOURCE"),), eta_safe_end="11:30"),),
        checkpoints=(ReplanCheckpoint(checkpoint_id="RS-0a1b2c3d4e-CP01", kind="start", label="起點",
                                      leg="outbound", distance_km="0.0"),
                     ReplanCheckpoint(checkpoint_id="RS-0a1b2c3d4e-CP02", kind="fuel_station", label=label,
                                      leg="outbound", distance_km="12.3"),
                     ReplanCheckpoint(checkpoint_id="RS-0a1b2c3d4e-CP03", kind="turnaround", label="折返點",
                                      leg="outbound", distance_km="40.0")),
        breaks=(ReplanBreak(checkpoint_id="RS-0a1b2c3d4e-CP03", duration_min=15, purpose="rest",
                            origin="rider_profile", changeable=True),),
        refuel_stops=(ReplanRefuelStop(checkpoint_id="RS-0a1b2c3d4e-CP02", origin="free_text",
                                       changeable=False),),
        refuel_duration_min=10)
    values.update(changes)
    return ReplanInput(**values)


def explain_from_plan_result(road_names=None, refuel_names=None) -> ExplainInput:
    """LM-9 EXPLAIN input made from the parts of a synthetic PlanResult (tests/test_plan_con2.py),
    the way AS-4 takes them: the recommended candidate, the route summary and the deadline."""
    r = con2.plan_result()
    c = next(x for x in r["candidates"] if x["plan_status"] == "CONDITIONAL")
    trip_type = r["route"]["trip_type"]
    return ExplainInput(
        plan_status=c["plan_status"], departure=plan.fmt_time(c["departure_time"]),
        eta_typ=plan.fmt_time(c["eta_typ_end"]), eta_safe=plan.fmt_time(c["eta_safe_end"]),
        time_limit=plan.fmt_time(c["time_limit"]), margin_min=plan.fmt_minutes(c["time_margin_s"]),
        distance_km=plan.fmt_km(r["route"]["distance_m"]),
        road_names=tuple(r["route"]["road_names"]) if road_names is None else road_names,
        refuel_names=(plan.texts.checkpoint_label(None, "fuel_station", "RS-0a1b2c3d4e-CP02"),)
        if refuel_names is None else refuel_names,
        unknown_rules=tuple(RuleCode(x["rule_id"], x["reason_code"]) for x in c["rule_results"]
                            if x["result"] == "UNKNOWN"),
        deadline_label=DEADLINE_LABELS[trip_type], trip_type_label=TRIP_TYPE_LABELS[trip_type])


UNDERSTAND_REPLY = {
    "trip_type": "round_trip", "origin": {"ref_id": "SA-1"},
    "destination": {"ref_id": "LM-B", "entry_ref_id": None}, "via": [{"ref_id": "LM-A"}],
    "route_text": None, "unresolved_names": [],
    "break_requests": [{"place": "LM-A", "direction": "return", "duration_min": 20,
                        "source_text": "回程在合成山莊休息 20 分鐘"}],
    "rest_policy": "default", "conflicts": [], "refuel_requests": [],
}
REPLAN_REPLY = {"changes": [{"kind": "add_break", "checkpoint_id": "RS-0a1b2c3d4e-CP02", "to_duration_min": 10},
                            {"kind": "remove_break", "checkpoint_id": "RS-0a1b2c3d4e-CP03",
                             "to_duration_min": None}]}
EXPLAIN_REPLY = {"text": "計畫狀態：CONDITIONAL。08:15 出發。"}
REPLY = {"understand": UNDERSTAND_REPLY, "replan": REPLAN_REPLY, "explain": EXPLAIN_REPLY}


def request_of(step: str):
    return {"understand": understand_input, "replan": replan_input, "explain": explain_from_plan_result}[step]()


def call(planner, step: str, request=None):
    return getattr(planner, step)(request_of(step) if request is None else request)


def reply_text(step: str, **changes) -> str:
    data = json.loads(json.dumps(REPLY[step]))
    data.update(changes)
    return json.dumps(data, ensure_ascii=False)


def sent_payloads(transport: ScriptedTransport) -> list[dict]:
    return [json.loads(text) for _, text in transport.sent]


# ================================================================ AC(1): LM-1, exactly five arguments

LM1_KEYS = {"model", "max_tokens", "system", "messages", "output_config"}
NOT_SENT = {"thinking", "tools", "tool_choice", "temperature", "top_p", "top_k", "stop_sequences",
            "fallbacks", "fallback", "metadata", "service_tier", "stream", "extra_body", "extra_headers"}


@pytest.mark.parametrize("step", STEPS)
def test_ac1_lm1_messages_create_gets_exactly_the_five_arguments(step):
    planner, _, factory = anthropic_planner(FakeResponse(reply_text(step)))
    result = call(planner, step)
    assert type(result) is {"understand": UnderstandOutput, "replan": ReplanOutput, "explain": ExplainOutput}[step]
    (kwargs,) = factory.client.messages.calls
    assert set(kwargs) == LM1_KEYS and not set(kwargs) & NOT_SENT
    assert kwargs["model"] == "claude-sonnet-5-5" == B.MODEL
    assert kwargs["max_tokens"] == 4096 and type(kwargs["max_tokens"]) is int
    assert kwargs["system"] == {"understand": PR.UNDERSTAND_SYSTEM, "replan": PR.REPLAN_SYSTEM,
                                "explain": PR.EXPLAIN_SYSTEM}[step]
    assert kwargs["output_config"] == {"effort": "medium"}
    (message,) = kwargs["messages"]
    assert set(message) == {"role", "content"} and message["role"] == "user"
    assert type(message["content"]) is str
    build = {"understand": understand_payload, "replan": replan_payload, "explain": explain_payload}[step]
    assert json.loads(message["content"]) == build(request_of(step))


def test_ac1_lm1_no_thinking_tools_or_sampling_key_is_written_in_the_llm_code():
    """AST: no dict key and no call keyword of the llm modules names a parameter LM-1 does not send."""
    for filename in LLM_FILES:
        tree = ast.parse((LLM_DIR / filename).read_text(encoding="utf-8"))
        used = {k.value for n in ast.walk(tree) if isinstance(n, ast.Dict) for k in n.keys
                if isinstance(k, ast.Constant) and isinstance(k.value, str)}
        used |= {k.arg for n in ast.walk(tree) if isinstance(n, ast.Call) for k in n.keywords if k.arg}
        assert not used & NOT_SENT, filename
        assert "disabled" not in {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
                                  and isinstance(n.value, str) and len(n.value) < 20}, filename


# ================================================================ AC(2): LM-3, the endpoint and the client

OTHER_ENDPOINTS = ("https://evil.example", "http://api.anthropic.com", "https://api.anthropic.com:8443",
                   "https://api.anthropic.com.evil.example", "https://evil.example/https://api.anthropic.com",
                   "https://user@evil.example", "api.anthropic.com", "not a url", "https://api.anthropic.com:x",
                   "https://API.anthropic.com.:443", "https://127.0.0.1", "file:///tmp/x")


@pytest.mark.parametrize("url", OTHER_ENDPOINTS)
@pytest.mark.parametrize("step", STEPS)
def test_ac2_lm3_another_endpoint_makes_no_client_and_is_not_configured(monkeypatch, url, step):
    monkeypatch.setenv("ANTHROPIC_BASE_URL", url)
    planner, transport, factory = anthropic_planner(FakeResponse(reply_text(step)))
    assert call(planner, step) == StepFailure(step, "not_configured")
    assert factory.calls == [] and factory.client.messages.calls == []
    assert transport.usage().calls == 0


@pytest.mark.parametrize("url", (None, "", "https://api.anthropic.com", "https://api.anthropic.com/",
                                 "https://api.anthropic.com:443", "HTTPS://API.ANTHROPIC.COM"))
def test_ac2_lm3_the_official_endpoint_makes_the_client_with_the_fixed_arguments(monkeypatch, url):
    if url is not None:
        monkeypatch.setenv("ANTHROPIC_BASE_URL", url)
    planner, _, factory = anthropic_planner(FakeResponse(reply_text("explain")))
    assert type(call(planner, "explain")) is ExplainOutput
    assert factory.calls == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]
    assert type(factory.calls[0]["timeout"]) is float and type(factory.calls[0]["max_retries"]) is int


@pytest.mark.parametrize("base_url", [FakeURL(host="evil.example"), FakeURL(scheme="http"),
                                      FakeURL(port=8443), object(), None])
def test_ac2_lm3_a_client_whose_base_url_is_not_the_official_host_is_not_used(base_url):
    client = FakeClient([FakeResponse(reply_text("explain"))])
    client.base_url = base_url                               # object() and None cannot be read as a URL
    factory = Factory(client=client)
    planner = LlmPlanner(AnthropicTransport(auth(), client_factory=factory))
    assert call(planner, "explain") == StepFailure("explain", "not_configured")
    assert len(factory.calls) == 1 and client.messages.calls == []


@pytest.mark.parametrize("step", STEPS)
def test_r1_37_02_a_factory_that_raises_is_api_error_and_keeps_nothing(step):
    """R1-37-02 (LM-5; decision-20261121-issue37-qda 2.4): an exception while the client is made is
    `api_error`, not `not_configured`; nothing of it is kept, nothing is retried, and no usage is
    recorded (nothing was sent)."""
    calls = []

    def factory(**kwargs):
        calls.append(kwargs)
        raise RuntimeError(SECRET)

    transport = AnthropicTransport(auth(), client_factory=factory)
    result = call(LlmPlanner(transport), step)
    assert result == StepFailure(step, "api_error")
    assert len(calls) == 1                                                # no retry
    assert transport.usage() == B.UsageTotals(0, 0, 0, 0, 0.0)            # no usage record
    assert "SECRET" not in repr(result) + repr(transport)
    assert sys.exc_info() == (None, None, None)


def test_r1_37_02_a_fake_sdk_whose_construction_raises_is_api_error(monkeypatch):
    """The same through the real default factory `_sdk_client`, with a fake `anthropic` module whose
    `Anthropic(**options)` raises; it got the three fixed arguments; no client, no call."""
    made = []

    class RaisingAnthropic:
        def __init__(self, **kwargs):
            made.append(kwargs)
            raise RuntimeError(SECRET)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = RaisingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    transport = AnthropicTransport(auth())
    result = LlmPlanner(transport).explain(explain_from_plan_result())
    assert result == StepFailure("explain", "api_error") and "SECRET" not in repr(result)
    assert made == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]
    assert transport.usage().calls == 0


def test_r1_37_02_not_configured_is_still_given_for_the_two_lm3_cases(monkeypatch):
    """`not_configured` stays for an `ANTHROPIC_BASE_URL` of another host (no client) and for a
    client whose `base_url` is not the official host (decision-20261121-issue37-qda 2.4)."""
    client = FakeClient([FakeResponse(reply_text("explain"))], base_url=FakeURL(host="evil.example"))
    factory = Factory(client=client)
    assert call(LlmPlanner(AnthropicTransport(auth(), client_factory=factory)), "explain") == StepFailure(
        "explain", "not_configured")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://evil.example")
    factory = Factory(FakeResponse(reply_text("explain")))
    assert call(LlmPlanner(AnthropicTransport(auth(), client_factory=factory)), "explain") == StepFailure(
        "explain", "not_configured")
    assert factory.calls == []


def test_ac2_lm3_the_client_is_made_once_and_the_endpoint_is_checked_before_every_call(monkeypatch):
    planner, _, factory = anthropic_planner(FakeResponse(reply_text("explain")), FakeResponse(reply_text("explain")))
    assert type(call(planner, "explain")) is ExplainOutput
    assert type(call(planner, "explain")) is ExplainOutput
    assert len(factory.calls) == 1 and len(factory.client.messages.calls) == 2
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://evil.example")
    assert call(planner, "explain") == StepFailure("explain", "not_configured")
    assert len(factory.calls) == 1 and len(factory.client.messages.calls) == 2


def test_ac2_lm3_the_default_factory_imports_the_sdk_only_when_a_client_is_made(monkeypatch):
    """The default `client_factory` imports `anthropic` inside the function (DD-PLN-2) and calls
    `anthropic.Anthropic(base_url=..., max_retries=0, timeout=120.0)`. Here `anthropic` is a
    recording fake module: no real SDK client is made."""
    made = []

    class RecordingAnthropic:
        def __init__(self, **kwargs):
            made.append(kwargs)
            self.base_url = FakeURL()
            self.messages = FakeMessages([FakeResponse(reply_text("explain"))])

    fake = types.ModuleType("anthropic")
    fake.Anthropic = RecordingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    transport = AnthropicTransport(auth())
    assert made == []                                                     # nothing at construction
    assert type(LlmPlanner(transport).explain(explain_from_plan_result())) is ExplainOutput
    assert made == [{"base_url": "https://api.anthropic.com", "max_retries": 0, "timeout": 120.0}]


def test_r1_37_02_without_an_importable_sdk_the_default_factory_is_api_error(monkeypatch):
    """The SDK import fails inside the default factory: an exception while the client is made, so
    `api_error` (LM-5), with no usage record."""
    monkeypatch.setitem(sys.modules, "anthropic", None)                   # `import anthropic` fails
    transport = AnthropicTransport(auth())
    assert LlmPlanner(transport).explain(explain_from_plan_result()) == StepFailure("explain", "api_error")
    assert transport.usage().calls == 0


def _code_constants(tree) -> list[str]:
    """String constants of a module that are not docstrings (a string expression statement in any
    body: module, class and function docstrings and the attribute docstrings after assignments)."""
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            for stmt in node.body:
                if (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
                        and isinstance(stmt.value.value, str)):
                    skip.add(id(stmt.value))
    return [n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip]


def _environment_uses(tree) -> list[str]:
    """Every use of `environ`, `getenv` or `putenv` in a module, as source text."""
    uses = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in ("environ", "getenv", "putenv", "environb"):
            uses.append(ast.unparse(node))
        elif isinstance(node, ast.Name) and node.id in ("environ", "getenv", "putenv"):
            uses.append(node.id)
    return uses


def test_ac2_lm3_ast_only_transport_reads_the_environment_and_only_anthropic_base_url():
    """AC(2): the program does not read `.env` (no `open`, no `dotenv`) and reads only
    `ANTHROPIC_BASE_URL`; only `llm/transport.py` reads an environment variable (LM-3, DD-PLN-4)."""
    for filename in LLM_FILES:
        source = (LLM_DIR / filename).read_text(encoding="utf-8")
        tree = ast.parse(source)
        names = pln2._imports(source, f"moto_copilot.planner.llm.{filename[:-3]}")
        assert not any("dotenv" in n for n in names), filename
        assert "open" not in {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}, filename
        constants = _code_constants(tree)
        assert not any(c in (".env", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN") for c in constants), filename
        assert "ANTHROPIC_API_KEY" not in source and "api_key" not in source, filename
        uses = _environment_uses(tree)
        if filename == "transport.py":
            calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                     and ast.unparse(n.func) == "os.environ.get"]
            assert [ast.unparse(c) for c in calls] == ["os.environ.get('ANTHROPIC_BASE_URL')"]
            assert uses == ["os.environ"]
        else:
            assert uses == [], filename


def test_ac2_no_other_planner_module_reads_the_environment():
    for path in sorted((SRC_DIR / "moto_copilot" / "planner").rglob("*.py")):
        if path.name == "transport.py" and path.parent == LLM_DIR:
            continue
        assert _environment_uses(ast.parse(path.read_text(encoding="utf-8"))) == [], path.name


# ================================================================ AC(3): LM-4, the spend guard

@pytest.mark.parametrize("args", [(), (None,), (3.0,), ({"cap_usd": 3.0, "reference": "x"},), ("auth",)])
def test_ac3_lm4_a_transport_cannot_be_made_without_a_spend_authorization(args):
    with pytest.raises(TypeError) as info:
        AnthropicTransport(*args)
    assert info.value.__context__ is None and info.value.__cause__ is None


def test_ac3_lm4_a_subclass_or_a_lookalike_of_the_authorization_is_refused():
    class Sub(SpendAuthorization):
        pass

    with pytest.raises(TypeError):
        AnthropicTransport(Sub(3.0, "x"))
    with pytest.raises(TypeError):
        AnthropicTransport(auth(), client_factory="not callable")


@pytest.mark.parametrize("cap, error", [(0, ValueError), (-1.0, ValueError), (math.nan, TypeError),
                                        (math.inf, TypeError), (True, TypeError), ("3", TypeError),
                                        (None, TypeError)])
def test_ac3_lm4_the_cap_must_be_a_finite_number_greater_than_0(cap, error):
    with pytest.raises(error):
        SpendAuthorization(cap, "x")


@pytest.mark.parametrize("reference, error", [("", ValueError), ("  ", ValueError), (None, TypeError),
                                              (3, TypeError)])
def test_ac3_lm4_the_reference_must_not_be_blank(reference, error):
    with pytest.raises(error):
        SpendAuthorization(3.0, reference)


def test_r37_1_the_worst_case_is_the_utf8_bytes_plus_256_and_4096_output_tokens():
    """CL-PLN-19: input tokens at most the UTF-8 bytes of the system prompt and the text plus 256."""
    system, text = "系統" * 10, "x" * 30                   # 20 CJK characters = 60 bytes; 30 bytes
    assert B.worst_case_usd(system, text) == pytest.approx((60 + 30 + 256) / 1e6 * 2.00 + 4096 / 1e6 * 10.00)
    assert B.PRICES == {"claude-sonnet-5-5": (2.00, 10.00)} and B.MAX_TOKENS == 4096
    assert B.INPUT_RESERVE_TOKENS == 256


def test_r37_4_i_a_chinese_input_is_counted_in_bytes():
    """R-37-4 (i): 100 Chinese characters are 300 bytes, plus 256; not 100 characters."""
    assert B.worst_case_usd("中" * 100, "") == pytest.approx((300 + 256) / 1e6 * 2.00 + 4096 / 1e6 * 10.00)
    assert B.worst_case_usd("", "中" * 100) == B.worst_case_usd("中" * 100, "")
    assert B.worst_case_usd("中" * 100, "") > B.worst_case_usd("x" * 100, "")
    assert B.worst_case_usd("\ud800", "") == pytest.approx((3 + 256) / 1e6 * 2.00 + 4096 / 1e6 * 10.00)
    # what the transport estimates is the byte count of the prompt and of the JSON text it sends
    request = explain_from_plan_result()
    text = json.dumps(explain_payload(request), ensure_ascii=False)
    assert len(PR.EXPLAIN_SYSTEM.encode("utf-8")) > 2 * len(PR.EXPLAIN_SYSTEM)
    planner, transport, _ = anthropic_planner(RuntimeError("x"))
    planner.explain(request)
    expected = (len(PR.EXPLAIN_SYSTEM.encode()) + len(text.encode()) + 256) / 1e6 * 2.00 + 4096 / 1e6 * 10.00
    assert transport.usage().estimated_usd == pytest.approx(expected)


@pytest.mark.parametrize("step", STEPS)
def test_ac3_lm4_a_worst_case_over_the_cap_sends_nothing_and_is_budget(step):
    planner, transport, factory = anthropic_planner(FakeResponse(reply_text(step)), cap=0.04)  # 4096 out > 0.04
    assert call(planner, step) == StepFailure(step, "budget")
    assert factory.calls == [] and factory.client.messages.calls == []
    assert transport.usage() == B.UsageTotals(0, 0, 0, 0, 0.0)


def test_ac3_lm4_the_total_grows_by_the_usage_with_cache_tokens_and_stops_the_next_call():
    request = explain_from_plan_result()
    text = json.dumps(explain_payload(request), ensure_ascii=False)
    worst = B.worst_case_usd(PR.EXPLAIN_SYSTEM, text)
    usage = FakeUsage(input_tokens=1000, output_tokens=2000, cache_creation_input_tokens=300,
                      cache_read_input_tokens=200)
    cost = (1000 + 300 + 200) / 1e6 * 2.00 + 2000 / 1e6 * 10.00
    cap = cost + worst - 1e-9                       # the first call fits, the second does not
    assert worst <= cap
    planner, transport, factory = anthropic_planner(FakeResponse(reply_text("explain"), usage=usage),
                                                    FakeResponse(reply_text("explain")), cap=cap)
    assert type(planner.explain(request)) is ExplainOutput
    totals = transport.usage()
    assert (totals.calls, totals.input_tokens, totals.output_tokens, totals.unknown_cost_calls) == (1, 1500, 2000, 0)
    assert totals.estimated_usd == pytest.approx(cost)
    assert planner.explain(request) == StepFailure("explain", "budget")
    assert len(factory.client.messages.calls) == 1
    # the same cap with a small usage lets the second call through: the total is by usage
    planner, transport, factory = anthropic_planner(
        FakeResponse(reply_text("explain"), usage=FakeUsage(10, 10)), FakeResponse(reply_text("explain")), cap=cap)
    assert type(planner.explain(request)) is ExplainOutput and type(planner.explain(request)) is ExplainOutput
    assert transport.usage().calls == 2 and len(factory.client.messages.calls) == 2


@pytest.mark.parametrize("usage", [None, FakeUsage(input_tokens=None), FakeUsage(output_tokens=-1),
                                   FakeUsage(input_tokens=True), FakeUsage(output_tokens=1.5),
                                   FakeUsage(cache_read_input_tokens="3"), object()])
def test_ac3_lm4_an_unreadable_usage_counts_as_the_worst_case(usage):
    request = explain_from_plan_result()
    worst = B.worst_case_usd(PR.EXPLAIN_SYSTEM, json.dumps(explain_payload(request), ensure_ascii=False))
    response = FakeResponse(reply_text("explain"))
    response.usage = usage
    planner, transport, _ = anthropic_planner(response)
    assert type(planner.explain(request)) is ExplainOutput
    totals = transport.usage()
    assert totals.calls == 1 and totals.unknown_cost_calls == 1 and totals.estimated_usd == pytest.approx(worst)


def test_ac3_lm4_a_call_that_raised_counts_as_the_worst_case_and_is_not_retried():
    request = explain_from_plan_result()
    worst = B.worst_case_usd(PR.EXPLAIN_SYSTEM, json.dumps(explain_payload(request), ensure_ascii=False))
    planner, transport, factory = anthropic_planner(RuntimeError(SECRET))
    assert planner.explain(request) == StepFailure("explain", "api_error")
    assert len(factory.client.messages.calls) == 1                          # no retry
    assert transport.usage().estimated_usd == pytest.approx(worst) and transport.usage().unknown_cost_calls == 1


def test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization():
    """SPLN-AC4 as revised by CL-CONF-10 (decision-20261204-issue86-qda section 2.4): the program
    never makes a `SpendAuthorization` by itself (LM-4). In `src/` there is exactly one call, in
    `product/backend.py`, inside a function (importing the module makes none), and its only two
    arguments are the `cap_usd` and `reference` of the configuration's `planner` section
    (DD-CONF-2, DD-CONF-14 (2)); `app/` has none."""
    package_root = SRC_DIR / "moto_copilot"
    found = []
    for path in sorted(package_root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        inside = set()
        for function in ast.walk(tree):
            if isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
                inside.update(id(node) for statement in function.body for node in ast.walk(statement))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", None)
                if name == "SpendAuthorization":
                    found.append((path.relative_to(package_root).as_posix(), node, id(node) in inside))
    assert [(rel, in_function) for rel, _, in_function in found] == [("product/backend.py", True)], found
    call = found[0][1]
    assert call.keywords == [] and len(call.args) == 2
    assert all(isinstance(arg, ast.Attribute) for arg in call.args)
    assert [arg.attr for arg in call.args] == ["cap_usd", "reference"]
    app_dir = ROOT / "app"
    for path in sorted(app_dir.glob("*.py")) if app_dir.is_dir() else []:
        assert "SpendAuthorization" not in path.read_text(encoding="utf-8"), path.name


def test_ac3_lm7_the_usage_is_only_given_to_the_caller():
    planner, transport, _ = anthropic_planner(FakeResponse(reply_text("explain")))
    output = planner.explain(explain_from_plan_result())
    assert [f.name for f in dataclasses.fields(output)] == ["text", "cited_doc_ids"]
    assert type(transport.usage()) is B.UsageTotals
    assert repr(transport) == "AnthropicTransport(calls=1)"


def _worst_of_explain() -> float:
    text = json.dumps(explain_payload(explain_from_plan_result()), ensure_ascii=False)
    return B.worst_case_usd(PR.EXPLAIN_SYSTEM, text)


def test_r37_4_ii_two_transports_of_one_authorization_share_the_total():
    """R-37-4 (ii), CL-PLN-20: the R1 probe reversed. The first transport's call uses the
    authorization, so the second transport of the same object is refused before it sends."""
    worst = _worst_of_explain()
    authorization = auth(cap=1.5 * worst)                  # room for one worst case, not two
    first, second = Factory(RuntimeError("x")), Factory(FakeResponse(reply_text("explain")))
    one = AnthropicTransport(authorization, client_factory=first)
    two = AnthropicTransport(authorization, client_factory=second)
    assert LlmPlanner(one).explain(explain_from_plan_result()) == StepFailure("explain", "api_error")
    assert LlmPlanner(two).explain(explain_from_plan_result()) == StepFailure("explain", "budget")
    assert second.calls == [] and second.client.messages.calls == []
    assert one.usage() == two.usage() and two.usage().calls == 1
    # a transport made again later with the same object does not start from 0 either
    three = AnthropicTransport(authorization, client_factory=Factory(FakeResponse(reply_text("explain"))))
    assert LlmPlanner(three).explain(explain_from_plan_result()) == StepFailure("explain", "budget")
    assert B.ledger_for(authorization) is B.ledger_for(authorization)


def test_r37_4_ii_two_authorizations_have_independent_totals():
    """Two authorization objects, even with equal values, have two ledgers."""
    worst = _worst_of_explain()
    a, b = auth(cap=1.5 * worst), auth(cap=1.5 * worst)
    assert a == b and a is not b
    one = AnthropicTransport(a, client_factory=Factory(RuntimeError("x")))
    two = AnthropicTransport(b, client_factory=Factory(FakeResponse(reply_text("explain"))))
    assert LlmPlanner(one).explain(explain_from_plan_result()) == StepFailure("explain", "api_error")
    assert type(LlmPlanner(two).explain(explain_from_plan_result())) is ExplainOutput
    assert one.usage().unknown_cost_calls == 1 and two.usage().unknown_cost_calls == 0
    assert B.ledger_for(a) is not B.ledger_for(b)


def test_r37_4_iii_a_cost_above_its_estimate_stops_the_authorization():
    """R-37-4 (iii), CL-PLN-19 point 2: the usage of a call costs more than the worst case
    estimated before it; the cost is added as it is and the next call is `budget` with no new
    client and no call, even with a cap far from used up."""
    worst = _worst_of_explain()
    big = FakeUsage(input_tokens=10_000_000, output_tokens=0)          # 20 US$ > worst
    assert 10_000_000 / 1e6 * 2.00 > worst
    planner, transport, factory = anthropic_planner(FakeResponse(reply_text("explain"), usage=big),
                                                    FakeResponse(reply_text("explain")), cap=1000.0)
    assert type(planner.explain(explain_from_plan_result())) is ExplainOutput      # the reply itself is used
    totals = transport.usage()
    assert totals.stopped is True and totals.estimated_usd == pytest.approx(20.0)
    assert planner.explain(explain_from_plan_result()) == StepFailure("explain", "budget")
    assert len(factory.calls) == 1 and len(factory.client.messages.calls) == 1
    other = AnthropicTransport(auth(cap=1000.0), client_factory=Factory(FakeResponse(reply_text("explain"))))
    assert type(LlmPlanner(other).explain(explain_from_plan_result())) is ExplainOutput   # a new authorization


def test_r37_4_iii_a_cost_equal_to_its_estimate_does_not_stop():
    worst = _worst_of_explain()
    tokens_in = round((worst - 4096 / 1e6 * 10.00) / 2.00 * 1e6)       # the estimate's input tokens
    usage = FakeUsage(input_tokens=tokens_in - 1, output_tokens=4096)
    planner, transport, _ = anthropic_planner(FakeResponse(reply_text("explain"), usage=usage),
                                              FakeResponse(reply_text("explain")), cap=1000.0)
    assert type(planner.explain(explain_from_plan_result())) is ExplainOutput
    assert transport.usage().stopped is False
    assert type(planner.explain(explain_from_plan_result())) is ExplainOutput


def test_r37_2_a_ledger_is_only_given_by_ledger_for():
    with pytest.raises(TypeError):
        B.SpendLedger(None, auth())
    with pytest.raises(TypeError):
        B.ledger_for({"cap_usd": 3.0, "reference": "x"})


# ================================================================ AC(4): LM-5, stop reasons and errors

@pytest.mark.parametrize("stop_reason, reason", [("refusal", "refusal"), ("max_tokens", "truncated"),
                                                 ("stop_sequence", "unexpected_stop"),
                                                 ("tool_use", "unexpected_stop"), ("pause_turn", "unexpected_stop"),
                                                 ("model_context_window_exceeded", "unexpected_stop"),
                                                 (None, "unexpected_stop"), (123, "unexpected_stop"),
                                                 (["end_turn"], "unexpected_stop")])
@pytest.mark.parametrize("step", STEPS)
def test_ac4_lm5_each_stop_reason_other_than_end_turn(step, stop_reason, reason):
    planner, _, factory = anthropic_planner(FakeResponse(reply_text(step), stop_reason=stop_reason))
    assert call(planner, step) == StepFailure(step, reason)
    assert len(factory.client.messages.calls) == 1                          # no retry, no fallback


@pytest.mark.parametrize("model", ["claude-haiku-5-5", "claude-opus-5-5", "claude-sonnet-5-5-x", "", None, 5])
def test_ac4_lm5_a_response_of_another_model_is_model_mismatch(model):
    planner, _, _ = anthropic_planner(FakeResponse(reply_text("explain"), model=model))
    assert call(planner, "explain") == StepFailure("explain", "model_mismatch")


def test_ac4_lm5_model_mismatch_is_reported_even_with_a_refusal_stop():
    planner, _, _ = anthropic_planner(FakeResponse(reply_text("explain"), model="other", stop_reason="refusal"))
    assert call(planner, "explain") == StepFailure("explain", "model_mismatch")


@pytest.mark.parametrize("error", [RuntimeError(SECRET), ValueError(SECRET), ConnectionError(SECRET),
                                   TimeoutError(SECRET), Exception(SECRET)])
@pytest.mark.parametrize("step", STEPS)
def test_ac4_lm5_a_client_exception_is_api_error_and_its_message_is_not_kept(step, error):
    planner, transport, _ = anthropic_planner(error)
    result = call(planner, step)
    assert result == StepFailure(step, "api_error")
    assert [f.name for f in dataclasses.fields(result)] == ["step", "reason"]
    for text in (repr(result), str(result), repr(transport), repr(planner), repr(transport.usage())):
        assert "SECRET" not in text
    assert sys.exc_info() == (None, None, None)


def test_ac4_lm5_a_response_that_cannot_be_read_is_api_error():
    class Broken:
        usage = FakeUsage()

        @property
        def model(self):
            raise RuntimeError(SECRET)

    planner, _, _ = anthropic_planner(Broken())
    assert call(planner, "explain") == StepFailure("explain", "api_error")
    planner, _, _ = anthropic_planner(FakeResponse(content=42))
    assert call(planner, "explain") == StepFailure("explain", "api_error")
    planner, _, _ = anthropic_planner(FakeResponse(content=[FakeBlock("text", 42)]))
    assert call(planner, "explain") == StepFailure("explain", "api_error")


def test_ac4_lm5_thinking_blocks_are_skipped_and_text_blocks_are_joined():
    content = [FakeBlock("thinking", "考慮中 {\"text\": \"不是這個\"}"), FakeBlock("text", '{"text": "說明'),
               FakeBlock("text", '。"}')]
    planner, _, _ = anthropic_planner(FakeResponse(content=content))
    assert call(planner, "explain") == ExplainOutput("說明。")
    planner, _, _ = anthropic_planner(FakeResponse(content=[FakeBlock("thinking", "x")]))
    assert call(planner, "explain") == StepFailure("explain", "invalid_output")


@pytest.mark.parametrize("reason", TR.TRANSPORT_FAILURE_REASONS)
@pytest.mark.parametrize("step", STEPS)
def test_ac4_a_transport_failure_gives_its_reason(step, reason):
    transport = ScriptedTransport(TransportFailure(reason))
    assert call(LlmPlanner(transport), step) == StepFailure(step, reason)
    assert len(transport.sent) == 1


@pytest.mark.parametrize("reply", [None, 42, b"{}", StepFailure("explain", "refusal"), ["{}"],
                                   RuntimeError(SECRET)])
def test_ac4_a_transport_that_raises_or_returns_something_else_is_api_error(reply):
    transport = ScriptedTransport(reply)
    result = call(LlmPlanner(transport), "explain")
    assert result == StepFailure("explain", "api_error") and "SECRET" not in repr(result)


def test_ac4_a_transport_failure_changed_after_it_was_built_is_api_error():
    failure = TransportFailure("refusal")
    object.__setattr__(failure, "reason", "privacy_block")
    assert call(LlmPlanner(ScriptedTransport(failure)), "explain") == StepFailure("explain", "api_error")
    failure = TransportFailure("refusal")
    object.__delattr__(failure, "reason")
    assert call(LlmPlanner(ScriptedTransport(failure)), "explain") == StepFailure("explain", "api_error")
    with pytest.raises(ValueError):
        TransportFailure("invalid_output")


# ================================================================ AC(5): LM-2, reading the reply

@pytest.mark.parametrize("step", STEPS)
def test_ac5_lm2_json_with_text_before_and_after_is_read(step):
    text = "以下是結果：\n" + reply_text(step) + "\n以上。"
    transport = ScriptedTransport(text)
    result = call(LlmPlanner(transport), step)
    assert type(result) is {"understand": UnderstandOutput, "replan": ReplanOutput, "explain": ExplainOutput}[step]
    assert len(transport.sent) == 1


def test_ac5_lm2_the_outputs_are_the_planner_types_with_the_reply_values():
    u = call(LlmPlanner(ScriptedTransport(reply_text("understand"))), "understand")
    assert type(u) is UnderstandOutput and u.trip_type == "round_trip" and u.origin == T.PlaceChoice("SA-1")
    assert u.destination == T.DestinationChoice("LM-B", None) and u.via == (T.PlaceChoice("LM-A"),)
    assert u.break_requests == (T.PlannerBreakRequest(place="LM-A", direction="return", duration_min=20,
                                                      source_text="回程在合成山莊休息 20 分鐘"),)
    r = call(LlmPlanner(ScriptedTransport(reply_text("replan"))), "replan")
    assert r == ReplanOutput((T.ReplanChange(kind="add_break", checkpoint_id="RS-0a1b2c3d4e-CP02", to_duration_min=10),
                              T.ReplanChange(kind="remove_break", checkpoint_id="RS-0a1b2c3d4e-CP03",
                                             to_duration_min=None)))
    e = call(LlmPlanner(ScriptedTransport(reply_text("explain"))), "explain")
    assert e == ExplainOutput(EXPLAIN_REPLY["text"])


def test_ac5_c5_an_empty_proposal_is_a_well_formed_replan_output():
    assert call(LlmPlanner(ScriptedTransport('{"changes": []}')), "replan") == ReplanOutput(())


BAD_REPLIES = {
    "understand": [
        '{"trip_type": "round_trip", "trip_type": "one_way"}',                          # repeated key
        reply_text("understand").replace('"route_text": null', '"route_text": null, "route_text": null'),
        reply_text("understand").replace('"duration_min": 20', '"duration_min": NaN'),
        reply_text("understand").replace('"duration_min": 20', '"duration_min": 20.0'),
        reply_text("understand").replace('"duration_min": 20', '"duration_min": 601'),
        reply_text("understand").replace('"duration_min": 20', '"duration_min": true'),
        reply_text("understand").replace('"rest_policy": "default"', '"rest_policy": "maybe"'),
        reply_text("understand").replace('"via": [{"ref_id": "LM-A"}]', '"via": [{"ref_id": "LM-A", "lat": 1}]'),
        reply_text("understand").replace('"conflicts": []', '"conflicts": [{"field": "target_gpx_ref", '
                                                            '"free_text_value": "x"}]'),
        reply_text("understand", extra=1),                                              # an extra field
        json.dumps({k: v for k, v in UNDERSTAND_REPLY.items() if k != "refuel_requests"}),  # a missing field
        reply_text("understand", origin="SA-1"),                                        # a wrong type
    ],
    "replan": [
        '{"changes": [], "changes": []}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": NaN}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": Infinity}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": -Infinity}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": 1e999}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": 30.0}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": 0}]}',
        '{"changes": [{"kind": "change_break_duration", "checkpoint_id": "X", "to_duration_min": 601}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": "30"}]}',
        '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": null}]}',
        '{"changes": [{"kind": "remove_break", "checkpoint_id": "X", "to_duration_min": 30}]}',
        '{"changes": [{"kind": "move_break", "checkpoint_id": "X", "to_duration_min": null}]}',
        '{"changes": [{"kind": "remove_break", "checkpoint_id": "", "to_duration_min": null}]}',
        '{"changes": [{"kind": "remove_break", "checkpoint_id": "X"}]}',
        '{"changes": [{"kind": "remove_break", "checkpoint_id": "X", "to_duration_min": null, "note": "x"}]}',
        '{"changes": {}}',
        '{"changes": [], "reason": "x"}',
        '{"changes": [{"kind": "remove_break", "checkpoint_id": "X", "to_duration_min": null,'
        ' "kind": "add_refuel"}]}',
    ],
    "explain": [
        '{"text": "a", "text": "b"}',
        '{"text": ""}',
        '{"text": "' + "字" * 601 + '"}',
        '{"text": 5}',
        '{"text": null}',
        '{"text": "a", "extra": "b"}',
        '{"text": "a", "n": NaN}',
        '{}',
        '{"text": "a"} {"text": "b"}',                                                  # first { to last }
        "沒有 JSON",
        "} {",
        "",
        "[" * 5000 + "]" * 5000,
        '{"a": ' * 3000 + "1" + "}" * 3000,
        '{"text": "' + "\ud800" + '"}',
        '{"text": "\\ud800"}',
    ],
}


@pytest.mark.parametrize("step, text", [(s, t) for s in STEPS for t in BAD_REPLIES[s]])
def test_ac5_lm2_a_bad_reply_is_invalid_output_and_is_not_retried(step, text):
    transport = ScriptedTransport(text)
    assert call(LlmPlanner(transport), step) == StepFailure(step, "invalid_output")
    assert len(transport.sent) == 1


def test_ac5_lm2_an_invalid_reply_through_the_anthropic_transport_is_one_call():
    planner, transport, factory = anthropic_planner(FakeResponse('{"text": "a", "text": "b"}'))
    assert call(planner, "explain") == StepFailure("explain", "invalid_output")
    assert len(factory.client.messages.calls) == 1 and transport.usage().calls == 1


def test_r36_pln5_1_the_replan_schema_keeps_to_duration_min_1_to_600():
    change = PR.REPLAN_OUTPUT_SCHEMA["properties"]["changes"]["items"]
    then = change["allOf"][0]["then"]["properties"]["to_duration_min"]
    assert then == {"type": "integer", "minimum": 1, "maximum": 600}
    assert set(change["allOf"][0]["if"]["properties"]["kind"]["enum"]) == {"add_break", "change_break_duration"}
    for minutes in (1, 600):
        text = '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": %d}]}' % minutes
        assert type(call(LlmPlanner(ScriptedTransport(text)), "replan")) is ReplanOutput


def test_the_transport_reasons_are_the_step_failure_reasons_a_transport_can_give():
    assert set(TR.TRANSPORT_FAILURE_REASONS) == set(T.STEP_FAILURE_REASONS) - {"invalid_output", "privacy_block"}


def test_ac5_lm2_parse_reply_refuses_repeated_keys_nan_and_infinity_directly():
    good = '{"changes": [{"kind": "add_break", "checkpoint_id": "X", "to_duration_min": 5}]}'
    assert S.parse_reply("前 " + good + " 後", "replan") == json.loads(good)
    for constant in ("NaN", "Infinity", "-Infinity", "1e400"):
        assert S.parse_reply(good.replace("5}", constant + "}"), "replan") is None, constant
    assert S.parse_reply('{"text": "a", "text": "a"}', "explain") is None
    assert S.parse_reply(None, "explain") is None
    # integers must be JSON integers already in the schema check (not only in the planner types)
    assert S.parse_reply(good.replace("5}", "5.0}"), "replan") is None
    assert S.parse_reply(good.replace("5}", "true}"), "replan") is None
    with pytest.raises(ValueError):
        S.parse_reply(good, "other")


def test_ac5_lm2_the_output_schemas_are_closed_at_every_level():
    def objects(schema):
        if isinstance(schema, dict):
            if schema.get("type") == "object":
                yield schema
            for v in schema.values():
                yield from objects(v)
        elif isinstance(schema, list):
            for v in schema:
                yield from objects(v)

    for schema in (PR.UNDERSTAND_OUTPUT_SCHEMA, PR.REPLAN_OUTPUT_SCHEMA, PR.EXPLAIN_OUTPUT_SCHEMA,
                   PR.UNDERSTAND_INPUT_SCHEMA, PR.REPLAN_INPUT_SCHEMA, PR.EXPLAIN_INPUT_SCHEMA):
        found = list(objects(schema))
        assert found
        for obj in found:
            assert obj["additionalProperties"] is False and sorted(obj["required"]) == sorted(obj["properties"])


def test_ac5_lm2_a_changed_public_schema_does_not_change_what_is_accepted(monkeypatch):
    monkeypatch.setitem(PR.EXPLAIN_OUTPUT_SCHEMA["properties"]["text"], "maxLength", 1)
    assert call(LlmPlanner(ScriptedTransport('{"text": "長一點的說明。"}')), "explain") == ExplainOutput("長一點的說明。")


# ================================================================ AC(6): LM-6, the check before sending (S22)

LEAKS = ["24.1234, 120.5678", "120.5678 24.1234", "距離 120.123456 公里", "ride.gpx", "RIDE.GPX",
         "/home/rider", "去程 /tmp/a 休息", "C:\\Users\\x", "\\\\server\\share", "ｒｉｄｅ．ｇｐｘ",
         "２４．１２３４，１２０．５６７８"]
HIDDEN_LEAKS = ["24.1234\u200b, 120.5678", "24.1234★, 120.5678", "120.12\u0301345", "ride.g\u200bpx",
                "ride.g★px", "x \u200b/home/x", "x \u200bC:\\a", "x 🏍/tmp/a", "12.3\u200d4567"]


@pytest.mark.parametrize("leak", LEAKS + HIDDEN_LEAKS)
def test_ac6_lm6_text_problem_on_both_views(leak):
    assert PV.text_problem(leak) is True
    assert PV.outgoing_problem({"label": leak}) is True
    assert PV.outgoing_problem({"x": [{"y": ["ok", leak]}]}) is True


@pytest.mark.parametrize("leak", HIDDEN_LEAKS)
def test_r33_pln5_1_the_hidden_leaks_are_caught_only_by_the_second_view(leak):
    normalized = __import__("unicodedata").normalize("NFKC", leak)
    first = (plan.has_coordinate_pair(normalized) or guard.has_high_precision_decimal(normalized)
             or plan.has_gpx_name(normalized) or any(plan.starts_like_path(p) for p in normalized.split()))
    assert not first
    assert PV.text_problem(leak)


@pytest.mark.parametrize("text", ["台 9 線", "國道 3 號", "11/28 出發", "去/回", "84.0", "12.3", "330", "00",
                                  "08:15", "2026-11-21", "加油站（RS-0a1b2c3d4e-CP03）", "台 9 線 🏍 出發",
                                  "合成山莊", "R4_NO_SOURCE", "120.1234", "1.2345", ""])
def test_ac6_lm6_ordinary_text_passes(text):
    assert PV.text_problem(text) is False


def test_cl_pln_9_composed_accents_and_other_scripts_are_a_known_limit():
    """CL-PLN-9: file names and paths are recognized in their ASCII writing only. These pass LM-6
    (the known limit of SPEC-001 7.12 item 5, stated in the module text); the test records it."""
    for text in ("ride.g\u0301px", "C\u0301:\\synthetic\\x", "ride.gрх"):   # р, х: Cyrillic
        assert PV.text_problem(text) is False
    doc = PV.__doc__
    assert "CL-PLN-9" in doc and "U+0301" in doc and "another writing system" in doc


@pytest.mark.parametrize("key", sorted(PV.FORBIDDEN_KEYS))
def test_ac6_lm6_every_forbidden_key_is_refused_anywhere(key):
    assert PV.outgoing_problem({key: 1}) is True
    assert PV.outgoing_problem({"a": [{"b": {key: "x"}}]}) is True
    assert PV.outgoing_problem({key.upper(): None}) is True
    wide = "".join(chr(ord(ch) + 0xFEE0) if "a" <= ch <= "z" else ch for ch in key)   # full-width letters
    assert PV.outgoing_problem({wide: None}) is True


def test_ac6_lm6_the_forbidden_keys_are_lm6s_list():
    assert PV.FORBIDDEN_KEYS == frozenset(pln3.FORBIDDEN_KEYS) == frozenset(
        ("lat", "lon", "lng", "latitude", "longitude", "points", "shape", "polyline", "end_lat", "end_lon",
         "trip_ids", "tracks", "path", "file"))


@pytest.mark.parametrize("value", [object(), b"bytes", {1: "x"}, {"a": {1, 2}}, math.nan, math.inf,
                                   type("S", (str,), {})("x")])
def test_ac6_lm6_what_is_not_plain_json_is_refused(value):
    assert PV.outgoing_problem({"a": value}) is True


def test_ac6_lm6_only_a_dict_payload_is_checked_and_deep_nesting_is_refused():
    assert PV.outgoing_problem(["x"]) is True and PV.outgoing_problem("x") is True
    deep = current = {}
    for _ in range(100):
        current["a"] = {}
        current = current["a"]
    assert PV.outgoing_problem(deep) is True
    assert PV.outgoing_problem({"a": {"b": ["c", 1, 2.5, True, None]}}) is False
    with pytest.raises(TypeError) as info:
        PV.text_problem(SECRET.encode())
    assert "SECRET" not in str(info.value)


def _understand_with_vocabulary(option: PlaceOption) -> UnderstandInput:
    return understand_input(vocabulary=VOCAB_OPTIONS + (option,))


LEAKY_REQUESTS = {
    "free text coordinates": lambda: understand_input(free_text="從合成湖 24.1234, 120.5678 出發"),
    "free text decimal": lambda: understand_input(free_text="合成湖 120.123456"),
    "free text gpx": lambda: understand_input(free_text="照 ride.gpx 走"),
    "free text path": lambda: understand_input(free_text="去程 /home/rider/a 休息"),
    "free text drive": lambda: understand_input(free_text="C:\\rider\\x"),
    "free text hidden": lambda: understand_input(free_text="合成湖 24.1234\u200b, 120.5678"),
    "vocabulary name": lambda: _understand_with_vocabulary(PlaceOption("LM-X", "landmark", "24.1234, 120.5678")),
    "vocabulary alias": lambda: _understand_with_vocabulary(PlaceOption("LM-X", "landmark", "合成站",
                                                                        aliases=("/home/x",))),
    "road entry": lambda: _understand_with_vocabulary(PlaceOption("RD-X", "road", "合成路線",
                                                                  entries=(("RD-X-N", "a.gpx"),))),
    "anchor name": lambda: understand_input(anchor=PlaceOption("SA-9", "start_anchor", "合成★.gpx")),
    "checkpoint label": lambda: replan_input(label="合成站 25.0331 121.5654"),
    "checkpoint label hidden": lambda: replan_input(label="合成站 ride.g\u200bpx"),
    "deadline label": lambda: replan_input(deadline_label="\\\\server\\x"),
    "road name": lambda: explain_from_plan_result(road_names=("台 9 線", "RIDE.GPX")),
    "refuel name": lambda: explain_from_plan_result(refuel_names=("C:\\a",)),
}


@pytest.mark.parametrize("name", sorted(LEAKY_REQUESTS))
def test_ac6_lm6_s22_a_leaky_input_is_privacy_block_and_nothing_is_sent(name):
    request = LEAKY_REQUESTS[name]()
    step = {UnderstandInput: "understand", ReplanInput: "replan", ExplainInput: "explain"}[type(request)]
    transport = ScriptedTransport()
    assert getattr(LlmPlanner(transport), step)(request) == StepFailure(step, "privacy_block")
    assert transport.sent == []
    planner, transport, factory = anthropic_planner(FakeResponse(reply_text(step)))
    assert getattr(planner, step)(request) == StepFailure(step, "privacy_block")
    assert factory.calls == [] and factory.client.messages.calls == [] and transport.usage().calls == 0


@pytest.mark.parametrize("step", STEPS)
def test_ac6_lm6_an_extra_or_forbidden_key_is_privacy_block_by_the_whitelist(monkeypatch, step):
    """The whitelist (input schema) refuses any field LM-9 does not list, a forbidden key or not;
    `outgoing_problem` refuses a forbidden key on its own."""
    build = S._BUILD[step]
    for extra in ({"note": "合成"}, {"lat": 0.5}, {"tracks": []}):
        monkeypatch.setitem(S._BUILD, step, lambda r, extra=extra: {**build(r), **extra})
        transport = ScriptedTransport()
        assert call(LlmPlanner(transport), step) == StepFailure(step, "privacy_block")
        assert transport.sent == []
    monkeypatch.setitem(S._BUILD, step, build)
    payload = build(request_of(step))
    assert PV.outgoing_problem(payload) is False
    assert PV.outgoing_problem({**payload, "lat": 0.5}) is True


def test_ac6_lm6_an_input_changed_after_it_was_built_is_checked_again():
    request = replan_input()
    object.__setattr__(request.checkpoints[1], "label", "24.1234, 120.5678")
    transport = ScriptedTransport()
    assert LlmPlanner(transport).replan(request) == StepFailure("replan", "privacy_block")
    request = replan_input()
    object.__setattr__(request.checkpoints[1], "label", object())        # not a str
    assert LlmPlanner(transport).replan(request) == StepFailure("replan", "privacy_block")
    request = replan_input()
    object.__delattr__(request.checkpoints[1], "label")                  # a deleted field
    assert LlmPlanner(transport).replan(request) == StepFailure("replan", "privacy_block")
    request = understand_input()
    object.__setattr__(request.form, "start_fuel_pct", math.nan)          # not JSON
    assert LlmPlanner(transport).understand(request) == StepFailure("understand", "privacy_block")
    assert transport.sent == []


LM6_FUNCTIONS = ("has_coordinate_pair", "has_gpx_name", "starts_like_path", "has_high_precision_decimal")
ONLY_ONE = {"has_coordinate_pair": "24.1234, 120.5678", "has_gpx_name": "a.gpx", "starts_like_path": "/home/x",
            "has_high_precision_decimal": "120.123456"}


def test_r29_pln5_1_lm6_uses_the_plan_and_guard_functions_themselves():
    """R-29-PLN5-1: the coordinate, `.gpx` and path checks are `plan.has_coordinate_pair`,
    `plan.has_gpx_name`, `plan.starts_like_path`, and `guard.has_high_precision_decimal`."""
    assert PV.has_coordinate_pair is plan.has_coordinate_pair
    assert PV.has_gpx_name is plan.has_gpx_name
    assert PV.starts_like_path is plan.starts_like_path
    assert PV.has_high_precision_decimal is guard.has_high_precision_decimal
    for name, sample in ONLY_ONE.items():                    # each sample is caught by one function only
        assert [n for n in LM6_FUNCTIONS if (getattr(plan, n, None) or getattr(guard, n))(sample)] == [name]


@pytest.mark.parametrize("name", LM6_FUNCTIONS)
def test_r29_pln5_1_replacing_one_function_in_privacy_changes_the_result(monkeypatch, name):
    """No second copy: with the one function replaced by `False`, the sample only it catches passes."""
    sample = ONLY_ONE[name]
    assert PV.text_problem(sample) is True
    monkeypatch.setattr(PV, name, lambda text: False)
    assert PV.text_problem(sample) is False


def test_r29_r33_pln5_1_privacy_has_no_second_copy_of_the_checks():
    """No regular expression, no category list and no `.gpx` literal in `privacy.py`; the second
    view is `planner.guard._without_hidden` itself (R-33-PLN5-1, C-12 of #33), and `guard` keeps
    it private."""
    source = (LLM_DIR / "privacy.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    names = pln2._imports(source, "moto_copilot.planner.llm.privacy")
    assert "re" not in names and not any(n.startswith("re.") for n in names)
    constants = _code_constants(tree)
    assert not {"Cf", "Co", "Cn", "Mn", "Mc", "Me", "Sm", "Sc", "Sk", "So", ".gpx", "/", "\\"} & set(constants)
    assert PV._without_hidden is guard._without_hidden
    assert "_without_hidden" not in guard.__all__ and "_without_hidden" not in planner_package.__all__
    assert {"moto_copilot.planner.guard._without_hidden", "moto_copilot.planner.guard.has_high_precision_decimal",
            "moto_copilot.plan.has_coordinate_pair", "moto_copilot.plan.has_gpx_name",
            "moto_copilot.plan.starts_like_path"} <= set(names)


@pytest.mark.parametrize("step", STEPS)
def test_s22_everything_sent_passes_lm6_and_the_whitelist(step):
    transport = ScriptedTransport(reply_text(step))
    call(LlmPlanner(transport), step)
    (payload,) = sent_payloads(transport)
    assert PV.outgoing_problem(payload) is False
    assert S._valid(S._INPUT[step], payload)


@pytest.mark.parametrize("fuel", [12.345678, 33.333333333333336, 0.12345, 99.99999])
def test_r37_3_a_number_with_5_or_more_decimals_is_privacy_block(fuel):
    """R-37-4 (iv), CL-PLN-21: the whole JSON text is checked too, so a number is checked in its
    written form; nothing is rounded, nothing is sent."""
    transport = ScriptedTransport(reply_text("understand"))
    assert LlmPlanner(transport).understand(understand_input(start_fuel_pct=fuel)) == StepFailure(
        "understand", "privacy_block")
    assert transport.sent == []
    planner, anthropic, factory = anthropic_planner(FakeResponse(reply_text("understand")))
    assert planner.understand(understand_input(start_fuel_pct=fuel)) == StepFailure("understand", "privacy_block")
    assert factory.calls == [] and anthropic.usage().calls == 0


@pytest.mark.parametrize("fuel", [50, 50.5, 12.3456, 0, 100, 0.0])
def test_r37_3_ordinary_numbers_are_sent_unchanged(fuel):
    transport = ScriptedTransport(reply_text("understand"))
    assert type(LlmPlanner(transport).understand(understand_input(start_fuel_pct=fuel))) is UnderstandOutput
    (payload,) = sent_payloads(transport)
    assert payload["form"]["start_fuel_pct"] == fuel and type(payload["form"]["start_fuel_pct"]) is type(fuel)


def test_r37_7_the_serialized_text_check_is_serialized_problem_on_the_json_text(monkeypatch):
    """R-37-7 (CL-PLN-22): the serialized check is `privacy.serialized_problem`, on the exact JSON
    text that would be sent (`json.dumps(payload, ensure_ascii=False, allow_nan=False)`); `steps`
    no longer applies `text_problem` to it."""
    seen = []
    real = S.serialized_problem

    def spy(text):
        seen.append(text)
        return real(text)

    monkeypatch.setattr(S, "serialized_problem", spy)
    transport = ScriptedTransport(reply_text("explain"))
    LlmPlanner(transport).explain(explain_from_plan_result())
    (_, sent), = transport.sent
    assert seen == [sent] and sent == json.dumps(json.loads(sent), ensure_ascii=False, allow_nan=False)
    assert not hasattr(S, "text_problem")
    monkeypatch.setattr(S, "serialized_problem", lambda text: True)
    transport = ScriptedTransport(reply_text("explain"))
    assert LlmPlanner(transport).explain(explain_from_plan_result()) == StepFailure("explain", "privacy_block")
    assert transport.sent == []


def test_r37_7_serialized_problem_is_only_the_two_number_predicates_on_both_views(monkeypatch):
    """CL-PLN-22: `plan.has_coordinate_pair` and `guard.has_high_precision_decimal`, on the NFKC
    text and on the view without the GD-7 categories; no `.gpx` and no path check."""
    assert PV.serialized_problem('{"a": 12.345678}') is True
    assert PV.serialized_problem('{"a": "x"} 24.1234, 120.5678') is True
    assert PV.serialized_problem('{"a": "x"} 24.1234\u200b, 120.5678') is True        # second view
    assert PV.serialized_problem('{"a": "x"} 12.34\u200b567') is True                 # second view
    for text in ('{"a": "ride.gpx"}', '{"a": "去 \\"合成湖\\" 休息"}', '{"a": "x \\n/home/x"}',
                 '{"a": "C:\\\\x"}', '{"a": 12.3456, "b": 50.5}'):
        assert PV.serialized_problem(text) is False, text
    for name in ("has_coordinate_pair", "has_high_precision_decimal"):
        with monkeypatch.context() as m:
            m.setattr(PV, name, lambda text: False)
            sample = '{"a": 12.345678}' if name == "has_high_precision_decimal" else '{"a": "x"} 24.1234, 120.5678'
            assert PV.serialized_problem(sample) is False, name
    with pytest.raises(TypeError):
        PV.serialized_problem(b"x")


@pytest.mark.parametrize("text", ['去 "合成湖" 休息', "第一段\n第二段", "去合成湖 \n休息", "去合成湖 \x01休息",
                                  "去合成湖\t 休息", '去"合成湖"休息', "去合成湖\\休息"])
def test_r37_8_quotes_line_breaks_and_backslashes_in_the_trip_description_are_sent(text):
    """R-37-8: a trip description with a quote, a line break, or a quote or backslash after white
    space is sent as written (the JSON escapes are not taken for paths)."""
    transport = ScriptedTransport(reply_text("understand"))
    assert type(LlmPlanner(transport).understand(understand_input(free_text=text))) is UnderstandOutput
    (payload,) = sent_payloads(transport)
    assert payload["free_text"] == text


@pytest.mark.parametrize("text", ["照 ride.gpx 走", "去程 /home/x 休息", "從合成湖 24.1234, 120.5678 出發",
                                  "C:\\rider\\x", "去合成湖 \\ 休息", "x \\\\server\\share"])
def test_r37_8_gpx_paths_and_coordinates_in_a_string_are_still_refused_field_by_field(text):
    """R-37-8: the full check of every string field (`outgoing_problem`) is unchanged."""
    transport = ScriptedTransport()
    assert LlmPlanner(transport).understand(understand_input(free_text=text)) == StepFailure(
        "understand", "privacy_block")
    assert transport.sent == []
    assert PV.outgoing_problem(understand_payload(understand_input(free_text=text))) is True


def test_r37_8_a_path_in_quotes_is_the_known_limit_of_paths_stuck_to_other_text():
    """A path right after an ASCII quote (`"/home/x"`) is not a piece that starts like a path, so the
    field check passes it, as GD-5 and V-9 do: the known limit of paths stuck to other text or in
    brackets (decision-20261121-issue33-qda 2.3, R-33-DOC-1). The serialized check does not cover
    it (CL-PLN-22); recorded here."""
    text = '去 "/home/x" 休息'
    assert PV.text_problem(text) is False and guard.check_free_text(text) == ()
    assert PV.outgoing_problem(understand_payload(understand_input(free_text=text))) is False


def test_r37_8_a_fuel_value_with_6_decimals_is_still_privacy_block():
    transport = ScriptedTransport(reply_text("understand"))
    assert LlmPlanner(transport).understand(understand_input(start_fuel_pct=12.345678)) == StepFailure(
        "understand", "privacy_block")
    assert transport.sent == []
    assert PV.outgoing_problem(understand_payload(understand_input(start_fuel_pct=12.345678))) is False


def test_s22_the_system_prompts_pass_lm6():
    for prompt in (PR.UNDERSTAND_SYSTEM, PR.REPLAN_SYSTEM, PR.EXPLAIN_SYSTEM):
        assert PV.text_problem(prompt) is False


# ================================================================ C-9 of #36: PLN-4's ReplanInput through the real LM-6

def test_c9_pln4_replan_input_passes_the_real_lm6_and_reaches_the_transport(tmp_path):
    """The ReplanInput that `planner.replan.plan_rounds` builds (synthetic round trip of
    tests/test_planner_pln3.py) goes through `LlmPlanner` with the real LM-6 and is sent; a valid
    reply reaches PLN-4 as a proposal (C-4: PLN-2 types)."""
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    prepared = pln3.prepared_of(resolved)
    cp = pln4.cps(prepared)
    breaks, stops = pln4._base_arrangement(prepared)
    reply = json.dumps({"changes": [{"kind": "add_refuel", "checkpoint_id": cp["fs_both_out"],
                                     "to_duration_min": None}]})
    transport = ScriptedTransport(reply, TransportFailure("refusal"))
    result = pln4.go(prepared, LlmPlanner(transport), rule3=pln4.all_infeasible(), breaks=breaks,
                     refuel_stops=stops)
    assert len(transport.sent) == 2 and result.stop_reason == "no_valid_change"
    for system, text in transport.sent:
        assert system == PR.REPLAN_SYSTEM
        payload = json.loads(text)
        assert PV.outgoing_problem(payload) is False and S._valid(S._INPUT["replan"], payload)
        _, segments, _ = prepared.records()
        assert not any(repr(s[k]) in text for s in segments for k in ("end_lat", "end_lon") if abs(s[k]) > 1e-5)
    records = result.round_records()
    assert [c["kind"] for c in records[1]["changes"]] == ["add_refuel"]
    assert records[1]["changes"][0]["checkpoint_id"] == cp["fs_both_out"]


@pytest.mark.parametrize("reply, stop", [('{"changes": []}', "not_materially_different"),
                                         (TransportFailure("refusal"), "no_valid_change"),
                                         ("not json", "no_valid_change"),
                                         (RuntimeError(SECRET), "no_valid_change")])
def test_c4_c5_pln4_ends_as_its_ticket_says_with_the_llm_step(tmp_path, reply, stop):
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    prepared = pln3.prepared_of(resolved)
    transport = ScriptedTransport(reply)
    result = pln4.go(prepared, LlmPlanner(transport), rule3=pln4.all_infeasible())
    assert result.stop_reason == stop and len(transport.sent) == 1
    assert "SECRET" not in repr(result)


# ================================================================ UNDERSTAND with PLN-2's interpret (E-8)

def test_understand_output_is_read_by_pln2_interpret_and_the_clarification_passes_e8():
    transport = ScriptedTransport(reply_text("understand", break_requests=[
        {"place": "LM-C", "direction": None, "duration_min": None, "source_text": "在合成寺休息"}]))
    output = LlmPlanner(transport).understand(understand_input())
    assert type(output) is UnderstandOutput
    result = U.interpret(output, form=pln2.form(), vocabulary=pln2.VOCAB, profile=pln2.profile(),
                         request_id="REQ-pln5-1")
    pln2.clar(result)                                      # E-8: plan.validate_plan_response(...) == []


def test_understand_a_turnaround_via_code_is_invalid_output_in_interpret():
    """CL-PLN-12: `turnaround` is not a place code, so the shape passes here and UN-1 refuses it."""
    transport = ScriptedTransport(reply_text("understand", via=[{"ref_id": "turnaround"}]))
    output = LlmPlanner(transport).understand(understand_input())
    assert type(output) is UnderstandOutput
    assert U.interpret(output, form=pln2.form(), vocabulary=pln2.VOCAB, profile=pln2.profile(),
                       request_id="REQ-pln5-2") == StepFailure("understand", "invalid_output")


# ================================================================ AC(7): LM-9, the input builders

UNDERSTAND_KEYS = {"free_text", "form", "vocabulary", "start_anchor"}
FORM_KEYS = {"trip_type", "plan_date", "earliest_departure", "latest_arrival", "start_fuel_pct", "has_target_gpx"}
OPTION_KEYS = {"ref_id", "kind", "name", "aliases", "entries"}
REPLAN_KEYS = {"round_index", "trip_type", "deadline_label", "candidates", "checkpoints", "breaks", "refuel_stops",
               "refuel_duration_min"}
EXPLAIN_KEYS = {"plan_status", "departure", "eta_typ", "eta_safe", "time_limit", "margin_min", "distance_km",
                "road_names", "refuel_names", "unknown_rules", "deadline_label", "trip_type_label"}


def test_ac7_lm9_the_understand_input_has_only_the_listed_fields():
    payload = understand_payload(understand_input())
    assert set(payload) == UNDERSTAND_KEYS and set(payload["form"]) == FORM_KEYS
    assert payload["free_text"] == pln2.TEXT
    assert [set(o) for o in payload["vocabulary"]] == [OPTION_KEYS] * 4
    road = payload["vocabulary"][3]
    assert road["entries"] == [{"ref_id": "RD-1-N", "name": "合成公路北口"}, {"ref_id": "RD-1-S", "name": "合成公路南口"}]
    assert payload["vocabulary"][0]["aliases"] == ["山莊"]
    assert payload["start_anchor"] == {"ref_id": "SA-1", "name": "合成出發錨點"}
    assert understand_payload(understand_input(anchor=None))["start_anchor"] is None
    assert S._valid(S._INPUT["understand"], payload)


def test_ac7_lm9_the_replan_input_from_pln4_has_only_the_listed_fields(tmp_path):
    """Made by PLN-4 from a synthetic round trip (the RP-7 parts of a PlanResult's rounds)."""
    resolved = pln3.routing_resolved(tmp_path, "round_trip")
    prepared = pln3.prepared_of(resolved)
    breaks, stops = pln4._base_arrangement(prepared)
    scripted = pln4.ScriptedPlanner(StepFailure("replan", "refusal"))
    pln4.go(prepared, scripted, rule3=pln4.all_infeasible(), breaks=breaks, refuel_stops=stops)
    (request,) = scripted.requests
    payload = replan_payload(request)
    assert set(payload) == REPLAN_KEYS
    assert {frozenset(c) for c in payload["candidates"]} == {
        frozenset({"departure", "plan_status", "fail_rules", "unknown_rules", "eta_safe_end"})}
    assert {frozenset(r) for c in payload["candidates"] for r in c["fail_rules"] + c["unknown_rules"]} <= {
        frozenset({"rule_id", "reason_code"})}
    assert {frozenset(c) for c in payload["checkpoints"]} == {
        frozenset({"checkpoint_id", "kind", "label", "leg", "distance_km"})}
    assert {frozenset(b) for b in payload["breaks"]} == {
        frozenset({"checkpoint_id", "duration_min", "purpose", "origin", "changeable"})}
    assert {frozenset(s) for s in payload["refuel_stops"]} == {frozenset({"checkpoint_id", "origin", "changeable"})}
    assert payload["checkpoints"] == [dataclasses.asdict(c) for c in request.checkpoints]
    assert payload["breaks"] == [dataclasses.asdict(b) for b in request.breaks]
    assert S._valid(S._INPUT["replan"], payload) and PV.outgoing_problem(payload) is False


def test_ac7_lm9_the_explain_input_from_plan_result_parts_has_only_the_listed_fields():
    request = explain_from_plan_result()
    payload = explain_payload(request)
    assert set(payload) == EXPLAIN_KEYS
    assert payload["unknown_rules"] == [{"rule_id": 4, "reason_code": "R4_NO_SOURCE"}]
    assert (payload["departure"], payload["eta_typ"], payload["eta_safe"], payload["time_limit"]) == (
        "08:15", "11:00", "11:30", "17:00")
    assert payload["distance_km"] == "84.0" and payload["deadline_label"] == "最晚回到出發點時間"
    assert S._valid(S._INPUT["explain"], payload)


def test_r32_pln5_2_the_explain_builder_keeps_the_cl_pln_4_lists_as_given():
    roads = ("330", "1", "00", "84.0", "台 9 線", "合成公路")
    fuel = (plan.texts.checkpoint_label(None, "fuel_station", "RS-0a1b2c3d4e-CP03"), "合成站")
    assert fuel[0] == "加油站（RS-0a1b2c3d4e-CP03）"
    transport = ScriptedTransport(reply_text("explain"))
    LlmPlanner(transport).explain(explain_from_plan_result(road_names=roads, refuel_names=fuel))
    (payload,) = sent_payloads(transport)
    assert payload["road_names"] == list(roads) and payload["refuel_names"] == list(fuel)
    empty = explain_payload(explain_from_plan_result(road_names=(), refuel_names=()))
    assert empty["road_names"] == [] and empty["refuel_names"] == []


@pytest.mark.parametrize("build", [understand_payload, replan_payload, explain_payload])
def test_ac7_the_builders_take_only_their_type_and_echo_nothing(build):
    with pytest.raises(TypeError) as info:
        build(SECRET)
    assert "SECRET" not in str(info.value) and info.value.__context__ is None and info.value.__cause__ is None


def test_r34_pln45_1_the_llm_part_defines_no_second_copy_of_the_planner_types():
    names = {"UnderstandInput", "UnderstandForm", "UnderstandOutput", "PlaceChoice", "DestinationChoice",
             "PlannerBreakRequest", "PlannerConflict", "ReplanInput", "ReplanCandidate", "ReplanCheckpoint",
             "ReplanBreak", "ReplanRefuelStop", "ReplanChange", "ReplanOutput", "ExplainInput", "ExplainOutput",
             "RuleCode", "StepFailure"}
    for filename in LLM_FILES:
        tree = ast.parse((LLM_DIR / filename).read_text(encoding="utf-8"))
        assert not names & {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}, filename
    for name in ("UnderstandInput", "UnderstandOutput", "ReplanInput", "ReplanOutput", "ExplainInput",
                 "ExplainOutput", "StepFailure"):
        assert getattr(S, name) is getattr(T, name)


# ================================================================ AC(8): LM-10, the prompts

COMMON_ELEMENTS = ("單一 Planner", "所有數字", "都由工具與主程式計算", "只使用輸入中給的代號、名稱與數值",
                   "不自行產生地點、座標或數字", "引文必須逐字複製行程描述的原文片段", "休息長度一律以整數分鐘表示",
                   "不猜測輸入沒有寫的資訊", "以 null 表示", "只輸出一個 JSON 物件", "符合下面所附的 JSON Schema")
STEP_ELEMENTS = {
    "understand": ("turnaround 只表示折返點", "地點一律以 vocabulary 或 start_anchor 的 ref_id 表示",
                   "同一個途經點不重複列出", "1 到 600 的整數分鐘"),
    "replan": ("outbound 包含折返點本身", "return 從折返點之後開始", "休息長度以整數分鐘表示",
               "to_duration_min 是 1 到 600 的整數", "只改動 changeable 為 true 的休息與加油停留"),
    "explain": ("不寫狀態以外的結論", "不得把保守估計稱為 P90 或任何百分位數", "不得把降雨機率的提醒寫成官方警特報",
                "不得與 Google Maps 或一般導航比較準確度",
                # R-32-PLN5-1
                "所有數字以輸入中給的字串原樣寫出", "時間 HH:MM、分鐘、公里、百分比都照輸入的格式", "使用 ASCII 數字",
                "不加正負號，不加千分位", "不寫輸入沒有的數字，包括序號與次數", "道路名稱只從 road_names 原樣複製",
                "不使用零寬字元", "其他文字系統的數字",
                # R-32-PLN5-2
                "加油站只從 refuel_names 原樣複製（含「加油站（…）」的括號）", "不單獨寫識別碼",
                "以數字開頭或結尾的名稱，前後要有「、」「，」「；」「：」「。」或「」（）",
                "只有數字與標點的道路名稱，只能寫在「：」或「、」之後，「、」或「。」之前", "清單以「、」分隔",
                "名稱後面不接單位或量詞"),
}
PROMPT = {"understand": PR.UNDERSTAND_SYSTEM, "replan": PR.REPLAN_SYSTEM, "explain": PR.EXPLAIN_SYSTEM}
OUTPUT_SCHEMA = {"understand": PR.UNDERSTAND_OUTPUT_SCHEMA, "replan": PR.REPLAN_OUTPUT_SCHEMA,
                 "explain": PR.EXPLAIN_OUTPUT_SCHEMA}


@pytest.mark.parametrize("step", STEPS)
def test_ac8_lm10_each_prompt_has_the_listed_elements_and_the_full_schema(step):
    prompt = PROMPT[step]
    assert type(prompt) is str
    for element in COMMON_ELEMENTS + STEP_ELEMENTS[step]:
        assert element in prompt, element
    marker = "輸出的 JSON Schema：\n"
    assert prompt.count(marker) == 1
    assert json.loads(prompt.split(marker, 1)[1]) == OUTPUT_SCHEMA[step]     # the full text, at the end


def test_ac8_lm10_the_prompts_are_traditional_chinese_constants():
    for prompt in PROMPT.values():
        han = sum(1 for ch in prompt if "\u4e00" <= ch <= "\u9fff")
        assert han > 150
        assert not set("这们说时间数据输选择") & set(prompt)          # simplified-only characters


EXPLAIN_NEGATIVE_RULES = ("- eta_safe 是保守估計，不得把保守估計稱為 P90 或任何百分位數",
                          "- 不得把降雨機率的提醒寫成官方警特報", "- 不得與 Google Maps 或一般導航比較準確度")


@pytest.mark.parametrize("filename", LLM_FILES)
def test_ac8_e7_wording(filename):
    """E-7: a forbidden word may appear only in the three negative EXPLAIN rules LM-10 requires."""
    source = (LLM_DIR / filename).read_text(encoding="utf-8")
    assert con1._wording_violations(source, "\n".join(EXPLAIN_NEGATIVE_RULES)) == []
    lowered = source.lower()
    for phrase in ("percentile", "official warning", "more accurate", "only on your", "only on the user",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee", "已驗證", "驗證過"):
        assert phrase not in lowered, phrase
    assert all(rule[2:] in PR.EXPLAIN_SYSTEM for rule in EXPLAIN_NEGATIVE_RULES)


def test_ac8_e7_the_scanner_sees_the_explain_rules():
    """The scanner is not blind to the prompt: without the allowed rules it reports their words."""
    found = set(con1._wording_violations("X = " + repr(PR.EXPLAIN_SYSTEM), ""))
    assert found == {"Google", "P90", "百分位", "分位數", "警特報"}
    assert con1._wording_violations("X = " + repr(PR.UNDERSTAND_SYSTEM + PR.REPLAN_SYSTEM), "") == []


# ================================================================ AC(9), E-9: isolation, no log, no file

_NO_CHAIN = "moto_copilot.planner.llm._no_chain"   # R1-37-01: the package's one error exit
_FIXED = "moto_copilot.planner.llm._fixed"         # R2 6.1: the package's own fixed-message errors
_GUARDED = "moto_copilot.planner.llm._guarded"     # R2 6.1: the boundary on every public method
LLM_ALLOWED_PROJECT = {
    "__init__.py": (),
    "budget.py": (_NO_CHAIN, _FIXED, _GUARDED),
    "privacy.py": ("moto_copilot.plan.has_coordinate_pair", "moto_copilot.plan.has_gpx_name",
                   "moto_copilot.plan.starts_like_path", "moto_copilot.planner.guard._without_hidden",
                   "moto_copilot.planner.guard.has_high_precision_decimal", _NO_CHAIN, _FIXED),
    "prompts.py": ("moto_copilot.plan.schema", "moto_copilot.plan.tables", "moto_copilot.planner.types"),
    "steps.py": ("moto_copilot.planner.types", "moto_copilot.planner.llm.prompts", "moto_copilot.planner.llm.privacy",
                 "moto_copilot.planner.llm.transport", "moto_copilot.planner.llm.explain_kb", _NO_CHAIN, _FIXED,
                 _GUARDED),
    "transport.py": ("moto_copilot.planner.llm.budget", _NO_CHAIN, _FIXED, _GUARDED),
}
LLM_ALLOWED_OTHER = {
    "__init__.py": {"functools", "types"}, "budget.py": {"math", "dataclasses", "threading"}, "privacy.py": {"math", "unicodedata"},
    "prompts.py": {"json"}, "steps.py": {"copy", "json", "math", "jsonschema"},
    "transport.py": {"os", "dataclasses", "urllib.parse", "urllib.parse.urlsplit", "anthropic"},
}
CL_PLN_11_FORBIDDEN = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request",
                       "http.client", "socket", "ssl", "experiments", "moto_copilot.routing", "moto_copilot.routes",
                       "moto_copilot.pace", "moto_copilot.ingest")


def _llm_violations(filename: str, names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "__future__":
            continue
        if top == "moto_copilot":
            if not any(name == p or name.startswith(p + ".") for p in LLM_ALLOWED_PROJECT[filename]):
                bad.append(name)
        elif not any(name == p or name.startswith(p + ".") for p in LLM_ALLOWED_OTHER[filename]):
            bad.append(name)
    return bad


def test_e9_the_llm_import_checker_catches_what_it_must():
    source = ("import anthropic, httpx, logging, os\nfrom ..evaluate import evaluate_round\nfrom ...routing import x\n"
              "from .transport import AnthropicTransport\nimport json\n")
    names = pln2._imports(source, "moto_copilot.planner.llm.prompts")
    assert sorted(_llm_violations("prompts.py", names)) == sorted(
        ["anthropic", "httpx", "logging", "os", "moto_copilot.planner.evaluate.evaluate_round",
         "moto_copilot.routing.x", "moto_copilot.planner.llm.transport.AnthropicTransport"])


@pytest.mark.parametrize("filename", LLM_FILES)
def test_e9_ast_llm_modules_import_only_what_lm_allows_and_ac9_no_log_no_file(filename):
    """CL-PLN-11 point 1 and AC(9): the imports of each llm module; no `open`, file write,
    `logging` or `print`; the environment only in `transport.py` (LM-3)."""
    source = (LLM_DIR / filename).read_text(encoding="utf-8")
    names = pln2._imports(source, f"moto_copilot.planner.llm.{filename[:-3]}")
    assert _llm_violations(filename, names) == [], filename
    assert pln2._io_violations(source) == ([".environ"] if filename == "transport.py" else []), filename
    assert not any(n.split(".")[0] in ("logging", "pathlib", "io", "shutil", "tempfile", "dotenv") for n in names)


def test_e9_ast_anthropic_is_imported_only_inside_the_client_function():
    """DD-PLN-2, CL-PLN-11 point 3: the one `import anthropic` is inside `transport._sdk_client`."""
    places = []
    for filename in LLM_FILES:
        tree = ast.parse((LLM_DIR / filename).read_text(encoding="utf-8"))
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for node in ast.walk(fn):
                if isinstance(node, ast.Import) and any(a.name.split(".")[0] == "anthropic" for a in node.names):
                    places.append((filename, fn.name))
        top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        assert not any(isinstance(n, ast.Import) and any(a.name.startswith("anthropic") for a in n.names)
                       or isinstance(n, ast.ImportFrom) and (n.module or "").startswith("anthropic") for n in top)
    assert places == [("transport.py", "_sdk_client")]


def test_e9_nothing_outside_planner_llm_imports_it():
    """DD-PLN-2 as revised by CL-CONF-10 (decision-20261204-issue86-qda section 2.4): no module of
    `src/moto_copilot` outside `planner/llm/` imports `moto_copilot.planner.llm`, except
    `moto_copilot.product.backend`, which imports only its `budget`, `transport` and `steps`
    (DD-CONF-1); nothing in `app/` does."""
    package_root = SRC_DIR / "moto_copilot"
    paths = [p for p in sorted(package_root.rglob("*.py")) if LLM_DIR not in p.parents]
    assert len(paths) > 30
    allowed = tuple(f"moto_copilot.planner.llm.{m}" for m in ("budget", "transport", "steps"))
    for path in paths:
        module = ".".join(path.relative_to(SRC_DIR).with_suffix("").parts)
        if path.name == "__init__.py":
            module += ".__init__"
        names = pln2._imports(path.read_text(encoding="utf-8"), module)
        llm = [n for n in names if n == "moto_copilot.planner.llm" or n.startswith("moto_copilot.planner.llm.")]
        if module != "moto_copilot.product.backend":
            assert not llm, path
        else:
            assert all(any(n == a or n.startswith(a + ".") for a in allowed) for n in llm), llm
    app_dir = ROOT / "app"
    for path in sorted(app_dir.glob("*.py")) if app_dir.is_dir() else []:
        assert "planner.llm" not in path.read_text(encoding="utf-8"), path.name


LLM_MODULES = ("moto_copilot.planner.llm", "moto_copilot.planner.llm.budget", "moto_copilot.planner.llm.privacy",
               "moto_copilot.planner.llm.prompts", "moto_copilot.planner.llm.steps",
               "moto_copilot.planner.llm.transport")


@pytest.mark.parametrize("module", LLM_MODULES)
def test_e9_python_isolated_import_of_each_llm_module_loads_no_sdk_and_no_http(module):
    """CL-PLN-11: a fresh `python -I -c "import <module>"`. The package is not installed, so the
    child puts `src` on `sys.path` itself (`-I` leaves neither the script directory nor the current
    directory on it). The real `anthropic` package is installed in the environment; it must not be
    loaded."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            f"import {module}\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    loaded = report["modules"]
    assert module in loaded
    for name in CL_PLN_11_FORBIDDEN:
        assert not any(n == name or n.startswith(name + ".") for n in loaded), name


def test_e9_the_package_import_still_does_not_load_the_llm_part():
    """CL-PLN-10, §6.0 E-9: `import moto_copilot.planner` loads neither `anthropic` nor
    `moto_copilot.planner.llm`."""
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            "import moto_copilot.planner\n"
            "print(json.dumps(sorted(sys.modules)))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    loaded = json.loads(done.stdout)
    assert not any(n == "anthropic" or n.startswith("anthropic.") for n in loaded)
    assert not any(n.startswith("moto_copilot.planner.llm") for n in loaded)


def test_r34_pln_1_the_names_are_in_the_submodules_all_and_not_in_the_package():
    import moto_copilot.planner.llm as llm_package
    assert llm_package.__all__ == []
    assert sorted(S.__all__) == ["LlmPlanner", "explain_payload", "parse_reply", "replan_payload", "understand_payload"]
    assert "AnthropicTransport" in TR.__all__ and "TransportFailure" in TR.__all__
    assert "SpendAuthorization" in B.__all__ and "outgoing_problem" in PV.__all__
    for module in (B, PV, PR, S, TR):
        assert all(hasattr(module, name) for name in module.__all__), module.__name__
    assert not hasattr(planner_package, "LlmPlanner") and "llm" not in planner_package.__all__


# ================================================================ DD-CON-2, CL-PLN-14: nothing echoed

def test_dd_con_2_reprs_and_errors_show_no_value():
    secret_auth = SpendAuthorization(3.0, SECRET)
    assert "SECRET" not in repr(secret_auth)
    transport = ScriptedTransport('{"text": "' + "說明" + '"}')
    output = LlmPlanner(transport).explain(explain_from_plan_result(road_names=("SECRET-ROAD",)))
    assert "說明" not in repr(output) and repr(LlmPlanner(transport)) == "LlmPlanner()"
    for build, step in ((LlmPlanner(transport).understand, "understand"), (LlmPlanner(transport).replan, "replan"),
                        (LlmPlanner(transport).explain, "explain")):
        with pytest.raises(TypeError) as info:
            build(SECRET)
        assert "SECRET" not in str(info.value) and info.value.__context__ is None
    with pytest.raises(TypeError) as info:
        LlmPlanner(object())
    assert info.value.__context__ is None
    with pytest.raises(TypeError) as info:
        AnthropicTransport(auth()).send(SECRET, 1)
    assert "SECRET" not in str(info.value)


CALLER_SENTINEL = "PLN5-CALLER-SENTINEL-24.1234, 120.5678 /home/rider/ride.gpx"
INPUT_SENTINEL = "PLN5-INPUT-SENTINEL-25.0331 121.5654 C:\\rider\\x.gpx"
KW_SENTINEL = "PLN5_KW_SENTINEL_25_0331"     # an unknown keyword name (Python words it into its error)
SENTINELS = ("PLN5-CALLER-SENTINEL", "PLN5-INPUT-SENTINEL", KW_SENTINEL, "SECRET", "120.5678", "121.5654")


class _AccessorRaises:
    """A caller-supplied transport whose `send` accessor raises with input text in the error."""

    @property
    def send(self):
        raise RuntimeError(INPUT_SENTINEL)


def _assign(obj, name, value):
    setattr(obj, name, value)


def _scripted_planner() -> LlmPlanner:
    return LlmPlanner(ScriptedTransport())


PUBLIC_ERRORS = {
    # every public error exit of planner/llm (R1-37-01): name -> (call, expected type)
    "LlmPlanner()": (lambda: LlmPlanner(object()), TypeError),
    "LlmPlanner.understand": (lambda: _scripted_planner().understand(None), TypeError),
    "LlmPlanner.replan": (lambda: _scripted_planner().replan(None), TypeError),
    "LlmPlanner.explain": (lambda: _scripted_planner().explain(None), TypeError),
    "understand_payload": (lambda: understand_payload(None), TypeError),
    "replan_payload": (lambda: replan_payload(None), TypeError),
    "explain_payload": (lambda: explain_payload(None), TypeError),
    "parse_reply": (lambda: S.parse_reply("{}", "other"), ValueError),
    "AnthropicTransport()": (lambda: AnthropicTransport(None), TypeError),
    "AnthropicTransport(client_factory)": (lambda: AnthropicTransport(auth(), client_factory=1), TypeError),
    "AnthropicTransport.send": (lambda: AnthropicTransport(auth()).send(None, "x"), TypeError),
    "TransportFailure": (lambda: TransportFailure("invalid_output"), ValueError),
    "SpendAuthorization cap 0": (lambda: SpendAuthorization(0, "x"), ValueError),
    "SpendAuthorization cap nan": (lambda: SpendAuthorization(math.nan, "x"), TypeError),
    "SpendAuthorization reference": (lambda: SpendAuthorization(3.0, " "), ValueError),
    "SpendLedger": (lambda: B.SpendLedger(None, auth()), TypeError),
    "ledger_for": (lambda: B.ledger_for(None), TypeError),
    "worst_case_usd": (lambda: B.worst_case_usd(None, "x"), TypeError),
    "text_problem": (lambda: PV.text_problem(b"x"), TypeError),
    "serialized_problem": (lambda: PV.serialized_problem(b"x"), TypeError),
    "a deleted field in a builder": (lambda: explain_payload(_deleted(explain_from_plan_result(), "road_names")),
                                     AttributeError),
    # R2 6.1 of #37: generated constructors, functions with no explicit raise, unknown keywords,
    # a caller-supplied accessor that raises, a frozen field
    "SpendAuthorization(1)": (lambda: SpendAuthorization(1), TypeError),
    "TransportFailure()": (lambda: TransportFailure(), TypeError),
    "UsageTotals()": (lambda: B.UsageTotals(), TypeError),
    "ledger_for(auth).allows()": (lambda: B.ledger_for(auth()).allows(), TypeError),
    "ledger_for(auth).reserve()": (lambda: B.ledger_for(auth()).reserve(), TypeError),
    "outgoing_problem()": (lambda: PV.outgoing_problem(), TypeError),
    "SpendAuthorization unknown keyword": (lambda: SpendAuthorization(1, "synthetic", **{KW_SENTINEL: 1}), TypeError),
    "LlmPlanner unknown keyword": (lambda: LlmPlanner(ScriptedTransport(), **{KW_SENTINEL: 1}), TypeError),
    "explain_payload unknown keyword": (lambda: explain_payload(None, **{KW_SENTINEL: 1}), TypeError),
    "send unknown keyword": (lambda: AnthropicTransport(auth()).send("x", "y", **{KW_SENTINEL: 1}), TypeError),
    "LlmPlanner accessor raises": (lambda: LlmPlanner(_AccessorRaises()), TypeError),
    "frozen SpendAuthorization field": (lambda: _assign(auth(), "cap_usd", INPUT_SENTINEL), AttributeError),
    "frozen TransportFailure field": (lambda: _assign(TransportFailure("budget"), "reason", INPUT_SENTINEL),
                                      AttributeError),
}


def _deleted(obj, name):
    object.__delattr__(obj, name)
    return obj


def _raised_while_the_caller_handles_a_sensitive_exception(operation):
    try:
        raise RuntimeError(CALLER_SENTINEL)
    except RuntimeError:
        try:
            operation()
        except Exception as error:  # noqa: BLE001 - the error under test
            return error
    raise AssertionError("the operation did not raise")


@pytest.mark.parametrize("name", sorted(PUBLIC_ERRORS))
def test_r1_37_01_public_errors_leave_with_no_chain_while_the_caller_handles_an_exception(name):
    """R1-37-01: called inside the caller's `except` of a sensitive exception, each public error
    exit keeps its own kind (TypeError / ValueError, not `privacy_block` or a result) and shows
    nothing of the caller's exception: not in args, repr, `__cause__`, `__context__` or the
    formatted traceback."""
    import traceback

    operation, kind = PUBLIC_ERRORS[name]
    error = _raised_while_the_caller_handles_a_sensitive_exception(operation)
    assert type(error) is kind, name
    assert error.__cause__ is None and error.__context__ is None, name
    formatted = "".join(traceback.format_exception(error))
    for text in (formatted, repr(error), str(error), *map(str, error.args)):
        for sentinel in SENTINELS:
            assert sentinel not in text, (name, sentinel)


def test_r1_37_01_the_regression_check_sees_a_chain_when_there_is_one():
    """The check above is not blind: an undecorated raise keeps the caller's exception."""
    import traceback

    def plain():
        raise TypeError("fixed")

    error = _raised_while_the_caller_handles_a_sensitive_exception(plain)
    assert error.__context__ is not None
    assert "PLN5-CALLER-SENTINEL" in "".join(traceback.format_exception(error))


def test_r1_37_01_every_public_function_that_raises_is_wrapped_by_no_chain():
    """AST: in planner/llm, every function or method not starting with a single underscore (public
    names and dunders) that contains a `raise` is decorated with `_no_chain`."""
    found = []
    for filename in LLM_FILES:
        tree = ast.parse((LLM_DIR / filename).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            private = node.name.startswith("_") and not (node.name.startswith("__") and node.name.endswith("__"))
            if private or node.name == "wrapper":
                continue
            if any(isinstance(n, ast.Raise) for n in ast.walk(node)):
                found.append((filename, node.name))
                names = [ast.unparse(d) for d in node.decorator_list]
                assert "_no_chain" in names, (filename, node.name)
    assert len(found) >= 15


def _public_callables():
    """Every public callable of planner/llm at run time: the functions of each module's `__all__`,
    and for each class of it every public or dunder function in its `__dict__` (the methods
    `dataclasses` generates included). Each item: (name, the callable as reached by a caller)."""
    instances = {
        SpendAuthorization: auth(), B.UsageTotals: B.UsageTotals(0, 0, 0, 0, 0.0), B.SpendLedger: B.ledger_for(auth()),
        TransportFailure: TransportFailure("budget"),
        AnthropicTransport: AnthropicTransport(auth(), client_factory=Factory()), LlmPlanner: _scripted_planner(),
    }
    found = []
    for module in (B, PV, PR, S, TR):
        for public in module.__all__:
            value = getattr(module, public)
            if isinstance(value, types.FunctionType):
                found.append((f"{module.__name__}.{public}", value))
            elif isinstance(value, type):
                instance = instances[value]
                for name, member in value.__dict__.items():
                    dunder = name.startswith("__") and name.endswith("__")
                    if isinstance(member, types.FunctionType) and (dunder or not name.startswith("_")):
                        target = value if name == "__init__" else getattr(instance, name)
                        found.append((f"{value.__name__}.{name}", target))
    return found


def test_r2_6_1_every_public_callable_is_behind_the_error_boundary():
    """R2 6.1 (the AST test's blind spots): checked at run time, so the generated dataclass methods
    and the functions with no explicit `raise` are covered too."""
    found = _public_callables()
    names = {name for name, _ in found}
    assert {"SpendAuthorization.__init__", "SpendAuthorization.__setattr__", "UsageTotals.__init__",
            "TransportFailure.__init__", "SpendLedger.allows", "SpendLedger.reserve",
            "moto_copilot.planner.llm.privacy.outgoing_problem", "LlmPlanner.__init__"} <= names
    for name, member in found:
        function = member.__func__ if isinstance(member, types.MethodType) else member
        if isinstance(member, type):
            function = member.__init__
        assert getattr(function, "_planner_llm_boundary", False) is True, name


@pytest.mark.parametrize("name", sorted(n for n, _ in _public_callables()))
def test_r2_6_1_an_unknown_keyword_to_any_public_callable_is_a_fixed_type_error(name):
    """Every public callable of planner/llm (generated ones included), called with an unknown
    keyword while the caller handles a sensitive exception: a TypeError with a fixed message, no
    chain, and neither the keyword's name nor the caller's text anywhere."""
    import traceback

    target = dict(_public_callables())[name]
    error = _raised_while_the_caller_handles_a_sensitive_exception(lambda: target(**{KW_SENTINEL: 1}))
    assert type(error) is TypeError, name
    assert error.__cause__ is None and error.__context__ is None, name
    formatted = "".join(traceback.format_exception(error))
    for text in (formatted, repr(error), str(error), *map(str, error.args)):
        for sentinel in SENTINELS:
            assert sentinel not in text, (name, sentinel)


def test_r2_6_1_the_callable_list_is_complete_enough():
    """52 after the R2 correction: the 9 functions of the modules' `__all__` and 43 methods of the
    6 public classes (generated dataclass methods included)."""
    found = _public_callables()
    assert len(found) == len(dict(found)) >= 52


def test_r2_6_1_every_raise_in_planner_llm_is_a_fixed_error_with_a_constant_message():
    """AST: each `raise` of planner/llm is `raise _fixed(<kind>, "<constant>")`, except the two
    re-raises inside the boundary itself."""
    for filename in LLM_FILES:
        tree = ast.parse((LLM_DIR / filename).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Raise):
                continue
            if filename == "__init__.py" and ast.unparse(node) in ("raise error", "raise same"):
                continue
            call = node.exc
            assert isinstance(call, ast.Call) and ast.unparse(call.func) == "_fixed", (filename, ast.unparse(node))
            assert len(call.args) == 2 and isinstance(call.args[1], ast.Constant), (filename, ast.unparse(node))
            assert isinstance(call.args[1].value, str)


def test_r2_6_1_the_boundary_keeps_its_own_errors_and_replaces_others():
    """An error made by `_fixed` leaves as the same object; any other is replaced by the same
    builtin kind with a fixed message naming only the function."""
    from moto_copilot.planner import llm as L

    own = L._fixed(ValueError, "fixed text")

    @L._no_chain
    def raises_own():
        raise own

    @L._no_chain
    def raises_other():
        raise KeyError(INPUT_SENTINEL)

    assert _raised_while_the_caller_handles_a_sensitive_exception(raises_own) is own
    other = _raised_while_the_caller_handles_a_sensitive_exception(raises_other)
    assert type(other) is LookupError and INPUT_SENTINEL not in str(other) and "raises_other" in str(other)
    error = _raised_while_the_caller_handles_a_sensitive_exception(lambda: LlmPlanner(_AccessorRaises()))
    assert str(error) == "LlmPlanner needs a transport with a send method"


# ================================================================ R2-37-01: calls in flight on one authorization

class _BlockingMessages:
    """`messages.create` that waits until the test lets it go (deterministic, no timing race)."""

    def __init__(self, response=None, error=None):
        import threading
        self.entered = threading.Event()
        self.go = threading.Event()
        self.response = FakeResponse(reply_text("explain")) if response is None else response
        self.error = error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        self.entered.set()
        assert self.go.wait(timeout=10), "the test did not let the call go"
        if self.error is not None:
            raise self.error
        return self.response


def _blocking_transport(authorization, messages):
    client = FakeClient()
    client.messages = messages
    return AnthropicTransport(authorization, client_factory=Factory(client=client))


def _send_in_thread(transport, text="{}"):
    import threading
    out = {}
    thread = threading.Thread(target=lambda: out.setdefault("result", transport.send("x", text)))
    thread.start()
    return thread, out


def test_r2_37_01_a_second_transport_is_refused_while_the_first_call_is_in_flight():
    """R2-37-01, deterministic: the first call of the authorization is inside `create`; the second
    transport of the same authorization is refused before it makes a client or sends anything,
    although nothing has been settled yet."""
    worst = B.worst_case_usd("x", "{}")
    authorization = auth(cap=1.5 * worst)                         # room for one worst case, not two
    first = _BlockingMessages(response=FakeResponse("{}", usage=FakeUsage(1, 4096)))
    one = _blocking_transport(authorization, first)
    second_factory = Factory(FakeResponse("{}"))
    two = AnthropicTransport(authorization, client_factory=second_factory)
    thread, out = _send_in_thread(one)
    assert first.entered.wait(timeout=10)
    assert one.usage().in_flight == 1 and one.usage().calls == 0      # reserved, not settled
    assert two.send("x", "{}") == TransportFailure("budget")
    assert second_factory.calls == [] and second_factory.client.messages.calls == []
    first.go.set()
    thread.join(timeout=10)
    assert out["result"] == "{}" and len(first.calls) == 1
    totals = one.usage()
    assert totals.in_flight == 0 and totals.calls == 1 and totals.estimated_usd <= authorization.cap_usd


def test_r2_37_01_the_r2_probe_now_sends_one_call_only():
    """The R2 probe (two threads, one authorization, each call cheaper than its estimate): one call
    is sent, the other is `budget`; the total stays within the cap. Whichever thread reserves first
    wins; the outcome does not depend on the order."""
    import threading

    worst = B.worst_case_usd("x", "{}")
    authorization = auth(cap=1.5 * worst)
    barrier = threading.Barrier(2, timeout=1)
    sent = []

    class Messages:
        def create(self, **kwargs):
            sent.append(kwargs)
            barrier.wait()                                          # breaks after 1 s: only one arrives
            return FakeResponse("{}", usage=FakeUsage(1, 4096))

    def factory(**kwargs):
        client = FakeClient()
        client.messages = Messages()
        return client

    transports = [AnthropicTransport(authorization, client_factory=factory) for _ in range(2)]
    results = [None, None]

    def run(i):
        results[i] = transports[i].send("x", "{}")

    threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
    assert len(sent) == 1
    assert sorted(map(repr, results)) == sorted([repr(TransportFailure("api_error")), repr(TransportFailure("budget"))])
    totals = transports[0].usage()
    assert totals.calls == 1 and totals.unknown_cost_calls == 1 and totals.in_flight == 0
    assert totals.estimated_usd == pytest.approx(worst) and totals.estimated_usd <= authorization.cap_usd


def test_r2_37_01_a_settled_call_frees_its_reservation_and_charges_the_actual_cost():
    worst = B.worst_case_usd("x", "{}")
    authorization = auth(cap=1.5 * worst)
    first = _BlockingMessages(response=FakeResponse("{}", usage=FakeUsage(10, 10)))
    one = _blocking_transport(authorization, first)
    thread, out = _send_in_thread(one)
    assert first.entered.wait(timeout=10)
    first.go.set()
    thread.join(timeout=10)
    assert out["result"] == "{}"
    two = AnthropicTransport(authorization, client_factory=Factory(FakeResponse("{}")))
    assert two.send("x", "{}") == "{}"                              # the small actual cost leaves room
    totals = two.usage()
    assert totals.calls == 2 and totals.in_flight == 0


def test_r2_37_01_a_call_in_flight_that_raises_is_settled_as_the_worst_case():
    worst = B.worst_case_usd("x", "{}")
    authorization = auth(cap=1.5 * worst)
    first = _BlockingMessages(error=RuntimeError(SECRET))
    one = _blocking_transport(authorization, first)
    thread, out = _send_in_thread(one)
    assert first.entered.wait(timeout=10)
    first.go.set()
    thread.join(timeout=10)
    assert out["result"] == TransportFailure("api_error")
    totals = one.usage()
    assert totals.unknown_cost_calls == 1 and totals.in_flight == 0 and totals.estimated_usd == pytest.approx(worst)
    assert AnthropicTransport(authorization, client_factory=Factory(FakeResponse("{}"))).send("x", "{}") == (
        TransportFailure("budget"))


@pytest.mark.parametrize("case", ["factory raises", "client endpoint", "environment endpoint"])
def test_r2_37_01_a_call_that_sends_nothing_releases_its_reservation(monkeypatch, case):
    """Nothing was sent: the reservation is given back, nothing is added (construction failure
    keeps zero usage, R1-37-02), and the full cap is there for the next call."""
    worst = B.worst_case_usd("x", "{}")
    authorization = auth(cap=1.5 * worst)
    if case == "factory raises":
        def factory(**kwargs):
            raise RuntimeError(SECRET)
        expected = TransportFailure("api_error")
    elif case == "client endpoint":
        factory = Factory(client=FakeClient(base_url=FakeURL(host="evil.example")))
        expected = TransportFailure("not_configured")
    else:
        monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://evil.example")
        factory = Factory()
        expected = TransportFailure("not_configured")
    one = AnthropicTransport(authorization, client_factory=factory)
    assert one.send("x", "{}") == expected
    assert one.usage() == B.UsageTotals(0, 0, 0, 0, 0.0)
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    assert B.ledger_for(authorization).allows(worst)
    assert AnthropicTransport(authorization, client_factory=Factory(FakeResponse("{}"))).send("x", "{}") == "{}"


def test_r2_37_01_reserve_counts_every_worst_case_in_flight():
    worst = B.worst_case_usd("x", "{}")
    ledger = B.ledger_for(auth(cap=2.5 * worst))
    assert ledger.reserve(worst) and ledger.reserve(worst)
    assert not ledger.reserve(worst) and not ledger.allows(worst)
    assert ledger.totals().in_flight == 2
    ledger.release(worst)
    assert ledger.allows(worst) and ledger.reserve(worst)
    ledger.settle_unknown(worst)
    ledger.settle_usage(FakeUsage(10, 10), worst)
    totals = ledger.totals()
    assert totals.in_flight == 0 and totals.calls == 2 and totals.unknown_cost_calls == 1
    assert not ledger.reserve(math.nan) and not ledger.reserve(-1.0) and not ledger.allows(math.inf)


def test_r2_37_01_two_threads_asking_for_a_new_ledger_get_the_same_one():
    import threading

    authorization = auth()
    got = []
    start = threading.Barrier(8, timeout=10)

    def run():
        start.wait()
        got.append(B.ledger_for(authorization))

    threads = [threading.Thread(target=run) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
    assert len(got) == 8 and all(ledger is got[0] for ledger in got)


def test_dd_con_2_an_invalid_reply_is_not_kept_anywhere():
    transport = ScriptedTransport('{"text": "' + SECRET.replace("\\", "/") + '", "x": 1}')
    planner = LlmPlanner(transport)
    result = planner.explain(explain_from_plan_result())
    assert result == StepFailure("explain", "invalid_output")
    assert "SECRET" not in repr(result) + repr(planner)
    assert [s for s in LlmPlanner.__slots__] == ["_transport"]


# ================================================================ LF

@pytest.mark.parametrize("path", NEW_FILES)
def test_lf_line_endings(path):
    """LF in the committed bytes (same check as tests/test_planner_pln3.py, R1-34-03)."""
    pln3.test_lf_line_endings(path)


def test_the_synthetic_plan_date_is_a_date():
    assert date.fromisoformat(understand_payload(understand_input())["form"]["plan_date"]) == date(2026, 11, 21)
