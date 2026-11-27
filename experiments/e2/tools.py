"""A2's tools T1 to T6 (SPEC-E2 v1 GR-4, GR-5, DD-E2-5(3), CL-E2-16; E2-6; H-2).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.2, the Ticket in
section 6.6 and CL-E2-16 in section 14). A `Toolbox` holds the frozen inputs of one question and
gives the tool definitions (sent only through the API's `tools` parameter, CL-E2-16 (3)) and runs
a tool call:

| GR-4 | name | input | output |
| --- | --- | --- | --- |
| T1 route catalog summary | `get_route_catalog` | none | trip type, segment lengths and categories, checkpoint codes, kinds, names and distances, the turnaround |
| T2 ETA | `compute_eta` | departure, rest breaks, planned refuel checkpoints | `pace.compute_eta` with the research pace table: arrival at each checkpoint and at the route end (typical and conservative) |
| T3 civil dusk | `get_civil_dusk` | none | TL-1: the civil dusk or null and its unknown class |
| T4 stations and hours | `get_fuel_stations` | none | TL-2: each fuel-station checkpoint with its name and opening hours (or null) |
| T5 fuel | `compute_fuel` | departure, rest breaks, planned refuel checkpoints | `sources.fuel.compute_fuel_plan` from the question's starting fuel: fuel on arrival at each listed checkpoint, the reserve, the stations' status |
| T6 road events | `get_road_events` | none | TL-3: whether there is a source and its events |

T7 (weather) and T8 (knowledge base) are only reserved places (`RESERVED_TOOLS`): their interfaces
belong to W-CON-WX and G-KB (TI-E2-T7, TI-E2-T8, CL-E2-16 (1)); they will be added here as tool
definitions only, never in the prompts.

Rules of the tools (the HOW chosen inside GR-4):

- T2 and T5 take the same input. Each planned refuel checkpoint gets a refuel break of the
  Profile's `refuel_duration_min` (as the Planner's refuel breaks, BR-5); a rest break at a planned
  refuel checkpoint is refused (one break per checkpoint, contract 4). Breaks and refuels are only
  at checkpoints strictly inside the route (not the start or the end; BR-2, QDA-34-04), rests only
  at `waypoint`, `fuel_station` and `turnaround` checkpoints, refuels only at `fuel_station`
  checkpoints, each checkpoint once. The departure must be on the question's plan date. T5's
  starting fuel is the question's `start_fuel_pct`: the model cannot change it.
- Times are written `YYYY-MM-DDTHH:MM:00+08:00`. Arrival times and opening times are rounded up
  to the minute, closing times and the civil dusk down to the minute: a rounded value is never
  more favourable to the plan than the computed one.
- Lengths are given in km with three decimals; fuel values are the FuelPlan's one-decimal values.
- A tool input that does not fit its schema or these rules is answered with `is_error` and a fixed
  message that repeats nothing of the input. A failure of the product function on a well-formed
  input is also `is_error` with a fixed message.

Privacy (GR-5, H-2): an output never holds a coordinate, a polyline, a track, a file name, a path,
a trip ID or a ride date or time. The catalog's segment end points, the stations' positions and
the pace table's header (with its trip IDs) are read but never put into an output; the only times
are the question's plan date and times computed for it. `groups.py` checks every output again with
`planner.llm.privacy.outgoing_problem` before it is sent.

Imports (DD-E2-5(3)): `pace.compute_eta`, `sources.fuel.compute_fuel_plan` and the TL types of
`planner.types`; no `validator`, and nothing of `planner.evaluate`, `planner.replan`,
`planner.assemble` (A2 has no deterministic validation or ranking). No `anthropic`. No network, no
file, no environment variable, no log. Synthetic inputs give synthetic outputs; no output of this
module on synthetic data is an E2 result.
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import math
import re
from collections.abc import Mapping
from typing import NamedTuple

from moto_copilot.pace import compute_eta
from moto_copilot.planner.types import DuskInput, RoadEventsInput, StationInputs
from moto_copilot.sources.fuel import compute_fuel_plan

__all__ = [
    "RESERVED_TOOLS",
    "RESTABLE_KINDS",
    "TOOL_NAMES",
    "ToolOutput",
    "Toolbox",
    "output_text",
    "tl_inputs",
]

TOOL_NAMES = ("get_route_catalog", "compute_eta", "get_civil_dusk", "get_fuel_stations", "compute_fuel",
              "get_road_events")
"""GR-4: T1 to T6, in this order."""

RESERVED_TOOLS = ("T7", "T8")
"""GR-4: weather (W-CON-WX) and knowledge base (G-KB); no definition in v1."""

RESTABLE_KINDS = ("waypoint", "fuel_station", "turnaround")
"""The checkpoint kinds after which a break can be arranged (`planner.breaks.RESTABLE_KINDS`)."""

TAIPEI = dt.timezone(dt.timedelta(hours=8))
PLAN_ID = "e2-a2"
PROFILE_EVIDENCE_ID = "EV-PROFILE"
MAX_BREAK_MIN = 600
_DEPARTURE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\+08:00")
_ERROR_INPUT = "the tool input does not fit the tool's input schema"


class ToolOutput(NamedTuple):
    """One tool result: `content` (a JSON object) and `is_error`."""

    content: dict
    is_error: bool


class _InputError(ValueError):
    """A tool input that does not fit; `message` is fixed and repeats nothing of the input."""


# ================================================================ the tool definitions

_NO_INPUT = {"type": "object", "properties": {}, "additionalProperties": False}
_PLAN_INPUT = {
    "type": "object",
    "additionalProperties": False,
    "required": ["departure_at", "rest_breaks", "refuel_checkpoint_ids"],
    "properties": {
        "departure_at": {"type": "string", "description": "出發時刻，YYYY-MM-DDTHH:MM:00+08:00，必須在規劃日期"},
        "rest_breaks": {
            "type": "array",
            "description": "休息：每一項是在某個檢查點之後休息的分鐘數；沒有休息時是空清單",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["checkpoint_id", "duration_min"],
                "properties": {"checkpoint_id": {"type": "string"},
                               "duration_min": {"type": "integer", "minimum": 1, "maximum": MAX_BREAK_MIN}},
            },
        },
        "refuel_checkpoint_ids": {
            "type": "array",
            "description": "計畫加油（加滿）的加油站檢查點代號；每一個另加 Rider Profile 的加油停留",
            "items": {"type": "string"},
        },
    },
}

_DEFINITIONS = (
    {"name": "get_route_catalog",
     "description": "路線目錄摘要：行程型態、各路段的長度（公里）與類別、檢查點的代號、種類、名稱與沿線距離、折返點。",
     "input_schema": _NO_INPUT},
    {"name": "compute_eta",
     "description": "依研究用配速表計算抵達時刻：給出發時刻、休息與計畫加油的檢查點，回傳抵達各檢查點與路線終點的典型時刻與保守估計時刻。",
     "input_schema": _PLAN_INPUT},
    {"name": "get_civil_dusk",
     "description": "規劃日期的民用暮光終；取不到時是 null，並說明原因的類別。",
     "input_schema": _NO_INPUT},
    {"name": "get_fuel_stations",
     "description": "路線上的加油站檢查點：代號、名稱與規劃日期的營業時間；沒有營業時間資料時是 null。",
     "input_schema": _NO_INPUT},
    {"name": "compute_fuel",
     "description": "依 Rider Profile 與題目的出發油量逐段計算油量：給出發時刻、休息與計畫加油的檢查點，回傳抵達各檢查點的剩餘油量、安全保留油量與各計畫加油站的狀態。",
     "input_schema": _PLAN_INPUT},
    {"name": "get_road_events",
     "description": "路況事件：是否有可用的事件來源，以及路線上的封閉或管制事件。",
     "input_schema": _NO_INPUT},
)


# ================================================================ formatting

def _ceil_minute(moment: dt.datetime) -> dt.datetime:
    moment = moment.astimezone(TAIPEI)
    floor = moment.replace(second=0, microsecond=0)
    return floor if floor == moment else floor + dt.timedelta(minutes=1)


def _floor_minute(moment: dt.datetime) -> dt.datetime:
    return moment.astimezone(TAIPEI).replace(second=0, microsecond=0)


def _fmt(moment: dt.datetime | None) -> str | None:
    return None if moment is None else moment.isoformat()


def _km(length_m) -> float:
    return round(float(length_m) / 1000.0, 3)


def _iso(text: str) -> dt.datetime:
    return dt.datetime.fromisoformat(text)


# ================================================================ the frozen inputs

def tl_inputs(bundle: Mapping) -> tuple[DuskInput, StationInputs, RoadEventsInput]:
    """TL-1 to TL-3 of one BK-5 data bundle (already checked by `bank.read_bundle`): the
    civil dusk, the stations with their opening hours (FU-6) and the road events."""
    dusk = bundle["dusk"]
    civil = dusk["civil_dusk"]
    stations = bundle["stations"]
    hours = {}
    for ref, periods in stations["hours"].items():
        hours[ref] = None if periods is None else [(_iso(a), _iso(b)) for a, b in periods]
    road = bundle["road_events"]
    return (DuskInput(None if civil is None else _iso(civil), dusk["unknown_class"], dusk["evidence"]),
            StationInputs(stations["stations"], stations["station_snapshot_version"], hours,
                          stations["evidence"]),
            RoadEventsInput(road["source_available"], [tuple(e) for e in road["events"]], road["evidence"]))


class Toolbox:
    """The tools of one question. `question` is the BK-2 question, `catalog` its frozen route
    catalog record (BK-6: `route`, `route_segments`, `checkpoints`, `station_snapshot_version`),
    `profile` the frozen Rider Profile, `pace_header` and `pace_categories` the research pace
    table, `dusk`, `stations` and `road_events` the TL-1 to TL-3 inputs of the question's data
    bundle. A catalog of another route or trip type is a frozen defect: ValueError."""

    __slots__ = ("_question", "_route", "_segments", "_checkpoints", "_profile", "_pace_header",
                 "_pace_categories", "_dusk", "_stations", "_road_events", "_plan_date")

    def __init__(self, *, question: Mapping, catalog: Mapping, profile: Mapping, pace_header: Mapping,
                 pace_categories, dusk: DuskInput, stations: StationInputs, road_events: RoadEventsInput) -> None:
        if type(dusk) is not DuskInput or type(stations) is not StationInputs or type(road_events) is not RoadEventsInput:
            raise TypeError("Toolbox takes the TL-1 to TL-3 inputs")
        route = catalog["route"]
        if route["route_id"] != question["route_id"] or route["trip_type"] != question["trip_type"]:
            raise ValueError("the route catalog is not the question's route")
        self._question = copy.deepcopy(dict(question))
        self._route = copy.deepcopy(dict(route))
        self._segments = sorted(copy.deepcopy(list(catalog["route_segments"])), key=lambda s: s["seg_index"])
        self._checkpoints = sorted(copy.deepcopy(list(catalog["checkpoints"])),
                                   key=lambda c: int(c["checkpoint_id"].rsplit("-CP", 1)[1]))
        self._profile = copy.deepcopy(dict(profile))
        self._pace_header = copy.deepcopy(dict(pace_header))
        self._pace_categories = copy.deepcopy(list(pace_categories))
        self._dusk, self._stations, self._road_events = dusk, stations, road_events
        self._plan_date = dt.date.fromisoformat(question["plan_date"])

    @staticmethod
    def definitions() -> list[dict]:
        """T1 to T6 (fresh copies), in `TOOL_NAMES` order."""
        return copy.deepcopy(list(_DEFINITIONS))

    def run(self, name, tool_input) -> ToolOutput:
        """One tool call. An unknown tool or an input that does not fit gives `is_error`."""
        handlers = {"get_route_catalog": self._route_catalog, "compute_eta": self._eta,
                    "get_civil_dusk": self._civil_dusk, "get_fuel_stations": self._fuel_stations,
                    "compute_fuel": self._fuel, "get_road_events": self._road}
        if type(name) is not str or name not in handlers:
            return ToolOutput({"error": "there is no tool of that name"}, True)
        if not isinstance(tool_input, dict):
            return ToolOutput({"error": _ERROR_INPUT}, True)
        try:
            return ToolOutput(handlers[name](tool_input), False)
        except _InputError as error:
            return ToolOutput({"error": str(error)}, True)
        except Exception:  # noqa: BLE001 - a product function failed; nothing of it is kept
            return ToolOutput({"error": "the tool could not compute a result for this input"}, True)

    # ------------------------------------------------------------ T1, T3, T4, T6

    @staticmethod
    def _no_input(tool_input: dict) -> None:
        if tool_input:
            raise _InputError(_ERROR_INPUT)

    def _cum_km(self, after_seg_count: int) -> float:
        return 0.0 if after_seg_count == 0 else _km(self._segments[after_seg_count - 1]["cum_length_m"])

    def _route_catalog(self, tool_input: dict) -> dict:
        self._no_input(tool_input)
        turnaround = next((c["checkpoint_id"] for c in self._checkpoints if c["kind"] == "turnaround"), None)
        return {
            "trip_type": self._route["trip_type"],
            "total_length_km": _km(self._route["total_length_m"]),
            "segments": [{"seg_index": s["seg_index"], "length_km": _km(s["length_m"]),
                          "cum_length_km": _km(s["cum_length_m"]), "category": s["seg_category"]}
                         for s in self._segments],
            "checkpoints": [{"checkpoint_id": c["checkpoint_id"], "kind": c["kind"], "name": c["name"],
                             "after_seg_count": c["after_seg_count"], "distance_km": self._cum_km(c["after_seg_count"])}
                            for c in self._checkpoints],
            "turnaround_checkpoint_id": turnaround,
        }

    def _civil_dusk(self, tool_input: dict) -> dict:
        self._no_input(tool_input)
        dusk = self._dusk.civil_dusk
        return {"civil_dusk_at": _fmt(None if dusk is None else _floor_minute(dusk)),
                "unknown_class": self._dusk.unknown_class}

    def _fuel_stations(self, tool_input: dict) -> dict:
        self._no_input(tool_input)
        out = []
        for c in self._checkpoints:
            if c["kind"] != "fuel_station":
                continue
            periods = self._stations.hours.get(c["station_ref"])
            hours = None if periods is None else [
                {"open_at": _fmt(_ceil_minute(a)), "close_at": _fmt(_floor_minute(b))} for a, b in periods]
            out.append({"checkpoint_id": c["checkpoint_id"], "name": c["name"], "opening_hours": hours})
        return {"stations": out}

    def _road(self, tool_input: dict) -> dict:
        self._no_input(tool_input)
        return {"source_available": self._road_events.source_available,
                "events": [{"event_id": e, "kind": k} for e, k in self._road_events.events]}

    # ------------------------------------------------------------ T2, T5

    def _plan_input(self, tool_input: dict) -> tuple[dt.datetime, list[dict], list[str], list[dict]]:
        """The departure, the contract 4 breaks, the planned refuel IDs and the breaks as shown."""
        if set(tool_input) != {"departure_at", "rest_breaks", "refuel_checkpoint_ids"}:
            raise _InputError(_ERROR_INPUT)
        departure_text = tool_input["departure_at"]
        if type(departure_text) is not str or not _DEPARTURE.fullmatch(departure_text):
            raise _InputError("departure_at is not YYYY-MM-DDTHH:MM:00+08:00")
        try:
            departure = _iso(departure_text)
        except ValueError:
            raise _InputError("departure_at is not a valid time") from None
        if departure.date() != self._plan_date:
            raise _InputError("departure_at is not on the plan date")
        rests, refuels = tool_input["rest_breaks"], tool_input["refuel_checkpoint_ids"]
        if type(rests) is not list or type(refuels) is not list:
            raise _InputError(_ERROR_INPUT)
        n = self._route["n_segments"]
        by_id = {c["checkpoint_id"]: c for c in self._checkpoints}
        inside = {cid for cid, c in by_id.items() if 0 < c["after_seg_count"] < n}
        planned: list[str] = []
        for cid in refuels:
            if type(cid) is not str or cid not in by_id:
                raise _InputError("a refuel checkpoint is not a checkpoint of the route")
            if by_id[cid]["kind"] != "fuel_station" or cid not in inside:
                raise _InputError("a refuel checkpoint is not a fuel_station inside the route")
            if cid in planned:
                raise _InputError("a refuel checkpoint is listed twice")
            planned.append(cid)
        minutes: dict[str, tuple[int, str]] = {cid: (self._refuel_minutes(), "refuel") for cid in planned}
        for item in rests:
            if not isinstance(item, dict) or set(item) != {"checkpoint_id", "duration_min"}:
                raise _InputError(_ERROR_INPUT)
            cid, duration = item["checkpoint_id"], item["duration_min"]
            if type(cid) is not str or cid not in by_id:
                raise _InputError("a rest checkpoint is not a checkpoint of the route")
            if by_id[cid]["kind"] not in RESTABLE_KINDS or cid not in inside:
                raise _InputError("a rest is only after a waypoint, fuel_station or turnaround inside the route")
            if type(duration) is not int or not 1 <= duration <= MAX_BREAK_MIN:
                raise _InputError("duration_min is not a whole number of minutes from 1 to 600")
            if cid in minutes:
                raise _InputError("a checkpoint has at most one break; a refuel stop already has its refuel break")
            minutes[cid] = (duration, "rest")
        order = [c["checkpoint_id"] for c in self._checkpoints if c["checkpoint_id"] in minutes]
        breaks = [{"after_checkpoint_id": cid, "duration_s": minutes[cid][0] * 60} for cid in order]
        shown = [{"checkpoint_id": cid, "duration_min": minutes[cid][0], "purpose": minutes[cid][1]}
                 for cid in order]
        return departure, breaks, planned, shown

    def _refuel_minutes(self) -> int:
        value = self._profile["refuel_duration_min"]
        if type(value) is not int or value <= 0:
            raise ValueError("the Profile's refuel_duration_min is not a positive int")
        return value

    def _compute(self, departure: dt.datetime, breaks: list[dict]) -> tuple[dict, list[dict]]:
        return compute_eta(self._route, self._segments, self._checkpoints, self._pace_header,
                           self._pace_categories, plan_id=PLAN_ID, departure_time=departure, breaks=breaks,
                           computed_at=departure)

    def _eta(self, tool_input: dict) -> dict:
        departure, breaks, _, shown = self._plan_input(tool_input)
        header, rows = self._compute(departure, breaks)
        ok = header["status"] == "ok"
        by_index = {r["seg_index"]: r for r in rows}

        def arrival(count: int, field: str) -> str | None:
            if not ok:
                return None
            if count == 0:
                return _fmt(departure)
            return _fmt(_ceil_minute(_iso(by_index[count - 1][field])))

        n = self._route["n_segments"]
        return {
            "status": header["status"],
            "departure_at": _fmt(departure),
            "arrival_end_typ_at": arrival(n, "eta_typ"),
            "arrival_end_safe_at": arrival(n, "eta_safe"),
            "checkpoints": [{"checkpoint_id": c["checkpoint_id"], "kind": c["kind"],
                             "arrival_typ_at": arrival(c["after_seg_count"], "eta_typ"),
                             "arrival_safe_at": arrival(c["after_seg_count"], "eta_safe")}
                            for c in self._checkpoints],
            "breaks": shown,
        }

    def _fuel(self, tool_input: dict) -> dict:
        departure, breaks, planned, shown = self._plan_input(tool_input)
        header, rows = self._compute(departure, breaks)
        evidence = self._stations.evidence
        result = compute_fuel_plan(
            route_segments=self._segments, checkpoints=self._checkpoints, eta_header=header, eta_rows=rows,
            refuel_checkpoint_ids=planned, tank_capacity_l=self._profile["tank_capacity_l"],
            consumption_l_per_100km=self._profile["consumption_l_per_100km"],
            reserve_pct=self._profile["reserve_pct"], start_fuel_pct=self._question["start_fuel_pct"],
            station_hours=self._stations.hours, profile_evidence_id=PROFILE_EVIDENCE_ID,
            station_evidence_id=None if evidence is None else evidence["evidence_id"])
        plan = result.plan
        reserve = plan["reserve_l"]
        return {
            "eta_status": header["status"],
            "tank_capacity_l": plan["tank_capacity_l"],
            "reserve_l": None if reserve is None else math.floor(reserve * 10 + 0.5) / 10,
            "start_fuel_pct": self._question["start_fuel_pct"],
            "checkpoints": [{"checkpoint_id": r["checkpoint_id"], "kind": r["kind"],
                             "fuel_on_arrival_l": r["fuel_on_arrival_l"],
                             "fuel_on_arrival_pct": r["fuel_on_arrival_pct"],
                             "station_status": r["station_status"]} for r in plan["checkpoints"]],
            "below_reserve": list(result.below_reserve),
            "closed": list(result.closed),
            "hours_unknown": list(result.hours_unknown),
            "breaks": shown,
        }


def output_text(content: dict) -> str:
    """The JSON text of a tool output as it is sent in a `tool_result`."""
    return json.dumps(content, ensure_ascii=False, allow_nan=False)
