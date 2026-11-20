"""Plan status, ranking and evaluation records (SPEC-VAL v1 ST-1 to ST-6; SPEC-001 4.4, 4.9,
4.10, 7.2, 7.3, 7.5; DESIGN.md §8 `RANK`).

- ST-1 `plan_status`: exactly one RuleResult for each of rules 1 to 4; all PASS is FEASIBLE, no
  FAIL and at least one UNKNOWN is CONDITIONAL, any FAIL is INFEASIBLE (FAIL wins over UNKNOWN).
- ST-2 `rank_key`, `recommend`: FEASIBLE ranks above CONDITIONAL, then the later departure; an
  INFEASIBLE candidate is never ranked or recommended. The choice does not depend on the order of
  the candidates; two candidates with the same key are an error.
- ST-3 `representative_failure`: when every candidate is INFEASIBLE, the one with the fewest FAIL
  rules, then the latest departure. It is not a valid recommendation.
- ST-4 `fail_counts`, ST-5 `best_status`, ST-6 `evaluation_record`.

A candidate is a dict of SPEC-001 4.5. Every function that reads a candidate's `plan_status` also
checks that it is the status its `rule_results` give (ST-1, the same rule as V-11), so a mislabelled
candidate is an error instead of being ranked or skipped. `departure_time` is an SC-1 string
(`+08:00`); it is parsed
and compared exactly: the whole seconds through `datetime` and the fraction digits as written, so
fractions longer than the six digits a `datetime` keeps are not cut off (R1-29-01).

Malformed input raises TypeError or ValueError with fixed text that contains no value (DD-VAL-3);
nothing is guessed or filled in. Inputs are not changed; a returned candidate is a deep copy. Pure
functions; the standard library, `moto_copilot.plan` and this package only (DD-VAL-2).
"""
from __future__ import annotations

import copy
import re
from collections.abc import Mapping, Sequence
from datetime import datetime

from ..plan import CANDIDATE_STEP_MIN, DATETIME_PATTERN, validate_rule_result

FEASIBLE = "FEASIBLE"
CONDITIONAL = "CONDITIONAL"
INFEASIBLE = "INFEASIBLE"
NO_CANDIDATES = "NO_CANDIDATES"
PLAN_STATUSES = (FEASIBLE, CONDITIONAL, INFEASIBLE)
STATUS_RULES = (1, 2, 3, 4)

# ST-2: the rank of a status that takes part in the ranking. INFEASIBLE does not.
RANK_LEVELS = {FEASIBLE: 2, CONDITIONAL: 1}
# ST-5: FEASIBLE > CONDITIONAL > INFEASIBLE.
_STATUS_ORDER = {FEASIBLE: 2, CONDITIONAL: 1, INFEASIBLE: 0}


# ================================================================== ST-1


def _rule_results_by_rule(rule_results) -> dict[int, dict]:
    """The four RuleResults by rule, each checked with `plan.validate_rule_result`. A result that
    does not pass, a rule 5 result, a missing rule or a repeated rule is an error."""
    if isinstance(rule_results, (str, bytes)) or not isinstance(rule_results, Sequence):
        raise TypeError("rule_results must be a list or tuple of RuleResult dicts")
    by_rule: dict[int, dict] = {}
    for rr in rule_results:
        if not isinstance(rr, Mapping):
            raise TypeError("rule_results must hold RuleResult dicts")
        if validate_rule_result(rr):
            raise ValueError("rule_results holds a RuleResult that does not pass "
                             "plan.validate_rule_result")
        rule_id = rr["rule_id"]
        if rule_id not in STATUS_RULES:
            raise ValueError("rule_results must hold rules 1 to 4 only")
        if rule_id in by_rule:
            raise ValueError("rule_results holds a rule more than once")
        by_rule[rule_id] = rr
    if len(by_rule) != len(STATUS_RULES):
        raise ValueError("rule_results must hold one result for each of rules 1 to 4")
    return by_rule


def plan_status(rule_results) -> str:
    """ST-1 (SPEC-001 7.2): FEASIBLE, CONDITIONAL or INFEASIBLE from the RuleResults of rules 1 to
    4, exactly one each."""
    results = [rr["result"] for rr in _rule_results_by_rule(rule_results).values()]
    if "FAIL" in results:
        return INFEASIBLE
    if "UNKNOWN" in results:
        return CONDITIONAL
    return FEASIBLE


# ================================================================== candidates


def _candidates(candidates) -> list[Mapping]:
    if isinstance(candidates, (str, bytes)) or not isinstance(candidates, Sequence):
        raise TypeError("candidates must be a list or tuple of candidate dicts")
    out = []
    for cand in candidates:
        if not isinstance(cand, Mapping):
            raise TypeError("candidates must hold candidate dicts")
        out.append(cand)
    return out


def _status_field(cand: Mapping) -> str:
    status = cand.get("plan_status")
    if not isinstance(status, str) or status not in PLAN_STATUSES:
        raise ValueError("a candidate's plan_status must be FEASIBLE, CONDITIONAL or INFEASIBLE")
    return status


def _departure(cand: Mapping) -> tuple[datetime, str]:
    """An exact, comparable key for the candidate's SC-1 `departure_time`: the time with the
    fraction dropped, as an aware datetime, and the fraction digits without trailing zeros. Two
    fraction digit strings compare in string order as the fractions they write, so no digit is
    lost (a `datetime` keeps six)."""
    value = cand.get("departure_time")
    if not isinstance(value, str) or re.match(DATETIME_PATTERN, value) is None:
        raise ValueError("a candidate's departure_time must be an SC-1 datetime string")
    try:
        whole = datetime.fromisoformat(value[:19] + "+08:00")
    except ValueError:
        whole = None  # raised below, outside the handler, so no exception chain is kept
    if whole is None:
        raise ValueError("a candidate's departure_time is not a real date and time")
    fraction = value[20:-6] if value[19] == "." else ""
    return whole, fraction.rstrip("0")


def _checked_status(cand: Mapping) -> str:
    """The candidate's `plan_status`, which must be the status its `rule_results` give (ST-1)."""
    status = _status_field(cand)
    if plan_status(cand.get("rule_results")) != status:
        raise ValueError("a candidate's plan_status is not the status its rule_results give")
    return status


# ================================================================== ST-2


def rank_key(candidate: Mapping) -> tuple[int, tuple[datetime, str]]:
    """ST-2: (status level, departure time); FEASIBLE = 2, CONDITIONAL = 1. The departure time is
    the exact key of `departure_time` (whole seconds as an aware datetime, then the fraction
    digits). An INFEASIBLE candidate has no rank: asking for one is an error. As in every function
    here, the candidate's `plan_status` must be the status its `rule_results` give (ST-1)."""
    if not isinstance(candidate, Mapping):
        raise TypeError("candidate must be a candidate dict")
    status = _checked_status(candidate)
    if status not in RANK_LEVELS:
        raise ValueError("an INFEASIBLE candidate is not ranked")
    return RANK_LEVELS[status], _departure(candidate)


def recommend(candidates) -> dict | None:
    """ST-2 (SPEC-001 7.3): the candidate with the highest `rank_key` among those that are not
    INFEASIBLE, as a deep copy; None when there is none. Two of them with the same key are an
    error. The result does not depend on the order of `candidates`."""
    ranked = []
    for cand in _candidates(candidates):
        if _checked_status(cand) == INFEASIBLE:
            continue
        ranked.append((rank_key(cand), cand))
    if not ranked:
        return None
    keys = [key for key, _ in ranked]
    if len(set(keys)) != len(keys):
        raise ValueError("two candidates have the same rank_key")
    return copy.deepcopy(max(ranked, key=lambda pair: pair[0])[1])


# ================================================================== ST-3


def _fail_count(cand: Mapping) -> int:
    return sum(rr["result"] == "FAIL" for rr in _rule_results_by_rule(cand.get("rule_results")).values())


def representative_failure(candidates) -> dict | None:
    """ST-3 (SPEC-001 7.5): when every candidate is INFEASIBLE, the one with the fewest FAIL rules,
    then the latest `departure_time`, as a deep copy; None when there are no candidates. A
    candidate that is not INFEASIBLE is an error, and so are two candidates with the same FAIL
    count and departure time (the choice would depend on their order). The result does not depend
    on the order of `candidates`. It is not a valid recommendation."""
    keyed = []
    for cand in _candidates(candidates):
        if _checked_status(cand) != INFEASIBLE:
            raise ValueError("representative_failure takes INFEASIBLE candidates only")
        keyed.append(((-_fail_count(cand), _departure(cand)), cand))
    if not keyed:
        return None
    keys = [key for key, _ in keyed]
    if len(set(keys)) != len(keys):
        raise ValueError("two candidates have the same FAIL count and departure_time")
    return copy.deepcopy(max(keyed, key=lambda pair: pair[0])[1])


# ================================================================== ST-4, ST-5, ST-6


def fail_counts(candidates) -> dict[str, int]:
    """ST-4 (SPEC-001 4.10): {"rule_1": n1, ..., "rule_4": n4}, the number of candidates whose rule
    k is FAIL. No candidates give four zeros."""
    counts = {f"rule_{k}": 0 for k in STATUS_RULES}
    for cand in _candidates(candidates):
        for rule_id, rr in _rule_results_by_rule(cand.get("rule_results")).items():
            if rr["result"] == "FAIL":
                counts[f"rule_{rule_id}"] += 1
    return counts


def best_status(candidates) -> str:
    """ST-5 (SPEC-001 4.9): NO_CANDIDATES when there is none; otherwise the highest `plan_status`
    of the candidates (FEASIBLE > CONDITIONAL > INFEASIBLE)."""
    statuses = [_checked_status(cand) for cand in _candidates(candidates)]
    if not statuses:
        return NO_CANDIDATES
    return max(statuses, key=_STATUS_ORDER.__getitem__)


def _count(value, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an int")
    if value < 0:
        raise ValueError(f"{name} must not be negative")
    return value


def evaluation_record(total: int, evaluated: int, failure: str | None) -> dict:
    """ST-6 (SPEC-001 4.4): a new Evaluation dict. With `failure` None the evaluation is complete:
    `evaluated` must equal `total` and `completed` is true. With a failure text (a non-empty str)
    `completed` is false. `evaluated` is never above `total`; `step_min` is 15."""
    total = _count(total, "total")
    evaluated = _count(evaluated, "evaluated")
    if evaluated > total:
        raise ValueError("evaluated must not be above total")
    if failure is None:
        if evaluated != total:
            raise ValueError("a complete evaluation needs evaluated equal to total")
        completed = True
    else:
        if not isinstance(failure, str):
            raise TypeError("failure must be None or a str")
        if not failure:
            raise ValueError("failure must not be empty")
        completed = False
    return {
        "candidates_total": total,
        "candidates_evaluated": evaluated,
        "completed": completed,
        "failure": failure,
        "step_min": CANDIDATE_STEP_MIN,
    }
