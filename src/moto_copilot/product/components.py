"""The components of the formal entry and their readiness (SPEC-CONF DD-CONF-4 to DD-CONF-6; CONF-1).

`load_components(config, *, now)` reads, in this order, what an `AppConfig` names. Each item that
fails is only not ready: no exception leaves, nothing of it is kept, and the other items go on.

- `profile`: the Rider Profile file (`files.load_rider_profile`).
- `vocabulary`: `kb.vocabulary.load_vocabulary`, checked against the Profile with
  `planner.profile.check_vocabulary_for_profile` (CL-PLN-13 (3)) when the Profile could be read;
  a mismatch makes the vocabulary (not the Profile) not ready.
- `knowledge`: `kb.store.load_kb` when the configuration names one; a failure is the code
  `knowledge`. A null `knowledge` gives `knowledge is None` and is not missing (DD-KB-6).
- `pace`: `history.store.ProfileStore.open(profile_store)` and `current()`. No table (`None`),
  `StoreBusy`, `StoreInconsistent` or a store that cannot be opened -> not ready. The current table
  must be a `user-` table, and its summary must be computable (`pace_summary_from`, the same rules as
  `mtc_app.backend.profile_summary_from`, BE-4: a `category_scheme` other than
  `curv-tercile-<c1>-<c2>` is refused, R-39-CONF-1); any refusal -> not ready. Unlike every other
  item, `pace` is checked again on each `readiness()` (a Profile update must show, CR-P6).
- `resolver`: the route snapshot folder opens as a `routing.SnapshotStore` and the anchor file is
  valid (`files.load_anchors`).
- `sources`: the dusk table (`sources.dusk.read_table`), the tracked fuel-station snapshot of this
  package (`sources/snapshots/stations-cpc-20261128.json`, read by `sources.stations.load_snapshot`
  on its bytes, which is what `read_snapshot` does) and, when the configuration names one, the road
  event scenario (`sources.road_events.parse_scenario`).
- `rule3`: the forecast snapshot (`sources.forecast.read_snapshot`), which must be a `township`
  snapshot, and the township file (`routes.towns.load_town_areas`).
- `planner`: the configuration's `planner` is not null and `ANTHROPIC_API_KEY` is set in the
  environment. Only whether it is non-empty is looked at: the value is not kept, returned, shown or
  logged, and no other environment variable is read.

`readiness()` gives the codes that are not ready in the order of BE-3 (`planner`, `vocabulary`,
`profile`, `pace`, `resolver`, `sources`, `rule3`), then `knowledge`. `pace_inputs()` gives the
`PaceInputs` of a plan (DD-CONF-5): the store's current table and the tracks of its trips; the tracks
are kept in memory, keyed by `pace_version`. If the table is not ready, the store is busy or
inconsistent, or the version is not the one the last readiness check saw, it raises a fixed-message
`RuntimeError` (fail closed: no plan with an old table). `vocabulary_names()`, `place_name(ref_id)`,
`margin_basis()` and `profile_summary()` give what BE-1 shows.

Nothing here writes a file, makes a network request or writes a log. Errors and `repr`s carry no
path, coordinate, name, setting value or key; `Components`' `repr` shows counts only.
"""
from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from ..history.store import ProfileStore
from ..kb.store import KnowledgeBase, load_kb
from ..kb.vocabulary import LoadedVocabulary, load_vocabulary
from ..pace import classify, timed_rows
from ..planner.profile import PlaceVocabulary, RiderProfile, check_vocabulary_for_profile
from ..planner.types import PaceInputs
from ..routes.towns import TownAreas, load_town_areas
from ..routing import SnapshotStore
from ..sources import dusk as _dusk
from ..sources import forecast as _forecast
from ..sources import road_events as _road_events
from ..sources import stations as _stations
from .config import AppConfig
from .files import Anchors, load_anchors, load_rider_profile

__all__ = [
    "API_KEY_NAME",
    "COMPONENT_CODES",
    "PACE_CHANGED",
    "PACE_NOT_READY",
    "STATIONS_SNAPSHOT_NAME",
    "Components",
    "PaceCategory",
    "PaceSummary",
    "load_components",
    "pace_summary_from",
    "stations_snapshot_path",
]

COMPONENT_CODES = ("planner", "vocabulary", "profile", "pace", "resolver", "sources", "rule3",
                   "knowledge")
"""BE-3's seven codes in their order, then `knowledge` (DD-CONF-4)."""

API_KEY_NAME = "ANTHROPIC_API_KEY"
STATIONS_SNAPSHOT_NAME = "stations-cpc-20261128.json"

PACE_NOT_READY = "the pace table is not ready (DD-CONF-5)"
PACE_CHANGED = "the pace table changed or could not be read after the readiness check (DD-CONF-5)"

_CATEGORIES = ("C1", "C2", "C3")
_SCHEME = re.compile(r"curv-tercile-([0-9]{1,4})-([0-9]{1,4})")
_USER_PREFIX = "user-"


def stations_snapshot_path() -> Path:
    """The tracked fuel-station snapshot inside this package (DD-CONF-4)."""
    return Path(_stations.__file__).with_name("snapshots") / STATIONS_SNAPSHOT_NAME


# ================================================================ the pace summary (BE-4, R-39-CONF-1)

@dataclass(frozen=True, slots=True, repr=False)
class PaceCategory:
    """One category of the pace table: its segments, the trips they come from (None without rows)
    and whether it has enough segments (`n_segments >= min_segments`). The fields of BE-4's
    `CategoryCoverage`."""

    category: str
    n_segments: int
    n_trips: int | None
    sufficient: bool

    def __repr__(self) -> str:
        return (f"PaceCategory(category={self.category!r}, n_segments={self.n_segments}, "
                f"n_trips={self.n_trips}, sufficient={self.sufficient})")


@dataclass(frozen=True, slots=True, repr=False)
class PaceSummary:
    """The coverage summary of a pace table, with the fields of BE-4's `ProfileSummary` (counts only;
    the `repr` shows numbers only)."""

    pace_version: str
    n_trips: int
    n_segments: int
    total_km: float | None
    min_segments: int
    categories: tuple[PaceCategory, ...]

    def __repr__(self) -> str:
        return (f"PaceSummary(n_trips={self.n_trips}, n_segments={self.n_segments}, "
                f"total_km={self.total_km}, min_segments={self.min_segments}, "
                f"n_categories={len(self.categories)})")


class _Refused(Exception):
    """Internal: the pace table cannot be summarised."""


def _count(value) -> int | None:
    return value if type(value) is int and value >= 0 else None


def _summary_header(header) -> tuple[str, int, list, int, tuple[int, int]]:
    if type(header) is not dict:
        raise _Refused
    version, n_trips = header.get("pace_version"), _count(header.get("n_trips"))
    trip_ids, min_segments = header.get("trip_ids"), header.get("min_segments")
    if type(version) is not str or not version or n_trips is None:
        raise _Refused
    if type(trip_ids) is not list or not all(type(t) is str for t in trip_ids) \
            or len(set(trip_ids)) != len(trip_ids) or len(trip_ids) != n_trips:
        raise _Refused
    if type(min_segments) is not int or min_segments < 1:
        raise _Refused
    scheme = header.get("category_scheme")
    found = _SCHEME.fullmatch(scheme) if type(scheme) is str else None
    if found is None:
        raise _Refused
    return version, n_trips, list(trip_ids), min_segments, (int(found.group(1)), int(found.group(2)))


def _summary_counts(categories) -> dict[str, int]:
    if type(categories) not in (list, tuple):
        raise _Refused
    counts: dict[str, int] = {}
    for record in categories:
        if type(record) is not dict:
            raise _Refused
        category, n_segments = record.get("seg_category"), _count(record.get("n_segments"))
        if type(category) is not str or category not in _CATEGORIES or category in counts or n_segments is None:
            raise _Refused
        counts[category] = n_segments
    if set(counts) != set(_CATEGORIES):
        raise _Refused
    return counts


def _summary(header, categories, rows) -> PaceSummary:
    version, n_trips, trip_ids, min_segments, (c1_max, c2_max) = _summary_header(header)
    counts = _summary_counts(categories)
    total_km, trips = None, {c: None for c in _CATEGORIES}
    if rows is not None:
        if type(rows) not in (list, tuple) or not all(isinstance(r, Mapping) for r in rows):
            raise _Refused
        timed = timed_rows([dict(r) for r in rows], trip_ids)
        by_category: dict[str, list[dict]] = {c: [] for c in _CATEGORIES}
        for row in timed:
            by_category[classify(row["curvature_deg_per_km"], c1_max, c2_max)].append(row)
        if any(len(by_category[c]) != counts[c] for c in _CATEGORIES):
            raise _Refused
        total_km = sum(row["length_m"] for row in timed) / 1000
        trips = {c: len({row["trip_id"] for row in by_category[c]}) for c in _CATEGORIES}
    coverage = tuple(PaceCategory(c, counts[c], trips[c], counts[c] >= min_segments) for c in _CATEGORIES)
    return PaceSummary(pace_version=version, n_trips=n_trips, n_segments=sum(counts.values()),
                       total_km=total_km, min_segments=min_segments, categories=coverage)


def pace_summary_from(header, categories, rows) -> PaceSummary:
    """The coverage summary of a pace table by the rules of BE-4 (`mtc_app.backend.
    profile_summary_from`, which the product may not import, DD-CONF-1): the same checks of the
    header (only `curv-tercile-<c1>-<c2>`, R-39-CONF-1), of the categories and, with rows, of the
    timed segments of each category. Any refusal is a fixed-message `ValueError` with no chained
    exception."""
    summary, refused = None, False
    try:
        summary = _summary(header, categories, rows)
    except Exception:  # noqa: BLE001 - any refusal is the same fixed error; nothing of it is kept
        refused = True
    if refused:
        raise ValueError("the pace table cannot be summarised (BE-4, R-39-CONF-1)")
    return summary


# ================================================================ reading

def _read_bytes(path: Path) -> bytes:
    with open(path, "rb") as handle:
        return handle.read()


def _check_now(now) -> datetime:
    if type(now) is not datetime or now.tzinfo is None or now.utcoffset() is None:
        raise TypeError("load_components takes now as a timezone-aware datetime")
    return now


def _key_present() -> bool:
    """Whether `ANTHROPIC_API_KEY` is non-empty. The value is only tested, never kept."""
    return bool(os.environ.get(API_KEY_NAME))


class Components:
    """DD-CONF-4 (see the module text). Built by `load_components`."""

    __slots__ = ("config", "loaded_at", "profile", "loaded_vocabulary", "vocabulary", "knowledge",
                 "anchors", "snapshot_store", "dusk_table", "stations_snapshot", "stations_sha256",
                 "road_events", "forecast", "town_areas", "store", "_fixed", "_pace_header", "_tracks")

    def __init__(self, config: AppConfig, now: datetime, *, _token=None) -> None:
        if _token is not _TOKEN:
            raise TypeError("use load_components")
        self.config = config
        self.loaded_at = now
        self.profile: RiderProfile | None = None
        self.loaded_vocabulary: LoadedVocabulary | None = None
        self.vocabulary: PlaceVocabulary | None = None
        self.knowledge: KnowledgeBase | None = None
        self.anchors: Anchors | None = None
        self.snapshot_store: SnapshotStore | None = None
        self.dusk_table = None
        self.stations_snapshot: dict | None = None
        self.stations_sha256: str | None = None
        self.road_events = None
        self.forecast = None
        self.town_areas: TownAreas | None = None
        self.store: ProfileStore | None = None
        self._fixed: dict[str, bool] = {}
        self._pace_header: dict | None = None
        self._tracks: dict = {}

    def __repr__(self) -> str:
        ready = sum(1 for code in COMPONENT_CODES if code != "pace" and self._fixed.get(code))
        ready += 1 if self._pace_header is not None else 0
        return f"Components(ready={ready}, missing={len(COMPONENT_CODES) - ready})"

    # ---------------------------------------------------------------- loading (each item alone)

    def _load_profile(self) -> bool:
        self.profile = load_rider_profile(_read_bytes(self.config.rider_profile))
        return True

    def _load_vocabulary(self) -> bool:
        loaded = load_vocabulary(_read_bytes(self.config.vocabulary))
        if self.profile is not None:
            check_vocabulary_for_profile(loaded.vocabulary, self.profile)
        self.loaded_vocabulary, self.vocabulary = loaded, loaded.vocabulary
        return True

    def _load_knowledge(self) -> bool:
        if self.config.knowledge is not None:
            self.knowledge = load_kb(_read_bytes(self.config.knowledge))
        return True

    def _load_resolver(self) -> bool:
        snapshot_store = SnapshotStore(self.config.route_snapshots)
        anchors = load_anchors(_read_bytes(self.config.anchors))
        self.snapshot_store, self.anchors = snapshot_store, anchors
        return True

    def _load_sources(self) -> bool:
        table = _dusk.read_table(self.config.dusk)
        raw = _read_bytes(stations_snapshot_path())
        stations = _stations.load_snapshot(raw)
        scenario = None
        if self.config.road_events is not None:
            scenario = _road_events.parse_scenario(_read_bytes(self.config.road_events))
        self.dusk_table, self.stations_snapshot = table, stations
        self.stations_sha256 = hashlib.sha256(raw).hexdigest()
        self.road_events = scenario
        return True

    def _load_rule3(self) -> bool:
        snapshot = _forecast.read_snapshot(self.config.forecast)
        if not snapshot.for_rule3:
            return False
        areas = load_town_areas(_read_bytes(self.config.town_areas))
        self.forecast, self.town_areas = snapshot, areas
        return True

    def _load_planner(self) -> bool:
        return self.config.planner is not None and _key_present()

    def _load(self) -> None:
        steps = (("profile", self._load_profile), ("vocabulary", self._load_vocabulary),
                 ("knowledge", self._load_knowledge), ("resolver", self._load_resolver),
                 ("sources", self._load_sources), ("rule3", self._load_rule3),
                 ("planner", self._load_planner))
        for code, step in steps:
            ready = False
            try:
                ready = step() is True
            except Exception:  # noqa: BLE001 - the item is not ready; nothing of the error is kept
                ready = False
            self._fixed[code] = ready
        self._check_pace()

    # ---------------------------------------------------------------- pace (checked each time)

    def _check_pace(self) -> None:
        store, header = None, None
        try:
            store = ProfileStore.open(self.config.profile_store)
        except Exception:  # noqa: BLE001 - the store cannot be opened: pace is not ready
            store = None
        if store is not None:
            try:
                current = store.current()
                if current is not None:
                    version = current.header.get("pace_version")
                    if type(version) is str and version.startswith(_USER_PREFIX):
                        pace_summary_from(current.header, current.categories, current.rows)
                        header = current.header
            except Exception:  # noqa: BLE001 - busy, inconsistent or refused: pace is not ready
                header = None
        self.store, self._pace_header = store, header

    def readiness(self) -> tuple[str, ...]:
        """The codes that are not ready, in the order of `COMPONENT_CODES`; `pace` is checked again."""
        self._check_pace()
        return tuple(code for code in COMPONENT_CODES
                     if not (self._pace_header is not None if code == "pace" else self._fixed.get(code)))

    # ---------------------------------------------------------------- DD-CONF-5

    def _pace_failure(self) -> RuntimeError:
        return RuntimeError(PACE_CHANGED)

    def pace_inputs(self) -> PaceInputs:
        """The `PaceInputs` of a plan (DD-CONF-5): the current table, which must be the one the last
        readiness check saw, and the tracks of its trips (kept in memory by `pace_version`)."""
        expected = self._pace_header
        if expected is None or self.store is None:
            raise RuntimeError(PACE_NOT_READY)
        version = expected["pace_version"]
        current, failed = None, False
        try:
            current = self.store.current()
        except Exception:  # noqa: BLE001 - busy or inconsistent: fail closed
            failed = True
        if failed or current is None or current.header.get("pace_version") != version:
            raise self._pace_failure()
        tracks = self._tracks.get(version)
        if tracks is None:
            failed = False
            try:
                tracks = self.store.tracks(current.header["trip_ids"])
                again = self.store.current()
                failed = again is None or again.header.get("pace_version") != version
            except Exception:  # noqa: BLE001 - changed in between, busy or inconsistent: fail closed
                failed = True
            if failed:
                raise self._pace_failure()
            self._tracks.clear()
            self._tracks[version] = tracks
        return PaceInputs(current.header, current.categories, tracks)

    # ---------------------------------------------------------------- what BE-1 shows

    def vocabulary_names(self) -> tuple[str, ...] | None:
        """The names of the vocabulary's places, in vocabulary order, or None when it is not ready."""
        if not self._fixed.get("vocabulary") or self.vocabulary is None:
            return None
        return tuple(option.name for option in self.vocabulary.options)

    def place_name(self, ref_id) -> str | None:
        """The vocabulary's name of `ref_id` (a place or a road entry), or None."""
        if not self._fixed.get("vocabulary") or self.vocabulary is None or type(ref_id) is not str:
            return None
        option = self.vocabulary.get(ref_id)
        if option is not None:
            return option.name
        for candidate in self.vocabulary.options:
            name = candidate.entry_name(ref_id)
            if name is not None:
                return name
        return None

    def margin_basis(self) -> str | None:
        """The `margin_basis` of the pace table the last readiness check saw, or None."""
        header = self._pace_header
        value = header.get("margin_basis") if header is not None else None
        return value if type(value) is str else None

    def profile_summary(self) -> PaceSummary | None:
        """The summary of the store's current table (`summary_from_store` of BE-4 on the product's
        side), or None without a store or a table. `StoreBusy` and `StoreInconsistent` pass through
        (fail closed: no summary)."""
        if self.store is None:
            return None
        current = self.store.current()
        if current is None:
            return None
        return pace_summary_from(current.header, current.categories, current.rows)


_TOKEN = object()


def load_components(config: AppConfig, *, now: datetime) -> Components:
    """Read every component the configuration names (DD-CONF-4; see the module text). `now` is the
    time of the reading (an aware datetime); no readiness rule depends on it."""
    if type(config) is not AppConfig:
        raise TypeError("load_components takes an AppConfig")
    components = Components(config, _check_now(now), _token=_TOKEN)
    components._load()
    return components
