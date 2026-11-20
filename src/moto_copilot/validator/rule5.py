"""Rule 5, traceability of the displayed text (SPEC-VAL v1 R5-1 to R5-6; SPEC-001 4.10, 5.2, 7.7).

`check_traceability(text, *, candidate, route_summary, mask_names)` checks one text against the
recommended candidate and the route summary and returns `Rule5Check(result, untraceable)`;
`rule5_result(check)` is rule 5's RuleResult; `rule5_attempt(attempt, text_origin, check,
checked_at)` is the Rule5Attempt of `rule5_log`.

The steps, in order:

1. **Values (R5-1).** The only sources are the candidate and the route summary. Times are the DF-1
   form of the candidate's `departure_time`, `eta_typ_end`, `eta_safe_end`, `time_limit` and the
   non-null `arrival_typ`, `arrival_safe` of `fuel_plan.checkpoints`; minutes are DF-2 of
   `time_margin_s` when it is not null and not negative; percentages are DF-3 of
   `ridden_share_pct` and both DF-3 and DF-4 of `leg_length_diff_pct`, every `fuel_on_arrival_pct`
   and `fuel_plan.reserve_pct`; kilometres are DF-5 of `distance_m`; litres are DF-6 of every
   `fuel_on_arrival_l`, `reserve_l`, `tank_capacity_l` and `consumption_l_per_100km`. Null gives no
   value.
2. **Normalising and masking (R5-2).** The text and every name are NFKC-normalised (full-width
   digits and colons become ASCII). Every non-empty name of `route_summary.road_names` and of
   `mask_names`, longest first, is replaced where it occurs word for word by U+FFFC.
3. **Road writings (R5-4)**, patterns P1 to P6 in order. A writing found, with white space removed
   and 臺 written 台, must be a substring of one road name normalised the same way.
4. **Values in the text (R5-3)**, groups (a) to (g) in order: dates, hours, 點 and Chinese numerals
   with a unit are never traceable; metres, seconds and days are traceable only as the 5.4 settings
   (200, 100, 50; 3, 180; 30); times (padded to HH:MM), percentages, minutes, kilometres and litres
   must be in their value set or, where R5-3 names them, be a 5.4 setting. The comparison is string
   equality, so `12` and `12.0` differ. A number without a unit (a rule number, a sequence number)
   is not extracted.

Every fragment compared in steps 3 and 4, traceable or not, is replaced by U+FFFC before the next
pattern runs, so nothing is counted twice: a road writing found by P2 is not found again by P6, and
the number of a road writing is not read again as a value (the same effect as masking the road
name). The result is PASS (`R5_TRACEABLE`) when no fragment is untraceable, otherwise FAIL
(`R5_UNTRACEABLE`, R5-5). `untraceable` holds the untraceable fragments in the order they appear
in the text, each as it stands in the normalised text (so a full-width time is recorded with ASCII
digits). It goes only into `rule5_log`; it is never displayed. Rule 5's RuleResult has no
evidence IDs.

**This is pattern matching (R5-6).** It can stop only the values and road writings in the forms
listed above. It does not claim to find every error in an explanation: a value written in another
form (for example with a character between the number and its unit that is neither a digit nor
white space, or with digits of another script) is not extracted.

Malformed input raises TypeError or ValueError with fixed text that contains no value (DD-VAL-3);
a text, a candidate or a route summary that cannot be checked is never PASS. The fields read are
checked: times are real SC-1 strings, integers are `int` (not `bool`), numbers are finite `int` or
`float` (not `bool`), lists are lists or tuples of `str`. The RuleResult goes through
`make_rule_result` (RR-1, DD-VAL-4). Pure functions: no file, no network, no log; the inputs are
not changed. The standard library, `moto_copilot.plan` and this package only (DD-VAL-2).
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import NamedTuple

from ..plan import (
    DATETIME_PATTERN,
    fmt_km,
    fmt_liters,
    fmt_minutes,
    fmt_pct,
    fmt_pct1,
    fmt_time,
)
from ..plan.display import TAIPEI
from ..plan.schema import TEXT_ORIGINS
from ..plan.texts import TX_REASON
from .results import FAIL, PASS, make_rule_result

MASK = "￼"  # U+FFFC OBJECT REPLACEMENT CHARACTER (R5-2, R5-3)

_CJK = "[一-鿿]"  # 一 to 鿿

# R5-4: P1 to P6, in order.
ROAD_PATTERNS = tuple(re.compile(p) for p in (
    r"國道\s*[0-9]+\s*號",
    r"[台臺]\s*[0-9]+\s*[甲乙丙丁]?\s*線",
    r"縣道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?",
    r"市道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?",
    r"鄉道(\s*" + _CJK + r"?\s*[0-9]+\s*線?)?",
    _CJK + r"[0-9]+\s*[甲乙丙丁]?\s*線",
))

# R5-3 (a): never traceable. Dates (three forms), hours, 點, Chinese numerals with a unit.
NEVER_TRACEABLE = tuple(re.compile(p) for p in (
    r"[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}",
    r"[0-9]{1,2}\s*月\s*[0-9]{1,2}\s*日",
    r"[0-9]{1,2}/[0-9]{1,2}",
    r"[0-9]+(\.[0-9]+)?\s*個?小時",
    r"[0-9]+\s*點",
    r"[〇零一二兩三四五六七八九十百千]+\s*(分鐘|公里|公升|小時|點|%)",
))

# R5-3 (b): traceable only as a 5.4 setting. Group 1 is the number as written.
SETTINGS_ONLY = (
    (re.compile(r"([0-9]+(\.[0-9]+)?)\s*(公尺|米)"), frozenset({"200", "100", "50"})),
    (re.compile(r"([0-9]+)\s*秒"), frozenset({"3", "180"})),
    (re.compile(r"([0-9]+)\s*天"), frozenset({"30"})),
)

# R5-3 (c): a time; the hour is padded to two digits.
TIME_PATTERN = re.compile(r"(?<![0-9])([0-9]{1,2}):([0-9]{2})(?![0-9])")

# R5-3 (d) to (g): (value-set name, pattern, 5.4 settings that are also traceable).
UNIT_PATTERNS = (
    ("percent", re.compile(r"([0-9]+(\.[0-9]+)?)\s*%"), frozenset({"70", "90", "2", "20"})),
    ("minutes", re.compile(r"([0-9]+(\.[0-9]+)?)\s*分鐘"), frozenset({"15", "90"})),
    ("km", re.compile(r"([0-9]+(\.[0-9]+)?)\s*(公里|km|KM|Km)"), frozenset({"1"})),
    ("liters", re.compile(r"([0-9]+(\.[0-9]+)?)\s*(公升|L)(?![A-Za-z])"), frozenset()),
)

_WHITE_SPACE = re.compile(r"\s+")


class Rule5Check(NamedTuple):
    """The result of `check_traceability`: `result` is PASS or FAIL; `untraceable` holds the
    untraceable fragments in the order they appear (empty exactly when `result` is PASS)."""

    result: str
    untraceable: tuple[str, ...]


# ------------------------------------------------------------------ input checks (fixed messages)


def _sc1(value) -> bool:
    """An SC-1 string of a real date and time."""
    if not isinstance(value, str) or re.match(DATETIME_PATTERN, value) is None:
        return False
    try:
        datetime.fromisoformat(value[:19] + "+08:00")
    except ValueError:
        return False
    return True


def _written(fmt, value, name: str) -> str:
    """`fmt(value)` for a value already checked; a value the format cannot write (too large, or a
    date at the edge of the calendar) is an error raised outside the handler, so no exception
    chain is kept."""
    try:
        text = fmt(value)
    except (ArithmeticError, ValueError, TypeError):
        text = None
    if text is None:
        raise ValueError(f"{name} cannot be written in its display format")
    return text


def _field(mapping: Mapping, key: str, name: str):
    if key not in mapping:
        raise ValueError(f"{name} has no field {key}")
    return mapping[key]


def _mapping(value, name: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping")
    return value


def _sequence(value, name: str) -> Sequence:
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise TypeError(f"{name} must be a list or tuple")
    return value


def _strings(value, name: str) -> tuple[str, ...]:
    items = _sequence(value, name)
    for item in items:
        if not isinstance(item, str):
            raise TypeError(f"{name} must hold str only")
    return tuple(items)


def _time(mapping: Mapping, key: str, name: str, *, nullable: bool) -> str | None:
    value = _field(mapping, key, name)
    if value is None:
        if nullable:
            return None
        raise ValueError(f"{name} {key} must not be null")
    if not _sc1(value):
        raise ValueError(f"{name} {key} must be an SC-1 date and time")
    return _written(fmt_time, value, f"{name} {key}")


def _number(mapping: Mapping, key: str, name: str):
    """A finite int or float, or None."""
    value = _field(mapping, key, name)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} {key} must be a number or null")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} {key} must be finite")
    return value


def _integer(mapping: Mapping, key: str, name: str, *, nullable: bool):
    value = _field(mapping, key, name)
    if value is None:
        if nullable:
            return None
        raise ValueError(f"{name} {key} must not be null")
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} {key} must be an int")
    return value


# ------------------------------------------------------------------ R5-1: the value sets


def _value_sets(candidate, route_summary) -> dict[str, frozenset[str]]:
    candidate = _mapping(candidate, "candidate")
    route = _mapping(route_summary, "route_summary")
    times: list[str | None] = [
        _time(candidate, "departure_time", "candidate", nullable=False),
        _time(candidate, "eta_typ_end", "candidate", nullable=True),
        _time(candidate, "eta_safe_end", "candidate", nullable=True),
        _time(candidate, "time_limit", "candidate", nullable=False),
    ]
    minutes: list[str] = []
    margin = _integer(candidate, "time_margin_s", "candidate", nullable=True)
    if margin is not None and margin >= 0:
        minutes.append(_written(fmt_minutes, margin, "candidate time_margin_s"))

    percent: list[str] = []
    liters: list[str] = []

    def both_percent_forms(value, name: str) -> None:
        if value is not None:
            percent.append(_written(fmt_pct, value, name))
            percent.append(_written(fmt_pct1, value, name))

    def litres(value, name: str) -> None:
        if value is not None:
            liters.append(_written(fmt_liters, value, name))

    share = _integer(route, "ridden_share_pct", "route_summary", nullable=True)
    if share is not None:
        percent.append(_written(fmt_pct, share, "route_summary ridden_share_pct"))
    both_percent_forms(_number(route, "leg_length_diff_pct", "route_summary"),
                       "route_summary leg_length_diff_pct")
    distance = _integer(route, "distance_m", "route_summary", nullable=False)
    km = [_written(fmt_km, distance, "route_summary distance_m")]

    fuel = _mapping(_field(candidate, "fuel_plan", "candidate"), "candidate fuel_plan")
    both_percent_forms(_number(fuel, "reserve_pct", "fuel_plan"), "fuel_plan reserve_pct")
    for key in ("reserve_l", "tank_capacity_l", "consumption_l_per_100km"):
        litres(_number(fuel, key, "fuel_plan"), f"fuel_plan {key}")
    rows = _sequence(_field(fuel, "checkpoints", "fuel_plan"), "fuel_plan checkpoints")
    for row in rows:
        row = _mapping(row, "fuel checkpoint")
        times.append(_time(row, "arrival_typ", "fuel checkpoint", nullable=True))
        times.append(_time(row, "arrival_safe", "fuel checkpoint", nullable=True))
        both_percent_forms(_number(row, "fuel_on_arrival_pct", "fuel checkpoint"),
                           "fuel checkpoint fuel_on_arrival_pct")
        litres(_number(row, "fuel_on_arrival_l", "fuel checkpoint"),
               "fuel checkpoint fuel_on_arrival_l")
    return {
        "time": frozenset(t for t in times if t is not None),
        "minutes": frozenset(minutes),
        "percent": frozenset(percent),
        "km": frozenset(km),
        "liters": frozenset(liters),
    }


# ------------------------------------------------------------------ R5-2 to R5-5


def _nfkc(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def _road_key(text: str) -> str:
    """R5-4: NFKC, white space removed, 臺 written 台."""
    return _WHITE_SPACE.sub("", _nfkc(text)).replace("臺", "台")


def _scan(work: str, pattern: re.Pattern, traceable, found: list) -> str:
    """Record every match of `pattern` in `work` as (position, fragment, traceable) and return
    `work` with each match replaced by as many U+FFFC as it has characters. No pattern matches
    U+FFFC, so a run of them acts exactly as one, and positions stay those of the masked text."""
    pieces: list[str] = []
    last = 0
    for match in pattern.finditer(work):
        found.append((match.start(), match.group(0), bool(traceable(match))))
        pieces.append(work[last:match.start()])
        pieces.append(MASK * (match.end() - match.start()))
        last = match.end()
    pieces.append(work[last:])
    return "".join(pieces)


def check_traceability(text, *, candidate, route_summary, mask_names) -> Rule5Check:
    """R5-1 to R5-5: check `text` against the recommended `candidate` (SPEC-001 4.5) and the
    `route_summary` (4.12); `mask_names` are the caller's names to mask (SPEC-PLN AS-4: gazetteer
    names and aliases, the departure anchor's name, the route catalogue's checkpoint names).

    Returns `Rule5Check(PASS, ())` when nothing in the text is untraceable, otherwise
    `Rule5Check(FAIL, fragments)` with the untraceable fragments in order of appearance."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    values = _value_sets(candidate, route_summary)
    road_names = _strings(_field(route_summary, "road_names", "route_summary"),
                          "route_summary road_names")
    masks = _strings(mask_names, "mask_names")

    work = _nfkc(text)
    names = [name for name in (_nfkc(n) for n in road_names + masks) if name]
    for name in sorted(names, key=len, reverse=True):  # longest first; ties keep the given order
        work = work.replace(name, MASK)

    found: list[tuple[int, str, bool]] = []
    road_keys = [_road_key(name) for name in road_names if name]
    for pattern in ROAD_PATTERNS:
        work = _scan(work, pattern,
                     lambda m: any(_road_key(m.group(0)) in key for key in road_keys), found)
    for pattern in NEVER_TRACEABLE:
        work = _scan(work, pattern, lambda m: False, found)
    for pattern, settings in SETTINGS_ONLY:
        work = _scan(work, pattern, lambda m, s=settings: m.group(1) in s, found)
    work = _scan(work, TIME_PATTERN,
                 lambda m: f"{m.group(1).zfill(2)}:{m.group(2)}" in values["time"], found)
    for set_name, pattern, settings in UNIT_PATTERNS:
        allowed = values[set_name] | settings
        work = _scan(work, pattern, lambda m, a=allowed: m.group(1) in a, found)

    untraceable = tuple(fragment for _, fragment, ok in sorted(found, key=lambda f: f[0])
                        if not ok)
    return Rule5Check(FAIL if untraceable else PASS, untraceable)


def _checked(check) -> Rule5Check:
    """A Rule5Check that holds together: PASS with no fragment, or FAIL with at least one; every
    fragment a non-empty str."""
    if not isinstance(check, Rule5Check):
        raise TypeError("check must be a Rule5Check")
    result, untraceable = check
    fragments = _strings(untraceable, "check untraceable")
    if any(not fragment for fragment in fragments):
        raise ValueError("check untraceable must not hold an empty str")
    if not isinstance(result, str) or result not in (PASS, FAIL):
        raise ValueError("check result must be PASS or FAIL")
    if (result == PASS) != (not fragments):
        raise ValueError("check result must be PASS exactly when nothing is untraceable")
    return Rule5Check(result, fragments)


def rule5_result(check) -> dict:
    """R5-5: rule 5's RuleResult. PASS is `R5_TRACEABLE`; FAIL is `R5_UNTRACEABLE`, whose reason
    gives the number of untraceable fragments. `evidence_ids` is an empty list."""
    check = _checked(check)
    if check.result == PASS:
        return make_rule_result(5, "R5_TRACEABLE", TX_REASON["R5_TRACEABLE"], [])
    reason = TX_REASON["R5_UNTRACEABLE"].format(k=len(check.untraceable))
    return make_rule_result(5, "R5_UNTRACEABLE", reason, [])


def _checked_at(value) -> str:
    """An SC-1 string of a real date and time as given, or a timezone-aware datetime written in
    +08:00 (ISO 8601, the fraction kept)."""
    if isinstance(value, str):
        if not _sc1(value):
            raise ValueError("checked_at must be an SC-1 date and time")
        return value
    if not isinstance(value, datetime):
        raise TypeError("checked_at must be an SC-1 string or a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("checked_at has no timezone")
    return _written(lambda v: v.astimezone(TAIPEI).isoformat(), value, "checked_at")


def rule5_attempt(attempt, text_origin, check, checked_at) -> dict:
    """SPEC-001 4.10: one Rule5Attempt of `rule5_log`, with the fields `attempt` (1 to 3),
    `text_origin` (`template`, `planner` or `final_output`), `result`, `untraceable_values` (a new
    list, in order of appearance) and `checked_at`, in that order."""
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an int")
    if not 1 <= attempt <= 3:
        raise ValueError("attempt must be 1 to 3")
    if not isinstance(text_origin, str) or text_origin not in TEXT_ORIGINS:
        raise ValueError("text_origin must be template, planner or final_output")
    check = _checked(check)
    return {
        "attempt": attempt,
        "text_origin": text_origin,
        "result": check.result,
        "untraceable_values": list(check.untraceable),
        "checked_at": _checked_at(checked_at),
    }
