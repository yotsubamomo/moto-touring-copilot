"""Route catalog (Pre-Spec Technical Spike, M1-B)."""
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
