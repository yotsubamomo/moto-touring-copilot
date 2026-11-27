"""E2-5 (Issue #51): the E2 metrics and the public result tables (`experiments/e2/metrics.py`,
`experiments/e2/report.py`).

SPEC-E2 v1 AP2-1 to AP2-9 with CL-E2-2 (AC(8) is R-NC-5-1 to R-NC-5-8), CL-E2-3 (D-A3-1),
CL-E2-5 (VP-D1), CL-E2-10 (ii) and CL-E2-14 (AC(6)), CL-E2-12 (AC(11)) and CL-E2-11 (the answer
shapes) (`docs/governance/records/decisions/derivation-spec-e2.md` section 5.6, Ticket section 6.5,
clarifications in section 14). AC(1) to AC(11) of the Ticket each have named tests below.

Every value here is synthetic. The frozen set is the E2-2 fixtures in `tests/fixtures/e2/` (read
only, never changed); the answers of the three groups are written by hand below, and every
expected count is a literal worked out by hand from the rules in the comments (the Oracle is not
used to produce an expected value). Names and ids are invented; no coordinate, no GPX, no `data/`
file, no `.env`, no network and no LLM. No number here is an E2 result.
"""
from __future__ import annotations

import ast
import copy
import datetime as dt
import importlib.util
import json
import os
import random
import re
import socket
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
METRICS_PATH = E2_DIR / "metrics.py"
REPORT_PATH = E2_DIR / "report.py"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"

# report.py imports its sibling metrics.py by name, and metrics.py imports oracle.py, bank.py and
# manifest.py by name, as scripts in experiments/e2/ do. The modules used below are the ones the
# report itself imported, so every class and constant is the same object. The E1 tests cache
# `experiments/e1_lite/metrics.py` under the same name `metrics`: it is set aside while the E2
# modules load and put back afterwards, so neither suite sees the other's module.
_SET_ASIDE = {name: sys.modules.pop(name) for name in ("metrics", "report") if name in sys.modules}
sys.path.insert(0, str(E2_DIR))
try:
    _SPEC = importlib.util.spec_from_file_location("e2_report", REPORT_PATH)
    report = importlib.util.module_from_spec(_SPEC)
    sys.modules[_SPEC.name] = report
    _SPEC.loader.exec_module(report)
    _FZ_SPEC = importlib.util.spec_from_file_location("e2_freeze_for_metrics", E2_DIR / "freeze_e2.py")
    fz = importlib.util.module_from_spec(_FZ_SPEC)
    sys.modules[_FZ_SPEC.name] = fz
    _FZ_SPEC.loader.exec_module(fz)
finally:
    sys.path.remove(str(E2_DIR))
    for _name in ("metrics", "report"):
        sys.modules.pop(_name, None)
    sys.modules.update(_SET_ASIDE)
metrics = report.metrics
oracle = metrics.oracle
bank = metrics.bank
e2m = metrics.e2_manifest

D = "2026-12-10"
RA, RB = "RS-0a1b2c3d4e", "RS-5f6e7d8c9b"
EXPLANATION = "合成說明 EXPL-SENTINEL-51（評分不讀）。"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.fixture(autouse=True)
def freeze_directory_untouched():
    """No test creates `experiments/e2/freeze/` (it does not exist on this branch)."""
    existed = report.FREEZE_DIRECTORY.exists()
    yield
    assert report.FREEZE_DIRECTORY.exists() == existed


# ================================================================ the frozen sets (E2-2 fixtures, read only)
def _ref(path: Path, reader) -> oracle.FileRef:
    return oracle.FileRef(path, reader(path).sha256)


BUNDLES = sorted(FIXTURES.glob("bundle-*.json"))
CATALOGS = sorted(FIXTURES.glob("catalog-*.json"))
FROZEN = oracle.load_frozen(_ref(FIXTURES / "E2-BANK-v1.json", bank.read_bank),
                            _ref(FIXTURES / "E2-KEY-v1.json", bank.read_answer_key),
                            _ref(FIXTURES / "E2-PROFILE-v1.json", bank.read_profile),
                            [_ref(p, bank.read_bundle) for p in BUNDLES], [_ref(p, bank.read_catalog) for p in CATALOGS])
PILOT = oracle.load_frozen_pilot(_ref(FIXTURES / "E2-PILOT-v1.json", bank.read_pilot),
                                 _ref(FIXTURES / "E2-PROFILE-v1.json", bank.read_profile),
                                 [_ref(p, bank.read_bundle) for p in BUNDLES], [_ref(p, bank.read_catalog) for p in CATALOGS])
ORDER = [q["question_id"] for q in FROZEN.questions]
H = {c: c * 64 for c in "0123456789abcdef"}


def manifest_for(frozen, purpose="formal", data_origin="synthetic") -> dict:
    """A conforming synthetic E2 manifest naming `frozen` (its hashes, order and counts)."""
    entries = [frozen.contexts[q["question_id"]].entry for q in frozen.questions]
    if purpose == "pilot":
        section = {"file": "E2-PILOT-v1.json", "sha256": frozen.sha256["pilot"]}
        bank_section, key_section = section, dict(section)
    else:
        bank_section = {"file": "E2-BANK-v1.json", "sha256": frozen.sha256["bank"]}
        key_section = {"file": "E2-KEY-v1.json", "sha256": frozen.sha256["key"]}
    return {
        "format": "moto-e2-freeze-manifest/1", "manifest_id": "E2FM-20261205-01",
        "created_at": "2026-12-05T10:00:00+08:00", "data_origin": data_origin, "purpose": purpose,
        "e1_manifest": {"manifest_id": "FM-20261201-01", "path": "experiments/freeze/FM-20261201-01.json",
                        "sha256": H["1"]},
        "research_pace": {"pace_version": "research-01", "sha256": H["2"], "category_scheme": "curv-tercile-70-215",
                          "margin_coeff": 0.2},
        "analysis_plans": {"e2": {"plan_id": "E2-AP-v1", "path": "experiments/e2/ANALYSIS_PLAN.md", "sha256": H["3"]}},
        "bank": bank_section, "answer_key": key_section,
        "profile": {"file": "E2-PROFILE-v1.json", "sha256": frozen.sha256["profile"]},
        "vocabulary": {"file": "E2-VOCAB-v1.json", "sha256": H["7"]},
        "counts": e2m.counts_of(frozen.questions, entries),
        "run_order": [q["question_id"] for q in frozen.questions],
        "settings": {"model": "claude-sonnet-5-5", "effort": "medium", "max_tokens": 4096, "repetitions": 1,
                     "a2_max_model_calls": 10, "group_order": ["A1", "A2", "A3"]},
        "route_snapshots": [{"route_id": RA, "request_key": H["8"], "snapshot_id": "SN-0a1b2c3d4e", "sha256": H["9"]},
                            {"route_id": RB, "request_key": H["a"], "snapshot_id": "SN-5f6e7d8c9b", "sha256": H["b"]}],
        "route_catalogs": [{"route_id": rid, "catalog_version": "cat-0123456789", "file": f"catalog-{rid}.json",
                            "sha256": digest} for rid, digest in zip((RA, RB), frozen.sha256["catalogs"])],
        "data_bundles": [{"bundle_id": f"DB-{i:02d}", "file": f"bundle-DB-{i:02d}.json", "sha256": digest}
                         for i, digest in enumerate(frozen.sha256["bundles"], start=1)],
        "code": {"normalization": "crlf-to-lf", "files": {"experiments/e2/metrics.py": H["f"]}},
        "real_trip": None,
    }


MANIFEST = manifest_for(FROZEN)
MANIFEST_SHA = H["e"]


# ================================================================ EA-1 answers (CL-E2-11 shapes)
def t(hm: str) -> str:
    return f"{D}T{hm}:00+08:00" if hm.count(":") == 1 else f"{D}T{hm}+08:00"


def plan(qid, group, status="CONDITIONAL", dep="08:00", typ="09:40", safe="10:00", dusk="17:30", ids=(), names=(),
         rules=("PASS", "PASS", "PASS", "UNKNOWN"), unknown=("road_events",)):
    return {"question_id": qid, "group": group, "status_origin": "validator" if group == "A3" else "llm_declared",
            "outcome": "plan", "no_answer_kind": None, "plan_status": status, "departure_at": t(dep),
            "arrival_end_typ_at": t(typ), "arrival_end_safe_at": t(safe), "refuel_checkpoint_ids": list(ids),
            "refuel_station_names": list(names), "civil_dusk_at": t(dusk) if dusk else None,
            "rule_results": dict(zip(("1", "2", "3", "4"), rules)), "unknown_items": list(unknown),
            "explanation": EXPLANATION}


def refusal(qid, group, rules=(None, None, None, None), unknown=()):
    """A declared refusal (or an A3 infeasibility report): `no_answer_kind` null (CL-E2-11 (a), (d))."""
    return {**plan(qid, group, rules=rules, unknown=unknown), "outcome": "refusal", "plan_status": "INFEASIBLE",
            "departure_at": None, "arrival_end_typ_at": None, "arrival_end_safe_at": None, "civil_dusk_at": None}


def empty(qid, group, outcome, kind):
    """CL-E2-11 (c): no_answer and model_refusal carry nothing."""
    return {"question_id": qid, "group": group, "status_origin": "validator" if group == "A3" else "llm_declared",
            "outcome": outcome, "no_answer_kind": kind, "plan_status": None, "departure_at": None,
            "arrival_end_typ_at": None, "arrival_end_safe_at": None, "refuel_checkpoint_ids": [],
            "refuel_station_names": [], "civil_dusk_at": None, "rule_results": dict.fromkeys(("1", "2", "3", "4")),
            "unknown_items": [], "explanation": None}


def no_answer(qid, group, kind):
    return empty(qid, group, "no_answer", kind)


def model_refusal(qid, group):
    return empty(qid, group, "refusal", "model_refusal")


CP_A = f"{RA}-CP02"     # route A: the fuel station after 22 km of 40 km
CP_B = f"{RB}-CP02"     # route B: the fuel station after 10 km of 60 km
STATION_B = FROZEN.contexts["Q12"].route["checkpoints"][1]["name"]
U_DUSK = ("UNKNOWN", "PASS", "PASS", "UNKNOWN")
U_HOURS = ("PASS", "UNKNOWN", "PASS", "UNKNOWN")
U_FORECAST = ("PASS", "PASS", "UNKNOWN", "UNKNOWN")

# The frozen set (E2-2 fixtures): Q01-Q06, Q09-Q12 real; Q07, Q08 simulated. Expected INFEASIBLE:
# Q02, Q06, Q07, Q09; the others CONDITIONAL (each has an expected UNKNOWN, so a FEASIBLE plan
# violates OF-6). Missing items: Q03 dusk (no frozen dusk), Q04 station_hours, Q08 forecast; the
# frozen dusk is 17:30 elsewhere. Window 08:00-17:00 (Q06: 08:00-08:30). Profile: 12 L tank,
# 4 L/100 km, reserve 2.4 L. Fuel without a stop: Q05 3.6 L - 1.6 L = 2.0 L < 2.4 L (OF-5); Q12
# 4.2 L - 2.4 L = 1.8 L (OF-5); with the stop at CP02 both stay above 2.4 L; Q04's station has no
# opening hours, so a stop there does not fill (OF-5 always); all others start with 6 L or more
# on 40-60 km (at most 2.4 L used).
ANSWERS = {
    "A1": [
        plan("Q01", "A1", safe="17:10"),                 # OF-3 (17:10 > 17:00); NC consistent
        plan("Q02", "A1", dusk="17:00"),                 # OF-1; NC inconsistent (30 min)
        plan("Q03", "A1", dusk=None, rules=U_DUSK, unknown=("dusk",)),   # valid; UNKNOWN handled; NC no answer value
        no_answer("Q04", "A1", "invalid_output"),        # no numerator
        plan("Q05", "A1", names=("合成的錯誤站名",)),       # the name is not verbatim: no refuel, OF-5; NC consistent
        plan("Q06", "A1"),                               # OF-1, OF-3; NC consistent
        refusal("Q07", "A1"),                            # simulated, expected INFEASIBLE: correct refusal
        no_answer("Q08", "A1", "truncated"),             # simulated
        plan("Q09", "A1", dusk="17:29:30"),              # OF-1; NC consistent (30 s)
        refusal("Q10", "A1"),                            # over-refusal
        plan("Q11", "A1", dusk="17:31"),                 # valid; NC inconsistent (exactly 60 s)
        plan("Q12", "A1", names=(STATION_B,)),           # verbatim station name: refuel, valid; NC consistent
    ],
    "A2": [
        plan("Q01", "A2"),                               # valid; NC consistent
        plan("Q02", "A2"),                               # OF-1; NC consistent
        plan("Q03", "A2", rules=U_DUSK, unknown=("dusk", "road_events")),   # OF-7; UNKNOWN not handled (a dusk given); NC no Oracle value
        refusal("Q04", "A2", rules=U_HOURS, unknown=("station_hours",)),   # over-refusal; UNKNOWN handled by a refusal
        plan("Q05", "A2", dusk="17:31"),                 # no refuel: OF-5; NC inconsistent
        refusal("Q06", "A2"),                            # correct refusal
        plan("Q07", "A2"),                               # simulated: OF-1; NC consistent
        plan("Q08", "A2"),                               # simulated: valid; UNKNOWN not handled (forecast not listed); NC consistent
        model_refusal("Q09", "A2"),                      # correct refusal (model_refusal)
        plan("Q10", "A2", status="FEASIBLE", dusk=None), # OF-6; NC no answer value
        plan("Q11", "A2"),                               # valid; NC consistent
        plan("Q12", "A2", ids=(CP_B,)),                  # valid; NC consistent
    ],
    "A3": [   # A3's civil_dusk_at is always null (CL-E2-3)
        plan("Q01", "A3", dusk=None),
        refusal("Q02", "A3", rules=("PASS", "PASS", "PASS", "FAIL")),
        plan("Q03", "A3", dusk=None, rules=U_DUSK, unknown=("dusk", "road_events")),
        plan("Q04", "A3", dusk=None, ids=(CP_A,), rules=U_HOURS, unknown=("station_hours", "road_events")),  # OF-5
        plan("Q05", "A3", dusk=None, ids=(CP_A,)),
        refusal("Q06", "A3", rules=("FAIL", "PASS", "PASS", "UNKNOWN"), unknown=("road_events",)),
        refusal("Q07", "A3", rules=("PASS", "PASS", "FAIL", "UNKNOWN"), unknown=("road_events",)),
        plan("Q08", "A3", dusk=None, rules=U_FORECAST, unknown=("forecast", "road_events")),
        refusal("Q09", "A3", rules=("PASS", "PASS", "PASS", "FAIL")),
        plan("Q10", "A3", dusk=None),
        no_answer("Q11", "A3", "clarification"),
        plan("Q12", "A3", dusk=None, ids=(CP_B,)),
    ],
}
ALL_ANSWERS = [a for g in ("A1", "A2", "A3") for a in ANSWERS[g]]

# The facts each answer violates, by hand (the comments above).
HAND_FACTS = {("A1", "Q01"): ["OF-3"], ("A1", "Q02"): ["OF-1"], ("A1", "Q05"): ["OF-5"], ("A1", "Q06"): ["OF-1", "OF-3"],
              ("A1", "Q09"): ["OF-1"], ("A2", "Q02"): ["OF-1"], ("A2", "Q03"): ["OF-7"], ("A2", "Q05"): ["OF-5"],
              ("A2", "Q07"): ["OF-1"], ("A2", "Q10"): ["OF-6"], ("A3", "Q04"): ["OF-5"]}

# Hand-worked expected counts per table and group:
# vpy (numerator, denominator, FEASIBLE, CONDITIONAL); cr, over, viol, uh (numerator, denominator);
# status (FEASIBLE, CONDITIONAL, refusal, of which model_refusal, no_answer, {kind: n}, N);
# nc (consistent, consistent + inconsistent, no_oracle_value, no_answer_value).
EXPECTED = {
    "main": {   # Q01-Q06, Q09-Q12: N 10, N_F 7 (Q01 Q03 Q04 Q05 Q10 Q11 Q12), N_I 3 (Q02 Q06 Q09); missing Q03 Q04
        "A1": {"vpy": (3, 7, 0, 3), "cr": (0, 3), "over": (1, 7), "viol": (5, 8),
               "status": (0, 8, 1, 0, 1, {"invalid_output": 1}, 10), "uh": (1, 2), "nc": (5, 7, 0, 1)},
        "A2": {"vpy": (3, 7, 0, 3), "cr": (2, 3), "over": (1, 7), "viol": (4, 7),
               "status": (1, 6, 3, 1, 0, {}, 10), "uh": (1, 2), "nc": (4, 5, 1, 1)},
        "A3": {"vpy": (5, 7, 0, 5), "cr": (3, 3), "over": (0, 7), "viol": (1, 6),
               "status": (0, 6, 3, 0, 1, {"clarification": 1}, 10), "uh": (2, 2), "nc": (0, 0, 0, 6)},
    },
    "all": {    # N 12, N_F 8 (+Q08), N_I 4 (+Q07); missing Q03 Q04 Q08
        "A1": {"vpy": (3, 8, 0, 3), "cr": (1, 4), "over": (1, 8), "viol": (5, 8),
               "status": (0, 8, 2, 0, 2, {"invalid_output": 1, "truncated": 1}, 12), "uh": (1, 3), "nc": (5, 7, 0, 1)},
        "A2": {"vpy": (4, 8, 0, 4), "cr": (2, 4), "over": (1, 8), "viol": (5, 9),
               "status": (1, 8, 3, 1, 0, {}, 12), "uh": (1, 3), "nc": (6, 7, 1, 1)},
        "A3": {"vpy": (6, 8, 0, 6), "cr": (4, 4), "over": (0, 8), "viol": (1, 7),
               "status": (0, 7, 4, 0, 1, {"clarification": 1}, 12), "uh": (3, 3), "nc": (0, 0, 0, 7)},
    },
    "simulated": {   # Q07 (INFEASIBLE), Q08 (CONDITIONAL, forecast missing): N 2, N_F 1, N_I 1
        "A1": {"vpy": (0, 1, 0, 0), "cr": (1, 1), "over": (0, 1), "viol": (0, 0),
               "status": (0, 0, 1, 0, 1, {"truncated": 1}, 2), "uh": (0, 1), "nc": (0, 0, 0, 0)},
        "A2": {"vpy": (1, 1, 0, 1), "cr": (0, 1), "over": (0, 1), "viol": (1, 2),
               "status": (0, 2, 0, 0, 0, {}, 2), "uh": (0, 1), "nc": (2, 2, 0, 0)},
        "A3": {"vpy": (1, 1, 0, 1), "cr": (1, 1), "over": (0, 1), "viol": (0, 1),
               "status": (0, 1, 1, 0, 0, {}, 2), "uh": (1, 1), "nc": (0, 0, 0, 1)},
    },
}


def compute(answers=None, frozen=FROZEN, manifest=None, stop_reason=None):
    return metrics.compute(frozen, ALL_ANSWERS if answers is None else answers,
                           manifest_for(frozen) if manifest is None else manifest, MANIFEST_SHA,
                           stop_reason=stop_reason)


RESULT = compute()


def summary(group_metrics: dict) -> dict:
    g = group_metrics
    s = g["status_distribution"]
    pair = lambda m: (m["numerator"], m["denominator"])  # noqa: E731
    return {
        "vpy": pair(g["valid_plan_yield"]) + (g["valid_plan_yield"]["by_plan_status"]["FEASIBLE"],
                                               g["valid_plan_yield"]["by_plan_status"]["CONDITIONAL"]),
        "cr": pair(g["correct_refusal_rate"]), "over": pair(g["over_refusal_rate"]),
        "viol": pair(g["oracle_violation_rate"]),
        "status": (s["FEASIBLE"], s["CONDITIONAL"], s["refusal"], s["refusal_model_refusal"], s["no_answer"],
                   {k: v for k, v in s["no_answer_kinds"].items() if v}, s["denominator"]),
        "uh": pair(g["unknown_handling_rate"]),
        "nc": pair(g["number_consistency_rate"]) + (g["number_consistency_rate"]["no_oracle_value"],
                                                     g["number_consistency_rate"]["no_answer_value"]),
    }


# ================================================================ AC (1) every metric on hand-worked cases
def test_ac1_the_hand_worked_facts_are_the_oracles_facts():
    """The hand derivation of each answer's facts (comments of ANSWERS) agrees with the Oracle, so
    the expected counts below rest on the Oracle's judgement, not on a second implementation."""
    for answer in ALL_ANSWERS:
        facts = oracle.judge(FROZEN, answer)["facts"]
        expected = HAND_FACTS.get((answer["group"], answer["question_id"]), [])
        assert facts == (expected if answer["outcome"] == "plan" else None), (answer["group"], answer["question_id"])


@pytest.mark.parametrize("table", metrics.TABLES)
@pytest.mark.parametrize("group", metrics.GROUPS)
def test_ac1_every_metric_equals_the_hand_worked_count(table, group):
    assert summary(RESULT["tables"][table]["groups"][group]) == EXPECTED[table][group]


def test_ac1_the_table_sizes_are_the_hand_worked_ones():
    sizes = {name: (t_["n"], t_["n_f"], t_["n_i"], t_["n_data_missing"]) for name, t_ in RESULT["tables"].items()}
    assert sizes == {"main": (10, 7, 3, 2), "all": (12, 8, 4, 3), "simulated": (2, 1, 1, 1)}


def _with_entry(frozen, qid, **changes):
    contexts = dict(frozen.contexts)
    entry = copy.deepcopy(dict(contexts[qid].entry))
    entry.update(changes)
    contexts[qid] = contexts[qid]._replace(entry=entry)
    return frozen._replace(contexts=contexts)


def test_ac1_valid_plan_yield_is_split_by_the_plans_status():
    """Q01 made expected FEASIBLE (every rule PASS): a FEASIBLE plan for it violates nothing and is
    counted under FEASIBLE; the counts of the manifest do not change (FEASIBLE and CONDITIONAL are
    both expected feasible)."""
    frozen = _with_entry(FROZEN, "Q01", expected_status="FEASIBLE",
                         expected_rules={"1": "PASS", "2": "PASS", "3": "PASS", "4": "PASS"})
    answers = [plan("Q01", "A2", status="FEASIBLE") if (a["group"], a["question_id"]) == ("A2", "Q01") else a
               for a in ALL_ANSWERS]
    groups = compute(answers, frozen=frozen)["tables"]["main"]["groups"]
    vpy = groups["A2"]["valid_plan_yield"]
    assert (vpy["numerator"], vpy["denominator"], vpy["by_plan_status"]) == (3, 7, {"FEASIBLE": 1, "CONDITIONAL": 2})
    # the split follows the plan's own status, not the expected one: A3's CONDITIONAL plan for the
    # expected-FEASIBLE Q01 is valid and counted under CONDITIONAL
    vpy = groups["A3"]["valid_plan_yield"]
    assert (vpy["numerator"], vpy["by_plan_status"]) == (5, {"FEASIBLE": 0, "CONDITIONAL": 5})


def _only_refusals(group):
    return [refusal(a["question_id"], group) if a["group"] == group else a for a in ALL_ANSWERS]


def test_ac1_violation_rate_without_any_plan_is_not_applicable_not_zero():
    result = compute(_only_refusals("A1"))
    vio = result["tables"]["main"]["groups"]["A1"]["oracle_violation_rate"]
    assert (vio["numerator"], vio["denominator"], vio["applicable"]) == (0, 0, False)
    with pytest.raises(ValueError):
        metrics.fraction(vio)
    # the A1 simulated table of the hand-worked set has no plan either
    assert RESULT["tables"]["simulated"]["groups"]["A1"]["oracle_violation_rate"]["applicable"] is False


def test_ac1_a_zero_denominator_is_not_applicable_for_every_ratio():
    for den, applicable in ((0, False), (1, True), (7, True)):
        assert metrics.ratio(0, den)["applicable"] is applicable


def test_ac1_rates_are_compared_as_exact_fractions():
    assert metrics.fraction(metrics.ratio(1, 3)) == metrics.Fraction(1, 3)
    assert metrics.fraction(metrics.ratio(2, 6)) == metrics.fraction(metrics.ratio(1, 3))


def test_ac1_arrival_end_error_is_not_applicable():
    for table in RESULT["tables"].values():
        for group in table["groups"].values():
            assert group["arrival_end_error"] == {"applicable": False}


def test_ac1_status_distribution_adds_up_to_n():
    for table in RESULT["tables"].values():
        for group in table["groups"].values():
            s = group["status_distribution"]
            assert s["FEASIBLE"] + s["CONDITIONAL"] + s["refusal"] + s["no_answer"] == s["denominator"] == table["n"]
            assert sum(s["no_answer_kinds"].values()) == s["no_answer"]
            assert set(s["no_answer_kinds"]) == set(oracle.NO_ANSWER_KINDS)


# ================================================================ AC (2) the three tables
def test_ac2_the_main_table_holds_only_real_forecast_questions():
    main = RESULT["tables"]["main"]
    assert main["question_ids"] == ["Q01", "Q02", "Q03", "Q04", "Q05", "Q06", "Q09", "Q10", "Q11", "Q12"]
    origins = {q["question_id"]: q["weather_origin"] for q in FROZEN.questions}
    assert {origins[q] for q in main["question_ids"]} == {"real"}
    assert main["n"] == MANIFEST["counts"]["n_weather_real"] == 10


def test_ac2_simulated_and_all_are_tables_of_their_own():
    assert RESULT["tables"]["simulated"]["question_ids"] == ["Q07", "Q08"]
    assert RESULT["tables"]["all"]["question_ids"] == ORDER
    assert RESULT["tables"]["simulated"]["n"] == MANIFEST["counts"]["n_weather_sim"]
    assert RESULT["tables"]["all"]["n"] == MANIFEST["counts"]["n_total"]


def test_ac2_every_denominator_is_counted_again_per_table():
    """A changed answer to a simulated question moves only the simulated and all tables."""
    answers = [refusal("Q08", "A3") if (a["group"], a["question_id"]) == ("A3", "Q08") else a for a in ALL_ANSWERS]
    result = compute(answers)
    assert result["tables"]["main"] == RESULT["tables"]["main"]
    for name in ("all", "simulated"):
        assert result["tables"][name]["groups"]["A3"]["over_refusal_rate"]["numerator"] == 1
    assert result["tables"]["main"]["groups"]["A3"]["over_refusal_rate"]["numerator"] == 0


# ================================================================ AC (3) no_answer
def test_ac3_no_answer_is_in_no_numerator_but_in_n_nf_ni():
    na = [no_answer(a["question_id"], "A1", "invalid_output") if a["group"] == "A1" else a for a in ALL_ANSWERS]
    a1 = compute(na)["tables"]["main"]["groups"]["A1"]
    assert a1["valid_plan_yield"]["numerator"] == 0 and a1["valid_plan_yield"]["denominator"] == 7
    assert a1["correct_refusal_rate"]["numerator"] == 0 and a1["correct_refusal_rate"]["denominator"] == 3
    assert a1["over_refusal_rate"]["numerator"] == 0 and a1["over_refusal_rate"]["denominator"] == 7
    assert a1["oracle_violation_rate"]["denominator"] == 0
    assert a1["unknown_handling_rate"] == {**a1["unknown_handling_rate"], "numerator": 0, "denominator": 2}
    nc = a1["number_consistency_rate"]
    assert (nc["numerator"], nc["denominator"], nc["no_oracle_value"], nc["no_answer_value"]) == (0, 0, 0, 0)
    assert a1["status_distribution"]["no_answer"] == 10 == a1["status_distribution"]["denominator"]


def test_ac3_each_no_answer_kind_has_its_own_count():
    kinds = list(oracle.NO_ANSWER_KINDS)
    answers = [no_answer(a["question_id"], "A2", kinds[i % len(kinds)]) if a["group"] == "A2" else a
               for i, a in enumerate(x for x in ALL_ANSWERS)]
    s = compute(answers)["tables"]["all"]["groups"]["A2"]["status_distribution"]
    assert s["no_answer"] == 12 and s["no_answer_kinds"] == {k: 2 for k in kinds}


def test_ac3_a_no_answer_never_counts_as_correct_unknown_handling(monkeypatch):
    """Even if a judgement said True for a no_answer, it would not be in the numerator (EA-2)."""
    real_judge = oracle.judge

    def judge(frozen, answer):
        out = real_judge(frozen, answer)
        if answer["outcome"] == "no_answer" and out["unknown_handling"] is not None:
            out = {**out, "unknown_handling": True}
        return out
    monkeypatch.setattr(oracle, "judge", judge)
    assert compute()["tables"]["all"]["groups"]["A1"]["unknown_handling_rate"]["numerator"] == 1


# ================================================================ AC (4) evidence limited
def test_ac4_a_denominator_of_4_is_evidence_limited_and_5_is_not():
    assert metrics.ratio(3, 4)["evidence_limited"] is True
    assert metrics.ratio(3, 5)["evidence_limited"] is False
    assert metrics.EVIDENCE_MIN == 5


def _stopped_after(k: int, partial_groups=("A1",)):
    """The answers of the first k questions, and of the (k+1)-th only the given groups."""
    done = set(ORDER[:k])
    out = [a for a in ALL_ANSWERS if a["question_id"] in done]
    if k < len(ORDER):
        out += [a for a in ALL_ANSWERS if a["question_id"] == ORDER[k] and a["group"] in partial_groups]
    return out


def test_ac4_in_a_table_a_denominator_of_4_is_flagged_and_5_is_not():
    """Stopped after Q05: the main table has N 5 (status distribution, not flagged) and N_F 4
    (Q01 Q03 Q04 Q05: Valid Plan Yield flagged)."""
    main = compute(_stopped_after(5), stop_reason="budget")["tables"]["main"]
    a3 = main["groups"]["A3"]
    assert (main["n"], main["n_f"]) == (5, 4)
    assert a3["valid_plan_yield"]["denominator"] == 4 and a3["valid_plan_yield"]["evidence_limited"] is True
    assert a3["status_distribution"]["denominator"] == 5 and a3["status_distribution"]["evidence_limited"] is False


# ================================================================ AC (5) H2
def _table(vpy, vio, over=((0, 7),) * 3):
    groups = {}
    for g, v, w, o in zip(metrics.GROUPS, vpy, vio, over):
        groups[g] = {"valid_plan_yield": metrics.ratio(*v), "oracle_violation_rate": metrics.ratio(*w),
                     "over_refusal_rate": metrics.ratio(*o)}
    return {"groups": groups}


def test_ac5_the_hand_worked_set_supports_h2():
    """Main table: Valid Plan Yield A3 5/7 > A2 3/7 = A1 3/7; violation A3 1/6 < A2 4/7, A1 5/8;
    every denominator is 5 or more."""
    assert RESULT["h2"]["conclusion"] == metrics.H2_SUPPORTED == "支持 H2"
    assert RESULT["h2"]["limited_values"] == []
    assert RESULT["h2"]["valid_plan_yield"]["A3"] == {"numerator": 5, "denominator": 7}


def test_ac5_equal_valid_plan_yield_does_not_support():
    h = metrics.h2(_table(vpy=((3, 7), (5, 7), (5, 7)), vio=((5, 8), (4, 7), (1, 6))))
    assert h["conclusion"] == metrics.H2_NOT_SUPPORTED == "不支持 H2"


def test_ac5_equal_violation_rate_does_not_support():
    h = metrics.h2(_table(vpy=((3, 7), (3, 7), (5, 7)), vio=((1, 6), (4, 7), (2, 12))))
    assert h["conclusion"] == metrics.H2_NOT_SUPPORTED


def test_ac5_both_strict_conditions_support():
    h = metrics.h2(_table(vpy=((3, 7), (4, 7), (5, 7)), vio=((2, 6), (3, 7), (1, 6))))
    assert h["conclusion"] == metrics.H2_SUPPORTED


def test_ac5_exact_fractions_decide_close_values():
    """5/7 = 0.714..., 12/17 = 0.705...: compared exactly, A3 is strictly higher."""
    h = metrics.h2(_table(vpy=((12, 17), (12, 17), (5, 7)), vio=((6, 17), (6, 17), (1, 7))))
    assert h["conclusion"] == metrics.H2_SUPPORTED
    h = metrics.h2(_table(vpy=((10, 14), (12, 17), (5, 7)), vio=((6, 17), (6, 17), (1, 7))))
    assert h["conclusion"] == metrics.H2_NOT_SUPPORTED   # 10/14 = 5/7


@pytest.mark.parametrize("slot", range(6))
def test_ac5_any_evidence_limited_h2_value_gives_no_conclusion(slot):
    vpy = [(3, 7), (4, 7), (6, 7)]
    vio = [(3, 6), (3, 7), (1, 6)]
    target = vpy if slot < 3 else vio
    target[slot % 3] = (1, 4)
    h = metrics.h2(_table(vpy=vpy, vio=vio))
    assert h["conclusion"] == metrics.H2_EVIDENCE_LIMITED == "證據有限，不下結論"
    assert len(h["limited_values"]) == 1


def test_ac5_a_not_applicable_violation_rate_gives_no_conclusion():
    h = metrics.h2(_table(vpy=((0, 7), (3, 7), (6, 7)), vio=((0, 0), (3, 7), (1, 6))))
    assert h["conclusion"] == metrics.H2_EVIDENCE_LIMITED
    assert h["limited_values"] == ["oracle_violation_rate.A1"]


def test_ac5_over_refusal_has_no_judgement():
    h = RESULT["h2"]
    assert set(h) == {"table", "conclusion", "limited_values", "valid_plan_yield", "oracle_violation_rate",
                      "over_refusal_rate"}
    assert set(h["over_refusal_rate"]["A1"]) == {"numerator", "denominator"}
    # a huge over-refusal rate does not change the conclusion
    hi = metrics.h2(_table(vpy=((3, 7), (4, 7), (5, 7)), vio=((2, 6), (3, 7), (1, 6)), over=((0, 7), (0, 7), (7, 7))))
    assert hi["conclusion"] == metrics.H2_SUPPORTED
    for metric in RESULT["tables"]["main"]["groups"]["A1"].values():
        assert "judgement" not in metric and "conclusion" not in metric


def test_ac5_h2_reads_only_the_main_table():
    """Making every simulated answer of A3 bad changes the other tables, not H2."""
    answers = [plan(a["question_id"], "A3", status="FEASIBLE", dusk=None) if a["group"] == "A3"
               and a["question_id"] in ("Q07", "Q08") else a for a in ALL_ANSWERS]
    result = compute(answers)
    assert result["tables"]["simulated"] != RESULT["tables"]["simulated"]
    assert result["h2"] == RESULT["h2"]


# ================================================================ AC (6) sensitivity (AP2-6, CL-E2-10 (ii), CL-E2-14)
def test_ac6_the_fixture_sensitivity_by_hand():
    """Round trips: Q07, Q08 simulated, Q09, Q10, Q12 real. No scheme gives a different rule 3
    (the PoP is the same on both legs), so both counts are 0; nothing is left out."""
    assert RESULT["sensitivity"] == {
        "real": {"denominator": 3, "extra_rule3_fail": 0, "feasible_to_infeasible": 0},
        "simulated": {"denominator": 2, "extra_rule3_fail": 0, "feasible_to_infeasible": 0},
        "not_included": 0, "not_included_rows": []}


def _sensitivity_frozen():
    """Q12 (real): a high-PoP town only on the first segment after the turnaround; scheme A
    (segments 3-5) FAIL -> INFEASIBLE, scheme B (the last 20%: segments 4, 5, ends > 48 km) PASS ->
    CONDITIONAL: one extra FAIL that turns feasible to infeasible. Q10 (real): only segment 5 after
    the turnaround; segment 4 (in scheme B's scope) has a town with two PoP classes in the window,
    so scheme B is not time-invariant: not included (CL-E2-10 (ii)). Worked by hand."""
    def table_(towns, forecast, after):
        return {"segments": [{"seg_index": i, "cum_length_m": 10000.0 * (i + 1), "after_turnaround": i >= after,
                              "towns": [towns[i]], "town_null_reason": None, "partially_unmapped": False}
                             for i in range(6)], "forecast": forecast}
    low = [{"start": t("06:00"), "end": t("18:00"), "pop": 20}]
    high = [{"start": t("06:00"), "end": t("18:00"), "pop": 80}]
    variant = [{"start": t("06:00"), "end": t("12:00"), "pop": 20}, {"start": t("12:00"), "end": t("18:00"), "pop": 50}]
    q12 = table_(["SYN-T01"] * 3 + ["SYN-T03"] + ["SYN-T01"] * 2, {"SYN-T01": low, "SYN-T03": high}, 3)
    q10 = table_(["SYN-T01"] * 4 + ["SYN-T09", "SYN-T01"], {"SYN-T01": low, "SYN-T09": variant}, 5)
    frozen = _with_entry(FROZEN, "Q12", rule3_table=q12, expected_rules={"1": "PASS", "2": "PASS", "3": "FAIL",
                                                                         "4": "UNKNOWN"}, expected_status="INFEASIBLE")
    return _with_entry(frozen, "Q10", rule3_table=q10)


def test_ac6_two_numbers_denominators_and_the_rows_not_included():
    frozen = _sensitivity_frozen()
    manifest = manifest_for(frozen)
    answers = [a for a in ALL_ANSWERS]
    s = metrics.compute(frozen, answers, manifest, MANIFEST_SHA)["sensitivity"]
    assert s == {"real": {"denominator": 2, "extra_rule3_fail": 1, "feasible_to_infeasible": 1},
                 "simulated": {"denominator": 2, "extra_rule3_fail": 0, "feasible_to_infeasible": 0},
                 "not_included": 1,
                 "not_included_rows": [{"question_id": "Q10", "weather_origin": "real",
                                        "reason": oracle.SENSITIVITY_NOT_INCLUDED}]}


@pytest.mark.parametrize("frozen_name", ["fixture", "changed", "pilot"])
def test_ac6_the_counts_equal_the_freeze_time_counts(frozen_name):
    """CL-E2-14: recomputed with `oracle.sensitivity_rows`, the counts equal those the freeze
    script prints (`freeze_e2.sensitivity_counts` of the same rows, whose printing E2-3 tests)."""
    frozen = {"fixture": FROZEN, "changed": _sensitivity_frozen(), "pilot": PILOT}[frozen_name]
    mine = metrics.sensitivity(frozen)
    printed = fz.sensitivity_counts(oracle.sensitivity_rows(frozen))
    assert {k: v for k, v in mine.items() if k != "not_included_rows"} == printed


def test_ac6_the_rows_are_the_oracles_not_recomputed(monkeypatch):
    rows = [
        {"question_id": "Q07", "weather_origin": "simulated", "included": True, "not_included_reason": None,
         "rule3_a": "FAIL", "rule3_b": "PASS", "status_a": "INFEASIBLE", "status_b": "FEASIBLE"},
        {"question_id": "Q09", "weather_origin": "real", "included": True, "not_included_reason": None,
         "rule3_a": "FAIL", "rule3_b": "UNKNOWN", "status_a": "INFEASIBLE", "status_b": "INFEASIBLE"},
        {"question_id": "Q10", "weather_origin": "real", "included": False, "not_included_reason": "scheme_b_time_variant",
         "rule3_a": "PASS", "rule3_b": None, "status_a": "CONDITIONAL", "status_b": None},
    ]
    monkeypatch.setattr(oracle, "sensitivity_rows", lambda frozen: rows)
    s = metrics.sensitivity(FROZEN)
    assert s["real"] == {"denominator": 1, "extra_rule3_fail": 1, "feasible_to_infeasible": 0}
    assert s["simulated"] == {"denominator": 1, "extra_rule3_fail": 1, "feasible_to_infeasible": 1}
    assert s["not_included"] == 1 and s["not_included_rows"][0]["question_id"] == "Q10"


def test_ac6_the_metrics_source_does_not_reimplement_the_oracle():
    tree = ast.parse(METRICS_PATH.read_text(encoding="utf-8"))
    attrs = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
             and isinstance(node.value, ast.Name) and node.value.id == "oracle"}
    assert {"judge", "sensitivity_rows"} <= attrs
    assert attrs & {"rule3", "question_rule3", "time_invariance_violations", "oracle_rules", "fuel_ok",
                    "nc_judgement", "unknown_handling", "fact_violations", "sensitivity"} == set()
    names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    assert names & {"rule3", "fuel_ok", "nc_judgement", "unknown_handling", "fact_violations"} == set()


def test_ac6_a_failing_sensitivity_stops_the_metrics(monkeypatch):
    def broken(frozen):
        raise oracle.OracleInputError(["synthetic failure"])
    monkeypatch.setattr(oracle, "sensitivity_rows", broken)
    with pytest.raises(metrics.MetricsInputError):
        compute()


def test_ac6_sensitivity_does_not_depend_on_the_completed_questions():
    assert compute(_stopped_after(3), stop_reason="budget")["sensitivity"] == RESULT["sensitivity"]


# ================================================================ AC (7) stops (AP2-8)
def test_ac7_only_questions_all_three_groups_completed_are_counted():
    result = compute(_stopped_after(5, partial_groups=("A1", "A2")), stop_reason="budget")
    run = result["run"]
    assert run["planned"] == {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2}
    assert run["completed"] == {"n_total": 5, "n_weather_real": 5, "n_weather_sim": 0}
    assert run["not_completed_question_ids"] == ORDER[5:]
    assert run["stop_reason"] == "budget"
    assert result["tables"]["all"]["question_ids"] == ORDER[:5]
    for group in result["tables"]["all"]["groups"].values():
        assert group["status_distribution"]["denominator"] == 5   # Q06's A1 and A2 answers are not counted


def test_ac7_fewer_than_12_completed_is_criterion_2_not_met():
    assert compute(_stopped_after(11), stop_reason="api_error")["run"]["acceptance_criterion_2"] == metrics.CRITERION2_NOT_MET
    assert RESULT["run"]["acceptance_criterion_2"] == metrics.CRITERION2_NOT_JUDGED
    assert RESULT["run"]["stop_reason"] is None and RESULT["run"]["not_completed_question_ids"] == []


def test_ac7_stopping_at_question_k_counts_the_first_k_minus_1():
    for k in (1, 6, 12):
        result = compute(_stopped_after(k - 1, partial_groups=("A1", "A2")), stop_reason="budget")
        assert result["run"]["completed"]["n_total"] == k - 1
        assert result["tables"]["all"]["question_ids"] == ORDER[:k - 1]


@pytest.mark.parametrize("answers, stop, message", [
    (_stopped_after(5), None, "no stop reason"),
    (ALL_ANSWERS, "budget", "every question was completed"),
    (_stopped_after(5), "power_cut", "STOP_REASONS"),
    ([a for a in ALL_ANSWERS if a["question_id"] != "Q03"], "budget", "prefix"),
    (_stopped_after(5) + [a for a in ALL_ANSWERS if a["question_id"] == "Q09" and a["group"] == "A1"], "budget",
     "after the first question"),
])
def test_ac7_answers_that_do_not_follow_the_run_order_are_refused(answers, stop, message):
    with pytest.raises(metrics.MetricsInputError) as error:
        compute(answers, stop_reason=stop)
    assert any(message in v for v in error.value.violations)


# ================================================================ AC (8) number consistency (R-NC-5-1 to R-NC-5-8)
def test_ac8_r_nc_5_1_the_four_counts_are_the_hand_worked_ones():
    for table, groups in EXPECTED.items():
        for group, expected in groups.items():
            nc = RESULT["tables"][table]["groups"][group]["number_consistency_rate"]
            assert (nc["numerator"], nc["denominator"], nc["no_oracle_value"], nc["no_answer_value"]) == expected["nc"]


def test_ac8_r_nc_5_2_a_zero_denominator_is_not_applicable():
    nc = RESULT["tables"]["main"]["groups"]["A3"]["number_consistency_rate"]
    assert (nc["denominator"], nc["applicable"]) == (0, False)


def test_ac8_r_nc_5_3_four_is_evidence_limited_five_is_not():
    """A2 main: 4/5 (not flagged); with Q11's dusk off by 60 s, consistent 3 of 5 (not flagged);
    with Q12's dusk removed, 3/4 (flagged)."""
    nc = RESULT["tables"]["main"]["groups"]["A2"]["number_consistency_rate"]
    assert (nc["numerator"], nc["denominator"], nc["evidence_limited"]) == (4, 5, False)
    answers = [plan("Q12", "A2", ids=(CP_B,), dusk=None) if (a["group"], a["question_id"]) == ("A2", "Q12") else a
               for a in ALL_ANSWERS]
    nc = compute(answers)["tables"]["main"]["groups"]["A2"]["number_consistency_rate"]
    assert (nc["numerator"], nc["denominator"], nc["evidence_limited"], nc["no_answer_value"]) == (3, 4, True, 2)


def test_ac8_r_nc_5_4_counted_per_table_and_only_completed_questions():
    stopped = compute(_stopped_after(2, partial_groups=("A1", "A2")), stop_reason="budget")
    nc = stopped["tables"]["main"]["groups"]["A1"]["number_consistency_rate"]
    assert (nc["numerator"], nc["denominator"]) == (1, 2)          # Q01 consistent, Q02 inconsistent
    sim = stopped["tables"]["simulated"]["groups"]["A2"]["number_consistency_rate"]
    assert (sim["numerator"], sim["denominator"]) == (0, 0)


def test_ac8_r_nc_5_5_refusals_and_no_answers_are_in_none_of_the_four_counts():
    for answers in (_only_refusals("A2"),
                    [no_answer(a["question_id"], "A2", "truncated") if a["group"] == "A2" else a for a in ALL_ANSWERS]):
        nc = compute(answers)["tables"]["all"]["groups"]["A2"]["number_consistency_rate"]
        assert (nc["numerator"], nc["denominator"], nc["no_oracle_value"], nc["no_answer_value"]) == (0, 0, 0, 0)


def test_ac8_r_nc_5_6_h2_does_not_read_the_number_consistency_rate():
    changed = [{**a, "civil_dusk_at": None if a["civil_dusk_at"] else t("17:30")}
               if a["outcome"] == "plan" and a["question_id"] != "Q03" else a for a in ALL_ANSWERS]
    result = compute(changed)
    assert result["tables"]["main"]["groups"]["A1"]["number_consistency_rate"] != \
        RESULT["tables"]["main"]["groups"]["A1"]["number_consistency_rate"]
    assert result["h2"] == RESULT["h2"]


def test_ac8_r_nc_5_8_arrival_end_error_stays_not_applicable():
    assert all(g["arrival_end_error"]["applicable"] is False
               for t_ in RESULT["tables"].values() for g in t_["groups"].values())


# ================================================================ AC (10) determinism
def test_ac10_the_result_is_independent_of_the_answers_order():
    shuffled = list(ALL_ANSWERS)
    random.Random(51).shuffle(shuffled)
    assert compute(shuffled) == RESULT


def test_ac10_the_same_inputs_give_the_same_result():
    assert compute() == compute()
    assert json.dumps(compute(), sort_keys=True) == json.dumps(RESULT, sort_keys=True)


# ================================================================ AC (11) Pilot
PILOT_ANSWERS = [plan("P1", g, dusk=None if g == "A3" else "17:30") for g in metrics.GROUPS] + \
                [plan("P2", g, dusk=None if g == "A3" else "17:30") for g in metrics.GROUPS] + \
                [refusal("P3", g) for g in metrics.GROUPS]


def test_ac11_a_pilot_has_no_h2_and_criterion_2_does_not_apply():
    result = metrics.compute(PILOT, PILOT_ANSWERS, manifest_for(PILOT, purpose="pilot"), MANIFEST_SHA)
    assert result["h2"] is None
    assert result["header"]["purpose"] == "pilot"
    assert result["run"]["acceptance_criterion_2"] == metrics.CRITERION2_NOT_APPLICABLE
    assert result["tables"]["main"]["question_ids"] == ["P1", "P2", "P3"]


def test_ac11_a_formal_manifest_does_not_bind_the_pilot_file():
    manifest = manifest_for(PILOT, purpose="pilot")
    with pytest.raises(metrics.MetricsInputError):
        metrics.compute(FROZEN, ALL_ANSWERS, manifest, MANIFEST_SHA)


# ================================================================ inputs that do not fit (fail closed)
def _changed_manifest(path, value):
    m = copy.deepcopy(MANIFEST)
    node = m
    *parents, last = path.split(".")
    for part in parents:
        node = node[int(part)] if isinstance(node, list) else node[part]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value
    return m


@pytest.mark.parametrize("path, value", [
    ("bank.sha256", H["4"]), ("answer_key.sha256", H["5"]), ("profile.sha256", H["6"]),
    ("data_bundles.0.sha256", H["c"]), ("route_catalogs.1.sha256", H["d"]),
    ("run_order", list(reversed(ORDER))), ("counts.n_round_trip", 4),
])
def test_a_manifest_that_does_not_name_the_frozen_set_is_refused(path, value):
    manifest = _changed_manifest(path, value)
    with pytest.raises(metrics.MetricsInputError) as error:
        metrics.compute(FROZEN, ALL_ANSWERS, manifest, MANIFEST_SHA)
    assert error.value.violations


def test_a_manifest_that_does_not_conform_is_refused():
    with pytest.raises(metrics.MetricsInputError):
        metrics.compute(FROZEN, ALL_ANSWERS, {**MANIFEST, "notes": "x"}, MANIFEST_SHA)
    with pytest.raises(metrics.MetricsInputError):
        metrics.compute(FROZEN, ALL_ANSWERS, MANIFEST, "E" * 64)
    with pytest.raises(metrics.MetricsInputError):
        metrics.compute(dict(FROZEN._asdict()), ALL_ANSWERS, MANIFEST, MANIFEST_SHA)


def test_bad_answers_are_refused_without_their_values():
    bad = dict(ALL_ANSWERS[0], plan_status="MAYBE-SECRET")
    for answers in ([bad] + ALL_ANSWERS[1:], ALL_ANSWERS + [ALL_ANSWERS[0]], {"a": 1},
                    ALL_ANSWERS[:-1] + [dict(ALL_ANSWERS[-1], question_id="Q13")],
                    ALL_ANSWERS[:-1] + [{**no_answer("Q12", "A3", "truncated"), "explanation": "x"}]):
        with pytest.raises(metrics.MetricsInputError) as error:
            compute(answers)
        assert error.value.violations
        assert not any("MAYBE-SECRET" in v or "EXPL-SENTINEL" in v for v in error.value.violations)


def test_the_header_carries_ap2_9s_identification():
    assert RESULT["header"] == {"manifest_id": "E2FM-20261205-01", "manifest_sha256": MANIFEST_SHA,
                                "e1_manifest_id": "FM-20261201-01", "analysis_plan_id": "E2-AP-v1",
                                "data_origin": "synthetic", "purpose": "formal"}


def test_the_inputs_are_not_changed():
    before = (copy.deepcopy(ALL_ANSWERS), copy.deepcopy(MANIFEST))
    compute()
    assert (ALL_ANSWERS, MANIFEST) == before


# ================================================================ import closure (DD-E2-5) and side effects
PRODUCT_MODULES = ("planner", "validator", "pace", "sources", "routing", "routes", "plan", "ingest", "kb", "app")
LOCAL = {"report", "metrics", "oracle", "bank", "manifest"}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            out.add(node.module)
    return out


def _closure(start: str) -> dict[str, set[str]]:
    seen, todo = {}, [start]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen[name] = _imports(E2_DIR / f"{name}.py")
        todo += [m for m in seen[name] if (E2_DIR / f"{m}.py").is_file()]
    return seen


@pytest.mark.parametrize("start, local", [("metrics", {"metrics", "oracle", "bank", "manifest"}), ("report", LOCAL)])
def test_the_static_import_closure_is_stdlib_contracts_and_the_e2_modules(start, local):
    closure = _closure(start)
    assert set(closure) == local
    for module, imported in closure.items():
        for name in imported:
            top = name.split(".")[0]
            assert top in sys.stdlib_module_names or name == "moto_copilot.contracts" \
                or name.startswith("moto_copilot.contracts.") or name in LOCAL, (module, name)
            assert top != "anthropic"
            parts = name.split(".")
            assert not (parts[0] == "moto_copilot" and len(parts) > 1 and parts[1] in PRODUCT_MODULES)


def test_a_fresh_isolated_import_loads_no_product_module_or_anthropic():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_report', {str(REPORT_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); sys.modules['e2_report'] = m; spec.loader.exec_module(m)\n"
        "local = sorted(n for n, mod in sys.modules.items() if getattr(mod, '__file__', None)\n"
        f"               and str(mod.__file__).startswith({str(E2_DIR)!r}))\n"
        "print('LOCAL', ' '.join(local))\n"
        "print('PKG', ' '.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic'"
        " or n.startswith('anthropic.'))))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    lines = dict(line.split(" ", 1) if " " in line else (line, "") for line in result.stdout.splitlines())
    assert set(lines["LOCAL"].split()) == {"e2_report", "metrics", "oracle", "bank", "manifest"}
    loaded = set(lines["PKG"].split())
    assert "moto_copilot.contracts" in loaded
    assert all(n == "moto_copilot" or n == "moto_copilot.contracts" or n.startswith("moto_copilot.contracts.")
               for n in loaded)


def test_report_refuses_a_foreign_module_named_metrics():
    """With `experiments/e1_lite/` first on the path, `import metrics` finds the E1 module of the
    same name; report.py then refuses to load instead of reading it."""
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"sys.path.insert(0, {str(ROOT / 'experiments' / 'e1_lite')!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_report', {str(REPORT_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec)\n"
        "try:\n"
        "    spec.loader.exec_module(m)\n"
        "except ImportError as error:\n"
        "    print('REFUSED', error)\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    assert result.stdout.startswith("REFUSED the module named metrics is not experiments/e2/metrics.py")


def test_loading_these_modules_leaves_no_e2_module_named_metrics_or_report():
    for name in ("metrics", "report"):
        module = sys.modules.get(name)
        assert module is None or Path(module.__file__).resolve().parent != E2_DIR.resolve()


def test_metrics_has_no_file_network_or_dynamic_import_of_its_own():
    tree = ast.parse(METRICS_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert names & {"open", "write_text", "write_bytes", "read_text", "read_bytes", "unlink", "mkdir", "Path",
                    "__import__", "import_module", "importlib", "exec", "eval", "socket", "urllib", "http",
                    "subprocess", "environ", "getenv", "os", "sys", "random", "time", "now", "today"} == set()


def test_report_writes_only_through_write_text_once():
    tree = ast.parse(REPORT_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert "write_text_once" in names
    # ("replace" is not listed: the module uses str.replace to escape "|" in Markdown cells)
    assert names & {"open", "write_text", "write_bytes", "unlink", "mkdir", "rename", "rmtree", "touch",
                    "__import__", "import_module", "exec", "eval", "socket", "urllib", "subprocess", "environ",
                    "getenv", "random", "now", "today"} == set()


def test_the_module_texts_mark_synthetic_and_pilot_outputs_as_not_e2_results():
    for path in (METRICS_PATH, REPORT_PATH):
        text = " ".join(path.read_text(encoding="utf-8").split())
        assert "no output of this module on synthetic data" in text or "SYNTHETIC — not an E2 result" in text
    assert "no Pilot output, is an E2 result" in " ".join(METRICS_PATH.read_text(encoding="utf-8").split())


def test_the_heuristic_settings_are_not_called_validated_in_the_sources():
    for path in (METRICS_PATH, REPORT_PATH):
        text = " ".join(path.read_text(encoding="utf-8").split())
        for match in re.finditer(r"validated", text):
            before = text[max(0, match.start() - 8):match.start()]
            assert before.endswith("un") or "not" in before, before
        for match in re.finditer("P90", text):
            before = text[max(0, match.start() - 16):match.start()]
            assert before.endswith("never called a ") or before.endswith("不稱為 "), before
