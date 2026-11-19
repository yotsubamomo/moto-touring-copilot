"""SPEC-RTE SRTE-AC2 (Issue #27, RTE-4 AC(5) and AC(6)): the G-RTE chain on synthetic data.

get_route -> RTE-1 (segment_route, inside build_catalog) -> RTE-2 (build_catalog) -> RTE-3
(compute_ridden_share) -> RTE-4 (check_category_scheme, rebuild_catalog) -> pace.compute_eta. Every
step calls the real function; no intermediate result is written by hand.

Everything is synthetic (E-3, H-2):
- Positions are made by formula as x metres east and y metres north of 0 deg N, 0 deg E (open ocean),
  so no coordinate here is a place anyone rides. The outbound shape is straight for 1 km and then
  follows sine waves (250 m period, 8 m and 25 m amplitude) to get three different curvatures; the
  return of the engine route is a straight line 140 m north of it.
- The round-trip routing route is a synthetic engine reply (the engine double of
  tests/test_routing_engine.py), stored in a SnapshotStore in pytest's tmp_path and read back with
  `get_route` in Snapshot Mode; the two target GPX routes are synthetic GPX bytes read by `get_route`.
- Stations (`SYN-ST-...`), waypoints and names (`Synthetic ...`) are invented. The pace trips T901 to
  T903 and the unlisted trip T999 have invented ids, tracks and derived segment values.

No test opens a network connection (any socket use fails) and no file is written outside tmp_path
(any other write fails). The `ridden_share_pct` values are asserted against values worked out from
each case's geometry beforehand (R-27-2): the expected (n, N) follow from the leg lengths and from the
conditions D, L and Z of SPEC-RTE CL-RTE-2, which are checked here point by point with haversine,
without the module's own sampling. They show what the program does on these synthetic cases only.
"""
from __future__ import annotations

import builtins
import datetime as dt
import io
import math
import socket
from pathlib import Path

import pytest

from moto_copilot.contracts import (validate_derived_segments, validate_eta_output, validate_pace_table,
                                    validate_route_catalog)
from moto_copilot.ingest import IngestParams, haversine_m
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.pace import build_pace_table, classify, compute_eta
from moto_copilot.routes import (
    CatalogRebuildError,
    CategorySchemeMismatchError,
    RouteCoverage,
    build_catalog,
    check_category_scheme,
    compute_ridden_share,
    parse_category_scheme,
    rebuild_catalog,
    segment_route,
)
from moto_copilot.routing import AdoptedRoute, SnapshotStore, TargetGpxRequest, ValhallaClient, get_route
from moto_copilot.routing.adoption import nearest_on_shape

import test_routing_engine as eng

EARTH_RADIUS_M = 6_371_000.0
TAIPEI = dt.timezone(dt.timedelta(hours=8))
BUILT = dt.datetime(2026, 11, 20, 9, 0, tzinfo=TAIPEI)
DEPART = dt.datetime(2026, 11, 22, 7, 0, tzinfo=TAIPEI)
OLD_SCHEME = "curv-tercile-80-250"      # the scheme the catalogs are first built with
VERSION = "SYN-STATION-SNAPSHOT-1"
ROUTE_NAME = "Synthetic origin - Synthetic destination"
NEAR_M, SAMPLE_STEP_M = 50.0, 100.0     # RS-4, RS-3 (the values the conditions are written for)


@pytest.fixture(autouse=True)
def sealed(monkeypatch, tmp_path):
    """AC(6): any socket use fails; any file opened for writing outside tmp_path fails."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)

    real_open = builtins.open
    root = tmp_path.resolve()

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wxa+"):
            path = Path(file).resolve() if not isinstance(file, int) else None
            if path is None or root not in (path, *path.parents):
                raise AssertionError("a file was opened for writing outside pytest's tmp_path")
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)


# --- synthetic geometry --------------------------------------------------------------------------

def xy(x_m: float, y_m: float) -> tuple[float, float]:
    """(lat, lon) x metres east and y metres north of 0 deg N, 0 deg E."""
    return math.degrees(y_m / EARTH_RADIUS_M), math.degrees(x_m / EARTH_RADIUS_M)


def wiggle(x: float) -> float:
    """y of the outbound shape: straight for x < 1000, then sine waves of 8 m and 25 m amplitude."""
    amplitude = 0.0 if x < 1000 else (8.0 if x < 2000 else 25.0)
    return amplitude * math.sin(2 * math.pi * x / 250.0)


OUT = [xy(x, wiggle(x)) for x in range(0, 3001, 10)]                         # 3000 m east, 10 m steps in x
ENGINE_BACK = [xy(3000 - x, 140.0) for x in range(0, 3026, 25)]              # west along y = 140
GPX_BACK = [xy(3000 - x, wiggle(3000 - x) + 10.0) for x in range(0, 3001, 10)]  # the outbound shape shifted 10 m north

# Pace trip tracks (R-27-2: point spacing along the route at most 50 m). T901 has the outbound
# shape's own points; T902 and T903 lie 2 km north (near nothing); T999 is NOT a pace trip (it stands
# for a holdout trip): it runs along the engine route's return and must never be used (RS-1).
TRACKS = {
    "T901": [GeoPoint(*p) for p in OUT],
    "T902": [GeoPoint(*xy(x, 2000.0)) for x in range(0, 3001, 40)],
    "T903": [GeoPoint(*xy(x, 2100.0)) for x in range(0, 3001, 40)],
    "T999": [GeoPoint(*p) for p in ENGINE_BACK],
}


def at_xy(x: float, y: float) -> dict:
    lat, lon = xy(x, y)
    return {"lat": lat, "lon": lon}


# (iii) stations: one along both legs, one along the outbound only, a freeway service-area station on
# the route and one more than 200 m from every leg. Other keys (opening hours) are never read.
STATIONS = [
    {"station_ref": "SYN-ST-BOTH", "name": "Synthetic Station Both", **at_xy(2400, 75), "on_freeway": False,
     "opening_hours": "synthetic"},
    {"station_ref": "SYN-ST-OUT", "name": "Synthetic Station Out", **at_xy(700, -100), "on_freeway": False},
    {"station_ref": "SYN-ST-FWY", "name": "Synthetic Service Area", **at_xy(1200, 0), "on_freeway": True},
    {"station_ref": "SYN-ST-FAR", "name": None, **at_xy(600, 420), "on_freeway": False},
]
VIA_A = {"name": "Synthetic via A", **at_xy(1500, 0)}   # the request's via position (tests/routing_synthetic.py)


def positions_of(leg_points) -> list[tuple[float, float]]:
    return [(p.lat, p.lon) for p in leg_points]


def leg_length(leg_points) -> float:
    return sum(haversine_m(a.lat, a.lon, b.lat, b.lon) for a, b in zip(leg_points, leg_points[1:]))


def along(leg_points, step_m: float = 10.0) -> list[tuple[float, float]]:
    """Positions along the leg's polyline at most `step_m` apart, both ends included."""
    out = [(leg_points[0].lat, leg_points[0].lon)]
    for a, b in zip(leg_points, leg_points[1:]):
        pieces = max(1, math.ceil(haversine_m(a.lat, a.lon, b.lat, b.lon) / step_m))
        for i in range(1, pieces + 1):
            f = i / pieces
            out.append((a.lat + (b.lat - a.lat) * f, a.lon + (b.lon - a.lon) * f))
    return out


CELL_DEG = 0.002   # about 220 m: every track point within 100 m of a position is in its 3 x 3 cells


def track_cells(tracks: list[list[GeoPoint]]) -> dict:
    """The listed track points bucketed by a coarse lat/lon grid (only to make the search fast)."""
    cells: dict = {}
    for track in tracks:
        for p in track:
            cells.setdefault((math.floor(p.lat / CELL_DEG), math.floor(p.lon / CELL_DEG)), []).append(p)
    return cells


def nearest_track_m(position, cells: dict) -> float:
    """Haversine distance from `position` to the nearest listed track point, capped at 100 m (only
    the thresholds 45 m and 60 m are compared with it)."""
    i, j = math.floor(position[0] / CELL_DEG), math.floor(position[1] / CELL_DEG)
    near = [p for di in (-1, 0, 1) for dj in (-1, 0, 1) for p in cells.get((i + di, j + dj), ())]
    return min([100.0] + [haversine_m(position[0], position[1], p.lat, p.lon) for p in near])


def condition_d(leg_points, tracks) -> bool:
    """CL-RTE-2 D, checked as in R-26-5 (a): every position at most 10 m apart along the leg is within
    45 m of a listed track point (so every position is within 50 m)."""
    cells = track_cells(tracks)
    return all(nearest_track_m(position, cells) <= 45.0 for position in along(leg_points))


def condition_z(leg_points, tracks) -> bool:
    """CL-RTE-2 Z: no position along the leg is near; checked with a margin (more than 60 m at every
    position at most 10 m apart, so more than 55 m everywhere)."""
    cells = track_cells(tracks)
    return all(nearest_track_m(position, cells) > 60.0 for position in along(leg_points))


def samples_of(leg_points) -> int:
    """N of one leg under RS-3 (0, 100, ..., floor(L / 100) x 100 m), from its haversine length; the
    length is checked not to sit on a 100 m multiple (CL-RTE-2 item 6: floating-point boundaries)."""
    length = leg_length(leg_points)
    remainder = length % SAMPLE_STEP_M
    assert 1.0 < remainder < SAMPLE_STEP_M - 1.0
    return int(length // SAMPLE_STEP_M) + 1


def condition_l(leg_points) -> bool:
    """CL-RTE-2 L: at least 3 samples, and the length is not close to 200 m."""
    length = leg_length(leg_points)
    return samples_of(leg_points) >= 3 and abs(length - 200.0) > 10.0


def rs6(n: int, total: int) -> int:
    """RS-6, written out here: 0 when n is 0, otherwise max(1, floor(100 n / N))."""
    return 0 if n == 0 else max(1, (100 * n) // total)


# --- (v) the synthetic derived segment table and the pace table ----------------------------------

# Curvatures (deg/km) of the six segments of each pace trip: two below 200, two from 200 to under 500,
# two of 500 or more; sorted, the 18 values have 200 at position 6 and 500 at position 12, so the
# recomputed terciles are exactly 200 and 500 (CL-B1-4 item 2).
TRIP_CURVATURES = {"T901": [5, 200, 500, 40, 260, 650], "T902": [6, 201, 501, 41, 261, 651],
                   "T903": [7, 202, 502, 42, 262, 652]}
MOVING_S = {"C1": 50.0, "C2": 72.0, "C3": 100.0}


def derived_rows() -> list[dict]:
    params = IngestParams()
    rows = []
    for trip_id, curvatures in TRIP_CURVATURES.items():
        for seg_index, curvature in enumerate(curvatures):
            category = classify(curvature, 200, 500)
            rows.append({"trip_id": trip_id, "seg_index": seg_index, "trip_role": "pace", "route_id": None,
                         "length_m": 1000.0, "moving_time_s": MOVING_S[category] + seg_index,
                         "stopped_time_s": 6.0, "short_stop_time_s": 6.0 if seg_index % 2 else 0.0,
                         "curvature_deg_per_km": float(curvature), "seg_category": category, "quality": "ok",
                         "category_scheme": params.category_scheme, "ingest_version": params.ingest_version})
    return rows


def the_pace_table() -> tuple[dict, list[dict]]:
    rows = derived_rows()
    assert validate_derived_segments(rows, "public") == []
    header, categories = build_pace_table(rows, sorted(TRIP_CURVATURES), pace_version="user-01", min_segments=2,
                                          built_at=BUILT)
    assert validate_pace_table(header, categories, rows) == []
    assert header["category_scheme"] == "curv-tercile-200-500" != OLD_SCHEME
    assert header["trip_ids"] == ["T901", "T902", "T903"]          # T999 is not a pace trip
    assert all(c["speed_kmh"] is not None for c in categories)
    return header, categories


# --- the steps shared by every route -------------------------------------------------------------

def rebuild_and_eta(route: AdoptedRoute, catalog, header, categories, *, waypoints, name, breaks_at):
    """RI-1 on the first catalog, RI-2 with the route, then compute_eta with breaks at the given
    checkpoints. Returns (rebuilt catalog, ETA header, ETA rows)."""
    with pytest.raises(CategorySchemeMismatchError):          # RI-1: no ETA with the old categories
        check_category_scheme(catalog, header)
    rebuilt = rebuild_catalog(catalog, header, route, stations=STATIONS, station_snapshot_version=VERSION,
                              waypoints=waypoints, name=name)
    check_category_scheme(rebuilt, header)                    # now the guard passes

    c1, c2 = parse_category_scheme(header["category_scheme"])
    segmented = segment_route(route, header["category_scheme"])
    assert rebuilt.route["category_scheme"] == header["category_scheme"]
    for record, curvature in zip(rebuilt.route_segments, segmented.curvatures):
        assert min(abs(curvature - c1), abs(curvature - c2)) > 5   # no category is decided by a hair
        assert record["seg_category"] == classify(curvature, c1, c2)
    assert ([s["seg_category"] for s in rebuilt.route_segments]
            != [s["seg_category"] for s in catalog.route_segments])  # the rebuild changed categories
    strip = lambda segs: [{k: v for k, v in s.items() if k != "seg_category"} for s in segs]
    assert strip(rebuilt.route_segments) == strip(catalog.route_segments)
    assert list(rebuilt.checkpoints) == list(catalog.checkpoints)
    assert rebuilt.catalog_version != catalog.catalog_version
    assert catalog.route["category_scheme"] == OLD_SCHEME        # the first catalog is untouched
    assert validate_route_catalog([rebuilt.route], list(rebuilt.route_segments), list(rebuilt.checkpoints)) == []

    breaks = [{"after_checkpoint_id": checkpoint_id, "duration_s": duration}
              for checkpoint_id, duration in breaks_at]
    eta_header, eta_rows = compute_eta(rebuilt.route, list(rebuilt.route_segments), list(rebuilt.checkpoints),
                                       header, categories, plan_id="P-SYN-RTE", departure_time=DEPART,
                                       breaks=breaks, computed_at=BUILT)
    assert eta_header["status"] == "ok" and eta_header["catalog_version"] == rebuilt.catalog_version
    assert eta_header["breaks"] == breaks
    speed = {c["seg_category"]: c["speed_kmh"] for c in categories}
    for row, segment in zip(eta_rows, rebuilt.route_segments):   # the new categories meet the new pace
        assert row["typ_seg_time_s"] == pytest.approx(segment["length_m"] / (speed[segment["seg_category"]] / 3.6),
                                                      abs=1e-3)
    position = {c["checkpoint_id"]: c["after_seg_count"] for c in rebuilt.checkpoints}
    for row in eta_rows:
        expected = sum(d for cp, d in breaks_at if position[cp] <= row["seg_index"])
        assert row["break_time_s"] == expected
    assert validate_eta_output([eta_header], eta_rows, [rebuilt.route], list(rebuilt.route_segments),
                               list(rebuilt.checkpoints), header, categories) == []
    return rebuilt, eta_header, eta_rows


def of_kind(catalog, kind: str) -> list[dict]:
    return [c for c in catalog.checkpoints if c["kind"] == kind]


# --- (i), (iii) to (vi): the round-trip routing route from a stored snapshot ----------------------

def test_srte_ac2_routing_round_trip_from_snapshot_mode_through_every_step(tmp_path):
    # (i) a synthetic engine reply stored in tmp_path, then read back in Snapshot Mode (no engine call)
    store = SnapshotStore(tmp_path)
    engine = eng.round_trip_engine(out=eng.route_body(OUT), back=eng.route_body(ENGINE_BACK),
                                   out_trace=eng.trace_body(OUT), back_trace=eng.trace_body(ENGINE_BACK))
    stored = eng.plan(engine, store, eng.engine_request("round_trip"))
    assert isinstance(stored, AdoptedRoute)
    route = get_route(eng.engine_request("round_trip"), store=store, client=ValhallaClient(eng.refusing_transport),
                      snapshot_mode=True)
    assert route == stored and route.route_source == "routing" and route.trip_type == "round_trip"
    out_leg, back_leg = route.legs

    # (iii) the catalog with the stations and the request's waypoint in each direction
    waypoints = {"outbound": [VIA_A], "return": [VIA_A]}
    catalog = build_catalog(route, OLD_SCHEME, stations=STATIONS, station_snapshot_version=VERSION,
                            waypoints=waypoints, name=ROUTE_NAME)
    assert validate_route_catalog([catalog.route], list(catalog.route_segments), list(catalog.checkpoints)) == []
    n = catalog.route["n_segments"]
    n_out = segment_route(route, OLD_SCHEME).legs[0].n_segments
    distance = {(s["station_ref"], leg.direction): nearest_on_shape(s["lat"], s["lon"], positions_of(leg.points))[0]
                for s in STATIONS for leg in route.legs}
    assert distance[("SYN-ST-BOTH", "outbound")] <= 200 and distance[("SYN-ST-BOTH", "return")] <= 200
    assert distance[("SYN-ST-OUT", "outbound")] <= 200 < distance[("SYN-ST-OUT", "return")]
    assert distance[("SYN-ST-FWY", "outbound")] < 10.0   # on the route, yet no checkpoint (FP-2)
    assert min(distance[("SYN-ST-FAR", "outbound")], distance[("SYN-ST-FAR", "return")]) > 200
    fuel = of_kind(catalog, "fuel_station")
    assert sorted(c["station_ref"] for c in fuel) == ["SYN-ST-BOTH", "SYN-ST-BOTH", "SYN-ST-OUT"]
    both = [c for c in fuel if c["station_ref"] == "SYN-ST-BOTH"]
    assert both[0]["checkpoint_id"] != both[1]["checkpoint_id"]
    assert both[0]["after_seg_count"] <= n_out <= both[1]["after_seg_count"]
    (turnaround,) = of_kind(catalog, "turnaround")
    assert turnaround["after_seg_count"] == n_out
    via = of_kind(catalog, "waypoint")
    assert [c["name"] for c in via] == ["Synthetic via A"] * 2
    assert 0 < via[0]["after_seg_count"] < n_out < via[1]["after_seg_count"] < n

    # (v) the pace table from the synthetic derived segment table; its scheme differs from the catalog's
    header, categories = the_pace_table()
    assert catalog.route["category_scheme"] != header["category_scheme"]

    # (iv) ridden_share_pct against the pace trips listed in the pace table's header (T999 is not used)
    listed = [TRACKS[trip_id] for trip_id in header["trip_ids"]]
    assert condition_d(out_leg.points, listed) and condition_l(out_leg.points)   # all outbound samples near
    assert condition_z(back_leg.points, listed)                                    # no return sample near
    assert not condition_z(back_leg.points, [TRACKS["T999"]])                      # T999 would count if used
    n_counted = samples_of(out_leg.points)
    n_samples = samples_of(out_leg.points) + samples_of(back_leg.points)
    coverage = compute_ridden_share(route, header["trip_ids"], TRACKS)
    assert coverage == RouteCoverage(ridden_share_pct=rs6(n_counted, n_samples), n_counted=n_counted,
                                     n_samples=n_samples)
    assert (n_counted, n_samples, coverage.ridden_share_pct) == (32, 63, 50)

    # (vi) RI-2 then the ETA with a break at the outbound waypoint and one at the turnaround
    rebuilt, eta_header, _ = rebuild_and_eta(route, catalog, header, categories, waypoints=waypoints,
                                             name=ROUTE_NAME,
                                             breaks_at=[(via[0]["checkpoint_id"], 900.0),
                                                        (turnaround["checkpoint_id"], 1200.0)])
    kinds = {c["checkpoint_id"]: c["kind"] for c in rebuilt.checkpoints}
    assert [kinds[b["after_checkpoint_id"]] for b in eta_header["breaks"]] == ["waypoint", "turnaround"]

    # only the snapshot was written, in tmp_path
    assert sorted(p.name for p in tmp_path.iterdir()) == [f"{route.snapshot_id}.json"]


# --- (ii) to (vi): the two target GPX routes -----------------------------------------------------

class Untouchable:
    def __getattr__(self, name):
        raise AssertionError("the snapshot store must not be used for a target GPX")


@pytest.mark.parametrize("trip_type", ["one_way", "round_trip"])
def test_srte_ac2_target_gpx_routes_through_every_step(trip_type, tmp_path):
    # (ii) synthetic GPX bytes through get_route
    points = OUT if trip_type == "one_way" else OUT + GPX_BACK
    route = get_route(TargetGpxRequest(trip_type, data=eng.gpx(points)), store=Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    assert isinstance(route, AdoptedRoute) and route.route_source == "target_gpx" and route.trip_type == trip_type
    assert len(route.legs) == (1 if trip_type == "one_way" else 2)

    # (iii) the catalog (a target GPX route has no waypoints and is named by the module)
    catalog = build_catalog(route, OLD_SCHEME, stations=STATIONS, station_snapshot_version=VERSION)
    assert validate_route_catalog([catalog.route], list(catalog.route_segments), list(catalog.checkpoints)) == []
    assert catalog.route["name"] == "目標路線 GPX"
    refs = [c["station_ref"] for c in of_kind(catalog, "fuel_station")]
    assert refs.count("SYN-ST-BOTH") == len(route.legs)
    assert "SYN-ST-FWY" not in refs and "SYN-ST-FAR" not in refs

    # (v) and (iv): every leg satisfies D and L against the listed tracks, so the value is 100
    header, categories = the_pace_table()
    listed = [TRACKS[trip_id] for trip_id in header["trip_ids"]]
    for leg in route.legs:
        assert condition_d(leg.points, listed) and condition_l(leg.points)
    n_samples = sum(samples_of(leg.points) for leg in route.legs)
    coverage = compute_ridden_share(route, header["trip_ids"], TRACKS)
    assert coverage == RouteCoverage(ridden_share_pct=rs6(n_samples, n_samples), n_counted=n_samples,
                                     n_samples=n_samples)
    assert coverage.ridden_share_pct == 100

    # (vi) RI-2 then the ETA (round trip: a break at the turnaround)
    breaks_at = []
    if trip_type == "round_trip":
        (turnaround,) = of_kind(catalog, "turnaround")
        breaks_at = [(turnaround["checkpoint_id"], 600.0)]
    rebuild_and_eta(route, catalog, header, categories, waypoints=None, name=None, breaks_at=breaks_at)
    assert list(tmp_path.iterdir()) == []   # nothing written


# --- CS-4: when the guard rejects, no catalog reaches compute_eta ----------------------------------

def test_cs4_without_geometry_the_guard_gives_no_catalog_to_compute_eta():
    route = get_route(TargetGpxRequest("one_way", data=eng.gpx(OUT)), store=Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    catalog = build_catalog(route, OLD_SCHEME, stations=STATIONS, station_snapshot_version=VERSION)
    header, _ = the_pace_table()
    with pytest.raises(CategorySchemeMismatchError):
        check_category_scheme(catalog, header)
    result = "unset"
    with pytest.raises(CatalogRebuildError):
        result = rebuild_catalog(catalog, header, None, stations=STATIONS, station_snapshot_version=VERSION)
    assert result == "unset"
    assert catalog.route["category_scheme"] == OLD_SCHEME


def test_ac6_the_seal_refuses_network_and_writes_outside_tmp_path(tmp_path):
    with pytest.raises(AssertionError):
        socket.create_connection(("192.0.2.1", 9))
    with pytest.raises(AssertionError):
        open(Path(__file__).with_name("rte_integration_should_not_exist.txt"), "w")
    assert not Path(__file__).with_name("rte_integration_should_not_exist.txt").exists()
    with open(tmp_path / "allowed.txt", "w") as handle:
        handle.write("synthetic")
