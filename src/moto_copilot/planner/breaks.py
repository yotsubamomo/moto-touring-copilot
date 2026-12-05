"""Mapping and arranging breaks (SPEC-PLN v1 BR-1 to BR-5, AR-1 to AR-3; SPEC-001 4.1 rules 5
to 7, 7.11 item 9; PLN-2).

After the route is adopted, `map_rider_breaks` maps every rider-requested break (the
`BreakRequest`s of `planner.understand`) to a checkpoint of the route catalog (BR-1), refuses a
break that lands on the start or the end (BR-2, TI-RTE-PLN-2: `BreakBlocked` with
TX-BREAK-ENDPOINT; the break is never moved to another checkpoint), merges two breaks on one
checkpoint (BR-3) and gives each `purpose = rest` (BR-4). `refuel_breaks` gives each refuel stop
its refuel break (BR-5). `arrange_round0` composes round 0 (AR-1, AR-2): the rider's breaks and
the refuel breaks first, then the default breaks of the Profile only when `rest_policy = default`
and the rider has no break. Default breaks are composed only here, for round 0; later rounds
change the arrangement only through the replanning changes (AR-3, RP-*).

A rider-requested break is never dropped here: it is in the result, or the whole call returns
`BreakBlocked`, or it raises. A route catalog that does not match the route request (the number of
`waypoint` checkpoints, the turnaround) raises `BreakArrangementError`, an internal error the
caller reports as an evaluation failure (TX-STEP 「路線目錄的準備」). Default breaks that cannot be
placed are not placed and are not an error (7.11 item 9); with an ETA of `status = unknown` the
accumulating walk of AR-2 places none.

Breaks are BreakArrangement dicts (SPEC-001 4.1) in the travel order of their checkpoints. Inputs
are read, never changed. Errors are TypeError or ValueError with a fixed message that never
contains a value, and carry no chained exception (DD-CON-2). In memory only (DD-PLN-4).
"""
from __future__ import annotations

import math
from collections.abc import Sequence

from ..plan import texts
from ..plan.schema import CHECKPOINT_KINDS, REST_POLICIES
from .types import BreakBlocked, BreakRequest
from .understand import TURNAROUND

__all__ = [
    "RESTABLE_KINDS",
    "BreakArrangementError",
    "arrange_round0",
    "map_rider_breaks",
    "refuel_breaks",
]

RESTABLE_KINDS = ("waypoint", "fuel_station", "turnaround")
"""Checkpoint kinds after which a break can be arranged (also not at position 0 or n)."""

_TRIP_TYPES = ("one_way", "round_trip")
_RIDER_ORIGINS = ("free_text", "clarification")
_REFUEL_BREAK_ORIGINS = ("replan", "free_text", "clarification")


class BreakArrangementError(ValueError):
    """BR-1: the route catalog does not fit the route request. `reason` is a fixed code."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"the route catalog does not fit the route request: {reason}")
        self.reason = reason


# ================================================================ the route catalog records

class _Catalog:
    """The parts of the contract 2 records this module reads, checked once."""

    def __init__(self, route, checkpoints) -> None:
        if type(route) is not dict:
            raise TypeError("route must be a dict (contract 2 route record)")
        route_id, n, trip_type = route.get("route_id"), route.get("n_segments"), route.get("trip_type")
        if type(route_id) is not str or not route_id:
            raise ValueError("route.route_id must be a non-empty str")
        if type(n) is not int or n < 1:
            raise ValueError("route.n_segments must be an int of at least 1")
        if type(trip_type) is not str or trip_type not in _TRIP_TYPES:
            raise ValueError("route.trip_type must be one_way or round_trip")
        if type(checkpoints) not in (list, tuple):
            raise TypeError("checkpoints must be a list or a tuple of dicts")
        records, seen, last = [], set(), 0
        for cp in checkpoints:
            if type(cp) is not dict:
                raise TypeError("checkpoints items must be dicts")
            cid, kind, pos = cp.get("checkpoint_id"), cp.get("kind"), cp.get("after_seg_count")
            if type(cid) is not str or not cid.startswith(route_id + "-") or cid in seen:
                raise ValueError("checkpoint_id values must be unique and start with the route_id")
            if cp.get("route_id") != route_id:
                raise ValueError("every checkpoint must belong to the route")
            if type(kind) is not str or kind not in CHECKPOINT_KINDS:
                raise ValueError("checkpoint kind is not a contract 2 kind")
            if type(pos) is not int or not 0 <= pos <= n or pos < last:
                raise ValueError("checkpoint after_seg_count must be 0 to n_segments, in travel order")
            seen.add(cid)
            last = pos
            records.append((cid, kind, pos))
        self.route_id, self.n, self.trip_type = route_id, n, trip_type
        self.records = tuple(records)
        self.order = {cid: i for i, (cid, _, _) in enumerate(records)}
        self.kind = {cid: kind for cid, kind, _ in records}
        self.position = {cid: pos for cid, _, pos in records}

    def restable(self, cid: str) -> bool:
        return self.kind[cid] in RESTABLE_KINDS and 0 < self.position[cid] < self.n

    def sorted(self, arrangement: dict[str, dict]) -> tuple[dict, ...]:
        return tuple(arrangement[cid] for cid in sorted(arrangement, key=self.order.__getitem__))


def _legs(catalog: _Catalog):
    """BR-1: (outbound waypoints, return waypoints, turnaround) in travel order, split at the
    `turnaround` checkpoint. A one-way route is all outbound and has no turnaround."""
    turnarounds = [i for i, (_, kind, _) in enumerate(catalog.records) if kind == "turnaround"]
    if catalog.trip_type == "one_way":
        if turnarounds:
            raise BreakArrangementError("turnaround_on_one_way")
        return [c for c, k, _ in catalog.records if k == "waypoint"], [], None
    if len(turnarounds) != 1:
        raise BreakArrangementError("turnaround_count")
    t = turnarounds[0]
    outbound = [c for c, k, _ in catalog.records[:t] if k == "waypoint"]
    back = [c for c, k, _ in catalog.records[t + 1:] if k == "waypoint"]
    return outbound, back, catalog.records[t][0]


# ================================================================ BR-1 to BR-4

def map_rider_breaks(break_requests: Sequence[BreakRequest], route_request: dict, route: dict,
                     checkpoints: Sequence[dict]) -> tuple[dict, ...] | BreakBlocked:
    """BR-1 to BR-4. `break_requests` are `planner.understand.Understood.break_requests`;
    `route_request` the RouteRequest that was resolved (its `via` codes must be distinct);
    `route` and `checkpoints` the route catalog's records (contract 2, checkpoints in travel
    order).

    The k-th outbound `waypoint` checkpoint is `via[k]`; the k-th return one is the k-th of `via`
    reversed (WP-1, CN-2, CN-3). A break at a waypoint of a round trip goes to the checkpoint of
    its `direction`; a break at the turnaround to the `turnaround` checkpoint. The category is the
    request's `place_kind` (R-34-4); a request whose category and place do not agree is an
    internal error (ValueError) and is never mapped elsewhere. Any mapped
    checkpoint at position 0 or n makes the result `BreakBlocked` with one TX-BREAK-ENDPOINT per
    such break (BR-2). Two breaks on one checkpoint become one (BR-3): the lengths add up, and the
    origin is `free_text` when either is."""
    catalog = _Catalog(route, checkpoints)
    if type(route_request) is not dict or type(route_request.get("via")) is not list:
        raise TypeError("route_request must be a RouteRequest dict")
    if route_request.get("trip_type") != catalog.trip_type:
        raise BreakArrangementError("trip_type")
    via_refs = []
    for place in route_request["via"]:
        if type(place) is not dict or type(place.get("ref_id")) is not str:
            raise TypeError("route_request.via items must be PlaceRef dicts")
        via_refs.append(place["ref_id"])
    if len(set(via_refs)) != len(via_refs):
        raise ValueError("route_request.via codes must be distinct (CL-PLN-13)")
    if type(break_requests) not in (list, tuple):
        raise TypeError("break_requests must be a list or a tuple")
    outbound, back, turnaround = _legs(catalog)
    if len(outbound) != len(via_refs) or (catalog.trip_type == "round_trip"
                                          and len(back) != len(via_refs)):
        raise BreakArrangementError("waypoint_count")

    mapped: list[tuple[str, BreakRequest]] = []
    endpoint_messages: list[str] = []
    for br in break_requests:
        if type(br) is not BreakRequest:
            raise TypeError("break_requests items must be BreakRequest")
        if br.duration_s is None:
            raise ValueError("a BreakRequest without a length cannot be mapped")
        if br.place_kind == "turnaround":  # by the kept category, never by the string (R-34-4)
            if turnaround is None:
                raise BreakArrangementError("turnaround_on_one_way")
            if br.place != TURNAROUND:
                raise ValueError("a turnaround BreakRequest must have the place turnaround")
            cid = turnaround
        elif br.place_kind == "via":
            if br.place == TURNAROUND or via_refs.count(br.place) != 1:
                raise ValueError("a via BreakRequest place must be one via code of the route request")
            k = via_refs.index(br.place)
            if catalog.trip_type == "one_way":
                cid = outbound[k]
            elif br.direction == "outbound":
                cid = outbound[k]
            elif br.direction == "return":
                cid = back[len(via_refs) - 1 - k]
            else:
                raise ValueError("a BreakRequest at a waypoint of a round trip needs a direction")
        else:
            raise ValueError("a BreakRequest has no place category")
        if not 0 < catalog.position[cid] < catalog.n:  # BR-2: never moved elsewhere
            endpoint_messages.append(texts.TX_BREAK_ENDPOINT.format(source_text=br.source_text))
            continue
        mapped.append((cid, br))
    if endpoint_messages:
        return BreakBlocked(tuple(endpoint_messages))
    merged: dict[str, dict] = {}
    for cid, br in mapped:  # BR-3, BR-4
        if cid in merged:
            entry = merged[cid]
            entry["duration_s"] += br.duration_s
            if br.origin == "free_text":
                entry["origin"] = "free_text"
        else:
            merged[cid] = {"after_checkpoint_id": cid, "duration_s": br.duration_s,
                           "purpose": "rest", "origin": br.origin}
    return catalog.sorted(merged)


# ================================================================ BR-5

def _refuel_breaks(catalog: _Catalog, refuel_stops, refuel_duration_min) -> dict[str, dict]:
    if type(refuel_duration_min) is not int or refuel_duration_min <= 0:
        raise ValueError("refuel_duration_min must be an int greater than 0")
    if type(refuel_stops) not in (list, tuple):
        raise TypeError("refuel_stops must be a list or a tuple of RefuelStop dicts")
    out: dict[str, dict] = {}
    for stop in refuel_stops:
        if type(stop) is not dict or set(stop) != {"checkpoint_id", "origin"}:
            raise TypeError("refuel_stops items must be RefuelStop dicts")
        cid, origin = stop["checkpoint_id"], stop["origin"]
        if type(cid) is not str or catalog.kind.get(cid) != "fuel_station" or cid in out:
            raise ValueError("a refuel stop must be one fuel_station checkpoint of the route")
        if not catalog.restable(cid):
            raise ValueError("a refuel stop's break cannot be at the start or the end (contract 4)")
        if type(origin) is not str or origin not in _REFUEL_BREAK_ORIGINS:
            # `planner` is a RefuelStop origin but not a BreakArrangement origin (SPEC-001 4.1);
            # v1 has no first-plan refuel stops (W-PLN-ACQ).
            raise ValueError("this refuel stop origin has no BreakArrangement origin")
        out[cid] = {"after_checkpoint_id": cid, "duration_s": refuel_duration_min * 60,
                    "purpose": "refuel", "origin": origin}
    return out


def refuel_breaks(refuel_stops: Sequence[dict], route: dict, checkpoints: Sequence[dict],
                  refuel_duration_min: int) -> tuple[dict, ...]:
    """BR-5: one `purpose = refuel` break of `refuel_duration_min * 60` seconds per refuel stop,
    with the refuel stop's `origin`, in travel order."""
    catalog = _Catalog(route, checkpoints)
    return catalog.sorted(_refuel_breaks(catalog, refuel_stops, refuel_duration_min))


# ================================================================ AR-1, AR-2

def _segment_times(catalog: _Catalog, eta_header, eta_segments) -> list[float] | None:
    """AR-2: t_k = typ_seg_time_s + stop_allow_s from one ETA computed without breaks; None when
    its `status` is `unknown` (nothing can be accumulated)."""
    if type(eta_header) is not dict:
        raise TypeError("eta_header must be a dict (contract 4 ETA header)")
    if eta_header.get("route_id") != catalog.route_id:
        raise ValueError("the ETA is not for this route")
    if eta_header.get("breaks") != []:
        raise ValueError("the ETA for the default breaks must be computed without breaks")
    status = eta_header.get("status")
    if status not in ("ok", "unknown"):
        raise ValueError("the ETA status must be ok or unknown")
    if type(eta_segments) not in (list, tuple) or len(eta_segments) != catalog.n:
        raise ValueError("the ETA must have one row per route segment")
    times = []
    for k, row in enumerate(eta_segments):
        if type(row) is not dict or row.get("seg_index") != k:
            raise ValueError("the ETA rows must be in seg_index order")
        if status == "unknown":
            continue
        typ, stop = row.get("typ_seg_time_s"), row.get("stop_allow_s")
        if not (type(typ) in (int, float) and math.isfinite(typ) and typ > 0):
            raise ValueError("an ETA row has no usable typ_seg_time_s")
        if not (type(stop) in (int, float) and math.isfinite(stop) and stop >= 0):
            raise ValueError("an ETA row has no usable stop_allow_s")
        times.append(typ + stop)
    return None if status == "unknown" else times


def _check_rider_breaks(catalog: _Catalog, rider_breaks) -> dict[str, dict]:
    if type(rider_breaks) not in (list, tuple):
        raise TypeError("rider_breaks must be the result of map_rider_breaks")
    out: dict[str, dict] = {}
    for b in rider_breaks:
        if type(b) is not dict or set(b) != {"after_checkpoint_id", "duration_s", "purpose", "origin"}:
            raise TypeError("rider_breaks items must be BreakArrangement dicts")
        cid = b["after_checkpoint_id"]
        if type(cid) is not str or cid not in catalog.kind or cid in out:
            raise ValueError("a rider break must be on one checkpoint of the route")
        if catalog.kind[cid] not in ("waypoint", "turnaround") or not catalog.restable(cid):
            raise ValueError("a rider break must be after a waypoint or the turnaround, not an end")
        if type(b["duration_s"]) is not int or b["duration_s"] <= 0:
            raise ValueError("a rider break must have a duration_s greater than 0")
        if b["purpose"] != "rest" or b["origin"] not in _RIDER_ORIGINS:
            raise ValueError("a rider break has purpose rest and origin free_text or clarification")
        out[cid] = dict(b)
    return out


def arrange_round0(*, rider_breaks: Sequence[dict], refuel_stops: Sequence[dict], route: dict,
                   checkpoints: Sequence[dict], rest_policy: str,
                   default_break_interval_min: int | None, default_break_duration_min: int | None,
                   refuel_duration_min: int, eta_header: dict,
                   eta_segments: Sequence[dict]) -> tuple[dict, ...]:
    """AR-1, AR-2: the breaks of round 0, in travel order.

    (1) `rider_breaks` (from `map_rider_breaks`) and the refuel breaks of `refuel_stops` (BR-5;
    empty on the first plan in v1, W-PLN-ACQ). (2) Only when `rest_policy = default` and there is
    no rider break: on a round trip one `rider_profile` break of the default length at the
    turnaround, unless it already has a break. (3) Then AR-2's walk: with t_k from the break-free
    ETA (`eta_header`, `eta_segments`), add t_k segment by segment; once the sum reaches the
    interval a break is pending; at each position k + 1 strictly between 0 and n, if a breakable
    checkpoint there already has a break the sum is reset; otherwise a pending break goes after
    the first breakable checkpoint there (travel order) and the sum is reset. With an ETA of
    `status = unknown` the walk places nothing. When the defaults apply and a setting is None,
    ValueError (CQ-7 asks for it before this point)."""
    catalog = _Catalog(route, checkpoints)
    if type(rest_policy) is not str or rest_policy not in REST_POLICIES:
        raise ValueError("rest_policy must be default or none")
    for name, value in (("default_break_interval_min", default_break_interval_min),
                        ("default_break_duration_min", default_break_duration_min)):
        if value is not None and (type(value) is not int or value <= 0):
            raise ValueError(f"{name} must be an int greater than 0 or None")
    times = _segment_times(catalog, eta_header, eta_segments)
    arrangement = _check_rider_breaks(catalog, rider_breaks)
    has_rider_break = bool(arrangement)
    for cid, b in _refuel_breaks(catalog, refuel_stops, refuel_duration_min).items():
        if cid in arrangement:
            raise ValueError("a checkpoint has at most one break (contract 4)")
        arrangement[cid] = b
    if rest_policy != "default" or has_rider_break:
        return catalog.sorted(arrangement)
    if default_break_interval_min is None or default_break_duration_min is None:
        raise ValueError("the default break settings are missing (CQ-7 asks for them)")
    duration_s = default_break_duration_min * 60

    def default_break(cid: str) -> dict:
        return {"after_checkpoint_id": cid, "duration_s": duration_s, "purpose": "rest",
                "origin": "rider_profile"}

    if catalog.trip_type == "round_trip":  # AR-1 (2)
        _, _, turnaround = _legs(catalog)
        if turnaround not in arrangement and catalog.restable(turnaround):
            arrangement[turnaround] = default_break(turnaround)
    if times is None:  # AR-2: status unknown, nothing to accumulate
        return catalog.sorted(arrangement)
    interval_s = default_break_interval_min * 60
    acc, pending = 0.0, False
    for k, t_k in enumerate(times):
        acc += t_k
        if acc >= interval_s:
            pending = True
        here = [cid for cid, kind, pos in catalog.records
                if pos == k + 1 and catalog.restable(cid)]
        if not here:
            continue
        if any(cid in arrangement for cid in here):
            acc, pending = 0.0, False
        elif pending:
            arrangement[here[0]] = default_break(here[0])
            acc, pending = 0.0, False
    return catalog.sorted(arrangement)
