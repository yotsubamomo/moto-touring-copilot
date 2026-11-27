"""A1 and A2: one question each (SPEC-E2 v1 GR-1 to GR-5, EA-1, EA-2 with CL-E2-11; E2-6; H-1, H-2).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.2, the Ticket in
section 6.6 and CL-E2-11 in section 14; the ruling is `decision-20261127-issue50-rs-qda.md`).

- `run_a1(question, transport)`: one call through `transport.send(system, user_text)` (the
  product `AnthropicTransport`, `transport.a1_transport`), with `prompts.compose_system(A1_SYSTEM)`
  and `prompts.question_user_text(question)`; no tool and no number of any product function
  (DD-E2-5(2)).
- `run_a2(question, transport, toolbox)`: at most `A2_MAX_MODEL_CALLS` (10, the MVP setting of
  GR-1, not validated) calls through `transport.send_turn(system, messages, tools)` (E2's
  `transport.ToolTransport`), with `compose_system(A2_SYSTEM)`, the same user text and the
  `toolbox`'s definitions (`tools.Toolbox`); each tool call is run by the toolbox and its output is
  sent back as a `tool_result` (`is_error` for a refused input). When the tenth reply still asks
  for tools, nothing more is sent: `no_answer` (`turn_limit`). This module does not import
  `tools.py`; the caller gives the toolbox.

What a reply becomes (EA-2, CL-E2-11):

| reply | `outcome` | `no_answer_kind` | fields |
| --- | --- | --- | --- |
| JSON that fits `prompts.EA1_OUTPUT_SCHEMA`, with this question's id and valid times | `plan` or `refusal` (as declared) | null | as written |
| API `refusal` stop reason | `refusal` | `model_refusal` | CL-E2-11 (c): all empty |
| text that is not one JSON object, or does not fit the schema, has another question id or an impossible time | `no_answer` | `invalid_output` | all empty |
| `max_tokens` | `no_answer` | `truncated` | all empty |
| tool calls after the tenth call (A2) | `no_answer` | `turn_limit` | all empty |

"All empty" is CL-E2-11 (c): `plan_status`, the four times and `explanation` null, the two refuel
lists and `unknown_items` empty, the four `rule_results` null; nothing is taken from an invalid
output. A schema mismatch is `invalid_output` like unparsable JSON, as the product's LM-2 does
(`output_validation_error` is A3's rule 5 and V-9 check, which A1 and A2 do not have).

Infrastructure failures are not answers (EA-2, RN-6): `api_error`, `unexpected_stop`,
`model_mismatch`, `not_configured` and `budget` from the transport, a transport that raises or
gives something else (`api_error`), and a request that the privacy check refuses
(`privacy_block`) raise `GroupStop(reason)`; the question is not completed and nothing is retried.

Privacy (GR-5, H-2): before each call the system prompt, the user text, every tool output and the
tool definitions are checked with `planner.llm.privacy` (`text_problem` and `serialized_problem` on
texts, `outgoing_problem` on JSON objects). The assistant content of earlier replies is sent back
unchanged as the API requires and is not checked again: it is what the model wrote, and its
thinking signatures are opaque.

The result is a `GroupResult`: `answer` is EA-1 without `group` and `status_origin` (the Runner adds
them, EA-1; `complete_answer`), `trace` the requests, replies, tool calls and tool outputs for
the Runner's retention (RN-8; no key, header or environment value is in it), `model_calls` the
number of calls sent. Results with scripted transports show what the program does with those
replies only; they are not a language model's behaviour and not E2 results.

Imports: the standard library, `jsonschema`, `prompts.py`, and `planner.llm.privacy` and
`planner.llm.transport` (for `TransportFailure`) of the product; no `tools.py`, `pace`, `sources`,
`routing`, `routes`, `validator` or `anthropic` (DD-E2-5(2), (3)). No network, no file, no log.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import math
import re
from collections.abc import Mapping
from typing import NamedTuple

import jsonschema

from moto_copilot.planner.llm.privacy import outgoing_problem, serialized_problem, text_problem
from moto_copilot.planner.llm.transport import TransportFailure

import prompts  # experiments/e2/prompts.py (GR-2 to GR-4, EA-1)

__all__ = [
    "A2_MAX_MODEL_CALLS",
    "GROUP_STATUS_ORIGIN",
    "STOP_REASONS",
    "GroupResult",
    "GroupStop",
    "complete_answer",
    "empty_answer",
    "parse_answer",
    "run_a1",
    "run_a2",
]

A2_MAX_MODEL_CALLS = 10
"""GR-1: at most 10 model calls for one A2 question (the MVP setting, not validated); the same value
as `manifest.SETTINGS["a2_max_model_calls"]`."""

GROUP_STATUS_ORIGIN = {"A1": "llm_declared", "A2": "llm_declared"}
"""EA-1: A1 and A2 declare their status (A3 is `validator`, E2-7)."""

STOP_REASONS = ("api_error", "unexpected_stop", "model_mismatch", "not_configured", "budget", "privacy_block")
"""RN-6: the reasons that stop the run instead of giving an answer."""

_ANSWER_REASONS = {"refusal": ("refusal", "model_refusal"), "truncated": ("no_answer", "truncated")}
_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\+08:00")
_TIME_FIELDS = ("departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at")
_VALIDATOR = jsonschema.Draft202012Validator(copy.deepcopy(prompts.EA1_OUTPUT_SCHEMA))


class GroupStop(Exception):
    """RN-6: an infrastructure failure or a refused request; `reason` is one of `STOP_REASONS`."""

    def __init__(self, reason: str) -> None:
        if reason not in STOP_REASONS:
            reason = "api_error"
        super().__init__(f"the question was stopped: {reason}")
        self.reason = reason


class GroupResult(NamedTuple):
    answer: dict
    trace: tuple
    model_calls: int


# ================================================================ EA-1 answers

def empty_answer(question_id: str, outcome: str, kind: str) -> dict:
    """CL-E2-11 (c): a `no_answer` or `model_refusal` answer, with nothing taken from any output."""
    if not (outcome == "no_answer" or (outcome, kind) == ("refusal", "model_refusal")):
        raise ValueError("empty_answer is for no_answer and model_refusal")
    return {"question_id": question_id, "outcome": outcome, "no_answer_kind": kind, "plan_status": None,
            "departure_at": None, "arrival_end_typ_at": None, "arrival_end_safe_at": None,
            "refuel_checkpoint_ids": [], "refuel_station_names": [], "civil_dusk_at": None,
            "rule_results": {"1": None, "2": None, "3": None, "4": None}, "unknown_items": [],
            "explanation": None}


def complete_answer(answer: Mapping, group: str) -> dict:
    """EA-1: the answer with `group` and `status_origin` added, in the order of the 15 keys."""
    if group not in GROUP_STATUS_ORIGIN:
        raise ValueError("complete_answer is for A1 and A2")
    out = {"question_id": answer["question_id"], "group": group, "status_origin": GROUP_STATUS_ORIGIN[group]}
    for key in prompts.ANSWER_KEYS[1:]:
        out[key] = copy.deepcopy(answer[key])
    return out


def _no_repeated_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("a repeated key")
    return dict(pairs)


def _no_constant(name):
    raise ValueError("NaN or Infinity")


def _finite_float(literal):
    value = float(literal)
    if not math.isfinite(value):
        raise ValueError("a number that is not finite")
    return value


def _has_surrogate(value) -> bool:
    if type(value) is str:
        return any("\ud800" <= ch <= "\udfff" for ch in value)
    if type(value) is dict:
        return any(_has_surrogate(k) or _has_surrogate(v) for k, v in value.items())
    if type(value) is list:
        return any(_has_surrogate(v) for v in value)
    return False


def _valid_time(value) -> bool:
    if value is None:
        return True
    if type(value) is not str or not _TIME.fullmatch(value):
        return False
    try:
        dt.datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def parse_answer(text, question_id: str) -> dict | None:
    """EA-1 from a final reply, or None (`invalid_output`): the text from the first `{` to the last
    `}`, parsed refusing repeated keys, NaN, Infinity and lone surrogates, checked against
    `prompts.EA1_OUTPUT_SCHEMA`; the `question_id` must be this question's and each time a real
    `+08:00` time."""
    if type(text) is not str:
        return None
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return None
    try:
        data = json.loads(text[start:end + 1], object_pairs_hook=_no_repeated_keys,
                          parse_constant=_no_constant, parse_float=_finite_float)
    except (ValueError, RecursionError):
        return None
    if type(data) is not dict or _has_surrogate(data):
        return None
    if next(iter(_VALIDATOR.iter_errors(data)), None) is not None:
        return None
    if data["question_id"] != question_id or not all(_valid_time(data[k]) for k in _TIME_FIELDS):
        return None
    return {key: data[key] for key in prompts.ANSWER_KEYS}


def _final(text, question_id: str) -> dict:
    answer = parse_answer(text, question_id)
    return empty_answer(question_id, "no_answer", "invalid_output") if answer is None else answer


def _failure_answer(failure: TransportFailure, question_id: str) -> dict:
    reason = failure.reason
    if reason in _ANSWER_REASONS:
        outcome, kind = _ANSWER_REASONS[reason]
        return empty_answer(question_id, outcome, kind)
    raise GroupStop(reason)


# ================================================================ privacy (GR-5)

def _text_ok(text: str) -> bool:
    return not text_problem(text) and not serialized_problem(text)


def _object_ok(value: dict) -> bool:
    if outgoing_problem(value):
        return False
    try:
        return not serialized_problem(json.dumps(value, ensure_ascii=False, allow_nan=False))
    except (TypeError, ValueError):
        return False


def _check_texts(*texts: str) -> None:
    if not all(type(t) is str and _text_ok(t) for t in texts):
        raise GroupStop("privacy_block")


def _check_object(value: dict) -> None:
    if not _object_ok(value):
        raise GroupStop("privacy_block")


# ================================================================ A1

def run_a1(question: Mapping, transport) -> GroupResult:
    """GR-4: A1's one call for one question."""
    question_id = question["question_id"]
    system = prompts.compose_system(prompts.A1_SYSTEM)
    user_text = prompts.question_user_text(question)
    _check_texts(system, user_text)
    reply, failed = None, False
    try:
        reply = transport.send(system, user_text)
    except Exception:  # noqa: BLE001 - a transport that raises is an API error; nothing is kept
        failed = True
    if failed or not (type(reply) is str or type(reply) is TransportFailure):
        raise GroupStop("api_error")
    entry = {"call": 1, "request": {"system": system, "user": user_text},
             "reply": {"text": reply} if type(reply) is str else {"failure": reply.reason}}
    answer = _final(reply, question_id) if type(reply) is str else _failure_answer(reply, question_id)
    return GroupResult(answer, (entry,), 1)


# ================================================================ A2

def _tool_result(call, output) -> tuple[dict, dict]:
    content = output.content
    _check_object(content)
    text = json.dumps(content, ensure_ascii=False, allow_nan=False)
    block = {"type": "tool_result", "tool_use_id": call.id, "content": text, "is_error": bool(output.is_error)}
    record = {"id": call.id, "name": call.name, "input": copy.deepcopy(call.input),
              "output": copy.deepcopy(content), "is_error": bool(output.is_error)}
    return block, record


def run_a2(question: Mapping, transport, toolbox) -> GroupResult:
    """GR-4: A2's calls with tools for one question (at most `A2_MAX_MODEL_CALLS`)."""
    question_id = question["question_id"]
    system = prompts.compose_system(prompts.A2_SYSTEM)
    user_text = prompts.question_user_text(question)
    tools = toolbox.definitions()
    _check_texts(system, user_text)
    _check_object({"tools": tools})
    messages: list = [{"role": "user", "content": user_text}]
    trace = []
    for call_number in range(1, A2_MAX_MODEL_CALLS + 1):
        request = {"system": system, "messages": copy.deepcopy(messages), "tools": copy.deepcopy(tools)}
        reply, failed = None, False
        try:
            reply = transport.send_turn(system, copy.deepcopy(messages), copy.deepcopy(tools))
        except Exception:  # noqa: BLE001 - a transport that raises is an API error; nothing is kept
            failed = True
        if failed:
            raise GroupStop("api_error")
        if type(reply) is TransportFailure:
            trace.append({"call": call_number, "request": request, "reply": {"failure": reply.reason}})
            return GroupResult(_failure_answer(reply, question_id), tuple(trace), call_number)
        stop = getattr(reply, "stop", None)
        if stop not in ("end_turn", "tool_use"):
            raise GroupStop("api_error")
        entry = {"call": call_number, "request": request,
                 "reply": {"stop": stop, "content": copy.deepcopy(list(reply.content))}, "tool_calls": []}
        trace.append(entry)
        if stop == "end_turn":
            return GroupResult(_final(reply.text, question_id), tuple(trace), call_number)
        if call_number == A2_MAX_MODEL_CALLS:
            entry["tool_calls"] = [{"id": c.id, "name": c.name, "input": copy.deepcopy(c.input), "run": False}
                                   for c in reply.tool_calls]
            break
        results = []
        for call in reply.tool_calls:
            block, record = _tool_result(call, toolbox.run(call.name, copy.deepcopy(call.input)))
            results.append(block)
            entry["tool_calls"].append(record)
        messages.append({"role": "assistant", "content": copy.deepcopy(list(reply.content))})
        messages.append({"role": "user", "content": results})
    return GroupResult(empty_answer(question_id, "no_answer", "turn_limit"), tuple(trace), A2_MAX_MODEL_CALLS)
