"""The Trip Planner inputs (SPEC-APP v1 FI-1 to FI-7; APP-2).

- `init_defaults(backend, demo, demo_date)`: the first values of the fields (the date is today in
  +08:00 from `backend.now()`, R-39-APP2-1; the times, the start fuel and the trip type are empty;
  Snapshot Mode is off on v1's product entry). Snapshot Mode is fixed on (FI-7) in the demo entry and,
  SPEC-CONF DD-CONF-9, whenever the backend's `live_routing` is False (`snapshot_fixed`). In the demo
  entry the path is the case's label (FI-6) and the date is fixed to the case's date (CL-APP-9).
- `render_fields(backend, demo)`: the fields in the order of UI_CR01_DELTA section 4, each with a
  fixed `key`, and an empty slot at the top of the form and under each field for the errors (FI-5);
  returns the slots and whether 「規劃」 was pressed.
- `current_values()`: a `FieldValues` snapshot of the fields (SS-5); its `repr` shows nothing of
  the trip description. Its `gpx` is the SHA-256 of the path field's text (empty for an empty
  field), so that a result's stored field values (`session.SUBMITTED`) hold no path or file name
  (DD-CONF-8) while a changed path still makes the result stale; `gpx_text()` is the text itself,
  read from the field when a plan starts.
- `compose(values, extras)`: FI-2 and FI-4, a `PlanForm` or the app-level field errors (no
  `PlanForm` is made then).
- `form_errors(errors, deadline_label)`: FI-5, the FM-2 codes of `FormBlocked` as (field, text);
  only fixed texts, never a part of the trip description.

The target route GPX path (FI-6) is never opened here. SPEC-CONF DD-CONF-8: the formal entry's field
can be typed in, and `session.plan` hands its text to the backend's `read_target_gpx` (the backend
reads the file; `app/` reads none, DD-APP-5); the demo entry shows the label of its case in a disabled
field. R-42-CONF-1 (CL-APP-18): the formal entry's start fuel field has no `min_value`/`max_value`
(the browser would otherwise keep showing a value it refused while the plan used the previous one)
and shows the value as it is (`FUEL_FORMAT_FORMAL`, never rounded to one decimal), so FI-2 checks the
very value the field shows; the demo entry's field is unchanged. In memory only: no file, no log, no
environment variable.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, fields
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

import streamlit as st

from moto_copilot.plan.tables import DEADLINE_LABELS, TRIP_TYPE_LABELS
from moto_copilot.planner.form import PlanForm

from . import texts as T

PLUS8 = timezone(timedelta(hours=8))

# FI-1: the fixed keys of the fields (their values are kept by the widgets themselves).
K_TEXT = "mtc-field-free-text"
K_DATE = "mtc-field-plan-date"
K_EARLIEST = "mtc-field-earliest"
K_DEADLINE = "mtc-field-deadline"
K_FUEL = "mtc-field-fuel"
K_TRIP = "mtc-field-trip-type"
K_GPX = "mtc-field-gpx-path"
K_SNAPSHOT = "mtc-field-snapshot"
K_PLAN = "mtc-button-plan"

FUEL_FORMAT_FORMAL = "%g"     # R-42-CONF-1: the value as it is (sprintf-js `%g` without a precision)

TRIP_CODES = ("one_way", "round_trip")
TRIP_OPTIONS = tuple(TRIP_TYPE_LABELS[code] for code in TRIP_CODES)   # 「單向」「來回」 (S)

# FI-5: the field of each FM-2 code (the summary at the top lists them all again).
FIELD_OF_CODE = {
    "start_fuel_missing": "fuel",
    "start_fuel_out_of_range": "fuel",
    "no_route_input": "free_text",
    "free_text_too_long": "free_text",
    "free_text_blocked": "free_text",
    "free_text_has_file_name": "free_text",
    "target_gpx_ref_invalid": "gpx",
    "turnaround_without_gpx": "gpx",
    "turnaround_invalid": "gpx",
    "departure_not_on_plan_date": "earliest",
    "deadline_not_after_departure": "deadline",
    "window_over_24h": "deadline",
    "naive_datetime": "earliest",
}
SLOT_FIELDS = ("free_text", "plan_date", "earliest", "deadline", "fuel", "gpx")


@dataclass(frozen=True, slots=True, repr=False)
class FieldValues:
    """SS-5: the values of the fields at one moment (the trip type as its code)."""

    free_text: str
    plan_date: date | None
    earliest: time | None
    deadline: time | None
    fuel: float | int | None
    trip_type: str | None
    gpx: str
    snapshot: bool

    def __repr__(self) -> str:      # nothing of the trip description or of the path
        return "FieldValues()"


@dataclass(frozen=True, slots=True)
class FieldError:
    """An error shown at the top of the form and next to its field (FI-5): fixed texts only."""

    field: str
    text: str


@dataclass(slots=True)
class FormSlots:
    """The empty places of the form that are filled after planning (FI-3, FI-5, SS-8)."""

    summary: object
    by_field: dict
    deadline_note: object
    plan_clicked: bool


def trip_code(label) -> str | None:
    """The trip type code of the radio's label; None when nothing is chosen."""
    if label is None:
        return None
    for code in TRIP_CODES:
        if TRIP_TYPE_LABELS[code] == label:
            return code
    raise ValueError("the trip type field has a value that is not one of its options")


def trip_label(code: str | None) -> str | None:
    return None if code is None else TRIP_TYPE_LABELS[code]


def deadline_label(code: str | None) -> str:
    """FI-3: the deadline's name for the trip type; 「期限」 when none is chosen."""
    return T.TX_DEADLINE_UNSET_LABEL if code is None else DEADLINE_LABELS[code]


# ================================================================ the values

def snapshot_fixed(backend, demo) -> bool:
    """FI-7 with DD-CONF-9: Snapshot Mode is fixed on in the demo entry and when the backend makes no
    new route request (`live_routing` is False). A backend without `live_routing` (v1) keeps FI-1."""
    return demo is not None or getattr(backend, "live_routing", None) is False


def init_defaults(backend, demo, demo_date=None) -> None:
    """FI-1, FI-7: the first values of the fields (only those not set yet). A fixed Snapshot Mode
    switch is set on again at every run; in the demo entry so are the path field and the date
    (CL-APP-9: `demo_date`, the current case's date)."""
    ss = st.session_state
    fixed = snapshot_fixed(backend, demo)
    defaults = {
        K_TEXT: "",
        K_EARLIEST: None,
        K_DEADLINE: None,
        K_FUEL: None,
        K_TRIP: None,
        K_GPX: "",
        K_SNAPSHOT: fixed,
    }
    for key, value in defaults.items():
        if key not in ss:
            ss[key] = value
    if K_DATE not in ss:
        ss[K_DATE] = backend.now().astimezone(PLUS8).date()
    if fixed:
        ss[K_SNAPSHOT] = True                                   # FI-7, DD-CONF-9: fixed on
    if demo is not None:
        ss[K_GPX] = backend.form_extras().target_gpx_label or ""   # FI-6: the case's label
        ss[K_DATE] = demo_date                                   # CL-APP-9: the case's date


def gpx_text() -> str:
    """The text of the path field (FI-6), for `read_target_gpx` only; it is not stored."""
    return st.session_state.get(K_GPX) or ""


def _gpx_digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest() if text else ""


def current_values() -> FieldValues:
    ss = st.session_state
    return FieldValues(free_text=ss.get(K_TEXT) or "", plan_date=ss.get(K_DATE),
                       earliest=ss.get(K_EARLIEST), deadline=ss.get(K_DEADLINE),
                       fuel=ss.get(K_FUEL), trip_type=trip_code(ss.get(K_TRIP)),
                       gpx=_gpx_digest(gpx_text()), snapshot=bool(ss.get(K_SNAPSHOT)))


def changed_fields(before: FieldValues, now: FieldValues) -> tuple[str, ...]:
    """SS-5: the names of the fields whose values differ, in the order of the form."""
    names = []
    for item in fields(FieldValues):
        name = item.name
        if getattr(before, name) == getattr(now, name):
            continue
        if name == "deadline":
            names.append(deadline_label(now.trip_type))
        else:
            names.append(T.STALE_FIELD_NAMES[name])
    return tuple(names)


# ================================================================ FI-2, FI-4

def fuel_is_valid(value) -> bool:
    """FI-2 (R-37-APP-1): None (left to `check_form`), or a finite number in 0 to 100 with at most
    one decimal place as `Decimal(str(value))`. The value itself is not rounded or changed."""
    if value is None:
        return True
    if type(value) not in (int, float):
        return False
    if type(value) is float and not math.isfinite(value):
        return False
    if not 0 <= value <= 100:
        return False
    exponent = Decimal(str(value)).as_tuple().exponent    # a finite int or float: always a number
    return type(exponent) is int and exponent >= -1


def app_errors(values: FieldValues) -> tuple[FieldError, ...]:
    """FI-2, FI-4: the errors found before a `PlanForm` is made."""
    found = []
    if values.plan_date is None:
        found.append(FieldError("plan_date", T.TX_APP_FE_DATE))
    if values.earliest is None:
        found.append(FieldError("earliest", T.TX_APP_FE_DEPARTURE))
    if values.deadline is None:
        found.append(FieldError("deadline", T.TX_APP_FE_DEADLINE.format(
            deadline_label=deadline_label(values.trip_type))))
    if not fuel_is_valid(values.fuel):
        found.append(FieldError("fuel", T.TX_APP_FE_FUEL_PRECISION))
    return tuple(found)


def compose(values: FieldValues, extras) -> PlanForm:
    """FI-4: the `PlanForm` of the fields (call only when `app_errors` found nothing)."""
    def at(clock: time) -> datetime:
        return datetime.combine(values.plan_date, clock, tzinfo=PLUS8)

    return PlanForm(plan_date=values.plan_date, earliest_departure=at(values.earliest),
                    latest_arrival=at(values.deadline), start_fuel_pct=values.fuel,
                    trip_type=values.trip_type,
                    free_text=values.free_text if values.free_text != "" else None,
                    target_gpx_ref=extras.target_gpx_ref, target_gpx_turnaround_km=None,
                    data_mode="snapshot" if values.snapshot else "live")


def form_errors(errors, deadline_name: str) -> tuple[FieldError, ...]:
    """FI-5: `FormBlocked.errors` as fixed texts: `message` when the error has one (U-2, the file
    name text), otherwise the TX-APP-FE text of its code."""
    found = []
    for error in errors:
        code = error.code
        if error.message is not None:
            text = error.message
        elif code == "free_text_too_long":
            text = T.TX_APP_FE[code].format(n=T.FREE_TEXT_LIMIT)
        elif code == "deadline_not_after_departure":
            text = T.TX_APP_FE[code].format(deadline_label=deadline_name)
        else:
            text = T.TX_APP_FE[code]
        found.append(FieldError(FIELD_OF_CODE[code], text))
    return tuple(found)


# ================================================================ FI-1, FI-3, FI-6, FI-7: the fields

def render_vocabulary(names) -> None:
    """PF-6: the names of the vocabulary (names only), or TX-APP-VOCAB-NOT-SET."""
    with st.expander(T.TX_VOCABULARY_TITLE):
        if names is None:
            st.info(T.TX_APP_VOCAB_NOT_SET)
        else:
            st.table([{T.LABEL_VOCAB_COLUMN: str(name)} for name in names], hide_index=True)


def render_fields(backend, demo) -> FormSlots:
    """FI-1 to FI-7 (see the module text). Returns the slots to fill and whether 「規劃」 was pressed."""
    ss = st.session_state
    slots: dict = {}
    summary = st.empty()
    st.text_area(T.LABEL_TEXT, key=K_TEXT)
    st.caption(T.TX_U3)
    if demo is not None:
        st.caption(T.TX_APP_DEMO_SCRIPT)
    slots["free_text"] = st.container()
    render_vocabulary(backend.vocabulary_names())
    st.date_input(T.LABEL_DATE, key=K_DATE, disabled=demo is not None)
    if demo is not None:
        st.caption(T.TX_APP_DEMO_DATE)                          # CL-APP-9
    slots["plan_date"] = st.empty()
    st.time_input(T.LABEL_EARLIEST, value=None, key=K_EARLIEST)
    slots["earliest"] = st.empty()
    code = trip_code(ss.get(K_TRIP))
    st.time_input(deadline_label(code), value=None, key=K_DEADLINE)
    if code is None:
        st.caption(T.TX_DEADLINE_UNSET_NOTE)
    deadline_note = st.empty()
    slots["deadline"] = st.empty()
    if demo is not None:
        st.number_input(T.LABEL_FUEL, min_value=0.0, max_value=100.0, step=0.1, format="%.1f",
                        value=None, key=K_FUEL)
    else:                                                       # R-42-CONF-1
        st.number_input(T.LABEL_FUEL, step=0.1, format=FUEL_FORMAT_FORMAL, value=None, key=K_FUEL)
    slots["fuel"] = st.empty()
    st.radio(T.LABEL_TRIP_TYPE, TRIP_OPTIONS, index=None, horizontal=True, key=K_TRIP)
    st.text_input(T.LABEL_GPX, key=K_GPX, disabled=demo is not None)
    if demo is not None:
        st.caption(T.TX_APP_DEMO_GPX)
    slots["gpx"] = st.empty()
    fixed = snapshot_fixed(backend, demo)
    st.toggle(T.LABEL_SNAPSHOT_FIELD, key=K_SNAPSHOT, disabled=fixed)
    if demo is not None:
        st.caption(T.TX_APP_DEMO_SNAPSHOT)
    elif fixed:
        st.caption(T.TX_CONF_SNAPSHOT_ONLY)                     # DD-CONF-9
    clicked = st.button(T.LABEL_PLAN_BUTTON, type="primary", key=K_PLAN)
    return FormSlots(summary=summary, by_field=slots, deadline_note=deadline_note,
                     plan_clicked=bool(clicked))


def show_errors(form_slots: FormSlots, errors: tuple[FieldError, ...]) -> None:
    """FI-5: the summary at the top of the form and each error next to its field."""
    if not errors:
        return
    lines = [T.TX_APP_FIELD_SUMMARY] + ["- " + e.text for e in errors]
    form_slots.summary.error("\n".join(lines))
    by_field: dict[str, list[str]] = {}
    for error in errors:
        by_field.setdefault(error.field, []).append(error.text)
    for name, found in by_field.items():
        if name == "free_text":
            with form_slots.by_field[name]:
                for text in found:
                    st.error(text)
        else:
            form_slots.by_field[name].error("\n\n".join(found))
