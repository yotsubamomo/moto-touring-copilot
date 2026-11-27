# Independent Audit Record — W-PLN-LIVE-PREP（R2 scoped closure review, cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ acceptor D-12（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` §5，子額度 US$3.00）→ Lightweight contract `docs/governance/records/decisions/decision-20261128-w-pln-live.md` §3（範圍 (1)–(5)、AC(1)–(7)、排除、可修改檔案、H-1／H-3）、§5、§6、§11（`CL-LIVE-1`、`CL-LIVE-2`，commit `d8a3fb7`）→ SPEC-PLN（`derivation-spec-pln.md`、`decision-20261121-spec-pln-phase-acceptance.md`：LM-1、OBS-ALT-4、OBS-ALT-5、R-37-LIVE-1、`SpendAuthorization`） |
| 受審 Subject | Worktree detached HEAD `c1e168c`；BASE `3e69ce7`；修正受審 commit `23d3c47`（僅 `experiments/pln_live/live_check.py` 與 `tests/test_pln_live.py`，+113／−2）；worklog commit `d2eba5c`（僅新增 `docs/governance/records/worklog/20261128-pln-live-prep.md` §11）；R1 原受審 commit `c0baf9d`。其他交錯 commits（SRC-1 #55 worklog `3e69ce7`、SRC-3 #57 與 run record commits）不屬本審查範圍 |
| Audit 種類 | **W-PLN-LIVE-PREP R2 scoped closure review, cycle 1**（治理 §4.3–§4.4；非重新全面審查） |
| 先前 R1 紀錄 | `docs/governance/records/audit/20261128-pln-live-prep-c1-r1.md`（Verdict: PASS；1 項非阻斷 finding `R1-PREP-01`（Medium）：`record["clarification"]` 缺少實際套用的預設回覆字串，未完全滿足 `CL-LIVE-2`；Orchestrator 決定於付費 RUN 之前修正並執行 scoped R2） |
| 高風險類別 | **H-1**（付費呼叫額度控制、金鑰讀取）、**H-3**（技術檢查之陳述） |
| 角色 | `primary_reviewer`（agy） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` §6 事件 118 |
| 日期 | 2026-11-28 |

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查以全新 agy conversation（`--new-project`）啟動，未承繼 Executor、R1 或派工者對話；先重讀 R1 紀錄與契約，再自行檢視 `git diff 3e69ce7..23d3c47`、原始碼、測試並執行獨立突變驗證，不以 Executor worklog 結論代替證據。
2. **Verifiable binding**：agy 自 Bindings m8（run record 事件 30）起為 preferred `primary_reviewer`（O-7）。本次派工（事件 118）之 session-level binding 證據與存取紀錄由派工者於本 session 回傳後依 Bindings §3.3 (3) 核對並寫入 run record；**本審查者記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：於專用 git worktree 內自行執行 git 檢查、讀檔、目標 pytest 與獨立突變腳本。Worktree 不含 `data/` 與 `.env`；未存取 worktree 以外之 repo 路徑或憑證，未連線網路或 GitHub，未呼叫任何真實 API。
4. **Self-written record**：本 audit record 由本審查者直接寫入 `docs/governance/records/audit/20261128-pln-live-prep-c1-r2.md`，未修改或新增 worktree 內任何其他檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 103、113、115、118 與 worklog §2／§11，為 `gov-executor`（`claude-opus-5-5`／`high`，agentId `a9e058794059d3ab2`）；R1 階段之 binding 已於事件 113 核對符合，本次 correction 階段之 binding 由派工者於本派工後核對，不在本審查範圍內。
- **Primary Independent Reviewer**：agy，**Gemini 4 Neon (Medium)**（本次派工事件 118 之 binding 證據待派工者依 Bindings §3.3 (3) 核對，本審查者未自行驗證）。
- **Model diversity 聲明**：在派工者完成本次派工（事件 118）與 correction 階段之 binding 核對前，本審查者不自行宣告已確立之 model diversity（**no model diversity claim**）。

## 2. 審查範圍與執行之檢查

所有 pytest 皆於前景逐一執行，並加上 `-p no:cacheprovider --basetemp=<agy scratch 暫存目錄>` 以避開 agy sandbox 對 `.venv/tmp` 的 `PermissionError`。因先前 agy session 執行完整 pytest 套件會於 sandbox 停住（Run 6 事件 35、Run 7 事件 23），本審查者依派工指示**未執行完整套件（NOT RUN）**，完整套件結果由派工者另行於 run record 提供。

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| Commit 與 diff 範圍隔離 | `git rev-parse HEAD`、`git show --name-only 23d3c47`、`git show --name-only d2eba5c`、`git diff --stat 3e69ce7..23d3c47`、`git diff 3e69ce7..23d3c47` | **PASS**：HEAD 為 `c1e168c`；`23d3c47` 僅修改 `experiments/pln_live/live_check.py`（+21／−1）與 `tests/test_pln_live.py`（+92／−1）；`d2eba5c` 僅修改 `docs/governance/records/worklog/20261128-pln-live-prep.md`（新增 §11） |
| 未觸及檔案檢查（自 R1 起） | `git diff --name-only c0baf9d..c1e168c -- src/moto_copilot/planner/llm/ experiments/e2/ app/ tests/test_llm_transport_baseexception.py` | **PASS**：輸出空（0 檔變更） |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_q tests/test_pln_live.py` | **PASS**：`50 passed in 97.10s (0:01:37)` |
| 目標測試（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_rxx tests/test_pln_live.py` | **PASS**：`50 passed in 93.64s (0:01:33)`（無 xfail／skip） |
| xfail／skip 標記掃描 | `Select-String -Path tests/test_pln_live.py -Pattern "xfail\|skip"` | **PASS**：0 筆命中 |
| 金鑰樣式掃描 | `Select-String -Path experiments/pln_live/live_check.py,tests/test_pln_live.py -Pattern "sk-ant-"` | **PASS**：僅出現於 `tests/test_pln_live.py:47` 與 `:366` 之合成假金鑰字串 |
| `prompts.py` SHA-256 核對 | Python `hashlib.sha256` 讀取兩份 `prompts.py` | **PASS**：`src/moto_copilot/planner/llm/prompts.py` = `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`；`experiments/e2/prompts.py` = `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（與 R1 完全一致） |
| FM-6 完整性核對 | Python 呼叫 `code_fingerprint(Path('.'))` 與 `manifest_violations(fm)` 對照 `experiments/freeze/FM-20261120-01.json` | **PASS**：`FM-6 match: True`（16 個檔完全相符）、`FM-6 violations: []` |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **PASS**：`0` |
| 獨立 CL-LIVE-1 等價與目標突變驗證 | 於 agy scratch 執行獨立腳本 `r2_verify.py`：(a) 17 個案例有無 `_StepRecorder` 之請求、結果與帳本等價核對；(b) 未修改副本基準通過；(c) 於暫存副本植入 4 項突變：移除 `applied_answers`、互換送出字串、互換 DM-4 來源、改記未實際送出之 `PRESET_ANSWERS` 清單 | **PASS**：CL-LIVE-1 等價 `17/17 PASS`；未修改副本基準 `PASS`；4 項獨立突變 **4/4 全部被抓到（CAUGHT）** |

## 3. R2 範圍逐項核對（(i)–(v)）

### (i) `R1-PREP-01` 已解決（`CL-LIVE-2`）— **PASS（CLOSED）**

- **實作證據**：
  - `experiments/pln_live/live_check.py:119-125` 定義 `PRESET_SOURCES`，將三個會進入追問之案例對應至 DM-4 來源：`round-trip-break-direction` → `"DM-4 (3)"`、`one-round-several-questions` → `"DM-4 (4)"`、`break-blocked` → `"DM-4 (13)"`，鍵集合與 `PRESET_ANSWERS`（`:109-113`）完全一致，且文字僅取自已追蹤之 DM-4 來源（`tests/test_app_e2e.py:78-97`、`docs/governance/records/decisions/derivation-spec-app.md:130`），無額外編寫。
  - `experiments/pln_live/live_check.py:349-355` 實作 `applied_answers(case_id, answers)`：當 `answers` 為 `None` 或 `{}` 時回傳 `[]`；否則依 `sorted(answers)` 逐題輸出 `{"question": number, "answer": answers[number], "source": PRESET_SOURCES[case_id]}`。
  - `experiments/pln_live/live_check.py:371-381` 於 `run_case` 中將同一份 `answers` 傳入 `applied_answers(case.case_id, answers)` 記入 `record["clarification"]["applied_answers"]`，並於 `answers is not None` 時將該份 `answers` 原樣交給 `planner_run.continue_plan(outcome.pending, answers, ctx)`。
- **邊界與重排行為**：
  - 無作答案例（`break-blocked` 的 `answers == {}`，或無預設回覆／必答題未匹配而 `answers is None`）均記錄 `"applied_answers": []`。
  - 當模型提出不同子集或重排順序之問題時，`applied_answers` 取自實際送出之 `answers` dict，而非 `PRESET_ANSWERS` 原始序列。
  - 以上皆由 `tests/test_pln_live.py:405-420,628-645,696-715` 與本審查者獨立腳本 `r2_verify.py`（攔截 `continue_plan` 實收參數並驗證重排／子集問題與 4 項突變）證實。

### (ii) 修正範圍隔離，未觸及受保護行為 — **PASS**

- `git show --name-only 23d3c47` 與 `git diff 3e69ce7..23d3c47` 確認本次修正僅改動 `experiments/pln_live/live_check.py`（模組說明 1 處、`__all__` 加 `"PRESET_SOURCES"`、`PRESET_SOURCES` 常數、`applied_answers()` 函式與 `record["clarification"]` 補入 `"applied_answers"`）及 `tests/test_pln_live.py`（測試與 4 項新突變）。
- `git diff --name-only c0baf9d..c1e168c -- src/moto_copilot/planner/llm/ experiments/e2/ app/ tests/test_llm_transport_baseexception.py` 回傳 0 檔；請求參數、帳本、`SpendAuthorization`、`.env` 讀取、輸出路徑檢查與兩份 transport 均未改動。

### (iii) `CL-LIVE-1` 等價性維持 — **PASS**

- `_StepRecorder`（`live_check.py:282-310`）與 `run_case` 呼叫流程未變；新增之 `tests/test_pln_live.py:717-741`（`test_cl_live_1_the_recorder_changes_no_request_no_result_and_no_ledger_total`）及本審查者獨立腳本 `r2_verify.py` 均確認 17/17 案例有無 `_StepRecorder` 時，送出之 `messages.create` 請求清單、`start_plan`／`continue_plan` 結果與帳本總計完全一致。

### (iv) R1 已接受之 H-1 檢查無回歸 — **PASS**

- 修正未觸及任何 H-1 路徑（單一 `SpendAuthorization`、US$2.40 上限、`--authorization-ref`、`.env` 讀取與金鑰不外洩、LM-1 五鍵參數）。
- `tests/test_pln_live.py` 全數 50 項測試（含全部既有 H-1 檢查、AST 檢查與 22/22 突變，包含 18 項既有 H-1 突變與 4 項新增 `applied_answers` 突變）兩輪（`-q` 與 `-q -rxX`）全數通過。

### (v) 兩份 `prompts.py` 雜湊與 FM-6 不變 — **PASS**

- `src/moto_copilot/planner/llm/prompts.py`：`de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（不變）。
- `experiments/e2/prompts.py`：`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（不變）。
- FM-6（`experiments/freeze/FM-20261120-01.json`）：16 個檔 `code_fingerprint` 完全一致，`manifest_violations` 為 `[]`。

## 4. Findings

- **既有 R1 Finding 追蹤**：
  - `R1-PREP-01`（Medium，non-blocking）：**CLOSED**（已由 commit `23d3c47` 完整解決，見第 3 節 (i)）。
- **新增 Findings**：**無**（0 blocking、0 non-blocking）。

## 5. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次派工（事件 118）之 agy session-level binding 與存取紀錄 | 依 Bindings §3.3 (3)，由派工者於本 session 回傳後核對並記入 run record | Orchestrator（dispatcher） |
| W-PLN-LIVE-PREP Executor 本次 correction（事件 115／118）之 binding 核對 | 由派工者於 run record 另行記錄，不在本審查範圍 | Orchestrator（dispatcher） |
| 完整 pytest 套件（`python -m pytest -q`） | 依派工工具說明，agy sandbox 跑完整套件曾停住（Run 6 事件 35、Run 7 事件 23）；本審查者僅於前景執行目標測試檔 `tests/test_pln_live.py`（50 passed ×2），完整套件結果由派工者另行於 run record 提供 | Orchestrator（dispatcher） |
| 真實 Anthropic API 回應、實際帳單與估計誤差、真實 `.env` 金鑰 | W-PLN-LIVE-PREP 契約 §3 排除任何真實 API 呼叫與連網；worktree 無 `.env` | acceptor（RB-3、RB-4；於 W-PLN-LIVE-RUN 階段） |

Verdict: PASS
