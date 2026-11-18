"""E1 Lite comparisons and metrics (SPEC-E1 E1-4, Issue #20).

Pure functions on rows of the derived segment table (contract 1) and a research pace table
(contract 3) that are already in memory: nothing here opens a file, reads a GPX or uses the
network. The analysis rules are SPEC-E1 AP-3 to AP-7, AP-9 and AP-10
(`docs/governance/records/decisions/derivation-spec-e1.md`, transcribed in
`experiments/e1_lite/ANALYSIS_PLAN.md`):

- Timed segments (AP-3, CL-E1-8) are the rows `pace.timed_rows` takes without an error; the
  holdout trips use the same condition with `trip_role = holdout`. Suspect, invalid and
  unclassified rows leave the prediction and the actual time alike; nothing is filled in or scaled
  up. An eligible row (quality ok, seg_category set) without curvature is outside E1's input
  domain and is an error, as in `pace.timed_rows`.
- M1 (AP-4, AP-5) is the product's pace table: each leave-one-trip-out fold is the table that
  `pace.build_pace_table` builds from the other trips (thresholds recomputed per fold), and a fold
  is counted exactly when `pace.loo_folds` counts it. The fold's table is built whenever the other
  trips have a timed segment, also when the left-out trip has none. Holdout trips use the frozen
  research pace table, its thresholds restored from `category_scheme`.
- B0, B1 and the reference row R (AP-5) come from the timed segments of the same training trips.
- Every model is compared on the same trips: the trips M1 could predict (AP-6). The others are
  "not compared", with the reason.
- A report cell with fewer than three trips carries only its trip count (AP-9).
- The conservative-estimate count (AP-7, CL-E1-9) is descriptive. It is not a percentile and
  carries no coverage guarantee. Its mark and note follow the research pace table's margin_basis:
  only on the pace trips with margin_basis loo_rule does the count follow from how the coefficient
  was built (and the pace-trip comparison must then be that table's own leave-one-trip-out); with
  margin_basis default the coefficient is the preset value, not computed from any data.
- H1 (AP-10) is judged only on the pace trips' leave-one-trip-out, moving time, C2+C3.

Any number computed here from synthetic inputs is not an E1 Lite result.
"""
from __future__ import annotations

import datetime as dt
import math
import re
import statistics

from moto_copilot.contracts import validate_pace_table
from moto_copilot.pace import (build_pace_table, category_scheme, classify, loo_folds, margin_from_residuals,
                               timed_rows)

CATEGORIES = ("C1", "C2", "C3")
# AP-6: the five groups. A trip belongs to a group when it has at least one timed segment in it.
GROUPS = {
    "all": ("C1", "C2", "C3"),
    "C1": ("C1",),
    "C2+C3": ("C2", "C3"),
    "C2": ("C2",),
    "C3": ("C3",),
}
# AP-5, AP-6: moving time is M1 against B0; ride time is M1 against B1, with R listed beside.
COMPARISONS = {
    "moving": ("actual_moving_s", (("m1", "m1_moving_s"), ("b0", "b0_s"))),
    "ride": ("actual_ride_s", (("m1", "m1_ride_s"), ("b1", "b1_s"), ("r", "r_s"))),
}
FAMILIARITY_LABELS = ("familiar", "unfamiliar")
DATASETS = ("pace_loo", "holdout")
MIN_TRIPS = 3  # AP-9

H1_SUPPORTED = "supported"
H1_NOT_SUPPORTED = "not_supported"
H1_INSUFFICIENT = "insufficient_trips"

REASON_NO_TIMED = "no_timed_segments"
REASON_NO_TRAINING = "no_training_segments"
REASON_NO_PACE = "category_without_pace"

_SCHEME = re.compile(r"curv-tercile-([0-9]+)-([0-9]+)")
_RESEARCH_VERSION = re.compile(r"research-[0-9]{2,}")
# A fold's table only lives in memory; its version label and build time are never output.
_FOLD_VERSION = "e1-loo-fold"
_FOLD_BUILT_AT = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)

MARGIN_BASES = ("loo_rule", "default")  # contract 3
# AP-7 notes, CL-E1-9 section 3.4 (text of decision-20261119-issue20-qda2-escalated R-20-7).
AP7_NOTE_PACE_LOO_RULE = (
    "The research pace table's margin_basis is loo_rule: its margin coefficient was computed by the margin "
    "rule from the leave-one-trip-out ride-time residuals of these same pace trips, so this count follows "
    "from how the coefficient was built (AP-7, CL-E1-9) and is not an independent check. The rule takes the "
    "smallest multiple of 0.05, at least 0.05, for which all but at most two of those trips are within; a "
    "trip whose residual sits on the coefficient, within the rule's rounding guard or floating-point error, "
    "can fall on either side, so the count is not guaranteed to leave at most two trips outside. "
    "Descriptive only; not a percentile, no coverage guarantee.")
AP7_NOTE_PACE_DEFAULT = (
    "The research pace table's margin_basis is default: fewer than eight leave-one-trip-out folds were "
    "counted, so the margin coefficient is the preset default value and was not computed from these trips' "
    "residuals or from any data. This count does not follow from how the coefficient was built, and nothing "
    "bounds the number of trips outside (AP-7, CL-E1-9). It is not an independent check either: the pace "
    "trips' numbers are development numbers. Descriptive only; not a percentile, no coverage guarantee.")
AP7_NOTE_HOLDOUT = "Descriptive only (AP-7); not a percentile, no coverage guarantee."
H1_NOTE = ("Development numbers, not a prior prediction: check C2 previewed these pace trips, and the "
           "stop allowance and the ingest fixes were based on them; the holdout trips were contaminated "
           "in the M1 Spike. Holdout results are descriptive and do not judge H1 (AP-10).")


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --- training-set quantities (AP-5) ----------------------------------------------
def _baselines(training: list[dict]) -> dict:
    """v0, v1 and rho of one training set of timed segments (m/s, m/s, ratio).

    v0: unweighted median of length_m / moving_time_s over all timed segments, no categories and no
    min_segments. v1: sum length_m / sum (moving_time_s + short_stop_time_s). rho: sum
    short_stop_time_s / sum moving_time_s."""
    moving = sum(r["moving_time_s"] for r in training)
    short = sum(r["short_stop_time_s"] for r in training)
    length = sum(r["length_m"] for r in training)
    return {
        "v0_mps": statistics.median(r["length_m"] / r["moving_time_s"] for r in training),
        "v1_mps": length / (moving + short),
        "rho": short / moving,
    }


def _pace_of(categories: list[dict]) -> dict[str, dict]:
    return {rec["seg_category"]: {"speed_kmh": rec["speed_kmh"], "stop_ratio": rec["stop_ratio"]}
            for rec in categories}


def _group_values(segs: list[dict], cats: list[str], pace: dict[str, dict], base: dict) -> dict[str, dict]:
    """Predictions and actual times per group for one trip whose categories all have a pace.

    M1 moving = sum length / speed(c); M1 ride = sum length / speed(c) x (1 + stop_ratio(c)), with
    speed the pace table's speed_kmh (two decimals) in m/s. B0 = sum length / v0; B1 = sum length / v1;
    R = sum length / v0 x (1 + rho). Only the group's own segments are summed."""
    out = {}
    for group, members in GROUPS.items():
        chosen = [(r, c) for r, c in zip(segs, cats) if c in members]
        if not chosen:
            continue
        length = sum(r["length_m"] for r, _ in chosen)
        m1_moving = sum(r["length_m"] / (pace[c]["speed_kmh"] / 3.6) for r, c in chosen)
        # Same expression and order as pace.loo_folds, so the ride residual matches its r.
        m1_ride = sum(r["length_m"] / (pace[c]["speed_kmh"] / 3.6) * (1 + pace[c]["stop_ratio"]) for r, c in chosen)
        out[group] = {
            "n_segments": len(chosen),
            "actual_moving_s": sum(r["moving_time_s"] for r, _ in chosen),
            "actual_ride_s": sum(r["moving_time_s"] + r["short_stop_time_s"] for r, _ in chosen),
            "m1_moving_s": m1_moving,
            "m1_ride_s": m1_ride,
            "b0_s": length / base["v0_mps"],
            "b1_s": length / base["v1_mps"],
            "r_s": length / base["v0_mps"] * (1 + base["rho"]),
        }
    return out


def _trip_record(trip_id: str, all_rows: list[dict], held: list[dict]) -> dict:
    """The parts of a trip record that do not depend on a model: segment counts and the share of
    the trimmed length (sum of length_m over all the trip's rows) that is not timed (AP-3)."""
    for row in all_rows:
        value = row.get("length_m")
        if not (_is_number(value) and math.isfinite(value) and value > 0):
            raise ValueError(f"trip {trip_id} seg {row.get('seg_index')}: length_m is not a finite number above 0")
    total = sum(r["length_m"] for r in all_rows)
    timed_length = sum(r["length_m"] for r in held)
    return {
        "trip_id": trip_id,
        "compared": False,
        "reason": None,
        "n_segments": len(all_rows),
        "n_timed_segments": len(held),
        "n_excluded_segments": len(all_rows) - len(held),
        "excluded_length_share": (total - timed_length) / total,
        "category_scheme": None,
        "pace": None,
        "baselines": None,
        "groups": {},
    }


def _compare_trip(record: dict, held: list[dict], c1_max: int, c2_max: int, pace: dict[str, dict],
                  base: dict) -> None:
    cats = [classify(r["curvature_deg_per_km"], c1_max, c2_max) for r in held]
    missing = sorted({c for c in cats if pace[c]["speed_kmh"] is None})
    if missing:
        record["reason"] = f"{REASON_NO_PACE}:{','.join(missing)}"
        return
    record["compared"] = True
    record["groups"] = _group_values(held, cats, pace, base)


def _rows_by_trip(rows: list[dict], trip_ids) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {t: [] for t in trip_ids}
    for row in rows:
        if row.get("trip_id") in out:
            out[row["trip_id"]].append(row)
    return out


# --- (a) pace trips: leave one trip out ---------------------------------------------
def loo_comparison(rows: list[dict], trip_ids: list[str], *, min_segments: int) -> dict:
    """Leave one pace trip out (AP-4): per trip whether it is compared (and why not), the fold's
    pace and thresholds, the fold's baselines, and per group the actual moving and ride times with
    the M1 moving, M1 ride, B0, B1 and R predictions.

    min_segments is a parameter (the formal value, 30, comes from the freeze manifest). The fold's
    M1 is the pace table `pace.build_pace_table` builds from the other trips with this min_segments;
    it is built and kept for every fold whose other trips have a timed segment, including a fold
    whose left-out trip has none (that trip stays not compared). A fold is counted exactly when
    `pace.loo_folds` counts it. B0, B1 and R use the timed segments of the same other trips. Trips
    that are not pace trips, and eligible rows without curvature (CL-E1-8), are refused before any
    output."""
    folds = loo_folds(rows, trip_ids, min_segments)  # refuses non-pace trips and malformed timed rows
    timed = timed_rows(rows, trip_ids)
    by_trip = _rows_by_trip(rows, trip_ids)
    trips = []
    for fold in folds:
        left_out = fold["trip_id"]
        held = [r for r in timed if r["trip_id"] == left_out]
        training = [r for r in timed if r["trip_id"] != left_out]
        record = _trip_record(left_out, by_trip[left_out], held)
        trips.append(record)
        if training:
            # The fold's M1 exists whenever the other trips have a timed segment, also when the
            # left-out trip has none (AC(1): every fold); that trip is still not compared.
            record["baselines"] = _baselines(training)
            others = sorted(t for t in trip_ids if t != left_out)
            header, categories = build_pace_table(rows, others, pace_version=_FOLD_VERSION,
                                                  min_segments=min_segments, built_at=_FOLD_BUILT_AT)
            c1_max, c2_max = fold["thresholds"]
            if header["category_scheme"] != category_scheme(c1_max, c2_max):
                raise RuntimeError(f"fold {left_out}: thresholds differ between pace.loo_folds and pace.build_pace_table")
            record["category_scheme"] = header["category_scheme"]
            record["pace"] = _pace_of(categories)
        if not held:
            record["reason"] = REASON_NO_TIMED
        elif not training:
            record["reason"] = REASON_NO_TRAINING
        else:
            _compare_trip(record, held, c1_max, c2_max, record["pace"], record["baselines"])
        if record["compared"] != fold["counted"]:
            raise RuntimeError(f"fold {left_out}: counted differs from pace.loo_folds")
    return {"dataset": "pace_loo", "min_segments": min_segments, "trips": trips}


# --- (b) holdout trips: the frozen research pace table --------------------------------
def thresholds_from_scheme(scheme) -> tuple[int, int]:
    """(c1_max, c2_max) from `curv-tercile-<c1_max>-<c2_max>`; anything else is an error."""
    match = _SCHEME.fullmatch(scheme) if isinstance(scheme, str) else None
    if match is None:
        raise ValueError(f"category_scheme {scheme!r} is not curv-tercile-<integer>-<integer>")
    return int(match.group(1)), int(match.group(2))


def holdout_comparison(holdout_rows: list[dict], pace_header: dict, pace_categories: list[dict],
                       training_rows: list[dict]) -> dict:
    """Predict the holdout trips' timed segments (AP-4, AP-5) with the frozen research pace table
    (thresholds restored from its category_scheme; speed and stop ratio from its category records)
    and, for B0, B1 and R, the timed segments of the pace trips the table was built from.

    Refused: a category_scheme that is not curv-tercile-<integer>-<integer>; a pace table that is not
    a research- version or breaks contract 3; a holdout input with any row that is not a holdout row
    (pace rows included); a training set with any non-pace row, whose trips are not the table's
    trip_ids, or that shares a trip with the holdout input; rows whose ingest_version is not the
    table's. A trip that uses a category without pace is not compared."""
    c1_max, c2_max = thresholds_from_scheme(pace_header.get("category_scheme"))
    version = pace_header.get("pace_version")
    if not (isinstance(version, str) and _RESEARCH_VERSION.fullmatch(version)):
        raise ValueError(f"pace_version {version!r} is not a research- pace table")
    violations = validate_pace_table(pace_header, pace_categories)
    if violations:
        raise ValueError(f"the research pace table does not conform to contract 3: {violations}")
    for row in holdout_rows:
        if row.get("trip_role") != "holdout":
            raise ValueError(f"the holdout input has a row with trip_role {row.get('trip_role')!r}; "
                             f"pace rows must not be predicted as holdout trips")
    for row in training_rows:
        if row.get("trip_role") != "pace":
            raise ValueError(f"the training set has a row with trip_role {row.get('trip_role')!r}; it must be pace trips only")
    table_trips = list(pace_header["trip_ids"])
    training_trips = {r.get("trip_id") for r in training_rows}
    if training_trips != set(table_trips):
        raise ValueError("the training set's trips are not the research pace table's trip_ids")
    holdout_trips = sorted({r.get("trip_id") for r in holdout_rows})
    if training_trips & set(holdout_trips):
        raise ValueError("a trip is in both the holdout input and the training set")
    ingest_version = pace_header["ingest_version"]
    if any(r.get("ingest_version") != ingest_version for r in [*holdout_rows, *training_rows]):
        raise ValueError("a row's ingest_version is not the research pace table's")

    training = timed_rows(training_rows, table_trips)
    if not training:
        raise ValueError("the training set has no timed segment")
    base = _baselines(training)
    pace = _pace_of(pace_categories)
    # AP-3: the same condition as pace.timed_rows, with trip_role holdout. Checking copies relabelled
    # as pace keeps the condition and its errors identical; the input rows are not changed.
    relabelled = [dict(r, trip_role="pace") for r in holdout_rows]
    timed = timed_rows(relabelled, holdout_trips)
    by_trip = _rows_by_trip(holdout_rows, holdout_trips)
    trips = []
    for trip_id in holdout_trips:
        held = [r for r in timed if r["trip_id"] == trip_id]
        record = _trip_record(trip_id, by_trip[trip_id], held)
        record.update(category_scheme=pace_header["category_scheme"],
                      pace={c: dict(v) for c, v in pace.items()}, baselines=dict(base))
        trips.append(record)
        if not held:
            record["reason"] = REASON_NO_TIMED
        else:
            _compare_trip(record, held, c1_max, c2_max, pace, base)
    return {"dataset": "holdout", "pace_version": version, "trips": trips}


# --- (c) aggregates ---------------------------------------------------------------
def _check_comparison(comparison: dict) -> list[dict]:
    if comparison.get("dataset") not in DATASETS:
        raise ValueError(f"dataset must be one of {DATASETS}")
    return comparison["trips"]


def _model_metrics(pairs: list[tuple[float, float]]) -> dict:
    """pairs of (predicted, actual) per trip. e = (predicted - actual) / actual."""
    errors = [(p - a) / a for p, a in pairs]
    return {
        "mae_s": statistics.fmean(abs(p - a) for p, a in pairs),
        "mape_pct": statistics.fmean(abs(e) for e in errors) * 100,
        "mean_signed_error_pct": statistics.fmean(errors) * 100,
        "n_optimistic": sum(1 for p, a in pairs if p < a),
    }


def _cell(compared: list[dict], group: str, comparison: str) -> dict:
    """One report cell: the compared trips with a timed segment in the group. Fewer than three
    trips: only the trip count (AP-9)."""
    actual_key, models = COMPARISONS[comparison]
    values = [t["groups"][group] for t in compared if group in t["groups"]]
    cell = {"n_trips": len(values)}
    if len(values) >= MIN_TRIPS:
        cell["models"] = {name: _model_metrics([(v[key], v[actual_key]) for v in values]) for name, key in models}
    return cell


def _excluded_cell(compared: list[dict]) -> dict:
    cell = {"n_trips": len(compared)}
    if len(compared) >= MIN_TRIPS:
        cell["n_excluded_segments"] = sum(t["n_excluded_segments"] for t in compared)
        cell["median_excluded_length_share"] = statistics.median(t["excluded_length_share"] for t in compared)
    return cell


def _layer(trips: list[dict]) -> dict:
    compared = [t for t in trips if t["compared"]]
    reasons: dict[str, int] = {}
    for t in trips:
        if not t["compared"]:
            reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
    return {
        "n_trips": len(trips),
        "n_compared": len(compared),
        "not_compared": {"n_trips": len(trips) - len(compared), "reasons": dict(sorted(reasons.items()))},
        "excluded_segments": _excluded_cell(compared),
        "comparisons": {name: {group: _cell(compared, group, name) for group in GROUPS} for name in COMPARISONS},
    }


def summarize(comparison: dict, *, familiarity: dict[str, str] | None = None) -> dict:
    """Aggregates of one comparison (AP-6, AP-9): per layer, the trips not compared and why, the
    excluded segments of the compared trips, and per comparison and group the trip count with MAE
    (seconds), MAPE, mean signed error (percent) and the number of optimistic trips (predicted below
    actual) of each model, all on the same compared trips.

    With familiarity (trip_id -> "familiar" or "unfamiliar", from the caller), the layers are
    "all", "familiar" and "unfamiliar"; every trip must have one of the two labels. Without it, only
    "all". The output has no trip_id."""
    trips = _check_comparison(comparison)
    layers = {"all": trips}
    if familiarity is not None:
        for t in trips:
            if familiarity.get(t["trip_id"]) not in FAMILIARITY_LABELS:
                raise ValueError(f"a trip has no familiarity label in {FAMILIARITY_LABELS}")
        for label in FAMILIARITY_LABELS:
            layers[label] = [t for t in trips if familiarity[t["trip_id"]] == label]
    return {"dataset": comparison["dataset"], "min_trips": MIN_TRIPS,
            "layers": {name: _layer(ts) for name, ts in layers.items()}}


# --- (d) AP-7 ------------------------------------------------------------------------
def conservative_count(comparison: dict, *, margin_coeff: float, margin_basis: str) -> dict:
    """AP-7 with CL-E1-9, ride time: the number of compared trips with actual <= M1 prediction x
    (1 + margin_coeff). margin_coeff and margin_basis both come from the frozen research pace table's
    header; neither has a default, and margin_basis is never inferred from the coefficient's value,
    the number of trips or the dataset. Fewer than three trips: only the trip count (AP-9).

    The output carries margin_basis. `by_construction` is true exactly for the pace trips with
    margin_basis loo_rule: then the coefficient was computed by the margin rule from these same
    leave-one-trip-out residuals, so the count is not an independent check; the rule's "all but at
    most two" is how the coefficient is chosen, not a bound on this count. With default the
    coefficient is the preset value, not computed from any data, and nothing bounds the trips
    outside. Holdout counts are descriptive under either basis.

    Premise (CL-E1-9 (1)): a pace_loo comparison must be the research pace table's own
    leave-one-trip-out (same rows, trip_ids and min_segments); this function cannot check that fully.
    It does check that the number of compared pace trips matches margin_basis under contract 3 (the
    rule of `pace.margin_from_residuals`: fewer than eight counted folds is default), and refuses a
    mismatch."""
    if not (_is_number(margin_coeff) and math.isfinite(margin_coeff) and margin_coeff >= 0):
        raise ValueError("margin_coeff must be a finite number of at least 0")
    if not (isinstance(margin_basis, str) and margin_basis in MARGIN_BASES):
        raise ValueError(f"margin_basis must be one of {MARGIN_BASES}")
    trips = _check_comparison(comparison)
    values = [t["groups"]["all"] for t in trips if t["compared"]]
    pace_trips = comparison["dataset"] == "pace_loo"
    if pace_trips:
        residuals = [v["actual_ride_s"] / v["m1_ride_s"] - 1 for v in values]
        _, expected_basis = margin_from_residuals(residuals)
        if expected_basis != margin_basis:
            raise ValueError(f"margin_basis {margin_basis} does not match the {len(values)} compared pace trips "
                             f"(contract 3: fewer than eight counted folds is default)")
        note = AP7_NOTE_PACE_LOO_RULE if margin_basis == "loo_rule" else AP7_NOTE_PACE_DEFAULT
    else:
        note = AP7_NOTE_HOLDOUT
    out = {"dataset": comparison["dataset"], "margin_coeff": margin_coeff, "margin_basis": margin_basis,
           "n_trips": len(values), "by_construction": pace_trips and margin_basis == "loo_rule", "note": note}
    if len(values) >= MIN_TRIPS:
        out["n_within"] = sum(1 for v in values if v["actual_ride_s"] <= v["m1_ride_s"] * (1 + margin_coeff))
    return out


# --- (e) AP-10 -----------------------------------------------------------------------
def h1_verdict(comparison: dict) -> dict:
    """H1 on the pace trips' leave-one-trip-out, moving time, group C2+C3, the same trips for M1 and
    B0: at least three trips and M1's MAPE strictly below B0's -> supported; at least three trips
    otherwise -> not supported; fewer than three -> too few trips, no conclusion. Holdout results
    are refused: they do not judge H1."""
    trips = _check_comparison(comparison)
    if comparison["dataset"] != "pace_loo":
        raise ValueError("H1 is judged only on the pace trips' leave-one-trip-out, not on holdout trips")
    compared = [t for t in trips if t["compared"]]
    cell = _cell(compared, "C2+C3", "moving")
    out = {"hypothesis": "H1", "dataset": "pace_loo", "comparison": "moving", "group": "C2+C3",
           "n_trips": cell["n_trips"], "note": H1_NOTE}
    if cell["n_trips"] < MIN_TRIPS:
        out["verdict"] = H1_INSUFFICIENT
        return out
    m1, b0 = cell["models"]["m1"]["mape_pct"], cell["models"]["b0"]["mape_pct"]
    out.update(mape_m1_pct=m1, mape_b0_pct=b0, verdict=H1_SUPPORTED if m1 < b0 else H1_NOT_SUPPORTED)
    return out
