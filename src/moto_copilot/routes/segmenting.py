"""Cutting an adopted route into route segments and classifying them (SPEC-RTE RTE-1, SG-1 to SG-6).

Input: one `AdoptedRoute` returned by `routing.get_route` (route_source `routing` or `target_gpx`)
and the `category_scheme` string of the pace table's header. Output: a `SegmentedRoute` with the
contract 2 route segment records and, per leg, what the checkpoint step (RTE-2) needs: the
direction, the first `seg_index`, the number of segments, the unrounded boundary distances
b_0 .. b_k and the leg's points.

Rules (SPEC-RTE section 4.2):

- SG-1: `one_way` has exactly one `outbound` leg; `round_trip` has `outbound` then `return`.
  Any other route source (including `trip`) or any other leg layout is an error.
- SG-2: every leg is cut on its own, so no segment crosses the turnaround. The points are used in
  their order: never reversed, reordered, interpolated or deduplicated.
- SG-3: the same cutting rule as `ingest`: haversine steps are summed along the leg; the point at
  which the sum first reaches `IngestParams().segment_m` ends a segment and starts the next one;
  a last remainder of at least `IngestParams().min_last_m` is a segment of its own, a shorter one
  is merged into the previous segment; a leg with one segment is never merged. The parameters are
  always `IngestParams()`; nothing can change them.
- SG-4: curvature is `ingest.curvature_deg_per_km` of the segment's points over its unrounded
  length at `IngestParams().resample_m`. A segment whose curvature is `None` is an error: no
  default category is given. Below c1 is C1, below c2 is C2, otherwise C3 (as `pace.classify`).
- SG-5: `category_scheme` must be exactly `curv-tercile-<c1>-<c2>` with ASCII decimal integers,
  no leading zeros (`0` itself is allowed), c1 <= c2 and no other character (no trailing newline).
- SG-6: `seg_index` runs on across the legs (outbound 0 .. n_out - 1, return n_out .. n - 1);
  `length_m` is the segment length rounded to 0.1 m and must be > 0; `cum_length_m` is the
  running sum of the rounded `length_m`, rounded to 0.1 m; `end_lat` / `end_lon` are the last
  point of the segment rounded to 6 decimals. The boundary distances are not rounded.

Every failure raises `SegmentingError` before anything is returned; there is no partial result.

Privacy (DD-RTE-3): this module opens no file, sends no request and does not log. A route may start
next to the rider's home, so error messages never carry a coordinate, a track point or a path;
they carry a fixed reason and, at most, the `route_id`, the leg direction and the `seg_index`.

The 1000 m / 300 m / 20 m parameters are ingest's settings, used here so route segments and trip
segments are cut the same way; how the curvature classes behave on routing-engine shapes has not
been checked with real routes.
"""
from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass

from ..contracts.schemas import ROUTE_ID_PATTERN, TRIP_TYPES
from ..ingest import IngestParams, curvature_deg_per_km, haversine_m
from ..ingest.geometry import GeoPoint
from ..routing import AdoptedLeg, AdoptedRoute

# Reason codes carried by SegmentingError (fixed strings; never a coordinate).
INVALID_CATEGORY_SCHEME = "invalid_category_scheme"
INVALID_ROUTE = "invalid_route"
UNSUPPORTED_ROUTE_SOURCE = "unsupported_route_source"
LEGS_DO_NOT_MATCH_TRIP_TYPE = "legs_do_not_match_trip_type"
INVALID_LEG = "invalid_leg"
INVALID_POINT = "invalid_point"
ZERO_LENGTH_LEG = "zero_length_leg"
UNCLASSIFIABLE_SEGMENT = "unclassifiable_segment"
ZERO_LENGTH_SEGMENT = "zero_length_segment"
INVALID_CURVATURE = "invalid_curvature"
INVALID_THRESHOLDS = "invalid_thresholds"

SUPPORTED_ROUTE_SOURCES = ("routing", "target_gpx")  # SG-1: `trip` (demo routes) is not cut here
LEG_DIRECTIONS = {"one_way": ("outbound",), "round_trip": ("outbound", "return")}  # SPEC-R1 R1-4 (f)

# SG-5. `[0-9]` matches ASCII digits only (full-width digits do not match); used with fullmatch,
# so nothing may follow, not even a newline.
_SCHEME = re.compile(r"curv-tercile-(0|[1-9][0-9]*)-(0|[1-9][0-9]*)")


class SegmentingError(ValueError):
    """A route or a category scheme that cannot be cut and classified. `reason` is a fixed code."""

    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


@dataclass(frozen=True)
class SegmentedLeg:
    """One leg after cutting (SG-2, SG-6), for the checkpoint step (RTE-2).

    `boundaries_m` are b_0 = 0, b_1 .. b_k: the unrounded haversine distance along the leg of each
    segment boundary, summed in point order (the same sum as `routing.adoption.nearest_on_shape`).
    `boundary_point_indices` are the indices into `points` of those boundaries (0 .. len - 1).
    """

    direction: str
    first_seg_index: int
    n_segments: int
    boundaries_m: tuple[float, ...]
    boundary_point_indices: tuple[int, ...]
    points: tuple[GeoPoint, ...]


@dataclass(frozen=True)
class SegmentedRoute:
    """The cut and classified route.

    `segments` are the contract 2 route segment records in `seg_index` order (exactly the contract's
    fields); `curvatures` are the unrounded curvatures (deg/km) they were classified with, in the
    same order. `category_scheme` is the given string itself and `thresholds` its (c1, c2).
    """

    route_id: str
    category_scheme: str
    thresholds: tuple[int, int]
    segments: tuple[dict, ...]
    curvatures: tuple[float, ...]
    legs: tuple[SegmentedLeg, ...]

    @property
    def n_segments(self) -> int:
        return len(self.segments)

    @property
    def total_length_m(self) -> float:
        return self.segments[-1]["cum_length_m"]


def parse_category_scheme(scheme: object) -> tuple[int, int]:
    """(c1, c2) of `curv-tercile-<c1>-<c2>` (SG-5). Anything else raises SegmentingError."""
    if not isinstance(scheme, str):
        raise SegmentingError(INVALID_CATEGORY_SCHEME, "category_scheme must be a string")
    match = _SCHEME.fullmatch(scheme)
    if match is None:
        raise SegmentingError(INVALID_CATEGORY_SCHEME, "category_scheme must be curv-tercile-<c1>-<c2> "
                                                       "with ASCII integers and no leading zeros")
    c1, c2 = int(match.group(1)), int(match.group(2))
    if c1 > c2:
        raise SegmentingError(INVALID_CATEGORY_SCHEME, "category_scheme needs c1 <= c2")
    return c1, c2


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def classify_curvature(curvature: float | None, c1: float, c2: float) -> str:
    """C1 below c1, C2 below c2, otherwise C3 (SG-4; the same boundary as `pace.classify`).

    A missing (`None`), non-numeric or non-finite curvature raises SegmentingError: no default
    category is ever given.
    """
    if not (_is_number(c1) and _is_number(c2)) or not (math.isfinite(c1) and math.isfinite(c2)) or c1 > c2:
        raise SegmentingError(INVALID_THRESHOLDS, "thresholds must be finite numbers with c1 <= c2")
    if curvature is None:
        raise SegmentingError(UNCLASSIFIABLE_SEGMENT, "the curvature is missing; no default category is given")
    if not _is_number(curvature) or not math.isfinite(curvature):
        raise SegmentingError(INVALID_CURVATURE, "the curvature must be a finite number")
    if curvature < c1:
        return "C1"
    return "C2" if curvature < c2 else "C3"


def _check_point(point: object, route_id: str, direction: str) -> None:
    if not isinstance(point, GeoPoint):
        raise SegmentingError(INVALID_POINT, f"{route_id} {direction}: every point must be a GeoPoint")
    lat, lon = point.lat, point.lon
    if not (_is_number(lat) and _is_number(lon)) or not (math.isfinite(lat) and math.isfinite(lon)):
        raise SegmentingError(INVALID_POINT, f"{route_id} {direction}: a point has a non-finite or non-numeric coordinate")
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        raise SegmentingError(INVALID_POINT, f"{route_id} {direction}: a point has a coordinate out of range")


def _check_route(route: object) -> tuple[str, tuple[AdoptedLeg, ...]]:
    """SG-1 and the point checks of SG-2. Returns (route_id, legs)."""
    if not isinstance(route, AdoptedRoute):
        raise SegmentingError(INVALID_ROUTE, "route must be an AdoptedRoute")
    if not isinstance(route.route_id, str) or re.search(ROUTE_ID_PATTERN, route.route_id) is None:
        raise SegmentingError(INVALID_ROUTE, "route_id does not have the contract 2 format")
    route_id = route.route_id
    if route.route_source not in SUPPORTED_ROUTE_SOURCES:
        raise SegmentingError(UNSUPPORTED_ROUTE_SOURCE, f"{route_id}: route_source must be routing or target_gpx")
    if route.trip_type not in TRIP_TYPES:
        raise SegmentingError(LEGS_DO_NOT_MATCH_TRIP_TYPE, f"{route_id}: trip_type must be one of {', '.join(TRIP_TYPES)}")
    legs = route.legs
    expected = LEG_DIRECTIONS[route.trip_type]
    if (not isinstance(legs, (tuple, list)) or len(legs) != len(expected)
            or any(not isinstance(leg, AdoptedLeg) for leg in legs)
            or tuple(leg.direction for leg in legs) != expected):
        raise SegmentingError(LEGS_DO_NOT_MATCH_TRIP_TYPE,
                              f"{route_id}: {route.trip_type} needs exactly the legs {', '.join(expected)} in order")
    for leg in legs:
        points = leg.points
        if isinstance(points, (str, bytes)) or not isinstance(points, Sequence) or len(points) < 2:
            raise SegmentingError(INVALID_LEG, f"{route_id} {leg.direction}: a leg needs at least two points")
        for point in points:
            _check_point(point, route_id, leg.direction)
    return route_id, legs


def _cut(points: tuple[GeoPoint, ...]) -> list[list]:
    """SG-3: [unrounded length, first point index, last point index] of each segment of one leg."""
    params = IngestParams()
    pieces: list[list] = []
    length, start = 0.0, 0
    for i in range(1, len(points)):
        a, b = points[i - 1], points[i]
        length += haversine_m(a.lat, a.lon, b.lat, b.lon)
        if length >= params.segment_m:
            pieces.append([length, start, i])
            length, start = 0.0, i
    last = len(points) - 1
    if length >= params.min_last_m or not pieces:
        pieces.append([length, start, last])
    else:  # a shorter remainder is merged into the previous segment
        pieces[-1][0] += length
        pieces[-1][2] = last
    return pieces


def segment_route(route: AdoptedRoute, category_scheme: str) -> SegmentedRoute:
    """Cut every leg of `route` and classify every segment with `category_scheme` (SG-1 to SG-6)."""
    c1, c2 = parse_category_scheme(category_scheme)
    route_id, legs = _check_route(route)
    params = IngestParams()

    records: list[dict] = []
    curvatures: list[float] = []
    out_legs: list[SegmentedLeg] = []
    running = 0.0
    for leg in legs:
        points = tuple(leg.points)
        along = [0.0]
        for a, b in zip(points, points[1:]):
            along.append(along[-1] + haversine_m(a.lat, a.lon, b.lat, b.lon))
        if not along[-1] > 0.0:
            raise SegmentingError(ZERO_LENGTH_LEG, f"{route_id} {leg.direction}: the leg has no length")

        first_index = len(records)
        boundaries, boundary_points = [0.0], [0]
        for length, start, end in _cut(points):
            seg_index = len(records)
            rounded = round(length, 1)
            if not rounded > 0.0:
                raise SegmentingError(ZERO_LENGTH_SEGMENT, f"{route_id} {leg.direction} seg {seg_index}: "
                                                           "the segment length rounds to 0")
            curvature = curvature_deg_per_km(list(points[start:end + 1]), length, params.resample_m)
            if curvature is None:
                raise SegmentingError(UNCLASSIFIABLE_SEGMENT, f"{route_id} {leg.direction} seg {seg_index}: "
                                                              "the curvature cannot be measured; no default category is given")
            category = classify_curvature(curvature, c1, c2)
            running += rounded
            last = points[end]
            records.append({"route_id": route_id, "seg_index": seg_index, "length_m": rounded,
                            "cum_length_m": round(running, 1), "seg_category": category,
                            "end_lat": round(last.lat, 6), "end_lon": round(last.lon, 6)})
            curvatures.append(curvature)
            boundaries.append(along[end])
            boundary_points.append(end)
        out_legs.append(SegmentedLeg(direction=leg.direction, first_seg_index=first_index,
                                     n_segments=len(records) - first_index, boundaries_m=tuple(boundaries),
                                     boundary_point_indices=tuple(boundary_points), points=points))

    return SegmentedRoute(route_id=route_id, category_scheme=category_scheme, thresholds=(c1, c2),
                          segments=tuple(records), curvatures=tuple(curvatures), legs=tuple(out_legs))
