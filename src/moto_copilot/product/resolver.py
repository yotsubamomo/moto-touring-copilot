"""The product's route resolver (SPEC-CONF DD-CONF-7, W-PLN-RREQ; CONF-2).

`ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None,
clock=None)` is the
`PlanContext.resolve_route` of the formal entry: `(route_request, data_mode) -> ResolvedRoute |
RouteFailure` (PD-INJ). The run (`planner.run._resolve`) turns any exception of it into the route
error `routing_unavailable` and keeps nothing of it (DD-PLN-5).

1. Target route GPX (`target_gpx_ref` is not None): the bytes with that SHA-256 come from
   `gpx_holder` (none -> `target_gpx_invalid`), then `get_route(TargetGpxRequest(trip_type,
   data=bytes, turnaround_km=target_gpx_turnaround_km))`; its route error (with its case) is
   returned as it is; a route is `ResolvedRoute(route, None, None)`. The data mode does not matter.
2. Places of the vocabulary: every `ref_id` of `origin`, `destination` and `via`, and the non-null
   `entry_ref_id`, must be in the vocabulary and in the anchors; otherwise `routing_unavailable`,
   and nothing is guessed or looked up (`get_route` is not called). The places are the ones UN-1
   can give from the vocabulary: the origin and every via is a `landmark`; the destination is a
   `landmark` without an entry, or a `road` with one of its own entries (SPEC-001 7.11 item 2: the
   entry's anchor stands for the road in the request). Each place's `kind` must be its option's.
   CL-CONF-1: the origin (only the origin) may also be the Profile's start anchor given at
   construction (`start_anchor=`, a `PlaceOption` of kind `start_anchor` whose code is not a
   vocabulary code): the place's `kind` is `start_anchor`, its `ref_id` is that code, its
   `entry_ref_id` is null and the anchors hold that code; its name is not compared (it is not part
   of `request_key`). Any other use of a start anchor (none given, another code, no anchor, another
   `kind`, as the destination or a via) gives `routing_unavailable`. The definitions given to
   `request_key` hold only the referred codes, each `{"lat", "lon"}` as given (CL-R1-2, CL-CONF-2).
3. `data_mode == "snapshot"`: `get_route(EngineRouteRequest(...), store=store,
   snapshot_mode=True)`; its route error (for example `snapshot_missing`) is returned as it is.
4. `data_mode == "live"` (DD-CONF-17, CL-CONF-16 to CL-CONF-19): without an engine
   (`engine=None`), `routing_unavailable`. With one (a `routing.ValhallaClient`; anything else is
   refused at construction), `get_route(EngineRouteRequest(..., positions=...), store=store,
   client=engine, now=now)` in normal mode: a snapshot of the same request from the last 30 days is
   reused without a request, otherwise the engine is asked once per direction and the new snapshot is
   kept in the store. Its route error is returned as it is; Snapshot Mode is never used instead.
   The positions (CL-CONF-17) are the origin, the vias in order and the destination, each
   `{"ref_id", "role", "lat", "lon"}` with the anchor's values as given and the role `origin`, `via`
   or `destination`; a road destination is sent as its entry (the road's own anchor is only a
   definition of `request_key`). A round trip's return is the outbound list reversed, each place
   keeping its role. The start anchor is accepted as the origin by the rules of (2) (CL-CONF-18).
   `now` is `clock()` when a clock is given (called only here, after the places are checked, at
   most once per call; its value is not checked), otherwise None (CL-CONF-19).
5. Waypoints (WP-1): `{"outbound": [{"name", "lat", "lon"} of each via in order]}`, and for a
   round trip `"return"`, the same list reversed. The result is `ResolvedRoute(route,
   store.load(route.snapshot_id), waypoints)`. No turnaround is inferred here: the stored route
   decides it.

Errors of the snapshot store (`SnapshotIntegrityError`, ...) are not caught here. Nothing here
writes a file itself or opens a network connection itself: only `get_route` writes a new snapshot
to the store and only the given engine sends requests, both in `live` with an engine. Nothing here
reads an environment variable or logs. The `repr`s show counts only; error messages hold no coordinate,
name, code or path.

`GpxHolder` keeps the bytes of one target route GPX in memory only (DD-CONF-8): at most one, keyed
by its SHA-256, until it is replaced or cleared.
"""
from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping
from types import MappingProxyType

from ..planner.profile import PlaceOption, PlaceVocabulary
from ..planner.types import ResolvedRoute
from ..routing import (
    ROUTING_UNAVAILABLE,
    TARGET_GPX_INVALID,
    EngineRouteRequest,
    RouteFailure,
    SnapshotStore,
    TargetGpxRequest,
    ValhallaClient,
    get_route,
)

__all__ = ["DATA_MODES", "GpxHolder", "ProductResolver"]

DATA_MODES = ("snapshot", "live")
_TRIP_TYPES = ("one_way", "round_trip")
_DIRECTIONS = {"one_way": ("outbound",), "round_trip": ("outbound", "return")}


class GpxHolder:
    """DD-CONF-8: the bytes of one target route GPX, in memory only, keyed by their SHA-256.

    `put` keeps the given bytes and drops the ones held before; `get(ref)` gives them back only
    for the same SHA-256 (checked again on each read); `clear` drops them. Nothing is written."""

    __slots__ = ("_ref", "_data")

    def __init__(self) -> None:
        self._ref: str | None = None
        self._data: bytes | None = None

    def put(self, data: bytes) -> str:
        """Hold `data` (it replaces what was held) and return its SHA-256 (64 lowercase hex)."""
        if type(data) is not bytes:
            raise TypeError("GpxHolder.put takes bytes")
        ref = hashlib.sha256(data).hexdigest()
        self._ref, self._data = ref, data
        return ref

    def get(self, ref) -> bytes | None:
        """The held bytes when `ref` is their SHA-256, otherwise None."""
        held, data = self._ref, self._data
        if type(ref) is not str or held is None or type(data) is not bytes or ref != held:
            return None
        if hashlib.sha256(data).hexdigest() != held:
            return None
        return data

    def clear(self) -> None:
        self._ref, self._data = None, None

    @property
    def held(self) -> int:
        """How many GPX files are held: 0 or 1."""
        return 0 if self._ref is None else 1

    def __repr__(self) -> str:
        return f"GpxHolder(held={self.held})"


def _coordinate(value, limit: float) -> bool:
    if type(value) not in (int, float):
        return False
    return math.isfinite(value) and -limit <= value <= limit


def _checked_anchors(anchors) -> MappingProxyType:
    """The anchors as `{ref_id: (lat, lon)}`, each kept as given (no conversion, so the
    fingerprints of `request_key` are those of the anchor file's values)."""
    if not isinstance(anchors, Mapping):
        raise TypeError("ProductResolver anchors must map ref_id to {lat, lon}")
    checked = {}
    for ref_id, definition in anchors.items():
        if type(ref_id) is not str or ref_id == "":
            raise ValueError("every anchor ref_id must be a non-empty string")
        if not isinstance(definition, Mapping) or set(definition) != {"lat", "lon"}:
            raise ValueError("every anchor must have exactly lat and lon")
        lat, lon = definition["lat"], definition["lon"]
        if not _coordinate(lat, 90.0) or not _coordinate(lon, 180.0):
            raise ValueError("every anchor needs a finite lat in -90..90 and lon in -180..180")
        checked[ref_id] = (lat, lon)
    return MappingProxyType(checked)


def _checked_start_anchor(start_anchor, vocabulary: PlaceVocabulary) -> str | None:
    """CL-CONF-1: the code of the Profile's start anchor, or None. Its code must not be a
    vocabulary code (options and road entries; CL-PLN-13 (3))."""
    if start_anchor is None:
        return None
    if type(start_anchor) is not PlaceOption:
        raise TypeError("ProductResolver start_anchor must be a PlaceOption or None")
    ref_id, kind = start_anchor.ref_id, start_anchor.kind
    if kind != "start_anchor":
        raise ValueError("ProductResolver start_anchor must have kind start_anchor")
    if type(ref_id) is not str or ref_id == "":
        raise ValueError("ProductResolver start_anchor needs a non-empty ref_id")
    if ref_id in vocabulary.all_ref_ids():
        raise ValueError("ProductResolver start_anchor ref_id is also a vocabulary ref_id")
    return ref_id


class ProductResolver:
    """DD-CONF-7: the formal entry's `resolve_route` (see the module docstring)."""

    __slots__ = ("_store", "_anchors", "_vocabulary", "_holder", "_start_ref", "_engine", "_clock")

    def __init__(self, store: SnapshotStore, anchors: Mapping[str, Mapping],
                 vocabulary: PlaceVocabulary, gpx_holder: GpxHolder, engine=None, *,
                 start_anchor: PlaceOption | None = None, clock=None) -> None:
        if not isinstance(store, SnapshotStore):
            raise TypeError("ProductResolver needs a routing.SnapshotStore")
        if type(vocabulary) is not PlaceVocabulary:
            raise TypeError("ProductResolver needs a PlaceVocabulary")
        if type(gpx_holder) is not GpxHolder:
            raise TypeError("ProductResolver needs a GpxHolder")
        if engine is not None and not isinstance(engine, ValhallaClient):
            raise ValueError("ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)")
        if clock is not None and not callable(clock):
            raise TypeError("ProductResolver clock must be callable or None")
        self._engine = engine
        self._clock = clock
        self._start_ref = _checked_start_anchor(start_anchor, vocabulary)
        self._store = store
        self._anchors = _checked_anchors(anchors)
        self._vocabulary = vocabulary
        self._holder = gpx_holder

    def __repr__(self) -> str:
        return (f"ProductResolver(anchors={len(self._anchors)}, "
                f"places={len(self._vocabulary.options)}, held_gpx={self._holder.held}, "
                f"start_anchor={0 if self._start_ref is None else 1})")

    # ---------------------------------------------------------------- the entry

    def __call__(self, route_request: Mapping, data_mode: str) -> ResolvedRoute | RouteFailure:
        if type(data_mode) is not str or data_mode not in DATA_MODES:
            raise ValueError("data_mode must be snapshot or live")
        if not isinstance(route_request, Mapping):
            raise TypeError("route_request must be a mapping")
        trip_type = route_request.get("trip_type")
        if type(trip_type) is not str or trip_type not in _TRIP_TYPES:
            return RouteFailure(ROUTING_UNAVAILABLE)
        gpx_ref = route_request.get("target_gpx_ref")
        if gpx_ref is not None:
            return self._target_gpx(trip_type, gpx_ref, route_request.get("target_gpx_turnaround_km"))

        places = self._places(route_request)
        if places is None:
            return RouteFailure(ROUTING_UNAVAILABLE)
        origin, destination, via, definitions, via_names, sent = places
        if data_mode == "snapshot":
            request = EngineRouteRequest(trip_type=trip_type, origin=origin, destination=destination,
                                         via=via, definitions=definitions)
            route = get_route(request, store=self._store, snapshot_mode=True)
        else:  # "live" (DD-CONF-7 (4), DD-CONF-17)
            if self._engine is None:
                return RouteFailure(ROUTING_UNAVAILABLE)
            now = self._clock() if self._clock is not None else None
            request = EngineRouteRequest(trip_type=trip_type, origin=origin, destination=destination,
                                         via=via, definitions=definitions,
                                         positions=self._positions(trip_type, sent))
            route = get_route(request, store=self._store, client=self._engine, now=now)
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, self._store.load(route.snapshot_id),
                             self._waypoints(trip_type, via_names))

    # ---------------------------------------------------------------- (1) the target route GPX

    def _target_gpx(self, trip_type: str, gpx_ref, turnaround_km) -> ResolvedRoute | RouteFailure:
        data = self._holder.get(gpx_ref)
        if data is None:
            return RouteFailure(TARGET_GPX_INVALID)
        route = get_route(TargetGpxRequest(trip_type, data=data, turnaround_km=turnaround_km))
        if isinstance(route, RouteFailure):
            return route
        return ResolvedRoute(route, None, None)

    # ---------------------------------------------------------------- (2) the places

    def _place(self, place, kinds: tuple[str, ...]):
        """(the request's place for `request_key`, its codes, its name), or None when it is not a
        usable place of the vocabulary with anchors."""
        if not isinstance(place, Mapping):
            return None
        ref_id, entry = place.get("ref_id"), place.get("entry_ref_id")
        option = self._vocabulary.get(ref_id)
        if option is None or option.kind not in kinds or place.get("kind") != option.kind:
            return None
        if option.kind == "road":
            if type(entry) is not str or option.entry_name(entry) is None:
                return None
            codes = (ref_id, entry)
        else:
            if entry is not None:
                return None
            codes = (ref_id,)
        if any(code not in self._anchors for code in codes):
            return None
        return {"ref_id": ref_id, "entry_ref_id": entry}, codes, option.name

    def _start(self, place):
        """CL-CONF-1: the origin as the start anchor given at construction, or None."""
        if self._start_ref is None or not isinstance(place, Mapping):
            return None
        ref_id = place.get("ref_id")
        if place.get("kind") != "start_anchor" or type(ref_id) is not str:
            return None
        if ref_id != self._start_ref or place.get("entry_ref_id") is not None:
            return None
        if ref_id not in self._anchors:
            return None
        return {"ref_id": ref_id, "entry_ref_id": None}, (ref_id,), None

    def _places(self, route_request: Mapping):
        raw_origin = route_request.get("origin")
        if isinstance(raw_origin, Mapping) and raw_origin.get("kind") == "start_anchor":
            origin = self._start(raw_origin)
        else:
            origin = self._place(raw_origin, ("landmark",))
        destination = self._place(route_request.get("destination"), ("landmark", "road"))
        raw_via = route_request.get("via")
        if origin is None or destination is None or not isinstance(raw_via, (list, tuple)):
            return None
        via = [self._place(p, ("landmark",)) for p in raw_via]
        if any(v is None for v in via):
            return None
        definitions = {}
        for _, codes, _ in (origin, destination, *via):
            for code in codes:
                lat, lon = self._anchors[code]
                definitions[code] = {"lat": lat, "lon": lon}
        sent = ([(origin[1][-1], "origin")] + [(v[1][-1], "via") for v in via]
                + [(destination[1][-1], "destination")])
        return (origin[0], destination[0], [v[0] for v in via], definitions,
                [(v[2], v[1][0]) for v in via], sent)

    # ---------------------------------------------------------------- (4) CL-CONF-17

    def _positions(self, trip_type: str, sent: list) -> dict:
        """The request positions of each direction: the code sent for each place (a road's entry)
        with its role and its anchor's values as given; the return is the outbound reversed."""
        outbound = []
        for code, role in sent:
            lat, lon = self._anchors[code]
            outbound.append({"ref_id": code, "role": role, "lat": lat, "lon": lon})
        positions = {"outbound": outbound}
        if "return" in _DIRECTIONS[trip_type]:
            positions["return"] = [dict(p) for p in reversed(outbound)]
        return positions

    # ---------------------------------------------------------------- (5) WP-1

    def _waypoints(self, trip_type: str, via_names: list) -> dict:
        outbound = []
        for name, code in via_names:
            lat, lon = self._anchors[code]
            outbound.append({"name": name, "lat": lat, "lon": lon})
        waypoints = {"outbound": outbound}
        if "return" in _DIRECTIONS[trip_type]:
            waypoints["return"] = [dict(w) for w in reversed(outbound)]
        return waypoints
