"""Rule 5, traceability of the displayed text (SPEC-VAL v1 R5-1 to R5-6 with CL-VAL-2 to CL-VAL-15;
SPEC-001 4.10, 5.2, 7.7; decision-20261121-issue32-qda, sections 3, 8 and 10).

`check_traceability(text, *, candidate, route_summary, mask_names)` checks one text against the
recommended candidate and the route summary and returns `Rule5Check(result, untraceable)`;
`rule5_result(check)` is rule 5's RuleResult; `rule5_attempt(attempt, text_origin, check,
checked_at)` is the Rule5Attempt of `rule5_log`. `is_road_name_usable(name)` and
`is_mask_eligible(name)` are the CL-VAL-15 tests that SPEC-PLN CL-PLN-4 uses to choose S3 or S3r
and a station's name or its checkpoint label.

**Values (R5-1).** The only sources are the candidate and the route summary. Times are the DF-1
form of the candidate's `departure_time`, `eta_typ_end`, `eta_safe_end`, `time_limit` and the
non-null `arrival_typ`, `arrival_safe` of `fuel_plan.checkpoints`; minutes are DF-2 of
`time_margin_s` when it is not null and not negative; percentages are DF-3 of `ridden_share_pct`
and both DF-3 and DF-4 of `leg_length_diff_pct`, every `fuel_on_arrival_pct` and
`fuel_plan.reserve_pct`; kilometres are DF-5 of `distance_m`; litres are DF-6 of every
`fuel_on_arrival_l`, `reserve_l`, `tank_capacity_l` and `consumption_l_per_100km`. Null gives no
value.

**The unit table (CL-VAL-10)** is defined once (`UNIT_TABLE`): kilometres, litres, minutes,
percent, metres, hours, seconds, days and 點. The unit writings of R5-3, the units after a mask in
CL-VAL-2 and the unit words removed in CL-VAL-6 are all made from it. An English unit word may not
be followed by an ASCII letter; only the writings marked so ignore letter case.

**Steps, in this order** (CL-VAL-13):

1. NFKC (R5-2): full-width digits, colons and letters become ASCII.
2. CL-VAL-5 (i), (ii): every character of Unicode category Cf, Co or Cn and every U+FFFC of the
   text is untraceable (one fragment per character, recorded as its code point, for example
   `U+200B`); every run of digits of category Nd other than ASCII 0-9 is untraceable (one fragment
   per run, its code points joined by one space, for example `U+0669 U+0669`; CL-VAL-14). The text
   after this step is W.
3. Masking (CL-VAL-11, CL-VAL-12), decided on W alone:
   - A name (NFKC, leading and trailing white space removed) is *usable* when it is not empty,
     has no character of step 2, has no 。, and no R5-3 pattern finds anything in it. Usable road
     names are used; so are the identifiers of the two structures (every `checkpoint_id` of the
     candidate's fuel checkpoints, and the route summary's `route_id`, `snapshot_id` and
     `turnaround_checkpoint_id` when not null; each must match its ID pattern, or the input is an
     error). A caller's `mask_names` entry is used only when it is also eligible under CL-VAL-6
     and neither begins nor ends with an ASCII digit (`is_mask_eligible`).
   - Each occurrence of a used name (overlapping ones too) is masked when its boundaries are
     right (a name without a letter must stand at the text's start, or after `:`, `、` or `。`,
     and before the text's end, `、` or `。`; an end of a name that is an ASCII digit must be
     followed outward, past white space, by the text's start or end, `、` `,` `;` `:` `。` or a
     bracket or quotation mark; an end that is an ASCII letter must not touch an ASCII letter or
     digit), and it does not cut a protected span (a road writing, an R5-3 match, `規則 n` or a run
     of digits, each without its leading and trailing white space).
   - Every occurrence that may be masked is replaced by U+FFFC at once (a union): the order and
     length of the names mean nothing.
4. Road writings (R5-4, CL-VAL-4), patterns P1 to P6 in order. A writing and each road name are
   compared with white space removed and 臺 written 台; for P3 to P5 one final 線 is dropped from
   both. The writing is traceable when it occurs in a road name with no ASCII digit just before it
   and neither an ASCII digit nor 甲乙丙丁 just after it.
5. CL-VAL-2: every run of U+FFFC followed (white space allowed) by a unit of the table is
   untraceable, recorded as one U+FFFC, the white space and the unit word.
6. Values (R5-3 (a) to (g), with the number writing of CL-VAL-5 (iii) and CL-VAL-9 and the units
   of the table): dates, hours, 點 and Chinese numerals with a unit are never traceable; metres,
   seconds and days are traceable only as the 5.4 settings (200, 100, 50; 3, 180; 30); times
   (padded to HH:MM), percentages, minutes, kilometres and litres must be in their value set or,
   where R5-3 names them, be a 5.4 setting. A number is written
   `[-+−]?[0-9]+(,[0-9]{3})*(\\.[0-9]+)?`; it must not follow an ASCII digit, nor a `.` or `,` that
   follows an ASCII digit. It is compared as written (− read as -), so `12` and `12.0`, `330` and
   `-330` differ.
7. CL-VAL-5 (v): every ASCII digit still left (with its sign and decimals) is untraceable, except
   1 to 5 after 規則 (a rule number) and `0.20` (the 5.4 default margin coefficient).

Every fragment found in a step, traceable or not, is replaced by U+FFFC before the next step, so
nothing is counted twice. The result is PASS (`R5_TRACEABLE`) when no fragment is untraceable,
otherwise FAIL (`R5_UNTRACEABLE`, R5-5). `untraceable` holds the untraceable fragments in the order
they appear in the NFKC-normalised text (CL-VAL-3); it goes only into `rule5_log` and is never
displayed. Rule 5's RuleResult has no evidence IDs.

**Limits (R5-6; decision-20261121-issue32-qda L1 to L9).** Every ASCII digit of the text must fall
inside a traceable fragment, a masked occurrence of a usable road name, a structure identifier or
an eligible name, or a road writing. A masked occurrence is a word-for-word, separated writing of a
name or identifier the tools supplied; rule 5 does not check that the sentence uses it as that name
(a road name of digits only, such as 61, passes when written as an item of a list). Road writings
other than P1 to P6 are not recognised. After a traceable road writing only the units of the table
are caught. Chinese numerals without a unit (for example 三個加油站) and numbers written out in
words are not checked. A name that is not usable or not eligible is never masked.
Whether a name looks like a value is judged with the R5-3 patterns: a name holding a number
writing that R5-3 does not recognise (`1,5` or `1.2.3` with a unit, which CL-VAL-9 excludes, or a
`123:45` that is not a time) is usable, so when the tools supply such a name and the text writes it
as a separated item, it passes (for example 距離：1,5 公里。 when a road name is `1,5 公里`).
Rule 5 does not check that a string that looks like an identifier is one of the structure
identifiers; it checks only the digits in it. When a whole `route_id` is followed by `-` and other
characters, the `route_id` is masked and the rest goes through the steps as usual: the text passes
when the digits left are traceable values or the exceptions of step 7 (for example
`RS-0a1b2c3d4e-CP0.20`, or `RS-0a1b2c3d4e-CP08:00` when 08:00 is one of the times). A string
that looks like an identifier but has no digit gives no fragment.
This is pattern matching; it does not claim to find every error in an explanation.

Malformed input raises TypeError or ValueError with fixed text that contains no value (DD-VAL-3);
a text, a candidate or a route summary that cannot be checked is never PASS. The fields read are
checked: times are real SC-1 strings, integers are `int` (not `bool`), numbers are finite `int` or
`float` (not `bool`), lists are lists or tuples of `str`, identifiers match their ID patterns. The
RuleResult goes through `make_rule_result` (RR-1, DD-VAL-4). Pure functions: no file, no network,
no log; the inputs are not changed. The standard library, `moto_copilot.plan` and this package
only (DD-VAL-2).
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
from ..plan.schema import CHECKPOINT_ID, ROUTE_ID, SNAPSHOT_ID, TEXT_ORIGINS
from ..plan.texts import TX_REASON
from .results import FAIL, PASS, make_rule_result

MASK = "\ufffc"  # U+FFFC OBJECT REPLACEMENT CHARACTER (R5-2, R5-3)
ASCII_DIGITS = "0123456789"
ASCII_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

_CJK = "[\u4e00-\u9fff]"  # 一 to 鿿

# CL-VAL-5 (i): format, private-use and unassigned characters (and any U+FFFC of the text).
REJECTED_CATEGORIES = frozenset({"Cf", "Co", "Cn"})
# CL-VAL-5 (ii): a run of decimal digits other than ASCII 0-9.
OTHER_SCRIPT_DIGITS = re.compile(r"(?:(?![0-9])\d)+")

# CL-VAL-6: names need at least this many characters (after NFKC and stripping) to mask.
MASK_NAME_MIN_LENGTH = 2

# R5-4: P1 to P6, in order. P3, P4 and P5 (indexes 2 to 4) may end in 線 or not (CL-VAL-4).
ROAD_PATTERNS = tuple(re.compile(p) for p in (
    r"國道\s*[0-9]+\s*號",
    r"[台臺]\s*[0-9]+\s*[甲乙丙丁]?\s*線",
    r"縣道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?",
    r"市道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?",
    r"鄉道(\s*" + _CJK + r"?\s*[0-9]+\s*線?)?",
    _CJK + r"[0-9]+\s*[甲乙丙丁]?\s*線",
))
OPTIONAL_LINE_SUFFIX_PATTERNS = frozenset({2, 3, 4})
ROAD_NUMBER_SUFFIXES = "甲乙丙丁"

# CL-VAL-10: the one unit table. Each row: (quantity, Chinese writings, English writings). The
# writings are regular-expression pieces; `(?i:...)` marks the ones that ignore letter case. An
# English writing may not be followed by an ASCII letter.
_NOT_A_LETTER = r"(?![A-Za-z])"
UNIT_TABLE = (
    ("km", ("公里", "千米"), ("(?i:km)",)),
    ("liters", ("公升", "升"), ("(?i:liters|liter|litres|litre)", "L", "l")),
    ("minutes", ("分鐘", "分(?!鐘)"), ("minutes", "minute", "mins", "min")),
    ("percent", ("%",), ()),
    ("metres", ("公尺", "米"), ("metres", "metre", "meters", "meter", "m")),
    ("hours", ("個?小時",), ("hours", "hour", "hrs", "hr", "h")),
    ("seconds", ("秒",), ()),
    ("days", ("天",), ()),
    ("點", ("點",), ()),
)


def _unit_writing(*quantities: str, boundary: bool = True) -> str:
    """A regular expression for the writings of the named rows of UNIT_TABLE (all rows when none
    is named); `boundary=False` drops the English letter boundary (CL-VAL-6)."""
    chinese: list[str] = []
    english: list[str] = []
    for quantity, chinese_words, english_words in UNIT_TABLE:
        if not quantities or quantity in quantities:
            chinese += chinese_words
            english += english_words
    pieces = list(chinese)
    if english:
        pieces.append("(?:" + "|".join(english) + ")" + (_NOT_A_LETTER if boundary else ""))
    return "(?:" + "|".join(pieces) + ")"


# CL-VAL-2: a run of U+FFFC followed (white space allowed) by a unit of the table.
MASK_BEFORE_UNIT = re.compile("\ufffc+(?P<space>\\s*)(?P<unit>" + _unit_writing() + ")")
# CL-VAL-6: the unit words of the table, removed anywhere in a name.
UNIT_WORDS_IN_NAME = re.compile(_unit_writing(boundary=False))

# CL-VAL-5 (iii) with CL-VAL-9: how a number is written in a value fragment of R5-3. It does not
# follow an ASCII digit, nor a . or , that follows an ASCII digit.
NUMBER = r"(?<![0-9])(?<![0-9][.,])(?P<num>[-+\u2212]?[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)"

# R5-3 (a): never traceable. Dates (three forms), hours, 點, Chinese numerals with a unit (that
# pattern keeps its own six units; it is not a copy of the unit table).
NEVER_TRACEABLE = tuple(re.compile(p) for p in (
    r"[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}",
    r"[0-9]{1,2}\s*月\s*[0-9]{1,2}\s*日",
    r"[0-9]{1,2}/[0-9]{1,2}",
    NUMBER + r"\s*" + _unit_writing("hours"),
    r"[0-9]+\s*" + _unit_writing("點"),
    r"[〇零一二兩三四五六七八九十百千]+\s*(分鐘|公里|公升|小時|點|%)",
))

# R5-3 (b): traceable only as a 5.4 setting.
SETTINGS_ONLY = (
    (re.compile(NUMBER + r"\s*" + _unit_writing("metres")), frozenset({"200", "100", "50"})),
    (re.compile(NUMBER + r"\s*" + _unit_writing("seconds")), frozenset({"3", "180"})),
    (re.compile(NUMBER + r"\s*" + _unit_writing("days")), frozenset({"30"})),
)

# R5-3 (c): a time; the hour is padded to two digits.
TIME_PATTERN = re.compile(r"(?<![0-9])([0-9]{1,2}):([0-9]{2})(?![0-9])")

# R5-3 (d) to (g): (value-set name, pattern, 5.4 settings that are also traceable).
UNIT_PATTERNS = (
    ("percent", re.compile(NUMBER + r"\s*" + _unit_writing("percent")),
     frozenset({"70", "90", "2", "20"})),
    ("minutes", re.compile(NUMBER + r"\s*" + _unit_writing("minutes")), frozenset({"15", "90"})),
    ("km", re.compile(NUMBER + r"\s*" + _unit_writing("km")), frozenset({"1"})),
    ("liters", re.compile(NUMBER + r"\s*" + _unit_writing("liters")), frozenset()),
)

# Every R5-3 pattern, in the order of step 6 (CL-VAL-11 U4; CL-VAL-12 (a)).
VALUE_PATTERNS = (NEVER_TRACEABLE + tuple(p for p, _ in SETTINGS_ONLY) + (TIME_PATTERN,)
                  + tuple(p for _, p, _ in UNIT_PATTERNS))
# CL-VAL-12 (a): the protected spans; a masked occurrence may not cut one.
RULE_NUMBER_SPAN = re.compile(r"規則\s*[1-5]")
DIGIT_RUN = re.compile(r"[0-9]+(?:[.,:][0-9]+)*")
PROTECTED_PATTERNS = ROAD_PATTERNS + VALUE_PATTERNS + (RULE_NUMBER_SPAN, DIGIT_RUN)

# CL-VAL-12 (b1): what may stand outside an end of a name.
NO_LETTER_LEFT = frozenset({":", "、", "。"})       # a name without a letter, on its left
NO_LETTER_RIGHT = frozenset({"、", "。"})           # and on its right
DIGIT_END_NEIGHBOURS = frozenset({"、", ",", ";", ":", "。"})
QUOTE_AND_BRACKET_CATEGORIES = frozenset({"Ps", "Pe", "Pi", "Pf"})
NOT_USABLE_IN_A_NAME = "。"                          # CL-VAL-11 U3

# CL-VAL-5 (v): a digit still left, with its sign and decimals; and the two exceptions.
LEFTOVER_NUMBER = re.compile(r"[-+\u2212]?[0-9]+(?:\.[0-9]+)?")
RULE_NUMBER_BEFORE = re.compile(r"規則\s*$")
RULE_NUMBERS = frozenset({"1", "2", "3", "4", "5"})
BARE_SETTINGS = frozenset({"0.20"})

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


# ------------------------------------------------------------------ the steps


def _nfkc(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def _road_key(text: str) -> str:
    """CL-VAL-4: NFKC, white space removed, 臺 written 台."""
    return _WHITE_SPACE.sub("", _nfkc(text)).replace("臺", "台")


def _without_final_line(text: str) -> str:
    return text[:-1] if text.endswith("線") else text


def _road_traceable(writing: str, pattern_index: int, road_names: tuple[str, ...]) -> bool:
    """CL-VAL-4: the writing occurs in a road name with no ASCII digit just before it and neither
    an ASCII digit nor 甲乙丙丁 just after it."""
    optional_line = pattern_index in OPTIONAL_LINE_SUFFIX_PATTERNS
    key = _road_key(writing)
    if optional_line:
        key = _without_final_line(key)
    for name in road_names:
        name_key = _road_key(name)
        if optional_line:
            name_key = _without_final_line(name_key)
        start = name_key.find(key)
        while start != -1:
            end = start + len(key)
            before_ok = start == 0 or name_key[start - 1] not in ASCII_DIGITS
            after_ok = end == len(name_key) or (name_key[end] not in ASCII_DIGITS
                                                and name_key[end] not in ROAD_NUMBER_SUFFIXES)
            if before_ok and after_ok:
                return True
            start = name_key.find(key, start + 1)
    return False


def _rejected_character(char: str) -> bool:
    """CL-VAL-5 (i), (ii): Cf, Co, Cn, U+FFFC, or a decimal digit other than ASCII 0-9."""
    category = unicodedata.category(char)
    return (char == MASK or category in REJECTED_CATEGORIES
            or (category == "Nd" and char not in ASCII_DIGITS))


def _usable(name: str) -> bool:
    """CL-VAL-11 for a name already NFKC-normalised and stripped: U1 not empty; U2 no character
    of CL-VAL-5 (i), (ii); U3 no 。; U4 no R5-3 pattern finds anything in it."""
    if not name:
        return False
    if any(_rejected_character(c) for c in name):
        return False
    if NOT_USABLE_IN_A_NAME in name:
        return False
    return not any(pattern.search(name) for pattern in VALUE_PATTERNS)


def _eligible(name: str) -> bool:
    """CL-VAL-6 for a name already NFKC-normalised and stripped: at least two characters, and a
    letter left once ASCII digits, white space, punctuation and unit words are removed (repeated
    until nothing more is removed, so the test is as strict as the removal allows)."""
    if len(name) < MASK_NAME_MIN_LENGTH:
        return False
    rest = name
    while True:
        cut = "".join(c for c in rest if not (c in ASCII_DIGITS or c.isspace()
                                              or unicodedata.category(c).startswith("P")))
        cut = UNIT_WORDS_IN_NAME.sub("", cut)
        if cut == rest:
            break
        rest = cut
    return any(unicodedata.category(c).startswith("L") for c in rest)


def _usable_mask_name(name: str) -> bool:
    """CL-VAL-11 for a caller's mask name (already NFKC-normalised and stripped): usable,
    eligible under CL-VAL-6, and neither beginning nor ending with an ASCII digit."""
    return (_usable(name) and _eligible(name)
            and name[0] not in ASCII_DIGITS and name[-1] not in ASCII_DIGITS)


def is_road_name_usable(name) -> bool:
    """CL-VAL-15: whether a road name is usable (CL-VAL-11 U1 to U4) after NFKC and with leading
    and trailing white space removed. A name that is not a str is an error."""
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    return _usable(_nfkc(name).strip())


def is_mask_eligible(name) -> bool:
    """CL-VAL-15: whether a caller's mask name is used to mask: after NFKC and with leading and
    trailing white space removed it is usable (CL-VAL-11), eligible under CL-VAL-6 (at least two
    characters, and still a letter once ASCII digits, white space, punctuation and unit words are
    removed), and neither begins nor ends with an ASCII digit. A name that is not a str is an
    error."""
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    return _usable_mask_name(_nfkc(name).strip())


def _identifier(value, pattern: str, name: str, *, nullable: bool) -> str | None:
    """CL-VAL-7: an identifier of the checked structures, matching its ID pattern."""
    if value is None:
        if nullable:
            return None
        raise ValueError(f"{name} must not be null")
    if not isinstance(value, str) or re.match(pattern, value) is None:
        raise ValueError(f"{name} does not match its ID pattern")
    return value


def _structure_identifiers(candidate: Mapping, route_summary: Mapping) -> tuple[str, ...]:
    """CL-VAL-7: every `checkpoint_id` of the candidate's fuel checkpoints, then the route
    summary's `route_id`, `snapshot_id` and `turnaround_checkpoint_id` (when not null)."""
    out: list[str] = []
    for row in candidate["fuel_plan"]["checkpoints"]:  # checked in _value_sets
        out.append(_identifier(_field(row, "checkpoint_id", "fuel checkpoint"),
                               CHECKPOINT_ID["pattern"], "fuel checkpoint checkpoint_id",
                               nullable=False))
    for key, pattern, nullable in (("route_id", ROUTE_ID["pattern"], False),
                                   ("snapshot_id", SNAPSHOT_ID["pattern"], True),
                                   ("turnaround_checkpoint_id", CHECKPOINT_ID["pattern"], True)):
        value = _identifier(_field(route_summary, key, "route_summary"), pattern,
                            f"route_summary {key}", nullable=nullable)
        if value is not None:
            out.append(value)
    return tuple(out)


def _protected_spans(work: str) -> list[tuple[int, int]]:
    """CL-VAL-12 (a): every match of every protected pattern on W, each without its leading and
    trailing white space (empty ones dropped)."""
    spans: list[tuple[int, int]] = []
    for pattern in PROTECTED_PATTERNS:
        for match in pattern.finditer(work):
            text = match.group(0)
            start = match.start() + (len(text) - len(text.lstrip()))
            end = match.end() - (len(text) - len(text.rstrip()))
            if start < end:
                spans.append((start, end))
    return spans


def _outer_left(work: str, start: int) -> str | None:
    """The nearest character left of `start` that is not white space; None at the text's start."""
    index = start - 1
    while index >= 0 and work[index].isspace():
        index -= 1
    return work[index] if index >= 0 else None


def _outer_right(work: str, end: int) -> str | None:
    """The nearest character from `end` rightward that is not white space; None at the end."""
    index = end
    while index < len(work) and work[index].isspace():
        index += 1
    return work[index] if index < len(work) else None


def _digit_end_neighbour_ok(char: str | None) -> bool:
    return (char is None or char in DIGIT_END_NEIGHBOURS
            or unicodedata.category(char) in QUOTE_AND_BRACKET_CATEGORIES)


def _letter_end_neighbour_ok(char: str | None) -> bool:
    return char is None or (char not in ASCII_LETTERS and char not in ASCII_DIGITS)


def _boundaries_ok(work: str, start: int, end: int, name: str) -> bool:
    """CL-VAL-12 (b1)."""
    if not any(unicodedata.category(c).startswith("L") for c in name):
        left, right = _outer_left(work, start), _outer_right(work, end)
        return ((left is None or left in NO_LETTER_LEFT)
                and (right is None or right in NO_LETTER_RIGHT))
    for end_char, outer, adjacent in (
            (name[0], _outer_left(work, start), work[start - 1] if start > 0 else None),
            (name[-1], _outer_right(work, end), work[end] if end < len(work) else None)):
        if end_char in ASCII_DIGITS and not _digit_end_neighbour_ok(outer):
            return False
        if end_char in ASCII_LETTERS and not _letter_end_neighbour_ok(adjacent):
            return False
    return True


def _masked(work: str, names: tuple[str, ...]) -> str:
    """CL-VAL-12 (b), (c): every occurrence of every name (overlapping ones too) whose boundaries
    are right and that cuts no protected span is replaced by U+FFFC, all at once (a union; the
    order and length of the names mean nothing)."""
    spans = _protected_spans(work)
    marked = [False] * len(work)
    for name in names:
        start = work.find(name)
        while start != -1:
            end = start + len(name)
            if (_boundaries_ok(work, start, end, name)
                    and not any(s < end and start < e and not (start <= s and e <= end)
                                for s, e in spans)):
                for index in range(start, end):
                    marked[index] = True
            start = work.find(name, start + 1)
    return "".join(MASK if flag else char for char, flag in zip(work, marked))


def _used_names(road_names: tuple[str, ...], identifiers: tuple[str, ...],
                mask_names: tuple[str, ...]) -> tuple[str, ...]:
    """CL-VAL-11: the usable road names, the structure identifiers and the caller's mask names
    that are usable, eligible and neither begin nor end with an ASCII digit."""
    roads = [n for n in (_nfkc(name).strip() for name in road_names) if _usable(n)]
    masks = [n for n in (_nfkc(name).strip() for name in mask_names) if _usable_mask_name(n)]
    return tuple(roads) + tuple(identifiers) + tuple(masks)


def _blank(work: str, start: int, end: int) -> str:
    return work[:start] + MASK * (end - start) + work[end:]


def _scan(work: str, pattern: re.Pattern, traceable, found: list, record=None) -> str:
    """Record every match of `pattern` in `work` as (position, fragment, traceable) and return
    `work` with each match replaced by as many U+FFFC as it has characters. No pattern but
    CL-VAL-2's matches U+FFFC, and that one treats a run as one, so positions stay those of the
    normalised text. `record(match)` gives the fragment to record (the match by default)."""
    pieces: list[str] = []
    last = 0
    for match in pattern.finditer(work):
        fragment = record(match) if record else match.group(0)
        found.append((match.start(), fragment, bool(traceable(match))))
        pieces.append(work[last:match.start()])
        pieces.append(MASK * (match.end() - match.start()))
        last = match.end()
    pieces.append(work[last:])
    return "".join(pieces)


def _code_points(text: str) -> str:
    """CL-VAL-3, CL-VAL-14: the code points of `text`, joined by one space (`U+0669 U+0669`)."""
    return " ".join(f"U+{ord(char):04X}" for char in text)


def _written_number(match: re.Match) -> str:
    """CL-VAL-5 (iii): the number as written, with − read as -."""
    return match.group("num").replace("\u2212", "-")


def check_traceability(text, *, candidate, route_summary, mask_names) -> Rule5Check:
    """R5-1 to R5-5 with CL-VAL-2 to CL-VAL-15: check `text` against the recommended `candidate`
    (SPEC-001 4.5) and the `route_summary` (4.12); `mask_names` are the caller's names to mask
    (SPEC-PLN AS-4: gazetteer names and aliases, the departure anchor's name, the route
    catalogue's checkpoint names).

    Returns `Rule5Check(PASS, ())` when nothing in the text is untraceable, otherwise
    `Rule5Check(FAIL, fragments)` with the untraceable fragments in order of appearance."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    values = _value_sets(candidate, route_summary)
    road_names = _strings(_field(route_summary, "road_names", "route_summary"),
                          "route_summary road_names")
    masks = _strings(mask_names, "mask_names")
    identifiers = _structure_identifiers(candidate, route_summary)

    found: list[tuple[int, str, bool]] = []
    work = _nfkc(text)                                                    # step 1

    for index, char in enumerate(work):                                   # step 2, CL-VAL-5 (i)
        if char == MASK or unicodedata.category(char) in REJECTED_CATEGORIES:
            found.append((index, _code_points(char), False))
            work = _blank(work, index, index + 1)
    work = _scan(work, OTHER_SCRIPT_DIGITS, lambda m: False, found,       # CL-VAL-5 (ii)
                 record=lambda m: _code_points(m.group(0)))

    work = _masked(work, _used_names(road_names, identifiers, masks))     # step 3

    names = tuple(name for name in road_names if name)                    # step 4
    for index, pattern in enumerate(ROAD_PATTERNS):
        work = _scan(work, pattern,
                     lambda m, i=index: _road_traceable(m.group(0), i, names), found)

    work = _scan(work, MASK_BEFORE_UNIT, lambda m: False, found,          # step 5, CL-VAL-2
                 record=lambda m: MASK + m.group("space") + m.group("unit"))

    for pattern in NEVER_TRACEABLE:                                       # step 6, R5-3
        work = _scan(work, pattern, lambda m: False, found)
    for pattern, settings in SETTINGS_ONLY:
        work = _scan(work, pattern, lambda m, s=settings: _written_number(m) in s, found)
    work = _scan(work, TIME_PATTERN,
                 lambda m: f"{m.group(1).zfill(2)}:{m.group(2)}" in values["time"], found)
    for set_name, pattern, settings in UNIT_PATTERNS:
        allowed = values[set_name] | settings
        work = _scan(work, pattern, lambda m, a=allowed: _written_number(m) in a, found)

    work = _scan(work, LEFTOVER_NUMBER,                                   # step 7, CL-VAL-5 (v)
                 lambda m: (m.group(0) in BARE_SETTINGS
                            or (m.group(0) in RULE_NUMBERS
                                and RULE_NUMBER_BEFORE.search(work, 0, m.start()) is not None)),
                 found)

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
