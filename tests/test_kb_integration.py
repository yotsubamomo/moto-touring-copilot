"""KB-3 (SPEC-KB v1 section 17, CL-KB-5; SKB-AC2 read by CL-KB-6): the committed knowledge base
`src/moto_copilot/kb/content/kb-v1.json` (L1) and the committed product vocabulary
`src/moto_copilot/kb/content/vocabulary-v1.json` (L2), read by KB-1 and used through KB-2's
`start_plan` -> `plan`.

The two content files are read as they are committed (`Path.read_bytes()` from the repository
root) and given to `kb.store.load_kb` and `kb.vocabulary.load_vocabulary`; nothing of them is
copied into this file except the entry codes and vocabulary codes asserted literally. Every other
input is synthetic (CL-KB-7): the Rider Profile, the pace table, the stations, the dusk, rule 3 and
the route of tests/test_integration_pln.py. The route is a synthetic route snapshot (Snapshot
Mode, synthetic road names); its geometry is not a real road between the places named in the
free text, and SKB-AC2 does not ask it to be.

The Planner is `LlmPlanner` over a scripted transport: both replies (UNDERSTAND and EXPLAIN) are
scripted JSON texts. The results only show what the program does with these scripted replies; they
are not the language model's behaviour, not a real run of AB-9 and not results of E2, and AB-9 is
not recorded PASS because of them (SPEC-KB section 8). No test opens a network connection or makes
an Anthropic client, and no `SpendAuthorization` is made. The knowledge base entries are summaries
of public sources, not facts this project has verified (DD-KB-9).

AC (1) to (5) of CL-KB-5 are named in the test names; AC (6) is the mutation run and AC (7), (8)
the closing checks, recorded in docs/governance/records/worklog/issue-90.md.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import socket
import sys
import types
from collections.abc import MutableMapping
from pathlib import Path

import pytest

import test_integration_pln as integ
import test_plan_con1 as con1
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot.kb.store import KnowledgeBase, load_kb, search
from moto_copilot.kb.vocabulary import LoadedVocabulary, load_vocabulary
from moto_copilot.planner.kb_query import query_terms
from moto_copilot.planner.llm import explain_kb as XK
from moto_copilot.planner.llm import prompts as PR
from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem
from moto_copilot.planner.llm.steps import LlmPlanner
from moto_copilot.planner.profile import PlaceVocabulary
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import ResolvedRoute
from moto_copilot.routing import RouteFailure, ValhallaClient, get_route

ROOT = con1.ROOT
KB_FILE = ROOT / "src" / "moto_copilot" / "kb" / "content" / "kb-v1.json"
VOCABULARY_FILE = ROOT / "src" / "moto_copilot" / "kb" / "content" / "vocabulary-v1.json"

# The scenario (CL-KB-5 AC(2)): three different landmarks of vocabulary-v1, the ones the DA suggests.
ORIGIN_REF, VIA_REF, DEST_REF = "LM-03", "LM-04", "LM-02"
FREE_TEXT = "從東勢區公所出發，經谷關到武嶺來回，整趟不休息。"
EXPLAIN_TEXT = "計畫狀態：CONDITIONAL。"
CITED = ["KB-CWA-SUNTIME", "KB-CWA-POP"]
# CL-KB-5 AC(3): the search result derived by the DA from kb-v1's tags, DD-KB-3 and CL-KB-1.
EXPECTED_HITS = ["KB-CWA-POP", "KB-CWA-ALTITUDE", "KB-CWA-SUNTIME"]
# CL-KB-5 AC(4): the Citations follow the order of the excerpts sent (DD-KB-6 (5)).
EXPECTED_CITED = ["KB-CWA-POP", "KB-CWA-SUNTIME"]


# ================================================================ AC(5): no network, no LLM client

class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network_no_llm(monkeypatch):
    """No socket connects; `anthropic` is a fake module whose `Anthropic` cannot be built."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a KB-3 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    fake = types.ModuleType("anthropic")

    class NoClient:
        def __init__(self, *args, **kwargs):
            raise _NetworkUsed("an Anthropic client in a KB-3 test")

    fake.Anthropic = NoClient
    monkeypatch.setitem(sys.modules, "anthropic", fake)


def test_ac5_the_guards_are_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("example.invalid", 443))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(_NetworkUsed):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()
    import anthropic
    with pytest.raises(_NetworkUsed):
        anthropic.Anthropic()


# ================================================================ AC(1): the committed content files

def read_content() -> tuple[bytes, bytes, KnowledgeBase, LoadedVocabulary]:
    """The two committed files, read as bytes and given to KB-1 as they are."""
    kb_raw = KB_FILE.read_bytes()
    vocabulary_raw = VOCABULARY_FILE.read_bytes()
    return kb_raw, vocabulary_raw, load_kb(kb_raw), load_vocabulary(vocabulary_raw)


def test_ac1_the_two_committed_content_files_are_read_by_kb1():
    kb_raw, vocabulary_raw, kb, loaded = read_content()
    assert type(kb) is KnowledgeBase and type(loaded) is LoadedVocabulary
    assert kb.version == hashlib.sha256(kb_raw).hexdigest()
    assert loaded.version == hashlib.sha256(vocabulary_raw).hexdigest()
    assert kb.kb_version == "KB-v1"
    assert len(kb.entries) == 10
    assert loaded.vocabulary_version == "VOCAB-v1"
    assert len(loaded.sources) == 8
    assert type(loaded.vocabulary) is PlaceVocabulary
    assert len(loaded.vocabulary.options) == 19
    kinds = {o.ref_id: o.kind for o in loaded.vocabulary.options}
    assert {kinds[r] for r in (ORIGIN_REF, VIA_REF, DEST_REF)} == {"landmark"}
    assert len({ORIGIN_REF, VIA_REF, DEST_REF}) == 3
    assert {e.doc_id for e in kb.entries} >= set(EXPECTED_HITS)


# ================================================================ the scripted run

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


def understand_reply() -> str:
    """UNDERSTAND of FREE_TEXT: a round trip over three vocabulary-v1 landmarks, no break,
    `rest_policy = none`; the other fields are those of `test_integration_pln.plain_reply`."""
    return integ.plain_reply(origin={"ref_id": ORIGIN_REF},
                             destination={"ref_id": DEST_REF, "entry_ref_id": None},
                             via=[{"ref_id": VIA_REF}])


def explain_reply() -> str:
    return json.dumps({"text": EXPLAIN_TEXT, "cited_doc_ids": CITED}, ensure_ascii=False)


class VocabularyResolver:
    """The resolver of this file: it checks that the route request names the vocabulary-v1 codes
    of the UNDERSTAND reply and reads the synthetic route of `test_integration_pln.store_route`
    in Snapshot Mode, as `test_integration_pln.Resolver` does (no engine call)."""

    def __init__(self, store):
        self.store = store
        self.calls: list[tuple[dict, str]] = []

    def __call__(self, route_request, data_mode):
        self.calls.append((copy.deepcopy(route_request), data_mode))
        assert route_request["origin"]["ref_id"] == ORIGIN_REF
        assert [p["ref_id"] for p in route_request["via"]] == [VIA_REF]
        assert route_request["destination"]["ref_id"] == DEST_REF
        assert route_request["target_gpx_ref"] is None
        assert data_mode == "snapshot"
        trip_type = route_request["trip_type"]
        route = get_route(eng.engine_request(trip_type), store=self.store,
                          client=ValhallaClient(eng.refusing_transport), snapshot_mode=True)
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, self.store.load(route.snapshot_id),
                             copy.deepcopy(integ.WAYPOINTS[trip_type]))


def run_scenario(tmp_path, *, record=None):
    """CL-KB-5 AC(2): one run of `start_plan` with the committed vocabulary and knowledge base.
    With `record` (a monkeypatch), the files opened and the environment variables read while
    `start_plan` runs are recorded and returned."""
    _, _, kb, loaded = read_content()
    transport = Recorder(understand_reply(), explain_reply())
    resolver = VocabularyResolver(integ.store_route(tmp_path / "store"))
    ctx = integ.context(transport, resolver=resolver, vocabulary=loaded.vocabulary, knowledge=kb,
                        planner=LlmPlanner(transport))
    form = integ.form(free_text=FREE_TEXT)
    opened: list[str] = []
    environment: list[str] = []
    if record is None:
        outcome = start_plan(form, ctx)
    else:
        with record.context() as m:
            _record_opens(m, opened)
            m.setattr(os, "environ", _RecordingEnviron(os.environ, environment))
            outcome = start_plan(form, ctx)
    return outcome, transport, resolver, kb, loaded, opened, environment


# ---------------------------------------------------------------- recording what the run opens and reads

def _record_opens(m, opened: list[str]) -> None:
    real_open, real_os_open = io.open, os.open

    def recording_open(file, *args, **kwargs):
        if isinstance(file, (str, bytes, os.PathLike)):
            opened.append(os.fsdecode(file))
        return real_open(file, *args, **kwargs)

    def recording_os_open(path, *args, **kwargs):
        opened.append(os.fsdecode(path))
        return real_os_open(path, *args, **kwargs)

    m.setattr(io, "open", recording_open)
    m.setattr("builtins.open", recording_open)
    m.setattr(os, "open", recording_os_open)


class _RecordingEnviron(MutableMapping):
    """Stands for `os.environ` while the run goes on: every key read is recorded."""

    def __init__(self, real, log: list[str]):
        self._real, self._log = real, log

    def __getitem__(self, key):
        self._log.append(key)
        return self._real[key]

    def __setitem__(self, key, value):
        self._real[key] = value

    def __delitem__(self, key):
        del self._real[key]

    def __iter__(self):
        self._log.append("<iterated>")
        return iter(self._real)

    def __len__(self):
        return len(self._real)


def _inside(path: str, directory: Path) -> bool:
    try:
        Path(path).resolve().relative_to(directory.resolve())
    except ValueError:
        return False
    return True


# ================================================================ AC(2): the scenario

def test_ac2_start_plan_gives_a_plan_with_the_committed_vocabulary_and_knowledge_base(tmp_path):
    outcome, transport, resolver, kb, loaded, _, _ = run_scenario(tmp_path)
    assert type(outcome) is PlanOutcome                                    # no clarification question
    result = outcome.result
    assert result["result_kind"] == "plan"
    assert len(resolver.calls) == 1
    request, data_mode = resolver.calls[0]
    assert data_mode == "snapshot" and request["trip_type"] == "round_trip"
    assert request["target_gpx_ref"] is None
    # the scenario the DA derived the search from: rules 1 to 3 PASS, rule 4 UNKNOWN, CONDITIONAL
    rec = integ.recommended(result)
    rules = {r["rule_id"]: r for r in rec["rule_results"]}
    assert [rules[n]["result"] for n in (1, 2, 3, 4)] == ["PASS", "PASS", "PASS", "UNKNOWN"]
    assert rec["plan_status"] == "CONDITIONAL"


def test_ac1_only_the_two_content_files_and_tmp_path_are_opened_and_no_environment_is_read(
        tmp_path, monkeypatch):
    """CL-KB-5 AC(1): while the run goes on, no file of the repository is opened (the two content
    files are read before it) and no environment variable is read."""
    outcome, _, _, _, _, opened, environment = run_scenario(tmp_path, record=monkeypatch)
    assert type(outcome) is PlanOutcome and outcome.result["result_kind"] == "plan"
    in_repository = [p for p in opened if _inside(p, ROOT)]
    assert in_repository == []
    assert all(_inside(p, tmp_path) for p in opened if not _inside(p, Path(sys.prefix))), opened
    assert environment == []


# ================================================================ AC(3): the search and what is sent

def test_ac3_the_search_gives_the_literal_entries_and_only_their_code_and_excerpt_are_sent(tmp_path):
    outcome, transport, _, kb, loaded, _, _ = run_scenario(tmp_path)
    result = outcome.result
    assert len(transport.sent) == 2
    (system_1, text_1), (system_2, text_2) = transport.sent
    assert system_1 == PR.UNDERSTAND_SYSTEM
    assert system_2 == XK.EXPLAIN_KB_SYSTEM
    understand = json.loads(text_1)
    assert {o["ref_id"] for o in understand["vocabulary"]} == {o.ref_id for o in loaded.vocabulary.options}
    assert len(understand["vocabulary"]) == 19
    explain = json.loads(text_2)
    hits = search(kb, query_terms(integ.recommended(result), result["route"], "round_trip"))
    assert [x.doc_id for x in hits] == EXPECTED_HITS
    assert explain["kb_excerpts"] == [{"doc_id": x.doc_id, "excerpt": x.excerpt} for x in hits]
    assert all(list(x) == ["doc_id", "excerpt"] for x in explain["kb_excerpts"])
    urls = [e.source.url for e in kb.entries]
    for _, text in transport.sent:                                         # LM-6, no source address
        assert not serialized_problem(text)
        assert not outgoing_problem(json.loads(text))
        assert not any(url in text for url in urls)


# ================================================================ AC(4): the citations

def test_ac4_the_citations_are_not_empty_pass_the_schema_and_lead_to_the_searched_entries(tmp_path):
    outcome, transport, _, kb, _, _, _ = run_scenario(tmp_path)
    result = outcome.result
    assert plan.validate_plan_response(result) == []
    explanation = result["explanation"]
    assert explanation["planner_text_status"] == "attached"
    assert explanation["planner_text"] == EXPLAIN_TEXT
    citations = explanation["citations"]
    assert citations
    assert [c["doc_id"] for c in citations] == EXPECTED_CITED
    sent = [x["doc_id"] for x in json.loads(transport.sent[1][1])["kb_excerpts"]]
    by_id = {e.doc_id: e for e in kb.entries}
    for citation in citations:
        assert type(citation) is dict
        entry = by_id[citation["doc_id"]]
        assert citation == {"doc_id": entry.doc_id, "title": entry.title, "locator": entry.locator}
        assert citation["doc_id"] in sent
        assert entry.source.url.startswith("https://")
    assert [(e["text_origin"], e["result"]) for e in result["rule5_log"]] == [
        ("template", "PASS"), ("planner", "PASS"), ("final_output", "PASS")]
