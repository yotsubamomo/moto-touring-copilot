"""Display formats of Plan Schema v0.2 (SPEC-CON v1, DF-1 to DF-7; OQ-6).

These are the only formats of the fixed templates (SPEC-PLN) and the formats that rule 5 compares
against (SPEC-VAL). Rounding is half up on `Decimal(str(value))`. A value that is not a finite
number, a `bool`, or a value of the wrong type is an error. Error messages name the format and
the rule, never the value (DD-CON-2).
"""
from __future__ import annotations

import math
import re
from datetime import date, datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from fractions import Fraction

# SC-1 (SPEC-CON 4.6): a datetime is written with the +08:00 offset; a date is YYYY-MM-DD.
DATETIME_PATTERN = (
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00$(?!\n)"
)
DATE_PATTERN = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$(?!\n)"

TAIPEI = timezone(timedelta(hours=8))

_ONE = Decimal("1")
_TENTH = Decimal("0.1")
_THOUSAND = Decimal(1000)


def _number(value, name: str) -> int | float:
    """A finite int or float; `bool` and every other type are errors."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name}: the value must be an int or a float")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name}: the value must be finite")
    return value


def _half_up(value: Decimal, quantum: Decimal, name: str) -> str:
    try:
        return str(value.quantize(quantum, rounding=ROUND_HALF_UP))
    except InvalidOperation:
        raise ValueError(f"{name}: the value is out of range") from None


def fmt_time(value: datetime | str) -> str:
    """DF-1: a timezone-aware datetime, or a string that matches SC-1, as HH:MM in +08:00.

    24-hour clock, two digits each; seconds and below are dropped (not rounded). A datetime
    without a timezone, a string with another offset, or a date that does not exist is an error."""
    if isinstance(value, str):
        if re.match(DATETIME_PATTERN, value) is None:
            raise ValueError("fmt_time: the string does not match SC-1")
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            raise ValueError("fmt_time: the string is not a real date and time") from None
    elif not isinstance(value, datetime):
        raise TypeError("fmt_time: the value must be a datetime or an SC-1 string")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("fmt_time: the datetime has no timezone")
    return value.astimezone(TAIPEI).strftime("%H:%M")


def fmt_minutes(seconds: int | float) -> str:
    """DF-2: floor(seconds / 60) as a decimal integer string. Negative seconds are an error."""
    seconds = _number(seconds, "fmt_minutes")
    if seconds < 0:
        raise ValueError("fmt_minutes: the seconds must not be negative")
    return str(math.floor(Fraction(seconds) / 60))


def fmt_pct(value: int | float) -> str:
    """DF-3: half up to an integer."""
    value = _number(value, "fmt_pct")
    return _half_up(Decimal(str(value)), _ONE, "fmt_pct")


def fmt_pct1(value: int | float) -> str:
    """DF-4: half up to one decimal place; the decimal place is always written."""
    value = _number(value, "fmt_pct1")
    return _half_up(Decimal(str(value)), _TENTH, "fmt_pct1")


def fmt_km(meters: int | float) -> str:
    """DF-5: meters / 1000, half up to one decimal place."""
    meters = _number(meters, "fmt_km")
    return _half_up(Decimal(str(meters)) / _THOUSAND, _TENTH, "fmt_km")


def fmt_liters(value: int | float) -> str:
    """DF-6: half up to one decimal place."""
    value = _number(value, "fmt_liters")
    return _half_up(Decimal(str(value)), _TENTH, "fmt_liters")


def fmt_date(value: date | str) -> str:
    """DF-7: YYYY-MM-DD. The value is a `date` or a string that matches SC-1's date pattern and is a
    real date. A `datetime` is an error: which day it is depends on a timezone DF-7 does not state."""
    if isinstance(value, str):
        if re.match(DATE_PATTERN, value) is None:
            raise ValueError("fmt_date: the string does not match SC-1")
        try:
            value = date.fromisoformat(value)
        except ValueError:
            raise ValueError("fmt_date: the string is not a real date") from None
    elif isinstance(value, datetime) or not isinstance(value, date):
        raise TypeError("fmt_date: the value must be a date or an SC-1 date string")
    return value.isoformat()
