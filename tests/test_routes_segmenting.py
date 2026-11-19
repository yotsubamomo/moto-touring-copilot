"""SPEC-RTE RTE-1 (Issue #24): cutting an adopted route into route segments and classifying them.

All inputs are synthetic (E-3): positions are made by formula as x metres east and y metres north
of 0 deg N, 0 deg E (open ocean), so no coordinate here is a place anyone rides. Routes are either
built directly as `AdoptedRoute` values, or obtained through `routing.get_route` from synthetic
target GPX bytes and from a synthetic route snapshot stored in a pytest temporary directory and
read back in Snapshot Mode (E-4). No test opens a network connection; any socket use fails.
"""
from __future__ import annotations

import ast
import datetime as dt
import inspect
import math
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import validate_route_catalog
from moto_copilot.ingest import IngestParams, TrackPoint, curvature_deg_per_km, haversine_m
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.pace import category_scheme as pace_category_scheme
from moto_copilot.pace import classify as pace_classify
from moto_copilot.routes import (
    SegmentedLeg,
    SegmentedRoute,
    SegmentingError,
    build_route,
    classify_curvature,
    parse_category_scheme,
    segment_route,
)
from moto_copilot.routes import segmenting
from moto_copilot.routing import (
    AdoptedLeg,
    AdoptedRoute,
    SnapshotStore,
    TargetGpxRequest,
    ValhallaClient,
    get_route,
)
from moto_copilot.routing.snapshot import LEG_DIRECTIONS as ROUTING_LEG_DIRECTIONS
from moto_copilot.routing.target_gpx import cumulative_m

import test_routing_engine as eng

EARTH_RADIUS_M = 6_371_000.0
SCHEME = "curv-tercile-80-250"
RS_ID, SN_ID, RG_ID = "RS-0123456789", "SN-0123456789", "RG-abcdef0123"
SEGMENTING_PY = Path(segmenting.__file__)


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


def along_x(steps: list[float], y_m: float = 0.0, x0: float = 0.0) -> tuple[GeoPoint, ...]:
    """Points on the line y = y_m, starting at x0, separated by the given steps (metres)."""
    xs = [x0]
    for step in steps:
        xs.append(xs[-1] + step)
    return tuple(at(x, y_m) for x in xs)


def straight(length_m: float, step_m: float, y_m: float = 0.0, x0: float = 0.0) -> tuple[GeoPoint, ...]:
    n = round(length_m / step_m)
    return along_x([step_m] * n, y_m, x0)


def wavy(length_m: float, step_m: float, amplitude) -> tuple[GeoPoint, ...]:
    """y = A(x) sin(2 pi x / 120): a synthetic winding line; `amplitude` is a number or a function of x."""
    amp = amplitude if callable(amplitude) else (lambda x: amplitude)
    n = round(length_m / step_m)
    return tuple(at(i * step_m, amp(i * step_m) * math.sin(2 * math.pi * i * step_m / 120.0)) for i in range(n + 1))


def mixed_leg() -> tuple[GeoPoint, ...]:
    """1.5 km straight, 1.5 km gently winding, 1.5 km strongly winding (all three classes at 80/250)."""
    def amp(x):
        return 0.0 if x < 1500 else (1.8 if x < 3000 else 6.0)
    return wavy(4500, 15, amp)


def walk(n: int, seed: int) -> tuple[GeoPoint, ...]:
    """A deterministic winding walk: step lengths and headings from fixed formulas, not data."""
    x = y = 0.0
    heading = 0.3 * seed
    points = [at(x, y)]
    for i in range(n):
        step = 7.0 + (i * 37 + seed * 11) % 53
        heading += 0.4 * math.sin(i * 0.17 + seed) + 0.05 * math.cos(i * 0.031)
        x += step * math.cos(heading)
        y += step * math.sin(heading)
        points.append(at(x, y))
    return tuple(points)


def leg_length(points) -> float:
    return cumulative_m(list(points))[-1]


def one_way(points, *, source: str = "routing") -> AdoptedRoute:
    route_id = RS_ID if source == "routing" else RG_ID
    snapshot = SN_ID if source == "routing" else None
    return AdoptedRoute(route_id, source, "one_way", snapshot, None, None, None,
                        (AdoptedLeg("outbound", tuple(points), 0, ()),))


def round_trip(out, back, *, source: str = "routing") -> AdoptedRoute:
    route_id = RS_ID if source == "routing" else RG_ID
    snapshot = SN_ID if source == "routing" else None
    return AdoptedRoute(route_id, source, "round_trip", snapshot, None, None, None,
                        (AdoptedLeg("outbound", tuple(out), 0, ()),
                         AdoptedLeg("return", tuple(back), 0, ())))


def lengths(result: SegmentedRoute) -> list[float]:
    return [s["length_m"] for s in result.segments]


def spike(points, category_params: IngestParams = IngestParams()):
    """Spike `build_route` on the same points as TrackPoints (synthetic times; not used for cutting)."""
    t0 = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    track = [TrackPoint(p.lat, p.lon, t0 + dt.timedelta(seconds=i)) for i, p in enumerate(points)]
    _, segments, _ = build_route("R01", "Synthetic spike route", track, source_trip_id="T001",
                                 catalog_version="synthetic-v1", params=category_params)
    return segments


def assert_matches_spike(result: SegmentedRoute, leg_index: int = 0) -> None:
    """AC(1): per segment, the same length_m and end_lat / end_lon as the Spike's build_route."""
    leg = result.legs[leg_index]
    ours = result.segments[leg.first_seg_index:leg.first_seg_index + leg.n_segments]
    theirs = spike(leg.points)
    assert [(s["length_m"], s["end_lat"], s["end_lon"]) for s in ours] == \
        [(s["length_m"], s["end_lat"], s["end_lon"]) for s in theirs]


def assert_leg_structure(result: SegmentedRoute, route: AdoptedRoute) -> None:
    """seg_index runs on across legs; each leg's boundaries and segment ends come from that leg only."""
    assert [s["seg_index"] for s in result.segments] == list(range(result.n_segments))
    assert [leg.direction for leg in result.legs] == [leg.direction for leg in route.legs]
    first = 0
    for leg, adopted in zip(result.legs, route.legs):
        assert leg.first_seg_index == first and leg.n_segments >= 1
        assert leg.points == tuple(adopted.points)  # not reversed, reordered or deduplicated
        idx = leg.boundary_point_indices
        assert idx[0] == 0 and idx[-1] == len(leg.points) - 1 and list(idx) == sorted(set(idx))
        assert len(leg.boundaries_m) == len(idx) == leg.n_segments + 1
        cum = cumulative_m(list(leg.points))
        assert leg.boundaries_m == tuple(cum[i] for i in idx)          # unrounded, summed in point order
        assert leg.boundaries_m[-1] == cum[-1] == leg_length(adopted.points)  # the last boundary is the leg length
        for j in range(1, len(idx)):
            seg = result.segments[first + j - 1]
            end = leg.points[idx[j]]
            assert (seg["end_lat"], seg["end_lon"]) == (round(end.lat, 6), round(end.lon, 6))
        first += leg.n_segments
    assert first == result.n_segments


# --- AC(1) cutting -------------------------------------------------------------------------------

def test_ac1_a_segment_ends_at_the_first_point_where_the_sum_reaches_1000_m():
    # 30 m steps: 33 steps are 990 m, 34 steps are 1020 m, so the cuts are at points 34 and 68.
    result = segment_route(one_way(straight(2700, 30)), SCHEME)
    assert lengths(result) == [1020.0, 1020.0, 660.0]
    assert result.legs[0].boundary_point_indices == (0, 34, 68, 90)
    # Uneven steps: 400 + 400 + 400 first reaches 1000 at the third point; 999 + 2 at the second.
    assert lengths(segment_route(one_way(along_x([400, 400, 400, 400, 400, 400])), SCHEME)) == [1200.0, 1200.0]
    assert segment_route(one_way(along_x([999, 2, 500])), SCHEME).legs[0].boundary_point_indices == (0, 2, 3)
    assert_matches_spike(result)


@pytest.mark.parametrize("tail, expected", [(290, [1020.0, 1310.0]), (310, [1020.0, 1020.0, 310.0]),
                                            (299.9, [1020.0, 1319.9]), (300.1, [1020.0, 1020.0, 300.1])])
def test_ac1_a_remainder_under_300_m_is_merged_and_from_300_m_on_is_its_own_segment(tail, expected):
    points = straight(2040, 30) + (at(2040 + tail),)
    result = segment_route(one_way(points), SCHEME)
    assert lengths(result) == expected
    assert_matches_spike(result)


@pytest.mark.parametrize("length, step, expected", [(250, 25, [250.0]), (60, 20, [60.0]), (600, 30, [600.0]),
                                                    (990, 30, [990.0]), (1020, 30, [1020.0])])
def test_ac1_a_leg_with_one_segment_is_not_merged(length, step, expected):
    result = segment_route(one_way(straight(length, step)), SCHEME)
    assert lengths(result) == expected and result.n_segments == 1
    assert_matches_spike(result)


@pytest.mark.parametrize("points", [straight(5230, 30), wavy(4000, 10, 3.0), mixed_leg(), walk(400, 1), walk(900, 2),
                                    along_x([999.9, 0.2, 0.0, 0.0, 700, 299.95, 1000.04, 13])],
                         ids=["straight", "wavy", "mixed", "walk1", "walk2", "uneven_with_duplicates"])
def test_ac1_the_cut_matches_the_spike_build_route_segment_by_segment(points):
    result = segment_route(one_way(points), SCHEME)
    assert_matches_spike(result)
    # The Spike's IngestParams thresholds are also 80 / 250 deg/km, so the classes agree too.
    assert [s["seg_category"] for s in result.segments] == [s["seg_category"] for s in spike(points)]
    assert [s["cum_length_m"] for s in result.segments] == [s["cum_length_m"] for s in spike(points)]


def test_ac1_the_parameters_are_ingests_own():
    params = IngestParams()
    assert (params.segment_m, params.min_last_m, params.resample_m) == (1000.0, 300.0, 20.0)
    assert list(inspect.signature(segment_route).parameters) == ["route", "category_scheme"]  # nothing to override


def test_sg2_points_are_used_as_they_are_including_repeated_points():
    points = (at(0), at(0), at(500), at(500), at(1100), at(1100), at(1500))
    result = segment_route(one_way(points), SCHEME)
    assert result.legs[0].points == points
    assert result.legs[0].boundary_point_indices == (0, 4, 6)  # 1100 m first reached at the first point there
    assert lengths(result) == [1100.0, 400.0]


def test_ac1_exactly_1000_m_ends_a_segment_and_a_remainder_of_exactly_300_m_stands_alone(monkeypatch):
    """The `>=` of SG-3 at the exact values: haversine is replaced, for this module only, by a version
    rounded to 1e-6 m, so 25 m and 30 m steps on the equator add up exactly (no float drift)."""
    monkeypatch.setattr(segmenting, "haversine_m", lambda *a: round(haversine_m(*a), 6))
    exact = segment_route(one_way(straight(2300, 25)), SCHEME)        # 40 steps of 25 m = 1000 m
    assert exact.legs[0].boundary_point_indices == (0, 40, 80, 92)
    assert lengths(exact) == [1000.0, 1000.0, 300.0]                   # 12 x 25 m = 300 m: its own segment
    merged = segment_route(one_way(straight(2275, 25)), SCHEME)       # 11 x 25 m = 275 m: merged
    assert lengths(merged) == [1000.0, 1275.0]
    assert segment_route(one_way(straight(300, 25)), SCHEME).n_segments == 1


# --- AC(2) round trip ----------------------------------------------------------------------------

def test_ac2_a_round_trip_is_cut_per_leg_and_no_segment_crosses_the_turnaround():
    out = straight(1500, 30)
    back = straight(1500, 30, x0=0.0)[::-1]  # the way back, starting at the turnaround point
    route = round_trip(out, back)
    result = segment_route(route, SCHEME)
    # Cut together, the second segment would run 480 m out and 540 m back; cut per leg it stops at the turnaround.
    assert lengths(result) == [1020.0, 480.0, 1020.0, 480.0]
    assert [s["seg_index"] for s in result.segments] == [0, 1, 2, 3]
    n_out = result.legs[0].n_segments
    assert n_out == 2 and result.legs[1].first_seg_index == 2
    turnaround = out[-1]
    assert (result.segments[n_out - 1]["end_lat"], result.segments[n_out - 1]["end_lon"]) == \
        (round(turnaround.lat, 6), round(turnaround.lon, 6))
    assert result.legs[0].boundaries_m[-1] == leg_length(out)
    assert_leg_structure(result, route)
    assert_matches_spike(result, 0)
    assert_matches_spike(result, 1)


def test_ac2_a_synthetic_target_gpx_round_trip_through_get_route():
    data = eng.gpx(eng.out_and_back_points(length=3500.0, offset=10.0, step=50.0))
    route = get_route(TargetGpxRequest("round_trip", data=data), store=eng.Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    assert isinstance(route, AdoptedRoute) and route.route_source == "target_gpx"
    assert route.legs[0].points[-1] == route.legs[1].points[0]  # the two legs share the turnaround point
    result = segment_route(route, SCHEME)
    assert_leg_structure(result, route)
    n_out = result.legs[0].n_segments
    assert n_out >= 2 and result.legs[1].n_segments >= 2
    assert [s["seg_index"] for s in result.segments[:n_out]] == list(range(n_out))
    assert result.legs[0].boundaries_m[-1] == leg_length(route.legs[0].points)
    assert_matches_spike(result, 0)
    assert_matches_spike(result, 1)


def test_ac2_a_synthetic_target_gpx_one_way_through_get_route():
    data = eng.gpx(eng.out_and_back_points(length=3500.0, offset=10.0, step=50.0))
    route = get_route(TargetGpxRequest("one_way", data=data), store=eng.Untouchable(),
                      client=ValhallaClient(eng.refusing_transport))
    result = segment_route(route, SCHEME)
    assert_leg_structure(result, route)
    assert_matches_spike(result)


def test_ac2_a_synthetic_route_snapshot_round_trip_through_snapshot_mode(tmp_path):
    store = SnapshotStore(tmp_path)
    stored = eng.plan(eng.round_trip_engine(), store)  # fake engine replies, stored in tmp_path
    assert isinstance(stored, AdoptedRoute)
    route = get_route(eng.engine_request("round_trip"), store=store, client=ValhallaClient(eng.refusing_transport),
                      snapshot_mode=True)
    assert route == stored and route.route_source == "routing" and route.trip_type == "round_trip"
    result = segment_route(route, SCHEME)
    assert_leg_structure(result, route)
    assert result.legs[0].n_segments >= 2 and result.legs[1].n_segments >= 2
    assert result.legs[1].first_seg_index == result.legs[0].n_segments
    assert result.legs[0].boundaries_m[-1] == leg_length(route.legs[0].points)
    assert_matches_spike(result, 0)
    assert_matches_spike(result, 1)
    assert sorted(p.name for p in tmp_path.iterdir()) == [f"{route.snapshot_id}.json"]  # nothing else written


# --- AC(3) classification ------------------------------------------------------------------------

@pytest.mark.parametrize("scheme", [SCHEME, "curv-tercile-0-0", "curv-tercile-0-250", "curv-tercile-150-150",
                                    "curv-tercile-120-400", "curv-tercile-100000-100000"])
@pytest.mark.parametrize("points", [mixed_leg(), walk(700, 3), wavy(3000, 15, lambda x: x / 500.0)],
                         ids=["mixed", "walk", "growing"])
def test_ac3_every_class_equals_pace_classify_of_the_segment_curvature(scheme, points):
    c1, c2 = parse_category_scheme(scheme)
    result = segment_route(one_way(points), scheme)
    leg = result.legs[0]
    assert len(result.curvatures) == result.n_segments
    for k, seg in enumerate(result.segments):
        i0, i1 = leg.boundary_point_indices[k], leg.boundary_point_indices[k + 1]
        piece = list(leg.points[i0:i1 + 1])
        length = sum(haversine_m(a.lat, a.lon, b.lat, b.lon) for a, b in zip(piece, piece[1:]))
        assert result.curvatures[k] == curvature_deg_per_km(piece, length, IngestParams().resample_m)
        assert seg["seg_category"] == pace_classify(result.curvatures[k], c1, c2)


def test_ac3_the_mixed_leg_has_all_three_classes():
    result = segment_route(one_way(mixed_leg()), SCHEME)
    assert {s["seg_category"] for s in result.segments} == {"C1", "C2", "C3"}


def test_ac3_a_curvature_equal_to_c1_is_c2_and_equal_to_c2_is_c3():
    assert classify_curvature(80, 80, 250) == "C2"
    assert classify_curvature(80.0, 80, 250) == "C2"
    assert classify_curvature(250, 80, 250) == "C3"
    assert classify_curvature(math.nextafter(80, 0), 80, 250) == "C1"
    assert classify_curvature(math.nextafter(250, 0), 80, 250) == "C2"
    # Through the whole cut: a straight line has curvature exactly 0.
    flat = one_way(straight(2490, 30))
    assert set(segment_route(flat, "curv-tercile-0-250").curvatures) == {0.0}
    assert {s["seg_category"] for s in segment_route(flat, "curv-tercile-0-250").segments} == {"C2"}
    assert {s["seg_category"] for s in segment_route(flat, "curv-tercile-0-0").segments} == {"C3"}
    assert {s["seg_category"] for s in segment_route(flat, "curv-tercile-1-1").segments} == {"C1"}


def test_ac3_classify_curvature_agrees_with_pace_classify_on_a_grid():
    for c1, c2 in [(0, 0), (80, 250), (100, 100), (0, 7), (3, 1_000_000)]:
        for curvature in [0.0, 0.5, 6.999, 7, 79.99, 80, 80.01, 99, 100, 100.0001, 249.9, 250, 251, 1e6, 1e9]:
            assert classify_curvature(curvature, c1, c2) == pace_classify(curvature, c1, c2)


@pytest.mark.parametrize("curvature, reason", [(None, segmenting.UNCLASSIFIABLE_SEGMENT),
                                               (math.nan, segmenting.INVALID_CURVATURE),
                                               (math.inf, segmenting.INVALID_CURVATURE),
                                               ("80", segmenting.INVALID_CURVATURE),
                                               (True, segmenting.INVALID_CURVATURE)])
def test_sg4_no_default_class_for_a_missing_or_broken_curvature(curvature, reason):
    with pytest.raises(SegmentingError) as caught:
        classify_curvature(curvature, 80, 250)
    assert caught.value.reason == reason


@pytest.mark.parametrize("c1, c2", [(250, 80), (math.nan, 250), (80, math.inf), (None, 250), (True, 250), ("80", 250)])
def test_sg4_broken_thresholds_are_an_error(c1, c2):
    with pytest.raises(SegmentingError) as caught:
        classify_curvature(100.0, c1, c2)
    assert caught.value.reason == segmenting.INVALID_THRESHOLDS


# --- AC(4) category_scheme -----------------------------------------------------------------------

@pytest.mark.parametrize("scheme, expected", [("curv-tercile-80-250", (80, 250)), ("curv-tercile-0-0", (0, 0)),
                                              ("curv-tercile-0-7", (0, 7)), ("curv-tercile-80-80", (80, 80)),
                                              ("curv-tercile-1234567-98765432", (1234567, 98765432))])
def test_ac4_a_well_formed_scheme_gives_its_thresholds(scheme, expected):
    assert parse_category_scheme(scheme) == expected
    assert segment_route(one_way(straight(1500, 30)), scheme).thresholds == expected
    assert segment_route(one_way(straight(1500, 30)), scheme).category_scheme == scheme


def test_ac4_the_pace_tables_own_scheme_strings_are_accepted():
    for c1, c2 in [(80, 250), (0, 0), (17, 9000)]:
        assert parse_category_scheme(pace_category_scheme(c1, c2)) == (c1, c2)


BAD_SCHEMES = [
    "curv-spike0-80-250",          # the Spike scheme of IngestParams
    IngestParams().category_scheme,
    "curv-tercile-080-250",        # leading zero
    "curv-tercile-80-0250",
    "curv-tercile-00-250",
    "curv-tercile-250-80",         # c1 > c2
    "curv-tercile-80",             # one value
    "curv-tercile-80-250-300",
    "curv-tercile-８０-２５０",     # full-width digits
    "curv-tercile-٨٠-250",         # Arabic-Indic digits
    "curv-tercile-8０-250",         # an ASCII first digit followed by a full-width one (int() would accept it)
    "curv-tercile-80-2٥0",         # an Arabic-Indic digit inside the second value
    "curv-tercile-80-250\n",       # trailing newline
    "curv-tercile-80-250\r\n",
    "curv-tercile-80-250 ",
    " curv-tercile-80-250",
    "curv-tercile-80.0-250",
    "curv-tercile-+80-250",
    "curv-tercile--80-250",
    "curv-tercile-80_0-250",
    "CURV-TERCILE-80-250",
    "curv-tercile-80-250\x00",
    "",
]


@pytest.mark.parametrize("scheme", BAD_SCHEMES)
def test_ac4_a_malformed_scheme_is_an_error_and_nothing_is_returned(scheme):
    with pytest.raises(SegmentingError) as caught:
        parse_category_scheme(scheme)
    assert caught.value.reason == segmenting.INVALID_CATEGORY_SCHEME
    with pytest.raises(SegmentingError):
        segment_route(one_way(straight(1500, 30)), scheme)


class LooksLikeAScheme:
    def __str__(self):
        return "curv-tercile-80-250"


@pytest.mark.parametrize("scheme", [None, 80, 80.25, b"curv-tercile-80-250", ("80", "250"), ["curv-tercile-80-250"],
                                    LooksLikeAScheme()])
def test_ac4_a_scheme_that_is_not_a_string_is_an_error(scheme):
    with pytest.raises(SegmentingError) as caught:
        parse_category_scheme(scheme)
    assert caught.value.reason == segmenting.INVALID_CATEGORY_SCHEME
    with pytest.raises(SegmentingError):
        segment_route(one_way(straight(1500, 30)), scheme)


# --- AC(5) errors without partial results --------------------------------------------------------

def replace_leg(route: AdoptedRoute, index: int, points) -> AdoptedRoute:
    legs = list(route.legs)
    legs[index] = AdoptedLeg(legs[index].direction, tuple(points), legs[index].distance_m, ())
    return AdoptedRoute(route.route_id, route.route_source, route.trip_type, route.snapshot_id, route.target_gpx_ref,
                        route.turnaround_m, route.turnaround_source, tuple(legs))


def with_fields(route: AdoptedRoute, **changes) -> AdoptedRoute:
    fields = {name: getattr(route, name) for name in AdoptedRoute.__dataclass_fields__}
    fields.update(changes)
    return AdoptedRoute(**fields)


GOOD_ONE_WAY = one_way(straight(2490, 30))  # 1020 + 1020 + 450 m
GOOD_ROUND_TRIP = round_trip(straight(2490, 30), straight(2490, 30)[::-1])

ERROR_CASES = {
    # curvature None: a 30 m leg has only two 20 m samples (0 and 20 m)
    "short_leg_curvature_none": (one_way((at(0), at(30))), segmenting.UNCLASSIFIABLE_SEGMENT),
    "short_return_leg_curvature_none": (replace_leg(GOOD_ROUND_TRIP, 1, (at(0, 5), at(10, 5), at(30, 5))),
                                        segmenting.UNCLASSIFIABLE_SEGMENT),
    "one_point_leg": (one_way((at(0),)), segmenting.INVALID_LEG),
    "empty_leg": (replace_leg(GOOD_ONE_WAY, 0, ()), segmenting.INVALID_LEG),
    "one_point_return_leg": (replace_leg(GOOD_ROUND_TRIP, 1, (at(0),)), segmenting.INVALID_LEG),
    "zero_length_leg": (one_way((at(100), at(100))), segmenting.ZERO_LENGTH_LEG),
    "zero_length_leg_many_points": (one_way((at(100),) * 6), segmenting.ZERO_LENGTH_LEG),
    "zero_length_return_leg": (replace_leg(GOOD_ROUND_TRIP, 1, (at(0), at(0), at(0))), segmenting.ZERO_LENGTH_LEG),
    "lat_nan": (one_way((at(0), GeoPoint(math.nan, 0.001), at(1500))), segmenting.INVALID_POINT),
    "lon_inf": (one_way((at(0), GeoPoint(0.0, math.inf), at(1500))), segmenting.INVALID_POINT),
    "lon_minus_inf": (one_way((at(0), GeoPoint(0.0, -math.inf), at(1500))), segmenting.INVALID_POINT),
    "lat_out_of_range": (one_way((at(0), GeoPoint(90.000001, 0.0), at(1500))), segmenting.INVALID_POINT),
    "lat_out_of_range_negative": (one_way((GeoPoint(-91.0, 0.0), at(1500))), segmenting.INVALID_POINT),
    "lon_out_of_range": (one_way((at(0), GeoPoint(0.0, 180.5), at(1500))), segmenting.INVALID_POINT),
    "lat_is_a_string": (one_way((at(0), GeoPoint("0.0", 0.001), at(1500))), segmenting.INVALID_POINT),
    "lat_is_a_bool": (one_way((at(0), GeoPoint(True, 0.001), at(1500))), segmenting.INVALID_POINT),
    "point_is_a_tuple": (replace_leg(GOOD_ONE_WAY, 0, ((0.0, 0.0), (0.0, 0.01))), segmenting.INVALID_POINT),
    "bad_point_in_return_leg": (replace_leg(GOOD_ROUND_TRIP, 1, (at(2490), GeoPoint(0.0, math.nan), at(0))),
                                segmenting.INVALID_POINT),
    "route_source_trip": (with_fields(GOOD_ONE_WAY, route_id="R01", route_source="trip", snapshot_id=None),
                          segmenting.UNSUPPORTED_ROUTE_SOURCE),
    "route_source_trip_rs_id": (with_fields(GOOD_ONE_WAY, route_source="trip"), segmenting.UNSUPPORTED_ROUTE_SOURCE),
    "route_source_unknown": (with_fields(GOOD_ONE_WAY, route_source="engine"), segmenting.UNSUPPORTED_ROUTE_SOURCE),
    "route_source_none": (with_fields(GOOD_ONE_WAY, route_source=None), segmenting.UNSUPPORTED_ROUTE_SOURCE),
    "one_way_with_two_legs": (with_fields(GOOD_ROUND_TRIP, trip_type="one_way"), segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "round_trip_with_one_leg": (with_fields(GOOD_ONE_WAY, trip_type="round_trip"), segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "round_trip_legs_swapped": (with_fields(GOOD_ROUND_TRIP, legs=GOOD_ROUND_TRIP.legs[::-1]),
                                segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "round_trip_two_outbound": (with_fields(GOOD_ROUND_TRIP, legs=(GOOD_ROUND_TRIP.legs[0],) * 2),
                                segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "one_way_return_leg": (with_fields(GOOD_ONE_WAY, legs=(AdoptedLeg("return", GOOD_ONE_WAY.legs[0].points, 0, ()),)),
                           segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "one_way_no_legs": (with_fields(GOOD_ONE_WAY, legs=()), segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "leg_is_not_an_adopted_leg": (with_fields(GOOD_ONE_WAY, legs=({"direction": "outbound"},)),
                                  segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "unknown_trip_type": (with_fields(GOOD_ONE_WAY, trip_type="loop"), segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE),
    "bad_route_id": (with_fields(GOOD_ONE_WAY, route_id="RS-XYZ"), segmenting.INVALID_ROUTE),
    "route_id_with_newline": (with_fields(GOOD_ONE_WAY, route_id=RS_ID + "\n"), segmenting.INVALID_ROUTE),
    "route_id_not_a_string": (with_fields(GOOD_ONE_WAY, route_id=None), segmenting.INVALID_ROUTE),
}


@pytest.mark.parametrize("name", sorted(ERROR_CASES))
def test_ac5_broken_input_is_an_error_with_no_partial_result(name):
    route, reason = ERROR_CASES[name]
    with pytest.raises(SegmentingError) as caught:
        segment_route(route, SCHEME)
    assert caught.value.reason == reason
    assert caught.value.__cause__ is None


@pytest.mark.parametrize("not_a_route", [None, {"route_id": RS_ID}, eng.out_and_back_points()])
def test_ac5_something_that_is_not_an_adopted_route_is_an_error(not_a_route):
    with pytest.raises(SegmentingError) as caught:
        segment_route(not_a_route, SCHEME)
    assert caught.value.reason == segmenting.INVALID_ROUTE


def test_ac5_a_route_failure_from_get_route_is_an_error():
    failure = get_route(TargetGpxRequest("round_trip", data=eng.gpx(eng.line(0, 0, 3000, 0, step=50))),
                        store=eng.Untouchable(), client=ValhallaClient(eng.refusing_transport))
    assert not isinstance(failure, AdoptedRoute)
    with pytest.raises(SegmentingError):
        segment_route(failure, SCHEME)


def test_the_good_routes_used_for_the_error_cases_are_valid():
    assert lengths(segment_route(GOOD_ONE_WAY, SCHEME)) == [1020.0, 1020.0, 450.0]
    assert lengths(segment_route(GOOD_ROUND_TRIP, SCHEME)) == [1020.0, 1020.0, 450.0] * 2
    assert segment_route(with_fields(GOOD_ONE_WAY, route_source="target_gpx", route_id=RG_ID, snapshot_id=None),
                         SCHEME).n_segments == 3


def test_sg1_the_leg_layout_is_the_same_as_routing():
    assert segmenting.LEG_DIRECTIONS == ROUTING_LEG_DIRECTIONS
    assert set(segmenting.SUPPORTED_ROUTE_SOURCES) == {"routing", "target_gpx"}


# --- AC(6) rounding ------------------------------------------------------------------------------

@pytest.mark.parametrize("points", [walk(500, 4), along_x([333.33333, 333.33333, 333.33333, 333.4, 412.123456, 0.01])],
                         ids=["walk", "fractional"])
def test_ac6_rounding_follows_sg6(points):
    route = one_way(points)
    result = segment_route(route, SCHEME)
    leg = result.legs[0]
    running = 0.0
    for k, seg in enumerate(result.segments):
        i0, i1 = leg.boundary_point_indices[k], leg.boundary_point_indices[k + 1]
        piece = points[i0:i1 + 1]
        raw = sum(haversine_m(a.lat, a.lon, b.lat, b.lon) for a, b in zip(piece, piece[1:]))
        assert seg["length_m"] == round(raw, 1) and seg["length_m"] > 0
        running += seg["length_m"]
        assert seg["cum_length_m"] == round(running, 1)
        assert seg["end_lat"] == round(points[i1].lat, 6) and seg["end_lon"] == round(points[i1].lon, 6)
        assert set(seg) == {"route_id", "seg_index", "length_m", "cum_length_m", "seg_category", "end_lat", "end_lon"}
        assert seg["route_id"] == route.route_id
    assert result.total_length_m == result.segments[-1]["cum_length_m"]
    # The boundaries keep the unrounded sums.
    assert any(b != round(b, 1) for b in leg.boundaries_m[1:])
    assert leg.boundaries_m == tuple(cumulative_m(list(points))[i] for i in leg.boundary_point_indices)


def test_ac6_the_records_are_valid_contract_2_segments():
    """Sanity check with a test-only route record (the real one is RTE-2's): no contract violation."""
    for route in (one_way(mixed_leg()), GOOD_ROUND_TRIP):
        result = segment_route(route, SCHEME)
        n = result.n_segments
        routes = [{"route_id": route.route_id, "name": "Synthetic test route", "n_segments": n,
                   "total_length_m": result.total_length_m, "source_trip_id": None, "route_source": route.route_source,
                   "snapshot_id": route.snapshot_id, "trip_type": route.trip_type,
                   "category_scheme": result.category_scheme, "catalog_version": "synthetic-v1"}]
        kinds = [("start", 0)] + ([("turnaround", result.legs[0].n_segments)] if route.trip_type == "round_trip" else []) \
            + [("end", n)]
        checkpoints = [{"checkpoint_id": f"{route.route_id}-CP{i:02d}", "route_id": route.route_id, "kind": kind,
                        "after_seg_count": after, "name": None, "station_ref": None}
                       for i, (kind, after) in enumerate(kinds, start=1)]
        assert validate_route_catalog(routes, list(result.segments), checkpoints) == []


def test_the_result_is_deterministic_and_typed():
    route = one_way(walk(600, 5))
    first, second = segment_route(route, SCHEME), segment_route(route, SCHEME)
    assert first == second
    assert isinstance(first, SegmentedRoute) and all(isinstance(leg, SegmentedLeg) for leg in first.legs)
    assert first.route_id == route.route_id and first.thresholds == (80, 250)


# --- AC(7) error messages carry no coordinate ----------------------------------------------------

def coordinate_strings(value: float) -> set[str]:
    return {repr(value), str(value), f"{value:.6f}", f"{value:.5f}", f"{value:.4f}", f"{value:.3f}"}


@pytest.mark.parametrize("route", [
    one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0123456, 0.0236567))),                    # curvature None
    one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(123.456789, 0.0345678))),                   # out of range
    one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0123456, 0.0234567))),                    # zero length
    one_way((GeoPoint(0.0123456, 0.0234567),)),                                                    # one point
    with_fields(one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0223456, 0.0234567))), route_source="trip"),
    with_fields(one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0223456, 0.0234567))), trip_type="round_trip"),
    replace_leg(GOOD_ROUND_TRIP, 1, (GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0123456, math.nan))),
    one_way((GeoPoint(0.0123456, 0.0234567), GeoPoint(0.0123456, 0.0234568))),                    # 0.01 m
], ids=["curvature_none", "out_of_range", "zero_length", "one_point", "trip_source", "legs", "nan_in_return",
        "segment_rounds_to_zero"])
def test_ac7_error_messages_do_not_contain_coordinates(route, request):
    expected = {"curvature_none": segmenting.UNCLASSIFIABLE_SEGMENT, "out_of_range": segmenting.INVALID_POINT,
                "zero_length": segmenting.ZERO_LENGTH_LEG, "one_point": segmenting.INVALID_LEG,
                "trip_source": segmenting.UNSUPPORTED_ROUTE_SOURCE, "legs": segmenting.LEGS_DO_NOT_MATCH_TRIP_TYPE,
                "nan_in_return": segmenting.INVALID_POINT, "segment_rounds_to_zero": segmenting.ZERO_LENGTH_SEGMENT}
    with pytest.raises(SegmentingError) as caught:
        segment_route(route, SCHEME)
    assert caught.value.reason == expected[request.node.callspec.id]
    message = str(caught.value)
    for leg in route.legs:
        for p in leg.points:
            for value in (p.lat, p.lon):
                if isinstance(value, float) and math.isfinite(value) and value != 0.0:
                    for text in coordinate_strings(value):
                        assert text not in message
    for text in ("0.0123", "0.0234", "0.0345", "123.45", "nan"):
        assert text not in message
    assert caught.value.__cause__ is None and caught.value.__context__ is None


# --- AC(8) no pace, experiments or HTTP; no file, no log ------------------------------------------

def _imported_modules(tree: ast.AST) -> set[str]:
    """Absolute names of every import in segmenting.py (relative ones resolved against its package)."""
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


def test_ac8_segmenting_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging():
    text = SEGMENTING_PY.read_text(encoding="utf-8")
    tree = ast.parse(text)
    modules = _imported_modules(tree)
    assert "moto_copilot.ingest" in modules and "moto_copilot.routing" in modules  # the resolver works
    banned_roots = {"experiments", "http", "urllib", "urllib3", "requests", "httpx", "aiohttp", "socket", "ssl",
                    "logging", "subprocess", "os", "pathlib", "io", "shutil", "tempfile", "importlib"}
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
                                         "error", "exception", "critical", "log"}, func.attr
        if isinstance(node, ast.Name):
            assert node.id not in {"logging", "open", "print"}, node.id
    assert "logging" not in text and "environ" not in text and "getenv" not in text


def test_ac8_importing_segmenting_loads_neither_pace_nor_a_network_module():
    code = ("import sys, moto_copilot.routes.segmenting\n"
            "bad = [m for m in ('moto_copilot.pace', 'moto_copilot.routing.http_transport', 'http.client',"
            " 'urllib.request', 'requests', 'logging') if m in sys.modules]\n"
            "print(','.join(bad))\n")
    src = str(Path(__file__).resolve().parents[1] / "src")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60,
                          env={"PYTHONPATH": src, "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == ""


def test_the_routes_package_keeps_the_spike_names_and_exports_the_new_ones():
    import moto_copilot.routes as routes
    for name in ("MatchParams", "align_to_route", "build_route", "common_stretch", "SegmentedLeg", "SegmentedRoute",
                 "SegmentingError", "classify_curvature", "parse_category_scheme", "segment_route"):
        assert name in routes.__all__ and hasattr(routes, name)
    assert issubclass(SegmentingError, ValueError)
