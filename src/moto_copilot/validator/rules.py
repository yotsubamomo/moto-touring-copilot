"""Rules 1 and 4 (SPEC-VAL v1 R1-1, R1-2, R4-1; DESIGN.md §4.2; SPEC-001 5.2, 7.6).

Rule 1 checks the conservative arrival at the route's end (`eta_safe_end`, the conservative estimate
of the ETA output; it is not a percentile) against the time limit. For a round trip the end is the
starting point, so the arrival at the turnaround does not decide the rule. Order (R1-1):

1. ETA status `unknown` -> UNKNOWN `R1_ETA_UNKNOWN` (`UPSTREAM_UNKNOWN`).
2. `eta_safe_end > latest_arrival` -> FAIL `R1_OVER_LATEST_ARRIVAL`, also when the civil dusk is
   unknown (FAIL comes before UNKNOWN).
3. civil dusk known and `eta_safe_end > civil_dusk` -> FAIL `R1_OVER_CIVIL_DUSK`.
4. civil dusk unknown -> UNKNOWN `R1_DUSK_UNAVAILABLE` with the reason class given for it
   (`SOURCE_ERROR` or `NO_SOURCE`); an unknown dusk without a class is an error.
5. otherwise PASS `R1_WITHIN_LIMIT`. Arriving exactly at the limit or at the dusk is a PASS.

`time_limit` is min(civil dusk, latest arrival), or the latest arrival when the dusk is unknown;
`time_margin_s` is floor(time_limit - eta_safe_end) in whole seconds, computed exactly from the
`timedelta` (negative margins round down too), and None when the ETA is unknown (R1-2).

Rule 4 is never PASS by default: without an event source it is UNKNOWN `R4_NO_SOURCE` with no
evidence. Whether an event lies on this route on this day is decided by the road-event tool before
the call (G-SRC); rule 4 only counts what it is given.

Every time is a timezone-aware `datetime`; a naive one is an error. Malformed input raises TypeError
or ValueError with fixed text that contains no value (DD-VAL-3); there is no default result. Every
RuleResult goes through `make_rule_result` (RR-1, DD-VAL-4). Pure functions; the standard library,
`moto_copilot.plan` and this package only (DD-VAL-2).
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import NamedTuple, Optional

from ..plan import DATE_PATTERN, DEADLINE_LABELS, fmt_date, fmt_time
from ..plan.texts import TX_REASON
from .results import evidence_list, make_rule_result

ETA_OK = "ok"
ETA_UNKNOWN = "unknown"
ETA_STATUSES = (ETA_OK, ETA_UNKNOWN)  # contract 4, ETA header `status`
DUSK_UNKNOWN_CLASSES = ("SOURCE_ERROR", "NO_SOURCE")  # TB-2 for R1_DUSK_UNAVAILABLE
TRIP_TYPES = ("one_way", "round_trip")


class Rule1Outcome(NamedTuple):
    """R1-1: the rule 1 RuleResult, the time limit used (R1-2) and the time margin in seconds
    (None when the ETA is unknown)."""

    rule_result: dict
    time_limit: datetime
    time_margin_s: Optional[int]


def _aware(value, name: str) -> datetime:
    if not isinstance(value, datetime):
        raise TypeError(f"{name} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must have a timezone")
    return value


def _plan_date(value) -> date:
    """A `date`, or a `YYYY-MM-DD` string of a real date (DF-7, SC-1). A `datetime` is an error:
    which day it is depends on a timezone. Errors are raised outside any handler, so no exception
    chain is kept."""
    if isinstance(value, str):
        parsed = None
        if re.match(DATE_PATTERN, value) is not None:
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                parsed = None
        if parsed is None:
            raise ValueError("plan_date must be a real date written YYYY-MM-DD")
        return parsed
    if isinstance(value, datetime) or not isinstance(value, date):
        raise TypeError("plan_date must be a date or a YYYY-MM-DD string")
    return value


def _floor_seconds(later: datetime, earlier: datetime) -> int:
    """Exact floor(later - earlier) in seconds. A timedelta keeps days, seconds in [0, 86400) and
    microseconds in [0, 10**6), so days * 86400 + seconds is the floor, for negative values too."""
    delta = later - earlier
    return delta.days * 86400 + delta.seconds


def judge_rule1(*, eta_status: str, eta_safe_end: Optional[datetime], latest_arrival: datetime,
                civil_dusk: Optional[datetime], dusk_unknown_class: Optional[str], trip_type: str,
                eta_unknown_detail: Optional[str], evidence_ids) -> Rule1Outcome:
    """R1-1, R1-2: rule 1 for one candidate.

    `eta_status` is the ETA header's status, `ok` or `unknown`. With `ok`, `eta_safe_end` is the
    conservative arrival at the end of the route (aware datetime) and `eta_unknown_detail` is None;
    with `unknown`, `eta_safe_end` is None and `eta_unknown_detail` is the non-empty text of
    TX-REASON's `{eta_unknown_detail}`. `civil_dusk` is an aware datetime, or None when it is
    unknown; `dusk_unknown_class` is None when the dusk is known and `SOURCE_ERROR` or `NO_SOURCE`
    when it is not. `trip_type` (`one_way` or `round_trip`) selects the deadline label of the
    reason text. `evidence_ids` goes to the RuleResult as given (RR-1)."""
    if not isinstance(eta_status, str) or eta_status not in ETA_STATUSES:
        raise ValueError("eta_status must be ok or unknown")
    latest_arrival = _aware(latest_arrival, "latest_arrival")
    if civil_dusk is None:
        if not isinstance(dusk_unknown_class, str) or dusk_unknown_class not in DUSK_UNKNOWN_CLASSES:
            raise ValueError("an unknown civil_dusk needs dusk_unknown_class SOURCE_ERROR or NO_SOURCE")
    else:
        civil_dusk = _aware(civil_dusk, "civil_dusk")
        if dusk_unknown_class is not None:
            raise ValueError("dusk_unknown_class must be None when civil_dusk is known")
    if not isinstance(trip_type, str) or trip_type not in TRIP_TYPES:
        raise ValueError("trip_type must be one_way or round_trip")
    deadline_label = DEADLINE_LABELS[trip_type]
    if eta_status == ETA_UNKNOWN:
        if eta_safe_end is not None:
            raise ValueError("eta_safe_end must be None when eta_status is unknown")
        if not isinstance(eta_unknown_detail, str) or not eta_unknown_detail:
            raise ValueError("eta_unknown_detail must be a non-empty str when eta_status is unknown")
    else:
        eta_safe_end = _aware(eta_safe_end, "eta_safe_end")
        if eta_unknown_detail is not None:
            raise ValueError("eta_unknown_detail must be None when eta_status is ok")
    evidence = evidence_list(evidence_ids)

    time_limit = latest_arrival if civil_dusk is None else min(civil_dusk, latest_arrival)

    if eta_status == ETA_UNKNOWN:
        code = "R1_ETA_UNKNOWN"
        reason = TX_REASON[code].format(eta_unknown_detail=eta_unknown_detail)
        result = make_rule_result(1, code, reason, evidence, reason_class="UPSTREAM_UNKNOWN")
        return Rule1Outcome(result, time_limit, None)

    eta_text = fmt_time(eta_safe_end)
    reason_class = None
    if eta_safe_end > latest_arrival:
        code = "R1_OVER_LATEST_ARRIVAL"
        reason = TX_REASON[code].format(eta_safe_end=eta_text, deadline_label=deadline_label,
                                        latest_arrival=fmt_time(latest_arrival))
    elif civil_dusk is not None and eta_safe_end > civil_dusk:
        code = "R1_OVER_CIVIL_DUSK"
        reason = TX_REASON[code].format(eta_safe_end=eta_text, civil_dusk=fmt_time(civil_dusk))
    elif civil_dusk is None:
        code = "R1_DUSK_UNAVAILABLE"
        reason_class = dusk_unknown_class
        reason = TX_REASON[code].format(eta_safe_end=eta_text, deadline_label=deadline_label,
                                        latest_arrival=fmt_time(latest_arrival))
    else:
        code = "R1_WITHIN_LIMIT"
        reason = TX_REASON[code].format(eta_safe_end=eta_text, time_limit=fmt_time(time_limit))
    result = make_rule_result(1, code, reason, evidence, reason_class=reason_class)
    return Rule1Outcome(result, time_limit, _floor_seconds(time_limit, eta_safe_end))


def judge_rule4(*, source_available: bool, n_events: int, plan_date, evidence_ids) -> dict:
    """R4-1: rule 4 for one candidate.

    `source_available` is a bool. `n_events` is the number of closure or control events that the
    road-event tool found on this route on `plan_date` (an int >= 0; 0 when there is no source).
    `plan_date` is a `date` or a `YYYY-MM-DD` string (DF-7). Without a source the result is UNKNOWN
    `R4_NO_SOURCE` (`NO_SOURCE`) and `evidence_ids` must be empty; with a source, one event or more
    is FAIL `R4_ROAD_EVENT` and none is PASS `R4_NO_EVENT`. Rule 4 is never PASS without a source."""
    if not isinstance(source_available, bool):
        raise TypeError("source_available must be a bool")
    if type(n_events) is not int:
        raise TypeError("n_events must be an int")
    if n_events < 0:
        raise ValueError("n_events must not be negative")
    date_text = fmt_date(_plan_date(plan_date))
    evidence = evidence_list(evidence_ids)
    if not source_available:
        if n_events != 0:
            raise ValueError("n_events must be 0 when there is no event source")
        if evidence:
            raise ValueError("evidence_ids must be empty when there is no event source")
        return make_rule_result(4, "R4_NO_SOURCE", TX_REASON["R4_NO_SOURCE"], evidence,
                                reason_class="NO_SOURCE")
    if n_events >= 1:
        return make_rule_result(4, "R4_ROAD_EVENT", TX_REASON["R4_ROAD_EVENT"].format(n=n_events),
                                evidence)
    return make_rule_result(4, "R4_NO_EVENT", TX_REASON["R4_NO_EVENT"].format(plan_date=date_text),
                            evidence)
