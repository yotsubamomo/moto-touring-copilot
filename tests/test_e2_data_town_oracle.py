"""E2D-1: the independent township script of the E2 Oracle (`experiments/e2_data/town_oracle.py`).

Contract: `docs/governance/records/decisions/derivation-e2-stage2-data.md` section 3.5, AC(1) to
AC(5), with SPEC-E2 section 8.3 (W-E2-TOWN), BK-4, OR-9 and CL-E2-7 (b); the input formats are
SPEC-WX DD-WX-11 (CL-WX-2 (2), CL-WX-4 (4)) and contract 2.

Every value here is synthetic and written in this file: township codes 99900001 to 99900009 with
invented names (測試…), polygons and route ends near 0 N 0 E (|lat|, |lon| < 1.1 degree, at sea).
No real boundary file, no `../src-boundary-raw/`, no real route, no GPX, no `data/` file, no `.env`
and no network is used. Every expected value below was worked out by hand from the drawings in the
comments; none is computed by the module under test. No number here is an E2 result.
"""
from __future__ import annotations

import ast
import copy
import importlib.util
import json
import os
import re
import socket
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments" / "e2_data" / "town_oracle.py"
BANK_PATH = ROOT / "experiments" / "e2" / "bank.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


oracle = _load("e2_data_town_oracle", MODULE_PATH)
bank = _load("e2_bank_for_town_oracle", BANK_PATH)

R1 = "RS-0a1b2c3d4e"
R2 = "RS-5f6e7d8c9b"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """AC(5): any socket connection or name lookup fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# ================================================================ synthetic geometry
# Rings are [lon, lat] (DD-WX-11). Drawings: x = longitude, y = latitude, in degrees.
def box(x0, y0, x1, y1):
    """A counter-clockwise axis-aligned rectangle, closed."""
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]


SQUARE = "99900001"   # convex: x 0.00-0.10, y 0.00-0.10
EAST = "99900002"     # convex: x 0.10-0.20, y 0.00-0.10 (shares SQUARE's east side x = 0.10)
U_TOWN = "99900003"   # concave U: x 0.30-0.60, y 0.00-0.30, notch x 0.40-0.50, y 0.10-0.30 cut out
RING = "99900004"     # with a hole: outer x 0.70-1.00, y 0.00-0.30; hole x 0.80-0.90, y 0.10-0.20
MULTI = "99900006"    # two polygons: main x 0.00-0.10, y 0.50-0.60; island x 0.30-0.35, y 0.50-0.55
SOUTHWEST = "99900008"  # x -0.10-0.00, y -0.10-0.00 (meets SQUARE only at the corner (0, 0))

U_RING = [[0.3, 0.0], [0.6, 0.0], [0.6, 0.3], [0.5, 0.3], [0.5, 0.1], [0.4, 0.1], [0.4, 0.3], [0.3, 0.3],
          [0.3, 0.0]]
HOLE = [[0.8, 0.1], [0.8, 0.2], [0.9, 0.2], [0.9, 0.1], [0.8, 0.1]]   # clockwise, as holes often are


def town(code, polygons, name="測試鄉"):
    return {"town_code": code, "town_name": name, "county_code": "99900", "county_name": "測試縣",
            "polygons": polygons}


def gallery_towns():
    """A fresh deep copy each time (the format tests mutate it)."""
    return copy.deepcopy([
        town(SQUARE, [[box(0.0, 0.0, 0.1, 0.1)]], "測試方鄉"),
        town(EAST, [[box(0.1, 0.0, 0.2, 0.1)]], "測試東鄉"),
        town(U_TOWN, [[U_RING]], "測試凹鄉"),
        town(RING, [[box(0.7, 0.0, 1.0, 0.3), HOLE]], "測試環鄉"),
        town(MULTI, [[box(0.0, 0.5, 0.1, 0.6)], [box(0.3, 0.5, 0.35, 0.55)]], "測試島鄉"),
        town(SOUTHWEST, [[box(-0.1, -0.1, 0.0, 0.0)]], "測試西南鄉"),
    ])


SOURCE = {"dataset": "SYNTHETIC test townships", "resource_url": "SYNTHETIC", "raw_sha256": "0" * 64,
          "retrieved": "2026-11-28", "license": "SYNTHETIC", "layer": "SYNTHETIC", "ignored_layers": []}


def areas_doc(towns=None):
    return {"format": "moto-town-areas/1", "source": copy.deepcopy(SOURCE),
            "towns": gallery_towns() if towns is None else towns}


def to_bytes(document) -> bytes:
    return json.dumps(document, ensure_ascii=False, indent=1).encode("utf-8")


def areas(towns=None):
    return oracle.load_areas(to_bytes(areas_doc(towns)))


def catalog_doc(ends, route_id=R1, trip_type="one_way"):
    """A contract 2 route catalog whose segment j ends at ends[j] = (lat, lon), 1000 m each."""
    segments = [{"route_id": route_id, "seg_index": j, "length_m": 1000.0, "cum_length_m": 1000.0 * (j + 1),
                 "seg_category": "C1", "end_lat": lat, "end_lon": lon} for j, (lat, lon) in enumerate(ends)]
    route = {"route_id": route_id, "name": "合成起點 → 合成終點", "n_segments": len(ends),
             "total_length_m": 1000.0 * len(ends), "source_trip_id": None, "route_source": "routing",
             "snapshot_id": "SN-" + route_id[3:], "trip_type": trip_type, "category_scheme": "curv-tercile-70-215",
             "catalog_version": "cat-0123456789"}
    return {"route": route, "route_segments": segments, "checkpoints": [], "station_snapshot_version": "SYNTHETIC"}


def catalog(ends, route_id=R1, trip_type="one_way"):
    return oracle.load_catalog(to_bytes(catalog_doc(ends, route_id, trip_type)))


def seg(i, towns, reason=None, partial=False):
    return {"seg_index": i, "cum_length_m": 1000.0 * (i + 1), "towns": towns, "town_null_reason": reason,
            "partially_unmapped": partial}


OUT = "outside_boundaries"


# ================================================================ AC (1): points, by hand
# Each case: (point lon, point lat) -> expected codes; the drawing gives the answer.
POINT_CASES = [
    ("convex: inside SQUARE", 0.05, 0.05, (SQUARE,)),
    ("convex: inside EAST", 0.15, 0.05, (EAST,)),
    ("convex: north of SQUARE", 0.05, 0.15, ()),
    ("convex: west of SQUARE", -0.05, 0.05, ()),
    ("concave: west arm of U", 0.35, 0.2, (U_TOWN,)),
    ("concave: east arm of U", 0.55, 0.2, (U_TOWN,)),
    ("concave: bottom bar of U", 0.45, 0.05, (U_TOWN,)),
    ("concave: in the notch (inside U's box, outside U)", 0.45, 0.2, ()),
    ("hole: in RING's body west of the hole", 0.75, 0.15, (RING,)),
    ("hole: in RING's body south of the hole", 0.85, 0.05, (RING,)),
    ("hole: in the hole is outside", 0.85, 0.15, ()),
    ("multi: in MULTI's main polygon", 0.05, 0.55, (MULTI,)),
    ("multi: in MULTI's island", 0.32, 0.52, (MULTI,)),
    ("multi: between main and island", 0.2, 0.55, ()),
    ("multi: north of the island, inside the main's latitudes", 0.32, 0.58, ()),
    ("negative coordinates: inside SOUTHWEST", -0.05, -0.05, (SOUTHWEST,)),
    ("far away", 0.5, 0.9, ()),
]


@pytest.mark.parametrize("label,lon,lat,expected", POINT_CASES, ids=[c[0] for c in POINT_CASES])
def test_ac1_points_of_the_gallery(label, lon, lat, expected):
    assert oracle.towns_at(areas(), lat, lon) == expected


def test_ac1_ray_crossings_counted_by_hand():
    """The edges the ray towards larger longitude crosses, counted on the drawings."""
    u = tuple(tuple(p) for p in U_RING)
    # notch point (0.45, 0.2): the ray crosses x = 0.5 and x = 0.6 -> 2, outside
    assert oracle.ray_crossings(u, 0.45, 0.2) == 2
    # west arm (0.35, 0.2): x = 0.4, 0.5, 0.6 -> 3, inside
    assert oracle.ray_crossings(u, 0.35, 0.2) == 3
    # bottom bar (0.45, 0.05): only x = 0.6 straddles y = 0.05 east of the point -> 1, inside
    assert oracle.ray_crossings(u, 0.45, 0.05) == 1
    outer = tuple(tuple(p) for p in box(0.7, 0.0, 1.0, 0.3))
    hole = tuple(tuple(p) for p in HOLE)
    # point in the hole: outer ring 1 (x = 1.0), hole 1 (x = 0.9) -> 2, outside
    assert oracle.ray_crossings(outer, 0.85, 0.15) == 1
    assert oracle.ray_crossings(hole, 0.85, 0.15) == 1
    assert oracle.in_polygon((outer, hole), 0.85, 0.15) is False
    assert oracle.in_polygon((outer,), 0.85, 0.15) is True       # without the hole it would be inside
    # point west of everything: crosses both sides of each ring (even), so outside
    assert oracle.ray_crossings(outer, 0.0, 0.15) == 2
    assert oracle.in_polygon((outer, hole), 0.0, 0.15) is False


def test_ac1_a_township_filling_the_hole_gets_the_point_and_the_ring_town_does_not():
    enclave = town("99900005", [[box(0.8, 0.1, 0.9, 0.2)]], "測試飛地")
    a = areas(gallery_towns()[:4] + [enclave] + gallery_towns()[4:])
    assert oracle.towns_at(a, 0.15, 0.85) == ("99900005",)
    assert oracle.towns_at(a, 0.15, 0.75) == (RING,)


def test_ac1_a_hole_in_one_polygon_does_not_cut_the_towns_other_polygon():
    """Even-odd is per polygon: MULTI2 has a holed polygon and a second polygon inside that hole."""
    holed = [box(0.0, 0.0, 0.3, 0.3), box(0.1, 0.1, 0.2, 0.2)]
    inner = [box(0.12, 0.12, 0.18, 0.18)]
    a = areas([town("99900007", [holed, inner])])
    assert oracle.towns_at(a, 0.05, 0.05) == ("99900007",)    # in the holed polygon's body
    assert oracle.towns_at(a, 0.11, 0.11) == ()               # in the hole, outside the inner polygon
    assert oracle.towns_at(a, 0.15, 0.15) == ("99900007",)    # in the inner polygon (inside the hole)


def test_ac1_overlapping_townships_both_get_the_point():
    a = areas([town("99900001", [[box(0.0, 0.0, 0.2, 0.2)]]), town("99900009", [[box(0.1, 0.1, 0.3, 0.3)]])])
    assert oracle.towns_at(a, 0.15, 0.15) == ("99900001", "99900009")
    assert oracle.towns_at(a, 0.05, 0.05) == ("99900001",)
    assert oracle.towns_at(a, 0.25, 0.25) == ("99900009",)


BOUNDARY_CASES = [
    # point on an edge: half-open rule (inside on the west and south sides, outside on east and north)
    ("SQUARE's west side", 0.0, 0.05, (SQUARE,)),
    ("SQUARE's south side", 0.05, 0.0, (SQUARE,)),
    ("SQUARE's north side", 0.05, 0.1, ()),
    ("shared side x = 0.10: EAST's west side, SQUARE's east side", 0.1, 0.05, (EAST,)),
    ("EAST's east side", 0.2, 0.05, ()),
    ("corner (0, 0): SQUARE's south-west corner, SOUTHWEST's north-east corner", 0.0, 0.0, (SQUARE,)),
]


@pytest.mark.parametrize("label,lon,lat,expected", BOUNDARY_CASES, ids=[c[0] for c in BOUNDARY_CASES])
def test_ac1_points_exactly_on_a_boundary_follow_the_half_open_rule(label, lon, lat, expected):
    assert oracle.towns_at(areas(), lat, lon) == expected


def test_ac1_no_nearest_township_and_no_tolerance():
    """Just outside a township is unmapped, however close (WX-1 would take the nearest within 200 m)."""
    a = areas()
    assert oracle.towns_at(a, 0.1000001, 0.05) == ()          # about 1 cm north of SQUARE's north side
    assert oracle.towns_at(a, -0.0000001, 0.05) == ()           # about 1 cm south of SQUARE's south side
    assert oracle.towns_at(a, 0.0999999, 0.05) == (SQUARE,)


def test_ac1_the_box_check_never_changes_a_result():
    """Brute force without the boxes over a grid of 41 x 41 points around the gallery."""
    a = areas()
    for i in range(41):
        for k in range(41):
            lon, lat = -0.1 + i * 0.0275, -0.1 + k * 0.02
            brute = tuple(sorted(t.town_code for t in a.towns
                                 if any(oracle.in_polygon(rings, lon, lat) for rings in t.polygons)))
            assert oracle.towns_at(a, lat, lon) == brute


# ================================================================ AC (1): routes, by hand
# Route R1, one way. Segment ends (lat, lon) and, for each segment, the townships of
# (previous end, own end) and the expected record entry.
ROUTE_ENDS = [
    (0.05, 0.05),   # 0: SQUARE                          -> [SQUARE]          (only its own end)
    (0.05, 0.15),   # 1: SQUARE -> EAST                  -> [SQUARE, EAST]
    (0.05, 0.25),   # 2: EAST -> none (gap x 0.2-0.3)    -> [EAST], partial
    (0.05, 0.28),   # 3: none -> none                    -> null, outside_boundaries
    (0.2, 0.45),    # 4: none -> notch of U (outside)    -> null, outside_boundaries
    (0.2, 0.35),    # 5: notch -> U's west arm           -> [U], partial
    (0.15, 0.85),   # 6: U -> RING's hole (outside)      -> [U], partial
    (0.15, 0.75),   # 7: hole -> RING's body             -> [RING], partial
    (0.55, 0.05),   # 8: RING -> MULTI's main            -> [RING, MULTI]
    (0.52, 0.32),   # 9: MULTI main -> MULTI island      -> [MULTI]
    (0.55, 0.2),    # 10: island -> between (outside)    -> [MULTI], partial
]
ROUTE_EXPECTED = [
    seg(0, [SQUARE]),
    seg(1, [SQUARE, EAST]),
    seg(2, [EAST], partial=True),
    seg(3, None, OUT),
    seg(4, None, OUT),
    seg(5, [U_TOWN], partial=True),
    seg(6, [U_TOWN], partial=True),
    seg(7, [RING], partial=True),
    seg(8, [RING, MULTI]),
    seg(9, [MULTI]),
    seg(10, [MULTI], partial=True),
]


def test_ac1_one_way_route_segment_by_segment():
    record = oracle.town_record(catalog(ROUTE_ENDS), areas())
    assert record["segments"] == ROUTE_EXPECTED
    assert record["route_id"] == R1 and record["n_segments"] == 11
    assert record["catalog_version"] == "cat-0123456789"
    assert record["format"] == "moto-e2-town-record/1"


def test_ac1_round_trip_codes_are_sorted_and_the_turnaround_end_is_shared():
    """R2, round trip: out RING -> SQUARE (turnaround), back SQUARE -> RING. Codes sort by code."""
    ends = [(0.15, 0.75), (0.05, 0.05), (0.05, 0.05), (0.15, 0.75)]
    record = oracle.town_record(catalog(ends, R2, "round_trip"), areas())
    assert record["segments"] == [seg(0, [RING]), seg(1, [SQUARE, RING]), seg(2, [SQUARE]), seg(3, [SQUARE, RING])]


def test_ac1_segment_0_uses_only_its_own_end():
    assert oracle.town_record(catalog([(0.05, 0.05)]), areas())["segments"] == [seg(0, [SQUARE])]
    assert oracle.town_record(catalog([(0.5, 0.5)]), areas())["segments"] == [seg(0, None, OUT)]
    # one segment ending outside after none before it: never partially unmapped
    rec = oracle.town_record(catalog([(0.5, 0.5), (0.05, 0.05)]), areas())
    assert rec["segments"] == [seg(0, None, OUT), seg(1, [SQUARE], partial=True)]


def test_ac1_segment_on_overlapping_townships_lists_both_and_is_not_partial():
    a = areas([town("99900001", [[box(0.0, 0.0, 0.2, 0.2)]]), town("99900009", [[box(0.1, 0.1, 0.3, 0.3)]])])
    rec = oracle.town_record(catalog([(0.05, 0.05), (0.15, 0.15)]), a)
    assert rec["segments"] == [seg(0, ["99900001"]), seg(1, ["99900001", "99900009"])]


def test_ac1_an_unmapped_segment_never_gets_a_default_township():
    """H-4: a segment with no mapped point is null with its reason, whatever towns exist nearby."""
    rec = oracle.town_record(catalog([(0.1000001, 0.05), (0.15, 0.45)]), areas())
    for entry in rec["segments"]:
        assert entry["towns"] is None and entry["town_null_reason"] == OUT and entry["partially_unmapped"] is False
    assert all(entry["town_null_reason"] != "no_forecast_location" for entry in rec["segments"])


def test_ac1_cum_length_and_seg_index_are_copied_from_the_catalog():
    doc = catalog_doc([(0.05, 0.05), (0.05, 0.15)])
    doc["route_segments"][0]["cum_length_m"] = 812.3
    doc["route_segments"][1]["cum_length_m"] = 1999.9
    rec = oracle.town_record(oracle.load_catalog(to_bytes(doc)), areas())
    assert [s["cum_length_m"] for s in rec["segments"]] == [812.3, 1999.9]
    assert [s["seg_index"] for s in rec["segments"]] == [0, 1]


# ================================================================ input format checks
def _mutate_areas(fn):
    doc = areas_doc()
    fn(doc)
    return to_bytes(doc)


def _set(path, value):
    def apply(doc):
        target = doc
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return apply


def _delete(path):
    def apply(doc):
        target = doc
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]
    return apply


AREAS_ERRORS = [
    ("extra top-level key", _set(["extra"], 1), "bad_areas"),
    ("missing source", _delete(["source"]), "bad_areas"),
    ("source not an object", _set(["source"], []), "bad_areas"),
    ("wrong format", _set(["format"], "moto-town-areas/2"), "bad_areas"),
    ("towns empty", _set(["towns"], []), "bad_areas"),
    ("towns not a list", _set(["towns"], {}), "bad_areas"),
    ("towns unsorted", lambda d: d["towns"].reverse(), "bad_areas"),
    ("duplicate code", lambda d: d["towns"].insert(1, copy.deepcopy(d["towns"][0])), "bad_areas"),
    ("town extra key", _set(["towns", 0, "extra"], 1), "bad_town"),
    ("town missing polygons", _delete(["towns", 0, "polygons"]), "bad_town"),
    ("code of 7 digits", _set(["towns", 0, "town_code"], "9990001"), "bad_town_code"),
    ("code of 9 digits", _set(["towns", 0, "town_code"], "999000010"), "bad_town_code"),
    ("code with a letter", _set(["towns", 0, "town_code"], "9990000A"), "bad_town_code"),
    ("code with full-width digits", _set(["towns", 0, "town_code"], "９９９０００１０"), "bad_town_code"),
    ("code as a number", _set(["towns", 0, "town_code"], 99900001), "bad_town_code"),
    ("empty town_name", _set(["towns", 0, "town_name"], ""), "bad_town"),
    ("county_code not a string", _set(["towns", 0, "county_code"], 99900), "bad_town"),
    ("polygons empty", _set(["towns", 0, "polygons"], []), "bad_polygons"),
    ("a polygon empty", _set(["towns", 0, "polygons"], [[]]), "bad_polygons"),
    ("ring of 3 points", _set(["towns", 0, "polygons"], [[[[0.0, 0.0], [0.1, 0.0], [0.0, 0.0]]]]), "bad_ring"),
    ("ring not closed", _set(["towns", 0, "polygons", 0, 0, 4], [0.0, 0.01]), "ring_not_closed"),
    ("hole not closed", _set(["towns", 3, "polygons", 0, 1, 4], [0.8, 0.11]), "ring_not_closed"),
    ("point of 3 numbers", _set(["towns", 0, "polygons", 0, 0, 1], [0.1, 0.0, 0.0]), "bad_point"),
    ("integer coordinate", _set(["towns", 0, "polygons", 0, 0, 1], [1, 0.0]), "bad_point"),
    ("bool coordinate", _set(["towns", 0, "polygons", 0, 0, 1], [True, 0.0]), "bad_point"),
    ("string coordinate", _set(["towns", 0, "polygons", 0, 0, 1], ["0.1", 0.0]), "bad_point"),
    ("null coordinate", _set(["towns", 0, "polygons", 0, 0, 1], [None, 0.0]), "bad_point"),
    ("longitude out of range", _set(["towns", 0, "polygons", 0, 0, 1], [180.000001, 0.0]), "bad_point"),
    ("latitude out of range", _set(["towns", 0, "polygons", 0, 0, 1], [0.1, -90.000001]), "bad_point"),
    ("island point out of range", _set(["towns", 4, "polygons", 1, 0, 2], [0.35, 90.5]), "bad_point"),
]


@pytest.mark.parametrize("label,mutate,reason", AREAS_ERRORS, ids=[c[0] for c in AREAS_ERRORS])
def test_format_every_snapshot_error_rejects_the_whole_file(label, mutate, reason):
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.load_areas(_mutate_areas(mutate))
    assert caught.value.reason == reason


@pytest.mark.parametrize("raw", [
    b"\xef\xbb\xbf" + to_bytes(areas_doc()),                       # BOM
    to_bytes(areas_doc()).replace(b'"format"', b'"format": "x", "format"', 1),  # duplicate key
    to_bytes(areas_doc()).replace(b"0.35", b"NaN", 1),             # NaN inside a ring
    to_bytes(areas_doc()).replace(b"0.35", b"1e999", 1),           # overflows to infinity
    b"{",
    b"\xff\xfe",
], ids=["bom", "duplicate-key", "nan", "1e999", "truncated", "not-utf8"])
def test_format_bytes_that_are_not_strict_json_are_refused(raw):
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.load_areas(raw)
    assert caught.value.reason == "not_strict_json"


def test_format_only_bytes_are_taken():
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.load_areas(json.dumps(areas_doc()))
    assert caught.value.reason == "not_bytes"
    with pytest.raises(oracle.TownOracleError):
        oracle.load_catalog(catalog_doc([(0.05, 0.05)]))


def test_format_range_limits_are_accepted():
    """CL-WX-4 (4): -180..180 and -90..90 are the whole range."""
    a = areas([town("99900001", [[[[-180.0, -90.0], [180.0, -90.0], [180.0, 90.0], [-180.0, 90.0],
                                     [-180.0, -90.0]]]])])
    assert oracle.towns_at(a, 0.0, 0.0) == ("99900001",)


def _mutate_catalog(fn, ends=((0.05, 0.05), (0.05, 0.15))):
    doc = catalog_doc(list(ends))
    fn(doc)
    return to_bytes(doc)


CATALOG_ERRORS = [
    ("extra top-level key", _set(["extra"], 1)),
    ("missing checkpoints", _delete(["checkpoints"])),
    ("route not an object", _set(["route"], [])),
    ("bad route_id", _set(["route", "route_id"], "RS-XYZ")),
    ("route_id upper hex", _set(["route", "route_id"], "RS-0A1B2C3D4E")),
    ("empty catalog_version", _set(["route", "catalog_version"], "")),
    ("n_segments too small", _set(["route", "n_segments"], 1)),
    ("n_segments bool", _set(["route", "n_segments"], True)),
    ("no segments", lambda d: (d["route_segments"].clear(), d["route"].__setitem__("n_segments", 0))),
    ("segment extra key", _set(["route_segments", 0, "extra"], 1)),
    ("segment missing end_lon", _delete(["route_segments", 1, "end_lon"])),
    ("segment of another route", _set(["route_segments", 1, "route_id"], R2)),
    ("seg_index not its position", _set(["route_segments", 1, "seg_index"], 2)),
    ("seg_index bool", _set(["route_segments", 1, "seg_index"], True)),
    ("cum_length_m not increasing", _set(["route_segments", 1, "cum_length_m"], 1000.0)),
    ("cum_length_m zero", _set(["route_segments", 0, "cum_length_m"], 0.0)),
    ("cum_length_m string", _set(["route_segments", 0, "cum_length_m"], "1000")),
    ("end_lat out of range", _set(["route_segments", 0, "end_lat"], 90.5)),
    ("end_lon out of range", _set(["route_segments", 0, "end_lon"], -180.5)),
    ("end_lat bool", _set(["route_segments", 0, "end_lat"], False)),
    ("end_lon null", _set(["route_segments", 0, "end_lon"], None)),
]


@pytest.mark.parametrize("label,mutate", CATALOG_ERRORS, ids=[c[0] for c in CATALOG_ERRORS])
def test_format_every_catalog_error_is_refused(label, mutate):
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.load_catalog(_mutate_catalog(mutate))
    assert caught.value.reason in ("bad_catalog", "bad_segment")


def test_format_catalog_with_integer_coordinates_is_read():
    """Contract 2 numbers may be written without a fraction."""
    doc = catalog_doc([(0.05, 0.05)])
    doc["route_segments"][0]["end_lat"] = 0
    doc["route_segments"][0]["end_lon"] = 0
    rec = oracle.town_record(oracle.load_catalog(to_bytes(doc)), areas())
    assert rec["segments"] == [seg(0, [SQUARE])]          # (0, 0) is SQUARE's south-west corner


def test_format_wrong_call_types_are_refused():
    with pytest.raises(oracle.TownOracleError):
        oracle.town_record(catalog_doc([(0.05, 0.05)]), areas())
    with pytest.raises(oracle.TownOracleError):
        oracle.towns_at(areas_doc(), 0.05, 0.05)
    for lat, lon in ((float("nan"), 0.0), (0.0, float("inf")), (91.0, 0.0), (True, 0.0), ("0", 0.0)):
        with pytest.raises(oracle.TownOracleError) as caught:
            oracle.towns_at(areas(), lat, lon)
        assert caught.value.reason == "bad_point"


# ================================================================ AC (2): import closure
ALLOWED_IMPORTS = {"__future__", "json", "math", "re", "sys", "pathlib", "typing",
                   "moto_copilot.contracts.freeze_manifest"}
PRODUCT_MODULES = ("routes", "routing", "sources", "pace", "validator", "planner", "ingest", "plan", "kb")


def _tree():
    return ast.parse(MODULE_PATH.read_text(encoding="utf-8"))


def test_ac2_imports_only_the_standard_library_and_freeze_manifest():
    imported = set()
    for node in ast.walk(_tree()):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "no relative import"
            imported.add(node.module)
    assert imported == ALLOWED_IMPORTS
    for name in imported - {"moto_copilot.contracts.freeze_manifest"}:
        assert name.split(".")[0] in sys.stdlib_module_names


def test_ac2_no_dynamic_import_and_no_product_module_name():
    tree = _tree()
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert names & {"__import__", "import_module", "importlib", "exec", "eval", "socket", "urllib",
                    "http", "subprocess", "os", "environ", "getenv", "logging", "getLogger"} == set()
    strings = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    assert not any(re.search(rf"moto_copilot\.{p}\b", s) for s in strings for p in PRODUCT_MODULES)


def test_ac2_fresh_isolated_import_loads_no_product_module():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"spec = importlib.util.spec_from_file_location('town_oracle', {str(MODULE_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print('\\n'.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic'"
        " or n in ('socket', 'urllib.request', 'http.client', 'logging'))))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    loaded = set(result.stdout.split())
    assert "moto_copilot.contracts.freeze_manifest" in loaded
    assert all(n == "moto_copilot" or n == "moto_copilot.contracts" or n.startswith("moto_copilot.contracts.")
               for n in loaded if n.startswith("moto_copilot"))
    assert not any(n == f"moto_copilot.{p}" or n.startswith(f"moto_copilot.{p}.") for n in loaded
                   for p in PRODUCT_MODULES)
    assert loaded & {"anthropic", "socket", "urllib.request", "http.client", "logging"} == set()


def test_ac2_no_identifier_of_wx1_is_used():
    """A coarse copy check: none of WX-1's public or private names appear in this script."""
    tree = _tree()
    names = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    wx1 = {"locate", "map_segments", "load_town_areas", "TownAreas", "TownArea", "SegmentArea", "SegmentTowns",
           "TownsError", "DENSIFY_M", "NEAREST_M", "ON_EDGE_M", "_inside", "_distance", "_locate", "_margins",
           "_between", "_test_points", "_check_ring", "_check_town", "_check_source", "matches"}
    assert names & wx1 == set()


# ================================================================ AC (3): no coordinate, determinism
MARK_LAT, MARK_LON = 0.0271828, 0.0314159       # inside SQUARE, distinctive digits


def _coordinate_forms(value: float) -> set:
    """The ways a coordinate could be written: repr and 6 to 4 decimals."""
    return {repr(value), f"{value:.6f}", f"{value:.5f}", f"{value:.4f}"}


def test_ac3_the_record_has_no_coordinate():
    ends = [(MARK_LAT, MARK_LON), (0.0567891, 0.1543217), (0.0123457, 0.0765432)]   # SQUARE, EAST, SQUARE
    text = oracle.town_record_text(oracle.town_record(catalog(ends), areas()))
    assert [e["towns"] for e in json.loads(text)["segments"]] == [[SQUARE], [SQUARE, EAST], [SQUARE, EAST]]
    for lat, lon in ends:
        for form in _coordinate_forms(lat) | _coordinate_forms(lon):
            assert form not in text
    keys = set()

    def walk(value):
        if isinstance(value, dict):
            for k, v in value.items():
                keys.add(k)
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
    walk(json.loads(text))
    assert keys & bank.FORBIDDEN_KEYS == set()
    assert keys == set(oracle.RECORD_KEYS) | set(oracle.SEGMENT_KEYS)


def test_ac3_errors_and_reprs_have_no_coordinate():
    messages = []
    bad_areas = areas_doc()
    bad_areas["towns"][0]["polygons"][0][0][1] = [MARK_LON, 95.0]
    bad_ring = areas_doc()
    bad_ring["towns"][0]["polygons"][0][0][0] = [MARK_LON, MARK_LAT]     # first point differs from last
    bad_hole = areas_doc()
    bad_hole["towns"][3]["polygons"][0][1][4] = [MARK_LON, MARK_LAT]     # last point differs from first
    bad_code = areas_doc()
    bad_code["towns"][0]["town_code"] = "9990001"
    for raw, reason in ((to_bytes(bad_areas), "bad_point"), (to_bytes(bad_ring), "ring_not_closed"),
                        (to_bytes(bad_hole), "ring_not_closed"), (to_bytes(bad_code), "bad_town_code")):
        with pytest.raises(oracle.TownOracleError) as caught:
            oracle.load_areas(raw)
        assert caught.value.reason == reason
        messages.append(str(caught.value))
    bad_catalog = catalog_doc([(MARK_LAT, MARK_LON), (MARK_LAT, 200.0)])
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.load_catalog(to_bytes(bad_catalog))
    messages.append(str(caught.value))
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.towns_at(areas(), 95.0, MARK_LON)
    messages.append(str(caught.value))
    c = catalog([(MARK_LAT, MARK_LON)])
    a = areas()
    messages += [repr(c), str(c), repr(a), repr(a.towns[0])]
    for message in messages:
        for form in _coordinate_forms(MARK_LAT) | _coordinate_forms(MARK_LON) | {"95.0", "200.0"}:
            assert form not in message
        assert "測試" not in message and SQUARE not in message and "9990001" not in message


def test_ac3_the_same_input_twice_gives_the_same_bytes():
    raw_catalog, raw_areas = to_bytes(catalog_doc(ROUTE_ENDS)), to_bytes(areas_doc())
    first = oracle.town_record_text(oracle.town_record(oracle.load_catalog(raw_catalog), oracle.load_areas(raw_areas)))
    second = oracle.town_record_text(oracle.town_record(oracle.load_catalog(raw_catalog), oracle.load_areas(raw_areas)))
    assert first.encode("utf-8") == second.encode("utf-8")
    assert first.endswith("\n") and "\r" not in first
    record = json.loads(first)
    assert record["catalog_sha256"] == oracle.rule_b_sha256(raw_catalog)
    assert record["areas_sha256"] == oracle.rule_b_sha256(raw_areas)


def test_ac3_written_file_is_the_text_and_is_never_overwritten(tmp_path):
    record = oracle.town_record(catalog(ROUTE_ENDS), areas())
    name, sha256 = oracle.write_town_record(tmp_path, record)
    assert name == f"town-record-{R1}.json"
    data = (tmp_path / name).read_bytes()
    assert data == oracle.town_record_text(record).encode("utf-8")
    assert sha256 == oracle.rule_b_sha256(data)
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.write_town_record(tmp_path, record)
    assert caught.value.reason == "exists"
    assert (tmp_path / name).read_bytes() == data
    with pytest.raises(oracle.TownOracleError) as caught:
        oracle.write_town_record(tmp_path / "missing-directory", record)
    assert caught.value.reason == "unwritable"


def test_ac3_record_text_refuses_a_changed_shape():
    record = oracle.town_record(catalog([(0.05, 0.05)]), areas())
    record["segments"][0]["end_lat"] = 0.05
    with pytest.raises(oracle.TownOracleError):
        oracle.town_record_text(record)
    record = oracle.town_record(catalog([(0.05, 0.05)]), areas())
    record["lat"] = 0.05
    with pytest.raises(oracle.TownOracleError):
        oracle.town_record_text(record)


# ================================================================ AC (4): TI-E2-TOWN-FMT
def test_ac4_constants_are_the_bank_values():
    assert oracle.TOWN_NULL_REASONS == bank.TOWN_NULL_REASONS
    assert oracle.TOWN_RECORD_KEYS == bank.TOWN_RECORD_KEYS
    assert oracle.MANUAL_CHECKS == bank.MANUAL_CHECKS
    assert oracle.OUTSIDE_BOUNDARIES in bank.TOWN_NULL_REASONS
    assert set(oracle.SEGMENT_KEYS) == set(bank.RULE3_SEGMENT_KEYS) - {"after_turnaround"}


def test_ac4_every_code_in_a_record_is_8_digits_and_a_bank_town_code():
    record = oracle.town_record(catalog(ROUTE_ENDS), areas())
    codes = {code for s in record["segments"] for code in (s["towns"] or ())}
    assert codes == {SQUARE, EAST, U_TOWN, RING, MULTI}
    assert all(re.fullmatch(r"[0-9]{8}", code) for code in codes)
    assert all(bank._matches(bank._TOWN_CODE, code) for code in codes)


def test_ac4_record_segments_fit_the_bank_rule3_table():
    """The record's segments, with W-E2-BANK's own `after_turnaround` and forecast added, pass
    bank.py's rule3_table check (CL-E2-7 (b) included)."""
    record = oracle.town_record(catalog(ROUTE_ENDS), areas())
    segments = [{**s, "after_turnaround": False} for s in record["segments"]]
    codes = sorted({code for s in segments for code in (s["towns"] or ())})
    forecast = {code: [{"start": "2026-12-07T06:00:00+08:00", "end": "2026-12-07T09:00:00+08:00", "pop": 10}]
                for code in codes}
    assert bank._rule3_table_violations("t", {"segments": segments, "forecast": forecast}) == []


def test_ac4_town_record_ref_has_the_bank_shape():
    record = oracle.town_record(catalog(ROUTE_ENDS), areas())
    text = oracle.town_record_text(record)
    sha = oracle.rule_b_sha256(text.encode("utf-8"))
    ref = oracle.town_record_ref(oracle.town_record_file_name(R1), sha, "consistent")
    assert ref == {"file": f"town-record-{R1}.json", "sha256": sha, "manual_check": "consistent"}
    assert tuple(ref) == bank.TOWN_RECORD_KEYS
    assert bank._town_record_violations("ref", ref) == []


@pytest.mark.parametrize("args", [
    ("town-record-RS-0a1b2c3d4e.json", "a" * 64, "corrected"),       # section 3.7: never corrected
    ("town-record-RS-0a1b2c3d4e.json", "a" * 64, "checked"),
    ("town-record-RS-0a1b2c3d4e.json", "A" * 64, "consistent"),
    ("town-record-RS-0a1b2c3d4e.json", "a" * 63, "consistent"),
    ("../town-record-RS-0a1b2c3d4e.json", "a" * 64, "consistent"),
    ("catalog-RS-0a1b2c3d4e.json", "a" * 64, "consistent"),
    ("town-record-RS-0a1b2c3d4e.gpx", "a" * 64, "consistent"),
], ids=["corrected", "unknown-check", "upper-hex", "short-hash", "directory", "other-name", "gpx"])
def test_ac4_town_record_ref_refuses_bad_values(args):
    with pytest.raises(oracle.TownOracleError):
        oracle.town_record_ref(*args)


def test_ac4_file_name_is_town_record_route_id():
    assert oracle.town_record_file_name(R2) == "town-record-RS-5f6e7d8c9b.json"
    for bad in ("RS-0a1b", "rs-0a1b2c3d4e", None, "RS-0a1b2c3d4e/../x"):
        with pytest.raises(oracle.TownOracleError):
            oracle.town_record_file_name(bad)


# ================================================================ AC (5) and the command line
def _write_inputs(directory: Path, ends=ROUTE_ENDS):
    catalog_path = directory / f"catalog-{R1}.json"
    catalog_path.write_bytes(to_bytes(catalog_doc(list(ends))))
    areas_path = directory / "town-areas-synthetic.json"
    areas_path.write_bytes(to_bytes(areas_doc()))
    return catalog_path, areas_path, oracle.rule_b_sha256(areas_path.read_bytes())


def test_ac5_command_line_writes_the_record_and_prints_counts_only(tmp_path, capsys):
    catalog_path, areas_path, sha = _write_inputs(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    code = oracle.main(["--catalog", str(catalog_path), "--areas", str(areas_path), "--areas-sha256", sha,
                        "--out-dir", str(out)])
    captured = capsys.readouterr()
    assert code == 0 and captured.err == ""
    data = (out / f"town-record-{R1}.json").read_bytes()
    assert captured.out == (f"town-record-{R1}.json sha256={oracle.rule_b_sha256(data)} n_segments=11 "
                            "n_outside_boundaries=2 n_partially_unmapped=5 n_towns=5\n")
    assert json.loads(data)["segments"] == ROUTE_EXPECTED
    assert str(tmp_path) not in captured.out


@pytest.mark.parametrize("case", ["areas-sha", "catalog-name", "catalog-id", "exists", "missing-areas"])
def test_ac5_command_line_refusals(tmp_path, capsys, case):
    catalog_path, areas_path, sha = _write_inputs(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    if case == "areas-sha":
        sha = "0" * 64
    elif case == "catalog-name":
        catalog_path = catalog_path.rename(tmp_path / "route.json")
    elif case == "catalog-id":
        catalog_path = catalog_path.rename(tmp_path / f"catalog-{R2}.json")
    elif case == "exists":
        (out / f"town-record-{R1}.json").write_bytes(b"old")
    elif case == "missing-areas":
        areas_path = tmp_path / "absent.json"
    code = oracle.main(["--catalog", str(catalog_path), "--areas", str(areas_path), "--areas-sha256", sha,
                        "--out-dir", str(out)])
    captured = capsys.readouterr()
    assert code == 2 and captured.out == ""
    assert captured.err.startswith("town_oracle: refused: ")
    assert str(tmp_path) not in captured.err
    if case == "exists":
        assert (out / f"town-record-{R1}.json").read_bytes() == b"old"
    else:
        assert not (out / f"town-record-{R1}.json").exists()


def test_ac5_the_module_reads_no_environment_and_opens_no_socket_while_running(tmp_path, monkeypatch, capsys):
    """Runtime check besides the AST check: os.environ access and sockets fail while it runs."""
    class NoEnvironment(dict):
        def __getitem__(self, key):
            raise AssertionError("environment read")

        def get(self, *args, **kwargs):
            raise AssertionError("environment read")
    monkeypatch.setattr(os, "environ", NoEnvironment())
    monkeypatch.setattr(os, "getenv", lambda *a, **k: (_ for _ in ()).throw(AssertionError("environment read")))
    catalog_path, areas_path, sha = _write_inputs(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    assert oracle.main(["--catalog", str(catalog_path), "--areas", str(areas_path), "--areas-sha256", sha,
                        "--out-dir", str(out)]) == 0
    capsys.readouterr()


@pytest.mark.parametrize("argv", [
    [],
    ["--catalog", "a", "--areas", "b", "--areas-sha256", "c"],
    ["--catalog", "a", "--areas", "b", "--areas-sha256", "c", "--out-dir", "d", "--extra", "e"],
    ["--catalog", "a", "--catalog", "b", "--areas-sha256", "c", "--out-dir", "d"],
    ["--catalog", "a", "--areas", "b", "--areas-sha256", "c", "--outdir", "d"],
    ["--catalog", "--areas", "b", "x", "--areas-sha256", "c", "--out-dir", "d"],
], ids=["none", "missing", "extra", "repeated", "misspelt", "value-is-option"])
def test_ac5_command_line_usage_errors(argv, capsys):
    assert oracle.main(argv) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err.startswith("town_oracle: refused: usage: ")
