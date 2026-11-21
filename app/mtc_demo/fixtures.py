"""The synthetic world of the demo entry point (SPEC-APP v1 DM-1 to DM-3; APP-1).

Everything here is invented (DM-1, E-3):

- Positions are made by formula as x metres east and y metres north of 0 deg N, 0 deg E (open
  ocean, the same way as the routing tests), so no coordinate here is a place anyone rides. Every
  latitude and longitude is far below 1 degree.
- Every place name, road name and station name starts with 「示範」. The codes (`DEMO-...`), the
  trip codes (`T901` to `T909`, made by formula), the pace values, the times, the station hours,
  the dusk and the evidence are invented. Nothing is taken from `data/`, from a GPX file or from
  `experiments/`, and nothing here imports the tests.
- Every injected evidence row is `source_type = "simulated"` with `simulated = true` (DM-3).

The only file this package writes is the route snapshot store of DM-2: `snapshot_store()` makes one
temporary directory per process with `tempfile.mkdtemp(prefix="mtc-demo-")` and stores the
synthetic snapshots there through `routing.SnapshotStore`; an empty store (for the
`snapshot_missing` case) is a subdirectory of the same directory. Nothing is written in the
repository or in `data/`. The directory is removed when the process ends.

`demo_rule3(...)` is the demo's synthetic rule 3: it is NOT an implementation of rule 3 (rule 3 is
W-VAL-R3). It returns a fixed PASS, FAIL or UNKNOWN RuleResult, or raises for one given candidate
departure time, only so that the demo can show how the program handles these results.
"""
from __future__ import annotations

import atexit
import hashlib
import math
import shutil
import tempfile
import threading
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from types import MappingProxyType

from moto_copilot.pace import build_pace_table
from moto_copilot.plan import guidance, reason_code_entry
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary, RiderProfile
from moto_copilot.planner.types import (
    DuskInput,
    PaceInputs,
    ResolvedRoute,
    RoadEventsInput,
    Rule3Input,
    StationInputs,
)
from moto_copilot.routing import (
    FREEWAY_CHECK_METHOD,
    EngineRouteRequest,
    RouteFailure,
    SnapshotStore,
    TargetGpxRequest,
    build_snapshot,
    get_route,
    request_key,
    routing_params,
)

__all__ = [
    "DEFINITIONS",
    "DEMO_DAY",
    "PLUS8",
    "PROFILE",
    "VOCABULARY",
    "DemoResolver",
    "PaceWorld",
    "demo_rule3",
    "dusk_input",
    "evidence_row",
    "gpx_bytes",
    "pace_world",
    "road_events_input",
    "snapshot_store",
    "station_inputs",
]

PLUS8 = timezone(timedelta(hours=8))
DEMO_DAY = date(2026, 11, 22)
SNAPSHOT_FETCHED_AT = "2026-11-20T09:00:00+08:00"
PACE_BUILT_AT = datetime(2026, 11, 20, 9, 0, tzinfo=PLUS8)
EARTH_RADIUS_M = 6_371_000.0
GPX11 = "http://www.topografix.com/GPX/1/1"


# ================================================================ the synthetic geometry (DM-1)

def _xy(x_m: float, y_m: float) -> tuple[float, float]:
    """(lat, lon) x metres east and y metres north of 0 deg N, 0 deg E."""
    return math.degrees(y_m / EARTH_RADIUS_M), math.degrees(x_m / EARTH_RADIUS_M)


def _wiggle(x: float) -> float:
    """y of the outbound shape: straight for x < 1000, then sine waves of 8 m and 25 m amplitude."""
    amplitude = 0.0 if x < 1000 else (8.0 if x < 2000 else 25.0)
    return amplitude * math.sin(2 * math.pi * x / 250.0)


OUT = tuple(_xy(x, _wiggle(x)) for x in range(0, 3001, 10))              # 3000 m east
BACK = tuple(_xy(3000 - x, 140.0) for x in range(0, 3026, 25))           # west along y = 140
GPX_BACK = tuple(_xy(3000 - x, _wiggle(3000 - x) + 10.0) for x in range(0, 3001, 10))


def _haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def _length_m(points) -> float:
    return sum(_haversine_m(a, b) for a, b in zip(points, points[1:]))


def _encode6(points) -> str:
    """A Valhalla polyline (six decimal places) of the synthetic points (the product only decodes)."""
    out, plat, plon = [], 0, 0
    for lat, lon in points:
        ilat, ilon = round(lat * 1e6), round(lon * 1e6)
        for delta in (ilat - plat, ilon - plon):
            value = ~(delta << 1) if delta < 0 else delta << 1
            while value >= 0x20:
                out.append(chr((0x20 | (value & 0x1F)) + 63))
                value >>= 5
            out.append(chr(value + 63))
        plat, plon = ilat, ilon
    return "".join(out)


def _at(x_m: float, y_m: float) -> dict:
    lat, lon = _xy(x_m, y_m)
    return {"lat": lat, "lon": lon}


# ================================================================ places, Profile, stations (DM-3)

ANCHOR = PlaceOption("DEMO-ANCHOR", "start_anchor", "示範出發點")
ORIGIN = PlaceOption("DEMO-ORIGIN", "landmark", "示範車站")
VIA = PlaceOption("DEMO-VIA", "landmark", "示範山莊")
DEST = PlaceOption("DEMO-DEST", "landmark", "示範山頂")
VOCABULARY = PlaceVocabulary((ORIGIN, VIA, DEST))

# The coordinate definitions of the codes (they make the routing request key; never sent to the
# Planner). The start anchor is at the same synthetic point as 示範車站.
DEFINITIONS = MappingProxyType({
    "DEMO-ANCHOR": MappingProxyType(_at(0, 0)),
    "DEMO-ORIGIN": MappingProxyType(_at(0, 0)),
    "DEMO-VIA": MappingProxyType(_at(1500, 0)),
    "DEMO-DEST": MappingProxyType(_at(3000, 0)),
})

PROFILE = RiderProfile(version="demo-profile-1", tank_capacity_l=12.0, consumption_l_per_100km=3.5,
                       reserve_pct=20, refuel_duration_min=10, default_break_interval_min=90,
                       default_break_duration_min=15, start_anchor=ANCHOR)

STATION_SNAPSHOT_VERSION = "demo-station-snapshot-1"
# One station near both legs, one near the outbound leg only.
_STATIONS = (
    {"station_ref": "DEMO-ST-A", "name": "示範加油站甲", **_at(2400, 75), "on_freeway": False},
    {"station_ref": "DEMO-ST-B", "name": "示範加油站乙", **_at(700, -100), "on_freeway": False},
)
# A station record that a route catalog cannot use (the PreparationFailed case).
_BROKEN_STATIONS = ({"station_ref": "DEMO-ST-BROKEN"},)


def evidence_row(evidence_id: str) -> dict:
    """An injected evidence row of the demo (DM-3): always simulated."""
    return {"evidence_id": evidence_id, "source": "示範用的合成資料", "source_type": "simulated",
            "fetched_at": None, "snapshot_at": None, "built_at": None, "version": "demo-1",
            "coverage": "示範用的合成涵蓋範圍", "simulated": True}


def _day(h: int, m: int = 0) -> datetime:
    return datetime.combine(DEMO_DAY, time(h, m), tzinfo=PLUS8)


def station_inputs(kind: str) -> StationInputs:
    """`normal`: the two synthetic stations open all day on the demo day; `broken`: a station
    record that a route catalog cannot use."""
    if kind == "broken":
        return StationInputs(_BROKEN_STATIONS, STATION_SNAPSHOT_VERSION, {},
                             evidence_row("EV-STATION"))
    if kind != "normal":
        raise ValueError("unknown demo station kind")
    hours = {s["station_ref"]: [(_day(0), _day(23, 59))] for s in _STATIONS}
    return StationInputs(_STATIONS, STATION_SNAPSHOT_VERSION, hours, evidence_row("EV-STATION"))


def dusk_input() -> DuskInput:
    return DuskInput(_day(17, 20), None, evidence_row("EV-DUSK"))


def road_events_input(source_available: bool) -> RoadEventsInput:
    """With a source: no event on the route (rule 4 can pass); without: no source (UNKNOWN)."""
    if source_available:
        return RoadEventsInput(True, (), evidence_row("EV-ROAD"))
    return RoadEventsInput(False, (), None)


# ================================================================ the demo's synthetic rule 3 (DM-3)

_RULE3_REASON = {
    "pass": ("R3_NO_ALERT_IN_RANGE", None, "示範用的合成規則 3 結果：沒有高降雨機率的時段。"),
    "fail": ("R3_ALERT_IN_RANGE", None, "示範用的合成規則 3 結果：有高降雨機率的時段。"),
    "unknown": ("R3_FORECAST_UNAVAILABLE", "SOURCE_ERROR", "示範用的合成規則 3 結果：沒有可用的預報。"),
}


class DemoRule3Failure(RuntimeError):
    """The demo's synthetic rule 3 failed on purpose (the `evaluation_failed` case)."""


@dataclass(frozen=True, slots=True)
class _DemoRule3:
    """The demo's synthetic rule 3 (DM-3); not an implementation of rule 3. Stateless: the same
    object can be used by several plans."""

    kind: str
    raise_at: str | None

    def __call__(self, context) -> dict:
        if self.raise_at is not None and context.eta_header.get("departure_time", "")[11:16] == self.raise_at:
            raise DemoRule3Failure("the demo's synthetic rule 3 failed on purpose")
        code, reason_class, reason = _RULE3_REASON[self.kind]
        entry = reason_code_entry(code)
        return {"rule_id": 3, "result": entry.result, "reason_class": reason_class,
                "reason_code": code, "reason": reason, "evidence_ids": ["EV-FORECAST"],
                "manual_check_guidance": None if reason_class is None else guidance(3, reason_class)}


def demo_rule3(kind: str = "pass", raise_at: str | None = None) -> Rule3Input:
    """The demo's synthetic rule 3 input: `kind` is `pass`, `fail` or `unknown`; `raise_at`
    ("HH:MM") makes it raise for the candidate departing at that time."""
    if kind not in _RULE3_REASON:
        raise ValueError("unknown demo rule 3 kind")
    if raise_at is not None and (type(raise_at) is not str or len(raise_at) != 5):
        raise ValueError("raise_at must be HH:MM")
    return Rule3Input(_DemoRule3(kind, raise_at), evidence_row("EV-FORECAST"))


# ================================================================ the pace tables (DM-3)

@dataclass(frozen=True, slots=True)
class _Point:
    lat: float
    lon: float


# deg/km of the six 1 km segments of each trip. `loo` and `far`: the k-th trip (k = 0, 1, ...) has
# these values plus k. `default`: three trips whose values make only one C3 segment, so C3 has
# fewer than `min_segments` segments and no speed; no demo route has a C3 segment.
_CURVATURES = (5, 200, 500, 40, 260, 650)
_THIN_CURVATURES = ((5, 100, 903, 40, 300, 903), (6, 101, 903, 41, 301, 903),
                    (7, 102, 950, 42, 302, 903))
_MOVING_S = {"C1": 50.0, "C2": 72.0, "C3": 100.0}
_INGEST_VERSION = "ingest-b1-1"
_INGEST_SCHEME = "curv-spike0-80-250"


def _category(curvature: float) -> str:
    return "C1" if curvature < 80 else ("C2" if curvature < 250 else "C3")


def _derived_rows(curvatures: tuple[tuple[int, ...], ...]) -> list[dict]:
    """A synthetic derived segment table: six 1 km segments per trip, values by formula; the k-th
    trip is `T9` followed by k + 1 in two digits."""
    rows = []
    for t, values in enumerate(curvatures):
        trip_id = f"T9{t + 1:02d}"
        for seg_index, value in enumerate(values):
            curvature = float(value)
            category = _category(curvature)
            rows.append({"trip_id": trip_id, "seg_index": seg_index, "trip_role": "pace", "route_id": None,
                         "length_m": 1000.0, "moving_time_s": _MOVING_S[category] + seg_index + t,
                         "stopped_time_s": 6.0, "short_stop_time_s": 6.0 if seg_index % 2 else 0.0,
                         "curvature_deg_per_km": curvature, "seg_category": category, "quality": "ok",
                         "category_scheme": _INGEST_SCHEME, "ingest_version": _INGEST_VERSION})
    return rows


def _far_track(k: int) -> tuple[_Point, ...]:
    """A synthetic track 2 km or more north of every demo route (near nothing)."""
    return tuple(_Point(*_xy(x, 2000.0 + 100.0 * k)) for x in range(0, 3001, 40))


@dataclass(frozen=True, slots=True, repr=False)
class PaceWorld:
    """One synthetic pace table: the derived rows, the header and categories, and the tracks."""

    rows: tuple
    inputs: PaceInputs

    def __repr__(self) -> str:
        return f"PaceWorld(n_trips={len(self.inputs.header['trip_ids'])})"


_PACE_KINDS = ("loo", "default", "far")
_PACE_VERSIONS = {"loo": "user-91", "default": "user-92", "far": "user-93"}   # synthetic numbers


def _build_pace(kind: str) -> PaceWorld:
    """`loo`: nine trips (`margin_basis = loo_rule`), the first one along the outbound shape;
    `default`: three trips (fewer than 8 counted folds, so `margin_basis = default`; C3 has one
    segment, fewer than `min_segments`, so the Profile summary shows a category without enough
    segments); `far`: the
    nine trips with every track far from every route (the ridden share is 0)."""
    if kind == "default":
        curvatures = _THIN_CURVATURES
    else:
        curvatures = tuple(tuple(v + t for v in _CURVATURES) for t in range(9))
    trip_ids = tuple(f"T9{t + 1:02d}" for t in range(len(curvatures)))
    rows = _derived_rows(curvatures)
    header, categories = build_pace_table(rows, list(trip_ids), pace_version=_PACE_VERSIONS[kind],
                                          min_segments=2, built_at=PACE_BUILT_AT)
    tracks = {trip_id: _far_track(k) for k, trip_id in enumerate(trip_ids)}
    if kind != "far":
        tracks[trip_ids[0]] = tuple(_Point(lat, lon) for lat, lon in OUT)
    frozen_rows = tuple(MappingProxyType(dict(r)) for r in rows)
    return PaceWorld(frozen_rows, PaceInputs(header, categories, tracks))


# ================================================================ the snapshots (DM-2)

ROAD_NAMES = ("示範公路一號", "示範公路二號")


def _leg(direction: str, points, stops: tuple[str, ...]) -> dict:
    roles = ["origin"] + ["via"] * (len(stops) - 2) + ["destination"]
    if direction == "return":
        roles = ["destination"] + ["via"] * (len(stops) - 2) + ["origin"]
    return {
        "direction": direction,
        "request": {"locations": [{"ref_id": code, "role": role, **dict(DEFINITIONS[code])}
                                  for code, role in zip(stops, roles)], **routing_params()},
        "shape": _encode6(points),
        "distance_m": round(_length_m(points)),
        "engine_time_s": round(_length_m(points) / 10.0),
        "road_names": list(ROAD_NAMES),
        "warnings": [],
        "has_highway": False,
        "freeway_check": "pass",
        "freeway_check_method": FREEWAY_CHECK_METHOD,
        "endpoint_offset_m": {"start": 0.0, "end": 0.0},
        "via_offset_m": [0.0] * (len(stops) - 2),
        "fetched_at": SNAPSHOT_FETCHED_AT,
    }


def _place(option: PlaceOption) -> dict:
    return {"kind": option.kind, "ref_id": option.ref_id, "name": option.name, "entry_ref_id": None}


def _snapshot(trip_type: str, origin: PlaceOption) -> dict:
    stops = (origin.ref_id, VIA.ref_id, DEST.ref_id)
    legs = [_leg("outbound", OUT, stops)]
    if trip_type == "round_trip":
        legs.append(_leg("return", BACK, tuple(reversed(stops))))
    key = request_key(trip_type=trip_type, origin=_place(origin), destination=_place(DEST),
                      via=[_place(VIA)], routing_params=routing_params(),
                      definitions={k: dict(v) for k, v in DEFINITIONS.items()})
    return build_snapshot(request_key=key, trip_type=trip_type, routing_params=routing_params(),
                          engine_name="demo-synthetic-engine", engine_version="demo-1",
                          map_data_date=None, legs=legs)


# The synthetic routes that have a stored snapshot (DM-2).
_SNAPSHOT_ROUTES = (("round_trip", ORIGIN), ("round_trip", ANCHOR), ("one_way", ORIGIN))

_LOCK = threading.Lock()
_STATE: dict = {}


def _remove_directory(path: str) -> None:
    shutil.rmtree(path, ignore_errors=True)


def snapshot_store(present: bool = True) -> SnapshotStore:
    """DM-2: the store of the synthetic snapshots (made once per process), or the empty store."""
    with _LOCK:
        if "root" not in _STATE:
            root = tempfile.mkdtemp(prefix="mtc-demo-")
            atexit.register(_remove_directory, root)
            store = SnapshotStore(root)
            for trip_type, origin in _SNAPSHOT_ROUTES:
                store.put(_snapshot(trip_type, origin))
            empty = Path(root) / "empty"
            empty.mkdir()
            _STATE["root"] = root
            _STATE["store"] = store
            _STATE["empty"] = SnapshotStore(empty)
        return _STATE["store"] if present else _STATE["empty"]


def store_root() -> str | None:
    """The temporary directory of DM-2 once it is made (for the tests), or None."""
    with _LOCK:
        return _STATE.get("root")


def pace_world(kind: str) -> PaceWorld:
    """The synthetic pace table of `kind` (`loo`, `default` or `far`), built once per process."""
    if kind not in _PACE_KINDS:
        raise ValueError("unknown demo pace kind")
    with _LOCK:
        key = "pace:" + kind
        if key not in _STATE:
            _STATE[key] = _build_pace(kind)
        return _STATE[key]


# ================================================================ the target route GPX (DM-4 (15))

def _gpx(points) -> bytes:
    body = "".join(f'<trkpt lat="{lat!r}" lon="{lon!r}"/>' for lat, lon in points)
    return (f'<?xml version="1.0"?><gpx xmlns="{GPX11}" version="1.1"><trk><trkseg>{body}'
            f'</trkseg></trk></gpx>').encode("utf-8")


_GPX = {"out_and_back": _gpx(OUT + GPX_BACK)}
GPX_LABELS = {"out_and_back": "示範目標路線（合成）"}


def gpx_bytes(key: str) -> bytes:
    if key not in _GPX:
        raise ValueError("unknown demo target GPX")
    return _GPX[key]


def gpx_ref(key: str) -> str:
    return hashlib.sha256(gpx_bytes(key)).hexdigest()


# ================================================================ the resolver (PD-INJ)

class DemoResolver:
    """The demo's route resolver: a `routing` route only from the synthetic snapshots in Snapshot
    Mode (never the routing engine), or the case's synthetic target GPX bytes. A request for
    anything else is a route error code; nothing is guessed."""

    __slots__ = ("_store", "_gpx")

    def __init__(self, store: SnapshotStore, gpx_key: str | None) -> None:
        self._store = store
        self._gpx = gpx_key

    def __call__(self, route_request, data_mode):
        if data_mode != "snapshot":                      # FI-7: the demo never asks a routing service
            return RouteFailure("routing_unavailable")
        trip_type = route_request.get("trip_type")
        ref = route_request.get("target_gpx_ref")
        if ref is not None:
            if self._gpx is None or ref != gpx_ref(self._gpx):
                return RouteFailure("routing_unavailable")
            route = get_route(TargetGpxRequest(trip_type, data=gpx_bytes(self._gpx),
                                               turnaround_km=route_request.get("target_gpx_turnaround_km")))
            if isinstance(route, RouteFailure):
                return route
            return ResolvedRoute(route, None, None)
        origin, destination, via = (route_request.get("origin"), route_request.get("destination"),
                                    route_request.get("via"))
        places = [origin, destination] + list(via or [])
        if not all(isinstance(p, dict) and p.get("ref_id") in DEFINITIONS and p.get("entry_ref_id") is None
                   for p in places):
            return RouteFailure("routing_unavailable")
        request = EngineRouteRequest(trip_type=trip_type, origin=origin, destination=destination,
                                     via=list(via), definitions={k: dict(v) for k, v in DEFINITIONS.items()})
        route = get_route(request, store=self._store, snapshot_mode=True)
        if isinstance(route, RouteFailure):
            return route
        outbound = [{"name": p["name"], **dict(DEFINITIONS[p["ref_id"]])} for p in via]
        waypoints = {"outbound": outbound}
        if trip_type == "round_trip":
            waypoints["return"] = list(reversed(outbound))
        return ResolvedRoute(route, self._store.load(route.snapshot_id), waypoints)

    def __repr__(self) -> str:
        return "DemoResolver()"
