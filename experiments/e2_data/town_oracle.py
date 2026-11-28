"""E2D-1: the independent township script of the E2 Oracle (W-E2-TOWN's program; G2-9).

Contract: `docs/governance/records/decisions/derivation-e2-stage2-data.md` section 3.5 (E2D-1),
with section 4 (why it stays separate from the product's WX-1) and SPEC-E2 section 8.3 (the
W-E2-TOWN row), BK-4 (`rule3_table`, `town_record_ref`), OR-9 and CL-E2-7 (b) (`partially_unmapped`).
Its output is an input of the Oracle's `rule3_table`; W-E2-TOWN-RUN compares it by hand with the
product's mapping (section 3.7) and W-E2-BANK builds the answer key from it.

Inputs (both are read as bytes and parsed with `parse_strict_json`; their SHA-256 is rule B, the
raw bytes, because both files stay out of git):

- a frozen route catalog `catalog-<route_id>.json` (BK-6: `route`, `route_segments`, `checkpoints`,
  `station_snapshot_version`); only the contract 2 segment fields `seg_index`, `cum_length_m`,
  `end_lat`, `end_lon` are used, plus the route's `route_id`, `n_segments` and `catalog_version`;
- a township snapshot of format `moto-town-areas/1` (SPEC-WX DD-WX-11; CL-WX-4 (4) for the
  coordinate range; CL-WX-2 (2) for the 8-digit `town_code`).

The rule (section 3.5), on purpose simpler than WX-1 and checkable by hand:

1. Every segment is located by two points: its own end (`end_lat`, `end_lon`) and the end of the
   segment before it. Segment 0 uses only its own end (the route start is not in the catalog).
2. A point belongs to a township when it is inside one of the township's polygons by the even-odd
   rule, counting the outer ring and the inner rings of that polygon together (so a point in a hole
   is outside). A point inside the polygons of two townships belongs to both.
3. A point inside no township is unmapped. There is **no nearest-township rule, no edge tolerance
   and no added points** (all three differ from WX-1 on purpose).
4. A segment's `towns` are the sorted, distinct codes of its points' townships. When no point is
   mapped, `towns` is `null`, `town_null_reason` is `outside_boundaries` and `partially_unmapped`
   is false. When some points are mapped and some are not, `towns` lists the mapped ones,
   `town_null_reason` is `null` and `partially_unmapped` is true (CL-E2-7 (b)); with this rule's two
   points that is "one end mapped, the other not". Otherwise `partially_unmapped` is false.
   `no_forecast_location` is never written here: whether a township has a forecast is decided by
   W-E2-BANK from the forecast snapshot (section 3.5).

An unmapped point or segment never gets a default township: the record says `null` and why, and
what that means for rule 3 is the Oracle's business (UNKNOWN, never a default PASS; OR-3).

The even-odd test (`ray_crossings`): a ray from the point towards larger longitude; an edge from
(x1, y1) to (x2, y2) is counted when exactly one of its ends has y above the point's latitude
(`(y1 > y) != (y2 > y)`) and the edge meets the ray's line at a longitude greater than the point's.
Odd total over the polygon's rings = inside. A point exactly on an edge is therefore decided by this
half-open convention, not by a tolerance: on an axis-aligned square it is inside on the west and
south sides and outside on the east and north sides, so a point on a boundary shared by two
townships belongs to exactly one of them. Each polygon's box (over all its rings) is checked first;
a point outside the box cannot be inside, so the box never changes a result.

Output: `town_record(catalog, areas)` returns the record; `town_record_text` writes it as JSON
(fixed key order, two-space indent, final LF, non-ASCII as is), so the same inputs always give the
same bytes. The record holds no coordinate: only codes, `seg_index`, `cum_length_m`, the route id,
`catalog_version` and the two input hashes. `write_town_record` creates `town-record-<route_id>.json`
once (never overwrites) and returns its name and rule B SHA-256; `town_record_ref` builds BK-4's
`town_record_ref` (`{file, sha256, manual_check}`) once W-E2-TOWN-RUN has done the manual check.

Errors raise `TownOracleError` with a fixed reason; a message never carries a coordinate, a
township name or a path. Nothing is returned on failure and nothing is skipped.

Independence (SPEC-E2 section 8.3, OR-9): imports only the standard library and
`moto_copilot.contracts.freeze_manifest`; it does not import `routes`, `routing`, `sources`, `pace`,
`validator` or `planner`, and its code is not taken from `routes/towns.py` (WX-1). What it shares with
the product is data only: the frozen route catalog and the township snapshot (OR-9: the Oracle is
independent in its code only). It opens only the paths a caller gives, sends no request, reads no
environment variable and does not log.

Command line (W-E2-TOWN-RUN; prints only the file name, its SHA-256 and counts):

    PYTHONPATH=src python experiments/e2_data/town_oracle.py --catalog <catalog-RS-....json> \\
        --areas <town-areas-....json> --areas-sha256 <64 hex> --out-dir <directory outside git>
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import Any, NamedTuple

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256, write_text_once

# --- formats -----------------------------------------------------------------------------------
RECORD_FORMAT = "moto-e2-town-record/1"
AREAS_FORMAT = "moto-town-areas/1"                     # DD-WX-11
OUTSIDE_BOUNDARIES = "outside_boundaries"
# The same values as experiments/e2/bank.py (a test compares them); not imported, so that this
# script depends on nothing but the standard library and freeze_manifest.
TOWN_NULL_REASONS = ("outside_boundaries", "no_forecast_location")   # SPEC-001 7.13 item 3
TOWN_RECORD_KEYS = ("file", "sha256", "manual_check")                # BK-4 town_record_ref
MANUAL_CHECKS = ("consistent", "corrected")
REFUSED_MANUAL_CHECKS = ("corrected",)   # derivation section 3.7: an inconsistency is never corrected

RECORD_KEYS = ("format", "route_id", "catalog_version", "catalog_sha256", "areas_sha256", "n_segments",
               "segments")
SEGMENT_KEYS = ("seg_index", "cum_length_m", "towns", "town_null_reason", "partially_unmapped")

AREAS_KEYS = frozenset({"format", "source", "towns"})
AREA_TOWN_KEYS = frozenset({"town_code", "town_name", "county_code", "county_name", "polygons"})
CATALOG_KEYS = frozenset({"route", "route_segments", "checkpoints", "station_snapshot_version"})
CATALOG_SEGMENT_KEYS = frozenset({"route_id", "seg_index", "length_m", "cum_length_m", "seg_category",
                                  "end_lat", "end_lon"})   # contract 2 RouteSegment

TOWN_CODE = re.compile(r"[0-9]{8}")                    # CL-WX-2 (2)
ROUTE_ID = re.compile(r"RS-[0-9a-f]{10}")              # contract 2
HEX64 = re.compile(r"[0-9a-f]{64}")
CATALOG_FILE = re.compile(r"catalog-(RS-[0-9a-f]{10})\.json")


class TownOracleError(Exception):
    """A refused input or call. `reason` is a fixed code; the message never holds a coordinate,
    a township name or a path."""

    def __init__(self, reason: str, message: str):
        super().__init__(f"{reason}: {message}")
        self.reason = reason


class Area(NamedTuple):
    """One township: its code and its polygons, each a tuple of rings of (lon, lat) pairs, with the
    box (min lon, min lat, max lon, max lat) of each polygon over all its rings."""
    town_code: str
    polygons: tuple
    boxes: tuple

    def __repr__(self) -> str:   # no code, no coordinate
        return f"Area(<{len(self.polygons)} polygons>)"


class Areas(NamedTuple):
    towns: tuple                  # Area, sorted by town_code
    sha256: str                   # rule B of the snapshot bytes

    def __repr__(self) -> str:
        return f"Areas(<{len(self.towns)} towns>)"


class Catalog(NamedTuple):
    route_id: str
    catalog_version: str
    cum_lengths: tuple            # cum_length_m of each segment
    ends: tuple                   # (lat, lon) of each segment's end
    sha256: str                   # rule B of the catalog bytes

    def __repr__(self) -> str:    # no coordinate
        return f"Catalog({self.route_id}, <{len(self.ends)} segments>)"


# --- small checks ------------------------------------------------------------------------------
def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_finite(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _is_text(value: Any) -> bool:
    return type(value) is str and value != ""


def _parse(raw: Any, what: str) -> Any:
    if type(raw) is not bytes:
        raise TownOracleError("not_bytes", f"the {what} must be given as bytes")
    try:
        return parse_strict_json(raw)
    except ValueError:
        raise TownOracleError("not_strict_json", f"the {what} is not strict UTF-8 JSON") from None


# --- the township snapshot (DD-WX-11) ----------------------------------------------------------
def _ring(ring: Any) -> tuple:
    """A ring: at least 4 [lon, lat] points of finite floats in range, first point equal to last."""
    if type(ring) is not list or len(ring) < 4:
        raise TownOracleError("bad_ring", "a ring is not a list of at least 4 points")
    out = []
    for point in ring:
        if type(point) is not list or len(point) != 2:
            raise TownOracleError("bad_point", "a ring point is not a [lon, lat] pair")
        lon, lat = point
        if type(lon) is not float or type(lat) is not float or not (math.isfinite(lon) and math.isfinite(lat)):
            raise TownOracleError("bad_point", "a ring coordinate is not a finite float")
        if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):
            raise TownOracleError("bad_point", "a ring coordinate is out of range")
        out.append((lon, lat))
    if out[0] != out[-1]:
        raise TownOracleError("ring_not_closed", "a ring's first point is not its last point")
    return tuple(out)


def _area(town: Any) -> Area:
    if type(town) is not dict or set(town) != AREA_TOWN_KEYS:
        raise TownOracleError("bad_town", "a town does not have exactly the DD-WX-11 keys")
    code = town["town_code"]
    if type(code) is not str or TOWN_CODE.fullmatch(code) is None:
        raise TownOracleError("bad_town_code", "a town_code is not 8 digits (CL-WX-2 (2))")
    for key in ("town_name", "county_code", "county_name"):
        if not _is_text(town[key]):
            raise TownOracleError("bad_town", f"a town's {key} is not a non-empty string")
    polygons = town["polygons"]
    if type(polygons) is not list or not polygons:
        raise TownOracleError("bad_polygons", "a town's polygons are not a non-empty list")
    shapes, boxes = [], []
    for polygon in polygons:
        if type(polygon) is not list or not polygon:
            raise TownOracleError("bad_polygons", "a polygon is not a non-empty list of rings")
        rings = tuple(_ring(ring) for ring in polygon)
        lons = [lon for ring in rings for lon, _ in ring]
        lats = [lat for ring in rings for _, lat in ring]
        shapes.append(rings)
        boxes.append((min(lons), min(lats), max(lons), max(lats)))
    return Area(code, tuple(shapes), tuple(boxes))


def load_areas(raw: bytes) -> Areas:
    """Read a `moto-town-areas/1` snapshot. Anything that does not match rejects the whole file.
    The `source` object is required but not used (it is recorded through the file's SHA-256)."""
    document = _parse(raw, "township snapshot")
    if type(document) is not dict or set(document) != AREAS_KEYS:
        raise TownOracleError("bad_areas", "the snapshot does not have exactly the keys format, source, towns")
    if document["format"] != AREAS_FORMAT:
        raise TownOracleError("bad_areas", f"the snapshot format is not {AREAS_FORMAT}")
    if type(document["source"]) is not dict:
        raise TownOracleError("bad_areas", "the snapshot source is not an object")
    towns = document["towns"]
    if type(towns) is not list or not towns:
        raise TownOracleError("bad_areas", "the snapshot towns are not a non-empty list")
    areas = tuple(_area(town) for town in towns)
    codes = [area.town_code for area in areas]
    if codes != sorted(set(codes)):
        raise TownOracleError("bad_areas", "the town codes are not sorted and distinct")
    return Areas(areas, rule_b_sha256(raw))


# --- the route catalog (BK-6, contract 2) ------------------------------------------------------
def load_catalog(raw: bytes) -> Catalog:
    """Read a frozen route catalog; only the fields this script uses are checked beyond the keys."""
    document = _parse(raw, "route catalog")
    if type(document) is not dict or set(document) != CATALOG_KEYS:
        raise TownOracleError("bad_catalog", "the catalog does not have exactly the RouteCatalog keys")
    route, segments = document["route"], document["route_segments"]
    if type(route) is not dict:
        raise TownOracleError("bad_catalog", "the catalog route is not an object")
    route_id = route.get("route_id")
    if type(route_id) is not str or ROUTE_ID.fullmatch(route_id) is None:
        raise TownOracleError("bad_catalog", "the route_id is not RS- and 10 hex digits")
    version = route.get("catalog_version")
    if not _is_text(version):
        raise TownOracleError("bad_catalog", "the catalog_version is not a non-empty string")
    if type(segments) is not list or not segments:
        raise TownOracleError("bad_catalog", "route_segments is not a non-empty list")
    if not (_is_int(route.get("n_segments")) and route["n_segments"] == len(segments)):
        raise TownOracleError("bad_catalog", "n_segments is not the number of route segments")
    cums, ends = [], []
    for position, seg in enumerate(segments):
        where = f"segment {position}"
        if type(seg) is not dict or set(seg) != CATALOG_SEGMENT_KEYS:
            raise TownOracleError("bad_segment", f"{where} does not have exactly the contract 2 keys")
        if seg["route_id"] != route_id:
            raise TownOracleError("bad_segment", f"{where} belongs to another route")
        if not (_is_int(seg["seg_index"]) and seg["seg_index"] == position):
            raise TownOracleError("bad_segment", f"{where}: seg_index is not its position")
        cum = seg["cum_length_m"]
        if not (_is_finite(cum) and cum > 0) or (cums and not cum > cums[-1]):
            raise TownOracleError("bad_segment", f"{where}: cum_length_m is not positive and increasing")
        lat, lon = seg["end_lat"], seg["end_lon"]
        if not (_is_finite(lat) and _is_finite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise TownOracleError("bad_segment", f"{where}: end_lat or end_lon is not a finite number in range")
        cums.append(cum)
        ends.append((float(lat), float(lon)))
    return Catalog(route_id, version, tuple(cums), tuple(ends), rule_b_sha256(raw))


# --- point in polygon (even-odd) ---------------------------------------------------------------
def ray_crossings(ring: tuple, lon: float, lat: float) -> int:
    """How many edges of `ring` the ray from (lon, lat) towards larger longitude crosses (the
    half-open rule of the module text)."""
    count = 0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > lat) == (y2 > lat):
            continue                                   # the edge does not straddle the ray's line
        x_at = x1 + (lat - y1) / (y2 - y1) * (x2 - x1)  # y1 != y2 here
        if lon < x_at:
            count += 1
    return count


def in_polygon(rings: tuple, lon: float, lat: float) -> bool:
    """Even-odd over all rings of one polygon: the outer ring and its holes together."""
    return sum(ray_crossings(ring, lon, lat) for ring in rings) % 2 == 1


def towns_at(areas: Areas, lat: float, lon: float) -> tuple:
    """The sorted codes of every township with a polygon containing the point; empty when none."""
    if type(areas) is not Areas:
        raise TownOracleError("bad_call", "towns_at takes an Areas")
    if not (_is_finite(lat) and _is_finite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise TownOracleError("bad_point", "the point is not a finite latitude and longitude in range")
    found = []
    for area in areas.towns:
        for rings, (x0, y0, x1, y1) in zip(area.polygons, area.boxes):
            if x0 <= lon <= x1 and y0 <= lat <= y1 and in_polygon(rings, lon, lat):
                found.append(area.town_code)
                break
    return tuple(sorted(found))


# --- the record --------------------------------------------------------------------------------
def segment_entry(seg_index: int, cum_length_m: float, point_towns: list) -> dict:
    """One segment of the record from the township tuples of its points (rule 4)."""
    mapped = sorted({code for codes in point_towns for code in codes})
    unmapped = sum(1 for codes in point_towns if not codes)
    if not mapped:
        return {"seg_index": seg_index, "cum_length_m": cum_length_m, "towns": None,
                "town_null_reason": OUTSIDE_BOUNDARIES, "partially_unmapped": False}
    return {"seg_index": seg_index, "cum_length_m": cum_length_m, "towns": mapped,
            "town_null_reason": None, "partially_unmapped": unmapped > 0}


def town_record(catalog: Catalog, areas: Areas) -> dict:
    if type(catalog) is not Catalog or type(areas) is not Areas:
        raise TownOracleError("bad_call", "town_record takes a Catalog and an Areas")
    at_end = [towns_at(areas, lat, lon) for lat, lon in catalog.ends]   # each end located once
    segments = []
    for j, cum in enumerate(catalog.cum_lengths):
        point_towns = [at_end[j]] if j == 0 else [at_end[j - 1], at_end[j]]
        segments.append(segment_entry(j, cum, point_towns))
    return {"format": RECORD_FORMAT, "route_id": catalog.route_id, "catalog_version": catalog.catalog_version,
            "catalog_sha256": catalog.sha256, "areas_sha256": areas.sha256, "n_segments": len(segments),
            "segments": segments}


def town_record_text(record: dict) -> str:
    """The JSON text of a record: the key order of RECORD_KEYS / SEGMENT_KEYS, two-space indent, LF."""
    if type(record) is not dict or tuple(record) != RECORD_KEYS:
        raise TownOracleError("bad_record", "the record does not have the record keys in order")
    if any(type(s) is not dict or tuple(s) != SEGMENT_KEYS for s in record["segments"]):
        raise TownOracleError("bad_record", "a record segment does not have the segment keys in order")
    return json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def town_record_file_name(route_id: str) -> str:
    if type(route_id) is not str or ROUTE_ID.fullmatch(route_id) is None:
        raise TownOracleError("bad_route_id", "the route_id is not RS- and 10 hex digits")
    return f"town-record-{route_id}.json"


def write_town_record(out_dir, record: dict) -> tuple:
    """Create `town-record-<route_id>.json` in `out_dir` (which must exist); an existing file is an
    error and is left as it was. Returns (file name, rule B SHA-256 of the written bytes)."""
    name = town_record_file_name(record.get("route_id") if type(record) is dict else None)
    text = town_record_text(record)
    try:
        sha256 = write_text_once(Path(out_dir) / name, text)
    except FileExistsError:
        raise TownOracleError("exists", "the town record file already exists; it is never overwritten") from None
    except OSError:
        raise TownOracleError("unwritable", "the town record file cannot be created") from None
    return name, sha256


def town_record_ref(file_name: str, sha256: str, manual_check: str) -> dict:
    """BK-4's `town_record_ref`, after W-E2-TOWN-RUN's manual check (section 3.7: `corrected` is
    not used, an inconsistency is never corrected)."""
    if type(file_name) is not str or re.fullmatch(r"town-record-RS-[0-9a-f]{10}\.json", file_name) is None:
        raise TownOracleError("bad_ref", "the file is not town-record-<route_id>.json")
    if type(sha256) is not str or HEX64.fullmatch(sha256) is None:
        raise TownOracleError("bad_ref", "the sha256 is not 64 lowercase hex digits")
    if manual_check not in MANUAL_CHECKS or manual_check in REFUSED_MANUAL_CHECKS:
        raise TownOracleError("bad_ref", "manual_check is not consistent (corrected is not used, section 3.7)")
    return dict(zip(TOWN_RECORD_KEYS, (file_name, sha256, manual_check)))


def record_counts(record: dict) -> dict:
    """Counts for a worklog: segments, fully unmapped, partially unmapped, distinct townships."""
    segs = record["segments"]
    return {"n_segments": len(segs),
            "n_outside_boundaries": sum(1 for s in segs if s["towns"] is None),
            "n_partially_unmapped": sum(1 for s in segs if s["partially_unmapped"]),
            "n_towns": len({code for s in segs for code in (s["towns"] or ())})}


# --- command line ------------------------------------------------------------------------------
def _read(path: str, what: str) -> bytes:
    try:
        return Path(path).read_bytes()
    except OSError:
        raise TownOracleError("unreadable", f"the {what} cannot be read") from None


OPTIONS = ("--catalog", "--areas", "--areas-sha256", "--out-dir")
USAGE = ("usage: town_oracle.py --catalog <catalog-RS-....json> --areas <town-areas-....json> "
         "--areas-sha256 <64 hex> --out-dir <directory>")


def parse_options(argv) -> dict:
    """Exactly the four options, each once, each followed by a value (no other argument). Written by
    hand instead of with argparse, whose help formatting reads the environment (COLUMNS)."""
    values = {}
    args = list(argv)
    if len(args) != 2 * len(OPTIONS):
        raise TownOracleError("usage", USAGE)
    for name, value in zip(args[0::2], args[1::2]):
        if name not in OPTIONS or name in values or value.startswith("--"):
            raise TownOracleError("usage", USAGE)
        values[name] = value
    return values


def main(argv=None) -> int:
    try:
        options = parse_options(sys.argv[1:] if argv is None else argv)
        match = CATALOG_FILE.fullmatch(Path(options["--catalog"]).name)
        if match is None:
            raise TownOracleError("bad_catalog", "the catalog file name is not catalog-<route_id>.json")
        areas_raw = _read(options["--areas"], "township snapshot")
        if rule_b_sha256(areas_raw) != options["--areas-sha256"]:
            raise TownOracleError("areas_mismatch", "the township snapshot's SHA-256 is not the given one")
        catalog = load_catalog(_read(options["--catalog"], "route catalog"))
        if catalog.route_id != match.group(1):
            raise TownOracleError("bad_catalog", "the catalog file name does not match its route_id")
        record = town_record(catalog, load_areas(areas_raw))
        name, sha256 = write_town_record(options["--out-dir"], record)
    except TownOracleError as error:
        print(f"town_oracle: refused: {error}", file=sys.stderr)
        return 2
    counts = record_counts(record)
    print(f"{name} sha256={sha256} " + " ".join(f"{k}={v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
