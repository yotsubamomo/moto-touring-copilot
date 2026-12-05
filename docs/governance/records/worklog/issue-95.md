# Worklog — Issue #95（CONF-8）：SCONF-AC2 的整合測試（SPEC-CONF v1）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-8（GitHub Issue #95），SPEC-CONF v1 的第八張 Ticket（§24.1，CL-CONF-21），cycle 1；DA 對 SPEC-CONF Spec Integration Audit（cycle 1、R1）的 SIA-SCONF-01 的處置（`decision-20261204-spec-conf-sconf-ac2.md` §2.3：新增 Formal Ticket） |
| Lane | Formal（`derivation-spec-conf.md` §24.1；OC-1 Run 7） |
| 高風險類別 | **H-3**、**H-1**（保守標示，測試面）；H-2、H-4 不涉及（第 0 節） |
| 狀態 | **DONE**（self-verification；independent audit R1 由 Orchestrator 依 Bindings 第 3.7 節派工） |
| 起點 | branch `oc1-run7-e2`，派工 HEAD `73282f95726d339df24106257c8f2086a0dbd6c0`（Ticket 的基線） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4；DA 裁決第 4 節）

| 類別 | 判定 | 本 work item 的做法與核對 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及（保守標示，測試面）** | 測試經 `app/main.py --config` 執行持有金鑰讀取路徑的入口，不修改任何讀取憑證的程式。`ENTRY_ENV_FILE` 一律由 `via_main` 換成 `tmp_path` 中只含假金鑰 `sk-test-not-a-key` 的 `.env`，環境中也只設假金鑰；autouse `guard` 先刪除開發者環境中的 `ANTHROPIC_API_KEY`、`ANTHROPIC_BASE_URL`。假金鑰不出現在畫面（`page_strings`）、session state（含元件狀態，`session_values`）、標準輸出與標準錯誤（`capsys`）（AC(9)）。repo 根目錄的 `.env` 沒有被開啟：情境期間以直譯器的 `open` audit 事件記錄開啟的路徑，斷言沒有任何路徑是 repo 的 `.env` 或在 `data/` 之下（AC(10)）。沒有建立真的 Anthropic client：`client_factory` 一律注入（`factory_calls` 恰好一次、選項是 `base_url`、`max_retries`、`timeout`），`anthropic.Anthropic` 的計數為 0。沒有網路、沒有 API 呼叫、沒有花費 |
| H-2 私有騎乘資料與位置 | 不涉及（判定 3.2 第 4 項：可證明的合成資料） | 只用 `tests/product_synthetic.py`、`tests/test_product_route_tools.py`、`tests/test_app_product_entry.py` 既有的合成產生器在 `tmp_path` 產生的資料；不寫 GPX；新檔與本 worklog 沒有座標、行程代號或騎乘日期。LM-6 對每一份 `user_text` 仍檢查（AC(7)） |
| H-3 實驗與宣稱的誠信 | **涉及**（判定 3.3 第 3 項：驗收陳述的證據與其用語） | 新檔的模組說明與本 worklog 寫明下面「H-3 的陳述」各項；`test_ac13_the_module_text_says_what_the_results_are_not` 檢查模組說明含這些陳述 |
| H-4 決策關卡的 fail-closed 語義 | 不涉及（§3.4：只新增測試而不改產品程式） | 沒有修改 `src/`、`app/` |

**H-3 的陳述**（AC(13)）：

- Planner 的回覆是腳本化的（注入的假 client 對每一步回固定的文字）；結果只顯示程式怎麼處理這些回覆，不是語言模型的行為。
- 這不是 AB-1 的實際執行，不是 W-LIVE-2 的結果，也不是 E2 的結果；AB-1 不因本測試記為 PASS。
- 路線是合成的：幾何是編造的，不是所寫地點之間的實際道路。
- 知識庫條目是合成的，不是任何公開出處的摘要。
- 規劃在 Snapshot Mode 進行，輸入是固定的資料快照；結果不稱為即時或真實的執行。

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §6.0、§24 的 CL-CONF-21（§24.1）與 CL-CONF-22）→ DA 裁決 `decision-20261204-spec-conf-sconf-ac2.md`（第 2～4 節）→ Issue #95。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`derivation-spec-conf.md`（§6.0、§24、§24.1） | `6af9a005ea3f2626d090c6ecdfc95e1aaa63dc42ac15eaf65a5f11255a876355`（`4437092`） |
| DA 裁決 | `decision-20261204-spec-conf-sconf-ac2.md` | `c4f93a34b039e4ac86a74e44f1723716372d52f5ab35dd91234caffbb702eac5`（`4437092`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md`（m9） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #95（OPEN，沒有 comment） | Body SHA-256 `28f97db5bdaf1568a96b9a43221caec447a53e1d0c6f1ab4c6b46cb53b6769a1`（`gh issue view --json body` 的 UTF-8 原值，與派工的值相同；去掉結尾換行是 `d94a6940c2e867cf04d8e0e2bd2f7fe01042019ecd7db0f846e89ec6fa5fe25d`）；以 `gh` 唯讀讀取，沒有修改 |

**派工的檔案範圍**：只新增 `tests/test_conf_integration.py`（UTF-8、無 BOM、LF）與本 worklog。`src/`、`app/`、全部既有測試、`experiments/`、其他紀錄都不修改（§24.1「§6.0 的讀法」）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外）。
- Bounded assignments：沒有派工。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具無法啟動（harness 的 set-up 超過 Windows 的命令長度），全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾；Grep 都指定 `src/`、`app/`、`tests/`、`docs/` 下的路徑；沒有讀、列出或搜尋 `data/` 或 `.env`；沒有連網、沒有呼叫任何 API 或 LLM；沒有執行 `experiments/` 下的腳本。

## 3. Work performed

**新增** `tests/test_conf_integration.py`（6 個測試）：

| 測試 | 內容 |
| --- | --- |
| `test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode` | **SCONF-AC2 的證據**。AppTest 執行 `app/main.py`，`sys.argv = ["main.py", "--config", <設定檔>]`（`via_main`）；填表（`test_app_product_entry.fill` 與 `TEXT_ROUND`），在按「規劃」之前把 `F.K_SNAPSHOT` 的開關打開，按一次「規劃」；之後執行共用的資料檢查與畫面檢查（第 4 節） |
| `test_ac8_the_control_without_apptest_has_the_same_data` | AC(8) 的對照：`load_backend` → `new_context` → `run.start_plan`，同一個資料檢查函式 `check_data`。不是 SCONF-AC2 的證據 |
| `test_ac10_the_network_guard_and_the_client_counter_are_in_effect` | AC(10)：socket 的兩種連線都拋出 `NetworkUsed`、Windows 上 `socketpair` 是 loopback 版本、`anthropic.Anthropic` 被計數、兩個環境變數不存在 |
| `test_ac10_the_open_record_sees_a_file_and_refuses_the_env_name` | AC(10)：開啟紀錄確實記到 `tmp_path` 的檔；`check_opens` 對 repo 的 `.env` 與 `data/` 之下的**路徑字串**會失敗（只比較字串，沒有開啟任何檔） |
| `test_ac13_the_module_text_says_what_the_results_are_not` | AC(13)：模組說明含 H-3 的各項陳述 |
| `test_the_file_is_utf8_without_bom_and_lf` | 檔是 UTF-8、無 BOM；`app_support.assert_committed_lf` |

匯入（不修改）的既有輔助：`test_app_product_entry`（`via_main` fixture、`store_round_trip`、`understand`、`fill`、`plan`、`TEXT_ROUND`、`check_wording`、`session_values`、`_URL`、`_Obj`）、`test_app_results`（`allowed`、`leaves`、`plain`、`text_of`、`table_rows`、`table_columns`）、`app_support`（`apptest_socketpair`、`no_network_no_llm`、`page_strings`、`walk`、`STUB`、`NetworkUsed`、`loopback_socketpair`、`assert_committed_lf`、`ROOT`）、`product_synthetic`、`test_product_route_tools`（`World`）。模組以別名匯入（`APE`、`TAR`、`RTT`）；沒有匯入名稱以 `test_` 開頭的物件，沒有 `from … import *`。

新檔自己的輔助：腳本化 client `ScriptedClient`（UNDERSTAND → `understand("round_trip")`；`EXPLAIN_KB_SYSTEM` → `{"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": ["KB-SYN-RAIN"]}`；REPLAN → `{"changes": []}`；其他 system（含 `prompts.EXPLAIN_SYSTEM`）記入 `unexpected` 並拋出，`check_the_requests` 斷言 `unexpected == []`；每一個請求都記錄）；世界 `World`；開啟紀錄 `Opens`（`sys.addaudithook` 的 `open` 事件，只在 `with` 區塊內記錄，可巢狀）；天氣表的 run 與儲存格 `runs_of`、`expected_cells`；結果區 `result_area`、`area_strings`。

**沒有修改**：`src/`、`app/`、任何既有測試、`experiments/`、凍結檔（FM-6、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`）、其他紀錄。**修改的既有斷言：沒有**（只新增檔）。

## 4. AC → 測試

AppTest 測試是 `test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode`（下表簡稱 **SCONF-AC2 測試**）；對照是 `test_ac8_the_control_without_apptest_has_the_same_data`（簡稱 **對照**）。括號中是新檔中的檢查函式。

| AC | 測試（檢查函式） | 結果 |
| --- | --- | --- |
| (1) 世界與入口 | SCONF-AC2 測試（`World`：`RTT.World` ＋ `P.store_template` ＋ `APE.store_round_trip`，`road_events` 為 null（斷言），`planner` 是 `cap_usd` 3.0 與 `P.REFERENCE`；`via_main`：`ENTRY_ENV_FILE` 換成 `tmp_path` 的 `.env`、環境設假金鑰、`load_backend` 只補上腳本化 `client_factory` 與合成時鐘、`st.cache_resource` 前後清除）。斷言 `load_backend` 被呼叫一次、回傳 `ConfiguredBackend`、`readiness() == ()`、`env_file` 是 `tmp_path` 的 `.env`；`ConfiguredBackend.live_routing is True`（沒有修補）；開關 `proto.disabled is False`、原本是關的，設為 True 之後保持 True，畫面沒有 TX-CONF-SNAPSHOT-ONLY | PASS |
| (2) 規劃 | SCONF-AC2 測試：`start_plan` 恰好一次，其 `PlanForm` 等於對照的 `plan_form()`；`S.OUTCOME` 是 `run.PlanOutcome`；`check_ac2_the_plan`（`result_kind` `plan`、`round_trip`、`routing`、`data_mode` `snapshot`、推薦候選 `CONDITIONAL`）；`check_the_requests`（沒有未腳本化的 system、UNDERSTAND 一次、沒有 `EXPLAIN_SYSTEM`、`client_factory` 恰好一次）；guard（沒有 socket、`anthropic.Anthropic` 計數 0）。對照同上的資料部分 | PASS |
| (3) Schema | 兩個測試（`check_ac3_the_schema`：`validate_plan_response(result) == []`） | PASS |
| (4) Evidence | 兩個測試（`check_ac4_the_evidence`：沒有重複；沒有 `EV-ROAD`；五個代號的列依序是 `EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`；每一個候選每一條規則的 `evidence_ids` 都在其中；推薦候選規則 1 含 `EV-DUSK`；規則 4 `UNKNOWN`、`evidence_ids == []`） | PASS。執行結果的順序與 AC 的字面期望相同（全部列：`EV-ETA`、`EV-PROFILE`、`EV-ROUTE`、`EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`），停止條件不成立 |
| (5)(a) 資料：回程是規則 3 的範圍 | 兩個測試（`check_ac5a_the_return_is_rule3s_range`、`legs_of`；方法見第 5 節） | PASS（去程 `seg_index` 0～2、回程 3～5） |
| (5)(b) 畫面：天氣表 | SCONF-AC2 測試（`check_ac5b_the_weather_tables`：天氣區的組名依序恰好是 `**去程**`、`**{TX_WX_GROUP_RETURN}**`，各接一個 Dataframe，天氣區恰好兩個 Dataframe；欄名依 DD-CONF-12 (2)；「區段」欄涵蓋的 `seg_index + 1` 集合分別等於 (a) 的去程 {1,2,3} 與回程 {4,5,6}；每一列的每一格等於新檔自己的 `runs_of`／`expected_cells`，沒有使用 `mtc_app.results` 的 `weather_row`、`weather_runs`、`weather_groups`） | PASS |
| (6) 畫面數值的追溯 | SCONF-AC2 測試（`result_area`、`area_strings`、`check_ac6_every_number_traces_to_the_result`；第 7 節） | PASS |
| (7) 知識庫出處（KB-2） | 兩個測試（`check_ac7_the_knowledge_source`：EXPLAIN_KB 的請求至少一次，每一次 `kb_excerpts` 的 `doc_id` 依序是 `["KB-SYN-RAIN"]`、每一項的鍵只有 `doc_id`、`excerpt`；`planner_text_status` `attached`、`planner_text` 是腳本的文字；`citations` 等於字面值，也等於由 `kb_doc()` 條目欄位組成的期望值；每一筆 citation 的代號是送出的 excerpt 之一；每一份 `user_text` 通過 LM-6 且不含條目的 `source.url`）；SCONF-AC2 測試另有畫面部分（`check_ac7_the_sources_on_the_screen`：試算結果 tab 恰好一個 `**出處**`，其後的 Markdown（去掉跳脫）含 `"- " + 標題 + T.TX_LIST_SEPARATOR + 位置`；`planner_text` 的 Markdown 與 `T.TX_PLANNER_SUPPLEMENT` 的 Caption 都在） | PASS。執行結果與 AC 的字面期望相同，停止條件不成立 |
| (8) 對照 | 對照（PlanForm 見第 6 節） | PASS |
| (9) 用語與金鑰 | SCONF-AC2 測試（`check_ac9_wording_and_key`：`page_strings(at)` 的每一行通過 `APE.check_wording`（含 CL-CONF-8 的警特報規則）且不含「一週」；假金鑰不在畫面、session state（含元件狀態）、標準輸出與標準錯誤） | PASS |
| (10) 隔離 | autouse `guard`（`apptest_socketpair` → `no_network_no_llm`；刪除 `ANTHROPIC_API_KEY`、`ANTHROPIC_BASE_URL`；清空 `STUB`；結束時計數為 0）；`test_ac10_the_network_guard_and_the_client_counter_are_in_effect`；開啟紀錄：SCONF-AC2 測試與對照斷言 `start_plan` 之中開啟的檔都在 `tmp_path` 之下或是模組檔，情境全程沒有開啟 repo 的 `.env` 或 `data/` 之下的檔（第 8 節）；`test_ac10_the_open_record_sees_a_file_and_refuses_the_env_name` | PASS |
| (11) 突變 | 第 9 節 | 7 個突變全部被抓到 |
| (12) 不修改與完整測試 | 第 10、11 節 | 見第 10、11 節 |
| (13) 用語（H-3） | 模組說明；`test_ac13_the_module_text_says_what_the_results_are_not`；本 worklog 第 0 節 | PASS |

**SCONF-AC2（依 CL-CONF-22）(a)～(g) → 測試**（證據都是 SCONF-AC2 測試；對照只重跑資料部分）：

| CL-CONF-22 | 測試與檢查 |
| --- | --- |
| (a) CONF-5 的合成世界，沒有情境檔 | SCONF-AC2 測試（`World`；`road_events` 為 null 的斷言；`check_ac4_the_evidence` 的「沒有 `EV-ROAD`」與規則 4 `UNKNOWN`） |
| (b) `app/main.py --config` 的 AppTest、Snapshot Mode、按一次「規劃」、`plan`、`round_trip` | SCONF-AC2 測試（`via_main` 與 `sys.argv`；開關由測試打開、`live_routing` 沒有修補；`start_plan` 一次；`check_ac2_the_plan`） |
| (c) `validate_plan_response(result) == []` | SCONF-AC2 測試（`check_ac3_the_schema`） |
| (d) 規則 1～4 的 Evidence 順序 | SCONF-AC2 測試（`check_ac4_the_evidence`） |
| (e) 天氣表的回程是規則 3 的範圍 | SCONF-AC2 測試（`check_ac5a_the_return_is_rule3s_range`、`check_ac5b_the_weather_tables`） |
| (f) 說明有知識庫的出處（KB-2） | SCONF-AC2 測試（`check_ac7_the_knowledge_source`、`check_ac7_the_sources_on_the_screen`） |
| (g) 畫面上的每一個時間、距離、百分比可追溯到 PlanResult | SCONF-AC2 測試（`check_ac6_every_number_traces_to_the_result`、`check_ac5b_the_weather_tables`） |

## 5. AC(5)(a) 的判定方式與它為什麼獨立

回程的路段以 `moto_copilot.routes.segmenting.segment_route`（`routes` 的公開函式）對 `test_app_product_entry.store_round_trip` 採用並存入的 `AdoptedRoute` 切段得到：SG-1 規定來回行程的 legs 依序是 `outbound`、`return`，SG-6 規定 `seg_index` 去程是 0～n_out−1、回程是 n_out～n−1，所以 `legs[0]` 的 `first_seg_index`、`n_segments` 是去程的路段，`legs[1]` 是回程的路段。測試先斷言 PlanResult 的 `route.route_id` 與 `route.snapshot_id` 等於這條 `AdoptedRoute` 的值（證明是同一條路線），兩個 leg 的方向是 `["outbound", "return"]`、兩者都非空，而且去程加回程恰好是 `0～len(weather)−1`；之後斷言每一段的 `in_rule3_range` 恰好等於「該段在回程之中」。

`category_scheme` 用固定的合法字串 `curv-tercile-0-0`：SG-3 的切段只依距離（`IngestParams` 的 1000 m／300 m），與類別門檻無關（SG-4 只決定分類），所以任何合法的 scheme 都得到與 Planner 相同的路段邊界。

**獨立性**：判定只讀路線的幾何（legs 與點），不讀 `in_rule3_range`、不讀 `weather` 的其他欄位、不使用 `mtc_app.results`，也不使用 `validator.judge_rule3` 或 `planner/rule3_provider.py`（兩者是 `in_rule3_range` 的來源）。突變 M3b（第 9 節）把 `judge_rule3` 的來回範圍反轉而讓 Planner 自己的交叉檢查仍然一致，結果被這個判定抓到，證明它不是循環的。

## 6. AC(8) 的 PlanForm

對照的 `plan_form()`：`PlanForm(plan_date=P.PLAN_DATE, earliest_departure=<P.PLAN_DATE 06:00 +08:00>, latest_arrival=<P.PLAN_DATE 17:00 +08:00>, start_fuel_pct=80.0, trip_type=None, free_text=APE.TEXT_ROUND, target_gpx_ref=None, target_gpx_turnaround_km=None, data_mode="snapshot")`。這是 `mtc_app.form.compose`（FI-4）由 `test_app_product_entry.fill(at, TEXT_ROUND)` 設定的欄位組成的值：日期與兩個時刻在 `+08:00` 合成 datetime、出發油量 80.0、行程型態沒有選（`None`，由自由文字決定）、目標路線 GPX 的路徑是空的（`read_target_gpx("")` → `FormExtras(None, None)`）、Snapshot Mode 打開 → `snapshot`。**等值的核對**：SCONF-AC2 測試把 `run.start_plan` 包起來記錄頁面實際送出的 `PlanForm`，斷言它 `== plan_form()`，所以對照用的就是 AppTest 規劃的同一個 PlanForm。對照的 `new_context(request_id="c" * 32, now=P.NOW)`（頁面的 `request_id` 是隨機的 `uuid4().hex`，不影響 Evidence、規則或天氣）。

## 7. AC(6) 的結果區、允許集合與固定文字的例外

- **結果區**（`result_area`）：`walk(at._tree)` 的順序中位於 key `F.K_PLAN` 的按鈕（恰好一個）之後的全部節點，加上按鈕之前的 PG-3 標籤（值是 `LABEL_SNAPSHOT`／`LABEL_LIVE`／`LABEL_SIMULATED` 的 badge Markdown；斷言恰好一個且是「資料快照」）與 U-9 的 Caption（起點是地標，斷言沒有）。
- 先斷言：結果區的 Metric 恰好是「里程」與四張卡片（`最晚的可行出發時間`、`典型抵達`、`保守抵達`、`時間餘裕`）；結果區有 `T.TX_CONF_OSM` 的 Caption；兩個 tab 的每一個 Table／Dataframe 都在結果區之中；結果區有兩個 Tab；結果區以外沒有 Tab、Dataframe，也沒有上述五個標籤的 Metric（Profile 區塊的三個 Metric 與其 Table 在結果區以外，依 BE-4 不在範圍內）。
- 掃描（沿用 `tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field` 的規則，允許集合是該檔的 `allowed(result)`）：結果區字串中的每一個 `HH:MM`、`N%`、`N 公里` 都在允許集合中；每一個 Metric 依標籤比對（里程 `== fmt_km(route.distance_m)`、時間餘裕在分鐘集合或「—」、其他在時間集合或「—」），另外每一張卡片的值等於推薦候選對應欄位的格式化值（加強，見第 9 節 M5）；候選表（欄名含「出發時間」，恰好一個）逐列比對「典型抵達」「保守抵達」「時間餘裕」；其他 Dataframe 恰好是兩個天氣表（欄名與 AC(5)(b) 逐格比對過的內容相同）。比對到的 token 總數大於 0（除錯時暫時印出的值是 224，該行在 commit 前已刪除）。
- **固定文字常數的例外：0 個。** 結果區中沒有任何不能追溯的 token，`FIXED_TOKEN_CONSTANTS` 是空的（若之後產品文字加入這種 token，測試會失敗，需要依 AC(6) 以常數名稱列出）。停止條件「(6) 有允許集合與列出的固定文字以外、不能追溯的 token」不成立。

## 8. AC(10) 的開啟紀錄（CL-KB-8 的讀法）

- `start_plan` 之中（SCONF-AC2 測試與對照）：開啟的檔都在 `tmp_path` 之下（路線快照、Profile 保存區的檔）或是模組檔；`check_opens(...) == []`。
- AppTest 全程（`start_plan` 以外）：沒有任何路徑是 repo 的 `.env` 或在 `data/` 之下；repo 中（直譯器環境之外）的非模組檔只能是 `.streamlit/config.toml`（Streamlit 自己的設定）與 `load_backend` 載入元件時讀的追蹤中加油站快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（DD-CONF-4，產品套件的一部分；路徑由 `components.stations_snapshot_path()` 取得），測試斷言實際集合是這兩個的子集。其餘開啟的是直譯器環境中的套件與 metadata，以及 repo 外的標準函式庫壓縮檔。
- 這是 §24.1 AC(10) 指定的「CL-KB-8 的同一讀法」：該讀法的 (b) 是「情境執行期間（`start_plan` 之中）被測程式開啟的檔」；`load_backend` 讀加油站快照發生在 `start_plan` 之前，屬入口建立後端的步驟。
- 新檔自己的程式只開啟 `tmp_path` 之下的檔（`World` 寫入、測試讀自己寫的檔），以及 `test_the_file_is_utf8_without_bom_and_lf` 讀新檔自己（與 `assert_committed_lf` 的唯讀 git 指令）。
- 開啟紀錄用 `sys.addaudithook`：hook 在模組匯入時加入、之後在同一個 pytest 行程中一直存在（Python 不能移除 audit hook），但只有在 `Opens` 區塊之內才記錄，區塊外只檢查一個空的 list。

## 9. 突變（AC(11)；repo 外的副本）

做法：先 commit 新檔（`725ff4e`），以 `git -c core.autocrlf=false -c core.eol=lf worktree add --detach <使用者暫存資料夾下的短路徑> HEAD` 建立 repo 外的副本（只有追蹤檔，`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數 0，工作目錄乾淨）。session 暫存資料夾中的腳本對每個突變先核對被取代的文字恰好出現一次，寫入突變，在副本的根目錄以 repo 的 `.venv` 執行 `pytest -q -p no:cacheprovider -rf tests/test_conf_integration.py -k "sconf_ac2 or ac8"`（只執行新檔），之後還原（位元組比對相同）。未突變的副本前後各執行一次：`2 passed`。匯入解析到副本自己的 `src/`、`app/`（`pyproject.toml` 的 `pythonpath = ["src"]`；突變確實改變了結果）。結束後 `git worktree remove --force`（`git worktree list` 不再列出）。

| # | 突變 | SCONF-AC2 測試 | 對照 | 使測試失敗的斷言 | 結果 |
| --- | --- | --- | --- | --- | --- |
| M1 | `planner/assemble.py` `rule5_gate`：附加時 `citations` 恆為 `[]` | 失敗 | 失敗 | `check_ac7_the_knowledge_source`：`explanation["citations"] == [{…KB-SYN-RAIN…}]`（`[] != …`） | 抓到 |
| M2 | `planner/assemble.py` `evidence`：把 `EV-AREA` 移到 `EV-FORECAST` 之前 | 失敗 | 失敗 | `check_ac4_the_evidence`：五個代號的順序（index 2 是 `EV-AREA`） | 抓到 |
| M3 | `planner/rule3_provider.py` `weather`：來回行程的 `in_rule3_range` 反轉（去程與回程對調） | 失敗 | 失敗 | `check_ac2_the_plan`：`result_kind == "plan"`（實際 `evaluation_failed`：`planner/evaluate.py` 的交叉檢查發現天氣的範圍不是規則 3 的範圍） | 抓到 |
| M3b（補充） | `validator/rule3.py` `_round_trip_range`：`seg_index >= k` → `< k`（範圍反轉，而 Planner 的交叉檢查仍一致，計畫照樣產生） | 失敗 | 失敗 | `check_ac5a_the_return_is_rule3s_range`：`seg["in_rule3_range"] is (seg_index in returning)`（第 0 段是 True） | 抓到 |
| M4 | `app/mtc_app/results.py` `weather_row`：「降雨機率」格顯示 `pop_pct + 10` | 失敗 | 通過（預期：畫面突變） | `check_ac5b_the_weather_tables`：逐格比對（`20%` ≠ `10%`）。只看 token 不會抓到：`20%` 也是 `reserve_pct` 的值 | 抓到 |
| M5 | `app/mtc_app/results.py` `render_trip_plan`：出發時刻卡片加 1 分鐘 | 失敗 | 通過（預期） | `check_ac6_every_number_traces_to_the_result`：卡片值等於推薦候選的 `departure_time`（`16:46` ≠ `16:45`） | 抓到 |
| M6（補充） | `app/mtc_app/results.py` `WEATHER_GROUPS`：來回行程的兩個組名對調 | 失敗 | 通過（預期） | `check_ac5b_the_weather_tables`：組名的順序 | 抓到 |

AC(11) 要求的 M1～M5 都使 AppTest 測試失敗，M1～M3 也使對照失敗。**M5 的加強**：AC(6) 的規則（卡片值在時間集合之中）單獨不會抓到 M5，因為 `16:46` 也是天氣表的抵達時刻（`arrival_typ`／`arrival_safe`）；新檔在寫成時就加上「每一張卡片的值等於推薦候選對應欄位的格式化值」，M5 由這一句抓到。沒有任何突變被換成較弱的版本。

## 10. 驗證

| 項目 | 指令（repo 根目錄，PowerShell） | 結果 |
| --- | --- | --- |
| 新檔（開發中） | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_conf_integration.py` | 開發中的失敗都是測試本身的錯：(1) 以物件同一性比對 Dataframe（`n.value` 每次產生新物件）→ 改為以欄名與內容比對；(2) AC(13) 的片語與模組說明的寫法不同 → 改寫模組說明；(3) 巢狀的開啟紀錄互相覆蓋（情境的紀錄是空的）→ 改為可巢狀。改正後 `6 passed in 4.98s` |
| 新檔（commit `725ff4e` 之前，最後一次） | 同上 | `6 passed in 4.98s` |
| 完整 pytest（本 checkout，一次） | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（HEAD `725ff4e`；14:04:40～14:24:17 `+08:00`） | `17377 passed in 1173.95s (0:19:33)`，exit 0。程序紀錄：第一次以工具的背景執行啟動，背景工具的 10 分鐘上限會在套件跑完前終止它，所以在約 6% 時停止、不採用；改以獨立的行程重跑一次，上列是該次的完整結果 |
| 新檔與凍結 prompt 的測試 | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_conf_integration.py tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | `7 passed in 6.21s`（兩者都在上列完整 pytest 的收集範圍內，沒有 deselect） |
| Contract CLI | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`（PowerShell 以 `$env:PYTHONPATH = "src"`） | `derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 `OK`，exit 0 |

完整 pytest 執行時工作目錄與 `725ff4e` 相同（另有未追蹤、與測試無關的 `docs/review/ui-delta-review-20261120.zip`）；本 worklog 不是測試的輸入。正式證據是派工者在乾淨 worktree 的執行（AC(12)）。

**實際風險的核對**（治理 §3.5）：

- 失敗時的行為：腳本化 client 對未腳本化的 system 拋出，但 transport 可能把例外轉為步驟失敗而不讓測試失敗，所以另外記入 `unexpected` 並由 `check_the_requests` 斷言為空。
- 測試不是循環的：(5)(a) 不依賴 `in_rule3_range` 的來源（M3b）；(5)(b) 的期望值不取自 `mtc_app.results` 的天氣函式（M4、M6）；(7) 的期望值同時以字面值與 `kb_doc()` 的欄位組成（M1）；卡片值逐一對應欄位（M5）。
- 隔離：`B.ConfiguredBackend.live_routing` 沒有修補（`test_app_product_entry` 的 autouse fixture 只在該模組生效，本模組沒有匯入它）；AppTest 期間 Snapshot Mode 的規劃沒有送出路線請求（network guard；`load_backend` 建立的是真的 `valhalla_client`，但沒有被使用）。
- 模組層的副作用：`sys.addaudithook`（第 8 節）。

## 11. 邊界核對

- `git diff --name-status 73282f9..HEAD`（本 worklog 的 commit 之後）：只有 `A tests/test_conf_integration.py` 與 `A docs/governance/records/worklog/issue-95.md`（回報再核對一次）。
- `git diff --stat 73282f9 -- src app experiments`：空的；既有測試沒有修改（`git diff --name-status 73282f9..HEAD -- tests` 只有新檔）。
- `git diff --stat 73282f9 -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空的。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數：0。
- 新檔：UTF-8、無 BOM、LF（`git ls-files --eol` 是 `i/lf w/lf`）。

| 檔 | SHA-256 |
| --- | --- |
| `tests/test_conf_integration.py`（`725ff4e` 的 blob，與工作目錄的位元組相同） | `2e4547c5e6845d8c80a8d7a8480ca3ea776c56b37cc7be3838293c428fdcfabb` |

## 12. 用語核對（wording checklist）

| 規則 | 新檔 | 本 worklog |
| --- | --- | --- |
| 腳本化的回覆不是語言模型的行為 | 模組說明第一項 | 第 0 節 |
| 不是 AB-1 的實際執行、W-LIVE-2 或 E2；AB-1 不記為 PASS | 模組說明第二項 | 第 0 節 |
| 合成的路線幾何不是所寫地點之間的實際道路 | 模組說明第三項 | 第 0 節 |
| 合成的知識庫條目不是公開出處的摘要 | 模組說明第四項 | 第 0 節 |
| Snapshot Mode 的結果是資料快照，不稱為即時或真實 | 模組說明第五項 | 第 0 節 |
| `ETA_safe` 不稱為百分位數；≥70% 的規則不稱為官方警特報；不宣稱比 Google Maps 準確；啟發式規則不稱為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上 | 沒有這類陳述；這些詞只出現在用語檢查的詞表中（`check_wording` 由既有檔匯入，「一週」是新增的檢查詞） | 只在本列以否定形式提到 |
| 沒有座標、行程代號、騎乘日期、含使用者名稱的路徑 | 沒有（合成值都經 `product_synthetic` 的常數引用） | 沒有 |

## 13. Concerns 與剩餘工作

都不阻擋：

- **CC-1（觀察）M3 的抓法。** AC(11) 指定的 M3（planner 中計算來回行程 `in_rule3_range` 之處，即 `planner/rule3_provider.py` 的 `weather`）被 `planner/evaluate.py` 既有的交叉檢查轉成 `evaluation_failed`，所以 AppTest 測試是在 `result_kind == "plan"` 失敗，而不是在 (5)(a)。補充的 M3b（`validator.judge_rule3` 的範圍反轉，交叉檢查一致）證明 (5)(a)／(5)(b) 本身抓得到一致的反轉。
- **CC-2（觀察）M5 與 AC(6) 的規則。** 只依 AC(6) 的「卡片值在時間集合中」不會抓到 M5（第 9 節）；新檔加上的卡片對欄位的等值斷言是比 AC(6) 更嚴格的檢查，不是放寬。
- **CC-3（給 R1 的資訊）AC(10) 的讀法。** 依 §24.1 指定的 CL-KB-8 讀法，「情境執行期間」是 `start_plan` 之中；AppTest 在 `start_plan` 之前由 `load_backend` 讀追蹤中的加油站快照（DD-CONF-4），Streamlit 讀 `.streamlit/config.toml`，測試把這兩個列為唯一允許的 repo 檔（第 8 節）。
- **CC-4（觀察）天氣的 run。** 合成世界的每一段都在同一個預報時段、降雨機率相同，所以兩組各只有一列（全部合併）；D-42 的多列情形由 CONF-4 的既有測試（`tests/test_app_weather.py`）承擔。本情境的 Planner 請求是 UNDERSTAND 與 EXPLAIN_KB 各一次，沒有 REPLAN。
- **CC-5（觀察）audit hook。** 第 8 節最後一項。

**NOT RUN／NOT VERIFIED**：真實的 API、LLM、路線服務（不連網，NOT RUN）；AB-1、W-LIVE-2、E1 Lite、E2 都沒有執行，本 work item 不產生它們的結果。

**剩餘工作**：沒有。Independent audit（R1）由 Orchestrator 依 Bindings 第 3.7 節派工；之後依 CL-CONF-24 派 SIA cycle 1 的 R2。本 worklog 的驗證是 self-verification，不是 audit。

## 14. 回報

- 狀態：**DONE**。
- Commits：`725ff4e`（新檔）、本 worklog 的 commit（回報中列出）。沒有 push。
- 完成：CL-CONF-21 AC(1)～(13) 的 Executor 部分；SCONF-AC2 依 CL-CONF-22 (a)～(g) 的 AppTest 證據。

## 15. 結案（P8，R1 PASS 之後）

本節依 Orchestrator 的 P8 指示追加（run record 事件 421、422，HEAD `b687eda`）；上面各節不修改。下列事實取自 run record 與 R1 record；R1 record 的 SHA-256 由本 Executor 在 `b687eda` 重算核對。

| 項目 | 內容 |
| --- | --- |
| Independent audit（R1） | `docs/governance/records/audit/issue-95-c1-r1.md`，SHA-256 `94fb21ecdfeb9925f68f1ba95b2c74248f6cb7158291393725ab6d36b20a966e`（最後的變更 `b687eda`；本 Executor 重算相同）。Reviewer：agy `gemini-4-neon-medium`，fresh context |
| Verdict | **PASS**；blocking 0、non-blocking 0 |
| Concerns 的判定 | Reviewer 判定 CC-1～CC-5 都在契約之內，並確認 CC-3 的 AC(10) 讀法（CL-KB-8：「情境執行期間」是 `start_plan` 之中） |
| Reviewer 的突變 | 對 AC(8) 的對照測試重跑 M1、M2、M3、M3b，另加 Reviewer 自己的兩個突變；全部使測試失敗 |
| NV-1（git） | 派工者在事件 421 核對 `73282f9..2035bde` 只有兩個新檔（`tests/test_conf_integration.py`、本 worklog）；私有檔計數 0 |
| NV-2（完整 pytest） | 派工者在乾淨 worktree（`fs95`，subject `2035bde`，Python 3.11.2）的完整 pytest：`17377 passed`，exit 0，含 AppTest 測試 `test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode`。這是 AC(12) 的正式證據 |
| NV-3（binding） | 派工者在事件 422 核對 |
| Run record 事件 | 421（CONF-8 的派工與回報）、422（R1 與完整 pytest） |

**H-3 的陳述（不變）**：本 Ticket 的測試以腳本化的回覆執行，結果只顯示程式怎麼處理這些回覆，不是語言模型的行為；這不是 AB-1 的實際執行，不是 W-LIVE-2 或 E2 的結果，AB-1 不因 CONF-8 或其 R1 PASS 而記為 PASS；路線幾何與知識庫條目是合成的；Snapshot Mode 的結果是資料快照，不稱為即時或真實的執行。

**結案狀態**：CONF-8 的 Executor 工作與 R1 都已完成（R1 PASS，沒有 targeted correction）。之後的步驟（SIA cycle 1 的 R2，CL-CONF-24；SPEC-CONF 的 phase acceptance）由 Orchestrator 依 run record 進行，不屬本 worklog。剩餘工作：沒有。
