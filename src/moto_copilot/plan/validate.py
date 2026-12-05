"""Checks of Plan Schema v0.2 (SPEC-CON v1, V-1 to V-16; SPEC-WX WX-3, V-17 to V-20; SPEC-001 S1 to
S10, S16, 4.1 to 4.13, 7.2, 7.3).

`validate_plan_response`, `validate_rule_result` and `validate_evidence` first run the Schema of
`schema.py` (V-1) and then the cross-field rules, and return every violation; an empty list means
the object conforms. The cross-field rules assume a Schema-valid object, so they run only when V-1
found nothing; a Schema violation alone already makes the list non-empty (fail closed).

A message is "<V-ID>: <path>: <rule>". The path is made of Schema field names and list indices and
the rule is fixed text, so no message contains a value of the object that was checked: not the
value of a field, not the name of a property the Schema does not list, and not jsonschema's own
message, which quotes the value (DD-CON-2). The three validate_* functions never raise: an
object that the checks cannot process is one fixed V-1 violation (R1-29-03). The three string
predicates raise a TypeError with fixed text for a value that is not a str.

Codes, guidance and source types are read from `tables.py` (SCON-AC2); nothing is defined twice.

Times are compared exactly (R1-29-01): SC-1 accepts any number of fractional-second digits, and
`datetime` keeps only six, so V-12, V-15 and V-16 compare the whole seconds and the fraction digits
themselves instead of converting to `datetime`.

The three string predicates of V-9 are public (`has_coordinate_pair`, `has_gpx_name`,
`starts_like_path`; CL-CON-2), so SPEC-PLN's input guard and LM-6 use the same implementation.

WeatherSegment (SPEC-001 4.8; SPEC-WX WX-3) has four cross-field checks, each with its own V-ID:

- V-17: a candidate's `weather` is empty, or its `seg_index` values are 0 to n - 1 in order. The
  route's segment count n is not in a PlanResult, so `validate_plan_response` checks the order and
  that every non-empty `weather` of the result has the same length (one route);
  `validate_weather_segments(weather, n_segments)` also checks the length against n.
- V-18: `pop_pct` and `pop_class` are both null, or `pop_class` is the SPEC-001 4.8 class of
  `pop_pct` (a missing rain probability is never LOW).
- V-19: with `pop_pct` null, `forecast_period_start`, `forecast_period_end`,
  `forecast_resolution_h` and `evidence_id` are null; otherwise all four have a value, the start is
  earlier than the end, the length is a positive int and `evidence_id` is `EV-FORECAST`.
- V-20: `arrival_typ` and `arrival_safe` are both null or both have a value, and `arrival_typ` is
  not later than `arrival_safe`.

V-5 also follows each WeatherSegment `evidence_id` that is not null (SPEC-001 S6: every evidence
reference points to an Evidence of the result).
"""
from __future__ import annotations

import copy
import math
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timezone

import jsonschema

from . import schema as S
from .display import DATE_PATTERN, DATETIME_PATTERN
from .tables import (
    REASON_CODES,
    SOURCE_TIME_FIELDS,
    SOURCE_TYPES,
    VERSION_REQUIRED_SOURCE_TYPES,
    guidance,
    pop_class_of,
)

# ================================================================== V-1: the Schema


def _is_integer(checker, instance) -> bool:
    """SC-4: an integer is a Python int; `bool` and whole-number floats such as 73.0 are not."""
    return isinstance(instance, int) and not isinstance(instance, bool)


def _is_number(checker, instance) -> bool:
    """A number is a finite int or float; `bool`, NaN and infinity are not (they are not JSON)."""
    if isinstance(instance, bool):
        return False
    if isinstance(instance, int):
        return True
    return isinstance(instance, float) and math.isfinite(instance)


_FORMATS = jsonschema.FormatChecker(formats=())


@_FORMATS.checks(S.DATETIME_FORMAT)
def _is_real_datetime(value) -> bool:
    """SC-1 and V-1: the string is a date and time that exists. The type and pattern keywords
    report strings that are not SC-1 strings, so they pass here."""
    if not isinstance(value, str) or re.match(DATETIME_PATTERN, value) is None:
        return True
    try:
        _whole_seconds(value)
    except (ValueError, OverflowError):
        return False
    return True


@_FORMATS.checks(S.DATE_FORMAT)
def _is_real_date(value) -> bool:
    if not isinstance(value, str) or re.match(DATE_PATTERN, value) is None:
        return True
    try:
        date.fromisoformat(value)
    except (ValueError, OverflowError):
        return False
    return True


_PlanValidator = jsonschema.validators.extend(
    jsonschema.Draft202012Validator,
    type_checker=jsonschema.Draft202012Validator.TYPE_CHECKER.redefine_many(
        {"integer": _is_integer, "number": _is_number}),
)


def _compile(schema: dict):
    """A validator over a private copy: changing the public dicts in `schema.py` after import does
    not change what is accepted."""
    return _PlanValidator(copy.deepcopy(schema), format_checker=_FORMATS)


_PLAN_RESPONSE = _compile(S.PLAN_RESPONSE)
_PLAN_RESULT = _compile(S.PLAN_RESULT)
_CLARIFICATION_REQUEST = _compile(S.CLARIFICATION_REQUEST)
_RULE_RESULT = _compile(S.RULE_RESULT)
_EVIDENCE = _compile(S.EVIDENCE)
_WEATHER = _compile({"type": "array", "items": S.WEATHER_SEGMENT})

_BOUND_KEYWORDS = ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "minItems",
                   "maxItems", "minLength", "maxLength")


def _path(*parts) -> str:
    return "/".join(str(p) for p in parts if p != "") or "(root)"


def _schema_rule(error) -> str:
    """The rule an error breaks, from the Schema only (keywords, field names, bounds)."""
    keyword, expected = error.validator, error.validator_value
    if keyword == "required":
        instance = error.instance
        missing = [p for p in expected if not (isinstance(instance, dict) and p in instance)]
        return "missing required property " + ", ".join(missing)
    if keyword == "additionalProperties":
        return "has a property that the Schema does not list"
    if keyword == "type":
        names = [expected] if isinstance(expected, str) else list(expected)
        return "wrong type, expected " + " or ".join(names)
    if keyword == "enum":
        return "not one of the allowed values"
    if keyword == "const":
        return "not the fixed value"
    if keyword == "pattern":
        return "does not match the pattern"
    if keyword == "format":
        return "not a real date or date and time"
    if keyword in _BOUND_KEYWORDS:
        return f"breaks {keyword} {expected!r}"
    if keyword in ("anyOf", "oneOf"):
        return "matches none of the allowed forms"
    return f"breaks {keyword}"


def _schema_messages(error) -> list[str]:
    """One error as messages. For a nullable field that is not null, report why the non-null form
    failed (for example `maximum 100` for `ridden_share_pct` 101) instead of only `anyOf`."""
    if error.validator == "anyOf" and error.instance is not None and error.context:
        forms = [i for i, form in enumerate(error.validator_value) if form != {"type": "null"}]
        if len(forms) == 1:
            inner = [e for e in error.context
                     if e.relative_schema_path and e.relative_schema_path[0] == forms[0]]
            if inner:
                return [m for e in inner for m in _schema_messages(e)]
    return [f"V-1: {_path(*error.absolute_path)}: {_schema_rule(error)}"]


def _schema_violations(validator, obj) -> list[str]:
    return [m for error in validator.iter_errors(obj) for m in _schema_messages(error)]


# ================================================================== helpers


_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _whole_seconds(value: str) -> int:
    """Seconds from the epoch to the SC-1 datetime with its fraction dropped. Raises ValueError for
    a date or time that does not exist. The fraction is not parsed here: it can be longer than
    `datetime` keeps (R1-29-01)."""
    delta = datetime.fromisoformat(value[:19] + "+08:00") - _EPOCH
    return delta.days * 86400 + delta.seconds


def _instant(value: str) -> tuple[int, str]:
    """An exact, comparable key for an SC-1 datetime (V-1 has passed): the whole seconds and the
    fraction digits without trailing zeros. For two such digit strings, string order is the order
    of the fractions they write, so no digit is lost and no long digit string becomes an int."""
    fraction = value[20:-6] if value[19] == "." else ""
    return _whole_seconds(value), fraction.rstrip("0")


def _floor_seconds_between(later: str, earlier: str) -> int:
    """Exact floor(later - earlier) in seconds: the whole-second difference, minus one when the
    later time's fraction is smaller (the fractions are both in [0, 1))."""
    (a, fa), (b, fb) = _instant(later), _instant(earlier)
    return a - b - (1 if fa < fb else 0)


def _v(vid: str, path: str, rule: str) -> str:
    return f"{vid}: {path}: {rule}"


# ================================================================== V-4: RuleResult


def _rule_result_violations(rr: dict, base: str) -> list[str]:
    out = []
    entry = REASON_CODES.get(rr["reason_code"])
    if entry is None:  # the Schema's enum is TB-2; kept so a gap there cannot pass here
        return [_v("V-4", _path(base, "reason_code"), "not a code of TB-2")]
    if rr["rule_id"] != entry.rule_id:
        out.append(_v("V-4", _path(base, "rule_id"), "not the rule of the reason_code (TB-2)"))
    if rr["result"] != entry.result:
        out.append(_v("V-4", _path(base, "result"), "not the result of the reason_code (TB-2)"))
    if rr["rule_id"] == 5 and rr["result"] not in S.RULE5_RESULTS:
        out.append(_v("V-4", _path(base, "result"), "rule 5 is only PASS or FAIL"))
    reason_class, text = rr["reason_class"], rr["manual_check_guidance"]
    if rr["result"] == "UNKNOWN":
        if reason_class is None or reason_class not in entry.reason_classes:
            out.append(_v("V-4", _path(base, "reason_class"),
                          "not a reason class that TB-2 allows for the reason_code"))
        expected = None
        if reason_class is not None:
            try:
                expected = guidance(rr["rule_id"], reason_class)
            except (TypeError, ValueError):
                expected = None
        if expected is None:
            out.append(_v("V-4", _path(base, "manual_check_guidance"),
                          "TB-3 has no guidance for the rule and reason class"))
        elif text != expected:
            out.append(_v("V-4", _path(base, "manual_check_guidance"),
                          "not the fixed guidance of TB-3"))
    else:
        if reason_class is not None:
            out.append(_v("V-4", _path(base, "reason_class"), "must be null unless UNKNOWN"))
        if text is not None:
            out.append(_v("V-4", _path(base, "manual_check_guidance"),
                          "must be null unless UNKNOWN"))
    return out


def _v4(r: dict) -> list[str]:
    out = []
    for i, cand in enumerate(r["candidates"]):
        base = _path("candidates", i, "rule_results")
        if sorted(rr["rule_id"] for rr in cand["rule_results"]) != [1, 2, 3, 4]:
            out.append(_v("V-4", base, "must hold one result for each of rules 1 to 4"))
        for j, rr in enumerate(cand["rule_results"]):
            out += _rule_result_violations(rr, _path(base, j))
    if r["explanation"] is not None:
        out += _rule_result_violations(r["explanation"]["rule5"], "explanation/rule5")
    return out


# ================================================================== V-6, V-7: Evidence


def _evidence_violations(ev: dict, base: str) -> list[str]:
    out = []
    source_type = ev["source_type"]
    required = SOURCE_TYPES[source_type]
    for field in SOURCE_TIME_FIELDS:
        if field == required and ev[field] is None:
            out.append(_v("V-6", _path(base, field), "must have a value for the source_type (TB-4)"))
        elif field != required and ev[field] is not None:
            out.append(_v("V-6", _path(base, field), "must be null for the source_type (TB-4)"))
    if source_type in VERSION_REQUIRED_SOURCE_TYPES and ev["version"] is None:
        out.append(_v("V-6", _path(base, "version"), "must have a value for the source_type (TB-4)"))
    if ev["simulated"] != (source_type == "simulated"):
        out.append(_v("V-6", _path(base, "simulated"),
                      "must be true exactly when source_type is simulated"))
    if ev["evidence_id"] in ("EV-ETA", "EV-PROFILE") and source_type == "live_api":
        out.append(_v("V-7", _path(base, "source_type"),
                      "the pace table and the Rider Profile are never live_api"))
    return out


def _v6_v7(r: dict) -> list[str]:
    out = []
    snapshot_mode = r["adopted_conditions"]["data_mode"] == "snapshot"
    for k, ev in enumerate(r["evidence"]):
        out += _evidence_violations(ev, _path("evidence", k))
        if snapshot_mode and ev["source_type"] == "live_api":
            out.append(_v("V-7", _path("evidence", k, "source_type"),
                          "live_api is not allowed when data_mode is snapshot"))
    return out


# ================================================================== V-9: privacy scan

_DECIMAL = re.compile(r"(?<![0-9.])([-+−]?)([0-9]+)\.([0-9]+)(?![0-9])")
_PAIR_SEPARATORS = frozenset(",、/")
_DRIVE = re.compile(r"[A-Za-z]:\\")


def _coordinate_pairs(text: str) -> bool:
    """SPEC-PLN GD-3: two decimals with only commas, 、, slashes or white space between them, each
    with at least 3 decimal places, one within -90 to 90 and the other within -180 to 180 (either
    order)."""
    numbers = list(_DECIMAL.finditer(text))
    for a, b in zip(numbers, numbers[1:]):
        gap = text[a.end():b.start()]
        if not gap or not all(ch in _PAIR_SEPARATORS or ch.isspace() for ch in gap):
            continue
        if len(a.group(3)) < 3 or len(b.group(3)) < 3:
            continue
        x, y = (abs(float(f"{m.group(2)}.{m.group(3)}")) for m in (a, b))
        if (x <= 90 and y <= 180) or (y <= 90 and x <= 180):
            return True
    return False


def _nfkc(text, name: str) -> str:
    if not isinstance(text, str):
        raise TypeError(f"{name} takes a str")  # fixed text: the value is not echoed (DD-CON-2)
    return unicodedata.normalize("NFKC", text)


def has_coordinate_pair(text: str) -> bool:
    """V-9 and SPEC-PLN GD-3 (CL-CON-2): after NFKC, two adjacent decimals with only commas, 、,
    slashes or white space between them, each with at least 3 decimal places, one within -90 to 90
    and the other within -180 to 180 (either order)."""
    return _coordinate_pairs(_nfkc(text, "has_coordinate_pair"))


def has_gpx_name(text: str) -> bool:
    """V-9 (CL-CON-2): after NFKC, the text contains `.gpx` in any letter case."""
    return ".gpx" in _nfkc(text, "has_gpx_name").casefold()


def starts_like_path(text: str) -> bool:
    """V-9 (CL-CON-2): after NFKC and with leading white space removed, the text starts with a
    drive letter and a backslash (`[A-Za-z]:\\`), a slash or a backslash."""
    start = _nfkc(text, "starts_like_path").lstrip()
    return _DRIVE.match(start) is not None or start.startswith(("/", "\\"))


def _privacy_problems(text: str) -> list[str]:
    """V-9 on one string through the three public predicates: the fixed names of the problems
    found, in this order, never a part of the text."""
    problems = []
    if has_coordinate_pair(text):
        problems.append("contains a coordinate pair")
    if has_gpx_name(text):
        problems.append("contains .gpx")
    if starts_like_path(text):
        problems.append("starts like a file path")
    return problems


def _strings(obj, parts: tuple):
    if isinstance(obj, str):
        yield parts, obj
    elif isinstance(obj, dict):
        for key, value in obj.items():
            yield from _strings(value, parts + (key,))
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from _strings(value, parts + (index,))


def _v9(obj) -> list[str]:
    """Only for a Schema-valid object, so every key on a path is a Schema field name."""
    return [_v("V-9", _path(*parts), problem)
            for parts, text in _strings(obj, ()) for problem in _privacy_problems(text)]


# ================================================================== V-2, V-3: result_kind

# result_kind -> whether route, route_error, evaluation, recommended_plan_id, explanation and
# infeasibility_report have a value (SPEC-001 4.3 table).
_SHAPE_FIELDS = ("route", "route_error", "evaluation", "recommended_plan_id", "explanation",
                 "infeasibility_report")
_SHAPES = {
    "plan": (True, False, True, True, True, False),
    "infeasible": (True, False, True, False, False, True),
    "route_error": (False, True, False, False, False, False),
    "evaluation_failed": (True, False, True, False, False, False),
    "output_validation_error": (True, False, True, True, False, False),
}


def _v2(r: dict) -> list[str]:
    out = []
    kind = r["result_kind"]
    for field, present in zip(_SHAPE_FIELDS, _SHAPES[kind]):
        if present and r[field] is None:
            out.append(_v("V-2", field, "must have a value for the result_kind (4.3)"))
        elif not present and r[field] is not None:
            out.append(_v("V-2", field, "must be null for the result_kind (4.3)"))
    rounds = len(r["replan_rounds"])
    if kind == "route_error":
        for field in ("candidates", "replan_rounds", "rule5_log"):
            if r[field]:
                out.append(_v("V-2", field, "must be empty when result_kind is route_error (4.13)"))
        if r["adopted_conditions"]["route_id"] is not None:
            out.append(_v("V-2", "adopted_conditions/route_id",
                          "must be null when result_kind is route_error (4.13)"))
    else:
        if not 1 <= rounds <= 3:
            out.append(_v("V-2", "replan_rounds", "must hold 1 to 3 rounds for the result_kind"))
        if r["adopted_conditions"]["route_request"]["trip_type"] is None:
            out.append(_v("V-2", "adopted_conditions/route_request/trip_type",
                          "may be null only when result_kind is route_error (4.1)"))
    return out


def _v3(r: dict) -> list[str]:
    ev = r["evaluation"]
    if ev is None:
        return []
    out = []
    failed = r["result_kind"] == "evaluation_failed"
    if ev["completed"]:
        if ev["candidates_evaluated"] != ev["candidates_total"]:
            out.append(_v("V-3", "evaluation/candidates_evaluated",
                          "must equal candidates_total when completed"))
        if ev["failure"] is not None:
            out.append(_v("V-3", "evaluation/failure", "must be null when completed"))
        if failed:
            out.append(_v("V-3", "evaluation/completed",
                          "must be false when result_kind is evaluation_failed"))
    else:
        if not failed:
            out.append(_v("V-3", "evaluation/completed",
                          "false is allowed only when result_kind is evaluation_failed"))
        if ev["failure"] is None:
            out.append(_v("V-3", "evaluation/failure", "must have a value when not completed"))
    return out


# ================================================================== V-5: evidence references


def _v5(r: dict) -> list[str]:
    out = []
    ids = [ev["evidence_id"] for ev in r["evidence"]]
    seen = set()
    for k, evidence_id in enumerate(ids):
        if evidence_id in seen:
            out.append(_v("V-5", _path("evidence", k, "evidence_id"), "duplicate evidence_id"))
        seen.add(evidence_id)
    refs = []
    for i, cand in enumerate(r["candidates"]):
        for j, rr in enumerate(cand["rule_results"]):
            refs += [(_path("candidates", i, "rule_results", j, "evidence_ids", k), e)
                     for k, e in enumerate(rr["evidence_ids"])]
        fuel = cand["fuel_plan"]
        refs.append((_path("candidates", i, "fuel_plan", "profile_evidence_id"),
                     fuel["profile_evidence_id"]))
        refs += [(_path("candidates", i, "fuel_plan", "checkpoints", k, "station_evidence_id"),
                  cp["station_evidence_id"])
                 for k, cp in enumerate(fuel["checkpoints"]) if cp["station_evidence_id"] is not None]
        refs += [(_path("candidates", i, "weather", k, "evidence_id"), seg["evidence_id"])
                 for k, seg in enumerate(cand["weather"]) if seg["evidence_id"] is not None]
    if r["explanation"] is not None:
        refs += [(_path("explanation", "rule5", "evidence_ids", k), e)
                 for k, e in enumerate(r["explanation"]["rule5"]["evidence_ids"])]
    if r["route"] is not None:
        refs.append(("route/route_evidence_id", r["route"]["route_evidence_id"]))
    out += [_v("V-5", path, "points to no evidence_id in evidence")
            for path, evidence_id in refs if evidence_id not in seen]
    return out


# ================================================================== V-8: FuelPlan


def _v8(r: dict) -> list[str]:
    out = []
    route_id = r["adopted_conditions"]["route_id"]
    for i, cand in enumerate(r["candidates"]):
        base = _path("candidates", i, "fuel_plan", "checkpoints")
        previous = None
        after_unknown = False
        for k, cp in enumerate(cand["fuel_plan"]["checkpoints"]):
            path = _path(base, k)
            prefix, number = cp["checkpoint_id"].rsplit("-CP", 1)
            if route_id is not None and prefix != route_id:
                out.append(_v("V-8", _path(path, "checkpoint_id"),
                              "not a checkpoint of the adopted route"))
            if previous is not None and (previous[0] != prefix or int(number) <= previous[1]):
                out.append(_v("V-8", _path(path, "checkpoint_id"), "not in route order"))
            previous = (prefix, int(number))
            if cp["kind"] == "waypoint":
                out.append(_v("V-8", _path(path, "kind"), "a waypoint is not listed in a fuel plan"))
            if cp["kind"] != "fuel_station":
                if cp["station_status"] != "NOT_APPLICABLE":
                    out.append(_v("V-8", _path(path, "station_status"),
                                  "must be NOT_APPLICABLE unless kind is fuel_station"))
                if cp["refuel_planned"]:
                    out.append(_v("V-8", _path(path, "refuel_planned"),
                                  "must be false unless kind is fuel_station"))
            if after_unknown:
                for field in ("fuel_on_arrival_pct", "fuel_on_arrival_l"):
                    if cp[field] is not None:
                        out.append(_v("V-8", _path(path, field),
                                      "must be null after a station whose status is UNKNOWN"))
            if cp["station_status"] == "UNKNOWN":
                after_unknown = True
    return out


# ================================================================== V-10: RouteSummary

# route_source -> (snapshot_id, freeway_check, engine_time_s, target_gpx_ref) must have a value;
# leg_length_diff_* depend on trip_type for routing (SPEC-001 4.12 cross-field table).
_ROUTE_SOURCE_RULES = {
    "trip": {"snapshot_id": False, "freeway_check": False, "engine_time_s": False, "gpx": False},
    "routing": {"snapshot_id": True, "freeway_check": True, "engine_time_s": True, "gpx": False},
    "target_gpx": {"snapshot_id": False, "freeway_check": False, "engine_time_s": False,
                   "gpx": True},
}


def _v10(r: dict) -> list[str]:
    route = r["route"]
    if route is None:
        return []
    out = []
    rules = _ROUTE_SOURCE_RULES[route["route_source"]]
    for field in ("snapshot_id", "freeway_check", "engine_time_s"):
        if rules[field] and route[field] is None:
            out.append(_v("V-10", _path("route", field), "must have a value for the route_source"))
        elif not rules[field] and route[field] is not None:
            out.append(_v("V-10", _path("route", field), "must be null for the route_source"))
    gpx = r["adopted_conditions"]["route_request"]["target_gpx_ref"]
    gpx_path = "adopted_conditions/route_request/target_gpx_ref"
    if rules["gpx"] and gpx is None:
        out.append(_v("V-10", gpx_path, "must have a value for the route_source"))
    elif not rules["gpx"] and gpx is not None:
        out.append(_v("V-10", gpx_path, "must be null for the route_source"))
    diff_needed = route["route_source"] == "routing" and route["trip_type"] == "round_trip"
    for field in ("leg_length_diff_pct", "leg_length_diff_flag"):
        if diff_needed and route[field] is None:
            out.append(_v("V-10", _path("route", field),
                          "must have a value for a round trip from the routing engine"))
        elif not diff_needed and route[field] is not None:
            out.append(_v("V-10", _path("route", field),
                          "must be null unless the route is a round trip from the routing engine"))
    if route["freeway_check"] == "fail":  # for routing, pass is then the only value left
        out.append(_v("V-10", "route/freeway_check", "must not be fail"))
    pct, flag = route["leg_length_diff_pct"], route["leg_length_diff_flag"]
    if pct is not None and flag is not None and flag != (pct > 2):
        out.append(_v("V-10", "route/leg_length_diff_flag",
                      "must be true exactly when leg_length_diff_pct is greater than 2"))
    turnaround = route["turnaround_checkpoint_id"]
    if route["trip_type"] == "round_trip" and turnaround is None:
        out.append(_v("V-10", "route/turnaround_checkpoint_id", "must have a value for a round trip"))
    elif route["trip_type"] == "one_way" and turnaround is not None:
        out.append(_v("V-10", "route/turnaround_checkpoint_id", "must be null for a one-way trip"))
    return out


# ================================================================== V-11, V-12: status and ranking


def _status_of(rule_results: list) -> str:
    """SPEC-001 7.2 from rules 1 to 4."""
    results = [rr["result"] for rr in rule_results if rr["rule_id"] in (1, 2, 3, 4)]
    if "FAIL" in results:
        return "INFEASIBLE"
    if "UNKNOWN" in results:
        return "CONDITIONAL"
    return "FEASIBLE"


def _v11(r: dict) -> list[str]:
    return [_v("V-11", _path("candidates", i, "plan_status"),
               "not the status that rules 1 to 4 give (7.2)")
            for i, cand in enumerate(r["candidates"])
            if cand["plan_status"] != _status_of(cand["rule_results"])]


_RANK = {"FEASIBLE": 2, "CONDITIONAL": 1}


def _rank(cand: dict) -> tuple:
    return (_RANK[cand["plan_status"]], _instant(cand["departure_time"]))


def _v12(r: dict) -> list[str]:
    out = []
    rounds = r["replan_rounds"]
    if not rounds:
        last_round = []
        last = None
    else:
        last = rounds[-1]["round_index"]
        last_round = [c for c in r["candidates"] if c["round_index"] == last]
    usable = [c for c in last_round if c["plan_status"] != "INFEASIBLE"]
    recommended = r["recommended_plan_id"]
    if recommended is not None:
        found = [c for c in r["candidates"] if c["plan_id"] == recommended]
        if not found:
            out.append(_v("V-12", "recommended_plan_id", "points to no candidate"))
        else:
            cand = found[0]
            if last is None or cand["round_index"] != last:
                out.append(_v("V-12", "recommended_plan_id", "not a candidate of the last round"))
            if cand["plan_status"] == "INFEASIBLE":
                out.append(_v("V-12", "recommended_plan_id", "an INFEASIBLE candidate"))
            elif any(_rank(c) > _rank(cand) for c in usable):
                out.append(_v("V-12", "recommended_plan_id",
                              "the last round has a candidate that ranks higher (7.3)"))
    if r["result_kind"] == "infeasible" and usable:
        out.append(_v("V-12", "result_kind",
                      "infeasible while the last round has a candidate that is not INFEASIBLE"))
    return out


# ================================================================== V-13: candidates and rounds


def _v13(r: dict) -> list[str]:
    out = []
    rounds = r["replan_rounds"]
    seen = set()
    for i, cand in enumerate(r["candidates"]):
        if cand["plan_id"] in seen:
            out.append(_v("V-13", _path("candidates", i, "plan_id"), "duplicate plan_id"))
        seen.add(cand["plan_id"])
        if cand["round_index"] >= len(rounds):
            out.append(_v("V-13", _path("candidates", i, "round_index"),
                          "no such round in replan_rounds"))
    for k, rnd in enumerate(rounds):
        path = _path("replan_rounds", k)
        if rnd["round_index"] != k:
            out.append(_v("V-13", _path(path, "round_index"), "rounds are numbered 0, 1, 2 in order"))
        # "Only the last round has a stop_reason": earlier rounds have none (the last round: below).
        if k < len(rounds) - 1 and rnd["stop_reason"] is not None:
            out.append(_v("V-13", _path(path, "stop_reason"), "only the last round has a value"))
        if k == 0:
            if rnd["changes"]:
                out.append(_v("V-13", _path(path, "changes"), "must be empty in round 0"))
            if rnd["change_summary"] is not None:
                out.append(_v("V-13", _path(path, "change_summary"), "must be null in round 0"))
        else:
            if not rnd["changes"]:
                out.append(_v("V-13", _path(path, "changes"), "must not be empty after round 0"))
            if rnd["change_summary"] is None:
                out.append(_v("V-13", _path(path, "change_summary"),
                              "must have a value after round 0"))
    if rounds:
        out += _last_stop_reason(r)
    return out


_INFEASIBLE_STOPS = ("max_replans", "no_valid_change", "not_materially_different")


def _last_stop_reason(r: dict) -> list[str]:
    """CL-CON-1 (decision-20261120-issue29-qda, QDA-29-01): the last round's stop_reason agrees
    with result_kind, and `found` needs a usable candidate in the last round."""
    out = []
    rounds = r["replan_rounds"]
    path = _path("replan_rounds", len(rounds) - 1, "stop_reason")
    stop, kind = rounds[-1]["stop_reason"], r["result_kind"]
    if kind in ("plan", "output_validation_error") and stop != "found":
        out.append(_v("V-13", path, "must be found for the result_kind"))
    elif kind == "infeasible":
        if stop not in _INFEASIBLE_STOPS:
            out.append(_v("V-13", path, "must be max_replans, no_valid_change or "
                                        "not_materially_different for the result_kind"))
        elif stop == "max_replans" and len(rounds) != 3:
            out.append(_v("V-13", path, "max_replans only after 3 rounds"))
        elif stop != "max_replans" and len(rounds) == 3:
            out.append(_v("V-13", path, "after 3 rounds it must be max_replans"))
    elif kind == "evaluation_failed" and stop is not None:
        out.append(_v("V-13", path, "must be null when result_kind is evaluation_failed"))
    if stop == "found":
        last = rounds[-1]["round_index"]
        if not any(c["round_index"] == last and c["plan_status"] != "INFEASIBLE"
                   for c in r["candidates"]):
            out.append(_v("V-13", path,
                          "found needs a candidate that is not INFEASIBLE in the last round"))
    return out


# ================================================================== V-14: Explanation


def _v14(r: dict) -> list[str]:
    ex = r["explanation"]
    if ex is None:
        return []
    out = []
    if ex["rule5"]["rule_id"] != 5 or ex["rule5"]["result"] != "PASS":
        out.append(_v("V-14", "explanation/rule5", "must be the PASS of rule 5"))
    if (ex["planner_text"] is not None) != (ex["planner_text_status"] == "attached"):
        out.append(_v("V-14", "explanation/planner_text",
                      "has a value exactly when planner_text_status is attached"))
    return out


# ================================================================== V-15: time margin


def _v15(r: dict) -> list[str]:
    out = []
    for i, cand in enumerate(r["candidates"]):
        path = _path("candidates", i, "time_margin_s")
        margin, eta = cand["time_margin_s"], cand["eta_safe_end"]
        if eta is None:
            if margin is not None:
                out.append(_v("V-15", path, "must be null when eta_safe_end is null"))
            continue
        expected = _floor_seconds_between(cand["time_limit"], eta)  # exact, any fraction digits
        if margin != expected:
            out.append(_v("V-15", path, "must be floor(time_limit - eta_safe_end) in seconds"))
    return out


# ================================================================== V-16: adopted conditions


def _v16(r: dict) -> list[str]:
    out = []
    ac = r["adopted_conditions"]
    route_id = ac["route_id"]
    if r["route"] is not None and route_id != r["route"]["route_id"]:
        out.append(_v("V-16", "adopted_conditions/route_id", "must equal route/route_id"))
    on_route = (lambda cid: route_id is not None and cid.startswith(route_id + "-CP"))
    breaks, stops = ac["breaks"], ac["refuel_stops"]
    for k, b in enumerate(breaks):
        if not on_route(b["after_checkpoint_id"]):
            out.append(_v("V-16", _path("adopted_conditions", "breaks", k, "after_checkpoint_id"),
                          "not a checkpoint of route_id"))
    for k, s in enumerate(stops):
        if not on_route(s["checkpoint_id"]):
            out.append(_v("V-16", _path("adopted_conditions", "refuel_stops", k, "checkpoint_id"),
                          "not a checkpoint of route_id"))
    per_checkpoint = Counter(b["after_checkpoint_id"] for b in breaks)
    refuel_breaks = Counter(b["after_checkpoint_id"] for b in breaks if b["purpose"] == "refuel")
    stop_count = Counter(s["checkpoint_id"] for s in stops)
    for k, b in enumerate(breaks):
        path = _path("adopted_conditions", "breaks", k)
        if per_checkpoint[b["after_checkpoint_id"]] > 1:
            out.append(_v("V-16", path, "a checkpoint has more than one break"))
        if b["purpose"] == "refuel" and stop_count[b["after_checkpoint_id"]] != 1:
            out.append(_v("V-16", path, "a refuel break needs exactly one refuel stop there"))
    for k, s in enumerate(stops):
        if refuel_breaks[s["checkpoint_id"]] != 1:
            out.append(_v("V-16", _path("adopted_conditions", "refuel_stops", k),
                          "a refuel stop needs exactly one refuel break there"))
    if not _instant(ac["latest_arrival"]) > _instant(ac["earliest_departure"]):
        out.append(_v("V-16", "adopted_conditions/latest_arrival",
                      "must be later than earliest_departure"))
    rq = ac["route_request"]
    places = [("origin", rq["origin"]), ("destination", rq["destination"])]
    places += [(_path("via", k), p) for k, p in enumerate(rq["via"])]
    for name, place in places:
        if place is not None and place["kind"] != "road" and place["entry_ref_id"] is not None:
            out.append(_v("V-16", _path("adopted_conditions", "route_request", name, "entry_ref_id"),
                          "must be null unless kind is road"))
    return out


# ================================================================== V-17 to V-20: WeatherSegment

_PERIOD_FIELDS = ("forecast_period_start", "forecast_period_end", "forecast_resolution_h",
                  "evidence_id")
_FORECAST_EVIDENCE_ID = "EV-FORECAST"


def _weather_violations(weather: list, base: str, n_segments: int | None = None) -> list[str]:
    """V-17 to V-20 for one Schema-valid `weather` list. With `n_segments`, V-17 also checks that a
    non-empty list has exactly that many segments."""
    out = []
    if n_segments is not None and weather and len(weather) != n_segments:
        out.append(_v("V-17", _path(base),
                      "must be empty or hold exactly one segment for each segment of the route"))
    for k, seg in enumerate(weather):
        path = _path(base, k)
        if seg["seg_index"] != k:
            out.append(_v("V-17", _path(path, "seg_index"), "seg_index must be 0 to n - 1 in order"))
        pct, cls = seg["pop_pct"], seg["pop_class"]
        if (pct is None) != (cls is None):
            out.append(_v("V-18", _path(path, "pop_class"),
                          "pop_pct and pop_class are both null or both have a value"))
        elif pct is not None and cls != pop_class_of(pct):
            out.append(_v("V-18", _path(path, "pop_class"),
                          "not the class of pop_pct (SPEC-001 4.8)"))
        if pct is None:
            for field in _PERIOD_FIELDS:
                if seg[field] is not None:
                    out.append(_v("V-19", _path(path, field), "must be null when pop_pct is null"))
        else:
            for field in _PERIOD_FIELDS:
                if seg[field] is None:
                    out.append(_v("V-19", _path(path, field),
                                  "must have a value when pop_pct has a value"))
            start, end = seg["forecast_period_start"], seg["forecast_period_end"]
            if start is not None and end is not None and not _instant(start) < _instant(end):
                out.append(_v("V-19", _path(path, "forecast_period_end"),
                              "must be later than forecast_period_start"))
            hours = seg["forecast_resolution_h"]
            if hours is not None and hours < 1:
                out.append(_v("V-19", _path(path, "forecast_resolution_h"),
                              "must be a positive int"))
            if seg["evidence_id"] is not None and seg["evidence_id"] != _FORECAST_EVIDENCE_ID:
                out.append(_v("V-19", _path(path, "evidence_id"), "must be EV-FORECAST"))
        typ, safe = seg["arrival_typ"], seg["arrival_safe"]
        if (typ is None) != (safe is None):
            out.append(_v("V-20", _path(path, "arrival_safe"),
                          "arrival_typ and arrival_safe are both null or both have a value"))
        elif typ is not None and _instant(typ) > _instant(safe):
            out.append(_v("V-20", _path(path, "arrival_typ"),
                          "must not be later than arrival_safe"))
    return out


def _v17_v20(r: dict) -> list[str]:
    out = []
    lengths = set()
    for i, cand in enumerate(r["candidates"]):
        weather = cand["weather"]
        out += _weather_violations(weather, _path("candidates", i, "weather"))
        if weather:
            lengths.add(len(weather))
    if len(lengths) > 1:
        out.append(_v("V-17", "candidates",
                      "every weather that is not empty has the same number of segments (one route)"))
    return out


# ================================================================== public functions


def _plan_result_violations(r: dict) -> list[str]:
    out = []
    for check in (_v2, _v3, _v4, _v5, _v6_v7, _v8):
        out += check(r)
    out += _v9(r)
    for check in (_v10, _v11, _v12, _v13, _v14, _v15, _v16, _v17_v20):
        out += check(r)
    return out


# A fixed V-1 message for an object that the Schema check itself cannot process (R1-29-03): for
# example an int too long for Python's integer-to-string limit (jsonschema builds its own
# messages with repr), or nesting deeper than the recursion limit. The exception, its message and
# its chain are not kept.
UNCHECKABLE = "V-1: (root): the object cannot be checked against the Schema"


def _never_raises(check):
    """Run a public check; any exception becomes the fixed UNCHECKABLE violation (fail closed)."""
    def public(obj) -> list[str]:
        try:
            return check(obj)
        except Exception:  # noqa: BLE001 - nothing of the exception is returned or kept
            return [UNCHECKABLE]
    public.__name__, public.__qualname__, public.__doc__ = (
        check.__name__, check.__qualname__, check.__doc__)
    return public


@_never_raises
def validate_plan_response(response) -> list[str]:
    """SC-7: a PlanResult or a ClarificationRequest. V-1, then V-2 to V-16 for a PlanResult and
    V-9 for a ClarificationRequest. Returns every violation; an empty list means it conforms.
    Never raises: an object the checks cannot process is one V-1 violation."""
    if not _PLAN_RESPONSE.is_valid(response):
        if isinstance(response, dict) and "questions" in response and "result_kind" not in response:
            found = _schema_violations(_CLARIFICATION_REQUEST, response)
        else:
            found = _schema_violations(_PLAN_RESULT, response)
        return found or ["V-1: (root): matches none of the allowed forms"]
    if "result_kind" not in response:
        return _v9(response)
    return _plan_result_violations(response)


@_never_raises
def validate_rule_result(obj) -> list[str]:
    """One RuleResult (4.6): V-1, V-4 and V-9. Never raises."""
    found = _schema_violations(_RULE_RESULT, obj)
    if found:
        return found
    return _rule_result_violations(obj, "") + _v9(obj)


@_never_raises
def validate_evidence(obj) -> list[str]:
    """One Evidence (4.11): V-1, V-6, the part of V-7 that needs no data_mode (EV-ETA and
    EV-PROFILE are never live_api) and V-9. Never raises."""
    found = _schema_violations(_EVIDENCE, obj)
    if found:
        return found
    return _evidence_violations(obj, "") + _v9(obj)


def validate_weather_segments(weather, n_segments) -> list[str]:
    """One candidate's `weather` (SPEC-001 4.8; SPEC-WX WX-3) for a route of `n_segments` segments:
    V-1 (the WeatherSegment Schema), V-17 with the length, V-18 to V-20 and V-9. Paths start at the
    list (`0/pop_class`). Returns every violation; an empty list means it conforms. Never raises:
    an object the checks cannot process, or an `n_segments` that is not an int of at least 1, is one
    fixed violation."""
    if type(n_segments) is not int or n_segments < 1:
        return [_v("V-17", "(root)", "n_segments must be an int of at least 1")]
    try:
        found = _schema_violations(_WEATHER, weather)
        if found:
            return found
        return _weather_violations(weather, "", n_segments) + _v9(weather)
    except Exception:  # noqa: BLE001 - nothing of the exception is returned or kept
        return [UNCHECKABLE]
