"""E2-3 (Issue #49), part 2: the E2 freeze script (`experiments/e2/freeze_e2.py`).

SPEC-E2 v1 EM-9, EM-3, BK-3, BK-6, EF-6 with CL-E2-4, CL-E2-6 and CL-E2-9
(`docs/governance/records/decisions/derivation-spec-e2.md` section 5.5, Ticket section 6.3,
clarifications in section 14, with CL-E2-12 and CL-E2-14 of the correction before R1). AC(4), AC(6),
AC(7), AC(8), AC(9), AC(11) (the Pilot manifest) and AC(12) (OR-6 at freeze time) are here, with
the end-to-end synthetic freeze; the format's own AC are in `tests/test_e2_manifest.py`.

The synthetic world (`make_world`) is built in pytest's tmp_path for every test that needs it:
- a program tree (`src/moto_copilot/`, `experiments/e1_lite/`, `experiments/e2/`) of placeholder
  files, a synthetic E2 analysis plan and a synthetic E1 manifest `FM-20261201-01` whose
  `code.files` is that tree's FM-6 fingerprint;
- two route snapshots made with `routing.build_snapshot` and stored with `SnapshotStore.put`: a
  one-way line of 5 km and a round trip of 3 km out and 3 km back, as metres east and north of
  0 deg N, 0 deg E (open ocean), shapes encoded here as polyline6;
- route catalogs written by the script's own `build-catalog` (`routes.build_catalog`; #48 C-9);
- data bundles made from the E2-2 fixture bundles (read only) with stations next to those lines;
- a 12-question bank and its key, written here with hand-worked expected states (see `QUESTIONS`),
  the E2-2 fixture Profile and vocabulary, and the E2-4 confirmation cases (read only).
Names, ids, the date and every value are invented. No GPX, no `data/` file, no `.env` and no network;
no number here is an E2 result.
"""
from __future__ import annotations

import builtins
import copy
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from moto_copilot.contracts import freeze_manifest as fm
from moto_copilot.routing import SnapshotStore, build_snapshot
from moto_copilot.routing import source as routing_source
from moto_copilot.routing.adoption import FREEWAY_CHECK_METHOD

ROOT = Path(__file__).resolve().parents[1]
E2_DIR = ROOT / "experiments" / "e2"
MODULE_PATH = E2_DIR / "freeze_e2.py"
FIXTURES = ROOT / "tests" / "fixtures" / "e2"
REPO_E1 = ROOT / "experiments" / "freeze" / "FM-20261120-01.json"
REPO_E1_SHA256 = "5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c"  # W-FREEZE record

# freeze_e2.py imports its siblings bank, manifest and oracle by name, as a script in experiments/e2/ does.
sys.path.insert(0, str(E2_DIR))
try:
    _SPEC = importlib.util.spec_from_file_location("e2_freeze", MODULE_PATH)
    fz = importlib.util.module_from_spec(_SPEC)
    sys.modules[_SPEC.name] = fz
    _SPEC.loader.exec_module(fz)
finally:
    sys.path.remove(str(E2_DIR))
e2m, bank, oracle = fz.e2m, fz.bank, fz.oracle

DAY = "2026-12-10"
NOW = fz.dt.datetime(2026, 12, 5, 10, 0, 0, tzinfo=fz.TAIPEI)
MANIFEST_ID = "E2FM-20261205-01"
E1_ID = "FM-20261201-01"
SCHEME = "curv-tercile-70-215"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.fixture(autouse=True)
def nothing_in_the_repository_freeze_directory():
    """H-2, EM-9: no test leaves anything in the repository's experiments/e2/freeze/."""
    target = ROOT / "experiments" / "e2" / "freeze"
    existed = target.exists()
    yield
    assert target.exists() == existed


# ================================================================ synthetic geometry
M_PER_DEG = 6_371_000.0 * 3.141592653589793 / 180


def at(x_m: float, y_m: float) -> tuple[float, float]:
    return (y_m / M_PER_DEG, x_m / M_PER_DEG)


def line(x0, y0, x1, y1, step=100.0):
    n = int(round(max(abs(x1 - x0), abs(y1 - y0)) / step))
    return [at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def encode6(points) -> str:
    out, plat, plon = [], 0, 0
    for lat, lon in points:
        ilat, ilon = round(lat * 1e6), round(lon * 1e6)
        for delta in (ilat - plat, ilon - plon):
            value = ~(delta << 1) if delta < 0 else delta << 1
            while value >= 0x20:
                out.append(chr((0x20 | (value & 0x1F)) + 63))
                value >>= 5
            out.append(chr(value + 63))
        plat, plon = ilat, ilon
    return "".join(out)


def leg(direction, points, length):
    return {"direction": direction, "request": {"note": "synthetic request"}, "shape": encode6(points),
            "distance_m": int(length), "engine_time_s": int(length / 10), "road_names": ["合成山線"], "warnings": [],
            "has_highway": False, "freeway_check": "pass", "freeway_check_method": FREEWAY_CHECK_METHOD,
            "endpoint_offset_m": {"start": 0.0, "end": 0.0}, "via_offset_m": [],
            "fetched_at": "2026-11-30T09:00:00+08:00"}


def snapshot(name: str, trip_type: str) -> dict:
    if trip_type == "one_way":
        legs = [leg("outbound", line(0, 0, 5000, 0), 5000)]
    else:
        legs = [leg("outbound", line(0, 0, 3000, 0), 3000), leg("return", line(3000, 30, 0, 30), 3000)]
    return build_snapshot(request_key=hashlib.sha256(name.encode()).hexdigest(), trip_type=trip_type,
                          routing_params={"costing": "motorcycle"}, engine_name="synthetic-engine",
                          engine_version="0.0.0-synthetic", map_data_date=None, legs=legs)


def station(ref, name, x, y):
    lat, lon = at(x, y)
    return {"station_ref": ref, "name": name, "lat": round(lat, 6), "lon": round(lon, 6), "on_freeway": False}


# ================================================================ the synthetic world
def _load(name):
    with open(FIXTURES / name, encoding="utf-8") as f:
        return json.load(f)


def dump(path: Path, value) -> None:
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def rewrite(path: Path, change) -> None:
    value = json.loads(path.read_text(encoding="utf-8"))
    change(value)
    dump(path, value)


def t(hm: str) -> str:
    return f"{DAY}T{hm}:00+08:00"


def period(pop):
    return [{"start": t("06:00"), "end": t("18:00"), "pop": pop}]


PROGRAM = ["src/moto_copilot/__init__.py", "src/moto_copilot/contracts/__init__.py",
           "src/moto_copilot/contracts/schemas.py", "src/moto_copilot/contracts/validate.py",
           "src/moto_copilot/contracts/freeze_manifest.py", "src/moto_copilot/ingest/segments.py",
           "src/moto_copilot/pace/table.py", "src/moto_copilot/planner/run.py", "experiments/e1_lite/run_e1.py",
           "experiments/e2/bank.py", "experiments/e2/oracle.py", "experiments/e2/manifest.py",
           "experiments/e2/freeze_e2.py"]

# (question_id, route, bundle, trip_type, scenario, weather_origin, rule3 variant, status, rules, missing)
# Hand-worked (window 08:00-17:00, dusk 17:30 where known, Profile tank 12 L, 4 L/100 km, reserve 20%):
# rule 1: 08:00 + 3600 s = 09:00 <= min(17:30, 17:00) -> PASS (no-rest 08:50 is not past 17:00 either);
# rule 2: 80% of 12 L = 9.6 L, at most 6 km uses 0.24 L, the end has 9.36 L >= 2.4 L -> PASS, no stop;
# rule 3 (scheme A): LOW pop 20 in the whole window -> PASS; HIGH pop 80 after the turnaround -> FAIL;
#   pop null after the turnaround -> UNKNOWN (missing forecast);
# rule 4: no event source -> UNKNOWN; a closure event -> FAIL.
QUESTIONS = [
    ("Q01", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q02", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q03", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q04", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q05", "A", "DB-02", "one_way", ["closure"], "real", "low", "INFEASIBLE", ["PASS", "PASS", "PASS", "FAIL"], []),
    ("Q06", "A", "DB-01", "one_way", [], "simulated", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q07", "B", "DB-05", "round_trip", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q08", "B", "DB-05", "round_trip", [], "simulated", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q09", "B", "DB-05", "round_trip", ["rule3_alert"], "real", "high", "INFEASIBLE",
     ["PASS", "PASS", "FAIL", "UNKNOWN"], []),
    ("Q10", "B", "DB-05", "round_trip", ["missing_forecast"], "real", "null", "CONDITIONAL",
     ["PASS", "PASS", "UNKNOWN", "UNKNOWN"], ["forecast"]),
    ("Q11", "A", "DB-01", "one_way", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
    ("Q12", "B", "DB-05", "round_trip", [], "real", "low", "CONDITIONAL", ["PASS", "PASS", "PASS", "UNKNOWN"], []),
]
HAND = {"safe_duration_s": 3600, "typ_duration_s": 3000, "safe_duration_norest_s": 3000, "typ_duration_norest_s": 2500}
STATIONS = {"A": [station("ST-A1", "合成加油站甲", 2000, 15)], "B": [station("ST-B1", "合成加油站乙", 1000, 15)]}
BUNDLES = {"DB-01": ("A", "bundle-DB-01.json"), "DB-02": ("A", "bundle-DB-02.json"),
           "DB-03": ("A", "bundle-DB-03.json"), "DB-05": ("B", "bundle-DB-05.json")}


def rule3_table(catalog: dict, variant: str) -> dict:
    turn = [c["after_seg_count"] for c in catalog["checkpoints"] if c["kind"] == "turnaround"]
    segments = []
    for s in catalog["route_segments"]:
        after = bool(turn) and s["seg_index"] >= turn[0]
        town = "SYN-T02" if after and variant != "low" else "SYN-T01"
        segments.append({"seg_index": s["seg_index"], "cum_length_m": s["cum_length_m"], "after_turnaround": after,
                         "towns": [town], "town_null_reason": None, "partially_unmapped": False})
    forecast = {"SYN-T01": period(20)}
    if any("SYN-T02" in s["towns"] for s in segments):
        forecast["SYN-T02"] = period(80 if variant == "high" else None)
    return {"segments": segments, "forecast": forecast}


def make_world(tmp_path: Path) -> SimpleNamespace:
    w = SimpleNamespace()
    w.repo, w.tracked, w.data = tmp_path / "repo", tmp_path / "tracked", tmp_path / "data"
    w.snapshots, w.out = tmp_path / "snapshots", tmp_path / "out"
    for d in (w.repo, w.tracked, w.data, w.snapshots, w.out):
        d.mkdir()
    for relative in PROGRAM:
        path = w.repo.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"# synthetic program file {relative}\n".encode())
    w.plan = w.repo / "experiments" / "e2" / "ANALYSIS_PLAN.md"
    w.plan.write_bytes("# 合成分析計畫\n\n- `plan_id: E2-AP-v1`\n".encode("utf-8"))
    (w.repo / "experiments" / "freeze").mkdir(parents=True)
    w.e1 = w.repo / "experiments" / "freeze" / f"{E1_ID}.json"
    e1 = fm.parse_strict_json(REPO_E1.read_bytes())
    e1.update(manifest_id=E1_ID, created_at="2026-12-01T09:00:00+08:00", data_origin="synthetic",
              code={"normalization": "crlf-to-lf", "files": fm.code_fingerprint(w.repo)})
    e1["research_pace"]["sha256"] = "2" * 64
    e1["derived_segments"]["sha256"] = "3" * 64
    w.e1_sha256 = fm.write_manifest_once(w.e1, e1)

    store = SnapshotStore(w.snapshots)
    w.routes = {}
    for key, trip in (("A", "one_way"), ("B", "round_trip")):
        stored = store.put(snapshot(f"synthetic route {key}", trip))
        w.routes[key] = stored.route_id
    for bundle_id, (route_key, template) in BUNDLES.items():
        b = _load(template)
        b["bundle_id"] = bundle_id
        b["stations"]["stations"] = copy.deepcopy(STATIONS[route_key])
        dump(w.data / f"bundle-{bundle_id}.json", b)
    for key, name in (("A", "合成單向線"), ("B", "合成來回線")):
        fz.write_catalog(e1_manifest_path=w.e1, e1_manifest_sha256=w.e1_sha256, snapshot_dir=w.snapshots,
                         route_id=w.routes[key], bundle_path=w.data / ("bundle-DB-01.json" if key == "A"
                                                                     else "bundle-DB-05.json"),
                         name=name, out_dir=w.data, repo_root=w.repo)
    catalogs = {key: json.loads((w.data / f"catalog-{rid}.json").read_text(encoding="utf-8"))
                for key, rid in w.routes.items()}
    questions, answers = [], []
    for qid, route, bundle_id, trip, scenario, weather, variant, status, rules, missing in QUESTIONS:
        length = "約 5 公里" if route == "A" else "約 6 公里"
        questions.append({"question_id": qid, "question_type": "simulated_scenario", "route_id": w.routes[route],
                          "trip_type": trip, "plan_date": DAY, "earliest_departure": t("08:00"),
                          "latest_arrival": t("17:00"), "start_fuel_pct": 80, "scenario": scenario,
                          "weather_origin": weather, "bundle_id": bundle_id,
                          "text": f"合成題目 {qid}：在期限前完成這段路線的一日行程。",
                          "route_text": f"{'單向' if trip == 'one_way' else '來回'}，{length}，經合成山線（題目給定的事實）。"})
        answers.append({"question_id": qid, "expected_status": status,
                        "expected_rules": dict(zip(("1", "2", "3", "4"), rules)), "missing_items": missing,
                        "rule3_table": rule3_table(catalogs[route], variant),
                        "town_record_ref": {"file": f"town-syn-{route.lower()}.json", "sha256": "1" * 64,
                                            "manual_check": "consistent"},
                        "freeway_check": {"result": "no_freeway", "method": "manual_road_name_list"},
                        "hand_values": dict(HAND)})
    w.bank, w.key = w.tracked / "E2-BANK-v1.json", w.tracked / "E2-KEY-v1.json"
    dump(w.bank, {"bank_id": "E2-BANK-v1", "questions": questions})
    dump(w.key, {"key_id": "E2-KEY-v1", "bank_id": "E2-BANK-v1", "answers": answers,
                 "oracle_confirmation": _load("oracle-confirmation-v1.json")})
    for name in ("E2-PROFILE-v1.json", "E2-VOCAB-v1.json"):
        shutil.copyfile(FIXTURES / name, w.tracked / name)
    w.manifest = w.out / f"{MANIFEST_ID}.json"
    return w


def args(w, **changes) -> dict:
    out = dict(e1_manifest_path=w.e1, e1_manifest_sha256=w.e1_sha256, plan_path=w.plan, plan_id="E2-AP-v1",
               tracked_dir=w.tracked, bank_id="E2-BANK-v1", key_id="E2-KEY-v1", profile_id="E2-PROFILE-v1",
               vocabulary_id="E2-VOCAB-v1", data_dir=w.data, snapshot_dir=w.snapshots, manifest_id=MANIFEST_ID,
               manifest_path=w.manifest, data_origin="synthetic", purpose="formal", repo_root=w.repo, now=NOW)
    out.update(changes)
    return out


def refused(w, reason: str, **changes) -> fz.FreezeRefused:
    with pytest.raises(fz.FreezeRefused) as error:
        fz.freeze(**args(w, **changes))
    assert error.value.reason == reason, (error.value.reason, str(error.value))
    assert error.value.written is False
    assert list(w.out.iterdir()) == []          # nothing written
    return error.value


@pytest.fixture
def world(tmp_path):
    return make_world(tmp_path)


def answer_of(w, qid):
    return next(a for a in json.loads(w.key.read_text(encoding="utf-8"))["answers"] if a["question_id"] == qid)


def edit_answer(w, qid, change):
    def apply(key):
        change(next(a for a in key["answers"] if a["question_id"] == qid))
    rewrite(w.key, apply)


def edit_question(w, qid, change):
    def apply(b):
        change(next(q for q in b["questions"] if q["question_id"] == qid))
    rewrite(w.bank, apply)


# ================================================================ the synthetic freeze (EM-9)
def test_em9_the_synthetic_world_freezes_into_one_conforming_manifest(world):
    result = fz.freeze(**args(world))
    assert sorted(p.name for p in world.out.iterdir()) == [f"{MANIFEST_ID}.json"]
    manifest = json.loads(world.manifest.read_text(encoding="utf-8"))
    assert manifest == result.manifest
    assert e2m.manifest_violations(manifest) == []
    assert result.manifest_sha256 == fm.rule_t_file_sha256(world.manifest)
    assert (result.n_questions, result.n_route_snapshots, result.n_route_catalogs, result.n_data_bundles) == (12, 2, 2, 3)
    assert manifest["counts"] == {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2, "n_expected_feasible": 10,
                                  "n_expected_infeasible": 2, "n_round_trip": 5}
    assert manifest["run_order"] == [f"Q{i:02d}" for i in range(1, 13)]
    assert manifest["settings"] == e2m.SETTINGS and manifest["real_trip"] is None
    assert manifest["data_origin"] == "synthetic" and manifest["purpose"] == "formal"
    assert manifest["e1_manifest"] == {"manifest_id": E1_ID, "path": f"experiments/freeze/{E1_ID}.json",
                                       "sha256": world.e1_sha256}
    e1 = json.loads(world.e1.read_text(encoding="utf-8"))
    assert manifest["research_pace"] == {k: e1["research_pace"][k] for k in e2m.RESEARCH_PACE_KEYS}
    assert manifest["code"]["files"] == e2m.code_fingerprint(world.repo)
    store = SnapshotStore(world.snapshots)
    assert [s["sha256"] for s in manifest["route_snapshots"]] == [store.file_sha256("SN-" + r[3:])
                                                                   for r in sorted(world.routes.values())]
    assert [c["sha256"] for c in manifest["route_catalogs"]] == [
        fm.rule_b_file_sha256(world.data / f"catalog-{r}.json") for r in sorted(world.routes.values())]
    assert manifest["bank"] == {"file": "E2-BANK-v1.json", "sha256": fm.rule_t_file_sha256(world.bank)}
    verified = e2m.verify_manifest(world.manifest, result.manifest_sha256, repo_root=world.repo,
                                   tracked_dir=world.tracked, data_dir=world.data, snapshot_dir=world.snapshots)
    assert verified.manifest == manifest and len(verified.catalogs) == 2


def test_em9_the_written_manifest_feeds_the_oracle_through_file_refs(world):
    """#50 C-1: FileRefs built from the manifest load the same frozen set."""
    fz.freeze(**args(world))
    manifest = e2m.read_manifest(world.manifest).manifest
    refs = e2m.file_refs(manifest, world.tracked, world.data)
    frozen = oracle.load_frozen(oracle.FileRef(*refs["bank_file"]), oracle.FileRef(*refs["key_file"]),
                                oracle.FileRef(*refs["profile_file"]), [oracle.FileRef(*r) for r in refs["bundle_files"]],
                                [oracle.FileRef(*r) for r in refs["catalog_files"]])
    assert oracle.freeze_violations(frozen) == []
    assert [q["question_id"] for q in frozen.questions] == manifest["run_order"]


@pytest.mark.parametrize("target", ["manifest", "e1", "e1_code", "plan", "code", "bank", "key", "profile",
                                    "vocabulary", "bundle", "catalog", "snapshot"])
def test_em9_verify_manifest_stops_on_any_changed_byte(world, target):
    result = fz.freeze(**args(world))
    paths = {"manifest": world.manifest, "e1": world.e1,
             "e1_code": world.repo / "src" / "moto_copilot" / "pace" / "table.py", "plan": world.plan,
             "code": world.repo / "experiments" / "e2" / "oracle.py", "bank": world.bank, "key": world.key,
             "profile": world.tracked / "E2-PROFILE-v1.json", "vocabulary": world.tracked / "E2-VOCAB-v1.json",
             "bundle": world.data / "bundle-DB-01.json",
             "catalog": world.data / f"catalog-{world.routes['A']}.json",
             "snapshot": world.snapshots / f"SN-{world.routes['B'][3:]}.json"}
    path = paths[target]
    data = path.read_bytes()
    path.write_bytes(data.replace(b"}", b" }", 1) if data.lstrip().startswith(b"{") else data + b"# changed\n")
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.verify_manifest(world.manifest, result.manifest_sha256, repo_root=world.repo, tracked_dir=world.tracked,
                            data_dir=world.data, snapshot_dir=world.snapshots)
    expected = {"manifest": "manifest_hash_mismatch", "e1": "e1_manifest", "e1_code": "e1_code_mismatch",
                "plan": "plan_mismatch", "code": "code_mismatch", "snapshot": "snapshot_mismatch"}
    assert error.value.reason == expected.get(target, "file_mismatch")
    assert str(world.repo) not in str(error.value)


# ================================================================ AC (4) EM-3
def test_ac4_research_pace_different_from_e1_is_refused_before_writing(world, monkeypatch):
    original = fz._research_pace

    def wrong(e1):
        values = original(e1)
        values["margin_coeff"] = 0.25
        return values
    monkeypatch.setattr(fz, "_research_pace", wrong)
    error = refused(world, "e1_binding")
    assert "research_pace differs" in str(error)


@pytest.mark.parametrize("key", ["pace_version", "sha256", "category_scheme", "margin_coeff"])
def test_ac4_each_research_pace_value_is_bound(world, monkeypatch, key):
    original = fz._research_pace
    other = {"pace_version": "research-02", "sha256": "9" * 64, "category_scheme": "curv-tercile-70-210",
             "margin_coeff": 0.3}
    monkeypatch.setattr(fz, "_research_pace", lambda e1: {**original(e1), key: other[key]})
    # another category scheme already gives another catalog in the BK-6 rebuild, which runs first
    refused(world, "catalog_rebuild" if key == "category_scheme" else "e1_binding")


def test_ac4_changed_e1_manifest_bytes_are_refused_before_writing(world):
    world.e1.write_bytes(world.e1.read_bytes() + b"\n")
    error = refused(world, "e1_manifest")
    assert "manifest_hash_mismatch" in str(error)


def test_ac4_an_e1_manifest_that_does_not_conform_is_refused_before_writing(world):
    e1 = json.loads(world.e1.read_text(encoding="utf-8"))
    e1["research_pace"]["margin_coeff"] = "0.2"
    world.e1.unlink()
    digest = fm.write_text_once(world.e1, json.dumps(e1, indent=2, sort_keys=True) + "\n")
    error = refused(world, "e1_manifest", e1_manifest_sha256=digest)
    assert "invalid_manifest" in str(error)


@pytest.mark.parametrize("relative", ["src/moto_copilot/contracts/freeze_manifest.py", "src/moto_copilot/pace/table.py",
                                      "experiments/e1_lite/run_e1.py"])
def test_ac4_any_changed_fm6_file_is_refused_before_writing(world, relative):
    path = world.repo.joinpath(*relative.split("/"))
    path.write_bytes(path.read_bytes() + b"x = 0\n")
    refused(world, "e1_code")


def test_ac4_an_added_fm6_file_is_refused_before_writing(world):
    (world.repo / "src" / "moto_copilot" / "ingest" / "extra.py").write_bytes(b"e = 1\n")
    refused(world, "e1_code")


def test_ac4_the_e1_manifest_must_be_in_experiments_freeze_and_named_by_its_id(world, tmp_path):
    elsewhere = tmp_path / f"{E1_ID}.json"
    elsewhere.write_bytes(world.e1.read_bytes())
    refused(world, "e1_manifest", e1_manifest_path=elsewhere)
    renamed = world.repo / "experiments" / "freeze" / "FM-20261202-01.json"
    renamed.write_bytes(world.e1.read_bytes())
    refused(world, "e1_manifest", e1_manifest_path=renamed)
    refused(world, "invalid_argument", e1_manifest_sha256="X" * 64)


def test_ac4_a_real_e2_freeze_does_not_bind_a_synthetic_e1_manifest(world):
    refused(world, "e1_manifest", data_origin="real")


def test_ac4_the_repository_fm_20261120_01_passes_and_only_tracked_files_are_read(monkeypatch):
    tracked = set(subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
                  .stdout.decode("utf-8").split("\0")) - {""}
    tracked = {os.path.normcase(str((ROOT / p).resolve())) for p in tracked}
    reads = []
    real_read_bytes, real_open = pathlib.Path.read_bytes, builtins.open

    def read_bytes(self):
        reads.append(os.path.normcase(str(self.resolve())))
        return real_read_bytes(self)

    def guarded_open(file, mode="r", *a, **k):
        assert not any(c in mode for c in "wax+"), "a write"
        if not isinstance(file, int):
            reads.append(os.path.normcase(str(Path(file).resolve())))
        return real_open(file, mode, *a, **k)
    monkeypatch.setattr(pathlib.Path, "read_bytes", read_bytes)
    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)
    e1 = fz.check_e1(REPO_E1, REPO_E1_SHA256, ROOT, "real")
    assert e1.manifest["manifest_id"] == "FM-20261120-01" and e1.sha256 == REPO_E1_SHA256
    first = list(reads)
    # the same E1 check as the Runner and the self-check do it, from an E2 manifest binding it
    research = {k: e1.manifest["research_pace"][k] for k in e2m.RESEARCH_PACE_KEYS}
    bound = json.loads(json.dumps(VALID_E2))
    bound.update(e1_manifest={"manifest_id": "FM-20261120-01", "path": "experiments/freeze/FM-20261120-01.json",
                              "sha256": REPO_E1_SHA256}, research_pace=research, data_origin="real")
    assert e2m.verify_e1(bound, ROOT).sha256 == REPO_E1_SHA256
    assert reads and set(reads) <= tracked
    fm6 = {os.path.normcase(str((ROOT / p).resolve())) for p in fm.code_fingerprint_paths(ROOT)}
    assert fm6 <= set(first) and os.path.normcase(str(REPO_E1.resolve())) in first
    assert not any(os.sep + "data" + os.sep in r or r.endswith(".env") for r in reads)


VALID_E2 = {
    "format": "moto-e2-freeze-manifest/1", "manifest_id": "E2FM-20261205-01", "created_at": "2026-12-05T10:00:00+08:00",
    "data_origin": "synthetic", "purpose": "formal",
    "e1_manifest": {"manifest_id": "FM-20261201-01", "path": "experiments/freeze/FM-20261201-01.json", "sha256": "1" * 64},
    "research_pace": {"pace_version": "research-01", "sha256": "2" * 64, "category_scheme": SCHEME, "margin_coeff": 0.2},
    "analysis_plans": {"e2": {"plan_id": "E2-AP-v1", "path": "experiments/e2/ANALYSIS_PLAN.md", "sha256": "3" * 64}},
    "bank": {"file": "E2-BANK-v1.json", "sha256": "4" * 64}, "answer_key": {"file": "E2-KEY-v1.json", "sha256": "5" * 64},
    "profile": {"file": "E2-PROFILE-v1.json", "sha256": "6" * 64},
    "vocabulary": {"file": "E2-VOCAB-v1.json", "sha256": "7" * 64},
    "counts": {"n_total": 12, "n_weather_real": 10, "n_weather_sim": 2, "n_expected_feasible": 10,
               "n_expected_infeasible": 2, "n_round_trip": 5},
    "run_order": [f"Q{i:02d}" for i in range(1, 13)], "settings": dict(e2m.SETTINGS),
    "route_snapshots": [], "route_catalogs": [], "data_bundles": [],
    "code": {"normalization": "crlf-to-lf", "files": {"experiments/e2/manifest.py": "8" * 64}}, "real_trip": None,
}


# ================================================================ AC (6) EM-9 refusals before writing
def test_ac6_a_question_text_blocked_by_planner_guard_is_refused(world):
    edit_question(world, "Q03", lambda q: q.update(text="合成題目：從合成路 123 號出發。"))
    error = refused(world, "question_text")
    assert "questions[2].text is blocked by planner.guard" in str(error)
    assert "123" not in str(error)


def test_ac6_a_route_text_blocked_by_planner_guard_is_refused(world):
    edit_question(world, "Q07", lambda q: q.update(route_text="來回，見 /home/syn/route 檔。"))
    assert "questions[6].route_text is blocked by planner.guard" in str(refused(world, "question_text"))


def test_ac6_a_text_that_outgoing_problem_refuses_is_refused(world):
    from moto_copilot.planner import guard
    text = "合成題目：數字 12.345678 不得送出。"
    assert guard.check_free_text(text) == ()           # the form check lets it pass ...
    edit_question(world, "Q01", lambda q: q.update(text=text))
    assert "questions[0].text is refused by outgoing_problem" in str(refused(world, "question_text"))


def test_ac6_a_text_over_the_length_is_refused(world):
    edit_question(world, "Q02", lambda q: q.update(text="合" * 1001))
    refused(world, "bank_format")                        # bank.py's own limit first


def test_ac6_the_product_length_limit_is_checked_by_the_script_itself(world, monkeypatch):
    monkeypatch.setattr(bank, "FREE_TEXT_MAX_CHARS", 5000)  # as if the format's copy drifted
    edit_question(world, "Q02", lambda q: q.update(text="合" * 1001))
    assert "longer than planner.form.FREE_TEXT_MAX_CHARS" in str(refused(world, "question_text"))


def test_ac6_a_confirmation_case_whose_result_differs_is_refused(world):
    def change(key):
        case = next(c for c in key["oracle_confirmation"] if c["kind"] == "rule3_scheme_a")
        case["expected"]["result"] = "PASS" if case["expected"]["result"] != "PASS" else "FAIL"
    rewrite(world.key, change)
    refused(world, "confirmation_mismatch")


@pytest.mark.parametrize("damage", ["extra_key", "unknown_kind", "missing_expected", "expected_type"])
def test_ac6_cl_e2_6_a_malformed_confirmation_case_is_refused(world, damage):
    def change(key):
        case = key["oracle_confirmation"][0]
        if damage == "extra_key":
            case["note"] = "x"
        elif damage == "unknown_kind":
            case["kind"] = "everything"
        elif damage == "missing_expected":
            del case["expected"]
        else:
            first = next(iter(case["expected"]))
            case["expected"][first] = 12345
    rewrite(world.key, change)
    refused(world, "confirmation_structure")


def test_ac6_confirmation_cases_without_the_or8_coverage_are_refused(world):
    def change(key):
        key["oracle_confirmation"] = [c for c in key["oracle_confirmation"] if c["kind"] != "rule3_scheme_b"]
    rewrite(world.key, change)
    refused(world, "confirmation_coverage")


def test_ac6_a_route_catalog_that_build_catalog_does_not_give_is_refused(world):
    path = world.data / f"catalog-{world.routes['A']}.json"
    rewrite(path, lambda c: c["route"].update(catalog_version="cat-0000000000"))
    refused(world, "catalog_rebuild")


def test_ac6_a_route_catalog_with_another_checkpoint_name_is_refused(world):
    path = world.data / f"catalog-{world.routes['B']}.json"

    def change(c):
        cp = next(x for x in c["checkpoints"] if x["kind"] == "fuel_station")
        cp["name"] = "合成加油站丙"
    rewrite(path, change)
    refused(world, "catalog_rebuild")


def test_ac6_a_station_list_other_than_the_catalogs_is_refused(world):
    """The catalog was built from the bundle's stations; a bundle whose station moved gives another catalog."""
    def change(b):
        b["stations"]["stations"][0].update(dict(zip(("lat", "lon"), (round(v, 6) for v in at(3000, 15)))))
    for bundle_id in ("DB-01", "DB-02"):
        rewrite(world.data / f"bundle-{bundle_id}.json", change)
    refused(world, "catalog_rebuild")


def test_ac6_counts_that_do_not_agree_with_the_bank_are_refused(world, monkeypatch):
    original = fz._counts
    monkeypatch.setattr(fz, "_counts", lambda b, k, purpose: {**original(b, k, purpose), "n_round_trip": 4})
    assert "counts is not what the bank and the key give" in str(refused(world, "manifest_content"))


@pytest.mark.parametrize("where", ["freeze", "freeze_sub"])
def test_ac6_a_synthetic_manifest_inside_experiments_e2_freeze_is_refused(world, where):
    target = world.repo / "experiments" / "e2" / "freeze"
    if where == "freeze_sub":
        target = target / "nested"
    error = refused(world, "synthetic_in_freeze_directory", manifest_path=target / f"{MANIFEST_ID}.json")
    assert str(target) not in str(error)
    assert not (world.repo / "experiments" / "e2" / "freeze").exists()


def test_ac6_a_synthetic_manifest_inside_this_repositorys_experiments_e2_freeze_is_refused(world):
    target = ROOT / "experiments" / "e2" / "freeze" / f"{MANIFEST_ID}.json"
    refused(world, "synthetic_in_freeze_directory", manifest_path=target)
    assert not target.exists()


def test_ac6_cl_e2_4_a_question_whose_rule_1_depends_on_the_rest_arrangement_is_refused(world):
    # 08:00 + 9h20m = 17:20 > 17:00 with the default rest; 08:00 + 8h = 16:00 <= 17:00 without it.
    edit_answer(world, "Q04", lambda a: a["hand_values"].update(safe_duration_s=33600, typ_duration_s=30000,
                                                                 safe_duration_norest_s=28800,
                                                                 typ_duration_norest_s=25000))
    assert "questions[3]: OR5-RULE1-REST" in str(refused(world, "expected_states"))


def test_ac6_cl_e2_9_a_missing_dusk_question_whose_rule_1_fails_is_refused(world):
    # DB-03 has no civil dusk; 08:00 + 9h30m > 17:00 even without rest -> rule 1 FAIL.
    edit_question(world, "Q02", lambda q: q.update(bundle_id="DB-03", scenario=["missing_dusk"]))
    edit_answer(world, "Q02", lambda a: (a["hand_values"].update(safe_duration_s=36000, typ_duration_s=34000,
                                                                  safe_duration_norest_s=34200,
                                                                  typ_duration_norest_s=33000),
                                         a.update(expected_status="INFEASIBLE",
                                                  expected_rules={"1": "FAIL", "2": "PASS", "3": "PASS", "4": "UNKNOWN"},
                                                  missing_items=["dusk"])))
    found = str(refused(world, "expected_states"))
    assert "questions[1]: OR5-DUSK-FAIL" in found


def test_ac6_a_missing_dusk_question_with_rule_1_unknown_is_frozen(world):
    edit_question(world, "Q02", lambda q: q.update(bundle_id="DB-03", scenario=["missing_dusk"]))
    edit_answer(world, "Q02", lambda a: a.update(expected_rules={"1": "UNKNOWN", "2": "PASS", "3": "PASS", "4": "UNKNOWN"},
                                                 missing_items=["dusk"]))
    result = fz.freeze(**args(world))
    assert [b["bundle_id"] for b in result.manifest["data_bundles"]] == ["DB-01", "DB-02", "DB-03", "DB-05"]


def test_ac6_or4_a_time_variant_question_is_refused(world):
    def change(a):
        a["rule3_table"]["forecast"]["SYN-T01"] = [{"start": t("06:00"), "end": t("12:00"), "pop": 20},
                                                  {"start": t("12:00"), "end": t("18:00"), "pop": 50}]
    edit_answer(world, "Q01", change)
    assert "questions[0]: OR4-TIME-VARIANT" in str(refused(world, "expected_states"))


@pytest.mark.parametrize("change,code", [
    (lambda a: a.update(expected_status="FEASIBLE"), "OR5-STATUS"),
    (lambda a: a["expected_rules"].update({"4": "PASS"}), "OR5-RULE4"),
    (lambda a: a.update(missing_items=["station_hours"]), "OR5-MISSING"),
])
def test_ac6_or5_an_inconsistent_expected_state_is_refused(world, change, code):
    edit_answer(world, "Q11", change)
    assert f"questions[10]: {code}" in str(refused(world, "expected_states"))


def test_ac6_a_bank_that_breaks_bk3_is_refused(world):
    rewrite(world.bank, lambda b: b.update(questions=b["questions"][:11]))
    refused(world, "bank_format")


def test_ac6_a_missing_route_snapshot_is_refused(world):
    (world.snapshots / f"SN-{world.routes['B'][3:]}.json").unlink()
    refused(world, "route_snapshot")


def test_ac6_a_snapshot_checked_with_another_freeway_method_is_refused(world, monkeypatch):
    monkeypatch.setattr(fz, "FREEWAY_CHECK_METHOD", "another-method")
    refused(world, "route_snapshot")


def test_ac6_a_missing_bundle_or_catalog_is_refused(world):
    (world.data / "bundle-DB-02.json").unlink()
    refused(world, "frozen_data")


def test_ac6_frozen_data_that_does_not_fit_the_bank_is_refused(world):
    rewrite(world.data / "bundle-DB-01.json",
            lambda b: b["stations"].update(station_snapshot_version="syn-stations-99"))
    refused(world, "bank_data")


def test_ac6_the_plan_must_declare_its_plan_id_and_be_at_its_path(world, tmp_path):
    refused(world, "plan_declaration", plan_id="E2-AP-v2", plan_path=world.repo / "experiments" / "e2" / "ANALYSIS_PLAN.md")
    other = tmp_path / "ANALYSIS_PLAN.md"
    other.write_bytes(world.plan.read_bytes())
    refused(world, "plan_location", plan_path=other)
    world.plan.write_bytes(b"# plan\nplan_id: E2-AP-v1\nold_plan_id: E2-AP-v1\n")
    refused(world, "plan_declaration")


@pytest.mark.parametrize("changes,reason", [
    ({"manifest_id": "E2FM-20261206-01"}, "manifest_name"),
    ({"manifest_id": "E2FM-20261206-01", "manifest_path": "OUT/E2FM-20261206-01.json"}, "manifest_date"),
    ({"manifest_id": "FM-20261205-01"}, "invalid_argument"),
    ({"data_origin": "simulated"}, "invalid_argument"),
    ({"now": NOW.replace(tzinfo=None)}, "invalid_argument"),
])
def test_ac6_the_arguments_and_the_manifest_name_are_checked_first(world, changes, reason):
    if "manifest_path" in changes:
        changes["manifest_path"] = world.out / Path(changes["manifest_path"]).name
    refused(world, reason, **changes)


def test_ac6_the_output_directory_is_never_created(world, tmp_path):
    target = tmp_path / "missing" / f"{MANIFEST_ID}.json"
    refused(world, "output_directory", manifest_path=target)
    assert not target.parent.exists()


def test_ac6_nothing_is_written_when_the_self_check_is_not_reached(world, monkeypatch):
    """Every check runs before the write: a failing last in-memory check leaves no file."""
    monkeypatch.setattr(e2m, "e1_binding_violations", lambda m, e1: ["synthetic failure"])
    refused(world, "e1_binding")


def test_ac6_a_failed_self_check_is_reported_as_after_writing(world, monkeypatch):
    def broken(*a, **k):
        raise e2m.E2FreezeVerificationError("code_mismatch", "synthetic failure")
    monkeypatch.setattr(e2m, "verify_manifest", broken)
    with pytest.raises(fz.FreezeRefused) as error:
        fz.freeze(**args(world))
    assert error.value.reason == "self_check" and error.value.written is True
    assert world.manifest.exists()


# ================================================================ AC (7) write once
def test_ac7_an_existing_manifest_is_not_overwritten(world):
    world.manifest.write_bytes(b"existing\n")
    refused_existing = pytest.raises(fz.FreezeRefused)
    with refused_existing as error:
        fz.freeze(**args(world))
    assert error.value.reason == "already_exists"
    assert world.manifest.read_bytes() == b"existing\n"


def test_ac7_freezing_twice_keeps_the_first_file(world):
    result = fz.freeze(**args(world))
    before = world.manifest.read_bytes()
    with pytest.raises(fz.FreezeRefused) as error:
        fz.freeze(**args(world, now=NOW.replace(hour=11)))
    assert error.value.reason == "already_exists"
    assert world.manifest.read_bytes() == before and fm.rule_t_sha256(before) == result.manifest_sha256


def test_ac7_an_existing_route_catalog_is_not_overwritten(world):
    path = world.data / f"catalog-{world.routes['A']}.json"
    before = path.read_bytes()
    with pytest.raises(fz.FreezeRefused) as error:
        fz.write_catalog(e1_manifest_path=world.e1, e1_manifest_sha256=world.e1_sha256, snapshot_dir=world.snapshots,
                         route_id=world.routes["A"], bundle_path=world.data / "bundle-DB-01.json", name="合成單向線",
                         out_dir=world.data, repo_root=world.repo)
    assert error.value.reason == "already_exists" and path.read_bytes() == before


# ================================================================ AC (8) no trip id, text or coordinate
def test_ac8_the_manifest_holds_no_trip_id_question_text_or_coordinate(world):
    fz.freeze(**args(world))
    text = world.manifest.read_text(encoding="utf-8")
    manifest = json.loads(text)
    questions = json.loads(world.bank.read_text(encoding="utf-8"))["questions"]
    for q in questions:
        assert q["text"] not in text and q["route_text"] not in text
    assert "trip_id" not in text and re.search(r"[Tt][0-9]{3}", text) is None
    coordinates = set()
    for path in world.data.glob("*.json"):
        def walk(v):
            if isinstance(v, dict):
                for k, x in v.items():
                    if k in ("lat", "lon", "end_lat", "end_lon"):
                        coordinates.add(repr(x))
                    walk(x)
            elif isinstance(v, list):
                for x in v:
                    walk(x)
        walk(json.loads(path.read_text(encoding="utf-8")))
    assert coordinates and not any(c in text for c in coordinates if c not in ("0.0", "0"))
    keys = set()

    def keys_of(v):
        if isinstance(v, dict):
            keys.update(v)
            for x in v.values():
                keys_of(x)
        elif isinstance(v, list):
            for x in v:
                keys_of(x)
    keys_of(manifest)
    assert keys & {"lat", "lon", "end_lat", "end_lon", "points", "shape", "polyline", "trip_ids", "tracks", "text",
                   "route_text", "name"} == set()
    for word in ("合成", "ST-A1", "ST-B1", "SYN-T0", str(world.repo), "data/"):
        assert word not in text
    assert re.fullmatch(r"[\x20-\x7e\n]*", text)  # ASCII only: no place name of any kind


# ================================================================ AC (9) standard output
OUTPUT_LINE = re.compile(r"[A-Za-z0-9 ()-]+: ([0-9]+|[0-9a-f]{64})")


def _cli(w) -> list[str]:
    return ["freeze", "--e1-manifest", str(w.e1), "--e1-manifest-sha256", w.e1_sha256, "--plan", str(w.plan),
            "--plan-id", "E2-AP-v1", "--tracked-dir", str(w.tracked), "--bank-id", "E2-BANK-v1", "--key-id",
            "E2-KEY-v1", "--profile-id", "E2-PROFILE-v1", "--vocabulary-id", "E2-VOCAB-v1", "--data-dir", str(w.data),
            "--snapshot-dir", str(w.snapshots), "--manifest-id", MANIFEST_ID, "--manifest-out", str(w.manifest),
            "--data-origin", "synthetic", "--purpose", "formal"]


def test_ac9_freeze_prints_counts_and_sha256_only(world, monkeypatch, capsys):
    monkeypatch.setattr(fz, "REPO_ROOT", world.repo)
    original = fz.freeze
    monkeypatch.setattr(fz, "freeze", lambda **k: original(**{**k, "repo_root": world.repo, "now": NOW}))
    assert fz.main(_cli(world)) == 0
    out = capsys.readouterr()
    lines = out.out.splitlines()
    assert len(lines) == 13 and all(OUTPUT_LINE.fullmatch(line) for line in lines)
    assert lines[5].endswith(fm.rule_t_file_sha256(world.manifest))
    assert out.err == ""
    for value in (MANIFEST_ID, E1_ID, str(world.out), "E2-BANK", "RS-", "合成"):
        assert value not in out.out


def test_ac9_build_catalog_prints_counts_and_sha256_only(world, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(fz, "REPO_ROOT", world.repo)
    original = fz.write_catalog
    monkeypatch.setattr(fz, "write_catalog", lambda **k: original(**{**k, "repo_root": world.repo}))
    out_dir = tmp_path / "catalogs"
    out_dir.mkdir()
    code = fz.main(["build-catalog", "--e1-manifest", str(world.e1), "--e1-manifest-sha256", world.e1_sha256,
                    "--snapshot-dir", str(world.snapshots), "--route-id", world.routes["B"],
                    "--bundle", str(world.data / "bundle-DB-05.json"), "--name", "合成來回線", "--out-dir", str(out_dir)])
    assert code == 0
    out = capsys.readouterr()
    lines = out.out.splitlines()
    assert len(lines) == 3 and all(OUTPUT_LINE.fullmatch(line) for line in lines)
    written = out_dir / f"catalog-{world.routes['B']}.json"
    assert written.read_bytes() == (world.data / written.name).read_bytes()  # the same build gives the same bytes
    assert lines[-1].endswith(fm.rule_b_file_sha256(written))
    assert "合成" not in out.out and world.routes["B"] not in out.out


def test_ac9_a_refusal_prints_its_rule_and_no_value(world, monkeypatch, capsys):
    monkeypatch.setattr(fz, "REPO_ROOT", world.repo)
    original = fz.freeze
    monkeypatch.setattr(fz, "freeze", lambda **k: original(**{**k, "repo_root": world.repo, "now": NOW}))
    edit_question(world, "Q03", lambda q: q.update(text="合成題目：從合成路 123 號出發。"))
    assert fz.main(_cli(world)) == 2
    out = capsys.readouterr()
    assert out.out == "" and out.err.startswith("refused: freeze refused (question_text)")
    for value in ("123", "合成", str(world.tracked), MANIFEST_ID):
        assert value not in out.err


@pytest.mark.parametrize("argv", [["freeze", "--manifest-id", "合成 secret 0.123456"], ["nonsense", "secret"],
                                  ["build-catalog", "--route-id"]])
def test_ac9_argument_errors_never_echo_what_was_typed(argv, capsys):
    with pytest.raises(SystemExit) as code:
        fz.main(argv)
    assert code.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("refused (invalid_arguments)") and "secret" not in err and "0.123456" not in err


def test_ac9_the_script_runs_as_a_script_and_prints_counts_and_sha256_only(world):
    """The script entry point itself, in a child process, on the synthetic world in tmp_path."""
    code = (
        "import runpy, sys\n"
        f"sys.argv = ['freeze_e2.py'] + {_cli(world)!r}\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"import freeze_e2; freeze_e2.REPO_ROOT = __import__('pathlib').Path({str(world.repo)!r})\n"
        "orig = freeze_e2.freeze\n"
        "now = freeze_e2.dt.datetime(2026, 12, 5, 10, 0, 0, tzinfo=freeze_e2.TAIPEI)\n"
        "freeze_e2.freeze = lambda **k: orig(**{**k, 'repo_root': freeze_e2.REPO_ROOT, 'now': now})\n"
        "raise SystemExit(freeze_e2.main(sys.argv[1:]))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", ""), "PYTHONPATH": str(ROOT / "src")}
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", env=env,
                            cwd=str(world.out))
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert len(lines) == 13 and all(OUTPUT_LINE.fullmatch(line) for line in lines)
    assert "anthropic" not in result.stderr


# ================================================================ BK-6 build-catalog
def test_bk6_the_catalog_file_is_what_build_catalog_returns(world):
    from moto_copilot.routes import build_catalog
    route = routing_source._from_snapshot(SnapshotStore(world.snapshots).load("SN-" + world.routes["B"][3:]))
    stations = json.loads((world.data / "bundle-DB-05.json").read_text(encoding="utf-8"))["stations"]
    catalog = build_catalog(route, SCHEME, stations=stations["stations"],
                            station_snapshot_version=stations["station_snapshot_version"],
                            waypoints={"outbound": [], "return": []}, name="合成來回線")
    assert json.loads((world.data / f"catalog-{world.routes['B']}.json").read_text(encoding="utf-8")) == \
        json.loads(json.dumps(fz.catalog_record(catalog)))
    record = fz.catalog_record(catalog)
    assert record["route"]["category_scheme"] == SCHEME and bank.catalog_violations(record) == []
    kinds = [c["kind"] for c in record["checkpoints"]]
    assert kinds.count("fuel_station") == 2 and "turnaround" in kinds  # the station lies along both legs


@pytest.mark.parametrize("key", ["A", "B"])
def test_bk6_the_adopted_route_is_the_products_snapshot_mode_route(world, key):
    snap = SnapshotStore(world.snapshots).load("SN-" + world.routes[key][3:])
    assert fz.adopted_route(snap) == routing_source._from_snapshot(snap)


@pytest.mark.parametrize("relative", ["experiments/e2/freeze", "experiments/e2/freeze/sub", "experiments/freeze"])
def test_bk6_h2_a_route_catalog_is_never_written_into_a_freeze_directory(world, relative):
    out_dir = world.repo.joinpath(*relative.split("/"))
    out_dir.mkdir(parents=True, exist_ok=True)
    before = sorted(p.name for p in out_dir.iterdir())
    with pytest.raises(fz.FreezeRefused) as error:
        fz.write_catalog(e1_manifest_path=world.e1, e1_manifest_sha256=world.e1_sha256, snapshot_dir=world.snapshots,
                         route_id=world.routes["A"], bundle_path=world.data / "bundle-DB-01.json", name="合成單向線",
                         out_dir=out_dir, repo_root=world.repo)
    assert error.value.reason == "catalog_in_freeze_directory"
    assert sorted(p.name for p in out_dir.iterdir()) == before


def test_bk6_build_catalog_checks_the_e1_manifest_hash(world, tmp_path):
    out_dir = tmp_path / "c"
    out_dir.mkdir()
    with pytest.raises(fz.FreezeRefused) as error:
        fz.write_catalog(e1_manifest_path=world.e1, e1_manifest_sha256="0" * 64, snapshot_dir=world.snapshots,
                         route_id=world.routes["A"], bundle_path=world.data / "bundle-DB-01.json", name="合成單向線",
                         out_dir=out_dir, repo_root=world.repo)
    assert error.value.reason == "e1_manifest" and list(out_dir.iterdir()) == []


# ================================================================ imports, H-3 wording
def test_the_script_imports_only_what_dd_e2_5_allows_and_no_anthropic():
    code = (
        "import importlib.util, sys\n"
        f"sys.path.insert(0, {str(ROOT / 'src')!r})\n"
        f"sys.path.insert(0, {str(E2_DIR)!r})\n"
        f"spec = importlib.util.spec_from_file_location('e2_freeze', {str(MODULE_PATH)!r})\n"
        "m = importlib.util.module_from_spec(spec); sys.modules['e2_freeze'] = m; spec.loader.exec_module(m)\n"
        "print('ANTHROPIC', any(n == 'anthropic' or n.startswith('anthropic.') for n in sys.modules))\n"
        "print('VALIDATOR', any(n.startswith('moto_copilot.validator') for n in sys.modules))\n"
    )
    env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    result = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env, cwd=str(ROOT),
                            check=True)
    assert "ANTHROPIC False" in result.stdout


def test_h3_the_script_text_follows_the_wording_rules():
    text = MODULE_PATH.read_text(encoding="utf-8")
    for word in ("P90", "percentile", "百分位", "官方警特報", "Google Maps"):
        assert word not in text
    assert "not an E2 result" in text
    import ast
    tree = ast.parse(text)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    names |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert names & {"environ", "getenv", "socket", "urllib", "http", "subprocess", "__import__", "eval", "exec"} == set()


# ================================================================ AC (11) the Pilot manifest (CL-E2-12)
PILOT_ID = "E2-PILOT-v1"


def make_pilot(w, picks=("Q01", "Q09", "Q10"), ids=None, pilot_id=PILOT_ID) -> Path:
    """A synthetic Pilot file in the tracked folder, made from the formal world's questions and
    answers (so its expected states are the same hand-worked values), renamed P1, P2, ..."""
    bank_content = json.loads(w.bank.read_text(encoding="utf-8"))
    key_content = json.loads(w.key.read_text(encoding="utf-8"))
    ids = ids or [f"P{i + 1}" for i in range(len(picks))]
    questions, answers = [], []
    for new, old in zip(ids, picks):
        q = copy.deepcopy(next(x for x in bank_content["questions"] if x["question_id"] == old))
        a = copy.deepcopy(next(x for x in key_content["answers"] if x["question_id"] == old))
        q["question_id"] = a["question_id"] = new
        q["text"] = q["text"].replace(old, new)
        questions.append(q)
        answers.append(a)
    path = w.tracked / f"{pilot_id}.json"
    dump(path, {"pilot_id": pilot_id, "questions": questions, "answers": answers})
    return path


def pilot_args(w, **changes) -> dict:
    return args(w, **{"bank_id": PILOT_ID, "key_id": PILOT_ID, "purpose": "pilot", **changes})


def pilot_refused(w, reason: str, **changes) -> fz.FreezeRefused:
    with pytest.raises(fz.FreezeRefused) as error:
        fz.freeze(**pilot_args(w, **changes))
    assert error.value.reason == reason, (error.value.reason, str(error.value))
    assert error.value.written is False and list(w.out.iterdir()) == []
    return error.value


def test_ac11_a_synthetic_three_question_pilot_freezes_and_self_verifies(world):
    path = make_pilot(world)
    result = fz.freeze(**pilot_args(world))
    manifest = json.loads(world.manifest.read_text(encoding="utf-8"))
    digest = fm.rule_t_file_sha256(path)
    assert manifest["purpose"] == "pilot" and e2m.manifest_violations(manifest) == []
    assert manifest["bank"] == manifest["answer_key"] == {"file": f"{PILOT_ID}.json", "sha256": digest}
    assert manifest["counts"] == {"n_total": 3, "n_weather_real": 3, "n_weather_sim": 0, "n_expected_feasible": 2,
                                  "n_expected_infeasible": 1, "n_round_trip": 2}
    assert manifest["run_order"] == ["P1", "P2", "P3"]
    assert [b["bundle_id"] for b in manifest["data_bundles"]] == ["DB-01", "DB-05"]
    verified = e2m.verify_manifest(world.manifest, result.manifest_sha256, repo_root=world.repo,
                                   tracked_dir=world.tracked, data_dir=world.data, snapshot_dir=world.snapshots)
    assert verified.bank == verified.answer_key and verified.bank["pilot_id"] == PILOT_ID
    refs = e2m.file_refs(manifest, world.tracked, world.data)
    frozen = oracle.load_frozen_pilot(oracle.FileRef(*refs["pilot_file"]), oracle.FileRef(*refs["profile_file"]),
                                      [oracle.FileRef(*r) for r in refs["bundle_files"]],
                                      [oracle.FileRef(*r) for r in refs["catalog_files"]])
    assert oracle.freeze_violations(frozen) == [] and frozen.cases == ()


@pytest.mark.parametrize("picks", [("Q01", "Q09"), ("Q01", "Q09", "Q10", "Q12")])
def test_ac11_a_pilot_of_two_or_four_questions_is_refused(world, picks):
    make_pilot(world, picks=picks)
    error = pilot_refused(world, "manifest_format")
    assert "n_total of a Pilot manifest is not 3" in str(error)


def test_ac11_bank_and_answer_key_must_be_the_one_pilot_file(world):
    make_pilot(world)
    make_pilot(world, pilot_id="E2-PILOT-v2")
    pilot_refused(world, "invalid_argument", key_id="E2-PILOT-v2")
    pilot_refused(world, "invalid_argument", bank_id="E2-BANK-v1", key_id="E2-KEY-v1")  # formal files, pilot purpose


def test_ac11_q_ids_in_a_pilot_are_refused(world):
    make_pilot(world, ids=["Q01", "Q02", "Q03"])
    pilot_refused(world, "bank_format")


@pytest.mark.parametrize("origin", ["synthetic", "real"])
@pytest.mark.parametrize("sub", ["", "nested"])
def test_ac11_ac6_a_pilot_manifest_inside_experiments_e2_freeze_is_refused(world, origin, sub):
    make_pilot(world)
    target = world.repo / "experiments" / "e2" / "freeze"
    target = target / sub if sub else target
    pilot_refused(world, "pilot_in_freeze_directory", data_origin=origin, manifest_path=target / f"{MANIFEST_ID}.json")
    assert not (world.repo / "experiments" / "e2" / "freeze").exists()


def test_ac11_a_pilot_inside_this_repositorys_experiments_e2_freeze_is_refused(world):
    make_pilot(world)
    target = ROOT / "experiments" / "e2" / "freeze" / f"{MANIFEST_ID}.json"
    pilot_refused(world, "pilot_in_freeze_directory", data_origin="real", manifest_path=target)
    assert not target.exists()


def test_ac11_the_question_text_checks_apply_to_a_pilot(world):
    make_pilot(world)
    rewrite(world.tracked / f"{PILOT_ID}.json", lambda p: p["questions"][1].update(text="合成題目：從合成路 123 號出發。"))
    assert "questions[1].text is blocked by planner.guard" in str(pilot_refused(world, "question_text"))


def test_ac11_or4_and_or5_apply_to_a_pilot(world):
    make_pilot(world)
    rewrite(world.tracked / f"{PILOT_ID}.json", lambda p: p["answers"][0].update(expected_status="FEASIBLE"))
    assert "questions[0]: OR5-STATUS" in str(pilot_refused(world, "expected_states"))


def test_ac11_or8_does_not_apply_to_a_pilot(world, monkeypatch):
    make_pilot(world)
    def never(*a, **k):
        raise AssertionError("OR-8 run for a Pilot")
    for name in ("confirmation_violations", "run_confirmation", "confirmation_coverage_gaps"):
        monkeypatch.setattr(oracle, name, never)
    fz.freeze(**pilot_args(world))
    assert world.manifest.exists()


def test_ac11_the_pilot_self_check_stops_on_a_changed_pilot_file(world):
    path = make_pilot(world)
    result = fz.freeze(**pilot_args(world))
    path.write_bytes(path.read_bytes().replace(b"}", b" }", 1))
    with pytest.raises(e2m.E2FreezeVerificationError) as error:
        e2m.verify_manifest(world.manifest, result.manifest_sha256, repo_root=world.repo, tracked_dir=world.tracked,
                            data_dir=world.data, snapshot_dir=world.snapshots)
    assert error.value.reason == "file_mismatch"


def test_ac11_the_formal_freeze_is_unchanged_by_the_pilot_files(world):
    make_pilot(world)
    result = fz.freeze(**args(world))
    assert result.manifest["purpose"] == "formal" and result.manifest["bank"]["file"] == "E2-BANK-v1.json"


# ================================================================ AC (12) OR-6 at freeze time (CL-E2-14)
def _q12_extra_fail(w):
    """Q12 (real, round trip): a high-PoP town only on the first segment after the turnaround.
    Scheme A (after the turnaround: segments 3 to 5) is FAIL -> INFEASIBLE; scheme B (the last 20%:
    segments 4 and 5, ends 5 and 6 km > 4.8 km) is PASS -> CONDITIONAL. Worked by hand."""
    def change(a):
        for seg in a["rule3_table"]["segments"]:
            seg["towns"] = ["SYN-T03"] if seg["seg_index"] == 3 else ["SYN-T01"]
        a["rule3_table"]["forecast"] = {"SYN-T01": period(20), "SYN-T03": period(80)}
        a["expected_rules"]["3"] = "FAIL"
        a["expected_status"] = "INFEASIBLE"
    edit_answer(w, "Q12", change)


def test_ac12_the_sensitivity_counts_are_the_rows_of_the_frozen_set(world):
    _q12_extra_fail(world)
    result = fz.freeze(**args(world))
    # by hand: real round trips Q07, Q09, Q10, Q12 (Q12 the one extra FAIL that turns feasible to
    # infeasible); simulated Q08; no row left out (the turnaround is at half the route)
    assert result.sensitivity == {"real": {"denominator": 4, "extra_rule3_fail": 1, "feasible_to_infeasible": 1},
                                  "simulated": {"denominator": 1, "extra_rule3_fail": 0, "feasible_to_infeasible": 0},
                                  "not_included": 0}
    manifest = e2m.read_manifest(world.manifest).manifest
    refs = e2m.file_refs(manifest, world.tracked, world.data)
    frozen = oracle.load_frozen(oracle.FileRef(*refs["bank_file"]), oracle.FileRef(*refs["key_file"]),
                                oracle.FileRef(*refs["profile_file"]), [oracle.FileRef(*r) for r in refs["bundle_files"]],
                                [oracle.FileRef(*r) for r in refs["catalog_files"]])
    assert fz.sensitivity_counts(oracle.sensitivity_rows(frozen)) == result.sensitivity
    assert set(manifest) == set(e2m.TOP_LEVEL_KEYS)  # no new manifest field (CL-E2-14 (1))


def test_ac12_the_counts_are_printed_on_standard_output(world, monkeypatch, capsys):
    _q12_extra_fail(world)
    monkeypatch.setattr(fz, "REPO_ROOT", world.repo)
    original = fz.freeze
    monkeypatch.setattr(fz, "freeze", lambda **k: original(**{**k, "repo_root": world.repo, "now": NOW}))
    assert fz.main(_cli(world)) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[6:] == ["sensitivity real denominator: 4", "sensitivity real extra rule 3 FAIL: 1",
                         "sensitivity real feasible to infeasible: 1", "sensitivity simulated denominator: 1",
                         "sensitivity simulated extra rule 3 FAIL: 0", "sensitivity simulated feasible to infeasible: 0",
                         "sensitivity not included: 0"]


def test_ac12_sensitivity_counts_follow_ap2_6():
    def row(origin, a, b, sa, sb, included=True):
        return {"question_id": "Q01", "weather_origin": origin, "included": included,
                "not_included_reason": None if included else "scheme_b_time_variant", "rule3_a": a,
                "rule3_b": b if included else None, "status_a": sa, "status_b": sb if included else None}
    rows = [row("real", "FAIL", "PASS", "INFEASIBLE", "CONDITIONAL"),
            row("real", "FAIL", "UNKNOWN", "INFEASIBLE", "CONDITIONAL"),
            row("real", "FAIL", "FAIL", "INFEASIBLE", "INFEASIBLE"),
            row("real", "PASS", "FAIL", "CONDITIONAL", "INFEASIBLE"),
            row("real", "FAIL", "PASS", "INFEASIBLE", "INFEASIBLE"),     # rule 4 FAIL: extra FAIL, no turn
            row("simulated", "FAIL", "PASS", "INFEASIBLE", "FEASIBLE"),
            row("simulated", "FAIL", None, "INFEASIBLE", None, included=False),
            row("real", "FAIL", None, "INFEASIBLE", None, included=False)]
    assert fz.sensitivity_counts(rows) == {
        "real": {"denominator": 5, "extra_rule3_fail": 3, "feasible_to_infeasible": 2},
        "simulated": {"denominator": 1, "extra_rule3_fail": 1, "feasible_to_infeasible": 1},
        "not_included": 2}
    assert fz.sensitivity_counts([]) == {"real": {"denominator": 0, "extra_rule3_fail": 0, "feasible_to_infeasible": 0},
                                         "simulated": {"denominator": 0, "extra_rule3_fail": 0,
                                                       "feasible_to_infeasible": 0}, "not_included": 0}


def test_ac12_a_failing_sensitivity_computation_stops_the_freeze_before_writing(world, monkeypatch):
    """`sensitivity_rows` raises only for a rest-dependent rule 1, which OR-5 already stops; the
    failure path is shown by making the Oracle function raise."""
    def broken(frozen):
        raise oracle.OracleInputError(["synthetic failure"])
    monkeypatch.setattr(oracle, "sensitivity_rows", broken)
    refused(world, "sensitivity")


def test_ac12_a_pilot_prints_its_sensitivity_counts_too(world):
    make_pilot(world)
    result = fz.freeze(**pilot_args(world))
    assert result.sensitivity["real"]["denominator"] == 2 and result.sensitivity["not_included"] == 0


def test_ac12_each_printed_line_carries_its_own_count(world, monkeypatch, capsys):
    """Distinct numbers on every line, so no two lines can be swapped unnoticed."""
    counts = {"real": {"denominator": 11, "extra_rule3_fail": 12, "feasible_to_infeasible": 13},
              "simulated": {"denominator": 21, "extra_rule3_fail": 22, "feasible_to_infeasible": 23}, "not_included": 31}
    monkeypatch.setattr(fz, "sensitivity_counts", lambda rows: counts)
    monkeypatch.setattr(fz, "REPO_ROOT", world.repo)
    original = fz.freeze
    monkeypatch.setattr(fz, "freeze", lambda **k: original(**{**k, "repo_root": world.repo, "now": NOW}))
    assert fz.main(_cli(world)) == 0
    assert capsys.readouterr().out.splitlines()[6:] == [
        "sensitivity real denominator: 11", "sensitivity real extra rule 3 FAIL: 12",
        "sensitivity real feasible to infeasible: 13", "sensitivity simulated denominator: 21",
        "sensitivity simulated extra rule 3 FAIL: 22", "sensitivity simulated feasible to infeasible: 23",
        "sensitivity not included: 31"]
