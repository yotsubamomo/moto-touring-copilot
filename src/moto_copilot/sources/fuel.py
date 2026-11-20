"""Fuel tool: the leg-by-leg fuel computation of one candidate (SPEC-VAL v1 FU-1 to FU-8; DESIGN.md
§4.2 rule 2 items 1 to 7; SPEC-001 4.7).

`compute_fuel_plan` only computes. It does not read a station dataset or parse opening hours: the
caller gives each station's opening intervals for the plan date, already normalised (FU-6; reading
and parsing the station snapshot is G-SRC). It never assumes a full tank.

- FU-1 the list: the route catalog's checkpoints in travel order (the order of the checkpoint
  numbers, SPEC-001 §2), keeping only `start`, the `fuel_station` checkpoints named in
  `refuel_checkpoint_ids`, `turnaround` and `end`. Waypoints and stations without a planned refuel
  are left out. A planned ID that is not a `fuel_station` of this route is an error.
- FU-2 arrival: `start` has none; every other listed checkpoint takes
  `contracts.validate.checkpoint_arrival` (arrival before any break taken there). When the ETA
  status is `unknown` every arrival is null.
- FU-3 fuel used: the distance between two neighbouring listed checkpoints is the sum of
  `length_m` of the segments with `seg_index` in [previous `after_seg_count`, this
  `after_seg_count`) (the catalog polyline, not the route summary's `distance_m`); litres =
  distance / 1000 x `consumption_l_per_100km` / 100.
- FU-4 leg by leg: the starting fuel is `start_fuel_pct` / 100 x `tank_capacity_l`. At each listed
  checkpoint the leg's fuel is taken off first, giving the fuel on arrival. A planned station is
  OPEN when its arrival window [`arrival_typ`, `arrival_safe`] lies inside one opening interval
  (`open <= arrival_typ` and `arrival_safe <= close`), CLOSED when the hours and the arrival are
  known and no interval holds it, and UNKNOWN when the hours are missing or the arrival is unknown.
  OPEN refills to `tank_capacity_l` after the arrival; CLOSED does not refill; after an UNKNOWN
  station the fuel of every later checkpoint is unknown (null), even after a later OPEN station.
  Other kinds are NOT_APPLICABLE.
- FU-5 missing profile: when `tank_capacity_l` or `consumption_l_per_100km` is None, every fuel
  value and `reserve_l` are null and `profile_missing` names what is missing. Nothing is filled in.
- FU-6 `station_hours`: `station_ref` -> a list of `(open, close)` pairs (timezone-aware datetimes,
  `open < close`), or None for no data. An empty list means closed all day; a missing key is the
  same as None.
- FU-7 output: the FuelPlan of SPEC-001 4.7 and, for rule 2, the unrounded results
  `below_reserve` (planned stations, `turnaround` and `end` whose fuel on arrival is below
  `reserve_l`; never `start`), `closed`, `hours_unknown`, `eta_unknown`, `profile_missing`. The
  FuelPlan's `fuel_on_arrival_l` is DF-6 (half up to one decimal place) and `fuel_on_arrival_pct`
  is litres / tank x 100 with DF-4, stored as floats; every comparison uses the unrounded value.
- FU-8: `reserve_pct` is a number with 0 < x < 100, `start_fuel_pct` is 0 to 100, and
  `tank_capacity_l` and `consumption_l_per_100km` are > 0 when given. A bad value is an error, not
  UNKNOWN.

Exactness: every number is taken as the exact value of the int or float given (`Fraction`), so
sums, differences and the reserve comparison carry no rounding error; floats are made only for the
output. Times are compared as exact instants: the whole seconds and the fraction digits as
written, so an SC-1 time with more than six fraction digits is not cut off (as `plan.validate` and
CL-VAL-1 do).

Known behaviour (for G-DOC): a planned station at the start (`after_seg_count = 0`) is reached with
the starting fuel, so a starting fuel below the reserve makes rule 2 FAIL there. The fuel use is
one average for the whole route (DESIGN.md §12). The distance is the length of the catalog
polyline. The fuel on arrival can be negative (the tank would run dry before that checkpoint); it
is reported as computed, not clamped.

Pure function: no file, no network, no log; the inputs are not changed and the output is new.
Malformed input raises TypeError or ValueError with fixed text that contains no value (DD-VAL-3);
no exception chain is kept. Imports: the standard library, `moto_copilot.plan` and
`moto_copilot.contracts.validate.checkpoint_arrival` only (DD-VAL-2).
"""
from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from fractions import Fraction
from typing import NamedTuple, Optional

from ..contracts.validate import checkpoint_arrival
from ..plan import DATETIME_PATTERN, EVIDENCE_ID_PATTERN, fmt_liters, fmt_pct1
from ..plan.schema import CHECKPOINT_ID, CHECKPOINT_KINDS, ROUTE_ID

START = "start"
END = "end"
TURNAROUND = "turnaround"
FUEL_STATION = "fuel_station"
WAYPOINT = "waypoint"

OPEN = "OPEN"
CLOSED = "CLOSED"
UNKNOWN = "UNKNOWN"
NOT_APPLICABLE = "NOT_APPLICABLE"

ETA_OK = "ok"
ETA_UNKNOWN = "unknown"

# FU-5: the names `profile_missing` uses, in this order.
TANK = "tank_capacity_l"
CONSUMPTION = "consumption_l_per_100km"

# FU-7: the kinds whose fuel on arrival is compared with the reserve (`start` is not).
COMPARED_KINDS = (FUEL_STATION, TURNAROUND, END)

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_HUNDRED = Fraction(100)
_THOUSAND = Fraction(1000)


class FuelComputation(NamedTuple):
    """FU-7: the FuelPlan and the unrounded results for rule 2.

    `plan` is the FuelPlan dict of SPEC-001 4.7. `below_reserve`, `closed` and `hours_unknown` are
    checkpoint IDs in travel order: listed checkpoints (planned stations, `turnaround`, `end`)
    whose unrounded fuel on arrival is below the unrounded reserve; planned stations that are
    CLOSED; planned stations without opening-hours data (None or no key in `station_hours`).
    `eta_unknown` is True when the ETA status is `unknown`. `profile_missing` holds
    `tank_capacity_l` and/or `consumption_l_per_100km`, in that order, when they are None.

    The last three fields line up with `plan["checkpoints"]` and are given for checking only (rule
    2 does not read them): `leg_distance_m`, the FU-3 distance from the previous listed checkpoint
    (None for `start`); `leg_fuel_l`, the litres used on that leg (None for `start` or without a
    consumption); `unrounded_fuel_l`, the fuel on arrival before DF-6 (None where the FuelPlan has
    null). They are floats of the exact values."""

    plan: dict
    below_reserve: tuple
    closed: tuple
    hours_unknown: tuple
    eta_unknown: bool
    profile_missing: tuple
    leg_distance_m: tuple
    leg_fuel_l: tuple
    unrounded_fuel_l: tuple


# ================================================================== input checks


def _sequence(value, name: str) -> Sequence:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"{name} must be a list or tuple")
    return value


def _mapping(value, name: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping")
    return value


def _field(record: Mapping, key: str, name: str):
    if key not in record:
        raise ValueError(f"{name} lacks a required field")
    return record[key]


def _int(value, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an int")
    return value


def _exact(value, name: str) -> Fraction:
    """The exact value of a finite int or float; `bool` and other types are errors."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or a float")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return Fraction(value)


def _text(value, name: str) -> str:
    if not isinstance(value, str) or not value:
        raise TypeError(f"{name} must be a non-empty str")
    return value


def _matches(pattern: str, value) -> bool:
    return isinstance(value, str) and re.match(pattern, value) is not None


def _evidence_id(value, name: str) -> str:
    if not _matches(EVIDENCE_ID_PATTERN, value):
        raise ValueError(f"{name} must be an evidence ID")
    return value


# ================================================================== exact instants


def _key_of_datetime(value: datetime) -> tuple[int, str]:
    delta = value - _EPOCH
    return delta.days * 86400 + delta.seconds, f"{delta.microseconds:06d}".rstrip("0")


def _key_of_text(value, name: str) -> tuple[int, str]:
    """An exact, comparable key for an SC-1 datetime string: the whole seconds from the epoch and
    the fraction digits without trailing zeros (string order of two such digit strings is the order
    of the fractions they write). A string that is not SC-1 or not a real date and time is an error,
    raised outside the handler so no exception chain is kept."""
    if not _matches(DATETIME_PATTERN, value):
        raise ValueError(f"{name} must be an SC-1 datetime string")
    try:
        whole = datetime.fromisoformat(value[:19] + "+08:00")
    except ValueError:
        whole = None
    if whole is None:
        raise ValueError(f"{name} is not a real date and time")
    fraction = value[20:-6] if value[19] == "." else ""
    return _key_of_datetime(whole)[0], fraction.rstrip("0")


def _aware(value, name: str) -> datetime:
    if not isinstance(value, datetime):
        raise TypeError(f"{name} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must have a timezone")
    return value


# ================================================================== the route catalog


class _Checkpoint(NamedTuple):
    checkpoint_id: str
    number: int
    kind: str
    count: int
    station_ref: Optional[str]


def _route_lengths(route_segments) -> tuple[str, list[Fraction]]:
    """The route's ID and the exact `length_m` by `seg_index` 0..n-1 (each exactly once)."""
    rows = _sequence(route_segments, "route_segments")
    if not rows:
        raise ValueError("route_segments must not be empty")
    route_id = None
    lengths: dict[int, Fraction] = {}
    for row in rows:
        row = _mapping(row, "route_segments item")
        rid = _field(row, "route_id", "route_segments item")
        if not _matches(ROUTE_ID["pattern"], rid):
            raise ValueError("route_segments item has no valid route_id")
        if route_id is None:
            route_id = rid
        elif rid != route_id:
            raise ValueError("route_segments must all be of one route")
        index = _int(_field(row, "seg_index", "route_segments item"), "seg_index")
        if index in lengths:
            raise ValueError("route_segments repeat a seg_index")
        length = _exact(_field(row, "length_m", "route_segments item"), "length_m")
        if length <= 0:
            raise ValueError("length_m must be greater than 0")
        lengths[index] = length
    if sorted(lengths) != list(range(len(lengths))):
        raise ValueError("route_segments must hold seg_index 0..n-1 exactly once")
    return route_id, [lengths[i] for i in range(len(lengths))]


def _route_checkpoints(checkpoints, route_id: str, n: int) -> list[_Checkpoint]:
    """The route's checkpoints in travel order (checkpoint number), checked: one `start` first at 0,
    one `end` last at n, at most one `turnaround` strictly inside, `after_seg_count` never going
    back, and a `station_ref` exactly on the `fuel_station` checkpoints."""
    rows = _sequence(checkpoints, "checkpoints")
    out: list[_Checkpoint] = []
    seen_ids, seen_numbers = set(), set()
    for row in rows:
        row = _mapping(row, "checkpoints item")
        cid = _field(row, "checkpoint_id", "checkpoints item")
        if not _matches(CHECKPOINT_ID["pattern"], cid):
            raise ValueError("checkpoints item has no valid checkpoint_id")
        prefix, number = cid.rsplit("-CP", 1)
        if _field(row, "route_id", "checkpoints item") != route_id or prefix != route_id:
            raise ValueError("checkpoints must all be of the route of route_segments")
        if cid in seen_ids or int(number) in seen_numbers:
            raise ValueError("checkpoints repeat a checkpoint number")
        seen_ids.add(cid)
        seen_numbers.add(int(number))
        kind = _field(row, "kind", "checkpoints item")
        if not isinstance(kind, str) or kind not in CHECKPOINT_KINDS:
            raise ValueError("checkpoints item has no valid kind")
        count = _int(_field(row, "after_seg_count", "checkpoints item"), "after_seg_count")
        if not 0 <= count <= n:
            raise ValueError("after_seg_count is outside 0..n")
        ref = _field(row, "station_ref", "checkpoints item")
        if kind == FUEL_STATION:
            ref = _text(ref, "station_ref of a fuel_station")
        elif ref is not None:
            raise ValueError("only a fuel_station has a station_ref")
        out.append(_Checkpoint(cid, int(number), kind, count, ref))
    out.sort(key=lambda cp: cp.number)
    kinds = [cp.kind for cp in out]
    if kinds.count(START) != 1 or kinds.count(END) != 1 or kinds.count(TURNAROUND) > 1:
        raise ValueError("checkpoints need one start, one end and at most one turnaround")
    if out[0].kind != START or out[0].count != 0 or out[-1].kind != END or out[-1].count != n:
        raise ValueError("the start must come first at 0 and the end last at n")
    for cp in out:
        if cp.kind == TURNAROUND and not 0 < cp.count < n:
            raise ValueError("the turnaround must lie strictly inside the route")
    for earlier, later in zip(out, out[1:]):
        if later.count < earlier.count:
            raise ValueError("after_seg_count must not go back in travel order")
    return out


def _planned(refuel_checkpoint_ids, route: list[_Checkpoint]) -> set[str]:
    """FU-1: the planned stations; each must be a `fuel_station` of this route, named once."""
    ids = _sequence(refuel_checkpoint_ids, "refuel_checkpoint_ids")
    stations = {cp.checkpoint_id for cp in route if cp.kind == FUEL_STATION}
    out: set[str] = set()
    for cid in ids:
        if not isinstance(cid, str):
            raise TypeError("refuel_checkpoint_ids must hold str only")
        if cid not in stations:
            raise ValueError("refuel_checkpoint_ids holds a checkpoint that is not a fuel_station "
                             "of this route")
        if cid in out:
            raise ValueError("refuel_checkpoint_ids must not repeat an ID")
        out.add(cid)
    return out


# ================================================================== the ETA


def _eta(eta_header, eta_rows, route_id: str) -> tuple[Mapping, Sequence, bool]:
    header = _mapping(eta_header, "eta_header")
    rows = _sequence(eta_rows, "eta_rows")
    _text(_field(header, "plan_id", "eta_header"), "eta_header plan_id")
    if _field(header, "route_id", "eta_header") != route_id:
        raise ValueError("eta_header is not of the route of route_segments")
    status = _field(header, "status", "eta_header")
    if not isinstance(status, str) or status not in (ETA_OK, ETA_UNKNOWN):
        raise ValueError("eta_header status must be ok or unknown")
    _key_of_text(_field(header, "departure_time", "eta_header"), "eta_header departure_time")
    for row in rows:  # checkpoint_arrival reads plan_id and seg_index of every row it passes
        row = _mapping(row, "eta_rows item")
        _field(row, "plan_id", "eta_rows item")
        _int(_field(row, "seg_index", "eta_rows item"), "eta_rows seg_index")
        _field(row, "eta_typ", "eta_rows item")
        _field(row, "eta_safe", "eta_rows item")
    return header, rows, status == ETA_UNKNOWN


def _arrival(header: Mapping, rows: Sequence, cp: _Checkpoint) -> tuple[str, str]:
    """FU-2 through `checkpoint_arrival`, after making sure the row it reads exists exactly once
    and holds two SC-1 times with `eta_typ <= eta_safe`."""
    if cp.count > 0:
        matching = [r for r in rows
                    if r["plan_id"] == header["plan_id"] and r["seg_index"] == cp.count - 1]
        if len(matching) != 1:
            raise ValueError("eta_rows must hold the row of each listed checkpoint exactly once")
    typ, safe = checkpoint_arrival(header, rows, {"after_seg_count": cp.count})
    if _key_of_text(typ, "eta_typ") > _key_of_text(safe, "eta_safe"):
        raise ValueError("eta_typ must not be later than eta_safe")
    return typ, safe


# ================================================================== opening hours


def _hours(station_hours) -> dict[str, Optional[list[tuple]]]:
    """FU-6: every entry checked; the intervals as exact instant keys."""
    hours = _mapping(station_hours, "station_hours")
    out: dict[str, Optional[list[tuple]]] = {}
    for ref, intervals in hours.items():
        if not isinstance(ref, str) or not ref:
            raise TypeError("station_hours keys must be non-empty str")
        if intervals is None:
            out[ref] = None
            continue
        pairs = []
        for pair in _sequence(intervals, "station_hours intervals"):
            pair = _sequence(pair, "an opening interval")
            if len(pair) != 2:
                raise ValueError("an opening interval must be an (open, close) pair")
            opens = _key_of_datetime(_aware(pair[0], "open"))
            closes = _key_of_datetime(_aware(pair[1], "close"))
            if not opens < closes:
                raise ValueError("an opening interval must open before it closes")
            pairs.append((opens, closes))
        out[ref] = pairs
    return out


def _station_status(intervals, arrival) -> str:
    """FU-4: OPEN, CLOSED or UNKNOWN for a planned station."""
    if intervals is None or arrival is None:
        return UNKNOWN
    typ = _key_of_text(arrival[0], "eta_typ")
    safe = _key_of_text(arrival[1], "eta_safe")
    if any(opens <= typ and safe <= closes for opens, closes in intervals):
        return OPEN
    return CLOSED


# ================================================================== output values


def _float(value: Fraction) -> float:
    try:
        out = float(value)
    except OverflowError:
        out = math.inf
    if not math.isfinite(out):
        raise ValueError("a fuel value is too large to be written")
    return out


def _one_decimal(value: Fraction, fmt) -> float:
    """DF-6 (`fmt_liters`) or DF-4 (`fmt_pct1`) of the value, stored as a float."""
    try:
        text = fmt(_float(value))
    except ValueError:
        text = None  # raised below, outside the handler, so no exception chain is kept
    if text is None:
        raise ValueError("a fuel value is too large to be written")
    return float(text)


# ================================================================== FU-1 to FU-8


def compute_fuel_plan(*, route_segments, checkpoints, eta_header, eta_rows, refuel_checkpoint_ids,
                      tank_capacity_l, consumption_l_per_100km, reserve_pct, start_fuel_pct,
                      station_hours, profile_evidence_id, station_evidence_id) -> FuelComputation:
    """FU-1 to FU-8: the fuel plan of one candidate.

    `route_segments` and `checkpoints` are the route catalog records (contract 2) of one route;
    `eta_header` and `eta_rows` are the ETA output (contract 4) of the candidate on that route.
    `refuel_checkpoint_ids` lists the planned stations (`fuel_station` checkpoints of the route).
    `tank_capacity_l` and `consumption_l_per_100km` come from the Rider Profile and may be None;
    `reserve_pct` (0 < x < 100) and `start_fuel_pct` (0 to 100) are required numbers.
    `station_hours` is FU-6. `profile_evidence_id` is the Rider Profile's evidence ID;
    `station_evidence_id` is the station data's evidence ID (it may be None only when no planned
    station has opening-hours data)."""
    route_id, lengths = _route_lengths(route_segments)
    route = _route_checkpoints(checkpoints, route_id, len(lengths))
    planned = _planned(refuel_checkpoint_ids, route)
    header, rows, eta_unknown = _eta(eta_header, eta_rows, route_id)

    tank = None if tank_capacity_l is None else _exact(tank_capacity_l, "tank_capacity_l")
    consumption = (None if consumption_l_per_100km is None
                   else _exact(consumption_l_per_100km, "consumption_l_per_100km"))
    reserve = _exact(reserve_pct, "reserve_pct")
    start_pct = _exact(start_fuel_pct, "start_fuel_pct")
    if tank is not None and tank <= 0:
        raise ValueError("tank_capacity_l must be greater than 0")
    if consumption is not None and consumption <= 0:
        raise ValueError("consumption_l_per_100km must be greater than 0")
    if not 0 < reserve < 100:
        raise ValueError("reserve_pct must be greater than 0 and less than 100")
    if not 0 <= start_pct <= 100:
        raise ValueError("start_fuel_pct must be 0 to 100")
    hours = _hours(station_hours)
    _evidence_id(profile_evidence_id, "profile_evidence_id")
    if station_evidence_id is not None:
        _evidence_id(station_evidence_id, "station_evidence_id")

    profile_missing = tuple(name for name, value in ((TANK, tank), (CONSUMPTION, consumption))
                            if value is None)
    complete = not profile_missing
    reserve_l = tank * reserve / _HUNDRED if complete else None
    fuel = start_pct / _HUNDRED * tank if complete else None  # None: unknown from here on

    listed = [cp for cp in route
              if cp.kind in (START, TURNAROUND, END) or cp.checkpoint_id in planned]
    rows_out, below, closed, hours_unknown = [], [], [], []
    distances, legs, unrounded = [], [], []
    previous = 0
    for cp in listed:
        if cp.kind == START:
            arrival, distance, used = None, None, None
        else:
            arrival = None if eta_unknown else _arrival(header, rows, cp)
            distance = sum(lengths[previous:cp.count], Fraction(0))
            used = None if consumption is None else distance / _THOUSAND * consumption / _HUNDRED
            if fuel is not None:
                fuel -= used
        previous = cp.count
        on_arrival = fuel

        status, evidence = NOT_APPLICABLE, None
        if cp.kind == FUEL_STATION:
            intervals = hours.get(cp.station_ref)
            status = _station_status(intervals, arrival)
            if intervals is None:
                hours_unknown.append(cp.checkpoint_id)
            else:
                if station_evidence_id is None:
                    raise ValueError("station_evidence_id is needed when a planned station has "
                                     "opening-hours data")
                evidence = station_evidence_id
            if status == CLOSED:
                closed.append(cp.checkpoint_id)
        if on_arrival is not None and cp.kind in COMPARED_KINDS and on_arrival < reserve_l:
            below.append(cp.checkpoint_id)
        if fuel is not None:
            if status == OPEN:
                fuel = tank
            elif status == UNKNOWN:
                fuel = None

        rows_out.append({
            "checkpoint_id": cp.checkpoint_id,
            "kind": cp.kind,
            "arrival_typ": None if arrival is None else arrival[0],
            "arrival_safe": None if arrival is None else arrival[1],
            "fuel_on_arrival_pct": (None if on_arrival is None
                                    else _one_decimal(on_arrival / tank * _HUNDRED, fmt_pct1)),
            "fuel_on_arrival_l": None if on_arrival is None else _one_decimal(on_arrival, fmt_liters),
            "refuel_planned": cp.kind == FUEL_STATION,
            "station_status": status,
            "station_evidence_id": evidence,
        })
        distances.append(None if distance is None else _float(distance))
        legs.append(None if used is None else _float(used))
        unrounded.append(None if on_arrival is None else _float(on_arrival))

    plan = {
        "reserve_pct": reserve_pct,
        "reserve_l": None if reserve_l is None else _float(reserve_l),
        "tank_capacity_l": tank_capacity_l,
        "consumption_l_per_100km": consumption_l_per_100km,
        "profile_evidence_id": profile_evidence_id,
        "checkpoints": rows_out,
    }
    return FuelComputation(plan, tuple(below), tuple(closed), tuple(hours_unknown), eta_unknown,
                           profile_missing, tuple(distances), tuple(legs), tuple(unrounded))
