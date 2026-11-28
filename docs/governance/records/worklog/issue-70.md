# Worklog — Issue #70（SRC-9）：預報時段的較短第一個時段（`src/moto_copilot/sources/forecast.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-9（GitHub Issue #70），SPEC-SRC v2 的 Ticket，cycle 1。第一階段紀錄 R-S2 (a) 的錯誤修正（`forecast.py` 在 EF-6；CL-SRC-25 是它的 DA decision record） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 13 節 CL-SRC-25 與 SRC-9 表；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 197 是本次派工；Bindings m9 的並行度 2。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（判定 3.4：時段與涵蓋的判定，不補值）、**H-3**（判定 3.3：時段的說法）；依 SRC-9 表的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `ac1500e` 完成，完整 pytest `15220 passed in 536.33s`（LF worktree），self-verification 完成：**DONE_WITH_CONCERNS**（第 10 節；C-1 交 DA）。Independent audit（R1）尚未進行 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `aa41bdb`。工作期間 Orchestrator、DA 與 #63 的 Executor 在同一 checkout 加了 `5547cc1`、`95890a6`、`7cabaac`、`ddf76b8`（都不碰本 Ticket 的兩個檔：`git diff --quiet aa41bdb ddf76b8 -- <兩個檔>` 成立），實作 commit 的 parent 是 `ddf76b8`。commit 時 `git status --short` 只有本 Ticket 的兩個檔與未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`ac1500e`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #70。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show ac1500e:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`（CL-SRC-25～27 與 SRC-9 表在 `2a96c21` 追加；之後到實作 commit 沒有變更） | `375242f3660d1f520f8a9127f2e100d94d28f7cdcf3cc2a91997e1a24dbd6249` |
| 證據 | W-SRC-PROBE-2 worklog，`docs/governance/records/worklog/20261128-src-probe-2.md`（`d94f2df`）第 5.2 節（13 個地點的第一個時段 6 小時、其餘 12 小時）與第 9 節 C-1 | `b15d645817195bf0593fa5f2f317066a5adef9cbe509fff8a3bfc7d125690c9f` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #70：SPEC-SRC §5.0＋SRC-9 表＋引用行 | Body UTF-8 SHA-256 `39a278108e7e07c0c5d4ca3ae7904492431d04bae15fd31ffb447e39d0a116fe`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 SPEC-SRC §5.0 與 `2a96c21` 中 SRC-9 表的原文工作 |

適用的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；SRC-9 表（範圍、檔、AC(1)～(8)、依賴無、H-4 判定 3.4、H-3 判定 3.3、Independent R1（R-S2）、之後的離線重新解析）；**CL-SRC-25** (1)～(5)（採用「接受較短的第一個時段，值只屬於它實際的起訖」；(2) 的規則：每個地點的第一個時段可以較短——長度 > 0、整數小時、結束等於第二個時段的開始——`hours` 是實際長度，其他位置的較短時段、長於資料集長度的第一個時段、只有一個而較短的時段仍是 `structure`；(3) 值不重新計算；(4) DD-SRC-6 的合併不變；(5) W-E2-WX 與合併依賴 SRC-9 的結案）；§11 CL-SRC-1～12（特別是 CL-SRC-2）；§12 DD-SRC-5、DD-SRC-6、DD-SRC-10；§13 CL-SRC-13～27（特別是 CL-SRC-13 對既有測試的原則、CL-SRC-15 合成資料寫在測試檔內、CL-SRC-16 (3)、CL-SRC-27）。

**派工的追加限制**：只改 SRC-9 表列出的兩個檔與本 worklog；不重新解析真實的回應（`run3/02-F-D0047-023.json` 的離線重新解析是結案之後的 Orchestrator 步驟，TI-P2-1），不讀 `../cwa-probe-raw/`；只用合成資料與替身，沒有網路，不讀 `.env`；fixture 與測試中沒有真實的界線、測站、座標或預報值；第一階段凍結（`7519dff`）：`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py`、設定檔與 FM-6 的 16 個檔不變；並行的 Executor 的檔（SRC-6 的 `stations.py` 等、WX-2 的 `routes/boundary_import.py`、WX-3 的 `plan/`、`planner/` 與其測試）不碰；只以明確路徑 `git commit --only -m … -- <paths>`；`.git/index.lock` 存在時等待、不刪；突變的證據只寫到 scratchpad 或 `tmp_path`；`tmp_path` 在 repo 之內或之外都必須通過；私有資料閘門只用 `git ls-files` 計數；完整 pytest 在由實作 commit 建立的 LF worktree 中執行（之後移除），commit 前在主 checkout 跑目標測試；實作與 worklog 分開 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不執行 `experiments/` 下既有的腳本；不 `cd` 進 `docs/` 的子資料夾。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a7ea55bfc1d2ec95e`（`agent-a7ea55bfc1d2ec95e.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: SRC-9 (#70)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，實作 commit 之後觀測到 {(`claude-opus-5-5`, `high`): 101 則}，完整 pytest 之後、worklog commit 之前觀測到 {(`claude-opus-5-5`, `high`): 121 則}，都只有一個元素，等於事件 197 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（SRC-9 表列出的檔）：

- `src/moto_copilot/sources/forecast.py`（672 → 717 行）：`ForecastPeriod` 的長度檢查與 `hours`；新的私有函式 `_is_full`、`_check_lengths`；`ForecastLocation` 呼叫 `_check_lengths`；常數 `_HOUR`；模組說明（新增「Period lengths」一段、`structure` 清單的一句、合併一段的兩句）與 `ForecastPeriod`、`ForecastLocation`、`merge`、`snapshot_from_json` 的 docstring。`merge`、`pop_for`、`_covers`、解析與快照序列化的程式**沒有改**；快照格式（`moto-forecast-snapshot/1`、`NOTE`、鍵）不變。
- `tests/test_sources_forecast.py`（1063 → 1444 行；272 → **358 個測試**，新增 86 個）：檔首說明加兩行；檔尾新增 SRC-9 一節。既有的測試與斷言沒有刪除或改寫（第 8.1 節）。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`fuel.py`、`cwa.py`、`dusk.py`、`stations.py`、`road_events.py`、`experiments/cwa_probe/`（含 `results/`）、兩個 `prompts.py`、`planner/`、`plan/`、`validator/`、`routes/`、`routing/`、`app/`、FM-6 的 16 個檔、`experiments/e1_lite/`、`freeze/`、`e2/`、`tests/fixtures/`、其他測試檔、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**：任何真實的回應或請求；`run3/02-F-D0047-023.json` 的離線重新解析（TI-P2-1，結案之後由 Orchestrator 依 CL-SRC-27 進行）；WX-4 的 `forecast_resolution_h`（DD-WX-6，屬 WX-4）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首與第 2.5、2.6、3.4～3.7、4、5、6、7 節；治理 §3.5～§3.8；Implementation Profile §3～§5、§9；SPEC-SRC 的檔首、§1、§5.0、§11、§12.1～12.3、§13（含 `2a96c21` 的 CL-SRC-25～27 與 SRC-9 表）；`decision-20261117-high-risk-categories.md` 第 3.3、3.4、4、5 節；W-SRC-PROBE-2 worklog（第 5.2 節的拒絕與第 9 節）；precedent worklog `issue-69.md`（全文）、`issue-64.md`（格式）、`issue-63.md`（第 13.6 節 C-12：離線 venv 的做法）；audit `issue-61-c1-r1.md`（findings 與 verdict）；run record 事件 194～198 的列；`forecast.py` 與 `tests/test_sources_forecast.py`（全文）、`tests/conftest.py`、`pyproject.toml`。以 Grep 確認 `src/`、`tests/`、`experiments/` 中只有 `tests/test_sources_forecast.py` 匯入 `sources.forecast`，所以 `ForecastPeriod.hours` 的語義改變沒有其他使用者。
2. 改 `forecast.py`（第 6、7 節）；跑既有的測試檔：`272 passed`，沒有任何既有測試失敗（第 8.1 節）。
3. 撰寫 SRC-9 的 86 個新測試；self-verification（第 8 節）：既有的長度相關斷言逐一判讀拒絕的分支；19 個突變；`tmp_path` 在 repo 內外；FM-6；私有資料閘門；範圍；主 checkout 的目標測試。
4. 本機 commit `ac1500e`（實作與測試）；由它建立 LF worktree 執行完整 pytest，之後移除 worktree；最後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。全部是合成資料：預報回應在測試檔內組成（SRC-4 的 `period`、`series`、`location`、`reply_doc` 與新的 `week`、`synthetic_short_first_reply`、`_at`），地點是虛構的（`測試縣甲`、`測試縣乙`、`測試地點NN`），代碼 `99` 開頭，時間在 2031 年，數值是編的。只有「第一個時段 6 小時、其餘 12 小時」這個形狀取自 W-SRC-PROBE-2 worklog 的計數；沒有讀任何原始回應。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合成的一週回應，每個地點的第一個時段是 6 小時：解析成功，第一個時段的起訖與 `hours = 6` 都是實際值，其餘是 12 | `test_src9_ac1_a_week_reply_whose_first_periods_are_6_hours_is_parsed_with_the_actual_times[2]`（`F-D0047-091` 與 `F-D0047-023`；兩個地點的 `(start, end, hours)` 逐一：`(h0, h6, 6)` 之後 5 個 12 小時；值逐一，第一個時段的 40、75 照原值；`hours` 是 `int`；來源的 `hours` 仍是 12；雜湊）；`test_src9_ac1_the_first_period_is_the_earliest_whatever_the_order_in_the_reply`（較短的時段列在最後但時間最早：接受；列在最前但時間最晚：`structure`）；`test_src9_ac1_each_location_has_its_own_first_period`（三個地點：6 小時、沒有較短、1 小時的第一個時段） | PASS |
| (2) | 拒絕的案例各一：第二個以後較短、最後一個較短、第一個長於 12 小時、不是整數小時（5.5）、長度 0 或負、第一個的結束不等於第二個的開始、只有一個時段而且較短 | `test_src9_ac2_a_short_period_anywhere_but_first_and_a_wrong_first_period_are_refused_whole[30]`（`SRC9_WEEK_REFUSED` 的 15 種 × `F-D0047-091`／`-023`：第二個較短（兩種）、中間一個較短、最後一個較短（兩種）、第一個 13 與 18 小時、5.5 小時、6 小時又 1 秒、0 小時、負、結束早於第二個的開始（空隙）、結束晚於第二個的開始（重疊）、只有一個而較短、只有一個而較長；每種都在另一個合格地點之前與之後各一次，整份 `structure`、沒有部分的快照、訊息固定）；對照組 `test_src9_ac2_the_controls_are_accepted[5]`（6＋12、單一 12、1＋12、11＋12＋12、12＋12 接受，起訖逐一） | PASS |
| (3) | 3 小時的資料集同一規則（第一個時段 1 或 2 小時接受；其他位置拒絕） | `test_src9_ac3_a_3_hour_reply_accepts_a_first_period_of_1_or_2_hours[4]`（`F-D0047-089`、`-021` × 1、2 小時：起訖與 `hours` 逐一、值照原值）；`test_src9_ac3_a_3_hour_reply_refuses_a_short_period_anywhere_else[18]`（9 種 × 2 個代號：第二個 2 小時、中間 1 小時、最後 1 小時、較短的第一個之後最後一個 2 小時、第一個 4 小時、1.5 小時、0 小時、空隙、只有一個 2 小時） | PASS |
| (4) | `pop_for` 的窗只與較短的第一個時段重疊時，回傳的時段是它的實際起訖，值不被換算；窗跨過它與第二個時段時兩者都採用 | `test_src9_ac4_a_window_only_on_the_short_first_period_returns_it_with_its_value`（`PopResult(40, "OK", ((A, h0..h6),))`；≥70 的 75 照原值，不是 37 或 38）；`test_src9_ac4_a_window_across_the_short_and_the_second_period_uses_both`（兩者都在 `periods`、取最高；兩個地點；邊界 `h(6)` 屬於第二個）；`test_src9_ac4_the_short_period_covers_only_its_own_hours`（H-4：開始之前的部分是 `OUT_OF_COVERAGE`，較短的時段不被延長成 12 小時；有 ≥70 時照常回傳）；`test_src9_ac4_a_short_first_3_hour_period_is_queried_the_same_way` | PASS |
| (5) | `merge` 的邊界：較短的第一個一週時段落在 3 小時的涵蓋之內時不被採用 | `test_src9_ac5_a_short_first_week_period_inside_the_3_hour_coverage_is_not_used`（95～97 不出現；涵蓋之後的空隙是 `OUT_OF_COVERAGE`）；`…overlapping_the_coverage_is_dropped_whole`（部分重疊也整個丟棄、空隙不補）；`…after_the_coverage_is_used_with_its_own_hours`（涵蓋之外：照 DD-SRC-6 採用，`hours = 6`、值 95）；`test_src9_ac5_short_first_periods_of_both_datasets_merge`（3 小時的第一個 2 小時＋一週的第一個 6 小時）；`test_src9_ac5_a_kept_short_first_week_period_without_its_second_period_is_refused[3]`（D-70-3、C-1：較短的一週時段在涵蓋之前、它的第二個時段被丟棄時 `merge` 拒絕；對照：第二個時段也被採用時合併成功） | PASS（C-1 待 DA） |
| (6) | 快照寫出再讀回，較短的時段保留，讀回時同一規則核對 | `test_src9_ac6_a_short_first_period_is_written_and_read_back`（單一來源與合併的快照；JSON 中 `hours` 是 6 或 2、起訖逐字；`snapshot_from_json`、`write_snapshot`／`read_snapshot`（`tmp_path`）讀回相等；來源的 `resolution_h` 仍是 12）；`test_src9_ac6_reading_back_checks_the_same_rule[9]`（未修改的對照可讀；較短時段的 `hours` 寫成 12、完整時段的寫成 6、第二個或最後一個改短、較短的結束早於第二個的開始、第一個 13 小時、5.5 小時、只留下較短的一個、較短的移到最後：都是 `structure`） | PASS |
| (7) | 既有測試中斷言「長度必須恰為資料集的長度」的部分依 (2) 改寫，worklog 逐一列出；突變至少涵蓋：任何位置的較短時段被接受、較短的第一個時段的 `hours` 寫成資料集的長度、值被按比例換算 | 第 8.1 節的清單：**沒有既有斷言需要改寫**——8 處既有的長度斷言在 (2) 之下仍然成立，其中 2 處改由新的分支拒絕（C-2）。突變：第 8.3 節，19 個全部被抓到，含指定的三個（M01、M02、M03） | PASS（C-2 交 Reviewer） |
| (8) | 不連網、不讀環境變數；合成資料寫在測試檔中（CL-SRC-15） | 檔內 autouse 的 `no_network`；`test_src9_ac8_short_first_parse_merge_query_and_text_touch_no_environment_and_no_file`（`_Spy` 生效期間解析、合併、查詢、序列化與一個拒絕：沒有環境、檔案的存取）；既有的 `test_ac6_ast_*`（匯入與名稱的 AST 檢查照舊通過）；`test_src9_the_test_data_is_marked_synthetic`（`_note` 標示 SYNTHETIC、代碼 `99` 開頭、沒有經緯度、2031 年）；沒有新增 fixture 檔 | PASS |

H-3 的用語：`test_src9_the_module_cites_cl_src_25_and_says_the_value_is_not_rescaled`（模組說明引用 SRC-9 與 CL-SRC-25 (2)、(3)，寫明值不按時間換算、時段不延長；SRC-4 的舊句已移除；`ForecastPeriod`、`ForecastLocation` 的 docstring 引用 SRC-9）；既有的 `test_ac7_*`（「警特報」只出現在「不是官方警特報」中、`official` 只出現在 `not an official` 中、`NOTE` 不變）照舊通過。

## 6. 介面

| 名稱 | SRC-9 之後 |
| --- | --- |
| `ForecastPeriod` | 欄位不變（`start`、`end`、`pop`、`dataset_id`）。長度必須是 1 小時到資料集長度之間的整數小時（> 0、能被 1 小時整除、≤ 3 或 12），否則 ValueError。`hours` 是**實際**長度（`int`），不再是資料集的長度 |
| `ForecastLocation` | 時間順序、不重疊之外，另以 `_check_lengths` 核對：每個資料集在該地點的時段（依時間順序）中，第二個以後都恰為資料集的長度；第一個若較短，必須有第二個時段而且它的結束恰為第二個的開始。否則 ValueError。合併的地點對兩個資料集各自核對 |
| `ForecastSource.hours`、快照的 `resolution_h` | 不變：資料集的長度（3 或 12） |
| `parse_forecast` | 規則不符時是 `structure`（`ForecastLocation` 的 ValueError 在 `_location` 中轉成 `_Malformed`，與既有的路徑相同）；整份拒絕，不回傳部分的資料 |
| `merge`、`pop_for` | 程式不變。`pop_for` 以時段的實際起訖決定採用與涵蓋；`merge` 依 DD-SRC-6 整個丟棄與 3 小時涵蓋重疊的一週時段。新的情形：較短的一週第一個時段完全在涵蓋之前、而它的第二個時段被丟棄時，合併的結果違反規則，`merge` 以 ValueError 拒絕（D-70-3、C-1） |
| 快照檔 | 格式不變；每個時段的 `hours` 是實際長度；讀回時 `hours` 必須等於實際長度，並經同一規則核對 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-70-1 | **規則放在型別**：長度放在 `ForecastPeriod`（> 0、整數小時、不超過資料集長度），位置放在 `ForecastLocation`（`_check_lengths`）。解析、`merge` 的結果與讀回的快照因此都經同一個檢查 | SRC-9 表「讀回時以同一規則核對」；放在型別使三條路徑不會各寫一份而不一致（突變 M15：只在解析中核對，讀回的快照就不被核對，被抓到） |
| D-70-2 | **「第一個時段」以每個地點中每個資料集的時段計**，依時間順序（排序之後的最早者），不是回應中列出的順序。單一資料集的地點就是該地點的第一個時段；合併的地點中，3 小時與 12 小時的時段各自有第一個 | CL-SRC-25 (2)「兩種資料集都適用」——規則描述的是每個回應中每個地點的時段序列；DD-SRC-6 在涵蓋之外採用一週的時段，所以涵蓋之後的較短一週時段必須能留在合併的地點中（AC(5) 的 `after_the_coverage` 案例）。若以「整個合併地點的第一個時段」讀，該案例會使 `merge` 拒絕（突變 M18 即此讀法，被 AC(5) 的測試抓到）。W-SRC-PROBE-2 worklog 的「排序後的位置 0」也是以時間順序計 |
| D-70-3 | **合併後失去第二個時段的較短一週時段：`merge` 拒絕（ValueError）**。發生的條件：較短的一週第一個時段完全在 3 小時的涵蓋之前，而它之後的一週時段與涵蓋重疊、依 DD-SRC-6 被整個丟棄 | 字面上同時滿足「`merge` 不變」與「同一規則」：`merge` 的程式不改，它組成的 `ForecastSnapshot` 經同一規則核對，該時段沒有第二個時段，所以被拒絕；方向是 fail closed（不回傳快照，而不是回傳值）。另一種讀法（合併的地點中，第二個時段被丟棄的較短時段仍接受）也合理，結果不同，所以交 DA（C-1）。實際的取得（W-E2-WX）若兩個資料集在同一時間取得，3 小時的涵蓋從取得時刻附近開始，較短的一週時段與它重疊而被丟棄，不會遇到這個情形；只有兩個回應相隔數小時取得時才會 |
| D-70-4 | **`hours` 以 `(end - start) // 1 小時` 計算**；`ForecastSource.hours` 與快照的 `resolution_h` 仍是資料集的長度 | CL-SRC-25 (2)「`hours` 是實際的長度」；`resolution_h` 是資料集的屬性（WX-4 的 `forecast_resolution_h` 依 DD-WX-6 另取採用時段中最長的長度，C-6） |
| D-70-5 | **不新增公開的介面**：`_is_full`、`_check_lengths`、`_HOUR` 是私有的；`__all__` 不變 | 範圍只要求接受較短的第一個時段；介面的擴充不是範圍的一部分 |
| D-70-6 | **既有測試不改**（第 8.1 節）；新測試全部放在檔尾的 SRC-9 一節 | 既有的 272 個測試在實作之後全部通過；CL-SRC-13 的原則是只改到範圍所需 |
| D-70-7 | 完整 pytest 的 venv 是**離線**建立的：以主 checkout `.venv` 的基底直譯器（Python 3.11.2）`python -m venv --without-pip`，在它的 `site-packages` 放一個 `.pth` 指向主 checkout `.venv` 已安裝的套件（`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`，版本與派工所指定的相同） | 以 pip 安裝需要連到套件庫，與派工的「沒有網路」衝突；做法與 #63 的 C-12（`issue-63.md` 第 13.6 節）相同（C-5） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 既有測試

- 改 `forecast.py` 之後、加新測試之前：`tests/test_sources_forecast.py` **`272 passed`**，沒有任何既有測試失敗。
- `git diff -U0 ddf76b8 ac1500e -- tests/test_sources_forecast.py` 中**沒有被刪除的既有行**；新增的是檔首說明的兩行（「SRC-8 (Issue #69) and SRC-9 (Issue #70, …) have their own sections at the end.」）與檔尾的 SRC-9 一節。沒有新增 skip／xfail。
- **AC(7) 的既有長度斷言，逐一**（以腳本對每一個案例重現 `_location` 的建構，記錄拒絕它的訊息；腳本只匯入程式與測試檔，不寫檔）：

| 既有斷言 | 內容 | SRC-9 之後的拒絕 | 是否需要改寫 |
| --- | --- | --- | --- |
| `STRUCTURE_CASES["period of 2 hours"]` | 第一個時段 `h0..h2`，第二個 `h3..h6` | **改由 `_check_lengths`**：較短的第一個時段的結束（h2）不等於第二個的開始（h3） | 否：(2) 之下仍然拒絕（C-2） |
| `STRUCTURE_CASES["period of 12 hours in the 3-hour dataset"]` | 第一個時段 12 小時 | `ForecastPeriod`：長於資料集的長度 | 否 |
| `STRUCTURE_CASES["end before start"]` | 長度負 | `ForecastPeriod`：長度 ≤ 0 | 否 |
| `FILE_CASES["a period of the wrong length"]` | 快照中第一個時段改成 4 小時 | `ForecastPeriod`：長於 3 小時 | 否 |
| `FILE_CASES["hours wrong"]` | 3 小時的時段寫 `hours: 12` | 讀回時 `hours` 不等於實際長度 | 否 |
| `test_types_check_their_fields` 的 `(h(0), h(4), 10, SHORT)` | 4 小時的 3 小時時段 | `ForecastPeriod`：長於 3 小時 | 否 |
| `test_types_check_their_fields` 的 `(h(3), h(0), 10, SHORT)` | 長度負 | `ForecastPeriod`：長度 ≤ 0 | 否 |
| `test_src8_h4_a_township_reply_that_does_not_fit_its_id_is_refused_whole[NANTOU_3H, 12-hour periods]` | 3 天的代號、12 小時的時段 | `ForecastPeriod`：長於 3 小時 | 否 |
| `test_src8_h4_…[NANTOU_12H, 3-hour periods]` | 1 週的代號、兩個 3 小時的時段 | **改由 `_check_lengths`**：第一個 3 小時的時段可以是較短的第一個，但第二個也較短（「只有第一個可以較短」） | 否：(2) 之下仍然拒絕（C-2） |

  其他既有斷言（例如 `p.hours == 3`、`p.hours == 12`、合併後的 `(start, hours, pop)` 清單）都是針對完整長度的時段，`hours` 的實際長度與資料集的長度相同，所以不受影響。
- 最後：`tests/test_sources_forecast.py` **`358 passed`**；加上 `tests/test_sources_fuel_val2.py`（`sources/` 的檔案集合斷言），兩檔合計 **`640 passed`**（主 checkout、既有的 `.venv`、`-p no:cacheprovider`，commit 前）。
- **`tmp_path` 的位置**：兩檔以 `--basetemp=<repo>/.pytest-src70-basetemp`（repo 之內）執行 `640 passed`，以 scratchpad 的 `--basetemp`（repo 之外）執行 `640 passed`，以預設的暫存根目錄執行 `640 passed`；repo 之內的暫存資料夾在執行後刪除。
- 自己的檢查中發現並修正：`test_src9_ac5_a_kept_short_first_week_period_without_its_second_period_is_refused` 的第一版最後一個斷言寫成了恆真（`[...][:0] or True`），沒有任何作用；改為逐一斷言對照組的合併結果 `[(h0, 6, 40), (h6, 12, 50), (h18, 3, 10), (h21, 3, 20)]`。

### 8.2 沒有讀取的來源

沒有讀 `../cwa-probe-raw/`（含 `run3/02-F-D0047-023.json`）、`../src-stations-raw/` 或任何原始回應；「第一個時段 6 小時、其餘 12 小時」只來自 W-SRC-PROBE-2 worklog 的計數。真實回應中的第一個時段是否恰好結束在第二個時段的開始、是否是整數小時，**NOT VERIFIED**（C-4）。

### 8.3 H-4、H-3 的突變證據（AC(7)）

腳本 `…/scratchpad/src70/mutate.py`（SHA-256 `f8b1fc6c257b01bcb72cd3b91709e07465c3f60a2302d77e872a01f44a0bccd9`，`-I` 執行）把 `src/moto_copilot/`、`tests/test_sources_forecast.py`、`tests/conftest.py`、它的合成 mock dataset 與 `pyproject.toml` 複製到 `…/scratchpad/src70/work/`，只在**複本**的 `forecast.py` 上逐一套用突變（每個取代的原文必須恰好出現一次），以 `PYTHONPATH=<複本的 src>` 在複本中執行測試檔，之後以位元組還原。核對：複本匯入的是複本的模組（`imports_copy: true`）；未突變的複本 `358 passed`、只跑 `-k src9` 時 `86 passed`；還原後的複本與主 checkout 相同（`restored_copy_equals_repo: true`）；主 checkout 的 5 個相關檔在前後的 SHA-256 相同（`repo_unchanged: true`）。**主 checkout 的檔從未被突變。** 每個突變執行兩次：整個檔（`-x`）與只有 SRC-9 的測試（`-k src9`）。結果：**19 個全部被抓到，兩種執行都抓到**（`mutation-results.json`，SHA-256 `3ec2585c826cb9766b1c67fe4fcf8b80c119d99ae7eb59e286988513d13db33e`）。這些檔不進 git。

| # | 類別 | 突變 | SRC-9 測試的失敗數 |
| --- | --- | --- | --- |
| M01 | H-4（AC(7) 指定） | 任何位置的較短時段都被接受 | 23 |
| M02 | H-3／H-4（AC(7) 指定） | 較短的第一個時段的 `hours` 寫成資料集的長度 | 26 |
| M03 | H-3（AC(7) 指定） | 值按時間比例換算 | 18 |
| M04 | H-4 | 較短的第一個時段的結束不與第二個的開始比對 | 9 |
| M05 | H-4 | 只拒絕重疊，空隙被接受 | 9 |
| M06 | H-4 | 只有一個而較短的時段被接受 | 7 |
| M07 | H-4 | 長於資料集長度的時段被接受 | 8 |
| M08 | H-4 | 不是整數小時的時段被接受 | 8 |
| M09 | H-4 | 長度 0 的時段被接受 | 5 |
| M10 | H-4 | 長度 0 或負的時段被接受 | 5 |
| M11 | H-4 | 改成最後一個時段可以較短（而不是第一個） | 33（另 3 個 error） |
| M12 | H-4 | 讀回時不核對 `hours` | 2 |
| M13 | H-3／H-4 | 較短的第一個時段被往前延長成資料集的長度 | 58 |
| M14 | H-4 | 合併時保留 3 小時涵蓋之內的較短一週時段（兩處同時取消） | 4 |
| M15 | H-4 | 規則只在解析中核對，型別不核對（讀回的快照不被核對） | 9 |
| M16 | H-4 | 涵蓋以「結束減資料集長度」計（較短的時段被當成涵蓋 12 小時） | 2 |
| M17 | H-4 | 採用的時段以「結束減資料集長度」判定重疊 | 1 |
| M18 | H-4 | 規則以整個地點計，不分資料集（D-70-2 的另一種讀法） | 4 |
| M19 | 回歸 | 較短的第一個時段一律拒絕（SRC-4 的行為） | 31（另 3 個 error） |

### 8.4 FM-6、兩個 `prompts.py` 與第一階段凍結（§5.0）

以 `.venv/Scripts/python.exe -I` 匯入 `src` 的 `moto_copilot.contracts.freeze_manifest`（主 checkout，本 Ticket 的檔在工作目錄中、與之後的 `ac1500e` 相同）：`code_fingerprint(".")` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files` **完全相同**（16 個檔，沒有 `sources/` 的檔）；`manifest_violations` 是 `[]`。`git diff --quiet HEAD -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py` 成立；`ac1500e` 的 diff 只有本 Ticket 的兩個檔，所以設定檔、FM-6 與兩個 `prompts.py` 都不在其中。

### 8.5 完整 pytest（由實作 commit 建立的 LF worktree）

- Worktree：`git -c core.autocrlf=false worktree add --detach D:/nchu/2026/AIoT/git_repository/pt70 ac1500e`（repo 之外、沒有分支；兩個檔 `i/lf w/lf`）；venv 依 D-70-7 離線建立（`sys.prefix` 是 `pt70\.venv`；`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；`moto_copilot.sources.forecast` 由 `pt70\src` 載入，主 `.venv` 中沒有 `moto_copilot` 的安裝）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（worktree 中，預設的暫存根目錄，不在 repo 之內）；2026-11-28 14:33:39 開始、14:42:37 結束（+08:00），以背景指令執行、等到結束通知。結束時 worktree 的 HEAD 仍是 `ac1500ec4ad24de81aede18ae0ddaa1a419731aa`，`git status --short` 是空的。
- 結果：**`15220 passed in 536.33s (0:08:56)`**，exit 0；輸出中 FAILED、ERROR、skipped、xfail、xpass 都是 0。輸出 `…/scratchpad/src70/full-pytest.txt`（SHA-256 `97a13c821d3682c3d721c80c32ed5a2f89e131879baaeff4146651f7dae541fa`，不進 git）。
- 之後以 `git worktree remove --force` 移除 worktree（`--force` 是因為其中有被忽略的 `.venv`），目錄已不存在。
- 因為是由 commit 建立的乾淨 worktree，其他 Executor 在主 checkout 中未 commit 的檔不在這次執行中。

### 8.6 範圍

- 實作 commit `ac1500e` 只有 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`——SRC-9 表列出的兩個檔；以 `git commit --only -m … -- <兩個路徑>` 提交。本 worklog 在之後的 record-only commit。
- `git diff --name-only ddf76b8 ac1500e` 只有這兩個檔。
- 換行：兩個檔在 index 與工作目錄都是 LF（`git ls-files --eol`：`i/lf w/lf`）。

### 8.7 H-4、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **H-4**：較短的時段只在規則 (2) 之內接受，其他任何長度與位置都使整份回應以 `structure` 拒絕（`FORECAST_UNAVAILABLE`，不回傳部分的資料、不補值）——AC(2)、AC(3) 的 24 種（15＋9）× 2 個代號與突變 M01、M04～M11、M15。較短的時段只涵蓋它自己的時間：窗在它開始之前的部分是 `OUT_OF_COVERAGE`（M16、M17），不會被當成涵蓋 12 小時；它沒有值時照舊是 `FORECAST_UNAVAILABLE`（`synthetic_short_first_reply` 中的 `-` 與空白）。合併照 DD-SRC-6：與 3 小時涵蓋重疊的較短一週時段整個丟棄，空隙是 `OUT_OF_COVERAGE`（M14）。D-70-3 的情形是 fail closed（拒絕，而不是回傳快照）。
- **H-3**：說法——模組說明寫明較短時段的值是「該預報時段的降雨機率」，照原值，不按時間換算，也不把時段延長成資料集的長度（M02、M03、M13）；`hours` 與快照的 `hours` 是實際長度，讀回時核對（M12）；`NOTE`（「降雨機率是氣象署預報中整個預報時段的數值，不是抵達那一刻的預報；降雨機率 ≥70% 的規則是本專案規則 3 自訂的策略，不是官方警特報」）沒有改動。新增的文字沒有「官方」「警特報」、`ETA_safe`、百分位數、Google Maps 或折返的陳述。結果的陳述：本 worklog 中的 PASS 只指本機對合成資料的測試；真實回應的重新解析 **NOT RUN**（TI-P2-1）。
- 未驗證：真實的 `F-D0047-023` 回應在 SRC-9 之後能否解析（**NOT RUN**，C-4、TI-P2-1）。

### 8.8 私有資料、憑證與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 合成資料：沒有新增 fixture 檔；預報回應在測試檔內組成（CL-SRC-15）；沒有真實的界線、測站、座標、預報值、GPX 或騎乘資料。
- **沒有網路請求、沒有 API 或 LLM 呼叫、沒有 GitHub 的讀寫**；沒有讀、列出或搜尋 `data/`，沒有讀 `.env`；搜尋都指定明確路徑；沒有執行 `experiments/` 下的腳本；沒有 `cd` 進 `docs/` 的子資料夾。

## 9. Audit status

Formal：每票 independent audit 必要（治理 §4；Bindings 第 5 節），H-4、H-3（SRC-9 表：Independent R1（R-S2）；SPEC-SRC v2 的 SIA 範圍包含 SRC-9）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 中的檢查都是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | 對象 |
| --- | --- | --- |
| C-1 | **[DA] 合併之後失去第二個時段的較短一週時段（D-70-3）。** 兩種讀法都合理，結果不同：(a)（已實作）規則在合併的地點中對每個資料集同樣適用，所以較短的一週第一個時段完全在 3 小時涵蓋之前、而它的第二個時段因與涵蓋重疊被丟棄時，`merge` 以 ValueError 拒絕（fail closed）；(b) 合併的地點中，第二個時段是被 DD-SRC-6 丟棄的較短時段仍接受（它在解析時已依規則核對過），`merge` 回傳快照，讀回時的核對對此放寬。問題：**「CL-SRC-25 (2) 的規則在 `merge` 的結果中，對其第二個時段已被 DD-SRC-6 丟棄的較短一週時段，是否仍要求『結束等於第二個時段的開始』（使 `merge` 拒絕），還是接受它？」** 影響範圍：只有兩個回應相隔數小時取得、3 小時的涵蓋從較短一週時段的結束或之後開始時；同時取得時較短的一週時段與涵蓋重疊而被丟棄，不受影響。(b) 需要修改 `_check_lengths` 對合併地點的核對（targeted correction） | DA |
| C-2 | [Reviewer] AC(7) 的「既有測試依 (2) 改寫」：沒有既有斷言需要改寫（第 8.1 節的 9 列）。其中 `STRUCTURE_CASES["period of 2 hours"]` 與 `test_src8_h4_…[NANTOU_12H, 3-hour periods]` 現在由新的分支拒絕（結束不等於第二個的開始；第二個也較短），斷言本身在 (2) 之下仍然正確，所以依 CL-SRC-13 的原則不改；它們的標籤（「period of 2 hours」）描述的是輸入，不是拒絕的原因 | Reviewer |
| C-3 | [DA，說明] D-70-2：「第一個時段」以每個地點中每個資料集的時段、依時間順序計。以「整個合併地點的第一個時段」讀時，涵蓋之後的較短一週時段會使 `merge` 拒絕（突變 M18），與 DD-SRC-6「涵蓋之外用一週的時段」不一致，所以不採用 | DA（確認） |
| C-4 | 真實的 `F-D0047-023` 回應在 SRC-9 之後能否解析 **NOT RUN**：派工禁止重新解析，`run3/02-F-D0047-023.json` 的離線重新解析是結案之後的 TI-P2-1（CL-SRC-27 的做法）。W-SRC-PROBE-2 worklog 只記錄了長度（6 小時與 12 小時），第一個時段的結束是否恰等於第二個的開始 **NOT VERIFIED**；不符時 `parse_forecast` 仍以 `structure` 拒絕，依 CL-SRC-16 (3) route 至 DA | Orchestrator（TI-P2-1） |
| C-5 | [Orchestrator] 完整 pytest 的 venv 是離線的（`.pth` 指向主 `.venv` 已安裝的同版本套件），不是以 pip 在 worktree 中安裝；理由是禁止網路（D-70-7，與 #63 的 C-12 相同） | Orchestrator |
| C-6 | [資訊，WX-4] `ForecastPeriod.hours` 現在是實際長度；`ForecastSource.hours`／`resolution_h` 仍是資料集的長度。WX-4 的 `forecast_resolution_h`（DD-WX-6：採用時段中最長的長度）應取採用時段的 `hours` 的最大值，6 小時與 12 小時的時段一起採用時是 12（CL-SRC-25 (3)） | WX-4 的 Executor |

Remaining work：independent audit（R1）；SPEC-SRC v2 的 SIA 包含 SRC-9；結案之後 TI-P2-1（W-SRC-PROBE-2 的 worklog 另記一節的離線重新解析）；之後 DD-SRC-6 的合併與 W-E2-WX（CL-SRC-25 (5)）。

## 11. Artifacts、commit 與最終驗證

| Commit | 內容 |
| --- | --- |
| `ac1500e` | `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`（2 個檔） |
| 本 worklog 的 commit | `docs/governance/records/worklog/issue-70.md`（record-only） |

- 受審的狀態是 **`ac1500e`**（父 commit `ddf76b8`）。`git diff --name-only ddf76b8 ac1500e` 只有上列 2 個檔。
- 實作 commit 中的 SHA-256（`git show ac1500e:<path> | sha256sum`，LF）：

| 檔 | SHA-256 |
| --- | --- |
| `src/moto_copilot/sources/forecast.py` | `d40697806606f385396063dacc9cc2b8d8d76a9d953129037b96c87cd7de2966` |
| `tests/test_sources_forecast.py` | `bab0f547332d2b0d08fef53b012f8b87fb96f07cfa67194fc4dd267f916b9266` |

- 最終驗證：第 8.1 節（目標測試 `640 passed`；`tmp_path` 在 repo 內外各 `640 passed`）、第 8.3 節（突變 19 個全部被抓到）、第 8.4 節（FM-6 不變）、第 8.5 節（完整 pytest `15220 passed`）。

## 12. 沒有做的事

- 沒有讀或重新解析任何真實的回應，沒有讀 `../cwa-probe-raw/`，沒有送出任何請求，沒有讀 `.env`，沒有網路、API、LLM 或 GitHub 呼叫。
- 沒有修改 SRC-9 表以外的任何產品或測試檔、run record、Issue。
- 沒有 push、沒有開 PR、沒有在 `main` 上 commit。

## 13. Correction（cycle 1，CL-SRC-28、CL-SRC-29）

本節依 DA 的裁決追加（`derivation-spec-src.md` §13 CL-SRC-28、CL-SRC-29，commit `f0e53c4`；run record 事件 202、203；續派時 HEAD `c15e5bf` 之後）。上文沒有改動；與檔首「狀態」列、第 7 節 D-70-3 或第 10 節 C-1、C-3 不一致時以本節為準。仍是 cycle 1，在 R1 之前。

### 13.1 Contract reference（追加）

- **CL-SRC-28**（C-1）：合併後失去第二個時段的較短第一個時段**保留，不拒絕合併**。(2) 的規則（`ForecastLocation` 的核對，解析、合併的輸出與快照讀回共用）：比資料集長度短的時段必須是**該資料集**在此地點中時間最早的時段；它必須有**下一個時段**（依時間順序，不論資料集）——同一資料集時必須恰從它的結束開始，另一資料集時只要求不重疊；沒有下一個時段（地點中只有它）仍拒絕。K-1：只改這一項核對，`merge` 不另外處理。K-2：本節第 13.3 節的測試。
- **CL-SRC-29**（C-3）：「第一個時段」以資料集為單位，**確認** D-70-2；R-S9 不適用於 SRC-9（`planner/llm/` 的匯入閉包不含 `sources/forecast.py`）；C-6 的讀法正確。
- `derivation-spec-src.md` 在 `f0e53c4` 的 SHA-256（`git show b188dff:<path> | sha256sum`，LF）：`51f312979421b2479fb58596e22137817cacabf888002853c9ba41e27e6d98ee`（與 run record 事件 203 記的 `51f31297…98ee` 相同）；本 Executor 以全文讀取 §13 的 CL-SRC-28、CL-SRC-29 與 Decision 行。
- 可修改的檔：`src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`、本 worklog（只追加本節）。WX-2 的檔（`routes/boundary_import.py`、`tests/test_routes_boundary_import.py`、`issue-65.md`）與 `docs/review/ui-delta-review-20261120.zip` 不 stage。

### 13.2 Work performed 與 Artifacts

- **K-1**（`forecast.py`，717 → 733 行）：`_check_lengths` 改為 CL-SRC-28 (2) 的規則——第二個以後的同一資料集時段必須是完整長度（較短的只能是該資料集最早的）；較短的第一個時段在地點的時段序列中（依時間順序；以 `is` 找出它的位置）必須有下一個時段：同一資料集時 `after.start == first.end`，另一資料集時 `after.start >= first.end`；沒有下一個時段時拒絕。`merge`、`pop_for`、解析與快照的程式不變。模組說明（「Period lengths」一段加一句、合併一段的最後兩句改為 CL-SRC-28 的說法）、`ForecastLocation` 與 `merge` 的 docstring 同步；原本寫「`merge` raises ValueError」的句子刪除。
- **K-2**（`tests/test_sources_forecast.py`，1444 → 1513 行；358 → **362 個測試**）：見第 13.3、13.4 節。
- Commit **`b188dff`**（父 commit `8f7c3ef`；`9e62474..8f7c3ef` 是 Orchestrator、DA 與 WX-2 的 commit `c15e5bf`、`f0e53c4`、`cd3a99b`、`8f7c3ef`，都不碰本 Ticket 的兩個檔：`git diff --quiet ac1500e 8f7c3ef -- <兩個檔>` 成立）。`git diff --name-only 8f7c3ef b188dff` 只有這兩個檔；以 `git commit --only -m … -m … -- <兩個路徑>` 提交。兩個檔 `i/lf w/lf`。

| 檔 | SHA-256（`git show b188dff:<path> \| sha256sum`） |
| --- | --- |
| `src/moto_copilot/sources/forecast.py` | `dac45731fbb2168f9a52a2380ded828cf517bcc259464aa7f432388d34b44327` |
| `tests/test_sources_forecast.py` | `44af924c02894e003b2bbeedc4cc80c98e13949d2d01a44b12bb079184d203e1` |

### 13.3 AC → 測試（correction）

| 要求（CL-SRC-28 (3) K-2） | 測試 | 判定 |
| --- | --- | --- |
| 一週的回應較早取得、較短的第一個時段在 3 小時的涵蓋之前、它的第二個時段被捨去：合併成功，該時段保留實際起訖 | `test_src9_ac5_a_kept_short_first_week_period_without_its_second_period_is_kept[3]`（涵蓋從 h6、h9、h12 開始；一週的回應 `fetched_at` 早 6 小時；合併後的 `(start, end, hours, pop, dataset_id)` 逐一：`(h0, h6, 6, 40, F-D0047-091)`、兩個 3 小時、`(h18, h30, 12, 60)`；被捨去的第二個時段的 50 不出現；只在較短時段上的查詢是 `PopResult(40, "OK", …)`） | PASS |
| 中間的空檔查詢是 `OUT_OF_COVERAGE` | 同上（空檔逐一列出：h6 開始時 `h12..h18`；h9 時 `h6..h9` 與 `h15..h18`；h12 時 `h6..h12`；每個空檔中點的查詢是 `PopResult(None, "OUT_OF_COVERAGE", ())`；從較短時段跨進空檔的窗是 `OUT_OF_COVERAGE`、採用的時段只有較短的那一個；相接的情形（h6）跨過兩者是 `OK`） | PASS |
| 同一合併結果寫出再讀回仍被接受 | 同上（`snapshot_from_json`、`write_snapshot`／`read_snapshot` 於 `tmp_path` 讀回相等；JSON 中較短時段的 `hours` 是 6）；`test_src9_ac6_reading_back_a_merged_snapshot_checks_cl_src_28[4]` 的未修改對照 | PASS |
| 拒絕：較短的時段不是該資料集最早的 | `test_src9_types_the_period_length_and_the_position_rule`（合併形狀：3 小時 2 個、12 小時完整、12 小時較短、12 小時完整）；`test_src9_ac6_reading_back_a_merged_snapshot_checks_cl_src_28[the short period not the earliest of its dataset]`（讀回時最後一個 12 小時時段改成 6 小時）；既有的 `SRC9_WEEK_REFUSED`、`SRC9_FILE_REFUSED` 的同類案例 | PASS |
| 拒絕：下一個是同一資料集卻不相接 | `test_src9_types_…`（12 小時較短 h0..h6，下一個 12 小時 h18..h30）；`…merged_snapshot_checks_cl_src_28[the next period of the same dataset not adjacent]`（讀回時拿掉兩個 3 小時時段）；既有的空隙案例 | PASS |
| 拒絕：與下一個（另一資料集）重疊 | `test_src9_types_…`（12 小時較短 h0..h6，下一個 3 小時 h5..h8）；`…merged_snapshot_checks_cl_src_28[the short period overlaps the next 3-hour period]`（讀回時較短時段的結束延到 h10、`hours` 10） | PASS |
| 拒絕：地點中只有它 | `test_src9_types_…`（只有 12 小時較短 h3..h9；以及兩個 3 小時之後最後一個是較短的 12 小時、沒有下一個時段）；`…merged_snapshot_checks_cl_src_28[the short period alone in the location]`；既有的 `only one period, shorter` 與 `only the short period left` | PASS |
| 接受：下一個是另一資料集，相接或有空檔、不重疊 | `test_src9_types_…` 的三個接受案例（相接、空檔 2 小時、只有一個 3 小時的下一個時段） | PASS |
| 解析的行為與之前相同（CL-SRC-28 (2) 最後一句） | 第 1～3 節的 SRC-9 解析測試全部不變而通過（AC(1)～(3)、`SRC9_WEEK_REFUSED[30]`、`SRC9_SHORT_REFUSED[18]`） | PASS |

### 13.4 改寫的既有斷言（CL-SRC-13）

`git diff -U0 9e62474 b188dff -- tests/test_sources_forecast.py` 中被刪除的行只有下列（以及 `_period_edit` 的 4 行：**原文不變，只往前搬**，因為新的 `SRC9_MERGED_FILE_REFUSED` 在原位置之前用到它）：

| 既有斷言（cycle 1 本 Ticket 自己加的） | 改寫 | 依據 |
| --- | --- | --- |
| `test_src9_ac5_a_kept_short_first_week_period_without_its_second_period_is_refused[3]`：較短的一週時段在涵蓋之前、第二個被捨去時 `pytest.raises(ValueError)` | 改名為 `…_is_kept[3]`，斷言合併成功與第 13.3 節前三列的內容；最後的對照（涵蓋在之後時第二個時段保留）原樣保留 | CL-SRC-28 (1)、(3)：「把現在『合併時拒絕』的測試依本條改寫」 |
| `test_src9_types_the_period_length_and_the_position_rule` 拒絕清單中的 `(LONG h0..h6, SHORT h6..h9, LONG h18..h30)` | 從拒絕清單移到新的接受清單（`ForecastLocation(...).periods == periods`）；同一清單另加 CL-SRC-28 的 5 個拒絕案例 | CL-SRC-28 (2)：較短的 12 小時時段的下一個是 3 小時的時段，不重疊即可 |

SRC-4、SRC-8 的既有測試與第 8.1 節列出的 9 處長度斷言都沒有改動。沒有新增 skip／xfail。

### 13.5 突變（新程式上重跑 19 個，另加 CL-SRC-28 的）

腳本 `…/scratchpad/src70/mutate2.py`（SHA-256 `00b5c3fa353e053a98a2e96c1dddc3bda46bf2ac8ee1cef11e44074b09259e98`）與第 8.3 節的框架相同（複本 `work2/`，每個取代的原文恰出現一次，位元組還原；`imports_copy: true`、未突變 `362 passed`、`-k src9` `90 passed`、`restored_copy_equals_repo: true`、`repo_unchanged: true`）。第 8.3 節的 19 個在新程式上重跑：程式文字已改的 M04、M05、M06、M11、M19 改對應到新的核對（意義不變），其他原樣。結果（`mutation-results-correction.json`，SHA-256 `aa378aac843dd57a0c18d27945c262bb5ea44ca651769a8dc4034aa4987a92cd`）：**22 個非等價的突變全部被抓到，整個檔與只跑 SRC-9 的測試都抓到**；M23 是等價突變，沒有被抓到（預期）。

| # | 突變 | SRC-9 測試的失敗數 |
| --- | --- | --- |
| M01～M03 | 第 8.3 節 AC(7) 指定的三個（任何位置的較短時段、`hours` 寫成資料集長度、值按比例換算） | 23、26、18 |
| M04 | 同一資料集的下一個時段的開始不與較短時段的結束比對 | 7 |
| **M05**（派工指定） | **同一資料集的下一個時段不要求相接**（只拒絕重疊） | 7 |
| **M06**（派工指定） | **沒有下一個時段的較短時段被接受** | 8 |
| M07～M10 | 長於資料集長度、不是整數小時、長度 0、長度 0 或負被接受 | 8、8、5、5 |
| M11 | 改成同一資料集的最後一個可以較短 | 35（另 3 個 error） |
| M12、M13 | 讀回時不核對 `hours`；較短時段被往前延長 | 2、60 |
| M14 | 合併時保留 3 小時涵蓋之內的較短一週時段 | 4 |
| M15 | 規則只在解析中核對 | 8 |
| M16、M17 | 涵蓋與採用以「結束減資料集長度」計 | 2、1 |
| M18 | 規則以整個地點計，不分資料集（CL-SRC-29 的另一種讀法） | 3 |
| M19 | 較短的第一個時段一律拒絕（SRC-4 的行為） | 35（另 3 個 error） |
| **M20**（派工指定） | **下一個時段是另一資料集時也要求相接** | 7 |
| M21 | 下一個時段取成同一資料集的第二個（cycle 1 的行為，CL-SRC-28 未套用） | 8 |
| M22 | 下一個時段取成時間上的前一個 | 31（另 3 個 error） |
| M23（等價） | 另一資料集的下一個時段的不重疊核對被拿掉 | 0：`ForecastLocation` 既有的時間順序核對（`after.start < before.end` 即拒絕）先拒絕任何重疊，所以這一項核對是重複的保護，拿掉它不改變行為。保留它是為了讓 CL-SRC-28 (2) 的每一句在 `_check_lengths` 中都有對應 |

### 13.6 其他驗證

- 主 checkout 的目標測試（commit 前，工作目錄與 `b188dff` 相同）：`tests/test_sources_forecast.py` 與 `tests/test_sources_fuel_val2.py` **`644 passed`**；`--basetemp` 在 repo 之內（執行後刪除）與 repo 之外（scratchpad）各 **`644 passed`**。
- FM-6：`code_fingerprint(".")` 與 `FM-20261120-01.json` 的 `code.files` 相同（16 個檔），`manifest_violations` 是 `[]`；兩個 `prompts.py` 不變（`git diff --quiet HEAD -- …` 成立）。私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 完整 pytest：第 13.7 節。
- 合成資料只在測試檔內；沒有讀 `../cwa-probe-raw/` 或任何原始回應；沒有網路、API、LLM 或 GitHub 呼叫；沒有讀 `data/` 或 `.env`；沒有執行 `experiments/` 下的腳本。
- H-4：CL-SRC-28 的接受只保留氣象署給的時段與值；空檔是 `OUT_OF_COVERAGE`（UNKNOWN），不補值、不延長（第 13.3 節第 2 列；M13、M16、M17）。H-3：說明文字只改為 CL-SRC-28 的規則，沒有新增「官方」「警特報」等陳述；既有的 `test_ac7_*` 與 `test_src9_the_module_cites_cl_src_25…` 通過。

### 13.7 完整 pytest（由 `b188dff` 建立的 LF worktree）

- Worktree：`git -c core.autocrlf=false worktree add --detach D:/nchu/2026/AIoT/git_repository/pt70c b188dff`（repo 之外、沒有分支；`i/lf w/lf`）；venv 依 D-70-7 離線建立（`--without-pip`＋`.pth` 指向主 `.venv`；`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；`moto_copilot.sources.forecast` 由 `pt70c\src` 載入）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（預設的暫存根目錄，不在 repo 之內）；2026-11-28 14:50:59 開始、14:59:38 結束（+08:00），背景執行、等到結束通知。結束時 HEAD 仍是 `b188dff7eefa99f98980161482abeb2b43bc4aee`，`git status --short` 是空的。
- 結果：**`15390 passed in 517.05s (0:08:37)`**，exit 0；FAILED、ERROR、skipped、xfail、xpass 都是 0。輸出 `…/scratchpad/src70/full-pytest-correction.txt`（SHA-256 `d48a6649de877fa25848d9dff9a2c59f17a032380fc974d7c1f8d773e24518fd`，不進 git）。總數比第 8.5 節多 170：本 correction 的 4 個與 WX-2（`8f7c3ef`）等其他 commit 的測試。
- 之後以 `git worktree remove --force` 移除，目錄已不存在。

### 13.8 Binding、concerns 與 remaining work

- Binding：同一個 Executor assignment 續派（agentId `a7ea55bfc1d2ec95e`）；自我觀測：worklog commit 之前該 agent 的 `.jsonl` 是 {(`claude-opus-5-5`, `high`): 178 則}，只有一個元素（正式核對以派工者為準）。沒有 bounded assignment，沒有 escalation 或替代。

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-28**：保留、不拒絕合併；以 K-1、K-2 修正（本節）。D-70-3 由本節取代 | `f0e53c4` |
| C-3 | **由 DA 寫定為 CL-SRC-29**：D-70-2 的讀法確認；R-S9 不適用於 SRC-9 | `f0e53c4` |
| C-6 | **CL-SRC-29 (3)**：讀法正確（WX-4 取採用的 `ForecastPeriod.hours` 的最大值） | `f0e53c4` |
| C-2、C-4、C-5 | 不變，交 R1 或 Orchestrator（第 10 節）。C-4（真實回應的重新解析 NOT RUN，TI-P2-1）仍成立 | 第 10 節 |
| C-7（新） | [Reviewer，資訊] M23 是等價突變：另一資料集的下一個時段的不重疊核對與既有的時間順序核對重複（第 13.5 節） | 本節 |

- 受審 subject 改為 **`b188dff`**（`ac1500e` 之後的 correction；兩者的差別只有本節所述）。Remaining work：independent audit（R1，subject `b188dff`）；SPEC-SRC v2 的 SIA；結案之後 TI-P2-1。

## 14. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 211 之後，HEAD `16192f5`）；上文沒有改動。與檔首「狀態」列、第 10 節或第 13 節不一致時以本節為準。

### 14.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-70-c1-r1.md`（commit `7b9bae9`，SHA-256 `b2704e10bf6d69ae4bb58cece1b47f1370f5c3242267d7e4e6109c7766e2ff7c`，本 Executor 以 `git show 7b9bae9:<path> | sha256sum` 核對相同）；`primary_reviewer`：agy `gemini-4-neon-medium`（fresh，worktree `ag70r1`，HEAD `9b31024`，BASE `ddf76b8`；派工是 run record 事件 207）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行核對：兩個實作 commit 只改兩個受審檔、`b188dff..9b31024` 兩檔沒有變更、blob SHA-256 與第 13.2 節相同；目標測試兩輪（`362 passed`，沒有 skip／xfail 標記）；私有資料閘門（0）；FM-6（16 個檔相同、`manifest_violations` 是 `[]`）與兩個 `prompts.py` 不變；`merge` 的函式本體在 `ddf76b8` 與 `b188dff` 之間以 AST 比對相同（只有 docstring 加一句）；CL-SRC-13 的既有斷言（只改寫第 13.4 節的兩處、`_period_edit` 原文搬移）；AC(1)～(8)、CL-SRC-28／29 與 H-4、H-3 的最低核對；以及 11 項獨立突變（10 項非等價全部被抓到，MUT-11 重現 M23 是等價突變）。
- Reviewer 記為 NOT VERIFIED／NOT RUN 的項目：agy 派工與 Executor 的 binding 證據（由派工者核對；run record 事件 211 記錄 Executor `a7ea55bfc1d2ec95e` 是單一值）；完整 pytest（agy sandbox 中不執行；本 worklog 第 8.5 節的 `15220 passed`（`ac1500e`）與第 13.7 節的 `15390 passed`（`b188dff`）是 Executor 的證據，派工者在 P8 之後另行執行）；真實回應 `run3/02-F-D0047-023.json` 的離線重新解析（TI-P2-1）。R-S9 依 CL-SRC-29 (2) 不適用。
- **最終受審 subject：實作 commit `ac1500e`（cycle 1 初版）＋ `b188dff`（R1 前依 CL-SRC-28、CL-SRC-29 的 targeted correction）**，兩者都只含 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`。R1 之後沒有 correction，subject 不變：`git diff --quiet b188dff 16192f5 -- <這 2 個檔>` 成立。之後屬本 work item 的 commit 只有 `docs/governance/records/` 下的紀錄（`9e62474`、`28c0447` 與本節）；其間交錯的 WX-2、#63、W-SRC-STATIONS-CONVERT、DA 與 run record 的 commit 不屬本 subject。

### 14.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-28**：合併後失去第二個時段的較短第一個時段保留，不拒絕合併；下一個時段是同一資料集時必須相接、另一資料集時只要求不重疊；地點中只有它仍拒絕；空檔是 `OUT_OF_COVERAGE`。以 targeted correction `b188dff`（K-1、K-2）實作，R1 判定 PASS。D-70-3 由它取代 | `derivation-spec-src.md` §13 CL-SRC-28（`f0e53c4`）；本 worklog 第 13 節；`issue-70-c1-r1.md` 第 3.1 節 |
| C-2 | **Within contract**（R1 判定）：`STRUCTURE_CASES["period of 2 hours"]` 與 `test_src8_h4_…[NANTOU_12H, 3-hour periods]` 改由新的核對拒絕，斷言在 (2) 之下仍然精確，依 CL-SRC-13 不改寫 | `issue-70-c1-r1.md` 第 5 節 |
| C-3 | **由 DA 寫定為 CL-SRC-29**：「第一個時段」以資料集為單位（D-70-2 的讀法確認）；R-S9 不適用於 SRC-9 | `derivation-spec-src.md` §13 CL-SRC-29（`f0e53c4`） |
| C-4 | **NOT VERIFIED／NOT RUN**（R1 同記）：真實 `F-D0047-023` 回應在 SRC-9 之後能否解析、它的第一個時段是否恰結束於第二個時段的開始。見 TI-70-1 與第 14.4 節 | `issue-70-c1-r1.md` 第 7 節 |
| C-5 | 資訊；已結：完整 pytest 的 venv 是離線的（`--without-pip`＋`.pth`），與 #63 的 C-12 相同；派工者在 correction 的派工中照此指示 | run record 事件 203、207 |
| C-6 | **Within contract**（R1 判定；DA 在 CL-SRC-29 (3) 確認讀法）：`ForecastPeriod.hours` 是實際長度，`ForecastSource.hours`／`resolution_h` 是資料集的長度。見 TI-70-3 | `issue-70-c1-r1.md` 第 5 節；CL-SRC-29 (3) |
| C-7 | **確認成立**（R1 判定，MUT-11 獨立重現）：M23 是等價突變——`ForecastLocation` 的時間順序核對先拒絕任何重疊；保留該分支使程式與 CL-SRC-28 (2) 的條文逐句對應，不需要移除 | `issue-70-c1-r1.md` 第 4、5 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 14.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-70-1（TI-P2-1、C-4） | 結案之後，在 W-SRC-PROBE-2 的 worklog 另記一節：以 CL-SRC-27 的做法（從 `git -c core.autocrlf=false archive` 的匯出載入已審查的解析器）**離線**重新解析 `../cwa-probe-raw/run3/02-F-D0047-023.json`，記錄成功與否、地點數、時段數、第一個時段的長度分布；不送出新的請求；該節另做 audit。被拒絕（`structure`）時依 CL-SRC-16 (3) 停止並 route 至 DA | Orchestrator（之後的 Executor 與 audit） |
| TI-70-2（CL-SRC-28 (4)） | W-E2-WX 不需要限制兩份回應的取得間隔；它的 worklog 記錄 3 小時與 1 週兩份回應的**取得時刻** | W-E2-WX 的 Executor |
| TI-70-3（C-6、CL-SRC-29 (3)） | WX-4 的 `forecast_resolution_h` 依 DD-WX-6 取採用的 `ForecastPeriod.hours` 中最大的值（6 小時與 12 小時的時段一起採用時是 12），不取 `ForecastSource.hours` 或假設資料集的長度 | WX-4 的 Executor |

### 14.4 NOT VERIFIED

- 真實 `F-D0047-023` 回應的第一個時段是否恰好結束於第二個時段的開始、長度是否是整數小時（W-SRC-PROBE-2 worklog 只記錄 6 小時與 12 小時的長度）：**NOT VERIFIED**，由 TI-70-1 的離線重新解析確認。本 Ticket 的 PASS 只指對合成資料的測試與 R1，不是真實回應的解析結果。

### 14.5 Remaining work

- Executor 的工作已完成。完整 pytest 由派工者在 P8 之後執行（run record 事件 211）；本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；SPEC-SRC v2 的 SIA 包含 SRC-9；push、PR、合併保留給 acceptor（RB-1）。
- Binding：本節由同一個 Executor assignment 續接（agentId `a7ea55bfc1d2ec95e`）；自我觀測：寫本節時該 agent 的 `.jsonl` 是 {(`claude-opus-5-5`, `high`): 188 則}，只有一個元素；正式核對以派工者為準。沒有使用 bounded assignment，沒有 escalation 或替代。
- 本節沒有網路、API、LLM 或 GitHub 呼叫；沒有讀 `data/`、`.env` 或 `../cwa-probe-raw/`；沒有執行任何腳本。本節的 commit 只含本 worklog。
