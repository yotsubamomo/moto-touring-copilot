"""Rider Profile and the place vocabulary (SPEC-PLN v1 PD-PRO, PD-VOC; PLN-2).

`RiderProfile` holds the rider's settings for one planning run. It has no program defaults: the
reserve, the refuel duration and the default break settings are what the rider wrote in the
profile file (the file's format and reading belong to G-APP / G-RREQ; nothing here reads a file).
A missing default break setting stays `None`; the planner then asks for it (CQ-7) and does not
replace it with a value of its own.

`PlaceVocabulary` is the list of public places the Planner may name (PD-VOC). It holds codes,
names, aliases and the entries of roads; it holds no coordinates. Its content comes from G-KB /
G-RREQ; the tests use invented public-style names.

Every object is a frozen dataclass checked when it is built. Errors are TypeError or ValueError
with a fixed message that names the field and never its value, and carry no chained exception
(DD-CON-2). This module works in memory only: no file, no log, no environment variable (DD-PLN-4).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from types import MappingProxyType

__all__ = [
    "PLACE_OPTION_KINDS",
    "VOCABULARY_KINDS",
    "PlaceOption",
    "PlaceVocabulary",
    "RiderProfile",
]

PLACE_OPTION_KINDS = ("start_anchor", "landmark", "road")
"""PlaceOption `kind`: `start_anchor` only for the Profile's start anchor (PD-PRO)."""

VOCABULARY_KINDS = ("landmark", "road")
"""The kinds a PlaceVocabulary option may have (PD-VOC)."""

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
        check_ref_id(self.ref_id, "PlaceOption.ref_id")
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
            entries.append((check_ref_id(pair[0], "PlaceOption.entries ref_id"),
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


@dataclass(frozen=True, slots=True)
class PlaceVocabulary:
    """PD-VOC: the places the Planner sees, in a fixed order. Every `ref_id` (options and road
    entries) is unique; the Profile's start anchor must not reuse one of them either (checked
    where both are known, `planner.understand.interpret`)."""

    options: tuple[PlaceOption, ...]
    _by_ref: MappingProxyType = field(init=False, repr=False, compare=False)
    _entry_refs: frozenset = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        options = _as_tuple(self.options, "PlaceVocabulary.options")
        seen: set[str] = set()
        by_ref: dict[str, PlaceOption] = {}
        entry_refs: set[str] = set()
        for option in options:
            if type(option) is not PlaceOption:
                raise TypeError("PlaceVocabulary.options items must be PlaceOption")
            if option.kind not in VOCABULARY_KINDS:
                raise ValueError("PlaceVocabulary.options items must be landmark or road")
            refs = [option.ref_id] + [ref for ref, _ in option.entries]
            for ref in refs:
                if ref in seen:
                    raise ValueError("PlaceVocabulary ref_id values must be unique")
                seen.add(ref)
            by_ref[option.ref_id] = option
            entry_refs.update(ref for ref, _ in option.entries)
        object.__setattr__(self, "options", options)
        object.__setattr__(self, "_by_ref", MappingProxyType(by_ref))
        object.__setattr__(self, "_entry_refs", frozenset(entry_refs))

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
            if self.start_anchor.kind != "start_anchor":
                raise ValueError("RiderProfile.start_anchor must have kind start_anchor")
