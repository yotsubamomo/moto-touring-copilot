"""Fixed tables of Plan Schema v0.2 (SPEC-CON v1, TB-1 to TB-7; SPEC-001 5.1 to 5.4 and 6).

Everything here is a constant. The tables are read-only mappings so that no caller can change a
reason code's result or guidance at run time. Lookup errors name the table, never the value that
was looked up (DD-CON-2).
"""
from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import NamedTuple


class FixedTableKeyError(KeyError):
    """A key that is not in a fixed table. The message names the table only; neither the message
    nor `args` contains any part of the key (DD-CON-2). It is a `KeyError`, so callers that catch
    `KeyError` or `LookupError` keep working."""


_MISSING = object()


class FixedTable(Mapping):
    """A read-only mapping for the fixed tables of this package.

    Lookups behave like a `dict` for present keys (`t[k]`, `t.get(k)`, `k in t`, iteration in table
    order). A missing key raises `FixedTableKeyError`, whose message is only the table's name;
    `MappingProxyType` would raise a `KeyError` that carries the key. There is no item assignment.
    """

    __slots__ = ("_name", "_data")

    def __init__(self, name: str, data: dict) -> None:
        self._name = name
        self._data = MappingProxyType(dict(data))

    def __getitem__(self, key):
        value = self._data.get(key, _MISSING)
        if value is _MISSING:
            raise FixedTableKeyError(f"the key is not in {self._name}")
        return value

    def get(self, key, default=None):
        return self._data.get(key, default)

    def __contains__(self, key) -> bool:
        return key in self._data

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"FixedTable({self._name})"

# ------------------------------------------------------------------ TB-1 (SPEC-001 5.1)

REASON_CLASSES = FixedTable("TB-1 REASON_CLASSES", {
    "NO_SOURCE": "沒有資料來源",
    "OUT_OF_COVERAGE": "超出涵蓋期間",
    "SOURCE_ERROR": "外部服務失敗",
    "MISSING_INPUT": "缺少必要輸入",
    "UPSTREAM_UNKNOWN": "上游結果為 UNKNOWN",
})

# ------------------------------------------------------------------ TB-2 (SPEC-001 5.2)


class ReasonCode(NamedTuple):
    """One row of SPEC-001 5.2: the rule, the result and the reason classes allowed with it.

    `reason_classes` is empty for PASS and FAIL; for UNKNOWN it is the set that the row allows."""

    rule_id: int
    result: str
    reason_classes: frozenset[str]


_NONE: frozenset[str] = frozenset()

# SPEC-001 5.2 in table order. `R3_AREA_UNMAPPED` (UNKNOWN, `NO_SOURCE`) is added by SPEC-WX WX-3
# (W-CON-WX) at its SPEC-001 5.2 position, after `R3_FORECAST_UNAVAILABLE`.
REASON_CODES = FixedTable("TB-2 REASON_CODES", {
    "R1_WITHIN_LIMIT": ReasonCode(1, "PASS", _NONE),
    "R1_OVER_LATEST_ARRIVAL": ReasonCode(1, "FAIL", _NONE),
    "R1_OVER_CIVIL_DUSK": ReasonCode(1, "FAIL", _NONE),
    "R1_DUSK_UNAVAILABLE": ReasonCode(1, "UNKNOWN", frozenset({"SOURCE_ERROR", "NO_SOURCE"})),
    "R1_ETA_UNKNOWN": ReasonCode(1, "UNKNOWN", frozenset({"UPSTREAM_UNKNOWN"})),
    "R2_FUEL_OK": ReasonCode(2, "PASS", _NONE),
    "R2_BELOW_RESERVE": ReasonCode(2, "FAIL", _NONE),
    "R2_STATION_CLOSED": ReasonCode(2, "FAIL", _NONE),
    "R2_STATION_HOURS_UNKNOWN": ReasonCode(2, "UNKNOWN", frozenset({"NO_SOURCE"})),
    "R2_PROFILE_INCOMPLETE": ReasonCode(2, "UNKNOWN", frozenset({"MISSING_INPUT"})),
    "R2_ETA_UNKNOWN": ReasonCode(2, "UNKNOWN", frozenset({"UPSTREAM_UNKNOWN"})),
    "R3_NO_ALERT_IN_RANGE": ReasonCode(3, "PASS", _NONE),
    "R3_ALERT_IN_RANGE": ReasonCode(3, "FAIL", _NONE),
    "R3_OUT_OF_COVERAGE": ReasonCode(3, "UNKNOWN", frozenset({"OUT_OF_COVERAGE"})),
    "R3_FORECAST_UNAVAILABLE": ReasonCode(3, "UNKNOWN", frozenset({"SOURCE_ERROR"})),
    "R3_AREA_UNMAPPED": ReasonCode(3, "UNKNOWN", frozenset({"NO_SOURCE"})),
    "R3_ETA_UNKNOWN": ReasonCode(3, "UNKNOWN", frozenset({"UPSTREAM_UNKNOWN"})),
    "R4_NO_EVENT": ReasonCode(4, "PASS", _NONE),
    "R4_ROAD_EVENT": ReasonCode(4, "FAIL", _NONE),
    "R4_NO_SOURCE": ReasonCode(4, "UNKNOWN", frozenset({"NO_SOURCE"})),
    "R5_TRACEABLE": ReasonCode(5, "PASS", _NONE),
    "R5_UNTRACEABLE": ReasonCode(5, "FAIL", _NONE),
})


def reason_code_entry(reason_code: str) -> ReasonCode:
    """TB-2 lookup. A code that is not in the table is an error."""
    if not isinstance(reason_code, str) or reason_code not in REASON_CODES:
        raise ValueError("reason_code is not in TB-2")
    return REASON_CODES[reason_code]


# ------------------------------------------------------------------ TB-3 (SPEC-001 5.3)

_GUIDE_DUSK = "查詢當日的民用暮光終時間，確認保守抵達時間在天黑之前。"
_GUIDE_STATION = "出發前確認這個加油站當天的營業時間，或先在起點加滿。"
_GUIDE_PROFILE = "在 Rider Profile 補上油箱容量與平均油耗後重新規劃。"
_GUIDE_FORECAST = "出發前查看氣象署的最新預報，確認抵達時段的降雨機率。"
_GUIDE_ROAD = "出發前到公路主管機關的路況資訊，確認沿線有沒有封閉或管制。"
_GUIDE_ETA = "系統無法估計抵達時間，這條規則無法判定。請自行估計騎乘時間後再決定是否出發。"

# (rule_id, reason_class) -> text, one entry per (rule, class) pair listed in SPEC-001 5.3.
GUIDANCE = FixedTable("TB-3 GUIDANCE", {
    (1, "SOURCE_ERROR"): _GUIDE_DUSK,
    (1, "NO_SOURCE"): _GUIDE_DUSK,
    (2, "NO_SOURCE"): _GUIDE_STATION,
    (2, "MISSING_INPUT"): _GUIDE_PROFILE,
    (3, "OUT_OF_COVERAGE"): _GUIDE_FORECAST,
    (3, "SOURCE_ERROR"): _GUIDE_FORECAST,
    (3, "NO_SOURCE"): _GUIDE_FORECAST,
    (4, "NO_SOURCE"): _GUIDE_ROAD,
    (1, "UPSTREAM_UNKNOWN"): _GUIDE_ETA,
    (2, "UPSTREAM_UNKNOWN"): _GUIDE_ETA,
    (3, "UPSTREAM_UNKNOWN"): _GUIDE_ETA,
})

# Appended by the interface after each guidance; it is not part of `manual_check_guidance`.
MANUAL_CHECK_SUFFIX = "自行確認不會把這條規則改為 PASS。"


def guidance(rule_id: int, reason_class: str) -> str:
    """TB-3: the fixed manual-check guidance for (rule, reason class). Any other pair is an error."""
    if type(rule_id) is not int or not isinstance(reason_class, str):
        raise TypeError("guidance takes an int rule_id and a str reason_class")
    key = (rule_id, reason_class)
    if key not in GUIDANCE:
        raise ValueError("(rule_id, reason_class) is not in TB-3")
    return GUIDANCE[key]


# ------------------------------------------------------------------ TB-4 (SPEC-001 6)

# source_type -> the one time field that must have a value (None: every time field is null).
SOURCE_TYPES = FixedTable("TB-4 SOURCE_TYPES", {
    "live_api": "fetched_at",
    "snapshot": "snapshot_at",
    "simulated": None,
    "local_derived": "built_at",
    "local_config": None,
})
SOURCE_TIME_FIELDS = ("fetched_at", "snapshot_at", "built_at")
# `local_config` has no time field and `version` is required.
VERSION_REQUIRED_SOURCE_TYPES = frozenset({"local_config"})

# ------------------------------------------------------------------ TB-5 (SPEC-001 6)

# SPEC-001 6 in table order. `EV-AREA` (the township boundary file, SPEC-001 7.13 item 7) is added by
# SPEC-WX WX-3 (W-CON-WX).
EVIDENCE_IDS = ("EV-ETA", "EV-ROUTE", "EV-PROFILE", "EV-DUSK", "EV-FORECAST", "EV-AREA",
                "EV-STATION", "EV-ROAD")
# `^EV-[A-Z0-9-]+$`; `(?!\n)` keeps Python's `$` from accepting a trailing newline, as in
# contracts/schemas.py.
EVIDENCE_ID_PATTERN = r"^EV-[A-Z0-9-]+$(?!\n)"

# ------------------------------------------------------------------ SPEC-001 4.8: pop_class

# WeatherSegment `pop_class` by `pop_pct` (SPEC-001 4.8): (class, lowest pct, highest pct), in order.
# `HIGH_ALERT` is this project's own "high rain probability reminder" class; it is not an official
# weather warning of the Central Weather Administration.
POP_CLASS_BANDS = (("LOW", 0, 39), ("MEDIUM", 40, 69), ("HIGH_ALERT", 70, 100))
POP_CLASSES = tuple(band[0] for band in POP_CLASS_BANDS)


def pop_class_of(pop_pct: int) -> str:
    """SPEC-001 4.8: the `pop_class` of an int `pop_pct` from 0 to 100. Anything else (None, a bool,
    a float, a value outside 0 to 100) is an error: a missing rain probability has no class and is
    never taken as LOW (NFR4)."""
    if type(pop_pct) is not int:
        raise TypeError("pop_class_of takes an int pop_pct")
    for name, low, high in POP_CLASS_BANDS:
        if low <= pop_pct <= high:
            return name
    raise ValueError("pop_pct must be 0 to 100")


# ------------------------------------------------------------------ TB-6 (DESIGN 4.2; U-5)

DEADLINE_LABELS = FixedTable("TB-6 DEADLINE_LABELS", {
    "round_trip": "最晚回到出發點時間",
    "one_way": "最晚抵達終點時間",
})
TRIP_TYPE_LABELS = FixedTable("TB-6 TRIP_TYPE_LABELS", {
    "one_way": "單向",
    "round_trip": "來回",
})
CATEGORY_NAMES = FixedTable("TB-6 CATEGORY_NAMES", {
    "C1": "低曲率（直路與緩彎）",
    "C2": "中曲率（一般彎道）",
    "C3": "高曲率（連續彎道）",
})
CHECKPOINT_KIND_LABELS = FixedTable("TB-6 CHECKPOINT_KIND_LABELS", {
    "start": "起點",
    "end": "終點",
    "turnaround": "折返點",
    "fuel_station": "加油站",
    "waypoint": "途經點",
})

# ------------------------------------------------------------------ TB-7 (SPEC-001 5.4)

PLAN_SCHEMA_VERSION = "0.2"
CANDIDATE_STEP_MIN = 15
MAX_REPLANS = 2
