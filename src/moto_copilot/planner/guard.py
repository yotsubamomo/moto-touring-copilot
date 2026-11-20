"""Input protection of the trip description (SPEC-PLN GD-1 to GD-5; SPEC-001 7.12; CL-PLN-1).

The trip description (`free_text`) is sent to a language model, and the language model's API is a
third party (SPEC-001 section 2). This module is the local check that runs before that, as part of
the form check (`planner.form.check_form`): it calls no language model and no other service.

Limit (SPEC-001 7.12 item 5). This is pattern matching. It blocks only the common ways of writing a
street address, coordinates, a GPX file name or a file path. A home location given by a place name,
a shop name or a description (for example 「我家巷口的超商」) is not caught. Neither this module
nor the product claims that a trip description that passes contains no private address. The same
limit is stated in the interface and in the final report (U-3; G-APP, G-DOC).

What it blocks (every check first applies NFKC, so full-width digits, spaces and punctuation are
read as their ASCII forms):

- GD-1, a house number after a street word: one of 路, 街, 大道, 巷, 弄, 段; then at most 16
  characters that are only white space, digits, the Chinese numerals 一 to 十 and 百, 段, 巷, 弄,
  之 or -; then digits, optional white space and 號. 「中正路 123 號」 is blocked; 「國道 3 號」 and
  「台 9 線」 are not.
- GD-2, a house number with a floor: digits, 號, digits, 樓, with optional white space between
  them (「123 號 5 樓」).
- GD-3, a coordinate pair: `moto_copilot.plan.has_coordinate_pair`, the same function V-9 uses.
- GD-5, a file name or a path: `moto_copilot.plan.has_gpx_name` on the whole text, or
  `moto_copilot.plan.starts_like_path` on any piece of the text split at Unicode white space.

When it blocks (GD-4, 7.12 items 3 and 6), the form check returns the code and the fixed message of
`GUARD_MESSAGES`, nothing is sent, and the blocked text is kept nowhere: the result holds only the
code and the fixed message. This module opens no file, writes no log and reads no environment
variable (DD-PLN-4). Errors name the function, never the value (DD-CON-2).

`has_high_precision_decimal` is not part of the form check; it is for the check before sending to
the language model (LM-6).
"""
from __future__ import annotations

import re
import unicodedata
from types import MappingProxyType

from ..plan import has_coordinate_pair, has_gpx_name, starts_like_path, texts

__all__ = [
    "FREE_TEXT_BLOCKED",
    "FREE_TEXT_HAS_FILE_NAME",
    "GUARD_MESSAGES",
    "check_free_text",
    "has_file_name_or_path",
    "has_floor_number",
    "has_high_precision_decimal",
    "has_street_number",
]

FREE_TEXT_BLOCKED = "free_text_blocked"
"""GD-1 to GD-3 (GD-4)."""

FREE_TEXT_HAS_FILE_NAME = "free_text_has_file_name"
"""GD-5 (CL-PLN-1)."""

GUARD_MESSAGES = MappingProxyType({
    FREE_TEXT_BLOCKED: texts.TX_INPUT_GUARD,
    FREE_TEXT_HAS_FILE_NAME: texts.TX_GUARD_FILE,
})
"""The fixed message of each guard code: U-2 (SPEC-001 5.5) and `TX_GUARD_FILE` (R-29-3)."""

# GD-1. The characters allowed between the street word and the house number. The digits and the
# white space after them are possessive: a shorter digit run or less white space would be followed
# by a digit or by white space, never by 號, so nothing that could match is lost, and a long run of
# digits is not scanned again and again.
_STREET_FILLER = r"[\s0-9一二三四五六七八九十百段巷弄之\-]"
_STREET_NUMBER = re.compile(r"(?:路|街|大道|巷|弄|段)" + _STREET_FILLER + r"{0,16}?[0-9]++\s*+號")

# GD-2. A match starts only where a digit run starts (a match inside the run implies one at its
# start), so each run is read once.
_FLOOR_NUMBER = re.compile(r"(?<![0-9])[0-9]++\s*+號\s*+[0-9]++\s*+樓")

# has_high_precision_decimal: an optional integer part (whole, so 「1000.12345」 is 1000.12345 and
# not 0.12345) and at least 5 decimal places.
_DECIMAL_5 = re.compile(r"(?<![0-9])([0-9]*+)\.([0-9]{5,})")


def _nfkc(text, name: str) -> str:
    # Only a real str: a subclass could change what normalize, split or the patterns see.
    if type(text) is not str:
        raise TypeError(f"{name} takes a str")  # fixed text: the value is not echoed (DD-CON-2)
    return unicodedata.normalize("NFKC", text)


def has_street_number(text: str) -> bool:
    """GD-1: after NFKC, a street word followed within 16 allowed characters by digits and 號."""
    return _STREET_NUMBER.search(_nfkc(text, "has_street_number")) is not None


def has_floor_number(text: str) -> bool:
    """GD-2: after NFKC, digits, 號, digits and 樓, with optional white space between them."""
    return _FLOOR_NUMBER.search(_nfkc(text, "has_floor_number")) is not None


def has_file_name_or_path(text: str) -> bool:
    """GD-5: after NFKC, `plan.has_gpx_name` holds for the text, or `plan.starts_like_path` holds
    for any piece of it split at Unicode white space (`str.split()`)."""
    normalized = _nfkc(text, "has_file_name_or_path")
    return has_gpx_name(normalized) or any(starts_like_path(p) for p in normalized.split())


def _at_most_180(integer_part: str, fraction: str) -> bool:
    """Exact |x| <= 180 from the digit strings (no float rounding, no int() of a huge string)."""
    digits = integer_part.lstrip("0")
    if len(digits) > 3:
        return False
    whole = int(digits) if digits else 0
    return whole < 180 or (whole == 180 and fraction.strip("0") == "")


def has_high_precision_decimal(text: str) -> bool:
    """For LM-6 (GD-3): after NFKC, the text has a number with at least 5 decimal places whose
    absolute value is at most 180. A sign before the number does not matter."""
    normalized = _nfkc(text, "has_high_precision_decimal")
    return any(_at_most_180(m.group(1), m.group(2)) for m in _DECIMAL_5.finditer(normalized))


def check_free_text(text: str) -> tuple[str, ...]:
    """GD-1 to GD-5 on one trip description: the codes that block it, in the order
    `FREE_TEXT_BLOCKED` (GD-1 to GD-3), `FREE_TEXT_HAS_FILE_NAME` (GD-5); empty when nothing
    blocks it. The text is not kept."""
    normalized = _nfkc(text, "check_free_text")
    codes = []
    if (_STREET_NUMBER.search(normalized) is not None
            or _FLOOR_NUMBER.search(normalized) is not None
            or has_coordinate_pair(normalized)):
        codes.append(FREE_TEXT_BLOCKED)
    if has_file_name_or_path(normalized):
        codes.append(FREE_TEXT_HAS_FILE_NAME)
    return tuple(codes)
