"""SPEC-WX WX-2 (Issue #65): township boundary file conversion (`routes/boundary_import.py`).

All inputs are synthetic (SPEC-WX 6.0). The SHP, SHX and DBF bytes are built here with `struct` and
the ZIP with `zipfile`, in memory. The polygons are squares given in metres east and north of
0 deg N, 0 deg E (open ocean). The codes (`999xxxxx`) and names (`測試...`) are invented, and so are the
source strings. Nothing is taken from a real boundary file. No test opens a network connection; any
socket use fails.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import inspect
import io
import json
import math
import os
import socket
import struct
import subprocess
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

import pytest

from moto_copilot.routes import boundary_import as B
from moto_copilot.routes import towns as T
from moto_copilot.routes.boundary_import import BoundaryImportError, convert_boundaries, parse_polygon_shp
from moto_copilot.routes.towns import load_town_areas, locate

R = 6_371_000.0
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
MODULE_PY = Path(B.__file__)

STEM = "TOWN_MOI_1234567"
OTHER = "Other_Layer"
# Invented source strings (with full-width characters, as the real ones have; not the real values).
SOURCE = {"dataset": "測試資料集（合成，SYNTHETIC）", "resource_url": "https://example.invalid/測試/boundary.zip",
          "license": "測試授權－第0版（SYNTHETIC）"}
RETRIEVED = date(2031, 2, 3)
# The ESRI WKT form of a geographic TWD97 system in degrees (the form CL-WX-4 (2) describes).
PRJ = (b'GEOGCS["GCS_TWD97[2020]",DATUM["D_TWD_1997",SPHEROID["GRS_1980",6378137.0,298.257222101]],'
       b'PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]')
PRJ_TM2 = (b'PROJCS["TWD_1997_TM_Taiwan",GEOGCS["GCS_TWD_1997",DATUM["D_TWD_1997",SPHEROID["GRS_1980",'
           b'6378137.0,298.257222101]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]],'
           b'PROJECTION["Transverse_Mercator"],UNIT["Meter",1.0]]')
# The same field list as the real table (names, types, widths); the values used are invented.
FIELDS = (("TOWNID", "C", 8), ("TOWNCODE", "C", 12), ("COUNTYNAME", "C", 12), ("TOWNNAME", "C", 12),
          ("TOWNENG", "C", 39), ("COUNTYID", "C", 3), ("COUNTYCODE", "C", 8))


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Any socket use in this module fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- synthetic geometry ---------------------------------------------------------------------------

def lon_of(x_m: float) -> float:
    return math.degrees(x_m / R)


def lat_of(y_m: float) -> float:
    return math.degrees(y_m / R)


def pt(x_m: float, y_m: float) -> tuple[float, float]:
    """(longitude, latitude) of a point x metres east and y metres north of 0 deg N, 0 deg E."""
    return (lon_of(x_m), lat_of(y_m))


def square(x0, y0, x1, y1, clockwise=True):
    """A closed square ring; clockwise is an outer ring in a Shapefile, counter-clockwise a hole."""
    corners = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)] if clockwise else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ring = [pt(x, y) for x, y in corners]
    return ring + [ring[0]]


def ring_m(points_m):
    ring = [pt(x, y) for x, y in points_m]
    return ring + [ring[0]]


# --- synthetic Shapefile bytes (struct) ----------------------------------------------------------

def polygon_content(rings, shape_type=5) -> bytes:
    points = [p for ring in rings for p in ring]
    parts, start = [], 0
    for ring in rings:
        parts.append(start)
        start += len(ring)
    xs, ys = [p[0] for p in points] or [0.0], [p[1] for p in points] or [0.0]
    flat = [v for p in points for v in p]
    return (struct.pack("<i4d2i", shape_type, min(xs), min(ys), max(xs), max(ys), len(rings), len(points))
            + struct.pack(f"<{len(parts)}i", *parts) + struct.pack(f"<{len(flat)}d", *flat))


def file_header(length_bytes: int, shape_type=5, code=9994, version=1000) -> bytes:
    return (struct.pack(">7i", code, 0, 0, 0, 0, 0, length_bytes // 2) + struct.pack("<2i", version, shape_type)
            + struct.pack("<8d", 0, 0, 0, 0, 0, 0, 0, 0))


def shp_and_shx(contents, shape_type=5) -> tuple[bytes, bytes]:
    body, index, offset = b"", [], 50
    for number, content in enumerate(contents, 1):
        record = struct.pack(">2i", number, len(content) // 2) + content
        index.append((offset, len(content) // 2))
        offset += len(record) // 2
        body += record
    shp = file_header(100 + len(body), shape_type) + body
    shx = file_header(100 + 8 * len(index), shape_type) + b"".join(struct.pack(">2i", o, n) for o, n in index)
    return shp, shx


def dbf(rows, fields=FIELDS, version=0x03, eof=True, flags=None) -> bytes:
    """A dBASE III table. `rows` are dicts of field name -> value (str or bytes); missing values are blank."""
    record_len = 1 + sum(width for _, _, width in fields)
    out = struct.pack("<4BIHH20x", version, 131, 2, 3, len(rows), 32 + 32 * len(fields) + 1, record_len)
    for name, ftype, width in fields:
        out += name.encode("ascii").ljust(11, b"\x00") + ftype.encode("ascii") + b"\x00" * 4 + bytes([width, 0]) \
            + b"\x00" * 14
    out += b"\x0d"
    for i, row in enumerate(rows):
        out += (flags[i] if flags else b" ")
        for name, _, width in fields:
            value = row.get(name, b"")
            raw = value if isinstance(value, bytes) else value.encode("utf-8")
            assert len(raw) <= width, (name, raw)
            out += raw.ljust(width, b" ")
    return out + (b"\x1a" if eof else b"")


def row(town_code, town_name, county_code, county_name, **extra):
    return {"TOWNID": "Z99", "TOWNCODE": town_code, "TOWNNAME": town_name, "COUNTYCODE": county_code,
            "COUNTYNAME": county_name, "TOWNENG": "Synthetic Town", "COUNTYID": "Z", **extra}


def layer(stem, records, rows, *, prj=PRJ, cpg=b"UTF-8", fields=FIELDS, shape_type=5, cpg_ext="CPG",
          drop=(), dbf_bytes=None) -> list[tuple[str, bytes]]:
    shp, shx = shp_and_shx([polygon_content(rings, shape_type) for rings in records], shape_type)
    members = {"shp": shp, "shx": shx, "dbf": dbf(rows, fields) if dbf_bytes is None else dbf_bytes,
               "prj": prj, cpg_ext: cpg}
    return [(f"{stem}.{ext}", data) for ext, data in members.items() if ext.lower() not in drop]


def make_zip(members, compression=zipfile.ZIP_STORED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in members:
            info = zipfile.ZipInfo(name, date_time=(2030, 1, 1, 0, 0, 0))
            info.compress_type = compression
            archive.writestr(info, data)
    return buffer.getvalue()


def rename_raw(zip_bytes: bytes, placeholder: str, raw_name: bytes) -> bytes:
    """Replace a member's stored name by raw bytes of the same length (the flags are unchanged), so names
    that `zipfile` would not write (a backslash on Windows, a NUL, cp950 bytes without the UTF-8 flag)
    can be tested."""
    old = placeholder.encode("ascii")
    assert len(old) == len(raw_name) and zip_bytes.count(old) == 2  # local header and central directory
    return zip_bytes.replace(old, raw_name)


def corrupt(zip_bytes: bytes, payload: bytes) -> bytes:
    """Change a stored member's data so that reading it fails its CRC check."""
    assert zip_bytes.count(payload) == 1
    return zip_bytes.replace(payload, bytes(b ^ 0xFF for b in payload))


def convert(zip_bytes, **overrides):
    return convert_boundaries(zip_bytes, **{"retrieved": RETRIEVED, **SOURCE, **overrides})


def reason_of(zip_bytes, **overrides) -> str:
    with pytest.raises(BoundaryImportError) as info:
        convert(zip_bytes, **overrides)
    return info.value.reason


# --- the AC(1) archive ------------------------------------------------------------------------------
# Town A (99901001): a 2000 m square with a 600 m square hole. Town B (99901002): a 1000 m square east of
# A (sharing part of A's east edge) and a 500 m island square to the north-east. County 99901 for both.

A_OUTER = square(0, 0, 2000, 2000)
A_HOLE = square(700, 700, 1300, 1300, clockwise=False)
B_MAIN = square(2000, 0, 3000, 1000)
B_ISLAND = square(5000, 5000, 5500, 5500)
ROW_A = row("99901001", "測試甲鎮", "99901", "測試縣")
ROW_B = row("99901002", "測試乙鄉", "99901", "測試縣")
# The ignored layer covers (4000 m, 4000 m), where the main layer has no township within 200 m.
OTHER_ROW = row("99999999", "測試他區", "99999", "測試他縣")
OTHER_RINGS = [square(3700, 3700, 4300, 4300)]


def base_members(records=None, rows=None, **layer_kw):
    records = [[B_MAIN, B_ISLAND], [A_OUTER, A_HOLE]] if records is None else records  # B first: not sorted
    rows = [ROW_B, ROW_A] if rows is None else rows
    return layer(STEM, records, rows, **layer_kw)


def base_zip(**layer_kw) -> bytes:
    return make_zip(base_members(**layer_kw))


def gallery_zip() -> bytes:
    """The AC(1) archive with everything the real ZIP also has: another layer, `.sbn`, `.shp.xml`, metadata
    and a member whose name is cp950 bytes without the UTF-8 flag. None of those may be read: their data is
    corrupted, so reading any of them fails."""
    other = layer(OTHER, [OTHER_RINGS], [OTHER_ROW], prj=PRJ + b"\n\n", cpg=b"UTF-8\n\n")
    members = base_members() + other
    members += [(f"{STEM}.sbn", b"JUNK-SBN-PAYLOAD"), (f"{STEM}.shp.xml", b"JUNK-XML-PAYLOAD"),
                ("metadata.xml", b"JUNK-META-PAYLOAD"), ("Xxxxxxxx.xlsx", b"JUNK-XLSX-PAYLOAD")]
    raw = make_zip(members)
    raw = rename_raw(raw, "Xxxxxxxx.xlsx", "測試清單.xlsx".encode("cp950")[:8] + b".xlsx")
    for payload in (b"JUNK-SBN-PAYLOAD", b"JUNK-XML-PAYLOAD", b"JUNK-META-PAYLOAD", b"JUNK-XLSX-PAYLOAD"):
        raw = corrupt(raw, payload)
    for _name, data in other:  # every member of the other layer
        raw = corrupt(raw, data)
    return raw


def as_lists(ring):
    return [[lon, lat] for lon, lat in ring]


# =================================================================== AC(1): convert, then read with WX-1

def test_ac1_the_gallery_converts_to_the_hand_written_snapshot():
    raw = gallery_zip()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:  # the test archive really holds unreadable members
        assert any(not info.filename.isascii() for info in archive.infolist())
        with pytest.raises(zipfile.BadZipFile):
            archive.read(f"{STEM}.sbn")
        with pytest.raises(zipfile.BadZipFile):
            archive.read(f"{OTHER}.shp")
    out = convert(raw)
    assert out.endswith(b"\n") and not out.endswith(b"\n\n")
    document = json.loads(out.decode("utf-8"))
    assert document == {
        "format": "moto-town-areas/1",
        "source": {**SOURCE, "raw_sha256": hashlib.sha256(raw).hexdigest(), "retrieved": "2031-02-03",
                   "layer": STEM, "ignored_layers": [OTHER]},
        "towns": [
            {"town_code": "99901001", "town_name": "測試甲鎮", "county_code": "99901", "county_name": "測試縣",
             "polygons": [[as_lists(A_OUTER), as_lists(A_HOLE)]]},
            {"town_code": "99901002", "town_name": "測試乙鄉", "county_code": "99901", "county_name": "測試縣",
             "polygons": [[as_lists(B_MAIN)], [as_lists(B_ISLAND)]]},
        ],
    }
    assert B.TOWN_AREAS_FORMAT == T.TOWN_AREAS_FORMAT


LOCATE_CASES = [  # (x m, y m, expected codes), worked out by hand from the squares above
    (1000, 300, ("99901001",)),               # in A, outside the hole
    (300, 1700, ("99901001",)),               # in A, near its north-west corner
    (1000, 1000, ()),                         # the hole's centre: 300 m from A's boundary -> unmapped
    (1000, 850, ("99901001",)),               # in the hole, 150 m from its edge -> nearest is A
    (700, 1000, ("99901001",)),               # on the hole's edge
    (2000, 500, ("99901001", "99901002")),    # on the shared edge
    (2500, 500, ("99901002",)),               # in B's main square
    (2000, 1500, ("99901001",)),              # on A's east edge north of B
    (2100, 1150, ("99901001",)),              # in neither: A's east edge is 100 m away, B's north edge 150 m
    (2500, 1100, ("99901002",)),              # in neither: B's north edge is 100 m away, A's east edge 500 m
    (5250, 5250, ("99901002",)),              # in B's island
    (5250, 4900, ("99901002",)),              # 100 m south of the island
    (4000, 4000, ()),                         # where only the ignored layer has a polygon -> unmapped
    (5250, 4700, ()),                         # 300 m south of the island -> unmapped
]


@pytest.mark.parametrize("x,y,expected", LOCATE_CASES)
def test_ac1_locate_on_the_converted_snapshot_matches_the_hand_calculation(x, y, expected):
    areas = load_town_areas(convert(gallery_zip()))
    lon, lat = pt(x, y)
    assert locate(areas, lat, lon) == expected


def test_ac1_the_snapshot_reads_with_wx1_and_keeps_the_rings():
    raw = gallery_zip()
    out = convert(raw)
    areas = load_town_areas(out)
    assert areas.version == hashlib.sha256(out).hexdigest()
    assert [t.town_code for t in areas.towns] == ["99901001", "99901002"]
    assert [len(t.polygons) for t in areas.towns] == [1, 2]
    assert [len(p) for p in areas.towns[0].polygons] == [2]  # outer ring and its hole
    assert dict(areas.source) == {**SOURCE, "raw_sha256": hashlib.sha256(raw).hexdigest(),
                                  "retrieved": "2031-02-03", "layer": STEM, "ignored_layers": (OTHER,)}
    assert areas.county_of("99901002") == "99901"


def test_ac1_a_hole_listed_before_its_outer_ring_still_follows_it():
    raw = base_zip(records=[[B_MAIN, B_ISLAND], [A_HOLE, A_OUTER]])
    document = json.loads(convert(raw))
    assert document["towns"][0]["polygons"] == [[as_lists(A_OUTER), as_lists(A_HOLE)]]


def test_ac1_an_island_in_a_lake_with_its_own_hole():
    """Outer 0..4000, a lake 1000..3000 in it, an island 1500..2500 in the lake, a pond 1900..2100 in the
    island: two polygons, each hole with the smallest outer ring that contains it."""
    outer, lake = square(0, 0, 4000, 4000), square(1000, 1000, 3000, 3000, clockwise=False)
    island, pond = square(1500, 1500, 2500, 2500), square(1900, 1900, 2100, 2100, clockwise=False)
    far = [square(20000, 0, 21000, 1000)]
    raw = base_zip(records=[far, [pond, island, lake, outer]], rows=[ROW_B, ROW_A])
    town = json.loads(convert(raw))["towns"][0]
    assert town["polygons"] == [[as_lists(island), as_lists(pond)], [as_lists(outer), as_lists(lake)]]
    polygons = load_town_areas(convert(raw)).towns[0].polygons
    for (x, y), land in (((500, 2000), True), ((1250, 2000), False), ((1700, 2000), True), ((2000, 2000), False),
                         ((3500, 3500), True)):
        lon, lat = pt(x, y)
        assert any(T._inside(polygon, lon, lat) for polygon in polygons) is land, (x, y)


def test_ac1_holes_that_touch_their_outer_ring_or_an_island_are_assigned_correctly():
    """A lake that shares a vertex with the west edge of its outer ring, an island inside the lake, and a
    second island that shares the lake's north vertex."""
    outer = square(0, 0, 4000, 4000)
    lake = ring_m([(0, 2000), (2000, 1000), (3000, 2000), (2000, 3000)])            # counter-clockwise
    island = ring_m([(1000, 2000), (2000, 2500), (2500, 2000), (2000, 1500)])       # clockwise
    touching_island = ring_m([(2000, 3000), (2300, 2400), (1700, 2400)])            # clockwise
    assert B._signed_area2(lake) > 0 and B._signed_area2(island) < 0 and B._signed_area2(touching_island) < 0
    far = [square(20000, 0, 21000, 1000)]
    raw = base_zip(records=[far, [outer, lake, island, touching_island]])
    town = json.loads(convert(raw))["towns"][0]
    assert town["polygons"] == [[as_lists(outer), as_lists(lake)], [as_lists(island)], [as_lists(touching_island)]]
    # the same lake given before the outer ring, and the island before the lake
    raw = base_zip(records=[far, [touching_island, island, lake, outer]])
    town = json.loads(convert(raw))["towns"][0]
    assert town["polygons"] == [[as_lists(touching_island)], [as_lists(island)], [as_lists(outer), as_lists(lake)]]


def test_ac1_parse_polygon_shp_gives_the_rings_in_file_order():
    shp, _ = shp_and_shx([polygon_content([B_MAIN, B_ISLAND]), polygon_content([A_HOLE, A_OUTER])])
    records = parse_polygon_shp(shp)
    assert records == ((tuple(B_MAIN), tuple(B_ISLAND)), (tuple(A_HOLE), tuple(A_OUTER)))
    assert all(type(v) is float for record in records for ring in record for p in ring for v in p)
    with pytest.raises(TypeError):
        parse_polygon_shp(bytearray(shp))
    with pytest.raises(BoundaryImportError) as info:
        parse_polygon_shp(shp[:-1])
    assert info.value.reason == "shp_header"


def test_ac1_accepted_variants_of_the_cpg_prj_dbf_and_extensions():
    variants = [
        dict(cpg=b"utf-8\r\n"), dict(cpg=b" Utf-8 "), dict(cpg=b"UTF-8", cpg_ext="cpg"),
        dict(prj=PRJ + b"\n"), dict(prj=PRJ.replace(b"GCS_TWD97[2020]", b"GCS_TWD97")),
    ]
    reference = convert(base_zip())
    for kw in variants:
        assert convert(base_zip(**kw)) == convert(base_zip(**kw)), kw
        document = json.loads(convert(base_zip(**kw)))
        assert document["towns"] == json.loads(reference)["towns"], kw
    no_eof = make_zip([(n, d) if not n.endswith(".dbf") else (n, d[:-1]) for n, d in base_members()])
    assert json.loads(convert(no_eof))["towns"] == json.loads(reference)["towns"]
    mixed = make_zip([(n.replace(".shp", ".Shp").replace(".shx", ".SHX").replace(".dbf", ".DBF"), d)
                      for n, d in base_members()])
    assert json.loads(convert(mixed))["towns"] == json.loads(reference)["towns"]
    deflated = make_zip(base_members(), compression=zipfile.ZIP_DEFLATED)
    assert json.loads(convert(deflated))["towns"] == json.loads(reference)["towns"]


def test_ac1_only_the_padding_is_removed_from_dbf_values():
    """CL-WX-2 (2): trailing spaces and NULs are removed; nothing else is normalised."""
    nul_padded = row("99901001", "測試甲鎮", "99901", "測試縣")
    nul_padded["TOWNCODE"] = b"99901001\x00\x00\x00\x00"
    spaced_name = row("99901002", " 測試 乙", "99901", "測試縣")
    document = json.loads(convert(base_zip(rows=[spaced_name, nul_padded])))
    assert [t["town_code"] for t in document["towns"]] == ["99901001", "99901002"]
    assert document["towns"][1]["town_name"] == " 測試 乙"  # leading and inner spaces are kept


def test_ac1_ignored_layers_are_listed_sorted_and_never_read():
    members = base_members()
    members += layer("Zeta_Layer", [OTHER_RINGS], [OTHER_ROW])
    members += [("Alpha_Layer.SHP", b"ALPHA-PAYLOAD-NOT-A-SHAPEFILE"), ("Only_Prj.prj", PRJ),
                ("測試圖層.shp", b"NON-ASCII-PAYLOAD"), ("Zeta_Layer.sbn", b"X")]
    raw = corrupt(corrupt(make_zip(members), b"ALPHA-PAYLOAD-NOT-A-SHAPEFILE"), b"NON-ASCII-PAYLOAD")
    document = json.loads(convert(raw))
    assert document["source"]["ignored_layers"] == ["Alpha_Layer", "Zeta_Layer"]
    assert document["source"]["layer"] == STEM
    assert json.loads(convert(base_zip()))["source"]["ignored_layers"] == []


# =================================================================== AC(2): every rejection

def _with(members, name, data):
    return [(n, data if n == name else d) for n, d in members]


def _without(members, suffix):
    return [(n, d) for n, d in members if not n.endswith(suffix)]


def _set_shp(members, shp=None, shx=None):
    out = []
    for n, d in members:
        if n == f"{STEM}.shp" and shp is not None:
            d = shp
        if n == f"{STEM}.shx" and shx is not None:
            d = shx
        out.append((n, d))
    return out


def _records_zip(records, rows=None):
    rows = rows if rows is not None else [row(f"999010{i:02d}", f"測試{i}鎮", "99901", "測試縣")
                                          for i in range(1, len(records) + 1)]
    return make_zip(layer(STEM, records, rows))


GOOD_SHP, GOOD_SHX = shp_and_shx([polygon_content([B_MAIN, B_ISLAND]), polygon_content([A_OUTER, A_HOLE])])


def _patch(data: bytes, offset: int, fmt: str, *values) -> bytes:
    patched = bytearray(data)
    struct.pack_into(fmt, patched, offset, *values)
    return bytes(patched)


def _dbf_with_fields(fields, rows=None):
    rows = rows or [ROW_B, ROW_A]
    return make_zip(base_members(fields=fields, rows=rows))


def _drop_field(name):
    return tuple(f for f in FIELDS if f[0] != name)


def _rows_zip(*rows):
    rings = [[square(10000 * i, 0, 10000 * i + 1000, 1000)] for i in range(len(rows))]
    return make_zip(layer(STEM, rings, list(rows)))


SECOND_MAIN = layer("TOWN_MOI_7654321", [[A_OUTER]], [ROW_A])
# A clockwise U: a 3000 m square with a notch x 1000..2000, y 1000..3000 open to the north.
U_OUTER = ring_m([(0, 0), (0, 3000), (1000, 3000), (1000, 1000), (2000, 1000), (2000, 3000), (3000, 3000),
                  (3000, 0)])

REJECTIONS = {
    # unsafe member names (CL-WX-4 (3); the Ticket's first rejection)
    "absolute path": (lambda: make_zip(base_members() + [("/abs.txt", b"x")]), "unsafe_member_name"),
    "parent directory": (lambda: make_zip(base_members() + [("../up.txt", b"x")]), "unsafe_member_name"),
    "dot dot in a name": (lambda: make_zip(base_members() + [("a..b.txt", b"x")]), "unsafe_member_name"),
    "drive letter": (lambda: make_zip(base_members() + [("C:drive.txt", b"x")]), "unsafe_member_name"),
    "subdirectory": (lambda: make_zip(base_members() + [("sub/x.txt", b"x")]), "unsafe_member_name"),
    "directory entry": (lambda: make_zip(base_members() + [("sub/", b"")]), "unsafe_member_name"),
    "main layer in a subdirectory": (lambda: make_zip([(f"sub/{n}", d) for n, d in base_members()]),
                                     "unsafe_member_name"),
    "backslash": (lambda: rename_raw(make_zip(base_members() + [("a_b.txt", b"x")]), "a_b.txt", b"a\\b.txt"),
                  "unsafe_member_name"),
    "NUL in a name": (lambda: rename_raw(make_zip(base_members() + [("a_b.txt", b"x")]), "a_b.txt",
                                         b"a\x00b.txt"), "unsafe_member_name"),
    "unsafe non-ASCII name": (lambda: make_zip(base_members() + [("測試/x.txt", b"x")]), "unsafe_member_name"),
    # not a ZIP
    "not a ZIP": (lambda: b"this is not a zip archive", "not_zip"),
    "empty bytes": (lambda: b"", "not_zip"),
    "cut-off ZIP": (lambda: base_zip()[:-30], "not_zip"),
    # the main layer (CL-WX-1 (1))
    "no layer of the pattern": (lambda: make_zip(layer(OTHER, [OTHER_RINGS], [OTHER_ROW])), "no_main_layer"),
    "six digits": (lambda: make_zip(layer("TOWN_MOI_123456", [[A_OUTER]], [ROW_A])), "no_main_layer"),
    "eight digits": (lambda: make_zip(layer("TOWN_MOI_12345678", [[A_OUTER]], [ROW_A])), "no_main_layer"),
    "lower-case prefix": (lambda: make_zip(layer("town_moi_1234567", [[A_OUTER]], [ROW_A])), "no_main_layer"),
    "full-width digits": (lambda: make_zip(layer("TOWN_MOI_１２３４５６７", [[A_OUTER]], [ROW_A])), "no_main_layer"),
    "empty ZIP": (lambda: make_zip([]), "no_main_layer"),
    "two main layers": (lambda: make_zip(base_members() + SECOND_MAIN), "several_main_layers"),
    "a second main base name with only a .prj": (
        lambda: make_zip(base_members() + [("TOWN_MOI_7654321.prj", PRJ)]), "several_main_layers"),
    "missing .shp": (lambda: make_zip(_without(base_members(), ".shp")), "main_layer_members"),
    "missing .dbf": (lambda: make_zip(_without(base_members(), ".dbf")), "main_layer_members"),
    "missing .shx": (lambda: make_zip(_without(base_members(), ".shx")), "main_layer_members"),
    "missing .prj": (lambda: make_zip(_without(base_members(), ".prj")), "main_layer_members"),
    "missing .cpg": (lambda: make_zip(_without(base_members(), ".CPG")), "main_layer_members"),
    "two .shp members": (lambda: make_zip(base_members() + [(f"{STEM}.SHP", GOOD_SHP)]), "main_layer_members"),
    "a main member that cannot be read": (lambda: corrupt(base_zip(), GOOD_SHP[100:140]), "member_read"),
    # encoding (CL-WX-4 (1))
    "cpg is another encoding": (lambda: base_zip(cpg=b"CP950"), "encoding"),
    "cpg UTF8 without the hyphen": (lambda: base_zip(cpg=b"UTF8"), "encoding"),
    "cpg is empty": (lambda: base_zip(cpg=b""), "encoding"),
    "cpg is not ASCII": (lambda: base_zip(cpg="ＵＴＦ-8".encode("utf-8")), "encoding"),
    "cpg with a non-ASCII space": (lambda: base_zip(cpg="UTF-8　".encode("utf-8")), "encoding"),
    # coordinate system (CL-WX-4 (2))
    "projected TM2": (lambda: base_zip(prj=PRJ_TM2), "projection"),
    "prj that also has a PROJCS": (lambda: base_zip(prj=PRJ + b',PROJCS["TWD_1997_TM_Taiwan"]'), "projection"),
    "prj does not start with GEOGCS": (lambda: base_zip(prj=b" " + PRJ), "projection"),
    "prj unit is not Degree": (lambda: base_zip(prj=PRJ.replace(b'UNIT["Degree"', b'UNIT["Grad"')), "projection"),
    "prj datum is not TWD 1997": (lambda: base_zip(prj=PRJ.replace(b"D_TWD_1997", b"D_WGS_1984")), "projection"),
    "prj without a datum": (lambda: base_zip(prj=b'GEOGCS["X",UNIT["Degree",0.0174532925199433]]'), "projection"),
    "prj with two datums": (lambda: base_zip(prj=PRJ + b',DATUM["D_TWD_1997"'), "projection"),
    "prj is not ASCII": (lambda: base_zip(prj=PRJ.replace(b"GCS_TWD97", "測試".encode("utf-8"))), "projection"),
    "prj is empty": (lambda: base_zip(prj=b""), "projection"),
    # shape type 5
    "header and records are PolyLine": (lambda: base_zip(shape_type=3), "shape_type"),
    "a null shape record": (lambda: make_zip(_set_shp(base_members(), *shp_and_shx(
        [polygon_content([B_MAIN]), struct.pack("<i", 0)]))), "shape_type"),
    "a record is not a polygon": (lambda: make_zip(_set_shp(base_members(), *shp_and_shx(
        [polygon_content([B_MAIN]), polygon_content([A_OUTER], shape_type=3)]))), "shape_type"),
    "shx shape type differs": (lambda: make_zip(_set_shp(base_members(), shx=_patch(GOOD_SHX, 32, "<i", 3))),
                               "shape_type"),
    # .shp and .shx structure
    "shp file code": (lambda: make_zip(_set_shp(base_members(), shp=_patch(GOOD_SHP, 0, ">i", 9995))), "shp_header"),
    "shp version": (lambda: make_zip(_set_shp(base_members(), shp=_patch(GOOD_SHP, 28, "<i", 999))), "shp_header"),
    "shp length in the header": (lambda: make_zip(_set_shp(base_members(), shp=GOOD_SHP + b"\x00\x00")),
                                 "shp_header"),
    "shp shorter than a header": (lambda: make_zip(_set_shp(base_members(), shp=GOOD_SHP[:60])), "shp_header"),
    "shp record number": (lambda: make_zip(_set_shp(base_members(), shp=_patch(GOOD_SHP, 100, ">i", 2))),
                          "shp_record"),
    "shp record length": (lambda: make_zip(_set_shp(base_members(), shp=_patch(GOOD_SHP, 104, ">i", 10))),
                          "shp_record"),
    "shp record longer than the file": (lambda: make_zip(_set_shp(base_members(), shp=_patch(
        GOOD_SHP, 104, ">i", 10 ** 6))), "shp_record"),
    "shp parts do not start at 0": (lambda: make_zip(_set_shp(base_members(), shp=_patch(
        GOOD_SHP, 108 + 44, "<i", 1))), "shp_record"),
    "shp parts not increasing": (lambda: make_zip(_set_shp(base_members(), shp=_patch(
        GOOD_SHP, 108 + 48, "<i", 0))), "shp_record"),
    "shp number of points does not fit": (lambda: make_zip(_set_shp(base_members(), shp=_patch(
        GOOD_SHP, 108 + 40, "<i", 11))), "shp_record"),
    "shp no parts": (lambda: make_zip(_set_shp(base_members(), shp=_patch(GOOD_SHP, 108 + 36, "<i", 0))),
                     "shp_record"),
    "shx does not index the records": (lambda: make_zip(_set_shp(base_members(), shx=_patch(
        GOOD_SHX, 100, ">i", 51))), "shx"),
    "shx length in the header": (lambda: make_zip(_set_shp(base_members(), shx=GOOD_SHX + b"\x00" * 8)), "shx"),
    "shx with a broken entry size": (lambda: make_zip(_set_shp(base_members(), shx=_patch(
        GOOD_SHX[:-4], 24, ">i", (len(GOOD_SHX) - 4) // 2))), "shx"),
    # record counts (the Ticket: records and DBF do not match)
    "dbf has one row more": (lambda: make_zip(base_members(rows=[ROW_B, ROW_A, row("99901003", "測試丙", "99901",
                                                                                   "測試縣")])), "record_count"),
    "dbf has one row less": (lambda: make_zip(base_members(rows=[ROW_B])), "record_count"),
    "shx has one entry less": (lambda: make_zip(_set_shp(base_members(), shx=shp_and_shx(
        [polygon_content([B_MAIN, B_ISLAND])])[1])), "record_count"),
    "no records": (lambda: make_zip(layer(STEM, [], [])), "no_towns"),
    # .dbf structure
    "dbf version with memo": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", dbf([ROW_B, ROW_A],
                                                                                         version=0x83))),
                              "dbf_header"),
    "dbf without a terminator": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf",
                                                        dbf([ROW_B, ROW_A]).replace(b"\x0d", b"\x00", 1))),
                                 "dbf_header"),
    "dbf record length": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf",
                                                 _patch(dbf([ROW_B, ROW_A]), 10, "<H", 96))), "dbf_header"),
    "dbf with an extra byte": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", dbf([ROW_B, ROW_A]) + b"\x00")),
                               "dbf_header"),
    "dbf cut off": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", dbf([ROW_B, ROW_A])[:-20])), "dbf_header"),
    "dbf repeated field name": (lambda: _dbf_with_fields(FIELDS + (("TOWNCODE", "C", 8),)), "dbf_header"),
    "dbf with a non-ASCII field name": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", dbf(
        [ROW_B, ROW_A]).replace(b"TOWNID\x00", b"TOWN\xc3\xa9\x00", 1))), "dbf_header"),
    "dbf header shorter than its fields": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", _patch(
        dbf([ROW_B, ROW_A]), 8, "<H", 200))), "dbf_header"),
    # fields (CL-WX-2 (1))
    "no TOWNCODE": (lambda: _dbf_with_fields(_drop_field("TOWNCODE")), "field_missing"),
    "no TOWNNAME": (lambda: _dbf_with_fields(_drop_field("TOWNNAME")), "field_missing"),
    "no COUNTYCODE": (lambda: _dbf_with_fields(_drop_field("COUNTYCODE")), "field_missing"),
    "no COUNTYNAME": (lambda: _dbf_with_fields(_drop_field("COUNTYNAME")), "field_missing"),
    "only TOWNID and COUNTYID": (lambda: _dbf_with_fields((("TOWNID", "C", 8), ("COUNTYID", "C", 3)), rows=[
        {"TOWNID": "Z99", "COUNTYID": "Z"}] * 2), "field_missing"),
    "TOWNCODE is numeric": (lambda: _dbf_with_fields(tuple(("TOWNCODE", "N", 12) if f[0] == "TOWNCODE" else f
                                                           for f in FIELDS)), "field_type"),
    "a deleted record": (lambda: make_zip(_with(base_members(), f"{STEM}.dbf", dbf([ROW_B, ROW_A],
                                                                                   flags=[b" ", b"*"]))),
                         "dbf_record"),
    "a name that is not UTF-8": (lambda: _rows_zip(row("99901001", b"\xb4\xfa\xb8\xd5", "99901", "測試縣")),
                                 "text_encoding"),
    "a name cut inside a character": (lambda: _rows_zip(row("99901001", "測試甲鎮".encode("utf-8")[:11], "99901",
                                                            "測試縣")), "text_encoding"),
    # code syntax and names (CL-WX-2 (2))
    "town code of 7 digits": (lambda: _rows_zip(row("9990100", "測試甲", "99901", "測試縣")), "code_syntax"),
    "town code of 9 digits": (lambda: _rows_zip(row("999010011", "測試甲", "99901", "測試縣")), "code_syntax"),
    "town code with a letter": (lambda: _rows_zip(row("A9901001", "測試甲", "A9901", "測試縣")), "code_syntax"),
    "town code with a leading space": (lambda: _rows_zip(row(" 9990100", "測試甲", "99901", "測試縣")),
                                       "code_syntax"),
    "town code with full-width digits": (lambda: _rows_zip(row("9990100１", "測試甲", "99901", "測試縣")),
                                         "code_syntax"),
    "county code of 4 digits": (lambda: _rows_zip(row("99901001", "測試甲", "9990", "測試縣")), "code_syntax"),
    "county code of 8 digits": (lambda: _rows_zip(row("99901001", "測試甲", "99901000", "測試縣")), "code_syntax"),
    "town code not starting with the county code": (lambda: _rows_zip(row("99902001", "測試甲", "99901", "測試縣")),
                                                    "code_syntax"),
    "empty town code": (lambda: _rows_zip(row("", "測試甲", "99901", "測試縣")), "code_syntax"),
    "empty town name": (lambda: _rows_zip(row("99901001", "   ", "99901", "測試縣")), "name"),
    "empty county name": (lambda: _rows_zip(row("99901001", "測試甲", "99901", "")), "name"),
    "control character in a town name": (lambda: _rows_zip(row("99901001", "測試\t甲", "99901", "測試縣")), "name"),
    "control character in a county name": (lambda: _rows_zip(row("99901001", "測試甲", "99901", "測\x07縣")), "name"),
    "NUL inside a name": (lambda: _rows_zip(row("99901001", b"\xe6\xb8\xac\x00X", "99901", "測試縣")), "name"),
    "duplicate town code": (lambda: _rows_zip(row("99901001", "測試甲", "99901", "測試縣"),
                                              row("99901001", "測試乙", "99901", "測試縣")), "duplicate_town_code"),
    # coordinates
    "NaN longitude": (lambda: _records_zip([[[(math.nan, 0.0)] + square(0, 0, 10, 10)[1:-1] + [(math.nan, 0.0)]]]),
                      "non_finite"),
    "infinite latitude": (lambda: _records_zip([[square(0, 0, 10, 10)[:2] + [(0.0, math.inf)]
                                                 + square(0, 0, 10, 10)[3:]]]), "non_finite"),
    "negative infinity": (lambda: _records_zip([[square(0, 0, 10, 10)[:2] + [(-math.inf, 0.0)]
                                                 + square(0, 0, 10, 10)[3:]]]), "non_finite"),
    "longitude beyond 180": (lambda: _records_zip([[[(180.5, 0.0), (180.5, 1.0), (179.0, 1.0), (179.0, 0.0),
                                                     (180.5, 0.0)]]]), "coordinate_out_of_range"),
    "latitude beyond -90": (lambda: _records_zip([[[(0.0, -90.5), (0.0, -89.0), (1.0, -89.0), (1.0, -90.5),
                                                    (0.0, -90.5)]]]), "coordinate_out_of_range"),
    "a ring of 3 points": (lambda: _records_zip([[square(0, 0, 10, 10)[:2] + [square(0, 0, 10, 10)[0]]]]),
                           "ring_too_short"),
    "a ring not closed": (lambda: _records_zip([[square(0, 0, 10, 10)[:-1] + [pt(0, 1)]]]), "ring_not_closed"),
    "a hole not closed": (lambda: _records_zip([[A_OUTER, A_HOLE[:-1] + [pt(700, 701)]]]), "ring_not_closed"),
    # rings to polygons (DD-WX-11)
    "a ring with zero area": (lambda: _records_zip([[ring_m([(0, 0), (0, 100), (0, 200), (0, 300)])]]),
                              "degenerate_ring"),
    "only a counter-clockwise ring": (lambda: _records_zip([[square(0, 0, 100, 100, clockwise=False)]]),
                                      "no_outer_ring"),
    "a hole outside its outer ring": (lambda: _records_zip([[A_OUTER, square(3000, 3000, 3500, 3500,
                                                                             clockwise=False)]]), "hole_outside"),
    "a hole crossing its outer ring": (lambda: _records_zip([[A_OUTER, square(1500, 1500, 2500, 2500,
                                                                              clockwise=False)]]), "hole_outside"),
    "a hole with one vertex in the notch of a concave outer ring": (lambda: _records_zip([[U_OUTER, ring_m(
        [(500, 500), (2500, 500), (1500, 2000)])]]), "hole_outside"),
    "a polygon record longer than its parts and points": (lambda: make_zip(_set_shp(base_members(), *shp_and_shx(
        [polygon_content([B_MAIN, B_ISLAND]) + b"\x00" * 8, polygon_content([A_OUTER, A_HOLE])]))), "shp_record"),
    "a hole only on its outer ring": (lambda: _records_zip([[A_OUTER, square(0, 0, 2000, 2000,
                                                                             clockwise=False)]]), "hole_outside"),
    "a hole in two equal outer rings": (lambda: _records_zip([[A_OUTER, A_OUTER, A_HOLE]]), "hole_ambiguous"),
    "a clockwise ring inside an outer ring": (lambda: _records_zip([[A_OUTER, square(700, 700, 1300, 1300)]]),
                                              "overlapping_outer"),
    "an island in a lake drawn clockwise": (lambda: _records_zip([[square(0, 0, 4000, 4000),
                                                                   square(1000, 1000, 3000, 3000),
                                                                   square(1500, 1500, 2500, 2500)]]),
                                            "overlapping_outer"),
}


@pytest.mark.parametrize("name", ["", "/abs.shp", "\\abs.shp", "a\\b.shp", "a/b.shp", "../a.shp", "a..b.shp",
                                  "C:a.shp", "c:\\a.shp", "a\x00.shp", "sub/"])
def test_ac2_the_member_name_check_on_any_platform(name):
    """`zipfile` turns a stored backslash into `/` on Windows only; the check itself refuses both."""
    with pytest.raises(BoundaryImportError) as info:
        B._check_member_name(name)
    assert info.value.reason == "unsafe_member_name"


@pytest.mark.parametrize("name", ["TOWN_MOI_1234567.shp", "a.b.shp.xml", "測試清單.xlsx", "x"])
def test_ac2_safe_member_names_pass_the_check(name):
    B._check_member_name(name)


def test_ac2_known_limit_a_hole_is_checked_by_its_vertices():
    """Containment is decided by the hole's vertices (DD-WX-11 grouping, D-65-4). A hole whose vertices
    are all inside a concave outer ring but whose edge crosses the notch is not detected; valid Shapefile
    data cannot have one. This test records the limit so a change to it is seen."""
    hole = ring_m([(500, 500), (2500, 500), (2500, 2000), (500, 2000)])
    assert B._signed_area2(hole) > 0
    town = json.loads(convert(_records_zip([[U_OUTER, hole]])))["towns"][0]
    assert town["polygons"] == [[as_lists(U_OUTER), as_lists(hole)]]


@pytest.mark.parametrize("case", sorted(REJECTIONS))
def test_ac2_every_rejection(case):
    build, reason = REJECTIONS[case]
    raw = build()
    assert reason_of(raw) == reason


def test_ac2_rejection_gives_no_partial_result_and_keeps_nothing_between_calls():
    good = gallery_zip()
    first = convert(good)
    for case in ("two main layers", "duplicate town code", "a hole outside its outer ring", "projected TM2"):
        with pytest.raises(BoundaryImportError):
            convert(REJECTIONS[case][0]())
    assert convert(good) == first


def test_ac2_messages_carry_no_value_from_the_file():
    codes = ("99901001", "99902001", "9990100", "99901")
    names = ("測試甲", "測試乙", "測試\t甲")
    numbers = {repr(v) for ring in (A_OUTER, A_HOLE, B_MAIN, B_ISLAND) for p in ring for v in p}
    numbers |= {f"{v:.6f}" for ring in (A_OUTER, A_HOLE) for p in ring for v in p if v}
    for case, (build, _reason) in REJECTIONS.items():
        with pytest.raises(BoundaryImportError) as info:
            convert(build())
        text = str(info.value) + repr(info.value) + repr(info.value.args)
        assert info.value.reason in B.__dict__.values(), case
        for value in codes + names + (STEM, OTHER, "TOWN_MOI_7654321", "Alpha_Layer", "abs.txt", "a_b"):
            assert value not in text, (case, value)
        for value in numbers:
            assert value not in text, (case, value)


def test_ac2_wrong_argument_types_and_empty_strings_are_refused():
    raw = base_zip()
    for kw in ({"retrieved": datetime(2031, 2, 3)}, {"retrieved": "2031-02-03"}, {"retrieved": None},
               {"dataset": None}, {"resource_url": b"https://example.invalid/"}, {"license": 1}):
        with pytest.raises(TypeError):
            convert(raw, **kw)
    for kw in ({"dataset": ""}, {"resource_url": ""}, {"license": ""}, {"license": "bad\ud800"}):
        with pytest.raises(BoundaryImportError) as info:
            convert(raw, **kw)
        assert info.value.reason == "argument"
    for value in (bytearray(raw), memoryview(raw), None):
        with pytest.raises(TypeError):
            convert(value)
    with pytest.raises(TypeError):
        convert_boundaries(raw, RETRIEVED, SOURCE["dataset"], SOURCE["resource_url"], SOURCE["license"])
    parameters = inspect.signature(convert_boundaries).parameters
    assert [p for p in parameters] == ["zip_bytes", "retrieved", "dataset", "resource_url", "license"]
    for name in ("retrieved", "dataset", "resource_url", "license"):  # no default source or licence
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
        assert parameters[name].default is inspect.Parameter.empty


def test_ac2_the_settings_are_the_contract_values():
    assert B.MAIN_LAYER_PATTERN.pattern == "TOWN_MOI_[0-9]{7}"
    fields = (B.TOWN_CODE_FIELD, B.TOWN_NAME_FIELD, B.COUNTY_CODE_FIELD, B.COUNTY_NAME_FIELD)
    assert fields == ("TOWNCODE", "TOWNNAME", "COUNTYCODE", "COUNTYNAME")
    assert B.SHAPEFILE_EXTENSIONS == ("shp", "shx", "dbf", "prj", "cpg")
    assert B._TOWN_CODE.pattern == "[0-9]{8}" and B._COUNTY_CODE.pattern == "[0-9]{5}"
    tree = ast.parse(MODULE_PY.read_text(encoding="utf-8"))
    constants = {node.value for node in ast.walk(tree)
                 if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    assert not constants & {"TOWNID", "COUNTYID", "TOWNENG"}  # CL-WX-2 (1): not used


# =================================================================== AC(3): determinism

def test_ac3_the_same_input_twice_gives_the_same_bytes():
    raw = gallery_zip()
    assert convert(raw) == convert(raw)
    assert hashlib.sha256(convert(raw)).hexdigest() == load_town_areas(convert(raw)).version


def test_ac3_member_order_and_record_order_do_not_change_the_towns():
    reference = convert(base_zip())
    reversed_members = make_zip(list(reversed(base_members())))
    reordered = make_zip(base_members(records=[[A_OUTER, A_HOLE], [B_MAIN, B_ISLAND]], rows=[ROW_A, ROW_B]))
    for raw in (reversed_members, reordered):
        out = json.loads(convert(raw))
        assert out["towns"] == json.loads(reference)["towns"]
        assert out["source"]["raw_sha256"] == hashlib.sha256(raw).hexdigest()  # only the ZIP's hash differs
    assert convert(reversed_members) != reference  # because raw_sha256 is the hash of the given bytes


def test_ac3_the_output_form_is_fixed():
    out = convert(base_zip())
    text = out.decode("utf-8")
    assert "\r" not in text and text.count("\n") == 1 and ": " not in text and ", " not in text
    document = json.loads(text)
    assert text == json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    assert "測試甲鎮" in text  # names written as UTF-8, not escaped
    for town in document["towns"]:
        for polygon in town["polygons"]:
            for ring in polygon:
                assert all(type(v) is float for p in ring for v in p)
    # a coordinate that is an integer in degrees is still written as a JSON float (WX-1 accepts floats only)
    whole = make_zip(layer(STEM, [[[(120.0, 23.0), (120.0, 24.0), (121.0, 24.0), (121.0, 23.0), (120.0, 23.0)]]],
                           [ROW_A]))
    assert "[120.0,23.0]" in convert(whole).decode("utf-8")
    load_town_areas(convert(whole))


def test_ac3_only_the_given_source_changes_the_source():
    raw = base_zip()
    a = json.loads(convert(raw))
    b = json.loads(convert(raw, retrieved=date(2031, 2, 4), license="其他授權（SYNTHETIC）"))
    assert a["towns"] == b["towns"]
    assert b["source"]["retrieved"] == "2031-02-04" and b["source"]["license"] == "其他授權（SYNTHETIC）"


# =================================================================== AC(4): no network, environment or file

def test_ac4_the_module_imports_only_the_standard_library_and_has_no_file_environment_or_network_call():
    tree = ast.parse(MODULE_PY.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add("." * node.level + (node.module or ""))
    assert imported == {"__future__", "hashlib", "io", "json", "math", "re", "struct", "unicodedata", "zipfile",
                        "zlib", "datetime"}
    assert all(name in sys.stdlib_module_names for name in imported)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("open", "print", "eval", "exec", "__import__", "input"), node.func.id
        if isinstance(node, ast.Attribute):
            assert node.attr not in ("environ", "getenv", "read_bytes", "read_text", "write_text", "write_bytes",
                                     "urlopen", "basicConfig", "getLogger", "extract", "extractall", "write",
                                     "writestr", "mkdir", "makedirs"), node.attr


def test_ac4_converting_touches_no_file_environment_or_socket(monkeypatch, tmp_path):
    raw = gallery_zip()
    expected = convert(raw)

    def refuse(*args, **kwargs):
        raise AssertionError("file, environment or network access attempted")

    before = sorted(p.name for p in tmp_path.iterdir())
    with monkeypatch.context() as m:
        for target, name in ((builtins, "open"), (io, "open"), (os, "open"), (os, "getenv"), (os, "listdir"),
                             (os, "scandir"), (os, "stat"), (os, "mkdir"), (os, "makedirs"), (os, "remove"),
                             (os, "replace"), (os, "rename")):
            m.setattr(target, name, refuse)
        m.setattr(os, "environ", None)
        m.chdir(tmp_path)
        assert convert(raw) == expected
        assert parse_polygon_shp(GOOD_SHP)
    assert sorted(p.name for p in tmp_path.iterdir()) == before == []


def test_ac4_the_import_closure_has_no_client_logging_or_other_project_package():
    """`python -I`: importing the module loads no network client, no logging and none of `planner`,
    `sources`, `validator`, `pace`, `plan` or `routes.towns` (the `routes` package's own `__init__` loads
    `routes.*`, `routing.*`, `ingest.*` and `contracts.*`; CL-WX-6 (1))."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import moto_copilot.routes.boundary_import; "
            "print('\\n'.join(sorted(sys.modules)))")
    result = subprocess.run([sys.executable, "-I", "-c", code, str(SRC_DIR)], capture_output=True, text=True,
                            check=True)
    modules = set(result.stdout.split())
    assert "moto_copilot.routes.boundary_import" in modules
    assert "moto_copilot.routes.towns" not in modules
    for name in modules:
        assert not name.startswith(("moto_copilot.planner", "moto_copilot.sources", "moto_copilot.validator",
                                    "moto_copilot.pace", "moto_copilot.plan", "moto_copilot.kb",
                                    "moto_copilot.routing.http_transport", "anthropic", "http", "requests",
                                    "httpx", "urllib.request", "socket", "ssl", "logging", "email")), name


# =================================================================== H-3: source and wording

def test_h3_the_source_is_the_callers_strings_and_the_zips_hash():
    raw = gallery_zip()
    source = json.loads(convert(raw))["source"]
    assert set(source) == T.SOURCE_KEYS
    assert {k: source[k] for k in ("dataset", "resource_url", "license")} == SOURCE
    assert source["raw_sha256"] == hashlib.sha256(raw).hexdigest()
    assert source["retrieved"] == RETRIEVED.isoformat()


def test_h3_the_module_has_no_built_in_source_licence_or_address():
    text = MODULE_PY.read_text(encoding="utf-8")
    for literal in ("data.gov.tw", "tgos", "http://", "https://", "政府資料", "授權條款", "國土測繪", "7441",
                    "1140318"):
        assert literal not in text, literal
    description = " ".join(B.__doc__.split())
    assert "NOT VERIFIED" in description            # the code form and the Geocode correspondence
    assert "does not decide what the source or the licence is" in description
    assert "no default encoding" in description
