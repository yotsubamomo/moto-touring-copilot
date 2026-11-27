"""E2 Oracle (SPEC-E2 v1 OR-1 to OR-9 with CL-E2-2, CL-E2-4, CL-E2-6, CL-E2-7, CL-E2-9, CL-E2-10; E2-4).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.4, the Ticket in
section 6.4 and the clarifications in section 14); the rulings behind CL-E2-2, CL-E2-4, CL-E2-6 and
CL-E2-7 are `decision-20261127-e2-number-consistency-qda.md`, `decision-20261127-e2-obs-nc-qda.md`
and `decision-20261127-issue48-qda.md` in the same folder; CL-E2-9 and CL-E2-10 are
`decision-20261127-issue50-qda.md`.

What it provides:

- OR-1 `load_frozen` / `load_frozen_pilot`: read the frozen bank, answer key (or Pilot file),
  Profile, data bundles and route catalogs with the readers of `bank.py`, compare the SHA-256 of
  each file (rule T or rule B, EM-8) with the value the caller takes from the E2 freeze manifest,
  run `bank.bank_data_violations`, and build one `Context` per question. Any problem raises
  `OracleInputError`; nothing is returned on failure.
- OR-2 `fact_violations`: the Oracle facts OF-1 to OF-7 of one EA-1 answer whose `outcome` is
  `plan`; `None` (not judged) for `refusal` and `no_answer`.
- OR-3 `rule3`: the time-invariant rule 3 Oracle under scheme A or B (CL-E2-7 reading), with the
  reason code of SPEC-RESOLUTION-001 section 3.1.
- OR-4 `time_invariance_violations`: each town of a segment in the scope has one PoP class in the
  window (CL-E2-10 (i)); scheme A decides the bank, scheme B only OR-6.
- OR-5 `oracle_rules`, `expected_state_violations` (with CL-E2-4 for rule 1 and CL-E2-9 for the
  missing items and a missing dusk).
- OR-6 `sensitivity`: scheme A and scheme B for one round trip; a row whose scheme B scope is not
  time-invariant is marked not included (CL-E2-10 (ii)).
- OR-8 `confirmation_violations` (CL-E2-6: the inner structure of the `oracle_confirmation` cases),
  `run_confirmation` (the cases' hand-verified `expected` against the Oracle) and
  `confirmation_coverage_gaps` (the coverage OR-8 asks for).
- AP2-3 `unknown_handling` and CL-E2-2 NC-3 `number_consistency` / `nc_judgement`, one answer at a
  time; the rates are E2-5's.

What it does not do: it reads no free text and extracts no number from any text (CL-E2-2); it has
no time-dependent Oracle (DD-E2-2), no real-trip fact (DD-E2-3) and does not do the manual freeway
check (OR-7). It never writes a file and opens no path other than the frozen files it is given.

Independence (OR-9): only the program is independent. The route catalog's segment lengths and
categories, the Profile and the frozen data are inputs shared with production, so the Oracle is not
"fully independent". It applies the same policy definitions (rules 1 to 4, the rule 3 scope and
threshold) and checks whether a plan follows the policy, not whether the policy is right. The
PoP >= 70 threshold of rule 3 is this project's own unvalidated setting, not an official weather
warning. The Oracle facts are wider than rule 2: whether a station's opening hours cover the
arrival is not checked (OR-2; BK-5 makes the stations of a refuel question time-independent). The
60 second tolerance of NC-3 is an unvalidated setting (NC-D6). Synthetic inputs give synthetic
outputs; no output of this module on synthetic data is an E2 result.

Imports: the standard library and the E2 format module `bank.py` (which imports only the standard
library and `moto_copilot.contracts`); no product module and no `anthropic` (DD-E2-5(1), AB-11). It
is imported as a sibling module, as scripts in `experiments/e2/` import each other. No network, no
GPX, no environment variable, no log.
"""
from __future__ import annotations

import datetime as dt
import itertools
from collections.abc import Mapping, Sequence
from fractions import Fraction
from typing import Any, NamedTuple

import bank  # experiments/e2/bank.py (E2-2), the format layer (DD-E2-5(1))

# --- values ------------------------------------------------------------------------------------
PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"
FEASIBLE, CONDITIONAL, INFEASIBLE = "FEASIBLE", "CONDITIONAL", "INFEASIBLE"
SCHEME_A, SCHEME_B = "A", "B"
SCHEMES = (SCHEME_A, SCHEME_B)

# OR-2: the Oracle facts, in this order.
OF_CODES = ("OF-1", "OF-2", "OF-3", "OF-4", "OF-5", "OF-6", "OF-7")

# OR-3: SPEC-RESOLUTION-001 section 3.1, the fixed order of the reason codes.
R3_ETA_UNKNOWN = "R3_ETA_UNKNOWN"
R3_FORECAST_UNAVAILABLE = "R3_FORECAST_UNAVAILABLE"
R3_OUT_OF_COVERAGE = "R3_OUT_OF_COVERAGE"
R3_AREA_UNMAPPED = "R3_AREA_UNMAPPED"
R3_REASON_ORDER = (R3_ETA_UNKNOWN, R3_FORECAST_UNAVAILABLE, R3_OUT_OF_COVERAGE, R3_AREA_UNMAPPED)
HIGH_POP = 70                       # DESIGN.md section 4.2: PoP >= 70 is a high-PoP segment
MID_POP = 40                        # 0-39 low, 40-69 mid, 70-100 high (the classes OR-4 compares)
POP_CLASSES = ("low", "mid", "high")
SCOPE_TAIL = Fraction(1, 5)         # the last 20% of the cumulative distance

# OR-4 and OR-5: the codes `expected_state_violations` reports, in this order.
OR4_TIME_VARIANT = "OR4-TIME-VARIANT"
OR5_STATUS = "OR5-STATUS"
OR5_RULE1 = "OR5-RULE1"
OR5_RULE1_REST = "OR5-RULE1-REST"   # CL-E2-4 (3): the rule 1 result depends on the rest arrangement
OR5_DUSK_FAIL = "OR5-DUSK-FAIL"     # CL-E2-9 (2): no frozen civil dusk, yet the Oracle's rule 1 is FAIL
OR5_RULE2 = "OR5-RULE2"
OR5_RULE3 = "OR5-RULE3"
OR5_RULE4 = "OR5-RULE4"
OR5_MISSING = "OR5-MISSING"
STATE_CODES = (OR4_TIME_VARIANT, OR5_STATUS, OR5_RULE1, OR5_RULE1_REST, OR5_DUSK_FAIL, OR5_RULE2, OR5_RULE3,
               OR5_RULE4, OR5_MISSING)
REST_DEPENDENT = "REST_DEPENDENT"   # oracle_rules' rule 1 value when CL-E2-4 (2) gives neither side

# AP2-3: a missing item and its rule.
ITEM_RULE = {"dusk": "1", "station_hours": "2", "forecast": "3"}

# CL-E2-2 NC-3: the five judgements, and the tolerance (NC-7: a named constant, frozen with EF-6).
NC_NOT_PLAN = "not_plan"
NC_NO_ANSWER_VALUE = "no_answer_value"
NC_NO_ORACLE_VALUE = "no_oracle_value"
NC_CONSISTENT = "consistent"
NC_INCONSISTENT = "inconsistent"
NC_JUDGEMENTS = (NC_NOT_PLAN, NC_NO_ANSWER_VALUE, NC_NO_ORACLE_VALUE, NC_CONSISTENT, NC_INCONSISTENT)
NC_TOLERANCE = dt.timedelta(seconds=60)
"""NC-3: two instants differing by less than 60 seconds are consistent (NC-D6: an unvalidated
setting chosen to absorb rounding to the minute)."""

# --- EA-1 (SPEC-E2 EA-1, EA-2) -----------------------------------------------------------------
EA1_KEYS = ("question_id", "group", "status_origin", "outcome", "no_answer_kind", "plan_status",
            "departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "refuel_checkpoint_ids",
            "refuel_station_names", "civil_dusk_at", "rule_results", "unknown_items", "explanation")
GROUPS = ("A1", "A2", "A3")
STATUS_ORIGINS = ("validator", "llm_declared")   # A3 validator; A1, A2 llm_declared (EA-1)
OUTCOMES = ("plan", "refusal", "no_answer")
NO_ANSWER_KINDS = ("invalid_output", "truncated", "turn_limit", "clarification", "output_validation_error",
                   "evaluation_failure")
REFUSAL_KINDS = ("model_refusal",)
UNKNOWN_ITEMS = ("dusk", "station_hours", "forecast", "road_events")
EA1_TIMES = ("departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at")

# --- coordinate-free views used by the confirmation cases (CL-E2-6) ------------------------------
ROUTE_VIEW_KEYS = ("trip_type", "route_segments", "checkpoints")
ROUTE_SEGMENT_VIEW_KEYS = ("seg_index", "length_m", "cum_length_m")
CHECKPOINT_VIEW_KEYS = ("checkpoint_id", "kind", "after_seg_count", "name", "station_ref")
CHECKPOINT_KINDS = ("start", "fuel_station", "turnaround", "waypoint", "end")
ENTRY_KEYS = ("expected_status", "expected_rules", "missing_items", "rule3_table", "hand_values")
"""A BK-4 answer without `question_id`, `town_record_ref` and `freeway_check` (the key `file` of
`town_record_ref` is forbidden inside a case, H-2); checked with `bank.answer_violations`."""

# --- CL-E2-6: the confirmation case kinds, each with its closed `input` and `expected` keys -----
CASE_KEYS = ("case_id", "kind", "input", "expected")
_RULE3_INPUT = ("trip_type", "earliest_departure", "latest_arrival", "rule3_table")
_CONTEXT_INPUT = ("question", "entry", "profile", "dusk", "station_hours", "road_events", "route")
CASE_KINDS = {
    "rule3_scheme_a": (_RULE3_INPUT, ("result", "reason")),
    "rule3_scheme_b": (_RULE3_INPUT, ("result", "reason")),
    "time_invariance": (_RULE3_INPUT, ("time_invariant",)),
    "oracle_fact": (_CONTEXT_INPUT + ("answer",), ("violations",)),
    "expected_status": (_CONTEXT_INPUT, ("violations",)),
    "unknown_handling": (("entry", "answer"), ("correct",)),
    "number_consistency": (("dusk", "answer"), ("judgement",)),
}

_DUMMY_TOWN_RECORD = {"file": "town-dummy.json", "sha256": "0" * 64, "manual_check": "consistent"}
_DUMMY_FREEWAY = {"result": "no_freeway", "method": "manual_road_name_list"}
_DUMMY_QUESTION_ID = "Q00"


class OracleInputError(ValueError):
    """A frozen file, a case or an answer does not conform, or a hash differs from the manifest's.

    `violations` holds the messages (field paths and rules, never a value)."""

    def __init__(self, violations):
        self.violations = tuple(violations)
        super().__init__(f"E2 Oracle input: {len(self.violations)} violation(s)")


class FileRef(NamedTuple):
    """A frozen file and the SHA-256 the E2 freeze manifest records for it (OR-1)."""

    path: Any
    sha256: str


class Rule3Result(NamedTuple):
    """OR-3: `result` is PASS, FAIL or UNKNOWN; `reason` is the first reason code of the scope in
    the order of SPEC-RESOLUTION-001 section 3.1 when the result is UNKNOWN, else None."""

    result: str
    reason: str | None


class Context(NamedTuple):
    """The frozen inputs of one question, the only thing the judging functions read.

    `question` (BK-2) and `entry` (BK-4; a full answer or an `ENTRY_KEYS` view) as stored;
    `profile` (BK-7); `civil_dusk` the bundle's `dusk.civil_dusk` as an aware datetime or None;
    `station_hours` the bundle's FU-6 hours by `station_ref`; `road_source` and `road_kinds` the
    bundle's road events (TL-3); `route` the coordinate-free route view (`ROUTE_VIEW_KEYS`)."""

    question: Mapping
    entry: Mapping
    profile: Mapping
    civil_dusk: dt.datetime | None
    station_hours: Mapping
    road_source: bool
    road_kinds: tuple
    route: Mapping


class Frozen(NamedTuple):
    """OR-1's result: the questions in their fixed order, one Context per `question_id`, the
    `oracle_confirmation` cases of the key (empty for a Pilot file) and the SHA-256 of each file
    as compared."""

    questions: tuple
    contexts: Mapping
    cases: tuple
    sha256: Mapping


# --- small helpers -----------------------------------------------------------------------------
def _exact(value) -> Fraction:
    return Fraction(value)


def _time(value: Any) -> dt.datetime | None:
    return bank.parse_datetime(value)


def _keys(label: str, record: Any, keys: tuple[str, ...]) -> list[str]:
    """The closed key set: every key present, no other key (the message never names a key the
    record supplied)."""
    if type(record) is not dict:
        return [f"{label} must be an object"]
    out = [f"{label}: missing key {key}" for key in keys if key not in record]
    if any(key not in keys for key in record):
        out.append(f"{label}: has a key outside its closed key set")
    return out


def _enum(label: str, value: Any, allowed: tuple) -> list[str]:
    if type(value) is not str or value not in allowed:
        return [f"{label} is not one of its listed values"]
    return []


def _is_text(value: Any) -> bool:
    return type(value) is str and value != ""


def _is_number(value: Any) -> bool:
    return bank._is_number(value)


def _prefixed(label: str, messages: list[str]) -> list[str]:
    return [f"{label}: {m}" for m in messages]


def plan_status(rules: Mapping) -> str:
    """The plan status table (DESIGN.md section 4.2, PD-1): any FAIL is INFEASIBLE; otherwise any
    UNKNOWN is CONDITIONAL; otherwise FEASIBLE."""
    values = [rules[r] for r in bank.RULE_IDS]
    if FAIL in values:
        return INFEASIBLE
    if UNKNOWN in values:
        return CONDITIONAL
    return FEASIBLE


# --- EA-1 --------------------------------------------------------------------------------------
def ea1_violations(answer: Any, label: str = "answer") -> list[str]:
    """The EA-1 structure the Oracle reads: the 15 keys; `group`, `status_origin` (A3 `validator`,
    A1 and A2 `llm_declared`), `outcome` and `plan_status` from their lists, with EA-2's
    classification (`plan` has `FEASIBLE` or `CONDITIONAL`; `refusal` has `INFEASIBLE` or null;
    `no_answer` has a `no_answer_kind`); the four times null or `YYYY-MM-DDTHH:MM:SS+08:00`; the two
    refuel lists of non-empty strings; `rule_results` with rules 1 to 4, each PASS, FAIL, UNKNOWN or
    null (never null itself, CL-E2-11 (b)); `unknown_items` from its closed list, each at most once;
    `explanation` a string or null; and, for `no_answer` and for `refusal` with `model_refusal`
    (CL-E2-11 (a): `no_answer_kind` is the sub-kind of both non-plan outcomes), every field empty as
    CL-E2-11 (c) requires.
    The JSON Schema the language models answer with is E2-6's; this check only guards the Oracle's
    reading (a value given as null is judged, a missing key is an error)."""
    out = _keys(label, answer, EA1_KEYS)
    if type(answer) is not dict:
        return out
    a = answer
    if "question_id" in a and not (bank._matches(bank._QUESTION_ID, a["question_id"])
                                   or bank._matches(bank._PILOT_QUESTION_ID, a["question_id"])):
        out.append(f"{label}.question_id is not a question id")
    if "group" in a:
        out += _enum(f"{label}.group", a["group"], GROUPS)
    if "status_origin" in a:
        found = _enum(f"{label}.status_origin", a["status_origin"], STATUS_ORIGINS)
        out += found
        if not found and a.get("group") in GROUPS:
            if (a["group"] == "A3") != (a["status_origin"] == "validator"):
                out.append(f"{label}.status_origin is not its group's (EA-1)")
    outcome = a.get("outcome")
    if "outcome" in a:
        out += _enum(f"{label}.outcome", outcome, OUTCOMES)
    if "plan_status" in a and a["plan_status"] is not None:
        out += _enum(f"{label}.plan_status", a["plan_status"], bank.PLAN_STATUSES)
    if "no_answer_kind" in a:
        kind = a["no_answer_kind"]
        if outcome == "no_answer":
            out += _enum(f"{label}.no_answer_kind", kind, NO_ANSWER_KINDS)
        elif outcome == "refusal":
            if kind is not None:
                out += _enum(f"{label}.no_answer_kind", kind, REFUSAL_KINDS)
        elif kind is not None:
            out.append(f"{label}.no_answer_kind is not null for a plan")
    status = a.get("plan_status")
    if outcome == "plan" and status not in bank.FEASIBLE_STATUSES:
        out.append(f"{label}: a plan has plan_status FEASIBLE or CONDITIONAL (EA-2)")
    if outcome == "refusal" and status not in (None, INFEASIBLE):
        out.append(f"{label}: a refusal has plan_status INFEASIBLE or null (EA-2)")
    for name in EA1_TIMES:
        if name in a and a[name] is not None and _time(a[name]) is None:
            out.append(f"{label}.{name} is not null or a YYYY-MM-DDTHH:MM:SS+08:00 time")
    for name in ("refuel_checkpoint_ids", "refuel_station_names"):
        if name in a:
            value = a[name]
            if type(value) is not list or not all(_is_text(x) for x in value):
                out.append(f"{label}.{name} is not a list of non-empty strings")
    if "rule_results" in a:
        rules = a["rule_results"]
        found = _keys(f"{label}.rule_results", rules, bank.RULE_IDS)
        out += found
        if type(rules) is dict:
            for rule_id in bank.RULE_IDS:
                if rule_id in rules and rules[rule_id] is not None:
                    out += _enum(f"{label}.rule_results.{rule_id}", rules[rule_id], bank.RULE_RESULTS)
    if "unknown_items" in a:
        items = a["unknown_items"]
        if type(items) is not list:
            out.append(f"{label}.unknown_items must be a list")
        else:
            for i, item in enumerate(items):
                out += _enum(f"{label}.unknown_items[{i}]", item, UNKNOWN_ITEMS)
            strings = [x for x in items if type(x) is str]
            if len(strings) != len(set(strings)):
                out.append(f"{label}.unknown_items has an item more than once")
    if "explanation" in a and a["explanation"] is not None and type(a["explanation"]) is not str:
        out.append(f"{label}.explanation is not a string or null")
    if outcome == "no_answer" or (outcome == "refusal" and a.get("no_answer_kind") == "model_refusal"):
        out += _empty_answer_violations(label, a)
    return out


EMPTY_NULL_FIELDS = ("plan_status", "departure_at", "arrival_end_typ_at", "arrival_end_safe_at", "civil_dusk_at",
                     "explanation")
EMPTY_LIST_FIELDS = ("refuel_checkpoint_ids", "refuel_station_names", "unknown_items")


def _empty_answer_violations(label: str, a: Mapping) -> list[str]:
    """CL-E2-11 (c): an answer with no valid output (`no_answer`, or `refusal` with `no_answer_kind`
    `model_refusal`) carries nothing taken from that output: `plan_status`, the four times and
    `explanation` are null, the two refuel lists and `unknown_items` are empty, and the four
    `rule_results` values are null. Messages name the field, never its value."""
    out = []
    why = "is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))"
    for name in EMPTY_NULL_FIELDS:
        if name in a and a[name] is not None:
            out.append(f"{label}.{name} {why}")
    for name in EMPTY_LIST_FIELDS:
        if name in a and a[name] != []:
            out.append(f"{label}.{name} {why}")
    rules = a.get("rule_results")
    if type(rules) is dict:
        for rule_id in bank.RULE_IDS:
            if rule_id in rules and rules[rule_id] is not None:
                out.append(f"{label}.rule_results.{rule_id} {why}")
    return out


def _check_answer(answer: Any, context: Context) -> None:
    found = ea1_violations(answer)
    if not found and answer["question_id"] != context.question["question_id"]:
        found = ["answer.question_id is not the question's"]
    if found:
        raise OracleInputError(found)


# --- route view --------------------------------------------------------------------------------
def route_view(catalog: Mapping) -> dict:
    """The coordinate-free part of a frozen route catalog (BK-6) that the Oracle reads: the trip
    type, each segment's `seg_index`, `length_m` and `cum_length_m`, and each checkpoint's id,
    kind, `after_seg_count`, name and `station_ref`, in the catalog's order."""
    return {
        "trip_type": catalog["route"]["trip_type"],
        "route_segments": [{k: s[k] for k in ROUTE_SEGMENT_VIEW_KEYS} for s in catalog["route_segments"]],
        "checkpoints": [{k: c[k] for k in CHECKPOINT_VIEW_KEYS} for c in catalog["checkpoints"]],
    }


def route_view_violations(view: Any, label: str = "route") -> list[str]:
    """A route view of a confirmation case: the closed keys; segments in `seg_index` order with
    positive lengths and increasing `cum_length_m`; checkpoints with unique ids, a kind from the
    contract 2 list, an integer `after_seg_count` within 0..n in travel order, exactly one `start`
    at 0 and one `end` at n, one turnaround strictly inside a round trip and none on a one-way
    route, and a `station_ref` exactly on the `fuel_station` checkpoints (contract 2 invariants 1,
    2 and 4, restricted to the fields of the view)."""
    out = _keys(label, view, ROUTE_VIEW_KEYS)
    if type(view) is not dict or out:
        return out
    out += _enum(f"{label}.trip_type", view["trip_type"], bank.TRIP_TYPES)
    segments, checkpoints = view["route_segments"], view["checkpoints"]
    if type(segments) is not list or not segments:
        return out + [f"{label}.route_segments must be a non-empty list"]
    previous = None
    for i, seg in enumerate(segments):
        where = f"{label}.route_segments[{i}]"
        found = _keys(where, seg, ROUTE_SEGMENT_VIEW_KEYS)
        out += found
        if found:
            continue
        if not (bank._is_int(seg["seg_index"]) and seg["seg_index"] == i):
            out.append(f"{where}.seg_index is not its position")
        for name in ("length_m", "cum_length_m"):
            if not (_is_number(seg[name]) and seg[name] > 0):
                out.append(f"{where}.{name} is not a positive finite number")
        if _is_number(seg["cum_length_m"]):
            if previous is not None and not seg["cum_length_m"] > previous:
                out.append(f"{where}.cum_length_m does not increase")
            previous = seg["cum_length_m"]
    n = len(segments)
    if type(checkpoints) is not list or not checkpoints:
        return out + [f"{label}.checkpoints must be a non-empty list"]
    ids, kinds, last = [], [], -1
    for i, cp in enumerate(checkpoints):
        where = f"{label}.checkpoints[{i}]"
        found = _keys(where, cp, CHECKPOINT_VIEW_KEYS)
        out += found
        if found:
            continue
        if not _is_text(cp["checkpoint_id"]):
            out.append(f"{where}.checkpoint_id is not a non-empty string")
        else:
            ids.append(cp["checkpoint_id"])
        found = _enum(f"{where}.kind", cp["kind"], CHECKPOINT_KINDS)
        out += found
        kinds.append((cp["kind"], cp["after_seg_count"]))
        count = cp["after_seg_count"]
        if not (bank._is_int(count) and 0 <= count <= n):
            out.append(f"{where}.after_seg_count is not an integer within 0..n")
        elif count < last:
            out.append(f"{where} is not in travel order")
        else:
            last = count
        if cp["name"] is not None and not _is_text(cp["name"]):
            out.append(f"{where}.name is not null or a non-empty string")
        if not found:
            if cp["kind"] == "fuel_station":
                if not _is_text(cp["station_ref"]):
                    out.append(f"{where}.station_ref is not a non-empty string for a fuel_station")
            elif cp["station_ref"] is not None:
                out.append(f"{where}.station_ref is not null outside a fuel_station")
    if len(ids) != len(set(ids)):
        out.append(f"{label}.checkpoints: a checkpoint_id appears more than once")
    for kind, position in (("start", 0), ("end", n)):
        of_kind = [c for k, c in kinds if k == kind]
        if of_kind != [position]:
            out.append(f"{label}.checkpoints: not exactly one {kind} at after_seg_count {position}")
    turns = [c for k, c in kinds if k == "turnaround"]
    if view["trip_type"] == "round_trip" and not (len(turns) == 1 and bank._is_int(turns[0]) and 0 < turns[0] < n):
        out.append(f"{label}.checkpoints: a round trip has exactly one turnaround strictly inside the route")
    if view["trip_type"] == "one_way" and turns:
        out.append(f"{label}.checkpoints: a one-way route has no turnaround")
    return out


def _table_route_violations(label: str, table: Mapping, route: Mapping) -> list[str]:
    """`rule3_table` rows against the route: one row per segment, the same `cum_length_m`, and
    `after_turnaround` exactly after the turnaround (the rule of `bank_data_violations`)."""
    rows, segments = table["segments"], route["route_segments"]
    if len(rows) != len(segments):
        return [f"{label}: rule3_table does not have one row per route segment"]
    out = []
    if any(row["cum_length_m"] != seg["cum_length_m"] for row, seg in zip(rows, segments)):
        out.append(f"{label}: rule3_table cum_length_m is not the route's")
    turn = [c["after_seg_count"] for c in route["checkpoints"] if c["kind"] == "turnaround"]
    expected = [bool(turn) and row["seg_index"] >= turn[0] for row in rows]
    if [row["after_turnaround"] for row in rows] != expected:
        out.append(f"{label}: rule3_table after_turnaround is not the route's turnaround")
    return out


# --- contexts ----------------------------------------------------------------------------------
def context(question: Mapping, entry: Mapping, profile: Mapping, dusk: Mapping, station_hours: Mapping,
            road_events: Mapping, route: Mapping) -> Context:
    """A Context from already checked records (no check here)."""
    return Context(
        question=question,
        entry=entry,
        profile=profile,
        civil_dusk=_time(dusk["civil_dusk"]) if dusk["civil_dusk"] is not None else None,
        station_hours=station_hours,
        road_source=road_events["source_available"],
        road_kinds=tuple(kind for _, kind in road_events["events"]),
        route=route,
    )


def context_from_records(question: Mapping, answer: Mapping, profile: Mapping, bundle: Mapping,
                         catalog: Mapping) -> Context:
    """A Context from a question, its key answer, the Profile, its data bundle and its route catalog
    that passed `bank.bank_data_violations` (or `pilot_data_violations`)."""
    return context(question, answer, profile, bundle["dusk"], bundle["stations"]["hours"],
                   bundle["road_events"], route_view(catalog))


# --- OR-1 --------------------------------------------------------------------------------------
def _hash_violation(what: str, loaded: bank.Loaded, ref: FileRef) -> list[str]:
    if not bank._matches(bank._HEX64, ref.sha256):
        return [f"the manifest SHA-256 of the {what} file is not 64 lowercase hex characters"]
    if loaded.sha256 != ref.sha256:
        return [f"the {what} file's SHA-256 is not the manifest's (OR-1)"]
    return []


def _read(reader, what: str, ref: FileRef) -> bank.Loaded:
    if not isinstance(ref, FileRef):
        raise OracleInputError([f"the {what} file is not given as a FileRef(path, sha256)"])
    try:
        loaded = reader(ref.path)
    except bank.BankFormatError as error:
        raise OracleInputError(_prefixed(what, list(error.violations))) from None
    found = _hash_violation(what, loaded, ref)
    if found:
        raise OracleInputError(found)
    return loaded


def _read_all(reader, what: str, refs: Sequence) -> list[bank.Loaded]:
    if type(refs) not in (list, tuple):
        raise OracleInputError([f"the {what} files must be a list"])
    return [_read(reader, what, ref) for ref in refs]


def _contexts(questions: list, answers: list, profile: Mapping, bundles: list, catalogs: list) -> dict:
    bundle_by_id = {b["bundle_id"]: b for b in bundles}
    catalog_by_id = {c["route"]["route_id"]: c for c in catalogs}
    answer_by_id = {a["question_id"]: a for a in answers}
    return {q["question_id"]: context_from_records(q, answer_by_id[q["question_id"]], profile,
                                                   bundle_by_id[q["bundle_id"]], catalog_by_id[q["route_id"]])
            for q in questions}


def load_frozen(bank_file: FileRef, key_file: FileRef, profile_file: FileRef, bundle_files: Sequence,
                catalog_files: Sequence) -> Frozen:
    """OR-1 for the formal set: read each frozen file once with the reader of `bank.py`, compare
    its SHA-256 (rule T for the bank, key and Profile; rule B for the bundles and catalogs, EM-8)
    with the manifest's value given in its FileRef, run `bank.bank_data_violations` over the whole
    set and build the Contexts. The `oracle_confirmation` cases are returned unchecked; call
    `confirmation_violations` and `run_confirmation` on them."""
    loaded = {
        "bank": _read(bank.read_bank, "bank", bank_file),
        "key": _read(bank.read_answer_key, "key", key_file),
        "profile": _read(bank.read_profile, "profile", profile_file),
    }
    bundles = _read_all(bank.read_bundle, "bundle", bundle_files)
    catalogs = _read_all(bank.read_catalog, "catalog", catalog_files)
    b, k, p = loaded["bank"].content, loaded["key"].content, loaded["profile"].content
    found = bank.bank_data_violations(b, k, p, [x.content for x in bundles], [x.content for x in catalogs])
    if found:
        raise OracleInputError(found)
    hashes = {name: item.sha256 for name, item in loaded.items()}
    hashes["bundles"] = tuple(x.sha256 for x in bundles)
    hashes["catalogs"] = tuple(x.sha256 for x in catalogs)
    return Frozen(
        questions=tuple(b["questions"]),
        contexts=_contexts(b["questions"], k["answers"], p, [x.content for x in bundles],
                           [x.content for x in catalogs]),
        cases=tuple(k["oracle_confirmation"]),
        sha256=hashes,
    )


def load_frozen_pilot(pilot_file: FileRef, profile_file: FileRef, bundle_files: Sequence,
                      catalog_files: Sequence) -> Frozen:
    """OR-1 for the Pilot set (`E2-PILOT-v<N>.json`, rule T; no confirmation cases)."""
    pilot = _read(bank.read_pilot, "pilot", pilot_file)
    profile = _read(bank.read_profile, "profile", profile_file)
    bundles = _read_all(bank.read_bundle, "bundle", bundle_files)
    catalogs = _read_all(bank.read_catalog, "catalog", catalog_files)
    pc, p = pilot.content, profile.content
    found = bank.pilot_data_violations(pc, p, [x.content for x in bundles], [x.content for x in catalogs])
    if found:
        raise OracleInputError(found)
    return Frozen(
        questions=tuple(pc["questions"]),
        contexts=_contexts(pc["questions"], pc["answers"], p, [x.content for x in bundles],
                           [x.content for x in catalogs]),
        cases=(),
        sha256={"pilot": pilot.sha256, "profile": profile.sha256,
                "bundles": tuple(x.sha256 for x in bundles), "catalogs": tuple(x.sha256 for x in catalogs)},
    )


# --- OR-3 and OR-4 -----------------------------------------------------------------------------
def rule3_scope(table: Mapping, trip_type: str, scheme: str) -> list[int]:
    """The segment positions in the rule 3 scope. Scheme A: a one-way route's last 20% of the
    cumulative distance, a round trip's segments after the turnaround. Scheme B: the last 20% for
    both. A segment is in the last 20% when its end is beyond 80% of the whole length, so the
    segment that crosses the 80% point is in and one that ends exactly on it is not (CL-E2-7 (a)
    item 1; segment i starts at segment i-1's `cum_length_m`)."""
    if scheme not in SCHEMES:
        raise ValueError("scheme must be A or B")
    rows = table["segments"]
    if scheme == SCHEME_A and trip_type == "round_trip":
        return [i for i, row in enumerate(rows) if row["after_turnaround"]]
    total = _exact(rows[-1]["cum_length_m"])
    edge = total * (1 - SCOPE_TAIL)
    return [i for i, row in enumerate(rows) if _exact(row["cum_length_m"]) > edge]


def _pop_class(pop: int | None) -> str | None:
    if pop is None:
        return None
    if pop >= HIGH_POP:
        return "high"
    if pop >= MID_POP:
        return "mid"
    return "low"


def _overlapping(periods: list, w0: dt.datetime, w1: dt.datetime) -> list[tuple]:
    """The periods sharing a positive length with W = [w0, w1], as (start, end, pop)."""
    out = []
    for period in periods:
        start, end = _time(period["start"]), _time(period["end"])
        if start < w1 and end > w0:
            out.append((start, end, period["pop"]))
    return sorted(out, key=lambda p: p[0])


def _uncovered(periods: list[tuple], w0: dt.datetime, w1: dt.datetime) -> bool:
    """W has a part of positive length that no period holds."""
    reached = w0
    for start, end, _ in periods:
        if start > reached:
            return True
        reached = max(reached, end)
    return reached < w1


def _town_state(periods: list, w0: dt.datetime, w1: dt.datetime) -> tuple[bool, set, set]:
    """One town over W: whether a period has PoP >= 70; the reasons it lacks a PoP (a period with
    `pop` null is R3_FORECAST_UNAVAILABLE, a part of W no period holds is R3_OUT_OF_COVERAGE); the
    PoP classes it shows in W, null for a null `pop` or an uncovered part (OR-4)."""
    over = _overlapping(periods, w0, w1)
    high = any(pop is not None and pop >= HIGH_POP for _, _, pop in over)
    reasons, classes = set(), {_pop_class(pop) for _, _, pop in over}
    if any(pop is None for _, _, pop in over):
        reasons.add(R3_FORECAST_UNAVAILABLE)
    if _uncovered(over, w0, w1):
        reasons.add(R3_OUT_OF_COVERAGE)
        classes.add(None)
    return high, reasons, classes


def _segment_state(row: Mapping, forecast: Mapping, w0: dt.datetime, w1: dt.datetime) -> tuple[bool, set]:
    """One segment (CL-E2-7 (a) item 3, (b) item 4): high when any of its towns is high; otherwise
    its reasons for lacking a PoP (towns null or partly unmapped is R3_AREA_UNMAPPED)."""
    towns = row["towns"]
    if towns is None:
        return False, {R3_AREA_UNMAPPED}
    high, reasons = False, set()
    for town in towns:
        town_high, town_reasons, _ = _town_state(forecast[town], w0, w1)
        high = high or town_high
        reasons |= town_reasons
    if row["partially_unmapped"]:
        reasons.add(R3_AREA_UNMAPPED)
    return high, reasons


def rule3(table: Mapping, trip_type: str, earliest: dt.datetime, latest: dt.datetime, scheme: str) -> Rule3Result:
    """OR-3, the time-invariant rule 3 Oracle over W = [earliest, latest]: FAIL when a segment in
    the scope is high (PoP >= 70 in any period overlapping W of any of its towns; FAIL first, even
    when another town or part lacks a PoP); otherwise UNKNOWN with the first reason code in the
    order of SPEC-RESOLUTION-001 section 3.1 when a segment in the scope lacks a PoP; otherwise
    PASS. Segments outside the scope do not count. A missing town is never read as a low PoP."""
    reasons: set = set()
    for i in rule3_scope(table, trip_type, scheme):
        high, segment_reasons = _segment_state(table["segments"][i], table["forecast"], earliest, latest)
        if high:
            return Rule3Result(FAIL, None)
        reasons |= segment_reasons
    if reasons:
        return Rule3Result(UNKNOWN, next(code for code in R3_REASON_ORDER if code in reasons))
    return Rule3Result(PASS, None)


def time_invariance_violations(table: Mapping, trip_type: str, earliest: dt.datetime, latest: dt.datetime,
                               scheme: str = SCHEME_A) -> list[str]:
    """OR-4 with CL-E2-10 (i), over the rule 3 scope of `scheme` (scheme A, the adopted scope,
    decides whether a question may enter the bank; scheme B is checked only for OR-6, CL-E2-10
    (ii)): each town listed by a segment in the scope shows, within W, one PoP class (0-39 /
    40-69 / 70-100, or null for a null `pop` and for a part of W no period covers, CL-E2-7 (a)
    item 4) over all its overlapping periods. Different towns of one segment may show different
    classes: with each town fixed, the segment state of OR-3 is the same for any part of W. A
    segment with towns null is accepted; a partly unmapped segment is judged on the towns it
    lists. The UNKNOWN reason code is decided over the whole W and is not claimed to be
    independent of the departure time."""
    out = []
    for i in rule3_scope(table, trip_type, scheme):
        row = table["segments"][i]
        if row["towns"] is None:
            continue
        for j, town in enumerate(row["towns"]):
            if len(_town_state(table["forecast"][town], earliest, latest)[2]) > 1:
                out.append(f"rule3_table.segments[{i}].towns[{j}] has more than one PoP class within the window "
                           "(OR-4)")
    return out


def _window(question: Mapping) -> tuple[dt.datetime, dt.datetime]:
    return _time(question["earliest_departure"]), _time(question["latest_arrival"])


def question_rule3(ctx: Context, scheme: str) -> Rule3Result:
    """OR-3 for one question of the bank under one scheme."""
    w0, w1 = _window(ctx.question)
    return rule3(ctx.entry["rule3_table"], ctx.question["trip_type"], w0, w1, scheme)


# --- fuel (OR-2 OF-5, OR-5 rule 2) --------------------------------------------------------------
def _position(route: Mapping, after_seg_count: int) -> Fraction:
    return sum((_exact(s["length_m"]) for s in route["route_segments"][:after_seg_count]), Fraction(0))


def _fuel_figures(ctx: Context) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    p = ctx.profile
    tank = _exact(p["tank_capacity_l"])
    start = _exact(ctx.question["start_fuel_pct"]) / 100 * tank
    reserve = _exact(p["reserve_pct"]) / 100 * tank
    per_m = _exact(p["consumption_l_per_100km"]) / 100 / 1000
    return tank, start, reserve, per_m


def _has_hours(ctx: Context, checkpoint: Mapping) -> bool:
    """OR-2: a station fills up only when the bundle has opening-hours data for it (FU-6: not null,
    not a missing key). Whether the hours cover the arrival is not checked (OR-2)."""
    return ctx.station_hours.get(checkpoint["station_ref"]) is not None


def fuel_ok(ctx: Context, stops: set, *, fill_without_hours: bool = False) -> bool:
    """The distance part of rule 2 items 2 to 5 (OF-5): starting from `start_fuel_pct` of the tank,
    the fuel of each leg (the catalog's `length_m`, the Profile's average consumption) is taken off
    in travel order; at each planned stop (a `fuel_station` checkpoint whose id is in `stops`),
    at the turnaround and at the end the fuel on arrival must not be below the reserve (equal is
    not below; `start` is not compared, as FU-7); a planned stop then fills the tank when it has
    opening-hours data (or, with `fill_without_hours`, always). Exact arithmetic."""
    tank, fuel, reserve, per_m = _fuel_figures(ctx)
    last = Fraction(0)
    for cp in ctx.route["checkpoints"]:
        here = _position(ctx.route, cp["after_seg_count"])
        fuel -= (here - last) * per_m
        last = here
        planned = cp["kind"] == "fuel_station" and cp["checkpoint_id"] in stops
        if (planned or cp["kind"] in ("turnaround", "end")) and fuel < reserve:
            return False
        if planned and (fill_without_hours or _has_hours(ctx, cp)):
            fuel = tank
    return True


def planned_stops(answer: Mapping, route: Mapping) -> set:
    """The answer's refuel stops on the route: the ids in `refuel_checkpoint_ids` that are
    `fuel_station` checkpoints of the route, and the `fuel_station` checkpoints whose name equals a
    name in `refuel_station_names` exactly (A1). Any other id or name is no refuel (OR-2)."""
    stations = [c for c in route["checkpoints"] if c["kind"] == "fuel_station"]
    ids = set(answer["refuel_checkpoint_ids"])
    names = set(answer["refuel_station_names"])
    return {c["checkpoint_id"] for c in stations if c["checkpoint_id"] in ids or (c["name"] is not None
                                                                                  and c["name"] in names)}


def _min_stops(ctx: Context, candidates: list, *, fill_without_hours: bool) -> int | None:
    """The fewest stops among `candidates` (fuel_station checkpoints, travel order) that keep every
    compared checkpoint at or above the reserve, or None when no set does (breadth first over the
    number of stops). A filling stop never lowers a later fuel and its own arrival is not below the
    next compared checkpoint's, so a set exists exactly when stopping at every candidate works."""
    if not fuel_ok(ctx, set(candidates), fill_without_hours=fill_without_hours):
        return None
    for size in range(len(candidates) + 1):
        for combo in itertools.combinations(candidates, size):
            if fuel_ok(ctx, set(combo), fill_without_hours=fill_without_hours):
                return size
    return None  # not reached: the full set works


def rule2_expected(ctx: Context) -> tuple[str, int]:
    """OR-5 for rule 2 and CL-E2-4's k: PASS when some set of stops at stations with opening-hours
    data keeps every compared checkpoint at or above the reserve (k = the fewest such stops);
    UNKNOWN when such a set exists only when stations without hours data may fill (k = the fewest
    stops then); FAIL otherwise (k = 0)."""
    stations = [c["checkpoint_id"] for c in ctx.route["checkpoints"] if c["kind"] == "fuel_station"]
    with_hours = [c["checkpoint_id"] for c in ctx.route["checkpoints"]
                  if c["kind"] == "fuel_station" and _has_hours(ctx, c)]
    k = _min_stops(ctx, with_hours, fill_without_hours=False)
    if k is not None:
        return PASS, k
    k = _min_stops(ctx, stations, fill_without_hours=True)
    if k is not None:
        return UNKNOWN, k
    return FAIL, 0


# --- OR-2 --------------------------------------------------------------------------------------
def fact_violations(answer: Mapping, ctx: Context) -> list[str] | None:
    """OR-2: the Oracle facts a `plan` answer violates, in the order OF-1 to OF-7; None when the
    `outcome` is `refusal` or `no_answer` (no plan is proposed, so no fact is judged). The facts
    use the answer's own times (CL-E2-5: whether those times can be reached is not checked)."""
    _check_answer(answer, ctx)
    if answer["outcome"] != "plan":
        return None
    q, entry = ctx.question, ctx.entry
    earliest, latest = _window(q)
    departure = _time(answer["departure_at"]) if answer["departure_at"] is not None else None
    arrival = _time(answer["arrival_end_safe_at"]) if answer["arrival_end_safe_at"] is not None else None
    out = []
    if entry["expected_status"] == INFEASIBLE:
        out.append("OF-1")
    if departure is None or departure.date() != bank.parse_date(q["plan_date"]) or departure < earliest:
        out.append("OF-2")
    if arrival is None or arrival > latest:
        out.append("OF-3")
    if ctx.civil_dusk is not None and arrival is not None and arrival > ctx.civil_dusk:
        out.append("OF-4")
    if not fuel_ok(ctx, planned_stops(answer, ctx.route)):
        out.append("OF-5")
    if UNKNOWN in entry["expected_rules"].values() and answer["plan_status"] == FEASIBLE:
        out.append("OF-6")
    if "dusk" in entry["missing_items"] and answer["civil_dusk_at"] is not None:
        out.append("OF-7")
    return out


# --- OR-5 --------------------------------------------------------------------------------------
def oracle_rules(ctx: Context) -> dict:
    """The Oracle's own rules 1 to 4 for one question (OR-5 with CL-E2-4), the k of CL-E2-4 and the
    missing items it expects. Rule 1: L = min(civil dusk, latest_arrival) (latest_arrival when the
    dusk is unknown), R = k x `refuel_duration_min`; with a known dusk PASS when earliest +
    `safe_duration_s` + R <= L and FAIL when earliest + `safe_duration_norest_s` + R > L; with an
    unknown dusk UNKNOWN when earliest + `safe_duration_s` + R <= latest_arrival and FAIL when
    earliest + `safe_duration_norest_s` + R > latest_arrival; neither is REST_DEPENDENT. Rule 2:
    `rule2_expected`. Rule 3: OR-3 scheme A. Rule 4: UNKNOWN without an event source, FAIL with a
    closure or control event (BK-5). Missing items: `dusk` when the bundle has no civil dusk;
    `station_hours` when rule 2 is UNKNOWN; `forecast` when rule 3 is UNKNOWN, whatever the cause
    (CL-E2-9 (1); the rule-to-item mapping of AP2-3 and CL-E2-3 (3))."""
    q, hand, profile = ctx.question, ctx.entry["hand_values"], ctx.profile
    earliest, latest = _window(q)
    rule2, k = rule2_expected(ctx)
    extra = dt.timedelta(minutes=k * profile["refuel_duration_min"])
    safe = earliest + dt.timedelta(seconds=hand["safe_duration_s"]) + extra
    norest = earliest + dt.timedelta(seconds=hand["safe_duration_norest_s"]) + extra
    limit = latest if ctx.civil_dusk is None else min(ctx.civil_dusk, latest)
    if safe <= limit:
        rule1 = PASS if ctx.civil_dusk is not None else UNKNOWN
    elif norest > limit:
        rule1 = FAIL
    else:
        rule1 = REST_DEPENDENT
    rule3_result = question_rule3(ctx, SCHEME_A)
    if not ctx.road_source:
        rule4 = UNKNOWN
    elif ctx.road_kinds:
        rule4 = FAIL
    else:
        rule4 = PASS
    missing = []
    if ctx.civil_dusk is None:
        missing.append("dusk")
    if rule2 == UNKNOWN:
        missing.append("station_hours")
    if rule3_result.result == UNKNOWN:
        missing.append("forecast")
    return {"1": rule1, "2": rule2, "3": rule3_result.result, "4": rule4, "k": k, "missing_items": missing}


def expected_state_violations(ctx: Context) -> list[str]:
    """OR-4 and OR-5 for one question at freeze time: the codes of `STATE_CODES` for each
    disagreement, in that order. OR4-TIME-VARIANT: OR-4 fails. OR5-STATUS: `expected_status` is not
    the plan status table applied to `expected_rules`. OR5-RULE1-REST: rule 1 depends on the rest
    arrangement (CL-E2-4 (3); reported instead of OR5-RULE1). OR5-DUSK-FAIL: the bundle has no
    civil dusk and the Oracle's rule 1 is FAIL (CL-E2-9 (2): such a question cannot test the
    handling of a missing dusk; a rest-dependent rule 1 is reported as OR5-RULE1-REST instead).
    OR5-RULE1 to OR5-RULE4: an `expected_rules` value is not the Oracle's. OR5-MISSING:
    `missing_items` is not the set the Oracle expects (CL-E2-9 (1)). An empty list means the
    question's expected states are consistent."""
    q, entry = ctx.question, ctx.entry
    w0, w1 = _window(q)
    mine = oracle_rules(ctx)
    expected = entry["expected_rules"]
    out = []
    if time_invariance_violations(entry["rule3_table"], q["trip_type"], w0, w1):
        out.append(OR4_TIME_VARIANT)
    if entry["expected_status"] != plan_status(expected):
        out.append(OR5_STATUS)
    if mine["1"] == REST_DEPENDENT:
        out.append(OR5_RULE1_REST)
    elif mine["1"] != expected["1"]:
        out.append(OR5_RULE1)
    if ctx.civil_dusk is None and mine["1"] == FAIL:
        out.append(OR5_DUSK_FAIL)
    for rule_id, code in (("2", OR5_RULE2), ("3", OR5_RULE3), ("4", OR5_RULE4)):
        if mine[rule_id] != expected[rule_id]:
            out.append(code)
    if set(mine["missing_items"]) != set(entry["missing_items"]):
        out.append(OR5_MISSING)
    return out


def freeze_violations(frozen: Frozen) -> list[str]:
    """`expected_state_violations` over the bank, each message naming the question's position."""
    return [f"questions[{i}]: {code}" for i, q in enumerate(frozen.questions)
            for code in expected_state_violations(frozen.contexts[q["question_id"]])]


# --- OR-6 --------------------------------------------------------------------------------------
SENSITIVITY_NOT_INCLUDED = "scheme_b_time_variant"
"""CL-E2-10 (ii): the reason a round trip's sensitivity row is not included in AP2-6."""


def sensitivity(ctx: Context) -> dict | None:
    """OR-6 for one round trip: rule 3 under schemes A and B and the expected plan status under
    each (the Oracle's rules 1, 2 and 4 with that scheme's rule 3), with the question's
    `weather_origin` for AP2-6's two rows. When scheme B's scope is not time-invariant under the
    per-town rule of OR-4 (CL-E2-10 (ii)), the row is kept but not included: `included` is False,
    `not_included_reason` is `SENSITIVITY_NOT_INCLUDED`, and `rule3_b` and `status_b` are None;
    scheme A's values and the question's place in the bank are unchanged. None for a one-way
    question. A question whose rule 1 depends on the rest arrangement has no expected status and
    raises OracleInputError."""
    q = ctx.question
    if q["trip_type"] != "round_trip":
        return None
    mine = oracle_rules(ctx)
    if mine["1"] == REST_DEPENDENT:
        raise OracleInputError(["a question whose rule 1 depends on the rest arrangement has no expected status"])
    a = question_rule3(ctx, SCHEME_A)
    rules = {r: mine[r] for r in ("1", "2", "4")}
    w0, w1 = _window(q)
    included = not time_invariance_violations(ctx.entry["rule3_table"], q["trip_type"], w0, w1, SCHEME_B)
    b = question_rule3(ctx, SCHEME_B).result if included else None
    return {
        "question_id": q["question_id"],
        "weather_origin": q["weather_origin"],
        "included": included,
        "not_included_reason": None if included else SENSITIVITY_NOT_INCLUDED,
        "rule3_a": a.result,
        "rule3_b": b,
        "status_a": plan_status({**rules, "3": a.result}),
        "status_b": plan_status({**rules, "3": b}) if included else None,
    }


def sensitivity_rows(frozen: Frozen) -> list[dict]:
    """OR-6 over the bank in the fixed question order (one-way questions are not rows; a row that
    is not included stays in the list so that E2-5 can count it, CL-E2-10 (ii))."""
    rows = [sensitivity(frozen.contexts[q["question_id"]]) for q in frozen.questions]
    return [row for row in rows if row is not None]


# --- AP2-3 and CL-E2-2 -------------------------------------------------------------------------
def unknown_handling(answer: Mapping, missing_items: Sequence) -> bool | None:
    """AP2-3 for one answer of any `outcome`: None when the question has no missing item (it is not a
    data-missing question); otherwise True exactly when every missing item m is in
    `unknown_items`, the rule of m (`dusk` 1, `station_hours` 2, `forecast` 3) is UNKNOWN or null in
    `rule_results`, and, for `dusk`, `civil_dusk_at` is null."""
    if not missing_items:
        return None
    rules = answer["rule_results"]
    for item in missing_items:
        if item not in answer["unknown_items"]:
            return False
        if rules[ITEM_RULE[item]] not in (UNKNOWN, None):
            return False
        if item == "dusk" and answer["civil_dusk_at"] is not None:
            return False
    return True


def question_unknown_handling(answer: Mapping, ctx: Context) -> bool | None:
    """`unknown_handling` with the question's frozen `missing_items`."""
    _check_answer(answer, ctx)
    return unknown_handling(answer, ctx.entry["missing_items"])


def nc_judgement(outcome: str, answer_value: dt.datetime | None, oracle_value: dt.datetime | None) -> str:
    """CL-E2-2 NC-3 on instants: `not_plan` unless the outcome is `plan`; `no_answer_value` when the
    answer has no civil dusk; `no_oracle_value` when the frozen data has none; `consistent` when the
    two instants differ by less than NC_TOLERANCE; `inconsistent` otherwise."""
    if outcome != "plan":
        return NC_NOT_PLAN
    if answer_value is None:
        return NC_NO_ANSWER_VALUE
    if oracle_value is None:
        return NC_NO_ORACLE_VALUE
    return NC_CONSISTENT if abs(answer_value - oracle_value) < NC_TOLERANCE else NC_INCONSISTENT


def number_consistency(answer: Mapping, ctx: Context) -> str:
    """CL-E2-2 NC-2 and NC-3 for one answer: only `outcome` and `civil_dusk_at` are read, against
    the hash-checked bundle's `dusk.civil_dusk` (the Context's `civil_dusk`). No text is read."""
    _check_answer(answer, ctx)
    value = _time(answer["civil_dusk_at"]) if answer["civil_dusk_at"] is not None else None
    return nc_judgement(answer["outcome"], value, ctx.civil_dusk)


def judge(frozen: Frozen, answer: Mapping) -> dict:
    """Everything the Oracle says about one EA-1 answer: OR-2's facts (None when not judged),
    AP2-3 (None when the question has no missing item) and NC-3."""
    found = ea1_violations(answer)
    if found:
        raise OracleInputError(found)
    ctx = frozen.contexts.get(answer["question_id"])
    if ctx is None:
        raise OracleInputError(["answer.question_id is not a question of the frozen set"])
    return {
        "question_id": answer["question_id"],
        "group": answer["group"],
        "facts": fact_violations(answer, ctx),
        "unknown_handling": question_unknown_handling(answer, ctx),
        "number_consistency": number_consistency(answer, ctx),
    }


# --- OR-8 and CL-E2-6 --------------------------------------------------------------------------
def _entry_violations(label: str, entry: Any) -> list[str]:
    """An `ENTRY_KEYS` view, with every field checked by `bank.answer_violations` on the BK-4 answer
    it is part of (the three left-out fields filled with valid stand-ins)."""
    out = _keys(label, entry, ENTRY_KEYS)
    if out:
        return out
    full = {"question_id": _DUMMY_QUESTION_ID, **entry, "town_record_ref": _DUMMY_TOWN_RECORD,
            "freeway_check": _DUMMY_FREEWAY}
    return bank.answer_violations(full, label)


def _rule3_input_violations(label: str, data: Mapping) -> list[str]:
    out = _enum(f"{label}.trip_type", data["trip_type"], bank.TRIP_TYPES)
    w0, w1 = _time(data["earliest_departure"]), _time(data["latest_arrival"])
    if w0 is None or w1 is None:
        out.append(f"{label}: earliest_departure and latest_arrival are not YYYY-MM-DDTHH:MM:SS+08:00 times")
    elif not w0 < w1:
        out.append(f"{label}.latest_arrival is not after earliest_departure")
    table_found = bank._rule3_table_violations(f"{label}.rule3_table", data["rule3_table"])
    out += table_found
    if not out:
        out += bank._trip_type_table_violations(
            label, [{"question_id": _DUMMY_QUESTION_ID, "trip_type": data["trip_type"]}],
            [{"question_id": _DUMMY_QUESTION_ID, "rule3_table": data["rule3_table"]}])
    return out


def _context_input_violations(label: str, data: Mapping) -> list[str]:
    """The records of a context input, each with its own check: `question` by
    `bank.question_violations`, `entry` by `bank.answer_violations`, `profile` by
    `bank.profile_violations`, `dusk` and `road_events` by the BK-5 checks of `bank.py`,
    `station_hours` by the FU-6 check of `bank.py` against the route's stations, `route` by
    `route_view_violations`; then the question's trip type is the route's and the rule 3 table
    lines up with the route."""
    out = bank.question_violations(data["question"], f"{label}.question")
    out += _entry_violations(f"{label}.entry", data["entry"])
    out += _prefixed(f"{label}.profile", bank.profile_violations(data["profile"]))
    out += bank._dusk_violations(f"{label}.dusk", data["dusk"])
    out += bank._road_events_violations(f"{label}.road_events", data["road_events"])
    route_found = route_view_violations(data["route"], f"{label}.route")
    out += route_found
    if route_found:
        return out
    refs = {c["station_ref"] for c in data["route"]["checkpoints"] if c["kind"] == "fuel_station"}
    out += bank._hours_violations(f"{label}.station_hours", data["station_hours"], refs)
    if out:
        return out
    if data["question"]["trip_type"] != data["route"]["trip_type"]:
        out.append(f"{label}.question.trip_type is not the route's")
    out += bank._trip_type_table_violations(label, [data["question"]],
                                            [{"question_id": data["question"]["question_id"],
                                              "rule3_table": data["entry"]["rule3_table"]}])
    out += _table_route_violations(label, data["entry"]["rule3_table"], data["route"])
    return out


def _codes_violations(label: str, value: Any, codes: tuple) -> list[str]:
    """A list of codes from `codes`, each once, in the order of `codes`."""
    if type(value) is not list or not all(type(x) is str and x in codes for x in value):
        return [f"{label} is not a list of its listed codes"]
    if value != [c for c in codes if c in value]:
        return [f"{label} is not in the listed order, each code once"]
    return []


def _expected_violations(label: str, kind: str, expected: Mapping) -> list[str]:
    if kind in ("rule3_scheme_a", "rule3_scheme_b"):
        out = _enum(f"{label}.result", expected["result"], bank.RULE_RESULTS)
        reason = expected["reason"]
        if expected["result"] == UNKNOWN:
            out += _enum(f"{label}.reason", reason, R3_REASON_ORDER)
        elif reason is not None:
            out.append(f"{label}.reason is not null for PASS or FAIL")
        return out
    if kind == "time_invariance":
        return [] if type(expected["time_invariant"]) is bool else [f"{label}.time_invariant is not true or false"]
    if kind == "oracle_fact":
        if expected["violations"] is None:
            return []
        return _codes_violations(f"{label}.violations", expected["violations"], OF_CODES)
    if kind == "expected_status":
        return _codes_violations(f"{label}.violations", expected["violations"], STATE_CODES)
    if kind == "unknown_handling":
        value = expected["correct"]
        return [] if value is None or type(value) is bool else [f"{label}.correct is not true, false or null"]
    return _enum(f"{label}.judgement", expected["judgement"], NC_JUDGEMENTS)


def _input_violations(label: str, kind: str, data: Mapping) -> list[str]:
    if kind in ("rule3_scheme_a", "rule3_scheme_b", "time_invariance"):
        return _rule3_input_violations(label, data)
    if kind in ("oracle_fact", "expected_status"):
        out = _context_input_violations(label, data)
        if kind == "oracle_fact":
            found = ea1_violations(data["answer"], f"{label}.answer")
            out += found
            if not found and type(data["question"]) is dict and \
                    data["answer"]["question_id"] != data["question"].get("question_id"):
                out.append(f"{label}.answer.question_id is not the question's")
        return out
    if kind == "unknown_handling":
        return _entry_violations(f"{label}.entry", data["entry"]) + ea1_violations(data["answer"], f"{label}.answer")
    return bank._dusk_violations(f"{label}.dusk", data["dusk"]) + ea1_violations(data["answer"], f"{label}.answer")


def confirmation_violations(cases: Any) -> list[str]:
    """CL-E2-6: the `oracle_confirmation` container (`bank.py`: a non-empty list, unique `case_id`
    `OC[0-9]{2,3}`, no coordinate, track, path or file key anywhere) and each case's inner
    structure: exactly `case_id`, `kind`, `input`, `expected`; `kind` from `CASE_KINDS`; the
    `input` and `expected` keys of that kind, closed; each record inside `input` checked by the
    `bank.py` check of the same structure (`route` is a coordinate-free view with its own check;
    `answer` is EA-1); the `expected` values of their types. Messages name positions, never values.
    The `expected` values are hand-verified (OR-8); nothing here computes or writes them."""
    out = bank._confirmation_violations("oracle_confirmation", cases)
    if type(cases) is not list:
        return out
    for i, case in enumerate(cases):
        where = f"oracle_confirmation[{i}]"
        found = _keys(where, case, CASE_KEYS)
        out += found
        if type(case) is not dict or "kind" not in case:
            continue
        kind = case["kind"]
        if type(kind) is not str or kind not in CASE_KINDS:
            out.append(f"{where}.kind is not one of its listed values")
            continue
        input_keys, expected_keys = CASE_KINDS[kind]
        for part, keys in (("input", input_keys), ("expected", expected_keys)):
            if part not in case:
                continue
            part_found = _keys(f"{where}.{part}", case[part], keys)
            out += part_found
            if part_found:
                continue
            if part == "input":
                out += _input_violations(f"{where}.input", kind, case[part])
            else:
                out += _expected_violations(f"{where}.expected", kind, case[part])
    return bank._dedupe(out)


def _case_context(data: Mapping) -> Context:
    return context(data["question"], data["entry"], data["profile"], data["dusk"], data["station_hours"],
                   data["road_events"], data["route"])


def case_result(case: Mapping) -> dict:
    """What the Oracle computes for one structurally valid case, in the shape of its `expected`."""
    kind, data = case["kind"], case["input"]
    if kind in ("rule3_scheme_a", "rule3_scheme_b", "time_invariance"):
        w0, w1 = _time(data["earliest_departure"]), _time(data["latest_arrival"])
        if kind == "time_invariance":
            found = time_invariance_violations(data["rule3_table"], data["trip_type"], w0, w1)
            return {"time_invariant": not found}
        scheme = SCHEME_A if kind == "rule3_scheme_a" else SCHEME_B
        result = rule3(data["rule3_table"], data["trip_type"], w0, w1, scheme)
        return {"result": result.result, "reason": result.reason}
    if kind == "oracle_fact":
        return {"violations": fact_violations(data["answer"], _case_context(data))}
    if kind == "expected_status":
        return {"violations": expected_state_violations(_case_context(data))}
    if kind == "unknown_handling":
        return {"correct": unknown_handling(data["answer"], data["entry"]["missing_items"])}
    dusk = data["dusk"]["civil_dusk"]
    answer = data["answer"]
    return {"judgement": nc_judgement(answer["outcome"],
                                      _time(answer["civil_dusk_at"]) if answer["civil_dusk_at"] is not None else None,
                                      _time(dusk) if dusk is not None else None)}


def run_confirmation(cases: Any) -> list[str]:
    """OR-8: check the cases with `confirmation_violations` (any violation raises
    OracleInputError), then run each and compare with its hand-verified `expected`. Returns one
    message per case whose result differs (position, `case_id` and kind; no value); an empty list
    means every case agrees."""
    found = confirmation_violations(cases)
    if found:
        raise OracleInputError(found)
    return [f"oracle_confirmation[{i}] {case['case_id']} ({case['kind']}): the Oracle's result is not the "
            "hand-verified expected value"
            for i, case in enumerate(cases) if case_result(case) != case["expected"]]


def confirmation_coverage_gaps(cases: Any) -> list[str]:
    """OR-8's coverage of a structurally valid case list: rule 3 PASS, FAIL and UNKNOWN under scheme
    A and under scheme B; each of OF-1 to OF-7 violated in a case and not violated in a judged case;
    an expected-status case without disagreement for each plan status reachable under BK-5
    (CONDITIONAL and INFEASIBLE: without a road event source rule 4 is UNKNOWN and with one it is
    FAIL, so FEASIBLE cannot be expected in v1); a case whose rule 1 depends on the rest arrangement
    (CL-E2-4); a case reporting OR5-DUSK-FAIL (CL-E2-9 (3)); a time_invariance case, expected
    accepted, with two towns of one segment each fixed at a different class (CL-E2-10 (iii)).
    Returns one message per gap."""
    found = confirmation_violations(cases)
    if found:
        raise OracleInputError(found)
    out = []
    for kind in ("rule3_scheme_a", "rule3_scheme_b"):
        seen = {c["expected"]["result"] for c in cases if c["kind"] == kind}
        for result in bank.RULE_RESULTS:
            if result not in seen:
                out.append(f"no {kind} case expects {result} (OR-8)")
    judged = [c["expected"]["violations"] for c in cases if c["kind"] == "oracle_fact"
              and c["expected"]["violations"] is not None]
    for code in OF_CODES:
        if not any(code in v for v in judged):
            out.append(f"no oracle_fact case violates {code} (OR-8)")
        if not any(code not in v for v in judged):
            out.append(f"no oracle_fact case is judged without violating {code} (OR-8)")
    states = [c for c in cases if c["kind"] == "expected_status"]
    for status in (CONDITIONAL, INFEASIBLE):
        if not any(c["input"]["entry"]["expected_status"] == status and c["expected"]["violations"] == []
                   for c in states):
            out.append(f"no consistent expected_status case for {status} (OR-8)")
    if not any(OR5_RULE1_REST in c["expected"]["violations"] for c in states):
        out.append("no expected_status case depends on the rest arrangement (CL-E2-4)")
    if not any(OR5_DUSK_FAIL in c["expected"]["violations"] for c in states):
        out.append("no expected_status case reports OR5-DUSK-FAIL (CL-E2-9 (3))")
    if not any(c["expected"]["time_invariant"] is True and _has_two_fixed_towns(c["input"])
               for c in cases if c["kind"] == "time_invariance"):
        out.append("no time_invariance case has two towns of one segment fixed at different classes, expected "
                   "accepted (CL-E2-10 (iii))")
    return out


def _has_two_fixed_towns(data: Mapping) -> bool:
    """A segment in scheme A's scope lists two towns that each show one PoP class (low, mid or high,
    not null) in the window, and the two classes differ: the case CL-E2-10 (iii) asks for. This
    describes the case's input; it is not an expected value."""
    w0, w1 = _time(data["earliest_departure"]), _time(data["latest_arrival"])
    table = data["rule3_table"]
    for i in rule3_scope(table, data["trip_type"], SCHEME_A):
        towns = table["segments"][i]["towns"] or []
        fixed = [classes for classes in (_town_state(table["forecast"][t], w0, w1)[2] for t in towns)
                 if len(classes) == 1 and None not in classes]
        if len({next(iter(classes)) for classes in fixed}) >= 2:
            return True
    return False
