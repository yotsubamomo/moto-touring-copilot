"""E2-3 (Issue #49), part 1: the E2 freeze manifest format and its checks (`experiments/e2/manifest.py`).

SPEC-E2 v1 EM-1 to EM-8, EF-6, CL-E2-1 (`docs/governance/records/decisions/derivation-spec-e2.md`
section 5.5, Ticket section 6.3). AC(1), AC(2), AC(3), AC(5), AC(7) and AC(10) are here; the freeze
script's AC(4), AC(6), AC(8), AC(9) and the end-to-end checks are in `tests/test_e2_freeze.py`.

Every value is synthetic: hashes are made-up hex strings, ids are invented, the program trees are
written into pytest's tmp_path. No GPX, no `data/` file, no `.env` and no network; nothing here is
an E2 result.
"""
from __future__ import annotations

import ast
import copy
import importlib.util
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from moto_copilot.contracts import freeze_manifest as fm

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
MODULE_PATH = E2_DIR / "manifest.py"
E1_MANIFEST = ROOT / "experiments" / "freeze" / "FM-20261120-01.json"

# manifest.py imports its sibling bank.py by name, as a script in experiments/e2/ would.
sys.path.insert(0, str(E2_DIR))
try:
    _SPEC = importlib.util.spec_from_file_location("e2_manifest", MODULE_PATH)
    e2m = importlib.util.module_from_spec(_SPEC)
    sys.modules[_SPEC.name] = e2m
    _SPEC.loader.exec_module(e2m)
finally:
    sys.path.remove(str(E2_DIR))
bank = e2m.bank


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


H = {c: c * 64 for c in "0123456789abcdef"}
RA, RB = "RS-00000000a1", "RS-00000000b2"
VALID = {
    "format": "moto-e2-freeze-manifest/1",
    "manifest_id": "E2FM-20261205-01",
    "created_at": "2026-12-05T10:00:00+08:00",
    "data_origin": "synthetic",
    "purpose": "formal",
    "e1_manifest": {"manifest_id": "FM-20261201-01", "path": "experiments/freeze/FM-20261201-01.json",
                    "sha256": H["1"]},
    "research_pace": {"pace_version": "research-01", "sha256": H["2"], "category_scheme": "curv-tercile-70-215",
                      "margin_coeff": 0.2},
    "analysis_plans": {"e2": {"plan_id": "E2-AP-v1", "path": "experiments/e2/ANALYSIS_PLAN.md", "sha256": H["3"]}},
    "bank": {"file": "E2-BANK-v1.json", "sha256": H["4"]},
    "answer_key": {"file": "E2-KEY-v1.json", "sha256": H["5"]},
    "profile": {"file": "E2-PROFILE-v1.json", "sha256": H["6"]},
    "vocabulary": {"file": "E2-VOCAB-v1.json", "sha256": H["7"]},
    "counts": {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2, "n_expected_feasible": 10,
               "n_expected_infeasible": 2, "n_round_trip": 5},
    "run_order": [f"Q{i:02d}" for i in range(1, 13)],
    "settings": {"model": "claude-sonnet-5-5", "effort": "medium", "max_tokens": 4096, "repetitions": 1,
                 "a2_max_model_calls": 10, "group_order": ["A1", "A2", "A3"]},
    "route_snapshots": [{"route_id": RA, "request_key": H["8"], "snapshot_id": "SN-00000000a1", "sha256": H["9"]},
                        {"route_id": RB, "request_key": H["a"], "snapshot_id": "SN-00000000b2", "sha256": H["b"]}],
    "route_catalogs": [{"route_id": RA, "catalog_version": "cat-0123456789", "file": f"catalog-{RA}.json",
                        "sha256": H["c"]},
                       {"route_id": RB, "catalog_version": "cat-abcdef0123", "file": f"catalog-{RB}.json",
                        "sha256": H["d"]}],
    "data_bundles": [{"bundle_id": "DB-01", "file": "bundle-DB-01.json", "sha256": H["e"]}],
    "code": {"normalization": "crlf-to-lf", "files": {"experiments/e2/manifest.py": H["f"],
                                                       "src/moto_copilot/contracts/freeze_manifest.py": H["0"]}},
    "real_trip": None,
}


def m(**changes) -> dict:
    out = copy.deepcopy(VALID)
    out.update(changes)
    return out


def at(path: str, value) -> dict:
    """VALID with the value at a dotted path (list positions as digits) replaced."""
    out = copy.deepcopy(VALID)
    parts = path.split(".")
    node = out
    for part in parts[:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    last = parts[-1]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value
    return out


# ================================================================ AC (1) EM-1, EM-2
def test_ac1_the_synthetic_valid_manifest_has_no_violation():
    assert e2m.manifest_violations(VALID) == []
    e2m.check_manifest(VALID)


def test_ac1_the_top_level_key_set_is_em2():
    assert e2m.TOP_LEVEL_KEYS == ("format", "manifest_id", "created_at", "data_origin", "purpose", "e1_manifest",
                                  "research_pace", "analysis_plans", "bank", "answer_key", "profile", "vocabulary",
                                  "counts", "run_order", "settings", "route_snapshots", "route_catalogs",
                                  "data_bundles", "code", "real_trip")
    assert set(VALID) == set(e2m.TOP_LEVEL_KEYS)


@pytest.mark.parametrize("key", list(VALID))
def test_ac1_each_missing_top_level_key_is_refused(key):
    broken = m()
    del broken[key]
    found = e2m.manifest_violations(broken)
    assert any(f"missing the key {key}" in v for v in found)
    with pytest.raises(e2m.E2ManifestFormatError):
        e2m.check_manifest(broken)


def test_ac1_an_unknown_top_level_key_is_refused_without_naming_it():
    found = e2m.manifest_violations(m(notes="free text"))
    assert found == ["manifest has a key outside its closed key set"]
    assert "notes" not in " ".join(found)


SECTION_PATHS = ["e1_manifest", "research_pace", "analysis_plans", "analysis_plans.e2", "bank", "answer_key",
                 "profile", "vocabulary", "counts", "settings", "code", "route_snapshots.0", "route_catalogs.0",
                 "data_bundles.0"]


def _node(record, path):
    for part in path.split("."):
        record = record[int(part)] if isinstance(record, list) else record[part]
    return record


@pytest.mark.parametrize("path", SECTION_PATHS)
def test_ac1_an_unknown_key_inside_each_section_is_refused(path):
    broken = m()
    _node(broken, path)["extra"] = "x"
    # route_snapshots items use E1-2's own message for the same rule
    assert any("outside its closed key set" in v or "unknown key" in v for v in e2m.manifest_violations(broken))


@pytest.mark.parametrize("path", SECTION_PATHS)
def test_ac1_a_missing_key_inside_each_section_is_refused(path):
    broken = m()
    node = _node(broken, path)
    del node[next(iter(node))]
    assert any("missing the key" in v for v in e2m.manifest_violations(broken))


@pytest.mark.parametrize("value", ["moto-freeze-manifest/1", "moto-e2-freeze-manifest/2", "", None, 1])
def test_ac1_a_format_other_than_moto_e2_freeze_manifest_1_is_refused(value):
    assert "format is not moto-e2-freeze-manifest/1" in e2m.manifest_violations(m(format=value))


@pytest.mark.parametrize("value", [{}, [], "none", 0, False, {"trip": "x"}])
def test_ac1_real_trip_not_null_is_refused(value):
    assert any("real_trip is not null" in v for v in e2m.manifest_violations(m(real_trip=value)))


@pytest.mark.parametrize("key,value", [("data_origin", "simulated"), ("data_origin", None),
                                       ("purpose", "trial"), ("purpose", None)])
def test_ac1_data_origin_and_purpose_are_closed_enumerations(key, value):
    assert e2m.manifest_violations(m(**{key: value}))


def test_ac1_a_non_object_manifest_is_refused():
    assert e2m.manifest_violations([VALID]) == ["the manifest must be a JSON object"]


def test_cl_e2_1_the_e1_checker_refuses_the_e2_manifest_by_its_format():
    found = fm.manifest_violations(VALID)
    assert "format is not 'moto-freeze-manifest/1'" in found
    with pytest.raises(fm.FreezeManifestFormatError):
        fm.check_manifest(VALID)


# ================================================================ AC (2) EM-7 grammars
BAD_FILE_NAMES = ["dir/E2-BANK-v1.json", "dir\\E2-BANK-v1.json", "..E2-BANK-v1.json", "C:E2-BANK-v1.json",
                  "E2-BANK-v1.json ", "E2-BANK-v01.json", "E2-BANK-v1.JSON", "e2-bank-v1.json", ""]
BAD_SHA = ["A" * 64, "0" * 63, "0" * 65, "g" * 64, " " + "0" * 63, None, 1]

GRAMMAR_CASES = (
    [("manifest_id", v) for v in ["FM-20261205-01", "E2FM-20261205-1", "E2FM-2026125-01", "E2FM-20261332-01",
                                  "e2fm-20261205-01", "E2FM-20261205-01 ", None]]
    + [("created_at", v) for v in ["2026-12-05T10:00:00Z", "2026-12-05T10:00:00+09:00", "2026-12-05 10:00:00+08:00",
                                   "2026-12-05T10:00+08:00", "2026-13-05T10:00:00+08:00", None]]
    + [("e1_manifest.manifest_id", v) for v in ["E2FM-20261201-01", "FM-2026121-01", "FM-20261301-01"]]
    + [("e1_manifest.path", v) for v in ["experiments/freeze/FM-20261120-01.json", "/experiments/freeze/FM-20261201-01.json",
                                         "experiments\\freeze\\FM-20261201-01.json", "experiments/freeze/../freeze/FM-20261201-01.json",
                                         "data/FM-20261201-01.json", "FM-20261201-01.json"]]
    + [("e1_manifest.sha256", v) for v in BAD_SHA]
    + [("research_pace.pace_version", v) for v in ["user-01", "research-1", "research-01 ", None]]
    + [("research_pace.sha256", v) for v in BAD_SHA]
    + [("research_pace.category_scheme", v) for v in ["curv-tercile-71-215", "curv-tercile-215-70", "curv-tercile-070-215",
                                                      "curv tercile 70 215", None]]
    + [("research_pace.margin_coeff", v) for v in ["0.2", None, True, float("nan"), float("inf")]]
    + [("analysis_plans.e2.plan_id", v) for v in ["E1-AP-v1", "E2-AP-v0", "E2-AP-v01", None]]
    + [("analysis_plans.e2.path", v) for v in ["experiments/e1_lite/ANALYSIS_PLAN.md", "experiments/e2/ANALYSIS_PLAN_v2.md",
                                               "experiments/e2/../e2/ANALYSIS_PLAN.md", "C:/x/ANALYSIS_PLAN.md", None]]
    + [("analysis_plans.e2.sha256", v) for v in BAD_SHA]
    + [("bank.file", v) for v in BAD_FILE_NAMES + ["E2-KEY-v1.json"]]
    + [("answer_key.file", v) for v in ["E2-BANK-v1.json", "x/E2-KEY-v1.json"]]
    + [("profile.file", v) for v in ["E2-PROFILE-v1.gpx", "E2-PROFILE-v1.json/.."]]
    + [("vocabulary.file", v) for v in ["E2-VOCAB-v1", "E2-VOCAB-v1.json:x"]]
    + [(f"{s}.sha256", v) for s in ("bank", "answer_key", "profile", "vocabulary") for v in BAD_SHA[:3]]
    + [("counts.n_total", v) for v in [-1, 1.0, True, "12", None]]
    + [("run_order.0", v) for v in ["P1", "Q1", "q01", "Q001", None, "Q02"]]
    + [("settings.model", v) for v in ["claude-opus-5-5", "claude-sonnet-5-5 ", None]]
    + [("settings.effort", "high"), ("settings.max_tokens", 4095), ("settings.max_tokens", 4096.0),
       ("settings.repetitions", 2), ("settings.a2_max_model_calls", 11), ("settings.group_order", ["A3", "A2", "A1"]),
       ("settings.group_order", ["A1", "A2"])]
    + [("route_snapshots.0.route_id", v) for v in ["RS-00000000A1", "RS-00000000b2", "RS-0000000a1"]]
    + [("route_snapshots.0.snapshot_id", "SN-00000000a"), ("route_snapshots.0.request_key", "0" * 63),
       ("route_snapshots.0.sha256", "Z" * 64)]
    + [("route_catalogs.0.route_id", "RS-xyz"), ("route_catalogs.0.catalog_version", "cat-012345678"),
       ("route_catalogs.0.catalog_version", "CAT-0123456789"), ("route_catalogs.0.file", f"catalog-{RB}.json"),
       ("route_catalogs.0.file", f"data/catalog-{RA}.json"), ("route_catalogs.0.file", f"..\\catalog-{RA}.json"),
       ("route_catalogs.0.sha256", "0" * 63)]
    + [("data_bundles.0.bundle_id", v) for v in ["DB-1", "DB-001", "db-01"]]
    + [("data_bundles.0.file", v) for v in ["bundle-DB-02.json", "DB-01.json", "x/bundle-DB-01.json", "bundle-DB-01.json:"]]
    + [("data_bundles.0.sha256", "0" * 65)]
    + [("code.normalization", v) for v in ["none", "lf", None]]
)


@pytest.mark.parametrize("path,value", GRAMMAR_CASES)
def test_ac2_a_value_outside_its_field_grammar_is_refused(path, value):
    found = e2m.manifest_violations(at(path, value))
    assert found, (path, value)
    text = " ".join(found)
    if isinstance(value, str) and len(value) > 3:
        assert value not in text  # messages never echo the value


@pytest.mark.parametrize("files", [
    {"experiments/e1_lite/run_e1.py": H["0"]},                  # outside EF-6
    {"src/moto_copilot/x/../y.py": H["0"]},
    {"src/moto_copilot/Upper.py": H["0"]},
    {"src/moto_copilot/two12digits3.py": H["0"]},
    {"src/moto_copilot/x.txt": H["0"]},
    {"/src/moto_copilot/x.py": H["0"]},
    {"src\\moto_copilot\\x.py": H["0"]},
    {"data/x.py": H["0"]},
    {"experiments/e2/x.py": "0" * 63},
    {},
])
def test_ac2_code_files_keys_follow_the_ef6_scope_and_fg8_names(files):
    assert e2m.manifest_violations(at("code.files", files))


def test_ac2_the_manifest_id_date_must_be_the_created_at_date():
    found = e2m.manifest_violations(m(manifest_id="E2FM-20261206-01"))
    assert any("date of created_at" in v for v in found)
    assert e2m.manifest_violations(m(manifest_id="E2FM-20261205-07")) == []


def test_ac2_counts_must_add_up_and_follow_bk3_for_a_formal_manifest():
    for counts in ({**VALID["counts"], "n_weather_real": 9},
                   {**VALID["counts"], "n_expected_feasible": 9},
                   {**VALID["counts"], "n_round_trip": 13},
                   {**VALID["counts"], "n_total": 11, "n_weather_real": 9, "n_expected_feasible": 9},
                   {**VALID["counts"], "n_weather_sim": 4, "n_weather_real": 8},
                   {**VALID["counts"], "n_expected_infeasible": 0, "n_expected_feasible": 12}):
        assert e2m.manifest_violations(m(counts=counts)), counts


def test_ac2_run_order_has_n_total_unique_question_ids():
    assert e2m.manifest_violations(m(run_order=VALID["run_order"][:-1]))
    assert e2m.manifest_violations(m(run_order=VALID["run_order"][:-1] + ["Q01"]))
    assert e2m.manifest_violations(m(run_order="Q01"))


def test_ac2_duplicated_catalog_or_bundle_ids_are_refused():
    assert e2m.manifest_violations(at("route_catalogs.1", copy.deepcopy(VALID["route_catalogs"][0])))
    assert e2m.manifest_violations(m(data_bundles=VALID["data_bundles"] * 2))


def test_ac2_every_string_field_of_the_valid_manifest_has_a_closed_grammar():
    """No free string field: each string of VALID is one of the grammars the check enforces, so a
    question text, a trip id or a coordinate has no field to go into (EM-7)."""
    def strings(value, path=""):
        if isinstance(value, dict):
            for k, v in value.items():
                yield from strings(v, f"{path}.{k}" if path else k)
        elif isinstance(value, list):
            for i, v in enumerate(value):
                yield from strings(v, f"{path}.{i}")
        elif isinstance(value, str):
            yield path, value
    for path, value in strings(VALID):
        if path.startswith("code.files"):
            continue
        broken = at(path, value + " x")
        assert e2m.manifest_violations(broken), path
    for path in VALID["code"]["files"]:
        assert not e2m.is_code_path(path + " x")


# ================================================================ AC (3) route_snapshots as E1-2
def _e1_base() -> dict:
    return fm.parse_strict_json(E1_MANIFEST.read_bytes())


ROUTE_SNAPSHOT_CASES = {
    "empty": [],
    "one": [VALID["route_snapshots"][0]],
    "two": VALID["route_snapshots"],
    "not_a_list": {"route_id": RA},
    "item_not_object": ["x"],
    "missing_key": [{k: v for k, v in VALID["route_snapshots"][0].items() if k != "sha256"}],
    "extra_key": [{**VALID["route_snapshots"][0], "lat": 0.0}],
    "bad_request_key": [{**VALID["route_snapshots"][0], "request_key": "0" * 63}],
    "upper_sha": [{**VALID["route_snapshots"][0], "sha256": "A" * 64}],
    "bad_snapshot_id": [{**VALID["route_snapshots"][0], "snapshot_id": "SN-00000000A1"}],
    "bad_route_id": [{**VALID["route_snapshots"][0], "route_id": "RS-00000000a"}],
    "digits_differ": [{**VALID["route_snapshots"][0], "route_id": RB}],
    "duplicate_snapshot": [VALID["route_snapshots"][0], {**VALID["route_snapshots"][0], "request_key": H["d"]}],
    "duplicate_request_key": [VALID["route_snapshots"][0], {**VALID["route_snapshots"][1], "request_key": H["8"]}],
    "null_values": [{k: None for k in VALID["route_snapshots"][0]}],
}


@pytest.mark.parametrize("name", list(ROUTE_SNAPSHOT_CASES))
def test_ac3_route_snapshots_accept_and_refuse_exactly_as_e1_2(name):
    section = copy.deepcopy(ROUTE_SNAPSHOT_CASES[name])
    e1 = _e1_base()
    e1["route_snapshots"] = copy.deepcopy(section)
    e1_accepts = fm.manifest_violations(e1) == []
    e2_accepts = e2m.manifest_violations(m(route_snapshots=copy.deepcopy(section))) == []
    assert e2m.route_snapshots_violations(section) == fm._route_snapshots_violations(section)
    assert e1_accepts == e2_accepts
    assert e1_accepts == (name in ("empty", "one", "two"))


# ================================================================ AC (5) EF-6
def _tree(root: Path, files: dict[str, bytes]) -> Path:
    for relative, data in files.items():
        path = root.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return root


TREE = {"src/moto_copilot/__init__.py": b"x = 1\n", "src/moto_copilot/pace/table.py": b"y = 2\nz = 3\n",
        "src/moto_copilot/planner/llm/steps.py": b"s = 4\n", "experiments/e2/manifest.py": b"m = 5\n",
        "experiments/e2/sub/deep.py": b"d = 6\n", "experiments/e2/ANALYSIS_PLAN.md": b"not code\n",
        "experiments/e2/freeze/E2FM-20261205-01.json": b"{}\n", "src/moto_copilot/notes.txt": b"no\n",
        "experiments/e1_lite/run_e1.py": b"outside\n", "src/other/x.py": b"outside\n"}


def test_ac5_the_scope_is_every_py_under_src_moto_copilot_and_experiments_e2(tmp_path):
    root = _tree(tmp_path, TREE)
    assert e2m.code_paths(root) == sorted(["experiments/e2/manifest.py", "experiments/e2/sub/deep.py",
                                           "src/moto_copilot/__init__.py", "src/moto_copilot/pace/table.py",
                                           "src/moto_copilot/planner/llm/steps.py"])


def test_ac5_the_scope_on_the_repository_equals_the_two_recursive_globs():
    expected = sorted({p.relative_to(ROOT).as_posix() for d in ("src/moto_copilot", "experiments/e2")
                       for p in (ROOT / d).rglob("*.py") if p.is_file()})
    assert e2m.code_paths(ROOT) == expected
    assert "experiments/e2/manifest.py" in expected and "src/moto_copilot/contracts/freeze_manifest.py" in expected
    assert all(e2m.is_code_path(p) for p in expected)  # a real freeze would not be refused for a name
    fm6 = set(fm.code_fingerprint_paths(ROOT)) - set(p for p in fm.code_fingerprint_paths(ROOT)
                                                   if p.startswith("experiments/e1_lite/"))
    assert fm6 <= set(expected)  # EF-6 holds FM-6's src files


def test_ac5_lf_and_crlf_give_the_same_hash(tmp_path):
    a = _tree(tmp_path / "a", {"src/moto_copilot/x.py": b"one\ntwo\n", "experiments/e2/y.py": b"z\n"})
    b = _tree(tmp_path / "b", {"src/moto_copilot/x.py": b"one\r\ntwo\r\n", "experiments/e2/y.py": b"z\r\n"})
    assert e2m.code_fingerprint(a) == e2m.code_fingerprint(b)
    e2m.verify_code(e2m.code_fingerprint(a), b)


def test_ac5_a_lone_cr_is_not_normalised(tmp_path):
    a = _tree(tmp_path / "a", {"src/moto_copilot/x.py": b"one\ntwo\n", "experiments/e2/y.py": b"z\n"})
    b = _tree(tmp_path / "b", {"src/moto_copilot/x.py": b"one\rtwo\n", "experiments/e2/y.py": b"z\n"})
    assert e2m.code_fingerprint(a) != e2m.code_fingerprint(b)


@pytest.mark.parametrize("change", ["add", "remove", "modify", "rename"])
def test_ac5_one_more_one_fewer_or_one_changed_file_fails_the_check(tmp_path, change):
    root = _tree(tmp_path, TREE)
    recorded = e2m.code_fingerprint(root)
    if change == "add":
        (root / "experiments" / "e2" / "extra.py").write_bytes(b"e = 7\n")
    elif change == "remove":
        (root / "src" / "moto_copilot" / "pace" / "table.py").unlink()
    elif change == "modify":
        (root / "experiments" / "e2" / "sub" / "deep.py").write_bytes(b"d = 66\n")
    else:
        (root / "experiments" / "e2" / "manifest.py").rename(root / "experiments" / "e2" / "manifest2.py")
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.verify_code(recorded, root)
    assert error.value.reason == "code_mismatch"
    assert str(tmp_path) not in str(error.value)


def test_ac5_a_missing_scope_directory_is_an_error_not_a_smaller_scope(tmp_path):
    root = _tree(tmp_path, {"src/moto_copilot/x.py": b"x\n"})
    with pytest.raises(FileNotFoundError):
        e2m.code_paths(root)
    with pytest.raises(e2m.E2FreezeVerificationError):
        e2m.verify_code({"src/moto_copilot/x.py": H["0"]}, root)


def test_ac5_the_set_is_compared_before_any_file_is_read(tmp_path, monkeypatch):
    root = _tree(tmp_path, TREE)
    recorded = e2m.code_fingerprint(root)
    (root / "experiments" / "e2" / "extra.py").write_bytes(b"e\n")
    reads = []
    monkeypatch.setattr(fm, "rule_t_file_sha256", lambda p: reads.append(p) or H["0"])
    with pytest.raises(e2m.E2FreezeVerificationError):
        e2m.verify_code(recorded, root)
    assert reads == []


# ================================================================ content and binding
def _bank_and_key(n=12):
    with open(ROOT / "tests" / "fixtures" / "e2" / "E2-BANK-v1.json", encoding="utf-8") as f:
        b = json.load(f)
    with open(ROOT / "tests" / "fixtures" / "e2" / "E2-KEY-v1.json", encoding="utf-8") as f:
        k = json.load(f)
    return b, k


def _consistent(b, k) -> dict:
    q = b["questions"]
    routes = sorted({x["route_id"] for x in q})
    bundles = sorted({x["bundle_id"] for x in q})
    return m(counts=bank.counts(b, k), run_order=[x["question_id"] for x in q],
             route_snapshots=[{"route_id": r, "request_key": H[str(i)], "snapshot_id": "SN-" + r[3:], "sha256": H["9"]}
                              for i, r in enumerate(routes)],
             route_catalogs=[{"route_id": r, "catalog_version": "cat-0123456789", "file": f"catalog-{r}.json",
                              "sha256": H["c"]} for r in routes],
             data_bundles=[{"bundle_id": x, "file": f"bundle-{x}.json", "sha256": H["e"]} for x in bundles])


def test_content_a_manifest_that_agrees_with_the_bank_has_no_violation():
    b, k = _bank_and_key()
    assert e2m.content_violations(_consistent(b, k), b, k) == []


def test_content_c7_a_question_route_not_in_route_snapshots_is_refused():
    b, k = _bank_and_key()
    manifest = _consistent(b, k)
    manifest["route_snapshots"] = manifest["route_snapshots"][:1]
    found = e2m.content_violations(manifest, b, k)
    assert "a question's route_id is not in route_snapshots (BK-2)" in found


@pytest.mark.parametrize("change", ["counts", "run_order", "extra_snapshot", "catalogs", "bundles", "bank_file",
                                    "key_file", "duplicate_snapshot"])
def test_content_each_disagreement_with_the_bank_is_reported(change):
    b, k = _bank_and_key()
    manifest = _consistent(b, k)
    if change == "counts":
        manifest["counts"] = {**manifest["counts"], "n_round_trip": manifest["counts"]["n_round_trip"] - 1}
    elif change == "run_order":
        manifest["run_order"] = list(reversed(manifest["run_order"]))
    elif change == "extra_snapshot":
        manifest["route_snapshots"].append({"route_id": RB, "request_key": H["f"], "snapshot_id": "SN-00000000b2",
                                            "sha256": H["9"]})
    elif change == "catalogs":
        manifest["route_catalogs"] = manifest["route_catalogs"][1:]
    elif change == "bundles":
        manifest["data_bundles"] = manifest["data_bundles"][1:]
    elif change == "bank_file":
        manifest["bank"] = {"file": "E2-BANK-v2.json", "sha256": H["4"]}
    elif change == "key_file":
        manifest["answer_key"] = {"file": "E2-KEY-v2.json", "sha256": H["5"]}
    else:
        manifest["route_snapshots"].append(dict(manifest["route_snapshots"][0]))
    assert e2m.content_violations(manifest, b, k)


def _loaded_e1(**changes) -> fm.LoadedManifest:
    e1 = _e1_base()
    e1.update(changes)
    return fm.LoadedManifest(e1, H["1"])


def _bound() -> dict:
    e1 = _e1_base()
    return m(e1_manifest={"manifest_id": e1["manifest_id"], "path": f"experiments/freeze/{e1['manifest_id']}.json",
                          "sha256": H["1"]},
             research_pace={k: e1["research_pace"][k] for k in e2m.RESEARCH_PACE_KEYS})


def test_binding_the_e1_section_and_research_pace_bind_the_e1_manifest():
    assert e2m.e1_binding_violations(_bound(), _loaded_e1()) == []


@pytest.mark.parametrize("key,value", [("pace_version", "research-02"), ("sha256", H["9"]),
                                       ("category_scheme", "curv-tercile-70-210"), ("margin_coeff", 0.25),
                                       ("margin_coeff", True)])
def test_binding_any_research_pace_value_other_than_e1_is_refused(key, value):
    manifest = _bound()
    manifest["research_pace"][key] = value
    found = e2m.e1_binding_violations(manifest, _loaded_e1())
    assert found and key in found[0]


def test_binding_the_e1_id_and_hash_must_be_the_loaded_manifest():
    manifest = _bound()
    assert e2m.e1_binding_violations(manifest, fm.LoadedManifest(_e1_base(), H["2"]))
    manifest["e1_manifest"]["manifest_id"] = "FM-20261121-01"
    assert e2m.e1_binding_violations(manifest, _loaded_e1())


def test_binding_a_real_e2_manifest_needs_a_real_e1_manifest():
    manifest = _bound()
    manifest["data_origin"] = "real"
    assert e2m.e1_binding_violations(manifest, _loaded_e1()) == []
    assert e2m.e1_binding_violations(manifest, _loaded_e1(data_origin="synthetic"))
    manifest["data_origin"] = "synthetic"
    assert e2m.e1_binding_violations(manifest, _loaded_e1(data_origin="real")) == []


@pytest.mark.parametrize("text,expected", [
    (b"- `plan_id: E2-AP-v1`\n", "E2-AP-v1"),
    (b"plan_id: E2-AP-v3\r\nrest", "E2-AP-v3"),
    (b"plan_id: E2-AP-v1\nplan_id: E2-AP-v1\n", None),
    (b"old_plan_id: E2-AP-v1\n", None),
    (b"x-plan_id: E2-AP-v1\n", None),
    (b"plan_id: E2-AP-v1x\n", None),
    (b"plan_id: E1-AP-v1\n", None),
    (b"plan_id:E2-AP-v1\n", None),
    (b"\xff plan_id: E2-AP-v1", None),
    (b"no declaration", None),
])
def test_em4_the_plan_declares_exactly_one_plan_id(text, expected):
    assert e2m.declared_plan_id(text) == expected


def test_em4_the_repository_e2_plan_declares_e2_ap_v1():
    assert e2m.declared_plan_id((E2_DIR / "ANALYSIS_PLAN.md").read_bytes()) == "E2-AP-v1"


def test_file_refs_come_from_the_manifest(tmp_path):
    refs = e2m.file_refs(VALID, tmp_path / "t", tmp_path / "d")
    assert refs["bank_file"] == (tmp_path / "t" / "E2-BANK-v1.json", H["4"])
    assert refs["catalog_files"] == [(tmp_path / "d" / f"catalog-{RA}.json", H["c"]),
                                     (tmp_path / "d" / f"catalog-{RB}.json", H["d"])]
    assert refs["bundle_files"] == [(tmp_path / "d" / "bundle-DB-01.json", H["e"])]


def test_the_settings_are_gr1_and_the_product_constants():
    from moto_copilot.planner.llm import budget, transport
    assert e2m.SETTINGS["model"] == budget.MODEL
    assert e2m.SETTINGS["max_tokens"] == budget.MAX_TOKENS
    assert e2m.SETTINGS["effort"] == transport.EFFORT
    assert e2m.SETTINGS["repetitions"] == 1 and e2m.SETTINGS["a2_max_model_calls"] == 10
    assert e2m.SETTINGS["group_order"] == ["A1", "A2", "A3"]


def test_the_grammars_match_the_bank_format():
    assert e2m._BUNDLE_ID.pattern == bank._BUNDLE_ID.pattern
    assert e2m._CATALOG_VERSION.pattern == bank._CATALOG_VERSION.pattern
    assert e2m.COUNTS_KEYS == bank.COUNTS_KEYS
    assert e2m.ROUTE_SNAPSHOT_KEYS == fm.ROUTE_SNAPSHOT_KEYS


# ================================================================ AC (7) write once
def test_ac7_the_manifest_is_written_once_and_an_existing_file_keeps_its_bytes(tmp_path):
    path = tmp_path / "E2FM-20261205-01.json"
    digest = e2m.write_manifest_once(path, VALID)
    assert digest == fm.rule_t_file_sha256(path)
    before = path.read_bytes()
    assert b"\r" not in before
    with pytest.raises(FileExistsError):
        e2m.write_manifest_once(path, m(data_origin="real"))
    assert path.read_bytes() == before
    loaded = e2m.read_manifest(path)
    assert loaded.manifest == VALID and loaded.sha256 == digest


def test_ac7_nothing_is_written_for_a_bad_manifest_or_a_wrong_name(tmp_path):
    with pytest.raises(e2m.E2ManifestFormatError):
        e2m.write_manifest_once(tmp_path / "E2FM-20261205-01.json", m(real_trip={}))
    with pytest.raises(e2m.E2FreezeVerificationError):
        e2m.write_manifest_once(tmp_path / "other.json", VALID)
    assert list(tmp_path.iterdir()) == []


def test_reading_checks_the_file_name_strict_json_and_the_hash(tmp_path):
    path = tmp_path / "E2FM-20261205-01.json"
    digest = e2m.write_manifest_once(path, VALID)
    renamed = tmp_path / "E2FM-20261205-02.json"
    renamed.write_bytes(path.read_bytes())
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.read_manifest(renamed)
    assert error.value.reason == "manifest_name"
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.verify_manifest_file_sha256(path, H["0"])
    assert error.value.reason == "manifest_hash_mismatch"
    crlf = tmp_path / "crlf" / "E2FM-20261205-01.json"
    crlf.parent.mkdir()
    crlf.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    assert e2m.verify_manifest_file_sha256(crlf, digest).manifest == VALID  # rule T
    dup = tmp_path / "dup" / "E2FM-20261205-01.json"
    dup.parent.mkdir()
    dup.write_bytes(b'{"format": "x", "format": "y"}')
    with pytest.raises(e2m.E2ManifestFormatError):
        e2m.read_manifest(dup)
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.read_manifest(tmp_path / "missing" / "E2FM-20261205-01.json")
    assert error.value.reason == "file_missing"


# ================================================================ AC (10) import closure
PRODUCT_MODULES = ("planner", "validator", "pace", "sources", "routing", "routes", "plan", "ingest", "kb", "app")


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            out.add(node.module)
    return out


def _closure(start: str) -> dict[str, set[str]]:
    seen, todo = {}, [start]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen[name] = _imports(E2_DIR / f"{name}.py")
        todo += [x for x in seen[name] if (E2_DIR / f"{x}.py").is_file()]
    return seen


def test_ac10_the_static_import_closure_of_manifest_is_stdlib_contracts_and_bank():
    closure = _closure("manifest")
    assert set(closure) == {"manifest", "bank"}
    for module, imported in closure.items():
        for name in imported:
            top = name.split(".")[0]
            assert top in sys.stdlib_module_names or name == "moto_copilot.contracts" \
                or name.startswith("moto_copilot.contracts.") or name == "bank", (module, name)


def test_ac10_no_module_of_dd_e2_5_or_anthropic_anywhere_in_the_closure():
    for imported in _closure("manifest").values():
        for name in imported:
            parts = name.split(".")
            assert parts[0] != "anthropic" and parts[0] != "oracle"
            assert not (parts[0] == "moto_copilot" and len(parts) > 1 and parts[1] in PRODUCT_MODULES)


def test_ac10_no_dynamic_import_or_network_or_environment_in_manifest():
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    forbidden = {"__import__", "import_module", "importlib", "exec", "eval", "socket", "urllib", "http", "subprocess",
                 "environ", "getenv", "sys"}
    assert (names | attributes) & forbidden == set()
    assert "compile" not in names  # the builtin; re.compile is an attribute


def test_ac10_a_fresh_isolated_import_loads_no_product_module_or_anthropic():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_manifest', {str(MODULE_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); sys.modules['e2_manifest'] = m; spec.loader.exec_module(m)\n"
        "local = sorted(n for n, mod in sys.modules.items() if getattr(mod, '__file__', None)\n"
        f"               and str(mod.__file__).startswith({str(E2_DIR)!r}))\n"
        "print('LOCAL', ' '.join(local))\n"
        "print('PKG', ' '.join(sorted(n for n in sys.modules if n.startswith('moto_copilot') or n == 'anthropic'"
        " or n.startswith('anthropic.'))))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env,
                            cwd=str(ROOT), check=True)
    lines = dict(line.split(" ", 1) if " " in line else (line, "") for line in result.stdout.splitlines())
    assert set(lines["LOCAL"].split()) == {"bank", "e2_manifest"}
    loaded = set(lines["PKG"].split())
    assert "moto_copilot.contracts" in loaded
    assert all(n == "moto_copilot" or n == "moto_copilot.contracts" or n.startswith("moto_copilot.contracts.")
               for n in loaded)


# ================================================================ H-2, H-3
def test_h2_messages_never_echo_a_value():
    secret = "合成路 123 號 0.123456 T123"
    broken = m(manifest_id=secret, created_at=secret, notes=secret, bank={"file": secret, "sha256": secret})
    text = " ".join(e2m.manifest_violations(broken))
    assert secret not in text and "123" not in text


def test_h3_the_module_text_follows_the_wording_rules():
    text = MODULE_PATH.read_text(encoding="utf-8")
    for word in ("P90", "percentile", "百分位", "官方警特報", "Google Maps"):
        assert word not in text
    assert "Synthetic manifests are\nnever E2 results" in text


# ================================================================ AC (11) the Pilot manifest format (CL-E2-12)
PILOT_FILE = {"file": "E2-PILOT-v1.json", "sha256": H["4"]}
PILOT = m(purpose="pilot", bank=dict(PILOT_FILE), answer_key=dict(PILOT_FILE),
          counts={"n_total": 3, "n_weather_real": 3, "n_weather_sim": 0, "n_expected_feasible": 2,
                  "n_expected_infeasible": 1, "n_round_trip": 1},
          run_order=["P1", "P2", "P3"])


def p(**changes) -> dict:
    out = copy.deepcopy(PILOT)
    out.update(changes)
    return out


def test_ac11_a_pilot_manifest_has_the_same_format_and_no_violation():
    assert e2m.manifest_violations(PILOT) == []
    assert set(PILOT) == set(VALID)


def test_ac11_bank_and_answer_key_of_a_pilot_are_one_file_and_hash():
    found = e2m.manifest_violations(p(answer_key={"file": "E2-PILOT-v2.json", "sha256": H["4"]}))
    assert "bank and answer_key of a Pilot manifest are not the same file and SHA-256 (CL-E2-12)" in found
    assert e2m.manifest_violations(p(answer_key={"file": "E2-PILOT-v1.json", "sha256": H["5"]}))


@pytest.mark.parametrize("bank_file,key_file", [("E2-BANK-v1.json", "E2-BANK-v1.json"),
                                                ("E2-PILOT-v1.json", "E2-KEY-v1.json")])
def test_ac11_a_pilot_names_pilot_files_and_a_formal_manifest_never_does(bank_file, key_file):
    assert e2m.manifest_violations(p(bank={"file": bank_file, "sha256": H["4"]},
                                     answer_key={"file": key_file, "sha256": H["4"]}))
    assert e2m.manifest_violations(m(bank=dict(PILOT_FILE)))
    assert e2m.manifest_violations(m(answer_key=dict(PILOT_FILE)))


@pytest.mark.parametrize("n", [2, 4])
def test_ac11_a_pilot_has_exactly_three_questions(n):
    counts = {"n_total": n, "n_weather_real": n, "n_weather_sim": 0, "n_expected_feasible": n - 1,
              "n_expected_infeasible": 1, "n_round_trip": 1}
    found = e2m.manifest_violations(p(counts=counts, run_order=[f"P{i}" for i in range(1, n + 1)]))
    assert "counts: n_total of a Pilot manifest is not 3 (CL-E2-12)" in found


def test_ac11_bk3_limits_do_not_apply_to_a_pilot_but_the_identities_do():
    assert e2m.manifest_violations(p(counts={"n_total": 3, "n_weather_real": 0, "n_weather_sim": 3,
                                             "n_expected_feasible": 3, "n_expected_infeasible": 0,
                                             "n_round_trip": 0})) == []
    assert e2m.manifest_violations(p(counts={**PILOT["counts"], "n_weather_real": 2}))


@pytest.mark.parametrize("order", [["Q01", "Q02", "Q03"], ["P1", "P2", "P2"], ["P1", "P2"], ["P10", "P2", "P3"]])
def test_ac11_the_run_order_of_a_pilot_is_three_distinct_p_ids(order):
    assert e2m.manifest_violations(p(run_order=order))


def test_ac11_a_formal_manifest_refuses_p_ids():
    assert e2m.manifest_violations(m(run_order=["P1"] + VALID["run_order"][1:]))


def test_ac11_counts_of_is_the_definition_of_bank_counts():
    b, k = _bank_and_key()
    assert e2m.counts_of(b["questions"], k["answers"]) == bank.counts(b, k)


def _pilot_fixture():
    with open(ROOT / "tests" / "fixtures" / "e2" / "E2-PILOT-v1.json", encoding="utf-8") as f:
        return json.load(f)


def _pilot_consistent(pilot) -> dict:
    q = pilot["questions"]
    routes = sorted({x["route_id"] for x in q})
    bundles = sorted({x["bundle_id"] for x in q})
    return p(counts=e2m.counts_of(q, pilot["answers"]), run_order=[x["question_id"] for x in q],
             route_snapshots=[{"route_id": r, "request_key": H[str(i)], "snapshot_id": "SN-" + r[3:], "sha256": H["9"]}
                              for i, r in enumerate(routes)],
             route_catalogs=[{"route_id": r, "catalog_version": "cat-0123456789", "file": f"catalog-{r}.json",
                              "sha256": H["c"]} for r in routes],
             data_bundles=[{"bundle_id": x, "file": f"bundle-{x}.json", "sha256": H["e"]} for x in bundles])


def test_ac11_content_of_a_pilot_manifest_is_checked_against_the_pilot_file():
    pilot = _pilot_fixture()
    manifest = _pilot_consistent(pilot)
    assert e2m.manifest_violations(manifest) == []
    assert e2m.content_violations(manifest, pilot, pilot) == []
    assert e2m.content_violations({**manifest, "run_order": ["P3", "P2", "P1"]}, pilot, pilot)
    assert e2m.content_violations({**manifest, "counts": {**manifest["counts"], "n_round_trip": 0}}, pilot, pilot)
    other = copy.deepcopy(pilot)
    other["pilot_id"] = "E2-PILOT-v2"
    assert e2m.content_violations(manifest, pilot, other)                    # not the one Pilot file
    assert e2m.content_violations(manifest, other, other)                    # the file's id is not bank.file


def test_ac11_file_refs_of_a_pilot_are_the_ones_load_frozen_pilot_takes(tmp_path):
    refs = e2m.file_refs(PILOT, tmp_path / "t", tmp_path / "d")
    assert set(refs) == {"pilot_file", "profile_file", "bundle_files", "catalog_files"}
    assert refs["pilot_file"] == (tmp_path / "t" / "E2-PILOT-v1.json", H["4"])
