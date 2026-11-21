"""Rider Profile and the place vocabulary (SPEC-PLN v1 PD-PRO, PD-VOC; PLN-2).

`RiderProfile` holds the rider's settings for one planning run. It has no program defaults: the
reserve, the refuel duration and the default break settings are what the rider wrote in the
profile file (the file's format and reading belong to G-APP / G-RREQ; nothing here reads a file).
A missing default break setting stays `None`; the planner then asks for it (CQ-7) and does not
replace it with a value of its own.

`PlaceVocabulary` is the list of public places the Planner may name (PD-VOC). It holds codes,
names, aliases and the entries of roads; it holds no coordinates. Its content comes from G-KB /
G-RREQ; the tests use invented public-style names.

Two rules make the vocabulary usable by the main program (decision-20261121-issue34-r1-qda):

- CL-PLN-12: `turnaround` is a reserved code. SPEC-001 4.1 BreakRequest uses one string `place`
  for a landmark code or the fixed value `turnaround`, so no vocabulary code, road entry code or
  start anchor code may be `turnaround` (exact comparison; `Turnaround` is an ordinary code).
- CL-PLN-13 (3): CQ-8 answers a question by its option string, so the names offered as options
  must be distinct: every place name of the vocabulary differs from every other, the entry names
  of one road differ from each other, the start anchor's name differs from every place name, and
  none of them equals a fixed option text (`plan.texts.TX_OPT_*`). Exact comparison.
  `PlaceVocabulary` checks its part when it is built; `check_vocabulary_for_profile` checks the
  start anchor against it (and checks the vocabulary again). A violation is a configuration
  error (ValueError), not a planning result.

Every object is a frozen dataclass checked when it is built. Errors are TypeError or ValueError
with a fixed message that names the field and never its value, and carry no chained exception
(DD-CON-2). This module works in memory only: no file, no log, no environment variable (DD-PLN-4).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from types import MappingProxyType

from ..plan import texts

__all__ = [
    "FIXED_OPTION_TEXTS",
    "PLACE_OPTION_KINDS",
    "RESERVED_REF_ID",
    "VOCABULARY_KINDS",
    "PlaceOption",
    "PlaceVocabulary",
    "RiderProfile",
    "check_vocabulary_for_profile",
]

PLACE_OPTION_KINDS = ("start_anchor", "landmark", "road")
"""PlaceOption `kind`: `start_anchor` only for the Profile's start anchor (PD-PRO)."""

VOCABULARY_KINDS = ("landmark", "road")
"""The kinds a PlaceVocabulary option may have (PD-VOC)."""

RESERVED_REF_ID = "turnaround"
"""CL-PLN-12: the fixed BreakRequest `place` of the turnaround; never a place code."""

FIXED_OPTION_TEXTS = frozenset((texts.TX_OPT_TURNAROUND, texts.TX_OPT_NO_BREAK, texts.TX_OPT_OUTBOUND,
                                texts.TX_OPT_RETURN, texts.TX_OPT_ONE, texts.TX_OPT_ROUND))
"""CL-PLN-13 (3): the fixed option texts no place, entry or start anchor name may equal."""

# SPEC-CON SC-1: `ref_id` is 1 to 64 characters, none of them a control character.
_REF_ID = re.compile(r"[^\u0000-\u001f\u007f-\u009f]{1,64}")


def _is_ref_id(value) -> bool:
    return type(value) is str and _REF_ID.fullmatch(value) is not None


def check_ref_id(value, name: str) -> str:
    """SC-1 `ref_id`. Internal helper shared by the PLN-2 modules."""
    if type(value) is not str:
        raise TypeError(f"{name} must be a str")
    if _REF_ID.fullmatch(value) is None:
        raise ValueError(f"{name} must be 1 to 64 characters without control characters")
    return value


def _check_place_code(value, name: str) -> str:
    """A place code: SC-1 `ref_id`, and not the reserved code (CL-PLN-12)."""
    check_ref_id(value, name)
    if value == RESERVED_REF_ID:
        raise ValueError(f"{name} must not be the reserved code of the turnaround (CL-PLN-12)")
    return value


def check_text(value, name: str) -> str:
    """A non-empty `str` (SC TEXT). Internal helper shared by the PLN-2 modules."""
    if type(value) is not str:
        raise TypeError(f"{name} must be a str")
    if not value:
        raise ValueError(f"{name} must not be empty")
    return value


def _as_tuple(value, name: str) -> tuple:
    if type(value) not in (tuple, list):
        raise TypeError(f"{name} must be a tuple or a list")
    return tuple(value)


@dataclass(frozen=True, slots=True)
class PlaceOption:
    """PD-VOC: one place the Planner may name, by code.

    `kind` is `landmark` or `road` in the vocabulary, and `start_anchor` for the Profile's start
    anchor. A `road` has at least one entry `(ref_id, name)` (the ends from which it can be
    entered); other kinds have none. `aliases` are other names of the same place. There are no
    coordinates.
    """

    ref_id: str
    kind: str
    name: str
    aliases: tuple[str, ...] = ()
    entries: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        _check_place_code(self.ref_id, "PlaceOption.ref_id")
        if type(self.kind) is not str:
            raise TypeError("PlaceOption.kind must be a str")
        if self.kind not in PLACE_OPTION_KINDS:
            raise ValueError("PlaceOption.kind must be start_anchor, landmark or road")
        check_text(self.name, "PlaceOption.name")
        aliases = _as_tuple(self.aliases, "PlaceOption.aliases")
        for alias in aliases:
            check_text(alias, "PlaceOption.aliases item")
        entries = []
        for entry in _as_tuple(self.entries, "PlaceOption.entries"):
            pair = _as_tuple(entry, "PlaceOption.entries item")
            if len(pair) != 2:
                raise ValueError("PlaceOption.entries item must be (ref_id, name)")
            entries.append((_check_place_code(pair[0], "PlaceOption.entries ref_id"),
                            check_text(pair[1], "PlaceOption.entries name")))
        if self.kind == "road" and not entries:
            raise ValueError("a road PlaceOption must have at least one entry")
        if self.kind != "road" and entries:
            raise ValueError("only a road PlaceOption has entries")
        object.__setattr__(self, "aliases", aliases)
        object.__setattr__(self, "entries", tuple(entries))

    def entry_name(self, entry_ref_id: str) -> str | None:
        """The name of this road's entry `entry_ref_id`, or None when it is not one of them."""
        for ref_id, name in self.entries:
            if ref_id == entry_ref_id:
                return name
        return None


def _rebuilt(option) -> PlaceOption:
    """The option checked again from its fields: a PlaceOption changed after it was built (with
    `object.__setattr__`) fails here as it would have failed when it was built."""
    if type(option) is not PlaceOption:
        raise TypeError("a PlaceOption is required")
    try:
        values = (option.ref_id, option.kind, option.name, option.aliases, option.entries)
    except AttributeError:
        values = None
    if values is None:
        raise TypeError("a complete PlaceOption is required")
    return PlaceOption(*values)


def _checked_options(options: tuple) -> tuple[PlaceOption, ...]:
    """PD-VOC with CL-PLN-12 and CL-PLN-13 (3) over the options of one vocabulary."""
    codes: set[str] = set()
    names: set[str] = set()
    for original in options:
        option = _rebuilt(original)
        if option.kind not in VOCABULARY_KINDS:
            raise ValueError("PlaceVocabulary.options items must be landmark or road")
        for ref in [option.ref_id] + [ref for ref, _ in option.entries]:
            if ref in codes:
                raise ValueError("PlaceVocabulary ref_id values must be unique")
            codes.add(ref)
        if option.name in names:
            raise ValueError("PlaceVocabulary place names must be distinct (CL-PLN-13)")
        names.add(option.name)
        entry_names = [name for _, name in option.entries]
        if len(set(entry_names)) != len(entry_names):
            raise ValueError("the entry names of one road must be distinct (CL-PLN-13)")
        if option.name in FIXED_OPTION_TEXTS or any(n in FIXED_OPTION_TEXTS for n in entry_names):
            raise ValueError("a place or entry name must not equal a fixed option text (CL-PLN-13)")
    return tuple(options)


@dataclass(frozen=True, slots=True)
class PlaceVocabulary:
    """PD-VOC: the places the Planner sees, in a fixed order. Every `ref_id` (options and road
    entries) is unique and none is the reserved code (CL-PLN-12); the place names are distinct,
    the entry names of each road are distinct, and no name equals a fixed option text (CL-PLN-13
    (3)). The Profile's start anchor is checked against it by `check_vocabulary_for_profile`."""

    options: tuple[PlaceOption, ...]
    _by_ref: MappingProxyType = field(init=False, repr=False, compare=False)
    _entry_refs: frozenset = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        options = _checked_options(_as_tuple(self.options, "PlaceVocabulary.options"))
        object.__setattr__(self, "options", options)
        object.__setattr__(self, "_by_ref", MappingProxyType({o.ref_id: o for o in options}))
        object.__setattr__(self, "_entry_refs",
                           frozenset(ref for o in options for ref, _ in o.entries))

    def get(self, ref_id) -> PlaceOption | None:
        """The option whose `ref_id` is `ref_id` (not a road entry), or None."""
        if type(ref_id) is not str:
            return None
        return self._by_ref.get(ref_id)

    def all_ref_ids(self) -> frozenset[str]:
        """Every `ref_id` of the vocabulary: options and road entries."""
        return frozenset(self._by_ref) | self._entry_refs

    @property
    def landmarks(self) -> tuple[PlaceOption, ...]:
        """The `landmark` options, in vocabulary order."""
        return tuple(o for o in self.options if o.kind == "landmark")


def _positive_number_or_none(value, name: str) -> None:
    if value is None:
        return
    if type(value) not in (int, float):
        raise TypeError(f"{name} must be an int, a float or None")
    if not (math.isfinite(value) if type(value) is float else True) or not value > 0:
        raise ValueError(f"{name} must be greater than 0")


def _positive_int(value, name: str, nullable: bool) -> None:
    if value is None and nullable:
        return
    if type(value) is not int:
        raise TypeError(f"{name} must be an int" + (" or None" if nullable else ""))
    if value <= 0:
        raise ValueError(f"{name} must be greater than 0")


@dataclass(frozen=True, slots=True, kw_only=True)
class RiderProfile:
    """PD-PRO. Every field is required and has no default.

    - `version`: non-empty; the `version` of the `EV-PROFILE` evidence.
    - `tank_capacity_l`, `consumption_l_per_100km`: greater than 0, or None (rule 2 reports a
      missing value; nothing here fills it in).
    - `reserve_pct`: 0 < x < 100.
    - `refuel_duration_min`: an int greater than 0 (OQ-3).
    - `default_break_interval_min`, `default_break_duration_min`: an int greater than 0, or None.
    - `start_anchor`: a PlaceOption of kind `start_anchor`, or None (a code and a name only).
    """

    version: str
    tank_capacity_l: float | None
    consumption_l_per_100km: float | None
    reserve_pct: float
    refuel_duration_min: int
    default_break_interval_min: int | None
    default_break_duration_min: int | None
    start_anchor: PlaceOption | None

    def __post_init__(self) -> None:
        check_text(self.version, "RiderProfile.version")
        _positive_number_or_none(self.tank_capacity_l, "RiderProfile.tank_capacity_l")
        _positive_number_or_none(self.consumption_l_per_100km,
                                 "RiderProfile.consumption_l_per_100km")
        if type(self.reserve_pct) not in (int, float):
            raise TypeError("RiderProfile.reserve_pct must be an int or a float")
        if not 0 < self.reserve_pct < 100:  # NaN fails the comparison
            raise ValueError("RiderProfile.reserve_pct must be greater than 0 and less than 100")
        _positive_int(self.refuel_duration_min, "RiderProfile.refuel_duration_min", nullable=False)
        _positive_int(self.default_break_interval_min, "RiderProfile.default_break_interval_min",
                      nullable=True)
        _positive_int(self.default_break_duration_min, "RiderProfile.default_break_duration_min",
                      nullable=True)
        if self.start_anchor is not None:
            if type(self.start_anchor) is not PlaceOption:
                raise TypeError("RiderProfile.start_anchor must be a PlaceOption or None")
            anchor = _rebuilt(self.start_anchor)  # also CL-PLN-12: not the reserved code
            if anchor.kind != "start_anchor":
                raise ValueError("RiderProfile.start_anchor must have kind start_anchor")


def check_vocabulary_for_profile(vocabulary: PlaceVocabulary, profile: RiderProfile) -> None:
    """CL-PLN-13 (3) for a vocabulary used with a Profile (R-34-6). Checks the vocabulary again
    (PD-VOC, CL-PLN-12, CL-PLN-13), and that the start anchor (if any) is a start anchor whose
    code is not the reserved code and not a vocabulary code, and whose name is not a place name
    and not a fixed option text. Returns None; a violation is a configuration error: TypeError or
    ValueError with a fixed message. `planner.understand.interpret` calls it first; PLN-6 calls
    it before UNDERSTAND (R-34-PLN6-2)."""
    if type(vocabulary) is not PlaceVocabulary:
        raise TypeError("check_vocabulary_for_profile takes a PlaceVocabulary")
    if type(profile) is not RiderProfile:
        raise TypeError("check_vocabulary_for_profile takes a RiderProfile")
    options = _checked_options(_as_tuple(vocabulary.options, "PlaceVocabulary.options"))
    if dict(vocabulary._by_ref) != {o.ref_id: o for o in options}:
        raise ValueError("the PlaceVocabulary was changed after it was built")
    if profile.start_anchor is None:
        return
    anchor = _rebuilt(profile.start_anchor)
    if anchor.kind != "start_anchor":
        raise ValueError("RiderProfile.start_anchor must have kind start_anchor")
    codes = {o.ref_id for o in options} | {ref for o in options for ref, _ in o.entries}
    if anchor.ref_id in codes:
        raise ValueError("the start anchor's ref_id is also a vocabulary ref_id (PD-VOC)")
    if anchor.name in {o.name for o in options} or anchor.name in FIXED_OPTION_TEXTS:
        raise ValueError("the start anchor's name must differ from every place name and fixed "
                         "option text (CL-PLN-13)")
