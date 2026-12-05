"""The Planner's three steps over a transport (SPEC-PLN v1 LM-2, LM-5, LM-6, LM-8, LM-9, LM-11;
PD-IO; R-34-PLN45-1; C-4, C-5 of #36).

`LlmPlanner(transport)` implements `planner.types.PlannerSteps`: `understand(UnderstandInput)`,
`replan(ReplanInput)` and `explain(ExplainInput)`. Each step returns the output type of
`planner.types` (`UnderstandOutput`, `ReplanOutput`, `ExplainOutput`) or
`StepFailure(step, reason)`; it never returns anything else and never raises for what the
transport or the model does. Each step:

1. builds the input JSON with `understand_payload`, `replan_payload` or `explain_payload`, which
   give only the fields LM-9 lists (the names of `planner.types`), and checks it against the input
   schema of `planner.llm.prompts` (`additionalProperties: false` at every level: the whitelist of
   LM-6) and with `planner.llm.privacy.outgoing_problem` (LM-6), and then applies
   `planner.llm.privacy.serialized_problem` to the whole JSON text that would be sent (CL-PLN-21,
   CL-PLN-22: only the coordinate-pair and 5-decimal predicates, on both views, so numbers are
   checked in their written form; nothing is rounded; the `.gpx` and path checks stay on the
   string fields). If the input cannot be built, does not
   fit the schema or fails LM-6, the result is `privacy_block` and nothing is sent;
2. sends the system prompt and the JSON text (`ensure_ascii=False`, no NaN) once through
   `transport.send`. A `TransportFailure` gives its reason; a transport that raises or returns
   anything else gives `api_error`, and nothing of the exception is kept (LM-5, DD-PLN-5);
3. reads the reply (LM-2, `parse_reply`): the text from the first `{` to the last `}`, parsed by
   `json.loads` that refuses repeated keys, `NaN`, `Infinity` and numbers that are not finite
   (and lone surrogates in a string), checked against the output schema (integers must be JSON
   integers; `additionalProperties: false`), then built into the `planner.types` output. Any failure is `invalid_output`. There is
   no retry and nothing is generated again: one step is at most one call.

EXPLAIN with a knowledge base (SPEC-KB DD-KB-6 (3), (4)). When the `ExplainInput` has no
`kb_excerpts`, everything above is unchanged: the same input dict, `EXPLAIN_SYSTEM` and the
schemas of `planner.llm.prompts`, so what is sent is bit for bit what was sent before. When it has
excerpts, `explain_payload` adds `kb_excerpts` (`{doc_id, excerpt}` each), the input is checked
against `explain_kb.EXPLAIN_KB_INPUT_SCHEMA` and LM-6 in the same way, the system prompt is
`explain_kb.EXPLAIN_KB_SYSTEM` and the reply is read with `EXPLAIN_KB_OUTPUT_SCHEMA`
(`{text, cited_doc_ids}`). A cited code that is not the `doc_id` of an excerpt that was sent makes
the reply `invalid_output` (fail closed; the caller treats it as `not_generated`). A failure keeps
the step name `explain`. `parse_reply` still knows the three steps only.

What the caller does with a failure is LM-8 (PLN-6, PLN-4): UNDERSTAND -> `PlannerUnavailable`;
REPLAN -> `no_valid_change` (an empty `changes` is a well-formed proposal: PLN-4 ends with
`not_materially_different`); EXPLAIN -> `not_generated`. The meaning of an UNDERSTAND output (UN-1,
UN-2) is judged by `planner.understand.interpret`, not here.

A request of the wrong type is a program error: TypeError with a fixed message. Every public
function, method and constructor here is behind the package's error boundary
(`planner.llm._no_chain`, `_guarded`): what leaves has no `__cause__` and no `__context__`, also
when the caller is handling another exception, and an error that is not one of this package's own
(an argument-binding error, an error of a caller-supplied `send` accessor) is replaced by a fixed
one (R1-37-01, R2 6.1 of #37). In memory only: no file, no log, no environment variable (DD-PLN-4, LM-7). Results of
these steps with a scripted transport show what the program does with those replies only; they are
not the language model's behaviour, nor results of AB-1, AB-9 or E2.
"""
from __future__ import annotations

import copy
import json
import math

import jsonschema

from ..types import (
    DestinationChoice,
    ExplainInput,
    ExplainOutput,
    PlaceChoice,
    PlannerBreakRequest,
    PlannerConflict,
    ReplanChange,
    ReplanInput,
    ReplanOutput,
    StepFailure,
    UnderstandInput,
    UnderstandOutput,
)
from . import _fixed, _guarded, _no_chain, explain_kb, prompts
from .privacy import outgoing_problem, serialized_problem
from .transport import TRANSPORT_FAILURE_REASONS, TransportFailure

__all__ = [
    "LlmPlanner",
    "explain_payload",
    "parse_reply",
    "replan_payload",
    "understand_payload",
]


# ================================================================ strict JSON Schema validators

def _is_integer(checker, instance) -> bool:
    return type(instance) is int  # not bool, not 1.0


def _is_number(checker, instance) -> bool:
    return type(instance) is int or (type(instance) is float and math.isfinite(instance))


_Validator = jsonschema.validators.extend(
    jsonschema.Draft202012Validator,
    type_checker=jsonschema.Draft202012Validator.TYPE_CHECKER.redefine_many(
        {"integer": _is_integer, "number": _is_number}),
)


def _compile(schema: dict):
    """A validator over a private copy: changing the public dicts later changes nothing here."""
    private = copy.deepcopy(schema)
    _Validator.check_schema(private)
    return _Validator(private)


_INPUT = {
    "understand": _compile(prompts.UNDERSTAND_INPUT_SCHEMA),
    "replan": _compile(prompts.REPLAN_INPUT_SCHEMA),
    "explain": _compile(prompts.EXPLAIN_INPUT_SCHEMA),
}
_OUTPUT = {
    "understand": _compile(prompts.UNDERSTAND_OUTPUT_SCHEMA),
    "replan": _compile(prompts.REPLAN_OUTPUT_SCHEMA),
    "explain": _compile(prompts.EXPLAIN_OUTPUT_SCHEMA),
}
_SYSTEM = {
    "understand": prompts.UNDERSTAND_SYSTEM,
    "replan": prompts.REPLAN_SYSTEM,
    "explain": prompts.EXPLAIN_SYSTEM,
}
# DD-KB-6 (3): the EXPLAIN variant used only when the input has knowledge base excerpts. Kept apart
# from the three tables above, so `parse_reply` and an EXPLAIN input with no excerpt are unchanged.
_KB = "explain_kb"
_KB_INPUT = _compile(explain_kb.EXPLAIN_KB_INPUT_SCHEMA)
_KB_OUTPUT = _compile(explain_kb.EXPLAIN_KB_OUTPUT_SCHEMA)
_KB_SYSTEM = explain_kb.EXPLAIN_KB_SYSTEM


def _valid(validator, instance) -> bool:
    return next(iter(validator.iter_errors(instance)), None) is None


# ================================================================ LM-9: the input builders

def _rule(code) -> dict:
    return {"rule_id": code.rule_id, "reason_code": code.reason_code}


def _option(option) -> dict:
    return {"ref_id": option.ref_id, "kind": option.kind, "name": option.name,
            "aliases": list(option.aliases),
            "entries": [{"ref_id": ref_id, "name": name} for ref_id, name in option.entries]}


@_no_chain
def understand_payload(request: UnderstandInput) -> dict:
    """LM-9 UNDERSTAND input: `free_text`, `form` (`trip_type`, `plan_date`, `earliest_departure`,
    `latest_arrival`, `start_fuel_pct`, `has_target_gpx`), `vocabulary` (`ref_id`, `kind`, `name`,
    `aliases`, `entries` as `{ref_id, name}`) and `start_anchor` (`{ref_id, name}` or None)."""
    if type(request) is not UnderstandInput:
        raise _fixed(TypeError, "understand_payload takes an UnderstandInput")
    form = request.form
    anchor = request.start_anchor
    return {
        "free_text": request.free_text,
        "form": {"trip_type": form.trip_type, "plan_date": form.plan_date,
                 "earliest_departure": form.earliest_departure,
                 "latest_arrival": form.latest_arrival, "start_fuel_pct": form.start_fuel_pct,
                 "has_target_gpx": form.has_target_gpx},
        "vocabulary": [_option(o) for o in request.vocabulary],
        "start_anchor": None if anchor is None else {"ref_id": anchor.ref_id, "name": anchor.name},
    }


@_no_chain
def replan_payload(request: ReplanInput) -> dict:
    """LM-9 REPLAN input: RP-7, with the field names of `planner.types.ReplanInput`."""
    if type(request) is not ReplanInput:
        raise _fixed(TypeError, "replan_payload takes a ReplanInput")
    return {
        "round_index": request.round_index,
        "trip_type": request.trip_type,
        "deadline_label": request.deadline_label,
        "candidates": [{"departure": c.departure, "plan_status": c.plan_status,
                        "fail_rules": [_rule(x) for x in c.fail_rules],
                        "unknown_rules": [_rule(x) for x in c.unknown_rules],
                        "eta_safe_end": c.eta_safe_end} for c in request.candidates],
        "checkpoints": [{"checkpoint_id": c.checkpoint_id, "kind": c.kind, "label": c.label,
                         "leg": c.leg, "distance_km": c.distance_km} for c in request.checkpoints],
        "breaks": [{"checkpoint_id": b.checkpoint_id, "duration_min": b.duration_min,
                    "purpose": b.purpose, "origin": b.origin, "changeable": b.changeable}
                   for b in request.breaks],
        "refuel_stops": [{"checkpoint_id": s.checkpoint_id, "origin": s.origin,
                          "changeable": s.changeable} for s in request.refuel_stops],
        "refuel_duration_min": request.refuel_duration_min,
    }


@_no_chain
def explain_payload(request: ExplainInput) -> dict:
    """LM-9 EXPLAIN input, with the field names of `planner.types.ExplainInput`. `road_names` and
    `refuel_names` are passed as given, in their order (the lists of CL-PLN-4 point 4, made by
    PLN-6); nothing is added, dropped or rewritten here. With no knowledge base excerpt the dict is
    exactly the LM-9 one; with excerpts (DD-KB-6 (3)) `kb_excerpts` is added last, each excerpt as
    `{doc_id, excerpt}` in the order given (no title, locator or source is sent)."""
    if type(request) is not ExplainInput:
        raise _fixed(TypeError, "explain_payload takes an ExplainInput")
    payload = {
        "plan_status": request.plan_status,
        "departure": request.departure,
        "eta_typ": request.eta_typ,
        "eta_safe": request.eta_safe,
        "time_limit": request.time_limit,
        "margin_min": request.margin_min,
        "distance_km": request.distance_km,
        "road_names": list(request.road_names),
        "refuel_names": list(request.refuel_names),
        "unknown_rules": [_rule(x) for x in request.unknown_rules],
        "deadline_label": request.deadline_label,
        "trip_type_label": request.trip_type_label,
    }
    if request.kb_excerpts:
        payload["kb_excerpts"] = [{"doc_id": x.doc_id, "excerpt": x.excerpt} for x in request.kb_excerpts]
    return payload


_BUILD = {"understand": understand_payload, "replan": replan_payload, "explain": explain_payload}


def _outgoing(step: str, request) -> tuple[str | None, str, tuple[str, ...]]:
    """Step 1 of the module text: the JSON text to send (or None: `privacy_block`), the table it
    was checked with (`step`, or `explain_kb` for an EXPLAIN input with knowledge base excerpts,
    DD-KB-6 (3)) and the `doc_id`s of the excerpts in the text that is sent (DD-KB-6 (4))."""
    text, ok, kind, sent_ids = None, False, step, ()
    try:
        payload = _BUILD[step](request)
        if step == "explain" and "kb_excerpts" in payload:
            kind = _KB
            sent_ids = tuple(x["doc_id"] for x in payload["kb_excerpts"])
        schema = _KB_INPUT if kind == _KB else _INPUT[step]
        if _valid(schema, payload) and not outgoing_problem(payload):
            text = json.dumps(payload, ensure_ascii=False, allow_nan=False)
            ok = type(text) is str and not serialized_problem(text)    # CL-PLN-21, CL-PLN-22
    except Exception:  # noqa: BLE001 - what cannot be built and checked is not sent
        ok = False
    return (text if ok else None), kind, sent_ids


# ================================================================ LM-2: reading the reply

def _no_repeated_keys(pairs: list) -> dict:
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise _fixed(ValueError, "a repeated key")
    return dict(pairs)


def _no_constant(name: str):
    raise _fixed(ValueError, "NaN or Infinity")


def _finite_float(literal: str) -> float:
    value = float(literal)
    if not math.isfinite(value):
        raise _fixed(ValueError, "a number that is not finite")
    return value


def _has_surrogate(value) -> bool:
    """A lone surrogate (for example from a `\\ud800` escape) is not text that can be shown."""
    if type(value) is str:
        return any("\ud800" <= ch <= "\udfff" for ch in value)
    if type(value) is dict:
        return any(_has_surrogate(k) or _has_surrogate(v) for k, v in value.items())
    if type(value) is list:
        return any(_has_surrogate(v) for v in value)
    return False


def _parse(text: str, step: str) -> dict | None:
    if type(text) is not str:
        return None
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return None
    data, ok = None, False
    schema = _KB_OUTPUT if step == _KB else _OUTPUT[step]
    try:
        data = json.loads(text[start:end + 1], object_pairs_hook=_no_repeated_keys,
                          parse_constant=_no_constant, parse_float=_finite_float)
        ok = type(data) is dict and not _has_surrogate(data) and _valid(schema, data)
    except Exception:  # noqa: BLE001 - LM-2: any failure is invalid_output
        ok = False
    return data if ok else None


@_no_chain
def parse_reply(text: str, step: str) -> dict | None:
    """LM-2: the reply's JSON object for `step` (`understand`, `replan` or `explain`), or None when
    there is none, it cannot be parsed (repeated keys, NaN, Infinity included) or it does not fit
    the step's output schema."""
    if type(step) is not str or step not in _OUTPUT:
        raise _fixed(ValueError, "parse_reply takes the name of a step")
    return _parse(text, step)


def _understand_output(d: dict) -> UnderstandOutput:
    origin, destination = d["origin"], d["destination"]
    return UnderstandOutput(
        trip_type=d["trip_type"],
        origin=None if origin is None else PlaceChoice(origin["ref_id"]),
        destination=None if destination is None else DestinationChoice(
            destination["ref_id"], destination["entry_ref_id"]),
        via=tuple(PlaceChoice(v["ref_id"]) for v in d["via"]),
        route_text=d["route_text"],
        unresolved_names=tuple(d["unresolved_names"]),
        break_requests=tuple(PlannerBreakRequest(place=b["place"], direction=b["direction"],
                                                 duration_min=b["duration_min"],
                                                 source_text=b["source_text"])
                             for b in d["break_requests"]),
        rest_policy=d["rest_policy"],
        conflicts=tuple(PlannerConflict(c["field"], c["free_text_value"]) for c in d["conflicts"]),
        refuel_requests=tuple(d["refuel_requests"]),
    )


def _replan_output(d: dict) -> ReplanOutput:
    return ReplanOutput(tuple(ReplanChange(kind=c["kind"], checkpoint_id=c["checkpoint_id"],
                                           to_duration_min=c["to_duration_min"])
                              for c in d["changes"]))


def _explain_output(d: dict) -> ExplainOutput:
    return ExplainOutput(d["text"])


def _explain_kb_output(d: dict) -> ExplainOutput:
    return ExplainOutput(d["text"], tuple(d["cited_doc_ids"]))


_CONVERT = {"understand": _understand_output, "replan": _replan_output, "explain": _explain_output,
            _KB: _explain_kb_output}
_OUTPUT_TYPE = {"understand": UnderstandOutput, "replan": ReplanOutput, "explain": ExplainOutput,
                _KB: ExplainOutput}


def _output(step: str, text: str, sent_ids: tuple[str, ...] = ()):
    """Step 3 of the module text: the `planner.types` output, or None (`invalid_output`). For
    `explain_kb`, every cited code must be the `doc_id` of an excerpt that was sent (`sent_ids`);
    a code that was not sent makes the output not valid (DD-KB-6 (4), fail closed)."""
    out, ok = None, False
    try:
        data = _parse(text, step)
        if data is not None:
            out = _CONVERT[step](data)
            ok = type(out) is _OUTPUT_TYPE[step]
            if ok and step == _KB:
                ok = all(code in sent_ids for code in out.cited_doc_ids)
    except Exception:  # noqa: BLE001 - a reply that does not build the output is invalid_output
        ok = False
    return out if ok else None


# ================================================================ LM-11: the Planner

def _reason(reply) -> str:
    """The reason of a `TransportFailure` (read again: a frozen object can still be changed)."""
    reason = None
    try:
        reason = object.__getattribute__(reply, "reason")
    except AttributeError:
        reason = None
    if type(reason) is str and reason in TRANSPORT_FAILURE_REASONS:
        return reason
    return "api_error"


def _run(step: str, request, transport):
    text, kind, sent_ids = _outgoing(step, request)
    if text is None:
        return StepFailure(step, "privacy_block")             # LM-6: nothing is sent
    system = _KB_SYSTEM if kind == _KB else _SYSTEM[step]    # DD-KB-6 (3)
    reply, failed = None, False
    try:
        reply = transport.send(system, text)                 # one call; no retry (LM-2)
    except Exception:  # noqa: BLE001 - LM-5, DD-PLN-5: the exception is not kept
        failed = True
    if failed:
        return StepFailure(step, "api_error")
    if type(reply) is TransportFailure:
        return StepFailure(step, _reason(reply))
    if type(reply) is not str:
        return StepFailure(step, "api_error")
    output = _output(kind, reply, sent_ids)                  # the failure keeps the step name
    return StepFailure(step, "invalid_output") if output is None else output


@_guarded
class LlmPlanner:
    """LM-11: `PlannerSteps` over a transport. See the module text."""

    __slots__ = ("_transport",)

    @_no_chain
    def __init__(self, transport) -> None:
        usable = False
        try:  # a caller-supplied `send` accessor may raise; nothing of it is kept
            usable = callable(getattr(transport, "send", None))
        except Exception:  # noqa: BLE001 - not a usable transport
            usable = False
        if not usable:
            raise _fixed(TypeError, "LlmPlanner needs a transport with a send method")
        self._transport = transport

    @_no_chain
    def understand(self, request: UnderstandInput) -> UnderstandOutput | StepFailure:
        if type(request) is not UnderstandInput:
            raise _fixed(TypeError, "LlmPlanner.understand takes an UnderstandInput")
        return _run("understand", request, self._transport)

    @_no_chain
    def replan(self, request: ReplanInput) -> ReplanOutput | StepFailure:
        if type(request) is not ReplanInput:
            raise _fixed(TypeError, "LlmPlanner.replan takes a ReplanInput")
        return _run("replan", request, self._transport)

    @_no_chain
    def explain(self, request: ExplainInput) -> ExplainOutput | StepFailure:
        if type(request) is not ExplainInput:
            raise _fixed(TypeError, "LlmPlanner.explain takes an ExplainInput")
        return _run("explain", request, self._transport)

    def __repr__(self) -> str:
        return "LlmPlanner()"
