"""Replanning (SPEC-PLN v1 RP-1 to RP-7; Algorithm 1 lines 17 to 20; SPEC-001 4.9, 7.8; PLN-4).

`plan_rounds` evaluates round 0 and, while no usable candidate is found, asks the Planner's REPLAN
step for changes to the arrangement, at most twice:

- RP-1, the loop. After round r is evaluated: if the evaluation failed (EV-8), the loop ends with no
  stop reason (`evaluation_failed`, CL-CON-1); `found` is judged only for a round whose `failure` is
  None (R-35-PLN4-1). The round has a usable candidate when `validator.recommend` gives one
  (R-30-PLN4-1: `found`, `best_status` and the end are decided only with `validator.recommend` and
  `validator.best_status`; nothing is ranked here) -> `found`. After two replans -> `max_replans`
  (no third REPLAN, D12). Otherwise `planner.replan(ReplanInput)`: a `StepFailure`, an output that
  is not a well-formed `ReplanOutput`, a step that raises, or a proposal that is not legal (RP-3)
  -> `no_valid_change`; a proposal that, applied, is not materially different from the round
  before (RP-5) -> `not_materially_different` (D11). Neither of the two is evaluated. Otherwise round
  r + 1 is evaluated with the new arrangement.
- RP-2, RP-3: every change is `{kind, checkpoint_id, to_duration_min}` (the `ReplanChange` of
  `planner.types`, checked again here because a frozen dataclass can still be changed, and a field
  can even be deleted: a missing field also refuses the proposal, R1-36-01). The whole
  proposal is refused if any change is not legal against the arrangement of the round just
  evaluated: the checkpoint must be on this route, and a proposal has at most one change per
  checkpoint; `add_refuel` needs a `fuel_station` checkpoint that is not at position 0 or n
  (R-34-PLN4-1), has no refuel stop and no break yet, and whose `station_ref` has opening-hours
  data in TL-2 (`hours[station_ref]` is given and is not None; FU-6); `remove_refuel` only removes a
  refuel stop of origin `planner` or `replan`; `add_break` needs a checkpoint where a break can be
  arranged (`waypoint`, `fuel_station`, `turnaround`, not at position 0 or n) that has no break, and
  adds a `rest` break of origin `replan`; `remove_break` and `change_break_duration` only touch a
  `rest` break of origin `rider_profile` or `replan`. So the rider's breaks (origin `free_text`,
  `clarification`) and the rider's refuel stops can never be removed, moved or shortened (S51, S84);
  after applying, this is checked once more and a difference is an internal error.
- RP-4: the changes are applied in the proposal's order. `add_refuel` adds the RefuelStop (origin
  `replan`) and its BR-5 refuel break; `remove_refuel` removes both. The result still has at most
  one break per checkpoint and one refuel break per refuel stop (V-16; `evaluate_round` checks it
  again before the next round).
- RP-5: (the set of (checkpoint, duration, purpose) of the breaks, the set of refuel checkpoints)
  equal to the round before -> not materially different.
- RP-6: one ReplanRound per evaluated round (`RoundEvaluation.round_record`): `changes` are the
  ArrangementChange dicts of the proposal applied for that round (empty in round 0), with
  `from_duration_s` taken from the arrangement before the change (the break at that checkpoint, or
  None when there is none) and `to_duration_s` = `to_duration_min * 60` (None for the kinds without
  a length); `change_summary` is TX-CHG (null in round 0); `best_status` is VAL ST-5; only the last
  round has a `stop_reason`, as in CL-CON-1.
- RP-7: the ReplanInput has no coordinates: the round, the trip type, the deadline label (TB-6),
  each candidate of the round (DF-1 departure, plan status, FAIL and UNKNOWN rules with their codes,
  DF-1 `eta_safe_end`), each checkpoint (code, kind, TX-CPLABEL, leg, DF-5 distance from the start
  from the `cum_length_m` of the segment that ends there), the current breaks and refuel stops with
  whether REPLAN may change them, and `refuel_duration_min`. The leg (CL-PLN-17): on a round trip the
  turnaround itself and every checkpoint before it in travel order are `outbound`, the ones after it
  `return`; a one-way trip is all `outbound`.
- CL-PLN-18: every break lasts a positive whole number of minutes. `plan_rounds` refuses any other
  length in the arrangement it is given (fixed-message ValueError, a program error) before any round
  is evaluated and before the Planner is asked; nothing is rounded or changed.

Every ETA, fuel computation and rule result comes from `planner.evaluate.evaluate_round` (C-2 of
#35); every round recomputes them with `compute_fuel_plan`, so nothing here edits a FuelComputation
(C-12 of #31). Arguments that are missing or malformed raise TypeError or ValueError with a fixed
message (C-6 of #35); they are never turned into a plan. The Planner step is injected (PD-INJ,
`PlannerSteps`): this module imports no language model client, no HTTP client and nothing of
`moto_copilot.planner.llm` (DD-PLN-2). Nothing of an exception the Planner step raises is kept
(DD-PLN-5). In memory only (DD-PLN-4). Error messages, exception arguments and `repr`s show no
input value (DD-CON-2, CL-PLN-14).
"""
from __future__ import annotations

import copy
import functools
from collections.abc import Sequence

from ..plan import DEADLINE_LABELS, MAX_REPLANS, fmt_km, fmt_minutes, fmt_time, texts
from ..plan.schema import CHANGE_KINDS
from ..validator import recommend
from .breaks import RESTABLE_KINDS
from .evaluate import PreparedRoute, RoundEvaluation, evaluate_round
from .profile import RiderProfile
from .types import (
    ReplanBreak,
    ReplanCandidate,
    ReplanChange,
    ReplanCheckpoint,
    ReplanInput,
    ReplanOutput,
    ReplanRefuelStop,
    RuleCode,
    StationInputs,
)

__all__ = [
    "CHANGEABLE_BREAK_ORIGINS",
    "CHANGEABLE_REFUEL_ORIGINS",
    "ReplanResult",
    "plan_rounds",
]

CHANGEABLE_BREAK_ORIGINS = ("rider_profile", "replan")
"""RP-3: the `rest` breaks REPLAN may remove or change (SPEC-001 4.1 rule 7)."""
CHANGEABLE_REFUEL_ORIGINS = ("planner", "replan")
"""RP-3: the refuel stops REPLAN may remove (SPEC-001 4.1 RefuelStop, 4.9)."""

_RIDER_ORIGINS = ("free_text", "clarification")
_DURATION_KINDS = ("add_break", "change_break_duration")
_MINUTES_MIN, _MINUTES_MAX = 1, 600
_KEY = object()  # only this module makes ReplanResult objects

_FOUND, _MAX_REPLANS = "found", "max_replans"
_NO_VALID_CHANGE, _NOT_DIFFERENT = "no_valid_change", "not_materially_different"


def _no_chain(function):
    """The public function raises its own TypeError or ValueError (fixed messages) with no chain,
    also when it is called while the caller handles another exception. Any other exception that
    gets out (an internal error) leaves with no chain as well (R1-36-01, DD-CON-2)."""
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Exception as error:  # noqa: BLE001 - the same object is raised again, chain cleared
            error.__cause__ = None
            error.__context__ = None
            error.__suppress_context__ = False
            raise error
    return wrapper


# ================================================================ the route as REPLAN sees it

class _Route:
    """The checkpoints of the prepared route, read once from its frozen records (EV-2)."""

    def __init__(self, prepared: PreparedRoute) -> None:
        _, segments, checkpoints = prepared.records()
        cumulative = {s["seg_index"]: s["cum_length_m"] for s in segments}
        turnaround = [i for i, cp in enumerate(checkpoints) if cp["kind"] == "turnaround"]
        self.n = prepared.n_segments
        self.ids = tuple(cp["checkpoint_id"] for cp in checkpoints)
        self.order = {cid: i for i, cid in enumerate(self.ids)}
        self.kind = {cp["checkpoint_id"]: cp["kind"] for cp in checkpoints}
        self.position = {cp["checkpoint_id"]: cp["after_seg_count"] for cp in checkpoints}
        self.station_ref = {cp["checkpoint_id"]: cp.get("station_ref") for cp in checkpoints}
        self.distance_m = {cp["checkpoint_id"]: (0 if cp["after_seg_count"] == 0
                                                 else cumulative[cp["after_seg_count"] - 1])
                           for cp in checkpoints}
        # BR-1 splits the travel order at the turnaround; the turnaround ends the outbound leg.
        self.leg = {cid: ("outbound" if not turnaround or i <= turnaround[0] else "return")
                    for i, cid in enumerate(self.ids)}
        self.labels = prepared.checkpoint_labels()

    def restable(self, cid: str) -> bool:
        return self.kind[cid] in RESTABLE_KINDS and 0 < self.position[cid] < self.n

    def in_travel_order(self, by_checkpoint: dict) -> list[dict]:
        return [copy.deepcopy(by_checkpoint[cid]) for cid in self.ids if cid in by_checkpoint]


class _Arrangement:
    """The breaks and refuel stops of one round, keyed by checkpoint."""

    __slots__ = ("breaks", "stops")

    def __init__(self, breaks: dict, stops: dict) -> None:
        self.breaks = breaks
        self.stops = stops

    @classmethod
    def of(cls, breaks: Sequence[dict], stops: Sequence[dict]) -> _Arrangement:
        """From lists `evaluate_round` has already accepted (contract 4, V-16)."""
        return cls({b["after_checkpoint_id"]: copy.deepcopy(b) for b in breaks},
                   {s["checkpoint_id"]: copy.deepcopy(s) for s in stops})

    def copy(self) -> _Arrangement:
        return _Arrangement(copy.deepcopy(self.breaks), copy.deepcopy(self.stops))

    def signature(self) -> tuple[frozenset, frozenset]:
        """RP-5: what counts for a material difference."""
        return (frozenset((cid, b["duration_s"], b["purpose"]) for cid, b in self.breaks.items()),
                frozenset(self.stops))


# ================================================================ RP-7: the ReplanInput

def _whole_minutes(duration_s: int) -> int:
    """An internal assertion: `plan_rounds` has already refused other lengths (CL-PLN-18)."""
    if type(duration_s) is not int or duration_s <= 0 or duration_s % 60:
        raise ValueError("a break length is not a whole number of minutes")
    return duration_s // 60


def _rule_codes(candidate: dict, result: str) -> tuple[RuleCode, ...]:
    return tuple(RuleCode(r["rule_id"], r["reason_code"]) for r in candidate["rule_results"]
                 if r["result"] == result)


def _replan_candidate(candidate: dict) -> ReplanCandidate:
    safe = candidate["eta_safe_end"]
    return ReplanCandidate(departure=fmt_time(candidate["departure_time"]),
                           plan_status=candidate["plan_status"],
                           fail_rules=_rule_codes(candidate, "FAIL"),
                           unknown_rules=_rule_codes(candidate, "UNKNOWN"),
                           eta_safe_end=None if safe is None else fmt_time(safe))


def _replan_input(route: _Route, evaluation: RoundEvaluation, arrangement: _Arrangement,
                  trip_type: str, refuel_duration_min: int) -> ReplanInput:
    checkpoints = tuple(
        ReplanCheckpoint(checkpoint_id=cid, kind=route.kind[cid], label=route.labels[cid],
                         leg=route.leg[cid], distance_km=fmt_km(route.distance_m[cid]))
        for cid in route.ids)
    breaks = tuple(
        ReplanBreak(checkpoint_id=b["after_checkpoint_id"],
                    duration_min=_whole_minutes(b["duration_s"]), purpose=b["purpose"],
                    origin=b["origin"],
                    changeable=b["purpose"] == "rest" and b["origin"] in CHANGEABLE_BREAK_ORIGINS)
        for b in route.in_travel_order(arrangement.breaks))
    stops = tuple(
        ReplanRefuelStop(checkpoint_id=s["checkpoint_id"], origin=s["origin"],
                         changeable=s["origin"] in CHANGEABLE_REFUEL_ORIGINS)
        for s in route.in_travel_order(arrangement.stops))
    return ReplanInput(round_index=evaluation.round_index, trip_type=trip_type,
                       deadline_label=DEADLINE_LABELS[trip_type],
                       candidates=tuple(_replan_candidate(c) for c in evaluation.candidates),
                       checkpoints=checkpoints, breaks=breaks, refuel_stops=stops,
                       refuel_duration_min=refuel_duration_min)


# ================================================================ RP-2, RP-3, RP-4

def _ask(replan, request: ReplanInput):
    """Calls the injected REPLAN step. An exception it raises is a failed step; nothing of it is
    kept (DD-PLN-5)."""
    failed, output = False, None
    try:
        output = replan(request)
    except Exception:  # noqa: BLE001 - DD-PLN-5: the step failed, the exception is not kept
        failed = True
    if failed:
        return None
    return output


_MISSING = object()


def _field(obj, name: str):
    """A slot of an object of an exact `planner.types` class, or `_MISSING` when the slot was
    deleted (`object.__delattr__`). Nothing of the AttributeError is kept (R1-36-01)."""
    try:
        return object.__getattribute__(obj, name)
    except AttributeError:
        return _MISSING


def _proposal(output) -> tuple[tuple[str, str, int | None], ...] | None:
    """RP-2: the changes of a well-formed `ReplanOutput`, or None (a `StepFailure`, anything else,
    a missing field, or a change that does not have the RP-2 shape). The whole proposal is refused;
    nothing of it is applied."""
    if type(output) is not ReplanOutput:  # a StepFailure, or anything else
        return None
    changes = _field(output, "changes")
    if type(changes) is not tuple:  # also a deleted `changes`
        return None
    out = []
    for change in changes:
        if type(change) is not ReplanChange:
            return None
        # a deleted field is `_MISSING`, which none of the checks below accepts
        kind = _field(change, "kind")
        cid = _field(change, "checkpoint_id")
        to_min = _field(change, "to_duration_min")
        if type(kind) is not str or kind not in CHANGE_KINDS or type(cid) is not str:
            return None
        if kind in _DURATION_KINDS:
            if type(to_min) is not int or not _MINUTES_MIN <= to_min <= _MINUTES_MAX:
                return None
        elif to_min is not None:
            return None
        out.append((kind, cid, to_min))
    return tuple(out)


def _has_hours(stations: StationInputs, station_ref) -> bool:
    """7.8 「有資料的加油站」: FU-6 hours given for the station (None or no key means no data)."""
    return type(station_ref) is str and stations.hours.get(station_ref) is not None


def _changeable_rest(entry) -> bool:
    return (entry is not None and entry["purpose"] == "rest"
            and entry["origin"] in CHANGEABLE_BREAK_ORIGINS)


def _apply(route: _Route, stations: StationInputs, before: _Arrangement, changes,
           refuel_duration_min: int) -> tuple[_Arrangement, list[dict]] | None:
    """RP-3 then RP-4. None when any change is not legal (the whole proposal is refused). Legality
    is judged against the arrangement before the proposal; with at most one change per checkpoint
    the order of the changes does not change that."""
    after = before.copy()
    records: list[dict] = []
    seen: set[str] = set()
    for kind, cid, to_min in changes:
        if cid not in route.order or cid in seen:
            return None
        seen.add(cid)
        current_break, current_stop = before.breaks.get(cid), before.stops.get(cid)
        from_s = None if current_break is None else current_break["duration_s"]
        to_s = None if to_min is None else to_min * 60
        if kind == "add_refuel":
            if (route.kind[cid] != "fuel_station" or not 0 < route.position[cid] < route.n
                    or current_stop is not None or current_break is not None
                    or not _has_hours(stations, route.station_ref[cid])):
                return None
            after.stops[cid] = {"checkpoint_id": cid, "origin": "replan"}
            after.breaks[cid] = {"after_checkpoint_id": cid, "duration_s": refuel_duration_min * 60,
                                 "purpose": "refuel", "origin": "replan"}
        elif kind == "remove_refuel":
            if current_stop is None or current_stop["origin"] not in CHANGEABLE_REFUEL_ORIGINS:
                return None
            if current_break is None or current_break["purpose"] != "refuel":
                raise ValueError("a refuel stop has no refuel break (V-16)")
            del after.stops[cid]
            del after.breaks[cid]
        elif kind == "add_break":
            if not route.restable(cid) or current_break is not None:
                return None
            after.breaks[cid] = {"after_checkpoint_id": cid, "duration_s": to_s, "purpose": "rest",
                                 "origin": "replan"}
        elif kind == "remove_break":
            if not _changeable_rest(current_break):
                return None
            del after.breaks[cid]
        else:  # change_break_duration
            if not _changeable_rest(current_break):
                return None
            after.breaks[cid] = dict(current_break, duration_s=to_s)
        records.append({"kind": kind, "checkpoint_id": cid, "from_duration_s": from_s,
                        "to_duration_s": to_s})
    return after, records


def _rider_parts_kept(before: _Arrangement, after: _Arrangement) -> bool:
    """S51, S84 (H-4): every rider break and rider refuel stop is still there, unchanged."""
    for cid, entry in before.breaks.items():
        if entry["origin"] in _RIDER_ORIGINS and after.breaks.get(cid) != entry:
            return False
    for cid, entry in before.stops.items():
        if entry["origin"] in _RIDER_ORIGINS and after.stops.get(cid) != entry:
            return False
    return True


def _change_summary(route: _Route, records: list[dict]) -> str:
    """RP-6: TX-CHG pieces in `changes` order, joined with TX_CHG_SEPARATOR; `{name}` is TX-CPLABEL."""
    pieces = []
    for record in records:
        from_s, to_s = record["from_duration_s"], record["to_duration_s"]
        pieces.append(texts.TX_CHG[record["kind"]].format(
            name=route.labels[record["checkpoint_id"]],
            from_min=None if from_s is None else fmt_minutes(from_s),
            to_min=None if to_s is None else fmt_minutes(to_s)))
    return texts.TX_CHG_SEPARATOR.join(pieces)


# ================================================================ the result

class ReplanResult:
    """The rounds of one plan (RP-1, RP-6). Only `plan_rounds` makes one.

    `rounds` are the `RoundEvaluation`s in round order; `stop_reason` is the last round's stop
    reason (None after an evaluation failure, CL-CON-1); `round_records()` gives new ReplanRound
    dicts; `breaks()` and `refuel_stops()` give new copies of the arrangement of the last evaluated
    round (S12); `replan_calls` is the number of REPLAN calls. The `repr` shows counts and the stop
    reason only."""

    __slots__ = ("rounds", "stop_reason", "replan_calls", "_records", "_breaks", "_stops")

    def __init__(self, key, *, rounds, records, stop_reason, replan_calls, breaks, stops) -> None:
        if key is not _KEY:
            raise TypeError("a ReplanResult is made only by plan_rounds")
        object.__setattr__(self, "rounds", tuple(rounds))
        object.__setattr__(self, "stop_reason", stop_reason)
        object.__setattr__(self, "replan_calls", replan_calls)
        object.__setattr__(self, "_records", copy.deepcopy(list(records)))
        object.__setattr__(self, "_breaks", copy.deepcopy(list(breaks)))
        object.__setattr__(self, "_stops", copy.deepcopy(list(stops)))

    def __setattr__(self, name, value) -> None:
        raise AttributeError("ReplanResult is read-only")

    @property
    def last(self) -> RoundEvaluation:
        return self.rounds[-1]

    @property
    def found(self) -> bool:
        return self.stop_reason == _FOUND

    @property
    def evaluation_failed(self) -> bool:
        return self.last.failure is not None

    def round_records(self) -> list[dict]:
        return copy.deepcopy(self._records)

    def candidates(self) -> list[dict]:
        """The candidates of every round, in round order (SPEC-001 4.5; V-13)."""
        return [c for evaluation in self.rounds for c in evaluation.candidates]

    def breaks(self) -> list[dict]:
        return copy.deepcopy(self._breaks)

    def refuel_stops(self) -> list[dict]:
        return copy.deepcopy(self._stops)

    def __repr__(self) -> str:
        return (f"ReplanResult(n_rounds={len(self.rounds)!r}, stop_reason={self.stop_reason!r}, "
                f"replan_calls={self.replan_calls!r})")


# ================================================================ RP-1: the loop

def _list_of_dicts(value, name: str) -> list[dict]:
    if type(value) not in (list, tuple) or not all(type(item) is dict for item in value):
        raise TypeError(f"{name} must be a list of dicts (SPEC-001 4.1)")
    return [copy.deepcopy(item) for item in value]


def _check_whole_minutes(breaks: list[dict]) -> None:
    """CL-PLN-18 (R-36-1): every break of SPEC-PLN lasts a positive whole number of minutes
    (`duration_s` an int that is a positive multiple of 60). Anything else is a program error,
    refused before any round is evaluated; nothing is rounded or changed."""
    for entry in breaks:
        duration = entry.get("duration_s")
        if type(duration) is not int or duration <= 0 or duration % 60:
            raise ValueError("every break must last a whole number of minutes (CL-PLN-18)")


@_no_chain
def plan_rounds(prepared: PreparedRoute, *, planner, rule3, earliest_departure, latest_arrival,
                plan_date, breaks: Sequence[dict], refuel_stops: Sequence[dict],
                profile: RiderProfile, start_fuel_pct, dusk, stations: StationInputs, road_events,
                computed_at) -> ReplanResult:
    """RP-1 to RP-7 for one plan: round 0 with `breaks` and `refuel_stops` (the AR-1 arrangement),
    then at most two replanning rounds.

    `planner` is the injected `PlannerSteps` (only its `replan` step is used here). The other
    arguments are the ones of `planner.evaluate.evaluate_round`, which checks them before any
    candidate is evaluated and raises TypeError or ValueError (fixed message) when they are missing
    or malformed (TL-4: `rule3` has no default). Returns a `ReplanResult`."""
    if type(prepared) is not PreparedRoute:
        raise TypeError("plan_rounds takes a PreparedRoute")
    replan = getattr(planner, "replan", None)
    if not callable(replan):
        raise TypeError("planner must be a PlannerSteps with a replan step")
    if type(profile) is not RiderProfile:
        raise TypeError("plan_rounds takes a RiderProfile")
    if type(stations) is not StationInputs:
        raise TypeError("plan_rounds takes a StationInputs")
    current_breaks = _list_of_dicts(breaks, "breaks")
    current_stops = _list_of_dicts(refuel_stops, "refuel_stops")
    _check_whole_minutes(current_breaks)  # before any round is evaluated (R-36-1)
    common = {"rule3": rule3, "earliest_departure": earliest_departure,
              "latest_arrival": latest_arrival, "plan_date": plan_date, "profile": profile,
              "start_fuel_pct": start_fuel_pct, "dusk": dusk, "stations": stations,
              "road_events": road_events, "computed_at": computed_at}

    route: _Route | None = None
    rounds: list[RoundEvaluation] = []
    records: list[dict] = []
    changes: list[dict] = []
    summary: str | None = None
    calls = 0
    round_index = 0
    while True:
        evaluation = evaluate_round(prepared, round_index=round_index,
                                    breaks=copy.deepcopy(current_breaks),
                                    refuel_stops=copy.deepcopy(current_stops), **common)
        rounds.append(evaluation)
        records.append(evaluation.round_record(changes=changes, change_summary=summary))
        if evaluation.failure is not None:  # R-35-PLN4-1: never judged found; no stop reason
            stop = None
            break
        if recommend(evaluation.candidates) is not None:  # R-30-PLN4-1
            stop = _FOUND
            break
        if round_index >= MAX_REPLANS:  # D12: no third REPLAN
            stop = _MAX_REPLANS
            break
        if route is None:
            route = _Route(prepared)
        before = _Arrangement.of(current_breaks, current_stops)
        request = _replan_input(route, evaluation, before, prepared.trip_type,
                                profile.refuel_duration_min)
        calls += 1
        proposal = _proposal(_ask(replan, request))
        if proposal is None:
            stop = _NO_VALID_CHANGE
            break
        applied = _apply(route, stations, before, proposal, profile.refuel_duration_min)
        if applied is None:
            stop = _NO_VALID_CHANGE
            break
        after, changes = applied
        if after.signature() == before.signature():  # RP-5
            stop = _NOT_DIFFERENT
            break
        if not _rider_parts_kept(before, after):
            raise ValueError("a change would move a rider break or refuel stop (S51, S84)")
        summary = _change_summary(route, changes)
        current_breaks = route.in_travel_order(after.breaks)
        current_stops = route.in_travel_order(after.stops)
        round_index += 1
    if stop is not None:
        records[-1]["stop_reason"] = stop
    return ReplanResult(_KEY, rounds=rounds, records=records, stop_reason=stop,
                        replan_calls=calls, breaks=current_breaks, stops=current_stops)
