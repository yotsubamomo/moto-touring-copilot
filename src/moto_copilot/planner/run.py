"""The entry point of one planning run (SPEC-PLN v1 RN-1 to RN-3; CL-PLN-2, CL-PLN-10, CL-PLN-15,
CL-PLN-16; R-34-PLN6-1, R-34-PLN6-2, R-35-PLN6-1 to 3, R-36-PLN6-1, R-37-PLN6-1; PLN-6).

`moto_copilot.planner.run` is the entry point for the interface (CL-PLN-10): `start_plan(form, ctx)`
and `continue_plan(pending, answers, ctx)` return one `Outcome`:

- `FormBlocked(errors)`: the form check (PLN-1) found errors; nothing else ran and the Planner was
  not called (S26). `errors` are the FM-2 codes with their fixed texts only.
- `PlannerUnavailable(message)`: the UNDERSTAND step failed (any `StepFailure`, also
  `privacy_block`, or an output that is not valid, LM-8); TX-PLANNER-UNAVAILABLE; no PlanResult.
- `RefuelUnsupported(messages)` (UN-7) and `BreakBlocked(messages)` (CQ-8, BR-2). These two and
  `PreparationFailed` are re-exported: they are the very class objects of PLN-2
  (`planner.types.RefuelUnsupported`, `planner.types.BreakBlocked`) and PLN-3
  (`planner.evaluate.PreparationFailed`), not new classes (R-34-PLN6-1). The DD-CON-2 boundary of
  their constructors belongs to the module that defines them; this module is responsible for the
  classes and functions it defines itself (CL-PLN-24). Building one of the three directly with an
  unknown keyword or a wrong number of arguments gives Python's own argument-binding error, which
  names the keyword and keeps the caller's exception: a recorded limit (hardening is TI-PLN-ERR-1).
  The caller never builds an `Outcome` object itself; it recognises the ones this module returns
  with `isinstance` and reads their fields.
- `Clarification(request, pending)`: the one round of questions (CQ-1 to CQ-7). This is
  `planner.run.Clarification` (CL-PLN-23), not PLN-2's `planner.types.Clarification`: `request` is
  the ClarificationRequest (a new copy at each read; it passed `plan.validate_plan_response`) and
  `pending` is an opaque `PendingRun` that only this module makes (it holds PLN-2's
  `PendingPlan`, the checked form, the vocabulary and the Profile). The caller recognises it with
  `isinstance(outcome, run.Clarification)` and gives `pending`, unchanged and in the same
  process, back to `continue_plan` with a `PlanContext` of the same vocabulary and Profile; it
  does not read it, serialise it, copy it to another process or give it to
  `planner.understand.apply_answers` (which refuses it). `continue_plan` refuses anything that is
  not a `PendingRun` (also PLN-2's `PendingPlan`, `planner.types.Clarification` and None) with a
  fixed-message TypeError. PLN-2's `planner.types.Clarification` is used only between `interpret`
  and `apply_answers` and is never a result of this module.
- `PreparationFailed(message)`: the route catalog could not be built (EV-1, CL-PLN-2); no
  PlanResult.
- `PlanOutcome(result)`: a PlanResult (`plan`, `infeasible`, `route_error`, `evaluation_failed` or
  `output_validation_error`) that passed `plan.validate_plan_response` (AS-7).

The flow (RN-2): the form check -> the vocabulary and Profile check
(`check_vocabulary_for_profile`, R-34-PLN6-2) -> the road events evidence check (CL-PLN-16) -> the
injected evidence check (TL-5, S8; rule 3's `area_evidence` included, SPEC-WX WX-3) -> UNDERSTAND
through `ctx.planner` -> the interpretation and the questions (PLN-2) or -> `ctx.resolve_route` (a
`RouteFailure` is a route error) -> only with `ctx.route_tools`: the route tools binding (SPEC-CONF
DD-CONF-10, see below) -> the route preparation (PLN-3; an EV-4 failure is
`evaluation_failed`, and nothing after it runs) -> the mapping of the rider's breaks (BR-*; a route
catalog that does not fit is `evaluation_failed` at TX-STEP 「路線目錄的準備」) -> the break-free ETA of AR-2 (CL-PLN-15: `guarded_eta` with
`departure_time = earliest_departure` and no break; a failure is `evaluation_failed` at TX-STEP-ETA
of `earliest_departure`) -> round 0 (`arrange_round0` only, with BR-5's refuel breaks; R-36-PLN6-1)
-> the evaluation and the replanning (`plan_rounds`, PLN-3 and PLN-4) -> the result (AS-*,
`planner.assemble`). `continue_plan` goes on after the questions and does not call UNDERSTAND. The
first step that fails decides the outcome.

Errors, not outcomes. A wrong argument type, a form that did not pass the check given to
`continue_plan`, a vocabulary that does not fit the Profile (CL-PLN-13 (3)), a road events source
without its `EV-ROAD` evidence (CL-PLN-16), injected `live_api` evidence in Snapshot Mode (S8), a
missing answer (CQ-8), an arrangement `plan_rounds` refuses (CL-PLN-18) and a result that does not
pass `plan.validate_plan_response` (`PlanResultInvalid`, AS-7) raise, and so do the route tools
errors of DD-CONF-10 (see below); they are configuration or
program errors and are never turned into an outcome or a plan. They are checked before UNDERSTAND
where RN-2 puts them, so the Planner is not called then. Every error leaves through the error
boundary of `planner.assemble` (R1-38-01, R1-38-02): it keeps its builtin kind, has a fixed
message that names a step or a field and never a value (an error of another module or a builtin
error, such as an unknown keyword, is replaced by one), `PlanResultInvalid` keeps its V-IDs, and
nothing is chained (no `__cause__`, no `__context__`), also when the caller is handling another
exception. The constructors and the setters of this module's classes, the generated ones of
`PlanContext` included, are behind the same boundary (DD-CON-2).

The injected tools. An exception of the Planner's UNDERSTAND step is `PlannerUnavailable`; of
EXPLAIN, `not_generated`; of REPLAN, `no_valid_change` (PLN-4). The resolver is `ctx.resolve_route`
(PD-INJ, until G-RREQ): an exception, a result that is neither a `ResolvedRoute` nor a
`RouteFailure`, a `RouteFailure` with a code outside the six of SPEC-001 4.13, or a route that is
not the one of the request (its trip type, its route source, its GPX reference or, for `routing`,
its `RS-` code against its snapshot) gives the route error `routing_unavailable`: no route is
adopted and no plan is made (DD-PLN-5). Nothing of an exception is kept.

Single LLM (RN-3): one plan calls UNDERSTAND at most once (`start_plan` only), REPLAN at most twice
(PLN-4) and EXPLAIN at most once (AS-4, only when the template passed rule 5).

The knowledge base (SPEC-KB DD-KB-6). `ctx.knowledge` is None by default, and then nothing of this
paragraph happens: the run is the same as before SPEC-KB. With a `kb.store.KnowledgeBase`, a plan
with a recommended candidate searches it once before AS-4 with the terms of
`planner.kb_query.query_terms` (rule results, reason codes, plan status, trip type and the
template's road names; DD-KB-5) and gives the 0 to 3 excerpts to EXPLAIN with the EXPLAIN input.
The excerpts' sources reach the result only as the Citations of an attached Planner text
(`assemble.rule5_gate`, DD-KB-6 (5)). UNDERSTAND and REPLAN do not use it (DD-KB-8). The knowledge
base is given by the caller as an object; this module opens no file.

The route tools (SPEC-CONF DD-CONF-10). `ctx.route_tools` is None by default, and then nothing of
this paragraph happens: the run is the same as before SPEC-CONF. A caller that knows the route only
after UNDERSTAND (the product) gives a callable `(ResolvedRoute, PlanForm) -> types.RouteTools`.
After `ctx.resolve_route` gave a route of the request and before `prepare_route`, it is called once
(a run that stops at a route error or at the questions never calls it; `continue_plan` calls it once
after the answers). Its four values replace `ctx.dusk`, `ctx.stations`, `ctx.road_events` and
`ctx.rule3` in a new `PlanContext` (built with `dataclasses.replace`, so it is checked again), then
CL-PLN-16 and TL-5 are checked again for the form's `data_mode`; every later step (the route
preparation, the Evidence, the evaluation, the replanning and the assembly) uses the new context.
An exception of the call, a result that is not a `RouteTools` or a failing check is a fixed-message
error with no chain, never an outcome: it is not turned into `routing_unavailable` and not into
UNKNOWN (that would write a program error as missing data). This step is deterministic code; no
language model takes part in it, and it is not the PLANNER_ACQUIRE of Algorithm 1 line 08.

This module makes no `SpendAuthorization` and imports nothing of `moto_copilot.planner.llm`, no
LLM client, no HTTP client and not `moto_copilot.pace` (DD-PLN-2, R-37-PLN6-1, R-35-PLN6-3): the
Planner is the caller's `ctx.planner`, and every ETA comes from `planner.evaluate`. In memory only:
no file, no log, no environment variable (DD-PLN-4). Results of a run with a scripted Planner show
what the program does with those replies; they are not the language model's behaviour.
"""
from __future__ import annotations

import copy
import dataclasses
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta

from ..kb.store import KnowledgeBase, search
from ..plan import fmt_date, fmt_time, texts, validate_plan_response
from ..routing import RouteFailure
from .assemble import (
    PlanResultInvalid,
    _call_fixed,
    _fixed,
    _guarded,
    _no_chain,
    compose_template,
    evidence,
    explain_input,
    infeasibility_report,
    mask_names,
    plan_request,
    plan_result,
    route_error,
    route_name,
    route_summary,
    rule5_gate,
)
from .breaks import BreakArrangementError, arrange_round0, map_rider_breaks
from .evaluate import (
    EvaluationError,
    PreparationFailed,
    candidate_plan_id,
    failed_round,
    guarded_eta,
    prepare_route,
)
from .form import FormError, PlanForm, check_form
from .kb_query import query_terms
from .profile import PlaceVocabulary, RiderProfile, check_ref_id, check_vocabulary_for_profile
from .replan import plan_rounds
from .types import (
    BreakBlocked,
    DuskInput,
    PaceInputs,
    RefuelUnsupported,
    ResolvedRoute,
    RoadEventsInput,
    RouteTools,
    Rule3Input,
    StationInputs,
    StepFailure,
    UnderstandForm,
    UnderstandInput,
    check_tool_evidence,
)
from .types import Clarification as _UnderstandClarification
from .understand import PendingPlan, RouteNotResolved, Understood, apply_answers, interpret

__all__ = [
    "OUTCOME_TYPES",
    "BreakBlocked",
    "Clarification",
    "FormBlocked",
    "Outcome",
    "PendingRun",
    "PlanContext",
    "PlanOutcome",
    "PlanResultInvalid",
    "PlannerUnavailable",
    "PreparationFailed",
    "RefuelUnsupported",
    "continue_plan",
    "start_plan",
]

_KEY = object()  # only this module makes PendingRun and PlanOutcome objects
_NOT_ROUND_TRIP_CASES = ("end_not_at_start", "turnaround_unconfirmed")


# ================================================================ the outcomes (RN-1)

@_guarded
class FormBlocked:
    """RN-1: the form did not pass `check_form`. `errors` are its `FormError`s (codes and fixed
    texts only, never the trip description)."""

    __slots__ = ("errors",)

    def __init__(self, errors) -> None:
        if type(errors) not in (tuple, list) or not errors or \
                not all(type(e) is FormError for e in errors):
            raise _fixed(TypeError, "FormBlocked takes the FormError list of check_form")
        object.__setattr__(self, "errors", tuple(errors))

    def __setattr__(self, name, value) -> None:
        raise _fixed(AttributeError, "FormBlocked is read-only")

    @property
    def codes(self) -> tuple[str, ...]:
        return tuple(e.code for e in self.errors)

    def __repr__(self) -> str:  # the FM-2 codes are fixed values
        return f"FormBlocked(codes={self.codes!r})"


@_guarded
class PlannerUnavailable:
    """RN-1, LM-8: the UNDERSTAND step gave no usable output. `message` is
    TX-PLANNER-UNAVAILABLE."""

    __slots__ = ("message",)

    def __init__(self, message: str) -> None:
        if message != texts.TX_PLANNER_UNAVAILABLE:
            raise _fixed(ValueError, "PlannerUnavailable.message must be TX-PLANNER-UNAVAILABLE")
        object.__setattr__(self, "message", message)

    def __setattr__(self, name, value) -> None:
        raise _fixed(AttributeError, "PlannerUnavailable is read-only")

    def __repr__(self) -> str:
        return "PlannerUnavailable()"


@_guarded
class PlanOutcome:
    """RN-1: a PlanResult that passed `plan.validate_plan_response` (AS-7). Only this module makes
    one; `result` gives a new copy each time it is read."""

    __slots__ = ("_result",)

    def __init__(self, key, result: dict) -> None:
        if key is not _KEY:
            raise _fixed(TypeError, "a PlanOutcome is made only by planner.run")
        object.__setattr__(self, "_result", copy.deepcopy(result))

    def __setattr__(self, name, value) -> None:
        raise _fixed(AttributeError, "PlanOutcome is read-only")

    @property
    def result(self) -> dict:
        return copy.deepcopy(self._result)

    @property
    def result_kind(self) -> str:
        return self._result["result_kind"]

    def __repr__(self) -> str:
        return f"PlanOutcome(result_kind={self.result_kind!r})"


@_guarded
class PendingRun:
    """RN-1 `pending` of a `Clarification`: the PLN-2 `PendingPlan` with the checked form, the
    vocabulary and the Profile of `start_plan`, for `continue_plan`. In memory only; only this
    module makes one; the `repr` shows nothing of the form or of the trip description."""

    __slots__ = ("_plan", "_form", "_vocabulary", "_profile")

    def __init__(self, key, plan: PendingPlan, form: PlanForm, vocabulary: PlaceVocabulary,
                 profile: RiderProfile) -> None:
        if key is not _KEY:
            raise _fixed(TypeError, "a PendingRun is made only by planner.run")
        object.__setattr__(self, "_plan", plan)
        object.__setattr__(self, "_form", form)
        object.__setattr__(self, "_vocabulary", vocabulary)
        object.__setattr__(self, "_profile", profile)

    def __setattr__(self, name, value) -> None:
        raise _fixed(AttributeError, "PendingRun is read-only")

    def __repr__(self) -> str:
        return "PendingRun()"


@_guarded
class Clarification:
    """RN-1 with CL-PLN-23: the one round of questions of a planning run. `request` is the
    ClarificationRequest (SPEC-001 4.2), checked with `plan.validate_plan_response` and given as a
    new copy at each read; `pending` is the opaque `PendingRun` for `continue_plan` (see the module
    text). Read-only; the `repr` shows the number of questions only (CL-PLN-14)."""

    __slots__ = ("_request", "pending")

    def __init__(self, request: dict, pending: PendingRun) -> None:
        if type(pending) is not PendingRun:
            raise _fixed(TypeError, "Clarification.pending must be the PendingRun of planner.run")
        if type(request) is not dict or validate_plan_response(request) \
                or "questions" not in request or "result_kind" in request:
            raise _fixed(ValueError, "Clarification.request must be a ClarificationRequest")
        object.__setattr__(self, "_request", copy.deepcopy(request))
        object.__setattr__(self, "pending", pending)

    def __setattr__(self, name, value) -> None:
        raise _fixed(AttributeError, "Clarification is read-only")

    @property
    def request(self) -> dict:
        return copy.deepcopy(self._request)

    def __repr__(self) -> str:
        return f"Clarification(n_questions={len(self._request['questions'])})"


Outcome = (FormBlocked | PlannerUnavailable | RefuelUnsupported | BreakBlocked | Clarification
           | PreparationFailed | PlanOutcome)
"""RN-1 with CL-PLN-2: the outcomes of `start_plan` and `continue_plan`."""

OUTCOME_TYPES = (FormBlocked, PlannerUnavailable, RefuelUnsupported, BreakBlocked, Clarification,
                 PreparationFailed, PlanOutcome)


# ================================================================ the context (RN-1)

def _callable_attribute(obj, name: str) -> bool:
    found = False
    try:
        found = callable(getattr(obj, name, None))
    except Exception:  # noqa: BLE001 - an attribute that cannot be read is not usable
        found = False
    return found


def _aware(value) -> bool:
    if type(value) is not datetime:
        return False
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 - a failing tzinfo counts as not aware
        return False
    return type(offset) is timedelta


def _check_context(ctx) -> None:
    if type(ctx) is not PlanContext:
        raise _fixed(TypeError, "the planning run takes a PlanContext")
    for name, kind in (("profile", RiderProfile), ("vocabulary", PlaceVocabulary),
                       ("pace", PaceInputs), ("dusk", DuskInput), ("stations", StationInputs),
                       ("road_events", RoadEventsInput), ("rule3", Rule3Input)):
        if type(getattr(ctx, name, None)) is not kind:
            raise _fixed(TypeError, f"PlanContext.{name} must be a {kind.__name__}")
    if not all(_callable_attribute(ctx.planner, step) for step in ("understand", "replan", "explain")):
        raise _fixed(TypeError, "PlanContext.planner must be a PlannerSteps")
    if not callable(ctx.resolve_route):
        raise _fixed(TypeError, "PlanContext.resolve_route must be callable")
    _call_fixed("PlanContext.request_id must be 1 to 64 characters without control characters",
                check_ref_id, ctx.request_id, "PlanContext.request_id")
    if not _aware(ctx.now):
        raise _fixed(TypeError, "PlanContext.now must be an aware datetime")
    if ctx.knowledge is not None and type(ctx.knowledge) is not KnowledgeBase:
        raise _fixed(TypeError, "PlanContext.knowledge must be a KnowledgeBase or None")
    if ctx.route_tools is not None and not callable(ctx.route_tools):
        raise _fixed(TypeError, "PlanContext.route_tools must be callable or None")


@_guarded
@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class PlanContext:
    """RN-1 `ctx`: the Rider Profile, the vocabulary, the Planner (`PlannerSteps`, injected by the
    caller; R-37-PLN6-1), the resolver, the pace table, the TL-1 to TL-4 tool inputs (rule 3 is
    required and has no default, TL-4), the request ID (1 to 64 characters, SC-1), the time of
    this run, the knowledge base (`kb.store.KnowledgeBase`) or None, the default (SPEC-KB
    DD-KB-6 (1): with None everything is as before) and, last, `route_tools` or None, the default
    (SPEC-CONF DD-CONF-10 (2): with None everything is as before; otherwise a callable
    `(ResolvedRoute, PlanForm) -> RouteTools` that `_plan` calls once after the route is resolved).
    Checked when it is built and again by each entry point."""

    profile: RiderProfile
    vocabulary: PlaceVocabulary
    planner: object
    resolve_route: object
    pace: PaceInputs
    dusk: DuskInput
    stations: StationInputs
    road_events: RoadEventsInput
    rule3: Rule3Input
    request_id: str
    now: datetime
    knowledge: KnowledgeBase | None = None
    route_tools: Callable[[ResolvedRoute, PlanForm], RouteTools] | None = None

    def __post_init__(self) -> None:
        _check_context(self)

    def __repr__(self) -> str:  # CL-PLN-14: nothing of the inputs
        return "PlanContext()"


def _check_configuration(ctx: PlanContext, form: PlanForm) -> None:
    """Before UNDERSTAND (RN-2): CL-PLN-13 (3) (R-34-PLN6-2), CL-PLN-16 (R-35-PLN6-2) and TL-5 / S8.
    Each violation is a configuration or tool input error (fixed message), not an outcome."""
    _call_fixed("the vocabulary does not fit the Rider Profile (CL-PLN-13 (3))",
                check_vocabulary_for_profile, ctx.vocabulary, ctx.profile)
    road = ctx.road_events
    if road.source_available is True:
        evidence_row = road.evidence
        if type(evidence_row) is not dict or evidence_row.get("evidence_id") != "EV-ROAD":
            raise _fixed(ValueError, "a road events source needs its EV-ROAD evidence (CL-PLN-16)")
    _call_fixed("the injected evidence is not allowed for this data mode (TL-5, S8)",
                check_tool_evidence, form.data_mode, ctx.dusk, ctx.stations, ctx.road_events,
                ctx.rule3)


# ================================================================ UNDERSTAND

def _understand_input(form: PlanForm, ctx: PlanContext) -> UnderstandInput:
    """LM-9 UNDERSTAND input. Without a trip description (a target GPX alone, FM-2) the text sent
    is empty: the step still gives the trip type and `rest_policy` (UN-3, UN-8), and no quote can
    pass UN-2."""
    return UnderstandInput(
        free_text=form.free_text if form.free_text is not None else "",
        form=UnderstandForm(trip_type=form.trip_type, plan_date=fmt_date(form.plan_date),
                            earliest_departure=fmt_time(form.earliest_departure),
                            latest_arrival=fmt_time(form.latest_arrival),
                            start_fuel_pct=form.start_fuel_pct,
                            has_target_gpx=form.target_gpx_ref is not None),
        vocabulary=ctx.vocabulary.options,
        start_anchor=ctx.profile.start_anchor,
    )


def _ask_understand(planner, request: UnderstandInput):
    """One UNDERSTAND call. An exception of the step is a failed step; nothing of it is kept."""
    failed, output = False, None
    try:
        output = planner.understand(request)
    except Exception:  # noqa: BLE001 - DD-PLN-5: the step failed, the exception is not kept
        failed = True
    if failed:
        return StepFailure("understand", "api_error")
    return output


# ================================================================ the resolver

def _field(obj, name: str):
    try:
        return object.__getattribute__(obj, name)
    except Exception:  # noqa: BLE001 - a field that cannot be read is missing
        return None


def _fits(resolved: ResolvedRoute, route_request: dict) -> bool:
    """The adopted route is the route of the request (R-29-PLN6-2)."""
    ok = False
    try:
        route = resolved.route
        gpx = route_request["target_gpx_ref"]
        ok = route.trip_type == route_request["trip_type"]
        if gpx is None:
            snapshot_id = route.snapshot_id
            ok = ok and route.route_source == "routing" and type(snapshot_id) is str \
                and snapshot_id.startswith("SN-") and route.route_id == "RS-" + snapshot_id[3:]
        else:
            ok = ok and route.route_source == "target_gpx" and route.target_gpx_ref == gpx
    except Exception:  # noqa: BLE001 - a route that cannot be read is not adopted
        ok = False
    return ok is True


def _resolve(ctx: PlanContext, route_request: dict, data_mode: str):
    """`ctx.resolve_route`: a `ResolvedRoute` of the request, or the route error `(code, case)`."""
    failed, got = False, None
    try:
        got = ctx.resolve_route(copy.deepcopy(route_request), data_mode)
    except Exception:  # noqa: BLE001 - DD-PLN-5: a fixed result, the exception is not kept
        failed = True
    if failed:
        return ("routing_unavailable", None)
    if type(got) is RouteFailure:
        code, case = _field(got, "code"), _field(got, "case")
        if code == "target_gpx_not_round_trip":
            if type(case) is str and case in _NOT_ROUND_TRIP_CASES:
                return (code, case)
        elif type(code) is str and code in texts.ROUTE_ERROR_CODES:
            return (code, None)
        return ("routing_unavailable", None)
    if type(got) is ResolvedRoute and _fits(got, route_request):
        return got
    return ("routing_unavailable", None)


# ================================================================ the plan

def _route_error_outcome(form: PlanForm, ctx: PlanContext, *, route_request: dict,
                         conflicts: list, rest_policy: str, code: str, case: str | None,
                         unresolved=()) -> PlanOutcome:
    """AS-8 with SPEC-001 4.13: no route, no evaluation, empty lists, `route_id` null."""
    adopted = plan_request(request_id=ctx.request_id, route_id=None, route_request=route_request,
                           form=form, breaks=[], rest_policy=rest_policy, refuel_stops=[],
                           conflicts=conflicts, now=ctx.now)
    result = plan_result(result_kind="route_error", adopted_conditions=adopted, route=None,
                         route_error_record=route_error(code, case, unresolved), evaluation=None,
                         candidates=[], recommended_plan_id=None, replan_rounds=[],
                         explanation=None, rule5_log=[], infeasibility=None, evidence_rows=[],
                         created_at=ctx.now)
    return PlanOutcome(_KEY, result)


def _bind_route_tools(ctx: PlanContext, resolved: ResolvedRoute, form: PlanForm) -> PlanContext:
    """SPEC-CONF DD-CONF-10 (3), (4): one call of `ctx.route_tools(resolved, form)`; its four values
    replace the context's TL-1 to TL-4 inputs (`dataclasses.replace`, so the context is checked
    again), then CL-PLN-16 and TL-5 are checked again for `form.data_mode` (`_check_configuration`).
    An exception of the call, a result that is not a `RouteTools` or a failing check is a program
    or configuration error, not an outcome: it leaves as a fixed-message error with no chain (never
    `routing_unavailable`, never UNKNOWN)."""
    tools = _call_fixed("PlanContext.route_tools failed (DD-CONF-10)", ctx.route_tools, resolved, form)
    if type(tools) is not RouteTools:
        raise _fixed(TypeError, "PlanContext.route_tools must return a RouteTools (DD-CONF-10)")
    bound = _call_fixed("the route tools do not fit the PlanContext (DD-CONF-10)", dataclasses.replace,
                        ctx, dusk=tools.dusk, stations=tools.stations, road_events=tools.road_events,
                        rule3=tools.rule3)
    _check_configuration(bound, form)
    return bound


def _plan(understood: Understood, form: PlanForm, ctx: PlanContext):
    """RN-2 after the questions: resolve, bind the route tools (SPEC-CONF DD-CONF-10, only with
    `ctx.route_tools`), prepare, map, arrange, evaluate, replan, assemble."""
    route_request = understood.route_request
    resolved = _resolve(ctx, route_request, form.data_mode)
    if type(resolved) is tuple:
        code, case = resolved
        return _route_error_outcome(form, ctx, route_request=route_request,
                                    conflicts=understood.conflicts,
                                    rest_policy=understood.rest_policy, code=code, case=case)
    if ctx.route_tools is not None:               # DD-CONF-10 (3): after _resolve, before prepare_route
        ctx = _bind_route_tools(ctx, resolved, form)
    name = route_name(route_request) if resolved.route.route_source == "routing" else None
    prepared = prepare_route(resolved, pace=ctx.pace, stations=ctx.stations, name=name)
    if type(prepared) is PreparationFailed:
        return prepared
    summary = route_summary(resolved, prepared)
    rows = evidence(resolved=resolved, prepared=prepared, profile=ctx.profile,
                    route_name_text=name,
                    injected=(ctx.dusk.evidence, ctx.stations.evidence, ctx.road_events.evidence,
                              ctx.rule3.evidence, ctx.rule3.area_evidence),
                    now=ctx.now)
    earliest, latest = form.earliest_departure, form.latest_arrival

    def adopted(breaks, refuel_stops) -> dict:
        return plan_request(request_id=ctx.request_id, route_id=prepared.route_id,
                            route_request=route_request, form=form, breaks=breaks,
                            rest_policy=understood.rest_policy, refuel_stops=refuel_stops,
                            conflicts=understood.conflicts, now=ctx.now)

    def failed_before_round0(step_text: str) -> PlanOutcome:
        """CL-PLN-2: round 0 with no candidate; round 0 was never arranged, so nothing is adopted."""
        evaluation = failed_round(prepared, round_index=0, earliest_departure=earliest,
                                  latest_arrival=latest, step_text=step_text)
        result = plan_result(result_kind="evaluation_failed", adopted_conditions=adopted([], []),
                             route=summary, route_error_record=None,
                             evaluation=evaluation.evaluation(), candidates=[],
                             recommended_plan_id=None, replan_rounds=[evaluation.round_record()],
                             explanation=None, rule5_log=[], infeasibility=None,
                             evidence_rows=rows, created_at=ctx.now)
        return PlanOutcome(_KEY, result)

    if prepared.failure is not None:              # EV-4 first; nothing after it runs (CL-PLN-15)
        return failed_before_round0(texts.TX_STEP_COVERAGE)
    route, _, checkpoints = prepared.records()
    mapped, mismatch = None, False
    try:
        mapped = map_rider_breaks(understood.break_requests, route_request, route, checkpoints)
    except BreakArrangementError:                 # BR-1: the catalog does not fit the request
        mismatch = True
    if mismatch:
        return failed_before_round0(texts.TX_STEP_CATALOG)
    if type(mapped) is BreakBlocked:              # BR-2
        return mapped
    eta, eta_failed = None, False
    try:                                          # AR-2's break-free ETA (CL-PLN-15)
        eta = guarded_eta(prepared, plan_id=candidate_plan_id(0, earliest), departure_time=earliest,
                          breaks=[], computed_at=ctx.now)
    except EvaluationError:
        eta_failed = True
    if eta_failed:
        return failed_before_round0(texts.TX_STEP_ETA.format(time=fmt_time(earliest)))
    round0 = arrange_round0(rider_breaks=mapped, refuel_stops=[], route=route,
                            checkpoints=checkpoints, rest_policy=understood.rest_policy,
                            default_break_interval_min=understood.default_break_interval_min,
                            default_break_duration_min=understood.default_break_duration_min,
                            refuel_duration_min=ctx.profile.refuel_duration_min,
                            eta_header=eta[0], eta_segments=eta[1])
    rounds = _call_fixed("plan_rounds refused the round 0 arrangement or its inputs (a program "
                         "error; CL-PLN-18)", plan_rounds, prepared, planner=ctx.planner,
                         rule3=ctx.rule3, earliest_departure=earliest, latest_arrival=latest, plan_date=form.plan_date, breaks=list(round0),
                         refuel_stops=[], profile=ctx.profile, start_fuel_pct=form.start_fuel_pct,
                         dusk=ctx.dusk, stations=ctx.stations, road_events=ctx.road_events,
                         computed_at=ctx.now)

    last = rounds.last
    fields = {"adopted_conditions": adopted(rounds.breaks(), rounds.refuel_stops()),
              "route": summary, "route_error_record": None, "evaluation": last.evaluation(),
              "candidates": rounds.candidates(), "replan_rounds": rounds.round_records(),
              "evidence_rows": rows, "created_at": ctx.now}
    stop = rounds.stop_reason
    if stop is None:                              # EV-8 in some round (CL-CON-1)
        result = plan_result(result_kind="evaluation_failed", recommended_plan_id=None,
                             explanation=None, rule5_log=[], infeasibility=None, **fields)
    elif stop == "found":
        recommended = last.recommended            # validator.recommend over the last round
        template = compose_template(recommended, summary, checkpoints)
        excerpts = ()                             # DD-KB-6 (2): the search, before AS-4
        if ctx.knowledge is not None:
            excerpts = _call_fixed("the knowledge base search failed", search, ctx.knowledge,
                                   query_terms(recommended, summary, prepared.trip_type))
        gate = rule5_gate(template.text, candidate=recommended, route=summary,
                          masks=mask_names(ctx.vocabulary, ctx.profile, checkpoints),
                          explain=ctx.planner.explain,
                          request=explain_input(recommended, summary, template, prepared.trip_type,
                                                kb_excerpts=excerpts),
                          checked_at=ctx.now)
        result = plan_result(result_kind="plan" if gate.passed else "output_validation_error",
                             recommended_plan_id=recommended["plan_id"],
                             explanation=gate.explanation, rule5_log=gate.rule5_log,
                             infeasibility=None, **fields)
    else:                                         # max_replans, no_valid_change, not_materially_different
        result = plan_result(result_kind="infeasible", recommended_plan_id=None, explanation=None,
                             rule5_log=[], infeasibility=infeasibility_report(last.candidates),
                             **fields)
    return PlanOutcome(_KEY, result)


# ================================================================ the entry points

def _clarification(read: _UnderstandClarification, form: PlanForm, ctx: PlanContext) -> Clarification:
    request = read.request
    problems = validate_plan_response(request)    # E-8, AS-7 for the ClarificationRequest
    if problems:
        raise PlanResultInvalid([p.split(":", 1)[0] for p in problems])
    return Clarification(request, PendingRun(_KEY, read.pending, form, ctx.vocabulary, ctx.profile))


@_no_chain
def start_plan(form: PlanForm, ctx: PlanContext):
    """RN-1, RN-2: one planning run from the form (see the module text). Returns an `Outcome`."""
    if type(form) is not PlanForm:
        raise _fixed(TypeError, "start_plan takes a PlanForm")
    _check_context(ctx)
    checked = check_form(form)
    if not checked.ok:                            # S26: nothing else runs, no Planner call
        return FormBlocked(checked.errors)
    _check_configuration(ctx, form)               # R-34-PLN6-2, R-35-PLN6-2: before UNDERSTAND
    output = _ask_understand(ctx.planner, _understand_input(form, ctx))
    read = interpret(output, form=form, vocabulary=ctx.vocabulary, profile=ctx.profile,
                     request_id=ctx.request_id)
    if type(read) is StepFailure:                 # LM-8 (also privacy_block, R-37-PLN6-1)
        return PlannerUnavailable(texts.TX_PLANNER_UNAVAILABLE)
    if type(read) is RouteNotResolved:            # UN-5: not_in_gazetteer, no question
        return _route_error_outcome(form, ctx, route_request=read.route_request,
                                    conflicts=read.conflicts, rest_policy=read.rest_policy,
                                    code="not_in_gazetteer", case=None, unresolved=read.unresolved)
    if type(read) is RefuelUnsupported:           # UN-7
        return read
    if type(read) is _UnderstandClarification:
        return _clarification(read, form, ctx)
    if type(read) is not Understood:
        raise _fixed(TypeError, "interpret gave no known result")
    return _plan(read, form, ctx)


@_no_chain
def continue_plan(pending: PendingRun, answers: Mapping, ctx: PlanContext):
    """RN-1, RN-2: the run after the one round of questions. `pending` is the `PendingRun` of the
    `Clarification`; `answers` as for `planner.understand.apply_answers` (CQ-8); `ctx` must have
    the vocabulary and the Profile of `start_plan`. UNDERSTAND is not called again. Returns an
    `Outcome`."""
    if type(pending) is not PendingRun:   # CL-PLN-23: also PLN-2's PendingPlan, None, anything else
        raise _fixed(TypeError, "continue_plan takes the PendingRun of a planner.run.Clarification")
    _check_context(ctx)
    form = pending._form
    if type(form) is not PlanForm or not check_form(form).ok:
        raise _fixed(ValueError, "continue_plan needs the checked form of start_plan")
    if ctx.vocabulary != pending._vocabulary or ctx.profile != pending._profile:
        raise _fixed(ValueError, "continue_plan needs the vocabulary and the Profile of start_plan")
    _check_configuration(ctx, form)
    read = _call_fixed("the answers do not answer the questions of this round (CQ-8)",
                       apply_answers, pending._plan, answers)
    if type(read) is BreakBlocked:                # CQ-8
        return read
    if type(read) is not Understood:
        raise _fixed(TypeError, "apply_answers gave no known result")
    return _plan(read, form, ctx)
