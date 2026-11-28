"""Civil dusk table: the end of civil twilight from the CWA sunrise and sunset data (SPEC-SRC v2
SRC-5, section 12.3; DD-SRC-7, CL-SRC-2; SPEC-PLN TL-1; SPEC-001 4.11 and section 6).

**Source (DD-SRC-7).** The civil dusk of a plan date is the `EndCivilTwilightTime` of the CWA
dataset `A-B0062-001` (DESIGN.md section 5: 中央氣象署日出日沒), one value per county
(`CountyName`) and date (`Date`). Getting a reply that covers the plan dates (the date query
parameter, W-SRC-PROBE-2) is not done here: this module only reads replies already received and
tables already written.

**Parsing (`parse_dusk_table`).** The reply is strict UTF-8 JSON (`contracts.freeze_manifest.
parse_strict_json`: no BOM, no duplicate key, no NaN). The top-level `success` must be the string
`"true"` (CL-SRC-2): anything else, missing included, is the failure `unsuccessful`, never data.
The structure read is `records.locations.location[]`, each with `CountyName` (a non-empty text
without control characters) and `time[]`, each entry with `Date` (`YYYY-MM-DD`, a real date) and
`EndCivilTwilightTime`. The value is accepted as `HH:MM` or `HH:MM:SS` (two digits each, a real time
of day); any other value (a blank, `-`, `24:00`, one digit, white space, null, a number, any other
text) makes **that day unavailable**: the day is kept with no value and is never given a default.
Keys that are not needed are ignored. Anything else wrong (a missing needed key, a wrong type, a
date outside the format, a date or a county given twice, no county at all) is the failure
`structure`: the whole reply is refused and no partial table is returned. Every failure is a
`DuskError` whose `unknown_class` is `SOURCE_ERROR` (rule 1's `R1_DUSK_UNAVAILABLE`, NFR4); its
message is fixed text and never holds a value of the reply.

**Query (`dusk_for`, TL-1).** The county name is compared exactly as written (the caller gives the
CWA `CountyName`; no normalisation, so 臺 and 台 are different names). Results:
- the county and the date are in the table with a value: `civil_dusk` is that time on `plan_date`
  in `+08:00`, and `evidence` is the `EV-DUSK` Evidence (`data_mode` `snapshot`: `source_type`
  `snapshot` with `snapshot_at` = the table's `fetched_at`; `live`: `live_api` with `fetched_at`);
- the county or the date is not in the table: `civil_dusk` None, `unknown_class` `NO_SOURCE`;
- the day is in the table without a usable value: `civil_dusk` None, `unknown_class`
  `SOURCE_ERROR`.
In both unknown cases `evidence` is None: there is no usable source to cite (SPEC-001 4.6,
`evidence_ids` is empty without a usable source). Rule 1 is then UNKNOWN unless the ETA is over the
latest arrival (`validator.judge_rule1`); it is never PASS by default. A reply or a table that
cannot be read at all gives the caller a `DuskError`; `source_error()` is the TL-1 input for it and
`no_source()` the one for having no table.

**Table file.** `table_to_json` gives a strict JSON text (sorted keys, LF, final newline) with
`format`, `note`, `dataset_id`, `fetched_at`, `sha256` (rule B, of the raw reply) and `counties`
(each `county_name` and its `days`, each `date` and `end_civil_twilight`, `HH:MM:SS` or null).
`table_from_json` reads it back with every check of the types below; `write_table` creates the file
at the caller's path once and never overwrites; `read_table` reads the caller's path.

No network, no environment variable, no log, no print; the only file written is the caller's table
path. Imports: the standard library, `moto_copilot.contracts.freeze_manifest` (`parse_strict_json`,
`rule_b_sha256`, `write_text_once`) and `moto_copilot.planner.types` (`DuskInput`). This module is
not imported by `sources/__init__.py` (DD-SRC-2).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256, write_text_once
from moto_copilot.planner.types import DuskInput

__all__ = [
    "DATA_MODES",
    "DATASET_ID",
    "FAILURE_REASONS",
    "NOTE",
    "DuskCounty",
    "DuskDay",
    "DuskError",
    "DuskTable",
    "dusk_for",
    "no_source",
    "parse_dusk_table",
    "read_table",
    "source_error",
    "table_from_json",
    "table_to_json",
    "write_table",
]

DATASET_ID = "A-B0062-001"
VALUE_KEY = "EndCivilTwilightTime"  # DD-SRC-7; confirmed read-only on the public reply (DD-SRC-10)
DATA_MODES = ("live", "snapshot")  # the planner's data_mode (PlanForm, check_tool_evidence)
_SOURCE_TYPES = {"live": "live_api", "snapshot": "snapshot"}
SOURCE_NAME = "中央氣象署日出日沒（A-B0062-001 的 EndCivilTwilightTime）"

FAILURE_REASONS = ("not_json", "unsuccessful", "structure")
_FAILURE_MESSAGES = {
    "not_json": "the sunrise and sunset reply is not strict UTF-8 JSON",
    "unsuccessful": "the sunrise and sunset reply does not say success true",
    "structure": "the sunrise and sunset data does not have the expected structure",
}

TABLE_FORMAT = "moto-dusk-table/1"
NOTE = ("民用暮光終取自中央氣象署日出日沒資料（A-B0062-001）的 EndCivilTwilightTime，依縣市名稱與日期查詢；"
        "值不合格的日期記為 null（該日不可用），表中沒有的縣市或日期是沒有來源，兩者都不補值，規則 1 不因此預設為 PASS。")

TAIPEI = timezone(timedelta(hours=8))
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_REPLY_TIME = re.compile(r"([0-9]{2}):([0-9]{2})(?::([0-9]{2}))?")
_TABLE_TIME = re.compile(r"[0-9]{2}:[0-9]{2}:[0-9]{2}")
_STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{6})?\+08:00")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")

_TABLE_KEYS = frozenset({"format", "note", "dataset_id", "fetched_at", "sha256", "counties"})
_COUNTY_KEYS = frozenset({"county_name", "days"})
_DAY_KEYS = frozenset({"date", "end_civil_twilight"})


class DuskError(ValueError):
    """A sunrise and sunset reply or a table file that cannot be used: rule 1's `SOURCE_ERROR`
    (NFR4). Only the reason is kept; the message is fixed text per reason and holds no value."""

    unknown_class = "SOURCE_ERROR"

    def __init__(self, reason: str) -> None:
        if reason not in FAILURE_REASONS:
            raise ValueError("dusk: the failure reason is not one of FAILURE_REASONS")
        self.reason = reason
        super().__init__(f"dusk: {_FAILURE_MESSAGES[reason]}")


class _Malformed(Exception):
    """Internal: the input breaks the expected structure. Turned into DuskError('structure')
    outside any except block, so the raised error has no chained exception."""


def _is_taipei(value) -> bool:
    return type(value) is datetime and value.utcoffset() == timedelta(hours=8)


def _is_name(value) -> bool:
    return type(value) is str and bool(value) and _CONTROL.search(value) is None


# ================================================================ the table types

@dataclass(frozen=True, slots=True)
class DuskDay:
    """One date of a county. `end_civil` is the end of civil twilight as a naive `datetime.time`
    (whole seconds, the time of day in +08:00), or None when the reply's value for that day was not
    usable: the day is then unavailable (`SOURCE_ERROR`), never given a default."""

    date: date
    end_civil: time | None

    def __post_init__(self) -> None:
        if type(self.date) is not date:
            raise TypeError("dusk: DuskDay.date must be a datetime.date")
        if self.end_civil is not None and (type(self.end_civil) is not time or self.end_civil.tzinfo is not None
                                           or self.end_civil.microsecond != 0):
            raise TypeError("dusk: DuskDay.end_civil must be a naive time in whole seconds or None")


@dataclass(frozen=True, slots=True)
class DuskCounty:
    """One county as the reply names it (`CountyName`) and its days in date order, no date twice."""

    name: str
    days: tuple[DuskDay, ...]

    def __post_init__(self) -> None:
        if not _is_name(self.name):
            raise ValueError("dusk: DuskCounty.name must be a non-empty text without control characters")
        if type(self.days) is not tuple or not all(type(d) is DuskDay for d in self.days):
            raise TypeError("dusk: DuskCounty.days must be a tuple of DuskDay")
        for before, after in zip(self.days, self.days[1:]):
            if not before.date < after.date:
                raise ValueError("dusk: DuskCounty.days must be in date order without a date twice")

    def day(self, plan_date: date) -> DuskDay | None:
        for candidate in self.days:
            if candidate.date == plan_date:
                return candidate
        return None


@dataclass(frozen=True, slots=True)
class DuskTable:
    """The civil dusk table of one `A-B0062-001` reply: the time it was received (`fetched_at`,
    +08:00), the rule-B SHA-256 of its raw bytes and its counties (at least one, no name twice)."""

    fetched_at: datetime
    sha256: str
    counties: tuple[DuskCounty, ...]

    def __post_init__(self) -> None:
        if not _is_taipei(self.fetched_at):
            raise TypeError("dusk: DuskTable.fetched_at must be a datetime in +08:00")
        if type(self.sha256) is not str or _SHA256.fullmatch(self.sha256) is None:
            raise ValueError("dusk: DuskTable.sha256 must be 64 lowercase hexadecimal digits")
        if (type(self.counties) is not tuple or not self.counties
                or not all(type(c) is DuskCounty for c in self.counties)):
            raise TypeError("dusk: DuskTable.counties must be a non-empty tuple of DuskCounty")
        if len({c.name for c in self.counties}) != len(self.counties):
            raise ValueError("dusk: two counties of a table have the same name")

    @property
    def dataset_id(self) -> str:
        return DATASET_ID

    def county(self, county_name: str) -> DuskCounty | None:
        for candidate in self.counties:
            if candidate.name == county_name:
                return candidate
        return None


# ================================================================ parsing a CWA reply

def _get(obj, key: str, kind: type):
    if type(obj) is not dict or key not in obj or type(obj[key]) is not kind:
        raise _Malformed
    return obj[key]


def _real_date(text) -> date:
    if type(text) is not str or _DATE.fullmatch(text) is None:
        raise _Malformed
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise _Malformed from None


def _reply_time(value) -> time | None:
    """`HH:MM` or `HH:MM:SS` of a real time of day; anything else is None (the day is unavailable)."""
    if type(value) is not str:
        return None
    match = _REPLY_TIME.fullmatch(value)
    if match is None:
        return None
    hour, minute, second = int(match.group(1)), int(match.group(2)), int(match.group(3) or 0)
    if hour > 23 or minute > 59 or second > 59:
        return None
    return time(hour, minute, second)


def _county(raw) -> DuskCounty:
    name = _get(raw, "CountyName", str)
    if not _is_name(name):
        raise _Malformed
    days = []
    for entry in _get(raw, "time", list):
        if type(entry) is not dict or VALUE_KEY not in entry:
            raise _Malformed
        days.append(DuskDay(_real_date(_get(entry, "Date", str)), _reply_time(entry[VALUE_KEY])))
    days.sort(key=lambda d: d.date)
    if len({d.date for d in days}) != len(days):
        raise _Malformed
    return DuskCounty(name, tuple(days))


def _counties(parsed: dict) -> tuple[DuskCounty, ...]:
    raws = _get(_get(_get(parsed, "records", dict), "locations", dict), "location", list)
    counties = tuple(_county(raw) for raw in raws)
    if not counties or len({c.name for c in counties}) != len(counties):
        raise _Malformed
    return counties


def parse_dusk_table(response_bytes: bytes, *, fetched_at: datetime) -> DuskTable:
    """The civil dusk table of one CWA `A-B0062-001` reply (the raw bytes of a `CwaResponse`).

    `fetched_at` is the time the reply was received, in +08:00. Raises TypeError for an argument of
    the wrong type, and DuskError `not_json`, `unsuccessful` or `structure` for a reply that cannot
    be used (`unknown_class` `SOURCE_ERROR`); no partial table is ever returned. A day whose value is
    not `HH:MM` or `HH:MM:SS` is kept without a value (unavailable), not refused and not filled in."""
    if type(response_bytes) is not bytes:
        raise TypeError("dusk: the reply must be given as bytes")
    if not _is_taipei(fetched_at):
        raise TypeError("dusk: fetched_at must be a datetime in +08:00")
    parsed, strict = None, True
    try:
        parsed = parse_strict_json(response_bytes)
    except ValueError:
        strict = False
    if not strict:
        raise DuskError("not_json")
    if type(parsed) is not dict:
        raise DuskError("structure")
    success = parsed.get("success")
    if type(success) is not str or success != "true":
        raise DuskError("unsuccessful")
    counties, well_formed = None, True
    try:
        counties = _counties(parsed)
    except _Malformed:
        well_formed = False
    if not well_formed:
        raise DuskError("structure")
    return DuskTable(fetched_at, rule_b_sha256(response_bytes), counties)


# ================================================================ the query (TL-1)

def no_source() -> DuskInput:
    """TL-1 without a dusk source (no table, or the county or the date is not in it): rule 1 is
    UNKNOWN `R1_DUSK_UNAVAILABLE` (`NO_SOURCE`) unless the ETA is over the latest arrival."""
    return DuskInput(None, "NO_SOURCE", None)


def source_error() -> DuskInput:
    """TL-1 for a source that gave no usable value (a DuskError, or a day without a usable value):
    rule 1 is UNKNOWN `R1_DUSK_UNAVAILABLE` (`SOURCE_ERROR`) unless the ETA is over the latest
    arrival."""
    return DuskInput(None, "SOURCE_ERROR", None)


def _evidence(table: DuskTable, county_name: str, plan_date: date, data_mode: str) -> dict:
    """The `EV-DUSK` Evidence (SPEC-001 4.11 and section 6: `live_api` or `snapshot`)."""
    source_type = _SOURCE_TYPES[data_mode]
    stamp = table.fetched_at.isoformat()
    return {"evidence_id": "EV-DUSK", "source": SOURCE_NAME, "source_type": source_type,
            "fetched_at": stamp if source_type == "live_api" else None,
            "snapshot_at": stamp if source_type == "snapshot" else None,
            "built_at": None, "version": f"{DATASET_ID} 回應 SHA-256 {table.sha256}",
            "coverage": f"{county_name}，{plan_date.isoformat()} 的民用暮光終", "simulated": False}


def dusk_for(table: DuskTable, county_name: str, plan_date: date, *, data_mode: str) -> DuskInput:
    """TL-1 for one plan: the civil dusk of `county_name` (compared exactly) on `plan_date` (a
    `datetime.date`, not a datetime) from `table`, with `data_mode` `live` or `snapshot` (see the
    module description). Never returns a default value; a wrong argument raises TypeError or
    ValueError with a fixed message."""
    if type(table) is not DuskTable:
        raise TypeError("dusk: dusk_for takes a DuskTable")
    if type(county_name) is not str:
        raise TypeError("dusk: county_name must be a str")
    if type(plan_date) is not date:
        raise TypeError("dusk: plan_date must be a datetime.date")
    if type(data_mode) is not str:
        raise TypeError("dusk: data_mode must be a str")
    if data_mode not in DATA_MODES:
        raise ValueError("dusk: data_mode must be live or snapshot")
    county = table.county(county_name)
    day = county.day(plan_date) if county is not None else None
    if day is None:
        return no_source()
    if day.end_civil is None:
        return source_error()
    civil_dusk = datetime.combine(plan_date, day.end_civil, tzinfo=TAIPEI)
    return DuskInput(civil_dusk, None, _evidence(table, county_name, plan_date, data_mode))


# ================================================================ the table file

def _table_document(table: DuskTable) -> dict:
    return {
        "format": TABLE_FORMAT,
        "note": NOTE,
        "dataset_id": DATASET_ID,
        "fetched_at": table.fetched_at.isoformat(),
        "sha256": table.sha256,
        "counties": [{"county_name": c.name,
                      "days": [{"date": d.date.isoformat(),
                                "end_civil_twilight": None if d.end_civil is None else d.end_civil.isoformat()}
                               for d in c.days]}
                     for c in table.counties],
    }


def table_to_json(table: DuskTable) -> str:
    """The table as strict JSON text: sorted keys, two-space indent, UTF-8 text, LF, final LF."""
    if type(table) is not DuskTable:
        raise TypeError("dusk: table_to_json takes a DuskTable")
    return json.dumps(_table_document(table), ensure_ascii=False, indent=2, sort_keys=True,
                      allow_nan=False) + "\n"


def _keys(obj, keys: frozenset) -> dict:
    if type(obj) is not dict or set(obj) != keys:
        raise _Malformed
    return obj


def _table_time(value) -> time | None:
    if value is None:
        return None
    if type(value) is not str or _TABLE_TIME.fullmatch(value) is None:
        raise _Malformed
    parsed = _reply_time(value)
    if parsed is None:
        raise _Malformed
    return parsed


def _stamp(text) -> datetime:
    if type(text) is not str or _STAMP.fullmatch(text) is None:
        raise _Malformed
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise _Malformed from None


def _table_from_document(document) -> DuskTable:
    _keys(document, _TABLE_KEYS)
    if document["format"] != TABLE_FORMAT or document["note"] != NOTE or document["dataset_id"] != DATASET_ID:
        raise _Malformed
    if type(document["counties"]) is not list:
        raise _Malformed
    counties = []
    for raw in document["counties"]:
        _keys(raw, _COUNTY_KEYS)
        if type(raw["days"]) is not list:
            raise _Malformed
        days = []
        for item in raw["days"]:
            _keys(item, _DAY_KEYS)
            days.append(DuskDay(_real_date(item["date"]), _table_time(item["end_civil_twilight"])))
        counties.append(DuskCounty(raw["county_name"], tuple(days)))
    return DuskTable(_stamp(document["fetched_at"]), document["sha256"], tuple(counties))


def table_from_json(data: bytes) -> DuskTable:
    """Read a table written by `table_to_json`. The bytes must be strict UTF-8 JSON with exactly the
    keys of the format and values that pass every check of the table types; otherwise DuskError
    `not_json` or `structure`."""
    if type(data) is not bytes:
        raise TypeError("dusk: the table must be given as bytes")
    document, strict = None, True
    try:
        document = parse_strict_json(data)
    except ValueError:
        strict = False
    if not strict:
        raise DuskError("not_json")
    table, well_formed = None, True
    try:
        table = _table_from_document(document)
    except (_Malformed, TypeError, ValueError):
        well_formed = False
    if not well_formed:
        raise DuskError("structure")
    return table


def write_table(table: DuskTable, path) -> str:
    """Create the table file at the caller's `path` (its folder must exist); an existing file is an
    error (FileExistsError) and is left as it was. Returns the SHA-256 of the written bytes."""
    return write_text_once(path, table_to_json(table))


def read_table(path) -> DuskTable:
    """Read the table file at the caller's `path` (`table_from_json`)."""
    return table_from_json(Path(path).read_bytes())
