"""KB-2 (SPEC-KB v1 section 6.2, W-PLN-KB): EXPLAIN with the knowledge base.

`planner.kb_query.query_terms` (DD-KB-5), `PlanContext.knowledge` and the search before AS-4
(DD-KB-6 (1), (2)), the EXPLAIN variant of `planner.llm.explain_kb` (DD-KB-6 (3), DD-KB-7), the
check of the cited codes (DD-KB-6 (4)) and the Citations of an attached text only (DD-KB-6 (5)).
AC (1) to (7) of the Ticket are named in the test names; AC (8) is the mutation run recorded in
the worklog (docs/governance/records/worklog/issue-78.md), which these tests kill.

Everything is synthetic: the knowledge base entries (`KB-DEMO-*` codes, 「示範」 titles and
excerpts, `https://example.invalid/...` addresses), and the routes, the vocabulary, the stations
and the Rider Profile of tests/test_integration_pln.py. The Planner is `LlmPlanner` over a scripted
transport (or a stub `PlannerSteps`): no test opens a network connection or makes an Anthropic
client, and no `SpendAuthorization` is made. The results show what the program does with these
scripted replies only; they are not the language model's behaviour, not results of AB-9 or E2, and
AB-9 is not PASS because of them (SPEC-KB section 8).
"""
from __future__ import annotations

import ast
import dataclasses
import hashlib
import json
import socket
import subprocess
import sys
import types

import pytest

import test_integration_pln as integ
import test_plan_con1 as con1
import test_planner_pln2 as pln2
import test_planner_pln3 as pln3
import test_planner_pln5 as pln5
from moto_copilot import plan
from moto_copilot.kb.store import KbExcerpt, KnowledgeBase, load_kb, search
from moto_copilot.plan.tables import REASON_CODES
from moto_copilot.planner import assemble as A
from moto_copilot.planner import kb_query as Q
from moto_copilot.planner.kb_query import TRIP_TERMS, query_terms
from moto_copilot.planner.llm import explain_kb as XK
from moto_copilot.planner.llm import prompts as PR
from moto_copilot.planner.llm import steps as S
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem, text_problem
from moto_copilot.planner.llm.steps import LlmPlanner, explain_payload, parse_reply
from moto_copilot.planner.run import PlanContext, PlanOutcome, continue_plan, start_plan
from moto_copilot.planner.types import ExplainInput, ExplainOutput, StepFailure

ROOT = con1.ROOT
SRC_DIR = con1.SRC_DIR
PLANNER_DIR = SRC_DIR / "moto_copilot" / "planner"
NEW_FILES = ("src/moto_copilot/planner/kb_query.py", "src/moto_copilot/planner/llm/explain_kb.py",
             "tests/test_planner_kb.py")
LM9_KEYS = ["plan_status", "departure", "eta_typ", "eta_safe", "time_limit", "margin_min", "distance_km",
            "road_names", "refuel_names", "unknown_rules", "deadline_label", "trip_type_label"]
SECRET = "SECRET-KB2-24.1234, 120.5678"


# ================================================================ no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """No socket connects; `anthropic` is a fake module whose `Anthropic` cannot be built."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a KB-2 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    fake = types.ModuleType("anthropic")

    class NoClient:
        def __init__(self, *args, **kwargs):
            raise _NetworkUsed("an Anthropic client in a KB-2 test")

    fake.Anthropic = NoClient
    monkeypatch.setitem(sys.modules, "anthropic", fake)


def test_e4_the_guards_are_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("example.invalid", 443))
    import anthropic
    with pytest.raises(_NetworkUsed):
        anthropic.Anthropic()


# ================================================================ the synthetic knowledge base

def entry(doc_id: str, excerpt: str, *, tags=(), road_names=(), locator="示範章節") -> dict:
    slug = doc_id.lower()
    return {"doc_id": doc_id, "title": f"示範出處：{doc_id[3:]}", "locator": locator,
            "source": {"publisher": "示範發布者", "url": f"https://example.invalid/kb/{slug}",
                       "retrieved": "2026-12-01"},
            "excerpt": excerpt, "tags": list(tags), "road_names": list(road_names)}


ENTRIES = [
    entry("KB-DEMO-NIGHT", "示範摘要：天黑前抵達，夜間山路放慢。", tags=["R1_OVER_CIVIL_DUSK"]),
    entry("KB-DEMO-ROAD", "示範摘要：山區道路出發前查看管制資訊。", road_names=["Synthetic Road 1"], locator=None),
    entry("KB-DEMO-TRIP", "示範摘要：來回行程留意回程的體力。", tags=["trip_round"]),
    entry("KB-DEMO-STATUS", "示範摘要：有條件可行的計畫，出發前自行確認未判定的規則。",
          tags=["status_CONDITIONAL", "rule_4_UNKNOWN"]),
    entry("KB-DEMO-FUEL", "示範摘要：油量接近保留量時先加油。", tags=["R2_BELOW_RESERVE"]),
]
"""In the CONDITIONAL plan of tests/test_integration_pln.py (rules 1 to 3 PASS, rule 4 UNKNOWN,
round trip, Synthetic Road 1 and 2) the search gives STATUS (2 hits), then ROAD and TRIP (1 hit
each, file order); NIGHT and FUEL are not hit."""
HIT_ORDER = ["KB-DEMO-STATUS", "KB-DEMO-ROAD", "KB-DEMO-TRIP"]


def kb_bytes(entries=None) -> bytes:
    return json.dumps({"format": "moto-kb/1", "kb_version": "KB-v1",
                       "entries": ENTRIES if entries is None else entries},
                      ensure_ascii=False).encode("utf-8")


KB = load_kb(kb_bytes())
KB_NO_HIT = load_kb(kb_bytes([ENTRIES[0], ENTRIES[4]]))
BY_ID = {e["doc_id"]: e for e in ENTRIES}


def citation_of(doc_id: str) -> dict:
    e = BY_ID[doc_id]
    return {"doc_id": e["doc_id"], "title": e["title"], "locator": e["locator"]}


def excerpt_of(doc_id: str) -> KbExcerpt:
    e = BY_ID[doc_id]
    return KbExcerpt(doc_id=doc_id, excerpt=e["excerpt"], citation=citation_of(doc_id))


# ================================================================ the scripted runs

class Recorder:
    """A scripted transport: gives the replies in order and records every (system, user_text)."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent: list[tuple[str, str]] = []

    def send(self, system, user_text):
        self.sent.append((system, user_text))
        if not self.replies:
            raise AssertionError("send was called more often than scripted")
        return self.replies.pop(0)

    def explain_calls(self) -> list[tuple[str, str]]:
        return [(s, t) for s, t in self.sent if s in (PR.EXPLAIN_SYSTEM, XK.EXPLAIN_KB_SYSTEM)]


def kb_reply(text="計畫狀態：CONDITIONAL。", cited=()) -> str:
    return json.dumps({"text": text, "cited_doc_ids": list(cited)}, ensure_ascii=False)


PLAIN_EXPLAIN = integ.explain_reply("計畫狀態：CONDITIONAL。")
_DEFAULT = object()


def run_plan(tmp_path, explain_reply, *, knowledge=_DEFAULT, clarify=False, planner=None):
    """One synthetic run through `start_plan` (and `continue_plan` with `clarify`) to a PlanResult
    that passed `plan.validate_plan_response`. `knowledge` left out is the default of PlanContext."""
    transport = Recorder((integ.understand_reply if clarify else integ.plain_reply)(), explain_reply)
    changes = {} if knowledge is _DEFAULT else {"knowledge": knowledge}
    if planner is not None:
        changes["planner"] = planner(transport)
    ctx = integ.context(transport, tmp_path=tmp_path, **changes)
    outcome = start_plan(integ.form(free_text=integ.TEXT if clarify else integ.TEXT_PLAIN), ctx)
    if clarify:
        outcome = continue_plan(outcome.pending, {0: "回程"}, ctx)
    assert type(outcome) is PlanOutcome
    result = outcome.result
    assert result["result_kind"] == "plan"
    assert plan.validate_plan_response(result) == []
    for _, text in transport.sent:
        assert not outgoing_problem(json.loads(text)) and not serialized_problem(text)   # LM-6
    return result, transport


def explain_sent(transport: Recorder) -> tuple[str, dict]:
    calls = transport.explain_calls()
    assert len(calls) == 1                                                     # RN-3
    system, text = calls[0]
    return system, json.loads(text)


def origins(result: dict) -> list[tuple[str, str]]:
    return [(e["text_origin"], e["result"]) for e in result["rule5_log"]]


def h(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ================================================================ AC(1): without a knowledge base, bit for bit

EXPLAIN_CASES = {
    "default": lambda: pln5.explain_from_plan_result(),
    "roads": lambda: pln5.explain_from_plan_result(road_names=("示範公路一號", "示範山路"), refuel_names=()),
    "empty_lists": lambda: pln5.explain_from_plan_result(road_names=(), refuel_names=()),
}
# SHA-256 of `json.dumps(explain_payload(case), ensure_ascii=False, allow_nan=False)` measured before
# KB-2 changed `steps.py` and `types.py` (worklog issue-78.md, AC(1)), and of EXPLAIN_SYSTEM.
PAYLOAD_SHA256_BEFORE = {
    "default": "46560624362d3b857e35af395cbc91f3f72aaf482de944a82181b186ace31553",
    "roads": "e4f8f381bd0eb997c99603bcaca33d33b3f060f839c033e0c9680404847cd37e",
    "empty_lists": "3307de6834922076df80772962f3b1a43fd17db393f4e0e01f8371e1f9e8990e",
}
EXPLAIN_SYSTEM_SHA256 = "627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3"
EXPLAIN_INPUT_SCHEMA_SHA256 = "c0dd3c522a13c73430efa4709cd60d3f104e7ab7c966fac909221ac0d556799a"


@pytest.mark.parametrize("name", sorted(EXPLAIN_CASES))
def test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2(name):
    request = EXPLAIN_CASES[name]()
    assert request.kb_excerpts == ()
    payload = explain_payload(request)
    assert list(payload) == LM9_KEYS and "kb_excerpts" not in payload
    text = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    assert h(text) == PAYLOAD_SHA256_BEFORE[name]
    transport = Recorder(PLAIN_EXPLAIN)
    output = LlmPlanner(transport).explain(request)
    assert transport.sent == [(PR.EXPLAIN_SYSTEM, text)]                  # the same system, the same text
    assert h(PR.EXPLAIN_SYSTEM) == EXPLAIN_SYSTEM_SHA256
    assert type(output) is ExplainOutput and output.cited_doc_ids == ()


def test_ac1_the_lm9_schemas_are_unchanged():
    assert h(json.dumps(PR.EXPLAIN_INPUT_SCHEMA, ensure_ascii=False, sort_keys=True)) == EXPLAIN_INPUT_SCHEMA_SHA256
    assert "kb_excerpts" not in PR.EXPLAIN_INPUT_SCHEMA["properties"]
    assert list(PR.EXPLAIN_OUTPUT_SCHEMA["properties"]) == ["text"]


def test_ac1_with_no_excerpt_a_reply_with_cited_doc_ids_is_invalid_output_as_before():
    transport = Recorder(kb_reply(cited=["KB-DEMO-STATUS"]))
    assert LlmPlanner(transport).explain(pln5.explain_from_plan_result()) == StepFailure("explain", "invalid_output")
    assert transport.sent[0][0] == PR.EXPLAIN_SYSTEM


def test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none():
    # `knowledge` was the last field at KB-2; SPEC-CONF CL-CONF-6 adds `route_tools` after it (DD-CONF-10 (2)).
    fields = dataclasses.fields(PlanContext)
    assert fields[-1].name == "route_tools" and fields[-1].default is None
    assert fields[-2].name == "knowledge" and fields[-2].default is None
    assert [f.name for f in fields][:-2] == ["profile", "vocabulary", "planner", "resolve_route", "pace", "dusk",
                                             "stations", "road_events", "rule3", "request_id", "now"]


@pytest.mark.parametrize("clarify", [False, True])
def test_ac1_no_knowledge_none_and_a_knowledge_base_with_no_hit_give_the_same_run(tmp_path, clarify):
    """With no excerpt nothing changes: the result and every text sent are the same whether
    `knowledge` is left out, None, or a knowledge base the search finds nothing in."""
    runs = [run_plan(tmp_path / name, PLAIN_EXPLAIN, knowledge=k, clarify=clarify)
            for name, k in (("default", _DEFAULT), ("none", None), ("nohit", KB_NO_HIT))]
    dumps = {json.dumps(r, ensure_ascii=False, sort_keys=True) for r, _ in runs}
    assert len(dumps) == 1
    assert runs[0][1].sent == runs[1][1].sent == runs[2][1].sent
    result, transport = runs[0]
    system, payload = explain_sent(transport)
    assert system == PR.EXPLAIN_SYSTEM and list(payload) == LM9_KEYS
    assert result["explanation"]["planner_text_status"] == "attached"
    assert result["explanation"]["citations"] == []                       # no knowledge base: always empty
    assert search(KB_NO_HIT, query_terms(integ.recommended(result), result["route"], "round_trip")) == ()


# ================================================================ AC(2): the end-to-end run with a knowledge base

@pytest.mark.parametrize("clarify", [False, True])
def test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations(tmp_path, clarify):
    reply = kb_reply(cited=["KB-DEMO-ROAD", "KB-DEMO-STATUS"])          # not in the excerpts' order
    result, transport = run_plan(tmp_path, reply, knowledge=KB, clarify=clarify)
    system, payload = explain_sent(transport)
    assert len(transport.sent) == 2                                        # UNDERSTAND, EXPLAIN (RN-3)
    assert system == XK.EXPLAIN_KB_SYSTEM
    assert list(payload) == LM9_KEYS + ["kb_excerpts"]
    rec = integ.recommended(result)
    expected = search(KB, query_terms(rec, result["route"], result["route"]["trip_type"]))
    assert [x.doc_id for x in expected] == HIT_ORDER
    assert payload["kb_excerpts"] == [{"doc_id": x.doc_id, "excerpt": x.excerpt} for x in expected]
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "attached"
    assert explanation["planner_text"] == "計畫狀態：CONDITIONAL。"
    assert explanation["citations"] == [citation_of("KB-DEMO-STATUS"), citation_of("KB-DEMO-ROAD")]
    assert all(type(c) is dict for c in explanation["citations"])
    # AB-10: each Citation leads to the entry that was searched and to its source address
    for citation in explanation["citations"]:
        found = [e for e in KB.entries if e.doc_id == citation["doc_id"]]
        assert len(found) == 1 and found[0].title == citation["title"] and found[0].locator == citation["locator"]
        assert found[0].source.url.startswith("https://example.invalid/kb/")
    assert origins(result) == [("template", "PASS"), ("planner", "PASS"), ("final_output", "PASS")]


def test_ac2_h2_only_the_code_and_the_excerpt_of_an_entry_are_sent(tmp_path):
    result, transport = run_plan(tmp_path, kb_reply(cited=["KB-DEMO-TRIP"]), knowledge=KB)
    sent = "\n".join(text for _, text in transport.sent) + "\n".join(s for s, _ in transport.sent)
    for e in ENTRIES:
        for value in (e["title"], e["source"]["url"], e["source"]["publisher"], "示範章節"):
            assert value not in sent, value
    _, payload = explain_sent(transport)
    assert all(list(x) == ["doc_id", "excerpt"] for x in payload["kb_excerpts"])
    assert result["explanation"]["citations"] == [citation_of("KB-DEMO-TRIP")]


def test_ac2_a_reply_that_cites_nothing_is_attached_with_no_citation(tmp_path):
    result, _ = run_plan(tmp_path, kb_reply(cited=[]), knowledge=KB)
    assert result["explanation"]["planner_text_status"] == "attached"
    assert result["explanation"]["citations"] == []


def test_ac2_the_explain_kb_payload_is_built_and_checked_in_the_order_given():
    request = pln5.explain_from_plan_result()
    excerpts = (excerpt_of("KB-DEMO-TRIP"), excerpt_of("KB-DEMO-NIGHT"))
    with_kb = ExplainInput(**{f.name: getattr(request, f.name) for f in dataclasses.fields(ExplainInput)
                              if f.name != "kb_excerpts"}, kb_excerpts=excerpts)
    payload = explain_payload(with_kb)
    assert list(payload) == LM9_KEYS + ["kb_excerpts"]
    assert {k: v for k, v in payload.items() if k != "kb_excerpts"} == explain_payload(request)
    assert payload["kb_excerpts"] == [{"doc_id": "KB-DEMO-TRIP", "excerpt": BY_ID["KB-DEMO-TRIP"]["excerpt"]},
                                      {"doc_id": "KB-DEMO-NIGHT", "excerpt": BY_ID["KB-DEMO-NIGHT"]["excerpt"]}]
    transport = Recorder(kb_reply(cited=["KB-DEMO-NIGHT"]))
    output = LlmPlanner(transport).explain(with_kb)
    assert transport.sent == [(XK.EXPLAIN_KB_SYSTEM, json.dumps(payload, ensure_ascii=False, allow_nan=False))]
    assert output == ExplainOutput("計畫狀態：CONDITIONAL。", ("KB-DEMO-NIGHT",))


def test_ac2_h2_lm6_still_checks_the_excerpts_and_nothing_is_sent(tmp_path):
    """An excerpt that looks like a path (LM-6) is not sent: privacy_block, not_generated."""
    risky = [dict(ENTRIES[3], excerpt="示範摘要 /home/demo 請查看")]
    result, transport = run_plan(tmp_path, kb_reply(), knowledge=load_kb(kb_bytes(risky)))
    assert transport.explain_calls() == [] and len(transport.sent) == 1
    assert result["explanation"]["planner_text_status"] == "not_generated"
    assert result["explanation"]["citations"] == []
    request = pln5.explain_from_plan_result()
    with_kb = ExplainInput(**{f.name: getattr(request, f.name) for f in dataclasses.fields(ExplainInput)
                              if f.name != "kb_excerpts"},
                           kb_excerpts=(KbExcerpt(doc_id="KB-DEMO-PATH", excerpt="示範 C:\\demo\\a 摘要",
                                                  citation={"doc_id": "KB-DEMO-PATH", "title": "示範",
                                                            "locator": None}),))
    blocked = Recorder()
    assert LlmPlanner(blocked).explain(with_kb) == StepFailure("explain", "privacy_block") and blocked.sent == []


# ================================================================ AC(3): a code that was not sent fails closed

@pytest.mark.parametrize("cited", [
    ["KB-DEMO-FUEL"],                            # in the knowledge base, not among the excerpts sent
    ["KB-DEMO-OTHER"],                           # not in the knowledge base
    ["KB-DEMO-STATUS", "KB-DEMO-FUEL"],          # one sent, one not
    ["KB-DEMO-STATUS", "KB-DEMO-STATUS"],        # repeated
    ["KB-DEMO-STATUS", "KB-DEMO-ROAD", "KB-DEMO-TRIP", "KB-DEMO-NIGHT"],   # four
    ["KB-1"], ["kb-demo-status"], ["KB-DEMO-STATUS\n"], ["KB-DEMO-STATUS "], [""], [1],
], ids=lambda c: repr(c))
def test_ac3_a_reply_citing_a_code_that_was_not_sent_is_not_generated(tmp_path, cited):
    result, transport = run_plan(tmp_path, kb_reply(cited=cited), knowledge=KB)
    assert explain_sent(transport)[0] == XK.EXPLAIN_KB_SYSTEM
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "not_generated" and explanation["planner_text"] is None
    assert explanation["citations"] == []
    assert origins(result) == [("template", "PASS"), ("final_output", "PASS")]   # never checked or shown


@pytest.mark.parametrize("reply", [
    json.dumps({"text": "計畫狀態：CONDITIONAL。"}, ensure_ascii=False),                  # no cited_doc_ids
    json.dumps({"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": "KB-DEMO-STATUS"}, ensure_ascii=False),
    json.dumps({"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": [], "sources": []}, ensure_ascii=False),
], ids=["missing", "not a list", "extra key"])
def test_ac3_a_reply_that_does_not_fit_the_kb_output_schema_is_not_generated(tmp_path, reply):
    result, _ = run_plan(tmp_path, reply, knowledge=KB)
    assert result["explanation"]["planner_text_status"] == "not_generated"
    assert result["explanation"]["citations"] == []


def test_ac3_the_step_itself_gives_invalid_output_for_a_code_that_was_not_sent():
    request = pln5.explain_from_plan_result()
    with_kb = ExplainInput(**{f.name: getattr(request, f.name) for f in dataclasses.fields(ExplainInput)
                              if f.name != "kb_excerpts"}, kb_excerpts=(excerpt_of("KB-DEMO-TRIP"),))
    for cited in (["KB-DEMO-STATUS"], ["KB-DEMO-TRIP", "KB-DEMO-STATUS"]):
        transport = Recorder(kb_reply(cited=cited))
        assert LlmPlanner(transport).explain(with_kb) == StepFailure("explain", "invalid_output")
    transport = Recorder(kb_reply(cited=["KB-DEMO-TRIP"]))
    assert LlmPlanner(transport).explain(with_kb).cited_doc_ids == ("KB-DEMO-TRIP",)


class StubPlanner:
    """A `PlannerSteps` whose EXPLAIN returns a fixed `ExplainOutput` (not `LlmPlanner`): AS-4 checks
    the cited codes again (DD-KB-6 (4))."""

    def __init__(self, output, transport):
        self.inner = LlmPlanner(transport)
        self.output = output
        self.requests = []

    def understand(self, request):
        return self.inner.understand(request)

    def replan(self, request):
        return self.inner.replan(request)

    def explain(self, request):
        self.requests.append(request)
        return self.output


@pytest.mark.parametrize("knowledge,cited,status,citations", [
    (KB, ("KB-DEMO-FUEL",), "not_generated", []),
    (KB, ("KB-DEMO-TRIP", "KB-DEMO-FUEL"), "not_generated", []),
    (None, ("KB-DEMO-STATUS",), "not_generated", []),             # nothing was given to cite
    (KB_NO_HIT, ("KB-DEMO-NIGHT",), "not_generated", []),         # in the knowledge base, not given
    (KB, ("KB-DEMO-TRIP", "KB-DEMO-STATUS"), "attached",
     [citation_of("KB-DEMO-STATUS"), citation_of("KB-DEMO-TRIP")]),
    (None, (), "attached", []),
], ids=["not given", "one not given", "no knowledge", "no hit", "given", "none"])
def test_ac3_as4_checks_the_cited_codes_of_any_planner(tmp_path, knowledge, cited, status, citations):
    output = ExplainOutput("計畫狀態：CONDITIONAL。", cited)
    stubs = []

    def make(transport):
        stubs.append(StubPlanner(output, transport))
        return stubs[-1]

    transport_reply = PLAIN_EXPLAIN  # not used: the stub answers EXPLAIN
    result, transport = run_plan(tmp_path, transport_reply, knowledge=knowledge, planner=make)
    assert transport.explain_calls() == []
    assert len(stubs[0].requests) == 1
    assert result["explanation"]["planner_text_status"] == status
    assert result["explanation"]["citations"] == citations


def test_ac3_as4_refuses_cited_codes_changed_after_the_output_was_built(tmp_path):
    output = ExplainOutput("計畫狀態：CONDITIONAL。", ("KB-DEMO-TRIP",))
    object.__setattr__(output, "cited_doc_ids", ["KB-DEMO-TRIP"])          # not a tuple any more
    result, _ = run_plan(tmp_path, PLAIN_EXPLAIN, knowledge=KB, planner=lambda t: StubPlanner(output, t))
    assert result["explanation"]["planner_text_status"] == "not_generated"
    assert result["explanation"]["citations"] == []


# ================================================================ AC(4): a text rule 5 refuses has no citation

@pytest.mark.parametrize("cited", [["KB-DEMO-STATUS"], []])
def test_ac4_a_planner_text_refused_by_rule_5_is_rejected_with_no_citation(tmp_path, cited):
    result, _ = run_plan(tmp_path, kb_reply("計畫狀態：CONDITIONAL。23:59 抵達。", cited), knowledge=KB)
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "rejected" and explanation["planner_text"] is None
    assert explanation["citations"] == []
    assert origins(result) == [("template", "PASS"), ("planner", "FAIL"), ("final_output", "PASS")]
    assert "23:59" not in json.dumps(explanation, ensure_ascii=False)


# ================================================================ AC(5): query_terms

def candidate(status="CONDITIONAL", rules=None, **extra) -> dict:
    rows = rules or [(1, "PASS", "R1_WITHIN_LIMIT"), (2, "FAIL", "R2_BELOW_RESERVE"),
                     (3, "UNKNOWN", "R3_FORECAST_UNAVAILABLE"), (4, "UNKNOWN", "R4_NO_SOURCE")]
    out = {"plan_id": "P0-20261122-0815", "plan_status": status,
           "departure_time": "2026-11-22T08:15:00+08:00", "eta_typ_end": "2026-11-22T15:07:00+08:00",
           "eta_safe_end": "2026-11-22T15:43:00+08:00", "time_limit": "2026-11-22T17:00:00+08:00",
           "time_margin_s": 4620, "fuel_plan": {"checkpoints": [{"checkpoint_id": "RS-0a1b2c3d4e-CP02",
                                                                 "refuel_planned": True}]},
           "rule_results": [{"rule_id": n, "result": r, "reason_code": c, "message": "示範訊息 23.5 公里"}
                            for n, r, c in rows]}
    out.update(extra)
    return out


def summary(road_names=("示範公路", "示範山路", "示範公路")) -> dict:
    return {"route_id": "RS-0a1b2c3d4e", "trip_type": "round_trip", "distance_m": 123456,
            "engine_time_s": 9876, "road_names": list(road_names), "route_name": "示範起點 → 示範終點"}


def test_ac5_each_kind_of_term():
    terms = query_terms(candidate(), summary(), "round_trip")
    assert type(terms) is frozenset
    assert terms == {"rule_1_PASS", "R1_WITHIN_LIMIT", "rule_2_FAIL", "R2_BELOW_RESERVE",     # (1), (2)
                     "rule_3_UNKNOWN", "R3_FORECAST_UNAVAILABLE", "rule_4_UNKNOWN", "R4_NO_SOURCE",
                     "status_CONDITIONAL",                                                   # (3)
                     "trip_round",                                                           # (4)
                     "示範公路", "示範山路"}                                                   # (5)
    assert "trip_one_way" in query_terms(candidate(), summary(), "one_way")
    assert "trip_round" not in query_terms(candidate(), summary(), "one_way")
    assert dict(TRIP_TERMS) == {"round_trip": "trip_round", "one_way": "trip_one_way"}
    for status in ("FEASIBLE", "CONDITIONAL", "INFEASIBLE"):
        assert f"status_{status}" in query_terms(candidate(status), summary(), "round_trip")


@pytest.mark.parametrize("road_names", [
    (), ("示範公路",), (" 示範公路 ", "示範公路", "示範山路"), ("示範公路", "123"), ("示範公路", "   "), ("123",),
], ids=repr)
def test_ac5_the_road_names_are_the_explain_road_names_of_cl_pln_4(road_names):
    """The same list EXPLAIN gets: stripped, without repeats, and none at all when one is not usable."""
    roads = A._road_list(road_names)
    terms = query_terms(candidate(), summary(road_names), "round_trip")
    codes = query_terms(candidate(), summary(()), "round_trip")
    assert terms - codes == set(roads)


def test_ac5_in_the_integration_the_road_terms_are_the_road_names_sent(tmp_path):
    result, transport = run_plan(tmp_path, kb_reply(), knowledge=KB)
    _, payload = explain_sent(transport)
    terms = query_terms(integ.recommended(result), result["route"], "round_trip")
    codes = query_terms(integ.recommended(result), dict(result["route"], road_names=[]), "round_trip")
    assert sorted(terms - codes) == sorted(payload["road_names"]) == ["Synthetic Road 1", "Synthetic Road 2"]


def _scalars(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from _scalars(v)
    elif isinstance(value, list):
        for v in value:
            yield from _scalars(v)
    elif value is not None:
        yield value


def test_ac5_no_value_time_coordinate_or_trip_description_text_is_a_term(tmp_path):
    result, _ = run_plan(tmp_path, kb_reply(), knowledge=KB)
    rec, route = integ.recommended(result), result["route"]
    terms = query_terms(rec, route, "round_trip")
    reason_classes = {c for code in REASON_CODES.values() for c in code.reason_classes}   # e.g. NO_SOURCE
    allowed_values = (set(route["road_names"]) | set(REASON_CODES) | reason_classes
                      | {"PASS", "FAIL", "UNKNOWN", "CONDITIONAL"})
    values = [str(v) for v in _scalars(rec) if str(v) not in allowed_values]
    values += [str(v) for k, v in route.items() if k != "road_names" and not isinstance(v, (dict, list))]
    values += [integ.TEXT_PLAIN, integ.TEXT, *integ.TEXT_PLAIN.split("，")]
    for term in terms:
        assert term not in values, term
        assert not any(term == v or (len(v) > 3 and v in term) for v in values if v not in REASON_CODES), term
    # every term is one of the five kinds
    import re
    for term in terms:
        assert (re.fullmatch(r"rule_[1-4]_(PASS|FAIL|UNKNOWN)", term) or term in REASON_CODES
                or re.fullmatch(r"status_(FEASIBLE|CONDITIONAL|INFEASIBLE)", term)
                or term in ("trip_round", "trip_one_way") or term in route["road_names"]), term
    # synthetic sentinels in every other field never reach the terms
    marked = candidate(departure_time=SECRET, plan_id=SECRET, eta_safe_end=SECRET, note=SECRET)
    for term in query_terms(marked, dict(summary(), route_name=SECRET, distance_m=SECRET), "round_trip"):
        assert "SECRET" not in term and "24.1234" not in term


def test_ac5_deterministic():
    first = query_terms(candidate(), summary(), "round_trip")
    shuffled = candidate(rules=[(4, "UNKNOWN", "R4_NO_SOURCE"), (2, "FAIL", "R2_BELOW_RESERVE"),
                                (1, "PASS", "R1_WITHIN_LIMIT"), (3, "UNKNOWN", "R3_FORECAST_UNAVAILABLE")])
    assert query_terms(shuffled, summary(), "round_trip") == first
    assert all(query_terms(candidate(), summary(), "round_trip") == first for _ in range(3))


@pytest.mark.parametrize("args,kind", [
    ((candidate(rules=[(1, "PASS", "R1_WITHIN_LIMIT"), (2, "PASS", "R2_FUEL_OK"),
                       (3, "PASS", "R3_NO_ALERT_IN_RANGE")]), summary(), "round_trip"), ValueError),
    ((candidate(rules=[(1, "PASS", "R1_WITHIN_LIMIT"), (1, "PASS", "R1_WITHIN_LIMIT"),
                       (3, "PASS", "R3_NO_ALERT_IN_RANGE"), (4, "PASS", "R4_NO_EVENT")]), summary(), "round_trip"),
     ValueError),
    ((candidate(rules=[(1, "PASS", "R1_WITHIN_LIMIT"), (2, "PASS", "R2_FUEL_OK"), (3, "PASS", "R3_NO_ALERT_IN_RANGE"),
                       (4, "PASS", "R4_NO_EVENT"), (5, "PASS", "R5_TRACEABLE")]), summary(), "round_trip"), ValueError),
    ((candidate(rules=[(1, "FAIL", "R1_WITHIN_LIMIT"), (2, "PASS", "R2_FUEL_OK"), (3, "PASS", "R3_NO_ALERT_IN_RANGE"),
                       (4, "PASS", "R4_NO_EVENT")]), summary(), "round_trip"), ValueError),
    ((candidate(rules=[(1, "PASS", "R2_FUEL_OK"), (2, "PASS", "R2_FUEL_OK"), (3, "PASS", "R3_NO_ALERT_IN_RANGE"),
                       (4, "PASS", "R4_NO_EVENT")]), summary(), "round_trip"), ValueError),
    ((candidate(rules=[(1, "PASS", "R1_UNKNOWN_CODE"), (2, "PASS", "R2_FUEL_OK"),
                       (3, "PASS", "R3_NO_ALERT_IN_RANGE"), (4, "PASS", "R4_NO_EVENT")]), summary(), "round_trip"),
     ValueError),
    ((candidate("MAYBE"), summary(), "round_trip"), ValueError),
    ((candidate(), summary(), "loop"), ValueError),
    ((candidate(), summary(), None), ValueError),
    ((candidate(rule_results=()), summary(), "round_trip"), TypeError),
    ((candidate(), dict(summary(), road_names=("示範公路",)), "round_trip"), TypeError),
    ((candidate(), dict(summary(), road_names=["示範公路", 7]), "round_trip"), ValueError),
    (([SECRET], summary(), "round_trip"), TypeError),
    ((candidate(), SECRET, "round_trip"), TypeError),
], ids=["rule 4 missing", "rule 1 twice", "rule 5", "result and code disagree", "code of another rule",
        "unknown code", "unknown status", "unknown trip type", "no trip type", "rule results not a list",
        "road names not a list", "a road name not a str", "candidate not a mapping", "summary not a mapping"])
def test_ac5_a_candidate_that_does_not_fit_is_refused_with_a_fixed_message(args, kind):
    try:
        raise RuntimeError(SECRET)
    except RuntimeError:
        with pytest.raises(kind) as info:
            query_terms(*args)
    error = info.value
    assert error.__cause__ is None and error.__context__ is None
    assert "SECRET" not in str(error) and "示範" not in str(error)


# ================================================================ AC(6): the EXPLAIN_KB_SYSTEM text (DD-KB-7)

DD_KB_7_TEXT = ("kb_excerpts 是知識庫的摘要，每筆有 doc_id。說明中使用某筆摘要的內容時，把它的 doc_id 放進 "
                "cited_doc_ids；沒有使用就不放。只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的"
                "狀態。不得寫出 kb_excerpts 以外的知識或出處。text 中不寫 doc_id。說明 unknown_rules 中的規則時，若 "
                "kb_excerpts 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），要在說明中使用相關摘要的內容（可以改寫，"
                "但不加入摘要以外的內容），並把用到的摘要的 doc_id 放進 cited_doc_ids；沒有相關的摘要時不必使用。")
"""DD-KB-7's added rules, word for word from SPEC-KB v1.1 section 5.1: the five sentences of v1 (SPEC-KB v1
section 5), then the rule v1.1 adds."""

DD_KB_7_V1_TEXT = ("kb_excerpts 是知識庫的摘要，每筆有 doc_id。說明中使用某筆摘要的內容時，把它的 doc_id 放進 "
                   "cited_doc_ids；沒有使用就不放。只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的"
                   "狀態。不得寫出 kb_excerpts 以外的知識或出處。text 中不寫 doc_id。")
"""DD-KB-7 v1's five added rules, word for word from SPEC-KB v1 section 5."""

DD_KB_7_V11_RULE = ("說明 unknown_rules 中的規則時，若 kb_excerpts 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），"
                    "要在說明中使用相關摘要的內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 doc_id 放進 "
                    "cited_doc_ids；沒有相關的摘要時不必使用。")
"""The rule DD-KB-7 v1.1 adds, without its leading 「- 」, word for word from SPEC-KB v1.1 section 5.1."""

EXPLAIN_KB_SYSTEM_V1_SHA256 = "649f29c95a9bde0114827e04210ad2cac20232f69a07cff25e4f907736b60e33"
"""SHA-256 of the UTF-8 bytes of `EXPLAIN_KB_SYSTEM` (SPEC-KB v1) measured at the BASE of TI-RB-KB7
(worklog docs/governance/records/worklog/issue-96.md, KB7-AC3)."""

EXPLAIN_KB_SYSTEM_V11_SHA256 = "454df82b016c8a2f27b94385fe0f24131d39b13d07ac6c6887a81f534ab4c012"
"""SHA-256 of the UTF-8 bytes of `EXPLAIN_KB_SYSTEM` with the DD-KB-7 rules of SPEC-KB v1.1 (KB7-AC3)."""


def _kb_lines() -> list[str]:
    return [line for line in XK.EXPLAIN_KB_SYSTEM.split("\n")
            if line.startswith("- ") and line not in PR.EXPLAIN_SYSTEM.split("\n")]


def test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word():
    rules = [line for line in PR.EXPLAIN_SYSTEM.split("\n") if line.startswith("- ")]
    assert len(rules) == 17                                  # the common rules and the EXPLAIN rules (frozen)
    kb_lines = XK.EXPLAIN_KB_SYSTEM.split("\n")
    for rule in rules:
        assert rule in kb_lines, rule
    explain_block = PR.EXPLAIN_SYSTEM.split("\n\n")[2]
    assert explain_block.startswith("這一步是 EXPLAIN：") and explain_block in XK.EXPLAIN_KB_SYSTEM
    assert XK.EXPLAIN_KB_SYSTEM.startswith(PR._ROLE + "\n\n" + PR._COMMON_RULES + "\n\n" + explain_block + "\n")
    for element in pln5.COMMON_ELEMENTS + pln5.STEP_ELEMENTS["explain"]:
        assert element in XK.EXPLAIN_KB_SYSTEM, element


def test_ac6_the_dd_kb_7_rules_are_added_word_for_word():
    added = _kb_lines()
    sentences = [s + "。" for s in DD_KB_7_TEXT.split("。") if s]
    assert added == ["- " + s for s in sentences]
    assert "".join(line[2:] for line in added) == DD_KB_7_TEXT
    assert DD_KB_7_TEXT not in PR.EXPLAIN_SYSTEM and "kb_excerpts" not in PR.EXPLAIN_SYSTEM


def test_ac6_the_output_schema_text_is_attached_once_at_the_end():
    marker = "輸出的 JSON Schema：\n"
    assert XK.EXPLAIN_KB_SYSTEM.count(marker) == 1
    assert json.loads(XK.EXPLAIN_KB_SYSTEM.split(marker, 1)[1]) == XK.EXPLAIN_KB_OUTPUT_SCHEMA
    assert json.dumps(PR.EXPLAIN_OUTPUT_SCHEMA, ensure_ascii=False, indent=2) not in XK.EXPLAIN_KB_SYSTEM


def test_ac6_the_schemas_of_dd_kb_6_3():
    schema = XK.EXPLAIN_KB_INPUT_SCHEMA
    assert schema["additionalProperties"] is False
    assert list(schema["properties"]) == LM9_KEYS + ["kb_excerpts"] == schema["required"]
    assert {k: v for k, v in schema["properties"].items() if k != "kb_excerpts"} == PR.EXPLAIN_INPUT_SCHEMA["properties"]
    items = schema["properties"]["kb_excerpts"]
    assert items["minItems"] == 1 and items["maxItems"] == 3
    assert items["items"]["additionalProperties"] is False and items["items"]["required"] == ["doc_id", "excerpt"]
    out = XK.EXPLAIN_KB_OUTPUT_SCHEMA
    assert out["additionalProperties"] is False and out["required"] == ["text", "cited_doc_ids"]
    assert out["properties"]["text"] == PR.EXPLAIN_OUTPUT_SCHEMA["properties"]["text"]
    cited = out["properties"]["cited_doc_ids"]
    assert cited["maxItems"] == 3 and cited["uniqueItems"] is True
    assert cited["items"]["pattern"] == "^KB(-[A-Z]{2,12}){1,4}$"
    assert sorted(XK.__all__) == ["EXPLAIN_KB_INPUT_SCHEMA", "EXPLAIN_KB_OUTPUT_SCHEMA", "EXPLAIN_KB_SYSTEM"]


def test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules():
    prompt = XK.EXPLAIN_KB_SYSTEM
    assert not set("这们说时间数据输选择") & set(prompt)
    assert not text_problem(prompt)
    allowed = "\n".join(pln5.EXPLAIN_NEGATIVE_RULES)
    assert con1._wording_violations("X = " + repr(prompt), allowed) == []
    lines = prompt.split("\n")
    assert all(any(line.startswith(rule) for line in lines) for rule in pln5.EXPLAIN_NEGATIVE_RULES)


def test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word():
    """KB7-AC2, KB7-AC3: the rule of SPEC-KB v1.1 section 5.1 is the last added rule, once, right after
    「- text 中不寫 doc_id。」 and right before the output schema."""
    rule = "- " + DD_KB_7_V11_RULE
    assert _kb_lines()[-1] == rule
    assert XK._KB_RULES[-1] == rule and len(XK._KB_RULES) == 6
    assert XK.EXPLAIN_KB_SYSTEM.count(DD_KB_7_V11_RULE) == 1
    assert "\n- text 中不寫 doc_id。\n" + rule + "\n\n輸出的 JSON Schema：\n" in XK.EXPLAIN_KB_SYSTEM
    assert DD_KB_7_V11_RULE.count("。") == 1 and DD_KB_7_V11_RULE.endswith("。")
    assert not any(c.isascii() and c.isdigit() for c in rule)
    assert "/" not in rule and "\\" not in rule and "\n" not in rule


def test_ac6_v11_the_v1_rules_are_unchanged_and_first():
    """KB7-AC2: the five rules of v1 come first, word for word and in their order; there are six."""
    v1_lines = ["- " + s + "。" for s in DD_KB_7_V1_TEXT.split("。") if s]
    assert len(v1_lines) == 5
    assert _kb_lines()[:5] == v1_lines
    assert len(_kb_lines()) == 6
    assert list(XK._KB_RULES[:5]) == v1_lines
    assert DD_KB_7_TEXT == DD_KB_7_V1_TEXT + DD_KB_7_V11_RULE


def test_ac6_v11_only_one_line_is_added_to_the_v1_prompt():
    """KB7-AC3: without 「\\n」 and the new rule, the prompt is the SPEC-KB v1 prompt of the BASE."""
    assert h(XK.EXPLAIN_KB_SYSTEM.replace("\n- " + DD_KB_7_V11_RULE, "", 1)) == EXPLAIN_KB_SYSTEM_V1_SHA256


def test_ac6_v11_the_prompt_bytes_are_pinned():
    """KB7-AC3: the SPEC-KB v1.1 prompt."""
    assert h(XK.EXPLAIN_KB_SYSTEM) == EXPLAIN_KB_SYSTEM_V11_SHA256


def test_ac6_v11_the_rule_names_only_fields_that_exist():
    """KB7-AC2, KB7-AC4: the names in the rule are fields of the DD-KB-6 (3) schemas; the rule is not
    in the prompt sent without a knowledge base."""
    for name in ("unknown_rules", "kb_excerpts", "doc_id", "cited_doc_ids"):
        assert name in DD_KB_7_V11_RULE, name
    inputs = XK.EXPLAIN_KB_INPUT_SCHEMA["properties"]
    assert "unknown_rules" in inputs and "kb_excerpts" in inputs
    assert "doc_id" in inputs["kb_excerpts"]["items"]["required"]
    assert "cited_doc_ids" in XK.EXPLAIN_KB_OUTPUT_SCHEMA["properties"]
    assert DD_KB_7_V11_RULE not in PR.EXPLAIN_SYSTEM


def _file_sha256(path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


FROZEN = {
    "src/moto_copilot/planner/llm/prompts.py": "de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3",
    "experiments/e2/prompts.py": "d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c",
    "src/moto_copilot/planner/llm/budget.py": "c147f4221f8fb2484322f738559937ddb055d93424c403bac6e77e6299200441",
    "src/moto_copilot/planner/llm/transport.py": "923fbbe87b5eac64c5b5a4cc80b9b9fb2b99b30d7693da9b079b21741f99d99f",
    "src/moto_copilot/planner/llm/privacy.py": "773cbd3e38afb755b9ddbbc48ba8c8e4849e7019d22be28817332d51d31cd9c8",
}


@pytest.mark.parametrize("path", sorted(FROZEN))
def test_ac6_the_frozen_llm_files_are_unchanged(path):
    """Both prompts.py (the same values as tests/test_e2_runner.py), budget.py, transport.py and
    privacy.py keep their bytes (SPEC-KB section 6.0, D-39)."""
    assert _file_sha256(ROOT / path) == FROZEN[path]


# ================================================================ AC(7): imports

def _project_and_other(path, module):
    names = pln2._imports(path.read_text(encoding="utf-8"), module)
    project = sorted(n for n in names if n.startswith("moto_copilot."))
    other = sorted(n for n in names if not n.startswith("moto_copilot.") and n.split(".")[0] != "__future__")
    return project, other


def test_ac7_kb_query_imports_only_plan_and_the_assembly_by_ast():
    path = PLANNER_DIR / "kb_query.py"
    project, other = _project_and_other(path, "moto_copilot.planner.kb_query")
    assert project == ["moto_copilot.plan.schema.PLAN_STATUSES", "moto_copilot.plan.schema.RULE_RESULTS",
                       "moto_copilot.plan.tables.REASON_CODES", "moto_copilot.planner.assemble._fixed",
                       "moto_copilot.planner.assemble._no_chain", "moto_copilot.planner.assemble._road_list"]
    assert other == ["collections.abc.Mapping", "types.MappingProxyType"]
    assert pln2._io_violations(path.read_text(encoding="utf-8")) == []


def test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast():
    path = PLANNER_DIR / "llm" / "explain_kb.py"
    project, other = _project_and_other(path, "moto_copilot.planner.llm.explain_kb")
    assert project == ["moto_copilot.planner.llm._fixed", "moto_copilot.planner.llm.prompts"]
    assert other == ["copy"]
    assert pln2._io_violations(path.read_text(encoding="utf-8")) == []


FORBIDDEN_LOADED = ("anthropic", "openai", "httpx", "requests", "urllib3", "aiohttp", "urllib.request", "http",
                    "socket", "ssl", "logging", "experiments")


def _loaded(module: str) -> list[str]:
    code = ("import json, sys\n"
            f"sys.path.insert(0, {str(SRC_DIR)!r})\n"
            f"import {module}\n"
            "print(json.dumps({'isolated': sys.flags.isolated, 'modules': sorted(sys.modules)}))\n")
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True,
                          cwd=SRC_DIR)
    report = json.loads(done.stdout)
    assert report["isolated"] == 1
    assert module in report["modules"]
    return report["modules"]


@pytest.mark.parametrize("module", ["moto_copilot.planner.kb_query", "moto_copilot.planner.llm.explain_kb"])
def test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging(module):
    loaded = _loaded(module)
    for name in FORBIDDEN_LOADED:
        assert not any(n == name or n.startswith(name + ".") for n in loaded), name
    if module.endswith("kb_query"):
        assert not any(n.startswith("moto_copilot.planner.llm") for n in loaded)
    assert "moto_copilot.kb.vocabulary" not in loaded


def test_ac7_validator_still_does_not_import_planner():
    validator_dir = SRC_DIR / "moto_copilot" / "validator"
    paths = sorted(validator_dir.glob("*.py"))
    assert paths
    for path in paths:
        module = "moto_copilot.validator." + (path.stem if path.name != "__init__.py" else "__init__")
        names = pln2._imports(path.read_text(encoding="utf-8"), module)
        assert not any(n == "moto_copilot.planner" or n.startswith("moto_copilot.planner.") for n in names), path.name
    loaded = _loaded("moto_copilot.validator")
    assert not any(n == "moto_copilot.planner" or n.startswith("moto_copilot.planner.") for n in loaded)


def test_ac7_dd_kb_1_the_planner_imports_only_kb_store():
    for path in sorted(PLANNER_DIR.rglob("*.py")):
        module = ".".join(path.relative_to(SRC_DIR).with_suffix("").parts)
        names = pln2._imports(path.read_text(encoding="utf-8"), module)
        kb = [n for n in names if n == "moto_copilot.kb" or n.startswith("moto_copilot.kb.")]
        assert all(n.startswith("moto_copilot.kb.store.") for n in kb), (path.name, kb)


@pytest.mark.parametrize("path", NEW_FILES[:2])
def test_e7_wording_of_the_new_modules(path):
    source = (ROOT / path).read_text(encoding="utf-8")
    assert con1._wording_violations(source, "") == []
    lowered = source.lower()
    for phrase in ("percentile", "p90", "official warning", "google", "more accurate", "only on your",
                   "stays on", "never leaves", "只留在", "不會離開", "validated", "guarantee", "已驗證", "驗證過"):
        assert phrase not in lowered, phrase


# ================================================================ the types (DD-KB-6 (2), (3))

def _with(request, **changes) -> ExplainInput:
    values = {f.name: getattr(request, f.name) for f in dataclasses.fields(ExplainInput)}
    values.update(changes)
    return ExplainInput(**values)


def test_explain_input_kb_excerpts_default_bounds_and_types():
    request = pln5.explain_from_plan_result()
    assert request.kb_excerpts == ()
    three = [excerpt_of(d) for d in HIT_ORDER]
    assert _with(request, kb_excerpts=three).kb_excerpts == tuple(three)          # a list becomes a tuple
    with pytest.raises(ValueError):
        _with(request, kb_excerpts=three + [excerpt_of("KB-DEMO-FUEL")])
    with pytest.raises(ValueError):
        _with(request, kb_excerpts=(excerpt_of("KB-DEMO-TRIP"), excerpt_of("KB-DEMO-TRIP")))
    for bad in ("KB-DEMO-TRIP", ({"doc_id": "KB-DEMO-TRIP", "excerpt": "示範"},), (None,), None):
        with pytest.raises(TypeError) as info:
            _with(request, kb_excerpts=bad)
        assert "示範" not in str(info.value)
    assert repr(_with(request, kb_excerpts=three)) == repr(request)               # CL-PLN-14: no excerpt


def test_explain_output_cited_doc_ids():
    assert ExplainOutput("說明").cited_doc_ids == ()                                # the LM-9 way still works
    assert ExplainOutput("說明", ["KB-DEMO-TRIP"]).cited_doc_ids == ("KB-DEMO-TRIP",)
    assert ExplainOutput("說明", ("KB-AB", "KB-ABCDEFGHIJKL-AB-CD-EF")).cited_doc_ids == ("KB-AB", "KB-ABCDEFGHIJKL-AB-CD-EF")
    for bad, kind in ((("KB-DEMO-TRIP",) * 2, ValueError), (("KB-AB", "KB-CD", "KB-EF", "KB-GH"), ValueError),
                      (("KB-1",), ValueError), (("KB-DEMO-TRIP\n",), ValueError), (("kb-demo",), ValueError),
                      (("KB-A",), ValueError), (("KB-AB-CD-EF-GH-IJ",), ValueError), (("",), ValueError),
                      ("KB-DEMO-TRIP", TypeError), ((1,), TypeError), (None, TypeError)):
        with pytest.raises(kind) as info:
            ExplainOutput("說明", bad)
        assert "KB-DEMO" not in str(info.value) and "kb-demo" not in str(info.value)
    assert repr(ExplainOutput("說明", ("KB-DEMO-TRIP",))) == "ExplainOutput()"


def test_plan_context_knowledge_must_be_a_knowledge_base_or_none(tmp_path):
    store = integ.store_route(tmp_path)
    for bad in (kb_bytes(), {"entries": []}, "KB-DEMO", KB.entries):
        with pytest.raises(TypeError) as info:
            integ.context(Recorder(), store=store, knowledge=bad)
        assert str(info.value) == "PlanContext.knowledge must be a KnowledgeBase or None"
        assert info.value.__cause__ is None and info.value.__context__ is None
    assert integ.context(Recorder(), store=store, knowledge=KB).knowledge is KB
    assert repr(integ.context(Recorder(), store=store, knowledge=KB)) == "PlanContext()"


def test_the_step_api_is_unchanged():
    assert sorted(S.__all__) == ["LlmPlanner", "explain_payload", "parse_reply", "replan_payload", "understand_payload"]
    with pytest.raises(ValueError):
        parse_reply(kb_reply(), "explain_kb")
    assert parse_reply(kb_reply(), "explain") is None                     # the LM-9 schema: no cited_doc_ids
    assert sorted(Q.__all__) == ["TRIP_TERMS", "query_terms"]
    assert getattr(query_terms, "_planner_run_boundary", False) is True


def test_explain_input_accepts_the_search_results_through_the_assembly(tmp_path):
    """`assemble.explain_input` passes `kb_excerpts` as given (DD-KB-6 (2))."""
    result, _ = run_plan(tmp_path, kb_reply(), knowledge=KB)
    assert result["explanation"]["citations"] == []
    with pytest.raises(TypeError):
        A.explain_input({}, {}, object(), "round_trip", kb_excerpts=())


@pytest.mark.parametrize("path", NEW_FILES)
def test_lf_line_endings(path):
    pln3.test_lf_line_endings(path)
