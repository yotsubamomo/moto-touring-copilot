"""E2 public result tables (SPEC-E2 v1 AP2-9 with CL-E2-2, CL-E2-3, CL-E2-5 and CL-E2-12; E2-5).

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.6, the Ticket in
section 6.5 and the clarifications in section 14); the accepted analysis plan is
`experiments/e2/ANALYSIS_PLAN.md` (`E2-AP-v1`). The disclosure texts NC-D1 to NC-D6, D-A3-1 and
VP-D1 are transcribed from `decision-20261127-e2-number-consistency-qda.md` (section 3.3) and
`decision-20261127-e2-obs-nc-qda.md` (sections 2 and 4); RT-D1 (CL-E2-15) from
`decision-20261127-e2-aq-answers-qda.md` (section 2 (1)).

What it provides:

- `document`: the public result document (a JSON-ready dict) from a `metrics.compute` result:
  the title with its labels, the identification of AP2-9, the run counts, the three tables with
  their notes beside the metrics (VP-D1 beside Valid Plan Yield and the Oracle violation rate;
  NC-D1 to NC-D6 and D-A3-1 beside the number consistency rate; RT-D1 beside the arrival end time
  error), the sensitivity analysis with
  its disclosures, the H2 reading (none for a Pilot) and every AP2-9 statement.
- `json_text` and `markdown`: the two renderings. Both are deterministic: the same result gives
  the same bytes (sorted keys, fixed order, no clock).
- `write_report`: write both files once, at paths the caller gives (`write_text_once`: an existing
  file is an error and keeps its bytes; nothing is written when either path exists). A path inside
  `experiments/e2/freeze/` is refused before anything is written: that directory holds only the
  formal E2 freeze manifests (EM-1).

Labels (AP2-9, CL-E2-12): every output made from synthetic data has "SYNTHETIC — not an E2 result"
in its title, every Pilot output "PILOT — not an E2 result" (both when both apply). A Pilot output
has no H2 reading.

Wording (root `CLAUDE.md`; SPEC-E2 section 6.0 E-7): the conservative estimate is never called a
P90 or any percentile; the rule 3 PoP >= 70% threshold is not an official weather warning; no
claim that personal pace beats Google Maps; the heuristic settings (the evidence threshold of 5,
the 60 second tolerance, the 10 model calls of A2) are written as unvalidated settings; the Oracle
is not "fully independent" (OR-9).

The documents hold counts, question ids and fixed texts only: no answer's `explanation`, no
question text, no coordinate, no file path. Imports: the standard library, `metrics.py` (whose
closure is the standard library, `moto_copilot.contracts` and the E2 modules `oracle.py`,
`bank.py`, `manifest.py`) and `moto_copilot.contracts.freeze_manifest` for `write_text_once`; no
product module and no `anthropic`. No network, no environment variable, no log.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import metrics  # experiments/e2/metrics.py (E2-5)
from moto_copilot.contracts.freeze_manifest import write_text_once

if Path(getattr(metrics, "__file__", "")).resolve() != Path(__file__).resolve().with_name("metrics.py"):
    # `experiments/e1_lite/metrics.py` has the same module name; fail closed rather than read it.
    raise ImportError("the module named metrics is not experiments/e2/metrics.py")

FORMAT = "moto-e2-report/1"
SYNTHETIC_LABEL = "SYNTHETIC — not an E2 result"
PILOT_LABEL = "PILOT — not an E2 result"
SIMULATED_WEATHER_LABEL = "Simulated Weather Scenario"
NUMBER_CONSISTENCY_NAME = "數字一致率（v1：民用暮光終）"   # CL-E2-2 NC-7: the only name of the metric
FREEZE_DIRECTORY = Path(__file__).resolve().parent / "freeze"

METRIC_NAMES = {
    "valid_plan_yield": "Valid Plan Yield（有效計畫產出率）",
    "correct_refusal_rate": "Correct Infeasibility / Refusal Rate（不可行情境正確拒答率）",
    "over_refusal_rate": "Over-refusal Rate（可行情境過度拒答率）",
    "oracle_violation_rate": "Oracle 違規率",
    "status_distribution": "輸出狀態分布",
    "unknown_handling_rate": "UNKNOWN 處理正確率",
    "number_consistency_rate": NUMBER_CONSISTENCY_NAME,
    "arrival_end_error": "抵達終點時間誤差",
}
TABLE_TITLES = {
    "main": "主要結果表（預報沒有經過人工修改的題目；N = N_weather_real；H2 只以本表判讀）",
    "all": "全部題目表（N = N_total；不用來改變 H2 的結論）",
    "simulated": f"模擬預報題表（{SIMULATED_WEATHER_LABEL}；N = N_weather_sim；不用來改變 H2 的結論）",
}
STOP_REASON_TEXT = {
    None: "沒有停止（全部題目都由三組跑完）",
    "budget": "預算（下一次呼叫會超過授權的上限）",
    "api_error": "基礎設施的失敗（api_error）",
    "unexpected_stop": "基礎設施的失敗（unexpected_stop）",
    "model_mismatch": "基礎設施的失敗（model_mismatch）",
    "not_configured": "基礎設施的失敗（not_configured）",
    "frozen_defect": "凍結的缺陷（RN-5 或 EA-3）",
}
CRITERION2_TEXT = {
    metrics.CRITERION2_NOT_MET: "未達成：三組都跑完的題目少於 12 題（AP2-8；不事後降低標準，P-10）",
    metrics.CRITERION2_NOT_JUDGED: "完成的題數不少於 12 題；驗收標準 2 的其他條件（跑完全部題目、留存每次執行）不由本報告判定",
    metrics.CRITERION2_NOT_APPLICABLE: "不適用：Pilot 的 3 題不屬於正式的 12–15 題",
}

# --- the disclosures (verbatim where a ruling fixes the words) ---------------------------------
VP_D1 = ("模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。"
         "A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。"
         "因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，"
         "不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。")
NC_DISCLOSURES = {
    "NC-D1": "數字一致率在 E2 v1 只對照一個數值：提出計畫的答案中的民用暮光終（`civil_dusk_at`），對照凍結資料檔的民用暮光終。",
    "NC-D2": ("說明文字中的數字、出發時間與抵達時間的數值都不在這個指標內。它們是否正確，在 E2 v1 沒有被任何指標評估；"
              "出發與抵達時間只受 Oracle 事實 OF-2～OF-4 的限制檢查，而這些檢查用的是答案自己寫的時間。"
              "A1 沒有工具輸出，它在說明文字與抵達時間中寫出的數值因此沒有被評估。"),
    "NC-D3": ("抵達時間沒有可以對照的 Oracle 值：它取決於計畫排入的休息與加油停留，而共同輸出格式沒有記錄休息；"
              "模擬情境中的時間不是實測值，這個指標不是抵達時間的準確度，也不是真實行程的結果。"
              "說明文字沒有經過驗證的數字抽取與對應方法，所以不讀。"),
    "NC-D4": ("A3 的數值欄位由程式填入，不由語言模型填寫；A1、A2 的由語言模型寫出，A2 依工具輸出，A1 沒有工具。"
              "各組在這個指標上的差距包含這項流程差異，不歸因於 Validator，和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。"
              "固定模板只影響說明文字，這個指標不讀說明文字。"),
    "NC-D5": "A2、A3 的工具與 Oracle 讀的是同一份凍結資料。這個指標量的是答案有沒有照實寫出該值，不是暮光終資料本身對不對（OR-9）。",
    "NC-D6": ("相差不到 60 秒不計為不一致，用來容納分鐘精度的捨入；這是 MVP 的設定，沒有驗證。"
              "Oracle 沒有暮光終而答案給了值的題數另列，不計入分母，見 UNKNOWN 處理正確率與 Oracle 違規率。"),
}
D_A3_1 = ("A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；"
          "這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。")
RT_D1 = ("E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。"
         "真實行程的時間準確度不在 E2 的結論內。")
"""CL-E2-15 (1): the AP2-9 disclosure for the acceptor's decision D-6 (verbatim)."""
OVER_REFUSAL_NOTE = "Over-refusal Rate「沒有明顯升高」沒有事前定的門檻，只列題數，不作判定。"
ARRIVAL_NOTE = "不適用：只計時間定義相容的真實行程題，E2 v1 沒有真實行程題（AP2-5）。模擬情境中的時間不是實測值，不當成真實騎乘結果報告。"
NO_ANSWER_NOTE = ("no_answer 不是提出計畫，也不是拒答：不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，"
                  "在輸出狀態分布另列它與它的子類（EA-2）。")
UNKNOWN_NOTE = ("資料缺失題＝標準答案的 missing_items 不是空集合的題目；一個答案正確，當且僅當每個缺失項目都在 unknown_items、"
                "對應規則的結果是 UNKNOWN 或 null，而且缺暮光終時 civil_dusk_at 是 null（AP2-3）。")
SENSITIVITY_NOTES = {
    "S-1": "這是方案 A 與方案 B 的敏感度分析，不稱為 Over-refusal Rate，也不推論額外的拒絕是否不合理（AP2-6）。",
    "S-2": ("模擬預報的題目是刻意設計成方案 A 與方案 B 結果不同的，所以模擬預報那一列不代表方案 A 在實際預報下多拒絕多少；"
            "有參考價值的是真實預報那一列。"),
    "S-3": ("跨時段題沒有出題（DD-E2-2），所以沒有納入；方案 B 的範圍不是時間不變的來回題記為未納入（CL-E2-10 (ii)），"
            "不計入兩個數與分母，題數與原因另列。"),
    "S-4": "兩個數由 Oracle 從凍結的檔案算出（oracle.sensitivity_rows，CL-E2-14），與任何一組的執行結果無關。",
}
STATEMENTS = {
    "AP2-9-flow": ("A2 與 A3 的整體流程差異：A3 相對於 A2 增加的是驗證輔助的確定性決策流程（確定性的候選評估、規則判定與排序），"
                   "兩組的差距不全部歸因於 Validator。CR-01 的三項：(1) 規劃之前先做路線解析；E2 的三組都不從行程描述解析路線，"
                   "路線由題目的路線代號給定，有工具的組別讀同一份凍結的路線。(2) 候選全數評估，不分批。"
                   "(3) 說明以固定模板優先；A3 的輸出是固定模板加上通過規則 5 的補充說明，A2 的輸出由語言模型撰寫，"
                   "不經固定模板，也不經規則 5 的最終檢查。GR-3：三組在 system prompt 的同一個位置收到同一段任務說明；"
                   "A3 的產品提示不改，E2 以包裝 transport 的方式接上，A3 的三個步驟都收到它。"
                   "GR-4：A3 的工具輸出由主程式以凍結資料注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈；"
                   "A2 以 E2 的工具 transport 呼叫 T1～T6，沒有確定性的驗證與排序；A1 沒有工具。"
                   "知識庫（G-KB）不存在時，A2 沒有知識庫工具，A3 的說明沒有出處。"),
    "AP2-9-simulated": (f"模擬預報題標示為「{SIMULATED_WEATHER_LABEL}」，和真實預報的題目分開報告；模擬預報不是氣象署的預報，"
                        "這些題目的結果不是真實預報下的結果。H2 只以主要結果表判讀，全部題目表與模擬預報題表不用來改變 H2 的結論。"),
    "AP2-9-closure": "封路與管制題使用模擬事件；報告不寫成系統偵測到真實封路。",
    "AP2-9-routes": "E2 只驗證一組凍結的路線；任意路線與自由文字的路線解析不在 E2 的結論內。",
    "AP2-9-period": ("跨預報時段的對齊沒有驗證（DD-E2-2：時間相依的 Oracle 不實作，跨時段題不出題）。"
                     "沒有測到的規則 3 情形：去程有提醒而規則 3 為 PASS；真實預報中沒有時，單向行程的規則 3 FAIL。"),
    "AP2-9-rule3": "規則 3 是專題自訂的策略；降雨機率 ≥70% 不是官方警特報。",
    "AP2-9-safe": "保守估計（ETA_safe）不稱為 P90，也不稱為任何百分位數。",
    "AP2-9-oracle": ("Oracle 獨立的只有程式碼：路線目錄的路段長度與類別、Profile 與凍結資料是與 production 共用的輸入，"
                     "所以不寫成「完全獨立」（OR-9）。Oracle 套用同一個策略的定義（規則 1–4 與規則 3 的範圍與門檻），"
                     "檢查計畫有沒有遵守策略，不是策略本身對不對。Oracle 比規則 2 寬：加油站的營業時間是否涵蓋抵達時段不在 OF-5（OR-2）。"),
    "AP2-9-settings": ("「證據有限」的門檻 5 題、數字一致率的 60 秒、A2 每題最多 10 次模型呼叫，都是事前寫定的設定，沒有驗證。"),
    "AP2-9-counts": ("分子與分母都以題數呈現，以分數精確比較；分母為 0 的指標記「不適用」，不記為 0% 或 100%；"
                     "分母少於 5 題的指標標「證據有限」（AP2-7）。題數少，不作統計顯著性的宣稱。"),
    "AP2-9-gmaps": "E2 不和 Google Maps 或一般導航比較，也不宣稱個人配速比它們準。",
    "RT-D1": RT_D1,
    "AP2-8": ("同一題的三組（A1 → A2 → A3）都跑完才進下一題；因預算或 RN-6 停止時，三個 N 都只算三組都跑完的題目，"
              "停止時那一題已有的答案不計入。"),
}
SYNTHETIC_NOTE = "本報告以合成資料產生；其中的任何數字都不是 E2 的結果。"
PILOT_NOTE = "本報告是 Pilot 的輸出：Pilot 的 3 題不屬於正式的 12–15 題，結果不計入 E2，不產生 H2 的結論。"
H2_SYNTHETIC_NOTE = "以合成資料得到的 H2 判讀只用來檢查程式，不是 E2 的結果。"


class ReportPathError(ValueError):
    """An output path the report does not write to (nothing has been written)."""


# --- the document ------------------------------------------------------------------------------
def labels(head: Mapping) -> list[str]:
    """AP2-9 and CL-E2-12: the labels every title carries."""
    out = []
    if head["data_origin"] == "synthetic":
        out.append(SYNTHETIC_LABEL)
    if head["purpose"] == "pilot":
        out.append(PILOT_LABEL)
    return out


def title(head: Mapping) -> str:
    marks = labels(head)
    name = f"E2 結果表（{head['analysis_plan_id']}）"
    return f"{' ／ '.join(marks)}：{name}" if marks else name


def _table_notes() -> dict:
    return {
        "valid_plan_yield": {"VP-D1": VP_D1},
        "oracle_violation_rate": {"VP-D1": VP_D1},
        "number_consistency_rate": {**NC_DISCLOSURES, "D-A3-1": D_A3_1},
        "over_refusal_rate": {"OR-NOTE": OVER_REFUSAL_NOTE},
        "status_distribution": {"NA-NOTE": NO_ANSWER_NOTE},
        "unknown_handling_rate": {"UH-NOTE": UNKNOWN_NOTE},
        "arrival_end_error": {"AE-NOTE": ARRIVAL_NOTE, "RT-D1": RT_D1},
    }


def document(result: Mapping) -> dict:
    """The public result document of a `metrics.compute` result."""
    head = result["header"]
    pilot = head["purpose"] == "pilot"
    notes = []
    if head["data_origin"] == "synthetic":
        notes.append(SYNTHETIC_NOTE)
    if pilot:
        notes.append(PILOT_NOTE)
    tables = {}
    for name in metrics.TABLES:
        tables[name] = {**result["tables"][name], "title": TABLE_TITLES[name], "notes": _table_notes()}
    h2 = None
    if not pilot:
        h2 = {**result["h2"], "notes": [OVER_REFUSAL_NOTE, "數字一致率不是 H2 所用的指標（CL-E2-2 NC-6）。"]
              + ([H2_SYNTHETIC_NOTE] if head["data_origin"] == "synthetic" else [])}
    return {
        "format": FORMAT,
        "title": title(head),
        "labels": labels(head),
        "notes": notes,
        "source": {"e2_manifest": {"manifest_id": head["manifest_id"], "sha256": head["manifest_sha256"]},
                   "e1_manifest": {"manifest_id": head["e1_manifest_id"]},
                   "analysis_plan_id": head["analysis_plan_id"], "data_origin": head["data_origin"],
                   "purpose": head["purpose"]},
        "run": result["run"],
        "metric_names": METRIC_NAMES,
        "tables": tables,
        "sensitivity": {**result["sensitivity"], "notes": SENSITIVITY_NOTES},
        "h2": h2,
        "statements": STATEMENTS,
    }


def json_text(doc: Mapping) -> str:
    """The JSON rendering: sorted keys, two-space indent, final LF (deterministic)."""
    return json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


# --- Markdown ----------------------------------------------------------------------------------
def _cell(metric: Mapping) -> str:
    """A metric as counts: "k/n", with "（不適用）" for a zero denominator and "（證據有限）" for a
    denominator below 5. Never a percentage."""
    text = f"{metric['numerator']}/{metric['denominator']}"
    if not metric["applicable"]:
        return f"{text}（不適用）"
    if metric["evidence_limited"]:
        return f"{text}（證據有限）"
    return text


def _flag(metric: Mapping) -> str:
    if not metric["applicable"]:
        return "（不適用）"
    return "（證據有限）" if metric["evidence_limited"] else ""


def _metric_cell(name: str, m: Mapping) -> str:
    if name == "valid_plan_yield":
        split = m["by_plan_status"]
        return f"{_cell(m)}；FEASIBLE {split['FEASIBLE']}、CONDITIONAL {split['CONDITIONAL']}"
    if name == "status_distribution":
        kinds = "、".join(f"{k} {v}" for k, v in m["no_answer_kinds"].items())
        return (f"FEASIBLE {m['FEASIBLE']}、CONDITIONAL {m['CONDITIONAL']}、拒答 {m['refusal']}"
                f"（其中 model_refusal {m['refusal_model_refusal']}）、no_answer {m['no_answer']}（{kinds}）"
                f"；N = {m['denominator']}{_flag(m)}")
    if name == "number_consistency_rate":
        return f"{_cell(m)}；另列：Oracle 沒有值 {m['no_oracle_value']}、答案沒有值 {m['no_answer_value']}"
    if name == "arrival_end_error":
        return "不適用"
    return _cell(m)


def _escape(text: str) -> str:
    return text.replace("|", "\\|")


def _markdown_table(name: str, table: Mapping, out: list[str]) -> None:
    out.append(f"## {table['title']}")
    out.append("")
    ids = "、".join(table["question_ids"]) if table["question_ids"] else "（沒有題目）"
    out.append(f"題目：{ids}")
    out.append("")
    out.append(f"N = {table['n']}、N_F = {table['n_f']}、N_I = {table['n_i']}、資料缺失題 = {table['n_data_missing']}")
    out.append("")
    out.append("| 指標 | " + " | ".join(metrics.GROUPS) + " | 說明 |")
    out.append("| --- | " + " | ".join("---" for _ in metrics.GROUPS) + " | --- |")
    for metric in metrics.METRICS:
        cells = [_escape(_metric_cell(metric, table["groups"][g][metric])) for g in metrics.GROUPS]
        refs = "、".join(table["notes"].get(metric, {}))
        out.append(f"| {METRIC_NAMES[metric]} | " + " | ".join(cells) + f" | {refs} |")
    out.append("")
    out.append(f"VP-D1（Valid Plan Yield 與 Oracle 違規率）：{VP_D1}")
    out.append("")
    out.append(f"{NUMBER_CONSISTENCY_NAME}的揭露：")
    out.append("")
    for key, text in table["notes"]["number_consistency_rate"].items():
        out.append(f"- {key}：{text}")
    out.append("")
    for metric in ("over_refusal_rate", "status_distribution", "unknown_handling_rate", "arrival_end_error"):
        for key, text in table["notes"][metric].items():
            out.append(f"- {key}（{METRIC_NAMES[metric]}）：{text}")
    out.append("")


def markdown(doc: Mapping) -> str:
    """The Markdown rendering (deterministic; final LF)."""
    out = [f"# {doc['title']}", ""]
    for label in doc["labels"]:
        out.append(f"**{label}**")
        out.append("")
    for note in doc["notes"]:
        out.append(note)
        out.append("")
    src = doc["source"]
    out += ["## 來源（AP2-9）", "",
            f"- E2 凍結清單：`{src['e2_manifest']['manifest_id']}`，SHA-256 `{src['e2_manifest']['sha256']}`",
            f"- E1 凍結清單：`{src['e1_manifest']['manifest_id']}`",
            f"- 分析計畫：`{src['analysis_plan_id']}`；data_origin `{src['data_origin']}`；purpose `{src['purpose']}`", ""]
    run = doc["run"]
    planned, done = run["planned"], run["completed"]
    missing = "、".join(run["not_completed_question_ids"]) or "（沒有）"
    out += ["## 執行（AP2-8）", "",
            f"- 原訂：N_total {planned['n_total']}、N_weather_real {planned['n_weather_real']}、N_weather_sim {planned['n_weather_sim']}",
            f"- 三組都跑完：N_total {done['n_total']}、N_weather_real {done['n_weather_real']}、N_weather_sim {done['n_weather_sim']}",
            f"- 沒有完成而不計入的題目：{missing}",
            f"- 停止的原因：{STOP_REASON_TEXT[run['stop_reason']]}",
            f"- 驗收標準 2：{CRITERION2_TEXT[run['acceptance_criterion_2']]}",
            f"- {STATEMENTS['AP2-8']}", ""]
    for name in metrics.TABLES:
        table = doc["tables"][name]
        _markdown_table(name, table, out)
        if name == "main" and doc["h2"] is not None:
            h2 = doc["h2"]
            out.append(f"**H2 判讀（只以本表）：{h2['conclusion']}**")
            out.append("")
            for metric in metrics.H2_METRICS + ("over_refusal_rate",):
                values = "、".join(f"{g} {v['numerator']}/{v['denominator']}" for g, v in h2[metric].items())
                out.append(f"- {METRIC_NAMES[metric]}：{values}")
            if h2["limited_values"]:
                out.append(f"- 證據有限或不適用的值：{'、'.join(h2['limited_values'])}")
            for note in h2["notes"]:
                out.append(f"- {note}")
            out.append("")
    sens = doc["sensitivity"]
    out += ["## 方案 A 與方案 B 的敏感度分析（AP2-6）", "",
            "| 列 | 分母（納入的來回題數） | 額外的規則 3 FAIL | 因規則 3 的差異由可行轉為不可行 |",
            "| --- | --- | --- | --- |"]
    for origin, label in (("real", "真實預報"), ("simulated", f"模擬預報（{SIMULATED_WEATHER_LABEL}）")):
        row = sens[origin]
        out.append(f"| {label} | {row['denominator']} | {row['extra_rule3_fail']} | {row['feasible_to_infeasible']} |")
    out.append("")
    left = "、".join(f"{r['question_id']}（{r['weather_origin']}；{r['reason']}）" for r in sens["not_included_rows"])
    out.append(f"未納入的題數：{sens['not_included']}" + (f"：{left}" if left else ""))
    out.append("")
    for key, text in sens["notes"].items():
        out.append(f"- {key}：{text}")
    out.append("")
    out += ["## 說明與限制（AP2-9）", ""]
    for key, text in doc["statements"].items():
        if key != "AP2-8":
            out.append(f"- {text}")
    out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


# --- write once --------------------------------------------------------------------------------
def _inside(path: Path, directory: Path) -> bool:
    try:
        path.relative_to(directory)
    except ValueError:
        return False
    return True


def write_report(doc: Mapping, json_path, markdown_path) -> dict:
    """Write the JSON and the Markdown rendering once each, at the two paths the caller gives.
    Refused before anything is written: the same path twice, a path inside
    `experiments/e2/freeze/`, or a path that already exists (FileExistsError; its bytes stay as
    they were). Returns the SHA-256 of each written file."""
    paths = {"json": Path(json_path), "markdown": Path(markdown_path)}
    resolved = {k: p.resolve() for k, p in paths.items()}
    if resolved["json"] == resolved["markdown"]:
        raise ReportPathError("the JSON and the Markdown paths are the same")
    for kind, path in resolved.items():
        if _inside(path, FREEZE_DIRECTORY):
            raise ReportPathError(f"the {kind} path is inside experiments/e2/freeze/, which holds only freeze manifests")
    for kind, path in paths.items():
        if path.exists():
            raise FileExistsError(f"the {kind} report file already exists")
    texts = {"json": json_text(doc), "markdown": markdown(doc)}
    return {kind: write_text_once(paths[kind], texts[kind]) for kind in ("json", "markdown")}
