"""E2D-2: the frozen-data assembly program of E2 (W-E2-DATA's program; G2-7).

Contract: `docs/governance/records/decisions/derivation-e2-stage2-data.md` section 3.6 (E2D-2) with
CL-S2-8 (AC(6): every written data bundle passes `runner.check_weather`), CL-S2-9 and section 2 (this
folder is outside EF-6; the frozen data stays outside the repository, in `../e2-freeze-data/`);
SPEC-E2 BK-3, BK-5 and BK-6 (`derivation-spec-e2.md`), SPEC-WX section 6.5 and CL-WX-16 (the BK-5
`weather`), CL-WX-3 and CL-WX-10 (`EV-AREA`), the tracked items TI-61-2 (a simulated forecast is
marked as simulated, with its own `EV-FORECAST`), TI-67-2 (`EV-FORECAST` is exactly
`make_forecast_evidence`) and TI-68-2 (CL-S2-8). The inputs are the ones SPEC-SRC's phase acceptance
(`decision-20261128-spec-src-phase-acceptance.md` section 7) allows: the CWA civil dusk reply and the
tracked CPC station snapshot.

The program **only assembles** frozen files from the product's own functions; it decides no rule
(no rule result, no expected status, no rain-probability class is computed or written) and it never
changes what a product function returned. Two steps:

1. `catalog` (BK-6): `routes.build_catalog(<the frozen route snapshot's AdoptedRoute>,
   "curv-tercile-70-215", stations=<the station list>, station_snapshot_version=..., waypoints=<no
   waypoints>, name=<the route name>)`, written once as `catalog-<route_id>.json`. The route is the
   snapshot read strictly from the caller's snapshot store (`freeze_e2.strict_route`: the store's file
   SHA-256, its request key, the current freeway check method), converted the way the freeze script
   and the Runner convert it; "no waypoints" is BK-6's `waypoints=None` in the only form
   `build_catalog` takes for a `routing` route, an empty list per leg direction (CL-E2-13,
   `freeze_e2.no_waypoints`); the name is the CL-E2-23 (3) route name given by the caller. The station
   list is the FP-1 list of the station snapshot (the tracked
   `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`, SHA-256 `STATIONS_SHA256`), all
   of it: which stations lie along the route is `build_catalog`'s rule (FP-2, FP-3), not this
   program's.
2. `bundle` (BK-5): one data bundle `bundle-<bundle_id>.json` for the questions of the caller's
   question file that name that `bundle_id` (they must share one route, one plan date and one
   weather origin, and name the same closure and control scenarios: a bundle serves them all):
   - `dusk`: WX-4's `dusk_county_names` (the township snapshot, the catalog's last segment) and
     `dusk_for_route` on the table that `sources.dusk.parse_dusk_table` reads from the CWA
     `A-B0062-001` reply, `data_mode = snapshot`; `origin` `real`. A county or a date that is not in
     the table stays `NO_SOURCE`, a day without a usable value `SOURCE_ERROR`; no default time is
     ever put in (H-4). A reply that does not parse is refused (nothing is written).
   - `stations`: SRC-6's `station_inputs(<station snapshot>, plan_date, evidence=True)` (FP-1 list,
     `station_snapshot_version`, FU-6 hours of the plan date, `EV-STATION`); `origin` `real`.
   - `road_events`: SRC-3's `events_for`. Without a `closure` or `control` scenario there is no
     scenario file and no source (`source_available = false`, `origin` `real`; BK-5); with one, the
     events come from W-E2-BANK's hand-written scenario file and are simulated (`EV-ROAD`
     `simulated`, `origin` `simulated`); the scenario file must give events of exactly the named
     kinds on that route and date, otherwise nothing is written. BK-5 never has "a source with no
     event".
   - `weather` (SPEC-WX WX-5 scope (1)): the township forecast snapshot (SRC-4's serialized form; a
     `county` snapshot is refused), the route's `SegmentTowns` (WX-1, written by W-E2-ROUTE),
     `EV-FORECAST` = `make_forecast_evidence(snapshot, source_type=..., source=...)` and `EV-AREA`
     (CL-WX-3: `source_type` `snapshot`, `snapshot_at` the township snapshot's retrieval date,
     `version` its SHA-256, the DD-WX-13 `coverage` text, the caller's source text). The caller
     declares the forecast's origin twice, by the option it uses (`--forecast-real` or
     `--forecast-simulated`) and by the questions' `weather_origin`; the two must agree. A real
     forecast's `EV-FORECAST` is a `snapshot` with the CWA source text; a simulated forecast's is
     `simulated` (`simulated = true`, no time field) with `SIMULATED_FORECAST_SOURCE`, the text
     CL-S2-10 (3) fixes, which says it is not a CWA forecast (TI-61-2, NFR5): simulated data is never
     labelled real.

Checks before anything is written (a refusal leaves nothing written):

- every input file is read once, by the path the caller gives, and its rule-B SHA-256 (the raw bytes)
  must be the one the caller gives; each is parsed by its product reader (`sources.stations.
  load_snapshot`, `routes.towns.load_town_areas` and `segment_towns_from_json`, `sources.dusk.
  parse_dusk_table`, `sources.forecast.snapshot_from_json`, `sources.road_events.parse_scenario`) or,
  for the catalog and the question file, with `bank.py`;
- `bank.py`'s existing checks: `catalog_violations` and `read_catalog` for a catalog,
  `bundle_violations` and `read_bundle` for a bundle, `question_violations` for the questions;
- BK-6 for a bundle, the freeze script's rebuild comparison: `build_catalog` on the strictly read
  route, `CATEGORY_SCHEME`, the bundle's own station list and version, no waypoints and the catalog's
  name gives exactly the given catalog;
- CL-S2-8 (AC(6)): `runner.check_weather` on the bundle's questions, the bundle and the catalog (the
  product readers, a `township` snapshot, `SegmentTowns` that match the catalog (DD-WX-7), the
  questions' `weather_origin`, and `product_rule3_input` builds from it). From `runner` this program
  uses `check_weather` only and changes nothing of it.

Writing: `contracts.freeze_manifest.write_text_once` only (an existing file is never overwritten),
into an existing folder that is not `experiments/e2/freeze/` or `experiments/freeze/` (a catalog and a
bundle hold coordinates: segment ends, station positions, the `SegmentTowns` ends; they belong in
`../e2-freeze-data/`, outside git, BK-5, BK-6). After writing, the file is read back with `bank.py`
and must be the same record with the same SHA-256.

Output (H-2): standard output has the file name, its SHA-256 and counts only; a refusal is printed
on standard error as its rule and a fixed message, never with a coordinate, a name, a time, a path or
a value of the input. The program sends no request, reads no environment variable, opens no GPX file
and no path other than the caller's, and does not log. Its outputs on synthetic inputs are synthetic
and are not E2 results; running it on the real files is W-E2-DATA-RUN.

Imports: the standard library; the product modules `routes` (`build_catalog`, `routes.towns`),
`sources.stations`, `sources.dusk`, `sources.forecast`, `sources.road_events`, `planner.weather`
(`dusk_county_names`, `dusk_for_route`), `planner.rule3_provider` (`make_forecast_evidence`,
`FORECAST_SOURCE`), `plan.texts` (`TX_EV_AREA_COVERAGE`) and `contracts.freeze_manifest`; from
`experiments/e2/` (EF-6, read only): `bank`, `manifest` (`bundle_file_name`), `freeze_e2`
(`strict_route`, `no_waypoints`, `catalog_record`, `catalog_text`) and `runner` (`check_weather`).
No `validator`, no judging function.

Command line (prints counts and SHA-256 only):

    PYTHONPATH=src python experiments/e2_data/build_data.py catalog --snapshot-dir <route snapshot store> \\
        --route-id RS-<10 hex> --name <route name> --stations <station snapshot> \\
        --stations-sha256 <64 hex> --out-dir <existing folder outside git>

    PYTHONPATH=src python experiments/e2_data/build_data.py bundle --bundle-id DB-<NN> \\
        --questions <question file> --questions-sha256 <64 hex> \\
        --catalog <catalog-RS-....json> --catalog-sha256 <64 hex> --snapshot-dir <route snapshot store> \\
        --stations <station snapshot> --stations-sha256 <64 hex> \\
        --areas <town-areas-....json> --areas-sha256 <64 hex> --area-source <EV-AREA source text> \\
        --dusk-reply <A-B0062-001 reply> --dusk-reply-sha256 <64 hex> \\
        --dusk-fetched-at <YYYY-MM-DDTHH:MM:SS+08:00> \\
        --segment-towns <segment-towns-RS-....json> --segment-towns-sha256 <64 hex> \\
        (--forecast-real | --forecast-simulated) <forecast snapshot> --forecast-sha256 <64 hex> \\
        [--road-events <scenario file> --road-events-sha256 <64 hex>] --out-dir <existing folder>

The question file is a JSON object with a `questions` list of BK-2 questions (W-E2-BANK's draft).
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

from moto_copilot.contracts.freeze_manifest import parse_strict_json, rule_b_sha256, write_text_once
from moto_copilot.plan.texts import TX_EV_AREA_COVERAGE
from moto_copilot.planner.rule3_provider import FORECAST_SOURCE, make_forecast_evidence
from moto_copilot.planner.weather import dusk_county_names, dusk_for_route
from moto_copilot.routes import CatalogError, SegmentingError, build_catalog
from moto_copilot.routes.towns import (
    TownAreas,
    load_town_areas,
    segment_towns_from_json,
    segment_towns_to_document,
)
from moto_copilot.sources import dusk as src_dusk
from moto_copilot.sources import forecast as src_forecast
from moto_copilot.sources import road_events as src_road
from moto_copilot.sources import stations as src_stations

REPO_ROOT = Path(__file__).resolve().parents[2]
_E2_DIR = REPO_ROOT / "experiments" / "e2"


def _load_e2_modules():
    """The E2 modules of `experiments/e2/` (EF-6, read only), imported by name as the Runner's tests
    do. `report.py` imports `metrics`, which is also the name of `experiments/e1_lite/metrics.py`
    (#51 C-5): any `metrics` or `report` already loaded is set aside while the E2 modules load and put
    back afterwards, so neither the E1 nor the E2 modules see the other's."""
    set_aside = {name: sys.modules.pop(name) for name in ("metrics", "report") if name in sys.modules}
    sys.path.insert(0, str(_E2_DIR))
    try:
        import bank as e2_bank
        import freeze_e2 as e2_freeze
        import manifest as e2_manifest
        import runner as e2_runner
    finally:
        sys.path.remove(str(_E2_DIR))
        for name in ("metrics", "report"):
            sys.modules.pop(name, None)
        sys.modules.update(set_aside)
    return e2_bank, e2_manifest, e2_freeze, e2_runner


bank, e2m, freeze_e2, _runner = _load_e2_modules()
check_weather = _runner.check_weather          # CL-S2-8: the only name of `runner` used here

__all__ = [
    "CATEGORY_SCHEME",
    "SIMULATED_FORECAST_SOURCE",
    "STATIONS_SHA256",
    "BuildRefused",
    "Written",
    "check_bundle",
    "make_bundle",
    "make_catalog",
    "main",
    "questions_of",
    "station_list",
    "write_bundle",
    "write_catalog",
]

CATEGORY_SCHEME = "curv-tercile-70-215"
"""BK-6: the E1 freeze's `category_scheme` (`experiments/freeze/FM-20261120-01.json`; a test compares)."""

STATIONS_SHA256 = "b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1"
"""SHA-256 of the tracked `stations-cpc-20261128.json` (section 3.6 (1)); the caller gives it as
`--stations-sha256` and the program compares it with the bytes it reads."""

DATA_MODE = "snapshot"        # section 3.6 (2): the dusk Evidence of a frozen table is a snapshot
REAL, SIMULATED = "real", "simulated"
REAL_FORECAST_SOURCE = FORECAST_SOURCE
SIMULATED_FORECAST_SOURCE = "E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）"
"""`source` of a simulated forecast's `EV-FORECAST`: exactly the text CL-S2-10 (3) fixes (TI-61-2, NFR5)."""
ROAD_EVENT_SCENARIOS = ("closure", "control")
_FORECAST_SOURCE_TYPE = {REAL: "snapshot", SIMULATED: "simulated"}
_ROUTE_ID = re.compile(r"RS-[0-9a-f]{10}")
_BUNDLE_ID = re.compile(r"DB-[0-9]{2}")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+08:00")
_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
NO_WRITE_DIRECTORIES = ("experiments/e2/freeze", "experiments/freeze")


class BuildRefused(Exception):
    """The program refused. `reason` names the rule; the message is fixed text and never carries a
    coordinate, a name, a time, a path or a value of the input. `written` is True only when the
    refusal came after the file was written (the read-back check); the file is then left as it is."""

    def __init__(self, reason: str, message: str, *, written: bool = False):
        super().__init__(f"{reason}: {message}")
        self.reason = reason
        self.written = written


class Written(NamedTuple):
    """One written file: its name, its rule-B SHA-256 and counts (nothing else)."""

    file: str
    sha256: str
    counts: dict


# ================================================================ inputs

def _read(path, sha256: str, what: str) -> bytes:
    """The bytes of the caller's file, whose rule-B SHA-256 must be `sha256`."""
    if not (isinstance(sha256, str) and _HEX64.fullmatch(sha256)):
        raise BuildRefused("invalid_argument", f"the {what} SHA-256 is not 64 lowercase hex digits")
    target = Path(path)
    if not target.is_file():
        raise BuildRefused("input_missing", f"the {what} file does not exist or is not a regular file")
    try:
        data = target.read_bytes()
    except OSError:
        data = None
    if data is None:
        raise BuildRefused("input_missing", f"the {what} file cannot be read")
    if rule_b_sha256(data) != sha256:
        raise BuildRefused("input_sha256", f"the {what} file's SHA-256 is not the given one")
    return data


def _parsed(reader, data: bytes, reason: str, message: str):
    """`reader(data)`; any refusal of the product reader becomes one fixed BuildRefused (no chain)."""
    value, ok = None, True
    try:
        value = reader(data)
    except (TypeError, ValueError, KeyError):
        ok = False
    if not ok:
        raise BuildRefused(reason, message)
    return value


def read_station_snapshot(data: bytes) -> dict:
    return _parsed(src_stations.load_snapshot, data, "stations", "the station snapshot does not pass SRC-6's checks")


def read_town_areas(data: bytes) -> TownAreas:
    return _parsed(load_town_areas, data, "areas", "the township snapshot does not pass WX-1's checks")


def read_segment_towns(data: bytes):
    return _parsed(segment_towns_from_json, data, "segment_towns", "the SegmentTowns file does not read")


def read_forecast(data: bytes):
    return _parsed(src_forecast.snapshot_from_json, data, "forecast", "the forecast snapshot does not read (SRC-4)")


def read_road_scenario(data: bytes):
    return _parsed(src_road.parse_scenario, data, "road_events", "the road event scenario file does not pass SRC-3")


def read_dusk_table(data: bytes, fetched_at: str):
    """SRC-5's table of the CWA reply received at `fetched_at` (`YYYY-MM-DDTHH:MM:SS+08:00`, the
    Evidence time format of BK-5)."""
    if not (isinstance(fetched_at, str) and _STAMP.fullmatch(fetched_at)):
        raise BuildRefused("invalid_argument", "the dusk reply's fetched_at is not YYYY-MM-DDTHH:MM:SS+08:00")
    moment, ok = None, True
    try:
        moment = dt.datetime.fromisoformat(fetched_at)
    except ValueError:
        ok = False
    if not ok:
        raise BuildRefused("invalid_argument", "the dusk reply's fetched_at is not a real time")
    return _parsed(lambda raw: src_dusk.parse_dusk_table(raw, fetched_at=moment), data, "dusk",
                   "the civil dusk reply does not parse (SRC-5)")


def questions_of(content: Any, bundle_id: str) -> list[dict]:
    """The questions of the question file (`{"questions": [...]}`, W-E2-BANK's draft) that name
    `bundle_id`. Every question of the file must pass `bank.question_violations` (BK-2, formal `Q..`
    or Pilot `P.` ids) and the ids must not repeat; at least one question names the bundle, and the
    questions of the bundle share one route, trip type, plan date and weather origin and name the
    same closure and control scenarios (one bundle serves them all; BK-3, BK-5)."""
    if not (isinstance(bundle_id, str) and _BUNDLE_ID.fullmatch(bundle_id)):
        raise BuildRefused("invalid_argument", "the bundle_id is not DB- and two digits")
    if type(content) is not dict or type(content.get("questions")) is not list:
        raise BuildRefused("questions", "the question file is not an object with a questions list")
    questions = content["questions"]
    for question in questions:
        if bank.question_violations(question) and bank.question_violations(question, pilot=True):
            raise BuildRefused("questions", "a question of the question file does not conform to BK-2")
    ids = [q["question_id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise BuildRefused("questions", "a question_id appears more than once in the question file")
    selected = [copy.deepcopy(q) for q in questions if q["bundle_id"] == bundle_id]
    if not selected:
        raise BuildRefused("questions", "no question of the question file names this bundle_id")
    for field in ("route_id", "trip_type", "plan_date", "weather_origin"):
        if len({q[field] for q in selected}) != 1:
            raise BuildRefused("questions", f"the questions of one bundle do not share one {field}")
    if len({tuple(sorted(set(q["scenario"]) & set(ROAD_EVENT_SCENARIOS))) for q in selected}) != 1:
        raise BuildRefused("questions", "the questions of one bundle do not name the same closure and "
                           "control scenarios (BK-5)")
    return selected


def read_questions(data: bytes, bundle_id: str) -> list[dict]:
    content = _parsed(parse_strict_json, data, "questions", "the question file is not strict UTF-8 JSON")
    return questions_of(content, bundle_id)


# ================================================================ the catalog (BK-6)

def station_list(snapshot: dict) -> list[dict]:
    """The FP-1 station list of a checked station snapshot, as SRC-6's TL-2 gives it (the list does
    not depend on the plan date: `station_inputs` takes the FP-1 keys of every station in the
    snapshot's order)."""
    return [{key: copy.deepcopy(station[key]) for key in bank.STATION_KEYS} for station in snapshot["stations"]]


def _catalog_of(route, stations: list, station_snapshot_version: str, name) -> dict:
    record, ok = None, True
    try:
        record = freeze_e2.catalog_record(
            build_catalog(route, CATEGORY_SCHEME, stations=stations, station_snapshot_version=station_snapshot_version,
                          waypoints=freeze_e2.no_waypoints(route), name=name))
    except (CatalogError, SegmentingError):
        ok = False
    if not ok:
        raise BuildRefused("catalog_build", "routes.build_catalog refused the inputs")
    return record


def make_catalog(route, station_snapshot: dict, name) -> dict:
    """BK-6: the route catalog record (`freeze_e2.catalog_record`, the file form) of `route` (the
    strictly read snapshot's AdoptedRoute) with `CATEGORY_SCHEME`, the snapshot's full station list
    and version, no waypoints and `name`; it must pass `bank.catalog_violations`."""
    record = _catalog_of(route, station_list(station_snapshot), station_snapshot["station_snapshot_version"], name)
    if bank.catalog_violations(record):
        raise BuildRefused("catalog_format", "the built catalog does not pass bank.catalog_violations (BK-6)")
    return record


def read_catalog_file(path, data: bytes) -> dict:
    """A frozen catalog file read from its bytes the way `bank.read_catalog` reads it (its name is
    `catalog-<route_id>.json`, strict JSON, `bank.catalog_violations`, the route id of the name), so
    the file is opened only once."""
    match = re.fullmatch(r"catalog-(RS-[0-9a-f]{10})\.json", Path(path).name)
    content = _parsed(parse_strict_json, data, "catalog_format", "the catalog file is not strict UTF-8 JSON")
    if match is None or bank.catalog_violations(content) or content["route"]["route_id"] != match.group(1):
        raise BuildRefused("catalog_format", "the catalog file does not pass bank.py's catalog checks (BK-6)")
    return content


def _strict_route(snapshot_dir, route_id: str):
    if not (isinstance(route_id, str) and _ROUTE_ID.fullmatch(route_id)):
        raise BuildRefused("invalid_argument", "the route_id is not RS- and 10 lowercase hex digits")
    route, ok = None, True
    try:
        _, route = freeze_e2.strict_route(snapshot_dir, route_id)
    except freeze_e2.FreezeRefused:
        ok = False
    if not ok:
        raise BuildRefused("route_snapshot", "the route snapshot is missing, unreadable or not selected in strict "
                           "mode")
    return route


# ================================================================ the bundle (BK-5)

def _hours_record(hours: Mapping) -> dict:
    return {ref: None if periods is None else [[start.isoformat(), end.isoformat()] for start, end in periods]
            for ref, periods in hours.items()}


def _dusk_record(dusk) -> dict:
    return {"civil_dusk": None if dusk.civil_dusk is None else dusk.civil_dusk.isoformat(),
            "unknown_class": dusk.unknown_class,
            "evidence": None if dusk.evidence is None else copy.deepcopy(dusk.evidence), "origin": REAL}


def _road_record(scenario, route_id: str, plan_date: dt.date, named: set) -> dict:
    """BK-5: no scenario file without a closure or control scenario (no source); with one, the
    scenario file's simulated events of exactly the named kinds on this route and date."""
    if not named:
        if scenario is not None:
            raise BuildRefused("road_events", "a road event scenario file is given for questions without a closure "
                               "or control scenario (BK-5: they have no source)")
        road = src_road.no_source()
    else:
        if scenario is None:
            raise BuildRefused("road_events", "questions with a closure or control scenario need the scenario file "
                               "(BK-5)")
        road = src_road.events_for(scenario, route_id, plan_date)
        if not road.source_available or {kind for _, kind in road.events} != named:
            raise BuildRefused("road_events", "the scenario file has no events of exactly the named closure and "
                               "control kinds on this route and plan date (BK-5)")
    return {"source_available": road.source_available, "events": [[event_id, kind] for event_id, kind in road.events],
            "evidence": None if road.evidence is None else copy.deepcopy(road.evidence),
            "origin": SIMULATED if road.source_available else REAL}


def _area_evidence(areas: TownAreas, area_source: str) -> dict:
    """CL-WX-3, CL-WX-10: `EV-AREA` of the township snapshot."""
    if not (isinstance(area_source, str) and area_source.strip()):
        raise BuildRefused("invalid_argument", "the EV-AREA source text is empty")
    retrieved = areas.source.get("retrieved") if isinstance(areas.source, Mapping) else None
    if not (isinstance(retrieved, str) and _DAY.fullmatch(retrieved)):
        raise BuildRefused("areas", "the township snapshot has no retrieval date")
    return {"evidence_id": "EV-AREA", "source": area_source, "source_type": "snapshot", "fetched_at": None,
            "snapshot_at": f"{retrieved}T00:00:00+08:00", "built_at": None, "version": areas.version,
            "coverage": TX_EV_AREA_COVERAGE, "simulated": False}


def _weather_record(forecast, forecast_origin: str, segment_towns, areas: TownAreas, area_source: str) -> dict:
    if forecast_origin not in (REAL, SIMULATED):
        raise BuildRefused("invalid_argument", "the forecast origin is not real or simulated")
    source = REAL_FORECAST_SOURCE if forecast_origin == REAL else SIMULATED_FORECAST_SOURCE
    evidence, ok = None, True
    try:
        evidence = make_forecast_evidence(forecast, source_type=_FORECAST_SOURCE_TYPE[forecast_origin], source=source)
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise BuildRefused("forecast", "the forecast snapshot is not a township snapshot with periods (DD-WX-9)")
    return {"origin": forecast_origin, "snapshot": json.loads(src_forecast.snapshot_to_json(forecast)),
            "segment_towns": segment_towns_to_document(segment_towns), "forecast_evidence": evidence,
            "area_evidence": _area_evidence(areas, area_source)}


def make_bundle(*, bundle_id: str, questions: list, catalog: dict, station_snapshot: dict, areas: TownAreas,
                dusk_table, segment_towns, forecast, forecast_origin: str, road_scenario, area_source: str) -> dict:
    """BK-5: the data bundle record of `bundle_id` for `questions` (from `questions_of`) on the route of
    `catalog` (see the module text for every item). Nothing here judges a rule; every item is the
    product function's output as returned. Raises BuildRefused."""
    first = questions[0]
    route_id = first["route_id"]
    if catalog["route"]["route_id"] != route_id or catalog["route"]["trip_type"] != first["trip_type"]:
        raise BuildRefused("questions", "the questions' route or trip type is not the catalog's")
    plan_date = dt.date.fromisoformat(first["plan_date"])
    if first["weather_origin"] != forecast_origin:
        raise BuildRefused("weather_origin", "the forecast's declared origin is not the questions' weather_origin "
                           "(BK-3)")
    named = set(first["scenario"]) & set(ROAD_EVENT_SCENARIOS)
    product, ok = None, True
    try:
        counties = dusk_county_names(areas, list(catalog["route_segments"]))
        dusk = dusk_for_route(dusk_table, counties, plan_date, data_mode=DATA_MODE)
        stations = src_stations.station_inputs(station_snapshot, plan_date, evidence=True)
        product = (dusk, stations)
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise BuildRefused("product_input", "a product function refused the dusk or station inputs")
    dusk, stations = product
    return {
        "bundle_id": bundle_id,
        "dusk": _dusk_record(dusk),
        "stations": {"stations": stations.fresh_stations(), "station_snapshot_version": stations.station_snapshot_version,
                     "hours": _hours_record(stations.hours), "evidence": copy.deepcopy(stations.evidence),
                     "origin": REAL},
        "road_events": _road_record(road_scenario, route_id, plan_date, named),
        "weather": _weather_record(forecast, forecast_origin, segment_towns, areas, area_source),
    }


def _canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def check_bundle(bundle: dict, questions: list, catalog: dict, route) -> None:
    """The checks before a bundle is written: `bank.bundle_violations` (BK-5); BK-6, the freeze
    script's rebuild comparison (the catalog is what `build_catalog` gives for `route`, the bundle's
    station list and version, no waypoints and the catalog's name); CL-S2-8, `runner.check_weather`
    on the questions, the bundle and the catalog. Raises BuildRefused."""
    if bank.bundle_violations(bundle):
        raise BuildRefused("bundle_format", "the bundle does not pass bank.bundle_violations (BK-5)")
    stations = bundle["stations"]
    rebuilt = _catalog_of(route, stations["stations"], stations["station_snapshot_version"], catalog["route"]["name"])
    if _canonical(rebuilt) != _canonical(catalog):
        raise BuildRefused("catalog_rebuild", "the catalog is not what routes.build_catalog gives for the route and the "
                           "bundle's station list (BK-6)")
    refused = False
    try:  # `check_weather` raises the Runner's RunnerRefused; any refusal of it is a refusal here
        check_weather(questions, {bundle["bundle_id"]: bundle}, {catalog["route"]["route_id"]: catalog})
    except Exception:  # noqa: BLE001 - fail closed; no other name of `runner` is used (CL-S2-8)
        refused = True
    if refused:
        raise BuildRefused("check_weather", "runner.check_weather refuses the bundle's weather for its questions and "
                           "catalog (CL-S2-8)")


# ================================================================ writing

def _inside(path: Path, directory: Path) -> bool:
    child, parent = os.path.normcase(str(path.resolve())), os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent
    except ValueError:  # different drives
        return False


def _target(out_dir, file_name: str) -> Path:
    out = Path(out_dir)
    if any(_inside(out, REPO_ROOT.joinpath(*d.split("/"))) for d in NO_WRITE_DIRECTORIES):
        raise BuildRefused("output_directory", "frozen data holds coordinates and is never written into "
                           "experiments/e2/freeze/ or experiments/freeze/")
    if not out.is_dir():
        raise BuildRefused("output_directory", "the output directory does not exist (it is never created here)")
    target = out / file_name
    if target.exists():
        raise BuildRefused("already_exists", "the output file already exists; it is not overwritten")
    return target


def _write_once(target: Path, text: str) -> str:
    digest, error = None, None
    try:
        digest = write_text_once(target, text)
    except FileExistsError:
        error = BuildRefused("already_exists", "the output file already exists; it is not overwritten")
    except OSError:
        error = BuildRefused("write_failed", "the output file could not be created")
    if error is not None:
        raise error
    return digest


def bundle_text(bundle: dict) -> str:
    return json.dumps(bundle, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_catalog(*, snapshot_dir, route_id: str, name, stations_path, stations_sha256: str, out_dir) -> Written:
    """Step 1: `catalog-<route_id>.json` once (see the module text)."""
    target = _target(out_dir, _catalog_file_name(route_id))
    snapshot = read_station_snapshot(_read(stations_path, stations_sha256, "station snapshot"))
    record = make_catalog(_strict_route(snapshot_dir, route_id), snapshot, name)
    digest = _write_once(target, freeze_e2.catalog_text(record))
    loaded, ok = None, True
    try:
        loaded = bank.read_catalog(target)
    except bank.BankFormatError:
        ok = False
    if not ok or loaded.sha256 != digest or loaded.content != record:
        raise BuildRefused("self_check", "the written catalog does not read back as the same record", written=True)
    counts = {"route_segments": len(record["route_segments"]), "checkpoints": len(record["checkpoints"]),
              "fuel_station_checkpoints": sum(1 for c in record["checkpoints"] if c["kind"] == "fuel_station"),
              "stations_offered": len(snapshot["stations"])}
    return Written(target.name, digest, counts)


def _catalog_file_name(route_id: str) -> str:
    if not (isinstance(route_id, str) and _ROUTE_ID.fullmatch(route_id)):
        raise BuildRefused("invalid_argument", "the route_id is not RS- and 10 lowercase hex digits")
    return bank.catalog_file_name(route_id)


def _bundle_counts(bundle: dict, questions: list) -> dict:
    weather, stations = bundle["weather"], bundle["stations"]
    return {"questions": len(questions), "stations": len(stations["stations"]),
            "stations_without_hours": sum(1 for v in stations["hours"].values() if v is None),
            "road_events": len(bundle["road_events"]["events"]),
            "civil_dusk": "known" if bundle["dusk"]["civil_dusk"] is not None else bundle["dusk"]["unknown_class"],
            "weather_origin": weather["origin"], "forecast_locations": len(weather["snapshot"]["locations"]),
            "segments": weather["segment_towns"]["n_segments"]}


def write_bundle(*, bundle_id: str, questions_path, questions_sha256: str, catalog_path, catalog_sha256: str,
                 snapshot_dir, stations_path, stations_sha256: str, areas_path, areas_sha256: str, area_source: str,
                 dusk_reply_path, dusk_reply_sha256: str, dusk_fetched_at: str, segment_towns_path,
                 segment_towns_sha256: str, forecast_path, forecast_sha256: str, forecast_origin: str,
                 road_events_path=None, road_events_sha256: str | None = None, out_dir) -> Written:
    """Step 2: `bundle-<bundle_id>.json` once (see the module text). Every check runs before the write."""
    if not (isinstance(bundle_id, str) and _BUNDLE_ID.fullmatch(bundle_id)):
        raise BuildRefused("invalid_argument", "the bundle_id is not DB- and two digits")
    target = _target(out_dir, e2m.bundle_file_name(bundle_id))
    questions = read_questions(_read(questions_path, questions_sha256, "question"), bundle_id)
    catalog = read_catalog_file(catalog_path, _read(catalog_path, catalog_sha256, "catalog"))
    route = _strict_route(snapshot_dir, catalog["route"]["route_id"])
    station_snapshot = read_station_snapshot(_read(stations_path, stations_sha256, "station snapshot"))
    areas_data = _read(areas_path, areas_sha256, "township snapshot")
    areas = read_town_areas(areas_data)
    dusk_table = read_dusk_table(_read(dusk_reply_path, dusk_reply_sha256, "dusk reply"), dusk_fetched_at)
    segment_towns = read_segment_towns(_read(segment_towns_path, segment_towns_sha256, "SegmentTowns"))
    forecast = read_forecast(_read(forecast_path, forecast_sha256, "forecast snapshot"))
    if (road_events_path is None) != (road_events_sha256 is None):
        raise BuildRefused("invalid_argument", "the road event scenario file and its SHA-256 go together")
    scenario = None
    if road_events_path is not None:
        scenario = read_road_scenario(_read(road_events_path, road_events_sha256, "road event scenario"))
    bundle = make_bundle(bundle_id=bundle_id, questions=questions, catalog=catalog, station_snapshot=station_snapshot,
                         areas=areas, dusk_table=dusk_table, segment_towns=segment_towns, forecast=forecast,
                         forecast_origin=forecast_origin, road_scenario=scenario, area_source=area_source)
    check_bundle(bundle, questions, catalog, route)
    digest = _write_once(target, bundle_text(bundle))
    read_back, ok = None, True
    try:
        read_back = bank.read_bundle(target)
    except bank.BankFormatError:
        ok = False
    if not ok or read_back.sha256 != digest or read_back.content != bundle:
        raise BuildRefused("self_check", "the written bundle does not read back as the same record", written=True)
    return Written(target.name, digest, _bundle_counts(bundle, questions))


# ================================================================ command line

_CATALOG_OPTIONS = ("--snapshot-dir", "--route-id", "--name", "--stations", "--stations-sha256", "--out-dir")
_BUNDLE_REQUIRED = ("--bundle-id", "--questions", "--questions-sha256", "--catalog", "--catalog-sha256",
                    "--snapshot-dir", "--stations", "--stations-sha256", "--areas", "--areas-sha256",
                    "--area-source", "--dusk-reply", "--dusk-reply-sha256", "--dusk-fetched-at", "--segment-towns",
                    "--segment-towns-sha256", "--forecast-sha256", "--out-dir")
_BUNDLE_FORECAST = ("--forecast-real", "--forecast-simulated")
_BUNDLE_OPTIONAL = ("--road-events", "--road-events-sha256")
USAGE = ("usage: build_data.py catalog " + " ".join(f"{o} <value>" for o in _CATALOG_OPTIONS)
         + " | build_data.py bundle " + " ".join(f"{o} <value>" for o in _BUNDLE_REQUIRED)
         + " (--forecast-real | --forecast-simulated) <value> [--road-events <value> --road-events-sha256 <value>]")


def parse_options(argv) -> tuple[str, dict]:
    """The subcommand and its options, each once and each followed by a value; nothing else. Written by
    hand instead of with argparse, whose help formatting reads the environment (COLUMNS)."""
    args = list(argv)
    if not args or args[0] not in ("catalog", "bundle"):
        raise BuildRefused("usage", USAGE)
    command, rest = args[0], args[1:]
    if len(rest) % 2:
        raise BuildRefused("usage", USAGE)
    allowed = (_CATALOG_OPTIONS if command == "catalog"
               else _BUNDLE_REQUIRED + _BUNDLE_FORECAST + _BUNDLE_OPTIONAL)
    values: dict = {}
    for name, value in zip(rest[0::2], rest[1::2]):
        if name not in allowed or name in values or value.startswith("--"):
            raise BuildRefused("usage", USAGE)
        values[name] = value
    required = _CATALOG_OPTIONS if command == "catalog" else _BUNDLE_REQUIRED
    if any(name not in values for name in required):
        raise BuildRefused("usage", USAGE)
    if command == "bundle":
        if sum(1 for name in _BUNDLE_FORECAST if name in values) != 1:
            raise BuildRefused("usage", USAGE)
        if ("--road-events" in values) != ("--road-events-sha256" in values):
            raise BuildRefused("usage", USAGE)
    return command, values


def _run(command: str, o: dict) -> Written:
    if command == "catalog":
        return write_catalog(snapshot_dir=o["--snapshot-dir"], route_id=o["--route-id"], name=o["--name"],
                             stations_path=o["--stations"], stations_sha256=o["--stations-sha256"],
                             out_dir=o["--out-dir"])
    origin = REAL if "--forecast-real" in o else SIMULATED
    return write_bundle(bundle_id=o["--bundle-id"], questions_path=o["--questions"],
                        questions_sha256=o["--questions-sha256"], catalog_path=o["--catalog"],
                        catalog_sha256=o["--catalog-sha256"], snapshot_dir=o["--snapshot-dir"],
                        stations_path=o["--stations"], stations_sha256=o["--stations-sha256"],
                        areas_path=o["--areas"], areas_sha256=o["--areas-sha256"], area_source=o["--area-source"],
                        dusk_reply_path=o["--dusk-reply"], dusk_reply_sha256=o["--dusk-reply-sha256"],
                        dusk_fetched_at=o["--dusk-fetched-at"], segment_towns_path=o["--segment-towns"],
                        segment_towns_sha256=o["--segment-towns-sha256"],
                        forecast_path=o["--forecast-real"] if origin == REAL else o["--forecast-simulated"],
                        forecast_sha256=o["--forecast-sha256"], forecast_origin=origin,
                        road_events_path=o.get("--road-events"), road_events_sha256=o.get("--road-events-sha256"),
                        out_dir=o["--out-dir"])


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        command, options = parse_options(sys.argv[1:] if argv is None else argv)
        written = _run(command, options)
    except BuildRefused as error:  # fixed reason and message, never a value
        print(f"build_data: refused{' after writing' if error.written else ''}: {error}", file=sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - the type only: a message may hold a path or a value
        print(f"build_data: failed ({type(error).__name__})", file=sys.stderr)
        return 1
    print(f"{written.file} sha256={written.sha256} " + " ".join(f"{k}={v}" for k, v in written.counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
