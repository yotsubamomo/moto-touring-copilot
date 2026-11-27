# Worklog — Issue #57（SRC-3）：路況事件（`src/moto_copilot/sources/road_events.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-3（GitHub Issue #57），SPEC-SRC v1 的第三張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 檔首與第 5 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 117 是本次派工；Bindings m9 的並行度 2，與 W-PLN-LIVE-PREP 的 correction 並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（沒有來源時是 UNKNOWN，不得預設 PASS，判定 3.4 第 3 項）、**H-3**（模擬事件的標示，判定 3.3 第 4 項）；依 SPEC-SRC §5.3 的標示。FM-6 不觸及 |
| 狀態 | **已結案（第 14 節）**：R1（`audit/issue-57-c1-r1.md`，agy）**PASS**，0 blocking、0 non-blocking；Ticket 的 completion 由 Orchestrator 判定。cycle 1：實作 `4f9a82f` 的回報是 **DONE_WITH_CONCERNS**；DA 以 CL-SRC-5、CL-SRC-6（`384a7ee`）裁決 C-2、C-3 後，R1 之前的 targeted correction K-1（`92c3719`）完成，完整 pytest `13246 passed`：**DONE**（第 13 節）。剩下的 concerns 都是資訊（C-1、C-4～C-7） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `f3d14f9`。工作期間另一個 Executor（W-PLN-LIVE-PREP、W-PLN-LIVE-RUN）與 Orchestrator 在同一 checkout 加了 commit（`3e69ce7`～`370c144`），都沒有動到本 Ticket 的檔；實作 commit 的 parent 見第 11 節。`git status --short` 中不屬本 Ticket 的：未追蹤的 `docs/review/ui-delta-review-20261120.zip`、`experiments/pln_live/results/`，都不 stage |
| 受審 subject | 實作 commit `4f9a82f`（parent `905bd75`，第 11 節）＋ K-1 的修正 commit **`92c3719`**（parent `392ab46`，第 13 節）；受審的狀態是 `92c3719`。本 worklog 的各次更新都在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v1 → Issue #57。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path> \| sha256sum`，LF；HEAD 為工作時的 HEAD） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v1，`docs/governance/records/decisions/derivation-spec-src.md`（commit `d8a3fb7`，含第 11 節 CL-SRC-1～CL-SRC-4） | `b278a6f237538bdd18377bb0334da865d793b6f5c95da8bbf2dcfea9fdf09624` |
| TL-3 與送出前檢查 | `derivation-spec-pln.md` 的 TL-3、CL-PLN-16（`a81723b`）；`decision-20261121-issue35-qda.md` 的 RS-35-02、R-35-SRC-1、TI-PLN-TL3-1（`66725b0`）；`decision-20261121-spec-pln-phase-acceptance.md` 的 tracked items（`71e7bcb`） | `9b9af082ad7a0be619b0b8b8b86a1b954c047cc0ad2daa95e656f5f34322c5ac`；`f4cd995d76262e3de0574bb4289965c9bda5404928d4efd2d2af5bbd94eaf6af`；`0ecd7eca8f1948d01218b149fa11081fc679d7387a85405ae29519d22e4be1e7` |
| BK-5 | `derivation-spec-e2.md` 的 BK-5（「不使用『有來源、沒有事件』的模擬」；`0f7c330`） | `38cedae05333abcc4ce3e3908df29a717db5d8ff347a84e598140da2800eebe8` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #57：SPEC-SRC §5.0＋§5.3＋引用行 | Body UTF-8 SHA-256 `c6873903b53cbff00507233257028980ff97c1e39596eb3bee7f94a9d69a4001`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-6），以 SPEC-SRC §5.0、§5.3 的原文工作 |

適用於 SRC-3 的契約內容：§4.4 的介面全文（真實日期沒有來源；情境檔的鍵與語法；`events_for`；沒有事件時不回報「有來源、沒有事件」；TI-PLN-TL3-1 不在 v1）；§4.1 的 DD-SRC-2（位置；不改 `sources/__init__.py` 與 `fuel.py`）；§5.0 的禁令、不得修改的位置與共通的充分證據要求；§5.3 的範圍、AC(1)～(5)、排除、H-4、H-3；§11 的 CL-SRC-1（`road_events.py` 已在 `test_sources_fuel_val2.py` 的允許集合內，SRC-3 不需要也沒有修改它）。TL-3 的型別 `RoadEventsInput` 與 CL-PLN-16（`source_available = True` 時 `evidence` 必須是 `EV-ROAD`；G-SRC 保證、PLN-6 在 UNDERSTAND 之前檢查）；SPEC-001 4.11 與第 6 節的 Evidence 規則（`EV-ROAD` 是 `simulated`，時間欄位都是 `null`，`simulated = true`，NFR5）。

**派工的追加限制**：只新增 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`、`tests/fixtures/sources/` 下的合成情境檔與本 worklog；每個情境檔都是手寫的合成資料，`source = simulated`；fixture 中的路線代號與日期不描述任何真實的私人行程；模擬事件一律標為模擬，不寫成真實；沒有網路、API、LLM 或 GitHub 的寫入；H-4、H-3 的突變證據只寫到 `tmp_path` 或 scratchpad；AC(5) 必須以 planner 的既有函式在合成的 `PlanContext` 上證明；並行時只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a4fcc78df190bfd4a`（`agent-a4fcc78df190bfd4a.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-3 (#57)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在 commit 本 worklog 之前觀測到 {(`claude-opus-5-5`, `high`): 141 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§5.3 列出的檔）：

- `src/moto_copilot/sources/road_events.py`（260 行）：`parse_scenario`、`events_for`、`no_source`、`RoadEventScenario`、`RoadEvent`、`ScenarioError`，常數 `EVENT_KINDS`、`EVENT_SOURCES`、`SCENARIO_KEYS`、`EVENT_KEYS`、`EVIDENCE_SOURCE`。只匯入標準函式庫（`re`、`dataclasses`、`datetime`）、`moto_copilot.contracts.freeze_manifest.parse_strict_json` 與 `moto_copilot.planner.types.RoadEventsInput`（TL-3 的型別）。
- `tests/test_sources_road_events.py`（601 行，38 個測試函式，collect 為 **225 個測試**）。
- `tests/fixtures/sources/`：`road-events-RE-001.json`（合格的合成情境：兩條虛構路線 `RS-00000000a1`、`RS-00000000b2`，2031 年的兩天，四筆 `simulated` 事件）、`road-events-RE-901-real.json`（`source = real`，應被拒絕；出處文字寫明「測試用，不是真實的公告」）、`road-events-RE-902-duplicate-event-id.json`（重複的 `event_id`，應被拒絕）。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`sources/fuel.py`、`sources/cwa.py`（DD-SRC-2：呼叫者以 `from moto_copilot.sources import road_events` 直接匯入）；`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/`；其他既有測試與 fixture（含 `tests/test_sources_fuel_val2.py`，CL-SRC-1 (3)）；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。另一個 Executor 的檔（`experiments/pln_live/live_check.py`、`tests/test_pln_live.py`、`worklog/20261128-pln-live-prep.md`）與 `worklog/issue-55.md` 都沒有碰。

**排除（§5.3）**：真實公告的來源（`real` 一律拒絕）；TDX（Should）；TI-PLN-TL3-1 的型別收緊（`planner/types.py` 不改）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 全文；Implementation Profile §3～§5、§9；治理本文 §3.5、§3.7；SPEC-SRC v1 全文（第 1～11 節）；TL-3、CL-PLN-16、RS-35-02、R-35-SRC-1、TI-PLN-TL3-1、BK-5 的原文（以指定 `docs/governance/records/decisions/` 的搜尋取得）；`decision-20261117-high-risk-categories.md` 的第 3.3、3.4、5 節；SPEC-001 的 4.11 與第 6 節；`DESIGN.md` 中規則 4 與路況情境檔的段落（§4.2、§5）；run record 事件 117；worklog `issue-55.md`（格式）。原始碼（唯讀）：`planner/types.py`（`RoadEventsInput`、`_evidence`、`check_tool_evidence`）、`planner/run.py`（`PlanContext`、`_check_configuration`、`start_plan`）、`planner/evaluate.py` 中規則 4 的呼叫、`validator/rules.py` 的 `judge_rule4`、`plan/validate.py` 的 Evidence 檢查、`plan/tables.py` 的 TB-4、TB-5、`contracts/freeze_manifest.py` 的 `parse_strict_json`、`contracts/schemas.py` 的路線代號格式、`sources/cwa.py` 的寫法；測試（唯讀）：`test_integration_pln.py`、`test_planner_pln3.py` 的合成世界與 CL-PLN-16 測試、`test_sources_fuel_val2.py` 的檔案集合斷言。
2. 撰寫 `road_events.py`（第 6、7 節）與三個合成情境檔；在 scratchpad 以 PLN-6 的合成世界試跑一次 `start_plan`（沒有網路），確認 AC(5) 的作法可行。
3. 撰寫 `tests/test_sources_road_events.py`；第一次執行全數通過。之後把嚴格 JSON 的兩個重複鍵案例改成不依賴 fixture 換行的寫法（預防：`core.autocrlf = true` 的 checkout 中 fixture 可能是 CRLF），並加上對照案例。
4. Self-verification（第 8 節）：新測試、33 個突變（scratchpad 的複本）、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作、測試與 fixture），之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_sources_road_events.py`。`MARK` 是合成的標記字串 `MARK-SRC3-ZQ`，放在不合格的值中，以證明訊息不重複輸入。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 真實日期（沒有情境檔）一律 `source_available=False`、沒有事件與 Evidence | `test_ac1_without_a_scenario_file_there_is_no_source[15]`（五種路線代號 × 三個日期：結果恰為 `RoadEventsInput(False, (), None)`；以 `planner.evaluate` 呼叫 `judge_rule4` 的方式判定，規則 4 是 UNKNOWN `R4_NO_SOURCE`、`evidence_ids` 是空的）；`test_ac1_no_source_is_the_tl3_form_without_a_source` | PASS |
| (2) | 每一個鍵缺少時拒絕 | `test_ac2_a_missing_top_level_key_is_refused[2]`；`test_ac2_a_missing_event_key_is_refused[12]`（六個鍵 × 第一與最後一筆事件） | PASS |
| (2) | 多出的鍵拒絕 | `test_ac2_an_extra_top_level_key_is_refused`；`test_ac2_an_extra_event_key_is_refused[4]` | PASS |
| (2) | 語法不合拒絕 | `test_ac2_a_scenario_id_outside_the_syntax_is_refused[16]`；`test_ac2_an_event_value_outside_its_syntax_is_refused[69]`（`event_id`、`kind`、`route_id`、`date`、`source`、`citation` 的位數、大小寫、全形與阿拉伯－印度數字、前後空白、結尾換行、不存在的日期如 `2031-02-30`、其他日期格式、非字串、`simulated` 事件的非 `null` 出處）；`test_ac2_a_wrong_structure_is_refused[8]`；`test_ac2_bytes_that_are_not_strict_utf8_json_are_refused[9]`（空的、BOM、兩種重複的鍵、NaN、多餘的字元、UTF-16、不是 UTF-8、單引號）與其對照 `test_ac2_the_controls_of_the_strict_cases_are_accepted`（含 CRLF 的同一檔被接受）；`test_ac2_a_scenario_that_is_not_bytes_is_refused[5]`；`test_ac2_the_scenario_types_check_their_fields_when_built_directly[9]`、`test_ac2_a_scenario_built_directly_needs_a_tuple_of_road_events[3]`、`test_ac2_the_scenario_and_its_events_are_frozen`。每一案：`ScenarioError`（ValueError 的子類別）或 TypeError，訊息以 `road events scenario: ` 開頭並指名鍵與位置，不含 `MARK` 與不合格的值，沒有 `__cause__`、`__context__` | PASS |
| (2) H-3 | `source = real` 拒絕 | `test_ac2_source_real_is_refused_in_v1[2]`（有出處與沒有出處）；`test_ac2_the_real_fixture_is_refused` | PASS |
| (2) | 重複的 `event_id` 拒絕 | `test_ac2_a_repeated_event_id_is_refused[3]`；`test_ac2_the_duplicate_fixture_is_refused` | PASS |
| (2) | 合格的檔被完整接受 | `test_ac2_the_valid_fixture_is_accepted_whole`（四筆事件逐欄相等；`events` 是空清單的情境也被接受，D-57-7） | PASS |
| (3) H-3 | 有該路線該日的事件時 `source_available=True`，`evidence` 是 `EV-ROAD` 並標示模擬 | `test_ac3_the_events_of_this_route_on_this_date_with_their_simulated_evidence[3]`（事件依檔案順序；Evidence 通過 `plan.validate_evidence`，`source_type = simulated`、`simulated = true`、三個時間欄位 `null`、`source` 含「模擬」、`version` 是 `scenario_id`、`coverage` 是路線與日期、恰有 SPEC-001 4.11 的九個鍵）；`test_ac3_rule4_is_fail_for_a_closure_and_for_a_control`；`test_ac3_the_evidence_is_a_fresh_copy_each_time` | PASS |
| (3) | 其他路線或其他日期的事件不出現 | `test_ac3_events_of_other_routes_or_other_dates_never_appear[25]`（五種路線 × 五個日期，逐一比對來源事件的路線、日期與種類）；`test_ac3_every_event_of_the_scenario_appears_exactly_once_across_routes_and_dates` | PASS |
| (4) H-4 | 沒有事件時不回報「有來源、沒有事件」 | `test_ac4_no_event_on_the_route_that_day_is_no_source[8]`（同路線他日、他路線、`RG-`、`R01`、隔年）；`test_ac4_an_empty_scenario_never_gives_a_source`；`test_ac4_h4_no_output_of_events_for_can_make_rule4_pass`（有情境與沒有情境 × 25 種組合：`source_available` 恰等於「有事件」與「有 Evidence」，規則 4 只會是 FAIL 或 UNKNOWN，從不 PASS）；`test_ac4_wrong_arguments_raise_instead_of_giving_a_result[13]`（不合格的參數拋出例外，不給結果） | PASS |
| (5) | 輸出通過 `planner` 對 TL-3 的送出前檢查（CL-PLN-16），以 `planner.run` 的既有函式在合成的 `PlanContext` 上證明 | `test_ac5_the_pre_send_check_takes_every_output_and_refuses_a_source_without_ev_road`（`planner.run._check_configuration`——`start_plan` 在 UNDERSTAND 之前呼叫的那個函式——與 `check_tool_evidence("snapshot", …)` 接受 `events_for` 的全部 50 種輸出；對照：有來源而沒有 Evidence 的 `RoadEventsInput` 經 `start_plan` 以 `CL-PLN-16` 的 ValueError 拒絕，transport 0 次呼叫）；以下三個測試經 `start_plan` 完整執行（PLN-6 的合成世界：`test_integration_pln.context`、腳本化的 Planner），UNDERSTAND 都被呼叫，結果都通過 `plan.validate_plan_response` 與座標掃描（`test_integration_pln.outcome_result`） | PASS |
| (5) H-4 | 規則 4 對 `source_available=False` 是 UNKNOWN | `test_ac5_without_a_source_the_run_passes_the_check_and_rule4_is_unknown`（每個候選的規則 4 是 UNKNOWN `R4_NO_SOURCE`、沒有 `evidence_ids`；沒有 `FEASIBLE` 的候選，推薦的是 `CONDITIONAL`；結果中沒有 `EV-ROAD`）；`test_ac5_a_scenario_without_an_event_on_that_route_is_unknown_in_the_run`（情境只有他路線當日的事件：沒有來源，規則 4 是 `R4_NO_SOURCE`） | PASS |
| (5) H-3 H-4 | 規則 4 對 `closure` 是 FAIL | `test_ac5_a_simulated_event_passes_the_check_and_rule4_is_fail[2]`（`closure` 與 `control`；路線代號取自同一合成世界的無來源執行；他路線同日的事件不計入；每個候選的規則 4 是 FAIL `R4_ROAD_EVENT`、`evidence_ids = ["EV-ROAD"]`，候選都是 `INFEASIBLE`，結果是 `infeasible`；結果中的 `EV-ROAD` 恰為 `events_for` 給的那一份，`source_type = simulated`、`simulated = true`） | PASS |
| §5.0 | 測試沒有網路 | autouse `no_network`（`socket.socket.connect`、`create_connection`、`getaddrinfo` 一律失敗）；`test_no_network_guard_is_in_effect` | PASS |
| 派工 | 情境檔是合成的 | `test_the_fixture_files_are_hand_written_synthetic_scenarios`（目錄恰有三個檔；路線代號只有兩個虛構的值；日期都在 2031 年；合格的檔每筆都是 `simulated`、出處 `null`） | PASS |
| DD-SRC-2、§5.0 | 模組沒有 I/O；`sources/__init__.py` 不匯入它；用語 | `test_the_module_imports_only_what_it_needs_and_does_no_io`（匯入恰為六個；沒有 `open`、`print`、`os`、`environ`、`Path`、`socket`、`logging` 等名稱）；`test_the_sources_package_does_not_import_road_events`；`test_wording_no_claim_of_real_data_or_validation` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `parse_scenario(data: bytes) -> RoadEventScenario` | 以 `parse_strict_json` 解析，逐項檢查 §4.4；不合格拋出 `ScenarioError`（不是 bytes 時 TypeError） |
| `events_for(scenario: RoadEventScenario \| None, route_id: str, plan_date: date) -> RoadEventsInput` | §4.4：`None` 或沒有該路線該日的事件 → `no_source()`；有事件 → `RoadEventsInput(True, ((event_id, kind), …), <EV-ROAD 的模擬 Evidence>)` |
| `no_source() -> RoadEventsInput` | `RoadEventsInput(False, (), None)` |
| `RoadEventScenario(scenario_id, events)`、`RoadEvent(event_id, kind, route_id, date, source, citation)` | frozen；直接建立時也檢查各欄（D-57-11） |
| `ScenarioError` | ValueError 的子類別；固定訊息 |
| `EVENT_KINDS`、`EVENT_SOURCES`（v1 只有 `simulated`）、`SCENARIO_KEYS`、`EVENT_KEYS`、`EVIDENCE_SOURCE` | 常數 |

`EV-ROAD` 的 Evidence：`{"evidence_id": "EV-ROAD", "source": "路況事件情境檔（模擬，人工編寫）", "source_type": "simulated", "fetched_at": null, "snapshot_at": null, "built_at": null, "version": <scenario_id>, "coverage": "路線 <route_id>，<YYYY-MM-DD>", "simulated": true}`。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-57-1 | **模組不讀檔**：`parse_scenario` 收 bytes，讀檔由呼叫者（W-E2-DATA、之後的入口）進行 | §4.4 只寫定格式與 `events_for`；不讀檔使工具只在記憶體中運作，測試以 fixture 的 bytes 呼叫。屬 HOW |
| D-57-2 | **情境檔的 `route_id` 是 `RS-` 加 10 個小寫十六進位數字**，大寫拒絕 | §4.4「`RS-` 加 10 碼十六進位」；本專案的路線代號格式是 SPEC-001 §2 的小寫（`contracts/schemas.py` 的 `ROUTE_ID_BODY`，`routing/snapshot.py` 由快照代號產生）。大寫的代號不會等於任何路線的代號。見 C-1 |
| D-57-3 | **`events_for` 的 `route_id` 參數必須是 SPEC-001 §2 的路線代號**（`R\d{2}`、`RS-`／`RG-` 加 10 個小寫十六進位數字），否則 ValueError；`RG-`（目標 GPX）與 `R01` 類的路線沒有情境事件，所以沒有來源 | 情境檔只有 `RS-` 路線（§4.4）；不合格的參數明確失敗，而不是默默給出「沒有來源」 |
| D-57-4 | **`plan_date` 必須恰是 `datetime.date`**（`datetime` 與字串 TypeError） | `PlanForm.plan_date` 是 `date`；`datetime` 是 `date` 的子類別，以 `==` 比較永遠不等，會默默變成沒有來源 |
| D-57-5 | **檔中的 `date`**：ASCII 的 `YYYY-MM-DD` 且是存在的日期（`2031-02-30` 拒絕） | §4.4「`date`（`YYYY-MM-DD`）」 |
| D-57-6 | **Evidence 的內容**如第 6 節；`version` 是 `scenario_id`，`coverage` 是路線與日期，`source` 寫明「模擬，人工編寫」 | SPEC-001 4.11 與第 6 節（`EV-ROAD` 的型別是 `simulated`；時間欄位都可以是 `null`，不得虛構取得時間；`simulated = true` 一律以「模擬」標示，NFR5） |
| D-57-7 | **`events` 是空清單的情境檔接受**；它在任何路線與日期都沒有來源 | §4.4 只要求「恰有」兩個鍵，沒有要求非空；結果是 fail closed（UNKNOWN）。見 C-2 |
| D-57-8 | **`event_id` 的前綴不必等於 `scenario_id`**（例如 `RE-001` 中的 `RE-002-01` 接受） | §4.4 分別寫定兩者的語法，沒有要求對應。見 C-3 |
| D-57-9 | **`source = real` 先於出處檢查而拒絕**（有沒有出處都以「v1 不接受 real」的固定訊息拒絕）；`simulated` 的 `citation` 必須是 JSON `null`（空字串、`0`、`false` 也拒絕） | §4.4「v1 只接受 `simulated`；`real` 拒絕」；「`simulated` 時是 `null`」 |
| D-57-10 | **錯誤**：`ScenarioError`（ValueError）與 TypeError 的訊息固定，指名鍵與事件的位置，不含任何值；在 `except` 區塊之外拋出，所以沒有 `__context__` | 與 `planner/types.py`、`sources/cwa.py` 相同的原則（DD-CON-2）；情境檔的內容不會被重複輸出 |
| D-57-11 | **`RoadEvent`、`RoadEventScenario` 直接建立時也檢查**各欄與重複的 `event_id`；frozen | 使 `events_for` 收到的情境一定合格，不論它如何建立 |
| D-57-12 | **事件依檔案順序**；同一路線同一天的多筆事件全部列出 | §4.4「`events` 是 `(event_id, kind)`」；規則 4 以事件數判定 |
| D-57-13 | **匯入 `planner.types.RoadEventsInput`**：輸出就是 TL-3 的型別，它的建構會以 `plan.validate_evidence` 檢查 Evidence 並要求 `EV-ROAD` 的代號；沒有循環匯入（`sources/__init__.py` 只匯入 `fuel`）。`sources/__init__.py` 不改 | §4.4「回傳 TL-3 的 `RoadEventsInput`」；DD-SRC-2 |
| D-57-14 | **TI-PLN-TL3-1 不做**：`planner/types.py` 不收緊；`events_for` 的輸出另以 `planner.run` 的送出前檢查證明（AC(5)） | §4.4、§5.3 的排除 |
| D-57-15 | **AC(5) 的證明方式**：(a) `planner.run._check_configuration`（`start_plan` 在 UNDERSTAND 之前執行的檢查，是 `planner.run` 的既有函式，只是名稱以底線開頭）直接作用在 50 種輸出上；(b) `start_plan` 的三次完整執行，沿用 `tests/test_integration_pln.py` 的合成世界（唯讀匯入）。執行用的路線代號取自同一合成世界的無來源執行，情境在測試中以該代號寫成（仍是合成、`simulated`） | AC(5)「以 `planner.run` 的既有函式在合成的 `PlanContext` 上證明」。合成路線的代號由快照產生，不寫死在 fixture，fixture 只放虛構代號。見 C-4 |
| D-57-16 | **封路執行中的 REPLAN** 以腳本化的失敗（合成的 `RuntimeError`）代替，使結果停在 `infeasible` | 本 Ticket 驗證的是規則 4 與送出前檢查，不是重新規劃；REPLAN 失敗時的處理屬 PLN-4，已有自己的測試 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_sources_road_events.py`：**`225 passed`**；與 `tests/test_sources_fuel_val2.py` 一起：`507 passed`（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。第一次執行即全數通過；之後的修改只在測試（嚴格 JSON 的案例與其對照，第 4 節第 3 項），實作沒有因測試而修改。
- **突變**（確認測試會抓到違反）：scratchpad 的腳本把 `src/`、`tests/`、`pyproject.toml` 與 `test_plan_con1.py` 在匯入時讀取的四份公開文件（SPEC-001、`derivation-spec-con.md`、`derivation-spec-val.md`、`ui0_decision_table.md`）複製到 `…/scratchpad/src57/work/`，只在**複本**的 `road_events.py` 上逐一套用一項突變，執行 `pytest -x -q -p no:cacheprovider tests/test_sources_road_events.py`，之後還原。**主 checkout 的檔案從未被修改**：腳本在開始與結束時核對主 checkout 的 `road_events.py` SHA-256 都是 `4831b9ddbe70097d1ceadce04ca9b82a835a4e60a615a15d6b0277a53098a368`。核對：未突變的複本全數通過；哨兵突變 M0（匯入時就失敗）使執行失敗，證明測試匯入的是複本。複本還原時以 Windows 的 `write_text` 寫回，換行成為 CRLF（內容相同），所以複本結束時的 SHA-256 是 `e044f500…`，與主 checkout 不同；這只影響複本。
- 結果：**32 個突變全部被抓到**（H-4 23 個、H-3 9 個），另加哨兵 M0。第二次只執行 `-k ac5` 的 AC(5) 測試：H4-01、H4-02、H4-05、H3-01、H3-02、H3-08、H3-09 都被 AC(5) 的完整執行抓到（規則 4 變成 PASS、CL-PLN-16 的拒絕、結果中的 `EV-ROAD` 不是模擬）。證據：`…/scratchpad/src57/mutation-results.json`（SHA-256 `eaf249fa85ece233281f521f9221d76cd4c85c4028485488866876497d14e2e9`）、`mutation-results-ac5.json`（`9fdf8f44de789cac8c395ecc39235011ab26bff1554366e15a402297dc6c518f`）；腳本 `mutate.py`（`9a76707ebe55360ff44a511ff71550a6647aba904d3ec5f13242abe23e93938f`）。這些檔不進 git。

| # | 突變（H-4） | 第一個抓到的測試 |
| --- | --- | --- |
| H4-01 | 沒有情境檔時回報「有來源、沒有事件」 | AC(1)；`-k ac5`：無來源的執行（規則 4 成為 PASS） |
| H4-02 | 沒有該路線該日的事件時回報「有來源、沒有事件」（BK-5） | AC(4)；`-k ac5`：他路線的執行 |
| H4-03 | 不依路線過濾 | AC(3) |
| H4-04 | 不依日期過濾 | AC(3) |
| H4-05 | 有來源而不附 `EV-ROAD`（CL-PLN-16） | AC(3)；`-k ac5`：封路的執行 |
| H4-06 | 事件的種類被改寫 | AC(3) |
| H4-07 | 容許缺少的鍵 | AC(2) |
| H4-08 | 容許多出的鍵 | AC(2) |
| H4-09 | 移除解析器的重複 `event_id` 檢查（型別的檢查仍在，訊息不同） | AC(2) |
| H4-10 | 移除兩處的重複檢查 | AC(2) |
| H4-11 | 放寬日期的語法 | AC(2) |
| H4-12 | 不存在的日期改為一個預設日期 | AC(2) |
| H4-13 | 情境的 `route_id` 接受大寫 | AC(2) |
| H4-14 | 不檢查 `kind` 的列舉 | AC(2) |
| H4-15 | 寬鬆的 JSON（接受 BOM、重複的鍵、NaN） | AC(2) |
| H4-16 | `plan_date` 接受 `datetime` | AC(4) 的參數 |
| H4-17 | 不檢查 `route_id` 參數 | AC(4) 的參數 |
| H4-18 | 不檢查 `scenario` 參數 | AC(4) 的參數 |
| H4-19 | 事件順序顛倒 | AC(3) |
| H4-20 | 放寬 `scenario_id` 的語法 | AC(2) |
| H4-21 | 放寬 `event_id` 的語法 | AC(2) |
| H4-22 | JSON 錯誤連同輸入的片段傳出 | AC(2)（訊息與鏈結的掃描） |
| H4-23 | 錯誤訊息重複事件的內容 | AC(2)（`MARK` 的掃描） |

| # | 突變（H-3） | 第一個抓到的測試 |
| --- | --- | --- |
| H3-01 | Evidence 標成 `snapshot`（附 `snapshot_at`，`simulated = false`，仍通過 `validate_evidence`） | AC(3)；`-k ac5` |
| H3-02 | 只把 `simulated` 改成 `false` | AC(3)（`RoadEventsInput` 以 `validate_evidence` 拒絕）；`-k ac5` |
| H3-03 | `source` 文字不含「模擬」 | AC(3) |
| H3-04 | 接受 `source = real` | AC(2) |
| H3-05 | 接受 `real` 與它的出處 | AC(2) |
| H3-06 | `simulated` 事件接受非 `null` 的出處 | AC(2) |
| H3-07 | 不檢查 `source` | AC(2) |
| H3-08 | Evidence 標成 `live_api`（附 `fetched_at`） | AC(3)；`-k ac5` |
| H3-09 | Evidence 的代號改成 `EV-FORECAST` | AC(3)（`RoadEventsInput` 拒絕）；`-k ac5` |

### 8.2 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，加入本 Ticket 的檔之後）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`sources/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`（與 #55 所記相同） |
| `manifest_violations(FM-20261120-01)` | `[]` |

### 8.3 主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 04:00:46（+08:00）開始，當時 HEAD 是 `57b6d99`，工作目錄中有本 Ticket 尚未 commit 的五個檔（內容與實作 commit 相同，第 11 節的 SHA-256）、未追蹤的 zip 與另一個 Executor 的 `experiments/pln_live/results/`。
- 結果：**`13118 passed in 433.75s (0:07:13)`**，exit 0；輸出中沒有 failed、error、skipped、xfail（計數 0）。輸出檔 `…/scratchpad/src57/full-pytest.txt`（SHA-256 `2177d60d55856892088bb0ff7c044b1e7c24a92e495d777a3b8320ddf904babf`，不進 git）。
- 執行期間另一個 Executor 與 Orchestrator commit 了 `ebd83df`、`3bea652`、`370c144`（W-PLN-LIVE-RUN 的報告、worklog 與 run record，C-7），HEAD 成為 `905bd75`；本 Ticket 的實作 commit 的 parent 是 `905bd75`。
- 以前景指令啟動，180 秒後 harness 轉為背景，等待其完成通知後取得結果（C-5）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.4 範圍

- `git diff --name-only 905bd75 4f9a82f`：只有 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py` 與 `tests/fixtures/sources/` 的三個檔，都是 §5.3 列出的位置；本 worklog 在之後的 record-only commit。
- 不得修改的位置（`sources/__init__.py`、`fuel.py`、`cwa.py`、`planner/`、`validator/`、`routes/`、`routing/`、`app/`、FM-6、`experiments/`、既有測試與 fixture、`DESIGN.md`、`README.md`、`docs/`）：本 Executor 沒有改動；實作 commit 不含它們。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。測試不依賴 fixture 的換行（CRLF 的對照案例）。

### 8.5 H-4、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-4（缺漏時是 UNKNOWN 或明確錯誤，不是 PASS 或預設值）**
- 沒有情境檔（真實日期）、情境中沒有該路線該日的事件、情境的 `events` 是空的：結果都是 `RoadEventsInput(False, (), None)`，規則 4 是 UNKNOWN `R4_NO_SOURCE`（AC(1)、AC(4)、AC(5) 的兩次執行）；在 50 種組合上證明 `events_for` 的輸出不會使規則 4 成為 PASS（`R4_NO_EVENT` 不可能出現）。
- 「有來源、沒有事件」從不出現（BK-5；H4-01、H4-02）；有來源時一定附 `EV-ROAD`（R-35-SRC-1、CL-PLN-16；H4-05），並通過 `planner.run` 的送出前檢查。
- 不合格的情境檔與參數一律明確失敗（固定訊息的例外），不默默給出「沒有來源」或部分的事件（H4-07～H4-18、H4-20、H4-21）。
- 本模組不改變規則 4 的判定程式（`validator/rules.py`、`planner/evaluate.py` 未修改）。

**H-3（模擬事件的標示；用語）**
- 每一個 `EV-ROAD` 都是 `source_type = simulated`、`simulated = true`、時間欄位 `null`，`source` 寫明「模擬，人工編寫」（AC(3)、AC(5)；H3-01～H3-03、H3-08、H3-09）。
- `real` 一律拒絕，所以 v1 不會產生標為真實的事件（H3-04～H3-07）。
- 程式說明、測試與本 worklog 都把情境事件寫成模擬的資料，不寫成真實的公告；模組與測試沒有 `ETA_safe`、百分位數、降雨機率、警特報、Google Maps 或折返的陳述（`test_wording_no_claim_of_real_data_or_validation`）。AC(5) 的執行結果只說明程式對合成輸入與腳本化回覆的處理，不是 E2、E1 Lite 或語言模型的結果。

### 8.6 私有資料、網路與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- Fixture 與測試只有虛構的路線代號（`RS-00000000a1`、`RS-00000000b2`、`RS-00000000c3`、`RS-0000000000`、`RG-00000000a1`、`R01`）、2031 年的日期，以及 PLN-6 合成世界的路線代號（由合成快照產生）與其合成日期；沒有座標、GPX、騎乘資料或真實行程的日期。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；Planner 是 PLN-6 的腳本化 transport。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-3 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **情境的 `route_id` 只接受小寫十六進位**（D-57-2）。§4.4 只寫「10 碼十六進位」；依本專案的路線代號格式讀為小寫。大寫的代號不會等於任何路線，所以只影響手寫情境檔的拼寫 | Reviewer（資訊） |
| **C-2** | **空的 `events` 接受**（D-57-7）：結果在任何路線與日期都是沒有來源（fail closed）。若 DA 要求情境檔至少一筆事件，只需在解析器加一個檢查 | **Design Authority**（確認讀法；不阻擋） |
| **C-3** | **`event_id` 的前綴不必等於 `scenario_id`**（D-57-8）。§4.4 沒有要求對應；若 W-E2-DATA 需要以 `event_id` 追溯到情境檔，DA 可以要求兩者一致 | **Design Authority**（確認讀法；不阻擋） |
| C-4 | **AC(5) 的測試依賴其他模組的內部**：直接呼叫 `planner.run._check_configuration`，並唯讀匯入 `tests/test_integration_pln.py` 的合成世界（`context`、`form`、`ScriptedTransport` 等）。它們改名或改變時，本測試要跟著改（刻意如此：送出前檢查一改，本測試就會失敗） | Reviewer（資訊） |
| C-5 | **完整 pytest 被 harness 移到背景**：以前景指令啟動，180 秒後 harness 自動轉為背景工作；結果以輸出檔與完成通知取得（同 #55 的 C-8） | Orchestrator（資訊） |
| C-6 | **Issue #57 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-SRC §5.0、§5.3 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-7 | **並行的 commit**：完整 pytest 執行期間，另一個 Executor 在同一 checkout commit 了它的檔（第 8.3 節）；本 Ticket 的檔與它們不重疊 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節）；H-4、H-3 的核對範圍 | Orchestrator |
| R-2 | W-E2-DATA 以 `parse_scenario`、`events_for` 建立 BK-5 的 `road_events`（讀檔由呼叫者進行，D-57-1）；TI-PLN-TL3-1 仍未處理（排除） | Orchestrator；Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `4f9a82f`；SHA-256 是 `git show 4f9a82f:<path> | sha256sum`，LF）：
  - `src/moto_copilot/sources/road_events.py`：`4831b9ddbe70097d1ceadce04ca9b82a835a4e60a615a15d6b0277a53098a368`
  - `tests/test_sources_road_events.py`：`fef4ac95dcc6924ac6d62fd7d708906d2be54ab20e194ce3cf21aa5ccefa3de0`
  - `tests/fixtures/sources/road-events-RE-001.json`：`75f936442da5b5d84fcae6335f588f1b3d0b89ec11a6ff8b4716db37992aa54d`
  - `tests/fixtures/sources/road-events-RE-901-real.json`：`13cba904244844cbdb0fe71e89a3d1056cab3f4fd320018c2a812174a2d6e987`
  - `tests/fixtures/sources/road-events-RE-902-duplicate-event-id.json`：`f34e6481b6ce77260a9281ee4a73d333625d27ec3df0f69cd3e1ebe6e71cafb4`
- 新增：本 worklog `docs/governance/records/worklog/issue-57.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作、測試與 fixture（受審 subject）：**`4f9a82f802919d621b41976ea2ecdbef671558cd`**（parent `905bd75`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、`experiments/pln_live/results/`、run record、另一個 Executor 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`；沒有讀取、列出或搜尋 `data/`。
- 沒有修改 `sources/__init__.py`、`fuel.py`、`cwa.py`、`planner/`（含 `types.py`，TI-PLN-TL3-1 不做）、`validator/`、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/`。
- 沒有接受 `real` 的事件，也沒有真實公告的來源或 TDX。
- 沒有修改或讀取 GitHub Issue #57；沒有修改 run record；沒有碰另一個 Executor 的檔。
- 沒有執行 `experiments/` 下的既有腳本。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Targeted correction K-1（R1 之前，cycle 1；CL-SRC-5、CL-SRC-6）

### 13.1 依據與範圍

- 派工：Orchestrator，run record 事件 130（HEAD `544b148`）。契約：SPEC-SRC 第 11 節的續段 CL-SRC-5、CL-SRC-6（commit `384a7ee`；`derivation-spec-src.md` 在 `384a7ee` 的 SHA-256 `d236945cbdbc95315d2067e5ec851418d590f8690e833df68eb2d6ce3b3d73d9`），已讀全文。
- **CL-SRC-5**：空的 `events` 在契約內（fail closed）；D-57-7 不改，程式不改。
- **CL-SRC-6**：`event_id` 的前 6 個字元必須等於所屬情境檔的 `scenario_id`（`<scenario_id>-NN`），不符時整個情境檔不合格。D-57-8（前綴不必相等）**由本修正取代**。
- 範圍（CL-SRC-6 的 K-1）：只有 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py` 與本 worklog。三個 fixture 的前綴都已相符（`RE-001`、`RE-901`、`RE-902`），沒有修改。

### 13.2 修正

- `road_events.py`（+18／−3 行）：新增 `_own_event_id(event_id, scenario_id)`（`event_id[:6] == scenario_id` 且第 7 個字元是 `-`）與固定文字 `_PREFIX_RULE`。解析器在一筆事件的各欄都合格之後檢查前綴，不符時回報 `events[<k>].event_id must begin with the scenario_id of its file (CL-SRC-6)`；`RoadEventScenario` 直接建立時同樣檢查（D-57-11 的原則）。訊息只指名欄位與位置，不含任何值。模組說明與 `parse_scenario` 的說明補上這一條。其他行為不變。
- `tests/test_sources_road_events.py`（+38 行，3 個測試函式，collect 增加 14 個，共 **239 個**）：
  - `test_ac2_cl_src_6_an_event_id_of_another_scenario_is_refused[10]`：五個語法合格但前綴是其他情境的 `event_id`（`RE-002-01`、`RE-010-01`、`RE-100-01`、`RE-901-02`、`RE-000-04`）× 第一與最後一筆：`ScenarioError`，訊息恰為上述固定文字，不含該值，沒有鏈結。
  - `test_ac2_cl_src_6_an_event_id_with_its_own_prefix_is_accepted[3]`：同一組事件改成 `RE-001`、`RE-002`、`RE-999` 並使用相符的前綴：接受；三個 fixture 的前綴都相符。
  - `test_ac2_cl_src_6_a_scenario_built_directly_checks_the_prefix_too`：直接建立時，不符拒絕、相符接受。traceback 會顯示測試本身含該值的原始碼行，所以這一案以訊息與 `repr` 核對值不出現。

### 13.3 Self-verification

- `tests/test_sources_road_events.py`：**`239 passed`**；與 `tests/test_sources_fuel_val2.py` 一起：`521 passed`。第一次執行有 1 個失敗，是新測試本身的問題（traceback 的掃描抓到測試自己的原始碼行，見上），實作沒有因此修改。
- **K-1 的突變**（只在 scratchpad 的複本，方法同第 8.1 節；主 checkout 的 `road_events.py` 在開始與結束時的 SHA-256 都是 `e4bd9e1d86cd6dab3b20054543c7a31a1213f4c2a0340e909df080e489eebbeb`）：**6 個全部被抓到**。

| # | 突變（CL-SRC-6） | 第一個抓到的測試 |
| --- | --- | --- |
| K1-01 | 移除解析器的前綴檢查（型別的檢查仍在，訊息不同） | 前綴不符的拒絕（訊息完全相等） |
| K1-02 | 兩處的前綴檢查都移除 | 前綴不符的拒絕 |
| K1-03 | 只比較前 5 個字元 | 前綴不符的拒絕（`RE-002-01` 與 `RE-001`） |
| K1-04 | 訊息重複 `event_id` | 前綴不符的拒絕（值的掃描） |
| K1-05 | 檢查過嚴（只接受 `RE-001`） | 前綴相符的接受（`RE-002`） |
| K1-06 | 直接建立時不檢查前綴 | 直接建立的測試 |

- **回歸**：以修正後的程式重跑第 8.1 節的 32 個突變與哨兵 M0：**33 個全部被抓到**（未突變的複本全數通過）。
- 證據（不進 git）：`…/scratchpad/src57/mutation-results-k1.json`（SHA-256 `11eb73bcdd1596ec051534b5ce1c8a076a8c20350594ad547cfa3dba043f0507`）、`mutation-results-k1-rerun.json`（`0d2ea34f3f032a8aa739bee370f3b77c789ef0a8da31a25f12042a55514461b4`）；腳本 `mutate_k1.py`（`9355f4c8ae8e19577d34bd691a6dedf0f5a6b0fb66c10c2b8295927df048ba2d`）。
- FM-6：`code_fingerprint` 仍是 16 個檔，與 `FM-20261120-01` 完全相同，`manifest_violations` 是 `[]`。私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。沒有網路，沒有讀 `.env` 或 `data/`。
- **完整 pytest**：主 checkout、既有的 `.venv`，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 04:31:34（+08:00）開始，當時 HEAD `544b148`，工作目錄中有 K-1 尚未 commit 的兩個檔（內容與 K-1 的 commit 相同）、SRC-2 Executor 當時尚未 commit 的 `experiments/cwa_probe/`、`tests/test_cwa_probe.py`（之後由它 commit）與未追蹤的 zip：**`13246 passed in 471.90s (0:07:51)`**，exit 0；輸出中沒有 failed、error、skipped、xfail（計數 0）。輸出檔 `…/scratchpad/src57/full-pytest-k1.txt`（SHA-256 `278db6f1e556d774a37f210f700e382b668a0d0d570e43d03ed7d9c9c1e81818`，不進 git）。以前景指令啟動，180 秒後 harness 轉為背景，等待其完成通知後取得結果（C-5）。執行期間其他角色 commit 了 `23c4541`、`9dc4b77`（CL-SRC-7～CL-SRC-10，屬 SRC-2，不涉及 SRC-3）、`392ab46`，HEAD 成為 `392ab46`（C-7）

### 13.4 Concerns 的現況

| # | 現況 |
| --- | --- |
| C-2 | **已解決（在契約內）**：CL-SRC-5；D-57-7 不改，程式不改 |
| C-3 | **已解決**：CL-SRC-6 要求前綴相等；K-1 依此修正（D-57-8 由本修正取代） |
| C-1、C-4 | 不變，交 Reviewer（資訊） |
| C-5、C-6、C-7 | 不變（資訊） |

### 13.5 Binding、artifacts、commit

- 同一 agent（`a4fcc78df190bfd4a`）續接；自我觀測見 在 commit 本 worklog 之前觀測到 {(`claude-opus-5-5`, `high`): 187 則}，只有一個元素。沒有派工 subagent。
- K-1 之後的檔（SHA-256 是 commit 中的內容，LF）：`src/moto_copilot/sources/road_events.py` `e4bd9e1d86cd6dab3b20054543c7a31a1213f4c2a0340e909df080e489eebbeb`（之前 `4831b9dd…`）；`tests/test_sources_road_events.py` `ce08aafbfd6ff52f61d93347edb12e37c44fbb98f23407b865b02ed33e5d98e8`（之前 `fef4ac95…`）；三個 fixture 不變。
- Commit（本機，不 push）：K-1 的程式與測試 **`92c3719f8f56ec8e670b0d368742822bbf5fb250`**（parent `392ab46`）（`git commit --only -- src/moto_copilot/sources/road_events.py tests/test_sources_road_events.py`）；本 worklog 的更新是之後的 record-only commit（hash 由 return 記錄）。沒有 stage zip、`experiments/cwa_probe/`、`tests/test_cwa_probe.py` 或其他檔。
- **受審 subject**：實作 commit `4f9a82f` ＋ K-1 的修正 commit（上一項）；受審的狀態是 K-1 的 commit。

## 14. 結案（P8）

依 Orchestrator 的 P8 要求（R1 PASS 之後；record-only）。本節只記錄已發生的結果，不改變第 1～13 節。

### 14.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Round | R1，cycle 1（Ticket independent audit；不是 SIA） |
| Reviewer | `primary_reviewer`：agy，`gemini-4-neon-medium`（Bindings m8／m9 的 preferred）。派工是 run record 事件 134；session 層級的 binding 證據由派工者依 Bindings 第 3.3 節核對並記入 run record（audit record 的 NV-1；本 Executor 沒有核對它） |
| 紀錄 | `docs/governance/records/audit/issue-57-c1-r1.md`，commit `d67f30d`，SHA-256 `24d3da7e77dd2c25929ceba0947f024916250332cb933838cf923c77afa41cee`（`git show d67f30d:<path> \| sha256sum`） |
| Verdict | **PASS** |
| Findings | blocking 0、non-blocking 0 |
| AC 與 CL | AC(1)～(5)、CL-SRC-1／5／6 與排除項都判為 PASS（audit record 第 3 節） |
| H-4、H-3 | audit record 第 4 節：兩者都通過 |
| Reviewer 自己的突變 | 10 個獨立突變全部被抓到，另有對照與哨兵（audit record 第 2.3 節） |
| Audit 的 NOT VERIFIED | NV-1：agy 的 session binding（派工者）；NV-2：完整 pytest（Reviewer 只執行 `tests/test_sources_road_events.py`，兩輪各 `239 passed`；完整套件由派工者另外執行並記入 run record）；NV-3：私有資料、真實公告的來源與 W-E2-DATA 的跨檔整合（acceptor／下游的 work item） |

本 Executor 沒有寫、改或篩選 audit record；上表依它的原文轉記。

### 14.2 最終的受審 subject

**`92c3719`**＝實作 commit `4f9a82f`（`src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`、`tests/fixtures/sources/` 的三個檔）＋ K-1 的修正 `92c3719`（CL-SRC-6 的前綴檢查）。之後的 `8bfb41b`、`ba598c6` 與本節的 commit 只改本 worklog（record-only，Bindings 第 7 節）。Reviewer 在 detached HEAD `d82b7fa` 審查；`92c3719`..`d82b7fa` 與 `92c3719`..`d67f30d` 之間沒有 SRC-3 的程式、測試或 fixture 變更（`git diff --name-only` 是空的）。

| 檔 | SHA-256（`git show 92c3719:<path> \| sha256sum`，LF） |
| --- | --- |
| `src/moto_copilot/sources/road_events.py` | `e4bd9e1d86cd6dab3b20054543c7a31a1213f4c2a0340e909df080e489eebbeb` |
| `tests/test_sources_road_events.py` | `ce08aafbfd6ff52f61d93347edb12e37c44fbb98f23407b865b02ed33e5d98e8` |
| `tests/fixtures/sources/road-events-RE-001.json` | `75f936442da5b5d84fcae6335f588f1b3d0b89ec11a6ff8b4716db37992aa54d`（等於 `4f9a82f`） |
| `tests/fixtures/sources/road-events-RE-901-real.json` | `13cba904244844cbdb0fe71e89a3d1056cab3f4fd320018c2a812174a2d6e987`（等於 `4f9a82f`） |
| `tests/fixtures/sources/road-events-RE-902-duplicate-event-id.json` | `f34e6481b6ce77260a9281ee4a73d333625d27ec3df0f69cd3e1ebe6e71cafb4`（等於 `4f9a82f`） |

### 14.3 Concerns 的最後狀態

| # | 最後狀態 | 依據 |
| --- | --- | --- |
| C-1 | **在契約內**：情境的 `route_id` 只接受小寫十六進位，與 SPEC-001 §2 及 `contracts/schemas.py` 的路線代號格式一致；拒絕大寫是 fail closed | R1 第 5 節 |
| C-2 | **已解決（在契約內）**：空的 `events` 接受，fail closed；D-57-7 不改 | CL-SRC-5 |
| C-3 | **已解決**：`event_id` 必須以所屬情境檔的 `scenario_id` 開頭；K-1（`92c3719`）實作，R1 以 M6、M7、M8 核對 | CL-SRC-6；R1 第 2.3、3 節 |
| C-4 | **在契約內**（資訊）：AC(5) 要求以 `planner.run` 的既有函式證明；`planner.run` 或 `test_integration_pln.py` 重構時同步維護本測試 | R1 第 5 節 |
| C-5 | **資訊**：兩次完整 pytest 都由 harness 在 180 秒後轉到背景，結果以完成通知與輸出檔取得（`13118 passed`、`13246 passed`） | 第 8.3、13.3 節 |
| C-6 | **資訊**：Issue #57 的遠端內文沒有由本 Executor 讀回；R1 記錄內文雜湊與 run record 所記一致 | R1 檔首 |
| C-7 | **資訊**：並行的 commit 都沒有動到 SRC-3 的檔 | 第 8.3、13.3、14.2 節 |

### 14.4 交接的 tracked items

| ID | 內容 | 對象 | 依據 |
| --- | --- | --- | --- |
| TI-57-1 | W-E2-DATA 的情境檔：`events` 可以是空清單，結果是沒有來源（規則 4 UNKNOWN）；有封路或管制題時，以 BK-5 的跨檔核對確認情境有對應的事件，SRC-3 不另加規則 | W-E2-DATA（derivation 與實作） | CL-SRC-5 |
| TI-57-2 | W-E2-DATA 的情境檔：每一個 `event_id` 必須是所屬檔的 `<scenario_id>-NN`，否則 `parse_scenario` 拒絕整個檔；`event_id` 因此在所有情境檔之間唯一，可以追溯回來源檔（NFR1） | W-E2-DATA（derivation 與實作） | CL-SRC-6 |
| TI-57-3 | 讀檔由呼叫者進行（`parse_scenario` 收 bytes，D-57-1）；TI-PLN-TL3-1（型別層收緊 `RoadEventsInput`）仍未處理 | W-E2-DATA；Design Authority | D-57-1；§5.3 的排除 |

另：`sources/road_events.py` 屬 E2 的 EF-6，依 DD-SRC-2 在第二階段進入 E2 的凍結清單；本 Ticket 不處理。

### 14.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

- 真實路況公告的來源與 TDX：不在 v1（`real` 一律拒絕）。
- E2 的凍結資料（BK-5 的 `road_events`）：W-E2-DATA，尚未進行。
- 本 Ticket 的測試結果只說明程式對合成輸入與腳本化回覆的處理，不是 E2、E1 Lite 或語言模型的結果。

### 14.6 Binding 與紀錄

- 同一 agent（`a4fcc78df190bfd4a`）續接，只修改本 worklog；沒有派工 subagent，沒有網路，沒有讀 `.env` 或 `data/`。自我觀測（寫本節時）{(`claude-opus-5-5`, `high`): 193 則}，只有一個元素。
- 本節的 commit 以 `git commit --only -- docs/governance/records/worklog/issue-57.md`；hash 由 return 記錄。
