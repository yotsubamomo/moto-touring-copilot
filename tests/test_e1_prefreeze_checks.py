"""W-PREP: `experiments/e1_prep/prefreeze_checks.py` (decision-20261120-e1-freeze-preparation 5.1 to 5.6).

AC(1) to AC(10) of section 5.6. Everything here is synthetic. The GPX files are generated zig-zag
tracks near 0 deg N, 0 deg E with placeholder times in the year 2000, written to pytest's temporary
directory and turned into rows by `ingest.read_gpx` and `ingest.build_rows` (or, in the rehearsal,
by the `ingest` command line itself). Trip codes (T1xx pace, T2xx holdout, T301 excluded) are
invented; the synthetic holdout list hash is the FM-5 hash of these invented codes, it is not the
real holdout list and no test tries to produce a code list matching the real hash (SPEC-E1 E-3).
Every input and output lives in pytest's temporary directory; no test writes to `experiments/freeze/`
or touches `data/`. No test opens a network connection (sockets are replaced by a function that
fails the test). Any number seen here is not an E1 Lite result.
"""
from __future__ import annotations

import ast
import builtins
import datetime as dt
import hashlib
import importlib.util
import io
import json
import math
import os
import re
import socket
import sys
from collections import defaultdict
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams, build_rows, read_gpx
from moto_copilot.ingest import __main__ as ingest_cli
from moto_copilot.ingest.segments import to_public
from moto_copilot.pace.table import build_pace_table

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "experiments" / "e1_prep" / "prefreeze_checks.py"
RECORD_PATH = REPO_ROOT / "docs" / "governance" / "records" / "decisions" / "decision-20261120-e1-freeze-preparation.md"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up
    spec.loader.exec_module(module)
    return module


pfc = _load("e1_prep_prefreeze_checks", MODULE_PATH)

TAIPEI = dt.timezone(dt.timedelta(hours=8))
EARTH_RADIUS_M = 6_371_000.0
PACE_IDS = [f"T1{n:02d}" for n in range(1, 17)]   # 16 synthetic pace trips
HOLDOUT_IDS = ["T201", "T202", "T203", "T204"]     # 4 synthetic holdout trips
EXCLUDED_ID = "T301"                               # 1 synthetic excluded trip
ALL_IDS = PACE_IDS + HOLDOUT_IDS + [EXCLUDED_ID]
SYNTHETIC_HOLDOUT_SHA256 = fm.holdout_list_sha256(HOLDOUT_IDS)
SYN = {"expected_holdout_sha256": SYNTHETIC_HOLDOUT_SHA256}
FM6_FILES = {  # decision record section 1.2
    "experiments/e1_lite/freeze.py", "experiments/e1_lite/geometry.py", "experiments/e1_lite/holdout_eval.py",
    "experiments/e1_lite/metrics.py", "experiments/e1_lite/run_e1.py", "src/moto_copilot/contracts/__init__.py",
    "src/moto_copilot/contracts/freeze_manifest.py", "src/moto_copilot/contracts/schemas.py",
    "src/moto_copilot/contracts/validate.py", "src/moto_copilot/ingest/__init__.py",
    "src/moto_copilot/ingest/__main__.py", "src/moto_copilot/ingest/geometry.py", "src/moto_copilot/ingest/gpx.py",
    "src/moto_copilot/ingest/segments.py", "src/moto_copilot/pace/__init__.py", "src/moto_copilot/pace/table.py",
}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


# --- an audit hook that records every file opened (AC(10)) ----------------------------------------
_OPENED: list[str] | None = None


def _audit(event: str, args: tuple) -> None:
    if event == "open" and _OPENED is not None and isinstance(args[0], (str, bytes, os.PathLike)):
        _OPENED.append(os.path.normcase(os.path.abspath(os.fsdecode(args[0]))))


sys.addaudithook(_audit)


def _norm(path) -> str:
    return os.path.normcase(os.path.abspath(os.fspath(path)))


# --- synthetic GPX --------------------------------------------------------------------------------
def _track(trip_no: int) -> list[tuple[float, float, dt.datetime]]:
    """A zig-zag track of about 24 km near 0 N 0 E, one point per second: the heading swings by a turn
    that changes every kilometre (so the curvature varies), at a speed that depends on the trip, with
    one stop of 20 + trip_no seconds after 10 km. The time is a placeholder in the year 2000."""
    speed = 14.0 + (trip_no % 5) * 1.0
    turns = [0.4, 2.0, 6.0, 1.0, 4.0, 9.0]
    start = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(days=trip_no)
    x = y = dist = 0.0
    heading, sign, second, stopped = 90.0, 1, 0, False
    points = [(0.0, 0.0, start)]
    while dist < 24000.0:
        if not stopped and dist >= 10000.0:
            for _ in range(20 + trip_no):
                second += 1
                points.append((x, y, start + dt.timedelta(seconds=second)))
            stopped = True
        turn = turns[(int(dist // 1000) + trip_no) % len(turns)]
        sign = -sign
        heading += sign * turn
        x += speed * math.sin(math.radians(heading))
        y += speed * math.cos(math.radians(heading))
        dist += speed
        second += 1
        points.append((x, y, start + dt.timedelta(seconds=second)))
    return [(math.degrees(py / EARTH_RADIUS_M), math.degrees(px / EARTH_RADIUS_M), t) for px, py, t in points]


def _gpx_text(points) -> str:
    body = "".join(f'<trkpt lat="{lat:.7f}" lon="{lon:.7f}"><time>{t.strftime("%Y-%m-%dT%H:%M:%SZ")}</time></trkpt>'
                   for lat, lon, t in points)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<gpx version="1.1" creator="synthetic-test" xmlns="http://www.topografix.com/GPX/1/1">'
            f"<trk><trkseg>{body}</trkseg></trk></gpx>\n")


@pytest.fixture(scope="module")
def private_rows(tmp_path_factory) -> list[dict]:
    """Private rows of the 16 synthetic pace trips: synthetic GPX -> read_gpx -> build_rows."""
    gpx_dir = tmp_path_factory.mktemp("synthetic_gpx")
    rows: list[dict] = []
    for n, trip_id in enumerate(PACE_IDS, start=1):
        path = gpx_dir / f"synthetic-{n:02d}.gpx"
        path.write_text(_gpx_text(_track(n)), encoding="utf-8")
        points, without_time = read_gpx(path)
        assert without_time == 0
        trip_rows, _ = build_rows(points, trip_id=trip_id, trip_role="pace", route_id=None)
        assert trip_rows
        rows += trip_rows
    return rows


# --- synthetic trip manifest and designation ------------------------------------------------------
def designation(holdout=HOLDOUT_IDS, pace=PACE_IDS, excluded=(EXCLUDED_ID,), **overrides) -> dict:
    """The six keys `designate_holdout.py` writes, for the invented codes."""
    record = {"rule": fm.HOLDOUT_RULE, "k": len(holdout), "holdout": sorted(holdout), "pace": sorted(pace),
              "excluded_pending_ruling": sorted(excluded), "holdout_sha256": fm.holdout_list_sha256(holdout)}
    record.update(overrides)
    return record


def manifest_entries(pace=PACE_IDS, holdout=HOLDOUT_IDS, excluded=(EXCLUDED_ID,)) -> list[dict]:
    """A trip manifest already aligned to the designation (the state R0 expects)."""
    entries = []
    for trip_id in ALL_IDS:
        if trip_id in pace:
            role, status = "pace", "included"
        elif trip_id in holdout:
            role, status = "holdout", "included"
        elif trip_id in excluded:
            role, status = "excluded", "excluded"
        else:
            continue
        entries.append({"trip_id": trip_id, "source_file": f"synthetic-{trip_id}.gpx", "trip_role": role,
                        "route_id": None, "inventory_status": status, "role_status": "confirmed"})
    return entries


def write_json(path: Path, obj) -> Path:
    path.write_text(json.dumps(obj, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


class RolesInputs:
    def __init__(self, base: Path, entries=None, record=None):
        self.base = base
        self.manifest = base / "trip_manifest.json"
        self.designation = base / "holdout_designation.json"
        write_json(self.manifest, {"trips": entries if entries is not None else manifest_entries()})
        write_json(self.designation, record if record is not None else designation())

    def check(self, **expected):
        return pfc.check_roles(self.manifest, self.designation, **{**SYN, **expected})


def failed_codes(result) -> set[str]:
    return {code for code, ok in result.codes.items() if not ok}


def with_role(entries, trip_id, **changes):
    return [{**entry, **changes} if entry["trip_id"] == trip_id else entry for entry in entries]


# --- AC(1): roles ---------------------------------------------------------------------------------
def test_ac1_roles_consistent_synthetic_inputs_pass(tmp_path):
    result = RolesInputs(tmp_path).check()
    assert result.passed and failed_codes(result) == set()
    assert (result.manifest_entries, result.pace, result.holdout, result.other_role) == (21, 16, 4, 1)
    assert result.k == 4 and result.provisional == 0
    assert result.manifest_holdout_sha256 == SYNTHETIC_HOLDOUT_SHA256
    assert result.trip_manifest_sha256 == fm.rule_b_sha256((tmp_path / "trip_manifest.json").read_bytes())
    assert result.designation_sha256 == fm.rule_b_sha256((tmp_path / "holdout_designation.json").read_bytes())


# Each case: (designation overrides or a callable, manifest change, expected-value overrides, exact failed codes).
# Where a case necessarily changes the manifest's holdout entries, M4 (the same source as freeze.py,
# against the same expected hash) fails with it; that follows from the definitions of section 5.1.
def _pace_minus_last():
    return PACE_IDS[:-1]


ROLES_CASES = {
    # D1
    "D1 rule differs": (dict(rule="CR-01 §12"), None, {}, {"D1"}),
    # D2
    "D2 k differs": (dict(k=5), None, {}, {"D2"}),
    "D2 pace list has 15 trips": ("pace15", None, {}, {"D2"}),
    "D2 a duplicate in a list": (dict(excluded_pending_ruling=[EXCLUDED_ID, EXCLUDED_ID]), None,
                                 {"expected_excluded": 2}, {"D2"}),
    "D2 pace and holdout lists intersect": ("intersect", None, {}, {"D2", "M1", "M2", "M4"}),
    # D3
    "D3 the designation's own hash differs": (dict(holdout_sha256="0" * 64), None, {}, {"D3"}),
    "D3 the list hash differs from the expected value": (None, None, {"expected_holdout_sha256": "1" * 64},
                                                         {"D3", "M4"}),
    # M1
    "M1 the excluded trip is missing": (None, "drop_excluded", {}, {"M1"}),
    "M1 a pace trip is missing": (None, "drop_pace", {}, {"M1", "M2", "M3"}),
    "M1 one extra trip": (None, "extra", {}, {"M1"}),
    "M1 a duplicate trip": (None, "duplicate", {}, {"M1"}),
    # M2
    "M2 the excluded trip is pace": (None, "excluded_as_pace", {}, {"M2"}),
    "M2 the excluded trip is holdout": (None, "excluded_as_holdout", {}, {"M2", "M4"}),
    "M2 a pace trip is labelled holdout": (None, "pace_as_holdout", {}, {"M2", "M4"}),
    "M2 a holdout trip is labelled pace": (None, "holdout_as_pace", {}, {"M2", "M4"}),
    # M3
    "M3 a pace trip is not included": (None, "pace_not_included", {}, {"M3"}),
    "M3 the excluded trip is included": (None, "excluded_included", {}, {"M3"}),
}


def _case_inputs(record_change, manifest_change):
    entries = manifest_entries()
    if record_change == "pace15":
        record = designation(pace=_pace_minus_last())
        entries = manifest_entries(pace=_pace_minus_last())
    elif record_change == "intersect":
        holdout = HOLDOUT_IDS[:3] + [PACE_IDS[0]]
        record = designation(holdout=holdout)
        return record, entries, {"expected_holdout_sha256": fm.holdout_list_sha256(holdout)}
    elif isinstance(record_change, dict):
        record = designation(**record_change)
    else:
        record = designation()
    if manifest_change == "drop_excluded":
        entries = [e for e in entries if e["trip_id"] != EXCLUDED_ID]
    elif manifest_change == "drop_pace":
        entries = [e for e in entries if e["trip_id"] != PACE_IDS[-1]]
    elif manifest_change == "extra":
        entries = entries + [{"trip_id": "T999", "source_file": "synthetic-T999.gpx", "trip_role": "excluded",
                              "route_id": None, "inventory_status": "excluded"}]
    elif manifest_change == "duplicate":
        entries = entries + [dict(next(e for e in entries if e["trip_id"] == EXCLUDED_ID))]
    elif manifest_change == "excluded_as_pace":
        entries = with_role(entries, EXCLUDED_ID, trip_role="pace")
    elif manifest_change == "excluded_as_holdout":
        entries = with_role(entries, EXCLUDED_ID, trip_role="holdout")
    elif manifest_change == "pace_as_holdout":
        entries = with_role(entries, PACE_IDS[0], trip_role="holdout")
    elif manifest_change == "holdout_as_pace":
        entries = with_role(entries, HOLDOUT_IDS[0], trip_role="pace")
    elif manifest_change == "pace_not_included":
        entries = with_role(entries, PACE_IDS[0], inventory_status="excluded")
    elif manifest_change == "excluded_included":
        entries = with_role(entries, EXCLUDED_ID, inventory_status="included")
    return record, entries, {}


@pytest.mark.parametrize("case", sorted(ROLES_CASES))
def test_ac1_roles_each_failure_gives_exactly_its_codes(tmp_path, case):
    record_change, manifest_change, expected, codes = ROLES_CASES[case]
    record, entries, extra = _case_inputs(record_change, manifest_change)
    result = RolesInputs(tmp_path, entries, record).check(**{**extra, **expected})
    assert failed_codes(result) == codes
    assert not result.passed
    assert len(result.codes) == 8  # every code is computed and reported (D1-D3, M1-M5; W-PREP-2 added M5)


def test_ac1_every_code_has_a_case_where_only_it_fails():
    alone = {next(iter(codes)) for *_, codes in ROLES_CASES.values() if len(codes) == 1}
    assert alone == {"D1", "D2", "D3", "M1", "M2", "M3"}  # M4 is redundant with D3 + M2 (section 5.1)


def test_ac1_roles_provisional_is_counted_on_pace_and_holdout_only(tmp_path):
    entries = with_role(manifest_entries(), PACE_IDS[0], role_status="provisional")
    entries = with_role(entries, HOLDOUT_IDS[0], role_status="provisional")
    entries = with_role(entries, EXCLUDED_ID, role_status="provisional")
    entries = [{k: v for k, v in e.items() if k != "role_status"} if e["trip_id"] == PACE_IDS[1] else e
               for e in entries]  # role_status may be absent
    result = RolesInputs(tmp_path, entries).check()
    assert result.provisional == 2 and result.passed  # reported, not judged


REFUSED_MANIFESTS = {
    "not an object": [1, 2],
    "no trips key": {"trip": []},
    "trips not a list": {"trips": {}},
    "an entry is not an object": {"trips": ["T101"]},
    "no inventory_status": {"trips": [{"trip_id": "T101", "trip_role": "pace"}]},
    "empty trip_role": {"trips": [{"trip_id": "T101", "trip_role": "", "inventory_status": "included"}]},
}


@pytest.mark.parametrize("name", sorted(REFUSED_MANIFESTS))
def test_ac1_roles_refuses_a_trip_manifest_of_another_shape(tmp_path, name):
    inputs = RolesInputs(tmp_path)
    write_json(inputs.manifest, REFUSED_MANIFESTS[name])
    with pytest.raises(pfc.Refused) as caught:
        inputs.check()
    assert caught.value.reason == "trip_manifest_shape"


REFUSED_DESIGNATIONS = {
    "an extra key": designation(note="x"),
    "a missing key": {k: v for k, v in designation().items() if k != "holdout_sha256"},
    "k is a boolean": designation(k=True),
    "k is a string": designation(k="4"),
    "a list holds a number": {**designation(), "pace": PACE_IDS[:-1] + [116]},
    "holdout is a string": {**designation(), "holdout": "T201"},
}


@pytest.mark.parametrize("name", sorted(REFUSED_DESIGNATIONS))
def test_ac1_roles_refuses_a_designation_of_another_shape(tmp_path, name):
    inputs = RolesInputs(tmp_path, record=REFUSED_DESIGNATIONS[name])
    with pytest.raises(pfc.Refused) as caught:
        inputs.check()
    assert caught.value.reason == "designation_shape"


@pytest.mark.parametrize("text", ['{"trips": [], "trips": []}', '{"trips": [{"x": NaN}]}', "﻿{}", "not json"])
def test_ac1_roles_refuses_input_that_is_not_strict_json(tmp_path, text):
    inputs = RolesInputs(tmp_path)
    inputs.manifest.write_bytes(text.encode("utf-8"))
    with pytest.raises(pfc.Refused) as caught:
        inputs.check()
    assert caught.value.reason == "input_not_strict_json"


def test_ac1_roles_cli_refusal_exits_2_with_nothing_on_standard_output(tmp_path, capsys):
    inputs = RolesInputs(tmp_path, record=designation(k=True))
    code = pfc.main(["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)])
    out, err = capsys.readouterr()
    assert code == 2 and out == ""
    assert err.startswith("refused (designation_shape)")
    _assert_no_private_shapes(err, tmp_path)
    code = pfc.main(["roles", "--trip-manifest", str(tmp_path / "missing.json"),
                     "--designation", str(inputs.designation)])
    out, err = capsys.readouterr()
    assert code == 2 and out == "" and "missing" not in err and str(tmp_path) not in err


# --- AC(2): roles opens only the two given paths ----------------------------------------------------
def test_ac2_roles_opens_lists_and_stats_nothing_but_the_two_inputs(tmp_path, monkeypatch):
    inputs = RolesInputs(tmp_path)
    opened, listed, stated = [], [], []
    real = {"open": builtins.open, "io_open": io.open, "listdir": os.listdir, "scandir": os.scandir,
            "stat": os.stat, "lstat": os.lstat, "iterdir": Path.iterdir}

    def recording_open(file, mode="r", *args, **kwargs):
        opened.append((_norm(file), mode))
        return real["open"](file, mode, *args, **kwargs)

    def recorder(kind, target, name):
        def wrapper(*args, **kwargs):
            target.append((name, args[0] if args else None))
            return real[kind](*args, **kwargs)
        return wrapper

    monkeypatch.setattr(builtins, "open", recording_open)
    monkeypatch.setattr(io, "open", recording_open)
    monkeypatch.setattr(os, "listdir", recorder("listdir", listed, "listdir"))
    monkeypatch.setattr(os, "scandir", recorder("scandir", listed, "scandir"))
    monkeypatch.setattr(os, "stat", recorder("stat", stated, "stat"))
    monkeypatch.setattr(os, "lstat", recorder("lstat", stated, "lstat"))
    monkeypatch.setattr(Path, "iterdir", recorder("iterdir", listed, "iterdir"))
    try:
        result = pfc.check_roles(inputs.manifest, inputs.designation, **SYN)
    finally:
        monkeypatch.undo()
    assert result.passed
    assert opened == [(_norm(inputs.manifest), "rb"), (_norm(inputs.designation), "rb")]
    assert listed == [] and stated == []


# --- AC(3): the real constants ------------------------------------------------------------------------
def test_ac3_module_constants_equal_the_decision_record_values():
    assert str(pfc.EXPECTED_HOLDOUT_SHA256) == "17c33336b06b2fb114b48ae726f1416b6d4c97076776698dddf76689c5c18c02"
    assert (str(pfc.EXPECTED_PACE_TRIPS), str(pfc.EXPECTED_HOLDOUT_TRIPS), str(pfc.EXPECTED_EXCLUDED_TRIPS)) == \
        ("16", "4", "1")
    assert str(pfc.EXPECTED_K) == "4"
    assert str(pfc.MIN_SEGMENTS) == "30"
    assert str(pfc.GREG_LIMIT_PCT) == "10"
    assert str(pfc.MIN_COUNTED_FOLDS) == "3"
    assert pfc.HOLDOUT_RULE == "CR-01 §13 (frozen 2026-11-15)"
    record = RECORD_PATH.read_text(encoding="utf-8")
    assert f"`{pfc.EXPECTED_HOLDOUT_SHA256}`" in record  # section 5.1 D3
    assert "`k = 4`" in record and "`min_segments = 30`" in record


def test_ac3_cli_has_no_option_that_changes_an_expected_value():
    parser = pfc._parser()
    options = {opt for action in parser._actions for opt in action.option_strings}
    sub = next(a for a in parser._actions if isinstance(a, __import__("argparse")._SubParsersAction))
    for command in sub.choices.values():
        options |= {opt for action in command._actions for opt in action.option_strings}
    assert options == {"-h", "--help", "--trip-manifest", "--designation", "--derived", "--out"}


def test_ac3_cli_on_synthetic_inputs_fails_on_d3(tmp_path, capsys):
    inputs = RolesInputs(tmp_path)
    code = pfc.main(["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)])
    out, err = capsys.readouterr()
    assert code == 3 and err == ""
    lines = out.splitlines()
    assert "D3: FAIL" in lines and "verdict: FAIL" in lines
    assert "M4: FAIL" in lines  # the same expected value as D3
    assert [line for line in lines if line.endswith(": FAIL")] == ["D3: FAIL", "M4: FAIL", "verdict: FAIL"]


# --- AC(4): greg -------------------------------------------------------------------------------------
class RowInputs:
    def __init__(self, base: Path, rows, entries=None):
        self.derived = base / "derived_segments_private.json"
        self.manifest = base / "trip_manifest.json"
        write_json(self.derived, {"derived_segments": rows})
        write_json(self.manifest, {"trips": entries if entries is not None else manifest_entries()})

    def args(self) -> list[str]:
        return ["--derived", str(self.derived), "--trip-manifest", str(self.manifest)]


def independent_mean_signed_error(rows: list[dict], trip_ids: list[str]) -> tuple[float, int]:
    """100 x mean of (predicted - actual) / actual over the counted folds, written without loo_folds
    or any other pace.table function (CL-B1-4 items 1 to 6 and SPEC-RESOLUTION-001 1.2)."""
    wanted = set(trip_ids)
    timed = [r for r in rows if r["trip_id"] in wanted and r["trip_role"] == "pace" and r["quality"] == "ok"
             and r["seg_category"] is not None]
    errors = []
    for left_out in sorted(trip_ids):
        others = [r for r in timed if r["trip_id"] != left_out]
        held = [r for r in timed if r["trip_id"] == left_out]
        if not others or not held:
            continue
        curvatures = sorted(r["curvature_deg_per_km"] for r in others)
        n = len(curvatures)
        c1, c2 = round(curvatures[n // 3] / 5) * 5, round(curvatures[2 * n // 3] / 5) * 5

        def category(curvature):
            return "C1" if curvature < c1 else ("C2" if curvature < c2 else "C3")

        groups = defaultdict(list)
        for r in others:
            groups[category(r["curvature_deg_per_km"])].append(r)
        pace = {}
        for name in ("C1", "C2", "C3"):
            segs = groups[name]
            if len(segs) < 30:
                pace[name] = None
                continue
            speeds = sorted(r["length_m"] / r["moving_time_s"] * 3.6 for r in segs)
            mid = len(speeds) // 2
            median = speeds[mid] if len(speeds) % 2 else (speeds[mid - 1] + speeds[mid]) / 2
            ratio = sum(r["short_stop_time_s"] for r in segs) / sum(r["moving_time_s"] for r in segs)
            pace[name] = (round(median, 2), ratio)
        cats = [category(r["curvature_deg_per_km"]) for r in held]
        if any(pace[c] is None for c in cats):
            continue
        actual = sum(r["moving_time_s"] + r["short_stop_time_s"] for r in held)
        predicted = sum(r["length_m"] / (pace[c][0] / 3.6) * (1 + pace[c][1]) for r, c in zip(held, cats))
        errors.append((predicted - actual) / actual)
    return 100 * sum(errors) / len(errors), len(errors)


def test_ac4_greg_mean_equals_an_independent_computation(tmp_path, private_rows):
    inputs = RowInputs(tmp_path, private_rows)
    result = pfc.check_greg(inputs.derived, inputs.manifest)
    expected, counted = independent_mean_signed_error(to_public(private_rows), PACE_IDS)
    assert result.trips == 16 and result.counted_folds == counted >= 3
    assert abs(result.mean_signed_error_pct - expected) <= 1e-9
    assert result.verdict == ("PASS" if -10 <= expected <= 10 else "FAIL")


def _stub_folds(monkeypatch, residuals, uncounted=0):
    folds = [{"trip_id": f"T1{i:02d}", "thresholds": (10, 20), "counted": True, "r": r}
             for i, r in enumerate(residuals)]
    folds += [{"trip_id": "T199", "thresholds": None, "counted": False, "r": None}] * uncounted
    seen = {}

    def stub(rows, trip_ids, min_segments):
        seen.update(trip_ids=list(trip_ids), min_segments=min_segments, n_rows=len(rows))
        return folds
    monkeypatch.setattr(pfc, "loo_folds", stub)
    return seen


@pytest.mark.parametrize("residuals, mean, verdict", [
    ([-0.5] + [0.0] * 9, 10.0, "PASS"),          # e = 1.0 once, 0 nine times: m is exactly +10
    ([1.0] + [0.0] * 4, -10.0, "PASS"),          # e = -0.5 once, 0 four times: m is exactly -10
    ([-0.5 - 1e-9] + [0.0] * 9, None, "FAIL"),   # slightly above +10
    ([1.0 + 1e-9] + [0.0] * 4, None, "FAIL"),    # slightly below -10
    ([0.0, 0.0, 0.0], 0.0, "PASS"),              # 3 counted folds: a verdict
])
def test_ac4_greg_limit_includes_its_end_points(tmp_path, private_rows, monkeypatch, residuals, mean, verdict):
    inputs = RowInputs(tmp_path, private_rows)
    seen = _stub_folds(monkeypatch, residuals, uncounted=2)
    result = pfc.check_greg(inputs.derived, inputs.manifest)
    assert seen["min_segments"] == 30 and seen["trip_ids"] == sorted(PACE_IDS)
    assert result.counted_folds == len(residuals) and result.verdict == verdict
    if mean is not None:
        assert result.mean_signed_error_pct == mean
    else:
        assert abs(result.mean_signed_error_pct) > 10


@pytest.mark.parametrize("verdict, code", [("PASS", 0), ("FAIL", 3)])
def test_ac4_greg_cli_exit_codes(tmp_path, private_rows, monkeypatch, capsys, verdict, code):
    inputs = RowInputs(tmp_path, private_rows)
    _stub_folds(monkeypatch, [0.0] * 3 if verdict == "PASS" else [-0.5] * 3)
    assert pfc.main(["greg"] + inputs.args()) == code
    assert f"verdict: {verdict}" in capsys.readouterr().out.splitlines()


def test_ac4_greg_two_counted_folds_is_inconclusive_without_a_mean(tmp_path, private_rows, monkeypatch, capsys):
    inputs = RowInputs(tmp_path, private_rows)
    _stub_folds(monkeypatch, [0.0, 0.0], uncounted=14)
    result = pfc.check_greg(inputs.derived, inputs.manifest)
    assert result.verdict == "INCONCLUSIVE" and result.mean_signed_error_pct is None
    assert pfc.main(["greg"] + inputs.args()) == 4
    lines = capsys.readouterr().out.splitlines()
    assert "verdict: INCONCLUSIVE" in lines and "counted folds: 2" in lines
    assert "mean signed ride-time error: not reported (fewer than 3 counted folds)" in lines


def _bad_rows(private_rows, kind):
    rows = [dict(r) for r in private_rows]
    if kind == "non-pace row":
        rows[0]["trip_role"] = "holdout"
    elif kind == "two ingest versions":
        for r in rows:
            if r["trip_id"] == PACE_IDS[0]:
                r["ingest_version"] = "ingest-b1-9"
    elif kind == "another ingest version":
        for r in rows:
            r["ingest_version"] = "ingest-b1-9"
    elif kind == "contract 1 violation":
        del rows[0]["length_m"]
    elif kind == "trip set mismatch":
        rows = [r for r in rows if r["trip_id"] != PACE_IDS[0]]
    return rows


@pytest.mark.parametrize("command", ["greg", "scope"])
@pytest.mark.parametrize("kind, reason", [
    ("non-pace row", "non_pace_row"), ("trip set mismatch", "trip_set_mismatch"),
    ("two ingest versions", "contract_violation"), ("another ingest version", "ingest_version"),
    ("contract 1 violation", "contract_violation"),
])
def test_ac4_greg_and_scope_refuse_bad_rows_with_no_result_line(tmp_path, private_rows, capsys, command, kind,
                                                                reason):
    inputs = RowInputs(tmp_path, _bad_rows(private_rows, kind))
    function = pfc.check_greg if command == "greg" else pfc.check_scope
    with pytest.raises(pfc.Refused) as caught:
        function(inputs.derived, inputs.manifest)
    assert caught.value.reason == reason
    assert pfc.main([command] + inputs.args()) == 2
    out, err = capsys.readouterr()
    assert out == "" and err.startswith(f"refused ({reason})")
    _assert_no_private_shapes(err, tmp_path)


def test_ac4_two_ingest_versions_is_refused_even_if_contract_1_allowed_it(tmp_path, private_rows, monkeypatch):
    """The ingest_version rule on its own (contract 1 invariant 2 normally reports it first)."""
    inputs = RowInputs(tmp_path, _bad_rows(private_rows, "two ingest versions"))
    monkeypatch.setattr(pfc, "validate_derived_segments", lambda rows, visibility: [])
    with pytest.raises(pfc.Refused) as caught:
        pfc.check_greg(inputs.derived, inputs.manifest)
    assert caught.value.reason == "ingest_version"


@pytest.mark.parametrize("command", ["greg", "scope"])
@pytest.mark.parametrize("text, reason", [
    ('{"derived_segments": [], "derived_segments": []}', "input_not_strict_json"),
    ('{"derived_segments": [{"length_m": Infinity}]}', "input_not_strict_json"),
    ('{"derived_segments": [{"length_m": 1e999}]}', "input_not_strict_json"),
    ('{"derived_segments": []}', "derived_shape"),
    ('{"derived_segments": [1]}', "derived_shape"),
    ('{"rows": []}', "derived_shape"),
])
def test_ac4_greg_and_scope_refuse_a_derived_table_that_is_not_strict(tmp_path, private_rows, command, text, reason):
    inputs = RowInputs(tmp_path, private_rows)
    inputs.derived.write_bytes(text.encode("utf-8"))
    function = pfc.check_greg if command == "greg" else pfc.check_scope
    with pytest.raises(pfc.Refused) as caught:
        function(inputs.derived, inputs.manifest)
    assert caught.value.reason == reason


@pytest.mark.parametrize("command", ["greg", "scope"])
def test_ac4_greg_and_scope_refuse_a_trip_listed_twice_or_another_trip_count(tmp_path, private_rows, command):
    function = pfc.check_greg if command == "greg" else pfc.check_scope
    twice = manifest_entries() + [dict(manifest_entries()[0])]
    inputs = RowInputs(tmp_path, private_rows, twice)
    with pytest.raises(pfc.Refused) as caught:
        function(inputs.derived, inputs.manifest)
    assert caught.value.reason == "trip_manifest_shape"
    with pytest.raises(pfc.Refused) as caught:
        function(RowInputs(tmp_path, private_rows).derived, inputs.manifest.with_name("trip_manifest.json"),
                 expected_pace_trips=15)
    assert caught.value.reason == "pace_trip_count"


# --- AC(5): no file written, no network ---------------------------------------------------------------
def _snapshot(base: Path) -> dict[str, bytes]:
    return {str(p.relative_to(base)): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()}


@pytest.mark.parametrize("command", ["roles", "greg", "scope"])
def test_ac5_roles_greg_and_scope_write_nothing(tmp_path, private_rows, monkeypatch, capsys, command):
    if command == "roles":
        inputs = RolesInputs(tmp_path)
        argv = ["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)]
    else:
        argv = [command] + RowInputs(tmp_path, private_rows).args()
    before = _snapshot(tmp_path)
    modes = []
    real_open = builtins.open

    def recording_open(file, mode="r", *args, **kwargs):
        modes.append(mode)
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", recording_open)
    monkeypatch.setattr(io, "open", recording_open)
    try:
        code = pfc.main(argv)
    finally:
        monkeypatch.undo()
    assert code in (0, 3, 4)
    assert _snapshot(tmp_path) == before
    assert modes and [m for m in modes if set(m) & set("wxa+")] == []
    capsys.readouterr()


def test_ac5_sockets_are_blocked():
    with pytest.raises(AssertionError, match="network"):
        socket.create_connection(("localhost", 9))


# --- AC(6): standard output whitelist ----------------------------------------------------------------
HEX = r"[0-9a-f]{64}"
ROLES_WHITELIST = [re.escape(pfc.ROLES_LABEL), r"manifest entries: \d+", r"pace: \d+", r"holdout: \d+",
                   r"other role: \d+", r"trip_role null: \d+", r"trip_role absent: \d+",
                   r"no-role entries in designation excluded_pending_ruling: \d+",
                   r"no-role entries in designation pace or holdout: \d+",
                   r"no-role entries not in designation: \d+",
                   r"no-role entries with inventory_status included: \d+",
                   r"provisional role_status: \d+", r"k: -?\d+",
                   rf"holdout list sha256 \(trip manifest\): ({HEX}|not computable)",
                   rf"trip manifest sha256 \(rule B\): {HEX}", rf"holdout designation sha256 \(rule B\): {HEX}",
                   *[rf"{code}: (OK|FAIL)" for code in pfc.CODES], r"verdict: (PASS|FAIL)"]
GREG_WHITELIST = [re.escape(pfc.GREG_LABEL), r"trips: \d+", r"counted folds: \d+",
                  r"mean signed ride-time error: ([+-]\d+\.\d%|not reported \(fewer than 3 counted folds\))",
                  r"limit: ±10%", r"verdict: (PASS|FAIL|INCONCLUSIVE)",
                  rf"derived segment table sha256 \(rule B\): {HEX}", rf"trip manifest sha256 \(rule B\): {HEX}"]
_CATEGORY_LINE = (r"C[123]: segments \d+, trips \d+(, length share \d+\.\d%, moving speed km/h median \d+\.\d, "
                  r"Q1 \d+\.\d, Q3 \d+\.\d| \(fewer than 3 trips or fewer than 2 segments: counts only\))")
SCOPE_WHITELIST = [re.escape(pfc.SCOPE_LABEL), r"category_scheme: curv-tercile-\d+-\d+",
                   _CATEGORY_LINE.replace("C[123]", "C1"), _CATEGORY_LINE.replace("C[123]", "C2"),
                   _CATEGORY_LINE.replace("C[123]", "C3")]
ALIGN_WHITELIST = [r"entries: \d+", r"pace: \d+", r"holdout: \d+", r"excluded: \d+", r"trip_role changed: \d+",
                   rf"aligned trip manifest sha256 \(rule B\): {HEX}"]
_DATE_OR_TIME = re.compile(r"[0-9]{4}[-/._]?[0-9]{2}[-/._]?[0-9]{2}|[0-9]{1,2}:[0-9]{2}")


def _assert_no_private_shapes(text: str, base: Path, labels=()) -> None:
    for label in labels:  # the labels the record fixes carry a date and a record id; nothing else may
        text = text.replace(label, "")
    text = re.sub(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", "<sha256>", text)  # the SHA-256 values the record lists
    assert not re.search(r"[Tt][0-9]{3}", text), text
    assert not _DATE_OR_TIME.search(text), text
    assert str(base) not in text and base.name not in text
    assert not re.search(r"\.(json|gpx|fit)\b", text, re.IGNORECASE), text
    assert "/" not in text.replace("km/h", "") and "\\" not in text


def _assert_whitelist(out: str, whitelist: list[str], base: Path, label: str | None) -> list[str]:
    lines = out.splitlines()
    assert len(lines) == len(whitelist), lines
    for line, pattern in zip(lines, whitelist):
        assert re.fullmatch(pattern, line), (pattern, line)
    _assert_no_private_shapes(out, base, labels=[label] if label else [])
    if label:
        assert "not an E1 Lite result" in lines[0]
    return lines


def test_ac6_roles_output_is_the_whitelist(tmp_path, capsys):
    inputs = RolesInputs(tmp_path)
    pfc.main(["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)])
    _assert_whitelist(capsys.readouterr().out, ROLES_WHITELIST, tmp_path, pfc.ROLES_LABEL)


def test_ac6_roles_output_on_a_manifest_whose_holdout_hash_cannot_be_computed(tmp_path, capsys):
    entries = manifest_entries() + [dict(manifest_entries(pace=(), excluded=())[0])]  # a holdout trip twice
    inputs = RolesInputs(tmp_path, entries)
    assert pfc.main(["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)]) == 3
    lines = _assert_whitelist(capsys.readouterr().out, ROLES_WHITELIST, tmp_path, pfc.ROLES_LABEL)
    assert "holdout list sha256 (trip manifest): not computable" in lines


def test_ac6_greg_output_is_the_whitelist(tmp_path, private_rows, capsys):
    inputs = RowInputs(tmp_path, private_rows)
    assert pfc.main(["greg"] + inputs.args()) in (0, 3)
    _assert_whitelist(capsys.readouterr().out, GREG_WHITELIST, tmp_path, pfc.GREG_LABEL)


def test_ac6_greg_inconclusive_output_is_the_whitelist(tmp_path, private_rows, monkeypatch, capsys):
    _stub_folds(monkeypatch, [0.1], uncounted=15)
    assert pfc.main(["greg"] + RowInputs(tmp_path, private_rows).args()) == 4
    _assert_whitelist(capsys.readouterr().out, GREG_WHITELIST, tmp_path, pfc.GREG_LABEL)


def test_ac6_scope_output_is_the_whitelist(tmp_path, private_rows, capsys):
    assert pfc.main(["scope"] + RowInputs(tmp_path, private_rows).args()) == 0
    _assert_whitelist(capsys.readouterr().out, SCOPE_WHITELIST, tmp_path, pfc.SCOPE_LABEL)


def test_ac6_align_output_is_the_whitelist(tmp_path, capsys):
    inputs = RolesInputs(tmp_path, with_role(manifest_entries(), EXCLUDED_ID, trip_role="holdout"))
    out_path = tmp_path / "aligned.json"
    pfc_main_align = ["align-roles", "--trip-manifest", str(inputs.manifest), "--designation",
                      str(inputs.designation), "--out", str(out_path)]
    # the CLI uses the real expected hash, so synthetic inputs are refused on D3: nothing is written
    assert pfc.main(pfc_main_align) == 2
    out, err = capsys.readouterr()
    assert out == "" and err.startswith("refused (not_alignable): D3 not OK") and not out_path.exists()
    # the output lines of a successful alignment (synthetic expected values through the core function)
    result = pfc.align_roles(inputs.manifest, inputs.designation, out_path, **SYN)
    text = "\n".join(pfc.align_lines(result)) + "\n"
    _assert_whitelist(text, ALIGN_WHITELIST, tmp_path, None)


def test_ac6_argument_errors_never_echo_what_was_typed(tmp_path, capsys):
    for argv in (["roles", "--trip-manifest", "T101-secret.json"],
                 ["roles", "--trip-manifest", "a", "--designation", "b", "--bogus", "T102"],
                 ["T103"], [], ["greg", "--derived", "T104"]):
        with pytest.raises(SystemExit) as caught:
            pfc.main(argv)
        assert caught.value.code == 2
        out, err = capsys.readouterr()
        assert out == "" and err.startswith("refused (invalid_arguments)")
        assert "T10" not in err and "secret" not in err and "bogus" not in err


def test_ac6_an_unexpected_error_prints_its_type_only(tmp_path, monkeypatch, capsys):
    def explode(*args, **kwargs):
        raise RuntimeError(f"T101 at {tmp_path}")
    monkeypatch.setattr(pfc, "check_roles", explode)
    assert pfc.main(["roles", "--trip-manifest", "a", "--designation", "b"]) == 2
    out, err = capsys.readouterr()
    assert out == "" and err.strip() == "refused (unexpected_error): RuntimeError"


# --- AC(7): scope -------------------------------------------------------------------------------------
def _inclusive_quartiles(values: list[float]) -> tuple[float, float]:
    """Q1 and Q3 by linear interpolation at (n - 1) x i / 4 (the "inclusive" definition)."""
    data = sorted(values)
    out = []
    for i in (1, 3):
        position = (len(data) - 1) * i / 4
        low = math.floor(position)
        high = min(low + 1, len(data) - 1)
        out.append(data[low] + (data[high] - data[low]) * (position - low))
    return out[0], out[1]


def test_ac7_scope_category_scheme_equals_the_pace_table_header(tmp_path, private_rows):
    result = pfc.check_scope(*_paths(RowInputs(tmp_path, private_rows)))
    header, _ = build_pace_table(to_public(private_rows), sorted(PACE_IDS), pace_version="research-01",
                                 min_segments=30, built_at=dt.datetime(2026, 11, 20, tzinfo=TAIPEI))
    assert result.category_scheme == header["category_scheme"]


def _paths(inputs: RowInputs):
    return inputs.derived, inputs.manifest


def test_ac7_scope_aggregates_equal_an_independent_computation(tmp_path, private_rows):
    result = pfc.check_scope(*_paths(RowInputs(tmp_path, private_rows)))
    public = to_public(private_rows)
    timed = [r for r in public if r["quality"] == "ok" and r["seg_category"] is not None]
    c1, c2 = (int(v) for v in result.category_scheme.split("-")[2:])
    curvatures = sorted(r["curvature_deg_per_km"] for r in timed)
    n = len(curvatures)
    assert (c1, c2) == (round(curvatures[n // 3] / 5) * 5, round(curvatures[2 * n // 3] / 5) * 5)
    total = sum(r["length_m"] for r in timed)
    by_name = {s.category: s for s in result.categories}
    assert list(by_name) == ["C1", "C2", "C3"]
    for name, test in (("C1", lambda c: c < c1), ("C2", lambda c: c1 <= c < c2), ("C3", lambda c: c >= c2)):
        rows = [r for r in timed if test(r["curvature_deg_per_km"])]
        speeds = sorted(r["length_m"] / r["moving_time_s"] * 3.6 for r in rows)
        s = by_name[name]
        assert s.segments == len(rows) and s.trips == len({r["trip_id"] for r in rows})
        assert not s.counts_only
        assert abs(s.length_share_pct - 100 * sum(r["length_m"] for r in rows) / total) <= 1e-9
        mid = len(speeds) // 2
        median = speeds[mid] if len(speeds) % 2 else (speeds[mid - 1] + speeds[mid]) / 2
        q1, q3 = _inclusive_quartiles(speeds)
        assert abs(s.speed_median_kmh - median) <= 1e-9
        assert abs(s.speed_q1_kmh - q1) <= 1e-9 and abs(s.speed_q3_kmh - q3) <= 1e-9
    assert sum(s.segments for s in result.categories) == len(timed)


def test_ac7_scope_a_category_with_fewer_than_3_trips_has_counts_only(tmp_path, private_rows, capsys):
    """Four synthetic trips; two segments (of two trips) at curvature 0, all others at 100, so the
    thresholds are 100 / 100: C1 holds 2 segments of 2 trips, C2 none, C3 the rest."""
    ids = PACE_IDS[:4]
    rows = []
    for trip_id in ids:
        trip_rows = [dict(r) for r in private_rows if r["trip_id"] == trip_id]
        for r in trip_rows:
            if r["quality"] == "ok" and r["seg_category"] is not None:
                r["curvature_deg_per_km"] = 100.0
        rows += trip_rows
    for trip_id in ids[:2]:
        first = next(r for r in rows if r["trip_id"] == trip_id and r["quality"] == "ok" and r["seg_category"])
        first["curvature_deg_per_km"] = 0.0
    inputs = RowInputs(tmp_path, rows, manifest_entries(pace=ids))
    result = pfc.check_scope(*_paths(inputs), expected_pace_trips=4)
    by_name = {s.category: s for s in result.categories}
    assert result.category_scheme == "curv-tercile-100-100"
    assert (by_name["C1"].segments, by_name["C1"].trips, by_name["C1"].counts_only) == (2, 2, True)
    assert (by_name["C2"].segments, by_name["C2"].trips, by_name["C2"].counts_only) == (0, 0, True)
    assert by_name["C3"].trips == 4 and not by_name["C3"].counts_only
    for s in (by_name["C1"], by_name["C2"]):
        assert s.length_share_pct is s.speed_median_kmh is s.speed_q1_kmh is s.speed_q3_kmh is None
    lines = pfc.scope_lines(result)
    assert lines[2] == "C1: segments 2, trips 2 (fewer than 3 trips or fewer than 2 segments: counts only)"
    assert lines[3] == "C2: segments 0, trips 0 (fewer than 3 trips or fewer than 2 segments: counts only)"


# --- AC(8): align-roles -------------------------------------------------------------------------------
def _stale_entries() -> list[dict]:
    """Roles as they might be before CR-01 section 13 was applied: two holdout and two pace trips
    swapped, and the excluded trip still labelled holdout."""
    entries = manifest_entries()
    for a, b in ((PACE_IDS[0], HOLDOUT_IDS[0]), (PACE_IDS[1], HOLDOUT_IDS[1])):
        entries = with_role(entries, a, trip_role="holdout")
        entries = with_role(entries, b, trip_role="pace")
    return with_role(entries, EXCLUDED_ID, trip_role="holdout", role_status="provisional")


def test_ac8_align_changes_only_trip_role_and_then_roles_passes(tmp_path):
    inputs = RolesInputs(tmp_path, _stale_entries())
    before = inputs.check()
    assert failed_codes(before) == {"M2", "M4"}
    out_path = tmp_path / "aligned.json"
    result = pfc.align_roles(inputs.manifest, inputs.designation, out_path, **SYN)
    assert (result.entries, result.pace, result.holdout, result.excluded, result.changed) == (21, 16, 4, 1, 5)
    data = out_path.read_bytes()
    assert result.sha256 == fm.rule_b_sha256(data)
    assert b"\r" not in data and data.endswith(b"\n")
    new = json.loads(data.decode("utf-8"))
    old = json.loads(inputs.manifest.read_text(encoding="utf-8"))
    assert data.decode("utf-8") == json.dumps(new, ensure_ascii=False, indent=2) + "\n"
    assert list(new) == list(old) and len(new["trips"]) == len(old["trips"])
    for o, n in zip(old["trips"], new["trips"]):
        assert list(o) == list(n)  # same fields in the same order
        assert {k: v for k, v in o.items() if k != "trip_role"} == {k: v for k, v in n.items() if k != "trip_role"}
        expected = ("pace" if o["trip_id"] in PACE_IDS else "holdout" if o["trip_id"] in HOLDOUT_IDS else "excluded")
        assert n["trip_role"] == expected
    after = pfc.check_roles(out_path, inputs.designation, **SYN)
    assert after.passed


def test_ac8_align_keeps_non_ascii_text_and_every_other_value(tmp_path):
    entries = [dict(e, note="合成 ✓", extra={"n": 1.5, "flag": None}) for e in _stale_entries()]
    inputs = RolesInputs(tmp_path, entries)
    out_path = tmp_path / "aligned.json"
    pfc.align_roles(inputs.manifest, inputs.designation, out_path, **SYN)
    text = out_path.read_text(encoding="utf-8")
    assert "合成 ✓" in text
    assert [e["extra"] for e in json.loads(text)["trips"]] == [{"n": 1.5, "flag": None}] * 21


@pytest.mark.parametrize("record, entries, codes", [
    (designation(rule="other"), None, "D1"),
    (designation(k=3), None, "D2"),
    (designation(holdout_sha256="0" * 64), None, "D3"),
    (designation(), [e for e in manifest_entries() if e["trip_id"] != EXCLUDED_ID], "M1"),
])
def test_ac8_align_refuses_unless_d1_to_d3_and_m1_hold_and_writes_nothing(tmp_path, capsys, record, entries, codes):
    inputs = RolesInputs(tmp_path, entries, record)
    before = _snapshot(tmp_path)
    with pytest.raises(pfc.Refused) as caught:
        pfc.align_roles(inputs.manifest, inputs.designation, tmp_path / "aligned.json", **SYN)
    assert caught.value.reason == "not_alignable" and codes in str(caught.value)
    assert _snapshot(tmp_path) == before


def test_ac8_align_does_not_touch_an_existing_output(tmp_path):
    inputs = RolesInputs(tmp_path, _stale_entries())
    out_path = tmp_path / "aligned.json"
    out_path.write_bytes(b"existing bytes\r\n")
    with pytest.raises(pfc.Refused) as caught:
        pfc.align_roles(inputs.manifest, inputs.designation, out_path, **SYN)
    assert caught.value.reason == "output_exists"
    assert out_path.read_bytes() == b"existing bytes\r\n"
    original = inputs.manifest.read_bytes()
    with pytest.raises(pfc.Refused):
        pfc.align_roles(inputs.manifest, inputs.designation, inputs.manifest, **SYN)  # never over its input
    assert inputs.manifest.read_bytes() == original


def test_ac8_align_refuses_when_the_output_folder_does_not_exist(tmp_path):
    inputs = RolesInputs(tmp_path, _stale_entries())
    before = _snapshot(tmp_path)
    with pytest.raises(pfc.Refused) as caught:
        pfc.align_roles(inputs.manifest, inputs.designation, tmp_path / "missing" / "aligned.json", **SYN)
    assert caught.value.reason == "output_unwritable"
    assert _snapshot(tmp_path) == before and not (tmp_path / "missing").exists()


# --- AC(9): imports and calls ---------------------------------------------------------------------------
FORBIDDEN_MODULES = ("moto_copilot.ingest.gpx", "moto_copilot.routing", "experiments.e1_lite", "experiments.cr01_checks",
                     "socket", "urllib", "http")


def test_ac9_the_module_imports_no_gpx_reader_network_or_other_experiment():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    modules, names, called = set(), set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules |= {alias.name for alias in node.names}
            names |= {(alias.asname or alias.name).split(".")[-1] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            modules.add(node.module or "")
            names |= {alias.name for alias in node.names} | {alias.asname for alias in node.names if alias.asname}
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                called.add(f"{func.value.id}.{func.attr}")
            called.add(func.id if isinstance(func, ast.Name) else getattr(func, "attr", ""))
    assert "read_gpx" not in names and "read_gpx" not in called
    assert not [m for m in modules if m == m.split(".")[0] and m in FORBIDDEN_MODULES], modules
    assert not [m for m in modules if any(m == f or m.startswith(f + ".") for f in FORBIDDEN_MODULES)], modules
    assert not {"os.listdir", "listdir", "glob", "iglob", "os.scandir", "scandir"} & called, called
    assert "glob" not in modules and "os" not in modules
    assert modules <= {"__future__", "argparse", "copy", "json", "math", "re", "statistics", "sys", "dataclasses",
                       "pathlib", "moto_copilot.contracts", "moto_copilot.contracts.freeze_manifest",
                       "moto_copilot.ingest.segments", "moto_copilot.pace.table"}, modules


def test_ac9_no_constant_names_a_private_path_or_a_gpx_file():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    constants = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert not [c for c in constants if re.search(r"(^|[^A-Za-z])data[/\\]", c) or ".gpx" in c.lower()]
    for action in pfc._parser()._actions:
        assert action.default in (None, False, argparse_suppress()), action


def argparse_suppress():
    import argparse
    return argparse.SUPPRESS


# --- AC(10): the synthetic rehearsal of section 9 -----------------------------------------------------
@pytest.fixture
def freeze_mod():
    return _load("e1_prep_rehearsal_freeze", REPO_ROOT / "experiments" / "e1_lite" / "freeze.py")


REPO_FREEZE_DIR = REPO_ROOT / "experiments" / "freeze"


def freeze_dir_snapshot(directory: Path):
    """Whether `directory` exists, and every file below it (relative POSIX path) with the SHA-256 of
    its raw bytes. A rehearsal must leave this exactly as it found it: no file added, removed or
    changed, and a folder that was absent stays absent."""
    if not directory.exists():
        return False, {}
    files = {}
    for folder, _, names in os.walk(directory):
        for name in names:
            path = Path(folder) / name
            files[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return True, files


def test_freeze_dir_snapshot_detects_any_change(tmp_path):
    """Mutation check of the snapshot used by the rehearsals, on a synthetic copy only."""
    copy = tmp_path / "freeze"
    assert freeze_dir_snapshot(copy) == (False, {})
    copy.mkdir()
    assert freeze_dir_snapshot(copy) == (True, {})
    (copy / "FM-20991231-01.json").write_bytes(b'{"synthetic": true}\n')
    before = freeze_dir_snapshot(copy)
    assert before == freeze_dir_snapshot(copy)
    (copy / "FM-20991231-02.json").write_bytes(b"{}\n")                    # a stray file
    assert freeze_dir_snapshot(copy) != before
    (copy / "FM-20991231-02.json").unlink()
    assert freeze_dir_snapshot(copy) == before
    (copy / "FM-20991231-01.json").write_bytes(b'{"synthetic": false}\n')  # a changed file
    assert freeze_dir_snapshot(copy) != before
    (copy / "FM-20991231-01.json").unlink()                                 # a removed file
    assert freeze_dir_snapshot(copy) != before
    (copy / "nested").mkdir()
    (copy / "nested" / "x.json").write_bytes(b"{}\n")                        # a file in a subfolder
    assert freeze_dir_snapshot(copy) == (True, {"nested/x.json": hashlib.sha256(b"{}\n").hexdigest()})


def test_ac10_synthetic_rehearsal_of_the_freeze_procedure(tmp_path, freeze_mod, monkeypatch, capsys):
    """Section 9 steps 2 to 7 on synthetic data: roles -> ingest (with --manifest) -> greg -> scope ->
    freeze.freeze (synthetic, no landmarks) -> read_manifest and verify_freeze. The holdout and the
    excluded synthetic GPX files are never opened (their content is not GPX, so a read would also fail)."""
    global _OPENED
    gpx_dir, out = tmp_path / "gpx", tmp_path / "e1_freeze"
    rebuild, frozen, manifests = out / "rebuild", out / "frozen", tmp_path / "manifests"
    for d in (gpx_dir, out, frozen, manifests):
        d.mkdir()
    entries = manifest_entries()
    for n, trip_id in enumerate(ALL_IDS, start=1):
        path = gpx_dir / f"synthetic-{trip_id}.gpx"
        path.write_text(_gpx_text(_track(n)) if trip_id in PACE_IDS else "not a GPX file\n", encoding="utf-8")
    untouchable = {_norm(gpx_dir / f"synthetic-{t}.gpx") for t in HOLDOUT_IDS + [EXCLUDED_ID]}
    trip_manifest = write_json(tmp_path / "trip_manifest.json", {"trips": entries})
    record = write_json(tmp_path / "holdout_designation.json", designation())
    stated = []
    real_stat, real_lstat = os.stat, os.lstat

    def stat(path, *args, **kwargs):
        stated.append(_norm(path) if isinstance(path, (str, os.PathLike)) else path)
        return real_stat(path, *args, **kwargs)

    def lstat(path, *args, **kwargs):
        stated.append(_norm(path) if isinstance(path, (str, os.PathLike)) else path)
        return real_lstat(path, *args, **kwargs)

    repo_freeze_before = freeze_dir_snapshot(REPO_FREEZE_DIR)
    _OPENED = []
    monkeypatch.setattr(os, "stat", stat)
    monkeypatch.setattr(os, "lstat", lstat)
    try:
        # S1 R0 (synthetic expected values through the core function)
        roles = pfc.check_roles(trip_manifest, record, **SYN)
        assert roles.passed
        assert not [p for p in _OPENED if p.endswith(".gpx")], "a GPX file was opened before R0 passed"
        # S2 G-8: the ingest command line with --manifest
        code = ingest_cli.main(["--gpx-dir", str(gpx_dir), "--out", str(rebuild), "--manifest", str(trip_manifest)])
        ingest_out = capsys.readouterr().out
        assert code == 0
        summary = next(line for line in ingest_out.splitlines() if line.startswith("ingest "))
        assert f"ingest {IngestParams().ingest_version}" in summary
        assert "pace trips: 16" in summary and "non-pace entries not opened: 5" in summary
        assert [line for line in ingest_out.splitlines() if line.startswith("contract check (")] == [
            "contract check (private): OK", "contract check (public): OK", "contract check (pair): OK"]
        assert not [line for line in ingest_out.splitlines() if line.startswith("refused:")]
        derived = rebuild / "derived_segments_private.json"
        # S3 G-REG and S4 AQ-1 (the pace trip count is 16, the real constant)
        greg = pfc.check_greg(derived, trip_manifest)
        assert greg.trips == 16 and greg.counted_folds >= 3
        assert greg.verdict == ("PASS" if -10 <= greg.mean_signed_error_pct <= 10 else "FAIL")
        assert greg.verdict == "PASS", "the synthetic rehearsal is built to pass G-REG"
        scope = pfc.check_scope(derived, trip_manifest)
        assert sum(s.segments for s in scope.categories) > 0
        # S5 freeze.py (synthetic: data_origin synthetic, no landmarks, outputs under tmp_path)
        now = dt.datetime(2026, 11, 20, 9, 0, tzinfo=TAIPEI)
        manifest_path = manifests / "FM-20261120-01.json"
        result = freeze_mod.freeze(derived_path=derived, trip_manifest_path=trip_manifest, out_dir=frozen,
                                   research_number=1, plan_path=REPO_ROOT / "experiments" / "e1_lite" /
                                   "ANALYSIS_PLAN.md", plan_id="E1-AP-v1", manifest_id="FM-20261120-01",
                                   manifest_path=manifest_path, landmarks_path=None, landmarks_basis=None,
                                   data_origin="synthetic", repo_root=REPO_ROOT, now=now)
        assert (result.pace_trips, result.holdout_trips) == (16, 4)
        # S6 the checks after the freeze
        loaded = fm.read_manifest(manifest_path)
        m = loaded.manifest
        fm.verify_freeze(m, frozen, REPO_ROOT)
        fm.verify_landmarks_file(m, None)
    finally:
        opened, _OPENED = _OPENED, None
        monkeypatch.undo()
    assert m["holdout"] == {"count": 4, "list_sha256": SYNTHETIC_HOLDOUT_SHA256, "rule": fm.HOLDOUT_RULE}
    assert m["holdout"]["list_sha256"] == roles.manifest_holdout_sha256
    assert m["landmarks"] is None and m["data_origin"] == "synthetic" and m["route_snapshots"] == []
    assert m["analysis_plans"]["e1"] == {"plan_id": "E1-AP-v1", "path": "experiments/e1_lite/ANALYSIS_PLAN.md",
                                         "sha256": "1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf"}
    assert set(m["code"]["files"]) == FM6_FILES and len(m["code"]["files"]) == 16
    assert m["research_pace"]["min_segments"] == 30 and m["research_pace"]["method"] == "median_unweighted"
    assert m["research_pace"]["n_trips"] == 16
    assert not set(opened) & untouchable, "a holdout or excluded synthetic GPX file was opened"
    assert not set(stated) & untouchable, "a holdout or excluded synthetic GPX file was stat-ed"
    assert {_norm(gpx_dir / f"synthetic-{t}.gpx") for t in PACE_IDS} <= set(opened)
    assert freeze_dir_snapshot(REPO_FREEZE_DIR) == repo_freeze_before, \
        "the rehearsal added, removed or changed something in the repository's experiments/freeze"


# =====================================================================================================
# W-PREP-2 (decision-20261120-e1-freeze-r0-shape sections 1 to 3): trip_role null or absent.
# The manifests below copy the structure `experiments/m1b_spike/run_m1b.py` writes: a top-level
# `note` and `trips`; the excluded entry has inventory_status "excluded", trip_role null, route_id
# null and exclusion_reason, and no role_status; every other entry has role_status. The codes and
# the texts are synthetic.
# =====================================================================================================
ABSENT = object()  # a trip_role key that is not there at all


def m1b_manifest(roles: dict | None = None) -> dict:
    """A synthetic manifest in the run_m1b.py format. `roles` overrides trip_role per trip (None for
    JSON null, ABSENT to drop the key); by default pace and holdout trips carry their designation
    role and the excluded trip has trip_role null."""
    roles = roles or {}
    trips = []
    for trip_id in ALL_IDS:
        if trip_id == EXCLUDED_ID:
            entry = {"trip_id": trip_id, "source_file": f"synthetic-{trip_id}.gpx", "inventory_status": "excluded",
                     "trip_role": None, "route_id": None, "exclusion_reason": "synthetic exclusion reason"}
        else:
            entry = {"trip_id": trip_id, "source_file": f"synthetic-{trip_id}.gpx", "inventory_status": "included",
                     "trip_role": "pace" if trip_id in PACE_IDS else "holdout", "route_id": None,
                     "role_status": "synthetic: assigned by rule"}
        if trip_id in roles:
            if roles[trip_id] is ABSENT:
                del entry["trip_role"]
            else:
                entry["trip_role"] = roles[trip_id]
        trips.append(entry)
    return {"note": "SYNTHETIC. The structure of run_m1b.py; not an inventory.", "trips": trips}


def _spike_roles() -> dict:
    """Spike-era roles: two old holdout trips (pace in the designation) are holdout, the four new
    holdout trips are pace; the excluded trip stays null."""
    roles = {trip_id: "holdout" for trip_id in PACE_IDS[:2]}
    roles.update({trip_id: "pace" for trip_id in HOLDOUT_IDS})
    return roles


NULL_ROLE_CASES = {
    "excluded trip_role null": ({}, {"M5"}),
    "excluded trip_role key absent": ({EXCLUDED_ID: ABSENT}, {"M5"}),
    "spike roles and excluded null": (_spike_roles(), {"M2", "M4", "M5"}),
    "a pace trip_role null": ({PACE_IDS[0]: None}, {"M2", "M5"}),
    "a holdout trip_role null": ({HOLDOUT_IDS[0]: None}, {"M2", "M4", "M5"}),
    "a pace trip_role key absent": ({PACE_IDS[0]: ABSENT}, {"M2", "M5"}),
    "every role a correct string": ({EXCLUDED_ID: "excluded"}, set()),
}


class M1bInputs(RolesInputs):
    def __init__(self, base: Path, roles: dict | None = None, record=None):
        super().__init__(base, record=record)
        self.manifest_obj = m1b_manifest(roles)
        write_json(self.manifest, self.manifest_obj)

    def argv(self, command="roles") -> list[str]:
        return [command, "--trip-manifest", str(self.manifest), "--designation", str(self.designation)]


def independent_diagnostics(manifest: dict, record: dict) -> dict[str, int]:
    """CL-R0-3 item 1, counted without the module."""
    entries = manifest["trips"]
    no_role = [e for e in entries if e.get("trip_role") is None]
    pace_or_holdout = set(record["pace"]) | set(record["holdout"])
    excluded = set(record["excluded_pending_ruling"])
    return {
        "other role": sum(1 for e in entries if isinstance(e.get("trip_role"), str)
                          and e["trip_role"] not in ("pace", "holdout")),
        "trip_role null": sum(1 for e in entries if "trip_role" in e and e["trip_role"] is None),
        "trip_role absent": sum(1 for e in entries if "trip_role" not in e),
        "no-role entries in designation excluded_pending_ruling": sum(1 for e in no_role if e["trip_id"] in excluded),
        "no-role entries in designation pace or holdout": sum(1 for e in no_role if e["trip_id"] in pace_or_holdout),
        "no-role entries not in designation": sum(1 for e in no_role
                                                  if e["trip_id"] not in pace_or_holdout | excluded),
        "no-role entries with inventory_status included": sum(1 for e in no_role
                                                              if e["inventory_status"] == "included"),
    }


DIAGNOSTIC_NAMES = ["trip_role null", "trip_role absent", "no-role entries in designation excluded_pending_ruling",
                    "no-role entries in designation pace or holdout", "no-role entries not in designation",
                    "no-role entries with inventory_status included"]


# --- AC(1): the corrected shape rule ------------------------------------------------------------------
@pytest.mark.parametrize("roles", [{EXCLUDED_ID: None}, {EXCLUDED_ID: ABSENT}, {PACE_IDS[0]: None},
                                   {HOLDOUT_IDS[0]: ABSENT}])
def test_prep2_ac1_a_null_or_absent_trip_role_is_not_refused(tmp_path, roles):
    inputs = M1bInputs(tmp_path, roles)
    result = inputs.check()
    assert len(result.codes) == 8 and not result.codes["M5"]


@pytest.mark.parametrize("command", ["roles", "align-roles"])
@pytest.mark.parametrize("value", ["", 0, 1.5, True, False, [], ["pace"], {}, {"role": "pace"}])
def test_prep2_ac1_a_trip_role_of_another_type_or_empty_is_refused(tmp_path, capsys, command, value):
    inputs = M1bInputs(tmp_path, {EXCLUDED_ID: value})
    function = pfc.check_roles if command == "roles" else (
        lambda m, d, **kw: pfc.align_roles(m, d, tmp_path / "aligned.json", **kw))
    with pytest.raises(pfc.Refused) as caught:
        function(inputs.manifest, inputs.designation, **SYN)
    assert caught.value.reason == "trip_manifest_shape"
    argv = inputs.argv(command) + (["--out", str(tmp_path / "aligned.json")] if command == "align-roles" else [])
    assert pfc.main(argv) == 2
    out, err = capsys.readouterr()
    assert out == ""
    lines = err.splitlines()
    assert len(lines) == 2 and lines[0].startswith("refused (trip_manifest_shape)")
    assert lines[1] == "shape problems (entries): trip_id 0, trip_role 1, inventory_status 0"
    assert not (tmp_path / "aligned.json").exists()


def test_prep2_ac1_trip_id_and_inventory_status_rules_are_unchanged(tmp_path):
    for field, value in (("trip_id", None), ("trip_id", ""), ("inventory_status", None), ("inventory_status", 3)):
        manifest = m1b_manifest()
        manifest["trips"][0][field] = value
        write_json(tmp_path / "trip_manifest.json", manifest)
        write_json(tmp_path / "holdout_designation.json", designation())
        with pytest.raises(pfc.Refused) as caught:
            pfc.check_roles(tmp_path / "trip_manifest.json", tmp_path / "holdout_designation.json", **SYN)
        assert caught.value.reason == "trip_manifest_shape"


@pytest.mark.parametrize("obj, expected", [
    ({"trips": [{"trip_id": "", "trip_role": 5, "inventory_status": "included"},
                {"trip_id": "T101", "trip_role": None},
                {"trip_role": "", "inventory_status": ""}]}, (2, 2, 2)),
    ({"trips": ["T101", {"trip_id": "T102", "inventory_status": "included", "trip_role": []}]}, (1, 1, 1)),
    ({"trips": {}}, (0, 0, 0)),
    ([1, 2], (0, 0, 0)),
])
def test_prep2_ac3_shape_problem_counts_equal_an_independent_count(tmp_path, capsys, obj, expected):
    inputs = RolesInputs(tmp_path)
    write_json(inputs.manifest, obj)
    assert pfc.main(["roles", "--trip-manifest", str(inputs.manifest), "--designation", str(inputs.designation)]) == 2
    out, err = capsys.readouterr()
    assert out == ""
    trip_id, trip_role, inventory = expected
    assert err.splitlines()[1] == (f"shape problems (entries): trip_id {trip_id}, trip_role {trip_role}, "
                                   f"inventory_status {inventory}")
    _assert_no_private_shapes(err, tmp_path)


# --- AC(2): M2 and M5 on run_m1b.py-format manifests ----------------------------------------------------
@pytest.mark.parametrize("case", sorted(NULL_ROLE_CASES))
def test_prep2_ac2_exact_fail_sets_on_run_m1b_format_manifests(tmp_path, case):
    roles, codes = NULL_ROLE_CASES[case]
    result = M1bInputs(tmp_path, roles).check()
    assert failed_codes(result) == codes
    assert result.passed is (codes == set())
    assert {"D1", "D2", "D3", "M1", "M3"}.isdisjoint(failed_codes(result))


def test_prep2_ac2_m5_alone_and_the_w_prep_cases_keep_their_sets():
    assert NULL_ROLE_CASES["excluded trip_role null"][1] == {"M5"}
    assert all("M5" not in codes for *_, codes in ROLES_CASES.values())  # string roles everywhere: M5 OK


# --- AC(3): the diagnostic lines ------------------------------------------------------------------------
@pytest.mark.parametrize("case", sorted(NULL_ROLE_CASES))
def test_prep2_ac3_diagnostic_lines_equal_an_independent_count(tmp_path, capsys, case):
    roles, codes = NULL_ROLE_CASES[case]
    inputs = M1bInputs(tmp_path, roles)
    pfc.main(inputs.argv())
    lines = _assert_whitelist(capsys.readouterr().out, ROLES_WHITELIST, tmp_path, pfc.ROLES_LABEL)
    at = lines.index(next(line for line in lines if line.startswith("other role: ")))
    assert [line.split(": ")[0] for line in lines[at + 1:at + 7]] == DIAGNOSTIC_NAMES
    assert lines[at + 7].startswith("provisional role_status: ")
    printed = dict(line.rsplit(": ", 1) for line in lines[at:at + 7])
    expected = independent_diagnostics(inputs.manifest_obj, designation())
    assert {name: int(value) for name, value in printed.items()} == expected
    assert lines[-2] == f"M5: {'FAIL' if 'M5' in codes else 'OK'}" and lines[-9] == "D1: OK"


def test_prep2_ac3_the_hypothesis_criterion_of_cl_r0_3(tmp_path, capsys):
    """CL-R0-3 item 4 on the synthetic case the decision record expects: the excluded trip null."""
    inputs = M1bInputs(tmp_path)
    pfc.main(inputs.argv())
    lines = capsys.readouterr().out.splitlines()
    assert "trip_role null: 1" in lines and "trip_role absent: 0" in lines
    assert "no-role entries in designation excluded_pending_ruling: 1" in lines
    assert "no-role entries in designation pace or holdout: 0" in lines
    assert "no-role entries not in designation: 0" in lines
    assert "no-role entries with inventory_status included: 0" in lines
    assert "M3: OK" in lines and "other role: 0" in lines


def test_prep2_ac3_other_role_counts_role_strings_only(tmp_path):
    result = M1bInputs(tmp_path, {EXCLUDED_ID: "excluded", PACE_IDS[0]: None}).check()
    assert (result.other_role, result.role_null, result.no_role_in_pace_or_holdout) == (1, 1, 1)


def test_prep2_ac3_a_no_role_entry_outside_the_designation_is_counted(tmp_path):
    inputs = M1bInputs(tmp_path)
    inputs.manifest_obj["trips"].append({"trip_id": "T999", "source_file": "synthetic-T999.gpx",
                                         "inventory_status": "included"})
    write_json(inputs.manifest, inputs.manifest_obj)
    result = inputs.check()
    assert (result.role_absent, result.no_role_not_in_designation, result.no_role_included) == (1, 1, 1)
    assert failed_codes(result) == {"M1", "M5"}


# --- AC(4): align-roles on null and absent roles ----------------------------------------------------------
@pytest.mark.parametrize("case", sorted(NULL_ROLE_CASES))
def test_prep2_ac4_align_fills_every_role_and_then_roles_passes(tmp_path, case):
    roles, _ = NULL_ROLE_CASES[case]
    inputs = M1bInputs(tmp_path, roles)
    out_path = tmp_path / "aligned.json"
    result = pfc.align_roles(inputs.manifest, inputs.designation, out_path, **SYN)
    old = inputs.manifest_obj
    data = out_path.read_bytes()
    new = json.loads(data.decode("utf-8"))
    assert b"\r" not in data and data.decode("utf-8") == json.dumps(new, ensure_ascii=False, indent=2) + "\n"
    assert list(new) == ["note", "trips"] and new["note"] == old["note"]
    expected_changed = 0
    for o, n in zip(old["trips"], new["trips"], strict=True):
        target = "pace" if o["trip_id"] in PACE_IDS else "holdout" if o["trip_id"] in HOLDOUT_IDS else "excluded"
        assert n["trip_role"] == target
        expected_changed += o.get("trip_role") != target
        if "trip_role" in o:
            assert list(n) == list(o)  # null or string: changed in place
        else:
            assert list(n) == list(o) + ["trip_role"]  # a missing key is added last
        assert {k: v for k, v in o.items() if k != "trip_role"} == {k: v for k, v in n.items() if k != "trip_role"}
    assert result.changed == expected_changed and result.excluded == 1
    after = pfc.check_roles(out_path, inputs.designation, **SYN)
    assert after.passed and after.codes["M5"]
    assert (after.role_null, after.role_absent) == (0, 0)


def test_prep2_ac4_align_rejection_set_is_unchanged(tmp_path):
    inputs = M1bInputs(tmp_path, _spike_roles(), record=designation(holdout_sha256="0" * 64))
    with pytest.raises(pfc.Refused) as caught:
        pfc.align_roles(inputs.manifest, inputs.designation, tmp_path / "aligned.json", **SYN)
    assert caught.value.reason == "not_alignable" and str(caught.value).endswith("D3 not OK; the trip manifest is "
                                                                                 "not aligned")
    assert not (tmp_path / "aligned.json").exists()


# --- AC(5): downstream behaviour, recorded (ingest is not changed) ------------------------------------------
def test_prep2_ac5_ingest_refuses_a_null_role_manifest_and_accepts_the_aligned_one(tmp_path, capsys):
    global _OPENED
    gpx_dir = tmp_path / "gpx"
    gpx_dir.mkdir()
    for trip_id in ALL_IDS:
        (gpx_dir / f"synthetic-{trip_id}.gpx").write_text("not a GPX file\n", encoding="utf-8")
    inputs = M1bInputs(tmp_path)
    _OPENED = []
    try:
        with pytest.raises(ingest_cli.ManifestError):
            ingest_cli.load_manifest(inputs.manifest)
        code = ingest_cli.main(["--gpx-dir", str(gpx_dir), "--out", str(tmp_path / "rebuild"),
                                "--manifest", str(inputs.manifest)])
        out = capsys.readouterr().out
        opened = list(_OPENED)
    finally:
        _OPENED = None
    assert code == 2 and out.startswith("refused: ")
    assert not [p for p in opened if p.endswith(".gpx")]
    assert not (tmp_path / "rebuild").exists()
    aligned = tmp_path / "aligned.json"
    pfc.align_roles(inputs.manifest, inputs.designation, aligned, **SYN)
    trips = ingest_cli.load_manifest(aligned)
    assert [t["trip_role"] for t in trips].count("pace") == 16


# --- AC(7): the minimal reading still holds on a run_m1b.py-format manifest -----------------------------------
def test_prep2_ac7_roles_still_opens_only_the_two_inputs(tmp_path, monkeypatch):
    inputs = M1bInputs(tmp_path, _spike_roles())
    opened, other = [], []
    real_open = builtins.open

    def recording_open(file, mode="r", *args, **kwargs):
        opened.append((_norm(file), mode))
        return real_open(file, mode, *args, **kwargs)

    def forbid(name):
        def wrapper(*args, **kwargs):
            other.append(name)
            raise AssertionError(f"{name} called")
        return wrapper

    monkeypatch.setattr(builtins, "open", recording_open)
    monkeypatch.setattr(io, "open", recording_open)
    for name in ("listdir", "scandir", "stat", "lstat"):
        monkeypatch.setattr(os, name, forbid(name))
    monkeypatch.setattr(Path, "iterdir", forbid("iterdir"))
    try:
        result = pfc.check_roles(inputs.manifest, inputs.designation, **SYN)
    finally:
        monkeypatch.undo()
    assert failed_codes(result) == {"M2", "M4", "M5"}
    assert opened == [(_norm(inputs.manifest), "rb"), (_norm(inputs.designation), "rb")] and other == []


# --- AC(6): the extended synthetic rehearsal ------------------------------------------------------------------
def test_prep2_ac6_rehearsal_r0_align_r0_ingest_greg_scope_freeze_verify(tmp_path, freeze_mod, monkeypatch,
                                                                         capsys):
    """Section 9 with (a'): a run_m1b.py-format manifest with Spike roles and the excluded trip null ->
    roles FAIL {M2, M4, M5} -> align-roles -> roles PASS -> ingest main (the new file) -> greg -> scope
    -> freeze.freeze (synthetic, no landmarks) -> read_manifest / verify_freeze. The holdout and the
    excluded synthetic GPX files are never opened or stat-ed."""
    global _OPENED
    gpx_dir, out = tmp_path / "gpx", tmp_path / "e1_freeze"
    rebuild, frozen, manifests = out / "rebuild", out / "frozen", tmp_path / "manifests"
    for d in (gpx_dir, out, frozen, manifests):
        d.mkdir()
    for n, trip_id in enumerate(ALL_IDS, start=1):
        path = gpx_dir / f"synthetic-{trip_id}.gpx"
        path.write_text(_gpx_text(_track(n)) if trip_id in PACE_IDS else "not a GPX file\n", encoding="utf-8")
    untouchable = {_norm(gpx_dir / f"synthetic-{t}.gpx") for t in HOLDOUT_IDS + [EXCLUDED_ID]}
    original = write_json(tmp_path / "trip_manifest.json", m1b_manifest(_spike_roles()))
    original_bytes = original.read_bytes()
    record = write_json(tmp_path / "holdout_designation.json", designation())
    aligned = out / "trip_manifest_e1.json"
    stated = []
    real_stat, real_lstat = os.stat, os.lstat

    def stat(path, *args, **kwargs):
        stated.append(_norm(path) if isinstance(path, (str, os.PathLike)) else path)
        return real_stat(path, *args, **kwargs)

    def lstat(path, *args, **kwargs):
        stated.append(_norm(path) if isinstance(path, (str, os.PathLike)) else path)
        return real_lstat(path, *args, **kwargs)

    repo_freeze_before = freeze_dir_snapshot(REPO_FREEZE_DIR)
    _OPENED = []
    monkeypatch.setattr(os, "stat", stat)
    monkeypatch.setattr(os, "lstat", lstat)
    try:
        first = pfc.check_roles(original, record, **SYN)                           # S1: FAIL
        assert failed_codes(first) == {"M2", "M4", "M5"}
        pfc.align_roles(original, record, aligned, **SYN)                          # (a')
        second = pfc.check_roles(aligned, record, **SYN)                           # S1 again: PASS
        assert second.passed
        assert not [p for p in _OPENED if p.endswith(".gpx")], "a GPX file was opened before R0 passed"
        code = ingest_cli.main(["--gpx-dir", str(gpx_dir), "--out", str(rebuild), "--manifest", str(aligned)])
        ingest_out = capsys.readouterr().out
        assert code == 0
        summary = next(line for line in ingest_out.splitlines() if line.startswith("ingest "))
        assert "pace trips: 16" in summary and "non-pace entries not opened: 5" in summary
        assert [line for line in ingest_out.splitlines() if line.startswith("contract check (")] == [
            "contract check (private): OK", "contract check (public): OK", "contract check (pair): OK"]
        derived = rebuild / "derived_segments_private.json"
        greg = pfc.check_greg(derived, aligned)                                    # S3
        assert greg.trips == 16 and greg.verdict == "PASS"
        scope = pfc.check_scope(derived, aligned)                                  # S4
        assert sum(s.segments for s in scope.categories) > 0
        manifest_path = manifests / "FM-20261120-01.json"
        result = freeze_mod.freeze(derived_path=derived, trip_manifest_path=aligned, out_dir=frozen,  # S5
                                   research_number=1, plan_path=REPO_ROOT / "experiments" / "e1_lite" /
                                   "ANALYSIS_PLAN.md", plan_id="E1-AP-v1", manifest_id="FM-20261120-01",
                                   manifest_path=manifest_path, landmarks_path=None, landmarks_basis=None,
                                   data_origin="synthetic", repo_root=REPO_ROOT,
                                   now=dt.datetime(2026, 11, 20, 9, 0, tzinfo=TAIPEI))
        assert (result.pace_trips, result.holdout_trips) == (16, 4)
        loaded = fm.read_manifest(manifest_path)                                   # S6
        fm.verify_freeze(loaded.manifest, frozen, REPO_ROOT)
        fm.verify_landmarks_file(loaded.manifest, None)
    finally:
        opened, _OPENED = _OPENED, None
        monkeypatch.undo()
    m = loaded.manifest
    assert m["holdout"]["count"] == 4 and m["holdout"]["list_sha256"] == SYNTHETIC_HOLDOUT_SHA256
    assert m["landmarks"] is None and m["data_origin"] == "synthetic"
    assert set(m["code"]["files"]) == FM6_FILES
    assert original.read_bytes() == original_bytes  # the original manifest is not changed
    assert not set(opened) & untouchable, "a holdout or excluded synthetic GPX file was opened"
    assert not set(stated) & untouchable, "a holdout or excluded synthetic GPX file was stat-ed"
    assert freeze_dir_snapshot(REPO_FREEZE_DIR) == repo_freeze_before, \
        "the rehearsal added, removed or changed something in the repository's experiments/freeze"
