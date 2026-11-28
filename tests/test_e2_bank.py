"""E2-2 (Issue #48): question bank, answer key and frozen data formats (`experiments/e2/bank.py`).

SPEC-E2 v1 BK-1 to BK-7 with CL-E2-4, CL-E2-7 and CL-E2-8
(`docs/governance/records/decisions/derivation-spec-e2.md` section 5.3, Ticket section 6.2,
clarifications in section 14). AC(1) to AC(10) of the Ticket each have named tests below; the H-2
and H-3 checks of the Ticket's high-risk categories are at the end.

Every value here is synthetic. The fixtures in `tests/fixtures/e2/` were written by a generator
with invented names (合成山線, 合成湖, ...), invented ids, one invented date and coordinates near
0 N 0 E (|lat|, |lon| < 1). No GPX, no `data/` file, no `.env` and no network is used; no number
here is an E2 result.
"""
from __future__ import annotations

import ast
import copy
import importlib.util
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments" / "e2" / "bank.py"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"
_SPEC = importlib.util.spec_from_file_location("e2_bank", MODULE_PATH)
bank = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bank)

R1, R2 = "RS-0a1b2c3d4e", "RS-5f6e7d8c9b"
MARK = "MARKER-7731"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


def _load(name: str):
    return json.loads((FIXTURES / name).read_bytes().decode("utf-8"))


_VALID = {
    "bank": _load("E2-BANK-v1.json"),
    "key": _load("E2-KEY-v1.json"),
    "pilot": _load("E2-PILOT-v1.json"),
    "profile": _load("E2-PROFILE-v1.json"),
    "vocabulary": _load("E2-VOCAB-v1.json"),
    "bundles": [_load(p.name) for p in sorted(FIXTURES.glob("bundle-*.json"))],
    "catalogs": [_load(p.name) for p in sorted(FIXTURES.glob("catalog-*.json"))],
}


@pytest.fixture
def s() -> dict:
    """A fresh copy of the whole valid synthetic set, safe to mutate."""
    return copy.deepcopy(_VALID)


def everything(s: dict) -> list[str]:
    """Every check of the module over the whole set."""
    return (bank.bank_data_violations(s["bank"], s["key"], s["profile"], s["bundles"], s["catalogs"])
            + bank.pilot_data_violations(s["pilot"], s["profile"], s["bundles"], s["catalogs"])
            + bank.vocabulary_violations(s["vocabulary"]))


def q(s, qid):
    return next(x for x in s["bank"]["questions"] if x["question_id"] == qid)


def a(s, qid):
    return next(x for x in s["key"]["answers"] if x["question_id"] == qid)


def bundle_of(s, bid):
    return next(x for x in s["bundles"] if x["bundle_id"] == bid)


def catalog_of(s, rid):
    return next(x for x in s["catalogs"] if x["route"]["route_id"] == rid)


def has(messages: list[str], *parts: str) -> bool:
    return any(all(p in m for p in parts) for m in messages)


# Every closed record of the formats: (name, getter of one instance in the valid set, its keys).
RECORDS = [
    ("bank file", lambda s: s["bank"], bank.BANK_KEYS),
    ("key file", lambda s: s["key"], bank.ANSWER_KEY_KEYS),
    ("pilot file", lambda s: s["pilot"], bank.PILOT_KEYS),
    ("question", lambda s: q(s, "Q01"), bank.QUESTION_KEYS),
    ("pilot question", lambda s: s["pilot"]["questions"][0], bank.QUESTION_KEYS),
    ("answer", lambda s: a(s, "Q01"), bank.ANSWER_KEYS),
    ("pilot answer", lambda s: s["pilot"]["answers"][0], bank.ANSWER_KEYS),
    ("expected_rules", lambda s: a(s, "Q01")["expected_rules"], bank.RULE_IDS),
    ("hand_values", lambda s: a(s, "Q01")["hand_values"], bank.HAND_VALUE_KEYS),
    ("rule3_table", lambda s: a(s, "Q01")["rule3_table"], bank.RULE3_TABLE_KEYS),
    ("rule3 segment", lambda s: a(s, "Q01")["rule3_table"]["segments"][0], bank.RULE3_SEGMENT_KEYS),
    ("forecast period", lambda s: a(s, "Q01")["rule3_table"]["forecast"]["SYN-T01"][0],
     bank.FORECAST_PERIOD_KEYS),
    ("town_record_ref", lambda s: a(s, "Q01")["town_record_ref"], bank.TOWN_RECORD_KEYS),
    ("freeway_check", lambda s: a(s, "Q01")["freeway_check"], bank.FREEWAY_CHECK_KEYS),
    ("profile", lambda s: s["profile"], bank.PROFILE_KEYS),
    ("vocabulary file", lambda s: s["vocabulary"], bank.VOCABULARY_KEYS),
    ("place option", lambda s: s["vocabulary"]["options"][0], bank.OPTION_KEYS),
    ("bundle", lambda s: bundle_of(s, "DB-01"), bank.BUNDLE_KEYS),
    ("dusk", lambda s: bundle_of(s, "DB-01")["dusk"], bank.DUSK_KEYS),
    ("stations item", lambda s: bundle_of(s, "DB-01")["stations"], bank.STATIONS_KEYS),
    ("station", lambda s: bundle_of(s, "DB-01")["stations"]["stations"][0], bank.STATION_KEYS),
    ("road_events", lambda s: bundle_of(s, "DB-01")["road_events"], bank.ROAD_EVENTS_KEYS),
    ("evidence", lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"], bank.EVIDENCE_KEYS),
    ("catalog", lambda s: catalog_of(s, R1), bank.CATALOG_KEYS),
]
RECORD_KEY_CASES = [(name, key) for name, _, keys in RECORDS for key in keys]
GETTERS = {name: getter for name, getter, _ in RECORDS}
RECORDS_BY_NAME = {name: {key: None for key in keys} for name, _, keys in RECORDS}


# ================================================================ AC (1)
def test_ac1_valid_synthetic_set_has_no_violation(s):
    assert everything(s) == []
    assert bank.bank_violations(s["bank"]) == []
    assert bank.answer_key_violations(s["key"]) == []
    assert bank.pilot_violations(s["pilot"]) == []
    assert bank.profile_violations(s["profile"]) == []
    assert all(bank.bundle_violations(b) == [] for b in s["bundles"])
    assert all(bank.catalog_violations(c) == [] for c in s["catalogs"])


def test_ac1_readers_accept_every_valid_fixture_file():
    assert bank.read_bank(FIXTURES / "E2-BANK-v1.json").content == _VALID["bank"]
    assert bank.read_answer_key(FIXTURES / "E2-KEY-v1.json").content == _VALID["key"]
    assert bank.read_pilot(FIXTURES / "E2-PILOT-v1.json").content == _VALID["pilot"]
    assert bank.read_profile(FIXTURES / "E2-PROFILE-v1.json").content == _VALID["profile"]
    assert bank.read_vocabulary(FIXTURES / "E2-VOCAB-v1.json").content == _VALID["vocabulary"]
    for path in sorted(FIXTURES.glob("bundle-*.json")):
        assert bank.read_bundle(path).content["bundle_id"] == path.stem[len("bundle-"):]
    for path in sorted(FIXTURES.glob("catalog-*.json")):
        assert bank.read_catalog(path).content["route"]["route_id"] == path.stem[len("catalog-"):]


@pytest.mark.parametrize("name,key", RECORD_KEY_CASES, ids=[f"{n}-{k}" for n, k in RECORD_KEY_CASES])
def test_ac1_every_missing_key_is_refused(s, name, key):
    del GETTERS[name](s)[key]
    assert has(everything(s), f"missing key {key}")


@pytest.mark.parametrize("name", list(GETTERS))
def test_ac1_an_unknown_key_is_refused(s, name):
    GETTERS[name](s)[MARK] = 1
    found = everything(s)
    assert has(found, "closed key set")
    assert not any(MARK in m for m in found)


WRONG_TYPES = [None, [], {}, "x", 1, 1.5, True, [None], {"x": None}]


@pytest.mark.parametrize("name", list(GETTERS))
def test_ac1_wrong_types_give_violations_not_exceptions(name):
    for key in dict(RECORDS_BY_NAME[name]):
        for value in WRONG_TYPES:
            s = copy.deepcopy(_VALID)
            record = GETTERS[name](s)
            if record.get(key) == value:
                continue
            record[key] = value
            found = everything(s)  # a value of the wrong type never raises
            assert isinstance(found, list) and all(isinstance(m, str) for m in found)


ENUM_CASES = [
    ("question.question_type", lambda s, v: q(s, "Q01").__setitem__("question_type", v)),
    ("question.trip_type", lambda s, v: q(s, "Q01").__setitem__("trip_type", v)),
    ("question.scenario", lambda s, v: q(s, "Q01").__setitem__("scenario", [v])),
    ("question.weather_origin", lambda s, v: q(s, "Q01").__setitem__("weather_origin", v)),
    ("answer.expected_status", lambda s, v: a(s, "Q01").__setitem__("expected_status", v)),
    ("answer.expected_rules", lambda s, v: a(s, "Q01")["expected_rules"].__setitem__("2", v)),
    ("answer.missing_items", lambda s, v: a(s, "Q01").__setitem__("missing_items", [v])),
    ("town_null_reason", lambda s, v: a(s, "Q01")["rule3_table"]["segments"][0].update(
        towns=None, town_null_reason=v)),
    ("town_record_ref.manual_check", lambda s, v: a(s, "Q01")["town_record_ref"].__setitem__("manual_check", v)),
    ("freeway_check.result", lambda s, v: a(s, "Q01")["freeway_check"].__setitem__("result", v)),
    ("freeway_check.method", lambda s, v: a(s, "Q01")["freeway_check"].__setitem__("method", v)),
    ("option.kind", lambda s, v: s["vocabulary"]["options"][0].__setitem__("kind", v)),
    ("dusk.unknown_class", lambda s, v: bundle_of(s, "DB-03")["dusk"].__setitem__("unknown_class", v)),
    ("dusk.origin", lambda s, v: bundle_of(s, "DB-01")["dusk"].__setitem__("origin", v)),
    ("stations.origin", lambda s, v: bundle_of(s, "DB-01")["stations"].__setitem__("origin", v)),
    ("road_events.origin", lambda s, v: bundle_of(s, "DB-01")["road_events"].__setitem__("origin", v)),
    ("evidence.source_type", lambda s, v: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("source_type", v)),
    ("road event kind", lambda s, v: bundle_of(s, "DB-02")["road_events"]["events"][0].__setitem__(1, v)),
]


@pytest.mark.parametrize("name,setter", ENUM_CASES, ids=[c[0] for c in ENUM_CASES])
@pytest.mark.parametrize("value", [MARK, "", None, 3])
def test_ac1_a_value_outside_its_enum_is_refused(s, name, setter, value):
    setter(s, value)
    found = everything(s)
    assert has(found, "is not one of its listed values")
    assert not any(MARK in m for m in found)


NOT_PLUS_8 = ["2026-12-10T08:00:00+09:00", "2026-12-10T08:00:00Z", "2026-12-10T08:00:00",
              "2026-12-10T08:00+08:00", "2026-12-10T08:00:00.5+08:00", "2026-12-10 08:00:00+08:00",
              "2026-02-30T08:00:00+08:00"]
TIME_FIELDS = [
    ("question.earliest_departure", lambda s, v: q(s, "Q01").__setitem__("earliest_departure", v)),
    ("question.latest_arrival", lambda s, v: q(s, "Q01").__setitem__("latest_arrival", v)),
    ("pilot question.latest_arrival", lambda s, v: s["pilot"]["questions"][0].__setitem__("latest_arrival", v)),
    ("dusk.civil_dusk", lambda s, v: bundle_of(s, "DB-01")["dusk"].__setitem__("civil_dusk", v)),
    ("station hours open", lambda s, v: bundle_of(s, "DB-01")["stations"]["hours"]["ST-A1"][0].__setitem__(0, v)),
    ("forecast period start", lambda s, v: a(s, "Q01")["rule3_table"]["forecast"]["SYN-T01"][0].__setitem__("start", v)),
    ("forecast period end", lambda s, v: a(s, "Q01")["rule3_table"]["forecast"]["SYN-T01"][0].__setitem__("end", v)),
    ("evidence.snapshot_at", lambda s, v: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("snapshot_at", v)),
]


@pytest.mark.parametrize("name,setter", TIME_FIELDS, ids=[c[0] for c in TIME_FIELDS])
@pytest.mark.parametrize("value", NOT_PLUS_8)
def test_ac1_a_time_that_is_not_plus_8_is_refused(s, name, setter, value):
    setter(s, value)
    assert has(everything(s), "+08:00")


def test_ac1_plan_date_must_be_a_date_and_carry_the_departure(s):
    q(s, "Q01")["plan_date"] = "2026-12-11"
    assert has(everything(s), "earliest_departure is not on plan_date")
    q(s, "Q01")["plan_date"] = "2026/12/10"
    assert has(everything(s), "plan_date is not a YYYY-MM-DD date")


@pytest.mark.parametrize("latest,message", [("08:00", "not after"), ("07:59", "not after")])
def test_ac1_the_window_must_be_open(s, latest, message):
    q(s, "Q01")["latest_arrival"] = f"2026-12-10T{latest}:00+08:00"
    assert has(everything(s), message)


def test_ac1_a_window_over_24_hours_is_refused(s):
    q(s, "Q01")["latest_arrival"] = "2026-12-11T08:00:01+08:00"
    assert has(everything(s), "longer than 24 hours")
    q(s, "Q01")["latest_arrival"] = "2026-12-11T08:00:00+08:00"
    assert everything(s) == []


@pytest.mark.parametrize("value", [-0.1, -1, 100.1, 101, True, False, "50", None, float("nan"), float("inf")])
def test_ac1_start_fuel_pct_outside_0_to_100_is_refused(s, value):
    q(s, "Q01")["start_fuel_pct"] = value
    assert has(everything(s), "start_fuel_pct")


@pytest.mark.parametrize("value", [0, 0.0, 100, 100.0, 55.5])
def test_ac1_start_fuel_pct_0_to_100_is_accepted(s, value):
    q(s, "Q01")["start_fuel_pct"] = value
    assert everything(s) == []


def test_ac1_a_duplicate_question_id_is_refused(s):
    s["bank"]["questions"][1]["question_id"] = "Q01"
    assert has(bank.bank_violations(s["bank"]), "question_id appears more than once")
    s2 = copy.deepcopy(_VALID)
    s2["key"]["answers"][1]["question_id"] = "Q01"
    assert has(bank.answer_key_violations(s2["key"]), "question_id appears more than once")
    s3 = copy.deepcopy(_VALID)
    s3["pilot"]["questions"][1]["question_id"] = "P1"
    assert has(bank.pilot_violations(s3["pilot"]), "question_id appears more than once")


@pytest.mark.parametrize("value", ["Q1", "Q001", "q01", "P1", "Q0a", "Q01\n", 1])
def test_ac1_a_bank_question_id_outside_its_grammar_is_refused(s, value):
    q(s, "Q01")["question_id"] = value
    assert has(bank.bank_violations(s["bank"]), "question_id is not Q and two digits")


@pytest.mark.parametrize("value", ["P10", "Q01", "p1", "P"])
def test_ac1_a_pilot_question_id_outside_its_grammar_is_refused(s, value):
    s["pilot"]["questions"][0]["question_id"] = value
    assert has(bank.pilot_violations(s["pilot"]), "question_id is not P and one digit")


@pytest.mark.parametrize("field,value", [("route_id", "RS-0A1B2C3D4E"), ("route_id", "RG-0a1b2c3d4e"),
                                         ("route_id", "RS-0a1b2c3d4"), ("bundle_id", "DB-1"),
                                         ("bundle_id", "db-01"), ("text", ""), ("route_text", ""),
                                         ("text", 5), ("scenario", "closure")])
def test_ac1_other_question_fields_outside_their_grammar_are_refused(s, field, value):
    q(s, "Q01")[field] = value
    assert has(bank.bank_violations(s["bank"]), field)


def test_ac1_a_scenario_value_twice_is_refused(s):
    q(s, "Q02")["scenario"] = ["closure", "closure"]
    assert has(everything(s), "scenario has a value more than once")


# ================================================================ AC (2)
def test_ac2_question_type_real_trip_is_refused(s):
    q(s, "Q01")["question_type"] = "real_trip"
    found = bank.bank_violations(s["bank"])
    assert has(found, "real_trip is not in v1 (DD-E2-3)")
    s["pilot"]["questions"][0]["question_type"] = "real_trip"
    assert has(bank.pilot_violations(s["pilot"]), "real_trip is not in v1 (DD-E2-3)")


def test_ac2_only_simulated_scenario_is_a_question_type():
    assert bank.QUESTION_TYPES == ("simulated_scenario",)


# ================================================================ AC (3)
def _clone_question(s, source_id: str, new_id: str) -> None:
    question, answer = copy.deepcopy(q(s, source_id)), copy.deepcopy(a(s, source_id))
    question["question_id"] = answer["question_id"] = new_id
    s["bank"]["questions"].append(question)
    s["key"]["answers"].append(answer)


def _drop_question(s, qid: str) -> None:
    s["bank"]["questions"].remove(q(s, qid))
    s["key"]["answers"].remove(a(s, qid))


def _resize(s, n: int) -> None:
    while len(s["bank"]["questions"]) > n:
        questions = s["bank"]["questions"]
        _drop_question(s, questions[-2 if len(questions) > 1 else 0]["question_id"])  # keep Q12 while possible
    extra = 13
    while len(s["bank"]["questions"]) < n:
        _clone_question(s, "Q11", f"Q{extra:02d}")
        extra += 1


@pytest.mark.parametrize("n", [11, 16, 0, 1])
def test_ac3_n_total_outside_12_to_15_is_refused(s, n):
    _resize(s, n)
    assert has(bank.bank_violations(s["bank"]), "N_total is outside 12 to 15")


@pytest.mark.parametrize("n", [12, 13, 14, 15])
def test_ac3_n_total_12_to_15_is_accepted(s, n):
    _resize(s, n)
    assert len(s["bank"]["questions"]) == n
    assert everything(s) == []


def test_ac3_n_weather_sim_4_is_refused_and_3_is_accepted(s):
    q(s, "Q10")["weather_origin"] = "simulated"
    assert bank.n_values(s["bank"])["n_weather_sim"] == 3
    assert everything(s) == []
    q(s, "Q11")["weather_origin"] = "simulated"
    assert bank.n_values(s["bank"])["n_weather_sim"] == 4
    assert has(bank.bank_violations(s["bank"]), "N_weather_sim is more than 3")


def test_ac3_no_expected_infeasible_is_refused(s):
    for answer in s["key"]["answers"]:
        if answer["expected_status"] == "INFEASIBLE":
            answer["expected_status"] = "CONDITIONAL"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "no question is expected INFEASIBLE")


def test_ac3_no_expected_feasible_is_refused(s):
    for answer in s["key"]["answers"]:
        answer["expected_status"] = "INFEASIBLE"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "no question is expected feasible")


@pytest.mark.parametrize("status", ["FEASIBLE", "CONDITIONAL"])
def test_ac3_one_expected_feasible_of_either_kind_is_enough(s, status):
    for answer in s["key"]["answers"]:
        if answer["expected_status"] != "INFEASIBLE":
            answer["expected_status"] = "INFEASIBLE"
    a(s, "Q01")["expected_status"] = status
    assert bank.bank_key_violations(s["bank"], s["key"]) == []


def test_ac3_round_trip_without_the_rule3_fail_question_is_refused(s):
    a(s, "Q07")["expected_rules"]["3"] = "PASS"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "expects rule 3 FAIL")


def test_ac3_round_trip_without_the_missing_forecast_question_is_refused(s):
    a(s, "Q08")["expected_rules"]["3"] = "PASS"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "rule 3 UNKNOWN for a missing forecast")


def test_ac3_a_rule3_unknown_without_a_missing_forecast_is_not_the_required_question(s):
    a(s, "Q08")["missing_items"] = []
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "rule 3 UNKNOWN for a missing forecast")


def test_ac3_a_one_way_rule3_question_does_not_count_for_the_round_trip(s):
    a(s, "Q07")["expected_rules"]["3"] = "PASS"
    a(s, "Q01")["expected_rules"]["3"] = "FAIL"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "expects rule 3 FAIL")


def test_ac3_without_round_trip_the_required_questions_are_not_needed(s):
    for question in list(s["bank"]["questions"]):
        if question["trip_type"] == "round_trip":
            qid = question["question_id"]
            new_q, new_a = copy.deepcopy(q(s, "Q01")), copy.deepcopy(a(s, "Q01"))
            new_q["question_id"] = new_a["question_id"] = qid
            question.clear()
            question.update(new_q)
            answer = a(s, qid)
            answer.clear()
            answer.update(new_a)
    assert bank.counts(s["bank"], s["key"])["n_round_trip"] == 0
    assert bank.bank_key_violations(s["bank"], s["key"]) == []
    assert everything(s) == []


def test_ac3_counts_are_computed_and_n_total_is_real_plus_sim(s):
    counts = bank.counts(s["bank"], s["key"])
    assert tuple(counts) == bank.COUNTS_KEYS
    assert counts == {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2, "n_expected_feasible": 8,
                      "n_expected_infeasible": 4, "n_round_trip": 5}
    assert counts["n_total"] == counts["n_weather_real"] + counts["n_weather_sim"]
    assert counts["n_total"] == counts["n_expected_feasible"] + counts["n_expected_infeasible"]


def test_ac3_counts_refuses_an_invalid_bank(s):
    _resize(s, 11)
    with pytest.raises(bank.BankFormatError):
        bank.counts(s["bank"], s["key"])


def test_ac3_key_must_answer_this_bank(s):
    s["key"]["bank_id"] = "E2-BANK-v2"
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "not the bank's bank_id")
    s2 = copy.deepcopy(_VALID)
    s2["key"]["answers"].pop()
    assert has(bank.bank_key_violations(s2["bank"], s2["key"]), "a question has no answer")
    s3 = copy.deepcopy(_VALID)
    s3["key"]["answers"][-1]["question_id"] = "Q99"
    assert has(bank.bank_key_violations(s3["bank"], s3["key"]), "an answer has no question")


# ================================================================ AC (4)
def _source_events(item: dict, kind: str) -> None:
    item.update(source_available=True, events=[["EVT-09", kind]], origin="simulated",
                evidence=copy.deepcopy(_VALID["bundles"][1]["road_events"]["evidence"]))


def test_ac4_an_event_source_without_closure_or_control_scenario_is_refused(s):
    _source_events(bundle_of(s, "DB-01")["road_events"], "closure")
    assert bank.bundle_violations(bundle_of(s, "DB-01")) == []
    assert has(everything(s), "source_available true (BK-5)")


@pytest.mark.parametrize("scenario,kind", [(["closure"], None), (["control"], "closure"),
                                           (["closure"], "control")])
def test_ac4_a_closure_or_control_scenario_needs_its_simulated_event(s, scenario, kind):
    q(s, "Q01")["scenario"] = scenario
    if kind is not None:
        _source_events(bundle_of(s, "DB-01")["road_events"], kind)
    assert everything(s)


# ---------------------------------------------------------------- SPEC-WX WX-5 scope (1): BK-5 `weather`
# The weather is made here with the product's types (invented geocodes 999000xx, names 合成…鄉, reply
# hashes and areas version; the segment ends are the E2-2 fixture catalog's own 0.1x N, 0.5x E values).
# `bank.py` itself never imports these modules (AC(7) above).

def _weather(catalog: dict, origin: str = "real", level: str = "township") -> dict:
    import datetime as _dt

    from moto_copilot.planner.rule3_provider import make_forecast_evidence
    from moto_copilot.plan.texts import TX_EV_AREA_COVERAGE
    from moto_copilot.routes.towns import SEGMENT_TOWNS_FORMAT
    from moto_copilot.sources.forecast import (ForecastLocation, ForecastPeriod, ForecastSnapshot, ForecastSource,
                                               snapshot_to_json)
    tz = _dt.timezone(_dt.timedelta(hours=8))
    day = _dt.datetime(2026, 12, 10, tzinfo=tz)
    dataset = "F-D0047-021" if level == "township" else "F-D0047-089"
    periods = tuple(ForecastPeriod(day + _dt.timedelta(hours=h), day + _dt.timedelta(hours=h + 3), 20, dataset)
                    for h in range(0, 24, 3))
    snapshot = ForecastSnapshot(level, (ForecastSource(dataset, _dt.datetime(2026, 12, 9, 5, tzinfo=tz), "b2" * 32),),
                                (ForecastLocation("99900001", "合成甲鄉", periods),))
    if level == "township":
        forecast = make_forecast_evidence(snapshot, source_type="simulated" if origin == "simulated" else "snapshot")
    else:
        forecast = _ev("EV-FORECAST", "simulated" if origin == "simulated" else "snapshot")
    rows = [{"seg_index": x["seg_index"], "cum_length_m": x["cum_length_m"], "end_lat": x["end_lat"],
             "end_lon": x["end_lon"], "town_codes": ["99900001"], "county_codes": ["99900"], "tested_points": 11,
             "unmapped_points": 0} for x in catalog["route_segments"]]
    return {"origin": origin, "snapshot": json.loads(snapshot_to_json(snapshot)),
            "segment_towns": {"format": SEGMENT_TOWNS_FORMAT, "route_id": catalog["route"]["route_id"],
                              "n_segments": len(rows), "areas_version": "a1" * 32, "segments": rows},
            "forecast_evidence": forecast,
            "area_evidence": {"evidence_id": "EV-AREA", "source": "合成的鄉鎮界線（測試用）", "source_type": "snapshot",
                              "fetched_at": None, "snapshot_at": "2026-11-28T00:00:00+08:00", "built_at": None,
                              "version": "a1" * 32, "coverage": TX_EV_AREA_COVERAGE, "simulated": False}}


def _ev(evidence_id: str, source_type: str) -> dict:
    row = {"evidence_id": evidence_id, "source": "合成的來源", "source_type": source_type, "fetched_at": None,
           "snapshot_at": None, "built_at": None, "version": "synthetic-1", "coverage": "合成的涵蓋範圍",
           "simulated": source_type == "simulated"}
    if source_type == "snapshot":
        row["snapshot_at"] = "2026-12-01T09:00:00+08:00"
    return row


def test_wx5_ac3_a_bundle_without_weather_is_still_a_valid_format(s):
    """`weather` null is the structure of no weather: the format accepts it and the Runner's `run`
    refuses it (RN-6, tests/test_e2_runner.py); the E2-2 fixtures all have it."""
    assert all(b["weather"] is None for b in s["bundles"])
    assert everything(s) == []


def test_wx5_a_township_weather_of_the_questions_origin_is_accepted(s):
    bundle_of(s, "DB-01")["weather"] = _weather(catalog_of(s, R1), "real")
    assert everything(s) == []
    assert bank.bundle_violations(bundle_of(s, "DB-01")) == []


def test_wx5_a_simulated_weather_needs_a_simulated_forecast_evidence(s):
    weather = _weather(catalog_of(s, R1), "simulated")
    assert bank.bundle_violations(dict(bundle_of(s, "DB-01"), weather=weather)) == []
    weather["forecast_evidence"] = _ev("EV-FORECAST", "snapshot")
    assert has(bank.bundle_violations(dict(bundle_of(s, "DB-01"), weather=weather)), "simulated EV-FORECAST")
    real = _weather(catalog_of(s, R1), "real")
    real["forecast_evidence"] = _ev("EV-FORECAST", "simulated")
    assert has(bank.bundle_violations(dict(bundle_of(s, "DB-01"), weather=real)), "is a snapshot")


def test_wx5_bk3_the_question_weather_origin_must_be_its_bundles(s):
    bundle_of(s, "DB-01")["weather"] = _weather(catalog_of(s, R1), "simulated")   # Q01 etc. are real
    assert has(everything(s), "weather_origin is not its data bundle's weather.origin (BK-3)")
    assert has(bank.pilot_data_violations(s["pilot"], s["profile"], s["bundles"], s["catalogs"]), "(BK-3)")


WEATHER_BREAKS = [
    ("not an object", lambda w: [], "bundle.weather must be an object"),
    ("missing key", lambda w: w.pop("area_evidence"), "missing key area_evidence"),
    ("extra key", lambda w: w.__setitem__("extra", 1), "closed key set"),
    ("origin", lambda w: w.__setitem__("origin", "mixed"), "origin is not one of"),
    ("snapshot not object", lambda w: w.__setitem__("snapshot", "x"), "snapshot must be an object"),
    ("snapshot key", lambda w: w["snapshot"].pop("note"), "snapshot: missing key note"),
    ("snapshot format", lambda w: w["snapshot"].__setitem__("format", "other/1"), "snapshot.format is not"),
    ("snapshot county", lambda w: w["snapshot"].__setitem__("level", "county"), "level is not township"),
    ("snapshot sources", lambda w: w["snapshot"].__setitem__("sources", []), "sources is not a non-empty list"),
    ("snapshot locations", lambda w: w["snapshot"].__setitem__("locations", {}), "locations is not a non-empty list"),
    ("towns not object", lambda w: w.__setitem__("segment_towns", None), "segment_towns must be an object"),
    ("towns format", lambda w: w["segment_towns"].__setitem__("format", "x"), "segment_towns.format is not"),
    ("towns route", lambda w: w["segment_towns"].__setitem__("route_id", "RS-1"), "route_id is not RS-"),
    ("towns n", lambda w: w["segment_towns"].__setitem__("n_segments", 0), "n_segments is not a whole number"),
    ("towns n bool", lambda w: w["segment_towns"].__setitem__("n_segments", True), "n_segments is not a whole number"),
    ("towns version", lambda w: w["segment_towns"].__setitem__("areas_version", "A1" * 32), "areas_version is not"),
    ("towns rows", lambda w: w["segment_towns"]["segments"].pop(), "does not have n_segments rows"),
    ("towns row kind", lambda w: w["segment_towns"]["segments"].__setitem__(0, 1), "segments is not a list of objects"),
    ("forecast id", lambda w: w["forecast_evidence"].__setitem__("evidence_id", "EV-AREA"), "not the code of this item"),
    ("forecast fields", lambda w: w["forecast_evidence"].pop("coverage"), "forecast_evidence: missing key coverage"),
    ("area id", lambda w: w["area_evidence"].__setitem__("evidence_id", "EV-FORECAST"), "not the code of this item"),
    ("area live", lambda w: w.__setitem__("area_evidence", _ev("EV-AREA", "live_api") | {"fetched_at": "2026-12-01T09:00:00+08:00"}),
     "area_evidence is not a snapshot (CL-WX-10)"),
    ("area simulated", lambda w: w.__setitem__("area_evidence", _ev("EV-AREA", "simulated")), "not a snapshot (CL-WX-10)"),
]


@pytest.mark.parametrize("name,change,message", WEATHER_BREAKS, ids=[b[0] for b in WEATHER_BREAKS])
def test_wx5_each_weather_structure_error_is_refused_without_a_value(s, name, change, message):
    weather = _weather(catalog_of(s, R1), "real")
    result = change(weather)
    if name == "not an object":
        weather = result
    bundle = bundle_of(s, "DB-01")
    bundle["weather"] = weather
    found = bank.bundle_violations(bundle)
    assert has(found, message), found
    assert has(everything(s), message)
    for text in found:
        for value in ("99900001", "合成甲鄉", "0.11", "0.51", "a1a1", "b2b2", "RS-1", "mixed", "other/1"):
            assert value not in text


def test_wx5_a_bundle_file_with_weather_reads_back(tmp_path, s):
    bundle = bundle_of(s, "DB-01")
    bundle["weather"] = _weather(catalog_of(s, R1), "real")
    path = tmp_path / "bundle-DB-01.json"
    path.write_bytes((json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    loaded = bank.read_bundle(path)
    assert loaded.content == bundle
    bundle["weather"]["snapshot"]["level"] = "county"
    path.unlink()
    path.write_bytes((json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    with pytest.raises(bank.BankFormatError) as error:
        bank.read_bundle(path)
    assert has(list(error.value.violations), "level is not township")


def test_wx5_the_format_names_and_keys_are_the_products():
    from moto_copilot.routes import towns
    from moto_copilot.sources import forecast
    weather = _weather(_VALID["catalogs"][0])
    assert bank.FORECAST_SNAPSHOT_FORMAT == forecast.SNAPSHOT_FORMAT
    assert set(bank.FORECAST_SNAPSHOT_KEYS) == set(weather["snapshot"])
    assert bank.SEGMENT_TOWNS_FORMAT == towns.SEGMENT_TOWNS_FORMAT
    assert set(bank.SEGMENT_TOWNS_KEYS) == set(weather["segment_towns"])
    assert bank.WEATHER_LEVEL == "township" and bank.WEATHER_LEVEL in forecast.LEVELS
    assert set(bank.WEATHER_KEYS) == set(weather)
    assert bank.AREA_SOURCE_TYPE == "snapshot"
    # The product reads what the format accepts (the Runner's check, tests/test_e2_runner.py).
    towns.segment_towns_from_document(weather["segment_towns"])
    forecast.snapshot_from_json(json.dumps(weather["snapshot"], ensure_ascii=False).encode("utf-8"))


@pytest.mark.parametrize("item", ["dusk", "stations", "road_events"])
def test_ac4_an_item_without_origin_is_refused(s, item):
    del bundle_of(s, "DB-01")[item]["origin"]
    assert has(bank.bundle_violations(bundle_of(s, "DB-01")), f"bundle.{item}: missing key origin")


PARTIAL_HOURS = [
    [["2026-12-10T09:00:00+08:00", "2026-12-10T22:00:00+08:00"]],
    [["2026-12-10T06:00:00+08:00", "2026-12-10T16:59:59+08:00"]],
    [["2026-12-10T06:00:00+08:00", "2026-12-10T12:00:00+08:00"],
     ["2026-12-10T12:00:00+08:00", "2026-12-10T22:00:00+08:00"]],
    [],
]


@pytest.mark.parametrize("hours", PARTIAL_HOURS, ids=["late-open", "early-close", "split", "closed-all-day"])
def test_ac4_a_refuel_question_with_partial_station_hours_is_refused(s, hours):
    assert bank.requires_refuel(q(s, "Q05"), s["profile"], catalog_of(s, R1))
    bundle_of(s, "DB-01")["stations"]["hours"]["ST-A1"] = hours
    assert bank.bundle_violations(bundle_of(s, "DB-01")) == []
    assert has(everything(s), "cover only part of [earliest_departure, latest_arrival] (BK-5)")


@pytest.mark.parametrize("hours", [None, [["2026-12-10T08:00:00+08:00", "2026-12-10T17:00:00+08:00"]],
                                   [["2026-12-10T00:00:00+08:00", "2026-12-10T05:00:00+08:00"],
                                    ["2026-12-10T07:00:00+08:00", "2026-12-10T23:00:00+08:00"]]],
                         ids=["no-hours-data", "exactly-the-window", "one-interval-covers"])
def test_ac4_a_refuel_question_with_no_hours_or_full_hours_is_accepted(s, hours):
    bundle_of(s, "DB-01")["stations"]["hours"]["ST-A1"] = hours
    assert everything(s) == []


def test_ac4_a_missing_hours_key_is_no_hours_data(s):
    del bundle_of(s, "DB-01")["stations"]["hours"]["ST-A1"]
    assert everything(s) == []


def test_ac4_partial_hours_are_allowed_when_no_refuel_is_needed(s):
    partial = copy.deepcopy(bundle_of(s, "DB-01"))
    partial["bundle_id"] = "DB-07"
    partial["stations"]["hours"]["ST-A1"] = PARTIAL_HOURS[0]
    s["bundles"].append(partial)
    q(s, "Q11")["bundle_id"] = "DB-07"
    assert not bank.requires_refuel(q(s, "Q11"), s["profile"], catalog_of(s, R1))
    assert everything(s) == []
    q(s, "Q11")["start_fuel_pct"] = 30
    assert has(everything(s), "cover only part")


def test_ac4_requires_refuel_follows_the_distance_part_of_rule_2(s):
    # Route 1: 40 km at 4 L/100 km uses 1.6 L; the reserve is 20% of 12 L (2.4 L); so the start
    # fuel must be at least 4.0 L, i.e. 100/3 %. Exact arithmetic: the boundary is not refuel.
    question, profile, catalog = q(s, "Q01"), s["profile"], catalog_of(s, R1)
    question["start_fuel_pct"] = 33.3
    assert bank.requires_refuel(question, profile, catalog)
    question["start_fuel_pct"] = 33.4
    assert not bank.requires_refuel(question, profile, catalog)
    profile.update(tank_capacity_l=10, consumption_l_per_100km=5, reserve_pct=20)  # 2 L used, 2 L reserve
    question["start_fuel_pct"] = 40
    assert not bank.requires_refuel(question, profile, catalog)
    question["start_fuel_pct"] = 39.999
    assert bank.requires_refuel(question, profile, catalog)


# ================================================================ AC (5)
def test_ac5_missing_items_with_road_events_is_refused(s):
    a(s, "Q01")["missing_items"] = ["road_events"]
    assert has(bank.answer_key_violations(s["key"]), "road_events is not a missing item")
    a(s, "Q01")["missing_items"] = ["dusk", "road_events"]
    assert has(bank.answer_key_violations(s["key"]), "road_events is not a missing item")


def test_ac5_missing_items_are_a_subset_of_three_items_without_repetition(s):
    assert bank.MISSING_ITEMS == ("dusk", "station_hours", "forecast")
    a(s, "Q03")["missing_items"] = ["dusk", "dusk"]
    assert has(bank.answer_key_violations(s["key"]), "missing_items has an item more than once")
    a(s, "Q03")["missing_items"] = ["dusk", "station_hours", "forecast"]
    assert bank.answer_key_violations(s["key"]) == []


# ================================================================ AC (6)
READERS = [
    ("E2-BANK-v1.json", "read_bank"), ("E2-KEY-v1.json", "read_answer_key"),
    ("E2-PILOT-v1.json", "read_pilot"), ("E2-PROFILE-v1.json", "read_profile"),
    ("E2-VOCAB-v1.json", "read_vocabulary"), ("bundle-DB-01.json", "read_bundle"),
    (f"catalog-{R1}.json", "read_catalog"),
]
STRICT_BREAKS = [
    ("duplicate-key", lambda b: b.replace(b"{", b'{"weather_x": 1, "weather_x": 2, ', 1)),
    ("nan", lambda b: b.replace(b"{", b'{"weather_x": NaN, ', 1)),
    ("infinity", lambda b: b.replace(b"{", b'{"weather_x": Infinity, ', 1)),
    ("minus-infinity", lambda b: b.replace(b"{", b'{"weather_x": -Infinity, ', 1)),
    ("overflow", lambda b: b.replace(b"{", b'{"weather_x": 1e999, ', 1)),
    ("bom", lambda b: b"\xef\xbb\xbf" + b),
    ("not-utf8", lambda b: b.replace(b"{", b'{"weather_x": "\xff", ', 1)),
]


@pytest.mark.parametrize("file,reader", READERS, ids=[r[1] for r in READERS])
@pytest.mark.parametrize("kind,breaker", STRICT_BREAKS, ids=[k for k, _ in STRICT_BREAKS])
def test_ac6_strict_json_refuses_duplicates_non_finite_numbers_and_bom(tmp_path, file, reader, kind, breaker):
    path = tmp_path / file
    path.write_bytes(breaker((FIXTURES / file).read_bytes().replace(b"\r\n", b"\n")))
    with pytest.raises(bank.BankFormatError) as error:
        getattr(bank, reader)(path)
    assert error.value.violations == (f"the {reader_what(reader)} file is not strict UTF-8 JSON",)


def reader_what(reader: str) -> str:
    return {"read_bank": "bank", "read_answer_key": "key", "read_pilot": "pilot", "read_profile": "profile",
            "read_vocabulary": "vocabulary", "read_bundle": "bundle", "read_catalog": "catalog"}[reader]


def test_ac6_the_readers_use_parse_strict_json():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    called = {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert "parse_strict_json" in called
    assert "loads" not in {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}


# ================================================================ AC (7)
ALLOWED_IMPORTS = {"__future__", "datetime", "math", "re", "collections.abc", "fractions", "pathlib", "typing",
                   "moto_copilot.contracts", "moto_copilot.contracts.freeze_manifest"}
PRODUCT_MODULES = ("planner", "validator", "pace", "sources", "routing", "routes", "plan", "ingest", "kb")


def test_ac7_module_imports_only_the_standard_library_and_moto_copilot_contracts():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            imported.add(node.module)
    assert imported == ALLOWED_IMPORTS
    for name in imported:
        top = name.split(".")[0]
        assert top in sys.stdlib_module_names or name == "moto_copilot.contracts" \
            or name.startswith("moto_copilot.contracts.")


def test_ac7_module_has_no_dynamic_import():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert names & {"__import__", "import_module", "importlib", "exec", "eval", "socket", "urllib", "http",
                    "subprocess", "environ", "getenv"} == set()


def test_ac7_import_closure_has_no_product_module_or_anthropic():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_bank', {str(MODULE_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
        "print('\\n'.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic')))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    loaded = set(result.stdout.split())
    assert loaded, "the module did not import moto_copilot.contracts"
    assert all(n == "moto_copilot" or n == "moto_copilot.contracts" or n.startswith("moto_copilot.contracts.")
               for n in loaded)
    assert not any(n == f"moto_copilot.{p}" or n.startswith(f"moto_copilot.{p}.") for n in loaded
                   for p in PRODUCT_MODULES)
    assert "anthropic" not in loaded


# ================================================================ AC (8)
@pytest.mark.parametrize("missing", ["safe_duration_norest_s", "typ_duration_norest_s"])
def test_ac8_hand_values_without_a_no_rest_value_is_refused(s, missing):
    del a(s, "Q01")["hand_values"][missing]
    assert has(bank.answer_key_violations(s["key"]), f"missing key {missing}")


@pytest.mark.parametrize("field", bank.HAND_VALUE_KEYS)
@pytest.mark.parametrize("value", [0, -1, 1.5, 3600.0, True, "3600", None])
def test_ac8_hand_values_that_are_not_positive_integer_seconds_are_refused(s, field, value):
    a(s, "Q07")["hand_values"][field] = value
    assert has(bank.answer_key_violations(s["key"]), f"{field} is not a positive integer number of seconds")


@pytest.mark.parametrize("no_rest,with_rest", bank.NO_REST_PAIRS)
def test_ac8_a_no_rest_value_above_its_default_rest_value_is_refused(s, no_rest, with_rest):
    values = a(s, "Q07")["hand_values"]
    values[no_rest] = values[with_rest] + 1
    assert has(bank.answer_key_violations(s["key"]), f"{no_rest} is greater than {with_rest} (CL-E2-4)")


@pytest.mark.parametrize("no_rest,with_rest", bank.NO_REST_PAIRS)
def test_ac8_a_no_rest_value_equal_to_or_below_its_default_rest_value_is_accepted(s, no_rest, with_rest):
    values = a(s, "Q07")["hand_values"]
    assert values[no_rest] < values[with_rest]
    values[no_rest] = values[with_rest]
    assert everything(s) == []


def test_ac8_the_pilot_answers_have_the_same_rule(s):
    del s["pilot"]["answers"][0]["hand_values"]["typ_duration_norest_s"]
    assert has(bank.pilot_violations(s["pilot"]), "missing key typ_duration_norest_s")


# ================================================================ AC (9) (CL-E2-7 (b))
def test_ac9_every_fixture_segment_has_partially_unmapped(s):
    rows = [seg for answers in (s["key"]["answers"], s["pilot"]["answers"]) for x in answers
            for seg in x["rule3_table"]["segments"]]
    assert rows and all(seg["partially_unmapped"] is False for seg in rows)
    assert "partially_unmapped" in bank.RULE3_SEGMENT_KEYS


def test_ac9_a_segment_without_partially_unmapped_is_refused(s):
    del a(s, "Q07")["rule3_table"]["segments"][4]["partially_unmapped"]
    assert has(bank.answer_key_violations(s["key"]), "missing key partially_unmapped")
    del s["pilot"]["answers"][1]["rule3_table"]["segments"][0]["partially_unmapped"]
    assert has(bank.pilot_violations(s["pilot"]), "missing key partially_unmapped")


@pytest.mark.parametrize("value", [None, 0, 1, "true", "false", [], {}])
def test_ac9_partially_unmapped_that_is_not_a_boolean_is_refused(s, value):
    _seg(s, i=4)["partially_unmapped"] = value
    assert has(bank.answer_key_violations(s["key"]), "partially_unmapped is not true or false")


@pytest.mark.parametrize("reason", ["outside_boundaries", "no_forecast_location"])
def test_ac9_partially_unmapped_true_with_null_towns_is_refused(s, reason):
    _seg(s, i=4).update(towns=None, town_null_reason=reason, partially_unmapped=True)
    assert has(bank.answer_key_violations(s["key"]), "partially_unmapped is true although towns is null")


@pytest.mark.parametrize("reason", ["outside_boundaries", "no_forecast_location"])
def test_ac9_partially_unmapped_true_with_a_town_null_reason_is_refused(s, reason):
    _seg(s, i=4).update(town_null_reason=reason, partially_unmapped=True)
    assert has(bank.answer_key_violations(s["key"]),
               "partially_unmapped is true although town_null_reason is not null")


def test_ac9_partially_unmapped_true_with_a_town_list_is_accepted(s):
    # A return segment of the rule 3 FAIL question is partly unmapped; its mapped town keeps
    # the high rain probability (CL-E2-7 (b) 4; the Oracle reading is E2-4's).
    _seg(s, i=4)["partially_unmapped"] = True
    _seg(s, "Q08", 5)["partially_unmapped"] = True
    s["pilot"]["answers"][1]["rule3_table"]["segments"][3]["partially_unmapped"] = True
    assert everything(s) == []


def test_ac9_partially_unmapped_false_with_null_towns_is_accepted(s):
    _seg(s, i=4).update(towns=None, town_null_reason="outside_boundaries", partially_unmapped=False)
    assert everything(s) == []


# ================================================================ AC (4) single file (R1-48-02)
def test_ac4_an_event_source_with_no_event_is_refused_by_the_bundle_check(s):
    road = bundle_of(s, "DB-02")["road_events"]
    assert road["source_available"] is True
    road["events"] = []
    assert has(bank.bundle_violations(bundle_of(s, "DB-02")),
               "an event source needs at least one simulated event (BK-5)")
    assert bank.bundle_violations(bundle_of(s, "DB-06")) == []


# ================================================================ BK-4 details
def _seg(s, qid="Q07", i=0):
    return a(s, qid)["rule3_table"]["segments"][i]


@pytest.mark.parametrize("mutate,message", [
    (lambda s: _seg(s, i=1).__setitem__("seg_index", 2), "seg_index is not its position"),
    (lambda s: _seg(s, i=1).__setitem__("seg_index", 1.0), "seg_index is not its position"),
    (lambda s: _seg(s, i=2).__setitem__("cum_length_m", 10000.0), "cum_length_m does not increase"),
    (lambda s: _seg(s, i=0).__setitem__("cum_length_m", 0), "cum_length_m is not a positive"),
    (lambda s: _seg(s, i=4).__setitem__("after_turnaround", False), "false after a segment after the turnaround"),
    (lambda s: _seg(s, i=0).__setitem__("after_turnaround", 0), "after_turnaround is not true or false"),
    (lambda s: _seg(s, i=0).update(towns=None, town_null_reason=None), "town_null_reason is not one of"),
    (lambda s: _seg(s, i=0).__setitem__("town_null_reason", "outside_boundaries"), "not null although towns"),
    (lambda s: _seg(s, i=0).__setitem__("towns", []), "towns is not null or a non-empty list"),
    (lambda s: _seg(s, i=0).__setitem__("towns", ["SYN-T01", "SYN-T01"]), "towns has a town more than once"),
    (lambda s: _seg(s, i=0).__setitem__("towns", ["0.1234"]), "is not a town code"),
    (lambda s: _seg(s, i=0).__setitem__("towns", ["SYN T01"]), "is not a town code"),
    (lambda s: _seg(s, i=0).__setitem__("towns", ["SYN-T09"]), "no entry for a town"),
    (lambda s: a(s, "Q07")["rule3_table"]["forecast"].__setitem__("SYN-T09", [
        {"start": "2026-12-10T06:00:00+08:00", "end": "2026-12-10T18:00:00+08:00", "pop": 10}]),
     "a town that no segment refers to"),
    (lambda s: a(s, "Q07")["rule3_table"]["forecast"]["SYN-T01"].append(
        {"start": "2026-12-10T17:00:00+08:00", "end": "2026-12-10T20:00:00+08:00", "pop": 10}), "overlaps"),
    (lambda s: a(s, "Q07")["rule3_table"]["forecast"]["SYN-T01"][0].__setitem__(
        "end", "2026-12-10T06:00:00+08:00"), "start is not before end"),
    (lambda s: a(s, "Q07")["rule3_table"]["forecast"].__setitem__("SYN-T01", []), "not a non-empty list"),
    (lambda s: a(s, "Q07")["rule3_table"].__setitem__("segments", []), "segments must be a non-empty list"),
] + [
    (lambda s, v=v: a(s, "Q07")["rule3_table"]["forecast"]["SYN-T01"][0].__setitem__("pop", v),
     "pop is not null or an integer 0 to 100") for v in (101, -1, 55.5, True, "20")
])
def test_bk4_rule3_table_structure(s, mutate, message):
    mutate(s)
    assert has(bank.answer_key_violations(s["key"]), message)


def test_bk4_rule3_table_accepts_unmapped_segments_and_null_pop(s):
    _seg(s, i=5).update(towns=None, town_null_reason="no_forecast_location")
    _seg(s, i=4).update(towns=None, town_null_reason="outside_boundaries")
    a(s, "Q07")["rule3_table"]["forecast"]["SYN-T02"][0]["pop"] = None
    assert everything(s) == []


def test_bk4_rule3_table_agrees_with_the_trip_type(s):
    _seg(s, "Q01", 3)["after_turnaround"] = True
    assert has(bank.bank_key_violations(s["bank"], s["key"]), "one-way question's rule3_table has a segment after")
    s2 = copy.deepcopy(_VALID)
    for row in a(s2, "Q07")["rule3_table"]["segments"]:
        row["after_turnaround"] = False
    assert has(bank.bank_key_violations(s2["bank"], s2["key"]), "no turnaround inside it")


@pytest.mark.parametrize("result", ["has_freeway", "unverifiable"])
def test_bk4_or7_a_freeway_route_or_one_not_checked_is_not_used(s, result):
    a(s, "Q01")["freeway_check"]["result"] = result
    assert has(bank.answer_key_violations(s["key"]), "is not used (OR-7)")


@pytest.mark.parametrize("value", ["data/private/town.json", "..\\town.json", "C:town.json", "town/a.json",
                                   "ride.gpx", "ride.FIT", "..", "", None])
def test_bk4_town_record_ref_holds_a_bare_file_name_only(s, value):
    a(s, "Q01")["town_record_ref"]["file"] = value
    assert has(bank.answer_key_violations(s["key"]), "town_record_ref.file is not a bare file name")


@pytest.mark.parametrize("value", ["0" * 63, "0" * 63 + "A", "g" * 64, None])
def test_bk4_town_record_ref_sha256_is_64_lowercase_hex(s, value):
    a(s, "Q01")["town_record_ref"]["sha256"] = value
    assert has(bank.answer_key_violations(s["key"]), "sha256 is not 64 lowercase hex")


def test_bk4_oracle_confirmation_container(s):
    s["key"]["oracle_confirmation"] = []
    assert has(bank.answer_key_violations(s["key"]), "oracle_confirmation must be a non-empty list")
    s["key"]["oracle_confirmation"] = [{"case_id": "OC01"}, {"case_id": "OC01"}]
    assert has(bank.answer_key_violations(s["key"]), "case_id appears more than once")
    s["key"]["oracle_confirmation"] = [{"case_id": "C1"}]
    assert has(bank.answer_key_violations(s["key"]), "case_id is not OC")
    s["key"]["oracle_confirmation"] = ["OC01"]
    assert has(bank.answer_key_violations(s["key"]), "must be an object")


# ================================================================ BK-5 details
@pytest.mark.parametrize("mutate,message", [
    (lambda s: bundle_of(s, "DB-01")["dusk"].update(civil_dusk=None, unknown_class=None), "unknown_class is not one of"),
    (lambda s: bundle_of(s, "DB-01")["dusk"].__setitem__("unknown_class", "NO_SOURCE"), "TL-1"),
    (lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("evidence_id", "EV-ROAD"), "not the code of this item"),
    (lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("simulated", True), "simulated does not agree"),
    (lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("snapshot_at", None), "snapshot_at is not a"),
    (lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("fetched_at", "2026-12-10T06:00:00+08:00"),
     "fetched_at is not null"),
    (lambda s: bundle_of(s, "DB-01")["dusk"]["evidence"].__setitem__("coverage", ""), "coverage is not a non-empty"),
    (lambda s: bundle_of(s, "DB-01")["dusk"].__setitem__("origin", "simulated"), "simulated item needs a simulated Evidence"),
    (lambda s: bundle_of(s, "DB-03")["dusk"].__setitem__("evidence", None), "simulated item needs a simulated Evidence"),
    (lambda s: bundle_of(s, "DB-03")["dusk"].__setitem__("origin", "real"), "real item's Evidence is a snapshot"),
    (lambda s: bundle_of(s, "DB-01")["road_events"].__setitem__("origin", "simulated"), "without a source the item is not simulated"),
    (lambda s: bundle_of(s, "DB-01")["road_events"].__setitem__("events", [["EVT-01", "closure"]]), "without a source there are no events"),
    (lambda s: bundle_of(s, "DB-02")["road_events"].__setitem__("origin", "real"), "only as simulated events"),
    (lambda s: bundle_of(s, "DB-02")["road_events"]["events"].__setitem__(0, ["EVT-01"]), "is not [event_id, kind]"),
    (lambda s: bundle_of(s, "DB-02")["road_events"].__setitem__("source_available", 1), "source_available is not true or false"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["stations"][0].__setitem__("lat", 91), "lat is not a finite number"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["stations"][0].__setitem__("lon", "0.5678"), "lon is not a finite number"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["stations"][0].__setitem__("on_freeway", None), "on_freeway is not true"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["stations"].append(
        copy.deepcopy(bundle_of(s, "DB-01")["stations"]["stations"][0])), "station_ref appears more than once"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["hours"].__setitem__("ST-ZZ", None), "not a station_ref of the list"),
    (lambda s: bundle_of(s, "DB-01")["stations"]["hours"]["ST-A1"][0].__setitem__(1, "2026-12-10T05:00:00+08:00"),
     "open is not before close"),
    (lambda s: bundle_of(s, "DB-01").__setitem__("bundle_id", "DB-1"), "bundle_id is not DB-"),
])
def test_bk5_bundle_structure(s, mutate, message):
    mutate(s)
    assert has([m for b in s["bundles"] for m in bank.bundle_violations(b)], message)


# ================================================================ BK-6 details
@pytest.mark.parametrize("mutate,message", [
    (lambda s: catalog_of(s, R1)["route_segments"][1].__setitem__("cum_length_m", 1.0), "validate_route_catalog"),
    (lambda s: catalog_of(s, R1)["route"].__setitem__("catalog_version", "cat-ABCDEF0123"), "catalog_version"),
    (lambda s: catalog_of(s, R1)["route"].__setitem__("snapshot_id", "SN-ffffffffff"), "snapshot of its route_id"),
    (lambda s: catalog_of(s, R1)["route"].update(route_source="target_gpx"), "route_source is not routing"),
    (lambda s: catalog_of(s, R1).__setitem__("station_snapshot_version", ""), "station_snapshot_version"),
    (lambda s: catalog_of(s, R1).__setitem__("route_segments", {}), "route_segments must be a list"),
])
def test_bk6_catalog_structure(s, mutate, message):
    mutate(s)
    assert has(bank.catalog_violations(catalog_of(s, R1)), message)


def test_bk6_catalog_messages_do_not_echo_contract_2_values(s):
    catalog_of(s, R1)["route_segments"][1]["cum_length_m"] = 1.0
    found = bank.catalog_violations(catalog_of(s, R1))
    assert found and not any(R1 in m or "1.0" in m for m in found)


@pytest.mark.parametrize("mutate,message", [
    (lambda s: q(s, "Q01").__setitem__("bundle_id", "DB-99"), "no data bundle has its bundle_id"),
    (lambda s: q(s, "Q01").__setitem__("route_id", "RS-9999999999"), "no route catalog has its route_id"),
    (lambda s: catalog_of(s, R1)["route"].__setitem__("trip_type", "round_trip"), None),
    (lambda s: bundle_of(s, "DB-03")["stations"]["stations"][0].__setitem__("name", "合成加油站丙"),
     "do not use one station list (BK-6)"),
    (lambda s: [b["stations"].__setitem__("station_snapshot_version", "syn-stations-02") for b in s["bundles"]],
     "station_snapshot_version is not its catalog's"),
    (lambda s: catalog_of(s, R1)["checkpoints"][1].__setitem__("station_ref", "ST-ZZ"),
     "not in the bundle's station list"),
    (lambda s: _seg(s, "Q01", 1).__setitem__("cum_length_m", 21000.0), "cum_length_m is not the catalog's"),
    (lambda s: a(s, "Q01")["rule3_table"]["segments"].pop(), "one row per catalog segment"),
    (lambda s: [_seg(s, "Q07", i).__setitem__("after_turnaround", i >= 2) for i in range(6)],
     "after_turnaround is not the catalog's turnaround"),
    (lambda s: s["bundles"].append(copy.deepcopy(bundle_of(s, "DB-01"))), "an id appears more than once"),
])
def test_bk6_cross_file_checks(s, mutate, message):
    mutate(s)
    found = everything(s)
    assert found
    if message is not None:
        assert has(found, message)


def test_bk6_trip_type_must_equal_the_frozen_route(s):
    q(s, "Q01")["trip_type"] = "round_trip"
    a(s, "Q01")["rule3_table"]["segments"][3]["after_turnaround"] = True
    assert has(everything(s), "trip_type is not the trip type of its frozen route")


def test_bk6_catalog_file_name(tmp_path):
    assert bank.catalog_file_name(R1) == f"catalog-{R1}.json"
    with pytest.raises(ValueError):
        bank.catalog_file_name("RS-XYZ")
    data = (FIXTURES / f"catalog-{R1}.json").read_bytes()
    (tmp_path / f"catalog-{R2}.json").write_bytes(data)
    with pytest.raises(bank.BankFormatError, match="violation"):
        bank.read_catalog(tmp_path / f"catalog-{R2}.json")
    (tmp_path / "route.json").write_bytes(data)
    with pytest.raises(bank.BankFormatError):
        bank.read_catalog(tmp_path / "route.json")


# ================================================================ BK-7 details
@pytest.mark.parametrize("field,value", [
    ("tank_capacity_l", None), ("consumption_l_per_100km", None), ("tank_capacity_l", 0), ("tank_capacity_l", True),
    ("reserve_pct", 0), ("reserve_pct", 100), ("reserve_pct", None), ("refuel_duration_min", 0),
    ("refuel_duration_min", 1.5), ("default_break_interval_min", 0), ("default_break_duration_min", 1.5),
    ("start_anchor", {"ref_id": "A", "kind": "start_anchor", "name": "合成錨點"}), ("version", "v1"),
    ("version", "E2-PROFILE-v0"),
])
def test_bk7_profile_fields(s, field, value):
    s["profile"][field] = value
    assert has(bank.profile_violations(s["profile"]), f"profile.{field}")


@pytest.mark.parametrize("field", ["default_break_interval_min", "default_break_duration_min"])
@pytest.mark.parametrize("value", [None, 0, -1, 1.5, 15.0, "15", True])
def test_ac10_profile_default_breaks_must_be_integers_above_0_not_null(s, field, value):
    # CL-E2-8 (AC(10)); this replaces the cycle-1 test that accepted null.
    s["profile"][field] = value
    assert has(bank.profile_violations(s["profile"]), f"profile.{field} is not an integer greater than 0")
    assert has(everything(s), f"profile.{field}")


def test_ac10_profile_with_both_default_breaks_null_is_refused(s):
    s["profile"]["default_break_interval_min"] = None
    s["profile"]["default_break_duration_min"] = None
    found = bank.profile_violations(s["profile"])
    assert has(found, "default_break_interval_min") and has(found, "default_break_duration_min")


@pytest.mark.parametrize("field", ["default_break_interval_min", "default_break_duration_min"])
def test_ac10_profile_default_breaks_of_1_are_accepted(s, field):
    s["profile"][field] = 1
    assert bank.profile_violations(s["profile"]) == []


def test_bk7_profile_with_null_tank_is_refused_by_the_data_check(s):
    s["profile"]["tank_capacity_l"] = None
    assert has(everything(s), "profile: profile.tank_capacity_l")


@pytest.mark.parametrize("mutate,message", [
    (lambda v: v["options"][0].__setitem__("ref_id", "turnaround"), "ref_id is not a place code"),
    (lambda v: v["options"][0].__setitem__("ref_id", "a\nb"), "ref_id is not a place code"),
    (lambda v: v["options"][0].__setitem__("ref_id", "x" * 65), "ref_id is not a place code"),
    (lambda v: v["options"][1].__setitem__("ref_id", "LM-01"), "ref_id appears more than once"),
    (lambda v: v["options"][4]["entries"][0].__setitem__(0, "LM-01"), "ref_id appears more than once"),
    (lambda v: v["options"][1].__setitem__("name", "合成山北口"), "place name appears more than once"),
    (lambda v: v["options"][4]["entries"][1].__setitem__(1, "合成山線北端"), "entries have a name more than once"),
    (lambda v: v["options"][4].__setitem__("entries", []), "a road has at least one entry"),
    (lambda v: v["options"][0].__setitem__("entries", [["E-1", "合成入口"]]), "only a road has entries"),
    (lambda v: v["options"][0].__setitem__("aliases", [""]), "aliases is not a list of non-empty strings"),
    (lambda v: v["options"][0].__setitem__("kind", "start_anchor"), "kind is not one of"),
    (lambda v: v.__setitem__("options", []), "options must be a non-empty list"),
    (lambda v: v.__setitem__("vocabulary_id", "E2-VOCAB"), "vocabulary_id is not"),
])
def test_bk7_vocabulary_structure(s, mutate, message):
    mutate(s["vocabulary"])
    assert has(bank.vocabulary_violations(s["vocabulary"]), message)


# ================================================================ BK-1 readers
@pytest.mark.parametrize("file,reader,wrong", [
    ("E2-BANK-v1.json", "read_bank", "E2-BANK-v2.json"), ("E2-KEY-v1.json", "read_answer_key", "E2-KEY-v3.json"),
    ("E2-PILOT-v1.json", "read_pilot", "E2-PILOT-v9.json"), ("E2-PROFILE-v1.json", "read_profile", "E2-PROFILE-v2.json"),
    ("E2-VOCAB-v1.json", "read_vocabulary", "E2-VOCAB-v2.json"),
])
def test_bk1_the_id_inside_a_tracked_file_is_its_file_name(tmp_path, file, reader, wrong):
    (tmp_path / wrong).write_bytes((FIXTURES / file).read_bytes())
    with pytest.raises(bank.BankFormatError) as error:
        getattr(bank, reader)(tmp_path / wrong)
    assert "is not the file name" in error.value.violations[0]
    (tmp_path / "bank.json").write_bytes((FIXTURES / file).read_bytes())
    with pytest.raises(bank.BankFormatError):
        getattr(bank, reader)(tmp_path / "bank.json")


@pytest.mark.parametrize("file,reader", READERS, ids=[r[1] for r in READERS])
def test_bk1_a_missing_file_is_refused(tmp_path, file, reader):
    with pytest.raises(bank.BankFormatError, match="violation"):
        getattr(bank, reader)(tmp_path / file)


def test_em8_tracked_files_use_rule_t_and_data_files_use_rule_b(tmp_path):
    lf = (FIXTURES / "E2-BANK-v1.json").read_bytes().replace(b"\r\n", b"\n")
    (tmp_path / "E2-BANK-v1.json").write_bytes(lf.replace(b"\n", b"\r\n"))
    loaded = bank.read_bank(tmp_path / "E2-BANK-v1.json")
    assert loaded.sha256 == bank.rule_t_sha256(lf)
    data = (FIXTURES / "bundle-DB-01.json").read_bytes().replace(b"\r\n", b"\n")
    (tmp_path / "b.json").write_bytes(data.replace(b"\n", b"\r\n"))
    assert bank.read_bundle(tmp_path / "b.json").sha256 == bank.rule_b_sha256(data.replace(b"\n", b"\r\n"))
    assert bank.read_bundle(tmp_path / "b.json").sha256 != bank.rule_b_sha256(data)


def test_bk1_a_structurally_invalid_file_is_refused_by_its_reader(tmp_path):
    content = copy.deepcopy(_VALID["bank"])
    content["questions"] = content["questions"][:11]
    (tmp_path / "E2-BANK-v1.json").write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(bank.BankFormatError) as error:
        bank.read_bank(tmp_path / "E2-BANK-v1.json")
    assert any("N_total" in m for m in error.value.violations)


# ================================================================ BK-3 items without product modules
def test_bk3_text_length_limit_is_the_product_limit(s):
    from moto_copilot.planner import form
    assert bank.FREE_TEXT_MAX_CHARS == form.FREE_TEXT_MAX_CHARS
    assert bank.MAX_WINDOW == form.MAX_WINDOW
    q(s, "Q01")["text"] = "合" * bank.FREE_TEXT_MAX_CHARS
    assert everything(s) == []
    q(s, "Q01")["text"] = "合" * (bank.FREE_TEXT_MAX_CHARS + 1)
    assert has(everything(s), "text is longer than FREE_TEXT_MAX_CHARS")


def test_bk3_questions_hold_no_rider_break_field():
    assert not any("break" in key or "rest" in key for key in bank.QUESTION_KEYS)


# ================================================================ H-2 (privacy)
def _walk(value, key=None):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k, v
            yield from _walk(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _walk(v, key)


def test_h2_fixtures_are_synthetic_coordinates_near_0n_0e():
    seen = 0
    for path in FIXTURES.glob("*.json"):
        for k, v in _walk(_load(path.name)):
            if k in ("lat", "lon", "end_lat", "end_lon"):
                seen += 1
                assert abs(v) < 1
    assert seen > 0


def test_h2_tracked_formats_hold_no_coordinate_track_or_path_key():
    for name in ("E2-BANK-v1.json", "E2-KEY-v1.json", "E2-PILOT-v1.json", "E2-PROFILE-v1.json", "E2-VOCAB-v1.json"):
        keys = [k for k, _ in _walk(_load(name)) if k.casefold() in bank.FORBIDDEN_KEYS]
        # The only one is town_record_ref.file, a bare file name (checked by is_valid_file_name).
        assert set(keys) <= {"file"}
    closed = (bank.QUESTION_KEYS + bank.ANSWER_KEYS + bank.RULE3_TABLE_KEYS + bank.RULE3_SEGMENT_KEYS
              + bank.FORECAST_PERIOD_KEYS + bank.FREEWAY_CHECK_KEYS + bank.HAND_VALUE_KEYS + bank.BANK_KEYS
              + bank.ANSWER_KEY_KEYS + bank.PILOT_KEYS + bank.PROFILE_KEYS + bank.VOCABULARY_KEYS
              + bank.OPTION_KEYS)
    assert set(closed) & bank.FORBIDDEN_KEYS == set()
    assert set(bank.TOWN_RECORD_KEYS) & bank.FORBIDDEN_KEYS == {"file"}


def test_h2_forbidden_keys_are_the_language_model_privacy_keys():
    from moto_copilot.planner.llm import privacy
    assert bank.FORBIDDEN_KEYS == privacy.FORBIDDEN_KEYS


@pytest.mark.parametrize("case", [
    {"case_id": "OC01", "input": {"lat": 0.1}},
    {"case_id": "OC01", "input": [{"segments": [{"End_Lon": 0.5}]}]},
    {"case_id": "OC01", "polyline": []},
    {"case_id": "OC01", "input": {"note": "ride.gpx"}},
    {"case_id": "OC01", "input": {"trip_ids": []}},
])
def test_h2_oracle_confirmation_holds_no_coordinate_track_path_or_gpx(s, case):
    s["key"]["oracle_confirmation"] = [case]
    assert has(bank.answer_key_violations(s["key"]), "(H-2)")


def test_h2_no_message_echoes_a_value(s):
    q(s, "Q01").update(question_id=MARK, trip_type=MARK, route_id=MARK, bundle_id=MARK, plan_date=MARK,
                       earliest_departure=MARK, text=MARK * 200, route_text=1, scenario=[MARK])
    q(s, "Q02")[MARK] = MARK
    a(s, "Q03").update(expected_status=MARK, missing_items=[MARK])
    a(s, "Q03")["town_record_ref"]["file"] = f"data/{MARK}.gpx"
    s["key"]["oracle_confirmation"] = [{"case_id": MARK, MARK: {"lat": MARK}}]
    s["profile"]["version"] = MARK
    s["vocabulary"]["options"][0]["name"] = 7
    bundle_of(s, "DB-01")["stations"]["stations"][0]["lat"] = MARK
    bundle_of(s, "DB-01")["stations"]["hours"][MARK] = [[MARK, MARK]]
    found = (bank.bank_violations(s["bank"]) + bank.answer_key_violations(s["key"])
             + bank.profile_violations(s["profile"]) + bank.vocabulary_violations(s["vocabulary"])
             + [m for b in s["bundles"] for m in bank.bundle_violations(b)])
    assert len(found) > 10
    for message in found:
        assert MARK not in message
        assert "0.1234" not in message and "0.5678" not in message


def test_h2_bank_error_text_carries_only_a_count():
    error = bank.BankFormatError(["a", "b"])
    assert str(error) == "E2 bank format: 2 violation(s)"


# ================================================================ H-3 (integrity)
def test_h3_the_module_states_its_limits_and_holds_no_result():
    text = MODULE_PATH.read_text(encoding="utf-8")
    doc = ast.get_docstring(ast.parse(text))
    assert "does not decide any expected result" in doc
    assert "holds no real question" in doc
    for word in ("P90", "percentile", "百分位", "警特報", "Google", "validated", "已驗證"):
        assert word not in text


def test_h3_freeze_conditions_are_not_overridden_by_the_format():
    # OR-4 and OR-5 belong to E2-4: an expected status that disagrees with its expected rules is
    # not refused here (the format does not decide expected results).
    s = copy.deepcopy(_VALID)
    a(s, "Q01")["expected_status"] = "FEASIBLE"
    assert everything(s) == []
