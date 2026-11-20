"""RuleResult construction (SPEC-VAL v1 RR-1, DD-VAL-3, DD-VAL-4; SPEC-001 4.6, 5.2, 5.3).

`make_rule_result` is the only way the validator builds a RuleResult. The result (PASS, FAIL or
UNKNOWN) is never chosen by the caller: it is the row of TB-2 for the reason code. An UNKNOWN result
needs a reason class that the row allows, and its manual-check guidance is the fixed TB-3 text for
(rule, reason class); a PASS or FAIL result has neither. Before it is returned, every RuleResult is
checked with `plan.validate_rule_result` (DD-VAL-4); a violation raises `RuleResultInvalid` and
nothing is returned.

Pure function: no file, no network, no log; the inputs are not changed and the output is a new dict.
Error messages name the parameter and a fixed rule, never a value that was passed in (DD-VAL-3).

Imports: the standard library and `moto_copilot.plan` only (DD-VAL-2).
"""
from __future__ import annotations

from collections.abc import Sequence

from ..plan import guidance, reason_code_entry, validate_rule_result

PASS = "PASS"
FAIL = "FAIL"
UNKNOWN = "UNKNOWN"


class RuleResultInvalid(ValueError):
    """A RuleResult that `plan.validate_rule_result` rejects (DD-VAL-4). `violations` holds the
    violation messages; they name field paths and V-IDs only, never a value (DD-CON-2)."""

    def __init__(self, violations: Sequence[str]) -> None:
        self.violations = tuple(violations)
        super().__init__("the RuleResult does not pass plan.validate_rule_result: "
                         + "; ".join(self.violations))


def _rule_id(rule_id) -> int:
    if type(rule_id) is not int:
        raise TypeError("rule_id must be an int")
    return rule_id


def _reason(reason) -> str:
    if not isinstance(reason, str):
        raise TypeError("reason must be a str")
    if not reason:
        raise ValueError("reason must not be empty")
    return reason


def evidence_list(evidence_ids) -> list[str]:
    """A new list of the evidence IDs in the order given. Every item must be a str and no ID may
    appear twice; a str, a mapping, a set or any other non-sequence is an error (the order must be
    the caller's, so an unordered collection is not accepted)."""
    if isinstance(evidence_ids, (str, bytes)) or not isinstance(evidence_ids, Sequence):
        raise TypeError("evidence_ids must be a list or tuple of str")
    out: list[str] = []
    for item in evidence_ids:
        if not isinstance(item, str):
            raise TypeError("evidence_ids must hold str only")
        if item in out:
            raise ValueError("evidence_ids must not repeat an ID")
        out.append(item)
    return out


def make_rule_result(rule_id: int, reason_code: str, reason: str, evidence_ids,
                     reason_class: str | None = None) -> dict:
    """RR-1: a new RuleResult dict (SPEC-001 4.6).

    `result` comes from TB-2 for `reason_code`; `rule_id` must be the code's rule. UNKNOWN: the
    `reason_class` must be given and be one TB-2 allows for the code, and `manual_check_guidance` is
    `guidance(rule_id, reason_class)`. PASS and FAIL: `reason_class` must be None and the guidance is
    None. `reason` is a non-empty str. `evidence_ids` keeps the given order and has no repeats.

    A code that is not in TB-2 (including `R3_AREA_UNMAPPED`), a rule that is not the code's, a
    reason class that does not fit the code, or any other malformed input raises TypeError or
    ValueError. The finished dict must pass `plan.validate_rule_result`, or `RuleResultInvalid` is
    raised (DD-VAL-4)."""
    rule_id = _rule_id(rule_id)
    entry = reason_code_entry(reason_code)  # ValueError with fixed text for a code not in TB-2
    if rule_id != entry.rule_id:
        raise ValueError("rule_id is not the rule of the reason_code (TB-2)")
    reason = _reason(reason)
    evidence = evidence_list(evidence_ids)
    if entry.result == UNKNOWN:
        if reason_class is None:
            raise ValueError("an UNKNOWN reason_code needs a reason_class")
        if not isinstance(reason_class, str) or reason_class not in entry.reason_classes:
            raise ValueError("reason_class is not one that TB-2 allows for the reason_code")
        text = guidance(rule_id, reason_class)
    else:
        if reason_class is not None:
            raise ValueError("a PASS or FAIL reason_code takes no reason_class")
        text = None
    result = {
        "rule_id": rule_id,
        "result": entry.result,
        "reason_class": reason_class,
        "reason_code": reason_code,
        "reason": reason,
        "evidence_ids": evidence,
        "manual_check_guidance": text,
    }
    violations = validate_rule_result(result)
    if violations:
        raise RuleResultInvalid(violations)
    return result
