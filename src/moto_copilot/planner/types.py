"""Types of the main program (SPEC-PLN v1 PD-IO, PD-INJ, TL-1 to TL-5; PLN-2).

PD-IO: the `PlannerSteps` protocol. The deterministic part receives the Planner's output only
through it (dependency injection, DD-PLN-2): this module imports no language model client and no
HTTP client. The three outputs are dataclasses with the field names of the LM-9 JSON; building
them checks the LM-9 shape (types, enums, the 1 to 600 minute range). The meaning of an
UNDERSTAND output (UN-1, UN-2) is checked by `planner.understand.interpret`, not here.

PD-INJ, TL-1 to TL-5: the inputs the caller injects (the resolved route, the pace table and the
tool outputs). They are frozen dataclasses checked when they are built. Their `repr` leaves out
anything that can hold coordinates or tracks (DD-PLN-5, C-24-2). Injected Evidence must pass
`plan.validate_evidence` and carry the TB-5 code of its tool (TL-5); `check_tool_evidence` adds
the `data_mode` check (S8). `RouteTools` (SPEC-CONF DD-CONF-10) carries the four TL-1 to TL-4
inputs a caller binds after the route is resolved.

The outcomes this Ticket produces (`RefuelUnsupported`, `BreakBlocked`, `Clarification`) and the
intermediate `BreakRequest` (SPEC-001 4.1) are here as well.

Errors are TypeError or ValueError with a fixed message that names the field and never its value,
and carry no chained exception (DD-CON-2). In memory only (DD-PLN-4).
"""
from __future__ import annotations

import copy
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol

from ..plan import validate_evidence
from ..plan.schema import (
    BREAK_PURPOSES,
    CHANGE_KINDS,
    CHECKPOINT_KINDS,
    PLAN_STATUSES,
    REFUEL_ORIGINS,
    REST_POLICIES,
)
from ..kb.store import _DOC_ID as _KB_DOC_ID  # DD-KB-2's one `doc_id` pattern (DD-KB-1: kb.store only)
from ..kb.store import KbExcerpt
from ..plan.tables import REASON_CODES
from .profile import RESERVED_REF_ID, PlaceOption, check_text

if TYPE_CHECKING:  # annotations only; nothing of routing is imported at run time here
    from ..routing import AdoptedRoute, RouteFailure
    from .understand import PendingPlan

__all__ = [
    "BREAK_DIRECTIONS",
    "BREAK_REQUEST_ORIGINS",
    "PLACE_KINDS",
    "CONFLICT_FIELDS_FROM_PLANNER",
    "STEP_FAILURE_REASONS",
    "STEP_NAMES",
    "BreakBlocked",
    "BreakRequest",
    "Clarification",
    "DestinationChoice",
    "DuskInput",
    "ExplainInput",
    "ExplainOutput",
    "PaceInputs",
    "PlaceChoice",
    "PlannerBreakRequest",
    "PlannerConflict",
    "PlannerSteps",
    "RefuelUnsupported",
    "ReplanBreak",
    "ReplanCandidate",
    "ReplanChange",
    "ReplanCheckpoint",
    "ReplanInput",
    "ReplanOutput",
    "ReplanRefuelStop",
    "ResolvedRoute",
    "RoadEventsInput",
    "RouteResolver",
    "RouteTools",
    "Rule3Context",
    "Rule3Input",
    "RuleCode",
    "StationInputs",
    "StepFailure",
    "UnderstandForm",
    "UnderstandInput",
    "UnderstandOutput",
    "check_tool_evidence",
    "understand_output_problem",
]

STEP_NAMES = ("understand", "replan", "explain")
STEP_FAILURE_REASONS = ("refusal", "truncated", "unexpected_stop", "api_error", "invalid_output",
                        "budget", "privacy_block", "model_mismatch", "not_configured")
TRIP_TYPES = ("one_way", "round_trip")
BREAK_DIRECTIONS = ("outbound", "return")
BREAK_REQUEST_ORIGINS = ("free_text", "clarification")
PLACE_KINDS = ("via", "turnaround")
"""BreakRequest `place_kind` (R-34-4)."""
TURNAROUND_PLACE = RESERVED_REF_ID
# LM-9: the ConflictNotice `field` enum without `target_gpx_ref`.
CONFLICT_FIELDS_FROM_PLANNER = ("trip_type", "plan_date", "earliest_departure", "latest_arrival",
                                "start_fuel_pct")
MINUTES_MIN, MINUTES_MAX = 1, 600
EXPLAIN_TEXT_MAX = 600
KB_EXCERPTS_MAX = 3
"""DD-KB-6 (2): an EXPLAIN input has 0 to 3 knowledge base excerpts (the search limit, DD-KB-3)."""
CITED_DOC_IDS_MAX = 3
"""DD-KB-6 (3): `cited_doc_ids` has 0 to 3 distinct codes of the DD-KB-2 form."""


# ================================================================ small checks

def _summary(obj, **shown) -> str:
    """CL-PLN-14: a fixed `repr` that shows only checked enums, flags and counts, never a string
    that is unchecked or may come from the trip description (codes, names, quotes, labels)."""
    return f"{type(obj).__name__}(" + ", ".join(f"{k}={v!r}" for k, v in shown.items()) + ")"


def _is_int(value) -> bool:
    return type(value) is int  # not bool


def _is_number(value) -> bool:
    return type(value) in (int, float) and (type(value) is int or math.isfinite(value))


def _str_or_none(value, name: str) -> None:
    if value is not None and type(value) is not str:
        raise TypeError(f"{name} must be a str or None")


def _enum(value, allowed, name: str, nullable: bool = False) -> None:
    if value is None and nullable:
        return
    if type(value) is not str:
        raise TypeError(f"{name} must be a str" + (" or None" if nullable else ""))
    if value not in allowed:
        raise ValueError(f"{name} is not one of the allowed values")


def _tuple_of(value, item_type, name: str) -> tuple:
    if type(value) not in (tuple, list):
        raise TypeError(f"{name} must be a tuple or a list")
    items = tuple(value)
    for item in items:
        if type(item) is not item_type:
            raise TypeError(f"{name} items must be {item_type.__name__}")
    return items


def _minutes_or_none(value, name: str) -> None:
    if value is None:
        return
    if not _is_int(value):
        raise TypeError(f"{name} must be an int or None")
    if not MINUTES_MIN <= value <= MINUTES_MAX:
        raise ValueError(f"{name} must be 1 to 600")


def _aware(value) -> bool:
    if type(value) is not datetime:
        return False
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 - a failing tzinfo counts as not aware
        return False
    return type(offset) is timedelta


def _evidence(value, evidence_id: str, name: str) -> dict | None:
    """TL-5: None, or an Evidence that passes `plan.validate_evidence` with the given TB-5 code.
    Kept as a deep copy, so a later change to the caller's dict has no effect."""
    if value is None:
        return None
    if type(value) is not dict:
        raise TypeError(f"{name} must be a dict or None")
    if validate_evidence(value):
        raise ValueError(f"{name} does not pass plan.validate_evidence")
    if value.get("evidence_id") != evidence_id:
        raise ValueError(f"{name} must have the evidence_id of its tool")
    return copy.deepcopy(value)


# ================================================================ PD-IO: Planner steps

@dataclass(frozen=True, slots=True)
class StepFailure:
    """PD-IO: one Planner step did not produce a usable output. `reason` is a fixed code."""

    step: str
    reason: str

    def __post_init__(self) -> None:
        _enum(self.step, STEP_NAMES, "StepFailure.step")
        _enum(self.reason, STEP_FAILURE_REASONS, "StepFailure.reason")


# ---------------------------------------------------------------- UNDERSTAND (LM-9)

@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class UnderstandForm:
    """LM-9 UNDERSTAND input `form`. The two times are DF-1 strings (`HH:MM`), the date DF-7."""

    trip_type: str | None
    plan_date: str
    earliest_departure: str
    latest_arrival: str
    start_fuel_pct: float
    has_target_gpx: bool

    def __post_init__(self) -> None:
        _enum(self.trip_type, TRIP_TYPES, "UnderstandForm.trip_type", nullable=True)
        for name in ("plan_date", "earliest_departure", "latest_arrival"):
            check_text(getattr(self, name), f"UnderstandForm.{name}")
        if not _is_number(self.start_fuel_pct):
            raise TypeError("UnderstandForm.start_fuel_pct must be a finite int or float")
        if type(self.has_target_gpx) is not bool:
            raise TypeError("UnderstandForm.has_target_gpx must be a bool")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, trip_type=self.trip_type, has_target_gpx=self.has_target_gpx)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class UnderstandInput:
    """LM-9 UNDERSTAND input: the trip description (already through GD), the form, the vocabulary
    and the start anchor (code and name only). No coordinates."""

    free_text: str = field(repr=False)
    form: UnderstandForm
    vocabulary: tuple[PlaceOption, ...]
    start_anchor: PlaceOption | None

    def __post_init__(self) -> None:
        if type(self.free_text) is not str:
            raise TypeError("UnderstandInput.free_text must be a str")
        if type(self.form) is not UnderstandForm:
            raise TypeError("UnderstandInput.form must be an UnderstandForm")
        vocabulary = _tuple_of(self.vocabulary, PlaceOption, "UnderstandInput.vocabulary")
        if any(o.kind == "start_anchor" for o in vocabulary):
            raise ValueError("UnderstandInput.vocabulary items must be landmark or road")
        if self.start_anchor is not None and (type(self.start_anchor) is not PlaceOption
                                              or self.start_anchor.kind != "start_anchor"):
            raise TypeError("UnderstandInput.start_anchor must be a start_anchor PlaceOption or None")
        object.__setattr__(self, "vocabulary", vocabulary)

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, n_vocabulary=len(self.vocabulary),
                        has_start_anchor=self.start_anchor is not None)


@dataclass(frozen=True, slots=True, repr=False)
class PlaceChoice:
    """LM-9 `{ref_id}` (origin, each via)."""

    ref_id: str

    def __post_init__(self) -> None:
        if type(self.ref_id) is not str:
            raise TypeError("PlaceChoice.ref_id must be a str")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self)


@dataclass(frozen=True, slots=True, repr=False)
class DestinationChoice:
    """LM-9 `{ref_id, entry_ref_id}` (destination)."""

    ref_id: str
    entry_ref_id: str | None

    def __post_init__(self) -> None:
        if type(self.ref_id) is not str:
            raise TypeError("DestinationChoice.ref_id must be a str")
        _str_or_none(self.entry_ref_id, "DestinationChoice.entry_ref_id")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, has_entry=self.entry_ref_id is not None)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class PlannerBreakRequest:
    """LM-9 `break_requests[]`: `{place, direction, duration_min, source_text}`. `place` is any
    string or None (UN-6 decides whether it can be mapped); `duration_min` is 1 to 600 or None."""

    place: str | None
    direction: str | None
    duration_min: int | None
    source_text: str = field(repr=False)

    def __post_init__(self) -> None:
        _str_or_none(self.place, "PlannerBreakRequest.place")
        _enum(self.direction, BREAK_DIRECTIONS, "PlannerBreakRequest.direction", nullable=True)
        _minutes_or_none(self.duration_min, "PlannerBreakRequest.duration_min")
        if type(self.source_text) is not str:
            raise TypeError("PlannerBreakRequest.source_text must be a str")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, direction=self.direction, duration_min=self.duration_min)


@dataclass(frozen=True, slots=True, repr=False)
class PlannerConflict:
    """LM-9 `conflicts[]`: `{field, free_text_value}`."""

    field: str
    free_text_value: str = field(repr=False)

    def __post_init__(self) -> None:
        _enum(self.field, CONFLICT_FIELDS_FROM_PLANNER, "PlannerConflict.field")
        if type(self.free_text_value) is not str:
            raise TypeError("PlannerConflict.free_text_value must be a str")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, field=self.field)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class UnderstandOutput:
    """LM-9 UNDERSTAND output. Lists may be given as lists; they are kept as tuples.

    The meaning (UN-1: codes in the vocabulary; UN-2: quotes taken word for word from the trip
    description; UN-2a: no quote looks like coordinates, a GPX name or a path) is checked by
    `planner.understand.interpret`, which reports `invalid_output` (LM-8).
    """

    trip_type: str | None
    origin: PlaceChoice | None
    destination: DestinationChoice | None
    via: tuple[PlaceChoice, ...]
    route_text: str | None = field(repr=False)
    unresolved_names: tuple[str, ...] = field(repr=False)
    break_requests: tuple[PlannerBreakRequest, ...]
    rest_policy: str
    conflicts: tuple[PlannerConflict, ...]
    refuel_requests: tuple[str, ...] = field(repr=False)

    def __post_init__(self) -> None:
        for name in ("via", "unresolved_names", "break_requests", "conflicts", "refuel_requests"):
            value = getattr(self, name)
            if type(value) not in (tuple, list):
                raise TypeError(f"UnderstandOutput.{name} must be a tuple or a list")
            object.__setattr__(self, name, tuple(value))
        if understand_output_problem(self):
            raise ValueError("UnderstandOutput does not have the LM-9 shape")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, trip_type=self.trip_type, rest_policy=self.rest_policy,
                        n_via=len(self.via), n_break_requests=len(self.break_requests),
                        n_conflicts=len(self.conflicts))


def understand_output_problem(output) -> bool:
    """True when `output` is not an UnderstandOutput of the LM-9 shape. It never raises; it is
    used again by `interpret`, because a frozen dataclass can still be changed with
    `object.__setattr__`."""
    try:
        return not _understand_output_ok(output)
    except Exception:  # noqa: BLE001 - any failure while looking at the object means "not the shape"
        return True


def _understand_output_ok(o) -> bool:
    if type(o) is not UnderstandOutput:
        return False
    if not (o.trip_type is None or (type(o.trip_type) is str and o.trip_type in TRIP_TYPES)):
        return False
    if not (o.origin is None or (type(o.origin) is PlaceChoice and type(o.origin.ref_id) is str)):
        return False
    d = o.destination
    if not (d is None or (type(d) is DestinationChoice and type(d.ref_id) is str
                          and (d.entry_ref_id is None or type(d.entry_ref_id) is str))):
        return False
    if type(o.via) is not tuple or not all(type(v) is PlaceChoice and type(v.ref_id) is str
                                           for v in o.via):
        return False
    if not (o.route_text is None or type(o.route_text) is str):
        return False
    for name in ("unresolved_names", "refuel_requests"):
        items = getattr(o, name)
        if type(items) is not tuple or not all(type(s) is str for s in items):
            return False
    if type(o.break_requests) is not tuple:
        return False
    for b in o.break_requests:
        if type(b) is not PlannerBreakRequest:
            return False
        if not (b.place is None or type(b.place) is str):
            return False
        if not (b.direction is None or (type(b.direction) is str and b.direction in BREAK_DIRECTIONS)):
            return False
        if not (b.duration_min is None
                or (_is_int(b.duration_min) and MINUTES_MIN <= b.duration_min <= MINUTES_MAX)):
            return False
        if type(b.source_text) is not str:
            return False
    if type(o.rest_policy) is not str or o.rest_policy not in REST_POLICIES:
        return False
    if type(o.conflicts) is not tuple:
        return False
    for c in o.conflicts:
        if type(c) is not PlannerConflict or type(c.field) is not str:
            return False
        if c.field not in CONFLICT_FIELDS_FROM_PLANNER or type(c.free_text_value) is not str:
            return False
    return True


# ---------------------------------------------------------------- REPLAN (RP-2, RP-7)

@dataclass(frozen=True, slots=True)
class RuleCode:
    """A rule and its reason code (RP-7 FAIL / UNKNOWN rules; LM-9 EXPLAIN `unknown_rules`)."""

    rule_id: int
    reason_code: str

    def __post_init__(self) -> None:
        if not _is_int(self.rule_id):
            raise TypeError("RuleCode.rule_id must be an int")
        if not 1 <= self.rule_id <= 5:
            raise ValueError("RuleCode.rule_id must be 1 to 5")
        _enum(self.reason_code, tuple(REASON_CODES), "RuleCode.reason_code")


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanCandidate:
    """RP-7: one candidate of the round. Times are DF-1 strings; `eta_safe_end` may be None."""

    departure: str
    plan_status: str
    fail_rules: tuple[RuleCode, ...]
    unknown_rules: tuple[RuleCode, ...]
    eta_safe_end: str | None

    def __post_init__(self) -> None:
        check_text(self.departure, "ReplanCandidate.departure")
        _enum(self.plan_status, PLAN_STATUSES, "ReplanCandidate.plan_status")
        object.__setattr__(self, "fail_rules",
                           _tuple_of(self.fail_rules, RuleCode, "ReplanCandidate.fail_rules"))
        object.__setattr__(self, "unknown_rules",
                           _tuple_of(self.unknown_rules, RuleCode, "ReplanCandidate.unknown_rules"))
        _str_or_none(self.eta_safe_end, "ReplanCandidate.eta_safe_end")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, plan_status=self.plan_status, n_fail_rules=len(self.fail_rules),
                        n_unknown_rules=len(self.unknown_rules))


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanCheckpoint:
    """RP-7: one checkpoint (no coordinates): its code, kind, TX-CPLABEL label, leg and the
    distance from the start as a DF-5 string."""

    checkpoint_id: str
    kind: str
    label: str
    leg: str
    distance_km: str

    def __post_init__(self) -> None:
        check_text(self.checkpoint_id, "ReplanCheckpoint.checkpoint_id")
        _enum(self.kind, CHECKPOINT_KINDS, "ReplanCheckpoint.kind")
        check_text(self.label, "ReplanCheckpoint.label")
        _enum(self.leg, BREAK_DIRECTIONS, "ReplanCheckpoint.leg")
        check_text(self.distance_km, "ReplanCheckpoint.distance_km")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, kind=self.kind, leg=self.leg)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanBreak:
    """RP-7: one break of the current arrangement and whether REPLAN may change it."""

    checkpoint_id: str
    duration_min: int
    purpose: str
    origin: str
    changeable: bool

    def __post_init__(self) -> None:
        check_text(self.checkpoint_id, "ReplanBreak.checkpoint_id")
        if not _is_int(self.duration_min):
            raise TypeError("ReplanBreak.duration_min must be an int")
        if self.duration_min <= 0:
            raise ValueError("ReplanBreak.duration_min must be greater than 0")
        _enum(self.purpose, BREAK_PURPOSES, "ReplanBreak.purpose")
        _enum(self.origin, ("free_text", "rider_profile", "clarification", "replan"),
              "ReplanBreak.origin")
        if type(self.changeable) is not bool:
            raise TypeError("ReplanBreak.changeable must be a bool")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, duration_min=self.duration_min, purpose=self.purpose,
                        origin=self.origin, changeable=self.changeable)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanRefuelStop:
    """RP-7: one refuel stop of the current arrangement and whether REPLAN may change it."""

    checkpoint_id: str
    origin: str
    changeable: bool

    def __post_init__(self) -> None:
        check_text(self.checkpoint_id, "ReplanRefuelStop.checkpoint_id")
        _enum(self.origin, REFUEL_ORIGINS, "ReplanRefuelStop.origin")
        if type(self.changeable) is not bool:
            raise TypeError("ReplanRefuelStop.changeable must be a bool")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, origin=self.origin, changeable=self.changeable)


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanInput:
    """RP-7 (no coordinates): the round, the trip type, the deadline label, the candidates of this
    round, the checkpoints, the current breaks and refuel stops, and the refuel duration."""

    round_index: int
    trip_type: str
    deadline_label: str
    candidates: tuple[ReplanCandidate, ...]
    checkpoints: tuple[ReplanCheckpoint, ...]
    breaks: tuple[ReplanBreak, ...]
    refuel_stops: tuple[ReplanRefuelStop, ...]
    refuel_duration_min: int

    def __post_init__(self) -> None:
        if not _is_int(self.round_index) or self.round_index < 0:
            raise TypeError("ReplanInput.round_index must be an int of at least 0")
        _enum(self.trip_type, TRIP_TYPES, "ReplanInput.trip_type")
        check_text(self.deadline_label, "ReplanInput.deadline_label")
        for name, kind in (("candidates", ReplanCandidate), ("checkpoints", ReplanCheckpoint),
                           ("breaks", ReplanBreak), ("refuel_stops", ReplanRefuelStop)):
            object.__setattr__(self, name, _tuple_of(getattr(self, name), kind, f"ReplanInput.{name}"))
        if not _is_int(self.refuel_duration_min) or self.refuel_duration_min <= 0:
            raise TypeError("ReplanInput.refuel_duration_min must be an int greater than 0")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, round_index=self.round_index, trip_type=self.trip_type,
                        n_candidates=len(self.candidates), n_checkpoints=len(self.checkpoints),
                        n_breaks=len(self.breaks), n_refuel_stops=len(self.refuel_stops))


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ReplanChange:
    """RP-2: `{kind, checkpoint_id, to_duration_min}`; `to_duration_min` is 1 to 600 for
    `add_break` and `change_break_duration`, and None for the other kinds."""

    kind: str
    checkpoint_id: str
    to_duration_min: int | None

    def __post_init__(self) -> None:
        _enum(self.kind, CHANGE_KINDS, "ReplanChange.kind")
        if type(self.checkpoint_id) is not str:
            raise TypeError("ReplanChange.checkpoint_id must be a str")
        if self.kind in ("add_break", "change_break_duration"):
            if self.to_duration_min is None:
                raise ValueError("ReplanChange.to_duration_min is required for this kind")
            _minutes_or_none(self.to_duration_min, "ReplanChange.to_duration_min")
        elif self.to_duration_min is not None:
            raise ValueError("ReplanChange.to_duration_min must be None for this kind")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, kind=self.kind, to_duration_min=self.to_duration_min)


@dataclass(frozen=True, slots=True, repr=False)
class ReplanOutput:
    """LM-9 REPLAN output `{changes: [...]}`."""

    changes: tuple[ReplanChange, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "changes", _tuple_of(self.changes, ReplanChange, "ReplanOutput.changes"))

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, n_changes=len(self.changes))


# ---------------------------------------------------------------- EXPLAIN (LM-9)

@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class ExplainInput:
    """LM-9 EXPLAIN input. The values are DF strings or None; the names are display names.

    `kb_excerpts` (DD-KB-6 (2)): the 0 to 3 results of the knowledge base search (`kb.store.KbExcerpt`,
    distinct `doc_id`s), in the order of the search. Empty, the default, means no knowledge base:
    the input is the LM-9 one, unchanged (DD-KB-6 (3))."""

    plan_status: str
    departure: str | None
    eta_typ: str | None
    eta_safe: str | None
    time_limit: str | None
    margin_min: str | None
    distance_km: str | None
    road_names: tuple[str, ...]
    refuel_names: tuple[str, ...]
    unknown_rules: tuple[RuleCode, ...]
    deadline_label: str
    trip_type_label: str
    kb_excerpts: tuple[KbExcerpt, ...] = ()

    def __post_init__(self) -> None:
        _enum(self.plan_status, PLAN_STATUSES, "ExplainInput.plan_status")
        for name in ("departure", "eta_typ", "eta_safe", "time_limit", "margin_min", "distance_km"):
            _str_or_none(getattr(self, name), f"ExplainInput.{name}")
        object.__setattr__(self, "road_names", _tuple_of(self.road_names, str, "ExplainInput.road_names"))
        object.__setattr__(self, "refuel_names",
                           _tuple_of(self.refuel_names, str, "ExplainInput.refuel_names"))
        object.__setattr__(self, "unknown_rules",
                           _tuple_of(self.unknown_rules, RuleCode, "ExplainInput.unknown_rules"))
        check_text(self.deadline_label, "ExplainInput.deadline_label")
        check_text(self.trip_type_label, "ExplainInput.trip_type_label")
        excerpts = _tuple_of(self.kb_excerpts, KbExcerpt, "ExplainInput.kb_excerpts")
        if len(excerpts) > KB_EXCERPTS_MAX:
            raise ValueError("ExplainInput.kb_excerpts must have 0 to 3 items")
        if len({x.doc_id for x in excerpts}) != len(excerpts):
            raise ValueError("ExplainInput.kb_excerpts must have distinct doc_ids")
        object.__setattr__(self, "kb_excerpts", excerpts)

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, plan_status=self.plan_status, n_unknown_rules=len(self.unknown_rules))


@dataclass(frozen=True, slots=True, repr=False)
class ExplainOutput:
    """LM-9 EXPLAIN output `{text}`: 1 to 600 characters. With a knowledge base (DD-KB-6 (3)) the
    output is `{text, cited_doc_ids}`: 0 to 3 distinct codes of the DD-KB-2 form; whether they are
    codes of the excerpts that were sent is checked by the step and again by AS-4 (DD-KB-6 (4)).
    Without a knowledge base `cited_doc_ids` is empty, its default."""

    text: str = field(repr=False)
    cited_doc_ids: tuple[str, ...] = field(default=(), repr=False)

    def __post_init__(self) -> None:
        if type(self.text) is not str:
            raise TypeError("ExplainOutput.text must be a str")
        if not 1 <= len(self.text) <= EXPLAIN_TEXT_MAX:
            raise ValueError("ExplainOutput.text must be 1 to 600 characters")
        cited = _tuple_of(self.cited_doc_ids, str, "ExplainOutput.cited_doc_ids")
        if len(cited) > CITED_DOC_IDS_MAX or len(set(cited)) != len(cited):
            raise ValueError("ExplainOutput.cited_doc_ids must have 0 to 3 distinct items")
        if not all(_KB_DOC_ID.fullmatch(code) for code in cited):
            raise ValueError("ExplainOutput.cited_doc_ids items must be knowledge base codes")
        object.__setattr__(self, "cited_doc_ids", cited)

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self)


class PlannerSteps(Protocol):
    """PD-IO. The only way the deterministic part receives the Planner's output."""

    def understand(self, request: UnderstandInput) -> UnderstandOutput | StepFailure: ...

    def replan(self, request: ReplanInput) -> ReplanOutput | StepFailure: ...

    def explain(self, request: ExplainInput) -> ExplainOutput | StepFailure: ...


# ================================================================ PD-INJ

def _adopted_route_type():
    # Imported when a ResolvedRoute is built, not when this module is imported, so that importing
    # `moto_copilot.planner` loads nothing of `routing` (DD-PLN-3 allows `AdoptedRoute`).
    from ..routing import AdoptedRoute
    return AdoptedRoute


@dataclass(frozen=True, slots=True, repr=False)
class ResolvedRoute:
    """PD-INJ: the route the resolver adopted. `routing`: `snapshot` is the content of
    `SnapshotStore.load(route.snapshot_id)` and `waypoints` the WP-1 input of `build_catalog`;
    `target_gpx`: both None. The `repr` shows only the route's code and source (DD-PLN-5)."""

    route: AdoptedRoute
    snapshot: dict | None
    waypoints: Mapping | None

    def __post_init__(self) -> None:
        if type(self.route) is not _adopted_route_type():
            raise TypeError("ResolvedRoute.route must be a routing.AdoptedRoute")
        source = self.route.route_source
        if source == "routing":
            if type(self.snapshot) is not dict:
                raise TypeError("ResolvedRoute.snapshot must be a dict for a routing route")
            if not isinstance(self.waypoints, Mapping):
                raise TypeError("ResolvedRoute.waypoints must be a mapping for a routing route")
            if self.snapshot.get("snapshot_id") != self.route.snapshot_id:
                raise ValueError("ResolvedRoute.snapshot is not the route's snapshot")
        elif source == "target_gpx":
            if self.snapshot is not None or self.waypoints is not None:
                raise ValueError("ResolvedRoute.snapshot and waypoints must be None for a target GPX")
        else:
            raise ValueError("ResolvedRoute.route has an unknown route_source")

    def __repr__(self) -> str:
        return (f"ResolvedRoute(route_id={self.route.route_id!r}, "
                f"route_source={self.route.route_source!r})")


class RouteResolver(Protocol):
    """PD-INJ `resolve_route(route_request, data_mode) -> ResolvedRoute | RouteFailure` (given by
    the caller until G-RREQ)."""

    def __call__(self, route_request: dict, data_mode: str) -> ResolvedRoute | RouteFailure: ...


@dataclass(frozen=True, slots=True, repr=False)
class PaceInputs:
    """PD-INJ: the pace table (`header`, `categories`) and the tracks of its trips (`trip_id` ->
    points, possibly empty). The contract 3 check belongs to `compute_eta`; here only the
    container types are checked. The `repr` leaves out the tracks."""

    header: dict
    categories: tuple[dict, ...]
    tracks: Mapping

    def __post_init__(self) -> None:
        if type(self.header) is not dict:
            raise TypeError("PaceInputs.header must be a dict")
        object.__setattr__(self, "categories", _tuple_of(self.categories, dict, "PaceInputs.categories"))
        if not isinstance(self.tracks, Mapping):
            raise TypeError("PaceInputs.tracks must be a mapping")
        if not all(type(k) is str for k in self.tracks):
            raise TypeError("PaceInputs.tracks keys must be str")
        object.__setattr__(self, "tracks", MappingProxyType(dict(self.tracks)))

    def __repr__(self) -> str:
        return f"PaceInputs(n_categories={len(self.categories)}, n_tracks={len(self.tracks)})"


# ================================================================ TL-1 to TL-5

@dataclass(frozen=True, slots=True, repr=False)
class DuskInput:
    """TL-1: `civil_dusk` is an aware datetime or None; None exactly when `unknown_class` is
    `SOURCE_ERROR` or `NO_SOURCE`. `evidence` is `EV-DUSK` or None."""

    civil_dusk: datetime | None
    unknown_class: str | None
    evidence: dict | None

    def __post_init__(self) -> None:
        if self.civil_dusk is None:
            _enum(self.unknown_class, ("SOURCE_ERROR", "NO_SOURCE"), "DuskInput.unknown_class")
        else:
            if not _aware(self.civil_dusk):
                raise TypeError("DuskInput.civil_dusk must be an aware datetime or None")
            if self.unknown_class is not None:
                raise ValueError("DuskInput.unknown_class must be None when civil_dusk is given")
        object.__setattr__(self, "evidence", _evidence(self.evidence, "EV-DUSK", "DuskInput.evidence"))

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, has_civil_dusk=self.civil_dusk is not None,
                        unknown_class=self.unknown_class, has_evidence=self.evidence is not None)


def _hours(hours) -> MappingProxyType:
    """FU-6: `station_ref` -> None or a list of (open, close) aware datetimes with open < close."""
    if not isinstance(hours, Mapping):
        raise TypeError("StationInputs.hours must be a mapping")
    out = {}
    for ref, periods in hours.items():
        if type(ref) is not str:
            raise TypeError("StationInputs.hours keys must be str")
        if periods is None:
            out[ref] = None
            continue
        if type(periods) not in (list, tuple):
            raise TypeError("StationInputs.hours values must be a list or None")
        kept = []
        for period in periods:
            if type(period) not in (list, tuple) or len(period) != 2:
                raise TypeError("StationInputs.hours periods must be (open, close)")
            start, end = period
            if not (_aware(start) and _aware(end)):
                raise TypeError("StationInputs.hours times must be aware datetimes")
            if not start < end:
                raise ValueError("StationInputs.hours periods must have open before close")
            kept.append((start, end))
        out[ref] = tuple(kept)
    return MappingProxyType(out)


@dataclass(frozen=True, slots=True, repr=False)
class StationInputs:
    """TL-2: `stations` (FP-1 dicts; their fields are checked by `build_catalog`),
    `station_snapshot_version`, `hours` (FU-6) and `evidence` (`EV-STATION` or None).
    `fresh_stations()` gives a new `list` of new `dict` for `build_catalog` (C-25-1). The `repr`
    leaves out the stations (they hold coordinates)."""

    stations: tuple[dict, ...]
    station_snapshot_version: str
    hours: Mapping
    evidence: dict | None

    def __post_init__(self) -> None:
        stations = _tuple_of(self.stations, dict, "StationInputs.stations")
        object.__setattr__(self, "stations", tuple(copy.deepcopy(s) for s in stations))
        check_text(self.station_snapshot_version, "StationInputs.station_snapshot_version")
        object.__setattr__(self, "hours", _hours(self.hours))
        object.__setattr__(self, "evidence",
                           _evidence(self.evidence, "EV-STATION", "StationInputs.evidence"))

    def fresh_stations(self) -> list[dict]:
        return [copy.deepcopy(s) for s in self.stations]

    def __repr__(self) -> str:
        return _summary(self, n_stations=len(self.stations), n_hours=len(self.hours),
                        has_evidence=self.evidence is not None)  # CL-PLN-14


@dataclass(frozen=True, slots=True, repr=False)
class RoadEventsInput:
    """TL-3: `events` are `(event_id, kind)` with kind `closure` or `control`, already limited to
    this route and `plan_date`. `source_available = False` means no events and no evidence."""

    source_available: bool
    events: tuple[tuple[str, str], ...]
    evidence: dict | None

    def __post_init__(self) -> None:
        if type(self.source_available) is not bool:
            raise TypeError("RoadEventsInput.source_available must be a bool")
        if type(self.events) not in (tuple, list):
            raise TypeError("RoadEventsInput.events must be a tuple or a list")
        events = []
        for event in self.events:
            if type(event) not in (tuple, list) or len(event) != 2:
                raise TypeError("RoadEventsInput.events items must be (event_id, kind)")
            check_text(event[0], "RoadEventsInput event_id")
            _enum(event[1], ("closure", "control"), "RoadEventsInput event kind")
            events.append((event[0], event[1]))
        evidence = _evidence(self.evidence, "EV-ROAD", "RoadEventsInput.evidence")
        if not self.source_available and (events or evidence is not None):
            raise ValueError("RoadEventsInput without a source has no events and no evidence")
        object.__setattr__(self, "events", tuple(events))
        object.__setattr__(self, "evidence", evidence)

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, source_available=self.source_available, n_events=len(self.events),
                        has_evidence=self.evidence is not None)


@dataclass(frozen=True, slots=True, repr=False)
class Rule3Context:
    """TL-4: what rule 3 receives: copies of the route catalog records, the ETA header and
    segments, the trip type and the plan date. Everything is deep-copied when it is built; the
    `repr` leaves out the records (the segments hold coordinates).

    SPEC-WX CL-WX-14 (K-1) adds `eta_unknown_detail`, last and with a default, so every existing way
    of building it is unchanged: the EV-7 text the evaluation computed for rules 1 and 2 when the ETA
    is unknown (it fills rule 3's `R3_ETA_UNKNOWN` template), or None. It is None or a non-empty str
    without control characters, and it must be None when the ETA status is `ok`."""

    route: dict
    route_segments: tuple[dict, ...]
    checkpoints: tuple[dict, ...]
    eta_header: dict
    eta_segments: tuple[dict, ...]
    trip_type: str
    plan_date: date
    eta_unknown_detail: str | None = None

    def __post_init__(self) -> None:
        for name in ("route", "eta_header"):
            if type(getattr(self, name)) is not dict:
                raise TypeError(f"Rule3Context.{name} must be a dict")
            object.__setattr__(self, name, copy.deepcopy(getattr(self, name)))
        for name in ("route_segments", "checkpoints", "eta_segments"):
            items = _tuple_of(getattr(self, name), dict, f"Rule3Context.{name}")
            object.__setattr__(self, name, tuple(copy.deepcopy(i) for i in items))
        _enum(self.trip_type, TRIP_TYPES, "Rule3Context.trip_type")
        if type(self.plan_date) is not date:
            raise TypeError("Rule3Context.plan_date must be a datetime.date")
        detail = self.eta_unknown_detail
        if detail is not None:
            if type(detail) is not str:
                raise TypeError("Rule3Context.eta_unknown_detail must be a str or None")
            if not detail or any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in detail):
                raise ValueError("Rule3Context.eta_unknown_detail must be non-empty, without control characters")
            if self.eta_header.get("status") == "ok":
                raise ValueError("Rule3Context.eta_unknown_detail must be None when the ETA status is ok")

    def __repr__(self) -> str:
        return f"Rule3Context(n_segments={len(self.route_segments)}, trip_type={self.trip_type!r})"


@dataclass(frozen=True, slots=True, repr=False)
class Rule3Input:
    """TL-4: `evaluate(Rule3Context) -> dict` returns rule 3's RuleResult (checked by the
    evaluation, PLN-3). There is no default implementation and no default value for `evaluate` and
    `evidence` (fail closed until W-VAL-R3). `evidence` is `EV-FORECAST` (TB-5, the rule 3 source)
    or None.

    SPEC-WX WX-3 adds two fields with defaults, so every existing way of building it is unchanged:
    `weather(Rule3Context) -> list[dict]` gives the WeatherSegment of each segment for the same
    context (`planner.evaluate` checks it against rule 3's result and the ETA), or None for no
    weather (the candidate's `weather` stays empty); `area_evidence` is `EV-AREA` (the township
    boundary file) or None, added to the PlanResult's Evidence by `planner.run`."""

    evaluate: Callable[[Rule3Context], dict]
    evidence: dict | None
    weather: Callable[[Rule3Context], list[dict]] | None = None
    area_evidence: dict | None = None

    def __post_init__(self) -> None:
        if not callable(self.evaluate):
            raise TypeError("Rule3Input.evaluate must be callable")
        if self.weather is not None and not callable(self.weather):
            raise TypeError("Rule3Input.weather must be callable or None")
        object.__setattr__(self, "evidence", _evidence(self.evidence, "EV-FORECAST", "Rule3Input.evidence"))
        object.__setattr__(self, "area_evidence",
                           _evidence(self.area_evidence, "EV-AREA", "Rule3Input.area_evidence"))

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, has_evidence=self.evidence is not None,
                        has_weather=self.weather is not None,
                        has_area_evidence=self.area_evidence is not None)


@dataclass(frozen=True, slots=True, repr=False)
class RouteTools:
    """SPEC-CONF DD-CONF-10 (1): the four tool inputs of TL-1 to TL-4 that a caller binds after the
    route is resolved (`PlanContext.route_tools`): `dusk`, `stations`, `road_events` and `rule3`.
    Each field must be exactly its TL type (the same check as `PlanContext`); the TL types check
    their own contents when they are built. The `repr` shows each field's own summary only."""

    dusk: DuskInput
    stations: StationInputs
    road_events: RoadEventsInput
    rule3: Rule3Input

    def __post_init__(self) -> None:
        for name, kind in (("dusk", DuskInput), ("stations", StationInputs),
                           ("road_events", RoadEventsInput), ("rule3", Rule3Input)):
            if type(getattr(self, name)) is not kind:
                raise TypeError(f"RouteTools.{name} must be a {kind.__name__}")

    def __repr__(self) -> str:  # CL-PLN-14: the fields' own summaries only
        return (f"RouteTools(dusk={self.dusk!r}, stations={self.stations!r}, "
                f"road_events={self.road_events!r}, rule3={self.rule3!r})")


def check_tool_evidence(data_mode: str, dusk: DuskInput, stations: StationInputs,
                        road_events: RoadEventsInput, rule3: Rule3Input) -> None:
    """TL-5 with `data_mode`: in Snapshot Mode no injected Evidence may be `live_api` (S8); rule 3's
    `area_evidence` (SPEC-WX WX-3) is checked as well. Raises ValueError (fixed message) otherwise;
    returns None when the inputs are acceptable."""
    if type(data_mode) is not str or data_mode not in ("live", "snapshot"):
        raise ValueError("data_mode must be live or snapshot")
    for value, kind in ((dusk, DuskInput), (stations, StationInputs),
                        (road_events, RoadEventsInput), (rule3, Rule3Input)):
        if type(value) is not kind:
            raise TypeError(f"check_tool_evidence takes a {kind.__name__}")
    if data_mode == "snapshot":
        injected = [value.evidence for value in (dusk, stations, road_events, rule3)]
        injected.append(rule3.area_evidence)
        for evidence in injected:
            if evidence is not None and evidence.get("source_type") == "live_api":
                raise ValueError("Snapshot Mode does not accept live_api evidence")


# ================================================================ BreakRequest and outcomes

@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class BreakRequest:
    """SPEC-001 4.1 BreakRequest after interpretation: one rider-requested break whose place is
    known, before it is mapped to a checkpoint. `place_kind` keeps the category of the place
    (CL-PLN-12, R-34-4): `via` means `place` is the code of one of the route request's `via`
    landmarks; `turnaround` means the turnaround, and `place` is the fixed value `turnaround`.
    `planner.breaks.map_rider_breaks` maps by `place_kind`, never by comparing `place` with
    `turnaround`. `duration_s` is greater than 0 or None (None only before CQ-6 is answered; such
    a request cannot be mapped)."""

    place_kind: str
    place: str
    direction: str | None
    duration_s: int | None
    source_text: str = field(repr=False)
    origin: str

    def __post_init__(self) -> None:
        _enum(self.place_kind, PLACE_KINDS, "BreakRequest.place_kind")
        check_text(self.place, "BreakRequest.place")
        if (self.place == TURNAROUND_PLACE) != (self.place_kind == "turnaround"):
            raise ValueError("BreakRequest.place does not match its place_kind (CL-PLN-12)")
        _enum(self.direction, BREAK_DIRECTIONS, "BreakRequest.direction", nullable=True)
        if self.duration_s is not None:
            if not _is_int(self.duration_s):
                raise TypeError("BreakRequest.duration_s must be an int or None")
            if self.duration_s <= 0:
                raise ValueError("BreakRequest.duration_s must be greater than 0")
        check_text(self.source_text, "BreakRequest.source_text")
        _enum(self.origin, BREAK_REQUEST_ORIGINS, "BreakRequest.origin")

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, place_kind=self.place_kind, direction=self.direction,
                        duration_s=self.duration_s, origin=self.origin)


def _messages(value, name: str) -> tuple[str, ...]:
    messages = _tuple_of(value, str, name)
    if not messages or not all(messages):
        raise ValueError(f"{name} must hold at least one non-empty message")
    return messages


@dataclass(frozen=True, slots=True, repr=False)
class RefuelUnsupported:
    """UN-7 (RN-1): the trip description names where to refuel; no plan. One
    TX-REFUEL-UNSUPPORTED message per request."""

    messages: tuple[str, ...] = field(repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "messages", _messages(self.messages, "RefuelUnsupported.messages"))

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, n_messages=len(self.messages))


@dataclass(frozen=True, slots=True, repr=False)
class BreakBlocked:
    """CQ-8, BR-2 (RN-1): a rider-requested break cannot be arranged; no plan. One U-12
    (TX_BREAK_UNPLACEABLE) or TX-BREAK-ENDPOINT message per affected break."""

    messages: tuple[str, ...] = field(repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "messages", _messages(self.messages, "BreakBlocked.messages"))

    def __repr__(self) -> str:  # CL-PLN-14: no unchecked or trip-description string
        return _summary(self, n_messages=len(self.messages))


@dataclass(frozen=True, slots=True, repr=False)
class Clarification:
    """RN-1: the one round of questions. `request` is the ClarificationRequest (SPEC-001 4.2; it
    passes `plan.validate_plan_response`), `pending` the in-memory state for `apply_answers`.
    `request` gives a fresh copy each time it is read."""

    _request: dict
    pending: PendingPlan

    @property
    def request(self) -> dict:
        return copy.deepcopy(self._request)

    def __repr__(self) -> str:
        return f"Clarification(n_questions={len(self._request['questions'])})"
