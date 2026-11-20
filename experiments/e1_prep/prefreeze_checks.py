"""Checks before the E1 Lite freeze (W-PREP, decision-20261120-e1-freeze-preparation section 5).

    PYTHONPATH=src python experiments/e1_prep/prefreeze_checks.py roles \
        --trip-manifest <trip manifest> --designation <holdout designation>
    PYTHONPATH=src python experiments/e1_prep/prefreeze_checks.py greg \
        --derived <private derived segment table> --trip-manifest <trip manifest>
    PYTHONPATH=src python experiments/e1_prep/prefreeze_checks.py scope \
        --derived <private derived segment table> --trip-manifest <trip manifest>
    PYTHONPATH=src python experiments/e1_prep/prefreeze_checks.py align-roles \
        --trip-manifest <trip manifest> --designation <holdout designation> --out <new trip manifest>

Four subcommands, each defined by the decision record above:
- `roles` (section 5.1, R0, SPEC-E1 G-4): the trip manifest's roles against the CR-01 section 13
  designation: codes D1 to D3 and M1 to M4, then PASS or FAIL. It opens the two given files once
  each, in "rb", and no other path: nothing is listed and nothing else is stat-ed.
- `greg` (section 5.2, G-REG, SPEC-RESOLUTION-001 section 1.6): the leave-one-trip-out mean signed
  ride-time error of the stop-allowance model on the pace trips, from `pace.loo_folds`, against the
  +-10% limit (end points included). Fewer than 3 counted folds is INCONCLUSIVE and no mean is
  reported (SPEC-E1 AP-9). The limit was set after the 2026-11-15 trial; it is not an independent
  check.
- `scope` (section 5.3, AQ-1 option A): a descriptive, report-only summary per curvature category.
  It produces no exclusion rule and changes no computation. It is to be run only when the acceptor
  has adopted option A of Q-1.
- `align-roles` (section 5.5): only with authorisation (a'), when R0 failed on M2 alone. Writes a new
  trip manifest (create only, never overwriting) in which only `trip_role` differs.

What none of them does: open a GPX file (no GPX reader is imported), send a network request, or
write anything except the one new file of `align-roles`. Every path comes from the command line;
there is no default path. The expected real values (the holdout list hash, 16 / 4 / 1, k = 4,
min_segments = 30, the +-10% limit, at least 3 counted folds) are module constants; no command-line
option changes them. The core functions take expected values as keyword arguments only so that the
tests can use synthetic values.

Output: only the lines that the decision record lists (counts, SHA-256 values, codes, the verdict and
the aggregates); never a trip id, a file name, a path, a date or a per-trip or per-fold value. A
refusal is reported on standard error by its rule, without any value. Exit codes: 0 PASS (or done),
2 refused, 3 FAIL, 4 INCONCLUSIVE.

Running any subcommand on real data is reserved for the acceptor (RB-7; authorisations (a), (a'),
(b) of the decision record). Any number this produces from synthetic data is not an E1 Lite result.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

from moto_copilot.contracts import validate_derived_segments, validate_public_private_pair
from moto_copilot.contracts.freeze_manifest import HOLDOUT_RULE, holdout_list_sha256, parse_strict_json, rule_b_sha256
from moto_copilot.ingest.segments import IngestParams, to_public
from moto_copilot.pace.table import category_scheme, classify, loo_folds, tercile_thresholds, timed_rows

# --- the real expected values (decision-20261120-e1-freeze-preparation sections 5.1, 5.2) ----------
EXPECTED_HOLDOUT_SHA256 = "17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02"
EXPECTED_K = 4
EXPECTED_PACE_TRIPS = 16
EXPECTED_HOLDOUT_TRIPS = 4
EXPECTED_EXCLUDED_TRIPS = 1
MIN_SEGMENTS = 30         # SPEC-E1 AP-4; not a parameter
GREG_LIMIT_PCT = 10       # SPEC-RESOLUTION-001 section 1.6, end points included
MIN_COUNTED_FOLDS = 3     # SPEC-E1 AP-9: fewer counted folds, no conclusion

PACE = "pace"
HOLDOUT = "holdout"
EXCLUDED = "excluded"     # the trip_role align-roles gives the excluded trip (section 5.5)
INCLUDED = "included"
PROVISIONAL = "provisional"
DESIGNATION_KEYS = frozenset({"rule", "k", "holdout", "pace", "excluded_pending_ruling", "holdout_sha256"})
CODES = ("D1", "D2", "D3", "M1", "M2", "M3", "M4")
ALIGN_REQUIRED = ("D1", "D2", "D3", "M1")

ROLES_LABEL = "R0 trip role check (SPEC-E1 G-4); metadata only; not an E1 Lite result"
GREG_LABEL = ("G-REG stop-allowance regression check (SPEC-RESOLUTION-001 §1.6) on pace trips only; "
              "not an E1 Lite result; the ±10% limit was set after the 2026-11-15 trial and is not an "
              "independent check")
SCOPE_LABEL = ("AQ-1 data-range check, option A of decision-20261120-e1-freeze-preparation: descriptive, "
               "report-only, produces no exclusion rule; not an E1 Lite result")

EXIT_PASS, EXIT_REFUSED, EXIT_FAIL, EXIT_INCONCLUSIVE = 0, 2, 3, 4


class Refused(Exception):
    """The input was refused before any verdict. `reason` names the rule; the message never carries
    a trip id, a path, a file name or an input value."""

    def __init__(self, reason: str, message: str):
        super().__init__(f"refused ({reason}): {message}")
        self.reason = reason


# --- reading ----------------------------------------------------------------------------------
def _read_once(path, what: str) -> tuple[bytes, object]:
    """Open `path` once in "rb", read it whole, parse it with the strict JSON parser of E1-2.
    Nothing else is done to the path (no stat, no listing)."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError:
        raise Refused("input_unreadable", f"the {what} cannot be opened or read") from None
    try:
        return data, parse_strict_json(data)
    except ValueError:
        raise Refused("input_not_strict_json", f"the {what} is not strict UTF-8 JSON (duplicate key, "
                      f"non-finite number or not JSON)") from None


def _nonempty_string(value) -> bool:
    return isinstance(value, str) and value != ""


def _roles_manifest_entries(parsed) -> list[dict]:
    """Section 5.1 shape: an object with `trips`, a list of objects whose trip_id, trip_role and
    inventory_status are non-empty strings (role_status may be present or not)."""
    trips = parsed.get("trips") if isinstance(parsed, dict) else None
    if not isinstance(trips, list) or not all(isinstance(entry, dict) for entry in trips):
        raise Refused("trip_manifest_shape", "the trip manifest is not an object with a list of trip objects")
    for entry in trips:
        if not all(_nonempty_string(entry.get(key)) for key in ("trip_id", "trip_role", "inventory_status")):
            raise Refused("trip_manifest_shape", "a trip manifest entry has no non-empty trip_id, trip_role or "
                          "inventory_status string")
    return trips


def _designation(parsed) -> dict:
    """Section 5.1 shape: exactly the six keys of designate_holdout.py; three lists of strings; k an integer."""
    if not isinstance(parsed, dict) or set(parsed) != DESIGNATION_KEYS:
        raise Refused("designation_shape", "the holdout designation is not an object with exactly the keys rule, k, "
                      "holdout, pace, excluded_pending_ruling and holdout_sha256")
    for key in ("holdout", "pace", "excluded_pending_ruling"):
        value = parsed[key]
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise Refused("designation_shape", f"{key} of the holdout designation is not a list of strings")
    if not isinstance(parsed["k"], int) or isinstance(parsed["k"], bool):
        raise Refused("designation_shape", "k of the holdout designation is not an integer")
    return parsed


def _list_hash(trip_ids: list[str]) -> str | None:
    try:
        return holdout_list_sha256(trip_ids)
    except ValueError:  # a duplicate or a "," in a trip id: not one list
        return None


# --- roles (section 5.1) ----------------------------------------------------------------------
@dataclass(frozen=True)
class RolesResult:
    manifest_entries: int
    pace: int
    holdout: int
    other_role: int
    provisional: int
    k: int
    manifest_holdout_sha256: str | None
    trip_manifest_sha256: str
    designation_sha256: str
    codes: dict

    @property
    def passed(self) -> bool:
        return all(self.codes.values())


def _roles_codes(entries: list[dict], designation: dict, *, expected_holdout_sha256: str, expected_k: int,
                 expected_pace: int, expected_holdout: int, expected_excluded: int) -> tuple[dict, str | None]:
    """Every code is computed and reported on its own (section 5.1). Returns (codes, the manifest's
    holdout list hash or None)."""
    holdout, pace, excluded = designation["holdout"], designation["pace"], designation["excluded_pending_ruling"]
    holdout_set, pace_set, excluded_set = set(holdout), set(pace), set(excluded)
    codes = {}
    codes["D1"] = designation["rule"] == HOLDOUT_RULE
    codes["D2"] = (designation["k"] == expected_k
                   and len(holdout) == expected_holdout and len(pace) == expected_pace
                   and len(excluded) == expected_excluded
                   and all(len(set(items)) == len(items) for items in (holdout, pace, excluded))
                   and not (holdout_set & pace_set) and not (holdout_set & excluded_set)
                   and not (pace_set & excluded_set))
    designation_hash = _list_hash(holdout)
    codes["D3"] = (designation_hash is not None and designation["holdout_sha256"] == designation_hash
                   and designation_hash == expected_holdout_sha256)

    ids = [entry["trip_id"] for entry in entries]
    codes["M1"] = len(set(ids)) == len(ids) and set(ids) == holdout_set | pace_set | excluded_set
    by_id: dict[str, list[dict]] = {}
    for entry in entries:
        by_id.setdefault(entry["trip_id"], []).append(entry)
    manifest_pace = {entry["trip_id"] for entry in entries if entry["trip_role"] == PACE}
    manifest_holdout_ids = [entry["trip_id"] for entry in entries if entry["trip_role"] == HOLDOUT]
    codes["M2"] = (manifest_pace == pace_set and set(manifest_holdout_ids) == holdout_set
                   and all(entry["trip_role"] not in (PACE, HOLDOUT)
                           for trip_id in excluded_set for entry in by_id.get(trip_id, [])))
    codes["M3"] = (all(trip_id in by_id and all(entry["inventory_status"] == INCLUDED for entry in by_id[trip_id])
                       for trip_id in pace_set | holdout_set)
                   and all(entry["inventory_status"] != INCLUDED
                           for trip_id in excluded_set for entry in by_id.get(trip_id, [])))
    manifest_hash = _list_hash(manifest_holdout_ids)
    codes["M4"] = manifest_hash is not None and manifest_hash == expected_holdout_sha256
    return codes, manifest_hash


def _load_roles_inputs(trip_manifest_path, designation_path):
    manifest_bytes, manifest = _read_once(trip_manifest_path, "trip manifest")
    entries = _roles_manifest_entries(manifest)
    designation_bytes, designation = _read_once(designation_path, "holdout designation")
    return manifest, entries, manifest_bytes, _designation(designation), designation_bytes


def check_roles(trip_manifest_path, designation_path, *, expected_holdout_sha256: str = EXPECTED_HOLDOUT_SHA256,
                expected_k: int = EXPECTED_K, expected_pace: int = EXPECTED_PACE_TRIPS,
                expected_holdout: int = EXPECTED_HOLDOUT_TRIPS,
                expected_excluded: int = EXPECTED_EXCLUDED_TRIPS) -> RolesResult:
    """R0. Raises Refused when an input has another shape; otherwise every code is reported."""
    _, entries, manifest_bytes, designation, designation_bytes = _load_roles_inputs(trip_manifest_path,
                                                                                   designation_path)
    codes, manifest_hash = _roles_codes(entries, designation, expected_holdout_sha256=expected_holdout_sha256,
                                        expected_k=expected_k, expected_pace=expected_pace,
                                        expected_holdout=expected_holdout, expected_excluded=expected_excluded)
    roles = [entry["trip_role"] for entry in entries]
    return RolesResult(
        manifest_entries=len(entries), pace=roles.count(PACE), holdout=roles.count(HOLDOUT),
        other_role=sum(1 for role in roles if role not in (PACE, HOLDOUT)),
        provisional=sum(1 for entry in entries
                        if entry["trip_role"] in (PACE, HOLDOUT) and entry.get("role_status") == PROVISIONAL),
        k=designation["k"], manifest_holdout_sha256=manifest_hash,
        trip_manifest_sha256=rule_b_sha256(manifest_bytes), designation_sha256=rule_b_sha256(designation_bytes),
        codes=codes)


def roles_lines(result: RolesResult) -> list[str]:
    lines = [ROLES_LABEL,
             f"manifest entries: {result.manifest_entries}",
             f"pace: {result.pace}",
             f"holdout: {result.holdout}",
             f"other role: {result.other_role}",
             f"provisional role_status: {result.provisional}",
             f"k: {result.k}",
             f"holdout list sha256 (trip manifest): {result.manifest_holdout_sha256 or 'not computable'}",
             f"trip manifest sha256 (rule B): {result.trip_manifest_sha256}",
             f"holdout designation sha256 (rule B): {result.designation_sha256}"]
    lines += [f"{code}: {'OK' if result.codes[code] else 'FAIL'}" for code in CODES]
    lines.append(f"verdict: {'PASS' if result.passed else 'FAIL'}")
    return lines


# --- align-roles (section 5.5) ----------------------------------------------------------------
@dataclass(frozen=True)
class AlignResult:
    entries: int
    pace: int
    holdout: int
    excluded: int
    changed: int
    sha256: str


def align_roles(trip_manifest_path, designation_path, out_path, *,
                expected_holdout_sha256: str = EXPECTED_HOLDOUT_SHA256, expected_k: int = EXPECTED_K,
                expected_pace: int = EXPECTED_PACE_TRIPS, expected_holdout: int = EXPECTED_HOLDOUT_TRIPS,
                expected_excluded: int = EXPECTED_EXCLUDED_TRIPS) -> AlignResult:
    """Write a new trip manifest, create only, in which only trip_role differs: the designation's
    pace trips "pace", its holdout trips "holdout", its excluded trip "excluded". Refused (nothing
    written) unless D1 to D3 and M1 are OK, and when `out_path` exists or its folder does not."""
    manifest, entries, _, designation, _ = _load_roles_inputs(trip_manifest_path, designation_path)
    codes, _ = _roles_codes(entries, designation, expected_holdout_sha256=expected_holdout_sha256,
                            expected_k=expected_k, expected_pace=expected_pace, expected_holdout=expected_holdout,
                            expected_excluded=expected_excluded)
    failed = [code for code in ALIGN_REQUIRED if not codes[code]]
    if failed:
        raise Refused("not_alignable", f"{', '.join(failed)} not OK; the trip manifest is not aligned")
    role_of = {trip_id: PACE for trip_id in designation["pace"]}
    role_of.update({trip_id: HOLDOUT for trip_id in designation["holdout"]})
    role_of.update({trip_id: EXCLUDED for trip_id in designation["excluded_pending_ruling"]})
    aligned = copy.deepcopy(manifest)
    changed = 0
    for entry in aligned["trips"]:
        new_role = role_of[entry["trip_id"]]  # M1: every entry is in the designation
        changed += entry["trip_role"] != new_role
        entry["trip_role"] = new_role
    data = (json.dumps(aligned, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    try:
        with open(out_path, "xb") as handle:  # "x": an existing file is never touched
            handle.write(data)
    except FileExistsError:
        raise Refused("output_exists", "the output file already exists; it is not overwritten") from None
    except OSError:
        raise Refused("output_unwritable", "the output file cannot be created (its folder must exist)") from None
    roles = [entry["trip_role"] for entry in aligned["trips"]]
    return AlignResult(len(roles), roles.count(PACE), roles.count(HOLDOUT), roles.count(EXCLUDED), changed,
                       rule_b_sha256(data))


def align_lines(result: AlignResult) -> list[str]:
    return [f"entries: {result.entries}",
            f"pace: {result.pace}",
            f"holdout: {result.holdout}",
            f"excluded: {result.excluded}",
            f"trip_role changed: {result.changed}",
            f"aligned trip manifest sha256 (rule B): {result.sha256}"]


# --- greg and scope inputs (section 5.2 items 1 and 2) ------------------------------------------
def _pace_ids(parsed) -> set[str]:
    """Only trip_id and trip_role are read, as freeze.py's `_trip_roles` does."""
    trips = parsed.get("trips") if isinstance(parsed, dict) else None
    if not isinstance(trips, list):
        raise Refused("trip_manifest_shape", "the trip manifest is not an object with a list of trips")
    roles: dict[str, list[str]] = {}
    for trip in trips:
        if not (isinstance(trip, dict) and _nonempty_string(trip.get("trip_id"))
                and _nonempty_string(trip.get("trip_role"))):
            raise Refused("trip_manifest_shape", "a trip manifest entry has no non-empty trip_id or trip_role string")
        roles.setdefault(trip["trip_id"], []).append(trip["trip_role"])
    if any(len(found) > 1 for found in roles.values()):
        raise Refused("trip_manifest_shape", "the trip manifest lists a trip more than once")
    return {trip_id for trip_id, found in roles.items() if found == [PACE]}


def _private_rows(parsed) -> list[dict]:
    if not isinstance(parsed, dict) or set(parsed) != {"derived_segments"}:
        raise Refused("derived_shape", "the derived segment table is not an object with exactly the key "
                      "derived_segments")
    rows = parsed["derived_segments"]
    if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
        raise Refused("derived_shape", "derived_segments is not a non-empty list of objects")
    return rows


@dataclass(frozen=True)
class _Inputs:
    public: list
    pace_ids: list
    derived_sha256: str
    trip_manifest_sha256: str


def _load_rows(derived_path, trip_manifest_path, expected_pace_trips: int) -> _Inputs:
    """The checks before any computation; the same conditions as freeze.py's `_check_rows`, so that
    G-REG and AQ-1 look at the very rows the research pace table is built from."""
    derived_bytes, derived = _read_once(derived_path, "derived segment table")
    private = _private_rows(derived)
    manifest_bytes, manifest = _read_once(trip_manifest_path, "trip manifest")
    pace_ids = _pace_ids(manifest)
    if any(row.get("trip_role") != PACE for row in private):
        raise Refused("non_pace_row", "the derived segment table has a row that is not pace")
    if {row.get("trip_id") for row in private} != pace_ids:
        raise Refused("trip_set_mismatch", "the derived segment table's trips are not the trip manifest's pace trips")
    if len(pace_ids) != expected_pace_trips:
        raise Refused("pace_trip_count", "the number of pace trips is not the expected one")
    try:
        violations = validate_derived_segments(private, "private")
        public = to_public(private)
        violations += validate_derived_segments(public, "public")
        violations += validate_public_private_pair(public, private)
    except (TypeError, ValueError, KeyError, AttributeError, OverflowError, RecursionError):
        raise Refused("contract_violation", "contract 1 could not be checked on the input values") from None
    if violations:
        raise Refused("contract_violation", f"the derived segment table breaks contract 1 ({len(violations)} "
                      f"violation(s))")
    if {row.get("ingest_version") for row in public} != {IngestParams().ingest_version}:
        raise Refused("ingest_version", "the rows' ingest_version is not the one of IngestParams()")
    return _Inputs(public, sorted(pace_ids), rule_b_sha256(derived_bytes), rule_b_sha256(manifest_bytes))


# --- greg (section 5.2) -----------------------------------------------------------------------
@dataclass(frozen=True)
class GregResult:
    trips: int
    counted_folds: int
    mean_signed_error_pct: float | None  # None when fewer than MIN_COUNTED_FOLDS folds are counted
    verdict: str                         # PASS, FAIL or INCONCLUSIVE
    derived_sha256: str
    trip_manifest_sha256: str


def check_greg(derived_path, trip_manifest_path, *, expected_pace_trips: int = EXPECTED_PACE_TRIPS) -> GregResult:
    """G-REG. e_i = 1 / (1 + r_i) - 1 = (predicted - actual) / actual for each counted fold of
    `pace.loo_folds` (min_segments 30); m = 100 x mean(e_i). PASS when -10 <= m <= 10 (unrounded)."""
    inputs = _load_rows(derived_path, trip_manifest_path, expected_pace_trips)
    try:
        folds = loo_folds(inputs.public, inputs.pace_ids, min_segments=MIN_SEGMENTS)
    except ValueError:
        raise Refused("pace_rows", "the leave-one-trip-out folds cannot be computed from these rows") from None
    residuals = [fold["r"] for fold in folds if fold["counted"]]
    if any(not (isinstance(r, (int, float)) and math.isfinite(r) and r > -1) for r in residuals):
        raise Refused("pace_rows", "a counted fold has no finite ride-time ratio")
    if len(residuals) < MIN_COUNTED_FOLDS:
        mean, verdict = None, "INCONCLUSIVE"
    else:
        mean = 100 * statistics.fmean(1 / (1 + r) - 1 for r in residuals)
        verdict = "PASS" if -GREG_LIMIT_PCT <= mean <= GREG_LIMIT_PCT else "FAIL"
    return GregResult(len(inputs.pace_ids), len(residuals), mean, verdict, inputs.derived_sha256,
                      inputs.trip_manifest_sha256)


def greg_lines(result: GregResult) -> list[str]:
    if result.mean_signed_error_pct is None:
        mean = f"not reported (fewer than {MIN_COUNTED_FOLDS} counted folds)"
    else:
        mean = f"{result.mean_signed_error_pct:+.1f}%"
    return [GREG_LABEL,
            f"trips: {result.trips}",
            f"counted folds: {result.counted_folds}",
            f"mean signed ride-time error: {mean}",
            f"limit: ±{GREG_LIMIT_PCT}%",
            f"verdict: {result.verdict}",
            f"derived segment table sha256 (rule B): {result.derived_sha256}",
            f"trip manifest sha256 (rule B): {result.trip_manifest_sha256}"]


# --- scope (section 5.3, option A) ------------------------------------------------------------
@dataclass(frozen=True)
class CategorySummary:
    category: str
    segments: int
    trips: int
    counts_only: bool
    length_share_pct: float | None
    speed_median_kmh: float | None
    speed_q1_kmh: float | None
    speed_q3_kmh: float | None


@dataclass(frozen=True)
class ScopeResult:
    category_scheme: str
    categories: tuple


def check_scope(derived_path, trip_manifest_path, *, expected_pace_trips: int = EXPECTED_PACE_TRIPS) -> ScopeResult:
    """AQ-1 option A: per category of the tercile thresholds of the timed rows (the research pace
    table's category_scheme), the segment count, the trips with a segment, the share of the timed
    length and the moving speed's median, Q1 and Q3. A category with fewer than 3 trips or fewer than
    2 segments gets the two counts only. Descriptive; no exclusion rule."""
    inputs = _load_rows(derived_path, trip_manifest_path, expected_pace_trips)
    try:
        timed = timed_rows(inputs.public, inputs.pace_ids)
        c1_max, c2_max = tercile_thresholds([row["curvature_deg_per_km"] for row in timed])
    except ValueError:
        raise Refused("pace_rows", "the category thresholds cannot be computed from these rows") from None
    total_length = sum(row["length_m"] for row in timed)
    grouped: dict[str, list[dict]] = {"C1": [], "C2": [], "C3": []}
    for row in timed:
        grouped[classify(row["curvature_deg_per_km"], c1_max, c2_max)].append(row)
    summaries = []
    for category, rows in grouped.items():
        trips = len({row["trip_id"] for row in rows})
        if trips < 3 or len(rows) < 2:
            summaries.append(CategorySummary(category, len(rows), trips, True, None, None, None, None))
            continue
        speeds = [row["length_m"] / row["moving_time_s"] * 3.6 for row in rows]
        q1, _, q3 = statistics.quantiles(speeds, n=4, method="inclusive")
        summaries.append(CategorySummary(category, len(rows), trips, False,
                                         100 * sum(row["length_m"] for row in rows) / total_length,
                                         statistics.median(speeds), q1, q3))
    return ScopeResult(category_scheme(c1_max, c2_max), tuple(summaries))


def scope_lines(result: ScopeResult) -> list[str]:
    lines = [SCOPE_LABEL, f"category_scheme: {result.category_scheme}"]
    for s in result.categories:
        if s.counts_only:
            lines.append(f"{s.category}: segments {s.segments}, trips {s.trips} "
                         f"(fewer than 3 trips or fewer than 2 segments: counts only)")
        else:
            lines.append(f"{s.category}: segments {s.segments}, trips {s.trips}, "
                         f"length share {s.length_share_pct:.1f}%, moving speed km/h median "
                         f"{s.speed_median_kmh:.1f}, Q1 {s.speed_q1_kmh:.1f}, Q3 {s.speed_q3_kmh:.1f}")
    return lines


# --- command line -----------------------------------------------------------------------------
PROG = "prefreeze_checks.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (the pattern of
    experiments/e1_lite/freeze.py). It prints only the option name and the kind of problem, never a
    value, an unknown argument's text or a path, and exits with status 2."""

    def error(self, message: str):
        self.exit(EXIT_REFUSED, f"refused (invalid_arguments): {_safe_argument_error(self, message)}\n")


def _known_options(parser: argparse.ArgumentParser) -> set[str]:
    return {option for action in parser._actions for option in action.option_strings}


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    known = _known_options(parser)
    match = _ARGUMENT_ERROR.fullmatch(message)
    if match and all(name in known for name in match.group(1).split("/")):
        return f"argument {match.group(1)}: missing, invalid or conflicting value (value not shown)"
    if message.startswith(_REQUIRED_ERROR):
        names = message[len(_REQUIRED_ERROR):].split(", ")
        if all(name in known for name in names):
            return f"{_REQUIRED_ERROR}{', '.join(names)}"
    return "unrecognized, missing or extra arguments (not shown); see --help"


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="Checks before the E1 Lite freeze (W-PREP). Not an E1 Lite result.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_SafeArgumentParser)
    roles = commands.add_parser("roles", allow_abbrev=False, help="R0: trip roles against the holdout designation")
    roles.add_argument("--trip-manifest", type=Path, required=True)
    roles.add_argument("--designation", type=Path, required=True)
    for name, text in (("greg", "G-REG: stop-allowance regression check"),
                       ("scope", "AQ-1 option A: descriptive data-range check")):
        command = commands.add_parser(name, allow_abbrev=False, help=text)
        command.add_argument("--derived", type=Path, required=True)
        command.add_argument("--trip-manifest", type=Path, required=True)
    align = commands.add_parser("align-roles", allow_abbrev=False, help="only under authorisation (a')")
    align.add_argument("--trip-manifest", type=Path, required=True)
    align.add_argument("--designation", type=Path, required=True)
    align.add_argument("--out", type=Path, required=True, help="new trip manifest, created only if it does not exist")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.command == "roles":
            result = check_roles(args.trip_manifest, args.designation)
            lines, code = roles_lines(result), EXIT_PASS if result.passed else EXIT_FAIL
        elif args.command == "greg":
            result = check_greg(args.derived, args.trip_manifest)
            lines = greg_lines(result)
            code = {"PASS": EXIT_PASS, "FAIL": EXIT_FAIL, "INCONCLUSIVE": EXIT_INCONCLUSIVE}[result.verdict]
        elif args.command == "scope":
            lines, code = scope_lines(check_scope(args.derived, args.trip_manifest)), EXIT_PASS
        else:
            lines, code = align_lines(align_roles(args.trip_manifest, args.designation, args.out)), EXIT_PASS
    except Refused as error:  # messages carry no value, path or trip id
        print(error, file=sys.stderr)
        return EXIT_REFUSED
    except Exception as error:  # anything else: the type only, its message may hold a path or a value
        print(f"refused (unexpected_error): {type(error).__name__}", file=sys.stderr)
        return EXIT_REFUSED
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
