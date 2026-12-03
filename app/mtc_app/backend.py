"""The backend seam of the page (SPEC-APP v1 BE-1 to BE-5; APP-1).

- `AppBackend` (BE-1) is what the page uses: `mode`, `readiness()`, `profile_summary()`,
  `profile_store()` (DD-ING-12), `vocabulary_names()`, `margin_basis()`,
  `new_context(request_id=..., now=...)`, `form_extras()` and `now()` (the time source of a plan,
  SS-1, and of a Profile update).
- `ProductBackend` (BE-2) is the product entry point of v1: every component is missing, so
  `readiness()` lists all seven codes of BE-3, the other methods give None, and `new_context`
  refuses with a fixed message. It reads no environment variable and no file, and makes no
  transport and no client.
- `ProfileSummary` and `profile_summary_from(header, categories, rows)` (BE-4): the coverage
  summary of a pace table. `total_km` and the trips of each category come only from
  `pace.timed_rows(rows, header["trip_ids"])`, classified with the thresholds of the header's
  `category_scheme` (the pace table's own classification); the timed segments of each category
  must equal the pace table's `n_segments`, otherwise a fixed-message ValueError. Without rows
  both values are None. Nothing of a trip but counts is kept; the `repr` shows numbers only.
- `FormExtras` (BE-5): the target route GPX reference and its label; v1's product backend gives
  None for both. No code here opens a file by a path the rider typed (FI-6).
- SPEC-CONF (CONF-5) adds to BE-1, for the backends that have them: `read_target_gpx(path_text)`
  (DD-CONF-8: a `FormExtras`, or a value without `target_gpx_ref` when the file cannot be used),
  `place_name(ref_id)` (DD-CONF-15 (7): the vocabulary's name of a road entry, or None) and
  `live_routing` (DD-CONF-9: False fixes Snapshot Mode on). The formal entry's
  `moto_copilot.product.backend.ConfiguredBackend` and the demo's backend have them. v1's
  `ProductBackend` has `read_target_gpx` (always `FormExtras(None, None)`, nothing is opened) and
  `place_name` (always None), and no `live_routing`: a backend without it keeps the Snapshot Mode
  switch of FI-1, as in v1. The page reads the three with `getattr` and a default, so a test double
  of the BE-1 seam written before CONF-5 keeps working (`form_extras()` in place of
  `read_target_gpx`).
- The history store (SPEC-ING v1 DD-ING-12; ING-3): BE-1's `profile_store()` gives the backend's
  `moto_copilot.history.store.ProfileStore`, or None (the product and the demo backend of v1 have
  none; the product entry's store is set by SPEC-CONF). `summary_from_store(store)` is BE-4 on the
  store's current pace table (`current()`), or None before the first table. `read_profile` and
  `update_profile` give the page what it shows: fixed codes and counts instead of the store's
  exceptions (`StoreBusy`, `StoreInconsistent`, `UpdateRefused`), so the page needs no handler of its
  own for them; any other exception passes through. This module is the only one of `app/` that
  imports `moto_copilot.history` (DD-ING-1); it reads no store itself: the store is the caller's.

Errors have fixed messages that name a field or a step, never a value, and leave with no chained
exception. Apart from the history store's own reading and writing (`moto_copilot.history`): no
file, no log, no environment variable (DD-APP-5).
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Protocol

from moto_copilot.history.reading import REASONS
from moto_copilot.history.store import REFUSALS, ProfileStore, StoreBusy, StoreInconsistent, UpdateRefused
from moto_copilot.pace import classify, timed_rows
from moto_copilot.planner.run import PlanContext

__all__ = [
    "COMPONENTS",
    "COMPONENT_CODES",
    "PROFILE_PROBLEMS",
    "UPDATE_REFUSALS",
    "AppBackend",
    "CategoryCoverage",
    "FormExtras",
    "ProductBackend",
    "ProfileRead",
    "ProfileSummary",
    "ProfileUpdate",
    "profile_store_of",
    "profile_summary_from",
    "read_profile",
    "summary_from_store",
    "update_profile",
]

PLUS8 = timezone(timedelta(hours=8))

# BE-3: the codes of the missing components and their display names (TX-APP-MISSING), in order.
COMPONENTS = (
    ("planner", "Planner（語言模型）的使用授權"),
    ("vocabulary", "公路與地標詞彙表"),
    ("profile", "Rider Profile 設定檔"),
    ("pace", "個人配速表"),
    ("resolver", "路線的解析"),
    ("sources", "暮光終、加油站與路況的資料來源"),
    ("rule3", "規則 3（降雨機率）的判定"),
)
COMPONENT_CODES = tuple(code for code, _ in COMPONENTS)

NOT_READY_ERROR = "new_context was called while components are missing (BE-1)"
_CATEGORIES = ("C1", "C2", "C3")
_SCHEME = re.compile(r"curv-tercile-([0-9]{1,4})-([0-9]{1,4})")
_HEX64 = re.compile(r"[0-9a-f]{64}")


def _raise(error: Exception):
    """Raise `error` with no `__cause__` and no `__context__` (also inside a caller's handler)."""
    try:
        raise error
    except Exception as same:  # noqa: BLE001 - the same object, raised again with no chain
        same.__cause__ = None
        same.__context__ = None
        same.__suppress_context__ = False
        raise same


# ================================================================ BE-5

@dataclass(frozen=True, slots=True, repr=False)
class FormExtras:
    """BE-5: `target_gpx_ref` (64 lowercase hex characters) and `target_gpx_label`, or None."""

    target_gpx_ref: str | None = None
    target_gpx_label: str | None = None

    def __post_init__(self) -> None:
        ref, label = self.target_gpx_ref, self.target_gpx_label
        if ref is not None and (type(ref) is not str or _HEX64.fullmatch(ref) is None):
            _raise(ValueError("FormExtras.target_gpx_ref must be 64 lowercase hex characters or None"))
        if label is not None and (type(label) is not str or not label):
            _raise(ValueError("FormExtras.target_gpx_label must be a non-empty str or None"))

    def __repr__(self) -> str:
        return (f"FormExtras(has_target_gpx_ref={self.target_gpx_ref is not None}, "
                f"has_target_gpx_label={self.target_gpx_label is not None})")


# ================================================================ BE-4

@dataclass(frozen=True, slots=True, repr=False)
class CategoryCoverage:
    """BE-4: one category of the pace table: its segments, the trips they come from (None
    without rows) and whether it has enough segments (`n_segments >= min_segments`)."""

    category: str
    n_segments: int
    n_trips: int | None
    sufficient: bool

    def __repr__(self) -> str:
        return (f"CategoryCoverage(category={self.category!r}, n_segments={self.n_segments}, "
                f"n_trips={self.n_trips}, sufficient={self.sufficient})")


@dataclass(frozen=True, slots=True, repr=False)
class ProfileSummary:
    """BE-4: the coverage summary of a pace table (counts only; the `repr` shows numbers only)."""

    pace_version: str
    n_trips: int
    n_segments: int
    total_km: float | None
    min_segments: int
    categories: tuple[CategoryCoverage, ...]

    def __repr__(self) -> str:
        return (f"ProfileSummary(n_trips={self.n_trips}, n_segments={self.n_segments}, "
                f"total_km={self.total_km}, min_segments={self.min_segments}, "
                f"n_categories={len(self.categories)})")


def _count(value) -> int | None:
    return value if type(value) is int and value >= 0 else None


def _check_header(header) -> tuple[str, int, list, int, tuple[int, int]]:
    if type(header) is not dict:
        _raise(TypeError("profile_summary_from takes the pace table header as a dict"))
    version, n_trips = header.get("pace_version"), _count(header.get("n_trips"))
    trip_ids, min_segments = header.get("trip_ids"), header.get("min_segments")
    if type(version) is not str or not version:
        _raise(ValueError("the pace table header needs its pace_version"))
    if n_trips is None:
        _raise(ValueError("the pace table header needs n_trips as a count"))
    if type(trip_ids) is not list or not all(type(t) is str for t in trip_ids) \
            or len(set(trip_ids)) != len(trip_ids) or len(trip_ids) != n_trips:
        _raise(ValueError("the pace table header needs trip_ids that match n_trips"))
    if type(min_segments) is not int or min_segments < 1:
        _raise(ValueError("the pace table header needs min_segments of at least 1"))
    scheme = header.get("category_scheme")
    found = _SCHEME.fullmatch(scheme) if type(scheme) is str else None
    if found is None:
        _raise(ValueError("the pace table header needs a curv-tercile category_scheme"))
    return version, n_trips, list(trip_ids), min_segments, (int(found.group(1)), int(found.group(2)))


def _category_counts(categories) -> dict[str, int]:
    if type(categories) not in (list, tuple):
        _raise(TypeError("profile_summary_from takes the pace table categories as a list"))
    counts: dict[str, int] = {}
    for record in categories:
        if type(record) is not dict:
            _raise(TypeError("every pace table category must be a dict"))
        category, n_segments = record.get("seg_category"), _count(record.get("n_segments"))
        if type(category) is not str or category not in _CATEGORIES or category in counts:
            _raise(ValueError("the pace table needs C1, C2 and C3 once each"))
        if n_segments is None:
            _raise(ValueError("every pace table category needs n_segments as a count"))
        counts[category] = n_segments
    if set(counts) != set(_CATEGORIES):
        _raise(ValueError("the pace table needs C1, C2 and C3 once each"))
    return counts


def _timed(rows, trip_ids: list) -> list[dict]:
    if type(rows) not in (list, tuple) or not all(isinstance(r, Mapping) for r in rows):
        _raise(TypeError("profile_summary_from takes the derived segment rows as a list or None"))
    timed, failed = None, False
    try:
        timed = timed_rows([dict(r) for r in rows], trip_ids)
    except Exception:  # noqa: BLE001 - the rows are not usable; nothing of the error is kept
        failed = True
    if failed:
        _raise(ValueError("the derived segment rows are not usable for the pace table (pace.timed_rows)"))
    return timed


def profile_summary_from(header, categories, rows) -> ProfileSummary:
    """BE-4 (see the module text). `rows` is the derived segment table of the pace table, or None."""
    version, n_trips, trip_ids, min_segments, (c1_max, c2_max) = _check_header(header)
    counts = _category_counts(categories)
    total_km, trips = None, {c: None for c in _CATEGORIES}
    if rows is not None:
        timed = _timed(rows, trip_ids)
        by_category: dict[str, list[dict]] = {c: [] for c in _CATEGORIES}
        for row in timed:
            by_category[classify(row["curvature_deg_per_km"], c1_max, c2_max)].append(row)
        if any(len(by_category[c]) != counts[c] for c in _CATEGORIES):
            _raise(ValueError("the timed segments of a category differ from the pace table's n_segments"))
        total_km = sum(row["length_m"] for row in timed) / 1000
        trips = {c: len({row["trip_id"] for row in by_category[c]}) for c in _CATEGORIES}
    coverage = tuple(CategoryCoverage(c, counts[c], trips[c], counts[c] >= min_segments)
                     for c in _CATEGORIES)
    return ProfileSummary(pace_version=version, n_trips=n_trips, n_segments=sum(counts.values()),
                          total_km=total_km, min_segments=min_segments, categories=coverage)


# ================================================================ the history store (DD-ING-12)

PROFILE_PROBLEMS = ("busy", "inconsistent", "internal")
"""Why `ProfileRead` has no summary: `StoreBusy`, `StoreInconsistent`, or (set by the page, which
catches any other exception, TI-APP-ERR-2) an internal error."""

UPDATE_REFUSALS = ("busy", "inconsistent") + REFUSALS
"""Why an update changed nothing: `StoreBusy`, `StoreInconsistent` or the reason of `UpdateRefused`."""


def summary_from_store(store: ProfileStore) -> ProfileSummary | None:
    """BE-4 on the store's current pace table (`current()`), or None before the first table.
    `StoreBusy` and `StoreInconsistent` pass through (fail closed: no summary)."""
    current = store.current()
    if current is None:
        return None
    return profile_summary_from(current.header, current.categories, current.rows)


@dataclass(frozen=True, slots=True, repr=False)
class ProfileRead:
    """What the Profile block shows: the summary (None: no pace table yet), or the problem that
    stopped the reading (one of `PROFILE_PROBLEMS`, and then no summary)."""

    summary: ProfileSummary | None
    problem: str | None = None

    def __post_init__(self) -> None:
        if self.problem is not None and (self.problem not in PROFILE_PROBLEMS or self.summary is not None):
            _raise(ValueError("ProfileRead takes a known problem and then no summary"))

    @property
    def pace_version(self) -> str | None:
        return self.summary.pace_version if self.summary is not None else None

    def __repr__(self) -> str:
        return f"ProfileRead(has_summary={self.summary is not None}, problem={self.problem!r})"


def read_profile(store: ProfileStore) -> ProfileRead:
    """`summary_from_store` with `StoreBusy` and `StoreInconsistent` given as problem codes."""
    problem = None
    try:
        return ProfileRead(summary_from_store(store))
    except StoreBusy:
        problem = "busy"
    except StoreInconsistent:
        problem = "inconsistent"
    return ProfileRead(None, problem)


@dataclass(frozen=True, slots=True, repr=False)
class ProfileUpdate:
    """The counts of one 「更新 Profile」 (DD-ING-9, DD-ING-12): `added`, `skipped` (every duplicate,
    those of reserved trips included), `unreadable` as (reason code, count) for each reason of
    `history.reading.REASONS` that occurred, in that order, and whether a new pace table was built.
    A refused update has its code in `refusal` (one of `UPDATE_REFUSALS`) and zero counts. Counts and
    codes only: no file name, byte, hash or trip id."""

    added: int = 0
    skipped: int = 0
    unreadable: tuple[tuple[str, int], ...] = ()
    changed: bool = False
    refusal: str | None = None

    def __post_init__(self) -> None:
        if self.refusal is not None and self.refusal not in UPDATE_REFUSALS:
            _raise(ValueError("ProfileUpdate takes a known refusal code"))
        if any(reason not in REASONS or type(n) is not int or n < 1 for reason, n in self.unreadable):
            _raise(ValueError("ProfileUpdate.unreadable takes reason codes with positive counts"))

    def __repr__(self) -> str:
        return (f"ProfileUpdate(added={self.added}, skipped={self.skipped}, "
                f"unreadable={sum(n for _, n in self.unreadable)}, changed={self.changed}, "
                f"refusal={self.refusal!r})")


def update_profile(store: ProfileStore, datas, *, now: datetime) -> ProfileUpdate:
    """`store.update(datas, now=now)` as counts; `StoreBusy`, `StoreInconsistent` and `UpdateRefused`
    are given as a refusal code (the store is not changed by a refused update, DD-ING-6, DD-ING-7).
    Any other exception passes through."""
    refusal = None
    try:
        result = store.update(datas, now=now)
    except StoreBusy:
        refusal = "busy"
    except StoreInconsistent:
        refusal = "inconsistent"
    except UpdateRefused as refused:
        refusal = refused.reason
    if refusal is not None:
        return ProfileUpdate(refusal=refusal)
    unreadable = tuple((reason, result.unreadable[reason]) for reason in REASONS if result.unreadable[reason])
    return ProfileUpdate(added=result.added, skipped=result.skipped, unreadable=unreadable,
                         changed=result.pace_version is not None)


def profile_store_of(backend) -> ProfileStore | None:
    """BE-1's `profile_store()` of `backend`; a backend that predates it (a test double of the BE-1
    seam written before ING-3) has no store."""
    method = getattr(backend, "profile_store", None)
    return None if method is None else method()


# ================================================================ BE-1, BE-2

class AppBackend(Protocol):
    """BE-1: what the page uses (see the module text)."""

    mode: str

    def readiness(self) -> tuple[str, ...]: ...

    def profile_summary(self) -> ProfileSummary | None: ...

    def profile_store(self) -> ProfileStore | None: ...

    def vocabulary_names(self) -> tuple[str, ...] | None: ...

    def margin_basis(self) -> str | None: ...

    def new_context(self, *, request_id: str, now: datetime) -> PlanContext: ...

    def form_extras(self) -> FormExtras: ...

    def now(self) -> datetime: ...


class ProductBackend:
    """BE-2: the product entry point of v1. Every component of BE-3 is missing; nothing is read,
    nothing is made. W-APP-CONF replaces these fixed values with the components' providers."""

    __slots__ = ()
    mode = "product"

    def readiness(self) -> tuple[str, ...]:
        return COMPONENT_CODES

    def profile_summary(self) -> None:
        return None

    def profile_store(self) -> None:
        """DD-ING-12 (1): no history store in v1 (its location is set by SPEC-CONF, CONF-1)."""
        return None

    def vocabulary_names(self) -> None:
        return None

    def margin_basis(self) -> None:
        return None

    def form_extras(self) -> FormExtras:
        return FormExtras(None, None)

    def read_target_gpx(self, path_text) -> FormExtras:
        """CONF-5 default: v1 opens no file (FI-6); the plan stops at `readiness()` anyway."""
        return FormExtras(None, None)

    def place_name(self, ref_id) -> None:
        """CONF-5 default: v1 has no vocabulary."""
        return None

    def new_context(self, *, request_id: str, now: datetime) -> PlanContext:
        _raise(RuntimeError(NOT_READY_ERROR))

    def now(self) -> datetime:
        return datetime.now(PLUS8)

    def __repr__(self) -> str:
        return "ProductBackend()"
