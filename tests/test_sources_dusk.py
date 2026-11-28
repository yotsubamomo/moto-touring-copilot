"""SRC-5 (SPEC-SRC v2 section 12.3): civil dusk table, `moto_copilot.sources.dusk`.

AC(1) to AC(4) are each named in their tests; the scope's item (3) (the table file) is in the
`test_file_*` tests. High-risk category: H-4 (a missing date, county or value gives `NO_SOURCE` or
`SOURCE_ERROR` and rule 1 UNKNOWN, never a filled-in dusk or a default PASS).

Everything is synthetic. The replies are built in this file (`synthetic_reply` and the helpers
below); they only copy the key layout of the CWA sunrise and sunset replies (`A-B0062-001`,
confirmed read-only on the public raw reply, DD-SRC-10), and every county name (測試縣甲, 測試市乙,
...), date (2031) and time is made up. They are kept in this file and not in tests/fixtures/sources/
(CL-SRC-15). No test opens a network connection, reads `.env` or an environment variable, or writes
outside `tmp_path`. These results show what the program does with these synthetic inputs only; they
are not CWA data.
"""
from __future__ import annotations

import ast
import builtins
import copy
import dataclasses
import hashlib
import inspect
import io
import json
import os
import re
import socket
import traceback
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import pytest

from moto_copilot.plan import validate_evidence
from moto_copilot.planner.types import (
    DuskInput,
    RoadEventsInput,
    Rule3Input,
    StationInputs,
    check_tool_evidence,
)
from moto_copilot.sources import dusk as DK
from moto_copilot.sources.dusk import (
    DuskCounty,
    DuskDay,
    DuskError,
    DuskTable,
    dusk_for,
    no_source,
    parse_dusk_table,
    read_table,
    source_error,
    table_from_json,
    table_to_json,
    write_table,
)
from moto_copilot.validator import judge_rule1

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src" / "moto_copilot" / "sources" / "dusk.py"
TAIPEI = timezone(timedelta(hours=8))
FETCHED = datetime(2031, 3, 1, 9, 15, 30, 123456, tzinfo=TAIPEI)
KA, KB, KC = "測試縣甲", "測試市乙", "測試縣丙"
D7, D8, D9, D10, D11, D12, D13 = (date(2031, 3, d) for d in range(7, 14))
MARK = "MARK-SRC5-ZQ"  # a synthetic marker put in bad values; it must never be echoed


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """§5.0 and AC(4): no network. Connecting and name resolution raise in every test of this file."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an SRC-5 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# ================================================================ synthetic replies

def entry(day: date, end) -> dict:
    """One `time[]` entry with every key of the reply layout; the values other than `Date` and
    `EndCivilTwilightTime` are made up and are not read."""
    return {"Date": day.isoformat(), "BeginCivilTwilightTime": "05:55", "SunRiseTime": "06:20",
            "SunRiseAZ": "99.99", "SunTransitTime": "12:10", "SunTransitAlt": "55.55",
            "SunSetTime": "17:50", "SunSetAZ": "260.26", "EndCivilTwilightTime": end}


def county(name: str, entries: list[dict]) -> dict:
    return {"time": entries, "CountyName": name}


SYNTHETIC_NOTE = ("合成的測試資料（SYNTHETIC）：只模仿氣象署日出日沒回應的鍵的結構；縣市名稱、日期與時刻都是虛構的，"
                  "不是氣象署的資料。")


def reply_doc(*counties: dict, success="true") -> dict:
    doc = {"result": {"resource_id": "SYNTHETIC", "fields": [{"id": "SYNTHETIC", "type": "String"}]},
           "records": {"dataid": "SYNTHETIC", "note": SYNTHETIC_NOTE, "locations": {"location": list(counties)}}}
    if success is not ...:
        doc["success"] = success
    return doc


def encode(doc) -> bytes:
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def parse(doc_or_bytes) -> DuskTable:
    data = doc_or_bytes if type(doc_or_bytes) is bytes else encode(doc_or_bytes)
    return parse_dusk_table(data, fetched_at=FETCHED)


def synthetic_reply() -> bytes:
    """A whole synthetic reply: two made-up counties, 2031-03-08 to 2031-03-12. 測試縣甲 has an
    `HH:MM` value, an `HH:MM:SS` value, a `-`, a blank and another `HH:MM`; 測試市乙 has values on
    every date but the dates are written out of order."""
    doc = {"_note": SYNTHETIC_NOTE, **reply_doc(
        county(KA, [entry(D8, "18:05"), entry(D9, "18:06:30"), entry(D10, "-"), entry(D11, ""),
                    entry(D12, "18:09")]),
        county(KB, [entry(D10, "17:58"), entry(D8, "17:56"), entry(D9, "17:57"), entry(D12, "18:00"),
                    entry(D11, "17:59")]))}
    return (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


RAW = synthetic_reply()
TABLE = parse(RAW)


def assert_failure(call, reason: str) -> DuskError:
    """The call raises DuskError with `reason`, unknown_class SOURCE_ERROR, fixed text, no chained
    exception, and no marker of the input in any of its text."""
    with pytest.raises(DuskError) as caught:
        call()
    error = caught.value
    assert type(error) is DuskError
    assert error.reason == reason
    assert error.unknown_class == "SOURCE_ERROR"
    assert str(error) == f"dusk: {DK._FAILURE_MESSAGES[reason]}"
    assert error.__cause__ is None and error.__context__ is None
    text = "".join(traceback.format_exception(error)) + repr(error)
    assert MARK not in text
    return error


def assert_clean_error(error: BaseException) -> None:
    assert error.__cause__ is None and error.__context__ is None
    assert MARK not in "".join(traceback.format_exception(error)) + repr(error)


def at(day: date, h: int, m: int = 0, s: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, h, m, s, tzinfo=TAIPEI)


# ================================================================ AC(1) parsing and every case of dusk_for

def test_ac1_the_synthetic_reply_is_parsed():
    assert TABLE.fetched_at == FETCHED
    assert TABLE.sha256 == hashlib.sha256(RAW).hexdigest()
    assert TABLE.dataset_id == "A-B0062-001"
    assert [c.name for c in TABLE.counties] == [KA, KB]
    a, b = TABLE.counties
    assert a.days == (DuskDay(D8, time(18, 5)), DuskDay(D9, time(18, 6, 30)), DuskDay(D10, None),
                      DuskDay(D11, None), DuskDay(D12, time(18, 9)))
    assert [d.date for d in b.days] == [D8, D9, D10, D11, D12]  # sorted by date
    assert [d.end_civil for d in b.days] == [time(17, 56), time(17, 57), time(17, 58), time(17, 59), time(18, 0)]
    assert TABLE.county(KC) is None and a.day(D13) is None


@pytest.mark.parametrize("data_mode", ["live", "snapshot"])
@pytest.mark.parametrize("county_name, plan_date, expected", [
    (KA, D8, time(18, 5)),            # HH:MM
    (KA, D9, time(18, 6, 30)),        # HH:MM:SS
    (KA, D12, time(18, 9)),
    (KB, D8, time(17, 56)),
    (KB, D12, time(18, 0)),
])
def test_ac1_a_value_gives_the_civil_dusk_of_that_day(data_mode, county_name, plan_date, expected):
    got = dusk_for(TABLE, county_name, plan_date, data_mode=data_mode)
    assert type(got) is DuskInput
    assert got.civil_dusk == datetime.combine(plan_date, expected, tzinfo=TAIPEI)
    assert got.civil_dusk.date() == plan_date and got.civil_dusk.utcoffset() == timedelta(hours=8)
    assert got.unknown_class is None
    assert got.evidence["evidence_id"] == "EV-DUSK"


@pytest.mark.parametrize("data_mode", ["live", "snapshot"])
@pytest.mark.parametrize("plan_date", [D7, D13, date(2031, 1, 1), date(2032, 3, 8), date(2030, 3, 8)])
def test_ac1_a_date_not_in_the_table_is_no_source(data_mode, plan_date):
    for name in (KA, KB):
        got = dusk_for(TABLE, name, plan_date, data_mode=data_mode)
        assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, "NO_SOURCE", None)


def test_ac1_a_date_missing_inside_the_range_is_no_source():
    table = parse(reply_doc(county(KA, [entry(D8, "18:05"), entry(D10, "18:07")])))
    got = dusk_for(table, KA, D9, data_mode="snapshot")
    assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, "NO_SOURCE", None)
    assert dusk_for(table, KA, D10, data_mode="snapshot").civil_dusk == at(D10, 18, 7)


@pytest.mark.parametrize("data_mode", ["live", "snapshot"])
@pytest.mark.parametrize("name", [KC, "測試縣", "測試縣甲 ", " 測試縣甲", "測試縣甲\n", "", "测试县甲", MARK,
                                  "測試市乙測試縣甲"])
def test_ac1_a_county_not_in_the_table_is_no_source(data_mode, name):
    """The name is compared exactly: a prefix, white space or another way of writing is not in the table."""
    got = dusk_for(TABLE, name, D8, data_mode=data_mode)
    assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, "NO_SOURCE", None)


def test_ac1_the_county_name_is_compared_exactly_tai_and_tai_are_different():
    table = parse(reply_doc(county("臺測試縣", [entry(D8, "18:05")])))
    assert dusk_for(table, "臺測試縣", D8, data_mode="snapshot").civil_dusk == at(D8, 18, 5)
    got = dusk_for(table, "台測試縣", D8, data_mode="snapshot")
    assert (got.civil_dusk, got.unknown_class) == (None, "NO_SOURCE")


GOOD_VALUES = [("00:00", time(0, 0)), ("18:05", time(18, 5)), ("23:59", time(23, 59)),
               ("18:05:00", time(18, 5)), ("18:05:59", time(18, 5, 59)), ("23:59:59", time(23, 59, 59))]
BAD_VALUES = ["", " ", "-", "--", "--:--", "24:00", "24:00:00", "18:60", "18:05:60", "8:05", "18:5", "18:05:7",
              "1805", "18.05", "18:05:00.0", "18:05 ", " 18:05", "18:05\n", "18時05分", "１８：０５",
              "18:05+08:00", "2031-03-08T18:05", "T18:05", "18:05:00:00", MARK, None, 1805, 18.05, True,
              [], {}, ["18:05"]]


@pytest.mark.parametrize("value, expected", GOOD_VALUES)
def test_ac1_hh_mm_and_hh_mm_ss_are_accepted(value, expected):
    table = parse(reply_doc(county(KA, [entry(D8, value)])))
    assert table.counties[0].days == (DuskDay(D8, expected),)
    got = dusk_for(table, KA, D8, data_mode="snapshot")
    assert got.civil_dusk == datetime.combine(D8, expected, tzinfo=TAIPEI) and got.unknown_class is None


@pytest.mark.parametrize("value", BAD_VALUES, ids=repr)
def test_ac1_a_value_that_is_not_hh_mm_or_hh_mm_ss_makes_that_day_source_error(value):
    """Scope (1): an unusable value makes that day unavailable (not refused, not filled in); the other
    days and counties of the same reply are unaffected (H-4)."""
    table = parse(reply_doc(county(KA, [entry(D8, "18:05"), entry(D9, value), entry(D10, "18:07")]),
                            county(KB, [entry(D9, "17:57")])))
    assert table.counties[0].days[1] == DuskDay(D9, None)
    for data_mode in ("live", "snapshot"):
        got = dusk_for(table, KA, D9, data_mode=data_mode)
        assert (got.civil_dusk, got.unknown_class, got.evidence) == (None, "SOURCE_ERROR", None)
        assert dusk_for(table, KA, D8, data_mode=data_mode).civil_dusk == at(D8, 18, 5)
        assert dusk_for(table, KA, D10, data_mode=data_mode).civil_dusk == at(D10, 18, 7)
        assert dusk_for(table, KB, D9, data_mode=data_mode).civil_dusk == at(D9, 17, 57)


def test_ac1_the_synthetic_reply_gives_every_case():
    """AC(1) over the whole synthetic reply: a value, a date missing, a county missing, values that
    are not usable."""
    cases = {(KA, D8): "value", (KA, D9): "value", (KA, D10): "SOURCE_ERROR", (KA, D11): "SOURCE_ERROR",
             (KA, D12): "value", (KA, D13): "NO_SOURCE", (KB, D7): "NO_SOURCE", (KC, D8): "NO_SOURCE"}
    for (name, day), expected in cases.items():
        got = dusk_for(TABLE, name, day, data_mode="snapshot")
        assert (got.unknown_class or "value") == expected
        assert (got.civil_dusk is None) is (expected != "value")
        assert (got.evidence is None) is (expected != "value")


@pytest.mark.parametrize("success", ["false", "False", "TRUE", "True", " true", "true ", "", MARK, True, 1, None,
                                     ..., [], {"value": "true"}], ids=repr)
def test_ac1_success_that_is_not_the_string_true_is_a_failure(success):
    """AC(1), CL-SRC-2: a reply whose `success` is not the string `"true"` (missing included) is never data."""
    assert_failure(lambda: parse(reply_doc(county(KA, [entry(D8, "18:05")]), success=success)), "unsuccessful")


def test_ac1_success_false_without_records_is_unsuccessful():
    assert_failure(lambda: parse({"success": "false"}), "unsuccessful")
    assert_failure(lambda: parse({"success": "false", "records": MARK}), "unsuccessful")


def _drop(path):
    def edit(doc):
        target = doc
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]
    return edit


def _set(path, value):
    def edit(doc):
        target = doc
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return edit


def _append(path, value):
    def edit(doc):
        target = doc
        for key in path:
            target = target[key]
        target.append(value)
    return edit


LOCS = ("records", "locations", "location")
LOC = LOCS + (0,)
TIME0 = LOC + ("time", 0)

STRUCTURE_CASES = {
    "no records": _drop(("records",)),
    "records not an object": _set(("records",), [MARK]),
    "no locations": _drop(("records", "locations")),
    "locations a list": _set(("records", "locations"), [{"location": []}]),
    "no location": _drop(LOCS),
    "location not a list": _set(LOCS, {"x": MARK}),
    "location empty": _set(LOCS, []),
    "county not an object": _set(LOC, MARK),
    "no CountyName": _drop(LOC + ("CountyName",)),
    "CountyName not a str": _set(LOC + ("CountyName",), 7),
    "CountyName null": _set(LOC + ("CountyName",), None),
    "CountyName empty": _set(LOC + ("CountyName",), ""),
    "CountyName with a control character": _set(LOC + ("CountyName",), "測試\n" + MARK),
    "CountyName with a tab": _set(LOC + ("CountyName",), "測試\t縣"),
    "no time": _drop(LOC + ("time",)),
    "time not a list": _set(LOC + ("time",), {"Date": MARK}),
    "entry not an object": _set(TIME0, MARK),
    "no Date": _drop(TIME0 + ("Date",)),
    "Date not a str": _set(TIME0 + ("Date",), 20310308),
    "Date null": _set(TIME0 + ("Date",), None),
    "Date with a time": _set(TIME0 + ("Date",), "2031-03-08T00:00:00"),
    "Date with slashes": _set(TIME0 + ("Date",), "2031/03/08"),
    "Date without leading zeros": _set(TIME0 + ("Date",), "2031-3-8"),
    "Date in the basic format": _set(TIME0 + ("Date",), "20310308"),
    "Date as a week date": _set(TIME0 + ("Date",), "2031-W10-6"),
    "Date that does not exist": _set(TIME0 + ("Date",), "2031-02-30"),
    "Date with white space": _set(TIME0 + ("Date",), " 2031-03-08"),
    "Date with a marker": _set(TIME0 + ("Date",), MARK),
    "no EndCivilTwilightTime": _drop(TIME0 + ("EndCivilTwilightTime",)),
    "a date twice in a county": _append(LOC + ("time",), entry(D8, "18:30")),
    "a county twice": _append(LOCS, county(KA, [entry(D9, "18:06")])),
}


@pytest.mark.parametrize("label", sorted(STRUCTURE_CASES))
def test_ac1_a_missing_key_or_a_wrong_structure_is_a_failure_without_partial_data(label):
    """A wrong structure refuses the whole reply: no partial table (H-4). The other county is
    well-formed, so a partial table would have been possible."""
    doc = reply_doc(county(KA, [entry(D8, "18:05"), entry(D9, "18:06")]), county(KB, [entry(D8, "17:56")]))
    STRUCTURE_CASES[label](doc)
    assert_failure(lambda: parse(doc), "structure")


@pytest.mark.parametrize("top", [[], [{"success": "true"}], "true", 1, None, True])
def test_ac1_a_top_level_that_is_not_an_object_is_structure(top):
    assert_failure(lambda: parse(encode(top)), "structure")


@pytest.mark.parametrize("data", [
    b'{"success": "true", "success": "true", "records": {}}',
    encode(reply_doc(county(KA, [entry(D8, "18:05")]))).replace(b'"CountyName"', b'"CountyName": "x", "CountyName"'),
    b"\xef\xbb\xbf" + encode(reply_doc(county(KA, [entry(D8, "18:05")]))),
    json.dumps(reply_doc(county(KA, [entry(D8, "18:05")])), ensure_ascii=False).encode("utf-16"),
    b'{"success": "true", "x": NaN}',
    b'{"success": "true", "x": 1e999}',
    b"\xff\xfe",
    "{\"success\": \"true\", \"records\": \"測試\"}".encode("big5"),
    b"",
    b"success true",
    encode(reply_doc(county(KA, [entry(D8, "18:05")])))[:-3],
], ids=["duplicate top key", "duplicate nested key", "BOM", "UTF-16", "NaN", "1e999", "not UTF-8", "Big5",
        "empty", "text", "truncated"])
def test_ac1_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures(data):
    assert_failure(lambda: parse(data), "not_json")


def test_ac1_keys_that_are_not_needed_are_ignored_and_only_two_keys_of_an_entry_are_read():
    doc = reply_doc(county(KA, [{"Date": D8.isoformat(), "EndCivilTwilightTime": "18:05", "Other": [MARK]}]))
    doc["records"]["locations"]["extra"] = MARK
    doc["records"]["locations"]["location"][0]["extra"] = {"x": MARK}
    doc["extra"] = MARK
    del doc["result"], doc["records"]["dataid"], doc["records"]["note"]
    table = parse(doc)
    assert table.counties == (DuskCounty(KA, (DuskDay(D8, time(18, 5)),)),)


def test_ac1_a_county_without_dates_is_kept_and_has_no_source():
    table = parse(reply_doc(county(KA, []), county(KB, [entry(D8, "17:56")])))
    assert table.counties[0] == DuskCounty(KA, ())
    got = dusk_for(table, KA, D8, data_mode="snapshot")
    assert (got.civil_dusk, got.unknown_class) == (None, "NO_SOURCE")


@pytest.mark.parametrize("kwargs, error", [
    ({"response_bytes": RAW.decode("utf-8"), "fetched_at": FETCHED}, TypeError),
    ({"response_bytes": bytearray(RAW), "fetched_at": FETCHED}, TypeError),
    ({"response_bytes": None, "fetched_at": FETCHED}, TypeError),
    ({"response_bytes": RAW, "fetched_at": datetime(2031, 3, 1, 9, 0)}, TypeError),
    ({"response_bytes": RAW, "fetched_at": datetime(2031, 3, 1, 9, 0, tzinfo=timezone.utc)}, TypeError),
    ({"response_bytes": RAW, "fetched_at": "2031-03-01T09:00:00+08:00"}, TypeError),
    ({"response_bytes": RAW, "fetched_at": date(2031, 3, 1)}, TypeError),
])
def test_ac1_arguments_of_the_wrong_type_are_refused(kwargs, error):
    with pytest.raises(error) as caught:
        parse_dusk_table(kwargs["response_bytes"], fetched_at=kwargs["fetched_at"])
    assert type(caught.value) is error
    assert_clean_error(caught.value)


def test_ac1_the_reasons_are_closed_and_every_failure_is_source_error():
    assert DK.FAILURE_REASONS == ("not_json", "unsuccessful", "structure")
    assert set(DK._FAILURE_MESSAGES) == set(DK.FAILURE_REASONS)
    for reason in DK.FAILURE_REASONS:
        assert DuskError(reason).unknown_class == "SOURCE_ERROR"
        assert issubclass(DuskError, ValueError)
    with pytest.raises(ValueError):
        DuskError("timeout")
    assert (no_source().civil_dusk, no_source().unknown_class, no_source().evidence) == (None, "NO_SOURCE", None)
    assert (source_error().civil_dusk, source_error().unknown_class, source_error().evidence) == \
        (None, "SOURCE_ERROR", None)
    assert type(no_source()) is DuskInput and type(source_error()) is DuskInput


@pytest.mark.parametrize("args, kwargs, error", [
    ((None, KA, D8), {"data_mode": "snapshot"}, TypeError),
    ((RAW, KA, D8), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, None, D8), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, 7, D8), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, KA, "2031-03-08"), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, KA, datetime(2031, 3, 8, 12, 0, tzinfo=TAIPEI)), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, KA, None), {"data_mode": "snapshot"}, TypeError),
    ((TABLE, KA, D8), {"data_mode": None}, TypeError),
    ((TABLE, KA, D8), {"data_mode": "live_api"}, ValueError),
    ((TABLE, KA, D8), {"data_mode": "Snapshot"}, ValueError),
    ((TABLE, KA, D8), {"data_mode": MARK}, ValueError),
    ((TABLE, KA, D8), {"data_mode": ""}, ValueError),
])
def test_ac1_wrong_arguments_of_dusk_for_raise_instead_of_giving_a_result(args, kwargs, error):
    with pytest.raises(error) as caught:
        dusk_for(*args, **kwargs)
    assert type(caught.value) is error
    assert_clean_error(caught.value)


def test_ac1_data_mode_is_keyword_only():
    with pytest.raises(TypeError):
        dusk_for(TABLE, KA, D8, "snapshot")  # type: ignore[misc]
    assert inspect.signature(dusk_for).parameters["data_mode"].kind is inspect.Parameter.KEYWORD_ONLY
    assert inspect.signature(parse_dusk_table).parameters["fetched_at"].kind is inspect.Parameter.KEYWORD_ONLY


# ================================================================ AC(2) DuskInput and the Evidence checks

def _other_inputs():
    """The other TL inputs of `check_tool_evidence`, without evidence (synthetic)."""
    return StationInputs((), "synthetic-1", {}, None), RoadEventsInput(False, (), None), Rule3Input(lambda c: {}, None)


def _all_outputs():
    names = (KA, KB, KC, "")
    days = (D7, D8, D9, D10, D11, D12, D13)
    for data_mode in ("live", "snapshot"):
        for name in names:
            for day in days:
                yield data_mode, name, day, dusk_for(TABLE, name, day, data_mode=data_mode)


def test_ac2_every_output_passes_the_dusk_input_and_the_evidence_checks():
    """AC(2): every output of `dusk_for` over the synthetic table is a `planner.types.DuskInput`
    (built through its checks, so `DuskInput(*fields)` gives it again), its Evidence passes
    `plan.validate_evidence`, and `check_tool_evidence` (TL-5, S8) accepts it in its own data mode."""
    stations, road, rule3 = _other_inputs()
    count = {"value": 0, "NO_SOURCE": 0, "SOURCE_ERROR": 0}
    for data_mode, _, _, got in _all_outputs():
        assert type(got) is DuskInput
        rebuilt = DuskInput(got.civil_dusk, got.unknown_class, copy.deepcopy(got.evidence))
        assert (rebuilt.civil_dusk, rebuilt.unknown_class, rebuilt.evidence) == \
            (got.civil_dusk, got.unknown_class, got.evidence)
        if got.evidence is not None:
            assert validate_evidence(got.evidence) == []
        assert check_tool_evidence(data_mode, got, stations, road, rule3) is None
        count[got.unknown_class or "value"] += 1
    assert count == {"value": 2 * 8, "NO_SOURCE": 2 * 18, "SOURCE_ERROR": 2 * 2}


def test_ac2_snapshot_mode_refuses_a_live_output_and_live_mode_takes_both():
    """AC(2), S8: an output made with `data_mode = live` has `live_api` evidence, which Snapshot Mode
    refuses; the planner's own check catches it (the module does not hide it)."""
    stations, road, rule3 = _other_inputs()
    live = dusk_for(TABLE, KA, D8, data_mode="live")
    snap = dusk_for(TABLE, KA, D8, data_mode="snapshot")
    with pytest.raises(ValueError, match="Snapshot Mode does not accept live_api evidence"):
        check_tool_evidence("snapshot", live, stations, road, rule3)
    assert check_tool_evidence("snapshot", snap, stations, road, rule3) is None
    assert check_tool_evidence("live", live, stations, road, rule3) is None
    assert check_tool_evidence("live", snap, stations, road, rule3) is None


def test_ac2_the_evidence_of_each_data_mode():
    """Scope (2): `snapshot` gives `source_type = snapshot` with `snapshot_at = fetched_at`; `live`
    gives `live_api` with `fetched_at`; the other time fields are null; not simulated (SPEC-001 6)."""
    stamp = "2031-03-01T09:15:30.123456+08:00"
    common = {"evidence_id": "EV-DUSK", "source": DK.SOURCE_NAME, "built_at": None,
              "version": f"A-B0062-001 回應 SHA-256 {hashlib.sha256(RAW).hexdigest()}",
              "coverage": f"{KA}，2031-03-09 的民用暮光終", "simulated": False}
    assert dusk_for(TABLE, KA, D9, data_mode="snapshot").evidence == {
        **common, "source_type": "snapshot", "fetched_at": None, "snapshot_at": stamp}
    assert dusk_for(TABLE, KA, D9, data_mode="live").evidence == {
        **common, "source_type": "live_api", "fetched_at": stamp, "snapshot_at": None}
    assert "中央氣象署日出日沒" in DK.SOURCE_NAME


def test_ac2_the_output_does_not_share_state_with_the_table():
    got = dusk_for(TABLE, KA, D8, data_mode="snapshot")
    got.evidence["coverage"] = MARK
    assert dusk_for(TABLE, KA, D8, data_mode="snapshot").evidence["coverage"] != MARK


# ================================================================ AC(3) rule 1 with the outputs

def _rule1(dusk: DuskInput, eta_safe_end: datetime, latest_arrival: datetime):
    evidence_ids = ["EV-ETA"] + (["EV-DUSK"] if dusk.evidence is not None else [])
    return judge_rule1(eta_status="ok", eta_safe_end=eta_safe_end, latest_arrival=latest_arrival,
                       civil_dusk=dusk.civil_dusk, dusk_unknown_class=dusk.unknown_class, trip_type="one_way",
                       eta_unknown_detail=None, evidence_ids=evidence_ids)


@pytest.mark.parametrize("eta", [(16, 0), (17, 59), (19, 0)])
def test_ac3_no_source_with_the_eta_within_the_latest_arrival_is_unknown(eta):
    """AC(3), H-4: `NO_SOURCE` (a date not in the table) and an ETA not over the latest arrival give
    rule 1 UNKNOWN `R1_DUSK_UNAVAILABLE` (`NO_SOURCE`), never PASS; also when the ETA is equal to the
    latest arrival, and when it would be after any dusk of the table."""
    dusk = dusk_for(TABLE, KA, D13, data_mode="snapshot")
    outcome = _rule1(dusk, at(D13, *eta), at(D13, 19, 0))
    rule = outcome.rule_result
    assert (rule["result"], rule["reason_code"], rule["reason_class"]) == ("UNKNOWN", "R1_DUSK_UNAVAILABLE", "NO_SOURCE")
    assert rule["evidence_ids"] == ["EV-ETA"]
    assert outcome.time_limit == at(D13, 19, 0)


def test_ac3_no_source_for_a_county_and_source_error_are_unknown():
    for dusk, reason_class in ((dusk_for(TABLE, KC, D8, data_mode="snapshot"), "NO_SOURCE"),
                               (dusk_for(TABLE, KA, D10, data_mode="snapshot"), "SOURCE_ERROR"),
                               (dusk_for(TABLE, KA, D11, data_mode="live"), "SOURCE_ERROR"),
                               (source_error(), "SOURCE_ERROR"), (no_source(), "NO_SOURCE")):
        rule = _rule1(dusk, at(D10, 16, 0), at(D10, 18, 0)).rule_result
        assert (rule["result"], rule["reason_code"], rule["reason_class"]) == \
            ("UNKNOWN", "R1_DUSK_UNAVAILABLE", reason_class)
        assert rule["evidence_ids"] == ["EV-ETA"]


def test_ac3_no_source_with_the_eta_over_the_latest_arrival_is_fail():
    dusk = dusk_for(TABLE, KA, D13, data_mode="snapshot")
    rule = _rule1(dusk, at(D13, 18, 1), at(D13, 18, 0)).rule_result
    assert (rule["result"], rule["reason_code"]) == ("FAIL", "R1_OVER_LATEST_ARRIVAL")


def test_ac3_a_value_is_used_as_the_limit():
    """With a value, rule 1 compares with the civil dusk of that day and cites `EV-DUSK`."""
    dusk = dusk_for(TABLE, KA, D9, data_mode="snapshot")  # 18:06:30
    over = _rule1(dusk, at(D9, 18, 6, 31), at(D9, 20, 0))
    assert (over.rule_result["result"], over.rule_result["reason_code"]) == ("FAIL", "R1_OVER_CIVIL_DUSK")
    assert over.rule_result["evidence_ids"] == ["EV-ETA", "EV-DUSK"]
    within = _rule1(dusk, at(D9, 18, 6, 30), at(D9, 20, 0))
    assert (within.rule_result["result"], within.rule_result["reason_code"]) == ("PASS", "R1_WITHIN_LIMIT")
    assert within.time_limit == at(D9, 18, 6, 30) and within.time_margin_s == 0


def test_ac3_no_unknown_output_can_give_a_pass():
    """H-4 over every output: an output without a value never gives rule 1 PASS, whatever the ETA."""
    for _, _, day, got in _all_outputs():
        if got.civil_dusk is not None:
            continue
        for eta in (at(day, 0, 0), at(day, 12, 0), at(day, 23, 0)):
            assert _rule1(got, eta, at(day, 23, 59)).rule_result["result"] == "UNKNOWN"


# ================================================================ scope (3) the table file

def test_file_round_trip(tmp_path):
    path = tmp_path / "dusk-table.json"
    digest = write_table(TABLE, path)
    data = path.read_bytes()
    assert digest == hashlib.sha256(data).hexdigest()
    back = read_table(path)
    assert back == TABLE
    for name in (KA, KB, KC):
        for day in (D7, D8, D9, D10, D11, D12, D13):
            for data_mode in ("live", "snapshot"):
                a, b = dusk_for(TABLE, name, day, data_mode=data_mode), dusk_for(back, name, day, data_mode=data_mode)
                assert (a.civil_dusk, a.unknown_class, a.evidence) == (b.civil_dusk, b.unknown_class, b.evidence)
    assert table_from_json(table_to_json(back).encode("utf-8")) == TABLE


def test_file_the_text_is_deterministic_and_has_the_closed_keys():
    text = table_to_json(TABLE)
    assert text == table_to_json(parse(RAW)) and text.endswith("}\n") and "\r" not in text
    document = json.loads(text)
    assert set(document) == {"format", "note", "dataset_id", "fetched_at", "sha256", "counties"}
    assert document["format"] == "moto-dusk-table/1" and document["note"] == DK.NOTE
    assert document["dataset_id"] == "A-B0062-001"
    assert document["fetched_at"] == "2031-03-01T09:15:30.123456+08:00"
    assert document["sha256"] == hashlib.sha256(RAW).hexdigest()
    assert document["counties"][0] == {"county_name": KA, "days": [
        {"date": "2031-03-08", "end_civil_twilight": "18:05:00"},
        {"date": "2031-03-09", "end_civil_twilight": "18:06:30"},
        {"date": "2031-03-10", "end_civil_twilight": None},
        {"date": "2031-03-11", "end_civil_twilight": None},
        {"date": "2031-03-12", "end_civil_twilight": "18:09:00"}]}
    assert text == json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _table_edit(edit):
    document = json.loads(table_to_json(TABLE))
    edit(document)
    return json.dumps(document, ensure_ascii=False).encode("utf-8")


DAY0 = ("counties", 0, "days", 0)

FILE_CASES = {
    "extra key": _set(("extra",), 1),
    "no note": _drop(("note",)),
    "another format": _set(("format",), "moto-dusk-table/2"),
    "another note": _set(("note",), "x"),
    "another dataset": _set(("dataset_id",), "F-D0047-089"),
    "fetched_at without offset": _set(("fetched_at",), "2031-03-01T09:15:30"),
    "fetched_at in UTC": _set(("fetched_at",), "2031-03-01T01:15:30+00:00"),
    "fetched_at with Z": _set(("fetched_at",), "2031-03-01T01:15:30Z"),
    "fetched_at that does not exist": _set(("fetched_at",), "2031-02-30T09:15:30+08:00"),
    "fetched_at not a str": _set(("fetched_at",), 1),
    "sha256 upper case": _set(("sha256",), "A" * 64),
    "sha256 short": _set(("sha256",), "a" * 63),
    "counties not a list": _set(("counties",), {}),
    "counties empty": _set(("counties",), []),
    "county extra key": _set(("counties", 0, "extra"), 1),
    "county name empty": _set(("counties", 0, "county_name"), ""),
    "county name not a str": _set(("counties", 0, "county_name"), 1),
    "county twice": lambda d: d["counties"].append(copy.deepcopy(d["counties"][0])),
    "days not a list": _set(("counties", 0, "days"), {}),
    "day extra key": _set(DAY0 + ("extra",), 1),
    "day without a value key": _drop(DAY0 + ("end_civil_twilight",)),
    "date that does not exist": _set(DAY0 + ("date",), "2031-02-30"),
    "date not a str": _set(DAY0 + ("date",), 20310308),
    "dates out of order": lambda d: d["counties"][0]["days"].reverse(),
    "a date twice": lambda d: d["counties"][0]["days"].append(copy.deepcopy(d["counties"][0]["days"][0])),
    "value HH:MM (the file writes HH:MM:SS)": _set(DAY0 + ("end_civil_twilight",), "18:05"),
    "value out of range": _set(DAY0 + ("end_civil_twilight",), "24:00:00"),
    "value a blank": _set(DAY0 + ("end_civil_twilight",), ""),
    "value a dash": _set(DAY0 + ("end_civil_twilight",), "-"),
    "value a number": _set(DAY0 + ("end_civil_twilight",), 1805),
    "value with microseconds": _set(DAY0 + ("end_civil_twilight",), "18:05:00.000001"),
}


@pytest.mark.parametrize("label", sorted(FILE_CASES))
def test_file_a_table_text_that_breaks_the_format_is_refused(label):
    data = _table_edit(FILE_CASES[label])
    assert_failure(lambda: table_from_json(data), "structure")


@pytest.mark.parametrize("data", [b'{"format": "a", "format": "a"}', b"\xef\xbb\xbf{}", b"[", b"\xff", b""])
def test_file_bytes_that_are_not_strict_json_are_refused(data):
    assert_failure(lambda: table_from_json(data), "not_json")


@pytest.mark.parametrize("top", [[], "x", 1, None])
def test_file_a_top_level_that_is_not_an_object_is_refused(top):
    assert_failure(lambda: table_from_json(json.dumps(top).encode("utf-8")), "structure")


def test_file_wrong_argument_types():
    with pytest.raises(TypeError):
        table_from_json(table_to_json(TABLE))  # str, not bytes
    with pytest.raises(TypeError):
        table_to_json(RAW)
    with pytest.raises(TypeError):
        write_table({"counties": []}, "never-written.json")


def test_file_write_creates_only_the_given_file_and_never_overwrites(tmp_path):
    folder = tmp_path / "out"
    folder.mkdir()
    path = folder / "table.json"
    write_table(TABLE, path)
    assert sorted(p.name for p in folder.iterdir()) == ["table.json"]
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        write_table(TABLE, path)
    assert path.read_bytes() == before
    with pytest.raises(FileNotFoundError):
        write_table(TABLE, tmp_path / "missing-folder" / "table.json")
    with pytest.raises(FileNotFoundError):
        read_table(tmp_path / "missing.json")


def test_types_check_their_fields():
    with pytest.raises(TypeError):
        DuskDay(datetime(2031, 3, 8, tzinfo=TAIPEI), time(18, 5))
    with pytest.raises(TypeError):
        DuskDay("2031-03-08", time(18, 5))
    with pytest.raises(TypeError):
        DuskDay(D8, time(18, 5, tzinfo=TAIPEI))
    with pytest.raises(TypeError):
        DuskDay(D8, time(18, 5, 0, 1))
    with pytest.raises(TypeError):
        DuskDay(D8, "18:05")
    with pytest.raises(ValueError):
        DuskCounty("", ())
    with pytest.raises(ValueError):
        DuskCounty("測試\x7f", ())
    with pytest.raises(TypeError):
        DuskCounty(KA, [DuskDay(D8, None)])
    with pytest.raises(ValueError):
        DuskCounty(KA, (DuskDay(D9, None), DuskDay(D8, None)))
    with pytest.raises(ValueError):
        DuskCounty(KA, (DuskDay(D8, None), DuskDay(D8, time(18, 5))))
    good = DuskCounty(KA, (DuskDay(D8, time(18, 5)),))
    with pytest.raises(TypeError):
        DuskTable(datetime(2031, 3, 1), "a" * 64, (good,))
    with pytest.raises(TypeError):
        DuskTable(datetime(2031, 3, 1, tzinfo=timezone.utc), "a" * 64, (good,))
    with pytest.raises(ValueError):
        DuskTable(FETCHED, "A" * 64, (good,))
    with pytest.raises(TypeError):
        DuskTable(FETCHED, "a" * 64, ())
    with pytest.raises(TypeError):
        DuskTable(FETCHED, "a" * 64, [good])
    with pytest.raises(ValueError):
        DuskTable(FETCHED, "a" * 64, (good, DuskCounty(KA, ())))
    for cls in (DuskDay, DuskCounty, DuskTable):
        assert dataclasses.fields(cls) and cls.__dataclass_params__.frozen


# ================================================================ AC(4) no network, no environment variable

ALLOWED_IMPORTS = {"__future__", "json", "re", "dataclasses", "datetime", "pathlib",
                   "moto_copilot.contracts.freeze_manifest", "moto_copilot.planner.types"}
BANNED_NAMES = {"os", "environ", "getenv", "putenv", "open", "print", "logging", "sys", "io", "socket", "http",
                "urllib", "ssl", "subprocess", "requests", "dotenv", "write_text", "write_bytes", "mkdir",
                "unlink", "remove", "rename", "urlopen", "input", "eval", "exec", "__import__", "import_module",
                "CwaClient", "fetch"}


def _tree():
    return ast.parse(MODULE.read_text(encoding="utf-8"))


def test_ac4_ast_the_module_imports_only_the_allowed_modules():
    found = set()
    for node in ast.walk(_tree()):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            found.add(node.module)
    assert found == ALLOWED_IMPORTS


def test_ac4_ast_no_environment_file_log_network_or_print_access():
    for node in ast.walk(_tree()):
        if isinstance(node, ast.Name):
            assert node.id not in BANNED_NAMES, node.id
        elif isinstance(node, ast.Attribute):
            assert node.attr not in BANNED_NAMES, node.attr
    calls = {node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id
             for node in ast.walk(_tree()) if isinstance(node, ast.Call)
             and isinstance(node.func, (ast.Attribute, ast.Name))}
    assert "read_bytes" in calls and "write_text_once" in calls  # the only file operations
    assert not calls & {"open", "write_text", "write_bytes", "touch", "mkdir"}
    text = MODULE.read_text(encoding="utf-8")
    assert ".env" not in text and "CWA_API_KEY" not in text and re.search(r"\benviron\b", text) is None
    assert "opendata" not in text and "https" not in text


class _Spy:
    """Records every environment and file access while it is active, and makes it fail."""

    def __init__(self, monkeypatch):
        self.monkeypatch, self.log = monkeypatch, []

    def _refuse(self, what):
        def refuse(*args, **kwargs):
            self.log.append(what)
            raise AssertionError(f"{what} during an SRC-5 call")
        return refuse

    def __enter__(self):
        self._context = self.monkeypatch.context()
        mp = self._context.__enter__()
        spy = self

        class Environ(dict):
            def __getitem__(self, key):
                spy.log.append("environ")
                raise KeyError(key)

            def get(self, *args):
                spy.log.append("environ.get")
                return None

            def __contains__(self, key):
                spy.log.append("environ.contains")
                return False

        mp.setattr(os, "environ", Environ())
        for name in ("getenv", "open", "stat", "listdir", "scandir", "mkdir", "remove", "rename", "replace"):
            mp.setattr(os, name, self._refuse(f"os.{name}"))
        mp.setattr(builtins, "open", self._refuse("open"))
        mp.setattr(io, "open", self._refuse("io.open"))
        for name in ("open", "read_bytes", "read_text", "write_bytes", "write_text", "exists", "mkdir", "touch"):
            mp.setattr(Path, name, self._refuse(f"Path.{name}"))
        return self

    def __exit__(self, *exc):
        self._context.__exit__(*exc)
        return False


def test_ac4_runtime_parse_query_and_text_touch_no_environment_and_no_file(monkeypatch):
    raw = RAW
    with _Spy(monkeypatch) as spy:
        table = parse_dusk_table(raw, fetched_at=FETCHED)
        for data_mode in ("live", "snapshot"):
            for name, day in ((KA, D8), (KA, D10), (KC, D8), (KB, D13)):
                dusk_for(table, name, day, data_mode=data_mode)
        text = table_to_json(table)
        table_from_json(text.encode("utf-8"))
        for bad in (b"", encode({"success": "false"}), encode(reply_doc(county(KA, [])) | {"records": 1})):
            with pytest.raises(DuskError):
                parse_dusk_table(bad, fetched_at=FETCHED)
    assert spy.log == []


def test_ac4_the_spy_detects_access(monkeypatch):
    with _Spy(monkeypatch) as spy:
        with pytest.raises(AssertionError):
            read_table("anything.json")
        os.environ.get("X")
    assert spy.log == ["Path.read_bytes", "environ.get"]


def test_ac4_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("opendata.cwa.gov.tw", 443))


def test_ac4_there_is_no_endpoint_key_or_client_parameter():
    assert list(inspect.signature(parse_dusk_table).parameters) == ["response_bytes", "fetched_at"]
    assert list(inspect.signature(dusk_for).parameters) == ["table", "county_name", "plan_date", "data_mode"]
    assert list(inspect.signature(table_from_json).parameters) == ["data"]
    assert list(inspect.signature(write_table).parameters) == ["table", "path"]


# ================================================================ wording and synthetic data

def test_the_module_says_missing_data_is_unknown_and_not_a_default():
    assert "never given a default" in DK.__doc__ and "never PASS by default" in DK.__doc__
    assert "不補值" in DK.NOTE and "不因此預設為 PASS" in DK.NOTE
    text = MODULE.read_text(encoding="utf-8")
    assert "P90" not in text and "百分位" not in text and "警特報" not in text


def test_the_test_data_is_marked_synthetic():
    document = json.loads(RAW)
    assert "SYNTHETIC" in document["_note"] and "不是氣象署的資料" in document["_note"]
    names = [x["CountyName"] for x in document["records"]["locations"]["location"]]
    assert names and all(name.startswith("測試") for name in names)
    dates = [t["Date"] for x in document["records"]["locations"]["location"] for t in x["time"]]
    assert dates and all(d.startswith("2031-") for d in dates)
    assert "Latitude" not in RAW.decode("utf-8") and "Longitude" not in RAW.decode("utf-8")
