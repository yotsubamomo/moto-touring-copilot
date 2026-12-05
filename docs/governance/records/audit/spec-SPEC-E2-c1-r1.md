# Spec Integration Audit Record — SPEC-E2（R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §3、§4、§5、§6.0–§6.8、§7、§8、§9–§11、§14 CL-E2-1～CL-E2-24 與各 DA decision records）→ GitHub Issues #47–#54、#58 |
| Subject | detached HEAD `fa30069c27477ade3ea3c777b3aaac779aec5088`（worktree `agsiae2`）；BASE `a6af290`（Issues #47–#53 建立基線；#54 自 `7e96ab7`、#58 自 `047068b`） |
| Audit 種類 | **Spec Integration Audit of SPEC-E2（治理 §4.7），R1，cycle 1**（非 Ticket audit） |
| Role | `primary_reviewer`（agy，Bindings m8／m9 O-7） |
| Dispatch 參考 | `docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 139（DA 指示見事件 133） |

## 1. Independence 與 Model Diversity（Bindings 第 3.3、5 節）

### (a) Context independence 四項 properties

1. **Independent context**：本次為全新 agy conversation（以 `--new-project` 啟動），未繼承任何 Executor 或先前的對話；bounded pack 只提供契約、subject 與紀錄路徑，所有事實與測試結果均由本 Reviewer 在 worktree 內自行核對。
2. **Verifiable binding**：本次派工的 session 層級 binding 證據由派工者於回報後依 Bindings 第 3.3 節 (3) 核對並記入 Run 7 record（事件 139 之後）；**本 Reviewer 標記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：所有檔案讀取、git 查核、AST 檢查、突變測試與目標 pytest 均在本獨立 worktree 內自主執行（突變暫存檔與 pytest `--basetemp` 僅置於本 session 的 agy scratch 目錄）；未存取 `data/`、`.env` 或 worktree 以外之 repo 路徑，無網路或 GitHub 呼叫。
4. **Self-written record**：本紀錄由本 Reviewer 自行寫入 `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`，為 worktree 內唯一新增之檔案。

### (b) Model diversity

- **Executor（E2-1～E2-9）**：依 Run 7 record（`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 13、19、28、35、39、45、51、55、131 等）觀測為 `claude-opus-5-5`／`high`（派工者針對本次派工之整體核對不在本受審範圍內）。
- **Primary Independent Reviewer（本次 SIA）**：agy（Gemini 4 Neon (Medium)）；本派工之 binding 證據 **NOT VERIFIED by Reviewer（pending dispatcher，見 Run 7 record 事件 139 之後的紀錄）**。
- **Model diversity 結論**：因本次派工之 binding 證據尚未由派工者完成核對，**no model diversity claim**（待派工者依 Bindings 第 3.3 節 (3) 核對後始可確立）。

---

## 2. 審查範圍與執行之檢查

### 2.1 測試與指令證據

所有 pytest 均以 PATH 上的 `.venv` `python` 於前景執行，並依工具使用說明加上 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，避免 agy sandbox 對 `.venv/tmp` 的 `PermissionError`：

| 檢查 | 指令／範圍 | 結果 |
| --- | --- | --- |
| 目標 pytest（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_q`（11 檔：`tests/test_e2_*.py` 10 檔 + `tests/test_llm_transport_baseexception.py`） | **2165 passed in 66.40s**（exit 0） |
| 目標 pytest（`-rxX`） | 同上加 `-rxX` | **2165 passed in 63.86s**（exit 0；無 skip／xfail） |
| xfail／skip 靜態掃描 | `Select-String -Path tests/test_e2_*.py, tests/test_llm_transport_baseexception.py -Pattern "xfail\|skipif\|pytest\.skip\|pytest\.mark\.skip"` | **0 筆命中** |
| 完整 pytest 套件 | — | **NOT RUN by Reviewer**（依派工說明，完整套件在 agy shell 內會停住；完整套件證據由派工者於 Run 7 事件 139 的 `ptsia` 另行提供） |
| Private-data gate | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **0** |
| 工作區乾淨度 | `git status --short`（寫出本 record 前） | 空（無未提交變更） |
| E1 凍結位元核對 | `git diff --name-only 774dfcc..HEAD -- <FM-6 16 檔 + E1-AP-v1 + FM-20261120-01>` + `contracts.freeze_manifest` 核對 | **0 檔變更**；`manifest_violations` 為 0；`code_fingerprint` 16/16 一致；`E1-AP-v1` 雜湊一致；`experiments/e2/freeze/` 不存在 |
| Stage-1 提示雜湊與常數 | `Get-FileHash -Algorithm SHA256` 與 Python 載入核對 | `experiments/e2/prompts.py` = `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`；`src/moto_copilot/planner/llm/prompts.py` = `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`；`MODEL="claude-sonnet-5-5"`、`MAX_TOKENS=4096`、`EFFORT="medium"`、`SETTINGS` 與 GR-1 完全一致 |
| 跨模組整合突變（agy scratch 暫存複本） | **M1**（竄改 `groups.py` `empty_answer` 的 `explanation` 為非空）、**M2**（竄改 `runner.py` `_un5_not_in_gazetteer` 放行 `routing_unavailable`）、**M3**（竄改 `runner.py` `project_a3` 略過 RN-5 rebuild 檢查） | **M1**：`oracle.ea1_violations` 立即攔截（`answer.explanation is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))`）；**M2**：突變版漏過為 `no_answer/invalid_output`，原版正確拋出 `_Stop("a3_route_error")`；**M3**：突變版漏過，原版對內容不同正確拋出 `_Stop("a3_catalog_version")`，對同內容異名則保留答案並標 `route_name_differs: True` |
| 用語掃描（E-7） | `Select-String -Path experiments/e2/*.py, experiments/e2/*.md -Pattern "P90\|官方警特報\|Google Maps\|只留在使用者的電腦"` | 全部命中皆為明確否定句或揭露規則（如「不稱為 P90」「不是官方警特報」「不和 Google Maps 比較」），無違規宣稱 |

---

## 3. 治理 §4.7 五項範圍逐項審查結論

### 範圍 1：跨 Ticket invariants（含 D3、D4）

- **EA-1 單一形狀（CL-E2-11）**：`oracle.EA1_KEYS`（15 鍵）與 `("question_id", "group", "status_origin") + prompts.ANSWER_KEYS[1:]` 完全一致；`groups.complete_answer(groups.empty_answer(...))`（A1、A2）與 `runner._a3_answer(...)`（A3）所產出之所有 `no_answer` 及 `model_refusal` 答案均通過 `oracle.ea1_violations`（0 違反），突變 M1 確認跨模組不一致可被攔截。
- **A3 `no_answer`/`invalid_output` 對應（CL-E2-21、CL-E2-24）**：`experiments/e2/runner.py:695-709` 將 `RefuelUnsupported`、`BreakBlocked` 及 UN-5 `not_in_gazetteer`（`_un5_not_in_gazetteer`，`runner.py:658-672`）歸為 `no_answer`／`invalid_output` 並保留 `product_outcome`；其他代碼之 `route_error` 仍拋出 `_Stop("a3_route_error")`（突變 M2 確認）。
- **RN-5 以 A3 路線名稱重建（CL-E2-23）**：`runner.py:716-722`、`762-775` 以凍結輸入加 `_a3_route_name` 呼叫 `freeze_e2._rebuild` 比對 `catalog_version`，僅名稱差異時保留答案並記 `route_name_differs: True`，內容差異或名稱無法讀取則停止（突變 M3 確認）。
- **Pilot 凍結清單（CL-E2-12）與凍結時計算 OR-6（CL-E2-14）**：`manifest.py`、`freeze_e2.py`、`metrics.py`、`runner.py` 一致支援 `purpose = pilot`（`n_total = 3`、`bank` 與 `answer_key` 同指 `E2-PILOT-v<N>.json`、不寫入 `experiments/e2/freeze/`、標示 `PILOT — not an E2 result` 且不產生 H2），且 `freeze_e2.py` 與 `metrics.py` 皆呼叫同一個 `oracle.sensitivity_rows`。
- **每鎮時間不變（CL-E2-10）與 `OR5-DUSK-FAIL`（CL-E2-9）**：`oracle.py:86` 定義 `OR5_DUSK_FAIL = "OR5-DUSK-FAIL"`；OR-4 以每鎮判定，來回行程方案 B 範圍非時間不變時於 OR-6 標為 `included: false`，`metrics.sensitivity`（`metrics.py:324-347`）僅計入 `included is True` 並另列未納入題數與原因。
- **Oracle 匯入閉包（SE2-AC3、DD-E2-5(1)）**：AST 檢查 `experiments/e2/oracle.py`、`bank.py`、`manifest.py` 僅匯入標準函式庫、`moto_copilot.contracts` 及 E2 格式／Oracle 模組，不含任何產品模組或 `anthropic`。`groups.py` 不匯入 `tools`、`pace`、`sources`、`routing`、`routes`、`validator`、`anthropic`；`tools.py` 不匯入 `validator` 或 `planner.evaluate`/`replan`/`assemble`。
- **W-PLN-LIVE-PREP 對 EF-6 的變更（D3，`c0baf9d`）**：`git show c0baf9d` 確認 `experiments/e2/transport.py` 與 `src/moto_copilot/planner/llm/transport.py` 唯一行為變更為 `messages.create` 拋出非 `Exception` 之 `BaseException` 時先以 `settle_unknown(worst)` 入帳再原樣拋出；共用帳本 `ledger_for(authorization)` 與 E2-6 各項 AC（含 AC(11)／CL-E2-20：`prompts.py` 不列舉工具名稱、數目或資料種類）皆維持成立。
- **跨 Ticket 一致性缺陷**：見 Finding **`SIA-E2-01`**（`ANALYSIS_PLAN_v2.md` 與 CL-E2-23／CL-E2-24 矛盾，違反 D5 與 SE2-AC7）。

### 範圍 2：Spec-level AC coverage（SE2-AC1～SE2-AC7）與分配到的 AB 部分

| SE2-AC | 狀態 | 證據 |
| --- | --- | --- |
| **SE2-AC1**（E2-1～E2-9 依 orch-default §7 結案） | **Covered** | `docs/governance/records/audit/issue-47-c1-r1.md`、`issue-48-c1-r1.md`/`c2-r2.md`、`issue-49-c1-r1.md`、`issue-50-c1-r1.md`/`c2-r2.md`、`issue-51-c1-r1.md`、`issue-52-c1-r1.md`/`c2-r2.md`、`issue-53-c1-r1.md`、`issue-54-c1-r1.md`、`issue-58-c1-r1.md` 均為 `Verdict: PASS`；Run 7 record §8.1 記載 P1–P9 成立 |
| **SE2-AC2**（端到端合成整合） | **Covered**（合成資料範圍） | `tests/test_e2_runner.py:705-775`（`test_ac1_freeze_verify_run_oracle_report_go_through_every_step`）以 spy 證實依序經過 `freeze_e2`（含 `build-catalog`）→ `run_e2 verify` → `run --set formal`（A3 經 `planner.run.start_plan` 12 次）→ `oracle`（`judge` ≥ 72 次）→ `report`（`compute` 1 次、`write_report` 1 次），每步以 SHA-256 銜接，於最終 subject 通過 |
| **SE2-AC3**（Oracle 獨立性與 OR-8） | **Covered** | AST 匯入閉包確認無產品模組；`tests/test_e2_oracle.py` 含 53 個手寫確認案例全部通過 |
| **SE2-AC4**（E1 凍結不受影響與 `src/` 歸屬） | **Covered** | FM-6 16 檔、`E1-AP-v1`、`FM-20261120-01` 自 `774dfcc` 起 0 變更；`experiments/freeze/` 無異動；`git log a6af290..HEAD -- src/` 證實無任何 SPEC-E2 Ticket 修改 `src/`（僅有已審之 W-PLN-LIVE-PREP `c0baf9d` 及 SPEC-SRC #55 `e253408`、#57 `4f9a82f`+`92c3719`） |
| **SE2-AC5**（公平與 fail closed） | **Covered** | GR-1 常數與 `SETTINGS` 一致；TI 8 段由 `compose_system` 與 `TaskInstructionTransport` 於三組相同位置注入；`select_strict` 不回退；`data_origin=real` 無產品規則 3 提供者即拒；無 `--cap-usd`／`--authorization-ref` 不建立真實 transport（均經 `test_e2_groups.py`、`test_e2_runner.py` 驗證） |
| **SE2-AC6**（隱私與憑證） | **Covered** | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0；三組送出前均經 `outgoing_problem`；留存不含金鑰／header／環境變數；測試無網路與真實 LLM 呼叫 |
| **SE2-AC7**（用語與誠信；分析計畫與 SPEC-E2 一致） | **Not covered（BLOCKING：`SIA-E2-01`）** | E-7 用語掃描與合成標示均通過；但擬於第一階段凍結之 `experiments/e2/ANALYSIS_PLAN_v2.md` 與 CL-E2-23、CL-E2-24 直接矛盾（詳見第 5 節 `SIA-E2-01`） |

- **OC-1 Acceptance Boundary 分配（SPEC-E2 §7，D7）**：SPEC-E2 分配到 AB-11（E2 部分，真實題庫與第二階段凍結屬 BLOCKED work items，未完成前 AB-11 E2 部分不得記為 PASS）、AB-10（NFR1/2/4/5 之 E2 部分）、AB-13（本 Spec 之 pytest、SIA 與 phase acceptance）。核對 `decision-20261117-oc1-first-run-derivation.md` §4 與 OC-1 §3.1，分配一致且未與先前 Specs 重疊或矛盾。因 OC-1 尚有未結 Spec（G-SRC、G-KB、G-ING、W-APP-CONF、W-DOC-FINAL 等），整體 boundary 涵蓋核對尚未到期。

### 範圍 3：整合行為

整合後的 E2 模組（`bank`、`oracle`、`manifest`、`freeze_e2`、`metrics`、`report`、`prompts`、`tools`、`groups`、`transport`、`runner`、`run_e2`）在 `fa30069` 上可端到端正確組合執行（SE2-AC2 通過；`tests/test_e2_*.py` 與 `tests/test_llm_transport_baseexception.py` 合計 2165 項測試全數通過）；數字一致率依 R-NC-SIA-1（CL-E2-2 NC-1～NC-7）正確實作並於報告附 NC-D1～NC-D6、D-A3-1、VP-D1、RT-D1 揭露。唯一整合層級不一致為文件契約層面：`ANALYSIS_PLAN_v2.md` 與已整合之 `runner.py`（CL-E2-23、CL-E2-24）存在行為敘述矛盾（`SIA-E2-01`）。

### 範圍 4：最終 subject coverage 與不得記為已涵蓋的項目（D6、§8.2）

- **已涵蓋（限合成資料與靜態／腳本化執行）**：E2-1～E2-9 程式與測試、R-NC-SIA-1（僅限 `civil_dusk_at`）、Stage-1 提示與設定候選核對（`prompts.py` 兩檔雜湊與 GR-1 常數）、FM-6 與 `src/` 歸屬核對。
- **明確 NOT COVERED（本 SIA 不記為已涵蓋）**：
  1. SPEC-E2 §8.2 全部項目（第 4.4 節 G2-5～G2-17：路線端點、真實路線快照、凍結資料、真實預報、鄉鎮對應、W-VAL-R3／W-CON-WX 產品實作、Pilot 執行、研究用配速表讀取、Profile 與詞彙檔真實值、正式題庫內容、第二階段真實 E2 凍結清單與 commit、知識庫、正式 E2 執行與任何 E2 數字、時間相依 Oracle 與跨時段題、Algorithm 1 第 08 行 W-PLN-ACQ、提示實際效果 C-8、配速消融 Should、`DESIGN.md`/`README.md` 同步 W-DOC-FINAL）。
  2. 真實行程題與抵達終點時間誤差（依 D-6 已決定不出，不適用，未涵蓋）。
  3. A2 的 T7（天氣）、T8（知識庫）與 A3 規則 3 產品提供者接線（D-9 項目：TI-E2-T7、TI-E2-T8、TI-E2-R3）。
  4. 說明文字中的數字，以及出發時間與抵達時間的數值對照（CL-E2-2：不做，未涵蓋）。
  5. A3 在加油站營業時間缺漏題上的行為（CL-E2-22：已揭露之待量測行為，非本 Spec 涵蓋之正確性保證）。
  6. W-PLN-LIVE-1 真實 API 結果（`experiments/pln_live/results/`，屬技術檢查，非 E2 結果）。
  7. 任何真實資料、真實 API 或真實路線之實際行為。

### 範圍 5：Traceability 與 boundary 符合性

- `git log a6af290..fa30069 -- experiments/e2/ src/moto_copilot/ tests/test_sources_fuel_val2.py` 顯示每筆實作變更皆可追溯至已審結案之 Ticket 或 Lightweight work item（E2-1～E2-9、W-PLN-LIVE-PREP `c0baf9d`、SPEC-SRC #55／#57）；無未審或未授權變更，無擴張 Must 或引入 Should。

---

## 4. DA Directives（D1–D8）核對摘要

| Directive | 結果 | 證據摘要 |
| --- | --- | --- |
| **D1**（範圍、E2-8/E2-9、R-NC-SIA-1） | **PASS** | CL-E2-1～CL-E2-24 與所列 decision records 全數納入契約核對；SE2-AC1 含 E2-8、E2-9；R-NC-SIA-1（NC-1～NC-7、NC-D1～NC-D6）於 `oracle.py`、`metrics.py`、`report.py` 驗證成立 |
| **D2**（Stage-1 候選與 EF-6 乾淨度） | **PASS** | 兩份 `prompts.py` SHA-256 與派工指定值完全一致；`MODEL`/`MAX_TOKENS`/`EFFORT`/`SETTINGS` 符合 GR-1；無未提交或未審 EF-6 變更 |
| **D3**（W-PLN-LIVE-PREP `c0baf9d`） | **PASS** | 僅新增非 `Exception` `BaseException` 最壞情況入帳；共用帳本與 E2-6 AC（含 AC(11)/CL-E2-20）均成立；`test_llm_transport_baseexception.py` 全數通過 |
| **D4**（跨 Ticket invariants） | **PASS** | EA-1 形狀、CL-E2-21/24、RN-5 重建（CL-E2-23）、Pilot 清單（CL-E2-12）、OR-6 凍結計算（CL-E2-14）、每鎮 OR-4 與方案 B 未納入（CL-E2-10）、`OR5-DUSK-FAIL`（CL-E2-9）、Oracle AST 匯入閉包均已驗證（含 M1–M3 突變） |
| **D5**（`ANALYSIS_PLAN_v2.md` 與 CL-E2-19～24 不矛盾） | **BLOCKING（`SIA-E2-01`）** | `ANALYSIS_PLAN_v2.md:62` 與 CL-E2-24（`not_in_gazetteer`）及 CL-E2-23（RN-5 重建）直接矛盾，`:266` 漏列 E2-9；route 至 Design Authority |
| **D6**（不得記為已涵蓋項目） | **PASS** | 已於第 3 節範圍 4 逐項明列為 NOT COVERED |
| **D7**（整體 boundary 核對未到期） | **PASS** | 僅核對 SPEC-E2 §7 與 OC-1 分配一致、無重疊或矛盾 |
| **D8**（凍結完整性、`src/` 歸屬、端到端組合） | **PASS** | FM-6 16 檔、`E1-AP-v1`、`FM-20261120-01` 自 `774dfcc` 位元不變；`src/` 無任何 E2 Ticket 變更；SE2-AC2 端到端合成測試通過 |

---

## 5. Findings

### `SIA-E2-01`（Severity: High｜**BLOCKING**｜Required authority: **Design Authority**）

- **契約依據**：DA Directive D5（Run 7 事件 133）；SPEC-E2 §8.1 **SE2-AC7**（「分析計畫與 SPEC-E2 一致」）；SPEC-E2 §14 **CL-E2-15 (2)**（第一階段凍結分析計畫）、**CL-E2-21**、**CL-E2-23**、**CL-E2-24**；高風險類別 **H-3**（分析計畫之正確性與一致性）。
- **證據**：
  1. `experiments/e2/ANALYSIS_PLAN_v2.md:62`（轉寫 EA-3 原文，無後續 clarification 覆寫）：
     > 「路線錯誤、表單被擋下、`catalog_version` 不符（RN-5）是凍結的缺陷，Runner 停止（RN-6），不記為任何一組的結果」
     - **與 CL-E2-24 (2) 直接矛盾**：整合後之 `experiments/e2/runner.py:658-672, 705-709`（E2-9，#58）依 CL-E2-24 (2) 將 UN-5 之 `route_error`（`not_in_gazetteer`）記為 `outcome = no_answer`、`no_answer_kind = invalid_output` 而不停止執行；`ANALYSIS_PLAN_v2.md` 卻宣稱所有路線錯誤皆為凍結缺陷並停止 Runner。
     - **與 CL-E2-23 (2) 直接矛盾**：整合後之 `experiments/e2/runner.py:716-722, 762-775`（E2-7，#53）依 CL-E2-23 (2) 在 `catalog_version` 不符時以 A3 路線名稱重建比對，僅名稱不同時照常記錄答案並標 `route_name_differs: true` 而不停止；`ANALYSIS_PLAN_v2.md` 卻宣稱所有 `catalog_version` 不符（RN-5）皆停止 Runner。
  2. `experiments/e2/ANALYSIS_PLAN_v2.md:266`（G2-1 改讀表）：寫明第一階段前提為「E2-1～E2-8 結案」，未包含 CL-E2-24 (3) 新增且必須於 SIA 前結案之 **E2-9（#58）**。
  3. `experiments/e2/ANALYSIS_PLAN_v2.md:6` 僅轉寫至 commit `4120a26`（CL-E2-2～CL-E2-18），故亦未記載 CL-E2-19～CL-E2-22（如 CL-E2-21 之 `RefuelUnsupported`/`BreakBlocked` 對應與 W-E2-BANK 條件、CL-E2-22 之營業時間缺漏題揭露要求）。
- **說明**：E2-8（#54）結案時已符合其自身 AC，故本項並非重開已結案 Ticket，而是 CL-E2-19～CL-E2-24（與 E2-7、E2-9）後續加入後，在 Spec 整合層級產生的計畫與程式／契約矛盾。因 `ANALYSIS_PLAN_v2.md` 擬於第一階段（12/5 前）凍結並供第二階段凍結清單引用，帶矛盾凍結屬高風險（H-3）阻斷缺陷。
- **必要修正（Routed to Design Authority）**：由 Design Authority 依 AP2-10 決定以新版本（如 `E2-AP-v3`）或於凍結前修訂 `E2-AP-v2`，將 CL-E2-19～CL-E2-24（至少須消除與 CL-E2-23、CL-E2-24 及 G2-1 E2-9 之矛盾）納入第一階段凍結候選分析計畫，完成實作與審查後進入 SIA cycle 2（R2）。

*(無其他 blocking 或 non-blocking finding。)*

---

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 SIA 派工之 agy session binding 證據 | 依 Bindings 第 3.3 節 (3) 由派工者於本 session 返回後核對 stream-json 與 log 並記入 Run 7 record | Orchestrator（派工者） |
| 完整 repo pytest 套件於 `fa30069` 之執行結果 | 依派工工具說明，完整套件在 agy shell 內會停住，本次僅執行目標 11 個測試檔（2165 passed）；完整套件由派工者於 `ptsia` 另行執行提供 | Orchestrator（派工者） |
| W-E1-RUN 寫入 `data/private/e1_run/` 之私有資料內容 | 本 worktree 無 `data/`，且 RB-7 禁止讀取私有資料 | acceptor |
| 真實路線、真實預報、真實 API／Pilot 行為、研究用配速表數值與第二階段真實凍結 | 屬 SPEC-E2 §8.2 與第 4.4 節 BLOCKED 項目，本 Spec 僅涵蓋合成資料驗證 | acceptor（及後續 DA derivation） |

Verdict: BLOCKING
