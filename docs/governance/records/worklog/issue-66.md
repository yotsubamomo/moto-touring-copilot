# Worklog — Issue #66（WX-3）：逐段天氣的 Schema 與評估的接收（`plan/`、`planner/types.py`、`planner/evaluate.py`、`planner/run.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | WX-3（GitHub Issue #66），SPEC-WX v1 的 Ticket（§6.3；W-CON-WX 的一部分），cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-wx.md` 第 3 節；OC-1 Run 7；第二階段的關鍵路徑） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 188 是本次派工；與 SRC-6（#63）並行，檔案不重疊。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（判定 3.4 第 1、3 項：規則 3 的結果與天氣的交叉核對；不一致時不輸出候選、缺值不補成 LOW）、**H-3**（判定 3.3 第 4 項：降雨機率提醒與官方警特報的用語；固定文字）；依 SPEC-WX §6.3 的標示。H-2 不涉及的依據見第 8.7 節。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `fe940a4` 完成，完整 pytest `15051 passed in 537.75s`：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2 交 DA）。Independent audit（R1）尚未進行 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `a9dadf6`；工作期間 SRC-6、W-SRC-PROBE-2 的 Executor、Reviewer 與 Orchestrator 在同一 checkout 加了 commit（至 `fc4d5d9`：`sources/stations.py`、`tests/test_sources_stations.py`（含 `2d0fead` 的 correction）、`experiments/cwa_probe/results/probe-20261128-3.json` 與 `docs/governance/records/` 下的紀錄，都不碰本 Ticket 的檔），實作 commit 的 parent 是 `fc4d5d9`。commit 時 `git status --short` 只有本 Ticket 的 14 個檔與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`fe940a4`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-WX v1 → Issue #66。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show a9dadf6:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（最後的變更 `8a06498`，加入 §15 CL-WX-6、CL-WX-7；`a9dadf6` 之後到實作 commit 沒有變更） | `f7e2cf3713a675ac9a7dcc5c968b1fdb621ea4f6bbb3e59fca0337504c125b74` |
| 欄位與表的來源 | `docs/spec/SPEC-001-plan-schema.md` 4.8（WeatherSegment）、5.2（TB-2 的順序）、5.3、6、7.13（`a9dadf6` 之後沒有變更） | `8de283b6fba6810e9bacd69953f4fd1e458f36d5dc294f4d825e5da11fc38f46` |
| 上游的介面 | SPEC-CON v1（`derivation-spec-con.md`：SC-3、V-1～V-16、TB-*） | `b84302fc09904f0e2dc58edb47a8c8a141dbbdba537c95a71d10d54514f4e85b` |
| 第一階段凍結 | `decision-20261128-spec-e2-phase-acceptance.md`（`7519dff`） | `92a07a0936c4c6cdecdcbc0e7ce6172821e06812cc4d35ae1e238e7621344083` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #66：SPEC-WX §6.0＋§6.3＋引用行 | **本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入；C-6），以 SPEC-WX §6.0、§6.3、§15 的原文工作 |

適用於 WX-3 的契約內容：§5 的 DD-WX-4（抵達時段＝ETA 列的 `eta_typ`／`eta_safe`）、DD-WX-5（分級、不補值）、DD-WX-6（時段欄位與 `evidence_id`）、DD-WX-8（WeatherSegment 沒有鄉鎮欄位）、DD-WX-12（`plan_schema_version` 維持 `"0.2"`）、DD-WX-13（固定文字）；§6.0 的共通規則；§6.3 的範圍 (1)～(7)、檔、AC(1)～(7)、H-4、H-3；§15 CL-WX-1～CL-WX-7（WX-3 直接用到的只有 CL-WX-6 (3) 的讀法：`planner/weather.py` 的禁止清單屬 WX-4，本 Ticket 沒有新增 `planner/weather.py`）。

**派工的追加限制**：只新增或修改 §6.3 列出的檔與三類既有測試（`weather` 只接受空清單、`R3_AREA_UNMAPPED` 不在表內、`EV-AREA` 不在清單內；逐一列出）；`validator/rule3.py` 不變、`validator` 不匯入 `planner`；兩個 `prompts.py`、設定檔與 FM-6 的 16 個檔不變（需要改動時停止並回報 BLOCKED）；只用合成資料，不連網、不讀 `.env`；突變的證據只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過；私有資料閘門只用 `git ls-files` 的計數；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰 SRC-6 與 WX-2 的檔。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a1d05665eb199acac`（`agent-a1d05665eb199acac.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: WX-3 (#66)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 316 則}，只有一個元素，等於事件 188 的 mapping（`claude-opus-5-5`／`high`）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（§6.3 列出的產品檔）：

- `src/moto_copilot/plan/schema.py`：`WEATHER_SEGMENT`（SPEC-001 4.8 的十個欄位，封閉、全部 `required`；可為空的依原表 `anyOf [..., null]`；`pop_pct` 是 0～100 的整數，`pop_class` 是 `LOW`／`MEDIUM`／`HIGH_ALERT`，`seg_index` 是 ≥0 的整數，`in_rule3_range` 是 bool）；`CANDIDATE.weather` 由 SC-3 的 `{"type": "array", "maxItems": 0}` 改為 `WeatherSegment` 的陣列。說明文字隨之更新。
- `src/moto_copilot/plan/validate.py`：V-17～V-20（第 6 節）；V-5 另追蹤每個 WeatherSegment 不是 `null` 的 `evidence_id`（D-66-3）；公開函式 `validate_weather_segments(weather, n_segments)`（V-1、含段數的 V-17、V-18～V-20、V-9；不拋例外）。
- `src/moto_copilot/plan/tables.py`：TB-2 在 `R3_FORECAST_UNAVAILABLE` 之後加 `R3_AREA_UNMAPPED`（UNKNOWN、`NO_SOURCE`；SPEC-001 5.2 的位置）；TB-5 在 `EV-FORECAST` 之後加 `EV-AREA`（SPEC-001 6 的位置）；SPEC-001 4.8 的分級 `POP_CLASS_BANDS`、`POP_CLASSES` 與 `pop_class_of(pop_pct)`（只接受 0～100 的 int，`None` 沒有分級）；`reason_code_entry` 的說明去掉「（including `R3_AREA_UNMAPPED`）」。
- `src/moto_copilot/plan/texts.py`：`TX_REASON` 加規則 3 的六個模板（DD-WX-13 的五句逐字；`R3_ETA_UNKNOWN` 與 `R1_ETA_UNKNOWN` 同一模板）；`TX_EV_AREA_COVERAGE`、`TX_EV_FORECAST_COVERAGE`、`TX_EV_FORECAST_HOURS_SEPARATOR`（DD-WX-13 的 `coverage`）；`TX_FORECAST_PERIOD_NOTE` 的說明改為「天氣表有降雨機率時使用」（值不變）。
- `src/moto_copilot/planner/types.py`：`Rule3Input` 加 `weather: Callable[[Rule3Context], list[dict]] | None = None` 與 `area_evidence: dict | None = None`（`EV-AREA`，TL-5 的 `_evidence` 核對：通過 `plan.validate_evidence`、代號是 `EV-AREA`、深拷貝）；`weather` 不是 `None` 時必須可呼叫；`repr` 只多兩個旗標。既有的建構方式不變（兩個位置參數；`evaluate`、`evidence` 仍沒有預設值）。`check_tool_evidence` 在 Snapshot Mode 也拒絕 `live_api` 的 `area_evidence`（TL-5、S8）。
- `src/moto_copilot/planner/evaluate.py`：`_rule3` 在 `rule3.weather` 不是 `None` 時，以**同一個** `Rule3Context` 取得逐段天氣，經 `_checked_weather` 交叉核對後填入候選的 `weather`；`None` 時維持空清單（第 6 節、D-66-4）。匯入只多 `validator.judge_rule3` 與 `plan.validate.validate_weather_segments`。
- `src/moto_copilot/planner/run.py`：`area_evidence` 不是 `None` 時接在 `EV-FORECAST` 之後加入 PlanResult 的 Evidence（`assemble.evidence` 的 `injected`）；Snapshot Mode 的檢查經 `check_tool_evidence`（上一項）。說明的一句更新。
- `src/moto_copilot/validator/results.py`：只改 `make_rule_result` 說明中的那一句（去掉「（including `R3_AREA_UNMAPPED`）」）。

**新增**（§6.3 列出的測試）：

- `tests/test_plan_wx.py`：35 個測試函式，collect 為 **95 個測試**。
- `tests/test_planner_wx.py`：30 個測試函式，collect 為 **63 個測試**。

**既有測試的改動**（§6.3 允許的三類；逐一列在第 8.1 節）：`tests/test_plan_con1.py`、`tests/test_plan_con2.py`、`tests/test_planner_pln2.py`、`tests/test_validator_val1.py`。

**沒有修改**：`src/moto_copilot/plan/__init__.py`（不在 §6.3 的檔中：新名稱以 `moto_copilot.plan.validate`、`moto_copilot.plan.tables` 匯入）、`plan/display.py`；`validator/rule3.py` 與 `validator/` 的其他檔（`results.py` 那一句除外）；`planner/assemble.py`、`replan.py` 與其他 `planner/` 的檔；兩個 `prompts.py`（`src/moto_copilot/planner/llm/prompts.py`、`experiments/e2/prompts.py`）、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`、`experiments/freeze/`、`experiments/e2/freeze/`、分析計畫；FM-6 的 16 個檔；`src/moto_copilot/contracts/`；`app/`（`render_weather` 不變）；SRC-6 的檔（`sources/stations.py`、`tests/test_sources_stations.py`、`worklog/issue-63.md`）；WX-2 的檔；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**（§6.3、§6.4～§6.5）：逐段天氣的計算與規則 3 的產品提供者（WX-4：`planner/weather.py`、`planner/rule3_provider.py`）、`EV-FORECAST` 的組成（WX-4 範圍 (3)；本 Ticket 只提供 DD-WX-13 的文字）、E2 的接線（WX-5）、產品介面的天氣顯示（W-APP-WX）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的第 2.5、2.6、3.4～3.6、7 節；治理本文 §3.7；`decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節；SPEC-WX 全文（第 1～15 節）；SPEC-001 2、4.5～4.8、5.1～5.3、6、7.13；`derivation-spec-con.md` 4.6、4.7（SC-*、V-*）與 `derivation-spec-src.md` 的 CL-SRC-13、CL-SRC-20（既有斷言的延伸原則，作為參考）；worklog `issue-64.md`、`issue-69.md`（格式）；run record 事件 185～189；原始碼（唯讀）：`plan/` 全部、`planner/types.py`、`evaluate.py`、`run.py`、`assemble.py`（`evidence`）、`planner/llm/prompts.py`（`REASON_CODES` 的用法）、`planner/llm/steps.py`（`_INPUT` 的用途）、`validator/rule3.py`、`results.py`、`__init__.py`、`app/mtc_app/results.py`（`render_weather`）；既有測試 `test_plan_con1.py`、`test_plan_con2.py`、`test_planner_pln2.py`、`test_planner_pln3.py`、`test_integration_pln.py`、`test_validator_val1.py` 的相關部分。
2. 改產品檔之前，以 scratchpad 的腳本（`…/scratchpad/wx3/prompt_hashes.py`，`python -I`）記錄兩個 `prompts.py` 組成的系統提示與 Schema 的雜湊（第 8.3 節）。
3. 修改 §6.3 的八個產品檔（第 3 節），之後執行受影響的既有測試：`23 failed, 1532 passed`，全部是第 8.1 節的盤點型斷言；依 §6.3 的允許更新它們，`1555 passed`。
4. 撰寫兩個新測試檔（第 5 節）；第一輪突變（第 8.2 節）54 項中 52 項被抓到，補強兩處測試之後全部被抓到；之後加一項（H4-42），以最後的位元重跑 55 項全部被抓到。
5. Self-verification（第 8 節）：`tmp_path` 的位置、FM-6、兩個 `prompts.py`、私有資料閘門、範圍、主 checkout 的完整 pytest。
6. 本機 commit（實作與測試）`fe940a4`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。`plan_wx` ＝ `tests/test_plan_wx.py`，`planner_wx` ＝ `tests/test_planner_wx.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 範圍 (1) 的 Schema：十個欄位、封閉；`Candidate.weather` 是 WeatherSegment 的陣列 | plan_wx `test_ac1_weather_segment_has_the_ten_fields_of_spec_001_4_8_closed`（由 SPEC-001 4.8 的表解析欄位名稱、順序與可否為空）；`test_ac1_a_result_with_weather_passes`；`test_ac1_schema_values_are_v1[19]`（`pop_pct` 101、−1、50.0、bool、字串；`pop_class` 大小寫；`seg_index` −1、0.0、null；`in_rule3_range` null、0；長度 3.0、字串；沒有時區或 +09:00 的時間；不存在的日期；`evidence_id` 的樣式與空字串——每一項都在該欄位自己的路徑上是 V-1）；`test_ac1_schema_extra_and_missing_fields_are_v1`（多出 `town_code`、缺欄位、不是陣列）；`test_dd_wx_12_the_schema_version_stays_0_2` | PASS |
| (1) | V-17：空清單，或 `seg_index` 依序 0～n−1；恰有路線的路段數筆 | `test_ac1_v17_seg_index_in_order_from_0`（三種錯位、由 1 起）；`test_ac1_v17_empty_weather_passes_and_lengths_must_agree_within_one_result`；`test_ac1_v17_validate_weather_segments_checks_the_route_segment_count`（少一筆、多一筆、段數 1、交換）；`test_validate_weather_segments_never_raises[9]` | PASS |
| (1) | V-18：`pop_pct` 與 `pop_class` 同為 `null` 或符合分級 | `test_ac1_v18_the_class_bands_of_spec_001_4_8[6]`（0、39、40、69、70、100 各自的分級通過，其他兩個分級是 V-18）；`test_ac1_v18_the_bands_are_the_spec_text`（與 SPEC-001 4.8 的原文比對）；`test_ac1_v18_pop_pct_and_pop_class_are_null_together`（`null` 的機率配 `LOW` 是 V-18：不補成 LOW）；`test_pop_class_of_refuses_anything_but_an_int_0_to_100[7]` | PASS |
| (1) | V-19：`pop_pct` 為 `null` 時三個時段欄位與 `evidence_id` 為 `null`；否則都有值、起點早於終點、長度是正整數、`evidence_id` 是 `EV-FORECAST` | `test_ac1_v19_with_pop_pct_null_the_period_fields_are_null[4]`；`test_ac1_v19_with_pop_pct_the_period_fields_have_a_value[4]`；`test_ac1_v19_the_start_is_earlier_than_the_end[6]`（相等、顛倒、小數秒的精確比較）；`test_ac1_v19_the_length_is_a_positive_int[5]`；`test_ac1_v19_the_evidence_is_ev_forecast[3]` | PASS |
| (1) | V-20：`arrival_typ` 不晚於 `arrival_safe`，兩者同為 `null` 或同有值 | `test_ac1_v20_arrival_times`（相等通過；晚 1 µs、晚一小時是 V-20；只有一邊是 `null` 是 V-20）；`test_ac1_v20_both_null_is_the_unknown_eta` | PASS |
| (1) 補充 | V-5 追蹤天氣的 `evidence_id`；四個檢查同時出現 | `test_ac1_v5_the_weather_evidence_must_be_in_the_result`；`test_every_check_of_the_weather_together`；planner_wx `test_scope7_v5_a_weather_that_points_to_a_missing_forecast_evidence_is_not_a_plan`（經 `start_plan`：`PlanResultInvalid`，只有 V-5） | PASS |
| (2) | 既有的合成 PlanResult（`weather = []`）全部仍然通過 | plan_wx `test_ac2_the_existing_synthetic_results_with_empty_weather_still_pass[5]`、`test_ac2_the_other_synthetic_results_still_pass[3]`（`test_plan_con2.py` 的全部建構函式）；既有的 `test_plan_con2.py`、`test_integration_pln.py`、`test_app_*.py` 等在完整 pytest 中通過（第 8.4 節） | PASS |
| (3) | 合成的 `Rule3Input`（有 `weather`）使候選帶有逐段天氣 | planner_wx `test_ac3_a_rule3_input_with_weather_gives_every_candidate_its_weather[2]`（來回、單向：每個候選 n 筆、依序、通過 `validate_weather_segments`、範圍與結果等於 `judge_rule3` 重算）；`test_ac3_both_calls_get_the_very_same_rule3_context`（`is` 相同）；`test_ac3_arrival_times_are_the_eta_rows`；`test_ac3_dd_wx_5_fail_first_and_unknown_from_the_weather`（範圍內 `HIGH_ALERT` 與 `null` → FAIL；只有 `null` → UNKNOWN；去程 `HIGH_ALERT` → PASS）；`test_ac3_an_unknown_eta_gives_null_arrivals_and_null_rain`；`test_ac3_the_weather_list_is_a_copy`；`test_ac3_without_weather_the_candidates_keep_an_empty_list`；`test_scope7_run_adds_ev_area_and_the_result_passes_with_weather`（經 `start_plan` 的完整流程：PlanResult 通過 `validate_plan_response`、沒有座標） | PASS |
| (3) | 交叉核對的每一種不一致各有拒絕的案例：**範圍** | `test_ac3_a_wrong_in_rule3_range_is_refused[3]`（第一段、最後一段、折返點的那一段）；`test_ac3_a_range_from_another_outbound_count_is_refused[2]`（k ± 1）；`test_ac3_a_one_way_range_that_is_not_the_last_20_percent_is_refused` | PASS |
| (3) | **狀態** | `test_ac3_a_rule3_status_that_the_weather_does_not_give_is_refused[5]`（PASS↔FAIL、UNKNOWN↔PASS、`R3_AREA_UNMAPPED` 對 FAIL；同一天氣配上相符的狀態則通過） | PASS |
| (3) | **抵達時間** | `test_ac3_arrival_times_that_are_not_the_etas_are_refused[6]`（`arrival_typ` 早 1 分、`arrival_safe` 晚 1 分、兩者平移、兩者 `null`、同一時刻的另一種寫法、別段的時間）；`test_ac3_changing_the_context_does_not_change_what_the_weather_is_checked_against`（提供者改動 context 的 ETA 列：仍以評估自己的 ETA 核對；改動 context 的 `cum_length_m` 不影響核對） | PASS |
| (3) 補充 | 不通過 V-1、V-17～V-20 的天氣、例外；EV-8 的處理 | `test_ac3_weather_that_does_not_pass_the_checks_is_refused[18]`（少一筆、多一筆、空、`seg_index` 交換、不是清單、tuple、項目不是 dict、list 與 dict 的子類別、分級錯、有分級沒有機率、多出欄位、時段顛倒、長度 0、`evidence_id` 不是 `EV-FORECAST`、NaN、抵達時間顛倒、像座標的字串）；`test_ac3_an_exception_of_the_provider_keeps_nothing[2]`（`SECRET` 不在失敗文字與 `repr`）；`test_ac3_the_cross_check_is_ev8_at_the_candidate_that_disagrees`（之前兩個完整的候選保留，失敗文字是 06:30 的 TX-STEP-RULES） | PASS |
| (4) | `R3_AREA_UNMAPPED` 的 RuleResult 通過 Schema，指引是 (3, `NO_SOURCE`) 的既有文字 | plan_wx `test_ac4_r3_area_unmapped_is_in_tb2_at_its_spec_001_5_2_position`；`test_ac4_an_r3_area_unmapped_rule_result_passes_with_the_no_source_guidance`（`make_rule_result` → `validate_rule_result` 是 `[]`；指引等於 SPEC-001 5.3 的原文；其他分類與其他規則被拒絕）；`test_ac4_an_r3_area_unmapped_candidate_passes_the_schema`；planner_wx `test_ac3_r3_area_unmapped_with_the_weather_that_gives_unknown_is_accepted`（經 `evaluate_round`） | PASS |
| (5) | `app/` 的測試全部通過；`render_weather` 不變 | `app/` 沒有任何改動（`git diff --name-only` 不含 `app/`）；`tests/test_app_*.py` 在完整 pytest 中通過（第 8.4 節）；`app` 不提供 `weather`（`app/mtc_demo/fixtures.py` 以兩個位置參數建 `Rule3Input`，`weather` 是預設的 `None`） | PASS |
| (6) | `validator/rule3.py` 不變；`validator` 不匯入 `planner` | planner_wx `test_ac6_validator_rule3_is_unchanged`（規則 T 的 SHA-256 等於 `a9dadf6` 的 `cb1b3482…bc9`）；`test_ac6_the_validator_does_not_import_the_planner`（AST：`validator/*.py` 沒有 `planner` 的匯入；`python -I` 載入 `validator` 的每一個公開名稱之後 `sys.modules` 沒有 `moto_copilot.planner*`）；`git diff --quiet HEAD -- src/moto_copilot/validator/rule3.py` 成立 | PASS |
| (7) | 用語：沒有文字把高降雨機率提醒寫成官方警特報；`R3_ALERT_IN_RANGE` 明示它不是 | plan_wx `test_ac7_the_high_rain_reminder_is_never_called_an_official_warning`（「本專題自訂的分類」「不是氣象署的警特報」；`plan` 的每一個文字常數中出現「警特報」的句子都是否定句；`texts.py`、`tables.py`、`schema.py`、`validate.py` 以 E-7 的掃描器檢查）；`test_ac7_rule3_texts_have_no_forbidden_word_other_than_the_negated_warning`；planner_wx `test_ac7_wording_of_the_planner_modules[3]`；既有的 `test_plan_wording_follows_e7[4]`（允許的句子加上 DD-WX-13；第 8.1 節） | PASS |
| H-3 | DD-WX-13 的固定文字逐字相同 | plan_wx `test_h3_rule3_reason_templates_are_dd_wx_13_word_for_word`（由 `derivation-spec-wx.md` 的 DD-WX-13 列解析五句與「共用模板」）；`test_h3_the_evidence_coverage_texts_are_dd_wx_13_word_for_word`（`EV-AREA`、`EV-FORECAST` 的 `coverage` 與「、」）；`test_h3_the_forecast_period_note_is_now_used_with_the_weather_table`；`test_ev_area_is_in_tb5_after_ev_forecast_and_a_snapshot_row_passes` | PASS |
| 範圍 (5) | `Rule3Input` 的兩個欄位；既有的建構方式不變 | planner_wx `test_rule3_input_keeps_its_two_argument_form_and_the_new_fields_default_to_none`；`test_rule3_input_checks_weather_and_area_evidence`（不可呼叫、別的代號、不通過 `validate_evidence`、不是 dict、深拷貝、frozen、`repr`）；既有的 `test_tl4_rule3_input_has_no_default_and_the_context_is_a_copy` 不變並通過 | PASS |
| 範圍 (7) | `area_evidence` 加入 Evidence；Snapshot Mode 的檢查 | planner_wx `test_scope7_run_adds_ev_area_and_the_result_passes_with_weather`（`EV-FORECAST` 之後是 `EV-AREA`）；`test_scope7_without_area_evidence_there_is_no_ev_area`；`test_scope7_without_weather_the_result_is_as_before`；`test_tl5_snapshot_mode_refuses_a_live_api_area_evidence`；`test_scope7_snapshot_mode_with_a_live_api_area_evidence_raises_before_understand`（Planner 與提供者都沒有被呼叫；`live` 模式接受） | PASS |
| 邊界 | `plan` 不匯入 `planner`／`validator`／client；新名稱的位置 | plan_wx `test_the_plan_package_still_imports_no_planner_validator_or_client`（`python -I`）；`test_new_public_names_are_where_the_callers_import_them` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `plan.schema.WEATHER_SEGMENT` | SPEC-001 4.8 的十個欄位（封閉）；`CANDIDATE.weather` ＝ `{"type": "array", "items": WEATHER_SEGMENT}` |
| V-17（`validate_plan_response`） | 每個候選的 `weather`：空，或 `seg_index` 依序 0～n−1（訊息「seg_index must be 0 to n - 1 in order」，路徑到該段的 `seg_index`）；同一份結果中不是空的 `weather` 筆數都相同（路徑 `candidates`；同一條路線） |
| V-17（`validate_weather_segments(weather, n_segments)`） | 另核對不是空的清單恰為 `n_segments` 筆（路徑 `(root)`）；`n_segments` 不是 ≥1 的 int 是一則固定的 V-17 |
| V-18 | `pop_pct` 與 `pop_class` 同為 `null`，或 `pop_class ＝ pop_class_of(pop_pct)` |
| V-19 | `pop_pct` 為 `null` ⇒ 三個時段欄位與 `evidence_id` 都是 `null`；否則四者都有值、`forecast_period_start` 早於 `forecast_period_end`（精確比較，含小數秒）、`forecast_resolution_h ≥ 1`、`evidence_id ＝ "EV-FORECAST"` |
| V-20 | `arrival_typ` 與 `arrival_safe` 同為 `null` 或同有值；`arrival_typ ≤ arrival_safe` |
| V-5 的擴充 | 每個 WeatherSegment 不是 `null` 的 `evidence_id` 必須指向結果中的 Evidence |
| `plan.tables.POP_CLASS_BANDS`、`POP_CLASSES`、`pop_class_of(pop_pct)` | SPEC-001 4.8 的分級；`pop_class_of` 只接受 0～100 的 int，其他（含 `None`）是 TypeError／ValueError |
| `plan.texts.TX_REASON["R3_*"]` | DD-WX-13 |
| `plan.texts.TX_EV_AREA_COVERAGE`、`TX_EV_FORECAST_COVERAGE`（`{start}`、`{end}`、`{h}`）、`TX_EV_FORECAST_HOURS_SEPARATOR`（「、」） | DD-WX-13 的 `coverage`；WX-4 組成 `EV-FORECAST` 時使用 |
| `planner.types.Rule3Input(evaluate, evidence, weather=None, area_evidence=None)` | 範圍 (5) |
| `planner.types.check_tool_evidence` | Snapshot Mode 也拒絕 `live_api` 的 `area_evidence` |
| `planner.evaluate`（`_rule3`、`_checked_weather`） | 範圍 (6)；介面（`evaluate_round` 的參數與 `__all__`）不變 |
| `planner.run` | 範圍 (7)；介面不變 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-66-1 | **V-ID**：範圍 (2) 的四條檢查依序是 V-17（筆數與 `seg_index`）、V-18（分級）、V-19（時段欄位與 `evidence_id`）、V-20（抵達時間）；訊息的形式與既有的 V-1～V-16 相同（「V-ID: 路徑: 固定的規則」，不含值） | §6.3 範圍 (2)「各有 V-ID」；SPEC-CON 4.7 的訊息規則（DD-CON-2） |
| D-66-2 | **「恰有路線的路段數筆」放在兩處**：PlanResult 中沒有路線的段數，所以 `validate_plan_response` 核對 `seg_index` 依序 0～n−1，以及同一份結果中不是空的 `weather` 筆數都相同（所有候選屬於同一條路線，V-16）；`validate_weather_segments(weather, n_segments)` 以呼叫者給的段數核對筆數，評估以它核對（`prepared.n_segments`）。兩者都在 `plan/validate.py`、都是 V-17（C-7） | §6.3 範圍 (2)；PlanResult 的欄位（SPEC-001 4.3、4.12 沒有段數）；`validate.py` 原本的 `validate_rule_result`、`validate_evidence` 是同類的公開函式 |
| D-66-3 | **V-5 另追蹤 WeatherSegment 的 `evidence_id`**：不是 `null` 時必須指向結果中的 Evidence。SPEC-CON 的 V-5 列舉的參照欄位寫於 `weather` 只能是空清單的時候；SPEC-001 S6 的原則是每個證據參照都指向存在的 Evidence。結果：提供者給了 `EV-FORECAST` 而 `Rule3Input.evidence` 是 `None` 時，結果不通過（`PlanResultInvalid`，AS-7），不會成為計畫（C-3） | SPEC-001 S6；DD-WX-6（`evidence_id = "EV-FORECAST"`）；H-3（來源可追溯） |
| D-66-4 | **交叉核對**（`_checked_weather`）：(a) `rule3.evaluate` 先執行並照舊通過 `validate_rule_result`，之後以**同一個** `Rule3Context` 物件呼叫 `rule3.weather`；(b) 回傳值必須恰為 `list`、每一項恰為 `dict`（子類別也拒絕：使呼叫者物件的程式不在深拷貝與核對中執行），之後深拷貝；(c) `validate_weather_segments(weather, prepared.n_segments)` 必須是空清單；(d) 以**新取得的** `prepared.records()` 的 `cum_length_m`（不是提供者看過、可能改動過的 context）、`prepared.trip_type` 與（來回）折返檢查點的 `after_seg_count` 呼叫 `validator.judge_rule3`，每段的 `in_rule3_range` 與 RuleResult 的 `result` 都必須相同；(e) 每段的 `arrival_typ`／`arrival_safe` 必須與評估自己的 ETA 列（`_eta` 的回傳值，`Rule3Context` 中的是深拷貝）的 `eta_typ`／`eta_safe` **字串相等**。任何不符是固定訊息的 `ValueError`，在 `_candidate` 中成為 EV-8 的評估失敗：該候選不輸出、之前完整評估的候選保留、失敗文字是 TX-STEP-RULES（與 PLN-3 對不合格 RuleResult 的處理相同）。`weather` 是 `None` 時不呼叫、維持空清單 | §6.3 範圍 (6)；SPEC-WX WX-4 範圍 (2)（k 的取法）；DD-WX-4；H-4（不一致時不輸出）；DD-PLN-5（不保留例外） |
| D-66-5 | **分級放在 `plan/tables.py`**：`POP_CLASS_BANDS`（tuple，不是新的 `FixedTable`，使既有的「公開 mapping 都是 FixedTable」盤點不變）與 `pop_class_of`。`plan` 不得匯入 `validator`（DD-CON-1），所以不使用 `validator.rule3.POP_CLASSES`；兩邊的值相同（`LOW`、`MEDIUM`、`HIGH_ALERT`） | SPEC-001 4.8；DD-CON-1 |
| D-66-6 | **Schema 與 V-ID 的分工**：`pop_pct` 在 Schema 是 0～100 的整數（SPEC-001 2：`_pct` 是 0–100）；`forecast_resolution_h` 在 Schema 只是整數，「正整數」由 V-19 檢查（使該條有自己的 V-ID）；`evidence_id` 在 Schema 是 `EV-…` 的樣式，「是 `EV-FORECAST`」由 V-19 檢查 | §6.3 範圍 (1)、(2) |
| D-66-7 | **`area_evidence` 只做 TL-5 的核對**（`validate_evidence`、代號 `EV-AREA`、深拷貝），以及 Snapshot Mode 不得是 `live_api`。SPEC-001 6 寫 `EV-AREA` 的型別是 `snapshot`、7.13 第 7 項寫「不標成 API」；本 Ticket 沒有把型別限定為 `snapshot`（§6.3 沒有寫；`EV-FORECAST` 等既有的注入 Evidence 也沒有型別的限定）（C-4） | §6.3 範圍 (5)、(7)；TL-5 |
| D-66-8 | **Snapshot Mode 的檢查放在 `check_tool_evidence`**（`planner/types.py`，§6.3 列出的檔）：`run.py` 在 UNDERSTAND 之前就呼叫它（RN-2），所以 `live_api` 的 `area_evidence` 在 Planner 被呼叫之前就以既有的固定訊息拋出；V-7 在結果組成時也會再擋一次 | §6.3 範圍 (7)；RN-2；S8 |
| D-66-9 | **`EV-AREA` 在 Evidence 中的位置**：接在 `EV-FORECAST` 之後（`assemble.evidence` 的 `injected` 依序加入；TB-5 的順序也是 `EV-FORECAST`、`EV-AREA`）。`assemble.py` 不在 §6.3 的檔中，所以只改 `run.py` 傳入的 tuple | §6.3 範圍 (7)；SPEC-001 6 |
| D-66-10 | **固定文字的名稱與位置**：規則 3 的模板加入既有的 `TX_REASON`（DD-WX-13 寫「`TX_REASON`，SPEC-VAL 4.3 的形式」），依 TB-2 的順序放在規則 2 之後；`EV-AREA`、`EV-FORECAST` 的 `coverage` 是三個新常數（`TX_EV_AREA_COVERAGE`、`TX_EV_FORECAST_COVERAGE` 與多種長度時的連接字「、」）。`TX_FORECAST_PERIOD_NOTE` 的值不變，說明改為「天氣表有降雨機率時使用」 | DD-WX-13；§6.3 範圍 (4) |
| D-66-11 | **既有測試的改動**（第 8.1 節）：三類之外，有四處是同一件事的盤點型斷言——`TX_REASON` 沒有規則 3、公開文字常數的清單、E-7 的允許句子只有 SPEC-001 5.5、`test_validator_val1.py` 的指引副本與代碼數。範圍 (3)、(4) 本身要求它們改變，所以依 CL-SRC-13 的原則延伸（原有項目全部保留、只加本 Ticket 範圍內的新項目、仍是精確斷言）；新的項目都另以來源原文比對（DD-WX-13、SPEC-001 5.3）（C-1） | §6.3 的檔欄；`derivation-spec-src.md` CL-SRC-13、CL-SRC-20（SPEC-SRC 的 clarification，作為同一 DA 的先例參考，不是 SPEC-WX 的條文） |
| D-66-12 | **`planner/llm/prompts.py` 的位元不變**，但它在匯入時以 `list(REASON_CODES)` 組成 `_RULE_CODE` 的 enum，所以 `REPLAN_INPUT_SCHEMA`、`EXPLAIN_INPUT_SCHEMA` 的值多了 `R3_AREA_UNMAPPED`。這兩個 Schema 只在 `planner/llm/steps.py` 的 `_outgoing_text` 核對要送出的內容，不送給語言模型；三個系統提示與三個輸出 Schema 的雜湊不變（第 8.3 節）。沒有這個值時，含 `R3_AREA_UNMAPPED` 的 REPLAN／EXPLAIN 輸入會不通過而不送出（`privacy_block`）（C-2） | 第一階段凍結（R-S1：檔不得修改）；`steps.py` 第 101～113、204～214 行 |
| D-66-13 | **測試的合成資料**：路線、配速表、加油站與腳本式 Planner 沿用 `test_planner_pln3.py`、`test_integration_pln.py` 的合成物件（0°N、0°E 附近的公式座標）；天氣提供者是測試內的替身（`WeatherWorld`），以給定的函式編造每段的降雨機率，並從它收到的 `Rule3Context` 填入欄位——它不是 WX-4 的產品提供者，沒有讀取任何預報或界線檔 | §6.0；派工的合成資料限制 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 既有測試與新測試

- 改八個產品檔之後、改測試之前：`tests/test_plan_con1.py`、`test_plan_con2.py`、`test_planner_pln2.py`、`test_planner_pln3.py`、`test_validator_val1.py` 是 **`23 failed, 1532 passed`**；23 個全部是下表的斷言。
- **既有測試的改動，逐一**（`git diff -U0` 中被刪除或改寫的既有行全部列出；行號是改前的）：

| 檔 | 位置 | 改動 | 類別 |
| --- | --- | --- | --- |
| `test_plan_con1.py` | 36、95 之後**各加行**（沒有刪除） | `SPEC_WX` 路徑與 `WX_DD_13`（DD-WX-13 那一列的原文） | 新來源（供下列兩處） |
| 同 | 197～207（`test_tb2_is_spec_5_2_without_r3_area_unmapped`） | 名稱改為 `…_with_r3_area_unmapped`；期望由「SPEC-001 5.2 去掉 `R3_AREA_UNMAPPED` 的 21 列」改為「22 列全部」，並斷言該列是 (3, UNKNOWN, {NO_SOURCE})；仍是 `actual == expected` | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 207（`test_looking_up_a_code_outside_tb2_is_an_error` 的參數） | `"R3_AREA_UNMAPPED"` → `"R3_UNMAPPED"`（仍不是 TB-2 的代號；其他 5 個參數不變） | 同上 |
| 同 | 439～442（`test_tx_reason_templates_equal_spec_val_4_3`） | 與 SPEC-VAL 4.3 的比較改為只比規則 1、2、4、5（仍是 `==`，`REASON_FIELDS` 不變）；「規則 3 沒有模板」改為「`TX_REASON` 的鍵恰為 TB-2 的鍵」；規則 3 的模板另在 `test_plan_wx.py` 與 DD-WX-13 逐字比對 | 盤點型（C-1） |
| 同 | 522 之後**加 2 行** | `TEXT_CONSTANT_NAMES` 加 `TX_EV_AREA_COVERAGE`、`TX_EV_FORECAST_COVERAGE`、`TX_EV_FORECAST_HOURS_SEPARATOR`（仍是 `public == TEXT_CONSTANT_NAMES`；三者在 `test_plan_wx.py` 與 DD-WX-13 逐字比對） | 盤點型（C-1） |
| 同 | 547～553（`test_tb5_evidence_ids_equal_spec_6_without_ev_area`） | 名稱改為 `…_with_ev_area`；期望由「SPEC-001 6 去掉 `EV-AREA`」改為「8 個全部、同一順序」；樣式的檢查清單去掉重複的 `"EV-AREA"`（它已在 `EVIDENCE_IDS` 中） | `EV-AREA` 不在清單內 |
| 同 | 698（`test_error_messages_do_not_echo_the_value` 的一個案例） | `reason_code_entry("R3_AREA_UNMAPPED")` 的「錯誤訊息不帶出代號」改用 `"R3_AREA_NOT_A_CODE"`（同樣的片段 `AREA` 仍被檢查） | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 999 之後**加 4 行**、1003（`test_plan_wording_follows_e7`） | `WORDING_ALLOWED = SPEC_5_5 + DD-WX-13 那一列`；掃描器不變（禁用詞只能出現在允許的來源中逐字存在、而且是否定的句子） | E-7 的允許來源（C-1） |
| `test_plan_con2.py` | 549（`SC_VALUE_CASES`） | `"R3_AREA_UNMAPPED"`（不在 enum 而是 V-1）→ `"R3_UNMAPPED"` | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 627～633（`test_sc3_weather_with_any_item_is_rejected`） | 期望由「`breaks maxItems 0`」改為「`candidates/1/weather/0` 的 V-1」（6 個參數不變；仍全部被拒絕） | `weather` 只接受空清單 |
| 同 | 638（`test_sc3_weather_is_an_empty_list`） | `{"type": "array", "maxItems": 0}` → `{"type": "array", "items": S.WEATHER_SEGMENT}`（其他斷言不變） | 同上 |
| 同 | 795（`test_enumerations_come_from_the_tables`） | `not in` → `in` | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 821～832（`test_changing_the_public_schema_dicts_does_not_change_validation`） | 改動的對象由 `weather` 的 `maxItems` 改為 `WEATHER_SEGMENT` 的 `required` 與 `additionalProperties`（同一個 H-4 意圖：改公開的 dict 不使驗證放寬；之後還原並斷言） | `weather` 只接受空清單 |
| 同 | 1226 之後**加 2 行**、1227（`test_validate_rule_result`） | `R3_AREA_UNMAPPED` 的 RuleResult 由「V-1」改為通過；另以 `"R3_UNMAPPED"` 保留「不在 enum 是 V-1」的原斷言 | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 1857（`test_r_29_3_tx_guard_file_follows_e7_and_the_other_texts_are_unchanged`） | `con1.SPEC_5_5` → `con1.WORDING_ALLOWED` | E-7 的允許來源（C-1） |
| `test_planner_pln2.py` | 1348（`test_pd_io_replan_and_explain_shapes`） | `T.RuleCode(4, "R3_AREA_UNMAPPED")` 被拒絕 → `T.RuleCode(4, "R3_UNMAPPED")` | `R3_AREA_UNMAPPED` 不在表內 |
| `test_validator_val1.py` | 361 之後**加 1 行** | `GUIDE` 加 `(3, "NO_SOURCE")`：SPEC-001 5.3 規則 3 那一列的原文（與 `(3, "OUT_OF_COVERAGE")`、`(3, "SOURCE_ERROR")` 相同） | 盤點型（C-1） |
| 同 | 382～383（`test_the_table_has_21_codes`） | 名稱改為 `…_22_codes`；23 組（代碼, 分類）、22 個代碼 | `R3_AREA_UNMAPPED` 不在表內 |
| 同 | 400、404（`test_a_code_not_in_tb2_is_an_error`） | 參數與條件中的 `"R3_AREA_UNMAPPED"` → `"R3_UNMAPPED"` | 同上 |

  沒有刪除任何既有測試、沒有新增 skip／xfail；`test_planner_pln3.py`、`test_integration_pln.py`、`test_app_results.py`（`weather = [{"seg_index": 0}]` 仍 fail closed）等沒有改。
- 新測試：`tests/test_plan_wx.py` **`95 passed`**、`tests/test_planner_wx.py` **`63 passed`**（合計 158）。
- 自己的檢查中發現並修正（都在測試本身）：(1) `test_ac4_an_r3_area_unmapped_candidate_passes_the_schema` 的第一版把兩個候選都改成 CONDITIONAL，觸發 V-12（排名）；改為只改原本就是 CONDITIONAL 的候選。(2) 第一輪突變的兩個存活者（第 8.2 節）。
- **`tmp_path` 的位置**：兩個新檔以 `--basetemp tests/.basetemp-wx3`（repo 之內，執行後刪除）執行 `158 passed`，以 scratchpad 的 `--basetemp`（repo 之外）執行 `158 passed`，預設位置也是 `158 passed`。

### 8.2 H-4、H-3 的突變證據

- 腳本 `…/scratchpad/wx3/mut/mutate.py`（最後的版本 SHA-256 `5d762077d27865febd26a2c89554590f36eea9f741351aa8c2dc6cea98399db5`）以 `git ls-files` 列出 `src/`、`tests/`、`docs/spec/`、`docs/cr/`、`docs/governance/records/decisions/` 與 `pyproject.toml`（斷言清單中沒有 `data/`、`.env`、GPX、FIT），加上兩個新測試檔，把工作目錄的版本複製到 scratchpad（`…/wx3/mut/work/`）；只在**複本**上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_plan_wx.py tests/test_planner_wx.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** M00（匯入時拋例外）被抓到，證明測試匯入的是複本；未突變的複本 `158 passed`；複本與主 checkout 的七個產品檔與兩個測試檔 SHA-256 相同。
- 第一輪（測試補強之前）：54 項中 52 項被抓到。存活的兩項：**H4-12**（`type(weather) is not list …` 改為 `isinstance(weather, (list, tuple))`）——tuple 與非 dict 的項目原本就被 Schema 擋下，所以是同效的突變；加上 list 與 dict 的子類別兩個案例之後可以區分。**H4-34**（`pop_pct` 的 Schema 改為 0～1000 的 number）——101、50.0 仍會被拒絕，但經由 `pop_class_of` 拋例外而成為「無法核對」的固定 V-1，原測試只檢查 V-1；改為要求錯誤在該欄位自己的路徑上、而且不是 `UNCHECKABLE`。證據：`…/mut/mutation-results-round1.json`（SHA-256 `3647607e2852fdcb923741d49f7042001e9e337972b50c7e139d46ce805908e5`）。
- 第二輪（補強後的測試）：54 項全部被抓到（`…/mut/mutation-results-round2.json`，SHA-256 `2594ded8058354832eeac3ec263b80845f991fa2045b885c829d5dd4626608d6`）。之後加了一項 H4-42（抵達時間改以 context 中、提供者可改動的 ETA 列核對），並在 `run.py` 的說明換行之後，以**最後的位元**重跑全部：**55 項全部被抓到**（H-4 42 項、H-3 12 項、M00），未突變的複本 `158 passed`，複本與主 checkout 的七個產品檔與兩個測試檔 SHA-256 相同。證據：`…/mut/mutation-results.json`（SHA-256 `ed4c231089248ceed732fe38964e5acc14eca35b78d5934c15ddb4aa2a259a87`）。這些檔不進 git。

| # | 突變（H-4） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H4-01 | 評估不呼叫 `validate_weather_segments` | H4-22 | V-19：有機率時不要求四個欄位 |
| H4-02 | 不比較 `in_rule3_range` | H4-23 | V-19：起點 `<` 終點改為 `<=` |
| H4-03 | 不比較 RuleResult 的 `result` | H4-24 | V-19：長度 `< 1` 改為 `< 0` |
| H4-04 | 不比較抵達時間 | H4-25 | V-19：不要求 `EV-FORECAST` |
| H4-05 | 只比較 `arrival_typ` | H4-26 | V-20：不要求同為 `null` 或同有值 |
| H4-06 | 只比較 `arrival_safe` | H4-27 | V-20：不比較先後 |
| H4-07 | 來回的 k 加 1 | H4-28 | V-20：相等也拒絕 |
| H4-08 | 不核對直接採用提供者的天氣 | H4-29 | V-5 不追蹤天氣的 `evidence_id` |
| H4-09 | 一律不取天氣（永遠空清單） | H4-30 | `validate_plan_response` 不執行 V-17～V-20 |
| H4-10 | 範圍的計算拿不到新的路線紀錄（`segments = None`） | H4-31 | TB-2：`R3_AREA_UNMAPPED` 也允許 `SOURCE_ERROR` |
| H4-11 | 兩個呼叫給不同的 context | H4-32 | TB-2：沒有 `R3_AREA_UNMAPPED` |
| H4-12 | 回傳值的型別以 `isinstance` 判斷 | H4-33 | TB-2：`R3_AREA_UNMAPPED` 的分類是 `OUT_OF_COVERAGE` |
| H4-13 | V-17：不核對 `seg_index` 的順序 | H4-34 | Schema：`pop_pct` 是 0～1000 的 number |
| H4-14 | V-17：不核對段數 | H4-35 | Schema：`in_rule3_range` 可以是 `null` |
| H4-15 | V-17：不核對同一份結果中的筆數 | H4-36 | Schema：`weather` 是任意陣列 |
| H4-16 | V-18：不核對分級 | H4-37 | `area_evidence` 不核對 |
| H4-17 | V-18：`null` 的機率可以有分級 | H4-38 | Snapshot Mode 不檢查 `area_evidence` |
| H4-18 | 分級：40 改為 LOW（LOW 0～40） | H4-39 | `weather` 不可呼叫也接受 |
| H4-19 | 分級：70 改為 MEDIUM（HIGH_ALERT 71～100） | H4-40 | `run.py` 不加入 `area_evidence` |
| H4-20 | `pop_class_of(None)` 回傳 LOW（補值） | H4-41 | `validate_weather_segments` 不核對段數 |
| H4-21 | V-19：沒有機率時不要求四個欄位是 `null` | H4-42 | 抵達時間以 context 中（提供者可改動）的 ETA 列核對 |

| # | 突變（H-3） | # | 突變（H-3） |
| --- | --- | --- | --- |
| H3-01 | `R3_ALERT_IN_RANGE` 去掉「（本專題自訂的分類，不是氣象署的警特報）」 | H3-07 | 時段長度的連接字「、」改為「，」 |
| H3-02 | 「不是氣象署的警特報」改為「是氣象署的警特報」 | H3-08 | `R3_NO_ALERT_IN_RANGE` 改寫 |
| H3-03 | `R3_ETA_UNKNOWN` 不與 `R1_ETA_UNKNOWN` 共用模板 | H3-09 | 沒有 `R3_OUT_OF_COVERAGE` 的模板 |
| H3-04 | `EV-AREA` 的 `coverage` 寫成 API | H3-10 | `EV-AREA` 在 TB-5 的位置錯 |
| H3-05 | `EV-FORECAST` 的 `coverage` 去掉「一筆」 | H3-11 | `TX_FORECAST_PERIOD_NOTE` 的說明沒有改 |
| H3-06 | `R3_AREA_UNMAPPED` 的模板少了後半句 | H3-12 | `R3_FORECAST_UNAVAILABLE` 加上「官方警特報」 |

### 8.3 FM-6、兩個 `prompts.py`、第一階段凍結與 E1 凍結（§6.0）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，本 Ticket 的檔在工作目錄中、尚未 commit 時）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`plan/`、`planner/`、`validator/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |
| 兩個 `prompts.py`、`planner/llm/budget.py`、`transport.py`、`experiments/e2/manifest.py`、`src/moto_copilot/contracts/`、`validator/rule3.py`、`app/`、`experiments/` | `git diff --quiet HEAD -- <這些路徑>` 成立；SHA-256 `de316c50…c1b3`（`planner/llm/prompts.py`）、`d0224234…5c7c`（`experiments/e2/prompts.py`），與 WX-1 的紀錄相同；既有測試（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 等）在完整 pytest 中通過 |
| 組成後的提示與 Schema（`…/scratchpad/wx3/prompt_hashes.py`，SHA-256 `41fd161d…c570`，`python -I`；改動前 `prompt-hashes-before.json` `1e419cc3…6c48`、改動後 `prompt-hashes-after.json` `d0cda0c9…7873`） | **相同**：`UNDERSTAND_SYSTEM`、`REPLAN_SYSTEM`、`EXPLAIN_SYSTEM`、三個 `*_OUTPUT_SCHEMA`、`UNDERSTAND_INPUT_SCHEMA`，以及 E2 的 `compose_system(A1_SYSTEM)`、`compose_system(A2_SYSTEM)`、`EA1_OUTPUT_SCHEMA`。**不同**：`REPLAN_INPUT_SCHEMA`、`EXPLAIN_INPUT_SCHEMA`（enum 多了 `R3_AREA_UNMAPPED`；只用於送出前的核對，D-66-12、C-2） |

### 8.4 主 checkout 的 pytest

- **權威的執行**（最後的位元）：主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；14:07:22 開始、14:16:22 結束（+08:00），開始時 HEAD 是 `cfd410e`，工作目錄中有本 Ticket 的 14 個檔（SHA-256 與實作 commit 的內容相同：執行前後以 `sha256sum -c` 核對）、SRC-6 尚未 commit 的 `sources/stations.py` 與 `tests/test_sources_stations.py`（之後以 `2d0fead` commit），以及 zip。結果：**15051 passed in 537.75s (0:08:57)**，exit 0；輸出中 failed、error、skipped、xfail 的計數都是 0。輸出檔 `…/scratchpad/wx3/full-pytest-3.txt`（SHA-256 `5511e4ea66a764d165acc92f3890e54d2da7996bcb67ab3324a7f59c47bb75cc`，不進 git）。
- 之前的一次（13:49:53 開始，HEAD `3a1798c`，第二輪的測試補強與 `run.py` 說明的換行之前）：`15052 passed in 497.27s`（`full-pytest-1.txt`，SHA-256 `8553b43a…d82c`）。兩次的數目不同是因為 SRC-6 的工作目錄在兩次之間改變（它的測試檔），本 Ticket 的測試在第二次多 2 個。另有一次（第 3 次之前）在發現 `run.py` 說明的一行過長之後由本 Executor 中止，沒有結果，不作為證據。
- 執行方式：以背景指令啟動並等待其完成；執行期間本 Executor 沒有修改 checkout 中的任何檔（突變只在 scratchpad 的複本上）。
- 沒有新增 xfail／skip。

### 8.5 範圍

- `git diff --name-only fc4d5d9 fe940a4`：14 個檔，都是 §6.3 列出的檔（8 個產品檔、2 個新測試檔）與 §6.3 允許更新的 4 個既有測試檔（第 8.1 節逐一列出）；本 worklog 在之後的 record-only commit。
- `a9dadf6` 到 `fc4d5d9` 之間其他 work item 的 commit 沒有碰 `plan/`、`planner/`、`validator/` 或本 Ticket 的測試檔。
- 不得修改的位置（§6.0）：本 Executor 沒有改動（第 8.3 節）。SRC-6 的檔不是本 Ticket 的，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：14 個檔都是 `i/lf w/lf`）；`git diff --check` 沒有空白錯誤。

### 8.6 H-4、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-4**
- 缺值不補：`pop_pct` 為 `null` 時 `pop_class` 必須是 `null`（V-18；給 `LOW` 被拒絕）；`pop_class_of(None)` 是錯誤，不是 LOW（H4-17、H4-20）；ETA unknown 時抵達時間與降雨機率都是 `null`，規則 3 是 `R3_ETA_UNKNOWN`（`test_ac3_an_unknown_eta_gives_null_arrivals_and_null_rain`）。
- 不一致時不輸出：範圍、狀態、抵達時間、筆數、順序與每一條 V-17～V-20 的違反都使該候選不輸出（EV-8），沒有任何路徑以提供者的值覆寫或修正（H4-01～H4-12）。
- FAIL 優先：範圍內有 `HIGH_ALERT` 時即使另有 `null` 也是 FAIL；範圍外的 `HIGH_ALERT` 不影響規則 3（`test_ac3_dd_wx_5_fail_first_and_unknown_from_the_weather`）。這是 `judge_rule3` 的既有行為，評估只用它重算。
- `R3_AREA_UNMAPPED` 只允許 `NO_SOURCE`，指引是 SPEC-001 5.3 的既有文字（H4-31～H4-33）。
- 計畫狀態仍由 `validator.plan_status` 決定，天氣不改變任何規則的判定；Planner 不參與（評估沒有新增 Planner 的路徑）。

**H-3**
- 固定文字與 DD-WX-13 逐字相同（測試由 derivation 的原文解析）；`R3_ALERT_IN_RANGE` 明示「本專題自訂的分類，不是氣象署的警特報」；`plan/` 的文字常數中出現「警特報」的句子都是否定句；E-7 的掃描器對 `plan/` 的四個檔與 `planner/` 的三個改動檔沒有違反（H3-01～H3-12）。
- `EV-AREA` 的 `coverage` 寫明「本機檔案，不是 API」；本 Ticket 沒有寫任何實驗結果、gate 狀態或「已驗證」的陳述；E1、E2 的程式與提示沒有改（第 8.3 節）。

### 8.7 H-2（不涉及）、私有資料、憑證與外部活動

- **H-2 不涉及的依據**（判定 3.2）：WeatherSegment 的 Schema 封閉、沒有鄉鎮或座標欄位（DD-WX-8），V-9 掃描其中的字串；評估的核對只讀 `cum_length_m` 與 ETA 的時間，錯誤是固定訊息、不保留例外；沒有新的輸出路徑、log 或送往第三方的內容。測試的座標全部是既有測試模組的公式座標（0°N、0°E 附近的海上），「像座標的字串」案例只用來證明它被拒絕。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/`、`app/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的；`prompt_hashes.py` 只匯入兩個 `prompts.py` 模組）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：`test_planner_wx.py` 的 autouse fixture 使 socket 的連線失敗、以計數的假 `anthropic` 模組確認沒有建立 client；腳本式 Planner 是 `test_integration_pln.py` 的 `ScriptedTransport`。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-WX 的 SIA 在 WX-1～WX-5 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **既有測試的改動有四處不在 §6.3 字面的三類之內**（D-66-11；第 8.1 節標「盤點型」「E-7 的允許來源」者）：`test_plan_con1.py` 的 `TX_REASON` 沒有規則 3 的斷言與公開文字常數的清單、E-7 掃描的允許句子（`test_plan_con1.py`、`test_plan_con2.py` 各一處），以及 `test_validator_val1.py` 的指引副本。它們列舉或依賴的正是範圍 (3)、(4) 要擴充的東西（DD-WX-13 的模板與 `coverage` 文字、`R3_AREA_UNMAPPED` 的 (3, `NO_SOURCE`) 指引），不改就無法完成範圍。本 Executor 依 CL-SRC-13 的原則延伸（原有項目全部保留、只加本 Ticket 範圍內的新項目、仍是精確斷言），新的項目另以 DD-WX-13 與 SPEC-001 5.3 的原文比對。請 DA 確認是否在 §6.3 之內 | **Design Authority**（R1 之前；確認） |
| **C-2** | **`planner/llm/prompts.py` 的位元不變，但兩個只供送出前核對的輸入 Schema 的值改變**（D-66-12；第 8.3 節）：`REPLAN_INPUT_SCHEMA`、`EXPLAIN_INPUT_SCHEMA` 以 `list(REASON_CODES)` 組成，現在含 `R3_AREA_UNMAPPED`。送給語言模型的三個系統提示、三個輸出 Schema 與 E2 的兩個系統提示的雜湊不變。這是 TB-2 加入代號（範圍 (3)）的必然結果；不加入時，含這個代號的 REPLAN／EXPLAIN 輸入會被擋下而不送出。請 DA 確認它不違反第一階段凍結（R-S1 是檔的位元；第二階段的凍結清單是否要記錄組成後的 Schema 屬 W-E2-FREEZE） | **Design Authority**（資訊；確認） |
| C-3 | **V-5 另追蹤天氣的 `evidence_id`**（D-66-3）：§6.3 範圍 (2) 沒有列出這一條；依 SPEC-001 S6 的原則加入。效果是提供者給了 `EV-FORECAST` 而 Evidence 中沒有它時，結果不通過（不會成為計畫） | Reviewer（R1 判定） |
| C-4 | **`EV-AREA` 的型別沒有限定為 `snapshot`**（D-66-7）：SPEC-001 6 與 7.13 第 7 項寫它是 `snapshot`、不標成 API；§6.3 只要求 TL-5 與 Snapshot Mode 的檢查。需要時可在 V-7 加一條（`EV-AREA` 不得是 `live_api`），屬另一次 derivation | Design Authority（資訊） |
| C-5 | **給 WX-4 的介面條件**：產品提供者的 `weather(context)` 必須回傳恰為 `list` 的 `dict`；`arrival_typ`／`arrival_safe` 是 ETA 列的字串原樣（同一時刻的另一種寫法也被拒絕）；`in_rule3_range` 與規則 3 的結果必須等於 `judge_rule3`（來回的 k 是折返檢查點的 `after_seg_count`）；`pop_pct` 為 `null` 時四個時段欄位都是 `null`。`EV-FORECAST` 的 `coverage` 以 `TX_EV_FORECAST_COVERAGE` 與 `TX_EV_FORECAST_HOURS_SEPARATOR` 組成 | WX-4 的 Executor；Reviewer（資訊） |
| C-6 | **Issue #66 的內文沒有讀回**；以 SPEC-WX §6.0、§6.3、§15 的原文工作 | Orchestrator（資訊） |
| C-7 | **V-17 在 `validate_plan_response` 中的「同一份結果的筆數相同」**是由「同一條路線」推得的檢查（D-66-2），不是 §6.3 的字面；段數本身由 `validate_weather_segments` 與評估核對 | Reviewer（R1 判定） |
| C-8 | 工作期間 checkout 出現一個不是本 Executor 的未追蹤檔 `experiments/cwa_probe/results/probe-20261128-3.json`（W-SRC-PROBE-2 的產物，之後由該 work item 以 `d94f2df` commit）；本 Executor 沒有讀取、沒有 stage | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | WX-4（使用 `Rule3Input.weather`、`area_evidence`、`validate_weather_segments`、DD-WX-13 的文字）的派工 | Orchestrator |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 實作 commit **`fe940a4`**（parent `fc4d5d9`；SHA-256 是 `git show fe940a4:<path> | sha256sum`，LF）：
  - `src/moto_copilot/plan/schema.py`：`535145f26afdf305a7ed22efa06928a78777fae30be18ebb29031a9aa2e59dc6`
  - `src/moto_copilot/plan/tables.py`：`8b0f1655f1a5f39dead054364298141dcc90479c117d200dd4559a6122abd550`
  - `src/moto_copilot/plan/texts.py`：`d408d9e33453aeda5576731408b8be48652e4f1a2fa5427134949892490269e8`
  - `src/moto_copilot/plan/validate.py`：`63dd06427b66c0e2d8063e68e17e620e1522fb14355f528905b699311cf41c02`
  - `src/moto_copilot/planner/types.py`：`132069828a38fa10267d734530693ecdf3eeb9920994be3230d34fb517f5a983`
  - `src/moto_copilot/planner/evaluate.py`：`908d9a2e30f913166407f6cf6116a8d67428ceec9b681dff017b9ebffff4fd8b`
  - `src/moto_copilot/planner/run.py`：`c05ad42f44acac5a95fc75679a9396858e0f56d5a7cc9227e00b0dc0a2a389dd`
  - `src/moto_copilot/validator/results.py`：`079ef2439cfa618902d4aaaba8c19519144e39a957e16e6fdd45fd69e052b26b`
  - `tests/test_plan_wx.py`（新）：`4227d8d84fd0fcb140752dcefd0993b7bfdeea64a1a5d7fd3b96ad0e93182c6c`
  - `tests/test_planner_wx.py`（新）：`2d5ac5b52a9733e8fe6604acd058d8cc0f82220ff2b58039857a692897203a9a`
  - `tests/test_plan_con1.py`：`68ccaa174ca735976c041ff3b4e6afb855230cc6bd070a64b79a675f682ec7e6`
  - `tests/test_plan_con2.py`：`26a046c9f98209e949e9283125aa00fa9ff71ff44b6502ba012cf093bec41c82`
  - `tests/test_planner_pln2.py`：`80a3f27b127d27692c0cf7222fd6e81f066c3cd54b078d9eec4562bc64f6314c`
  - `tests/test_validator_val1.py`：`5936445c6ea2c0d1d4fd93a7ccfdc5539ac50af0df77d27ac3ea959300397195`
- 新增：本 worklog `docs/governance/records/worklog/issue-66.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`fe940a4`（parent `fc4d5d9`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、SRC-6 的檔，或任何 `.env`、GPX、`data/` 的檔案。
- Scratchpad 的證據（不進 git）：`…/scratchpad/wx3/` 下的 `prompt_hashes.py`、`prompt-hashes-before.json`、`prompt-hashes-after.json`、`full-pytest-1.txt`、`full-pytest-3.txt`、`files-at-full-run-3.txt`、`patch_tests.py`（第二輪的測試補強），與 `mut/` 下的 `mutate.py`、`mutation-results-round1.json`～`round3.json`、`mutation-results.json`。

## 12. 沒有做的事

- 沒有實作逐段天氣的計算、規則 3 的產品提供者、`EV-FORECAST` 的組成、E2 的接線或產品介面的天氣顯示（WX-4、WX-5、W-APP-WX）。
- 沒有修改 `plan/__init__.py`、`validator/rule3.py`、`validator/` 的其他檔（`results.py` 那一句除外）、`planner/assemble.py`、兩個 `prompts.py`、第一階段凍結的設定檔、FM-6 的任何檔、`contracts/`、`app/`、`experiments/`、`DESIGN.md`、`README.md`、`docs/requirement/`、`docs/spec/`。
- 沒有讀取或修改 GitHub Issue #66；沒有修改 run record。
- 沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程；沒有網路請求、API 或 LLM 呼叫；沒有執行 `experiments/` 下的既有腳本。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 214 之後，HEAD `0f66968`）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-66-c1-r1.md`（commit `273f6b4`，SHA-256 `afed1b10d4f09bf2cd4ebf7950ddd725e311d0a2145a71acca76ddd144a13626`）；`primary_reviewer`：agy `gemini-4-neon-medium`（fresh，worktree `ag66r1b`，HEAD `9d40811`，BASE `fc4d5d9`）。第一次的 agy session（事件 198）在執行 `tests/test_app_*.py` 時停住，由 Orchestrator 終止，沒有採用任何部分輸出；以同一 pack 加上「不得執行 `tests/test_app_*.py`」重派（事件 212），完成於事件 214。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行執行：六個目標測試檔兩次（`1611 passed`，0 skipped／xfailed／xpassed）、xfail／skip 標記掃描（0）、私有資料閘門（0）、CL-WX-9／R-S9 的產品提示核對（以 `fc4d5d9`、`fe940a4` 的 `git archive` 匯出在 `python -I` 下匯入：3 個 system prompt 與 3 個 `*_OUTPUT_SCHEMA` 的 SHA-256 相同；`UNDERSTAND_INPUT_SCHEMA` 相同；`REPLAN_INPUT_SCHEMA`、`EXPLAIN_INPUT_SCHEMA` 只多 `R3_AREA_UNMAPPED`）、兩個 `prompts.py`、`validator/rule3.py`、`planner/llm/budget.py`、`transport.py`、`experiments/e2/manifest.py` 位元不變、FM-6 的 16 個檔相同且 `manifest_violations` 是 `[]`，以及 14 項獨立的 H-4／H-3 突變（14 項都被抓到）。AC(1)～(4)、(6)、(7)、H-4、H-3 判定 PASS；AC(5) 由 Reviewer 記 NOT RUN，以派工者的完整套件為證據（事件 204 `pt63`，含 `fe940a4` 的樹 `15220 passed`）。
- 派工者 binding 核對（事件 214）：Executor `a1d05665eb199acac` 單一值。
- **最終受審 subject：實作 commit `fe940a4`**（Ticket 的 8 個產品檔、4 個既有測試檔、`tests/test_plan_wx.py`、`tests/test_planner_wx.py`）。R1 之後沒有 correction，subject 不變：`git diff --name-only fe940a4 0f66968` 對這 14 個檔與 `plan/`、`planner/`、`validator/` 是空的；之後的 commit 只有其他 work item 的檔與 `docs/governance/records/` 下的紀錄。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-WX-8**：四處既有斷言的延伸 within contract（Ticket「檔」列的三類是例示；依 CL-SRC-13 的原則：原有項目全部保留、只加範圍內的新項目、仍是精確斷言）。R1 以 worklog 第 8.1 節與 diff 確認沒有其他被刪除或放寬的斷言，含「警特報」的新允許句只有 DD-WX-13 的否定句。不需要 correction | `derivation-spec-wx.md` CL-WX-8（commit `5547cc1`）；`issue-66-c1-r1.md` 第 2 節 |
| C-2 | **由 DA 寫定為 CL-WX-9**：第一階段凍結仍然成立——`*_INPUT_SCHEMA` 只在送出前本機核對，system prompt 只嵌入 `*_OUTPUT_SCHEMA`；A1、A2 不依賴產品的 schema。DA 另在第一階段紀錄追加 **R-S9**（送給模型的內容不變的核對）。R1 以兩個 commit 的匯出核對了這項主張。不需要 correction | `derivation-spec-wx.md` CL-WX-9；`decision-20261128-spec-e2-phase-acceptance.md` 的 R-S9 追加段（commit `5547cc1`）；`issue-66-c1-r1.md` 第 3.2 節 |
| C-3 | **Within contract**（R1 判定）：V-5 追蹤 WeatherSegment 的 `evidence_id` 符合 SPEC-001 S6 | `issue-66-c1-r1.md` 第 5 節 |
| C-4 | **由 DA 寫定為 CL-WX-10**：`EV-AREA` 不依代號限制來源種類，與 V-7 的既有做法一致，不在 WX-3 加嚴；保證改由 WX-4 的 `build_rule3_input` 只接受 `source_type = snapshot` 的 `area_evidence`（WX-4 新增 AC(12)）。不需要 correction | `derivation-spec-wx.md` CL-WX-10（commit `5547cc1`） |
| C-5 | **Within contract**（R1 判定；資訊交接）：給 WX-4 的介面條件由 §6.3 (6)、DD-WX-4、DD-WX-6、DD-WX-13 推得 | `issue-66-c1-r1.md` 第 5 節；TI-66-1 |
| C-6 | 資訊；已結：Reviewer 以派工 pack 所附 Issue #66 內文（SHA-256 `fb6b16f3…995`）核對，內容即 SPEC-WX §6.0＋§6.3＋引用行，沒有契約落差 | `issue-66-c1-r1.md` 檔首、第 5 節 |
| C-7 | **Within contract**（R1 判定）：`validate_plan_response` 核對同一結果內非空 `weather` 的筆數一致，精確段數由 `validate_weather_segments` 與評估核對 | `issue-66-c1-r1.md` 第 5 節 |
| C-8 | 資訊；已結：該檔是 W-SRC-PROBE-2 的產物，已由該 work item 以 `d94f2df` commit；本 Executor 沒有讀取或 stage | 本 worklog 第 10 節；run record 事件 194 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items 與 NOT VERIFIED（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-66-1（C-5） | WX-4 的產品提供者的 `weather(context)` 回傳恰為 `list` 的純 `dict`（子類別被拒絕）；`arrival_typ`／`arrival_safe` 是 ETA 列字串的原樣複製（同一時刻的另一種寫法也被拒絕）；`in_rule3_range` 與規則 3 的結果等於 `judge_rule3`（來回的 k 是折返檢查點的 `after_seg_count`）；`pop_pct` 為 `null` 時四個時段欄位都是 `null`；`EV-FORECAST` 的 `coverage` 以 `TX_EV_FORECAST_COVERAGE` 與 `TX_EV_FORECAST_HOURS_SEPARATOR` 組成 | WX-4 的 Executor |
| TI-66-2（CL-WX-10） | WX-4 的 `build_rule3_input` 只接受 `source_type = snapshot` 的 `area_evidence`，其他值拒絕（WX-4 新增的 AC(12)） | WX-4 的 Executor；WX-4 的 R1 |
| TI-66-3（R-S9） | 第二階段（W-E2-FREEZE，在 R-S7 的比較步驟中）比較送給模型的全部內容：產品的三個 system prompt 與三個 `*_OUTPUT_SCHEMA`、E2 的 A1、A2 的 system 文字與任務說明、工具定義（只允許 T7、T8 新增）；`*_INPUT_SCHEMA` 不在比較之內。修改 `plan/schema.py`、`plan/tables.py`、`planner/types.py` 或 `planner/llm/` 匯入的其他模組的 D-9 Ticket，R1 以同一做法核對 | W-E2-FREEZE 的 Executor；各 D-9 Ticket 的 R1；不同時 DA |

**NOT VERIFIED／NOT RUN**

- `tests/test_app_*.py`（AC(5)）：Reviewer 記 NOT RUN；證據是本 worklog 第 8.4 節的完整 pytest（`15051 passed`）與派工者的 `pt63`（`15220 passed`）。
- 真實界線檔、真實氣象署預報與私有騎乘資料的端到端行為：**NOT VERIFIED**；WX-3 只涵蓋 Schema 與評估的接收，測試全部是合成資料。屬 WX-4、WX-5、W-RTE-TOWN-CONVERT、W-E2-DATA；私有資料屬 acceptor。
- 合成的天氣提供者（`WeatherWorld`）不是 WX-4 的產品提供者；產品提供者是否通過本 Ticket 的交叉核對，在 WX-4 驗證（SWX-AC2）。

### 13.4 Remaining work

- Executor 的工作已完成。本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
