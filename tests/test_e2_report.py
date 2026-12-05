"""E2-5 (Issue #51), part 2: the public result tables (`experiments/e2/report.py`).

AC(8) R-NC-5-7, AC(9), AC(10) and AC(11) of SPEC-E2 v1 section 6.5 (with CL-E2-2, CL-E2-3,
CL-E2-5 and CL-E2-12), the wording rules (section 6.0 E-7) and the write-once output. The inputs
are the synthetic, hand-written answers and the read-only E2-2 fixtures of `test_e2_metrics.py`.
Every file is written under pytest's `tmp_path`; no report is written into the repository. No
number here is an E2 result.
"""
from __future__ import annotations

import json
import re
import socket

import pytest

import test_e2_metrics as tm

report = tm.report
metrics = tm.metrics
ANALYSIS_PLAN = (tm.E2_DIR / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """E-4: any socket connection fails the test."""
    def refuse(*args, **kwargs):
        raise AssertionError("network use in a test")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.fixture(autouse=True)
def freeze_directory_untouched():
    existed = report.FREEZE_DIRECTORY.exists()
    yield
    assert report.FREEZE_DIRECTORY.exists() == existed


DOC = report.document(tm.RESULT)
JSON = report.json_text(DOC)
MD = report.markdown(DOC)


def _pilot_doc():
    result = metrics.compute(tm.PILOT, tm.PILOT_ANSWERS, tm.manifest_for(tm.PILOT, purpose="pilot"), tm.MANIFEST_SHA)
    return report.document(result)


PILOT_DOC = _pilot_doc()
PILOT_MD = report.markdown(PILOT_DOC)
PILOT_JSON = report.json_text(PILOT_DOC)


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"[。\n]", text) if s.strip()]


# ================================================================ AC (9) AP2-9, VP-D1, NC-D, D-A3-1, SYNTHETIC
def test_ac9_a_synthetic_output_has_the_label_in_both_titles():
    assert DOC["title"].startswith("SYNTHETIC — not an E2 result")
    assert MD.splitlines()[0] == f"# {DOC['title']}"
    assert json.loads(JSON)["title"] == DOC["title"]
    assert DOC["labels"] == ["SYNTHETIC — not an E2 result"]
    assert report.SYNTHETIC_NOTE in MD and report.SYNTHETIC_NOTE in DOC["notes"]


def test_ac9_the_label_follows_data_origin_and_purpose():
    base = {"analysis_plan_id": "E2-AP-v1"}
    assert report.labels({**base, "data_origin": "real", "purpose": "formal"}) == []
    assert report.title({**base, "data_origin": "real", "purpose": "formal"}) == "E2 結果表（E2-AP-v1）"
    assert report.labels({**base, "data_origin": "real", "purpose": "pilot"}) == ["PILOT — not an E2 result"]
    assert report.labels({**base, "data_origin": "synthetic", "purpose": "pilot"}) == [
        "SYNTHETIC — not an E2 result", "PILOT — not an E2 result"]


def test_ac9_the_manifest_ids_and_sha256_are_in_every_output():
    for text in (JSON, MD):
        assert "E2FM-20261205-01" in text and tm.MANIFEST_SHA in text and "FM-20261201-01" in text
    assert DOC["source"] == {"e2_manifest": {"manifest_id": "E2FM-20261205-01", "sha256": tm.MANIFEST_SHA},
                             "e1_manifest": {"manifest_id": "FM-20261201-01"}, "analysis_plan_id": "E2-AP-v1",
                             "data_origin": "synthetic", "purpose": "formal"}


def test_ac9_vp_d1_is_beside_valid_plan_yield_and_the_violation_rate_in_every_table():
    assert MD.count(report.VP_D1) == 3
    for name in metrics.TABLES:
        notes = DOC["tables"][name]["notes"]
        assert notes["valid_plan_yield"] == {"VP-D1": report.VP_D1}
        assert notes["oracle_violation_rate"] == {"VP-D1": report.VP_D1}
    for line in MD.splitlines():
        if line.startswith("| Valid Plan Yield") or line.startswith("| Oracle 違規率"):
            assert line.rstrip().endswith("| VP-D1 |")


def test_ac9_nc_d1_to_nc_d6_and_d_a3_1_are_beside_the_number_consistency_rate_in_every_table():
    keys = ["NC-D1", "NC-D2", "NC-D3", "NC-D4", "NC-D5", "NC-D6", "D-A3-1"]
    for name in metrics.TABLES:
        assert list(DOC["tables"][name]["notes"]["number_consistency_rate"]) == keys
    for text in list(report.NC_DISCLOSURES.values()) + [report.D_A3_1]:
        assert MD.count(text) == 3
    for line in MD.splitlines():
        if line.startswith(f"| {report.NUMBER_CONSISTENCY_NAME}"):
            assert line.rstrip().endswith("| " + "、".join(keys) + " |")


def test_ac9_the_ruled_texts_are_the_analysis_plans_words():
    """VP-D1, NC-D1 to NC-D6 and D-A3-1 appear verbatim in E2-AP-v1 (which transcribes the
    rulings); the plan writes the NC-D table cells without the final full stop."""
    flat = " ".join(ANALYSIS_PLAN.split())
    for text in [report.VP_D1, report.D_A3_1] + list(report.NC_DISCLOSURES.values()):
        assert " ".join(text.rstrip("。").split()) in flat, text[:20]


@pytest.mark.parametrize("key", list(report.STATEMENTS))
def test_ac9_every_ap2_9_statement_is_in_both_outputs(key):
    assert DOC["statements"][key] == report.STATEMENTS[key]
    assert report.STATEMENTS[key] in MD


def test_ac9_the_ap2_9_items_are_all_covered():
    text = " ".join(report.STATEMENTS.values())
    for needle in ("CR-01", "GR-3", "GR-4", "知識庫", "不全部歸因於 Validator", "Simulated Weather Scenario", "模擬事件",
                   "一組凍結的路線", "跨預報時段的對齊沒有驗證", "不是官方警特報", "不稱為 P90", "百分位數", "OR-9",
                   "統計顯著性", "沒有驗證"):
        assert needle in text, needle


def test_ac9_the_simulated_table_is_labelled_simulated_weather_scenario():
    assert "Simulated Weather Scenario" in DOC["tables"]["simulated"]["title"]
    assert f"## {DOC['tables']['simulated']['title']}" in MD


def test_ac9_the_sensitivity_disclosures_are_written():
    for key, text in report.SENSITIVITY_NOTES.items():
        assert DOC["sensitivity"]["notes"][key] == text and text in MD
    assert "不稱為 Over-refusal Rate" in report.SENSITIVITY_NOTES["S-1"]
    assert "刻意設計" in report.SENSITIVITY_NOTES["S-2"]
    assert "未納入" in report.SENSITIVITY_NOTES["S-3"]


def test_ac9_the_h2_reading_of_synthetic_data_is_marked():
    assert report.H2_SYNTHETIC_NOTE in DOC["h2"]["notes"] and report.H2_SYNTHETIC_NOTE in MD


SPEC_E2 = (tm.ROOT / "docs" / "governance" / "records" / "decisions" / "derivation-spec-e2.md").read_text(encoding="utf-8")


def test_ac9_rt_d1_is_the_words_of_cl_e2_15():
    """CL-E2-15 (1) (`derivation-spec-e2.md` section 14): RT-D1 verbatim."""
    assert f"AP2-9 加揭露 RT-D1：「{report.RT_D1}」" in SPEC_E2


def test_ac9_rt_d1_is_in_every_table_and_in_the_statements_of_both_outputs():
    for name in metrics.TABLES:
        assert DOC["tables"][name]["notes"]["arrival_end_error"]["RT-D1"] == report.RT_D1
    assert DOC["statements"]["RT-D1"] == report.RT_D1
    assert json.loads(JSON)["statements"]["RT-D1"] == report.RT_D1
    assert MD.count(report.RT_D1) == 4          # beside the arrival end time error in three tables, and once in AP2-9
    for line in MD.splitlines():
        if line.startswith("| 抵達終點時間誤差"):
            assert line.rstrip().endswith("| AE-NOTE、RT-D1 |")
    assert report.RT_D1 in PILOT_MD


# ================================================================ AC (8) R-NC-5-7 wording of the number consistency rate
def test_ac8_r_nc_5_7_the_metric_has_one_name():
    assert report.NUMBER_CONSISTENCY_NAME == "數字一致率（v1：民用暮光終）"
    assert report.METRIC_NAMES["number_consistency_rate"] == report.NUMBER_CONSISTENCY_NAME
    rows = [line for line in MD.splitlines() if line.startswith("| 數字一致率")]
    assert len(rows) == 3 and all(r.startswith(f"| {report.NUMBER_CONSISTENCY_NAME} |") for r in rows)


def test_ac8_r_nc_5_7_no_sentence_says_it_covers_text_departure_or_arrival():
    for sentence in _sentences(MD) + _sentences(JSON):
        if "數字一致率" in sentence or "這個指標" in sentence:
            if any(word in sentence for word in ("說明文字", "出發", "抵達")):
                assert "不" in sentence or "沒有" in sentence, sentence
    for sentence in _sentences(MD):
        if "抵達時間的準確度" in sentence:
            assert "不是抵達時間的準確度" in sentence


def test_ac8_r_nc_5_7_the_cells_show_counts_and_the_two_extra_counts():
    row = next(line for line in MD.splitlines() if line.startswith(f"| {report.NUMBER_CONSISTENCY_NAME}"))
    cells = [c.strip() for c in row.strip("|").split("|")]
    assert cells[1] == "5/7；另列：Oracle 沒有值 0、答案沒有值 1"
    assert cells[2] == "4/5；另列：Oracle 沒有值 1、答案沒有值 1"
    assert cells[3] == "0/0（不適用）；另列：Oracle 沒有值 0、答案沒有值 6"


# ================================================================ cells: counts, not applicable, evidence limited
def _main_rows():
    lines = MD.splitlines()
    start = lines.index(f"## {DOC['tables']['main']['title']}")
    end = lines.index(f"## {DOC['tables']['all']['title']}")
    return {line.split("|")[1].strip(): [c.strip() for c in line.strip("|").split("|")][1:4]
            for line in lines[start:end] if line.startswith("| ") and not line.startswith("| 指標")
            and not line.startswith("| ---")}


def test_the_main_table_cells_are_the_hand_worked_counts():
    rows = _main_rows()
    assert rows["Valid Plan Yield（有效計畫產出率）"] == ["3/7；FEASIBLE 0、CONDITIONAL 3", "3/7；FEASIBLE 0、CONDITIONAL 3",
                                                     "5/7；FEASIBLE 0、CONDITIONAL 5"]
    assert rows["Correct Infeasibility / Refusal Rate（不可行情境正確拒答率）"] == ["0/3（證據有限）", "2/3（證據有限）",
                                                                         "3/3（證據有限）"]
    assert rows["Over-refusal Rate（可行情境過度拒答率）"] == ["1/7", "1/7", "0/7"]
    assert rows["Oracle 違規率"] == ["5/8", "4/7", "1/6"]
    assert rows["UNKNOWN 處理正確率"] == ["1/2（證據有限）", "1/2（證據有限）", "2/2（證據有限）"]
    assert rows["抵達終點時間誤差"] == ["不適用"] * 3
    assert rows["輸出狀態分布"][2].startswith("FEASIBLE 0、CONDITIONAL 6、拒答 3（其中 model_refusal 0）、no_answer 1（")
    assert "clarification 1" in rows["輸出狀態分布"][2] and rows["輸出狀態分布"][2].endswith("N = 10")


def test_no_metric_cell_is_a_percentage():
    for line in MD.splitlines():
        if line.startswith("| "):
            assert "%" not in line, line


def test_a_metric_without_plans_shows_not_applicable_not_zero_percent():
    sim_rows = [line for line in MD.splitlines() if line.startswith("| Oracle 違規率")]
    assert "0/0（不適用）" in sim_rows[2]


def test_the_h2_section_is_under_the_main_table_only():
    assert MD.count("H2 判讀（只以本表）") == 1
    assert f"**H2 判讀（只以本表）：{metrics.H2_SUPPORTED}**" in MD
    main_at = MD.index(DOC["tables"]["main"]["title"])
    all_at = MD.index(DOC["tables"]["all"]["title"])
    assert main_at < MD.index("H2 判讀") < all_at


def test_over_refusal_is_listed_with_no_judgement():
    assert report.OVER_REFUSAL_NOTE in MD
    assert "over_refusal_rate" in DOC["h2"] and set(DOC["h2"]["over_refusal_rate"]["A1"]) == {"numerator", "denominator"}


def test_the_run_section_writes_planned_and_completed_counts():
    stopped = report.document(tm.compute(tm._stopped_after(5), stop_reason="budget"))
    md = report.markdown(stopped)
    assert "原訂：N_total 12、N_weather_real 10、N_weather_sim 2" in md
    assert "三組都跑完：N_total 5、N_weather_real 5、N_weather_sim 0" in md
    assert report.CRITERION2_TEXT[metrics.CRITERION2_NOT_MET] in md
    assert report.STOP_REASON_TEXT["budget"] in md
    assert "Q06、Q07" in md


def test_the_sensitivity_section_lists_the_rows_not_included():
    frozen = tm._sensitivity_frozen()
    doc = report.document(metrics.compute(frozen, tm.ALL_ANSWERS, tm.manifest_for(frozen), tm.MANIFEST_SHA))
    md = report.markdown(doc)
    assert "| 真實預報 | 2 | 1 | 1 |" in md
    assert "| 模擬預報（Simulated Weather Scenario） | 2 | 0 | 0 |" in md
    assert "未納入的題數：1：Q10（real；scheme_b_time_variant）" in md


# ================================================================ wording (E-7; H-3)
def test_wording_p90_and_percentiles_only_in_the_negation():
    for text in (MD, JSON):
        for sentence in _sentences(text):
            if "P90" in sentence or "百分位" in sentence:
                assert "不稱為" in sentence, sentence


def test_wording_the_rain_rule_is_never_an_official_warning():
    for sentence in _sentences(MD):
        if "警特報" in sentence:
            assert "不是官方警特報" in sentence, sentence


def test_wording_no_google_maps_claim_and_no_validated_setting():
    for sentence in _sentences(MD):
        if "Google Maps" in sentence:
            assert "不和" in sentence and "不宣稱" in sentence
        assert "已驗證" not in sentence and "驗證過" not in sentence
        if "完全獨立" in sentence:
            assert "不寫成" in sentence
    assert "沒有驗證" in report.STATEMENTS["AP2-9-settings"]
    assert "60 秒" in report.STATEMENTS["AP2-9-settings"] and "門檻 5 題" in report.STATEMENTS["AP2-9-settings"]


def test_no_answer_text_question_text_or_coordinate_is_in_the_outputs():
    for text in (MD, JSON):
        assert "EXPL-SENTINEL" not in text
        for q in tm.FROZEN.questions:
            assert q["text"] not in text and q["route_text"] not in text
        assert not re.search(r"\b(lat|lon|lng|latitude|longitude|polyline)\b", text)


# ================================================================ AC (10) determinism
def test_ac10_the_same_inputs_give_the_same_bytes(tmp_path):
    first = report.document(tm.compute())
    second = report.document(tm.compute())
    assert report.json_text(first) == report.json_text(second) == JSON
    assert report.markdown(first) == report.markdown(second) == MD
    a = report.write_report(first, tmp_path / "a.json", tmp_path / "a.md")
    b = report.write_report(second, tmp_path / "b.json", tmp_path / "b.md")
    assert a == b
    assert (tmp_path / "a.json").read_bytes() == (tmp_path / "b.json").read_bytes()
    assert (tmp_path / "a.md").read_bytes() == (tmp_path / "b.md").read_bytes()


def test_ac10_the_outputs_are_lf_utf8_and_the_json_round_trips(tmp_path):
    report.write_report(DOC, tmp_path / "r.json", tmp_path / "r.md")
    for name in ("r.json", "r.md"):
        data = (tmp_path / name).read_bytes()
        assert b"\r" not in data and data.endswith(b"\n")
        data.decode("utf-8")
    assert json.loads((tmp_path / "r.json").read_text(encoding="utf-8")) == json.loads(JSON)


# ================================================================ AC (11) Pilot
def test_ac11_every_pilot_title_says_pilot_and_synthetic():
    assert PILOT_DOC["labels"] == ["SYNTHETIC — not an E2 result", "PILOT — not an E2 result"]
    assert PILOT_MD.splitlines()[0] == f"# {PILOT_DOC['title']}"
    assert "PILOT — not an E2 result" in PILOT_DOC["title"] and "SYNTHETIC — not an E2 result" in PILOT_DOC["title"]
    assert json.loads(PILOT_JSON)["title"] == PILOT_DOC["title"]
    assert report.PILOT_NOTE in PILOT_MD


def test_ac11_a_pilot_has_no_h2_conclusion_and_no_h2_judgement_column():
    assert PILOT_DOC["h2"] is None and json.loads(PILOT_JSON)["h2"] is None
    for conclusion in metrics.H2_CONCLUSIONS:
        assert conclusion not in PILOT_MD and conclusion not in PILOT_JSON
    assert "H2 判讀" not in PILOT_MD
    assert report.CRITERION2_TEXT[metrics.CRITERION2_NOT_APPLICABLE] in PILOT_MD


def test_ac11_a_formal_output_does_not_carry_the_pilot_label():
    assert "PILOT" not in MD and "PILOT" not in JSON


# ================================================================ write once
def test_write_report_writes_both_files_once(tmp_path):
    digests = report.write_report(DOC, tmp_path / "r.json", tmp_path / "r.md")
    assert set(digests) == {"json", "markdown"}
    assert (tmp_path / "r.json").read_text(encoding="utf-8") == JSON
    assert (tmp_path / "r.md").read_text(encoding="utf-8") == MD


@pytest.mark.parametrize("existing", ["r.json", "r.md"])
def test_an_existing_target_is_an_error_and_nothing_is_written(tmp_path, existing):
    (tmp_path / existing).write_bytes(b"before")
    with pytest.raises(FileExistsError):
        report.write_report(DOC, tmp_path / "r.json", tmp_path / "r.md")
    assert (tmp_path / existing).read_bytes() == b"before"
    assert sorted(p.name for p in tmp_path.iterdir()) == [existing]


def test_the_same_path_twice_is_refused(tmp_path):
    with pytest.raises(report.ReportPathError):
        report.write_report(DOC, tmp_path / "r.out", tmp_path / "r.out")
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("which", ["json", "markdown"])
@pytest.mark.parametrize("inner", ["r.out", "sub/r.out"])
def test_a_path_inside_the_e2_freeze_directory_is_refused_before_writing(tmp_path, which, inner):
    inside = report.FREEZE_DIRECTORY.joinpath(*inner.split("/"))
    paths = {"json": tmp_path / "r.json", "markdown": tmp_path / "r.md"}
    paths[which] = inside
    with pytest.raises(report.ReportPathError):
        report.write_report(DOC, paths["json"], paths["markdown"])
    assert list(tmp_path.iterdir()) == []
    assert not inside.exists()


def test_the_freeze_directory_is_experiments_e2_freeze():
    assert report.FREEZE_DIRECTORY == (tm.ROOT / "experiments" / "e2" / "freeze").resolve()
