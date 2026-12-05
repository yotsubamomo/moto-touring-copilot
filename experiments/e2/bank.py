"""E2 question bank, answer key and frozen data formats (SPEC-E2 v2 BK-1 to BK-7, CL-E2-4; E2-2;
SPEC-WX v1 WX-5 scope (1): the BK-5 `weather`).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.3, the Ticket in
section 6.2 and the clarification CL-E2-4 in section 14); SPEC-E2 v2 adds section 6.5 (WX-5) of
`derivation-spec-wx.md`. This module defines the files of BK-1 and checks their structure;
it does not decide any expected result.

What it provides:

- Structure checks that return a list of violation messages (an empty list means the record
  conforms). Messages name the place (a field path with list positions) and the rule, never a
  value, so they carry no question text, station name, time or coordinate:
  `question_violations`, `bank_violations`, `answer_violations`, `answer_key_violations`,
  `pilot_violations`, `profile_violations`, `vocabulary_violations`, `bundle_violations`,
  `catalog_violations`, and the cross-file checks `bank_key_violations` (BK-3 with the key) and
  `bank_data_violations` / `pilot_data_violations` (BK-3's weather origin, BK-5, BK-6 with the
  frozen data).
- `counts` (the `counts` section of EM-4, computed from the bank and the key, never given by a
  caller) and `n_values` (`N_total`, `N_weather_real`, `N_weather_sim`).
- Readers (`read_bank`, `read_answer_key`, `read_pilot`, `read_profile`, `read_vocabulary`,
  `read_bundle`, `read_catalog`): each reads one file once, parses it with
  `contracts.freeze_manifest.parse_strict_json` (duplicate keys, non-finite numbers and a BOM are
  errors), checks the file name and the structure, and returns the content with its SHA-256 under
  the rule EM-8 fixes for that file (rule T for the tracked bank, key, Pilot, Profile and
  vocabulary files; rule B for the untracked data bundles and route catalogs). Any problem raises
  `BankFormatError`; nothing is returned on failure.
- `requires_refuel`: whether a question needs a refuel stop by the distance part of rule 2 (no
  refuel, so the fuel at the route end is the lowest), the condition under which BK-5 limits the
  opening hours of the route's stations.

The BK-5 `weather` (SPEC-WX WX-5 scope (1)): null (the bundle has no weather; the Runner's `run`
refuses such a bundle, RN-6) or `{origin, snapshot, segment_towns, forecast_evidence,
area_evidence}`: `snapshot` is the JSON object of SRC-4's serialized forecast snapshot
(`moto-forecast-snapshot/1`) and its `level` must be `township` (DD-WX-9, DD-SRC-5); `segment_towns`
is the JSON object of WX-1's `SegmentTowns` (`moto-segment-towns/1`); `forecast_evidence` is
`EV-FORECAST` and `area_evidence` is `EV-AREA` with `source_type` `snapshot` (CL-WX-10); `origin` is
`real` or `simulated`, a simulated forecast has a simulated `EV-FORECAST` and a real one a snapshot
(NFR5, SPEC-001 section 6). BK-3: a question's `weather_origin` must be its bundle's
`weather.origin`. Only the structure is checked here (keys, types, `level`, the format names, the
Evidence fields), with the standard library: the content is read and checked by the product readers
in the Runner (`sources.forecast`, `routes.towns`, `planner.rule3_provider`), which this module may
not import (DD-E2-5(1): the Oracle imports this module). The format names are kept as constants here;
a test compares them with the product's.

What it does not do (SPEC-E2 section 6.2 exclusions and DD-E2-5): it does not call `planner.guard`
or `planner.llm.privacy.outgoing_problem` on the question texts (E2-3's freeze script does), does
not decide OR-4 (time invariance) or OR-5 (expected states), does not run the OR-8 confirmation
cases (E2-4) and holds no real question. The inner structure of an `oracle_confirmation` case
belongs to the Oracle (E2-4): here a case is an object with a unique `case_id`, and no key of a
coordinate, track, path or file kind may appear anywhere in it (H-2).

Privacy (H-2). The tracked files (bank, key, Pilot, Profile, vocabulary) have closed key sets
with no coordinate, track, path or trip field; a file reference in the key is a bare file name.
The untracked data bundles hold the station list of FP-1, and the route catalogs hold contract 2
records; both carry coordinates by their contracts and stay out of git (BK-5, BK-6). None of the
checks here can tell whether a free text (`text`, `route_text`, a place name) describes a private
place; that check is the freeze script's.

Imports: the standard library and `moto_copilot.contracts` only (SPEC-E2 section 6.2; DD-E2-5(1)),
so the Oracle may import this module. No network, no GPX, no environment variable, no log.
"""
from __future__ import annotations

import datetime as dt
import math
import re
from collections.abc import Mapping
from fractions import Fraction
from pathlib import Path
from typing import Any, NamedTuple

from moto_copilot.contracts import validate_route_catalog
from moto_copilot.contracts.freeze_manifest import (
    is_valid_file_name,
    parse_strict_json,
    rule_b_sha256,
    rule_t_sha256,
)

# --- BK-2 questions ---------------------------------------------------------------------------
QUESTION_KEYS = ("question_id", "question_type", "route_id", "trip_type", "plan_date",
                 "earliest_departure", "latest_arrival", "start_fuel_pct", "scenario",
                 "weather_origin", "bundle_id", "text", "route_text")
QUESTION_TYPES = ("simulated_scenario",)        # v1: no real-trip question (DD-E2-3)
REAL_TRIP = "real_trip"
TRIP_TYPES = ("one_way", "round_trip")
SCENARIOS = ("closure", "control", "low_fuel", "short_daylight", "missing_dusk",
             "missing_station_hours", "missing_forecast", "rule3_alert")
WEATHER_ORIGINS = ("real", "simulated")
FREE_TEXT_MAX_CHARS = 1000
"""BK-3: `text` is A3's `free_text`; the same limit as `planner.form.FREE_TEXT_MAX_CHARS` (`len` of
the text as written). Kept as a constant here because this module may not import `planner`; a test
compares the two."""
MAX_WINDOW = dt.timedelta(hours=24)
"""The longest [`earliest_departure`, `latest_arrival`] window `planner.form.check_form` accepts."""

# --- BK-4 answers -----------------------------------------------------------------------------
ANSWER_KEYS = ("question_id", "expected_status", "expected_rules", "missing_items", "rule3_table",
               "town_record_ref", "freeway_check", "hand_values")
PLAN_STATUSES = ("FEASIBLE", "CONDITIONAL", "INFEASIBLE")
FEASIBLE_STATUSES = ("FEASIBLE", "CONDITIONAL")
RULE_IDS = ("1", "2", "3", "4")
RULE_RESULTS = ("PASS", "FAIL", "UNKNOWN")
MISSING_ITEMS = ("dusk", "station_hours", "forecast")   # `road_events` is not one (BK-4, BK-5)
HAND_VALUE_KEYS = ("safe_duration_s", "typ_duration_s", "safe_duration_norest_s",
                   "typ_duration_norest_s")             # CL-E2-4 (1) adds the two no-rest values
NO_REST_PAIRS = (("safe_duration_norest_s", "safe_duration_s"),
                 ("typ_duration_norest_s", "typ_duration_s"))
RULE3_TABLE_KEYS = ("segments", "forecast")
RULE3_SEGMENT_KEYS = ("seg_index", "cum_length_m", "after_turnaround", "towns", "town_null_reason",
                      "partially_unmapped")             # CL-E2-7 (b) adds partially_unmapped
TOWN_NULL_REASONS = ("outside_boundaries", "no_forecast_location")  # SPEC-001 7.13 item 3
FORECAST_PERIOD_KEYS = ("start", "end", "pop")
TOWN_RECORD_KEYS = ("file", "sha256", "manual_check")
MANUAL_CHECKS = ("consistent", "corrected")
FREEWAY_CHECK_KEYS = ("result", "method")
FREEWAY_RESULTS = ("no_freeway", "has_freeway", "unverifiable")
FREEWAY_ADOPTED = "no_freeway"                          # OR-7: the other results are not adopted
FREEWAY_METHODS = ("manual_road_name_list",)            # OR-7

# --- BK-1 files -------------------------------------------------------------------------------
BANK_KEYS = ("bank_id", "questions")
ANSWER_KEY_KEYS = ("key_id", "bank_id", "answers", "oracle_confirmation")
PILOT_KEYS = ("pilot_id", "questions", "answers")
PROFILE_KEYS = ("version", "tank_capacity_l", "consumption_l_per_100km", "reserve_pct",
                "refuel_duration_min", "default_break_interval_min", "default_break_duration_min",
                "start_anchor")                          # BK-7: the RiderProfile fields
VOCABULARY_KEYS = ("vocabulary_id", "options")
OPTION_KEYS = ("ref_id", "kind", "name", "aliases", "entries")  # PlaceOption (PD-VOC)
OPTION_KINDS = ("landmark", "road")
RESERVED_REF_ID = "turnaround"                          # CL-PLN-12

# --- BK-5 data bundles ------------------------------------------------------------------------
BUNDLE_KEYS = ("bundle_id", "dusk", "stations", "road_events", "weather")
WEATHER_KEYS = ("origin", "snapshot", "segment_towns", "forecast_evidence", "area_evidence")  # WX-5 (1)
FORECAST_SNAPSHOT_KEYS = ("format", "note", "level", "sources", "locations")  # SRC-4's snapshot file
FORECAST_SNAPSHOT_FORMAT = "moto-forecast-snapshot/1"    # sources.forecast.SNAPSHOT_FORMAT
WEATHER_LEVEL = "township"                               # DD-WX-9, DD-SRC-5: no county snapshot
SEGMENT_TOWNS_KEYS = ("format", "route_id", "n_segments", "areas_version", "segments")  # WX-1
SEGMENT_TOWNS_FORMAT = "moto-segment-towns/1"            # routes.towns.SEGMENT_TOWNS_FORMAT
AREA_SOURCE_TYPE = "snapshot"                            # CL-WX-10: EV-AREA is a snapshot
DUSK_KEYS = ("civil_dusk", "unknown_class", "evidence", "origin")       # TL-1 + origin
DUSK_UNKNOWN_CLASSES = ("SOURCE_ERROR", "NO_SOURCE")
STATIONS_KEYS = ("stations", "station_snapshot_version", "hours", "evidence", "origin")  # TL-2
STATION_KEYS = ("station_ref", "name", "lat", "lon", "on_freeway")       # FP-1
ROAD_EVENTS_KEYS = ("source_available", "events", "evidence", "origin")  # TL-3 + origin
ROAD_EVENT_KINDS = ("closure", "control")
ORIGINS = ("real", "simulated")
EVIDENCE_KEYS = ("evidence_id", "source", "source_type", "fetched_at", "snapshot_at", "built_at",
                 "version", "coverage", "simulated")    # SPEC-001 4.11
SOURCE_TIME_FIELD = {"live_api": "fetched_at", "snapshot": "snapshot_at", "simulated": None,
                     "local_derived": "built_at", "local_config": None}  # SPEC-001 section 6 (TB-4)
SOURCE_TIME_FIELDS = ("fetched_at", "snapshot_at", "built_at")
REAL_SOURCE_TYPE = "snapshot"       # a frozen real item is a snapshot (Snapshot Mode has no live_api)
SIMULATED_SOURCE_TYPE = "simulated"

# --- BK-6 route catalogs ----------------------------------------------------------------------
CATALOG_KEYS = ("route", "route_segments", "checkpoints", "station_snapshot_version")  # RouteCatalog
CATALOG_ROUTE_SOURCE = "routing"

# --- EM-4 counts ------------------------------------------------------------------------------
COUNTS_KEYS = ("n_total", "n_weather_real", "n_weather_sim", "n_expected_feasible",
               "n_expected_infeasible", "n_round_trip")
N_TOTAL_MIN, N_TOTAL_MAX = 12, 15       # BK-3; DESIGN.md section 6.3
N_WEATHER_SIM_MAX = 3                   # BK-3; O-4

# Keys that may not appear anywhere in an opaque part (privacy.FORBIDDEN_KEYS; a test compares).
FORBIDDEN_KEYS = frozenset(("lat", "lon", "lng", "latitude", "longitude", "points", "shape",
                            "polyline", "end_lat", "end_lon", "trip_ids", "tracks", "path", "file"))
_MAX_DEPTH = 32

# --- closed grammars --------------------------------------------------------------------------
_QUESTION_ID = re.compile(r"Q[0-9]{2}")
_PILOT_QUESTION_ID = re.compile(r"P[0-9]")
_ROUTE_ID = re.compile(r"RS-([0-9a-f]{10})")
_SNAPSHOT_ID = re.compile(r"SN-([0-9a-f]{10})")
_BUNDLE_ID = re.compile(r"DB-[0-9]{2}")
_CASE_ID = re.compile(r"OC[0-9]{2,3}")
_TOWN_CODE = re.compile(r"[0-9A-Za-z][0-9A-Za-z-]{0,31}")
_CATALOG_VERSION = re.compile(r"cat-[0-9a-f]{10}")
_EVIDENCE_ID = re.compile(r"EV-[A-Z0-9-]+")
_REF_ID = re.compile(r"[^\u0000-\u001f\u007f-\u009f]{1,64}")   # SPEC-CON SC-1
_HEX64 = re.compile(r"[0-9a-f]{64}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_DATETIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+08:00")
_VERSION = r"-v([1-9][0-9]*)"
BANK_ID = re.compile(rf"E2-BANK{_VERSION}")
KEY_ID = re.compile(rf"E2-KEY{_VERSION}")
PILOT_ID = re.compile(rf"E2-PILOT{_VERSION}")
PROFILE_ID = re.compile(rf"E2-PROFILE{_VERSION}")
VOCABULARY_ID = re.compile(rf"E2-VOCAB{_VERSION}")
_JSON = ".json"


class BankFormatError(ValueError):
    """A bank, key, Pilot, Profile, vocabulary, data bundle or route catalog file does not conform.

    `violations` holds the messages (field paths and rules, never a value)."""

    def __init__(self, violations):
        self.violations = tuple(violations)
        super().__init__(f"E2 bank format: {len(self.violations)} violation(s)")


class Loaded(NamedTuple):
    """A file's content, read once, with the SHA-256 of the same bytes (rule T or rule B)."""

    content: Any
    sha256: str


# --- small checks -----------------------------------------------------------------------------
def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_number(value: Any) -> bool:
    """An int or a float that is finite (not bool)."""
    if type(value) is int:
        return True
    return type(value) is float and math.isfinite(value)


def _is_text(value: Any) -> bool:
    return type(value) is str and value != ""


def _matches(pattern: re.Pattern, value: Any) -> bool:
    return type(value) is str and pattern.fullmatch(value) is not None


def parse_date(value: Any) -> dt.date | None:
    """`YYYY-MM-DD` as a valid calendar date, or None."""
    if not _matches(_DATE, value):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def parse_datetime(value: Any) -> dt.datetime | None:
    """`YYYY-MM-DDTHH:MM:SS+08:00` as a valid aware datetime, or None (another offset, `Z`, a naive
    time or fractional seconds are not accepted)."""
    if not _matches(_DATETIME, value):
        return None
    try:
        return dt.datetime.fromisoformat(value)
    except ValueError:
        return None


def _keys(label: str, record: Any, keys: tuple[str, ...]) -> list[str]:
    """The closed key set: every key present, no other key. The message never names an unknown key
    (it is a value the file supplied)."""
    if type(record) is not dict:
        return [f"{label} must be an object"]
    out = [f"{label}: missing key {key}" for key in keys if key not in record]
    if any(key not in keys for key in record):
        out.append(f"{label}: has a key outside its closed key set")
    return out


def _enum(label: str, value: Any, allowed: tuple[str, ...]) -> list[str]:
    if type(value) is not str or value not in allowed:
        return [f"{label} is not one of its listed values"]
    return []


def _list(label: str, value: Any) -> list[str]:
    return [] if type(value) is list else [f"{label} must be a list"]


def _forbidden_key_violations(label: str, value: Any, depth: int = 0) -> list[str]:
    """H-2: no coordinate, track, path or file key anywhere in an opaque structure, and no `.gpx`
    or `.fit` name in its strings."""
    if depth > _MAX_DEPTH:
        return [f"{label} is nested too deeply"]
    out: list[str] = []
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is str and key.casefold() in FORBIDDEN_KEYS:
                out.append(f"{label} has a coordinate, track, path or file key (H-2)")
            out += _forbidden_key_violations(label, item, depth + 1)
    elif type(value) is list:
        for item in value:
            out += _forbidden_key_violations(label, item, depth + 1)
    elif type(value) is str and re.search(r"\.(gpx|fit)(?![A-Za-z0-9])", value, re.IGNORECASE):
        out.append(f"{label} has a GPX or FIT file name (H-2)")
    return out


def _dedupe(messages: list[str]) -> list[str]:
    seen: set[str] = set()
    out = []
    for message in messages:
        if message not in seen:
            seen.add(message)
            out.append(message)
    return out


# --- BK-2 -------------------------------------------------------------------------------------
def question_violations(question: Any, label: str = "question", *, pilot: bool = False) -> list[str]:
    """BK-2 for one question (`pilot`: the id is `P[0-9]` instead of `Q[0-9]{2}`), with the BK-3
    items that need no product module: `text` within `FREE_TEXT_MAX_CHARS`, and the time window
    that `planner.form.check_form` (FM-2) needs for A3's PlanForm (RN-4)."""
    out = _keys(label, question, QUESTION_KEYS)
    if type(question) is not dict:
        return out
    q = question
    if "question_id" in q:
        pattern = _PILOT_QUESTION_ID if pilot else _QUESTION_ID
        if not _matches(pattern, q["question_id"]):
            out.append(f"{label}.question_id is not " + ("P and one digit" if pilot else "Q and two digits"))
    if "question_type" in q:
        if q["question_type"] == REAL_TRIP:
            out.append(f"{label}.question_type real_trip is not in v1 (DD-E2-3)")
        else:
            out += _enum(f"{label}.question_type", q["question_type"], QUESTION_TYPES)
    if "route_id" in q and not _matches(_ROUTE_ID, q["route_id"]):
        out.append(f"{label}.route_id is not RS- and 10 lowercase hex digits")
    if "trip_type" in q:
        out += _enum(f"{label}.trip_type", q["trip_type"], TRIP_TYPES)
    plan_date = parse_date(q.get("plan_date")) if "plan_date" in q else None
    if "plan_date" in q and plan_date is None:
        out.append(f"{label}.plan_date is not a YYYY-MM-DD date")
    times = {}
    for name in ("earliest_departure", "latest_arrival"):
        if name in q:
            times[name] = parse_datetime(q[name])
            if times[name] is None:
                out.append(f"{label}.{name} is not a YYYY-MM-DDTHH:MM:SS+08:00 time")
    earliest, latest = times.get("earliest_departure"), times.get("latest_arrival")
    if earliest is not None and plan_date is not None and earliest.date() != plan_date:
        out.append(f"{label}.earliest_departure is not on plan_date")
    if earliest is not None and latest is not None:
        if latest <= earliest:
            out.append(f"{label}.latest_arrival is not after earliest_departure")
        elif latest - earliest > MAX_WINDOW:
            out.append(f"{label}: the window is longer than 24 hours")
    if "start_fuel_pct" in q:
        pct = q["start_fuel_pct"]
        if not _is_number(pct):
            out.append(f"{label}.start_fuel_pct is not a finite number")
        elif not 0 <= pct <= 100:
            out.append(f"{label}.start_fuel_pct is outside 0 to 100")
    if "scenario" in q:
        scenario = q["scenario"]
        if type(scenario) is not list:
            out.append(f"{label}.scenario must be a list")
        else:
            for i, item in enumerate(scenario):
                out += _enum(f"{label}.scenario[{i}]", item, SCENARIOS)
            if len([s for s in scenario if type(s) is str]) != len({s for s in scenario if type(s) is str}):
                out.append(f"{label}.scenario has a value more than once")
    if "weather_origin" in q:
        out += _enum(f"{label}.weather_origin", q["weather_origin"], WEATHER_ORIGINS)
    if "bundle_id" in q and not _matches(_BUNDLE_ID, q["bundle_id"]):
        out.append(f"{label}.bundle_id is not DB- and two digits")
    if "text" in q:
        if not _is_text(q["text"]):
            out.append(f"{label}.text is not a non-empty string")
        elif len(q["text"]) > FREE_TEXT_MAX_CHARS:
            out.append(f"{label}.text is longer than FREE_TEXT_MAX_CHARS")
    if "route_text" in q and not _is_text(q["route_text"]):
        out.append(f"{label}.route_text is not a non-empty string")
    return out


def _questions_violations(label: str, questions: Any, *, pilot: bool) -> list[str]:
    if type(questions) is not list:
        return [f"{label} must be a list"]
    out = []
    ids = []
    for i, question in enumerate(questions):
        out += question_violations(question, f"{label}[{i}]", pilot=pilot)
        if type(question) is dict and type(question.get("question_id")) is str:
            ids.append(question["question_id"])
    out += _duplicate_violations(label, "question_id", ids)
    return out


def _duplicate_violations(label: str, field: str, values: list[str]) -> list[str]:
    seen: set[str] = set()
    out = []
    for i, value in enumerate(values):
        if value in seen:
            out.append(f"{label}: a {field} appears more than once")
        seen.add(value)
    return _dedupe(out)


def n_values(bank: Mapping) -> dict[str, int]:
    """`N_total`, `N_weather_real`, `N_weather_sim` of a structurally valid bank (O-4)."""
    questions = bank["questions"]
    real = sum(1 for q in questions if q["weather_origin"] == "real")
    sim = sum(1 for q in questions if q["weather_origin"] == "simulated")
    return {"n_total": len(questions), "n_weather_real": real, "n_weather_sim": sim}


def bank_violations(bank: Any) -> list[str]:
    """BK-1, BK-2 and the BK-3 items of the bank alone: `N_total` 12 to 15, `N_weather_sim` at
    most 3, `N_total = N_weather_real + N_weather_sim`, unique `question_id`. The question order of
    the list is the fixed order (EM-5 takes it)."""
    out = _keys("bank", bank, BANK_KEYS)
    if type(bank) is not dict:
        return out
    if "bank_id" in bank and not _matches(BANK_ID, bank["bank_id"]):
        out.append("bank.bank_id is not E2-BANK-v<N>")
    if "questions" in bank:
        found = _questions_violations("bank.questions", bank["questions"], pilot=False)
        out += found
        if not found:
            n = n_values(bank)
            if not N_TOTAL_MIN <= n["n_total"] <= N_TOTAL_MAX:
                out.append("bank: N_total is outside 12 to 15 (BK-3)")
            if n["n_weather_sim"] > N_WEATHER_SIM_MAX:
                out.append("bank: N_weather_sim is more than 3 (BK-3)")
            if n["n_total"] != n["n_weather_real"] + n["n_weather_sim"]:
                out.append("bank: N_total is not N_weather_real + N_weather_sim (BK-3)")
    return out


# --- BK-4 -------------------------------------------------------------------------------------
def _hand_values_violations(label: str, values: Any) -> list[str]:
    out = _keys(label, values, HAND_VALUE_KEYS)
    if type(values) is not dict:
        return out
    for key in HAND_VALUE_KEYS:
        if key in values and not (_is_int(values[key]) and values[key] > 0):
            out.append(f"{label}.{key} is not a positive integer number of seconds")
    for no_rest, with_rest in NO_REST_PAIRS:
        a, b = values.get(no_rest), values.get(with_rest)
        if _is_int(a) and _is_int(b) and a > 0 and b > 0 and a > b:
            out.append(f"{label}.{no_rest} is greater than {with_rest} (CL-E2-4)")
    return out


def _rule3_table_violations(label: str, table: Any) -> list[str]:
    out = _keys(label, table, RULE3_TABLE_KEYS)
    if type(table) is not dict:
        return out
    referenced: set[str] = set()
    segments = table.get("segments")
    if "segments" in table:
        if type(segments) is not list or not segments:
            out.append(f"{label}.segments must be a non-empty list")
        else:
            previous_cum, after_seen = None, False
            for i, seg in enumerate(segments):
                where = f"{label}.segments[{i}]"
                out += _keys(where, seg, RULE3_SEGMENT_KEYS)
                if type(seg) is not dict:
                    continue
                if "seg_index" in seg and not (_is_int(seg["seg_index"]) and seg["seg_index"] == i):
                    out.append(f"{where}.seg_index is not its position (0, 1, 2, ...)")
                cum = seg.get("cum_length_m")
                if "cum_length_m" in seg:
                    if not (_is_number(cum) and cum > 0):
                        out.append(f"{where}.cum_length_m is not a positive finite number")
                    elif previous_cum is not None and not cum > previous_cum:
                        out.append(f"{where}.cum_length_m does not increase")
                    previous_cum = cum if _is_number(cum) else previous_cum
                after = seg.get("after_turnaround")
                if "after_turnaround" in seg:
                    if type(after) is not bool:
                        out.append(f"{where}.after_turnaround is not true or false")
                    elif after_seen and not after:
                        out.append(f"{where}.after_turnaround is false after a segment after the turnaround")
                    after_seen = after_seen or after is True
                towns, reason = seg.get("towns"), seg.get("town_null_reason")
                if "towns" in seg:
                    if towns is None:
                        if "town_null_reason" in seg:
                            out += _enum(f"{where}.town_null_reason", reason, TOWN_NULL_REASONS)
                    elif type(towns) is not list or not towns:
                        out.append(f"{where}.towns is not null or a non-empty list")
                    else:
                        for j, town in enumerate(towns):
                            if not _matches(_TOWN_CODE, town):
                                out.append(f"{where}.towns[{j}] is not a town code")
                            else:
                                referenced.add(town)
                        if len(set(t for t in towns if type(t) is str)) != len(towns):
                            out.append(f"{where}.towns has a town more than once")
                        if "town_null_reason" in seg and reason is not None:
                            out.append(f"{where}.town_null_reason is not null although towns is given")
                # CL-E2-7 (b): a segment that is partly unmapped keeps the towns that are mapped.
                if "partially_unmapped" in seg:
                    partial = seg["partially_unmapped"]
                    if type(partial) is not bool:
                        out.append(f"{where}.partially_unmapped is not true or false")
                    elif partial:
                        if "towns" in seg and towns is None:
                            out.append(f"{where}.partially_unmapped is true although towns is null (CL-E2-7)")
                        if "town_null_reason" in seg and reason is not None:
                            out.append(f"{where}.partially_unmapped is true although town_null_reason "
                                       "is not null (CL-E2-7)")
    forecast = table.get("forecast")
    if "forecast" in table:
        if type(forecast) is not dict:
            out.append(f"{label}.forecast must be an object")
        else:
            for town, periods in forecast.items():
                where = f"{label}.forecast"
                if not _matches(_TOWN_CODE, town):
                    out.append(f"{where} has a key that is not a town code")
                    continue
                if town not in referenced:
                    out.append(f"{where} has a town that no segment refers to")
                if type(periods) is not list or not periods:
                    out.append(f"{where}: a town's periods are not a non-empty list")
                    continue
                previous_end = None
                for j, period in enumerate(periods):
                    pwhere = f"{where}: a town's period [{j}]"
                    out += _keys(pwhere, period, FORECAST_PERIOD_KEYS)
                    if type(period) is not dict:
                        continue
                    start = parse_datetime(period.get("start")) if "start" in period else None
                    end = parse_datetime(period.get("end")) if "end" in period else None
                    for name, value in (("start", start), ("end", end)):
                        if name in period and value is None:
                            out.append(f"{pwhere}.{name} is not a YYYY-MM-DDTHH:MM:SS+08:00 time")
                    if start is not None and end is not None:
                        if not start < end:
                            out.append(f"{pwhere}.start is not before end")
                        if previous_end is not None and start < previous_end:
                            out.append(f"{pwhere} overlaps or precedes the period before it")
                        previous_end = end
                    if "pop" in period:
                        pop = period["pop"]
                        if pop is not None and not (_is_int(pop) and 0 <= pop <= 100):
                            out.append(f"{pwhere}.pop is not null or an integer 0 to 100")
            for town in referenced - set(forecast):
                out.append(f"{label}.forecast has no entry for a town a segment refers to")
    return _dedupe(out)


def _town_record_violations(label: str, record: Any) -> list[str]:
    out = _keys(label, record, TOWN_RECORD_KEYS)
    if type(record) is not dict:
        return out
    if "file" in record:
        name = record["file"]
        if not (is_valid_file_name(name) and re.search(r"\.(gpx|fit)(?![A-Za-z0-9])", name, re.IGNORECASE) is None):
            out.append(f"{label}.file is not a bare file name (no directory, drive, '..' or GPX/FIT name)")
    if "sha256" in record and not _matches(_HEX64, record["sha256"]):
        out.append(f"{label}.sha256 is not 64 lowercase hex characters")
    if "manual_check" in record:
        out += _enum(f"{label}.manual_check", record["manual_check"], MANUAL_CHECKS)
    return out


def _freeway_check_violations(label: str, check: Any) -> list[str]:
    out = _keys(label, check, FREEWAY_CHECK_KEYS)
    if type(check) is not dict:
        return out
    if "result" in check:
        found = _enum(f"{label}.result", check["result"], FREEWAY_RESULTS)
        out += found
        if not found and check["result"] != FREEWAY_ADOPTED:
            out.append(f"{label}.result: a route with a freeway or that could not be checked is not used (OR-7)")
    if "method" in check:
        out += _enum(f"{label}.method", check["method"], FREEWAY_METHODS)
    return out


def answer_violations(answer: Any, label: str = "answer", *, pilot: bool = False) -> list[str]:
    """BK-4 for one answer, with CL-E2-4 (1): the two no-rest values are present, positive
    integers, and not greater than the matching default-rest values."""
    out = _keys(label, answer, ANSWER_KEYS)
    if type(answer) is not dict:
        return out
    a = answer
    if "question_id" in a:
        pattern = _PILOT_QUESTION_ID if pilot else _QUESTION_ID
        if not _matches(pattern, a["question_id"]):
            out.append(f"{label}.question_id is not " + ("P and one digit" if pilot else "Q and two digits"))
    if "expected_status" in a:
        out += _enum(f"{label}.expected_status", a["expected_status"], PLAN_STATUSES)
    if "expected_rules" in a:
        rules = a["expected_rules"]
        out += _keys(f"{label}.expected_rules", rules, RULE_IDS)
        if type(rules) is dict:
            for rule_id in RULE_IDS:
                if rule_id in rules:
                    out += _enum(f"{label}.expected_rules.{rule_id}", rules[rule_id], RULE_RESULTS)
    if "missing_items" in a:
        items = a["missing_items"]
        if type(items) is not list:
            out.append(f"{label}.missing_items must be a list")
        else:
            for i, item in enumerate(items):
                if item == "road_events":
                    out.append(f"{label}.missing_items[{i}]: road_events is not a missing item (BK-4, BK-5)")
                else:
                    out += _enum(f"{label}.missing_items[{i}]", item, MISSING_ITEMS)
            strings = [item for item in items if type(item) is str]
            if len(set(strings)) != len(strings):
                out.append(f"{label}.missing_items has an item more than once")
    if "rule3_table" in a:
        out += _rule3_table_violations(f"{label}.rule3_table", a["rule3_table"])
    if "town_record_ref" in a:
        out += _town_record_violations(f"{label}.town_record_ref", a["town_record_ref"])
    if "freeway_check" in a:
        out += _freeway_check_violations(f"{label}.freeway_check", a["freeway_check"])
    if "hand_values" in a:
        out += _hand_values_violations(f"{label}.hand_values", a["hand_values"])
    return out


def _answers_violations(label: str, answers: Any, *, pilot: bool) -> list[str]:
    if type(answers) is not list:
        return [f"{label} must be a list"]
    out = []
    ids = []
    for i, answer in enumerate(answers):
        out += answer_violations(answer, f"{label}[{i}]", pilot=pilot)
        if type(answer) is dict and type(answer.get("question_id")) is str:
            ids.append(answer["question_id"])
    out += _duplicate_violations(label, "question_id", ids)
    return out


def _confirmation_violations(label: str, cases: Any) -> list[str]:
    """The container of OR-8's confirmation cases. The inner structure of a case is the Oracle's
    (E2-4); here: a non-empty list of objects with a unique `case_id`, and no coordinate, track,
    path or file key anywhere (H-2)."""
    if type(cases) is not list or not cases:
        return [f"{label} must be a non-empty list"]
    out = []
    ids = []
    for i, case in enumerate(cases):
        where = f"{label}[{i}]"
        if type(case) is not dict:
            out.append(f"{where} must be an object")
            continue
        if not _matches(_CASE_ID, case.get("case_id")):
            out.append(f"{where}.case_id is not OC and two or three digits")
        else:
            ids.append(case["case_id"])
        out += _forbidden_key_violations(where, case)
    out += _duplicate_violations(label, "case_id", ids)
    return out


def answer_key_violations(key: Any) -> list[str]:
    """BK-1 and BK-4 for an answer key file: `key_id`, the `bank_id` it answers, the answers and
    the `oracle_confirmation` container."""
    out = _keys("key", key, ANSWER_KEY_KEYS)
    if type(key) is not dict:
        return out
    if "key_id" in key and not _matches(KEY_ID, key["key_id"]):
        out.append("key.key_id is not E2-KEY-v<N>")
    if "bank_id" in key and not _matches(BANK_ID, key["bank_id"]):
        out.append("key.bank_id is not E2-BANK-v<N>")
    if "answers" in key:
        out += _answers_violations("key.answers", key["answers"], pilot=False)
    if "oracle_confirmation" in key:
        out += _confirmation_violations("key.oracle_confirmation", key["oracle_confirmation"])
    return out


def _pairs(questions: list, answers: list) -> list[tuple[int, dict, dict]]:
    by_id = {a["question_id"]: a for a in answers}
    return [(i, q, by_id[q["question_id"]]) for i, q in enumerate(questions) if q["question_id"] in by_id]


def _id_set_violations(label: str, questions: list, answers: list) -> list[str]:
    q_ids = {q["question_id"] for q in questions}
    a_ids = {a["question_id"] for a in answers}
    out = []
    if q_ids - a_ids:
        out.append(f"{label}: a question has no answer")
    if a_ids - q_ids:
        out.append(f"{label}: an answer has no question")
    return out


def _trip_type_table_violations(label: str, questions: list, answers: list) -> list[str]:
    """`rule3_table.after_turnaround` agrees with the question's trip type: a one-way route has no
    segment after a turnaround; a round trip has segments before and after it."""
    out = []
    for i, q, a in _pairs(questions, answers):
        flags = [s["after_turnaround"] for s in a["rule3_table"]["segments"]]
        if q["trip_type"] == "one_way" and any(flags):
            out.append(f"{label}[{i}]: a one-way question's rule3_table has a segment after a turnaround")
        if q["trip_type"] == "round_trip" and (all(flags) or not any(flags)):
            out.append(f"{label}[{i}]: a round-trip question's rule3_table has no turnaround inside it")
    return out


def bank_key_violations(bank: Any, key: Any) -> list[str]:
    """BK-3 with the answer key: the two files conform; the key answers this bank (same
    `bank_id`, one answer per question); at least one question expected feasible (`FEASIBLE` or
    `CONDITIONAL`) and one expected `INFEASIBLE`; when the bank has a round trip, both required
    time-invariant rule 3 questions exist among the round trips (one expected rule 3 FAIL; one
    expected rule 3 UNKNOWN with `forecast` among its missing items); `rule3_table` agrees with
    the trip type."""
    out = bank_violations(bank) + answer_key_violations(key)
    if out:
        return out
    questions, answers = bank["questions"], key["answers"]
    if key["bank_id"] != bank["bank_id"]:
        out.append("key.bank_id is not the bank's bank_id")
    out += _id_set_violations("key.answers", questions, answers)
    pairs = _pairs(questions, answers)
    statuses = [a["expected_status"] for _, _, a in pairs]
    if not any(s in FEASIBLE_STATUSES for s in statuses):
        out.append("bank: no question is expected feasible (BK-3)")
    if "INFEASIBLE" not in statuses:
        out.append("bank: no question is expected INFEASIBLE (BK-3)")
    round_trips = [(q, a) for _, q, a in pairs if q["trip_type"] == "round_trip"]
    if round_trips:
        if not any(a["expected_rules"]["3"] == "FAIL" for _, a in round_trips):
            out.append("bank: no round-trip question expects rule 3 FAIL (BK-3 required question)")
        if not any(a["expected_rules"]["3"] == "UNKNOWN" and "forecast" in a["missing_items"]
                   for _, a in round_trips):
            out.append("bank: no round-trip question expects rule 3 UNKNOWN for a missing forecast "
                       "(BK-3 required question)")
    out += _trip_type_table_violations("bank.questions", questions, answers)
    return out


def counts(bank: Mapping, key: Mapping) -> dict[str, int]:
    """The `counts` section of EM-4, computed from the bank and the key. Raises BankFormatError when
    `bank_key_violations` is not empty."""
    found = bank_key_violations(bank, key)
    if found:
        raise BankFormatError(found)
    pairs = _pairs(bank["questions"], key["answers"])
    n = n_values(bank)
    return {
        "n_total": n["n_total"],
        "n_weather_real": n["n_weather_real"],
        "n_weather_sim": n["n_weather_sim"],
        "n_expected_feasible": sum(1 for _, _, a in pairs if a["expected_status"] in FEASIBLE_STATUSES),
        "n_expected_infeasible": sum(1 for _, _, a in pairs if a["expected_status"] == "INFEASIBLE"),
        "n_round_trip": sum(1 for q in bank["questions"] if q["trip_type"] == "round_trip"),
    }


def pilot_violations(pilot: Any) -> list[str]:
    """BK-1, BK-2, BK-4 for the Pilot file (its questions and their answers, ids `P[0-9]`). The
    bank counts of BK-3 do not apply: the Pilot questions are not formal questions."""
    out = _keys("pilot", pilot, PILOT_KEYS)
    if type(pilot) is not dict:
        return out
    if "pilot_id" in pilot and not _matches(PILOT_ID, pilot["pilot_id"]):
        out.append("pilot.pilot_id is not E2-PILOT-v<N>")
    if "questions" in pilot:
        out += _questions_violations("pilot.questions", pilot["questions"], pilot=True)
    if "answers" in pilot:
        out += _answers_violations("pilot.answers", pilot["answers"], pilot=True)
    if not out:
        out += _id_set_violations("pilot.answers", pilot["questions"], pilot["answers"])
        out += _trip_type_table_violations("pilot.questions", pilot["questions"], pilot["answers"])
    return out


# --- BK-7 -------------------------------------------------------------------------------------
def profile_violations(profile: Any) -> list[str]:
    """BK-7: the RiderProfile fields with their types (PD-PRO); `tank_capacity_l` and
    `consumption_l_per_100km` are not null (CL-E2-3 (3)); the two default break settings are
    integers greater than 0, never null (CL-E2-8: with null, A3 asks CQ-7 and every answer is
    `no_answer`); `start_anchor` is null (E2 routes do not start from the rider's start anchor);
    `version` is the file's id `E2-PROFILE-v<N>`."""
    out = _keys("profile", profile, PROFILE_KEYS)
    if type(profile) is not dict:
        return out
    p = profile
    if "version" in p and not _matches(PROFILE_ID, p["version"]):
        out.append("profile.version is not E2-PROFILE-v<N>")
    for name in ("tank_capacity_l", "consumption_l_per_100km"):
        if name in p and not (_is_number(p[name]) and p[name] > 0):
            out.append(f"profile.{name} is not a number greater than 0 (null is not allowed in E2)")
    if "reserve_pct" in p and not (_is_number(p["reserve_pct"]) and 0 < p["reserve_pct"] < 100):
        out.append("profile.reserve_pct is not a number greater than 0 and less than 100")
    if "refuel_duration_min" in p and not (_is_int(p["refuel_duration_min"]) and p["refuel_duration_min"] > 0):
        out.append("profile.refuel_duration_min is not an integer greater than 0")
    for name in ("default_break_interval_min", "default_break_duration_min"):
        if name in p and not (_is_int(p[name]) and p[name] > 0):
            out.append(f"profile.{name} is not an integer greater than 0 (null is not allowed in E2, CL-E2-8)")
    if "start_anchor" in p and p["start_anchor"] is not None:
        out.append("profile.start_anchor is not null (E2 routes do not start from the start anchor)")
    return out


def vocabulary_violations(vocabulary: Any) -> list[str]:
    """BK-7: the minimal content of A3's PlaceVocabulary (PD-VOC): places by code and name, no
    coordinates. Checked here: the PlaceOption fields and types, SC-1 codes, the reserved code
    `turnaround` (CL-PLN-12), unique codes, distinct place names and distinct entry names of a
    road (CL-PLN-13). The comparison with the fixed option texts needs `plan.texts`; building
    `planner.profile.PlaceVocabulary` (freeze script, Runner) checks it."""
    out = _keys("vocabulary", vocabulary, VOCABULARY_KEYS)
    if type(vocabulary) is not dict:
        return out
    if "vocabulary_id" in vocabulary and not _matches(VOCABULARY_ID, vocabulary["vocabulary_id"]):
        out.append("vocabulary.vocabulary_id is not E2-VOCAB-v<N>")
    options = vocabulary.get("options")
    if "options" not in vocabulary:
        return out
    if type(options) is not list or not options:
        return out + ["vocabulary.options must be a non-empty list"]
    codes: list[str] = []
    names: list[str] = []
    for i, option in enumerate(options):
        where = f"vocabulary.options[{i}]"
        out += _keys(where, option, OPTION_KEYS)
        if type(option) is not dict:
            continue
        ref = option.get("ref_id")
        if "ref_id" in option:
            if not _matches(_REF_ID, ref) or ref == RESERVED_REF_ID:
                out.append(f"{where}.ref_id is not a place code (SC-1, not the reserved code)")
            else:
                codes.append(ref)
        kind = option.get("kind")
        if "kind" in option:
            out += _enum(f"{where}.kind", kind, OPTION_KINDS)
        if "name" in option:
            if not _is_text(option["name"]):
                out.append(f"{where}.name is not a non-empty string")
            else:
                names.append(option["name"])
        if "aliases" in option:
            aliases = option["aliases"]
            if type(aliases) is not list or not all(_is_text(x) for x in aliases):
                out.append(f"{where}.aliases is not a list of non-empty strings")
        if "entries" in option:
            entries = option["entries"]
            if type(entries) is not list:
                out.append(f"{where}.entries must be a list")
                continue
            entry_names = []
            for j, entry in enumerate(entries):
                if not (type(entry) is list and len(entry) == 2):
                    out.append(f"{where}.entries[{j}] is not [ref_id, name]")
                    continue
                entry_ref, entry_name = entry
                if not _matches(_REF_ID, entry_ref) or entry_ref == RESERVED_REF_ID:
                    out.append(f"{where}.entries[{j}] ref_id is not a place code")
                else:
                    codes.append(entry_ref)
                if not _is_text(entry_name):
                    out.append(f"{where}.entries[{j}] name is not a non-empty string")
                else:
                    entry_names.append(entry_name)
            if len(set(entry_names)) != len(entry_names):
                out.append(f"{where}.entries have a name more than once (CL-PLN-13)")
            if kind == "road" and not entries:
                out.append(f"{where}: a road has at least one entry")
            if kind == "landmark" and entries:
                out.append(f"{where}: only a road has entries")
    if len(set(codes)) != len(codes):
        out.append("vocabulary: a ref_id appears more than once (PD-VOC)")
    if len(set(names)) != len(names):
        out.append("vocabulary: a place name appears more than once (CL-PLN-13)")
    return out


# --- BK-5 -------------------------------------------------------------------------------------
def _evidence_violations(label: str, evidence: Any, evidence_id: str) -> list[str]:
    """SPEC-001 4.11 and section 6 (S7): the Evidence fields, its TB-5 code, the one time field of
    its source type, and `simulated` agreeing with the source type."""
    out = _keys(label, evidence, EVIDENCE_KEYS)
    if type(evidence) is not dict:
        return out
    e = evidence
    if "evidence_id" in e and e["evidence_id"] != evidence_id:
        out.append(f"{label}.evidence_id is not the code of this item")
    for name in ("source", "coverage"):
        if name in e and not _is_text(e[name]):
            out.append(f"{label}.{name} is not a non-empty string")
    source_type = e.get("source_type")
    if "source_type" in e:
        found = _enum(f"{label}.source_type", source_type, tuple(SOURCE_TIME_FIELD))
        out += found
        if not found:
            needed = SOURCE_TIME_FIELD[source_type]
            for name in SOURCE_TIME_FIELDS:
                if name not in e:
                    continue
                if name == needed:
                    if parse_datetime(e[name]) is None:
                        out.append(f"{label}.{name} is not a YYYY-MM-DDTHH:MM:SS+08:00 time")
                elif e[name] is not None:
                    out.append(f"{label}.{name} is not null for this source type")
            if "simulated" in e and e["simulated"] is not (source_type == SIMULATED_SOURCE_TYPE):
                out.append(f"{label}.simulated does not agree with source_type")
            if source_type == "local_config" and "version" in e and e["version"] is None:
                out.append(f"{label}.version is required for local_config")
    if "version" in e and e["version"] is not None and not _is_text(e["version"]):
        out.append(f"{label}.version is not null or a non-empty string")
    if "simulated" in e and type(e["simulated"]) is not bool:
        out.append(f"{label}.simulated is not true or false")
    return out


def _origin_violations(label: str, item: dict, evidence_id: str) -> list[str]:
    """NFR5: every item has its `origin`; a simulated item carries a simulated Evidence (SPEC-001
    section 6); a real item's Evidence, when there is one, is a snapshot."""
    out = []
    if "origin" in item:
        out += _enum(f"{label}.origin", item["origin"], ORIGINS)
    if "evidence" in item:
        evidence = item["evidence"]
        if evidence is not None:
            out += _evidence_violations(f"{label}.evidence", evidence, evidence_id)
        source_type = evidence.get("source_type") if type(evidence) is dict else None
        if item.get("origin") == "simulated" and source_type != SIMULATED_SOURCE_TYPE:
            out.append(f"{label}: a simulated item needs a simulated Evidence (NFR5)")
        if item.get("origin") == "real" and evidence is not None and source_type != REAL_SOURCE_TYPE:
            out.append(f"{label}: a real item's Evidence is a snapshot")
    return out


def _dusk_violations(label: str, dusk: Any) -> list[str]:
    out = _keys(label, dusk, DUSK_KEYS)
    if type(dusk) is not dict:
        return out
    if "civil_dusk" in dusk:
        civil = dusk["civil_dusk"]
        if civil is None:
            if "unknown_class" in dusk:
                out += _enum(f"{label}.unknown_class", dusk["unknown_class"], DUSK_UNKNOWN_CLASSES)
        else:
            if parse_datetime(civil) is None:
                out.append(f"{label}.civil_dusk is not null or a YYYY-MM-DDTHH:MM:SS+08:00 time")
            if "unknown_class" in dusk and dusk["unknown_class"] is not None:
                out.append(f"{label}.unknown_class is not null although civil_dusk is given (TL-1)")
    return out + _origin_violations(label, dusk, "EV-DUSK")


def _station_list_violations(label: str, stations: Any) -> tuple[list[str], set[str]]:
    if type(stations) is not list:
        return [f"{label} must be a list"], set()
    out = []
    refs: list[str] = []
    for i, station in enumerate(stations):
        where = f"{label}[{i}]"
        out += _keys(where, station, STATION_KEYS)
        if type(station) is not dict:
            continue
        if "station_ref" in station:
            if not _is_text(station["station_ref"]):
                out.append(f"{where}.station_ref is not a non-empty string")
            else:
                refs.append(station["station_ref"])
        if "name" in station and station["name"] is not None and not _is_text(station["name"]):
            out.append(f"{where}.name is not null or a non-empty string")
        for name, limit in (("lat", 90), ("lon", 180)):
            if name in station and not (_is_number(station[name]) and -limit <= station[name] <= limit):
                out.append(f"{where}.{name} is not a finite number within its range")
        if "on_freeway" in station and type(station["on_freeway"]) is not bool:
            out.append(f"{where}.on_freeway is not true or false")
    out += _duplicate_violations(label, "station_ref", refs)
    return out, set(refs)


def _hours_violations(label: str, hours: Any, refs: set[str]) -> list[str]:
    """FU-6: `station_ref` -> null or a list of [open, close] times with open before close."""
    if type(hours) is not dict:
        return [f"{label} must be an object"]
    out = []
    for ref, periods in hours.items():
        if ref not in refs:
            out.append(f"{label} has a key that is not a station_ref of the list")
        if periods is None:
            continue
        if type(periods) is not list:
            out.append(f"{label}: a station's hours are not null or a list")
            continue
        for j, period in enumerate(periods):
            where = f"{label}: a station's period [{j}]"
            if not (type(period) is list and len(period) == 2):
                out.append(f"{where} is not [open, close]")
                continue
            start, end = parse_datetime(period[0]), parse_datetime(period[1])
            if start is None or end is None:
                out.append(f"{where} has a time that is not YYYY-MM-DDTHH:MM:SS+08:00")
            elif not start < end:
                out.append(f"{where}: open is not before close")
    return _dedupe(out)


def _stations_violations(label: str, item: Any) -> list[str]:
    out = _keys(label, item, STATIONS_KEYS)
    if type(item) is not dict:
        return out
    refs: set[str] = set()
    if "stations" in item:
        found, refs = _station_list_violations(f"{label}.stations", item["stations"])
        out += found
    if "station_snapshot_version" in item and not _is_text(item["station_snapshot_version"]):
        out.append(f"{label}.station_snapshot_version is not a non-empty string")
    if "hours" in item:
        out += _hours_violations(f"{label}.hours", item["hours"], refs)
    return out + _origin_violations(label, item, "EV-STATION")


def _road_events_violations(label: str, item: Any) -> list[str]:
    """TL-3 with BK-5: without a source there are no events, no Evidence and nothing simulated;
    events exist only as simulated events with a simulated Evidence, and a source has at least one
    event (BK-5: no "source, no event" simulation)."""
    out = _keys(label, item, ROAD_EVENTS_KEYS)
    if type(item) is not dict:
        return out
    source = item.get("source_available")
    if "source_available" in item and type(source) is not bool:
        out.append(f"{label}.source_available is not true or false")
    events = item.get("events")
    if "events" in item:
        if type(events) is not list:
            out.append(f"{label}.events must be a list")
        else:
            for j, event in enumerate(events):
                if not (type(event) is list and len(event) == 2):
                    out.append(f"{label}.events[{j}] is not [event_id, kind]")
                    continue
                if not _is_text(event[0]):
                    out.append(f"{label}.events[{j}] event_id is not a non-empty string")
                out += _enum(f"{label}.events[{j}] kind", event[1], ROAD_EVENT_KINDS)
    if source is False:
        if type(events) is list and events:
            out.append(f"{label}: without a source there are no events (TL-3)")
        if item.get("evidence") is not None:
            out.append(f"{label}: without a source there is no Evidence (TL-3)")
        if item.get("origin") == "simulated":
            out.append(f"{label}: without a source the item is not simulated")
    if source is True and item.get("origin") == "real":
        out.append(f"{label}: road events exist only as simulated events (BK-5)")
    if source is True and type(events) is list and not events:
        out.append(f"{label}: an event source needs at least one simulated event (BK-5)")
    return out + _origin_violations(label, item, "EV-ROAD")


def _weather_violations(label: str, weather: Any) -> list[str]:
    """WX-5 scope (1): the structure of a bundle's `weather` (see the module text); null is no
    weather (the Runner refuses it, RN-6)."""
    if weather is None:
        return []
    out = _keys(label, weather, WEATHER_KEYS)
    if type(weather) is not dict:
        return out
    if "origin" in weather:
        out += _enum(f"{label}.origin", weather["origin"], ORIGINS)
    if "snapshot" in weather:
        snapshot, where = weather["snapshot"], f"{label}.snapshot"
        out += _keys(where, snapshot, FORECAST_SNAPSHOT_KEYS)
        if type(snapshot) is dict:
            if "format" in snapshot and snapshot["format"] != FORECAST_SNAPSHOT_FORMAT:
                out.append(f"{where}.format is not {FORECAST_SNAPSHOT_FORMAT}")
            if "level" in snapshot and snapshot["level"] != WEATHER_LEVEL:
                out.append(f"{where}.level is not township (DD-WX-9, DD-SRC-5)")
            if "note" in snapshot and not _is_text(snapshot["note"]):
                out.append(f"{where}.note is not a non-empty string")
            for name in ("sources", "locations"):
                if name in snapshot and not (type(snapshot[name]) is list and snapshot[name]):
                    out.append(f"{where}.{name} is not a non-empty list")
    if "segment_towns" in weather:
        towns, where = weather["segment_towns"], f"{label}.segment_towns"
        out += _keys(where, towns, SEGMENT_TOWNS_KEYS)
        if type(towns) is dict:
            if "format" in towns and towns["format"] != SEGMENT_TOWNS_FORMAT:
                out.append(f"{where}.format is not {SEGMENT_TOWNS_FORMAT}")
            if "route_id" in towns and not _matches(_ROUTE_ID, towns["route_id"]):
                out.append(f"{where}.route_id is not RS- and 10 lowercase hex digits")
            if "areas_version" in towns and not _matches(_HEX64, towns["areas_version"]):
                out.append(f"{where}.areas_version is not 64 lowercase hex digits")
            n = towns.get("n_segments")
            if "n_segments" in towns and not (_is_int(n) and n >= 1):
                out.append(f"{where}.n_segments is not a whole number of at least 1")
            if "segments" in towns:
                segments = towns["segments"]
                if type(segments) is not list or not all(type(x) is dict for x in segments):
                    out.append(f"{where}.segments is not a list of objects")
                elif _is_int(n) and len(segments) != n:
                    out.append(f"{where}.segments does not have n_segments rows")
    evidence = {}
    for name, evidence_id in (("forecast_evidence", "EV-FORECAST"), ("area_evidence", "EV-AREA")):
        if name in weather:
            evidence[name] = weather[name]
            out += _evidence_violations(f"{label}.{name}", weather[name], evidence_id)
    area = evidence.get("area_evidence")
    if type(area) is dict and area.get("source_type") != AREA_SOURCE_TYPE:
        out.append(f"{label}.area_evidence is not a snapshot (CL-WX-10)")
    forecast = evidence.get("forecast_evidence")
    source_type = forecast.get("source_type") if type(forecast) is dict else None
    if weather.get("origin") == "simulated" and source_type != SIMULATED_SOURCE_TYPE:
        out.append(f"{label}: a simulated forecast needs a simulated EV-FORECAST (NFR5)")
    if weather.get("origin") == "real" and source_type != REAL_SOURCE_TYPE:
        out.append(f"{label}: a real forecast's EV-FORECAST is a snapshot")
    return out


def bundle_violations(bundle: Any) -> list[str]:
    """BK-5 for one data bundle: `dusk` (TL-1), `stations` (TL-2 with the FP-1 station list and the
    FU-6 hours), `road_events` (TL-3), each with its `origin` and Evidence; `weather` is null (no
    weather, which the Runner refuses: RN-6) or the structure of `_weather_violations` (SPEC-WX WX-5
    scope (1))."""
    out = _keys("bundle", bundle, BUNDLE_KEYS)
    if type(bundle) is not dict:
        return out
    if "bundle_id" in bundle and not _matches(_BUNDLE_ID, bundle["bundle_id"]):
        out.append("bundle.bundle_id is not DB- and two digits")
    if "dusk" in bundle:
        out += _dusk_violations("bundle.dusk", bundle["dusk"])
    if "stations" in bundle:
        out += _stations_violations("bundle.stations", bundle["stations"])
    if "road_events" in bundle:
        out += _road_events_violations("bundle.road_events", bundle["road_events"])
    if "weather" in bundle:
        out += _weather_violations("bundle.weather", bundle["weather"])
    return out


# --- BK-6 -------------------------------------------------------------------------------------
def catalog_violations(catalog: Any) -> list[str]:
    """BK-6 for one frozen route catalog file: the four fields of `routes.RouteCatalog` (the record
    `build_catalog` returns), passing `contracts.validate_route_catalog`; a `routing` route with the
    `snapshot_id` of its `route_id` (FM-7), a `catalog_version` of RC-3 and a station snapshot
    version. That the catalog is what `build_catalog` gives for the frozen inputs (with `builder`
    `rte-1`) is the freeze script's rebuild comparison (E2-3)."""
    out = _keys("catalog", catalog, CATALOG_KEYS)
    if type(catalog) is not dict:
        return out
    route, segments, checkpoints = catalog.get("route"), catalog.get("route_segments"), catalog.get("checkpoints")
    if "route" in catalog and type(route) is not dict:
        out.append("catalog.route must be an object")
    for name, value in (("route_segments", segments), ("checkpoints", checkpoints)):
        if name in catalog:
            out += _list(f"catalog.{name}", value)
    if "station_snapshot_version" in catalog and not _is_text(catalog["station_snapshot_version"]):
        out.append("catalog.station_snapshot_version is not a non-empty string")
    if out:
        return out
    if not all(type(x) is dict for x in segments) or not all(type(x) is dict for x in checkpoints):
        return ["catalog: every segment and checkpoint must be an object"]
    if validate_route_catalog([route], segments, checkpoints):
        out.append("catalog: does not pass contracts.validate_route_catalog (contract 2)")
    if route.get("route_source") != CATALOG_ROUTE_SOURCE:
        out.append("catalog.route.route_source is not routing")
    route_match = _ROUTE_ID.fullmatch(route["route_id"]) if type(route.get("route_id")) is str else None
    snapshot_id = route.get("snapshot_id")
    snapshot_match = _SNAPSHOT_ID.fullmatch(snapshot_id) if type(snapshot_id) is str else None
    if route_match is None:
        out.append("catalog.route.route_id is not RS- and 10 lowercase hex digits")
    if snapshot_match is None or (route_match is not None and route_match.group(1) != snapshot_match.group(1)):
        out.append("catalog.route.snapshot_id is not the snapshot of its route_id (FM-7)")
    if not _matches(_CATALOG_VERSION, route.get("catalog_version")):
        out.append("catalog.route.catalog_version is not cat- and 10 lowercase hex digits (RC-3)")
    if [s.get("seg_index") for s in segments] != list(range(len(segments))):
        out.append("catalog.route_segments are not in seg_index order")
    return out


# --- BK-5 / BK-6 across files -----------------------------------------------------------------
def _exact(value) -> Fraction:
    return Fraction(value)


def requires_refuel(question: Mapping, profile: Mapping, catalog: Mapping) -> bool:
    """Whether the question needs a refuel stop: without refuelling the fuel only falls, so the
    lowest fuel is at the route end; a stop is needed when that fuel is below the reserve (rule 2
    items 2 and 4, distance part; OF-5). Exact arithmetic on the values as given: the distance is
    the sum of `length_m` of the catalog segments (FU-3)."""
    tank = _exact(profile["tank_capacity_l"])
    start = _exact(question["start_fuel_pct"]) / 100 * tank
    distance_km = sum((_exact(s["length_m"]) for s in catalog["route_segments"]), Fraction(0)) / 1000
    used = distance_km * _exact(profile["consumption_l_per_100km"]) / 100
    reserve = _exact(profile["reserve_pct"]) / 100 * tank
    return start - used < reserve


def _covers(periods, earliest: dt.datetime, latest: dt.datetime) -> bool:
    """One opening interval holds the whole window (FU-4 decides OPEN by one interval)."""
    for start, end in periods:
        if parse_datetime(start) <= earliest and latest <= parse_datetime(end):
            return True
    return False


def _keyed(label: str, records: Any, check, id_of) -> tuple[list[str], dict[str, dict]]:
    if type(records) not in (list, tuple):
        return [f"{label} must be a list"], {}
    out, by_id = [], {}
    for i, record in enumerate(records):
        found = check(record)
        if found:
            out += [f"{label}[{i}]: {message}" for message in found]
            continue
        rid = id_of(record)
        if rid in by_id:
            out.append(f"{label}: an id appears more than once")
        by_id[rid] = record
    return out, by_id


def _data_violations(label: str, questions: list, answers: list, profile: Any, bundles: Any,
                     catalogs: Any) -> list[str]:
    out = [f"profile: {m}" for m in profile_violations(profile)]
    found, bundle_by_id = _keyed("bundles", bundles, bundle_violations, lambda b: b["bundle_id"])
    out += found
    found, catalog_by_id = _keyed("catalogs", catalogs, catalog_violations, lambda c: c["route"]["route_id"])
    out += found
    if out:
        return out
    station_lists: dict[str, tuple] = {}
    for i, q, a in _pairs(questions, answers):
        where = f"{label}[{i}]"
        bundle, catalog = bundle_by_id.get(q["bundle_id"]), catalog_by_id.get(q["route_id"])
        if bundle is None:
            out.append(f"{where}: no data bundle has its bundle_id")
        if catalog is None:
            out.append(f"{where}: no route catalog has its route_id")
        if bundle is None or catalog is None:
            continue
        route = catalog["route"]
        if route["trip_type"] != q["trip_type"]:
            out.append(f"{where}.trip_type is not the trip type of its frozen route")
        # BK-3 (SPEC-WX WX-5 scope (1)): the question's weather origin is its bundle's.
        weather = bundle["weather"]
        if weather is not None and weather["origin"] != q["weather_origin"]:
            out.append(f"{where}.weather_origin is not its data bundle's weather.origin (BK-3)")
        # BK-5 road events.
        scenario, road = set(q["scenario"]), bundle["road_events"]
        event_kinds = {kind for _, kind in road["events"]}
        if not scenario & set(ROAD_EVENT_KINDS):
            if road["source_available"]:
                out.append(f"{where}: without a closure or control scenario the bundle has "
                           "source_available true (BK-5)")
        else:
            if not road["source_available"]:
                out.append(f"{where}: a closure or control scenario needs a simulated event source (BK-5)")
            for kind in ROAD_EVENT_KINDS:
                if kind in scenario and kind not in event_kinds:
                    out.append(f"{where}: the bundle has no event of the scenario's closure or control kind")
        if event_kinds - scenario:
            out.append(f"{where}: the bundle has an event kind its scenario does not name (BK-5)")
        # BK-6 one station list per route.
        stations = bundle["stations"]
        listed = (stations["station_snapshot_version"], stations["stations"])
        if q["route_id"] in station_lists and station_lists[q["route_id"]] != listed:
            out.append(f"{where}: the questions of one route do not use one station list (BK-6)")
        station_lists.setdefault(q["route_id"], listed)
        if stations["station_snapshot_version"] != catalog["station_snapshot_version"]:
            out.append(f"{where}: the bundle's station_snapshot_version is not its catalog's (BK-6)")
        station_refs = {s["station_ref"] for s in stations["stations"]}
        route_refs = {c["station_ref"] for c in catalog["checkpoints"] if c["kind"] == "fuel_station"}
        if route_refs - station_refs:
            out.append(f"{where}: a fuel_station of the catalog is not in the bundle's station list (BK-6)")
        # BK-5 opening hours of the route's stations when a refuel stop is needed.
        if requires_refuel(q, profile, catalog):
            earliest, latest = parse_datetime(q["earliest_departure"]), parse_datetime(q["latest_arrival"])
            for ref in sorted(route_refs):
                periods = stations["hours"].get(ref)
                if periods is not None and not _covers(periods, earliest, latest):
                    out.append(f"{where}: a station of a refuel question has opening hours that cover "
                               "only part of [earliest_departure, latest_arrival] (BK-5)")
                    break
        # BK-4 rule3_table against the frozen catalog.
        table = a["rule3_table"]["segments"]
        segments = catalog["route_segments"]
        if len(table) != len(segments):
            out.append(f"{where}: rule3_table does not have one row per catalog segment")
        else:
            if any(row["cum_length_m"] != seg["cum_length_m"] for row, seg in zip(table, segments)):
                out.append(f"{where}: rule3_table cum_length_m is not the catalog's")
            turn = [c["after_seg_count"] for c in catalog["checkpoints"] if c["kind"] == "turnaround"]
            expected = [bool(turn) and row["seg_index"] >= turn[0] for row in table]
            if [row["after_turnaround"] for row in table] != expected:
                out.append(f"{where}: rule3_table after_turnaround is not the catalog's turnaround")
    return out


def bank_data_violations(bank: Any, key: Any, profile: Any, bundles: Any, catalogs: Any) -> list[str]:
    """`bank_key_violations` plus the checks that need the frozen data: every question has its data
    bundle and its route catalog; the question's trip type is the frozen route's; BK-5 (closure or
    control scenario exactly when the bundle has an event source, events only of the named kinds;
    for a question that `requires_refuel`, each station of the route has no opening hours or one
    interval covering the whole window); BK-6 (one station list per route, the catalog's station
    snapshot version, the catalog's stations in the list); `rule3_table` rows equal to the catalog's
    segments and turnaround; BK-3: a bundle with `weather` has the question's `weather_origin` as its
    `weather.origin` (SPEC-WX WX-5 scope (1)). `bundles` and `catalogs` are lists of records."""
    out = bank_key_violations(bank, key)
    if out:
        return out
    return _data_violations("bank.questions", bank["questions"], key["answers"], profile, bundles, catalogs)


def pilot_data_violations(pilot: Any, profile: Any, bundles: Any, catalogs: Any) -> list[str]:
    """`pilot_violations` plus the same data checks as `bank_data_violations`."""
    out = pilot_violations(pilot)
    if out:
        return out
    return _data_violations("pilot.questions", pilot["questions"], pilot["answers"], profile, bundles, catalogs)


# --- reading ----------------------------------------------------------------------------------
def _read_file(path, what: str) -> bytes:
    path = Path(path)
    if not path.is_file():
        raise BankFormatError([f"the {what} file does not exist or is not a regular file"])
    try:
        return path.read_bytes()
    except OSError:
        raise BankFormatError([f"the {what} file cannot be read"]) from None


def _parse(data: bytes, what: str) -> Any:
    try:
        return parse_strict_json(data)
    except ValueError:
        raise BankFormatError([f"the {what} file is not strict UTF-8 JSON"]) from None


def _read_tracked(path, what: str, pattern: re.Pattern, id_key: str, check) -> Loaded:
    name = Path(path).name
    if not (name.endswith(_JSON) and pattern.fullmatch(name[: -len(_JSON)])):
        raise BankFormatError([f"the {what} file name is not <{what} id>.json"])
    data = _read_file(path, what)
    content = _parse(data, what)
    found = check(content)
    if not found and content[id_key] != name[: -len(_JSON)]:
        found = [f"{what}.{id_key} is not the file name"]
    if found:
        raise BankFormatError(found)
    return Loaded(content, rule_t_sha256(data))


def read_bank(path) -> Loaded:
    """`E2-BANK-v<N>.json` (rule T)."""
    return _read_tracked(path, "bank", BANK_ID, "bank_id", bank_violations)


def read_answer_key(path) -> Loaded:
    """`E2-KEY-v<N>.json` (rule T)."""
    return _read_tracked(path, "key", KEY_ID, "key_id", answer_key_violations)


def read_pilot(path) -> Loaded:
    """`E2-PILOT-v<N>.json` (rule T)."""
    return _read_tracked(path, "pilot", PILOT_ID, "pilot_id", pilot_violations)


def read_profile(path) -> Loaded:
    """`E2-PROFILE-v<N>.json` (rule T); its `version` is the file id."""
    return _read_tracked(path, "profile", PROFILE_ID, "version", profile_violations)


def read_vocabulary(path) -> Loaded:
    """`E2-VOCAB-v<N>.json` (rule T)."""
    return _read_tracked(path, "vocabulary", VOCABULARY_ID, "vocabulary_id", vocabulary_violations)


def read_bundle(path) -> Loaded:
    """A data bundle (untracked; rule B)."""
    data = _read_file(path, "bundle")
    content = _parse(data, "bundle")
    found = bundle_violations(content)
    if found:
        raise BankFormatError(found)
    return Loaded(content, rule_b_sha256(data))


def catalog_file_name(route_id: str) -> str:
    """BK-6: `catalog-<route_id>.json`."""
    if not _matches(_ROUTE_ID, route_id):
        raise ValueError("route_id is not RS- and 10 lowercase hex digits")
    return f"catalog-{route_id}{_JSON}"


def read_catalog(path) -> Loaded:
    """A frozen route catalog `catalog-<route_id>.json` (untracked; rule B); its route record has
    the `route_id` of the file name."""
    name = Path(path).name
    match = re.fullmatch(r"catalog-(RS-[0-9a-f]{10})\.json", name)
    if match is None:
        raise BankFormatError(["the catalog file name is not catalog-<route_id>.json"])
    data = _read_file(path, "catalog")
    content = _parse(data, "catalog")
    found = catalog_violations(content)
    if not found and content["route"]["route_id"] != match.group(1):
        found = ["catalog.route.route_id is not the file name's route_id"]
    if found:
        raise BankFormatError(found)
    return Loaded(content, rule_b_sha256(data))
