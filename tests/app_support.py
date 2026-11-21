"""Shared helpers of the SPEC-APP tests (SPEC-APP v1 section 6.0: the network guard, `app/` on
`sys.path`, synthetic inputs). Everything here is synthetic; nothing reads `data/`, a GPX file or
`experiments/`.

- `no_network_no_llm`: a fixture (import it into a test module to use it) that makes
  `socket.socket.connect` and `socket.create_connection` raise, and puts a fake `anthropic` module
  in `sys.modules` whose `Anthropic` counts every construction; the count must stay 0 (E-4).
- `preset_form(preset, extras)`: the `PlanForm` of a demo case's preset, composed as FI-4 says
  (date and times in `+08:00`, an empty trip description is None, Snapshot Mode).
- AppTest helpers (added by APP-2): `app_test`, `stub_test` with `STUB`, `walk`, `node_strings`,
  `page_strings` (see their section at the end).
- The result area alone (added by APP-3): `RESULTS`, `result_test` (see its section at the end).
"""
from __future__ import annotations

import socket
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
APP_DIR = ROOT / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

PLUS8 = timezone(timedelta(hours=8))


class NetworkUsed(AssertionError):
    """A test tried to open a network connection."""


ANTHROPIC_CLIENTS: list[int] = []


@pytest.fixture
def no_network_no_llm(monkeypatch):
    """E-4 (see the module text)."""
    def refuse(*args, **kwargs):
        raise NetworkUsed("network use in a SPEC-APP test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)

    class CountingAnthropic:
        def __init__(self, *args, **kwargs):
            ANTHROPIC_CLIENTS.append(1)

    fake = types.ModuleType("anthropic")
    fake.Anthropic = CountingAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", fake)
    ANTHROPIC_CLIENTS.clear()
    yield ANTHROPIC_CLIENTS
    assert ANTHROPIC_CLIENTS == [], "an anthropic.Anthropic client was created"


def preset_form(preset, extras, *, data_mode: str = "snapshot"):
    """FI-4: the `PlanForm` of a demo preset with the backend's `FormExtras`."""
    from moto_copilot.planner.form import PlanForm

    def at(value):
        return datetime.combine(preset.plan_date, value, tzinfo=PLUS8)

    return PlanForm(plan_date=preset.plan_date, earliest_departure=at(preset.earliest_departure),
                    latest_arrival=at(preset.latest_arrival), start_fuel_pct=preset.start_fuel_pct,
                    trip_type=preset.trip_type, free_text=preset.free_text or None,
                    target_gpx_ref=extras.target_gpx_ref, target_gpx_turnaround_km=None,
                    data_mode=data_mode)


# ================================================================ AppTest helpers (APP-2; synthetic only)
#
# - `app_test(entry)`: an AppTest of `app/<entry>` (headless; no server is started).
# - `STUB` and `STUB_SCRIPT`: a page script that renders `mtc_app.page.render(STUB["backend"],
#   demo=STUB.get("demo"))`, for tests that need a test backend (`AppTest.from_string`).
# - `walk(node)`: every node of an AppTest tree, depth first, in page order.
# - `node_strings(node)`: the visible strings of one node (labels, values, bodies, options) and its
#   protobuf text, so that a search for an ASCII marker covers every field of the element.

APP_TIMEOUT = 120
STUB: dict = {}
STUB_SCRIPT = (
    "from app_support import STUB\n"
    "from mtc_app import page\n"
    "page.render(STUB['backend'], demo=STUB.get('demo'))\n"
)


def app_test(entry: str):
    from streamlit.testing.v1 import AppTest

    return AppTest.from_file(str(APP_DIR / entry), default_timeout=APP_TIMEOUT)


def stub_test():
    from streamlit.testing.v1 import AppTest

    return AppTest.from_string(STUB_SCRIPT, default_timeout=APP_TIMEOUT)


def walk(node):
    yield node
    children = getattr(node, "children", None)
    if isinstance(children, dict):
        for child in children.values():
            yield from walk(child)


def node_strings(node) -> list[str]:
    found = []
    for name in ("label", "value", "body", "placeholder", "help", "name"):
        try:
            value = getattr(node, name)
        except Exception:  # noqa: BLE001 - a node without that field
            continue
        if isinstance(value, (str, int, float)) and not isinstance(value, bool):
            found.append(str(value))
    try:
        options = node.options
    except Exception:  # noqa: BLE001
        options = None
    if isinstance(options, (list, tuple)):
        found.extend(str(o) for o in options)
    proto = getattr(node, "proto", None)
    if proto is not None:
        found.append(str(proto))
    return found


def page_strings(at) -> str:
    """Every string of every node of the page, joined (for "does not appear anywhere" checks)."""
    return "\n".join(s for node in walk(at._tree) for s in node_strings(node))


# ================================================================ E-4 for AppTest on Windows (APP-2)
#
# AppTest makes an asyncio event loop for every script runner. On Windows the proactor loop calls
# `socket.socketpair()`, which the standard library emulates with a TCP connection between two
# sockets of this process on 127.0.0.1 (`socket.py`, the fallback `socketpair`); with
# `no_network_no_llm` active that `connect` raises and no AppTest can run. `apptest_socketpair`
# keeps both refusals of `no_network_no_llm` unchanged and replaces only `socket.socketpair` with
# the same emulation, whose one connection goes, through the connect captured below, to the
# listening socket it has just made on 127.0.0.1; it then checks that the accepted peer is its own
# client socket. Every other `connect` and `create_connection` still raises (tested in
# `tests/test_app_page.py`). On platforms with a native socketpair nothing is replaced.

_REAL_CONNECT = socket.socket.connect


def loopback_socketpair(family=socket.AF_INET, type=socket.SOCK_STREAM, proto=0):
    """`socket.socketpair` as the standard library emulates it, connecting only to its own
    listener on 127.0.0.1 (see the section text)."""
    if family != socket.AF_INET or type != socket.SOCK_STREAM or proto != 0:
        raise NetworkUsed("only the AF_INET stream socketpair of the event loop is allowed")
    listener = socket.socket(family, type, proto)
    try:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        address = listener.getsockname()[:2]
        client = socket.socket(family, type, proto)
        try:
            client.setblocking(False)
            try:
                _REAL_CONNECT(client, address)
            except (BlockingIOError, InterruptedError):
                pass
            client.setblocking(True)
            server, _ = listener.accept()
            if server.getpeername()[:2] != client.getsockname()[:2]:
                server.close()
                raise NetworkUsed("the socketpair peer is not its own client socket")
        except BaseException:
            client.close()
            raise
    finally:
        listener.close()
    return server, client


@pytest.fixture
def apptest_socketpair(no_network_no_llm, monkeypatch):
    """`no_network_no_llm` plus the loopback-only `socket.socketpair` on Windows (see above)."""
    if sys.platform == "win32":
        monkeypatch.setattr(socket, "socketpair", loopback_socketpair)
    yield no_network_no_llm


# ================================================================ the result area alone (APP-3; synthetic only)
#
# - `RESULTS` and `result_test()`: a page script that draws only what `mtc_app.results` draws for
#   `RESULTS["result"]` (a PlanResult dict) with `RESULTS.get("meta")` and `RESULTS.get("mode")`:
#   the route area (an `st.empty()`, PG-1 item 6) and the two tabs. For tests of synthetic dicts and
#   of the result area apart from the form (AppTest; headless, no server).

RESULTS: dict = {}
RESULT_SCRIPT = (
    "import streamlit as st\n"
    "from app_support import RESULTS\n"
    "from mtc_app import results\n"
    "area = st.empty()\n"
    "trip, validation = st.tabs(['Trip Result', 'Validation & Replanning'])\n"
    "results.render_plan_result(RESULTS['result'], RESULTS.get('meta'), mode=RESULTS.get('mode', 'demo'),\n"
    "                           route_area=area, trip_tab=trip.container(),\n"
    "                           validation_tab=validation.container())\n"
)


def result_test():
    from streamlit.testing.v1 import AppTest

    return AppTest.from_string(RESULT_SCRIPT, default_timeout=APP_TIMEOUT)
