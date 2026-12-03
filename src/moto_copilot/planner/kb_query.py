"""The keywords of the knowledge base search (SPEC-KB v1 DD-KB-5; KB-2).

`query_terms(candidate, route_summary, trip_type)` gives the terms `kb.store.search` is called with
before AS-4 (DD-KB-6 (2)). The main program makes them (deterministic; no language model):

1. `rule_<n>_<PASS|FAIL|UNKNOWN>` for each of rules 1 to 4 of the candidate's `rule_results`;
2. the `reason_code` of each of those rules, as written in TB-2 (`plan.tables`);
3. `status_<plan_status>`;
4. `trip_round` (`round_trip`) or `trip_one_way` (`one_way`);
5. the road names of the route summary that EXPLAIN is given as `road_names`: the same list,
   made by the same function as the template's (`planner.assemble`, CL-PLN-4 points 1 and 4;
   empty when the template has no road list).

Nothing else: no number, time, distance, coordinate or text of the trip description (the codes of
items 1 and 2 have a rule number in them; they are codes, not values). The terms are only compared
with the knowledge base's `tags` and `road_names` (an exact match, DD-KB-3); they are never sent
anywhere. A candidate whose rules are not rules 1 to 4 once each, or whose result or code does not
agree with TB-2, is refused (fixed-message error), not guessed (H-4). In memory only: no file, no
log, no environment variable, no network (DD-PLN-4); this module imports no LLM client and no HTTP
client.
"""
from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from ..plan.schema import PLAN_STATUSES, RULE_RESULTS
from ..plan.tables import REASON_CODES
from .assemble import _fixed, _no_chain, _road_list

__all__ = ["TRIP_TERMS", "query_terms"]

TRIP_TERMS = MappingProxyType({"round_trip": "trip_round", "one_way": "trip_one_way"})
"""DD-KB-5 (4)."""

_RULE_IDS = (1, 2, 3, 4)


def _rule_terms(rule_results) -> list[str]:
    if type(rule_results) is not list:
        raise _fixed(TypeError, "query_terms needs the candidate's rule_results list")
    terms, seen = [], []
    for row in rule_results:
        if not isinstance(row, Mapping):
            raise _fixed(TypeError, "query_terms needs rule results as mappings")
        rule_id, result, code = row.get("rule_id"), row.get("result"), row.get("reason_code")
        if type(rule_id) is not int or rule_id not in _RULE_IDS or rule_id in seen:
            raise _fixed(ValueError, "query_terms needs rules 1 to 4 once each")
        if type(result) is not str or result not in RULE_RESULTS:
            raise _fixed(ValueError, "query_terms needs a PASS, FAIL or UNKNOWN rule result")
        if type(code) is not str or code not in REASON_CODES:
            raise _fixed(ValueError, "query_terms needs a TB-2 reason code")
        entry = REASON_CODES[code]
        if entry.rule_id != rule_id or entry.result != result:
            raise _fixed(ValueError, "query_terms needs a reason code of the rule and its result")
        seen.append(rule_id)
        terms += [f"rule_{rule_id}_{result}", code]
    if sorted(seen) != list(_RULE_IDS):
        raise _fixed(ValueError, "query_terms needs rules 1 to 4 once each")
    return terms


@_no_chain
def query_terms(candidate: Mapping, route_summary: Mapping, trip_type: str) -> frozenset[str]:
    """DD-KB-5 (see the module text). `candidate` is the recommended candidate, `route_summary` the
    RouteSummary of the plan, `trip_type` `one_way` or `round_trip`."""
    if not isinstance(candidate, Mapping) or not isinstance(route_summary, Mapping):
        raise _fixed(TypeError, "query_terms takes the candidate and the route summary")
    if type(trip_type) is not str or trip_type not in TRIP_TERMS:
        raise _fixed(ValueError, "trip_type must be one_way or round_trip")
    status = candidate.get("plan_status")
    if type(status) is not str or status not in PLAN_STATUSES:
        raise _fixed(ValueError, "query_terms needs the candidate's plan_status")
    road_names = route_summary.get("road_names")
    if type(road_names) is not list:
        raise _fixed(TypeError, "query_terms needs the route summary's road_names list")
    terms = _rule_terms(candidate.get("rule_results"))
    terms.append(f"status_{status}")
    terms.append(TRIP_TERMS[trip_type])
    terms += list(_road_list(road_names))
    return frozenset(terms)
