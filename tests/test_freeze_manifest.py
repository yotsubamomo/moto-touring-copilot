"""Freeze manifest format and verification of SPEC-E1 E1-2 (Issue #18): FM-1 to FM-8, CL-E1-1.

Everything here is synthetic. Trip ids (T101...), segment lengths, times and curvatures are round
numbers chosen for the test; they are not ride data and are not the real holdout list. The
"repository" whose code is fingerprinted, the frozen files and the manifests are built in pytest's
temporary directory; nothing is written to `experiments/freeze/`. No test opens a network
connection (the socket constructor is replaced by a guard for this module). Any number seen here
is not an E1 Lite result.
"""
from __future__ import annotations

import ast
import copy
import datetime as dt
import hashlib
import json
import re
import socket
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import CONTRACT_VERSION
from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.ingest import IngestParams
from moto_copilot.ingest.segments import category_of
from moto_copilot.pace import create_pace_table
from moto_copilot.routing.store import FrozenEntry

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "src" / "moto_copilot" / "contracts" / "freeze_manifest.py"
DESIGNATE_HOLDOUT = REPO_ROOT / "experiments" / "cr01_checks" / "designate_holdout.py"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
BUILT_AT = dt.datetime(2026, 11, 18, 9, 0, tzinfo=TAIPEI)
INGEST_VERSION = "ingest-x1-1"  # synthetic, inside FG-6 (CL-E1-7; R-18-13)
PLAN_PATH = "experiments/e1_lite/ANALYSIS_PLAN.md"
PLAN_TEXT = "# Synthetic plan\n\nplan_id: E1-AP-v1\n\nA synthetic analysis plan for the tests.\n"
DERIVED_FILE = "derived-public-01.json"  # FG-3 for research-01 (R-18-13)
HEX = "0123456789"  # 10 hex digits of the synthetic snapshot


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def guard(*args, **kwargs):
        raise AssertionError("a test of the freeze manifest tried to open a network connection")
    monkeypatch.setattr(socket, "socket", guard)


# --- synthetic data -------------------------------------------------------------------------
def seg(trip_id: str, seg_index: int, curvature: float, *, role: str = "pace", ingest_version: str = INGEST_VERSION,
        length: float = 1000.0, moving: float = 60.0, short: float = 0.0) -> dict:
    """One contract-1 row (public version) with invented values."""
    return {"trip_id": trip_id, "seg_index": seg_index, "trip_role": role, "route_id": None, "length_m": length,
            "moving_time_s": moving, "stopped_time_s": short, "short_stop_time_s": short,
            "curvature_deg_per_km": curvature, "seg_category": category_of(curvature, IngestParams()),
            "quality": "ok", "category_scheme": IngestParams().category_scheme, "ingest_version": ingest_version}


def synthetic_rows(trip_ids=("T101", "T102", "T103")) -> list[dict]:
    rows = []
    for i, trip_id in enumerate(trip_ids):
        rows += [seg(trip_id, 0, 10.0, short=6.0 * i), seg(trip_id, 1, 100.0), seg(trip_id, 2, 300.0)]
    return rows


def derived_text(rows: list[dict]) -> str:
    return json.dumps({"derived_segments": rows}, ensure_ascii=False, indent=2) + "\n"


def make_code_tree(root: Path) -> None:
    """A synthetic repository holding only the FM-6 scope and the plan file."""
    files = {
        "src/moto_copilot/ingest/__init__.py": "x = 1\n",
        "src/moto_copilot/ingest/segments.py": "def f():\n    return 2\n",
        "src/moto_copilot/ingest/sub/deep.py": "y = 3\n",
        "src/moto_copilot/pace/__init__.py": "z = 4\n",
        "src/moto_copilot/contracts/__init__.py": "a = 5\n",
        "src/moto_copilot/contracts/schemas.py": "b = 6\n",
        "src/moto_copilot/contracts/validate.py": "c = 7\n",
        "src/moto_copilot/contracts/freeze_manifest.py": "d = 8\n",
        "src/moto_copilot/contracts/other.py": "not in scope\n",
        "src/moto_copilot/routing/engine.py": "not in scope\n",
        "experiments/e1_lite/freeze.py": "e = 9\n",
        "experiments/e1_lite/README.txt": "not a .py file\n",
        PLAN_PATH: PLAN_TEXT,
    }
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))


class Freeze:
    """A synthetic freeze: repository, frozen directory with the two tables, and a manifest."""

    def __init__(self, base: Path):
        self.repo = base / "repo"
        self.frozen = base / "frozen"
        self.repo.mkdir()
        self.frozen.mkdir()
        make_code_tree(self.repo)
        self.rows = synthetic_rows()
        trip_ids = sorted({r["trip_id"] for r in self.rows})
        pace_path, header, _ = create_pace_table(self.frozen, self.rows, trip_ids, kind="research", number=1,
                                                 min_segments=1, built_at=BUILT_AT)
        self.pace_path, self.header = pace_path, header
        self.derived_path = self.frozen / DERIVED_FILE
        fm.write_text_once(self.derived_path, derived_text(self.rows))
        self.manifest = {
            "format": fm.FORMAT,
            "manifest_id": "FM-20261118-01",
            "created_at": "2026-11-18T09:30:00+08:00",
            "data_origin": "synthetic",
            "research_pace": {"pace_version": header["pace_version"], "file": pace_path.name,
                              "sha256": fm.rule_b_file_sha256(pace_path),
                              "category_scheme": header["category_scheme"], "margin_coeff": header["margin_coeff"],
                              "margin_basis": header["margin_basis"], "min_segments": header["min_segments"],
                              "method": header["method"], "ingest_version": header["ingest_version"],
                              "n_trips": header["n_trips"]},
            "derived_segments": {"file": DERIVED_FILE, "sha256": fm.rule_b_file_sha256(self.derived_path),
                                 "version": "public", "n_rows": len(self.rows), "ingest_version": INGEST_VERSION},
            "holdout": {"count": 2, "list_sha256": fm.holdout_list_sha256(["T201", "T202"]), "rule": fm.HOLDOUT_RULE},
            "analysis_plans": {"e1": {"plan_id": "E1-AP-v1", "path": PLAN_PATH,
                                      "sha256": fm.rule_t_file_sha256(self.repo / PLAN_PATH)}},
            "code": {"normalization": "crlf-to-lf", "files": fm.code_fingerprint(self.repo)},
            "landmarks": None,
            "route_snapshots": [],
        }

    def verify(self):
        return fm.verify_freeze(self.manifest, self.frozen, self.repo)

    def rewrite_pace(self, mutate) -> None:
        """Rewrite the pace table with a changed content and record its new hash (rule B)."""
        data = json.loads(self.pace_path.read_text(encoding="utf-8"))
        mutate(data)
        self.pace_path.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
        self.manifest["research_pace"]["sha256"] = fm.rule_b_file_sha256(self.pace_path)

    def rewrite_derived(self, rows: list[dict]) -> None:
        self.derived_path.write_bytes(derived_text(rows).encode("utf-8"))
        self.manifest["derived_segments"]["sha256"] = fm.rule_b_file_sha256(self.derived_path)
        self.manifest["derived_segments"]["n_rows"] = len(rows)


@pytest.fixture
def freeze(tmp_path) -> Freeze:
    return Freeze(tmp_path)


def route_item(hex10: str = HEX, request_key: str = "a" * 64) -> dict:
    return {"route_id": f"RS-{hex10}", "request_key": request_key, "snapshot_id": f"SN-{hex10}", "sha256": "b" * 64}


def assert_raises_without_result(call, reason: str | None = None) -> fm.FreezeVerificationError:
    """The call raises FreezeVerificationError and hands back nothing (no partial result)."""
    result = None
    with pytest.raises(fm.FreezeVerificationError) as info:
        result = call()
    assert result is None
    if reason is not None:
        assert info.value.reason == reason
    return info.value


def other_newlines(data: bytes) -> bytes:
    """The same content with only its line endings changed: LF -> CRLF, or CRLF -> LF."""
    lf = data.replace(b"\r\n", b"\n")
    crlf = lf.replace(b"\n", b"\r\n")
    return crlf if data != crlf else lf


# --- the synthetic freeze itself ----------------------------------------------------------
def test_synthetic_freeze_verifies_and_returns_the_frozen_tables(freeze):
    result = freeze.verify()
    assert isinstance(result, fm.VerifiedFreeze)
    assert result.pace_header == freeze.header
    assert result.derived_rows == freeze.rows
    assert [c["seg_category"] for c in result.pace_categories] == ["C1", "C2", "C3"]
    assert result.manifest is freeze.manifest


def test_contract_version_is_unchanged():
    assert CONTRACT_VERSION == "0.3"


# --- AC(1): structure of format 1 ----------------------------------------------------------
def test_ac1_synthetic_valid_manifest_has_no_violation(freeze):
    assert fm.manifest_violations(freeze.manifest) == []
    fm.check_manifest(freeze.manifest)


@pytest.mark.parametrize("key", fm.TOP_LEVEL_KEYS)
def test_ac1_each_missing_top_level_key_is_rejected(freeze, key):
    manifest = copy.deepcopy(freeze.manifest)
    del manifest[key]
    violations = fm.manifest_violations(manifest)
    assert any(repr(key) in v and "missing" in v for v in violations)
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.check_manifest(manifest)


def test_ac1_unknown_top_level_key_is_rejected(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["e2"] = {}
    assert any("unknown key" in v for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("path", [("research_pace",), ("derived_segments",), ("holdout",), ("analysis_plans",),
                                  ("analysis_plans", "e1"), ("code",), ("landmarks",), ("route_snapshots", 0)])
def test_ac1_unknown_key_inside_a_section_is_rejected(freeze, path):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    manifest["route_snapshots"] = [route_item()]
    assert fm.manifest_violations(manifest) == []
    record = manifest
    for step in path:
        record = record[step]
    record["extra"] = 1
    assert any("unknown key" in v for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("section,key", [(s, k) for s, keys in (
    ("research_pace", fm.RESEARCH_PACE_KEYS), ("derived_segments", fm.DERIVED_SEGMENTS_KEYS),
    ("holdout", fm.HOLDOUT_KEYS), ("code", fm.CODE_KEYS)) for k in keys])
def test_ac1_each_missing_section_key_is_rejected(freeze, section, key):
    manifest = copy.deepcopy(freeze.manifest)
    del manifest[section][key]
    assert any(f"{section} is missing the key {key!r}" in v for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("value", ["moto-freeze-manifest/2", "moto-freeze-manifest/1 ", "", None, 1])
def test_ac1_wrong_format_is_rejected(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["format"] = value
    assert any(v.startswith("format is not") for v in fm.manifest_violations(manifest))


def test_ac1_manifest_that_is_not_an_object_is_rejected():
    assert fm.manifest_violations([]) == ["the manifest must be a JSON object"]


@pytest.mark.parametrize("field,value", [
    ("manifest_id", "FM-2026111-01"), ("manifest_id", "FM-20261118-1"), ("manifest_id", "FM-20261318-01"),
    ("manifest_id", "fm-20261118-01"), ("created_at", "2026-11-18T09:30:00"), ("created_at", "2026-11-18T09:30:00Z"),
    ("created_at", "2026-11-18T09:30:00+00:00"), ("created_at", "2026-13-18T09:30:00+08:00"),
    ("data_origin", "test"), ("data_origin", None)])
def test_fm1_fm2_identity_fields_are_checked(freeze, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest[field] = value
    assert any(v.startswith(field) for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("section,field,value", [
    ("research_pace", "margin_coeff", float("nan")), ("research_pace", "margin_coeff", "0.2"),
    ("research_pace", "margin_coeff", True), ("research_pace", "margin_basis", "other"),
    ("research_pace", "min_segments", 0), ("research_pace", "min_segments", 30.5),
    ("research_pace", "min_segments", True), ("research_pace", "method", "median_weighted"),
    ("research_pace", "n_trips", -1), ("research_pace", "category_scheme", ""),
    ("research_pace", "ingest_version", None), ("derived_segments", "version", "private"),
    ("derived_segments", "n_rows", -1), ("derived_segments", "ingest_version", ""),
    ("holdout", "count", -1), ("holdout", "count", True), ("holdout", "rule", "CR-01 §13"),
    ("code", "normalization", "none"), ("code", "files", [])])
def test_fm3_section_values_are_checked(freeze, section, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest[section][field] = value
    assert any(v.startswith(f"{section}.{field}") for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("plan_id", ["E1-AP-v0", "E1-AP-1", "E2-AP-v1", "", None])
def test_fm3_plan_id_follows_ap13(freeze, plan_id):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["analysis_plans"]["e1"]["plan_id"] = plan_id
    assert any(v.startswith("analysis_plans.e1.plan_id") for v in fm.manifest_violations(manifest))


def test_fm3_analysis_plans_has_only_e1_in_format_1(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["analysis_plans"]["e2"] = copy.deepcopy(manifest["analysis_plans"]["e1"])
    assert any("analysis_plans has 1 unknown key" in v for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("landmarks,ok", [
    (None, True), ({"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}, True),
    ({"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12+c1"}, True),
    ({"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "all"}, False),
    ({"file": "landmarks.json", "sha256": "c" * 64}, False), ([], False), ("landmarks.json", False)])
def test_fm3_landmarks_is_null_or_the_three_keys(freeze, landmarks, ok):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["landmarks"] = landmarks
    assert (fm.manifest_violations(manifest) == []) is ok


# --- AC(2): research- only (S34, SB2-T10) -------------------------------------------------
@pytest.mark.parametrize("version", ["user-01", "user-1", "research-1", "research-", "research-01a", "Research-01",
                                     "research-01\n", "research-０１", "research_01", "", None])
def test_ac2_pace_version_other_than_research_nn_is_rejected(freeze, version):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["pace_version"] = version
    assert any(v.startswith("research_pace.pace_version") for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("version", ["research-01", "research-99", "research-123"])
def test_ac2_research_nn_is_accepted(freeze, version):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["pace_version"] = version
    # R-18-13: FG-2 and FG-3 tie both file names to pace_version, so they follow it here.
    manifest["research_pace"]["file"] = f"{version}.json"
    manifest["derived_segments"]["file"] = f"derived-public-{version[len('research-'):]}.json"
    assert fm.manifest_violations(manifest) == []


def test_ac2_a_user_pace_table_behind_a_research_manifest_is_refused(freeze):
    """S34: the frozen file is a user- table, the manifest claims research-01 with its hash.
    R-18-13: FG-2 fixes the file name to research-01.json, so the user- table's bytes are put there."""
    user_dir = freeze.frozen.parent / "user"
    user_dir.mkdir()
    path, header, _ = create_pace_table(user_dir, freeze.rows, sorted({r["trip_id"] for r in freeze.rows}),
                                        kind="user", min_segments=1, built_at=BUILT_AT)
    assert header["pace_version"] == "user-01"
    freeze.pace_path.write_bytes(path.read_bytes())
    freeze.manifest["research_pace"]["sha256"] = fm.rule_b_file_sha256(freeze.pace_path)
    assert freeze.manifest["research_pace"]["file"] == "research-01.json"
    assert_raises_without_result(freeze.verify, "not_research")


# --- AC(3): file, path and SHA-256 formats -------------------------------------------------
BAD_FILES = ["dir/research-01.json", "dir\\research-01.json", "..", "research..json", "../research-01.json",
             "C:research-01.json", "C:\\frozen\\research-01.json", "/abs/research-01.json", "research:01.json",
             "", ".", None]


@pytest.mark.parametrize("value", BAD_FILES)
@pytest.mark.parametrize("section", ["research_pace", "derived_segments", "landmarks"])
def test_ac3_file_with_a_directory_drive_dotdot_or_colon_is_rejected(freeze, section, value):
    manifest = copy.deepcopy(freeze.manifest)
    if section == "landmarks":
        manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    manifest[section]["file"] = value
    assert any(v.startswith(f"{section}.file") for v in fm.manifest_violations(manifest))


BAD_PATHS = ["/experiments/e1_lite/ANALYSIS_PLAN.md", "experiments\\e1_lite\\ANALYSIS_PLAN.md",
             "C:/repo/experiments/e1_lite/ANALYSIS_PLAN.md", "C:experiments/ANALYSIS_PLAN.md",
             "experiments//e1_lite/ANALYSIS_PLAN.md", "./experiments/ANALYSIS_PLAN.md",
             "experiments/../ANALYSIS_PLAN.md", "experiments/e1_lite/", "", None]


@pytest.mark.parametrize("value", BAD_PATHS)
def test_ac3_plan_path_that_is_not_a_slash_relative_path_is_rejected(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["analysis_plans"]["e1"]["path"] = value
    assert any(v.startswith("analysis_plans.e1.path") for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("value", [p for p in BAD_PATHS if p is not None])
def test_ac3_code_path_that_is_not_a_slash_relative_path_is_rejected(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["code"]["files"][value] = "d" * 64
    assert any(v.startswith("code.files has a key") for v in fm.manifest_violations(manifest))


BAD_SHA = ["A" * 64, "a" * 63, "a" * 65, "g" * 64, " " + "a" * 63, "a" * 64 + "\n", 1, None]
SHA_FIELDS = [("research_pace", "sha256"), ("derived_segments", "sha256"), ("holdout", "list_sha256"),
              ("analysis_plans.e1", "sha256"), ("landmarks", "sha256"), ("code.files", None),
              ("route_snapshots", "sha256"), ("route_snapshots", "request_key")]


@pytest.mark.parametrize("value", BAD_SHA)
@pytest.mark.parametrize("where,field", SHA_FIELDS)
def test_ac3_sha256_that_is_not_64_lowercase_hex_is_rejected(freeze, where, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    manifest["route_snapshots"] = [route_item()]
    assert fm.manifest_violations(manifest) == []
    if where == "analysis_plans.e1":
        manifest["analysis_plans"]["e1"][field] = value
    elif where == "code.files":
        manifest["code"]["files"][PLAN_PATH.replace("ANALYSIS_PLAN.md", "x.py")] = value
    elif where == "route_snapshots":
        manifest["route_snapshots"][0][field] = value
    else:
        manifest[where][field] = value
    assert fm.manifest_violations(manifest) != []


def test_ac3_valid_names_and_paths_are_accepted():
    assert fm.is_valid_file_name("research-01.json")
    assert fm.is_valid_file_name("derived_public.json")
    assert fm.is_valid_relative_path("experiments/e1_lite/ANALYSIS_PLAN.md")
    assert fm.is_valid_relative_path("src/moto_copilot/contracts/freeze_manifest.py")


# --- H-2 (FM-4): no trip id, coordinate, date or time, GPX name or private path ------------
@pytest.mark.parametrize("section,field,value", [
    ("research_pace", "category_scheme", "curv-tercile-T101-300"),
    ("research_pace", "file", "T101.json"),
    ("derived_segments", "ingest_version", "ingest-2026-11-15"),
    ("derived_segments", "ingest_version", "ingest-09:30"),
    ("research_pace", "category_scheme", "near-12.3456-45.6789"),
    ("derived_segments", "file", "ride.gpx"),
    ("derived_segments", "file", "RIDE.GPX")])
def test_h2_private_content_in_a_free_string_is_rejected(freeze, section, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest[section][field] = value
    assert any("(FM-4)" in v for v in fm.manifest_violations(manifest))


def test_h2_paths_under_data_are_rejected(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["analysis_plans"]["e1"]["path"] = "data/private/plan.md"
    manifest["code"]["files"]["data/private/x.py"] = "d" * 64
    violations = fm.manifest_violations(manifest)
    assert sum("private data/ directory" in v for v in violations) == 2


def test_h2_violation_messages_do_not_echo_values(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["file"] = "T101-12.34567.gpx"
    manifest["analysis_plans"]["e1"]["path"] = "data/private/secret.md"
    text = " ".join(fm.manifest_violations(manifest))
    assert "T101" not in text and "12.34567" not in text and "secret" not in text


def test_h2_written_manifest_has_no_trip_id_coordinate_or_other_date(freeze, tmp_path):
    path = tmp_path / "FM-20261118-01.json"
    fm.write_manifest_once(path, freeze.manifest)
    text = path.read_text(encoding="utf-8")
    assert re.search(r"T[0-9]{3}", text) is None
    assert re.search(r"[0-9]{1,3}\.[0-9]{4,}", text) is None
    dates = re.findall(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text)
    assert sorted(dates) == ["2026-11-15", "2026-11-18"]  # holdout.rule (fixed by FM-3) and created_at
    assert "data/" not in text and ".gpx" not in text.lower()


# --- AC(4): holdout list hash (FM-5) --------------------------------------------------------
def test_ac4_holdout_hash_of_t003_t001_is_sha256_of_t001_comma_t003():
    expected = hashlib.sha256("T001,T003".encode("utf-8")).hexdigest()
    assert fm.holdout_list_sha256(["T003", "T001"]) == expected
    assert fm.holdout_list_sha256(("T001", "T003")) == expected


def test_ac4_algorithm_matches_designate_holdout_source_read_not_run():
    """Read designate_holdout.py as text (it is never imported or run): it sorts the holdout trip
    ids and hashes ','.join(...).encode(), whose default encoding is UTF-8."""
    source = DESIGNATE_HOLDOUT.read_text(encoding="utf-8")
    assert 'holdout_ids = sorted(t["trip_id"] for t in holdout)' in source
    assert 'digest = hashlib.sha256(",".join(holdout_ids).encode()).hexdigest()' in source


@pytest.mark.parametrize("trip_ids", [["T001", "T001"], ["T001,T002"], ["T001", 2]])
def test_ac4_holdout_list_that_does_not_identify_one_list_is_refused(trip_ids):
    with pytest.raises(ValueError):
        fm.holdout_list_sha256(trip_ids)


def test_ac4_empty_holdout_list_hashes_the_empty_text():
    assert fm.holdout_list_sha256([]) == hashlib.sha256(b"").hexdigest()


# --- AC(5): route_snapshots and FrozenEntry (FM-7) -----------------------------------------
def test_ac5_route_snapshot_item_with_the_four_keys_is_accepted(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [route_item(), route_item("abcdef0123", "c" * 64)]
    assert fm.manifest_violations(manifest) == []


@pytest.mark.parametrize("key", fm.ROUTE_SNAPSHOT_KEYS)
def test_ac5_route_snapshot_item_without_a_key_is_rejected(freeze, key):
    manifest = copy.deepcopy(freeze.manifest)
    item = route_item()
    del item[key]
    manifest["route_snapshots"] = [item]
    assert any(f"missing the key {key!r}" in v for v in fm.manifest_violations(manifest))


def test_ac5_route_snapshot_item_with_a_fifth_key_is_rejected(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [{**route_item(), "fetched_at": "x"}]
    assert any("unknown key" in v for v in fm.manifest_violations(manifest))


@pytest.mark.parametrize("route_id", ["RS-0123456788", "RS-ABCDEF0123", "RG-0123456789", "R01", "SN-0123456789"])
def test_ac5_route_id_without_the_snapshot_hex_is_rejected(freeze, route_id):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [{**route_item(), "route_id": route_id}]
    assert any(v.startswith("route_snapshots[0].route_id") for v in fm.manifest_violations(manifest))


def test_ac5_duplicate_snapshot_id_is_rejected(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [route_item(request_key="a" * 64), route_item(request_key="c" * 64)]
    assert "route_snapshots has a snapshot_id more than once (FM-7)" in fm.manifest_violations(manifest)


def test_ac5_duplicate_request_key_is_rejected(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [route_item("0123456789"), route_item("abcdef0123")]
    assert "route_snapshots has a request_key more than once (FM-7)" in fm.manifest_violations(manifest)


@pytest.mark.parametrize("value", [{}, None, "x"])
def test_ac5_route_snapshots_must_be_a_list_of_objects(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = value if value != {} else [value]
    assert fm.manifest_violations(manifest) != []


def test_ac5_frozen_entry_from_an_item_without_route_id_has_the_same_values(freeze):
    item = route_item()
    manifest = copy.deepcopy(freeze.manifest)
    manifest["route_snapshots"] = [item]
    assert fm.manifest_violations(manifest) == []
    entry = FrozenEntry.from_mapping({k: v for k, v in item.items() if k != "route_id"})
    assert entry.is_well_formed()
    assert (entry.request_key, entry.snapshot_id, entry.sha256) == (
        item["request_key"], item["snapshot_id"], item["sha256"])


# --- AC(6): verification fails closed (S45, SB2-T12) ---------------------------------------
@pytest.mark.parametrize("which", ["pace", "derived"])
def test_ac6_any_changed_byte_of_a_frozen_table_stops(freeze, which):
    path = freeze.pace_path if which == "pace" else freeze.derived_path
    data = bytearray(path.read_bytes())
    position = data.index(b"1")  # some digit inside the JSON
    data[position:position + 1] = b"2"
    path.write_bytes(bytes(data))
    assert_raises_without_result(freeze.verify, "hash_mismatch")


@pytest.mark.parametrize("which", ["pace", "derived"])
def test_ac6_missing_frozen_table_stops(freeze, which):
    (freeze.pace_path if which == "pace" else freeze.derived_path).unlink()
    assert_raises_without_result(freeze.verify, "file_missing")


@pytest.mark.parametrize("field,value", [
    ("pace_version", "research-02"), ("category_scheme", "curv-tercile-5-10"), ("margin_coeff", 0.25),
    ("margin_basis", "loo_rule"), ("min_segments", 2), ("method", "median_weighted"),
    ("ingest_version", "ingest-other"), ("n_trips", 4)])
def test_ac6_header_value_that_differs_from_the_manifest_stops(freeze, field, value):
    assert freeze.header[field] != value
    freeze.rewrite_pace(lambda data: data["pace_header"].__setitem__(field, value))
    assert_raises_without_result(freeze.verify, "header_mismatch")


@pytest.mark.parametrize("field,value", [("margin_coeff", 0.25), ("min_segments", 2), ("n_trips", 4)])
def test_ac6_manifest_value_that_differs_from_the_header_stops(freeze, field, value):
    freeze.manifest["research_pace"][field] = value
    assert_raises_without_result(freeze.verify, "header_mismatch")


def test_ac6_bool_does_not_equal_a_number(freeze):
    freeze.rewrite_pace(lambda data: data["pace_header"].__setitem__("min_segments", True))
    assert_raises_without_result(freeze.verify, "header_mismatch")


def test_ac6_pace_table_that_breaks_contract_3_stops(freeze):
    freeze.rewrite_pace(lambda data: data["pace_categories"][0].__setitem__("n_segments", 99))
    error = assert_raises_without_result(freeze.verify, "contract_violation")
    assert error.details and "T1" not in str(error)


def test_ac6_derived_rows_with_a_holdout_trip_stop(freeze):
    rows = freeze.rows + [seg("T190", 0, 50.0, role="holdout")]
    freeze.rewrite_derived(rows)
    assert_raises_without_result(freeze.verify, "derived_rows_mismatch")


def test_ac6_derived_rows_with_two_ingest_versions_stop(freeze):
    rows = [dict(r, ingest_version="ingest-other") if r["trip_id"] == "T103" else r for r in freeze.rows]
    freeze.rewrite_derived(rows)
    assert_raises_without_result(freeze.verify)


def test_ac6_derived_rows_whose_ingest_version_differs_from_the_manifest_stop(freeze):
    freeze.manifest["derived_segments"]["ingest_version"] = "ingest-x1-2"  # R-18-13: another value inside FG-6
    assert_raises_without_result(freeze.verify, "derived_rows_mismatch")


def test_ac6_derived_trips_that_differ_from_header_trip_ids_stop(freeze):
    freeze.rewrite_derived([r for r in freeze.rows if r["trip_id"] != "T103"])
    assert_raises_without_result(freeze.verify)


def test_ac6_derived_trip_set_check_itself(freeze):
    """Item 4 on its own: the rows are fine for contracts 1 and 3 but a header trip has no row."""
    header = dict(freeze.header, trip_ids=freeze.header["trip_ids"] + ["T104"])
    with pytest.raises(fm.FreezeVerificationError) as info:
        fm._check_derived_rows(freeze.manifest["derived_segments"], header, freeze.rows)
    assert info.value.reason == "derived_rows_mismatch"


def test_ac6_non_pace_row_check_itself(freeze):
    """Item 4 on its own: a holdout row is refused even when the trip set and n_rows agree."""
    rows = freeze.rows + [seg("T104", 0, 50.0, role="holdout")]
    header = dict(freeze.header, trip_ids=freeze.header["trip_ids"] + ["T104"])
    section = dict(freeze.manifest["derived_segments"], n_rows=len(rows))
    with pytest.raises(fm.FreezeVerificationError) as info:
        fm._check_derived_rows(section, header, rows)
    assert info.value.reason == "derived_rows_mismatch" and "not pace" in str(info.value)


def test_ac6_n_rows_that_differs_stops(freeze):
    freeze.manifest["derived_segments"]["n_rows"] += 1
    assert_raises_without_result(freeze.verify, "derived_rows_mismatch")


def test_ac6_derived_table_that_breaks_contract_1_stops(freeze):
    rows = [dict(r) for r in freeze.rows]
    rows[0]["start_time"] = "2026-11-01T08:00:00+08:00"  # the private column has no place in the public table
    freeze.rewrite_derived(rows)
    assert_raises_without_result(freeze.verify, "contract_violation")


def test_ac6_changed_plan_stops(freeze):
    path = freeze.repo / PLAN_PATH
    path.write_bytes(path.read_bytes().replace(b"synthetic", b"Synthetic"))
    assert_raises_without_result(freeze.verify, "plan_mismatch")


def test_ac6_missing_plan_stops(freeze):
    (freeze.repo / PLAN_PATH).unlink()
    assert_raises_without_result(freeze.verify, "file_missing")


@pytest.mark.parametrize("text", ['{"pace_header": {}, "pace_header": {}, "pace_categories": []}',
                                  '{"pace_header": {}, "pace_categories": [NaN]}', "[]",
                                  '{"pace_header": {}, "pace_categories": [], "extra": 1}'])
def test_ac6_pace_file_that_is_not_the_expected_json_stops(freeze, text):
    freeze.pace_path.write_bytes(text.encode("utf-8"))
    freeze.manifest["research_pace"]["sha256"] = fm.rule_b_file_sha256(freeze.pace_path)
    assert_raises_without_result(freeze.verify, "unreadable")


def test_ac6_invalid_manifest_stops_before_any_file_is_read(freeze, monkeypatch):
    opened = []
    monkeypatch.setattr(fm, "_read_bytes", lambda *a: opened.append(a))
    del freeze.manifest["holdout"]
    assert_raises_without_result(freeze.verify, "invalid_manifest")
    assert opened == []


# --- AC(7): code fingerprint (FM-6) ----------------------------------------------------------
def test_ac7_scope_is_the_fm6_rule(freeze):
    assert fm.code_fingerprint_paths(freeze.repo) == [
        "experiments/e1_lite/freeze.py",
        "src/moto_copilot/contracts/__init__.py",
        "src/moto_copilot/contracts/freeze_manifest.py",
        "src/moto_copilot/contracts/schemas.py",
        "src/moto_copilot/contracts/validate.py",
        "src/moto_copilot/ingest/__init__.py",
        "src/moto_copilot/ingest/segments.py",
        "src/moto_copilot/ingest/sub/deep.py",
        "src/moto_copilot/pace/__init__.py",
    ]


def test_ac7_same_content_in_lf_and_crlf_has_the_same_hash(tmp_path):
    lf, crlf = tmp_path / "lf.py", tmp_path / "crlf.py"
    lf.write_bytes(b"def f():\n    return 1\n")
    crlf.write_bytes(b"def f():\r\n    return 1\r\n")
    assert fm.rule_t_file_sha256(lf) == fm.rule_t_file_sha256(crlf) == hashlib.sha256(lf.read_bytes()).hexdigest()


def test_ac7_checkout_with_crlf_still_verifies(freeze):
    for relative in fm.code_fingerprint_paths(freeze.repo):
        path = freeze.repo / relative
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo)
    assert isinstance(freeze.verify(), fm.VerifiedFreeze)


@pytest.mark.parametrize("relative", ["src/moto_copilot/pace/table.py", "experiments/e1_lite/new/extra.py",
                                      "src/moto_copilot/ingest/sub/more.py"])
def test_ac7_one_more_file_in_scope_fails(freeze, relative):
    path = freeze.repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"w = 0\n")
    error = assert_raises_without_result(freeze.verify, "code_mismatch")
    # R1-18-02: the message gives counts only; the unrecorded path is never echoed.
    assert relative not in str(error) and relative.rsplit("/", 1)[-1] not in str(error)
    assert "1 file(s) not recorded, 0 recorded file(s) missing" in str(error)
    assert error.details == []


@pytest.mark.parametrize("relative", ["src/moto_copilot/ingest/segments.py", "experiments/e1_lite/freeze.py",
                                      "src/moto_copilot/contracts/validate.py"])
def test_ac7_one_file_less_in_scope_fails(freeze, relative):
    (freeze.repo / relative).unlink()
    assert_raises_without_result(freeze.verify, "code_mismatch")


@pytest.mark.parametrize("relative", ["src/moto_copilot/ingest/__init__.py", "src/moto_copilot/contracts/schemas.py",
                                      "experiments/e1_lite/freeze.py"])
def test_ac7_one_changed_file_fails(freeze, relative):
    path = freeze.repo / relative
    path.write_bytes(path.read_bytes() + b"# changed\n")
    assert_raises_without_result(freeze.verify, "code_mismatch")


def test_ac7_lone_cr_in_code_is_a_change(freeze):
    path = freeze.repo / "src/moto_copilot/pace/__init__.py"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r"))
    assert_raises_without_result(freeze.verify, "code_mismatch")


def test_ac7_files_outside_the_scope_do_not_matter(freeze):
    (freeze.repo / "src/moto_copilot/contracts/other.py").write_bytes(b"changed\n")
    (freeze.repo / "src/moto_copilot/routing/engine.py").unlink()
    (freeze.repo / "experiments/e1_lite/notes.md").write_bytes(b"not code\n")
    assert isinstance(freeze.verify(), fm.VerifiedFreeze)


def test_ac7_manifest_with_an_extra_recorded_path_fails(freeze):
    freeze.manifest["code"]["files"]["src/moto_copilot/pace/gone.py"] = "d" * 64
    assert_raises_without_result(freeze.verify, "code_mismatch")


def test_ac7_missing_scope_directory_is_an_error(freeze):
    import shutil
    shutil.rmtree(freeze.repo / "experiments" / "e1_lite")
    with pytest.raises(FileNotFoundError):
        fm.code_fingerprint_paths(freeze.repo)
    assert_raises_without_result(freeze.verify)


def test_ac7_fingerprint_of_this_repository_lists_the_fm6_files():
    """Reads only tracked source under src/ and experiments/e1_lite/ (nothing under data/)."""
    files = fm.code_fingerprint(REPO_ROOT)
    for relative in fm.CODE_CONTRACT_FILES:
        assert relative in files
    assert "src/moto_copilot/pace/table.py" in files and "src/moto_copilot/ingest/gpx.py" in files
    assert all(p.startswith(("src/moto_copilot/ingest/", "src/moto_copilot/pace/", "experiments/e1_lite/",
                             "src/moto_copilot/contracts/")) for p in files)
    assert all(re.fullmatch(r"[0-9a-f]{64}", h) for h in files.values())


# --- R-18-1, R-18-3: the two SHA-256 rules ---------------------------------------------------
def test_r18_3c_rule_t_replaces_crlf_once_not_to_a_fixed_point():
    assert fm.rule_t_sha256(b"a\r\r\nb") == hashlib.sha256(b"a\r\nb").hexdigest()


def test_r18_1_rule_t_keeps_everything_but_crlf():
    assert fm.rule_t_sha256(b"a\r\nb\n") == hashlib.sha256(b"a\nb\n").hexdigest()
    assert fm.rule_t_sha256(b"a\rb") == hashlib.sha256(b"a\rb").hexdigest()       # a lone CR stays
    assert fm.rule_t_sha256(b"\xef\xbb\xbfa") == hashlib.sha256(b"\xef\xbb\xbfa").hexdigest()  # a BOM stays
    assert fm.rule_t_sha256(b"a") != fm.rule_t_sha256(b"a\n")                        # no final newline added


def test_r18_1_rule_b_is_the_raw_bytes():
    assert fm.rule_b_sha256(b"a\r\nb") == hashlib.sha256(b"a\r\nb").hexdigest()
    assert fm.rule_b_sha256(b"a\r\nb") != fm.rule_b_sha256(b"a\nb")


def test_r18_1_fingerprint_uses_rule_t(freeze):
    files = fm.code_fingerprint(freeze.repo)
    path = "src/moto_copilot/ingest/segments.py"
    assert files[path] == fm.rule_t_sha256((freeze.repo / path).read_bytes())


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"])
def test_r18_3a_plan_in_lf_or_crlf_verifies_and_hashes_like_lf(freeze, newline):
    path = freeze.repo / PLAN_PATH
    path.write_bytes(PLAN_TEXT.encode("utf-8").replace(b"\n", newline))
    assert freeze.manifest["analysis_plans"]["e1"]["sha256"] == hashlib.sha256(PLAN_TEXT.encode("utf-8")).hexdigest()
    assert isinstance(freeze.verify(), fm.VerifiedFreeze)


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"])
def test_r18_3a_plan_with_a_changed_non_newline_byte_stops(freeze, newline):
    path = freeze.repo / PLAN_PATH
    path.write_bytes(PLAN_TEXT.replace("tests", "Tests").encode("utf-8").replace(b"\n", newline))
    assert_raises_without_result(freeze.verify, "plan_mismatch")


def test_r18_3a_plan_with_a_lone_cr_inserted_stops(freeze):
    path = freeze.repo / PLAN_PATH
    path.write_bytes(PLAN_TEXT.encode("utf-8").replace(b"plan_id", b"plan\r_id"))
    assert_raises_without_result(freeze.verify, "plan_mismatch")


@pytest.mark.parametrize("which", ["pace", "derived"])
def test_r18_3b_frozen_table_with_only_its_newlines_changed_stops(freeze, which):
    """Rule B is not rule T: the research pace table and the derived table are hashed as raw bytes."""
    path = freeze.pace_path if which == "pace" else freeze.derived_path
    original = path.read_bytes()
    changed = other_newlines(original)
    assert changed != original and fm.rule_t_sha256(changed) == fm.rule_t_sha256(original)
    path.write_bytes(changed)
    assert_raises_without_result(freeze.verify, "hash_mismatch")


@pytest.mark.parametrize("newline", [b"\n", b"\r\n"])
def test_r18_3d_manifest_file_in_lf_or_crlf_passes_its_own_hash_check(freeze, tmp_path, newline):
    path = tmp_path / "FM-20261118-01.json"
    digest = fm.write_manifest_once(path, freeze.manifest)
    path.write_bytes(path.read_bytes().replace(b"\n", newline))
    loaded = fm.verify_manifest_file_sha256(path, digest)
    assert loaded.manifest == freeze.manifest and loaded.sha256 == digest
    assert fm.read_manifest(path).sha256 == digest


def test_r18_2_manifest_file_with_a_changed_byte_fails_its_own_hash_check(freeze, tmp_path):
    path = tmp_path / "FM-20261118-01.json"
    digest = fm.write_manifest_once(path, freeze.manifest)
    path.write_bytes(path.read_bytes().replace(b"synthetic", b"real"))
    assert_raises_without_result(lambda: fm.verify_manifest_file_sha256(path, digest), "manifest_hash_mismatch")


def test_r18_2_manifest_file_that_is_not_format_1_is_refused(freeze, tmp_path):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["extra"] = 1
    path = tmp_path / "bad.json"
    path.write_bytes(json.dumps(manifest).encode("utf-8"))
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.read_manifest(path)
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.verify_manifest_file_sha256(path, fm.rule_t_file_sha256(path))


@pytest.mark.parametrize("text", ['{"format": 1, "format": 1}', '{"a": NaN}', "\ufeff{}", "not json"])
def test_r18_2_manifest_file_that_is_not_strict_json_is_refused(tmp_path, text):
    path = tmp_path / "bad.json"
    path.write_bytes(text.encode("utf-8"))
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.read_manifest(path)


def test_r18_2_missing_manifest_file_is_refused(tmp_path):
    assert_raises_without_result(lambda: fm.read_manifest(tmp_path / "none.json"), "file_missing")


# --- R-18-2: landmark file, rule B ----------------------------------------------------------
@pytest.fixture
def landmarks(freeze, tmp_path):
    path = tmp_path / "landmarks.json"
    path.write_bytes(b'{"landmarks": []}\n')
    freeze.manifest["landmarks"] = {"file": "landmarks.json", "sha256": fm.rule_b_file_sha256(path),
                                    "list_basis": "public12"}
    return path


def test_r18_2_landmarks_null_accepts_only_no_file(freeze, tmp_path):
    fm.verify_landmarks_file(freeze.manifest, None)
    other = tmp_path / "landmarks.json"
    other.write_bytes(b"{}\n")
    assert_raises_without_result(lambda: fm.verify_landmarks_file(freeze.manifest, other), "landmarks_mismatch")


def test_r18_2_recorded_landmark_file_verifies(freeze, landmarks):
    fm.verify_landmarks_file(freeze.manifest, landmarks)
    assert_raises_without_result(lambda: fm.verify_landmarks_file(freeze.manifest, None), "landmarks_mismatch")


def test_r18_2_landmark_file_with_a_changed_byte_or_newline_stops(freeze, landmarks):
    original = landmarks.read_bytes()
    landmarks.write_bytes(original.replace(b"[]", b"[1]"))
    assert_raises_without_result(lambda: fm.verify_landmarks_file(freeze.manifest, landmarks), "landmarks_mismatch")
    landmarks.write_bytes(other_newlines(original))
    assert_raises_without_result(lambda: fm.verify_landmarks_file(freeze.manifest, landmarks), "landmarks_mismatch")
    landmarks.unlink()
    assert_raises_without_result(lambda: fm.verify_landmarks_file(freeze.manifest, landmarks), "file_missing")


# --- AC(8), R-18-4: write once, UTF-8, LF only ---------------------------------------------
def test_ac8_existing_target_is_an_error_and_keeps_its_bytes(tmp_path):
    path = tmp_path / "out.json"
    path.write_bytes(b"existing\r\n")
    with pytest.raises(FileExistsError):
        fm.write_text_once(path, "new\n")
    assert path.read_bytes() == b"existing\r\n"


def test_ac8_existing_manifest_is_not_overwritten(freeze, tmp_path):
    path = tmp_path / "FM-20261118-01.json"
    fm.write_manifest_once(path, freeze.manifest)
    before = path.read_bytes()
    changed = copy.deepcopy(freeze.manifest)
    changed["data_origin"] = "real"
    with pytest.raises(FileExistsError):
        fm.write_manifest_once(path, changed)
    assert path.read_bytes() == before


def test_ac8_invalid_manifest_is_never_written(freeze, tmp_path):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["pace_version"] = "user-01"
    path = tmp_path / "FM-20261118-01.json"
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.write_manifest_once(path, manifest)
    assert not path.exists()


def test_ac8_directory_is_not_created(tmp_path):
    with pytest.raises(FileNotFoundError):
        fm.write_text_once(tmp_path / "missing" / "out.json", "x\n")
    assert not (tmp_path / "missing").exists()


def test_r18_4_written_bytes_are_utf8_with_lf_only(freeze, tmp_path):
    path = tmp_path / "FM-20261118-01.json"
    digest = fm.write_manifest_once(path, freeze.manifest)
    data = path.read_bytes()
    assert b"\r" not in data and data.endswith(b"\n")
    assert data.decode("utf-8") == fm.manifest_text(freeze.manifest)
    assert "§" in data.decode("utf-8")  # non-ASCII kept as UTF-8, not escaped
    assert digest == fm.rule_t_sha256(data) == fm.rule_b_sha256(data)
    other = tmp_path / "text.txt"
    assert fm.write_text_once(other, "a\nb\n") == hashlib.sha256(b"a\nb\n").hexdigest()
    assert other.read_bytes() == b"a\nb\n"


@pytest.mark.parametrize("text", ["a\r\nb\n", "a\rb\n"])
def test_r18_4_text_with_a_cr_is_refused_and_nothing_is_written(tmp_path, text):
    path = tmp_path / "out.txt"
    with pytest.raises(ValueError):
        fm.write_text_once(path, text)
    assert not path.exists()


def test_r18_4_manifest_round_trips(freeze, tmp_path):
    path = tmp_path / "FM-20261118-01.json"
    fm.write_manifest_once(path, freeze.manifest)
    assert fm.read_manifest(path).manifest == freeze.manifest


# --- AC(9): imports ------------------------------------------------------------------------
def test_ac9_module_imports_only_the_standard_library_and_contracts():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    contracts_modules = {p.stem for p in MODULE_PATH.parent.glob("*.py")}
    absolute, relative = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            absolute += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                absolute.append(node.module)
            else:
                assert node.level == 1, "an import reaches above moto_copilot.contracts"
                relative += [node.module] if node.module else [alias.name for alias in node.names]
    for name in absolute:
        top = name.split(".")[0]
        assert top in sys.stdlib_module_names or name.startswith("moto_copilot.contracts"), name
        assert top != "__future__" or name == "__future__"
    assert relative and all(name.split(".")[0] in contracts_modules for name in relative)
    product = ("ingest", "pace", "routing", "routes", "weather", "planner", "ui", "app")
    names = absolute + relative
    assert not any(part in product for name in names for part in name.split("."))
    called = {node.func.id for node in ast.walk(tree)
              if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert "__import__" not in called and "importlib" not in " ".join(absolute)


def test_ac9_module_has_no_network_or_gpx_reading():
    source = MODULE_PATH.read_text(encoding="utf-8")
    for word in ("socket", "urllib", "http", "requests", "read_gpx"):
        assert re.search(rf"\b{word}\b", source) is None, word


# --- Correction of cycle 1 R1 (audit/issue-18-c1-r1.md) --------------------------------------
# Every value below is invented for the test: the trip ids, paths, dates and numbers name nothing.
def counting(monkeypatch, name: str) -> list:
    """Replace fm.<name> by a wrapper that records each call's first argument (or `what`)."""
    calls, original = [], getattr(fm, name)

    def wrapper(*args, **kwargs):
        calls.append(args[1] if name == "_read_bytes" else args[0])
        return original(*args, **kwargs)
    monkeypatch.setattr(fm, name, wrapper)
    return calls


def read_whats(calls: list) -> list:
    return [c for c in calls if isinstance(c, str)]


# R1-18-01 (H-2): FM-4 content in any free field is refused and never serialized.
R1_COUNTER_EXAMPLES = [  # the reviewer's four, verbatim
    (("research_pace", "ingest_version"), r"C:\synthetic-private\ride.json", ["synthetic-private", "ride.json"]),
    (("research_pace", "category_scheme"), "24.1,121.1", ["24.1", "121.1"]),
    (("research_pace", "file"), "rideT101.json", ["T101"]),
    (("analysis_plans", "e1", "path"), "Data/private/plan.md", ["private/plan", "Data/"]),
]
MORE_FM4_CASES = [
    (("research_pace", "ingest_version"), "ingest-t101", ["t101"]),
    (("research_pace", "ingest_version"), "ingest-T1012", ["T1012"]),
    (("research_pace", "ingest_version"), "ingest-2026/11/15", ["2026/11/15"]),
    (("research_pace", "ingest_version"), "ingest-2026.11.15", ["2026.11.15"]),
    (("research_pace", "ingest_version"), "ingest-20261115", ["20261115"]),
    (("research_pace", "ingest_version"), "ingest-9:30", ["9:30"]),
    (("research_pace", "category_scheme"), "near-24N-121E-24\N{DEGREE SIGN}", ["24\N{DEGREE SIGN}"]),
    (("research_pace", "category_scheme"), "curv-tercile-12.5-30", ["12.5"]),
    (("derived_segments", "ingest_version"), "ingest/b1", ["ingest/b1"]),
    (("derived_segments", "ingest_version"), "home:ride", ["home:ride"]),
    (("derived_segments", "file"), "ride.FIT", ["ride.FIT"]),
    (("derived_segments", "file"), "ride.gpx.json", ["ride.gpx"]),
    (("analysis_plans", "e1", "path"), "DATA/plan.md", ["DATA/"]),
    (("analysis_plans", "e1", "path"), "data./plan.md", ["data./"]),
    (("analysis_plans", "e1", "path"), "data /plan.md", ["data /"]),
    (("analysis_plans", "e1", "path"), "experiments/e1_lite/T101.md", ["T101"]),
    (("analysis_plans", "e1", "path"), "experiments/e1_lite/plan.md.", ["plan.md."]),
]


def set_field(manifest: dict, where: tuple, value) -> None:
    record = manifest
    for step in where[:-1]:
        record = record[step]
    record[where[-1]] = value


@pytest.mark.parametrize("where,value,secrets", R1_COUNTER_EXAMPLES + MORE_FM4_CASES)
def test_r1_18_01_fm4_content_is_refused_in_check_and_write(freeze, tmp_path, where, value, secrets):
    manifest = copy.deepcopy(freeze.manifest)
    set_field(manifest, where, value)
    violations = fm.manifest_violations(manifest)
    assert any("(FM-4)" in v for v in violations)
    text = " ".join(violations)
    assert all(s not in text for s in secrets)  # no value is echoed
    with pytest.raises(fm.FreezeManifestFormatError) as info:
        fm.manifest_text(manifest)
    assert all(s not in str(info.value) for s in secrets)
    path = tmp_path / "FM-20261118-02.json"
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.write_manifest_once(path, manifest)
    assert not path.exists()
    assert_raises_without_result(lambda: fm.verify_freeze(manifest, freeze.frozen, freeze.repo), "invalid_manifest")


FREE_FIELDS = [("data_origin",), ("research_pace", "pace_version"), ("research_pace", "file"),
               ("research_pace", "category_scheme"), ("research_pace", "margin_basis"), ("research_pace", "method"),
               ("research_pace", "ingest_version"), ("derived_segments", "file"), ("derived_segments", "version"),
               ("derived_segments", "ingest_version"), ("landmarks", "file"), ("landmarks", "list_basis"),
               ("analysis_plans", "e1", "plan_id"), ("analysis_plans", "e1", "path"), ("code", "files")]


@pytest.mark.parametrize("where", FREE_FIELDS)
def test_r1_18_01_every_string_field_refuses_an_embedded_trip_id(freeze, where):
    """Every string field of format 1 that is not a hash, id, timestamp or fixed value is covered."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    if where == ("code", "files"):
        manifest["code"]["files"]["src/moto_copilot/pace/rideT101.py"] = "d" * 64
    elif where == ("analysis_plans", "e1", "path"):
        set_field(manifest, where, "experiments/e1_lite/rideT101.md")
    else:
        set_field(manifest, where, "rideT101")
    assert fm.manifest_violations(manifest) != []
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.manifest_text(manifest)


def test_r1_18_01_free_string_fields_are_all_the_string_fields(freeze):
    """Structural completeness: the scanned fields plus the fixed/format-checked ones are every
    string-valued field of a format-1 manifest."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    manifest["route_snapshots"] = [route_item()]
    strings = set()
    for key, value in manifest.items():
        if isinstance(value, str):
            strings.add((key,))
        elif isinstance(value, dict):
            for sub, inner in value.items():
                if isinstance(inner, str):
                    strings.add((key, sub))
                elif isinstance(inner, dict) and key == "analysis_plans":
                    strings |= {(key, sub, f) for f, v in inner.items() if isinstance(v, str)}
        elif isinstance(value, list):
            strings |= {(key, f) for item in value for f, v in item.items() if isinstance(v, str)}
    scanned = {tuple(f) for f in FREE_FIELDS if f != ("code", "files")}
    fixed_or_format = {("format",), ("manifest_id",), ("created_at",), ("holdout", "rule"), ("code", "normalization"),
                       ("research_pace", "sha256"), ("derived_segments", "sha256"), ("holdout", "list_sha256"),
                       ("landmarks", "sha256"), ("analysis_plans", "e1", "sha256"), ("route_snapshots", "route_id"),
                       ("route_snapshots", "request_key"), ("route_snapshots", "snapshot_id"),
                       ("route_snapshots", "sha256")}
    assert strings == scanned | fixed_or_format
    scanned_labels = {label for label, _, _ in fm._free_strings(manifest)}
    assert scanned_labels == {".".join(f) for f in scanned} | {"code.files (a path)"}


def test_r1_18_01_real_shapes_still_pass(freeze):
    """The real value shapes (CL-E1-5's table) and this repository's FM-6 paths are not refused."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"].update(ingest_version="ingest-b1-1", category_scheme="curv-tercile-120-450",
                                     pace_version="research-01", file="research-01.json")
    manifest["derived_segments"].update(ingest_version="ingest-b1-1", file="derived-public-01.json")
    manifest["analysis_plans"]["e1"].update(path="experiments/e1_lite/ANALYSIS_PLAN.md")
    manifest["code"]["files"] = fm.code_fingerprint(REPO_ROOT)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12+c1"}
    assert fm.manifest_violations(manifest) == []


# R1-18-02 (H-2): code mismatch messages carry counts, never paths.
def test_r1_18_02_reviewer_counter_example_echoes_no_path(monkeypatch, tmp_path):
    monkeypatch.setattr(fm, "code_fingerprint_paths", lambda root: ["src/moto_copilot/pace/T101.py"])
    error = assert_raises_without_result(lambda: fm.verify_code_fingerprint(
        {"src/moto_copilot/pace/table.py": "d" * 64}, tmp_path), "code_mismatch")
    assert "T101" not in str(error) and "table.py" not in str(error) and "src/" not in str(error)
    assert "1 file(s) not recorded, 1 recorded file(s) missing" in str(error)


def test_r1_18_02_added_missing_and_changed_files_echo_no_path(freeze):
    added = freeze.repo / "src/moto_copilot/pace/T101.py"
    added.write_bytes(b"x = 0\n")
    error = assert_raises_without_result(freeze.verify, "code_mismatch")
    assert "T101" not in str(error) and "src/" not in str(error)
    added.unlink()
    freeze.manifest["code"]["files"]["src/moto_copilot/pace/T202-2026-11-15.py"] = "d" * 64
    error = assert_raises_without_result(
        lambda: fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo), "code_mismatch")
    assert "T202" not in str(error) and "2026" not in str(error)
    del freeze.manifest["code"]["files"]["src/moto_copilot/pace/T202-2026-11-15.py"]
    changed = freeze.repo / "src/moto_copilot/ingest/segments.py"
    changed.write_bytes(changed.read_bytes() + b"# T303\n")
    error = assert_raises_without_result(freeze.verify, "code_mismatch")
    assert "segments" not in str(error) and "T303" not in str(error) and error.details == []


def test_r1_18_02_no_verification_message_names_a_path(freeze, tmp_path):
    """The other failure messages of verify_freeze name the file's role, not its path."""
    freeze.derived_path.unlink()  # R-18-13: the FG-3 name stays, the file is gone
    error = assert_raises_without_result(freeze.verify, "file_missing")
    assert DERIVED_FILE not in str(error) and str(freeze.frozen) not in str(error)


# R1-18-03 (H-3): the first mismatch stops before any further file is read.
def test_r1_18_03_set_mismatch_reads_no_code_file(freeze, monkeypatch):
    (freeze.repo / "src/moto_copilot/pace/extra.py").write_bytes(b"x = 0\n")
    reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(lambda: fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo),
                                 "code_mismatch")
    assert reads == []


def test_r1_18_03_recorded_file_missing_reads_no_code_file(freeze, monkeypatch):
    (freeze.repo / "src/moto_copilot/pace/__init__.py").unlink()
    reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(lambda: fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo),
                                 "code_mismatch")
    assert reads == []


def test_r1_18_03_first_hash_mismatch_stops_after_that_file(freeze, monkeypatch):
    first = fm.code_fingerprint_paths(freeze.repo)[0]
    path = freeze.repo / first
    path.write_bytes(path.read_bytes() + b"# changed\n")
    reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(lambda: fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo),
                                 "code_mismatch")
    assert [Path(p) for p in reads] == [freeze.repo / first]


def test_r1_18_03_matching_scope_reads_each_file_once_in_order(freeze, monkeypatch):
    reads = counting(monkeypatch, "rule_t_file_sha256")
    fm.verify_code_fingerprint(freeze.manifest["code"]["files"], freeze.repo)
    assert [Path(p) for p in reads] == [freeze.repo / p for p in fm.code_fingerprint_paths(freeze.repo)]


def test_r1_18_03_real_scope_counter_examples(monkeypatch):
    """The reviewer's real-scope probes: the true FM-6 listing of this repository, with the
    hash-read replaced by a recorder (no file content is read in the mismatch cases)."""
    expected = fm.code_fingerprint(REPO_ROOT)
    calls = []
    monkeypatch.setattr(fm, "rule_t_file_sha256", lambda path: calls.append(path) or "0" * 64)
    assert_raises_without_result(lambda: fm.verify_code_fingerprint(expected, REPO_ROOT), "code_mismatch")
    assert len(calls) == 1 and len(expected) > 1  # the first file differs: nothing after it is read
    calls.clear()
    real_paths = fm.code_fingerprint_paths(REPO_ROOT)
    monkeypatch.setattr(fm, "code_fingerprint_paths", lambda root: real_paths + ["src/moto_copilot/pace/T101.py"])
    error = assert_raises_without_result(lambda: fm.verify_code_fingerprint(expected, REPO_ROOT), "code_mismatch")
    assert calls == [] and "T101" not in str(error)


def test_r1_18_03_pace_hash_mismatch_reads_nothing_after_it(freeze, monkeypatch):
    freeze.pace_path.write_bytes(freeze.pace_path.read_bytes() + b" ")
    reads = counting(monkeypatch, "_read_bytes")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(freeze.verify, "hash_mismatch")
    assert read_whats(reads) == ["research pace table"] and code_reads == []


def test_r1_18_03_header_mismatch_reads_nothing_after_the_pace_table(freeze, monkeypatch):
    freeze.manifest["research_pace"]["min_segments"] = 2
    reads = counting(monkeypatch, "_read_bytes")
    assert_raises_without_result(freeze.verify, "header_mismatch")
    assert read_whats(reads) == ["research pace table"]


def test_r1_18_03_contract_violation_reads_no_plan_or_code(freeze, monkeypatch):
    freeze.rewrite_pace(lambda data: data["pace_categories"][0].__setitem__("n_segments", 99))
    reads = counting(monkeypatch, "_read_bytes")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(freeze.verify, "contract_violation")
    assert read_whats(reads) == ["research pace table", "derived segment table"] and code_reads == []


def test_r1_18_03_plan_mismatch_reads_no_code(freeze, monkeypatch):
    plan = freeze.repo / PLAN_PATH
    plan.write_bytes(plan.read_bytes() + b"x")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(freeze.verify, "plan_mismatch")
    assert code_reads == []


# R1-18-04 (H-3): malformed JSON values go through the dedicated exception or the violation list.
def test_r1_18_04_huge_integer_is_a_violation_not_an_overflow(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["margin_coeff"] = 10 ** 400
    violations = fm.manifest_violations(manifest)
    assert violations == ["research_pace.margin_coeff is not a finite number"]
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.check_manifest(manifest)


def test_r1_18_04_huge_integer_in_a_manifest_file_is_refused(freeze, tmp_path):
    path = tmp_path / "huge.json"
    text = fm.manifest_text(freeze.manifest).replace('"margin_coeff": 0.2', '"margin_coeff": 1' + "0" * 400)
    assert ("1" + "0" * 400) in text
    path.write_bytes(text.encode("utf-8"))
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.read_manifest(path)


def test_r1_18_04_deeply_nested_manifest_file_is_refused(tmp_path):
    path = tmp_path / "deep.json"
    path.write_bytes(b"[" * 100000 + b"]" * 100000)
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.read_manifest(path)


@pytest.mark.parametrize("field,value", [("trip_id", ["T101"]), ("seg_index", {}), ("length_m", 10 ** 400),
                                         ("ingest_version", [INGEST_VERSION]), ("quality", {"ok": True}),
                                         ("short_stop_time_s", 10 ** 400)])
def test_r1_18_04_malformed_derived_value_raises_the_dedicated_exception(freeze, monkeypatch, field, value):
    """The reviewer's counter-example (trip_id ["T101"]) and others, with the recorded hash correct."""
    rows = [dict(r) for r in freeze.rows]
    rows[0][field] = value
    freeze.rewrite_derived(rows)
    reads = counting(monkeypatch, "_read_bytes")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    error = assert_raises_without_result(freeze.verify, "contract_violation")
    assert "T101" not in str(error) and INGEST_VERSION not in str(error)
    assert read_whats(reads) == ["research pace table", "derived segment table"] and code_reads == []


@pytest.mark.parametrize("mutate", [
    lambda d: d["pace_header"].__setitem__("trip_ids", [["T101"], "T102", "T103"]),
    lambda d: d["pace_header"].__setitem__("trip_ids", "T101"),
    lambda d: d["pace_header"].__setitem__("built_at", {"t": 1}),
    lambda d: d["pace_categories"][0].__setitem__("n_segments", [1]),
    lambda d: d["pace_categories"].append("C4"),
])
def test_r1_18_04_malformed_pace_value_raises_the_dedicated_exception(freeze, monkeypatch, mutate):
    freeze.rewrite_pace(mutate)
    reads = counting(monkeypatch, "_read_bytes")
    error = assert_raises_without_result(freeze.verify)
    assert error.reason in ("contract_violation", "unreadable")
    assert read_whats(reads) == ["research pace table"]  # stopped before the derived table


def test_r1_18_04_huge_integer_in_the_pace_header_is_refused(freeze):
    freeze.rewrite_pace(lambda d: d["pace_header"].__setitem__("n_trips", 10 ** 400))
    assert_raises_without_result(freeze.verify, "contract_violation")


def test_r1_18_04_validator_failure_becomes_the_dedicated_exception(freeze, monkeypatch):
    """Should an existing validator still raise on some value, the caller sees FreezeVerificationError."""
    def broken(*args, **kwargs):
        raise TypeError("unhashable type: 'list' (synthetic)")
    monkeypatch.setattr(fm, "validate_derived_segments", broken)
    error = assert_raises_without_result(freeze.verify, "contract_violation")
    assert error.__cause__ is None and "synthetic" not in str(error)


@pytest.mark.parametrize("value", ["ingest-2026-11-15", "ingest-2026/11/15", "ingest-2026.11.15", "ingest-2026_11_15",
                                   "ingest-2026-1-5", "ingest-20261115", "ingest-9:30", "ingest-09:30"])
def test_r1_18_01_the_date_and_time_rule_itself_fires(freeze, value):
    """The date/time rule on its own (other FM-4 rules may also fire for some of these)."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["ingest_version"] = value
    assert "research_pace.ingest_version contains a date or a time (FM-4)" in fm.manifest_violations(manifest)


# --- Cycle 2 (ruling-20261119-issue18-c1; CL-E1-6, CL-E1-7) --------------------------------------
# Every string below is invented; none points at a real place, trip or file (R-18-11, E-3).
from moto_copilot.pace import build_pace_table, category_scheme, tercile_thresholds  # noqa: E402


def landmarked(manifest: dict) -> dict:
    manifest = copy.deepcopy(manifest)
    manifest["landmarks"] = {"file": "landmarks.json", "sha256": "c" * 64, "list_basis": "public12"}
    return manifest


def grammar_violations(manifest: dict, rule: str) -> list[str]:
    return [v for v in fm.manifest_violations(manifest) if f"({rule})" in v]


# R-18-11 (a): the 17 strings of R2 and of the Alternate's probes B and C, in the 8 open fields.
CYCLE2_STRINGS = [
    "lat=24,lon=121", "24,121", "24N 121E",                                              # R2
    "N24E121", "lat24lon121", "24n121e", "x24y121", "24 121", "24_121", "24;121",       # probe C
    "geo-u4pruyd", "8FVC2222+22", "twentyfour-north",
    "curv-tercile-24-121", "curv-tercile-500000-5000000", "curv-tercile-100000000-200000000",  # probe B
    "ingest-b1-24121",
]
OPEN_FIELDS = [  # (where, label, placements)
    (("research_pace", "category_scheme"), "research_pace.category_scheme", ("{}",)),
    (("research_pace", "ingest_version"), "research_pace.ingest_version", ("{}",)),
    (("derived_segments", "ingest_version"), "derived_segments.ingest_version", ("{}",)),
    (("research_pace", "file"), "research_pace.file", ("{}", "{}.json")),
    (("derived_segments", "file"), "derived_segments.file", ("{}", "{}.json")),
    (("landmarks", "file"), "landmarks.file", ("{}", "{}.json")),
    (("analysis_plans", "e1", "path"), "analysis_plans.e1.path", ("{}", "experiments/e1_lite/{}.md")),
    (("code", "files"), "code.files", ("{}", "src/moto_copilot/pace/{}.py")),
]
CYCLE2_CASES = [(s, where, label, placement.format(s))
                for s in CYCLE2_STRINGS for where, label, placements in OPEN_FIELDS for placement in placements]


def test_cycle2_case_count():
    assert len(CYCLE2_STRINGS) == 17 and len(OPEN_FIELDS) == 8 and len(CYCLE2_CASES) == 17 * 13


@pytest.mark.parametrize("original,where,label,value", CYCLE2_CASES)
def test_r18_11a_out_of_grammar_content_is_refused_everywhere(freeze, tmp_path, monkeypatch, original, where, label,
                                                              value):
    manifest = landmarked(freeze.manifest)
    if where == ("code", "files"):
        manifest["code"]["files"][value] = "d" * 64
    else:
        set_field(manifest, where, value)
    violations = fm.manifest_violations(manifest)
    assert any(v.startswith(label) and "(FG-" in v for v in violations)   # the field's grammar refuses it
    text = " ".join(violations)
    assert original not in text and value not in text
    with pytest.raises(fm.FreezeManifestFormatError) as info:
        fm.manifest_text(manifest)
    assert original not in str(info.value)
    path = tmp_path / "FM-20261119-01.json"
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.write_manifest_once(path, manifest)
    assert not path.exists()
    reads = counting(monkeypatch, "_read_bytes")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    assert_raises_without_result(lambda: fm.verify_freeze(manifest, freeze.frozen, freeze.repo), "invalid_manifest")
    assert reads == [] and code_reads == []


def test_r18_11a_cycle1_scan_alone_would_accept_most_of_these(freeze):
    """Why the grammars are needed: with only the cycle 1 checks (no FG-* messages), many of the
    cases above produce no violation. Shown on the scan's output, without changing the module."""
    passed_scan = 0
    for original, where, label, value in CYCLE2_CASES:
        manifest = landmarked(freeze.manifest)
        if where == ("code", "files"):
            manifest["code"]["files"][value] = "d" * 64
        else:
            set_field(manifest, where, value)
        if not [v for v in fm.manifest_violations(manifest) if "(FG-" not in v]:
            passed_scan += 1
    assert passed_scan > 0


# R-18-11 (b): the boundaries of each rule.
@pytest.mark.parametrize("value,ok", [("research-01.json", True), ("research-02.json", False),
                                      ("user-01.json", False), ("research-01.JSON", False),
                                      ("research-1.json", False), (" research-01.json", False)])
def test_r18_11b_fg2_research_pace_file(freeze, value, ok):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["file"] = value
    assert (grammar_violations(manifest, "FG-2") == []) is ok


@pytest.mark.parametrize("value,ok", [("derived-public-01.json", True), ("derived_public.json", False),
                                      ("derived-public-02.json", False), ("derived-public-1.json", False),
                                      ("derived-public-001.json", False), ("derived-public-01.JSON", False)])
def test_r18_11b_fg3_derived_segments_file(freeze, value, ok):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["derived_segments"]["file"] = value
    assert (grammar_violations(manifest, "FG-3") == []) is ok


def test_r18_11b_fg2_fg3_follow_pace_version_digits_as_written(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"].update(pace_version="research-123", file="research-123.json")
    manifest["derived_segments"]["file"] = "derived-public-123.json"
    assert fm.manifest_violations(manifest) == []
    manifest["derived_segments"]["file"] = "derived-public-0123.json"
    assert grammar_violations(manifest, "FG-3") != []


def test_r18_11b_fg2_fg3_without_a_valid_pace_version_check_only_their_patterns(freeze):
    """Supplement 1: the comparison cannot be made; the pattern still applies."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["pace_version"] = "user-01"
    violations = fm.manifest_violations(manifest)
    assert any(v.startswith("research_pace.pace_version") for v in violations)
    assert grammar_violations(manifest, "FG-2") == [] and grammar_violations(manifest, "FG-3") == []
    manifest["research_pace"]["file"] = "user-01.json"
    manifest["derived_segments"]["file"] = "derived_public.json"
    assert grammar_violations(manifest, "FG-2") != [] and grammar_violations(manifest, "FG-3") != []


@pytest.mark.parametrize("value,ok", [("landmarks.json", True), ("landmarks-home.json", False),
                                      ("Landmarks.json", False), ("landmarks.json ", False)])
def test_r18_11b_fg4_landmarks_file(freeze, value, ok):
    manifest = landmarked(freeze.manifest)
    manifest["landmarks"]["file"] = value
    assert (grammar_violations(manifest, "FG-4") == []) is ok


FG5_OK = ["curv-tercile-0-0", "curv-tercile-5-5", "curv-tercile-25-120", "curv-tercile-20-120",
          "curv-tercile-120-450", "curv-tercile-9995-9995", "curv-tercile-0-9995"]
FG5_BAD = ["curv-tercile-24-121", "curv-tercile-120-25", "curv-tercile-10000-10000", "curv-tercile-025-120",
           "curv-tercile-25-120-5", "curv-tercile-25", "curv-spike0-80-250", "Curv-tercile-25-120",
           "curv-tercile-25-120\n", "curv-tercile-25 -120", "curv-tercile- 25-120",
           "curv-tercile-\uff12\uff15-120", "curv-tercile-+25-120", "curv-tercile--25-120", "curv-tercile-25.0-120",
           "curv-tercile-00-120", "", "curv-tercile-25-12O"]


@pytest.mark.parametrize("value", FG5_OK)
def test_r18_11b_fg5_category_scheme_accepted(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["category_scheme"] = value
    assert grammar_violations(manifest, "FG-5") == []


@pytest.mark.parametrize("value", FG5_BAD)
def test_r18_11b_fg5_category_scheme_refused(freeze, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["category_scheme"] = value
    assert grammar_violations(manifest, "FG-5") != []


FG6_OK = ["ingest-b1-1", "ingest-b1-99", "ingest-b2-10", "ingest-n2-41", "ingest-x1-1"]
FG6_BAD = ["ingest-test", "ingest-b1", "ingest-b1-0", "ingest-b0-1", "ingest-b1-01", "ingest-b1-100",
           "ingest-b12-345", "ingest-b12-3", "ingest-n24-1", "ingest-n24-121", "ingest-B1-1", "ingest-0.3", "ingest-b1-1 ", "ingest-b1-1\n",
           " ingest-b1-1", "ingest-b1-\uff11"]


@pytest.mark.parametrize("field", ["research_pace", "derived_segments"])
@pytest.mark.parametrize("value", FG6_OK)
def test_r18_11b_fg6_ingest_version_accepted(freeze, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest[field]["ingest_version"] = value
    assert grammar_violations(manifest, "FG-6") == []


@pytest.mark.parametrize("field", ["research_pace", "derived_segments"])
@pytest.mark.parametrize("value", FG6_BAD)
def test_r18_11b_fg6_ingest_version_refused(freeze, field, value):
    manifest = copy.deepcopy(freeze.manifest)
    manifest[field]["ingest_version"] = value
    assert any(v.startswith(f"{field}.ingest_version") for v in grammar_violations(manifest, "FG-6"))


@pytest.mark.parametrize("plan_id,path,ok", [
    ("E1-AP-v1", "experiments/e1_lite/ANALYSIS_PLAN.md", True),
    ("E1-AP-v2", "experiments/e1_lite/ANALYSIS_PLAN.md", True),
    ("E1-AP-v2", "experiments/e1_lite/ANALYSIS_PLAN_v2.md", True),
    ("E1-AP-v1", "experiments/e1_lite/ANALYSIS_PLAN_v1.md", True),
    ("E1-AP-v1", "experiments/e1_lite/ANALYSIS_PLAN_v2.md", False),
    ("E1-AP-v2", "experiments/e1_lite/ANALYSIS_PLAN_v02.md", False),
    ("E1-AP-v2", "experiments/e1_lite/plan.md", False),
    ("E1-AP-v2", "experiments/e1_lite/sub/ANALYSIS_PLAN.md", False),
    ("E1-AP-v2", "docs/ANALYSIS_PLAN.md", False),
    ("E1-AP-v2", "experiments/e1_lite/analysis_plan.md", False),
    ("E1-AP-v0", "experiments/e1_lite/ANALYSIS_PLAN_v0.md", False),   # supplement 2: invalid plan_id
    ("E1-AP-v0", "experiments/e1_lite/ANALYSIS_PLAN.md", True),       # only the first path then
])
def test_r18_11b_fg7_plan_path(freeze, plan_id, path, ok):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["analysis_plans"]["e1"].update(plan_id=plan_id, path=path)
    assert (grammar_violations(manifest, "FG-7") == []) is ok


@pytest.mark.parametrize("path,ok", [
    ("experiments/e1_lite/run_e1.py", True), ("src/moto_copilot/pace/__init__.py", True),
    ("src/moto_copilot/ingest/sub/deep.py", True), ("experiments/e1_lite/holdout_eval.py", True),
    ("src/moto_copilot/contracts/freeze_manifest.py", True),
    ("src/moto_copilot/routing/engine.py", False), ("src/moto_copilot/contracts/other.py", False),
    ("data/private/x.py", False), ("src/moto_copilot/pace/notes.txt", False), ("src/moto_copilot/pace/x.PY", False),
    ("src/moto_copilot/pace/a-b.py", False), ("src/moto_copilot/pace/.hidden.py", False),
    ("src/moto_copilot/pace/X.py", False), ("src/moto_copilot/pace/a12.py", False),
    ("src/moto_copilot/pace/n2e1.py", False), ("src/moto_copilot/pace/1a.py", False),
    ("src/moto_copilot/pace/t101.py", False), ("src/moto_copilot/pace/sub24/x.py", False),
    ("src/moto_copilot/pace", False), ("src/moto_copilot/pace/.py", False),
])
def test_r18_11b_fg8_code_files_key(freeze, path, ok):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["code"]["files"][path] = "d" * 64
    assert (grammar_violations(manifest, "FG-8") == []) is ok


def test_r18_9_fg8_message_counts_keys_and_names_none(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["code"]["files"]["src/moto_copilot/pace/lat24lon121.py"] = "d" * 64
    manifest["code"]["files"]["src/moto_copilot/pace/x24y121.py"] = "d" * 64
    [message] = grammar_violations(manifest, "FG-8")
    assert "2 key(s)" in message and "24" not in message


def test_r18_9_messages_do_not_echo_the_compared_value(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"].update(pace_version="research-77", file="research-01.json")
    manifest["derived_segments"]["file"] = "derived-public-01.json"
    text = " ".join(fm.manifest_violations(manifest))
    assert "(FG-2)" in text and "(FG-3)" in text
    assert "77" not in text and "research-01" not in text and "derived-public-01" not in text


# R-18-11 (c): legitimate values are not refused.
def test_r18_11c_this_repository_fm6_paths_and_plan_path_pass(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["code"]["files"] = fm.code_fingerprint(REPO_ROOT)
    manifest["analysis_plans"]["e1"]["path"] = fm.PLAN_PATH
    assert grammar_violations(manifest, "FG-7") == [] and grammar_violations(manifest, "FG-8") == []
    assert fm.manifest_violations(manifest) == []


def test_r18_11c_ingest_default_and_built_header_pass(freeze):
    manifest = copy.deepcopy(freeze.manifest)
    real_version = IngestParams().ingest_version
    rows = [dict(r, ingest_version=real_version) for r in freeze.rows]
    header, _ = build_pace_table(rows, sorted({r["trip_id"] for r in rows}), pace_version="research-01",
                                 min_segments=1, built_at=BUILT_AT)
    manifest["research_pace"].update(ingest_version=header["ingest_version"], category_scheme=header["category_scheme"])
    manifest["derived_segments"]["ingest_version"] = real_version
    assert fm.manifest_violations(manifest) == []
    assert freeze.header["category_scheme"] == freeze.manifest["research_pace"]["category_scheme"]


def test_r18_11c_tercile_thresholds_always_give_an_fg5_scheme(freeze):
    """Synthetic curvatures over the whole range of the curvature measure (0 to 9000 deg/km)."""
    import random
    rng = random.Random(18)
    manifest = copy.deepcopy(freeze.manifest)
    for _ in range(2000):
        curvatures = [rng.uniform(0, 9000) for _ in range(rng.randint(1, 40))]
        if rng.random() < 0.3:
            curvatures = [rng.choice([0.0, 2.4, 2.6, 8999.9, 9000.0]) for _ in curvatures]
        manifest["research_pace"]["category_scheme"] = category_scheme(*tercile_thresholds(curvatures))
        assert grammar_violations(manifest, "FG-5") == []


def test_r18_10_canonical_names():
    assert fm.research_pace_file_name("research-01") == "research-01.json"
    assert fm.derived_segments_file_name("research-01") == "derived-public-01.json"
    assert fm.derived_segments_file_name("research-123") == "derived-public-123.json"
    assert fm.LANDMARKS_FILE == "landmarks.json"
    assert fm.PLAN_PATH == "experiments/e1_lite/ANALYSIS_PLAN.md"
    assert fm.plan_paths("E1-AP-v2") == ("experiments/e1_lite/ANALYSIS_PLAN.md",
                                         "experiments/e1_lite/ANALYSIS_PLAN_v2.md")
    assert fm.plan_paths("E1-AP-v0") == fm.plan_paths(None) == ("experiments/e1_lite/ANALYSIS_PLAN.md",)
    for bad in ("user-01", "research-1", None, "research-01\n"):
        with pytest.raises(ValueError):
            fm.research_pace_file_name(bad)
        with pytest.raises(ValueError):
            fm.derived_segments_file_name(bad)


def test_r18_10_names_from_the_functions_pass_the_check(freeze):
    manifest = landmarked(freeze.manifest)
    for version in ("research-01", "research-42", "research-007"):
        manifest["research_pace"].update(pace_version=version, file=fm.research_pace_file_name(version))
        manifest["derived_segments"]["file"] = fm.derived_segments_file_name(version)
        manifest["landmarks"]["file"] = fm.LANDMARKS_FILE
        for path in fm.plan_paths("E1-AP-v3"):
            manifest["analysis_plans"]["e1"].update(plan_id="E1-AP-v3", path=path)
            assert fm.manifest_violations(manifest) == []


# R-18-11 (d): values inside a grammar pass, by CL-E1-7 §3.4 (not a violation of the structure check).
@pytest.mark.parametrize("where,value", [(("research_pace", "category_scheme"), "curv-tercile-25-120"),
                                         (("research_pace", "ingest_version"), "ingest-n2-41"),
                                         (("derived_segments", "ingest_version"), "ingest-n2-41")])
def test_r18_11d_in_grammar_values_pass(freeze, where, value):
    manifest = copy.deepcopy(freeze.manifest)
    set_field(manifest, where, value)
    assert fm.manifest_violations(manifest) == []


# R-18-9: the other readers stop with invalid_manifest before reading anything else.
def test_r18_9_verify_landmarks_file_stops_before_reading(freeze, monkeypatch, tmp_path):
    manifest = landmarked(freeze.manifest)
    manifest["landmarks"]["file"] = "lat24lon121.json"
    landmark = tmp_path / "landmarks.json"
    landmark.write_bytes(b"{}\n")
    reads = counting(monkeypatch, "_read_bytes")
    assert_raises_without_result(lambda: fm.verify_landmarks_file(manifest, landmark), "invalid_manifest")
    assert reads == []


@pytest.mark.parametrize("reader", ["read_manifest", "verify_manifest_file_sha256"])
def test_r18_9_manifest_file_readers_refuse_out_of_grammar_values(freeze, tmp_path, monkeypatch, reader):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["category_scheme"] = "lat=24,lon=121"
    path = tmp_path / "bad.json"
    path.write_bytes((json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    reads = counting(monkeypatch, "_read_bytes")
    call = (lambda: fm.read_manifest(path)) if reader == "read_manifest" else \
        (lambda: fm.verify_manifest_file_sha256(path, fm.rule_t_file_sha256(path)))
    error = assert_raises_without_result(call, "invalid_manifest")
    assert "lat=24" not in str(error)
    assert read_whats(reads) == ["manifest file"]  # only the manifest itself was read


# CL-E1-6, R-18-5 to R-18-7: numbers that are not finite once parsed.
SENTINEL = 271828.5  # a synthetic number written into the JSON, then replaced by the literal under test


def with_literal(text: str, literal: str) -> bytes:
    assert text.count(repr(SENTINEL)) == 1
    return text.replace(repr(SENTINEL), literal).encode("utf-8")


@pytest.mark.parametrize("literal", ["1e999", "-1e999", "1E400", "1.8e308"])
@pytest.mark.parametrize("where", ["derived length_m", "header margin_coeff", "category speed_kmh"])
def test_r18_7a_non_finite_literal_in_a_frozen_table_is_refused(freeze, monkeypatch, literal, where):
    if where == "derived length_m":
        rows = [dict(r) for r in freeze.rows]
        rows[0]["length_m"] = SENTINEL
        freeze.derived_path.write_bytes(with_literal(derived_text(rows), literal))
        freeze.manifest["derived_segments"]["sha256"] = fm.rule_b_file_sha256(freeze.derived_path)
        expected_reads = ["research pace table", "derived segment table"]
    else:
        data = json.loads(freeze.pace_path.read_text(encoding="utf-8"))
        if where == "header margin_coeff":
            data["pace_header"]["margin_coeff"] = SENTINEL
        else:
            data["pace_categories"][0]["speed_kmh"] = SENTINEL
        freeze.pace_path.write_bytes(with_literal(json.dumps(data, indent=2) + "\n", literal))
        freeze.manifest["research_pace"]["sha256"] = fm.rule_b_file_sha256(freeze.pace_path)
        expected_reads = ["research pace table"]
    reads = counting(monkeypatch, "_read_bytes")
    code_reads = counting(monkeypatch, "rule_t_file_sha256")
    error = assert_raises_without_result(freeze.verify, "unreadable")
    assert literal not in str(error) and literal.lower() not in str(error).lower().replace("unreadable", "")
    assert read_whats(reads) == expected_reads and code_reads == []  # R-18-7 (b): no plan, no code read


@pytest.mark.parametrize("literal", ["1e999", "-1e999"])
def test_r18_7a_non_finite_literal_in_the_manifest_file_is_refused(freeze, tmp_path, literal):
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["margin_coeff"] = SENTINEL
    path = tmp_path / "FM-20261119-01.json"
    path.write_bytes(with_literal(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", literal))
    with pytest.raises(fm.FreezeManifestFormatError) as info:
        fm.read_manifest(path)
    assert literal not in str(info.value)
    with pytest.raises(fm.FreezeManifestFormatError) as info:
        fm.verify_manifest_file_sha256(path, fm.rule_t_file_sha256(path))
    assert literal not in str(info.value)


def test_r18_7a_the_same_value_written_finitely_verifies(freeze):
    """Control: the sentinel replaced by a finite literal goes through."""
    rows = [dict(r) for r in freeze.rows]
    rows[0]["length_m"] = SENTINEL
    freeze.derived_path.write_bytes(with_literal(derived_text(rows), "1000.0"))
    freeze.manifest["derived_segments"]["sha256"] = fm.rule_b_file_sha256(freeze.derived_path)
    assert isinstance(freeze.verify(), fm.VerifiedFreeze)


@pytest.mark.parametrize("text,expected", [("1e308", 1e308), ("1e-999", 0.0), ("-0.0", -0.0), ("[1.5, 2]", [1.5, 2]),
                                           ('{"a": 1e308}', {"a": 1e308}), ("123456789012345678901234567890",
                                                                            123456789012345678901234567890)])
def test_r18_7c_public_parser_accepts_finite_values(text, expected):
    assert fm.parse_strict_json(text.encode("utf-8")) == expected


@pytest.mark.parametrize("text", ["1e999", "-1e999", "1.8e308", '{"a": [1e400]}', "NaN", "Infinity", "-Infinity",
                                  '{"a": 1, "a": 2}', "\ufeff{}", "not json", "[" * 100000 + "]" * 100000])
def test_r18_7c_public_parser_refuses(text):
    with pytest.raises(ValueError) as info:
        fm.parse_strict_json(text.encode("utf-8"))
    message = str(info.value)
    assert len(message) < 120 and "1e999" not in message and "not json" not in message


def test_r18_7c_public_parser_refuses_non_utf8_without_echoing_bytes():
    with pytest.raises(ValueError) as info:
        fm.parse_strict_json(b'{"a": "\xff\xfe"}')
    assert "xff" not in str(info.value) and "0xff" not in str(info.value)


def test_r18_6_the_module_parses_every_file_with_the_public_parser():
    """One parser for every check (R-18-6): json.loads appears only inside parse_strict_json."""
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    callers = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
               for inner in ast.walk(node) if isinstance(inner, ast.Attribute) and inner.attr == "loads"}
    assert callers == {"parse_strict_json"}
    users = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
             for inner in ast.walk(node) if isinstance(inner, ast.Name) and inner.id == "parse_strict_json"}
    assert {"read_manifest", "verify_manifest_file_sha256", "_parse_object"} <= users


# R-18-12: the module's statements match the checks.
def test_r18_12_module_does_not_claim_to_exclude_coordinates():
    source = MODULE_PATH.read_text(encoding="utf-8")
    assert "coordinate ... in any free string" not in source
    assert not re.search(r"no trip id, coordinate", source)
    assert "does not claim that a manifest holds" in source and "not complete" in source


@pytest.mark.parametrize("field,value", [("research_pace", "research-1.json"), ("derived_segments", "derived-public-1.json"),
                                         ("derived_segments", "derived-public-.json")])
def test_r18_11b_fg2_fg3_patterns_hold_without_the_comparison(freeze, field, value):
    """With pace_version invalid there is nothing to compare with; the digit count of the pattern
    (two or more) still decides (supplement 1)."""
    manifest = copy.deepcopy(freeze.manifest)
    manifest["research_pace"]["pace_version"] = "user-01"
    manifest[field]["file"] = value
    rule = "FG-2" if field == "research_pace" else "FG-3"
    assert any(v.startswith(f"{field}.file") for v in grammar_violations(manifest, rule))
