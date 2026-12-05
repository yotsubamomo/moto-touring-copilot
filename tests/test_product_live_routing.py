"""SPEC-CONF CONF-7 (Issue #88), DD-CONF-17 (3) to (6) with CL-CONF-16 to CL-CONF-19
(decision-20261204-issue88-qda): new route requests of the product's resolver in `live`, the backend's
one routing engine and `live_routing = True`.

Everything is synthetic (section 6.0, H-2):
- the anchors, vocabulary and places are those of tests/test_product_resolver.py (invented points
  near 10 deg N, 20 deg E, `合成...` names, `SYN-CONF-*` codes), and for the run through the Planner
  the PLN-6 world of tests/test_integration_pln.py (positions within 1 degree of 0 deg N, 0 deg E);
- the routing engine is `routing.ValhallaClient` over the transport double `FakeEngine` of
  tests/test_routing_engine.py, answering synthetic route, road attribute and status replies; the
  clocks give 2030 times (the PLN-6 world keeps its own synthetic date);
- route snapshot folders are under pytest's `tmp_path`; the backend's configuration is the CONF-1
  world of tests/product_synthetic.py under `tmp_path`, with a `.env` holding only the fake key
  `sk-test-not-a-key` and an injected `client_factory`.
These results show what the program does with these synthetic inputs and scripted replies only; they
are not routes of any real road and not results on real files.

No test opens a network connection: every socket use fails (the AppTest test uses the loopback-only
socket pair of tests/app_support.py, with `connect` and `create_connection` refused). No test reads
the environment's key, makes an Anthropic client or spends anything.
"""
from __future__ import annotations

import ast
import copy
import json
import socket
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import app_support
import product_synthetic as P
from app_support import apptest_socketpair, no_network_no_llm  # noqa: F401 - fixtures for the AppTest test
import test_integration_pln as integ
import test_integration_rte as rte
import test_product_resolver as res
import test_routing_engine as eng
from moto_copilot import plan
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import ResolvedRoute
from moto_copilot.product import backend as B
from moto_copilot.product import resolver as R
from moto_copilot.product.keys import API_KEY_NAME
from moto_copilot.product.resolver import GpxHolder, ProductResolver
from moto_copilot.routing import (
    EngineRouteRequest,
    RouteFailure,
    SnapshotStore,
    TransportError,
    ValhallaClient,
)
from moto_copilot.routing import http_transport

import mtc_app.form as F
import mtc_app.results as RS
import mtc_app.texts as T

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PRODUCT_DIR = SRC / "moto_copilot" / "product"
TAIPEI = timezone(timedelta(hours=8))
T0 = datetime(2030, 1, 5, 9, 0, tzinfo=TAIPEI)            # a synthetic 2030 time
NEW_ENGINE_MESSAGE = "ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)"
APPTEST = {"test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off"}


# ================================================================ AC(6): no network

class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def guard(request, monkeypatch):
    """AC(6): every socket use fails; the AppTest test (named in `APPTEST`) uses the guard of
    tests/app_support.py instead (its event loop needs a loopback socket pair). The key of the
    developer's environment is removed (restored at teardown)."""
    for name in (API_KEY_NAME, "ANTHROPIC_BASE_URL"):
        monkeypatch.setenv(name, "unset-by-the-test")
        monkeypatch.delenv(name)
    if request.node.originalname in APPTEST:
        yield request.getfixturevalue("apptest_socketpair")
        return

    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a CONF-7 test")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
    yield None


def test_ac6_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    with pytest.raises(_NetworkUsed):
        socket.getaddrinfo("valhalla1.openstreetmap.de", 443)


# ================================================================ helpers

def folder_of(tmp_path: Path, name: str = "snapshots") -> Path:
    folder = tmp_path / name
    folder.mkdir()
    return folder


def files_of(folder: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}


class Clock:
    """The resolver's clock: always `value`; counts its calls."""

    def __init__(self, value: datetime) -> None:
        self.value, self.calls = value, 0

    def __call__(self) -> datetime:
        self.calls += 1
        return self.value


class ExplodingClock:
    calls = 0

    def __call__(self):
        ExplodingClock.calls += 1
        raise AssertionError("the resolver's clock must not be called here")


def send_codes(name: str) -> list[tuple[str, str]]:
    """CL-CONF-17: (code, role) of the outbound positions of a case of tests/test_product_resolver.py."""
    trip_type, destination, via, _ = res.ALL_CASES[name]
    origin = res.START_ANCHOR if name in res.START_CASES else res.ORIGIN
    end = destination["entry_ref_id"] or destination["ref_id"]
    return [(origin, "origin")] + [(c, "via") for c in via] + [(end, "destination")]


def transport_for(name: str, *, road_names=("合成路一", "合成路二"), statuses=None) -> eng.FakeEngine:
    """Synthetic engine replies for one case: a line along y = 0 from the origin's x to the end's x,
    and the return along y = 30 (both within 200 m of every position, in order)."""
    trip_type, _, _, end_x = res.ALL_CASES[name]
    start_x = res.POSITIONS_X[res.START_ANCHOR if name in res.START_CASES else res.ORIGIN]
    out_points = res.line(start_x, 0, end_x, 0)
    routes = [eng.reply(eng.route_body(out_points, names=road_names))]
    traces = [eng.reply(eng.trace_body(out_points, names=road_names[:1]))]
    if trip_type == "round_trip":
        back_points = res.line(end_x, 30, start_x, 30)
        routes.append(eng.reply(eng.route_body(back_points, names=road_names)))
        traces.append(eng.reply(eng.trace_body(back_points, names=road_names[:1])))
    return eng.FakeEngine(routes=routes, traces=traces, statuses=statuses)


def engine_of(transport, start: datetime = T0 - timedelta(minutes=5)) -> ValhallaClient:
    return ValhallaClient(transport, clock=eng.Clock(start))


def live_resolver(store, transport, *, now=T0, start_anchor=None, anchors=None, holder=None, engine_start=None):
    clock = Clock(now)
    engine = engine_of(transport, engine_start or now - timedelta(minutes=5))
    resolver = ProductResolver(store, res.ANCHORS if anchors is None else anchors, res.VOCAB,
                               GpxHolder() if holder is None else holder, engine,
                               start_anchor=start_anchor, clock=clock)
    return resolver, clock


def start_anchor_for(name: str):
    return res.START_OPTION if name in res.START_CASES else None


@pytest.fixture
def get_route_calls(monkeypatch):
    calls = []
    real = R.get_route

    def counting(req, **kwargs):
        calls.append((req, kwargs))
        return real(req, **kwargs)

    monkeypatch.setattr(R, "get_route", counting)
    return calls


# ================================================================ AC(3): live with an engine

def test_ac3a_a_snapshot_of_the_last_30_days_is_reused_without_a_request(tmp_path):
    folder = folder_of(tmp_path)
    store = SnapshotStore(folder)
    first_transport = transport_for("via")
    resolver, clock = live_resolver(store, first_transport)
    first = resolver(res.case_request("via"), "live")
    assert type(first) is ResolvedRoute and first.route.route_source == "routing"
    assert first_transport.actions() == ["route", "trace_attributes", "route", "trace_attributes", "status"]
    assert clock.calls == 1
    stored = files_of(folder)
    assert list(stored) == [f"{first.route.snapshot_id}.json"]          # the new snapshot, in tmp_path
    assert first.snapshot == store.load(first.route.snapshot_id)

    silent = eng.FakeEngine(statuses=[])                                 # no reply at all
    again, clock2 = live_resolver(store, silent, now=T0 + timedelta(days=29))
    second = again(res.case_request("via"), "live")
    assert type(second) is ResolvedRoute
    assert second.route == first.route and second.route.snapshot_id == first.route.snapshot_id
    assert silent.calls == [] and clock2.calls == 1
    assert files_of(folder) == stored


def test_ac3b_an_expired_snapshot_makes_one_new_request_and_a_new_file(tmp_path):
    folder = folder_of(tmp_path)
    store = SnapshotStore(folder)
    first = live_resolver(store, transport_for("round_trip"))[0](res.case_request("round_trip"), "live")
    before = files_of(folder)
    later = transport_for("round_trip", road_names=("合成路三", "合成路四"))
    resolver, _ = live_resolver(store, later, now=T0 + timedelta(days=31))
    second = resolver(res.case_request("round_trip"), "live")
    assert type(second) is ResolvedRoute
    assert later.actions() == ["route", "trace_attributes", "route", "trace_attributes", "status"]
    after = files_of(folder)
    assert set(after) == set(before) | {f"{second.route.snapshot_id}.json"} and len(after) == 2
    assert all(after[name] == data for name, data in before.items())   # the old file is not touched
    assert second.route.snapshot_id != first.route.snapshot_id
    assert second.snapshot == store.load(second.route.snapshot_id)


@pytest.mark.parametrize("failure", ["unreachable", "error_reply"])
def test_ac3c_an_engine_failure_is_the_route_error_and_never_the_expired_snapshot(tmp_path, failure):
    folder = folder_of(tmp_path)
    store = SnapshotStore(folder)
    live_resolver(store, transport_for("one_way"))[0](res.case_request("one_way"), "live")
    before = files_of(folder)
    if failure == "unreachable":
        broken = eng.FakeEngine(routes=[TransportError("synthetic")])
    else:
        broken = eng.FakeEngine(routes=[eng.reply({"error": "synthetic"}, status=500)])
    resolver, _ = live_resolver(store, broken, now=T0 + timedelta(days=31))
    got = resolver(res.case_request("one_way"), "live")
    assert type(got) is RouteFailure and got.code == "routing_unavailable"
    assert broken.actions() == ["route"]
    assert files_of(folder) == before


@pytest.mark.parametrize("name", ["one_way", "round_trip", "via", "road", "start_one_way", "start_round_trip"])
def test_ac3d_the_request_positions_follow_cl_conf_17_and_cl_conf_18(tmp_path, name, get_route_calls):
    store = SnapshotStore(folder_of(tmp_path))
    transport = transport_for(name)
    resolver, _ = live_resolver(store, transport, start_anchor=start_anchor_for(name))
    got = resolver(res.case_request(name), "live")
    assert type(got) is ResolvedRoute
    trip_type = res.ALL_CASES[name][0]
    outbound = send_codes(name)
    expected = {"outbound": outbound}
    if trip_type == "round_trip":
        expected["return"] = list(reversed(outbound))                   # roles stay with their places
    (req, kwargs), = get_route_calls
    assert type(req) is EngineRouteRequest and set(kwargs) == {"store", "client", "now"}
    assert kwargs["store"] is store and kwargs["now"] == T0
    assert set(req.positions) == set(expected)
    for direction, items in expected.items():
        given = req.positions[direction]
        assert [(p["ref_id"], p["role"]) for p in given] == items
        for p, (code, _) in zip(given, items):
            assert set(p) == {"ref_id", "role", "lat", "lon"}
            assert p["lat"] is res.ANCHORS[code]["lat"] and p["lon"] is res.ANCHORS[code]["lon"]   # as given
    # what went to the engine: only lat, lon and the location type, in that order, per direction
    sent = [c for c in transport.calls if c.action == "route"]
    assert len(sent) == len(expected)
    for call, direction in zip(sent, expected):
        coords = [(loc["lat"], loc["lon"]) for loc in call.body["locations"]]
        assert coords == [(float(res.ANCHORS[c]["lat"]), float(res.ANCHORS[c]["lon"])) for c, _ in expected[direction]]
        assert all(set(loc) == {"lat", "lon", "type"} for loc in call.body["locations"])
    road_point = (float(res.ANCHORS[res.ROAD]["lat"]), float(res.ANCHORS[res.ROAD]["lon"]))
    for call in transport.calls:
        raw = call.raw.decode("utf-8")
        # (`"name"` as a JSON key: the fixed attribute filter of trace_attributes holds "edge.names")
        for text in ("SYN-", "合成", "ref_id", "role", "origin", "destination", '"name"'):
            assert text not in raw, (call.action, text)
        if call.action == "route":
            assert road_point not in [(loc["lat"], loc["lon"]) for loc in call.body["locations"]]


def test_ac3d_the_waypoints_are_those_of_snapshot_mode(tmp_path):
    store = SnapshotStore(folder_of(tmp_path))
    got = live_resolver(store, transport_for("via"))[0](res.case_request("via"), "live")
    a = {"name": res.NAMES[res.VIA_A], **res.ANCHORS[res.VIA_A]}
    b = {"name": res.NAMES[res.VIA_B], **res.ANCHORS[res.VIA_B]}
    assert got.waypoints == {"outbound": [a, b], "return": [b, a]}


def test_ac3d_a_road_destination_sends_its_entry_and_keys_on_the_road(tmp_path, get_route_calls):
    store = SnapshotStore(folder_of(tmp_path))
    live_resolver(store, transport_for("road"))[0](res.case_request("road"), "live")
    (req, _), = get_route_calls
    assert req.destination == {"ref_id": res.ROAD, "entry_ref_id": res.ENTRY_W}
    assert set(req.definitions) == {res.ORIGIN, res.VIA_A, res.ROAD, res.ENTRY_W}
    assert [p["ref_id"] for p in req.positions["outbound"]] == [res.ORIGIN, res.VIA_A, res.ENTRY_W]


# (3e): through the Planner (CR-R3: SPEC-APP RS-5 with `adopted_conditions.data_mode`)

def pln_live_resolver(store, transport, engine_start):
    engine = ValhallaClient(transport, clock=eng.Clock(engine_start))
    return ProductResolver(store, res.PLN_ANCHORS, res.PLN_VOCAB, GpxHolder(), engine, clock=Clock(integ.NOW))


def pln_transport():
    return eng.round_trip_engine(out=eng.route_body(rte.OUT), back=eng.route_body(rte.ENGINE_BACK),
                                 out_trace=eng.trace_body(rte.OUT), back_trace=eng.trace_body(rte.ENGINE_BACK))


def pln_live_result(resolver) -> dict:
    planner = integ.ScriptedTransport(integ.plain_reply(), integ.explain_reply("計畫狀態：CONDITIONAL。"))
    ctx = integ.context(planner, resolver=resolver, vocabulary=res.PLN_VOCAB)
    outcome = start_plan(integ.form(free_text=res.PLN_TEXT, data_mode="live"), ctx)
    assert type(outcome) is PlanOutcome
    result = integ.outcome_result(outcome)               # validate_plan_response == [], no coordinates
    assert plan.validate_plan_response(result) == []
    return result


def test_ac3e_a_new_route_through_start_plan_is_live_and_has_no_snapshot_label(tmp_path):
    folder = folder_of(tmp_path)
    transport = pln_transport()
    result = pln_live_result(pln_live_resolver(SnapshotStore(folder), transport, integ.NOW))
    assert result["result_kind"] == "plan"
    assert result["adopted_conditions"]["data_mode"] == "live"
    assert result["route"]["route_source"] == "routing"
    assert list(files_of(folder)) == [f"{result['route']['snapshot_id']}.json"]
    assert transport.actions() == ["route", "trace_attributes", "route", "trace_attributes", "status"]
    assert RS.snapshot_label_time(result) == (False, None)             # CR-R3: a new route, no label


def test_ac3e_a_reused_route_through_start_plan_has_the_snapshot_label(tmp_path):
    folder = folder_of(tmp_path)
    store = SnapshotStore(folder)
    earlier = integ.NOW - timedelta(days=2)
    pln_live_resolver(store, pln_transport(), earlier)(
        {"trip_type": "round_trip", "origin": res.place("SYN-ORIGIN", name="合成出發廣場"),
         "destination": res.place("SYN-DEST", name="合成目的地"), "via": [res.place("SYN-VIA-A", name="合成中途站")],
         "target_gpx_ref": None, "target_gpx_turnaround_km": None}, "live")
    before = files_of(folder)
    silent = eng.FakeEngine(statuses=[])
    result = pln_live_result(pln_live_resolver(store, silent, integ.NOW))
    assert result["result_kind"] == "plan" and result["adopted_conditions"]["data_mode"] == "live"
    assert silent.calls == [] and files_of(folder) == before
    shown, when = RS.snapshot_label_time(result)                         # CR-R3: reused within 30 days
    assert shown is True and when is not None


# (3f): Snapshot Mode and the target route GPX do not use the engine or the clock

@pytest.mark.parametrize("name", list(res.ALL_CASES))
def test_ac3f_snapshot_mode_with_an_engine_is_as_without_one(tmp_path, name):
    store = SnapshotStore(folder_of(tmp_path))
    res.store_case(store, name)
    before = files_of(store.directory)
    start = start_anchor_for(name)
    without = ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), start_anchor=start)
    transport = eng.FakeEngine(statuses=[])
    ExplodingClock.calls = 0
    with_engine = ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), engine_of(transport),
                                  start_anchor=start, clock=ExplodingClock())
    assert with_engine(res.case_request(name), "snapshot") == without(res.case_request(name), "snapshot")
    assert transport.calls == [] and ExplodingClock.calls == 0
    assert files_of(store.directory) == before


@pytest.mark.parametrize("data_mode", ["snapshot", "live"])
def test_ac3f_a_target_gpx_with_an_engine_is_as_without_one(tmp_path, data_mode):
    store = SnapshotStore(folder_of(tmp_path))
    data = eng.gpx(rte.OUT + rte.GPX_BACK)
    holders = [GpxHolder(), GpxHolder()]
    refs = [h.put(data) for h in holders]
    transport = eng.FakeEngine(statuses=[])
    ExplodingClock.calls = 0
    without = ProductResolver(store, res.ANCHORS, res.VOCAB, holders[0])
    with_engine = ProductResolver(store, res.ANCHORS, res.VOCAB, holders[1], engine_of(transport),
                                  clock=ExplodingClock())
    rr = res.request("round_trip", gpx=refs[0])
    expected = without(copy.deepcopy(rr), data_mode)
    assert type(expected) is ResolvedRoute and expected.route.route_source == "target_gpx"
    assert with_engine(copy.deepcopy(rr), data_mode) == expected
    assert transport.calls == [] and ExplodingClock.calls == 0 and files_of(store.directory) == {}


# ================================================================ AC(4): places without anchors

def _without(code: str) -> dict:
    return {k: v for k, v in res.ANCHORS.items() if k != code}


AC4_CASES = {
    "origin_without_anchor": (dict(origin=res.place(res.NO_ANCHOR)), None, None),
    "destination_without_anchor": (dict(destination=res.place(res.NO_ANCHOR)), None, None),
    "via_without_anchor": (dict(via=(res.VIA_A, res.NO_ANCHOR)), None, None),
    "road_entry_without_anchor": (dict(destination=res.road(res.ENTRY_E)), None, None),
    "road_code_without_anchor": (dict(destination=res.road()), _without(res.ROAD), None),
    "not_in_the_vocabulary": (dict(destination=res.place(res.ONLY_ANCHOR, name="合成只有錨點")), None, None),
    "start_anchor_not_given": (dict(origin=res.START_PLACE), None, None),
    "start_anchor_other_code": (dict(origin=res.place(res.START_OTHER, kind="start_anchor")), None, res.START_OPTION),
    "start_anchor_without_anchor": (dict(origin=res.START_PLACE), res.ANCHORS_WITHOUT_START, res.START_OPTION),
    "start_anchor_as_destination": (dict(destination=res.START_PLACE), None, res.START_OPTION),
    "start_anchor_as_via": (dict(via=()), None, res.START_OPTION),
}


@pytest.mark.parametrize("case", list(AC4_CASES))
def test_ac4_a_place_without_an_anchor_is_routing_unavailable_with_no_request(tmp_path, case, get_route_calls):
    folder = folder_of(tmp_path)
    changes, anchors, start = AC4_CASES[case]
    rr = res.request("round_trip", **changes)
    if case == "start_anchor_as_via":
        rr["via"] = [copy.deepcopy(res.START_PLACE)]
    transport = eng.FakeEngine(statuses=[])
    resolver, clock = live_resolver(SnapshotStore(folder), transport, anchors=anchors, start_anchor=start)
    assert resolver(rr, "live") == RouteFailure("routing_unavailable")
    assert transport.calls == [] and clock.calls == 0 and get_route_calls == []
    assert files_of(folder) == {}


def test_ac4_live_without_an_engine_is_still_routing_unavailable(tmp_path, get_route_calls):
    store = SnapshotStore(folder_of(tmp_path))
    res.store_case(store, "via")
    clock = Clock(T0)
    resolver = ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), clock=clock)
    assert resolver(res.case_request("via"), "live") == RouteFailure("routing_unavailable")
    assert get_route_calls == [] and clock.calls == 0


# ================================================================ the resolver's arguments

def test_the_resolver_takes_only_a_routing_engine_and_a_callable_clock(tmp_path):
    store = SnapshotStore(folder_of(tmp_path))
    for bad in (object(), eng.FakeEngine(), "engine", http_transport.https_transport):
        with pytest.raises(ValueError) as caught:
            ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), bad)
        assert str(caught.value) == NEW_ENGINE_MESSAGE
    for bad in (1, "clock", T0):
        with pytest.raises(TypeError) as caught:
            ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), clock=bad)
        assert str(caught.value) == "ProductResolver clock must be callable or None"
    transport = eng.FakeEngine(statuses=[])
    made = ProductResolver(store, res.ANCHORS, res.VOCAB, GpxHolder(), engine_of(transport), clock=Clock(T0))
    assert transport.calls == []
    assert repr(made) == f"ProductResolver(anchors={len(res.ANCHORS)}, places={len(res.VOCAB.options)}, " \
                         "held_gpx=0, start_anchor=0)"


def test_a_clock_value_without_a_time_zone_is_an_exception_not_a_route(tmp_path):
    """CL-CONF-19 (2): the resolver does not check the clock's value; `get_route` raises (the run turns
    any exception into `routing_unavailable`, DD-PLN-5)."""
    store = SnapshotStore(folder_of(tmp_path))
    resolver, _ = live_resolver(store, transport_for("one_way"), now=datetime(2030, 1, 5, 9, 0))
    with pytest.raises(Exception) as caught:
        resolver(res.case_request("one_way"), "live")
    text = str(caught.value)
    for value in res.ANCHORS.values():
        assert str(value["lat"]) not in text
    assert files_of(store.directory) == {}


# ================================================================ AC(5): the backend and the switch

class _URL:
    scheme, host, port = "https", "api.anthropic.com", None


class FakeClient:
    """The injected client of `AnthropicTransport`: never called here."""

    def __init__(self, **options) -> None:
        self.base_url = _URL()
        self.messages = self

    def create(self, **kwargs):
        raise AssertionError("no Planner call is expected in this test")


@pytest.fixture
def conf_world(tmp_path, tmp_path_factory):
    return P.World(tmp_path / "conf", P.store_template(tmp_path_factory))


def backend_of(world, tmp_path, **kwargs) -> B.ConfiguredBackend:
    env = tmp_path / "synthetic.env"
    env.write_text(f"{API_KEY_NAME}={P.FAKE_KEY}\n", encoding="utf-8")
    return B.load_backend(world.config_path, env_file=env, client_factory=FakeClient, clock=lambda: P.NOW, **kwargs)


def test_ac5_the_backend_has_live_routing_and_one_engine_over_the_given_transport(conf_world, tmp_path):
    transport = eng.FakeEngine(statuses=[])
    backend = backend_of(conf_world, tmp_path, route_transport=transport)
    assert backend.live_routing is True and B.ConfiguredBackend.live_routing is True
    assert backend.readiness() == ()
    first = backend.new_context(request_id="REQ-CONF7-1", now=P.NOW)
    second = backend.new_context(request_id="REQ-CONF7-2", now=P.NOW)
    r1, r2 = first.resolve_route, second.resolve_route
    assert type(r1) is ProductResolver and type(r2) is ProductResolver and r1 is not r2
    assert r1._engine is r2._engine is backend._engine                 # one engine per backend
    assert type(backend._engine) is ValhallaClient and backend._engine._transport is transport
    assert backend._engine._clock is backend._clock and r1._clock is backend._clock   # CL-CONF-19
    assert transport.calls == []                                       # making it sends nothing


def test_ac5_without_a_transport_the_engine_uses_the_real_https_transport(conf_world, tmp_path):
    backend = backend_of(conf_world, tmp_path)
    assert backend._engine._transport is http_transport.https_transport   # compared only, nothing is sent
    assert backend._engine.endpoint == http_transport.VALHALLA_ENDPOINT


def test_ac5_a_route_transport_that_is_not_callable_is_refused(conf_world, tmp_path):
    for bad in (1, "transport", object()):
        with pytest.raises(TypeError) as caught:
            backend_of(conf_world, tmp_path, route_transport=bad)
        assert caught.value.__cause__ is None and caught.value.__context__ is None
        assert str(caught.value) == "load_backend route_transport must be callable or None"


def test_ac5_a_broken_configuration_has_no_engine(tmp_path):
    broken = tmp_path / "broken.json"
    broken.write_bytes(b"{not json")
    backend = B.load_backend(broken, route_transport=eng.FakeEngine(statuses=[]))
    assert backend._engine is None and backend.live_routing is True


def test_ac5_a_broken_configuration_loads_no_network_module(tmp_path):
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from moto_copilot.product import backend as B; "
            "b = B.load_backend(sys.argv[2]); "
            "print(b._engine is None, 'moto_copilot.routing.http_transport' in sys.modules)")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(SRC), str(tmp_path / "missing.json")],
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == ["True", "False"]


def test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off(conf_world, tmp_path):
    backend = backend_of(conf_world, tmp_path, route_transport=eng.FakeEngine(statuses=[]))
    app_support.STUB.clear()
    app_support.STUB["backend"] = backend
    try:
        at = app_support.stub_test().run()
        assert not at.exception
        toggle = at.toggle(key=F.K_SNAPSHOT)
        assert toggle.proto.disabled is False
        assert T.TX_CONF_SNAPSHOT_ONLY not in app_support.page_strings(at)
        for wanted in (True, False, True):
            at.session_state[F.K_SNAPSHOT] = wanted
            at.run()
            assert not at.exception
            assert at.toggle(key=F.K_SNAPSHOT).value is wanted                 # it stays as set
            assert at.toggle(key=F.K_SNAPSHOT).proto.disabled is False
    finally:
        app_support.STUB.clear()


# ================================================================ imports and guards

def _tree(name: str) -> ast.Module:
    return ast.parse((PRODUCT_DIR / name).read_text(encoding="utf-8"))


def _http_transport_imports(tree: ast.Module) -> list[ast.ImportFrom | ast.Import]:
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and "http_transport" in (node.module or "").split("."):
            found.append(node)
        elif isinstance(node, ast.ImportFrom) and any(a.name == "http_transport" for a in node.names):
            found.append(node)
        elif isinstance(node, ast.Import) and any("http_transport" in a.name.split(".") for a in node.names):
            found.append(node)
    return found


def test_the_backend_imports_the_transport_once_inside_a_function():
    tree = _tree("backend.py")
    found = _http_transport_imports(tree)
    assert len(found) == 1
    node = found[0]
    assert isinstance(node, ast.ImportFrom) and node.level == 2 and node.module == "routing.http_transport"
    assert [a.name for a in node.names] == ["valhalla_client"] and node.names[0].asname is None
    assert node not in tree.body                                         # not at module level
    holders = [f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
               and any(n is node for n in ast.walk(f))]
    assert len(holders) == 1
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and "valhalla" in node.module.split("."):
            raise AssertionError("backend.py imports routing.valhalla")


def test_the_resolver_imports_no_transport_and_no_valhalla_module():
    tree = _tree("resolver.py")
    assert _http_transport_imports(tree) == []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            assert "valhalla" not in (node.module or "").split("."), node.module


def test_python_isolated_import_of_the_backend_loads_no_transport():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import moto_copilot.product.backend; "
            "import moto_copilot.product.resolver; "
            "print('moto_copilot.routing.http_transport' in sys.modules, 'http.client' in sys.modules, "
            "'ssl' in sys.modules)")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(SRC)], capture_output=True, text=True,
                         timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split()[0] == "False"


def test_lf_line_endings():
    for path in (Path(__file__), PRODUCT_DIR / "resolver.py", PRODUCT_DIR / "backend.py"):
        assert b"\r\n" not in path.read_bytes(), path.name
