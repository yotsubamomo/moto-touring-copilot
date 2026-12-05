"""The privacy check before anything is sent to the language model (SPEC-PLN v1 LM-6; SPEC-001
section 2 「對語言模型的隱私」; S22; NFR2; CL-PLN-1, CL-PLN-7 to CL-PLN-9; R-29-PLN5-1,
R-33-PLN5-1; H-2).

The input JSON of each step is made only of the fields LM-9 lists (`planner.llm.steps` builds it
and checks it against the input schema of `planner.llm.prompts`). Before it is sent,
`outgoing_problem(payload)` walks it again:

- no key may be one of `FORBIDDEN_KEYS` (compared after NFKC and `casefold`);
- every key and every string value is checked on two views (R-33-PLN5-1, CL-PLN-8): the text
  after NFKC, and the same text without the characters of the categories GD-7 removes
  (`Cf`, `Co`, `Cn`, `Mn`, `Mc`, `Me`, `Sm`, `Sc`, `Sk`, `So`; the one function
  `planner.guard._without_hidden`, so there is one list of categories). On either view the text
  must not have a coordinate pair (`plan.has_coordinate_pair`, GD-3), a number with 5 or more
  decimal places within 180 (`planner.guard.has_high_precision_decimal`), `.gpx`
  (`plan.has_gpx_name`) or a piece, split at white space, that starts like a path
  (`plan.starts_like_path`: a drive letter and a backslash, a slash or a backslash). These are the
  same functions the form check and V-9 use; nothing here is a second copy of them (R-29-PLN5-1);
- only `dict` (with `str` keys), `list`, `tuple`, `str`, `int`, finite `float`, `bool` and `None`
  may appear; anything else is refused.

`serialized_problem(text)` is the check of the whole JSON text that is sent, after
`json.dumps(payload, ensure_ascii=False, allow_nan=False)` (CL-PLN-21 as CL-PLN-22 reads it): only
the two number predicates, `plan.has_coordinate_pair` and `guard.has_high_precision_decimal`, on
both views. So a number is checked in its written form too: for example
`start_fuel_pct = 12.345678` has 6 decimal places and is not sent. No number is rounded or
changed. The `.gpx` and path checks are not applied to the serialized text (JSON escapes such as a
backslash before a quote would look like the start of a path there); they stay on every string
field through `outgoing_problem`, which is unchanged.

When the check finds anything, the step is `privacy_block` and nothing is sent. The trip
description has already passed the form check (SPEC-001 7.12); this check also covers the
vocabulary and tool names, which did not.

Limits (SPEC-001 7.12 item 5). This is pattern matching. A location given by a place name or a
description is not caught. File names and paths are recognized in their ASCII writing only
(CL-PLN-9): a file name or a path written with a letter that NFKC composes with a combining mark
(for example `ride.g` + U+0301 + `px`, or `C` + U+0301 + `:\\...`) or with look-alike letters of
another writing system is not caught. Neither this module nor the product claims that what passes
holds no private location.

In memory only: no file, no log, no environment variable (DD-PLN-4). Nothing of the checked
content is kept or reported: the result is True or False; the public functions are behind the
package's error boundary (`planner.llm._no_chain`), and the one error of their own (`text_problem`
or `serialized_problem` given something that is not a `str`) leaves with no chain (DD-CON-2, R1-37-01).
"""
from __future__ import annotations

import math
import unicodedata

from ...plan import has_coordinate_pair, has_gpx_name, starts_like_path
from ..guard import _without_hidden, has_high_precision_decimal
from . import _fixed, _no_chain

__all__ = ["FORBIDDEN_KEYS", "outgoing_problem", "serialized_problem", "text_problem"]

FORBIDDEN_KEYS = frozenset(("lat", "lon", "lng", "latitude", "longitude", "points", "shape",
                            "polyline", "end_lat", "end_lon", "trip_ids", "tracks", "path", "file"))
"""LM-6: the keys that may not appear anywhere in the input JSON."""

_MAX_DEPTH = 32


def _views(text: str) -> tuple[str, ...]:
    normalized = unicodedata.normalize("NFKC", text)
    visible = _without_hidden(normalized)
    return (normalized,) if visible == normalized else (normalized, visible)


def _number_problem(view: str) -> bool:
    return has_coordinate_pair(view) or has_high_precision_decimal(view)


def _view_problem(view: str) -> bool:
    return (has_coordinate_pair(view)
            or has_high_precision_decimal(view)
            or has_gpx_name(view)
            or any(starts_like_path(piece) for piece in view.split()))


@_no_chain
def serialized_problem(text: str) -> bool:
    """CL-PLN-22: the whole serialized JSON text, on both views, with the two number predicates
    only (`plan.has_coordinate_pair`, `guard.has_high_precision_decimal`). True when it must not be
    sent."""
    if type(text) is not str:
        raise _fixed(TypeError, "serialized_problem takes a str")  # fixed text: the value is not echoed
    return any(_number_problem(view) for view in _views(text))


@_no_chain
def text_problem(text: str) -> bool:
    """LM-6 on one string, on both views. True when it must not be sent."""
    if type(text) is not str:
        raise _fixed(TypeError, "text_problem takes a str")  # fixed text: the value is not echoed
    return any(_view_problem(view) for view in _views(text))


def _key_problem(key) -> bool:
    if type(key) is not str:
        return True
    return (any(view.casefold() in FORBIDDEN_KEYS for view in _views(key))
            or text_problem(key))


def _problem(value, depth: int) -> bool:
    if depth > _MAX_DEPTH:
        return True
    kind = type(value)
    if kind is str:
        return text_problem(value)
    if value is None or kind is bool or kind is int:
        return False
    if kind is float:
        return not math.isfinite(value)
    if kind is dict:
        return any(_key_problem(k) or _problem(v, depth + 1) for k, v in value.items())
    if kind in (list, tuple):
        return any(_problem(v, depth + 1) for v in value)
    return True


@_no_chain
def outgoing_problem(payload) -> bool:
    """LM-6 on a whole input JSON (a dict): True when it must not be sent (`privacy_block`).
    Never raises: anything that cannot be checked counts as a problem."""
    if type(payload) is not dict:
        return True
    try:
        return _problem(payload, 0)
    except Exception:  # noqa: BLE001 - what cannot be checked is not sent
        return True
