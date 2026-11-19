"""How much of a route lies near the pace trips' tracks: `ridden_share_pct` (SPEC-RTE RTE-3, RS-1 to RS-8).

Input: one `AdoptedRoute`, the `trip_ids` of the pace table's header (the trips the pace table was
built from) and a mapping `trip_id -> that trip's trimmed track points` given by the caller. Output:
a `RouteCoverage` with `ridden_share_pct` (an integer 0 .. 100, or `None`) and the two counts n and N.

Rules (SPEC-RTE section 4.7):

- RS-1: only the tracks of the trips listed in `trip_ids` are used. Any other key of the mapping
  (a holdout trip, an excluded trip) is never looked up, read or checked. A track point is anything
  with `lat` and `lon`; its time, if it has one, is not read.
- RS-2: the result is `None` when `trip_ids` is empty, when a listed trip has no track in the
  mapping, or when a listed trip's track has no point; a partial set of tracks is never used.
  A trip listed twice, or a coordinate that is not finite or is out of range (route or listed
  track), is an error, not a `None`.
- RS-3: every leg is sampled on its own, along its polyline at 0, 100, 200 .. floor(L / 100) x 100 m
  (L is the leg's haversine length), each sample interpolated on the step of the line it falls on.
  The start is always a sample; the end only when L is a multiple of 100 m.
- RS-4: a sample is near when some point of some listed track lies within 50 m (haversine) of it.
  Track points are not interpolated; direction is ignored.
- RS-5: inside one leg, consecutive near samples form a run; a run of fewer than 3 samples does
  not count. Runs never join across legs. n = counted samples of all legs; N = samples of all legs.
- RS-6: n = 0 gives 0; otherwise max(1, 100 * n // N): the fraction is dropped, but a route with
  any counted sample gets at least 1.

What the number means (RS-8): it only says what share of the route's geometry lies near the
geometry of the pace trips' tracks. It does not guarantee that the rider rode the same road, and it
does not stand for every road the rider has ridden. The 100 m spacing, the 50 m distance and the
3-sample run are MVP settings that have not been checked against real data. The value is for
information only: it does not change any rule result and is not graded.

Every failure raises `CoverageError` before anything is returned; there is no partial result.

Privacy (DD-RTE-3): the tracks come from the rider's private rides and the route may start next to
the rider's home. This module opens no file, sends no request and does not log; the result carries
no coordinate, and error messages carry only a fixed reason (never a coordinate, a track point,
a trip id or a path).
"""
from __future__ import annotations

import bisect
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from ..ingest import haversine_m
from ..routing import AdoptedLeg, AdoptedRoute

SAMPLE_STEP_M = 100.0   # RS-3: spacing of the samples along each leg
NEAR_M = 50.0           # RS-4: a sample is near within this distance of a listed track point
MIN_RUN = 3             # RS-5: a run of fewer near samples does not count

LEG_DIRECTIONS = {"one_way": ("outbound",), "round_trip": ("outbound", "return")}  # SPEC-R1 R1-4 (f)

# Reason codes carried by CoverageError (fixed strings; never a coordinate or a trip id).
INVALID_ROUTE = "invalid_route"
LEGS_DO_NOT_MATCH_TRIP_TYPE = "legs_do_not_match_trip_type"
INVALID_LEG = "invalid_leg"
ZERO_LENGTH_LEG = "zero_length_leg"
INVALID_TRIP_IDS = "invalid_trip_ids"
DUPLICATE_TRIP_ID = "duplicate_trip_id"
INVALID_TRACKS = "invalid_tracks"
INVALID_TRACK = "invalid_track"
INVALID_POINT = "invalid_point"
INVALID_COUNTS = "invalid_counts"

_MISSING = object()


class CoverageError(ValueError):
    """Input that cannot be compared (corrupt, not merely missing). `reason` is a fixed code."""

    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


@dataclass(frozen=True)
class RouteCoverage:
    """`ridden_share_pct` (RS-6; `None` in the RS-2 cases) and the counts behind it (RS-7).

    `n_counted` is n, the samples in runs of at least 3 near samples (`None` when the value is
    `None`); `n_samples` is N, the samples of all legs. No coordinate is kept here.
    """

    ridden_share_pct: int | None
    n_counted: int | None
    n_samples: int


def share_pct(n: int, total: int) -> int:
    """RS-6: 0 when n is 0, otherwise max(1, 100 * n // total), by integer arithmetic."""
    for value in (n, total):
        if not isinstance(value, int) or isinstance(value, bool):
            raise CoverageError(INVALID_COUNTS, "the counts must be integers")
    if total < 1 or n < 0 or n > total:
        raise CoverageError(INVALID_COUNTS, "the counts need 0 <= n <= N and N >= 1")
    if n == 0:
        return 0
    return max(1, 100 * n // total)


# --- input checks --------------------------------------------------------------------------------

def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _position(point: object, what: str) -> tuple[float, float]:
    """(lat, lon) of a point that has finite, in-range `lat` and `lon`; otherwise CoverageError."""
    lat, lon = getattr(point, "lat", _MISSING), getattr(point, "lon", _MISSING)
    if lat is _MISSING or lon is _MISSING:
        raise CoverageError(INVALID_POINT, f"every {what} point needs lat and lon")
    if not (_is_number(lat) and _is_number(lon)):
        raise CoverageError(INVALID_POINT, f"a {what} point has a non-numeric coordinate")
    if (isinstance(lat, float) and not math.isfinite(lat)) or (isinstance(lon, float) and not math.isfinite(lon)):
        raise CoverageError(INVALID_POINT, f"a {what} point has a non-finite coordinate")
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise CoverageError(INVALID_POINT, f"a {what} point has a coordinate out of range")
    return float(lat), float(lon)


def _points(points: object, what: str) -> list[tuple[float, float]]:
    if isinstance(points, (str, bytes)) or not isinstance(points, Sequence):
        raise CoverageError(INVALID_TRACK if what == "track" else INVALID_LEG, f"a {what} must be a sequence of points")
    return [_position(point, what) for point in points]


def _route_legs(route: object) -> list[tuple[str, list[tuple[float, float]]]]:
    """The legs of the route in order, as (direction, positions); the layout must match trip_type."""
    if not isinstance(route, AdoptedRoute):
        raise CoverageError(INVALID_ROUTE, "route must be an AdoptedRoute")
    expected = LEG_DIRECTIONS.get(route.trip_type) if isinstance(route.trip_type, str) else None
    legs = route.legs
    if (expected is None or not isinstance(legs, (tuple, list)) or len(legs) != len(expected)
            or any(not isinstance(leg, AdoptedLeg) for leg in legs)
            or tuple(leg.direction for leg in legs) != expected):
        raise CoverageError(LEGS_DO_NOT_MATCH_TRIP_TYPE, "one_way needs the leg outbound; "
                                                         "round_trip needs outbound then return")
    out = []
    for leg in legs:
        positions = _points(leg.points, "route")
        if len(positions) < 2:
            raise CoverageError(INVALID_LEG, f"the {leg.direction} leg needs at least two points")
        out.append((leg.direction, positions))
    return out


def _trip_ids(trip_ids: object) -> list[str]:
    if isinstance(trip_ids, (str, bytes)) or not isinstance(trip_ids, (tuple, list)):
        raise CoverageError(INVALID_TRIP_IDS, "trip_ids must be a list of trip ids")
    if any(not isinstance(trip_id, str) or not trip_id for trip_id in trip_ids):
        raise CoverageError(INVALID_TRIP_IDS, "every trip id must be a non-empty string")
    if len(set(trip_ids)) != len(trip_ids):
        raise CoverageError(DUPLICATE_TRIP_ID, "trip_ids has a trip more than once")
    return list(trip_ids)


# --- geometry ------------------------------------------------------------------------------------

def _cumulative(positions: list[tuple[float, float]]) -> list[float]:
    """Haversine distance along the line at each of its points."""
    out = [0.0]
    for (a_lat, a_lon), (b_lat, b_lon) in zip(positions, positions[1:]):
        out.append(out[-1] + haversine_m(a_lat, a_lon, b_lat, b_lon))
    return out


def _sample_leg(positions: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """RS-3: positions at 0, 100 .. floor(L / 100) x 100 m along the line, interpolated on the step
    each falls on (the end only when L is a multiple of 100 m)."""
    cum = _cumulative(positions)
    out = []
    for k in range(int(cum[-1] // SAMPLE_STEP_M) + 1):
        at = k * SAMPLE_STEP_M
        i = bisect.bisect_right(cum, at) - 1
        if i >= len(positions) - 1:
            out.append(positions[-1])
            continue
        frac = (at - cum[i]) / (cum[i + 1] - cum[i])
        (a_lat, a_lon), (b_lat, b_lon) = positions[i], positions[i + 1]
        out.append((a_lat + (b_lat - a_lat) * frac, a_lon + (b_lon - a_lon) * frac))
    return out


class _NearIndex:
    """Is any of the track points within NEAR_M (haversine) of a position?

    The points are put in a grid of 100 m cubes on the sphere's 3D coordinates. The straight-line
    distance between two positions is never more than their haversine distance, so every point
    within 50 m lies in the position's cube or one of its 26 neighbours. The grid only narrows the
    candidates; the decision is `haversine_m(...) <= NEAR_M`.
    """

    _RADIUS_M = 6_371_000.0
    _CELL_M = 2 * NEAR_M

    def __init__(self, positions: list[tuple[float, float]]):
        self.cells: dict[tuple[int, int, int], list[tuple[float, float]]] = {}
        for lat, lon in positions:
            self.cells.setdefault(self._key(lat, lon), []).append((lat, lon))

    def _key(self, lat: float, lon: float) -> tuple[int, int, int]:
        p, q = math.radians(lat), math.radians(lon)
        r = self._RADIUS_M
        x, y, z = r * math.cos(p) * math.cos(q), r * math.cos(p) * math.sin(q), r * math.sin(p)
        return math.floor(x / self._CELL_M), math.floor(y / self._CELL_M), math.floor(z / self._CELL_M)

    def near(self, lat: float, lon: float) -> bool:
        cx, cy, cz = self._key(lat, lon)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for p_lat, p_lon in self.cells.get((cx + dx, cy + dy, cz + dz), ()):
                        if haversine_m(lat, lon, p_lat, p_lon) <= NEAR_M:
                            return True
        return False


def _counted(samples: list[tuple[float, float]], index: _NearIndex) -> int:
    """RS-5 inside one leg: the near samples that are in runs of at least MIN_RUN."""
    counted, run = 0, 0
    for lat, lon in samples:
        if index.near(lat, lon):
            run += 1
            continue
        counted += run if run >= MIN_RUN else 0
        run = 0
    return counted + (run if run >= MIN_RUN else 0)


# --- the value -----------------------------------------------------------------------------------

def compute_ridden_share(route: AdoptedRoute, trip_ids: Sequence[str],
                         tracks: Mapping[str, Sequence[object]]) -> RouteCoverage:
    """`ridden_share_pct` of `route` against the trimmed tracks of the pace trips `trip_ids` (RS-1 to RS-7).

    Every check runs before any value is returned: a broken route, broken `trip_ids`, a mapping that
    is not a mapping, or a listed track with a broken point is an error even when the result would
    otherwise be `None`. Only the keys listed in `trip_ids` are looked up in `tracks`.
    """
    legs = _route_legs(route)
    listed = _trip_ids(trip_ids)
    if not isinstance(tracks, Mapping):
        raise CoverageError(INVALID_TRACKS, "tracks must be a mapping from trip id to track points")

    leg_samples = []
    for direction, positions in legs:
        cum = _cumulative(positions)
        if not cum[-1] > 0.0:
            raise CoverageError(ZERO_LENGTH_LEG, f"the {direction} leg has no length")
        leg_samples.append(_sample_leg(positions))
    total = sum(len(samples) for samples in leg_samples)

    track_positions: list[tuple[float, float]] = []
    comparable = bool(listed)
    for trip_id in listed:  # RS-1: only the listed keys are ever looked up
        if trip_id not in tracks:
            comparable = False
            continue
        positions = _points(tracks[trip_id], "track")
        if not positions:
            comparable = False
        track_positions.extend(positions)
    if not comparable:  # RS-2: no pace trip, or a listed trip that cannot be compared
        return RouteCoverage(ridden_share_pct=None, n_counted=None, n_samples=total)

    index = _NearIndex(track_positions)
    counted = sum(_counted(samples, index) for samples in leg_samples)
    return RouteCoverage(ridden_share_pct=share_pct(counted, total), n_counted=counted, n_samples=total)
