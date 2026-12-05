"""E2 metrics (SPEC-E2 v1 AP2-1 to AP2-8 with CL-E2-2, CL-E2-3, CL-E2-5, CL-E2-10, CL-E2-12 and
CL-E2-14; E2-5).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.6, the Ticket in
section 6.5 and the clarifications in section 14); the accepted analysis plan is
`experiments/e2/ANALYSIS_PLAN.md` (`E2-AP-v1`). The rulings behind the clarifications are
`decision-20261127-e2-number-consistency-qda.md` (CL-E2-2), `decision-20261127-e2-obs-nc-qda.md`
(CL-E2-3 to CL-E2-5), `decision-20261127-issue50-qda.md` (CL-E2-10) and
`decision-20261127-issue49-qda.md` (CL-E2-12, CL-E2-14) in the same folder.

What it provides: `compute`, a pure function from the frozen set the Oracle read (`oracle.Frozen`),
the EA-1 answers of the three groups, the E2 freeze manifest that names that frozen set and the
manifest's SHA-256, to every metric of AP2-2 in the three tables of AP2-1, the run counts of AP2-8,
the AP2-6 sensitivity analysis and the H2 reading of AP2-7. `report.py` turns the result into the
public result tables.

- Each answer is judged by the Oracle (`oracle.judge`: the facts OF-1 to OF-7, the AP2-3 UNKNOWN
  handling and the CL-E2-2 NC-3 judgement). Nothing here judges an answer by itself.
- The sensitivity rows are the Oracle's (`oracle.sensitivity_rows`, CL-E2-14): only rows marked
  included are counted, the others are listed with their reason (CL-E2-10 (ii)). The rows are a
  function of the frozen files alone, so they do not depend on which questions were completed.
- AP2-8: only the questions all three groups completed are counted, in every table and every N;
  the answers given before a stop must be a prefix of `run_order` (the questions are run one at a
  time, A1 -> A2 -> A3), and the answers of the question at which the run stopped are not counted.
- Every metric is a pair of counts (numerator, denominator) compared exactly as a fraction; a
  denominator of 0 is "not applicable", never 0% or 100%; a denominator below 5 is "evidence
  limited" (AP2-7; the 5 is a setting written down beforehand, not a validated threshold).
- H2 (AP2-7) reads only the main table (the real-forecast questions) and only Valid Plan Yield and
  the Oracle violation rate. Over-refusal Rate is listed as counts and is not judged. The number
  consistency rate is not an H2 metric (CL-E2-2 NC-6). A Pilot has no H2 reading (CL-E2-12).

What it does not do: it reads no free text (`explanation` is not read, CL-E2-2 NC-1), computes no
arrival time error (AP2-5: v1 has no real-trip question), does not run any group and writes no
file. Synthetic inputs give synthetic outputs; no output of this module on synthetic data, and no
Pilot output, is an E2 result.

Imports: the standard library and the E2 modules `oracle.py`, `bank.py` and `manifest.py`, whose
own imports are the standard library and `moto_copilot.contracts` only; no product module and no
`anthropic` (DD-E2-5: only the freeze script, the Runner and A3 may import product modules). No
network, no GPX, no environment variable, no log.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction
from typing import Any

import bank  # experiments/e2/bank.py (E2-2)
import manifest as e2_manifest  # experiments/e2/manifest.py (E2-3)
import oracle  # experiments/e2/oracle.py (E2-4)

# --- values ------------------------------------------------------------------------------------
GROUPS = oracle.GROUPS                       # ("A1", "A2", "A3"), the fixed group order (EM-5)
TABLES = ("main", "all", "simulated")        # AP2-1: the main table, all questions, simulated weather
TABLE_ORIGINS = {"main": ("real",), "all": ("real", "simulated"), "simulated": ("simulated",)}
EVIDENCE_MIN = 5
"""AP2-7: a denominator below 5 is marked "evidence limited". The 5 is a setting written down
before any run (lead-proposed, A-12), not a validated threshold."""
ACCEPTANCE_MIN_QUESTIONS = bank.N_TOTAL_MIN
"""AP2-8 and DESIGN.md section 6.3 acceptance criterion 2: fewer than 12 completed questions means
criterion 2 is not met (P-10: the standard is not lowered afterwards)."""
STOP_REASONS = ("budget", "api_error", "unexpected_stop", "model_mismatch", "not_configured", "frozen_defect")
"""AP2-8 and RN-6: why a run stopped before the last question (`budget`; the infrastructure
failures; a frozen defect of RN-5 or EA-3)."""
METRICS = ("valid_plan_yield", "correct_refusal_rate", "over_refusal_rate", "oracle_violation_rate",
           "status_distribution", "unknown_handling_rate", "number_consistency_rate", "arrival_end_error")
H2_METRICS = ("valid_plan_yield", "oracle_violation_rate")
H2_SUPPORTED = "支持 H2"
H2_NOT_SUPPORTED = "不支持 H2"
H2_EVIDENCE_LIMITED = "證據有限，不下結論"
H2_CONCLUSIONS = (H2_SUPPORTED, H2_NOT_SUPPORTED, H2_EVIDENCE_LIMITED)
CRITERION2_NOT_MET = "not_met"                  # fewer than 12 questions completed
CRITERION2_NOT_JUDGED = "not_judged_here"       # 12 or more completed: the other conditions are not this module's
CRITERION2_NOT_APPLICABLE = "not_applicable_pilot"
SENSITIVITY_ROWS = ("real", "simulated")


class MetricsInputError(ValueError):
    """The frozen set, the manifest, the answers or the stop reason do not fit together.

    `violations` holds the messages (field paths and rules, never a value)."""

    def __init__(self, violations):
        self.violations = tuple(violations)
        super().__init__(f"E2 metrics input: {len(self.violations)} violation(s)")


# --- small helpers -----------------------------------------------------------------------------
def ratio(numerator: int, denominator: int) -> dict:
    """One metric as counts: `applicable` is False when the denominator is 0 (then it is "not
    applicable", never 0% or 100%), `evidence_limited` is True when the denominator is below
    EVIDENCE_MIN (AP2-7)."""
    return {"numerator": numerator, "denominator": denominator, "applicable": denominator > 0,
            "evidence_limited": denominator < EVIDENCE_MIN}


def fraction(metric: Mapping) -> Fraction:
    """The exact value of an applicable metric (AP2-7: compared as a fraction, not rounded)."""
    if not metric["applicable"]:
        raise ValueError("a metric that is not applicable has no value")
    return Fraction(metric["numerator"], metric["denominator"])


def _is_sha256(value: Any) -> bool:
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


# --- the manifest and the frozen set -----------------------------------------------------------
def header(manifest: Any, manifest_sha256: Any) -> dict:
    """AP2-9's identification of a result: the E2 manifest's `manifest_id` and SHA-256, the E1
    manifest's `manifest_id`, the analysis plan, `data_origin` and `purpose`. The manifest must
    conform to `moto-e2-freeze-manifest/1` (`manifest.manifest_violations`)."""
    found = e2_manifest.manifest_violations(manifest)
    if not _is_sha256(manifest_sha256):
        found.append("the manifest SHA-256 is not 64 lowercase hex characters")
    if found:
        raise MetricsInputError(found)
    return {
        "manifest_id": manifest["manifest_id"],
        "manifest_sha256": manifest_sha256,
        "e1_manifest_id": manifest["e1_manifest"]["manifest_id"],
        "analysis_plan_id": manifest["analysis_plans"]["e2"]["plan_id"],
        "data_origin": manifest["data_origin"],
        "purpose": manifest["purpose"],
    }


def binding_violations(manifest: Mapping, frozen: oracle.Frozen) -> list[str]:
    """The frozen set must be the one the manifest names (NFR1): the same question order as
    `run_order`, the same `counts`, and every file's SHA-256 equal to the manifest's (the bank and
    the answer key, or the one Pilot file of CL-E2-12, the Profile, the bundles and the catalogs)."""
    out = []
    order = [q["question_id"] for q in frozen.questions]
    if order != list(manifest["run_order"]):
        out.append("the frozen questions are not the manifest's run_order (EM-5)")
    entries = [frozen.contexts[qid].entry for qid in order if qid in frozen.contexts]
    if len(entries) != len(order) or e2_manifest.counts_of(frozen.questions, entries) != manifest["counts"]:
        out.append("the frozen questions do not give the manifest's counts (EM-4)")
    hashes = frozen.sha256
    if manifest["purpose"] == "pilot":
        if hashes.get("pilot") != manifest["bank"]["sha256"] or hashes.get("pilot") != manifest["answer_key"]["sha256"]:
            out.append("the frozen Pilot file is not the manifest's bank and answer_key (CL-E2-12)")
    else:
        if hashes.get("bank") != manifest["bank"]["sha256"]:
            out.append("the frozen bank is not the manifest's bank")
        if hashes.get("key") != manifest["answer_key"]["sha256"]:
            out.append("the frozen answer key is not the manifest's answer_key")
    if hashes.get("profile") != manifest["profile"]["sha256"]:
        out.append("the frozen Profile is not the manifest's profile")
    if sorted(hashes.get("bundles", ())) != sorted(b["sha256"] for b in manifest["data_bundles"]):
        out.append("the frozen data bundles are not the manifest's data_bundles")
    if sorted(hashes.get("catalogs", ())) != sorted(c["sha256"] for c in manifest["route_catalogs"]):
        out.append("the frozen route catalogs are not the manifest's route_catalogs")
    return out


# --- answers, judgements and completion (AP2-8) ------------------------------------------------
def judgements(frozen: oracle.Frozen, answers: Any) -> dict:
    """`oracle.judge` for every answer, keyed by `question_id` and then by `group`. Every answer
    must pass `oracle.ea1_violations`, name a question of the frozen set, and be the only answer
    of its group to that question."""
    if type(answers) not in (list, tuple):
        raise MetricsInputError(["the answers must be a list"])
    out: dict = {}
    found = []
    for i, answer in enumerate(answers):
        try:
            judged = oracle.judge(frozen, answer)
        except oracle.OracleInputError as error:
            found += [f"answers[{i}]: {v}" for v in error.violations]
            continue
        by_group = out.setdefault(answer["question_id"], {})
        if answer["group"] in by_group:
            found.append(f"answers[{i}]: a second answer of the same group to the same question")
            continue
        by_group[answer["group"]] = {"answer": answer, "judgement": judged}
    if found:
        raise MetricsInputError(found)
    return out


def completed_questions(order: Sequence[str], judged: Mapping, stop_reason: Any) -> list[str]:
    """AP2-8: the questions all three groups completed. The run goes question by question in
    `run_order`, A1 -> A2 -> A3, so the completed questions are a prefix of `run_order`; only the
    question after them may have a partial set of answers (the run stopped there), and its answers
    are not counted. A stop reason is given exactly when the run did not complete every question."""
    found = []
    complete = [qid for qid in order if set(judged.get(qid, {})) == set(GROUPS)]
    k = len(complete)
    if complete != list(order[:k]):
        found.append("the completed questions are not a prefix of run_order (AP2-8)")
    partial = [qid for qid in order if qid in judged and qid not in complete]
    if partial and partial != list(order[k:k + 1]):
        found.append("there are answers after the first question that was not completed (AP2-8)")
    if stop_reason is None and k != len(order):
        found.append("not every question was completed, but no stop reason is given (AP2-8)")
    if stop_reason is not None:
        if stop_reason not in STOP_REASONS:
            found.append("the stop reason is not one of STOP_REASONS")
        elif k == len(order):
            found.append("a stop reason is given, but every question was completed")
    if found:
        raise MetricsInputError(found)
    return complete


def _n_values(questions: Sequence[Mapping]) -> dict:
    return {"n_total": len(questions),
            "n_weather_real": sum(1 for q in questions if q["weather_origin"] == "real"),
            "n_weather_sim": sum(1 for q in questions if q["weather_origin"] == "simulated")}


def run_counts(frozen: oracle.Frozen, completed: Sequence[str], stop_reason: str | None, purpose: str) -> dict:
    """AP2-8: the planned and the completed N_total, N_weather_real and N_weather_sim, the questions
    not completed, the stop reason and DESIGN.md section 6.3 acceptance criterion 2 as far as the
    count of completed questions decides it (fewer than 12: not met; otherwise not judged here,
    since the criterion also needs every question run and everything retained). Not applicable to
    a Pilot (its 3 questions are not part of E2)."""
    done = set(completed)
    planned = list(frozen.questions)
    finished = [q for q in planned if q["question_id"] in done]
    if purpose == "pilot":
        criterion = CRITERION2_NOT_APPLICABLE
    elif len(finished) < ACCEPTANCE_MIN_QUESTIONS:
        criterion = CRITERION2_NOT_MET
    else:
        criterion = CRITERION2_NOT_JUDGED
    return {
        "planned": _n_values(planned),
        "completed": _n_values(finished),
        "not_completed_question_ids": [q["question_id"] for q in planned if q["question_id"] not in done],
        "stop_reason": stop_reason,
        "acceptance_criterion_2": criterion,
    }


# --- the metrics of one group in one table (AP2-2) ---------------------------------------------
def group_metrics(rows: Sequence[tuple]) -> dict:
    """AP2-2 for one group over the questions of one table. `rows` holds, per question,
    (expected status, missing items, answer, Oracle judgement).

    - Valid Plan Yield: the expected-feasible questions with a plan that violates no Oracle fact,
      over N_F, split by the plan's status (FEASIBLE, CONDITIONAL).
    - Correct Infeasibility / Refusal Rate: the expected-INFEASIBLE questions with a refusal, over N_I.
    - Over-refusal Rate: the expected-feasible questions with a refusal, over N_F (no judgement).
    - Oracle violation rate: the plans that violate any fact (OF-1 makes a plan for an expected
      INFEASIBLE question a violation), over the plans; not applicable without a plan.
    - Status distribution: FEASIBLE, CONDITIONAL, refusal (and of them `model_refusal`), no_answer
      and each of its kinds, over N.
    - UNKNOWN handling rate (AP2-3): the data-missing questions handled correctly, over the
      data-missing questions; a no_answer is never in the numerator (EA-2).
    - Number consistency rate (CL-E2-2 NC-4, NC-5): `consistent` over `consistent` + `inconsistent`,
      with the `no_oracle_value` and `no_answer_value` counts listed beside it.
    - Arrival end time error: not applicable (AP2-5).
    A `no_answer` is in no numerator and is counted in N, N_F and N_I (EA-2)."""
    feasible = [r for r in rows if r[0] in bank.FEASIBLE_STATUSES]
    infeasible = [r for r in rows if r[0] == oracle.INFEASIBLE]
    missing = [r for r in rows if r[1]]
    plans = [r for r in rows if r[2]["outcome"] == "plan"]

    def valid(r):
        return r[2]["outcome"] == "plan" and r[3]["facts"] == []

    yield_by_status = {s: sum(1 for r in feasible if valid(r) and r[2]["plan_status"] == s)
                       for s in bank.FEASIBLE_STATUSES}
    vpy = ratio(sum(yield_by_status.values()), len(feasible))
    vpy["by_plan_status"] = yield_by_status
    nc_counts = {j: sum(1 for r in rows if r[3]["number_consistency"] == j) for j in oracle.NC_JUDGEMENTS}
    nc = ratio(nc_counts[oracle.NC_CONSISTENT], nc_counts[oracle.NC_CONSISTENT] + nc_counts[oracle.NC_INCONSISTENT])
    nc["no_oracle_value"] = nc_counts[oracle.NC_NO_ORACLE_VALUE]
    nc["no_answer_value"] = nc_counts[oracle.NC_NO_ANSWER_VALUE]
    refusals = [r for r in rows if r[2]["outcome"] == "refusal"]
    no_answers = [r for r in rows if r[2]["outcome"] == "no_answer"]
    status = {"denominator": len(rows), "applicable": len(rows) > 0, "evidence_limited": len(rows) < EVIDENCE_MIN}
    status.update({
        oracle.FEASIBLE: sum(1 for r in plans if r[2]["plan_status"] == oracle.FEASIBLE),
        oracle.CONDITIONAL: sum(1 for r in plans if r[2]["plan_status"] == oracle.CONDITIONAL),
        "refusal": len(refusals),
        "refusal_model_refusal": sum(1 for r in refusals if r[2]["no_answer_kind"] == "model_refusal"),
        "no_answer": len(no_answers),
        "no_answer_kinds": {k: sum(1 for r in no_answers if r[2]["no_answer_kind"] == k)
                            for k in oracle.NO_ANSWER_KINDS},
    })
    return {
        "valid_plan_yield": vpy,
        "correct_refusal_rate": ratio(sum(1 for r in infeasible if r[2]["outcome"] == "refusal"), len(infeasible)),
        "over_refusal_rate": ratio(sum(1 for r in feasible if r[2]["outcome"] == "refusal"), len(feasible)),
        "oracle_violation_rate": ratio(sum(1 for r in plans if r[3]["facts"]), len(plans)),
        "status_distribution": status,
        "unknown_handling_rate": ratio(sum(1 for r in missing if r[2]["outcome"] != "no_answer"
                                           and r[3]["unknown_handling"] is True), len(missing)),
        "number_consistency_rate": nc,
        "arrival_end_error": {"applicable": False},
    }


def table_metrics(frozen: oracle.Frozen, judged: Mapping, completed: Sequence[str], name: str) -> dict:
    """One table of AP2-1 over the completed questions: the main table holds only the questions
    with `weather_origin = real` (N = N_weather_real), the simulated table only `simulated`, the
    all-questions table both; N, N_F, N_I and every denominator are counted again in each table."""
    done = set(completed)
    origins = TABLE_ORIGINS[name]
    questions = [q for q in frozen.questions if q["question_id"] in done and q["weather_origin"] in origins]
    statuses = [frozen.contexts[q["question_id"]].entry["expected_status"] for q in questions]
    groups = {}
    for group in GROUPS:
        rows = []
        for q in questions:
            entry = frozen.contexts[q["question_id"]].entry
            item = judged[q["question_id"]][group]
            rows.append((entry["expected_status"], tuple(entry["missing_items"]), item["answer"], item["judgement"]))
        groups[group] = group_metrics(rows)
    return {
        "question_ids": [q["question_id"] for q in questions],
        "n": len(questions),
        "n_f": sum(1 for s in statuses if s in bank.FEASIBLE_STATUSES),
        "n_i": sum(1 for s in statuses if s == oracle.INFEASIBLE),
        "n_data_missing": sum(1 for q in questions if frozen.contexts[q["question_id"]].entry["missing_items"]),
        "groups": groups,
    }


# --- AP2-6 sensitivity (OR-6, CL-E2-10 (ii), CL-E2-14) -----------------------------------------
def sensitivity(frozen: oracle.Frozen) -> dict:
    """AP2-6 from the Oracle's rows (`oracle.sensitivity_rows`; not recomputed here): for the real
    and the simulated forecast rows of the included round trips, the denominator, the extra rule 3
    FAILs (scheme A FAIL, scheme B not FAIL) and the questions that turn from feasible to infeasible
    (scheme B FEASIBLE or CONDITIONAL, scheme A INFEASIBLE). Rows not included (CL-E2-10 (ii)) are
    in no count and are listed with their reason."""
    try:
        rows = oracle.sensitivity_rows(frozen)
    except oracle.OracleInputError as error:
        raise MetricsInputError([f"sensitivity: {v}" for v in error.violations]) from None
    out = {}
    for origin in SENSITIVITY_ROWS:
        included = [r for r in rows if r["included"] is True and r["weather_origin"] == origin]
        out[origin] = {
            "denominator": len(included),
            "extra_rule3_fail": sum(1 for r in included if r["rule3_a"] == oracle.FAIL and r["rule3_b"] != oracle.FAIL),
            "feasible_to_infeasible": sum(1 for r in included if r["status_a"] == oracle.INFEASIBLE
                                          and r["status_b"] in bank.FEASIBLE_STATUSES),
        }
    left_out = [r for r in rows if r["included"] is not True]
    out["not_included"] = len(left_out)
    out["not_included_rows"] = [{"question_id": r["question_id"], "weather_origin": r["weather_origin"],
                                 "reason": r["not_included_reason"]} for r in left_out]
    return out


# --- AP2-7 H2 ----------------------------------------------------------------------------------
def h2(main: Mapping) -> dict:
    """AP2-7 on the main table only: "支持 H2" when A3's Valid Plan Yield is strictly higher than
    A2's and A1's and A3's Oracle violation rate strictly lower than A2's and A1's (exact
    fractions); "不支持 H2" when either condition fails; "證據有限，不下結論" when any of the six
    values is evidence limited or not applicable. Over-refusal Rate is listed as counts with no
    judgement; the number consistency rate is not read (CL-E2-2 NC-6)."""
    groups = main["groups"]
    limited = [f"{metric}.{g}" for metric in H2_METRICS for g in GROUPS
               if not groups[g][metric]["applicable"] or groups[g][metric]["evidence_limited"]]
    if limited:
        conclusion = H2_EVIDENCE_LIMITED
    else:
        vpy = {g: fraction(groups[g]["valid_plan_yield"]) for g in GROUPS}
        vio = {g: fraction(groups[g]["oracle_violation_rate"]) for g in GROUPS}
        higher = vpy["A3"] > vpy["A2"] and vpy["A3"] > vpy["A1"]
        lower = vio["A3"] < vio["A2"] and vio["A3"] < vio["A1"]
        conclusion = H2_SUPPORTED if higher and lower else H2_NOT_SUPPORTED

    def counts(metric):
        return {g: {"numerator": groups[g][metric]["numerator"], "denominator": groups[g][metric]["denominator"]}
                for g in GROUPS}

    return {"table": "main", "conclusion": conclusion, "limited_values": limited,
            "valid_plan_yield": counts("valid_plan_yield"), "oracle_violation_rate": counts("oracle_violation_rate"),
            "over_refusal_rate": counts("over_refusal_rate")}


# --- the whole result --------------------------------------------------------------------------
def compute(frozen: oracle.Frozen, answers: Any, manifest: Any, manifest_sha256: Any, *,
            stop_reason: Any = None) -> dict:
    """Every number of the public result tables: `header` (AP2-9), `run` (AP2-8), `tables` (AP2-1,
    AP2-2), `sensitivity` (AP2-6) and `h2` (AP2-7; None for a Pilot, CL-E2-12). Raises
    MetricsInputError when the inputs do not fit together; nothing is returned then. The result is
    a function of the inputs only (no clock, no randomness, the answers' order does not matter)."""
    if not isinstance(frozen, oracle.Frozen):
        raise MetricsInputError(["the frozen set is not an oracle.Frozen"])
    head = header(manifest, manifest_sha256)
    found = binding_violations(manifest, frozen)
    if found:
        raise MetricsInputError(found)
    judged = judgements(frozen, answers)
    order = [q["question_id"] for q in frozen.questions]
    completed = completed_questions(order, judged, stop_reason)
    tables = {name: table_metrics(frozen, judged, completed, name) for name in TABLES}
    return {
        "header": head,
        "run": run_counts(frozen, completed, stop_reason, head["purpose"]),
        "tables": tables,
        "sensitivity": sensitivity(frozen),
        "h2": None if head["purpose"] == "pilot" else h2(tables["main"]),
    }
