"""Validator: the deterministic rule judgements of the plan (no LLM).

What exists here:

- `rule3`: rule 3's range judgement (SPEC-B1 B1-5, Issue #8). Producing rule 3's RuleResult from a
  forecast is not built (SPEC-VAL W-VAL-R3); the planner injects rule 3's result.
- `results`: `make_rule_result`, the only constructor of a RuleResult (SPEC-VAL RR-1, DD-VAL-4).
- `rules`: rules 1 and 4 (`judge_rule1`, `judge_rule4`; SPEC-VAL R1-1, R1-2, R4-1).
- `rule2`: rule 2 from the fuel tool's result (`judge_rule2`; SPEC-VAL R2-1). The fuel computation
  itself is `sources.compute_fuel_plan` (FU-1 to FU-8); this package does not import `sources`, it
  reads the computation it is given.
- `rule5`: rule 5, the traceability check of the displayed text (`check_traceability`,
  `Rule5Check`, `rule5_result`, `rule5_attempt`, `is_mask_eligible`, `is_road_name_usable`;
  SPEC-VAL R5-1 to R5-6). It is pattern matching: it stops only the value and road writings in
  the forms R5-3 and R5-4 list.
- `status`: plan status, ranking, representative failure, FAIL counts, best status and the
  evaluation record (SPEC-VAL ST-1 to ST-6).

This package must not import `planner` or any LLM client (DESIGN.md §9.2). Its modules import only
the standard library, `moto_copilot.plan` and this package (SPEC-VAL DD-VAL-2); the rule 3 module
imports the standard library only (SPEC-B1 CL-B1-6 item 1). None of them imports `sources`,
`routing`, `routes`, `pace`, `ingest`, `experiments`, `anthropic` or an HTTP client.

`results`, `rules`, `rule2`, `rule5` and `status` are loaded on first use of one of their names,
so that importing `moto_copilot.validator.rule3` still loads the standard library only (CL-B1-6
item 1).
"""
from .rule3 import FAIL, PASS, UNKNOWN, Rule3Outcome, judge_rule3

# Public name -> the module of this package that defines it (loaded on first use).
_LAZY = {
    "RuleResultInvalid": "results",
    "make_rule_result": "results",
    "Rule1Outcome": "rules",
    "judge_rule1": "rules",
    "judge_rule4": "rules",
    "judge_rule2": "rule2",
    "Rule5Check": "rule5",
    "check_traceability": "rule5",
    "rule5_result": "rule5",
    "rule5_attempt": "rule5",
    "is_mask_eligible": "rule5",
    "is_road_name_usable": "rule5",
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
    from . import results, rule2, rule5, rules, status

    modules = {"results": results, "rules": rules, "rule2": rule2, "rule5": rule5,
               "status": status}
    value = getattr(modules[module_name], name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
