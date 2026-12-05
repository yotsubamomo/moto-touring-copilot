"""SRC-6 (SPEC-SRC v2 section 12.3): CPC fuel-station snapshot, `moto_copilot.sources.stations`.

AC(1) to AC(4) are each named in their tests; the snapshot file is in the `test_file_*` tests.
The targeted correction of cycle 1 (CL-SRC-22 to CL-SRC-24) is in the `test_k1_*`, `test_k2_*` and
`test_k3_*` tests and in the rewritten service-area, operating-value and null-hours tests.
High-risk categories: H-4 (opening hours that are not understood give no hours data, so rule 2 is
UNKNOWN for that station; a station is never assumed open) and H-3 (the statements about the data
source and its limits).

Everything is synthetic. The station records are built in this file (`record` and the helpers
below); they only copy the 29-key layout of dataset 6065 (confirmed read-only on the public file,
DD-SRC-10), and every station code (SYN...), name (測試...), coordinate and value is made up. They
are kept in this file and not in tests/fixtures/sources/ (CL-SRC-15). No test opens a network
connection, reads `.env` or an environment variable, or writes outside `tmp_path`. These results show
what the program does with these synthetic inputs only; they are not CPC data.
"""
from __future__ import annotations

import ast
import builtins
import copy
import hashlib
import inspect
import io
import itertools
import json
import os
import re
import socket
import subprocess
import sys
import traceback
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from moto_copilot.ingest.geometry import GeoPoint
from moto_copilot import plan
from moto_copilot.plan import validate_evidence
from moto_copilot.planner.types import (
    DuskInput,
    RoadEventsInput,
    Rule3Input,
    StationInputs,
    check_tool_evidence,
)
from moto_copilot.routes import CatalogError, build_catalog
from moto_copilot.routing import AdoptedLeg, AdoptedRoute
from moto_copilot.sources import stations as ST
from moto_copilot.sources.fuel import CLOSED, OPEN, UNKNOWN, compute_fuel_plan
from moto_copilot.validator import judge_rule2
from moto_copilot.sources.stations import (
    FIELDS,
    StationsError,
    attribution,
    convert_cpc,
    hours_rule,
    load_snapshot,
    read_snapshot,
    snapshot_to_json,
    station_inputs,
    write_snapshot,
)

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src" / "moto_copilot" / "sources" / "stations.py"
TAIPEI = timezone(timedelta(hours=8))
RETRIEVED = date(2031, 3, 1)
PLAN_DATE = date(2031, 3, 5)
MARK = "MARK-SRC6-QX"  # a synthetic marker put in bad values; it must never be echoed
SYNTHETIC_NOTE = "合成的測試資料（SYNTHETIC）：只模仿 dataset 6065 的鍵的結構；站代號、站名、座標與所有的值都是虛構的，不是中油的資料。"


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """§5.0 and AC(4): no network. Connecting and name resolution raise in every test of this file."""
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in an SRC-6 test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


# ================================================================ synthetic station records

def at(day: date, hh: int, mm: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hh, mm, tzinfo=TAIPEI)


def record(ref: str, name: str, *, operating="1", freeway=0, lat=23.0, lon=120.5, hours="06:00-22:00",
           **extra) -> dict:
    """One record with all 29 keys of the dataset's layout, in the file's order. The fields that are
    not read get made-up values of the observed types."""
    values = {
        "站代號": ref, "類別": "測試類別", "站名": name, "縣市": "測試縣", "鄉鎮區": "測試鄉", "地址": "測試地址",
        "電話": "00-0000000", "服務中心": "測試服務中心", "營業中": operating, "國道高速公路": freeway,
        "無鉛92": 1, "無鉛95": 1, "無鉛98": 0, "酒精汽油": 0, "煤油": 0, "超柴": 1, "會員卡": 1, "刷卡自助": 0,
        "自助柴油站": 0, "電子發票": 1, "悠遊卡": 1, "一卡通": 0, "HappyCash": 0, "經度": lon, "緯度": lat,
        "營業時間": hours, "洗車類別": "", "etag申裝儲值時間": "", "保養間時間": "",
    }
    values.update(extra)
    return values


def encode(rows) -> bytes:
    return json.dumps(rows, ensure_ascii=False).encode("utf-8")


def convert(rows_or_bytes, retrieved: date = RETRIEVED) -> dict:
    data = rows_or_bytes if type(rows_or_bytes) is bytes else encode(rows_or_bytes)
    return convert_cpc(data, retrieved=retrieved)


def rows_with(*records) -> list[dict]:
    """The given records and, unless they already hold both kinds, one of the missing kind, so the
    `營業中` check passes."""
    values = {r.get("營業中") for r in records if type(r) is dict and type(r.get("營業中")) is str}
    out = list(records)
    if not values & set(ST.NOT_OPERATING_VALUES):
        out.append(record("SYN9000", "測試休息站", operating="0"))
    if not values & set(ST.OPERATING_VALUES):
        out.append(record("SYN9001", "測試營業站", operating="1"))
    return out


def one(**kwargs) -> dict:
    """The snapshot station of a single synthetic record `SYN0001` (with the helper station)."""
    snap = convert(rows_with(record("SYN0001", "測試站甲", **kwargs)))
    return next(s for s in snap["stations"] if s["station_ref"] == "SYN0001")


# Stations along the synthetic route below (latitude 23.0, longitude 120.50 to 120.56).
SYNTHETIC_ROWS = [
    record("SYN0003", "測試站丙", lon=120.53, hours="24小時"),
    record("SYN0001", "測試站甲", lon=120.51, hours="06:00-22:00"),
    record("SYN0002", "測試站乙", lon=120.52, hours="0700~2100"),
    record("SYN0004", "測試站丁", lon=120.54, hours="22:00-06:00"),
    record("SYN0005", "測試站戊", lon=120.55, hours="營業時間另洽"),
    record("SYN0006", "測試站己", lon=120.545, operating="0", hours="06:00-22:00"),
    record("SYN0007", "測試服務區站", lon=120.525, freeway=1, hours="全天"),
    record("SYN0008", "測試站庚", lat=23.2, lon=120.52, hours="10:00-20:00"),
    record("SYN0009", "測試站辛", lat=0, lon=0, hours="06:00-22:00"),
    record("SYN0010", "測試站壬", lat=23, lon=121, hours="1000-2000"),
]


def synthetic_file() -> bytes:
    return (json.dumps(SYNTHETIC_ROWS, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


RAW = synthetic_file()
SNAP = convert(RAW)
BY_REF = {s["station_ref"]: s for s in SNAP["stations"]}


def assert_failure(call, reason: str) -> StationsError:
    """The call raises StationsError with `reason`, fixed text, no chained exception, and no marker
    of the input in any of its text."""
    with pytest.raises(StationsError) as caught:
        call()
    error = caught.value
    assert type(error) is StationsError
    assert error.reason == reason
    assert str(error) == f"stations: {ST._FAILURE_MESSAGES[reason]}"
    assert error.__cause__ is None and error.__context__ is None
    text = "".join(traceback.format_exception(error)) + repr(error)
    assert MARK not in text
    return error


def assert_clean_error(call, kind: type) -> None:
    with pytest.raises(kind) as caught:
        call()
    assert type(caught.value) is kind
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert MARK not in str(caught.value)


# ================================================================ AC(1): the synthetic file

def test_ac1_the_synthetic_file_is_converted():
    assert SNAP["format"] == ST.SNAPSHOT_FORMAT
    assert SNAP["record_count"] == len(SYNTHETIC_ROWS) == 10
    assert SNAP["excluded_out_of_bounds"] == 1  # SYN0009 at (0, 0)
    assert [s["station_ref"] for s in SNAP["stations"]] == [f"SYN{n:04d}" for n in (1, 2, 3, 4, 5, 6, 7, 8, 10)]
    assert BY_REF["SYN0001"] == {"station_ref": "SYN0001", "name": "測試站甲", "lat": 23.0, "lon": 120.51,
                                 "on_freeway": False,
                                 "hours_rule": {"kind": "daily", "open": "06:00", "close": "22:00"}}
    assert BY_REF["SYN0002"]["hours_rule"] == {"kind": "daily", "open": "07:00", "close": "21:00"}
    assert BY_REF["SYN0003"]["hours_rule"] == {"kind": "all_day"}
    assert BY_REF["SYN0004"]["hours_rule"] == {"kind": "daily", "open": "22:00", "close": "06:00"}
    assert BY_REF["SYN0005"]["hours_rule"] is None
    assert BY_REF["SYN0006"]["hours_rule"] == {"kind": "not_operating"}
    assert BY_REF["SYN0007"]["on_freeway"] is True and BY_REF["SYN0007"]["hours_rule"] == {"kind": "all_day"}
    assert type(BY_REF["SYN0010"]["lat"]) is float and BY_REF["SYN0010"]["lat"] == 23.0
    assert type(BY_REF["SYN0010"]["lon"]) is float and BY_REF["SYN0010"]["lon"] == 121.0
    assert SNAP["source"]["raw_sha256"] == hashlib.sha256(RAW).hexdigest()
    assert SNAP["source"]["retrieved"] == "2031-03-01"


def test_ac1_only_the_fp1_keys_and_the_rule_are_kept():
    for station in SNAP["stations"]:
        assert set(station) == {"station_ref", "name", "lat", "lon", "on_freeway", "hours_rule"}
    text = snapshot_to_json(SNAP)
    for unread in ("測試地址", "00-0000000", "測試服務中心", "測試類別", "測試鄉"):
        assert unread not in text


def test_ac1_the_fields_are_the_29_of_the_layout():
    assert len(FIELDS) == 29 and len(set(FIELDS)) == 29
    assert list(record("SYN0001", "測試站甲")) == list(FIELDS)


# ================================================================ AC(1): the key set

@pytest.mark.parametrize("field", FIELDS)
def test_ac1_one_record_without_one_key_refuses_the_whole_file(field):
    bad = record("SYN0002", "測試站乙")
    del bad[field]
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


@pytest.mark.parametrize("change", ["extra key", "renamed key", "a key of another case", "a key with a space"])
def test_ac1_one_record_with_another_key_set_refuses_the_whole_file(change):
    bad = record("SYN0002", "測試站乙")
    if change == "extra key":
        bad[MARK] = 1
    elif change == "renamed key":
        bad["營業時段"] = bad.pop("營業時間")
    elif change == "a key of another case":
        bad["happycash"] = bad.pop("HappyCash")
    else:
        bad["站名 "] = bad.pop("站名")
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


@pytest.mark.parametrize("top", [{}, {"stations": []}, "text", 1, None, True, 1.5])
def test_ac1_a_top_level_that_is_not_an_array_is_structure(top):
    assert_failure(lambda: convert_cpc(json.dumps(top).encode("utf-8"), retrieved=RETRIEVED), "structure")


@pytest.mark.parametrize("item", [[], "SYN", 1, None, [record("SYN0002", "測試站乙")]])
def test_ac1_an_item_that_is_not_an_object_is_structure(item):
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲")) + [item]), "structure")


@pytest.mark.parametrize("data", [
    b"\xef\xbb\xbf" + encode(rows_with(record("SYN0001", "測試站甲"))),
    '[{"站代號": "SYN0001", "站代號": "SYN0002"}]'.encode("utf-8"),
    b'[{"a": NaN}]', b'[{"a": 1e999}]', b"[\xff]", "[測試]".encode("big5", errors="replace"),
    "[]".encode("utf-16"), b"", b"[", b"text",
], ids=["BOM", "duplicate key", "NaN", "1e999", "not UTF-8", "Big5", "UTF-16", "empty", "incomplete", "text"])
def test_ac1_bytes_that_are_not_strict_utf8_json_are_not_json(data):
    assert_failure(lambda: convert_cpc(data, retrieved=RETRIEVED), "not_json")


# ================================================================ AC(1): the read fields

TEXT_BAD = ["", " SYN0002", "SYN0002 ", "SYN\n0002", "SYN\t0002", "\u0085", 2, None, True, [], {}, 2.0]


@pytest.mark.parametrize("value", TEXT_BAD, ids=repr)
def test_ac1_a_station_code_that_is_not_a_text_is_structure(value):
    bad = record("SYN0002", "測試站乙", 站代號=value)
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


@pytest.mark.parametrize("value", TEXT_BAD, ids=repr)
def test_ac1_a_station_name_that_is_not_a_text_is_structure(value):
    bad = record("SYN0002", "測試站乙", 站名=value)
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


def test_ac1_a_station_code_twice_is_structure_even_when_one_is_left_out():
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), record("SYN0001", "測試站乙"))),
                   "structure")
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"),
                                             record("SYN0001", "測試站乙", lat=0, lon=0))), "structure")


@pytest.mark.parametrize("value", [True, False, 2, -1, "1", "0", 1.0, 0.0, None, []], ids=repr)
def test_ac1_a_freeway_field_that_is_not_the_int_0_or_1_is_structure(value):
    bad = record("SYN0002", "測試站乙", freeway=value)
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


@pytest.mark.parametrize("field", ["緯度", "經度"])
@pytest.mark.parametrize("value", ["23.0", None, True, False, [23.0], {}], ids=repr)
def test_ac1_a_coordinate_that_is_not_a_number_is_structure(field, value):
    bad = record("SYN0002", "測試站乙", **{field: value})
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


@pytest.mark.parametrize("value", [1, 0, None, True, [], {}], ids=repr)
def test_ac1_an_operating_value_that_is_not_a_text_is_structure(value):
    bad = record("SYN0002", "測試站乙", operating=value)
    assert_failure(lambda: convert(rows_with(record("SYN0001", "測試站甲"), bad)), "structure")


def test_ac1_the_fields_that_are_not_read_are_not_checked():
    odd = record("SYN0002", "測試站乙", 地址=None, 電話=[MARK], 無鉛92="x", 洗車類別={"a": 1}, 鄉鎮區="")
    snap = convert(rows_with(record("SYN0001", "測試站甲"), odd))
    assert [s["station_ref"] for s in snap["stations"]][:2] == ["SYN0001", "SYN0002"]
    assert MARK not in snapshot_to_json(snap)


# ================================================================ AC(1): the service-area check (CL-SRC-24)

def test_ac1_an_unflagged_service_area_station_is_left_out_and_counted():
    snap = convert(rows_with(record("SYN0001", "測試站甲"), record("SYN0002", "測試服務區站", freeway=0)))
    assert "SYN0002" not in {s["station_ref"] for s in snap["stations"]}
    assert snap["excluded_service_area_unflagged"] == 1 and snap["excluded_out_of_bounds"] == 0
    assert snap["record_count"] == len(snap["stations"]) + 1
    assert one(freeway=1)["on_freeway"] is True


@pytest.mark.parametrize("name", ["服務區", "測試服務區", "國道測試服務區站", "測試服務區（北上）"])
def test_ac1_every_name_that_contains_the_word_is_checked(name):
    snap = convert(rows_with(record("SYN0001", "測試站甲"), record("SYN0002", name, freeway=0)))
    assert [s["station_ref"] for s in snap["stations"]] == ["SYN0001", "SYN9000"]
    assert snap["excluded_service_area_unflagged"] == 1
    snap = convert(rows_with(record("SYN0001", name, freeway=1)))
    assert snap["stations"][0]["on_freeway"] is True and snap["excluded_service_area_unflagged"] == 0


def test_ac1_an_unflagged_service_area_out_of_the_bounds_is_counted_once_as_a_service_area():
    snap = convert(rows_with(record("SYN0001", "測試站甲"), record("SYN0002", "測試服務區", freeway=0, lat=0, lon=0)))
    assert snap["excluded_service_area_unflagged"] == 1 and snap["excluded_out_of_bounds"] == 0
    assert snap["record_count"] == len(snap["stations"]) + 1


@pytest.mark.parametrize("name", ["測試服務站", "測試區站", "測試服務 區", "測試服務中心站"])
def test_ac1_a_name_without_the_word_is_not_checked(name):
    snap = convert(rows_with(record("SYN0001", name, freeway=0), record("SYN0002", "測試站乙", freeway=1)))
    assert [s["on_freeway"] for s in snap["stations"][:2]] == [False, True]


# ================================================================ AC(1): the coordinates

@pytest.mark.parametrize("lat, lon", [(21.8, 118.0), (26.5, 122.2), (21.8, 122.2), (26.5, 118.0), (23, 121),
                                      (23.97, 120.97)])
def test_ac1_coordinates_inside_the_bounds_are_kept_bounds_included(lat, lon):
    station = one(lat=lat, lon=lon)
    assert (station["lat"], station["lon"]) == (float(lat), float(lon))
    assert type(station["lat"]) is float and type(station["lon"]) is float


@pytest.mark.parametrize("lat, lon", [(21.79999, 120.0), (26.50001, 120.0), (23.0, 117.99999), (23.0, 122.20001),
                                      (0, 0), (0.0, 120.5), (23.0, 0), (-23.0, 120.5), (23.0, -120.5),
                                      (120.5, 23.0), (10 ** 400, 120.5), (23.0, -10 ** 400), (1e308, 1e308)])
def test_ac1_coordinates_outside_the_bounds_are_left_out_and_counted(lat, lon):
    snap = convert(rows_with(record("SYN0001", "測試站甲"), record("SYN0002", "測試站乙", lat=lat, lon=lon)))
    assert "SYN0002" not in {s["station_ref"] for s in snap["stations"]}
    assert snap["excluded_out_of_bounds"] == 1
    assert snap["record_count"] == len(snap["stations"]) + 1


def test_ac1_the_counts_add_up():
    rows = rows_with(*(record(f"SYN{n:04d}", "測試站", lat=0 if n % 3 == 0 else 23.0) for n in range(1, 13)))
    snap = convert(rows)
    assert snap["record_count"] == len(rows) == 13
    assert snap["excluded_out_of_bounds"] == 4
    assert len(snap["stations"]) == 9


# ================================================================ AC(1): the operating values

@pytest.mark.parametrize("operating, not_operating",
                         list(itertools.product(ST.OPERATING_VALUES, ST.NOT_OPERATING_VALUES)))
def test_ac1_one_operating_and_one_not_operating_value_are_accepted(operating, not_operating):
    snap = convert([record("SYN0001", "測試站甲", operating=operating, hours="24小時"),
                    record("SYN0002", "測試站乙", operating=not_operating, hours="24小時"),
                    record("SYN0003", "測試站丙", operating=operating, hours="06:00-22:00")])
    rules = [s["hours_rule"] for s in snap["stations"]]
    assert rules == [{"kind": "all_day"}, {"kind": "not_operating"},
                     {"kind": "daily", "open": "06:00", "close": "22:00"}]


def test_ac1_the_closed_lists_are_the_ones_of_the_ticket():
    assert ST.OPERATING_VALUES == ("營業中", "是", "Y", "1")
    assert ST.NOT_OPERATING_VALUES == ("暫停營業", "休息中", "否", "N", "0")


@pytest.mark.parametrize("values", [
    ("0",), ("0", "N"), ("3",), ("3", "0"), ("3", "N", "暫停營業"),
    ("1", "營業"), ("y", "n"), ("1", " 0"), ("1 ", "0"), ("1", "０"), ("１", "0"), ("1", "3 "), ("1", "３"),
    ("1", "2"), ("1", "4"), ("1", "未知"), ("是", "不是"), ("1", MARK), ("Yes", "No"), ("true", "false"),
], ids=repr)
def test_ac1_other_operating_values_refuse_the_whole_file(values):
    rows = [record(f"SYN{n:04d}", "測試站", operating=v) for n, v in enumerate(values, start=1)]
    assert_failure(lambda: convert(rows), "operating_values")


def test_ac1_an_empty_array_has_no_operating_values_and_is_refused():
    assert_failure(lambda: convert([]), "operating_values")


def test_ac1_a_not_operating_station_is_closed_whatever_its_hours_say():
    for hours in ("24小時", "06:00-22:00", "22:00-06:00", "", MARK, None):
        station = one(operating="0", hours=hours)
        assert station["hours_rule"] == {"kind": "not_operating"}
        snap = convert(rows_with(record("SYN0001", "測試站甲", operating="0", hours=hours)))
        assert station_inputs(snap, PLAN_DATE, evidence=True).hours["SYN0001"] == ()


# ================================================================ AC(1): the opening hours (H-4)

@pytest.mark.parametrize("text", ["24小時", "24H", "全天"])
def test_ac1_the_all_day_forms(text):
    assert hours_rule(text) == {"kind": "all_day"}


@pytest.mark.parametrize("separator", ["-", "~", "～", "－"])
@pytest.mark.parametrize("text, opens, closes", [
    ("06:00{}22:00", "06:00", "22:00"), ("0600{}2200", "06:00", "22:00"),
    ("00:00{}23:59", "00:00", "23:59"), ("0000{}2359", "00:00", "23:59"),
    ("07:30{}21:45", "07:30", "21:45"), ("23:59{}00:00", "23:59", "00:00"),
    ("22:00{}06:00", "22:00", "06:00"), ("2200{}0600", "22:00", "06:00"),
    ("00:00{}00:01", "00:00", "00:01"), ("12:00{}11:59", "12:00", "11:59"),
])
def test_ac1_one_interval_a_day_in_either_form_and_with_every_separator(separator, text, opens, closes):
    assert hours_rule(text.format(separator)) == {"kind": "daily", "open": opens, "close": closes}


NULL_HOURS = [
    "24:00-06:00", "24:00-24:00", "06:00-22:60", "06:60-22:00",
    "25:00-06:00", "99:99-00:00", "06:00-06:00", "0600-0600", "00:00-00:00",
    "06:00-2200", "0600-22:00", "6:00-22:00", "06:00-9:00", "06:0-22:00", "060-2200", "06000-2200",
    " 06:00-22:00", "06:00-22:00 ", "06:00 -22:00", "06:00- 22:00", "06:00 - 22:00", "06:00\t-22:00",
    "06:00-22:00\n", "06:00　22:00", "06:00—22:00", "06:00–22:00", "06:00至22:00", "06:00 to 22:00",
    "06:00--22:00", "06:00-~22:00", "06:00:00-22:00:00", "06.00-22.00", "06：00-22：00", "０６:００-２２:００",
    "06:00-22:00,23:00-23:30", "06:00-12:00、13:00-22:00", "06:00-22:00；週日休", "週一至週五 06:00-22:00",
    "06:00-22:00(週一公休)", "24h", "24小時營業", "全天候", "全日", "24 小時", "２４小時", "24H ", " 全天",
    "營業中", "休息", "-", "", "     -     ", "--:-----:--", MARK, "06:00-22:00" + MARK,
    None, 600, 6.0, True, [], ["06:00-22:00"], {"open": "06:00"},
]


@pytest.mark.parametrize("text", NULL_HOURS, ids=repr)
def test_h4_every_other_hours_value_has_no_hours_data(text):
    assert hours_rule(text) is None
    station = one(hours=text)
    assert station["hours_rule"] is None
    snap = convert(rows_with(record("SYN0001", "測試站甲", hours=text)))
    assert station_inputs(snap, PLAN_DATE, evidence=True).hours["SYN0001"] is None


def test_h4_the_closed_forms_are_the_ones_of_the_ticket():
    assert ST.ALL_DAY_FORMS == ("24小時", "24H", "全天")
    assert ST.SEPARATORS == ("-", "~", "～", "－")


# ================================================================ K-1 (CL-SRC-22): 24:00 as the close

@pytest.mark.parametrize("separator", ["-", "~", "～", "－"])
@pytest.mark.parametrize("text", ["00:00{}24:00", "0000{}2400"])
def test_k1_00_00_to_24_00_is_all_day(separator, text):
    assert hours_rule(text.format(separator)) == {"kind": "all_day"}


@pytest.mark.parametrize("separator", ["-", "~", "～", "－"])
@pytest.mark.parametrize("text, opens", [("06:00{}24:00", "06:00"), ("0600{}2400", "06:00"),
                                         ("23:59{}24:00", "23:59"), ("00:01{}24:00", "00:01"),
                                         ("1230{}2400", "12:30")])
def test_k1_a_close_of_24_00_is_one_interval_to_the_end_of_that_day(separator, text, opens):
    assert hours_rule(text.format(separator)) == {"kind": "daily", "open": opens, "close": "00:00"}
    assert hours_rule(text.format(separator)) == hours_rule(f"{opens}{separator}00:00")


def test_k1_the_fu6_intervals_of_the_24_00_forms():
    snap = convert(rows_with(record("SYN0001", "測試站甲", hours="06:00-24:00"),
                             record("SYN0002", "測試站乙", hours="00:00-24:00"),
                             record("SYN0003", "測試站丙", hours="0000-2400")))
    hours = station_inputs(snap, PLAN_DATE, evidence=True).hours
    nxt = PLAN_DATE + timedelta(days=1)
    assert hours["SYN0001"] == ((at(PLAN_DATE, 6), at(nxt, 0)),)
    assert hours["SYN0002"] == hours["SYN0003"] == ((at(PLAN_DATE, 0), at(nxt, 0)),)


K1_NULL = {
    "24:00 as the open": "24:00-06:00", "24:00 as the open, HHMM": "2400-0600",
    "24:00 as the open, close 22:00": "24:00-22:00", "24:00-24:00": "24:00-24:00", "2400-2400": "2400-2400",
    "24:00-00:00": "24:00-00:00", "24:01 as the close": "06:00-24:01", "24:30 as the close": "06:00-24:30",
    "24:59 as the close": "06:00-24:59", "2401 as the close": "0600-2401", "25:00 as the close": "06:00-25:00",
    "mixed HH:MM and HHMM": "06:00-2400", "mixed HHMM and HH:MM": "0600-24:00", "mixed all day 1": "00:00-2400",
    "mixed all day 2": "0000-24:00", "blank": "", "spaces and a dash": "     -     ",
    "leading space": " 00:00-24:00", "trailing space": "00:00-24:00 ", "spaces around the dash": "00:00 - 24:00",
    "seconds": "00:00-24:00:00", "hour only": "00:00-24", "one-digit hour": "0:00-24:00",
    "em dash": "00:00—24:00", "full-width colon": "00:00-24：00", "two intervals": "06:00-12:00,13:00-24:00",
}


@pytest.mark.parametrize("text", list(K1_NULL.values()), ids=list(K1_NULL))
def test_k1_every_other_24_form_is_still_null(text):
    assert hours_rule(text) is None
    snap = convert(rows_with(record("SYN0001", "測試站甲", hours=text)))
    assert snap["stations"][0]["hours_rule"] is None
    assert station_inputs(snap, PLAN_DATE, evidence=True).hours["SYN0001"] is None


def test_k1_a_station_open_until_24_00_is_open_late_and_closed_early():
    inputs = station_inputs(convert(rows_with(record("SYN0001", "測試站甲", lon=120.52, hours="06:00-24:00"))),
                            PLAN_DATE, evidence=True)
    assert fuel_plan(inputs, at(PLAN_DATE, 23, 30))[0]["SYN0001"] == OPEN
    assert fuel_plan(inputs, at(PLAN_DATE, 5))[0]["SYN0001"] == CLOSED


# ================================================================ K-2 (CL-SRC-23): the operating value 3

def test_k2_the_unknown_operating_values_are_the_ones_of_the_clarification():
    assert ST.UNKNOWN_OPERATING_VALUES == ("3",)


@pytest.mark.parametrize("hours", ["24小時", "全天", "06:00-22:00", "00:00-24:00", "22:00-06:00", "", MARK, None])
def test_k2_a_station_with_3_is_listed_without_hours_data_whatever_its_hours_say(hours):
    snap = convert([record("SYN0001", "測試站甲", operating="1"),
                    record("SYN0002", "測試站乙", operating="3", hours=hours)])
    station = next(s for s in snap["stations"] if s["station_ref"] == "SYN0002")
    assert station["hours_rule"] is None and station["on_freeway"] is False
    inputs = station_inputs(snap, PLAN_DATE, evidence=True)
    assert inputs.hours["SYN0002"] is None
    assert "SYN0002" in {s["station_ref"] for s in inputs.stations}
    assert MARK not in snapshot_to_json(snap)


@pytest.mark.parametrize("values", [
    ("1",), ("營業中",), ("Y", "Y"), ("1", "營業中"), ("1", "0", "N"), ("1", "Y", "0"), ("1", "3"), ("1", "0", "3"),
    ("Y", "3", "休息中"), ("是", "否", "3", "暫停營業"),
], ids=repr)
def test_k2_the_closed_values_with_at_least_one_operating_value_are_accepted(values):
    rows = [record(f"SYN{n:04d}", "測試站", operating=v, hours="24小時") for n, v in enumerate(values, start=1)]
    snap = convert(rows)
    expected = [{"kind": "all_day"} if v in ST.OPERATING_VALUES else
                {"kind": "not_operating"} if v in ST.NOT_OPERATING_VALUES else None for v in values]
    assert [s["hours_rule"] for s in snap["stations"]] == expected


def _rule2(operating: str) -> dict:
    """Rule 2 for a route whose only planned station is one synthetic station with `營業中` `operating`
    and the hours 24小時 (the other station of the file is far off the route)."""
    snap = convert([record("SYN0001", "測試站甲", operating=operating, lon=120.52, hours="24小時"),
                    record("SYN0002", "測試站乙", operating="1", lat=23.2)])
    inputs = station_inputs(snap, PLAN_DATE, evidence=True)
    statuses, result, refs = fuel_plan(inputs, at(PLAN_DATE, 9))
    assert statuses == {"SYN0001": UNKNOWN if operating == "3" else OPEN}
    catalog = catalog_of(inputs)
    labels = {c["checkpoint_id"]: plan.checkpoint_label(c["name"], c["kind"], c["checkpoint_id"])
              for c in catalog.checkpoints}
    rr = judge_rule2(result, eta_unknown_detail=None, checkpoint_labels=labels,
                     evidence_ids=["EV-ETA", "EV-PROFILE", "EV-STATION"])
    assert plan.validate_rule_result(rr) == []
    return rr


def test_k2_rule_2_is_unknown_for_a_station_with_3_and_never_pass():
    rr = _rule2("3")
    assert (rr["rule_id"], rr["result"], rr["reason_code"], rr["reason_class"]) == \
        (2, "UNKNOWN", "R2_STATION_HOURS_UNKNOWN", "NO_SOURCE")
    control = _rule2("1")  # the same station operating: the computation itself would give PASS
    assert (control["result"], control["reason_code"]) == ("PASS", "R2_FUEL_OK")


# ================================================================ K-3 (CL-SRC-24): the count of unflagged service areas

def test_k3_the_count_holds_no_name_or_code():
    snap = convert(rows_with(record("SYN0001", "測試站甲"),
                             record("SYN" + MARK, "測試服務區" + MARK, freeway=0),
                             record("SYN0003", "測試服務區乙", freeway=0)))
    assert snap["excluded_service_area_unflagged"] == 2
    assert type(snap["excluded_service_area_unflagged"]) is int
    text = snapshot_to_json(snap)
    assert MARK not in text and "測試服務區乙" not in text and "SYN0003" not in text
    assert all(not s["on_freeway"] for s in snap["stations"])


def test_k3_flagged_unflagged_and_other_stations_together():
    rows = rows_with(record("SYN0001", "測試服務區甲", freeway=1), record("SYN0002", "測試服務區乙", freeway=0),
                     record("SYN0003", "測試站丙", freeway=1), record("SYN0004", "測試站丁", freeway=0),
                     record("SYN0005", "測試服務區戊", freeway=0, lat=0, lon=0), record("SYN0006", "測試站己", lat=0))
    snap = convert(rows)
    assert [(s["station_ref"], s["on_freeway"]) for s in snap["stations"]] == [
        ("SYN0001", True), ("SYN0003", True), ("SYN0004", False), ("SYN9000", False)]
    assert (snap["excluded_service_area_unflagged"], snap["excluded_out_of_bounds"]) == (2, 1)
    assert snap["record_count"] == len(rows) == 4 + 2 + 1
    assert load_snapshot(snapshot_to_json(snap).encode("utf-8")) == snap


def test_k_the_note_and_the_module_state_the_corrected_rules():
    assert "營業中為 3（狀態不明）的站營業時間記為 null" in ST.NOTE
    assert "名稱含「服務區」而國道高速公路的欄位是 0 的站不列入，只計數" in ST.NOTE
    doc = " ".join(ST.__doc__.split())
    assert "the meaning of the `營業中` value `3` is not verified" in doc
    assert "it is never marked `on_freeway`" in doc


def test_k3_the_count_is_part_of_the_version_and_the_synthetic_file_has_none():
    assert SNAP["excluded_service_area_unflagged"] == 0
    rows = copy.deepcopy(SYNTHETIC_ROWS) + [record("SYN0011", "測試服務區", freeway=0)]
    other = convert((json.dumps(rows, ensure_ascii=False, indent=2) + "\n").encode())
    assert other["stations"] == SNAP["stations"]
    assert other["excluded_service_area_unflagged"] == 1
    assert other["station_snapshot_version"] != SNAP["station_snapshot_version"]
    assert other["station_snapshot_version"] == _recomputed(other)


# ================================================================ AC(1): the FU-6 hours of a date

def test_ac1_the_hours_of_the_plan_date():
    hours = station_inputs(SNAP, PLAN_DATE, evidence=True).hours
    nxt = PLAN_DATE + timedelta(days=1)
    assert hours["SYN0001"] == ((at(PLAN_DATE, 6), at(PLAN_DATE, 22)),)
    assert hours["SYN0002"] == ((at(PLAN_DATE, 7), at(PLAN_DATE, 21)),)
    assert hours["SYN0003"] == ((at(PLAN_DATE, 0), at(nxt, 0)),)
    assert hours["SYN0004"] == ((at(PLAN_DATE, 0), at(PLAN_DATE, 6)), (at(PLAN_DATE, 22), at(nxt, 0)))
    assert hours["SYN0005"] is None
    assert hours["SYN0006"] == ()
    assert hours["SYN0007"] == ((at(PLAN_DATE, 0), at(nxt, 0)),)
    assert hours["SYN0008"] == ((at(PLAN_DATE, 10), at(PLAN_DATE, 20)),)
    assert hours["SYN0010"] == ((at(PLAN_DATE, 10), at(PLAN_DATE, 20)),)
    assert set(hours) == set(BY_REF)


@pytest.mark.parametrize("text, expected", [
    ("22:00-06:00", [(0, 0, 6, 0, False), (22, 0, 0, 0, True)]),
    ("23:59-00:01", [(0, 0, 0, 1, False), (23, 59, 0, 0, True)]),
    ("12:00-11:59", [(0, 0, 11, 59, False), (12, 0, 0, 0, True)]),
    ("23:59-00:00", [(23, 59, 0, 0, True)]),
    ("22:00-00:00", [(22, 0, 0, 0, True)]),
    ("00:00-23:59", [(0, 0, 23, 59, False)]),
])
def test_ac1_an_interval_across_midnight_is_split_into_two(text, expected):
    snap = convert(rows_with(record("SYN0001", "測試站甲", hours=text)))
    got = station_inputs(snap, PLAN_DATE, evidence=True).hours["SYN0001"]
    nxt = PLAN_DATE + timedelta(days=1)
    want = tuple((at(PLAN_DATE, a, b), at(nxt if next_day else PLAN_DATE, c, d))
                 for a, b, c, d, next_day in expected)
    assert got == want
    for opens, closes in got:
        assert opens < closes and opens.utcoffset() == timedelta(hours=8)


@pytest.mark.parametrize("day", [date(2031, 2, 28), date(2032, 2, 29), date(2031, 12, 31), date(2030, 1, 1)])
def test_ac1_the_hours_follow_the_plan_date_across_month_and_year_ends(day):
    hours = station_inputs(SNAP, day, evidence=True).hours
    nxt = day + timedelta(days=1)
    assert hours["SYN0003"] == ((at(day, 0), at(nxt, 0)),)
    assert hours["SYN0004"] == ((at(day, 0), at(day, 6)), (at(day, 22), at(nxt, 0)))


# ================================================================ AC(1): the version string

def _recomputed(snapshot: dict) -> str:
    content = {k: v for k, v in snapshot.items() if k != "station_snapshot_version"}
    canonical = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "cpc-6065-" + snapshot["source"]["retrieved"].replace("-", "") + "-" + \
        hashlib.sha256(canonical).hexdigest()[:10]


def test_ac1_the_version_string():
    version = SNAP["station_snapshot_version"]
    assert re.fullmatch(r"cpc-6065-20310301-[0-9a-f]{10}", version)
    assert version == _recomputed(SNAP)


@pytest.mark.parametrize("change", [
    "a name", "an hours value", "a coordinate", "a freeway flag", "one more station", "one station less",
    "one more out-of-bounds record", "the retrieval date", "the raw bytes only", "an operating value",
])
def test_ac1_a_different_content_gives_a_different_version(change):
    rows = copy.deepcopy(SYNTHETIC_ROWS)
    retrieved, data = RETRIEVED, None
    if change == "a name":
        rows[1]["站名"] = "測試站甲二"
    elif change == "an hours value":
        rows[1]["營業時間"] = "06:00-22:01"
    elif change == "a coordinate":
        rows[1]["經度"] = 120.5100001
    elif change == "a freeway flag":
        rows[1]["國道高速公路"] = 1
    elif change == "one more station":
        rows.append(record("SYN0011", "測試站癸"))
    elif change == "one station less":
        rows.pop(1)
    elif change == "one more out-of-bounds record":
        rows.append(record("SYN0011", "測試站癸", lat=0, lon=0))
    elif change == "the retrieval date":
        retrieved = date(2031, 3, 2)
    elif change == "the raw bytes only":
        data = encode(rows)  # same records, other bytes (no indent): the raw SHA-256 differs
    else:
        rows[1]["營業中"] = "0"
    other = convert(data if data is not None else (json.dumps(rows, ensure_ascii=False, indent=2) + "\n").encode(),
                    retrieved)
    assert other["station_snapshot_version"] != SNAP["station_snapshot_version"]
    assert other["station_snapshot_version"] == _recomputed(other)


def test_ac1_the_version_date_part_is_the_retrieval_date():
    for day in (date(2026, 11, 28), date(2031, 1, 9), date(999, 1, 2)):
        version = convert(RAW, day)["station_snapshot_version"]
        assert version.startswith(f"cpc-6065-{day.year:04d}{day.month:02d}{day.day:02d}-")


# ================================================================ scope (4): source and attribution (H-3)

def test_h3_the_source_block():
    assert SNAP["source"] == {
        "dataset": "台灣中油公司加油站服務資訊", "provider": "台灣中油股份有限公司",
        "dataset_id": "data.gov.tw dataset 6065", "url": "https://data.gov.tw/dataset/6065",
        "licence": "政府資料開放授權條款－第1版", "dataset_updated": "2024-05-24", "retrieved": "2031-03-01",
        "raw_sha256": hashlib.sha256(RAW).hexdigest()}


def test_h3_the_attribution_sentence():
    text = SNAP["attribution"]
    assert text == attribution(RETRIEVED)
    for part in ("台灣中油股份有限公司", "台灣中油公司加油站服務資訊", "data.gov.tw dataset 6065",
                 "政府資料開放授權條款－第1版", "2024-05-24", "2031-03-01 取得"):
        assert part in text
    assert text.count("。") == 1 and text.endswith("。")
    assert_clean_error(lambda: attribution(datetime(2031, 3, 1)), TypeError)


def test_h3_the_note_states_the_limits_and_no_claim_of_verification():
    note = SNAP["note"]
    assert note == ST.NOTE
    for part in ("2024-05-24", "可能已過時", "台塑石化的加油站不在其中", "null", "UNKNOWN", "不預設營業",
                 "沒有以其他來源核對"):
        assert part in note
    text = MODULE.read_text(encoding="utf-8")
    for banned in ("P90", "百分位", "警特報", "已驗證", "verified against", "Google"):
        assert banned not in text
    assert "never assumed open" in ST.__doc__ and "does not check them against any other source" in ST.__doc__


# ================================================================ scope (5) and AC(2): TL-2

def test_ac2_station_inputs_is_a_checked_tl2():
    inputs = station_inputs(SNAP, PLAN_DATE, evidence=True)
    assert type(inputs) is StationInputs
    assert inputs.station_snapshot_version == SNAP["station_snapshot_version"]
    assert [s["station_ref"] for s in inputs.stations] == [s["station_ref"] for s in SNAP["stations"]]
    for station in inputs.fresh_stations():
        assert set(station) == {"station_ref", "name", "lat", "lon", "on_freeway"}
    assert inputs.stations[6]["on_freeway"] is True  # SYN0007: listed, left out by FP-2 in routes
    rebuilt = StationInputs(list(inputs.stations), inputs.station_snapshot_version, dict(inputs.hours),
                            inputs.evidence)
    assert rebuilt.hours == inputs.hours and rebuilt.evidence == inputs.evidence


def test_ac2_the_evidence():
    evidence = station_inputs(SNAP, PLAN_DATE, evidence=True).evidence
    assert evidence == {
        "evidence_id": "EV-STATION", "source": ST.SOURCE_NAME, "source_type": "snapshot",
        "fetched_at": None, "snapshot_at": "2031-03-01T00:00:00+08:00", "built_at": None,
        "version": SNAP["station_snapshot_version"],
        "coverage": "中油加油站 9 站（2031-03-01 取得的快照），2031-03-05 的營業時段", "simulated": False}
    assert validate_evidence(evidence) == []
    assert station_inputs(SNAP, PLAN_DATE, evidence=False).evidence is None


@pytest.mark.parametrize("data_mode", ["live", "snapshot"])
def test_ac2_the_evidence_is_accepted_in_both_data_modes(data_mode):
    inputs = station_inputs(SNAP, PLAN_DATE, evidence=True)
    check_tool_evidence(data_mode, DuskInput(None, "NO_SOURCE", None), inputs, RoadEventsInput(False, (), None),
                        Rule3Input(lambda context: {}, None))


def test_ac2_the_output_does_not_share_state_with_the_snapshot():
    snap = copy.deepcopy(SNAP)
    inputs = station_inputs(snap, PLAN_DATE, evidence=True)
    fresh = inputs.fresh_stations()
    fresh[0]["name"] = MARK
    assert snap["stations"][0]["name"] == "測試站甲"
    snap["stations"][0]["name"] = MARK
    assert inputs.stations[0]["name"] == "測試站甲"


# --- FP-1 through routes.build_catalog -----------------------------------------------------------------

ROUTE_POINTS = tuple(GeoPoint(23.0, 120.50 + i * 0.0005) for i in range(121))  # 120.50 to 120.56 east
ROUTE = AdoptedRoute("RS-0123456789", "routing", "one_way", "SN-0123456789", None, None, None,
                     (AdoptedLeg("outbound", ROUTE_POINTS, 6100, ()),))
SCHEME = "curv-tercile-80-250"


def catalog_of(inputs: StationInputs):
    return build_catalog(ROUTE, SCHEME, stations=inputs.fresh_stations(),
                         station_snapshot_version=inputs.station_snapshot_version,
                         waypoints={"outbound": []}, name="Synthetic route")


def test_ac2_the_station_list_passes_the_fp1_check_of_build_catalog():
    inputs = station_inputs(SNAP, PLAN_DATE, evidence=True)
    catalog = catalog_of(inputs)
    assert catalog.station_snapshot_version == SNAP["station_snapshot_version"]
    refs = [c["station_ref"] for c in catalog.checkpoints if c["kind"] == "fuel_station"]
    # Along the route: SYN0001..0006 and SYN0010 is far east (121.0) and SYN0008 far north; SYN0007 is
    # on the freeway (FP-2).
    assert refs == ["SYN0001", "SYN0002", "SYN0003", "SYN0004", "SYN0006", "SYN0005"]


def test_ac2_build_catalog_refuses_a_broken_station_so_the_check_is_real():
    inputs = station_inputs(SNAP, PLAN_DATE, evidence=True)
    stations = inputs.fresh_stations()
    stations[0]["on_freeway"] = 0
    with pytest.raises(CatalogError):
        build_catalog(ROUTE, SCHEME, stations=stations, station_snapshot_version="v", waypoints={"outbound": []},
                      name="Synthetic route")


# --- FU-6 through sources.fuel.compute_fuel_plan ------------------------------------------------------

def fuel_plan(inputs: StationInputs, departure: datetime):
    catalog = catalog_of(inputs)
    segments = list(catalog.route_segments)
    plan_id = "P1-20310305-0900"
    rows, clock = [], departure
    for segment in segments:
        typ = clock + timedelta(seconds=60)
        rows.append({"plan_id": plan_id, "seg_index": segment["seg_index"], "eta_typ": typ.isoformat(),
                     "eta_safe": (typ + timedelta(seconds=30)).isoformat()})
        clock = typ
    stations = [c["checkpoint_id"] for c in catalog.checkpoints if c["kind"] == "fuel_station"]
    header = {"plan_id": plan_id, "route_id": catalog.route["route_id"], "status": "ok",
              "departure_time": departure.isoformat()}
    result = compute_fuel_plan(route_segments=segments, checkpoints=list(catalog.checkpoints), eta_header=header,
                               eta_rows=rows, refuel_checkpoint_ids=stations, tank_capacity_l=12.0,
                               consumption_l_per_100km=3.0, reserve_pct=10, start_fuel_pct=100,
                               station_hours=inputs.hours, profile_evidence_id="EV-PROFILE",
                               station_evidence_id="EV-STATION")
    refs = {c["checkpoint_id"]: c["station_ref"] for c in catalog.checkpoints}
    return {refs[c["checkpoint_id"]]: c["station_status"] for c in result.plan["checkpoints"]
            if c["kind"] == "fuel_station"}, result, refs


def test_ac2_the_hours_pass_the_fu6_check_of_the_fuel_tool_by_day():
    statuses, result, refs = fuel_plan(station_inputs(SNAP, PLAN_DATE, evidence=True), at(PLAN_DATE, 9))
    assert statuses == {"SYN0001": OPEN, "SYN0002": OPEN, "SYN0003": OPEN, "SYN0004": CLOSED,
                        "SYN0006": CLOSED, "SYN0005": UNKNOWN}
    assert [refs[c] for c in result.hours_unknown] == ["SYN0005"]
    assert sorted(refs[c] for c in result.closed) == ["SYN0004", "SYN0006"]


def test_ac2_the_hours_pass_the_fu6_check_of_the_fuel_tool_at_night():
    statuses, _, _ = fuel_plan(station_inputs(SNAP, PLAN_DATE, evidence=True), at(PLAN_DATE, 22, 5))
    assert statuses == {"SYN0001": CLOSED, "SYN0002": CLOSED, "SYN0003": OPEN, "SYN0004": OPEN,
                        "SYN0006": CLOSED, "SYN0005": UNKNOWN}
    statuses, _, _ = fuel_plan(station_inputs(SNAP, PLAN_DATE, evidence=True), at(PLAN_DATE, 2))
    assert statuses["SYN0004"] == OPEN and statuses["SYN0001"] == CLOSED


def test_h4_unknown_hours_are_never_open_at_any_time_of_day():
    rows = rows_with(*(record(f"SYN{n:04d}", "測試站", lon=120.51 + 0.005 * n, hours=text)
                       for n, text in enumerate(("24:00-06:00", "06:00 - 22:00", "", "24h"), start=1)))
    inputs = station_inputs(convert(rows), PLAN_DATE, evidence=True)
    for hour in range(0, 24, 3):
        statuses, result, refs = fuel_plan(inputs, at(PLAN_DATE, hour))
        unknown = {ref for ref, status in statuses.items() if ref.startswith("SYN000")}
        assert unknown and all(statuses[ref] == UNKNOWN for ref in unknown)
        assert {refs[c] for c in result.hours_unknown} == unknown


# ================================================================ AC(3): determinism

def test_ac3_the_same_input_twice_gives_the_same_bits():
    first, second = convert(RAW), convert(RAW)
    assert first == second
    assert snapshot_to_json(first).encode("utf-8") == snapshot_to_json(second).encode("utf-8")
    assert json.dumps(first, ensure_ascii=False) == json.dumps(second, ensure_ascii=False)


def test_ac3_the_station_order_does_not_depend_on_the_file_order():
    shuffled = list(reversed(SYNTHETIC_ROWS))
    other = convert(shuffled)
    assert other["stations"] == SNAP["stations"]


def test_ac3_the_same_bits_in_fresh_interpreters_with_other_hash_seeds(tmp_path):
    raw_path = tmp_path / "raw.json"
    raw_path.write_bytes(RAW)
    script = ("import sys; from datetime import date; from moto_copilot.sources.stations import convert_cpc, "
              "snapshot_to_json; sys.stdout.buffer.write(snapshot_to_json(convert_cpc(open(sys.argv[1], 'rb')"
              ".read(), retrieved=date(2031, 3, 1))).encode('utf-8'))")
    outputs = []
    for seed in ("0", "1", "12345"):
        env = {"PYTHONHASHSEED": seed, "PYTHONPATH": str(ROOT / "src"), "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
        done = subprocess.run([sys.executable, "-c", script, str(raw_path)], capture_output=True, env=env,
                              timeout=120, check=True)
        outputs.append(done.stdout)
    assert outputs[0] == outputs[1] == outputs[2] == snapshot_to_json(SNAP).encode("utf-8")


# ================================================================ the snapshot file

def test_file_round_trip(tmp_path):
    path = tmp_path / "stations-cpc-20310301.json"
    digest = write_snapshot(SNAP, path)
    data = path.read_bytes()
    assert digest == hashlib.sha256(data).hexdigest()
    assert data.endswith(b"\n") and b"\r" not in data
    assert read_snapshot(path) == SNAP
    assert station_inputs(read_snapshot(path), PLAN_DATE, evidence=True) == station_inputs(SNAP, PLAN_DATE,
                                                                                         evidence=True)


def test_file_the_text_is_sorted_strict_json():
    text = snapshot_to_json(SNAP)
    assert json.loads(text) == SNAP
    assert text == json.dumps(SNAP, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    assert load_snapshot(text.encode("utf-8")) == SNAP


def test_file_write_never_overwrites(tmp_path):
    path = tmp_path / "s.json"
    path.write_bytes(b"old")
    with pytest.raises(FileExistsError):
        write_snapshot(SNAP, path)
    assert path.read_bytes() == b"old"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["s.json"]


def _tamper(change: str) -> dict:
    snap = copy.deepcopy(SNAP)
    first = snap["stations"][0]
    if change == "extra key":
        snap["extra"] = 1
    elif change == "missing key":
        del snap["note"]
    elif change == "format":
        snap["format"] = "moto-station-snapshot/2"
    elif change == "note":
        snap["note"] = snap["note"] + MARK
    elif change == "attribution":
        snap["attribution"] = MARK
    elif change == "source licence":
        snap["source"]["licence"] = MARK
    elif change == "source extra key":
        snap["source"]["extra"] = 1
    elif change == "source retrieved not a date":
        snap["source"]["retrieved"] = "2031-02-30"
    elif change == "source raw sha":
        snap["source"]["raw_sha256"] = "A" * 64
    elif change == "record_count":
        snap["record_count"] += 1
    elif change == "excluded negative":
        snap["excluded_out_of_bounds"], snap["record_count"] = -1, snap["record_count"] - 2
    elif change == "count a bool":
        snap["excluded_out_of_bounds"] = True
    elif change == "unflagged count":
        snap["excluded_service_area_unflagged"] += 1
    elif change == "unflagged negative":
        snap["excluded_service_area_unflagged"], snap["record_count"] = -1, snap["record_count"] - 1
    elif change == "unflagged a bool":
        snap["excluded_service_area_unflagged"] = False
    elif change == "station extra key":
        first["opening_hours"] = "06:00-22:00"
    elif change == "station lat an int":
        first["lat"] = 23
    elif change == "station out of bounds":
        first["lat"] = 0.0
    elif change == "station on_freeway an int":
        first["on_freeway"] = 1
    elif change == "station name blank":
        first["name"] = " "
    elif change == "station order":
        snap["stations"][0], snap["stations"][1] = snap["stations"][1], snap["stations"][0]
    elif change == "station twice":
        snap["stations"][1] = copy.deepcopy(first)
    elif change == "service area not freeway":
        first["name"] = "測試服務區"
    elif change == "rule unknown kind":
        first["hours_rule"] = {"kind": "sometimes"}
    elif change == "rule 24:00":
        first["hours_rule"] = {"kind": "daily", "open": "00:00", "close": "24:00"}
    elif change == "rule same open and close":
        first["hours_rule"] = {"kind": "daily", "open": "06:00", "close": "06:00"}
    elif change == "rule HHMM":
        first["hours_rule"] = {"kind": "daily", "open": "0600", "close": "2200"}
    elif change == "rule extra key":
        first["hours_rule"] = {"kind": "all_day", "open": "00:00"}
    elif change == "rule a text":
        first["hours_rule"] = "24小時"
    elif change == "version changed":
        snap["station_snapshot_version"] = snap["station_snapshot_version"][:-1] + (
            "0" if snap["station_snapshot_version"][-1] != "0" else "1")
    elif change == "content changed, version kept":
        first["hours_rule"] = {"kind": "all_day"}
    else:
        raise AssertionError(change)
    if change not in ("version changed", "content changed, version kept", "missing key", "extra key",
                      "source retrieved not a date"):
        # A recomputed, valid version: only the check of the changed part can refuse it.
        snap["station_snapshot_version"] = _recomputed(snap)
    return snap


TAMPERS = ["extra key", "missing key", "format", "note", "attribution", "source licence", "source extra key",
           "source retrieved not a date", "source raw sha", "record_count", "excluded negative", "count a bool",
           "unflagged count", "unflagged negative", "unflagged a bool",
           "station extra key", "station lat an int", "station out of bounds", "station on_freeway an int",
           "station name blank", "station order", "station twice", "service area not freeway",
           "rule unknown kind", "rule 24:00", "rule same open and close", "rule HHMM", "rule extra key",
           "rule a text", "version changed", "content changed, version kept"]


def test_file_the_tampered_snapshots_carry_a_valid_version_unless_the_version_is_the_change():
    for change in TAMPERS:
        snap = _tamper(change)
        if change not in ("version changed", "content changed, version kept", "missing key", "extra key",
                          "source retrieved not a date"):
            assert snap["station_snapshot_version"] == _recomputed(snap), change


@pytest.mark.parametrize("change", TAMPERS)
def test_file_a_snapshot_that_breaks_the_format_is_refused_everywhere(change):
    snap = _tamper(change)
    assert_failure(lambda: snapshot_to_json(snap), "snapshot")
    assert_failure(lambda: station_inputs(snap, PLAN_DATE, evidence=True), "snapshot")
    text = json.dumps(snap, ensure_ascii=False, sort_keys=True).encode("utf-8")
    assert_failure(lambda: load_snapshot(text), "snapshot")


@pytest.mark.parametrize("data", [b"", b"\xef\xbb\xbf{}", b'{"a": 1, "a": 2}', b"{", b"\xff", b'{"a": NaN}'])
def test_file_bytes_that_are_not_strict_json_are_refused(data):
    assert_failure(lambda: load_snapshot(data), "not_json")


@pytest.mark.parametrize("top", [[], "text", 1, None, True])
def test_file_a_top_level_that_is_not_an_object_is_refused(top):
    assert_failure(lambda: load_snapshot(json.dumps(top).encode("utf-8")), "snapshot")


# ================================================================ arguments and errors

@pytest.mark.parametrize("raw", [RAW.decode("utf-8"), bytearray(RAW), memoryview(RAW), None, [1]],
                         ids=["str", "bytearray", "memoryview", "None", "list"])
def test_arguments_the_raw_data_must_be_bytes(raw):
    assert_clean_error(lambda: convert_cpc(raw, retrieved=RETRIEVED), TypeError)


@pytest.mark.parametrize("retrieved", [datetime(2031, 3, 1), "2031-03-01", None, 20310301], ids=repr)
def test_arguments_retrieved_must_be_a_date(retrieved):
    assert_clean_error(lambda: convert_cpc(RAW, retrieved=retrieved), TypeError)


@pytest.mark.parametrize("plan_date", [datetime(2031, 3, 5), "2031-03-05", None], ids=repr)
def test_arguments_plan_date_must_be_a_date(plan_date):
    assert_clean_error(lambda: station_inputs(SNAP, plan_date, evidence=True), TypeError)


@pytest.mark.parametrize("evidence", [1, 0, None, "yes", "EV-STATION", {}], ids=repr)
def test_arguments_evidence_must_be_a_bool(evidence):
    assert_clean_error(lambda: station_inputs(SNAP, PLAN_DATE, evidence=evidence), TypeError)


def test_arguments_keyword_only_and_the_signatures():
    assert list(inspect.signature(convert_cpc).parameters) == ["raw", "retrieved"]
    assert inspect.signature(convert_cpc).parameters["retrieved"].kind is inspect.Parameter.KEYWORD_ONLY
    assert list(inspect.signature(station_inputs).parameters) == ["snapshot", "plan_date", "evidence"]
    assert inspect.signature(station_inputs).parameters["evidence"].kind is inspect.Parameter.KEYWORD_ONLY
    with pytest.raises(TypeError):
        convert_cpc(RAW, RETRIEVED)  # noqa
    with pytest.raises(TypeError):
        station_inputs(SNAP, PLAN_DATE, True)  # noqa
    with pytest.raises(TypeError):
        station_inputs(SNAP, PLAN_DATE)  # noqa: evidence has no default


def test_errors_the_reasons_are_closed():
    assert ST.FAILURE_REASONS == ("not_json", "structure", "operating_values", "snapshot")
    with pytest.raises(ValueError):
        StationsError(MARK)
    assert issubclass(StationsError, ValueError)


def test_errors_a_failure_raised_while_the_caller_handles_another_error_has_no_cause_or_value():
    try:
        raise KeyError("caller")
    except KeyError:
        with pytest.raises(StationsError) as caught:
            convert([record("SYN0001", MARK, operating=MARK)])
    assert caught.value.__cause__ is None
    assert MARK not in str(caught.value)


# ================================================================ AC(4): no network, no environment

ALLOWED_IMPORTS = {"__future__", "copy", "json", "re", "datetime", "pathlib",
                   "moto_copilot.contracts.freeze_manifest", "moto_copilot.planner.types"}
BANNED_NAMES = {"os", "environ", "getenv", "putenv", "open", "print", "logging", "sys", "io", "socket", "http",
                "urllib", "ssl", "subprocess", "requests", "dotenv", "write_text", "write_bytes", "mkdir",
                "unlink", "remove", "rename", "urlopen", "input", "eval", "exec", "__import__", "import_module",
                "CwaClient", "fetch", "hashlib"}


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
    assert ".env" not in text and "API_KEY" not in text and re.search(r"\benviron\b", text) is None
    assert re.findall(r"https?://[^\s\"'）),]+", text) == ["https://data.gov.tw/dataset/6065"]  # attribution only


class _Spy:
    """Records every environment and file access while it is active, and makes it fail."""

    def __init__(self, monkeypatch):
        self.monkeypatch, self.log = monkeypatch, []

    def _refuse(self, what):
        def refuse(*args, **kwargs):
            self.log.append(what)
            raise AssertionError(f"{what} during an SRC-6 call")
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


def test_ac4_runtime_convert_query_and_text_touch_no_environment_and_no_file(monkeypatch):
    with _Spy(monkeypatch) as spy:
        snap = convert_cpc(RAW, retrieved=RETRIEVED)
        for flag in (True, False):
            station_inputs(snap, PLAN_DATE, evidence=flag)
        text = snapshot_to_json(snap)
        load_snapshot(text.encode("utf-8"))
        for bad in (b"", encode([]), encode([record("SYN0001", "測試站甲", operating="3")])):
            with pytest.raises(StationsError):
                convert_cpc(bad, retrieved=RETRIEVED)
    assert spy.log == []


def test_ac4_the_spy_detects_access(monkeypatch):
    with _Spy(monkeypatch) as spy:
        with pytest.raises(AssertionError):
            read_snapshot("anything.json")
        os.environ.get("X")
    assert spy.log == ["Path.read_bytes", "environ.get"]


def test_ac4_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("data.gov.tw", 443))


def test_ac4_sources_init_does_not_import_the_module():
    text = (ROOT / "src" / "moto_copilot" / "sources" / "__init__.py").read_text(encoding="utf-8")
    assert "stations" not in text


# ================================================================ synthetic data

def test_the_test_data_is_marked_synthetic():
    assert "SYNTHETIC" in SYNTHETIC_NOTE and "不是中油的資料" in SYNTHETIC_NOTE
    assert "Everything is synthetic" in __doc__ and "not CPC data" in __doc__
    for row in SYNTHETIC_ROWS:
        assert row["站代號"].startswith("SYN") and row["站名"].startswith("測試")
    source = Path(__file__).read_text(encoding="utf-8")
    raw_folder, raw_file = "src-stations" + "-raw", "stations" + "-6065"  # split so this line does not match
    assert raw_folder not in source and raw_file not in source
