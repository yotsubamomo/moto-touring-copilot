"""SRC-4 (SPEC-SRC v2 section 12.3): forecast snapshot and query, `moto_copilot.sources.forecast`.

AC(1) to AC(7) are each named in their tests; the scope's item (4) (the snapshot file) is in the
`test_file_*` tests. High-risk categories: H-4 (missing, failed or uncovered forecasts give an UNKNOWN
reason and never a filled-in value) and H-3 (a county forecast is not rule 3's township forecast; the
rain probability rule is not an official warning).

Everything is synthetic. The replies are built in this file (`synthetic_reply` and the helpers
below); they only copy the key layout of the CWA forecast replies (confirmed read-only on the public
raw replies, DD-SRC-10), and every location name (測試縣甲, 測試縣乙, ...), geocode (99xxxxxx), date
(2031) and rain probability is made up. They are kept in this file and not in tests/fixtures/sources/
because the SRC-3 test `test_the_fixture_files_are_hand_written_synthetic_scenarios` fixes the exact
list of files in that folder. No test opens a network connection, reads `.env` or an environment
variable, or writes outside `tmp_path`. These results show what the program does with these
synthetic inputs only; they are not forecasts.
"""
from __future__ import annotations

import ast
import builtins
import copy
import dataclasses
import hashlib
import io
import json
import os
import re
import socket
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from moto_copilot.sources import forecast as FC
from moto_copilot.sources.forecast import (
    ForecastError,
    ForecastLocation,
    ForecastPeriod,
    ForecastSnapshot,
    ForecastSource,
    PopResult,
    merge,
    parse_forecast,
    pop_for,
    read_snapshot,
    snapshot_from_json,
    snapshot_to_json,
    write_snapshot,
)

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src" / "moto_copilot" / "sources" / "forecast.py"
TAIPEI = timezone(timedelta(hours=8))
T0 = datetime(2031, 3, 8, 6, 0, tzinfo=TAIPEI)
FETCHED = datetime(2031, 3, 8, 5, 30, 12, 345678, tzinfo=TAIPEI)
SHORT, LONG = "F-D0047-089", "F-D0047-091"
POP3, POP12 = "3小時降雨機率", "12小時降雨機率"
A, B, C = "99000001", "99000002", "99000003"
MARK = "MARK-SRC4-ZQ"  # a synthetic marker put in bad values; it must never be echoed


def h(n: float) -> datetime:
    return T0 + timedelta(hours=n)


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """§5.0 and AC(6): no network. Connecting and name resolution raise in every test of this file."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an SRC-4 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# ================================================================ synthetic replies

def period(start: float, hours: int, value) -> dict:
    return {"StartTime": h(start).isoformat(), "EndTime": h(start + hours).isoformat(),
            "ElementValue": [{"ProbabilityOfPrecipitation": value}]}


def series(start: float, hours: int, values) -> list[dict]:
    return [period(start + k * hours, hours, v) for k, v in enumerate(values)]


def location(code: str, times: list[dict], *, name: str | None = None, element: str = POP3,
             extra: tuple = ()) -> dict:
    return {"LocationName": name or f"測試地點{code[-2:]}", "Geocode": code,
            "WeatherElement": list(extra) + [{"ElementName": element, "Time": times}]}


def reply_doc(*locations: dict, success="true") -> dict:
    doc = {"result": {"resource_id": "SYNTHETIC", "fields": []},
           "records": {"Locations": [{"Dataid": "SYNTHETIC", "Location": list(locations)}]}}
    if success is not ...:
        doc["success"] = success
    return doc


def encode(doc) -> bytes:
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def parse(doc_or_bytes, dataset_id: str = SHORT) -> ForecastSnapshot:
    data = doc_or_bytes if type(doc_or_bytes) is bytes else encode(doc_or_bytes)
    return parse_forecast(data, dataset_id=dataset_id, fetched_at=FETCHED)


def short_snapshot(*locations: dict) -> ForecastSnapshot:
    return parse(reply_doc(*locations), SHORT)


def long_snapshot(*locations: dict) -> ForecastSnapshot:
    return parse(reply_doc(*(dict(x, WeatherElement=[{**x["WeatherElement"][-1], "ElementName": POP12}])
                             for x in locations)), LONG)


SYNTHETIC_NOTE = ("合成的測試資料（SYNTHETIC）：只模仿氣象署預報回應的鍵的結構；地點、代碼、時間與數值都是虛構的，"
                  "不是氣象署的預報。")


def synthetic_reply(hours: int) -> bytes:
    """A whole synthetic reply of the 3-hour (`hours=3`) or 12-hour (`hours=12`) dataset: two made-up
    locations, a time-point element and another period element before the rain probability one."""
    element = POP3 if hours == 3 else POP12
    values = {3: (["10", "20", "30", "80", "40", "0", "5", "100"], ["0", "0", "10", "10", "20", "60", "30", "20"]),
              12: (["20", "30", "-", "50", " ", "90"], ["10", "10", "40", "-", "70", "20"])}[hours]
    point = {"ElementName": "溫度", "Time": [{"DataTime": h(k).isoformat(), "ElementValue": [{"Temperature": "99"}]}
                                           for k in (0, 1)]}
    other = {"ElementName": "天氣現象", "Time": [{"StartTime": h(0).isoformat(), "EndTime": h(hours).isoformat(),
                                               "ElementValue": [{"Weather": "測試", "WeatherCode": "99"}]}]}
    doc = {"_note": SYNTHETIC_NOTE, "success": "true",
           "result": {"resource_id": "SYNTHETIC", "fields": [{"id": "SYNTHETIC", "type": "String"}]},
           "records": {"Locations": [{"DatasetDescription": f"合成的逐 {hours} 小時預報", "LocationsName": "測試地區",
                                      "Dataid": "SYNTHETIC", "Location": [
                                          location(A, series(0, hours, values[0]), name="測試縣甲", element=element,
                                                   extra=(point, other)),
                                          location(B, series(0, hours, values[1]), name="測試縣乙", element=element,
                                                   extra=(point, other))]}]}}
    return (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


RAW3, RAW12 = synthetic_reply(3), synthetic_reply(12)


def assert_failure(call, reason: str):
    """The call raises ForecastError with `reason`, status FORECAST_UNAVAILABLE, fixed text, no
    chained exception, and no marker of the input in any of its text."""
    with pytest.raises(ForecastError) as caught:
        call()
    error = caught.value
    assert error.reason == reason
    assert error.status == "FORECAST_UNAVAILABLE"
    assert str(error) == f"forecast: {FC._FAILURE_MESSAGES[reason]}"
    assert error.__cause__ is None and error.__context__ is None
    text = "".join(traceback.format_exception(error)) + repr(error)
    assert MARK not in text
    return error


# ================================================================ AC(1) parsing

def test_ac1_the_synthetic_3_hour_reply_is_parsed():
    raw = RAW3
    snapshot = parse_forecast(raw, dataset_id=SHORT, fetched_at=FETCHED)
    assert snapshot.level == "county" and snapshot.for_rule3 is False
    assert snapshot.sources == (ForecastSource(SHORT, FETCHED, hashlib.sha256(raw).hexdigest()),)
    assert snapshot.sources[0].element == POP3 and snapshot.sources[0].hours == 3
    assert [(x.geocode, x.name) for x in snapshot.locations] == [(A, "測試縣甲"), (B, "測試縣乙")]
    first = snapshot.location(A)
    assert [p.pop for p in first.periods] == [10, 20, 30, 80, 40, 0, 5, 100]
    assert [p.start for p in first.periods] == [h(3 * k) for k in range(8)]
    assert [p.end for p in first.periods] == [h(3 * k + 3) for k in range(8)]
    assert all(p.hours == 3 and p.dataset_id == SHORT for p in first.periods)
    assert [p.pop for p in snapshot.location(B).periods] == [0, 0, 10, 10, 20, 60, 30, 20]


def test_ac1_the_synthetic_12_hour_reply_is_parsed_and_dash_and_blank_are_none():
    raw = RAW12
    snapshot = parse_forecast(raw, dataset_id=LONG, fetched_at=FETCHED)
    assert snapshot.level == "county"
    assert snapshot.sources[0].dataset_id == LONG and snapshot.sources[0].hours == 12
    assert [p.pop for p in snapshot.location(A).periods] == [20, 30, None, 50, None, 90]
    assert [p.pop for p in snapshot.location(B).periods] == [10, 10, 40, None, 70, 20]
    assert [p.start for p in snapshot.location(A).periods] == [h(12 * k) for k in range(6)]
    assert all(p.hours == 12 and p.end - p.start == timedelta(hours=12) for p in snapshot.location(A).periods)


def test_ac1_time_point_and_other_elements_are_ignored():
    """The time-point element (DataTime) and the other period element are not read: even broken
    content in them does not matter, and their values never become rain probabilities."""
    broken_point = {"ElementName": "溫度", "Time": [{"DataTime": MARK, "ElementValue": MARK}]}
    other = {"ElementName": "天氣現象", "Time": series(0, 3, ["95", "96"])}
    snapshot = short_snapshot(location(A, series(0, 3, ["10", "20"]), extra=(broken_point, other)))
    assert [p.pop for p in snapshot.location(A).periods] == [10, 20]
    point_only = {"ElementName": POP3[:-4] + "溫度", "Time": [{"DataTime": h(0).isoformat(),
                                                             "ElementValue": [{"Temperature": "99"}]}]}
    snapshot = short_snapshot(location(A, series(0, 3, ["30"]), extra=(point_only,)))
    assert [p.pop for p in snapshot.location(A).periods] == [30]


def test_ac1_only_the_datasets_own_element_is_read():
    """A 3-hour reply read as the 12-hour dataset has no `12小時降雨機率` element: structure."""
    doc = reply_doc(location(A, series(0, 3, ["10"])))
    assert parse(doc, SHORT).location(A).periods[0].pop == 10
    assert_failure(lambda: parse(doc, LONG), "structure")


@pytest.mark.parametrize("value, expected", [
    ("0", 0), ("7", 7), ("69", 69), ("70", 70), ("100", 100), (0, 0), (55, 55), (100, 100),
    ("", None), (" ", None), ("-", None), ("101", None), ("-1", None), ("05", None), ("5.0", None),
    ("50%", None), ("１０", None), (" 10", None), ("10 ", None), (None, None), (True, None), (False, None),
    (50.0, None), (101, None), (-1, None), ("abc", None), ([], None), ({}, None),
])
def test_ac1_values_that_are_not_an_integer_from_0_to_100_are_none(value, expected):
    snapshot = short_snapshot(location(A, [period(0, 3, value)]))
    assert snapshot.location(A).periods[0].pop == expected
    assert type(snapshot.location(A).periods[0].pop) is (int if expected is not None else type(None))


def test_ac1_keys_that_are_not_needed_are_ignored():
    doc = reply_doc(location(A, series(0, 3, ["10"])))
    doc["extra"] = {"anything": [1, 2]}
    doc["records"]["Locations"][0]["Location"][0]["Latitude"] = "0.0"
    doc["records"]["Locations"][0]["Location"][0]["WeatherElement"][0]["Time"][0]["extra"] = "x"
    assert parse(doc).location(A).periods[0].pop == 10


def test_ac1_several_location_groups_and_unsorted_periods():
    doc = reply_doc(location(A, list(reversed(series(0, 3, ["10", "20", "30"])))))
    doc["records"]["Locations"].append({"Location": [location(B, series(0, 3, ["40"]))]})
    snapshot = parse(doc)
    assert [p.pop for p in snapshot.location(A).periods] == [10, 20, 30]
    assert [x.geocode for x in snapshot.locations] == [A, B]


def test_ac1_a_location_without_periods_is_kept_and_covers_nothing():
    snapshot = short_snapshot(location(A, []), location(B, series(0, 3, ["10"])))
    assert snapshot.location(A).periods == ()
    assert pop_for(snapshot, (A,), h(0), h(1)) == PopResult(None, "OUT_OF_COVERAGE", ())


# ================================================================ AC(2) failures

@pytest.mark.parametrize("success", ["false", "False", "TRUE", "True", " true", "true ", True, 1, None, ...,
                                     [], {"value": "true"}])
def test_ac2_success_that_is_not_the_string_true_is_a_failure(success):
    doc = reply_doc(location(A, series(0, 3, ["10"])), success=success)
    assert_failure(lambda: parse(doc), "unsuccessful")


def test_ac2_success_false_without_records_is_unsuccessful():
    assert_failure(lambda: parse(encode({"success": "false", "message": MARK})), "unsuccessful")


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


LOC = ("records", "Locations", 0, "Location", 0)
POP_ELEMENT = LOC + ("WeatherElement", 0)
TIME0 = POP_ELEMENT + ("Time", 0)

STRUCTURE_CASES = {
    "no records": _drop(("records",)),
    "records not an object": _set(("records",), [MARK]),
    "no Locations": _drop(("records", "Locations")),
    "Locations not a list": _set(("records", "Locations"), {"x": MARK}),
    "Locations empty": _set(("records", "Locations"), []),
    "group not an object": _set(("records", "Locations", 0), MARK),
    "no Location": _drop(("records", "Locations", 0, "Location")),
    "Location empty": _set(("records", "Locations", 0, "Location"), []),
    "location not an object": _set(LOC, MARK),
    "no LocationName": _drop(LOC + ("LocationName",)),
    "LocationName not a str": _set(LOC + ("LocationName",), 7),
    "LocationName empty": _set(LOC + ("LocationName",), ""),
    "LocationName with a control character": _set(LOC + ("LocationName",), "測試\n" + MARK),
    "no Geocode": _drop(LOC + ("Geocode",)),
    "Geocode not a str": _set(LOC + ("Geocode",), 99000001),
    "Geocode not digits": _set(LOC + ("Geocode",), MARK),
    "Geocode empty": _set(LOC + ("Geocode",), ""),
    "no WeatherElement": _drop(LOC + ("WeatherElement",)),
    "WeatherElement not a list": _set(LOC + ("WeatherElement",), {}),
    "element not an object": _set(LOC + ("WeatherElement",), [MARK]),
    "no ElementName": _drop(POP_ELEMENT + ("ElementName",)),
    "no rain probability element": _set(POP_ELEMENT + ("ElementName",), "天氣現象"),
    "no Time": _drop(POP_ELEMENT + ("Time",)),
    "Time not a list": _set(POP_ELEMENT + ("Time",), MARK),
    "time entry not an object": _set(TIME0, MARK),
    "no StartTime": _drop(TIME0 + ("StartTime",)),
    "no EndTime": _drop(TIME0 + ("EndTime",)),
    "DataTime instead of StartTime": lambda d: _drop(TIME0 + ("StartTime",))(d) or _set(TIME0 + ("DataTime",),
                                                                                       h(0).isoformat())(d),
    "StartTime without offset": _set(TIME0 + ("StartTime",), "2031-03-08T06:00:00"),
    "StartTime in UTC": _set(TIME0 + ("StartTime",), "2031-03-07T22:00:00+00:00"),
    "StartTime with Z": _set(TIME0 + ("StartTime",), "2031-03-07T22:00:00Z"),
    "StartTime date only": _set(TIME0 + ("StartTime",), "2031-03-08"),
    "StartTime with a space": _set(TIME0 + ("StartTime",), "2031-03-08 06:00:00+08:00"),
    "StartTime not a calendar date": _set(TIME0 + ("StartTime",), "2031-02-30T06:00:00+08:00"),
    "StartTime not a str": _set(TIME0 + ("StartTime",), 1),
    "EndTime marker": _set(TIME0 + ("EndTime",), MARK),
    "period of 2 hours": _set(TIME0 + ("EndTime",), h(2).isoformat()),
    "period of 12 hours in the 3-hour dataset": _set(TIME0 + ("EndTime",), h(12).isoformat()),
    "end before start": _set(TIME0 + ("EndTime",), h(-3).isoformat()),
    "no ElementValue": _drop(TIME0 + ("ElementValue",)),
    "ElementValue not a list": _set(TIME0 + ("ElementValue",), {"ProbabilityOfPrecipitation": "10"}),
    "ElementValue empty": _set(TIME0 + ("ElementValue",), []),
    "ElementValue with two entries": _set(TIME0 + ("ElementValue",), [{"ProbabilityOfPrecipitation": "10"},
                                                                    {"ProbabilityOfPrecipitation": "90"}]),
    "ElementValue entry not an object": _set(TIME0 + ("ElementValue",), ["10"]),
    "no ProbabilityOfPrecipitation": _set(TIME0 + ("ElementValue",), [{"Temperature": "10"}]),
    "overlapping periods": _set(POP_ELEMENT + ("Time",), [period(0, 3, "10"), period(1, 3, "20")]),
    "a repeated period": _set(POP_ELEMENT + ("Time",), [period(0, 3, "10"), period(0, 3, "10")]),
    "two rain probability elements": lambda d: d["records"]["Locations"][0]["Location"][0]["WeatherElement"].append(
        {"ElementName": POP3, "Time": [period(6, 3, "90")]}),
    "a repeated geocode": lambda d: d["records"]["Locations"][0]["Location"].append(location(A, [period(0, 3, "1")])),
    "a repeated geocode in another group": lambda d: d["records"]["Locations"].append(
        {"Location": [location(A, [period(0, 3, "1")])]}),
}


@pytest.mark.parametrize("label", sorted(STRUCTURE_CASES))
def test_ac2_a_missing_key_or_a_wrong_structure_is_a_failure_without_partial_data(label):
    doc = reply_doc(location(A, series(0, 3, ["10", "20"])), location(B, series(0, 3, ["30"])))
    STRUCTURE_CASES[label](doc)
    assert_failure(lambda: parse(doc), "structure")


@pytest.mark.parametrize("top", [[], [{"success": "true"}], "true", 1, None])
def test_ac2_a_top_level_that_is_not_an_object_is_structure(top):
    assert_failure(lambda: parse(encode(top)), "structure")


@pytest.mark.parametrize("data", [
    b'{"success": "true", "success": "true", "records": {}}',  # a repeated key
    b'{"success": "true", "records": {"Locations": [], "Locations": []}}',
    "﻿{\"success\": \"true\"}".encode("utf-8"),  # BOM
    "{\"success\": \"true\"}".encode("utf-16"),
    b'{"success": "true", "records": {"x": NaN}}',
    b'{"success": "true", "records": {"x": 1e999}}',
    b"\xff\xfe\x00not utf-8",
    "{\"LocationName\": \"測試\"}".encode("big5"),
    b"", b"not json " + MARK.encode(), b'{"success": "true"',
])
def test_ac2_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures(data):
    assert_failure(lambda: parse(data), "not_json")


@pytest.mark.parametrize("dataset_id", ["A-B0062-001", "F-D0047-093", "F-C0032-001", "f-d0047-089", ""])
def test_ac2_a_dataset_outside_the_closed_table_is_a_failure(dataset_id):
    raw = RAW3
    assert_failure(lambda: parse_forecast(raw, dataset_id=dataset_id, fetched_at=FETCHED), "unknown_dataset")


@pytest.mark.parametrize("kwargs", [
    {"response_bytes": "{}"}, {"response_bytes": bytearray(b"{}")}, {"dataset_id": None},
    {"fetched_at": datetime(2031, 3, 8, 5, 0)}, {"fetched_at": datetime(2031, 3, 8, 5, 0, tzinfo=timezone.utc)},
    {"fetched_at": "2031-03-08T05:00:00+08:00"},
])
def test_ac2_arguments_of_the_wrong_type_are_refused(kwargs):
    args = {"response_bytes": RAW3, "dataset_id": SHORT,
            "fetched_at": FETCHED, **kwargs}
    with pytest.raises(TypeError):
        parse_forecast(args.pop("response_bytes"), **args)


def test_ac2_the_reasons_are_closed_and_every_failure_is_forecast_unavailable():
    assert FC.FAILURE_REASONS == ("unknown_dataset", "not_json", "unsuccessful", "structure")
    for reason in FC.FAILURE_REASONS:
        error = ForecastError(reason)
        assert error.status == "FORECAST_UNAVAILABLE" and isinstance(error, ValueError)
    with pytest.raises(ValueError):
        ForecastError("other")
    assert "parse_forecast" in FC.__all__ and "ForecastError" in FC.__all__


# ================================================================ AC(3) merging

def test_ac3_the_12_hour_periods_are_used_only_after_the_3_hour_coverage_ends():
    short = parse_forecast(RAW3, dataset_id=SHORT, fetched_at=FETCHED)
    long = parse_forecast(RAW12, dataset_id=LONG, fetched_at=FETCHED)
    merged = merge(short, long)
    assert merged.sources == (short.sources[0], long.sources[0])
    assert merged.level == "county" and merged.for_rule3 is False
    periods = merged.location(A).periods
    assert [(p.start, p.hours, p.pop) for p in periods] == (
        [(h(3 * k), 3, v) for k, v in enumerate([10, 20, 30, 80, 40, 0, 5, 100])]
        + [(h(24), 12, None), (h(36), 12, 50), (h(48), 12, None), (h(60), 12, 90)])
    # at the boundary instant h(24) the 3-hour data has ended: the 12-hour period starting there is used
    assert pop_for(merged, (A,), h(24), h(24)) == PopResult(None, "FORECAST_UNAVAILABLE", ((A, periods[8]),))
    assert pop_for(merged, (B,), h(23), h(24)).periods == ((B, merged.location(B).periods[7]),
                                                          (B, merged.location(B).periods[8]))
    assert pop_for(merged, (A,), h(21), h(23.9)) == PopResult(100, "OK", ((A, periods[7]),))


def test_ac3_a_12_hour_period_overlapping_the_3_hour_coverage_is_dropped_whole():
    short = short_snapshot(location(A, series(0, 3, ["10", "10", "10"])))  # coverage h(0)..h(9)
    long = long_snapshot(location(A, series(0, 12, ["90", "20", "30"])))  # h(0)..h(12) overlaps
    merged = merge(short, long)
    assert [(p.start, p.end, p.pop) for p in merged.location(A).periods] == [
        (h(0), h(3), 10), (h(3), h(6), 10), (h(6), h(9), 10), (h(12), h(24), 20), (h(24), h(36), 30)]
    # the gap h(9)..h(12) left by the dropped period is not covered, not filled
    assert pop_for(merged, (A,), h(10), h(11)) == PopResult(None, "OUT_OF_COVERAGE", ())
    assert pop_for(merged, (A,), h(8), h(13)).status == "OUT_OF_COVERAGE"
    assert pop_for(merged, (A,), h(13), h(14)) == PopResult(20, "OK", ((A, merged.location(A).periods[3]),))


def test_ac3_12_hour_periods_before_the_3_hour_coverage_are_kept():
    short = short_snapshot(location(A, series(12, 3, ["10", "20"])))  # coverage h(12)..h(18)
    long = long_snapshot(location(A, series(0, 12, ["40", "90", "30"])))
    merged = merge(short, long)
    assert [(p.start, p.hours, p.pop) for p in merged.location(A).periods] == [
        (h(0), 12, 40), (h(12), 3, 10), (h(15), 3, 20), (h(24), 12, 30)]


def test_ac3_locations_in_only_one_snapshot_keep_their_periods():
    short = short_snapshot(location(A, series(0, 3, ["10"])), location(B, series(0, 3, ["20"])))
    long = long_snapshot(location(B, series(0, 12, ["90", "30"])), location(C, series(0, 12, ["40"])))
    merged = merge(short, long)
    assert [x.geocode for x in merged.locations] == [A, B, C]
    assert [p.pop for p in merged.location(A).periods] == [10]
    assert [(p.hours, p.pop) for p in merged.location(B).periods] == [(3, 20), (12, 30)]
    assert [(p.hours, p.pop) for p in merged.location(C).periods] == [(12, 40)]


def test_ac3_a_location_without_3_hour_periods_takes_all_12_hour_periods():
    merged = merge(short_snapshot(location(A, [])), long_snapshot(location(A, series(0, 12, ["40", "50"]))))
    assert [(p.hours, p.pop) for p in merged.location(A).periods] == [(12, 40), (12, 50)]


def test_ac3_merge_refuses_snapshots_that_do_not_fit():
    short = short_snapshot(location(A, series(0, 3, ["10"])))
    long = long_snapshot(location(A, series(0, 12, ["20"])))
    for args in ((long, short), (short, short), (long, long), (merge(short, long), long), (short, merge(short, long))):
        with pytest.raises(ValueError):
            merge(*args)
    with pytest.raises(TypeError):
        merge(short, "long")
    renamed = long_snapshot(location(A, series(0, 12, ["20"]), name="另一個名稱"))
    with pytest.raises(ValueError):
        merge(short, renamed)


def test_ac3_a_merged_snapshot_with_an_overlapping_12_hour_period_cannot_be_made():
    short = short_snapshot(location(A, series(0, 3, ["10", "10"])))
    long = long_snapshot(location(A, series(0, 12, ["90"])))
    periods = short.location(A).periods + long.location(A).periods
    with pytest.raises(ValueError):
        ForecastSnapshot("county", (short.sources[0], long.sources[0]),
                         (ForecastLocation(A, "測試地點01", tuple(sorted(periods, key=lambda p: p.end))),))
    with pytest.raises(ValueError):  # short and long in the wrong order
        ForecastSnapshot("county", (long.sources[0], short.sources[0]), (ForecastLocation(A, "x", ()),))


# ================================================================ AC(4) pop_for

@pytest.fixture
def world() -> ForecastSnapshot:
    """A: h(0)..h(12) 3-hour periods 10, 40, 80, 20. B: h(0)..h(9) values 30, 69, blank.
    C: h(0)..h(3) value 70, then a gap h(3)..h(6), then h(6)..h(9) value 5."""
    return short_snapshot(location(A, series(0, 3, ["10", "40", "80", "20"])),
                          location(B, series(0, 3, ["30", "69", "-"])),
                          location(C, [period(0, 3, "70"), period(6, 3, "5")]))


def used(snapshot, *pairs):
    return tuple((code, snapshot.location(code).periods[k]) for code, k in pairs)


def test_ac4_ok_inside_one_period(world):
    assert pop_for(world, (A,), h(0.5), h(2)) == PopResult(10, "OK", used(world, (A, 0)))


def test_ac4_a_window_across_two_periods_takes_the_highest(world):
    assert pop_for(world, (A,), h(2), h(4)) == PopResult(40, "OK", used(world, (A, 0), (A, 1)))
    assert pop_for(world, (A,), h(1), h(11)) == PopResult(80, "OK", used(world, (A, 0), (A, 1), (A, 2), (A, 3)))


def test_ac4_several_locations_take_the_highest(world):
    assert pop_for(world, (B, A), h(4), h(5)) == PopResult(69, "OK", used(world, (B, 1), (A, 1)))


def test_ac4_across_the_end_of_coverage_without_a_high_value_is_out_of_coverage(world):
    assert pop_for(world, (A,), h(10), h(13)) == PopResult(None, "OUT_OF_COVERAGE", used(world, (A, 3)))
    assert pop_for(world, (A,), h(12), h(12)) == PopResult(None, "OUT_OF_COVERAGE", ())  # the end is excluded
    # a window that ends exactly at the end of coverage: the instant h(12) has no period
    assert pop_for(world, (A,), h(10), h(12)) == PopResult(None, "OUT_OF_COVERAGE", used(world, (A, 3)))
    assert pop_for(world, (A,), h(10), h(11.99)) == PopResult(20, "OK", used(world, (A, 3)))
    assert pop_for(world, (A,), h(20), h(21)) == PopResult(None, "OUT_OF_COVERAGE", ())
    assert pop_for(world, (A,), h(-2), h(1)) == PopResult(None, "OUT_OF_COVERAGE", used(world, (A, 0)))


def test_ac4_across_the_end_of_coverage_with_a_high_value_returns_it(world):
    assert pop_for(world, (A,), h(7), h(13)) == PopResult(80, "OK", used(world, (A, 2), (A, 3)))


def test_ac4_a_gap_inside_the_coverage_is_out_of_coverage(world):
    assert pop_for(world, (C,), h(4), h(5)) == PopResult(None, "OUT_OF_COVERAGE", ())
    assert pop_for(world, (C,), h(2), h(7)) == PopResult(70, "OK", used(world, (C, 0), (C, 1)))
    assert pop_for(world, (C,), h(5), h(7)) == PopResult(None, "OUT_OF_COVERAGE", used(world, (C, 1)))


def test_ac4_a_blank_value_is_forecast_unavailable(world):
    assert pop_for(world, (B,), h(6.5), h(7)) == PopResult(None, "FORECAST_UNAVAILABLE", used(world, (B, 2)))
    assert pop_for(world, (B,), h(5), h(7)) == PopResult(None, "FORECAST_UNAVAILABLE", used(world, (B, 1), (B, 2)))


def test_ac4_a_blank_value_with_a_high_value_elsewhere_returns_the_high_value(world):
    assert pop_for(world, (B, A), h(7), h(8)) == PopResult(80, "OK", used(world, (B, 2), (A, 2)))


def test_ac4_a_location_not_in_the_snapshot_is_area_unmapped(world):
    assert pop_for(world, ("99009999",), h(0), h(1)) == PopResult(None, "AREA_UNMAPPED", ())
    assert pop_for(world, (A, "99009999"), h(0), h(1)) == PopResult(None, "AREA_UNMAPPED", used(world, (A, 0)))
    assert pop_for(world, (A, "99009999"), h(6), h(7)) == PopResult(80, "OK", used(world, (A, 2)))


def test_ac4_the_order_of_reasons_is_unavailable_then_coverage_then_unmapped(world):
    assert pop_for(world, (B, "99009999"), h(8), h(10)).status == "FORECAST_UNAVAILABLE"  # all three reasons
    assert pop_for(world, (A, "99009999"), h(11), h(13)).status == "OUT_OF_COVERAGE"
    assert pop_for(world, (C, B), h(8), h(10)).status == "FORECAST_UNAVAILABLE"


def test_ac4_the_threshold_is_70(world):
    assert pop_for(world, (B, "99009999"), h(3), h(4)) == PopResult(None, "AREA_UNMAPPED", used(world, (B, 1)))
    assert pop_for(world, (C, "99009999"), h(0), h(1)) == PopResult(70, "OK", used(world, (C, 0)))
    assert FC.HIGH_POP_PCT == 70


def test_ac4_window_ends_on_period_boundaries(world):
    # the window is closed, a period is half-open [start, end)
    assert pop_for(world, (A,), h(1), h(3)) == PopResult(40, "OK", used(world, (A, 0), (A, 1)))
    assert pop_for(world, (A,), h(3), h(4)) == PopResult(40, "OK", used(world, (A, 1)))
    assert pop_for(world, (A,), h(3), h(3)) == PopResult(40, "OK", used(world, (A, 1)))
    assert pop_for(world, (A,), h(2.999), h(2.999)) == PopResult(10, "OK", used(world, (A, 0)))


def test_ac4_windows_in_other_offsets_are_compared_as_instants(world):
    utc = h(4).astimezone(timezone.utc)
    assert pop_for(world, (A,), utc, utc) == PopResult(40, "OK", used(world, (A, 1)))


@pytest.mark.parametrize("args, error", [
    (("snapshot", (A,), h(0), h(1)), TypeError),
    ((None, [A], h(0), h(1)), TypeError),
    ((None, (), h(0), h(1)), TypeError),
    ((None, (A, 1), h(0), h(1)), TypeError),
    ((None, A, h(0), h(1)), TypeError),
    ((None, (A, A), h(0), h(1)), ValueError),
    ((None, (A,), h(0).replace(tzinfo=None), h(1)), TypeError),
    ((None, (A,), h(0), "2031-03-08T07:00:00+08:00"), TypeError),
    ((None, (A,), h(2), h(1)), ValueError),
])
def test_ac4_wrong_arguments_are_refused(world, args, error):
    snapshot = world if args[0] is None else args[0]
    with pytest.raises(error):
        pop_for(snapshot, *args[1:])


def test_ac4_pop_result_checks_its_fields(world):
    period0 = world.location(A).periods[0]
    for bad in ((None, "OK", ()), (101, "OK", ()), (True, "OK", ()), (10, "OUT_OF_COVERAGE", ()),
                (None, "HIGH", ())):
        with pytest.raises(ValueError):
            PopResult(*bad)
    with pytest.raises(TypeError):
        PopResult(10, "OK", [(A, period0)])
    assert set(FC.STATUSES) == {"OK", "FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED"}


# ================================================================ AC(5) county level

def test_ac5_a_county_snapshot_can_be_read_and_queried_but_is_not_for_rule_3(tmp_path):
    short = parse_forecast(RAW3, dataset_id=SHORT, fetched_at=FETCHED)
    assert short.level == "county" and short.for_rule3 is False
    assert pop_for(short, (A, B), h(9), h(10)).pop_max == 80
    path = tmp_path / "county.json"
    write_snapshot(short, path)
    again = read_snapshot(path)
    assert again == short and again.level == "county" and again.for_rule3 is False
    assert pop_for(again, (A, B), h(9), h(10)) == pop_for(short, (A, B), h(9), h(10))


def test_ac5_the_two_county_datasets_are_county_and_township_cannot_be_claimed_from_them():
    assert {d for d, (level, _, _) in FC.DATASETS.items() if level == "county"} == {SHORT, LONG}  # SRC-8
    assert FC.LEVELS == ("county", "township")
    short = short_snapshot(location(A, series(0, 3, ["10"])))
    with pytest.raises(ValueError):
        ForecastSnapshot("township", short.sources, short.locations)
    document = json.loads(snapshot_to_json(short))
    document["level"] = "township"
    assert_failure(lambda: snapshot_from_json(encode(document)), "structure")


def test_ac5_the_module_and_the_type_say_a_county_snapshot_is_not_rule_3s_township_forecast():
    doc = FC.__doc__
    assert "county" in doc and "NOT the township forecast that rule 3" in doc
    assert "W-VAL-R3" in doc and "use only `township` snapshots" in doc
    assert "**A `county`\n    snapshot is not rule 3's township forecast**" in ForecastSnapshot.__doc__
    assert "only a township snapshot may feed rule 3" in ForecastSnapshot.for_rule3.__doc__
    assert "level 為 county 的快照是縣市層級的預報，不是規則 3 的鄉鎮預報" in FC.NOTE


# ================================================================ the snapshot file (scope item 4)

def _merged() -> ForecastSnapshot:
    short = parse_forecast(RAW3, dataset_id=SHORT, fetched_at=FETCHED)
    long = parse_forecast(RAW12, dataset_id=LONG,
                          fetched_at=FETCHED + timedelta(seconds=1))
    return merge(short, long)


def test_file_round_trip_of_one_and_of_two_sources(tmp_path):
    for k, snapshot in enumerate((short_snapshot(location(A, series(0, 3, ["10", "-"]))), _merged())):
        text = snapshot_to_json(snapshot)
        assert snapshot_from_json(text.encode("utf-8")) == snapshot
        path = tmp_path / f"s{k}.json"
        digest = write_snapshot(snapshot, path)
        assert path.read_bytes() == text.encode("utf-8") and digest == hashlib.sha256(path.read_bytes()).hexdigest()
        assert read_snapshot(path) == snapshot


def test_file_the_text_is_deterministic_and_has_the_closed_keys():
    snapshot = _merged()
    text = snapshot_to_json(snapshot)
    assert text == snapshot_to_json(_merged())
    assert text.endswith("}\n") and "\r" not in text
    document = json.loads(text)
    assert set(document) == {"format", "note", "level", "sources", "locations"}
    assert document["format"] == "moto-forecast-snapshot/1" and document["note"] == FC.NOTE
    assert document["sources"] == [
        {"dataset_id": SHORT, "element": POP3, "resolution_h": 3, "snapshot_at": "2031-03-08T05:30:12.345678+08:00",
         "sha256": hashlib.sha256(RAW3).hexdigest()},
        {"dataset_id": LONG, "element": POP12, "resolution_h": 12, "snapshot_at": "2031-03-08T05:30:13.345678+08:00",
         "sha256": hashlib.sha256(RAW12).hexdigest()}]
    first = document["locations"][0]
    assert set(first) == {"geocode", "name", "periods"} and first["geocode"] == A
    assert first["periods"][0] == {"start": "2031-03-08T06:00:00+08:00", "end": "2031-03-08T09:00:00+08:00",
                                   "hours": 3, "pop": 10, "dataset_id": SHORT}
    assert first["periods"][8] == {"start": "2031-03-09T06:00:00+08:00", "end": "2031-03-09T18:00:00+08:00",
                                   "hours": 12, "pop": None, "dataset_id": LONG}


def _edit(path, value=...):
    def edit(doc):
        target = doc
        for key in path[:-1]:
            target = target[key]
        if value is ...:
            del target[path[-1]]
        else:
            target[path[-1]] = value
    return edit


FILE_CASES = {
    "an extra top-level key": lambda d: d.update(extra=MARK),
    "no note": _edit(("note",)),
    "the note changed": _edit(("note",), FC.NOTE.replace("不是官方", "是官方")),
    "another format": _edit(("format",), "moto-forecast-snapshot/2"),
    "level unknown": _edit(("level",), MARK),
    "sources empty": _edit(("sources",), []),
    "sources not a list": _edit(("sources",), {}),
    "locations empty": _edit(("locations",), []),
    "a source key missing": _edit(("sources", 0, "sha256")),
    "a source key extra": lambda d: d["sources"][0].update(extra=1),
    "a dataset outside the table": _edit(("sources", 0, "dataset_id"), "A-B0062-001"),
    "the element changed": _edit(("sources", 0, "element"), POP12),
    "the resolution changed": _edit(("sources", 0, "resolution_h"), 12),
    "the resolution a bool": _edit(("sources", 0, "resolution_h"), True),
    "snapshot_at without offset": _edit(("sources", 0, "snapshot_at"), "2031-03-08T05:30:12"),
    "snapshot_at in UTC": _edit(("sources", 0, "snapshot_at"), "2031-03-07T21:30:12+00:00"),
    "sha256 uppercase": lambda d: d["sources"][0].update(sha256=d["sources"][0]["sha256"].upper()),
    "sha256 short": _edit(("sources", 0, "sha256"), "ab"),
    "a location key missing": _edit(("locations", 0, "name")),
    "a period key missing": _edit(("locations", 0, "periods", 0, "hours")),
    "a period key extra": lambda d: d["locations"][0]["periods"][0].update(extra=1),
    "hours wrong": _edit(("locations", 0, "periods", 0, "hours"), 12),
    "pop out of range": _edit(("locations", 0, "periods", 0, "pop"), 101),
    "pop negative": _edit(("locations", 0, "periods", 0, "pop"), -1),
    "pop a bool": _edit(("locations", 0, "periods", 0, "pop"), True),
    "pop a text": _edit(("locations", 0, "periods", 0, "pop"), "10"),
    "pop a float": _edit(("locations", 0, "periods", 0, "pop"), 10.0),
    "a period from no source": _edit(("locations", 0, "periods", 0, "dataset_id"), "F-D0047-091"),
    "a period of the wrong length": _edit(("locations", 0, "periods", 0, "end"), "2031-03-08T10:00:00+08:00"),
    "a period start with fraction": _edit(("locations", 0, "periods", 0, "start"), "2031-03-08T06:00:00.000001+08:00"),
    "periods out of order": lambda d: d["locations"][0]["periods"].reverse(),
    "a repeated geocode": lambda d: d["locations"].append(copy.deepcopy(d["locations"][0])),
    "geocode not digits": _edit(("locations", 0, "geocode"), MARK),
}


@pytest.mark.parametrize("label", sorted(FILE_CASES))
def test_file_a_snapshot_text_that_breaks_the_format_is_refused(label):
    document = json.loads(snapshot_to_json(short_snapshot(location(A, series(0, 3, ["10", "20"])))))
    FILE_CASES[label](document)
    assert_failure(lambda: snapshot_from_json(encode(document)), "structure")


def test_file_a_merged_snapshot_with_an_overlapping_period_is_refused():
    document = json.loads(snapshot_to_json(_merged()))
    periods = document["locations"][0]["periods"]
    periods.insert(8, {"start": "2031-03-08T18:00:00+08:00", "end": "2031-03-09T06:00:00+08:00", "hours": 12,
                       "pop": 30, "dataset_id": LONG})
    del periods[6:8]  # keep time order; the 12-hour period now overlaps the 3-hour span
    assert_failure(lambda: snapshot_from_json(encode(document)), "structure")


@pytest.mark.parametrize("data", [b'{"format": "a", "format": "a"}', b"\xef\xbb\xbf{}", b"[", b"\xff"])
def test_file_bytes_that_are_not_strict_json_are_refused(data):
    assert_failure(lambda: snapshot_from_json(data), "not_json")


def test_file_wrong_argument_types():
    with pytest.raises(TypeError):
        snapshot_from_json("{}")
    with pytest.raises(TypeError):
        snapshot_to_json({"level": "county"})


def test_file_write_creates_only_the_given_file_and_never_overwrites(tmp_path):
    snapshot = short_snapshot(location(A, series(0, 3, ["10"])))
    target = tmp_path / "out" / "forecast.json"
    target.parent.mkdir()
    before = sorted(str(p) for p in tmp_path.rglob("*"))
    write_snapshot(snapshot, target)
    assert sorted(str(p) for p in tmp_path.rglob("*")) == sorted(before + [str(target)])
    content = target.read_bytes()
    with pytest.raises(FileExistsError):
        write_snapshot(_merged(), target)
    assert target.read_bytes() == content
    with pytest.raises(FileNotFoundError):
        write_snapshot(snapshot, tmp_path / "missing" / "forecast.json")
    assert not (tmp_path / "missing").exists()


# ================================================================ the types

def test_types_check_their_fields():
    good = ForecastPeriod(h(0), h(3), 10, SHORT)
    assert good.hours == 3
    for args in ((h(0), h(3), 10, "X"), (h(0), h(4), 10, SHORT), (h(0), h(3), 101, SHORT),
                 (h(0), h(3), True, SHORT), (h(3), h(0), 10, SHORT)):
        with pytest.raises(ValueError):
            ForecastPeriod(*args)
    for args in ((h(0).replace(tzinfo=None), h(3), 1, SHORT), (h(0), h(3).astimezone(timezone.utc), 1, SHORT)):
        with pytest.raises(TypeError):
            ForecastPeriod(*args)
    with pytest.raises(ValueError):
        ForecastLocation(A, "x", (ForecastPeriod(h(0), h(3), 1, SHORT), ForecastPeriod(h(2), h(5), 1, SHORT)))
    with pytest.raises(TypeError):
        ForecastLocation(A, "x", [good])
    with pytest.raises(ValueError):
        ForecastSource(SHORT, FETCHED, "0" * 63)
    source = ForecastSource(SHORT, FETCHED, "0" * 64)
    with pytest.raises(TypeError):
        ForecastSnapshot("county", (source,), ())
    with pytest.raises(ValueError):
        ForecastSnapshot("county", (source,), (ForecastLocation(A, "x", ()), ForecastLocation(A, "y", ())))
    with pytest.raises(ValueError):
        ForecastSnapshot("county", (source,), (ForecastLocation(A, "x", (ForecastPeriod(h(0), h(12), 1, LONG),)),))
    for cls in (ForecastPeriod, ForecastLocation, ForecastSource, ForecastSnapshot, PopResult):
        assert dataclasses.fields(cls) and cls.__dataclass_params__.frozen


# ================================================================ AC(6) no environment, network or files

ALLOWED_IMPORTS = {"__future__", "json", "re", "dataclasses", "datetime", "pathlib",
                   "moto_copilot.contracts.freeze_manifest"}
BANNED_NAMES = {"os", "environ", "getenv", "putenv", "open", "print", "logging", "sys", "io", "socket", "http",
                "urllib", "ssl", "subprocess", "requests", "dotenv", "write_text", "write_bytes", "mkdir",
                "unlink", "remove", "rename", "urlopen", "input", "eval", "exec", "__import__", "import_module"}


def _tree():
    return ast.parse(MODULE.read_text(encoding="utf-8"))


def test_ac6_ast_the_module_imports_only_the_allowed_modules():
    found = set()
    for node in ast.walk(_tree()):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            found.add(node.module)
    assert found == ALLOWED_IMPORTS


def test_ac6_ast_no_environment_file_log_network_or_print_access():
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
    assert ".env" not in text and "CWA_API_KEY" not in text and re.search(r"environ", text) is None


class _Spy:
    """Records every environment and file access while it is active, and makes it fail."""

    def __init__(self, monkeypatch):
        self.monkeypatch, self.log = monkeypatch, []

    def _refuse(self, what):
        def refuse(*args, **kwargs):
            self.log.append(what)
            raise AssertionError(f"{what} during an SRC-4 call")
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


def test_ac6_runtime_parse_merge_query_and_text_touch_no_environment_and_no_file(monkeypatch):
    raw3, raw12 = RAW3, RAW12
    with _Spy(monkeypatch) as spy:
        short = parse_forecast(raw3, dataset_id=SHORT, fetched_at=FETCHED)
        long = parse_forecast(raw12, dataset_id=LONG, fetched_at=FETCHED)
        merged = merge(short, long)
        pop_for(merged, (A, B, "99009999"), h(20), h(30))
        text = snapshot_to_json(merged)
        snapshot_from_json(text.encode("utf-8"))
        for bad in (b"", encode({"success": "false"}), encode(reply_doc(location(A, [])) | {"records": 1})):
            with pytest.raises(ForecastError):
                parse_forecast(bad, dataset_id=SHORT, fetched_at=FETCHED)
    assert spy.log == []


def test_ac6_the_spy_detects_access(monkeypatch):
    with _Spy(monkeypatch) as spy:
        with pytest.raises(AssertionError):
            read_snapshot("anything.json")
        os.environ.get("X")
    assert spy.log == ["Path.read_bytes", "environ.get"]


def test_ac6_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("opendata.cwa.gov.tw", 443))


def test_ac6_there_is_no_endpoint_key_or_client_parameter():
    import inspect
    assert list(inspect.signature(parse_forecast).parameters) == ["response_bytes", "dataset_id", "fetched_at"]
    assert list(inspect.signature(pop_for).parameters) == ["snapshot", "geocodes", "window_start", "window_end"]
    assert list(inspect.signature(merge).parameters) == ["short", "long"]
    assert "cwa" not in MODULE.read_text(encoding="utf-8").split('"""', 2)[2].replace("CWA", "")


# ================================================================ AC(7) wording

def test_ac7_the_rain_probability_rule_is_not_called_an_official_warning():
    text = MODULE.read_text(encoding="utf-8")
    assert "不是官方警特報" in FC.NOTE and "≥70%" in FC.NOTE
    assert text.count("警特報") == text.count("不是官方警特報") >= 1
    lowered = text.lower()
    assert lowered.count("official") == lowered.count("not an official") >= 2
    assert "not a forecast for the\nmoment of arrival" in FC.__doc__
    assert "不是抵達那一刻的預報" in FC.NOTE


def test_ac7_the_test_data_is_marked_synthetic():
    for raw in (RAW3, RAW12):
        document = json.loads(raw)
        assert "SYNTHETIC" in document["_note"] and "不是氣象署的預報" in document["_note"]
        codes = [x["Geocode"] for x in document["records"]["Locations"][0]["Location"]]
        assert all(code.startswith("99") for code in codes)
        assert "Latitude" not in json.dumps(document) and "Longitude" not in json.dumps(document)


# ================================================================ SPEC-SRC v2 SRC-8 (Issue #69): the township datasets
#
# AC(4): `DATASETS` is exactly 46 ids, the 2 county ones and the 44 township ones of CL-SRC-19 (2),
# one by one as in the W-SRC-APIDOC worklog (docs/governance/records/worklog/20261128-src-apidoc.md,
# section 3.3), whose table is written out here; a synthetic reply of a new id is parsed with the
# level `township`. The ids and the county names are public (the CWA API document); the replies are
# the synthetic ones above (made-up places, geocodes 99xxxxxx, dates in 2031, values).

APIDOC_TOWNSHIP_TABLE = (  # (county, 3 days by 3 hours, 1 week): the table of section 3.3, row by row
    ("南投縣", "F-D0047-021", "F-D0047-023"),
    ("宜蘭縣", "F-D0047-001", "F-D0047-003"),
    ("桃園市", "F-D0047-005", "F-D0047-007"),
    ("新竹縣", "F-D0047-009", "F-D0047-011"),
    ("苗栗縣", "F-D0047-013", "F-D0047-015"),
    ("彰化縣", "F-D0047-017", "F-D0047-019"),
    ("雲林縣", "F-D0047-025", "F-D0047-027"),
    ("嘉義縣", "F-D0047-029", "F-D0047-031"),
    ("屏東縣", "F-D0047-033", "F-D0047-035"),
    ("臺東縣", "F-D0047-037", "F-D0047-039"),
    ("花蓮縣", "F-D0047-041", "F-D0047-043"),
    ("澎湖縣", "F-D0047-045", "F-D0047-047"),
    ("基隆市", "F-D0047-049", "F-D0047-051"),
    ("新竹市", "F-D0047-053", "F-D0047-055"),
    ("嘉義市", "F-D0047-057", "F-D0047-059"),
    ("臺北市", "F-D0047-061", "F-D0047-063"),
    ("高雄市", "F-D0047-065", "F-D0047-067"),
    ("新北市", "F-D0047-069", "F-D0047-071"),
    ("臺中市", "F-D0047-073", "F-D0047-075"),
    ("臺南市", "F-D0047-077", "F-D0047-079"),
    ("連江縣", "F-D0047-081", "F-D0047-083"),
    ("金門縣", "F-D0047-085", "F-D0047-087"),
)
TOWNSHIP_3H = tuple(three for _, three, _ in APIDOC_TOWNSHIP_TABLE)
TOWNSHIP_12H = tuple(week for _, _, week in APIDOC_TOWNSHIP_TABLE)
NANTOU_3H, NANTOU_12H = "F-D0047-021", "F-D0047-023"


def test_src8_ac4_datasets_is_exactly_the_46_ids_of_the_apidoc_table():
    expected = {SHORT: ("county", POP3, 3), LONG: ("county", POP12, 12)}
    expected.update({d: ("township", POP3, 3) for d in TOWNSHIP_3H})
    expected.update({d: ("township", POP12, 12) for d in TOWNSHIP_12H})
    assert FC.DATASETS == expected
    assert len(FC.DATASETS) == 46 and len(APIDOC_TOWNSHIP_TABLE) == 22
    assert len({county for county, _, _ in APIDOC_TOWNSHIP_TABLE}) == 22
    levels = [level for level, _, _ in FC.DATASETS.values()]
    assert levels.count("county") == 2 and levels.count("township") == 44
    assert len(set(TOWNSHIP_3H) | set(TOWNSHIP_12H)) == 44 and not set(TOWNSHIP_3H) & set(TOWNSHIP_12H)
    # the shape the module's description states: F-D0047-001 to -087, odd; 3 days at 4k+1, 1 week at 4k+3
    assert sorted(TOWNSHIP_3H) == [f"F-D0047-{n:03d}" for n in range(1, 88, 4)]
    assert sorted(TOWNSHIP_12H) == [f"F-D0047-{n:03d}" for n in range(3, 88, 4)]
    for dataset_id, (level, element, hours) in FC.DATASETS.items():
        assert (element, hours) in ((POP3, 3), (POP12, 12)), dataset_id  # an element always with its length
        assert type(dataset_id) is str and type(level) is str and type(hours) is int


@pytest.mark.parametrize("dataset_id", ["F-D0047-093", "F-D0047-002", "F-D0047-088", "F-D0047-090", "F-D0047-092",
                                        "F-D0047-000", "F-D0047-0210", "f-d0047-021", " F-D0047-021"])
def test_src8_ac4_ids_outside_the_table_are_still_unknown(dataset_id):
    assert_failure(lambda: parse_forecast(RAW3, dataset_id=dataset_id, fetched_at=FETCHED), "unknown_dataset")


@pytest.mark.parametrize("dataset_id", TOWNSHIP_3H + TOWNSHIP_12H)
def test_src8_ac4_a_synthetic_reply_of_a_new_id_is_parsed_as_township(dataset_id):
    hours = FC.DATASETS[dataset_id][2]
    raw = RAW3 if hours == 3 else RAW12
    snapshot = parse_forecast(raw, dataset_id=dataset_id, fetched_at=FETCHED)
    assert snapshot.level == "township" and snapshot.for_rule3 is True
    assert snapshot.sources == (ForecastSource(dataset_id, FETCHED, hashlib.sha256(raw).hexdigest()),)
    assert snapshot.sources[0].level == "township" and snapshot.sources[0].hours == hours
    assert snapshot.sources[0].element == (POP3 if hours == 3 else POP12)
    assert all(p.dataset_id == dataset_id and p.hours == hours for x in snapshot.locations for p in x.periods)
    # the same reply under a county id is county: the level comes from the id, never from the reply
    county = parse_forecast(raw, dataset_id=SHORT if hours == 3 else LONG, fetched_at=FETCHED)
    assert county.level == "county" and county.for_rule3 is False and county.locations == tuple(
        dataclasses.replace(x, periods=tuple(dataclasses.replace(p, dataset_id=county.sources[0].dataset_id)
                                             for p in x.periods)) for x in snapshot.locations)


def test_src8_ac4_the_nantou_pair_merges_queries_and_round_trips_as_township(tmp_path):
    short = parse_forecast(RAW3, dataset_id=NANTOU_3H, fetched_at=FETCHED)
    long = parse_forecast(RAW12, dataset_id=NANTOU_12H, fetched_at=FETCHED + timedelta(seconds=1))
    merged = merge(short, long)
    assert merged.level == "township" and merged.for_rule3 is True
    assert [s.dataset_id for s in merged.sources] == [NANTOU_3H, NANTOU_12H]
    county = merge(parse_forecast(RAW3, dataset_id=SHORT, fetched_at=FETCHED),
                   parse_forecast(RAW12, dataset_id=LONG, fetched_at=FETCHED + timedelta(seconds=1)))
    for window in ((h(9), h(10)), (h(20), h(30)), (h(0), h(70)), (h(23), h(25))):  # same values, same results
        town_result, county_result = pop_for(merged, (A, B), *window), pop_for(county, (A, B), *window)
        assert (town_result.pop_max, town_result.status) == (county_result.pop_max, county_result.status)
        assert [(g, p.start, p.end, p.pop) for g, p in town_result.periods] == [
            (g, p.start, p.end, p.pop) for g, p in county_result.periods]
        assert {p.dataset_id for _, p in town_result.periods} <= {NANTOU_3H, NANTOU_12H}
    path = tmp_path / "township.json"
    write_snapshot(merged, path)
    again = read_snapshot(path)
    assert again == merged and again.level == "township" and again.for_rule3 is True
    assert json.loads(path.read_text(encoding="utf-8"))["level"] == "township"


def test_src8_h4_a_township_and_a_county_snapshot_are_never_merged_or_mixed():
    town3 = parse_forecast(RAW3, dataset_id=NANTOU_3H, fetched_at=FETCHED)
    town12 = parse_forecast(RAW12, dataset_id=NANTOU_12H, fetched_at=FETCHED)
    county3 = parse_forecast(RAW3, dataset_id=SHORT, fetched_at=FETCHED)
    county12 = parse_forecast(RAW12, dataset_id=LONG, fetched_at=FETCHED)
    for short, long in ((town3, county12), (county3, town12)):
        with pytest.raises(ValueError):
            merge(short, long)
    with pytest.raises(ValueError):
        ForecastSnapshot("township", county3.sources, county3.locations)
    with pytest.raises(ValueError):
        ForecastSnapshot("county", town3.sources, town3.locations)
    with pytest.raises(ValueError):
        ForecastSnapshot("township", (town3.sources[0], county12.sources[0]), town3.locations)
    document = json.loads(snapshot_to_json(town3))
    document["level"] = "county"
    assert_failure(lambda: snapshot_from_json(encode(document)), "structure")


@pytest.mark.parametrize("dataset_id, raw", [
    (NANTOU_3H, RAW12),  # a 1-week reply given as the 3-day id: no 3小時降雨機率 element
    (NANTOU_12H, RAW3),  # a 3-day reply given as the 1-week id: no 12小時降雨機率 element
    (NANTOU_3H, encode(reply_doc(location(A, series(0, 12, ["10", "20"]))))),   # 12-hour periods as 3-hour
    (NANTOU_12H, encode(reply_doc(location(A, series(0, 3, ["10", "20"]), element=POP12)))),  # the reverse
    (NANTOU_3H, encode(reply_doc(location(A, series(0, 3, ["10"])), success="false"))),
])
def test_src8_h4_a_township_reply_that_does_not_fit_its_id_is_refused_whole(dataset_id, raw):
    reason = "unsuccessful" if b'"success": "false"' in raw else "structure"
    assert_failure(lambda: parse_forecast(raw, dataset_id=dataset_id, fetched_at=FETCHED), reason)


def test_src8_the_module_cites_cl_src_19_and_no_longer_says_township_ids_come_later():
    doc = FC.__doc__
    assert "CL-SRC-19 (2)" in doc and "44 **township** datasets" in doc and "`F-D0047-093`" in doc
    assert "after W-SRC-PROBE-2" not in doc and "no snapshot can have the level `township`" not in doc
    text = MODULE.read_text(encoding="utf-8")
    assert "Township ids are added by a clarification after W-SRC-PROBE-2" not in text
    assert "CL-SRC-19 (2)" in text.split('"""', 2)[2]  # the comment above the table, too
