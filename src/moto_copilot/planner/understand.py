"""UNDERSTAND: reading the Planner's output, the one round of questions and the answers
(SPEC-PLN v1 UN-1 to UN-8 with UN-2a of CL-PLN-1, CQ-1 to CQ-9; SPEC-001 4.1, 4.2, 7.10; PLN-2).

`interpret(output, form=..., vocabulary=..., profile=..., request_id=...)` takes the Planner's
UNDERSTAND output (PD-IO) and returns exactly one of:

- `StepFailure("understand", "invalid_output")`: the output is not of the LM-9 shape, or breaks
  UN-1 (a code that is not in the vocabulary or the start anchor, or of the wrong kind) or UN-2 /
  UN-2a (a quote that is not a non-empty substring of the trip description as written, or that
  itself makes `plan.has_coordinate_pair`, `plan.has_gpx_name` or `plan.starts_like_path` true).
  A `StepFailure` of the UNDERSTAND step is passed through unchanged (LM-8: the caller reports
  `PlannerUnavailable`).
- `RouteNotResolved`: UN-5, no target GPX and `unresolved_names` is not empty or there is no
  destination; the caller returns the `not_in_gazetteer` route error. No question is asked.
- `RefuelUnsupported`: UN-7, the trip description names where to refuel; no plan.
- `Clarification`: CQ-1 to CQ-7, every question in one round (no second round).
- `Understood`: CQ-9, nothing to ask; the route request can be resolved.

`apply_answers(pending, answers)` applies the one round of answers (CQ-8) and returns
`Understood` or `BreakBlocked`; a missing or wrong answer to a question that must be answered is a
ValueError (the interface must let the rider answer every question; it is not a planning result).

`interpret` first checks the vocabulary with the Profile (`profile.check_vocabulary_for_profile`,
CL-PLN-13 (3)); a violation is a configuration error (ValueError), not a result. Then the checks
run in the order of the UN numbers (CL-PLN-13 (1)): the shape and UN-2 / UN-2a, UN-1 (with a via
code listed twice also `invalid_output`, CL-PLN-13 (2)), then UN-3, UN-4, UN-5, UN-7 and the
questions. `turnaround` is a reserved code (CL-PLN-12): a break place `turnaround` always means
the turnaround, and every answer keeps its category (`via` or `turnaround`) into the resulting
`BreakRequest.place_kind` (R-34-4). A rider-requested break is never dropped: it is either mapped, or
asked about, or cancelled by the rider's own answer, or reported as `BreakBlocked` (SPEC-001 4.1
rule 9). A cancelled break does not change `rest_policy` (S49, S83).

Every question text and option is a fixed text of `plan.texts`, a vocabulary or Profile name, or
the quoted `source_text` the template asks for. Nothing here is produced by a language model, and
nothing here guesses from keywords (S52). Errors are TypeError or ValueError with a fixed message
that never contains the trip description or an answer, and carry no chained exception (DD-CON-2).
In memory only (DD-PLN-4).
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass, field

from ..plan import has_coordinate_pair, has_gpx_name, starts_like_path, texts, validate_plan_response
from ..plan.texts import CONFLICT_FIELD_LABELS
from .form import PlanForm, check_form
from .profile import (
    RESERVED_REF_ID,
    PlaceOption,
    PlaceVocabulary,
    RiderProfile,
    check_ref_id,
    check_vocabulary_for_profile,
)
from .types import (
    BreakBlocked,
    BreakRequest,
    Clarification,
    RefuelUnsupported,
    StepFailure,
    UnderstandOutput,
    understand_output_problem,
)

__all__ = [
    "ANSWER_MINUTES_MAX",
    "ANSWER_MINUTES_MIN",
    "TURNAROUND",
    "PendingPlan",
    "RouteNotResolved",
    "Understood",
    "apply_answers",
    "interpret",
]

TURNAROUND = RESERVED_REF_ID
"""The fixed BreakRequest `place` of the turnaround (SPEC-001 4.1); a reserved code that no
vocabulary or start anchor code may use (CL-PLN-12)."""

ANSWER_MINUTES_MIN, ANSWER_MINUTES_MAX = 1, 600
"""CQ-6, CQ-7: an answer in minutes is an int from 1 to 600."""


# ================================================================ results

def _invalid() -> StepFailure:
    return StepFailure("understand", "invalid_output")


@dataclass(frozen=True, slots=True, repr=False)
class RouteNotResolved:
    """UN-5: the `not_in_gazetteer` route error. `unresolved` is the Planner's `unresolved_names`
    (word for word from the trip description; it may be empty when only the destination is
    missing). `route_request` and `conflicts` are what was read so far, for the result's
    `adopted_conditions` (PLN-6, AS-8); each read gives a fresh copy."""

    unresolved: tuple[str, ...]
    _route_request: dict
    _conflicts: tuple[dict, ...]
    rest_policy: str

    @property
    def route_request(self) -> dict:
        return copy.deepcopy(self._route_request)

    @property
    def conflicts(self) -> list[dict]:
        return copy.deepcopy(list(self._conflicts))

    def __repr__(self) -> str:
        return f"RouteNotResolved(n_unresolved={len(self.unresolved)})"


@dataclass(frozen=True, slots=True, repr=False)
class Understood:
    """CQ-9: nothing left to ask. `route_request` is a complete RouteRequest (SPEC-001 4.1) for
    `resolve_route`; `break_requests` are the rider's breaks, each mapped to a `via` code or to the
    turnaround and with a length; `conflicts` are ConflictNotice objects. The two default break
    settings are the Profile's, or this run's answers to CQ-7 (not written back to the Profile).
    `route_request` and `conflicts` give a fresh copy each time they are read."""

    _route_request: dict
    break_requests: tuple[BreakRequest, ...]
    rest_policy: str
    _conflicts: tuple[dict, ...]
    default_break_interval_min: int | None
    default_break_duration_min: int | None

    @property
    def route_request(self) -> dict:
        return copy.deepcopy(self._route_request)

    @property
    def conflicts(self) -> list[dict]:
        return copy.deepcopy(list(self._conflicts))

    def __repr__(self) -> str:
        return (f"Understood(trip_type={self._route_request['trip_type']!r}, "
                f"n_breaks={len(self.break_requests)}, rest_policy={self.rest_policy!r})")


@dataclass(frozen=True, slots=True, repr=False)
class _Draft:
    """One rider-requested break while questions are open."""

    place_kind: str | None     # "via" or "turnaround" (R-34-4), or None when the place is asked
    place: str | None          # the via code, TURNAROUND, or None when the place is asked
    direction: str | None
    duration_s: int | None
    source_text: str = field(repr=False)
    place_q: int | None        # question numbers, or None
    direction_q: int | None
    duration_q: int | None


@dataclass(frozen=True, slots=True, repr=False)
class _Question:
    kind: str                  # start, entry, trip, place, direction, duration, d_duration, d_interval
    topic: str
    text: str = field(repr=False)
    options: tuple[str, ...] | None = field(repr=False)
    values: tuple = field(repr=False)
    draft: int | None


@dataclass(frozen=True, slots=True, repr=False)
class PendingPlan:
    """The in-memory state between the question round and `apply_answers` (RN-1). The
    ClarificationRequest has only texts and options; the mapping from each option back to its value
    is kept here (CQ). Nothing is written anywhere."""

    _route_request: dict
    _drafts: tuple[_Draft, ...]
    _questions: tuple[_Question, ...]
    rest_policy: str
    _conflicts: tuple[dict, ...]
    _vocabulary: PlaceVocabulary
    _start_anchor: PlaceOption | None
    _default_interval: int | None
    _default_duration: int | None

    def __repr__(self) -> str:
        return f"PendingPlan(n_questions={len(self._questions)})"


# ================================================================ argument checks

def _check_context(form, vocabulary, profile, request_id) -> None:
    if type(form) is not PlanForm:
        raise TypeError("interpret takes a PlanForm")
    if type(vocabulary) is not PlaceVocabulary:
        raise TypeError("interpret takes a PlaceVocabulary")
    if type(profile) is not RiderProfile:
        raise TypeError("interpret takes a RiderProfile")
    check_vocabulary_for_profile(vocabulary, profile)  # CL-PLN-13 (3): first, a configuration check
    check_ref_id(request_id, "request_id")  # SC-1: the same pattern as ref_id
    if not check_form(form).ok:
        raise ValueError("interpret needs a form that passed check_form")


# ================================================================ UN-2, UN-2a: quotes

def _quotes(o: UnderstandOutput) -> list[str]:
    found = [b.source_text for b in o.break_requests]
    found += [c.free_text_value for c in o.conflicts]
    if o.route_text is not None:
        found.append(o.route_text)
    return found + list(o.unresolved_names) + list(o.refuel_requests)


def _quote_ok(quote: str, free_text: str | None) -> bool:
    """UN-2: a non-empty substring of the trip description as written (before NFKC). UN-2a: the
    quote itself makes none of the three `plan` predicates true (R-29-PLN2-1). The predicates are
    applied to the quote as it is, with no GD-7 stripped view (R-33-PLN2-1)."""
    if free_text is None or not quote or quote not in free_text:
        return False
    return not (has_coordinate_pair(quote) or has_gpx_name(quote) or starts_like_path(quote))


# ================================================================ UN-1: codes

def _place_ref(kind: str, ref_id: str, name: str, entry_ref_id: str | None = None) -> dict:
    return {"kind": kind, "ref_id": ref_id, "name": name, "entry_ref_id": entry_ref_id}


def _places(o: UnderstandOutput, vocabulary: PlaceVocabulary, anchor: PlaceOption | None):
    """UN-1: (origin, destination, via) as PlaceRef dicts, with `kind` and `name` filled from the
    vocabulary or the start anchor; None when any code breaks UN-1."""
    origin = None
    if o.origin is not None:
        ref = o.origin.ref_id
        option = vocabulary.get(ref)
        if anchor is not None and ref == anchor.ref_id:
            origin = _place_ref("start_anchor", anchor.ref_id, anchor.name)
        elif option is not None and option.kind == "landmark":
            origin = _place_ref("landmark", option.ref_id, option.name)
        else:
            return None
    destination = None
    if o.destination is not None:
        option = vocabulary.get(o.destination.ref_id)
        entry = o.destination.entry_ref_id
        if option is None:
            return None
        if option.kind == "landmark":
            if entry is not None:
                return None
        elif entry is not None and option.entry_name(entry) is None:
            return None
        destination = _place_ref(option.kind, option.ref_id, option.name,
                                 entry if option.kind == "road" else None)
    via = []
    for choice in o.via:
        option = vocabulary.get(choice.ref_id)
        if option is None or option.kind != "landmark":
            return None
        via.append(_place_ref("landmark", option.ref_id, option.name))
    if len({p["ref_id"] for p in via}) != len(via):  # CL-PLN-13 (2): a via code twice
        return None
    return origin, destination, via


# ================================================================ UN-3, UN-4: conflicts

def _conflict_notice(field_name: str, value: str) -> dict:
    if field_name == "target_gpx_ref":
        message = texts.TX_CONFLICT_GPX.format(free_text_value=value)
    else:
        message = texts.TX_CONFLICT.format(free_text_value=value,
                                           field_label=CONFLICT_FIELD_LABELS[field_name])
    return {"field": field_name, "free_text_value": value, "adopted": "form", "message": message}


def _conflicts(o: UnderstandOutput, form: PlanForm, has_gpx: bool) -> list[dict]:
    """UN-3: a `trip_type` ConflictNotice only when the form has a trip type, the Planner read a
    different one and gave the quote in `conflicts` (the main program does not guess the quote).
    The other fields cannot be compared here (the Planner does not output their values); each of
    the Planner's entries for them becomes a ConflictNotice. UN-4: with a target GPX, a non-null
    `route_text` adds a `target_gpx_ref` ConflictNotice (TX-CONFLICT-GPX)."""
    trip_differs = (form.trip_type is not None and o.trip_type is not None
                    and o.trip_type != form.trip_type)
    notices = []
    for c in o.conflicts:
        if c.field == "trip_type" and not trip_differs:
            continue
        notices.append(_conflict_notice(c.field, c.free_text_value))
    if has_gpx and o.route_text is not None:
        notices.append(_conflict_notice("target_gpx_ref", o.route_text))
    return notices


# ================================================================ questions

def _question(kind, topic, text, options, values, draft=None) -> _Question:
    if options is not None:
        options = tuple(options)
        if not options:
            raise ValueError("a question with fixed options has no option to offer")
        if len(set(options)) != len(options):
            raise ValueError("the options of a question are not distinct (CQ-8 answers by option)")
    return _Question(kind, topic, text, options, tuple(values), draft)


def _start_question(vocabulary: PlaceVocabulary, anchor: PlaceOption | None) -> _Question:
    """CQ-1: the start anchor's name (if any), then every landmark name in vocabulary order."""
    options, values = [], []
    if anchor is not None:
        options.append(anchor.name)
        values.append(_place_ref("start_anchor", anchor.ref_id, anchor.name))
    for option in vocabulary.landmarks:
        options.append(option.name)
        values.append(_place_ref("landmark", option.ref_id, option.name))
    return _question("start", "start_point", texts.TX_Q_START, options, values)


def _entry_question(road: PlaceOption) -> _Question:
    """CQ-2: the road's entries."""
    return _question("entry", "entry_side", texts.TX_Q_ENTRY.format(road_name=road.name),
                     [name for _, name in road.entries], [ref for ref, _ in road.entries])


def _trip_question() -> _Question:
    """CQ-3."""
    return _question("trip", "trip_type", texts.TX_Q_TRIP, [texts.TX_OPT_ONE, texts.TX_OPT_ROUND],
                     ["one_way", "round_trip"])


def _place_question(source_text: str, via: list[dict], known_round: bool, draft: int) -> _Question:
    """CQ-4 (U-10): the waypoint names, 折返點 only when the trip is known to be a round trip (S50),
    then 不安排這段休息."""
    options = [p["name"] for p in via]
    values = [("via", p["ref_id"]) for p in via]
    if known_round:
        options.append(texts.TX_OPT_TURNAROUND)
        values.append(("turnaround", TURNAROUND))
    options.append(texts.TX_OPT_NO_BREAK)
    values.append(("cancel", None))
    return _question("place", "other", texts.TX_BREAK_PLACE_QUESTION.format(source_text=source_text),
                     options, values, draft)


def _direction_question(source_text: str, place_asked: bool, trip_unknown: bool,
                        draft: int) -> _Question:
    """CQ-5: TX-Q-DIR-PLACE when the place is asked too; the 'trip type asked in the same round'
    template (U-11 variant) when the trip type is asked; U-11 otherwise."""
    if place_asked:
        template = texts.TX_Q_DIR_PLACE
    elif trip_unknown:
        template = texts.TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN
    else:
        template = texts.TX_BREAK_DIRECTION_QUESTION
    return _question("direction", "other", template.format(source_text=source_text),
                     [texts.TX_OPT_OUTBOUND, texts.TX_OPT_RETURN, texts.TX_OPT_NO_BREAK],
                     ["outbound", "return", None], draft)


def _duration_question(source_text: str, draft: int) -> _Question:
    """CQ-6: no options; the answer is 1 to 600 minutes."""
    return _question("duration", "break_duration", texts.TX_Q_BDUR.format(source_text=source_text),
                     None, (), draft)


# ================================================================ interpret

def interpret(output, *, form: PlanForm, vocabulary: PlaceVocabulary, profile: RiderProfile,
              request_id: str):
    """UN-1 to UN-8 and CQ-1 to CQ-9 on the Planner's UNDERSTAND output; see the module text for
    the five possible results. `form` must have passed `check_form` (so its trip description
    passed GD); `request_id` is the ClarificationRequest's `request_id`. Arguments of the wrong
    type raise TypeError or ValueError; anything wrong with the Planner's output is
    `invalid_output`."""
    _check_context(form, vocabulary, profile, request_id)
    if type(output) is StepFailure:
        try:  # rebuilt, so a StepFailure changed after it was built cannot pass through
            passed = StepFailure(output.step, output.reason)
        except (TypeError, ValueError, AttributeError):  # AttributeError: a field was deleted (N-34-01)
            return _invalid()
        return passed if passed.step == "understand" else _invalid()
    if understand_output_problem(output):
        return _invalid()
    if not all(_quote_ok(q, form.free_text) for q in _quotes(output)):
        return _invalid()
    anchor = profile.start_anchor
    places = _places(output, vocabulary, anchor)
    if places is None:
        return _invalid()
    origin, destination, via = places
    via_refs = [p["ref_id"] for p in via]
    has_gpx = form.target_gpx_ref is not None
    trip_type = form.trip_type if form.trip_type is not None else output.trip_type  # UN-3
    conflicts = _conflicts(output, form, has_gpx)
    if has_gpx:  # UN-4: the Planner's places are not used
        origin, destination, via, via_refs = None, None, [], []
    route_request = {
        "trip_type": trip_type, "origin": origin, "destination": destination, "via": via,
        "target_gpx_ref": form.target_gpx_ref,
        "target_gpx_turnaround_km": form.target_gpx_turnaround_km,
    }
    rest_policy = output.rest_policy  # UN-8
    if not has_gpx and (output.unresolved_names or destination is None):  # UN-5
        return RouteNotResolved(tuple(output.unresolved_names), route_request, tuple(conflicts),
                                rest_policy)
    if output.refuel_requests:  # UN-7
        return RefuelUnsupported(tuple(texts.TX_REFUEL_UNSUPPORTED.format(source_text=q)
                                       for q in output.refuel_requests))

    known_round = trip_type == "round_trip"
    maybe_round = trip_type != "one_way"
    questions: list[_Question] = []
    if not has_gpx and origin is None:  # CQ-1
        questions.append(_start_question(vocabulary, anchor))
    if destination is not None and destination["kind"] == "road" and destination["entry_ref_id"] is None:
        questions.append(_entry_question(vocabulary.get(destination["ref_id"])))  # CQ-2
    if trip_type is None:  # CQ-3
        questions.append(_trip_question())

    drafts: list[_Draft] = []
    for b in output.break_requests:  # UN-6, then CQ-4 to CQ-6 in request order
        place, kind = b.place, None
        if place is not None and known_round and destination is not None \
                and place == destination["ref_id"]:
            place, kind = TURNAROUND, "turnaround"
        elif place == TURNAROUND:  # the reserved code: never a landmark (CL-PLN-12)
            kind = "turnaround" if known_round else None
        elif place is not None and place in via_refs:  # each via code is there once (CL-PLN-13)
            kind = "via"
        mapped = kind is not None
        index = len(drafts)
        place_q = direction_q = duration_q = None
        if not mapped:
            place_q = len(questions)
            questions.append(_place_question(b.source_text, via, known_round, index))
        at_waypoint = (kind == "via") if mapped else bool(via)
        direction = b.direction if maybe_round else None
        if direction is None and maybe_round and at_waypoint:
            direction_q = len(questions)
            questions.append(_direction_question(b.source_text, place_q is not None,
                                                 trip_type is None, index))
        duration_s = b.duration_min * 60 if b.duration_min is not None else None
        if duration_s is None:
            duration_q = len(questions)
            questions.append(_duration_question(b.source_text, index))
        drafts.append(_Draft(kind, place if mapped else None, direction, duration_s, b.source_text,
                             place_q, direction_q, duration_q))

    interval, duration = profile.default_break_interval_min, profile.default_break_duration_min
    cancellable = all(d.place_q is not None or d.direction_q is not None for d in drafts)
    if rest_policy == "default" and cancellable:  # CQ-7: the defaults may apply
        if duration is None:
            questions.append(_question("d_duration", "break_duration", texts.TX_Q_DDUR, None, ()))
        if interval is None:
            questions.append(_question("d_interval", "other", texts.TX_Q_DINT, None, ()))

    if not questions:  # CQ-9
        breaks = tuple(BreakRequest(place_kind=d.place_kind, place=d.place,
                                    direction=d.direction if maybe_round else None,
                                    duration_s=d.duration_s, source_text=d.source_text,
                                    origin="free_text") for d in drafts)
        return Understood(route_request, breaks, rest_policy, tuple(conflicts), interval, duration)

    request = {"request_id": request_id,
               "questions": [{"topic": q.topic, "text": q.text,
                              "options": list(q.options) if q.options is not None else None}
                             for q in questions]}
    problems = validate_plan_response(request)
    if problems:
        ids = sorted({p.split(":", 1)[0] for p in problems})
        raise ValueError("the clarification request does not conform: " + ", ".join(ids))
    pending = PendingPlan(route_request, tuple(drafts), tuple(questions), rest_policy,
                          tuple(conflicts), vocabulary, anchor, interval, duration)
    return Clarification(request, pending)


# ================================================================ CQ-8: apply_answers

def _minutes(value, number: int) -> int:
    if type(value) is not int:
        raise ValueError(f"the answer to question {number} must be a whole number of minutes")
    if not ANSWER_MINUTES_MIN <= value <= ANSWER_MINUTES_MAX:
        raise ValueError(f"the answer to question {number} must be 1 to 600 minutes")
    return value


def _option_value(question: _Question, value, number: int):
    if type(value) is not str or value not in question.options:
        raise ValueError(f"the answer to question {number} is not one of its options")
    return question.values[question.options.index(value)]


def apply_answers(pending: PendingPlan, answers: Mapping) -> Understood | BreakBlocked:
    """CQ-8. `answers` maps a question number (0-based, the index in the ClarificationRequest's
    `questions`) to the chosen option string, or to an int of minutes for CQ-6 and CQ-7.

    - CQ-1 to CQ-3, CQ-6, CQ-7: no answer, an answer that is not an option, or minutes outside 1
      to 600 raise ValueError.
    - CQ-4, CQ-5: an answer, when given, must be one of the options (ValueError otherwise).
      「不安排這段休息」 cancels that break only; `rest_policy` does not change (S49, S83). When the
      trip type is answered as one way, a direction answer is not used (S85). A break whose place
      is still unknown (CQ-4 not answered), or that is at a waypoint of a round trip with no
      direction (CQ-5 needed and not answered), is `BreakBlocked`: one U-12 text per such break.
    - A break that used an answer has `origin = clarification`; the others keep `free_text`.
    """
    if type(pending) is not PendingPlan:
        raise TypeError("apply_answers takes a PendingPlan")
    if not isinstance(answers, Mapping):
        raise TypeError("apply_answers takes a mapping of answers")
    questions = pending._questions
    for key in answers:
        if type(key) is not int or not 0 <= key < len(questions):
            raise ValueError("an answer refers to no question of this round")

    route_request = copy.deepcopy(pending._route_request)
    interval, duration = pending._default_interval, pending._default_duration
    chosen: dict[int, object] = {}  # question number -> value
    for number, q in enumerate(questions):
        given = number in answers
        if q.kind in ("place", "direction"):
            if given:
                chosen[number] = _option_value(q, answers[number], number)
            continue
        if not given:
            raise ValueError(f"question {number} must be answered")
        value = answers[number]
        if q.kind == "start":
            route_request["origin"] = copy.deepcopy(_option_value(q, value, number))
        elif q.kind == "entry":
            route_request["destination"]["entry_ref_id"] = _option_value(q, value, number)
        elif q.kind == "trip":
            route_request["trip_type"] = _option_value(q, value, number)
        elif q.kind == "duration":
            chosen[number] = _minutes(value, number) * 60
        elif q.kind == "d_duration":
            duration = _minutes(value, number)
        elif q.kind == "d_interval":
            interval = _minutes(value, number)
        else:  # pragma: no cover - the kinds are fixed in this module
            raise ValueError("unknown question kind")

    round_trip = route_request["trip_type"] == "round_trip"
    breaks: list[BreakRequest] = []
    blocked: list[str] = []
    for d in pending._drafts:
        used = False
        kind, place, direction, duration_s = d.place_kind, d.place, d.direction, d.duration_s
        if d.place_q is not None:
            answer = chosen.get(d.place_q)  # (category, value): the category is kept (R-34-4)
            if answer is not None and answer[0] == "cancel":
                continue
            kind, place = answer if answer is not None else (None, None)
            used = answer is not None
        if d.direction_q is not None and d.direction_q in chosen:
            if chosen[d.direction_q] is None:  # 不安排這段休息, whatever the trip type
                continue
            if round_trip and kind == "via":
                direction, used = chosen[d.direction_q], True
        if d.duration_q is not None:
            duration_s, used = chosen[d.duration_q], True
        if not round_trip:
            direction = None  # one way: no direction (S85)
        if kind is None or (round_trip and kind == "via" and direction is None) \
                or (kind == "turnaround" and not round_trip):
            blocked.append(texts.TX_BREAK_UNPLACEABLE.format(source_text=d.source_text))
            continue
        breaks.append(BreakRequest(place_kind=kind, place=place, direction=direction,
                                   duration_s=duration_s, source_text=d.source_text,
                                   origin="clarification" if used else "free_text"))
    if blocked:
        return BreakBlocked(tuple(blocked))
    return Understood(route_request, tuple(breaks), pending.rest_policy, pending._conflicts,
                      interval, duration)
