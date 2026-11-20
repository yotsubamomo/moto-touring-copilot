"""The main program of a planning run (SPEC-PLN v1, DD-PLN-1): the deterministic part of the
`planner` module. PLN-1 adds the form check and the input protection of the trip description
(`form`, `guard`).

The deterministic modules of this package do not import `moto_copilot.planner.llm`, `anthropic` or
any HTTP client (DD-PLN-2); this package exports only their public names. They work in memory
only: no file, no log, no environment variable (DD-PLN-4).

The input protection blocks only the common ways of writing an address, coordinates, a file name or
a path; it does not claim that a trip description that passes contains no private address
(SPEC-001 7.12 item 5; see `planner.guard`).
"""
from . import form, guard
from .form import (
    DATA_MODES,
    FORM_ERROR_CODES,
    FREE_TEXT_MAX_CHARS,
    TRIP_TYPES,
    FormCheck,
    FormError,
    PlanForm,
    check_form,
)
from .guard import (
    FREE_TEXT_BLOCKED,
    FREE_TEXT_HAS_FILE_NAME,
    GUARD_MESSAGES,
    check_free_text,
    has_file_name_or_path,
    has_floor_number,
    has_high_precision_decimal,
    has_street_number,
)

__all__ = [
    "DATA_MODES",
    "FORM_ERROR_CODES",
    "FREE_TEXT_BLOCKED",
    "FREE_TEXT_HAS_FILE_NAME",
    "FREE_TEXT_MAX_CHARS",
    "GUARD_MESSAGES",
    "TRIP_TYPES",
    "FormCheck",
    "FormError",
    "PlanForm",
    "check_form",
    "check_free_text",
    "has_file_name_or_path",
    "has_floor_number",
    "has_high_precision_decimal",
    "has_street_number",
    "form",
    "guard",
]
