# Independent Audit Record — Issue #70（SPEC-SRC v2 SRC-9，Cycle 1 R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md` §5.0、§12 DD-SRC-5/6、§13 SRC-9 表（`2a96c21`）與 CL-SRC-13、15、25–29（含 `f0e53c4`））→ GitHub Issue #70（Body UTF-8 SHA-256 `39a278108e7e07c0c5d4ca3ae7904492431d04bae15fd31ffb447e39d0a116fe`，與 `run-20261127-oc1-run7.md` §4 第 275 列相符） |
| Subject | Detached HEAD `9b31024`，BASE `ddf76b8`；受審實作 commits：`ac1500e`（cycle 1 初版）與 `b188dff`（R1 前依 CL-SRC-28/29 所作 targeted correction）；worklog commits：`9e62474`、`28c0447`（`docs/governance/records/worklog/issue-70.md`）。`b188dff..9b31024` 間兩個受審檔無變更 |
| Audit Kind | Ticket independent audit，**R1，cycle 1**（含 R1 前針對 CL-SRC-28/29 之 targeted correction，仍在 cycle 1 內；**不是** Spec Integration Audit） |
| Role | `primary_reviewer`（agy，依 Bindings m8／m9 與 `.claude/agents/gov-primary-reviewer.md`） |
| Dispatch Reference | `docs/governance/records/run/run-20261127-oc1-run7.md` §6 事件 207 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項性質

1. **獨立工作階段與脈絡（Fresh context）**：本審查於全新啟動（`--new-project`）的 agy 對話中執行，未共享 Executor 的對話歷史或推理過程。
2. **角色分離與偏好順序**：本審查由 `primary_reviewer`（agy）執行，符合 Bindings m8（`run-20261127-oc1-run7.md` 事件 30 生效，m9 維持同一 reviewer 順序）之偏好審查者指派；未參與實作、設計裁決或 worklog 撰寫。
3. **獨立取證（Independent verification）**：直接讀取 worktree 內原始追蹤檔案、git 歷史與 diff、契約文件與 run record，並親自執行目標 pytest 與獨立突變測試，未以 Executor worklog 的敘述代替證據。
4. **唯讀隔離（No subject modification）**：僅新增本份 audit record（`docs/governance/records/audit/issue-70-c1-r1.md`），未修改、stage 或 commit 任何實作、測試、契約或紀錄檔；突變測試與 pytest `--basetemp` 皆隔離於 agy 專屬 scratch 目錄內。
5. **Binding 證據**：本次派工（`run-20261127-oc1-run7.md` 事件 207）的 session binding 證據由派工者於本 session 結束後依 Bindings §3.3 (3) 核對並記入 run record，本審查者列為 **NOT VERIFIED（pending dispatcher）**。

### (b) Model Diversity

- **Executor**：`claude-opus-5-5`／`high`（依 `run-20261127-oc1-run7.md` 事件 197、202、203、207；agentId `a7ea55bfc1d2ec95e`；Executor 之正式 binding 核對由派工者記入 run record，不在本審查範圍內）。
- **Primary Independent Reviewer（本審查）**：agy，Gemini 4 Neon (Medium)。
- **Model Diversity 聲明**：**no model diversity claim**（本審查 session 之 binding 證據尚待派工者核對，不主張 model diversity）。

---

## 2. 審查範圍與親自執行的檢查

本審查僅檢視此 worktree 內之追蹤檔案與 git 歷史（不存取 `data/`、`.env`、`../cwa-probe-raw/` 或任何 worktree 外路徑，除 agy 專屬 scratch 目錄供暫存突變與 `--basetemp` 使用；無任何網路或 GitHub 呼叫；未執行 `experiments/` 下任何腳本）。

| 檢查項目 | 執行指令或方式 | 結果 |
| --- | --- | --- |
| 工作區與受審範圍 | `git status`、`git log --oneline -n 15`、`git diff --name-only ac1500e^..ac1500e`、`git diff --name-only b188dff^..b188dff`、`git diff --quiet b188dff..9b31024 -- src/moto_copilot/sources/forecast.py tests/test_sources_forecast.py` | 乾淨 worktree；`ac1500e` 與 `b188dff` 兩者均**只修改** `src/moto_copilot/sources/forecast.py` 與 `tests/test_sources_forecast.py`；`9e62474` 與 `28c0447` 只變更 `docs/governance/records/worklog/issue-70.md`；`b188dff..9b31024` 對兩個受審檔無差異（exit 0）。Blob SHA-256 與 worklog §13.2 一致：`forecast.py` `dac45731…4327`、`test_sources_forecast.py` `44af924c…03e1` |
| 目標測試（前景執行） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_sources_forecast.py` 與 `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt2 tests/test_sources_forecast.py` | 兩輪均 **`362 passed`**（0.89s、0.68s），exit 0，無 failed / error / skipped / xfail / xpass |
| skip / xfail 標記檢查 | `Select-String -Path tests/test_sources_forecast.py -Pattern "xfail\|skip"` | 0 筆命中 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 輸出為空（計數 **0**） |
| FM-6 與兩個 `prompts.py` | `git diff --quiet ddf76b8..9b31024 -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py`；以 `moto_copilot.contracts.freeze_manifest` 核對 `experiments/freeze/FM-20261120-01.json` | 兩個 `prompts.py` 無變更（exit 0）；`code_fingerprint('.') == m['code']['files']` 為 `True`（16 個檔）、`manifest_violations` 為 `[]`。R-S9 依 CL-SRC-29 (2) 不適用 SRC-9 |
| `merge` 函式本體未變更 | AST 比對 `ddf76b8` 與 `b188dff` 之 `merge` 函式（排除 docstring）與 `git diff ddf76b8..9b31024 -- src/moto_copilot/sources/forecast.py` | `merge_body_identical: True`；`merge` 僅於 docstring（L517–518）追加一句 CL-SRC-28 說明，函式本體 L519–542 完全未改 |
| 既有斷言異動核對（CL-SRC-13） | `git diff -U0 ddf76b8..ac1500e -- tests/test_sources_forecast.py` 與 `git diff -U0 ac1500e..b188dff -- tests/test_sources_forecast.py` | `ac1500e` 未刪除任何既有測試行；`b188dff` 僅依 CL-SRC-28 (3) 改寫 cycle 1 本 Ticket 自己新增的 2 處斷言（worklog §13.4 所列），另將 `_period_edit` 4 行原文往前搬移，SRC-4/SRC-8 既有測試完全未動 |
| 完整測試套件 | 依派工工具使用說明（agy sandbox 中完整 `pytest` 會停住）未由本審查者執行 | **NOT RUN by Reviewer**（派工者另於 run record 提供完整套件結果） |

---

## 3. AC（1）–（8）、CL-SRC-28／29 與高風險類別核對

### 3.1 SRC-9 AC 與 CL-SRC-28／29 逐項核對

| 項目 | 契約要求 | 程式碼與測試證據 | 判定 |
| --- | --- | --- | --- |
| **AC(1)** | 合成一週回應每地點第一時段 6 小時：解析成功，起訖與 `hours = 6` 為實際值，其餘 12 | `forecast.py` L249–266（`ForecastPeriod.__post_init__`、`hours` 回傳 `(end - start) // _HOUR`）、L274–296（`_check_lengths`）、L454–456（先依 `start` 排序再建構 `ForecastLocation`）。測試：`test_src9_ac1_a_week_reply_whose_first_periods_are_6_hours_is_parsed_with_the_actual_times`（`F-D0047-091`、`-023`；L1116–1128）、`test_src9_ac1_the_first_period_is_the_earliest_whatever_the_order_in_the_reply`（L1131–1138）、`test_src9_ac1_each_location_has_its_own_first_period`（L1141–1146） | **PASS** |
| **AC(2)** | 各拒絕案例：第二個以後較短、最後一個較短、第一個 >12h、非整數小時（5.5h）、0 或負、結束不等於第二個開始、單一較短時段 | `forecast.py` L254–258 拒絕 `<= 0`、非整數小時、`> DATASETS[id][2]`；L282–283 拒絕第二個以後較短；L288–289 拒絕無下一個時段；L291–293 拒絕同資料集下一個時段不相接；L321–323 拒絕重疊。測試：`SRC9_WEEK_REFUSED` 15 種 × 2 代號（L1156–1185），涵蓋全數指定案例並於合格地點前後各測一次整份 `structure` 拒絕；對照組 `test_src9_ac2_the_controls_are_accepted`（L1188–1194） | **PASS** |
| **AC(3)** | 3 小時資料集同一規則（1 或 2 小時接受；其他位置拒絕） | `forecast.py` L256、L271 以 `DATASETS[dataset_id][2]` 統一處理 3 與 12 小時。測試：`test_src9_ac3_a_3_hour_reply_accepts_a_first_period_of_1_or_2_hours`（`F-D0047-089`、`-021` × 1、2 小時；L1197–1207）、`SRC9_SHORT_REFUSED` 9 種 × 2 代號（L1210–1227） | **PASS** |
| **AC(4)** | `pop_for` 只重疊較短第一時段時回傳實際起訖且值不換算；跨過第一與第二時段時兩者都採用 | `forecast.py` L571–582（`_covers`）與 L589–626（`pop_for`）均直接使用 `period.start`、`period.end` 與原值 `period.pop`。測試：`test_src9_ac4_*`（L1238–1272），含 `pop = 75` 不被換算、跨過兩時段取最高、涵蓋僅限實際起訖（開始之前為 `OUT_OF_COVERAGE`）、3 小時較短時段查詢 | **PASS** |
| **AC(5) 與 CL-SRC-28／29** | `merge` 邊界：較短一週時段落於 3 小時涵蓋內不採用；CL-SRC-28：合併後失去第二時段的較短第一時段保留，下一個為同資料集須相接、他資料集不重疊，孤立較短仍拒；CL-SRC-29：「第一個」依資料集計；`merge` 程式不變 | `forecast.py` L280–295（`_check_lengths` 依 `dataset_id` 分組檢查 `own[1:]` 必為完整長度，較短之 `own[0]` 依全局時間序列找下一個 `periods[index + 1]`，無則拒、同資料集須 `after.start == first.end`、他資料集檢查 `after.start < first.end`）；`merge` 本體 L519–542 未改。測試：`test_src9_ac5_*`（L1277–1360，含 `coverage_start` 為 6、9、12 時合併保留較短時段、空隙為 `OUT_OF_COVERAGE`、寫出讀回一致）；`SRC9_MERGED_FILE_REFUSED`（L1370–1385）與 `test_src9_types_the_period_length_and_the_position_rule`（L1438–1481）涵蓋 CL-SRC-28 全部接受與拒絕案例 | **PASS** |
| **AC(6)** | 快照寫出再讀回，較短時段保留，讀回以同一規則核對 | `forecast.py` L639 寫出 `p.hours`；L692–698 `_snapshot_from_document` 建構 `ForecastPeriod` 並核對 `type(item["hours"]) is not int or item["hours"] != period.hours`，再經 `ForecastLocation`（呼叫 `_check_lengths`）與 `ForecastSnapshot`。測試：`test_src9_ac6_a_short_first_period_is_written_and_read_back`（L1390–1410）、`SRC9_FILE_REFUSED` 9 案（L1413–1433）、`SRC9_MERGED_FILE_REFUSED` 4 案（L1370–1385） | **PASS** |
| **AC(7) 與 CL-SRC-13** | 既有斷言改寫逐一列出；突變涵蓋指定項目 | 既有 SRC-4／SRC-8 斷言未刪除或改寫（C-2 核對見第 5 節）；cycle 1 修正僅改寫 worklog §13.4 所列 2 處 SRC-9 自身測試。獨立突變結果見第 4 節 | **PASS** |
| **AC(8) 與 CL-SRC-15** | 不連網、不讀環境變數；合成資料寫在測試檔內 | 測試檔 autouse `no_network`（L73–81）、`test_ac6_ast_*`（L802–825）、`test_src9_ac8_short_first_parse_merge_query_and_text_touch_no_environment_and_no_file`（L1486–1496）、`test_src9_the_test_data_is_marked_synthetic`（L1499–1504）；未新增 fixture 檔 | **PASS** |

### 3.2 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-4（決策關卡的 fail-closed 語義）**：
  - 任何違反長度或位置規則的輸入（非第一時段較短、長於資料集長度、非整數小時、零或負、同資料集不相接、孤立較短時段、讀回時 `hours` 不符）皆整份拒絕為 `ForecastError("structure")`（`status = "FORECAST_UNAVAILABLE"`），不回傳部分資料、不補值。
  - 較短時段只涵蓋自身實際 `[start, end)`，不往前延長（`MUT-10` 驗證）；CL-SRC-28 合併後留下的空隙在查詢時明確回報 `OUT_OF_COVERAGE`（`UNKNOWN`），不填值。
- **H-3（實驗與宣稱的誠信／時段用語）**：
  - `forecast.py` 模組說明（L37–49、L72–75）明確說明值為該預報時段的降雨機率、不按時間比例換算、不延長時段；`NOTE`（L189–190）維持原樣（「不是抵達那一刻的預報」「不是官方警特報」「level 為 county 的快照是縣市層級的預報，不是規則 3 的鄉鎮預報」）；`test_ac7_*` 與 `test_src9_the_module_cites_cl_src_25_and_says_the_value_is_not_rescaled` 全數通過。
  - 真實 CWA 回應（`run3/02-F-D0047-023.json`）之離線重新解析於 worklog 中明確標記為 NOT RUN（TI-P2-1），未混充合成測試為真實結果。

---

## 4. 獨立突變測試（Scratch 目錄複本）

於 agy scratch 目錄複本（確認 `moto_copilot.sources.forecast` 載自複本 `mut_work\src\moto_copilot\sources\forecast.py`，基準測試 `362 passed`）獨立植入 11 項突變並逐一執行 `tests/test_sources_forecast.py`，每次執行後還原原文：

| ID | 突變內容 | 結果 | 摘要 |
| --- | --- | --- | --- |
| MUT-01 | 任何位置的較短時段皆接受（取消 `own[1:]` 檢查） | **CAUGHT** | `24 failed, 338 passed` |
| MUT-02 | `ForecastPeriod.hours` 回傳資料集名義長度（`DATASETS[id][2]`） | **CAUGHT** | `26 failed, 336 passed` |
| MUT-03 | `pop_for` 將 `pop` 依 `hours / dataset_hours` 按比例換算 | **CAUGHT** | `8 failed, 354 passed` |
| MUT-04 | 下一個時段為他資料集時亦強制要求相接（取消 `dataset_id` 分支） | **CAUGHT** | `7 failed, 355 passed` |
| MUT-05 | 接受孤立較短時段（`index == len(periods) - 1` 改為 `continue`） | **CAUGHT** | `8 failed, 354 passed` |
| MUT-06 | 以整個合併地點計「第一個時段」（不分資料集） | **CAUGHT** | `3 failed, 359 passed` |
| MUT-07 | 同資料集下一個時段僅檢查不重疊（允許空隙） | **CAUGHT** | `8 failed, 354 passed` |
| MUT-08 | 接受非整數小時（移除 `length % _HOUR != timedelta(0)`） | **CAUGHT** | `8 failed, 354 passed` |
| MUT-09 | 接受長於資料集長度的時段（移除上限檢查） | **CAUGHT** | `9 failed, 353 passed` |
| MUT-10 | `_covers` 將較短時段起點往前延伸至資料集名義長度 | **CAUGHT** | `2 failed, 360 passed` |
| MUT-11 | 驗證 C-7／M23：移除 `_check_lengths` 中 `elif after.start < first.end:` | **SURVIVED（等價突變）** | `362 passed`（見第 5 節 C-7 判定） |

10 項非等價突變全數被抓到（10/10）；MUT-11 獨立重現並確認 M23 為等價突變。

---

## 5. 對 C-2、C-6、C-7 的審查判定

- **C-2（兩處既有測試改由 `_check_lengths` 拒絕、維持未改）**：**Within contract（可接受）**。`STRUCTURE_CASES["period of 2 hours"]`（第一個時段 `h0..h2`、第二個 `h3..h6`，結束不等於第二個開始）與 `test_src8_h4_a_township_reply_that_does_not_fit_its_id_is_refused_whole[NANTOU_12H, 3-hour periods]`（兩個 3 小時時段，第二個亦較短）於 AC(2) 下仍必須以 `structure` 拒絕，原斷言精確且符合 CL-SRC-13「不必要不改寫既有測試」之原則。
- **C-6（WX-4 的 `forecast_resolution_h` 取所採用 `ForecastPeriod.hours` 最大值）**：**Within contract**。`ForecastPeriod.hours` 為實際長度、`ForecastSource.hours`／快照 `resolution_h` 維持資料集長度（3 或 12），且 DA 已於 CL-SRC-29 (3) 明確確認 C-6 讀法正確。
- **C-7（M23 為等價突變）**：**確認成立**。`ForecastLocation.__post_init__`（`forecast.py` L321–323）在呼叫 `_check_lengths(self.periods)`（L324）之前即已對所有相鄰時段檢查 `after.start < before.end`，因此任何重疊都會先被 L322–323 拒絕，`_check_lengths` 內的 `elif after.start < first.end:`（L294–295）經由 `ForecastLocation` 無法觸達（由本審查 `MUT-11` 驗證）。保留該分支對直接呼叫內部函式 `_check_lengths` 仍有防禦效果，亦使程式碼與 CL-SRC-28 (2) 條文一一對應，無須移除。

---

## 6. Findings

無 blocking finding，亦無 non-blocking finding。

---

## 7. NOT VERIFIED / NOT RUN 項目

| 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- |
| 本次 R1 派工之 `primary_reviewer` session binding 證據 | **NOT VERIFIED** | 依 Bindings §3.3 (3) 與派工指示，由派工者於本 session 返回後核對並記入 `run-20261127-oc1-run7.md` | Orchestrator（派工者） |
| Executor（`a7ea55bfc1d2ec95e`）之正式 session binding 核對 | **NOT VERIFIED** | 屬派工者紀錄範圍，不在本 R1 審查範圍內 | Orchestrator（派工者） |
| 完整 pytest 測試套件 | **NOT RUN** | 依派工工具使用說明，完整 `pytest` 在 agy sandbox 中會停住，故本審查只執行目標測試檔（`362 passed`）；完整套件證據由派工者另行提供於 run record | Orchestrator（派工者） |
| 真實 CWA 回應 `../cwa-probe-raw/run3/02-F-D0047-023.json` 離線重新解析 | **NOT VERIFIED / NOT RUN** | 屬結案後之 TI-P2-1（SRC-9 表「之後」欄與 CL-SRC-27），不在 Issue #70 範圍內且禁止存取 worktree 外原始回應 | Orchestrator（TI-P2-1，結案後另做 audit） |

Verdict: PASS
