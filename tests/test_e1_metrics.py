"""E1-4 (Issue #20): comparisons and metrics of E1 Lite (`experiments/e1_lite/metrics.py`).

SPEC-E1 AP-3 to AP-7, AP-9, AP-10 (`docs/governance/records/decisions/derivation-spec-e1.md`).
Every row here is synthetic: invented trip codes (T1xx pace, T2xx holdout), lengths, times and
curvatures made up in the test or drawn from a seeded random generator. No GPX, no data/ file and
no network is used. Any number seen here is not an E1 Lite result.
"""
from __future__ import annotations

import ast
import builtins
import copy
import datetime as dt
import importlib.util
import json
import math
import random
import re
import socket
from pathlib import Path

import pytest

from moto_copilot.contracts import validate_derived_segments, validate_pace_table
from moto_copilot.pace import build_pace_table, category_scheme, loo_folds, margin_from_residuals

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments" / "e1_lite" / "metrics.py"
_SPEC = importlib.util.spec_from_file_location("e1_lite_metrics", MODULE_PATH)
metrics = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(metrics)

NOW = dt.datetime(2026, 11, 19, 9, 0, tzinfo=dt.timezone(dt.timedelta(hours=8)))
INGEST = "ingest-test"
SPIKE_SCHEME = "curv-spike0-80-250"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


# --- synthetic rows (contract 1, public) --------------------------------------------
def _spike_category(curvature):
    if curvature is None:
        return None
    return "C1" if curvature < 80 else ("C2" if curvature < 250 else "C3")


def seg(trip_id, seg_index, curvature, *, length=1000.0, moving=100.0, short=0.0, stopped=None,
        quality="ok", role="pace", category="auto"):
    """One synthetic derived row. seg_category follows a fixed ingest-like scheme unless given; it
    is null exactly when the curvature is null, as ingest produces it."""
    if quality == "invalid":
        moving = None
    return {"trip_id": trip_id, "seg_index": seg_index, "trip_role": role, "route_id": None,
            "length_m": length, "moving_time_s": moving,
            "stopped_time_s": short if stopped is None else stopped, "short_stop_time_s": short,
            "curvature_deg_per_km": curvature,
            "seg_category": _spike_category(curvature) if category == "auto" else category,
            "quality": quality, "category_scheme": SPIKE_SCHEME, "ingest_version": INGEST}


_CURVES = [5, 15, 30, 45, 60, 90, 120, 150, 200, 260, 320, 400]


def synthetic_trip(trip_id, n, rng, *, role="pace", curves=_CURVES):
    rows = []
    for i in range(n):
        curvature = round(rng.choice(curves) + rng.random() * 4, 1)
        speed = 22 - curvature / 30 + rng.uniform(-2, 2)          # m/s, synthetic
        length = round(rng.uniform(400, 2500), 1)
        moving = round(length / speed, 1)
        short = rng.choice([0.0, 0.0, 0.0, 5.0, 12.0, 40.0])
        rows.append(seg(trip_id, i, curvature, length=length, moving=moving, short=short,
                        stopped=short + rng.choice([0.0, 0.0, 200.0]), role=role))
    return rows


def pace_dataset(seed=20, n_trips=10, n_segments=12):
    rng = random.Random(seed)
    trip_ids = [f"T{101 + k}" for k in range(n_trips)]
    rows = []
    for k, trip_id in enumerate(trip_ids):
        # One trip is mostly very curvy, so that some folds lack a pace for its category.
        curves = [320, 400] if k == n_trips - 1 else _CURVES
        rows += synthetic_trip(trip_id, n_segments, rng, curves=curves)
    return rows, trip_ids


def holdout_rows_for(trip_ids, seed=7, n_segments=8):
    rng = random.Random(seed)
    rows = []
    for trip_id in trip_ids:
        rows += synthetic_trip(trip_id, n_segments, rng, role="holdout")
    return rows


def research_table(rows, trip_ids, min_segments, number="01"):
    return build_pace_table(rows, trip_ids, pace_version=f"research-{number}", min_segments=min_segments,
                            built_at=NOW)


def trip_by_id(comparison, trip_id):
    return next(t for t in comparison["trips"] if t["trip_id"] == trip_id)


def test_synthetic_rows_conform_to_contract_1():
    rows, _ = pace_dataset()
    hold = holdout_rows_for(["T201", "T202"])
    assert validate_derived_segments(rows) == []
    assert validate_derived_segments(hold) == []
    assert validate_derived_segments(hand_rows()) == []


# --- hand-computed case (AP-5) --------------------------------------------------------
def hand_rows():
    """Three pace trips. Fold T103 trains on T101, T102: speeds 10, 25, 15 m/s, so v0 = 15 m/s;
    sum length 5000 m, moving 300 s, short stops 50 s, so v1 = 5000/350 m/s and rho = 1/6."""
    return [
        seg("T101", 0, 10.0, length=1000.0, moving=100.0, short=10.0),
        seg("T101", 1, 300.0, length=2500.0, moving=100.0, short=0.0),
        seg("T102", 0, 100.0, length=1500.0, moving=100.0, short=40.0),
        seg("T103", 0, 10.0, length=1000.0, moving=150.0, short=0.0),
        seg("T103", 1, 100.0, length=2000.0, moving=150.0, short=30.0),
    ]


def test_ac3_b0_b1_r_on_a_hand_computed_case():
    out = metrics.loo_comparison(hand_rows(), ["T101", "T102", "T103"], min_segments=1)
    t = trip_by_id(out, "T103")
    assert t["compared"] and t["reason"] is None
    assert t["baselines"] == pytest.approx({"v0_mps": 15.0, "v1_mps": 5000 / 350, "rho": 50 / 300}, rel=1e-12)
    # Fold thresholds from curvatures 10, 300, 100 -> positions 1 and 2 of [10, 100, 300].
    assert t["category_scheme"] == "curv-tercile-100-300"
    assert t["pace"]["C1"] == {"speed_kmh": 36.0, "stop_ratio": pytest.approx(0.1)}
    assert t["pace"]["C2"] == {"speed_kmh": 54.0, "stop_ratio": pytest.approx(0.4)}
    whole = t["groups"]["all"]
    assert whole["n_segments"] == 2
    assert whole["actual_moving_s"] == 300.0 and whole["actual_ride_s"] == 330.0
    assert whole["b0_s"] == pytest.approx(200.0, rel=1e-12)            # 3000 / 15
    assert whole["b1_s"] == pytest.approx(210.0, rel=1e-12)            # 3000 x 350 / 5000
    assert whole["r_s"] == pytest.approx(700 / 3, rel=1e-12)           # 200 x (1 + 1/6)
    assert whole["m1_moving_s"] == pytest.approx(100 + 400 / 3, rel=1e-12)          # 1000/10 + 2000/15
    assert whole["m1_ride_s"] == pytest.approx(110 + 400 / 3 * 1.4, rel=1e-12)
    c1 = t["groups"]["C1"]                                             # seg 0 only
    assert (c1["actual_moving_s"], c1["actual_ride_s"]) == (150.0, 150.0)
    assert c1["b0_s"] == pytest.approx(1000 / 15, rel=1e-12)
    assert c1["b1_s"] == pytest.approx(70.0, rel=1e-12)
    assert c1["r_s"] == pytest.approx(1000 / 15 * 7 / 6, rel=1e-12)
    assert t["groups"]["C2+C3"] == t["groups"]["C2"]                   # seg 1 only; no C3 segment
    assert set(t["groups"]) == {"all", "C1", "C2+C3", "C2"}
    assert t["groups"]["C2"]["actual_ride_s"] == 180.0


def test_ac3_b0_does_not_depend_on_min_segments():
    one = trip_by_id(metrics.loo_comparison(hand_rows(), ["T101", "T102", "T103"], min_segments=1), "T103")
    two = trip_by_id(metrics.loo_comparison(hand_rows(), ["T101", "T102", "T103"], min_segments=2), "T103")
    assert one["baselines"] == two["baselines"] and two["baselines"]["v0_mps"] == 15.0
    assert not two["compared"] and two["reason"].startswith("category_without_pace")
    rows, trip_ids = pace_dataset()
    low = metrics.loo_comparison(rows, trip_ids, min_segments=1)
    high = metrics.loo_comparison(rows, trip_ids, min_segments=30)
    both = [t for t in trip_ids if trip_by_id(low, t)["compared"] and trip_by_id(high, t)["compared"]]
    assert both
    for trip_id in trip_ids:
        assert trip_by_id(low, trip_id)["baselines"] == trip_by_id(high, trip_id)["baselines"]
    for trip_id in both:
        for group, values in trip_by_id(low, trip_id)["groups"].items():
            other = trip_by_id(high, trip_id)["groups"].get(group)
            if other is not None and other["n_segments"] == values["n_segments"]:
                assert other["b0_s"] == values["b0_s"]


def hand_trip(trip_id, groups, *, compared=True, reason=None, n_excluded=0, share=0.0):
    return {"trip_id": trip_id, "compared": compared, "reason": reason, "n_segments": 10,
            "n_timed_segments": 10 - n_excluded, "n_excluded_segments": n_excluded,
            "excluded_length_share": share, "category_scheme": None, "pace": None, "baselines": None,
            "groups": groups if compared else {}}


def values(actual_moving, m1_moving, b0, *, actual_ride=None, m1_ride=None, b1=None, r=None, n=1):
    actual_ride = actual_moving if actual_ride is None else actual_ride
    return {"n_segments": n, "actual_moving_s": actual_moving, "actual_ride_s": actual_ride,
            "m1_moving_s": m1_moving, "m1_ride_s": m1_moving if m1_ride is None else m1_ride,
            "b0_s": b0, "b1_s": b0 if b1 is None else b1, "r_s": b0 if r is None else r}


def hand_comparison(dataset="pace_loo"):
    """Moving: actual 100, 200, 400; M1 110, 180, 400; B0 120, 220, 300.
    M1: e = +0.1, -0.1, 0 -> MAPE 6.667 %, mean signed 0 %, MAE 10 s, optimistic 1.
    B0: e = +0.2, +0.1, -0.25 -> MAPE 18.333 %, mean signed 1.667 %, MAE 46.667 s, optimistic 1."""
    trips = [
        hand_trip("T101", {"all": values(100.0, 110.0, 120.0)}, n_excluded=1, share=0.10),
        hand_trip("T102", {"all": values(200.0, 180.0, 220.0)}, n_excluded=3, share=0.30),
        hand_trip("T103", {"all": values(400.0, 400.0, 300.0)}, n_excluded=0, share=0.0),
        hand_trip("T104", {}, compared=False, reason="no_timed_segments"),
    ]
    return {"dataset": dataset, "trips": trips}


def test_ac3_mae_mape_and_mean_signed_error_on_a_hand_computed_case():
    layer = metrics.summarize(hand_comparison())["layers"]["all"]
    cell = layer["comparisons"]["moving"]["all"]
    assert cell["n_trips"] == 3
    m1, b0 = cell["models"]["m1"], cell["models"]["b0"]
    assert m1 == pytest.approx({"mae_s": 10.0, "mape_pct": 20 / 3, "mean_signed_error_pct": 0.0,
                                "n_optimistic": 1}, abs=1e-12)
    assert b0 == pytest.approx({"mae_s": 140 / 3, "mape_pct": 55 / 3, "mean_signed_error_pct": 5 / 3,
                                "n_optimistic": 1}, abs=1e-12)
    assert set(layer["comparisons"]["ride"]["all"]["models"]) == {"m1", "b1", "r"}
    assert layer["not_compared"] == {"n_trips": 1, "reasons": {"no_timed_segments": 1}}
    assert layer["n_trips"] == 4 and layer["n_compared"] == 3
    assert layer["excluded_segments"] == {"n_trips": 3, "n_excluded_segments": 4,
                                          "median_excluded_length_share": 0.10}


def test_ac3_metrics_are_computed_on_the_loo_output_too():
    out = metrics.loo_comparison(hand_rows(), ["T101", "T102", "T103"], min_segments=1)
    compared = [t for t in out["trips"] if t["compared"]]
    summary = metrics.summarize(out)["layers"]["all"]["comparisons"]
    assert summary["moving"]["all"]["n_trips"] == len(compared)
    if len(compared) < 3:
        assert set(summary["moving"]["all"]) == {"n_trips"}


# --- AC (1), (2): consistency with pace -------------------------------------------------
MIN_SEGMENTS = [1, 10, 30, 34, 36, 38, 40, 200]


def pace_dataset_with_an_untimed_trip():
    """R1 P2: pace_dataset() with T105 replaced by a suspect, an invalid and an ingest-shaped
    unclassified row (curvature and seg_category both null). T105 has no timed segment; the other
    trips can still build its fold's table."""
    rows, trip_ids = pace_dataset()
    rows = [r for r in rows if r["trip_id"] != "T105"]
    rows += [seg("T105", 0, 50.0, quality="suspect"), seg("T105", 1, None, quality="invalid"), seg("T105", 2, None)]
    return rows, trip_ids


DATASETS = {"all_trips_timed": pace_dataset, "one_trip_untimed": pace_dataset_with_an_untimed_trip}


@pytest.mark.parametrize("dataset", list(DATASETS))
@pytest.mark.parametrize("min_segments", MIN_SEGMENTS)
def test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold(min_segments, dataset):
    rows, trip_ids = DATASETS[dataset]()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=min_segments)
    assert out["min_segments"] == min_segments
    for trip_id in trip_ids:
        t = trip_by_id(out, trip_id)
        others = [x for x in trip_ids if x != trip_id]
        header, categories = build_pace_table(rows, others, pace_version="research-99",
                                              min_segments=min_segments, built_at=NOW)
        assert t["category_scheme"] == header["category_scheme"]
        assert t["pace"] == {c["seg_category"]: {"speed_kmh": c["speed_kmh"], "stop_ratio": c["stop_ratio"]}
                             for c in categories}


@pytest.mark.parametrize("dataset", list(DATASETS))
@pytest.mark.parametrize("min_segments", MIN_SEGMENTS)
def test_ac2_counted_folds_and_ride_residuals_equal_loo_folds(min_segments, dataset):
    rows, trip_ids = DATASETS[dataset]()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=min_segments)
    folds = loo_folds(rows, trip_ids, min_segments)
    assert [t["trip_id"] for t in out["trips"]] == [f["trip_id"] for f in folds]
    for t, fold in zip(out["trips"], folds):
        assert t["compared"] == fold["counted"]
        assert t["category_scheme"] == (category_scheme(*fold["thresholds"]) if fold["thresholds"] else None)
        if fold["counted"]:
            whole = t["groups"]["all"]
            assert abs(whole["actual_ride_s"] / whole["m1_ride_s"] - 1 - fold["r"]) <= 1e-9
            assert whole["n_segments"] == t["n_timed_segments"]


def test_r1_20_01_the_fold_of_a_trip_without_timed_segments_keeps_its_m1():
    """R1-20-01: the left-out trip has no timed segment, the other trips can build a table. The
    fold's category_scheme, speeds and stop ratios are those of build_pace_table; the trip stays not
    compared with its reason."""
    rows, trip_ids = pace_dataset_with_an_untimed_trip()
    assert validate_derived_segments(rows) == []
    out = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    t = trip_by_id(out, "T105")
    assert (t["compared"], t["reason"], t["groups"]) == (False, "no_timed_segments", {})
    others = [x for x in trip_ids if x != "T105"]
    header, categories = build_pace_table(rows, others, pace_version="research-99", min_segments=10, built_at=NOW)
    assert t["category_scheme"] == header["category_scheme"] is not None
    assert t["pace"] == {c["seg_category"]: {"speed_kmh": c["speed_kmh"], "stop_ratio": c["stop_ratio"]}
                         for c in categories}
    assert all(t["pace"][c]["speed_kmh"] is not None for c in ("C1", "C2", "C3"))
    fold = next(f for f in loo_folds(rows, trip_ids, 10) if f["trip_id"] == "T105")
    assert fold["counted"] is False and t["category_scheme"] == category_scheme(*fold["thresholds"])
    assert t["baselines"] is not None


def test_r1_20_01_the_fold_metadata_does_not_change_counted_folds_or_the_summary():
    rows, trip_ids = pace_dataset_with_an_untimed_trip()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    blanked = copy.deepcopy(out)
    trip_by_id(blanked, "T105").update(category_scheme=None, pace=None)
    assert metrics.summarize(out) == metrics.summarize(blanked)
    assert metrics.h1_verdict(out) == metrics.h1_verdict(blanked)
    summary = metrics.summarize(out)["layers"]["all"]
    assert summary["not_compared"] == {"n_trips": 1, "reasons": {"no_timed_segments": 1}}
    assert summary["n_compared"] == len(trip_ids) - 1
    counted = [f["trip_id"] for f in loo_folds(rows, trip_ids, 10) if f["counted"]]
    assert [x["trip_id"] for x in out["trips"] if x["compared"]] == counted


def test_a_fold_without_training_segments_has_no_m1():
    """Without any timed segment in the other trips no table can be built (not invented)."""
    rows, _ = pace_dataset()
    solo = metrics.loo_comparison(rows, ["T101"], min_segments=1)["trips"][0]
    assert (solo["compared"], solo["reason"], solo["category_scheme"], solo["pace"], solo["baselines"]) == \
           (False, "no_training_segments", None, None, None)
    pair = [r for r in rows if r["trip_id"] == "T101"] + [seg("T102", 0, 50.0, quality="suspect")]
    out = metrics.loo_comparison(pair, ["T101", "T102"], min_segments=1)
    assert trip_by_id(out, "T101")["reason"] == "no_training_segments"
    assert trip_by_id(out, "T101")["pace"] is None
    untimed = trip_by_id(out, "T102")
    assert untimed["reason"] == "no_timed_segments" and untimed["pace"] is not None
    header, _ = build_pace_table(pair, ["T101"], pace_version="research-99", min_segments=1, built_at=NOW)
    assert untimed["category_scheme"] == header["category_scheme"]


def test_ac2_the_parameters_cover_counted_and_not_counted_folds():
    rows, trip_ids = pace_dataset()
    mixed = []
    for min_segments in MIN_SEGMENTS:
        counted = {f["counted"] for f in loo_folds(rows, trip_ids, min_segments)}
        if counted == {True, False}:
            mixed.append(min_segments)
    assert mixed, "the synthetic data must exercise folds that are not counted"
    assert {f["counted"] for f in loo_folds(rows, trip_ids, 1)} == {True}
    assert {f["counted"] for f in loo_folds(rows, trip_ids, 200)} == {False}


def test_ac2_not_counted_folds_carry_the_reason():
    rows, trip_ids = pace_dataset()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=200)
    assert all(not t["compared"] and t["reason"].startswith("category_without_pace:") for t in out["trips"])
    assert all(t["groups"] == {} for t in out["trips"])


def test_loo_refuses_a_holdout_trip():
    rows, trip_ids = pace_dataset()
    rows += holdout_rows_for(["T201"])
    with pytest.raises(ValueError, match="not a pace trip"):
        metrics.loo_comparison(rows, [*trip_ids, "T201"], min_segments=1)


def test_loo_refuses_a_bad_min_segments():
    rows, trip_ids = pace_dataset()
    for bad in (0, -1, 1.5, True, None):
        with pytest.raises(ValueError, match="min_segments"):
            metrics.loo_comparison(rows, trip_ids, min_segments=bad)


def test_loo_and_holdout_do_not_change_their_inputs():
    rows, trip_ids = pace_dataset()
    before = copy.deepcopy(rows)
    metrics.loo_comparison(rows, trip_ids, min_segments=10)
    assert rows == before
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201", "T202", "T203"])
    snapshot = copy.deepcopy((hold, header, categories, rows))
    metrics.holdout_comparison(hold, header, categories, rows)
    assert (hold, header, categories, rows) == snapshot


# --- AC (4): suspect, invalid and unclassified rows (AP-3) -------------------------------
def _with_untimed_rows(rows, trip_ids):
    """Append suspect, invalid and null-curvature rows to every trip (with their own times, so
    that counting them would change the actual time)."""
    out = list(rows)
    for trip_id in trip_ids:
        n = max(r["seg_index"] for r in rows if r["trip_id"] == trip_id) + 1
        role = next(r["trip_role"] for r in rows if r["trip_id"] == trip_id)
        out += [seg(trip_id, n, 50.0, length=900.0, moving=300.0, short=60.0, quality="suspect", role=role),
                seg(trip_id, n + 1, None, length=700.0, quality="invalid", role=role),
                seg(trip_id, n + 2, None, length=500.0, moving=80.0, short=9.0, quality="ok", role=role)]
    return out


def test_ac4_untimed_rows_leave_prediction_and_actual_alike_loo():
    rows, trip_ids = pace_dataset()
    plain = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    mixed = metrics.loo_comparison(_with_untimed_rows(rows, trip_ids), trip_ids, min_segments=10)
    for a, b in zip(plain["trips"], mixed["trips"]):
        assert (a["compared"], a["reason"], a["groups"], a["pace"], a["baselines"], a["category_scheme"]) == \
               (b["compared"], b["reason"], b["groups"], b["pace"], b["baselines"], b["category_scheme"])
        assert a["n_excluded_segments"] == 0 and b["n_excluded_segments"] == 3
        assert b["n_timed_segments"] == a["n_timed_segments"]
        total = sum(r["length_m"] for r in rows if r["trip_id"] == a["trip_id"]) + 2100.0
        assert b["excluded_length_share"] == pytest.approx(2100.0 / total, rel=1e-12)


def test_ac4_a_trip_with_only_untimed_rows_is_not_compared_loo():
    rows, trip_ids = pace_dataset()
    rows = [r for r in rows if r["trip_id"] != "T105"]
    rows += [seg("T105", 0, 50.0, moving=90.0, quality="suspect"), seg("T105", 1, None, quality="invalid"),
             seg("T105", 2, None, moving=70.0, quality="ok")]
    out = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    t = trip_by_id(out, "T105")
    assert not t["compared"] and t["reason"] == "no_timed_segments" and t["groups"] == {}
    assert t["n_timed_segments"] == 0 and t["n_excluded_segments"] == 3 and t["excluded_length_share"] == 1.0
    # The trip is not part of the other folds' training either.
    plain = metrics.loo_comparison([r for r in rows if r["trip_id"] != "T105"],
                                   [x for x in trip_ids if x != "T105"], min_segments=10)
    for other in plain["trips"]:
        assert trip_by_id(out, other["trip_id"])["groups"] == other["groups"]


def test_ac4_untimed_rows_leave_prediction_and_actual_alike_holdout():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold_ids = ["T201", "T202", "T203"]
    hold = holdout_rows_for(hold_ids)
    plain = metrics.holdout_comparison(hold, header, categories, rows)
    mixed = metrics.holdout_comparison(_with_untimed_rows(hold, hold_ids), header, categories,
                                       _with_untimed_rows(rows, trip_ids))
    for a, b in zip(plain["trips"], mixed["trips"]):
        assert (a["compared"], a["groups"], a["baselines"]) == (b["compared"], b["groups"], b["baselines"])
        assert b["n_excluded_segments"] == 3


def test_ac4_a_holdout_trip_with_only_untimed_rows_is_not_compared():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201", "T202"]) + [
        seg("T203", 0, 50.0, moving=90.0, quality="suspect", role="holdout"),
        seg("T203", 1, None, quality="invalid", role="holdout")]
    t = trip_by_id(metrics.holdout_comparison(hold, header, categories, rows), "T203")
    assert not t["compared"] and t["reason"] == "no_timed_segments" and t["n_excluded_segments"] == 2


def test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace():
    """CL-B1-12: a row that is eligible (ok, seg_category set) but has no curvature does not match
    contract 1 as ingest produces it; pace.timed_rows refuses it, and E1 uses the same condition."""
    rows, trip_ids = pace_dataset()
    bad = rows + [seg("T101", 12, None, category="C2")]
    # CL-E1-8 (5)(b): apart from this shape the input is valid; contract 1 does not reject it.
    assert validate_derived_segments(bad) == []
    with pytest.raises(ValueError, match="curvature"):
        metrics.loo_comparison(bad, trip_ids, min_segments=10)
    # R-20-1: still refused when that trip's fold could be built and when its other rows are untimed.
    untimed_rows, _ = pace_dataset_with_an_untimed_trip()
    bad_untimed = untimed_rows + [seg("T105", 3, None, category="C2")]
    assert validate_derived_segments(bad_untimed) == []
    with pytest.raises(ValueError, match="curvature"):
        metrics.loo_comparison(bad_untimed, trip_ids, min_segments=10)
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201"]) + [seg("T201", 8, None, category="C2", role="holdout")]
    assert validate_derived_segments(hold) == []
    assert validate_derived_segments(rows + hold) == []
    with pytest.raises(ValueError, match="curvature"):
        metrics.holdout_comparison(hold, header, categories, rows)


# --- AC (5): holdout trips ------------------------------------------------------------
EXPECTED_GROUPS = {"all": {"C1", "C2", "C3"}, "C1": {"C1"}, "C2+C3": {"C2", "C3"}, "C2": {"C2"}, "C3": {"C3"}}


def test_the_five_groups_of_ap6():
    assert list(metrics.GROUPS) == list(EXPECTED_GROUPS)
    assert {g: set(m) for g, m in metrics.GROUPS.items()} == EXPECTED_GROUPS


def test_the_c2_c3_group_adds_up_c2_and_c3():
    rows, trip_ids = pace_dataset()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    for t in out["trips"]:
        g = t["groups"]
        if "C2" in g and "C3" in g:
            for key in ("n_segments", "actual_moving_s", "actual_ride_s", "m1_moving_s", "m1_ride_s",
                        "b0_s", "b1_s", "r_s"):
                assert g["C2+C3"][key] == pytest.approx(g["C2"][key] + g["C3"][key], rel=1e-12)
                assert g["all"][key] == pytest.approx(g["C1"][key] + g["C2+C3"][key], rel=1e-12)


def test_ac5_holdout_uses_the_research_table_and_its_scheme_thresholds():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201", "T202", "T203"])
    # The derived seg_category must not be used: give every holdout row a wrong one.
    relabelled = [dict(r, seg_category="C1") for r in hold]
    out = metrics.holdout_comparison(relabelled, header, categories, rows)
    assert out["dataset"] == "holdout" and out["pace_version"] == "research-01"
    c1_max, c2_max = metrics.thresholds_from_scheme(header["category_scheme"])
    speed = {c["seg_category"]: c["speed_kmh"] for c in categories}
    ratio = {c["seg_category"]: c["stop_ratio"] for c in categories}
    for t in out["trips"]:
        assert t["compared"]
        segs = [r for r in hold if r["trip_id"] == t["trip_id"]]
        cats = ["C1" if r["curvature_deg_per_km"] < c1_max else ("C2" if r["curvature_deg_per_km"] < c2_max else "C3")
                for r in segs]
        whole = t["groups"]["all"]
        assert whole["m1_moving_s"] == pytest.approx(sum(r["length_m"] / (speed[c] / 3.6) for r, c in zip(segs, cats)),
                                                     rel=1e-12)
        assert whole["m1_ride_s"] == pytest.approx(
            sum(r["length_m"] / (speed[c] / 3.6) * (1 + ratio[c]) for r, c in zip(segs, cats)), rel=1e-12)
        for group, members in EXPECTED_GROUPS.items():
            n = sum(1 for c in cats if c in members)
            assert (group in t["groups"]) == (n > 0)
            if n:
                assert t["groups"][group]["n_segments"] == n


def test_ac5_holdout_baselines_come_from_the_pace_trips():
    rows = hand_rows()
    header, categories = research_table(rows, ["T101", "T102", "T103"], 1)
    hold = [seg("T201", 0, 10.0, length=3000.0, moving=200.0, short=10.0, role="holdout")]
    t = metrics.holdout_comparison(hold, header, categories, rows)["trips"][0]
    # Training: speeds 10, 25, 15, 6.667, 13.333 m/s -> median 13.333; lengths 8000 m;
    # moving 600 s, short stops 80 s.
    assert t["baselines"] == pytest.approx({"v0_mps": 2000 / 150, "v1_mps": 8000 / 680, "rho": 80 / 600}, rel=1e-12)
    whole = t["groups"]["all"]
    assert whole["b0_s"] == pytest.approx(3000 / (2000 / 150), rel=1e-12)
    assert whole["b1_s"] == pytest.approx(3000 / (8000 / 680), rel=1e-12)
    assert whole["r_s"] == pytest.approx(3000 / (2000 / 150) * (1 + 80 / 600), rel=1e-12)
    assert (whole["actual_moving_s"], whole["actual_ride_s"]) == (200.0, 210.0)


@pytest.mark.parametrize("scheme", ["curv-spike0-80-250", "curv-tercile-20", "curv-tercile-a-150",
                                    "curv-tercile-20-150-5", "curv-tercile-2.5-150", "curv-tercile--5-150",
                                    "curv-tercile-20-150\n", " curv-tercile-20-150", "", None, 20])
def test_ac5_a_category_scheme_that_is_not_curv_tercile_integers_is_an_error(scheme):
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    header = dict(header, category_scheme=scheme)
    with pytest.raises(ValueError, match="category_scheme"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories, rows)
    with pytest.raises(ValueError):
        metrics.thresholds_from_scheme(scheme)


def test_ac5_thresholds_are_restored_from_the_scheme():
    assert metrics.thresholds_from_scheme("curv-tercile-20-150") == (20, 150)
    assert metrics.thresholds_from_scheme("curv-tercile-0-1000") == (0, 1000)


def unbalanced_training():
    """Curvatures: six of 10, three of 100, one of 300 -> thresholds (10, 100): no C1 segment,
    six C2, four C3. With min_segments 5 only C2 has a pace."""
    curvatures = [10.0] * 6 + [100.0] * 3 + [300.0]
    rows = [seg("T101" if i < 5 else "T102", i % 5, c, length=1000.0 + 10 * i, moving=80.0 + i, short=float(i))
            for i, c in enumerate(curvatures)]
    return rows, ["T101", "T102"]


def test_ac5_a_holdout_trip_with_a_category_without_pace_is_not_compared():
    rows, trip_ids = unbalanced_training()
    header, categories = research_table(rows, trip_ids, 5)
    assert header["category_scheme"] == "curv-tercile-10-100"
    assert [c["speed_kmh"] is None for c in categories] == [True, False, True]
    hold = [seg("T201", 0, 50.0, role="holdout"), seg("T201", 1, 60.0, role="holdout"),      # C2 only
            seg("T202", 0, 50.0, role="holdout"), seg("T202", 1, 300.0, role="holdout"),     # C2 and C3
            seg("T203", 0, 5.0, role="holdout")]                                             # C1
    out = metrics.holdout_comparison(hold, header, categories, rows)
    assert trip_by_id(out, "T201")["compared"]
    assert trip_by_id(out, "T202")["reason"] == "category_without_pace:C3"
    assert trip_by_id(out, "T203")["reason"] == "category_without_pace:C1"
    assert trip_by_id(out, "T202")["groups"] == {} and not trip_by_id(out, "T202")["compared"]
    summary = metrics.summarize(out)["layers"]["all"]
    assert summary["not_compared"] == {"n_trips": 2, "reasons": {"category_without_pace:C1": 1,
                                                                 "category_without_pace:C3": 1}}


def test_ac5_a_pace_row_in_the_holdout_input_is_an_error():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201"]) + [seg("T202", 0, 50.0, role="pace")]
    with pytest.raises(ValueError, match="trip_role 'pace'"):
        metrics.holdout_comparison(hold, header, categories, rows)
    with pytest.raises(ValueError, match="trip_role 'pace'"):
        metrics.holdout_comparison([rows[0]], header, categories, rows)


def test_ac5_a_non_pace_row_in_the_training_set_is_an_error():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    training = rows + [seg("T202", 0, 50.0, role="holdout")]
    with pytest.raises(ValueError, match="training set has a row with trip_role 'holdout'"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories, training)
    # The same trip set as the table, with one row of another role: still refused by its role.
    n = max(r["seg_index"] for r in rows if r["trip_id"] == "T101") + 1
    training = rows + [seg("T101", n, 50.0, role="holdout")]
    with pytest.raises(ValueError, match="trip_role 'holdout'"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories, training)


def test_holdout_refuses_a_user_pace_table():
    rows, trip_ids = pace_dataset()
    header, categories = build_pace_table(rows, trip_ids, pace_version="user-01", min_segments=10, built_at=NOW)
    with pytest.raises(ValueError, match="research-"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories, rows)


def test_holdout_refuses_a_table_that_breaks_contract_3():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    with pytest.raises(ValueError, match="contract 3"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories[:2], rows)


def test_holdout_refuses_a_training_set_that_is_not_the_tables_trips():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    fewer = [r for r in rows if r["trip_id"] != "T101"]
    with pytest.raises(ValueError, match="trip_ids"):
        metrics.holdout_comparison(holdout_rows_for(["T201"]), header, categories, fewer)


def test_holdout_refuses_a_trip_in_both_inputs():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T101"])
    with pytest.raises(ValueError, match="both"):
        metrics.holdout_comparison(hold, header, categories, rows)


def test_holdout_refuses_another_ingest_version():
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = [dict(r, ingest_version="ingest-other") for r in holdout_rows_for(["T201"])]
    with pytest.raises(ValueError, match="ingest_version"):
        metrics.holdout_comparison(hold, header, categories, rows)


# --- AC (6): fewer than three trips (AP-9) ---------------------------------------------
def test_ac6_a_cell_with_two_trips_has_only_the_trip_count():
    comparison = hand_comparison()
    comparison["trips"] = [t for t in comparison["trips"] if t["trip_id"] != "T103"]
    layer = metrics.summarize(comparison)["layers"]["all"]
    for name in ("moving", "ride"):
        assert layer["comparisons"][name]["all"] == {"n_trips": 2}
    assert layer["excluded_segments"] == {"n_trips": 2}


def test_ac6_a_cell_with_three_trips_has_the_errors():
    layer = metrics.summarize(hand_comparison())["layers"]["all"]
    for name, models in (("moving", {"m1", "b0"}), ("ride", {"m1", "b1", "r"})):
        cell = layer["comparisons"][name]["all"]
        assert set(cell) == {"n_trips", "models"} and cell["n_trips"] == 3
        assert set(cell["models"]) == models
        for metric in cell["models"].values():
            assert set(metric) == {"mae_s", "mape_pct", "mean_signed_error_pct", "n_optimistic"}
    # Groups without any trip have a count of 0 and nothing else.
    assert layer["comparisons"]["moving"]["C3"] == {"n_trips": 0}


def test_ac6_every_group_is_reported_for_both_comparisons():
    rows, trip_ids = pace_dataset()
    summary = metrics.summarize(metrics.loo_comparison(rows, trip_ids, min_segments=10))
    comparisons = summary["layers"]["all"]["comparisons"]
    assert set(comparisons) == {"moving", "ride"}
    for name in comparisons:
        assert list(comparisons[name]) == ["all", "C1", "C2+C3", "C2", "C3"]
        for cell in comparisons[name].values():
            assert ("models" in cell) == (cell["n_trips"] >= 3)


def test_all_models_are_compared_on_the_same_trips():
    rows, trip_ids = pace_dataset()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=36)
    compared = [t for t in out["trips"] if t["compared"]]
    assert 0 < len(compared) < len(trip_ids)
    summary = metrics.summarize(out)["layers"]["all"]
    assert summary["n_compared"] == len(compared)
    assert summary["comparisons"]["moving"]["all"]["n_trips"] == len(compared)
    assert summary["comparisons"]["ride"]["all"]["n_trips"] == len(compared)
    assert summary["not_compared"]["n_trips"] == len(trip_ids) - len(compared)
    for group in metrics.GROUPS:
        n = sum(1 for t in compared if group in t["groups"])
        assert summary["comparisons"]["moving"][group]["n_trips"] == n


# --- familiarity layers --------------------------------------------------------------
def test_familiarity_splits_the_layers():
    comparison = hand_comparison()
    labels = {"T101": "familiar", "T102": "unfamiliar", "T103": "familiar", "T104": "unfamiliar"}
    layers = metrics.summarize(comparison, familiarity=labels)["layers"]
    assert list(layers) == ["all", "familiar", "unfamiliar"]
    assert layers["all"]["comparisons"]["moving"]["all"]["n_trips"] == 3
    assert layers["familiar"]["comparisons"]["moving"]["all"] == {"n_trips": 2}
    assert layers["unfamiliar"]["comparisons"]["moving"]["all"] == {"n_trips": 1}
    assert layers["unfamiliar"]["not_compared"] == {"n_trips": 1, "reasons": {"no_timed_segments": 1}}
    assert list(metrics.summarize(comparison)["layers"]) == ["all"]


@pytest.mark.parametrize("labels", [{"T101": "familiar", "T102": "familiar", "T103": "familiar"},
                                    {"T101": "familiar", "T102": "familiar", "T103": "familiar", "T104": None},
                                    {"T101": "familiar", "T102": "known", "T103": "familiar", "T104": "familiar"}])
def test_familiarity_must_label_every_trip(labels):
    with pytest.raises(ValueError, match="familiarity"):
        metrics.summarize(hand_comparison(), familiarity=labels)


def test_summary_has_no_trip_id():
    rows, trip_ids = pace_dataset()
    labels = {t: ("familiar" if i % 2 else "unfamiliar") for i, t in enumerate(trip_ids)}
    out = metrics.loo_comparison(rows, trip_ids, min_segments=36)
    header, _ = research_table(rows, trip_ids, 36)
    ap7 = metrics.conservative_count(out, margin_coeff=header["margin_coeff"], margin_basis=header["margin_basis"])
    text = json.dumps([metrics.summarize(out, familiarity=labels), ap7, metrics.h1_verdict(out)], allow_nan=False)
    assert not re.search(r"T\d{3}", text)


def test_summarize_refuses_an_unknown_dataset():
    with pytest.raises(ValueError, match="dataset"):
        metrics.summarize({"dataset": "other", "trips": []})


# --- (d) AP-7 with CL-E1-9 ------------------------------------------------------------
def ride_comparison(pairs, dataset="pace_loo"):
    trips = [hand_trip(f"T{101 + i}", {"all": values(a, m, m, actual_ride=a, m1_ride=m)}) for i, (a, m) in enumerate(pairs)]
    return {"dataset": dataset, "trips": trips}


def count(comparison, margin_coeff, margin_basis):
    return metrics.conservative_count(comparison, margin_coeff=margin_coeff, margin_basis=margin_basis)


def independent_n_within(comparison, margin_coeff):
    """The AP-7 condition written out separately: actual <= M1 ride prediction x (1 + margin_coeff)."""
    n = 0
    for t in comparison["trips"]:
        if t["compared"]:
            whole = t["groups"]["all"]
            n += whole["actual_ride_s"] <= whole["m1_ride_s"] * (1 + margin_coeff)
    return n


def ride_residuals(comparison):
    return [t["groups"]["all"]["actual_ride_s"] / t["groups"]["all"]["m1_ride_s"] - 1
            for t in comparison["trips"] if t["compared"]]


def default_basis_dataset():
    """R1 P6: 16 pace trips, min_segments 30. Five trips have 30 ok rows of curvature 10 with
    (length, moving) repeating (1000, 100), (1000, 100), (10000, 10000); the other eleven have one
    suspect row. Five folds are counted, so the research table's margin_basis is default."""
    trip_ids = [f"T{101 + i}" for i in range(16)]
    rows = []
    for trip_id in trip_ids[:5]:
        pattern = [(1000.0, 100.0), (1000.0, 100.0), (10000.0, 10000.0)] * 10
        rows += [seg(trip_id, i, 10.0, length=length, moving=moving) for i, (length, moving) in enumerate(pattern)]
    for trip_id in trip_ids[5:]:
        rows.append(seg(trip_id, 0, 10.0, quality="suspect"))
    return rows, trip_ids


def test_r20_8a_default_basis_on_a_built_research_table():
    rows, trip_ids = default_basis_dataset()
    assert validate_derived_segments(rows) == []
    header, categories = research_table(rows, trip_ids, 30)
    assert validate_pace_table(header, categories, rows) == []
    assert (header["margin_coeff"], header["margin_basis"]) == (0.2, "default")
    out = metrics.loo_comparison(rows, trip_ids, min_segments=30)
    compared = [t for t in out["trips"] if t["compared"]]
    assert len(compared) == 5
    result = count(out, header["margin_coeff"], header["margin_basis"])
    assert result["margin_basis"] == "default" and result["by_construction"] is False
    assert result["note"] == metrics.AP7_NOTE_PACE_DEFAULT
    assert result["n_trips"] == 5 and result["n_within"] == independent_n_within(out, 0.2)
    assert result["n_trips"] - result["n_within"] > 2       # more than two outside: not an error


def test_r20_8b_loo_rule_basis_on_a_built_research_table():
    rows, trip_ids = pace_dataset(n_trips=10, n_segments=40)
    header, categories = research_table(rows, trip_ids, 30)
    assert validate_pace_table(header, categories, rows) == []
    assert header["margin_basis"] == "loo_rule"
    out = metrics.loo_comparison(rows, trip_ids, min_segments=header["min_segments"])
    result = count(out, header["margin_coeff"], header["margin_basis"])
    assert result["margin_basis"] == "loo_rule" and result["by_construction"] is True
    assert result["note"] == metrics.AP7_NOTE_PACE_LOO_RULE
    assert result["n_trips"] == sum(t["compared"] for t in out["trips"]) >= 8
    assert result["n_within"] == independent_n_within(out, header["margin_coeff"])
    # The same residuals: the table's coefficient and basis come back from E1-4's own residuals.
    assert margin_from_residuals(ride_residuals(out)) == (header["margin_coeff"], header["margin_basis"])


def test_r20_8c_loo_rule_boundary_can_leave_three_trips_outside():
    comparison = ride_comparison([(150.0, 100.0), (140.0, 100.0), (110.000000004, 100.0)] + [(100.0, 100.0)] * 5)
    coeff, basis = margin_from_residuals(ride_residuals(comparison))
    assert (coeff, basis) == (0.1, "loo_rule")
    result = count(comparison, coeff, basis)
    assert result["n_trips"] == 8 and result["n_within"] == 5 and result["by_construction"] is True


def test_r20_8d_margin_basis_must_match_the_compared_pace_trips():
    assert margin_from_residuals([0.0] * 7)[1] == "default" and margin_from_residuals([0.0] * 8)[1] == "loo_rule"
    seven, eight = ride_comparison([(100.0, 100.0)] * 7), ride_comparison([(100.0, 100.0)] * 8)
    with pytest.raises(ValueError, match="margin_basis"):
        count(seven, 0.05, "loo_rule")
    assert count(eight, 0.05, "loo_rule")["by_construction"] is True
    with pytest.raises(ValueError, match="margin_basis"):
        count(eight, 0.2, "default")
    assert count(seven, 0.2, "default")["n_within"] == 7
    assert count(ride_comparison([]), 0.2, "default") == {
        "dataset": "pace_loo", "margin_coeff": 0.2, "margin_basis": "default", "n_trips": 0,
        "by_construction": False, "note": metrics.AP7_NOTE_PACE_DEFAULT}
    # Holdout trips are not folds: no such check.
    assert count(ride_comparison([(100.0, 100.0)] * 3, "holdout"), 0.15, "loo_rule")["n_within"] == 3
    assert count(ride_comparison([(100.0, 100.0)] * 9, "holdout"), 0.2, "default")["n_within"] == 9


@pytest.mark.parametrize("bad", [None, "", "LOO_RULE", "Default", "loo", "loo_rule ", 1, True, ["loo_rule"]])
def test_r20_8e_a_bad_margin_basis_is_refused(bad):
    with pytest.raises(ValueError, match="margin_basis"):
        count(ride_comparison([(100.0, 100.0)] * 8), 0.1, bad)
    with pytest.raises(ValueError, match="margin_basis"):
        count(ride_comparison([(100.0, 100.0)] * 3, "holdout"), 0.1, bad)


def test_r20_8e_margin_basis_and_margin_coeff_have_no_default():
    comparison = ride_comparison([(100.0, 100.0)] * 3)
    with pytest.raises(TypeError):
        metrics.conservative_count(comparison, margin_coeff=0.2)
    with pytest.raises(TypeError):
        metrics.conservative_count(comparison, margin_basis="default")


def test_r20_8f_the_basis_is_not_inferred_from_the_coefficient():
    eight = count(ride_comparison([(100.0, 100.0)] * 8), 0.2, "loo_rule")
    seven = count(ride_comparison([(100.0, 100.0)] * 7), 0.2, "default")
    assert (eight["by_construction"], eight["note"]) == (True, metrics.AP7_NOTE_PACE_LOO_RULE)
    assert (seven["by_construction"], seven["note"]) == (False, metrics.AP7_NOTE_PACE_DEFAULT)


@pytest.mark.parametrize("basis", ["loo_rule", "default"])
def test_r20_8g_holdout_counts_are_descriptive_under_both_bases(basis):
    result = count(ride_comparison([(100.0, 100.0), (105.0, 100.0), (120.0, 100.0)], "holdout"), 0.25, basis)
    assert result["by_construction"] is False and result["note"] == metrics.AP7_NOTE_HOLDOUT
    assert result["margin_basis"] == basis and result["n_within"] == 3


def test_r20_8h_the_two_pace_notes_differ_and_bound_nothing():
    loo, default = metrics.AP7_NOTE_PACE_LOO_RULE, metrics.AP7_NOTE_PACE_DEFAULT
    assert loo != default
    assert "preset default value" in default and "not computed from" in default
    assert "was computed" not in default and "derived from" not in default
    assert "follows from how the coefficient was built" not in default.replace("does not follow", "")
    assert "margin_basis is loo_rule" in loo and "not an independent check" in loo
    assert "not guaranteed to leave at most two trips outside" in loo
    # "at most two" appears only in the rule's selection condition and in that negated guarantee.
    assert loo.count("at most two") == 2 and "all but at most two of those trips" in loo
    assert "at most two" not in default and "nothing bounds" in default
    for note in (loo, default, metrics.AP7_NOTE_HOLDOUT):
        assert not re.search(r"\d+\.\d*e|1e-|±", note)      # no numeric tolerance


def test_ap7_counts_trips_within_the_margin_on_pace_trips_with_the_by_construction_mark():
    # cycle 2 (R-20-8 (i)): eight trips so that loo_rule matches the compared trips.
    pairs = [(100.0, 100.0), (105.0, 100.0), (120.0, 100.0)] + [(100.0, 100.0)] * 5
    out = count(ride_comparison(pairs), 0.1, "loo_rule")
    assert out["n_trips"] == 8 and out["n_within"] == 7
    assert out["by_construction"] is True and "not an independent check" in out["note"]
    assert out["margin_coeff"] == 0.1 and out["margin_basis"] == "loo_rule"
    three = count(ride_comparison(pairs[:3]), 0.1, "default")
    assert three["n_within"] == 2 and three["by_construction"] is False


def test_ap7_actual_equal_to_the_margin_limit_counts_as_within():
    # 100 x 1.25 is exactly 125.0 in binary floating point.
    out = count(ride_comparison([(125.0, 100.0), (125.0, 100.0), (126.0, 100.0)]), 0.25, "default")
    assert out["n_within"] == 2


def test_ap7_on_holdout_trips_is_descriptive():
    out = count(ride_comparison([(100.0, 100.0), (105.0, 100.0), (120.0, 100.0)], "holdout"), 0.25, "loo_rule")
    assert out["n_within"] == 3 and out["by_construction"] is False and "Descriptive" in out["note"]


def test_ap7_fewer_than_three_trips_has_only_the_count():
    out = count(ride_comparison([(100.0, 100.0), (105.0, 100.0)]), 0.1, "default")
    assert "n_within" not in out and out["n_trips"] == 2


@pytest.mark.parametrize("bad", [-0.05, math.nan, math.inf, True, None, "0.2"])
def test_ap7_refuses_a_bad_margin(bad):
    with pytest.raises(ValueError, match="margin_coeff"):
        count(ride_comparison([(100.0, 100.0)] * 3), bad, "default")


def test_ap7_uses_only_compared_trips():
    comparison = hand_comparison()
    out = count(comparison, 0.2, "default")
    assert out["n_trips"] == 3


def test_ap7_and_h1_wording_follow_the_term_rules():
    """E-7: no percentile name, no coverage claim, no comparison with Google Maps or navigation."""
    for text in (metrics.AP7_NOTE_PACE_LOO_RULE, metrics.AP7_NOTE_PACE_DEFAULT, metrics.AP7_NOTE_HOLDOUT,
                 metrics.H1_NOTE):
        lowered = text.lower()
        assert "p90" not in lowered and "google" not in lowered and "validated" not in lowered
        assert "coverage" not in lowered or "no coverage guarantee" in lowered
        assert "percentile" not in lowered or "not a percentile" in lowered


# --- (e) AP-10 -----------------------------------------------------------------------
def h1_comparison(m1_values, b0_values, actual=100.0, dataset="pace_loo"):
    trips = [hand_trip(f"T{101 + i}", {"all": values(actual, m, b), "C2+C3": values(actual, m, b)})
             for i, (m, b) in enumerate(zip(m1_values, b0_values))]
    return {"dataset": dataset, "trips": trips}


def test_ac7_three_trips_with_equal_mape_is_not_supported():
    out = metrics.h1_verdict(h1_comparison([110.0, 90.0, 110.0], [90.0, 110.0, 90.0]))
    assert out["mape_m1_pct"] == out["mape_b0_pct"]
    assert out["verdict"] == metrics.H1_NOT_SUPPORTED == "not_supported" and out["n_trips"] == 3


def test_ac7_three_trips_with_a_smaller_m1_mape_is_supported():
    out = metrics.h1_verdict(h1_comparison([105.0, 95.0, 100.0], [90.0, 110.0, 90.0]))
    assert out["mape_m1_pct"] < out["mape_b0_pct"]
    assert out["verdict"] == metrics.H1_SUPPORTED == "supported"


def test_ac7_three_trips_with_a_larger_m1_mape_is_not_supported():
    out = metrics.h1_verdict(h1_comparison([90.0, 110.0, 90.0], [105.0, 95.0, 100.0]))
    assert out["verdict"] == "not_supported"


def test_ac7_two_trips_is_insufficient():
    out = metrics.h1_verdict(h1_comparison([105.0, 95.0], [90.0, 110.0]))
    assert out["verdict"] == metrics.H1_INSUFFICIENT == "insufficient_trips"
    assert out["n_trips"] == 2 and "mape_m1_pct" not in out and "mape_b0_pct" not in out


def test_ac7_h1_uses_only_the_c2_c3_group_of_moving_time():
    comparison = h1_comparison([105.0, 95.0, 100.0], [90.0, 110.0, 90.0])
    for t in comparison["trips"]:                       # make M1 worse elsewhere: must not matter
        t["groups"]["all"]["m1_moving_s"] = 500.0
        t["groups"]["C2+C3"]["m1_ride_s"] = 500.0
    out = metrics.h1_verdict(comparison)
    assert (out["comparison"], out["group"], out["verdict"]) == ("moving", "C2+C3", "supported")
    comparison["trips"][0]["groups"].pop("C2+C3")       # a trip without C2/C3 segments is not counted
    assert metrics.h1_verdict(comparison)["verdict"] == "insufficient_trips"


def test_ac7_h1_is_not_judged_on_holdout_trips():
    with pytest.raises(ValueError, match="holdout"):
        metrics.h1_verdict(h1_comparison([105.0, 95.0, 100.0], [90.0, 110.0, 90.0], dataset="holdout"))


def test_ac7_h1_on_the_loo_output_agrees_with_the_summary():
    rows, trip_ids = pace_dataset()
    out = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    verdict = metrics.h1_verdict(out)
    cell = metrics.summarize(out)["layers"]["all"]["comparisons"]["moving"]["C2+C3"]
    assert verdict["n_trips"] == cell["n_trips"] >= 3
    assert verdict["mape_m1_pct"] == cell["models"]["m1"]["mape_pct"]
    assert verdict["mape_b0_pct"] == cell["models"]["b0"]["mape_pct"]
    assert verdict["verdict"] in ("supported", "not_supported")
    assert "not a prior prediction" in verdict["note"]


# --- AC (8): no GPX, no routing, no file opening --------------------------------------
ALLOWED_IMPORTS = {"__future__", "datetime", "math", "re", "statistics", "moto_copilot.contracts",
                   "moto_copilot.pace"}
FORBIDDEN_NAMES = {"open", "read_gpx", "read_gpx_geometry", "read_text", "write_text", "read_bytes",
                   "write_bytes", "create_pace_table", "load_pace_table", "latest_user_pace_table",
                   "__import__", "importlib", "exec", "eval", "Path", "os", "io", "socket",
                   "urllib", "http", "routing", "ingest", "get_route", "SnapshotStore"}


def test_ac8_module_imports_only_pace_contracts_and_pure_standard_modules():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            imported.add(node.module)
    assert imported == ALLOWED_IMPORTS


def test_ac8_module_names_no_gpx_reader_routing_or_file_function():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            used.add(node.id)
        elif isinstance(node, ast.Attribute):
            used.add(node.attr)
        elif isinstance(node, ast.alias):
            used.add(node.name.split(".")[-1])
            used.update(node.name.split("."))
    assert used & FORBIDDEN_NAMES == set()


def test_ac8_functions_run_without_opening_any_file(monkeypatch):
    rows, trip_ids = pace_dataset()
    header, categories = research_table(rows, trip_ids, 10)
    hold = holdout_rows_for(["T201", "T202", "T203"])

    def refuse(*args, **kwargs):
        raise AssertionError("a file was opened")
    monkeypatch.setattr(builtins, "open", refuse)
    monkeypatch.setattr(Path, "open", refuse)
    loo = metrics.loo_comparison(rows, trip_ids, min_segments=10)
    held = metrics.holdout_comparison(hold, header, categories, rows)
    labels = {t: "familiar" for t in [*trip_ids, "T201", "T202", "T203"]}
    for comparison in (loo, held):
        metrics.summarize(comparison, familiarity=labels)
        metrics.conservative_count(comparison, margin_coeff=header["margin_coeff"],
                                   margin_basis=header["margin_basis"])
    metrics.h1_verdict(loo)
