"""CONF-1 (Issue #82): the components of the formal entry and their readiness (SPEC-CONF v1 §6.1
AC(3) to AC(7); DD-CONF-1, DD-CONF-4 to DD-CONF-6).

Every input is synthetic (`tests/product_synthetic.py`): coordinates next to 10 deg N, 20 deg E,
times in 2030, names beginning with 「合成」, the rides of `tests/history_synthetic.py`, and every
file under `tmp_path`. The only key ever set is the fake `sk-test-not-a-key`; no test opens a network
connection, calls a model or spends anything.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import io
import os
import socket
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pytest

import product_synthetic as P
from moto_copilot.history.store import CurrentPace, ProfileStore, StoreBusy, StoreInconsistent
from moto_copilot.kb.store import KnowledgeBase
from moto_copilot.planner.profile import PlaceVocabulary, RiderProfile
from moto_copilot.planner.types import PaceInputs
from moto_copilot.product import components as K
from moto_copilot.product.components import (COMPONENT_CODES, PACE_CHANGED, PACE_NOT_READY, Components,
                                             PaceSummary, load_components, pace_summary_from,
                                             stations_snapshot_path)
from moto_copilot.product.config import load_config
from moto_copilot.product.files import Anchors

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PRODUCT_DIR = SRC / "moto_copilot" / "product"
STATIONS_SHA256 = "b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1"
BE3 = ("planner", "vocabulary", "profile", "pace", "resolver", "sources", "rule3")


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a CONF-1 test")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.fixture(autouse=True)
def fake_key(monkeypatch):
    monkeypatch.setenv(K.API_KEY_NAME, P.FAKE_KEY)


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


@pytest.fixture
def template(tmp_path_factory):
    return P.store_template(tmp_path_factory)


@pytest.fixture
def world(tmp_path, template):
    return P.World(tmp_path / "conf", template)


def components_of(world) -> Components:
    return load_components(load_config(world.config_path), now=P.NOW)


def update_store(world, ride=None) -> str:
    result = ProfileStore.open(world.path("profile_store")).update(
        [ride or P.another_ride()], now=P.STORE_NOW + timedelta(days=1))
    assert result.pace_version is not None
    return result.pace_version


# ================================================================ AC(3) readiness

def test_dd_conf_4_the_codes_are_be3_then_knowledge():
    assert COMPONENT_CODES == BE3 + ("knowledge",)


def test_ac3_a_good_synthetic_configuration_is_ready(world):
    components = components_of(world)
    assert components.readiness() == ()
    assert repr(components) == "Components(ready=8, missing=0)"
    assert type(components.profile) is RiderProfile and type(components.vocabulary) is PlaceVocabulary
    assert type(components.knowledge) is KnowledgeBase and isinstance(components.anchors, Anchors)
    assert components.forecast.for_rule3 and components.town_areas is not None
    assert components.dusk_table is not None and components.road_events is not None
    assert components.stations_snapshot is not None and components.snapshot_store is not None
    assert components.loaded_at == P.NOW


def _missing(world, key):
    world.path(key).unlink()


def _garbage(world, key):
    world.write(key, b"{not json")


def _store_lock(world):
    (world.path("profile_store") / "store.lock").write_bytes(b"")


def _store_inconsistent(world):
    for path in (world.path("profile_store") / "rows").iterdir():
        path.unlink()


def _store_without_table(world):
    import shutil
    shutil.rmtree(world.path("profile_store"))
    world.path("profile_store").mkdir()
    ProfileStore.create(world.path("profile_store"))


def _vocabulary_against_profile(world):
    # the start anchor's name is also a place name (CL-PLN-13 (3))
    world.write("rider_profile", P.dumps(P.profile_doc(start_anchor={"ref_id": P.START_REF,
                                                                    "name": P.NAMES[P.PLACE_A]})))


def _vocabulary_code_is_start_code(world):
    world.write("rider_profile", P.dumps(P.profile_doc(start_anchor={"ref_id": P.PLACE_B, "name": "合成另一點"})))


BREAKS = {
    "planner null": (lambda w: w.write_config(planner=None), ("planner",)),
    "vocabulary missing": (lambda w: _missing(w, "vocabulary"), ("vocabulary",)),
    "vocabulary bad": (lambda w: _garbage(w, "vocabulary"), ("vocabulary",)),
    "vocabulary format": (lambda w: w.write("vocabulary", P.dumps(P.vocabulary_doc(format="moto-vocabulary/2"))),
                          ("vocabulary",)),
    "vocabulary does not fit the profile (name)": (_vocabulary_against_profile, ("vocabulary",)),
    "vocabulary does not fit the profile (code)": (_vocabulary_code_is_start_code, ("vocabulary",)),
    "profile missing": (lambda w: _missing(w, "rider_profile"), ("profile",)),
    "profile bad": (lambda w: _garbage(w, "rider_profile"), ("profile",)),
    "profile reserve 100": (lambda w: w.write("rider_profile", P.dumps(P.profile_doc(reserve_pct=100))),
                            ("profile",)),
    "pace store missing": (lambda w: __import__("shutil").rmtree(w.path("profile_store")), ("pace",)),
    "pace no table": (_store_without_table, ("pace",)),
    "pace StoreBusy": (_store_lock, ("pace",)),
    "pace StoreInconsistent": (_store_inconsistent, ("pace",)),
    "pace store.json bad": (lambda w: (w.path("profile_store") / "store.json").write_bytes(b"{"), ("pace",)),
    "resolver snapshot folder missing": (lambda w: w.path("route_snapshots").rmdir(), ("resolver",)),
    "resolver anchors missing": (lambda w: _missing(w, "anchors"), ("resolver",)),
    "resolver anchors bad": (lambda w: w.write("anchors", P.dumps(P.anchors_doc(anchors_version="v1"))),
                             ("resolver",)),
    "sources dusk missing": (lambda w: _missing(w, "dusk"), ("sources",)),
    "sources dusk bad": (lambda w: _garbage(w, "dusk"), ("sources",)),
    "sources road events bad": (lambda w: _garbage(w, "road_events"), ("sources",)),
    "sources road events missing": (lambda w: _missing(w, "road_events"), ("sources",)),
    "rule3 forecast county": (lambda w: w.write("forecast", P.forecast_bytes("county")), ("rule3",)),
    "rule3 forecast missing": (lambda w: _missing(w, "forecast"), ("rule3",)),
    "rule3 forecast bad": (lambda w: _garbage(w, "forecast"), ("rule3",)),
    "rule3 towns missing": (lambda w: _missing(w, "town_areas"), ("rule3",)),
    "rule3 towns bad": (lambda w: _garbage(w, "town_areas"), ("rule3",)),
    "knowledge missing": (lambda w: _missing(w, "knowledge"), ("knowledge",)),
    "knowledge bad": (lambda w: _garbage(w, "knowledge"), ("knowledge",)),
    "knowledge format": (lambda w: w.write("knowledge", P.dumps(P.kb_doc(format="moto-kb/2"))), ("knowledge",)),
}


@pytest.mark.parametrize("case", list(BREAKS))
def test_ac3_each_broken_item_gives_only_its_code(world, case):
    breaker, codes = BREAKS[case]
    breaker(world)
    components = components_of(world)
    assert components.readiness() == codes
    assert repr(components) == "Components(ready=7, missing=1)"


def test_ac3_a_missing_key_or_an_empty_key_is_planner(world, monkeypatch):
    monkeypatch.delenv(K.API_KEY_NAME)
    assert components_of(world).readiness() == ("planner",)
    monkeypatch.setenv(K.API_KEY_NAME, "")
    assert components_of(world).readiness() == ("planner",)
    monkeypatch.setenv(K.API_KEY_NAME, P.FAKE_KEY)
    assert components_of(world).readiness() == ()


def test_ac3_the_stations_snapshot_that_cannot_be_read_is_sources(world, monkeypatch, tmp_path):
    monkeypatch.setattr(K, "stations_snapshot_path", lambda: tmp_path / "no-stations.json")
    assert components_of(world).readiness() == ("sources",)
    (tmp_path / "no-stations.json").write_bytes(b"{}")
    assert components_of(world).readiness() == ("sources",)


def test_ac3_null_knowledge_is_not_missing_and_is_none(world):
    world.write_config(knowledge=None)
    _missing(world, "knowledge")
    components = components_of(world)
    assert components.readiness() == () and components.knowledge is None


def test_ac3_null_road_events_is_ready_without_a_scenario(world):
    world.write_config(road_events=None)
    _missing(world, "road_events")
    components = components_of(world)
    assert components.readiness() == () and components.road_events is None


def test_ac3_a_broken_profile_leaves_the_vocabulary_unchecked_and_ready(world):
    _vocabulary_against_profile(world)
    world.write("rider_profile", P.dumps(P.profile_doc(start_anchor={"ref_id": P.START_REF,
                                                                    "name": P.NAMES[P.PLACE_A]},
                                                       version="")))
    assert components_of(world).readiness() == ("profile",)


def test_ac3_several_broken_items_come_in_be3_order_then_knowledge(world, monkeypatch):
    _garbage(world, "knowledge")
    world.write("forecast", P.forecast_bytes("county"))
    _store_lock(world)
    _garbage(world, "rider_profile")
    monkeypatch.delenv(K.API_KEY_NAME)
    assert components_of(world).readiness() == ("planner", "profile", "pace", "rule3", "knowledge")


def test_ac3_everything_broken_gives_every_code_in_order(tmp_path):
    folder = tmp_path / "empty"
    folder.mkdir()
    (folder / "app-config.json").write_bytes(P.dumps(P.config_doc(planner=None)))
    components = load_components(load_config(folder / "app-config.json"), now=P.NOW)
    assert components.readiness() == COMPONENT_CODES
    assert repr(components) == "Components(ready=0, missing=8)"
    assert components.profile is None and components.vocabulary is None and components.knowledge is None
    assert components.anchors is None and components.dusk_table is None and components.forecast is None
    assert components.vocabulary_names() is None and components.margin_basis() is None
    assert components.profile_summary() is None
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_NOT_READY


def test_ac3_items_other_than_pace_are_fixed_when_loaded(world, monkeypatch):
    components = components_of(world)
    _garbage(world, "vocabulary")
    _garbage(world, "knowledge")
    world.write("forecast", P.forecast_bytes("county"))
    monkeypatch.delenv(K.API_KEY_NAME)
    assert components.readiness() == ()
    assert components_of(world).readiness() == ("planner", "vocabulary", "rule3", "knowledge")


def test_ac3_nothing_of_a_broken_item_is_kept(world):
    world.write("town_areas", b"{")  # the forecast reads, the township file does not
    components = components_of(world)
    assert components.readiness() == ("rule3",)
    assert components.forecast is None and components.town_areas is None
    world2 = world
    _missing(world2, "anchors")
    components = components_of(world2)
    assert components.snapshot_store is None and components.anchors is None


def test_ac3_load_components_checks_its_arguments(world):
    config = load_config(world.config_path)
    with pytest.raises(TypeError):
        load_components(world.config_path, now=P.NOW)
    with pytest.raises(TypeError):
        load_components(config, now=P.NOW.replace(tzinfo=None))
    with pytest.raises(TypeError):
        load_components(config, now="2030-05-01T09:00:00+08:00")
    with pytest.raises(TypeError):
        Components(config, P.NOW)


# ================================================================ AC(4) pace (DD-CONF-5)

def test_ac4_pace_inputs_equal_the_store_current_and_tracks(world):
    components = components_of(world)
    inputs = components.pace_inputs()
    store = ProfileStore.open(world.path("profile_store"))
    current = store.current()
    assert type(inputs) is PaceInputs and repr(inputs) == "PaceInputs(n_categories=3, n_tracks=3)"
    assert inputs.header == current.header and list(inputs.categories) == current.categories
    assert dict(inputs.tracks) == store.tracks(current.header["trip_ids"])
    assert set(inputs.tracks) == set(current.header["trip_ids"]) and len(inputs.tracks) == 3
    assert current.header["pace_version"].startswith("user-")


def test_ac4_an_update_after_readiness_shows_at_the_next_readiness(world):
    components = components_of(world)
    first = components.pace_inputs().header["pace_version"]
    second = update_store(world)
    assert second != first
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()  # the table changed since the last readiness check
    assert str(caught.value) == PACE_CHANGED
    assert caught.value.__cause__ is None and caught.value.__context__ is None
    assert components.readiness() == ()
    inputs = components.pace_inputs()
    current = ProfileStore.open(world.path("profile_store")).current()
    assert inputs.header["pace_version"] == second == current.header["pace_version"]
    assert len(inputs.tracks) == 4 and components.profile_summary().pace_version == second


def test_ac4_the_tracks_are_cached_by_pace_version(world, monkeypatch):
    calls = []
    real = ProfileStore.tracks

    def counted(self, trip_ids):
        calls.append(tuple(trip_ids))
        return real(self, trip_ids)

    monkeypatch.setattr(ProfileStore, "tracks", counted)
    components = components_of(world)
    first = components.pace_inputs()
    again = components.pace_inputs()
    assert len(calls) == 1 and dict(first.tracks) == dict(again.tracks)
    update_store(world)
    components.readiness()
    components.pace_inputs()
    components.pace_inputs()
    assert len(calls) == 2 and len(calls[1]) == 4
    assert list(components._tracks) == [components.pace_inputs().header["pace_version"]]  # noqa: SLF001


def test_ac4_a_busy_store_after_readiness_fails_closed(world):
    components = components_of(world)
    _store_lock(world)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_CHANGED and caught.value.__context__ is None
    assert components.readiness() == ("pace",)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_NOT_READY
    (world.path("profile_store") / "store.lock").unlink()
    assert components.readiness() == ()
    assert type(components.pace_inputs()) is PaceInputs


def test_ac4_an_inconsistent_store_after_readiness_fails_closed(world):
    components = components_of(world)
    _store_inconsistent(world)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_CHANGED and caught.value.__cause__ is None
    assert components.readiness() == ("pace",)


def test_ac4_a_change_between_current_and_tracks_fails_closed(world, monkeypatch):
    real = ProfileStore.tracks

    def update_in_between(self, trip_ids):
        tracks = real(self, trip_ids)
        monkeypatch.setattr(ProfileStore, "tracks", real)
        update_store(world)
        return tracks

    components = components_of(world)
    monkeypatch.setattr(ProfileStore, "tracks", update_in_between)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_CHANGED
    assert components._tracks == {}  # noqa: SLF001 - nothing of the failed reading is kept


def test_ac4_a_lock_between_current_and_tracks_fails_closed(world, monkeypatch):
    def locked(self, trip_ids):
        raise StoreBusy()

    components = components_of(world)
    monkeypatch.setattr(ProfileStore, "tracks", locked)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_CHANGED and caught.value.__context__ is None


def test_ac4_a_table_that_disappears_fails_closed(world, monkeypatch):
    components = components_of(world)
    monkeypatch.setattr(ProfileStore, "current", lambda self: None)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_CHANGED


def test_ac4_a_pace_table_that_is_not_a_user_table_is_not_ready(world, monkeypatch):
    real = ProfileStore.current

    def research(self):
        current = real(self)
        return CurrentPace({**current.header, "pace_version": "research-01"}, current.categories, current.rows)

    monkeypatch.setattr(ProfileStore, "current", research)
    assert components_of(world).readiness() == ("pace",)


# ================================================================ AC(5) the summary (R-39-CONF-1)

@pytest.fixture
def app_backend(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "app"))
    import mtc_app.backend as backend  # the test may import the app; the product may not (DD-CONF-1)
    return backend


def _fields(summary) -> tuple:
    return (summary.pace_version, summary.n_trips, summary.n_segments, summary.total_km, summary.min_segments,
            tuple((c.category, c.n_segments, c.n_trips, c.sufficient) for c in summary.categories))


def test_ac5_the_summary_equals_profile_summary_from(world, app_backend):
    components = components_of(world)
    summary = components.profile_summary()
    current = ProfileStore.open(world.path("profile_store")).current()
    expected = app_backend.profile_summary_from(current.header, current.categories, current.rows)
    assert type(summary) is PaceSummary and _fields(summary) == _fields(expected)
    assert _fields(pace_summary_from(current.header, current.categories, None)) == \
        _fields(app_backend.profile_summary_from(current.header, current.categories, None))
    assert repr(summary) == "PaceSummary(n_trips=3, n_segments=120, total_km=119.935, min_segments=30, " \
                            "n_categories=3)"
    assert components.margin_basis() == current.header["margin_basis"]


def _variants(current: CurrentPace) -> dict:
    header, categories, rows = current.header, current.categories, current.rows
    first = dict(categories[0])
    return {
        "good": (header, categories, rows),
        "good without rows": (header, categories, None),
        "scheme quantile": ({**header, "category_scheme": "quantile-3"}, categories, rows),
        "scheme missing": ({k: v for k, v in header.items() if k != "category_scheme"}, categories, rows),
        "scheme spaces": ({**header, "category_scheme": " curv-tercile-10-20"}, categories, rows),
        "scheme five digits": ({**header, "category_scheme": "curv-tercile-10000-20"}, categories, rows),
        "scheme other numbers": ({**header, "category_scheme": "curv-tercile-1-2"}, categories, rows),
        "scheme other numbers without rows": ({**header, "category_scheme": "curv-tercile-1-2"}, categories, None),
        "scheme own numbers, one more part": ({**header, "category_scheme": header["category_scheme"] + "-30"},
                                              categories, rows),
        "scheme own numbers, upper case": ({**header, "category_scheme": header["category_scheme"].upper()},
                                           categories, rows),
        "scheme own numbers, trailing newline": ({**header, "category_scheme": header["category_scheme"] + "\n"},
                                                 categories, rows),
        "no version": ({**header, "pace_version": ""}, categories, rows),
        "n_trips text": ({**header, "n_trips": "3"}, categories, rows),
        "n_trips wrong": ({**header, "n_trips": 2}, categories, rows),
        "repeated trip": ({**header, "trip_ids": [header["trip_ids"][0]] * 3}, categories, rows),
        "min_segments zero": ({**header, "min_segments": 0}, categories, rows),
        "min_segments huge": ({**header, "min_segments": 10 ** 6}, categories, rows),
        "header list": ([header], categories, rows),
        "categories dict": (header, {"C1": 1}, rows),
        "category missing": (header, categories[:2], rows),
        "category repeated": (header, [first, first, categories[2]], rows),
        "category C4": (header, [{**first, "seg_category": "C4"}, *categories[1:]], rows),
        "category count text": (header, [{**first, "n_segments": "1"}, *categories[1:]], rows),
        "category count off": (header, [{**first, "n_segments": first["n_segments"] + 1}, *categories[1:]], rows),
        "rows dict": (header, categories, {"rows": rows}),
        "rows one missing": (header, categories, rows[1:]),
        "rows of another trip": (header, categories, [{**rows[0], "trip_id": "T-9999"}, *rows[1:]]),
    }


def test_ac5_the_rules_are_those_of_profile_summary_from(world, app_backend):
    current = ProfileStore.open(world.path("profile_store")).current()
    outcomes = {}
    for name, (header, categories, rows) in _variants(current).items():
        try:
            expected = ("ok", _fields(app_backend.profile_summary_from(header, categories, rows)))
        except (TypeError, ValueError):
            expected = ("refused",)
        try:
            got = ("ok", _fields(pace_summary_from(header, categories, rows)))
        except ValueError as error:
            assert str(error) == "the pace table cannot be summarised (BE-4, R-39-CONF-1)"
            assert error.__cause__ is None and error.__context__ is None
            got = ("refused",)
        assert got == expected, name
        outcomes[name] = got[0]
    assert outcomes["good"] == outcomes["good without rows"] == outcomes["min_segments huge"] == "ok"
    assert outcomes["scheme quantile"] == outcomes["scheme missing"] == outcomes["scheme five digits"] == "refused"
    assert outcomes["scheme other numbers without rows"] == "ok"
    assert outcomes["scheme own numbers, one more part"] == outcomes["scheme own numbers, upper case"] == \
        outcomes["scheme own numbers, trailing newline"] == "refused"


SCHEMES = {  # each keeps the table's own thresholds where it can, so only the scheme text is wrong
    "quantile": lambda real: "quantile-3",
    "missing": lambda real: None,
    "one more part": lambda real: real + "-30",
    "upper case": lambda real: real.upper(),
    "leading space": lambda real: " " + real,
    "trailing newline": lambda real: real + "\n",
    "prefixed": lambda real: "x-" + real,
    "not text": lambda real: [real],
}


@pytest.mark.parametrize("scheme", list(SCHEMES))
def test_ac5_a_table_with_another_category_scheme_is_not_ready(world, monkeypatch, scheme):
    real = ProfileStore.current

    def other_scheme(self):
        current = real(self)
        header = {k: v for k, v in current.header.items() if k != "category_scheme"}
        text = SCHEMES[scheme](current.header["category_scheme"])
        if text is not None:
            header["category_scheme"] = text
        return CurrentPace(header, current.categories, current.rows)

    components = components_of(world)
    monkeypatch.setattr(ProfileStore, "current", other_scheme)
    assert components.readiness() == ("pace",)
    with pytest.raises(RuntimeError) as caught:
        components.pace_inputs()
    assert str(caught.value) == PACE_NOT_READY
    assert components.margin_basis() is None
    with pytest.raises(ValueError):
        components.profile_summary()
    assert components_of(world).readiness() == ("pace",)


def test_ac5_profile_summary_passes_busy_and_inconsistent_through(world):
    components = components_of(world)
    _store_lock(world)
    with pytest.raises(StoreBusy):
        components.profile_summary()
    (world.path("profile_store") / "store.lock").unlink()
    _store_inconsistent(world)
    with pytest.raises(StoreInconsistent):
        components.profile_summary()


def test_ac5_a_store_without_a_table_has_no_summary(world):
    _store_without_table(world)
    components = components_of(world)
    assert components.profile_summary() is None and components.margin_basis() is None


# ================================================================ AC(6) the station snapshot

def test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package(world):
    path = stations_snapshot_path()
    package = SRC / "moto_copilot" / "sources"
    assert path.parent.parent == Path(K._stations.__file__).parent  # noqa: SLF001
    assert path.resolve() == (package / "snapshots" / "stations-cpc-20261128.json").resolve()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == STATIONS_SHA256 and digest.startswith("b9282ad8") and digest.endswith("65d1")
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch",
                              "src/moto_copilot/sources/snapshots/stations-cpc-20261128.json"],
                             cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert tracked.returncode == 0
    components = components_of(world)
    assert components.stations_sha256 == STATIONS_SHA256


def test_ac6_the_station_snapshot_does_not_depend_on_the_working_folder(world, monkeypatch, tmp_path):
    (tmp_path / "snapshots").mkdir()
    (tmp_path / "snapshots" / "stations-cpc-20261128.json").write_bytes(b"{}")
    monkeypatch.chdir(tmp_path)
    assert components_of(world).stations_sha256 == STATIONS_SHA256


# ================================================================ DD-CONF-6 and what BE-1 shows

def test_dd_conf_6_the_plan_context_types(world):
    components = components_of(world)
    assert type(components.vocabulary) is PlaceVocabulary
    assert components.vocabulary is components.loaded_vocabulary.vocabulary
    assert type(components.knowledge) is KnowledgeBase


def test_be1_vocabulary_names_and_place_names(world):
    components = components_of(world)
    assert components.vocabulary_names() == (P.NAMES[P.PLACE_A], P.NAMES[P.PLACE_B], P.NAMES[P.ROAD])
    assert components.place_name(P.PLACE_A) == P.NAMES[P.PLACE_A]
    assert components.place_name(P.ROAD_S) == P.NAMES[P.ROAD_S]
    assert components.place_name("SYN-CONF1-NONE") is None and components.place_name(None) is None
    assert components.place_name(P.START_REF) is None


def test_be1_without_a_vocabulary_there_are_no_names(world):
    _garbage(world, "vocabulary")
    components = components_of(world)
    assert components.vocabulary_names() is None and components.place_name(P.PLACE_A) is None


# ================================================================ AC(7) environment, files, imports

class _Probe:
    """Stands for the key's value: only its truth may be asked."""

    def __init__(self):
        self.asked = []

    def __bool__(self):
        self.asked.append("bool")
        return True

    def __getattribute__(self, name):
        if name in ("asked", "__class__", "__bool__", "__init__"):
            return object.__getattribute__(self, name)
        raise AssertionError(f"the key's value was used ({name})")

    def __str__(self):
        raise AssertionError("the key's value was turned into text")

    __repr__ = __str__

    def __len__(self):
        raise AssertionError("the key's length was read")

    def __eq__(self, other):
        raise AssertionError("the key's value was compared")

    __hash__ = None


@pytest.fixture
def guard(monkeypatch):
    """`guard.start()`: from then on every read of the environment is counted by name (the key's value
    is a probe) and every file opened for writing fails."""
    state = {"keys": [], "probe": _Probe(), "on": False}
    real_environ = os.environ

    class CountingEnviron(dict):
        def _value(self, key, default=None):
            state["keys"].append(key)
            if key == K.API_KEY_NAME and key in real_environ and real_environ[key]:
                return state["probe"]
            return real_environ.get(key, default)

        def __getitem__(self, key):
            value = self._value(key)
            if value is None:
                raise KeyError(key)
            return value

        def get(self, key, default=None):
            return self._value(key, default)

        def __contains__(self, key):
            state["keys"].append(key)
            return key in real_environ

    def getenv(key, default=None):
        state["keys"].append(key)
        return real_environ.get(key, default)

    real_open, real_os_open = builtins.open, os.open

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wxa+"):
            raise AssertionError("a file was opened for writing")
        return real_open(file, mode, *args, **kwargs)

    def guarded_os_open(path, flags, *args, **kwargs):
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND):
            raise AssertionError("a file was opened for writing")
        return real_os_open(path, flags, *args, **kwargs)

    def start():
        monkeypatch.setattr(os, "environ", CountingEnviron())
        monkeypatch.setattr(os, "getenv", getenv)
        monkeypatch.setattr(builtins, "open", guarded_open)
        monkeypatch.setattr(io, "open", guarded_open)
        monkeypatch.setattr(os, "open", guarded_os_open)
        for name in ("write_text", "write_bytes", "touch", "mkdir", "unlink", "rename", "replace", "rmdir"):
            def refuse(self, *args, _name=name, **kwargs):
                raise AssertionError(f"Path.{_name} was called")
            monkeypatch.setattr(Path, name, refuse)
        state["on"] = True

    state["start"] = start
    return state


def test_ac7_the_guard_catches_what_it_must(guard, tmp_path):
    guard["start"]()
    os.environ.get("PATH")
    os.getenv("HOME")
    assert guard["keys"] == ["PATH", "HOME"]
    assert bool(os.environ.get(K.API_KEY_NAME)) is True and guard["probe"].asked == ["bool"]
    with pytest.raises(AssertionError):
        str(os.environ.get(K.API_KEY_NAME))
    with pytest.raises(AssertionError):
        open(tmp_path / "x", "w")
    with pytest.raises(AssertionError):
        (tmp_path / "y").write_bytes(b"")


def files_of(folder: Path) -> dict:
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def test_ac7_only_the_key_is_read_only_as_a_truth_and_nothing_is_written(world, guard):
    before = files_of(world.folder)
    config = load_config(world.config_path)
    guard["start"]()
    components = load_components(config, now=P.NOW)
    assert components.readiness() == ()
    components.pace_inputs()
    components.pace_inputs()
    components.profile_summary()
    components.vocabulary_names()
    assert set(guard["keys"]) == {K.API_KEY_NAME} and len(guard["keys"]) == 1
    probe = guard["probe"]
    assert probe.asked == ["bool"]
    assert sys.getrefcount(probe) == 3  # the state, the local name and the call: no copy is kept
    for slot in Components.__slots__:
        assert getattr(components, slot, None) is not probe
    assert files_of(world.folder) == before


def test_ac7_without_a_planner_setting_no_environment_variable_is_read(world, guard):
    world.write_config(planner=None)
    config = load_config(world.config_path)
    guard["start"]()
    components = load_components(config, now=P.NOW)
    components.readiness()
    components.pace_inputs()
    assert guard["keys"] == []


def test_ac7_the_readiness_and_repr_carry_no_path_name_or_value(world, monkeypatch):
    components = components_of(world)
    texts = [repr(components), str(components), repr(components.pace_inputs()), repr(components.anchors),
             repr(components.profile_summary()), repr(components.config), repr(components.store)]
    for text in texts:
        for bit in (str(world.folder), P.FAKE_KEY, P.START_NAME, P.NAMES[P.PLACE_A], "10.01", P.REFERENCE):
            assert bit not in text


ALLOWED_PACKAGES = ("plan", "planner", "routing", "routes", "sources", "kb", "history", "pace")


def _module_imports(path: Path, package: str) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package.split(".")[: len(package.split(".")) - node.level + 1]
                names.append(".".join(base + ([node.module] if node.module else [])))
            else:
                names.append(node.module)
    return names


def _dd_conf_1_violations(names: list[str]) -> list[str]:
    bad = []
    for name in names:
        top = name.split(".")[0]
        if top == "moto_copilot":
            parts = name.split(".")
            if len(parts) == 1 or parts[1] not in ALLOWED_PACKAGES + ("product",):
                bad.append(name)
            elif parts[1] == "planner" and len(parts) > 2 and parts[2] == "llm" and \
                    (len(parts) < 4 or parts[3] not in ("budget", "transport", "steps")):
                bad.append(name)
            elif parts[1] == "routing" and len(parts) > 2 and parts[2] in ("valhalla", "http_transport"):
                bad.append(name)
            elif parts[1] == "sources" and len(parts) > 2 and parts[2] == "cwa":
                bad.append(name)
        elif top in ("logging", "anthropic", "experiments", "app", "mtc_app", "mtc_demo", "main") or \
                top not in sys.stdlib_module_names and top != "__future__":
            bad.append(name)
    return bad


def test_dd_conf_1_the_import_checker_catches_what_it_must():
    assert _dd_conf_1_violations(["logging", "anthropic", "experiments.e2", "mtc_app.backend",
                                  "moto_copilot.planner.llm.prompts", "moto_copilot.routing.valhalla",
                                  "moto_copilot.sources.cwa", "moto_copilot.validator", "moto_copilot.ingest",
                                  "requests", "app.mtc_app"]) == [
        "logging", "anthropic", "experiments.e2", "mtc_app.backend", "moto_copilot.planner.llm.prompts",
        "moto_copilot.routing.valhalla", "moto_copilot.sources.cwa", "moto_copilot.validator",
        "moto_copilot.ingest", "requests", "app.mtc_app"]
    assert _dd_conf_1_violations(["os", "moto_copilot.routing", "moto_copilot.history.store",
                                  "moto_copilot.product.config", "__future__"]) == []


@pytest.mark.parametrize("module", ["__init__", "files", "config", "components"])
def test_ac7_ast_the_product_modules_import_only_what_is_allowed(module):
    names = _module_imports(PRODUCT_DIR / f"{module}.py", "moto_copilot.product")
    assert _dd_conf_1_violations(names) == []


def _names(module: str) -> set[str]:
    tree = ast.parse((PRODUCT_DIR / f"{module}.py").read_text(encoding="utf-8"))
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
        {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}


FORBIDDEN_NAMES = {"print", "getenv", "putenv", "environb", "logging", "getLogger", "write_text", "write_bytes",
                   "mkdir", "unlink", "rmdir", "socket", "urlopen", "expanduser", "expandvars", "glob", "rglob",
                   "chdir", "getcwd", "resolve", "cwd", "home"}


@pytest.mark.parametrize("module", ["files", "config", "components"])
def test_ac7_no_logging_print_writes_expansion_or_other_environment(module):
    names = _names(module)
    assert names & FORBIDDEN_NAMES == set()
    assert ("environ" in names) == (module == "components")


@pytest.mark.parametrize("module", ["config", "components"])
def test_ac7_every_open_reads_bytes(module):
    tree = ast.parse((PRODUCT_DIR / f"{module}.py").read_text(encoding="utf-8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
             and n.func.id == "open"]
    assert calls
    for call in calls:
        assert len(call.args) == 2 and isinstance(call.args[1], ast.Constant) and call.args[1].value == "rb"
        assert call.keywords == []


def test_ac7_the_environment_is_read_in_one_place_only():
    tree = ast.parse((PRODUCT_DIR / "components.py").read_text(encoding="utf-8"))
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "environ"]
    assert len(uses) == 1
    function = next(f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "_key_present")
    assert any(n is uses[0] for n in ast.walk(function))


def test_ac7_python_isolated_import_loads_no_llm_no_http_no_logging_and_no_app():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); "
            "import moto_copilot.product.files, moto_copilot.product.config, moto_copilot.product.components; "
            "bad = [m for m in sys.modules if m == 'anthropic' or m.startswith('anthropic.') "
            "or m.startswith('moto_copilot.planner.llm') or m == 'moto_copilot.routing.http_transport' "
            "or m == 'moto_copilot.sources.cwa' "
            "or m in ('logging', 'socket', 'http.client', 'urllib.request', 'ssl') or m.startswith('experiments') "
            "or m.startswith('mtc_') or m == 'main']; "
            "print(bad)")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(SRC)], capture_output=True, text=True,
                         env={"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "[]"


@pytest.mark.parametrize("path", [PRODUCT_DIR / "files.py", PRODUCT_DIR / "config.py",
                                  PRODUCT_DIR / "components.py", ROOT / "tests" / "product_synthetic.py",
                                  ROOT / "tests" / "test_product_files.py", Path(__file__)])
def test_lf_line_endings(path):
    assert b"\r\n" not in path.read_bytes()
