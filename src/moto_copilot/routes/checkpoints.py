"""Checkpoints and the route catalog of one adopted route (SPEC-RTE RTE-2: RC-1 to RC-4, FP-1 to FP-7,
WP-1 to WP-4, CN-1 to CN-4, DD-RTE-2, DD-RTE-3).

`build_catalog` cuts the route with RTE-1 (`segment_route`), projects the fuel stations and the
waypoints onto segment boundaries, adds `start`, `end` and (round trip) `turnaround`, numbers the
checkpoints in travel order, writes the route record with its `catalog_version`, checks the three
contract 2 record lists with `validate_route_catalog` and returns them as a `RouteCatalog`, together
with the `station_snapshot_version` it was built from.

Inputs given by the caller:

- `stations` (FP-1; required, no default): a list or tuple of mappings, one per station, with the
  keys `station_ref` (non-empty string, unique in the list), `name` (non-empty string or None),
  `lat`, `lon` (finite numbers, -90 .. 90 and -180 .. 180) and `on_freeway` (a bool). Only these
  five keys are looked up; any other key (opening hours, brand, address) is never read. One broken
  station (a missing key, a wrong type, a duplicate `station_ref`) makes the whole build fail; it is
  never skipped. An empty list means the snapshot has no station: no `fuel_station` checkpoint.
- `station_snapshot_version` (RC-4): a non-empty string naming the station snapshot. It is part of
  the `catalog_version` scope and is kept on the result; contract 2 has no field for it.
- `waypoints` (WP-1): for a `routing` route, a mapping whose keys are exactly the route's leg
  directions (`outbound`; `outbound` and `return` for a round trip), each a list or tuple of
  mappings with `name` (non-empty string), `lat` and `lon`, in the order the requests of that
  direction were sent (the return list is the caller's, not derived from the outbound one). A
  `target_gpx` route has no waypoints: anything but None is an error.
- `name` (RC-2): for a `routing` route, a non-empty string; a `target_gpx` route is always named
  `目標路線 GPX` and a name given by the caller is an error (no file name can reach the catalog).

Rules (SPEC-RTE sections 4.3 to 4.6):

- FP-2: a station with `on_freeway = True` gives no checkpoint, however close it is.
- FP-3: per leg, `routing.adoption.nearest_on_shape` gives the station's distance d to the leg's
  polyline and the along-leg distance s of the nearest point; d <= 200 m (200 m included) makes the
  station lie along that leg.
- FP-4 (and WP-3): the checkpoint goes to the leg's segment boundary b_j (unrounded, from RTE-1)
  with the smallest |s - b_j|; on a tie, the later boundary. `after_seg_count` is the leg's first
  `seg_index` plus j, so a leg's start and end can carry a checkpoint.
- FP-5: at most one checkpoint per station and leg; a station along both legs of a round trip has
  one in each, same `station_ref`, different `checkpoint_id`.
- WP-2: a waypoint more than 200 m from its leg, or waypoints whose s is not strictly increasing in
  list order, are an error (no skipping, no reordering). WP-4: a waypoint that maps to the route's
  start or end keeps that position.
- CN-1 to CN-4: travel order is `after_seg_count`, then at the same boundary: start, the outbound
  leg's checkpoints, turnaround, the return leg's checkpoints, end; inside one leg and boundary the
  fuel stations (by s, then `station_ref`) come before the waypoints (in input order). Checkpoints
  are numbered `<route_id>-CP01` on, three digits from 100; more than 999 checkpoints is an error.
  The result does not depend on the order of the station list.
- RC-3: `catalog_version` is `cat-` and the first 10 hex digits of `sha256_hex` of
  {"builder": "rte-1", "route": the route record without catalog_version, "route_segments",
  "checkpoints", "station_snapshot_version"} (SPEC-001 section 2 canonical JSON).

What the settings mean (FP-7): the 200 m distance and the nearest-boundary mapping are MVP settings
that have not been checked against real stations or real routes. Known limits: a station within
200 m on the other side of a divided road or on a parallel road counts as along the route; a leg
that passes the same station twice gets one checkpoint, at the nearest point (FP-5); whether a
station is a freeway service-area station comes from the station data's own field, and this module
does not check it against any other source.

Failures: every failure raises before anything is returned; there is no partial catalog. Problems
with the caller's stations, waypoints, name and versions raise `CatalogError` with a fixed reason
code. The route and the category scheme are checked by RTE-1 on this module's own plain copy of
them, so their problems raise `SegmentingError` (RTE-1's own reasons) and nothing of the caller's
code runs inside it. An exception raised by an object the caller supplied (the route, a string, the
station list, a station, the waypoint mapping, a waypoint list or a waypoint) while it is read or
checked is replaced by a `CatalogError` with a fixed reason (CL-RTE-1, CL-RTE-4), whatever its type:
a `CatalogError` or `SegmentingError` raised by the caller's code is replaced too. Errors carry no
chain (`__cause__` and `__context__` are `None`), also when the caller calls this module while it is
handling another exception. Exceptions that are not `Exception` subclasses (for example
`KeyboardInterrupt`) pass. Whether a station or waypoint has a field is decided by `key in record`;
a missing field is an error, and an exception that the caller's mapping handles internally cannot
be observed (CL-RTE-3). Whether a value is a mapping, a list, a string or a number is decided from
its type, not from its `__class__` attribute, so none of the caller's code runs for that decision.

Privacy (DD-RTE-3): a route may start next to the rider's home. This module opens no file, sends no
request and does not log. Error messages carry only a fixed reason (never a coordinate, a station
or waypoint value, a name or a path); a `SegmentingError` carries at most the `route_id`, the leg
direction and the `seg_index`. The catalog itself carries the segment end coordinates (contract 2);
whether it is kept is the caller's choice. The `repr` of a `RouteCatalog` shows no coordinate.
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from ..contracts import validate_route_catalog
from ..ingest.geometry import GeoPoint
from ..routing import AdoptedLeg, AdoptedRoute, sha256_hex
from ..routing.adoption import nearest_on_shape
from .segmenting import SegmentedRoute, SegmentingError, segment_route

ALONG_ROUTE_M = 200.0              # FP-3 / WP-2: within this distance of a leg's polyline (included)
MAX_CHECKPOINTS = 999              # CN-4: CP01 .. CP999
TARGET_GPX_NAME = "目標路線 GPX"   # RC-2
CATALOG_BUILDER = "rte-1"          # RC-3: the `builder` value of the catalog_version scope
CATALOG_VERSION_PREFIX = "cat-"    # RC-3

# Reason codes carried by CatalogError (fixed strings; never a coordinate or a caller's value).
INVALID_ROUTE = "invalid_route"
INVALID_CATEGORY_SCHEME = "invalid_category_scheme"
UNSEGMENTABLE_ROUTE = "unsegmentable_route"
INVALID_NAME = "invalid_name"
NAME_NOT_ALLOWED = "name_not_allowed"
INVALID_STATION_SNAPSHOT_VERSION = "invalid_station_snapshot_version"
INVALID_STATIONS = "invalid_stations"
INVALID_STATION = "invalid_station"
DUPLICATE_STATION_REF = "duplicate_station_ref"
INVALID_WAYPOINTS = "invalid_waypoints"
WAYPOINTS_NOT_ALLOWED = "waypoints_not_allowed"
WAYPOINTS_DO_NOT_MATCH_LEGS = "waypoints_do_not_match_legs"
INVALID_WAYPOINT = "invalid_waypoint"
WAYPOINT_OFF_ROUTE = "waypoint_off_route"
WAYPOINTS_OUT_OF_ORDER = "waypoints_out_of_order"
TOO_MANY_CHECKPOINTS = "too_many_checkpoints"
INVALID_CATALOG = "invalid_catalog"
SELF_CHECK_FAILED = "self_check_failed"

_STATION_FIELDS = ("station_ref", "name", "lat", "lon", "on_freeway")  # FP-1
_WAYPOINT_FIELDS = ("name", "lat", "lon")                               # WP-1

# CN-2: the order of the checkpoints that share one after_seg_count.
_PHASE = {"start": 0, "outbound": 1, "turnaround": 2, "return": 3, "end": 4}
_KIND_RANK = {"fuel_station": 0, "waypoint": 1}                         # CN-3

_MISSING = object()


class CatalogError(ValueError):
    """Input from which no route catalog can be built. `reason` is a fixed code."""

    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


@dataclass(frozen=True, repr=False)
class RouteCatalog:
    """The contract 2 records of one route (RC-1 to RC-4, CN-1 to CN-4).

    `route` is the route record, `route_segments` the route segment records in `seg_index` order and
    `checkpoints` the checkpoint records in travel order; they are fresh dicts, not shared with RTE-1.
    `station_snapshot_version` is the caller's station snapshot version (RC-4). The records hold the
    segment end coordinates; the `repr` does not.
    """

    route: dict
    route_segments: tuple[dict, ...]
    checkpoints: tuple[dict, ...]
    station_snapshot_version: str

    @property
    def catalog_version(self) -> str:
        return self.route["catalog_version"]

    def __repr__(self) -> str:
        return (f"RouteCatalog(route_id={self.route['route_id']!r}, n_segments={len(self.route_segments)}, "
                f"n_checkpoints={len(self.checkpoints)}, catalog_version={self.route['catalog_version']!r})")


def _detached(error: Exception) -> Exception:
    """The module's own error with no chain: `__cause__` and `__context__` cleared.

    An error raised while the caller of `build_catalog` is already handling another exception gets
    that exception as its `__context__` when it is raised. `build_catalog` clears both fields and
    re-raises the same object inside the handler for that object, where Python does not set
    `__context__` again, so the caller's exception never travels with it.
    """
    error.__cause__ = None
    error.__context__ = None
    error.__suppress_context__ = False
    return error


# --- reading what the caller supplied (CL-RTE-1) -------------------------------------------------
# Every operation on an object the caller supplied runs inside `_call`, through a reader that only
# performs those operations and returns plain values: a reader never raises an error of this
# module. So every exception `_call` catches comes from the caller's objects, whatever its type
# (CatalogError, SegmentingError and their subclasses included), and is replaced. The module's own
# checks run on the plain values afterwards, outside `_call`.
#
# Kinds are decided from `type(value)` (`_is`), never with `isinstance(value, ...)`: `isinstance`
# reads the object's own `__class__`, which a caller's object can override, and Python's built-in
# check quietly treats an AttributeError raised there as "not of that kind". Deciding from the type
# runs none of the caller's code, so whether a value is, say, a string cannot depend on which
# exception a caller's object raises (CL-RTE-4).

def _call(reason: str, detail: str, reader, *args):
    """`reader(*args)`; any `Exception` it raises becomes CatalogError(reason, detail).

    The replacement is always a new CatalogError of exactly that type, with the stage's fixed reason
    and detail; nothing of the caught exception (its type, reason, message, attributes or chain) is
    kept. It is raised after the `except` block has ended, so it does not get the caught exception
    as its context. `BaseException`s that are not `Exception`s are not caught.
    """
    failed = False
    try:
        result = reader(*args)
    except Exception:
        failed = True
    if failed:
        raise CatalogError(reason, detail)
    return result


def _is(value: object, kinds) -> bool:
    """Is the type of `value` one of `kinds` or a subclass of one? Reads `type(value)` only."""
    return issubclass(type(value), kinds)


def _plain_value(value: object) -> tuple[str, object]:
    """Reader: a tagged plain copy: ("none", None), ("bool", bool), ("int", int), ("float", float),
    ("str", str) or ("other", None). A bool is never an int here. The copies are made with the
    built-in methods (`int.__int__`, `float.__float__`, `str.__str__`), not the value's own."""
    if value is None:
        return "none", None
    if type(value) is bool:
        return "bool", value is True
    if _is(value, int):
        return "int", int.__int__(value)
    if _is(value, float):
        return "float", float.__float__(value)
    if _is(value, str):
        return "str", str.__str__(value)
    return "other", None


def _plain_text(value: object) -> str | None:
    """Reader: a plain copy of a string, or None when it is not a string."""
    return str.__str__(value) if _is(value, str) else None


def _plain_items(items: object) -> list | None:
    """Reader: the items of a list or tuple as a new list; None for anything else."""
    if _is(items, (list, tuple)):
        return list(items)
    return None


def _plain_record(record: object, fields: tuple[str, ...]) -> tuple | None:
    """Reader: the tagged plain value of each field of a mapping (_MISSING when `field in record` is
    False); None when it is not a mapping. Only `in` and `[]` with these keys are used."""
    if not _is(record, Mapping):
        return None
    out = []
    for field in fields:
        if field in record:
            out.append(_plain_value(record[field]))
        else:
            out.append(_MISSING)
    return tuple(out)


def _plain_waypoint_lists(waypoints: object, directions: tuple[str, ...]):
    """Reader: (number of keys, {direction: the caller's list or _MISSING}) of a mapping; None when
    it is not a mapping. Only `len`, `in` and `[]` with the route's directions are used."""
    if not _is(waypoints, Mapping):
        return None
    size = len(waypoints)
    lists = {}
    for direction in directions:
        lists[direction] = waypoints[direction] if direction in waypoints else _MISSING
    return size, lists


def _plain_number(value: object):
    """Reader: a GeoPoint coordinate as a plain float; None when it is not a number (a bool is not);
    an int far out of range becomes infinity, which RTE-1 rejects."""
    kind, plain = _plain_value(value)
    if kind == "float":
        return plain
    if kind == "int":
        return float(plain) if -1000 <= plain <= 1000 else math.inf
    return None


def _plain_route(route: object):
    """Reader: the fields of an AdoptedRoute that RTE-1 and RC-1 use, as plain values (None where a
    value is not of the expected kind, so RTE-1 rejects it); None when it is not an AdoptedRoute."""
    if not _is(route, AdoptedRoute):
        return None
    legs = route.legs
    plain_legs = None
    if _is(legs, (tuple, list)):
        plain_legs = []
        for leg in list(legs):
            if not _is(leg, AdoptedLeg):
                plain_legs.append(None)
                continue
            points = leg.points
            plain_points = None
            if _is(points, Sequence) and not _is(points, (str, bytes)):
                plain_points = []
                for point in list(points):
                    if _is(point, GeoPoint):
                        plain_points.append((_plain_number(point.lat), _plain_number(point.lon)))
                    else:
                        plain_points.append(None)
            plain_legs.append((_plain_text(leg.direction), plain_points))
    return {"route_id": _plain_text(route.route_id), "route_source": _plain_text(route.route_source),
            "trip_type": _plain_text(route.trip_type), "snapshot_id": _plain_value(route.snapshot_id),
            "legs": plain_legs}


# --- checks on the plain values ------------------------------------------------------------------

def _has_surrogate(text: str) -> bool:
    """A lone surrogate cannot be written as UTF-8 (SPEC-001 section 2 canonical JSON)."""
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _text(tagged, *, nullable: bool, reason: str, detail: str) -> str | None:
    kind, value = tagged
    if kind == "none" and nullable:
        return None
    if kind != "str" or not value or _has_surrogate(value):
        raise CatalogError(reason, detail)
    return value


def _coordinate(tagged, limit: float, reason: str, detail: str) -> float:
    kind, value = tagged
    if kind == "int" and -limit <= value <= limit:
        return float(value)
    if kind == "float" and math.isfinite(value) and -limit <= value <= limit:
        return value
    raise CatalogError(reason, detail)


def _copy_route(route: object, category_scheme: object) -> tuple[AdoptedRoute, object, str | None]:
    """A plain AdoptedRoute rebuilt from the caller's route, the plain scheme string and the
    snapshot_id. RTE-1 then runs on these copies only, so no caller code runs inside it, and the
    projection uses exactly the points RTE-1 cut."""
    plain = _call(INVALID_ROUTE, "the route could not be read", _plain_route, route)
    if plain is None:
        raise CatalogError(INVALID_ROUTE, "route must be an AdoptedRoute")
    scheme = _call(INVALID_CATEGORY_SCHEME, "the category scheme could not be read", _plain_text, category_scheme)
    kind, snapshot_id = plain["snapshot_id"]
    if kind not in ("str", "none"):
        raise CatalogError(INVALID_ROUTE, "snapshot_id must be a string or None")
    legs = None
    if plain["legs"] is not None:
        legs = []
        for leg in plain["legs"]:
            if leg is None:
                legs.append(None)
                continue
            direction, points = leg
            if points is not None:
                points = tuple(None if p is None else GeoPoint(p[0], p[1]) for p in points)
            legs.append(AdoptedLeg(direction, points, 0, ()))
        legs = tuple(legs)
    copy = AdoptedRoute(route_id=plain["route_id"], route_source=plain["route_source"],
                        trip_type=plain["trip_type"], snapshot_id=snapshot_id, target_gpx_ref=None,
                        turnaround_m=None, turnaround_source=None, legs=legs)
    return copy, scheme, snapshot_id


def _segment(route: AdoptedRoute, scheme: object) -> SegmentedRoute:
    """RTE-1 on the plain copy. Its SegmentingError is raised as it is; any other exception (from
    this package's own code, since no caller code runs here) becomes CatalogError."""
    error = None
    try:
        return segment_route(route, scheme)
    except SegmentingError as raised:
        error = raised
    except Exception:
        error = CatalogError(UNSEGMENTABLE_ROUTE, "the route could not be cut into segments")
    raise error


@dataclass(frozen=True)
class _Station:
    station_ref: str
    name: str | None
    lat: float
    lon: float
    on_freeway: bool


@dataclass(frozen=True)
class _Waypoint:
    name: str
    lat: float
    lon: float


def _stations(stations: object) -> list[_Station]:
    """FP-1: every station checked; one broken station fails the whole build."""
    if stations is None:
        raise CatalogError(INVALID_STATIONS, "a station list is required (an empty list means no station)")
    items = _call(INVALID_STATIONS, "the station list could not be read", _plain_items, stations)
    if items is None:
        raise CatalogError(INVALID_STATIONS, "stations must be a list or tuple of station mappings")
    out, refs = [], set()
    for item in items:
        record = _call(INVALID_STATIONS, "a station could not be read", _plain_record, item, _STATION_FIELDS)
        if record is None:
            raise CatalogError(INVALID_STATION, "every station must be a mapping")
        if any(value is _MISSING for value in record):
            raise CatalogError(INVALID_STATION, "a station is missing station_ref, name, lat, lon or on_freeway")
        ref_t, name_t, lat_t, lon_t, freeway_t = record
        ref = _text(ref_t, nullable=False, reason=INVALID_STATION, detail="station_ref must be a non-empty string")
        name = _text(name_t, nullable=True, reason=INVALID_STATION, detail="a station name must be a non-empty string or None")
        lat = _coordinate(lat_t, 90.0, INVALID_STATION, "a station needs a finite lat in -90 .. 90")
        lon = _coordinate(lon_t, 180.0, INVALID_STATION, "a station needs a finite lon in -180 .. 180")
        if freeway_t[0] != "bool":
            raise CatalogError(INVALID_STATION, "on_freeway must be a bool")
        if ref in refs:
            raise CatalogError(DUPLICATE_STATION_REF, "a station_ref appears more than once")
        refs.add(ref)
        out.append(_Station(ref, name, lat, lon, freeway_t[1]))
    return out


def _waypoints(waypoints: object, route_source: str, directions: tuple[str, ...]) -> dict[str, list[_Waypoint]]:
    """WP-1: the waypoint lists by direction, checked; a target_gpx route takes none."""
    if route_source == "target_gpx":
        if waypoints is not None:
            raise CatalogError(WAYPOINTS_NOT_ALLOWED, "a target_gpx route has no waypoints")
        return {direction: [] for direction in directions}
    plain = _call(INVALID_WAYPOINTS, "the waypoints could not be read", _plain_waypoint_lists, waypoints, directions)
    if plain is None:
        raise CatalogError(WAYPOINTS_DO_NOT_MATCH_LEGS, "a routing route needs a mapping from each leg direction "
                                                        "to its waypoint list")
    size, lists = plain
    if size != len(directions) or any(value is _MISSING for value in lists.values()):
        raise CatalogError(WAYPOINTS_DO_NOT_MATCH_LEGS, "the waypoint keys must be exactly the leg directions")
    out = {}
    for direction in directions:
        items = _call(INVALID_WAYPOINTS, "a waypoint list could not be read", _plain_items, lists[direction])
        if items is None:
            raise CatalogError(INVALID_WAYPOINTS, "every waypoint list must be a list or tuple")
        points = []
        for item in items:
            record = _call(INVALID_WAYPOINTS, "a waypoint could not be read", _plain_record, item, _WAYPOINT_FIELDS)
            if record is None:
                raise CatalogError(INVALID_WAYPOINT, "every waypoint must be a mapping")
            if any(value is _MISSING for value in record):
                raise CatalogError(INVALID_WAYPOINT, "a waypoint is missing name, lat or lon")
            name_t, lat_t, lon_t = record
            name = _text(name_t, nullable=False, reason=INVALID_WAYPOINT, detail="a waypoint name must be a non-empty string")
            lat = _coordinate(lat_t, 90.0, INVALID_WAYPOINT, "a waypoint needs a finite lat in -90 .. 90")
            lon = _coordinate(lon_t, 180.0, INVALID_WAYPOINT, "a waypoint needs a finite lon in -180 .. 180")
            points.append(_Waypoint(name, lat, lon))
        out[direction] = points
    return out


# --- projection, order and numbering -------------------------------------------------------------

def nearest_boundary(s: float, boundaries: Sequence[float]) -> int:
    """FP-4: the index j of the boundary b_j nearest to the along-leg distance s; on a tie the later."""
    best_j, best_gap = 0, math.inf
    for j, b in enumerate(boundaries):
        gap = abs(s - b)
        if gap <= best_gap:
            best_j, best_gap = j, gap
    return best_j


def _leg_checkpoints(leg, positions, stations: list[_Station], waypoints: list[_Waypoint]) -> list[tuple]:
    """FP-2 to FP-6 and WP-2, WP-3 for one leg: (sort key, kind, name, station_ref) of each checkpoint."""
    phase = _PHASE[leg.direction]
    out = []
    for station in stations:
        if station.on_freeway:  # FP-2
            continue
        d, s = nearest_on_shape(station.lat, station.lon, positions)
        if d <= ALONG_ROUTE_M:  # FP-3
            count = leg.first_seg_index + nearest_boundary(s, leg.boundaries_m)
            out.append(((count, phase, _KIND_RANK["fuel_station"], s, station.station_ref),
                        "fuel_station", station.name, station.station_ref))
    previous = None
    for index, waypoint in enumerate(waypoints):
        d, s = nearest_on_shape(waypoint.lat, waypoint.lon, positions)
        if not d <= ALONG_ROUTE_M:  # WP-2
            raise CatalogError(WAYPOINT_OFF_ROUTE, f"a {leg.direction} waypoint is more than 200 m from its leg")
        if previous is not None and not s > previous:
            raise CatalogError(WAYPOINTS_OUT_OF_ORDER, f"the {leg.direction} waypoints are not in strictly "
                                                       "increasing order along the leg")
        previous = s
        count = leg.first_seg_index + nearest_boundary(s, leg.boundaries_m)  # WP-3
        out.append(((count, phase, _KIND_RANK["waypoint"], index, ""), "waypoint", waypoint.name, None))
    return out


def _checkpoint_records(route_id: str, segmented: SegmentedRoute, stations: list[_Station],
                        waypoints: dict[str, list[_Waypoint]]) -> list[dict]:
    """CN-1 to CN-4: every checkpoint of the route, in travel order and numbered."""
    n = segmented.n_segments
    entries = [((0, _PHASE["start"], 0, 0, ""), "start", None, None),
               ((n, _PHASE["end"], 0, 0, ""), "end", None, None)]
    if len(segmented.legs) == 2:
        n_out = segmented.legs[0].n_segments
        entries.append(((n_out, _PHASE["turnaround"], 0, 0, ""), "turnaround", None, None))
    for leg in segmented.legs:
        positions = [(p.lat, p.lon) for p in leg.points]
        entries.extend(_leg_checkpoints(leg, positions, stations, waypoints[leg.direction]))
    if len(entries) > MAX_CHECKPOINTS:
        raise CatalogError(TOO_MANY_CHECKPOINTS, "a route can have at most 999 checkpoints")
    entries.sort(key=lambda entry: entry[0])
    return [{"checkpoint_id": f"{route_id}-CP{number:02d}", "route_id": route_id, "kind": kind,
             "after_seg_count": key[0], "name": name, "station_ref": station_ref}
            for number, (key, kind, name, station_ref) in enumerate(entries, start=1)]


def _catalog_version(route: dict, segments: list[dict], checkpoints: list[dict], station_snapshot_version: str) -> str:
    """RC-3."""
    scope = {"builder": CATALOG_BUILDER,
             "route": {key: value for key, value in route.items() if key != "catalog_version"},
             "route_segments": segments, "checkpoints": checkpoints,
             "station_snapshot_version": station_snapshot_version}
    digest = None
    try:
        digest = sha256_hex(scope)
    except Exception:
        pass
    if digest is None:
        raise CatalogError(INVALID_CATALOG, "the catalog cannot be written as canonical JSON")
    return CATALOG_VERSION_PREFIX + digest[:10]


# --- the catalog ---------------------------------------------------------------------------------

def build_catalog(route: AdoptedRoute, category_scheme: str, *, stations: Sequence[Mapping],
                  station_snapshot_version: str, waypoints: Mapping[str, Sequence[Mapping]] | None = None,
                  name: str | None = None) -> RouteCatalog:
    """The route catalog of `route` (see the module docstring for every input and rule).

    Every check runs before anything is returned. Raises CatalogError or, for the route and the
    category scheme, RTE-1's SegmentingError; neither has a chain, also when it is raised while the
    caller handles another exception.
    """
    try:
        return _build_catalog(route, category_scheme, stations, station_snapshot_version, waypoints, name)
    except (CatalogError, SegmentingError) as error:
        raise _detached(error)


def _build_catalog(route, category_scheme, stations, station_snapshot_version, waypoints, name) -> RouteCatalog:
    copy, scheme, snapshot_id = _copy_route(route, category_scheme)
    segmented = _segment(copy, scheme)  # SG-1 .. SG-6 on the plain copy
    route_id, route_source, trip_type = copy.route_id, copy.route_source, copy.trip_type

    if route_source == "routing" and snapshot_id is None:
        raise CatalogError(INVALID_ROUTE, "a routing route needs its snapshot_id")
    if route_source == "target_gpx" and snapshot_id is not None:
        raise CatalogError(INVALID_ROUTE, "a target_gpx route has no snapshot_id")

    name_t = _call(INVALID_NAME, "the name could not be read", _plain_value, name)
    if route_source == "target_gpx":  # RC-2
        if name_t[0] != "none":
            raise CatalogError(NAME_NOT_ALLOWED, "a target_gpx route is always named by the module")
        route_name = TARGET_GPX_NAME
    else:
        route_name = _text(name_t, nullable=False, reason=INVALID_NAME, detail="a routing route needs a non-empty name")

    version_t = _call(INVALID_STATION_SNAPSHOT_VERSION, "station_snapshot_version could not be read",
                      _plain_value, station_snapshot_version)
    version = _text(version_t, nullable=False, reason=INVALID_STATION_SNAPSHOT_VERSION,
                    detail="station_snapshot_version must be a non-empty string")

    plain_stations = _stations(stations)
    directions = tuple(leg.direction for leg in segmented.legs)
    plain_waypoints = _waypoints(waypoints, route_source, directions)

    segments = [dict(record) for record in segmented.segments]  # fresh dicts (RTE-1's stay untouched)
    checkpoints = _checkpoint_records(route_id, segmented, plain_stations, plain_waypoints)
    record = {"route_id": route_id, "name": route_name, "n_segments": segmented.n_segments,
              "total_length_m": segmented.total_length_m, "source_trip_id": None, "route_source": route_source,
              "snapshot_id": snapshot_id, "trip_type": trip_type, "category_scheme": segmented.category_scheme,
              "catalog_version": None}
    record["catalog_version"] = _catalog_version(record, segments, checkpoints, version)

    if validate_route_catalog([record], segments, checkpoints):  # DD-RTE-2: no partial result
        raise CatalogError(SELF_CHECK_FAILED, "the catalog does not pass validate_route_catalog")
    return RouteCatalog(route=record, route_segments=tuple(segments), checkpoints=tuple(checkpoints),
                        station_snapshot_version=version)
