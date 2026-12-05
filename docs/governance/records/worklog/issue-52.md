# Worklog — Issue #52（E2-6）：A1、A2 的執行與任務說明（`experiments/e2/prompts.py`、`tools.py`、`groups.py`、`transport.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-6（GitHub Issue #52），SPEC-E2 v1 的第六張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 63 是本次派工；Bindings m9 的並行度 2，與 E2-5（#51）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-1**（新增付費 API 的呼叫點、端點、額度控制，判定 3.1 第 2、4 項）、**H-2**（送給語言模型的內容與工具輸出，判定 3.2 第 3 項）、**H-3**（E2 的提示與設定，判定 3.3 第 2 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節）。R1（`audit/issue-52-c1-r1.md`，agy）PASS，0 blocking。cycle 2（CL-E2-19、CL-E2-20 的 correction）：**DONE**（第 13 節）。R2（`audit/issue-52-c2-r2.md`，agy）PASS，0 blocking、0 新的 non-blocking。**本 worklog 已結案（第 14 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `169cf9c`；工作期間 Orchestrator 與 E2-5 的 Executor 在同一 checkout 加了 commit（`7e96ab7` 的 CL-E2-16、E2-5 的 `e1e13f8` 等），實作 commit `cf9b48e` 的 parent 是 `888654e`。本 worklog 的 BASE 是 `888654e`。`git status --short`：未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | cycle 1：實作 commit `cf9b48e`（第 11 節）；**cycle 2：correction commit `ffbb3d8`**（第 13 節）。本 worklog 的各次更新都在之後的 record-only commit |
| 日期 | 2026-11-27；cycle 2 跨到 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #52。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 5a4d497:<path> \| sha256sum`，LF；`888654e` 與 `5a4d497` 之間這些檔沒有變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `7e96ab7`，含第 14 節 CL-E2-1～CL-E2-16 與第 6.8 節） | `f9b844d7932feefe439a4c1c512039b2626372fb7931eb2162b599c380568128` |
| Clarification（CL-E2-11） | `decision-20261127-issue50-rs-qda.md`（E2-6 AC(10)） | `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4` |
| Clarification（CL-E2-15、CL-E2-16） | `decision-20261127-e2-aq-answers-qda.md` 與 SPEC-E2 第 14 節（CL-E2-16 (3)：E2-6 AC(11)）。CL-E2-16 是工作期間由 Orchestrator 傳來（`7e96ab7`），本次實作已納入 | `aa5bd9fb76dcedd507feca0c8aab6b3b23451aca44fe2962f011185a1fd01a91` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #52：SPEC-E2 §6.0＋§6.6＋引用行 | Body UTF-8 SHA-256 `db292f54a6b6b1da2583fb3227e5f81b6bb99540f6e67550be43d48ced2dcd65`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-8），以 SPEC-E2 §6.0、§6.6 與第 14 節的原文工作 |

適用於 E2-6 的契約內容：§5 的 GR-1～GR-5、EA-1～EA-3、DD-E2-4、DD-E2-5（(2) A1、(3) A2）、RN-6、RN-7、RN-8（留存的內容，給 E2-7）；§6.0 的禁令、不得修改與 E-1～E-8；§6.6 的範圍、AC(1)～(9)、排除與 H-1、H-2、H-3；第 14 節的 **CL-E2-11**（新增 AC(10)：A1、A2 的每一個 EA-1 通過 `oracle.ea1_violations`；API 的 `refusal` 是 `model_refusal`；不合法的 JSON、schema 不符、`max_tokens`、`turn_limit` 是對應的 `no_answer`，欄位依 (c)；JSON 宣告的拒答 `no_answer_kind = null`；schema 的 `rule_results` 四個鍵都必填）與 **CL-E2-16 (3)**（新增 AC(11)：A1、A2 的 system 文字與 TI 不列舉個別工具的名稱或數目；工具只經 API 的 `tools` 參數；`prompts.py` 中不出現 T1～T6 任一工具的名稱）。CL-E2-15 (2)、CL-E2-16 (2)：`experiments/e2/prompts.py` 在第一階段（12/5）凍結，之後位元不變（C-10）。

**派工的追加限制**：只新增或修改 `experiments/e2/prompts.py`、`tools.py`、`groups.py`、`transport.py`（DD-E2-4 分配給 E2-6 的檔）、新的 `tests/test_e2_*.py`（不是 E2-5 的檔）、`tests/fixtures/e2/` 的新合成 fixture 與本 worklog；本 work item **沒有子額度、不得發出任何 API 呼叫**；`anthropic` 只在 factory 內匯入；不讀 `.env`、不設定或印出 `ANTHROPIC_API_KEY`；並行時只以明確路徑 stage；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a8dda8baf88c91470`（`agent-a8dda8baf88c91470.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 128 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。使用過 `claude-api` skill 的說明文件（只讀取，作為 SDK 的工具呼叫迴圈、`stop_reason` 與 thinking block 回傳規則的參考），沒有呼叫任何 API。
- Escalation／替代：沒有。
- 工作中收到的指示：Orchestrator 在實作期間傳來 CL-E2-16（E2-6 AC(11)），已讀 SPEC-E2 第 14 節的原文並納入（第 5 節 AC(11)、D-52-19）。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-6 的檔與 §6.0 允許的位置）：

- `experiments/e2/prompts.py`（259 行）：TI（GR-2）、分隔行與 `compose_system`（GR-3）、A1 與 A2 的 system 文字、EA-1 的 JSON Schema、題目的 user 文字。只匯入標準函式庫。
- `experiments/e2/transport.py`（316 行）：A2 的工具 transport `ToolTransport`（GR-1、GR-4）、A3 的 TI 包裝 `TaskInstructionTransport`（GR-3）、三組的 factory。
- `experiments/e2/tools.py`（410 行）：T1～T6 的定義與執行（`Toolbox`）、凍結資料檔到 TL-1～TL-3 的轉換 `tl_inputs`；T7、T8 只是保留的位置。
- `experiments/e2/groups.py`（315 行）：A1、A2 的一題執行，EA-2 的分類，EA-1 的形狀（CL-E2-11）。
- `tests/test_e2_groups.py`（58 個測試函式，collect 為 **132 個測試**）。

**沒有新增 fixture 檔**：測試讀取 E2-2 的 fixture（`tests/fixtures/e2/` 的題庫、Profile、兩份路線目錄、六份凍結資料檔，唯讀），合成的研究用配速表與腳本化的回應寫在測試檔中（第 8.7 節）。

**沒有修改**：`experiments/e2/ANALYSIS_PLAN.md`、`bank.py`、`oracle.py`、`manifest.py`、`freeze_e2.py` 與它們的測試、fixture；E2-5 的 `metrics.py`、`report.py` 與其測試；`src/`（含 FM-6 的 16 個檔）；`app/`；`experiments/e1_lite/`、`experiments/freeze/`；其他既有測試；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除（§6.6）**：T7 天氣與 T8 知識庫的實作（W-CON-WX、G-KB；CL-E2-16 的 D-9 項目）；A3 的執行與 Runner（E2-7）；提示的實際效果（Pilot，BLOCKED）。也沒有做：留存檔的寫出（RN-8 屬 Runner；本 Ticket 只提供 `trace`）、`SpendAuthorization` 的建立方式（RN-7，E2-7）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首與第 2.6、3.1、3.4～3.6、7 節；SPEC-E2 全文（第 1～14 節，含之後追加的 CL-E2-15、CL-E2-16 與第 6.8 節）；`decision-20261127-issue50-rs-qda.md` 全文；run record 中 E2-6 的各行；worklog `issue-49.md`（格式）；`DESIGN.md` 在 `222666a` 的 §4.2（`git show 222666a:DESIGN.md`；**派工的讀取清單只列 §6.3、§9，但 GR-2 與 AC(1) 要求 TI 逐字轉寫 §4.2，所以讀了 §4.2**；D-52-17）；原始碼（唯讀）：`planner/llm/budget.py`、`transport.py`、`privacy.py`、`prompts.py`、`steps.py` 的解析與 `LlmPlanner`、`planner/types.py` 的 TL-1～TL-4、`planner/breaks.py` 的 `arrange_round0` 與 `RESTABLE_KINDS`、`pace/table.py` 的 `compute_eta`、`sources/fuel.py` 全文、`contracts/schemas.py` 的契約 2～4、`experiments/e2/oracle.py` 的 EA-1 常數與 `ea1_violations`、`bank.py` 的常數與凍結資料檔的檢查、`manifest.py` 的 `SETTINGS`；`tests/test_planner_pln5.py` 的替身寫法、`tests/test_e2_oracle.py` 與 `test_e2_manifest.py` 的匯入方式。
2. 撰寫四個模組（第 6、7 節）；以 fixture 作一次冒煙執行（只在本機記憶體中呼叫 `Toolbox`，沒有網路）。
3. 撰寫 `tests/test_e2_groups.py`；第一次執行有 3 處失敗，都是測試本身的問題（第 8.1 節）。
4. 收到 CL-E2-16 後，確認 `prompts.py` 不含工具名稱與數目，加入 AC(11) 的三個測試。
5. Self-verification（第 8 節）：新測試、43 個突變、無網路與 `anthropic` 的證明、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
6. 本機 commit（實作與測試），之後本 worklog 的 record-only commit。

## 5. AC 表（E-2）

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_e2_groups.py`。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | TI 與 `DESIGN.md`（`222666a`）§4.2 的對應段落逐字相同（去掉現況註記），以固定的期望文字比較 | `test_ac1_ti_equals_the_fixed_expected_text`（測試檔中另打一份期望文字，與 `prompts.TI` 逐字比較）；`test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes`（以 `git show 222666a:DESIGN.md` 取 §4.2，去掉恰好兩則現況註記後，TI 的每一段都是它的子字串；每一段的第一行、五條規則的列、規則 2 恰為第 1～6 項） | PASS |
| (1) | 不含任何題目的資訊或工具的數值 | `test_ac1_ti_holds_no_question_information_and_no_tool_value`（全部合成題目的文字、路線描述、代號，路線目錄與站的名稱、檢查點代號都不在 TI；沒有時刻、代號、公里、公升、分鐘的數值樣式） | PASS |
| (1) | 三組的 system 中 TI 的位置與分隔行相同（A3 以包裝的 transport 證明） | `test_ac1_the_three_groups_have_ti_at_the_same_place_after_the_same_separator`（A1、A2 實際送出的 system＝各自的文字＋分隔行＋TI；A3 以 `TaskInstructionTransport` 包住腳本化的 transport，對產品的三個提示各送一次，另經產品的 `LlmPlanner.understand` 送一次，收到的都是產品提示＋同一分隔行＋TI；TI 與分隔行各恰一次） | PASS |
| (2) | A1 的請求沒有 `tools` | `test_ac2_the_a1_request_has_no_tools`（經產品 `AnthropicTransport` 與假 client：`messages.create` 沒有 `tools`、`tool_choice`） | PASS |
| (2) | A1 的路徑不匯入 `tools.py`、`pace`、`sources`、`routing`、`routes`（AST） | `test_ac2_the_a1_path_imports_no_tools_pace_sources_routing_or_routes`（`groups.py`、`prompts.py` 的 AST；`prompts.py` 只匯入標準函式庫；另以 `-I` 子程序全新匯入 `groups`，`sys.modules` 中沒有這些模組、`validator` 與 `anthropic`） | PASS |
| (3) | A2 的工具定義恰為 T1～T6 | `test_ac3_the_tool_definitions_are_exactly_t1_to_t6`（6 個，名稱與順序；每個 `input_schema` 是封閉的物件；T7、T8 只是保留的名稱） | PASS |
| (3) | 工具輸出不含座標、折線、檔名或騎乘日期時間（`outgoing_problem` 與鍵的檢查） | `test_ac3_no_tool_output_holds_a_coordinate_polyline_file_name_trip_id_or_ride_time`（12 題 × 10 種呼叫＝120 個輸出：`outgoing_problem`、`serialized_problem`、`text_problem` 都不成立；沒有 `FORBIDDEN_KEYS` 與 `trip_id`、`end_lat`、`station_ref` 等鍵；路線目錄與站的座標值都不出現；配速表的合成行程代號 `T901`、`T902` 不出現；日期只有題目的規劃日期） | PASS |
| (3) | A2 的路徑不匯入 `validator`，也不呼叫 `planner` 的 `evaluate`、`replan`、`assemble`（AST） | `test_ac3_the_a2_path_imports_no_validator_and_uses_no_evaluate_replan_assemble`（`groups.py`、`tools.py`、`transport.py` 的 AST：不匯入 `validator`、`planner.evaluate`、`replan`、`assemble`、`run`，沒有這些名稱或屬性；`-I` 子程序全新匯入三者也沒有載入它們與 `anthropic`） | PASS |
| (3) 補充 | T1～T6 的內容 | `test_ac3_t2_is_compute_eta_with_the_research_pace_and_the_breaks`；`test_ac3_t2_adds_the_profiles_refuel_break_and_t5_is_compute_fuel_plan`（與直接呼叫 `compute_eta`、`compute_fuel_plan` 的結果相同）；`test_ac3_t3_t4_t6_give_the_tl_inputs`；`test_ac3_t1_summarises_the_catalog_without_coordinates`；`test_ac3_unknown_pace_gives_no_time`；`test_ac3_restable_kinds_are_the_planners`；`test_tl_inputs_build_the_tl_types_from_every_fixture_bundle` | PASS |
| (3) 補充 | 不合格的工具輸入是 `is_error`，訊息不重複輸入 | `test_ac3_a_tool_input_that_does_not_fit_is_an_error_that_echoes_nothing[12]`；`test_ac3_no_break_or_refuel_at_the_start_or_the_end_of_the_route`；`test_ac3_a_catalog_of_another_route_is_refused` | PASS |
| (4) | 三組的 `model`、`effort`、`max_tokens` 相同，沒有 `thinking`、取樣參數、停止序列、fallback；A2 的 `tool_choice` 是 `auto` | `test_ac4_the_three_groups_send_the_same_model_effort_and_max_tokens_and_nothing_else`（三組經假 client 捕捉 `messages.create` 的參數：值等於 `manifest.SETTINGS` 與產品常數；A1、A3 的鍵恰為五個，A2 恰為七個；沒有 `thinking`、`temperature`、`top_p`、`top_k`、`stop_sequences`、`fallbacks`、`betas` 等；client 以官方端點、`max_retries = 0`、`timeout = 120` 建立）；`test_ac4_the_a2_limit_is_the_settings_value` | PASS |
| (5) | A2 第 11 次模型呼叫之前停止，結果是 `no_answer`（`turn_limit`） | `test_ac5_a2_stops_before_the_eleventh_model_call`（每次都要工具的腳本：恰 10 次呼叫，第 10 次要求的工具不執行，CL-E2-11 (c) 的形狀，通過 `ea1_violations`）；`test_ac5_a_final_answer_at_the_tenth_call_is_kept`；`test_ac5_tool_results_are_sent_back_after_the_assistant_content` | PASS |
| (6) | 合法的 JSON 是 `plan` 或 `refusal` | `test_ac6_ac10_valid_json_is_a_plan_or_a_declared_refusal[2]` | PASS |
| (6) | 不合法的 JSON、schema 不符是 `no_answer` 的對應子類 | `test_ac6_ac10_invalid_json_or_a_schema_mismatch_is_no_answer_invalid_output_with_nothing_taken[44]`（22 種回應 × A1、A2：不是 JSON、不完整、重複的鍵、NaN、陣列、缺鍵、多鍵、`rule_results` 缺 "4" 或為 null、規則值不在列舉、秒數不是 00、沒有時區、不存在的日期、其他題號、`plan` 配 `INFEASIBLE`、`refusal` 配 `FEASIBLE`、宣告 `no_answer`、`no_answer_kind` 有值、未知或重複的 `unknown_items`、空的站名、單獨的 surrogate；都是 `invalid_output`，D-52-4） | PASS |
| (6) | `max_tokens` 停止是 `no_answer`（`truncated`） | `test_ac6_ac10_max_tokens_is_no_answer_truncated[2]`；A2 的 transport：`test_the_tool_transport_maps_refusal_and_max_tokens` | PASS |
| (6) | API 的 `refusal` 是 `refusal`（`model_refusal`） | `test_ac6_ac10_an_api_refusal_is_a_model_refusal[2]` | PASS |
| (6) | `api_error` 等基礎設施失敗拋出停止的例外而不是答案 | `test_ac6_an_infrastructure_failure_raises_a_stop_and_is_not_an_answer[10]`（`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`、`budget` × A1、A2）；`test_ac6_a_transport_that_raises_or_gives_something_else_is_api_error`；transport 層：`test_the_tool_transport_refuses_replies_it_cannot_read[5]`、`test_ac7_reservations_end_on_every_path` | PASS |
| (7) | A1、A2、A3 的 transport 用同一個授權物件時總額共用 | `test_ac7_the_a1_a2_and_a3_transports_of_one_authorization_share_one_total`（三組各一次呼叫，帳本 `calls = 3`、輸入 300、輸出 150 token；另一個授權物件是 0） | PASS |
| (7) | 總額加上這次的最壞情況超過上限時不送出（腳本化的 client 計數為 0） | `test_ac7_a_call_whose_worst_case_does_not_fit_is_not_sent`（A1 通過後 A2 的最壞情況超過上限：`budget` 停止，factory 與 `messages.create` 的計數都是 0；A1、A3 在另一個小額度上同樣不送出）；`test_ac7_the_worst_case_of_a2_counts_the_whole_conversation_and_the_tools`（A2 的預估以 system 與 messages、tools、`tool_choice` 的 JSON 文字計算）；`test_ac7_reservations_end_on_every_path`（每一條失敗路徑之後 `in_flight = 0`） | PASS |
| (8) | `ANTHROPIC_BASE_URL` 指向其他主機時不建立 client | `test_ac8_another_anthropic_base_url_makes_no_client[4]`（其他主機、`http`、其他埠、相似的主機名：三組都是 `not_configured`，factory 計數 0，帳本沒有花費）；`test_ac8_the_official_endpoint_is_allowed_and_a_client_with_another_base_url_is_dropped` | PASS |
| (9) | 全部只用腳本化的 client，沒有網路 | autouse `no_network_no_llm`（socket 連線失敗；`anthropic` 換成計數的假模組，每個測試之後斷言計數為 0）；`test_ac9_the_network_guard_and_the_client_counter_are_in_effect`；`test_ac9_importing_the_modules_loads_no_anthropic_and_no_http_client`（`-I` 子程序全新匯入四個模組：沒有 `anthropic`、`httpx`、`requests` 等）；`test_ac9_anthropic_is_imported_only_inside_the_default_factory`（AST：唯一的 `import anthropic` 在 `transport._sdk_client` 之內）；`test_ac9_no_environment_file_or_network_access_in_the_modules`；`test_tool_transport_needs_an_authorization` | PASS |
| (10) CL-E2-11 | A1、A2 的每一個 EA-1（加上 `group`、`status_origin`）通過 `oracle.ea1_violations`，含 `model_refusal` 與各 `no_answer`，不從無效的輸出取任何值；JSON 宣告的拒答 `no_answer_kind = null` | `test_ac6_ac10_every_a1_and_a2_answer_passes_ea1_violations`（plan、refusal、`model_refusal`、`truncated`、22 種 `invalid_output`、`turn_limit`）；上列 AC(6) 的每一個測試也經 `complete_answer` 與 `ea1_violations` 核對，並逐欄斷言 CL-E2-11 (c) 的空值；`test_ac6_ac10_valid_json_is_a_plan_or_a_declared_refusal`（宣告的拒答 `no_answer_kind = null`）；`test_ac10_complete_answer_is_for_a1_and_a2_only` | PASS |
| (10) CL-E2-11 | A1、A2 的 JSON Schema 的 `rule_results` 是四個鍵都必填的物件 | `test_ac10_the_schema_requires_all_four_rule_keys`（schema 本身；以 schema 驗證：缺 "4" 被拒、時刻的秒數不是 00 被拒；EA-1 的鍵順序與 Oracle 的 `EA1_KEYS` 一致） | PASS |
| (11) CL-E2-16 | `prompts.py` 的文字中不出現 T1～T6 任一工具的名稱 | `test_ac11_no_t1_to_t6_tool_name_appears_in_prompts_py` | PASS |
| (11) CL-E2-16 | A1、A2 的 system 文字與 TI 不列舉個別工具的名稱或數目 | `test_ac11_the_system_texts_and_ti_give_no_tool_name_and_no_number_of_tools`（沒有工具名稱；沒有「N 個工具」「T1」～「T8」的樣式） | PASS |
| (11) CL-E2-16 | 工具只經 API 的 `tools` 參數提供 | `test_ac11_tools_reach_the_api_only_through_the_tools_parameter`（A2 經假 client 送出的參數中，工具名稱只在 `tools`） | PASS |
| GR-5、H-2 | 送出前的隱私檢查 | `test_gr5_the_real_system_texts_user_texts_and_tool_definitions_pass_the_privacy_check`；`test_gr5_a_question_text_with_a_coordinate_or_a_path_is_never_sent[3]`；`test_gr5_tool_definitions_with_a_coordinate_are_never_sent`；`test_gr5_a_tool_output_with_a_coordinate_is_never_sent`（都是 `privacy_block`，transport 沒有被呼叫或不再被呼叫） | PASS |
| GR-4 | A2 經工具 transport 時 thinking 與 `tool_use` 原樣送回 | `test_a2_over_the_tool_transport_sends_thinking_and_tool_use_back_unchanged` | PASS |
| RN-8（給 E2-7） | `trace` 含請求、回應、工具呼叫與輸出，不含金鑰的樣式 | `test_rn8_the_trace_holds_requests_replies_and_tool_calls_and_no_secret`（環境中設了合成的 `sk-ant-` 值，trace 中沒有它、沒有 header） | PASS |
| E-7 | 用語 | `test_e7_the_module_texts_follow_the_wording_rules`；`test_e7_the_user_text_writes_the_starting_fuel_as_given` | PASS |

## 6. 介面

### 6.1 `prompts.py`

| 名稱 | 作用 |
| --- | --- |
| `TI_SEGMENTS`、`TASK_SENTENCE`、`TI`、`TI_SOURCE_COMMIT` | GR-2：任務一句＋七段 `DESIGN.md` §4.2（`222666a`）的逐字段落 |
| `SYSTEM_SEPARATOR`、`compose_system(own)` | GR-3：各組自己的 system 文字＋固定的分隔行＋TI |
| `A1_SYSTEM`、`A2_SYSTEM` | GR-4：角色、輸出規則與附上的 JSON Schema；不列工具名稱與數目（CL-E2-16） |
| `EA1_OUTPUT_SCHEMA`、`ANSWER_KEYS`、`TIME_PATTERN` | EA-1（CL-E2-11）：13 個鍵全部必填、不允許其他鍵；`outcome` 是 `plan`／`refusal`；`no_answer_kind` 是 null；`rule_results` 四鍵必填；時刻到分鐘 |
| `question_user_text(question)` | GR-4：A1、A2 共同的 user 文字（題號、題目、路線描述、結構化條件的文字列） |

### 6.2 `transport.py`

| 名稱 | 作用 |
| --- | --- |
| `ToolTransport(authorization, client_factory=None)`、`send_turn(system, messages, tools)` | A2 的一次呼叫：`ToolTurn`（`end_turn` 的文字或 `tool_use` 的呼叫，另附可原樣送回的 assistant content）或 `TransportFailure` |
| `tool_request` | A2 的七個參數 |
| `TaskInstructionTransport(inner)` | A3：在產品提示之後接上分隔行與 TI |
| `a1_transport`、`a2_transport`、`a3_transport` | 同一個授權物件的三個 transport |

### 6.3 `tools.py`

| 名稱 | 作用 |
| --- | --- |
| `TOOL_NAMES`、`RESERVED_TOOLS` | T1～T6 的名稱；T7、T8 的保留位置 |
| `Toolbox(question=…, catalog=…, profile=…, pace_header=…, pace_categories=…, dusk=…, stations=…, road_events=…)`、`definitions()`、`run(name, input)` | 一題的工具；`run` 回傳 `ToolOutput(content, is_error)` |
| `tl_inputs(bundle)` | 凍結資料檔 → `DuskInput`、`StationInputs`、`RoadEventsInput`（E2-7 的 A3 也可以用同一個轉換） |
| `output_text(content)` | 工具輸出送進 `tool_result` 的 JSON 文字 |

### 6.4 `groups.py`

| 名稱 | 作用 |
| --- | --- |
| `run_a1(question, transport)`、`run_a2(question, transport, toolbox)` | 一題的執行，回傳 `GroupResult(answer, trace, model_calls)` |
| `GroupStop(reason)`、`STOP_REASONS` | RN-6 的停止：`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`、`budget`、`privacy_block` |
| `complete_answer(answer, group)`、`GROUP_STATUS_ORIGIN` | EA-1 的 15 個鍵（Runner 加上 `group`、`status_origin`） |
| `parse_answer`、`empty_answer`、`A2_MAX_MODEL_CALLS` | EA-2 的解析、CL-E2-11 (c) 的空答案、GR-1 的 10 次 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-52-1 | **TI 的段落**：(1) 規則表（表頭與五列）；(2) 計畫狀態表（不含它前面的「由 Validator 依規則結果決定，Planner 不能改寫」一句）；(3) 規則 2 的引導句「**規則 2 的油量檢查。** 不預設滿油。」；(4) 規則 2 第 1～6 項（不含第 7 項）；(5) 規則 3 的引導句；(6) PoP 的分類表；(7) 規則 3 的前四個條列（兩條關於分類本身：自訂的暫行設定、PoP 不是降雨強度與特報；兩條範圍：單向最後 20%、來回方案 A）。不納入：§4.2 開頭的現況段落、符號（`ETA_typ`、`ETA_safe`）與期限的段落、候選排序與不可行報告的段落、路況的說明段、規則 3 的其他五個條列（方案 A 的理由、危險道路的說明、預報的時段與鄉鎮、範圍內取不到預報、警特報屬 Should）。兩則「2026-11-26 的現況註記」整段括號去掉（規則 5 的列、規則 2 第 1 項），其他括號（例如規則 3 列的「2026-11-15 裁決，方案 A，見下」）是規則文字，保留 | GR-2 列舉的內容：「規則 1–5 的 PASS 與 UNKNOWN 條件、計畫狀態表、規則 2 的第 1–6 項與規則 3 的分類與範圍」；逐字轉寫以整段為單位。兩個引導句讓第 1～6 項與 PoP 表有所指；計畫狀態表前那一句描述產品的實作（Validator），對 A1、A2 不是規則。見 C-1 |
| D-52-2 | **任務的陳述**一句：「任務：依題目的路線與條件規劃一日行程。」放在最前面 | GR-2「另加一句任務的陳述（依題目的路線與條件規劃一日行程）」 |
| D-52-3 | **分隔行**是 `\n\n----- 任務說明（三組共用） -----\n\n`；`compose_system` 是三組唯一的組合方式，A3 的包裝也呼叫它 | GR-3 只要求固定且相同 |
| D-52-4 | **schema 不符也是 `invalid_output`**（與不合法的 JSON 同一子類），不是 `output_validation_error` | 產品的 LM-2 把「解析失敗或不符 JSON Schema」都記為 `invalid_output`；`output_validation_error` 在產品中是 A3 的規則 5 與 V-9 的輸出關卡（AS-4），A1、A2 沒有這個關卡。AC(6) 的「對應子類」依此讀。見 C-2 |
| D-52-5 | **語言模型只宣告 `plan` 或 `refusal`**；`no_answer_kind` 必須是 null；`question_id` 必須等於該題；四個時刻必須是 `YYYY-MM-DDTHH:MM:00+08:00` 而且是存在的日期時間（schema 之後再以 `datetime` 核對）；不符者都是 `invalid_output` | EA-1「A1、A2 的 LLM 輸出這個結構」、EA-2（`no_answer` 是 E2 的分類）、CL-E2-11 (a)、EA-1「`+08:00`，到分鐘」 |
| D-52-6 | **隱私檢查不通過是停止（`GroupStop("privacy_block")`），不是答案**；transport 不被呼叫 | GR-5 要求每一個請求送出前檢查；EA-2 的子類沒有「沒有送出」的結果；題目文字已在凍結時通過同一檢查（BK-3），所以發生時是凍結或工具的缺陷，依 RN-6 的精神停止、不產生部分結果。見 C-3 |
| D-52-7 | **檢查的對象**：system、user 文字（`text_problem`＋`serialized_problem`）、工具定義與每一個工具輸出（`outgoing_problem`＋序列化後的 `serialized_problem`）。之前的回覆中 assistant 的 content 照 API 的要求原樣送回，不再檢查 | 那是模型自己寫的內容；thinking 的 signature 是不透明的字串，檢查可能誤擋。見 C-9 |
| D-52-8 | **`run_a1`、`run_a2` 回傳不含 `group`、`status_origin` 的 13 鍵答案**，`complete_answer` 加上兩個鍵 | EA-1「不含 group、status_origin，由 Runner 加上」；CL-E2-11 的 AC(10)「加上 Runner 填入的 group、status_origin」 |
| D-52-9 | **T2、T5 的輸入**是同一組：`departure_at`、`rest_breaks`（檢查點代號與 1～600 的整數分鐘）、`refuel_checkpoint_ids`。每一個計畫加油的檢查點自動加上 Profile 的 `refuel_duration_min` 的加油停留（Planner 的 BR-5 同一做法）；同一檢查點的休息與加油停留同時出現時拒絕（契約 4 每個檢查點最多一筆休息）；休息只在 `waypoint`、`fuel_station`、`turnaround`，加油只在 `fuel_station`，兩者都不在起點與終點的位置（BR-2、QDA-34-04），每個檢查點一次；出發必須在題目的規劃日期。T5 的出發油量取自題目的 `start_fuel_pct`，模型不能改。T5 的加油站營業時間與 Evidence 取自 TL-2，Profile 的 Evidence 代號是 `EV-PROFILE`（`planner.evaluate` 的同一代號） | GR-4 只列出各工具使用的資料；本表是在其中的 HOW。出發油量是題目給定的事實 |
| D-52-10 | **時刻的寫法**：到分鐘；抵達時刻與開始營業的時刻無條件進位，結束營業的時刻與民用暮光終捨去 | EA-1 要求到分鐘；捨入一律不使計畫看起來比計算更有利。民用暮光終捨去不超過 59 秒，在 NC-3 的 60 秒之內 |
| D-52-11 | **距離**以公里、三位小數；油量用 FuelPlan 的一位小數；`reserve_l` 四捨五入到一位小數 | 避免 `has_high_precision_decimal`（5 位小數）誤擋，並且不輸出座標精度的數 |
| D-52-12 | **工具輸入不合格**時回傳 `is_error` 與固定訊息（不重複輸入）；這次仍算一次模型呼叫 | GR-1 的上限以模型呼叫計 |
| D-52-13 | **第 10 次回覆仍要求工具時，這些工具不執行**（不會再有第 11 次呼叫使用它們），trace 記為 `run: false` | AC(5)「第 11 次模型呼叫之前停止」 |
| D-52-14 | **重用產品 transport 的兩個內部函式** `_endpoint_allowed`、`_client_endpoint_ok` 與常數，A1、A3 直接用產品的 `AnthropicTransport`（其預設 factory）；A2 有自己的 `_sdk_client`（同樣只在函式內匯入 `anthropic`） | GR-4「同一組常數……端點固定為官方端點」；一份端點規則，不另寫一套。見 C-4 |
| D-52-15 | **A2 的最壞情況**＝`worst_case_usd(system, <messages、tools、tool_choice 的 JSON 文字>)`，每次呼叫以當時完整的對話計 | CL-PLN-19「送出的 JSON 文字的 UTF-8 位元組」；GR-4 的「送出前的最壞情況預估與保留」。見 C-5 |
| D-52-16 | **回覆的 content** 以 dict 原樣送回：`text`、`tool_use`、`thinking`（含 signature）、`redacted_thinking`；其他種類是 `api_error`；`end_turn`、`tool_use` 以外的停止原因（含 `pause_turn`、`stop_sequence`）是 `unexpected_stop` | Anthropic API 的工具呼叫迴圈要求原樣送回 thinking block（`claude-api` skill 的說明）；產品 LM-5 的對應 |
| D-52-17 | **讀了 `DESIGN.md` 在 `222666a` 的 §4.2**（派工的讀取清單只列 §6.3、§9） | GR-2、AC(1) 要求逐字轉寫；它是公開的設計文件，不是私有資料 |
| D-52-18 | **測試中建立 `SpendAuthorization`，只和假的 `client_factory` 一起使用**（另有假的 `anthropic` 模組與 socket 封鎖），從不使用預設 factory | §6.0 寫「測試不建立 `SpendAuthorization`、`AnthropicTransport` 或任何真實的 client」，但 AC(7)、AC(8) 要求以同一個授權物件與「腳本化的 client」證明帳本與端點；派工的讀法是「不建立能送出請求的」，與 SPEC-PLN 的 PLN-5 測試相同。見 C-7 |
| D-52-19 | **工具名稱**取 `get_route_catalog`、`compute_eta`、`get_civil_dusk`、`get_fuel_stations`、`compute_fuel`、`get_road_events`，都不是 `prompts.py` 中任何文字的子字串；A2 的 system 文字只說「這次請求所提供的工具」 | CL-E2-16 (3) 與 AC(11)：之後加入 T7、T8 只改 `tools.py` |
| D-52-20 | **出發油量在 user 文字中照值寫出**（整數或整數值的浮點數不帶小數點，其他浮點數以最短的精確寫法），不四捨五入 | 不改變題目給定的值 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_e2_groups.py`：`132 passed`（主 checkout、既有的 `.venv`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) AST 檢查把 `transport._sdk_client` 中函式內的 `import anthropic` 也算進靜態匯入（改為由 AC(9) 的測試專門核對它的位置）；(b) 「沒有配速的類別」的合成配速表違反契約 3（`n_segments` 足夠卻沒有速度；改為少於 `min_segments`）；(c) 檢查 `.env` 字樣時也掃到了說明文字（改為只看不是 docstring 的字串常數）。實作沒有因此修改。
- 一個測試在突變之前就移除：它以預設 factory 建立 `ToolTransport`（端點被拒所以不會建立 client），但派工要求不建立可以送出請求的 transport，所以拿掉，AC(8) 由假 factory 的測試涵蓋。
- **突變**（確認測試會抓到違反）：以 scratchpad 的腳本逐一在原地改掉一項，執行 `pytest -x tests/test_e2_groups.py`，之後以原內容還原（每次斷言還原後位元相同；結束時四個檔的 SHA-256 前 16 碼 `3d912899c2f4a43c`（prompts）、`02a27d304f9f0cf1`（transport）、`b47bc98a60ab4c7a`（tools）、`94255cd1ee301a6b`（groups）與突變前相同）。第一輪 43 個突變中 3 個存活（P04：schema 的時刻允許任意秒數——`groups.py` 另以正規式擋下，行為相同；G13：工具定義不檢查隱私——常數本來就通過；T03：允許起點位置的休息與加油——fixture 沒有這種站）；補上三個測試（`test_ac10_the_schema_requires_all_four_rule_keys` 的 schema 驗證、`test_gr5_tool_definitions_with_a_coordinate_are_never_sent`、`test_ac3_no_break_or_refuel_at_the_start_or_the_end_of_the_route`）後重跑這三個，**43 個全部被抓到**：

| # | 突變 | # | 突變 |
| --- | --- | --- | --- |
| P01 | TI 少一段 | G01 | A2 的上限改為 11 |
| P02 | schema 的 `rule_results` 只要求三個鍵 | G02 | 第 10 次之後還送第 11 次 |
| P03 | A2 的 system 文字寫出一個工具名稱 | G03 | API 的 `refusal` 記為 `invalid_output` |
| P04 | schema 的時刻允許任意秒數 | G04 | `max_tokens` 記為 `invalid_output` |
| P05 | schema 允許模型宣告 `model_refusal` | G05 | schema 不符時仍採用輸出 |
| X01 | A3 的包裝不加 TI | G06 | 不核對題號與時刻 |
| X02 | `tool_choice` 改為 `any` | G07 | 不核對時刻是否存在 |
| X03 | 送出 `thinking` | G08 | A1 不做隱私檢查 |
| X04 | 不理會帳本的保留結果 | G09 | 工具輸出不做隱私檢查 |
| X05 | 不檢查 `ANTHROPIC_BASE_URL` | G10 | `api_error` 變成答案而不是停止 |
| X06 | `max_tokens` 改為 8192 | G11 | `is_error` 一律送 false |
| X07 | 最壞情況不計對話與工具 | G12 | 不原樣送回 assistant 的 content |
| X08 | 模組層級匯入 `anthropic` | G13 | 工具定義不做隱私檢查 |
| X09 | A2 使用另一個帳本 | G14 | transport 回傳其他型別時不停止 |
| X10 | `max_tokens` 停止不對應 `truncated` | T01 | T1 輸出路段終點的緯度 |
| X11 | 送回的 thinking 少了 signature | T02 | 不加加油停留 |
| | | T03 | 允許起點與終點位置的休息與加油 |
| | | T04 | 不檢查出發日期 |
| | | T05 | 錯誤訊息重複輸入 |
| | | T06 | 多一個工具定義 |
| | | T07 | 抵達時刻捨去而不是進位 |
| | | T08 | `tools.py` 匯入 `validator` |
| | | T09 | 出發油量取自模型的輸入 |
| | | T10 | 同一檢查點允許休息與加油停留 |
| | | T11 | 沒有輸入的工具接受任意輸入 |
| | | T12 | 民用暮光終被改寫 |

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（實作 commit 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增四個 `.py`，它們屬 EF-6 的範圍，不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；工作目錄的程式與測試等於實作 commit（另一個 Executor 的檔案在當時都已 commit）。
- 結果：**`12304 passed`**，exit 0（第 11 節）。E2-5 的新測試也在其中，全部通過。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- `git diff --name-only 888654e cf9b48e`：實作 commit 的檔案只有 `experiments/e2/groups.py`、`prompts.py`、`tools.py`、`transport.py`、`tests/test_e2_groups.py`，都在 §6.0「可以新增或修改」的位置；本 worklog 在之後的 record-only commit。
- 不得修改的位置（`src`、`app`、`experiments/e1_lite`、`experiments/freeze`、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude`）：`git diff --stat HEAD -- <這些路徑>` 為空。E2-2～E2-5 的檔與測試沒有變更（`git status --short` 只有本 Ticket 的新檔與不 stage 的 zip）。
- 換行：commit 中是 LF。

### 8.5 E-6：H-1、H-2、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-1（付費 API 的呼叫點、端點、額度）**
- 本 Ticket 沒有發出任何 API 呼叫，沒有支出；沒有讀 `.env`，沒有設定或印出 `ANTHROPIC_API_KEY`（測試中只為了證明 trace 不含金鑰，以 `monkeypatch` 設了一個合成的 `sk-ant-` 字串，測試結束即還原）。
- 新的呼叫點只有 `ToolTransport.send_turn`；它沒有 `SpendAuthorization` 就不能建立（TypeError），授權物件只由 Runner 依 RN-7 建立（E2-7）。
- 額度：每次呼叫之前以完整的對話與工具定義估計最壞情況並在帳本的鎖下保留；不夠時 `budget`，不送出（AC(7)、X04、X07）；三組共用 `ledger_for` 的同一個帳本（X09）；每一條路徑都結束保留（`in_flight = 0`）。
- 端點：固定為 `https://api.anthropic.com`，`ANTHROPIC_BASE_URL` 在建立 client 之前與每次呼叫之前核對，client 的 `base_url` 建立後再核對；`max_retries = 0`，沒有 fallback、沒有重試（AC(8)、X05）。
- 以失敗面檢查：(a) API 錯誤、無法讀的回應、模型不符、其他停止原因都停止而不是變成答案（G10、G14）；(b) 第 11 次呼叫不會發生（G01、G02）；(c) 預設 factory 只在函式內匯入 `anthropic`（X08）。
- 未驗證：最壞情況的 256 token 保留是否涵蓋 API 為工具定義加上的輸入（NOT VERIFIED，C-5）；真實的 SDK 回應物件與本模組的 content 轉換是否一致（Pilot BLOCKED）。

**H-2（送給語言模型的內容與工具輸出）**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 每一個請求送出前：system、user 文字、工具定義、每一個工具輸出都以 `planner.llm.privacy` 檢查，不通過時停止、不送出（GR-5 的測試；G08、G09、G13）。
- 工具輸出：12 題 × 10 種呼叫的輸出沒有座標值、座標類的鍵、折線、檔名、路徑、行程代號，日期只有題目的規劃日期（AC(3)；T01）。路線目錄的路段終點、站的位置與配速表的表頭（含行程代號）只在記憶體中讀取，不進入輸出。
- 這些檢查是樣式比對：不宣稱通過的文字沒有私人地點（`planner.llm.privacy` 的限制原樣適用）。之前回覆的 assistant content 不再檢查（D-52-7、C-9）。
- 測試中的座標都是 E2-2 fixture 中 0°N 0°E 附近的合成值。

**H-3（E2 的提示與設定）**
- TI 逐字取自 `222666a` 的 §4.2，以固定的期望文字與 `git show` 兩種方式核對（AC(1)；P01）；三組的 system 以同一分隔行接上 TI（X01）。
- 設定：`model`、`effort`、`max_tokens` 等於 `manifest.SETTINGS` 與產品常數；A2 的上限等於 `SETTINGS["a2_max_model_calls"]`（AC(4)；X02、X03、X06、G01）。
- 結果的陳述：程式說明、測試與本 worklog 沒有任何 E2 的結果；以腳本化回應得到的答案只證明程式的行為。10 次的上限寫明是 MVP 的設定、沒有驗證。
- 凍結紀律：`prompts.py` 不含工具名稱，之後的 T7、T8 只改 `tools.py`（AC(11)；P03、T06）。

### 8.6 E-7：用語

四個模組、測試檔與本 worklog：沒有把保守估計稱為 P90 或任何百分位數（`prompts.py` 中的「P90」只出現在「不得把保守估計稱為 P90 或任何百分位數」的禁止句）；沒有把降雨機率 ≥ 70% 寫成官方警特報（TI 中的相關句子是 `DESIGN.md` 的原文，皆為否定）；沒有與 Google Maps 或一般導航比較；GR-1 的 10 次寫明是 MVP 的設定、沒有驗證；合成資料的數字沒有寫成 E2 的結果。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：沒有新增 fixture 檔。測試讀取 E2-2 的 `tests/fixtures/e2/`（`E2-BANK-v1.json` 的 12 題、`E2-PROFILE-v1.json`、兩份路線目錄、六份凍結資料檔；虛構的名稱如「合成加油站甲」，0°N 0°E 附近的座標），唯讀。研究用配速表是測試檔中的常值（`research-90`、虛構的行程代號 `T901`、`T902`，三個類別的速度 60／45／30 km/h），只用來證明工具不洩漏表頭。語言模型的回應是測試檔中手寫的 JSON 與腳本化的 `ToolTurn`／假 SDK 物件。沒有 `trip_id`、真實的軌跡、騎乘時間、預報或地名。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**：autouse fixture 使 socket 連線失敗、以計數的假模組取代 `anthropic`（每個測試之後計數為 0）；`SpendAuthorization` 只和假的 `client_factory` 一起建立（D-52-18）；子程序只做 `-I` 的全新匯入。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（只匯入本 Ticket 的模組與 `oracle.py`、`manifest.py` 的公開常數與函式，在測試中）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-1、H-2、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7（與 E2-8）結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **TI 的段落邊界**（D-52-1）：GR-2 列出要轉寫的內容，但沒有逐段指明；本 Ticket 納入規則 2、3 的引導句與規則 3 的兩條分類說明，不納入計畫狀態表前的「由 Validator 決定」一句與符號、期限的段落。TI 會在第一階段凍結（CL-E2-16 (2)），之後不能改；若 DA 要不同的邊界，須在 12/5 之前 | Reviewer；必要時 **Design Authority** |
| C-2 | **schema 不符的子類是 `invalid_output`**（D-52-4），與產品 LM-2 一致；若 DA 的意思是 `output_validation_error`，只需改 `groups.py` 的一處對應 | Reviewer；必要時 Design Authority |
| C-3 | **`privacy_block` 是停止的原因**（D-52-6），RN-6 的清單沒有列它；E2-7 的 Runner 處理 `GroupStop` 時要包含它 | Reviewer；E2-7 的 Executor（資訊） |
| C-4 | **使用產品 transport 的兩個底線函式**（D-52-14）：它們在 `src/` 中，改變時 EF-6 也改變，但不是公開函式 | Reviewer |
| C-5 | **最壞情況的保留未涵蓋 API 為工具定義加上的輸入**的證據（NOT VERIFIED）：位元組數通常遠大於 token 數，而且實際花費超過預估時帳本停止（CL-PLN-19 第 2 點）；Pilot 時應核對 | acceptor（Pilot，W-E2-PILOT）；資訊 |
| C-6 | **工具的介面與行為**（D-52-9～D-52-13）沒有以真實模型試過；Pilot 只作 smoke test 與成本估算（CL-E2-15 (2)），提示不能在第一階段之後調整 | acceptor（Pilot）；資訊 |
| C-7 | **§6.0 的字面與 AC(7)、AC(8)**：§6.0 寫測試不建立 `SpendAuthorization`，AC(7)、AC(8) 又要求以授權物件與腳本化的 client 證明；本 Ticket 依派工的讀法（不建立能送出請求的物件）處理（D-52-18） | Reviewer（資訊） |
| C-8 | **Issue #52 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、§6.6、第 14 節與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-9 | **之前回覆的 assistant content 不再做隱私檢查**（D-52-7） | Reviewer |
| C-10 | **`prompts.py` 屬第一階段凍結的提示與設定**（CL-E2-15 (2)、CL-E2-16 (2)）：Reviewer 的修正若改它，必須在 12/5 之前；之後位元不變 | Orchestrator（資訊） |
| C-11 | **給 E2-7**：Runner 以 `complete_answer` 加上 `group`、`status_origin`；以 `tools.tl_inputs` 與 `Toolbox` 建立 A2 的工具（A3 的 TL-1～TL-3 可用同一轉換）；`GroupStop` 依 RN-6 停止；`GroupResult.trace` 是 RN-8 留存的內容（請求、回應、工具呼叫與輸出），帳本的花費由 transport 的 `usage()` 取得；`SpendAuthorization` 依 RN-7 建立，三組的 transport 以 `a1_transport`、`a2_transport`、`a3_transport` 用同一個物件建立 | E2-7 的 Executor（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-7、E2-8、SPEC-E2 的 SIA 與 phase acceptance；T7、T8 與 A3 的規則 3 提供者（D-9 項目）；Pilot 與正式 E2 仍 BLOCKED／NOT RUN | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `cf9b48e`；SHA-256 是 `git show cf9b48e:<path> | sha256sum`，LF，`git ls-files --eol` 都是 `i/lf`）：
  - `experiments/e2/prompts.py`：`3d912899c2f4a43cf1d296fa4d482d7dbb37e43fb271c93a80f25e19ef230d01`
  - `experiments/e2/transport.py`：`02a27d304f9f0cf13dae1723316229a2cb85bd0c10703685905c309b5f5213d9`
  - `experiments/e2/tools.py`：`b47bc98a60ab4c7a9ef5bb548142a134101334200e97b2b7438b225b15b76bab`
  - `experiments/e2/groups.py`：`94255cd1ee301a6bed0a626260e27dd69239d4f21a948f726e0407460b60b1be`
  - `tests/test_e2_groups.py`：`40b4d6f18a96329b8793898e1a7484812cb98db5833ce09d7751bed610dd6e82`
- 新增：本 worklog `docs/governance/records/worklog/issue-52.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`cf9b48e`。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只以明確路徑 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、E2-5 的檔或任何 `.env`、GPX、`data/` 的檔案。
- 主 checkout 的完整 pytest（E-1）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，2026-11-27 20:26:22 開始、20:35:25 結束，當時 HEAD 是 `746d7ab`（`cf9b48e` 之後只有 record-only 的 commit；`git diff --quiet cf9b48e -- experiments tests src` 沒有差異）：**`12304 passed in 540.90s (0:09:00)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。另有一次較早的完整執行（實作 commit 之前，當時測試檔還多一個之後移除的測試，第 8.1 節）：`12305 passed in 548.64s`，exit 0。

## 12. 沒有做的事

- 沒有修改 `bank.py`、`oracle.py`、`manifest.py`、`freeze_e2.py`、`ANALYSIS_PLAN.md`、E2-5 的 `metrics.py`、`report.py` 與它們的測試、fixture，也沒有修改其他既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有發出任何 API 呼叫或網路請求；沒有支出；沒有建立能送出請求的 `SpendAuthorization` 或 client；沒有讀 `.env`。
- 沒有實作 T7、T8、A3 的執行、Runner 與留存檔的寫出；沒有以真實資料執行任何程式。
- 沒有修改 GitHub Issue #52，也沒有讀取它；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Correction cycle 2（CL-E2-19、CL-E2-20）

### 13.1 依據與範圍

- **指示**：Orchestrator 的 correction cycle 2 派工（HEAD `d18360b`，run record 事件 80～83）。
- **R1**：`docs/governance/records/audit/issue-52-c1-r1.md`（agy `gemini-4-neon-medium`；`git show ffbb3d8:<path> | sha256sum` → `dcdd9a81ec38eef4e56998ce87ba7abf9b97920024c4084b7a80bdd4f6a562da`）：PASS，0 blocking；routing signal RS-52-01（本 worklog 的 C-1，TI 的段落邊界）與 Low R1-52-02（`A2_SYSTEM` 列舉資料種類）；Low R1-52-01（T3 民用暮光終捨去沒有次分鐘的測試案例）依派工**延後，本次不處理**。
- **DA 的裁決**：SPEC-E2 第 14 節的 **CL-E2-19**、**CL-E2-20**（commit `e2c4e2f`；`derivation-spec-e2.md` 於 `ffbb3d8` 的 SHA-256 `79e6b06b60bcfd16797250305bfcc731a1b83f3bd0c28f577970e0d0110d7bd8`），全文讀過：
  - CL-E2-19：TI ＝任務的一句＋ `222666a` §4.2 的 **8 段**；cycle 1 的 7 段＝②～⑧，在契約內；**在最前面加上 ①「符號：」一段（全文、逐字）**；只去掉兩則現況註記（① 本身沒有現況註記）；不納入的段落與理由列在 (2)。E2-6 AC(1) 的「對應段落」讀作這 8 段。
  - CL-E2-20：`A2_SYSTEM` 的「這一組可以呼叫這次請求所提供的工具，取得路線、時間、日照、加油站、油量與路況的資料與計算結果。」改為「這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。」，其他文字不變；E2-6 AC(11) 增加「`A2_SYSTEM` 不列舉工具所提供的資料種類」。
- 兩條都沒有需要猜測的地方：① 的範圍是 `222666a` 的 `DESIGN.md` 第 288 行整行（前後各一個空行），位置與文字都由 CL-E2-19 指定；CL-E2-20 給出逐字的新句。
- **範圍**：只修改 `experiments/e2/prompts.py`、`tests/test_e2_groups.py` 與本 worklog；`tools.py`、`groups.py`、`transport.py` 與其他檔案不變；§6.0 的禁令原樣適用。

### 13.2 修正

| # | 檔 | 修正 |
| --- | --- | --- |
| K-1 | `prompts.py` | `TI_SEGMENTS` 的第一項加上 ①（以 `git show 222666a:DESIGN.md` 的第 288 行以程式取出、確認它以「符號：」開頭、前後是空行、沒有現況註記，再以 `repr` 寫入，不手打）；TI 因此是任務的一句＋8 段；模組說明與 `TI_SEGMENTS` 的說明改為 8 段（CL-E2-19） |
| K-2 | `prompts.py` | `A2_SYSTEM` 的一句改為 CL-E2-20 的逐字新句；模組說明與 `A2_SYSTEM` 的說明加上「不列舉工具所提供的資料種類」 |
| K-3 | `tests/test_e2_groups.py` | `EXPECTED_TI`（測試檔中另打的期望文字）加上 ①；`test_ac1_each_ti_passage_…` 改為核對 8 段、① 的全文與位置（任務的一句之後、規則表之前）、8 段依原文的順序、規則表與第 1～6 項的索引，並逐一核對 CL-E2-19 (2) 不納入的 11 個段落確實在 §4.2 中、不在 TI 中 |
| K-4 | `tests/test_e2_groups.py` | 新增 `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`：新句恰出現一次、舊句不出現；A1、A2 的 system 文字中同時有「工具」與「取得」的句子不含「、」、「與路況」、「天氣」；`A2_SYSTEM` 的第一段等於 CL-E2-20 之後的全文（其他文字不變） |

`prompts.py`：+12／−7 行（`ffbb3d8` 對 `d18360b`：兩檔 +49／−13）。

### 13.3 AC 表的更新

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) CL-E2-19 | TI 與 `222666a` §4.2 的 8 段逐字相同（去掉兩則現況註記），以固定的期望文字比較；① 在最前面；不含不納入的段落 | `test_ac1_ti_equals_the_fixed_expected_text`；`test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes`；其餘 AC(1) 的測試不變（`test_ac1_ti_holds_no_question_information_and_no_tool_value`、`test_ac1_the_three_groups_have_ti_at_the_same_place_after_the_same_separator`） | PASS |
| (11) CL-E2-20 | `A2_SYSTEM` 不列舉工具所提供的資料種類 | `test_ac11_cl_e2_20_a2_system_does_not_list_the_kinds_of_data_the_tools_give`；既有的三個 AC(11) 測試照常 | PASS |

其他 AC 的測試與判定不變（第 5 節）。`tests/test_e2_groups.py`：59 個測試函式，collect 為 **133 個測試**，全部通過。

### 13.4 Self-verification

- **新文字檢查的突變**（scratchpad 的腳本，逐一在原地改 `prompts.py`，執行 `pytest -x tests/test_e2_groups.py`，再以原內容還原並斷言位元相同；結束時 `prompts.py` 的 SHA-256 `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`，與突變前相同）：**8 個全部被抓到**——N1 TI 不含 ①；N2 ① 放到規則表之後；N3 ① 少了「（定義見 §6.1）」；N4 加入不納入的「期限：」段；N5 `A2_SYSTEM` 改回列舉資料種類的舊句；N6 改為「取得路線與天氣的資料……」；N7 改為「取得路線、時間等規劃所需的……」；N8 新句少了「與計算結果」。（腳本的第一次執行有 N1、N2 因腳本中的跳脫字元沒有套用，改為 raw string 後重跑，三個都被抓到。）
- **沒有 `anthropic` 匯入、沒有網路**：AC(9) 的測試照常通過（`-I` 子程序全新匯入四個模組沒有 `anthropic` 與 HTTP client；唯一的 `import anthropic` 在 `transport._sdk_client`；autouse 的 socket 封鎖與計數的假 `anthropic`，計數為 0）。本次只改文字常數與測試。沒有 API 呼叫，沒有支出。
- **AC(1)、AC(9)、AC(11) 的測試**：`-k "ac9 or ac1 or ac11"` → 65 passed。
- **FM-6**：`code_fingerprint` 與 `FM-20261120-01` 的 `code.files` 完全相同（16 個檔）；`E1-AP-v1` 的雜湊相同；清單的規則 T 雜湊 `5fe7160c…829c`；`manifest_violations` 為 `[]`。不觸及。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- **範圍**：`git diff --name-only d18360b ffbb3d8` → `experiments/e2/prompts.py`、`tests/test_e2_groups.py`；`git ls-files --eol` 兩檔都是 `i/lf`。commit 以 `git commit --only -- <兩個路徑>` 建立，沒有帶入另一個 Executor（E2-8）未 commit 的 `issue-54.md` 或未追蹤的 zip。
- **E-1 完整 pytest**（主 checkout，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，HEAD `ffbb3d8`）：2026-11-27 23:55:34 開始、2026-11-28 00:05:43 結束：**`12528 passed in 607.30s (0:10:07)`**，exit 0；摘要行只有 passed（沒有 failed、error、skipped 或 xfailed）。執行期間其他 Executor 加了 record-only 的 commit；之後核對 `git diff --quiet ffbb3d8 -- experiments tests src` 沒有差異。總數比 cycle 1 多，是 E2-8 等其他 Ticket 的新測試，全部通過。
- **E-7**：① 含「P90」，它是 `DESIGN.md` 的原句「`ETA_safe` 取代 Proposal 的 P90 抵達時刻，它是保守估計，不是分位數」，說明保守估計不是分位數，符合用語規則（`test_e7_the_module_texts_follow_the_wording_rules` 通過）。

### 13.5 Binding、commit

- Executor：同一 agentId `a8dda8baf88c91470`（續派，`gov-executor`）；自我觀測在本段寫入時 {(`claude-opus-5-5`, `high`): 181 則}。沒有派工 bounded assignment 或其他 subagent；沒有 escalation 或替代。
- Commit（本機，SA-1；不 push）：correction `ffbb3d8`（受審 subject）；本 worklog 的更新在之後的 record-only commit（hash 由 return 記錄）。
- `ffbb3d8` 中的 SHA-256（`git show ffbb3d8:<path> | sha256sum`）：`experiments/e2/prompts.py` `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`；`tests/test_e2_groups.py` `b85712a75bc52555f4f308f43c8b2314bd4ccd3e1495dbbaf67a37ccd4704705`。其他三個模組與 `cf9b48e` 相同。

### 13.6 Concerns 的現況

| # | 現況 |
| --- | --- |
| C-1 | **已由 DA 處置**（CL-E2-19）：段落邊界寫定為 8 段，cycle 1 的 7 段在契約內，加上 ① |
| R1-52-02 | **已由 DA 處置並修正**（CL-E2-20、K-2） |
| R1-52-01 | **延後**（派工指示，本次不處理）：T3 民用暮光終的捨去缺少次分鐘的測試案例；實作沒有改變 |
| C-10 | `prompts.py` 在 12/5 第一階段凍結；本次修正後的 SHA-256 是 `d0224234…5c7c`，之後位元不得改變 |
| C-2～C-9、C-11 | 不變（第 10 節） |

## 14. 結案（P8）

依 Orchestrator 的 P8 指示（HEAD `e925c76`）寫入；record-only，只修改本 worklog。

### 14.1 Audit 的結果

| 回合 | 紀錄 | Reviewer | Subject | 結果 |
| --- | --- | --- | --- | --- |
| R1（cycle 1） | `docs/governance/records/audit/issue-52-c1-r1.md`（`git show e925c76:<path> \| sha256sum` → `dcdd9a81ec38eef4e56998ce87ba7abf9b97920024c4084b7a80bdd4f6a562da`） | agy `gemini-4-neon-medium`（`primary_reviewer`） | `cf9b48e` | **PASS**，0 blocking；routing signal RS-52-01（C-1）、Low R1-52-01（T3 民用暮光終次分鐘捨去的測試缺口）、Low R1-52-02（`A2_SYSTEM` 列舉資料種類） |
| R2（cycle 2，closure review） | `docs/governance/records/audit/issue-52-c2-r2.md`（commit `e925c76`；SHA-256 `27ab88ef16fcc5c4623bce923523dd2afc883f7b59be40028e1f42c1059c6749`） | agy `gemini-4-neon-medium`（`primary_reviewer`；worktree `ag52r2`，detached HEAD `7ffcaf3`） | **`ffbb3d8`** | **PASS**：RS-52-01（CL-E2-19）、R1-52-02（CL-E2-20）、AC(1)、AC(11) 已解決；0 blocking、0 新的 non-blocking；R1-52-01 維持延後；指定測試 `tests/test_e2_groups.py` 兩次 `133 passed`；Reviewer 自己的突變 10 個全部 KILLED。Reviewer 沒有執行完整 pytest；派工者在全新 worktree（`7ffcaf3`）的完整執行結果由 Orchestrator 記入 run record |

- **最後的 audit subject：`ffbb3d8`**。`ffbb3d8` 之後到 `e925c76`，`experiments/`、`src/`、`tests/` 沒有變更（`git diff --quiet ffbb3d8 e925c76 -- experiments src tests`），之後的 commit 都是 record-only。
- Executor 自己在主 checkout 對 `ffbb3d8` 的完整 pytest：`12528 passed`（第 13.4 節）。
- Binding：R2 的 agy binding 由派工者核對並記入 run record（R2 紀錄 §1 (b) 不自行宣稱 model diversity）；本 Executor 不代寫、不改寫 Reviewer 的紀錄。

### 14.2 Design Authority 的紀錄

- CL-E2-11（`decision-20261127-issue50-rs-qda.md`）：E2-6 AC(10)。
- CL-E2-16（SPEC-E2 第 14 節，`7e96ab7`）：E2-6 AC(11)。
- CL-E2-19、CL-E2-20（SPEC-E2 第 14 節，`e2c4e2f`）：RS-52-01 與 R1-52-02 的裁決，cycle 2 的修正依據。

### 14.3 實作的歷程

| Commit | 內容 |
| --- | --- |
| `cf9b48e` | cycle 1：四個模組與 `tests/test_e2_groups.py`（R1 的 subject） |
| `0fbcbf5` | cycle 1 的 worklog（record-only） |
| `ffbb3d8` | cycle 2：`prompts.py` 的 TI 加上「符號：」段（8 段）、`A2_SYSTEM` 改一句；測試的更新（R2 的 subject，最後的 audit subject） |
| `12402d7` | cycle 2 的 worklog（record-only） |
| 本 commit | 結案段（record-only） |

### 14.4 Concerns 的最後狀態

| # | 事項 | 最後狀態 |
| --- | --- | --- |
| C-1 | TI 的段落邊界 | **已解決**：DA 以 CL-E2-19 寫定 8 段，cycle 2（`ffbb3d8`）加上「符號：」段；R2 確認 RS-52-01 已解決 |
| C-2 | schema 不符是 `invalid_output` | **在契約內**（R1：與產品 LM-2 一致）；不變 |
| C-3 | `privacy_block` 是停止的原因，RN-6 的清單沒有列它 | **在契約內，交接 E2-7**（R1）：Runner 處理 `GroupStop` 時必須包含 `privacy_block`（第 14.5 節） |
| C-4 | 重用產品 transport 的兩個底線函式 | **在契約內**（R1）；不變 |
| C-5 | 最壞情況的保留是否涵蓋 API 為工具定義加上的輸入 | **NOT VERIFIED**，required authority = acceptor（R1）：Pilot（W-E2-PILOT）時核對；實際花費超過預估時帳本停止 |
| C-6 | 工具與提示沒有以真實模型試過 | **NOT VERIFIED**，required authority = acceptor（R1）：§6.6 的排除項目，Pilot BLOCKED |
| C-7 | §6.0 的字面與 AC(7)、AC(8) 的 `SpendAuthorization` | **在契約內**（R1）；不變 |
| C-8 | Issue #52 的內文沒有讀回 | **在契約內**（R1：派工 pack 的內文雜湊與 run record 一致）；不變 |
| C-9 | 之前回覆的 assistant content 不再做隱私檢查 | **在契約內**（R1）；不變 |
| C-10 | `prompts.py` 屬第一階段凍結 | **仍有效**（第 14.6 節） |
| C-11 | 給 E2-7 的介面 | **交接 E2-7**（第 14.5 節） |
| R1-52-01 | T3 民用暮光終次分鐘捨去沒有測試案例 | **延後**（Orchestrator 的指示；R2 確認維持延後）；`tools.py` 自 `cf9b48e` 起沒有修改，實作的捨去行為（`_floor_minute`）不變 |
| R1-52-02 | `A2_SYSTEM` 列舉資料種類 | **已解決**：CL-E2-20，`ffbb3d8`；R2 確認 |

### 14.5 交接給 E2-7 的 tracked items

- **C-3（`privacy_block`）**：`groups.GroupStop.reason` 可以是 `privacy_block`（送出前的隱私檢查不通過，什麼都沒有送出）。Runner 依 RN-6 把它當成停止：該題不完成、不重試、不記為任何一組的答案，停止的原因如實寫出。
- **C-11（介面）**：
  - `run_a1`、`run_a2` 回傳 `GroupResult(answer, trace, model_calls)`；`answer` 是 13 鍵，Runner 以 `groups.complete_answer(answer, group)` 加上 `group`、`status_origin` 成為 EA-1 的 15 鍵（E2-7 AC(12) 以 `oracle.ea1_violations` 核對）。
  - A2 的工具：以 `tools.tl_inputs(bundle)` 把凍結資料檔轉成 TL-1～TL-3，與題目、凍結路線目錄、Profile、研究用配速表一起建立 `tools.Toolbox`；A3 的 `PlanContext` 可以用同一個轉換。
  - `GroupStop` 的原因是 `STOP_REASONS`（`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`、`budget`、`privacy_block`），全部依 RN-6 停止。
  - `GroupResult.trace` 是 RN-8 留存的內容（每次呼叫的請求、回應、工具呼叫與輸出；不含金鑰、header 或環境變數）；帳本的花費估計由 transport 的 `usage()` 取得。
  - `SpendAuthorization` 依 RN-7 只由 `--cap-usd` 與 `--authorization-ref` 建立；三組的 transport 以 `transport.a1_transport`、`a2_transport`、`a3_transport` 用同一個授權物件建立，共用一個帳本。

### 14.6 第一階段凍結（CL-E2-15 (2)、CL-E2-16 (2)）

`experiments/e2/prompts.py` 必須維持 `ffbb3d8` 的位元內容，SHA-256 **`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`**（`git show e925c76:experiments/e2/prompts.py | sha256sum` 相同），直到 12/5 的第一階段凍結，之後也不得改變（D-9 項目也不例外；T7、T8 只以 `tools.py` 的工具定義加入）。

### 14.7 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

T7、T8 與 A3 的規則 3／天氣提供者（D-9 項目）；E2-7 的 Runner 與端到端整合；Pilot（W-E2-PILOT）與正式 E2（W-E2-RUN）：NOT RUN。本 Ticket 沒有任何 API 呼叫與支出，沒有任何 E2 的結果。

### 14.8 Binding 與紀錄

- Executor：agentId `a8dda8baf88c91470`（`gov-executor`，續派），寫本段時自我觀測 {(`claude-opus-5-5`, `high`): 189 則}。沒有派工 bounded assignment 或其他 subagent；沒有 escalation 或替代。
- 本段只修改本 worklog；沒有修改 audit record、run record、程式或其他檔案；以 `git commit --only` 只 commit 本檔；沒有 stage `docs/review/ui-delta-review-20261120.zip`；不 push。
