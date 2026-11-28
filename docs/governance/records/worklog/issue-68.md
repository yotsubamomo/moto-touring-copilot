# Worklog — Issue #68（WX-5）：E2 的接線：A2 的 T7 `get_weather` 與 A3 的規則 3 產品提供者（`experiments/e2/`）

| 欄位 | 內容 |
| --- | --- |
| Work item | WX-5（GitHub Issue #68），SPEC-WX v1 的 Ticket（§6.5；TI-E2-T7、TI-E2-R3；SPEC-E2 v2＝SPEC-E2 v1＋SPEC-WX §6.5），cycle 1；第二階段的關鍵路徑（E2D-2、W-E2-FREEZE 依賴它） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-wx.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 241 是本次派工；Bindings m9 的並行度 2，同一 checkout 中可能有 E2D-2 的 Executor。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**、**H-4**（SPEC-WX §6.5 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `cb07ce9` 完成；完整 pytest（LF worktree）`15785 passed in 1092.75s`。**DONE_WITH_CONCERNS**（第 10 節；C-2、C-3 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `d8c55af`；工作期間 Orchestrator／DA 在同一 checkout 加了 `fcb566c`、`88286d5`（只動 `docs/governance/records/`），實作 commit 的 parent 是 `88286d5`。commit 時 `git status --short` 只有本 Ticket 的七個檔與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`cb07ce9`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

開始時的判定；結案前以最終 diff 重新判定（第 8.6 節）。Formal：DA 已在 SPEC-WX §6.5 標示 H-3、H-2、H-4，依 §4 第 3 項不自行降級。項目編號是該 record 第 3 節的編號。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的對象（憑證、`.env`、`SpendAuthorization`、付費呼叫的額度、端點）都沒有修改：`run_e2.py` 的 `authorization`、`make_transports` 不變，`runner.py` 不建立 `SpendAuthorization` 或 transport（既有測試 `test_ac8_*` 照舊通過）；本 work item 沒有 API 呼叫。最終 diff 重新判定仍是不涉及 |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示） | 3.2 第 3 項：T7 的工具輸出送給語言模型（A2）；`SegmentTowns` 帶契約 2 的路段端點（CL-WX-7），只供 `matches` 核對。輸出、錯誤訊息、`repr` 沒有座標、鄉鎮或縣市（第 8.6 節）。測試的座標都是 0°N、0°E 附近的合成值 |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 3.3 第 2 項：E2 的程式（A2 的工具、A3 的提供者、RN-6）；第 4 項：降雨機率門檻與官方警特報、模擬與真實資料的標示（`origin`、`EV-FORECAST` 的 `source_type`） |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示） | 3.4 第 1 項：A3 的規則 3 結果改由產品提供者計算；第 3 項：天氣工具與鄉鎮對應的缺漏（T7 的 `null` 與原因、RN-6 的拒絕） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-WX v1 → Issue #68（與 SPEC-E2 v2 的 TI-E2-T7、TI-E2-R3）。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show d8c55af:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（最後的變更 `07b38e3`，§15 至 CL-WX-15；`d8c55af` 到實作 commit 沒有變更） | `3b07e41833e79f24e0822e1fcb1123826c094961b476a32df16decac99d45f4f` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後的變更 `2448c7e`） | `95428563e2b5a22ece3b60b47f7ba8a32cb431f71fa6b8c85ca890c1ee37d256` |
| 第一階段紀錄 | `decision-20261128-spec-e2-phase-acceptance.md`（R-S1～R-S9；最後的變更 `5547cc1`） | `b6e34d3d5c0fe844bf683869f65c74c44afc43ef100af1ea6c326398c76698e0` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #68：SPEC-WX §6.0＋§6.5＋引用行 | Body UTF-8 SHA-256 `6ea5ec5fdd30e91f558069bdfaeec8c6c84efc46f52e34441016a8a44b2f8388`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 SPEC-WX §6.0、§6.5、§15 的原文工作 |

適用於 WX-5 的契約內容：SPEC-WX §5 的 DD-WX-4～DD-WX-9、DD-WX-13；§6.0 的共通規則；§6.5 的範圍 (1)～(4)、檔、AC(1)～(6)、H-3／H-2／H-4；§15 的 **CL-WX-6 (3)、(4)**（`tools.py` 可以匯入 `planner.weather` 的整個閉包，禁止清單照舊）、**CL-WX-7**（`SegmentTowns` 的端點只供核對）、**CL-WX-10**（`EV-AREA` 只能是 `snapshot`）、**CL-WX-14**（`Rule3Context.eta_unknown_detail` 由 `evaluate` 傳入；E2 不建立 `Rule3Context`）、CL-WX-3（`EV-AREA` 的 `version` 是快照的 SHA-256）。SPEC-E2：BK-3、BK-5、GR-4、GR-5、RN-4、RN-6、DD-E2-5 (1)、(3)、(4)、CL-E2-16 (1)～(4)、TI-E2-T7、TI-E2-R3。第一階段紀錄：R-S1、R-S2 (b)、R-S9，與 R1-53-01（`frozen_rebuild` 加入 `__all__`，只併入 TI-E2-R3 的 work item）、#50 C-6（修改 `bank.py` 時維持 Oracle 使用的底線名稱）。上游 WX-4（#67）：`EV-FORECAST` 以 `make_forecast_evidence(...)` 建立（TI-67-2）；`issue-67.md` §13～§14。

**派工的追加限制**：只修改 §6.5 的七個檔（`tests/test_e2_runner.py` 中的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改；派工把它寫成在 `test_e2_groups.py`，實際在 `test_e2_runner.py`，C-4）；兩個 `prompts.py`、設定檔、`experiments/e2/manifest.py` 與 FM-6 不變；R-S9；Oracle 的匯入閉包不變；只用合成資料、不連網、不讀 `.env`；突變只寫到 scratchpad；測試不論 `tmp_path` 在 repo 之內或之外都要通過；完整 pytest 在 repo 之外的 LF worktree；只以明確路徑 commit（`git commit --only`）；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰其他 Executor 的檔（`experiments/e2_data/`、records）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a723cda4a8ca285a4`（`agent-a723cda4a8ca285a4.meta.json`：`agentType` 是 `gov-executor`，description「Executor: WX-5 (#68)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 258 則}，只有一個元素，等於事件 241 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（§6.5 列出的檔）：

- `experiments/e2/bank.py`：BK-5 的 `weather` 由「必須是 null」改為 null（沒有天氣，`run` 拒絕）或 `{origin, snapshot, segment_towns, forecast_evidence, area_evidence}` 的結構核對（`_weather_violations`）；BK-3：題目的 `weather_origin` 必須等於其資料檔的 `weather.origin`（`_data_violations`）。新常數 `WEATHER_KEYS`、`FORECAST_SNAPSHOT_KEYS`、`FORECAST_SNAPSHOT_FORMAT`、`WEATHER_LEVEL`、`SEGMENT_TOWNS_KEYS`、`SEGMENT_TOWNS_FORMAT`、`AREA_SOURCE_TYPE`。匯入不變（標準函式庫與 `moto_copilot.contracts`）。
- `experiments/e2/tools.py`：T7 `get_weather`（`TOOL_NAMES` 在 T6 之後，`RESERVED_TOOLS = ("T8",)`）；`WeatherInputs`、`weather_inputs(bundle)`（產品的讀取函式）；`Toolbox` 新增必填的 `weather`，並以 `routes.towns.matches` 核對路線、以 `weather_origin` 核對來源；新增匯入 `planner.weather.segment_weather`、`routes.towns`（`SegmentTowns`、`matches`、`segment_towns_from_document`）、`sources.forecast`（`ForecastSnapshot`、`snapshot_from_json`）。
- `experiments/e2/runner.py`：`product_rule3_input(question, bundle)`（`build_rule3_input` 以凍結資料檔的 `weather` 建立）；`check_weather(...)`（RN-6，任何 transport 呼叫之前）；A2 的 `Toolbox` 帶 `weather`；RN-6 的拒絕條件；`__all__` 加入 `frozen_rebuild`（R1-53-01）、`product_rule3_input`、`check_weather`；說明文字。
- `experiments/e2/run_e2.py`：`RULE3_PROVIDER = runner.product_rule3_input`；說明文字。
- `tests/test_e2_bank.py`、`tests/test_e2_groups.py`、`tests/test_e2_runner.py`：新測試與既有測試的更新（第 5、8.2 節）。

**沒有修改**：兩個 `prompts.py`（`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py`）、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`、`groups.py`、`oracle.py`、`freeze_e2.py`、`metrics.py`、`report.py`、`transport.py`；`src/` 的任何檔；FM-6 的 16 個檔；`experiments/freeze/`、`experiments/e2/freeze/`、分析計畫；`tests/fixtures/`；其他測試；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；其他 Executor 的檔。

**排除**（§6.5 之外）：T8（知識庫，TI-E2-T8）；真實的凍結資料（W-E2-DATA、W-E2-WX、W-E2-BANK）；凍結腳本 `freeze_e2.py` 對 `weather` 的內容核對（不在本 Ticket 的檔中，C-2）；產品介面（W-APP-WX）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 3.4～3.7、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；SPEC-WX 全文（含 §15 CL-WX-1～15）；SPEC-E2 的 DD-E2-5、GR-4、GR-5、BK-3、BK-5、RN-4、RN-6、CL-E2-16；第一階段紀錄的 R-S1、R-S9、第 4 節的指紋、R1-53-01、#50 C-6；worklog `issue-64.md`（格式）、`issue-67.md`（R-S9 的做法、§13～§14）、`20261128-e2-route.md`（第 0 節的格式）。原始碼（唯讀）：`planner/weather.py`、`planner/rule3_provider.py`、`planner/types.py`（`Rule3Context`、`Rule3Input`）、`planner/llm/privacy.py`、`routes/towns.py`、`sources/forecast.py`、`plan/schema.py`、`experiments/e2/` 的 `tools.py`、`bank.py`、`runner.py`、`run_e2.py`、`groups.py`、`freeze_e2.py` 的相關段落；三個測試檔與 `tests/fixtures/e2/`（唯讀）。
2. 量 `tools` 與 `planner.weather` 的匯入閉包（`python -I`，第 8.3 節），確認 CL-WX-6 (3) 的禁止清單成立。
3. 實作四個檔與三個測試檔（第 5～7 節）。第一次執行的失敗都是測試本身（第 8.2 節）。
4. Self-verification（第 8 節）：新測試、30 個突變（repo 之外的 worktree）、R-S9、FM-6、私有資料閘門、`tmp_path` 在 repo 之內、主 checkout 的目標測試、LF worktree 的完整 pytest。
5. 本機 commit（實作與測試）`cb07ce9`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。B＝`tests/test_e2_bank.py`、G＝`tests/test_e2_groups.py`、R＝`tests/test_e2_runner.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 兩個 `prompts.py` 位元不變 | R `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（未修改，第 8.3 節以 AST 核對函式原文相同）；R-S9（第 8.3 節） | PASS |
| (1) | E2-6 AC(11) 仍成立（提示中沒有工具名稱，含 T7） | G `test_ac11_no_t1_to_t6_tool_name_appears_in_prompts_py`、`test_ac11_the_system_texts_and_ti_give_no_tool_name_and_no_number_of_tools`、`test_ac11_tools_reach_the_api_only_through_the_tools_parameter`（都以 `TOOL_NAMES` 迭代，現在含 `get_weather`）；G `test_ac3_the_tool_definitions_are_exactly_t1_to_t7`（T1～T6 的名稱與順序不變、T7 在最後、`RESERVED_TOOLS == ("T8",)`） | PASS |
| (2) | 合成凍結資料的端到端：freeze → verify → run → oracle → report；A3 以產品提供者執行；A2 呼叫 T7 得到與 `segment_weather` 相同的值 | R `test_wx5_ac2_freeze_verify_run_oracle_report_with_the_product_provider_and_t7`（`freeze_e2.py` 凍結的合成世界；`run_e2.py` 的 `run`、`oracle`、`report` 子命令；`RULE3_PROVIDER` 是 `runner.product_rule3_input`；`build_rule3_input` 被呼叫 24 次＝`check_weather` 12＋A3 12；12 題全部完成；每題 A2 的 T7 輸出等於以凍結檔獨立算出的 `segment_weather`；A3 的規則 3 等於標準答案（Q09 FAIL `R3_ALERT_IN_RANGE`、Q10 UNKNOWN `R3_FORECAST_UNAVAILABLE`、其餘 PASS），Evidence 是 `EV-FORECAST`、`EV-AREA`；每個候選的 `weather` 等於以它自己的抵達時段重算的 `segment_weather`；保留的檔沒有鄉鎮或縣市）；R `test_wx5_swx_ac2_t7_and_the_a3_provider_give_the_same_values_for_the_same_eta`（12 題：同一個 ETA，T7 與產品提供者的 `weather(context)` 逐段相同）；G `test_wx5_ac2_t7_gives_segment_weather_on_t2s_eta_for_every_question_and_input`（12 題 × 3 種輸入）；G `test_wx5_ac2_t7_follows_the_arrival_window_of_t2_across_periods_and_townships`；G `test_wx5_ac2_a2_calls_t7_and_sends_segment_weather_back_as_its_tool_result` | PASS |
| (3) | `weather` 缺時 `run` 停止並寫出原因（RN-6） | R `test_wx5_ac3_rn6_a_bundle_without_weather_stops_run_before_any_call`（合成提供者與產品提供者各一；`RunnerRefused("no_weather")`；沒有 transport 呼叫、沒有寫檔；訊息沒有代號）；B `test_wx5_ac3_a_bundle_without_weather_is_still_a_valid_format` | PASS |
| (3) | `level` 不是 `township` 時停止 | R `test_wx5_ac3_a_county_snapshot_is_refused_by_the_freeze_and_by_the_runner`（凍結腳本拒絕，唯一的違反是 `level is not township`；略過格式核對時 `product_rule3_input`、`weather_inputs` 拒絕，`check_weather` 是 `RunnerRefused("weather")`）；B `test_wx5_each_weather_structure_error_is_refused_without_a_value[snapshot county]`、`test_wx5_a_bundle_file_with_weather_reads_back`；G `test_wx5_weather_inputs_refuse_no_weather_a_county_snapshot_and_unreadable_weather` | PASS |
| (3) | `segment_towns` 與路線目錄不符時停止 | R `test_wx5_ac3_rn6_segment_towns_that_do_not_match_the_catalog_stop_run_before_any_call[3]`（`end_lat`、`end_lon`、`cum_length_m`；`RunnerRefused("weather")`，訊息沒有數值）；R `test_wx5_ac3_rn6_frozen_weather_the_product_refuses_stops_run_before_any_call[4]`（另一條路線的 `route_id`、不是本快照的 `EV-FORECAST`、`EV-AREA` 的版本不符、讀不回的快照）；G `test_wx5_the_toolbox_refuses_segment_towns_of_another_route_and_another_weather_origin` | PASS |
| (4) | Oracle 的匯入閉包不變（不含 `planner.weather`、`routes.towns`）；Oracle 仍讀 `rule3_table`，不讀 `weather` | R `test_wx5_ac4_the_oracle_import_closure_and_inputs_are_unchanged`（`python -I` 匯入 `oracle`：`moto_copilot` 只有 `contracts`；`oracle.py` 沒有 `"weather"` 的字串鍵）；R `test_wx5_ac4_the_oracle_judges_the_same_whatever_the_frozen_weather`（改凍結的預報並重新凍結，同一組答案的判定相同）；B `test_ac7_*`（`bank.py` 的匯入集合恰為原有的 10 個）；既有的 `tests/test_e2_oracle.py`、`tests/test_e2_manifest.py` 的閉包測試在完整 pytest 中通過 | PASS |
| (5) | `manifest.py` 不變；凍結資料檔以既有的 `data_bundles` 與規則 B 記錄 | R `test_wx5_ac5_manifest_py_is_the_first_stage_bytes`（規則 T SHA-256 `3b652f26…58d8`＝第一階段紀錄第 4 節）；R `test_wx5_ac5_the_bundles_with_weather_are_recorded_as_data_bundles_by_rule_b` | PASS |
| (6) | 沒有 API 呼叫 | 三個測試檔的 autouse 守衛（socket 連線拋例外；`anthropic` 換成計數的假模組，計數必須是 0；`SpendAuthorization` 在 CLI 測試中是記錄用的替身）；R `test_wx5_ac6_the_runner_and_the_command_line_load_no_anthropic_or_http_client`；G `test_wx5_cl_wx_6_the_tools_closure_has_planner_weather_and_none_of_the_deny_list` | PASS |
| 範圍 (1) | `bank.py` 的結構核對與 BK-3 | B `test_wx5_a_township_weather_of_the_questions_origin_is_accepted`、`test_wx5_a_simulated_weather_needs_a_simulated_forecast_evidence`、`test_wx5_bk3_the_question_weather_origin_must_be_its_bundles`、`test_wx5_each_weather_structure_error_is_refused_without_a_value[23]`、`test_wx5_the_format_names_and_keys_are_the_products` | PASS |
| 範圍 (2) | A3 的提供者由 `weather` 以 `build_rule3_input` 建立；`frozen_rebuild` 在 `__all__` | R `test_wx5_ac2_*`、`test_wx5_swx_ac2_*`、`test_wx5_bk3_a_weather_origin_that_is_not_the_questions_is_refused`、`test_wx5_r1_53_01_frozen_rebuild_and_the_new_names_are_exported` | PASS |
| 範圍 (3) | `RULE3_PROVIDER`；RN-6 的拒絕條件 | R `test_ac5_wx5_the_command_line_uses_the_product_rule3_provider`、`test_wx5_rn6_a_real_manifest_runs_only_with_the_product_provider`、既有 `test_ac5_a_real_manifest_without_the_product_rule3_provider_is_refused_before_any_call`、`test_ac5_a_synthetic_run_without_a_rule3_provider_is_refused_before_any_call` | PASS |
| 範圍 (4) | T7 的輸入、輸出欄位、時間的寫法、`outgoing_problem`、允許匯入 | G `test_wx5_t7_takes_t2s_input_and_its_definition_is_t2s_schema`、`test_wx5_h2_t7_output_holds_no_township_county_code_name_or_coordinate`、`test_wx5_t7_writes_the_period_start_rounded_down_and_the_end_rounded_up`、`test_wx5_h4_*`（3 個）、`test_ac3_no_tool_output_holds_a_coordinate_polyline_file_name_trip_id_or_ride_time`（現在 12 × 13 個輸出，含 T7）、`test_ac3_a_tool_input_that_does_not_fit_is_an_error_that_echoes_nothing[12]`（含 T7）、`test_wx5_cl_wx_6_*`、`test_wx5_the_weather_keys_are_banks` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `tools.TOOL_NAMES` | T1～T6 不變，T7 `get_weather` 在最後；`RESERVED_TOOLS == ("T8",)` |
| `tools.T7_SEGMENT_FIELDS` | `seg_index`、`pop_pct`、`pop_class`、`forecast_period_start`、`forecast_period_end`、`forecast_resolution_h`、`null_reason` |
| T7 的輸出 | `{"eta_status", "departure_at", "segments": [T7_SEGMENT_FIELDS…], "breaks"}`；輸入與 T2 相同，ETA 以 T2 的同一個計算（同樣的休息與加油停留） |
| `tools.WeatherInputs(origin, snapshot, segment_towns, forecast_evidence, area_evidence)` | 讀入的 `weather`；`repr` 只有 `origin` 與段數 |
| `tools.weather_inputs(bundle)` | null → `ValueError`（「has no weather (RN-6)」）；讀不回、不是 `township` → `ValueError`（固定訊息，不連鎖例外） |
| `tools.Toolbox(..., weather=WeatherInputs)` | 必填；`SegmentTowns` 不是本路線（`matches`）或 `origin` 不是題目的 `weather_origin` → `ValueError` |
| `runner.product_rule3_input(question, bundle)` | `build_rule3_input(snapshot, segment_towns, forecast_evidence=…, area_evidence=…)`；`origin` 不符 → `ValueError` |
| `runner.check_weather(questions, bundles, catalogs)` | RN-6：`RunnerRefused("no_weather")` 或 `RunnerRefused("weather")` |
| `runner.run` 的 RN-6 | 沒有提供者 → `no_rule3_provider`；`real` 的清單只接受 `product_rule3_input`（其他提供者 → `no_rule3_provider`）；之後 `check_weather`；都在 `load_routes` 與任何 transport 呼叫之前 |
| `run_e2.RULE3_PROVIDER` | `runner.product_rule3_input` |
| `bank._weather_violations` | null 不檢查；否則鍵、`origin`、快照的鍵／`format`／`level`／`sources`／`locations`、`SegmentTowns` 的鍵／`format`／`route_id`／`n_segments`／`areas_version`／列數、兩個 Evidence（SPEC-001 4.11）、`EV-AREA` 只能 `snapshot`、模擬的預報需要模擬的 `EV-FORECAST`、真實的需要 `snapshot` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **RN-6 對每一次 `run` 都要求凍結資料檔有可用的 `weather`**（不只 `real`）；`real` 的清單另外只接受產品提供者（以 identity 比較 `runner.product_rule3_input`），合成的清單可以用測試的合成提供者 | §6.5 (3)「提供者不存在，或凍結資料檔沒有 `weather`」沒有限於 `real`；A2 的 T7 每次都需要 `weather`（否則 A2 的工具組會因清單而不同，H-3）；RN-6 原文「測試以合成的提供者執行」保留合成提供者 |
| D-2 | `weather` 為 null 在**格式**上仍合法（`bank.py`），由 `run` 拒絕 | AC(3)「`weather` 缺……時，`run` 停止並寫出原因」需要可凍結、可驗證的缺天氣清單；E2-2 的唯讀 fixtures 都是 null（且 DB-05 同時被真實與模擬題使用），改成必填會使既有的不可修改測試失敗 |
| D-3 | `bank.py` 只核對結構（鍵、型別、`level`、格式名稱、Evidence 欄位、`EV-AREA` 與 `origin` 的來源種類）與 BK-3；**內容**（`SegmentTowns` 與路線目錄的相符、`EV-FORECAST` 是否就是本快照的、讀得回）由 `runner.check_weather` 以產品函式核對 | §6.5 (1)「只以標準函式庫核對 `weather` 的結構（鍵、型別、`level`）」；Oracle 匯入 `bank`（AC(4)） |
| D-4 | `snapshot`、`segment_towns` 以 **JSON 物件**存入凍結資料檔（`snapshot_to_json` 的內容解析後、`segment_towns_to_document`）；讀取時快照以 `json.dumps` 轉回位元組交給 `snapshot_from_json`（產品的全部核對），不使用私有函式 | Ticket 要 `bank.py` 核對「鍵、型別、`level`」，表示是物件；WX-1 的 worklog 已預期 `segment_towns_to_document` 直接放進凍結資料檔 |
| D-5 | A2 與 A3 由**同一個** `tools.weather_inputs(bundle)` 取得輸入 | SWX-AC2（同一組輸入得到相同的逐段值） |
| D-6 | T7 的輸出另有 `eta_status`、`departure_at`、`breaks`（與 T2、T5 的寫法一致）；不輸出 `in_rule3_range` 與抵達時刻（前者屬 validator，DD-E2-5(3)；後者是 T2 的輸出） | §6.5 (4) 列的是每段的欄位；GR-4 |
| D-7 | 預報時段的起點無條件捨去、終點無條件進位到分鐘（時段不會顯示得比資料短）；預報時段都在整點，所以值與 `segment_weather` 相同（G `test_wx5_t7_writes_*` 以非整分的合成時段驗證捨入方向） | §6.5 (4)「時間的寫法依現有規則」（`tools.py` 的規則：捨入後不比計算值有利） |
| D-8 | T7 的說明列出分級的名稱（LOW、MEDIUM、HIGH_ALERT），不寫門檻的數字與「警特報」 | 送給模型的文字不宣稱任何官方性質；`HIGH_ALERT` 的性質寫在 `tools.py` 的說明（「not a warning issued by the Central Weather Administration」） |
| D-9 | `Toolbox` 的 `weather` 是**必填**（沒有 T7 的工具組不存在） | T7 的定義由 `definitions()`（staticmethod）固定為 T1～T7；選填會使工具定義與實際可用的工具不一致 |
| D-10 | 既有測試的更新（第 8.2 節的清單）只改編碼 v1「T7 保留、`weather` 必須是 null、CLI 沒有提供者」的斷言與受世界變更影響的計數；沒有放寬其他斷言 | §6.5 的「檔」列含這三個測試檔；CL-WX-8 的同一原則（原有項目保留、只加上範圍內的新項目） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`、`.env`、GPX、保留行程、`../src-boundary-raw/`、`../e2-freeze-data/`、`../cwa-probe-raw/`；沒有讀 GitHub Issue。所有地點、代號、名稱、時間與降雨機率都是測試內虛構的值（geocode `999000xx`、名稱「合成…鄉」、0°N、0°E 附近的海上）。

### 8.2 新測試、既有測試的更新與突變

**新測試**：B 7 個函式、G 13 個、R 14 個（`-k wx5` collect 為 62 個測試），另有 G `test_ac3_the_tool_definitions_are_exactly_t1_to_t7` 與 R `test_ac5_wx5_the_command_line_uses_the_product_rule3_provider`（取代下列兩個）。

**既有測試的更新**（逐一列出）：

| 檔 | 測試或輔助 | 變更 | 理由 |
| --- | --- | --- | --- |
| B | `test_ac4_weather_not_null_is_refused` | **移除**，由 `test_wx5_*` 取代 | 它斷言 v1 的「`weather` 必須是 null」，§6.5 (1) 正是改這一條 |
| G | `test_ac3_the_tool_definitions_are_exactly_t1_to_t6` | **改名並更新**為 `…_t1_to_t7`：7 個定義、T1～T6 的名稱與順序逐一斷言不變、`RESERVED_TOOLS == ("T8",)`、不得有知識庫工具 | §6.5 (4) |
| G | `toolbox()`、`test_ac3_no_break_or_refuel_at_the_start_or_the_end_of_the_route` | 傳入合成的 `weather`；後者另斷言 T7 同樣拒絕 | `Toolbox` 的 `weather` 是必填（D-9） |
| G | `test_ac3_no_tool_output_holds_a_coordinate_polyline_file_name_trip_id_or_ride_time` | T7 加入受檢的輸出（`12 * 10` → `12 * 13`），並加上鄉鎮、縣市、快照識別的檢查 | 範圍擴大，原斷言全部保留 |
| G | `test_ac3_a_tool_input_that_does_not_fit_is_an_error_that_echoes_nothing` | 對 `get_weather` 同樣核對 | 同上 |
| R | `QUESTIONS`、`BUNDLES`、`make_world` | 每個資料檔加 `weather`；Q06、Q08（模擬）與 Q09、Q10（另一種預報）改用自己的資料檔 DB-03、DB-04、DB-06、DB-07 | BK-3 使資料檔的 `weather.origin` 必須等於題目的；一個資料檔的預報只給一種規則 3 結果 |
| R | `test_ac1_freeze_verify_run_oracle_report_go_through_every_step` | `data bundles` 由 `"3"` 改為 `"7"` | 上一列 |
| R | `test_ac5_the_command_line_has_no_rule3_provider_in_v1` | **移除**，由 `test_ac5_wx5_the_command_line_uses_the_product_rule3_provider` 取代 | §6.5 (3) |

`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 的原文與 `d8c55af` 相同（以 AST 取出函式原文比較：identical）。

**第一次執行的失敗**（都是測試本身）：`make_world` 的迴圈變數遮蔽了參數 `origin`（使合成世界被當成 `real` 凍結）；`segment_route` 應使用 E1 研究表的 `category_scheme`；`turn_tools` 的參數形式；EA-1 答案要以 `complete_answer` 補齊；PlanResult 的鍵名（`infeasibility_report`、`reason_code`）；`bank.py` 的說明文字換行使既有的 H-3 測試找不到「does not decide any expected result」（改了換行位置）。

**突變**（腳本 `…/scratchpad/wx5/mutate.py`；在 repo 之外的 detached worktree `C:/Users/yotsu/AppData/Local/Temp/wx5mut`（`HEAD`＋本 Ticket 的七個工作檔）中逐一套用、執行指定的測試檔（`-x`）、再還原；結果 `…/scratchpad/wx5/mut/results.json`）：

| ID | 類別 | 檔 | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- | --- |
| H4-01 | H-4 | tools | `weather_inputs` 接受非 `township` 的快照 | KILLED（G `test_wx5_weather_inputs_refuse_no_weather_a_county_snapshot_and_unreadable_weather`） |
| H4-02 | H-4 | tools | `weather_inputs` 不拒絕 null 的 `weather` | KILLED（同上） |
| H4-03 | H-4 | tools | T7 把 `null` 的降雨機率寫成 0／`LOW` | KILLED（G `test_wx5_h4_every_missing_rain_probability_is_null_with_its_reason_and_never_low`） |
| H4-04 | H-4 | tools | T7 以沒有休息的 ETA 計算（不是 T2 的同一個 ETA） | KILLED（G `test_wx5_ac2_t7_gives_segment_weather_on_t2s_eta_for_every_question_and_input`） |
| H4-05 | H-4 | tools | `Toolbox` 不以 `matches` 核對路線 | KILLED（G `test_wx5_the_toolbox_refuses_segment_towns_of_another_route_and_another_weather_origin`） |
| H4-06 | H-4 | tools | `Toolbox` 不核對 `weather_origin` | KILLED（同上） |
| H4-07 | H-4 | tools | 時段起點改為進位 | KILLED（G `test_wx5_t7_writes_the_period_start_rounded_down_and_the_end_rounded_up`） |
| H4-08 | H-4 | tools | 時段終點改為捨去 | KILLED（同上） |
| H4-09 | H-4 | runner | `check_weather` 不拒絕沒有 `weather` 的資料檔 | KILLED（R `test_wx5_ac3_rn6_a_bundle_without_weather_stops_run_before_any_call`） |
| H4-10 | H-4 | runner | `check_weather` 不以 `matches` 核對路線目錄 | KILLED（R `test_wx5_ac3_rn6_segment_towns_that_do_not_match_the_catalog_stop_run_before_any_call[end_lat]`） |
| H4-11 | H-4 | runner | `check_weather` 吞掉產品的拒絕 | KILLED（R `test_wx5_ac3_rn6_frozen_weather_the_product_refuses_stops_run_before_any_call[forecast_evidence]`） |
| H4-12 | H-4 | runner | `run` 不呼叫 `check_weather` | KILLED（R `test_wx5_ac2_freeze_verify_run_oracle_report_with_the_product_provider_and_t7`：`build_rule3_input` 的呼叫數） |
| H4-13 | H-4 | runner | `product_rule3_input` 不核對 `weather_origin` | KILLED（R `test_wx5_bk3_a_weather_origin_that_is_not_the_questions_is_refused`） |
| H4-14 | H-4 | bank | 不核對快照的 `level` | KILLED（B `test_wx5_each_weather_structure_error_is_refused_without_a_value[snapshot county]`） |
| H4-15 | H-4 | bank | 不核對 BK-3 的來源 | KILLED（B `test_wx5_bk3_the_question_weather_origin_must_be_its_bundles`） |
| H4-16 | H-4 | bank | 不要求 `EV-AREA` 是 `snapshot`（CL-WX-10） | KILLED（B `…[area live]`） |
| H4-17 | H-4 | bank | 不核對 `SegmentTowns` 的列數 | KILLED（B `…[towns rows]`） |
| H4-18 | H-4 | bank | 不核對 `weather` 的鍵集合 | KILLED（B 既有 `test_ac1_wrong_types_give_violations_not_exceptions[bundle]`） |
| H3-01 | H-3 | runner | `real` 的清單接受任何提供者 | KILLED（R 既有 `test_ac5_a_real_manifest_without_the_product_rule3_provider_is_refused_before_any_call`） |
| H3-02 | H-3 | run_e2 | `RULE3_PROVIDER = None` | KILLED（R `test_ac5_wx5_the_command_line_uses_the_product_rule3_provider`） |
| H3-03 | H-3 | tools | T7 放在 T6 之前（T1～T6 的順序改變） | KILLED（G `test_ac11_no_t1_to_t6_tool_name_appears_in_prompts_py`） |
| H3-04 | H-3 | tools | T7 的說明寫成「HIGH_ALERT 是官方警特報」 | KILLED（G 既有 `test_e7_the_module_texts_follow_the_wording_rules`） |
| H3-05 | H-3 | bank | 模擬的預報不要求模擬的 `EV-FORECAST`（NFR5） | KILLED（B `test_wx5_a_simulated_weather_needs_a_simulated_forecast_evidence`） |
| H3-06 | H-3 | bank | 快照的格式名稱與產品不同 | KILLED（B `test_wx5_a_township_weather_of_the_questions_origin_is_accepted`） |
| H3-07 | H-3 | tools | `RESERVED_TOOLS` 仍含 T7 | KILLED（G `test_ac3_the_tool_definitions_are_exactly_t1_to_t7`） |
| H3-08 | H-3 | runner | A2 的 T7 拿到另一個資料檔的 `weather` | KILLED（R `test_ac1_freeze_verify_run_oracle_report_go_through_every_step`） |
| H2-01 | H-2 | tools | T7 輸出鄉鎮代號 | KILLED（G `test_ac3_no_tool_output_holds_a_coordinate_polyline_file_name_trip_id_or_ride_time`） |
| H2-02 | H-2 | tools | `WeatherInputs.repr` 列出鄉鎮代號 | KILLED（G `test_wx5_weather_inputs_refuse_no_weather_a_county_snapshot_and_unreadable_weather`） |
| H2-03 | H-2 | tools | `weather_inputs` 的錯誤訊息帶出 `weather` 的內容 | KILLED（同上） |
| H2-04 | H-2 | tools | T7 輸出路線終點的座標 | KILLED（G `test_ac3_no_tool_output_*`） |

**30 個突變全部 KILLED**（H-4 18、H-3 8、H-2 4）；未套用 0。基準（未突變）同一 worktree 的三個測試檔：999 passed。`mutate.py` SHA-256 `d33b1e81c04ce18b3e9f7346c62e9eb65eba7103b38bd46a0845cd1e67e9e897`、`results.json` `b2c673522882be0ae32dd20ec18088d6c4e153a50921727c5d2c650bbe0f7f16`（不進 git）。第一次的嘗試在 scratchpad 的檔案複本中執行，因複本沒有 `.git` 與 `DESIGN.md`，基準就失敗（`test_ac1_each_ti_passage_*` 需要 `git show`），結果全部作廢、不採用；之後改在 worktree 中重跑（上表）。worktree 已以 `git worktree remove --force` 移除。

### 8.3 FM-6、兩個 `prompts.py`、`manifest.py`、R-S9 與匯入閉包

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files`（主 checkout，工作目錄中有本 Ticket 的檔） | 16 個檔，**完全相同**；`manifest_violations` 是 `[]` |
| 兩個 `prompts.py` | 規則 T SHA-256 `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（`experiments/e2/prompts.py`）、`de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（`planner/llm/prompts.py`），等於第一階段紀錄第 4.4 節 |
| `experiments/e2/manifest.py` | `3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8`，等於第一階段紀錄第 4 節；`git diff --quiet d8c55af -- experiments/e2/prompts.py src/ experiments/e2/manifest.py` 成立 |
| 本 Ticket 四個 EF-6 檔在 `d8c55af` 的指紋 | `bank.py` `8fd7605a…871f`、`tools.py` `b47bc98a…6bab`、`runner.py` `e691b6ac…8ac5`＝第一階段紀錄第 4 節的值（第一階段之後沒有其他修改）；`run_e2.py` `34afa54d…45a5` |
| **R-S9** | 見下 |
| `tools` 的匯入閉包（`python -I`） | 新載入 `planner.weather`、`routes.*`、`routing.*`（不含 `http_transport`）、`ingest.*`、`sources.dusk`、`sources.forecast`、`contracts.freeze_manifest` 與標準函式庫的 `hashlib`、`xml.etree` 等；**沒有** `validator`、`planner.llm`、`planner.evaluate`／`replan`／`assemble`／`run`、`sources.cwa`、`routing.http_transport`、`anthropic`、`http.client`、`urllib.request`、`socket`、`ssl`（G `test_wx5_cl_wx_6_*`、既有 `test_ac3_the_a2_path_imports_no_validator_and_uses_no_evaluate_replan_assemble`）。`sources.dusk` 是 CL-WX-5 之後 `planner.weather` 的閉包的一部分，依 CL-WX-6 (4)「連同它的閉包一起允許」 |
| Oracle 的閉包 | `moto_copilot` 只有 `contracts`（R `test_wx5_ac4_*`；`bank.py` 的匯入集合不變） |

**R-S9**（腳本 `…/scratchpad/wx5/rs9/rs9.py`，SHA-256 `06142d9cb4b25945b80174d958acf9e23ef09fef5ceaa0ee55fce4403de02e31`）：以 `git -c core.autocrlf=false archive <commit> src experiments/e2` 匯出 `d8c55af`（派工的基準）與 `cb07ce9`（實作 commit），在 `python -I` 下由各自的匯出匯入 `moto_copilot.planner.llm.prompts`、`experiments/e2/prompts.py`、`tools.py`，比較 SHA-256（schema 與工具定義是排序鍵、無空白的 canonical JSON）。commit 之前另以 `HEAD` 的匯出加上工作目錄的四個檔做了同一比較（結果相同）。

| 項目 | `d8c55af` | `cb07ce9` |
| --- | --- | --- |
| `UNDERSTAND_SYSTEM` | `6d37f33a1bacd25a6dc5a43ca63e1415989eb34cc612d1225c63e78153089753` | 相同 |
| `REPLAN_SYSTEM` | `ff16e880e609e07c8987528dd31b3a3c2154431924fb4ad82f5e1530e943cda5` | 相同 |
| `EXPLAIN_SYSTEM` | `627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3` | 相同 |
| `UNDERSTAND_OUTPUT_SCHEMA` | `57d476123495a0a0e586ac4896685b04a8d0c694330c531141a85f2c389be250` | 相同 |
| `REPLAN_OUTPUT_SCHEMA` | `3b353404257bc4a8b847f425f0019168f4840e16edc00b6daf91999b7a474bb1` | 相同 |
| `EXPLAIN_OUTPUT_SCHEMA` | `74e6f058401ad18c15d7d137e181872824c610aa807b7830a241b2a3c1ec847d` | 相同 |
| E2 `A1_SYSTEM` | `13d44ef6be4d24639ea49eb3675e42fb76dc8b0f181763d44a5880eeec3d556c` | 相同 |
| E2 `A2_SYSTEM` | `e87a87e4a119f02fa4e9e74471d544e3794dda1193ef32b70ce42327f02cf4f1` | 相同 |
| E2 `TI` | `4f89e64dc2ac2735da600731cd5d98b63af739bae2cd7e5c25e3c43da0aca92c` | 相同 |
| E2 `SYSTEM_SEPARATOR` | `047cc98a254b64630595145d45b7eae3fc6c25c933da2647feebd6ed7f3153fd` | 相同 |
| `compose_system(A1_SYSTEM)` | `e18927449691591a0d77850ff560878749207a1f8043376f38549357d35633db` | 相同 |
| `compose_system(A2_SYSTEM)` | `28691da96a2555296b9df6d1ab98b4bdfe7cd82d5e5121d711ea3b8c51c74a2e` | 相同 |
| T1 `get_route_catalog` | `b05f64c858588ad546e92e3b507e4154b90ab454f8aee1f823ecf7e454ff5f62` | 相同 |
| T2 `compute_eta` | `c35844f92b910c46f11a5662b92e80299fb583a658c63bdd304a05f2501fbfa3` | 相同 |
| T3 `get_civil_dusk` | `48d1e3261ce80cc2de55d4f13f0b07fd1109996ed16dd7be3a4839648268d025` | 相同 |
| T4 `get_fuel_stations` | `63145874d40fa36b43632cb0cd5d460f8fa1625009016b11dee1d5e6fb885715` | 相同 |
| T5 `compute_fuel` | `da22cfc0f8f9ec3293e25c7faa547294102da9beede369fcb484d453716ebee0` | 相同 |
| T6 `get_road_events` | `e52f0265239075fa9fdd75f8b498cef44eeb216e21c2f74fd5ce50f1149d58c5` | 相同 |
| T7 `get_weather` | （沒有） | `0ad03c55aec96ed3ee16061e4c82c36576f164409245ca976881eccd48934b20`（只此一項新增） |
| 匯入 `planner.llm.prompts` 之後載入的 `planner.weather`／`rule3_provider` | 沒有 | 沒有 |

結果檔 `…/scratchpad/wx5/rs9/d8c55af.json`（SHA-256 `312b65ce70bea4132b4b177da16902ce40c853cca271d02e223211e5855bf521`）、`cb07ce9.json`（`0340a6da0362fb2593640399f98aaecdfaa524338b861eec371f33bf38675287`），除了匯出路徑之外只差 `tool_names` 的 T7 與 `tool.get_weather`。

### 8.4 pytest

- 主 checkout 的目標測試（commit 之前）：`tests/test_e2_*.py`、`tests/test_planner_weather.py`、`tests/test_planner_rule3_provider.py`、`tests/test_routes_towns.py`：**3025 passed in 170.67s**（之後再加了 1 個 G 測試，三個檔另跑一次）。
- `tmp_path` 在 repo 之內：`--basetemp=<repo>/.wx5-basetemp` 跑三個測試檔，**999 passed in 108.67s**，exit 0；目錄之後已移除。預設的暫存根目錄（repo 之外）的結果見上一項與下一項。
- 完整 pytest（LF worktree）：`git -c core.autocrlf=false -c core.longpaths=true worktree add --detach C:/Users/yotsu/AppData/Local/Temp/wx5pt cb07ce9`（repo 之外的短路徑；`src`、`tests`、`experiments/e2` 的檔全部是 `i/lf`，`git status` 乾淨）；venv 以 `C:\Users\yotsu\AppData\Local\Programs\Python\Python311\python.exe -m venv --without-pip .venv` 離線建立，`site-packages` 中的一個 `.pth` 指向主 checkout 的 `.venv\Lib\site-packages`；`jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；單獨的 `python` 匯入不到 `moto_copilot`（只經 `pyproject.toml` 的 `pythonpath = ["src"]` 取得 worktree 自己的 `src`）。`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，預設的暫存根目錄；17:52:58～18:11:13（+08:00）。結果：**15785 passed in 1092.75s (0:18:12)**，exit 0；failed、error 的計數是 0。輸出檔 `…/scratchpad/wx5/full-pytest.txt`（SHA-256 `59997ea98c4f41689d5e8abe773fc250c50c70772272e3d9b75f523cc3cd7517`，不進 git）。worktree 已以 `git worktree remove --force` 移除（`git worktree list` 與目錄都沒有它）。**沒有執行 `git worktree prune`**（清單中其他 `ag*` worktree 不是本 Executor 的，沒有碰）。

### 8.5 範圍

- `git show --stat cb07ce9`：只有 `experiments/e2/bank.py`、`run_e2.py`、`runner.py`、`tools.py`、`tests/test_e2_bank.py`、`tests/test_e2_groups.py`、`tests/test_e2_runner.py`，都是 §6.5 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（§6.0）：沒有改動。其他 Executor 的檔沒有讀寫或 stage。
- 換行：commit 中是 LF（`git ls-files --eol`，第 11 節）。

### 8.6 H-3、H-2、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）與最終判定

**H-4（fail closed）**
- 缺漏的每條路徑都是 `null` 與原因或明確的拒絕，沒有預設值：T7 的 `ETA_UNKNOWN`、`AREA_UNMAPPED`（鄉鎮不在預報中、部分或全部對應失敗）、`FORECAST_UNAVAILABLE`（空白值）、`OUT_OF_COVERAGE`（G `test_wx5_h4_*`）；FAIL 優先（同一路段的高值勝過部分對應失敗）；沒有 `weather`、`county`、讀不回、與路線不符、來源不符、產品拒絕的 Evidence 都使 `run` 在任何呼叫之前拒絕（R `test_wx5_ac3_*`、`test_wx5_bk3_*`）。
- A3 的規則 3 由產品的 `build_rule3_input` 計算，`run` 沒有重算或改寫（EA-3 的投影不變；R `test_wx5_ac2_*` 對照標準答案）。
- 突變 H4-01～H4-18 的結果見第 8.2 節。

**H-2（送給模型的內容）**
- T7 的輸出沒有座標、鄉鎮或縣市的代號與名稱、快照或界線的識別（G `test_wx5_h2_*`、`test_ac3_no_tool_output_*`；`groups.py` 仍以 `outgoing_problem` 核對每個工具輸出）；`WeatherInputs` 的 `repr` 只有計數；錯誤訊息是固定文字（G `test_wx5_weather_inputs_*`、B `test_wx5_each_weather_structure_error_*`）；保留的 run 檔沒有鄉鎮或縣市（R `test_wx5_ac2_*`）。
- `SegmentTowns` 的端點只在 `matches` 中使用（CL-WX-7）；測試的座標都是 0°N、0°E 附近的合成值。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。

**H-3（E2 的公平與誠信、用語）**
- 送給模型的內容不變，只加 T7 的定義（R-S9，第 8.3 節）；T7 只經 API 的 `tools` 參數（CL-E2-16 (3)；G `test_ac11_*`）。A2 與 A3 由同一個 `weather_inputs` 取得同一組輸入（D-5；R `test_wx5_swx_ac2_*`）。
- `real` 的清單只以產品提供者執行（R `test_wx5_rn6_*`）；模擬的預報需要模擬的 `EV-FORECAST`（NFR5；B `test_wx5_a_simulated_weather_*`）。
- 用語：沒有任何文字把 ≥70% 的分類寫成官方警特報（`tools.py` 的說明以否定的說法提到氣象署；既有 G `test_e7_*` 與 B `test_h3_*` 通過）；沒有把合成資料稱為真實；測試中標為 `real` 的世界都註明是 pytest 暫存目錄中的合成資料。本 worklog 沒有任何 E2 結果。

**最終判定**（以最終 diff）：H-1 不涉及；H-2、H-3、H-4 涉及（與開始時相同，沒有新的類別）。

### 8.7 私有資料、憑證與外部活動

沒有網路、API、LLM 或 GitHub 的呼叫；沒有建立 `anthropic` client 或 `SpendAuthorization`；沒有讀 `.env` 或環境變數中的金鑰；沒有執行 `experiments/` 下的腳本（測試以匯入的方式呼叫）。突變、R-S9 與 pytest 的輸出只在 scratchpad 與 repo 之外的 worktree。

## 9. Audit status

本 work item 是 Formal 的 Ticket，涉及 H-2、H-3、H-4：**需要 independent audit（R1）**，由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的驗證是 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | Required authority |
| --- | --- | --- |
| C-1 | D-1 的讀法：RN-6 的「凍結資料檔沒有 `weather`」對合成的 `run` 也適用；`real` 只接受產品提供者（identity）。若 DA 的原意只限 `real`，改動只在 `check_weather` 的呼叫條件 | R1 核對；有疑義時 DA |
| C-2 | **凍結腳本不核對 `weather` 的內容**：`freeze_e2.py` 不在 §6.5 的檔中，它只經 `bank.bundle_violations` 核對結構，所以一個 `SegmentTowns` 與路線目錄不符、或 `EV-FORECAST` 不是本快照的資料檔可以被凍結，直到 `run` 才被 `check_weather` 拒絕（在任何呼叫之前，所以沒有花費）。W-E2-FREEZE 之前是否要在凍結時呼叫 `runner.check_weather`（或等效的核對），由 DA 決定 | **DA** |
| C-3 | 標準答案的 `rule3_table`（Oracle，OR-3）與凍結資料檔的 `weather`（A3、A2）彼此獨立，本 Ticket 沒有核對兩者一致（Oracle 不讀 `weather`，AC(4)）。兩者的一致性屬 W-E2-TOWN／W-E2-BANK（TI-E2-TOWN-FMT） | **DA**（知悉；W-E2-BANK 的 derivation） |
| C-4 | 派工把 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 寫成在 `tests/test_e2_groups.py`；它實際在 `tests/test_e2_runner.py`，原文沒有修改 | Orchestrator 知悉 |
| C-5 | T7 的輸出在每段的七個欄位之外另有 `eta_status`、`departure_at`、`breaks`（D-6） | R1 核對 |
| C-6 | `pop_class` 的名稱 `HIGH_ALERT` 原樣送給 A2 的模型（產品的分級名稱）；說明不寫門檻、不寫「警特報」（D-8） | R1 核對 |

Remaining work：R1（Orchestrator 派工）；C-2、C-3 交 DA。

## 11. Artifacts、commit 與最終驗證

| 項目 | 值 |
| --- | --- |
| 實作 commit | `cb07ce9`（parent `88286d5`）：`[Modify] – Wire A2's weather tool T7 and A3's product rule 3 provider into E2 (WX-5, #68)`；7 個檔，1224 行新增、84 行刪除；沒有 Co-Authored-By 或工具標記 |
| 換行 | `git ls-files --eol`：七個檔都是 `i/lf w/lf` |
| 檔的 SHA-256 | 第 11.1 節（`git show cb07ce9:<path> \| sha256sum`） |
| 本 worklog | 之後的 record-only commit（`docs/governance/records/worklog/issue-68.md`） |
| 不 stage | `docs/review/ui-delta-review-20261120.zip` |
| 不進 git 的 evidence | `…/scratchpad/wx5/`：`mutate.py`、`mut/results.json`、`mutate-log.txt`、`inside-repo-tmp.txt`、`full-pytest.txt`、`rs9/rs9.py`、`rs9/d8c55af.json`、`rs9/worktree.json`、`rs9/cb07ce9.json`（`…` ＝ `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad`） |

### 11.1 實作 commit 中各檔的 SHA-256

- `experiments/e2/bank.py` `fbfb7889acee7b0ff5b16762f69dc7401884d13308f47467bbb104a6705fa8a6`
- `experiments/e2/run_e2.py` `c2d88f8695b400c2ff5c73f6195eb8dcbeb96b71bcfc49e45c497cd52cf4d705`
- `experiments/e2/runner.py` `7282d5ab308978293ff6f67d4e508ca7a30fffb042708f140689aee2ae1b4888`
- `experiments/e2/tools.py` `e0a9f7627faf18cc4d32b24e30180f4fa590dd923225229e46b367001bd4b47b`
- `tests/test_e2_bank.py` `14d69bf2b92dca9b31cd3d7f0c22c445aeaed59808a2bfe52b0006fa9c0d34a7`
- `tests/test_e2_groups.py` `553bcb916e7e16634b26197d14f56becfb925d0ce6b72e5a35ca44d4c709c601`
- `tests/test_e2_runner.py` `8dcd6b0a293a3c62a501468ed95f26a2ba64df2a002ced21fa3862ff2dbf522f`

## 12. 沒有做的事

- 沒有修改 `freeze_e2.py`、`groups.py`、`oracle.py`、`manifest.py`、兩個 `prompts.py`、`src/` 或 fixtures；沒有實作 T8。
- 沒有建立真實的凍結資料、沒有讀任何真實的界線、預報或路線；沒有執行 E2（Pilot 或正式）。
- 沒有 push、PR、合併；沒有讀或寫 GitHub Issue；沒有修改 run record。
- 沒有執行 `git worktree prune`。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 245 之後，HEAD `1ba749b`）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-68-c1-r1.md`（commit `c4bd024`，SHA-256 `2eb731bab9c8e34ee69969fe6e5c020f4f5fd9b1a6affb6374d1f6321edf2cc5`）；`primary_reviewer`：agy（fresh，worktree `ag68r1`，HEAD `5287a91`，BASE `88286d5`；run record 事件 244、245）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 1（**R1-68-01**，Low）。Reviewer 自行執行：目標測試兩次（`tests/test_e2_bank.py`、`test_e2_runner.py`、`test_e2_groups.py`、`test_e2_oracle.py`：`1309 passed`，第二次加 `-rxX`，0 skipped／xfailed／xpassed）、xfail／skip 標記掃描（0）、凍結檔與 FM-6 的核對（16 個檔相同、`manifest_violations` 是 `[]`；兩個 `prompts.py` 與 `manifest.py` 的規則 T SHA-256 等於第一階段紀錄）、**R-S9**（以 `88286d5` 與 `cb07ce9` 各自的 `git archive` 匯出比對：產品的三個 system prompt 與三個輸出 schema、A1／A2 的文字與 TI、T1～T6 的定義都相同，只新增 T7 `get_weather`）、`bank`／`oracle`／`tools` 的匯入閉包（`python -I`）、私有資料閘門（0），以及 10 項獨立突變（10 項都被抓到）。
- R1-68-01：`experiments/e2/runner.py:130` 的匯入註解仍寫「T1 to T6」（純註解，不影響行為）。**Disposition：accept-as-is**（`runner.py` 是 EF-6，不為註解單獨修改）；記為 TI-68-1（第 13.3 節）。本 P8 沒有修改任何程式。
- Reviewer 記為 NOT VERIFIED／NOT RUN 的項目：本次派工的 session binding（由派工者核對；run record 事件 245 記錄 Executor `a723cda4a8ca285a4` 是單一值）；完整 pytest（agy 的 shell 中不執行；本 worklog 第 8.4 節的 `15785 passed` 是 Executor 的證據）；真實題庫、真實預報快照與真實 API 的 E2 執行（W-E2-DATA、W-E2-BANK、W-E2-FREEZE、W-E2-RUN）；私有騎乘資料（不需要，未授權）。
- **最終受審 subject：實作 commit `cb07ce9`**（`experiments/e2/bank.py`、`runner.py`、`run_e2.py`、`tools.py`、`tests/test_e2_bank.py`、`tests/test_e2_groups.py`、`tests/test_e2_runner.py`）。R1 之後沒有 correction，subject 不變；`cb07ce9` 之後到 `1ba749b` 的 commit 只有 `docs/governance/records/` 下的紀錄（`git diff --stat cb07ce9 1ba749b -- src tests experiments app` 是空的）。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-WX-16：在契約內**。每一次 `run`（合成的也一樣）都要求每題的凍結資料檔有可用的 `weather`（`check_weather` 在任何 transport 呼叫之前）；合成的執行可使用呼叫者給的合成提供者，`real` 的凍結清單只接受 `product_rule3_input`。比 RN-6 原文嚴格、方向是 fail closed。本 Ticket 不需要 correction | `derivation-spec-wx.md` CL-WX-16（commit `5243a08`） |
| C-2 | **由 DA 寫定為 CL-S2-8**：不修改 `freeze_e2.py`；凍結之前以 `runner.check_weather` 核對，責任分配給 E2D-2（新增 AC(6)）、W-E2-DATA-RUN、W-E2-BANK (6)、W-E2-FREEZE（不通過就不 commit 並 route 至 DA）。本 Ticket 不需要 correction | `derivation-e2-stage2-data.md` CL-S2-8（commit `5243a08`）；TI-68-2（第 13.3 節） |
| C-3 | **由 DA 寫定為 CL-S2-9**：`rule3_table` 與凍結的 `weather` 的一致屬 W-E2-BANK（預報取自同一個 `weather.snapshot`、逐一比對；鄉鎮依 CL-S2-1 逐題判定；同一份凍結路線目錄）。本 Ticket 不需要 correction | `derivation-e2-stage2-data.md` CL-S2-9（commit `5243a08`）；TI-68-3（第 13.3 節） |
| C-4 | **已核對相符，無缺陷**（R1 判定）：`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`，原文與 `88286d5` 相同 | `issue-68-c1-r1.md` 第 5 節 |
| C-5 | **Within contract**（R1 判定）：§6.5 (4) 規範的是每段的 7 個欄位；頂層的 `eta_status`、`departure_at`、`breaks` 與 T2／T5 的寫法一致，不輸出 `in_rule3_range` | 同上 |
| C-6 | **Within contract**（R1 判定）：`pop_class` 原樣輸出 `HIGH_ALERT`，T7 的說明不寫門檻與「警特報」，符合 H-3 的用語規則 | 同上 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-68-1（R1-68-01） | `experiments/e2/runner.py:130` 的匯入註解「T1 to T6」改為「T1 to T7」。`runner.py` 是 EF-6：只在之後另有授權修改 `runner.py` 的 work item（D-9 項目或 DA 的錯誤修正 decision record，R-S2）時順帶更新，不單獨修改 | Orchestrator；之後修改 `runner.py` 的 Executor |
| TI-68-2（C-2，CL-S2-8） | 凍結之前以 `experiments/e2/runner.py` 的 `check_weather`（對各題與其路線目錄）核對每一個凍結資料檔，`run` 之前不能才發現：**E2D-2** 的 AC(6)（寫出的每個凍結資料檔都通過；只匯入 `check_weather` 與 `product_rule3_input`，不修改它們）；**W-E2-DATA-RUN** 對真實的檔執行同一核對，worklog 記錄每個 `bundle_id` 的結果；**W-E2-BANK (6)** 在凍結前的記憶體核對中呼叫；**W-E2-FREEZE** 在寫出凍結清單之前對全部的題目再執行一次，任何一題不通過就不 commit，route 至 DA | E2D-2、W-E2-DATA-RUN、W-E2-BANK、W-E2-FREEZE 的 Executor；Orchestrator（寫進派工內容） |
| TI-68-3（C-3，CL-S2-9） | **W-E2-BANK**：每題的 `rule3_table.forecast` 由該題凍結資料檔的 `weather.snapshot` 抽出（記錄其規則 B SHA-256），每個（鄉鎮、時段）的 PoP（含 `null`）以程式逐一與快照比對並記錄筆數；`rule3_table` 的鄉鎮（E2D-1）與 `weather.segment_towns`（WX-1）依 CL-S2-1 逐題判定；兩者屬同一份凍結路線目錄（`catalog_version` 相同）；不成立時該題不出或修正抽出程式後重做。W-E2-BANK 的 audit 核對 | W-E2-BANK 的 Executor；其 Reviewer |

### 13.4 Remaining work

- Executor 的工作已完成。本節沒有修改程式或測試，也沒有執行完整套件（派工指示）。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
