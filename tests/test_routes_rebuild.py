"""SPEC-RTE RTE-4 (Issue #27): RI-1 to RI-3 (`routes/rebuild.py`, CS-1 to CS-4).

All inputs are synthetic (E-3): positions are made by formula as x metres east and y metres north of
0 deg N, 0 deg E (open ocean), so no coordinate here is a place anyone rides. The route is built
directly as an `AdoptedRoute`; stations and waypoints have invented codes (`SYN-ST-...`) and names
(`Synthetic ...`); the pace tables come from `pace.build_pace_table` over a hand-written synthetic
derived segment table (trip ids T901 to T903, invented values). The demo route R01 comes from the
mock dataset fixture (invented values). No test opens a network connection; any socket use fails.
The cross-ticket integration through `routing.get_route` is in tests/test_integration_rte.py.
"""
from __future__ import annotations

import ast
import copy
import dataclasses
import datetime as dt
import math
import socket
import traceback
from collections.abc import Mapping
from pathlib import Path

import pytest

from moto_copilot.contracts import validate_derived_segments, validate_eta_output, validate_route_catalog
from moto_copilot.ingest import IngestParams
from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot.pace import build_pace_table, classify, compute_eta
from moto_copilot.routes import (
    CatalogRebuildError,
    CategorySchemeMismatchError,
    RouteCatalog,
    build_catalog,
    check_category_scheme,
    rebuild_catalog,
    segment_route,
)
from moto_copilot.routes import rebuild
from moto_copilot.routing import AdoptedLeg, AdoptedRoute, sha256_hex

EARTH_RADIUS_M = 6_371_000.0
TAIPEI = dt.timezone(dt.timedelta(hours=8))
BUILT = dt.datetime(2026, 11, 20, 9, 0, tzinfo=TAIPEI)
DEPART = dt.datetime(2026, 11, 22, 7, 0, tzinfo=TAIPEI)
OLD_SCHEME = "curv-tercile-80-250"      # the scheme the catalog was first built with
PACE_SCHEME = "curv-tercile-200-500"    # the scheme of the synthetic pace table (see derived_rows)
VERSION = "SYN-STATION-SNAPSHOT-1"
RS_ID, SN_ID, OTHER_ID = "RS-0123456789", "SN-0123456789", "RS-9876543210"
REBUILD_PY = Path(rebuild.__file__)

# Synthetic values that must never appear in an error (CL-RTE-1, DD-RTE-3).
SECRET = "0.0123456, 0.0234567 SYN-SECRET"
SECRETS = ("0.0123456", "0.0234567", "SYN-SECRET")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use in this module fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# --- synthetic geometry, catalog and pace table --------------------------------------------------

def at(x_m: float, y_m: float = 0.0) -> GeoPoint:
    """x metres east and y metres north of 0 deg N, 0 deg E."""
    return GeoPoint(math.degrees(y_m / EARTH_RADIUS_M), math.degrees(x_m / EARTH_RADIUS_M))


def wiggle(x: float) -> float:
    """y of the outbound shape: straight for x < 1000, then sine waves (250 m period) of 8 m and 25 m
    amplitude, so the three outbound segments have curvatures of about 0, 175 and 465 deg/km."""
    amplitude = 0.0 if x < 1000 else (8.0 if x < 2000 else 25.0)
    return amplitude * math.sin(2 * math.pi * x / 250.0)


OUT_XY = [(x, wiggle(x)) for x in range(0, 3001, 10)]            # outbound, 10 m steps in x
BACK_XY = [(3000 - x, 140.0) for x in range(0, 3026, 25)]        # return: straight along y = 140


def round_trip(route_id: str = RS_ID) -> AdoptedRoute:
    return AdoptedRoute(route_id, "routing", "round_trip", SN_ID, None, None, None,
                        (AdoptedLeg("outbound", tuple(at(*p) for p in OUT_XY), 0, ()),
                         AdoptedLeg("return", tuple(at(*p) for p in BACK_XY), 0, ())))


ROUTE = round_trip()


def station(ref: str, x: float, y: float, *, on_freeway: bool = False) -> dict:
    p = at(x, y)
    return {"station_ref": ref, "name": f"Synthetic {ref}", "lat": p.lat, "lon": p.lon, "on_freeway": on_freeway}


def waypoint(name: str, x: float, y: float) -> dict:
    p = at(x, y)
    return {"name": name, "lat": p.lat, "lon": p.lon}


STATIONS = [station("SYN-ST-BOTH", 2400, 75), station("SYN-ST-OUT", 700, -100),
            station("SYN-ST-FWY", 1200, 0, on_freeway=True), station("SYN-ST-FAR", 600, 420)]
WAYPOINTS = {"outbound": [waypoint("Synthetic via A", 1500, 0)], "return": [waypoint("Synthetic via A", 1500, 0)]}
NAME = "Synthetic origin - Synthetic destination"
INPUTS = dict(stations=STATIONS, station_snapshot_version=VERSION, waypoints=WAYPOINTS, name=NAME)


def old_catalog(route: AdoptedRoute = ROUTE) -> RouteCatalog:
    return build_catalog(route, OLD_SCHEME, **INPUTS)


# Curvatures (deg/km) of the six segments of each synthetic pace trip T901 .. T903: two below 200,
# two from 200 to under 500, two of 500 or more. Sorted, the 18 values have 200 at position 6 and
# 500 at position 12, so the recomputed terciles (CL-B1-4 item 2) are exactly 200 and 500.
TRIP_CURVATURES = {"T901": [5, 200, 500, 40, 260, 650], "T902": [6, 201, 501, 41, 261, 651],
                   "T903": [7, 202, 502, 42, 262, 652]}
MOVING_S = {"C1": 50.0, "C2": 72.0, "C3": 100.0}     # 1000 m in 50 s, 72 s and 100 s


def derived_rows() -> list[dict]:
    """A synthetic public derived segment table (contract 1): invented trips and values."""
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


def pace_table() -> tuple[dict, list[dict]]:
    rows = derived_rows()
    assert validate_derived_segments(rows, "public") == []
    header, categories = build_pace_table(rows, sorted(TRIP_CURVATURES), pace_version="user-01", min_segments=2,
                                          built_at=BUILT)
    assert header["category_scheme"] == PACE_SCHEME
    return header, categories


PACE_HEADER, PACE_CATEGORIES = pace_table()


def header_with(scheme) -> dict:
    return {**PACE_HEADER, "category_scheme": scheme}


def records(catalog: RouteCatalog):
    return (copy.deepcopy(catalog.route), copy.deepcopy(list(catalog.route_segments)),
            copy.deepcopy(list(catalog.checkpoints)), catalog.station_snapshot_version)


@pytest.fixture
def build_calls(monkeypatch):
    """Records every call of build_catalog made by rebuild.py (and still builds)."""
    calls = []

    def spy(*args, **kwargs):
        calls.append((args, kwargs))
        return build_catalog(*args, **kwargs)

    monkeypatch.setattr(rebuild, "build_catalog", spy)
    return calls


def assert_clean(error: BaseException, kind: type, reason: str | None = None) -> None:
    """The error is exactly `kind`, has a fixed reason, carries no secret and has no chain."""
    assert type(error) is kind
    assert vars(error) == {"reason": error.reason}
    if reason is not None:
        assert error.reason == reason
    text = "".join(traceback.format_exception(error)) + str(error) + repr(error) + repr(error.args)
    for secret in SECRETS:
        assert secret not in text
    assert error.__cause__ is None and error.__context__ is None


def raises_in_both(kind: type, call, reason: str | None = None) -> BaseException:
    """`call()` raises `kind` both in a plain call and while the caller handles another exception."""
    with pytest.raises(kind) as plain:
        call()
    assert_clean(plain.value, kind, reason)
    try:
        raise LookupError(SECRET)
    except LookupError:
        with pytest.raises(kind) as inside:
            call()
    assert_clean(inside.value, kind, reason)
    assert plain.value.reason == inside.value.reason
    return plain.value


# --- AC(1) RI-1 (CS-1) ---------------------------------------------------------------------------

def test_ac1_ri1_different_schemes_raise_the_ri1_error():
    catalog = old_catalog()
    error = raises_in_both(CategorySchemeMismatchError, lambda: check_category_scheme(catalog, PACE_HEADER),
                           rebuild.CATEGORY_SCHEMES_DIFFER)
    assert not isinstance(error, CatalogRebuildError)


def test_ac1_cs1_the_same_scheme_passes_the_check():
    catalog = old_catalog()
    assert check_category_scheme(catalog, header_with(OLD_SCHEME)) is None
    rebuilt = rebuild_catalog(catalog, PACE_HEADER, ROUTE, **INPUTS)
    assert check_category_scheme(rebuilt, PACE_HEADER) is None


@pytest.mark.parametrize("scheme", ["curv-tercile-80-251", "curv-tercile-8-250", "curv-tercile-250-250"])
def test_ac1_cs1_any_character_difference_is_ri1(scheme):
    with pytest.raises(CategorySchemeMismatchError):
        check_category_scheme(old_catalog(), header_with(scheme))


def test_cl_rte4_ri1_and_ri3_are_separate_types():
    assert not issubclass(CategorySchemeMismatchError, CatalogRebuildError)
    assert not issubclass(CatalogRebuildError, CategorySchemeMismatchError)
    assert issubclass(CategorySchemeMismatchError, ValueError) and issubclass(CatalogRebuildError, ValueError)


def test_cs4_a_catalog_rejected_by_the_guard_is_not_returned_and_compute_eta_does_not_check_by_itself():
    """CS-4: compute_eta accepts the old catalog (it does not compare schemes), so the guard is what
    stops it: check raises RI-1, and rebuilding without geometry raises RI-3 and returns nothing."""
    catalog = old_catalog()
    header, _ = compute_eta(catalog.route, list(catalog.route_segments), list(catalog.checkpoints), PACE_HEADER,
                            PACE_CATEGORIES, plan_id="P-SYN-OLD", departure_time=DEPART, breaks=[],
                            computed_at=BUILT)
    assert header["status"] == "ok"  # pace.compute_eta itself would mix old categories with the new pace
    with pytest.raises(CategorySchemeMismatchError):
        check_category_scheme(catalog, PACE_HEADER)
    result = "unset"
    with pytest.raises(CatalogRebuildError):
        result = rebuild_catalog(catalog, PACE_HEADER, None, **INPUTS)
    assert result == "unset"


# --- AC(2) RI-2 (CS-2) ---------------------------------------------------------------------------

def test_ac2_ri2_the_rebuilt_catalog_uses_the_pace_tables_scheme_and_keeps_everything_else(build_calls):
    catalog = old_catalog()
    before = records(catalog)
    rebuilt = rebuild_catalog(catalog, PACE_HEADER, ROUTE, **INPUTS)
    assert len(build_calls) == 1
    args, kwargs = build_calls[0]
    assert args[0] is ROUTE and args[1] == PACE_SCHEME and type(args[1]) is str
    assert kwargs == INPUTS

    assert rebuilt is not catalog and type(rebuilt) is RouteCatalog
    assert rebuilt.route["category_scheme"] == PACE_SCHEME == PACE_HEADER["category_scheme"]
    segmented = segment_route(ROUTE, PACE_SCHEME)
    for record, curvature in zip(rebuilt.route_segments, segmented.curvatures):
        assert min(abs(curvature - 200), abs(curvature - 500)) > 5   # no category is decided by a hair
        assert record["seg_category"] == classify(curvature, 200, 500)
    old_categories = [s["seg_category"] for s in catalog.route_segments]
    new_categories = [s["seg_category"] for s in rebuilt.route_segments]
    assert old_categories == ["C1", "C2", "C3", "C1", "C1", "C1"]
    assert new_categories == ["C1", "C1", "C2", "C1", "C1", "C1"]

    # the number of segments, their lengths, ends and the checkpoints are the same
    strip = lambda segs: [{k: v for k, v in s.items() if k != "seg_category"} for s in segs]
    assert strip(rebuilt.route_segments) == strip(catalog.route_segments)
    assert list(rebuilt.checkpoints) == list(catalog.checkpoints)
    same = lambda r: {k: v for k, v in r.items() if k not in ("category_scheme", "catalog_version")}
    assert same(rebuilt.route) == same(catalog.route)
    assert rebuilt.station_snapshot_version == catalog.station_snapshot_version
    assert rebuilt.catalog_version != catalog.catalog_version

    # RC-3 with builder "rte-1" (CL-RTE-5 item 4), recomputed here
    scope = {"builder": "rte-1", "route": {k: v for k, v in rebuilt.route.items() if k != "catalog_version"},
             "route_segments": list(rebuilt.route_segments), "checkpoints": list(rebuilt.checkpoints),
             "station_snapshot_version": VERSION}
    assert rebuilt.catalog_version == "cat-" + sha256_hex(scope)[:10]
    assert validate_route_catalog([rebuilt.route], list(rebuilt.route_segments), list(rebuilt.checkpoints)) == []
    assert records(catalog) == before   # the existing catalog was only read

    # then pace.compute_eta works with the rebuilt catalog and the new pace table
    eta_header, eta_rows = compute_eta(rebuilt.route, list(rebuilt.route_segments), list(rebuilt.checkpoints),
                                       PACE_HEADER, PACE_CATEGORIES, plan_id="P-SYN-RI2", departure_time=DEPART,
                                       breaks=[], computed_at=BUILT)
    assert eta_header["status"] == "ok" and eta_header["catalog_version"] == rebuilt.catalog_version
    assert validate_eta_output([eta_header], eta_rows, [rebuilt.route], list(rebuilt.route_segments),
                               list(rebuilt.checkpoints), PACE_HEADER, PACE_CATEGORIES) == []


def test_ac2_a_rebuild_with_a_one_way_target_gpx_catalog():
    route = AdoptedRoute("RG-0123456789", "target_gpx", "one_way", None, None, None, None,
                         (AdoptedLeg("outbound", tuple(at(*p) for p in OUT_XY), 0, ()),))
    catalog = build_catalog(route, OLD_SCHEME, stations=STATIONS, station_snapshot_version=VERSION)
    rebuilt = rebuild_catalog(catalog, PACE_HEADER, route, stations=STATIONS, station_snapshot_version=VERSION)
    assert rebuilt.route["category_scheme"] == PACE_SCHEME and rebuilt.route["name"] == catalog.route["name"]
    assert [s["seg_category"] for s in rebuilt.route_segments] == ["C1", "C1", "C2"]
    assert list(rebuilt.checkpoints) == list(catalog.checkpoints)
    check_category_scheme(rebuilt, PACE_HEADER)


# --- AC(3) RI-3 (CS-3) ---------------------------------------------------------------------------

def other_route_geometry() -> AdoptedRoute:
    return round_trip(OTHER_ID)


def like_route(cls: type) -> AdoptedRoute:
    """An instance of the AdoptedRoute subclass `cls` with the fields of ROUTE."""
    return cls(*[getattr(ROUTE, field.name) for field in dataclasses.fields(AdoptedRoute)])


@pytest.mark.parametrize("case", ["none", "other_route_id", "not_a_route", "a_mapping"])
def test_ac3_ri3_without_usable_geometry(case, build_calls):
    geometry = {"none": None, "other_route_id": other_route_geometry(), "not_a_route": "SYN-SECRET",
                "a_mapping": {"route_id": RS_ID}}[case]
    catalog = old_catalog()
    before = records(catalog)
    reason = {"none": rebuild.NO_GEOMETRY, "other_route_id": rebuild.GEOMETRY_OF_ANOTHER_ROUTE,
              "not_a_route": rebuild.INVALID_GEOMETRY, "a_mapping": rebuild.INVALID_GEOMETRY}[case]
    result = "unset"

    def call():
        nonlocal result
        result = rebuild_catalog(catalog, PACE_HEADER, geometry, **INPUTS)

    error = raises_in_both(CatalogRebuildError, call, reason)
    assert not isinstance(error, CategorySchemeMismatchError)
    assert result == "unset" and build_calls == []
    assert records(catalog) == before


SG5_BAD = ["curv-spike0-80-250", "curv-tercile-080-250", "curv-tercile-500-200", "curv-tercile-200",
           "curv-tercile-２００-500", "curv-tercile-200-500\n", "", "curv-mock", None, 200, ["curv-tercile-200-500"]]


@pytest.mark.parametrize("scheme", SG5_BAD)
def test_ac3_ri3_a_pace_scheme_that_does_not_match_sg5(scheme, build_calls):
    catalog = old_catalog()
    before = records(catalog)
    for call in (lambda: rebuild_catalog(catalog, header_with(scheme), ROUTE, **INPUTS),
                 lambda: check_category_scheme(catalog, header_with(scheme))):
        raises_in_both(CatalogRebuildError, call, rebuild.INVALID_CATEGORY_SCHEME)
    assert build_calls == [] and records(catalog) == before


def test_ac3_cl_rte3_a_pace_header_without_category_scheme_or_not_a_mapping_is_ri3(build_calls):
    catalog = old_catalog()
    missing = {k: v for k, v in PACE_HEADER.items() if k != "category_scheme"}
    for header, reason in ((missing, rebuild.MISSING_CATEGORY_SCHEME), (None, rebuild.INVALID_PACE_HEADER),
                           ([("category_scheme", PACE_SCHEME)], rebuild.INVALID_PACE_HEADER),
                           (PACE_SCHEME, rebuild.INVALID_PACE_HEADER)):
        for call in (lambda: rebuild_catalog(catalog, header, ROUTE, **INPUTS),
                     lambda: check_category_scheme(catalog, header)):
            raises_in_both(CatalogRebuildError, call, reason)
    assert build_calls == []


def mock_r01(data) -> RouteCatalog:
    route = next(r for r in data["routes"] if r["route_id"] == "R01")
    assert route["route_source"] == "trip"
    return RouteCatalog(route=route, route_segments=tuple(s for s in data["route_segments"] if s["route_id"] == "R01"),
                        checkpoints=tuple(c for c in data["checkpoints"] if c["route_id"] == "R01"),
                        station_snapshot_version="SYN-MOCK-SNAPSHOT")


def test_ac3_ri3_the_mock_demo_route_r01_with_a_different_scheme(data, build_calls):
    catalog = mock_r01(data)
    before = records(catalog)
    assert catalog.route["category_scheme"] == "curv-mock" != PACE_SCHEME
    trip_geometry = AdoptedRoute("R01", "trip", "one_way", None, None, None, None,
                                 (AdoptedLeg("outbound", tuple(at(*p) for p in OUT_XY), 0, ()),))
    for geometry in (None, trip_geometry, ROUTE):
        raises_in_both(CatalogRebuildError, lambda: rebuild_catalog(catalog, PACE_HEADER, geometry, **INPUTS),
                       rebuild.ROUTE_SOURCE_NOT_REBUILDABLE)
    with pytest.raises(CategorySchemeMismatchError):
        check_category_scheme(catalog, PACE_HEADER)
    # the mock pace header has the same text, but it is not SG-5: RI-3 in both functions (CL-RTE-3 item 3)
    assert data["pace_header"]["category_scheme"] == "curv-mock"
    for call in (lambda: rebuild_catalog(catalog, data["pace_header"], None, **INPUTS),
                 lambda: check_category_scheme(catalog, data["pace_header"])):
        raises_in_both(CatalogRebuildError, call, rebuild.INVALID_CATEGORY_SCHEME)
    assert build_calls == [] and records(catalog) == before


@pytest.mark.parametrize("source", ["trip", "unknown", "Routing"])
def test_ac3_cs3_only_routing_and_target_gpx_catalogs_are_rebuilt(source, build_calls):
    catalog = old_catalog()
    fake = RouteCatalog(route={**catalog.route, "route_source": source}, route_segments=catalog.route_segments,
                        checkpoints=catalog.checkpoints, station_snapshot_version=VERSION)
    raises_in_both(CatalogRebuildError, lambda: rebuild_catalog(fake, PACE_HEADER, ROUTE, **INPUTS),
                   rebuild.ROUTE_SOURCE_NOT_REBUILDABLE)
    assert build_calls == []


@pytest.mark.parametrize("change", ["stations_none", "bad_station", "bad_waypoints", "bad_name", "bad_version",
                                    "broken_leg", "waypoint_off_route"])
def test_ac3_ri3_when_build_catalog_fails_nothing_is_returned(change, build_calls):
    """C-25-5: CatalogError and SegmentingError from build_catalog both become RI-3."""
    catalog = old_catalog()
    before = records(catalog)
    inputs = dict(INPUTS)
    geometry = ROUTE
    if change == "stations_none":
        inputs["stations"] = None
    elif change == "bad_station":
        inputs["stations"] = STATIONS + [{"station_ref": "SYN-ST-X", "name": None, "lat": math.nan, "lon": 0.0,
                                          "on_freeway": False}]
    elif change == "bad_waypoints":
        inputs["waypoints"] = {"outbound": []}
    elif change == "bad_name":
        inputs["name"] = ""
    elif change == "bad_version":
        inputs["station_snapshot_version"] = ""
    elif change == "broken_leg":
        geometry = AdoptedRoute(RS_ID, "routing", "round_trip", SN_ID, None, None, None,
                                (ROUTE.legs[0], AdoptedLeg("return", (at(0, 0),), 0, ())))
    elif change == "waypoint_off_route":
        inputs["waypoints"] = {"outbound": [waypoint("Synthetic far", 1500, 900)], "return": []}
    result = "unset"

    def call():
        nonlocal result
        result = rebuild_catalog(catalog, PACE_HEADER, geometry, **inputs)

    raises_in_both(CatalogRebuildError, call, rebuild.REBUILD_FAILED)
    assert result == "unset" and len(build_calls) == 2
    assert records(catalog) == before


class ShiftingRoute(AdoptedRoute):
    """An AdoptedRoute whose route_id is the catalog's on the first read; afterwards it is another
    route (with a matching snapshot_id, so build_catalog itself succeeds)."""

    def __getattribute__(self, name):
        reads = object.__getattribute__(self, "__dict__").setdefault("_reads", [])
        if name == "route_id":
            reads.append(1)
            return RS_ID if len(reads) == 1 else OTHER_ID
        if name == "snapshot_id" and reads:
            return "SN-9876543210"
        return object.__getattribute__(self, name)


def test_ac3_h4_a_geometry_that_changes_its_route_id_after_the_check_gives_no_catalog():
    catalog = old_catalog()
    raises_in_both(CatalogRebuildError, lambda: rebuild_catalog(catalog, PACE_HEADER, like_route(ShiftingRoute), **INPUTS),
                   rebuild.REBUILT_CATALOG_DOES_NOT_MATCH)


# --- AC(4) the same scheme: the existing catalog as it is ----------------------------------------

def test_ac4_the_same_scheme_returns_the_existing_catalog_and_does_not_rebuild(build_calls):
    catalog = build_catalog(ROUTE, PACE_SCHEME, **INPUTS)
    before = records(catalog)
    assert rebuild_catalog(catalog, PACE_HEADER, ROUTE, **INPUTS) is catalog
    # the other inputs are not read: none of them is needed
    assert rebuild_catalog(catalog, PACE_HEADER, None, stations=None, station_snapshot_version=None) is catalog
    assert build_calls == [] and records(catalog) == before


# --- R-27-1 (CL-RTE-1, CL-RTE-3, CL-RTE-4): the caller's objects -----------------------------------

class Boom(Exception):
    pass


def failing(kind: type = ValueError):
    def fail(*args, **kwargs):
        raise kind(SECRET)
    return fail


class RaisingDict(dict):
    """A dict whose `in` or `[]` raises."""

    def __init__(self, data, *, contains=None, getitem=None):
        super().__init__(data)
        self._contains, self._getitem = contains, getitem

    def __contains__(self, key):
        if self._contains is not None:
            raise self._contains(SECRET)
        return super().__contains__(key)

    def __getitem__(self, key):
        if self._getitem is not None:
            raise self._getitem(SECRET)
        return super().__getitem__(key)


class AbcHeader(Mapping):
    """A plain collections.abc.Mapping; `[]` raises the given exception (any type)."""

    def __init__(self, data, error=None):
        self._data, self._error = data, error

    def __getitem__(self, key):
        if self._error is not None:
            raise self._error
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class BadBool:
    def __bool__(self):
        raise ValueError(SECRET)


class BadBoolDict(dict):
    def __contains__(self, key):
        return BadBool()


class LoudStr(str):
    """A string whose own comparison, hash and conversion always fail: they must never be used."""

    def __eq__(self, other):
        raise ValueError(SECRET)

    __ne__ = __eq__

    def __hash__(self):
        raise ValueError(SECRET)

    def __str__(self):
        raise ValueError(SECRET)


class EqualToAll(str):
    """A string that claims to equal everything."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False

    __hash__ = str.__hash__


class FakeClass:
    """Not a mapping; its `__class__` claims to be dict or raises."""

    def __init__(self, error=None):
        self._error = error

    @property
    def __class__(self):
        if self._error is not None:
            raise self._error(SECRET)
        return dict


def caller_error_headers():
    """Pace headers whose reading raises (each case: the header and the expected reason)."""
    data = dict(PACE_HEADER)
    return {
        "contains_raises": RaisingDict(data, contains=ValueError),
        "contains_raises_keyerror": RaisingDict(data, contains=KeyError),
        "getitem_raises": RaisingDict(data, getitem=ValueError),
        "getitem_raises_typeerror": RaisingDict(data, getitem=TypeError),
        "getitem_raises_ri1_type": AbcHeader(data, CategorySchemeMismatchError("category_schemes_differ", SECRET)),
        "getitem_raises_ri3_type": AbcHeader(data, CatalogRebuildError("rebuild_failed", SECRET)),
        "getitem_raises_boom": AbcHeader(data, Boom(SECRET)),
        "contains_returns_bad_bool": BadBoolDict(data),
        "value_str_raises_in_its_own_methods_but_differs": {**data, "category_scheme": LoudStr(PACE_SCHEME + " ")},
    }


@pytest.mark.parametrize("case", list(caller_error_headers()))
def test_r27_1_a_pace_header_that_raises_is_ri3_never_the_same_and_never_rebuilt(case, build_calls):
    header = caller_error_headers()[case]
    catalog = build_catalog(ROUTE, PACE_SCHEME, **INPUTS)   # its scheme equals the header's text
    before = records(catalog)
    if case == "value_str_raises_in_its_own_methods_but_differs":
        # the value is read as a plain copy: its own methods never run; the text is not SG-5 -> RI-3
        expected = rebuild.INVALID_CATEGORY_SCHEME
    else:
        expected = rebuild.UNREADABLE_PACE_HEADER
    result = "unset"

    def rebuild_call():
        nonlocal result
        result = rebuild_catalog(catalog, header, ROUTE, **INPUTS)

    for call in (rebuild_call, lambda: check_category_scheme(catalog, header)):
        error = raises_in_both(CatalogRebuildError, call, expected)
        assert not isinstance(error, CategorySchemeMismatchError)
    assert result == "unset" and build_calls == [] and records(catalog) == before


def test_r27_1_a_scheme_value_is_compared_as_a_plain_copy():
    """A string subclass cannot make two schemes look the same (or different) with its own methods."""
    catalog = old_catalog()
    with pytest.raises(CategorySchemeMismatchError):
        check_category_scheme(catalog, header_with(EqualToAll(PACE_SCHEME)))
    assert check_category_scheme(catalog, header_with(LoudStr(OLD_SCHEME))) is None
    assert rebuild_catalog(catalog, header_with(LoudStr(OLD_SCHEME)), None, **INPUTS) is catalog
    rebuilt = rebuild_catalog(catalog, header_with(LoudStr(PACE_SCHEME)), ROUTE, **INPUTS)
    assert type(rebuilt.route["category_scheme"]) is str and rebuilt.route["category_scheme"] == PACE_SCHEME


@pytest.mark.parametrize("error", [None, AttributeError, ValueError, KeyError])
def test_r27_1_cl_rte4_the_kind_of_a_header_is_decided_from_its_type_not_its_class_attribute(error):
    """The same object gives the same reason whatever its `__class__` does (CL-RTE-4 item 1)."""
    for call in (lambda: check_category_scheme(old_catalog(), FakeClass(error)),
                 lambda: rebuild_catalog(old_catalog(), FakeClass(error), ROUTE, **INPUTS)):
        raises_in_both(CatalogRebuildError, call, rebuild.INVALID_PACE_HEADER)


def test_cl_rte3_a_key_the_callers_mapping_hides_internally_is_missing_not_the_same(build_calls):
    """collections.abc.Mapping.__contains__ turns a KeyError of `[]` into False: missing -> RI-3."""
    header = AbcHeader(dict(PACE_HEADER), KeyError(SECRET))
    catalog = build_catalog(ROUTE, PACE_SCHEME, **INPUTS)
    for call in (lambda: rebuild_catalog(catalog, header, ROUTE, **INPUTS),
                 lambda: check_category_scheme(catalog, header)):
        raises_in_both(CatalogRebuildError, call, rebuild.MISSING_CATEGORY_SCHEME)
    assert build_calls == []


def caller_error_catalogs():
    catalog = old_catalog()
    route = dict(catalog.route)

    def with_route(record):
        return RouteCatalog(route=record, route_segments=catalog.route_segments, checkpoints=catalog.checkpoints,
                            station_snapshot_version=VERSION)

    class RaisingCatalog(RouteCatalog):
        def __getattribute__(self, name):
            if name == "route":
                raise ValueError(SECRET)
            return object.__getattribute__(self, name)

    return {
        "route_contains_raises": (with_route(RaisingDict(route, contains=ValueError)), rebuild.UNREADABLE_CATALOG),
        "route_getitem_raises_ri1_type": (with_route(AbcHeader(route, CategorySchemeMismatchError("x", SECRET))),
                                          rebuild.UNREADABLE_CATALOG),
        "route_property_raises": (RaisingCatalog(route=route, route_segments=(), checkpoints=(),
                                                 station_snapshot_version=VERSION), rebuild.UNREADABLE_CATALOG),
        "route_scheme_bad_bool": (with_route(BadBoolDict(route)), rebuild.UNREADABLE_CATALOG),
        "route_not_a_mapping": (with_route([("category_scheme", OLD_SCHEME)]), rebuild.INVALID_CATALOG),
        "route_without_scheme": (with_route({k: v for k, v in route.items() if k != "category_scheme"}),
                                 rebuild.INVALID_CATALOG),
        "route_scheme_not_a_string": (with_route({**route, "category_scheme": 250}), rebuild.INVALID_CATALOG),
        "not_a_route_catalog": ({"route": route}, rebuild.INVALID_CATALOG),
        "none": (None, rebuild.INVALID_CATALOG),
    }


@pytest.mark.parametrize("case", list(caller_error_catalogs()))
def test_r27_1_cl_rte4_a_catalog_that_cannot_be_read_is_ri3_never_the_same_and_never_rebuilt(case, build_calls):
    catalog, reason = caller_error_catalogs()[case]
    for header in (PACE_HEADER, header_with(OLD_SCHEME)):
        for call in (lambda: rebuild_catalog(catalog, header, ROUTE, **INPUTS),
                     lambda: check_category_scheme(catalog, header)):
            error = raises_in_both(CatalogRebuildError, call, reason)
            assert not isinstance(error, CategorySchemeMismatchError)
    assert build_calls == []


def test_r27_1_a_geometry_that_raises_while_read_is_ri3():
    class RaisingRoute(AdoptedRoute):
        def __getattribute__(self, name):
            if name == "route_id":
                raise CategorySchemeMismatchError("category_schemes_differ", SECRET)
            return object.__getattribute__(self, name)

    geometry = like_route(RaisingRoute)
    raises_in_both(CatalogRebuildError, lambda: rebuild_catalog(old_catalog(), PACE_HEADER, geometry, **INPUTS),
                   rebuild.UNREADABLE_GEOMETRY)


def test_r27_1_a_station_object_that_raises_inside_build_catalog_is_ri3_without_its_message():
    class RaisingStation(dict):
        def __getitem__(self, key):
            raise CategorySchemeMismatchError("category_schemes_differ", SECRET)

    stations = STATIONS + [RaisingStation(STATIONS[0])]
    raises_in_both(CatalogRebuildError, lambda: rebuild_catalog(old_catalog(), PACE_HEADER, ROUTE,
                                                                **{**INPUTS, "stations": stations}),
                   rebuild.REBUILD_FAILED)


@pytest.mark.parametrize("where", ["header", "catalog", "geometry"])
def test_r27_1_exceptions_that_are_not_exception_subclasses_pass(where):
    catalog = old_catalog()
    header = PACE_HEADER
    geometry = ROUTE
    if where == "header":
        header = RaisingDict(dict(PACE_HEADER), getitem=KeyboardInterrupt)
    elif where == "catalog":
        catalog = RouteCatalog(route=RaisingDict(dict(catalog.route), contains=KeyboardInterrupt),
                               route_segments=(), checkpoints=(), station_snapshot_version=VERSION)
    else:
        class Interrupting(AdoptedRoute):
            def __getattribute__(self, name):
                if name == "route_id":
                    raise KeyboardInterrupt
                return object.__getattribute__(self, name)

        geometry = like_route(Interrupting)
    with pytest.raises(KeyboardInterrupt):
        rebuild_catalog(catalog, header, geometry, **INPUTS)


def test_dd_rte3_error_messages_hold_no_scheme_text_or_route_id():
    catalog = old_catalog()
    errors = []
    for call in (lambda: check_category_scheme(catalog, PACE_HEADER),
                 lambda: rebuild_catalog(catalog, PACE_HEADER, other_route_geometry(), **INPUTS),
                 lambda: rebuild_catalog(catalog, header_with("curv-tercile-9-8"), ROUTE, **INPUTS)):
        with pytest.raises((CategorySchemeMismatchError, CatalogRebuildError)) as info:
            call()
        errors.append(info.value)
    for error in errors:
        text = str(error) + repr(error)
        for value in (OLD_SCHEME, PACE_SCHEME, "curv-tercile-9-8", RS_ID, OTHER_ID, SN_ID):
            assert value not in text


# --- AC(7) imports and calls of rebuild.py ---------------------------------------------------------

FORBIDDEN_IMPORTS = ("moto_copilot.pace", "experiments", "http", "urllib", "requests", "httpx", "socket", "aiohttp",
                     "logging")


def test_ac7_rebuild_py_imports_no_pace_experiments_http_or_logging_and_opens_or_writes_nothing():
    tree = ast.parse(REBUILD_PY.read_text(encoding="utf-8"))
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:  # relative: ..x inside moto_copilot.routes
                parent = ["moto_copilot", "routes"][: max(0, 2 - (node.level - 1))]
                base = ".".join(parent + ([base] if base else []))
            imported.append(base)
            imported += [f"{base}.{alias.name}" for alias in node.names]
    for name in imported:
        for bad in FORBIDDEN_IMPORTS:
            assert not (name == bad or name.startswith(bad + ".")), name
        assert not name.startswith("moto_copilot.routes.catalog")
    assert "moto_copilot.routes.checkpoints" in imported and "moto_copilot.routing" in imported
    calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            calls.add(func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else "")
    for bad in ("open", "write", "write_text", "write_bytes", "writelines", "mkdir", "unlink", "remove", "rename",
                "replace", "print", "getLogger", "basicConfig", "info", "warning", "error", "debug", "exception",
                "urlopen", "exec", "eval", "__import__", "import_module", "getenv", "system", "popen"):
        assert bad not in calls, bad
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            assert node.attr not in ("environ", "stdout", "stderr"), node.attr
