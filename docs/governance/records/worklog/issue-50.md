# Worklog — Issue #50（E2-4）：E2 Oracle（`experiments/e2/oracle.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-4（GitHub Issue #50），SPEC-E2 v1 的第四張 Ticket，cycle 1；R1 之前的 targeted correction 見第 13 節；R1 之後的 correction cycle 2 見第 14 節；結案見第 15 節 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 34 是本次派工，事件 37～38 是 R1 之前的修正派工，事件 41～44 是 cycle 2 的背景與派工，事件 47～48 是結案（P8）的派工；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（E2 的 Oracle，判定 3.3 第 2 項；策略的陳述與獨立性的宣稱，判定 3.3 第 4 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（concerns 見第 10 節；C-3、C-4 交 Design Authority）。R1 之前的修正（第 13 節，依 CL-E2-9、CL-E2-10）：**DONE_WITH_CONCERNS**（K-1～K-3 完成；C-3、C-4 已由 DA 裁決並關閉，C-1、C-2、C-5～C-8 照舊交 Reviewer）。R1（`audit/issue-50-c1-r1.md`）PASS，0 blocking。cycle 2（第 14 節，依 CL-E2-11 與 R1-50-01）：**DONE**。R2（`audit/issue-50-c2-r2.md`）PASS，0 blocking、0 non-blocking。**本 worklog 已結案（第 15 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，HEAD `d7eaa23`（本 worklog 的 BASE）。`git status --short`：只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | cycle 1 的實作 `b8fb07b`；R1 的 subject 是修正後的 `9b292d9`（第 13 節）；**R2 的 subject 是 cycle 2 的 `edfbffa`**（同三個檔，第 14 節）。本 worklog 的各次更新都在之後的 record-only commit（orch-default §7 P7） |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #50。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show d7eaa23:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `40ebf0b`，含第 14 節 CL-E2-1～CL-E2-8） | `766594a7f2fc6d1cb85f089675422eff2fefa0c14a6aee94e59a060161b595d6` |
| Clarification（CL-E2-2） | `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md`（R-NC-4-1～R-NC-4-6） | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| Clarification（CL-E2-3～CL-E2-5） | `docs/governance/records/decisions/decision-20261127-e2-obs-nc-qda.md` | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| Clarification（CL-E2-6～CL-E2-8） | `docs/governance/records/decisions/decision-20261127-issue48-qda.md` | `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852` |
| Ticket | GitHub Issue #50：SPEC-E2 §6.0＋§6.4＋引用行 | Body UTF-8 SHA-256 `03e2c81f8047f34acdd6ddb1b9b25f8af26d2b9e5d847428077e77539075865b`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-7），以 SPEC-E2 §6.0、§6.4 與第 14 節的原文工作 |

適用於 E2-4 的契約內容：§5 的 OR-1～OR-9、OF-1～OF-7、EA-1、EA-2、BK-1～BK-7、DD-E2-1～DD-E2-5 與 DD-E2-4 的檔案分配；§6.0 的禁令、不得修改與 E-1～E-8；§6.4 的範圍、AC(1)～(9)、排除與 H-3；第 14 節：**CL-E2-2**（數字一致的逐答案判定，新增 **AC(10)**，排除改為「任何文字的數字抽取（不做）」）、**CL-E2-3**（A3 的 `civil_dusk_at` 一律 `null`；E2-4 只讀 EA-1，不受影響）、**CL-E2-4**（規則 1 的雙界判定，AC(6) 改寫，AC(1) 增加休息案例）、**CL-E2-6**（`oracle_confirmation` 的內部結構，新增 **AC(11)**）、**CL-E2-7**（`rule3_table` 的讀法與部分對應失敗，AC(2)、AC(3) 增加案例）。

**派工的追加限制**：只新增或修改 `experiments/e2/oracle.py`（與 DD-E2-4 分配給 E2-4 的檔）、新的 `tests/test_e2_*.py`、新的合成 fixture（不改既有 fixture）與本 worklog；`oracle.py` 的匯入閉包只有標準函式庫、`moto_copilot.contracts` 與 DD-E2-5 允許的 E2 格式模組；不修改 `bank.py` 與其測試、fixture；不讀、不列出、不搜尋 `data/` 與 `.env`；不執行 `experiments/` 的既有腳本；沒有網路、API、LLM 或 GitHub 寫入；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a6c51bd08055195e3`（`agent-a6c51bd08055195e3.meta.json` 的 `agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在實作 commit 之前的觀測是 assistant 訊息的 (model, effort) 集合 {(`claude-opus-5-5`, `high`)}，97 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-4 的 `oracle.py` 與 §6.0 允許的位置）：

- `experiments/e2/oracle.py`（1170 行）。
- `tests/test_e2_oracle.py`（130 個測試函式，collect 為 **239 個測試**）。
- `tests/fixtures/e2/oracle-confirmation-v1.json`（50 個 OR-8 確認案例）。

**沒有修改**：`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/` 既有的 13 個檔、`experiments/e2/ANALYSIS_PLAN.md`、`src/`（含 FM-6 的 16 個檔）、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、其他既有測試、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。DD-E2-4 只把 `oracle.py` 分配給 E2-4，沒有新增其他 `experiments/e2/` 檔。

**排除（§6.4 與 CL-E2-2）**：任何文字的數字抽取（不做；`explanation` 不讀）；時間相依的 Oracle（DD-E2-2）；真實行程題的事實（DD-E2-3）；國道的人工核對本身（OR-7，W-E2-BANK）。指標與比率屬 E2-5；凍結腳本與 E2 凍結清單屬 E2-3。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m8 的檔首與第 2.5、2.6、3.4～3.6、7 節；Implementation Profile §3～§5、§9；治理本文 §3.5、§3.7、§3.8；SPEC-E2 第 1～6.4 節、第 8～14 節；三份 QDA record（issue48 全文；number-consistency 第 3.2 節與第 5.2 節 R-NC-4-\*；obs-nc 中涉及 E2-4 的各行）；`decision-20261117-high-risk-categories.md` 第 5 節；run record 中 E2-4 的各行；worklog `issue-48.md`（格式）；`DESIGN.md` §4.2（唯讀，規則 1–5、計畫狀態、規則 2 第 1–7 項、規則 3）；`docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` 3.1、3.4；`docs/spec/SPEC-001-plan-schema.md` 中 `R3_AREA_UNMAPPED` 的各行；原始碼（唯讀，不匯入）：`experiments/e2/bank.py` 全文、`tests/test_e2_bank.py` 的檔首與匯入閉包測試、`tests/fixtures/e2/` 的內容、`src/moto_copilot/sources/fuel.py` 的檔首（FU-1～FU-8）、`contracts/validate.py` 的 `validate_route_catalog`、`plan/display.py` 的 SC-1、`contracts/freeze_manifest.py` 的函式清單；`tests/test_e1_geometry.py` 的同層匯入寫法。
2. 撰寫 `experiments/e2/oracle.py`（第 6、7 節）。
3. 以 E2-2 的 fixture（唯讀）做 smoke run：`freeze_violations` 對 E2-2 的 12 題回傳 `[]`（E2-2 的 Executor 撰寫的預期狀態，與本 Oracle 的 OR-4、OR-5 一致）。
4. 以暫存目錄的產生腳本寫出 `tests/fixtures/e2/oracle-confirmation-v1.json`（第 8.7 節）：每一個 `expected` 都是腳本中手寫的常值，旁註人工驗算；腳本不匯入、不執行 Oracle。之後才執行 Oracle：50 個案例的結構沒有違反、結果全部一致、OR-8 的涵蓋沒有缺口。
5. 撰寫 `tests/test_e2_oracle.py`；Self-verification（第 8 節）：新測試、35 個突變、FM-6、匯入閉包、私有資料閘門、範圍、主 checkout 的完整 pytest。
6. 本機 commit `b8fb07b`（實作、測試與 fixture）；之後新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

測試檔：`tests/test_e2_oracle.py`（commit `b8fb07b`；`[n]` 是 parametrize 的案例數）。共 **239 個測試**，單獨執行 `239 passed`，在第 8.3 節的完整 pytest 中全部 PASS。「合成情境」是測試檔中的建構函式（路線 4 段各 10 km、站在 20 km、油箱 10 L、保留 2 L、每 10 km 0.5 L）；「E2-2 bank」是唯讀載入的 E2-2 fixture。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | OR-8 的全部確認案例通過，預期值來自 `oracle_confirmation` | `test_ac1_every_confirmation_case_agrees_with_its_hand_verified_expected_value`（50 個案例，`run_confirmation` → `[]`）；`test_ac1_the_cases_cover_what_or8_asks_for`（`confirmation_coverage_gaps` → `[]`，七種 kind 都有案例）；`test_ac1_the_cases_fit_the_answer_key_container_of_bank`（放進 E2-KEY 的容器後 `bank.answer_key_violations` → `[]`） | PASS |
| (1) | 不是由 Oracle 算出後寫回 | `test_ac1_expected_values_come_from_the_cases_not_from_the_oracle`（把一個 `expected` 改錯，恰報出該案例）；`test_ac1_running_the_cases_does_not_change_them_or_the_file`（執行前後案例物件與檔案位元相同）；`test_ac1_a_structurally_bad_case_list_is_not_run`；產生方式見第 8.7 節 | PASS |
| (1) | CL-E2-4：取決於休息安排的確認案例（預期：拒絕） | `test_ac1_the_cases_include_the_rest_dependent_question_expected_to_be_refused`（案例 OC33，`expected.violations = ["OR5-RULE1-REST"]`） | PASS |
| (1) 補充 | OR-8 的涵蓋缺口會被報出 | `test_ac1_coverage_gap_for_a_missing_rule3_result[6]`；`test_ac1_coverage_gap_for_a_fact_never_violated_and_for_the_rest_case` | PASS |
| (2) | 單向的最後 20% 包含跨入的路段（邊界） | `test_ac2_one_way_last_20_percent_includes_the_segment_crossing_the_80_percent_point`；終點恰在 80% 的路段不在範圍：`test_ac2_a_segment_ending_exactly_at_80_percent_is_outside_the_scope` | PASS |
| (2) | 來回的方案 A 只看折返點之後、方案 B 看最後 20% | `test_ac2_round_trip_scheme_a_reads_only_after_the_turnaround_scheme_b_the_last_20_percent`；`test_ac2_round_trip_alert_before_the_turnaround_only_passes_under_scheme_a` | PASS |
| (2) | 一個路段多個鄉鎮取最高 | `test_ac2_a_segment_with_several_towns_takes_the_highest` | PASS |
| (2) | 對不到鄉鎮時是 UNKNOWN 而不是 PASS | `test_ac2_a_segment_without_a_town_is_unknown_not_pass[2]`（`outside_boundaries`、`no_forecast_location` → `R3_AREA_UNMAPPED`） | PASS |
| (2) | 多種缺漏時原因代碼依 SPEC-RESOLUTION-001 §3.1 的順序 | `test_ac2_several_missing_reasons_take_the_first_code_of_section_3_1[3]`；`test_ac2_the_reason_code_order_is_spec_resolution_section_3_1` | PASS |
| (2) | 範圍外的提醒不影響結果 | `test_ac2_an_alert_outside_the_scope_does_not_change_the_result`（範圍外的高降雨機率與範圍外的對不到鄉鎮都不改變 PASS） | PASS |
| (2) CL-E2-7 | (a) 四條讀法與 (b) 的 OR-3：部分對應失敗而其餘鄉鎮有高降雨機率是 FAIL、沒有是 UNKNOWN（`R3_AREA_UNMAPPED`）；`pop: null` 是 `R3_FORECAST_UNAVAILABLE`；窗有一部分沒有被涵蓋是 `R3_OUT_OF_COVERAGE`；FAIL 優先 | `test_ac2_partially_unmapped_with_a_high_town_is_fail`；`test_ac2_partially_unmapped_without_a_high_town_is_unknown_area_unmapped`；`test_ac2_pop_null_in_the_window_is_forecast_unavailable`；`test_ac2_a_window_partly_not_covered_is_out_of_coverage`（後段沒有涵蓋、中間有空檔、前段沒有涵蓋）；`test_ac2_a_town_whose_periods_miss_the_window_is_out_of_coverage`；`test_ac2_every_period_overlapping_the_window_is_taken`；`test_ac2_a_period_only_touching_the_window_is_not_taken`；`test_ac2_fail_comes_first_when_another_part_lacks_a_pop`（同段另一鄉鎮缺漏、範圍內另一段對不到鄉鎮、同一鄉鎮另一部分沒有涵蓋）；`test_ac2_pop_69_is_not_high_and_70_is`；`test_ac2_question_rule3_uses_the_question_window`；`test_ac2_an_unknown_scheme_is_an_error` | PASS |
| (3) | 一個路段在窗內有兩種 PoP 分類時拒絕；全為 `null` 時接受 | `test_ac3_two_pop_classes_in_the_window_are_refused`；`test_ac3_all_null_is_accepted`（`pop` 全為 `null`、兩段都 `null`、`towns: null`）；`test_ac3_one_class_through_several_periods_is_accepted` | PASS |
| (3) CL-E2-7 | 窗內有一部分沒有被涵蓋、另一部分有非 `null` 的分類時拒絕 | `test_ac3_an_uncovered_part_and_a_non_null_class_are_refused`；只有 `null` 與沒有涵蓋時接受：`test_ac3_an_uncovered_part_and_null_only_is_accepted` | PASS |
| (3) 補充 | 範圍外的變化不檢查；來回以方案 A 的範圍；同一路段兩個鄉鎮兩種固定分類（字面讀法，C-4） | `test_ac3_variation_outside_the_scope_is_not_checked`；`test_ac3_round_trip_scope_is_scheme_a`；`test_ac3_two_towns_of_one_segment_with_two_classes_are_refused_literal_reading`；`test_ac3_the_frozen_e2_2_bank_is_time_invariant` | PASS |
| (4) | OF-1～OF-7 各有違反與不違反的案例 | `test_ac4_a_clean_plan_violates_no_fact`；`test_ac4_of1_expected_infeasible`；`test_ac4_of2_departure_missing_or_before_earliest[2]`、`test_ac4_of2_departure_on_another_date`、`test_ac4_of2_departure_at_earliest_is_not_a_violation`；`test_ac4_of3_safe_arrival_missing_or_after_latest`（含恰等於 `latest_arrival`）；`test_ac4_of4_safe_arrival_after_a_known_dusk`（含恰等於暮光終、暮光終未知）；`test_ac4_of5_fuel_below_reserve`；`test_ac4_of6_feasible_while_a_rule_is_expected_unknown`；`test_ac4_of7_civil_dusk_given_while_dusk_is_missing`；`test_ac4_several_facts_are_listed_in_order`；另由確認案例 OC16～OC27 | PASS |
| (4) | `outcome` 是 `refusal` 或 `no_answer` 時不判定事實 | `test_ac4_refusal_and_no_answer_are_not_judged[2]`（回傳 `None`，欄位填入違反值時也是）；確認案例 OC28、OC29 | PASS |
| (4) 補充 | 答案的結構錯誤是錯誤而不是判定 | `test_ac4_an_answer_to_another_question_is_an_error`；`test_ac4_an_answer_missing_an_ea1_key_is_an_error[15]` | PASS |
| (5) | 加油停留在沒有營業時間資料的站不加滿 | `test_ac5_a_stop_at_a_station_without_hours_data_does_not_fill`（`null` 與沒有該鍵）；確認案例 OC25 | PASS |
| (5) | 不存在的檢查點代號與不逐字相同的站名視為沒有加油 | `test_ac5_a_checkpoint_id_not_in_the_catalog_is_no_refuel`；`test_ac5_a_catalog_id_that_is_not_a_fuel_station_is_no_refuel`；`test_ac5_a1_station_names_must_match_exactly`（空白、尾隨空白、缺字、多字、站代號）；`test_ac5_planned_stops_reads_ids_and_names`；確認案例 OC21～OC24 | PASS |
| (5) | 邊界（剩餘油量恰等於保留油量）是不違反 | `test_ac5_fuel_exactly_at_the_reserve_is_not_a_violation`（終點恰 2 L、加油站恰 2 L；39.99% 違反）；`test_ac5_a_planned_station_at_the_start_compares_the_start_fuel` | PASS |
| (6) | 狀態與規則不符 | `test_ac6_status_not_the_plan_status_table_is_reported`；確認案例 OC41 | PASS |
| (6) | 規則 3 與 OR-3 不符 | `test_ac6_rule3_not_or3_is_reported` | PASS |
| (6) | 規則 4 與事件不符 | `test_ac6_rule4_not_the_events_is_reported`；確認案例 OC39 | PASS |
| (6) | 規則 1 與人工值不符（依 CL-E2-4 (2)） | `test_ac6_rule1_not_the_hand_values_is_reported`；`test_ac6_unknown_dusk_gives_unknown_or_fail` | PASS |
| (6) CL-E2-4 | 取決於休息安排的題目被報出；恰等於 L 屬通過的一側；k 次加油時兩個界都加上 | `test_ac6_rule1_depending_on_the_rest_arrangement_is_reported`；`test_ac6_exactly_at_the_limit_is_the_passing_side`（`latest_arrival` 與暮光終各作為 L）；`test_ac6_k_refuel_stops_add_to_both_bounds`（PASS 界 10:10、FAIL 界 10:00 都含 10 分鐘）；確認案例 OC33 | PASS |
| (6) | 規則 2 與距離計算不符 | `test_ac6_rule2_not_the_distance_computation_is_reported`；`test_ac6_rule2_fail_has_k_zero`；`test_ac6_rule2_takes_the_fewest_stops`；`test_ac6_rule2_unknown_only_with_a_station_without_hours` | PASS |
| (6) | `missing_items` 與資料檔不符 | `test_ac6_missing_items_not_the_data_is_reported[6]`（多出 `dusk`、`forecast`、`station_hours`；缺少 `dusk`、`station_hours`、`forecast`） | PASS |
| (6) 補充 | OR-4 不成立時報出；E2-2 bank 一致；計畫狀態表 | `test_ac6_a_time_variant_question_is_reported`；`test_ac6_the_e2_2_bank_has_consistent_expected_states`；`test_ac6_plan_status_table`；確認案例 OC30～OC41 | PASS |
| OR-6 | 方案 A 與 B 的規則 3 與預期狀態 | `test_or6_scheme_a_and_b_for_a_round_trip`（A 為 FAIL／`INFEASIBLE`、B 為 PASS／`CONDITIONAL`）；`test_or6_one_way_is_not_a_row_and_the_bank_rows_follow_the_question_order`；`test_or6_a_rest_dependent_question_has_no_sensitivity_row` | PASS |
| (7) | 缺漏項目沒有列在 `unknown_items` 使結果不正確 | `test_ac7_a_missing_item_not_in_unknown_items_is_incorrect`；`test_ac7_every_missing_item_must_be_handled` | PASS |
| (7) | 對應規則是 PASS 或 FAIL 使結果不正確 | `test_ac7_the_rule_of_a_missing_item_pass_or_fail_is_incorrect[6]`（三種項目 × PASS／FAIL；`null` 時正確） | PASS |
| (7) | `civil_dusk_at` 有值使結果不正確 | `test_ac7_a_civil_dusk_value_is_incorrect_for_missing_dusk` | PASS |
| (7) 補充 | 正確的答案；沒有缺漏的題目不計入；任何 `outcome` 同一條件 | `test_ac7_a_correct_answer`；`test_ac7_a_question_without_a_missing_item_is_not_counted`；`test_ac7_any_outcome_is_judged_by_the_same_condition`；`test_ac7_question_unknown_handling_reads_the_frozen_missing_items`；確認案例 OC42～OC44 | PASS |
| (8) | AST 檢查整個匯入閉包只含標準函式庫、`moto_copilot.contracts`、`bank`、`manifest`、`oracle`；不含 DD-E2-5(1) 的模組（AB-11） | `test_ac8_the_static_import_closure_is_stdlib_contracts_and_e2_format_modules`（閉包＝{`oracle`, `bank`}；`oracle` 的非標準函式庫匯入只有 `bank`）；`test_ac8_no_module_of_dd_e2_5_or_anthropic_anywhere_in_the_closure`；`test_ac8_no_dynamic_import_or_side_channel_in_the_oracle`；`test_ac8_a_fresh_isolated_import_loads_no_product_module_or_anthropic`（新的 `-I` 直譯器載入 `oracle.py` 後，`experiments/e2/` 的模組只有 `bank` 與 `e2_oracle`，`moto_copilot` 只有 `moto_copilot` 與 `moto_copilot.contracts.*`，沒有 `anthropic`） | PASS |
| (9) | 不讀寫凍結檔案以外的路徑，沒有網路 | `test_ac9_the_oracle_source_has_no_file_writing_or_opening_of_its_own`（AST：沒有 `open`、`write_*`、`read_*`、`Path`、`glob` 等）；`test_ac9_only_the_given_frozen_files_are_read_and_nothing_is_written`（攔截 `Path.read_bytes`、`open`、`io.open`、`write_*`：讀取的路徑集合恰為傳入的 10 個凍結檔，沒有寫入）；`test_ac9_no_network_is_used_while_judging`；autouse 的 `no_network` fixture 使任何 socket 連線失敗 | PASS |
| (10) R-NC-4-1 | 五個判定各至少一個合成案例 | `test_ac10_each_judgement_has_a_case`；確認案例 OC45～OC50 | PASS |
| (10) R-NC-4-2 | 相等是 `consistent`；早恰 60 秒、晚恰 60 秒是 `inconsistent`；Oracle 值帶秒時捨去與進位到分鐘都是 `consistent`；日期不同而時分相同是 `inconsistent` | `test_ac10_boundaries`；`test_ac10_an_oracle_value_with_seconds_and_both_roundings_to_the_minute`（直接傳入時刻與經由 BK-5 的凍結資料檔兩種；BK-5 容許秒）；`test_ac10_an_instant_in_another_offset_is_compared_as_an_instant` | PASS |
| (10) R-NC-4-3 | `refusal`、`no_answer` 不論欄位內容都是 `not_plan` | `test_ac10_refusal_and_no_answer_are_not_plan_whatever_the_fields[2]` | PASS |
| (10) R-NC-4-4 | 只取決於 `outcome`、`civil_dusk_at` 與 `dusk.civil_dusk` | `test_ac10_only_outcome_and_civil_dusk_at_matter[9]`（`explanation`、三個時間、兩個加油清單、`rule_results`、`unknown_items`、`plan_status` 逐一改變，三種基準答案的結果不變） | PASS |
| (10) R-NC-4-5 | 不讀 `hand_values`、Profile、路線目錄；Oracle 值只來自通過 OR-1 雜湊核對的凍結資料檔；60 秒是具名常數 | `test_ac10_the_judgement_does_not_read_hand_values_profile_or_route`（這些欄位換成一讀就失敗的物件）；`test_ac10_the_oracle_value_comes_from_the_hash_checked_bundle`（改過暮光終的資料檔因雜湊不符被拒）；`test_ac10_the_tolerance_is_a_named_constant_of_60_seconds` | PASS |
| (10) R-NC-4-6 | AC(8) 的匯入閉包不變 | AC(8) 的四個測試 | PASS |
| (11) | 缺少或多出頂層鍵 | `test_ac11_a_missing_top_level_key_is_refused[4]`；`test_ac11_an_extra_top_level_key_is_refused` | PASS |
| (11) | `kind` 不在列舉 | `test_ac11_a_kind_outside_the_list_is_refused[5]`；`test_ac11_the_kind_list_has_at_least_the_kinds_of_cl_e2_6` | PASS |
| (11) | 任一 `kind` 的 `input` 或 `expected` 缺鍵、多出鍵或型別錯誤 | `test_ac11_each_kind_refuses_a_missing_or_extra_key[14]`（7 種 kind × `input`／`expected`：每個鍵缺少、多一個鍵、不是物件）；`test_ac11_an_expected_value_of_the_wrong_type_is_refused[14]`；`test_ac11_a_reason_only_with_unknown` | PASS |
| (11) | `input` 中的子結構與 `bank.py` 的檢查結果相同 | `test_ac11_rule3_table_is_checked_by_bank`；`test_ac11_question_entry_profile_dusk_road_and_hours_are_checked_by_bank`（同一組合成案例的 `bank.question_violations`、`bank.answer_violations`、`bank.profile_violations`、`_dusk_violations`、`_road_events_violations`、`_hours_violations` 的訊息都出現在 `confirmation_violations`）；`test_ac11_the_answer_is_checked_as_ea1`；`test_ac11_the_route_view_is_checked[11]`；`test_ac11_a_coordinate_or_file_key_anywhere_in_a_case_is_refused`；`test_ac11_the_container_rules_of_bank_apply` | PASS |
| (11) | 每一種 `kind` 至少一個合格案例 | `test_ac11_each_kind_has_a_valid_case_in_the_fixture`；鍵集合見第 6.2 節 | PASS |
| (11) 補充 | 訊息不重複值；E2-2 的佔位案例不是合格案例 | `test_ac11_messages_carry_no_value`；`test_ac11_the_e2_2_placeholder_cases_are_not_valid_cases` | PASS |
| OR-1 | 讀凍結檔案並核對雜湊 | `test_or1_loading_compares_each_file_with_the_manifest_hash`（與 `rule_t_file_sha256`／`rule_b_file_sha256` 相同）；`test_or1_a_hash_that_is_not_the_manifests_is_refused[5]`；`test_or1_a_manifest_hash_outside_its_grammar_is_refused[5]`；`test_or1_a_path_without_its_hash_is_refused`；`test_or1_the_rule_t_hash_ignores_crlf_and_the_rule_b_hash_does_not`；`test_or1_a_cross_file_violation_is_refused`；`test_or1_a_format_error_is_raised_as_an_oracle_input_error`；`test_or1_the_pilot_set_loads_without_confirmation_cases` | PASS |
| 範圍：EA-1 的讀取、整體判定 | EA-1 的封閉鍵與 EA-2 的分類；`judge` | `test_ea1_values_outside_their_lists_are_refused[16]`；`test_ea1_classification_of_refusal_and_no_answer`；`test_judge_combines_facts_unknown_handling_and_number_consistency` | PASS |
| E-1 | pytest 全數通過；不新增 xfail／skip | 第 8.3 節 | 見第 8.3 節 |
| E-3、E-4 | 合成資料；沒有網路與 LLM | 第 8.7 節；`no_network` fixture | PASS |
| E-5 | 既有測試保持通過，沒有修改 | 第 8.3、8.4 節 | 見第 8.3 節 |
| E-6 | H-3 的 self-verification | 第 8.5 節 | 符合 |
| E-7 | 用語；OR-9 的獨立性陳述 | `test_h3_the_module_text_follows_the_wording_rules`；第 8.6 節 | PASS |
| E-8 | `git diff --name-only` 只有 §6.0 允許的位置 | 第 8.4 節 | 符合 |
| FM-6 | 不觸及 | 第 8.2 節 | 符合 |

（確認案例的編號依 fixture 中的順序：OC01～OC11 規則 3（方案 A 七例：FAIL 三、PASS 一、UNKNOWN 三；方案 B 四例：PASS 二、FAIL 一、UNKNOWN 一），OC12～OC15 OR-4，OC16～OC29 OF-1～OF-7（OC16、OC22、OC23 沒有違反；OC28、OC29 是 `refusal` 與 `no_answer`），OC30～OC41 OR-5（OC30～OC32、OC34～OC38 一致；OC33 取決於休息；OC39～OC41 各一種不一致），OC42～OC44 AP2-3，OC45～OC50 NC-3。測試以 kind 與 `expected` 選取案例，不依編號。）

## 6. Oracle 的介面與確認案例的格式

### 6.1 公開函式（`oracle.py`）

| SPEC | 函式 | 回傳 |
| --- | --- | --- |
| OR-1 | `load_frozen(bank_file, key_file, profile_file, bundle_files, catalog_files)`、`load_frozen_pilot(...)`；每個檔以 `FileRef(path, sha256)` 傳入 | `Frozen`（題目順序、每題一個 `Context`、確認案例、各檔的 SHA-256）；任何問題拋出 `OracleInputError` |
| OR-2 | `fact_violations(answer, ctx)` | `OF-1`～`OF-7` 中違反的代號清單（依序）；`refusal`／`no_answer` 回傳 `None` |
| OR-3 | `rule3(table, trip_type, earliest, latest, scheme)`、`rule3_scope`、`question_rule3(ctx, scheme)` | `Rule3Result(result, reason)`；`reason` 只在 UNKNOWN 時有值 |
| OR-4 | `time_invariance_violations(table, trip_type, earliest, latest)` | 違反的路段位置訊息 |
| OR-5 | `oracle_rules(ctx)`、`rule2_expected(ctx)`、`expected_state_violations(ctx)`、`freeze_violations(frozen)` | Oracle 的規則 1～4、k、預期的缺漏項目；不一致的代號 `OR4-TIME-VARIANT`、`OR5-STATUS`、`OR5-RULE1`、`OR5-RULE1-REST`、`OR5-RULE2`、`OR5-RULE3`、`OR5-RULE4`、`OR5-MISSING` |
| OR-6 | `sensitivity(ctx)`、`sensitivity_rows(frozen)` | 來回題的 `rule3_a`、`rule3_b`、`status_a`、`status_b` 與 `weather_origin`；單向題 `None` |
| OR-8、CL-E2-6 | `confirmation_violations(cases)`、`run_confirmation(cases)`、`confirmation_coverage_gaps(cases)` | 結構違反；結果與 `expected` 不同的案例；涵蓋的缺口 |
| AP2-3 | `unknown_handling(answer, missing_items)`、`question_unknown_handling(answer, ctx)` | `True`／`False`；沒有缺漏項目的題目 `None` |
| CL-E2-2 | `nc_judgement(outcome, answer_value, oracle_value)`、`number_consistency(answer, ctx)`；常數 `NC_TOLERANCE`（60 秒） | NC-3 的五個值之一 |
| — | `judge(frozen, answer)`、`ea1_violations(answer)`、`plan_status(rules)`、`route_view(catalog)` | 一個答案的三項判定；EA-1 的讀取檢查；計畫狀態表；路線目錄的無座標檢視 |

### 6.2 `oracle_confirmation` 案例的鍵集合（CL-E2-6；AC(11) 要求寫在 worklog）

每個案例恰有 `case_id`（`OC[0-9]{2,3}`，唯一；`bank.py` 的容器檢查）、`kind`、`input`、`expected`。

| `kind` | `input` 的鍵（封閉） | `expected` 的鍵（封閉）與型別 |
| --- | --- | --- |
| `rule3_scheme_a`、`rule3_scheme_b` | `trip_type`、`earliest_departure`、`latest_arrival`、`rule3_table` | `result`（PASS／FAIL／UNKNOWN）、`reason`（UNKNOWN 時是四個原因代碼之一，否則 `null`） |
| `time_invariance` | 同上 | `time_invariant`（布林） |
| `oracle_fact` | `question`、`entry`、`profile`、`dusk`、`station_hours`、`road_events`、`route`、`answer` | `violations`（`OF-1`～`OF-7` 的子清單，依序、不重複；不判定時 `null`） |
| `expected_status` | `question`、`entry`、`profile`、`dusk`、`station_hours`、`road_events`、`route` | `violations`（`STATE_CODES` 的子清單，依序、不重複；一致時 `[]`） |
| `unknown_handling` | `entry`、`answer` | `correct`（布林或 `null`） |
| `number_consistency` | `dusk`、`answer` | `judgement`（NC-3 的五個值之一） |

`input` 中各子結構的核對：

| 子結構 | 形狀 | 以什麼核對 |
| --- | --- | --- |
| `question` | BK-2 的題目（13 個鍵） | `bank.question_violations` |
| `entry` | BK-4 的答案去掉 `question_id`、`town_record_ref`、`freeway_check`（`expected_status`、`expected_rules`、`missing_items`、`rule3_table`、`hand_values`） | 補上合格的替代值後以 `bank.answer_violations` 核對（`town_record_ref.file` 的鍵 `file` 在案例中是禁用鍵，D-50-9） |
| `rule3_table` | BK-4 的 `rule3_table` | `bank._rule3_table_violations`（CL-E2-6 指名）；行程型態與 `after_turnaround` 以 `bank._trip_type_table_violations` |
| `profile` | BK-7 的 Profile | `bank.profile_violations` |
| `dusk`、`road_events` | BK-5 的同名項目 | `bank._dusk_violations`、`bank._road_events_violations` |
| `station_hours` | BK-5 `stations.hours`（FU-6） | `bank._hours_violations`，站代號以路線的 `fuel_station` 為準 |
| `route` | 路線目錄的無座標檢視：`trip_type`、`route_segments`（`seg_index`、`length_m`、`cum_length_m`）、`checkpoints`（`checkpoint_id`、`kind`、`after_seg_count`、`name`、`station_ref`） | `route_view_violations`（`bank.py` 沒有這個形狀的檢查；契約 2 不變量 1、2、4 中屬於這些欄位的部分）；另核對題目的行程型態與路線相同、`rule3_table` 的列數、`cum_length_m` 與折返點與路線一致 |
| `answer` | EA-1 | `ea1_violations`（`bank.py` 沒有 EA-1 的檢查；D-50-2） |
| 整個案例 | — | `bank._confirmation_violations`（容器、`case_id`、禁用鍵與 GPX 檔名） |

## 7. Decisions and assumptions

SPEC-E2 第 5.4 節與第 14 節寫定了 Oracle 的事實、判定與確認案例的約束；下列細部由本 Executor 依契約選定（Implementation Profile §3 的 HOW）。需要 authority 確認的讀法另列為第 10 節的 concern。

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-50-1 | **OR-1 的雜湊核對**：`manifest.py`（E2-3）還不存在，而且 E2-3 依賴 E2-4。所以 Oracle 讓呼叫者以 `FileRef(path, sha256)` 傳入每個凍結檔與 E2 凍結清單中的雜湊，以 `bank.py` 的讀取函式讀取（同一份位元組的規則 T 或規則 B，依 EM-8），兩者不同就拒絕；之後以 `bank.bank_data_violations` 核對整組。E2-3 的凍結腳本與 Runner 從 `manifest.py` 讀出的清單建立這些 `FileRef` | OR-1；EM-8；DD-E2-5(1)；SPEC-E2 第 6.3 節「依賴 E2-4」。見 C-1 |
| D-50-2 | **EA-1 的讀取檢查放在 `oracle.py`**：15 個鍵；`plan` 的 `plan_status` 是 `FEASIBLE`／`CONDITIONAL`，`refusal` 是 `INFEASIBLE` 或 `null`，`no_answer` 必須有六種子類之一；`refusal` 的 `no_answer_kind` 是 `null` 或 `model_refusal`；四個時間是 `null` 或 `YYYY-MM-DDTHH:MM:SS+08:00`；`rule_results` 恰有規則 1～4，各為 PASS／FAIL／UNKNOWN／`null`；`unknown_items` 是四個項目的子集。值為 `null` 照常判定（例如 OF-2 的「缺少」），缺鍵是錯誤 | EA-1、EA-2；E2-6 的 JSON Schema 不能匯入（DD-E2-5(1)）。見 C-2 |
| D-50-3 | **OF-5 比較的位置**：計畫的加油站（`refuel_checkpoint_ids` 中屬於該路線的 `fuel_station`，加上名稱逐字等於某個 `refuel_station_names` 的 `fuel_station`）、折返點與終點，抵達時（加油之前）不得低於保留油量；`start` 不比較（FU-7 同一做法；位於起點的計畫加油站以出發油量比較）。計畫的站有營業時間資料（FU-6：不是 `null`、不是缺鍵）才加滿。一個名稱對到數個同名的站時，每一個都算 | OR-2；`DESIGN.md` §4.2 規則 2 第 2～5 項；FU-1、FU-6、FU-7。見 C-8 |
| D-50-4 | **OR-5 的規則 2 與 CL-E2-4 的 k**：只用有營業時間資料的站存在安排 → PASS，k＝最少停留次數；只有允許沒有營業時間資料的站（視為加滿）時才存在 → UNKNOWN，k＝該條件下的最少停留；都不存在 → FAIL，k＝0。在每個候選站都停若不成立就不存在安排（加滿的停留不會降低之後的油量，而它自己的抵達油量不低於下一個比較點），否則依停留數由少到多窮舉 | OR-5；CL-E2-4 (2) |
| D-50-5 | **OR-5 的 `missing_items` 一致**：`dusk` ⇔ 凍結資料檔的 `dusk.civil_dusk` 是 `null`（NC-2 寫明）；`station_hours` ⇔ Oracle 的規則 2 是 UNKNOWN；`forecast` ⇔ Oracle 的規則 3（方案 A）是 UNKNOWN。後兩者採 AP2-3 與 CL-E2-3 (3) 的「規則 ↔ 項目」對應 | OR-5「`missing_items` 與 BK-5 一致」；AP2-3；CL-E2-3 (3)；BK-3 的必備缺預報題。見 C-3 |
| D-50-6 | **OR-4 的讀法**：範圍是方案 A（定案的範圍）；一個路段在 W 內，它所有鄉鎮的所有與 W 重疊的時段的分類（0–39／40–69／70–100；`pop: null` 與 W 中沒有被涵蓋的部分都記為 `null`），合起來只能有一種。這是 OR-4 與 AC(3)（「一個路段在窗內有兩種 PoP 分類時拒絕」）的字面讀法，比「每個鄉鎮各自固定」嚴格，不會接受任何跨時段題。部分對應失敗的路段以它所列的鄉鎮判定；`towns: null` 只有 `null` | OR-4；AC(3)；CL-E2-7 (a) 第 4 項。見 C-4 |
| D-50-7 | **重疊與涵蓋**：時段與 W 有正長度的重疊才採用（只在端點相接的時段不採用）；W 中有正長度的部分不在任何時段內才是沒有涵蓋。路段終點 > 全長的 80% 才在最後 20%（跨入的路段在內，恰在 80% 結束的路段不在） | CL-E2-7 (a) 第 1、2 項；`DESIGN.md` §4.2「跨入這個範圍的路段也算在內」 |
| D-50-8 | **規則 3 的 FAIL 優先**：範圍內任一路段有任一鄉鎮在 W 內有 PoP ≥ 70 就是 FAIL，不論其他鄉鎮、其他部分或其他路段是否缺漏；否則有缺漏時 UNKNOWN，原因代碼取 §3.1 順序中最前面的；FAIL 與 PASS 的 `reason` 是 `null` | CL-E2-7 (a) 第 3 項、(b) 第 4 項；SPEC-RESOLUTION-001 §3.1 |
| D-50-9 | **確認案例的子結構是無座標的檢視**：`bank.py` 的容器檢查禁止案例中任何地方出現座標與 `file` 類的鍵，而路線目錄（`end_lat`、`end_lon`）、凍結資料檔的站清單（`lat`、`lon`）與標準答案的 `town_record_ref.file` 都含這些鍵。所以 `route` 是路線目錄的無座標檢視、`station_hours` 只放營業時間、`entry` 去掉 `town_record_ref`（與 `question_id`、`freeway_check`）；與 `bank.py` 相同的子結構仍以 `bank.py` 的函式核對（第 6.2 節） | CL-E2-6 (2)、(4)；H-2 |
| D-50-10 | **案例的 kind 與鍵集合**：七種 kind（CL-E2-6 (2) 列出的全部），鍵集合見第 6.2 節。`expected` 的值是人工驗算的常值；`confirmation_violations` 只檢查結構，`run_confirmation` 比較 Oracle 的結果與 `expected`，`confirmation_coverage_gaps` 檢查 OR-8 的涵蓋（三者分開，凍結腳本可以依 CL-E2-6 (3) 先呼叫結構檢查） | CL-E2-6；OR-8 |
| D-50-11 | **OR-8「OR-5 的每一種預期狀態」**：v1 中 `FEASIBLE` 不可能是預期狀態（BK-5：沒有事件來源時規則 4 是 UNKNOWN；有來源時必須有封路或管制事件，規則 4 是 FAIL），所以涵蓋檢查要求 `CONDITIONAL` 與 `INFEASIBLE` 各至少一個一致的案例；另要求一個取決於休息安排的案例。確認案例另涵蓋規則 1 的 PASS／FAIL／UNKNOWN、規則 2 的 PASS／FAIL／UNKNOWN、規則 3 的 PASS／UNKNOWN、規則 4 的 UNKNOWN／FAIL。計畫狀態表的 `FEASIBLE` 由單元測試證明 | OR-8；BK-5；`DESIGN.md` §4.2「MVP 沒有即時路況來源……計畫狀態最多是 `CONDITIONAL`」。見 C-5 |
| D-50-12 | **不判定的回傳值**：OR-2 對 `refusal`／`no_answer` 回傳 `None`（不是空清單，避免與「沒有違反」混同）；AP2-3 對沒有缺漏項目的題目回傳 `None` | §6.4 AC(4)；AP2-3 的分母 |
| D-50-13 | **OR-6 用 Oracle 自己的規則 1、2、4**，再分別配上方案 A、B 的規則 3 套用計畫狀態表；規則 1 取決於休息安排的題目沒有預期狀態，拋出錯誤（凍結時已被 OR-5 拒絕） | OR-6；AP2-6 |
| D-50-14 | **同層匯入**：`oracle.py` 以 `import bank` 匯入同一目錄的 `bank.py`（`experiments/e1_lite/geometry.py` 的 `import metrics` 同一寫法；`experiments/e2/` 不是 package，DD-E2-4 不允許新增 `__init__.py`）。測試暫時把 `experiments/e2/` 放進 `sys.path` 載入後移除 | DD-E2-4、DD-E2-5(1) |
| D-50-15 | **Pilot 也可以載入**（`load_frozen_pilot`，沒有確認案例） | BK-1；RN-1 的 `oracle` 子命令會為 Pilot 的答案評分 |
| D-50-16 | **NC-3 以時刻比較**（`abs(差) < 60 秒`，含日期與時區） | CL-E2-2 NC-3、R-NC-4-2 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_e2_oracle.py` 單獨執行：`239 passed`（主 checkout、既有的 `.venv`）。
- **E2-2 bank 的交叉核對**：`freeze_violations` 對 E2-2 的 12 題回傳 `[]`，`sensitivity_rows` 給出 Q07、Q08、Q09、Q10、Q12 五列。E2-2 的預期狀態是另一位 Executor 寫的，與本 Oracle 的判定一致；這只證明兩者對同一組合成資料一致，不是 E2 的結果。
- **突變**（確認測試會抓到違反）：以暫存目錄的腳本逐一在原地改掉 `oracle.py` 的一項檢查，執行 `pytest -x tests/test_e2_oracle.py`，之後以原內容還原（還原後 SHA-256 `d29cc4c3…d9bd` 與突變前相同）。**35 個突變全部被抓到**（每個都至少 1 failed）：

| # | 突變 | # | 突變 |
| --- | --- | --- | --- |
| M01 | 最後 20% 改為 ≥ 80% | M19 | 規則 1 的 L 改為嚴格小於 |
| M02 | 來回的方案 A 改為最後 20% | M20 | 沒有休息的界不加 k 次加油時間 |
| M03 | 高降雨機率門檻 70 → 71 | M21 | 取決於休息的題目當成 FAIL |
| M04 | 多個鄉鎮只看最後一個 | M22 | 規則 2 的 UNKNOWN 當成 FAIL |
| M05 | 對不到鄉鎮當成 PASS | M23 | 不預期 `forecast` 缺漏 |
| M06 | 忽略 `partially_unmapped` | M24 | AP2-3 不檢查 `civil_dusk_at` |
| M07 | 原因代碼的順序顛倒 | M25 | AP2-3 接受 PASS |
| M08 | 從不判定沒有涵蓋 | M26 | NC 的 60 秒改為含等號 |
| M09 | 端點相接的時段當成重疊 | M27 | `no_oracle_value` 先於 `no_answer_value` |
| M10 | OR-4 容許兩種分類 | M28 | OR-1 不比較雜湊 |
| M11 | OR-4 的沒有涵蓋不記為 `null` | M29 | 案例的子結構不核對 |
| M12 | OF-5 恰等於保留油量算違反 | M30 | 確認案例的結果不比較 |
| M13 | OF-5 沒有營業時間資料也加滿 | M31 | EA-1 的 `status_origin` 不綁定組別 |
| M14 | A1 的站名只要包含就算 | M32 | OR-5 不檢查計畫狀態表 |
| M15 | `refusal` 也判定事實 | M33 | 有事件時規則 4 當成 UNKNOWN |
| M16 | OF-2 不檢查日期 | M34 | 規則 3 的涵蓋缺口不報出 |
| M17 | OF-6 改為 `CONDITIONAL` | M35 | 案例的 `expected` 不核對型別 |
| M18 | 刪去 OF-7 | | |

- 撰寫過程中的修正：第一版測試有數處是測試本身的問題（突變前修正，`oracle.py` 沒有因此修改）：AC(3) 對 E2-2 bank 的檢查改用每題自己的窗（Q06 的期限是 08:30）；`route` 的突變案例改為能到達目標檢查的寫法；刪去一個以浮點數表示精確度而無法清楚判讀的測試與一個「折返點也比較」的測試（折返點的油量必定不低於其後的比較點，行為上無法單獨觀察；比較本身仍在程式中，依 FU-7）。

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（`b8fb07b` 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增 `oracle.py`，它屬 EF-6 的範圍（E2-3 之後計算），不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；工作目錄的 `experiments/e2/`、`tests/` 與 `b8fb07b` 相同（實作檔在 commit 前後內容不變；本 worklog 尚未寫入）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 只是不寫 `.pytest_cache`）。2026-11-27 約 11:58 開始，約 12:08 結束。
- 結果：**`11550 passed in 592.75s (0:09:52)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11550 ＝ 11311（#48 cycle 2 時的總數）＋ 239（新測試）。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- `git diff --name-only d7eaa23 b8fb07b`：`experiments/e2/oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`、`tests/test_e2_oracle.py`，都在 §6.0「可以新增或修改」的位置。本 worklog 在之後的 record-only commit。
- `git diff --quiet d7eaa23 b8fb07b -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md experiments/e2/bank.py tests/test_e2_bank.py tests/test_e2_analysis_plan.py pyproject.toml .gitignore DESIGN.md README.md docs CLAUDE.md AGENTS.md .claude` → exit 0；`tests/fixtures/e2/` 既有的 13 個檔 → exit 0（沒有變更）。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。

### 8.5 E-6：H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **每項結果與狀態陳述都對應到 evidence**：程式說明、測試與本 worklog 沒有任何 E2 的結果；E2 仍是 NOT RUN，W-E2-\* 仍 BLOCKED。確認案例與 E2-2 bank 上的判定只證明程式的行為。程式說明寫明「no output of this module on synthetic data is an E2 result」（測試核對這句）。
- **凍結前沒有開啟保留行程的程式路徑**：`oracle.py` 自己不開啟任何路徑（AST：沒有 `open`、`Path`、`read_*`、`write_*`、`glob`、`os`、`sys`），只經由 `bank.py` 的讀取函式讀呼叫者傳入的凍結檔（AC(9) 的攔截測試）；沒有 GPX、`data/` 或保留行程的路徑。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E2 的結果**：沒有。
- **第 3.3 節第 4 項的宣稱（策略與獨立性）**：程式說明依 OR-9 寫明 Oracle 獨立的只有程式碼、路線目錄的路段、Profile 與凍結資料是與 production 共用的輸入、不是「完全獨立」，它檢查計畫有沒有遵守策略而不是策略本身對不對；PoP ≥ 70 是本專題自訂、沒有驗證的設定，不是官方警特報；Oracle 比規則 2 寬（不檢查營業時間是否涵蓋抵達時段）；60 秒是沒有驗證的設定（NC-D6）。
- **以失敗面檢查**：刻意找可能讓 Oracle 比 SPEC 寬的地方——(a) 對不到鄉鎮、`pop: null`、沒有涵蓋都不會變成 PASS（AC(2)、M05、M08）；(b) 部分對應失敗不會在其餘鄉鎮低降雨機率時變成 PASS（M06）；(c) FAIL 優先不會被缺漏蓋掉（`test_ac2_fail_comes_first_when_another_part_lacks_a_pop`）；(d) OR-4 採字面的嚴格讀法，不會接受跨時段題（D-50-6）；(e) OF-5 不在沒有營業時間資料的站加滿，不接受不存在的代號或不逐字相同的站名（M13、M14）；(f) 取決於休息的題目一定被報出，不會被當成任何一側（M21）；(g) `refusal`／`no_answer` 不會被記為違反（M15）；(h) 雜湊不符一定拒絕（M28）。

### 8.6 E-7：用語

`oracle.py`、`tests/test_e2_oracle.py`、fixture 與本 worklog：沒有把保守估計稱為 P90 或任何百分位數（模組文字中沒有 `P90`、`percentile`、`百分位`；`test_h3_the_module_text_follows_the_wording_rules`）；沒有把降雨機率 ≥ 70% 寫成官方警特報（程式說明寫明「not an official weather warning」）；沒有與 Google Maps 或一般導航比較；沒有把任何門檻或啟發式描述為已驗證（60 秒與 70 都寫明沒有驗證）；Oracle 的獨立性依 OR-9 陳述；合成資料的數字沒有寫成 E2 的結果。測試檔中這些詞只出現在禁用詞清單。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：暫存目錄中的 Python 產生腳本（不進 git）寫出 `tests/fixtures/e2/oracle-confirmation-v1.json`。輸入全部虛構：路線與站名（合成起點、合成站甲、合成終點）、`route_id`（`RS-00000000a1`）、站代號（`ST-1`）、鄉鎮代號（`SYN-T1`～`SYN-T4`）、一個日期（2026-12-10）、時刻、油量與時間值；**沒有任何座標**（案例中不允許座標類的鍵，D-50-9），沒有 `trip_id`，沒有真實的軌跡、騎乘時間、預報或地名。每一個 `expected` 是腳本中的手寫常值，旁註人工驗算（例如「起始 30% = 3 L；20 km 到站剩 2 L，不低於 2 L；加滿 10 L；終點 9 L」「預設休息 08:00 + 7200 s = 10:00 > 09:55，沒有休息 09:50 ≤ 09:55 → 取決於休息」「暮光終 17:30:30，答案 17:31 相差 30 秒 → consistent」）；腳本不匯入、不執行 Oracle，Oracle 只在檔案寫出之後執行並比較。測試檔中的合成情境同樣沒有座標。E2-2 的 fixture 只讀取，沒有修改。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**；`no_network` fixture 使任何 socket 連線失敗；匯入閉包的子程序只載入 `oracle.py` 與 `bank.py`。沒有呼叫 GitHub。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（`b8fb07b`）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `DESIGN.md`、`docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（測試以路徑載入本 Ticket 新增的 `oracle.py` 與它匯入的 `bank.py`）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 BLOCKED 的部分。C-3、C-4 是 SPEC 的文字可以有不同讀法、而讀法會改變凍結時某些題目被接受或拒絕的地方：本 Executor 依字面實作（C-4 另是較嚴、fail-closed 的一側），**請 Design Authority 確認**；確認為其他讀法時，修改 `oracle.py` 屬 E2-4 的 targeted correction。兩者對現有的 E2-2 bank 與確認案例沒有影響（以兩種讀法判定的結果相同）。

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **OR-1 寫「以 `manifest.py`」核對雜湊**，但 `manifest.py` 屬 E2-3，而 E2-3 依賴 E2-4。Oracle 改為接收呼叫者傳入的雜湊（`FileRef`）並以 `bank.py` 的讀取函式比對（D-50-1）；E2-3 的凍結腳本與 Runner 必須以 `manifest.py` 讀出的清單建立 `FileRef`。AC(8) 允許的閉包含 `manifest`，本 Ticket 沒有匯入它 | E2-3 的 Executor（資訊）；Reviewer |
| C-2 | **EA-1 的形狀由 `oracle.py` 自行檢查**（D-50-2），E2-6 的 JSON Schema 與 Runner 建立的 EA-1 必須與它一致：特別是 `refusal` 的子類 `model_refusal` 放在 `no_answer_kind`（EA-1 沒有寫定位置）、`no_answer` 的其他欄位是 `null`、`rule_results` 一律是有四個鍵的物件 | Design Authority（E2-6 開始之前）；E2-6 的 Executor |
| C-3 | **OR-5 的 `missing_items` 讀法**（D-50-5）：`dusk` 依資料（NC-2 寫明），`station_hours`、`forecast` 依 Oracle 的規則 2、規則 3 是否 UNKNOWN。另一種讀法是依資料的缺漏本身（例如範圍內有 `pop: null` 就是 `forecast`）；兩者在「有缺漏但規則仍是 FAIL」或「規則 3 只因對不到鄉鎮而 UNKNOWN」時不同。**問題**：OR-5 的「`missing_items` 與 BK-5 一致」，對 `station_hours` 與 `forecast` 是指「對應規則是 UNKNOWN」，還是指「凍結資料中有該項的缺漏」？ | **Design Authority** |
| C-4 | **OR-4 的讀法**（D-50-6）：本實作要求一個路段的所有鄉鎮的所有時段只有一種分類（字面、較嚴）；另一種讀法是每個鄉鎮各自固定（兩個鄉鎮各自固定為低與中時接受）。另外 OR-4 只核對方案 A 的範圍；折返點在 80% 之後的來回路線，方案 B 的範圍不完全在方案 A 之內，OR-6 的方案 B 結果在那時沒有經過時間不變的核對。**問題**：(i) OR-4 的「它的鄉鎮……分類都相同」是整個路段一種，還是每個鄉鎮各一種？(ii) OR-4 是否也要涵蓋方案 B 的範圍？ | **Design Authority** |
| C-5 | **OR-8「OR-5 的每一種預期狀態各至少一例」**：v1 不可能預期 `FEASIBLE`（D-50-11），涵蓋檢查只要求 `CONDITIONAL` 與 `INFEASIBLE`。若 DA 的意思是另一種「預期狀態」（例如每條規則的每個值），涵蓋檢查需要調整 | Design Authority；Reviewer |
| C-6 | **Oracle 使用 `bank.py` 的底線開頭函式**（`_rule3_table_violations`、`_dusk_violations`、`_road_events_violations`、`_hours_violations`、`_trip_type_table_violations`、`_confirmation_violations` 等）：CL-E2-6 要求「以 `bank.py` 的對應檢查核對、不另寫一套」，而這些檢查在 `bank.py` 中沒有公開名稱。`bank.py` 之後修改時須保持這些名稱 | Reviewer；之後修改 `bank.py` 的 Ticket |
| C-7 | **Issue #50 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、§6.4、第 14 節與派工所記的內文雜湊工作，沒有重算雜湊 | Orchestrator（資訊） |
| C-8 | **OF-5 的兩個細節**（D-50-3）：一個名稱對到數個同名的站時都算加油；營業時間是空清單（全天不營業）時算「有營業時間資料」而加滿。BK-5 使要加油的題目中站的營業時間不是涵蓋整個窗就是沒有資料，所以這兩點在合格的題庫上不改變結果 | Reviewer |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-3、E2-5～E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\* 與 B-E2-\* 仍 BLOCKED；AQ-E2-1～AQ-E2-3 待 acceptor | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（commit `b8fb07b`；SHA-256 是 `git show b8fb07b:<path> | sha256sum`）：
  - `experiments/e2/oracle.py`：`d29cc4c31433e1aa9efa91f3d91adceb5cdcd4af696c1dd1a47b266b4f17d9bd`。
  - `tests/test_e2_oracle.py`：`86d88e834f681d0634bca94fe56b677c4fe4c42ad7c28c990b39da6b6901be27`。
  - `tests/fixtures/e2/oracle-confirmation-v1.json`：`84e71072698574bfeebbd00ad5bac1ba50b00ffa088b9b65dc06c459925c3731`。
- 新增：本 worklog `docs/governance/records/worklog/issue-50.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `b8fb07b`：實作、測試與 fixture（受審 subject）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改 `bank.py`、它的測試與 fixture，也沒有修改其他既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`E2-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有修改 GitHub Issue #50，也沒有讀取它；沒有修改 run record。
- 沒有網路、API 或 LLM 請求；沒有任何支出；沒有建立 `SpendAuthorization` 或任何 client。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有從任何文字抽取數字（CL-E2-2）；沒有實作時間相依的 Oracle、真實行程題的事實或國道的人工核對；沒有實作指標、比率、報告、凍結腳本或 E2 凍結清單；沒有把任何檔案放進 `experiments/e2/bank/` 或 `experiments/e2/freeze/`。E2 仍是 NOT RUN，W-E2-\* 仍 BLOCKED。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：第 7 節的選擇中需要 authority 的讀法列在第 10 節（C-3、C-4 交 Design Authority）。

## 13. Correction before R1（K-1～K-3，CL-E2-9、CL-E2-10）

### 13.1 依據與範圍

- 派工：Orchestrator 的修正訊息（run record 事件 37～38；起點 HEAD `74d601a`）。契約：`docs/governance/records/decisions/decision-20261127-issue50-qda.md`（commit `20f29bd`，SHA-256 `49eba2198a569073ddc232c864535c7fcb345522dc257d53004bd7d443e7d6bf`，全文已讀）與 `derivation-spec-e2.md` 第 14 節新增的 CL-E2-9、CL-E2-10（`20f29bd` 的 SHA-256 `1617d46617b018656c741b92533b384ef10db495e1bddceb543c49a1a4e7da73`）。
- DA 的裁決沒有需要再猜的地方：C-3 → CL-E2-9（D-50-5 的 `station_hours`、`forecast` 讀法在契約內，不改；另加 `OR5-DUSK-FAIL`）；C-4 → CL-E2-10（(i) 每個鄉鎮各自一種分類；(ii) OR-4 只依方案 A，方案 B 不是時間不變時敏感度列未納入）。
- 只修改 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json` 與本 worklog；`bank.py`、它的測試與既有 fixture 沒有修改。
- 角色與 binding：同第 2 節的 agentId `a6c51bd08055195e3`（續派）。自我觀測：修正 commit 之後，該 agent 的 `.jsonl` 中 assistant 訊息的 (model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}，165 則（含 cycle 1）。沒有派工任何 subagent，沒有 escalation 或替代。

### 13.2 修正

| # | 修正（`oracle.py`） | 依據 |
| --- | --- | --- |
| K-1 | `time_invariance_violations(table, trip_type, earliest, latest, scheme="A")`：對範圍內每個路段所列的**每一個鄉鎮**各自核對，鄉鎮在 W 內（重疊的時段與沒有被涵蓋的部分）超過一種分類（`null` 算一種）就報出 `rule3_table.segments[i].towns[j] …`；同一路段的不同鄉鎮可以不同；`towns: null` 接受；部分對應失敗的路段以所列鄉鎮判定。範圍是參數：OR-4／OR-5 用方案 A（預設），K-2 用方案 B。D-50-6 改為本條 | CL-E2-10 (i)、(iii) |
| K-2 | `sensitivity`：來回題以 K-1 的規則核對方案 B 的範圍，不成立時該列 `included = False`、`not_included_reason = "scheme_b_time_variant"`（常數 `SENSITIVITY_NOT_INCLUDED`），`rule3_b`、`status_b` 是 `null`；方案 A 的值與題目在題庫中的位置不變。成立時 `included = True`、`not_included_reason = null`。`sensitivity_rows` 保留未納入的列，供 E2-5 另列題數 | CL-E2-10 (ii) |
| K-3 | 新的狀態代碼 `OR5-DUSK-FAIL`（加入 `STATE_CODES`，位於 `OR5-RULE1-REST` 之後）：凍結資料檔沒有暮光終而 Oracle 的規則 1 是 FAIL 時報出；取決於休息時照舊只報 `OR5-RULE1-REST`（規則 1 不是 FAIL）；標準答案的規則 1 另與 Oracle 不同時，`OR5-RULE1` 與它一起報出。`freeze_violations` 因此不是空的，凍結停止 | CL-E2-9 (2)、(3) |

`oracle_rules` 的 `missing_items` 判定沒有改（CL-E2-9 (1)：D-50-5 在契約內），只在說明中補上 CL-E2-9 的引用。

### 13.3 測試與確認案例（AC 表的更新）

`tests/test_e2_oracle.py`：143 個測試函式，collect 為 **252 個測試**（cycle 1 是 130／239），單獨執行 `252 passed`。fixture 增加 OC51～OC53（共 53 個案例）；OC01～OC50 與修正前的物件完全相同（以 Python 比較 `before == after[:50]` → `True`）。新案例的 `expected` 同樣是產生腳本中的手寫常值，旁註人工驗算，腳本不匯入、不執行 Oracle：

| 案例 | kind | 輸入（人工驗算） | `expected` |
| --- | --- | --- | --- |
| OC51 | `time_invariance` | 單向，範圍（最後 20%）的路段 3 有 `SYN-T1`（06:00–18:00 PoP 20，W 內只有「低」）與 `SYN-T2`（PoP 50，只有「中」）：每個鄉鎮各一種 | `{"time_invariant": true}` |
| OC52 | `time_invariance` | 路段 3 有 `SYN-T1`（只有「低」）與 `SYN-T3`（`pop: null`，只有 `null`） | `{"time_invariant": true}` |
| OC53 | `expected_status` | 沒有暮光終、期限 09:45：預設休息 08:00 + 7200 s = 10:00 > 09:45，沒有休息 08:00 + 6600 s = 09:50 > 09:45 → Oracle 的規則 1 FAIL；標準答案 FAIL／`INFEASIBLE`、`missing_items = ["dusk"]`（規則 2 50% 不用加油 PASS，規則 3 PoP 20 PASS）→ 唯一的不一致是 `OR5-DUSK-FAIL` | `{"violations": ["OR5-DUSK-FAIL"]}` |

修正後 `confirmation_violations` → `[]`、`run_confirmation` → `[]`、`confirmation_coverage_gaps` → `[]`（53 個案例）。

AC 表（第 5 節）中受影響的列，修正後如下（其他列不變，仍為 PASS）：

| AC | 內容（依 CL-E2-9、CL-E2-10） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | OR-8 的全部確認案例通過（53 個） | `test_ac1_every_confirmation_case_agrees_with_its_hand_verified_expected_value`；`test_ac1_the_cases_cover_what_or8_asks_for` | PASS |
| (1) CL-E2-10 (iii) | `time_invariance` 案例至少一例是兩個鄉鎮各自固定、預期接受 | **新** `test_ac1_the_cases_include_two_towns_each_fixed_expected_accepted`（OC51） | PASS |
| (1) CL-E2-9 (3) | `expected_status` 案例至少一例 `OR5-DUSK-FAIL` | **新** `test_ac1_the_cases_include_a_dusk_fail_case`（OC53） | PASS |
| (2) CL-E2-10 (ii) | 方案 B 的範圍不是時間不變的來回題，敏感度列未納入；方案 A 的結果與題目的接受不受影響 | **新** `test_ac2_or6_a_round_trip_whose_scheme_b_scope_is_time_variant_is_not_included`（全長 42 km、折返點在 40 km 之後，方案 B 另讀路段 3，該鄉鎮在 W 內先低後中；`expected_state_violations` 是 `[]`，列為 `included: false`）；**新** `test_ac2_or6_the_not_included_row_is_kept_for_counting`；修改 `test_or6_scheme_a_and_b_for_a_round_trip`（多 `included`、`not_included_reason` 兩鍵）、`test_or6_one_way_is_not_a_row_and_the_bank_rows_follow_the_question_order`（E2-2 bank 的五列都是 `included: true`） | PASS |
| (3) | 一個路段的**任一鄉鎮**在窗內有兩種 PoP 分類（含 `null`）時拒絕 | 修改 `test_ac3_two_pop_classes_in_the_window_are_refused`、`test_ac3_round_trip_scope_is_scheme_a`（訊息帶 `towns[j]`）；**新** `test_ac3_any_one_town_of_a_segment_with_two_classes_is_refused`（另一鄉鎮固定時，該鄉鎮兩種分類、有分類又有沒有涵蓋、`null` 與非 `null` 都拒絕） | PASS |
| (3) | 同一路段兩個鄉鎮各自固定為不同分類時接受 | **改寫** `test_ac3_two_towns_of_one_segment_with_two_classes_are_refused_literal_reading` → `test_ac3_two_towns_of_one_segment_each_fixed_at_a_different_class_are_accepted`（低＋中、低＋高） | PASS |
| (3) | 一個鄉鎮固定、另一個都缺時接受；`towns: null` 接受；部分對應失敗以所列鄉鎮判定 | **新** `test_ac3_one_town_fixed_and_another_all_null_are_accepted`（`pop: null` 與從未涵蓋 W）；`test_ac3_all_null_is_accepted`（不變）；**新** `test_ac3_a_partly_unmapped_segment_is_judged_on_its_listed_towns` | PASS |
| (3) K-1 | 範圍是參數 | **新** `test_ac3_the_scope_is_a_parameter`（方案 A 只有路段 4、方案 B 是路段 3、4；只有方案 B 報出） | PASS |
| (6) CL-E2-9 (2) | 暮光終缺漏而規則 1 FAIL 被報出；UNKNOWN 不報出；取決於休息只報 `OR5-RULE1-REST`；暮光終已知的 FAIL 不是 `OR5-DUSK-FAIL`；凍結停止 | **新** `test_ac6_a_missing_dusk_with_rule1_fail_is_reported`（含標準答案寫 UNKNOWN 時 `["OR5-RULE1", "OR5-DUSK-FAIL"]`）、`test_ac6_a_missing_dusk_with_rule1_unknown_is_not_reported`、`test_ac6_a_missing_dusk_with_a_rest_dependent_rule1_reports_the_rest_code_only`、`test_ac6_a_known_dusk_with_rule1_fail_is_not_a_dusk_fail`、`test_ac6_dusk_fail_stops_the_freeze_check` | PASS |

`test_ac3_the_frozen_e2_2_bank_is_time_invariant`、`test_ac6_the_e2_2_bank_has_consistent_expected_states` 在修正後照常通過：E2-2 bank 不受 CL-E2-9、CL-E2-10 影響（與 DA record F-10 一致）。

### 13.4 Self-verification

- **突變**（`oracle.py` 原地修改、`pytest -x tests/test_e2_oracle.py`、還原；還原後 SHA-256 `7d88dbe6…3c3a` 與修正 commit 相同）。新的 10 個全部被抓到：N01 每個鄉鎮改回整個路段合併、N02 範圍參數被忽略（一律方案 A）、N03 每個鄉鎮容許兩種分類、N04 敏感度列一律納入、N05 敏感度以方案 A 核對、N06 未納入的列仍給 `rule3_b`、N07 不報 `OR5-DUSK-FAIL`、N08 暮光終已知也報、N09 規則 1 UNKNOWN 也報、N10 `OR5-DUSK-FAIL` 不在 `STATE_CODES`。cycle 1 的 35 個突變在修正後重跑：34 個仍被抓到；M10（舊的「整個路段 `len(classes) > 1`」）因該程式已被取代而無法套用，由 N03 取代。
- **匯入閉包不變**：`oracle.py` 的匯入沒有改；AC(8)、AC(9) 的測試（`-k "ac8 or ac9"`，7 個）通過：閉包仍是 {`oracle`, `bank`}，新的 `-I` 直譯器只載入 `moto_copilot.contracts.*`，沒有 `anthropic`；只讀傳入的 10 個凍結檔，沒有寫入。
- **FM-6**（`9b292d9` 的工作目錄）：`code_fingerprint` 的 16 個檔與 `FM-20261120-01.json` 完全相同；`E1-AP-v1` 的規則 T 雜湊等於清單；`FM-20261120-01.json` 的規則 T 雜湊 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`manifest_violations` 是 `[]`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- **範圍**：`git diff --name-only 74d601a 9b292d9` 只有三個允許的檔；`git diff --quiet 74d601a 9b292d9 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md experiments/e2/bank.py tests/test_e2_bank.py pyproject.toml .gitignore DESIGN.md README.md docs CLAUDE.md AGENTS.md .claude` 加上既有的 13 個 fixture → exit 0。commit 中是 LF。
- **完整 pytest**：主 checkout、既有的 `.venv`，工作目錄與 `9b292d9` 相同；`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，2026-11-27 12:24:51 開始、12:34:55 結束：**`11563 passed in 601.81s (0:10:01)`**，pytest 的 exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11563 ＝ 11550（cycle 1）＋ 13（新增的測試；修改的測試數不變）。沒有新增 xfail／skip，其他既有測試沒有修改（E-5）
- 合成資料、沒有網路、沒有 LLM／API／GitHub、沒有讀 `data/` 或 `.env`、沒有執行 `experiments/` 的既有腳本，同第 8.7 節。E-7 用語：新增的文字沒有 P90、百分位、警特報或「已驗證」；原因代碼不宣稱與出發時間無關（CL-E2-10 (i) 的限制寫在 `time_invariance_violations` 的說明中）。

### 13.5 Concerns 的現況

| # | 現況 |
| --- | --- |
| C-1 | 未變（交 Reviewer；E2-3 以 `manifest.py` 建立 `FileRef`） |
| C-2 | 未變（EA-1 的形狀，交 DA／E2-6） |
| C-3 | **關閉**：CL-E2-9 (1) 確認 D-50-5 在契約內；另依 CL-E2-9 (2) 實作 `OR5-DUSK-FAIL`（K-3） |
| C-4 | **關閉**：CL-E2-10 (i) 每個鄉鎮各一種（K-1，D-50-6 由本條取代）；(ii) 方案 B 不是時間不變時敏感度列未納入（K-2） |
| C-5 | 未變（`FEASIBLE` 在 v1 不可能是預期狀態） |
| C-6 | 未變（使用 `bank.py` 的底線函式）；本次修正沒有新增依賴 |
| C-7 | 未變（Issue #50 沒有讀回） |
| C-8 | 未變（OF-5 的兩個細節） |
| 新 | **E2-5 的資訊**：`sensitivity` 的列多了 `included` 與 `not_included_reason` 兩個鍵；依 CL-E2-10 (ii) 與 E2-5 AC(6)，兩個數與分母只計 `included` 的列，未納入的題數與原因另列。這不是本 Ticket 的 concern，只供 E2-5 的 Executor 知悉 |

Audit：R1 尚未進行，subject 是 `9b292d9`；本節是 self-verification，不是 audit。Commit：`9b292d9`（修正：程式、測試、fixture）；本節所在的 worklog 更新是之後的 record-only commit，hash 由 return 記錄。兩次都只 stage 上列檔案，沒有 stage `docs/review/ui-delta-review-20261120.zip`。

## 14. Correction cycle 2（R1 之後；K-1、K-2，CL-E2-11、R1-50-01）

### 14.1 依據與範圍

- R1：`docs/governance/records/audit/issue-50-c1-r1.md`（agy `gemini-4-neon-medium`；Verdict PASS，0 blocking；Low **R1-50-01**；routing signal **RS-50-01**）。`9625b9d` 的 SHA-256 `191fbecd309cd97c53293219c0ab4e622c1ae8106c08b5a2ea135f6fbc0b7a2a`。
- DA：`docs/governance/records/decisions/decision-20261127-issue50-rs-qda.md`（commit `49047c3`，SHA-256 `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4`，全文已讀）與 `derivation-spec-e2.md` 第 14 節的 **CL-E2-11**（`9625b9d` 的 SHA-256 `a4273283d573036b60d50ca9cb3e88a175a67b7db7a6e2cf3b9c4a1b8d73734f`）。派工：Orchestrator 的 cycle 2 訊息（run record 事件 41～44；起點 HEAD `9625b9d`）。
- CL-E2-11 (a)（`no_answer_kind` 是兩種非計畫結果共用的子類欄位）與 (b)（`rule_results` 恆為四鍵物件，不得是 `null`）照現行實作寫定，不改；(c) 要求 `oracle.py` 拒絕不符者（K-1）；(d)（A3 不可行報告的投影）屬 E2-7，本次不做。R1-50-01 併入同一次修正（K-2）。DA 的文字沒有需要再猜的地方。
- 只修改 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`（只改 OC29 一處）與本 worklog；`bank.py`、它的測試與既有的 13 個 fixture 沒有修改。
- 角色與 binding：同第 2 節的 agentId `a6c51bd08055195e3`（續派）。自我觀測：cycle 2 的修正 commit 之後，assistant 訊息的 (model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}，198 則（含之前各段）。沒有派工任何 subagent，沒有 escalation 或替代。

### 14.2 修正

| # | 修正（`oracle.py`） | 依據 |
| --- | --- | --- |
| K-1 | `ea1_violations`：`outcome = no_answer`，或 `outcome = refusal` 而 `no_answer_kind = model_refusal` 時，呼叫新的 `_empty_answer_violations`：`EMPTY_NULL_FIELDS`（`plan_status`、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`、`civil_dusk_at`、`explanation`）任一不是 `null`、`EMPTY_LIST_FIELDS`（`refuel_checkpoint_ids`、`refuel_station_names`、`unknown_items`）任一不是空清單、`rule_results` 四個值任一不是 `null`，各報出一則「`answer.<欄位> is not empty for a no_answer or model_refusal answer (CL-E2-11 (c))`」（只寫欄位，不寫值）。`no_answer_kind = null` 的 `refusal` 不受影響。因為 `fact_violations`、`number_consistency`、`question_unknown_handling` 與 `judge` 都先經過 `ea1_violations`，這種答案一律以 `OracleInputError` 拒絕，不會被判定。(a)、(b) 的既有檢查不變 | CL-E2-11 (a)～(c)；新 AC(12) |
| K-2 | `confirmation_coverage_gaps` 另報兩種缺口：沒有任何 `expected_status` 案例的預期代碼含 `OR5-DUSK-FAIL`（CL-E2-9 (3)）；沒有任何 `time_invariance` 案例同時符合「`expected.time_invariant` 是 `true`」與「方案 A 範圍內有一個路段，它的兩個鄉鎮在窗內各自只有一種、不是 `null`、而且彼此不同的分類」（新的 `_has_two_fixed_towns`，描述案例的輸入，不是預期值） | R1-50-01；CL-E2-9 (3)、CL-E2-10 (iii) |

K-2 的「不是 `null`」：CL-E2-10 (iii) 要的是「兩個鄉鎮各自固定為不同分類」（OC51：低與中）；OC52（一個固定為低、另一個都是 `null`）在 CL-E2-10 (i) 下也是時間不變，但不算這種案例。這只決定涵蓋檢查要求哪一種案例，不改變任何判定（見 C-9）。

### 14.3 測試與 fixture（AC 表的更新）

`tests/test_e2_oracle.py`：156 個測試函式，collect 為 **310 個測試**（第 13 節是 143／252），單獨執行 `310 passed`。

fixture：只有 **OC29**（`oracle_fact`，`no_answer`）的答案的 `explanation` 由一段合成文字改為 `null`，使它符合 CL-E2-11 (c)；這是手改產生腳本中的那一行，`expected`（`{"violations": null}`：`no_answer` 不判定事實）沒有改。其他 52 個案例與修正前的物件完全相同（Python 比較，只有 OC29 不同）。修正後 53 個案例：`confirmation_violations` → `[]`、`run_confirmation` → `[]`、`confirmation_coverage_gaps` → `[]`。

既有測試的調整：測試檔的 `NO_ANSWER` 常數的 `explanation` 改為 `null`，新增 `MODEL_REFUSAL`（所有欄位都是 `null`／空）。原本把違反值放進 `no_answer` 再要求「不判定」或「`not_plan`」的兩個測試，依 CL-E2-11 (c) 改寫：這種答案現在不合格（拋出錯誤），所以違反值只放在 `no_answer_kind = null` 的 `refusal` 上，`no_answer` 與 `model_refusal` 另證明會被拒絕；`nc_judgement` 對任何非 `plan` 的 `outcome` 仍不論值都是 `not_plan`（R-NC-4-3 不變）。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| **(12)** (c) | `no_answer` 與 `model_refusal` 的每一個欄位不空時各被拒絕 | **新** `test_ac12_each_non_empty_field_is_refused[20]`（2 種答案 × `plan_status`、四個時刻、`explanation`（空字串與文字）、兩個加油清單、`unknown_items`）；**新** `test_ac12_each_rule_result_value_is_refused[24]`（2 × 四條規則 × PASS／FAIL／UNKNOWN） | PASS |
| **(12)** (c) | 全部為 `null`／空時接受；`no_answer_kind = null` 的 `refusal` 不受影響 | **新** `test_ac12_the_empty_answers_are_accepted`（含六種 `no_answer` 子類）；**新** `test_ac12_a_declared_refusal_is_not_held_to_the_empty_rule` | PASS |
| **(12)** (a)、(b) | 現行的子類與 `rule_results` 檢查 | **新** `test_ac12_the_a_b_rules_of_cl_e2_11_are_kept`（`no_answer` 缺子類、`no_answer` 用 `model_refusal`、`model_refusal` 換成 `no_answer` 的子類、`plan` 帶子類、`rule_results` 是 `null`、少一鍵、多一鍵，各被拒絕）；既有 `test_ea1_classification_of_refusal_and_no_answer`（改用 `MODEL_REFUSAL`） | PASS |
| **(12)** 補充 | 訊息不重複值；`judge` 拒絕；fixture 的答案都符合 | **新** `test_ac12_messages_carry_no_value`；**新** `test_ac12_judge_refuses_a_no_answer_with_content`；**新** `test_ac12_the_fixture_answers_follow_cl_e2_11` | PASS |
| (1) R1-50-01 | `confirmation_coverage_gaps` 涵蓋 CL-E2-4、CL-E2-9 (3)、CL-E2-10 (iii) 所要求的案例種類；缺任一種時報出 | **新** `test_ac1_coverage_gap_when_the_dusk_fail_case_is_missing`；**新** `test_ac1_coverage_gap_when_the_two_fixed_towns_case_is_missing`；**新** `test_ac1_the_two_fixed_towns_case_needs_two_non_null_different_classes_and_acceptance`（兩個鄉鎮同一分類、只有一個鄉鎮、預期為拒絕時都仍有缺口；只有 OC52 不足）；既有 `test_ac1_the_cases_cover_what_or8_asks_for`（53 個案例沒有缺口） | PASS |
| (4) | `refusal`／`no_answer` 不判定事實（不變） | 改寫 `test_ac4_refusal_and_no_answer_are_not_judged[3]`（加 `MODEL_REFUSAL`）；**新** `test_ac4_a_declared_refusal_with_violating_fields_is_not_judged`；**新** `test_ac4_a_no_answer_or_model_refusal_with_content_is_an_error_not_a_judgement[2]` | PASS |
| (10) R-NC-4-3 | `refusal`、`no_answer` 是 `not_plan` | 改寫 `test_ac10_refusal_and_no_answer_are_not_plan_whatever_the_fields[3]`（三種非計畫答案；`nc_judgement` 對兩種非計畫 `outcome` 不論值都是 `not_plan`；帶暮光終的宣告式 `refusal` 是 `not_plan`） | PASS |

其他 AC 的列不變，仍為 PASS。

### 14.4 Self-verification

- **突變**（`oracle.py` 原地修改、`pytest -x tests/test_e2_oracle.py`、還原；還原後 SHA-256 `610b08a8…9fb8` 與 `edfbffa` 相同）。新的 12 個全部被抓到：P01 不呼叫 (c) 的檢查、P02 `model_refusal` 不受 (c) 約束、P03 `no_answer` 不受 (c) 約束、P04 `explanation` 可以有值、P05 `plan_status` 可以有值、P06 `unknown_items` 可以不空、P07 不檢查 `rule_results` 的值、P08 沒有 `OR5-DUSK-FAIL` 的缺口、P09 沒有兩鄉鎮的缺口、P10 兩鄉鎮的缺口把 `null` 算成一種分類、P11 兩鄉鎮的缺口不看預期值、P12 兩鄉鎮的缺口只要一個鄉鎮。之前的突變在 cycle 2 的程式上重跑：cycle 1 的 35 個中 34 個仍被抓到（M10 已無法套用，同第 13.4 節），第 13 節的 10 個全部仍被抓到。
- **匯入閉包不變**：`git diff 9625b9d edfbffa -- experiments/e2/oracle.py` 沒有任何 `import` 行的變更；AC(8)、AC(9) 的測試（7 個）通過。
- **FM-6**（`edfbffa` 的工作目錄）：`code_fingerprint` 的 16 個檔與 `FM-20261120-01.json` 完全相同；`E1-AP-v1` 的規則 T 雜湊等於清單；`FM-20261120-01.json` 的規則 T 雜湊 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`manifest_violations` 是 `[]`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- **範圍**：`git diff --name-only 9625b9d edfbffa` 只有三個允許的檔；`git diff --quiet` 對 `src`、`app`、`experiments/e1_lite`、`experiments/freeze`、`experiments/e2/ANALYSIS_PLAN.md`、`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs`、`CLAUDE.md`、`AGENTS.md`、`.claude` 與既有的 13 個 fixture → exit 0。commit 中是 LF。
- **完整 pytest**：主 checkout、既有的 `.venv`，工作目錄與 `edfbffa` 相同；`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，2026-11-27 14:14:26 開始、14:24:20 結束：**`11621 passed in 592.81s (0:09:52)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11621 ＝ 11563（第 13 節）＋ 58（cycle 2 新增的測試）。沒有新增 xfail／skip，其他既有測試沒有修改（E-5）
- 合成資料、沒有網路、沒有 LLM／API／GitHub、沒有讀 `data/` 或 `.env`、沒有執行 `experiments/` 的既有腳本，同第 8.7 節。E-7 用語：新增的文字沒有 P90、百分位、警特報或「已驗證」。

### 14.5 Findings、routing signals 與 concerns 的現況

| # | 現況 |
| --- | --- |
| R1-50-01 | **已修正**（K-2）；closure 由 R2 判定 |
| RS-50-01 | DA 已裁決為 CL-E2-11；(c) 已實作（K-1）；(d) 屬 E2-7（E2-7 新 AC(12)），E2-6 另有新 AC(10) |
| C-1 | 未變；R1 判為在契約內 |
| C-2 | **關閉**：CL-E2-11 寫定 EA-1 的形狀，(a)、(b) 與現行實作相同，(c) 已實作 |
| C-3、C-4 | 已在第 13 節關閉 |
| C-5、C-6、C-7、C-8 | 未變；R1 判為在契約內（C-7 的 Issue 內文雜湊已由 Reviewer 離線核對） |
| C-9（新，資訊） | K-2 的兩鄉鎮涵蓋要求兩個**非 `null`** 的不同分類（第 14.2 節）。若 DA 認為一個固定分類加一個都是 `null` 也算，只需放寬 `_has_two_fixed_towns`；現有 fixture 在兩種讀法下都沒有缺口 |

Audit：R2 尚未進行，subject 是 `edfbffa`；本節是 self-verification，不是 audit。Commit：`edfbffa`（cycle 2 的修正：程式、測試、fixture）；本節所在的 worklog 更新是之後的 record-only commit，hash 由 return 記錄。兩次都只 stage 上列檔案，沒有 stage `docs/review/ui-delta-review-20261120.zip`。

## 15. 結案（P8）

本節是 record-only 的追加（Orchestrator 的 P8 派工，run record 事件 47～48，HEAD `4bfb201`）。程式、測試與 fixture 自 `edfbffa` 起沒有變更（`git diff --quiet 1088a03 4bfb201 -- experiments tests src docs/governance/records/worklog` → exit 0）；本節沒有修改 run record、audit record 或 decision record。Ticket 的 completion 與 Issue 的關閉由 Orchestrator 判定（治理 §3.8），本 worklog 不代為宣告。

### 15.1 Audit 的結果

| Audit | Record（SHA-256 是 `git show 4bfb201:<path> \| sha256sum`） | 受審 subject | 結果 |
| --- | --- | --- | --- |
| R1（cycle 1；agy `gemini-4-neon-medium`） | `docs/governance/records/audit/issue-50-c1-r1.md`（`191fbecd309cd97c53293219c0ab4e622c1ae8106c08b5a2ea135f6fbc0b7a2a`） | `b8fb07b`＋R1 之前的修正 `9b292d9` | **PASS**；0 blocking；non-blocking **R1-50-01**（Low：`confirmation_coverage_gaps` 沒有要求 CL-E2-9 (3) 與 CL-E2-10 (iii) 的案例）；routing signal **RS-50-01**（EA-1 的正式形狀，C-2）；C-1、C-5～C-8 判為在契約內 |
| R2（cycle 2 的 closure review；agy `gemini-4-neon-medium`） | `docs/governance/records/audit/issue-50-c2-r2.md`（`e1b49d271f0777cb9106a40d93fd25890552fe7a460218af8ac88cbc278a2dd4`） | `edfbffa`（BASE `9625b9d`） | **PASS**；0 blocking、0 non-blocking。K-1（AC(12)）符合 CL-E2-11 (c)，(a)、(b) 維持；K-2 關閉 R1-50-01；C-9 判為在契約內 |

R1、R2 的 binding 核對屬派工者（run record），本 worklog 不自述。第 8、13.4、14.4 節是 Executor 的 self-verification，不是 audit。

### 15.2 Design Authority 的紀錄

| Record | 內容 | 對本 Ticket 的效果 |
| --- | --- | --- |
| `docs/governance/records/decisions/decision-20261127-issue50-qda.md`（`49eba2198a569073ddc232c864535c7fcb345522dc257d53004bd7d443e7d6bf`） | C-3 → **CL-E2-9**；C-4 → **CL-E2-10**（R1 之前） | R1 之前的 targeted correction K-1～K-3（第 13 節） |
| `docs/governance/records/decisions/decision-20261127-issue50-rs-qda.md`（`1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4`） | RS-50-01 → **CL-E2-11**；R1-50-01 併入修正；E2-6 新 AC(10)、E2-7 新 AC(12) | correction cycle 2 的 K-1、K-2（第 14 節）與新 AC(12) |

### 15.3 實作的歷程

| 階段 | Commit | 內容 | 驗證（主 checkout 的完整 pytest） |
| --- | --- | --- | --- |
| cycle 1 | `b8fb07b`（worklog `92f6fb4`） | Oracle、239 個測試、50 個確認案例 | `11550 passed`；35 個突變全被抓到 |
| R1 之前的修正 | `9b292d9`（worklog `11c57bd`） | K-1 每個鄉鎮各自的時間不變、範圍為參數；K-2 方案 B 不是時間不變時敏感度列未納入；K-3 `OR5-DUSK-FAIL`；OC51～OC53；252 個測試 | `11563 passed`；10 個新突變全被抓到 |
| cycle 2 | `edfbffa`（worklog `1088a03`） | K-1 CL-E2-11 (c) 的拒絕（AC(12)）；K-2 涵蓋檢查（R1-50-01）；OC29 的 `explanation` 改為 `null`；310 個測試 | `11621 passed`；12 個新突變全被抓到 |

最終 subject `edfbffa` 的檔案 SHA-256：`experiments/e2/oracle.py` `610b08a8534886a3f5446ee595ae6a7446f445adcb3d798e51bb39bec8b09fb8`；`tests/test_e2_oracle.py` `139639f65487edb58e8b760caf5eac5081039a75418e042b7f6def6c02fe6add`；`tests/fixtures/e2/oracle-confirmation-v1.json` `3c09d96306d7195736bee2cd7570496e1a909a9118724d7433fa96123ab48c4c`。三個階段都沒有觸及 FM-6、`bank.py` 與其測試、既有的 13 個 fixture；私有資料閘門都是 0。

### 15.4 Findings、routing signals 與 concerns 的結果

| # | 結果 | 剩下的事與 owner |
| --- | --- | --- |
| R1-50-01 | **關閉**：cycle 2 的 K-2 修正，R2 確認 closure | 無 |
| RS-50-01 | **關閉**：DA 裁決為 CL-E2-11；(a)、(b) 與實作相同，(c) 以 cycle 2 的 K-1 實作（AC(12)），R2 確認 | **CL-E2-11 (d)**（A3 不可行報告的 EA-1 投影）→ **E2-7**；CL-E2-11 新增的 **E2-6 AC(10)**（A1、A2 產生的每一個 EA-1 通過 `oracle.ea1_violations`）→ **E2-6**；**E2-7 AC(12)**（A3 與 Runner 留存的每一個答案通過 `oracle.ea1_violations`）→ **E2-7** |
| C-1 | **在契約內**（R1）：Oracle 以呼叫者傳入的 `FileRef(path, sha256)` 核對雜湊 | **E2-3**：凍結腳本與 Runner 以 `manifest.py` 讀出的 E2 凍結清單建立 `FileRef` |
| C-2 | **關閉**：CL-E2-11 寫定 EA-1 的形狀 | 同 RS-50-01（E2-6、E2-7） |
| C-3 | **關閉**：CL-E2-9 (1) 確認讀法；(2) 的 `OR5-DUSK-FAIL` 已實作 | 無 |
| C-4 | **關閉**：CL-E2-10 (i)、(ii) 已實作 | **E2-5**（資訊）：AP2-6 的兩個數與分母只計 `included` 的敏感度列，未納入的題數與原因另列（CL-E2-10 (ii)、E2-5 AC(6)） |
| C-5 | **在契約內**（R1）：v1 不可能預期 `FEASIBLE` | 無 |
| C-6 | **在契約內**（R1）：Oracle 使用 `bank.py` 的底線開頭名稱 | **之後修改 `bank.py` 的 Ticket**：這些名稱與簽名必須保持穩定，或同步修改 `oracle.py` |
| C-7 | **在契約內**（R1）：Issue #50 的內文雜湊由 Reviewer 離線核對相符；線上狀態 NOT VERIFIED | 無 |
| C-8 | **在契約內**（R1）：OF-5 的兩個細節在合格題庫上不改變結果 | 無 |
| C-9 | **在契約內**（R2）：兩鄉鎮的涵蓋要求兩個非 `null` 的不同分類 | 無 |

### 15.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

E2 的正式執行與 Pilot 是 NOT RUN；題庫內容與真實凍結（W-E2-\*、B-E2-\*）仍 BLOCKED；AQ-E2-1～AQ-E2-3 待 acceptor。本 Ticket 以合成資料得到的任何數字都不是 E2 的結果。之後的 Ticket：E2-3、E2-5～E2-7，以及 SPEC-E2 的 SIA 與 phase acceptance（Orchestrator）。Push、PR、合併屬 acceptor（RB-1）。

本節的 commit 只 stage 本 worklog；hash 由 return 記錄。
