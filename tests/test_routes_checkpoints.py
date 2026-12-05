"""SPEC-RTE RTE-2 (Issue #25): checkpoints and the route catalog (`routes/checkpoints.py`).

All inputs are synthetic (E-3): positions are made by formula as x metres east and y metres north
of 0 deg N, 0 deg E (open ocean), so no coordinate here is a place anyone rides. Stations and
waypoints have invented codes (`SYN-ST-...`) and names (`Synthetic ...`). Routes are built directly
as `AdoptedRoute` values, or obtained through `routing.get_route` from synthetic target GPX bytes and
from synthetic route snapshots stored in a pytest temporary directory and read back in Snapshot Mode
(E-4). No test opens a network connection; any socket use fails.
"""
from __future__ import annotations

import ast
import itertools
import math
import os
import random
import re
import socket
import subprocess
import sys
import traceback
from collections.abc import Mapping
from pathlib import Path

import pytest

from moto_copilot.contracts import validate_route_catalog
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.routes import (
    CatalogError,
    RouteCatalog,
    SegmentingError,
    build_catalog,
    segment_route,
)
from moto_copilot.routes import checkpoints
from moto_copilot.routes import segmenting
from moto_copilot.routing import (
    AdoptedLeg,
    AdoptedRoute,
    SnapshotStore,
    TargetGpxRequest,
    ValhallaClient,
    get_route,
    sha256_hex,
)
from moto_copilot.routing.adoption import nearest_on_shape
from moto_copilot.routing.snapshot import OFFSET_LIMIT_M

import test_routing_engine as eng

EARTH_RADIUS_M = 6_371_000.0
SCHEME = "curv-tercile-80-250"
VERSION = "SYN-STATION-SNAPSHOT-1"
RS_ID, SN_ID, RG_ID = "RS-0123456789", "SN-0123456789", "RG-abcdef0123"
CHECKPOINTS_PY = Path(checkpoints.__file__)

# Synthetic values that must never appear in an error (CL-RTE-1, DD-RTE-3).
SECRET_LAT, SECRET_LON = 0.0123456, 0.0234567
SECRETS = ("0.0123456", "0.0234567", "0.012345", "0.023456", "0.01234", "0.02345", "SYN-SECRET")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use in this module fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- synthetic geometry and inputs --------------------------------------------------------------

def at(x_m: float, y_m: float = 0.0) -> GeoPoint:
    """x metres east and y metres north of 0 deg N, 0 deg E."""
    return GeoPoint(math.degrees(y_m / EARTH_RADIUS_M), math.degrees(x_m / EARTH_RADIUS_M))


def line(x0: float, x1: float, y: float = 0.0, step: float = 50.0) -> tuple[GeoPoint, ...]:
    """Points on y = const from x0 to x1 (either direction), `step` metres apart."""
    n = max(1, round(abs(x1 - x0) / step))
    return tuple(at(x0 + (x1 - x0) * i / n, y) for i in range(n + 1))


def one_way(points, *, source: str = "routing") -> AdoptedRoute:
    route_id = RS_ID if source == "routing" else RG_ID
    snapshot = SN_ID if source == "routing" else None
    return AdoptedRoute(route_id, source, "one_way", snapshot, None, None, None,
                        (AdoptedLeg("outbound", tuple(points), 0, ()),))


def round_trip(out, back, *, source: str = "routing") -> AdoptedRoute:
    route_id = RS_ID if source == "routing" else RG_ID
    snapshot = SN_ID if source == "routing" else None
    return AdoptedRoute(route_id, source, "round_trip", snapshot, None, None, None,
                        (AdoptedLeg("outbound", tuple(out), 0, ()), AdoptedLeg("return", tuple(back), 0, ())))


ONE_WAY = one_way(line(0, 5000))                                # 5 km east along y = 0
ROUND_TRIP = round_trip(line(0, 3000), line(3000, 0, y=30))     # out along y = 0, back along y = 30


def station(ref: str, x: float, y: float = 0.0, *, on_freeway: bool = False, name="Synthetic Station") -> dict:
    p = at(x, y)
    return {"station_ref": ref, "name": name, "lat": p.lat, "lon": p.lon, "on_freeway": on_freeway,
            "opening_hours": "synthetic"}


def waypoint(name: str, x: float, y: float = 0.0) -> dict:
    p = at(x, y)
    return {"name": name, "lat": p.lat, "lon": p.lon}


def no_waypoints(route: AdoptedRoute):
    if route.route_source == "target_gpx":
        return None
    return {leg.direction: [] for leg in route.legs}


def build(route: AdoptedRoute = ONE_WAY, stations=(), *, waypoints="none", name="default", scheme=SCHEME,
          version=VERSION) -> RouteCatalog:
    if isinstance(waypoints, str) and waypoints == "none":
        waypoints = no_waypoints(route)
    if isinstance(name, str) and name == "default":
        name = None if route.route_source == "target_gpx" else "Synthetic route"
    return build_catalog(route, scheme, stations=list(stations), station_snapshot_version=version,
                         waypoints=waypoints, name=name)


def valid(catalog: RouteCatalog) -> list[str]:
    return validate_route_catalog([catalog.route], list(catalog.route_segments), list(catalog.checkpoints))


def fuel(catalog: RouteCatalog) -> list[dict]:
    return [c for c in catalog.checkpoints if c["kind"] == "fuel_station"]


def of_kind(catalog: RouteCatalog, kind: str) -> list[dict]:
    return [c for c in catalog.checkpoints if c["kind"] == kind]


def expected_count(route: AdoptedRoute, leg_index: int, lat: float, lon: float) -> int:
    """Oracle for FP-4 / WP-3, from RTE-1's boundaries and SPEC-R1's nearest_on_shape."""
    leg = segment_route(route, SCHEME).legs[leg_index]
    _, s = nearest_on_shape(lat, lon, [(p.lat, p.lon) for p in leg.points])
    gaps = [abs(s - b) for b in leg.boundaries_m]
    j = max(i for i, g in enumerate(gaps) if g == min(gaps))  # nearest; the later one on a tie
    return leg.first_seg_index + j


# --- AC(1) catalogs of each route source and trip type; RC-1, RC-2 ---------------------------------

ROUTE_FIELDS = ["route_id", "name", "n_segments", "total_length_m", "source_trip_id", "route_source",
                "snapshot_id", "trip_type", "category_scheme", "catalog_version"]
CHECKPOINT_FIELDS = ["checkpoint_id", "route_id", "kind", "after_seg_count", "name", "station_ref"]


def assert_route_record(catalog: RouteCatalog, route: AdoptedRoute, name: str) -> None:
    segmented = segment_route(route, SCHEME)
    record = catalog.route
    assert list(record) == ROUTE_FIELDS
    assert record["route_id"] == route.route_id and record["route_source"] == route.route_source
    assert record["trip_type"] == route.trip_type and record["snapshot_id"] == route.snapshot_id
    assert record["source_trip_id"] is None  # contract 2 invariant 5
    assert record["n_segments"] == segmented.n_segments and record["total_length_m"] == segmented.total_length_m
    assert record["category_scheme"] == SCHEME and record["name"] == name
    assert list(catalog.route_segments) == list(segmented.segments)
    assert all(list(c) == CHECKPOINT_FIELDS for c in catalog.checkpoints)
    assert catalog.station_snapshot_version == VERSION
    assert valid(catalog) == []


def snapshot_route(tmp_path, trip_type: str) -> AdoptedRoute:
    """A synthetic route snapshot stored in tmp_path through the engine double, read back in Snapshot Mode."""
    store = SnapshotStore(tmp_path)
    engine = eng.round_trip_engine() if trip_type == "round_trip" else eng.one_way_engine()
    stored = eng.plan(engine, store, eng.engine_request(trip_type))
    assert isinstance(stored, AdoptedRoute)
    route = get_route(eng.engine_request(trip_type), store=store, client=ValhallaClient(eng.refusing_transport),
                      snapshot_mode=True)
    assert route == stored and route.route_source == "routing" and route.trip_type == trip_type
    return route


@pytest.mark.parametrize("trip_type", ["one_way", "round_trip"])
def test_ac1_a_routing_route_from_snapshot_mode_gives_a_valid_catalog(tmp_path, trip_type):
    route = snapshot_route(tmp_path, trip_type)
    via = {"outbound": [waypoint("Synthetic via A", 1500, 0)]}
    if trip_type == "round_trip":
        via["return"] = [waypoint("Synthetic via A", 1500, 0)]
    stations = [station("SYN-ST-1", 2200, 15), station("SYN-ST-2", 800, 500)]
    catalog = build_catalog(route, SCHEME, stations=stations, station_snapshot_version=VERSION, waypoints=via,
                            name="Synthetic origin - Synthetic destination")
    assert_route_record(catalog, route, "Synthetic origin - Synthetic destination")
    assert len(of_kind(catalog, "waypoint")) == len(route.legs)
    assert [c["station_ref"] for c in fuel(catalog)] == ["SYN-ST-1"] * len(route.legs)
    assert sorted(p.name for p in tmp_path.iterdir()) == [f"{route.snapshot_id}.json"]  # nothing else written


@pytest.mark.parametrize("trip_type", ["one_way", "round_trip"])
def test_ac1_a_target_gpx_route_from_synthetic_bytes_gives_a_valid_catalog(trip_type):
    data = eng.gpx(eng.out_and_back_points(length=3500.0, offset=10.0, step=50.0))
    route = get_route(TargetGpxRequest(trip_type, data=data), store=eng.Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    assert isinstance(route, AdoptedRoute) and route.route_source == "target_gpx" and route.trip_type == trip_type
    catalog = build_catalog(route, SCHEME, stations=[station("SYN-ST-1", 1700, 40)], station_snapshot_version=VERSION)
    assert_route_record(catalog, route, "目標路線 GPX")
    assert catalog.route["snapshot_id"] is None
    assert len(fuel(catalog)) == len(route.legs)


def test_ac1_rc2_a_target_gpx_route_is_always_named_by_the_module_and_a_given_name_is_an_error():
    route = one_way(line(0, 3000), source="target_gpx")
    assert build(route).route["name"] == checkpoints.TARGET_GPX_NAME == "目標路線 GPX"
    for name in ("Synthetic file name.gpx", "", "目標路線 GPX", 0, False):
        with pytest.raises(CatalogError) as caught:
            build(route, name=name)
        assert caught.value.reason == checkpoints.NAME_NOT_ALLOWED


@pytest.mark.parametrize("name", [None, "", 0, b"Synthetic", ["Synthetic"], "Synthetic \udc80 route"])
def test_ac1_rc2_a_routing_route_needs_a_non_empty_name(name):
    with pytest.raises(CatalogError) as caught:
        build(ONE_WAY, name=name)
    assert caught.value.reason == checkpoints.INVALID_NAME


def test_ac1_a_routing_route_without_snapshot_id_and_a_target_gpx_route_with_one_are_errors():
    no_snapshot = AdoptedRoute(RS_ID, "routing", "one_way", None, None, None, None, ONE_WAY.legs)
    with_snapshot = AdoptedRoute(RG_ID, "target_gpx", "one_way", SN_ID, None, None, None, ONE_WAY.legs)
    bad_type = AdoptedRoute(RS_ID, "routing", "one_way", 12345, None, None, None, ONE_WAY.legs)
    for route in (no_snapshot, with_snapshot, bad_type):
        with pytest.raises(CatalogError) as caught:
            build(route)
        assert caught.value.reason == checkpoints.INVALID_ROUTE


# --- the route and the scheme are checked by RTE-1 (SegmentingError) ------------------------------

@pytest.mark.parametrize("route, scheme, reason", [
    (ONE_WAY, "curv-tercile-250-80", segmenting.INVALID_CATEGORY_SCHEME),
    (ONE_WAY, "curv-tercile-80-250\n", segmenting.INVALID_CATEGORY_SCHEME),
    (ONE_WAY, None, segmenting.INVALID_CATEGORY_SCHEME),
    (AdoptedRoute("RS-XYZ", "routing", "one_way", SN_ID, None, None, None, ONE_WAY.legs), SCHEME,
     segmenting.INVALID_ROUTE),
    (AdoptedRoute("R01", "trip", "one_way", None, None, None, None, ONE_WAY.legs), SCHEME,
     segmenting.UNSUPPORTED_ROUTE_SOURCE),
    (AdoptedRoute(RS_ID, "trip", "one_way", SN_ID, None, None, None, ONE_WAY.legs), SCHEME,
     segmenting.UNSUPPORTED_ROUTE_SOURCE),
    (AdoptedRoute(RS_ID, "routing", "round_trip", SN_ID, None, None, None, ONE_WAY.legs), SCHEME,
     segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    (one_way((at(0), at(20))), SCHEME, segmenting.UNCLASSIFIABLE_SEGMENT),
    (one_way((at(0), GeoPoint(math.nan, 0.0))), SCHEME, segmenting.INVALID_POINT),
    (one_way((at(0), GeoPoint(0.0, 10**400))), SCHEME, segmenting.INVALID_POINT),
    (one_way((at(0), GeoPoint(0.0, "0.1"))), SCHEME, segmenting.INVALID_POINT),
    (one_way((at(0), (0.0, 0.1))), SCHEME, segmenting.INVALID_POINT),
    (one_way((at(0),)), SCHEME, segmenting.INVALID_LEG),
    (AdoptedRoute(RS_ID, "routing", "one_way", SN_ID, None, None, None, ("not a leg",)), SCHEME,
     segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
], ids=["c1_gt_c2", "trailing_newline", "scheme_not_str", "bad_route_id", "demo_route", "trip_source", "legs", "curvature_none",
        "nan", "huge_int", "str_coordinate", "not_a_geopoint", "one_point", "not_a_leg"])
def test_a_broken_route_or_scheme_is_rte1s_error_and_nothing_is_returned(route, scheme, reason):
    with pytest.raises(SegmentingError) as caught:
        build(route, [station("SYN-ST-1", 100)], scheme=scheme, waypoints={"outbound": []})
    assert type(caught.value) is SegmentingError and caught.value.reason == reason
    assert caught.value.__cause__ is None and caught.value.__context__ is None


@pytest.mark.parametrize("not_a_route", [None, "RS-0123456789", {"route_id": RS_ID}, segment_route(ONE_WAY, SCHEME)])
def test_something_that_is_not_an_adopted_route_is_an_error(not_a_route):
    with pytest.raises(CatalogError) as caught:
        build_catalog(not_a_route, SCHEME, stations=[], station_snapshot_version=VERSION, waypoints={"outbound": []},
                      name="Synthetic route")
    assert caught.value.reason == checkpoints.INVALID_ROUTE


@pytest.mark.parametrize("scheme", ["curv-tercile-0-" + "9" * 400, "curv-tercile-0-" + "9" * 5000])
def test_a_scheme_with_a_huge_threshold_is_an_error_not_a_crash(scheme):
    """RTE-1 lets these through as OverflowError / ValueError (R1-24-N01); the catalog build fails closed."""
    with pytest.raises(CatalogError) as caught:
        build(ONE_WAY, scheme=scheme)
    assert caught.value.reason == checkpoints.UNSEGMENTABLE_ROUTE
    assert caught.value.__cause__ is None and caught.value.__context__ is None


# --- AC(2) S38: the turnaround --------------------------------------------------------------------

def test_ac2_s38_a_round_trip_has_exactly_one_turnaround_after_the_outbound_segments():
    catalog = build(ROUND_TRIP)
    n_out = segment_route(ROUND_TRIP, SCHEME).legs[0].n_segments
    turnarounds = of_kind(catalog, "turnaround")
    assert len(turnarounds) == 1 and turnarounds[0]["after_seg_count"] == n_out
    assert 0 < n_out < catalog.route["n_segments"]
    assert turnarounds[0]["name"] is None and turnarounds[0]["station_ref"] is None
    assert [c["kind"] for c in catalog.checkpoints] == ["start", "turnaround", "end"]


def test_ac2_s38_a_one_way_route_has_no_turnaround():
    catalog = build(ONE_WAY)
    assert of_kind(catalog, "turnaround") == []
    assert [(c["kind"], c["after_seg_count"]) for c in catalog.checkpoints] == [("start", 0), ("end", catalog.route["n_segments"])]
    assert all(c["name"] is None and c["station_ref"] is None for c in catalog.checkpoints)


# --- AC(3) S21: a station along both legs ----------------------------------------------------------

def test_ac3_s21_a_station_along_both_legs_has_one_checkpoint_in_each_direction():
    catalog = build(ROUND_TRIP, [station("SYN-ST-BOTH", 1700, 15, name="Synthetic Both")])
    n_out = segment_route(ROUND_TRIP, SCHEME).legs[0].n_segments
    n = catalog.route["n_segments"]
    pair = fuel(catalog)
    assert [c["station_ref"] for c in pair] == ["SYN-ST-BOTH", "SYN-ST-BOTH"]
    assert pair[0]["checkpoint_id"] != pair[1]["checkpoint_id"]
    assert 0 <= pair[0]["after_seg_count"] <= n_out <= pair[1]["after_seg_count"] <= n
    assert [c["name"] for c in pair] == ["Synthetic Both", "Synthetic Both"]
    assert valid(catalog) == []


def test_ac3_s21_a_station_only_near_the_outbound_leg_has_one_checkpoint():
    route = round_trip(line(0, 3000), line(3000, 0, y=600))  # return 600 m north of the outbound road
    catalog = build(route, [station("SYN-ST-OUT", 1700, -150)])
    only = fuel(catalog)
    assert len(only) == 1 and only[0]["after_seg_count"] <= segment_route(route, SCHEME).legs[0].n_segments
    back = build(route, [station("SYN-ST-BACK", 1700, 750)])
    assert len(fuel(back)) == 1 and fuel(back)[0]["after_seg_count"] >= segment_route(route, SCHEME).legs[0].n_segments


# --- AC(4) projection: FP-2 to FP-5 ----------------------------------------------------------------

def test_ac4_fp3_199_9_m_is_along_the_route_and_200_1_m_is_not():
    route = ONE_WAY
    positions = [(p.lat, p.lon) for p in route.legs[0].points]
    near, far = station("SYN-ST-NEAR", 2525, 199.9), station("SYN-ST-FAR", 2525, -200.1)
    assert nearest_on_shape(near["lat"], near["lon"], positions)[0] == pytest.approx(199.9, abs=1e-6)
    assert nearest_on_shape(far["lat"], far["lon"], positions)[0] == pytest.approx(200.1, abs=1e-6)
    catalog = build(route, [near, far])
    assert [c["station_ref"] for c in fuel(catalog)] == ["SYN-ST-NEAR"]


def test_ac4_fp3_the_threshold_is_spec_r1s_offset_limit():
    assert checkpoints.ALONG_ROUTE_M == OFFSET_LIMIT_M == 200.0


def test_ac4_fp2_a_freeway_station_gives_no_checkpoint_even_on_the_line():
    catalog = build(ROUND_TRIP, [station("SYN-ST-FREEWAY", 1500, 0, on_freeway=True),
                                 station("SYN-ST-FREEWAY-2", 1500, 30, on_freeway=True)])
    assert fuel(catalog) == []
    assert [c["kind"] for c in catalog.checkpoints] == ["start", "turnaround", "end"]


def test_ac4_fp5_a_leg_that_passes_a_station_twice_gives_one_checkpoint_at_the_nearest_point():
    # east along y = 0 to 3 km, north to y = 150, back west along y = 150: one leg passes x = 1000 twice
    points = line(0, 3000) + (at(3000, 50), at(3000, 100), at(3000, 150)) + line(3000, 0, y=150)[1:]
    route = one_way(points)
    first, second = station("SYN-ST-FIRST", 1000, 60), station("SYN-ST-SECOND", 1000, 100)
    for st, pass_index in ((first, 0), (second, 1)):
        catalog = build(route, [st])
        assert len(fuel(catalog)) == 1
        count = fuel(catalog)[0]["after_seg_count"]
        assert count == expected_count(route, 0, st["lat"], st["lon"])
        n = catalog.route["n_segments"]
        assert (count <= n // 2) if pass_index == 0 else (count > n // 2)  # first pass, or the way back


def test_ac4_fp4_a_station_near_a_boundary_goes_to_that_boundary():
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    stations = []
    for j, b in enumerate(legs.boundaries_m):
        for shift in (-120.0, 120.0):
            x = min(max(b + shift, 0.0), legs.boundaries_m[-1])
            stations.append(station(f"SYN-ST-{j}-{shift:+.0f}", x, 40))
    catalog = build(ONE_WAY, stations)
    by_ref = {c["station_ref"]: c["after_seg_count"] for c in fuel(catalog)}
    for j in range(len(legs.boundaries_m)):
        assert by_ref[f"SYN-ST-{j}--120"] == j and by_ref[f"SYN-ST-{j}-+120"] == j


def test_ac4_fp4_between_two_boundaries_the_nearer_wins_and_a_tie_goes_to_the_later():
    assert checkpoints.nearest_boundary(400.0, [0.0, 1000.0, 2000.0]) == 0
    assert checkpoints.nearest_boundary(600.0, [0.0, 1000.0, 2000.0]) == 1
    assert checkpoints.nearest_boundary(500.0, [0.0, 1000.0, 2000.0]) == 1      # exactly half way: the later
    assert checkpoints.nearest_boundary(1500.0, [0.0, 1000.0, 2000.0]) == 2
    assert checkpoints.nearest_boundary(0.0, [0.0, 1000.0]) == 0
    assert checkpoints.nearest_boundary(1000.0, [0.0, 1000.0]) == 1
    assert checkpoints.nearest_boundary(650.0, [0.0, 1300.0]) == 1
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    b1, b2 = legs.boundaries_m[1], legs.boundaries_m[2]
    mid = (b1 + b2) / 2
    catalog = build(ONE_WAY, [station("SYN-ST-BEFORE", mid - 2, 30), station("SYN-ST-AFTER", mid + 2, 30)])
    assert {c["station_ref"]: c["after_seg_count"] for c in fuel(catalog)} == {"SYN-ST-BEFORE": 1, "SYN-ST-AFTER": 2}


def test_ac4_fp4_an_exact_tie_from_the_projection_goes_to_the_later_boundary(monkeypatch):
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    b1, b2 = legs.boundaries_m[1], legs.boundaries_m[2]
    middle = (b1 + b2) / 2
    ties = [s for s in (middle, math.nextafter(middle, math.inf), math.nextafter(middle, -math.inf))
            if abs(s - b1) == abs(b2 - s)]
    assert ties  # a float s exactly half way between b_1 and b_2
    mid = ties[0]
    monkeypatch.setattr(checkpoints, "nearest_on_shape", lambda lat, lon, points: (10.0, mid))
    catalog = build(ONE_WAY, [station("SYN-ST-TIE", 0, 0)])
    assert [c["after_seg_count"] for c in fuel(catalog)] == [2]


def test_ac4_fp4_stations_near_the_start_and_the_end_of_a_leg_go_to_j_0_and_j_k():
    catalog = build(ONE_WAY, [station("SYN-ST-START", -60, 50), station("SYN-ST-END", 5080, -40)])
    n = catalog.route["n_segments"]
    assert [(c["kind"], c["after_seg_count"], c["station_ref"]) for c in catalog.checkpoints] == [
        ("start", 0, None), ("fuel_station", 0, "SYN-ST-START"), ("fuel_station", n, "SYN-ST-END"), ("end", n, None)]
    rt = build(ROUND_TRIP, [station("SYN-ST-HOME", -30, 15)])
    assert [c["after_seg_count"] for c in fuel(rt)] == [0, rt.route["n_segments"]]
    assert valid(rt) == []


def test_ac4_fp3_fp4_agree_with_the_rte1_boundaries_and_nearest_on_shape_on_a_winding_route():
    points = tuple(at(i * 20.0, 60.0 * math.sin(i * 20.0 / 300.0)) for i in range(400))
    route = one_way(points)
    stations = [station(f"SYN-ST-{k:02d}", 150.0 * k + 7, 250.0 * math.cos(k)) for k in range(52)]
    catalog = build(route, stations)
    positions = [(p.lat, p.lon) for p in route.legs[0].points]
    expected = {}
    for st in stations:
        d, _ = nearest_on_shape(st["lat"], st["lon"], positions)
        if d <= 200.0:
            expected[st["station_ref"]] = expected_count(route, 0, st["lat"], st["lon"])
    got = {c["station_ref"]: c["after_seg_count"] for c in fuel(catalog)}
    assert got == expected and 5 < len(got) < len(stations)


# --- AC(5) order and numbering: CN-1 to CN-4, S81 --------------------------------------------------

def test_ac5_s81_at_one_boundary_the_station_comes_before_the_waypoint():
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    b2 = legs.boundaries_m[2]
    catalog = build(ONE_WAY, [station("SYN-ST-B2", b2 + 30, 20)],
                    waypoints={"outbound": [waypoint("Synthetic via", b2 - 30, 0)]})
    kinds = [(c["kind"], c["after_seg_count"]) for c in catalog.checkpoints]
    assert kinds[1:3] == [("fuel_station", 2), ("waypoint", 2)]
    assert catalog.checkpoints[1]["checkpoint_id"] < catalog.checkpoints[2]["checkpoint_id"]


def test_ac5_at_the_turnaround_the_outbound_checkpoints_come_before_it_and_the_return_ones_after():
    catalog = build(ROUND_TRIP, [station("SYN-ST-TURN", 3040, 15), station("SYN-ST-OUT-END", 2950, -20),
                                 station("SYN-ST-BACK-START", 2970, 50)],
                    waypoints={"outbound": [waypoint("Synthetic far end (out)", 2990, 0)],
                               "return": [waypoint("Synthetic far end (back)", 2990, 30)]})
    n_out = segment_route(ROUND_TRIP, SCHEME).legs[0].n_segments
    around = [(c["kind"], c["station_ref"] or c["name"]) for c in catalog.checkpoints if c["after_seg_count"] == n_out]
    # SYN-ST-OUT-END is within 200 m of both legs too; on each leg the stations are ordered by s.
    assert around == [("fuel_station", "SYN-ST-OUT-END"), ("fuel_station", "SYN-ST-BACK-START"),
                      ("fuel_station", "SYN-ST-TURN"), ("waypoint", "Synthetic far end (out)"),
                      ("turnaround", None),
                      ("fuel_station", "SYN-ST-TURN"), ("fuel_station", "SYN-ST-BACK-START"),
                      ("fuel_station", "SYN-ST-OUT-END"), ("waypoint", "Synthetic far end (back)")]
    assert valid(catalog) == []


def test_ac5_at_the_start_and_the_end_the_start_is_first_and_the_end_is_last():
    catalog = build(ROUND_TRIP, [station("SYN-ST-HOME", 0, 15)],
                    waypoints={"outbound": [waypoint("Synthetic first", 5, 0)], "return": [waypoint("Synthetic last", 5, 30)]})
    kinds = [c["kind"] for c in catalog.checkpoints]
    assert kinds[:3] == ["start", "fuel_station", "waypoint"] and kinds[-3:] == ["fuel_station", "waypoint", "end"]


def test_ac5_ids_start_at_cp01_end_last_and_are_contiguous():
    stations = [station(f"SYN-ST-{k}", 400 * k + 100, (-1) ** k * 50) for k in range(10)]
    catalog = build(ROUND_TRIP, stations, waypoints={"outbound": [waypoint("Synthetic A", 900), waypoint("Synthetic B", 2100)],
                                                     "return": [waypoint("Synthetic B", 2100, 30), waypoint("Synthetic A", 900, 30)]})
    ids = [c["checkpoint_id"] for c in catalog.checkpoints]
    assert ids == [f"{RS_ID}-CP{k:02d}" for k in range(1, len(ids) + 1)]
    assert catalog.checkpoints[0]["kind"] == "start" and catalog.checkpoints[-1]["kind"] == "end"
    counts = [c["after_seg_count"] for c in catalog.checkpoints]
    assert counts == sorted(counts)
    assert valid(catalog) == []


def stations_along(count: int, length: float = 9800.0) -> list[dict]:
    return [station(f"SYN-ST-{k:04d}", length * (k + 0.5) / count, 150.0 * ((k % 7) - 3) / 3) for k in range(count)]


def test_ac5_the_100th_checkpoint_is_cp100():
    route = one_way(line(0, 10000, step=100))
    catalog = build(route, stations_along(98))
    ids = [c["checkpoint_id"] for c in catalog.checkpoints]
    assert len(ids) == 100 and ids[98] == f"{RS_ID}-CP99" and ids[99] == f"{RS_ID}-CP100"
    assert valid(catalog) == []


def test_ac5_999_checkpoints_are_allowed_and_1000_are_an_error():
    route = one_way(line(0, 10000, step=100))
    catalog = build(route, stations_along(997))
    assert len(catalog.checkpoints) == 999 and catalog.checkpoints[-1]["checkpoint_id"] == f"{RS_ID}-CP999"
    assert valid(catalog) == []
    with pytest.raises(CatalogError) as caught:
        build(route, stations_along(998))
    assert caught.value.reason == checkpoints.TOO_MANY_CHECKPOINTS


def test_ac5_cn3_stations_at_one_boundary_are_ordered_by_s_then_station_ref():
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    b = legs.boundaries_m[3]
    stations = [station("SYN-ST-C", b + 40, 10), station("SYN-ST-A", b - 40, 10), station("SYN-ST-B", b + 40, -10),
                station("SYN-ST-D", b, 100)]
    catalog = build(ONE_WAY, stations)
    assert [c["station_ref"] for c in fuel(catalog)] == ["SYN-ST-A", "SYN-ST-D", "SYN-ST-B", "SYN-ST-C"]
    assert {c["after_seg_count"] for c in fuel(catalog)} == {3}


def test_ac5_cn3_waypoints_at_one_boundary_keep_their_input_order():
    legs = segment_route(ONE_WAY, SCHEME).legs[0]
    b = legs.boundaries_m[1]
    catalog = build(ONE_WAY, waypoints={"outbound": [waypoint("Synthetic Z", b - 50), waypoint("Synthetic A", b + 50)]})
    assert [c["name"] for c in of_kind(catalog, "waypoint")] == ["Synthetic Z", "Synthetic A"]


def test_ac5_shuffling_the_station_list_gives_the_same_catalog():
    stations = [station(f"SYN-ST-{k:02d}", 137.0 * k, ((k * 37) % 300) - 150, on_freeway=(k % 9 == 0)) for k in range(24)]
    stations += [station("SYN-ST-TWIN-B", 1000, 15), station("SYN-ST-TWIN-A", 1000, 15)]  # same position
    reference = build(ROUND_TRIP, stations)
    rng = random.Random(25)
    for _ in range(8):
        shuffled = stations[:]
        rng.shuffle(shuffled)
        again = build(ROUND_TRIP, shuffled)
        assert again.route == reference.route
        assert again.checkpoints == reference.checkpoints and again.route_segments == reference.route_segments
    twins = [c["station_ref"] for c in fuel(reference) if c["station_ref"].startswith("SYN-ST-TWIN")]
    assert twins == ["SYN-ST-TWIN-A", "SYN-ST-TWIN-B"] * 2


def test_cn2_travel_order_on_a_busy_round_trip():
    stations = [station(f"SYN-ST-{k:02d}", 125.0 * k, 15 + (k % 3) * 60) for k in range(26)]
    vias = {"outbound": [waypoint(f"Synthetic out {k}", 500.0 * k + 1, 0) for k in range(7)],
            "return": [waypoint(f"Synthetic back {k}", 3000 - 500.0 * k - 1, 30) for k in range(7)]}
    catalog = build(ROUND_TRIP, stations, waypoints=vias)
    n_out = segment_route(ROUND_TRIP, SCHEME).legs[0].n_segments
    phase_of = {"start": 0, "turnaround": 2, "end": 4}
    seen_turnaround = False
    keys = []
    for c in catalog.checkpoints:
        if c["kind"] == "turnaround":
            seen_turnaround = True
        phase = phase_of.get(c["kind"], 3 if seen_turnaround else 1)
        keys.append((c["after_seg_count"], phase))
        if phase == 1:
            assert c["after_seg_count"] <= n_out
        if phase == 3:
            assert c["after_seg_count"] >= n_out
    assert keys == sorted(keys)
    assert valid(catalog) == []


# --- AC(6) waypoints: WP-1 to WP-4, S41 -----------------------------------------------------------

def test_ac6_s41_each_waypoint_has_one_checkpoint_in_each_direction_named_after_the_landmark():
    vias = {"outbound": [waypoint("Synthetic Lake", 800, 20), waypoint("Synthetic Pass", 2300, -10)],
            "return": [waypoint("Synthetic Pass", 2300, 40), waypoint("Synthetic Lake", 800, 10)]}
    catalog = build(ROUND_TRIP, waypoints=vias)
    n_out = segment_route(ROUND_TRIP, SCHEME).legs[0].n_segments
    wps = of_kind(catalog, "waypoint")
    assert [c["name"] for c in wps] == ["Synthetic Lake", "Synthetic Pass", "Synthetic Pass", "Synthetic Lake"]
    assert all(c["station_ref"] is None for c in wps)
    assert wps[0]["after_seg_count"] <= wps[1]["after_seg_count"] <= n_out <= wps[2]["after_seg_count"] <= wps[3]["after_seg_count"]
    for c, (leg_index, w) in zip(wps, [(0, vias["outbound"][0]), (0, vias["outbound"][1]),
                                       (1, vias["return"][0]), (1, vias["return"][1])]):
        assert c["after_seg_count"] == expected_count(ROUND_TRIP, leg_index, w["lat"], w["lon"])


def test_ac6_wp4_a_waypoint_at_the_start_or_the_end_keeps_that_position():
    catalog = build(ONE_WAY, waypoints={"outbound": [waypoint("Synthetic start", 10, 5), waypoint("Synthetic end", 4990, 5)]})
    n = catalog.route["n_segments"]
    assert [(c["kind"], c["after_seg_count"]) for c in catalog.checkpoints] == [
        ("start", 0), ("waypoint", 0), ("waypoint", n), ("end", n)]


@pytest.mark.parametrize("vias, reason", [
    ({"outbound": [waypoint("Synthetic off", 2000, 200.1)]}, checkpoints.WAYPOINT_OFF_ROUTE),
    ({"outbound": [waypoint("Synthetic off", 5300, 0)]}, checkpoints.WAYPOINT_OFF_ROUTE),
    ({"outbound": [waypoint("Synthetic B", 3000), waypoint("Synthetic A", 1000)]}, checkpoints.WAYPOINTS_OUT_OF_ORDER),
    ({"outbound": [waypoint("Synthetic A", 1000), waypoint("Synthetic A again", 1000, 30)]}, checkpoints.WAYPOINTS_OUT_OF_ORDER),
    ({"outbound": [], "return": []}, checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    ({"return": []}, checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    ({}, checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    (None, checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    ([[]], checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    ({"outbound": None}, checkpoints.INVALID_WAYPOINTS),
    ({"outbound": "Synthetic"}, checkpoints.INVALID_WAYPOINTS),
    ({"outbound": [("Synthetic", 0.0, 0.0)]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "Synthetic", "lat": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"lat": 0.0, "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "", "lat": 0.0, "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": None, "lat": 0.0, "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "Synthetic", "lat": math.nan, "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "Synthetic", "lat": 0.0, "lon": 180.5}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "Synthetic", "lat": True, "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
    ({"outbound": [{"name": "Synthetic", "lat": "0.0", "lon": 0.0}]}, checkpoints.INVALID_WAYPOINT),
], ids=["offset_200_1", "past_the_end", "out_of_order", "equal_s", "extra_key", "wrong_key", "no_key", "none",
        "not_a_mapping", "list_none", "list_str", "not_a_record", "missing_lon", "missing_name", "empty_name",
        "none_name", "nan", "lon_out_of_range", "bool_lat", "str_lat"])
def test_ac6_broken_waypoints_are_an_error(vias, reason):
    with pytest.raises(CatalogError) as caught:
        build(ONE_WAY, [station("SYN-ST-1", 100)], waypoints=vias)
    assert type(caught.value) is CatalogError and caught.value.reason == reason


def test_ac6_round_trip_waypoint_keys_must_be_both_directions():
    for vias in ({"outbound": []}, {"return": []}, {"outbound": [], "return": [], "extra": []}):
        with pytest.raises(CatalogError) as caught:
            build(ROUND_TRIP, waypoints=vias)
        assert caught.value.reason == checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS


def test_ac6_a_return_waypoint_is_checked_against_the_return_leg():
    with pytest.raises(CatalogError) as caught:  # 30 m north of the outbound road, 230 m from the return one
        build(round_trip(line(0, 3000), line(3000, 0, y=260)),
              waypoints={"outbound": [waypoint("Synthetic", 1500, 30)], "return": [waypoint("Synthetic", 1500, 30)]})
    assert caught.value.reason == checkpoints.WAYPOINT_OFF_ROUTE


@pytest.mark.parametrize("vias", [{"outbound": []}, {}, {"outbound": [waypoint("Synthetic", 100)]}, []])
def test_ac6_a_target_gpx_route_takes_no_waypoints(vias):
    route = one_way(line(0, 3000), source="target_gpx")
    with pytest.raises(CatalogError) as caught:
        build(route, waypoints=vias)
    assert caught.value.reason == checkpoints.WAYPOINTS_NOT_ALLOWED


# --- AC(7) station input: FP-1 ---------------------------------------------------------------------

GOOD = station("SYN-ST-GOOD", 1000, 20)


def without(record: dict, key: str) -> dict:
    return {k: v for k, v in record.items() if k != key}


def changed(**changes) -> dict:
    return {**station("SYN-ST-BAD", 2000, 20), **changes}


@pytest.mark.parametrize("bad, reason", [
    (changed(station_ref="SYN-ST-GOOD"), checkpoints.DUPLICATE_STATION_REF),
    (changed(station_ref=""), checkpoints.INVALID_STATION),
    (changed(station_ref=None), checkpoints.INVALID_STATION),
    (changed(station_ref=17), checkpoints.INVALID_STATION),
    (changed(station_ref="SYN-\ud800"), checkpoints.INVALID_STATION),
    (changed(lat=math.nan), checkpoints.INVALID_STATION),
    (changed(lon=math.inf), checkpoints.INVALID_STATION),
    (changed(lat=-math.inf), checkpoints.INVALID_STATION),
    (changed(lat=90.0001), checkpoints.INVALID_STATION),
    (changed(lon=-180.0001), checkpoints.INVALID_STATION),
    (changed(lat=10**400), checkpoints.INVALID_STATION),
    (changed(lat="0.0"), checkpoints.INVALID_STATION),
    (changed(lat=None), checkpoints.INVALID_STATION),
    (changed(lon=False), checkpoints.INVALID_STATION),
    (changed(on_freeway=1), checkpoints.INVALID_STATION),
    (changed(on_freeway=0), checkpoints.INVALID_STATION),
    (changed(on_freeway="false"), checkpoints.INVALID_STATION),
    (changed(on_freeway=None), checkpoints.INVALID_STATION),
    (changed(name=""), checkpoints.INVALID_STATION),
    (changed(name=3), checkpoints.INVALID_STATION),
    (changed(name=b"Synthetic"), checkpoints.INVALID_STATION),
    (without(changed(), "station_ref"), checkpoints.INVALID_STATION),
    (without(changed(), "name"), checkpoints.INVALID_STATION),
    (without(changed(), "lat"), checkpoints.INVALID_STATION),
    (without(changed(), "lon"), checkpoints.INVALID_STATION),
    (without(changed(), "on_freeway"), checkpoints.INVALID_STATION),
    (("SYN-ST-BAD", None, 0.0, 0.0, False), checkpoints.INVALID_STATION),
    (None, checkpoints.INVALID_STATION),
    (changed(on_freeway=True, name=""), checkpoints.INVALID_STATION),            # a freeway station is checked too
    (station("SYN-ST-FAR", 1000, 9000, name=""), checkpoints.INVALID_STATION),   # so is one far from the route
], ids=["duplicate_ref", "empty_ref", "none_ref", "int_ref", "surrogate_ref", "nan_lat", "inf_lon", "minus_inf_lat",
        "lat_90", "lon_180", "huge_int_lat", "str_lat", "none_lat", "bool_lon", "freeway_1", "freeway_0",
        "freeway_str", "freeway_none", "empty_name", "int_name", "bytes_name", "missing_ref", "missing_name",
        "missing_lat", "missing_lon", "missing_freeway", "tuple_record", "none_record", "freeway_station",
        "far_station"])
def test_ac7_a_broken_station_fails_the_whole_build_and_is_not_skipped(bad, reason):
    for stations in ([GOOD, bad], [bad, GOOD]):
        with pytest.raises(CatalogError) as caught:
            build(ROUND_TRIP, stations)
        assert type(caught.value) is CatalogError and caught.value.reason == reason


def test_ac7_good_station_values_of_every_allowed_kind_are_accepted():
    stations = [changed(station_ref="SYN-ST-INT", lat=0, lon=0), changed(station_ref="SYN-ST-NONAME", name=None),
                changed(station_ref="SYN-ST-EDGE", lat=-0.0)]
    catalog = build(ONE_WAY, stations)
    assert len(fuel(catalog)) == 3 and valid(catalog) == []
    assert {c["station_ref"]: c["name"] for c in fuel(catalog)}["SYN-ST-NONAME"] is None


@pytest.mark.parametrize("stations", [None, {"SYN-ST-1": GOOD}, "SYN-ST-1", (s for s in [GOOD]), GOOD, 7])
def test_ac7_the_station_list_must_be_a_list_or_tuple(stations):
    with pytest.raises(CatalogError) as caught:
        build_catalog(ONE_WAY, SCHEME, stations=stations, station_snapshot_version=VERSION,
                      waypoints={"outbound": []}, name="Synthetic route")
    assert caught.value.reason == checkpoints.INVALID_STATIONS


def test_ac7_an_empty_list_gives_no_fuel_checkpoint_and_a_missing_list_is_an_error():
    assert fuel(build(ROUND_TRIP, [])) == [] and fuel(build(ROUND_TRIP, ())) == []
    with pytest.raises(TypeError):
        build_catalog(ONE_WAY, SCHEME, station_snapshot_version=VERSION, waypoints={"outbound": []},
                      name="Synthetic route")  # no default for stations (FP-1)
    assert "stations" not in (checkpoints.build_catalog.__kwdefaults__ or {})


def test_ac7_other_station_fields_are_never_read():
    class OnlyFive(Mapping):
        def __init__(self, record):
            self.record = record

        def __getitem__(self, key):
            if key not in checkpoints._STATION_FIELDS:
                raise AssertionError("an unlisted field was read")
            return self.record[key]

        def __contains__(self, key):
            if key not in checkpoints._STATION_FIELDS:
                raise AssertionError("an unlisted field was looked up")
            return key in self.record

        def __iter__(self):
            raise AssertionError("the station was iterated")

        def __len__(self):
            raise AssertionError("the station was measured")

    catalog = build(ONE_WAY, [OnlyFive(GOOD)])
    assert [c["station_ref"] for c in fuel(catalog)] == ["SYN-ST-GOOD"]


def test_station_snapshot_version_must_be_a_non_empty_string():
    for version in (None, "", 1, b"v1", "\udfff"):
        with pytest.raises(CatalogError) as caught:
            build(ONE_WAY, version=version)
        assert caught.value.reason == checkpoints.INVALID_STATION_SNAPSHOT_VERSION


# --- AC(8) catalog_version: RC-3, RC-4 ------------------------------------------------------------

STATIONS_8 = [station("SYN-ST-1", 700, 20), station("SYN-ST-2", 2500, -60), station("SYN-ST-FAR", 2500, 900),
              station("SYN-ST-FWY", 1800, 0, on_freeway=True)]


def scope_version(catalog: RouteCatalog) -> str:
    """Oracle: RC-3 recomputed from the returned records."""
    route = {k: v for k, v in catalog.route.items() if k != "catalog_version"}
    scope = {"builder": "rte-1", "route": route, "route_segments": list(catalog.route_segments),
             "checkpoints": list(catalog.checkpoints), "station_snapshot_version": catalog.station_snapshot_version}
    return "cat-" + sha256_hex(scope)[:10]


def test_ac8_catalog_version_has_the_format_and_is_the_rc3_hash():
    catalog = build(ROUND_TRIP, STATIONS_8)
    assert re.fullmatch(r"cat-[0-9a-f]{10}", catalog.catalog_version)
    assert catalog.catalog_version == catalog.route["catalog_version"] == scope_version(catalog)


def test_ac8_the_same_input_gives_the_same_version():
    assert build(ROUND_TRIP, STATIONS_8).catalog_version == build(ROUND_TRIP, list(STATIONS_8)).catalog_version


def test_ac8_the_scheme_the_snapshot_version_or_an_along_route_station_changes_the_version():
    base = build(ROUND_TRIP, STATIONS_8).catalog_version
    variants = {
        "scheme": build(ROUND_TRIP, STATIONS_8, scheme="curv-tercile-80-251"),
        "scheme_classes": build(ROUND_TRIP, STATIONS_8, scheme="curv-tercile-0-0"),
        "snapshot_version": build(ROUND_TRIP, STATIONS_8, version="SYN-STATION-SNAPSHOT-2"),
        "added_station": build(ROUND_TRIP, STATIONS_8 + [station("SYN-ST-3", 1200, 10)]),
        "removed_station": build(ROUND_TRIP, STATIONS_8[1:]),
        "renamed_station": build(ROUND_TRIP, [{**STATIONS_8[0], "name": "Synthetic Other"}] + STATIONS_8[1:]),
        "other_ref": build(ROUND_TRIP, [{**STATIONS_8[0], "station_ref": "SYN-ST-1B"}] + STATIONS_8[1:]),
        "moved_station": build(ROUND_TRIP, [station("SYN-ST-1", 1700, 20)] + STATIONS_8[1:]),
        "name_none": build(ROUND_TRIP, [{**STATIONS_8[0], "name": None}] + STATIONS_8[1:]),
    }
    versions = {key: c.catalog_version for key, c in variants.items()}
    assert base not in versions.values()
    assert len(set(versions.values())) == len(versions)
    for catalog in variants.values():
        assert catalog.catalog_version == scope_version(catalog)


def test_ac8_the_order_of_the_station_list_does_not_change_the_version():
    base = build(ROUND_TRIP, STATIONS_8).catalog_version
    for perm in itertools.permutations(STATIONS_8):
        assert build(ROUND_TRIP, list(perm)).catalog_version == base


def test_rc3_stations_that_give_no_checkpoint_are_not_in_the_scope():
    base = build(ROUND_TRIP, STATIONS_8).catalog_version
    extra = [station("SYN-ST-FAR-2", 100, -5000), station("SYN-ST-FWY-2", 900, 0, on_freeway=True)]
    assert build(ROUND_TRIP, STATIONS_8 + extra).catalog_version == base


def test_rc3_a_different_route_name_or_waypoint_changes_the_version():
    base = build(ONE_WAY).catalog_version
    assert build(ONE_WAY, name="Synthetic other route").catalog_version != base
    assert build(ONE_WAY, waypoints={"outbound": [waypoint("Synthetic via", 2400)]}).catalog_version != base


# --- DD-RTE-2 self-check, result object, C-24-2, C-24-3 ----------------------------------------------

def test_dd_rte_2_a_catalog_that_fails_validate_route_catalog_is_not_returned(monkeypatch):
    monkeypatch.setattr(checkpoints, "validate_route_catalog", lambda *args: ["synthetic violation 0.0123456"])
    with pytest.raises(CatalogError) as caught:
        build(ONE_WAY, [GOOD])
    assert caught.value.reason == checkpoints.SELF_CHECK_FAILED
    assert "0.0123456" not in str(caught.value)


def test_the_records_are_fresh_dicts_and_the_repr_has_no_coordinate():
    catalog = build(ROUND_TRIP, [GOOD])
    assert all(type(r) is dict for r in (catalog.route, *catalog.route_segments, *catalog.checkpoints))
    again = build(ROUND_TRIP, [GOOD])
    catalog.route_segments[0]["end_lat"] = 1.0
    assert again.route_segments[0]["end_lat"] != 1.0
    text = repr(again)
    assert text.startswith("RouteCatalog(route_id='RS-0123456789'")
    for segment in again.route_segments:
        for value in (segment["end_lat"], segment["end_lon"]):
            if value != 0.0:
                assert repr(value) not in text and f"{value:.4f}" not in text


def test_the_station_and_waypoint_values_are_copied_as_plain_types():
    class Text(str):
        def __eq__(self, other):
            raise AssertionError("the caller's string was compared")

        def __hash__(self):
            raise AssertionError("the caller's string was hashed")

        def __str__(self):
            raise AssertionError("the caller's __str__ was used")

    class Number(float):
        def _refuse(self, *args):
            raise AssertionError("the caller's float method was used")

        __float__ = __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __truediv__ = _refuse
        __rtruediv__ = __neg__ = __abs__ = __lt__ = __le__ = __gt__ = __ge__ = __eq__ = __ne__ = _refuse
        __hash__ = __bool__ = __round__ = __repr__ = __format__ = _refuse

    p = at(1000, 20)
    record = {"station_ref": Text("SYN-ST-PLAIN"), "name": Text("Synthetic"), "lat": Number(p.lat),
              "lon": Number(p.lon), "on_freeway": False}
    w = at(2500, 5)
    catalog = build_catalog(ONE_WAY, Text(SCHEME), stations=[record], station_snapshot_version=Text(VERSION),
                            waypoints={"outbound": [{"name": Text("Synthetic via"), "lat": Number(w.lat), "lon": Number(w.lon)}]},
                            name=Text("Synthetic route"))
    values = [catalog.route["name"], catalog.route["category_scheme"], catalog.station_snapshot_version]
    values += [c["station_ref"] for c in fuel(catalog)] + [c["name"] for c in catalog.checkpoints if c["name"]]
    assert all(type(v) is str for v in values)
    assert catalog == build(ONE_WAY, [GOOD | {"station_ref": "SYN-ST-PLAIN", "name": "Synthetic"}],
                            waypoints={"outbound": [waypoint("Synthetic via", 2500, 5)]})


# --- R-25-1 / CL-RTE-1, CL-RTE-3, CL-RTE-4: exceptions raised by the caller's objects ----------------

class CallerError(ValueError):
    pass


class CallerCatalogError(CatalogError):
    """A subclass of the module's error, made by the caller, carrying values."""


def leak() -> str:
    return f"SYN-SECRET lat={SECRET_LAT!r} lon={SECRET_LON!r}"


class Raising(Mapping):
    """A mapping whose operations raise for chosen keys; `how` picks the exception."""

    def __init__(self, record, *, getitem=(), contains=(), how="value"):
        self.record, self.getitem, self.contains, self.how = record, set(getitem), set(contains), how

    def _raise(self):
        if self.how == "value":
            raise CallerError(leak())
        if self.how == "key":
            raise KeyError(leak())
        if self.how == "catalog":
            raise CallerCatalogError(leak(), leak())
        if self.how == "segmenting":
            raise SegmentingError(leak(), leak())
        raise AttributeError(leak())

    def __getitem__(self, key):
        if key in self.getitem:
            self._raise()
        return self.record[key]

    def __contains__(self, key):
        if key in self.contains:
            self._raise()
        return key in self.record

    def __iter__(self):
        return iter(self.record)

    def __len__(self):
        return len(self.record)


class InheritedContains(Mapping):
    """No __contains__ of its own: Mapping's default turns a KeyError of __getitem__ into False (CL-RTE-3)."""

    def __init__(self, record, broken):
        self.record, self.broken = record, broken

    def __getitem__(self, key):
        if key == self.broken:
            raise KeyError(leak())
        return self.record[key]

    def __iter__(self):
        return iter(self.record)

    def __len__(self):
        return len(self.record)


class BadList(list):
    def __iter__(self):
        raise CallerError(leak())


class BadClass:
    """isinstance() would read __class__, which raises; the module must decide from type() instead."""

    reads = 0

    @property
    def __class__(self):
        BadClass.reads += 1
        raise CallerError(leak())


class LiarDict:
    """Claims to be a dict through __class__; it is not a mapping."""

    @property
    def __class__(self):
        return dict


class BadPoint(GeoPoint):
    def __getattribute__(self, name):
        if name == "lat":
            raise SegmentingError(leak(), leak())
        return object.__getattribute__(self, name)


def secret_station(ref="SYN-ST-SECRET") -> dict:
    return {"station_ref": ref, "name": "Synthetic", "lat": SECRET_LAT, "lon": SECRET_LON, "on_freeway": False}


def assert_clean(error: BaseException, reason: str, kind: type = CatalogError) -> None:
    """Exactly the module's error type, the stage's fixed reason, no value anywhere, no chain."""
    assert type(error) is kind, type(error)
    assert error.reason == reason
    assert error.__cause__ is None and error.__context__ is None
    text = (str(error) + repr(error) + "".join(traceback.format_exception(error)) + repr(error.args)
            + repr(vars(error)))
    for secret in SECRETS:
        assert secret not in text
    assert set(vars(error)) == {"reason"}


def run_both(call, reason: str, kind: type = CatalogError) -> None:
    """The call fails cleanly on its own and inside the caller's own `except` block."""
    with pytest.raises(Exception) as caught:
        call()
    assert_clean(caught.value, reason, kind)
    try:
        raise CallerError(leak())
    except CallerError:
        try:
            call()
        except Exception as error:  # noqa: BLE001 - checked below
            assert_clean(error, reason, kind)
        else:
            raise AssertionError("no error")


def stations_call(stations):
    return lambda: build_catalog(ONE_WAY, SCHEME, stations=stations, station_snapshot_version=VERSION,
                                 waypoints={"outbound": []}, name="Synthetic route")


def waypoints_call(vias, route=ROUND_TRIP):
    return lambda: build_catalog(route, SCHEME, stations=[], station_snapshot_version=VERSION, waypoints=vias,
                                 name="Synthetic route")


@pytest.mark.parametrize("make, reason", [
    (lambda: [GOOD, Raising(secret_station(), getitem={"lat"})], checkpoints.INVALID_STATIONS),
    (lambda: [GOOD, Raising(secret_station(), getitem={"lon"})], checkpoints.INVALID_STATIONS),
    (lambda: [Raising(secret_station(), getitem={"station_ref"}, how="key"), GOOD], checkpoints.INVALID_STATIONS),
    (lambda: [Raising(secret_station(), contains={"on_freeway"})], checkpoints.INVALID_STATIONS),
    (lambda: [Raising(secret_station(), getitem={"name"}, how="catalog")], checkpoints.INVALID_STATIONS),
    (lambda: [Raising(secret_station(), getitem={"name"}, how="segmenting")], checkpoints.INVALID_STATIONS),
    (lambda: [Raising(secret_station(), contains={"lat"}, how="attribute")], checkpoints.INVALID_STATIONS),
    (lambda: [GOOD, BadClass()], checkpoints.INVALID_STATION),        # judged by its type: not a mapping
    (lambda: [GOOD, LiarDict()], checkpoints.INVALID_STATION),
    (lambda: BadList([GOOD]), checkpoints.INVALID_STATIONS),
    (lambda: BadClass(), checkpoints.INVALID_STATIONS),                # not a list or tuple
    (lambda: [{**secret_station(), "lat": BadClass()}], checkpoints.INVALID_STATION),
    (lambda: [InheritedContains(secret_station(), "lat")], checkpoints.INVALID_STATION),
    (lambda: [secret_station(), secret_station()], checkpoints.DUPLICATE_STATION_REF),
    (lambda: [{**secret_station(), "lat": 91.0123456}], checkpoints.INVALID_STATION),
], ids=["lat_value_error", "lon_value_error", "key_error_while_present", "contains_raises", "caller_catalog_error",
        "caller_segmenting_error", "attribute_error", "record_class_raises", "record_lies_about_its_class",
        "list_iteration", "list_class_raises", "value_class_raises", "inherited_contains_missing_field", "duplicate",
        "out_of_range"])
def test_r25_1_station_read_failures_become_the_modules_error(make, reason):
    before = BadClass.reads
    run_both(stations_call(make()), reason)
    assert BadClass.reads == before  # no __class__ of the caller's objects is read


@pytest.mark.parametrize("make, reason", [
    (lambda: Raising({"outbound": [], "return": []}, contains={"return"}), checkpoints.INVALID_WAYPOINTS),
    (lambda: Raising({"outbound": [], "return": []}, getitem={"outbound"}, how="key"), checkpoints.INVALID_WAYPOINTS),
    (lambda: Raising({"outbound": [], "return": []}, getitem={"return"}, how="catalog"), checkpoints.INVALID_WAYPOINTS),
    (lambda: type("BadLen", (Raising,), {"__len__": lambda self: (_ for _ in ()).throw(CallerError(leak()))})(
        {"outbound": [], "return": []}), checkpoints.INVALID_WAYPOINTS),
    (lambda: {"outbound": BadList([waypoint("Synthetic", 100)]), "return": []}, checkpoints.INVALID_WAYPOINTS),
    (lambda: {"outbound": [Raising({"name": "Synthetic", "lat": SECRET_LAT, "lon": SECRET_LON}, getitem={"lon"})],
              "return": []}, checkpoints.INVALID_WAYPOINTS),
    (lambda: {"outbound": [Raising({"name": "Synthetic", "lat": SECRET_LAT, "lon": SECRET_LON}, contains={"name"},
                                   how="segmenting")], "return": []}, checkpoints.INVALID_WAYPOINTS),
    (lambda: {"outbound": [BadClass()], "return": []}, checkpoints.INVALID_WAYPOINT),
    (lambda: BadClass(), checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    (lambda: InheritedContains({"outbound": [], "return": []}, "return"), checkpoints.WAYPOINTS_DO_NOT_MATCH_LEGS),
    (lambda: {"outbound": [InheritedContains({"name": "Synthetic", "lat": 0.0, "lon": SECRET_LON}, "lat")],
              "return": []}, checkpoints.INVALID_WAYPOINT),
    (lambda: {"outbound": [{"name": "Synthetic", "lat": SECRET_LAT, "lon": SECRET_LON}], "return": []},
     checkpoints.WAYPOINT_OFF_ROUTE),
], ids=["contains_raises", "key_error_while_present", "caller_catalog_error", "len_raises", "list_iteration",
        "waypoint_getitem", "waypoint_contains_segmenting_error", "waypoint_class_raises", "mapping_class_raises",
        "inherited_contains_missing_key", "inherited_contains_missing_field", "off_route"])
def test_r25_1_waypoint_read_failures_become_the_modules_error(make, reason):
    before = BadClass.reads
    run_both(waypoints_call(make()), reason)
    assert BadClass.reads == before


def test_r25_1_name_version_scheme_and_route_read_failures_become_the_modules_error():
    before = BadClass.reads
    run_both(lambda: build_catalog(ONE_WAY, SCHEME, stations=[], station_snapshot_version=VERSION,
                                   waypoints={"outbound": []}, name=BadClass()), checkpoints.INVALID_NAME)
    run_both(lambda: build_catalog(ONE_WAY, SCHEME, stations=[], station_snapshot_version=BadClass(),
                                   waypoints={"outbound": []}, name="Synthetic route"),
             checkpoints.INVALID_STATION_SNAPSHOT_VERSION)
    run_both(lambda: build_catalog(ONE_WAY, BadClass(), stations=[], station_snapshot_version=VERSION,
                                   waypoints={"outbound": []}, name="Synthetic route"),
             segmenting.INVALID_CATEGORY_SCHEME, SegmentingError)  # not a string, judged by RTE-1
    run_both(lambda: build_catalog(BadClass(), SCHEME, stations=[], station_snapshot_version=VERSION,
                                   waypoints={"outbound": []}, name="Synthetic route"), checkpoints.INVALID_ROUTE)
    assert BadClass.reads == before
    bad_route = one_way((at(0), BadPoint(SECRET_LAT, SECRET_LON), at(3000)))
    run_both(lambda: build(bad_route), checkpoints.INVALID_ROUTE)


# The reason is the stage's own and does not depend on what the caller's code raised (CL-RTE-4 item 1).

def caller_raises(kind: str):
    if kind == "value_error":
        raise CallerError(leak())
    if kind == "key_error":
        raise KeyError(leak())
    if kind == "attribute_error":
        raise AttributeError(leak())
    if kind == "type_error":
        raise TypeError(leak())
    if kind == "caller_reason":
        raise CatalogError("caller_reason", leak())
    if kind == "module_reason":
        raise CatalogError(checkpoints.INVALID_STATION, leak())
    if kind == "segmenting_error":
        raise SegmentingError(segmenting.INVALID_POINT, leak())
    if kind == "chained_cause":
        try:
            raise ValueError(leak())
        except ValueError as exc:
            raise CatalogError(checkpoints.INVALID_STATION, "fixed text") from exc
    if kind == "implicit_context":
        try:
            raise ValueError(leak())
        except ValueError:
            raise CatalogError(checkpoints.INVALID_STATION, "fixed text")
    if kind == "subclass":
        raise CallerCatalogError("caller_reason", leak())
    raise AssertionError(kind)


CALLER_RAISES = ["value_error", "key_error", "attribute_error", "type_error", "caller_reason", "module_reason",
                 "segmenting_error", "chained_cause", "implicit_context", "subclass"]


class Truth:
    """What a caller's __contains__ may return: its truth value is the caller's code."""

    def __init__(self, kind):
        self.kind = kind

    def __bool__(self):
        caller_raises(self.kind)


def _entry(entry: str, kind: str):
    """(call, the module's fixed reason) for one place where the caller's code runs."""
    boom = lambda *args: caller_raises(kind)  # noqa: E731

    class Record(Mapping):
        def __init__(self, record, getitem=None, contains=None, truth=None):
            self.record, self.get_key, self.has_key, self.truth = record, getitem, contains, truth

        def __getitem__(self, key):
            return boom() if key == self.get_key else self.record[key]

        def __contains__(self, key):
            if key == self.has_key:
                boom()
            if key == self.truth:
                return Truth(kind)
            return key in self.record

        def __iter__(self):
            return iter(self.record)

        def __len__(self):
            return boom() if self.get_key == "__len__" else len(self.record)

    class Items(list):
        def __iter__(self):
            return boom()

    class Point(GeoPoint):
        def __getattribute__(self, name):
            return boom() if name == "lon" else object.__getattribute__(self, name)

    class Leg(AdoptedLeg):
        def __getattribute__(self, name):
            return boom() if name == "points" else object.__getattribute__(self, name)

    class Route(AdoptedRoute):
        def __getattribute__(self, name):
            return boom() if name == "trip_type" else object.__getattribute__(self, name)

    class Points(tuple):
        def __iter__(self):
            return boom()

    leg = ONE_WAY.legs[0]
    vias = {"outbound": [], "return": []}
    if entry == "station_getitem":
        return stations_call([GOOD, Record(secret_station(), getitem="lat")]), checkpoints.INVALID_STATIONS
    if entry == "station_contains":
        return stations_call([Record(secret_station(), contains="on_freeway")]), checkpoints.INVALID_STATIONS
    if entry == "station_contains_truth":
        return stations_call([Record(secret_station(), truth="name")]), checkpoints.INVALID_STATIONS
    if entry == "station_list_iteration":
        return stations_call(Items([GOOD])), checkpoints.INVALID_STATIONS
    if entry == "waypoints_len":
        return waypoints_call(Record(vias, getitem="__len__")), checkpoints.INVALID_WAYPOINTS
    if entry == "waypoints_contains":
        return waypoints_call(Record(vias, contains="return")), checkpoints.INVALID_WAYPOINTS
    if entry == "waypoints_getitem":
        return waypoints_call(Record(vias, getitem="outbound")), checkpoints.INVALID_WAYPOINTS
    if entry == "waypoint_list_iteration":
        return waypoints_call({"outbound": Items([waypoint("Synthetic", 100)]), "return": []}), checkpoints.INVALID_WAYPOINTS
    if entry == "waypoint_getitem":
        record = Record({"name": "Synthetic", "lat": SECRET_LAT, "lon": SECRET_LON}, getitem="name")
        return waypoints_call({"outbound": [record], "return": []}), checkpoints.INVALID_WAYPOINTS
    if entry == "route_attribute":
        route = Route(RS_ID, "routing", "one_way", SN_ID, None, None, None, ONE_WAY.legs)
        return (lambda: build_catalog(route, SCHEME, stations=[], station_snapshot_version=VERSION,
                                      waypoints={"outbound": []}, name="Synthetic route")), checkpoints.INVALID_ROUTE
    if entry == "route_leg":
        route = AdoptedRoute(RS_ID, "routing", "one_way", SN_ID, None, None, None, (Leg("outbound", leg.points, 0, ()),))
        return (lambda: build(route)), checkpoints.INVALID_ROUTE
    if entry == "route_points":
        route = AdoptedRoute(RS_ID, "routing", "one_way", SN_ID, None, None, None,
                             (AdoptedLeg("outbound", Points(leg.points), 0, ()),))
        return (lambda: build(route)), checkpoints.INVALID_ROUTE
    if entry == "route_point":
        route = one_way((at(0), Point(SECRET_LAT, SECRET_LON), at(3000)))
        return (lambda: build(route)), checkpoints.INVALID_ROUTE
    raise AssertionError(entry)


ENTRIES = ["station_getitem", "station_contains", "station_contains_truth", "station_list_iteration", "waypoints_len",
           "waypoints_contains", "waypoints_getitem", "waypoint_list_iteration", "waypoint_getitem", "route_attribute",
           "route_leg", "route_points", "route_point"]


@pytest.mark.parametrize("kind", CALLER_RAISES)
@pytest.mark.parametrize("entry", ENTRIES)
def test_cl_rte_4_any_exception_from_caller_code_becomes_the_stages_fixed_reason(entry, kind):
    call, reason = _entry(entry, kind)
    run_both(call, reason)


def test_cl_rte_1_call_replaces_the_caught_exception_and_chains_nothing():
    def reader():
        raise CallerCatalogError("caller_reason", leak())

    with pytest.raises(CatalogError) as caught:
        checkpoints._call(checkpoints.INVALID_STATIONS, "fixed detail", reader)
    assert_clean(caught.value, checkpoints.INVALID_STATIONS)
    assert str(caught.value) == "invalid_stations: fixed detail"
    assert checkpoints._call(checkpoints.INVALID_STATIONS, "fixed detail", lambda x: x + 1, 1) == 2


def test_cl_rte_3_a_missing_field_reported_by_the_mapping_is_an_error_not_a_skip():
    record = InheritedContains(secret_station(), "on_freeway")
    with pytest.raises(CatalogError) as caught:
        build(ONE_WAY, [GOOD, record])
    assert_clean(caught.value, checkpoints.INVALID_STATION)


def test_r25_1_the_modules_own_failures_have_no_chain_inside_the_callers_except_block():
    cases = [
        (lambda: build(ONE_WAY, [secret_station(), secret_station()]), CatalogError, checkpoints.DUPLICATE_STATION_REF),
        (lambda: build(ONE_WAY, name=""), CatalogError, checkpoints.INVALID_NAME),
        (lambda: build(ONE_WAY, scheme="curv-tercile-9-1"), SegmentingError, segmenting.INVALID_CATEGORY_SCHEME),
        (lambda: build(one_way((at(0), at(20)))), SegmentingError, segmenting.UNCLASSIFIABLE_SEGMENT),
        (lambda: build(ONE_WAY, scheme="curv-tercile-0-" + "9" * 400), CatalogError, checkpoints.UNSEGMENTABLE_ROUTE),
    ]
    for call, kind, reason in cases:
        try:
            raise CallerError(leak())
        except CallerError:
            try:
                call()
            except Exception as error:  # noqa: BLE001 - checked below
                assert type(error) is kind and error.reason == reason
                assert error.__cause__ is None and error.__context__ is None
                assert "SYN-SECRET" not in "".join(traceback.format_exception(error))
            else:
                raise AssertionError("no error")


def test_cl_rte_1_base_exceptions_that_are_not_exceptions_pass():
    class Interrupting(Raising):
        def __getitem__(self, key):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        build(ONE_WAY, [Interrupting(GOOD)])


# --- AC(9) messages, imports, I/O -------------------------------------------------------------------

def coordinate_strings(value: float) -> set[str]:
    return {repr(value), str(value), f"{value:.6f}", f"{value:.5f}", f"{value:.4f}", f"{value:.3f}"}


SECRET_POINT = at(1234.5678, 23.456)


@pytest.mark.parametrize("call", [
    lambda: build(ONE_WAY, [{**station("SYN-ST-1", 1234.5678, 23.456), "on_freeway": "yes"}]),
    lambda: build(ONE_WAY, [station("SYN-ST-1", 1234.5678, 23.456), station("SYN-ST-1", 1234.5678, 23.456)]),
    lambda: build(ONE_WAY, [{**station("SYN-ST-1", 1234.5678, 23.456), "lat": 123.456789}]),
    lambda: build(ONE_WAY, waypoints={"outbound": [waypoint("Synthetic", 1234.5678, 223.456)]}),
    lambda: build(ONE_WAY, waypoints={"outbound": [waypoint("Synthetic", 3234.5678, 23.456),
                                                   waypoint("Synthetic", 1234.5678, 23.456)]}),
    lambda: build(one_way((SECRET_POINT, at(1250))), [station("SYN-ST-1", 1234.5678, 23.456)]),
    lambda: build(one_way((SECRET_POINT, GeoPoint(SECRET_POINT.lat, math.inf))), []),
], ids=["freeway_flag", "duplicate", "lat_out_of_range", "waypoint_off_route", "waypoint_order", "curvature_none",
        "inf_point"])
def test_ac9_error_messages_do_not_contain_coordinates(call):
    with pytest.raises((CatalogError, SegmentingError)) as caught:
        call()
    text = str(caught.value) + repr(caught.value)
    for value in (SECRET_POINT.lat, SECRET_POINT.lon, at(3234.5678).lon, at(0, 223.456).lat, 123.456789):
        for s in coordinate_strings(value):
            assert s not in text
    assert caught.value.__cause__ is None and caught.value.__context__ is None


def _imported_modules(tree: ast.AST) -> set[str]:
    """Absolute names of every import in checkpoints.py (relative ones resolved against its package)."""
    package = ["moto_copilot", "routes"]
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[:len(package) - (node.level - 1)]
                module = ".".join(base + ([node.module] if node.module else []))
            else:
                module = node.module or ""
            names.add(module)
            names.update(f"{module}.{alias.name}" for alias in node.names)
    return names


def test_ac9_checkpoints_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging():
    text = CHECKPOINTS_PY.read_text(encoding="utf-8")
    tree = ast.parse(text)
    modules = _imported_modules(tree)
    assert {"moto_copilot.routing", "moto_copilot.routing.adoption", "moto_copilot.contracts",
            "moto_copilot.routes.segmenting"} <= modules  # the resolver works
    banned_roots = {"experiments", "http", "urllib", "urllib3", "requests", "httpx", "aiohttp", "socket", "ssl",
                    "logging", "subprocess", "os", "pathlib", "io", "shutil", "tempfile", "importlib", "pickle"}
    for module in modules:
        assert module.split(".")[0] not in banned_roots, module
        assert not (module == "moto_copilot.pace" or module.startswith("moto_copilot.pace.")), module
        assert "experiments" not in module.split("."), module
        assert "http_transport" not in module, module
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                assert func.id not in {"open", "print", "__import__", "exec", "eval", "compile", "input"}, func.id
            if isinstance(func, ast.Attribute):
                assert func.attr not in {"open", "write", "write_text", "write_bytes", "writelines", "mkdir",
                                         "touch", "unlink", "import_module", "debug", "info", "warning",
                                         "error", "exception", "critical", "log"}, func.attr
        if isinstance(node, ast.Name):
            assert node.id not in {"logging", "open", "print"}, node.id
    assert "logging" not in text and "environ" not in text and "getenv" not in text


def test_ac9_importing_checkpoints_loads_neither_pace_nor_a_network_module():
    code = ("import sys, moto_copilot.routes.checkpoints\n"
            "bad = [m for m in ('moto_copilot.pace', 'moto_copilot.routing.http_transport', 'http.client',"
            " 'urllib.request', 'requests', 'logging') if m in sys.modules]\n"
            "print(','.join(bad))\n")
    src = str(Path(__file__).resolve().parents[1] / "src")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60,
                          env={"PYTHONPATH": src, "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == ""


def test_the_routes_package_exports_the_new_names_and_keeps_the_old_ones():
    import moto_copilot.routes as routes
    for name in ("MatchParams", "align_to_route", "build_route", "common_stretch", "SegmentedLeg", "SegmentedRoute",
                 "SegmentingError", "classify_curvature", "parse_category_scheme", "segment_route", "CoverageError",
                 "RouteCoverage", "compute_ridden_share", "share_pct", "CatalogError", "RouteCatalog", "build_catalog"):
        assert name in routes.__all__ and hasattr(routes, name)
    assert issubclass(CatalogError, ValueError)


def test_fp7_the_module_docstring_states_the_settings_are_not_checked():
    doc = checkpoints.__doc__
    assert "have not been checked against real stations or real routes" in doc
    for claim in ("verified", "validated", "P90", "percentile", "Google"):
        assert claim not in doc
