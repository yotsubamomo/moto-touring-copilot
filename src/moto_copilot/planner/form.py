"""The planning form and its check (SPEC-PLN FM-1, FM-2; CL-PLN-1).

`check_form` is the first step of a planning run (RN-2): it runs before any plan request is built
and before the language model is called, and it needs no Planner. It returns every error at once,
in the order of `FORM_ERROR_CODES`, each code at most once. Only the two input-protection codes
carry a text (`planner.guard.GUARD_MESSAGES`); the interface text of the other codes belongs to
G-APP.

The start fuel is required (DESIGN 4.2): `start_fuel_pct` has no default, and `None` is the error
`start_fuel_missing`. Nothing here replaces a missing value with a full tank.

The trip description is checked by `planner.guard` (GD-1 to GD-5), which states the limit of that
check: it blocks only the common ways of writing an address, coordinates, a file name or a path,
and does not make a trip description free of private locations (SPEC-001 7.12 item 5).
`FormCheck` keeps only codes and fixed texts, never the trip description; `PlanForm` leaves the
trip description out of its `repr`.

This module works in memory only: it opens no file, writes no log and reads no environment variable
(DD-PLN-4). Errors name the field, never its value, and carry no chained exception (DD-CON-2).
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

from . import guard

__all__ = [
    "DATA_MODES",
    "FORM_ERROR_CODES",
    "FREE_TEXT_MAX_CHARS",
    "TRIP_TYPES",
    "FormCheck",
    "FormError",
    "PlanForm",
    "check_form",
]

TZ_PLUS_8 = timezone(timedelta(hours=8))

TRIP_TYPES = (None, "one_way", "round_trip")
DATA_MODES = ("live", "snapshot")

FREE_TEXT_MAX_CHARS = 1000
"""`free_text_too_long` above this many characters (`len` of the text as written). An MVP setting
for cost control; it has not been tested against real use (FM-2)."""

MAX_WINDOW = timedelta(hours=24)
"""`window_over_24h` when `latest_arrival - earliest_departure` is more than this (FM-2)."""

FORM_ERROR_CODES = (
    "start_fuel_missing",
    "start_fuel_out_of_range",
    "no_route_input",
    "free_text_too_long",
    guard.FREE_TEXT_BLOCKED,
    guard.FREE_TEXT_HAS_FILE_NAME,
    "target_gpx_ref_invalid",
    "turnaround_without_gpx",
    "turnaround_invalid",
    "departure_not_on_plan_date",
    "deadline_not_after_departure",
    "window_over_24h",
    "naive_datetime",
)
"""FM-2 and GD-5, in the order `check_form` reports them."""

_GPX_REF = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True, slots=True)
class FormError:
    """One error of the form: an FM-2 code and its fixed text (only the guard codes have one)."""

    code: str
    message: str | None


@dataclass(frozen=True, slots=True)
class FormCheck:
    """The result of `check_form`: every error, in the order of `FORM_ERROR_CODES`. It holds no
    part of the form."""

    errors: tuple[FormError, ...]

    @property
    def ok(self) -> bool:
        """No error: planning may start."""
        return not self.errors

    @property
    def codes(self) -> tuple[str, ...]:
        return tuple(e.code for e in self.errors)


def _is_number(value) -> bool:
    return type(value) in (int, float)  # not bool, not a subclass


def _offset(value: datetime, name: str):
    """The UTC offset of a `datetime`, or None when it is naive. A tzinfo that fails is an error."""
    failed = False
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 - any failure of a tzinfo is reported the same fixed way
        failed = True
    if failed or (offset is not None and type(offset) is not timedelta):
        raise ValueError(f"PlanForm.{name} has a time zone that cannot be read")
    return offset


def _to_plus_8(value: datetime, name: str) -> datetime:
    """An aware `datetime` in +08:00; a naive one unchanged (FM-2 reports it)."""
    if _offset(value, name) is None:
        return value
    failed = False
    try:
        converted = value.astimezone(TZ_PLUS_8)
    except Exception:  # noqa: BLE001 - overflow near the ends of the range, or a failing tzinfo
        failed = True
    if failed:
        raise ValueError(f"PlanForm.{name} cannot be expressed in +08:00")
    return converted


def _check_types(form: PlanForm) -> None:
    """FM-1: the Python types and the two closed value sets. Raises TypeError or ValueError with a
    fixed message that names the field and not the value."""
    if type(form.plan_date) is not date:
        raise TypeError("PlanForm.plan_date must be a datetime.date (not a datetime)")
    for name in ("earliest_departure", "latest_arrival"):
        if type(getattr(form, name)) is not datetime:
            raise TypeError(f"PlanForm.{name} must be a datetime.datetime")
    if form.start_fuel_pct is not None and not _is_number(form.start_fuel_pct):
        raise TypeError("PlanForm.start_fuel_pct must be an int, a float or None")
    if form.trip_type is not None and type(form.trip_type) is not str:
        raise TypeError("PlanForm.trip_type must be a str or None")
    if form.trip_type not in TRIP_TYPES:
        raise ValueError("PlanForm.trip_type must be None, one_way or round_trip")
    if form.free_text is not None and type(form.free_text) is not str:
        raise TypeError("PlanForm.free_text must be a str or None")
    if form.target_gpx_ref is not None and type(form.target_gpx_ref) is not str:
        raise TypeError("PlanForm.target_gpx_ref must be a str or None")
    if form.target_gpx_turnaround_km is not None and not _is_number(form.target_gpx_turnaround_km):
        raise TypeError("PlanForm.target_gpx_turnaround_km must be an int, a float or None")
    if type(form.data_mode) is not str:
        raise TypeError("PlanForm.data_mode must be a str")
    if form.data_mode not in DATA_MODES:
        raise ValueError("PlanForm.data_mode must be live or snapshot")


@dataclass(frozen=True, slots=True, kw_only=True)
class PlanForm:
    """FM-1. Every field is required; there are no defaults (in particular no start fuel).

    The two datetimes are converted to +08:00 when they are aware; naive ones are kept so that
    `check_form` can report `naive_datetime`. `float` fields accept `int` too (not `bool`). The
    values are checked by `check_form`, not here; only the types are checked here.
    """

    plan_date: date
    earliest_departure: datetime
    latest_arrival: datetime
    start_fuel_pct: float | None
    trip_type: str | None
    free_text: str | None = field(repr=False)
    target_gpx_ref: str | None
    target_gpx_turnaround_km: float | None
    data_mode: str

    def __post_init__(self) -> None:
        _check_types(self)
        for name in ("earliest_departure", "latest_arrival"):
            object.__setattr__(self, name, _to_plus_8(getattr(self, name), name))


def _start_fuel_errors(pct) -> list[str]:
    if pct is None:
        return ["start_fuel_missing"]
    # NaN and the infinities fail the comparison; an int of any size compares exactly (no float).
    return [] if 0 <= pct <= 100 else ["start_fuel_out_of_range"]


def _free_text_errors(text: str | None, has_gpx_ref: bool) -> list[str]:
    errors = []
    blank = text is None or not unicodedata.normalize("NFKC", text).strip()
    if blank and not has_gpx_ref:
        errors.append("no_route_input")
    if text is not None:
        if len(text) > FREE_TEXT_MAX_CHARS:
            errors.append("free_text_too_long")
        errors += guard.check_free_text(text)
    return errors


def _gpx_errors(ref: str | None, turnaround_km) -> list[str]:
    errors = []
    if ref is not None and _GPX_REF.fullmatch(ref) is None:
        errors.append("target_gpx_ref_invalid")
    if turnaround_km is not None:
        if ref is None:
            errors.append("turnaround_without_gpx")
        # An int is finite (and math.isfinite(10**400) would raise OverflowError).
        finite = type(turnaround_km) is int or math.isfinite(turnaround_km)
        if not finite or turnaround_km <= 0:
            errors.append("turnaround_invalid")
    return errors


def _time_errors(plan_date: date, earliest: datetime, latest: datetime) -> list[str]:
    earliest = _to_plus_8(earliest, "earliest_departure")
    latest = _to_plus_8(latest, "latest_arrival")
    earliest_aware = _offset(earliest, "earliest_departure") is not None
    latest_aware = _offset(latest, "latest_arrival") is not None
    errors = []
    if earliest_aware and earliest.date() != plan_date:
        errors.append("departure_not_on_plan_date")
    if earliest_aware and latest_aware:
        if latest <= earliest:
            errors.append("deadline_not_after_departure")
        if latest - earliest > MAX_WINDOW:
            errors.append("window_over_24h")
    if not (earliest_aware and latest_aware):
        errors.append("naive_datetime")
    return errors


def check_form(form: PlanForm) -> FormCheck:
    """FM-2 with GD-1 to GD-5: every error of the form, in the order of `FORM_ERROR_CODES`.

    Needs no Planner and calls nothing outside this package and `moto_copilot.plan`. The result
    holds only codes and fixed texts; the trip description is not kept (GD-4). A `PlanForm` whose
    types are wrong (for example after `object.__setattr__`) raises TypeError or ValueError with a
    fixed message; anything that is not a `PlanForm` raises TypeError.
    """
    if type(form) is not PlanForm:
        raise TypeError("check_form takes a PlanForm")
    _check_types(form)
    found = (_start_fuel_errors(form.start_fuel_pct)
             + _free_text_errors(form.free_text, form.target_gpx_ref is not None)
             + _gpx_errors(form.target_gpx_ref, form.target_gpx_turnaround_km)
             + _time_errors(form.plan_date, form.earliest_departure, form.latest_arrival))
    codes = set(found)
    return FormCheck(tuple(FormError(code, guard.GUARD_MESSAGES.get(code))
                           for code in FORM_ERROR_CODES if code in codes))
