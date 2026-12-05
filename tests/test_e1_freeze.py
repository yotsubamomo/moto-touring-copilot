"""E1-3 (Issue #19): the freeze script `experiments/e1_lite/freeze.py`.

SPEC-E1 DD-E1-5, DD-E1-6, FM-1 to FM-6, E1-3 AC(1) to AC(7); CL-E1-1 (R-19-1 to R-19-3), CL-E1-4
(R-19-4 to R-19-7), CL-E1-6 (R-19-8), CL-E1-7 (R-19-9 to R-19-11), CL-E1-11 and CL-E1-12 (R-19-12 to
R-19-15), CL-E1-13, CL-E1-14 (R-19-17, R-19-18).

Everything here is synthetic. The GPX files are generated zig-zag tracks near 0 deg N, 0 deg E with
placeholder times in the year 2000; they are written to pytest's temporary directory, read by the
test with `ingest.read_gpx` and turned into rows by `ingest.build_rows`. Trip codes (T1xx pace,
T2xx holdout, T301 excluded) are invented and are not the real holdout list. The "repositories",
plans, landmark files and every output live in pytest's temporary directory; nothing is written to
`experiments/freeze/`. No test opens a network connection. Any number seen here is not an E1 Lite
result.
"""
from __future__ import annotations

import ast
import datetime as dt
import hashlib
import importlib.util
import inspect
import io
import json
import math
import re
import shutil
import socket
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams, build_rows, read_gpx

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "experiments" / "e1_lite" / "freeze.py"
_SPEC = importlib.util.spec_from_file_location("e1_lite_freeze", MODULE_PATH)
freeze_mod = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = freeze_mod  # dataclasses look the module up
_SPEC.loader.exec_module(freeze_mod)

TAIPEI = dt.timezone(dt.timedelta(hours=8))
NOW = dt.datetime(2026, 11, 19, 9, 0, tzinfo=TAIPEI)
EARTH_RADIUS_M = 6_371_000.0
PACE_IDS = [f"T1{n:02d}" for n in range(1, 10)]  # nine synthetic pace trips
HOLDOUT_IDS = ["T201", "T202", "T203"]
EXCLUDED_ID = "T301"
ALL_IDS = PACE_IDS + HOLDOUT_IDS + [EXCLUDED_ID]
MANIFEST_ID = "FM-20261119-01"
PLAN_ID = "E1-AP-v1"
PLAN_TEXT = "# Synthetic plan\n\nplan_id: E1-AP-v1\n\nA synthetic analysis plan for the tests.\n"
E1_AP_V1_RULE_T = "1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf"  # CL-E1-1


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket use fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    """The command line reads the clock once (`freeze._now`); here it reads NOW, so that the
    manifest_id dates of the tests do not depend on the day the tests run (R-19-13)."""
    monkeypatch.setattr(freeze_mod, "_now", lambda: NOW)


# --- synthetic GPX -> ingest.build_rows -----------------------------------------------------
def _track(trip_no: int) -> list[tuple[float, float, dt.datetime]]:
    """A zig-zag track of about 24 km near 0 N 0 E, one point per second: the heading swings by a
    turn that changes every kilometre (so the curvature varies), at a speed that depends on the trip,
    with one stop of 20 + trip_no seconds after 10 km."""
    speed = 14.0 + (trip_no % 5) * 1.5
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
    """Private rows of the nine synthetic pace trips: synthetic GPX -> read_gpx -> build_rows."""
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


def _trip_manifest(pace=PACE_IDS, holdout=HOLDOUT_IDS, extra=()) -> dict:
    trips = [{"trip_id": t, "source_file": f"synthetic-{t}.gpx", "trip_role": "pace"} for t in pace]
    trips += [{"trip_id": t, "source_file": f"synthetic-{t}.gpx", "trip_role": "holdout"} for t in holdout]
    trips += [{"trip_id": EXCLUDED_ID, "source_file": "synthetic-excluded.gpx", "trip_role": "excluded"}]
    trips += list(extra)
    return {"trips": trips}


def make_repo(root: Path, plan_bytes: bytes = PLAN_TEXT.encode("utf-8"),
              plan_relative: str = fm.PLAN_PATH) -> None:
    """A synthetic repository: only the FM-6 scope (all names inside FG-8) and a plan file."""
    files = {
        "src/moto_copilot/ingest/__init__.py": b"x = 1\n",
        "src/moto_copilot/ingest/segments.py": b"def f():\n    return 2\n",
        "src/moto_copilot/pace/__init__.py": b"z = 4\n",
        "src/moto_copilot/contracts/__init__.py": b"a = 5\n",
        "src/moto_copilot/contracts/schemas.py": b"b = 6\n",
        "src/moto_copilot/contracts/validate.py": b"c = 7\n",
        "src/moto_copilot/contracts/freeze_manifest.py": b"d = 8\n",
        "experiments/e1_lite/freeze.py": b"e = 9\n",
        plan_relative: plan_bytes,
    }
    for relative, data in files.items():
        path = root.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


class Setup:
    """Inputs, a synthetic repository and empty output folders, all under tmp_path."""

    def __init__(self, base: Path, rows: list[dict], trip_manifest: dict | None = None):
        self.base = base
        self.inputs = base / "inputs"
        self.repo = base / "repo"
        self.out = base / "out"
        self.manifests = base / "manifests"
        for d in (self.inputs, self.out, self.manifests):
            d.mkdir()
        make_repo(self.repo)
        self.derived = self.inputs / "derived_segments_private.json"
        self.trips = self.inputs / "trip_manifest.json"
        self.write_derived({"derived_segments": rows})
        self.write_trips(trip_manifest or _trip_manifest())
        self.manifest_path = self.manifests / f"{MANIFEST_ID}.json"
        self.plan = self.repo.joinpath(*fm.PLAN_PATH.split("/"))

    def write_derived(self, obj) -> None:
        self.derived.write_text(json.dumps(obj, ensure_ascii=False) + "\n", encoding="utf-8")

    def write_trips(self, obj) -> None:
        self.trips.write_text(json.dumps(obj, ensure_ascii=False) + "\n", encoding="utf-8")

    def kwargs(self, **overrides) -> dict:
        args = dict(derived_path=self.derived, trip_manifest_path=self.trips, out_dir=self.out, research_number=1,
                    plan_path=self.plan, plan_id=PLAN_ID, manifest_id=MANIFEST_ID, manifest_path=self.manifest_path,
                    landmarks_path=None, landmarks_basis=None, data_origin="synthetic", repo_root=self.repo,
                    now=NOW)
        args.update(overrides)
        return args

    def run(self, **overrides):
        return freeze_mod.freeze(**self.kwargs(**overrides))

    def outputs(self) -> dict[str, bytes]:
        found = {p.name: p.read_bytes() for p in self.out.iterdir()}
        found.update({f"manifests/{p.name}": p.read_bytes() for p in self.manifests.iterdir()})
        return found


@pytest.fixture
def setup(tmp_path, private_rows) -> Setup:
    return Setup(tmp_path, private_rows)


def refused(setup: Setup, reason: str | None = None, **overrides) -> freeze_mod.FreezeRefused:
    """The run is refused before any write: no output file exists afterwards."""
    before = setup.outputs()
    with pytest.raises(freeze_mod.FreezeRefused) as caught:
        setup.run(**overrides)
    assert setup.outputs() == before, "a refused freeze wrote or changed a file"
    assert caught.value.written is False
    if reason is not None:
        assert caught.value.reason == reason, caught.value
    return caught.value


def assert_message_is_clean(error: Exception, setup: Setup, *extra: str) -> None:
    text = str(error)
    assert not re.search(r"[Tt][0-9]{3}", text), text
    for forbidden in (str(setup.base), setup.base.name, *extra):
        assert forbidden not in text, (forbidden, text)


# --- the synthetic rows themselves -----------------------------------------------------------
def test_synthetic_rows_are_contract_1_pace_rows_from_build_rows(private_rows):
    from moto_copilot.contracts import validate_derived_segments
    assert validate_derived_segments(private_rows, "private") == []
    assert {r["trip_id"] for r in private_rows} == set(PACE_IDS)
    assert {r["ingest_version"] for r in private_rows} == {IngestParams().ingest_version}
    assert all(abs(lat) < 0.5 and abs(lon) < 0.5 for n in (1, 9) for lat, lon, _ in _track(n))  # near 0 N 0 E


# --- AC(1): the three files pass E1-2 ---------------------------------------------------------
def test_ac1_synthetic_freeze_writes_three_files_that_pass_every_e1_2_check(setup):
    result = setup.run()
    assert sorted(p.name for p in setup.out.iterdir()) == ["derived-public-01.json", "research-01.json"]
    assert [p.name for p in setup.manifests.iterdir()] == [f"{MANIFEST_ID}.json"]
    loaded = fm.read_manifest(setup.manifest_path)
    assert fm.manifest_violations(loaded.manifest) == []
    assert loaded.sha256 == result.manifest_sha256
    fm.verify_manifest_file_sha256(setup.manifest_path, result.manifest_sha256)
    verified = fm.verify_freeze(loaded.manifest, setup.out, setup.repo)
    fm.verify_landmarks_file(loaded.manifest, None)
    assert verified.manifest == result.manifest
    assert len(verified.derived_rows) == loaded.manifest["derived_segments"]["n_rows"]


def test_ac1_research_pace_values_equal_the_pace_table_header(setup):
    result = setup.run()
    header = json.loads((setup.out / "research-01.json").read_text(encoding="utf-8"))["pace_header"]
    research = result.manifest["research_pace"]
    for field in fm.HEADER_FIELDS:
        assert research[field] == header[field], field
    assert research["min_segments"] == 30 and header["min_segments"] == 30
    assert research["method"] == "median_unweighted" == header["method"]
    assert research["pace_version"] == "research-01"
    assert header["trip_ids"] == sorted(PACE_IDS) and header["n_trips"] == len(PACE_IDS)
    categories = json.loads((setup.out / "research-01.json").read_text(encoding="utf-8"))["pace_categories"]
    assert all(c["speed_kmh"] is not None for c in categories)  # every category reaches 30 segments here


def test_ac1_min_segments_and_method_are_not_parameters(setup):
    names = set(inspect.signature(freeze_mod.freeze).parameters)
    assert not {n for n in names if "segment" in n or "method" in n}
    with pytest.raises(TypeError):
        setup.run(min_segments=1)
    with pytest.raises(TypeError):
        setup.run(method="median_weighted")
    for option in ("--min-segments", "--method"):
        with pytest.raises(SystemExit):
            freeze_mod._parser().parse_args(_cli_args(setup) + [option, "1"])
    assert freeze_mod.MIN_SEGMENTS == 30


def test_ac1_freeze_against_the_real_repository_code_and_plan(tmp_path, private_rows):
    """The real FM-6 scope (freeze.py included) and the real plan E1-AP-v1; outputs in tmp_path."""
    s = Setup(tmp_path, private_rows)
    result = s.run(repo_root=REPO_ROOT, plan_path=REPO_ROOT / "experiments" / "e1_lite" / "ANALYSIS_PLAN.md")
    manifest = result.manifest
    assert manifest["analysis_plans"]["e1"] == {"plan_id": PLAN_ID, "path": fm.PLAN_PATH,
                                                "sha256": E1_AP_V1_RULE_T}
    assert manifest["code"]["files"] == fm.code_fingerprint(REPO_ROOT)
    assert "experiments/e1_lite/freeze.py" in manifest["code"]["files"]
    fm.verify_freeze(fm.read_manifest(s.manifest_path).manifest, s.out, REPO_ROOT)


# --- AC(2): refusals before any write ---------------------------------------------------------
def test_ac2_a_row_that_is_not_pace_is_refused_before_any_write(setup, private_rows):
    rows = [dict(r, trip_role="holdout") if r["trip_id"] == "T109" else r for r in private_rows]
    setup.write_derived({"derived_segments": rows})
    refused(setup, "non_pace_row")


def test_ac2_rows_missing_a_pace_trip_are_refused(setup, private_rows):
    setup.write_derived({"derived_segments": [r for r in private_rows if r["trip_id"] != "T105"]})
    refused(setup, "trip_set_mismatch")


def test_ac2_rows_of_a_trip_the_manifest_does_not_list_as_pace_are_refused(setup):
    setup.write_trips(_trip_manifest(pace=PACE_IDS[:-1], holdout=HOLDOUT_IDS + [PACE_IDS[-1]]))
    refused(setup, "trip_set_mismatch")


def test_ac2_a_holdout_trip_that_is_also_pace_is_refused(setup):
    overlap = [{"trip_id": "T101", "source_file": "synthetic-other.gpx", "trip_role": "holdout"}]
    setup.write_trips(_trip_manifest(extra=overlap))
    refused(setup, "role_overlap")


def test_ac2_a_trip_listed_twice_is_refused(setup):
    setup.write_trips(_trip_manifest(extra=[{"trip_id": "T201", "source_file": "x.gpx", "trip_role": "holdout"}]))
    refused(setup, "trip_manifest")


@pytest.mark.parametrize("trips", [{"trips": "none"}, {"other": []}, [],
                                   {"trips": [{"trip_id": "T101"}]}, {"trips": [{"trip_role": "pace"}]}])
def test_ac2_an_unusable_trip_manifest_is_refused(setup, trips):
    setup.write_trips(trips)
    refused(setup, "trip_manifest")


def test_ac2_a_contract_1_violation_is_refused(setup, private_rows):
    rows = [dict(r) for r in private_rows]
    rows[0]["length_m"] = -1.0
    setup.write_derived({"derived_segments": rows})
    error = refused(setup, "contract_violation")
    assert_message_is_clean(error, setup)


# --- AC(3): nothing is overwritten (SB2-T13) -------------------------------------------------
@pytest.mark.parametrize("name", ["research-01.json", "research-001.json"])
def test_ac3_an_existing_research_version_is_refused_and_unchanged(setup, name):
    (setup.out / name).write_bytes(b"existing bytes\n")
    refused(setup, "already_exists")
    assert (setup.out / name).read_bytes() == b"existing bytes\n"


def test_ac3_an_existing_public_derived_table_is_refused_and_unchanged(setup):
    (setup.out / "derived-public-01.json").write_bytes(b"existing\n")
    refused(setup, "already_exists")
    assert (setup.out / "derived-public-01.json").read_bytes() == b"existing\n"


def test_ac3_an_existing_manifest_is_refused_and_unchanged(setup):
    setup.manifest_path.write_bytes(b"existing manifest\n")
    refused(setup, "already_exists")
    assert setup.manifest_path.read_bytes() == b"existing manifest\n"


def test_ac3_a_second_run_with_the_same_number_changes_nothing(setup):
    setup.run()
    first = setup.outputs()
    # R-19-15 (f): the second manifest is named after its own manifest_id, so the run reaches the
    # research- version check (CL-E1-11).
    refused(setup, "already_exists", manifest_id="FM-20261119-02",
            manifest_path=setup.manifests / "FM-20261119-02.json")
    assert setup.outputs() == first


def test_ac3_the_manifest_path_may_not_be_another_output(setup):
    """R-19-15 (f): such a path can no longer be named <manifest_id>.json, so the file name rule refuses
    it too; the same-path check stays as a second guard. Either way nothing is written."""
    error = refused(setup, manifest_path=setup.out / "derived-public-01.json")
    assert error.reason in ("already_exists", "manifest_name")


# --- AC(4): holdout hash and no trip id in the manifest --------------------------------------
def test_ac4_holdout_list_hash_comes_from_the_trip_manifest_holdout_entries(setup):
    holdout = setup.run().manifest["holdout"]
    assert holdout["count"] == 3
    assert holdout["list_sha256"] == hashlib.sha256(b"T201,T202,T203").hexdigest()
    assert holdout["list_sha256"] == fm.holdout_list_sha256(HOLDOUT_IDS)
    assert holdout["rule"] == fm.HOLDOUT_RULE


def test_ac4_no_holdout_entry_gives_count_zero(setup):
    setup.write_trips(_trip_manifest(holdout=[]))
    holdout = setup.run().manifest["holdout"]
    assert holdout == {"count": 0, "list_sha256": hashlib.sha256(b"").hexdigest(), "rule": fm.HOLDOUT_RULE}


def test_ac4_written_manifest_contains_no_trip_id(setup):
    setup.run()
    text = setup.manifest_path.read_text(encoding="utf-8")
    for trip_id in ALL_IDS:
        assert trip_id not in text
    assert not re.search(r"[Tt][0-9]{3}", text)
    assert ".gpx" not in text and "source_file" not in text


# --- AC(5): no GPX reading (AST and at run time) ----------------------------------------------
GPX_READERS = {"read_gpx", "read_gpx_geometry", "parse_gpx_geometry"}
GPX_MODULES = ("moto_copilot.ingest.gpx", "moto_copilot.ingest.geometry", "moto_copilot.ingest.__main__",
               "xml", "moto_copilot.routing")


def test_ac5_the_script_neither_imports_nor_calls_a_gpx_reader():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    imported_modules, imported_names, called = set(), set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported_modules |= {alias.name for alias in node.names}
            imported_names |= {(alias.asname or alias.name).split(".")[-1] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported_modules.add(node.module or "")
            imported_names |= {alias.name for alias in node.names} | {alias.asname for alias in node.names if alias.asname}
        elif isinstance(node, ast.Call):
            func = node.func
            called.add(func.id if isinstance(func, ast.Name) else getattr(func, "attr", ""))
    assert not imported_names & GPX_READERS
    assert not called & GPX_READERS
    assert not [m for m in imported_modules if m.startswith(GPX_MODULES)], imported_modules
    assert imported_modules <= {"__future__", "argparse", "datetime", "json", "os", "re", "sys", "dataclasses",
                                "pathlib", "moto_copilot.contracts", "moto_copilot.ingest.segments",
                                "moto_copilot.pace.table"}
    constants = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert not [c for c in constants if ".gpx" in c.lower()]


def test_ac5_at_run_time_only_the_listed_inputs_are_opened(setup, monkeypatch):
    opened: list[tuple[str, str]] = []
    real_open = io.open

    def recording_open(file, mode="r", *args, **kwargs):
        opened.append((str(file), mode))
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(io, "open", recording_open)
    setup.run()
    monkeypatch.setattr(io, "open", real_open)
    assert opened
    assert not [f for f, _ in opened if f.lower().endswith(".gpx")]
    allowed_reads = {setup.derived, setup.trips, setup.plan, setup.manifest_path, setup.out / "research-01.json",
                     setup.out / "derived-public-01.json"}
    allowed_reads |= {setup.repo.joinpath(*p.split("/")) for p in fm.code_fingerprint_paths(setup.repo)}
    reads = {Path(f) for f, mode in opened if "r" in mode or mode == "rb"}
    assert reads <= allowed_reads, reads - allowed_reads
    writes = {Path(f) for f, mode in opened if "x" in mode or "w" in mode or "a" in mode}
    assert writes == {setup.out / "derived-public-01.json", setup.out / "research-01.json", setup.manifest_path}


# --- AC(6): data_origin and experiments/freeze/ (DD-E1-6) -------------------------------------
def test_ac6_a_synthetic_manifest_carries_data_origin_synthetic(setup):
    assert setup.run().manifest["data_origin"] == "synthetic"
    assert fm.read_manifest(setup.manifest_path).manifest["data_origin"] == "synthetic"


def test_ac6_a_synthetic_manifest_is_refused_in_the_repository_freeze_directory(setup):
    freeze_dir = REPO_ROOT / "experiments" / "freeze"
    before = sorted(freeze_dir.iterdir()) if freeze_dir.exists() else None
    refused(setup, "synthetic_in_freeze_directory", manifest_path=freeze_dir / f"{MANIFEST_ID}.json")
    refused(setup, "synthetic_in_freeze_directory", out_dir=freeze_dir)
    assert (sorted(freeze_dir.iterdir()) if freeze_dir.exists() else None) == before


def test_ac6_synthetic_outputs_are_refused_in_the_given_repository_freeze_directory(setup):
    freeze_dir = setup.repo / "experiments" / "freeze"
    freeze_dir.mkdir()
    refused(setup, "synthetic_in_freeze_directory", manifest_path=freeze_dir / f"{MANIFEST_ID}.json")
    refused(setup, "synthetic_in_freeze_directory", out_dir=freeze_dir)
    assert list(freeze_dir.iterdir()) == []


def test_ac6_the_freeze_directory_rule_is_about_synthetic_only(setup):
    """With data_origin real the location rule does not apply; the run here stops at a later check
    (a plan outside the FG-7 path), so nothing labelled real is written."""
    freeze_dir = setup.repo / "experiments" / "freeze"
    freeze_dir.mkdir()
    refused(setup, "plan_location", data_origin="real", manifest_path=freeze_dir / f"{MANIFEST_ID}.json",
            plan_path=setup.repo / "README.md")
    assert list(freeze_dir.iterdir()) == []


@pytest.mark.parametrize("value", ["", "Synthetic", "test", None])
def test_ac6_data_origin_outside_the_enumeration_is_refused(setup, value):
    refused(setup, "invalid_argument", data_origin=value)


# --- AC(7) and the command line -----------------------------------------------------------------
def _cli_args(s: Setup, plan: Path | None = None) -> list[str]:
    return ["--derived", str(s.derived), "--trip-manifest", str(s.trips), "--out-dir", str(s.out),
            "--research-number", "1", "--plan", str(plan or REPO_ROOT / "experiments" / "e1_lite" / "ANALYSIS_PLAN.md"),
            "--plan-id", PLAN_ID, "--manifest-id", MANIFEST_ID, "--manifest-out", str(s.manifest_path),
            "--data-origin", "synthetic"]


def test_ac7_standard_output_is_trip_counts_and_sha256_only(setup, capsys):
    assert freeze_mod.main(_cli_args(setup) + ["--no-landmarks"]) == 0
    out, err = capsys.readouterr()
    lines = out.splitlines()
    assert len(lines) == 5
    patterns = [r"pace trips: [0-9]+", r"holdout trips: [0-9]+", r"public derived segment table sha256: [0-9a-f]{64}",
                r"research pace table sha256: [0-9a-f]{64}", r"freeze manifest sha256: [0-9a-f]{64}"]
    for line, pattern in zip(lines, patterns):
        assert re.fullmatch(pattern, line), line
    assert lines[0].endswith(": 9") and lines[1].endswith(": 3")
    assert lines[2].endswith(fm.rule_b_file_sha256(setup.out / "derived-public-01.json"))
    assert lines[3].endswith(fm.rule_b_file_sha256(setup.out / "research-01.json"))
    assert lines[4].endswith(fm.rule_t_file_sha256(setup.manifest_path))
    assert err == ""


def test_ac7_a_refusal_prints_nothing_on_standard_output_and_no_value(setup, capsys, private_rows):
    rows = [dict(r, trip_role="holdout") if r["trip_id"] == "T109" else r for r in private_rows]
    setup.write_derived({"derived_segments": rows})
    assert freeze_mod.main(_cli_args(setup) + ["--no-landmarks"]) == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert "non_pace_row" in err
    assert not re.search(r"[Tt][0-9]{3}", err) and str(setup.base) not in err
    assert setup.outputs() == {}


def test_cli_requires_an_explicit_landmark_choice(setup, capsys):
    with pytest.raises(SystemExit):
        freeze_mod.main(_cli_args(setup))
    with pytest.raises(SystemExit):
        freeze_mod.main(_cli_args(setup) + ["--no-landmarks", "--landmarks", str(setup.base / "landmarks.json")])
    capsys.readouterr()
    assert setup.outputs() == {}


def test_api_requires_an_explicit_landmark_choice(setup):
    args = setup.kwargs()
    del args["landmarks_path"], args["landmarks_basis"]
    with pytest.raises(TypeError):
        freeze_mod.freeze(**args)


# --- R-19-1 to R-19-3 (CL-E1-1) ------------------------------------------------------------------
def test_r19_3a_the_plan_hash_is_the_same_for_lf_and_crlf_and_equals_the_lf_sha256(tmp_path, private_rows):
    lf = PLAN_TEXT.encode("utf-8")
    crlf = lf.replace(b"\n", b"\r\n")
    hashes = []
    for name, data in (("lf", lf), ("crlf", crlf)):
        (tmp_path / name).mkdir()
        s = Setup(tmp_path / name, private_rows)
        s.plan.write_bytes(data)
        hashes.append(s.run().manifest["analysis_plans"]["e1"]["sha256"])
    assert hashes[0] == hashes[1] == hashlib.sha256(lf).hexdigest()


def test_r19_1_table_hashes_are_rule_b_of_the_written_files(setup):
    result = setup.run()
    research = setup.out / "research-01.json"
    derived = setup.out / "derived-public-01.json"
    assert result.manifest["research_pace"]["sha256"] == hashlib.sha256(research.read_bytes()).hexdigest()
    assert result.manifest["derived_segments"]["sha256"] == hashlib.sha256(derived.read_bytes()).hexdigest()
    assert result.research_sha256 == result.manifest["research_pace"]["sha256"]
    assert result.derived_sha256 == result.manifest["derived_segments"]["sha256"]


def test_r19_3b_manifest_and_public_derived_table_have_no_cr(setup):
    setup.run()
    assert b"\r" not in setup.manifest_path.read_bytes()
    assert b"\r" not in (setup.out / "derived-public-01.json").read_bytes()


def test_r19_3c_self_check_passes_on_a_crlf_copy_of_the_manifest(setup, tmp_path):
    result = setup.run()
    original = setup.manifest_path.read_bytes()
    copy_dir = tmp_path / "crlf_copy"
    copy_dir.mkdir()
    copy = copy_dir / setup.manifest_path.name
    copy.write_bytes(original.replace(b"\n", b"\r\n"))
    verified = freeze_mod.verify_written_freeze(copy, result.manifest_sha256, setup.out, setup.repo, None)
    assert verified.manifest == result.manifest
    assert setup.manifest_path.read_bytes() == original


def test_r19_2_the_research_table_is_written_by_create_pace_table(setup, monkeypatch):
    calls = []
    real = freeze_mod.create_pace_table

    def spy(directory, rows, trip_ids, **kwargs):
        calls.append(kwargs)
        return real(directory, rows, trip_ids, **kwargs)

    monkeypatch.setattr(freeze_mod, "create_pace_table", spy)
    setup.run(research_number=7)
    assert calls == [{"kind": "research", "min_segments": 30, "built_at": NOW, "number": 7}]
    assert (setup.out / "research-07.json").is_file() and (setup.out / "derived-public-07.json").is_file()


# --- R-19-4 to R-19-8 (CL-E1-4, CL-E1-6) ----------------------------------------------------------
def test_r19_4_public_table_is_one_key_of_to_public_rows(setup, private_rows):
    result = setup.run()
    from moto_copilot.ingest import to_public
    written = json.loads((setup.out / "derived-public-01.json").read_text(encoding="utf-8"))
    assert list(written) == ["derived_segments"]
    assert written["derived_segments"] == to_public(private_rows)
    assert all("start_time" not in row for row in written["derived_segments"])
    assert result.manifest["derived_segments"]["n_rows"] == len(private_rows)


@pytest.mark.parametrize("text", [
    '{"derived_segments": [], "extra": 1}',
    '{"rows": []}',
    '{"derived_segments": {"a": 1}}',
    '{"derived_segments": [1, 2]}',
    '[]',
    '{"derived_segments": [], "derived_segments": []}',
])
def test_r19_5_r19_7_private_table_of_another_shape_writes_nothing(setup, text):
    setup.derived.write_text(text, encoding="utf-8")
    refused(setup)


@pytest.mark.parametrize("literal", ["NaN", "Infinity", "1e999", "-1e999"])
def test_r19_8_non_finite_number_in_the_private_table_writes_nothing(setup, private_rows, literal):
    text = json.dumps({"derived_segments": private_rows})
    text = text.replace('"length_m": ' + json.dumps(private_rows[0]["length_m"]), f'"length_m": {literal}', 1)
    assert literal in text
    setup.derived.write_text(text, encoding="utf-8")
    error = refused(setup, "input_unreadable")
    assert literal not in str(error)


def test_r19_8_non_finite_number_or_duplicate_key_in_the_trip_manifest_writes_nothing(setup):
    setup.trips.write_text('{"trips": [], "n": 1e999}', encoding="utf-8")
    refused(setup, "input_unreadable")
    setup.trips.write_text('{"trips": [], "trips": []}', encoding="utf-8")
    refused(setup, "input_unreadable")


# --- R-19-9 to R-19-11 (CL-E1-7) ---------------------------------------------------------------
def test_r19_9_every_manifest_value_comes_from_its_source(setup):
    landmarks = setup.inputs / "landmarks.json"
    landmarks.write_bytes(b"synthetic landmark bytes,\r\nnot parsed, raw bytes hashed\r\n")  # CRLF: rule B, not T
    result = setup.run(landmarks_path=landmarks, landmarks_basis="public12")
    manifest = result.manifest
    pace = json.loads((setup.out / "research-01.json").read_text(encoding="utf-8"))
    derived = json.loads((setup.out / "derived-public-01.json").read_text(encoding="utf-8"))["derived_segments"]
    research = manifest["research_pace"]
    assert {k: research[k] for k in fm.HEADER_FIELDS} == {k: pace["pace_header"][k] for k in fm.HEADER_FIELDS}
    assert research["file"] == fm.research_pace_file_name(research["pace_version"]) == "research-01.json"
    assert manifest["derived_segments"]["file"] == fm.derived_segments_file_name("research-01")
    assert manifest["derived_segments"]["ingest_version"] == IngestParams().ingest_version
    assert {r["ingest_version"] for r in derived} == {IngestParams().ingest_version}
    assert manifest["derived_segments"]["version"] == "public"
    assert manifest["derived_segments"]["n_rows"] == len(derived)
    assert manifest["analysis_plans"]["e1"] == {"plan_id": PLAN_ID, "path": fm.PLAN_PATH,
                                                "sha256": hashlib.sha256(PLAN_TEXT.encode()).hexdigest()}
    assert manifest["code"] == {"normalization": "crlf-to-lf", "files": fm.code_fingerprint(setup.repo)}
    assert manifest["landmarks"] == {"file": fm.LANDMARKS_FILE, "list_basis": "public12",
                                     "sha256": hashlib.sha256(landmarks.read_bytes()).hexdigest()}
    assert manifest["route_snapshots"] == []
    assert manifest["manifest_id"] == MANIFEST_ID and manifest["format"] == fm.FORMAT
    assert manifest["created_at"] == "2026-11-19T09:00:00+08:00"
    # R-19-15 (d): the identity values agree with what they name (CL-E1-11, CL-E1-12)
    assert manifest["manifest_id"] == setup.manifest_path.stem
    assert manifest["manifest_id"][3:11] == manifest["created_at"][:10].replace("-", "")
    assert manifest["analysis_plans"]["e1"]["plan_id"] == freeze_mod._declared_plan_id(setup.plan.read_bytes())
    fm.verify_landmarks_file(fm.read_manifest(setup.manifest_path).manifest, landmarks)


def test_r19_9_no_landmark_file_is_null(setup):
    assert setup.run().manifest["landmarks"] is None


def test_r19_11b_a_landmark_file_with_another_name_writes_nothing(setup, capsys):
    other = setup.inputs / "home-T101-landmarks.json"
    other.write_bytes(b"synthetic\n")
    error = refused(setup, "landmarks", landmarks_path=other, landmarks_basis="public12")
    assert_message_is_clean(error, setup, other.name)
    assert freeze_mod.main(_cli_args(setup) + ["--landmarks", str(other), "--landmarks-basis", "public12"]) == 2
    out, err = capsys.readouterr()
    assert out == "" and other.name not in err and "T101" not in err


@pytest.mark.parametrize("basis", [None, "public13", "c1"])
def test_r19_9_a_landmark_file_needs_a_valid_list_basis(setup, basis):
    landmarks = setup.inputs / "landmarks.json"
    landmarks.write_bytes(b"synthetic\n")
    refused(setup, "landmarks", landmarks_path=landmarks, landmarks_basis=basis)


def test_r19_9_a_list_basis_without_a_landmark_file_is_refused(setup):
    refused(setup, "landmarks", landmarks_basis="public12")


def test_r19_11b_a_plan_outside_the_fg7_path_writes_nothing(setup, capsys):
    plan = setup.repo / "experiments" / "e1_lite" / "plan-T101.md"
    plan.write_text(PLAN_TEXT, encoding="utf-8")
    error = refused(setup, "plan_location", plan_path=plan)
    assert_message_is_clean(error, setup, plan.name)
    elsewhere = setup.inputs / "ANALYSIS_PLAN.md"  # the right name outside the repository root
    elsewhere.write_text(PLAN_TEXT, encoding="utf-8")
    refused(setup, "plan_location", plan_path=elsewhere)
    refused(setup, "plan_location", plan_id="E1-AP-v2", plan_path=setup.plan.with_name("ANALYSIS_PLAN_v3.md"))
    assert freeze_mod.main(_cli_args(setup, plan=plan) + ["--no-landmarks"]) == 2
    out, err = capsys.readouterr()
    assert out == "" and plan.name not in err


def test_r19_9_a_versioned_plan_path_follows_its_plan_id(tmp_path, private_rows):
    s = Setup(tmp_path, private_rows)
    versioned = s.repo / "experiments" / "e1_lite" / "ANALYSIS_PLAN_v2.md"
    # R-19-15 (f): the versioned plan now declares its own version (CL-E1-12)
    versioned.write_text(PLAN_TEXT.replace("plan_id: E1-AP-v1", "plan_id: E1-AP-v2"), encoding="utf-8")
    plan = s.run(plan_id="E1-AP-v2", plan_path=versioned).manifest["analysis_plans"]["e1"]
    assert plan["plan_id"] == "E1-AP-v2" and plan["path"] == "experiments/e1_lite/ANALYSIS_PLAN_v2.md"


def test_r19_11b_rows_with_another_ingest_version_write_nothing(setup, private_rows, capsys):
    other = "ingest-x9-9"
    setup.write_derived({"derived_segments": [dict(r, ingest_version=other) for r in private_rows]})
    error = refused(setup, "ingest_version")
    assert_message_is_clean(error, setup, other)
    assert freeze_mod.main(_cli_args(setup) + ["--no-landmarks"]) == 2
    out, err = capsys.readouterr()
    assert out == "" and other not in err


def test_r19_11b_rows_with_two_ingest_versions_write_nothing(setup, private_rows):
    """Contract 1 already refuses a table with two ingest_version values; the run stops there."""
    rows = [dict(r, ingest_version="ingest-x9-9") if r["trip_id"] == "T101" else r for r in private_rows]
    setup.write_derived({"derived_segments": rows})
    refused(setup, "contract_violation")


@pytest.mark.parametrize("field,value", [("manifest_id", "FM-2026-11-19"), ("manifest_id", "FM-20261332-01"),
                                         ("plan_id", "E1-AP-v0"), ("plan_id", "plan-T101")])
def test_identifiers_outside_their_format_write_nothing(setup, field, value):
    error = refused(setup, **{field: value})
    assert error.reason in ("manifest_format", "plan_location", "plan_declaration")  # R-19-15 (f)
    assert value not in str(error)


@pytest.mark.parametrize("number", [-1, True, "01", 1.0])
def test_research_number_must_be_a_non_negative_integer(setup, number):
    refused(setup, "invalid_argument", research_number=number)


def test_missing_output_directories_are_never_created(setup):
    refused(setup, "output_directory", out_dir=setup.base / "missing")
    refused(setup, "output_directory", manifest_path=setup.base / "missing" / f"{MANIFEST_ID}.json")
    assert not (setup.base / "missing").exists()


def test_a_naive_time_is_refused(setup):
    refused(setup, "invalid_argument", now=dt.datetime(2026, 11, 19, 9, 0))


def test_rows_that_cannot_build_a_pace_table_write_nothing(setup, private_rows):
    """Contract-1 rows with no timed segment: the pace table cannot be built (checked in memory)."""
    rows = [dict(r, quality="suspect") for r in private_rows]
    setup.write_derived({"derived_segments": rows})
    refused(setup, "pace_table")


def test_a_contract_3_violation_of_the_in_memory_table_writes_nothing(setup, monkeypatch):
    """The in-memory table is checked against contract 3 before the first write (the same check
    create_pace_table makes after the public table would already be written)."""
    monkeypatch.setattr(freeze_mod, "validate_pace_table", lambda *args: ["simulated contract 3 violation"])
    refused(setup, "pace_table")


def test_a_written_pace_table_that_differs_from_the_checked_one_is_reported(setup, monkeypatch):
    real = freeze_mod.create_pace_table

    def different(*args, **kwargs):
        path, header, categories = real(*args, **kwargs)
        return path, dict(header, margin_coeff=header["margin_coeff"] + 0.05), categories

    monkeypatch.setattr(freeze_mod, "create_pace_table", different)
    with pytest.raises(freeze_mod.FreezeRefused) as caught:
        setup.run()
    assert caught.value.reason == "self_check" and caught.value.written is True
    assert not setup.manifest_path.exists()


# --- the self-check runs with the E1-2 functions after writing ----------------------------------
def test_self_check_failure_is_reported_as_after_writing(setup, monkeypatch):
    def failing(*args, **kwargs):
        raise fm.FreezeVerificationError("code_mismatch", "simulated")

    monkeypatch.setattr(freeze_mod.fm, "verify_freeze", failing)
    with pytest.raises(freeze_mod.FreezeRefused) as caught:
        setup.run()
    assert caught.value.reason == "self_check" and caught.value.written is True
    assert "code_mismatch" in str(caught.value)


def test_self_check_uses_the_e1_2_functions(setup, monkeypatch):
    seen = []
    for name in ("verify_manifest_file_sha256", "verify_freeze", "verify_landmarks_file"):
        real = getattr(fm, name)

        def wrapper(*args, _real=real, _name=name, **kwargs):
            seen.append(_name)
            return _real(*args, **kwargs)
        monkeypatch.setattr(freeze_mod.fm, name, wrapper)
    setup.run()
    assert seen == ["verify_manifest_file_sha256", "verify_freeze", "verify_landmarks_file"]


# --- H-2: only the three files are created ------------------------------------------------------
def test_h2_only_the_three_output_files_are_created(setup):
    def tree():
        return sorted(str(p.relative_to(setup.base)) for p in setup.base.rglob("*"))
    before = tree()
    setup.run()
    after = tree()
    assert sorted(set(after) - set(before)) == sorted([str(Path("manifests") / f"{MANIFEST_ID}.json"),
                                                       str(Path("out") / "derived-public-01.json"),
                                                       str(Path("out") / "research-01.json")])


# --- R-19-12 to R-19-15 (CL-E1-11, CL-E1-12) ------------------------------------------------------
@pytest.mark.parametrize("name", ["FM-20261119-02.json", "fm-20261119-01.json", "FM-20261119-01.json.json",
                                  "x-FM-20261119-01.json", "FM-20261119-01"])
def test_r19_12_the_manifest_file_name_must_be_exactly_manifest_id_json(setup, capsys, name):
    path = setup.manifests / name
    error = refused(setup, "manifest_name", manifest_path=path)
    assert_message_is_clean(error, setup, name, MANIFEST_ID)
    args = _cli_args(setup) + ["--no-landmarks"]
    args[args.index("--manifest-out") + 1] = str(path)
    assert freeze_mod.main(args) == 2
    out, err = capsys.readouterr()
    assert out == "" and name not in err and MANIFEST_ID not in err
    assert setup.outputs() == {}


def test_r19_12_the_rule_holds_for_data_origin_real_too(setup):
    """Stops at the name rule before anything is written; nothing labelled real is produced."""
    refused(setup, "manifest_name", data_origin="real", manifest_path=setup.manifests / "FM-20261119-02.json")


def test_r19_13_a_manifest_id_date_other_than_created_at_is_refused(setup, capsys):
    other = "FM-20261118-01"
    error = refused(setup, "manifest_date", manifest_id=other, manifest_path=setup.manifests / f"{other}.json")
    assert_message_is_clean(error, setup, other)
    args = _cli_args(setup) + ["--no-landmarks"]
    args[args.index("--manifest-id") + 1] = other
    args[args.index("--manifest-out") + 1] = str(setup.manifests / f"{other}.json")
    assert freeze_mod.main(args) == 2  # the clock reads NOW (fixed_clock): 2026-11-19 in +08:00
    out, err = capsys.readouterr()
    assert out == "" and other not in err


def test_r19_13_the_date_is_taken_in_plus_0800(tmp_path, private_rows):
    """2026-11-18T17:30:00+00:00 is 2026-11-19 01:30 in +08:00."""
    utc_evening = dt.datetime(2026, 11, 18, 17, 30, tzinfo=dt.timezone.utc)
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    s = Setup(tmp_path / "a", private_rows)
    manifest = s.run(now=utc_evening).manifest
    assert manifest["manifest_id"] == "FM-20261119-01"
    assert manifest["created_at"] == "2026-11-19T01:30:00+08:00"
    s2 = Setup(tmp_path / "b", private_rows)
    refused(s2, "manifest_date", now=utc_evening, manifest_id="FM-20261118-01",
            manifest_path=s2.manifests / "FM-20261118-01.json")


def test_r19_13_the_clock_is_read_once(setup, monkeypatch):
    calls = []
    monkeypatch.setattr(freeze_mod, "_now", lambda: calls.append(1) or NOW)
    manifest = setup.run(now=None).manifest
    assert calls == [1]
    assert manifest["created_at"] == "2026-11-19T09:00:00+08:00"


BAD_DECLARATIONS = {
    "none": "# Synthetic plan\n\nNo identifier here.\n",
    "two_same": "plan_id: E1-AP-v1\n\nplan_id: E1-AP-v1\n",
    "two_different": "plan_id: E1-AP-v1\n\nplan_id: E1-AP-v2\n",
    "inside_another_word": "plan_id: E1-AP-v1\n\nold_plan_id: E1-AP-v1\n",
    "no_space": "# Synthetic plan\n\nplan_id:E1-AP-v1\n",
    "two_spaces": "# Synthetic plan\n\nplan_id:  E1-AP-v1\n",
    "v12": "plan_id: E1-AP-v12\n",
    "v1x": "plan_id: E1-AP-v1x\n",
    "v1_dash": "plan_id: E1-AP-v1-\n",
    "v1_underscore": "plan_id: E1-AP-v1_\n",
    "v0": "plan_id: E1-AP-v0\n",
    "lower_case": "plan_id: e1-ap-v1\n",
}


@pytest.mark.parametrize("case", sorted(BAD_DECLARATIONS))
def test_r19_14_a_plan_without_exactly_one_matching_declaration_writes_nothing(setup, case):
    setup.plan.write_text(BAD_DECLARATIONS[case], encoding="utf-8")
    error = refused(setup, "plan_declaration")
    assert_message_is_clean(error, setup, PLAN_ID, setup.plan.name)


def test_r19_14_a_plan_that_is_not_utf8_writes_nothing(setup):
    setup.plan.write_bytes(b"plan_id: E1-AP-v1\n\xff\xfe\n")
    refused(setup, "plan_declaration")


def test_r19_14_the_declaration_must_equal_the_given_plan_id(tmp_path, private_rows):
    """ANALYSIS_PLAN.md (any version) and ANALYSIS_PLAN_v2.md (F-4) both declaring E1-AP-v1, frozen as v2."""
    s = Setup(tmp_path, private_rows)
    error = refused(s, "plan_declaration", plan_id="E1-AP-v2")
    assert_message_is_clean(error, s, "E1-AP-v2", PLAN_ID, s.plan.name)
    versioned = s.repo / "experiments" / "e1_lite" / "ANALYSIS_PLAN_v2.md"
    versioned.write_text(PLAN_TEXT, encoding="utf-8")
    error = refused(s, "plan_declaration", plan_id="E1-AP-v2", plan_path=versioned)
    assert_message_is_clean(error, s, "E1-AP-v2", versioned.name)


@pytest.mark.parametrize("text", ["plan_id: E1-AP-v1", "x `plan_id: E1-AP-v1` y\n", "plan_id: E1-AP-v1.\n",
                                  "plan_id: E1-AP-v1 (written 2026)\n"])
def test_r19_14_a_declaration_followed_by_end_or_another_character_is_accepted(setup, text):
    setup.plan.write_text(text, encoding="utf-8")
    plan = setup.run().manifest["analysis_plans"]["e1"]
    assert plan["plan_id"] == PLAN_ID
    assert plan["sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()


def test_r19_14_lf_and_crlf_plans_are_both_accepted(tmp_path, private_rows):
    for name, data in (("lf", PLAN_TEXT.encode()), ("crlf", PLAN_TEXT.encode().replace(b"\n", b"\r\n"))):
        (tmp_path / name).mkdir()
        s = Setup(tmp_path / name, private_rows)
        s.plan.write_bytes(data)
        plan = s.run().manifest["analysis_plans"]["e1"]
        assert plan["plan_id"] == PLAN_ID
        assert plan["sha256"] == hashlib.sha256(PLAN_TEXT.encode()).hexdigest()


def test_r19_14_the_real_e1_ap_v1_declares_itself():
    data = (REPO_ROOT / "experiments" / "e1_lite" / "ANALYSIS_PLAN.md").read_bytes()
    assert freeze_mod._declared_plan_id(data) == PLAN_ID


def test_r19_14_the_plan_is_read_once_for_hash_and_declaration(setup, monkeypatch):
    """Before the self-check the plan file is opened once; E1-2's verify_freeze opens it once more."""
    opened = []
    real_open = io.open

    def recording_open(file, mode="r", *args, **kwargs):
        opened.append(Path(str(file)))
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(io, "open", recording_open)
    verified_calls = []
    real_verify = fm.verify_freeze

    def verify(*args, **kwargs):
        verified_calls.append(sum(1 for p in opened if p == setup.plan))
        return real_verify(*args, **kwargs)

    monkeypatch.setattr(freeze_mod.fm, "verify_freeze", verify)
    setup.run()
    monkeypatch.setattr(io, "open", real_open)
    assert verified_calls == [1]
    assert sum(1 for p in opened if p == setup.plan) == 2


# --- R-19-17, R-19-18 (CL-E1-14): the one plan_id: must not sit inside another word ---------------
@pytest.mark.parametrize("text", ["# Synthetic plan\n\nold_plan_id: E1-AP-v1\n",
                                  "# Synthetic plan\n\nx-plan_id: E1-AP-v1\n",
                                  "# Synthetic plan\n\n1plan_id: E1-AP-v1\n",
                                  "# Synthetic plan\n\nmyplan_id: E1-AP-v1\n",
                                  "# Synthetic plan\n\nA_plan_id: E1-AP-v1\n",
                                  "# Synthetic plan\n\nAplan_id: E1-AP-v1\n"])
def test_r19_17_a_sole_plan_id_inside_another_word_is_not_a_declaration(setup, text):
    assert text.count("plan_id:") == 1
    setup.plan.write_text(text, encoding="utf-8")
    error = refused(setup, "plan_declaration")
    assert_message_is_clean(error, setup, PLAN_ID, setup.plan.name)


@pytest.mark.parametrize("text", ["plan_id: E1-AP-v1\n# Synthetic plan\n",
                                  "# Synthetic plan\nplan_id: E1-AP-v1\n",
                                  "# Synthetic plan\r\nplan_id: E1-AP-v1\r\n",
                                  "# Synthetic plan\n\nThe id is plan_id: E1-AP-v1 here.\n",
                                  "# Synthetic plan\n\n- `plan_id: E1-AP-v1`\n",
                                  "# Synthetic plan\n\n(plan_id: E1-AP-v1)\n"])
def test_r19_18_a_declaration_at_the_start_or_after_a_non_word_character_is_accepted(setup, text):
    setup.plan.write_bytes(text.encode("utf-8"))
    plan = setup.run().manifest["analysis_plans"]["e1"]
    assert plan["plan_id"] == PLAN_ID
    assert plan["sha256"] == hashlib.sha256(text.encode("utf-8").replace(b"\r\n", b"\n")).hexdigest()


# --- R1-19-01: command-line parsing errors never echo a value, an argument or a path ------------
# Invented values shaped like a trip code and a coordinate pair; they are not ride data.
TRIP_SHAPE = "T987"
COORDINATE_SHAPE = "24.123,121.456"


def _replace(args: list[str], option: str, value: str) -> list[str]:
    out = list(args)
    out[out.index(option) + 1] = value
    return out


def _parse_error_cases(s: Setup) -> dict[str, tuple[list[str], tuple[str, ...]]]:
    """name -> (argv, values that must not appear on stderr)."""
    base = _cli_args(s) + ["--no-landmarks"]
    landmarks = s.inputs / "landmarks.json"
    with_landmarks = _cli_args(s) + ["--landmarks", str(landmarks), "--landmarks-basis"]
    return {
        "int_trip_shape": (_replace(base, "--research-number", TRIP_SHAPE), (TRIP_SHAPE,)),
        "int_coordinate_shape": (_replace(base, "--research-number", COORDINATE_SHAPE), (COORDINATE_SHAPE, "24.123")),
        "choice_data_origin": (_replace(base, "--data-origin", TRIP_SHAPE), (TRIP_SHAPE,)),
        "choice_landmarks_basis": (with_landmarks + [COORDINATE_SHAPE], (COORDINATE_SHAPE, "24.123")),
        "unknown_option_with_value": (base + [f"--{TRIP_SHAPE}={COORDINATE_SHAPE}"], (TRIP_SHAPE, COORDINATE_SHAPE)),
        "unknown_option_then_value": (base + ["--lat", COORDINATE_SHAPE], ("--lat", COORDINATE_SHAPE)),
        "extra_positional_trip_shape": (base + [TRIP_SHAPE], (TRIP_SHAPE,)),
        "extra_positional_coordinate_shape": (base + [COORDINATE_SHAPE], (COORDINATE_SHAPE,)),
        "extra_positional_path": (base + [str(s.base / f"{TRIP_SHAPE}.gpx")], (TRIP_SHAPE, ".gpx")),
        "abbreviated_option": ([a if a != "--research-number" else "--research" for a in base], ("--research ",)),
        "option_without_value": (base[:-1] + ["--plan-id"], ()),
        "conflicting_landmark_choice": (base + ["--landmarks", str(landmarks)], ()),
        "nothing_given": ([], ()),
    }


CASE_NAMES = ["int_trip_shape", "int_coordinate_shape", "choice_data_origin", "choice_landmarks_basis",
              "unknown_option_with_value", "unknown_option_then_value", "extra_positional_trip_shape",
              "extra_positional_coordinate_shape", "extra_positional_path", "abbreviated_option",
              "option_without_value", "conflicting_landmark_choice", "nothing_given"]


@pytest.mark.parametrize("case", CASE_NAMES)
def test_r1_19_01_parse_errors_report_the_rule_only(setup, capsys, monkeypatch, case):
    argv, secrets = _parse_error_cases(setup)[case]
    monkeypatch.setattr(sys, "argv", [str(setup.base / f"{TRIP_SHAPE}-{COORDINATE_SHAPE}.py")])  # argv[0] with a sensitive-shaped name
    before = sorted(str(p) for p in setup.base.rglob("*"))
    with pytest.raises(SystemExit) as caught:
        freeze_mod.main(argv)
    assert caught.value.code == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("refused (invalid_arguments): ") and err.count("\n") == 1
    for secret in secrets:
        assert secret not in err, (secret, err)
    assert TRIP_SHAPE not in err and "24.123" not in err and ".gpx" not in err
    assert str(setup.base) not in err and setup.base.name not in err and "\\" not in err
    assert not re.search(r"[Tt][0-9]{3}", err)
    assert sorted(str(p) for p in setup.base.rglob("*")) == before
    assert setup.outputs() == {}


def test_r1_19_01_the_message_names_only_this_parsers_options(setup, capsys):
    with pytest.raises(SystemExit):
        freeze_mod.main(_replace(_cli_args(setup) + ["--no-landmarks"], "--research-number", TRIP_SHAPE))
    assert capsys.readouterr().err == ("refused (invalid_arguments): argument --research-number: missing, invalid "
                                       "or conflicting value (value not shown)\n")
    with pytest.raises(SystemExit):
        freeze_mod.main(["--derived", "x.json"])
    err = capsys.readouterr().err
    assert err.startswith("refused (invalid_arguments): the following arguments are required: --trip-manifest")
    assert "x.json" not in err
    with pytest.raises(SystemExit):
        freeze_mod.main(_cli_args(setup) + ["--no-landmarks", "--", TRIP_SHAPE])
    assert capsys.readouterr().err == ("refused (invalid_arguments): unrecognized or extra arguments (not shown); "
                                       "see --help\n")


def test_r1_19_01_an_argparse_message_with_unknown_names_falls_back_to_the_generic_rule():
    parser = freeze_mod._parser()
    for message in (f"argument {TRIP_SHAPE}: invalid", f"the following arguments are required: {COORDINATE_SHAPE}",
                    f"one of the arguments {TRIP_SHAPE} --x is required", f"unrecognized arguments: {TRIP_SHAPE}"):
        text = freeze_mod._safe_argument_error(parser, message)
        assert TRIP_SHAPE not in text and COORDINATE_SHAPE not in text
        assert text == "unrecognized or extra arguments (not shown); see --help"


def test_r1_19_01_the_program_name_is_fixed(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [f"C:/argv0-marker/{TRIP_SHAPE}-{COORDINATE_SHAPE}.py"])  # argparse would use this name
    parser = freeze_mod._parser()
    assert parser.prog == "freeze.py"
    assert parser.allow_abbrev is False
    assert TRIP_SHAPE not in parser.format_usage() and TRIP_SHAPE not in parser.format_help()
    assert "24.123" not in parser.format_usage()
    with pytest.raises(SystemExit) as caught:
        freeze_mod.main(["--help"])
    assert caught.value.code == 0
    out, err = capsys.readouterr()
    assert TRIP_SHAPE not in out and "argv0-marker" not in out and err == ""

