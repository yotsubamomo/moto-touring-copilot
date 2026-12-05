"""Forecast snapshot and query: the rain probability of the CWA forecasts (SPEC-SRC v2 SRC-4, section
12.3; DD-SRC-5, DD-SRC-6, CL-SRC-2; SPEC-001 7.13 items 2, 4, 5; SRC-8, section 13 CL-SRC-19 (2): the
township datasets; SRC-9, section 13 CL-SRC-25 (2), (3): a shorter first period per location).

**Level (DD-SRC-5).** Every snapshot carries a `level`, `county` or `township`, fixed by the closed
table `DATASETS` (dataset id -> level, rain probability element, period length). `F-D0047-089`
(3-hour periods) and `F-D0047-091` (12-hour periods) are **county** forecasts. A county snapshot can
be read and queried, but it is NOT the township forecast that rule 3 needs (DESIGN.md 4.2, SPEC-001
7.13, P-4): `ForecastSnapshot.for_rule3` is False for it, and W-VAL-R3 and W-CON-WX
use only `township` snapshots. The 44 **township** datasets are those of CL-SRC-19 (2) (the table of
the W-SRC-APIDOC worklog, section 3.3): one pair for each of the 22 counties, `F-D0047-001` to
`F-D0047-087` with odd numbers, the 3-day one (3-hour periods, `3小時降雨機率`) at 001, 005, ..., 085
and the 1-week one (12-hour periods, `12小時降雨機率`) at 003, 007, ..., 087. Their replies are
assumed to have the structure of the county datasets (the same API document); W-SRC-PROBE-2 checks
the pair of 南投縣 (`F-D0047-021`, `F-D0047-023`), and a reply of any of them that does not fit is
refused by `parse_forecast` like any other. `F-D0047-093` (several counties at once by
`locationId`) is not in the table. A township snapshot is made only from township datasets.

**Parsing (`parse_forecast`).** The reply is strict UTF-8 JSON (`contracts.freeze_manifest.
parse_strict_json`: no BOM, no duplicate key, no NaN). The top-level `success` must be the string
`"true"` (CL-SRC-2): anything else, missing included, is the failure `unsuccessful`, never data.
The structure read is `records.Locations[].Location[]` with `LocationName`, `Geocode` (digits) and
`WeatherElement[]`; of the elements, only the one whose `ElementName` is the dataset's rain
probability element (`3小時降雨機率` or `12小時降雨機率`) is read (DD-SRC-6); every other element,
the time-point ones (`DataTime`) included, is not looked into beyond its `ElementName`. Each of its
`Time[]` entries has `StartTime`, `EndTime` (`YYYY-MM-DDThh:mm:ss+08:00`) and an `ElementValue`
list of one object holding `ProbabilityOfPrecipitation`. A value that is not an integer from 0 to
100 (a blank, `-`, a fraction, null, any other text) is kept as `None`: the period exists, its rain
probability is unknown, and it is never replaced by a default. Keys that are not needed are ignored.
Anything else wrong (a missing needed key, a wrong type, a time outside the format, a period length
outside the rule below, overlapping periods, two rain probability elements in a location, a
repeated geocode, no location at all) is the failure `structure`: the whole reply is refused and no
partial snapshot is returned. Every failure is a `ForecastError` whose `status` is
`FORECAST_UNAVAILABLE` (rule 3's `SOURCE_ERROR`, NFR4); its message is fixed text and never holds a
value of the reply.

**Period lengths (SRC-9, CL-SRC-25 (2), (3)).** In each location, the periods of a dataset are all
exactly the dataset's period length (3 or 12 hours), except that the **first** of them (the earliest)
may be shorter: its length must be more than 0, a whole number of hours, and it must end exactly at
the start of the second period (in a merged location, where the second period may have been dropped,
CL-SRC-28 (2): it must have a next period, which starts exactly at its end when it is of the same
dataset and does not overlap it when it is of the other dataset). Its `hours` is its actual length,
and its value is the rain
probability the forecast gives for that period, kept as it is: it is never rescaled by time and the
period is never stretched to the dataset's length. Any other short period, a period longer than the
dataset's length, and a short period that is the only period of its location (there is no second
period to check it against) are refused (`structure`). The rule is checked by the types
(`ForecastPeriod`: the length; `ForecastLocation`: the position), so a parsed reply, the result of
`merge` and a snapshot file read back are all checked by the same rule.

**Merging (`merge`, DD-SRC-6).** For one location, the time covered by the 3-hour dataset (from the
start of its first period to the end of its last) is taken from its periods only; outside it, the
12-hour periods are used. A 12-hour period that overlaps that span in any part is dropped whole, so
12-hour periods are used only after the 3-hour coverage ends (or before it begins). Periods are
never cut: every period keeps its own start, end and length. A gap left by a dropped period is not
covered (`OUT_OF_COVERAGE`), not filled. A shorter first 12-hour period inside (or overlapping) the
3-hour coverage is dropped like any other. A shorter first 12-hour period that lies wholly before the
3-hour coverage is kept with its actual start and end even when the period after it is dropped
(CL-SRC-28): its next period in the merged location is then a 3-hour one, which it must not overlap;
a gap between them is not covered (`OUT_OF_COVERAGE`), not filled.

**Query (`pop_for`, SPEC-001 7.13 items 2, 4, 5).** The window is the closed interval
[`window_start`, `window_end`] (the arrival window [`arrival_typ`, `arrival_safe`]); a period is the
half-open interval [start, end). Every period of every listed location that overlaps the window is
used, and `pop_max` is the highest value among them. The result is `None` with a status when:
- a listed location is not in the snapshot: `AREA_UNMAPPED`;
- some part of the window is not covered by a listed location's periods: `OUT_OF_COVERAGE`;
- a period used has no value: `FORECAST_UNAVAILABLE`;
but only when no used value is >= `HIGH_POP_PCT` (70). When one is, the result is that highest value
with status `OK`, whatever else is missing: rule 3 gives FAIL priority (SD-11) and W-VAL-R3 decides
it. With several reasons at once, the status is the first of `FORECAST_UNAVAILABLE`,
`OUT_OF_COVERAGE`, `AREA_UNMAPPED` (the order of SPEC-001's rule 3 reason codes). The 70 threshold is
this project's own rule 3 policy on the forecast's rain probability; it is not an official CWA
warning, and a rain probability is the value of a whole forecast period, not a forecast for the
moment of arrival.

**Snapshot file.** `snapshot_to_json` gives a strict JSON text (sorted keys, LF, final newline) with
`format`, `note`, `level`, `sources` (each `dataset_id`, `element`, `resolution_h`, `snapshot_at`
and the rule-B SHA-256 of the raw reply) and `locations` (each `geocode`, `name` and the periods with
`start`, `end`, `hours`, `pop`, `dataset_id`). `snapshot_from_json` reads it back with every check
of the types below; `write_snapshot` creates the file at the caller's path once and never
overwrites; `read_snapshot` reads the caller's path.

No network, no environment variable, no log, no print; the only file written is the caller's
snapshot path. Imports: the standard library and `moto_copilot.contracts.freeze_manifest`
(`parse_strict_json`, `rule_b_sha256`, `write_text_once`). This module is not imported by
`sources/__init__.py` (DD-SRC-2).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256, write_text_once

__all__ = [
    "DATASETS",
    "FAILURE_REASONS",
    "HIGH_POP_PCT",
    "LEVELS",
    "STATUSES",
    "ForecastError",
    "ForecastLocation",
    "ForecastPeriod",
    "ForecastSnapshot",
    "ForecastSource",
    "PopResult",
    "merge",
    "parse_forecast",
    "pop_for",
    "read_snapshot",
    "snapshot_from_json",
    "snapshot_to_json",
    "write_snapshot",
]

LEVELS = ("county", "township")
# DD-SRC-5 / DD-SRC-10: dataset id -> (level, rain probability element, period length in hours).
# SRC-8 (CL-SRC-19 (2)): the 44 township ids, a 3-day and a 1-week id for each county (W-SRC-APIDOC
# worklog, section 3.3), in the order of the ids.
DATASETS = {
    "F-D0047-089": ("county", "3小時降雨機率", 3),
    "F-D0047-091": ("county", "12小時降雨機率", 12),
    "F-D0047-001": ("township", "3小時降雨機率", 3),    # 宜蘭縣, 3 days
    "F-D0047-003": ("township", "12小時降雨機率", 12),  # 宜蘭縣, 1 week
    "F-D0047-005": ("township", "3小時降雨機率", 3),    # 桃園市
    "F-D0047-007": ("township", "12小時降雨機率", 12),
    "F-D0047-009": ("township", "3小時降雨機率", 3),    # 新竹縣
    "F-D0047-011": ("township", "12小時降雨機率", 12),
    "F-D0047-013": ("township", "3小時降雨機率", 3),    # 苗栗縣
    "F-D0047-015": ("township", "12小時降雨機率", 12),
    "F-D0047-017": ("township", "3小時降雨機率", 3),    # 彰化縣
    "F-D0047-019": ("township", "12小時降雨機率", 12),
    "F-D0047-021": ("township", "3小時降雨機率", 3),    # 南投縣
    "F-D0047-023": ("township", "12小時降雨機率", 12),
    "F-D0047-025": ("township", "3小時降雨機率", 3),    # 雲林縣
    "F-D0047-027": ("township", "12小時降雨機率", 12),
    "F-D0047-029": ("township", "3小時降雨機率", 3),    # 嘉義縣
    "F-D0047-031": ("township", "12小時降雨機率", 12),
    "F-D0047-033": ("township", "3小時降雨機率", 3),    # 屏東縣
    "F-D0047-035": ("township", "12小時降雨機率", 12),
    "F-D0047-037": ("township", "3小時降雨機率", 3),    # 臺東縣
    "F-D0047-039": ("township", "12小時降雨機率", 12),
    "F-D0047-041": ("township", "3小時降雨機率", 3),    # 花蓮縣
    "F-D0047-043": ("township", "12小時降雨機率", 12),
    "F-D0047-045": ("township", "3小時降雨機率", 3),    # 澎湖縣
    "F-D0047-047": ("township", "12小時降雨機率", 12),
    "F-D0047-049": ("township", "3小時降雨機率", 3),    # 基隆市
    "F-D0047-051": ("township", "12小時降雨機率", 12),
    "F-D0047-053": ("township", "3小時降雨機率", 3),    # 新竹市
    "F-D0047-055": ("township", "12小時降雨機率", 12),
    "F-D0047-057": ("township", "3小時降雨機率", 3),    # 嘉義市
    "F-D0047-059": ("township", "12小時降雨機率", 12),
    "F-D0047-061": ("township", "3小時降雨機率", 3),    # 臺北市
    "F-D0047-063": ("township", "12小時降雨機率", 12),
    "F-D0047-065": ("township", "3小時降雨機率", 3),    # 高雄市
    "F-D0047-067": ("township", "12小時降雨機率", 12),
    "F-D0047-069": ("township", "3小時降雨機率", 3),    # 新北市
    "F-D0047-071": ("township", "12小時降雨機率", 12),
    "F-D0047-073": ("township", "3小時降雨機率", 3),    # 臺中市
    "F-D0047-075": ("township", "12小時降雨機率", 12),
    "F-D0047-077": ("township", "3小時降雨機率", 3),    # 臺南市
    "F-D0047-079": ("township", "12小時降雨機率", 12),
    "F-D0047-081": ("township", "3小時降雨機率", 3),    # 連江縣
    "F-D0047-083": ("township", "12小時降雨機率", 12),
    "F-D0047-085": ("township", "3小時降雨機率", 3),    # 金門縣
    "F-D0047-087": ("township", "12小時降雨機率", 12),
}
SHORT_HOURS = 3
LONG_HOURS = 12
VALUE_KEY = "ProbabilityOfPrecipitation"
HIGH_POP_PCT = 70  # rule 3's own threshold (this project's policy), not an official warning

STATUSES = ("OK", "FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED")
_MISSING_ORDER = ("FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED")

FAILURE_REASONS = ("unknown_dataset", "not_json", "unsuccessful", "structure")
_FAILURE_MESSAGES = {
    "unknown_dataset": "the dataset id is not in the closed forecast dataset table",
    "not_json": "the forecast is not strict UTF-8 JSON",
    "unsuccessful": "the forecast reply does not say success true",
    "structure": "the forecast does not have the expected structure",
}

SNAPSHOT_FORMAT = "moto-forecast-snapshot/1"
NOTE = ("降雨機率是氣象署預報中整個預報時段的數值，不是抵達那一刻的預報；降雨機率 ≥70% 的規則是本專案"
        "規則 3 自訂的策略，不是官方警特報。level 為 county 的快照是縣市層級的預報，不是規則 3 的鄉鎮預報。")

TAIPEI = timezone(timedelta(hours=8))
_HOUR = timedelta(hours=1)
_PERIOD_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+08:00")
_STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{6})?\+08:00")
_GEOCODE = re.compile(r"[0-9]{1,32}")
_POP_TEXT = re.compile(r"0|[1-9][0-9]?|100")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")

_SNAPSHOT_KEYS = frozenset({"format", "note", "level", "sources", "locations"})
_SOURCE_KEYS = frozenset({"dataset_id", "element", "resolution_h", "snapshot_at", "sha256"})
_LOCATION_KEYS = frozenset({"geocode", "name", "periods"})
_PERIOD_KEYS = frozenset({"start", "end", "hours", "pop", "dataset_id"})


class ForecastError(ValueError):
    """A forecast that cannot be used: rule 3's `FORECAST_UNAVAILABLE` (NFR4). Only the reason is
    kept; the message is fixed text per reason and holds no value of the input."""

    status = "FORECAST_UNAVAILABLE"

    def __init__(self, reason: str) -> None:
        if reason not in FAILURE_REASONS:
            raise ValueError("forecast: the failure reason is not one of FAILURE_REASONS")
        self.reason = reason
        super().__init__(f"forecast: {_FAILURE_MESSAGES[reason]}")


class _Malformed(Exception):
    """Internal: the input breaks the expected structure. Turned into ForecastError('structure')
    outside any except block, so the raised error has no chained exception."""


def _is_taipei(value) -> bool:
    return type(value) is datetime and value.utcoffset() == timedelta(hours=8)


def _is_pop(value) -> bool:
    return value is None or (type(value) is int and 0 <= value <= 100)


# ================================================================ the snapshot types

@dataclass(frozen=True, slots=True)
class ForecastPeriod:
    """One forecast period [start, end) of the rain probability element (DD-SRC-6: its start, end
    and length are kept). `pop` is an int from 0 to 100, or None when the forecast has no value for
    it. `dataset_id` is the dataset it came from. Its length is a whole number of hours from 1 to
    that dataset's period length; a length below the dataset's is allowed only for the first period
    of the dataset in a location (SRC-9, CL-SRC-25 (2); checked by `ForecastLocation`). `hours` is
    the actual length."""

    start: datetime
    end: datetime
    pop: int | None
    dataset_id: str

    def __post_init__(self) -> None:
        if not (_is_taipei(self.start) and _is_taipei(self.end)):
            raise TypeError("forecast: ForecastPeriod start and end must be datetimes in +08:00")
        if type(self.dataset_id) is not str or self.dataset_id not in DATASETS:
            raise ValueError("forecast: ForecastPeriod.dataset_id is not in DATASETS")
        length = self.end - self.start
        if (length <= timedelta(0) or length % _HOUR != timedelta(0)
                or length > timedelta(hours=DATASETS[self.dataset_id][2])):
            raise ValueError("forecast: ForecastPeriod length must be whole hours from 1 to the period length "
                             "of its dataset")
        if not _is_pop(self.pop):
            raise ValueError("forecast: ForecastPeriod.pop must be an int from 0 to 100 or None")

    @property
    def hours(self) -> int:
        """The actual length in hours (SRC-9: the first period of a location may be shorter than
        the dataset's period length)."""
        return (self.end - self.start) // _HOUR


def _is_full(period: ForecastPeriod) -> bool:
    """The period is exactly its dataset's period length."""
    return period.end - period.start == timedelta(hours=DATASETS[period.dataset_id][2])


def _check_lengths(periods: tuple[ForecastPeriod, ...]) -> None:
    """SRC-9 (CL-SRC-25 (2), CL-SRC-28 (2), CL-SRC-29): `periods` are one location's periods in time
    order. A period shorter than its dataset's length must be the earliest period of that dataset in
    the location, and it must have a next period in time order (of any dataset): a next period of the
    same dataset must start exactly at its end; a next period of another dataset must not overlap it.
    A short period with no next period is refused. Raises ValueError otherwise."""
    for dataset_id in dict.fromkeys(p.dataset_id for p in periods):
        own = [p for p in periods if p.dataset_id == dataset_id]
        if not all(_is_full(p) for p in own[1:]):
            raise ValueError("forecast: only the first period of a dataset in a location may be shorter")
        first = own[0]
        if _is_full(first):
            continue
        index = next(k for k, p in enumerate(periods) if p is first)
        if index == len(periods) - 1:
            raise ValueError("forecast: a shorter period must have a next period")
        after = periods[index + 1]
        if after.dataset_id == first.dataset_id:
            if after.start != first.end:
                raise ValueError("forecast: a shorter first period must end at the start of the second period")
        elif after.start < first.end:
            raise ValueError("forecast: a shorter period must not overlap the next period")


def _overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    """Two half-open intervals [a_start, a_end) and [b_start, b_end) share an instant."""
    return a_start < b_end and b_start < a_end


@dataclass(frozen=True, slots=True)
class ForecastLocation:
    """One forecast location: its `geocode` (digits), its `name` as the forecast writes it, and its
    periods in time order, none overlapping another, with the period lengths of SRC-9 (only the
    first period of each dataset may be shorter, and it must have a next period: of the same dataset
    starting at its end, or of the other dataset not overlapping it; CL-SRC-28)."""

    geocode: str
    name: str
    periods: tuple[ForecastPeriod, ...]

    def __post_init__(self) -> None:
        if type(self.geocode) is not str or _GEOCODE.fullmatch(self.geocode) is None:
            raise ValueError("forecast: ForecastLocation.geocode must be 1 to 32 digits")
        if type(self.name) is not str or not self.name or _CONTROL.search(self.name):
            raise ValueError("forecast: ForecastLocation.name must be a non-empty text without control characters")
        if type(self.periods) is not tuple or not all(type(p) is ForecastPeriod for p in self.periods):
            raise TypeError("forecast: ForecastLocation.periods must be a tuple of ForecastPeriod")
        for before, after in zip(self.periods, self.periods[1:]):
            if after.start < before.end:
                raise ValueError("forecast: ForecastLocation periods must be in time order without overlap")
        _check_lengths(self.periods)


@dataclass(frozen=True, slots=True)
class ForecastSource:
    """One CWA reply a snapshot was made from: the dataset, the time it was fetched (`snapshot_at`,
    +08:00) and the rule-B SHA-256 of its raw bytes."""

    dataset_id: str
    snapshot_at: datetime
    sha256: str

    def __post_init__(self) -> None:
        if type(self.dataset_id) is not str or self.dataset_id not in DATASETS:
            raise ValueError("forecast: ForecastSource.dataset_id is not in DATASETS")
        if not _is_taipei(self.snapshot_at):
            raise TypeError("forecast: ForecastSource.snapshot_at must be a datetime in +08:00")
        if type(self.sha256) is not str or _SHA256.fullmatch(self.sha256) is None:
            raise ValueError("forecast: ForecastSource.sha256 must be 64 lowercase hexadecimal digits")

    @property
    def level(self) -> str:
        return DATASETS[self.dataset_id][0]

    @property
    def element(self) -> str:
        return DATASETS[self.dataset_id][1]

    @property
    def hours(self) -> int:
        return DATASETS[self.dataset_id][2]


def _span(periods: tuple[ForecastPeriod, ...]) -> tuple[datetime, datetime] | None:
    return (periods[0].start, periods[-1].end) if periods else None


@dataclass(frozen=True, slots=True)
class ForecastSnapshot:
    """The rain probability of one forecast (one source) or of a 3-hour and a 12-hour forecast merged
    (two sources, short first). `level` is the level of every source (DD-SRC-5). **A `county`
    snapshot is not rule 3's township forecast**: `for_rule3` is True only for `township`."""

    level: str
    sources: tuple[ForecastSource, ...]
    locations: tuple[ForecastLocation, ...]

    def __post_init__(self) -> None:
        if type(self.level) is not str or self.level not in LEVELS:
            raise ValueError("forecast: ForecastSnapshot.level must be county or township")
        if (type(self.sources) is not tuple or not 1 <= len(self.sources) <= 2
                or not all(type(s) is ForecastSource for s in self.sources)):
            raise TypeError("forecast: ForecastSnapshot.sources must be a tuple of one or two ForecastSource")
        if any(s.level != self.level for s in self.sources):
            raise ValueError("forecast: every source of a snapshot must have the snapshot's level")
        if len(self.sources) == 2 and (self.sources[0].hours, self.sources[1].hours) != (SHORT_HOURS, LONG_HOURS):
            raise ValueError("forecast: a merged snapshot has a 3-hour source and then a 12-hour source")
        if (type(self.locations) is not tuple or not self.locations
                or not all(type(x) is ForecastLocation for x in self.locations)):
            raise TypeError("forecast: ForecastSnapshot.locations must be a non-empty tuple of ForecastLocation")
        if len({x.geocode for x in self.locations}) != len(self.locations):
            raise ValueError("forecast: two locations of a snapshot have the same geocode")
        ids = {s.dataset_id for s in self.sources}
        for location in self.locations:
            if any(p.dataset_id not in ids for p in location.periods):
                raise ValueError("forecast: a period comes from a dataset that is not a source of the snapshot")
            if len(self.sources) == 2:
                short = tuple(p for p in location.periods if p.dataset_id == self.sources[0].dataset_id)
                span = _span(short)
                if span is not None and any(_overlaps(p.start, p.end, *span) for p in location.periods
                                            if p.dataset_id == self.sources[1].dataset_id):
                    raise ValueError("forecast: a 12-hour period overlaps the 3-hour coverage (DD-SRC-6)")

    @property
    def for_rule3(self) -> bool:
        """DD-SRC-5: only a township snapshot may feed rule 3."""
        return self.level == "township"

    def location(self, geocode: str) -> ForecastLocation | None:
        for candidate in self.locations:
            if candidate.geocode == geocode:
                return candidate
        return None


# ================================================================ parsing a CWA reply

def _get(obj, key: str, kind: type):
    if type(obj) is not dict or key not in obj or type(obj[key]) is not kind:
        raise _Malformed
    return obj[key]


def _period_time(text: str) -> datetime:
    if _PERIOD_TIME.fullmatch(text) is None:
        raise _Malformed
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise _Malformed from None


def _pop_value(value) -> int | None:
    """0 to 100 as an int; anything else is None (the period has no value; never a default)."""
    if type(value) is int:
        return value if 0 <= value <= 100 else None
    if type(value) is str and _POP_TEXT.fullmatch(value) is not None:
        return int(value)
    return None


def _location(raw, dataset_id: str) -> ForecastLocation:
    element = DATASETS[dataset_id][1]
    name = _get(raw, "LocationName", str)
    geocode = _get(raw, "Geocode", str)
    elements = _get(raw, "WeatherElement", list)
    found = [e for e in elements if _get(e, "ElementName", str) == element]
    if len(found) != 1:
        raise _Malformed
    periods = []
    for entry in _get(found[0], "Time", list):
        start = _period_time(_get(entry, "StartTime", str))
        end = _period_time(_get(entry, "EndTime", str))
        values = _get(entry, "ElementValue", list)
        if len(values) != 1 or type(values[0]) is not dict or VALUE_KEY not in values[0]:
            raise _Malformed
        try:
            periods.append(ForecastPeriod(start, end, _pop_value(values[0][VALUE_KEY]), dataset_id))
        except (TypeError, ValueError):
            raise _Malformed from None
    periods.sort(key=lambda p: p.start)
    try:
        return ForecastLocation(geocode, name, tuple(periods))
    except (TypeError, ValueError):
        raise _Malformed from None


def _locations(parsed: dict, dataset_id: str) -> tuple[ForecastLocation, ...]:
    groups = _get(_get(parsed, "records", dict), "Locations", list)
    locations = []
    for group in groups:
        for raw in _get(group, "Location", list):
            locations.append(_location(raw, dataset_id))
    if not locations or len({x.geocode for x in locations}) != len(locations):
        raise _Malformed
    return tuple(locations)


def parse_forecast(response_bytes: bytes, *, dataset_id: str, fetched_at: datetime) -> ForecastSnapshot:
    """The rain probability snapshot of one CWA forecast reply (the raw bytes of a `CwaResponse`).

    `dataset_id` must be in `DATASETS` (otherwise ForecastError `unknown_dataset`); `fetched_at` is
    the time the reply was received, in +08:00 (it becomes `snapshot_at`). Raises TypeError for an
    argument of the wrong type, and ForecastError `not_json`, `unsuccessful` or `structure` for a
    reply that cannot be used (status `FORECAST_UNAVAILABLE`); no partial snapshot is ever returned."""
    if type(response_bytes) is not bytes:
        raise TypeError("forecast: the reply must be given as bytes")
    if type(dataset_id) is not str:
        raise TypeError("forecast: dataset_id must be a str")
    if not _is_taipei(fetched_at):
        raise TypeError("forecast: fetched_at must be a datetime in +08:00")
    if dataset_id not in DATASETS:
        raise ForecastError("unknown_dataset")
    parsed, strict = None, True
    try:
        parsed = parse_strict_json(response_bytes)
    except ValueError:
        strict = False
    if not strict:
        raise ForecastError("not_json")
    if type(parsed) is not dict:
        raise ForecastError("structure")
    success = parsed.get("success")
    if type(success) is not str or success != "true":
        raise ForecastError("unsuccessful")
    locations, well_formed = None, True
    try:
        locations = _locations(parsed, dataset_id)
    except _Malformed:
        well_formed = False
    if not well_formed:
        raise ForecastError("structure")
    source = ForecastSource(dataset_id, fetched_at, rule_b_sha256(response_bytes))
    return ForecastSnapshot(DATASETS[dataset_id][0], (source,), locations)


# ================================================================ merging (DD-SRC-6)

def merge(short: ForecastSnapshot, long: ForecastSnapshot) -> ForecastSnapshot:
    """DD-SRC-6: the 3-hour snapshot `short` and the 12-hour snapshot `long` of the same level, each
    from one reply, merged per location. Inside a location's 3-hour coverage only the 3-hour periods
    are used; a 12-hour period that overlaps it is dropped whole; outside it the 12-hour periods are
    used. A location in only one of them keeps its periods. Raises TypeError or ValueError when the
    two do not fit (wrong period lengths, levels that differ, a geocode with two different names). A
    kept shorter first 12-hour period stays with its actual start and end (CL-SRC-28)."""
    if type(short) is not ForecastSnapshot or type(long) is not ForecastSnapshot:
        raise TypeError("forecast: merge takes two ForecastSnapshot")
    if len(short.sources) != 1 or short.sources[0].hours != SHORT_HOURS:
        raise ValueError("forecast: merge needs a 3-hour snapshot of one reply as short")
    if len(long.sources) != 1 or long.sources[0].hours != LONG_HOURS:
        raise ValueError("forecast: merge needs a 12-hour snapshot of one reply as long")
    if short.level != long.level:
        raise ValueError("forecast: merge needs two snapshots of the same level")
    long_by_code = {x.geocode: x for x in long.locations}
    merged = []
    for location in short.locations:
        other = long_by_code.get(location.geocode)
        if other is None:
            merged.append(location)
            continue
        if other.name != location.name:
            raise ValueError("forecast: one geocode has two different names in the two snapshots")
        span = _span(location.periods)
        kept = [p for p in other.periods if span is None or not _overlaps(p.start, p.end, *span)]
        periods = tuple(sorted(location.periods + tuple(kept), key=lambda p: p.start))
        merged.append(ForecastLocation(location.geocode, location.name, periods))
    short_codes = {x.geocode for x in short.locations}
    merged.extend(x for x in long.locations if x.geocode not in short_codes)
    return ForecastSnapshot(short.level, (short.sources[0], long.sources[0]), tuple(merged))


# ================================================================ the query

@dataclass(frozen=True, slots=True)
class PopResult:
    """The answer of `pop_for`. `pop_max` is an int when `status` is `OK` and None otherwise.
    `periods` holds every (geocode, period) of the listed locations that overlaps the window, in the
    order of the listed geocodes and then of time, whatever the status."""

    pop_max: int | None
    status: str
    periods: tuple[tuple[str, ForecastPeriod], ...]

    def __post_init__(self) -> None:
        if type(self.status) is not str or self.status not in STATUSES:
            raise ValueError("forecast: PopResult.status is not one of STATUSES")
        if self.status == "OK":
            if type(self.pop_max) is not int or not 0 <= self.pop_max <= 100:
                raise ValueError("forecast: PopResult.pop_max must be an int from 0 to 100 when OK")
        elif self.pop_max is not None:
            raise ValueError("forecast: PopResult.pop_max must be None unless the status is OK")
        if type(self.periods) is not tuple or not all(
                type(x) is tuple and len(x) == 2 and type(x[0]) is str and type(x[1]) is ForecastPeriod
                for x in self.periods):
            raise TypeError("forecast: PopResult.periods must be a tuple of (geocode, ForecastPeriod)")


def _covers(periods: tuple[ForecastPeriod, ...], window_start: datetime, window_end: datetime) -> bool:
    """Every instant of the closed window [window_start, window_end] is in some half-open period."""
    reached = window_start
    for period in periods:
        if period.end <= reached:
            continue
        if period.start > reached:
            return False
        reached = period.end
        if reached > window_end:
            return True
    return False


def _is_aware(value) -> bool:
    return type(value) is datetime and value.utcoffset() is not None


def pop_for(snapshot: ForecastSnapshot, geocodes: tuple[str, ...], window_start: datetime,
            window_end: datetime) -> PopResult:
    """The highest rain probability of the listed locations over the arrival window (SPEC-001 7.13
    items 2, 4, 5), or None with the reason (see the module description). `geocodes` is a non-empty
    tuple of distinct str; the window ends are aware datetimes with `window_start <= window_end`.
    Raises TypeError or ValueError for a wrong argument; never returns a default value."""
    if type(snapshot) is not ForecastSnapshot:
        raise TypeError("forecast: pop_for takes a ForecastSnapshot")
    if type(geocodes) is not tuple or not geocodes or not all(type(g) is str for g in geocodes):
        raise TypeError("forecast: geocodes must be a non-empty tuple of str")
    if len(set(geocodes)) != len(geocodes):
        raise ValueError("forecast: geocodes must not repeat")
    if not (_is_aware(window_start) and _is_aware(window_end)):
        raise TypeError("forecast: the window ends must be aware datetimes")
    if window_end < window_start:
        raise ValueError("forecast: the window must not end before it starts")
    missing: set[str] = set()
    used: list[tuple[str, ForecastPeriod]] = []
    for geocode in geocodes:
        location = snapshot.location(geocode)
        if location is None:
            missing.add("AREA_UNMAPPED")
            continue
        if not _covers(location.periods, window_start, window_end):
            missing.add("OUT_OF_COVERAGE")
        for period in location.periods:
            if period.start <= window_end and period.end > window_start:
                used.append((geocode, period))
                if period.pop is None:
                    missing.add("FORECAST_UNAVAILABLE")
    values = [p.pop for _, p in used if p.pop is not None]
    highest = max(values) if values else None
    if highest is not None and highest >= HIGH_POP_PCT:
        return PopResult(highest, "OK", tuple(used))
    for status in _MISSING_ORDER:
        if status in missing:
            return PopResult(None, status, tuple(used))
    return PopResult(highest, "OK", tuple(used))


# ================================================================ the snapshot file

def _snapshot_document(snapshot: ForecastSnapshot) -> dict:
    return {
        "format": SNAPSHOT_FORMAT,
        "note": NOTE,
        "level": snapshot.level,
        "sources": [{"dataset_id": s.dataset_id, "element": s.element, "resolution_h": s.hours,
                     "snapshot_at": s.snapshot_at.isoformat(), "sha256": s.sha256} for s in snapshot.sources],
        "locations": [{"geocode": x.geocode, "name": x.name,
                       "periods": [{"start": p.start.isoformat(), "end": p.end.isoformat(), "hours": p.hours,
                                    "pop": p.pop, "dataset_id": p.dataset_id} for p in x.periods]}
                      for x in snapshot.locations],
    }


def snapshot_to_json(snapshot: ForecastSnapshot) -> str:
    """The snapshot as strict JSON text: sorted keys, two-space indent, UTF-8 text, LF, final LF."""
    if type(snapshot) is not ForecastSnapshot:
        raise TypeError("forecast: snapshot_to_json takes a ForecastSnapshot")
    return json.dumps(_snapshot_document(snapshot), ensure_ascii=False, indent=2, sort_keys=True,
                      allow_nan=False) + "\n"


def _keys(obj, keys: frozenset) -> dict:
    if type(obj) is not dict or set(obj) != keys:
        raise _Malformed
    return obj


def _stamp(text, pattern: re.Pattern) -> datetime:
    if type(text) is not str or pattern.fullmatch(text) is None:
        raise _Malformed
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise _Malformed from None


def _snapshot_from_document(document) -> ForecastSnapshot:
    _keys(document, _SNAPSHOT_KEYS)
    if document["format"] != SNAPSHOT_FORMAT or document["note"] != NOTE:
        raise _Malformed
    if type(document["sources"]) is not list or type(document["locations"]) is not list:
        raise _Malformed
    sources = []
    for raw in document["sources"]:
        _keys(raw, _SOURCE_KEYS)
        dataset_id = raw["dataset_id"]
        if type(dataset_id) is not str or dataset_id not in DATASETS:
            raise _Malformed
        _, element, hours = DATASETS[dataset_id]
        if raw["element"] != element or type(raw["resolution_h"]) is not int or raw["resolution_h"] != hours:
            raise _Malformed
        sources.append(ForecastSource(dataset_id, _stamp(raw["snapshot_at"], _STAMP), raw["sha256"]))
    locations = []
    for raw in document["locations"]:
        _keys(raw, _LOCATION_KEYS)
        if type(raw["periods"]) is not list:
            raise _Malformed
        periods = []
        for item in raw["periods"]:
            _keys(item, _PERIOD_KEYS)
            period = ForecastPeriod(_stamp(item["start"], _PERIOD_TIME), _stamp(item["end"], _PERIOD_TIME),
                                    item["pop"], item["dataset_id"])
            if type(item["hours"]) is not int or item["hours"] != period.hours:
                raise _Malformed
            periods.append(period)
        locations.append(ForecastLocation(raw["geocode"], raw["name"], tuple(periods)))
    return ForecastSnapshot(document["level"], tuple(sources), tuple(locations))


def snapshot_from_json(data: bytes) -> ForecastSnapshot:
    """Read a snapshot written by `snapshot_to_json`. The bytes must be strict UTF-8 JSON with
    exactly the keys of the format and values that pass every check of the snapshot types (the
    levels and lengths of `DATASETS` and the SRC-9 period length rule included; each `hours` must be
    the period's actual length); otherwise ForecastError `not_json` or `structure`."""
    if type(data) is not bytes:
        raise TypeError("forecast: the snapshot must be given as bytes")
    document, strict = None, True
    try:
        document = parse_strict_json(data)
    except ValueError:
        strict = False
    if not strict:
        raise ForecastError("not_json")
    snapshot, well_formed = None, True
    try:
        snapshot = _snapshot_from_document(document)
    except (_Malformed, TypeError, ValueError):
        well_formed = False
    if not well_formed:
        raise ForecastError("structure")
    return snapshot


def write_snapshot(snapshot: ForecastSnapshot, path) -> str:
    """Create the snapshot file at the caller's `path` (its folder must exist); an existing file is
    an error (FileExistsError) and is left as it was. Returns the SHA-256 of the written bytes."""
    return write_text_once(path, snapshot_to_json(snapshot))


def read_snapshot(path) -> ForecastSnapshot:
    """Read the snapshot file at the caller's `path` (`snapshot_from_json`)."""
    return snapshot_from_json(Path(path).read_bytes())
