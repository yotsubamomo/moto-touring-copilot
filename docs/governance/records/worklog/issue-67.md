# Worklog — Issue #67（WX-4）：逐段天氣與規則 3 的產品提供者（`src/moto_copilot/planner/weather.py`、`src/moto_copilot/planner/rule3_provider.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | WX-4（GitHub Issue #67），SPEC-WX v1 的 Ticket（§6.4；W-VAL-R3、W-CON-WX 的一部分），cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-wx.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 216 是本次派工；Bindings m9 的並行度 2，與 W-RTE-TOWN-CONVERT 並行，之後同一 checkout 中另有 TI-P2-1、E2D-1 等工作。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（判定 3.4 第 1、3 項：規則 3 的判定；天氣與鄉鎮對應的缺漏不補值）、**H-3**（判定 3.3 第 4 項：降雨機率門檻與官方警特報的宣稱、模擬與真實資料的標示；固定文字）；依 SPEC-WX §6.4 的標示。H-2 的判定見第 8.6 節（C-6）。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `4a70acd` 完成；完整 pytest（LF worktree）`15582 passed in 469.72s`。**BLOCKED（只限一個分支）**：ETA 未知時規則 3 的 `R3_ETA_UNKNOWN` 的 `reason` 需要配速表算出的細節，`Rule3Context` 沒有配速表（C-1，Q-67-1，required authority = Design Authority）；該分支目前 fail closed（拋 ValueError）。其他全部範圍已實作與驗證 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `cb2b0b1`；工作期間 W-RTE-TOWN-CONVERT、TI-P2-1 的 Executor、DA 與 Orchestrator 在同一 checkout 加了 commit（至 `8242198`，都只動 `docs/governance/records/`），實作 commit 的 parent 是 `8242198`。commit 時 `git status --short` 只有本 Ticket 的四個新檔與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`4a70acd`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-WX v1 → Issue #67。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show cb2b0b1:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（最後的變更 `014f806`，加入 §15 CL-WX-11～13；`cb2b0b1` 到實作 commit 沒有變更） | `ce1d522f34aae4685cd850b75dd525589d8d92ee56a9d31de1ec521db824957c` |
| 第一階段紀錄 | `decision-20261128-spec-e2-phase-acceptance.md`（R-S1～R-S9） | `b6e34d3d5c0fe844bf683869f65c74c44afc43ef100af1ea6c326398c76698e0` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.2～3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #67：SPEC-WX §6.0＋§6.4＋引用行 | Body UTF-8 SHA-256 `bfb90785f330b3e8c5e642b3742a54135af166e03a68e7faf3259fd9c320b123`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-8），以 SPEC-WX §6.0、§6.4、§15 的原文工作 |

適用於 WX-4 的契約內容：§5 的 DD-WX-4～DD-WX-9、DD-WX-13；§6.0 的共通規則；§6.4 的範圍 (1)～(3)、檔、AC(1)～(8)、H-4、H-3；§15 的 **CL-WX-5**（`dusk_county_names`、`dusk_for_route`、AC(9)～(11)）、**CL-WX-6 (3)**（AC(7) 是禁止清單）、**CL-WX-7**（`SegmentTowns` 的端點只供 `matches`）、**CL-WX-10**（AC(12)：`area_evidence` 只接受 `snapshot`）；CL-WX-3（`EV-AREA` 的 `version` 是快照的 SHA-256）。

上游已結案項目的 tracked items：**TI-66-1**（`weather(context)` 回傳 `list` 的純 `dict`；`arrival_typ`／`arrival_safe` 是 ETA 列字串的原樣複製；`in_rule3_range` 與結果等於 `judge_rule3`，來回的 k 是折返檢查點的 `after_seg_count`；`pop_pct` 為 `null` 時四個時段欄位都是 `null`；`EV-FORECAST` 的 `coverage` 以 `TX_EV_FORECAST_COVERAGE` 與 `TX_EV_FORECAST_HOURS_SEPARATOR` 組成）、**TI-66-2**（＝CL-WX-10）、**TI-70-3**／CL-SRC-25 (3)／CL-SRC-29 (3)（`forecast_resolution_h` 取採用的 `ForecastPeriod.hours` 的最大值；較短的第一個時段以它自己的長度計算）。工作期間 DA 另寫了 CL-SRC-30（`derivation-spec-src.md`，`87dfcd4`）：它把 DD-WX-5 的「不補值」再確認一次，對 WX-4 的程式沒有新要求。

**派工的追加限制**：只新增 §6.4 的四個檔與本 worklog；第一階段凍結的 `experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py`、設定檔與 FM-6 不變；R-S9：新模組不得被 `planner/llm/` 匯入，worklog 記錄三個 system prompt 與三個輸出 schema 在前後兩個 `git -c core.autocrlf=false archive` 匯出中相同；只用合成資料、不連網、不讀 `.env`；突變只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過；完整 pytest 在由實作 commit 建立的 LF worktree（repo 之外、離線建立的 venv、預設暫存根目錄）執行，之後移除；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰其他 Executor 的檔。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a7d06ca908fe3767b`（`agent-a7d06ca908fe3767b.meta.json`：`agentType` 是 `gov-executor`，description「Executor: WX-4 (#67)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 151 則}，只有一個元素，等於事件 216 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.4 列出的檔）：

- `src/moto_copilot/planner/weather.py`：`segment_weather`、`SegmentWeather`（含 `as_weather_segment(in_rule3_range)`）、`dusk_county_names`、`dusk_for_route`；常數 `FORECAST_EVIDENCE_ID`、`NULL_REASONS`。匯入：標準函式庫（`math`、`re`、`collections.abc`、`dataclasses`、`datetime`）、`..plan.tables`（`pop_class_of`）、`..routes.towns`、`..sources.dusk`、`..sources.forecast`、`.types`（`DuskInput`）。
- `src/moto_copilot/planner/rule3_provider.py`：`build_rule3_input`、`make_forecast_evidence`；內部的 `_Provider`（`evaluate`、`weather`、共用的 `_compute`）；常數 `FORECAST_SOURCE`、`FORECAST_SOURCE_TYPES`、`AREA_EVIDENCE_ID`、`RULE3_EVIDENCE_IDS`。匯入：`..plan.display`、`..plan.tables`、`..plan.texts`、`..routes.towns`、`..sources.forecast`、`..validator`（`judge_rule3`、`make_rule_result`）、`.types`、`.weather`。
- `tests/test_planner_weather.py`：45 個測試函式，collect 為 **115 個測試**。
- `tests/test_planner_rule3_provider.py`：34 個測試函式，collect 為 **77 個測試**。

**沒有修改**：`planner/types.py`、`evaluate.py`、`run.py`、`planner/llm/`、`plan/`、`validator/`（含 `rule3.py`）、`routes/`、`sources/`、`contracts/`；FM-6 的 16 個檔；兩個 `prompts.py`；`experiments/`、`app/`；既有測試與 fixture；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；其他 Executor 的 worklog。

**排除**（§6.4 以外）：E2 的接線（WX-5：T7、A3 的提供者、`bank.py`）、產品介面的天氣顯示（W-APP-WX）、真實的界線檔與預報（W-RTE-TOWN-CONVERT、W-E2-DATA、W-E2-WX）、縣市層級的路徑（DD-WX-9：S2-2 未提出）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 3.4～3.6、7 節；`decision-20261117-high-risk-categories.md` 第 3.2～3.4、4、5 節；SPEC-WX 全文（第 1～15 節）；第一階段紀錄的 R-S9 追加段；run record 事件 213～216；worklog `issue-64.md`（格式）、`issue-66.md` 第 13 節（TI-66-1～3）、`issue-70.md` 第 13 節與 D-70-4（TI-70-3）、`derivation-spec-src.md` 的 CL-SRC-25、CL-SRC-29、CL-SRC-30；原始碼（唯讀）：`sources/forecast.py`、`sources/dusk.py`、`routes/towns.py`、`routes/segmenting.py` 的 `segment_route`、`planner/types.py`（`DuskInput`、`Rule3Context`、`Rule3Input`）、`planner/evaluate.py`（`_rule3`、`_checked_weather`、`eta_unknown_detail`、模組說明）、`planner/__init__.py`、`validator/rule3.py`、`validator/results.py`、`validator/__init__.py`、`plan/schema.py`（WeatherSegment、Evidence）、`plan/tables.py`、`plan/texts.py`、`plan/display.py`、`plan/validate.py`（V-6、V-9、V-17～V-20）、`pace/table.py` 的 `compute_eta`（`unknown_reason`）、`contracts/schemas.py` 的契約 4、`planner/llm/prompts.py` 的常數與匯入；`derivation-spec-val.md`、`derivation-spec-pln.md` 的 EV-7 與 ETA 未知的細節；測試的合成工具：`tests/test_planner_wx.py`、`test_planner_pln3.py`、`test_integration_pln.py`、`test_integration_rte.py`、`test_plan_con1.py`。
2. 以 `python -I` 先量 `sources.forecast`、`routes.towns`、`sources.dusk`、`planner.types`、`plan.tables` 的匯入閉包，確認沒有 CL-WX-6 (3) 的禁止項目。
3. 撰寫兩個模組與兩個測試檔（第 6、7 節）。第一次執行全部通過；為突變結果加了 1 個邊界案例（第 8.2 節）。
4. 發現 ETA 未知時規則 3 的 `reason` 缺口（C-1），該分支 fail closed，route 至 DA；其他部分繼續。
5. Self-verification（第 8 節）：新測試、57 個突變（scratch worktree 的複本）、`tmp_path` 的位置、FM-6、兩個 `prompts.py`、R-S9 的匯出比對、私有資料閘門、範圍、LF worktree 的完整 pytest。
6. 本機 commit（實作與測試）`4a70acd`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。`W:` 是 `tests/test_planner_weather.py`，`P:` 是 `tests/test_planner_rule3_provider.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | DD-WX-5 的每一個分支 | W: `test_ac1_step7_a_rain_probability_and_its_class_by_the_bands[6]`（0／39／40／69／70／100 的分級與時段欄位）；`test_ac1_step4_partially_unmapped_with_high_alert_elsewhere_is_high_alert[2]`（部分對應失敗而其餘有 70、85 → `HIGH_ALERT`）；`test_ac1_step6_partially_unmapped_without_high_alert_is_null_area_unmapped`（69 → `null`、`AREA_UNMAPPED`）；`test_ac1_step2_a_segment_without_township_is_null_area_unmapped_and_never_queried`；`test_ac1_a_township_that_is_not_in_the_forecast_is_area_unmapped`；`test_ac1_an_arrival_window_that_crosses_the_end_of_the_coverage[2]`（跨過涵蓋的終點：30 → `OUT_OF_COVERAGE`，75 → `HIGH_ALERT`）；`test_ac1_a_window_over_two_forecast_periods_takes_the_higher_and_both_ends`；`test_ac1_a_window_ending_exactly_at_a_period_start_uses_that_period`；`test_ac1_several_townships_take_the_highest`；`test_ac1_a_blank_value_is_forecast_unavailable_unless_another_used_value_is_high`；`test_ac1_step1_an_unknown_eta_gives_null_arrivals_and_null_rain_on_every_segment`；`test_ac1_several_reasons_on_one_segment_take_the_first_of_the_fixed_order[3]`；`test_ac1_no_missing_value_is_ever_low`。P: `test_scope2_the_rule_result_its_code_text_class_and_evidence[8]` | PASS（`segment_weather` 的全部分支）；**ETA 未知的 RuleResult：BLOCKED**（C-1；P: `test_an_unknown_eta_gives_null_weather_and_evaluate_fails_closed` 鎖定目前的 fail closed） |
| (2) | 範圍以外的 `HIGH_ALERT` 不影響結果（單向與來回）；來回的 k 取自 `turnaround` | P: `test_ac2_one_way_a_high_alert_outside_the_last_20_percent_does_not_count[4]`；`test_ac2_one_way_a_missing_value_outside_the_range_does_not_count`；`test_ac2_round_trip_the_outbound_count_is_the_turnaround_after_seg_count[2]`（同一份天氣，k＝3 是 FAIL、k＝4 是 PASS）；`test_ac2_round_trip_outbound_high_alerts_do_not_count`；`test_ac2_a_round_trip_without_one_usable_turnaround_is_refused[5]`（沒有、兩個、bool、k＝n、k＝0 → 固定訊息的 ValueError，沒有 chained exception） | PASS |
| (3) | 範圍內同時有三種缺漏時取 `R3_FORECAST_UNAVAILABLE` | P: `test_ac3_the_first_reason_of_the_fixed_order_in_the_range[4]`（三種各兩種排列；`OUT_OF_COVERAGE`＋`AREA_UNMAPPED`；只有 `AREA_UNMAPPED`；範圍外的 `FORECAST_UNAVAILABLE` 不算）；`test_ac3_a_high_alert_in_the_range_wins_over_every_missing_value` | PASS |
| (4) | `county` 的快照被拒絕 | W: `test_ac4_a_county_snapshot_is_refused`（`segment_weather`）；P: `test_ac4_a_county_snapshot_is_refused`（`build_rule3_input`、`make_forecast_evidence`） | PASS |
| (5) | `SegmentTowns` 與 `Rule3Context` 的路線不符時拒絕 | P: `test_ac5_segment_towns_of_another_route_are_refused[5]`（`route_id`、段數、`cum_length_m`、`end_lat`、`end_lon`；`evaluate` 與 `weather` 都拒絕，訊息沒有 `route_id` 與座標）；`test_ac5_a_context_of_another_type_is_refused`；`test_ac6_segment_towns_of_another_route_make_the_round_an_evaluation_failure`（經 `evaluate_round`：EV-8，沒有候選） | PASS |
| (6) | 經 WX-3 的 `evaluate_round` 端到端 | P: `test_ac6_through_evaluate_round[6]`（合成路線 → `segment_route` → `map_segments`（合成的兩個鄉鎮）→ `build_rule3_input` → `evaluate_round`；來回與單向 × PASS／FAIL／UNKNOWN（`R3_AREA_UNMAPPED`）：round 完成，WX-3 的交叉核對通過，每個候選的 `weather` 通過 `validate_weather_segments`，RuleResult 通過 `validate_rule_result`）；`test_ac6_the_plan_result_passes_with_the_product_provider`（經 `start_plan`：PlanResult 通過 `validate_plan_response`（含 V-5），`EV-FORECAST` 等於 `make_forecast_evidence` 的值） | PASS |
| (7) | `weather.py` 的匯入閉包沒有 `validator` 與 LLM／HTTP（AST 與 `-I`）；CL-WX-6 (3) 的禁止清單 | W: `test_ac7_the_module_imports_are_the_listed_ones`（AST：恰為 11 個匯入）；`test_ac7_the_import_closure_has_none_of_the_deny_list`（`python -I` 的子行程：12 項禁止清單都不在新載入的模組中；也沒有 `rule3_provider`）；`test_ac7_the_module_uses_no_file_environment_print_or_log` | PASS |
| (8) | 輸出沒有座標、鄉鎮名稱或代號（WeatherSegment、RuleResult、Evidence） | W: `test_ac8_the_weather_holds_no_township_code_name_or_coordinate`；`test_ac8_messages_and_reprs_hold_no_secret`。P: `test_ac8_no_coordinate_township_or_county_in_the_outputs`（`start_plan` 的整份 PlanResult：`assert_no_coordinates`，沒有合成鄉鎮的代號、名稱、縣市代號與名稱，沒有路段終點與多邊形頂點的 `repr`／6 位小數）；`test_ac8_error_messages_hold_no_route_or_place`；`test_the_reprs_show_counts_only` | PASS |
| (9) | `dusk_county_names` 的在內、邊界上（兩個縣市）、外側 200 m 以內、對應失敗 | W: `test_ac9_dusk_county_names_of_the_route_end[8]`（在內兩例、縣市界上兩者且排序、同縣市內的鄉鎮界只有一個名稱、外側 150 m 兩例、外側 250 m 與遠處是空的 tuple）；`test_ac9_only_the_last_segment_counts_and_a_tuple_of_records_is_taken`；`test_ac9_route_records_that_do_not_fit_are_refused_without_a_coordinate[6]`；`test_ac9_an_end_point_out_of_range_is_refused_by_locate_without_the_value` | PASS |
| (10) | `dusk_for_route` 的每一個分支，含多個縣市取最早、一個沒有值時 UNKNOWN | W: `test_ac10_no_county_is_no_source`；`test_ac10_one_county_is_dusk_for`；`test_ac10_one_county_without_a_value[2]`；`test_ac10_one_county_on_another_date_is_no_source`；`test_ac10_two_counties_with_values_take_the_earliest_and_its_evidence[2]`；`test_ac10_two_counties_with_one_missing_are_unknown[5]`（`SOURCE_ERROR` 優先於 `NO_SOURCE`）；`test_ac10_live_mode_gives_live_api_evidence`；`test_ac10_wrong_arguments_are_refused[9]` | PASS |
| (11) | 經 `planner` 的既有函式，`NO_SOURCE` 而 ETA 沒有超過期限時規則 1 是 UNKNOWN | W: `test_ac11_no_dusk_and_an_eta_within_the_deadline_make_rule_1_unknown[2]`（合成路線的終點對不到鄉鎮 → `dusk_county_names` 是空的 → `NO_SOURCE`；另一例 `SOURCE_ERROR`；經 `evaluate_round`：期限內的候選是 UNKNOWN `R1_DUSK_UNAVAILABLE`、原因分類相同、沒有 `EV-DUSK`；超過最晚抵達的候選是 FAIL） | PASS |
| (12) | `area_evidence` 的 `source_type` 不是 `snapshot` 時拒絕（CL-WX-10） | P: `test_ac12_an_area_evidence_that_is_not_a_snapshot_is_refused[4]`（`live_api`、`local_derived`、`simulated`、`local_config`，每一個都是通過 `validate_evidence` 的 Evidence）；`test_ac12_an_area_evidence_of_another_township_snapshot_or_text_is_refused[4]`；`test_ac12_a_snapshot_area_evidence_is_kept_as_a_copy` | PASS |
| 範圍 (2) | `evaluate` 與 `weather` 以同一個內部函式計算，結果一致；回傳純 `list` 的純 `dict`（TI-66-1） | P: `test_scope2_evaluate_and_weather_agree_and_give_new_plain_objects`；`test_scope2_the_reason_classes_are_those_of_tb_2`；`test_the_result_is_the_same_for_the_same_input`；`test_plan_date_is_not_needed_but_the_context_type_is_checked` | PASS |
| 範圍 (3) | `EV-FORECAST` 由快照的 sources 組成（`snapshot_at` 取最早者；DD-WX-13 的 `coverage`） | P: `test_scope3_ev_forecast_of_one_source`；`test_scope3_ev_forecast_of_two_sources_takes_the_earliest_snapshot_at_and_lists_both`；`test_scope3_ev_forecast_by_source_type[3]`；`test_scope3_an_ev_forecast_that_is_not_this_snapshots_is_refused[9]`；`test_scope3_make_forecast_evidence_refuses_wrong_arguments` | PASS |
| DD-WX-6、TI-70-3 | 時段欄位；`forecast_resolution_h` 取採用時段的最大實際長度 | W: `test_dd_wx_6_three_and_twelve_hour_periods_used_together_give_12`；`test_ti_70_3_a_shorter_first_period_counts_with_its_own_length`（6 小時的第一個時段單獨是 6，與 12 小時一起是 12）；`test_dd_wx_6_the_period_fields_cover_every_period_used_of_every_township` | PASS |
| DD-WX-4、TI-66-1 | 抵達時間是 ETA 列字串的原樣 | W: `test_dd_wx_4_the_arrival_times_are_the_eta_strings_as_given`（`.250000`、`.5` 的小數秒原樣保留）；`test_dd_wx_4_the_rows_may_come_in_any_order_and_the_result_is_in_seg_index_order`；`test_the_weather_segment_form_is_the_ten_fields_of_spec_001_4_8` | PASS |
| fail closed | 不合的參數與 ETA 列 | W: `test_rows_that_do_not_fit_are_refused_without_a_value_in_the_message[15]`；`test_wrong_argument_types_are_refused`；`test_segment_weather_values_are_checked_when_built[21]`；`test_an_eta_unknown_segment_has_no_arrival_and_a_known_one_has_both`；`test_the_result_is_the_same_for_the_same_input` | PASS |
| R-S9、§6.0 | `planner/llm/` 不匯入新模組；用語 | P: `test_r_s9_planner_llm_does_not_import_the_new_modules`（AST 與 `-I`）；`test_the_provider_imports_no_llm_or_http_client`；W／P: `test_wording_of_the_module`（`test_plan_con1._wording_violations`：沒有禁止用語） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `segment_weather(eta_header, eta_segments, segment_towns, snapshot) -> list[SegmentWeather]` | DD-WX-4～DD-WX-6；依 `seg_index` 排序；`snapshot` 必須是 `township`（DD-WX-9）；`eta_header["route_id"]` 必須等於 `segment_towns.route_id`；ETA 列恰為 0～n−1 各一列（順序不限）；`ok` 的每列都有 SC-1 的時間且 `eta_safe` 不早於 `eta_typ`，`unknown` 的每列都沒有時間；不合是固定訊息的 TypeError／ValueError |
| `SegmentWeather(seg_index, arrival_typ, arrival_safe, pop_pct, pop_class, forecast_period_start, forecast_period_end, forecast_resolution_h, evidence_id, null_reason)` | SPEC-001 4.8 的天氣欄位（不含 `in_rule3_range`）＋`null_reason`（`NULL_REASONS` 之一，`pop_pct` 有值時是 `null`）；建立時核對 V-18～V-20 的不變條件；`as_weather_segment(in_rule3_range)` 回傳十個欄位的新純 `dict` |
| `dusk_county_names(areas, route_segments) -> tuple[str, ...]` | CL-WX-5 (1)、(2)：最後一段的 `end_lat`／`end_lon` 經 `locate`，對到的鄉鎮的 `county_name`，去重、排序；對應失敗是空的 tuple |
| `dusk_for_route(table, county_names, plan_date, *, data_mode) -> DuskInput` | CL-WX-5 (2)：空 → `no_source()`；全部有值 → 最早的暮光終與它的 Evidence；任一沒有值 → `source_error()`（有 `SOURCE_ERROR` 時）或 `no_source()` |
| `make_forecast_evidence(snapshot, *, source_type, source=FORECAST_SOURCE) -> dict` | 範圍 (3)：`EV-FORECAST`；`source_type` 是 `live_api`、`snapshot` 或 `simulated`（SPEC-001 6）；時間欄位是 sources 中最早的 `snapshot_at`（`live_api` 寫在 `fetched_at`，`simulated` 沒有時間）；`version` ＝ 每個 source 的「`<dataset_id>` 回應 SHA-256 `<sha256>`」以「；」相接；`coverage` ＝ `TX_EV_FORECAST_COVERAGE`（起訖是全部時段最早的起點與最晚的終點，寫成 DF-7 日期＋DF-1 時刻；`{h}` 是各 source 的時段長度以「、」相接） |
| `build_rule3_input(snapshot, segment_towns, *, forecast_evidence, area_evidence) -> Rule3Input` | 範圍 (2)：`forecast_evidence` 必須恰等於 `make_forecast_evidence(snapshot, source_type=它的 source_type, source=它的 source)`；`area_evidence` 是 `EV-AREA`、`source_type` 是 `snapshot`（CL-WX-10）、`version` 等於 `segment_towns.areas_version`（CL-WX-3）、`coverage` 是 `TX_EV_AREA_COVERAGE`；回傳 `Rule3Input(evaluate, forecast_evidence, weather=..., area_evidence=...)` |
| `Rule3Input.evaluate(context)` | DD-WX-7 的 `matches` → `segment_weather` → `judge_rule3`（單向不給 k；來回 k ＝ 唯一的 `turnaround` 的 `after_seg_count`）→ `make_rule_result(3, code, TX_REASON[code], ["EV-FORECAST", "EV-AREA"], TB-2 的原因分類)`；**ETA 未知時拋 ValueError**（C-1） |
| `Rule3Input.weather(context)` | 同一計算的 WeatherSegment：新的 `list` 的新純 `dict`，`in_rule3_range` 來自 `judge_rule3` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-67-1 | **ETA 未知的 RuleResult 不輸出，fail closed**：`R3_ETA_UNKNOWN` 的模板「無法估計抵達時間：{eta_unknown_detail}。」的細節由 SPEC-PLN EV-7 依配速表（`min_segments`、各類別的 `n_segments`）算出；`Rule3Context` 沒有配速表，§6.4 (2) 的簽名也沒有。以 ETA 標頭的 `unknown_reason`（英文、沒有 k）或其他文字代替會改變 DD-WX-13 的固定文字（H-3），所以 `evaluate` 拋固定訊息的 ValueError（`planner.evaluate` 記為該候選的 EV-8 評估失敗），不猜測；`weather` 照常回傳每段 `ETA_UNKNOWN`。目前沒有任何呼叫者使用本提供者（WX-5、W-APP-WX 尚未接線），所以沒有既有行為改變 | DD-WX-13；SPEC-VAL 4.3；SPEC-PLN EV-7；CLAUDE.md 的誠信規則；C-1 |
| D-67-2 | **「採用的時段」＝ `pop_for` 回傳的 `periods`**（列出的鄉鎮中與抵達時段重疊的每一個時段，含沒有值的時段）：DD-WX-6 的起點、終點與 `forecast_resolution_h` 都由它們算；`HIGH_ALERT` 而其餘有缺漏時也一樣 | `sources/forecast.py` 的說明「Every period of every listed location that overlaps the window is used」；DD-WX-6 |
| D-67-3 | **`forecast_resolution_h` ＝ 採用時段的 `ForecastPeriod.hours` 的最大值**；不取 `ForecastSource.hours` | TI-70-3；CL-SRC-29 (3)；突變 H4-08、H4-09 |
| D-67-4 | **抵達時間原樣複製**：`SegmentWeather` 存 ETA 列的字串本身；只為查詢解析成 aware datetime；`fromisoformat` 的錯誤（訊息含輸入）不外傳，改為固定訊息 | TI-66-1；DD-WX-8 |
| D-67-5 | **`segment_weather` 的額外 fail closed 核對**：ETA 的 `route_id` 必須是 `segment_towns` 的路線；`unknown` 的列有時間、`ok` 的列沒有時間或 `eta_safe` 早於 `eta_typ` 都拒絕 | DD-WX-4；契約 4；H-4（不以不一致的輸入產生結果） |
| D-67-6 | **`forecast_evidence` 由呼叫者給，但必須恰為本快照的組成**：呼叫者只能選 `source_type`（`live_api`、`snapshot`、`simulated`，SPEC-001 6）與 `source` 的文字（預設 `FORECAST_SOURCE` ＝「中央氣象署鄉鎮天氣預報的降雨機率」；模擬預報由呼叫者寫出處），其餘欄位都由快照決定（`make_forecast_evidence`）。這樣 `Rule3Input` 不可能帶著描述另一份快照的 `EV-FORECAST`（C-2） | §6.4 範圍 (2) 的簽名與範圍 (3)；DD-WX-13；SPEC-001 6 的來源種類 |
| D-67-7 | **`EV-FORECAST` 的寫法**：`coverage` 的起訖是快照中全部時段最早的起點與最晚的終點，寫成「YYYY-MM-DD HH:MM」（DF-7 與 DF-1）；`{h}` 是各 source 的時段長度（`ForecastSource.hours`，3 或 12，依 sources 的順序，以「、」相接），不列出較短的第一個時段的實際長度（C-4）；`version` 依 `sources/dusk.py` 的寫法「`<dataset_id>` 回應 SHA-256 `<sha256>`」，兩個 source 以「；」相接 | DD-WX-13；範圍 (3)「由快照各 sources 的 `snapshot_at`、`dataset_id` 與涵蓋期間組成」 |
| D-67-8 | **`area_evidence` 的核對**：除了 CL-WX-10 的 `source_type = snapshot`，另核對 `version` 等於 `segment_towns.areas_version`（CL-WX-3：快照的 SHA-256；`TownAreas.version` 就是它）與 `coverage` 是 `TX_EV_AREA_COVERAGE`（DD-WX-13）；`snapshot_at` 等欄位由 `Rule3Input` 的 `validate_evidence` 核對（C-3） | CL-WX-3、CL-WX-10、DD-WX-13 |
| D-67-9 | **UNKNOWN 的原因只取範圍內、`pop_class` 是 `null` 的路段**，依 `ETA_UNKNOWN`、`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED` 取最前面的；原因分類取 TB-2 該代碼的唯一分類（`SOURCE_ERROR`、`OUT_OF_COVERAGE`、`NO_SOURCE`），並核對代碼的結果等於 `judge_rule3` 的結果 | §6.4 範圍 (2)；SPEC-001 5.2；TB-2 |
| D-67-10 | **k 的取法**：來回行程恰有一個 `kind = turnaround` 的檢查點、`after_seg_count` 是 int（不是 bool）；沒有、多於一個或 `judge_rule3` 拒絕（0 < k < n 不成立）時拋固定訊息的 ValueError（在 except 區塊之外拋出，沒有 chained exception） | §6.4 範圍 (2)；`evaluate._checked_weather` 的同一來源（`after_seg_count`） |
| D-67-11 | **兩個 callable 共用 `_Provider._compute`**：每次呼叫都重新計算（不快取），所以同一個 `context` 的結果一致，且 `weather` 每次回傳新的物件 | §6.4 範圍 (2)「以同一個內部函式計算」；TI-66-1 |
| D-67-12 | **`dusk_county_names` 的輸入**：`route_segments` 是契約 2 的紀錄（tuple 或 list），`seg_index` 必須依序為 0～n−1；取最後一筆的 `end_lat`／`end_lon`；座標不是有限數時是固定訊息的 ValueError，超出範圍時由 `locate` 拋 `TownsError("invalid_point")`（訊息沒有座標） | CL-WX-5 (1)、(2)；DD-WX-8 |
| D-67-13 | **`dusk_for_route` 的同值**：多個縣市的暮光終相同時取 `county_names` 中較前面的一個（`dusk_county_names` 已排序，所以結果確定） | CL-WX-5 (2)「取最早的暮光終與它的 Evidence」 |
| D-67-14 | **測試的合成資料**：鄉鎮代號 `999…`、名稱「合成…」、預報的 hash 是重複的字元、降雨機率是虛構的；鄉鎮的正方形與路線都在 0°N、0°E 附近的海上（路線沿用 `test_integration_rte.py` 的公式）；沒有任何真實的界線、測站、座標或預報值 | 派工的合成資料限制；§6.0 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

- 沒有讀取 `../src-boundary-raw/`、`../cwa-probe-raw/`、真實的鄉鎮快照、真實的預報或暮光終回應；測試的資料都是合成的（D-67-14）。

### 8.2 新測試與突變

- 主 checkout、既有的 `.venv`、`-p no:cacheprovider`：`tests/test_planner_weather.py tests/test_planner_rule3_provider.py` → **`192 passed`**（實作 commit 之前的最後一次與 `tests/test_planner_wx.py` 一起執行：`255 passed`）。相關的既有測試（`test_planner_wx.py`、`test_plan_wx.py`、`test_routes_towns.py`、`test_sources_forecast.py`、`test_sources_dusk.py`、`test_planner_pln3.py`）與兩個新檔一起：`1249 passed`（加入 70 的邊界案例之前）。
- **`tmp_path` 的位置**：以 `--basetemp tests/.basetemp-wx4`（repo 之內，執行後刪除）執行兩個新檔：`191 passed`（邊界案例加入之前的數）；預設的位置（repo 之外）：見上一項。第 8.4 節的完整 pytest 使用預設的暫存根目錄。
- **突變**（確認測試會抓到違反）：`…/scratchpad/wx4/mutate.py`（SHA-256 `2402eda7a834b70f9e2ea482c298630b14df76d9c4c5b61794129b48cff84a0c`）在 scratchpad 中以 `git -c core.longpaths=true -c core.autocrlf=false worktree add --detach` 建立 HEAD（`dd60c9f`）的 worktree，複製本 Ticket 的四個檔，只在**複本**上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q` 兩個新檔，之後還原並斷言位元相同；完成後 worktree 已移除。**主 checkout 的檔案從未被修改**（結束時以 `cmp` 確認四個檔與主 checkout 相同）。M00（匯入時拋例外）被抓到，證明測試匯入的是複本；未突變的複本通過。
- 結果：**57 個突變全部被抓到**（H-4 38 個、H-3 11 個、H-2 7 個；另加 M00）。第一輪只有 H4-03（`>= 70` 改成 `> 70`）沒有被抓到：恰為 70 而沒有其他缺漏時兩者的輸出相同（分級本身給 `HIGH_ALERT`），只有在部分對應失敗或缺漏時才不同。加入「部分對應失敗而其餘恰為 70」的案例（`test_ac1_step4_…[70]`）之後重跑，全部被抓到。證據：`…/scratchpad/wx4/mutation-results.json`（SHA-256 `cfe16ca2fe06cf10f324d935c461860ec600dfb2bc7ffe6d3b82a40b1118aece`）。這些檔不進 git。

| # | 突變（H-4） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H4-01 | ETA 未知時不填 `null` | H4-20 | 沒有縣市時給 `SOURCE_ERROR` |
| H4-02 | 不檢查沒有鄉鎮的路段 | H4-21 | 對應失敗時給預設的縣市 |
| H4-03 | 門檻 `>= 70` → `> 70` | H4-22 | 取第一段而不是最後一段的終點 |
| H4-04 | 沒有 FAIL 優先 | H4-23 | 縣市界上只查第一個縣市 |
| H4-05 | 先看部分對應失敗、再看 `pop_for` 的狀態 | H4-24 | 不做 DD-WX-7 的核對 |
| H4-06 | 忽略部分對應失敗 | H4-25 | k ＝ `after_seg_count` ＋ 1 |
| H4-07 | 缺漏時給 0／`LOW` | H4-26 | k 取自起點檢查點 |
| H4-08 | `forecast_resolution_h` 取最小值 | H4-27 | 原因順序：`OUT_OF_COVERAGE` 先於 `FORECAST_UNAVAILABLE` |
| H4-09 | `forecast_resolution_h` 取資料集的長度 | H4-28 | 範圍外的原因也算 |
| H4-10 | 時段起點取最晚的起點 | H4-29 | 取順序中最後的原因 |
| H4-11 | 時段終點取最早的終點 | H4-30 | ETA 未知時輸出猜測的文字而不是 fail closed |
| H4-12 | 抵達時間改寫（不是原樣） | H4-31 | 提供者接受 `county` 的快照 |
| H4-13 | `segment_weather` 接受 `county` 的快照 | H4-32 | `EV-AREA` 接受任何來源種類 |
| H4-14 | 接受有時間的未知 ETA | H4-33 | 不核對 `EV-AREA` 的 `version` |
| H4-15 | 不核對 ETA 的路線 | H4-34 | 不核對 `EV-FORECAST` 與快照 |
| H4-16 | 接受缺少的 ETA 列 | H4-35 | `snapshot_at` 取最晚者 |
| H4-17 | 暮光終取最晚者 | H4-36 | 來回行程給預設的 k（n／2） |
| H4-18 | 忽略沒有值的縣市 | H4-37 | `in_rule3_range` 不來自 `judge_rule3` |
| H4-19 | `NO_SOURCE` 先於 `SOURCE_ERROR` | H4-38 | 缺少分級時給 PASS |

| # | 突變（H-3） | # | 突變（H-3） |
| --- | --- | --- | --- |
| H3-01 | `reason` 不是 `TX_REASON` 的文字 | H3-07 | 不核對 `EV-AREA` 的 `coverage` |
| H3-02 | `coverage` 的分隔符號改變 | H3-08 | `version` 沒有回應的 hash |
| H3-03 | `coverage` 的時間寫成 ISO 形式 | H3-09 | `live_api` 的時間寫在 `snapshot_at` |
| H3-04 | Evidence 少了 `EV-AREA` | H3-10 | 原因分類不是 TB-2 的 |
| H3-05 | Evidence 的順序改變 | H3-11 | WeatherSegment 的 `evidence_id` 不是 `EV-FORECAST` |
| H3-06 | 預設的出處文字改變 | | |

| # | 突變（H-2） | # | 突變（H-2） |
| --- | --- | --- | --- |
| H2-01 | WeatherSegment 多了鄉鎮的欄位 | H2-05 | 提供者的 `repr` 顯示 `route_id` |
| H2-02 | DD-WX-7 的訊息帶出路線紀錄 | H2-06 | `weather.py` 匯入 `validator` |
| H2-03 | ETA 列的訊息帶出值 | H2-07 | `weather.py` 匯入 `urllib.request` |
| H2-04 | 終點的訊息帶出座標 | | |

### 8.3 FM-6、兩個 `prompts.py`、R-S9 與 E1 凍結（§6.0、派工）

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files`（主 checkout，本 Ticket 的檔在工作目錄中） | 16 個檔，**完全相同**；新模組不在 FM-6 的範圍內 |
| `manifest_violations(FM-20261120-01)` | `[]` |
| 兩個 `prompts.py` | `git diff --quiet HEAD` 成立；SHA-256 `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（`planner/llm/prompts.py`）、`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（`experiments/e2/prompts.py`）；既有測試（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 等）在完整 pytest 中通過 |
| **R-S9**（產品的三個 system prompt 與三個 `*_OUTPUT_SCHEMA`） | 以 `git -c core.autocrlf=false archive <commit> src` 匯出 `cb2b0b1`（派工的基準）、`8242198`（實作 commit 的 parent）與 `4a70acd`（實作 commit），在 `python -I` 下由各自的匯出匯入 `moto_copilot.planner.llm.prompts`（腳本 `…/scratchpad/wx4/rs9/rs9.py`，SHA-256 `1b279a9a43f6f25cd1445e0c299c913ff29779626fc185161024691dcedba256`）：三個匯出的雜湊**完全相同**——`UNDERSTAND_SYSTEM` `6d37f33a…9753`、`REPLAN_SYSTEM` `ff16e880…cda5`、`EXPLAIN_SYSTEM` `627c32d0…02bc3`、`UNDERSTAND_OUTPUT_SCHEMA` `57d47612…e250`、`REPLAN_OUTPUT_SCHEMA` `3b353404…74bb1`、`EXPLAIN_OUTPUT_SCHEMA` `74e6f058…847d`（schema 是排序鍵、無空白的 canonical JSON）；匯入 `planner.llm.prompts` 之後 `planner.weather`、`planner.rule3_provider` 都沒有被載入。結果檔 `4a70acd.json`（SHA-256 `0a9733bd…6fef`）、`8242198.json`（`cfc3af7c…45ca`）、`cb2b0b1.json`（`73c415a9…55e7`），只差 `prompts_file` 的路徑。另有 P: `test_r_s9_planner_llm_does_not_import_the_new_modules` |
| `validator/rule3.py`、`contracts/`、`planner/llm/budget.py`、`transport.py`、`experiments/e2/manifest.py` | 沒有修改（`git show --stat 4a70acd` 只有四個新檔） |

`planner/weather.py`、`planner/rule3_provider.py` 是 SPEC-WX 第 4 節第 4 項列出的 EF-6 新檔（D-9 項目），在第二階段依 R-S7 進入 E2 的凍結清單；本 Ticket 不處理。

### 8.4 完整 pytest（LF worktree）

- **權威的執行**：`git -c core.autocrlf=false -c core.longpaths=true worktree add --detach C:/Users/yotsu/AppData/Local/Temp/wx4pt 4a70acd`（repo 之外；`git ls-files --eol -- src tests` 全部是 `i/lf`，`git status` 乾淨）；venv 以 `C:\Users\yotsu\AppData\Local\Programs\Python\Python311\python.exe -m venv --without-pip .venv` 離線建立，`site-packages` 中的一個 `.pth` 指向主 checkout 的 `.venv\Lib\site-packages`；確認 `jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`，且單獨的 `python` 匯入不到 `moto_copilot`（只經 `pyproject.toml` 的 `pythonpath = ["src"]` 取得 worktree 自己的 `src`）。指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，預設的暫存根目錄；15:48:59 開始、15:56:51 結束（+08:00）。結果：**15582 passed in 469.72s (0:07:49)**，exit 0；輸出中 failed、error 的計數是 0。輸出檔 `…/scratchpad/wx4/full-pytest.txt`（SHA-256 `e30e7ad5f14df962b41338eb14a25bc12ecd07f4b30686fb85a6df0769cb247b`，不進 git）。之後 worktree 已以 `git worktree remove --force` 移除（`git worktree list` 中沒有它，目錄也不存在）。
- 以背景指令執行、等待完成後取得結果；執行期間沒有修改受測的樹（它是 commit 的匯出）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 範圍

- `git show --stat 4a70acd`：只有 `src/moto_copilot/planner/weather.py`、`src/moto_copilot/planner/rule3_provider.py`、`tests/test_planner_weather.py`、`tests/test_planner_rule3_provider.py`，都是 §6.4 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（§6.0）：本 Executor 沒有改動。其他 Executor 的檔沒有讀寫或 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：四個檔都是 `i/lf w/lf`）。

### 8.6 H-4、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）與 H-2 的判定

**H-4（決策關卡的 fail closed）**
- 缺漏、失敗、超出涵蓋的每條路徑都有測試顯示結果是 `null` 與原因、規則 3 的 UNKNOWN 或明確的錯誤，而不是 PASS 或預設值：ETA 未知、沒有鄉鎮、鄉鎮不在預報中、空白值、超出涵蓋、部分對應失敗（AC(1)、AC(3)；`test_ac1_no_missing_value_is_ever_low`；H4-01～H4-07、H4-27～H4-29、H4-38）。
- FAIL 優先：範圍內有 `HIGH_ALERT` 時，不論其他路段或同一路段的缺漏（AC(1) step 4、AC(3)；H4-03、H4-04）。範圍以外的值不影響結果（AC(2)；H4-28、H4-37）。
- 不一致的輸入不產生結果：`county` 的快照、另一條路線的 `SegmentTowns`、ETA 的路線或列不符、沒有可用的折返點、不是本快照的 `EV-FORECAST`、不是 `snapshot` 的 `EV-AREA`（AC(4)、(5)、(12)；H4-13～H4-16、H4-24～H4-26、H4-31～H4-36）。
- 暮光終：對應失敗是 `NO_SOURCE`，任一縣市沒有值是 UNKNOWN，規則 1 不因此是 PASS（AC(9)～(11)；H4-17～H4-23）。
- ETA 未知的 RuleResult：不以猜測的文字輸出，fail closed（D-67-1；H4-30），route 至 DA（C-1）。

**H-3（固定文字與宣稱）**
- `reason` 是 `TX_REASON` 的 DD-WX-13 文字（沒有填入任何值），原因分類與指引是 TB-2、TB-3 的；Evidence 是 `EV-FORECAST`、`EV-AREA`（H3-01、H3-04、H3-05、H3-10）。
- `EV-FORECAST` 的 `coverage` 以 `TX_EV_FORECAST_COVERAGE` 與 `TX_EV_FORECAST_HOURS_SEPARATOR` 組成；`EV-AREA` 的 `coverage` 必須是 `TX_EV_AREA_COVERAGE`；模擬預報的 `source_type` 是 `simulated` 且 `simulated = true`（`validate_evidence` 通過；H3-02、H3-03、H3-06～H3-09）。
- 用語：兩個模組的說明寫明高降雨機率提醒是本專題自訂的分類、不是氣象署發布的警報，降雨機率是整個預報時段的值；`test_plan_con1._wording_violations` 對兩個模組都是空的（沒有「警特報」「百分位」「已驗證」等字）。本 worklog 沒有任何未執行的結果被寫成通過。

**H-2 的判定（C-6）**：DA 沒有為 WX-4 標示 H-2。依第 3.2 節的六項判定：本 Ticket 不開啟 GPX 或 `data/` 的檔、不決定衍生輸出的位置、不做隱私裁切、不組成送往第三方的內容（T7 的輸出屬 WX-5）、fixture 與紀錄中的座標都是可證明的合成資料、不碰 `.gitignore`；所以判定**不涉及**。模組在記憶體中讀契約 2 的路段終點（`matches` 的核對、`dusk_county_names` 的終點），DD-WX-8 的要求仍照做並驗證（AC(8)；H2-01～H2-07）。若 DA 或 Reviewer 認為涉及，第 8.2 節的 H-2 突變與 AC(8) 的測試就是對應的證據。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。

### 8.7 私有資料、憑證與外部活動

- 沒有讀取、列出或搜尋 `data/`、`.env`、`../src-boundary-raw/`、`../cwa-probe-raw/`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：兩個新測試檔的 autouse fixture 使 socket 的連線失敗，並以計數的假 `anthropic` 模組確認沒有建立 client。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。建議在 Q-67-1 的決定與它帶來的 correction 之後再派 R1（否則 R1 的 subject 會在 correction 時改變）。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **BLOCKED：ETA 未知時規則 3 的 `reason` 沒有來源**（D-67-1）。**Q-67-1**：ETA 的 `status = unknown` 時，規則 3 的 RuleResult 是 UNKNOWN `R3_ETA_UNKNOWN`（`UPSTREAM_UNKNOWN`），它的固定文字（DD-WX-13，與 `R1_ETA_UNKNOWN` 共用）是「無法估計抵達時間：{eta_unknown_detail}。」，細節依 SPEC-PLN EV-7 由配速表算出（`min_segments` 與各類別的 `n_segments`）。提供者的 `evaluate(context)` 只收到 `Rule3Context`（路線、路段、檢查點、ETA 標頭與各列、行程型態、規劃日期），其中沒有配速表；§6.4 (2) 的 `build_rule3_input` 也不收配速表。細節從哪裡來？ (A) WX-3 在 `Rule3Context` 加 `eta_unknown_detail: str \| None`，由 `planner.evaluate._rule3` 以它已為規則 1、2 算出的同一個 `eta_unknown_detail(...)` 填入，WX-4 以它填模板（**建議**：文字只有一個來源，規則 1～3 一致，提供者不持有配速表；是 WX-3 的檔的 D-9 變更，`Rule3Context` 不在 `planner/llm/` 送出的內容中）；(B) `build_rule3_input` 另收配速表的標頭與類別（或一個細節的 callable），呼叫 `planner.evaluate.eta_unknown_detail`（改 §6.4 的簽名）；(C) 規則 3 改用不含細節的固定文字（改 DD-WX-13）。**目前的行為**：`evaluate` 拋固定訊息的 ValueError（`evaluate_round` 記為 EV-8 評估失敗），`weather` 照常回傳 `ETA_UNKNOWN`；目前沒有呼叫者，WX-5 接線之前必須決定 | **Design Authority**（阻擋 WX-4 結案；WX-5 的派工之前） |
| C-2 | **`forecast_evidence` 的讀法**（D-67-6）：由呼叫者給，但必須恰為 `make_forecast_evidence(snapshot, source_type=…, source=…)`；WX-5（`bank.py` 的 `weather.forecast_evidence`）與 W-E2-DATA 應以 `make_forecast_evidence` 產生它，模擬預報給 `source_type = "simulated"` 與自己的出處文字 | Reviewer；WX-5 的 Executor（資訊） |
| C-3 | **`area_evidence` 多了兩項核對**（D-67-8）：`version` 必須等於 `SegmentTowns.areas_version`（＝`TownAreas.version`），`coverage` 必須是 `TX_EV_AREA_COVERAGE`；W-E2-DATA／WX-5 依 CL-WX-3 建立 `EV-AREA` 時要用同一個值 | Reviewer；WX-5 的 Executor（資訊） |
| C-4 | **`EV-FORECAST` 的 `{h}` 列出 sources 的資料集長度（3、12）**，不列出 SRC-9 較短的第一個時段的實際長度（例如 6）；`coverage` 的時間寫成「YYYY-MM-DD HH:MM」（D-67-7）。若 DA 要列出實際出現的每一種長度，只改 `make_forecast_evidence` 一行與兩個測試 | Design Authority（資訊；確認讀法） |
| C-5 | **`segment_weather` 的額外核對**（D-67-5）：ETA 的 `route_id` 必須是 `SegmentTowns` 的路線；WX-5 的 T7 以同一個 ETA 呼叫時自然成立 | Reviewer；WX-5 的 Executor（資訊） |
| C-6 | **H-2 判定為不涉及**（第 8.6 節）；DD-WX-8 的要求仍以 AC(8) 與 7 個 H-2 突變驗證 | Design Authority（資訊；不同意時判定） |
| C-7 | **`git worktree prune` 的副作用**：第一次在 scratchpad 建立突變用的 worktree 時因路徑過長失敗，本 Executor 為清除失敗的 worktree 執行了 `git worktree prune`，它同時移除了 65 個已標為 `prunable`（目錄已不存在）的其他 worktree 的管理資料（`C:/Users/yotsu/AppData/Local/Temp/` 下的 `ag46r1`、`ag48r1`、`ag48r2`、`cl39r1`～`clsiarte` 的 7 個、`cx17r1`～`cxsiaval` 的 55 個）。目錄本來就不存在，沒有任何檔案或現存的 worktree 受影響（之後 `git worktree list` 仍列出全部現存的 worktree），但這是本 Ticket 範圍外的 `.git` 管理資料變更 | Orchestrator（資訊） |
| C-8 | **Issue #67 的內文沒有讀回**；以 SPEC-WX §6.0、§6.4、§15 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-9 | **真實資料 NOT VERIFIED**：真實的鄉鎮快照、真實的氣象署預報與暮光終、私有騎乘資料的端到端行為都沒有執行；本 Ticket 的測試全部是合成資料。屬 W-E2-DATA、W-E2-WX、WX-5；私有資料屬 acceptor | Orchestrator（資訊） |
| R-1 | Q-67-1 的決定與之後的 targeted correction | Design Authority → Orchestrator |
| R-2 | Independent audit（第 9 節） | Orchestrator |
| R-3 | WX-5 的派工（依賴 WX-4 結案） | Orchestrator |
| R-4 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `4a70acd`；SHA-256 是 `git show 4a70acd:<path> | sha256sum`，LF）：
  - `src/moto_copilot/planner/weather.py`：`93b80397d5e2ad276998d3cb86a4f48ab492fa268eb12a551a2dc970d9af0c68`
  - `src/moto_copilot/planner/rule3_provider.py`：`bba79e30a72fac342d583d1e1bb761cca33f19cdf18522d1427387c19070704b`
  - `tests/test_planner_weather.py`：`627948710a62f1f97d4fd3a4abb4084dfdaf40b41a7fcb4aa3fabf2ea5743393`
  - `tests/test_planner_rule3_provider.py`：`5454f6102e513bff849b65206530d5ba623a451d23e4740474e3b7c3273f6038`
- 新增：本 worklog `docs/governance/records/worklog/issue-67.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`4a70acd`（parent `8242198`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、其他 Executor 的檔，或任何 `.env`、GPX、`data/` 的檔案。Commit message 沒有任何 Claude 或工具的標記。

## 12. 沒有做的事

- 沒有讀取任何真實的界線檔、快照、預報或暮光終回應；沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`。
- 沒有修改 `planner/types.py`、`evaluate.py`、`run.py`、`planner/llm/`、`plan/`、`validator/`、`routes/`、`sources/`、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔、兩個 `prompts.py`、`experiments/` 或 `app/`。
- 沒有以任何文字填入 `R3_ETA_UNKNOWN` 的細節（C-1）；沒有實作縣市層級的路徑；沒有做 E2 的接線或產品介面的顯示。
- 沒有修改或讀取 GitHub Issue #67；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 決定的事項列在第 10 節。

## 13. Correction（cycle 1，CL-WX-14、CL-WX-15）

本節依 Orchestrator 的 targeted correction 指示追加（HEAD `9d17fd0` 時開始 commit；契約 `derivation-spec-wx.md` §15 的 CL-WX-14、CL-WX-15，commit `07b38e3`）；上文沒有改動。與檔首「狀態」列或上文不一致時以本節為準。

### 13.1 契約

- **CL-WX-14**（Q-67-1 採 (A)）：#67 的「檔」列擴大到 `src/moto_copilot/planner/types.py` 與 `src/moto_copilot/planner/evaluate.py`，各只限一處（R-S2 (b)／D-9；#66 不重開）。K-1：`Rule3Context` 在最後加 `eta_unknown_detail: str | None = None`，`__post_init__` 核對（`None` 或沒有控制字元的非空字串；ETA 是 `ok` 時必須是 `None`）。K-2：`_rule3` 傳入 `evaluate_round` 已為規則 1、2 算出的 `detail`。K-3：ETA 未知時是 UNKNOWN `R3_ETA_UNKNOWN`／`UPSTREAM_UNKNOWN`，DD-WX-13 的模板填入細節；細節是 `None` 時固定訊息的 `ValueError`；移除暫時的拒絕。K-4：測試。R-S9 適用。
- **CL-WX-15**：C-4 確認（`{h}` 是資料集的時段長度，時刻 `YYYY-MM-DD HH:MM` 當地時間）；**H-2 適用於 WX-4**（判定 3.2；`dusk_county_names` 讀路段端點座標，`SegmentTowns` 帶契約 2 的端點），DD-WX-8 的既有測試即足夠。

### 13.2 修改（correction commit `ad040dc`，parent `9d17fd0`）

| 檔 | 修改 | K |
| --- | --- | --- |
| `src/moto_copilot/planner/types.py` | `Rule3Context` 的最後一個欄位 `eta_unknown_detail: str \| None = None`；`__post_init__` 的三項核對（不是 `str` → TypeError；空字串或含 U+0000～U+001F、U+007F～U+009F → ValueError；`eta_header["status"] == "ok"` 而不是 `None` → ValueError）；類別說明加一段。`repr` 不變（不列出內容） | K-1 |
| `src/moto_copilot/planner/evaluate.py` | `_rule3` 多一個參數 `eta_unknown_detail`，建立 `Rule3Context` 時傳入；`_candidate` 以已算出的 `detail` 呼叫它（ETA 是 `ok` 時 `detail` 本來就是 `None`）。沒有其他修改 | K-2 |
| `src/moto_copilot/planner/rule3_provider.py` | 移除暫時的拒絕；`R3_ETA_UNKNOWN` 時 `reason = TX_REASON["R3_ETA_UNKNOWN"].format(eta_unknown_detail=context.eta_unknown_detail)`，`context.eta_unknown_detail is None` 時拋「rule3_provider: an unknown ETA needs the context's eta_unknown_detail (CL-WX-14)」；模組說明的對應段落改寫 | K-3 |
| `tests/test_planner_rule3_provider.py` | 新增 6 個測試函式（collect 新增 13 個測試）；本 Executor 自己的 `test_an_unknown_eta_gives_null_weather_and_evaluate_fails_closed` 依 K-3 改為 `test_an_unknown_eta_without_the_detail_gives_null_weather_and_evaluate_refuses`（核對的訊息由「Design Authority」改為「eta_unknown_detail」，其餘斷言相同）。`tests/test_planner_weather.py` 與 repo 中其他既有測試**都沒有修改** | K-4 |

`git show --stat ad040dc`：只有上列四個檔（`types.py` 16 行、`evaluate.py` 10 行、`rule3_provider.py` 26 行、測試 102 行）；四個檔都是 `i/lf w/lf`。`weather.py` 不變。

SHA-256（`git show ad040dc:<path> | sha256sum`，LF）：`types.py` `68f7aa93143e14bca6b132ad3f7a193d363ab90b2bac0b9444a8add8fbc9147e`；`evaluate.py` `b316ed5f95faba887ff4b9b431b7103b0399de8d6fb705ba3a8ab63607d7f986`；`rule3_provider.py` `a7a314f72ab4a2bdae37451a05b114bc26536853a183c36f25b1c27acf3b4955`；`tests/test_planner_rule3_provider.py` `d0cbcbb400cd0a48c88f3de09dce3c962d92d2a024145bf5e9c19643cdfa7dc3`。`weather.py` 與 `tests/test_planner_weather.py` 仍是第 11 節的值。

### 13.3 K-4 的測試（`tests/test_planner_rule3_provider.py`）

| 要求 | 測試 | 判定 |
| --- | --- | --- |
| 經 `evaluate_round` 的端到端：ETA 未知時規則 3 是 `R3_ETA_UNKNOWN`，細節與規則 1 完全相同 | `test_k4_through_evaluate_round_rule_3_has_rule_1s_detail`（`test_planner_pln3.py` EV-7 的同一做法：`min_segments = 10` 的合成配速表使 ETA 未知；每個候選的規則 3 是 UNKNOWN／`UPSTREAM_UNKNOWN`，`reason` 與規則 1、2 的 `reason` 逐字相同、細節非空；逐段天氣都是 `null`；round 完成） | PASS |
| K-2：ETA 是 `ok` 時不傳細節 | `test_k2_an_ok_eta_passes_no_detail`（以 spy 記錄評估建立的每個 `Rule3Context`：全部是 `None`） | PASS |
| K-3：細節填入模板 | `test_k3_an_unknown_eta_with_the_detail_is_r3_eta_unknown_with_the_template`（直接呼叫：`reason` ＝ `TX_REASON` 模板填入細節，原因分類、指引、Evidence；預報的 95 不出現在天氣中） | PASS |
| K-3：細節是 `None` 時拒絕 | `test_an_unknown_eta_without_the_detail_gives_null_weather_and_evaluate_refuses`（固定訊息、沒有 chained exception；`weather` 照舊） | PASS |
| K-1：欄位在最後、有預設值，既有的建立方式不變 | `test_k1_the_field_is_last_with_a_default_and_old_constructions_are_unchanged`（七個位置參數 → `None`；第八個位置參數；`repr` 不變且不含細節） | PASS |
| K-1：型別、空字串、控制字元 | `test_k1_a_detail_that_is_not_a_non_empty_text_without_control_characters_is_refused[8]`（int、bytes、list → TypeError；`""`、`\n`、`\t`、`\x7f`、`\x85` → ValueError） | PASS |
| K-1：`ok` 時不是 `None` | `test_k1_a_detail_with_an_ok_eta_is_refused` | PASS |
| 既有的 `Rule3Context` 建立方式（`test_planner_pln2.py` 的七個位置參數、`test_app_backend.py` 的關鍵字等） | 既有測試沒有修改，在完整 pytest 中通過（第 13.6 節） | PASS |

- 兩個 WX-4 測試檔：`205 passed`（主 checkout；`test_planner_rule3_provider.py` collect 90 個、函式 40 個；`test_planner_weather.py` 仍是 115 個）；與 `test_planner_wx.py` 一起 `268 passed`。
- 建立 `Rule3Context` 或使用評估的既有測試檔（`test_e2_groups.py`、`test_e2_runner.py`、`test_integration_pln.py`、`test_planner_pln2.py`、`test_planner_pln3.py`、`test_planner_pln4.py`、`test_planner_pln5.py`、`test_planner_rule3_provider.py`、`test_planner_wx.py`、`test_pln_live.py`、`test_sources_fuel_val2.py`、`test_sources_road_events.py`）在 commit 之前：`2153 passed in 335.53s`。

### 13.4 突變

- **第 8.2 節的計數更正**：第一輪是 **56 個突變**（H-4 38、H-3 11、H-2 7）**加上 M00**，共 57 項；第 8.2 節與第一次的 return 寫成「57 個突變……另加 M00」是本 Executor 的計數錯誤（`mutation-results.json` 有 58 筆，含未突變的基準 `BASE`）。被抓到的結論不變。
- 本輪：`…/scratchpad/wx4/mutate2.py`（SHA-256 `be2e016f134df3902e4f753713245f06c0fa50b1956b3531363d2fdb121fcab2`）以同一方式在 scratchpad 的 worktree（HEAD `1b3b0d5`，複製本 Ticket 的六個檔的工作版本）上執行，只改複本，結束時以 `cmp` 確認六個檔與主 checkout 相同，worktree 已移除。內容：第一輪的 56 個（兩項配合 K-3 改了要替換的字串：H4-30 改為「細節是 `None` 時不拒絕」，H3-01 改為 `reason = TX_REASON[code]` 那一行；意義相同）＋CL-WX-14 的 8 個＋M00。結果：**64 個突變與 M00 全部被抓到**（`mutation-results-2.json`，SHA-256 `eb12615aaead08d9e8f229441edeae8195fe1aee91d91b27a8723df530be657e`）。

| # | 突變（CL-WX-14） | # | 突變（CL-WX-14） |
| --- | --- | --- | --- |
| K-01 | `_rule3` 不傳細節（指示的第一項） | K-05 | 接受含控制字元的細節 |
| K-02 | 提供者以其他文字代替細節（第二項） | K-06 | 接受空字串 |
| K-03 | ETA 是 `ok` 時接受非 `None` 的細節（第三項） | K-07 | 接受不是 `str` 的細節 |
| K-04 | 評估傳入改過的細節 | K-08 | 欄位的預設值不是 `None` |

### 13.5 R-S9、FM-6 與凍結的檔

- **R-S9**（`planner/types.py` 在 `planner/llm` 的匯入閉包中）：以 `git -c core.autocrlf=false archive <commit> src` 匯出 `8242198` 與 `ad040dc`，在 `python -I` 下各自匯入 `moto_copilot.planner.llm.prompts`（同一腳本 `rs9.py`，SHA-256 `1b279a9a…a256`；`ad040dc` 的匯出中 `types.py` 確實含 `eta_unknown_detail`）。兩者**完全相同**：`UNDERSTAND_SYSTEM` `6d37f33a1bacd25a6dc5a43ca63e1415989eb34cc612d1225c63e78153089753`、`REPLAN_SYSTEM` `ff16e880e609e07c8987528dd31b3a3c2154431924fb4ad82f5e1530e943cda5`、`EXPLAIN_SYSTEM` `627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3`、`UNDERSTAND_OUTPUT_SCHEMA` `57d476123495a0a0e586ac4896685b04a8d0c694330c531141a85f2c389be250`、`REPLAN_OUTPUT_SCHEMA` `3b353404257bc4a8b847f425f0019168f4840e16edc00b6daf91999b7a474bb1`、`EXPLAIN_OUTPUT_SCHEMA` `74e6f058401ad18c15d7d137e181872824c610aa807b7830a241b2a3c1ec847d`（schema 是排序鍵、無空白的 canonical JSON）；兩者都沒有載入 `planner.weather`、`planner.rule3_provider`。結果檔 `ad040dc.json`（SHA-256 `24d9fd3e…19d9`）、`8242198-again.json`（`cfc3af7c…45ca`，與第 8.3 節的 `8242198.json` 位元相同）。
- FM-6：`code_fingerprint` 的 16 個檔與 `FM-20261120-01.json` 完全相同、`manifest_violations` 是 `[]`；FM-6 不含 `planner/` 的檔。
- `git diff --quiet 8242198 ad040dc -- experiments/e2/prompts.py src/moto_copilot/planner/llm/ src/moto_copilot/validator/ src/moto_copilot/contracts/ experiments/e2/manifest.py` 成立（不變）。`8242198..ad040dc` 中 `src/`、`tests/`、`experiments/e2/`、`app/` 的其他差異是本 Ticket 的 `4a70acd` 與其他 work item 的檔（`experiments/e2/bank/E2-VOCAB-v1.json`、`tests/test_e2_data_town_oracle.py`），本 Executor 沒有碰。
- 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。

### 13.6 完整 pytest（LF worktree）

- `git -c core.autocrlf=false -c core.longpaths=true worktree add --detach C:/Users/yotsu/AppData/Local/Temp/wx4c1 ad040dc`（repo 之外的短路徑；`src`、`tests` 的 163 個檔都是 `i/lf`）；venv 以 `python -m venv --without-pip` 離線建立，`.pth` 指向主 checkout 的 `.venv\Lib\site-packages`；`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；單獨的 `python` 匯入不到 `moto_copilot`。`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，預設的暫存根目錄；16:28:17～16:44:10（+08:00）。
- 結果：**15725 passed in 950.45s (0:15:50)**，exit 0；failed、error 的計數是 0。輸出檔 `…/scratchpad/wx4/full-pytest-2.txt`（SHA-256 `723697acd8f2c2de4c68a1db17a581a5d50ca773f6eaa73c8736a1bcd0fc96aa`，不進 git）。同一 checkout 中其他 Executor 同時在工作，耗時比第 8.4 節長。worktree 已以 `git worktree remove --force` 移除（`git worktree list` 與目錄都沒有它）。**沒有再執行 `git worktree prune`。**

### 13.7 高風險類別（更新）

| 類別 | 判定 | 依據與核對 |
| --- | --- | --- |
| H-2 | **涉及**（CL-WX-15 (2)；取代第 8.6 節「不涉及」的判定與 C-6） | 判定 3.2：`dusk_county_names` 讀契約 2 路段端點的座標，`SegmentTowns` 帶契約 2 的端點（CL-WX-7）。核對：輸出（WeatherSegment、RuleResult、Evidence、PlanResult）、錯誤訊息、`repr` 沒有座標、鄉鎮或縣市（AC(8)；H2-01～H2-07）；新的 `eta_unknown_detail` 不出現在 `Rule3Context` 的 `repr`（`test_k1_…`），它的內容是 EV-7 的類別名稱與段數，沒有座標；fixture 的座標都是合成的；閘門 0 |
| H-3 | 涉及（不變） | `R3_ETA_UNKNOWN` 的文字是 DD-WX-13 的模板，細節是評估為規則 1、2 計算的同一個值（`test_k4_…`；K-02、K-04） |
| H-4 | 涉及（不變） | ETA 未知時是 UNKNOWN，不是 PASS；沒有細節時拒絕，不以空的或其他文字代替（`test_an_unknown_eta_without_the_detail_…`；H4-30、K-01） |

### 13.8 Concerns 的狀態

| # | 狀態 |
| --- | --- |
| C-1 | **已處置**：DA 以 CL-WX-14 採 (A)，K-1～K-4 已實作（`ad040dc`）。AC(1) 的「ETA unknown」與規則 3 的 RuleResult 現在都是 PASS；第 5 節中的 BLOCKED 與第 7 節 D-67-1 的 fail closed 由本節取代 |
| C-4 | **已確認**（CL-WX-15 (1)） |
| C-6 | **由 DA 改判**：H-2 適用（CL-WX-15 (2)；第 13.7 節） |
| C-2、C-3、C-5、C-8、C-9 | 不變（資訊） |
| C-7 | 不變；本輪沒有再執行 `git worktree prune` |
| C-10 | **新**：本 correction 擴大了 #67 的 subject——最終受審 subject 是 `4a70acd`（新模組）＋`ad040dc`（correction），R1 的 BASE 是 `8242198`。`types.py`、`evaluate.py` 的差異只有 K-1、K-2 | 

### 13.9 Binding 與 bounded assignments

- 自我觀測（不是派工者的正式核對）：agentId `a7d06ca908fe3767b` 的 `.jsonl` 在寫本節時是 {(`claude-opus-5-5`, `high`): 241 則}，只有一個元素。
- 本輪也沒有派工任何 bounded assignment 或 subagent；沒有 escalation 或替代。

### 13.10 Commit 與 remaining work

- Correction（受審 subject 的一部分）：`ad040dc`（parent `9d17fd0`），以 `git add -- <四個檔>` 與 `git commit --only -m … -m … -- <四個檔>`；本節（record-only）在之後的 commit，只含本 worklog。沒有 stage 其他 Executor 的檔（`experiments/e2/bank/`、`experiments/e2_data/` 等）或 `docs/review/ui-delta-review-20261120.zip`；沒有 push。
- Remaining：independent audit（R1，BASE `8242198`，subject `4a70acd`＋`ad040dc`；H-2、H-3、H-4 的最低核對與 R-S9 (a)）由 Orchestrator 派工；之後 WX-5。Push、PR、合併保留給 acceptor（RB-1）。

## 14. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 239 之後，HEAD `3bfcc79`）；上文沒有改動。與檔首「狀態」列或上文不一致時以本節為準。

### 14.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-67-c1-r1.md`（commit `3af9d13`，SHA-256 `95260d49ab931f87077ec224d3581290d4365f8ceb0eff18effe168de50adc53`）；`primary_reviewer`：agy `gemini-4-neon-medium`（fresh，worktree `ag67r1`，HEAD `568ce4b`，BASE `8242198`）；派工 run record 事件 237，結果事件 239。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 1。Reviewer 自行執行：受審 commit 與檔案範圍（6 個檔的 LF blob SHA-256 與本 worklog 第 11、13.2 節相同）、CL-WX-14 擴充檔案的隔離（`types.py`、`evaluate.py` 只有 K-1、K-2）、凍結檔案與 FM-6（`manifest_violations` 是 `[]`，16 個檔相同，兩個 `prompts.py` 的 SHA-256 與第一階段紀錄相同）、**R-S9**（自行以 `8242198`、`ad040dc` 的 `git archive` 匯出在 `python -I` 下匯入：3 個 system prompt 與 3 個 `*_OUTPUT_SCHEMA` 的 SHA-256 相同，與本 worklog 第 13.5 節的值一致）、目標測試四檔兩次（`363 passed`，0 skipped／xfailed／xpassed）、xfail／skip 標記掃描（0）、私有資料閘門（0），以及 10 項獨立突變（M1～M10，全部被抓到）。AC(1)～(12)、CL-WX-5、CL-WX-14 K-1～K-4、CL-WX-15 (1)、TI-66-1、TI-70-3 逐項判定符合；H-2、H-3、H-4 的最低核對通過。
- **R1-67-01**（Low，non-blocking）：`SegmentWeather.__post_init__`（`weather.py`）核對兩個抵達時間同為 `None` 或同為 SC-1 字串，但沒有再核對 `arrival_typ` ≤ `arrival_safe`（V-20 的一致性）。產品路徑的 `_rows` 已拒絕 `eta_safe < eta_typ`，輸出也經 `validate_weather_segments`（V-20），所以沒有產品行為或 H-4 的風險。**Disposition：accept-as-is**（Orchestrator 接受，事件 239）——本 Ticket 不修改程式，記為 TI-67-1。
- Reviewer 記為 NOT VERIFIED／NOT RUN 的項目：本次派工的 session binding（由派工者核對：事件 239 記錄 Executor `a7d06ca908fe3767b` 單一值）；完整 pytest（agy 中不執行；本 worklog 第 8.4、13.6 節的 `15582 passed`、`15725 passed` 是 Executor 的證據，派工者在 P8 之後另行執行）；真實資料與私有騎乘資料（第 14.4 節）。
- **最終受審 subject：實作 commit `4a70acd`（`planner/weather.py`、`planner/rule3_provider.py`、兩個測試檔）＋correction commit `ad040dc`（`planner/types.py` K-1、`planner/evaluate.py` K-2、`planner/rule3_provider.py` K-3、`tests/test_planner_rule3_provider.py` K-4）**，BASE `8242198`。R1 之後沒有 correction，subject 不變：`git diff --name-only ad040dc 3bfcc79 -- src/moto_copilot/planner/ tests/test_planner_weather.py tests/test_planner_rule3_provider.py` 是空的；之後的 commit 只有其他 work item 的檔與 `docs/governance/records/` 下的紀錄。

### 14.2 Q-67-1 與 concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| Q-67-1／C-1 | **由 DA 寫定為 CL-WX-14**：採 (A)——`Rule3Context` 加有預設值的 `eta_unknown_detail`，`evaluate._rule3` 傳入規則 1、2 已算出的同一個值；#67 的範圍擴大到 `types.py`、`evaluate.py` 各一處。以 targeted correction `ad040dc`（K-1～K-4）完成，R1 判定符合。ETA 未知時規則 3 是 UNKNOWN `R3_ETA_UNKNOWN`／`UPSTREAM_UNKNOWN`，文字與規則 1、2 逐字相同 | `derivation-spec-wx.md` CL-WX-14（commit `07b38e3`）；本 worklog 第 13 節；`issue-67-c1-r1.md` 第 3 節 |
| C-2 | **Within contract**（R1 判定）：`forecast_evidence` 必須恰等於 `make_forecast_evidence(snapshot, …)`，fail closed；WX-5 以它產生（TI-67-2） | `issue-67-c1-r1.md` 第 5 節 |
| C-3 | **Within contract**（R1 判定）：`area_evidence` 另核對 `version`（CL-WX-3）與 `coverage`（DD-WX-13） | 同上 |
| C-4 | **由 DA 確認為 CL-WX-15 (1)**：`{h}` 是資料集的時段長度（3、12），時刻 `YYYY-MM-DD HH:MM` 當地時間；R1 判定符合 | `derivation-spec-wx.md` CL-WX-15；`issue-67-c1-r1.md` 第 3 節 |
| C-5 | **Within contract**（R1 判定）：`segment_weather` 另核對 ETA 的 `route_id` 與時間的一致性（H-4） | `issue-67-c1-r1.md` 第 5 節 |
| C-6 | **由 DA 改判為 CL-WX-15 (2)**：H-2 適用於 WX-4；DD-WX-8 的既有測試即足夠，沒有修改；R1 依 H-2 的最低核對通過 | `derivation-spec-wx.md` CL-WX-15；本 worklog 第 13.7 節；`issue-67-c1-r1.md` 第 4 節 |
| C-7 | 資訊；已結：`git worktree prune` 只移除了目錄已不存在的 65 個 worktree 的管理資料；之後沒有再執行 | 本 worklog 第 10、13.8 節 |
| C-8 | 資訊；已結：Reviewer 以派工 pack 所附 Issue #67 內文的 SHA-256（`bfb90785…b123`）核對，與 SPEC-WX §6.0、§6.4 相符 | `issue-67-c1-r1.md` 第 5 節 |
| C-9 | **NOT VERIFIED**（R1 判定為誠實且正確）：真實資料的端到端行為，見第 14.4 節 | `issue-67-c1-r1.md` 第 5、7 節 |
| C-10 | **已核對**（R1）：subject 是 `4a70acd`＋`ad040dc`，BASE `8242198`；`types.py` 與 `evaluate.py` 的差異只限 K-1、K-2 | `issue-67-c1-r1.md` 第 2、5 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 14.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-67-1（R1-67-01） | `SegmentWeather.__post_init__` 可補上 `arrival_typ` ≤ `arrival_safe` 的核對（defense in depth；產品路徑已由 `_rows` 與 V-20 拒絕）。只在之後另有授權修改 `weather.py` 時順帶處理；本 Ticket 不修改 | Orchestrator；之後修改 `weather.py` 的 work item 的 Executor |
| TI-67-2（C-2、C-3） | **WX-5**：凍結資料檔的 `weather.forecast_evidence` 以 `make_forecast_evidence(snapshot, source_type=…, source=…)` 產生（真實預報 `snapshot`；模擬預報 `simulated` 與自己的出處文字），否則 `build_rule3_input` 會拒絕；`weather.area_evidence` 依 CL-WX-3 建立：`source_type` `snapshot`、`version` ＝ 鄉鎮快照的 SHA-256（＝`SegmentTowns.areas_version`）、`coverage` ＝ `TX_EV_AREA_COVERAGE`。`segment_weather` 要求 ETA 的 `route_id` 等於 `SegmentTowns` 的路線（C-5） | WX-5 的 Executor；W-E2-DATA 的 Executor |
| TI-67-3（R-S9） | 第二階段（W-E2-FREEZE，在 R-S7 的比較步驟中）照 R-S9 比較送給模型的全部內容；`ad040dc` 修改了 `planner/llm` 匯入閉包中的 `planner/types.py`，本 Ticket 已確認 3 個 system prompt 與 3 個 `*_OUTPUT_SCHEMA` 在 `8242198` 與 `ad040dc` 之間相同（第 13.5 節；R1 自行重現），第二階段以第一階段的 commit 與候選 commit 再比較一次；`planner/weather.py`、`planner/rule3_provider.py`、以及 `types.py`、`evaluate.py` 的差異在 R-S7 中對應到 #67 | W-E2-FREEZE 的 Executor；不同時 DA |

### 14.4 NOT VERIFIED／NOT RUN

- **真實資料（C-9）**：真實的鄉鎮快照、真實的氣象署鄉鎮預報與暮光終回應、真實路線的端到端行為都沒有執行；本 Ticket 的測試全部是合成資料。屬 W-E2-DATA、W-E2-WX、WX-5（真實快照與預報）與 W-APP-WX；**NOT VERIFIED**。
- **私有騎乘資料**（`data/`、GPX、保留行程）的端到端行為：**NOT VERIFIED**；屬 acceptor（RB-7）。
- R1 中的完整 pytest 與 `tests/test_app_*.py`：Reviewer 記 NOT RUN；證據是本 worklog 第 8.4 節（`4a70acd`：`15582 passed`）與第 13.6 節（`ad040dc`：`15725 passed`），派工者在 P8 之後另行執行完整套件。

### 14.5 Remaining work

- Executor 的工作已完成。本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；之後是 WX-5。Push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
