"""Route segments to townships (SPEC-WX WX-1: DD-WX-1 to DD-WX-3, DD-WX-7, DD-WX-8, DD-WX-11;
CL-WX-1 (2), CL-WX-2 (2), CL-WX-4 (4)).

What this module does:

- `load_town_areas(raw)` reads a township snapshot of format `moto-town-areas/1` (DD-WX-11, as
  amended by CL-WX-1 (2) and CL-WX-4 (4)) and returns `TownAreas`. Anything that does not match the
  format rejects the whole file (`TownsError`); nothing is skipped and no partial result is returned.
  `TownAreas.version` is the SHA-256 of the given bytes (rule B).
- `locate(areas, lat, lon)` gives the township codes of one point (DD-WX-2).
- `map_segments(segmented, areas)` gives the townships of every route segment of a `SegmentedRoute`
  (DD-WX-1, DD-WX-3) as `SegmentTowns`.
- `segment_towns_to_json` / `segment_towns_from_json` (and the `_document` forms) write and read
  `SegmentTowns` as strict JSON; `matches(segment_towns, route, route_segments)` is the DD-WX-7
  check that a `SegmentTowns` belongs to the contract 2 route it is used with.

Rules:

- DD-WX-1 (test points): segment j of a leg runs from `points[boundary_point_indices[j]]` to
  `points[boundary_point_indices[j + 1]]`, both ends included (neighbouring segments share their
  boundary point). Where two neighbouring points are more than `DENSIFY_M` (100 m, haversine) apart,
  points are added between them by linear interpolation of latitude and longitude, so that no two
  neighbouring test points are more than 100 m apart. The added points are only used for the mapping;
  the route segments are not changed.
- DD-WX-2 (one point): the point belongs to a township when it is inside one of the township's
  polygons (even-odd, the outer ring and the inner rings of that polygon counted together) or is at
  most `ON_EDGE_M` (1 m) from the township's boundary. All such townships are used (a point on a
  shared boundary belongs to both). When it belongs to none, the township with the nearest boundary
  is used if that distance is at most `NEAREST_M` (200 m); townships at exactly the same distance are
  all used. Otherwise the point is unmapped: it gets no township. Distances are metres in an
  equirectangular projection centred on the point. Candidate townships are first picked by their
  bounding box widened by 200 m; this only skips townships that cannot be within 200 m, so it never
  changes the result.
- DD-WX-3 (one segment): its townships are the union of its test points' townships, sorted by code,
  without repeats; `unmapped_points` counts the test points that got no township. No township at all
  is `fully_unmapped` (rule 3 reason `AREA_UNMAPPED`); some unmapped points next to mapped ones is
  `partially_unmapped`. An unmapped point or segment is never given a default township: the result is
  UNKNOWN for the caller (DD-WX-5), never a default PASS.

What the settings mean: 100 m, 1 m and 200 m are values set for this project (200 m is the same value
as `ALONG_ROUTE_M` and `OFFSET_LIMIT_M`); they are heuristics and have not been validated.

Privacy (DD-WX-8, H-2): a route may start next to the rider's home. This module opens no file, sends
no request, reads no environment variable and does not log. `SegmentTowns` keeps no route geometry:
only the route id, each segment's township and county codes, its point counts and the snapshot
version, plus each segment's contract 2 `cum_length_m`, `end_lat` and `end_lon`, which exist only for
the DD-WX-7 check. Error messages carry a fixed reason and at most the `route_id` and a `seg_index`;
every `repr` shows counts only. Only the serialized `SegmentTowns` carries coordinates (the contract 2
segment ends), and it is kept only in the frozen data files, outside version control.

Only the standard library is used, plus the input types of `map_segments` (`SegmentedRoute`,
`SegmentedLeg`, `GeoPoint`). The inputs are checked by exact type (route segment records and the
DD-WX-7 route record are plain dicts, as in `Rule3Context`), so no caller object's own code runs.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from types import MappingProxyType

from ..ingest.geometry import GeoPoint
from .segmenting import SegmentedLeg, SegmentedRoute

__all__ = [
    "DENSIFY_M",
    "NEAREST_M",
    "ON_EDGE_M",
    "SEGMENT_TOWNS_FORMAT",
    "SOURCE_KEYS",
    "TOWN_AREAS_FORMAT",
    "SegmentArea",
    "SegmentTowns",
    "TownArea",
    "TownAreas",
    "TownsError",
    "load_town_areas",
    "locate",
    "map_segments",
    "matches",
    "segment_towns_from_document",
    "segment_towns_from_json",
    "segment_towns_to_document",
    "segment_towns_to_json",
]

DENSIFY_M = 100.0   # DD-WX-1: largest distance between neighbouring test points (not validated)
ON_EDGE_M = 1.0     # DD-WX-2 (a): a point this close to a boundary belongs to that township
NEAREST_M = 200.0   # DD-WX-2 (b): nearest-township tolerance (a project setting, not validated)
EARTH_RADIUS_M = 6_371_000.0  # the same radius as `ingest.haversine_m`

TOWN_AREAS_FORMAT = "moto-town-areas/1"
SEGMENT_TOWNS_FORMAT = "moto-segment-towns/1"

# DD-WX-11 with CL-WX-1 (2): `layer` and `ignored_layers` are written by WX-2.
SOURCE_KEYS = frozenset({"dataset", "resource_url", "raw_sha256", "retrieved", "license", "layer",
                         "ignored_layers"})
_DOCUMENT_KEYS = frozenset({"format", "source", "towns"})
_TOWN_KEYS = frozenset({"town_code", "town_name", "county_code", "county_name", "polygons"})
_ST_KEYS = frozenset({"format", "route_id", "n_segments", "areas_version", "segments"})
_ST_SEGMENT_KEYS = frozenset({"seg_index", "cum_length_m", "end_lat", "end_lon", "town_codes",
                              "county_codes", "tested_points", "unmapped_points"})
_SHA256 = re.compile(r"[0-9a-f]{64}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

# Reason codes of TownsError (fixed strings; never a coordinate, a code or a name).
NOT_JSON = "not_json"
NON_FINITE = "non_finite"
KEYS = "keys"
FORMAT = "format"
SOURCE = "source"
TOWN_FIELDS = "town_fields"
NO_TOWNS = "no_towns"
DUPLICATE_TOWN_CODE = "duplicate_town_code"
UNSORTED_TOWNS = "unsorted_towns"
POLYGONS = "polygons"
RING_TOO_SHORT = "ring_too_short"
RING_NOT_CLOSED = "ring_not_closed"
COORDINATE_TYPE = "coordinate_type"
COORDINATE_OUT_OF_RANGE = "coordinate_out_of_range"
INVALID_POINT = "invalid_point"
INVALID_ROUTE = "invalid_route"
SEGMENT_TOWNS_STRUCTURE = "segment_towns_structure"


class TownsError(ValueError):
    """A township snapshot, a point, a route or a serialized `SegmentTowns` that cannot be used.
    `reason` is a fixed code; the message never carries a coordinate."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason


class _Malformed(Exception):
    """Internal: a serialized SegmentTowns that does not match its format."""


# ================================================================ types

@dataclass(frozen=True, eq=False, repr=False)
class TownArea:
    """One township: its codes, names and polygons. Each polygon is a tuple of rings (the first is the
    outer ring, the rest are inner rings); each ring is (longitudes, latitudes), closed (the first
    point repeated at the end). `bbox` is (min_lon, min_lat, max_lon, max_lat) of all its points."""

    town_code: str
    town_name: str
    county_code: str
    county_name: str
    polygons: tuple[tuple[tuple[tuple[float, ...], tuple[float, ...]], ...], ...]
    bbox: tuple[float, float, float, float]

    @property
    def n_vertices(self) -> int:
        return sum(len(lons) for polygon in self.polygons for lons, _ in polygon)

    def __repr__(self) -> str:  # counts only (DD-WX-8)
        return f"TownArea(n_polygons={len(self.polygons)}, n_vertices={self.n_vertices})"


@dataclass(frozen=True, eq=False, repr=False)
class TownAreas:
    """A township snapshot read by `load_town_areas`. `version` is the SHA-256 of its bytes (rule B);
    `towns` are in `town_code` order; `source` is the snapshot's `source` object (read only;
    `ignored_layers` as a tuple)."""

    version: str
    source: Mapping
    towns: tuple[TownArea, ...]
    _county: Mapping

    def county_of(self, town_code: str) -> str:
        return self._county[town_code]

    def __repr__(self) -> str:  # counts only (DD-WX-8)
        return f"TownAreas(n_towns={len(self.towns)})"


@dataclass(frozen=True, repr=False)
class SegmentArea:
    """The townships of one route segment (DD-WX-3). `tested_points` counts its test points (both ends
    and the added points included); `unmapped_points` those that got no township."""

    seg_index: int
    town_codes: tuple[str, ...]
    county_codes: tuple[str, ...]
    tested_points: int
    unmapped_points: int

    @property
    def fully_unmapped(self) -> bool:
        """No test point got a township: the segment has no township (`AREA_UNMAPPED`)."""
        return not self.town_codes

    @property
    def partially_unmapped(self) -> bool:
        """Some test points got no township while others did (DD-WX-5 (6))."""
        return bool(self.town_codes) and self.unmapped_points > 0

    def __repr__(self) -> str:  # counts only (DD-WX-8): no code, no coordinate
        return (f"SegmentArea(seg_index={self.seg_index}, n_towns={len(self.town_codes)}, "
                f"tested_points={self.tested_points}, unmapped_points={self.unmapped_points})")


@dataclass(frozen=True, repr=False)
class SegmentTowns:
    """The townships of every segment of one route (DD-WX-3, DD-WX-7, DD-WX-8).

    `segments` are in `seg_index` order. `segment_ends` are each segment's contract 2
    (`cum_length_m`, `end_lat`, `end_lon`), kept only for the DD-WX-7 check (`matches`); no other
    route geometry is kept. `areas_version` is the `TownAreas.version` the mapping used."""

    route_id: str
    areas_version: str
    segments: tuple[SegmentArea, ...]
    segment_ends: tuple[tuple[float, float, float], ...]

    @property
    def n_segments(self) -> int:
        return len(self.segments)

    def __repr__(self) -> str:  # counts only (DD-WX-8)
        full = sum(1 for s in self.segments if s.fully_unmapped)
        part = sum(1 for s in self.segments if s.partially_unmapped)
        return (f"SegmentTowns(n_segments={self.n_segments}, n_fully_unmapped={full}, "
                f"n_partially_unmapped={part})")


# ================================================================ strict JSON

class _NonFinite(Exception):
    pass


def _finite_float(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):  # 1e999 and the like
        raise _NonFinite
    return value


def _reject_constant(_text: str):
    raise _NonFinite  # NaN, Infinity, -Infinity


class _DuplicateKey(Exception):
    pass


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise _DuplicateKey
        out[key] = value
    return out


def _strict_json(raw: bytes):
    """Strict UTF-8 JSON (no BOM, no duplicate key, no non-finite number). Raises TownsError
    `not_json` or `non_finite`; the message never carries the input."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise TownsError(NOT_JSON, "the bytes are not UTF-8") from None
    reason = None
    try:
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant,
                          parse_float=_finite_float)
    except _NonFinite:
        reason = NON_FINITE
    except _DuplicateKey:
        reason = NOT_JSON
    except (json.JSONDecodeError, RecursionError, ValueError):
        reason = NOT_JSON
    raise TownsError(reason, "the bytes are not strict JSON" if reason == NOT_JSON
                     else "a number is not finite")


# ================================================================ load_town_areas

def _is_text(value) -> bool:
    return type(value) is str and value != ""


def _check_source(source) -> Mapping:
    if type(source) is not dict or set(source) != SOURCE_KEYS:
        raise TownsError(KEYS, "source must have exactly the keys of the format")
    for name in ("dataset", "resource_url", "license", "layer"):
        if not _is_text(source[name]):
            raise TownsError(SOURCE, f"source.{name} must be a non-empty string")
    if type(source["raw_sha256"]) is not str or _SHA256.fullmatch(source["raw_sha256"]) is None:
        raise TownsError(SOURCE, "source.raw_sha256 must be 64 lowercase hex digits")
    retrieved = source["retrieved"]
    if type(retrieved) is not str or _DATE.fullmatch(retrieved) is None:
        raise TownsError(SOURCE, "source.retrieved must be a YYYY-MM-DD date")
    try:
        date.fromisoformat(retrieved)
    except ValueError:
        raise TownsError(SOURCE, "source.retrieved must be a YYYY-MM-DD date") from None
    ignored = source["ignored_layers"]
    if (type(ignored) is not list or any(not _is_text(name) for name in ignored)
            or ignored != sorted(set(ignored))):
        raise TownsError(SOURCE, "source.ignored_layers must be sorted, distinct non-empty strings")
    copy = dict(source)
    copy["ignored_layers"] = tuple(ignored)
    return MappingProxyType(copy)


def _check_ring(ring) -> tuple[tuple[float, ...], tuple[float, ...]]:
    if type(ring) is not list:
        raise TownsError(POLYGONS, "a ring must be a list of [lon, lat] pairs")
    if len(ring) < 4:
        raise TownsError(RING_TOO_SHORT, "a ring needs at least 4 points")
    lons, lats = [], []
    for pair in ring:
        if type(pair) is not list or len(pair) != 2 or any(type(v) is not float for v in pair):
            raise TownsError(COORDINATE_TYPE, "a point must be [lon, lat] with two floats")
        lon, lat = pair
        if not (math.isfinite(lon) and math.isfinite(lat)):  # unreachable after strict JSON; kept
            raise TownsError(NON_FINITE, "a number is not finite")
        if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):  # CL-WX-4 (4)
            raise TownsError(COORDINATE_OUT_OF_RANGE, "a point is outside -180..180 / -90..90")
        lons.append(lon)
        lats.append(lat)
    if lons[0] != lons[-1] or lats[0] != lats[-1]:
        raise TownsError(RING_NOT_CLOSED, "a ring must end with its first point")
    return tuple(lons), tuple(lats)


def _check_town(town) -> TownArea:
    if type(town) is not dict or set(town) != _TOWN_KEYS:
        raise TownsError(KEYS, "a town must have exactly the keys of the format")
    for name in ("town_code", "town_name", "county_code", "county_name"):
        if not _is_text(town[name]):
            raise TownsError(TOWN_FIELDS, f"{name} must be a non-empty string")
    polygons = town["polygons"]
    if type(polygons) is not list or not polygons:
        raise TownsError(POLYGONS, "polygons must be a non-empty list")
    out = []
    for polygon in polygons:
        if type(polygon) is not list or not polygon:
            raise TownsError(POLYGONS, "a polygon must be a non-empty list of rings")
        out.append(tuple(_check_ring(ring) for ring in polygon))
    all_lons = [v for polygon in out for lons, _ in polygon for v in lons]
    all_lats = [v for polygon in out for _, lats in polygon for v in lats]
    return TownArea(town["town_code"], town["town_name"], town["county_code"], town["county_name"],
                    tuple(out), (min(all_lons), min(all_lats), max(all_lons), max(all_lats)))


def load_town_areas(raw: bytes) -> TownAreas:
    """Read a `moto-town-areas/1` snapshot (DD-WX-11, CL-WX-1 (2), CL-WX-4 (4)). Any key that is
    missing or extra, a wrong format string, a duplicate or unsorted `town_code`, a ring that is not
    closed or has fewer than 4 points, a coordinate that is not a finite float or is outside -180..180
    / -90..90 rejects the whole snapshot (TownsError). The code syntax is not checked here (CL-WX-2
    (2): WX-2 checks it when converting)."""
    if type(raw) is not bytes:
        raise TypeError("towns: the town areas must be given as bytes")
    document = _strict_json(raw)
    if type(document) is not dict or set(document) != _DOCUMENT_KEYS:
        raise TownsError(KEYS, "the snapshot must have exactly the keys format, source and towns")
    if document["format"] != TOWN_AREAS_FORMAT:
        raise TownsError(FORMAT, f"format must be {TOWN_AREAS_FORMAT}")
    source = _check_source(document["source"])
    towns = document["towns"]
    if type(towns) is not list or not towns:
        raise TownsError(NO_TOWNS, "towns must be a non-empty list")
    areas = tuple(_check_town(town) for town in towns)
    codes = [a.town_code for a in areas]
    if len(set(codes)) != len(codes):
        raise TownsError(DUPLICATE_TOWN_CODE, "a town_code appears more than once")
    if codes != sorted(codes):
        raise TownsError(UNSORTED_TOWNS, "towns must be in town_code order")
    county = MappingProxyType({a.town_code: a.county_code for a in areas})
    return TownAreas(hashlib.sha256(raw).hexdigest(), source, areas, county)


# ================================================================ locate

def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _margins(lat: float, metres: float) -> tuple[float, float]:
    """(longitude, latitude) margins in degrees that hold every point within `metres` of a point at
    latitude `lat` in the equirectangular projection centred there (slightly widened)."""
    m_lat = math.degrees(metres / EARTH_RADIUS_M) * (1 + 1e-9) + 1e-12
    cos_lat = math.cos(math.radians(lat))
    m_lon = 360.0 if cos_lat < 1e-12 else math.degrees(metres / (EARTH_RADIUS_M * cos_lat)) * (1 + 1e-9) + 1e-12
    return m_lon, m_lat


def _inside(polygon, lon: float, lat: float) -> bool:
    """Even-odd over the outer ring and the inner rings of one polygon together."""
    inside = False
    for lons, lats in polygon:
        for i in range(len(lons) - 1):
            y1, y2 = lats[i], lats[i + 1]
            if (y1 > lat) != (y2 > lat):
                x1, x2 = lons[i], lons[i + 1]
                if lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                    inside = not inside
    return inside


def _distance(town: TownArea, lon: float, lat: float, bound_m: float) -> float:
    """Distance in metres (equirectangular, centred on the point) from the point to the township's
    boundary, or infinity when no edge is within `bound_m`. Edges whose degree box widened by
    `bound_m` does not hold the point are skipped: they are farther than `bound_m`, so the result is
    the same as without skipping whenever it is at most `bound_m`."""
    kx = EARTH_RADIUS_M * math.cos(math.radians(lat)) * math.pi / 180.0
    ky = EARTH_RADIUS_M * math.pi / 180.0
    m_lon, m_lat = _margins(lat, bound_m)
    lo_lon, hi_lon, lo_lat, hi_lat = lon - m_lon, lon + m_lon, lat - m_lat, lat + m_lat
    best = math.inf
    for polygon in town.polygons:
        for lons, lats in polygon:
            for i in range(len(lons) - 1):
                x1, x2, y1, y2 = lons[i], lons[i + 1], lats[i], lats[i + 1]
                if ((x1 < lo_lon and x2 < lo_lon) or (x1 > hi_lon and x2 > hi_lon)
                        or (y1 < lo_lat and y2 < lo_lat) or (y1 > hi_lat and y2 > hi_lat)):
                    continue
                ax, ay = (x1 - lon) * kx, (y1 - lat) * ky
                bx, by = (x2 - lon) * kx, (y2 - lat) * ky
                dx, dy = bx - ax, by - ay
                length2 = dx * dx + dy * dy
                t = 0.0 if length2 == 0.0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / length2))
                d = math.hypot(ax + t * dx, ay + t * dy)
                if d < best:
                    best = d
    return best


def _check_areas(areas) -> None:
    if type(areas) is not TownAreas:
        raise TypeError("towns: areas must be TownAreas (load_town_areas)")


def _locate(areas: TownAreas, lat: float, lon: float) -> tuple[str, ...]:
    m_lon, m_lat = _margins(lat, NEAREST_M)
    candidates = [t for t in areas.towns
                  if t.bbox[0] - m_lon <= lon <= t.bbox[2] + m_lon and t.bbox[1] - m_lat <= lat <= t.bbox[3] + m_lat]
    members = [t.town_code for t in candidates
               if any(_inside(polygon, lon, lat) for polygon in t.polygons)
               or _distance(t, lon, lat, ON_EDGE_M) <= ON_EDGE_M]
    if members:
        return tuple(sorted(members))
    distances = [(_distance(t, lon, lat, NEAREST_M), t.town_code) for t in candidates]
    nearest = min((d for d, _ in distances), default=math.inf)
    if not nearest <= NEAREST_M:
        return ()  # unmapped: no township is given (DD-WX-2 (b))
    return tuple(sorted(code for d, code in distances if d == nearest))


def locate(areas: TownAreas, lat: float, lon: float) -> tuple[str, ...]:
    """The township codes of one point, sorted (DD-WX-2). An empty tuple means the point is unmapped.
    A latitude or longitude that is not a finite number in range raises TownsError `invalid_point`
    (the message carries no coordinate)."""
    _check_areas(areas)
    if not (_is_number(lat) and _is_number(lon)) or not (math.isfinite(lat) and math.isfinite(lon)):
        raise TownsError(INVALID_POINT, "a point must have finite numeric coordinates")
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        raise TownsError(INVALID_POINT, "a point has a coordinate out of range")
    return _locate(areas, float(lat), float(lon))


# ================================================================ map_segments

def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(min(1.0, h)))


def _between(a: tuple[float, float], b: tuple[float, float]) -> list[tuple[float, float]]:
    """The points added strictly between a and b (DD-WX-1): none when they are at most DENSIFY_M
    apart; otherwise n - 1 evenly spaced points, with the smallest n that keeps every step <= 100 m."""
    if _haversine_m(a[0], a[1], b[0], b[1]) <= DENSIFY_M:
        return []
    n = max(2, math.ceil(_haversine_m(a[0], a[1], b[0], b[1]) / DENSIFY_M))
    while True:
        pts = [a] + [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)] + [b]
        if all(_haversine_m(p[0], p[1], q[0], q[1]) <= DENSIFY_M for p, q in zip(pts, pts[1:])):
            return pts[1:-1]
        n += 1


def _test_points(points: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        out.extend(_between(a, b))
        out.append(b)
    return out


def _route_check(segmented) -> str:
    if type(segmented) is not SegmentedRoute:
        raise TypeError("towns: segmented must be a SegmentedRoute (routes.segment_route)")
    route_id = segmented.route_id
    if type(route_id) is not str or not route_id:
        raise TownsError(INVALID_ROUTE, "the route has no route_id")
    return route_id


def map_segments(segmented: SegmentedRoute, areas: TownAreas) -> SegmentTowns:
    """The townships of every segment of `segmented` (DD-WX-1, DD-WX-3). A route whose legs and
    segments do not fit together raises TownsError `invalid_route` (fixed reason, `route_id` and
    `seg_index` only); nothing partial is returned."""
    route_id = _route_check(segmented)
    _check_areas(areas)
    records = segmented.segments
    cache: dict[tuple[float, float], tuple[str, ...]] = {}
    out: list[SegmentArea] = []
    ends: list[tuple[float, float, float]] = []
    expected = 0
    if type(records) is not tuple or type(segmented.legs) is not tuple:
        raise TownsError(INVALID_ROUTE, f"{route_id}: the segments and legs must be tuples")
    for leg in segmented.legs:
        if (type(leg) is not SegmentedLeg or type(leg.boundary_point_indices) is not tuple
                or type(leg.points) is not tuple or type(leg.first_seg_index) is not int
                or type(leg.n_segments) is not int or any(type(b) is not int for b in leg.boundary_point_indices)):
            raise TownsError(INVALID_ROUTE, f"{route_id}: a leg is not a SegmentedLeg of the expected form")
        bounds = leg.boundary_point_indices
        points = leg.points
        if (leg.first_seg_index != expected or leg.n_segments < 1 or len(bounds) != leg.n_segments + 1
                or bounds[0] != 0 or bounds[-1] != len(points) - 1
                or any(not b < c for b, c in zip(bounds, bounds[1:]))):
            raise TownsError(INVALID_ROUTE, f"{route_id}: a leg's segment boundaries do not fit its points")
        for j in range(leg.n_segments):
            seg_index = leg.first_seg_index + j
            record = records[seg_index] if seg_index < len(records) else None
            if type(record) is not dict or type(record.get("seg_index")) is not int \
                    or record.get("seg_index") != seg_index:
                raise TownsError(INVALID_ROUTE, f"{route_id} seg {seg_index}: no matching segment record")
            end = tuple(record.get(k) for k in ("cum_length_m", "end_lat", "end_lon"))
            if any(not _is_number(v) or not math.isfinite(v) for v in end):
                raise TownsError(INVALID_ROUTE, f"{route_id} seg {seg_index}: the segment record has no valid end")
            coords = []
            for p in points[bounds[j]:bounds[j + 1] + 1]:
                lat, lon = (p.lat, p.lon) if type(p) is GeoPoint else (None, None)
                if (not (_is_number(lat) and _is_number(lon)) or not (math.isfinite(lat) and math.isfinite(lon))
                        or not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0)):
                    raise TownsError(INVALID_ROUTE, f"{route_id} seg {seg_index}: a point is not a valid coordinate")
                coords.append((float(lat), float(lon)))
            towns: set[str] = set()
            unmapped = 0
            tested = _test_points(coords)
            for point in tested:
                if point not in cache:
                    cache[point] = _locate(areas, point[0], point[1])
                found = cache[point]
                if found:
                    towns.update(found)
                else:
                    unmapped += 1
            codes = tuple(sorted(towns))
            out.append(SegmentArea(seg_index, codes, tuple(sorted({areas.county_of(c) for c in codes})),
                                   len(tested), unmapped))
            ends.append(end)
        expected += leg.n_segments
    if expected != len(records) or not out:
        raise TownsError(INVALID_ROUTE, f"{route_id}: the legs do not cover the segment records")
    return SegmentTowns(route_id, areas.version, tuple(out), tuple(ends))


# ================================================================ serialization

def segment_towns_to_document(segment_towns: SegmentTowns) -> dict:
    """`SegmentTowns` as a JSON object (format `moto-segment-towns/1`)."""
    if type(segment_towns) is not SegmentTowns:
        raise TypeError("towns: segment_towns_to_document takes a SegmentTowns")
    segments = []
    for area, (cum, lat, lon) in zip(segment_towns.segments, segment_towns.segment_ends):
        segments.append({"seg_index": area.seg_index, "cum_length_m": cum, "end_lat": lat, "end_lon": lon,
                         "town_codes": list(area.town_codes), "county_codes": list(area.county_codes),
                         "tested_points": area.tested_points, "unmapped_points": area.unmapped_points})
    return {"format": SEGMENT_TOWNS_FORMAT, "route_id": segment_towns.route_id,
            "n_segments": segment_towns.n_segments, "areas_version": segment_towns.areas_version,
            "segments": segments}


def segment_towns_to_json(segment_towns: SegmentTowns) -> bytes:
    """Strict JSON bytes: sorted keys, two-space indent, UTF-8, LF, final LF. The same `SegmentTowns`
    always gives the same bytes."""
    text = json.dumps(segment_towns_to_document(segment_towns), ensure_ascii=False, indent=2,
                      sort_keys=True, allow_nan=False)
    return (text + "\n").encode("utf-8")


def _codes(value) -> tuple[str, ...]:
    if type(value) is not list or any(not _is_text(v) for v in value) or value != sorted(set(value)):
        raise _Malformed
    return tuple(value)


def _count(value) -> int:
    if type(value) is not int or value < 0:
        raise _Malformed
    return value


def _finite(value) -> float:
    if not _is_number(value) or not math.isfinite(value):
        raise _Malformed
    return value


def _from_document(document) -> SegmentTowns:
    if type(document) is not dict or set(document) != _ST_KEYS or document["format"] != SEGMENT_TOWNS_FORMAT:
        raise _Malformed
    route_id, version, n = document["route_id"], document["areas_version"], document["n_segments"]
    if not _is_text(route_id) or type(version) is not str or _SHA256.fullmatch(version) is None:
        raise _Malformed
    segments = document["segments"]
    if type(n) is not int or n < 1 or type(segments) is not list or len(segments) != n:
        raise _Malformed
    areas, ends = [], []
    for i, seg in enumerate(segments):
        if type(seg) is not dict or set(seg) != _ST_SEGMENT_KEYS or type(seg["seg_index"]) is not int \
                or seg["seg_index"] != i:
            raise _Malformed
        towns, counties = _codes(seg["town_codes"]), _codes(seg["county_codes"])
        tested, unmapped = _count(seg["tested_points"]), _count(seg["unmapped_points"])
        if (tested < 2 or unmapped > tested or (not towns) != (unmapped == tested)
                or (not towns) != (not counties) or len(counties) > len(towns)):
            raise _Malformed
        cum, lat, lon = _finite(seg["cum_length_m"]), _finite(seg["end_lat"]), _finite(seg["end_lon"])
        if not (cum > 0 and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise _Malformed
        areas.append(SegmentArea(i, towns, counties, tested, unmapped))
        ends.append((cum, lat, lon))
    return SegmentTowns(route_id, version, tuple(areas), tuple(ends))


def segment_towns_from_document(document) -> SegmentTowns:
    """Read the JSON object written by `segment_towns_to_document`. Anything else raises TownsError
    `segment_towns_structure` (no partial result)."""
    try:
        return _from_document(document)
    except _Malformed:
        pass
    raise TownsError(SEGMENT_TOWNS_STRUCTURE, "the segment towns do not match their format")


def segment_towns_from_json(raw: bytes) -> SegmentTowns:
    """Read the bytes written by `segment_towns_to_json` (strict JSON; then as
    `segment_towns_from_document`)."""
    if type(raw) is not bytes:
        raise TypeError("towns: the segment towns must be given as bytes")
    return segment_towns_from_document(_strict_json(raw))


# ================================================================ DD-WX-7

def matches(segment_towns: SegmentTowns, route: dict, route_segments: Sequence[dict]) -> bool:
    """DD-WX-7: True only when `segment_towns` was made for this contract 2 route: the same
    `route_id`, the same number of segments (the route record's `n_segments` and the list), and for
    every segment the same `seg_index`, `route_id`, `cum_length_m`, `end_lat` and `end_lon`. The route
    record and the segment records are plain dicts and `route_segments` a tuple or list (as in
    `Rule3Context`). Anything missing or of the wrong type is False (fail closed); nothing is raised."""
    if type(segment_towns) is not SegmentTowns or type(route) is not dict:
        return False
    if type(route_segments) not in (tuple, list):
        return False
    n = segment_towns.n_segments
    if route.get("route_id") != segment_towns.route_id or type(route.get("n_segments")) is not int \
            or route.get("n_segments") != n or len(route_segments) != n:
        return False
    for i, (record, (cum, lat, lon)) in enumerate(zip(route_segments, segment_towns.segment_ends)):
        if type(record) is not dict:
            return False
        values = [record.get(k) for k in ("cum_length_m", "end_lat", "end_lon")]
        if type(record.get("seg_index")) is not int or record.get("seg_index") != i \
                or record.get("route_id") != segment_towns.route_id \
                or any(not _is_number(v) for v in values) or values != [cum, lat, lon]:
            return False
    return True
