"""Township boundary file conversion (SPEC-WX WX-2: DD-WX-11; CL-WX-1 (1)-(2), CL-WX-2 (1)-(2),
CL-WX-3, CL-WX-4 (1)-(4)).

`convert_boundaries(zip_bytes, *, retrieved, dataset, resource_url, license)` reads a ZIP that holds the
township boundaries as an ESRI Shapefile and returns a township snapshot of format `moto-town-areas/1`
(DD-WX-11) as bytes. `routes.towns.load_town_areas` reads that snapshot. `parse_polygon_shp(shp_bytes)` is
the Shapefile reader on its own; W-RTE-TOWN-CONVERT uses it to count the vertices of the ignored layer
(CL-WX-1 (4)).

How the ZIP is read:

- Member names (CL-WX-4 (3)). Every member's original name, as `zipfile` decodes it by default, is
  checked first. An empty name, a NUL, an absolute path, `..`, a drive letter, a backslash or a
  subdirectory (any `/`) rejects the whole ZIP. After that, Shapefile members are recognised only by an
  ASCII base name and extension. Members with non-ASCII names are not read.
- The main layer (CL-WX-1 (1)). Exactly one ASCII base name may match `TOWN_MOI_[0-9]{7}`. That layer
  must have exactly one `.shp`, `.shx`, `.dbf`, `.prj` and `.cpg` member at the root; extensions are
  compared without regard to case. No such base name, two or more of them, or a missing or repeated
  member rejects the whole ZIP. The base name is written to `source.layer`.
- Other layers (CL-WX-1 (2)). Any other ASCII base name with a `.shp` member is another Shapefile
  layer. Its content is not read and it is not merged. Its name is written to `source.ignored_layers`
  (sorted, without repeats), so leaving it out can be seen. Other members (`.sbn`, `.sbx`, `*.shp.xml`,
  metadata, spreadsheets) are neither read nor recorded.
- Encoding (CL-WX-4 (1)). The layer's own `.cpg` must be ASCII. With leading and trailing ASCII
  whitespace removed, it must equal `UTF-8` (case ignored). There is no default encoding: a missing or
  different `.cpg` rejects the ZIP. The DBF language driver is not used. Character fields are decoded as
  strict UTF-8.
- Coordinate system (CL-WX-4 (2)). The `.prj` must be ASCII, start with `GEOGCS[`, contain no `PROJCS`,
  have the angular unit `UNIT["Degree"` and exactly one `DATUM["..."` whose name contains `TWD_1997`.
  A projected system (for example TWD97 TM2) is rejected. TWD97 is used as it is: it differs from WGS84
  by less than 1 m, and routes and boundaries are compared in longitude and latitude.
- Shapes. The `.shp` and `.shx` are read with `struct`. Every record must have shape type 5 (Polygon),
  and the `.shx` must index exactly the `.shp` records. The `.shp`, `.shx` and `.dbf` must hold the
  same number of records; record i of the `.shp` belongs to row i of the `.dbf`. Every ring needs at
  least 4 points and must be closed (the last point equal to the first). Every coordinate must be a
  finite number with longitude in -180..180 and latitude in -90..90 (CL-WX-4 (4)).
- Rings to polygons (DD-WX-11: the first ring of a polygon is the outer ring, the rest are inner rings).
  Following the Shapefile convention, a clockwise ring (negative signed area in longitude and latitude)
  is an outer ring and a counter-clockwise ring is a hole. Each hole goes to the outer ring of the same
  record that contains it. "Contains" means every vertex of the hole is inside the outer ring or within
  `TOUCH_EPS_DEG` of it, and at least one vertex is strictly inside. When several outer rings contain
  the hole, the one with the smallest area is used. An outer ring that lies inside another outer ring of
  its record must lie inside one of that ring's holes (an island in a lake); otherwise the polygons
  overlap. A ring with zero area, a record with no outer ring, a hole that no outer ring contains, two
  equally small containing outer rings or overlapping outer rings reject the ZIP. Outer rings keep their
  order in the record, and each polygon's holes keep theirs.
- Fields (CL-WX-2 (1)-(2)). The fields used are `town_code` from `TOWNCODE`, `town_name` from
  `TOWNNAME`, `county_code` from `COUNTYCODE` and `county_name` from `COUNTYNAME`, all of type C.
  `TOWNID`, `COUNTYID` and `TOWNENG` are not used. Only trailing spaces and NULs (the fixed-width
  padding) are removed; nothing else is normalised. `town_code` must be 8 digits and `county_code` 5
  digits, and the first 5 digits of `town_code` must equal `county_code`. Names must be non-empty and
  contain no control character. `town_code` must not repeat. The expected form is the 8-digit
  township code of the Ministry of the Interior (5-digit county + 3-digit township), which is NOT
  VERIFIED. Whether `town_code` equals the CWA forecast `Geocode` (DD-WX-10) is also NOT VERIFIED;
  W-RTE-TOWN-CONVERT checks it.

Output (DD-WX-11). The snapshot is strict JSON in UTF-8. `source` has exactly the keys `dataset`,
`resource_url`, `raw_sha256`, `retrieved`, `license`, `layer` and `ignored_layers`.
`dataset`, `resource_url` and `license` are the caller's strings, written unchanged. This module does
not decide what the source or the licence is. `raw_sha256` is the SHA-256 of `zip_bytes`; `retrieved`
is the given date in `YYYY-MM-DD` form. `towns` are sorted by `town_code`. Coordinates are written as
JSON floats in their `repr` form. Keys are sorted, there is no whitespace between tokens, and a final
LF is added, so the same input always gives the same bytes.

Failure. Anything that does not fit rejects the whole ZIP with `BoundaryImportError`; no partial result
is returned and nothing is guessed. Its `reason` is a fixed code, and the message never carries a
value from the file: no code, name, coordinate or member name.

Only the standard library is used. This module opens no file, writes no file, reads no environment
variable, sends no request and does not log. The ZIP is read from memory.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import re
import struct
import unicodedata
import zipfile
import zlib
from datetime import date

__all__ = [
    "COUNTY_CODE_FIELD",
    "COUNTY_NAME_FIELD",
    "MAIN_LAYER_PATTERN",
    "SHAPEFILE_EXTENSIONS",
    "TOUCH_EPS_DEG",
    "TOWN_AREAS_FORMAT",
    "TOWN_CODE_FIELD",
    "TOWN_NAME_FIELD",
    "BoundaryImportError",
    "convert_boundaries",
    "parse_polygon_shp",
]

TOWN_AREAS_FORMAT = "moto-town-areas/1"  # the same string as routes.towns.TOWN_AREAS_FORMAT

# CL-WX-1 (1): the main layer's base name (case-sensitive; ASCII digits only).
MAIN_LAYER_PATTERN = re.compile(r"TOWN_MOI_[0-9]{7}")
SHAPEFILE_EXTENSIONS = ("shp", "shx", "dbf", "prj", "cpg")

# CL-WX-2 (1): the DBF fields used (TOWNID, COUNTYID and TOWNENG are not used).
TOWN_CODE_FIELD = "TOWNCODE"
TOWN_NAME_FIELD = "TOWNNAME"
COUNTY_CODE_FIELD = "COUNTYCODE"
COUNTY_NAME_FIELD = "COUNTYNAME"
_FIELDS = (TOWN_CODE_FIELD, TOWN_NAME_FIELD, COUNTY_CODE_FIELD, COUNTY_NAME_FIELD)

# CL-WX-2 (2): the expected code form (NOT VERIFIED against the real file; W-RTE-TOWN-CONVERT checks it).
_TOWN_CODE = re.compile(r"[0-9]{8}")
_COUNTY_CODE = re.compile(r"[0-9]{5}")

# A hole vertex this close (degrees) to its outer ring counts as on it (about 0.1 mm).
TOUCH_EPS_DEG = 1e-9

_ASCII_WHITESPACE = " \t\n\r\x0b\x0c"
_DRIVE = re.compile(r"[A-Za-z]:")
_DATUM = re.compile(r'DATUM\["([^"]*)"')

_SHP_FILE_CODE = 9994
_SHP_VERSION = 1000
_POLYGON = 5
_DBF_VERSION = 0x03  # dBASE III without memo

# Reason codes of BoundaryImportError (fixed strings; never a value from the file).
ARGUMENT = "argument"
NOT_ZIP = "not_zip"
UNSAFE_MEMBER_NAME = "unsafe_member_name"
NO_MAIN_LAYER = "no_main_layer"
SEVERAL_MAIN_LAYERS = "several_main_layers"
MAIN_LAYER_MEMBERS = "main_layer_members"
MEMBER_READ = "member_read"
ENCODING = "encoding"
PROJECTION = "projection"
SHP_HEADER = "shp_header"
SHP_RECORD = "shp_record"
SHAPE_TYPE = "shape_type"
SHX = "shx"
DBF_HEADER = "dbf_header"
DBF_RECORD = "dbf_record"
FIELD_MISSING = "field_missing"
FIELD_TYPE = "field_type"
TEXT_ENCODING = "text_encoding"
RECORD_COUNT = "record_count"
NO_TOWNS = "no_towns"
CODE_SYNTAX = "code_syntax"
NAME = "name"
DUPLICATE_TOWN_CODE = "duplicate_town_code"
NON_FINITE = "non_finite"
COORDINATE_OUT_OF_RANGE = "coordinate_out_of_range"
RING_TOO_SHORT = "ring_too_short"
RING_NOT_CLOSED = "ring_not_closed"
DEGENERATE_RING = "degenerate_ring"
NO_OUTER_RING = "no_outer_ring"
HOLE_OUTSIDE = "hole_outside"
HOLE_AMBIGUOUS = "hole_ambiguous"
OVERLAPPING_OUTER = "overlapping_outer"


class BoundaryImportError(ValueError):
    """A boundary ZIP that cannot be converted. `reason` is a fixed code; the message never carries a
    value from the file (no code, name, coordinate or member name)."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason


# ================================================================ arguments

def _text_argument(name: str, value) -> str:
    if type(value) is not str:
        raise TypeError(f"boundary_import: {name} must be a str")
    if value == "":
        raise BoundaryImportError(ARGUMENT, f"{name} must not be empty")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise BoundaryImportError(ARGUMENT, f"{name} must be encodable as UTF-8") from None
    return value


# ================================================================ ZIP members

def _check_member_name(name: str) -> None:
    """CL-WX-4 (3): the whole ZIP is rejected for an unsafe member name."""
    if (name == "" or "\x00" in name or "\\" in name or "/" in name or ".." in name
            or _DRIVE.match(name) is not None):
        raise BoundaryImportError(UNSAFE_MEMBER_NAME, "a member name is empty, absolute, has '..', a drive "
                                                      "letter, a backslash or a subdirectory")


def _read(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> bytes:
    try:
        return archive.read(info)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, ValueError, EOFError, OSError,
            zlib.error):
        raise BoundaryImportError(MEMBER_READ, "a member of the main layer cannot be read") from None


def _layers(infos) -> tuple[str, dict, list[str]]:
    """(main base name, its five members by extension, other layers' base names sorted)."""
    groups: dict[str, dict[str, list]] = {}
    for info in infos:
        name = info.filename
        if not name.isascii():
            continue  # CL-WX-4 (3): members with non-ASCII names are not read
        stem, dot, ext = name.rpartition(".")
        ext = ext.lower()
        if not dot or not stem or ext not in SHAPEFILE_EXTENSIONS:
            continue
        groups.setdefault(stem, {}).setdefault(ext, []).append(info)
    mains = [stem for stem in groups if MAIN_LAYER_PATTERN.fullmatch(stem)]
    if not mains:
        raise BoundaryImportError(NO_MAIN_LAYER, "no layer named TOWN_MOI_ followed by 7 digits")
    if len(mains) > 1:
        raise BoundaryImportError(SEVERAL_MAIN_LAYERS, "more than one layer named TOWN_MOI_ followed by 7 digits")
    main = mains[0]
    members = groups[main]
    if any(len(members.get(ext, ())) != 1 for ext in SHAPEFILE_EXTENSIONS):
        raise BoundaryImportError(MAIN_LAYER_MEMBERS, "the main layer needs exactly one .shp, .shx, .dbf, "
                                                      ".prj and .cpg")
    others = sorted(stem for stem, by_ext in groups.items() if stem != main and "shp" in by_ext)
    return main, {ext: members[ext][0] for ext in SHAPEFILE_EXTENSIONS}, others


# ================================================================ .cpg and .prj

def _check_cpg(raw: bytes) -> None:
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise BoundaryImportError(ENCODING, "the .cpg is not ASCII") from None
    if text.strip(_ASCII_WHITESPACE).lower() != "utf-8":
        raise BoundaryImportError(ENCODING, "the .cpg must say UTF-8 (there is no default encoding)")


def _check_prj(raw: bytes) -> None:
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise BoundaryImportError(PROJECTION, "the .prj is not ASCII") from None
    datums = _DATUM.findall(text)
    if (not text.startswith("GEOGCS[") or "PROJCS" in text or 'UNIT["Degree"' not in text
            or len(datums) != 1 or "TWD_1997" not in datums[0]):
        raise BoundaryImportError(PROJECTION, "the .prj must be geographic TWD97 in degrees (no PROJCS)")


# ================================================================ .shp and .shx

def _shp_header(raw: bytes, what: str, reason: str) -> None:
    if len(raw) < 100:
        raise BoundaryImportError(reason, f"the {what} header is too short")
    (code,) = struct.unpack_from(">i", raw, 0)
    (length_words,) = struct.unpack_from(">i", raw, 24)
    version, shape_type = struct.unpack_from("<ii", raw, 28)
    if code != _SHP_FILE_CODE or version != _SHP_VERSION or length_words * 2 != len(raw):
        raise BoundaryImportError(reason, f"the {what} header is not a Shapefile header of this length")
    if shape_type != _POLYGON:
        raise BoundaryImportError(SHAPE_TYPE, f"the {what} shape type is not 5 (Polygon)")


def _ring(coords, start: int, end: int) -> tuple[tuple[float, float], ...]:
    if end - start < 4:
        raise BoundaryImportError(RING_TOO_SHORT, "a ring needs at least 4 points")
    points = []
    for k in range(start, end):
        lon, lat = coords[2 * k], coords[2 * k + 1]
        if not (math.isfinite(lon) and math.isfinite(lat)):
            raise BoundaryImportError(NON_FINITE, "a coordinate is not finite")
        if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):
            raise BoundaryImportError(COORDINATE_OUT_OF_RANGE, "a point is outside -180..180 / -90..90")
        points.append((lon, lat))
    if points[0] != points[-1]:
        raise BoundaryImportError(RING_NOT_CLOSED, "a ring must end with its first point")
    return tuple(points)


def _parse_shp(raw: bytes):
    _shp_header(raw, ".shp", SHP_HEADER)
    records, index = [], []
    pos, number = 100, 1
    while pos < len(raw):
        if pos + 8 > len(raw):
            raise BoundaryImportError(SHP_RECORD, "a record header is cut off")
        rec_number, content_words = struct.unpack_from(">ii", raw, pos)
        start = pos + 8
        end = start + content_words * 2
        if rec_number != number or content_words < 2 or end > len(raw):
            raise BoundaryImportError(SHP_RECORD, "the record numbers or lengths do not fit the file")
        (shape_type,) = struct.unpack_from("<i", raw, start)
        if shape_type != _POLYGON:
            raise BoundaryImportError(SHAPE_TYPE, "a record's shape type is not 5 (Polygon)")
        if end - start < 44:
            raise BoundaryImportError(SHP_RECORD, "a polygon record is too short")
        n_parts, n_points = struct.unpack_from("<ii", raw, start + 36)
        if n_parts < 1 or n_points < 1 or end - start != 44 + 4 * n_parts + 16 * n_points:
            raise BoundaryImportError(SHP_RECORD, "a polygon record's length does not fit its parts and points")
        parts = struct.unpack_from(f"<{n_parts}i", raw, start + 44)
        coords = struct.unpack_from(f"<{2 * n_points}d", raw, start + 44 + 4 * n_parts)
        if parts[0] != 0 or any(not a < b for a, b in zip(parts, parts[1:])) or parts[-1] >= n_points:
            raise BoundaryImportError(SHP_RECORD, "a polygon record's parts do not fit its points")
        bounds = list(parts) + [n_points]
        records.append(tuple(_ring(coords, bounds[k], bounds[k + 1]) for k in range(n_parts)))
        index.append((pos // 2, content_words))
        pos, number = end, number + 1
    return tuple(records), index


def parse_polygon_shp(shp_bytes: bytes) -> tuple[tuple[tuple[tuple[float, float], ...], ...], ...]:
    """The records of a Polygon `.shp` (shape type 5), in file order. Each record is a tuple of its rings
    in file order; each ring is a tuple of (longitude, latitude) points, closed and of at least 4 points.
    Rings are not grouped into polygons here. Anything that does not fit raises BoundaryImportError."""
    if type(shp_bytes) is not bytes:
        raise TypeError("boundary_import: the .shp must be given as bytes")
    return _parse_shp(shp_bytes)[0]


def _check_shx(raw: bytes, index) -> None:
    _shp_header(raw, ".shx", SHX)
    if (len(raw) - 100) % 8:
        raise BoundaryImportError(SHX, "the .shx length is not a header plus 8-byte entries")
    entries = [struct.unpack_from(">ii", raw, pos) for pos in range(100, len(raw), 8)]
    if len(entries) != len(index):
        raise BoundaryImportError(RECORD_COUNT, "the .shx and the .shp do not hold the same number of records")
    if entries != index:
        raise BoundaryImportError(SHX, "the .shx does not index the .shp records")


# ================================================================ .dbf

def _parse_dbf(raw: bytes) -> list[tuple[str, str, str, str]]:
    """Rows of (town_code, town_name, county_code, county_name), in file order (values not checked)."""
    if len(raw) < 33 or raw[0] != _DBF_VERSION:
        raise BoundaryImportError(DBF_HEADER, "the .dbf is not a dBASE III table")
    n_records, header_len, record_len = struct.unpack_from("<IHH", raw, 4)
    fields: dict[str, tuple[str, int, int]] = {}
    offset, pos = 1, 32  # offset 0 of each record is the deletion flag
    while True:
        if pos >= len(raw) or pos >= header_len:
            raise BoundaryImportError(DBF_HEADER, "the .dbf field list has no terminator")
        if raw[pos] == 0x0D:
            break
        if pos + 32 > header_len:
            raise BoundaryImportError(DBF_HEADER, "a .dbf field descriptor is cut off")
        descriptor = raw[pos:pos + 32]
        try:
            name = descriptor[:11].split(b"\x00", 1)[0].decode("ascii")
        except UnicodeDecodeError:
            raise BoundaryImportError(DBF_HEADER, "a .dbf field name is not ASCII") from None
        width = descriptor[16]
        if name == "" or name in fields or width < 1:
            raise BoundaryImportError(DBF_HEADER, "a .dbf field name is empty or repeated, or a width is 0")
        fields[name] = (chr(descriptor[11]), offset, width)
        offset += width
        pos += 32
    if header_len < pos + 1 or record_len != offset:
        raise BoundaryImportError(DBF_HEADER, "the .dbf header or record length does not fit its fields")
    body_end = header_len + n_records * record_len
    if not (len(raw) == body_end or (len(raw) == body_end + 1 and raw[-1] == 0x1A)):
        raise BoundaryImportError(DBF_HEADER, "the .dbf length does not fit its records")
    for name in _FIELDS:
        if name not in fields:
            raise BoundaryImportError(FIELD_MISSING, f"the .dbf has no field {name}")
        if fields[name][0] != "C":
            raise BoundaryImportError(FIELD_TYPE, f"the .dbf field {name} is not of type C")
    rows = []
    for i in range(n_records):
        record = raw[header_len + i * record_len:header_len + (i + 1) * record_len]
        if record[0] != 0x20:
            raise BoundaryImportError(DBF_RECORD, "a .dbf record is deleted or has no valid flag")
        values = []
        for name in _FIELDS:
            _, start, width = fields[name]
            cell = record[start:start + width].rstrip(b" \x00")  # CL-WX-2 (2): only the padding
            try:
                values.append(cell.decode("utf-8"))
            except UnicodeDecodeError:
                raise BoundaryImportError(TEXT_ENCODING, "a .dbf value is not UTF-8") from None
        rows.append(tuple(values))
    return rows


def _check_rows(rows) -> None:
    """CL-WX-2 (2): code syntax, names and unique town codes (messages carry no value)."""
    seen = set()
    for town_code, town_name, county_code, county_name in rows:
        if (_TOWN_CODE.fullmatch(town_code) is None or _COUNTY_CODE.fullmatch(county_code) is None
                or town_code[:5] != county_code):
            raise BoundaryImportError(CODE_SYNTAX, "a town code is not 8 digits, a county code not 5 digits, "
                                                   "or the town code does not start with the county code")
        for name in (town_name, county_name):
            if name == "" or any(unicodedata.category(c) == "Cc" for c in name):
                raise BoundaryImportError(NAME, "a name is empty or has a control character")
        if town_code in seen:
            raise BoundaryImportError(DUPLICATE_TOWN_CODE, "a town code appears more than once")
        seen.add(town_code)


# ================================================================ rings to polygons

def _signed_area2(ring) -> float:
    """Twice the signed area in (longitude, latitude), taken relative to the first point; positive for
    counter-clockwise."""
    x0, y0 = ring[0]
    total = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        total += (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    return total


def _bbox(ring) -> tuple[float, float, float, float]:
    lons = [p[0] for p in ring]
    lats = [p[1] for p in ring]
    return min(lons), min(lats), max(lons), max(lats)


class _RingIndex:
    """One ring's edges in latitude bands, for point-in-ring and on-ring tests."""

    def __init__(self, ring):
        self.ymin = min(p[1] for p in ring)
        self.ymax = max(p[1] for p in ring)
        n_edges = len(ring) - 1
        span = self.ymax - self.ymin
        self.k = max(1, math.isqrt(n_edges)) if span > 0 else 1
        self.h = span / self.k if span > 0 else 1.0
        self.bands: list[list[tuple[float, float, float, float]]] = [[] for _ in range(self.k)]
        for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
            for b in range(self._band(min(y1, y2)), self._band(max(y1, y2)) + 1):
                self.bands[b].append((x1, y1, x2, y2))

    def _band(self, y: float) -> int:
        return min(max(int((y - self.ymin) / self.h), 0), self.k - 1)

    def classify(self, x: float, y: float) -> int:
        """1 strictly inside, 0 within TOUCH_EPS_DEG of the ring, -1 outside."""
        eps = TOUCH_EPS_DEG
        if y + eps >= self.ymin and y - eps <= self.ymax:
            for b in range(self._band(y - eps), self._band(y + eps) + 1):
                for x1, y1, x2, y2 in self.bands[b]:
                    if min(x1, x2) - eps <= x <= max(x1, x2) + eps and min(y1, y2) - eps <= y <= max(y1, y2) + eps:
                        dx, dy = x2 - x1, y2 - y1
                        length2 = dx * dx + dy * dy
                        t = 0.0 if length2 == 0.0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
                        if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= eps:
                            return 0
        if y < self.ymin or y > self.ymax:
            return -1
        inside = False
        for x1, y1, x2, y2 in self.bands[self._band(y)]:
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
        return 1 if inside else -1


def _contains(index: _RingIndex, hole) -> bool:
    strictly_inside = False
    for x, y in hole[:-1]:
        where = index.classify(x, y)
        if where < 0:
            return False
        strictly_inside = strictly_inside or where > 0
    return strictly_inside


def _polygons(rings) -> list[list[tuple[tuple[float, float], ...]]]:
    """DD-WX-11: group one record's rings into polygons (outer ring first, then its holes)."""
    areas = []
    for ring in rings:
        area2 = _signed_area2(ring)
        if not math.isfinite(area2) or area2 == 0.0:
            raise BoundaryImportError(DEGENERATE_RING, "a ring has zero area")
        areas.append(area2)
    outers = [i for i, a in enumerate(areas) if a < 0]  # clockwise
    holes = [i for i, a in enumerate(areas) if a > 0]   # counter-clockwise
    if not outers:
        raise BoundaryImportError(NO_OUTER_RING, "a record has no clockwise (outer) ring")
    boxes = {i: _bbox(rings[i]) for i in outers}
    indexes: dict[int, _RingIndex] = {}
    assigned: dict[int, list[int]] = {i: [] for i in outers}
    eps = TOUCH_EPS_DEG
    for h in holes:
        hb = _bbox(rings[h])
        containing = []
        for o in outers:
            ob = boxes[o]
            if not (ob[0] - eps <= hb[0] and ob[1] - eps <= hb[1] and hb[2] <= ob[2] + eps and hb[3] <= ob[3] + eps):
                continue
            if o not in indexes:
                indexes[o] = _RingIndex(rings[o])
            if _contains(indexes[o], rings[h]):
                containing.append(o)
        if not containing:
            raise BoundaryImportError(HOLE_OUTSIDE, "a hole is not inside any outer ring of its record")
        smallest = min(-areas[o] for o in containing)
        best = [o for o in containing if -areas[o] == smallest]
        if len(best) > 1:
            raise BoundaryImportError(HOLE_AMBIGUOUS, "a hole is inside two equally small outer rings")
        assigned[best[0]].append(h)
    # An outer ring inside another outer ring must lie in one of that ring's holes (an island in a lake);
    # otherwise the two polygons overlap, which a clockwise ring that should have been a hole would give.
    for inner in outers:
        ib = boxes[inner]
        for outer in outers:
            ob = boxes[outer]
            if outer == inner or not (ob[0] - eps <= ib[0] and ob[1] - eps <= ib[1] and ib[2] <= ob[2] + eps
                                      and ib[3] <= ob[3] + eps):
                continue
            if outer not in indexes:
                indexes[outer] = _RingIndex(rings[outer])
            if not _contains(indexes[outer], rings[inner]):
                continue
            for h in assigned[outer]:
                if h not in indexes:
                    indexes[h] = _RingIndex(rings[h])
            if not any(_contains(indexes[h], rings[inner]) for h in assigned[outer]):
                raise BoundaryImportError(OVERLAPPING_OUTER, "an outer ring lies inside another outer ring "
                                                             "of its record but not in one of its holes")
    return [[rings[o]] + [rings[h] for h in assigned[o]] for o in outers]


# ================================================================ convert_boundaries

def convert_boundaries(zip_bytes: bytes, *, retrieved: date, dataset: str, resource_url: str,
                       license: str) -> bytes:
    """Convert a township boundary ZIP to a `moto-town-areas/1` snapshot (bytes); see the module
    description. Arguments of the wrong type raise TypeError; anything in the ZIP that does not fit
    raises BoundaryImportError (no partial result)."""
    if type(zip_bytes) is not bytes:
        raise TypeError("boundary_import: the ZIP must be given as bytes")
    if type(retrieved) is not date:
        raise TypeError("boundary_import: retrieved must be a datetime.date (not a datetime)")
    source_text = {"dataset": _text_argument("dataset", dataset),
                   "resource_url": _text_argument("resource_url", resource_url),
                   "license": _text_argument("license", license)}
    try:
        archive = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except (zipfile.BadZipFile, ValueError, EOFError, OSError, NotImplementedError, OverflowError):
        raise BoundaryImportError(NOT_ZIP, "the bytes are not a readable ZIP") from None
    with archive:
        infos = archive.infolist()
        for info in infos:
            _check_member_name(info.orig_filename)
            _check_member_name(info.filename)
        layer, members, ignored = _layers(infos)
        _check_cpg(_read(archive, members["cpg"]))
        _check_prj(_read(archive, members["prj"]))
        rows = _parse_dbf(_read(archive, members["dbf"]))
        records, index = _parse_shp(_read(archive, members["shp"]))
        _check_shx(_read(archive, members["shx"]), index)
    if len(rows) != len(records):
        raise BoundaryImportError(RECORD_COUNT, "the .dbf and the .shp do not hold the same number of records")
    if not rows:
        raise BoundaryImportError(NO_TOWNS, "the layer has no records")
    _check_rows(rows)
    towns = []
    for (town_code, town_name, county_code, county_name), rings in zip(rows, records):
        polygons = [[[[lon, lat] for lon, lat in ring] for ring in polygon] for polygon in _polygons(rings)]
        towns.append({"town_code": town_code, "town_name": town_name, "county_code": county_code,
                      "county_name": county_name, "polygons": polygons})
    towns.sort(key=lambda town: town["town_code"])
    document = {
        "format": TOWN_AREAS_FORMAT,
        "source": {"dataset": source_text["dataset"], "resource_url": source_text["resource_url"],
                   "raw_sha256": hashlib.sha256(zip_bytes).hexdigest(), "retrieved": retrieved.isoformat(),
                   "license": source_text["license"], "layer": layer, "ignored_layers": ignored},
        "towns": towns,
    }
    text = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return (text + "\n").encode("utf-8")
