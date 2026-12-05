"""E1 Lite geometry: familiarity and the routing-engine segments (SPEC-E1 E1-5, Issue #21).

Pure functions on track points and route points that are already in memory: nothing here opens a
file, reads a GPX or uses the network. The rules are SPEC-E1 AP-8, RE-2, RE-3 and RE-5 to RE-8
(`docs/governance/records/decisions/derivation-spec-e1.md`, transcribed in
`experiments/e1_lite/ANALYSIS_PLAN.md`):

- The trimmed track of a trip is the track `ingest.build_rows` cuts into segments: the points
  left after its cleaning and its trimming of both ends, with the frozen `IngestParams`
  (`trimmed_track`).
- Overlap and familiarity (AP-8): a sample every 100 m along the trip's trimmed track is near when
  a trimmed-track point of any reference trip lies within 50 m; runs of fewer than 3 near samples
  do not count; the share is a whole percentage with the fraction dropped (CL-E1-15), direction
  is ignored; 50 % or more is familiar. No reference trip: null (CL-E1-16).
- Landmark passes (RE-2): the track comes within 300 m of a landmark; the closest point of that
  approach is the pass; two approaches more than 2 km of track apart are two passes.
- Segments (RE-3): from a pass, the nearest later pass at least 15 km of track away with no
  landmark twice in between (both ends included); the next segment starts at its end.
- Route and ridden road (RE-5): with samples every 100 m, at least 95 % of the route's samples
  within 120 m of the sub-track and at least 95 % of the sub-track's samples within 120 m of the
  route, in the same direction.
- Sub-track times (RE-6, CL-E1-8): the sub-track's rows come from `ingest.build_rows` with the
  frozen parameters and only trim_m set to 0. The rows are timed exactly when `pace.timed_rows`
  takes every one of them (the same condition as E1-4); otherwise the segment is not compared.
  An eligible row without curvature is outside E1's input domain and is an error, not "not
  compared".
- M1 (RE-7) is E1-4's prediction on the sub-track's rows with the thresholds and pace of the
  trip's fold (pace trips) or of the research pace table (holdout trips). Engine time and M1 are
  each set against both the actual moving time and the actual ride time (RE-8).

The outputs hold names, numbers and reasons only: no coordinate, no track point, no timestamp.
Indices into the trimmed track are numbers, so a caller can find the points of a segment itself.

The 100 m, 50 m, 3 samples, 50 %, 300 m, 2 km, 15 km, 120 m and 95 % are heuristic thresholds set
before any result, not validated. Familiarity is a descriptive split. The routing-engine time is
not Google Maps or general navigation, and a segment comparison is not a whole-trip comparison.
Any number computed here from synthetic inputs is not an E1 Lite result.
"""
from __future__ import annotations

import bisect
import datetime as dt
import math
from dataclasses import dataclass, replace

import metrics  # E1-4: experiments/e1_lite/metrics.py, imported as a sibling module (no package)
from moto_copilot.ingest import IngestParams, TrackPoint, build_rows, haversine_m, to_public
from moto_copilot.ingest.segments import EARTH_RADIUS_M, TripReport, clean_points, trim_ends
from moto_copilot.pace import timed_rows

SAMPLE_STEP_M = 100.0       # AP-8, RE-5: spacing of the samples along a line
NEAR_M = 50.0               # AP-8: a sample is near within this distance of a reference point
MIN_NEAR_RUN = 3            # AP-8: a run of fewer near samples does not count
FAMILIAR_MIN_PCT = 50       # AP-8: overlap of at least this whole percentage is familiar
PASS_M = 300.0              # RE-2: a pass comes within this distance of the landmark
SEPARATE_PASS_M = 2000.0    # RE-2: approaches more than this far apart along the track are two passes
MIN_SEGMENT_M = 15000.0     # RE-3: a segment is at least this long along the track
MATCH_M = 120.0             # RE-5: a sample is on the other line within this distance
MATCH_SHARE = (95, 100)     # RE-5: at least 95 % of the samples on each side

FAMILIAR = "familiar"
UNFAMILIAR = "unfamiliar"
TRIP_ROLES = ("pace", "holdout")

REASON_ROUTE_DIFFERS = "route_differs_from_trip"        # RE-5
REASON_UNTIMED = "subtrack_has_untimed_segments"        # RE-6
# RE-7 uses E1-4's reasons: metrics.REASON_NO_PACE ("category_without_pace:<categories>") and
# metrics.REASON_NO_TRAINING (the fold has no pace table).

_LAT_WINDOW_DEG = 0.01      # about 1.1 km of latitude: wider than PASS_M, so no pass is missed


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_position(lat, lon, what: str) -> None:
    if not (_is_number(lat) and _is_number(lon) and math.isfinite(lat) and math.isfinite(lon)
            and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError(f"{what} is not a finite position in range")


# --- the trimmed track ----------------------------------------------------------------
@dataclass(frozen=True)
class _Numbered(TrackPoint):
    """A track point that remembers its position in the input, so the trimmed track can be
    mapped back to the points `ingest` cleaned it from."""
    raw_i: int = -1


@dataclass(frozen=True)
class TrimmedTrack:
    """The trimmed track of one trip, as `ingest.build_rows` sees it, and what it came from.

    points: the points left after cleaning and trimming with `params`; raw: the trip's points as
    given; raw_index: for each trimmed point its index in raw; params: the frozen IngestParams.
    Lives only in memory and is never part of an output."""
    points: tuple
    raw: tuple
    raw_index: tuple
    params: IngestParams


def trimmed_track(points, params: IngestParams) -> TrimmedTrack:
    """The trimmed track of a trip's points with the frozen params: `ingest`'s cleaning (GPS jumps
    and non-increasing times dropped) and its trimming of trim_m from each end, the same two steps
    `build_rows` starts with."""
    if not isinstance(params, IngestParams):
        raise ValueError("params must be the frozen IngestParams")
    raw = tuple(points)
    for p in raw:
        if not isinstance(p, TrackPoint):
            raise ValueError("a track point is not an ingest TrackPoint")
        _check_position(p.lat, p.lon, "a track point")
        if not (isinstance(p.time, dt.datetime) and p.time.tzinfo is not None):
            raise ValueError("a track point has no timezone-aware time")
    numbered = [_Numbered(p.lat, p.lon, p.time, i) for i, p in enumerate(raw)]
    kept, _ = clean_points(numbered, params, TripReport())
    start, end = trim_ends(kept, params.trim_m)
    raw_index = tuple(k.raw_i for k in kept[start:end])
    return TrimmedTrack(points=tuple(raw[i] for i in raw_index), raw=raw, raw_index=raw_index, params=params)


def _check_track(track) -> None:
    if not isinstance(track, TrimmedTrack):
        raise ValueError("expected a TrimmedTrack from trimmed_track()")


# --- lines, samples and lookups -------------------------------------------------------
def _cumulative(latlon: list[tuple[float, float]]) -> list[float]:
    """Distance along the line (haversine, metres) at each of its points."""
    out = [0.0]
    for (a_lat, a_lon), (b_lat, b_lon) in zip(latlon, latlon[1:]):
        out.append(out[-1] + haversine_m(a_lat, a_lon, b_lat, b_lon))
    return out


def _samples(latlon: list[tuple[float, float]], step_m: float = SAMPLE_STEP_M) -> list[tuple[float, float]]:
    """Positions every step_m along the line, starting at its first point (0, step, 2 step, ...
    up to its length); each is interpolated on the step of the line it falls on."""
    cum = _cumulative(latlon)
    total = cum[-1]
    out = []
    for k in range(int(total // step_m) + 1):
        at = k * step_m
        i = bisect.bisect_right(cum, at) - 1
        if i >= len(latlon) - 1:
            out.append(latlon[-1])
            continue
        frac = (at - cum[i]) / (cum[i + 1] - cum[i])
        (a_lat, a_lon), (b_lat, b_lon) = latlon[i], latlon[i + 1]
        out.append((a_lat + (b_lat - a_lat) * frac, a_lon + (b_lon - a_lon) * frac))
    return out


class _Plane:
    """A local equirectangular projection around one position, for lookups only."""

    def __init__(self, lat0: float, lon0: float):
        self.lat0, self.lon0 = lat0, lon0
        self.kx = EARTH_RADIUS_M * math.cos(math.radians(lat0))

    def xy(self, lat: float, lon: float) -> tuple[float, float]:
        return self.kx * math.radians(lon - self.lon0), EARTH_RADIUS_M * math.radians(lat - self.lat0)


class _PointGrid:
    """Is any of the points within radius_m (haversine) of a position? The grid only narrows the
    candidates; the decision is the haversine distance."""

    def __init__(self, plane: _Plane, points: list[tuple[float, float]], radius_m: float):
        self.plane, self.radius, self.cell = plane, radius_m, 2 * radius_m
        self.cells: dict[tuple[int, int], list[tuple[float, float]]] = {}
        for lat, lon in points:
            self.cells.setdefault(self._key(lat, lon), []).append((lat, lon))

    def _key(self, lat: float, lon: float) -> tuple[int, int]:
        x, y = self.plane.xy(lat, lon)
        return math.floor(x / self.cell), math.floor(y / self.cell)

    def any_within(self, lat: float, lon: float) -> bool:
        cx, cy = self._key(lat, lon)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for p_lat, p_lon in self.cells.get((cx + dx, cy + dy), ()):
                    if haversine_m(lat, lon, p_lat, p_lon) <= self.radius:
                        return True
        return False


def _segment_distance(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


class _LineGrid:
    """Is a position within radius_m of a polyline (any point of any of its steps)? Distances are
    taken in the local projection of the sub-track."""

    def __init__(self, plane: _Plane, latlon: list[tuple[float, float]], radius_m: float):
        self.plane, self.radius, self.cell = plane, radius_m, radius_m
        self.xy = [plane.xy(lat, lon) for lat, lon in latlon]
        self.cells: dict[tuple[int, int], list[int]] = {}
        for i, ((ax, ay), (bx, by)) in enumerate(zip(self.xy, self.xy[1:])):
            x0, x1 = math.floor((min(ax, bx) - radius_m) / self.cell), math.floor((max(ax, bx) + radius_m) / self.cell)
            y0, y1 = math.floor((min(ay, by) - radius_m) / self.cell), math.floor((max(ay, by) + radius_m) / self.cell)
            for cx in range(x0, x1 + 1):
                for cy in range(y0, y1 + 1):
                    self.cells.setdefault((cx, cy), []).append(i)

    def within(self, lat: float, lon: float) -> bool:
        px, py = self.plane.xy(lat, lon)
        for i in self.cells.get((math.floor(px / self.cell), math.floor(py / self.cell)), ()):
            (ax, ay), (bx, by) = self.xy[i], self.xy[i + 1]
            if _segment_distance(px, py, ax, ay, bx, by) <= self.radius:
                return True
        return False


def _latlon(points) -> list[tuple[float, float]]:
    return [(p.lat, p.lon) for p in points]


# --- (a) overlap and familiarity (AP-8) ----------------------------------------------------
def _whole_pct(part: int, total: int) -> int:
    """part / total x 100 as a whole percentage by integer arithmetic: the fraction is dropped
    (CL-E1-15), so 100 only when every sample is near and >= 50 exactly when part x 2 >= total."""
    return 100 * part // total


def overlap(track: TrimmedTrack, references) -> dict:
    """AP-8: the overlap of one trip with a set of reference trips (each a TrimmedTrack), and its
    familiarity. Samples every 100 m along the trip's trimmed track; a sample is near when a
    trimmed-track point of any reference lies within 50 m (direction ignored); runs of fewer than
    3 consecutive near samples do not count. overlap_pct = 100 x counted samples // all samples
    (the fraction dropped, CL-E1-15); at least 50 is familiar. With no reference trip, overlap_pct
    and familiarity are None (CL-E1-16). The caller chooses the references (the fold's other pace
    trips, or the 16 pace trips for a holdout trip)."""
    _check_track(track)
    references = list(references)
    for ref in references:
        _check_track(ref)
        if not ref.points:
            raise ValueError("a reference trip has no trimmed-track point")
    if len(track.points) < 2:
        raise ValueError("the trip's trimmed track has fewer than two points")
    samples = _samples(_latlon(track.points))
    out = {"n_samples": len(samples), "n_near": None, "overlap_pct": None, "familiarity": None}
    if not references:
        return out
    grid = _PointGrid(_Plane(*samples[0]), [pos for ref in references for pos in _latlon(ref.points)], NEAR_M)
    counted, run = 0, 0
    for lat, lon in samples:
        if grid.any_within(lat, lon):
            run += 1
            continue
        counted += run if run >= MIN_NEAR_RUN else 0
        run = 0
    counted += run if run >= MIN_NEAR_RUN else 0
    pct = _whole_pct(counted, len(samples))
    out.update(n_near=counted, overlap_pct=pct, familiarity=FAMILIAR if pct >= FAMILIAR_MIN_PCT else UNFAMILIAR)
    return out


# --- (b) landmark passes (RE-2) ------------------------------------------------------------
def _check_landmarks(landmarks) -> list[tuple[str, float, float]]:
    out, names = [], set()
    for lm in landmarks:
        if not isinstance(lm, dict):
            raise ValueError("a landmark is not a mapping with name, lat and lon")
        name = lm.get("name")
        if not (isinstance(name, str) and name):
            raise ValueError("a landmark has no name")
        if name in names:
            raise ValueError("two landmarks have the same name")
        names.add(name)
        _check_position(lm.get("lat"), lm.get("lon"), "a landmark")
        out.append((name, lm["lat"], lm["lon"]))
    return out


def landmark_passes(track: TrimmedTrack, landmarks) -> list[dict]:
    """RE-2: every pass of the trip's trimmed track by a landmark (mappings with name, lat, lon).
    An approach is the track's points within 300 m (haversine, inclusive) of the landmark; its
    closest point (the first one on a tie) is the pass. Two approaches to the same landmark whose
    within-300-m points are more than 2 km apart along the track are two passes.

    Returns {"landmark", "index", "along_m"} per pass, ordered by index and then by name, so the
    result does not depend on the order of the landmark list. index is into track.points; along_m
    is the distance along the trimmed track."""
    _check_track(track)
    marks = _check_landmarks(landmarks)
    cum = _cumulative(_latlon(track.points))
    found = []
    for name, m_lat, m_lon in marks:
        best, last = None, None
        for i, p in enumerate(track.points):
            if abs(p.lat - m_lat) > _LAT_WINDOW_DEG:
                continue
            d = haversine_m(p.lat, p.lon, m_lat, m_lon)
            if d > PASS_M:
                continue
            if best is not None and cum[i] - cum[last] > SEPARATE_PASS_M:
                found.append((best[1], name))
                best = None
            if best is None or d < best[0]:
                best = (d, i)
            last = i
        if best is not None:
            found.append((best[1], name))
    return [{"landmark": name, "index": i, "along_m": cum[i]} for i, name in sorted(found)]


# --- (c) segments (RE-3) --------------------------------------------------------------------
def select_segments(passes: list[dict]) -> list[dict]:
    """RE-3: the directed segments (from -> to) of one trip from its passes. From pass i, the
    nearest later pass j at least 15 km along the track from i, with no landmark twice from i to j
    (both included), makes a segment, and the next search starts at j; when there is no such j,
    the search starts again at the next pass. The passes are taken in the order of index, then
    name, whatever order they are given in."""
    for p in passes:
        if not (isinstance(p, dict) and isinstance(p.get("landmark"), str) and isinstance(p.get("index"), int)
                and not isinstance(p.get("index"), bool) and _is_number(p.get("along_m"))
                and math.isfinite(p["along_m"])):
            raise ValueError("a pass is not {landmark, index, along_m}")
    ordered = sorted(passes, key=lambda p: (p["index"], p["landmark"]))
    for a, b in zip(ordered, ordered[1:]):
        if b["along_m"] < a["along_m"]:
            raise ValueError("the passes' distances along the track do not follow their order")
    out, i = [], 0
    while i < len(ordered) - 1:
        seen, chosen = {ordered[i]["landmark"]}, None
        for j in range(i + 1, len(ordered)):
            if ordered[j]["landmark"] in seen:
                break
            seen.add(ordered[j]["landmark"])
            if ordered[j]["along_m"] - ordered[i]["along_m"] >= MIN_SEGMENT_M:
                chosen = j
                break
        if chosen is None:
            i += 1
            continue
        start, end = ordered[i], ordered[chosen]
        out.append({"from": start["landmark"], "to": end["landmark"], "start_index": start["index"],
                    "end_index": end["index"], "along_m": end["along_m"] - start["along_m"]})
        i = chosen
    return out


def _check_segment(track: TrimmedTrack, segment) -> tuple[int, int]:
    if not isinstance(segment, dict):
        raise ValueError("a segment is not a mapping")
    s, e = segment.get("start_index"), segment.get("end_index")
    if not (isinstance(s, int) and isinstance(e, int) and not isinstance(s, bool) and not isinstance(e, bool)
            and 0 <= s < e < len(track.points)):
        raise ValueError("the segment's indices are not an increasing pair inside the trimmed track")
    for key in ("from", "to"):
        if not (isinstance(segment.get(key), str) and segment[key]):
            raise ValueError(f"the segment has no {key!r} landmark")
    return s, e


def _identity(segment: dict) -> dict:
    return {key: segment[key] for key in ("from", "to", "start_index", "end_index")}


# --- (d) route and ridden road (RE-5) -----------------------------------------------------------
def route_match(track: TrimmedTrack, segment: dict, route_points) -> dict:
    """RE-5: does the engine's route (a sequence of (lat, lon), e.g. a decoded polyline) follow
    the sub-track of the segment (track.points from start_index to end_index, both included)?

    Both lines are sampled every 100 m. matched: at least 95 % of the route's samples lie within
    120 m of the sub-track line, at least 95 % of the sub-track's samples lie within 120 m of the
    route line, and the direction is the same: the sub-track sample nearest the route's first point
    comes strictly before the one nearest its last point. Otherwise the segment is not compared
    (route_differs_from_trip)."""
    _check_track(track)
    s, e = _check_segment(track, segment)
    route = []
    for p in route_points:
        if not (isinstance(p, (tuple, list)) and len(p) == 2):
            raise ValueError("a route point is not a (lat, lon) pair")
        _check_position(p[0], p[1], "a route point")
        route.append((p[0], p[1]))
    if len(route) < 2:
        raise ValueError("the route has fewer than two points")
    sub = _latlon(track.points[s:e + 1])
    plane = _Plane(*sub[0])
    sub_samples, route_samples = _samples(sub), _samples(route)
    sub_line, route_line = _LineGrid(plane, sub, MATCH_M), _LineGrid(plane, route, MATCH_M)
    route_within = sum(1 for lat, lon in route_samples if sub_line.within(lat, lon))
    trip_within = sum(1 for lat, lon in sub_samples if route_line.within(lat, lon))

    def nearest(lat: float, lon: float) -> int:
        return min(range(len(sub_samples)), key=lambda k: haversine_m(lat, lon, *sub_samples[k]))

    same_direction = nearest(*route[0]) < nearest(*route[-1])
    share, whole = MATCH_SHARE
    matched = (same_direction and whole * route_within >= share * len(route_samples)
               and whole * trip_within >= share * len(sub_samples))
    return {**_identity(segment), "n_route_samples": len(route_samples), "n_route_samples_within": route_within,
            "n_trip_samples": len(sub_samples), "n_trip_samples_within": trip_within,
            "same_direction": same_direction, "matched": matched,
            "reason": None if matched else REASON_ROUTE_DIFFERS}


# --- (e) sub-track rows and actual times (RE-6) ---------------------------------------------------
def _timed(rows: list[dict], trip_id: str) -> list[dict]:
    """The rows pace.timed_rows takes (E1-4's condition; the holdout trips' rows are checked as
    copies relabelled pace, as E1-4 does). Raises for an eligible row outside E1's input domain."""
    return timed_rows([dict(r, trip_role="pace") for r in rows], [trip_id])


def segment_rows(track: TrimmedTrack, segment: dict, *, trip_id: str, trip_role: str, route_id) -> dict:
    """RE-6: the sub-track's rows and actual times. The sub-track runs from the segment's
    start_index to its end_index (both included). `ingest.build_rows` gets the trip's points from
    the first to the last of these (with any point its cleaning drops in between, so a GPS jump
    marks a segment suspect as in the whole trip), with the frozen params and only trim_m set to 0.

    The rows (public version, no start_time) are timed when pace.timed_rows takes all of them;
    then actual_moving_s = sum moving_time_s and actual_ride_s = sum (moving_time_s +
    short_stop_time_s). Otherwise the segment is not compared (subtrack_has_untimed_segments) and
    the actual times are None. An eligible row without curvature is an error (CL-E1-8). A stop
    event that crosses the sub-track's ends counts only inside them (a known approximation)."""
    _check_track(track)
    s, e = _check_segment(track, segment)
    if not (isinstance(trip_id, str) and trip_id):
        raise ValueError("trip_id must be a non-empty string")
    if trip_role not in TRIP_ROLES:
        raise ValueError(f"trip_role must be one of {TRIP_ROLES}")
    raw = list(track.raw[track.raw_index[s]:track.raw_index[e] + 1])
    private, _ = build_rows(raw, trip_id=trip_id, trip_role=trip_role, route_id=route_id,
                            params=replace(track.params, trim_m=0.0))
    rows = to_public(private)
    if not rows:
        raise ValueError("the sub-track gives no rows")
    timed = _timed(rows, trip_id)
    out = {**_identity(segment), "n_rows": len(rows), "rows": rows, "timed": len(timed) == len(rows),
           "reason": None, "actual_moving_s": None, "actual_ride_s": None}
    if out["timed"]:
        out["actual_moving_s"] = sum(r["moving_time_s"] for r in rows)
        out["actual_ride_s"] = sum(r["moving_time_s"] + r["short_stop_time_s"] for r in rows)
    else:
        out["reason"] = REASON_UNTIMED
    return out


# --- (f) M1 and the engine time on one segment (RE-7, RE-8) ----------------------------------------
def _m1(rows: list[dict], fold: dict) -> tuple[dict | None, str | None]:
    """E1-4's prediction of the rows with the fold's (or the research table's) thresholds and pace:
    ({"m1_moving_s", "m1_ride_s"}, None), or (None, reason) when it cannot predict them."""
    for key in ("trip_id", "category_scheme", "pace", "baselines"):
        if key not in fold:
            raise ValueError(f"the E1-4 trip record has no {key!r}")
    if fold["trip_id"] != rows[0]["trip_id"]:
        raise ValueError("the E1-4 trip record is for another trip")
    if fold["category_scheme"] is None:
        return None, metrics.REASON_NO_TRAINING
    c1_max, c2_max = metrics.thresholds_from_scheme(fold["category_scheme"])
    record = {"compared": False, "reason": None, "groups": {}}
    metrics._compare_trip(record, rows, c1_max, c2_max, fold["pace"], fold["baselines"])
    if not record["compared"]:
        return None, record["reason"]
    group = record["groups"]["all"]
    return {"m1_moving_s": group["m1_moving_s"], "m1_ride_s": group["m1_ride_s"]}, None


def segment_comparison(timing: dict, match: dict, fold: dict, *, engine_time_s: float) -> dict:
    """RE-7, RE-8: one segment's M1 predictions and engine time against its actual times.

    timing is segment_rows(...), match is route_match(...) for the same segment, fold is the E1-4
    trip record of the same trip (from metrics.loo_comparison for a pace trip: its fold's
    category_scheme and pace; from metrics.holdout_comparison for a holdout trip: the research pace
    table's), engine_time_s the engine time of the adopted route snapshot (outbound; RE-4).

    Not compared, with the first reason in this order: the route differs from the trip (RE-5), the
    sub-track has untimed rows (RE-6), the fold cannot predict a category (RE-7). Otherwise errors
    e = (predicted - actual) / actual for engine time against actual moving and actual ride time,
    M1 moving against actual moving, and M1 ride against actual ride; the two time definitions are
    reported side by side and neither is claimed to be the engine's."""
    if not (_is_number(engine_time_s) and math.isfinite(engine_time_s) and engine_time_s > 0):
        raise ValueError("engine_time_s must be a finite number above 0")
    ident = {key: timing.get(key) for key in ("from", "to", "start_index", "end_index")}
    if ident != {key: match.get(key) for key in ident}:
        raise ValueError("timing and match are for different segments")
    out = {**ident, "compared": False, "reason": None, "engine_time_s": engine_time_s,
           "actual_moving_s": timing["actual_moving_s"], "actual_ride_s": timing["actual_ride_s"],
           "m1_moving_s": None, "m1_ride_s": None, "errors": None}
    if not match["matched"]:
        out["reason"] = REASON_ROUTE_DIFFERS
        return out
    if not timing["timed"]:
        out["reason"] = REASON_UNTIMED
        return out
    rows = timing["rows"]
    if len(_timed(rows, rows[0]["trip_id"])) != len(rows):
        raise ValueError("timing says timed but pace.timed_rows does not take every row")
    m1, reason = _m1(rows, fold)
    if m1 is None:
        out["reason"] = reason
        return out
    moving, ride = timing["actual_moving_s"], timing["actual_ride_s"]
    out.update(m1, compared=True, errors={
        "engine_vs_moving": (engine_time_s - moving) / moving,
        "engine_vs_ride": (engine_time_s - ride) / ride,
        "m1_moving_vs_moving": (m1["m1_moving_s"] - moving) / moving,
        "m1_ride_vs_ride": (m1["m1_ride_s"] - ride) / ride,
    })
    return out
