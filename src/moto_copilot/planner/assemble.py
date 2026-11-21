"""Assembling the plan result (SPEC-PLN v1 RT-1, AS-1 to AS-8; CL-PLN-2 to CL-PLN-4; SPEC-001 4.1,
4.3, 4.10 to 4.13, 7.7; PLN-6).

The pieces of a PlanResult, each from the structured outputs of the tools and of the earlier steps:

- RT-1 `route_name`: the display names of the origin, each via and the destination joined by
  「 → 」 (public landmark names, for a `routing` route; a `target_gpx` route is named by `routes`).
- AS-1 `plan_request`: `adopted_conditions`, with the breaks and refuel stops of the last round (S12).
- AS-2 `route_summary`: the RouteSummary, from the adopted route, its snapshot and the prepared
  route. `distance_m` is the sum of the legs (the engine's integer metres for `routing`; the GPX leg
  lengths rounded half up to an integer for `target_gpx`); `engine_time_s` the sum of the
  snapshot's legs; `road_names` the outbound then the return names; `leg_length_diff_pct` (a
  `routing` round trip) |out - back| / mean x 100 written with DF-4 and stored as a float, and the
  flag decided on the stored value (> 2). The route catalog's `total_length_m` is not used here.
- AS-3 `compose_template` with CL-PLN-4: the fixed template TX-EXPL S1, S2a or S2b, S3r or S3, S4,
  S5, every value written with a DF format from the recommended candidate and the route summary.
  S3r is used only when the stripped, de-duplicated road names are not empty and every one of them
  is usable (`validator.is_road_name_usable`); otherwise S3, and no road name is listed. S4 names a
  planned station by its stripped name when the name is not null and `validator.is_mask_eligible`,
  otherwise by `plan.texts.checkpoint_label(None, "fuel_station", checkpoint_id)` (CL-PLN-3). The
  shape of the template is decided by these two predicates only, never by trying rule 5 (CL-PLN-4
  point 5). `explain_input` gives the EXPLAIN input of LM-9 with `road_names` = the S3r list (empty
  with S3) and `refuel_names` = the S4 labels (CL-PLN-4 point 4).
- AS-4 `rule5_gate`: the mask names are the vocabulary's names and aliases, the start anchor's
  name and the route catalog's checkpoint names that `validator.is_mask_eligible` accepts
  (`mask_names`; never any text of the Planner, R-32-PLN6-1). (1) The template is checked with
  `validator.check_traceability` (`rule5_log` attempt 1, `template`); if it fails, the result is
  `output_validation_error` and nothing else is checked or asked (a failing template is a program
  error, CL-PLN-4 point 5, R-32-PLN6-3). (2) EXPLAIN is called once; a text is checked (`planner`):
  it is attached after the template with nothing in between when it passes, `rejected` and never
  shown when it does not; a `StepFailure`, an exception of the step, or anything that is not an
  `ExplainOutput` of 1 to 600 characters is `not_generated` (no log entry). (3) The whole text
  shown is checked once more (`final_output`); a FAIL is `output_validation_error`. The untraceable
  fragments are kept only in `rule5_log`; they are never shown and never sent. The Planner's text
  is never read for anything else: it cannot change a status, a rule result or a candidate.
- AS-5 `infeasibility_report`: TX-INF-SUMMARY and TX-INF-RULE, `validator.fail_counts`, the
  representative failure from `validator.representative_failure` only (R-30-PLN6-1; its `plan_id`
  only) and one TX-ALT per FAIL rule of it, never verified and never executed.
- AS-6 `evidence`: `EV-ETA`, `EV-PROFILE`, `EV-ROUTE`, then the injected evidence of the dusk, the
  stations, the road events and rule 3 as they were given (TL-5; `simulated` is kept as it is).
- AS-8 `route_error`: the 5.5 texts, word for word (S14).
- AS-7 `plan_result`: every result is checked with `plan.validate_plan_response` before it is
  returned; a violation raises `PlanResultInvalid`, which names only the V-IDs. No partial result
  is returned.

Privacy (H-2): nothing here reads a coordinate into a result. The route summary has codes, names,
distances and times only; the route catalog's records are read only for checkpoint codes, kinds and
names. Errors are TypeError or ValueError with a fixed message that names no value, and leave with
no chained exception (DD-CON-2). In memory only: no file, no log, no environment variable, no
network (DD-PLN-4). This module does not import `moto_copilot.planner.llm`, an LLM client, an HTTP
client or `moto_copilot.pace` (DD-PLN-2, R-35-PLN6-3); every ETA comes from `planner.evaluate`.
"""
from __future__ import annotations

import copy
import functools
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from ..plan import (
    DEADLINE_LABELS,
    PLAN_SCHEMA_VERSION,
    TRIP_TYPE_LABELS,
    checkpoint_label,
    fmt_date,
    fmt_km,
    fmt_minutes,
    fmt_pct1,
    fmt_time,
    texts,
    validate_plan_response,
)
from ..routing import acquired_at
from ..validator import (
    check_traceability,
    fail_counts,
    is_mask_eligible,
    is_road_name_usable,
    representative_failure,
    rule5_attempt,
    rule5_result,
)
from .evaluate import PreparedRoute
from .profile import PlaceVocabulary, RiderProfile
from .types import ExplainInput, ExplainOutput, ResolvedRoute, RuleCode

__all__ = [
    "ROUTE_NAME_SEPARATOR",
    "PlanResultInvalid",
    "Rule5Gate",
    "Template",
    "compose_template",
    "evidence",
    "explain_input",
    "infeasibility_report",
    "mask_names",
    "plan_request",
    "plan_result",
    "route_error",
    "route_name",
    "route_summary",
    "rule5_gate",
]

PLUS8 = timezone(timedelta(hours=8))
ROUTE_NAME_SEPARATOR = " → "
"""RT-1: the separator of the display names in a `routing` route's name."""

_TRIP_TYPES = ("one_way", "round_trip")
_EXPLAIN_MAX = 600
_SOURCE_ETA = "個人配速表與路線目錄"       # AS-6; SPEC-001 section 6 (the 來源 column)
_SOURCE_PROFILE = "Rider Profile"          # SPEC-001 section 6 (the 來源 column of EV-PROFILE)
_COVERAGE_PROFILE = "騎士設定檔"            # AS-6
_SOURCE_GPX = "目標路線 GPX"                # AS-6
_MAP_DATE_UNREPORTED = "未回報"             # AS-6


class PlanResultInvalid(ValueError):
    """AS-7: a result did not pass `plan.validate_plan_response`. It holds the V-IDs only (no value,
    no path); no partial result is returned."""

    def __init__(self, violation_ids: Sequence[str]) -> None:
        ids = tuple(sorted(set(violation_ids)))
        super().__init__("the plan result does not conform: " + ", ".join(ids))
        self.violation_ids = ids


def _no_chain(function):
    """A public function leaves with its own error, or any other error, with no chain: `__cause__`
    and `__context__` are cleared, also when it is called while the caller handles another
    exception (the same object is raised again, DD-CON-2)."""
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


def _aware(value) -> bool:
    if type(value) is not datetime:
        return False
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 - a failing tzinfo counts as not aware
        return False
    return type(offset) is timedelta


def _sc1(value: datetime) -> str:
    """An SC-1 time (`+08:00`) of an aware datetime, its fraction as it is."""
    if not _aware(value):
        raise TypeError("a time of the result must be an aware datetime")
    return value.astimezone(PLUS8).isoformat()


def _sc1_of_text(value) -> str:
    """An SC-1 time from an ISO 8601 text with an offset (a tool's `built_at`)."""
    if type(value) is not str:
        raise ValueError("a tool time is not an ISO 8601 text")
    return _sc1(datetime.fromisoformat(value))


# ================================================================ RT-1

@_no_chain
def route_name(route_request: Mapping) -> str:
    """RT-1: the display names of the origin, each via and the destination, joined by
    `ROUTE_NAME_SEPARATOR`. Only for a `routing` route (all three are given)."""
    if not isinstance(route_request, Mapping):
        raise TypeError("route_name takes a RouteRequest")
    origin, destination, via = (route_request.get("origin"), route_request.get("destination"),
                                route_request.get("via"))
    if not isinstance(origin, Mapping) or not isinstance(destination, Mapping) \
            or type(via) is not list:
        raise ValueError("route_name needs the origin, the via list and the destination")
    names = [origin.get("name")] + [p.get("name") if isinstance(p, Mapping) else None for p in via]
    names.append(destination.get("name"))
    if not all(type(n) is str and n for n in names):
        raise ValueError("every place of the route request needs a display name")
    return ROUTE_NAME_SEPARATOR.join(names)


# ================================================================ AS-2

def _half_up_int(value) -> int:
    if type(value) not in (int, float):
        raise ValueError("a leg length is not a number")
    return int(Decimal(str(value)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _snapshot_legs(resolved: ResolvedRoute, n_legs: int) -> list[dict]:
    legs = resolved.snapshot.get("legs") if isinstance(resolved.snapshot, dict) else None
    if type(legs) is not list or len(legs) != n_legs or not all(type(leg) is dict for leg in legs):
        raise ValueError("the snapshot does not have the legs of the adopted route")
    return legs


@_no_chain
def route_summary(resolved: ResolvedRoute, prepared: PreparedRoute) -> dict:
    """AS-2: the RouteSummary (SPEC-001 4.12) of the adopted route (see the module text)."""
    if type(resolved) is not ResolvedRoute:
        raise TypeError("route_summary takes the ResolvedRoute of this plan")
    if type(prepared) is not PreparedRoute:
        raise TypeError("route_summary takes the PreparedRoute of this plan")
    route = resolved.route
    if route.route_id != prepared.route_id or route.trip_type != prepared.trip_type \
            or route.route_source != prepared.route_source:
        raise ValueError("the prepared route is not the adopted route")
    legs = route.legs
    if len(legs) != (2 if route.trip_type == "round_trip" else 1):
        raise ValueError("the adopted route does not have the legs of its trip type")
    road_names = []
    for leg in legs:
        if not all(type(n) is str for n in leg.road_names):
            raise ValueError("a road name is not a str")
        road_names += list(leg.road_names)
    if route.route_source == "routing":
        snapshot_legs = _snapshot_legs(resolved, len(legs))
        lengths = [leg.distance_m for leg in legs]
        if not all(type(m) is int and m >= 0 for m in lengths):
            raise ValueError("a routing leg has no integer distance_m")
        times = [leg.get("engine_time_s") for leg in snapshot_legs]
        if not all(type(t) is int and t >= 0 for t in times):
            raise ValueError("a snapshot leg has no integer engine_time_s")
        if not all(leg.get("freeway_check") == "pass" for leg in snapshot_legs):
            raise ValueError("a snapshot leg did not pass the freeway check")
        distance, engine_time, freeway = sum(lengths), sum(times), "pass"
        diff = flag = None
        if route.trip_type == "round_trip":
            out_m, back_m = lengths
            mean = (out_m + back_m) / 2
            if not mean > 0:
                raise ValueError("a round trip needs legs longer than 0")
            diff = float(fmt_pct1(abs(out_m - back_m) / mean * 100))  # DF-4, stored as a float
            flag = diff > 2
        snapshot_id = route.snapshot_id
    else:
        distance = _half_up_int(sum(leg.distance_m for leg in legs))
        engine_time = freeway = diff = flag = snapshot_id = None
    return {
        "route_id": route.route_id,
        "route_source": route.route_source,
        "snapshot_id": snapshot_id,
        "trip_type": route.trip_type,
        "distance_m": distance,
        "engine_time_s": engine_time,
        "road_names": road_names,
        "freeway_check": freeway,
        "leg_length_diff_pct": diff,
        "leg_length_diff_flag": flag,
        "turnaround_checkpoint_id": prepared.turnaround_checkpoint_id,
        "ridden_share_pct": prepared.ridden_share_pct,
        "route_evidence_id": "EV-ROUTE",
    }


# ================================================================ AS-1

@_no_chain
def plan_request(*, request_id: str, route_id: str | None, route_request: Mapping, form,
                 breaks: Sequence[Mapping], rest_policy: str, refuel_stops: Sequence[Mapping],
                 conflicts: Sequence[Mapping], now: datetime) -> dict:
    """AS-1: `adopted_conditions` (SPEC-001 4.1). `form` is the checked `PlanForm`; `breaks` and
    `refuel_stops` are the arrangement of the last round (S12); `free_text` is the trip
    description that passed GD; `requested_at` is the caller's `now`."""
    return {
        "request_id": request_id,
        "route_id": route_id,
        "route_request": copy.deepcopy(dict(route_request)),
        "plan_date": fmt_date(form.plan_date),
        "earliest_departure": _sc1(form.earliest_departure),
        "latest_arrival": _sc1(form.latest_arrival),
        "start_fuel_pct": form.start_fuel_pct,
        "free_text": form.free_text,
        "breaks": [copy.deepcopy(dict(b)) for b in breaks],
        "rest_policy": rest_policy,
        "refuel_stops": [copy.deepcopy(dict(s)) for s in refuel_stops],
        "conflicts": [copy.deepcopy(dict(c)) for c in conflicts],
        "data_mode": form.data_mode,
        "requested_at": _sc1(now),
    }


# ================================================================ AS-6

def _evidence_row(evidence_id, source, source_type, *, snapshot_at=None, built_at=None,
                  version=None, coverage) -> dict:
    return {"evidence_id": evidence_id, "source": source, "source_type": source_type,
            "fetched_at": None, "snapshot_at": snapshot_at, "built_at": built_at,
            "version": version, "coverage": coverage, "simulated": False}


@_no_chain
def evidence(*, resolved: ResolvedRoute, prepared: PreparedRoute, profile: RiderProfile,
             route_name_text: str | None, injected: Sequence[dict | None], now: datetime) -> list[dict]:
    """AS-6: `EV-ETA`, `EV-PROFILE`, `EV-ROUTE`, then each injected Evidence that is not None, as
    given (TL-5). `route_name_text` is the RT-1 name of a `routing` route (None for `target_gpx`).
    `citations` belong to the explanation and are always empty (W-PLN-KB)."""
    header, _ = prepared.pace()
    n_trips, version = header.get("n_trips"), header.get("pace_version")
    if type(n_trips) is not int or type(version) is not str or not version:
        raise ValueError("the pace table header has no n_trips or pace_version")
    catalog_version = prepared.catalog_version
    if type(catalog_version) is not str or not catalog_version:
        raise ValueError("the route catalog has no catalog_version")
    rows = [
        _evidence_row("EV-ETA", _SOURCE_ETA, "local_derived",
                      built_at=_sc1_of_text(header.get("built_at")), version=version,
                      coverage=_eta_coverage(n_trips, catalog_version, prepared.n_segments)),
        _evidence_row("EV-PROFILE", _SOURCE_PROFILE, "local_config", version=profile.version,
                      coverage=_COVERAGE_PROFILE),
    ]
    trip_label = TRIP_TYPE_LABELS[prepared.trip_type]
    if prepared.route_source == "routing":
        snapshot = resolved.snapshot
        engine_name, engine_version = snapshot.get("engine_name"), snapshot.get("engine_version")
        map_date = snapshot.get("map_data_date")
        if type(engine_name) is not str or type(engine_version) is not str:
            raise ValueError("the snapshot has no engine name or version")
        if map_date is not None and type(map_date) is not str:
            raise ValueError("the snapshot map_data_date is not a date text")
        if type(route_name_text) is not str or not route_name_text:
            raise ValueError("a routing route needs its RT-1 name")
        rows.append(_evidence_row(
            "EV-ROUTE", f"路線引擎 {engine_name}（OpenStreetMap 圖資）", "snapshot",
            snapshot_at=_sc1(acquired_at(snapshot)),
            version=f"{engine_version}；圖資日期 {_MAP_DATE_UNREPORTED if map_date is None else map_date}",
            coverage=f"{route_name_text}；{trip_label}"))
    else:
        rows.append(_evidence_row("EV-ROUTE", _SOURCE_GPX, "local_derived", built_at=_sc1(now),
                                  version=catalog_version, coverage=trip_label))
    for item in injected:
        if item is not None:
            rows.append(copy.deepcopy(item))
    return rows


def _eta_coverage(n_trips: int, catalog_version: str, n_segments: int) -> str:
    """AS-6 `EV-ETA` coverage: 「配速行程 {n_trips} 趟；路線目錄 {catalog_version}，{n_segments} 個路段」."""
    return f"配速行程 {n_trips} 趟；路線目錄 {catalog_version}，{n_segments} 個路段"


# ================================================================ AS-3 with CL-PLN-4

class Template:
    """The fixed template (AS-3) and the two lists CL-PLN-4 point 4 gives EXPLAIN. Read-only."""

    __slots__ = ("text", "road_names", "refuel_names", "unknown_rules")

    def __init__(self, text: str, road_names: tuple[str, ...], refuel_names: tuple[str, ...],
                 unknown_rules: tuple[RuleCode, ...]) -> None:
        object.__setattr__(self, "text", text)
        object.__setattr__(self, "road_names", road_names)
        object.__setattr__(self, "refuel_names", refuel_names)
        object.__setattr__(self, "unknown_rules", unknown_rules)

    def __setattr__(self, name, value) -> None:
        raise AttributeError("Template is read-only")

    def __repr__(self) -> str:  # CL-PLN-14: no name and no text
        return (f"Template(n_road_names={len(self.road_names)}, "
                f"n_refuel_names={len(self.refuel_names)}, n_unknown_rules={len(self.unknown_rules)})")


def _road_list(names: Sequence[str]) -> tuple[str, ...]:
    """CL-PLN-4 point 1: the stripped, non-empty names in order without repeats, when every one is
    usable; otherwise an empty tuple (S3: no road name is listed, not even a part)."""
    out: list[str] = []
    for name in names:
        if type(name) is not str:
            raise ValueError("a road name is not a str")
        stripped = name.strip()
        if stripped and stripped not in out:
            out.append(stripped)
    if out and all(is_road_name_usable(n) for n in out):
        return tuple(out)
    return ()


def _station_names(candidate: Mapping, checkpoints: Sequence[Mapping]) -> tuple[str, ...]:
    """CL-PLN-4 point 2 (CL-PLN-3): the planned stations of the recommended candidate, in the
    order of its `fuel_plan.checkpoints`."""
    names_by_id = {}
    for cp in checkpoints:
        names_by_id[cp["checkpoint_id"]] = (cp["kind"], cp["name"])
    out = []
    for row in candidate["fuel_plan"]["checkpoints"]:
        if row["refuel_planned"] is not True:
            continue
        cid = row["checkpoint_id"]
        kind, name = names_by_id.get(cid, (None, None))
        if kind != "fuel_station":
            raise ValueError("a planned refuel is not at a fuel_station checkpoint of the route")
        if name is not None and type(name) is not str:
            raise ValueError("a checkpoint name is not a str")
        if name is not None and is_mask_eligible(name):
            out.append(name.strip())
        else:
            out.append(checkpoint_label(None, "fuel_station", cid))
    return tuple(out)


def _unknown_rules(candidate: Mapping) -> tuple[RuleCode, ...]:
    return tuple(RuleCode(r["rule_id"], r["reason_code"])
                 for r in sorted(candidate["rule_results"], key=lambda r: r["rule_id"])
                 if r["result"] == "UNKNOWN")


def _margin(candidate: Mapping) -> int | None:
    margin = candidate["time_margin_s"]
    if margin is not None and (type(margin) is not int or margin < 0):
        raise ValueError("a recommended candidate has a negative or malformed time margin")
    return margin


@_no_chain
def compose_template(candidate: Mapping, route: Mapping, checkpoints: Sequence[Mapping]) -> Template:
    """AS-3 with CL-PLN-4 points 1 to 3 (see the module text). `candidate` is the recommended
    candidate (FEASIBLE or CONDITIONAL), `route` the RouteSummary, `checkpoints` the route catalog's
    checkpoint records (for the station names)."""
    status = candidate["plan_status"]
    if status not in ("FEASIBLE", "CONDITIONAL"):
        raise ValueError("the fixed template is made only for a recommended candidate")
    parts = [texts.TX_EXPL_S1.format(plan_status=status)]
    departure = fmt_time(candidate["departure_time"])
    typ, safe = candidate["eta_typ_end"], candidate["eta_safe_end"]
    if typ is not None and safe is not None:
        margin = _margin(candidate)
        if margin is None:
            raise ValueError("a candidate with both end times has a time margin")
        parts.append(texts.TX_EXPL_S2A.format(
            departure=departure, eta_typ=fmt_time(typ), eta_safe=fmt_time(safe),
            time_limit=fmt_time(candidate["time_limit"]), margin=fmt_minutes(margin)))
    else:
        parts.append(texts.TX_EXPL_S2B.format(departure=departure))
    roads = _road_list(route["road_names"])
    distance_km = fmt_km(route["distance_m"])
    if roads:
        parts.append(texts.TX_EXPL_S3R.format(distance_km=distance_km,
                                              roads=texts.TX_EXPL_LIST_SEPARATOR.join(roads)))
    else:
        parts.append(texts.TX_EXPL_S3.format(distance_km=distance_km))
    stations = _station_names(candidate, checkpoints)
    if stations:
        parts.append(texts.TX_EXPL_S4.format(names=texts.TX_EXPL_LIST_SEPARATOR.join(stations)))
    unknown = _unknown_rules(candidate)
    if status == "CONDITIONAL":
        rules = texts.TX_EXPL_LIST_SEPARATOR.join(texts.TX_EXPL_RULE_ITEM.format(n=r.rule_id)
                                                  for r in unknown)
        parts.append(texts.TX_EXPL_S5.format(rules=rules))
    return Template("".join(parts), roads, stations, unknown)


@_no_chain
def explain_input(candidate: Mapping, route: Mapping, template: Template, trip_type: str) -> ExplainInput:
    """LM-9 EXPLAIN input with CL-PLN-4 point 4: the values in DF formats from the recommended
    candidate and the route summary; `road_names` and `refuel_names` are the template's lists."""
    if type(template) is not Template:
        raise TypeError("explain_input takes the Template of the candidate")
    if trip_type not in _TRIP_TYPES:
        raise ValueError("trip_type must be one_way or round_trip")
    typ, safe = candidate["eta_typ_end"], candidate["eta_safe_end"]
    margin = _margin(candidate)
    return ExplainInput(
        plan_status=candidate["plan_status"],
        departure=fmt_time(candidate["departure_time"]),
        eta_typ=None if typ is None else fmt_time(typ),
        eta_safe=None if safe is None else fmt_time(safe),
        time_limit=fmt_time(candidate["time_limit"]),
        margin_min=None if margin is None else fmt_minutes(margin),
        distance_km=fmt_km(route["distance_m"]),
        road_names=template.road_names,
        refuel_names=template.refuel_names,
        unknown_rules=template.unknown_rules,
        deadline_label=DEADLINE_LABELS[trip_type],
        trip_type_label=TRIP_TYPE_LABELS[trip_type],
    )


# ================================================================ AS-4

@_no_chain
def mask_names(vocabulary: PlaceVocabulary, profile: RiderProfile,
               checkpoints: Sequence[Mapping]) -> tuple[str, ...]:
    """AS-4 with CL-PLN-3: the names and aliases of the vocabulary's places, the start anchor's
    name and the route catalog's checkpoint names, each only when `validator.is_mask_eligible`
    accepts it, in that order without repeats. Nothing of the Planner is used (R-32-PLN6-1)."""
    if type(vocabulary) is not PlaceVocabulary:
        raise TypeError("mask_names takes a PlaceVocabulary")
    if type(profile) is not RiderProfile:
        raise TypeError("mask_names takes a RiderProfile")
    found: list[str] = []
    for option in vocabulary.options:
        found.append(option.name)
        found += list(option.aliases)
    if profile.start_anchor is not None:
        found.append(profile.start_anchor.name)
    for cp in checkpoints:
        if cp["name"] is not None:
            found.append(cp["name"])
    out: list[str] = []
    for name in found:
        if type(name) is not str:
            raise ValueError("a mask name is not a str")
        if name not in out and is_mask_eligible(name):
            out.append(name)
    return tuple(out)


class Rule5Gate:
    """The result of `rule5_gate`. `passed` is False for `output_validation_error`; `explanation`
    is the Explanation (SPEC-001 4.10) when it passed and None otherwise; `rule5_log` the
    Rule5Attempt records; `explain_calls` 0 or 1. Read-only; reads give copies."""

    __slots__ = ("passed", "_explanation", "_log", "explain_calls")

    def __init__(self, passed: bool, explanation: dict | None, log: list[dict],
                 explain_calls: int) -> None:
        object.__setattr__(self, "passed", passed)
        object.__setattr__(self, "_explanation", copy.deepcopy(explanation))
        object.__setattr__(self, "_log", copy.deepcopy(log))
        object.__setattr__(self, "explain_calls", explain_calls)

    def __setattr__(self, name, value) -> None:
        raise AttributeError("Rule5Gate is read-only")

    @property
    def explanation(self) -> dict | None:
        return copy.deepcopy(self._explanation)

    @property
    def rule5_log(self) -> list[dict]:
        return copy.deepcopy(self._log)

    def __repr__(self) -> str:  # CL-PLN-14: no text
        return (f"Rule5Gate(passed={self.passed!r}, n_attempts={len(self._log)}, "
                f"explain_calls={self.explain_calls!r})")


def _planner_text(output) -> str | None:
    """The text of an `ExplainOutput` (read again: a frozen object can still be changed), or None
    for anything else. Nothing of an error is kept."""
    if type(output) is not ExplainOutput:
        return None
    text = None
    try:
        text = object.__getattribute__(output, "text")
    except Exception:  # noqa: BLE001 - a deleted field is no text
        text = None
    if type(text) is not str or not 1 <= len(text) <= _EXPLAIN_MAX:
        return None
    return text


def _ask_explain(explain, request: ExplainInput) -> str | None:
    """One EXPLAIN call. An exception of the step is a step that produced nothing (DD-PLN-5)."""
    failed, output = False, None
    try:
        output = explain(request)
    except Exception:  # noqa: BLE001 - nothing of the exception is kept
        failed = True
    if failed:
        return None
    return _planner_text(output)


@_no_chain
def rule5_gate(template_text: str, *, candidate: Mapping, route: Mapping, masks: Sequence[str],
               explain, request: ExplainInput | None, checked_at: datetime) -> Rule5Gate:
    """AS-4 (Algorithm 1 lines 22 to 25; see the module text). `explain` is the Planner's EXPLAIN
    step (`PlannerSteps.explain`); it is called at most once, and only when the template passed.
    `request` is the EXPLAIN input (`explain_input`)."""
    if type(template_text) is not str or not template_text:
        raise TypeError("rule5_gate takes the template text")
    if not callable(explain):
        raise TypeError("rule5_gate takes the EXPLAIN step")
    if type(request) is not ExplainInput:
        raise TypeError("rule5_gate takes the EXPLAIN input")
    masks = tuple(masks)
    log: list[dict] = []

    def check(text: str, origin: str):
        result = check_traceability(text, candidate=candidate, route_summary=route, mask_names=masks)
        log.append(rule5_attempt(len(log) + 1, origin, result, checked_at))
        return result

    if check(template_text, "template").result != "PASS":      # (1); CL-PLN-4 point 5
        return Rule5Gate(False, None, log, 0)
    planner_text = _ask_explain(explain, request)                # (2): one call
    status, attached = "not_generated", None
    if planner_text is not None:
        if check(planner_text, "planner").result == "PASS":
            status, attached = "attached", planner_text
        else:
            status = "rejected"                                  # never shown
    final = template_text + (attached or "")                     # nothing in between
    final_check = check(final, "final_output")                   # (3)
    if final_check.result != "PASS":
        return Rule5Gate(False, None, log, 1)
    explanation = {"text": template_text, "planner_text": attached, "planner_text_status": status,
                   "rule5": rule5_result(final_check), "citations": []}
    return Rule5Gate(True, explanation, log, 1)


# ================================================================ AS-5

@_no_chain
def infeasibility_report(last_round: Sequence[Mapping]) -> dict:
    """AS-5: the InfeasibilityReport over the candidates of the last round (all INFEASIBLE)."""
    candidates = [copy.deepcopy(dict(c)) for c in last_round]
    if any(c["plan_status"] != "INFEASIBLE" for c in candidates):
        raise ValueError("an infeasibility report is only for a last round with no usable candidate")
    counts = fail_counts(candidates)
    summary = texts.TX_INF_SUMMARY.format(n=len(candidates)) + "".join(
        texts.TX_INF_RULE.format(rule_id=n, count=counts[f"rule_{n}"])
        for n in (1, 2, 3, 4) if counts[f"rule_{n}"] > 0)
    representative = representative_failure(candidates)
    alternatives = []
    if representative is not None:
        failed = sorted({r["rule_id"] for r in representative["rule_results"] if r["result"] == "FAIL"})
        alternatives = [{"text": texts.TX_ALT[n], "verified": False, "auto_executed": False}
                        for n in failed]
    return {"summary": summary, "fail_counts": counts,
            "representative": None if representative is None else {"plan_id": representative["plan_id"]},
            "alternatives": alternatives}


# ================================================================ AS-8

@_no_chain
def route_error(code: str, case: str | None = None, unresolved: Sequence[str] = ()) -> dict:
    """AS-8: the RouteError (SPEC-001 4.13) with the 5.5 `message` and `actions`, word for word.
    `target_gpx_not_round_trip` takes `case` (`end_not_at_start` or `turnaround_unconfirmed`);
    `not_in_gazetteer` writes `unresolved` joined by 「、」 into its message."""
    if type(code) is not str or code not in texts.ROUTE_ERROR_CODES:
        raise ValueError("code is not one of the six route error codes")
    if code == "target_gpx_not_round_trip":
        if type(case) is not str or case not in texts.ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP:
            raise ValueError("target_gpx_not_round_trip needs one of its two cases")
        fixed = texts.ROUTE_ERROR_TEXTS_NOT_ROUND_TRIP[case]
    else:
        fixed = texts.ROUTE_ERROR_TEXTS[code]
    names = list(unresolved) if code == "not_in_gazetteer" else []
    if not all(type(n) is str for n in names):
        raise ValueError("unresolved names must be str")
    message = fixed.message
    if code == "not_in_gazetteer":
        message = message.format(unresolved=texts.TX_EXPL_LIST_SEPARATOR.join(names))
    return {"code": code, "message": message, "actions": [fixed.actions], "unresolved": names}


# ================================================================ AS-7

@_no_chain
def plan_result(*, result_kind: str, adopted_conditions: dict, route: dict | None,
                route_error_record: dict | None, evaluation: dict | None, candidates: list,
                recommended_plan_id: str | None, replan_rounds: list, explanation: dict | None,
                rule5_log: list, infeasibility: dict | None, evidence_rows: list,
                created_at: datetime) -> dict:
    """AS-7: the PlanResult (SPEC-001 4.3), checked with `plan.validate_plan_response` before it is
    returned. A violation raises `PlanResultInvalid` with the V-IDs only."""
    result = {
        "plan_schema_version": PLAN_SCHEMA_VERSION,
        "result_kind": result_kind,
        "adopted_conditions": copy.deepcopy(adopted_conditions),
        "route": copy.deepcopy(route),
        "route_error": copy.deepcopy(route_error_record),
        "evaluation": copy.deepcopy(evaluation),
        "candidates": copy.deepcopy(list(candidates)),
        "recommended_plan_id": recommended_plan_id,
        "replan_rounds": copy.deepcopy(list(replan_rounds)),
        "explanation": copy.deepcopy(explanation),
        "rule5_log": copy.deepcopy(list(rule5_log)),
        "infeasibility_report": copy.deepcopy(infeasibility),
        "evidence": copy.deepcopy(list(evidence_rows)),
        "status_origin": "validator",
        "created_at": _sc1(created_at),
    }
    problems = validate_plan_response(result)
    if problems:
        raise PlanResultInvalid([p.split(":", 1)[0] for p in problems])
    return result
