"""Shared helpers of the SPEC-APP tests (SPEC-APP v1 section 6.0: the network guard, `app/` on
`sys.path`, synthetic inputs). Everything here is synthetic; nothing reads `data/`, a GPX file or
`experiments/`.

- `no_network_no_llm`: a fixture (import it into a test module to use it) that makes
  `socket.socket.connect` and `socket.create_connection` raise, and puts a fake `anthropic` module
  in `sys.modules` whose `Anthropic` counts every construction; the count must stay 0 (E-4).
- `preset_form(preset, extras)`: the `PlanForm` of a demo case's preset, composed as FI-4 says
  (date and times in `+08:00`, an empty trip description is None, Snapshot Mode).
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
