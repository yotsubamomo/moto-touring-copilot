"""JSON Schema of Plan Schema v0.2 (SPEC-CON v1, SC-1 to SC-7; SPEC-001 4.1 to 4.13).

Written as JSON Schema 2020-12 Python dicts in the style of `contracts/schemas.py`: every object has
`additionalProperties: false` and lists every field as `required`; a field that may be null is
`anyOf [..., null]`. Enumerations and fixed values come from `tables.py`, `texts.py` and the
constants of `contracts.schemas`, so no code or text is defined twice (SCON-AC2).

Not output, so not in the Schema (SC-5): `time_limit_basis`, `overrun_s` (P-9),
`representative.label`, `representative.basis`, `explanation.origin` (replaced by CR-01) and
`unplaced_breaks` (withdrawn). With `additionalProperties: false` any of them is a violation.
WeatherSegment (SPEC-001 4.8; SPEC-WX WX-3, which replaces SC-3's `maxItems: 0`): the ten fields,
closed; `Candidate.weather` is a list of them (empty when there is no forecast). Its cross-field
rules are V-17 to V-20 of `validate.py`.
Not in PlanResult: BreakRequest (SPEC-PLN) and RouteSnapshot (SPEC-R1).

Two choices of `validate.py` complete these dicts, and the Schema is meant to be used through it:
- `integer` is a Python `int` and `number` is a finite `int` or `float`; `bool` is neither. Plain
  JSON Schema would accept `73.0` as an integer and NaN as a number (SC-4).
- The formats `plan-datetime` and `plan-date` check that the string is a real date and time or a
  real date (`datetime.fromisoformat`, `date.fromisoformat`; V-1).

A string that is not null is not empty (SPEC-001 2: a missing value is null, never an empty
string), except `free_text`, which is the rider's text as written.
"""
from __future__ import annotations

from ..contracts.schemas import (
    CHECKPOINT_ID_PATTERN,
    ROUTE_ID_PATTERN,
    ROUTE_SOURCES,
    SNAPSHOT_ID_PATTERN,
    TRIP_TYPES,
)
from .display import DATE_PATTERN, DATETIME_PATTERN
from .tables import (
    CANDIDATE_STEP_MIN,
    CHECKPOINT_KIND_LABELS,
    EVIDENCE_ID_PATTERN,
    MAX_REPLANS,
    PLAN_SCHEMA_VERSION,
    POP_CLASSES,
    REASON_CLASSES,
    REASON_CODES,
    SOURCE_TYPES,
)
from .texts import CONFLICT_FIELD_LABELS, ROUTE_ERROR_CODES, TX_CHG

# ------------------------------------------------------------------ enumerations (SPEC-001 4.x)

RESULT_KINDS = ("plan", "infeasible", "output_validation_error", "route_error", "evaluation_failed")
STATUS_ORIGINS = ("validator", "llm_declared")
DATA_MODES = ("live", "snapshot")
REST_POLICIES = ("default", "none")
PLACE_KINDS = ("start_anchor", "landmark", "road")
BREAK_PURPOSES = ("rest", "refuel")
BREAK_ORIGINS = ("free_text", "rider_profile", "clarification", "replan")
REFUEL_ORIGINS = ("planner", "replan", "free_text", "clarification")
# 4.1 ConflictNotice `field`: the five fields of TX-CONFLICT's labels and `target_gpx_ref`.
CONFLICT_FIELDS = ("trip_type", "target_gpx_ref") + tuple(
    f for f in CONFLICT_FIELD_LABELS if f != "trip_type")
QUESTION_TOPICS = ("start_point", "entry_side", "trip_type", "break_duration", "other")
RULE_RESULTS = ("PASS", "FAIL", "UNKNOWN")
RULE5_RESULTS = ("PASS", "FAIL")
PLAN_STATUSES = ("FEASIBLE", "CONDITIONAL", "INFEASIBLE")
BEST_STATUSES = PLAN_STATUSES + ("NO_CANDIDATES",)
STOP_REASONS = ("found", "max_replans", "no_valid_change", "not_materially_different")
CHANGE_KINDS = tuple(TX_CHG)  # the five ArrangementChange kinds (4.9), in TX-CHG's order
CHECKPOINT_KINDS = tuple(CHECKPOINT_KIND_LABELS)  # start, end, turnaround, fuel_station, waypoint
STATION_STATUSES = ("OPEN", "CLOSED", "UNKNOWN", "NOT_APPLICABLE")
PLANNER_TEXT_STATUSES = ("attached", "rejected", "not_generated")
TEXT_ORIGINS = ("template", "planner", "final_output")
FREEWAY_CHECKS = ("pass", "fail")
ROUTE_ERROR_KINDS = tuple(ROUTE_ERROR_CODES)  # the six RouteError codes (4.13)

# SC-5: fields of SPEC-001 4.1 to 4.13 that this version does not output, by object.
NOT_OUTPUT_FIELDS = (
    ("Candidate", "time_limit_basis"),
    ("RuleResult", "overrun_s"),
    ("InfeasibilityReport.representative", "label"),
    ("InfeasibilityReport.representative", "basis"),
    ("Explanation", "origin"),
    ("PlanRequest", "unplaced_breaks"),
)

# ------------------------------------------------------------------ SC-1: values

# `request_id`, `plan_id`, `ref_id`: 1 to 64 characters, none of them a control character.
# `(?!\n)` keeps Python's `$` from accepting a trailing newline (as in contracts/schemas.py).
SHORT_ID_PATTERN = r"^[^\u0000-\u001f\u007f-\u009f]{1,64}$(?!\n)"
TARGET_GPX_REF_PATTERN = r"^[0-9a-f]{64}$(?!\n)"
DATETIME_FORMAT = "plan-datetime"
DATE_FORMAT = "plan-date"

DATETIME = {"type": "string", "pattern": DATETIME_PATTERN, "format": DATETIME_FORMAT}
DATE = {"type": "string", "pattern": DATE_PATTERN, "format": DATE_FORMAT}
SHORT_ID = {"type": "string", "minLength": 1, "maxLength": 64, "pattern": SHORT_ID_PATTERN}
ROUTE_ID = {"type": "string", "pattern": ROUTE_ID_PATTERN}
CHECKPOINT_ID = {"type": "string", "pattern": CHECKPOINT_ID_PATTERN}
SNAPSHOT_ID = {"type": "string", "pattern": SNAPSHOT_ID_PATTERN}
EVIDENCE_ID = {"type": "string", "pattern": EVIDENCE_ID_PATTERN}
TARGET_GPX_REF = {"type": "string", "pattern": TARGET_GPX_REF_PATTERN}
TEXT = {"type": "string", "minLength": 1}
NUMBER = {"type": "number"}
INTEGER = {"type": "integer"}
COUNT = {"type": "integer", "minimum": 0}
DURATION_S = {"type": "integer", "minimum": 1}  # 4.1: `duration_s` is greater than 0
BOOLEAN = {"type": "boolean"}


def _enum(values) -> dict:
    return {"enum": list(values)}


def _nullable(schema: dict) -> dict:
    return {"anyOf": [schema, {"type": "null"}]}


def _list(items: dict, **bounds) -> dict:
    return {"type": "array", "items": items, **bounds}


def _record(properties: dict) -> dict:
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


# ------------------------------------------------------------------ SC-2: 4.1 PlanRequest

PLACE_REF = _record({
    "kind": _enum(PLACE_KINDS),
    "ref_id": SHORT_ID,
    "name": TEXT,
    "entry_ref_id": _nullable(SHORT_ID),  # V-16: null unless kind = road
})

ROUTE_REQUEST = _record({
    "trip_type": _nullable(_enum(TRIP_TYPES)),  # V-2: null only with result_kind = route_error
    "origin": _nullable(PLACE_REF),
    "destination": _nullable(PLACE_REF),
    "via": _list(PLACE_REF),
    "target_gpx_ref": _nullable(TARGET_GPX_REF),
    "target_gpx_turnaround_km": _nullable({"type": "number", "exclusiveMinimum": 0}),
})

BREAK_ARRANGEMENT = _record({
    "after_checkpoint_id": CHECKPOINT_ID,
    "duration_s": DURATION_S,
    "purpose": _enum(BREAK_PURPOSES),
    "origin": _enum(BREAK_ORIGINS),
})

REFUEL_STOP = _record({
    "checkpoint_id": CHECKPOINT_ID,
    "origin": _enum(REFUEL_ORIGINS),
})

CONFLICT_NOTICE = _record({
    "field": _enum(CONFLICT_FIELDS),
    "free_text_value": TEXT,
    "adopted": {"const": "form"},
    "message": TEXT,
})

PLAN_REQUEST = _record({
    "request_id": SHORT_ID,
    "route_id": _nullable(ROUTE_ID),
    "route_request": ROUTE_REQUEST,
    "plan_date": DATE,
    "earliest_departure": DATETIME,
    "latest_arrival": DATETIME,
    "start_fuel_pct": {"type": "number", "minimum": 0, "maximum": 100},
    "free_text": _nullable({"type": "string"}),
    "breaks": _list(BREAK_ARRANGEMENT),
    "rest_policy": _enum(REST_POLICIES),
    "refuel_stops": _list(REFUEL_STOP),
    "conflicts": _list(CONFLICT_NOTICE),
    "data_mode": _enum(DATA_MODES),
    "requested_at": DATETIME,
})

# ------------------------------------------------------------------ SC-7: 4.2 ClarificationRequest

CLARIFICATION_QUESTION = _record({
    "topic": _enum(QUESTION_TOPICS),
    "text": TEXT,
    "options": _nullable(_list(TEXT, minItems=1)),
})

CLARIFICATION_REQUEST = _record({
    "request_id": SHORT_ID,
    "questions": _list(CLARIFICATION_QUESTION, minItems=1),
})

# ------------------------------------------------------------------ 4.4 Evaluation

EVALUATION = _record({
    "candidates_total": COUNT,
    "candidates_evaluated": COUNT,
    "completed": BOOLEAN,
    "failure": _nullable(TEXT),
    "step_min": {"type": "integer", "const": CANDIDATE_STEP_MIN},  # an int, and 15 (R1-29-02)
})

# ------------------------------------------------------------------ 4.6 RuleResult

RULE_RESULT = _record({
    "rule_id": {"type": "integer", "minimum": 1, "maximum": 5},
    "result": _enum(RULE_RESULTS),
    "reason_class": _nullable(_enum(REASON_CLASSES)),
    "reason_code": _enum(REASON_CODES),  # SC-6: the keys of TB-2 (with R3_AREA_UNMAPPED, WX-3)
    "reason": TEXT,
    "evidence_ids": _list(EVIDENCE_ID),
    "manual_check_guidance": _nullable(TEXT),
})

# ------------------------------------------------------------------ 4.7 FuelPlan

FUEL_CHECKPOINT = _record({
    "checkpoint_id": CHECKPOINT_ID,
    "kind": _enum(CHECKPOINT_KINDS),
    "arrival_typ": _nullable(DATETIME),
    "arrival_safe": _nullable(DATETIME),
    "fuel_on_arrival_pct": _nullable(NUMBER),
    "fuel_on_arrival_l": _nullable(NUMBER),
    "refuel_planned": BOOLEAN,
    "station_status": _enum(STATION_STATUSES),
    "station_evidence_id": _nullable(EVIDENCE_ID),
})

FUEL_PLAN = _record({
    "reserve_pct": _nullable(NUMBER),
    "reserve_l": _nullable(NUMBER),
    "tank_capacity_l": _nullable(NUMBER),
    "consumption_l_per_100km": _nullable(NUMBER),
    "profile_evidence_id": EVIDENCE_ID,
    "checkpoints": _list(FUEL_CHECKPOINT),
})

# ------------------------------------------------------------------ 4.8 WeatherSegment (SPEC-WX WX-3)

WEATHER_SEGMENT = _record({
    "seg_index": COUNT,
    "arrival_typ": _nullable(DATETIME),
    "arrival_safe": _nullable(DATETIME),
    "pop_pct": _nullable({"type": "integer", "minimum": 0, "maximum": 100}),
    "pop_class": _nullable(_enum(POP_CLASSES)),
    "forecast_period_start": _nullable(DATETIME),
    "forecast_period_end": _nullable(DATETIME),
    "forecast_resolution_h": _nullable(INTEGER),  # V-19: a positive int when pop_pct has a value
    "in_rule3_range": BOOLEAN,
    "evidence_id": _nullable(EVIDENCE_ID),       # V-19: EV-FORECAST when pop_pct has a value
})

# ------------------------------------------------------------------ 4.5 Candidate

CANDIDATE = _record({
    "plan_id": SHORT_ID,
    "round_index": {"type": "integer", "minimum": 0, "maximum": MAX_REPLANS},
    "departure_time": DATETIME,
    "eta_typ_end": _nullable(DATETIME),
    "eta_safe_end": _nullable(DATETIME),
    "time_limit": DATETIME,
    "time_margin_s": _nullable(INTEGER),
    "plan_status": _enum(PLAN_STATUSES),
    "rule_results": _list(RULE_RESULT, minItems=4, maxItems=4),  # SC-6: rules 1 to 4
    "fuel_plan": FUEL_PLAN,
    "weather": _list(WEATHER_SEGMENT),  # SPEC-WX WX-3 (replaces SC-3); V-17 to V-20
})

# ------------------------------------------------------------------ 4.9 ReplanRound

ARRANGEMENT_CHANGE = _record({
    "kind": _enum(CHANGE_KINDS),
    "checkpoint_id": CHECKPOINT_ID,
    "from_duration_s": _nullable(DURATION_S),
    "to_duration_s": _nullable(DURATION_S),
})

REPLAN_ROUND = _record({
    "round_index": {"type": "integer", "minimum": 0, "maximum": MAX_REPLANS},
    "changes": _list(ARRANGEMENT_CHANGE),
    "change_summary": _nullable(TEXT),
    "candidates_evaluated": COUNT,
    "best_status": _enum(BEST_STATUSES),
    "stop_reason": _nullable(_enum(STOP_REASONS)),
})

# ------------------------------------------------------------------ 4.10 Explanation and others

CITATION = _record({
    "doc_id": TEXT,
    "title": TEXT,
    "locator": _nullable(TEXT),
})

EXPLANATION = _record({
    "text": TEXT,
    "planner_text": _nullable(TEXT),
    "planner_text_status": _enum(PLANNER_TEXT_STATUSES),
    "rule5": RULE_RESULT,  # V-14: rule 5, PASS
    "citations": _list(CITATION),
})

RULE5_ATTEMPT = _record({
    "attempt": {"type": "integer", "minimum": 1, "maximum": 3},
    "text_origin": _enum(TEXT_ORIGINS),
    "result": _enum(RULE5_RESULTS),
    "untraceable_values": _list(TEXT),
    "checked_at": DATETIME,
})

INFEASIBILITY_REPORT = _record({
    "summary": TEXT,
    "fail_counts": _record({f"rule_{n}": COUNT for n in (1, 2, 3, 4)}),
    "representative": _nullable(_record({"plan_id": SHORT_ID})),
    "alternatives": _list(_record({
        "text": TEXT,
        "verified": {"const": False},
        "auto_executed": {"const": False},
    })),
})

# ------------------------------------------------------------------ 4.11 Evidence

EVIDENCE = _record({
    "evidence_id": EVIDENCE_ID,
    "source": TEXT,
    "source_type": _enum(SOURCE_TYPES),
    "fetched_at": _nullable(DATETIME),
    "snapshot_at": _nullable(DATETIME),
    "built_at": _nullable(DATETIME),
    "version": _nullable(TEXT),
    "coverage": TEXT,
    "simulated": BOOLEAN,
})

# ------------------------------------------------------------------ 4.12 RouteSummary, 4.13 RouteError

ROUTE_SUMMARY = _record({
    "route_id": ROUTE_ID,
    "route_source": _enum(ROUTE_SOURCES),
    "snapshot_id": _nullable(SNAPSHOT_ID),
    "trip_type": _enum(TRIP_TYPES),
    "distance_m": COUNT,
    "engine_time_s": _nullable(COUNT),
    "road_names": _list(TEXT),
    "freeway_check": _nullable(_enum(FREEWAY_CHECKS)),
    "leg_length_diff_pct": _nullable({"type": "number", "minimum": 0}),
    "leg_length_diff_flag": _nullable(BOOLEAN),
    "turnaround_checkpoint_id": _nullable(CHECKPOINT_ID),
    # SC-4 (TI-RTE-CON-1): an integer 0 to 100, written as a JSON integer (Python int), or null.
    "ridden_share_pct": {"anyOf": [{"type": "integer", "minimum": 0, "maximum": 100},
                                   {"type": "null"}]},
    "route_evidence_id": EVIDENCE_ID,
})

ROUTE_ERROR = _record({
    "code": _enum(ROUTE_ERROR_KINDS),
    "message": TEXT,
    "actions": _list(TEXT),
    "unresolved": _list(TEXT),
})

# ------------------------------------------------------------------ 4.3 PlanResult, SC-7 PlanResponse

PLAN_RESULT = _record({
    "plan_schema_version": {"const": PLAN_SCHEMA_VERSION},
    "result_kind": _enum(RESULT_KINDS),
    "adopted_conditions": PLAN_REQUEST,
    "route": _nullable(ROUTE_SUMMARY),
    "route_error": _nullable(ROUTE_ERROR),
    "evaluation": _nullable(EVALUATION),
    "candidates": _list(CANDIDATE),
    "recommended_plan_id": _nullable(SHORT_ID),
    "replan_rounds": _list(REPLAN_ROUND, maxItems=MAX_REPLANS + 1),  # SC-6; V-2 sets the count
    "explanation": _nullable(EXPLANATION),
    "rule5_log": _list(RULE5_ATTEMPT),
    "infeasibility_report": _nullable(INFEASIBILITY_REPORT),
    "evidence": _list(EVIDENCE),
    "status_origin": _enum(STATUS_ORIGINS),
    "created_at": DATETIME,
})

PLAN_RESPONSE = {"oneOf": [PLAN_RESULT, CLARIFICATION_REQUEST]}
