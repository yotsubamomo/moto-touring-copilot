"""Synthetic inputs of the formal entry for the CONF-1 tests (SPEC-CONF v1 §6.1). Nothing here comes
from ride data, from a real configuration or from a file outside the repository.

- Coordinates are invented values next to 10 deg N, 20 deg E (far from Taiwan); times are invented
  moments in 2030 (CL-CONF-3); place names begin with 「合成」.
- Every file is written under the `tmp_path` of the test that asks for it, by the functions below:
  the configuration (`moto-app-config/1`), the Rider Profile file, the anchor file, the vocabulary,
  the knowledge base, the forecast snapshot (`sources.forecast.snapshot_to_json`), the dusk table
  (`sources.dusk.table_to_json`), the township file, the road event scenario (simulated, as every
  scenario is) and the history store (`history.store.ProfileStore` with the synthetic rides of
  `tests/history_synthetic.py`, which are also 10 deg N, 20 deg E and 2030). The route snapshot folder
  is an empty folder.
- No `.gpx` file is written: the rides of the store are bytes built in memory, and the store keeps
  its own copies under `tmp_path`.
- The planner reference is a synthetic name under `docs/governance/records/`; no authorization is
  read or implied, and the tests never set a real key (only fake strings such as
  `sk-test-not-a-key`).
"""
from __future__ import annotations

import json
import shutil
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import history_synthetic as H
from moto_copilot.history.store import ProfileStore
from moto_copilot.sources import dusk, forecast

TAIPEI = timezone(timedelta(hours=8))
NOW = datetime(2030, 5, 1, 9, 0, tzinfo=TAIPEI)
STORE_NOW = datetime(2030, 4, 20, 1, 0, tzinfo=timezone.utc)
PLAN_DATE = date(2030, 5, 2)
LAT0, LON0 = 10.0, 20.0
FAKE_KEY = "sk-test-not-a-key"
REFERENCE = "docs/governance/records/run/synthetic-conf1-authorization.md"

START_REF, START_NAME = "SYN-CONF1-START", "合成出發點"
PLACE_A, PLACE_B = "SYN-CONF1-A", "SYN-CONF1-B"
ROAD, ROAD_N, ROAD_S = "SYN-CONF1-ROAD", "SYN-CONF1-ROAD-N", "SYN-CONF1-ROAD-S"
NAMES = {PLACE_A: "合成地標甲", PLACE_B: "合成地標乙", ROAD: "合成公路", ROAD_N: "合成北口",
         ROAD_S: "合成南口"}
COUNTY = "合成縣甲"

FILE_NAMES = {"rider_profile": "rider-profile.json", "anchors": "anchors.json",
              "vocabulary": "vocabulary.json", "knowledge": "kb.json", "profile_store": "store",
              "route_snapshots": "route-snapshots", "town_areas": "town-areas.json",
              "forecast": "forecast.json", "dusk": "dusk.json", "road_events": "road-events.json"}


def dumps(document) -> bytes:
    return json.dumps(document, ensure_ascii=False, indent=1).encode("utf-8")


# ================================================================ the documents

def profile_doc(**changes) -> dict:
    document = {"format": "moto-rider-profile/1", "version": "合成-PROFILE-v1", "tank_capacity_l": 13.0,
                "consumption_l_per_100km": 5.0, "reserve_pct": 20, "refuel_duration_min": 10,
                "default_break_interval_min": 60, "default_break_duration_min": 10,
                "start_anchor": {"ref_id": START_REF, "name": START_NAME}}
    document.update(changes)
    return document


def anchors_doc(**changes) -> dict:
    document = {"format": "moto-anchors/1", "anchors_version": "ANCH-v1",
                "anchors": {START_REF: {"lat": LAT0, "lon": LON0},
                            PLACE_A: {"lat": 10.01, "lon": 20.02},
                            PLACE_B: {"lat": 10, "lon": 20.04},
                            ROAD: {"lat": 10.03, "lon": 20.05},
                            ROAD_N: {"lat": 10.035, "lon": 20.05},
                            ROAD_S: {"lat": 10.025, "lon": 20.05}}}
    document.update(changes)
    return document


def vocabulary_doc(**changes) -> dict:
    document = {"format": "moto-vocabulary/1", "vocabulary_version": "VOCAB-v1",
                "sources": [{"name": "合成來源", "url": "https://example.invalid/synthetic-vocabulary",
                             "retrieved": "2030-01-01"}],
                "options": [
                    {"ref_id": PLACE_A, "kind": "landmark", "name": NAMES[PLACE_A], "aliases": ["合成甲"],
                     "entries": []},
                    {"ref_id": PLACE_B, "kind": "landmark", "name": NAMES[PLACE_B], "aliases": [],
                     "entries": []},
                    {"ref_id": ROAD, "kind": "road", "name": NAMES[ROAD], "aliases": [],
                     "entries": [[ROAD_N, NAMES[ROAD_N]], [ROAD_S, NAMES[ROAD_S]]]},
                ]}
    document.update(changes)
    return document


def kb_doc(**changes) -> dict:
    document = {"format": "moto-kb/1", "kb_version": "KB-v1",
                "entries": [{"doc_id": "KB-SYN-RAIN", "title": "合成降雨機率說明", "locator": "合成章節",
                             "source": {"publisher": "合成機關", "url": "https://example.invalid/synthetic-kb",
                                        "retrieved": "2030-01-01"},
                             "excerpt": "合成的說明文字，不是官方警特報。",
                             "tags": ["rule_3_FAIL"], "road_names": [NAMES[ROAD]]}]}
    document.update(changes)
    return document


def forecast_bytes(level: str = "township") -> bytes:
    dataset = "F-D0047-001" if level == "township" else "F-D0047-089"
    start = datetime(2030, 5, 2, 6, 0, tzinfo=TAIPEI)
    periods = tuple(forecast.ForecastPeriod(start + timedelta(hours=3 * k), start + timedelta(hours=3 * (k + 1)),
                                            pop, dataset)
                    for k, pop in enumerate((10, 40, 80, None)))
    snapshot = forecast.ForecastSnapshot(
        level, (forecast.ForecastSource(dataset, datetime(2030, 5, 1, 5, 0, tzinfo=TAIPEI), "a" * 64),),
        (forecast.ForecastLocation("99900101", "合成鄉一", periods),))
    return forecast.snapshot_to_json(snapshot).encode("utf-8")


def dusk_bytes() -> bytes:
    table = dusk.DuskTable(datetime(2030, 5, 1, 5, 0, tzinfo=TAIPEI), "b" * 64,
                           (dusk.DuskCounty(COUNTY, (dusk.DuskDay(PLAN_DATE, time(18, 40, 0)),)),))
    return dusk.table_to_json(table).encode("utf-8")


def _square(lat0: float, lon0: float, size: float) -> list:
    corners = [(lat0, lon0), (lat0, lon0 + size), (lat0 + size, lon0 + size), (lat0 + size, lon0), (lat0, lon0)]
    return [[[lon, lat] for lat, lon in corners]]


def town_areas_doc() -> dict:
    return {"format": "moto-town-areas/1",
            "source": {"dataset": "SYNTHETIC test areas of tests/product_synthetic.py",
                       "resource_url": "synthetic://tests/product_synthetic.py",
                       "raw_sha256": "0" * 64, "retrieved": "2030-01-01",
                       "license": "SYNTHETIC test data, no source", "layer": "SYNTHETIC_LAYER_0000001",
                       "ignored_layers": []},
            "towns": [{"town_code": "99900101", "town_name": "合成鄉一", "county_code": "99901",
                       "county_name": COUNTY, "polygons": [_square(LAT0 - 0.05, LON0 - 0.05, 0.1)]},
                      {"town_code": "99900102", "town_name": "合成鄉二", "county_code": "99901",
                       "county_name": COUNTY, "polygons": [_square(LAT0 - 0.05, LON0 + 0.05, 0.1)]}]}


def scenario_doc() -> dict:
    return {"scenario_id": "RE-901",
            "events": [{"event_id": "RE-901-01", "kind": "closure", "route_id": "RS-0123456789",
                        "date": PLAN_DATE.isoformat(), "source": "simulated", "citation": None}]}


def config_doc(**changes) -> dict:
    document = {"format": "moto-app-config/1", **FILE_NAMES,
                "planner": {"cap_usd": 1.0, "reference": REFERENCE}}
    document.update(changes)
    return document


# ================================================================ the history store

def rides() -> list[bytes]:
    """Three synthetic rides in three curvature categories (the ING-2 test batch)."""
    return [H.curved_gpx(1, 44000.0, turn_deg_per_km=0.0, speed=25.0),
            H.curved_gpx(2, 44000.0, turn_deg_per_km=200.0, speed=20.0, stop_at_m=20000.0, stop_s=60),
            H.curved_gpx(3, 44000.0, turn_deg_per_km=500.0, speed=15.0, stop_at_m=20000.0, stop_s=90)]


def another_ride() -> bytes:
    """A fourth synthetic ride: an update with it builds the next user- version."""
    return H.curved_gpx(4, 44000.0, turn_deg_per_km=100.0, speed=22.0)


_TEMPLATE: dict[str, Path] = {}


def store_template(tmp_path_factory) -> Path:
    """A store with one pace table (`user-01`), built once per test session under pytest's temporary
    folder and copied by `copy_store`."""
    if "store" not in _TEMPLATE:
        folder = tmp_path_factory.mktemp("synthetic-conf1-template") / "store"
        folder.mkdir()
        store = ProfileStore.create(folder)
        store.update(rides(), now=STORE_NOW)
        _TEMPLATE["store"] = folder
    return _TEMPLATE["store"]


def copy_store(template: Path, target: Path) -> Path:
    shutil.copytree(template, target)
    return target


# ================================================================ a world on disk

class World:
    """Every file of one configuration in `folder` (relative paths in the configuration)."""

    def __init__(self, folder: Path, template: Path):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.write("rider_profile", dumps(profile_doc()))
        self.write("anchors", dumps(anchors_doc()))
        self.write("vocabulary", dumps(vocabulary_doc()))
        self.write("knowledge", dumps(kb_doc()))
        self.write("town_areas", dumps(town_areas_doc()))
        self.write("forecast", forecast_bytes())
        self.write("dusk", dusk_bytes())
        self.write("road_events", dumps(scenario_doc()))
        copy_store(template, self.path("profile_store"))
        self.path("route_snapshots").mkdir()
        self.config = config_doc()
        self.config_path = folder / "app-config.json"
        self.write_config()

    def path(self, key: str) -> Path:
        return self.folder / FILE_NAMES[key]

    def write(self, key: str, data: bytes) -> None:
        self.path(key).write_bytes(data)

    def write_config(self, **changes) -> Path:
        self.config.update(changes)
        self.config_path.write_bytes(dumps(self.config))
        return self.config_path
