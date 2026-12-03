"""CONF-1 (Issue #82): the configuration file, the Rider Profile file and the anchor file of the formal
entry (SPEC-CONF v1 §6.1 AC(1), AC(2); DD-CONF-2, DD-CONF-3).

Every input is synthetic (`tests/product_synthetic.py`): coordinates next to 10 deg N, 20 deg E,
times in 2030, names beginning with 「合成」, and every file under `tmp_path`. The marker `SECRET`
below stands for a value that must never reach an error message or a `repr`. No test opens a network
connection, reads a real key or spends anything.
"""
from __future__ import annotations

import builtins
import io
import json
import os
import socket
from pathlib import Path

import pytest

import product_synthetic as P
from moto_copilot.planner.profile import PlaceOption, RiderProfile
from moto_copilot.product import config as C
from moto_copilot.product import files as F
from moto_copilot.product.components import load_components
from moto_copilot.product.config import AppConfig, ConfigError, PlannerSetting, load_config
from moto_copilot.product.files import Anchors, AnchorsError, ProfileFileError, load_anchors, load_rider_profile

SECRET = "SECRET-CONF1"
SECRET_COORD = "24.1234"
SECRET_BITS = (SECRET, SECRET_COORD, "120.5678", "合成住家", "sk-test")


class _NetworkUsed(AssertionError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise _NetworkUsed("network use in a CONF-1 test")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def test_the_network_guard_is_in_effect():
    with pytest.raises(_NetworkUsed):
        socket.create_connection(("127.0.0.1", 9))


def raw(document) -> bytes:
    return json.dumps(document, ensure_ascii=False).encode("utf-8")


def assert_fixed(error: Exception, message: str) -> None:
    """The error's message is exactly the fixed one, it carries no secret, and nothing is chained."""
    assert str(error) == message
    for bit in SECRET_BITS:
        assert bit not in str(error) and bit not in repr(error)
    assert error.__cause__ is None and error.__context__ is None


# ================================================================ AC(1) the Rider Profile file

def test_ac1_a_good_profile_file_is_a_rider_profile():
    profile = load_rider_profile(raw(P.profile_doc()))
    assert type(profile) is RiderProfile
    assert profile.version == "合成-PROFILE-v1" and profile.tank_capacity_l == 13.0
    assert profile.consumption_l_per_100km == 5.0 and profile.reserve_pct == 20
    assert profile.refuel_duration_min == 10
    assert (profile.default_break_interval_min, profile.default_break_duration_min) == (60, 10)
    assert profile.start_anchor == PlaceOption(ref_id=P.START_REF, kind="start_anchor", name=P.START_NAME)


def test_ac1_nullable_profile_values_and_no_start_anchor_are_kept_as_null():
    profile = load_rider_profile(raw(P.profile_doc(tank_capacity_l=None, consumption_l_per_100km=None,
                                                   default_break_interval_min=None,
                                                   default_break_duration_min=None, start_anchor=None)))
    assert profile.tank_capacity_l is None and profile.consumption_l_per_100km is None
    assert profile.default_break_interval_min is None and profile.default_break_duration_min is None
    assert profile.start_anchor is None


def _profile_text(**changes) -> bytes:
    return raw(P.profile_doc(**changes))


def _without(document: dict, key: str) -> dict:
    return {k: v for k, v in document.items() if k != key}


GOOD_PROFILE = json.dumps(P.profile_doc(), ensure_ascii=False)

PROFILE_REJECTIONS = {
    "extra key": (raw({**P.profile_doc(), SECRET: 1}), "file_keys"),
    "missing key": (raw(_without(P.profile_doc(), "refuel_duration_min")), "file_keys"),
    "missing start_anchor": (raw(_without(P.profile_doc(), "start_anchor")), "file_keys"),
    "top level list": (raw([P.profile_doc()]), "file_keys"),
    "repeated key": (GOOD_PROFILE[:-1].encode("utf-8") + b', "reserve_pct": 21}', "duplicate_key"),
    "repeated key in start_anchor": (_profile_text(start_anchor={"ref_id": "x", "name": "y"}).replace(
        b'"name": "y"', b'"name": "y", "name": "z"'), "duplicate_key"),
    "format value": (_profile_text(format="moto-rider-profile/2"), "format"),
    "format type": (_profile_text(format=1), "format"),
    "not utf-8": (GOOD_PROFILE.encode("utf-8").replace("合成".encode("utf-8"), b"\xff\xfe", 1), "not_utf8"),
    "utf-16": (GOOD_PROFILE.encode("utf-16"), "not_utf8"),
    "bom": (b"\xef\xbb\xbf" + GOOD_PROFILE.encode("utf-8"), "not_json"),
    "not json": (b"{format: moto-rider-profile/1}", "not_json"),
    "NaN": (GOOD_PROFILE.replace('"reserve_pct": 20', '"reserve_pct": NaN').encode("utf-8"), "not_json"),
    "Infinity": (GOOD_PROFILE.replace('"tank_capacity_l": 13.0', '"tank_capacity_l": Infinity').encode(),
                 "not_json"),
    "-Infinity": (GOOD_PROFILE.replace('"consumption_l_per_100km": 5.0',
                                       '"consumption_l_per_100km": -Infinity').encode(), "not_json"),
    "1e400": (GOOD_PROFILE.replace('"reserve_pct": 20', '"reserve_pct": 1e400').encode(), "values"),
    "start_anchor list": (_profile_text(start_anchor=[P.START_REF, P.START_NAME]), "start_anchor"),
    "start_anchor extra key": (_profile_text(start_anchor={"ref_id": "a", "name": "b", "lat": 24.1234}),
                               "start_anchor"),
    "start_anchor missing name": (_profile_text(start_anchor={"ref_id": "a"}), "start_anchor"),
    "start_anchor string": (_profile_text(start_anchor=SECRET), "start_anchor"),
    "start_anchor reserved code": (_profile_text(start_anchor={"ref_id": "turnaround", "name": "合成"}),
                                   "values"),
    "start_anchor empty code": (_profile_text(start_anchor={"ref_id": "", "name": "合成"}), "values"),
    "start_anchor control code": (_profile_text(start_anchor={"ref_id": "a\u0001", "name": "合成"}), "values"),
    "start_anchor empty name": (_profile_text(start_anchor={"ref_id": SECRET, "name": ""}), "values"),
    "start_anchor name int": (_profile_text(start_anchor={"ref_id": SECRET, "name": 1}), "values"),
    "version empty": (_profile_text(version=""), "values"),
    "version int": (_profile_text(version=1), "values"),
    "tank zero": (_profile_text(tank_capacity_l=0), "values"),
    "tank negative": (_profile_text(tank_capacity_l=-1.5), "values"),
    "tank text": (_profile_text(tank_capacity_l="13"), "values"),
    "tank bool": (_profile_text(tank_capacity_l=True), "values"),
    "consumption zero": (_profile_text(consumption_l_per_100km=0.0), "values"),
    "reserve zero": (_profile_text(reserve_pct=0), "values"),
    "reserve 100": (_profile_text(reserve_pct=100), "values"),
    "reserve null": (_profile_text(reserve_pct=None), "values"),
    "reserve bool": (_profile_text(reserve_pct=True), "values"),
    "refuel zero": (_profile_text(refuel_duration_min=0), "values"),
    "refuel float": (_profile_text(refuel_duration_min=10.5), "values"),
    "refuel null": (_profile_text(refuel_duration_min=None), "values"),
    "refuel bool": (_profile_text(refuel_duration_min=True), "values"),
    "break interval zero": (_profile_text(default_break_interval_min=0), "values"),
    "break interval float": (_profile_text(default_break_interval_min=1.5), "values"),
    "break duration negative": (_profile_text(default_break_duration_min=-10), "values"),
    "break duration text": (_profile_text(default_break_duration_min=SECRET), "values"),
}


@pytest.mark.parametrize("case", sorted(PROFILE_REJECTIONS))
def test_ac1_every_profile_rule_rejects_the_whole_file_with_a_fixed_message(case):
    data, rule = PROFILE_REJECTIONS[case]
    with pytest.raises(ProfileFileError) as caught:
        load_rider_profile(data)
    assert caught.value.rule == rule
    assert_fixed(caught.value, F.PROFILE_MESSAGES[rule])
    assert repr(caught.value) == f"ProfileFileError(rule={rule!r})"


def test_ac1_the_profile_cases_differ_from_a_good_file_only_where_named():
    load_rider_profile(GOOD_PROFILE.encode("utf-8"))
    for case in ("NaN", "Infinity", "-Infinity", "1e400", "bom"):
        assert PROFILE_REJECTIONS[case][0] != GOOD_PROFILE.encode("utf-8")


@pytest.mark.parametrize("value", [GOOD_PROFILE, bytearray(GOOD_PROFILE.encode("utf-8")), None])
def test_ac1_load_rider_profile_takes_bytes_only(value):
    with pytest.raises(ProfileFileError) as caught:
        load_rider_profile(value)
    assert caught.value.rule == "bytes"


# ================================================================ AC(1) the anchor file

def test_ac1_a_good_anchor_file_keeps_the_values_as_written():
    anchors = load_anchors(raw(P.anchors_doc()))
    assert isinstance(anchors, Anchors) and len(anchors) == 6
    assert list(anchors) == list(P.anchors_doc()["anchors"])
    assert dict(anchors[P.PLACE_A]) == {"lat": 10.01, "lon": 20.02}
    assert type(anchors[P.PLACE_B]["lat"]) is int and anchors[P.PLACE_B]["lat"] == 10  # no conversion
    assert anchors.anchors_version == "ANCH-v1"
    assert anchors.version == __import__("hashlib").sha256(raw(P.anchors_doc())).hexdigest()
    with pytest.raises(TypeError):
        anchors[P.PLACE_A]["lat"] = 0  # read-only
    with pytest.raises(TypeError):
        anchors._items[P.PLACE_A] = {}  # noqa: SLF001 - the mapping itself is read-only too


def test_ac1_anchor_boundaries_and_an_empty_list_are_accepted():
    edge = {"a" * 64: {"lat": 90, "lon": 180}, "b": {"lat": -90, "lon": -180}, "c": {"lat": 0.0, "lon": -0.0}}
    assert len(load_anchors(raw(P.anchors_doc(anchors=edge)))) == 3
    assert len(load_anchors(raw(P.anchors_doc(anchors={})))) == 0
    assert load_anchors(raw(P.anchors_doc(anchors_version="ANCH-v12"))).anchors_version == "ANCH-v12"


def _anchors_text(**changes) -> bytes:
    return raw(P.anchors_doc(**changes))


def _one_anchor(item) -> bytes:
    return raw(P.anchors_doc(anchors={SECRET: item}))


GOOD_ANCHORS = json.dumps(P.anchors_doc(), ensure_ascii=False)

ANCHOR_REJECTIONS = {
    "extra key": (raw({**P.anchors_doc(), "lat": 24.1234}), "file_keys"),
    "missing key": (raw(_without(P.anchors_doc(), "anchors_version")), "file_keys"),
    "top level list": (raw([P.anchors_doc()]), "file_keys"),
    "repeated top key": (GOOD_ANCHORS[:-1].encode("utf-8") + b', "format": "moto-anchors/1"}', "duplicate_key"),
    "repeated ref_id": (GOOD_ANCHORS.replace(f'"{P.PLACE_A}"', f'"{P.PLACE_B}"').encode("utf-8"),
                        "duplicate_key"),
    "repeated lat": (_one_anchor({"lat": 10.0, "lon": 20.0}).replace(b'"lat": 10.0', b'"lat": 10.0, "lat": 24.1234'),
                     "duplicate_key"),
    "format value": (_anchors_text(format="moto-anchors/2"), "format"),
    "format type": (_anchors_text(format=None), "format"),
    "version zero": (_anchors_text(anchors_version="ANCH-v0"), "anchors_version"),
    "version without v": (_anchors_text(anchors_version="ANCH-1"), "anchors_version"),
    "version leading zero": (_anchors_text(anchors_version="ANCH-v01"), "anchors_version"),
    "version int": (_anchors_text(anchors_version=1), "anchors_version"),
    "anchors list": (_anchors_text(anchors=[{"lat": 10, "lon": 20}]), "anchors"),
    "anchors null": (_anchors_text(anchors=None), "anchors"),
    "ref_id empty": (raw(P.anchors_doc(anchors={"": {"lat": 10, "lon": 20}})), "ref_id"),
    "ref_id control": (raw(P.anchors_doc(anchors={"a\u0007b": {"lat": 10, "lon": 20}})), "ref_id"),
    "ref_id 65 characters": (raw(P.anchors_doc(anchors={"a" * 65: {"lat": 10, "lon": 20}})), "ref_id"),
    "item extra key": (_one_anchor({"lat": 10.0, "lon": 20.0, "name": "合成住家"}), "anchor_keys"),
    "item missing lon": (_one_anchor({"lat": 24.1234}), "anchor_keys"),
    "item list": (_one_anchor([24.1234, 120.5678]), "anchor_keys"),
    "item null": (_one_anchor(None), "anchor_keys"),
    "lat 91": (_one_anchor({"lat": 91, "lon": 20}), "lat"),
    "lat -90.5": (_one_anchor({"lat": -90.5, "lon": 20}), "lat"),
    "lat text": (_one_anchor({"lat": "24.1234", "lon": 20}), "lat"),
    "lat bool": (_one_anchor({"lat": True, "lon": 20}), "lat"),
    "lat null": (_one_anchor({"lat": None, "lon": 20}), "lat"),
    "lat 1e400": (_one_anchor({"lat": 10, "lon": 20}).replace(b'"lat": 10', b'"lat": 1e400'), "lat"),
    "lon 181": (_one_anchor({"lat": 10, "lon": 181}), "lon"),
    "lon -180.1": (_one_anchor({"lat": 10, "lon": -180.1}), "lon"),
    "lon bool": (_one_anchor({"lat": 10, "lon": False}), "lon"),
    "lon text": (_one_anchor({"lat": 10, "lon": "120.5678"}), "lon"),
    "lat NaN": (_one_anchor({"lat": 10, "lon": 20}).replace(b'"lat": 10', b'"lat": NaN'), "not_json"),
    "lon Infinity": (_one_anchor({"lat": 10, "lon": 20}).replace(b'"lon": 20', b'"lon": Infinity'), "not_json"),
    "not utf-8": (GOOD_ANCHORS.encode("utf-8").replace(b"moto-anchors", b"moto-\xffnchors"), "not_utf8"),
    "bom": (b"\xef\xbb\xbf" + GOOD_ANCHORS.encode("utf-8"), "not_json"),
    "not json": (b"{anchors: 24.1234}", "not_json"),
}


@pytest.mark.parametrize("case", sorted(ANCHOR_REJECTIONS))
def test_ac1_every_anchor_rule_rejects_the_whole_file_with_a_fixed_message(case):
    data, rule = ANCHOR_REJECTIONS[case]
    with pytest.raises(AnchorsError) as caught:
        load_anchors(data)
    assert caught.value.rule == rule
    assert_fixed(caught.value, F.ANCHORS_MESSAGES[rule])
    assert repr(caught.value) == f"AnchorsError(rule={rule!r})"


@pytest.mark.parametrize("value", [GOOD_ANCHORS, bytearray(GOOD_ANCHORS.encode("utf-8")), None])
def test_ac1_load_anchors_takes_bytes_only(value):
    with pytest.raises(AnchorsError) as caught:
        load_anchors(value)
    assert caught.value.rule == "bytes"


def test_ac1_the_anchors_repr_shows_the_count_only():
    document = P.anchors_doc(anchors={SECRET: {"lat": 24.1234, "lon": 120.5678}})
    anchors = load_anchors(raw(document))
    assert repr(anchors) == "Anchors(anchors=1)" and str(anchors) == "Anchors(anchors=1)"


def test_ac1_every_fixed_message_is_free_of_input_values():
    tables = (F.PROFILE_MESSAGES, F.ANCHORS_MESSAGES, C.CONFIG_MESSAGES)
    for table in tables:
        assert len(set(table.values())) == len(table)  # one message per rule
        for message in table.values():
            assert type(message) is str and message and "{" not in message and "%" not in message
            for bit in SECRET_BITS:
                assert bit not in message


# ================================================================ AC(1) the configuration file

def write_config(folder: Path, document, name: str = "app-config.json") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_bytes(document if type(document) is bytes else raw(document))
    return path


def test_ac1_a_good_configuration_gives_absolute_paths_and_the_planner_setting(tmp_path):
    path = write_config(tmp_path / "conf", P.config_doc())
    config = load_config(path)
    assert type(config) is AppConfig
    for key, name in P.FILE_NAMES.items():
        assert getattr(config, key) == tmp_path / "conf" / name
        assert getattr(config, key).is_absolute()
    assert type(config.planner) is PlannerSetting
    assert (config.planner.cap_usd, config.planner.reference) == (1.0, P.REFERENCE)
    with pytest.raises(Exception):
        config.dusk = tmp_path  # frozen


def test_ac1_null_knowledge_road_events_and_planner_are_none(tmp_path):
    path = write_config(tmp_path, P.config_doc(knowledge=None, road_events=None, planner=None))
    config = load_config(path)
    assert config.knowledge is None and config.road_events is None and config.planner is None
    assert repr(config) == ("AppConfig(rider_profile=True, anchors=True, vocabulary=True, knowledge=False, "
                            "profile_store=True, route_snapshots=True, town_areas=True, forecast=True, dusk=True, "
                            "road_events=False, planner=False)")


def test_ac1_the_config_repr_shows_only_whether_each_key_has_a_value(tmp_path):
    secret_doc = P.config_doc(rider_profile=f"{SECRET}-24.1234.json",
                              planner={"cap_usd": 2.5, "reference": f"docs/governance/records/{SECRET}.md"})
    config = load_config(write_config(tmp_path / SECRET, secret_doc))
    text = repr(config)
    assert text == ("AppConfig(rider_profile=True, anchors=True, vocabulary=True, knowledge=True, "
                    "profile_store=True, route_snapshots=True, town_areas=True, forecast=True, dusk=True, "
                    "road_events=True, planner=True)")
    assert repr(config.planner) == "PlannerSetting()"
    assert SECRET not in text and "2.5" not in text and str(tmp_path) not in text


GOOD_CONFIG = json.dumps(P.config_doc(), ensure_ascii=False)


def _config(**changes) -> bytes:
    return raw(P.config_doc(**changes))


def _planner(**changes) -> bytes:
    planner = {"cap_usd": 1.0, "reference": P.REFERENCE}
    planner.update(changes)
    return raw(P.config_doc(planner=planner))


CONFIG_REJECTIONS = {
    "extra key": (raw({**P.config_doc(), "api_key": "sk-test-SECRET"}), "keys"),
    "missing key": (raw(_without(P.config_doc(), "road_events")), "keys"),
    "missing planner": (raw(_without(P.config_doc(), "planner")), "keys"),
    "top level list": (raw([P.config_doc()]), "keys"),
    "repeated key": (GOOD_CONFIG[:-1].encode("utf-8") + b', "dusk": "SECRET-CONF1.json"}', "duplicate_key"),
    "repeated planner key": (_planner().replace(b'"cap_usd": 1.0', b'"cap_usd": 1.0, "cap_usd": 2.0'),
                             "duplicate_key"),
    "format value": (_config(format="moto-app-config/2"), "format"),
    "format type": (_config(format=["moto-app-config/1"]), "format"),
    "not utf-8": (GOOD_CONFIG.encode("utf-8").replace(b"moto-app-config", b"moto-\xff-config"), "not_utf8"),
    "utf-16": (GOOD_CONFIG.encode("utf-16"), "not_utf8"),
    "bom": (b"\xef\xbb\xbf" + GOOD_CONFIG.encode("utf-8"), "not_json"),
    "not json": (b"{format: SECRET-CONF1}", "not_json"),
    "cap NaN": (_planner().replace(b'"cap_usd": 1.0', b'"cap_usd": NaN'), "not_json"),
    "cap Infinity": (_planner().replace(b'"cap_usd": 1.0', b'"cap_usd": Infinity'), "not_json"),
    "cap 1e400": (_planner().replace(b'"cap_usd": 1.0', b'"cap_usd": 1e400'), "cap_usd"),
    "cap zero": (_planner(cap_usd=0), "cap_usd"),
    "cap negative": (_planner(cap_usd=-0.5), "cap_usd"),
    "cap text": (_planner(cap_usd="2.4"), "cap_usd"),
    "cap bool": (_planner(cap_usd=True), "cap_usd"),
    "cap null": (_planner(cap_usd=None), "cap_usd"),
    "planner extra key": (_planner(key="sk-test-SECRET"), "planner"),
    "planner missing reference": (raw(P.config_doc(planner={"cap_usd": 1.0})), "planner"),
    "planner list": (raw(P.config_doc(planner=[1.0, P.REFERENCE])), "planner"),
    "planner text": (raw(P.config_doc(planner=SECRET)), "planner"),
    "reference elsewhere": (_planner(reference=f"docs/{SECRET}.md"), "reference"),
    "reference absolute": (_planner(reference="/docs/governance/records/run/x.md"), "reference"),
    "reference parent": (_planner(reference="docs/governance/records/../../SECRET-CONF1.md"), "reference"),
    "reference dot": (_planner(reference="docs/governance/records/./x.md"), "reference"),
    "reference folder only": (_planner(reference="docs/governance/records/"), "reference"),
    "reference empty segment": (_planner(reference="docs/governance/records//x.md"), "reference"),
    "reference backslash": (_planner(reference="docs/governance/records\\run\\x.md"), "reference"),
    "reference backslash segment": (_planner(reference="docs/governance/records/run\\x.md"), "reference"),
    "reference url": (_planner(reference="https://example.invalid/docs/governance/records/x"), "reference"),
    "reference int": (_planner(reference=1), "reference"),
}
for _key in ("rider_profile", "anchors", "vocabulary", "profile_store", "route_snapshots", "town_areas",
             "forecast", "dusk"):
    CONFIG_REJECTIONS[f"{_key} empty"] = (_config(**{_key: ""}), "path")
    CONFIG_REJECTIONS[f"{_key} null"] = (_config(**{_key: None}), "path")
    CONFIG_REJECTIONS[f"{_key} int"] = (_config(**{_key: 24}), "path")
    CONFIG_REJECTIONS[f"{_key} list"] = (_config(**{_key: [SECRET]}), "path")
for _key in ("knowledge", "road_events"):
    CONFIG_REJECTIONS[f"{_key} empty"] = (_config(**{_key: ""}), "nullable_path")
    CONFIG_REJECTIONS[f"{_key} int"] = (_config(**{_key: 24}), "nullable_path")
    CONFIG_REJECTIONS[f"{_key} object"] = (_config(**{_key: {"path": SECRET}}), "nullable_path")


@pytest.mark.parametrize("case", sorted(CONFIG_REJECTIONS))
def test_ac1_every_config_rule_rejects_the_whole_file_with_a_fixed_message(tmp_path, case):
    data, rule = CONFIG_REJECTIONS[case]
    path = write_config(tmp_path / SECRET, data, name=f"{SECRET}-config.json")
    with pytest.raises(ConfigError) as caught:
        load_config(path)
    assert caught.value.rule == rule
    assert_fixed(caught.value, C.CONFIG_MESSAGES[rule])
    assert str(tmp_path) not in str(caught.value)
    assert repr(caught.value) == f"ConfigError(rule={rule!r})"


def test_ac1_an_unreadable_configuration_is_a_fixed_error(tmp_path):
    for path in (tmp_path / f"{SECRET}-missing.json", tmp_path):  # no file; a folder
        with pytest.raises(ConfigError) as caught:
            load_config(path)
        assert caught.value.rule == "unreadable"
        assert_fixed(caught.value, C.CONFIG_MESSAGES["unreadable"])


@pytest.mark.parametrize("value", [None, 1, b"app-config.json", ["app-config.json"]])
def test_ac1_load_config_takes_a_path(value):
    with pytest.raises(ConfigError) as caught:
        load_config(value)
    assert caught.value.rule == "path_type"


def test_ac1_accepted_planner_values(tmp_path):
    for cap in (0.01, 3, 24.0):
        config = load_config(write_config(tmp_path, _planner(cap_usd=cap)))
        assert config.planner.cap_usd == cap and type(config.planner.cap_usd) is type(cap)
    for reference in ("docs/governance/records/x.md", "docs/governance/records/run/run-20301231-a_b.md",
                      "docs/governance/records/decisions/decision-1.2.md"):
        assert load_config(write_config(tmp_path, _planner(reference=reference))).planner.reference == reference


# ================================================================ AC(2) paths

def test_ac2_relative_paths_are_resolved_against_the_configuration_folder_not_the_working_folder(
        tmp_path, monkeypatch):
    conf = tmp_path / "conf"
    path = write_config(conf, P.config_doc(vocabulary="../shared/vocabulary.json",
                                           dusk=str(tmp_path / "abs" / "dusk.json")))
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    config = load_config(Path("..") / "conf" / "app-config.json")
    assert config.rider_profile == conf / "rider-profile.json"
    assert config.vocabulary == conf / ".." / "shared" / "vocabulary.json"
    assert config.dusk == tmp_path / "abs" / "dusk.json"
    monkeypatch.chdir(tmp_path)
    assert load_config(path) == config  # the working folder at a later time changes nothing


def test_ac2_a_relative_configuration_path_is_fixed_when_it_is_loaded(tmp_path, monkeypatch):
    write_config(tmp_path / "conf", P.config_doc())
    monkeypatch.chdir(tmp_path)
    config = load_config("conf/app-config.json")
    monkeypatch.chdir(tmp_path / "conf")
    assert config.anchors == tmp_path / "conf" / "anchors.json"
    assert config.anchors.is_absolute()


@pytest.fixture
def template(tmp_path_factory):
    return P.store_template(tmp_path_factory)


def test_ac2_components_read_relative_paths_from_the_configuration_folder(tmp_path, template, monkeypatch):
    world = P.World(tmp_path / "conf", template)
    decoy = P.World(tmp_path / "cwd", template)  # a working folder holding files of the same names
    decoy.write("vocabulary", b"{not json")
    decoy.write("anchors", b"{not json")
    decoy.write("dusk", b"{not json")
    decoy.write("forecast", P.forecast_bytes("county"))
    (decoy.path("profile_store") / "store.json").unlink()
    monkeypatch.chdir(decoy.folder)
    monkeypatch.setenv("ANTHROPIC_API_KEY", P.FAKE_KEY)
    components = load_components(load_config(world.config_path), now=P.NOW)
    assert components.readiness() == ()
    decoy_components = load_components(load_config(decoy.config_path), now=P.NOW)
    assert decoy_components.readiness() == ("vocabulary", "pace", "resolver", "sources", "rule3")


EXPANSIONS = {"tilde": "~/{name}", "dollar": "$MTC_CONF1_DIR/{name}", "percent": "%MTC_CONF1_DIR%/{name}",
              "braces": "${{MTC_CONF1_DIR}}/{name}"}


@pytest.mark.parametrize("style", sorted(EXPANSIONS))
def test_ac2_home_and_environment_variables_are_not_expanded(tmp_path, template, monkeypatch, style):
    world = P.World(tmp_path / "conf", template)
    home = tmp_path / "home"
    home.mkdir()
    (home / "vocabulary.json").write_bytes(P.dumps(P.vocabulary_doc()))
    for variable in ("HOME", "USERPROFILE", "MTC_CONF1_DIR"):
        monkeypatch.setenv(variable, str(home))
    given = EXPANSIONS[style].format(name="vocabulary.json")
    world.write_config(vocabulary=given)
    config = load_config(world.config_path)
    assert config.vocabulary == world.folder / given  # the text is part of the name
    monkeypatch.setenv("ANTHROPIC_API_KEY", P.FAKE_KEY)
    assert load_components(config, now=P.NOW).readiness() == ("vocabulary",)


def test_ac2_a_wildcard_is_not_expanded(tmp_path, template, monkeypatch):
    world = P.World(tmp_path / "conf", template)
    world.write_config(rider_profile="rider-profile*.json", anchors="anchor?.json")
    config = load_config(world.config_path)
    assert config.rider_profile == world.folder / "rider-profile*.json"
    assert config.anchors == world.folder / "anchor?.json"
    monkeypatch.setenv("ANTHROPIC_API_KEY", P.FAKE_KEY)
    assert load_components(config, now=P.NOW).readiness() == ("profile", "resolver")


@pytest.fixture
def open_log(monkeypatch):
    """Records every path opened or looked at through the usual calls."""
    seen: list[tuple[str, str]] = []
    real = {"open": builtins.open, "os_open": os.open, "stat": os.stat, "lstat": os.lstat,
            "listdir": os.listdir, "scandir": os.scandir}

    def logged(kind):
        def call(path, *args, **kwargs):
            seen.append((kind, os.fspath(path) if isinstance(path, (str, os.PathLike)) else repr(path)))
            return real[kind](path, *args, **kwargs)
        return call

    monkeypatch.setattr(builtins, "open", logged("open"))
    monkeypatch.setattr(io, "open", logged("open"))
    monkeypatch.setattr(os, "open", logged("os_open"))
    monkeypatch.setattr(os, "stat", logged("stat"))
    monkeypatch.setattr(os, "lstat", logged("lstat"))
    monkeypatch.setattr(os, "listdir", logged("listdir"))
    monkeypatch.setattr(os, "scandir", logged("scandir"))
    return seen


def test_ac2_the_open_log_records_what_it_must(tmp_path, open_log):
    (tmp_path / "x").write_bytes(b"1")
    (tmp_path / "x").read_bytes()
    os.listdir(tmp_path)
    assert ("open", str(tmp_path / "x")) in open_log and ("listdir", str(tmp_path)) in open_log


def test_ac2_load_config_opens_only_the_configuration_file(tmp_path, template, open_log):
    world = P.World(tmp_path / "conf", template)
    world.write_config(knowledge="missing-kb.json")
    open_log.clear()
    load_config(world.config_path)
    assert open_log == [("open", str(world.config_path))]
    bad = write_config(tmp_path / "bad", _planner(cap_usd=0))
    open_log.clear()
    refused = False
    try:
        load_config(bad)
    except ConfigError:
        refused = True
    seen = list(open_log)
    assert refused and seen == [("open", str(bad))]
