"""Road events: the TL-3 tool of the plan (SPEC-SRC v1 SRC-3, section 4.4; R-35-SRC-1, BK-5).

There is no road event source in the MVP (DESIGN.md section 4.2): a plan for a real date has no
scenario file and gets `RoadEventsInput(source_available=False, events=(), evidence=None)`, so rule 4
is UNKNOWN (`R4_NO_SOURCE`), never a default PASS.

A scenario file (DESIGN.md section 5, "路況事件情境檔，人工編寫") is hand-written, simulated data. It is
strict UTF-8 JSON (`contracts.freeze_manifest.parse_strict_json`: no BOM, no duplicate key, no NaN)
with exactly the keys `scenario_id` (`RE-` and 3 digits) and `events` (a list). Each event has exactly
the keys:

- `event_id`: `RE-`, 3 digits, `-`, 2 digits, beginning with the file's own `scenario_id`
  (`<scenario_id>-NN`, CL-SRC-6, so an event_id leads back to its file); no two events of a
  scenario have the same one;
- `kind`: `closure` or `control`;
- `route_id`: `RS-` and 10 lowercase hexadecimal digits (the SPEC-001 section 2 route code);
- `date`: `YYYY-MM-DD`, a real calendar date;
- `source`: `simulated` (v1 accepts nothing else: there is no source of real announcements, so
  `real` is refused);
- `citation`: `null` for a simulated event (the citation text is for `real` only).

`parse_scenario(data)` checks all of this and returns a `RoadEventScenario`; anything else raises
`ScenarioError` (a ValueError) or TypeError with a fixed message that names the field and its
position but never a value, and has no chained exception (no `__cause__`, no `__context__`).

`events_for(scenario, route_id, plan_date)` gives the TL-3 input of one plan:

- `scenario` is None (no scenario file, a real date): no source;
- the scenario has events on that route on that date: `source_available=True`, `events` the
  `(event_id, kind)` pairs in file order, and `evidence` the `EV-ROAD` Evidence of the scenario,
  marked simulated as SPEC-001 section 6 requires (`source_type = simulated`, `simulated = true`,
  every time field null; NFR5). Every source comes with its `EV-ROAD` (R-35-SRC-1, CL-PLN-16);
- the scenario has no event on that route on that date: no source as well. It never reports "a
  source with no event" (BK-5): that would claim, without any basis, that the road is open and
  would make rule 4 PASS.

The events of a scenario are simulated. They are not real road announcements and nothing here
describes them as real.

In memory only: no file, no network, no environment variable, no log, no print. Imports: the standard
library, `moto_copilot.contracts.freeze_manifest.parse_strict_json` and
`moto_copilot.planner.types.RoadEventsInput` (the TL-3 type, which checks the Evidence with
`plan.validate_evidence`). This module is not imported by `sources/__init__.py` (DD-SRC-2).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from moto_copilot.contracts.freeze_manifest import parse_strict_json
from moto_copilot.planner.types import RoadEventsInput

__all__ = [
    "EVENT_KINDS",
    "EVENT_SOURCES",
    "RoadEvent",
    "RoadEventScenario",
    "ScenarioError",
    "events_for",
    "no_source",
    "parse_scenario",
]

EVENT_KINDS = ("closure", "control")
EVENT_SOURCES = ("simulated",)  # v1: `real` is refused (SPEC-SRC 4.4)
SCENARIO_KEYS = frozenset({"scenario_id", "events"})
EVENT_KEYS = frozenset({"event_id", "kind", "route_id", "date", "source", "citation"})

_SCENARIO_ID = re.compile(r"RE-[0-9]{3}")
_EVENT_ID = re.compile(r"RE-[0-9]{3}-[0-9]{2}")
_SCENARIO_ROUTE_ID = re.compile(r"RS-[0-9a-f]{10}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# The route codes of SPEC-001 section 2 (as in contracts.schemas.ROUTE_ID_BODY): the routes a plan
# can have. Only `RS-` routes can have events in a scenario; the others never match one.
_PLAN_ROUTE_ID = re.compile(r"R[0-9]{2}|R[SG]-[0-9a-f]{10}")

EVIDENCE_SOURCE = "路況事件情境檔（模擬，人工編寫）"


class ScenarioError(ValueError):
    """A scenario file that does not follow SPEC-SRC 4.4. The message is fixed text."""


def _refuse(kind: type[Exception], message: str):
    """A fresh exception with a fixed message. It is raised outside any `except` block by the
    callers, so it has no `__context__`."""
    return kind(f"road events scenario: {message}")


def _syntax(value, pattern: re.Pattern) -> bool:
    return type(value) is str and pattern.fullmatch(value) is not None


_PREFIX_RULE = "must begin with the scenario_id of its file (CL-SRC-6)"


def _own_event_id(event_id: str, scenario_id: str) -> bool:
    """CL-SRC-6: an event_id (already `RE-NNN-NN`) is `<scenario_id>-NN` of its own file."""
    return event_id[:6] == scenario_id and event_id[6:7] == "-"


def _calendar_date(value) -> date | None:
    """`YYYY-MM-DD` that is a real calendar date, or None."""
    if not _syntax(value, _DATE):
        return None
    parsed = None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        parsed = None
    return parsed


# ================================================================ the scenario

@dataclass(frozen=True, slots=True)
class RoadEvent:
    """One simulated event of a scenario file (SPEC-SRC 4.4). `date` is a `datetime.date`."""

    event_id: str
    kind: str
    route_id: str
    date: date
    source: str
    citation: None

    def __post_init__(self) -> None:
        day = self.date if type(self.date) is date else None
        problem = _event_problem(self.event_id, self.kind, self.route_id, day, self.source,
                                 self.citation)
        if problem is not None:
            raise _refuse(ScenarioError, f"RoadEvent.{problem}")


def _event_problem(event_id, kind, route_id, day: date | None, source, citation) -> str | None:
    """The first field of an event that breaks SPEC-SRC 4.4 (with the reason), or None. `day` is
    the event's date already checked, or None when it is not a calendar date."""
    if not _syntax(event_id, _EVENT_ID):
        return "event_id must be RE-, 3 digits, - and 2 digits"
    if type(kind) is not str or kind not in EVENT_KINDS:
        return "kind must be closure or control"
    if not _syntax(route_id, _SCENARIO_ROUTE_ID):
        return "route_id must be RS- and 10 lowercase hexadecimal digits"
    if day is None:
        return "date must be YYYY-MM-DD and a real calendar date"
    if source == "real":
        return "source real is not accepted in v1 (there is no source of real announcements)"
    if type(source) is not str or source not in EVENT_SOURCES:
        return "source must be simulated"
    if citation is not None:
        return "citation must be null for a simulated event"
    return None


@dataclass(frozen=True, slots=True)
class RoadEventScenario:
    """A checked scenario file: its `scenario_id` and its simulated events in file order."""

    scenario_id: str
    events: tuple[RoadEvent, ...]

    def __post_init__(self) -> None:
        if not _syntax(self.scenario_id, _SCENARIO_ID):
            raise _refuse(ScenarioError, "scenario_id must be RE- and 3 digits")
        if type(self.events) is not tuple or not all(type(e) is RoadEvent for e in self.events):
            raise _refuse(TypeError, "RoadEventScenario.events must be a tuple of RoadEvent")
        if not all(_own_event_id(e.event_id, self.scenario_id) for e in self.events):
            raise _refuse(ScenarioError, f"RoadEventScenario event_id {_PREFIX_RULE}")
        ids = [e.event_id for e in self.events]
        if len(set(ids)) != len(ids):
            raise _refuse(ScenarioError, "two events have the same event_id")


def parse_scenario(data: bytes) -> RoadEventScenario:
    """Check a scenario file's bytes (SPEC-SRC 4.4) and return the `RoadEventScenario`.

    Raises TypeError when `data` is not bytes, and `ScenarioError` for bytes that are not strict UTF-8
    JSON, a missing or an extra key, a value outside its syntax, an `event_id` that does not begin
    with the file's `scenario_id` (CL-SRC-6), `source = real`, a non-null citation or a repeated
    `event_id`. The message names the key and the event's position, never a value."""
    if type(data) is not bytes:
        raise _refuse(TypeError, "the scenario must be given as bytes")
    parsed, strict = None, True
    try:
        parsed = parse_strict_json(data)
    except ValueError:
        strict = False
    if not strict:
        raise _refuse(ScenarioError, "the file is not strict UTF-8 JSON")
    problem = _scenario_problem(parsed)
    if problem is not None:
        raise _refuse(ScenarioError, problem)
    events = tuple(RoadEvent(e["event_id"], e["kind"], e["route_id"], date.fromisoformat(e["date"]),
                             e["source"], e["citation"]) for e in parsed["events"])
    return RoadEventScenario(parsed["scenario_id"], events)


def _keys_problem(obj: dict, required: frozenset, where: str) -> str | None:
    keys = set(obj)
    if required - keys:
        return f"{where} is missing a required key"
    if keys - required:
        return f"{where} has a key that is not allowed"
    return None


def _scenario_problem(parsed) -> str | None:
    if type(parsed) is not dict:
        return "the top level must be an object"
    problem = _keys_problem(parsed, SCENARIO_KEYS, "the top level")
    if problem is not None:
        return problem
    if not _syntax(parsed["scenario_id"], _SCENARIO_ID):
        return "scenario_id must be RE- and 3 digits"
    if type(parsed["events"]) is not list:
        return "events must be a list"
    seen = set()
    for k, event in enumerate(parsed["events"]):
        where = f"events[{k}]"
        if type(event) is not dict:
            return f"{where} must be an object"
        problem = _keys_problem(event, EVENT_KEYS, where)
        if problem is not None:
            return problem
        problem = _event_problem(event["event_id"], event["kind"], event["route_id"],
                                 _calendar_date(event["date"]), event["source"], event["citation"])
        if problem is not None:
            return f"{where}.{problem}"
        if not _own_event_id(event["event_id"], parsed["scenario_id"]):
            return f"{where}.event_id {_PREFIX_RULE}"
        if event["event_id"] in seen:
            return f"{where}.event_id repeats the event_id of an earlier event"
        seen.add(event["event_id"])
    return None


# ================================================================ TL-3

def no_source() -> RoadEventsInput:
    """TL-3 without a road event source: rule 4 is UNKNOWN (DESIGN.md 4.2)."""
    return RoadEventsInput(False, (), None)


def _evidence(scenario: RoadEventScenario, route_id: str, plan_date: date) -> dict:
    """The `EV-ROAD` Evidence of a scenario (SPEC-001 4.11 and section 6: `simulated`)."""
    return {"evidence_id": "EV-ROAD", "source": EVIDENCE_SOURCE, "source_type": "simulated",
            "fetched_at": None, "snapshot_at": None, "built_at": None,
            "version": scenario.scenario_id, "coverage": f"路線 {route_id}，{plan_date.isoformat()}",
            "simulated": True}


def events_for(scenario: RoadEventScenario | None, route_id: str, plan_date: date) -> RoadEventsInput:
    """TL-3 for one plan (SPEC-SRC 4.4): the scenario's events on `route_id` on `plan_date`.

    `scenario` is a `RoadEventScenario` from `parse_scenario`, or None when there is no scenario
    file (a real date). `route_id` is the plan's route code (SPEC-001 section 2) and `plan_date` a
    `datetime.date` (not a datetime). Without a scenario, or with no event on that route that day,
    the result has no source; otherwise it has the events and their simulated `EV-ROAD` Evidence.
    A wrong argument raises TypeError or ValueError with a fixed message."""
    if scenario is not None and type(scenario) is not RoadEventScenario:
        raise _refuse(TypeError, "events_for takes a RoadEventScenario or None")
    if type(route_id) is not str:
        raise _refuse(TypeError, "route_id must be a str")
    if _PLAN_ROUTE_ID.fullmatch(route_id) is None:
        raise _refuse(ValueError, "route_id is not a route code of SPEC-001 section 2")
    if type(plan_date) is not date:
        raise _refuse(TypeError, "plan_date must be a datetime.date")
    if scenario is None:
        return no_source()
    events = tuple((e.event_id, e.kind) for e in scenario.events
                   if e.route_id == route_id and e.date == plan_date)
    if not events:
        return no_source()
    return RoadEventsInput(True, events, _evidence(scenario, route_id, plan_date))
