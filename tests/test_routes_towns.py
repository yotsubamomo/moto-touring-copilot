"""SPEC-WX WX-1 (Issue #64): route segments to townships (`routes/towns.py`).

All inputs are synthetic (SPEC-WX 6.0): the township polygons are hand-written or made by formula,
with invented codes (`999xxxxx`) and names (`測試...`); positions are x metres east and y metres north
of 0 deg N, 0 deg E (open ocean), or of another invented point next to it; none is taken from a real
boundary file or from any ride. No test opens a network connection; any socket use fails.
"""
from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import io
import json
import math
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from moto_copilot.ingest import haversine_m
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.routes import SegmentedLeg, SegmentedRoute, segment_route
from moto_copilot.routes import towns as T
from moto_copilot.routes.towns import (
    DENSIFY_M,
    NEAREST_M,
    ON_EDGE_M,
    SegmentArea,
    SegmentTowns,
    TownAreas,
    TownsError,
    load_town_areas,
    locate,
    map_segments,
    matches,
    segment_towns_from_document,
    segment_towns_from_json,
    segment_towns_to_document,
    segment_towns_to_json,
)
from moto_copilot.routing import AdoptedLeg, AdoptedRoute

R = 6_371_000.0
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
TOWNS_PY = Path(T.__file__)
FIXTURES = Path(__file__).parent / "fixtures" / "routes_towns"
GALLERY = FIXTURES / "town-areas-synthetic-gallery.json"
RS_ID, SN_ID = "RS-0123456789", "SN-0123456789"
SCHEME = "curv-tercile-80-250"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Any socket use in this module fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- synthetic geometry ---------------------------------------------------------------------------

def lon_of(x_m: float, lon0: float = 0.0) -> float:
    return lon0 + math.degrees(x_m / R)


def lat_of(y_m: float, lat0: float = 0.0) -> float:
    return lat0 + math.degrees(y_m / R)


def at(x_m: float, y_m: float = 0.0, lat0: float = 0.0, lon0: float = 0.0) -> GeoPoint:
    """x metres east and y metres north of (lat0, lon0)."""
    return GeoPoint(lat_of(y_m, lat0), lon_of(x_m, lon0))


def rect(x0, y0, x1, y1, lat0=0.0, lon0=0.0) -> list:
    """A closed ring [[lon, lat], ...] of the rectangle [x0, x1] x [y0, y1] (metres)."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    return [[lon_of(x, lon0), lat_of(y, lat0)] for x, y in corners]


def mirror_rect(x0, y0, x1, y1) -> list:
    """The ring of `rect(x0, y0, x1, y1)` mirrored at x = 0 (each point's longitude negated)."""
    return [[-lon, lat] for lon, lat in rect(x0, y0, x1, y1)]


def town(code: str, *polygons, county: str | None = None, name: str | None = None) -> dict:
    return {"town_code": code, "town_name": name or f"測試鄉{code[-3:]}", "county_code": county or code[:5],
            "county_name": f"測試縣{(county or code[:5])[-2:]}", "polygons": [list(p) for p in polygons]}


SOURCE = {"dataset": "SYNTHETIC test areas", "resource_url": "synthetic://test", "raw_sha256": "a" * 64,
          "retrieved": "2031-01-01", "license": "SYNTHETIC", "layer": "SYNTHETIC_LAYER", "ignored_layers": []}


def doc(*towns_) -> dict:
    return {"format": "moto-town-areas/1", "source": copy.deepcopy(SOURCE),
            "towns": sorted((copy.deepcopy(t) for t in towns_), key=lambda t: t["town_code"])}


def encode(document) -> bytes:
    return json.dumps(document, ensure_ascii=False).encode("utf-8")


def areas_of(*towns_) -> TownAreas:
    return load_town_areas(encode(doc(*towns_)))


def gallery() -> TownAreas:
    return load_town_areas(GALLERY.read_bytes())


def records_for(route_id, legs):
    """Contract 2 segment records for legs given as (points, boundary_point_indices)."""
    records, running = [], 0.0
    for points, bounds in legs:
        for b, c in zip(bounds, bounds[1:]):
            length = sum(haversine_m(p.lat, p.lon, q.lat, q.lon) for p, q in zip(points[b:c], points[b + 1:c + 1]))
            running += round(length, 1)
            records.append({"route_id": route_id, "seg_index": len(records), "length_m": round(length, 1),
                            "cum_length_m": round(running, 1), "seg_category": "C1",
                            "end_lat": round(points[c].lat, 6), "end_lon": round(points[c].lon, 6)})
    return records


def make_route(*legs, route_id: str = RS_ID) -> SegmentedRoute:
    """A SegmentedRoute built by hand: each leg is (points, boundary_point_indices)."""
    records = records_for(route_id, legs)
    out, first = [], 0
    directions = ("outbound", "return")
    for i, (points, bounds) in enumerate(legs):
        boundaries = [0.0]
        for b, c in zip(bounds, bounds[1:]):
            boundaries.append(boundaries[-1] + sum(haversine_m(p.lat, p.lon, q.lat, q.lon)
                                                   for p, q in zip(points[b:c], points[b + 1:c + 1])))
        out.append(SegmentedLeg(directions[i], first, len(bounds) - 1, tuple(boundaries), tuple(bounds),
                                tuple(points)))
        first += len(bounds) - 1
    return SegmentedRoute(route_id, SCHEME, (80, 250), tuple(records), tuple(0.0 for _ in records), tuple(out))


def line(x0: float, x1: float, step: float, y: float = 0.0, **kw) -> tuple[GeoPoint, ...]:
    n = round((x1 - x0) / step)
    return tuple(at(x0 + i * step, y, **kw) for i in range(n + 1))


def route_doc(route) -> tuple[dict, list[dict]]:
    """The contract 2 route record and segment records of a SegmentedRoute."""
    return ({"route_id": route.route_id, "n_segments": route.n_segments}, [dict(s) for s in route.segments])


# =================================================================== AC(1): shapes

# (case, lon, lat, expected) in the hand-written gallery (degrees; 0.001 deg is about 111 m).
GALLERY_CASES = [
    ("square inside", 0.005, 0.005, ("99901001",)),
    ("square outside (far)", 0.005, 0.015, ()),
    ("square on edge", 0.01, 0.005, ("99901001",)),
    ("square on corner", 0.0, 0.0, ("99901001",)),
    ("concave inside the left arm", 0.025, 0.02, ("99901002",)),
    ("concave inside the right arm", 0.045, 0.025, ("99901002",)),
    ("concave outside in the notch", 0.035, 0.025, ()),
    ("concave on the notch wall", 0.03, 0.02, ("99901002",)),
    ("concave on the notch bottom", 0.035, 0.01, ("99901002",)),
    ("ring town inside (between the rings)", 0.065, 0.015, ("99902001",)),
    ("ring town outside", 0.095, 0.015, ()),
    ("ring town on the outer edge", 0.09, 0.015, ("99902001",)),
    ("in the inner ring: the enclave only", 0.075, 0.015, ("99902002",)),
    ("on the inner ring: both", 0.07, 0.015, ("99902001", "99902002")),
    ("multi-polygon in the main polygon", 0.11, 0.01, ("99903001",)),
    ("multi-polygon in the island", 0.145, 0.005, ("99903001",)),
    ("multi-polygon on the island's edge", 0.15, 0.005, ("99903001",)),
    ("multi-polygon outside between the two", 0.13, 0.005, ()),
]


@pytest.mark.parametrize("case, lon, lat, expected", GALLERY_CASES, ids=[c[0] for c in GALLERY_CASES])
def test_ac1_the_hand_written_gallery(case, lon, lat, expected):
    assert locate(gallery(), lat, lon) == expected


def test_ac1_the_gallery_is_read_as_written():
    areas = gallery()
    assert [t.town_code for t in areas.towns] == ["99901001", "99901002", "99902001", "99902002", "99903001"]
    assert [len(t.polygons) for t in areas.towns] == [1, 1, 1, 1, 2]
    assert [len(p) for t in areas.towns for p in t.polygons] == [1, 1, 2, 1, 1, 1]  # rings per polygon
    assert areas.version == hashlib.sha256(GALLERY.read_bytes()).hexdigest()
    assert areas.source["ignored_layers"] == () and areas.source["layer"] == "SYNTHETIC_LAYER_0000001"
    assert areas.county_of("99902002") == "99902"


def test_ac1_without_the_enclave_the_inner_ring_is_outside_the_ring_town():
    """Even-odd with the inner ring: the hole's centre (556 m from the inner ring) belongs to no one."""
    document = json.loads(GALLERY.read_bytes())
    document["towns"] = [t for t in document["towns"] if t["town_code"] != "99902002"]
    areas = load_town_areas(encode(document))
    assert locate(areas, 0.015, 0.075) == ()
    assert locate(areas, 0.015, 0.0705) == ("99902001",)    # 56 m from the inner ring: nearest township
    assert locate(areas, 0.015, 0.07) == ("99902001",)      # on the inner ring


def test_ac1_concave_notch_filled_by_another_township():
    document = json.loads(GALLERY.read_bytes())
    document["towns"].insert(2, town("99901003", [[[0.03, 0.01], [0.04, 0.01], [0.04, 0.03], [0.03, 0.03],
                                                    [0.03, 0.01]]]))
    areas = load_town_areas(encode(document))
    assert locate(areas, 0.025, 0.035) == ("99901003",)
    assert locate(areas, 0.02, 0.03) == ("99901002", "99901003")     # on the shared wall


def test_ac1_rings_are_counted_per_polygon_even_odd():
    """A town with two separate polygons, one of them with a hole: inside, in the hole, outside."""
    outer = rect(0, 0, 3000, 3000)
    hole = rect(1000, 1000, 2000, 2000)
    island = rect(5000, 0, 6000, 1000)
    areas = areas_of(town("99909001", [outer, hole], [island]))
    assert locate(areas, lat_of(500), lon_of(500)) == ("99909001",)
    assert locate(areas, lat_of(1500), lon_of(1500)) == ()          # in the hole, 500 m from its edge
    assert locate(areas, lat_of(500), lon_of(5500)) == ("99909001",)
    assert locate(areas, lat_of(500), lon_of(4000)) == ()


# =================================================================== AC(2): edges, 200 m, ties

A_SQUARE = rect(0, 0, 1000, 1000)
B_SQUARE = rect(-1000, 0, 0, 1000)


def two_towns():
    return areas_of(town("99909001", [A_SQUARE]), town("99909002", [B_SQUARE]))


@pytest.mark.parametrize("x, expected", [
    (0.0, ("99909001", "99909002")),     # on the shared boundary
    (0.5, ("99909001", "99909002")),     # inside A, 0.5 m from B
    (-0.5, ("99909001", "99909002")),    # inside B, 0.5 m from A
    (0.99, ("99909001", "99909002")),
    (1.5, ("99909001",)),                # 1.5 m from B: A only
    (-1.5, ("99909002",)),
    (500.0, ("99909001",)),
])
def test_ac2_a_point_on_or_within_1_m_of_a_shared_boundary_belongs_to_both(x, expected):
    assert locate(two_towns(), lat_of(500), lon_of(x)) == expected


@pytest.mark.parametrize("x, y, expected", [
    (-199.0, 500.0, ("99909001",)),
    (-201.0, 500.0, ()),
    (1199.0, 500.0, ("99909001",)),
    (1201.0, 500.0, ()),
    (500.0, 1199.0, ("99909001",)),
    (500.0, 1201.0, ()),
    (500.0, -199.0, ("99909001",)),
    (500.0, -201.0, ()),
    (-140.0, -140.0, ("99909001",)),     # 198 m from the corner
    (-142.0, -142.0, ()),                # 200.8 m from the corner
])
def test_ac2_199_m_outside_is_the_nearest_township_and_201_m_is_unmapped(x, y, expected):
    areas = areas_of(town("99909001", [A_SQUARE]))
    assert locate(areas, lat_of(y), lon_of(x)) == expected


@pytest.mark.parametrize("x, expected", [(-199.0, ("99909001",)), (-201.0, ()), (1199.0, ("99909001",)),
                                         (1201.0, ())])
def test_ac2_the_distance_is_in_metres_at_any_latitude(x, expected):
    """The equirectangular projection is centred on the point: at 60 deg N a degree of longitude is
    half as long, and the 200 m tolerance still means 200 m east-west."""
    lat = lat_of(500, 60.0)
    c = math.cos(math.radians(lat))
    ring = [[lon_of(xx / c), lat_of(yy, 60.0)] for xx, yy in ((0, 0), (1000, 0), (1000, 1000), (0, 1000), (0, 0))]
    areas = areas_of(town("99909001", [ring]))
    assert locate(areas, lat, lon_of(x / c)) == expected


def test_ac2_the_same_distance_gives_both_and_a_nearer_one_gives_one():
    a = rect(150, 0, 1000, 1000)
    b = mirror_rect(150, 0, 1000, 1000)           # exactly the mirror of a: the same distances
    areas = areas_of(town("99909001", [a]), town("99909002", [b]))
    assert locate(areas, lat_of(500), 0.0) == ("99909001", "99909002")
    assert locate(areas, lat_of(500), lon_of(1)) == ("99909001",)        # 149 m against 151 m
    assert locate(areas, lat_of(500), lon_of(-1)) == ("99909002",)
    c = rect(-1000, 0, -180, 1000)
    areas = areas_of(town("99909001", [a]), town("99909003", [c]))
    assert locate(areas, lat_of(500), 0.0) == ("99909001",)              # 150 m against 180 m


def _lon_at_exact_distance(metres: float) -> float:
    """A longitude whose equirectangular distance from (0, 0) is exactly `metres` in float."""
    kx = R * math.cos(math.radians(0.0)) * math.pi / 180.0
    lon = metres / kx
    for _ in range(64):
        if lon * kx == metres:
            return lon
        lon = math.nextafter(lon, math.inf if lon * kx < metres else -math.inf)
    raise AssertionError("no longitude at exactly that distance")


def _just_over(metres: float) -> float:
    """The smallest longitude whose equirectangular distance from (0, 0) is over `metres`."""
    kx = R * math.cos(math.radians(0.0)) * math.pi / 180.0
    lon = _lon_at_exact_distance(metres)
    while lon * kx <= metres:
        lon = math.nextafter(lon, math.inf)
    return lon


def test_ac2_exactly_200_m_is_included_and_just_over_is_not():
    lon = _lon_at_exact_distance(200.0)
    corner = [[lon, 0.0], [lon + 0.01, 0.0], [lon + 0.01, 0.01], [lon, 0.01], [lon, 0.0]]
    areas = areas_of(town("99909001", [corner]))
    assert locate(areas, 0.0, 0.0) == ("99909001",)
    over = _just_over(200.0)
    corner = [[over, 0.0], [over + 0.01, 0.0], [over + 0.01, 0.01], [over, 0.01], [over, 0.0]]
    assert locate(areas_of(town("99909001", [corner])), 0.0, 0.0) == ()


def test_ac2_exactly_1_m_from_a_boundary_is_on_it():
    """A point inside B and exactly 1 m from A's corner belongs to both; just over 1 m to B only."""
    b = [[-0.01, -0.01], [lon_of(0.5), -0.01], [lon_of(0.5), 0.01], [-0.01, 0.01], [-0.01, -0.01]]
    for lon, expected in ((_lon_at_exact_distance(1.0), ("99909001", "99909002")),
                          (_just_over(1.0), ("99909002",))):
        a = [[lon, 0.0], [lon + 0.01, 0.0], [lon + 0.01, 0.01], [lon, 0.01], [lon, 0.0]]
        areas = areas_of(town("99909001", [a]), town("99909002", [b]))
        assert locate(areas, 0.0, 0.0) == expected


def test_ac2_the_settings_are_the_da_values():
    assert (DENSIFY_M, ON_EDGE_M, NEAREST_M) == (100.0, 1.0, 200.0)


def test_ac2_the_bounding_box_filter_does_not_change_the_result():
    """A brute-force reference (every town, every edge, no filter) gives the same codes on a grid."""
    areas = load_town_areas(GALLERY.read_bytes())

    def brute(lat, lon):
        kx = R * math.cos(math.radians(lat)) * math.pi / 180.0
        ky = R * math.pi / 180.0
        inside, dist = {}, {}
        for t in areas.towns:
            best, ins = math.inf, False
            for polygon in t.polygons:
                odd = False
                for lons, lats in polygon:
                    for i in range(len(lons) - 1):
                        x1, y1, x2, y2 = lons[i], lats[i], lons[i + 1], lats[i + 1]
                        if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                            odd = not odd
                        ax, ay, bx, by = (x1 - lon) * kx, (y1 - lat) * ky, (x2 - lon) * kx, (y2 - lat) * ky
                        dx, dy = bx - ax, by - ay
                        l2 = dx * dx + dy * dy
                        tt = 0.0 if l2 == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / l2))
                        best = min(best, math.hypot(ax + tt * dx, ay + tt * dy))
                ins = ins or odd
            inside[t.town_code], dist[t.town_code] = ins, best
        members = sorted(c for c in inside if inside[c] or dist[c] <= 1.0)
        if members:
            return tuple(members)
        d = min(dist.values())
        return tuple(sorted(c for c in dist if dist[c] == d)) if d <= 200.0 else ()

    seen = set()
    for i in range(-3, 160):
        for j in range(-3, 34):
            lat, lon = j * 0.001 + 0.000137, i * 0.001 + 0.000271
            got = locate(areas, lat, lon)
            assert got == brute(lat, lon), (i, j)
            seen.add(len(got))
    for lat, lon in ((0.015, 0.07), (0.005, 0.01), (0.0, 0.0), (0.02, 0.03), (0.015, 0.0705), (0.0, 0.15)):
        got = locate(areas, lat, lon)
        assert got == brute(lat, lon)
        seen.add(len(got))
    assert seen == {0, 1, 2}


def test_ac2_invalid_points_are_refused():
    areas = gallery()
    for lat, lon in ((math.nan, 0.0), (0.0, math.inf), (90.5, 0.0), (0.0, -180.5), ("0", 0.0), (True, 0.0),
                     (None, 0.0)):
        with pytest.raises(TownsError) as error:
            locate(areas, lat, lon)
        assert error.value.reason == "invalid_point"
    with pytest.raises(TypeError):
        locate(json.loads(GALLERY.read_bytes()), 0.0, 0.0)


def test_ac2_points_on_the_range_limits_are_accepted():
    """CL-WX-4 (4): only -180..180 / -90..90 is checked (no 118-123 / 21-27 range)."""
    areas = areas_of(town("99909001", [[[179.0, 89.0], [180.0, 89.0], [180.0, 90.0], [179.0, 90.0], [179.0, 89.0]]]),
                     town("99909002", [[[-180.0, -90.0], [-179.0, -90.0], [-179.0, -89.0], [-180.0, -89.0],
                                        [-180.0, -90.0]]]))
    assert locate(areas, 89.5, 179.5) == ("99909001",)
    assert locate(areas, -90.0, -180.0) == ("99909002",)
    assert locate(areas, 0.0, 0.0) == ()


# =================================================================== AC(3): densifying

def strip_towns(with_sides: bool):
    s = town("99909002", [rect(440, -500, 560, 500)])   # 120 m wide: any 100 m spacing hits it
    if not with_sides:
        return areas_of(s)
    w = town("99909003", [rect(-1000, -500, 440, 500)])
    e = town("99909001", [rect(560, -500, 2000, 500)])
    return areas_of(w, s, e)


def test_ac3_a_narrow_township_between_two_vertices_1_km_apart_is_found_only_with_added_points():
    points = (at(0), at(1000))
    assert haversine_m(points[0].lat, points[0].lon, points[1].lat, points[1].lon) == pytest.approx(1000.0)
    route = make_route((points, (0, 1)))
    for with_sides, by_vertices in ((True, {"99909003", "99909001"}), (False, set())):
        areas = strip_towns(with_sides)
        vertices_only = set().union(*(locate(areas, p.lat, p.lon) for p in points))
        assert vertices_only == by_vertices                       # the strip is missed by the vertices
        area = map_segments(route, areas).segments[0]
        assert "99909002" in area.town_codes                      # and found with the added points
        assert set(area.town_codes) == by_vertices | {"99909002"}


def test_ac3_added_points_keep_neighbours_within_100_m_and_are_only_added_where_needed():
    pts = [(p.lat, p.lon) for p in (at(0), at(1000), at(1050), at(1150.5), at(1150.5, 0.0))]
    tested = T._test_points(pts)
    steps = [haversine_m(a[0], a[1], b[0], b[1]) for a, b in zip(tested, tested[1:])]
    assert max(steps) <= DENSIFY_M
    assert tested[0] == pts[0] and tested[-1] == pts[-1]
    assert all(p in tested for p in pts)
    assert 10 <= tested.index(pts[1]) <= 11                         # 1000 m: 9 or 10 added points
    assert tested.index(pts[2]) == tested.index(pts[1]) + 1         # 50 m: nothing added
    assert tested.index(pts[3]) == tested.index(pts[2]) + 2         # 100.5 m: one added point
    assert tested[-1] == tested[-2]                                  # a repeated vertex is kept as it is
    # the added points lie on the straight line between the two vertices
    for p in tested[1:tested.index(pts[1])]:
        assert p[0] == 0.0 and 0.0 < p[1] < pts[1][1]


def test_ac3_points_at_most_100_m_apart_get_no_added_points():
    route = make_route((line(0, 1980, 99), (0, 10, 20)))
    areas = areas_of(town("99909001", [rect(-500, -500, 3000, 500)]))
    st = map_segments(route, areas)
    assert [a.tested_points for a in st.segments] == [11, 11]


# =================================================================== AC(4): union, order, shared points

def test_ac4_union_sorted_by_code_with_the_shared_boundary_point_in_both_segments():
    t_west = town("99909002", [rect(0, -500, 1000, 500)], county="99909")
    t_east = town("99909001", [rect(1000, -500, 2000, 500)], county="99908")
    areas = areas_of(t_west, t_east)
    points = line(50, 1950, 95)                        # x = 50, 145, ..., 1950 (no added points)
    route = make_route((points, (0, 10, 20)))          # boundary point x = 1000, on the shared edge
    st = map_segments(route, areas)
    first, second = st.segments
    # west only before the boundary point, east only after it, both on it
    assert locate(areas, points[9].lat, points[9].lon) == ("99909002",)
    assert locate(areas, points[10].lat, points[10].lon) == ("99909001", "99909002")
    assert locate(areas, points[11].lat, points[11].lon) == ("99909001",)
    # so each segment has the other township only through the shared boundary point
    assert first.town_codes == second.town_codes == ("99909001", "99909002")   # by code, not travel order
    assert first.county_codes == second.county_codes == ("99908", "99909")
    assert (first.tested_points, second.tested_points) == (11, 11)            # 21 points, x = 1000 twice
    assert first.unmapped_points == second.unmapped_points == 0
    assert not first.partially_unmapped and not first.fully_unmapped


def test_ac4_county_codes_are_distinct():
    areas = areas_of(town("99909001", [rect(0, -500, 1000, 500)], county="99909"),
                     town("99909002", [rect(1000, -500, 2000, 500)], county="99909"))
    st = map_segments(make_route((line(100, 1900, 100), (0, 18))), areas)
    assert st.segments[0].town_codes == ("99909001", "99909002")
    assert st.segments[0].county_codes == ("99909",)


def test_ac4_fully_and_partially_unmapped_segments():
    areas = areas_of(town("99909001", [rect(-1000, -500, 550, 500)]))
    points = line(0, 950, 95) + line(1045, 2945, 95)
    route = make_route((points, (0, 10, 31)))
    st = map_segments(route, areas)
    part, full = st.segments
    # x = 0..475 inside, 570 (20 m) and 665 (115 m) nearest, 760 (210 m), 855, 950 unmapped
    assert part.town_codes == ("99909001",) and part.unmapped_points == 3 and part.tested_points == 11
    assert part.partially_unmapped and not part.fully_unmapped
    # x = 950 .. 2945: every point is more than 200 m away
    assert full.town_codes == () and full.county_codes == ()
    assert full.unmapped_points == full.tested_points == 22
    assert full.fully_unmapped and not full.partially_unmapped


def test_ac4_an_unmapped_segment_never_gets_a_default_township():
    """H-4: far from every township the result is empty, never the nearest-of-all or the first town."""
    areas = gallery()
    route = make_route((line(0, 1000, 100, y=50_000), (0, 10)))
    area = map_segments(route, areas).segments[0]
    assert area.town_codes == () and area.unmapped_points == area.tested_points
    assert locate(areas, lat_of(50_000), 0.0) == ()


def test_ac4_through_segment_route_with_a_round_trip():
    """A real SegmentedRoute from `segment_route`: seg_index continues across the legs."""
    out = line(0, 3000, 50)
    back = tuple(reversed(out))
    route = segment_route(AdoptedRoute(RS_ID, "routing", "round_trip", SN_ID, None, None, None,
                                       (AdoptedLeg("outbound", out, 0, ()), AdoptedLeg("return", back, 0, ()))),
                          SCHEME)
    areas = areas_of(town("99909001", [rect(-100, -500, 1500, 500)]), town("99909002", [rect(1500, -500, 3100, 500)]))
    st = map_segments(route, areas)
    assert st.n_segments == route.n_segments == 6
    assert [a.seg_index for a in st.segments] == list(range(6))
    a, ab, b = ("99909001",), ("99909001", "99909002"), ("99909002",)
    assert [x.town_codes for x in st.segments] == [a, ab, b, b, ab, a]
    assert st.segment_ends == tuple((s["cum_length_m"], s["end_lat"], s["end_lon"]) for s in route.segments)
    assert matches(st, *route_doc(route))


@pytest.mark.parametrize("breakage", ["first_index", "bounds_count", "bounds_start", "bounds_end",
                                      "bounds_order", "record_index", "missing_record", "record_end",
                                      "record_not_a_mapping", "bad_point", "extra_record", "point_type",
                                      "leg_type", "list_of_records", "bool_index"])
def test_ac4_a_route_whose_legs_and_records_do_not_fit_is_refused(breakage):
    route = make_route((line(0, 2000, 100), (0, 10, 20)))
    leg = route.legs[0]
    legs, records = [leg], list(route.segments)
    if breakage == "first_index":
        legs = [SegmentedLeg(leg.direction, 1, leg.n_segments, leg.boundaries_m, leg.boundary_point_indices, leg.points)]
    elif breakage == "bounds_count":
        legs = [SegmentedLeg(leg.direction, 0, 3, leg.boundaries_m, leg.boundary_point_indices, leg.points)]
    elif breakage == "bounds_start":
        legs = [SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m, (1, 10, 20), leg.points)]
    elif breakage == "bounds_end":
        legs = [SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m, (0, 10, 19), leg.points)]
    elif breakage == "bounds_order":
        legs = [SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m, (0, 20, 20), leg.points)]
    elif breakage == "record_index":
        records[1] = dict(records[1], seg_index=5)
    elif breakage == "missing_record":
        records = records[:1]
    elif breakage == "record_end":
        records[1] = {k: v for k, v in records[1].items() if k != "end_lon"}
    elif breakage == "record_not_a_mapping":
        records[0] = list(records[0].items())
    elif breakage == "extra_record":
        records.append(dict(records[1], seg_index=2))
    elif breakage == "point_type":
        points = list(leg.points)
        points[3] = type("P", (), {"lat": 0.0, "lon": 0.0})()
        legs = [SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m, leg.boundary_point_indices, tuple(points))]
    elif breakage == "leg_type":
        legs = [tuple(vars(leg).values())]
    elif breakage == "bool_index":
        records[0] = dict(records[0], seg_index=False)
    elif breakage == "bad_point":
        points = list(leg.points)
        points[3] = GeoPoint(math.nan, 0.0)
        legs = [SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m, leg.boundary_point_indices, tuple(points))]
    broken = SegmentedRoute(route.route_id, route.category_scheme, route.thresholds,
                            records if breakage == "list_of_records" else tuple(records),
                            tuple(0.0 for _ in records), tuple(legs))
    with pytest.raises(TownsError) as error:
        map_segments(broken, gallery())
    assert error.value.reason == "invalid_route"
    assert str(error.value).startswith("invalid_route: RS-0123456789")


def test_ac4_map_segments_takes_only_its_own_types():
    route = make_route((line(0, 1000, 100), (0, 10)))
    with pytest.raises(TypeError):
        map_segments(route, json.loads(GALLERY.read_bytes()))
    with pytest.raises(TypeError):
        map_segments(route.segments, gallery())


# =================================================================== AC(5): the format is checked

def valid_doc() -> dict:
    return json.loads(GALLERY.read_bytes())


def _set(path, value):
    def change(d):
        target = d
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return change


def _delete(path):
    def change(d):
        target = d
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]
    return change


RING0 = ("towns", 0, "polygons", 0, 0)

FORMAT_CASES = {
    # top level
    "not an object": (lambda d: d.clear() or d.update({"_list": True}), "keys"),
    "extra top-level key": (_set(("extra",), 1), "keys"),
    "missing format": (_delete(("format",)), "keys"),
    "missing source": (_delete(("source",)), "keys"),
    "missing towns": (_delete(("towns",)), "keys"),
    "wrong format": (_set(("format",), "moto-town-areas/2"), "format"),
    # source
    "extra source key": (_set(("source", "extra"), "x"), "keys"),
    **{f"missing source.{k}": (_delete(("source", k)), "keys") for k in sorted(T.SOURCE_KEYS)},
    "empty dataset": (_set(("source", "dataset"), ""), "source"),
    "resource_url not a string": (_set(("source", "resource_url"), 1), "source"),
    "license null": (_set(("source", "license"), None), "source"),
    "empty layer": (_set(("source", "layer"), ""), "source"),
    "raw_sha256 upper case": (_set(("source", "raw_sha256"), "A" * 64), "source"),
    "raw_sha256 too short": (_set(("source", "raw_sha256"), "0" * 63), "source"),
    "retrieved not a date": (_set(("source", "retrieved"), "2031-13-01"), "source"),
    "retrieved with slashes": (_set(("source", "retrieved"), "2031/01/01"), "source"),
    "retrieved with a time": (_set(("source", "retrieved"), "2031-01-01T00:00:00"), "source"),
    "retrieved in the basic form": (_set(("source", "retrieved"), "20310101"), "source"),
    "retrieved as a week date": (_set(("source", "retrieved"), "2031-W01-1"), "source"),
    "ignored_layers not a list": (_set(("source", "ignored_layers"), "Town_X"), "source"),
    "ignored_layers unsorted": (_set(("source", "ignored_layers"), ["b", "a"]), "source"),
    "ignored_layers repeated": (_set(("source", "ignored_layers"), ["a", "a"]), "source"),
    "ignored_layers with an empty name": (_set(("source", "ignored_layers"), [""]), "source"),
    "ignored_layers with a number": (_set(("source", "ignored_layers"), [1]), "source"),
    # towns
    "towns empty": (_set(("towns",), []), "no_towns"),
    "towns not a list": (_set(("towns",), {}), "no_towns"),
    "extra town key": (_set(("towns", 0, "extra"), 1), "keys"),
    **{f"missing town.{k}": (_delete(("towns", 0, k)), "keys")
       for k in ("town_code", "town_name", "county_code", "county_name", "polygons")},
    "empty town_code": (_set(("towns", 0, "town_code"), ""), "town_fields"),
    "town_code a number": (_set(("towns", 0, "town_code"), 99901001), "town_fields"),
    "empty town_name": (_set(("towns", 0, "town_name"), ""), "town_fields"),
    "county_code null": (_set(("towns", 0, "county_code"), None), "town_fields"),
    "county_name a list": (_set(("towns", 0, "county_name"), ["x"]), "town_fields"),
    "duplicate town_code": (_set(("towns", 1, "town_code"), "99901001"), "duplicate_town_code"),
    "unsorted towns": (lambda d: d["towns"].reverse(), "unsorted_towns"),
    # polygons and rings
    "polygons empty": (_set(("towns", 0, "polygons"), []), "polygons"),
    "polygons not a list": (_set(("towns", 0, "polygons"), {}), "polygons"),
    "a polygon empty": (_set(("towns", 0, "polygons", 0), []), "polygons"),
    "a polygon not a list": (_set(("towns", 0, "polygons", 0), "ring"), "polygons"),
    "a ring not a list": (_set(("towns", 0, "polygons", 0, 0), {}), "polygons"),
    "a ring of 3 points": (_set(RING0, [[0.0, 0.0], [0.01, 0.0], [0.0, 0.0]]), "ring_too_short"),
    "a ring not closed (lon)": (_set(RING0 + (4,), [0.0001, 0.0]), "ring_not_closed"),
    "a ring not closed (lat)": (_set(RING0 + (4,), [0.0, 0.0001]), "ring_not_closed"),
    "an inner ring not closed": (_set(("towns", 2, "polygons", 0, 1, 4), [0.07, 0.0101]), "ring_not_closed"),
    "a point with 3 numbers": (_set(RING0 + (1,), [0.01, 0.0, 0.0]), "coordinate_type"),
    "a point with 1 number": (_set(RING0 + (1,), [0.01]), "coordinate_type"),
    "a point as an object": (_set(RING0 + (1,), {"lon": 0.01, "lat": 0.0}), "coordinate_type"),
    "an integer coordinate": (_set(RING0 + (1,), [0.01, 0]), "coordinate_type"),
    "a boolean coordinate": (_set(RING0 + (1,), [0.01, False]), "coordinate_type"),
    "a string coordinate": (_set(RING0 + (1,), [0.01, "0.0"]), "coordinate_type"),
    "a null coordinate": (_set(RING0 + (1,), [0.01, None]), "coordinate_type"),
    "longitude over 180": (_set(RING0 + (1,), [180.000001, 0.0]), "coordinate_out_of_range"),
    "longitude under -180": (_set(RING0 + (1,), [-180.000001, 0.0]), "coordinate_out_of_range"),
    "latitude over 90": (_set(RING0 + (2,), [0.01, 90.000001]), "coordinate_out_of_range"),
    "latitude under -90": (_set(RING0 + (2,), [0.01, -90.000001]), "coordinate_out_of_range"),
    "a point out of range in the island": (_set(("towns", 4, "polygons", 1, 0, 2), [0.15, 95.0]),
                                           "coordinate_out_of_range"),
}


@pytest.mark.parametrize("name", sorted(FORMAT_CASES))
def test_ac5_every_format_error_rejects_the_whole_snapshot(name):
    change, reason = FORMAT_CASES[name]
    document = valid_doc()
    change(document)
    raw = encode(document)
    if name == "not an object":
        raw = b"[]"
    with pytest.raises(TownsError) as error:
        load_town_areas(raw)
    assert error.value.reason == reason


RAW_CASES = {
    "not UTF-8": (lambda raw: raw.replace("測試方形鄉".encode("utf-8"), b"\xff\xfe"), "not_json"),
    "a BOM": (lambda raw: b"\xef\xbb\xbf" + raw, "not_json"),
    "not JSON": (lambda raw: raw[:-5], "not_json"),
    "two documents": (lambda raw: raw + raw, "not_json"),
    "empty": (lambda raw: b"", "not_json"),
    "a duplicate top-level key": (lambda raw: raw.replace(b'"format": "moto-town-areas/1",',
                                                          b'"format": "moto-town-areas/1", "format": "moto-town-areas/1",'),
                                  "not_json"),
    "a duplicate key in a town": (lambda raw: raw.replace(b'"town_code": "99901001",',
                                                          b'"town_code": "99901001", "town_code": "99901001",'), "not_json"),
    "a duplicate key in source": (lambda raw: raw.replace(b'"layer":', b'"layer": "x", "layer":'), "not_json"),
    "NaN": (lambda raw: raw.replace(b"[0.01, 0.0], [0.01, 0.01]", b"[NaN, 0.0], [0.01, 0.01]", 1), "non_finite"),
    "Infinity": (lambda raw: raw.replace(b"[0.01, 0.0], [0.01, 0.01]", b"[Infinity, 0.0], [0.01, 0.01]", 1),
                 "non_finite"),
    "-Infinity": (lambda raw: raw.replace(b"[0.01, 0.0], [0.01, 0.01]", b"[-Infinity, 0.0], [0.01, 0.01]", 1),
                  "non_finite"),
    "an overflowing number outside a ring": (lambda raw: raw.replace(b'"format": "moto-town-areas/1",',
                                                                     b'"format": "moto-town-areas/1", "x": 1e999,'),
                                             "non_finite"),
    "an overflowing number": (lambda raw: raw.replace(b"[0.01, 0.0], [0.01, 0.01]", b"[1e999, 0.0], [0.01, 0.01]", 1),
                              "non_finite"),
}


@pytest.mark.parametrize("name", sorted(RAW_CASES))
def test_ac5_bytes_that_are_not_strict_json_are_refused(name):
    change, reason = RAW_CASES[name]
    raw = GALLERY.read_bytes()
    changed = change(raw)
    assert changed != raw
    with pytest.raises(TownsError) as error:
        load_town_areas(changed)
    assert error.value.reason == reason


def test_ac5_only_bytes_are_taken():
    for value in (GALLERY.read_text(encoding="utf-8"), bytearray(GALLERY.read_bytes()), valid_doc(), None):
        with pytest.raises(TypeError):
            load_town_areas(value)


def test_ac5_a_valid_variant_is_accepted_and_nothing_is_kept_between_calls():
    """Ignored layers sorted, a large inner-ring count, coordinates outside 118-123 / 21-27; a refused
    call does not change what a later call returns (no partial state)."""
    document = valid_doc()
    document["source"]["ignored_layers"] = ["Town_A_Synthetic", "Town_B_Synthetic"]
    first = load_town_areas(encode(document))
    assert first.source["ignored_layers"] == ("Town_A_Synthetic", "Town_B_Synthetic")
    broken = copy.deepcopy(document)
    broken["towns"][3]["polygons"][0][0][2] = [0.08, 91.0]
    with pytest.raises(TownsError):
        load_town_areas(encode(broken))
    again = load_town_areas(encode(document))
    assert again.version == first.version
    assert [t.town_code for t in again.towns] == [t.town_code for t in first.towns]
    with pytest.raises(TypeError):
        first.source["layer"] = "x"                                   # read only


# =================================================================== serialization and DD-WX-7

def sample_route_and_towns():
    areas = areas_of(town("99909001", [rect(-1000, -500, 550, 500)]), town("99909002", [rect(550, -500, 1650, 500)]))
    route = make_route((line(0, 950, 95) + line(1045, 4845, 95), (0, 10, 30, 51)))
    return route, map_segments(route, areas), areas


def test_serialization_round_trip_and_format():
    route, st, areas = sample_route_and_towns()
    raw = segment_towns_to_json(st)
    assert raw.endswith(b"}\n") and b"\r" not in raw
    document = json.loads(raw)
    assert document == segment_towns_to_document(st)
    assert set(document) == {"format", "route_id", "n_segments", "areas_version", "segments"}
    assert document["format"] == "moto-segment-towns/1" and document["areas_version"] == areas.version
    assert document["n_segments"] == 3 and document["route_id"] == RS_ID
    assert [(s["town_codes"], s["tested_points"], s["unmapped_points"]) for s in document["segments"]] == [
        (["99909001", "99909002"], 11, 0), (["99909002"], 21, 11), ([], 22, 22)]
    assert set(document["segments"][0]) == {"seg_index", "cum_length_m", "end_lat", "end_lon", "town_codes",
                                            "county_codes", "tested_points", "unmapped_points"}
    back = segment_towns_from_json(raw)
    assert back == st
    assert segment_towns_to_json(back) == raw
    assert segment_towns_from_document(document) == st
    assert matches(back, *route_doc(route))


def _st_doc():
    return segment_towns_to_document(sample_route_and_towns()[1])


ST_BREAKS = {
    "extra key": _set(("extra",), 1),
    "missing format": _delete(("format",)),
    "wrong format": _set(("format",), "moto-segment-towns/2"),
    "empty route_id": _set(("route_id",), ""),
    "bad version": _set(("areas_version",), "x"),
    "n_segments wrong": _set(("n_segments",), 4),
    "n_segments zero": lambda d: d.update(n_segments=0, segments=[]),
    "n_segments bool": _set(("n_segments",), True),
    "segments not a list": _set(("segments",), {}),
    "segment extra key": _set(("segments", 0, "extra"), 1),
    "segment missing key": _delete(("segments", 0, "tested_points")),
    "seg_index out of order": _set(("segments", 1, "seg_index"), 0),
    "unsorted town codes": _set(("segments", 0, "town_codes"), ["99909002", "99909001"]),
    "repeated town codes": _set(("segments", 0, "town_codes"), ["99909001", "99909001"]),
    "empty town code": _set(("segments", 0, "town_codes"), [""]),
    "towns without counties": _set(("segments", 0, "county_codes"), []),
    "counties without towns": _set(("segments", 2, "county_codes"), ["99909"]),
    "more counties than towns": _set(("segments", 1, "county_codes"), ["99908", "99909"]),
    "unmapped over tested": _set(("segments", 0, "unmapped_points"), 99),
    "no towns but not all unmapped": _set(("segments", 2, "unmapped_points"), 21),
    "towns but all unmapped": _set(("segments", 0, "unmapped_points"), 11),
    "negative count": _set(("segments", 0, "unmapped_points"), -1),
    "tested under 2": _set(("segments", 0, "tested_points"), 1),
    "float count": _set(("segments", 0, "tested_points"), 11.0),
    "cum_length zero": _set(("segments", 0, "cum_length_m"), 0.0),
    "cum_length text": _set(("segments", 0, "cum_length_m"), "1000"),
    "end_lat out of range": _set(("segments", 0, "end_lat"), 91.0),
    "end_lon bool": _set(("segments", 0, "end_lon"), False),
}


@pytest.mark.parametrize("name", sorted(ST_BREAKS))
def test_serialization_a_malformed_segment_towns_is_refused(name):
    document = _st_doc()
    ST_BREAKS[name](document)
    with pytest.raises(TownsError) as error:
        segment_towns_from_document(document)
    assert error.value.reason == "segment_towns_structure"
    with pytest.raises(TownsError):
        segment_towns_from_json(json.dumps(document).encode("utf-8"))


def test_serialization_bytes_that_are_not_strict_json_are_refused():
    raw = segment_towns_to_json(sample_route_and_towns()[1])
    for bad, reason in ((b"\xef\xbb\xbf" + raw, "not_json"), (raw[:-3], "not_json"),
                        (raw.replace(b'"tested_points": 11', b'"tested_points": NaN', 1), "non_finite"),
                        (raw.replace(b'"n_segments": 3,', b'"n_segments": 3, "n_segments": 3,'), "not_json")):
        assert bad != raw
        with pytest.raises(TownsError) as error:
            segment_towns_from_json(bad)
        assert error.value.reason == reason
    with pytest.raises(TypeError):
        segment_towns_from_json(raw.decode("utf-8"))
    with pytest.raises(TypeError):
        segment_towns_to_json(segment_towns_to_document(sample_route_and_towns()[1]))


MATCH_BREAKS = {
    "route_id": lambda r, s: r.update(route_id="RS-9999999999"),
    "route record n_segments": lambda r, s: r.update(n_segments=4),
    "route record n_segments missing": lambda r, s: r.pop("n_segments"),
    "route record n_segments bool": lambda r, s: r.update(n_segments=True),
    "segment list shorter": lambda r, s: s.pop(),
    "segment list longer": lambda r, s: s.append(dict(s[-1], seg_index=3)),
    "cum_length_m": lambda r, s: s[1].update(cum_length_m=s[1]["cum_length_m"] + 0.1),
    "end_lat": lambda r, s: s[0].update(end_lat=round(s[0]["end_lat"] + 0.000001, 6)),
    "end_lon": lambda r, s: s[1].update(end_lon=round(s[1]["end_lon"] - 0.000001, 6)),
    "end_lon missing": lambda r, s: s[1].pop("end_lon"),
    "end_lat as text": lambda r, s: s[0].update(end_lat=str(s[0]["end_lat"])),
    "seg_index": lambda r, s: s.reverse(),
    "seg_index value only": lambda r, s: s[1].update(seg_index=7),
    "segment route_id": lambda r, s: s[0].update(route_id="RS-9999999999"),
}


@pytest.mark.parametrize("name", sorted(MATCH_BREAKS))
def test_dd_wx_7_matches_refuses_another_route(name):
    route, st, _ = sample_route_and_towns()
    record, segments = route_doc(route)
    assert matches(st, record, segments)
    MATCH_BREAKS[name](record, segments)
    assert matches(st, record, segments) is False


def test_dd_wx_7_matches_is_false_for_the_wrong_types():
    route, st, _ = sample_route_and_towns()
    record, segments = route_doc(route)
    assert matches(segment_towns_to_document(st), record, segments) is False
    assert matches(st, [record], segments) is False
    assert matches(st, record, "segments") is False
    assert matches(st, record, [1, 2]) is False
    assert matches(st, record, tuple(segments)) is True
    from collections import OrderedDict
    assert matches(st, OrderedDict(record), segments) is False       # plain dicts only
    assert matches(st, record, [OrderedDict(s) for s in segments]) is False
    assert matches(st, record, iter(segments)) is False


# =================================================================== AC(6): no coordinates outside

LAT0, LON0 = 0.0271828, 0.0314159     # an invented origin with distinctive digits
DIGITS = ("0.0271", "0.0314", "271828", "314159", "2.71828", "3.14159")


def _clean(text: str) -> bool:
    return not any(d in text for d in DIGITS)


def test_ac6_no_coordinate_in_errors_reprs_or_logs(capsys, caplog):
    kw = {"lat0": LAT0, "lon0": LON0}
    areas = areas_of(town("99909001", [rect(-1000, -500, 550, 500, **kw)]))
    route = make_route((line(0, 1000, 100, **kw) + line(1100, 3000, 100, **kw), (0, 10, 30)))
    st = map_segments(route, areas)
    texts = [repr(areas), repr(areas.towns[0]), str(areas.towns[0]), repr(st), str(st),
             *(repr(a) for a in st.segments), repr(st.segments)]
    # errors whose input carries the distinctive digits
    for lat, lon in ((90 + LAT0, LON0), (LAT0, 180 + LON0), (math.nan, LON0)):
        with pytest.raises(TownsError) as error:
            locate(areas, lat, lon)
        texts += [str(error.value), repr(error.value)]
    document = doc(town("99909001", [rect(-1000, -500, 550, 500, **kw)]))
    for change in (lambda d: d["towns"][0]["polygons"][0][0].__setitem__(1, [180 + LON0, LAT0]),
                   lambda d: d["towns"][0]["polygons"][0][0].__setitem__(4, [LON0, LAT0]),
                   lambda d: d["towns"][0]["polygons"][0][0].__setitem__(1, [LON0, LAT0, LAT0]),
                   lambda d: d["towns"][0]["polygons"][0].__setitem__(0, [[LON0, LAT0]] * 3)):
        broken = copy.deepcopy(document)
        change(broken)
        with pytest.raises(TownsError) as error:
            load_town_areas(encode(broken))
        texts += [str(error.value), repr(error.value)]
    leg = route.legs[0]
    points = list(leg.points)
    points[2] = GeoPoint(95 + LAT0, LON0)
    broken_route = SegmentedRoute(route.route_id, route.category_scheme, route.thresholds, route.segments,
                                  route.curvatures, (SegmentedLeg(leg.direction, 0, 2, leg.boundaries_m,
                                                                  leg.boundary_point_indices, tuple(points)),))
    with pytest.raises(TownsError) as error:
        map_segments(broken_route, areas)
    texts += [str(error.value), repr(error.value)]
    bad_doc = segment_towns_to_document(st)
    bad_doc["segments"][0]["end_lat"] = 91 + LAT0
    with pytest.raises(TownsError) as error:
        segment_towns_from_document(bad_doc)
    texts += [str(error.value), repr(error.value)]
    # every coordinate used (polygon vertices, route points, segment ends), in the usual renderings
    used = [v for ring in document["towns"][0]["polygons"][0] for pair in ring for v in pair]
    used += [v for p in leg.points for v in (p.lat, p.lon)]
    used += [v for seg in route.segments for v in (seg["end_lat"], seg["end_lon"])]
    forms = {f for v in used for f in (repr(v), f"{v:.6f}", f"{v:.5f}", f"{v:.4f}") if abs(v) >= 1e-4}
    for text in texts:
        assert _clean(text), text
        assert not any(f in text for f in forms), text
        assert "99909001" not in text and "測試" not in text          # no township code or name either
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err == "" and caplog.records == []
    # the only coordinates that leave the module are the contract 2 segment ends in the serialization
    serialized = segment_towns_to_document(st)
    numbers = {(s["end_lat"], s["end_lon"]) for s in serialized["segments"]}
    assert numbers == {(s["end_lat"], s["end_lon"]) for s in route.segments}
    raw = segment_towns_to_json(st).decode("utf-8")
    route_strings = {repr(s["end_lat"]) for s in route.segments} | {repr(s["end_lon"]) for s in route.segments}
    found = {token.strip(",") for token in raw.split() if any(d in token for d in DIGITS)}
    assert found <= route_strings
    for p in leg.points:                                   # no unrounded route point
        assert repr(p.lat) not in raw and repr(p.lon) not in raw


def test_ac6_the_module_opens_no_file_reads_no_environment_and_has_no_network_import():
    tree = ast.parse(TOWNS_PY.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add("." * node.level + (node.module or ""))
    assert imported == {"__future__", "hashlib", "json", "math", "re", "collections.abc", "dataclasses",
                        "datetime", "types", ".segmenting", "..ingest.geometry"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("open", "print", "eval", "exec", "__import__", "input"), node.func.id
        if isinstance(node, ast.Attribute):
            assert node.attr not in ("environ", "getenv", "read_bytes", "read_text", "write_text", "write_bytes",
                                     "urlopen", "basicConfig", "getLogger"), node.attr


def test_ac6_running_the_module_touches_no_file_environment_or_socket(monkeypatch):
    raw = GALLERY.read_bytes()
    route = make_route((line(0, 1000, 100), (0, 10)))

    def refuse(*args, **kwargs):
        raise AssertionError("file, environment or network access attempted")

    with monkeypatch.context() as m:
        for target, name in ((builtins, "open"), (io, "open"), (os, "open"), (os, "getenv"), (os, "listdir"),
                             (os, "scandir"), (os, "stat")):
            m.setattr(target, name, refuse)
        m.setattr(os, "environ", None)
        areas = load_town_areas(raw)
        st = map_segments(route, areas)
        back = segment_towns_from_json(segment_towns_to_json(st))
        assert locate(areas, 0.005, 0.005) == ("99901001",) and back == st


def test_ac6_the_import_closure_has_no_planner_source_validator_pace_or_client():
    """`python -I`: importing the module loads none of the excluded packages (the `routes` package's own
    `__init__` loads `routes.*`, `routing.*`, `ingest.*` and `contracts.*`)."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import moto_copilot.routes.towns; "
            "print('\\n'.join(sorted(sys.modules)))")
    result = subprocess.run([sys.executable, "-I", "-c", code, str(SRC_DIR)], capture_output=True, text=True,
                            check=True)
    modules = set(result.stdout.split())
    assert "moto_copilot.routes.towns" in modules
    for name in modules:
        assert not name.startswith(("moto_copilot.planner", "moto_copilot.sources", "moto_copilot.validator",
                                    "moto_copilot.pace", "moto_copilot.plan", "moto_copilot.kb",
                                    "anthropic", "http", "requests", "httpx", "urllib.request", "ssl",
                                    "logging")), name


# =================================================================== AC(7): determinism

def test_ac7_the_same_input_twice_gives_the_same_bytes():
    raw = GALLERY.read_bytes()
    route = make_route((line(0, 1000, 100) + line(1100, 20000, 300), (0, 10, 14, 30, 50, 74)))
    first = segment_towns_to_json(map_segments(route, load_town_areas(raw)))
    second = segment_towns_to_json(map_segments(route, load_town_areas(raw)))
    assert first == second
    assert load_town_areas(raw).version == load_town_areas(bytes(raw)).version == hashlib.sha256(raw).hexdigest()
    reordered = valid_doc()
    reordered["source"] = dict(reversed(list(reordered["source"].items())))   # key order only
    other = load_town_areas(encode(reordered))
    assert other.version != load_town_areas(raw).version                       # rule B: the bytes
    assert segment_towns_to_json(map_segments(route, other)).replace(other.version.encode(), b"V") == \
        first.replace(load_town_areas(raw).version.encode(), b"V")


# =================================================================== AC(8): performance record

def perf_areas(n_side: int = 20, size_m: float = 5000.0, vertices: int = 2000) -> TownAreas:
    """n_side x n_side square townships of size_m, each ring with `vertices` points (closing point
    included), as a grid starting at 0 deg N, 0 deg E."""
    towns_ = []
    for i in range(n_side):
        for j in range(n_side):
            x0, y0 = i * size_m, j * size_m
            ring = []
            for k in range(vertices - 1):                 # evenly along the perimeter
                s = 4 * size_m * k / (vertices - 1)
                side, f = int(s // size_m), (s % size_m)
                x, y = [(x0 + f, y0), (x0 + size_m, y0 + f), (x0 + size_m - f, y0 + size_m),
                        (x0, y0 + size_m - f)][side]
                ring.append([lon_of(x), lat_of(y)])
            ring.append(list(ring[0]))
            towns_.append(town(f"999{i:02d}{j:03d}", [ring], county=f"999{i:02d}"))
    return areas_of(*towns_)


def perf_route() -> SegmentedRoute:
    """200 segments of about 1 km on a winding synthetic line across the grid (vertices 250 m apart)."""
    points = []
    for k in range(801):
        s = k * 250.0
        points.append(at(1000 + s * 0.45, 1000 + s * 0.45 + 3000 * math.sin(s / 7000.0)))
    bounds = tuple(range(0, 801, 4))
    return make_route((tuple(points), bounds))


def test_ac8_performance_200_segments_against_400_townships_of_2000_vertices():
    """AC(8): the time is recorded in the worklog; over 60 s is routed to the DA. This test checks the
    size and the result, and that the run stays under the 60 s routing line on this machine."""
    areas = perf_areas()
    assert len(areas.towns) == 400 and {t.n_vertices for t in areas.towns} == {2000}
    route = perf_route()
    assert route.n_segments == 200
    start = time.perf_counter()
    st = map_segments(route, areas)
    elapsed = time.perf_counter() - start
    assert st.n_segments == 200
    assert all(a.town_codes and a.unmapped_points == 0 for a in st.segments)
    assert sum(a.tested_points for a in st.segments) >= 200 * 5
    print(f"AC8 map_segments: {elapsed:.2f} s")
    assert elapsed < 60.0
