"""CONF-2 (SPEC-CONF v1 section 6.2; DD-CONF-7): the product's route resolver
`moto_copilot.product.resolver` (`ProductResolver`, `GpxHolder`).

Everything is synthetic (section 6.0, H-2):
- AC(1) to AC(6), AC(8): the anchors are invented points near 10 deg N, 20 deg E (open sea, far
  from Taiwan), built here by formula; the places are `合成...` names with `SYN-CONF-*` codes; the
  routes are synthetic engine replies (the engine double of tests/test_routing_engine.py) adopted
  and stored once with `routing.get_route` in a `SnapshotStore` in pytest's tmp_path, with 2030
  times. Target route GPX files are bytes generated here; no `.gpx` file is written or tracked.
- AC(7) runs `planner.run.start_plan` in the existing synthetic PLN-6 world of
  tests/test_integration_pln.py (positions within 1 degree of 0 deg N, 0 deg E, the DM-1 range of
  section 6.0; its own synthetic pace table, stations and dates), with a vocabulary of `合成...`
  names and a scripted Planner (`LlmPlanner` over a scripted transport). These results show what
  the program does with these synthetic inputs and scripted replies only; they are not the
  language model's behaviour and not results on real ride data.

No test opens a network connection (every socket use fails), reads the environment, makes an
Anthropic client or spends anything.
"""
from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import io
import math
import os
import socket
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import test_integration_pln as integ
import test_integration_rte as rte
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot.planner.profile import PlaceOption, PlaceVocabulary
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import ResolvedRoute
from moto_copilot.product import resolver as R
from moto_copilot.product.resolver import GpxHolder, ProductResolver
from moto_copilot.routing import (
    AdoptedRoute,
    EngineRouteRequest,
    RouteFailure,
    SnapshotIntegrityError,
    SnapshotStore,
    TargetGpxRequest,
    get_route,
    request_key,
    routing_params,
)

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PRODUCT_DIR = SRC / "moto_copilot" / "product"
TAIPEI = timezone(timedelta(hours=8))
STORED_AT = datetime(2030, 1, 5, 9, 0, tzinfo=TAIPEI)
SECRET = "SECRET-CONF2 24.1234, 120.5678 C:\\rider\\home.gpx 合成住家"


# ================================================================ E-4: no network

class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """AC(4): every socket use fails the test (also the creation of a socket object)."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a CONF-2 test")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


# ================================================================ the synthetic world (10 N, 20 E)

LAT0, LON0 = 10.0, 20.0
EARTH_M = 6_371_000.0


def at(x_m: float, y_m: float) -> tuple[float, float]:
    """(lat, lon) x metres east and y metres north of 10 deg N, 20 deg E (synthetic)."""
    return (LAT0 + math.degrees(y_m / EARTH_M),
            LON0 + math.degrees(x_m / (EARTH_M * math.cos(math.radians(LAT0)))))


def line(x0, y0, x1, y1, step=100.0):
    n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
    return [at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def anchor(x_m: float, y_m: float) -> dict:
    lat, lon = at(x_m, y_m)
    return {"lat": lat, "lon": lon}


ORIGIN, VIA_A, VIA_B, DEST = "SYN-CONF-ORIGIN", "SYN-CONF-VIA-A", "SYN-CONF-VIA-B", "SYN-CONF-DEST"
ROAD, ENTRY_W, ENTRY_E = "SYN-CONF-ROAD", "SYN-CONF-ROAD-W", "SYN-CONF-ROAD-E"
NO_ANCHOR, ONLY_ANCHOR, UNUSED = "SYN-CONF-NO-ANCHOR", "SYN-CONF-ONLY-ANCHOR", "SYN-CONF-UNUSED"
START_ANCHOR, START_OTHER = "SYN-CONF-START", "SYN-CONF-START-OTHER"

POSITIONS_X = {ORIGIN: 0, VIA_A: 1500, VIA_B: 2200, DEST: 3000, ROAD: 2800, ENTRY_W: 2600,
               START_ANCHOR: -300}
ANCHORS = {code: anchor(x, 0) for code, x in POSITIONS_X.items()}
ANCHORS.update({ONLY_ANCHOR: anchor(4000, 500), UNUSED: anchor(5000, 5000),
                START_OTHER: anchor(-600, 0)})           # ENTRY_E and NO_ANCHOR have none
ANCHORS_WITHOUT_START = {code: value for code, value in ANCHORS.items() if code != START_ANCHOR}

VOCAB = PlaceVocabulary((
    PlaceOption(ORIGIN, "landmark", "合成起點廣場"),
    PlaceOption(VIA_A, "landmark", "合成休息站甲"),
    PlaceOption(VIA_B, "landmark", "合成休息站乙"),
    PlaceOption(DEST, "landmark", "合成終點公園"),
    PlaceOption(ROAD, "road", "合成山線公路", entries=((ENTRY_W, "合成西口"), (ENTRY_E, "合成東口"))),
    PlaceOption(NO_ANCHOR, "landmark", "合成無錨點地標"),
))
NAMES = {o.ref_id: o.name for o in VOCAB.options}
# CL-CONF-1: the Profile's start anchor (kind start_anchor, a code outside the vocabulary)
START_OPTION = PlaceOption(START_ANCHOR, "start_anchor", "合成出發錨點")


def place(code: str, kind: str = "landmark", entry: str | None = None, name: str | None = None) -> dict:
    return {"kind": kind, "ref_id": code, "name": name or NAMES.get(code, "合成地點"), "entry_ref_id": entry}


def road(entry: str | None = ENTRY_W) -> dict:
    return place(ROAD, "road", entry)


def request(trip_type="round_trip", origin=None, destination=None, via=(), gpx=None, km=None) -> dict:
    """A RouteRequest as `planner.understand` gives it (SPEC-001 4.1)."""
    return {"trip_type": trip_type,
            "origin": place(ORIGIN) if origin is None and gpx is None else origin,
            "destination": place(DEST) if destination is None and gpx is None else destination,
            "via": [place(c) for c in via] if gpx is None else [],
            "target_gpx_ref": gpx, "target_gpx_turnaround_km": km}


# The four AC(1) requests: (trip type, destination, via, outbound points' end x).
CASES = {
    "one_way": ("one_way", place(DEST), (), 3000),
    "round_trip": ("round_trip", place(DEST), (), 3000),
    "via": ("round_trip", place(DEST), (VIA_A, VIA_B), 3000),
    "road": ("one_way", road(), (VIA_A,), 2600),
}
START_PLACE = place(START_ANCHOR, kind="start_anchor", name="合成出發錨點")
# The two AC(10) requests (CL-CONF-1): the origin is the start anchor.
START_CASES = {
    "start_one_way": ("one_way", place(DEST), (), 3000),
    "start_round_trip": ("round_trip", place(DEST), (VIA_A,), 3000),
}
ALL_CASES = {**CASES, **START_CASES}


def case_request(name: str) -> dict:
    trip_type, destination, via, _ = ALL_CASES[name]
    origin = copy.deepcopy(START_PLACE) if name in START_CASES else None
    return request(trip_type, origin=origin, destination=destination, via=via)


def referred_codes(rr: dict) -> list[str]:
    codes = []
    for p in [rr["origin"], rr["destination"], *rr["via"]]:
        codes.append(p["ref_id"])
        if p["entry_ref_id"] is not None:
            codes.append(p["entry_ref_id"])
    return codes


def referred_definitions(rr: dict) -> dict:
    return {code: dict(ANCHORS[code]) for code in referred_codes(rr)}


def engine_request(rr: dict, *, definitions=None, positions=None) -> EngineRouteRequest:
    return EngineRouteRequest(trip_type=rr["trip_type"], origin=rr["origin"], destination=rr["destination"],
                              via=rr["via"], definitions=definitions or referred_definitions(rr),
                              positions=positions)


def store_case(store: SnapshotStore, name: str) -> AdoptedRoute:
    """The synthetic engine reply of one case, adopted and stored once (normal mode, engine double)."""
    rr = case_request(name)
    trip_type, _, via, end_x = ALL_CASES[name]
    origin = rr["origin"]["ref_id"]
    start_x = POSITIONS_X[origin]
    stops = [(origin, "origin", start_x)] + [(c, "via", POSITIONS_X[c]) for c in via] + \
            [(ENTRY_W if name == "road" else DEST, "destination", end_x)]
    out_positions = [{"ref_id": c, "role": role, **anchor(x, 0)} for c, role, x in stops]
    out_points = line(start_x, 0, end_x, 0)
    positions = {"outbound": out_positions}
    routes, traces = [eng.reply(eng.route_body(out_points))], [eng.reply(eng.trace_body(out_points))]
    if trip_type == "round_trip":
        back_points = line(end_x, 30, start_x, 30)
        back = list(reversed(out_positions))
        back[0], back[-1] = dict(back[0], role="destination"), dict(back[-1], role="origin")
        positions["return"] = back
        routes.append(eng.reply(eng.route_body(back_points)))
        traces.append(eng.reply(eng.trace_body(back_points)))
    engine = eng.FakeEngine(routes=routes, traces=traces)
    got = eng.plan(engine, store, engine_request(rr, positions=positions), now=STORED_AT)
    assert isinstance(got, AdoptedRoute)
    assert engine.actions().count("route") == len(positions)
    return got


@pytest.fixture
def world(tmp_path):
    """A snapshot folder with the four AC(1) routes and the two AC(10) routes, and an empty holder."""
    folder = tmp_path / "snapshots"
    folder.mkdir()
    store = SnapshotStore(folder)
    stored = {name: store_case(store, name) for name in ALL_CASES}
    return store, stored, GpxHolder()


def resolver_of(store, holder=None, anchors=None, vocabulary=None, start_anchor=None) -> ProductResolver:
    return ProductResolver(store, ANCHORS if anchors is None else anchors,
                           VOCAB if vocabulary is None else vocabulary,
                           GpxHolder() if holder is None else holder, start_anchor=start_anchor)


@pytest.fixture
def get_route_calls(monkeypatch):
    """Every call of `get_route` made by the resolver (its request and keywords)."""
    calls = []
    real = R.get_route

    def counting(req, **kwargs):
        calls.append((req, kwargs))
        return real(req, **kwargs)

    monkeypatch.setattr(R, "get_route", counting)
    return calls


def files_of(folder: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}


# ================================================================ AC(1): the vocabulary routes

@pytest.mark.parametrize("name", list(CASES))
def test_ac1_the_route_is_get_route_in_snapshot_mode_of_the_same_request(world, name, get_route_calls):
    store, stored, holder = world
    rr = case_request(name)
    got = resolver_of(store, holder)(copy.deepcopy(rr), "snapshot")
    assert type(got) is ResolvedRoute
    direct = get_route(engine_request(rr), store=store, snapshot_mode=True)
    assert type(direct) is AdoptedRoute and got.route == direct == stored[name]
    assert got.route.route_source == "routing" and got.route.trip_type == rr["trip_type"]
    assert got.snapshot == store.load(direct.snapshot_id)
    # exactly one call, in Snapshot Mode, with only the referred codes as {lat, lon}
    assert len(get_route_calls) == 1
    req, kwargs = get_route_calls[0]
    assert kwargs == {"store": store, "snapshot_mode": True}
    assert type(req) is EngineRouteRequest and req.positions is None
    assert req.definitions == referred_definitions(rr)
    assert list(req.definitions) == referred_codes(rr)
    assert all(set(d) == {"lat", "lon"} for d in req.definitions.values())


def test_ac1_more_anchors_do_not_change_the_request_key(world):
    """CL-R1-2: the key holds only the referred codes' fingerprints, so more anchors (given to the
    resolver or put into the definitions) leave it unchanged. That the resolver puts only the
    referred codes into the definitions is checked on the `get_route` call in the test above."""
    store, stored, _ = world
    rr = case_request("via")
    only = request_key(trip_type=rr["trip_type"], origin=rr["origin"], destination=rr["destination"],
                       via=rr["via"], routing_params=routing_params(), definitions=referred_definitions(rr))
    every = request_key(trip_type=rr["trip_type"], origin=rr["origin"], destination=rr["destination"],
                        via=rr["via"], routing_params=routing_params(), definitions=ANCHORS)
    assert only == every  # unused definitions are not looked up by request_key ...
    assert store.load(stored["via"].snapshot_id)["request_key"] == only
    # ... and the resolver gives the same route with the referred anchors only or with many more
    fewer = {c: ANCHORS[c] for c in referred_codes(rr)}
    more = dict(ANCHORS, **{f"SYN-CONF-EXTRA-{i}": anchor(9000 + i, 9000) for i in range(20)})
    assert resolver_of(store, anchors=fewer)(rr, "snapshot").route == stored["via"]
    assert resolver_of(store, anchors=more)(rr, "snapshot").route == stored["via"]


def test_ac1_a_changed_anchor_of_a_referred_code_changes_the_key(world):
    """The fingerprint of a referred code is part of the key: a moved anchor finds no snapshot."""
    store, _, _ = world
    moved = dict(ANCHORS, **{VIA_A: anchor(1501, 0)})
    got = resolver_of(store, anchors=moved)(case_request("via"), "snapshot")
    assert got == RouteFailure("snapshot_missing")
    moved_unused = dict(ANCHORS, **{UNUSED: anchor(5001, 5000)})
    assert type(resolver_of(store, anchors=moved_unused)(case_request("via"), "snapshot")) is ResolvedRoute


# ================================================================ AC(2): no anchor, not in the vocabulary

def _bad_requests():
    good = case_request("via")
    one = case_request("road")
    yield "origin without anchor", dict(good, origin=place(NO_ANCHOR))
    yield "destination without anchor", dict(good, destination=place(NO_ANCHOR))
    yield "via without anchor", dict(good, via=[place(VIA_A), place(NO_ANCHOR)])
    yield "origin not in vocabulary", dict(good, origin=place(ONLY_ANCHOR))
    yield "destination not in vocabulary", dict(good, destination=place(ONLY_ANCHOR))
    yield "via not in vocabulary", dict(good, via=[place(ONLY_ANCHOR)])
    yield "unknown code", dict(good, destination=place("SYN-CONF-NOWHERE"))
    yield "road entry without anchor", dict(one, destination=road(ENTRY_E))
    yield "road entry of no road", dict(one, destination=road(VIA_A))
    yield "road without entry", dict(one, destination=road(None))
    yield "landmark with an entry", dict(good, destination=place(DEST, entry=ENTRY_W))
    yield "road as origin", dict(one, origin=road())
    yield "road as via", dict(one, via=[road()])
    yield "kind not the option's", dict(good, destination=place(DEST, kind="road"))
    # CL-CONF-1 (replaces the case that pinned D-2): `resolver_of` is built without a start anchor
    yield "start anchor origin, none given", dict(good, origin=copy.deepcopy(START_PLACE))
    yield "no origin", dict(good, origin=None)
    yield "no destination", dict(good, destination=None)
    yield "via not a list", dict(good, via=place(VIA_A))
    yield "no trip type", dict(good, trip_type=None)
    yield "unknown trip type", dict(good, trip_type="loop")


BAD = dict(_bad_requests())


@pytest.mark.parametrize("data_mode", ["snapshot", "live"])
@pytest.mark.parametrize("bad", list(BAD))
def test_ac2_a_place_without_anchor_or_outside_the_vocabulary_is_routing_unavailable(world, bad, data_mode,
                                                                                      get_route_calls):
    store, _, _ = world
    got = resolver_of(store)(copy.deepcopy(BAD[bad]), data_mode)
    assert got == RouteFailure("routing_unavailable")
    assert get_route_calls == []                                     # nothing was looked up


def test_ac2_the_bad_requests_differ_from_a_good_one_only_where_named(world):
    """The AC(2) requests are rejected for their own reason: the good ones they were made from resolve."""
    store, _, _ = world
    for name in ("via", "road"):
        assert type(resolver_of(store)(case_request(name), "snapshot")) is ResolvedRoute


# ================================================================ AC(3): no snapshot

def test_ac3_no_snapshot_is_snapshot_missing_as_get_route_gives_it(world, tmp_path, get_route_calls):
    store, _, _ = world
    rr = case_request("one_way")
    rr["via"] = [place(VIA_B)]                                        # this route was never stored
    got = resolver_of(store)(rr, "snapshot")
    direct = get_route(engine_request(rr), store=store, snapshot_mode=True)
    assert got == direct == RouteFailure("snapshot_missing") and type(got) is RouteFailure
    empty = tmp_path / "empty"
    empty.mkdir()
    assert resolver_of(SnapshotStore(empty))(case_request("one_way"), "snapshot") == RouteFailure("snapshot_missing")
    assert len(get_route_calls) == 2


def test_ac3_a_route_failure_of_get_route_is_returned_as_it_is(world, monkeypatch):
    store, _, _ = world
    marker = RouteFailure("snapshot_missing", None, ("synthetic-reason",))
    monkeypatch.setattr(R, "get_route", lambda req, **kwargs: marker)
    assert resolver_of(store)(case_request("one_way"), "snapshot") is marker


def test_ac3_errors_of_the_store_are_not_caught(world):
    store, stored, _ = world
    path = store.path_for(stored["one_way"].snapshot_id)
    path.write_bytes(path.read_bytes()[:-5])                         # a broken file in tmp_path
    with pytest.raises(SnapshotIntegrityError):
        resolver_of(store)(case_request("one_way"), "snapshot")


# ================================================================ AC(4): live without an engine

@pytest.mark.parametrize("name", list(CASES))
def test_ac4_live_without_engine_is_routing_unavailable_and_never_snapshot_mode(world, name, get_route_calls):
    store, _, _ = world
    got = resolver_of(store)(case_request(name), "live")             # the snapshot exists
    assert got == RouteFailure("routing_unavailable")
    assert get_route_calls == []


def test_ac4_a_resolver_takes_no_engine_before_conf7(world):
    # CL-CONF-16 (1) (decision-20261204-issue88-qda): only a routing.ValhallaClient or None is taken.
    store, _, _ = world
    for engine in (object(), eng.FakeEngine(), "engine"):
        with pytest.raises(ValueError) as caught:
            ProductResolver(store, ANCHORS, VOCAB, GpxHolder(), engine=engine)
        assert str(caught.value) == "ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)"
    assert type(ProductResolver(store, ANCHORS, VOCAB, GpxHolder(), engine=None)) is ProductResolver
    transport = eng.FakeEngine()
    taken = ProductResolver(store, ANCHORS, VOCAB, GpxHolder(), engine=eng.ValhallaClient(transport))
    assert type(taken) is ProductResolver and transport.calls == []


def test_ac4_no_socket_is_made_through_any_path(world):
    """The autouse guard makes `socket.socket` raise; every path of the resolver still runs."""
    store, _, holder = world
    resolver = resolver_of(store, holder)
    ref = holder.put(eng.gpx(OUT_AND_BACK))
    for data_mode in ("snapshot", "live"):
        for name in CASES:
            resolver(case_request(name), data_mode)
        assert type(resolver(request(gpx=ref), data_mode)) is ResolvedRoute


# ================================================================ AC(5): the target route GPX

OUT_AND_BACK = line(0, 0, 3000, 0, step=50.0) + line(2950, 10, 0, 10, step=50.0)    # clearly out and back
LOOP = line(0, 0, 3000, 0, step=50.0) + line(3000, 140, -25, 140, step=50.0)        # ends 140 m from start
ONE_WAY = line(0, 0, 3000, 0, step=50.0)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize("trip_type, points, km", [
    ("round_trip", OUT_AND_BACK, None),
    ("round_trip", OUT_AND_BACK, 2.5),
    ("round_trip", LOOP, 3.0),
    ("one_way", ONE_WAY, None),
    ("one_way", ONE_WAY, 1.0),
])
@pytest.mark.parametrize("data_mode", ["snapshot", "live"])
def test_ac5_the_held_gpx_is_the_route_and_turnaround_km_is_passed_as_it_is(world, trip_type, points, km,
                                                                             data_mode, get_route_calls):
    store, _, holder = world
    data = eng.gpx(points)
    ref = holder.put(data)
    assert ref == sha(data)
    got = resolver_of(store, holder)(request(trip_type, gpx=ref, km=km), data_mode)
    direct = get_route(TargetGpxRequest(trip_type, data=data, turnaround_km=km))
    assert type(got) is ResolvedRoute and got.route == direct
    assert got.route.route_source == "target_gpx" and got.route.target_gpx_ref == ref
    assert got.snapshot is None and got.waypoints is None
    (req, kwargs), = get_route_calls
    assert type(req) is TargetGpxRequest and kwargs == {}
    assert req.data is data and req.path is None and req.trip_type == trip_type
    assert req.turnaround_km is km                                    # the same object, unchanged


def test_ac5_turnaround_km_changes_the_turnaround(world):
    store, _, holder = world
    ref = holder.put(eng.gpx(OUT_AND_BACK))
    a = resolver_of(store, holder)(request(gpx=ref, km=1.0), "snapshot").route
    b = resolver_of(store, holder)(request(gpx=ref, km=2.0), "snapshot").route
    assert a.turnaround_m == 1000 and b.turnaround_m == 2000 and a.route_id != b.route_id


@pytest.mark.parametrize("held", ["nothing", "other", "replaced", "cleared"])
def test_ac5_a_reference_not_held_is_target_gpx_invalid(world, held, get_route_calls):
    store, _, holder = world
    data = eng.gpx(OUT_AND_BACK)
    ref = sha(data)
    if held == "other":
        holder.put(eng.gpx(LOOP))
    elif held == "replaced":
        holder.put(data)
        holder.put(eng.gpx(ONE_WAY))
    elif held == "cleared":
        holder.put(data)
        holder.clear()
    got = resolver_of(store, holder)(request(gpx=ref), "snapshot")
    assert got == RouteFailure("target_gpx_invalid")
    assert get_route_calls == []


@pytest.mark.parametrize("ref", ["", "0" * 64, 12345, b"x", "UPPER"])
def test_ac5_a_malformed_reference_is_target_gpx_invalid(world, ref):
    store, _, holder = world
    held = holder.put(eng.gpx(OUT_AND_BACK))
    if ref == "UPPER":
        ref = held.upper()
    assert resolver_of(store, holder)(request(gpx=ref), "snapshot") == RouteFailure("target_gpx_invalid")


def test_ac5_an_ambiguous_round_trip_without_km_is_not_round_trip_with_its_case(world):
    store, _, holder = world
    data = eng.gpx(LOOP)
    ref = holder.put(data)
    got = resolver_of(store, holder)(request(gpx=ref), "snapshot")
    direct = get_route(TargetGpxRequest("round_trip", data=data))
    assert got == direct == RouteFailure("target_gpx_not_round_trip", "turnaround_unconfirmed")
    assert type(resolver_of(store, holder)(request(gpx=ref, km=3.0), "snapshot")) is ResolvedRoute
    far = eng.gpx(ONE_WAY)
    holder.put(far)
    got = resolver_of(store, holder)(request(gpx=sha(far), km=1.0), "snapshot")
    assert got == RouteFailure("target_gpx_not_round_trip", "end_not_at_start")
    short = eng.gpx(line(0, 0, 300, 0))
    holder.put(short)
    assert resolver_of(store, holder)(request(gpx=sha(short)), "snapshot").code == "target_gpx_invalid"


def test_ac5_the_target_gpx_does_not_use_the_store_or_the_places(world, get_route_calls):
    store, _, holder = world
    ref = holder.put(eng.gpx(OUT_AND_BACK))
    rr = request(gpx=ref)
    rr.update(origin=place(NO_ANCHOR), destination=place(ONLY_ANCHOR), via=[place("SYN-CONF-NOWHERE")])
    assert type(resolver_of(store, holder)(rr, "snapshot")) is ResolvedRoute
    assert len(get_route_calls) == 1 and "store" not in get_route_calls[0][1]


def test_ac5_gpx_holder_keeps_one_file_in_memory_by_its_sha256():
    holder = GpxHolder()
    assert holder.held == 0 and holder.get(sha(b"x")) is None and repr(holder) == "GpxHolder(held=0)"
    first, second = eng.gpx(ONE_WAY), eng.gpx(OUT_AND_BACK)
    assert holder.put(first) == sha(first) and holder.get(sha(first)) is first and holder.held == 1
    assert holder.put(second) == sha(second)
    assert holder.get(sha(first)) is None and holder.get(sha(second)) is second and holder.held == 1
    assert repr(holder) == "GpxHolder(held=1)"
    holder.clear()
    assert holder.held == 0 and holder.get(sha(second)) is None
    for bad in ("text", bytearray(b"x"), memoryview(b"x"), None, 1):
        with pytest.raises(TypeError) as caught:
            holder.put(bad)
        assert str(caught.value) == "GpxHolder.put takes bytes"
    assert not hasattr(holder, "__dict__")


def test_ac5_gpx_holder_refuses_bytes_that_no_longer_match_their_sha256():
    holder = GpxHolder()
    ref = holder.put(eng.gpx(OUT_AND_BACK))
    object.__setattr__(holder, "_data", eng.gpx(ONE_WAY))             # changed behind its back
    assert holder.get(ref) is None


# ================================================================ AC(6): WP-1 waypoints

def test_ac6_round_trip_waypoints_are_the_via_in_order_and_the_return_reversed(world):
    store, _, _ = world
    got = resolver_of(store)(case_request("via"), "snapshot")
    a = {"name": "合成休息站甲", **ANCHORS[VIA_A]}
    b = {"name": "合成休息站乙", **ANCHORS[VIA_B]}
    assert got.waypoints == {"outbound": [a, b], "return": [b, a]}
    assert got.waypoints["return"][0] is not got.waypoints["outbound"][-1]


def test_ac6_one_way_waypoints_have_only_outbound(world):
    store, _, _ = world
    got = resolver_of(store)(case_request("road"), "snapshot")
    assert got.waypoints == {"outbound": [{"name": "合成休息站甲", **ANCHORS[VIA_A]}]}


@pytest.mark.parametrize("name, expected", [("one_way", {"outbound": []}),
                                            ("round_trip", {"outbound": [], "return": []})])
def test_ac6_no_via_gives_empty_lists_for_every_leg(world, name, expected):
    store, _, _ = world
    assert resolver_of(store)(case_request(name), "snapshot").waypoints == expected


def test_ac6_the_waypoints_pass_the_catalog_check_of_wp1(world):
    """The waypoints have the shape `routes.build_catalog` takes (WP-1); WP-2 (on the legs) is
    exercised by the catalog of the AC(7) runs."""
    from moto_copilot.routes import checkpoints
    store, _, _ = world
    for name in ALL_CASES:
        got = resolver_of(store, start_anchor=START_OPTION)(case_request(name), "snapshot")
        directions = tuple(leg.direction for leg in got.route.legs)
        checked = checkpoints._waypoints(got.waypoints, "routing", directions)
        assert [len(checked[d]) for d in directions] == [len(got.waypoints[d]) for d in directions]


# ================================================================ AC(7): start_plan with the resolver

PLN_ANCHORS = {"SYN-ORIGIN": rte.at_xy(0, 0), "SYN-VIA-A": rte.at_xy(1500, 0), "SYN-DEST": rte.at_xy(3000, 0),
               "SYN-CONF-ELSEWHERE": rte.at_xy(900, 900)}
PLN_VOCAB = PlaceVocabulary((PlaceOption("SYN-ORIGIN", "landmark", "合成出發廣場"),
                             PlaceOption("SYN-VIA-A", "landmark", "合成中途站"),
                             PlaceOption("SYN-DEST", "landmark", "合成目的地")))
PLN_TEXT = "從合成出發廣場出發，經合成中途站到合成目的地來回，整趟不休息。"


def pln_store(tmp_path) -> SnapshotStore:
    """The PLN-6 synthetic round trip adopted once with the PLN anchors as its definitions."""
    folder = tmp_path / "pln-snapshots"
    folder.mkdir()
    store = SnapshotStore(folder)
    places = {code: {"kind": "landmark", "ref_id": code, "name": "合成", "entry_ref_id": None}
              for code in ("SYN-ORIGIN", "SYN-VIA-A", "SYN-DEST")}
    req = EngineRouteRequest(trip_type="round_trip", origin=places["SYN-ORIGIN"], destination=places["SYN-DEST"],
                             via=[places["SYN-VIA-A"]],
                             definitions={c: PLN_ANCHORS[c] for c in ("SYN-ORIGIN", "SYN-VIA-A", "SYN-DEST")},
                             positions={"outbound": eng.OUT_POSITIONS, "return": eng.BACK_POSITIONS})
    engine = eng.round_trip_engine(out=eng.route_body(rte.OUT), back=eng.route_body(rte.ENGINE_BACK),
                                   out_trace=eng.trace_body(rte.OUT), back_trace=eng.trace_body(rte.ENGINE_BACK))
    assert isinstance(eng.plan(engine, store, req), AdoptedRoute)
    return store


def test_ac7_start_plan_with_the_product_resolver_for_a_vocabulary_route(tmp_path):
    store = pln_store(tmp_path)
    before = files_of(store.directory)
    resolver = ProductResolver(store, PLN_ANCHORS, PLN_VOCAB, GpxHolder())
    transport = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(transport, resolver=resolver, vocabulary=PLN_VOCAB)
    outcome = start_plan(integ.form(free_text=PLN_TEXT), ctx)
    assert type(outcome) is PlanOutcome
    result = integ.outcome_result(outcome)             # validate_plan_response == [], no coordinates
    assert plan.validate_plan_response(result) == []
    assert result["result_kind"] == "plan"
    route = result["route"]
    assert route["route_source"] == "routing" and route["snapshot_id"] in {p[:-5] for p in before}
    assert result["adopted_conditions"]["route_request"]["via"][0]["ref_id"] == "SYN-VIA-A"
    assert transport.steps()[0] == "understand"
    assert files_of(store.directory) == before


def test_ac7_start_plan_with_the_product_resolver_for_a_target_gpx(tmp_path):
    store = pln_store(tmp_path)
    holder = GpxHolder()
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    holder.put(data)
    resolver = ProductResolver(store, PLN_ANCHORS, PLN_VOCAB, holder)
    transport = integ.ScriptedTransport(integ.gpx_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(transport, resolver=resolver, vocabulary=PLN_VOCAB)
    outcome = start_plan(integ.gpx_form(data), ctx)
    assert type(outcome) is PlanOutcome
    result = integ.outcome_result(outcome)
    assert plan.validate_plan_response(result) == []
    assert result["result_kind"] == "plan"
    assert result["route"]["route_source"] == "target_gpx" and result["route"]["snapshot_id"] is None
    assert result["adopted_conditions"]["route_request"]["target_gpx_ref"] == sha(data)


def test_ac7_a_missing_snapshot_through_start_plan_is_the_route_error(tmp_path):
    folder = tmp_path / "none"
    folder.mkdir()
    resolver = ProductResolver(SnapshotStore(folder), PLN_ANCHORS, PLN_VOCAB, GpxHolder())
    transport = integ.ScriptedTransport(integ.plain_reply())
    ctx = integ.context(transport, resolver=resolver, vocabulary=PLN_VOCAB)
    result = integ.outcome_result(start_plan(integ.form(free_text=PLN_TEXT), ctx))
    assert result["result_kind"] == "route_error" and result["route_error"]["code"] == "snapshot_missing"
    assert plan.validate_plan_response(result) == []


# ================================================================ AC(10): the start anchor as the origin (CL-CONF-1)

@pytest.mark.parametrize("name", list(START_CASES))
def test_ac10_a_start_anchor_origin_is_get_route_in_snapshot_mode_of_the_same_request(world, name,
                                                                                       get_route_calls):
    store, stored, holder = world
    rr = case_request(name)
    got = resolver_of(store, holder, start_anchor=START_OPTION)(copy.deepcopy(rr), "snapshot")
    assert type(got) is ResolvedRoute
    definitions = referred_definitions(rr)
    assert START_ANCHOR in definitions and definitions[START_ANCHOR] == ANCHORS[START_ANCHOR]
    direct = get_route(engine_request(rr, definitions=definitions), store=store, snapshot_mode=True)
    assert type(direct) is AdoptedRoute and got.route == direct == stored[name]
    assert got.snapshot == store.load(direct.snapshot_id)
    (req, kwargs), = get_route_calls
    assert kwargs == {"store": store, "snapshot_mode": True}
    assert type(req) is EngineRouteRequest and req.positions is None
    assert req.origin == {"ref_id": START_ANCHOR, "entry_ref_id": None}
    assert req.definitions == definitions and list(req.definitions) == referred_codes(rr)
    # the start anchor's value is put in as given (CL-CONF-2 (2)): the very same objects
    assert req.definitions[START_ANCHOR]["lat"] is ANCHORS[START_ANCHOR]["lat"]
    assert req.definitions[START_ANCHOR]["lon"] is ANCHORS[START_ANCHOR]["lon"]


def test_ac10_the_waypoints_still_come_only_from_the_via(world):
    store, _, _ = world
    resolver = resolver_of(store, start_anchor=START_OPTION)
    assert resolver(case_request("start_one_way"), "snapshot").waypoints == {"outbound": []}
    a = {"name": "合成休息站甲", **ANCHORS[VIA_A]}
    assert resolver(case_request("start_round_trip"), "snapshot").waypoints == {"outbound": [a], "return": [a]}


def test_ac10_the_start_anchor_name_is_not_compared(world):
    store, stored, _ = world
    rr = case_request("start_one_way")
    rr["origin"]["name"] = "合成另一個名稱"
    assert resolver_of(store, start_anchor=START_OPTION)(rr, "snapshot").route == stored["start_one_way"]


def test_ac10_a_start_anchor_leaves_the_vocabulary_routes_as_they_were(world):
    store, stored, _ = world
    resolver = resolver_of(store, start_anchor=START_OPTION)
    for name in CASES:
        assert resolver(case_request(name), "snapshot").route == stored[name]
    for bad in BAD:
        if bad != "start anchor origin, none given":
            assert resolver(copy.deepcopy(BAD[bad]), "snapshot") == RouteFailure("routing_unavailable")


def _start_bad():
    """(the resolver's arguments, the request): every one differs from `start_round_trip` (which
    resolves with the start anchor) only where it is named."""
    good = case_request("start_round_trip")
    other = dict(copy.deepcopy(START_PLACE), ref_id=START_OTHER)      # START_OTHER has an anchor
    yield "none given", {"start_anchor": None}, good
    yield "another code", {}, dict(good, origin=other)
    yield "the start anchor of another code", {"start_anchor": PlaceOption(START_OTHER, "start_anchor",
                                                                            "合成出發錨點")}, good
    yield "no anchor", {"anchors": ANCHORS_WITHOUT_START}, good
    yield "kind landmark", {}, dict(good, origin=dict(START_PLACE, kind="landmark"))
    yield "kind road", {}, dict(good, origin=dict(START_PLACE, kind="road", entry_ref_id=ENTRY_W))
    yield "no kind", {}, dict(good, origin={k: v for k, v in START_PLACE.items() if k != "kind"})
    yield "with an entry", {}, dict(good, origin=dict(START_PLACE, entry_ref_id=ENTRY_W))
    yield "code not text", {}, dict(good, origin=dict(START_PLACE, ref_id=7))
    yield "as the destination", {}, dict(good, destination=copy.deepcopy(START_PLACE))
    yield "as the destination, kind landmark", {}, dict(good, destination=dict(START_PLACE, kind="landmark"))
    yield "as a via", {}, dict(good, via=[place(VIA_A), copy.deepcopy(START_PLACE)])
    yield "as the only via", {}, dict(good, via=[copy.deepcopy(START_PLACE)])


START_BAD = {name: (kwargs, rr) for name, kwargs, rr in _start_bad()}


def start_resolver(store, **kwargs) -> ProductResolver:
    return resolver_of(store, **{"start_anchor": START_OPTION, **kwargs})


@pytest.mark.parametrize("data_mode", ["snapshot", "live"])
@pytest.mark.parametrize("bad", list(START_BAD))
def test_ac10_every_other_use_of_a_start_anchor_is_routing_unavailable(world, bad, data_mode, get_route_calls):
    store, _, _ = world
    kwargs, rr = START_BAD[bad]
    got = start_resolver(store, **kwargs)(copy.deepcopy(rr), data_mode)
    assert got == RouteFailure("routing_unavailable")
    assert get_route_calls == []


def test_ac10_the_start_bad_requests_are_rejected_for_their_own_reason(world):
    """The request they are made from resolves with the start anchor and the full anchors."""
    store, stored, _ = world
    assert start_resolver(store)(case_request("start_round_trip"), "snapshot").route == stored["start_round_trip"]


def _changed_option(**fields) -> PlaceOption:
    option = PlaceOption(START_ANCHOR, "start_anchor", "合成出發錨點")
    for name, value in fields.items():
        object.__setattr__(option, name, value)                     # changed behind its back
    return option


START_ERRORS = {
    "a code": (START_ANCHOR, TypeError, "ProductResolver start_anchor must be a PlaceOption or None"),
    "a mapping": ({"ref_id": START_ANCHOR, "kind": "start_anchor", "name": SECRET}, TypeError,
                  "ProductResolver start_anchor must be a PlaceOption or None"),
    "a place": (copy.deepcopy(START_PLACE), TypeError, "ProductResolver start_anchor must be a PlaceOption or None"),
    "kind landmark": (PlaceOption(START_ANCHOR, "landmark", "合成出發錨點"), ValueError,
                      "ProductResolver start_anchor must have kind start_anchor"),
    "kind road": (PlaceOption(START_ANCHOR, "road", "合成出發錨點", entries=(("SYN-CONF-START-W", "合成口"),)),
                  ValueError, "ProductResolver start_anchor must have kind start_anchor"),
    "a vocabulary code": (PlaceOption(VIA_A, "start_anchor", "合成出發錨點"), ValueError,
                          "ProductResolver start_anchor ref_id is also a vocabulary ref_id"),
    "a road code": (PlaceOption(ROAD, "start_anchor", "合成出發錨點"), ValueError,
                    "ProductResolver start_anchor ref_id is also a vocabulary ref_id"),
    "a road entry code": (PlaceOption(ENTRY_E, "start_anchor", "合成出發錨點"), ValueError,
                          "ProductResolver start_anchor ref_id is also a vocabulary ref_id"),
    "changed to an empty code": (_changed_option(ref_id=""), ValueError,
                                 "ProductResolver start_anchor needs a non-empty ref_id"),
    "changed to a code that is not text": (_changed_option(ref_id=7), ValueError,
                                           "ProductResolver start_anchor needs a non-empty ref_id"),
    "changed to kind landmark": (_changed_option(kind="landmark"), ValueError,
                                 "ProductResolver start_anchor must have kind start_anchor"),
}


@pytest.mark.parametrize("bad", list(START_ERRORS))
def test_ac10_a_wrong_start_anchor_is_refused_at_construction_with_a_fixed_message(world, bad):
    store, _, _ = world
    value, kind, message = START_ERRORS[bad]
    with pytest.raises(kind) as caught:
        ProductResolver(store, ANCHORS, VOCAB, GpxHolder(), start_anchor=value)
    assert type(caught.value) is kind and str(caught.value) == message
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    for forbidden in ["SYN-", "SECRET", "合成", "10.", "20.", "24.", "120."]:
        assert forbidden not in str(caught.value)


def test_ac10_start_anchor_is_keyword_only_and_none_by_default(world, get_route_calls):
    store, _, _ = world
    with pytest.raises(TypeError):
        ProductResolver(store, ANCHORS, VOCAB, GpxHolder(), None, START_OPTION)
    by_default = ProductResolver(store, ANCHORS, VOCAB, GpxHolder())
    assert repr(by_default).endswith("start_anchor=0)")
    assert by_default(case_request("start_one_way"), "snapshot") == RouteFailure("routing_unavailable")
    assert get_route_calls == []


def test_ac10_the_start_anchor_route_through_the_engine_double_differs_from_the_landmark_one(world):
    """The start anchor's fingerprint is part of the key: the two origins give two snapshots."""
    _, stored, _ = world
    assert stored["start_one_way"].snapshot_id != stored["one_way"].snapshot_id
    assert stored["start_one_way"].route_id != stored["one_way"].route_id


# ================================================================ AC(8): repr, errors, no write, no env

def test_ac8_reprs_show_counts_only(world):
    store, _, holder = world
    resolver = resolver_of(store, holder)
    text = repr(resolver)
    assert text == (f"ProductResolver(anchors={len(ANCHORS)}, places={len(VOCAB.options)}, held_gpx=0, "
                    f"start_anchor=0)")
    holder.put(eng.gpx(OUT_AND_BACK))
    assert repr(resolver).endswith("held_gpx=1, start_anchor=0)") and repr(holder) == "GpxHolder(held=1)"
    with_start = repr(resolver_of(store, holder, start_anchor=START_OPTION))
    assert with_start.endswith("held_gpx=1, start_anchor=1)")
    for forbidden in [*ANCHORS, *NAMES.values(), START_OPTION.name, str(store.directory), "10.", "20."]:
        assert forbidden not in repr(resolver) and forbidden not in repr(holder) and forbidden not in with_start


def _bad_anchor_sets():
    yield "not a mapping", [("SYN-X", {"lat": 10.0, "lon": 20.0})]
    yield "empty code", {"": {"lat": 10.0, "lon": 20.0}}
    yield "code not text", {7: {"lat": 10.0, "lon": 20.0}}
    yield "extra key", {"SYN-X": {"lat": 10.0, "lon": 20.0, "name": SECRET}}
    yield "missing lon", {"SYN-X": {"lat": 10.0}}
    yield "text lat", {"SYN-X": {"lat": SECRET, "lon": 20.0}}
    yield "bool lat", {"SYN-X": {"lat": True, "lon": 20.0}}
    yield "nan", {"SYN-X": {"lat": float("nan"), "lon": 20.0}}
    yield "infinite", {"SYN-X": {"lat": 10.0, "lon": float("inf")}}
    yield "lat out of range", {"SYN-X": {"lat": 90.5, "lon": 20.0}}
    yield "lon out of range", {"SYN-X": {"lat": 10.0, "lon": -180.5}}
    yield "definition not a mapping", {"SYN-X": (10.0, 20.0)}


@pytest.mark.parametrize("bad", [name for name, _ in _bad_anchor_sets()])
def test_ac8_bad_anchors_are_refused_with_a_fixed_message(world, bad):
    store, _, _ = world
    anchors = dict(_bad_anchor_sets())[bad]
    with pytest.raises((TypeError, ValueError)) as caught:
        ProductResolver(store, anchors, VOCAB, GpxHolder())
    message = str(caught.value)
    assert message in {"ProductResolver anchors must map ref_id to {lat, lon}",
                       "every anchor ref_id must be a non-empty string",
                       "every anchor must have exactly lat and lon",
                       "every anchor needs a finite lat in -90..90 and lon in -180..180"}
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert "SECRET" not in message and "SYN-X" not in message and "10.0" not in message


@pytest.mark.parametrize("args, kind, message", [
    ((None, ANCHORS, VOCAB, GpxHolder()), TypeError, "ProductResolver needs a routing.SnapshotStore"),
    (("STORE", ANCHORS, None, GpxHolder()), TypeError, "ProductResolver needs a PlaceVocabulary"),
    (("STORE", ANCHORS, VOCAB, {SECRET: b""}), TypeError, "ProductResolver needs a GpxHolder"),
])
def test_ac8_wrong_parts_are_refused_with_a_fixed_message(world, args, kind, message):
    store, _, _ = world
    args = tuple(store if a == "STORE" else a for a in args)
    with pytest.raises(kind) as caught:
        ProductResolver(*args)
    assert str(caught.value) == message


@pytest.mark.parametrize("data_mode", [SECRET, None, "Snapshot", ""])
def test_ac8_an_unknown_data_mode_is_a_fixed_error(world, data_mode):
    store, _, _ = world
    with pytest.raises(ValueError) as caught:
        resolver_of(store)(case_request("one_way"), data_mode)
    assert str(caught.value) == "data_mode must be snapshot or live"


def test_ac8_a_route_request_that_is_not_a_mapping_is_a_fixed_error(world):
    store, _, _ = world
    with pytest.raises(TypeError) as caught:
        resolver_of(store)([SECRET], "snapshot")
    assert str(caught.value) == "route_request must be a mapping"


def test_ac8_route_failures_hold_codes_only(world):
    store, _, holder = world
    resolver = resolver_of(store, holder)
    failures = [resolver(BAD[name], "snapshot") for name in BAD]
    failures += [resolver(case_request("via"), "live"), resolver(request(gpx="0" * 64), "snapshot")]
    for failure in failures:
        assert type(failure) is RouteFailure and failure.case is None and failure.reasons == ()
        assert failure.code in {"routing_unavailable", "target_gpx_invalid"}


@pytest.fixture
def io_guard(monkeypatch, world):
    """Counts every read of the environment; any file opened for writing fails. It depends on
    `world`, so the synthetic snapshots are stored before it takes effect."""
    counter = {"env": 0}
    real_environ = os.environ

    class CountingEnviron(dict):
        def __getitem__(self, key):
            counter["env"] += 1
            return real_environ[key]

        def get(self, key, default=None):
            counter["env"] += 1
            return real_environ.get(key, default)

        def __contains__(self, key):
            counter["env"] += 1
            return key in real_environ

    def getenv(key, default=None):
        counter["env"] += 1
        return real_environ.get(key, default)

    real_open, real_os_open = builtins.open, os.open

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wxa+"):
            raise AssertionError("a file was opened for writing")
        return real_open(file, mode, *args, **kwargs)

    def guarded_os_open(path, flags, *args, **kwargs):
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND):
            raise AssertionError("a file was opened for writing")
        return real_os_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "environ", CountingEnviron())
    monkeypatch.setattr(os, "getenv", getenv)
    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)
    monkeypatch.setattr(os, "open", guarded_os_open)
    for name in ("write_text", "write_bytes", "touch", "mkdir", "unlink", "rename", "replace"):
        def refuse(self, *args, _name=name, **kwargs):
            raise AssertionError(f"Path.{_name} was called")
        monkeypatch.setattr(Path, name, refuse)
    return counter


def test_ac8_the_io_guard_catches_what_it_must(io_guard, tmp_path):
    os.environ.get("PATH")
    os.getenv("PATH")
    assert io_guard["env"] == 2
    with pytest.raises(AssertionError):
        open(tmp_path / "x", "w")
    with pytest.raises(AssertionError):
        (tmp_path / "y").write_bytes(b"")
    io_guard["env"] = 0


def test_ac8_no_file_is_written_and_no_environment_variable_is_read(world, io_guard):
    store, _, holder = world
    before = {p.name: p.read_bytes() for p in sorted(store.directory.iterdir())}
    data = eng.gpx(OUT_AND_BACK)
    guard = io_guard
    resolver = resolver_of(store, holder)
    ref = holder.put(data)
    for data_mode in ("snapshot", "live"):
        for name in CASES:
            resolver(case_request(name), data_mode)
        for bad in BAD.values():
            resolver(copy.deepcopy(bad), data_mode)
        resolver(request(gpx=ref), data_mode)
        resolver(request(gpx="0" * 64), data_mode)
    rr = case_request("one_way")
    rr["via"] = [place(VIA_B)]
    assert resolver(rr, "snapshot") == RouteFailure("snapshot_missing")
    with_start = resolver_of(store, holder, start_anchor=START_OPTION)    # CL-CONF-1
    for name in START_CASES:
        assert type(with_start(case_request(name), "snapshot")) is ResolvedRoute
        assert with_start(case_request(name), "live") == RouteFailure("routing_unavailable")
    for kwargs, bad in START_BAD.values():
        start_resolver(store, **kwargs)(copy.deepcopy(bad), "snapshot")
    assert guard["env"] == 0
    assert files_of(store.directory) == before


# ================================================================ imports (DD-CONF-1)

ALLOWED_PACKAGES = ("plan", "planner", "routing", "routes", "sources", "kb", "history", "pace")


def _module_imports(path: Path, package: str) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package.split(".")[: len(package.split(".")) - node.level + 1]
                names.append(".".join(base + ([node.module] if node.module else [])))
            else:
                names.append(node.module)
    return names


def _dd_conf_1_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "moto_copilot":
            parts = name.split(".")
            if len(parts) == 1 or parts[1] not in ALLOWED_PACKAGES:
                bad.append(name)
            elif parts[1] == "planner" and len(parts) > 2 and parts[2] == "llm" and \
                    (len(parts) < 4 or parts[3] not in ("budget", "transport", "steps")):
                bad.append(name)
            elif parts[1] == "routing" and len(parts) > 2 and parts[2] in ("valhalla", "http_transport"):
                bad.append(name)
            elif parts[1] == "sources" and len(parts) > 2 and parts[2] == "cwa":
                bad.append(name)
        elif top in ("logging", "anthropic", "experiments", "app", "mtc_app", "mtc_demo", "main") or \
                top not in sys.stdlib_module_names and top != "__future__":
            bad.append(name)
    return bad


def test_dd_conf_1_the_import_checker_catches_what_it_must():
    assert _dd_conf_1_violations(["logging", "anthropic", "experiments.e2", "mtc_app.page",
                                  "moto_copilot.planner.llm.prompts", "moto_copilot.routing.valhalla",
                                  "moto_copilot.sources.cwa", "moto_copilot.validator", "moto_copilot.ingest",
                                  "requests"]) == ["logging", "anthropic", "experiments.e2", "mtc_app.page",
                                                   "moto_copilot.planner.llm.prompts",
                                                   "moto_copilot.routing.valhalla", "moto_copilot.sources.cwa",
                                                   "moto_copilot.validator", "moto_copilot.ingest", "requests"]
    assert _dd_conf_1_violations(["math", "moto_copilot.routing", "moto_copilot.planner.types",
                                  "moto_copilot.planner.llm.steps", "__future__"]) == []


@pytest.mark.parametrize("module", ["__init__", "resolver"])
def test_dd_conf_1_ast_the_product_modules_import_only_what_is_allowed(module):
    names = _module_imports(PRODUCT_DIR / f"{module}.py", "moto_copilot.product")
    assert _dd_conf_1_violations(names) == []
    if module == "__init__":
        assert names == []


@pytest.mark.parametrize("package", ["planner", "validator", "history", "kb", "sources", "routes", "routing"])
def test_dd_conf_1_lower_packages_never_import_product(package):
    for path in sorted((SRC / "moto_copilot" / package).rglob("*.py")):
        dotted = "moto_copilot." + ".".join(path.relative_to(SRC / "moto_copilot").with_suffix("").parts)
        for name in _module_imports(path, dotted.rsplit(".", 1)[0]):
            assert not (name or "").startswith("moto_copilot.product"), path.name


def test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes():
    tree = ast.parse((PRODUCT_DIR / "resolver.py").read_text(encoding="utf-8"))
    # CL-CONF-16 (1) (decision-20261204-issue88-qda): `ValhallaClient` only as the type of `isinstance`.
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
            {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert names & {"print", "open", "environ", "getenv", "putenv", "logging", "getLogger", "write_text",
                    "write_bytes", "mkdir", "socket", "urlopen", "client", "valhalla_client",
                    "https_transport", "http_transport"} == set()
    as_type = [c.args[1] for c in ast.walk(tree) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
               and c.func.id == "isinstance" and len(c.args) == 2]
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "ValhallaClient"]
    assert uses and all(any(n is a for a in as_type) for n in uses)
    assert not any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "ValhallaClient"
                   for c in ast.walk(tree))


def test_dd_conf_1_python_isolated_import_loads_no_llm_no_http_and_no_app():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import moto_copilot.product as p; "
            "first = sorted(m for m in sys.modules if m.startswith('moto_copilot.product')); "
            "import moto_copilot.product.resolver; "
            "bad = [m for m in sys.modules if m == 'anthropic' or m.startswith('anthropic.') "
            "or m.startswith('moto_copilot.planner.llm') or m == 'moto_copilot.routing.http_transport' "
            "or m in ('logging', 'socket', 'http.client', 'urllib.request') or m.startswith('experiments') "
            "or m.startswith('mtc_') or m == 'main']; "
            "print(first, bad, p.__all__)")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(SRC)], capture_output=True, text=True,
                         env={"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "['moto_copilot.product'] [] []"


@pytest.mark.parametrize("path", [PRODUCT_DIR / "__init__.py", PRODUCT_DIR / "resolver.py",
                                  Path(__file__)])
def test_lf_line_endings(path):
    assert b"\r\n" not in path.read_bytes()
