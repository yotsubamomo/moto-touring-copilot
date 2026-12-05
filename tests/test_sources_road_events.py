"""SRC-3 (SPEC-SRC v1 section 5.3, interface section 4.4): road events, `moto_copilot.sources.road_events`.

AC(1) to AC(5) are each named in their tests. High-risk categories: H-4 (no source is UNKNOWN, never a
default PASS) and H-3 (the simulated events are marked as simulated, NFR5).

Everything is synthetic. The scenario files in tests/fixtures/sources/ are hand-written: every event
has `source = simulated`, the route codes are the invented `RS-00000000a1` and `RS-00000000b2`, and
the dates are in 2031; they describe no trip. The AC(5) runs use the synthetic world of
tests/test_integration_pln.py (its synthetic geometry, pace table, stations, vocabulary and scripted
Planner replies). No test opens a network connection or calls a language model. These results show
what the program does with these synthetic inputs only; the events are simulated, not real road
announcements.
"""
from __future__ import annotations

import ast
import dataclasses
import json
import socket
import traceback
from datetime import date, datetime
from pathlib import Path

import pytest

import test_integration_pln as pln6
from moto_copilot.plan import validate_evidence
from moto_copilot.planner import run as RUN
from moto_copilot.planner.run import PlanOutcome, start_plan
from moto_copilot.planner.types import RoadEventsInput, check_tool_evidence
from moto_copilot.sources import road_events as RE
from moto_copilot.sources.road_events import (
    RoadEvent,
    RoadEventScenario,
    ScenarioError,
    events_for,
    no_source,
    parse_scenario,
)
from moto_copilot.validator import judge_rule4

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src" / "moto_copilot" / "sources" / "road_events.py"
FIXTURES = Path(__file__).parent / "fixtures" / "sources"
A1, B2 = "RS-00000000a1", "RS-00000000b2"
D8, D9, D10 = date(2031, 3, 8), date(2031, 3, 9), date(2031, 3, 10)
MARK = "MARK-SRC3-ZQ"  # a synthetic marker put in bad values; it must never be echoed


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """§5.0: no network. Connecting and name resolution raise in every test of this file."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an SRC-3 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def test_no_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))
    with pytest.raises(_NetworkUsed):
        socket.getaddrinfo("localhost", 9)


# ================================================================ helpers

def fixture_bytes(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def valid() -> dict:
    """A fresh dict of the valid synthetic scenario RE-001."""
    return json.loads(fixture_bytes("road-events-RE-001.json").decode("utf-8"))


def encode(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


SCENARIO = parse_scenario(fixture_bytes("road-events-RE-001.json"))


def assert_clean_error(error: BaseException, *hidden: str) -> None:
    """A fixed message: no marker or bad value in it, no chained exception."""
    assert error.__cause__ is None and error.__context__ is None
    text = str(error) + repr(error) + "".join(traceback.format_exception(error))
    for value in (MARK,) + hidden:
        assert value not in text
    assert str(error).startswith("road events scenario: ")


def refused(data: bytes, *hidden: str) -> ScenarioError:
    with pytest.raises(ScenarioError) as caught:
        parse_scenario(data)
    assert type(caught.value) is ScenarioError and isinstance(caught.value, ValueError)
    assert_clean_error(caught.value, *hidden)
    return caught.value


def is_no_source(value) -> bool:
    return (type(value) is RoadEventsInput and value.source_available is False and value.events == ()
            and value.evidence is None)


def rule4(value: RoadEventsInput, plan_date: date) -> dict:
    """Rule 4 as `planner.evaluate` calls it (evaluate.py `_candidate`)."""
    return judge_rule4(source_available=value.source_available, n_events=len(value.events),
                       plan_date=plan_date, evidence_ids=["EV-ROAD"] if value.source_available else [])


# ================================================================ the fixtures are synthetic

def test_the_fixture_files_are_hand_written_synthetic_scenarios():
    """Dispatch rule: every scenario file is synthetic, `source = simulated` (the two invalid ones
    are refused, see AC(2)), with invented route codes and dates in 2031."""
    names = sorted(p.name for p in FIXTURES.iterdir())
    assert names == ["road-events-RE-001.json", "road-events-RE-901-real.json",
                     "road-events-RE-902-duplicate-event-id.json"]
    for name in names:
        data = json.loads(fixture_bytes(name).decode("utf-8"))
        for event in data["events"]:
            assert event["route_id"] in (A1, B2)
            assert event["date"].startswith("2031-")
            if name != "road-events-RE-901-real.json":
                assert event["source"] == "simulated" and event["citation"] is None
    assert [e.source for e in SCENARIO.events] == ["simulated"] * 4


# ================================================================ AC(1): no scenario file

@pytest.mark.parametrize("route_id", [A1, B2, "RS-d30bd5b812", "RG-0123456789", "R01"])
@pytest.mark.parametrize("plan_date", [D8, D9, date(2026, 11, 28)])
def test_ac1_without_a_scenario_file_there_is_no_source(route_id, plan_date):
    """AC(1), H-4: a real date (no scenario file) never has a source, events or evidence; rule 4 is
    UNKNOWN `R4_NO_SOURCE`, never PASS."""
    got = events_for(None, route_id, plan_date)
    assert is_no_source(got)
    result = rule4(got, plan_date)
    assert result["result"] == "UNKNOWN" and result["reason_code"] == "R4_NO_SOURCE"
    assert result["evidence_ids"] == []


def test_ac1_no_source_is_the_tl3_form_without_a_source():
    assert is_no_source(no_source())
    assert no_source() == RoadEventsInput(False, (), None)


# ================================================================ AC(2): the scenario file

def test_ac2_the_valid_fixture_is_accepted_whole():
    assert SCENARIO == RoadEventScenario("RE-001", (
        RoadEvent("RE-001-01", "closure", A1, D8, "simulated", None),
        RoadEvent("RE-001-02", "control", A1, D8, "simulated", None),
        RoadEvent("RE-001-03", "closure", B2, D8, "simulated", None),
        RoadEvent("RE-001-04", "control", A1, D9, "simulated", None),
    ))
    assert parse_scenario(encode({"scenario_id": "RE-002", "events": []})).events == ()


@pytest.mark.parametrize("key", sorted(RE.SCENARIO_KEYS))
def test_ac2_a_missing_top_level_key_is_refused(key):
    data = valid()
    del data[key]
    assert "missing a required key" in str(refused(encode(data)))


def test_ac2_an_extra_top_level_key_is_refused():
    data = valid() | {"note": MARK}
    assert "not allowed" in str(refused(encode(data)))


@pytest.mark.parametrize("key", sorted(RE.EVENT_KEYS))
@pytest.mark.parametrize("position", [0, 3])
def test_ac2_a_missing_event_key_is_refused(key, position):
    data = valid()
    del data["events"][position][key]
    message = str(refused(encode(data)))
    assert f"events[{position}] is missing a required key" in message


@pytest.mark.parametrize("extra", ["note", "Kind", "source_url", MARK])
def test_ac2_an_extra_event_key_is_refused(extra):
    data = valid()
    data["events"][2][extra] = "x"
    assert "events[2] has a key that is not allowed" in str(refused(encode(data)))


BAD_SCENARIO_IDS = ["RE-1", "RE-0001", "re-001", "RE001", "RE-00a", "RE-００１", "RE-٠٠١", "RE-001 ",
                    " RE-001", "RE-001\n", "", f"RE-001{MARK}", 1, None, True, ["RE-001"]]


@pytest.mark.parametrize("value", BAD_SCENARIO_IDS)
def test_ac2_a_scenario_id_outside_the_syntax_is_refused(value):
    data = valid()
    data["scenario_id"] = value
    assert "scenario_id must be" in str(refused(encode(data)))


FIELD_CASES = {
    "event_id": ["RE-001-1", "RE-001-001", "RE-01-01", "re-001-01", "RE-001_01", "RE-001-0a",
                 "RE-001-０１", "RE-001-01\n", "", f"RE-001-01{MARK}", 1, None, False],
    "kind": ["Closure", "CLOSURE", "open", "closed", "closure ", "", f"closure{MARK}", None, 1, ["closure"]],
    "route_id": ["RS-00000000A1", "RS-00000000a", "RS-00000000a12", "RG-00000000a1", "R01",
                 "rs-00000000a1", "RS-00000000g1", "RS-００００００００a1", "RS-00000000a1\n", "",
                 f"RS-{MARK}", None, 1],
    "date": ["2031-3-8", "2031/03/08", "20310308", "2031-02-30", "2031-13-01", "2031-00-10",
             "2031-03-08T00:00:00", "2031-03-08 ", "２０３１-03-08", "2031-03-08\n", "",
             f"2031-03-08{MARK}", 20310308, None],
    "source": ["Simulated", "SIMULATED", "simulated ", "mock", "", f"simulated{MARK}", None, True, 1],
    "citation": ["", f"出處 {MARK}", "null", 0, False, [], {}],
}


@pytest.mark.parametrize("field,value", [(f, v) for f, values in FIELD_CASES.items() for v in values])
def test_ac2_an_event_value_outside_its_syntax_is_refused(field, value):
    data = valid()
    data["events"][1][field] = value
    message = str(refused(encode(data)))
    assert message.startswith(f"road events scenario: events[1].{field} ")


@pytest.mark.parametrize("position", [0, 3])
@pytest.mark.parametrize("event_id", ["RE-002-01", "RE-010-01", "RE-100-01", "RE-901-02", "RE-000-04"])
def test_ac2_cl_src_6_an_event_id_of_another_scenario_is_refused(position, event_id):
    """CL-SRC-6 (K-1): an event_id must be `<scenario_id>-NN` of its own file; a well-formed event_id
    with another scenario's prefix makes the whole file invalid. The message names the field, not
    the value."""
    data = valid()
    data["events"][position]["event_id"] = event_id
    message = str(refused(encode(data), event_id))
    assert message == (f"road events scenario: events[{position}].event_id must begin with the "
                       "scenario_id of its file (CL-SRC-6)")


@pytest.mark.parametrize("scenario_id", ["RE-001", "RE-002", "RE-999"])
def test_ac2_cl_src_6_an_event_id_with_its_own_prefix_is_accepted(scenario_id):
    """CL-SRC-6 (K-1): the same events renamed to another scenario_id with matching prefixes are
    accepted; every fixture that is not refused for another reason already matches."""
    data = valid()
    data["scenario_id"] = scenario_id
    for k, event in enumerate(data["events"]):
        event["event_id"] = f"{scenario_id}-{k + 1:02d}"
    got = parse_scenario(encode(data))
    assert got.scenario_id == scenario_id
    assert [e.event_id for e in got.events] == [f"{scenario_id}-{k:02d}" for k in (1, 2, 3, 4)]
    for name in ("road-events-RE-001.json", "road-events-RE-901-real.json",
                 "road-events-RE-902-duplicate-event-id.json"):
        raw = json.loads(fixture_bytes(name).decode("utf-8"))
        assert all(e["event_id"].startswith(raw["scenario_id"] + "-") for e in raw["events"])


def test_ac2_cl_src_6_a_scenario_built_directly_checks_the_prefix_too():
    with pytest.raises(ScenarioError) as caught:
        RoadEventScenario("RE-001", (RoadEvent("RE-002-01", "closure", A1, D8, "simulated", None),))
    assert_clean_error(caught.value)   # the traceback shows this test's own source line, so the value
    assert "RE-002-01" not in str(caught.value) + repr(caught.value)   # is checked in the message
    assert RoadEventScenario("RE-002", (RoadEvent("RE-002-01", "closure", A1, D8, "simulated", None),))


@pytest.mark.parametrize("citation", [None, "合成的出處文字（測試用，不是真實的公告）"])
def test_ac2_source_real_is_refused_in_v1(citation):
    """AC(2), H-3: v1 has no source of real announcements; `real` is refused with or without a
    citation."""
    data = valid()
    data["events"][0]["source"] = "real"
    data["events"][0]["citation"] = citation
    message = str(refused(encode(data)))
    assert "events[0].source real is not accepted in v1" in message


def test_ac2_the_real_fixture_is_refused():
    message = str(refused(fixture_bytes("road-events-RE-901-real.json")))
    assert "source real is not accepted" in message


@pytest.mark.parametrize("first,second", [(0, 1), (0, 3), (2, 3)])
def test_ac2_a_repeated_event_id_is_refused(first, second):
    data = valid()
    data["events"][second]["event_id"] = data["events"][first]["event_id"]
    message = str(refused(encode(data)))
    assert f"events[{second}].event_id repeats" in message


def test_ac2_the_duplicate_fixture_is_refused():
    assert "events[1].event_id repeats" in str(refused(fixture_bytes("road-events-RE-902-duplicate-event-id.json")))


@pytest.mark.parametrize("data,expected", [
    (b"[]", "the top level must be an object"),
    (b'"RE-001"', "the top level must be an object"),
    (b"null", "the top level must be an object"),
    (encode({"scenario_id": "RE-001", "events": {}}), "events must be a list"),
    (encode({"scenario_id": "RE-001", "events": None}), "events must be a list"),
    (encode({"scenario_id": "RE-001", "events": "RE-001-01"}), "events must be a list"),
    (encode({"scenario_id": "RE-001", "events": [["RE-001-01"]]}), "events[0] must be an object"),
    (encode({"scenario_id": "RE-001", "events": [None]}), "events[0] must be an object"),
])
def test_ac2_a_wrong_structure_is_refused(data, expected):
    assert expected in str(refused(data))


_EVENT_TEXT = ('{"event_id": "RE-001-01", "kind": "closure", "route_id": "RS-00000000a1", '
               '"date": "2031-03-08", "source": "simulated", "citation": null}')


def _strict_cases() -> list:
    """Independent of the line endings of the checkout (the fixture may be CRLF in a work tree)."""
    good = fixture_bytes("road-events-RE-001.json")
    return [
        b"",
        b"\xef\xbb\xbf" + good,                                         # a BOM
        b'{"scenario_id": "RE-001", "scenario_id": "RE-001", "events": []}',   # a duplicate key
        ('{"scenario_id": "RE-001", "events": [' + _EVENT_TEXT.replace(
            '"citation": null', '"citation": null, "citation": null') + ']}').encode("utf-8"),
        b'{"scenario_id": "RE-001", "events": [], "x": NaN}',
        good + b"x",
        good.decode("utf-8").encode("utf-16"),
        b'{"scenario_id": "RE-001", "events": ["\xff"]}',
        good.replace(b"{", b"{'", 1),
    ]


def test_ac2_the_controls_of_the_strict_cases_are_accepted():
    """The duplicate-key cases differ from an accepted file only by the repeated key; CRLF line
    endings (a Windows work tree) do not change the result."""
    one = parse_scenario(('{"scenario_id": "RE-001", "events": [' + _EVENT_TEXT + ']}').encode("utf-8"))
    assert one.events == (RoadEvent("RE-001-01", "closure", A1, D8, "simulated", None),)
    lf = fixture_bytes("road-events-RE-001.json").replace(b"\r\n", b"\n")
    assert parse_scenario(lf.replace(b"\n", b"\r\n")) == parse_scenario(lf) == SCENARIO


@pytest.mark.parametrize("data", _strict_cases())
def test_ac2_bytes_that_are_not_strict_utf8_json_are_refused(data):
    assert data != fixture_bytes("road-events-RE-001.json")
    assert "not strict UTF-8 JSON" in str(refused(data))


@pytest.mark.parametrize("data", ["{}", bytearray(b"{}"), memoryview(b"{}"), None, FIXTURES])
def test_ac2_a_scenario_that_is_not_bytes_is_refused(data):
    with pytest.raises(TypeError) as caught:
        parse_scenario(data)
    assert_clean_error(caught.value)


@pytest.mark.parametrize("build", [
    lambda: RoadEvent("RE-001-1", "closure", A1, D8, "simulated", None),
    lambda: RoadEvent("RE-001-01", "open", A1, D8, "simulated", None),
    lambda: RoadEvent("RE-001-01", "closure", "RS-00000000A1", D8, "simulated", None),
    lambda: RoadEvent("RE-001-01", "closure", A1, "2031-03-08", "simulated", None),
    lambda: RoadEvent("RE-001-01", "closure", A1, datetime(2031, 3, 8), "simulated", None),
    lambda: RoadEvent("RE-001-01", "closure", A1, D8, "real", "合成的出處"),
    lambda: RoadEvent("RE-001-01", "closure", A1, D8, "simulated", "合成的出處"),
    lambda: RoadEventScenario("RE-1", ()),
    lambda: RoadEventScenario("RE-001", (RoadEvent("RE-001-01", "closure", A1, D8, "simulated", None),) * 2),
])
def test_ac2_the_scenario_types_check_their_fields_when_built_directly(build):
    with pytest.raises(ScenarioError) as caught:
        build()
    assert_clean_error(caught.value)


@pytest.mark.parametrize("events", [[], None, (dict(),)])
def test_ac2_a_scenario_built_directly_needs_a_tuple_of_road_events(events):
    with pytest.raises(TypeError):
        RoadEventScenario("RE-001", events)


def test_ac2_the_scenario_and_its_events_are_frozen():
    with pytest.raises(AttributeError):
        SCENARIO.events = ()
    with pytest.raises(AttributeError):
        SCENARIO.events[0].source = "real"


# ================================================================ AC(3): events of the route that day

@pytest.mark.parametrize("route_id,plan_date,expected", [
    (A1, D8, (("RE-001-01", "closure"), ("RE-001-02", "control"))),
    (B2, D8, (("RE-001-03", "closure"),)),
    (A1, D9, (("RE-001-04", "control"),)),
])
def test_ac3_the_events_of_this_route_on_this_date_with_their_simulated_evidence(route_id, plan_date, expected):
    """AC(3), H-3: the route's events that day only, in file order, with `EV-ROAD` marked simulated
    (SPEC-001 section 6; NFR5)."""
    got = events_for(SCENARIO, route_id, plan_date)
    assert type(got) is RoadEventsInput and got.source_available is True
    assert got.events == expected
    ev = got.evidence
    assert validate_evidence(ev) == []
    assert ev["evidence_id"] == "EV-ROAD"
    assert ev["source_type"] == "simulated" and ev["simulated"] is True                 # NFR5
    assert ev["fetched_at"] is None and ev["snapshot_at"] is None and ev["built_at"] is None
    assert "模擬" in ev["source"] and ev["source"] == RE.EVIDENCE_SOURCE
    assert ev["version"] == "RE-001"
    assert ev["coverage"] == f"路線 {route_id}，{plan_date.isoformat()}"
    assert set(ev) == {"evidence_id", "source", "source_type", "fetched_at", "snapshot_at", "built_at",
                       "version", "coverage", "simulated"}


ROUTES = (A1, B2, "RS-00000000c3", "RG-00000000a1", "R01")
DATES = (D8, D9, D10, date(2031, 3, 7), date(2032, 3, 8))


@pytest.mark.parametrize("route_id", ROUTES)
@pytest.mark.parametrize("plan_date", DATES)
def test_ac3_events_of_other_routes_or_other_dates_never_appear(route_id, plan_date):
    got = events_for(SCENARIO, route_id, plan_date)
    expected = tuple((e.event_id, e.kind) for e in SCENARIO.events
                     if e.route_id == route_id and e.date == plan_date)
    assert got.events == expected
    by_id = {e.event_id: e for e in SCENARIO.events}
    for event_id, kind in got.events:
        assert by_id[event_id].route_id == route_id and by_id[event_id].date == plan_date
        assert by_id[event_id].kind == kind


def test_ac3_every_event_of_the_scenario_appears_exactly_once_across_routes_and_dates():
    seen = [event_id for r in ROUTES for d in DATES for event_id, _ in events_for(SCENARIO, r, d).events]
    assert sorted(seen) == ["RE-001-01", "RE-001-02", "RE-001-03", "RE-001-04"]


def test_ac3_rule4_is_fail_for_a_closure_and_for_a_control():
    for route_id, plan_date in ((A1, D8), (B2, D8), (A1, D9)):
        result = rule4(events_for(SCENARIO, route_id, plan_date), plan_date)
        assert result["result"] == "FAIL" and result["reason_code"] == "R4_ROAD_EVENT"
        assert result["evidence_ids"] == ["EV-ROAD"]


def test_ac3_the_evidence_is_a_fresh_copy_each_time():
    first = events_for(SCENARIO, A1, D8)
    first.evidence["simulated"] = False                 # the caller changes its own copy
    again = events_for(SCENARIO, A1, D8)
    assert again.evidence["simulated"] is True and again.evidence["source_type"] == "simulated"


# ================================================================ AC(4): no "source with no event"

@pytest.mark.parametrize("route_id,plan_date", [
    (B2, D9), (A1, D10), (B2, D10), ("RS-00000000c3", D8), ("RG-00000000a1", D8), ("R01", D8),
    (A1, date(2032, 3, 8)), (A1, date(2031, 3, 7)),
])
def test_ac4_no_event_on_the_route_that_day_is_no_source(route_id, plan_date):
    """AC(4), BK-5, H-4: never "a source with no event", which would make rule 4 PASS."""
    got = events_for(SCENARIO, route_id, plan_date)
    assert is_no_source(got)
    assert rule4(got, plan_date)["result"] == "UNKNOWN"


def test_ac4_an_empty_scenario_never_gives_a_source():
    empty = parse_scenario(encode({"scenario_id": "RE-003", "events": []}))
    for route_id in ROUTES:
        for plan_date in DATES:
            assert is_no_source(events_for(empty, route_id, plan_date))


def test_ac4_h4_no_output_of_events_for_can_make_rule4_pass():
    """H-4 over every route and date of the cases: a source always has events and its evidence, no
    source has neither, and rule 4 is FAIL or UNKNOWN, never PASS."""
    for scenario in (None, SCENARIO):
        for route_id in ROUTES:
            for plan_date in DATES:
                got = events_for(scenario, route_id, plan_date)
                assert got.source_available is bool(got.events)
                assert got.source_available is (got.evidence is not None)
                assert rule4(got, plan_date)["result"] in ("FAIL", "UNKNOWN")


@pytest.mark.parametrize("args,error", [
    (({"scenario_id": "RE-001", "events": []}, A1, D8), TypeError),
    ((fixture_bytes("road-events-RE-001.json"), A1, D8), TypeError),
    ((SCENARIO, None, D8), TypeError),
    ((SCENARIO, 1, D8), TypeError),
    ((SCENARIO, "", D8), ValueError),
    ((SCENARIO, "RS-00000000A1", D8), ValueError),
    ((SCENARIO, A1 + "\n", D8), ValueError),
    ((SCENARIO, f"RS-{MARK}", D8), ValueError),
    ((SCENARIO, A1, "2031-03-08"), TypeError),
    ((SCENARIO, A1, datetime(2031, 3, 8)), TypeError),
    ((SCENARIO, A1, None), TypeError),
    ((None, f"RS-{MARK}", D8), ValueError),
    ((None, A1, datetime(2031, 3, 8)), TypeError),
])
def test_ac4_wrong_arguments_raise_instead_of_giving_a_result(args, error):
    with pytest.raises(error) as caught:
        events_for(*args)
    assert type(caught.value) is error
    assert_clean_error(caught.value)


# ================================================================ AC(5): the planner's pre-send check and rule 4

def _form():
    return pln6.form(free_text=pln6.TEXT_PLAIN)


def _run(tmp_path, road: RoadEventsInput, *replies):
    transport = pln6.ScriptedTransport(*replies)
    ctx = pln6.context(transport, tmp_path=tmp_path, road_events=road)
    return start_plan(_form(), ctx), transport


def _no_source_run(tmp_path):
    outcome, transport = _run(tmp_path, events_for(None, "RS-0000000000", _form().plan_date),
                              pln6.plain_reply(), pln6.explain_reply("計畫狀態：CONDITIONAL。"))
    return pln6.outcome_result(outcome), transport


def _scenario_for(route_id: str, plan_date: date, kind: str) -> RoadEventScenario:
    """A synthetic scenario written here for the synthetic route of the PLN-6 world: one event on it
    that day and one on another route the same day."""
    return parse_scenario(encode({"scenario_id": "RE-100", "events": [
        {"event_id": "RE-100-01", "kind": kind, "route_id": route_id, "date": plan_date.isoformat(),
         "source": "simulated", "citation": None},
        {"event_id": "RE-100-02", "kind": "closure", "route_id": "RS-00000000c3",
         "date": plan_date.isoformat(), "source": "simulated", "citation": None},
    ]}))


def test_ac5_without_a_source_the_run_passes_the_check_and_rule4_is_unknown(tmp_path):
    """AC(5), H-4: `events_for` without a scenario passes `start_plan`'s pre-send checks (UNDERSTAND
    is called); every candidate's rule 4 is UNKNOWN `R4_NO_SOURCE` with no evidence and the plan is
    at most CONDITIONAL (DESIGN.md 4.2); no `EV-ROAD` evidence is in the result."""
    result, transport = _no_source_run(tmp_path)
    assert transport.steps()[0] == "understand"
    assert result["result_kind"] == "plan" and result["candidates"]
    for candidate in result["candidates"]:
        r4 = candidate["rule_results"][3]
        assert r4["rule_id"] == 4 and r4["result"] == "UNKNOWN" and r4["reason_code"] == "R4_NO_SOURCE"
        assert r4["evidence_ids"] == []
        assert candidate["plan_status"] != "FEASIBLE"
    assert pln6.recommended(result)["plan_status"] == "CONDITIONAL"
    assert not [e for e in result["evidence"] if e["evidence_id"] == "EV-ROAD"]


@pytest.mark.parametrize("kind", ["closure", "control"])
def test_ac5_a_simulated_event_passes_the_check_and_rule4_is_fail(tmp_path, kind):
    """AC(5), H-3, H-4: on the same synthetic route, a scenario event that day passes CL-PLN-16 and
    TL-5 (UNDERSTAND is called), every candidate's rule 4 is FAIL `R4_ROAD_EVENT` citing `EV-ROAD`,
    and the result's `EV-ROAD` is marked simulated. The event on the other route is not counted."""
    route_result, _ = _no_source_run(tmp_path / "route")
    route_id = route_result["route"]["route_id"]
    plan_date = _form().plan_date
    road = events_for(_scenario_for(route_id, plan_date, kind), route_id, plan_date)
    assert road.events == (("RE-100-01", kind),)
    outcome, transport = _run(tmp_path / "events", road, pln6.plain_reply(),
                              RuntimeError("synthetic REPLAN failure"), RuntimeError("synthetic REPLAN failure"))
    result = pln6.outcome_result(outcome)
    assert transport.steps()[0] == "understand"
    assert result["route"]["route_id"] == route_id
    assert result["result_kind"] == "infeasible" and result["candidates"]
    for candidate in result["candidates"]:
        r4 = candidate["rule_results"][3]
        assert r4["result"] == "FAIL" and r4["reason_code"] == "R4_ROAD_EVENT"
        assert r4["evidence_ids"] == ["EV-ROAD"]
        assert candidate["plan_status"] == "INFEASIBLE"
    road_rows = [e for e in result["evidence"] if e["evidence_id"] == "EV-ROAD"]
    assert road_rows == [road.evidence]
    assert road_rows[0]["source_type"] == "simulated" and road_rows[0]["simulated"] is True   # NFR5


def test_ac5_a_scenario_without_an_event_on_that_route_is_unknown_in_the_run(tmp_path):
    """AC(4) with AC(5): the scenario has an event that day on another route only, so the run has no
    source and rule 4 is UNKNOWN, not PASS."""
    route_result, _ = _no_source_run(tmp_path / "route")
    plan_date = _form().plan_date
    road = events_for(_scenario_for("RS-00000000c3", plan_date, "closure"),
                      route_result["route"]["route_id"], plan_date)
    assert is_no_source(road)
    outcome, _ = _run(tmp_path / "other", road, pln6.plain_reply(),
                      pln6.explain_reply("計畫狀態：CONDITIONAL。"))
    result = pln6.outcome_result(outcome)
    assert {c["rule_results"][3]["reason_code"] for c in result["candidates"]} == {"R4_NO_SOURCE"}


def test_ac5_the_pre_send_check_takes_every_output_and_refuses_a_source_without_ev_road(tmp_path):
    """AC(5), CL-PLN-16: `planner.run`'s configuration check (the one `start_plan` runs before
    UNDERSTAND) and TL-5 / S8 in Snapshot Mode accept every output of `events_for` over the cases;
    the control (a source without its evidence) is refused before UNDERSTAND."""
    ctx = pln6.context(pln6.ScriptedTransport(), tmp_path=tmp_path)
    form = _form()
    count = 0
    for scenario in (None, SCENARIO):
        for route_id in ROUTES:
            for plan_date in DATES:
                road = events_for(scenario, route_id, plan_date)
                assert RUN._check_configuration(dataclasses.replace(ctx, road_events=road), form) is None
                assert check_tool_evidence("snapshot", ctx.dusk, ctx.stations, road, ctx.rule3) is None
                count += 1
    assert count == 2 * len(ROUTES) * len(DATES)
    transport = pln6.ScriptedTransport(pln6.plain_reply())
    bad = RoadEventsInput(True, (("RE-001-01", "closure"),), None)
    with pytest.raises(ValueError, match="CL-PLN-16"):
        start_plan(form, pln6.context(transport, tmp_path=tmp_path / "bad", road_events=bad))
    assert transport.sent == []


# ================================================================ module hygiene and wording

def _imports(tree: ast.AST) -> set[str]:
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            found.add(node.module)
    return found


def test_the_module_imports_only_what_it_needs_and_does_no_io():
    source = MODULE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    assert _imports(tree) == {"__future__", "re", "dataclasses", "datetime",
                              "moto_copilot.contracts.freeze_manifest", "moto_copilot.planner.types"}
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
        {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not names & {"open", "print", "os", "environ", "getenv", "Path", "socket", "logging",
                        "read_bytes", "read_text", "write_text", "write_bytes", "urlopen", "input"}


def test_the_sources_package_does_not_import_road_events():
    """DD-SRC-2: callers import the module directly; `sources/__init__.py` is unchanged."""
    init = (MODULE.parent / "__init__.py").read_text(encoding="utf-8")
    assert "road_events" not in init


def test_wording_no_claim_of_real_data_or_validation():
    """H-3 wording (root CLAUDE.md): the module does not call the simulated events real and makes none
    of the restricted claims."""
    source = MODULE.read_text(encoding="utf-8")
    for word in ("P90", "百分位", "percentile", "警特報", "Google", "validated", "已驗證"):
        assert word not in source
    assert "They are not real road announcements" in source
