"""SPEC-RTE RTE-3 (Issue #26): `ridden_share_pct`, the share of a route lying near the pace trips' tracks.

All inputs are synthetic (E-3): positions are made by formula as x metres east and y metres north
of 0 deg N, 0 deg E (open ocean), so no coordinate here is a place anyone rides; trip ids are
obviously invented (`fake-pace-..`, `fake-holdout-..`). Routes are built directly as `AdoptedRoute`
values, or obtained through `routing.get_route` from synthetic target GPX bytes and from a synthetic
route snapshot stored in a pytest temporary directory and read back in Snapshot Mode (E-4). No test
opens a network connection; any socket use fails.
"""
from __future__ import annotations

import ast
import dataclasses
import datetime as dt
import math
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.ingest import TrackPoint, haversine_m
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.routes import CoverageError, RouteCoverage, compute_ridden_share, coverage, share_pct
from moto_copilot.routing import AdoptedLeg, AdoptedRoute, SnapshotStore, TargetGpxRequest, ValhallaClient, get_route

import test_routing_engine as eng

EARTH_RADIUS_M = 6_371_000.0
COVERAGE_PY = Path(coverage.__file__)
PACE, PACE2, HOLDOUT = "fake-pace-01", "fake-pace-02", "fake-holdout-01"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use in this module fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- synthetic geometry ---------------------------------------------------------------------------

def at(x_m: float, y_m: float = 0.0) -> GeoPoint:
    """x metres east and y metres north of 0 deg N, 0 deg E."""
    return GeoPoint(math.degrees(y_m / EARTH_RADIUS_M), math.degrees(x_m / EARTH_RADIUS_M))


def xs(x0: float, x1: float, step: float = 50.0, y: float = 0.0) -> tuple[GeoPoint, ...]:
    """Points on the line y from x0 to x1 (both included), at most `step` apart."""
    n = max(1, math.ceil(abs(x1 - x0) / step))
    return tuple(at(x0 + (x1 - x0) * i / n, y) for i in range(n + 1))


def ys(x: float, y0: float, y1: float, step: float = 10.0) -> tuple[GeoPoint, ...]:
    n = max(1, math.ceil(abs(y1 - y0) / step))
    return tuple(at(x, y0 + (y1 - y0) * i / n) for i in range(n + 1))


class Bare:
    """A track point with lat and lon only (no time)."""

    def __init__(self, lat, lon):
        self.lat, self.lon = lat, lon


def track(points) -> list[Bare]:
    return [Bare(p.lat, p.lon) for p in points]


def leg(direction: str, points) -> AdoptedLeg:
    return AdoptedLeg(direction=direction, points=tuple(points), distance_m=0, road_names=())


def one_way(points, route_id: str = "RG-abcdef0123") -> AdoptedRoute:
    return AdoptedRoute(route_id=route_id, route_source="target_gpx", trip_type="one_way", snapshot_id=None,
                        target_gpx_ref="0" * 64, turnaround_m=None, turnaround_source=None,
                        legs=(leg("outbound", points),))


def round_trip(outbound, back, route_id: str = "RG-abcdef0123") -> AdoptedRoute:
    return AdoptedRoute(route_id=route_id, route_source="target_gpx", trip_type="round_trip", snapshot_id=None,
                        target_gpx_ref="0" * 64, turnaround_m=None, turnaround_source=None,
                        legs=(leg("outbound", outbound), leg("return", back)))


def reverse(route: AdoptedRoute) -> AdoptedRoute:
    """The same route ridden the other way: every leg reversed (and, for a round trip, swapped)."""
    if route.trip_type == "one_way":
        return one_way(tuple(reversed(route.legs[0].points)), route.route_id)
    return round_trip(tuple(reversed(route.legs[1].points)), tuple(reversed(route.legs[0].points)), route.route_id)


def share(route, tracks: dict, trip_ids=None) -> RouteCoverage:
    return compute_ridden_share(route, list(tracks) if trip_ids is None else trip_ids, tracks)


def expected(n: int, total: int) -> int:
    return 0 if n == 0 else max(1, 100 * n // total)


# --- AC(1) S42 ------------------------------------------------------------------------------------

def test_ac1_s42_a_route_equal_to_a_listed_track_is_100():
    points = xs(0, 3000.5)
    result = share(one_way(points), {PACE: track(points)})
    assert result == RouteCoverage(ridden_share_pct=100, n_counted=31, n_samples=31)
    back = tuple(reversed(points))
    result = share(round_trip(points, back), {PACE: track(points)})
    assert result == RouteCoverage(ridden_share_pct=100, n_counted=62, n_samples=62)


def test_ac1_s42_a_track_parallel_30_m_away_is_100():
    route = one_way(xs(0, 3000.5))
    result = share(route, {PACE: track(xs(0, 3000.5, step=10.0, y=30.0))})
    assert result.ridden_share_pct == 100 and result.n_counted == result.n_samples == 31
    result = share(route, {PACE: track(xs(0, 3000.5, step=10.0, y=-30.0))})
    assert result.ridden_share_pct == 100


def test_ac1_s42_a_route_96_percent_along_the_track_is_at_least_95_and_follows_rs6():
    route = one_way(xs(0, 10000.5))  # samples at 0 .. 10000 m: N = 101
    result = share(route, {PACE: track(xs(0, 9600, step=10.0))})  # 9600 / 10000.5 of the length
    assert (result.n_counted, result.n_samples) == (97, 101)  # samples 0 .. 9600 m are near
    assert result.ridden_share_pct >= 95
    assert result.ridden_share_pct == expected(97, 101) == share_pct(97, 101) == 96


@pytest.mark.parametrize("offset", [200.0, -200.0, 250.0, 500.0, 5000.0])
def test_ac1_s42_a_route_apart_from_every_track_is_0(offset):
    result = share(one_way(xs(0, 3000.5)), {PACE: track(xs(0, 3000.5, step=10.0, y=offset))})
    assert result == RouteCoverage(ridden_share_pct=0, n_counted=0, n_samples=31)


@pytest.mark.parametrize("cross_x", [1500.0, 1530.0, 1550.0, 1575.0])
def test_ac1_s42_a_track_crossing_the_route_at_one_junction_is_0(cross_x):
    # 1550: the track's crossing point is exactly 50 m from two samples (1500, 1600): a run of 2
    result = share(one_way(xs(0, 3000.5)), {PACE: track(ys(cross_x, -2000.0, 2000.0))})
    assert result.ridden_share_pct == 0 and result.n_counted == 0


ROUTE_CASES = {
    "equal": (xs(0, 3000.5), xs(0, 3000.5)),
    "parallel_30m": (xs(0, 3000.5), xs(0, 3000.5, step=10.0, y=30.0)),
    "96_percent": (xs(0, 10000.5), xs(0, 9600, step=10.0)),
    "94_percent": (xs(0, 10000.5), xs(0, 9400, step=10.0)),
    "apart": (xs(0, 3000.5), xs(0, 3000.5, step=10.0, y=200.0)),
    "junction": (xs(0, 3000.5), ys(1500.0, -2000.0, 2000.0)),
    "middle_stretch": (xs(0, 5000.5), xs(1200, 3400, step=10.0)),
}


@pytest.mark.parametrize("case", sorted(ROUTE_CASES))
def test_ac1_s42_a_reversed_route_gives_the_same_value(case):
    points, near = ROUTE_CASES[case]
    tracks = {PACE: track(near)}
    forward = share(one_way(points), tracks)
    assert share(reverse(one_way(points)), tracks).ridden_share_pct == forward.ridden_share_pct
    trip = round_trip(points, tuple(reversed(points)))
    assert share(trip, tracks).ridden_share_pct == forward.ridden_share_pct
    assert share(reverse(trip), tracks).ridden_share_pct == forward.ridden_share_pct


def test_ac1_s42_a_route_ridden_only_by_a_trip_not_in_trip_ids_is_0():
    points = xs(0, 3000.5)
    tracks = {PACE: track(xs(0, 3000.5, step=10.0, y=5000.0)), HOLDOUT: track(points)}
    result = compute_ridden_share(one_way(points), [PACE], tracks)
    assert result == RouteCoverage(ridden_share_pct=0, n_counted=0, n_samples=31)
    # control: the same track listed as a pace trip gives 100
    assert compute_ridden_share(one_way(points), [PACE, HOLDOUT], tracks).ridden_share_pct == 100


class Watched(dict):
    """A mapping that records every key looked up."""

    def __init__(self, *args):
        super().__init__(*args)
        self.looked_up: list = []

    def __getitem__(self, key):
        self.looked_up.append(key)
        return super().__getitem__(key)

    def __contains__(self, key):
        self.looked_up.append(key)
        return super().__contains__(key)

    def __iter__(self):
        raise AssertionError("the tracks mapping must not be iterated")

    def keys(self):
        raise AssertionError("the tracks mapping must not be listed")

    def values(self):
        raise AssertionError("the tracks mapping must not be listed")

    def items(self):
        raise AssertionError("the tracks mapping must not be listed")


class Untouchable:
    """A holdout track that fails the test when anything reads it."""

    def __getattribute__(self, name):
        raise AssertionError("a track that is not in trip_ids was read")

    def __len__(self):
        raise AssertionError("a track that is not in trip_ids was read")

    def __iter__(self):
        raise AssertionError("a track that is not in trip_ids was read")

    def __getitem__(self, index):
        raise AssertionError("a track that is not in trip_ids was read")


def test_rs1_a_trip_not_in_trip_ids_is_never_looked_up_read_or_checked():
    points = xs(0, 3000.5)
    tracks = Watched({PACE: track(points), HOLDOUT: Untouchable(), "fake-broken-02": [Bare(float("nan"), 999.0)]})
    result = compute_ridden_share(one_way(points), [PACE], tracks)
    assert result.ridden_share_pct == 100
    assert set(tracks.looked_up) == {PACE}
    # with no pace trip, no key is looked up at all
    tracks = Watched({HOLDOUT: Untouchable()})
    assert compute_ridden_share(one_way(points), [], tracks).ridden_share_pct is None
    assert tracks.looked_up == []


def test_rs1_several_listed_trips_are_used_together():
    route = one_way(xs(0, 4000.5))  # N = 41
    tracks = {PACE: track(xs(0, 1500, step=10.0)), PACE2: track(xs(2500, 4000.5, step=10.0))}
    result = share(route, tracks)
    assert (result.n_counted, result.n_samples) == (16 + 16, 41)
    assert result.ridden_share_pct == expected(32, 41) == 78
    # the order of trip_ids and of the mapping does not matter
    swapped = {PACE2: tracks[PACE2], PACE: tracks[PACE]}
    assert compute_ridden_share(route, [PACE2, PACE], swapped) == result


# --- AC(2) RS-6 rounding --------------------------------------------------------------------------

@pytest.mark.parametrize("n, total, pct", [
    (0, 1000, 0), (3, 1000, 1), (949, 1000, 94), (950, 1000, 95), (999, 1000, 99), (1000, 1000, 100),
    (0, 1, 0), (1, 1, 100), (1, 101, 1), (95, 101, 94), (97, 101, 96), (1, 1000, 1), (9, 1000, 1),
    (10, 1000, 1), (11, 1000, 1), (19, 1000, 1), (20, 1000, 2), (994, 1000, 99), (995, 1000, 99),
    (19, 20, 95), (3, 301, 1),
])
def test_ac2_rs6_rounding(n, total, pct):
    assert share_pct(n, total) == pct


def test_ac2_rs6_matches_the_three_constraints_on_every_count_up_to_400():
    for total in range(1, 401):
        for n in range(total + 1):
            pct = share_pct(n, total)
            assert isinstance(pct, int) and 0 <= pct <= 100
            assert (pct == 0) == (n == 0)  # (a): 0 exactly when nothing is counted
            assert (pct == 100) == (n == total)  # (c): 100 only when every sample is counted
            for threshold in (2, 50, 94, 95, 99):  # (b): >= T exactly when n / N >= T / 100
                assert (pct >= threshold) == (100 * n >= threshold * total)


@pytest.mark.parametrize("n, total", [(-1, 10), (11, 10), (0, 0), (1, 0), (True, 10), (1, True), (1.0, 10),
                                      (1, 10.0), (None, 10), ("1", 10)])
def test_ac2_rs6_broken_counts_are_an_error(n, total):
    with pytest.raises(CoverageError) as error:
        share_pct(n, total)
    assert error.value.reason == coverage.INVALID_COUNTS


def test_ac2_rs6_a_geometric_case_with_a_share_under_1_percent_is_1():
    route = one_way(xs(0, 30000.5))  # N = 301
    result = share(route, {PACE: track(xs(1000, 1200, step=10.0))})  # samples 1000, 1100, 1200
    assert (result.n_counted, result.n_samples) == (3, 301)
    assert result.ridden_share_pct == 1


def test_ac2_rs6_a_geometric_case_of_94():
    route = one_way(xs(0, 10000.5))  # N = 101
    result = share(route, {PACE: track(xs(0, 9400, step=10.0))})  # samples 0 .. 9400 m
    assert (result.n_counted, result.n_samples) == (95, 101)
    assert result.ridden_share_pct == 94


# --- AC(3) runs -----------------------------------------------------------------------------------

def test_ac3_two_consecutive_near_samples_do_not_count_and_three_do():
    route = one_way(xs(0, 2000.5))  # N = 21
    two = share(route, {PACE: track(xs(1000, 1100, step=10.0))})
    assert (two.ridden_share_pct, two.n_counted, two.n_samples) == (0, 0, 21)
    three = share(route, {PACE: track(xs(1000, 1200, step=10.0))})
    assert (three.ridden_share_pct, three.n_counted) == (expected(3, 21), 3)
    one = share(route, {PACE: track(xs(1000, 1000, step=10.0))})
    assert one.n_counted == 0


def test_ac3_only_the_runs_of_three_or_more_count():
    route = one_way(xs(0, 3000.5))  # N = 31
    tracks = {PACE: track(xs(200, 300, step=10.0) + xs(1000, 1200, step=10.0) + xs(2000, 2500, step=10.0))}
    result = share(route, tracks)  # runs: 2 (not counted), 3, 6
    assert (result.n_counted, result.n_samples) == (9, 31)
    assert result.ridden_share_pct == expected(9, 31) == 29


def test_ac3_a_run_does_not_cross_from_the_outbound_leg_into_the_return_leg():
    out = xs(0, 2000.5)  # outbound samples 0, 100 .. 2000 m
    back = tuple(reversed(out))  # return samples at 2000.5, 1900.5 .. 0.5 m
    near_turnaround = {PACE: track(xs(1900, 2000.5, step=10.0))}
    result = share(round_trip(out, back), near_turnaround)
    # outbound: 1900, 2000 near; return: 2000.5, 1900.5 near -> two runs of 2, never one run of 4
    assert (result.ridden_share_pct, result.n_counted, result.n_samples) == (0, 0, 42)
    longer = share(round_trip(out, back), {PACE: track(xs(1800, 2000.5, step=10.0))})
    assert (longer.n_counted, longer.n_samples) == (6, 42)  # 3 + 3


# --- AC(4) sampling -------------------------------------------------------------------------------

def _positions(points):
    return [(p.lat, p.lon) for p in points]


def _assert_samples_at(samples, metres):
    assert len(samples) == len(metres)
    for (lat, lon), x in zip(samples, metres):
        want = at(x)
        assert haversine_m(lat, lon, want.lat, want.lon) < 1e-6


def test_ac4_a_250_m_leg_has_three_samples_at_0_100_and_200_m():
    _assert_samples_at(coverage._sample_leg(_positions([at(0), at(250)])), [0, 100, 200])
    _assert_samples_at(coverage._sample_leg(_positions([at(0), at(150), at(250)])), [0, 100, 200])  # interpolated
    _assert_samples_at(coverage._sample_leg(_positions(xs(0, 250, step=7.0))), [0, 100, 200])
    assert share(one_way([at(0), at(250)]), {PACE: track([at(0)])}).n_samples == 3


def test_ac4_the_end_is_a_sample_only_on_a_multiple_of_100_m():
    _assert_samples_at(coverage._sample_leg(_positions([at(0), at(300.5)])), [0, 100, 200, 300])
    _assert_samples_at(coverage._sample_leg(_positions([at(0), at(99.5)])), [0])
    _assert_samples_at(coverage._sample_leg(_positions([at(0), at(100.5)])), [0, 100])


def test_rs3_on_an_exact_multiple_of_100_m_the_end_is_a_sample(monkeypatch):
    # haversine is replaced by an exact planar distance (100 m per unit) so the leg is exactly 200 m
    monkeypatch.setattr(coverage, "haversine_m", lambda a, b, c, d: math.hypot(c - a, d - b) * 100.0)
    samples = coverage._sample_leg([(0.0, 0.0), (0.0, 1.5), (0.0, 2.0)])
    assert samples == [(0.0, 0.0), (0.0, 1.0), (0.0, 2.0)]
    assert coverage._sample_leg([(0.0, 0.0), (0.0, 1.0)]) == [(0.0, 0.0), (0.0, 1.0)]


def test_rs4_exactly_50_m_is_near(monkeypatch):
    monkeypatch.setattr(coverage, "haversine_m", lambda *args: 50.0)
    assert coverage._NearIndex([(0.0, 0.0)]).near(0.0, 0.0)
    monkeypatch.setattr(coverage, "haversine_m", lambda *args: math.nextafter(50.0, 51.0))
    assert not coverage._NearIndex([(0.0, 0.0)]).near(0.0, 0.0)


def test_ac4_samples_are_interpolated_on_the_step_they_fall_on_and_repeated_points_are_harmless():
    points = [at(0), at(40), at(40), at(40, 30), at(110, 30)]  # 40 east, 30 north, 70 east: 140 m
    samples = coverage._sample_leg(_positions(points))
    assert len(samples) == 2
    want = at(70, 30)  # 100 m along: 30 m into the last step
    assert haversine_m(*samples[1], want.lat, want.lon) < 1e-6
    north = coverage._sample_leg(_positions([at(0, 0), at(0, 250)]))  # interpolated in latitude
    for (lat, lon), y in zip(north, (0, 100, 200), strict=True):
        assert haversine_m(lat, lon, at(0, y).lat, at(0, y).lon) < 1e-6
    diagonal = coverage._sample_leg(_positions([at(0, 0), at(300.3, 400.4)]))  # 500.5 m north-east
    for (lat, lon), k in zip(diagonal, range(6), strict=True):
        want = at(60 * k, 80 * k)
        assert haversine_m(lat, lon, want.lat, want.lon) < 1e-3


def test_ac4_n_samples_is_the_sum_over_the_legs():
    out = xs(0, 250.5)  # 3 samples
    back = (at(250.5), at(250.5, 375), at(0, 375), at(0, 0))  # 375 + 250.5 + 375 = 1000.5 m: 11 samples
    result = share(round_trip(out, back), {PACE: track([at(5000, 5000)])})
    assert result.n_samples == 3 + 11
    assert share(round_trip(out, back), {}, trip_ids=[]).n_samples == 14


# --- AC(5) the 50 m distance ----------------------------------------------------------------------

@pytest.mark.parametrize("offset, near", [(49.9, True), (-49.9, True), (50.1, False), (-50.1, False)])
def test_ac5_near_within_50_m_by_haversine(offset, near):
    route = one_way(xs(0, 200.5))  # samples at 0, 100, 200 m
    points = [at(0, offset), at(100, offset), at(200, offset)]
    for x, p in zip((0, 100, 200), points):
        assert abs(haversine_m(p.lat, p.lon, at(x).lat, at(x).lon) - abs(offset)) < 1e-6
    result = share(route, {PACE: track(points)})
    assert (result.n_counted, result.ridden_share_pct) == ((3, 100) if near else (0, 0))


def test_ac5_the_track_points_are_not_interpolated():
    route = one_way(xs(0, 400.5))  # samples at 0 .. 400 m
    sparse = [at(-300, 10), at(700, 10)]  # the line between them passes 10 m from every sample
    assert share(route, {PACE: track(sparse)}).n_counted == 0


def test_ac5_the_grid_finds_points_on_every_side_and_far_from_the_origin():
    for lat0, lon0 in ((0.0, 0.0), (0.0, 179.9995), (0.0, -179.9995), (60.0, 10.0), (-45.0, -100.0), (89.999, 0.0)):
        index = coverage._NearIndex([(lat0, lon0)])
        for bearing in range(0, 360, 15):
            for distance, inside in ((49.9, True), (50.1, False)):
                b = math.radians(bearing)
                dlat = distance * math.cos(b) / EARTH_RADIUS_M
                dlon = distance * math.sin(b) / (EARTH_RADIUS_M * math.cos(math.radians(lat0)))
                lat, lon = lat0 + math.degrees(dlat), lon0 + math.degrees(dlon)
                lon = (lon + 180.0) % 360.0 - 180.0
                d = haversine_m(lat, lon, lat0, lon0)
                assert index.near(lat, lon) == (d <= 50.0), (lat0, lon0, bearing, distance)
                if abs(d - distance) < 0.05:
                    assert index.near(lat, lon) == inside


def test_ac5_the_grid_agrees_with_a_full_scan():
    track_points = [(math.degrees((37 * i % 300) / EARTH_RADIUS_M), math.degrees((53 * i % 900) / EARTH_RADIUS_M))
                    for i in range(400)]
    index = coverage._NearIndex(track_points)
    for k in range(600):
        lat = math.degrees(((k * 29) % 360 - 30) / EARTH_RADIUS_M)
        lon = math.degrees(((k * 71) % 1000 - 50) / EARTH_RADIUS_M)
        full = any(haversine_m(lat, lon, a, b) <= 50.0 for a, b in track_points)
        assert index.near(lat, lon) == full


# --- AC(6) null and errors ------------------------------------------------------------------------

def test_ac6_no_pace_trip_is_null():
    points = xs(0, 3000.5)
    result = compute_ridden_share(one_way(points), [], {HOLDOUT: track(points)})
    assert result == RouteCoverage(ridden_share_pct=None, n_counted=None, n_samples=31)
    assert compute_ridden_share(one_way(points), (), {}).ridden_share_pct is None


def test_ac6_a_listed_trip_with_no_track_is_null_even_when_another_listed_trip_matches():
    points = xs(0, 3000.5)
    assert compute_ridden_share(one_way(points), [PACE], {}).ridden_share_pct is None
    result = compute_ridden_share(one_way(points), [PACE, PACE2], {PACE: track(points)})
    assert result == RouteCoverage(ridden_share_pct=None, n_counted=None, n_samples=31)


@pytest.mark.parametrize("empty", [[], ()])
def test_ac6_a_listed_trip_whose_track_has_no_point_is_null(empty):
    points = xs(0, 3000.5)
    assert compute_ridden_share(one_way(points), [PACE], {PACE: empty}).ridden_share_pct is None
    result = compute_ridden_share(one_way(points), [PACE, PACE2], {PACE: track(points), PACE2: empty})
    assert result.ridden_share_pct is None and result.n_counted is None


GOOD_ROUTE = one_way(xs(0, 1000.5))
GOOD_TRACK = track(xs(0, 1000.5))


def _bad_route_point(lat, lon):
    return one_way((at(0), GeoPoint(lat, lon), at(500)))


ERROR_CASES = {
    "duplicate_trip_id": ((GOOD_ROUTE, [PACE, PACE], {PACE: GOOD_TRACK}), coverage.DUPLICATE_TRIP_ID),
    "duplicate_trip_id_without_tracks": ((GOOD_ROUTE, [PACE, PACE2, PACE], {}), coverage.DUPLICATE_TRIP_ID),
    "track_nan_lat": ((GOOD_ROUTE, [PACE], {PACE: [Bare(float("nan"), 0.0)]}), coverage.INVALID_POINT),
    "track_inf_lon": ((GOOD_ROUTE, [PACE], {PACE: [Bare(0.0, float("inf"))]}), coverage.INVALID_POINT),
    "track_minus_inf_lat": ((GOOD_ROUTE, [PACE], {PACE: [Bare(float("-inf"), 0.0)]}), coverage.INVALID_POINT),
    "track_lat_over_90": ((GOOD_ROUTE, [PACE], {PACE: GOOD_TRACK + [Bare(90.0001, 0.0)]}), coverage.INVALID_POINT),
    "track_lat_under_minus_90": ((GOOD_ROUTE, [PACE], {PACE: [Bare(-90.5, 0.0)]}), coverage.INVALID_POINT),
    "track_lon_over_180": ((GOOD_ROUTE, [PACE], {PACE: [Bare(0.0, 180.5)]}), coverage.INVALID_POINT),
    "track_lon_under_minus_180": ((GOOD_ROUTE, [PACE], {PACE: [Bare(0.0, -181)]}), coverage.INVALID_POINT),
    "track_huge_int": ((GOOD_ROUTE, [PACE], {PACE: [Bare(10 ** 400, 0)]}), coverage.INVALID_POINT),
    "track_bool": ((GOOD_ROUTE, [PACE], {PACE: [Bare(True, 0.0)]}), coverage.INVALID_POINT),
    "track_string_coordinate": ((GOOD_ROUTE, [PACE], {PACE: [Bare("0.0", 0.0)]}), coverage.INVALID_POINT),
    "track_none_coordinate": ((GOOD_ROUTE, [PACE], {PACE: [Bare(None, 0.0)]}), coverage.INVALID_POINT),
    "track_point_without_lat": ((GOOD_ROUTE, [PACE], {PACE: [(0.0, 0.0)]}), coverage.INVALID_POINT),
    "track_dict_point": ((GOOD_ROUTE, [PACE], {PACE: [{"lat": 0.0, "lon": 0.0}]}), coverage.INVALID_POINT),
    "track_is_a_string": ((GOOD_ROUTE, [PACE], {PACE: "0.0,0.0"}), coverage.INVALID_TRACK),
    "track_is_none": ((GOOD_ROUTE, [PACE], {PACE: None}), coverage.INVALID_TRACK),
    "track_is_a_set": ((GOOD_ROUTE, [PACE], {PACE: {Bare(0.0, 0.0)}}), coverage.INVALID_TRACK),
    # a broken listed track is an error even when another listed trip has no track (not a null)
    "broken_track_and_missing_track": ((GOOD_ROUTE, [PACE, PACE2], {PACE2: [Bare(float("nan"), 0.0)]}),
                                       coverage.INVALID_POINT),
    "broken_track_and_empty_track": ((GOOD_ROUTE, [PACE, PACE2], {PACE: [], PACE2: [Bare(0.0, 200.0)]}),
                                     coverage.INVALID_POINT),
    "route_nan": ((_bad_route_point(float("nan"), 0.0), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_POINT),
    "route_inf": ((_bad_route_point(0.0, float("inf")), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_POINT),
    "route_lat_out_of_range": ((_bad_route_point(91.0, 0.0), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_POINT),
    "route_lon_out_of_range": ((_bad_route_point(0.0, -180.25), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_POINT),
    "route_broken_with_no_pace_trip": ((_bad_route_point(float("nan"), 0.0), [], {}), coverage.INVALID_POINT),
    "route_broken_return_leg": ((round_trip(xs(0, 500), (at(500), GeoPoint(0.0, 200.0))), [PACE], {PACE: GOOD_TRACK}),
                                coverage.INVALID_POINT),
    "route_not_adopted": ((object(), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_ROUTE),
    "route_none": ((None, [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_ROUTE),
    "route_one_point_leg": ((one_way((at(0),)), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_LEG),
    "route_no_point_leg": ((one_way(()), [PACE], {PACE: GOOD_TRACK}), coverage.INVALID_LEG),
    "route_zero_length_leg": ((one_way((at(10), at(10), at(10))), [PACE], {PACE: GOOD_TRACK}),
                              coverage.ZERO_LENGTH_LEG),
    "route_zero_length_return": ((round_trip(xs(0, 500), (at(500), at(500))), [], {}), coverage.ZERO_LENGTH_LEG),
    "round_trip_with_one_leg": ((dataclasses.replace(GOOD_ROUTE, trip_type="round_trip"), [PACE], {PACE: GOOD_TRACK}),
                                coverage.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "one_way_with_two_legs": ((dataclasses.replace(round_trip(xs(0, 500), xs(500, 0)), trip_type="one_way"), [PACE],
                               {PACE: GOOD_TRACK}), coverage.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "legs_in_the_wrong_order": ((dataclasses.replace(round_trip(xs(0, 500), xs(500, 0)),
                                                     legs=(leg("return", xs(500, 0)), leg("outbound", xs(0, 500)))),
                                 [PACE], {PACE: GOOD_TRACK}), coverage.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "unknown_trip_type": ((dataclasses.replace(GOOD_ROUTE, trip_type="loop"), [PACE], {PACE: GOOD_TRACK}),
                          coverage.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "trip_ids_is_a_string": ((GOOD_ROUTE, PACE, {PACE: GOOD_TRACK}), coverage.INVALID_TRIP_IDS),
    "trip_ids_is_none": ((GOOD_ROUTE, None, {PACE: GOOD_TRACK}), coverage.INVALID_TRIP_IDS),
    "trip_ids_is_a_set": ((GOOD_ROUTE, {PACE}, {PACE: GOOD_TRACK}), coverage.INVALID_TRIP_IDS),
    "trip_id_not_a_string": ((GOOD_ROUTE, [1], {1: GOOD_TRACK}), coverage.INVALID_TRIP_IDS),
    "trip_id_empty": ((GOOD_ROUTE, [""], {"": GOOD_TRACK}), coverage.INVALID_TRIP_IDS),
    "tracks_not_a_mapping": ((GOOD_ROUTE, [PACE], [(PACE, GOOD_TRACK)]), coverage.INVALID_TRACKS),
    "tracks_none_with_no_pace_trip": ((GOOD_ROUTE, [], None), coverage.INVALID_TRACKS),
}


@pytest.mark.parametrize("case", sorted(ERROR_CASES))
def test_ac6_broken_input_is_an_error_not_a_null(case):
    (route, trip_ids, tracks), reason = ERROR_CASES[case]
    with pytest.raises(CoverageError) as error:
        compute_ridden_share(route, trip_ids, tracks)
    assert error.value.reason == reason
    assert isinstance(error.value, ValueError)


def test_ac6_the_good_inputs_used_for_the_error_cases_are_valid():
    assert compute_ridden_share(GOOD_ROUTE, [PACE], {PACE: GOOD_TRACK}).ridden_share_pct == 100
    assert compute_ridden_share(round_trip(xs(0, 500), xs(500, 0)), [PACE], {PACE: GOOD_TRACK}).ridden_share_pct == 100
    assert compute_ridden_share(GOOD_ROUTE, [], {}).ridden_share_pct is None


# --- AC(7) geometry only, no I/O, no coordinates out ----------------------------------------------

def test_ac7_points_with_or_without_a_time_give_the_same_result():
    points = xs(0, 3000.5)
    near = xs(0, 2000, step=10.0, y=20.0)
    t0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    as_geo = share(one_way(points), {PACE: list(near)})
    as_bare = share(one_way(points), {PACE: track(near)})
    as_timed = share(one_way(points), {PACE: [TrackPoint(p.lat, p.lon, t0 + dt.timedelta(seconds=i))
                                              for i, p in enumerate(near)]})
    assert as_geo == as_bare == as_timed
    assert as_geo.n_counted == 21 and as_geo.n_samples == 31


def test_ac7_a_time_is_never_read():
    class TimeBomb:
        def __init__(self, lat, lon):
            self.lat, self.lon = lat, lon

        @property
        def time(self):
            raise AssertionError("the time of a track point was read")

    points = xs(0, 1000.5)
    assert share(one_way(points), {PACE: [TimeBomb(p.lat, p.lon) for p in points]}).ridden_share_pct == 100


def test_ac7_the_result_has_no_coordinate_field():
    assert [f.name for f in dataclasses.fields(RouteCoverage)] == ["ridden_share_pct", "n_counted", "n_samples"]
    points = (at(0.0123456 * EARTH_RADIUS_M / 1e6), at(512.345, 7.89))
    result = share(one_way(points + (at(1500.5),)), {PACE: track(points)})
    for value in dataclasses.astuple(result):
        assert value is None or (isinstance(value, int) and not isinstance(value, bool))
    text = repr(result)
    for p in points:
        for coordinate in (p.lat, p.lon):
            assert repr(coordinate) not in text
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.ridden_share_pct = 1  # type: ignore[misc]


SECRET_TRIP = "fake-secret-trip-77"
MESSAGE_CASES = [
    (one_way((at(0), GeoPoint(0.0123456, 123.456789), GeoPoint(91.2345678, 0.0234567))), [PACE], {PACE: GOOD_TRACK}),
    (one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(float("nan"), 0.0345678))), [PACE], {PACE: GOOD_TRACK}),
    (GOOD_ROUTE, [SECRET_TRIP], {SECRET_TRIP: [Bare(0.0123456, 0.0234567), Bare(0.0123456, 181.2345678)]}),
    (GOOD_ROUTE, [SECRET_TRIP], {SECRET_TRIP: [Bare(0.0123456, 0.0234567), Bare(float("inf"), 0.0345678)]}),
    (GOOD_ROUTE, [SECRET_TRIP], {SECRET_TRIP: [Bare(0.0123456, 0.0234567), Bare("0.0345678", 0.0)]}),
    (GOOD_ROUTE, [SECRET_TRIP, SECRET_TRIP], {SECRET_TRIP: GOOD_TRACK}),
    (GOOD_ROUTE, [SECRET_TRIP], {SECRET_TRIP: "0.0123456,0.0234567"}),
    (one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0123456, 0.0234567))), [SECRET_TRIP], {}),
]


@pytest.mark.parametrize("index", range(len(MESSAGE_CASES)))
def test_ac7_error_messages_carry_no_coordinate_and_no_trip_id(index):
    route, trip_ids, tracks = MESSAGE_CASES[index]
    with pytest.raises(CoverageError) as error:
        compute_ridden_share(route, trip_ids, tracks)
    message = str(error.value) + repr(error.value)
    for digits in ("0123456", "0234567", "0345678", "123.45", "91.23", "181.23", "456789", "2345678"):
        assert digits not in message
    assert "nan" not in message.lower().replace("non-finite", "") and "inf" not in message.replace("non-finite", "")
    assert SECRET_TRIP not in message and "secret" not in message
    assert error.value.__cause__ is None and error.value.__context__ is None


def _imported_modules(tree: ast.AST) -> set[str]:
    """Absolute names of every import in coverage.py (relative ones resolved against its package)."""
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


def test_ac7_coverage_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging():
    text = COVERAGE_PY.read_text(encoding="utf-8")
    tree = ast.parse(text)
    modules = _imported_modules(tree)
    assert "moto_copilot.ingest" in modules and "moto_copilot.routing" in modules  # the resolver works
    banned_roots = {"experiments", "http", "urllib", "urllib3", "requests", "httpx", "aiohttp", "socket", "ssl",
                    "logging", "subprocess", "os", "pathlib", "io", "shutil", "tempfile", "importlib", "pickle",
                    "json", "csv"}
    for module in modules:
        assert module.split(".")[0] not in banned_roots, module
        assert not (module == "moto_copilot.pace" or module.startswith("moto_copilot.pace.")), module
        assert "experiments" not in module.split("."), module
        assert "http_transport" not in module, module
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                assert func.id not in {"open", "print", "__import__", "exec", "eval", "compile"}, func.id
            if isinstance(func, ast.Attribute):
                assert func.attr not in {"open", "write", "write_text", "write_bytes", "writelines", "mkdir",
                                         "touch", "unlink", "import_module", "debug", "info", "warning",
                                         "error", "exception", "critical", "log", "dump", "dumps"}, func.attr
        if isinstance(node, ast.Name):
            assert node.id not in {"logging", "open", "print"}, node.id
    assert "logging" not in text and "environ" not in text and "getenv" not in text


def test_ac7_importing_coverage_loads_neither_pace_nor_a_network_module():
    code = ("import sys, moto_copilot.routes.coverage\n"
            "bad = [m for m in ('moto_copilot.pace', 'moto_copilot.routing.http_transport', 'http.client',"
            " 'urllib.request', 'requests', 'logging') if m in sys.modules]\n"
            "print(','.join(bad))\n")
    src = str(Path(__file__).resolve().parents[1] / "src")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60,
                          env={"PYTHONPATH": src, "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == ""


# --- AC(8) wording --------------------------------------------------------------------------------

def test_ac8_the_module_docstring_states_the_rs8_limits():
    doc = " ".join(coverage.__doc__.split())
    assert "does not guarantee that the rider rode the same road" in doc
    assert "does not stand for every road the rider has ridden" in doc
    assert "100 m spacing, the 50 m distance and the 3-sample run are MVP settings" in doc
    assert "have not been checked against real data" in doc
    assert "for information only" in doc
    lowered = doc.lower()
    for claim in ("p90", "percentile", "google", "validated", "proven", "accurate"):
        assert claim not in lowered


# --- routes from get_route (E-4) ------------------------------------------------------------------

def test_a_synthetic_target_gpx_round_trip_through_get_route():
    raw = eng.out_and_back_points(length=3000.0, offset=10.0, step=50.0)
    route = get_route(TargetGpxRequest("round_trip", data=eng.gpx(raw)), store=eng.Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    assert isinstance(route, AdoptedRoute) and route.trip_type == "round_trip"
    outbound_only = [Bare(lat, lon) for lat, lon in eng.line(0, 0, 3000.0, 0, step=10.0)]
    result = compute_ridden_share(route, [PACE], {PACE: outbound_only})
    assert result.ridden_share_pct == 100 and result.n_counted == result.n_samples
    apart = [Bare(lat, lon) for lat, lon in eng.line(0, 400.0, 3000.0, 400.0, step=10.0)]
    assert compute_ridden_share(route, [PACE], {PACE: apart}).ridden_share_pct == 0


def test_a_synthetic_route_snapshot_through_snapshot_mode(tmp_path):
    store = SnapshotStore(tmp_path)
    stored = eng.plan(eng.round_trip_engine(), store)  # fake engine replies, stored in tmp_path
    route = get_route(eng.engine_request("round_trip"), store=store, client=ValhallaClient(eng.refusing_transport),
                      snapshot_mode=True)
    assert route == stored and route.route_source == "routing"
    own = [Bare(p.lat, p.lon) for p in route.legs[0].points + route.legs[1].points]
    result = compute_ridden_share(route, [PACE], {PACE: own})
    assert result.ridden_share_pct == 100
    assert compute_ridden_share(route, [], {PACE: own}).ridden_share_pct is None


# --- other ----------------------------------------------------------------------------------------

def test_the_result_is_deterministic():
    route = round_trip(xs(0, 5000.5), tuple(reversed(xs(0, 5000.5))))
    tracks = {PACE: track(xs(700, 3100, step=10.0, y=12.0))}
    first = share(route, tracks)
    assert all(share(route, tracks) == first for _ in range(3))
    assert first.ridden_share_pct == expected(first.n_counted, first.n_samples)


def test_the_parameters_are_the_specs():
    assert (coverage.SAMPLE_STEP_M, coverage.NEAR_M, coverage.MIN_RUN) == (100.0, 50.0, 3)


def test_the_routes_package_exports_the_new_names_and_keeps_the_others():
    import moto_copilot.routes as routes
    for name in ("MatchParams", "align_to_route", "build_route", "common_stretch", "SegmentedLeg", "SegmentedRoute",
                 "SegmentingError", "classify_curvature", "parse_category_scheme", "segment_route",
                 "CoverageError", "RouteCoverage", "compute_ridden_share", "share_pct"):
        assert name in routes.__all__ and hasattr(routes, name)
    assert issubclass(CoverageError, ValueError)
