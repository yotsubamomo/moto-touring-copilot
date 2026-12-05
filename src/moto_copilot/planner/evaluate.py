"""Preparing the adopted route and evaluating the candidate departures (SPEC-PLN v1 EV-1 to EV-9,
DD-PLN-5; CL-PLN-2; PLN-3).

Preparation, `prepare_route` (once per plan, after the resolver adopted the route):

- EV-1: the route catalog is built with `routes.build_catalog` from the `AdoptedRoute` of the
  `ResolvedRoute` of this plan and nothing else (C-27-3: no catalog from outside is accepted), with
  the pace table's `category_scheme`, a fresh list of fresh station dicts (C-25-1), the station
  snapshot version, the resolver's waypoints and the route name (RT-1 for `routing`, None for
  `target_gpx`). Any failure there gives `PreparationFailed` with the U-17 text (CL-PLN-2): there is
  no route catalog, so no PlanResult can be built. The catalog is built only through
  `build_catalog`; `segment_route` is never called here (DD-PLN-5).
- EV-2: right after it is built, the catalog's `route`, `route_segments` and `checkpoints` are kept
  as normalised JSON bytes (sorted keys, no spaces, UTF-8). Every later use gets new dicts and a new
  `RouteCatalog` made from those bytes, so changing the objects `build_catalog` returned changes
  nothing here (C-27-5). The pace table header and categories are deep-copied at the same time.
- EV-4: `routes.compute_ridden_share` with the pace table's `trip_ids` and the tracks of
  `PaceInputs`. A failure is an evaluation failure (TX-STEP 「配速資料涵蓋比例的計算」); the prepared
  route then carries that failure and every round evaluated on it fails at once with no candidate.

Evaluation, `evaluate_round` (once per round):

- EV-5: the departures are `earliest_departure + 15 k` minutes, k = 0, 1, ..., while they are
  before `latest_arrival`. Every one is evaluated; nothing is batched or cut off (D9).
- EV-3: before every `pace.compute_eta`, `routes.check_category_scheme` runs on a new
  `RouteCatalog` made from the EV-2 bytes and the pace table header, and the same records go to
  `compute_eta`. A rejected guard (RI-1, RI-3) is an evaluation failure: no ETA is computed with
  that catalog and no candidate is made. `guarded_eta` is the same guard and ETA for other callers
  (the break-free ETA of AR-2); no other path to `compute_eta` exists in this package.
- EV-6, EV-7, EV-9: per candidate, `plan_id` is `P{round}-{YYYYMMDD}-{HHMM}` of the departure
  (`+08:00`), made from the departure `datetime`; the ETA (its `breaks` are the arrangement
  projected to `{after_checkpoint_id, duration_s}`) is checked with `contracts.validate_eta_output`;
  the end times are the `eta_typ` and `eta_safe` of the ETA's last segment, so a round trip is
  judged on its return to the start (D16); rule 1 (`validator.judge_rule1`), the fuel computation
  (`sources.compute_fuel_plan`) and rule 2 (`validator.judge_rule2`, given that very computation and
  the TX-CPLABEL label of every checkpoint of the route), rule 3 (the injected `Rule3Input`; its
  result must pass `plan.validate_rule_result` with `rule_id` 3), rule 4 (`validator.judge_rule4`),
  and the plan status (`validator.plan_status`). With an ETA of `status = unknown`, the reason text
  names each category of the route without pace data and how many segments it lacks (EV-7). A tool
  that reports UNKNOWN is a normal result, not a failure.
- `weather` (SPEC-WX WX-3): empty when the `Rule3Input` has no `weather`. Otherwise it is
  `rule3.weather` called with the very `Rule3Context` given to `rule3.evaluate`, and it is used only
  after a cross-check: it must pass `plan.validate_weather_segments` for the route's segment count
  (one WeatherSegment per segment, `seg_index` 0 to n - 1; V-17 to V-20); `validator.judge_rule3`,
  given its `pop_class` values with the route's `cum_length_m`, the trip type and (round trip) the
  turnaround's `after_seg_count` as the outbound count, must give each segment's `in_rule3_range`
  and rule 3's RuleResult `result`; and each segment's `arrival_typ` and `arrival_safe` must equal
  the `eta_typ` and `eta_safe` of that segment's ETA row. Any difference raises ValueError inside
  the candidate, so that candidate is not output and the round is an EV-8 failure (the same
  handling as a rule 3 result that does not pass `validate_rule_result`).
- EV-8: an exception in any step of any candidate stops the round. The round keeps the candidates
  evaluated in full before it, `failure` is TX-EVAL-FAIL with the TX-STEP of that step and that
  candidate's departure time, and the result is an evaluation failure (D10). Nothing of the
  exception is kept: not the object, its message, its `repr` or its chain (DD-PLN-5). After a
  failure no candidate is recommended (`recommended` is None) and nothing here states a latest
  feasible departure (S3).
- The recommended candidate is chosen with `validator.recommend` only (R-30-PLN3-1); candidates are
  never sorted here and `rank_key` is not used. `best_status` and the Evaluation record come from
  `validator.best_status` and `validator.evaluation_record`; the round record has `stop_reason`
  null (the replanning loop writes the last one, RP-1). `failed_round` builds the same record for
  a failure the caller finds before the first candidate (BR-1's mismatch, a `guarded_eta` failure).

Rule 3 has no default (TL-4): `evaluate_round` needs a `Rule3Input` and does not start without one.

Privacy (H-2, DD-PLN-5, C-24-2): the route catalog holds the segment end coordinates. They stay
inside the prepared route and the inputs of the tools that need them (`compute_eta`, the fuel tool,
the injected rule 3); they are never in a candidate, a round record, a `repr`, an error message or a
failure text. Errors of this module are TypeError or ValueError with a fixed message that names no
value, raised with no chained exception (DD-CON-2). In memory only: no file, no log, no environment
variable, no network (DD-PLN-4). This module does not import `moto_copilot.planner.llm`, an LLM
client or an HTTP client (DD-PLN-2).
"""
from __future__ import annotations

import copy
import functools
import json
import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta, timezone

from ..contracts.validate import validate_eta_output
from ..pace import compute_eta
from ..plan import (
    CANDIDATE_STEP_MIN,
    CATEGORY_NAMES,
    MAX_REPLANS,
    checkpoint_label,
    fmt_time,
    texts,
    validate_rule_result,
)
from ..plan.schema import BREAK_ORIGINS, BREAK_PURPOSES, REFUEL_ORIGINS
from ..plan.validate import validate_weather_segments
from ..routes import RouteCatalog, build_catalog, check_category_scheme, compute_ridden_share
from ..sources import compute_fuel_plan
from ..validator import (
    best_status,
    evaluation_record,
    judge_rule1,
    judge_rule2,
    judge_rule3,
    judge_rule4,
    plan_status,
    recommend,
)
from .breaks import RESTABLE_KINDS
from .profile import RiderProfile
from .types import (
    DuskInput,
    PaceInputs,
    ResolvedRoute,
    RoadEventsInput,
    Rule3Context,
    Rule3Input,
    StationInputs,
)

__all__ = [
    "CANDIDATE_STEP",
    "EvaluationError",
    "PreparationFailed",
    "PreparedRoute",
    "RoundEvaluation",
    "candidate_departures",
    "candidate_plan_id",
    "eta_unknown_detail",
    "evaluate_round",
    "failed_round",
    "guarded_eta",
    "prepare_route",
]

PLUS8 = timezone(timedelta(hours=8))
CANDIDATE_STEP = timedelta(minutes=CANDIDATE_STEP_MIN)
"""EV-5: the spacing of the candidate departures (SPEC-001 5.4, 15 minutes)."""

_TRIP_TYPES = ("one_way", "round_trip")
_BREAK_KEYS = frozenset(("after_checkpoint_id", "duration_s", "purpose", "origin"))
_REFUEL_KEYS = frozenset(("checkpoint_id", "origin"))
_KEY = object()  # only this module makes PreparedRoute and RoundEvaluation objects

# EV-8: the TX-STEP of each step of a candidate.
_STEP_ETA, _STEP_FUEL, _STEP_RULES = "eta", "fuel", "rules"
_STEP_TEXTS = {_STEP_ETA: texts.TX_STEP_ETA, _STEP_FUEL: texts.TX_STEP_FUEL,
               _STEP_RULES: texts.TX_STEP_RULES}


class EvaluationError(ValueError):
    """`guarded_eta` could not give an ETA for the prepared route: the guard (EV-3) rejected the
    catalog, or the ETA failed or did not pass `validate_eta_output`. The message is fixed; nothing
    of the cause is kept (DD-PLN-5)."""

    def __init__(self) -> None:
        super().__init__("no ETA could be computed with the prepared route (EV-3)")


# ================================================================ small checks

def _aware(value) -> bool:
    if type(value) is not datetime:
        return False
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 - a failing tzinfo counts as not aware
        return False
    return type(offset) is timedelta


def _sc1(moment: datetime) -> str:
    """An SC-1 time (`+08:00`) of an aware datetime, with its fraction as it is."""
    return moment.astimezone(PLUS8).isoformat()


def _freeze(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _thaw(data: bytes):
    return json.loads(data.decode("utf-8"))


def _failure(step_text: str) -> str:
    return texts.TX_EVAL_FAIL.format(step=step_text)


def _no_chain(function):
    """The public functions raise their own TypeError or ValueError (fixed messages) with no chain:
    `__cause__` and `__context__` are cleared, also when the caller calls them while it handles
    another exception (the same object is raised again inside the handler for it, where Python does
    not set `__context__` again)."""
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except (TypeError, ValueError) as error:
            error.__cause__ = None
            error.__context__ = None
            error.__suppress_context__ = False
            raise error
    return wrapper


# ================================================================ PreparationFailed

class PreparationFailed:
    """CL-PLN-2 (R-29-PLN3-1): the route catalog could not be built (EV-1), so no PlanResult can be
    made. `message` is the U-17 text (`plan.texts.TX_EVALUATION_FAILED`). It is the `Outcome` of
    RN-1 that PLN-6 returns; it holds nothing else."""

    __slots__ = ("message",)

    def __init__(self, message: str) -> None:
        if message != texts.TX_EVALUATION_FAILED:
            raise ValueError("PreparationFailed.message must be the U-17 text")
        object.__setattr__(self, "message", message)

    def __setattr__(self, name, value) -> None:
        raise AttributeError("PreparationFailed is read-only")

    def __eq__(self, other) -> bool:
        return type(other) is PreparationFailed and other.message == self.message

    def __hash__(self) -> int:
        return hash((PreparationFailed, self.message))

    def __repr__(self) -> str:
        return "PreparationFailed()"


# ================================================================ PreparedRoute

class PreparedRoute:
    """The route of one plan after EV-1, EV-2 and EV-4. Only `prepare_route` makes one.

    The catalog records are kept only as the EV-2 bytes; `catalog()` and `records()` give new
    objects every time. `ridden_share_pct` is the EV-4 value (an int 0 to 100, or None);
    `failure` is the EV-4 failure text, or None. The `repr` shows codes and counts only."""

    __slots__ = ("_catalog_bytes", "_pace", "station_snapshot_version", "route_id",
                 "route_source", "trip_type", "n_segments", "catalog_version",
                 "turnaround_checkpoint_id", "ridden_share_pct", "failure", "_order", "_kind",
                 "_position", "_labels")

    def __init__(self, key, **values) -> None:
        if key is not _KEY:
            raise TypeError("a PreparedRoute is made only by prepare_route")
        for name, value in values.items():
            object.__setattr__(self, name, value)

    def __setattr__(self, name, value) -> None:
        raise AttributeError("PreparedRoute is read-only")

    def records(self) -> tuple[dict, list[dict], list[dict]]:
        """New `route`, `route_segments` and `checkpoints` (contract 2) from the EV-2 bytes."""
        data = _thaw(self._catalog_bytes)
        return data["route"], data["route_segments"], data["checkpoints"]

    def catalog(self) -> RouteCatalog:
        """A new `RouteCatalog` from the EV-2 bytes."""
        route, segments, checkpoints = self.records()
        return RouteCatalog(route=route, route_segments=tuple(segments),
                            checkpoints=tuple(checkpoints),
                            station_snapshot_version=self.station_snapshot_version)

    def pace(self) -> tuple[dict, list[dict]]:
        """New copies of the pace table header and categories kept at preparation."""
        data = copy.deepcopy(self._pace)
        return data["header"], data["categories"]

    def checkpoint_labels(self) -> dict[str, str]:
        """TX-CPLABEL of every checkpoint of the route (C-2 of #31)."""
        return dict(self._labels)

    def __repr__(self) -> str:
        return (f"PreparedRoute(route_id={self.route_id!r}, route_source={self.route_source!r}, "
                f"trip_type={self.trip_type!r}, n_segments={self.n_segments!r}, "
                f"n_checkpoints={len(self._order)}, has_failure={self.failure is not None})")


def _catalog_values(route: dict, checkpoints: list[dict]) -> dict:
    """The fields of the frozen catalog read again here, checked for the types this module uses."""
    route_id, source = route.get("route_id"), route.get("route_source")
    trip_type, n = route.get("trip_type"), route.get("n_segments")
    if type(route_id) is not str or type(source) is not str or trip_type not in _TRIP_TYPES:
        raise ValueError("the route record does not have the fields of contract 2")
    if type(n) is not int or n < 1:
        raise ValueError("the route record does not have the fields of contract 2")
    order, kind, position, labels, turnarounds = {}, {}, {}, {}, []
    for i, cp in enumerate(checkpoints):
        cid = cp["checkpoint_id"]
        order[cid], kind[cid], position[cid] = i, cp["kind"], cp["after_seg_count"]
        labels[cid] = checkpoint_label(cp["name"], cp["kind"], cid)
        if cp["kind"] == "turnaround":
            turnarounds.append(cid)
    if len(turnarounds) != (1 if trip_type == "round_trip" else 0):
        raise ValueError("the route catalog does not have the turnaround of its trip type")
    return {"route_id": route_id, "route_source": source, "trip_type": trip_type, "n_segments": n,
            "catalog_version": route.get("catalog_version"),
            "turnaround_checkpoint_id": turnarounds[0] if turnarounds else None,
            "_order": order, "_kind": kind, "_position": position, "_labels": labels}


def _build(resolved: ResolvedRoute, pace: PaceInputs, stations: StationInputs, name):
    """EV-1 and EV-2. Returns the frozen bytes and the read values, or None on any failure."""
    failed = False
    try:
        header = copy.deepcopy(pace.header)
        categories = [copy.deepcopy(c) for c in pace.categories]
        waypoints = None if resolved.waypoints is None else copy.deepcopy(dict(resolved.waypoints))
        catalog = build_catalog(resolved.route, header["category_scheme"],
                                stations=stations.fresh_stations(),
                                station_snapshot_version=stations.station_snapshot_version,
                                waypoints=waypoints, name=name)
        frozen = _freeze({"route": catalog.route, "route_segments": list(catalog.route_segments),
                          "checkpoints": list(catalog.checkpoints)})  # EV-2, right after building
        version = catalog.station_snapshot_version
        thawed = _thaw(frozen)
        values = _catalog_values(thawed["route"], thawed["checkpoints"])
        pace_copy = {"header": header, "categories": categories}
    except Exception:  # noqa: BLE001 - DD-PLN-5: any failure is the fixed outcome, nothing kept
        failed = True
    if failed:
        return None
    return frozen, version, values, pace_copy


@_no_chain
def prepare_route(resolved: ResolvedRoute, *, pace: PaceInputs, stations: StationInputs,
                  name: str | None) -> PreparedRoute | PreparationFailed:
    """EV-1, EV-2, EV-4 for the route the resolver adopted in this plan.

    `resolved` is the `ResolvedRoute` of this plan; `pace` the pace table and the tracks of its
    trips; `stations` the TL-2 station input; `name` the RT-1 name of a `routing` route, or None
    for a `target_gpx` route (`build_catalog` names it). A catalog that cannot be built gives
    `PreparationFailed` (CL-PLN-2). An EV-4 failure gives a `PreparedRoute` whose `failure` is set;
    every round evaluated on it is an evaluation failure with no candidate. Arguments of the wrong
    type raise TypeError (fixed message)."""
    if type(resolved) is not ResolvedRoute:
        raise TypeError("prepare_route takes the ResolvedRoute of this plan")
    if type(pace) is not PaceInputs:
        raise TypeError("prepare_route takes a PaceInputs")
    if type(stations) is not StationInputs:
        raise TypeError("prepare_route takes a StationInputs")
    if name is not None and type(name) is not str:
        raise TypeError("name must be a str or None")
    built = _build(resolved, pace, stations, name)
    if built is None:
        return PreparationFailed(texts.TX_EVALUATION_FAILED)
    frozen, version, values, pace_copy = built

    share, failure = None, None
    failed = False
    try:  # EV-4
        coverage = compute_ridden_share(resolved.route, list(pace_copy["header"]["trip_ids"]),
                                        pace.tracks)
        share = coverage.ridden_share_pct
        if share is not None and (type(share) is not int or not 0 <= share <= 100):
            raise ValueError("ridden_share_pct is not an int from 0 to 100")
    except Exception:  # noqa: BLE001 - DD-PLN-5
        failed = True
    if failed:
        share, failure = None, _failure(texts.TX_STEP_COVERAGE)
    return PreparedRoute(_KEY, _catalog_bytes=frozen, _pace=pace_copy,
                         station_snapshot_version=version, ridden_share_pct=share,
                         failure=failure, **values)


# ================================================================ EV-5 and the plan_id

@_no_chain
def candidate_departures(earliest_departure: datetime, latest_arrival: datetime) -> tuple[datetime, ...]:
    """EV-5: `earliest_departure + 15 k` minutes (`+08:00`), k = 0, 1, ..., while before
    `latest_arrival`. Both must be aware datetimes with `latest_arrival` later."""
    if not (_aware(earliest_departure) and _aware(latest_arrival)):
        raise TypeError("earliest_departure and latest_arrival must be aware datetimes")
    if not latest_arrival > earliest_departure:
        raise ValueError("latest_arrival must be later than earliest_departure")
    out, k = [], 0
    while True:
        departure = (earliest_departure + k * CANDIDATE_STEP).astimezone(PLUS8)
        if not departure < latest_arrival:
            return tuple(out)
        out.append(departure)
        k += 1


@_no_chain
def candidate_plan_id(round_index: int, departure: datetime) -> str:
    """EV-6: `P{round_index}-{YYYYMMDD}-{HHMM}` of the departure in `+08:00` (R-30-PLN3-1: from the
    departure datetime itself)."""
    if type(round_index) is not int or not 0 <= round_index <= MAX_REPLANS:
        raise ValueError("round_index must be an int from 0 to 2")
    if not _aware(departure):
        raise TypeError("departure must be an aware datetime")
    return f"P{round_index}-{departure.astimezone(PLUS8).strftime('%Y%m%d-%H%M')}"


# ================================================================ EV-3: the guard and the ETA

def _eta(prepared: PreparedRoute, plan_id: str, departure: datetime, eta_breaks: list[dict],
         computed_at: datetime) -> tuple[dict, list[dict]]:
    """EV-3 then the ETA on the same new records; the ETA must pass `validate_eta_output`. Raises
    on any failure (the caller keeps nothing of it)."""
    header, categories = prepared.pace()
    catalog = prepared.catalog()
    check_category_scheme(catalog, header)
    route, segments, checkpoints = catalog.route, list(catalog.route_segments), list(catalog.checkpoints)
    eta_header, eta_rows = compute_eta(route, segments, checkpoints, header, categories,
                                       plan_id=plan_id, departure_time=departure,
                                       breaks=[dict(b) for b in eta_breaks], computed_at=computed_at)
    if validate_eta_output([eta_header], eta_rows, [route], segments, checkpoints, header, categories):
        raise ValueError("the ETA does not pass validate_eta_output")
    return eta_header, eta_rows


def _check_eta_breaks(prepared: PreparedRoute, breaks) -> list[dict]:
    if type(breaks) not in (list, tuple):
        raise TypeError("breaks must be a list of {after_checkpoint_id, duration_s}")
    out = []
    for b in breaks:
        if type(b) is not dict or set(b) != {"after_checkpoint_id", "duration_s"}:
            raise TypeError("breaks must be a list of {after_checkpoint_id, duration_s}")
        if b["after_checkpoint_id"] not in prepared._order:
            raise ValueError("a break must be on a checkpoint of the prepared route")
        if type(b["duration_s"]) not in (int, float) or not (math.isfinite(b["duration_s"])
                                                             and b["duration_s"] > 0):
            raise ValueError("a break must have a duration_s greater than 0")
        out.append(dict(b))
    return out


@_no_chain
def guarded_eta(prepared: PreparedRoute, *, plan_id: str, departure_time: datetime, breaks,
                computed_at: datetime) -> tuple[dict, list[dict]]:
    """EV-3 for callers other than `evaluate_round` (for example the break-free ETA of AR-2, with
    `breaks = []`): `check_category_scheme` on a new catalog from the EV-2 bytes, then
    `compute_eta` with the same records, then `validate_eta_output`. Returns the ETA header and
    rows. Any failure raises `EvaluationError` (fixed message, no chain); the caller reports it as
    an evaluation failure."""
    if type(prepared) is not PreparedRoute:
        raise TypeError("guarded_eta takes a PreparedRoute")
    if type(plan_id) is not str or not plan_id:
        raise TypeError("plan_id must be a non-empty str")
    if not (_aware(departure_time) and _aware(computed_at)):
        raise TypeError("departure_time and computed_at must be aware datetimes")
    eta_breaks = _check_eta_breaks(prepared, breaks)
    if prepared.failure is not None:
        raise EvaluationError()
    failed, result = False, None
    try:
        result = _eta(prepared, plan_id, departure_time, eta_breaks, computed_at)
    except Exception:  # noqa: BLE001 - DD-PLN-5
        failed = True
    if failed:
        raise EvaluationError()
    return result


# ================================================================ EV-7

@_no_chain
def eta_unknown_detail(pace_header: Mapping, pace_categories: Sequence[Mapping],
                       route_segments: Sequence[Mapping]) -> str:
    """EV-7 (SPEC-VAL 4.3): one TX-REASON part per category of the route whose speed is null, in
    C1, C2, C3 order, with k = max(1, `min_segments` - that category's `n_segments`), joined by
    「；」. A route without such a category is an error (the ETA cannot be unknown then)."""
    min_segments = pace_header["min_segments"]
    if type(min_segments) is not int or min_segments < 1:
        raise ValueError("the pace table header has no usable min_segments")
    by_category = {}
    for c in pace_categories:
        by_category[c["seg_category"]] = c
    used = {s["seg_category"] for s in route_segments}
    parts = []
    for category in CATEGORY_NAMES:  # TB-6 order: C1, C2, C3
        if category not in used:
            continue
        entry = by_category[category]
        if entry["speed_kmh"] is not None:
            continue
        n = entry["n_segments"]
        if type(n) is not int or n < 0:
            raise ValueError("a pace category has no usable n_segments")
        parts.append(texts.TX_REASON_ETA_DETAIL_PART.format(
            category_name=CATEGORY_NAMES[category], k=max(1, min_segments - n)))
    if not parts:
        raise ValueError("no category of the route lacks pace data")
    return texts.TX_REASON_ETA_DETAIL_SEPARATOR.join(parts)


# ================================================================ RoundEvaluation

class RoundEvaluation:
    """The evaluation of one round (EV-5 to EV-8). Only `evaluate_round` makes one.

    `candidates` gives deep copies of the candidates evaluated in full (SPEC-001 4.5), in departure
    order; `candidates_evaluated` is their number; `candidates_total` the number of EV-5
    departures; `failure` the EV-8 text or None. With a failure, `completed` is False and
    `recommended` is None."""

    __slots__ = ("round_index", "candidates_total", "failure", "_candidates")

    def __init__(self, key, *, round_index: int, candidates_total: int, candidates: tuple,
                 failure: str | None) -> None:
        if key is not _KEY:
            raise TypeError("a RoundEvaluation is made only by evaluate_round")
        object.__setattr__(self, "round_index", round_index)
        object.__setattr__(self, "candidates_total", candidates_total)
        object.__setattr__(self, "failure", failure)
        object.__setattr__(self, "_candidates", tuple(copy.deepcopy(c) for c in candidates))

    def __setattr__(self, name, value) -> None:
        raise AttributeError("RoundEvaluation is read-only")

    @property
    def candidates(self) -> list[dict]:
        return [copy.deepcopy(c) for c in self._candidates]

    @property
    def candidates_evaluated(self) -> int:
        return len(self._candidates)

    @property
    def completed(self) -> bool:
        return self.failure is None

    @property
    def best_status(self) -> str:
        """VAL ST-5 over the candidates of this round (NO_CANDIDATES when there is none)."""
        return best_status(self.candidates)

    @property
    def recommended(self) -> dict | None:
        """VAL ST-2 `recommend` over this round's candidates, only when the round is complete;
        None after a failure (no latest-departure claim, S3)."""
        if self.failure is not None:
            return None
        return recommend(self.candidates)

    def evaluation(self) -> dict:
        """The Evaluation record (SPEC-001 4.4) of this round, by VAL ST-6."""
        return evaluation_record(self.candidates_total, self.candidates_evaluated, self.failure)

    def round_record(self, *, changes: Sequence[Mapping] = (), change_summary: str | None = None) -> dict:
        """The ReplanRound (SPEC-001 4.9) of this round with `stop_reason` null (R-29-PLN3-1). Round 0
        has no changes and no summary; a later round has both (V-13). `changes` are the
        ArrangementChange dicts of PLN-4, copied as they are."""
        if type(changes) not in (list, tuple) or not all(type(c) is dict for c in changes):
            raise TypeError("changes must be a list of ArrangementChange dicts")
        if self.round_index == 0:
            if changes or change_summary is not None:
                raise ValueError("round 0 has no changes and no change_summary")
        elif not changes or type(change_summary) is not str or not change_summary:
            raise ValueError("a replanning round has changes and a change_summary")
        return {"round_index": self.round_index, "changes": copy.deepcopy(list(changes)),
                "change_summary": change_summary, "candidates_evaluated": self.candidates_evaluated,
                "best_status": self.best_status, "stop_reason": None}

    def __repr__(self) -> str:
        return (f"RoundEvaluation(round_index={self.round_index!r}, "
                f"candidates_total={self.candidates_total!r}, "
                f"candidates_evaluated={self.candidates_evaluated!r}, completed={self.completed!r})")


# ================================================================ the arrangement

def _arrangement(prepared: PreparedRoute, breaks, refuel_stops) -> tuple[list[dict], list[str]]:
    """The BreakArrangement dicts projected to contract 4 (travel order) and the refuel checkpoint
    IDs (travel order). Checked: every break is after a breakable checkpoint of the route (not at
    position 0 or n), at most one per checkpoint; every refuel stop is a `fuel_station` of the route
    with exactly one `refuel` break, and every `refuel` break has its refuel stop (V-16)."""
    if type(breaks) not in (list, tuple):
        raise TypeError("breaks must be a list of BreakArrangement dicts")
    if type(refuel_stops) not in (list, tuple):
        raise TypeError("refuel_stops must be a list of RefuelStop dicts")
    by_checkpoint: dict[str, dict] = {}
    for b in breaks:
        if type(b) is not dict or set(b) != _BREAK_KEYS:
            raise TypeError("breaks must be a list of BreakArrangement dicts")
        cid, duration = b["after_checkpoint_id"], b["duration_s"]
        if type(cid) is not str or cid not in prepared._order or cid in by_checkpoint:
            raise ValueError("each break must be on its own checkpoint of the prepared route")
        if (prepared._kind[cid] not in RESTABLE_KINDS
                or not 0 < prepared._position[cid] < prepared.n_segments):
            raise ValueError("a break must be after a breakable checkpoint, not at the start or end")
        if type(duration) is not int or duration <= 0:
            raise ValueError("a break must have an int duration_s greater than 0")
        if b["purpose"] not in BREAK_PURPOSES or b["origin"] not in BREAK_ORIGINS:
            raise ValueError("a break has a purpose or origin outside SPEC-001 4.1")
        by_checkpoint[cid] = b
    refuel = set()
    for stop in refuel_stops:
        if type(stop) is not dict or set(stop) != _REFUEL_KEYS:
            raise TypeError("refuel_stops must be a list of RefuelStop dicts")
        cid = stop["checkpoint_id"]
        if type(cid) is not str or prepared._kind.get(cid) != "fuel_station" or cid in refuel:
            raise ValueError("each refuel stop must be its own fuel_station of the prepared route")
        if stop["origin"] not in REFUEL_ORIGINS:
            raise ValueError("a refuel stop has an origin outside SPEC-001 4.1")
        refuel.add(cid)
    refuel_breaks = {cid for cid, b in by_checkpoint.items() if b["purpose"] == "refuel"}
    if refuel_breaks != refuel:
        raise ValueError("each refuel stop needs exactly one refuel break and the reverse (V-16)")
    ordered = [cid for cid in prepared._order if cid in by_checkpoint]
    eta_breaks = [{"after_checkpoint_id": cid, "duration_s": by_checkpoint[cid]["duration_s"]}
                  for cid in ordered]
    refuel_ids = [cid for cid in prepared._order if cid in refuel]
    return eta_breaks, refuel_ids


# ================================================================ EV-6: one candidate

def _end_times(eta_header: dict, eta_rows: list[dict], n_segments: int):
    """The `eta_typ` and `eta_safe` of the last segment (null for an unknown ETA)."""
    last = [row for row in eta_rows if row["seg_index"] == n_segments - 1]
    if len(last) != 1:
        raise ValueError("the ETA must have exactly one row for the last segment")
    typ, safe = last[0]["eta_typ"], last[0]["eta_safe"]
    if eta_header["status"] == "unknown":
        if typ is not None or safe is not None:
            raise ValueError("an unknown ETA has no end time")
        return None, None
    if type(typ) is not str or type(safe) is not str:
        raise ValueError("an ok ETA has both end times")
    return typ, safe


def _rule3(rule3: Rule3Input, prepared: PreparedRoute, eta_header: dict, eta_rows: list[dict],
           plan_date: date, eta_unknown_detail: str | None) -> tuple[dict, list[dict]]:
    """Rule 3's RuleResult and the candidate's `weather` (empty without `rule3.weather`), both from
    the same `Rule3Context`. `eta_unknown_detail` is the EV-7 text already computed for rules 1 and 2
    (None for an ok ETA), passed on unchanged (SPEC-WX CL-WX-14 K-2)."""
    route, segments, checkpoints = prepared.records()
    context = Rule3Context(route=route, route_segments=segments, checkpoints=checkpoints,
                           eta_header=eta_header, eta_segments=eta_rows,
                           trip_type=prepared.trip_type, plan_date=plan_date,
                           eta_unknown_detail=eta_unknown_detail)
    result = rule3.evaluate(context)
    if type(result) is not dict or validate_rule_result(result) or result.get("rule_id") != 3:
        raise ValueError("the rule 3 input did not give a rule 3 RuleResult")
    result = copy.deepcopy(result)
    if rule3.weather is None:
        return result, []
    weather = rule3.weather(context)
    return result, _checked_weather(weather, result, prepared, eta_rows)


def _checked_weather(weather, rule3_result: dict, prepared: PreparedRoute,
                     eta_rows: list[dict]) -> list[dict]:
    """SPEC-WX WX-3 (6): the cross-check of the weather against the route, rule 3's result and the
    ETA. Returns a deep copy; any difference raises ValueError (fixed message, no value)."""
    if type(weather) is not list or not all(type(seg) is dict for seg in weather):
        raise ValueError("the rule 3 input did not give a list of WeatherSegment dicts")
    weather = copy.deepcopy(weather)
    if validate_weather_segments(weather, prepared.n_segments):
        raise ValueError("the weather does not pass plan.validate_weather_segments")
    _, segments, _ = prepared.records()  # new records: nothing the rule 3 input saw or changed
    outbound = None
    if prepared.trip_type == "round_trip":
        outbound = prepared._position[prepared.turnaround_checkpoint_id]
    outcome = judge_rule3([s["cum_length_m"] for s in segments], prepared.trip_type,
                          [seg["pop_class"] for seg in weather], outbound)
    if [seg["in_rule3_range"] for seg in weather] != list(outcome.in_range):
        raise ValueError("the weather's in_rule3_range is not rule 3's range")
    if rule3_result["result"] != outcome.result:
        raise ValueError("rule 3's result is not the one its weather gives")
    rows = {}
    for row in eta_rows:
        rows[row["seg_index"]] = row
    for seg in weather:
        row = rows.get(seg["seg_index"])
        if row is None or seg["arrival_typ"] != row["eta_typ"] or seg["arrival_safe"] != row["eta_safe"]:
            raise ValueError("the weather's arrival times are not the ETA's")
    return weather


class _Inputs:
    """The checked inputs of one round, shared by its candidates."""

    __slots__ = ("prepared", "round_index", "eta_breaks", "refuel_ids", "has_planned_station",
                 "profile", "start_fuel_pct", "dusk", "stations", "road_events", "rule3",
                 "latest_arrival", "plan_date", "computed_at")

    def __init__(self, **values) -> None:
        for name, value in values.items():
            setattr(self, name, value)


def _candidate(inp: _Inputs, departure: datetime, state: list) -> dict:
    """EV-6 for one departure. `state[0]` is set to the step being run, for EV-8."""
    prepared = inp.prepared
    plan_id = candidate_plan_id(inp.round_index, departure)

    state[0] = _STEP_ETA
    eta_header, eta_rows = _eta(prepared, plan_id, departure, inp.eta_breaks, inp.computed_at)

    state[0] = _STEP_FUEL
    _, segments, checkpoints = prepared.records()
    station_evidence = "EV-STATION" if inp.stations.evidence is not None else None
    computation = compute_fuel_plan(
        route_segments=segments, checkpoints=checkpoints, eta_header=eta_header, eta_rows=eta_rows,
        refuel_checkpoint_ids=list(inp.refuel_ids), tank_capacity_l=inp.profile.tank_capacity_l,
        consumption_l_per_100km=inp.profile.consumption_l_per_100km,
        reserve_pct=inp.profile.reserve_pct, start_fuel_pct=inp.start_fuel_pct,
        station_hours=inp.stations.hours, profile_evidence_id="EV-PROFILE",
        station_evidence_id=station_evidence)

    state[0] = _STEP_RULES
    eta_typ_end, eta_safe_end = _end_times(eta_header, eta_rows, prepared.n_segments)
    unknown = eta_header["status"] == "unknown"
    detail = None
    if unknown:
        header, categories = prepared.pace()
        detail = eta_unknown_detail(header, categories, segments)
    rule1_evidence = ["EV-ETA"] + (["EV-DUSK"] if inp.dusk.evidence is not None else [])
    rule1 = judge_rule1(
        eta_status=eta_header["status"],
        eta_safe_end=None if eta_safe_end is None else datetime.fromisoformat(eta_safe_end),
        latest_arrival=inp.latest_arrival, civil_dusk=inp.dusk.civil_dusk,
        dusk_unknown_class=inp.dusk.unknown_class, trip_type=prepared.trip_type,
        eta_unknown_detail=detail, evidence_ids=rule1_evidence)
    rule2_evidence = ["EV-ETA", "EV-PROFILE"] + (
        ["EV-STATION"] if inp.has_planned_station and inp.stations.evidence is not None else [])
    rule2 = judge_rule2(computation, eta_unknown_detail=detail if computation.eta_unknown else None,
                        checkpoint_labels=prepared.checkpoint_labels(), evidence_ids=rule2_evidence)
    rule3, weather = _rule3(inp.rule3, prepared, eta_header, eta_rows, inp.plan_date, detail)
    rule4 = judge_rule4(source_available=inp.road_events.source_available,
                        n_events=len(inp.road_events.events), plan_date=inp.plan_date,
                        evidence_ids=["EV-ROAD"] if inp.road_events.source_available else [])
    rule_results = [rule1.rule_result, rule2, rule3, rule4]
    return {
        "plan_id": plan_id,
        "round_index": inp.round_index,
        "departure_time": _sc1(departure),
        "eta_typ_end": eta_typ_end,
        "eta_safe_end": eta_safe_end,
        "time_limit": _sc1(rule1.time_limit),
        "time_margin_s": rule1.time_margin_s,
        "plan_status": plan_status(rule_results),
        "rule_results": rule_results,
        "fuel_plan": computation.plan,
        "weather": weather,
    }


# ================================================================ EV-5 to EV-8: one round

def _number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


@_no_chain
def evaluate_round(prepared: PreparedRoute, *, rule3: Rule3Input, round_index: int,
                   earliest_departure: datetime, latest_arrival: datetime, plan_date: date,
                   breaks: Sequence[Mapping], refuel_stops: Sequence[Mapping], profile: RiderProfile,
                   start_fuel_pct: float, dusk: DuskInput, stations: StationInputs,
                   road_events: RoadEventsInput, computed_at: datetime) -> RoundEvaluation:
    """EV-5 to EV-8 for one round of the plan.

    `rule3` is required and has no default (TL-4): without a `Rule3Input` the evaluation does not
    start. `breaks` and `refuel_stops` are this round's arrangement (BreakArrangement and RefuelStop
    dicts of SPEC-001 4.1); `profile` the Rider Profile; `start_fuel_pct` the form's starting fuel
    (0 to 100, required); `dusk`, `stations`, `road_events` the TL-1 to TL-3 inputs; `computed_at`
    the time of this plan. Arguments that are missing or malformed raise TypeError or ValueError
    (fixed message) before any candidate is evaluated. Failures while evaluating are EV-8 evaluation
    failures in the returned `RoundEvaluation`; nothing of the exception is kept."""
    if type(rule3) is not Rule3Input:  # TL-4: checked first, before anything else is read
        raise TypeError("evaluate_round needs the Rule3Input of rule 3 (TL-4)")
    if type(prepared) is not PreparedRoute:
        raise TypeError("evaluate_round takes a PreparedRoute")
    if type(round_index) is not int or not 0 <= round_index <= MAX_REPLANS:
        raise ValueError("round_index must be an int from 0 to 2")
    departures = candidate_departures(earliest_departure, latest_arrival)
    if type(plan_date) is not date:
        raise TypeError("plan_date must be a datetime.date")
    if type(profile) is not RiderProfile:
        raise TypeError("evaluate_round takes a RiderProfile")
    if not _number(start_fuel_pct) or not 0 <= start_fuel_pct <= 100:
        raise ValueError("start_fuel_pct is required and must be 0 to 100")
    for value, kind in ((dusk, DuskInput), (stations, StationInputs), (road_events, RoadEventsInput)):
        if type(value) is not kind:
            raise TypeError(f"evaluate_round takes a {kind.__name__}")
    if not _aware(computed_at):
        raise TypeError("computed_at must be an aware datetime")
    eta_breaks, refuel_ids = _arrangement(prepared, breaks, refuel_stops)

    total = len(departures)
    if prepared.failure is not None:  # EV-4 failed at preparation: no candidate is evaluated
        return RoundEvaluation(_KEY, round_index=round_index, candidates_total=total,
                               candidates=(), failure=prepared.failure)
    inputs = _Inputs(prepared=prepared, round_index=round_index, eta_breaks=eta_breaks,
                     refuel_ids=refuel_ids, has_planned_station=bool(refuel_ids), profile=profile,
                     start_fuel_pct=start_fuel_pct, dusk=dusk, stations=stations,
                     road_events=road_events, rule3=rule3, latest_arrival=latest_arrival,
                     plan_date=plan_date, computed_at=computed_at)
    candidates: list[dict] = []
    failure = None
    for departure in departures:
        state = [_STEP_ETA]
        failed, candidate = False, None
        try:
            candidate = _candidate(inputs, departure, state)
        except Exception:  # noqa: BLE001 - EV-8 and DD-PLN-5: the exception is not kept
            failed = True
        if failed:
            failure = _failure(_STEP_TEXTS[state[0]].format(time=fmt_time(departure)))
            break
        candidates.append(candidate)
    return RoundEvaluation(_KEY, round_index=round_index, candidates_total=total,
                           candidates=tuple(candidates), failure=failure)


@_no_chain
def failed_round(prepared: PreparedRoute, *, round_index: int, earliest_departure: datetime,
                 latest_arrival: datetime, step_text: str) -> RoundEvaluation:
    """An evaluation failure found by the caller before any candidate of the round was evaluated
    (CL-PLN-2: round 0 with no candidate), for example BR-1's mismatch (TX-STEP 「路線目錄的準備」)
    or a `guarded_eta` failure. `step_text` must be a TX-STEP text: 「路線目錄的準備」,
    「配速資料涵蓋比例的計算」, or one of the three candidate steps written with the DF-1 time of one
    of this round's EV-5 departures. Which step a failure is reported as is the caller's choice; this
    function only builds the record (no candidate, `candidates_total` = the EV-5 count)."""
    if type(prepared) is not PreparedRoute:
        raise TypeError("failed_round takes a PreparedRoute")
    if type(round_index) is not int or not 0 <= round_index <= MAX_REPLANS:
        raise ValueError("round_index must be an int from 0 to 2")
    departures = candidate_departures(earliest_departure, latest_arrival)
    allowed = {texts.TX_STEP_CATALOG, texts.TX_STEP_COVERAGE}
    allowed |= {template.format(time=fmt_time(d)) for template in _STEP_TEXTS.values()
                for d in departures}
    if type(step_text) is not str or step_text not in allowed:
        raise ValueError("step_text must be a TX-STEP text of this round")
    return RoundEvaluation(_KEY, round_index=round_index, candidates_total=len(departures),
                           candidates=(), failure=_failure(step_text))
