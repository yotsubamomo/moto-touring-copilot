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

"Without regard to direction" means: whether a sample is near does not use the direction of travel
of a trip or of the route, the order of the points or their time. Reversing or reordering the
points of a listed track does not change the result.

Known limits of the algorithm (SPEC-RTE CL-RTE-2). They follow from RS-3 to RS-5 and are not
defects; the value can differ from what a reader might expect in these cases:

- Sampling starts at the first point of each leg. The same polyline ridden the other way is
  sampled at other positions, so its value can differ.
- Only track points are compared, not the lines between them. Where track points are more than
  about 100 m apart (a recording gap, a sparse recording), the same road is under-counted, down to 0.
- A leg shorter than 200 m has fewer than 3 samples and is never counted.
- A road that crosses the route at a small angle can be counted.

Every failure raises `CoverageError` before anything is returned; there is no partial result.
An exception raised by an object the caller supplied (`trip_ids`, `tracks`, a track, a track
point, the route, or a count given to `share_pct`) while it is read or checked is replaced by a
`CoverageError` with a fixed reason (CL-RTE-1), whatever its type: a `CoverageError` (or a
subclass) raised by the caller's code is replaced too, so the reason is always the module's own
and the message carries no value. The original exception is not chained (`__cause__` and
`__context__` are `None`), and neither is an exception the caller is handling when it calls this
module. A point that has no `lat` or no `lon` at all is an invalid point; an exception raised
while reading an attribute the point does define is a read failure of the track. Which of the two
applies is decided after the read has failed, from the static structure: the point defines the
attribute when a static lookup finds it on the point or its class, or when the class has a dynamic
attribute hook (`__getattr__`, or a `__getattribute__` that is not the built-in one). This says
what this module does, not how every failing getter is classified; both cases are a `CoverageError`
with a fixed reason and no value. Exceptions that are not `Exception` subclasses (for example
`KeyboardInterrupt`) pass.

Whether a listed trip has a track is decided by `trip_id in tracks`; an exception that the
caller's mapping handles internally cannot be observed (CL-RTE-3).

Privacy (DD-RTE-3): the tracks come from the rider's private rides and the route may start next to
the rider's home. This module opens no file, sends no request and does not log; the result carries
no coordinate, and error messages carry only a fixed reason (never a coordinate, a track point,
a trip id or a path).
"""
from __future__ import annotations

import bisect
import inspect
import math
import types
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


def _detached(error: CoverageError) -> CoverageError:
    """The module's own error with no chain: `__cause__` and `__context__` cleared.

    A CoverageError raised while the caller of a public function is already handling another
    exception gets that exception as its `__context__` at the moment it is raised. The public
    functions clear both fields and re-raise the same object inside the handler for that object,
    where Python does not set `__context__` again, so the outer exception never travels with it.
    """
    error.__cause__ = None
    error.__context__ = None
    error.__suppress_context__ = False
    return error


def share_pct(n: int, total: int) -> int:
    """RS-6: 0 when n is 0, otherwise max(1, 100 * n // total), by integer arithmetic.

    The two counts are read as plain ints first (CL-RTE-1): an exception raised by a count object
    while it is checked or converted becomes CoverageError(invalid_counts) without its values.
    The error has no chain, also when it is raised while the caller handles another exception.
    """
    try:
        return _share_pct(n, total)
    except CoverageError as error:
        raise _detached(error)


def _share_pct(n: int, total: int) -> int:
    counts = []
    for value in (n, total):
        kind, plain = _call(INVALID_COUNTS, "the counts could not be read", _plain_count, value)
        if kind != "int":
            raise CoverageError(INVALID_COUNTS, "the counts must be integers")
        counts.append(plain)
    n, total = counts  # plain ints: no caller code runs below
    if total < 1 or n < 0 or n > total:
        raise CoverageError(INVALID_COUNTS, "the counts need 0 <= n <= N and N >= 1")
    if n == 0:
        return 0
    return max(1, 100 * n // total)


# --- reading what the caller supplied (CL-RTE-1) -------------------------------------------------
# Every operation on an object the caller supplied runs inside `_call`, through a reader that only
# performs those operations and returns plain values: a reader never raises an error of this
# module. So every exception `_call` catches comes from the caller's objects, whatever its type
# (CoverageError and its subclasses included), and is replaced. The module's own checks run on the
# plain values afterwards, outside `_call`.

def _call(reason: str, detail: str, reader, *args):
    """`reader(*args)`; any `Exception` it raises becomes CoverageError(reason, detail).

    The replacement is always a new CoverageError of exactly that type, with the stage's fixed
    reason and detail; nothing of the caught exception (its type, reason, message, attributes or
    chain) is kept. It is raised after the `except` block has ended, so its `__cause__` and
    `__context__` are `None`. `BaseException`s that are not `Exception`s are not caught.
    """
    failed = False
    try:
        result = reader(*args)
    except Exception:
        failed = True
    if failed:
        raise CoverageError(reason, detail)
    return result


def _plain_count(value: object) -> tuple[str, int | None]:
    """Reader: ("int", plain int) for an int that is not a bool, otherwise (kind, None)."""
    if isinstance(value, bool):
        return "bool", None
    if isinstance(value, int):
        return "int", int.__int__(value)
    return "other", None


def _plain_number(value: object) -> tuple[str, float | int | None]:
    """Reader: ("float", plain float), ("int", plain int), or ("other", None) (a bool is other)."""
    if isinstance(value, bool):
        return "other", None
    if isinstance(value, float):
        return "float", float.__float__(value)
    if isinstance(value, int):
        return "int", int.__int__(value)
    return "other", None


def _absent(obj: object, name: str) -> bool:
    """Is `name` not an attribute of `obj` at all? True only when neither the object nor its class
    defines it and the class has no dynamic attribute hook (`__getattr__`, or a `__getattribute__`
    that is not a built-in one). Decided from the object's structure, never from an exception."""
    if inspect.getattr_static(obj, name, _MISSING) is not _MISSING:
        return False
    cls = type(obj)
    if inspect.getattr_static(cls, "__getattr__", _MISSING) is not _MISSING:
        return False
    return isinstance(inspect.getattr_static(cls, "__getattribute__", _MISSING), types.WrapperDescriptorType)


def _attribute(obj: object, name: str):
    """Reader: `obj.<name>`, or _MISSING when the object has no such attribute at all (`_absent`).

    Any exception raised while reading an attribute the object does define (for example by a
    property, whatever the exception's type, `AttributeError` included) is passed on to `_call`,
    which turns it into the stage's read failure.
    """
    try:
        return getattr(obj, name)
    except Exception:
        if _absent(obj, name):
            return _MISSING
        raise


def _plain_point(point: object):
    """Reader: the plain (kind, value) of `lat` and of `lon`, or None when either is not an attribute
    of the point at all."""
    lat = _attribute(point, "lat")
    lon = _attribute(point, "lon")
    if lat is _MISSING or lon is _MISSING:
        return None
    return _plain_number(lat), _plain_number(lon)


def _plain_sequence(points: object):
    """Reader: the items of a sequence as a list, or None when it is not a sequence (or is a string)."""
    if isinstance(points, (str, bytes)) or not isinstance(points, Sequence):
        return None
    return list(points)


def _plain_text(value: object):
    """Reader: a plain copy of a string, or None when it is not a string."""
    return str.__str__(value) if isinstance(value, str) else None


def _plain_trip_ids(trip_ids: object):
    """Reader: the listed ids, each a plain string copy or None when it is not a string; None when
    `trip_ids` is not a list or tuple."""
    if isinstance(trip_ids, (str, bytes)) or not isinstance(trip_ids, (tuple, list)):
        return None
    return [_plain_text(trip_id) for trip_id in list(trip_ids)]


def _plain_route(route: object):
    """Reader: (trip_type, [(direction, points), ...]) of an AdoptedRoute with plain strings and
    the legs' raw point sequences; None when it is not an AdoptedRoute; legs None when they are not
    a list or tuple of AdoptedLeg."""
    if not isinstance(route, AdoptedRoute):
        return None
    trip_type = _plain_text(route.trip_type)
    legs = route.legs
    if not isinstance(legs, (tuple, list)):
        return trip_type, None
    legs = list(legs)
    if any(not isinstance(leg, AdoptedLeg) for leg in legs):
        return trip_type, None
    return trip_type, [(_plain_text(leg.direction), leg.points) for leg in legs]


def _lookup(tracks: object, trip_id: str):
    """Reader: (present, track) for one listed trip; only `in` and `[]` with that key are used."""
    if not bool(trip_id in tracks):
        return False, None
    return True, tracks[trip_id]


def _coordinate(number: tuple[str, float | int | None], what: str) -> float:
    """A finite float from a plain (kind, value) pair; otherwise CoverageError."""
    kind, value = number
    if kind == "float":
        if not math.isfinite(value):
            raise CoverageError(INVALID_POINT, f"a {what} point has a non-finite coordinate")
        return value
    if kind != "int":
        raise CoverageError(INVALID_POINT, f"a {what} point has a non-numeric coordinate")
    if not -1000 <= value <= 1000:  # far out of range; checked before the float conversion
        raise CoverageError(INVALID_POINT, f"a {what} point has a coordinate out of range")
    return float(value)


def _points(points: object, what: str, reason: str, detail: str) -> list[tuple[float, float]]:
    """The (lat, lon) of every point; caller operations through `_call(reason, detail, ...)`."""
    items = _call(reason, detail, _plain_sequence, points)
    if items is None:
        raise CoverageError(INVALID_TRACK if what == "track" else INVALID_LEG, f"a {what} must be a sequence of points")
    out = []
    for point in items:
        plain = _call(reason, detail, _plain_point, point)
        if plain is None:
            raise CoverageError(INVALID_POINT, f"every {what} point needs lat and lon")
        lat, lon = _coordinate(plain[0], what), _coordinate(plain[1], what)
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
            raise CoverageError(INVALID_POINT, f"a {what} point has a coordinate out of range")
        out.append((lat, lon))
    return out


_ROUTE_UNREADABLE = "the route could not be read"


def _route_legs(route: object) -> list[tuple[str, list[tuple[float, float]]]]:
    """The legs of the route in order, as (direction, positions); the layout must match trip_type.
    The directions returned are the module's own strings, not the caller's objects."""
    plain = _call(INVALID_ROUTE, _ROUTE_UNREADABLE, _plain_route, route)
    if plain is None:
        raise CoverageError(INVALID_ROUTE, "route must be an AdoptedRoute")
    trip_type, legs = plain
    expected = LEG_DIRECTIONS.get(trip_type) if trip_type is not None else None
    if (expected is None or legs is None or len(legs) != len(expected)
            or any(direction != wanted for (direction, _), wanted in zip(legs, expected))):
        raise CoverageError(LEGS_DO_NOT_MATCH_TRIP_TYPE, "one_way needs the leg outbound; "
                                                         "round_trip needs outbound then return")
    out = []
    for (_, points), direction in zip(legs, expected):
        positions = _points(points, "route", INVALID_ROUTE, _ROUTE_UNREADABLE)
        if len(positions) < 2:
            raise CoverageError(INVALID_LEG, f"the {direction} leg needs at least two points")
        out.append((direction, positions))
    return out


def _trip_ids(trip_ids: object) -> list[str]:
    """The listed trip ids as plain strings (copies; the caller's objects are not kept)."""
    plain = _call(INVALID_TRIP_IDS, "trip_ids could not be read", _plain_trip_ids, trip_ids)
    if plain is None:
        raise CoverageError(INVALID_TRIP_IDS, "trip_ids must be a list of trip ids")
    if any(trip_id is None or not trip_id for trip_id in plain):
        raise CoverageError(INVALID_TRIP_IDS, "every trip id must be a non-empty string")
    if len(set(plain)) != len(plain):
        raise CoverageError(DUPLICATE_TRIP_ID, "trip_ids has a trip more than once")
    return plain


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
    otherwise be `None`. Only the keys listed in `trip_ids` are looked up in `tracks`. A CoverageError
    has no chain, also when it is raised while the caller handles another exception.
    """
    try:
        return _compute_ridden_share(route, trip_ids, tracks)
    except CoverageError as error:
        raise _detached(error)


def _compute_ridden_share(route: AdoptedRoute, trip_ids: Sequence[str],
                          tracks: Mapping[str, Sequence[object]]) -> RouteCoverage:
    legs = _route_legs(route)
    listed = _trip_ids(trip_ids)
    if not _call(INVALID_TRACKS, "tracks could not be read", isinstance, tracks, Mapping):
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
        present, track = _call(INVALID_TRACKS, "a listed trip could not be looked up in tracks", _lookup, tracks, trip_id)
        if not present:
            comparable = False
            continue
        positions = _points(track, "track", INVALID_TRACK, "a listed track could not be read")
        if not positions:
            comparable = False
        track_positions.extend(positions)
    if not comparable:  # RS-2: no pace trip, or a listed trip that cannot be compared
        return RouteCoverage(ridden_share_pct=None, n_counted=None, n_samples=total)

    index = _NearIndex(track_positions)
    counted = sum(_counted(samples, index) for samples in leg_samples)
    return RouteCoverage(ridden_share_pct=_share_pct(counted, total), n_counted=counted, n_samples=total)
