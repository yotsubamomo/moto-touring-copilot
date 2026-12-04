"""Routes: what is computed on one adopted route (SPEC-RTE, SPEC-WX).

- `segmenting`: cutting the route into route segments and classifying them (RTE-1).
- `checkpoints`: the checkpoints, the fuel stations and waypoints projected onto segment boundaries,
  and the route catalog (RTE-2).
- `coverage`: `ridden_share_pct`, the share of the route that lies near the pace trips' tracks
  (RTE-3).
- `rebuild`: the guard between a route catalog and a pace table, RI-1 to RI-3 (RTE-4).
- `towns`: route segments to townships (WX-1); `boundary_import`: the township boundary file
  conversion (WX-2).
- `catalog`: the demo route catalog of the Pre-Spec Technical Spike (M1-B) and its track-matching
  helpers.

This package re-exports the names below from `catalog`, `checkpoints`, `coverage`, `rebuild` and
`segmenting`; `towns` and `boundary_import` are imported by their own module names.
"""
from .catalog import MatchParams, align_to_route, build_route, common_stretch
from .checkpoints import CatalogError, RouteCatalog, build_catalog
from .coverage import CoverageError, RouteCoverage, compute_ridden_share, share_pct
from .rebuild import CatalogRebuildError, CategorySchemeMismatchError, check_category_scheme, rebuild_catalog
from .segmenting import (
    SegmentedLeg,
    SegmentedRoute,
    SegmentingError,
    classify_curvature,
    parse_category_scheme,
    segment_route,
)

__all__ = [
    "CatalogError",
    "CatalogRebuildError",
    "CategorySchemeMismatchError",
    "CoverageError",
    "MatchParams",
    "RouteCatalog",
    "RouteCoverage",
    "SegmentedLeg",
    "SegmentedRoute",
    "SegmentingError",
    "align_to_route",
    "build_catalog",
    "build_route",
    "check_category_scheme",
    "classify_curvature",
    "common_stretch",
    "compute_ridden_share",
    "parse_category_scheme",
    "rebuild_catalog",
    "segment_route",
    "share_pct",
]
