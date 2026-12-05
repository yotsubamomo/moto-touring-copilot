"""CPC fuel-station snapshot: dataset 6065 converted to the FP-1 station list and opening-hours rules
(SPEC-SRC v2 SRC-6, section 12.3, with CL-SRC-22 to CL-SRC-24; DD-SRC-8, DD-SRC-10; SPEC-PLN TL-2;
SPEC-VAL FU-6; SPEC-RTE FP-1 and CL-RTE-5 item 3; SPEC-001 4.11).

**Source.** 台灣中油公司加油站服務資訊 of 台灣中油股份有限公司, data.gov.tw dataset 6065 (DESIGN.md
section 5; Formosa Petrochemical stations are not covered). The dataset's last update is 2024-05-24,
so a station's data may be out of date. Getting the file is not done here (W-SRC-STATIONS): this
module only converts bytes already received and snapshots already written.

**Conversion (`convert_cpc`).** The file is strict UTF-8 JSON (`contracts.freeze_manifest.
parse_strict_json`: no BOM, no duplicate key, no NaN) whose top level is an array. Every record must
have exactly the 29 keys of `FIELDS`; one record with another key set refuses the whole file. Only
`站代號`, `站名`, `營業中`, `國道高速公路`, `經度`, `緯度` and `營業時間` are read:
- FP-1: `station_ref` = `站代號` (a non-empty text, unique in the file), `name` = `站名` (a non-empty
  text), `lat` = `緯度`, `lon` = `經度` (an int is made a float), `on_freeway` = `國道高速公路 == 1`
  (the field must be the int 0 or 1).
- Service areas (CL-SRC-24): a record whose `站名` contains `服務區` but whose `國道高速公路` is 0 is
  left out of the station list and counted (`excluded_service_area_unflagged`): the two fields
  disagree, and listing it could send the rider to a freeway service area; it is never marked
  `on_freeway`. With the flag 1 it is listed as a freeway station; a name without `服務區` takes the
  flag as it is.
- A record whose coordinates are outside [21.8, 26.5] x [118.0, 122.2] (bounds included) is left out
  of the station list and counted (`excluded_out_of_bounds`). A record that is both an unflagged
  service area and out of bounds is counted once, as an unflagged service area.
- `營業中` (CL-SRC-23): every value in the file must be one of `OPERATING_VALUES`,
  `NOT_OPERATING_VALUES` or `UNKNOWN_OPERATING_VALUES` (`3`, operating state unknown), and at least
  one operating value must appear; anything else refuses the whole file (`operating_values`). A
  station that is not operating gets the rule `not_operating`: no opening interval on any day (FU-6,
  closed all day). A station whose value is `3` is listed with no hours data (`hours_rule` None,
  whatever `營業時間` says), so rule 2 is UNKNOWN for it, never PASS.
- `營業時間` -> `hours_rule` (`hours_rule`): only closed forms are understood. All day: `24小時`, `24H`,
  `全天`, and `00:00-24:00` (`0000-2400`). One interval a day: `HH:MM` or `HHMM` (both times in the
  same form, hours 00 to 23, minutes 00 to 59) joined by one of `-`, `~`, `～`, `－`, with no other
  character; the close may be earlier than the open (the interval crosses midnight). `24:00`
  (`2400`) is accepted as the close only (CL-SRC-22): open until the end of that day, the same rule
  as a close of `00:00`. Any other value (white space, `24:00` as the open, `24:00-24:00`, `24:01`
  or later, the same open and close, two forms mixed, several intervals, a weekday, a blank, a
  non-text value) is `None`: there are no hours data, rule 2 is UNKNOWN for that station, and the
  station is never assumed open.

**Snapshot.** `convert_cpc` returns a dict with `format`, `station_snapshot_version`, `source` (the
dataset name, the provider, the dataset ID and URL, the licence, the dataset's update date, the
retrieval date and the SHA-256 of the raw file), `attribution` (one sentence for README and the
interface), `note`, `record_count`, `excluded_out_of_bounds`, `excluded_service_area_unflagged` (a
count only, no name or code) and `stations` (ordered by
`station_ref`; each with the FP-1 keys and `hours_rule`). `station_snapshot_version` is
`cpc-6065-<YYYYMMDD of the retrieval date>-<first 10 hex digits of the SHA-256 of the snapshot without
this key>` (canonical JSON: sorted keys, no spaces, UTF-8), so two snapshots with different contents
have different versions (CL-RTE-5 item 3). The same input gives the same snapshot and the same text.
`snapshot_to_json` writes the snapshot as strict JSON text, `load_snapshot` reads it back with every
check (the version included), `write_snapshot` creates the caller's file once and never overwrites,
`read_snapshot` reads the caller's file.

**TL-2 (`station_inputs`).** For one plan date: the FP-1 station list (freeway service-area stations
are listed too; `routes` leaves them out by FP-2), the FU-6 hours of that date in +08:00 (all day:
00:00 to 00:00 of the next day; one interval: open to close; an interval across midnight is split
into 00:00 to close and open to 00:00 of the next day; not operating: an empty list; no data: None),
the `station_snapshot_version` and, when `evidence` is True, the `EV-STATION` Evidence (`snapshot`,
`snapshot_at` = 00:00 of the retrieval date in +08:00, `version` = the snapshot version); when
`evidence` is False the Evidence is None.

What the data means (H-3): the opening hours, the operating state and the freeway flag are the
dataset's own fields as published; this module does not check them against any other source. The
`服務區` rule only compares two fields of the same record, and the meaning of the `營業中` value `3`
is not verified.

Failures: `StationsError` with a fixed reason (`FAILURE_REASONS`) and fixed text that holds no value of
the input; no partial snapshot is returned and no exception chain is kept. A wrong argument type is
TypeError. No network, no environment variable, no log, no print; the only file written is the
caller's snapshot path. Imports: the standard library, `moto_copilot.contracts.freeze_manifest`
(`parse_strict_json`, `rule_b_sha256`, `write_text_once`) and `moto_copilot.planner.types`
(`StationInputs`). This module is not imported by `sources/__init__.py` (DD-SRC-2).
"""
from __future__ import annotations

import copy
import json
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256, write_text_once
from moto_copilot.planner.types import StationInputs

__all__ = [
    "ALL_DAY_FORMS",
    "FAILURE_REASONS",
    "FIELDS",
    "NOT_OPERATING_VALUES",
    "NOTE",
    "OPERATING_VALUES",
    "SEPARATORS",
    "SNAPSHOT_FORMAT",
    "SOURCE_NAME",
    "UNKNOWN_OPERATING_VALUES",
    "StationsError",
    "attribution",
    "convert_cpc",
    "hours_rule",
    "load_snapshot",
    "read_snapshot",
    "snapshot_to_json",
    "station_inputs",
    "write_snapshot",
]

# E-6: the 29 keys of every record of dataset 6065, in the file's order (confirmed read-only, DD-SRC-10).
FIELDS = ("站代號", "類別", "站名", "縣市", "鄉鎮區", "地址", "電話", "服務中心", "營業中", "國道高速公路",
          "無鉛92", "無鉛95", "無鉛98", "酒精汽油", "煤油", "超柴", "會員卡", "刷卡自助", "自助柴油站", "電子發票",
          "悠遊卡", "一卡通", "HappyCash", "經度", "緯度", "營業時間", "洗車類別", "etag申裝儲值時間", "保養間時間")
_FIELD_SET = frozenset(FIELDS)

OPERATING_VALUES = ("營業中", "是", "Y", "1")
NOT_OPERATING_VALUES = ("暫停營業", "休息中", "否", "N", "0")
UNKNOWN_OPERATING_VALUES = ("3",)  # CL-SRC-23: operating state not known; listed without hours data
ALL_DAY_FORMS = ("24小時", "24H", "全天")
SEPARATORS = ("-", "~", "～", "－")
SERVICE_AREA = "服務區"
LAT_MIN, LAT_MAX = 21.8, 26.5
LON_MIN, LON_MAX = 118.0, 122.2

SNAPSHOT_FORMAT = "moto-station-snapshot/1"
VERSION_PREFIX = "cpc-6065"
DATASET_NAME = "台灣中油公司加油站服務資訊"
PROVIDER = "台灣中油股份有限公司"
DATASET_ID = "data.gov.tw dataset 6065"
DATASET_URL = "https://data.gov.tw/dataset/6065"
LICENCE = "政府資料開放授權條款－第1版"
DATASET_UPDATED = "2024-05-24"
SOURCE_NAME = "台灣中油公司加油站服務資訊（data.gov.tw dataset 6065）的靜態快照"
NOTE = ("加油站的位置、營業中與營業時間取自台灣中油公司加油站服務資訊（data.gov.tw dataset 6065）的靜態快照；"
        "資料集的更新日期是 2024-05-24，內容可能已過時；台塑石化的加油站不在其中。營業時間只認封閉的寫法，"
        "其他寫法記為 null（營業時間不明），規則 2 對該站是 UNKNOWN，不預設營業；國道高速公路的欄位是資料集本身的值，"
        "沒有以其他來源核對。營業中為 3（狀態不明）的站營業時間記為 null；名稱含「服務區」而國道高速公路的欄位是 0 的站不列入，只計數。")

FAILURE_REASONS = ("not_json", "structure", "operating_values", "snapshot")
_FAILURE_MESSAGES = {
    "not_json": "the station data is not strict UTF-8 JSON",
    "structure": "the station data does not have the expected structure",
    "operating_values": "the operating values are not the closed values with at least one operating value",
    "snapshot": "the station snapshot does not have the expected format",
}

TAIPEI = timezone(timedelta(hours=8))
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_SEPARATOR = "|".join(re.escape(s) for s in SEPARATORS)
_COLON_RULE = re.compile(rf"([0-9]{{2}}):([0-9]{{2}})(?:{_SEPARATOR})([0-9]{{2}}):([0-9]{{2}})")
_PLAIN_RULE = re.compile(rf"([0-9]{{2}})([0-9]{{2}})(?:{_SEPARATOR})([0-9]{{2}})([0-9]{{2}})")
_CLOCK = re.compile(r"[0-9]{2}:[0-9]{2}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_VERSION = re.compile(r"cpc-6065-[0-9]{8}-[0-9a-f]{10}")

ALL_DAY, DAILY, NOT_OPERATING = "all_day", "daily", "not_operating"
_SNAPSHOT_KEYS = frozenset({"format", "station_snapshot_version", "source", "attribution", "note",
                            "record_count", "excluded_out_of_bounds", "excluded_service_area_unflagged",
                            "stations"})
_SOURCE_KEYS = frozenset({"dataset", "provider", "dataset_id", "url", "licence", "dataset_updated",
                          "retrieved", "raw_sha256"})
_STATION_KEYS = frozenset({"station_ref", "name", "lat", "lon", "on_freeway", "hours_rule"})
_FP1_KEYS = ("station_ref", "name", "lat", "lon", "on_freeway")


class StationsError(ValueError):
    """Station data or a snapshot that cannot be used. Only the reason is kept; the message is fixed
    text per reason and holds no value of the input."""

    def __init__(self, reason: str) -> None:
        if reason not in FAILURE_REASONS:
            raise ValueError("stations: the failure reason is not one of FAILURE_REASONS")
        self.reason = reason
        super().__init__(f"stations: {_FAILURE_MESSAGES[reason]}")


class _Refused(Exception):
    """Internal: carries a failure reason out of the checks; turned into StationsError outside any
    except block, so the raised error has no chained exception."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _is_text(value) -> bool:
    """A non-empty str without control characters and without white space at either end."""
    return (type(value) is str and bool(value) and _CONTROL.search(value) is None
            and value == value.strip())


def _is_number(value) -> bool:
    return type(value) in (int, float)  # bool is not int here: type(True) is bool


def _in_bounds(lat, lon) -> bool:
    # Compared before any float conversion, so a huge int cannot overflow.
    return LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX


# ================================================================ opening hours

END_OF_DAY = "24:00"  # CL-SRC-22: accepted as a close only


def _clock(hour: str, minute: str, *, closing: bool = False) -> str | None:
    h, m = int(hour), int(minute)
    if closing and h == 24 and m == 0:
        return END_OF_DAY
    if h > 23 or m > 59:
        return None
    return f"{h:02d}:{m:02d}"


def hours_rule(text) -> dict | None:
    """The opening-hours rule of one `營業時間` value, or None when the value is not one of the closed
    forms (see the module description). Never guesses: None means there are no hours data."""
    if type(text) is not str:
        return None
    if text in ALL_DAY_FORMS:
        return {"kind": ALL_DAY}
    match = _COLON_RULE.fullmatch(text) or _PLAIN_RULE.fullmatch(text)
    if match is None:
        return None
    opens = _clock(match.group(1), match.group(2))
    closes = _clock(match.group(3), match.group(4), closing=True)
    if opens is None or closes is None:
        return None
    if closes == END_OF_DAY:  # CL-SRC-22: 00:00-24:00 is all day; otherwise open until the day ends
        return {"kind": ALL_DAY} if opens == "00:00" else {"kind": DAILY, "open": opens, "close": "00:00"}
    if opens == closes:
        return None
    return {"kind": DAILY, "open": opens, "close": closes}


def _check_rule(rule) -> None:
    if rule is None:
        return
    if type(rule) is not dict or type(rule.get("kind")) is not str:
        raise _Refused("snapshot")
    kind = rule["kind"]
    if kind in (ALL_DAY, NOT_OPERATING):
        if set(rule) != {"kind"}:
            raise _Refused("snapshot")
        return
    if kind != DAILY or set(rule) != {"kind", "open", "close"}:
        raise _Refused("snapshot")
    for key in ("open", "close"):
        value = rule[key]
        if type(value) is not str or _CLOCK.fullmatch(value) is None or _clock(value[:2], value[3:]) is None:
            raise _Refused("snapshot")
    if rule["open"] == rule["close"]:
        raise _Refused("snapshot")


# ================================================================ conversion

def attribution(retrieved: date) -> str:
    """The attribution sentence of a snapshot retrieved on `retrieved`."""
    if type(retrieved) is not date:
        raise TypeError("stations: retrieved must be a datetime.date")
    return (f"加油站資料來源：{PROVIDER}「{DATASET_NAME}」（政府資料開放平臺 {DATASET_ID}，{DATASET_URL}），"
            f"依{LICENCE}使用；資料集更新日期 {DATASET_UPDATED}，{retrieved.isoformat()} 取得。")


def _source(retrieved: date, raw_sha256: str) -> dict:
    return {"dataset": DATASET_NAME, "provider": PROVIDER, "dataset_id": DATASET_ID, "url": DATASET_URL,
            "licence": LICENCE, "dataset_updated": DATASET_UPDATED, "retrieved": retrieved.isoformat(),
            "raw_sha256": raw_sha256}


def _canonical(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _version(content: dict, retrieved: date) -> str:
    digest = rule_b_sha256(_canonical(content))
    return f"{VERSION_PREFIX}-{retrieved.year:04d}{retrieved.month:02d}{retrieved.day:02d}-{digest[:10]}"


def _records(parsed) -> tuple[list[dict], int, int]:
    """The station list (ordered by station_ref), the number left out by the bounds and the number of
    unflagged service areas left out."""
    if type(parsed) is not list:
        raise _Refused("structure")
    refs, operating_values, stations, excluded, unflagged = set(), set(), [], 0, 0
    for record in parsed:
        if type(record) is not dict or set(record) != _FIELD_SET:
            raise _Refused("structure")
        ref, name, freeway = record["站代號"], record["站名"], record["國道高速公路"]
        lat, lon, operating = record["緯度"], record["經度"], record["營業中"]
        if not _is_text(ref) or not _is_text(name) or type(operating) is not str:
            raise _Refused("structure")
        if type(freeway) is not int or freeway not in (0, 1):
            raise _Refused("structure")
        if not _is_number(lat) or not _is_number(lon):
            raise _Refused("structure")
        if ref in refs:
            raise _Refused("structure")
        refs.add(ref)
        operating_values.add(operating)
        if SERVICE_AREA in name and freeway != 1:  # CL-SRC-24: left out, counted, never marked
            unflagged += 1
            continue
        if not _in_bounds(lat, lon):
            excluded += 1
            continue
        stations.append({"station_ref": ref, "name": name, "lat": float(lat), "lon": float(lon),
                         "on_freeway": freeway == 1, "_operating": operating,
                         "hours_rule": hours_rule(record["營業時間"])})
    allowed = set(OPERATING_VALUES) | set(NOT_OPERATING_VALUES) | set(UNKNOWN_OPERATING_VALUES)
    if not operating_values <= allowed or not operating_values & set(OPERATING_VALUES):
        raise _Refused("operating_values")  # CL-SRC-23
    for station in stations:
        operating = station.pop("_operating")
        if operating in NOT_OPERATING_VALUES:
            station["hours_rule"] = {"kind": NOT_OPERATING}
        elif operating in UNKNOWN_OPERATING_VALUES:
            station["hours_rule"] = None  # state unknown: no hours data, whatever 營業時間 says
    stations.sort(key=lambda s: s["station_ref"])
    return stations, excluded, unflagged


def convert_cpc(raw: bytes, *, retrieved: date) -> dict:
    """The station snapshot of one dataset 6065 file (`raw`, its bytes) retrieved on `retrieved` (a
    `datetime.date`). Raises TypeError for an argument of the wrong type and StationsError
    (`not_json`, `structure`, `operating_values`) for a file that cannot be used; no
    partial snapshot is ever returned. The same input always gives the same snapshot."""
    if type(raw) is not bytes:
        raise TypeError("stations: the station data must be given as bytes")
    if type(retrieved) is not date:
        raise TypeError("stations: retrieved must be a datetime.date")
    parsed, strict = None, True
    try:
        parsed = parse_strict_json(raw)
    except ValueError:
        strict = False
    if not strict:
        raise StationsError("not_json")
    result, reason = None, None
    try:
        result = _records(parsed)
    except _Refused as refused:
        reason = refused.reason
    if reason is not None:
        raise StationsError(reason)
    stations, excluded, unflagged = result
    content = {"format": SNAPSHOT_FORMAT, "source": _source(retrieved, rule_b_sha256(raw)),
               "attribution": attribution(retrieved), "note": NOTE, "record_count": len(parsed),
               "excluded_out_of_bounds": excluded, "excluded_service_area_unflagged": unflagged,
               "stations": stations}
    return {"station_snapshot_version": _version(content, retrieved), **content}


# ================================================================ snapshot checks and files

def _real_date(text) -> date:
    if type(text) is not str or _DATE.fullmatch(text) is None:
        raise _Refused("snapshot")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise _Refused("snapshot") from None


def _check_snapshot(snapshot) -> date:
    """Every check of a snapshot; returns its retrieval date. Raises _Refused('snapshot')."""
    if type(snapshot) is not dict or set(snapshot) != _SNAPSHOT_KEYS:
        raise _Refused("snapshot")
    if snapshot["format"] != SNAPSHOT_FORMAT or snapshot["note"] != NOTE:
        raise _Refused("snapshot")
    source = snapshot["source"]
    if type(source) is not dict or set(source) != _SOURCE_KEYS:
        raise _Refused("snapshot")
    retrieved = _real_date(source["retrieved"])
    if source != _source(retrieved, source["raw_sha256"]):
        raise _Refused("snapshot")
    if type(source["raw_sha256"]) is not str or _SHA256.fullmatch(source["raw_sha256"]) is None:
        raise _Refused("snapshot")
    if snapshot["attribution"] != attribution(retrieved):
        raise _Refused("snapshot")
    stations, count, excluded = snapshot["stations"], snapshot["record_count"], snapshot["excluded_out_of_bounds"]
    unflagged = snapshot["excluded_service_area_unflagged"]
    if (type(stations) is not list or type(count) is not int or type(excluded) is not int
            or type(unflagged) is not int):
        raise _Refused("snapshot")
    if excluded < 0 or unflagged < 0 or count != len(stations) + excluded + unflagged:
        raise _Refused("snapshot")
    previous = None
    for station in stations:
        if type(station) is not dict or set(station) != _STATION_KEYS:
            raise _Refused("snapshot")
        ref = station["station_ref"]
        if not _is_text(ref) or not _is_text(station["name"]) or type(station["on_freeway"]) is not bool:
            raise _Refused("snapshot")
        if previous is not None and not previous < ref:
            raise _Refused("snapshot")
        previous = ref
        lat, lon = station["lat"], station["lon"]
        if type(lat) is not float or type(lon) is not float or not _in_bounds(lat, lon):
            raise _Refused("snapshot")
        if SERVICE_AREA in station["name"] and not station["on_freeway"]:
            raise _Refused("snapshot")
        _check_rule(station["hours_rule"])
    version = snapshot["station_snapshot_version"]
    content = {key: value for key, value in snapshot.items() if key != "station_snapshot_version"}
    if type(version) is not str or _VERSION.fullmatch(version) is None or version != _version(content, retrieved):
        raise _Refused("snapshot")
    return retrieved


def _checked(snapshot) -> date:
    retrieved, valid = None, True
    try:
        retrieved = _check_snapshot(snapshot)
    except (_Refused, TypeError, ValueError):
        valid = False
    if not valid:
        raise StationsError("snapshot")
    return retrieved


def snapshot_to_json(snapshot: dict) -> str:
    """The snapshot as strict JSON text: sorted keys, two-space indent, UTF-8 text, LF, final LF.
    The snapshot is checked first (StationsError `snapshot`)."""
    _checked(snapshot)
    return json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def load_snapshot(data: bytes) -> dict:
    """Read a snapshot written by `snapshot_to_json`: strict UTF-8 JSON that passes every check
    (the version included); otherwise StationsError `not_json` or `snapshot`."""
    if type(data) is not bytes:
        raise TypeError("stations: the snapshot must be given as bytes")
    parsed, strict = None, True
    try:
        parsed = parse_strict_json(data)
    except ValueError:
        strict = False
    if not strict:
        raise StationsError("not_json")
    _checked(parsed)
    return parsed


def write_snapshot(snapshot: dict, path) -> str:
    """Create the snapshot file at the caller's `path` (its folder must exist); an existing file is an
    error (FileExistsError) and is left as it was. Returns the SHA-256 of the written bytes."""
    return write_text_once(path, snapshot_to_json(snapshot))


def read_snapshot(path) -> dict:
    """Read the snapshot file at the caller's `path` (`load_snapshot`)."""
    return load_snapshot(Path(path).read_bytes())


# ================================================================ TL-2

def _at(day: date, clock: str) -> datetime:
    return datetime.combine(day, time(int(clock[:2]), int(clock[3:])), tzinfo=TAIPEI)


def _intervals(rule, plan_date: date):
    """FU-6 for one station on `plan_date`: None (no data), [] (closed all day) or (open, close) pairs."""
    if rule is None:
        return None
    start, next_day = _at(plan_date, "00:00"), _at(plan_date + timedelta(days=1), "00:00")
    if rule["kind"] == NOT_OPERATING:
        return []
    if rule["kind"] == ALL_DAY:
        return [(start, next_day)]
    opens, closes = rule["open"], rule["close"]
    if opens < closes:
        return [(_at(plan_date, opens), _at(plan_date, closes))]
    if closes == "00:00":  # open until midnight
        return [(_at(plan_date, opens), next_day)]
    return [(start, _at(plan_date, closes)), (_at(plan_date, opens), next_day)]


def _evidence(snapshot: dict, retrieved: date, plan_date: date) -> dict:
    """The `EV-STATION` Evidence (SPEC-001 4.11 and section 6: `snapshot`)."""
    return {"evidence_id": "EV-STATION", "source": SOURCE_NAME, "source_type": "snapshot",
            "fetched_at": None, "snapshot_at": _at(retrieved, "00:00").isoformat(), "built_at": None,
            "version": snapshot["station_snapshot_version"],
            "coverage": (f"中油加油站 {len(snapshot['stations'])} 站（{retrieved.isoformat()} 取得的快照），"
                         f"{plan_date.isoformat()} 的營業時段"),
            "simulated": False}


def station_inputs(snapshot: dict, plan_date: date, *, evidence: bool) -> StationInputs:
    """TL-2 for one plan date (a `datetime.date`) from a checked snapshot (see the module
    description). Raises TypeError for an argument of the wrong type and StationsError `snapshot` for
    a snapshot that does not pass every check. Never gives hours to a station without hours data."""
    if type(plan_date) is not date:
        raise TypeError("stations: plan_date must be a datetime.date")
    if type(evidence) is not bool:
        raise TypeError("stations: evidence must be a bool")
    retrieved = _checked(snapshot)
    stations = [{key: copy.deepcopy(s[key]) for key in _FP1_KEYS} for s in snapshot["stations"]]
    hours = {s["station_ref"]: _intervals(s["hours_rule"], plan_date) for s in snapshot["stations"]}
    return StationInputs(stations, snapshot["station_snapshot_version"], hours,
                         _evidence(snapshot, retrieved, plan_date) if evidence else None)
