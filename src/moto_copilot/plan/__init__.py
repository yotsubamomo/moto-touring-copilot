"""Plan Schema v0.2 (SPEC-CON v1): fixed tables, fixed texts and display formats (CON-1); the JSON
Schema and the cross-field checks (CON-2).

The Schema dicts are in `plan.schema` (for example `plan.schema.PLAN_RESULT`); they are not
re-exported here. Use them through `validate_plan_response`, `validate_rule_result` and
`validate_evidence`, which add the integer, number and date checks that plain JSON Schema lacks.

This package works in memory only: it opens no file, writes nothing, makes no network request and
writes no log. It imports only the standard library, `jsonschema` and the constants of
`moto_copilot.contracts.schemas` (DD-CON-1); it does not import `planner`, `validator`, `sources`,
`routing`, `routes`, `pace`, `ingest`, `experiments`, `anthropic` or any HTTP client.
"""
from . import display, schema, tables, texts, validate  # TX_* are used as `plan.texts.TX_...`
from .display import (
    DATE_PATTERN,
    DATETIME_PATTERN,
    fmt_date,
    fmt_km,
    fmt_liters,
    fmt_minutes,
    fmt_pct,
    fmt_pct1,
    fmt_time,
)
from .tables import (
    CANDIDATE_STEP_MIN,
    CATEGORY_NAMES,
    CHECKPOINT_KIND_LABELS,
    DEADLINE_LABELS,
    EVIDENCE_ID_PATTERN,
    EVIDENCE_IDS,
    GUIDANCE,
    MANUAL_CHECK_SUFFIX,
    MAX_REPLANS,
    PLAN_SCHEMA_VERSION,
    REASON_CLASSES,
    REASON_CODES,
    SOURCE_TIME_FIELDS,
    SOURCE_TYPES,
    TRIP_TYPE_LABELS,
    VERSION_REQUIRED_SOURCE_TYPES,
    FixedTable,
    FixedTableKeyError,
    ReasonCode,
    guidance,
    reason_code_entry,
)
from .texts import RouteErrorText, checkpoint_label
from .validate import (
    has_coordinate_pair,
    has_gpx_name,
    starts_like_path,
    validate_evidence,
    validate_plan_response,
    validate_rule_result,
)

__all__ = [
    "CANDIDATE_STEP_MIN",
    "CATEGORY_NAMES",
    "CHECKPOINT_KIND_LABELS",
    "DATE_PATTERN",
    "DATETIME_PATTERN",
    "DEADLINE_LABELS",
    "EVIDENCE_ID_PATTERN",
    "EVIDENCE_IDS",
    "GUIDANCE",
    "MANUAL_CHECK_SUFFIX",
    "MAX_REPLANS",
    "PLAN_SCHEMA_VERSION",
    "REASON_CLASSES",
    "REASON_CODES",
    "SOURCE_TIME_FIELDS",
    "SOURCE_TYPES",
    "TRIP_TYPE_LABELS",
    "VERSION_REQUIRED_SOURCE_TYPES",
    "FixedTable",
    "FixedTableKeyError",
    "ReasonCode",
    "RouteErrorText",
    "checkpoint_label",
    "fmt_date",
    "fmt_km",
    "fmt_liters",
    "fmt_minutes",
    "fmt_pct",
    "fmt_pct1",
    "fmt_time",
    "guidance",
    "has_coordinate_pair",
    "has_gpx_name",
    "reason_code_entry",
    "starts_like_path",
    "validate_evidence",
    "validate_plan_response",
    "validate_rule_result",
    "display",
    "schema",
    "tables",
    "texts",
    "validate",
]
