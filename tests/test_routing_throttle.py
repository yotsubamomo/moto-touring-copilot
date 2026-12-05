"""SPEC-CONF CONF-7 (Issue #88), DD-CONF-17 (1), (2): the throttle and the User-Agent of
routing/http_transport.py (TI-RTE-THROTTLE, TI-LIC-UA; D-49 = Q-CONF-2 (A)).

No test sends a network request: `http.client.HTTPSConnection` is replaced with a stand-in, and an
autouse fixture makes every socket call fail (AC(6)). The throttle under test is a
`RequestThrottle` with an injected clock and sleep, put in place of the module's `THROTTLE`, so the
real `https_transport` is what is called. Bodies and replies are synthetic placeholders; the host
names are the default endpoint's and reserved `.invalid` / `.example` names.
"""
from __future__ import annotations

import http.client
import json
import re
import socket
import threading
import time
from pathlib import Path

import pytest

from moto_copilot.routing import (
    USER_AGENT as CLIENT_USER_AGENT,
    VALHALLA_ENDPOINT,
    AdoptedRoute,
    HttpResponse,
    SnapshotStore,
    TransportError,
    get_route,
)
from moto_copilot.routing import http_transport
from moto_copilot.routing.http_transport import (
    MIN_INTERVAL_S,
    WIRE_USER_AGENT,
    RequestThrottle,
    https_transport,
    valhalla_client,
)

import test_routing_engine as eng

HOST = "valhalla1.openstreetmap.de"
CLIENT_HEADERS = {"Content-Type": "application/json", "User-Agent": CLIENT_USER_AGENT}
ONE_SECOND = 1.0  # DD-CONF-17 (1), D-49: a literal, so a changed MIN_INTERVAL_S cannot hide
EXPECTED_USER_AGENT = "moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


class FakeClock:
    """A monotonic clock in seconds that moves only when `sleep` (or `advance`) is called."""

    def __init__(self, start: float = 1000.0):
        self._now = start
        self._lock = threading.Lock()
        self.sleeps: list[float] = []

    def now(self) -> float:
        with self._lock:
            return self._now

    def sleep(self, seconds: float) -> None:
        with self._lock:
            self.sleeps.append(seconds)
            self._now += seconds

    def advance(self, seconds: float) -> None:
        with self._lock:
            self._now += seconds


class Wire:
    """Stand-in for `http.client.HTTPSConnection`: records when each request starts and ends (on the
    fake clock), how many requests are inside at once, and the headers; answers from a script."""

    def __init__(self, clock: FakeClock, *, hold_s: float = 0.0, busy_s: float = 0.0):
        self.clock = clock
        self.hold_s = hold_s          # real seconds a request stays inside (to expose concurrency)
        self.busy_s = busy_s          # fake seconds a request takes
        self.answers: list[tuple[int, bytes]] = []
        self.fail = None              # an exception raised by request()
        self.events: list[dict] = []
        self.active = 0
        self.max_active = 0
        self._lock = threading.Lock()

    def factory(self):
        wire = self

        class Connection:
            def __init__(self, host, port=None, timeout=None, context=None, **kwargs):
                self.host, self.port = host, port
                self.event = {"host": host, "port": port}

            def request(self, method, url, body=None, headers=None, **kwargs):
                with wire._lock:
                    wire.active += 1
                    wire.max_active = max(wire.max_active, wire.active)
                self.event.update(start=wire.clock.now(), path=url, headers=dict(headers or {}))
                if wire.hold_s:
                    time.sleep(wire.hold_s)
                if wire.busy_s:
                    wire.clock.advance(wire.busy_s)
                with wire._lock:
                    wire.active -= 1
                if wire.fail is not None:
                    self.event["end"] = wire.clock.now()
                    with wire._lock:
                        wire.events.append(self.event)
                    raise wire.fail

            def getresponse(self):
                event = self.event
                with wire._lock:
                    status, body = wire.answers.pop(0) if wire.answers else (200, b"{}")

                class Reply:
                    def read(self_inner):
                        return body

                Reply.status = status
                event["end"] = wire.clock.now()
                with wire._lock:
                    wire.events.append(event)
                return Reply()

            def close(self):
                pass

        return Connection

    def starts(self) -> list[float]:
        return sorted(e["start"] for e in self.events)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def throttle(monkeypatch, clock) -> RequestThrottle:
    injected = RequestThrottle(clock=clock.now, sleep=clock.sleep)
    monkeypatch.setattr(http_transport, "THROTTLE", injected)
    return injected


@pytest.fixture
def wire(monkeypatch, clock) -> Wire:
    stand_in = Wire(clock)
    monkeypatch.setattr(http.client, "HTTPSConnection", stand_in.factory())
    return stand_in


def gaps(values: list[float]) -> list[float]:
    return [b - a for a, b in zip(values, values[1:])]


# ================================================================ AC(1): the throttle

def test_ac1_three_requests_in_a_row_are_at_least_one_second_apart(throttle, wire, clock):
    for path in ("/route", "/trace_attributes", "/status"):
        assert https_transport(f"{VALHALLA_ENDPOINT}{path}", b"{}", CLIENT_HEADERS) == HttpResponse(200, b"{}")
    starts = [e["start"] for e in wire.events]
    assert len(starts) == 3 and starts == sorted(starts)
    assert all(gap >= ONE_SECOND for gap in gaps(starts)), gaps(starts)
    assert [e["path"] for e in wire.events] == ["/route", "/trace_attributes", "/status"]
    assert clock.sleeps and all(s > 0 for s in clock.sleeps)


def test_ac1_three_threads_are_sent_one_at_a_time_and_at_least_one_second_apart(throttle, monkeypatch, clock):
    stand_in = Wire(clock, hold_s=0.05)
    monkeypatch.setattr(http.client, "HTTPSConnection", stand_in.factory())
    barrier = threading.Barrier(3)
    results, errors = [], []

    def send(path):
        try:
            barrier.wait(timeout=10)
            results.append(https_transport(f"{VALHALLA_ENDPOINT}{path}", b"{}", CLIENT_HEADERS))
        except Exception as error:  # noqa: BLE001 - reported by the assertion below
            errors.append(error)

    threads = [threading.Thread(target=send, args=(p,)) for p in ("/route", "/trace_attributes", "/status")]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert errors == [] and len(results) == 3
    assert stand_in.max_active == 1                       # never two requests at once
    events = sorted(stand_in.events, key=lambda e: e["start"])
    assert len(events) == 3
    for earlier, later in zip(events, events[1:]):       # one after the other, not overlapping
        assert later["start"] >= earlier["end"] + ONE_SECOND
    assert all(gap >= ONE_SECOND for gap in gaps(stand_in.starts()))


def test_ac1_the_first_request_does_not_wait(throttle, wire, clock):
    https_transport(f"{VALHALLA_ENDPOINT}/status", b"{}", CLIENT_HEADERS)
    assert clock.sleeps == []


def test_ac1_the_interval_counts_from_the_end_of_the_previous_request(throttle, monkeypatch, clock):
    stand_in = Wire(clock, busy_s=0.4)
    monkeypatch.setattr(http.client, "HTTPSConnection", stand_in.factory())
    for _ in range(3):
        https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    events = stand_in.events
    for earlier, later in zip(events, events[1:]):
        assert later["start"] - earlier["end"] >= ONE_SECOND


def test_ac1_a_slow_request_makes_no_extra_wait(throttle, monkeypatch, clock):
    stand_in = Wire(clock, busy_s=1.5)
    monkeypatch.setattr(http.client, "HTTPSConnection", stand_in.factory())
    https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    clock.advance(MIN_INTERVAL_S)                         # a second already passed since it ended
    https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    assert clock.sleeps == []


def test_ac1_a_failed_request_still_counts(throttle, wire, clock):
    wire.fail = OSError("synthetic")
    with pytest.raises(TransportError):
        https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    wire.fail = None
    https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    assert len(wire.events) == 2
    assert wire.events[1]["start"] - wire.events[0]["end"] >= ONE_SECOND


@pytest.mark.parametrize("url, body, headers", [
    (f"http://{HOST}/route", b"{}", CLIENT_HEADERS),
    (f"{VALHALLA_ENDPOINT}/locate", b"{}", CLIENT_HEADERS),
    (f"{VALHALLA_ENDPOINT}/route", "{}", CLIENT_HEADERS),
    (f"{VALHALLA_ENDPOINT}/route", b"{}", {"Authorization": "Bearer synthetic"}),
])
def test_ac1_a_refused_call_neither_waits_nor_takes_a_turn(throttle, wire, clock, url, body, headers):
    https_transport(f"{VALHALLA_ENDPOINT}/status", b"{}", CLIENT_HEADERS)
    clock.advance(MIN_INTERVAL_S)
    with pytest.raises((ValueError, TypeError)):
        https_transport(url, body, headers)
    https_transport(f"{VALHALLA_ENDPOINT}/status", b"{}", CLIENT_HEADERS)
    assert clock.sleeps == [] and len(wire.events) == 2


def test_ac1_the_host_is_compared_without_case(throttle, wire, clock):
    https_transport(f"https://{HOST}/status", b"{}", CLIENT_HEADERS)
    https_transport(f"https://{HOST.upper()}/status", b"{}", CLIENT_HEADERS)
    assert gaps(wire.starts()) == [pytest.approx(ONE_SECOND)] and clock.sleeps


def test_ac1_a_route_through_the_client_is_throttled_at_every_request(throttle, wire, clock, tmp_path):
    replies = {
        "/route": [eng.route_body(eng.OUT_POINTS), eng.route_body(eng.BACK_POINTS)],
        "/trace_attributes": [eng.trace_body(eng.OUT_POINTS), eng.trace_body(eng.BACK_POINTS)],
        "/status": [eng.STATUS],
    }
    order = ["/route", "/trace_attributes", "/route", "/trace_attributes", "/status"]
    wire.answers = [(200, json.dumps(replies[p].pop(0), ensure_ascii=False).encode("utf-8")) for p in order]
    got = get_route(eng.engine_request(), store=SnapshotStore(tmp_path), client=valhalla_client(clock=eng.Clock()),
                    now=eng.NOW)
    assert isinstance(got, AdoptedRoute)
    assert [e["path"] for e in wire.events] == order
    assert all(gap >= ONE_SECOND for gap in gaps([e["start"] for e in wire.events]))


def test_ac1_the_module_throttle_uses_the_real_clock_and_one_second():
    assert MIN_INTERVAL_S == 1.0
    default = http_transport.THROTTLE
    assert type(default) is RequestThrottle
    assert default._clock is time.monotonic and default._sleep is time.sleep


def test_ac1_the_throttle_checks_its_arguments_and_its_repr_holds_no_host(throttle, wire):
    for bad in ({"clock": 1}, {"sleep": "x"}):
        with pytest.raises(TypeError):
            RequestThrottle(**bad)
    https_transport(f"{VALHALLA_ENDPOINT}/status", b"{}", CLIENT_HEADERS)
    text = repr(throttle)
    assert text == "RequestThrottle(hosts=1)" and HOST not in text


def test_ac1_the_throttle_runs_the_send_and_passes_its_result_and_errors():
    clock = FakeClock()
    gate = RequestThrottle(clock=clock.now, sleep=clock.sleep)
    assert gate.run("h.example", lambda: 7) == 7

    def boom():
        raise TransportError("synthetic")

    with pytest.raises(TransportError):
        gate.run("h.example", boom)
    assert clock.sleeps == [pytest.approx(ONE_SECOND)]


# ================================================================ AC(2): the User-Agent

def test_ac2_the_user_agent_is_the_q_conf_2_string():
    assert WIRE_USER_AGENT == EXPECTED_USER_AGENT
    assert "moto-touring-copilot" in WIRE_USER_AGENT
    assert "https://github.com/yotsubamomo/moto-touring-copilot" in WIRE_USER_AGENT


def test_ac2_the_user_agent_is_not_a_browser_and_holds_no_key_path_coordinate_or_email():
    text = WIRE_USER_AGENT
    assert text.isascii() and text.isprintable() and text.strip() == text and text
    lowered = text.lower()
    for word in ("mozilla", "chrome", "safari", "firefox", "gecko", "applewebkit", "edge", "opera", "msie",
                 "trident", "windows", "macintosh", "linux", "android", "iphone"):
        assert word not in lowered, word
    assert "@" not in text and "sk-" not in lowered and "key" not in lowered and "token" not in lowered
    assert "\\" not in text and not re.search(r"\b[A-Za-z]:[\\/]", text)   # no drive-letter path
    assert ".env" not in lowered and ".gpx" not in lowered and "/home/" not in lowered and "/users/" not in lowered
    assert not re.search(r"\d", text)                     # no coordinate, no number of any kind
    assert "\r" not in text and "\n" not in text


def test_ac2_the_wire_carries_the_user_agent_instead_of_the_clients(throttle, wire):
    https_transport(f"{VALHALLA_ENDPOINT}/route", b"{}", CLIENT_HEADERS)
    headers = wire.events[0]["headers"]
    assert headers == {"Content-Type": "application/json", "User-Agent": EXPECTED_USER_AGENT}
    assert CLIENT_USER_AGENT != EXPECTED_USER_AGENT


def test_ac2_the_user_agent_is_sent_even_when_the_client_gives_none(throttle, wire):
    https_transport(f"{VALHALLA_ENDPOINT}/status", b"{}", {"Content-Type": "application/json"})
    assert wire.events[0]["headers"] == {"Content-Type": "application/json", "User-Agent": EXPECTED_USER_AGENT}


def test_ac2_every_request_of_a_route_carries_the_user_agent(throttle, wire, tmp_path):
    replies = {
        "/route": [eng.route_body(eng.OUT_POINTS), eng.route_body(eng.BACK_POINTS)],
        "/trace_attributes": [eng.trace_body(eng.OUT_POINTS), eng.trace_body(eng.BACK_POINTS)],
        "/status": [eng.STATUS],
    }
    order = ["/route", "/trace_attributes", "/route", "/trace_attributes", "/status"]
    wire.answers = [(200, json.dumps(replies[p].pop(0), ensure_ascii=False).encode("utf-8")) for p in order]
    get_route(eng.engine_request(), store=SnapshotStore(tmp_path), client=valhalla_client(clock=eng.Clock()),
              now=eng.NOW)
    assert len(wire.events) == 5
    assert all(e["headers"]["User-Agent"] == EXPECTED_USER_AGENT for e in wire.events)


# ================================================================ AC(6) and the module

def test_ac6_the_network_guard_is_in_effect():
    with pytest.raises(AssertionError):
        socket.create_connection((HOST, 443))
    with pytest.raises(AssertionError):
        socket.getaddrinfo(HOST, 443)


def test_the_module_reads_no_environment_and_does_not_print_or_log():
    source = Path(http_transport.__file__).read_text(encoding="utf-8")
    for word in ("environ", "getenv", "print(", "import logging", "Mozilla"):
        assert word not in source, word


def test_lf_line_endings():
    for path in (Path(__file__), Path(http_transport.__file__)):
        assert b"\r\n" not in path.read_bytes(), path.name
