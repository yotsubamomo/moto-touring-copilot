"""Validator: the deterministic rule judgements of the plan (no LLM).

What exists here:

- `rule3`: rule 3's range judgement (SPEC-B1 B1-5, Issue #8). Producing rule 3's RuleResult from a
  forecast is not built (SPEC-VAL W-VAL-R3); the planner injects rule 3's result.
- `results`: `make_rule_result`, the only constructor of a RuleResult (SPEC-VAL RR-1, DD-VAL-4).
- `rules`: rules 1 and 4 (`judge_rule1`, `judge_rule4`; SPEC-VAL R1-1, R1-2, R4-1).
- `status`: plan status, ranking, representative failure, FAIL counts, best status and the
  evaluation record (SPEC-VAL ST-1 to ST-6).

Rules 2 and 5 are SPEC-VAL VAL-2 and VAL-3 and are not built yet.

This package must not import `planner` or any LLM client (DESIGN.md §9.2). Its modules import only
the standard library, `moto_copilot.plan` and this package (SPEC-VAL DD-VAL-2); the rule 3 module
imports the standard library only (SPEC-B1 CL-B1-6 item 1). None of them imports `sources`,
`routing`, `routes`, `pace`, `ingest`, `experiments`, `anthropic` or an HTTP client.

`results`, `rules` and `status` are loaded on first use of one of their names, so that importing
`moto_copilot.validator.rule3` still loads the standard library only (CL-B1-6 item 1).
"""
from .rule3 import FAIL, PASS, UNKNOWN, Rule3Outcome, judge_rule3

# Public name -> the module of this package that defines it (loaded on first use).
_LAZY = {
    "RuleResultInvalid": "results",
    "make_rule_result": "results",
    "Rule1Outcome": "rules",
    "judge_rule1": "rules",
    "judge_rule4": "rules",
    "FEASIBLE": "status",
    "CONDITIONAL": "status",
    "INFEASIBLE": "status",
    "NO_CANDIDATES": "status",
    "plan_status": "status",
    "rank_key": "status",
    "recommend": "status",
    "representative_failure": "status",
    "fail_counts": "status",
    "best_status": "status",
    "evaluation_record": "status",
}

__all__ = ["FAIL", "PASS", "UNKNOWN", "Rule3Outcome", "judge_rule3", *_LAZY]


def __getattr__(name: str):
    module_name = _LAZY.get(name)
    if module_name is None:
        raise AttributeError("moto_copilot.validator has no attribute of that name")
    from . import results, rules, status

    value = getattr({"results": results, "rules": rules, "status": status}[module_name], name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
