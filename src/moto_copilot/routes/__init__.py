"""Route catalog (Pre-Spec Technical Spike, M1-B)."""
from .catalog import MatchParams, align_to_route, build_route, common_stretch
from .segmenting import (
    SegmentedLeg,
    SegmentedRoute,
    SegmentingError,
    classify_curvature,
    parse_category_scheme,
    segment_route,
)

__all__ = [
    "MatchParams",
    "SegmentedLeg",
    "SegmentedRoute",
    "SegmentingError",
    "align_to_route",
    "build_route",
    "classify_curvature",
    "common_stretch",
    "parse_category_scheme",
    "segment_route",
]
