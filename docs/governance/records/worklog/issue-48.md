# Worklog — Issue #48（E2-2）：題庫、標準答案與凍結資料的格式（`experiments/e2/bank.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-2（GitHub Issue #48），SPEC-E2 v1 的第二張 Ticket，cycle 1；cycle 2 的 correction 見第 13 節 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 18 是 cycle 1 的派工，事件 23～27 涵蓋 cycle 2；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（E2 的題目與標準答案的格式，判定 3.3 第 2 項）、**H-2**（題庫進版控、題目文字會送給語言模型；格式不得容納座標或私有路徑，判定 3.2 第 3、4 項） |
| 狀態 | **DONE_WITH_CONCERNS**（實作、測試與 self-verification 完成；concerns 見第 10 節，沒有阻擋的事項）。cycle 1 的 R1 是 PASS（`audit/issue-48-c1-r1.md`）；cycle 2 的修正（第 13 節）是 **DONE_WITH_CONCERNS**，R2 尚未進行 |
| 起點 | branch `oc1-run7-e2`，HEAD `6aa4ac8`（本 worklog 的 BASE）。`git status --short`：只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | **`99786a5`**（`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/` 的 13 個檔）。本 worklog 在之後的 record-only commit（orch-default §7 P7）。cycle 2 的受審 subject 是 **`1e3d2c8`**（第 13 節） |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #48。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 6aa4ac8:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`，commit `a6af290`（`git diff --quiet a6af290 6aa4ac8 -- <該檔>` → exit 0） | `e7b471037f338b0c074b51bb3a1773fb16424e2064a45449dd5a5e40b090f0cd` |
| Clarification（CL-E2-2） | `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md` | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| Clarification（CL-E2-3～CL-E2-5） | `docs/governance/records/decisions/decision-20261127-e2-obs-nc-qda.md` | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| Ticket | GitHub Issue #48：SPEC-E2 §6.0＋§6.2＋引用行 | Body UTF-8 SHA-256 `903a662a617f8d315113de94ba58a7a4f7559e64f0de05387e3041c93bcba1c8`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路；C-8），以 SPEC-E2 §6.0、§6.2 的原文工作 |

適用於 E2-2 的契約內容：§5 的 BK-1～BK-7、DD-E2-3、DD-E2-4、DD-E2-5(1)、EM-4（`counts`）、EM-7、EM-8、OR-7（`freeway_check` 的結果與方法）；§6.0 的 E-1～E-8 與禁令；§6.2 的範圍、AC(1)～(7)、排除與高風險類別；§14 的 **CL-E2-4**（`hand_values` 另記 `safe_duration_norest_s`、`typ_duration_norest_s`，新增 **AC(8)**）與 CL-E2-3 (3)（E2 的 Profile 的油箱容量與平均油耗不得是 `null`）。CL-E2-2、CL-E2-5 寫明 E2-2 不變。

**派工的追加限制**：只新增或修改 `experiments/e2/bank.py`、`tests/test_e2_*.py`、`tests/fixtures/e2/` 與本 worklog；`bank.py` 只匯入標準函式庫與 `moto_copilot.contracts`；fixture 只用合成值，座標在 0°N 0°E 附近；不讀、不列出、不搜尋 `data/` 與 `.env`；不執行 `experiments/` 的既有腳本；沒有網路、API、LLM 或 GitHub 寫入；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a35e72ce94bbb7b61`（`agent-a35e72ce94bbb7b61.meta.json` 的 `agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，撰寫本 worklog 時（worklog commit 之前）assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，122 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-2 的檔案與 §6.0 允許的位置）：

- `experiments/e2/bank.py`（1285 行）。
- `tests/test_e2_bank.py`（85 個測試函式，collect 為 **614 個測試**）。
- `tests/fixtures/e2/`：`E2-BANK-v1.json`、`E2-KEY-v1.json`、`E2-PILOT-v1.json`、`E2-PROFILE-v1.json`、`E2-VOCAB-v1.json`、`bundle-DB-01.json`～`bundle-DB-06.json`、`catalog-RS-0a1b2c3d4e.json`、`catalog-RS-5f6e7d8c9b.json`（共 13 個檔）。

**沒有修改**：`src/`（含 FM-6 的 16 個檔）、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、`experiments/e2/ANALYSIS_PLAN.md`、`tests/test_e2_analysis_plan.py` 與其他既有測試、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除（§6.2）**：`planner.guard` 與 `outgoing_problem` 的呼叫（E2-3 的凍結腳本）；OR-4、OR-5 的判定（E2-4）；正式題庫的內容（W-E2-BANK）。對應地，`bank.py` 不核對 `expected_status` 與 `expected_rules` 是否一致、`missing_items` 是否與凍結資料一致、題目是否時間不變（`test_h3_freeze_conditions_are_not_overridden_by_the_format` 證明格式不替 OR-5 作判定）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示、Bindings m7 的檔首與第 2.5、2.6、3.6、7 節；SPEC-E2 全文（第 1～14 節）；兩份 QDA record（obs-nc 全文；number-consistency 中涉及 E2-2 與 BK-\* 的各行）；`decision-20261117-high-risk-categories.md` 第 3.2、3.3、5 節；run record 事件 17、18；worklog `issue-47.md`（格式）；`DESIGN.md` §4.2、§6.3（唯讀）；`docs/spec/SPEC-001-plan-schema.md` 4.8、4.11、第 6 節、7.13；`docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` 3.1；原始碼（唯讀）：`contracts/__init__.py`、`schemas.py`、`validate.py` 的 `validate_route_catalog`、`freeze_manifest.py` 的檔首與公開函式、`planner/types.py` 的 TL-1～TL-3、`planner/profile.py`、`planner/form.py`、`planner/llm/privacy.py` 的檔首與 `FORBIDDEN_KEYS`、`plan/schema.py` 的 Evidence、`plan/tables.py` 的 TB-4、TB-5、`sources/fuel.py` 的檔首（FU-1～FU-8）、`routes/checkpoints.py` 的檔首與 `RouteCatalog`；`tests/test_e1_metrics.py`、`tests/test_e2_analysis_plan.py`（測試樣式）。
2. 撰寫 `experiments/e2/bank.py`（第 5、7 節）。
3. 以暫存目錄的產生腳本寫出 `tests/fixtures/e2/` 的合成資料（第 8.7 節），以暫存腳本確認這組資料沒有違反，再撰寫 `tests/test_e2_bank.py`。
4. Self-verification（第 8 節）：新測試、12 個突變、FM-6、匯入閉包、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit `99786a5`（實作、測試與 fixture）；之後新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

測試檔：`tests/test_e2_bank.py`（commit `99786a5`；`[n]` 是 parametrize 的案例數）。共 **614 個測試**，單獨執行 `614 passed`，在第 8.3 節的完整 pytest 中全部 PASS。合格的合成資料是 `tests/fixtures/e2/` 的一整組；每個測試複製一份再加上一個違反。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合成的合格題庫、標準答案、凍結資料檔、Profile、詞彙檔沒有違反 | `test_ac1_valid_synthetic_set_has_no_violation`；`test_ac1_readers_accept_every_valid_fixture_file` | PASS |
| (1) | 每一個鍵缺少時被拒絕 | `test_ac1_every_missing_key_is_refused[125]`（24 種封閉紀錄的每一個鍵，見第 7 節 D-48-1） | PASS |
| (1) | 出現未知的鍵時被拒絕 | `test_ac1_an_unknown_key_is_refused[24]`（也確認訊息不重複該鍵） | PASS |
| (1) | 列舉之外的值被拒絕 | `test_ac1_a_value_outside_its_enum_is_refused[72]`（18 個列舉欄位 × 4 種值）；`test_ac1_a_bank_question_id_outside_its_grammar_is_refused[7]`、`test_ac1_a_pilot_question_id_outside_its_grammar_is_refused[4]`、`test_ac1_other_question_fields_outside_their_grammar_are_refused[9]`、`test_ac1_a_scenario_value_twice_is_refused` | PASS |
| (1) | 時間不是 `+08:00` 時被拒絕 | `test_ac1_a_time_that_is_not_plus_8_is_refused[56]`（8 個時間欄位 × 7 種寫法：`+09:00`、`Z`、沒有時區、沒有秒、小數秒、空白分隔、不存在的日期）；`test_ac1_plan_date_must_be_a_date_and_carry_the_departure`；`test_ac1_the_window_must_be_open[2]`；`test_ac1_a_window_over_24_hours_is_refused` | PASS |
| (1) | `start_fuel_pct` 超出 0–100 時被拒絕 | `test_ac1_start_fuel_pct_outside_0_to_100_is_refused[10]`；邊界接受 `test_ac1_start_fuel_pct_0_to_100_is_accepted[5]` | PASS |
| (1) | `question_id` 重複時被拒絕 | `test_ac1_a_duplicate_question_id_is_refused`（題庫、標準答案、Pilot） | PASS |
| (1) 補充 | 型別錯誤只產生違反訊息，不拋出例外 | `test_ac1_wrong_types_give_violations_not_exceptions[24]`（每個鍵 × 9 種型別錯誤的值） | PASS |
| (2) | `question_type` 是 `real_trip` 時被拒絕（DD-E2-3） | `test_ac2_question_type_real_trip_is_refused`；`test_ac2_only_simulated_scenario_is_a_question_type` | PASS |
| (3) | `N_total` 為 11 與 16 被拒絕；12、15 接受 | `test_ac3_n_total_outside_12_to_15_is_refused[4]`（11、16、0、1）；`test_ac3_n_total_12_to_15_is_accepted[4]`（12～15） | PASS |
| (3) | `N_weather_sim` 為 4 被拒絕、3 接受 | `test_ac3_n_weather_sim_4_is_refused_and_3_is_accepted` | PASS |
| (3) | 沒有預期 `INFEASIBLE` 時被拒絕 | `test_ac3_no_expected_infeasible_is_refused`；另 `test_ac3_no_expected_feasible_is_refused`、`test_ac3_one_expected_feasible_of_either_kind_is_enough[2]` | PASS |
| (3) | 有 `round_trip` 而缺任一種必備的規則 3 題時被拒絕 | `test_ac3_round_trip_without_the_rule3_fail_question_is_refused`；`test_ac3_round_trip_without_the_missing_forecast_question_is_refused`；`test_ac3_a_rule3_unknown_without_a_missing_forecast_is_not_the_required_question`；`test_ac3_a_one_way_rule3_question_does_not_count_for_the_round_trip`；沒有來回題時不要求：`test_ac3_without_round_trip_the_required_questions_are_not_needed` | PASS |
| (3) | `n_total = n_weather_real + n_weather_sim` | `test_ac3_counts_are_computed_and_n_total_is_real_plus_sim`（EM-4 `counts` 的六個值）；`test_ac3_counts_refuses_an_invalid_bank`；`test_ac3_key_must_answer_this_bank` | PASS |
| (4) | 沒有封路或管制情境卻有 `source_available = true` 時被拒絕 | `test_ac4_an_event_source_without_closure_or_control_scenario_is_refused`；反方向：`test_ac4_a_closure_or_control_scenario_needs_its_simulated_event[3]` | PASS |
| (4) | `weather` 不是 `null` 時被拒絕 | `test_ac4_weather_not_null_is_refused` | PASS |
| (4) | 項目缺 `origin` 時被拒絕 | `test_ac4_an_item_without_origin_is_refused[3]`（`dusk`、`stations`、`road_events`） | PASS |
| (4) | 要加油的題目中站的營業時間只涵蓋一部分時段時被拒絕 | `test_ac4_a_refuel_question_with_partial_station_hours_is_refused[4]`（晚開、早關、兩段相接、全天不營業）；接受：`test_ac4_a_refuel_question_with_no_hours_or_full_hours_is_accepted[3]`、`test_ac4_a_missing_hours_key_is_no_hours_data`；不要加油時不限制：`test_ac4_partial_hours_are_allowed_when_no_refuel_is_needed`；「要加油」的判定：`test_ac4_requires_refuel_follows_the_distance_part_of_rule_2`（D-48-11） | PASS |
| (5) | `missing_items` 含 `road_events` 時被拒絕 | `test_ac5_missing_items_with_road_events_is_refused`；`test_ac5_missing_items_are_a_subset_of_three_items_without_repetition` | PASS |
| (6) | 以 `parse_strict_json` 解析：重複的鍵、非有限數、BOM 被拒絕 | `test_ac6_strict_json_refuses_duplicates_non_finite_numbers_and_bom[49]`（7 個讀取函式 × 重複的鍵、`NaN`、`Infinity`、`-Infinity`、`1e999`、BOM、非 UTF-8）；`test_ac6_the_readers_use_parse_strict_json` | PASS |
| (7) | AST 檢查：本模組只匯入標準函式庫與 `moto_copilot.contracts` | `test_ac7_module_imports_only_the_standard_library_and_moto_copilot_contracts`（匯入集合恰為 10 個名稱，皆在 `sys.stdlib_module_names` 或 `moto_copilot.contracts` 之下）；`test_ac7_module_has_no_dynamic_import`；`test_ac7_import_closure_has_no_product_module_or_anthropic`（新的 `-I` 直譯器載入 `bank.py` 後，`sys.modules` 中的 `moto_copilot` 模組只有 `moto_copilot` 與 `moto_copilot.contracts.*`，沒有 DD-E2-5(1) 所列的模組與 `anthropic`） | PASS |
| (8) | `hand_values` 缺兩個新值、不是正整數秒、或大於對應的預設休息值時被拒絕（CL-E2-4） | `test_ac8_hand_values_without_a_no_rest_value_is_refused[2]`；`test_ac8_hand_values_that_are_not_positive_integer_seconds_are_refused[28]`（4 個值 × `0`、`-1`、`1.5`、`3600.0`、`true`、`"3600"`、`null`）；`test_ac8_a_no_rest_value_above_its_default_rest_value_is_refused[2]`；相等與較小時接受：`test_ac8_a_no_rest_value_equal_to_or_below_its_default_rest_value_is_accepted[2]`；Pilot 同一規則：`test_ac8_the_pilot_answers_have_the_same_rule` | PASS |
| 範圍：BK-4 細節 | `rule3_table`、`town_record_ref`、`freeway_check`（OR-7）、`oracle_confirmation` 的容器 | `test_bk4_rule3_table_structure[23]`；`test_bk4_rule3_table_accepts_unmapped_segments_and_null_pop`；`test_bk4_rule3_table_agrees_with_the_trip_type`；`test_bk4_or7_a_freeway_route_or_one_not_checked_is_not_used[2]`；`test_bk4_town_record_ref_holds_a_bare_file_name_only[9]`；`test_bk4_town_record_ref_sha256_is_64_lowercase_hex[4]`；`test_bk4_oracle_confirmation_container` | PASS |
| 範圍：BK-5 細節 | TL-1～TL-3 的欄位、Evidence（SPEC-001 4.11、S7）、`origin` 與模擬標示（NFR5） | `test_bk5_bundle_structure[22]` | PASS |
| 範圍：BK-6 | 路線目錄檔的結構、跨檔核對（同一路線同一份站清單、`station_snapshot_version`、`trip_type` 等於凍結路線、`rule3_table` 與路線目錄一致） | `test_bk6_catalog_structure[6]`；`test_bk6_catalog_messages_do_not_echo_contract_2_values`；`test_bk6_cross_file_checks[10]`；`test_bk6_trip_type_must_equal_the_frozen_route`；`test_bk6_catalog_file_name` | PASS |
| 範圍：BK-7 | Profile 的欄位（CL-E2-3 (3)）、詞彙檔 | `test_bk7_profile_fields[14]`；`test_bk7_profile_default_breaks_may_be_null`；`test_bk7_profile_with_null_tank_is_refused_by_the_data_check`；`test_bk7_vocabulary_structure[13]` | PASS |
| 範圍：BK-1、EM-8 | 檔名與檔內 id、讀取失敗、規則 T／B | `test_bk1_the_id_inside_a_tracked_file_is_its_file_name[5]`；`test_bk1_a_missing_file_is_refused[7]`；`test_bk1_a_structurally_invalid_file_is_refused_by_its_reader`；`test_em8_tracked_files_use_rule_t_and_data_files_use_rule_b` | PASS |
| 範圍：BK-3 不需要產品模組的部分 | `text` 不超過 `FREE_TEXT_MAX_CHARS`；沒有騎士指定的休息 | `test_bk3_text_length_limit_is_the_product_limit`（常數等於 `planner.form.FREE_TEXT_MAX_CHARS`，1000 接受、1001 拒絕；`MAX_WINDOW` 等於 `planner.form.MAX_WINDOW`）；`test_bk3_questions_hold_no_rider_break_field` | PASS |
| E-1 | pytest 全數通過；不新增 xfail／skip | 第 8.3 節 | 見第 8.3 節 |
| E-3、E-4 | 合成資料；沒有網路與 LLM | 第 8.7 節；autouse 的 `no_network` fixture 使任何 socket 連線失敗 | PASS |
| E-5 | 既有測試保持通過，沒有修改 | 第 8.3、8.4 節 | 見第 8.3 節 |
| E-6 | H-3、H-2 的 self-verification | 第 8.5、8.6 節 | 符合 |
| E-7 | 用語 | `test_h3_the_module_states_its_limits_and_holds_no_result`；第 8.6 節 | PASS |
| E-8 | `git diff --name-only` 只有 §6.0 允許的位置 | 第 8.4 節 | 符合 |
| FM-6 | 不觸及 | 第 8.2 節 | 符合 |

## 6. 格式總覽（`bank.py` 的定義）

| 檔案（BK-1） | 頂層（封閉） | 內容 | 雜湊規則（EM-8） |
| --- | --- | --- | --- |
| `E2-BANK-v<N>.json` | `bank_id`（＝檔名）、`questions` | BK-2 的 13 個鍵；清單的順序是固定的執行順序 | T |
| `E2-KEY-v<N>.json` | `key_id`（＝檔名）、`bank_id`、`answers`、`oracle_confirmation` | BK-4 的 8 個鍵；`hand_values` 4 個值（CL-E2-4） | T |
| `E2-PILOT-v<N>.json` | `pilot_id`（＝檔名）、`questions`、`answers` | 同 BK-2、BK-4，`question_id` 是 `P[0-9]` | T |
| `E2-PROFILE-v<N>.json` | RiderProfile 的 8 個欄位；`version`＝檔名 | BK-7 | T |
| `E2-VOCAB-v<N>.json` | `vocabulary_id`（＝檔名）、`options` | PlaceOption 的 5 個欄位 | T |
| 凍結資料檔（檔名不限） | `bundle_id`、`dusk`、`stations`、`road_events`、`weather` | BK-5：TL-1～TL-3 加 `origin`；`weather` 是 `null` | B |
| `catalog-<route_id>.json` | `route`、`route_segments`、`checkpoints`、`station_snapshot_version` | BK-6：`routes.RouteCatalog` 的四個欄位 | B |

## 7. Decisions and assumptions

SPEC-E2 第 5.3 節列出了各檔的欄位與內容，下列細部的 JSON 形狀與語法由本 Executor 依契約選定（Implementation Profile §3 的 HOW）。凡是之後的 Ticket（E2-3、E2-4）或 W-E2-\* 會依賴、而 SPEC 沒有逐字寫定的，都另列為第 10 節的 concern。

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-48-1 | **檔案的頂層**：題庫、標準答案、Pilot、詞彙檔各有一個 id 欄位，值必須等於檔名（`E2-BANK-v<N>` 等，`N` 不以 0 開頭）；Profile 的 `version` 就是 `E2-PROFILE-v<N>`。標準答案另記它所回答的 `bank_id`。`oracle_confirmation` 在標準答案的頂層（BK-4「另有」） | BK-1 的檔名與封閉鍵集合；CL-E1-11 的「檔名恰為 id」同一做法；`bank_key_violations` 以 `bank_id` 綁定兩檔 |
| D-48-2 | **時間的語法**：`YYYY-MM-DDTHH:MM:SS+08:00`（不接受其他時區、`Z`、沒有時區、沒有秒、小數秒），並以 `datetime.fromisoformat` 確認日期存在；`plan_date` 是 `YYYY-MM-DD` | BK-2「`+08:00`」；`contracts.schemas` 的 `+08:00`；封閉語法 |
| D-48-3 | **`bundle_id` 是 `DB-[0-9]{2}`**；凍結資料檔的檔名不在本格式（EM-4 的 `data_bundles` 另記 `file`）。fixture 用 `bundle-<bundle_id>.json` | SPEC 沒有給語法；EM-7 要求封閉語法 |
| D-48-4 | **`rule3_table`** ＝ `{segments, forecast}`。`segments` 是路線目錄的每個路段一列（`seg_index` 等於位置，`cum_length_m` 遞增，`after_turnaround`，`towns`＝鄉鎮代號的非空清單或 `null`，`null` 時 `town_null_reason` 是 `outside_boundaries`／`no_forecast_location`）；`forecast` 是鄉鎮代號 → 預報時段清單（`start`、`end`、`pop`：0–100 的整數或 `null`），時段依序且不重疊；每個被引用的鄉鎮都有預報項目，沒有未被引用的鄉鎮。跨檔時，列數、`cum_length_m` 與 `after_turnaround` 必須等於凍結路線目錄的路段與折返點 | BK-4 列出的內容；一個路段多個鄉鎮（OR-3、SPEC-001 7.13 第 2 項）；兩種對應失敗的原因（7.13 第 3 項）；PoP 的整數百分比（SPEC-001 4.8 `pop_pct`）。「超出涵蓋區間」以沒有涵蓋窗的時段表示，由 E2-4 判定 |
| D-48-5 | **鄉鎮代號的語法** `[0-9A-Za-z][0-9A-Za-z-]{0,31}`（不含小數點與空白，不會寫成座標） | 界線檔與代號的來源未定（SB-3、W-E2-TOWN）；H-2 |
| D-48-6 | **`town_record_ref`** ＝ `{file, sha256, manual_check}`：W-E2-TOWN 紀錄的檔名（只能是不含目錄、磁碟代號、`..`、`:` 的檔名，且不是 GPX／FIT）、64 位小寫十六進位 SHA-256、人工核對的結果 `consistent`／`corrected`（不一致時以人工核對為準，`DESIGN.md` §6.3） | BK-4「W-E2-TOWN 的紀錄與人工核對結果」；H-2 |
| D-48-7 | **`freeway_check`** ＝ `{result, method}`：`result` 是 `no_freeway`／`has_freeway`／`unverifiable`，只有 `no_freeway` 被接受（有國道或無法核對的路線不採用）；`method` 只有 `manual_road_name_list` | OR-7（方法寫定為人工對照道路名稱與國道名稱的清單） |
| D-48-8 | **`hand_values` 的四個值都必須是正整數秒**；兩個沒有休息的值不大於對應的預設休息值 | CL-E2-4 (1)、AC(8)。CL-E2-4 只對新值寫「正整數秒」；原有兩值同樣要求整數（C-4） |
| D-48-9 | **`oracle_confirmation` 只定義容器**：非空清單，每一項是物件、有唯一的 `case_id`（`OC` 加兩或三位數字），整個結構中不得出現座標、軌跡、路徑或檔案類的鍵（`planner.llm.privacy.FORBIDDEN_KEYS` 的同一清單，以 casefold 比較），字串中不得有 GPX／FIT 檔名。案例的內部結構屬 Oracle（E2-4 的範圍「OR-8 的確認案例執行」、AC(1)） | BK-4；OR-8；H-2（標準答案進版控）。見 C-1 |
| D-48-10 | **Evidence 的核對**：`bank.py` 不能匯入 `plan`，所以只核對 SPEC-001 4.11 的 9 個欄位、TB-5 的代號（`EV-DUSK`、`EV-STATION`、`EV-ROAD`）、TB-4 的時間欄位、`simulated` 與 `source_type` 一致（S7）。`origin` 的規則：`simulated` 的項目必須有 `source_type = simulated` 的 Evidence（NFR5）；`real` 的項目若有 Evidence 必須是 `snapshot`（Snapshot Mode 沒有 `live_api`）；路況：沒有來源時 `origin = real`（TL-3 不允許 Evidence），有事件時只能是 `simulated`（SPEC-001 的 `EV-ROAD` 是 `simulated`）。完整的 V-9 等由產品在 Runner 建立 TL 物件時核對 | BK-5；SPEC-001 第 6 節；TL-1～TL-3 |
| D-48-11 | **「要加油的題目」**＝依規則 2 第 2、4 項的距離部分（OF-5），不加油時終點的油量（不加油時油量只會下降，終點最低）低於安全保留油量：`start_fuel_pct/100×tank − 路段長度總和/1000×consumption/100 < reserve_pct/100×tank`，以 `Fraction` 精確計算，等於時不算。「相關的站」＝路線目錄中 `fuel_station` 檢查點的站。「涵蓋全部」＝某一個營業時段包含整個 [`earliest_departure`, `latest_arrival`]（FU-4 以單一時段判定 OPEN）；`[]`（全天不營業）不是兩種允許的形式之一 | BK-5、AC(4)；OF-5；FU-3、FU-4 |
| D-48-12 | **路線目錄檔**＝`routes.RouteCatalog` 的四個欄位；核對 `contracts.validate_route_catalog`（訊息以固定文字取代，不重複其中的值）、`route_source = routing`、`snapshot_id` 與 `route_id` 的十位相同（FM-7）、`catalog_version` 是 `cat-` 加十位十六進位（RC-3）、路段依 `seg_index` 排序。是否等於 `build_catalog` 對凍結輸入的結果（含 `builder = rte-1`）由 E2-3 的重建比較核對 | BK-6；TI-RTE-E2-1 |
| D-48-13 | **兩種必備的來回規則 3 題**以標準答案辨認：`round_trip` 中至少一題 `expected_rules["3"] = FAIL`；至少一題 `expected_rules["3"] = UNKNOWN` 而且 `missing_items` 含 `forecast`（缺預報，不是對不到鄉鎮） | BK-3；`DESIGN.md` §6.3「來回行程規則 3 的題目」 |
| D-48-14 | **題目的時間窗**另核對 `earliest_departure` 在 `plan_date`、`latest_arrival` 晚於 `earliest_departure`、窗不超過 24 小時 | A3 的 `PlanForm` 取自題目的結構化條件（RN-4），`planner.form.check_form`（FM-2）會擋下這三種；凍結有這種題目就是缺陷。見 C-5 |
| D-48-15 | **兩個複製的常數**：`FREE_TEXT_MAX_CHARS = 1000`、`MAX_WINDOW = 24h`、`FORBIDDEN_KEYS`；測試比較它們與產品的常數相同 | `bank.py` 不能匯入 `planner`（§6.2） |
| D-48-16 | **Profile 的預設休息可以是 `null`**（RiderProfile 的型別） | BK-7 只列欄位；見 C-6 |
| D-48-17 | **Pilot 不檢查題數**（BK-3 的計數只適用於正式題庫），也沒有 `oracle_confirmation` | BK-1、BK-3；`DESIGN.md` §6.3 寫 Pilot 3 題，但 BK-\* 沒有把它列為格式的檢查 |
| D-48-18 | **讀取時接受 CRLF**（`core.autocrlf` 的工作目錄）：追蹤檔的雜湊依規則 T，CRLF 與 LF 相同 | EM-8；BK-1 的「LF」指寫入的格式 |
| D-48-19 | **詞彙檔**不比較固定選項文字（`plan.texts`）；建立 `planner.profile.PlaceVocabulary` 時（凍結腳本、Runner）才核對 | `bank.py` 不能匯入 `plan` |
| D-48-20 | **訊息不重複值**：每則訊息只寫欄位路徑（含清單位置）與規則；未知的鍵不寫鍵名；`validate_route_catalog` 的訊息以一則固定文字取代；`BankFormatError` 的文字只有違反的則數 | §6.2「訊息不重複值」；H-2 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_e2_bank.py` 單獨執行：`614 passed`（主 checkout、既有的 `.venv`）。
- **突變**（確認測試會抓到違反）：把 `bank.py` 複製到暫存目錄，逐一在原地改掉一項檢查後執行 `pytest -x tests/test_e2_bank.py`，之後以原檔還原（`cmp` 確認與原檔相同）。12 個突變全部被抓到（每個都至少 1 failed）：`N_weather_sim` 上限、`N_total` 範圍、`missing_items` 的 `road_events`、沒有休息的值大於預設休息值、加油題的營業時間、沒有情境卻有事件來源、`weather` 不是 `null`、`real_trip`、沒有預期 `INFEASIBLE`、`oracle_confirmation` 的禁用鍵、`+08:00` 的語法放寬為 `+09:00`／`Z`／無時區、`requires_refuel` 的邊界由 `<` 改為 `<=`。
- 撰寫過程中的修正：第一版測試中 `_resize` 在 0 題時索引越界（測試本身的問題，已修正）；一個「型別錯誤一律被拒絕」的斷言對合法值（例如 `start_fuel_pct = 1`、`pop = null`）不成立，改為只斷言「不拋出例外、回傳訊息清單」。`bank.py` 在 commit 前沒有因測試而修改。

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（`99786a5` 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`（SPEC-E2 檔首記為 `5fe7160c…829c`） |
| `manifest_violations(FM-20261120-01)` | `[]` |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增 `bank.py`，它屬 EF-6 的範圍（E2-3 之後計算），不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；工作目錄的 `experiments/e2/`、`tests/` 與 `99786a5` 相同（commit 之後執行，本 worklog 尚未寫入）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 只是不寫 `.pytest_cache`）。2026-11-27 10:30:21 開始，10:39:49 結束。
- 結果：**`11278 passed in 565.80s (0:09:25)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11278 ＝ 10664（#47 結案時的總數）＋ 614（新測試）。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- `git diff --name-only 6aa4ac8 99786a5`：`experiments/e2/bank.py`、`tests/test_e2_bank.py` 與 `tests/fixtures/e2/` 的 13 個檔，都在 §6.0「可以新增或修改」的位置（DD-E2-4 分配給 E2-2 的 `bank.py`、`tests/test_e2_*.py`、`tests/fixtures/e2/`）。本 worklog 在之後的 record-only commit。
- `git diff --quiet 6aa4ac8 99786a5 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md tests/test_e2_analysis_plan.py pyproject.toml .gitignore DESIGN.md README.md docs CLAUDE.md AGENTS.md .claude` → exit 0。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。

### 8.5 E-6：H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **每項結果與狀態陳述都對應到 evidence**：程式說明、測試與本 worklog 沒有任何 E2 的結果；fixture 的預期狀態只是格式的範例，不經 OR-5 核對，也不是任何題目的標準答案（`test_h3_freeze_conditions_are_not_overridden_by_the_format` 證明格式不判定預期狀態）。E2 仍是 NOT RUN，W-E2-\* 仍 BLOCKED。
- **凍結前沒有開啟保留行程的程式路徑**：`bank.py` 只讀呼叫者指定的檔案，不開啟 GPX、`data/` 或保留行程；v1 拒絕 `real_trip`（AC(2)）。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E2 的結果**：測試的數字（題數、時間、油量）都是合成的格式案例。
- **第 3.3 節第 4 項的宣稱**：`bank.py` 沒有 P90、百分位、警特報、Google、「已驗證」等詞（`test_h3_the_module_states_its_limits_and_holds_no_result`）；程式說明寫明它「不決定任何預期結果」、「沒有真實題目」、不能判斷自由文字是否描述私人地點。
- **以失敗面檢查**：刻意找可能讓格式比 SPEC 寬或嚴的地方——(a) 加油題的營業時間只在需要加油時限制（`test_ac4_partial_hours_are_allowed_when_no_refuel_is_needed`），沒有擴大到所有題目；(b) 兩段相接的營業時段不算涵蓋（FU-4 以單一時段判定 OPEN），全天不營業也不算；(c) 必備的缺預報題要求 `forecast` 在 `missing_items`，避免把對不到鄉鎮的 UNKNOWN 算成缺預報；(d) 單向題的規則 3 FAIL 不算來回的必備題；(e) `requires_refuel` 以精確分數計算，邊界（剩餘恰等於保留）不算要加油，與 E2-4 AC(5) 的邊界方向一致。

### 8.6 H-2 的 self-verification 與 E-7

- **格式不容納座標或私有路徑**：追蹤的檔案（題庫、標準答案、Pilot、Profile、詞彙檔）的封閉鍵集合沒有任何座標、軌跡、路徑類的鍵；唯一名為 `file` 的鍵是 `town_record_ref.file`，只能是不含目錄的檔名，且不能是 GPX／FIT（`test_h2_tracked_formats_hold_no_coordinate_track_or_path_key`、`test_bk4_town_record_ref_holds_a_bare_file_name_only[9]`）。不封閉的 `oracle_confirmation` 案例內容不得有 `FORBIDDEN_KEYS` 的鍵與 GPX 檔名（`test_h2_oracle_confirmation_holds_no_coordinate_track_path_or_gpx[5]`；`FORBIDDEN_KEYS` 等於 `planner.llm.privacy.FORBIDDEN_KEYS`）。Profile 的 `start_anchor` 必須是 `null`（E2 的路線不從出發錨點出發，BK-7）。
- **版控外的檔案**：凍結資料檔（FP-1 的站清單）與路線目錄（契約 2 的路段終點）依契約含座標，依 BK-5、BK-6 不進版控；本 Ticket 的 fixture 中它們的座標全部是 0°N 0°E 附近的合成值（`test_h2_fixtures_are_synthetic_coordinates_near_0n_0e`）。
- **訊息不重複值**：`test_h2_no_message_echoes_a_value` 在十幾個欄位放入標記值、私有樣式的路徑與數字，確認沒有任何訊息含它們；`test_ac1_an_unknown_key_is_refused` 確認未知的鍵名不出現在訊息；`test_bk6_catalog_messages_do_not_echo_contract_2_values`。
- **送給語言模型的內容**：`text`、`route_text` 的 `planner.guard`／`outgoing_problem` 檢查屬 E2-3（§6.2 的排除），本 Ticket 沒有實作，也沒有宣稱這兩個欄位不含私人地點（程式說明寫明）。
- **E-7 用語**：程式說明、測試名稱與本 worklog 沒有把保守估計稱為 P90 或百分位數，沒有把降雨機率寫成警特報，沒有與 Google Maps 比較，沒有把任何門檻寫成已驗證；測試檔中這些詞只出現在 `test_h3_...` 的禁用詞清單。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：一支暫存目錄中的 Python 產生腳本（不進 git）寫出 `tests/fixtures/e2/` 的 13 個檔。內容全部虛構：路線名稱與地名（合成山線、合成湖環線、合成嶺、合成岬等）、`route_id`（`RS-0a1b2c3d4e`、`RS-5f6e7d8c9b`）、站代號（`ST-A1`、`ST-B1`）、鄉鎮代號（`SYN-T01`、`SYN-T02`）、一個日期（2026-12-10）、時刻、油量與時間值；座標是 `0.1234, 0.5678` 一類 0°N 0°E 附近的值。沒有 `trip_id`，沒有真實的軌跡、騎乘時間、預報或地名。`catalog_version` 是符合語法的虛構值，不是 `build_catalog` 的輸出（C-9）。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**；`no_network` fixture 使任何 socket 連線失敗；匯入閉包的子程序只載入 `bank.py`。沒有呼叫 GitHub。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（`99786a5`）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（只匯入 `src/` 的 `moto_copilot.contracts`；測試以路徑載入本 Ticket 新增的 `bank.py`）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3、H-2 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 BLOCKED 的部分。下列各項是 SPEC 只寫了內容、由本 Executor 選定形狀的地方（第 7 節），之後的 Ticket 會依賴它們；Reviewer 或 Design Authority 若要不同的形狀，改 `bank.py` 屬 E2-2 的 targeted correction。

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **`oracle_confirmation` 的案例內部結構沒有定義**（D-48-9）：BK-4 把它放在標準答案，OR-8 的內容與執行屬 E2-4。`bank.py` 只核對容器、`case_id` 與禁用鍵；E2-4 若需要 `bank.py` 封閉案例的鍵集合，須 route 回 E2-2 或由 DA 決定由哪一張 Ticket 定義 | Design Authority（E2-4 開始之前）；Reviewer |
| C-2 | **`rule3_table` 的形狀**（D-48-4）是 E2-4 的 OR-3、OR-4 的輸入。其中 (a)「超出預報涵蓋區間」以沒有涵蓋窗的時段表示，沒有另設欄位；(b) SPEC-001 7.13 第 3 項（草案）的「路段部分對應失敗」不能表示：路段只有「有鄉鎮清單」或「`null`」兩種 | Design Authority；Reviewer（E2-4 依賴） |
| C-3 | **鄉鎮代號的語法與 `town_record_ref` 的形狀**（D-48-5、D-48-6）：W-E2-TOWN 的輸出與界線檔都沒有定義（SB-3） | Design Authority（W-E2-TOWN 的 derivation） |
| C-4 | **`hand_values` 原有兩值也要求正整數秒**（D-48-8）：CL-E2-4 只對新值這樣寫 | Reviewer |
| C-5 | **BK-2 之外的時間窗核對**（D-48-14）：依 RN-4 與 `check_form`（FM-2）加入；若認為超出 BK-2，可移除 | Reviewer |
| C-6 | **Profile 的預設休息可以是 `null`**（D-48-16）：`null` 時 A3 會追問（CQ-7），E2 不回覆追問而記為 `no_answer`；`hand_values` 以預設休息為前提（BK-4）。是否要求 E2 的 Profile 填入預設休息，由 W-E2-BANK 或 DA 決定 | Design Authority；acceptor（B-E2-11 的值） |
| C-7 | **`route_id` 是否在凍結清單的 `route_snapshots`**（BK-2）沒有在 `bank.py` 核對：凍結清單屬 E2-3。`bank_data_violations` 以路線目錄核對 `trip_type`（路線目錄的 `trip_type` 來自快照） | E2-3 的 Executor（資訊） |
| C-8 | **Issue #48 的內文沒有讀回**（派工禁止網路）；以 SPEC-E2 §6.0、§6.2 與派工所記的內文雜湊工作，沒有重算雜湊 | Orchestrator（資訊） |
| C-9 | **fixture 的路線目錄不是 `build_catalog` 的輸出**：`catalog_version` 是符合 RC-3 語法的虛構值，路段終點是合成座標。E2-3 的重建比較需要以 `build_catalog` 產生的合成路線目錄另外證明 | E2-3 的 Executor（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-3～E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\* 與 B-E2-\* 仍 BLOCKED；AQ-E2-1～AQ-E2-3 待 acceptor | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（commit `99786a5`；SHA-256 是 `git show 99786a5:<path> | sha256sum`）：
  - `experiments/e2/bank.py`：`dc8882e8f328b714d3a312d0cf4decbfd868aba6fd4a05175353196b33dae733`。
  - `tests/test_e2_bank.py`：`5f00ed0e3778736e919d5d5b3a0c63fd465925658769f0fb609f56d7e775c1a7`。
  - `tests/fixtures/e2/` 的 13 個檔（第 3 節）。
- 新增：本 worklog `docs/governance/records/worklog/issue-48.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `99786a5`：實作、測試與 fixture（受審 subject）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`E2-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有修改 GitHub Issue #48，也沒有讀取它；沒有修改 run record。
- 沒有網路、API 或 LLM 請求；沒有任何支出；沒有建立 `SpendAuthorization` 或任何 client。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有產生正式的題庫、標準答案、Profile、詞彙檔、凍結資料或 E2 凍結清單，沒有把任何檔案放進 `experiments/e2/bank/` 或 `experiments/e2/freeze/`；E2 仍是 NOT RUN，W-E2-\* 仍 BLOCKED。
- 沒有實作 `planner.guard`／`outgoing_problem` 的呼叫、OR-4、OR-5 或 OR-8 的執行（§6.2 的排除）。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：第 7 節的形狀與語法選擇都列在第 10 節，交 Reviewer 或 Design Authority。

## 13. Correction cycle 2（K-1～K-4；run record 事件 23～27）

本節是 cycle 2 的紀錄。第 1～12 節保留 cycle 1 的內容，只更正 R1-48-01 指出的檔數（K-4）與檔首的狀態列；其他各節沒有改寫，與本節不同處以本節為準。

### 13.1 指示與依據

- **指示**：Orchestrator 的 cycle 2 派工（HEAD `4fd29ad`，run record 事件 23～27）：範圍恰為 K-1～K-4；不採用 R1 技術備註的 `Fraction(str(value))`（DA 裁定不在範圍）；CL-E2-6 改的是 E2-4 與 E2-3，`bank.py` 維持只檢查 `oracle_confirmation` 的容器。可以修改的檔：`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/`、本 worklog。
- **R1**：`docs/governance/records/audit/issue-48-c1-r1.md`（agy `gemini-4-neon-medium`；`Verdict: PASS`，blocking 0，Low R1-48-01、R1-48-02；routing signals RS-48-01～RS-48-04）。SHA-256 `1aaf6260b2527f7cfd962dbd6cd9ec265ef99815045376ead268350310cf9c83`（`git show 4fd29ad:<path> | sha256sum`）。
- **DA 的裁決**：`docs/governance/records/decisions/decision-20261127-issue48-qda.md`（commit `40ebf0b`；`git diff --quiet 40ebf0b 4fd29ad -- <該檔>` → exit 0），SHA-256 `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852`；全文讀過。SPEC-E2 第 14 節追加 CL-E2-6～CL-E2-8 之後的 SHA-256 `766594a7f2fc6d1cb85f089675422eff2fefa0c14a6aee94e59a060161b595d6`。適用於 E2-2 的是 CL-E2-7 (b)（新 AC(9)）、CL-E2-8（新 AC(10)）與該 record 第 5 節的 K-1～K-4。DA record 與 CL-E2-7、CL-E2-8 的文字沒有會改變結果的歧義，所以沒有 BLOCKED。
- **起點**：HEAD `4fd29ad`；`git diff --quiet 99786a5 4fd29ad -- experiments tests` → exit 0（cycle 1 的 subject 之後沒有其他人修改程式或測試）。

### 13.2 K-1～K-4

| # | 修正 | 做法 | Evidence |
| --- | --- | --- | --- |
| K-1 | CL-E2-7 (b)：每個 `rule3_table` 路段的必填布林 `partially_unmapped` | `RULE3_SEGMENT_KEYS` 加入這個鍵（封閉鍵集合，缺少時被拒絕）；不是布林時拒絕；`true` 而 `towns` 是 `null` 時拒絕（`null` 時必須是 `false`）；`true` 而 `town_null_reason` 不是 `null` 時拒絕；`true` 而 `towns` 是非空清單時接受（`towns` 本身的規則不變）。fixture：`E2-KEY-v1.json` 的 58 個路段與 `E2-PILOT-v1.json` 的 14 個路段都加上 `"partially_unmapped": false`（以同一種 `json.dumps(…, ensure_ascii=False, indent=2)` 改寫，只多了這個鍵）。`true` 的合格案例在測試中建立（`test_ac9_partially_unmapped_true_with_a_town_list_is_accepted`：規則 3 FAIL 題的回程一段、缺預報題的一段、Pilot 的一段），fixture 依派工維持全部 `false`。CL-E2-7 (b) 第 3～5 項（不列沒有預報地點的鄉鎮、OR-3 的讀法、門檻）屬題目的撰寫、E2-4 與 W-E2-TOWN，`bank.py` 沒有實作 | AC(9) 的測試（13.3）；突變 13.4 |
| K-2 | CL-E2-8：Profile 的兩個預設休息欄位不得是 `null` | `profile_violations`：兩個欄位都必須是大於 0 的整數，`null` 被拒絕（訊息「not an integer greater than 0 (null is not allowed in E2, CL-E2-8)」）；docstring 寫明理由。`test_bk7_profile_default_breaks_may_be_null` 改為 `test_ac10_profile_default_breaks_must_be_integers_above_0_not_null[14]`（兩個欄位 × `null`、`0`、`-1`、`1.5`、`15.0`、`"15"`、`true`），另加 `test_ac10_profile_with_both_default_breaks_null_is_refused`、`test_ac10_profile_default_breaks_of_1_are_accepted[2]` | AC(10) 的測試；突變 13.4 |
| K-3 | R1-48-02：單檔的 `bundle_violations` 拒絕 `source_available = true` 而 `events` 是空清單 | `_road_events_violations` 加一則「an event source needs at least one simulated event (BK-5)」；docstring 更新 | `test_ac4_an_event_source_with_no_event_is_refused_by_the_bundle_check`（DB-02 的事件清空後被拒絕；有事件的 DB-06 不受影響）；突變 13.4 |
| K-4 | R1-48-01：fixture 的檔數 | 本 worklog 中「14 個檔」的 5 處（檔首的受審 subject、第 3 節、第 8.4、8.7、11 節）更正為「13 個檔」（5＋6＋2＝13，`git ls-files tests/fixtures/e2 \| wc -l` → 13）。沒有改寫既有 commit；Executor 對 Orchestrator 的 return 中也寫了 14，以本節為準 | `git ls-files tests/fixtures/e2` |

不在範圍、沒有做：`Fraction(str(value))`；`oracle_confirmation` 的內部結構（CL-E2-6，E2-4）；鄉鎮代號的語法與 `town_record_ref` 的形狀（TI-E2-TOWN-FMT）；其他任何修改。

### 13.3 AC 表（cycle 2 之後）

測試檔：`tests/test_e2_bank.py`（commit `1e3d2c8`）：95 個測試函式，collect 為 **647 個測試**（614 − 1 個被改寫的測試 ＋ 34 個新的測試案例；其中 1 個是 `test_ac1_every_missing_key_is_refused` 自動多出的 `rule3 segment-partially_unmapped`），單獨執行 `647 passed`。

| AC | 內容 | 測試（cycle 2 的新增或改變以粗體標示；其他同第 5 節） | 判定 |
| --- | --- | --- | --- |
| (1) | 合格的合成資料沒有違反；缺鍵、未知鍵、列舉之外、非 `+08:00`、`start_fuel_pct`、重複的 `question_id` | 第 5 節的各測試；`test_ac1_every_missing_key_is_refused` 增為 **[126]**（含 `partially_unmapped`）；`test_ac1_valid_synthetic_set_has_no_violation` 以加了新鍵的 fixture 通過 | PASS |
| (2) | `real_trip` 被拒絕 | 同第 5 節 | PASS |
| (3) | `N_total`、`N_weather_sim`、預期 `INFEASIBLE`、來回的必備題、`counts` | 同第 5 節 | PASS |
| (4) | BK-5：沒有情境卻有事件來源、`weather`、`origin`、加油題的營業時間；**有事件來源而沒有事件（單檔）** | 第 5 節的各測試；**`test_ac4_an_event_source_with_no_event_is_refused_by_the_bundle_check`**（K-3） | PASS |
| (5) | `missing_items` 含 `road_events` | 同第 5 節 | PASS |
| (6) | `parse_strict_json` | 同第 5 節 | PASS |
| (7) | 匯入只有標準函式庫與 `moto_copilot.contracts` | 同第 5 節（匯入集合沒有改變，仍恰為 10 個名稱；子程序的閉包測試通過） | PASS |
| (8) | `hand_values`（CL-E2-4） | 同第 5 節 | PASS |
| **(9)** | CL-E2-7 (b)：缺 `partially_unmapped`、它不是布林、`towns` 是 `null` 而它是 `true`、它是 `true` 而 `town_null_reason` 不是 `null` 時各被拒絕；`towns` 是非空清單而它是 `true` 時接受；fixture 的每一個路段都有這個鍵 | **`test_ac9_a_segment_without_partially_unmapped_is_refused`**（標準答案與 Pilot）、`test_ac1_every_missing_key_is_refused[rule3 segment-partially_unmapped]`；**`test_ac9_partially_unmapped_that_is_not_a_boolean_is_refused[7]`**（`null`、`0`、`1`、`"true"`、`"false"`、`[]`、`{}`）；**`test_ac9_partially_unmapped_true_with_null_towns_is_refused[2]`**；**`test_ac9_partially_unmapped_true_with_a_town_null_reason_is_refused[2]`**；**`test_ac9_partially_unmapped_true_with_a_town_list_is_accepted`**；**`test_ac9_partially_unmapped_false_with_null_towns_is_accepted`**；**`test_ac9_every_fixture_segment_has_partially_unmapped`** | PASS |
| **(10)** | CL-E2-8：Profile 的兩個預設休息欄位任一是 `null`、不是整數或不大於 0 時被拒絕 | **`test_ac10_profile_default_breaks_must_be_integers_above_0_not_null[14]`**；**`test_ac10_profile_with_both_default_breaks_null_is_refused`**；**`test_ac10_profile_default_breaks_of_1_are_accepted[2]`**（邊界：1 接受）；`test_bk7_profile_fields` 的兩個預設休息案例仍通過 | PASS |
| E-1 | pytest 全數通過；不新增 xfail／skip | 13.4 | 見 13.4 |
| E-5 | 其他 Spec 的既有測試沒有修改 | 只修改了 E2-2 自己的 `tests/test_e2_bank.py`（CL-E2-8 指示改寫其中一個測試） | 符合 |
| E-8 | 範圍 | 13.4 | 符合 |
| FM-6 | 不觸及 | 13.4 | 符合 |

### 13.4 Verification（self-verification；不是 independent audit）

- **新測試**：`tests/test_e2_bank.py` 單獨執行 `647 passed`。
- **突變**（新檢查）：把 `bank.py` 複製到暫存目錄，逐一在原地改掉一項後執行 `tests/test_e2_bank.py`，之後以位元相同的原檔還原（`cmp` 確認）。7 個突變全部被抓到：`RULE3_SEGMENT_KEYS` 去掉 `partially_unmapped`（162 failed）；不檢查布林（7 failed）；不檢查「`true` 而 `towns` 是 `null`」（2 failed）；不檢查「`true` 而 `town_null_reason` 不是 `null`」（2 failed）；預設休息恢復允許 `null`（3 failed）；預設休息只檢查整數、不檢查大於 0（5 failed）；不檢查空的事件清單（1 failed）。
- **匯入閉包**：`bank.py` 的匯入沒有改變（`test_ac7_module_imports_only_the_standard_library_and_moto_copilot_contracts` 的集合仍恰為 10 個名稱；`test_ac7_import_closure_has_no_product_module_or_anthropic` 通過）。
- **FM-6**：在 `1e3d2c8` 的工作目錄以 `contracts.freeze_manifest` 核對：`code_fingerprint` 的 16 個檔與 `FM-20261120-01.json` 的 `code.files` 完全相同；`E1-AP-v1` 的規則 T 雜湊等於清單的值；`FM-20261120-01.json` 的規則 T 雜湊 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`manifest_violations` 是 `[]`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（`1e3d2c8`）。
- **範圍（E-8）**：`git diff --name-only 4fd29ad 1e3d2c8` → `experiments/e2/bank.py`、`tests/fixtures/e2/E2-KEY-v1.json`、`tests/fixtures/e2/E2-PILOT-v1.json`、`tests/test_e2_bank.py`；`git diff --quiet 4fd29ad 1e3d2c8 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md tests/test_e2_analysis_plan.py pyproject.toml .gitignore DESIGN.md README.md docs CLAUDE.md AGENTS.md .claude` → exit 0。commit 中是 LF。
- **E-1：主 checkout 的完整 pytest**：在 `1e3d2c8` 的工作目錄（程式、測試與 fixture 與 commit 相同，本 worklog 的修改尚未 commit）以 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 執行，2026-11-27 11:16:25 開始、11:25:52 結束：**`11311 passed in 564.20s (0:09:24)`**，exit 0；沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11311 ＝ 11278（cycle 1）＋ 33（本 cycle 淨增的測試：647 − 614）。
- **H-2、H-3**：新鍵是布林，不能容納座標或路徑；新的訊息只寫欄位路徑與規則，不重複值（`test_h2_no_message_echoes_a_value` 仍通過）；fixture 只多了 `false` 值，沒有新的座標、地名或日期。沒有任何 E2 的結果；E2 仍是 NOT RUN。
- **外部活動**：沒有網路、API、LLM 或 GitHub 呼叫；沒有讀取、列出或搜尋 `data/`、`.env`、GPX；沒有執行 `experiments/` 的既有腳本；沒有派工任何 subagent。

### 13.5 C-1～C-9 的現況

| # | 現況 |
| --- | --- |
| C-1 | **已由 CL-E2-6 處置**：案例的內部結構與封閉鍵集合由 E2-4 的 `oracle.py` 定義並以 `confirmation_violations` 核對；`bank.py` 維持只檢查容器（本 cycle 沒有修改）。**對 E2-2 結束** |
| C-2 | **已由 CL-E2-7 處置**：(a) 現有形狀足以作為 OR-3／OR-4 的輸入，讀法由 DA 寫定（超出涵蓋區間以時段不涵蓋窗表示，與 D-48-4 相同）；(b) 部分對應失敗以新的 `partially_unmapped` 表示（K-1）。**結束** |
| C-3 | **轉為 TI-E2-TOWN-FMT**（owner DA，W-E2-TOWN 的 derivation 時）；v1 的語法與形狀不變。對 E2-2 **結束** |
| C-4 | R1 沒有 finding，DA 沒有改變（`hand_values` 四個值都要求正整數秒）。**維持**，交 R2 知悉 |
| C-5 | R1 沒有 finding（時間窗的核對依 RN-4 與 FM-2）。**維持** |
| C-6 | **已由 CL-E2-8 處置**（K-2）：預設休息不得是 `null`；值仍由 acceptor 提供（B-E2-11）。**結束** |
| C-7 | 資訊（`route_id` 在 `route_snapshots` 的核對屬 E2-3）。**維持** |
| C-8 | **已由 R1 離線核對**：Reviewer 重建 Issue #48 內文的雜湊與派工所記相同（R1 record）。**結束** |
| C-9 | 資訊（fixture 的路線目錄不是 `build_catalog` 的輸出；E2-3 的重建比較需要另外的合成目錄）。**維持** |

### 13.6 Binding、commit 與剩餘工作

- Binding（自我觀測，不是派工者的正式核對）：agentId `a35e72ce94bbb7b61`，cycle 2 的 worklog commit 之前 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，167 則。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `1e3d2c8`：K-1～K-3 的程式、測試與 fixture（cycle 2 的受審 subject）。SHA-256（`git show 1e3d2c8:<path> | sha256sum`）：`experiments/e2/bank.py` `8fd7605a9bc1d76e5eaa9ddb710762c66bf883dafcad20a3c3d30dde0ef8871f`；`tests/test_e2_bank.py` `a12a14b72ade44d3410b10a99734913462d9e8f3f1b78f55293c44824fd4a663`。
  - 本 worklog 的更新（record-only，K-4 與本節）：hash 由 return 記錄。
  - 只 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案。
- 剩餘：R2（K-1～K-4 與沒有退步，Orchestrator 派工）；之後 E2-4 依 CL-E2-6、CL-E2-7 開始；push、PR、合併屬 acceptor（RB-1）。

## 14. 結案（orch-default §7 P8；record-only 的附加，2026-11-27）

本節是附加的紀錄；第 1～13 節沒有改寫。**本次只修改本 worklog**：沒有修改程式、測試、fixture、run record、audit record 或 decision records（`git diff --quiet b3a626c fdabcb4 -- docs/governance/records/worklog/issue-48.md experiments tests` → exit 0）。沒有呼叫 GitHub，沒有網路、API 或 LLM 請求。派工來源：run record 事件 32（HEAD `fdabcb4`）。

### 14.1 R1、DA 裁決、R2

- **R1**（cycle 1）：`docs/governance/records/audit/issue-48-c1-r1.md`（SHA-256 `1aaf6260b2527f7cfd962dbd6cd9ec265ef99815045376ead268350310cf9c83`）。`primary_reviewer` agy `gemini-4-neon-medium`，受審 `99786a5`。**`Verdict: PASS`**，blocking 0；Low／non-blocking 2（R1-48-01、R1-48-02）；routing signals RS-48-01～RS-48-04 給 Design Authority。
- **DA 裁決**：`docs/governance/records/decisions/decision-20261127-issue48-qda.md`（commit `40ebf0b`；SHA-256 `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852`），追加 SPEC-E2 第 14 節的 CL-E2-6～CL-E2-8 與 tracked item TI-E2-TOWN-FMT；E2-2 的 correction cycle 範圍 K-1～K-4。
- **Correction（cycle 2）**：`1e3d2c8`（K-1～K-3）與 `b3a626c`（worklog：K-4 與第 13 節）；Executor 的完整 pytest `11311 passed`（第 13.4 節）。
- **R2**（cycle 2 closure review）：`docs/governance/records/audit/issue-48-c2-r2.md`（SHA-256 `0f7cd155a2c6778f94f82ca32ea66ef6dc09e798acded17f94a793fc379ba32d`，`git show fdabcb4:<path> | sha256sum`）。`primary_reviewer` agy `gemini-4-neon-medium`，受審修正 `1e3d2c8`。**`Verdict: PASS`**，blocking 0，non-blocking 0：R1-48-01 由 K-4、R1-48-02 由 K-3 解決；K-1（AC(9)）、K-2（AC(10)）符合 CL-E2-7、CL-E2-8，沒有回歸。Reviewer 只執行 `tests/test_e2_bank.py`（兩輪各 `647 passed`），完整套件 NOT RUN by Reviewer，由派工者另行執行並記在 run record（本 worklog 不轉記派工者的結果）。
- Binding 的核對由 Orchestrator 記錄在 run record（事件 22～23、28、31），本 worklog 不自述 Reviewer 的 binding。

### 14.2 R1 findings 與 routing signals 的最終處置

| 項目 | 內容 | 處置 | 結果 |
| --- | --- | --- | --- |
| R1-48-01（Low） | worklog 的 fixture 檔數誤記為 14 | K-4：5 處更正為 13（第 13.2 節） | R2 判 **RESOLVED**。**結束** |
| R1-48-02（Low） | 單檔 `bundle_violations` 沒有拒絕 `source_available = true` 而 `events = []` | K-3：`_road_events_violations` 加入檢查與單檔測試（AC(4)） | R2 判 **RESOLVED**。**結束** |
| RS-48-01 | `oracle_confirmation` 案例的內部結構 | CL-E2-6：由 E2-4 的 `oracle.py` 定義並以 `confirmation_violations` 核對（E2-4 新 AC(11)；E2-3 AC(6) 的讀法）；`bank.py` 維持只檢查容器 | 對 E2-2 **結束**；owner：E2-4、E2-3 的 Executor |
| RS-48-02 | `rule3_table` 的形狀與部分對應失敗 | CL-E2-7：(a) 現有形狀足夠，四條讀法屬 E2-4（AC(2)、AC(3) 增加案例）；(b) `partially_unmapped`（K-1，E2-2 新 AC(9)） | E2-2 的部分 R2 判符合，**結束**；(a) 與 OR-3 的讀法 owner：E2-4 的 Executor |
| RS-48-03 | Profile 的預設休息可為 `null` | CL-E2-8（K-2，E2-2 新 AC(10)）；值仍由 acceptor 提供（B-E2-11） | R2 判符合，**結束** |
| RS-48-04 | 鄉鎮代號的語法與 `town_record_ref` 的形狀 | **TI-E2-TOWN-FMT**：v1 不改 | **轉交**；owner：Design Authority，時點 W-E2-TOWN 的 derivation（SB-3 與 B-E2-5 之後、W-E2-BANK 之前） |
| R1 技術備註 `Fraction(value)`／`Fraction(str(value))` | 不是 finding | DA 裁定不在範圍，沒有修改（R2 確認 `_exact` 未改） | **結束** |

### 14.3 Concerns 的最終處置

| # | 事項 | 處置 | Owner（剩餘部分） |
| --- | --- | --- | --- |
| C-1 | `oracle_confirmation` 的案例結構 | CL-E2-6（RS-48-01） | 對 E2-2 **結束**；E2-4（`confirmation_violations`）、E2-3（凍結前呼叫） |
| C-2 | `rule3_table` 的形狀與部分對應失敗 | CL-E2-7（RS-48-02）；K-1 | **結束**（Oracle 的讀法屬 E2-4） |
| C-3 | 鄉鎮代號的語法與 `town_record_ref` 的形狀 | TI-E2-TOWN-FMT（RS-48-04） | Design Authority，於 W-E2-TOWN 的 derivation |
| C-4 | `hand_values` 原有兩值也要求正整數秒 | R1 判在契約內；R2 確認未變動、未重啟 | **結束**（在契約內） |
| C-5 | BK-2 之外的時間窗核對（RN-4、FM-2） | R1 判在契約內；R2 確認未變動、未重啟 | **結束**（在契約內） |
| C-6 | Profile 的預設休息可為 `null` | CL-E2-8（RS-48-03）；K-2 | **結束** |
| C-7 | `route_id` 是否在凍結清單的 `route_snapshots` | 不屬 E2-2（凍結清單屬 E2-3） | **E2-3 的 Executor** |
| C-8 | Issue #48 的內文沒有讀回 | R1 離線重建內文雜湊，與派工所記相同 | **結束** |
| C-9 | fixture 的路線目錄不是 `build_catalog` 的輸出 | 不屬 E2-2（重建比較屬 E2-3） | **E2-3 的 Executor**（以 `build_catalog` 產生合成目錄另外證明 BK-6 的重建比較） |

### 14.4 最終狀態

- Work item E2-2：Executor 的工作、self-verification、R1（PASS）、DA 裁決、cycle 2 的 correction 與 R2（PASS）都已完成；本附加之後的結案判定由 Orchestrator 依 orch-default §7 P1～P8 進行。
- 受審 subject：cycle 1 `99786a5`；cycle 2 的修正 `1e3d2c8`。本附加是 record-only（orch-default §7 P7）。
- 不是 SPEC-E2 的 SIA、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。AB-11 的 E2 部分不因本 Ticket 記為 PASS（SPEC-E2 第 7 節）。
- Binding（自我觀測，不是派工者的正式核對）：agentId `a35e72ce94bbb7b61`，本附加之前的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，174 則。

### 14.5 NOT RUN 與 remaining work

- NOT RUN：E2 的 Pilot 與正式執行；正式題庫、標準答案、Profile、詞彙檔、凍結資料與 E2 凍結清單都不存在；W-E2-\* 與 B-E2-\* 仍 BLOCKED。
- Remaining：E2-3、E2-4（依 CL-E2-6、CL-E2-7；C-1、C-7、C-9 的剩餘部分）、E2-5～E2-7；TI-E2-TOWN-FMT（Design Authority，W-E2-TOWN）；SPEC-E2 的 SIA 與 phase acceptance（Orchestrator）；AQ-E2-1～AQ-E2-3（acceptor）；push、PR、合併（acceptor，RB-1）。
