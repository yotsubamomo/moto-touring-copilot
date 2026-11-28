"""The product provider of rule 3 and of the per-segment weather (SPEC-WX v1 WX-4 scope (2), (3):
DD-WX-5 to DD-WX-9, DD-WX-13; CL-WX-3, CL-WX-7, CL-WX-10, CL-WX-14).

`build_rule3_input(snapshot, segment_towns, *, forecast_evidence, area_evidence)` gives the
`Rule3Input` (SPEC-PLN TL-4 with the two fields of SPEC-WX WX-3) that `planner.evaluate` calls for
every candidate. Its two callables work on the same `Rule3Context` with one internal computation, so
they always agree:

1. DD-WX-7: `routes.towns.matches(segment_towns, context.route, context.route_segments)` must hold
   (the same `route_id`, segment count and, per segment, `cum_length_m`, `end_lat`, `end_lon`);
   otherwise ValueError (fail closed).
2. `planner.weather.segment_weather` with the context's ETA header and rows (DD-WX-4 to DD-WX-6).
3. `validator.judge_rule3` with the route's `cum_length_m`, the trip type and each segment's
   `pop_class`; for a one-way trip no outbound count is given, for a round trip it is the
   `after_seg_count` of the route's one `turnaround` checkpoint.

`evaluate(context)` returns rule 3's RuleResult through `validator.make_rule_result`: FAIL is
`R3_ALERT_IN_RANGE`, PASS is `R3_NO_ALERT_IN_RANGE`, UNKNOWN is the first of `R3_ETA_UNKNOWN`,
`R3_FORECAST_UNAVAILABLE`, `R3_OUT_OF_COVERAGE`, `R3_AREA_UNMAPPED` among the reasons of the segments
in rule 3's range that have no rain probability (SPEC-001 5.2). The `reason` is the DD-WX-13 text
(`plan.texts.TX_REASON`) and the Evidence is `EV-FORECAST` and `EV-AREA`.

**An unknown ETA (CL-WX-14).** Every segment is null with `ETA_UNKNOWN`, so the result is UNKNOWN
`R3_ETA_UNKNOWN` (`UPSTREAM_UNKNOWN`). Its text is the template it shares with `R1_ETA_UNKNOWN`
(DD-WX-13) filled with `context.eta_unknown_detail`: the EV-7 text (the categories without pace data
and how many segments each lacks) that `planner.evaluate` computed for rules 1 and 2 and passed on,
so the three rules say the same. Without it (`None`, a caller that did not give it) `evaluate`
raises ValueError with a fixed message (fail closed): no empty or other text is put in its place.
`weather` gives the segments, every one null with `ETA_UNKNOWN`.

`weather(context)` returns the WeatherSegments (SPEC-001 4.8) as a new `list` of new plain `dict`:
`segment_weather`'s values with `in_rule3_range` from `judge_rule3`. The arrival times are the ETA
row strings as given, so `planner.evaluate`'s cross-check (WX-3 scope (6)) holds.

The inputs (`build_rule3_input`):
- `snapshot`: a `township` `ForecastSnapshot`; a `county` one is refused (DD-WX-9, DD-SRC-5).
- `segment_towns`: the `SegmentTowns` of the route (WX-1), made by the caller (DD-WX-7).
- `forecast_evidence`: `EV-FORECAST`, which must be exactly `make_forecast_evidence(snapshot,
  source_type=..., source=...)` for its own `source_type` (`live_api`, `snapshot` or `simulated`;
  SPEC-001 6) and `source`: WX-4 scope (3) composes it from the snapshot's sources: `snapshot_at`
  (the earliest of them; `fetched_at` for `live_api`, none for `simulated`), the dataset ids and
  reply hashes (`version`) and the covered period with the period lengths (`coverage`, DD-WX-13).
- `area_evidence`: `EV-AREA` with `source_type` `snapshot` only (CL-WX-10; any other source type is
  refused), `version` equal to the township snapshot's SHA-256 that `segment_towns` was made with
  (CL-WX-3) and the DD-WX-13 `coverage` text.

Privacy (DD-WX-8, H-2): the RuleResult, the WeatherSegments and the Evidence hold no coordinate and
no township or county code or name. Error messages are fixed text; every `repr` shows counts only;
nothing is logged or printed; no file, environment variable or network is used. The high rain
probability reminder is this project's own rule 3 class, not a warning issued by the Central Weather
Administration.

Imports: the standard library, `moto_copilot.plan` (texts, tables, display), `moto_copilot.validator`
(`judge_rule3`, `make_rule_result`), `moto_copilot.routes.towns`, `moto_copilot.sources.forecast` and
this package's `types` and `weather`. Not imported: `moto_copilot.planner.llm`, any LLM or HTTP
client. `planner.llm` does not import this module.
"""
from __future__ import annotations

from ..plan.display import fmt_date, fmt_time
from ..plan.tables import reason_code_entry
from ..plan.texts import (
    TX_EV_AREA_COVERAGE,
    TX_EV_FORECAST_COVERAGE,
    TX_EV_FORECAST_HOURS_SEPARATOR,
    TX_REASON,
)
from ..routes.towns import SegmentTowns, matches
from ..sources.forecast import ForecastSnapshot
from ..validator import judge_rule3, make_rule_result
from .types import Rule3Context, Rule3Input
from .weather import FORECAST_EVIDENCE_ID, SegmentWeather, segment_weather

__all__ = [
    "AREA_EVIDENCE_ID",
    "FORECAST_SOURCE",
    "FORECAST_SOURCE_TYPES",
    "RULE3_EVIDENCE_IDS",
    "build_rule3_input",
    "make_forecast_evidence",
]

AREA_EVIDENCE_ID = "EV-AREA"
RULE3_EVIDENCE_IDS = (FORECAST_EVIDENCE_ID, AREA_EVIDENCE_ID)
FORECAST_SOURCE = "中央氣象署鄉鎮天氣預報的降雨機率"
FORECAST_SOURCE_TYPES = ("live_api", "snapshot", "simulated")  # SPEC-001 6 for EV-FORECAST
_TIME_FIELD = {"live_api": "fetched_at", "snapshot": "snapshot_at", "simulated": None}

# DD-WX-5 null reason -> rule 3 reason code, in the fixed order of SPEC-001 5.2.
_UNKNOWN_CODES = (("ETA_UNKNOWN", "R3_ETA_UNKNOWN"), ("FORECAST_UNAVAILABLE", "R3_FORECAST_UNAVAILABLE"),
                  ("OUT_OF_COVERAGE", "R3_OUT_OF_COVERAGE"), ("AREA_UNMAPPED", "R3_AREA_UNMAPPED"))
_RESULT_CODES = {"PASS": "R3_NO_ALERT_IN_RANGE", "FAIL": "R3_ALERT_IN_RANGE"}


# ================================================================ EV-FORECAST (scope (3))

def _check_snapshot(snapshot) -> ForecastSnapshot:
    if type(snapshot) is not ForecastSnapshot:
        raise TypeError("rule3_provider: snapshot must be a sources.forecast.ForecastSnapshot")
    if snapshot.level != "township" or not snapshot.for_rule3:
        raise ValueError("rule3_provider: only a township forecast snapshot can be used (DD-WX-9)")
    return snapshot


def _moment(value) -> str:
    """DF-7 date and DF-1 time of an aware datetime: `YYYY-MM-DD HH:MM` (+08:00)."""
    return f"{fmt_date(value.date())} {fmt_time(value)}"


def make_forecast_evidence(snapshot: ForecastSnapshot, *, source_type: str,
                           source: str = FORECAST_SOURCE) -> dict:
    """The `EV-FORECAST` Evidence of `snapshot` (WX-4 scope (3)): `snapshot_at` is the earliest
    `snapshot_at` of its sources (as `fetched_at` for `live_api`; no time for `simulated`);
    `version` lists each source's dataset id and reply SHA-256; `coverage` is DD-WX-13's text with
    the earliest start and the latest end of all its periods and each source's period length, joined
    by 「、」. `source_type` is `live_api`, `snapshot` or `simulated` (SPEC-001 6); `source` is the
    caller's non-empty text (default `FORECAST_SOURCE`)."""
    _check_snapshot(snapshot)
    if type(source_type) is not str or source_type not in FORECAST_SOURCE_TYPES:
        raise ValueError("rule3_provider: source_type must be live_api, snapshot or simulated")
    if type(source) is not str or not source:
        raise ValueError("rule3_provider: source must be a non-empty str")
    periods = [p for location in snapshot.locations for p in location.periods]
    if not periods:
        raise ValueError("rule3_provider: the snapshot has no forecast period")
    taken = min(s.snapshot_at for s in snapshot.sources).isoformat()
    hours = TX_EV_FORECAST_HOURS_SEPARATOR.join(str(s.hours) for s in snapshot.sources)
    evidence = {
        "evidence_id": FORECAST_EVIDENCE_ID, "source": source, "source_type": source_type,
        "fetched_at": None, "snapshot_at": None, "built_at": None,
        "version": "；".join(f"{s.dataset_id} 回應 SHA-256 {s.sha256}" for s in snapshot.sources),
        "coverage": TX_EV_FORECAST_COVERAGE.format(start=_moment(min(p.start for p in periods)),
                                                   end=_moment(max(p.end for p in periods)), h=hours),
        "simulated": source_type == "simulated"}
    field = _TIME_FIELD[source_type]
    if field is not None:
        evidence[field] = taken
    return evidence


def _check_forecast_evidence(evidence, snapshot: ForecastSnapshot) -> dict:
    if type(evidence) is not dict:
        raise TypeError("rule3_provider: forecast_evidence must be a dict")
    source_type, source = evidence.get("source_type"), evidence.get("source")
    if type(source_type) is not str or source_type not in FORECAST_SOURCE_TYPES:
        raise ValueError("rule3_provider: forecast_evidence must be live_api, snapshot or simulated")
    if type(source) is not str or not source:
        raise ValueError("rule3_provider: forecast_evidence needs a non-empty source")
    if evidence != make_forecast_evidence(snapshot, source_type=source_type, source=source):
        raise ValueError("rule3_provider: forecast_evidence is not the EV-FORECAST of this snapshot")
    return evidence


def _check_area_evidence(evidence, segment_towns: SegmentTowns) -> dict:
    if type(evidence) is not dict:
        raise TypeError("rule3_provider: area_evidence must be a dict")
    if evidence.get("evidence_id") != AREA_EVIDENCE_ID:
        raise ValueError("rule3_provider: area_evidence must be EV-AREA")
    if evidence.get("source_type") != "snapshot":
        raise ValueError("rule3_provider: area_evidence must have source_type snapshot (CL-WX-10)")
    if evidence.get("version") != segment_towns.areas_version:
        raise ValueError("rule3_provider: area_evidence is not the township snapshot of the segment towns")
    if evidence.get("coverage") != TX_EV_AREA_COVERAGE:
        raise ValueError("rule3_provider: area_evidence must have the DD-WX-13 coverage text")
    return evidence


# ================================================================ the provider

def _outbound(context: Rule3Context) -> int | None:
    """None for a one-way trip; for a round trip the `after_seg_count` of the one turnaround."""
    if context.trip_type == "one_way":
        return None
    turnarounds = [c for c in context.checkpoints if c.get("kind") == "turnaround"]
    if len(turnarounds) != 1 or type(turnarounds[0].get("after_seg_count")) is not int:
        raise ValueError("rule3_provider: a round trip needs exactly one turnaround with after_seg_count")
    return turnarounds[0]["after_seg_count"]


class _Provider:
    """The two callables of the `Rule3Input`, on one snapshot and one `SegmentTowns`."""

    __slots__ = ("_snapshot", "_segment_towns")

    def __init__(self, snapshot: ForecastSnapshot, segment_towns: SegmentTowns) -> None:
        self._snapshot = snapshot
        self._segment_towns = segment_towns

    def _compute(self, context) -> tuple[list[SegmentWeather], tuple[bool, ...], str, str]:
        """The one computation behind `evaluate` and `weather`: the segments, rule 3's range, its
        result and its reason code."""
        if type(context) is not Rule3Context:
            raise TypeError("rule3_provider: the provider takes a planner.types.Rule3Context")
        if not matches(self._segment_towns, context.route, context.route_segments):
            raise ValueError("rule3_provider: the segment towns are not for this route (DD-WX-7)")
        segments = segment_weather(context.eta_header, context.eta_segments, self._segment_towns,
                                   self._snapshot)
        outbound = _outbound(context)
        outcome, judged = None, True
        try:
            outcome = judge_rule3([s["cum_length_m"] for s in context.route_segments], context.trip_type,
                                  [s.pop_class for s in segments], outbound)
        except ValueError:
            judged = False
        if not judged:  # raised outside the except block: no chained exception, no value
            raise ValueError("rule3_provider: rule 3's range cannot be judged for this route")
        if outcome.result in _RESULT_CODES:
            return segments, outcome.in_range, outcome.result, _RESULT_CODES[outcome.result]
        reasons = {s.null_reason for s, inside in zip(segments, outcome.in_range)
                   if inside and s.pop_class is None}
        code = next(code for reason, code in _UNKNOWN_CODES if reason in reasons)
        return segments, outcome.in_range, outcome.result, code

    def evaluate(self, context: Rule3Context) -> dict:
        """Rule 3's RuleResult for `context` (see the module description)."""
        _, _, result, code = self._compute(context)
        entry = reason_code_entry(code)
        if entry.result != result:
            raise ValueError("rule3_provider: the reason code does not give rule 3's result")
        reason = TX_REASON[code]
        if code == "R3_ETA_UNKNOWN":
            if context.eta_unknown_detail is None:
                raise ValueError("rule3_provider: an unknown ETA needs the context's eta_unknown_detail (CL-WX-14)")
            reason = reason.format(eta_unknown_detail=context.eta_unknown_detail)
        reason_class = None if result != "UNKNOWN" else next(iter(entry.reason_classes))
        return make_rule_result(3, code, reason, list(RULE3_EVIDENCE_IDS), reason_class)

    def weather(self, context: Rule3Context) -> list[dict]:
        """The WeatherSegments for `context`: a new list of new plain dicts (SPEC-001 4.8)."""
        segments, in_range, _, _ = self._compute(context)
        return [segment.as_weather_segment(inside) for segment, inside in zip(segments, in_range)]

    def __repr__(self) -> str:  # counts only (DD-WX-8)
        return f"Rule3Provider(n_segments={self._segment_towns.n_segments})"


def build_rule3_input(snapshot: ForecastSnapshot, segment_towns: SegmentTowns, *, forecast_evidence: dict,
                      area_evidence: dict) -> Rule3Input:
    """The product `Rule3Input` (see the module description). A `county` snapshot, a `SegmentTowns`
    of the wrong type, an `EV-FORECAST` that is not this snapshot's or an `EV-AREA` that is not a
    `snapshot` of the township snapshot of `segment_towns` raises TypeError or ValueError (fixed
    message); nothing is built then."""
    _check_snapshot(snapshot)
    if type(segment_towns) is not SegmentTowns:
        raise TypeError("rule3_provider: segment_towns must be a routes.towns.SegmentTowns")
    _check_forecast_evidence(forecast_evidence, snapshot)
    _check_area_evidence(area_evidence, segment_towns)
    provider = _Provider(snapshot, segment_towns)
    return Rule3Input(provider.evaluate, forecast_evidence, weather=provider.weather,
                      area_evidence=area_evidence)
