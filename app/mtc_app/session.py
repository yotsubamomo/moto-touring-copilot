"""The flow, the session state and the clarification (SPEC-APP v1 SS-1 to SS-8, ER-1 to ER-4; APP-2).

Session state (SS-2; the keys are the constants below): `OUTCOME` (the last outcome shown as the
result, or `NotReady`), `PENDING` and `PENDING_CTX` (the `pending` of a `run.Clarification`, kept as
the very same object, and its `PlanContext`), `SUBMITTED` (the `form.FieldValues` that produced the
current outcome), `RESULT_META` (`backend.margin_basis()` of that plan), `RESULT_PACE` (the
`pace_version` of the coverage summary when that outcome was stored, DD-ING-12 (4)) and, in the demo
entry, `DEMO_CASE` (the code of the demo case, PG-4). Clearing the result clears the first six
together (`RESULT_KEYS`). The Profile block keeps two more (DD-ING-12 (2)): `PROFILE_RESULT` (the
`mtc_app.backend.ProfileUpdate` counts of the last 「更新 Profile」) and `PROFILE_UPLOAD_COUNT` (the
counter in the key of the upload element; a new key clears the element). No uploaded byte, file
object or file name is stored by the app. Nothing is serialised, copied or written anywhere else
(DD-APP-5).

- `plan(backend, values, progress, notes, pace_version)`: SS-1. `readiness()` not empty ->
  `NotReady`, nothing else runs; app-level field errors -> shown, nothing else runs; otherwise
  `run.start_plan` with `now = backend.now()` (R-39-APP2-1) and `request_id = uuid4().hex`.
  SPEC-CONF DD-CONF-8 (FI-6): the target route GPX of the path field comes from the backend's
  `read_target_gpx` with the text of the path field (`form_extras()` for a backend without it),
  inside ER-1; a value
  without `target_gpx_ref` (the backend could not use the file) -> TX-CONF-GPX-UNREADABLE under the
  field and in the summary (FI-5), and nothing else runs. No path, file name or byte is kept here.
- `dispatch(...)`: SS-4, only with `isinstance` on the classes `run` exports.
- `render_clarification(area, progress)`: SS-3; the reply calls `run.continue_plan` with `pending`
  and `pending_ctx` unchanged. The keys of its elements are `question_key` and `reply_key`
  (`CLARIFY_KEY_PREFIX`, `CLARIFY_REPLY_SUFFIX`; TI-APP-PAGEDOC-1).
- `cancel_if_changed(values)`: SS-7; `cancel_if_profile_changed(pace_version)`: SS-7 for a Profile
  update while a clarification is pending (DD-ING-12 (4), TX-ING-CLARIFY-CANCELLED of CL-ING-9).
  `stale_reason(values, pace_version)`: SS-5, with TX-ING-STALE-PROFILE (TX-ING-STALE-UNREADABLE
  when the summary could not be read, CL-ING-10) first when the summary's `pace_version` is no
  longer the stored one (CR-P6).

Errors (ER-1 to ER-4): reading the target route GPX, `backend.new_context`, `run.start_plan` and
`run.continue_plan` run inside one `try`; any exception clears `PENDING`, `PENDING_CTX` and the result
and shows TX-APP-INTERNAL only (TI-APP-ERR-2).
Nothing of the exception is shown, kept or logged; the `except` blocks only set a flag; no input
type is built in an `except` block; there is no retry.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass

import streamlit as st

import moto_copilot.planner.run as run

from . import form as F
from . import texts as T

OUTCOME = "mtc-outcome"
PENDING = "mtc-pending"
PENDING_CTX = "mtc-pending-ctx"
SUBMITTED = "mtc-submitted"
RESULT_META = "mtc-result-meta"
RESULT_PACE = "mtc-result-pace-version"
DEMO_CASE = "demo_case"
RESULT_KEYS = (OUTCOME, PENDING, PENDING_CTX, SUBMITTED, RESULT_META, RESULT_PACE)
PROFILE_RESULT = "mtc-profile-result"
PROFILE_UPLOAD_COUNT = "mtc-profile-upload-count"
CLARIFY_KEY_PREFIX = "mtc-clarify-"
CLARIFY_REPLY_SUFFIX = "-reply"
PACE_UNKNOWN = "mtc-pace-unknown"
"""The `pace_version` token when the Profile block could not read the summary (busy, not consistent
or an internal error): it equals no stored version, so a result counts as stale (fail closed,
CL-ING-10)."""

# SS-4: the outcomes of `run` that replace the current result (FormBlocked does not).
_REPLACING = (run.PlannerUnavailable, run.RefuelUnsupported, run.BreakBlocked, run.PreparationFailed,
              run.PlanOutcome)


@dataclass(frozen=True, slots=True)
class NotReady:
    """SS-1 (1): the codes of the missing components (BE-3)."""

    items: tuple[str, ...]


@dataclass(slots=True)
class RunNotes:
    """What one run of the page shows besides the stored state and keeps nowhere: the field errors
    (FI-5) and a cancelled clarification (SS-7), with whether the Profile cancelled it (CL-ING-9)."""

    field_errors: tuple = ()
    cancelled: bool = False
    by_profile: bool = False


def clear_result() -> None:
    """SS-2: clear the current result, the pending clarification and its context together."""
    for key in RESULT_KEYS:
        st.session_state.pop(key, None)


def stored(key):
    return st.session_state.get(key)


def _store(outcome, values, meta, pace_version) -> None:
    clear_result()
    st.session_state[OUTCOME] = outcome
    st.session_state[SUBMITTED] = values
    st.session_state[RESULT_META] = meta
    st.session_state[RESULT_PACE] = pace_version


def _internal(progress) -> None:
    """ER-1: clear and show TX-APP-INTERNAL only."""
    clear_result()
    progress.error(T.TX_APP_INTERNAL)


def dispatch(outcome, ctx, values, meta, notes: RunNotes, progress, *, after_questions: bool,
             pace_version=None) -> None:
    """SS-4: store and show one outcome of `run`. FormBlocked keeps the current result (its errors
    are shown in this run only); Clarification clears it; the others replace it. Anything else, and
    a Clarification after the one round of questions, is a program error (ER-1). `pace_version` is
    stored with the outcome (DD-ING-12 (4))."""
    if isinstance(outcome, run.FormBlocked):
        trip = values.trip_type if values is not None else None
        notes.field_errors = F.form_errors(outcome.errors, F.deadline_label(trip))
    elif isinstance(outcome, run.Clarification) and not after_questions:
        _store(outcome, values, meta, pace_version)
        st.session_state[PENDING] = outcome.pending
        st.session_state[PENDING_CTX] = ctx
    elif isinstance(outcome, _REPLACING):
        _store(outcome, values, meta, pace_version)
    else:
        _internal(progress)


# ================================================================ SS-1, SS-6

def _target_gpx(backend):
    """DD-CONF-8: the backend's reading of the path field (`form_extras()` for a backend without
    `read_target_gpx`)."""
    read = getattr(backend, "read_target_gpx", None)
    return backend.form_extras() if read is None else read(F.gpx_text())


def plan(backend, values: F.FieldValues, progress, notes: RunNotes, pace_version=None) -> None:
    """SS-1: the one action that plans (see the module text). `pace_version` is the coverage
    summary's version shown in this run (DD-ING-12 (4))."""
    missing = tuple(backend.readiness())
    if missing:                                         # (1): no form, no file, no backend call
        _store(NotReady(missing), None, None, pace_version)
        return
    errors = F.app_errors(values)                       # (2)
    if errors:
        notes.field_errors = errors
        return
    with progress:                                       # SS-6
        status = st.status(T.TX_APP_STEPS_RUNNING, expanded=True)
    status.write(T.TX_APP_STEPS)
    outcome, ctx, meta, failed, unreadable = None, None, None, False, False
    try:                                                 # (3), ER-1
        meta = backend.margin_basis()
        extras = _target_gpx(backend)                    # DD-CONF-8, TI-APP-ERR-2
        unreadable = not hasattr(extras, "target_gpx_ref")
        if not unreadable:
            plan_form = F.compose(values, extras)
            ctx = backend.new_context(request_id=uuid.uuid4().hex, now=backend.now())
            outcome = run.start_plan(plan_form, ctx)
    except Exception:  # noqa: BLE001 - ER-1: nothing of the exception is kept or shown
        failed = True
    status.update(label=T.TX_APP_STEPS_DONE, state="complete", expanded=False)
    if failed:
        _internal(progress)
        return
    if unreadable:                                       # FI-5: the field's error, no plan
        notes.field_errors = (F.FieldError("gpx", T.TX_CONF_GPX_UNREADABLE),)
        return
    dispatch(outcome, ctx, values, meta, notes, progress, after_questions=False,   # (4)
             pace_version=pace_version)


# ================================================================ SS-3

def is_required(question: dict) -> bool:
    """SS-3: a question without options (minutes) or whose topic is not `other` must be answered
    (CQ-1 to CQ-3, CQ-6, CQ-7); the place and direction questions (CQ-4, CQ-5) may stay empty."""
    return question.get("options") is None or question.get("topic") != "other"


def question_key(request_id: str, number: int) -> str:
    return f"{CLARIFY_KEY_PREFIX}{request_id}-{number}"


def reply_key(request_id: str) -> str:
    return f"{CLARIFY_KEY_PREFIX}{request_id}{CLARIFY_REPLY_SUFFIX}"


def render_clarification(area, progress, notes: RunNotes) -> None:
    """SS-3: the questions of the stored `run.Clarification`, then the reply (see the module text)."""
    outcome = stored(OUTCOME)
    if notes.cancelled:
        area.warning(T.TX_ING_CLARIFY_CANCELLED if notes.by_profile else T.TX_APP_CLARIFY_CANCELLED)
        return
    if not isinstance(outcome, run.Clarification) or PENDING not in st.session_state:
        return
    ctx = stored(PENDING_CTX)
    request_id = ctx.request_id
    questions = outcome.request["questions"]
    keys = [question_key(request_id, number) for number in range(len(questions))]
    with area.container():
        with st.chat_message("assistant"):
            st.write(T.TX_APP_CLARIFY_INTRO)
            for question, key in zip(questions, keys):
                if question.get("options") is not None:
                    st.radio(question["text"], question["options"], index=None, key=key)
                else:
                    st.number_input(question["text"], min_value=1, max_value=600, step=1, value=None,
                                    key=key)
            replied = st.button(T.TX_CLARIFY_BUTTON, key=reply_key(request_id))
            message = st.empty()
    if not replied:
        return
    answers, missing = {}, False
    for number, (question, key) in enumerate(zip(questions, keys)):
        value = st.session_state.get(key)
        if value is None:
            missing = missing or is_required(question)
        else:
            answers[number] = value
    if missing:
        message.error(T.TX_APP_CLARIFY_INCOMPLETE)
        return
    _reply(area, progress, notes, answers)


def _reply(area, progress, notes: RunNotes, answers: dict) -> None:
    """SS-3: `run.continue_plan(pending, answers, pending_ctx)` (ER-1), then SS-4."""
    pending, ctx = stored(PENDING), stored(PENDING_CTX)
    values, meta, pace_version = stored(SUBMITTED), stored(RESULT_META), stored(RESULT_PACE)
    with progress:
        status = st.status(T.TX_APP_STEPS_RUNNING, expanded=True)
    status.write(T.TX_APP_STEPS)
    outcome, failed = None, False
    try:
        outcome = run.continue_plan(pending, answers, ctx)
    except Exception:  # noqa: BLE001 - ER-1: nothing of the exception is kept or shown
        failed = True
    status.update(label=T.TX_APP_STEPS_DONE, state="complete", expanded=False)
    st.session_state.pop(PENDING, None)
    st.session_state.pop(PENDING_CTX, None)
    area.empty()
    if failed:
        _internal(progress)
        return
    dispatch(outcome, None, values, meta, notes, progress, after_questions=True, pace_version=pace_version)


# ================================================================ SS-5, SS-7

def cancel_if_changed(values: F.FieldValues, notes: RunNotes) -> None:
    """SS-7: a field changed while a clarification is pending -> the clarification is cancelled."""
    if PENDING in st.session_state and stored(SUBMITTED) != values:
        clear_result()
        notes.cancelled = True


def cancel_if_profile_changed(pace_version, notes: RunNotes) -> None:
    """DD-ING-12 (4): as SS-7, when the summary's `pace_version` is no longer the one stored with the
    pending clarification (the Profile was updated or cannot be read) -> the clarification is
    cancelled, shown with TX-ING-CLARIFY-CANCELLED (CL-ING-9). It runs after `cancel_if_changed`: when
    SS-7 already cancelled it in this run (a field changed), nothing is pending here and only
    TX-APP-CLARIFY-CANCELLED is shown. An unknown version (`PACE_UNKNOWN`) differs from every stored
    one (CL-ING-10)."""
    if PENDING in st.session_state and (pace_version == PACE_UNKNOWN or stored(RESULT_PACE) != pace_version):
        clear_result()
        notes.cancelled = True
        notes.by_profile = True


def stale_reason(values: F.FieldValues, pace_version=None) -> str | None:
    """SS-5: TX-APP-STALE, or None when the result is current. Its reason is TX-ING-STALE-PROFILE
    when the summary's `pace_version` is not the one stored with the result (CR-P6, DD-ING-12 (4)),
    or TX-ING-STALE-UNREADABLE when the summary could not be read (`PACE_UNKNOWN`, CL-ING-10), then
    TX-APP-STALE-FIELDS with the changed fields."""
    before = stored(SUBMITTED)
    if before is None or PENDING in st.session_state:
        return None
    reasons = []
    if pace_version == PACE_UNKNOWN:
        reasons.append(T.TX_ING_STALE_UNREADABLE)
    elif stored(RESULT_PACE) != pace_version:
        reasons.append(T.TX_ING_STALE_PROFILE)
    if before != values:
        names = F.changed_fields(before, values)
        reasons.append(T.TX_APP_STALE_FIELDS.format(fields=T.TX_APP_STALE_SEPARATOR.join(names)))
    if not reasons:
        return None
    return T.TX_APP_STALE.format(reason="".join(reasons))


# ================================================================ SS-8

def form_messages(outcome) -> tuple[str, ...]:
    """SS-8: the texts under the trip description field of an outcome that is not a plan."""
    if isinstance(outcome, run.PlannerUnavailable):
        return (outcome.message,)
    if isinstance(outcome, (run.RefuelUnsupported, run.BreakBlocked)):
        return tuple(outcome.messages)
    return ()


def not_ready_text(outcome: NotReady) -> str:
    names = [T.TX_APP_MISSING[code] for code in outcome.items]
    return T.TX_APP_NOT_READY.format(items=T.TX_APP_MISSING_SEPARATOR.join(names))
