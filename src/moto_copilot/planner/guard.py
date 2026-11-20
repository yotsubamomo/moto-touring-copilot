"""Input protection of the trip description (SPEC-PLN GD-1 to GD-7; SPEC-001 7.12; CL-PLN-1,
CL-PLN-5 to CL-PLN-8).

The trip description (`free_text`) is sent to a language model, and the language model's API is a
third party (SPEC-001 section 2). This module is the local check that runs before that, as part of
the form check (`planner.form.check_form`): it calls no language model and no other service.

Limit (SPEC-001 7.12 item 5). This is pattern matching. It blocks only the common ways of writing a
street address, coordinates, a GPX file name or a file path. A home location given by a place name,
a shop name or a description (for example 「我家巷口的超商」) is not caught. Neither this module
nor the product claims that a trip description that passes contains no private address. Known
writings that pass (decision-20261121-issue33-qda 2.3 and 7.2): punctuation or a bracket between
the street word and the number (「合成路（123號）」, 「合成路,123號」); a path stuck to other text
(「去程/tmp/x」); a path in brackets (「（/home/x）」); a house number written without 號; a
location given by a place name, a shop name or a description. The same limit is stated in the
interface and in the final report (U-3; G-APP, G-DOC). It also blocks some public writings that
look like a house number, for example 「合成路 3 號線」 or 「快速道路 1 號」 (7.12 item 4; CL-PLN-6):
the rider rewrites them with the road or landmark name. The road writings of the product (the
P1 to P6 forms of SPEC-VAL R5-4, such as 「國道 3 號」, 「台 9 線」, 「縣道 118」, also with
Chinese numerals) are not blocked, alone or after a street name.

What it blocks. Every check first applies NFKC, so full-width digits, spaces and punctuation are
read as their ASCII forms. A "digit" below is an ASCII digit 0 to 9 or one of the Chinese numerals
〇零一二兩三四五六七八九十百千 (CL-PLN-7); a number is one run of such characters, which may mix
the two kinds.

- GD-1, a house number after a street word: one of 路, 街, 大道, 巷, 弄, 段; then at most 16 filler
  characters, which are only white space, digits, 段, 巷, 弄, 之 or -; then a number, optional white
  space and 號. Only the filler counts toward the 16; the last number and the white space before 號
  have no length limit (CL-PLN-5). 「中正路 123 號」 and 「合成路一二三號」 are blocked; 「國道 3 號」,
  「國道三號」 and 「台 9 線」 are not.
- GD-2, a house number with a floor: a number, 號, a number, 樓, with optional white space between
  them (「123 號 5 樓」, 「三號五樓」).
- GD-3, a coordinate pair: `moto_copilot.plan.has_coordinate_pair`, the same function V-9 uses.
- GD-5, a file name or a path: `moto_copilot.plan.has_gpx_name` on the whole text, or
  `moto_copilot.plan.starts_like_path` on any piece of the text split at Unicode white space.
- GD-6, a digit of another writing system: any Unicode `Nd` character other than ASCII 0 to 9
  (for example 「١٢٣」 or 「१२३」), with the code and the text of GD-1 to GD-3 (CL-PLN-7).
- GD-7, a second view: GD-1, GD-2, GD-3 and GD-5 are also decided on the NFKC text with every
  character of the Unicode categories `Cf`, `Co`, `Cn` (for example U+200B, a zero-width space),
  `Mn`, `Mc`, `Me` (combining marks) and `Sm`, `Sc`, `Sk`, `So` (symbols, for example ★ or an
  emoji) removed (CL-PLN-7, CL-PLN-8); either view is enough to block. Punctuation (`P*`) is kept:
  GD-3 and GD-5 depend on it. A text is not blocked only because it has such characters (「台 9 線
  🏍 出發」 or an emoji joined by U+200D passes when nothing else matches), and the text that is
  sent is not changed. GD-3 and GD-5 still call the `plan` functions, on both views.

When it blocks (GD-4, 7.12 items 3 and 6), the form check returns the code and the fixed message of
`GUARD_MESSAGES`, nothing is sent, and the blocked text is kept nowhere: the result holds only the
code and the fixed message. This module opens no file, writes no log and reads no environment
variable (DD-PLN-4). Errors name the function, never the value (DD-CON-2).

`has_high_precision_decimal` is not part of the form check; it is for the check before sending to
the language model (LM-6). Its digits are ASCII only (CL-PLN-7).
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
"""GD-1 to GD-3 and GD-6 (GD-4)."""

FREE_TEXT_HAS_FILE_NAME = "free_text_has_file_name"
"""GD-5 (CL-PLN-1)."""

GUARD_MESSAGES = MappingProxyType({
    FREE_TEXT_BLOCKED: texts.TX_INPUT_GUARD,
    FREE_TEXT_HAS_FILE_NAME: texts.TX_GUARD_FILE,
})
"""The fixed message of each guard code: U-2 (SPEC-001 5.5) and `TX_GUARD_FILE` (R-29-3)."""

# GD-1 and GD-2 digits (CL-PLN-7): ASCII digits and the Chinese numerals.
_DIGIT = "0-9〇零一二兩三四五六七八九十百千"

# GD-1. The characters allowed between the street word and the house number. The number and the
# white space after it are possessive: every digit and white space is also a filler character, so a
# shorter run would be followed by a digit or by white space, never by 號; nothing that could match
# is lost, and a long run is not scanned again and again.
_STREET_FILLER = r"[\s" + _DIGIT + r"段巷弄之\-]"
_STREET_NUMBER = re.compile(r"(?:路|街|大道|巷|弄|段)" + _STREET_FILLER + r"{0,16}?[" + _DIGIT
                            + r"]++\s*+號")

# GD-2. A match starts only where a run of digits starts (a match inside the run implies one at its
# start), so each run is read once.
_FLOOR_NUMBER = re.compile(r"(?<![" + _DIGIT + r"])[" + _DIGIT + r"]++\s*+號\s*+[" + _DIGIT
                           + r"]++\s*+樓")

# GD-6. `\d` of a str pattern is every Unicode Nd character; the look-ahead leaves out ASCII 0-9.
_OTHER_DIGIT = re.compile(r"(?![0-9])\d")

# GD-7. The categories removed for the second view (CL-PLN-8): format, private use, unassigned,
# marks and symbols; not punctuation. LM-6 is to use the same set (R-33-PLN5-1).
_HIDDEN_CATEGORIES = frozenset(("Cf", "Co", "Cn", "Mn", "Mc", "Me", "Sm", "Sc", "Sk", "So"))

# has_high_precision_decimal: an optional integer part (whole, so 「1000.12345」 is 1000.12345 and
# not 0.12345) and at least 5 decimal places.
_DECIMAL_5 = re.compile(r"(?<![0-9])([0-9]*+)\.([0-9]{5,})")


def _nfkc(text, name: str) -> str:
    # Only a real str: a subclass could change what normalize, split or the patterns see.
    if type(text) is not str:
        raise TypeError(f"{name} takes a str")  # fixed text: the value is not echoed (DD-CON-2)
    return unicodedata.normalize("NFKC", text)


def _without_hidden(text: str) -> str:
    """GD-7 (CL-PLN-8): `text` without the characters of `_HIDDEN_CATEGORIES`. The one place that
    defines the second view; for deciding only, nothing is sent from it."""
    return "".join(ch for ch in text if unicodedata.category(ch) not in _HIDDEN_CATEGORIES)


def _views(normalized: str) -> tuple[str, ...]:
    """GD-7: the NFKC text, and `_without_hidden` of it when that is different."""
    visible = _without_hidden(normalized)
    return (normalized,) if visible == normalized else (normalized, visible)


def _street_number(views: tuple[str, ...]) -> bool:
    return any(_STREET_NUMBER.search(v) is not None for v in views)


def _floor_number(views: tuple[str, ...]) -> bool:
    return any(_FLOOR_NUMBER.search(v) is not None for v in views)


def _file_name_or_path(views: tuple[str, ...]) -> bool:
    return any(has_gpx_name(v) or any(starts_like_path(p) for p in v.split()) for v in views)


def has_street_number(text: str) -> bool:
    """GD-1 (with GD-7): after NFKC, a street word followed within 16 filler characters by a
    number and 號, on either view."""
    return _street_number(_views(_nfkc(text, "has_street_number")))


def has_floor_number(text: str) -> bool:
    """GD-2 (with GD-7): after NFKC, a number, 號, a number and 樓, with optional white space
    between them, on either view."""
    return _floor_number(_views(_nfkc(text, "has_floor_number")))


def has_file_name_or_path(text: str) -> bool:
    """GD-5 (with GD-7): after NFKC, `plan.has_gpx_name` holds for the text, or
    `plan.starts_like_path` holds for any piece of it split at Unicode white space (`str.split()`),
    on either view."""
    return _file_name_or_path(_views(_nfkc(text, "has_file_name_or_path")))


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
    """GD-1 to GD-7 on one trip description: the codes that block it, in the order
    `FREE_TEXT_BLOCKED` (GD-1 to GD-3, GD-6), `FREE_TEXT_HAS_FILE_NAME` (GD-5); empty when
    nothing blocks it. GD-1 to GD-3 and GD-5 are decided on both views of GD-7. The text is not
    kept."""
    normalized = _nfkc(text, "check_free_text")
    views = _views(normalized)
    codes = []
    if (_street_number(views)
            or _floor_number(views)
            or any(has_coordinate_pair(v) for v in views)
            or _OTHER_DIGIT.search(normalized) is not None):
        codes.append(FREE_TEXT_BLOCKED)
    if _file_name_or_path(views):
        codes.append(FREE_TEXT_HAS_FILE_NAME)
    return tuple(codes)
