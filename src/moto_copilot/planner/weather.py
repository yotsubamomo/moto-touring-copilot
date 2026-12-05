"""Per-segment weather and the dusk county of a route (SPEC-WX v1 WX-4 scope (1): DD-WX-4 to DD-WX-6,
DD-WX-8, DD-WX-9; CL-WX-5, CL-WX-6 (3), CL-WX-7; SRC-9 / CL-SRC-25 (3), CL-SRC-29 (3)).

`segment_weather(eta_header, eta_segments, segment_towns, snapshot)` gives one `SegmentWeather` per
route segment, in `seg_index` order:

- DD-WX-4 (arrival window): `arrival_typ` and `arrival_safe` are the `eta_typ` and `eta_safe` strings
  of the segment's ETA row, copied exactly (contract 4: the arrival at the segment's end). The window
  given to the forecast query is [`arrival_typ`, `arrival_safe`]. With an ETA of `status = unknown`
  both are null.
- DD-WX-5 (rain probability), in this order: (1) ETA unknown: null, `ETA_UNKNOWN`. (2) The segment
  has no township (`SegmentArea.fully_unmapped`): null, `AREA_UNMAPPED`. (3) `sources.forecast.
  pop_for(snapshot, the segment's township codes, arrival_typ, arrival_safe)`. (4) Its `pop_max` is
  70 or more: that value, `HIGH_ALERT`, whatever else is missing (rule 3 gives FAIL priority).
  (5) Otherwise a status other than `OK`: null, that status (`FORECAST_UNAVAILABLE`,
  `OUT_OF_COVERAGE` or `AREA_UNMAPPED`; `pop_for` already takes the first of them in that order).
  (6) Otherwise a segment with some unmapped test points (`SegmentArea.partially_unmapped`): null,
  `AREA_UNMAPPED`. (7) Otherwise `pop_pct = pop_max` and `pop_class` by the bands of SPEC-001 4.8
  (`plan.tables.pop_class_of`). A missing rain probability is never taken as `LOW`: there is no
  default value anywhere.
- DD-WX-6 (period fields): when `pop_pct` has a value, `forecast_period_start` is the earliest start
  and `forecast_period_end` the latest end of the periods `pop_for` used (every period of the listed
  townships that overlaps the window), `forecast_resolution_h` the largest actual length
  (`ForecastPeriod.hours`, SRC-9: a shorter first period counts with its own length, so a 6-hour and
  a 12-hour period together give 12), and `evidence_id` is `EV-FORECAST`. When `pop_pct` is null,
  all four are null. `null_reason` is null exactly when `pop_pct` has a value.

Only `township` snapshots are taken (DD-WX-9, DD-SRC-5): a `county` snapshot is refused with
ValueError; there is no county path.

`dusk_county_names(areas, route_segments)` and `dusk_for_route(table, county_names, plan_date, *,
data_mode)` give rule 1's civil dusk for the county of the route's end point (CL-WX-5): the last
route segment's `end_lat` / `end_lon` (contract 2; for a round trip the start) is located with
`routes.towns.locate` (DD-WX-2) and the `county_name` of each township found is used, without
repeats, sorted. No township found gives an empty tuple, and `dusk_for_route` then gives the
`NO_SOURCE` input of `sources.dusk` (rule 1 is never PASS by default). One name is `sources.dusk.
dusk_for`. Several names (an end point on a county boundary): every one is looked up; when all have a
value the earliest civil dusk and its Evidence are used (the cautious direction); when any has none
the result has no value: `SOURCE_ERROR` if any of them is a source error, otherwise `NO_SOURCE`.

What the 70 means: the high rain probability reminder is this project's own rule 3 class on the
forecast's rain probability; it is not a warning issued by the Central Weather Administration, and a
rain probability is the value of a whole forecast period, not a forecast for the moment of arrival.

Privacy (DD-WX-8, H-2): no output of this module holds a coordinate, a township or county code or a
township name (`SegmentWeather` has none of them). The county names given by `dusk_county_names` are
used only to look up the dusk table (CL-WX-5 (6)). Error messages are fixed text and never hold a
value of the input; nothing is logged or printed; no file, environment variable or network is used.

Imports (CL-WX-6 (3)): the standard library, `moto_copilot.plan.tables` (`pop_class_of`),
`moto_copilot.planner.types` (`DuskInput`), `moto_copilot.routes.towns`, `moto_copilot.sources.
forecast` and `moto_copilot.sources.dusk`, with what their packages load. Not imported, here or in
the import closure: `moto_copilot.validator`, `moto_copilot.planner.llm`, `planner.evaluate`,
`planner.replan`, `planner.assemble`, `moto_copilot.sources.cwa`, `moto_copilot.routing.
http_transport`, `anthropic`, `http.client`, `urllib.request`, `socket`, `ssl`. WX-5's tool T7 uses
this module.
"""
from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

from ..plan.tables import pop_class_of
from ..routes.towns import SegmentTowns, TownAreas, locate
from ..sources.dusk import DATA_MODES, DuskTable, dusk_for, no_source, source_error
from ..sources.forecast import HIGH_POP_PCT, ForecastSnapshot, pop_for
from .types import DuskInput

__all__ = [
    "FORECAST_EVIDENCE_ID",
    "NULL_REASONS",
    "SegmentWeather",
    "dusk_county_names",
    "dusk_for_route",
    "segment_weather",
]

FORECAST_EVIDENCE_ID = "EV-FORECAST"
# Why a segment has no rain probability (DD-WX-5), in the fixed order of SPEC-001 5.2.
NULL_REASONS = ("ETA_UNKNOWN", "FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED")
_POP_STATUSES = ("FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED")
_ETA_STATUSES = ("ok", "unknown")
# SC-1 / contract 4: a datetime string with the +08:00 offset.
_DATETIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00")


# ================================================================ SegmentWeather

def _is_int(value) -> bool:
    return type(value) is int


def _is_time_text(value) -> bool:
    if type(value) is not str or _DATETIME.fullmatch(value) is None:
        return False
    return _instant(value) is not None


def _instant(text: str) -> datetime | None:
    """The aware datetime of an SC-1 string, or None when it is not a real date and time (the
    error of `fromisoformat` holds the text, so it is not passed on)."""
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


@dataclass(frozen=True, slots=True)
class SegmentWeather:
    """The weather of one route segment: the WeatherSegment fields of SPEC-001 4.8 without
    `in_rule3_range` (rule 3's range is the validator's), plus `null_reason`, the DD-WX-5 reason
    when `pop_pct` is null (one of `NULL_REASONS`), and null when it has a value. Times are SC-1
    strings; `arrival_typ` and `arrival_safe` are the ETA row's strings as they were given."""

    seg_index: int
    arrival_typ: str | None
    arrival_safe: str | None
    pop_pct: int | None
    pop_class: str | None
    forecast_period_start: str | None
    forecast_period_end: str | None
    forecast_resolution_h: int | None
    evidence_id: str | None
    null_reason: str | None

    def __post_init__(self) -> None:
        if not _is_int(self.seg_index) or self.seg_index < 0:
            raise ValueError("weather: SegmentWeather.seg_index must be an int of at least 0")
        if (self.arrival_typ is None) != (self.arrival_safe is None):
            raise ValueError("weather: arrival_typ and arrival_safe are both null or both set")
        if self.arrival_typ is not None and not (_is_time_text(self.arrival_typ)
                                                 and _is_time_text(self.arrival_safe)):
            raise ValueError("weather: the arrival times must be SC-1 strings")
        period = (self.forecast_period_start, self.forecast_period_end, self.forecast_resolution_h,
                  self.evidence_id)
        if self.pop_pct is None:
            if self.pop_class is not None or any(v is not None for v in period):
                raise ValueError("weather: a segment without pop_pct has no class and no period fields")
            if type(self.null_reason) is not str or self.null_reason not in NULL_REASONS:
                raise ValueError("weather: a segment without pop_pct needs a null_reason of NULL_REASONS")
            if (self.null_reason == "ETA_UNKNOWN") != (self.arrival_typ is None):
                raise ValueError("weather: the arrival times are null exactly for ETA_UNKNOWN")
            return
        if not _is_int(self.pop_pct) or not 0 <= self.pop_pct <= 100:
            raise ValueError("weather: pop_pct must be an int from 0 to 100 or None")
        if self.pop_class != pop_class_of(self.pop_pct):
            raise ValueError("weather: pop_class is not the class of pop_pct (SPEC-001 4.8)")
        if self.null_reason is not None or self.arrival_typ is None:
            raise ValueError("weather: a segment with pop_pct has arrival times and no null_reason")
        if not (_is_time_text(self.forecast_period_start) and _is_time_text(self.forecast_period_end)):
            raise ValueError("weather: the forecast period ends must be SC-1 strings")
        if not _instant(self.forecast_period_start) < _instant(self.forecast_period_end):
            raise ValueError("weather: the forecast period must start before it ends")
        if not _is_int(self.forecast_resolution_h) or self.forecast_resolution_h < 1:
            raise ValueError("weather: forecast_resolution_h must be a positive int")
        if self.evidence_id != FORECAST_EVIDENCE_ID:
            raise ValueError("weather: evidence_id must be EV-FORECAST")

    def as_weather_segment(self, in_rule3_range: bool) -> dict:
        """The SPEC-001 4.8 WeatherSegment as a new plain dict, with `in_rule3_range` given by the
        caller (rule 3's range, `validator.judge_rule3`)."""
        if type(in_rule3_range) is not bool:
            raise TypeError("weather: in_rule3_range must be a bool")
        return {"seg_index": self.seg_index, "arrival_typ": self.arrival_typ,
                "arrival_safe": self.arrival_safe, "pop_pct": self.pop_pct, "pop_class": self.pop_class,
                "forecast_period_start": self.forecast_period_start,
                "forecast_period_end": self.forecast_period_end,
                "forecast_resolution_h": self.forecast_resolution_h,
                "in_rule3_range": in_rule3_range, "evidence_id": self.evidence_id}


# ================================================================ segment_weather

def _check_snapshot(snapshot) -> ForecastSnapshot:
    if type(snapshot) is not ForecastSnapshot:
        raise TypeError("weather: snapshot must be a sources.forecast.ForecastSnapshot")
    if snapshot.level != "township" or not snapshot.for_rule3:
        raise ValueError("weather: only a township forecast snapshot can be used (DD-WX-9)")
    return snapshot


def _rows(eta_header, eta_segments, segment_towns: SegmentTowns) -> tuple[bool, list[tuple]]:
    """The ETA status and, per segment in order, (arrival_typ, arrival_safe) as given. Every row of
    0 .. n - 1 must be there once (n = the segment count of `segment_towns`)."""
    if type(eta_header) is not dict:
        raise TypeError("weather: eta_header must be a dict")
    status = eta_header.get("status")
    if type(status) is not str or status not in _ETA_STATUSES:
        raise ValueError("weather: the ETA status must be ok or unknown")
    if eta_header.get("route_id") != segment_towns.route_id:
        raise ValueError("weather: the ETA is not for the route of the segment towns")
    if type(eta_segments) not in (tuple, list) or not all(type(r) is dict for r in eta_segments):
        raise TypeError("weather: eta_segments must be a tuple or a list of dicts")
    n = segment_towns.n_segments
    by_index: dict[int, dict] = {}
    for row in eta_segments:
        index = row.get("seg_index")
        if not _is_int(index) or not 0 <= index < n or index in by_index:
            raise ValueError("weather: the ETA rows must be one row for each seg_index 0 to n - 1")
        by_index[index] = row
    if len(by_index) != n:
        raise ValueError("weather: the ETA rows must be one row for each seg_index 0 to n - 1")
    unknown = status == "unknown"
    arrivals = []
    for index in range(n):
        typ, safe = by_index[index].get("eta_typ"), by_index[index].get("eta_safe")
        if unknown:
            if typ is not None or safe is not None:
                raise ValueError("weather: an unknown ETA has no arrival times")
        else:
            if not (_is_time_text(typ) and _is_time_text(safe)):
                raise ValueError("weather: an ok ETA has SC-1 arrival times on every row")
            if _instant(safe) < _instant(typ):
                raise ValueError("weather: eta_safe must not be before eta_typ")
        arrivals.append((typ, safe))
    return unknown, arrivals


def _null(seg_index: int, typ, safe, reason: str) -> SegmentWeather:
    return SegmentWeather(seg_index, typ, safe, None, None, None, None, None, None, reason)


def segment_weather(eta_header: dict, eta_segments: Sequence[dict], segment_towns: SegmentTowns,
                    snapshot: ForecastSnapshot) -> list[SegmentWeather]:
    """The weather of every segment of the route (DD-WX-4 to DD-WX-6; see the module description),
    in `seg_index` order. `eta_header` and `eta_segments` are the contract 4 ETA of the route of
    `segment_towns` (one row per segment); `snapshot` must be a `township` snapshot (DD-WX-9).
    Wrong arguments raise TypeError or ValueError with a fixed message; never a default value."""
    _check_snapshot(snapshot)
    if type(segment_towns) is not SegmentTowns:
        raise TypeError("weather: segment_towns must be a routes.towns.SegmentTowns")
    unknown, arrivals = _rows(eta_header, eta_segments, segment_towns)
    out: list[SegmentWeather] = []
    for area, (typ, safe) in zip(segment_towns.segments, arrivals):
        index = area.seg_index
        if unknown:                                                   # (1)
            out.append(_null(index, None, None, "ETA_UNKNOWN"))
            continue
        if area.fully_unmapped:                                       # (2)
            out.append(_null(index, typ, safe, "AREA_UNMAPPED"))
            continue
        result = pop_for(snapshot, area.town_codes, _instant(typ), _instant(safe))  # (3)
        high = result.status == "OK" and result.pop_max >= HIGH_POP_PCT
        if not high:
            if result.status != "OK":                                 # (5)
                out.append(_null(index, typ, safe, result.status))
                continue
            if area.partially_unmapped:                               # (6)
                out.append(_null(index, typ, safe, "AREA_UNMAPPED"))
                continue
        periods = [period for _, period in result.periods]            # (4), (7); DD-WX-6
        start = min(p.start for p in periods)
        end = max(p.end for p in periods)
        out.append(SegmentWeather(index, typ, safe, result.pop_max, pop_class_of(result.pop_max),
                                  start.isoformat(), end.isoformat(), max(p.hours for p in periods),
                                  FORECAST_EVIDENCE_ID, None))
    return out


# ================================================================ the dusk county (CL-WX-5)

def _is_number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def dusk_county_names(areas: TownAreas, route_segments: Sequence[dict]) -> tuple[str, ...]:
    """The county names (`county_name` of the township snapshot, DD-WX-11) of the route's end point:
    the `end_lat` / `end_lon` of the last route segment (contract 2 records in `seg_index` order 0 to
    n - 1), located with `routes.towns.locate` (DD-WX-2). Without repeats, sorted; an empty tuple
    when the point is unmapped. Wrong arguments raise TypeError or ValueError (fixed message, no
    coordinate)."""
    if type(areas) is not TownAreas:
        raise TypeError("weather: areas must be routes.towns.TownAreas")
    if type(route_segments) not in (tuple, list) or not route_segments:
        raise TypeError("weather: route_segments must be a non-empty tuple or list")
    for position, record in enumerate(route_segments):
        if type(record) is not dict or not _is_int(record.get("seg_index")) or record["seg_index"] != position:
            raise ValueError("weather: route_segments must be the route's records in seg_index order")
    last = route_segments[-1]
    lat, lon = last.get("end_lat"), last.get("end_lon")
    if not (_is_number(lat) and _is_number(lon)):
        raise ValueError("weather: the last route segment has no usable end point")
    names = {town.town_code: town.county_name for town in areas.towns}
    return tuple(sorted({names[code] for code in locate(areas, lat, lon)}))


def dusk_for_route(table: DuskTable, county_names: tuple[str, ...], plan_date: date, *,
                   data_mode: str) -> DuskInput:
    """Rule 1's TL-1 input for the county names of `dusk_county_names` (CL-WX-5 (2)): none gives
    `NO_SOURCE`; one is `sources.dusk.dusk_for`; several: all with a value give the earliest civil
    dusk and its Evidence, any without a value gives no value (`SOURCE_ERROR` if any is a source
    error, otherwise `NO_SOURCE`). Never a default value; wrong arguments raise TypeError or
    ValueError with a fixed message."""
    if type(table) is not DuskTable:
        raise TypeError("weather: table must be a sources.dusk.DuskTable")
    if type(county_names) is not tuple or not all(type(name) is str for name in county_names):
        raise TypeError("weather: county_names must be a tuple of str")
    if len(set(county_names)) != len(county_names):
        raise ValueError("weather: county_names must not repeat")
    if type(plan_date) is not date:
        raise TypeError("weather: plan_date must be a datetime.date")
    if type(data_mode) is not str or data_mode not in DATA_MODES:
        raise ValueError("weather: data_mode must be live or snapshot")
    if not county_names:
        return no_source()
    found = [dusk_for(table, name, plan_date, data_mode=data_mode) for name in county_names]
    if any(item.civil_dusk is None for item in found):
        if any(item.unknown_class == "SOURCE_ERROR" for item in found):
            return source_error()
        return no_source()
    earliest = found[0]
    for item in found[1:]:
        if item.civil_dusk < earliest.civil_dusk:
            earliest = item
    return earliest
