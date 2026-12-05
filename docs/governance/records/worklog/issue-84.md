# Worklog — Issue #84（CONF-3）：依路線的工具綁定與 `EV-ROUTE` 的出處（`planner/types.py`、`run.py`、`assemble.py`、`product/route_tools.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-3（GitHub Issue #84），SPEC-CONF v1 §6.3，cycle 1（fresh dispatch） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 354 是本次派工；同一 checkout 中有其他 session。本 Executor 沒有修改或 stage 這份 run record，也沒有碰 `worklog/issue-89.md`） |
| 高風險類別 | **H-4**、**H-3**（SPEC-CONF §6.3 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | **DONE_WITH_CONCERNS**：self-verification 完成。完整 pytest 有一個既有 KB 測試失敗，原因是契約內部衝突（**C-1，BLOCKED，required authority = Design Authority**，第 10 節）；AC(1) 的「既有測試不變而通過」因此不成立。其他 AC 都是 PASS，等 DA 對 C-1 的裁決與 R1（第 9 節） |
| 起點 | branch `oc1-run7-e2`，派工的基線 `d04e9aa`；工作期間其他 session 加了 `d86a494`、`d692b14`、`ad8c104`、`e60e5ad`、`4353884`、`7270d48`、`bc1d00a`、`a0aa6c3`（只改 run record、`worklog/issue-89.md`、SPEC-ING 的 audit record 與 phase acceptance decision；`src/`、`tests/` 沒有變更）。實作 commit 的 parent 是 `a0aa6c3`。工作樹中 `app/mtc_app/results.py`、`texts.py` 的修改屬於其他 session（CONF-4），本 Executor 沒有修改或 stage |
| 受審 subject | 實作 commit **`a69a786`**（`a69a7867219782be45c98b0d5d091ecb690c17d5`；第 3 節的七個檔）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

Formal：DA 已在 SPEC-CONF §6.3 標示 H-4、H-3，依 §4 第 3 項不自行降級。以最終 diff 重新判定，結果相同。

| 類別 | 判定 | 依據與處理 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 沒有讀金鑰、環境變數或 `.env`；沒有 client 或付費呼叫。`route_tools.py` 不讀環境變數（AST 名稱檢查與執行中的 `os.environ`／`getenv` 守衛，AC(6)） |
| H-2 私有騎乘資料與位置 | **不涉及**（新的資料流沒有私有資料） | 規則輸入來自設定檔指名的檔；錯誤訊息固定，不含座標、鄉鎮名稱、代號、`route_id` 或路徑（`test_a_failure_inside_is_a_fixed_error_of_the_same_builtin_kind[28]`、`test_a_towns_error_with_the_route_id_is_not_passed_on`）；`RouteTools`、`ProductRouteTools` 的 `repr` 只有各欄位自己的摘要。測試資料全部合成 |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示，3.3 第 4 項：資料來源的宣稱） | `EV-ROUTE`（`routing`）的 `source` 改為 DD-CONF-13 (1) 的逐字字串，目標 GPX 不變；`EV-AREA` 的 `source` 是 DD-CONF-11 (5) 的逐字字串。路況事件的 `EV-ROAD` 保持 `simulated`（模擬資料不稱為真實）。E1／E2 的凍結檔、兩個 `prompts.py`、`experiments/` 不變（第 8.5 節） |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示，3.4 第 1、3 項） | (a) 綁定之後重新核對 CL-PLN-16 與 TL-5（M2 被殺死）；(b) `route_tools` 的任何錯誤都是固定訊息的例外，不變成 `routing_unavailable` 或 UNKNOWN（M3）；(c) 元件不就緒或配速表在核對後改變 → 例外，不以預設值規劃（M17、M18）；(d) 沒有情境檔 → 規則 4 UNKNOWN、計畫不是 `FEASIBLE`；預報不涵蓋、對不到鄉鎮、跨縣市 → 規則 3 UNKNOWN，不補值；(e) 佔位的規則 3 一被呼叫就丟出例外，綁定之後從未被呼叫 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1（含 §16 CL-CONF-1～5）→ Issue #84。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md` | `a8dba8c405f320a5ed25c19829d468a5a96440616faf25575be79f558ea275e9`（`fdf85a0`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #84（CONF-3） | 以 `gh issue view 84` 讀取；body 的 UTF-8 SHA-256 是 `6475fd46b0510a213e86def638f9da4e6c4ade5d4d2014d5f7cc290087bea4b8`，**等於派工所記的值** |

適用於 CONF-3 的契約內容：SPEC-CONF DD-CONF-10、DD-CONF-11、DD-CONF-13 (1)、(3)；§6.0 的共通規則；§6.3 的範圍、檔、AC(1)～(7)、H-4／H-3；§10；§16 的 CL-CONF-1～5（CL-CONF-3：沿用的 fixture 寫明於 D-6）。

**派工的追加限制**：只修改 `planner/types.py`、`run.py`、`assemble.py`，新增 `product/route_tools.py`、`tests/test_planner_route_tools.py`、`tests/test_product_route_tools.py`；斷言 `EV-ROUTE` `source` 字串的既有測試只改那些斷言（第 5 節末逐一列出）；FM-6、`experiments/`、兩個 `prompts.py`、`planner/llm/*`、`routing/`、`routes/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`app/`、其他 `product/` 檔不改；不讀 `data/`、`.env`；不從 repo 根目錄搜尋；不執行 `experiments/`；突變只在 repo 外的副本；`git commit --only`；不 push、不 amend。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），由 Run 7 的 Orchestrator（主 session）以 subagent 派工（事件 354），fresh、cycle 1。
- Binding：本 session 的系統資訊是 `claude-opus-5-5`；effort 由 definition 的 frontmatter 決定。**本 Executor 沒有讀自己的 transcript 作自我觀測**；Bindings 第 3.6 節的正式核對由派工者在採用本 return 之前進行。工作中途 context 被壓縮一次，之後依壓縮摘要與檔案的實際內容續作（相關檔都重新讀過）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。
- 工具：Bash 工具在這個 session 一律拒絕執行（環境的命令列長度限制），所有命令以 PowerShell 工具執行（`PYTHONUTF8=1`）。

## 3. 範圍與排除

| 檔 | 變更 | 內容 |
| --- | --- | --- |
| `src/moto_copilot/planner/types.py` | 修改 | `RouteTools(dusk, stations, road_events, rule3)`（DD-CONF-10 (1)）：frozen、slots；每欄必須恰好是 TL 型別，否則 `TypeError("RouteTools.<欄> must be a <型別>")`；`repr` 只有各欄位自己的摘要 |
| `src/moto_copilot/planner/run.py` | 修改 | `PlanContext.route_tools`（最後一欄，預設 None；非 None 時必須 callable）；`_bind_route_tools`；`_plan` 在 `_resolve` 之後、`prepare_route` 之前綁定（DD-CONF-10 (2)～(4)）；模組說明 |
| `src/moto_copilot/planner/assemble.py` | 修改 | `_SOURCE_ROUTING`：`routing` 路線的 `EV-ROUTE` `source` 是「路線引擎 {engine_name}（地圖資料 © OpenStreetMap 貢獻者，ODbL）」（DD-CONF-13 (1)）；AS-6 說明 |
| `src/moto_copilot/product/route_tools.py` | 新 | `ProductRouteTools(components)`、`placeholder_tools()`、`AREA_SOURCE`、`ROUTE_TOOLS_FAILED`、`PLACEHOLDER_RULE3`、`PLACEHOLDER_STATIONS_VERSION`（DD-CONF-11） |
| `tests/test_planner_route_tools.py` | 新 | AC(1)、(2)、(3)、(5)、(6) 的 planner 部分；`RouteTools`、`PlanContext.route_tools` |
| `tests/test_product_route_tools.py` | 新 | AC(4)、(6) 的 `route_tools.py` 部分；佔位；錯誤 |
| `tests/test_integration_pln.py` | 只改一個斷言 | 第 5 節末 |

**沒有修改**：派工列出的全部禁止範圍；`product/` 的其他檔；`tests/product_synthetic.py`、`tests/test_routing_engine.py` 等既有合成產生器（只匯入）；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、run record、GitHub Issue。

**排除**（§6.3 之外）：產品的 `new_context` 與 `PlanContext` 的組裝（CONF-5）；介面的 OSM caption（DD-CONF-13 (2)，CONF-4）；PLANNER_ACQUIRE；跨縣市的規則 3（D-31，只確認它是 UNKNOWN）。

## 4. Work performed

1. 讀 Bindings m9、`PKG/references/implementation-profiles/default-v2.md` §3～§5、§9、治理本文 §3.5、§3.7、§3.8；SPEC-CONF（DD-CONF-10、11、13、§6.0、§6.3、§10、§16）；Issue #84（body 雜湊核對）；worklog `issue-82.md`（格式）。原始碼與測試（唯讀）：`planner/run.py`、`assemble.py`、`types.py`、`weather.py`、`rule3_provider.py`、`replan.py`、`routes/segmenting.py`、`routes/towns.py`、`sources/dusk.py`、`forecast.py`、`road_events.py`、`stations.py`、`product/components.py`、`resolver.py`、`files.py`；`tests/test_integration_pln.py`、`test_planner_pln3.py`、`test_product_resolver.py`、`product_synthetic.py`、`test_routing_engine.py`。`experiments/e2_data/build_data.py` 只讀了 `EV-AREA` 的組法（`snapshot_at` 的寫法），沒有執行。
2. AC(1) 的修改前後比對（第 8.2 節），在 repo 外的 `git archive d04e9aa` 副本與目前的程式各執行一次。
3. 實作 planner 的三個檔與 `product/route_tools.py`；更新 `test_integration_pln.py` 的一個斷言。
4. 寫兩個測試檔。第一次執行時的失敗都是測試本身的錯（合成 `live_api` Evidence 缺 `fetched_at`；RuleResult 的欄位是 `result` 而不是 `status`；AC(3) 的順序紀錄沒有包住 `Counting`；合成引擎回覆需要兩個路名；預報時段在某些出發時刻有涵蓋；目標 GPX 改為單向以免需要折返位置）。實作沒有因此修改。
5. Self-verification（第 8 節）：新測試、突變（repo 外副本）、契約 CLI、凍結檔 diff、E2 凍結位元組測試、私有資料 gate、完整 pytest。
6. 本機 commit：實作 `a69a786`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。PL＝`tests/test_planner_route_tools.py`，PR＝`tests/test_product_route_tools.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | `route_tools` 是 None：既有的 PLN、KB、APP、E2 測試不變而通過 | 完整 pytest（第 8.6 節）；唯一修改的既有斷言是 DD-CONF-13 (3) 指定的 `EV-ROUTE` 字串 | **FAIL → BLOCKED（C-1）**：`tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 失敗，原因是 DD-CONF-10 (2) 指定的欄位位置；其餘 17041 個通過 |
| (1) | 合成情境的 PlanResult 與修改前位元相同（`EV-ROUTE` 文字除外） | PL `test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3[5]`（clarify→continue、replan found、infeasible、target GPX、snapshot_missing；與 `d04e9aa` 的正規化 SHA-256 相等；`routing` 的 `EV-ROUTE` 是新字串，GPX 是「目標路線 GPX」）；`test_ac1_binding_the_same_four_values_gives_the_same_bytes`；第 8.2 節的副本比對 | PASS |
| (2) | 恰好一次、在 `_resolve` 之後、`prepare_route` 之前 | PL `test_ac2_route_tools_is_called_once_after_resolve_and_before_prepare_route`（`_resolve`、`prepare_route` 的包裝記錄順序 `resolve → route_tools → prepare_route`）；`test_ac2_continue_plan_calls_route_tools_once_after_the_answers`（追問時 0 次，`continue_plan` 之後 1 次）；`test_ac2_a_route_error_never_calls_route_tools`；`test_ac2_the_questions_and_a_failed_understand_never_call_route_tools` | PASS |
| (2) | `prepare_route`、評估與 `evidence` 收到四個值；可辨識的 Evidence 出現在 PlanResult | 同上第一個測試：`prepare_route` 的 `stations`、`plan_rounds` 的 `dusk`／`stations`／`road_events`／`rule3` 是同一物件，`evidence` 的 `injected` 是四個值的 Evidence；PlanResult 的 `EV-DUSK`、`EV-STATION`、`EV-ROAD`、`EV-FORECAST`、`EV-AREA` 的 `version` 是 `CONF3-MARK-*`；規則 1、4 是 PASS | PASS |
| (2) | 佔位的 `Rule3Input.evaluate` 從未被呼叫 | PL 同上（計數 0；注入的規則 3 有被呼叫）；對照 `test_ac2_without_binding_the_placeholders_would_give_unknown`（不綁定時佔位會被呼叫）；PR `test_the_placeholder_rule3_is_never_evaluated_in_a_product_plan` | PASS |
| (3) | 錯的型別、例外、Snapshot Mode 的 `live_api`、`source_available` 而沒有 `EV-ROAD` → 固定訊息、沒有 Outcome、沒有 chain、訊息不含值 | PL `test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome[20]`（dict、None、tuple、RuntimeError、ValueError、KeyError→LookupError、OSError→RuntimeError、`live_api` 的 `EV-DUSK`、`live_api` 的 `EV-AREA`、沒有 `EV-ROAD`；`start_plan` 與 `continue_plan` 各一次；`__cause__`／`__context__` 是 None；訊息逐字比對；之後沒有 `prepare_route`、`evidence`、`plan_rounds`、REPLAN、EXPLAIN）；`test_ac3_live_api_evidence_is_accepted_in_the_live_mode`（TL-5 依表單的資料模式） | PASS |
| (3) | `RouteFailure` 時不呼叫 | PL `test_ac2_a_route_error_never_calls_route_tools`（`snapshot_missing`；resolver 丟例外 → `routing_unavailable`） | PASS |
| (4) | 暮光終等於 `dusk_for_route`，`EV-DUSK` 是 `snapshot` | PR `test_ac4_the_tools_are_the_sources_computed_for_this_route[2]`（表單 `snapshot` 與 `live` 都是 `snapshot`、18:40） | PASS |
| (4) | 加油站等於 `station_inputs` | 同上 | PASS |
| (4) | 沒有情境檔 → 規則 4 UNKNOWN、不是 `FEASIBLE` | PR `test_ac4_without_a_scenario_file_rule_4_is_unknown_and_no_plan_is_feasible` | PASS |
| (4) | 合成情境（`simulated`）→ 事件帶來源標記 | PR `test_ac4_a_scenario_event_on_this_route_gives_the_simulated_source`（等於 `events_for`）、`test_ac4_a_simulated_event_reaches_the_plan_result_with_its_mark`（`EV-ROAD` `simulated`、規則 4 FAIL 引用 `EV-ROAD`） | PASS |
| (4) | 規則 3 依 `pop_class`；`weather` 非空並通過 V-17～V-20 | PR `test_ac4_rule_3_follows_the_pop_class_of_the_forecast[3]`（10→LOW→PASS、40→MEDIUM→PASS、80→HIGH_ALERT→FAIL；`validate_plan_response` 為空） | PASS |
| (4) | 對不到鄉鎮 → `R3_AREA_UNMAPPED`；超出預報 → `R3_OUT_OF_COVERAGE`；兩縣市 → UNKNOWN（D-31） | PR `test_ac4_a_route_end_in_no_township_is_r3_area_unmapped`、`test_ac4_an_arrival_outside_the_forecast_is_r3_out_of_coverage`、`test_ac4_a_route_over_two_counties_is_unknown_d31` | PASS |
| (4) | `EV-AREA` 的 `source` | PR `test_ac4_the_tools_are_the_sources_computed_for_this_route`（整列逐欄比對，`version` 是鄉鎮檔的 SHA-256）與規則 3 的測試 | PASS |
| (4) | 目標 GPX 也綁定 | PR `test_ac4_the_target_gpx_route_gets_its_tools_too` | PASS |
| (5) | `routing` 的 `EV-ROUTE` 字串；GPX 不變 | PL `test_ac5_the_ev_route_source_of_a_routing_route_names_the_osm_attribution`、`test_ac5_the_ev_route_source_of_a_target_gpx_is_unchanged`；既有的 `test_integration_pln.py::test_as6_the_evidence_of_a_routing_plan` | PASS |
| (6) | `planner` 不匯入 `product`（AST） | PL `test_ac6_no_planner_module_imports_the_product_package`（`planner/` 下全部檔，相對匯入解析成絕對名稱） | PASS |
| (6) | `route_tools.py` 不寫檔、不連網、不讀環境變數 | PR `test_ac6_route_tools_imports_and_names`（匯入清單與禁止的名稱）、`test_ac6_importing_route_tools_loads_no_llm_network_or_log_module`（`python -I` 子行程）、`test_ac6_a_call_writes_no_file_and_reads_no_environment`（寫入模式的開檔、`Path` 與 `os` 的寫入、`os.environ`／`getenv` 一律失敗；世界資料夾前後位元相同）；網路守衛是 `test_integration_pln.py` 的 autouse fixture | PASS |
| (7) | 突變至少四項 | 第 8.3 節：23 個突變（含派工指定的 M1～M4）全部 KILLED | PASS |
| DD-CONF-11 (6)、(7) | 佔位；錯誤固定、沒有 chain、元件不就緒 fail closed | PR `test_the_placeholders_have_no_value_and_no_evidence`、`test_wrong_arguments_and_the_repr`、`test_a_component_that_is_not_ready_fails_closed[3]`、`test_a_pace_table_that_changed_after_the_readiness_check_fails_closed`、`test_a_failure_inside_is_a_fixed_error_of_the_same_builtin_kind[28]`、`test_a_towns_error_with_the_route_id_is_not_passed_on`、`test_ac6_no_rule_input_holds_a_coordinate_in_its_repr` | PASS |
| DD-CONF-10 (1)、(2) | `RouteTools` 的型別；`PlanContext.route_tools` 預設 None、必須 callable | PL `test_route_tools_takes_exactly_the_four_tl_types`、`test_route_tools_repr_shows_only_the_fields_summaries`、`test_plan_context_route_tools_is_none_by_default_and_must_be_callable` | PASS |

**修改的既有斷言**（DD-CONF-13 (3)）：只有一個。`tests/test_integration_pln.py` 的 `test_as6_the_evidence_of_a_routing_plan`：`route["source"] == "路線引擎 Valhalla（OpenStreetMap 圖資）"` → `"路線引擎 Valhalla（地圖資料 © OpenStreetMap 貢獻者，ODbL）"`。其他提到 `EV-ROUTE` 的既有測試（`test_e2_runner.py` 的涵蓋、`test_plan_con2.py`、`test_planner_pln3.py`、`test_planner_pln4.py` 的合成 Evidence）沒有斷言這個 `source` 字串，沒有修改；完整 pytest 證實沒有遺漏（第 8.6 節）。

## 6. 介面

| 名稱 | 內容 |
| --- | --- |
| `planner.types.RouteTools(dusk, stations, road_events, rule3)` | DD-CONF-10 (1) |
| `PlanContext.route_tools: Callable[[ResolvedRoute, PlanForm], RouteTools] \| None = None` | DD-CONF-10 (2)；非 callable → `TypeError("PlanContext.route_tools must be callable or None")` |
| `_bind_route_tools(ctx, resolved, form) -> PlanContext` | 一次呼叫；例外 → 同一 builtin 種類的 `"PlanContext.route_tools failed (DD-CONF-10)"`；不是 `RouteTools` → `TypeError("PlanContext.route_tools must return a RouteTools (DD-CONF-10)")`；`dataclasses.replace` 建新的 context（重新 `_check_context`）；`_check_configuration(bound, form)`（CL-PLN-13 (3)、CL-PLN-16、TL-5） |
| `product.route_tools.ProductRouteTools(components)` | `(resolved, form) -> RouteTools`；錯誤一律 `ROUTE_TOOLS_FAILED`，種類保留 `TypeError`／`ValueError`／`LookupError`，其他是 `RuntimeError`，在 handler 之外拋出（沒有 chain）；`repr` 是 `ProductRouteTools()` |
| `product.route_tools.placeholder_tools() -> RouteTools` | DD-CONF-11 (6)：`dusk.no_source()`、`StationInputs((), "placeholder-before-route", {}, None)`、`road_events.no_source()`、`Rule3Input(<一呼叫就 RuntimeError(PLACEHOLDER_RULE3)>, None)` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | 綁定以 `dataclasses.replace(ctx, ...)` 產生新的 `PlanContext`，並以 `_check_configuration` 重新核對（也包含 CL-PLN-13 (3)，對同一詞彙表與 Profile 結果不變） | DD-CONF-10 (4)「重新核對 CL-PLN-16 與 TL-5」；沿用 RN-2 的同一個核對函式，不另寫一份 |
| D-2 | 綁定的錯誤經 `_call_fixed` 保留 builtin 種類、訊息固定 | 與 `planner.assemble` 既有的錯誤邊界一致（R1-38-01、R1-38-02） |
| D-3 | `ProductRouteTools` 的錯誤保留 `TypeError`／`ValueError`／`LookupError`，其他（含 `OSError`、元件不就緒）是 `RuntimeError`；在 `except` 之外拋出 | DD-CONF-11 (7)；`routes.towns` 的錯誤訊息可能含 `route_id`，所以一律換成固定訊息 |
| D-4 | `EV-AREA` 的 `snapshot_at` 是鄉鎮檔 `source.retrieved` 的 00:00（+08:00），`version` 是 `TownAreas.version`（檔的 SHA-256） | DD-CONF-11 (5)；與 E2 的組法相同（`experiments/e2_data/build_data.py`，只讀）；`build_rule3_input` 要求 `version` 等於 `segment_towns.areas_version` |
| D-5 | `category_scheme` 取自 `Components.pace_inputs()` 的表頭（不是快取的表頭），使配速表在核對後改變時 fail closed | DD-CONF-11 (1)「目前配速表的分類」、DD-CONF-5 |
| D-6 | 合成資料：`tests/test_product_route_tools.py` 新產生的都在 10°N、20°E 附近、2030 年（`product_synthetic.py` 的世界與本檔的路線、鄉鎮檔、預報、情境）。**沿用**追蹤中、已審查的 `tests/test_integration_pln.py` 合成世界（0°N、0°E 附近、2026-11-22）於 `tests/test_planner_route_tools.py`，保留它原本的時刻與座標 | CL-CONF-3；AC(1) 必須與修改前的同一組情境比對，AC(2)、(3) 需要同一個 PLN-6 世界的 resolver、配速表與 scripted transport |
| D-7 | 「兩縣市」的合成路線：鄉鎮檔有兩個縣，預報只有第一個縣的鄉鎮（`township` 預報一次一個縣，D-31）；路線的後段在第二縣 → 規則 3 UNKNOWN（`pop_for` 對預報中沒有的鄉鎮給 `AREA_UNMAPPED`，所以代碼是 `R3_AREA_UNMAPPED`），暮光終是 `NO_SOURCE`（第二縣不在表中） | AC(4)「兩縣市的合成路線 → UNKNOWN（D-31）」只要求 UNKNOWN；代碼由既有的提供者決定，未修改 |
| D-8 | 產品測試的加油站是 `Components` 讀的追蹤檔 `sources/snapshots/stations-cpc-20261128.json`（公開資料，CONF-1 已審查）；合成路線附近沒有站點 | DD-CONF-11 (3) 指定產品的站點快照；沒有私有資料 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、`.env`、任何真實 GPX、真實快照、真實鄉鎮檔或 repo 外的資料；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有 `ls` repo 根目錄；沒有執行 `experiments/` 下的任何檔；沒有網路、API 或 LLM 請求（`gh issue view 84` 讀 Issue 除外，是派工指定的契約來源）；搜尋都指定明確的路徑；沒有 `cd` 進任何子資料夾。

### 8.2 AC(1) 的修改前後比對

在 scratchpad（repo 外）放 `git archive d04e9aa` 的完整樹（`docs/spec` 也需要，`test_plan_con1` 在匯入時讀它；沒有 `data/`），以同一個腳本在修改前與修改後的 `src`／`tests` 各執行五個合成情境（與 PL 的 `SCENARIOS` 相同），以 JSON 比對 PlanResult：五個情境的差異只有 `routing` 路線 `EV-ROUTE` 的 `source`（`target_gpx`、`snapshot_missing` 0 個差異）；把舊字串換成新字串之後，五個檔位元相同（`bytes_equal_after_substitution True`）。把該 `source` 換成固定記號後的 SHA-256 在兩次執行中相同，記為 PL 的 `BEFORE_DIGESTS`：clarify_plan `fd82744a…8532`、replan_found `410d7b29…5562`、infeasible `77470481…d4d6`、target_gpx `0d6ea868…eeee`、snapshot_missing `3230de1f…7873`（全值在測試檔中）。

### 8.3 突變（AC(7)）

把 `src/`、`tests/`、`pyproject.toml` 與 `docs/spec`、`docs/cr`、`docs/governance/records/decisions` 的追蹤檔複製到 repo 外的 scratchpad 副本，逐一套用以下突變（每次核對被替換的原文恰好出現一次）、以 `-x` 執行兩個新測試檔、之後還原。副本在結束時刪除，主 checkout 沒有任何突變，也沒有 commit 任何突變。

| # | 突變 | 結果（`-x` 下第一個失敗的測試） |
| --- | --- | --- |
| **M1** | **綁定放在 `prepare_route` 之後**（AC(7)） | KILLED：`test_ac2_route_tools_is_called_once_after_resolve_and_before_prepare_route` |
| **M2** | **綁定之後不重新核對 TL-5**（拿掉 `_check_configuration(bound, form)`；AC(7)） | KILLED：`test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome` |
| **M3** | **`route_tools` 的例外改成 `routing_unavailable`**（AC(7)） | KILLED：`test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome` |
| **M4** | **暮光終依 `form.data_mode` 標示**（AC(7)） | KILLED：`test_ac4_the_tools_are_the_sources_computed_for_this_route` |
| M5 | `route_tools` 呼叫兩次 | KILLED：`test_ac1_binding_the_same_four_values_gives_the_same_bytes` |
| M6 | 不核對回傳是 `RouteTools` | KILLED：`test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome` |
| M7 | `rule3` 沒有綁定 | KILLED：`test_ac2_route_tools_is_called_once_after_resolve_and_before_prepare_route` |
| M8 | 路線錯誤時也呼叫 `route_tools` | KILLED：`test_ac2_a_route_error_never_calls_route_tools` |
| M9 | `PlanContext` 接受不能呼叫的 `route_tools` | KILLED：`test_plan_context_route_tools_is_none_by_default_and_must_be_callable` |
| M10 | 綁定的錯誤訊息帶原例外的內容 | KILLED：`test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome` |
| M11 | `EV-ROUTE` 用舊字串 | KILLED：`test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3` |
| M12 | 目標 GPX 的 `EV-ROUTE` 也改成 OSM 字串 | KILLED：`test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3` |
| M13 | 路況不看情境檔 | KILLED：`test_ac4_a_scenario_event_on_this_route_gives_the_simulated_source` |
| M14 | `EV-AREA` 的 `source` 少了版次 | KILLED：`test_ac4_the_tools_are_the_sources_computed_for_this_route` |
| M15 | `EV-AREA` 的 `snapshot_at` 是建立時刻 | KILLED：同上 |
| M16 | 加油站沒有 Evidence | KILLED：同上 |
| M17 | 分類取快取的表頭（不經 `pace_inputs()`） | KILLED：`test_a_pace_table_that_changed_after_the_readiness_check_fails_closed` |
| M18 | 元件不就緒時給佔位（不 fail closed） | KILLED：`test_a_component_that_is_not_ready_fails_closed` |
| M19 | 每個失敗都是 `RuntimeError` | KILLED：`test_a_failure_inside_is_a_fixed_error_of_the_same_builtin_kind` |
| M20 | 在 `except` 中拋出（chained） | KILLED：`test_a_component_that_is_not_ready_fails_closed` |
| M21 | 錯誤訊息帶原例外的內容 | KILLED：`test_a_component_that_is_not_ready_fails_closed` |
| M22 | 佔位的規則 3 回傳 PASS | KILLED：`test_the_placeholders_have_no_value_and_no_evidence` |
| M23 | 暮光終不依路線終點的縣市 | KILLED：`test_ac4_a_route_end_in_no_township_is_r3_area_unmapped` |
| 對照 | 沒有突變的副本 | `90 passed in 35.28s`；子行程確認載入的是副本的 `route_tools.py` 與 `run.py`（`modules_are_the_copy: true`）；副本已刪除（`cleaned: True`） |

23 個突變全部 KILLED，沒有存活，實作與測試都沒有因突變而修改。

### 8.4 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_planner_route_tools.py tests/test_product_route_tools.py`：commit `a69a786` 之後重新執行：`90 passed in 53.81s`（PL 38、PR 52；exit code 0）。commit 之前也以同一命令通過（90 passed）。

### 8.5 git 檢查、契約 CLI 與凍結檔

- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit code 0。
- `git diff --stat d04e9aa..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空（commit 前也以工作樹對 `d04e9aa` 核對：空）。commit `a69a786` 之後重新核對：空。契約 CLI 也在 commit 之後重新執行：四項 OK、exit code 0。
- `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`：passed。**揭露**：SPEC-CONF §6.0 寫這個測試在 `tests/test_e2_groups.py`，實際在 `tests/test_e2_runner.py`（`issue-82.md` 第 8.6 節也沿用了 `test_e2_groups.py` 的寫法）。測試本身相同，只是檔名的記載不一致。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0（commit 前後都核對）。
- 本 worklog 沒有作業系統使用者名稱的絕對路徑。

### 8.6 完整 pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（實作的工作樹，commit 之前；commit 的內容與該工作樹的這七個檔相同）：

```
FAILED tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none
1 failed, 17041 passed in 981.43s (0:16:21)
```

失敗的斷言：`fields[-1].name == "knowledge"`，實際是 `route_tools`。commit 之後單獨重跑這個測試：仍然失敗（`1 failed, 1 passed`，另一個是 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`，通過）。原因與處理見第 10 節 C-1。其他 17041 個測試（PLN、KB 的其他測試、APP、E2、WX、SRC、RTE、ING 等）通過。

**揭露**：完整 pytest 執行期間，同一 checkout 的工作樹中 `app/mtc_app/results.py`、`texts.py` 出現其他 session 的未 commit 修改（CONF-4）；無法確定它們出現的時刻是否在 APP 測試執行之前。APP 測試全部通過，所以不影響本結果，但 R1 若要重現，應在乾淨的 `a69a786` 上執行。

## 9. Audit status

- **Required**（Formal：每張 Ticket 都需要 independent audit；H-4、H-3 需在 audit record 逐項寫明核對）。尚未派工；由 Orchestrator 依 Bindings 第 3.7 節派 R1。
- 本 worklog 的「PASS」只是 self-verification 的結果，不是 audit 結論。

## 10. Concerns 與揭露

- **C-1（BLOCKED，required authority = Design Authority）：DD-CONF-10 (2) 與 AC(1)、派工的檔案限制互相衝突。**
  - DD-CONF-10 (2) 寫明 `PlanContext` 在 `knowledge` 之後新增**最後一個**欄位 `route_tools`。實作照此（`run.py`）。
  - 既有的 SPEC-KB 測試 `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 斷言 `knowledge` 是最後一欄，並逐一列出 `knowledge` 之前的欄位。
  - SPEC-CONF §6.3 AC(1) 要求既有的 PLN、KB、APP、E2 測試不變而通過；§6.3 的檔案列與派工只允許修改斷言 `EV-ROUTE` `source` 的既有測試。§16 之前的「既有 evidence 的可用範圍」也寫 SPEC-KB 的 evidence 不受影響。
  - 任何新增的 dataclass 欄位都會讓這個斷言失敗（放在 `knowledge` 之後，第一個斷言失敗；放在之前，第二個斷言的欄位清單失敗），所以實作端無法同時滿足兩者。這是結構上的斷言，`route_tools` 是 None 時的規劃行為仍然相同（AC(1) 的位元比對 PASS）。
  - 本 Executor **沒有修改** `tests/test_planner_kb.py`（不在允許的檔內），也沒有為了通過而改變欄位位置。需要 DA 決定，例如：(a) 允許 CONF-3 把該測試的斷言改為 `route_tools` 是最後一欄、`knowledge` 是倒數第二欄（並在 worklog 列出）；或 (b) 其他處理。裁決後依 targeted correction 處理，並重跑完整 pytest。
- 其他部分沒有需要 DA 裁決的 concern。
- 揭露 O-1：第 8.5 節 `test_e2_groups.py` 與 `test_e2_runner.py` 的檔名不一致（只是記載）。
- 揭露 O-2：`EV-AREA` 的 `source` 是 DA 指定的固定字串（1140318 版），不依設定檔指名的鄉鎮檔改變；可追溯性由 `version`（檔的 SHA-256）提供。若之後換了不同版本的鄉鎮檔，這個字串需要另一個 work item 更新。
- 揭露 O-3：D-7 的兩縣市情境得到的代碼是 `R3_AREA_UNMAPPED`（既有提供者對預報中沒有的鄉鎮的分類），不是另一個專用代碼。

## 11. Remaining work

- DA 對 C-1 的裁決，之後的 targeted correction 與完整 pytest 重跑。
- R1（Orchestrator 派工）。
- CONF-4（介面的 OSM caption，DD-CONF-13 (2)）與 CONF-5（產品的 `new_context` 使用 `placeholder_tools()` 與 `ProductRouteTools`）不在本 Ticket。

## 12. Targeted correction（cycle 1，C-1；2026-12-03）

以下是追加的紀錄，上文沒有修改（上文第 5 節 AC(1) 的「FAIL → BLOCKED（C-1）」與第 10 節的 C-1 是當時的狀態，本節取代它們作為目前的狀態）。

### 12.1 依據

- DA 裁決 `docs/governance/records/decisions/decision-20261203-issue84-qda.md`（commit `2ff0770`；SHA-256 `79ccf40a5dae1b5e3307bef74c61e1800a9c6bd04321042a6bb3e612791fa187`，與派工所記的值相同）第 2、3 節；SPEC-CONF `derivation-spec-conf.md` §18 的 CL-CONF-6、CL-CONF-7。
- 派工：Orchestrator，run record 事件 360（commit `c2307b8`）。
- 範圍：只改 `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 的函式本體；函式名稱不變；同檔其他測試、其他檔、產品程式都沒有修改。

### 12.2 修改前後的斷言

修改前（`509a28c` 時的第 244～247 行）：

```python
    fields = dataclasses.fields(PlanContext)
    assert fields[-1].name == "knowledge" and fields[-1].default is None
    assert [f.name for f in fields][:-1] == ["profile", "vocabulary", "planner", "resolve_route", "pace", "dusk",
                                             "stations", "road_events", "rule3", "request_id", "now"]
```

修改後：

```python
    # `knowledge` was the last field at KB-2; SPEC-CONF CL-CONF-6 adds `route_tools` after it (DD-CONF-10 (2)).
    fields = dataclasses.fields(PlanContext)
    assert fields[-1].name == "route_tools" and fields[-1].default is None
    assert fields[-2].name == "knowledge" and fields[-2].default is None
    assert [f.name for f in fields][:-2] == ["profile", "vocabulary", "planner", "resolve_route", "pace", "dusk",
                                             "stations", "road_events", "rule3", "request_id", "now"]
```

`git diff --stat -- tests/test_planner_kb.py`：`1 file changed, 4 insertions(+), 2 deletions(-)`。

### 12.3 突變

在 repo 外的副本（`src/`、`tests/`、`pyproject.toml`，以及 `git ls-files` 列出的 `docs/spec`、`docs/cr`、`docs/governance/records/decisions`）中，把 `planner/run.py` 的 `route_tools` 欄位移到 `knowledge` 之前：

| 版本 | 結果 |
| --- | --- |
| 沒有突變的副本 | `1 passed` |
| `route_tools` 在 `knowledge` 之前 | **KILLED**：`1 failed`，`AssertionError: assert ('knowledge' == 'route_tools'` |

子行程確認載入的是副本的 `run.py`；副本已刪除。之後 `git diff --stat -- tests/test_planner_kb.py src` 只有 `tests/test_planner_kb.py` 的上述變更。

### 12.4 完整 pytest

`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（開始時 HEAD `c2307b8`，加上 12.2 的未 commit 修改；該檔的內容與之後的 correction commit 相同）：

```
FAILED tests/test_app_results.py::test_ac4_rs6_attached_shows_the_template_then_the_planner_text_and_its_caption
1 failed, 17081 passed in 985.39s (0:16:25)
```

**揭露**：這次執行開始時，同一 checkout 的工作樹中有平行的 CONF-4 Executor 未 commit 的修改：`app/mtc_app/results.py`、`app/mtc_app/texts.py`、`tests/test_app_results.py`（修改）與 `tests/test_app_weather.py`（未追蹤）。執行期間 CONF-4 又 commit 了 `54d904e`（這些檔），之後的 `28eed0e`、`ced08f1`、`b3f156a` 是 CONF-4 的 DA 紀錄；工作樹中也出現 `tests/test_app_page.py` 等的修改（CONF-4 的 correction）。本 Executor 沒有修改、stage 或還原其中任何檔。

**唯一的失敗的歸屬**：`tests/test_app_results.py::test_ac4_rs6_attached_shows_the_template_then_the_planner_text_and_its_caption` 在 CONF-4 修改的檔中（`54d904e` 也修改了 `tests/test_app_results.py`）。核對方式：在 repo 外以 `git -c core.autocrlf=false archive <ref>` 建立乾淨的副本，換上本 correction 的 `tests/test_planner_kb.py`，執行 `tests/test_app_results.py tests/test_planner_kb.py`：

| ref | 結果 |
| --- | --- |
| `c2307b8`（CONF-4 commit 之前） | `3 failed, 193 passed`；`test_ac4_rs6_…` 與 `test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` **通過** |
| `b3f156a`（含 CONF-4 的 `54d904e`） | `3 failed, 193 passed`；同上兩個測試**通過** |

兩次的 3 個失敗都是 `test_planner_kb.py::test_lf_line_endings[...]`：它以 `git ls-files` 核對 index，副本不是 git repository，所以必然失敗（副本的人為結果）；在 repo 中的完整 pytest 這 3 個都通過。因此 `test_ac4_rs6_…` 的失敗只由執行當時 CONF-4 未 commit（或正在修改）的檔造成，不是 CONF-3 的修改造成；依派工指示不修正。權威的完整 pytest 由派工者在乾淨的 worktree 執行。

### 12.5 AC(1) 的狀態（CL-CONF-6）

依 CL-CONF-6 讀的 AC(1)：**PASS（self-verification；權威結果待派工者在乾淨 worktree 的完整 pytest）**。依據：(a) CL-CONF-6 允許修改的斷言已改，該測試在完整 pytest 中通過，且突變 KILLED（12.3）；(b) 完整 pytest 的其他 17081 個測試通過，唯一的失敗 `test_ac4_rs6_…` 經 12.4 的乾淨副本核對，歸屬於 CONF-4 當時未 commit 的檔，不是 CONF-3；(c) `route_tools` 是 None 時的位元比對（第 8.2 節、`test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3[5]`）仍然 PASS；(d) 除了 DD-CONF-13 (3) 的 `EV-ROUTE` 斷言與 CL-CONF-6 的這一個函式，沒有修改任何既有測試。上文第 5 節 AC(1) 的「FAIL → BLOCKED（C-1）」由本節取代。

### 12.6 O-1～O-3 的處置（`decision-20261203-issue84-qda.md` 第 3 節）

- **O-1**：以 CL-CONF-7 (1) 更正，§6.0 的檔名是 `tests/test_e2_runner.py`；不需要 correction。本 worklog 第 8.5 節已以實際檔名記錄。
- **O-2**：在契約內，附條件接受（CL-CONF-7 (2)）：`EV-AREA` 的 `source` 只在設定的鄉鎮檔是內政部國土測繪中心 1140318 版時正確；W-LIVE-2 必須使用該版本，改用其他版本之前須由另一個 work item 更新這個字串。CONF-3 不修改。
- **O-3**：在契約內，照現狀接受（CL-CONF-7 (3)）：兩縣市的路線得到 `R3_AREA_UNMAPPED`（UNKNOWN），不新增代碼。

### 12.7 狀態與剩餘工作

- C-1：已依 CL-CONF-6 處理（12.2～12.5）。
- 本 correction 的 commit：`tests/test_planner_kb.py` 是 `87a4d3f`（`87a4d3f6b08498b20f4b866b6fda2ee66212af66`，parent `b3f156a`；只有這個檔），本節追加的 worklog 是之後的 record-only commit。
- 剩餘：派工者在乾淨的 worktree 執行權威的完整 pytest；R1（Orchestrator 派工；核對只有這一個函式被改、斷言如上、其他 KB 測試不變）。
- 本節的「PASS」只是 self-verification 的結果，不是 audit 結論。沒有派工 subagent；沒有讀取 `data/` 或 `.env`；沒有網路。

## 13. R1 結果與 worklog 的結束（P8；2026-12-03）

以下是追加的紀錄，上文沒有修改。派工：Orchestrator，run record 事件 367。

### 13.1 R1

- R1 record：`docs/governance/records/audit/issue-84-c1-r1.md`（commit `6cdfcd5`；SHA-256 `738717937ccab489ebe6f5949149ede65a1b813b35fe66409641f1ae8f1f19a4`，與派工所記的值相同）。
- 結果：**Verdict: PASS**；沒有 blocking finding，也沒有 non-blocking finding（R1 record 第 86、99 行）。R1 record 自己列出的已知事項（§12.7 的 parent 誤記、共用工作樹中歸屬 CONF-4 的失敗、CL-CONF-6／CL-CONF-7）依派工與 DA 裁決不列為 finding。
- 本 Executor 沒有撰寫、改寫或篩選 R1 record，只引用它的結論。

### 13.2 派工者的完整 pytest

- 派工者在乾淨的 worktree 於 `423fa43` 執行完整 pytest（`fs84`，run record 事件 365）：**17082 passed**。
- 派工者的核對（派工訊息所記）：`a69a786` 與 `87a4d3f` 只修改 CONF-3 的檔與 CL-CONF-6 的那一個函式；凍結路徑、`app/`、`planner/llm/`、`experiments/` 都沒有被它們修改；私有資料 gate 是 0。
- 這取代了第 12.4 節在共用工作樹中的結果（`1 failed, 17081 passed`，失敗歸屬 CONF-4）。

### 13.3 最終的受審 subject

- 實作 `a69a786`（`a69a7867219782be45c98b0d5d091ecb690c17d5`）＋ targeted correction `87a4d3f`（`87a4d3f6b08498b20f4b866b6fda2ee66212af66`）。worklog 的 commit（`509a28c`、`423fa43` 與本節的 commit）是 record-only。

### 13.4 第 12.7 節的更正

- 第 12.7 節寫 `87a4d3f` 的 parent 是 `b3f156a`，**這是錯的**：實際的 parent 是 `7852e3b`（`git log -1 --format=%P 87a4d3f`）。兩者之間的 commit `7852e3b` 只修改 run record（`run-20261127-oc1-run7.md`）與 `worklog/issue-85.md`（`git diff --stat b3f156a 7852e3b`），沒有修改 `src/`、`tests/` 或 CONF-3 的任何檔。第 12.4 節乾淨副本的核對結論不受影響。

### 13.5 最終的 AC 狀態

| AC | 狀態 |
| --- | --- |
| (1)（依 CL-CONF-6 讀） | **PASS**：派工者乾淨 worktree 的完整 pytest 17082 passed（13.2）；既有測試只修改了 DD-CONF-13 (3) 的 `EV-ROUTE` 斷言與 CL-CONF-6 的那一個函式；`route_tools` 是 None 時的位元比對 PASS。第 5 節的「FAIL → BLOCKED（C-1）」與第 12.5 節的「待派工者結果」由本列取代 |
| (2)～(6) | PASS（第 5 節；R1 PASS） |
| (7) | PASS（第 8.3 節的 23 個突變全部 KILLED；第 12.3 節的欄位順序突變 KILLED；R1 另有獨立突變） |
| DD-CONF-10 (1)、(2)；DD-CONF-11 (6)、(7) | PASS（第 5 節） |
| H-4、H-3 | 涉及，已處理（第 0 節；R1 逐項核對為通過） |

以上 PASS 由 R1 的 independent audit 支持；不是 Executor 自己的 audit 結論。

### 13.6 O-1～O-3 的處置（`decision-20261203-issue84-qda.md` 第 3 節，照裁決）

- **O-1**：以 CL-CONF-7 (1) 更正，`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`；不需要 correction。
- **O-2**：在契約內，附條件接受（CL-CONF-7 (2)）：`EV-AREA` 的 `source` 只在設定的鄉鎮檔是內政部國土測繪中心 1140318 版時正確。
- **O-3**：在契約內，照現狀接受（CL-CONF-7 (3)）：兩縣市的路線是 `R3_AREA_UNMAPPED`（UNKNOWN），不新增代碼。

### 13.7 繼續追蹤的事項

- **O-2 的條件**：W-LIVE-2 必須使用 1140318 版的鄉鎮檔（TI-CONF-LIVE2-FILES）；改用其他版本之前，須由另一個 work item 更新 `product/route_tools.py` 的 `AREA_SOURCE`（H-3 的資料來源宣稱）。
- **TI-CONF-DOC**：CONF-3 沒有產生需要交給 SPEC-DOC v3 的新事項。供文件撰寫參考的既有事實：`PlanContext.route_tools` 是路線解析之後、路線準備之前的確定性綁定（DD-CONF-10），不是 PLANNER_ACQUIRE；`routing` 路線的 `EV-ROUTE` 出處文字含 OpenStreetMap 貢獻者與 ODbL（DD-CONF-13 (1)）。是否寫入 SPEC-DOC v3 由該 Spec 決定。
- CONF-4（介面的 OSM caption）與 CONF-5（產品的 `new_context` 使用 `placeholder_tools()` 與 `ProductRouteTools`）不在本 Ticket。

### 13.8 結束

- 沒有剩下的 blocking 或 non-blocking finding；C-1 已依 CL-CONF-6 處理並經 R1 核對；沒有未解的 concern。
- 本 worklog 到此結束。Ticket（Issue #84）的關閉由 Orchestrator 依 Bindings 進行；本 Executor 沒有修改 Issue、沒有 push。
- 沒有派工 subagent；沒有讀取 `data/` 或 `.env`；沒有網路。
