"""Rule 2, fuel (SPEC-VAL v1 R2-1, R2-2; DESIGN.md §4.2; SPEC-001 5.2).

`judge_rule2` turns the fuel tool's result (`sources.fuel.FuelComputation`, FU-7) into rule 2's
RuleResult. FAIL comes before UNKNOWN (SD-11):

1. `below_reserve` not empty -> FAIL `R2_BELOW_RESERVE` (the reason names the first one);
2. otherwise `closed` not empty -> FAIL `R2_STATION_CLOSED` (the first one);
3. `eta_unknown` -> UNKNOWN `R2_ETA_UNKNOWN` (`UPSTREAM_UNKNOWN`);
4. otherwise `profile_missing` not empty -> UNKNOWN `R2_PROFILE_INCOMPLETE` (`MISSING_INPUT`);
5. otherwise `hours_unknown` not empty -> UNKNOWN `R2_STATION_HOURS_UNKNOWN` (`NO_SOURCE`, the
   first one);
6. otherwise PASS `R2_FUEL_OK`.

The order of the UNKNOWN reasons (R2-2): with the ETA unknown every planned station is UNKNOWN, so
"no opening hours" would mislead; a missing profile value is something the rider can supply. The
decision reads the unrounded lists of the computation, never the rounded FuelPlan numbers; the
FuelPlan is read only for the reason text (DF-1 times, DF-6 litres).

The computation is checked before it is judged: the lists hold checkpoint IDs of its FuelPlan of the
right kind and status, every CLOSED or UNKNOWN station of the FuelPlan is accounted for, and the
reserve is null exactly when a profile value is missing. A computation that does not hold together
is an error, never a PASS.

This module does not import `sources` (DD-VAL-2): the computation is read by its field names.
Malformed input raises TypeError or ValueError with fixed text that contains no value (DD-VAL-3).
The RuleResult goes through `make_rule_result` (RR-1, DD-VAL-4). Pure function; the standard
library, `moto_copilot.plan` and this package only.
"""
from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from datetime import datetime

from ..plan import DATETIME_PATTERN, fmt_liters, fmt_time
from ..plan.texts import (
    TX_REASON,
    TX_REASON_MISSING_BOTH,
    TX_REASON_MISSING_CONSUMPTION,
    TX_REASON_MISSING_TANK,
    TX_REASON_R2_FUEL_OK_NO_STATIONS,
)
from .results import evidence_list, make_rule_result

TANK = "tank_capacity_l"
CONSUMPTION = "consumption_l_per_100km"
_MISSING_TEXT = {
    (TANK,): TX_REASON_MISSING_TANK,
    (CONSUMPTION,): TX_REASON_MISSING_CONSUMPTION,
    (TANK, CONSUMPTION): TX_REASON_MISSING_BOTH,
}
_COMPARED_KINDS = ("fuel_station", "turnaround", "end")
_FIELDS = ("plan", "below_reserve", "closed", "hours_unknown", "eta_unknown", "profile_missing")


def _ids(value, name: str) -> tuple[str, ...]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"computation {name} must be a list or tuple of checkpoint IDs")
    out: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise TypeError(f"computation {name} must hold str only")
        if item in out:
            raise ValueError(f"computation {name} must not repeat an ID")
        out.append(item)
    return tuple(out)


def _finite(value) -> bool:
    return (not isinstance(value, bool) and isinstance(value, (int, float))
            and math.isfinite(value))


def _sc1(value) -> bool:
    """An SC-1 string of a real date and time (so `fmt_time` will not raise)."""
    if not isinstance(value, str) or re.match(DATETIME_PATTERN, value) is None:
        return False
    try:
        datetime.fromisoformat(value[:19] + "+08:00")
    except ValueError:
        return False
    return True


def _liters(value) -> str:
    """DF-6 of a finite number; a value too large for DF-6 is an error raised outside the handler,
    so no exception chain is kept."""
    try:
        text = fmt_liters(value)
    except ValueError:
        text = None
    if text is None:
        raise ValueError("a fuel value of the computation is too large to be written")
    return text


def _read(computation) -> dict:
    """The six fields of a FuelComputation, checked for shape and for holding together."""
    fields = {}
    for name in _FIELDS:
        if not hasattr(computation, name):
            raise TypeError("computation must be a FuelComputation")
        fields[name] = getattr(computation, name)
    plan = fields["plan"]
    if not isinstance(plan, Mapping) or "reserve_l" not in plan or "checkpoints" not in plan:
        raise TypeError("computation plan must be a FuelPlan dict")
    rows = plan["checkpoints"]
    if isinstance(rows, (str, bytes)) or not isinstance(rows, Sequence):
        raise TypeError("computation plan checkpoints must be a list")
    by_id: dict[str, Mapping] = {}
    for row in rows:
        if not isinstance(row, Mapping) or not all(
                k in row for k in ("checkpoint_id", "kind", "arrival_typ", "arrival_safe",
                                   "fuel_on_arrival_l", "station_status")):
            raise TypeError("computation plan checkpoints must be FuelCheckpoint dicts")
        cid = row["checkpoint_id"]
        if not isinstance(cid, str) or cid in by_id:
            raise ValueError("computation plan checkpoints need distinct checkpoint IDs")
        by_id[cid] = row

    below = _ids(fields["below_reserve"], "below_reserve")
    closed = _ids(fields["closed"], "closed")
    hours_unknown = _ids(fields["hours_unknown"], "hours_unknown")
    eta_unknown = fields["eta_unknown"]
    if not isinstance(eta_unknown, bool):
        raise TypeError("computation eta_unknown must be a bool")
    missing = _ids(fields["profile_missing"], "profile_missing")
    if missing and missing not in _MISSING_TEXT:
        raise ValueError("computation profile_missing must name tank_capacity_l and/or "
                         "consumption_l_per_100km, in that order")

    reserve_l = plan["reserve_l"]
    if missing:
        if reserve_l is not None:
            raise ValueError("computation plan reserve_l must be null when a profile value is "
                             "missing")
        if below:
            raise ValueError("computation below_reserve must be empty when a profile value is "
                             "missing")
    elif not _finite(reserve_l):
        raise ValueError("computation plan reserve_l must be a finite number")

    for cid in below:
        row = by_id.get(cid)
        if row is None or row["kind"] not in _COMPARED_KINDS or not _finite(row["fuel_on_arrival_l"]):
            raise ValueError("computation below_reserve holds an ID that is not a compared "
                             "checkpoint with a fuel value")
    for cid in closed:
        row = by_id.get(cid)
        if (row is None or row["kind"] != "fuel_station" or row["station_status"] != "CLOSED"
                or not _sc1(row["arrival_typ"]) or not _sc1(row["arrival_safe"])):
            raise ValueError("computation closed holds an ID that is not a CLOSED station with an "
                             "arrival")
    for cid in hours_unknown:
        row = by_id.get(cid)
        if row is None or row["kind"] != "fuel_station" or row["station_status"] != "UNKNOWN":
            raise ValueError("computation hours_unknown holds an ID that is not an UNKNOWN station")
    for cid, row in by_id.items():
        if row["station_status"] == "CLOSED" and cid not in closed:
            raise ValueError("computation closed misses a CLOSED station of the plan")
        if row["station_status"] == "UNKNOWN" and not eta_unknown and cid not in hours_unknown:
            raise ValueError("computation leaves an UNKNOWN station of the plan unexplained")
    return {"by_id": by_id, "reserve_l": reserve_l, "below": below, "closed": closed,
            "hours_unknown": hours_unknown, "eta_unknown": eta_unknown, "missing": missing,
            "has_stations": any(row["kind"] == "fuel_station" for row in by_id.values())}


def _label(checkpoint_labels: Mapping, cid: str) -> str:
    label = checkpoint_labels.get(cid)
    if not isinstance(label, str) or not label:
        raise ValueError("checkpoint_labels needs a non-empty label for the checkpoint in the reason")
    return label


def judge_rule2(computation, *, eta_unknown_detail, checkpoint_labels, evidence_ids) -> dict:
    """R2-1: rule 2 for one candidate.

    `computation` is the `FuelComputation` of `sources.compute_fuel_plan` for this candidate.
    `eta_unknown_detail` is the non-empty text of TX-REASON's `{eta_unknown_detail}` when
    `computation.eta_unknown` is True and None otherwise. `checkpoint_labels` maps a checkpoint ID
    to its TX-CPLABEL text (`plan.checkpoint_label`); it must hold the checkpoint the reason names.
    `evidence_ids` goes to the RuleResult as given (RR-1)."""
    c = _read(computation)
    if not isinstance(checkpoint_labels, Mapping):
        raise TypeError("checkpoint_labels must be a mapping")
    if c["eta_unknown"]:
        if not isinstance(eta_unknown_detail, str) or not eta_unknown_detail:
            raise ValueError("eta_unknown_detail must be a non-empty str when the ETA is unknown")
    elif eta_unknown_detail is not None:
        raise ValueError("eta_unknown_detail must be None when the ETA is known")
    evidence = evidence_list(evidence_ids)

    if c["below"]:
        cid = c["below"][0]
        reason = TX_REASON["R2_BELOW_RESERVE"].format(
            cp=_label(checkpoint_labels, cid),
            fuel_l=_liters(c["by_id"][cid]["fuel_on_arrival_l"]),
            reserve_l=_liters(c["reserve_l"]))
        return make_rule_result(2, "R2_BELOW_RESERVE", reason, evidence)
    if c["closed"]:
        cid = c["closed"][0]
        row = c["by_id"][cid]
        reason = TX_REASON["R2_STATION_CLOSED"].format(
            cp=_label(checkpoint_labels, cid), arrival_typ=fmt_time(row["arrival_typ"]),
            arrival_safe=fmt_time(row["arrival_safe"]))
        return make_rule_result(2, "R2_STATION_CLOSED", reason, evidence)
    if c["eta_unknown"]:
        reason = TX_REASON["R2_ETA_UNKNOWN"].format(eta_unknown_detail=eta_unknown_detail)
        return make_rule_result(2, "R2_ETA_UNKNOWN", reason, evidence,
                                reason_class="UPSTREAM_UNKNOWN")
    if c["missing"]:
        reason = TX_REASON["R2_PROFILE_INCOMPLETE"].format(missing=_MISSING_TEXT[c["missing"]])
        return make_rule_result(2, "R2_PROFILE_INCOMPLETE", reason, evidence,
                                reason_class="MISSING_INPUT")
    if c["hours_unknown"]:
        reason = TX_REASON["R2_STATION_HOURS_UNKNOWN"].format(
            cp=_label(checkpoint_labels, c["hours_unknown"][0]))
        return make_rule_result(2, "R2_STATION_HOURS_UNKNOWN", reason, evidence,
                                reason_class="NO_SOURCE")
    template = TX_REASON["R2_FUEL_OK"] if c["has_stations"] else TX_REASON_R2_FUEL_OK_NO_STATIONS
    reason = template.format(reserve_l=_liters(c["reserve_l"]))
    return make_rule_result(2, "R2_FUEL_OK", reason, evidence)
