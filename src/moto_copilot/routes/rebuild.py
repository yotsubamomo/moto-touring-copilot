"""The guard between a route catalog and a pace table: RI-1 to RI-3 (SPEC-RTE RTE-4, CS-1 to CS-4).

A route catalog's segment categories come from the `category_scheme` it was built with; a pace table
gives speeds per category of its own `category_scheme`. An ETA is only meaningful when the two are the
same, so this module never lets old categories meet a new pace table:

- CS-1 (RI-1): `check_category_scheme(catalog, pace_header)` compares the catalog's `category_scheme`
  with the pace table header's, character by character. When they differ it raises
  `CategorySchemeMismatchError`: no ETA is to be computed with this catalog.
- CS-2 (RI-2): `rebuild_catalog(catalog, pace_header, route, *, stations, station_snapshot_version,
  waypoints=None, name=None)` returns the existing catalog object itself when the two schemes are the
  same (nothing is rebuilt). When they differ and the route geometry is given, it calls RTE-2's
  `build_catalog` with the pace table's `category_scheme` and the other inputs given here (the same
  inputs as `build_catalog`) and returns the new catalog: its `category_scheme` is the pace table's,
  its segments are classified with the pace table's thresholds, and its `catalog_version` changes
  with them (RC-3, CL-RTE-5; the `builder` value is RTE-2's and is not changed here).
- CS-3 (RI-3): `CatalogRebuildError` when no consistent catalog can be produced: the geometry is
  `None`; the geometry is not an `AdoptedRoute` or belongs to another `route_id`; the catalog is a
  demo route (`route_source = trip`, or any source other than `routing` and `target_gpx`), which has no
  usable geometry; `build_catalog` fails for any reason; or the rebuilt catalog is not the catalog of
  the same `route_id` with the pace table's scheme. Nothing is returned then, and the existing
  catalog is not modified. Old categories are never paired with the new pace.
- CS-4: `pace.compute_eta` does not compare the two schemes, and `routes` does not import `pace`.
  The program calls this guard before every ETA (G-PLN, TI-RTE-PLN-1); a catalog that the guard
  rejected is never handed on, because no catalog is returned.

The pace table header (CL-RTE-3 item 3): it must be a mapping with a `category_scheme` that is a
string of the form `curv-tercile-<c1>-<c2>` (SG-5, checked with RTE-1's `parse_category_scheme`).
A header without that key, with a non-string value or with a value that does not match SG-5 is an
RI-3 error in both functions, also when the catalog carries the same text. A header that cannot be
read is an RI-3 error too, never "the same scheme" and never a reason to rebuild (CL-RTE-4 item 4).
The catalog must be a `RouteCatalog` whose route record is a mapping with string `route_id`,
`route_source` and `category_scheme`; otherwise RI-3 as well. Only those keys are looked up.

RI-1 and RI-3 are separate exception types and neither is a subclass of the other (CL-RTE-4 item 4):
`CategorySchemeMismatchError` means only "both schemes were read and they differ".

Reading what the caller supplied (CL-RTE-1, CL-RTE-3, CL-RTE-4): every operation on the pace header,
the catalog and the route geometry runs inside `_call`, through a reader that only reads and returns
this module's own plain values (exact `str` copies made with `str.__str__`). Any `Exception` raised
there, whatever its type (a `CategorySchemeMismatchError` or `CatalogRebuildError` raised by the
caller's code included), is replaced by a new `CatalogRebuildError` with a fixed reason. Kinds are
decided from `type(value)`, never from the object's own `__class__`, so none of the caller's code runs
for that decision. The comparison runs on the plain copies, so a caller's string with its own `__eq__`
cannot make two schemes look the same. A key is present when `key in mapping` says so; an exception
that the caller's mapping handles internally cannot be observed (CL-RTE-3). The errors of this module
carry no chain (`__cause__` and `__context__` are `None`), also when the caller calls it while it is
handling another exception. Exceptions that are not `Exception` subclasses (for example
`KeyboardInterrupt`) pass. The reason codes are this module's diagnostic labels; the contract is the
distinction between RI-1, RI-3 and a returned catalog.

Privacy (DD-RTE-3): the route may start next to the rider's home. This module opens no file, sends no
request and does not log. Error messages carry only a fixed reason and a fixed text: never a
coordinate, a scheme string, a station or waypoint value, a `route_id` or a path. The returned catalog
carries the segment end coordinates (contract 2); whether it is kept is the caller's choice. The
records of a catalog are dicts (C-25-4); this module only reads them.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from ..routing import AdoptedRoute
from .checkpoints import RouteCatalog, build_catalog
from .segmenting import parse_category_scheme

REBUILDABLE_SOURCES = ("routing", "target_gpx")  # CS-3: a `trip` demo route has no usable geometry

# Reason codes (fixed strings; never a coordinate, a scheme string or any value of the caller's).
CATEGORY_SCHEMES_DIFFER = "category_schemes_differ"                  # RI-1
UNREADABLE_PACE_HEADER = "unreadable_pace_header"                    # RI-3 from here on
INVALID_PACE_HEADER = "invalid_pace_header"
MISSING_CATEGORY_SCHEME = "missing_category_scheme"
INVALID_CATEGORY_SCHEME = "invalid_category_scheme"
UNREADABLE_CATALOG = "unreadable_catalog"
INVALID_CATALOG = "invalid_catalog"
ROUTE_SOURCE_NOT_REBUILDABLE = "route_source_not_rebuildable"
NO_GEOMETRY = "no_geometry"
UNREADABLE_GEOMETRY = "unreadable_geometry"
INVALID_GEOMETRY = "invalid_geometry"
GEOMETRY_OF_ANOTHER_ROUTE = "geometry_of_another_route"
REBUILD_FAILED = "rebuild_failed"
REBUILT_CATALOG_DOES_NOT_MATCH = "rebuilt_catalog_does_not_match"

_MISSING = object()
_CATALOG_FIELDS = ("route_id", "route_source", "category_scheme")


class CategorySchemeMismatchError(ValueError):
    """RI-1: the catalog's and the pace table's `category_scheme` differ. `reason` is a fixed code."""

    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


class CatalogRebuildError(ValueError):
    """RI-3: no catalog consistent with the pace table can be given. `reason` is a fixed code."""

    def __init__(self, reason: str, detail: str):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


_ERRORS = (CategorySchemeMismatchError, CatalogRebuildError)


def _detached(error: Exception) -> Exception:
    """The module's own error with no chain: `__cause__` and `__context__` cleared.

    An error raised while the caller is already handling another exception gets that exception as
    its `__context__`. The public functions clear both fields and re-raise the same object inside the
    handler for that object, where Python does not set `__context__` again.
    """
    error.__cause__ = None
    error.__context__ = None
    error.__suppress_context__ = False
    return error


# --- reading what the caller supplied (CL-RTE-1) -------------------------------------------------
# A reader only reads and returns plain values; it never raises an error of this module. So every
# exception `_call` catches comes from the caller's objects, whatever its type, and is replaced.

def _call(reason: str, detail: str, reader, *args):
    """`reader(*args)`; any `Exception` it raises becomes CatalogRebuildError(reason, detail).

    Nothing of the caught exception is kept; the replacement is raised after the `except` block has
    ended, so it does not get the caught exception as its context. `BaseException`s that are not
    `Exception`s are not caught.
    """
    failed = False
    try:
        result = reader(*args)
    except Exception:
        failed = True
    if failed:
        raise CatalogRebuildError(reason, detail)
    return result


def _is(value: object, kinds) -> bool:
    """Is the type of `value` one of `kinds` or a subclass of one? Reads `type(value)` only."""
    return issubclass(type(value), kinds)


def _plain_text(value: object) -> str | None:
    """Reader: an exact `str` copy of a string, or None when it is not a string."""
    return str.__str__(value) if _is(value, str) else None


def _plain_header_scheme(header: object):
    """Reader: (is a mapping, the plain scheme or _MISSING or None). Only `in` and `[]` with
    `category_scheme` are used."""
    if not _is(header, Mapping):
        return False, None
    if "category_scheme" in header:
        return True, _plain_text(header["category_scheme"])
    return True, _MISSING


def _plain_catalog(catalog: object):
    """Reader: None when it is not a RouteCatalog; otherwise None for a route record that is not a
    mapping, or a tuple with the plain value of each of `_CATALOG_FIELDS` (_MISSING when absent,
    None when it is not a string)."""
    if not _is(catalog, RouteCatalog):
        return None
    record = catalog.route
    if not _is(record, Mapping):
        return False, None
    values = []
    for field in _CATALOG_FIELDS:
        values.append(_plain_text(record[field]) if field in record else _MISSING)
    return True, tuple(values)


def _plain_route_id(route: object):
    """Reader: _MISSING when it is not an AdoptedRoute; otherwise the plain `route_id` (None when it
    is not a string)."""
    if not _is(route, AdoptedRoute):
        return _MISSING
    return _plain_text(route.route_id)


# --- checks on the plain values ------------------------------------------------------------------

def _valid_scheme(scheme: str) -> bool:
    """SG-5 with RTE-1's parser, on this module's own exact `str` copy."""
    valid = True
    try:
        parse_category_scheme(scheme)
    except Exception:
        valid = False
    return valid


def _pace_scheme(pace_header: object) -> str:
    """The pace table's `category_scheme` (CL-RTE-3 item 3); any problem is RI-3."""
    is_mapping, scheme = _call(UNREADABLE_PACE_HEADER, "the pace table header could not be read",
                               _plain_header_scheme, pace_header)
    if not is_mapping:
        raise CatalogRebuildError(INVALID_PACE_HEADER, "the pace table header must be a mapping")
    if scheme is _MISSING:
        raise CatalogRebuildError(MISSING_CATEGORY_SCHEME, "the pace table header has no category_scheme")
    if scheme is None or not _valid_scheme(scheme):
        raise CatalogRebuildError(INVALID_CATEGORY_SCHEME, "the pace table's category_scheme must be "
                                                           "curv-tercile-<c1>-<c2> (SG-5)")
    return scheme


def _catalog_fields(catalog: object) -> tuple[str, str, str]:
    """(route_id, route_source, category_scheme) of the catalog's route record; any problem is RI-3."""
    plain = _call(UNREADABLE_CATALOG, "the route catalog could not be read", _plain_catalog, catalog)
    if plain is None:
        raise CatalogRebuildError(INVALID_CATALOG, "the route catalog must be a RouteCatalog")
    is_mapping, values = plain
    if not is_mapping:
        raise CatalogRebuildError(INVALID_CATALOG, "the route catalog's route record must be a mapping")
    if any(value is _MISSING or value is None for value in values):
        raise CatalogRebuildError(INVALID_CATALOG, "the route record needs string route_id, route_source "
                                                   "and category_scheme")
    return values


def _build(route, scheme: str, stations, station_snapshot_version, waypoints, name) -> RouteCatalog:
    """RTE-2's build_catalog; any failure of it is RI-3 (no partial catalog)."""
    failed = False
    try:
        result = build_catalog(route, scheme, stations=stations, station_snapshot_version=station_snapshot_version,
                               waypoints=waypoints, name=name)
    except Exception:
        failed = True
    if failed:
        raise CatalogRebuildError(REBUILD_FAILED, "the route catalog could not be rebuilt from the given "
                                                  "geometry and inputs")
    return result


# --- the guard -----------------------------------------------------------------------------------

def check_category_scheme(catalog: RouteCatalog, pace_header: Mapping) -> None:
    """CS-1 (RI-1): returns None when the catalog's and the pace table's `category_scheme` are the
    same string; raises CategorySchemeMismatchError when they differ, and CatalogRebuildError when
    either cannot be read or the pace table's scheme is missing or not SG-5. No error has a chain."""
    try:
        _check_category_scheme(catalog, pace_header)
    except _ERRORS as error:
        raise _detached(error)


def _check_category_scheme(catalog, pace_header) -> None:
    pace_scheme = _pace_scheme(pace_header)
    _, _, scheme = _catalog_fields(catalog)
    if scheme != pace_scheme:
        raise CategorySchemeMismatchError(CATEGORY_SCHEMES_DIFFER, "the route catalog and the pace table "
                                                                   "have different category schemes; "
                                                                   "no ETA may be computed with this catalog")


def rebuild_catalog(catalog: RouteCatalog, pace_header: Mapping, route: AdoptedRoute | None, *,
                    stations: Sequence[Mapping], station_snapshot_version: str,
                    waypoints: Mapping[str, Sequence[Mapping]] | None = None,
                    name: str | None = None) -> RouteCatalog:
    """CS-2, CS-3 (RI-2, RI-3): the catalog to use with this pace table.

    Same scheme: the existing `catalog` object itself (nothing is rebuilt and the other inputs are
    not read). Different scheme: the catalog rebuilt by `build_catalog(route, <pace scheme>,
    stations=..., station_snapshot_version=..., waypoints=..., name=...)`. Raises CatalogRebuildError
    (RI-3) when no consistent catalog can be given; nothing is returned then and `catalog` is not
    modified. No error has a chain.
    """
    try:
        return _rebuild_catalog(catalog, pace_header, route, stations, station_snapshot_version, waypoints, name)
    except _ERRORS as error:
        raise _detached(error)


def _rebuild_catalog(catalog, pace_header, route, stations, station_snapshot_version, waypoints, name) -> RouteCatalog:
    pace_scheme = _pace_scheme(pace_header)
    route_id, route_source, scheme = _catalog_fields(catalog)
    if scheme == pace_scheme:  # CS-2: the same scheme, nothing to rebuild
        return catalog

    if route_source not in REBUILDABLE_SOURCES:  # CS-3: a demo route has no usable geometry
        raise CatalogRebuildError(ROUTE_SOURCE_NOT_REBUILDABLE, "only a routing or target_gpx route can be rebuilt")
    if route is None:
        raise CatalogRebuildError(NO_GEOMETRY, "the route geometry is needed to rebuild the catalog")
    geometry_id = _call(UNREADABLE_GEOMETRY, "the route geometry could not be read", _plain_route_id, route)
    if geometry_id is _MISSING or geometry_id is None:
        raise CatalogRebuildError(INVALID_GEOMETRY, "the route geometry must be an AdoptedRoute with a route_id")
    if geometry_id != route_id:
        raise CatalogRebuildError(GEOMETRY_OF_ANOTHER_ROUTE, "the route geometry belongs to another route")

    rebuilt = _build(route, pace_scheme, stations, station_snapshot_version, waypoints, name)
    record = rebuilt.route  # build_catalog's own fresh dict
    if record["route_id"] != route_id or record["category_scheme"] != pace_scheme:
        raise CatalogRebuildError(REBUILT_CATALOG_DOES_NOT_MATCH, "the rebuilt catalog is not the catalog of the "
                                                                  "same route with the pace table's scheme")
    return rebuilt
