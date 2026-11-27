# Worklog — Issue #51（E2-5）：指標與報告（`experiments/e2/metrics.py`、`experiments/e2/report.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-5（GitHub Issue #51），SPEC-E2 v1 的第五張 Ticket（建議順序的第五張），cycle 1；結案見第 14 節 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 60 是本次派工；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（結果與狀態的陳述、合成輸出的標示、用語，判定 3.3 第 2～4 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；沒有 BLOCKED 的部分；concerns 交 Reviewer 或之後的 Ticket）。派工者在實作中通知 CL-E2-15 改變 AC(9)，RT-D1 已加入（第 13 節）。R1（`audit/issue-51-c1-r1.md`）PASS，0 blocking、0 routing signal、1 Low（R1-51-01）。**本 worklog 已結案（第 14 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `9d34dce`（BASE）。`git status --short`：只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commits `d658e22`（第 11 節）＋ `d017b0a`（CL-E2-15 的 RT-D1，第 13 節）；**R1 的 subject 是 `d017b0a`**。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #51。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 9d34dce:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `14f592c`，含第 14 節 CL-E2-1～CL-E2-14） | `d6a4ca3fe0f0fabf300c9223ed4d974406fcdf7983a964d48bfebf5f07723822` |
| Clarification（CL-E2-2） | `decision-20261127-e2-number-consistency-qda.md`（E2-5 AC(8) 改為 R-NC-5-1～8；NC-D1～NC-D6） | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| Clarification（CL-E2-3～CL-E2-5） | `decision-20261127-e2-obs-nc-qda.md`（AC(9) 增加 D-A3-1、VP-D1） | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| Clarification（CL-E2-6～CL-E2-8） | `decision-20261127-issue48-qda.md`（E2-5：沒有影響） | `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852` |
| Clarification（CL-E2-9、CL-E2-10） | `decision-20261127-issue50-qda.md`（CL-E2-10 (ii)：AP2-6 只計納入的列，未納入的另列） | `49eba2198a569073ddc232c864535c7fcb345522dc257d53004bd7d443e7d6bf` |
| Clarification（CL-E2-11） | `decision-20261127-issue50-rs-qda.md`（EA-1 的正式形狀；`no_answer`／`model_refusal` 的欄位） | `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4` |
| Clarification（CL-E2-12～CL-E2-14） | `decision-20261127-issue49-qda.md`（新 AC(11)：Pilot；AC(6) 擴充：以 `oracle.sensitivity_rows` 重算，與凍結時印出的計數相同） | `f839ce4c1e94d3d8c0e7d190e8631502a97dba819a0f69eeefc60c813307b572` |
| 分析計畫 | `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`，E2-1） | `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a` |
| Clarification（CL-E2-15，實作中由派工者通知） | `decision-20261127-e2-aq-answers-qda.md`（commit `5e0a1fb`；E2-5 AC(9) 增加 RT-D1）；`derivation-spec-e2.md` 在 `5e0a1fb` 的 SHA-256 `04d265875c9b6bfe9951cc188432918bf0b50ccc1a06c677cb6969ceac3d5f33` | `aa5bd9fb76dcedd507feca0c8aab6b3b23451aca44fe2962f011185a1fd01a91` |
| Ticket | GitHub Issue #51：SPEC-E2 §6.0＋§6.5＋引用行 | Body UTF-8 SHA-256 `5179fbf2ce92407951072ded0871748dc8a4700c94709744f4340c5cb895b59e`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-6），以 SPEC-E2 §6.0、§6.5 與第 14 節的原文工作 |

適用於 E2-5 的契約內容：§5 的 AP2-1～AP2-10、EA-1～EA-3、OF-1～OF-7（OR-2）、OR-6、OR-9、DD-E2-1～DD-E2-5；§6.0 的禁令、不得修改與 E-1～E-8；§6.5 的範圍、AC(1)～(10)、排除與 H-3；第 14 節：**CL-E2-2**（數字一致率只對照 `civil_dusk_at`；AC(8) 改為 R-NC-5-1～8；NC-D1～NC-D6）、**CL-E2-3**（A3 的數字一致率一律不適用，D-A3-1）、**CL-E2-5**（VP-D1）、**CL-E2-10 (ii)**（敏感度只計 `included` 的列，未納入的題數與原因另列）、**CL-E2-11**（`no_answer`、`refusal` 的形狀）、**CL-E2-12**（新 AC(11)：Pilot 的輸出標「PILOT — not an E2 result」，不產生 H2）、**CL-E2-14**（AC(6) 擴充）。

**E2-AP-v1 與 SPEC-E2 的比對**：逐項比對 AP2-1～AP2-10、NC-1～NC-7、VP-D1、D-A3-1 與 SPEC-E2 第 5.6、14 節，沒有找到衝突（計畫的轉寫依 CL-E2-2～CL-E2-5 已經改寫）。實作依計畫的文字。

**派工的追加限制**：只新增或修改 `experiments/e2/metrics.py`、`experiments/e2/report.py`（DD-E2-4 分配給 E2-5 的兩個檔）、新的 `tests/test_e2_*.py`、新的合成 fixture 與本 worklog；`metrics.py` 是純函式，不匯入產品模組（DD-E2-5 沒有明文允許），匯入閉包以測試證明；報告只寫到呼叫者給的路徑、只寫一次，測試只寫 `tmp_path`；不寫進 `experiments/e2/freeze/` 或 repo 內任何結果目錄；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a7107a704e2ba9099`（`agent-a7107a704e2ba9099.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在 worklog 撰寫時的觀測是 {(`claude-opus-5-5`, `high`): 210 則}（worklog commit 之前），只有一個元素。正式核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。中斷：沒有。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-5 的檔與 §6.0 允許的位置）：

- `experiments/e2/metrics.py`（401 行）：AP2-1～AP2-8 的指標、三張表、執行的計數、敏感度分析與 H2 的判讀（純函式）。
- `experiments/e2/report.py`（`d658e22` 383 行；`d017b0a` 389 行）：公開結果表的文件（JSON 與 Markdown）、AP2-9 的說明與揭露、寫入一次。
- `tests/test_e2_metrics.py`（61 個測試函式，collect 為 **87 個測試**）。
- `tests/test_e2_report.py`（`d017b0a`：37 個測試函式，collect 為 **53 個測試**；`d658e22` 時 35 個、50 個）。

**沒有新增 fixture 檔**：題庫、標準答案、Profile、凍結資料檔與路線目錄是 E2-2 的 `tests/fixtures/e2/`（唯讀）；三組的答案、合成的凍結清單與變更過的凍結集合都在測試檔中以常值或在記憶體中產生；寫出的報告只在 `tmp_path`。

**沒有修改**：`experiments/e2/bank.py`、`oracle.py`、`manifest.py`、`freeze_e2.py`、`ANALYSIS_PLAN.md` 與它們的測試、fixture；`src/`（含 FM-6 的 16 個檔）；`app/`；`experiments/e1_lite/`、`experiments/freeze/`；其他既有測試；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。沒有建立 `experiments/e2/freeze/`。

**排除（§6.5）**：Oracle 的判定（E2-4；本 Ticket 只呼叫 `oracle.judge`、`oracle.sensitivity_rows`）；執行（E2-7）；`DESIGN.md` §11（W-DOC-FINAL）。也沒有做：任何文字的數字抽取（CL-E2-2：不做）、抵達終點時間誤差的計算（AP2-5：不適用）。

## 4. Work performed

1. 讀 Bindings 第 2.5、2.6、3.4～3.6、7 節；Implementation Profile §3～§5、§9；治理 §3.5、§3.7、§3.8；`.claude/agents/gov-executor.md`（派工內容）；SPEC-E2 v1 全文（第 1～14 節）；六份 decision records（第 1 節）；`E2-AP-v1` 全文；`DESIGN.md` §6.3；`decision-20261117-high-risk-categories.md` 第 3.3、5 節；`issue-49.md` 的格式；`oracle.py` 的公開函式（`load_frozen`、`load_frozen_pilot`、`ea1_violations`、`fact_violations`、`judge`、`sensitivity`、`sensitivity_rows`、`unknown_handling`、`number_consistency`）、`manifest.py` 的 `manifest_violations`、`counts_of`、`freeze_e2.py` 的 `sensitivity_counts` 與印出；E2-2 fixture 的內容（以 `.venv` 的 Python 經 `oracle.load_frozen` 讀出，合成資料）。
2. 實作 `metrics.py`、`report.py`（第 6 節）。
3. 撰寫兩個測試檔；三組的答案與每一個期望的計數都是手算的常值（第 8.1 節）。
4. Self-verification：38 項突變、匯入閉包、FM-6、私有資料的計數、主 checkout 的完整 pytest（第 8 節）。
5. 本機 commit（第 11 節）。

## 5. AC 表（E-2）

AC 依第 14 節改寫後的版本。所有測試都在主 checkout 以 `.venv` 執行並通過（第 8 節）。`m:` 是 `tests/test_e2_metrics.py`，`r:` 是 `tests/test_e2_report.py`。

| AC | 內容 | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | 每一個指標在一組手算的合成案例上相等（含 Valid Plan Yield 的拆分、違規率分母為 0 時是不適用而不是 0%） | m:`test_ac1_the_hand_worked_facts_are_the_oracles_facts`、`test_ac1_every_metric_equals_the_hand_worked_count`（3 張表 × 3 組，9 個參數）、`test_ac1_the_table_sizes_are_the_hand_worked_ones`、`test_ac1_valid_plan_yield_is_split_by_the_plans_status`、`test_ac1_violation_rate_without_any_plan_is_not_applicable_not_zero`、`test_ac1_a_zero_denominator_is_not_applicable_for_every_ratio`、`test_ac1_rates_are_compared_as_exact_fractions`、`test_ac1_arrival_end_error_is_not_applicable`、`test_ac1_status_distribution_adds_up_to_n`；r:`test_the_main_table_cells_are_the_hand_worked_counts`、`test_a_metric_without_plans_shows_not_applicable_not_zero_percent`、`test_no_metric_cell_is_a_percentage` | PASS |
| (2) | 主要結果表只含 `weather_origin = real` 的題目，N、N_F、N_I 與每個分母重新計數；模擬預報題與全部題目各成一表 | m:`test_ac2_the_main_table_holds_only_real_forecast_questions`、`test_ac2_simulated_and_all_are_tables_of_their_own`、`test_ac2_every_denominator_is_counted_again_per_table`；r:`test_ac9_the_simulated_table_is_labelled_simulated_weather_scenario` | PASS |
| (3) | `no_answer` 不進任何分子，照常進 N、N_F、N_I；狀態分布另列 `no_answer` 與子類 | m:`test_ac3_no_answer_is_in_no_numerator_but_in_n_nf_ni`、`test_ac3_each_no_answer_kind_has_its_own_count`、`test_ac3_a_no_answer_never_counts_as_correct_unknown_handling`、`test_ac1_status_distribution_adds_up_to_n` | PASS |
| (4) | 分母 4 時標「證據有限」，5 時不標 | m:`test_ac4_a_denominator_of_4_is_evidence_limited_and_5_is_not`、`test_ac4_in_a_table_a_denominator_of_4_is_flagged_and_5_is_not`（同一張表中 N_F 4 標、N 5 不標）、`test_ac8_r_nc_5_3_four_is_evidence_limited_five_is_not` | PASS |
| (5) | H2：A3 的 Valid Plan Yield 等於 A2 時是「不支持」；兩個條件都嚴格成立時是「支持」；任一 H2 指標證據有限或不適用時是「證據有限，不下結論」；Over-refusal Rate 沒有判定欄 | m:`test_ac5_the_hand_worked_set_supports_h2`、`test_ac5_equal_valid_plan_yield_does_not_support`、`test_ac5_equal_violation_rate_does_not_support`、`test_ac5_both_strict_conditions_support`、`test_ac5_exact_fractions_decide_close_values`、`test_ac5_any_evidence_limited_h2_value_gives_no_conclusion`（6 個位置）、`test_ac5_a_not_applicable_violation_rate_gives_no_conclusion`、`test_ac5_over_refusal_has_no_judgement`、`test_ac5_h2_reads_only_the_main_table`；r:`test_the_h2_section_is_under_the_main_table_only`、`test_over_refusal_is_listed_with_no_judgement` | PASS |
| (6) | 敏感度分析的兩個數與分母、兩列、揭露文字；（CL-E2-10 (ii)）兩個數與分母只計納入的列，未納入的題數與原因另列；（CL-E2-14）以 `oracle.sensitivity_rows` 重算，不另寫一套，與凍結時印出的計數相同 | m:`test_ac6_the_fixture_sensitivity_by_hand`、`test_ac6_two_numbers_denominators_and_the_rows_not_included`、`test_ac6_the_counts_equal_the_freeze_time_counts`（fixture、變更過的集合、Pilot）、`test_ac6_the_rows_are_the_oracles_not_recomputed`、`test_ac6_the_metrics_source_does_not_reimplement_the_oracle`、`test_ac6_a_failing_sensitivity_stops_the_metrics`、`test_ac6_sensitivity_does_not_depend_on_the_completed_questions`；r:`test_ac9_the_sensitivity_disclosures_are_written`、`test_the_sensitivity_section_lists_the_rows_not_included` | PASS |
| (7) | 預算停止時，只有三組都跑完的題目計入，表中寫原訂與實際題數；少於 12 題時驗收標準 2 記為未達成 | m:`test_ac7_only_questions_all_three_groups_completed_are_counted`、`test_ac7_fewer_than_12_completed_is_criterion_2_not_met`、`test_ac7_stopping_at_question_k_counts_the_first_k_minus_1`、`test_ac7_answers_that_do_not_follow_the_run_order_are_refused`（5 種）；r:`test_the_run_section_writes_planned_and_completed_counts` | PASS |
| (8) R-NC-5-1 | 每一組、每一張表的 `nc_num`、`nc_den`、`nc_no_oracle_value`、`nc_no_answer_value` 等於手算值；以分數呈現 | m:`test_ac8_r_nc_5_1_the_four_counts_are_the_hand_worked_ones`；r:`test_ac8_r_nc_5_7_the_cells_show_counts_and_the_two_extra_counts` | PASS |
| (8) R-NC-5-2 | `nc_den = 0` 時寫「不適用」 | m:`test_ac8_r_nc_5_2_a_zero_denominator_is_not_applicable`；r:`test_ac8_r_nc_5_7_the_cells_show_counts_and_the_two_extra_counts`（A3 `0/0（不適用）`） | PASS |
| (8) R-NC-5-3 | `nc_den` 4 時標證據有限，5 時不標 | m:`test_ac8_r_nc_5_3_four_is_evidence_limited_five_is_not` | PASS |
| (8) R-NC-5-4 | 主要結果表只計 `real`，三張表各自計數；停止時只計三組都跑完的題目 | m:`test_ac8_r_nc_5_4_counted_per_table_and_only_completed_questions`、`test_ac8_r_nc_5_1_the_four_counts_are_the_hand_worked_ones` | PASS |
| (8) R-NC-5-5 | `refusal` 與 `no_answer` 不進分子、分母與兩個另列的計數 | m:`test_ac8_r_nc_5_5_refusals_and_no_answers_are_in_none_of_the_four_counts` | PASS |
| (8) R-NC-5-6 | 只改變數字一致率的輸入時，H2 的結論與「證據有限」判定不變 | m:`test_ac8_r_nc_5_6_h2_does_not_read_the_number_consistency_rate` | PASS |
| (8) R-NC-5-7 | 欄名「數字一致率（v1：民用暮光終）」；NC-D1～NC-D6 在 Markdown 與 JSON；沒有句子把它寫成涵蓋說明文字、出發或抵達時間，也不稱為抵達時間的準確度 | r:`test_ac8_r_nc_5_7_the_metric_has_one_name`、`test_ac8_r_nc_5_7_no_sentence_says_it_covers_text_departure_or_arrival`、`test_ac9_nc_d1_to_nc_d6_and_d_a3_1_are_beside_the_number_consistency_rate_in_every_table`、`test_ac9_the_ruled_texts_are_the_analysis_plans_words` | PASS |
| (8) R-NC-5-8 | 抵達終點時間誤差寫不適用 | m:`test_ac8_r_nc_5_8_arrival_end_error_stays_not_applicable`、`test_ac1_arrival_end_error_is_not_applicable`；r:`test_the_main_table_cells_are_the_hand_worked_counts` | PASS |
| (9) | AP2-9 的每一項說明文字與「SYNTHETIC — not an E2 result」（`synthetic` 時）；（CL-E2-3）D-A3-1 在數字一致率旁；（CL-E2-5）VP-D1 在三張表的兩個指標旁（Markdown 與 JSON 的說明欄位） | r:`test_ac9_a_synthetic_output_has_the_label_in_both_titles`、`test_ac9_the_label_follows_data_origin_and_purpose`、`test_ac9_the_manifest_ids_and_sha256_are_in_every_output`、`test_ac9_vp_d1_is_beside_valid_plan_yield_and_the_violation_rate_in_every_table`、`test_ac9_nc_d1_to_nc_d6_and_d_a3_1_are_beside_the_number_consistency_rate_in_every_table`、`test_ac9_the_ruled_texts_are_the_analysis_plans_words`、`test_ac9_every_ap2_9_statement_is_in_both_outputs`（13 項）、`test_ac9_the_ap2_9_items_are_all_covered`、`test_ac9_the_simulated_table_is_labelled_simulated_weather_scenario`、`test_ac9_the_sensitivity_disclosures_are_written`、`test_ac9_the_h2_reading_of_synthetic_data_is_marked`；（CL-E2-15）r:`test_ac9_rt_d1_is_the_words_of_cl_e2_15`、`test_ac9_rt_d1_is_in_every_table_and_in_the_statements_of_both_outputs`；m:`test_the_header_carries_ap2_9s_identification` | PASS |
| (10) | 同一組輸入執行兩次，輸出的位元組相同 | r:`test_ac10_the_same_inputs_give_the_same_bytes`、`test_ac10_the_outputs_are_lf_utf8_and_the_json_round_trips`；m:`test_ac10_the_result_is_independent_of_the_answers_order`、`test_ac10_the_same_inputs_give_the_same_result` | PASS |
| (11) | （CL-E2-12）`purpose = pilot` 時每一份輸出的標題都標明「PILOT — not an E2 result」（`synthetic` 時另加 SYNTHETIC），不產生 H2 的結論，也不產生主要結果表的 H2 判讀欄 | r:`test_ac11_every_pilot_title_says_pilot_and_synthetic`、`test_ac11_a_pilot_has_no_h2_conclusion_and_no_h2_judgement_column`、`test_ac11_a_formal_output_does_not_carry_the_pilot_label`；m:`test_ac11_a_pilot_has_no_h2_and_criterion_2_does_not_apply`、`test_ac11_a_formal_manifest_does_not_bind_the_pilot_file` | PASS |

AC 之外的測試（失敗面與 H-3）：輸入不相符時 fail closed（m:`test_a_manifest_that_does_not_name_the_frozen_set_is_refused`（7 種）、`test_a_manifest_that_does_not_conform_is_refused`、`test_bad_answers_are_refused_without_their_values`、`test_the_inputs_are_not_changed`）；匯入閉包與副作用（m:`test_the_static_import_closure_is_stdlib_contracts_and_the_e2_modules`、`test_a_fresh_isolated_import_loads_no_product_module_or_anthropic`、`test_report_refuses_a_foreign_module_named_metrics`、`test_loading_these_modules_leaves_no_e2_module_named_metrics_or_report`、`test_metrics_has_no_file_network_or_dynamic_import_of_its_own`、`test_report_writes_only_through_write_text_once`）；用語（r:`test_wording_*` 三個、`test_no_answer_text_question_text_or_coordinate_is_in_the_outputs`；m:`test_the_module_texts_mark_synthetic_and_pilot_outputs_as_not_e2_results`、`test_the_heuristic_settings_are_not_called_validated_in_the_sources`）；寫入一次（r:`test_write_report_writes_both_files_once`、`test_an_existing_target_is_an_error_and_nothing_is_written`、`test_the_same_path_twice_is_refused`、`test_a_path_inside_the_e2_freeze_directory_is_refused_before_writing`、`test_the_freeze_directory_is_experiments_e2_freeze`）。

## 6. 介面

### 6.1 `metrics.py`

- `compute(frozen, answers, manifest, manifest_sha256, *, stop_reason=None) -> dict`：`frozen` 是 `oracle.load_frozen`／`load_frozen_pilot` 的結果；`answers` 是三組的 EA-1 答案清單（Runner 加上 `group`、`status_origin` 之後）；`manifest` 是 E2 凍結清單的內容、`manifest_sha256` 是它的規則 T 雜湊（`manifest.read_manifest`／`verify_manifest` 的結果）；`stop_reason` 是 `None` 或 `STOP_REASONS` 之一。回傳 `header`、`run`、`tables`（`main`、`all`、`simulated`）、`sensitivity`、`h2`（Pilot 為 `None`）。輸入不相符時拋出 `MetricsInputError`（訊息不重複值）。
- 每個答案以 `oracle.judge` 判定（facts、UNKNOWN 處理、NC-3）；敏感度以 `oracle.sensitivity_rows`；本模組沒有任何 Oracle 事實的實作（AST 測試）。
- 指標都是 `{numerator, denominator, applicable, evidence_limited}`；Valid Plan Yield 另有 `by_plan_status`；數字一致率另有 `no_oracle_value`、`no_answer_value`；狀態分布有 FEASIBLE、CONDITIONAL、refusal、`refusal_model_refusal`、no_answer 與六個子類的計數；抵達終點時間誤差是 `{applicable: false}`。
- 公開的小函式：`ratio`、`fraction`、`header`、`binding_violations`、`judgements`、`completed_questions`、`run_counts`、`group_metrics`、`table_metrics`、`sensitivity`、`h2`。

### 6.2 `report.py`

- `document(result) -> dict`：公開的結果文件（`format = moto-e2-report/1`、`title`、`labels`、`notes`、`source`、`run`、`metric_names`、`tables`（每張表加 `title`、`notes`）、`sensitivity`（加 `notes`）、`h2`（加 `notes`；Pilot 為 `None`）、`statements`）。
- `json_text(doc)`、`markdown(doc)`：兩種呈現，確定性（排序的鍵、固定的順序、沒有時鐘）。
- `write_report(doc, json_path, markdown_path) -> dict`：兩個檔各寫一次（`contracts.freeze_manifest.write_text_once`）；同一路徑兩次、`experiments/e2/freeze/` 之內、目標已存在都在寫出任何檔之前拒絕。
- 揭露的文字：`VP_D1`、`NC_DISCLOSURES`（NC-D1～NC-D6）、`D_A3_1` 自 decision records 逐字轉寫（與 `E2-AP-v1` 的文字逐字比對的測試）；`STATEMENTS` 是 AP2-9 其他各項與 AP2-8；`SENSITIVITY_NOTES` 是 AP2-6 的揭露。

## 7. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-51-1 | **匯入邊界**：`metrics.py` 只匯入標準函式庫與 `oracle`、`bank`、`manifest`（它們的閉包是標準函式庫與 `moto_copilot.contracts`）；`report.py` 另加 `metrics` 與 `contracts.freeze_manifest.write_text_once`。不匯入 `freeze_e2.py`（它匯入產品模組） | DD-E2-5 只對凍結腳本、Runner、A3 允許產品模組；派工「metrics 不匯入產品模組」 |
| D-51-2 | **Valid Plan Yield 的拆分依計畫自己的狀態**（答案的 `plan_status`），不依標準答案的預期狀態 | §6.3「提出計畫（輸出狀態為 FEASIBLE 或 CONDITIONAL）」；分子是「提出計畫且不違反」的題數，拆分的是提出的計畫。見 C-1 |
| D-51-3 | **分母為 0 的每個比率都記「不適用」**（不只違規率與數字一致率）；所有比率都以「k/n」呈現，沒有百分比；「證據有限」套用在每個有分母的指標（含狀態分布的 N） | AP2-2、AP2-7「任何指標的分母少於 5 題」；0/0 沒有值。見 C-7 |
| D-51-4 | **完成的題目**：三組都有答案的題目；必須是 `run_order` 的前綴，之後最多一題有部分答案（停止的那一題），它的答案不計入；有 `stop_reason` ⇔ 沒有完成全部題目；不符時 fail closed | AP2-8、RN-6、E2-7 AC(6)「在第 k 題停止時只含前 k−1 題」 |
| D-51-5 | **`STOP_REASONS`** ＝ `budget`、`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`、`frozen_defect`（RN-6 列的停止原因；RN-5、EA-3 的凍結缺陷合為 `frozen_defect`） | RN-6；E2-7 呼叫時對應。見 C-3 |
| D-51-6 | **驗收標準 2**：完成少於 12 題 → `not_met`；12 題以上 → `not_judged_here`（本報告不判定其他條件：跑完全部題目、留存每次執行）；Pilot → `not_applicable_pilot` | AP2-8、§6.3 驗收標準 2；不宣稱沒有證據的 PASS（H-3）。見 C-2 |
| D-51-7 | **敏感度分析以整個凍結的題庫計算**，不只三組都跑完的題目 | CL-E2-14 (3)「與任何一組的執行結果無關」；AP2-8 的「三個 N」指題數；同一個值與凍結時印出的計數相同。見 C-8 |
| D-51-8 | **`compute` 核對凍結清單與凍結集合相符**：`manifest_violations` 為空、`run_order` 等於題目的順序、`counts` 等於 `manifest.counts_of`、題庫／標準答案（或 Pilot 檔）、Profile、凍結資料檔、路線目錄的 SHA-256 都等於清單的值 | NFR1（AP2-9：每份結果帶清單的 `manifest_id` 與 SHA-256，必須確實是它所算的那一份）。見 C-9 |
| D-51-9 | **報告不寫進 `experiments/e2/freeze/`**（含子目錄）：在寫出任何檔之前拒絕 | EM-1、EM-9：該目錄只放正式的凍結清單；派工「不寫進 `experiments/e2/freeze/`」。見 C-4 |
| D-51-10 | **報告只有計數、題號與固定文字**：不含答案的 `explanation`、題目文字、路線描述、座標或路徑；不列逐題逐組的結果 | §6.5「公開的結果表」；NC-1「`explanation` 評分不讀」；H-2 的保守做法。見 C-10 |
| D-51-11 | **`model_refusal` 另列在狀態分布的拒答之內**（`refusal_model_refusal`），拒答的總數不變 | EA-2 把 `model_refusal` 列為拒答的子類；只增加資訊，不改定義 |
| D-51-12 | **H2 的結論字串**照 AP2-7：「支持 H2」「不支持 H2」「證據有限，不下結論」；以 `Fraction` 精確比較；`limited_values` 列出使結論成為證據有限的值 | AP2-7 |
| D-51-13 | **`report.py` 檢查 `metrics` 是 `experiments/e2/metrics.py`**，不是則 `ImportError`：`experiments/e1_lite/metrics.py` 與它同名，E1 的測試把它快取為 `metrics`；測試檔在載入 E2 模組時暫時移開、之後放回，兩套測試都不看到對方的模組 | 第一次完整 pytest 的收集錯誤（第 8.3 節）；fail closed。見 C-5 |
| D-51-14 | **合成的 H2 判讀另加一句**「以合成資料得到的 H2 判讀只用來檢查程式，不是 E2 的結果」 | AP2-9、H-3 |

假設：E2-7 的 Runner 以 `oracle.load_frozen`（或 `load_frozen_pilot`）從已核對的凍結清單建立 `Frozen`，並把同一份清單與它的 SHA-256 交給 `compute`。

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試、手算的案例與突變

- **手算的案例**（AC(1)）：凍結集合是 E2-2 的 12 題 fixture（唯讀）。三組 36 個答案在 `tests/test_e2_metrics.py` 的 `ANSWERS` 中逐一寫出，每個答案旁的註解寫出它違反的事實與判定的理由（例：Q05 出發油量 3.6 L、40 km 用 1.6 L，終點 2.0 L < 保留 2.4 L → OF-5；Q04 的站沒有營業時間，加油不加滿 → 任何計畫都 OF-5；Q11 的暮光終差恰 60 秒 → `inconsistent`；Q09 差 30 秒 → `consistent`）。`EXPECTED` 是三張表 × 三組 × 七個指標的手算常值。`test_ac1_the_hand_worked_facts_are_the_oracles_facts` 先證明手算的事實與 Oracle 的判定相同，所以期望的計數建立在 Oracle 的判定上，不是另一套實作。手算的主要結果表：Valid Plan Yield A1 3/7、A2 3/7、A3 5/7；違規率 A1 5/8、A2 4/7、A3 1/6 → 「支持 H2」（合成，不是 E2 的結果）。
- 其他合成的凍結集合：(a) Q01 改為預期 FEASIBLE（Valid Plan Yield 的拆分）；(b) Q12 改為方案 A FAIL、方案 B PASS 的來回題、Q10 改為方案 B 範圍不是時間不變（敏感度的納入與未納入，手算：真實預報 2／1／1、未納入 1）；兩者都只在記憶體中以 `Context._replace` 改標準答案的內容，清單的計數不變。(c) E2-2 的 Pilot fixture（3 題）。
- 兩個新測試檔一起執行：`137 passed`；與 `tests/test_e1_metrics.py`、`tests/test_e1_holdout_eval.py`、`tests/test_e1_run.py` 以兩種順序一起執行：`422 passed`、`571 passed`（D-51-13 的同名模組）。
- 第一次執行時的失敗與修正：(a) AST 測試把 `str.replace` 當成檔案的 `replace`（從禁用名單移除，註明原因）；(b) 兩個原始碼文字的測試沒有處理換行與「not a validated」（測試改為正規化空白後逐一核對）；(c) Markdown 主表的擷取跨到了下一張表（測試改為限定範圍）。都沒有修改實作。
- **突變**（確認測試會抓到違反）：以 scratchpad 的腳本逐一在原地改掉 `metrics.py` 或 `report.py` 的一項規則，執行 `pytest -x tests/test_e2_metrics.py tests/test_e2_report.py`，之後以原內容還原（每次斷言還原後位元相同；結束時兩檔的 SHA-256 與突變前相同）。**40 個突變全部被抓到**；第一輪 M20 存活、M23 的樣式沒有套用，補上測試（`test_ac1_valid_plan_yield_is_split_by_the_plans_status` 的 A3 部分）並修正樣式後兩者都被抓到；加入 RT-D1 之後另加 R16、R17，最後一輪（`d017b0a` 的內容）40／40：

| # | 突變（`metrics.py`） | # | 突變（`report.py`） |
| --- | --- | --- | --- |
| M01 | Valid Plan Yield 不看 Oracle 事實 | R01 | 不加 SYNTHETIC 標示 |
| M02 | 違規率的分母改為全部題目 | R02 | 不加 PILOT 標示 |
| M03 | 主要結果表含模擬預報題 | R03 | 違規率旁沒有 VP-D1 |
| M04 | `no_answer` 可進 UNKNOWN 處理的分子 | R04 | 沒有 D-A3-1 |
| M05 | 證據有限的門檻改為 4 | R05 | 分母 0 不寫「不適用」 |
| M06 | 證據有限改為 ≤ 5 | R06 | 不拒絕 `experiments/e2/freeze/` |
| M07 | H2 的 Valid Plan Yield 改為 ≥ | R07 | 不檢查目標是否已存在 |
| M08 | H2 不看證據有限 | R08 | 拿掉「不是官方警特報」 |
| M09 | H2 的違規率改為 ≤ | R09 | 欄名改為「數字一致率」 |
| M10 | 敏感度計入未納入的列 | R10 | 合成的 H2 沒有註記 |
| M11 | 部分完成的題目也計入 | R11 | H2 判讀放到全部題目表 |
| M12 | 沒有停止原因也接受未完成 | R12 | 同一路徑兩次不拒絕 |
| M13 | 驗收標準 2 的門檻改為 11 | R13 | 數字一致率不列另外的兩個計數 |
| M14 | 數字一致率的分母計入 `no_oracle_value` | R14 | 表下沒有 VP-D1 全文 |
| M15 | 不核對清單與凍結集合 | R15 | 不檢查 `metrics` 是 E2 的模組 |
| M16 | `model_refusal` 不算正確拒答 | R16 | 抵達時間誤差旁沒有 RT-D1 |
| M17 | Pilot 也產生 H2 | R17 | AP2-9 的說明沒有 RT-D1 |
| M18 | 過度拒答計入 `no_answer` | | |
| M19 | 同一組的第二個答案不拒絕 | | |
| M20 | Valid Plan Yield 依預期狀態拆分 | | |
| M21 | 分母 0 也算 applicable | | |
| M22 | 未完成的題目之後還有答案也接受 | | |
| M23 | 狀態分布的 FEASIBLE 改計 CONDITIONAL | | |

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（實作的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256`（`1465dbee…`） |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增 `metrics.py` 與 `report.py`，它們屬 EF-6 的範圍（E2 的凍結會記錄它們），不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`。
- 第一次（D-51-13 之前）：收集時兩個新測試檔錯誤（`experiments/e1_lite/metrics.py` 已被 E1 的測試快取為 `metrics`，`report.py` 的 `import metrics` 取到它），exit 2，沒有執行任何測試。依 D-51-13 修正 `report.py` 與測試的載入後重跑。
- 第二次：2026-11-27 19:51:24 開始、19:59:06 結束；**`12169 passed in 458.92s (0:07:38)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。12169 ＝ 12032（#49 completion check 時的總數，run record 事件 59）＋ 137（新測試：87＋50）；執行時沒有收集到 E2-6 的測試。受測的工作目錄中，本 Ticket 的四個檔與之後的實作 commit `d658e22` 位元相同（commit 之前沒有再修改），所以沒有重跑。
- 第三次（加入 RT-D1 之後，`d017b0a` 的內容）：20:03:00 開始、20:12:24 結束；**`12172 passed in 562.09s (0:09:22)`**，exit 0；`grep -cE "xfail|skipped|failed|error"` → 0。12172 ＝ 12169 ＋ 3（RT-D1 的兩個測試函式與 AP2-9 參數化多出的一項）。開始時工作目錄中沒有 E2-6 的檔（`git status` 記在輸出檔的檔首）；執行中 E2-6 的 Executor 加入了 `experiments/e2/` 的四個檔，沒有收集到它們的測試，也沒有失敗。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- 派工之後，Orchestrator 在同一 branch 上作了三個 record-only 的 commit（`2a66139`、`e256bb1`、`169cf9c`：Bindings m9 與 run record），所以實作 commit 的 parent 是 `169cf9c`。`git show --name-only d658e22`：`experiments/e2/metrics.py`、`experiments/e2/report.py`、`tests/test_e2_metrics.py`、`tests/test_e2_report.py`，都在 §6.0「可以新增或修改」的位置；`git diff --name-only 9d34dce d658e22` 另外只有那三個 commit 的 `docs/governance/project-bindings.md`、`decision-20261127-acceptor-authorizations.md`、run record（不是本 Executor 的變更）。本 worklog 在之後的 record-only commit。
- 換行：commit 中是 LF（`git ls-files --eol`：四個檔都是 `i/lf`）。
- 並行（Bindings m9，派工者的通知）：另一位 Executor 在同一 checkout 實作 E2-6；本 Executor 沒有觸及它的檔案，只以明確路徑 stage 自己的檔。工作目錄另有 DA 未 commit 的 `derivation-spec-e2.md` 修改與 `decision-20261127-e2-aq-answers-qda.md`（C-11），沒有 stage。
- 不得修改的位置（`src`、`app`、`experiments/e1_lite`、`experiments/freeze`、`experiments/e2/ANALYSIS_PLAN.md`、`bank.py`、`oracle.py`、`manifest.py`、`freeze_e2.py`、`tests/fixtures`、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs`、`CLAUDE.md`、`AGENTS.md`、`.claude`）以 `git diff --stat 9d34dce -- …` 核對 → 沒有變更。
- `experiments/e2/freeze/` 不存在（兩個測試檔的 autouse fixture 在每個測試之後核對沒有被建立）。

### 8.5 E-6：H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **每項結果與狀態陳述都對應到 evidence**：程式說明、測試與本 worklog 沒有任何 E2 的結果；E2 的正式執行與 Pilot 都沒有執行（NOT RUN；W-E2-RUN、W-E2-PILOT 仍 BLOCKED）。手算的「支持 H2」是合成資料的程式檢查，報告本身標「SYNTHETIC — not an E2 result」並在 H2 旁註明。
- **合成與 Pilot 的標示**：`data_origin = synthetic` 的標題與 JSON 的 `title`、`labels` 都有 SYNTHETIC；`purpose = pilot` 另有 PILOT，沒有 H2（AC(9)、AC(11) 的測試；R01、R02、M17 的突變）。標示的條件以 `labels`／`title` 對表頭的直接測試證明，**沒有**以合成資料產生標為 `real` 的報告。
- **凍結前沒有開啟保留行程的程式路徑**：兩個模組都不開啟任何檔案（`metrics.py` 的 AST 測試；`report.py` 只經 `write_text_once` 寫出呼叫者給的兩個路徑），不讀 GPX、`data/`、保留行程或研究用的配速表。
- **以失敗面檢查**：刻意找可能使指標比 SPEC 寬的地方——(a) `no_answer` 即使判定被竄改為正確也不進 UNKNOWN 處理的分子（M04）；(b) 部分完成或越過停止點的答案不計入（M11、M22）；(c) 清單與凍結集合不相符時不產生結果（M15；七種不相符）；(d) H2 在任一值證據有限或不適用時不下結論（M08；六個位置與 0/0）；(e) 敏感度不計未納入的列（M10），也不由本模組另算（AST 測試、monkeypatch 測試）；(f) 分母 0 不顯示為 0%（M21、R05；表中沒有任何百分比）；(g) 錯誤訊息不重複答案的值或說明文字。
- **用語**（判定 3.3 第 4 項）：保守估計只出現在「不稱為 P90，也不稱為任何百分位數」；「不是官方警特報」；不和 Google Maps 比較、不宣稱比它準；證據有限的 5 題、60 秒、A2 的 10 次都寫成沒有驗證的設定；Oracle 不寫成完全獨立（OR-9）；數字一致率不寫成涵蓋說明文字、出發或抵達時間，不稱為抵達時間的準確度（R-NC-5-7）。各有測試（第 5 節）。

### 8.6 E-7：用語

`metrics.py`、`report.py`、兩個測試檔與本 worklog：沒有把保守估計稱為 P90 或任何百分位數（只有否定句）；沒有把降雨機率 ≥ 70% 寫成官方警特報；沒有與 Google Maps 或一般導航比較；啟發式的設定都寫明沒有驗證；合成資料的數字沒有寫成 E2 的結果。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：沒有新增 fixture 檔。凍結集合是 E2-2 的合成 fixture（唯讀，以 `oracle.load_frozen`／`load_frozen_pilot` 讀取）；36＋9 個答案是測試檔中的常值（題號 Q01～Q12、P1～P3，時間是虛構的一天 2026-12-10，站名取自 fixture 的合成站名或寫明的「合成的錯誤站名」）；凍結清單是測試中的常值（虛構的雜湊、虛構的 E1 清單 `FM-20261201-01`，題庫等的雜湊取自 fixture）。沒有 `trip_id`、座標、軌跡、真實的騎乘時間、預報或地名。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**；兩個測試檔的 autouse `no_network` 使任何 socket 連線失敗；子程序只以 `-I` 匯入本 Ticket 的模組。沒有呼叫 GitHub。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（`freeze_e2.py` 只在測試中被匯入，呼叫它的 `sensitivity_counts`，沒有執行凍結）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後（R-NC-SIA-1：數字一致率的實作等於 NC-1～NC-7、報告含 NC-D1～NC-D6）。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **Valid Plan Yield 的拆分依計畫自己的狀態**（D-51-2）。另一種讀法是依標準答案的預期狀態拆分 N_F 中的有效計畫；兩者只影響拆分的兩個數，不影響 Valid Plan Yield、違規率或 H2 | Reviewer（若認為是語義缺口則 Design Authority） |
| C-2 | **驗收標準 2 在完成 12 題以上時不判定**（D-51-6）：AP2-8 只寫「不到 12 題時未達成」；12 題以上但沒有跑完全部題目時是否達成，本報告不宣稱 | Reviewer；W-E2-RUN 的結案由有權角色判定 |
| C-3 | **`STOP_REASONS` 的封閉清單由本 Ticket 定義**（D-51-5）；E2-7 必須把 RN-6 的停止原因對到這六個值 | E2-7 的 Executor（資訊） |
| C-4 | **報告拒絕 `experiments/e2/freeze/`**（D-51-9）：AC 沒有逐字寫；正式結果的存放位置屬 W-E2-RUN | Reviewer |
| C-5 | **同名模組**（D-51-13）：`metrics`、`report` 是通用的名稱，與 `experiments/e1_lite/metrics.py` 同名；`report.py` 對錯誤的 `metrics` fail closed，`metrics.py` 匯入的 `oracle`、`bank`、`manifest` 在 repo 中沒有同名的模組。E2-7 的 Runner 在 `experiments/e2/` 之外匯入時須注意 | E2-7 的 Executor（資訊）；Reviewer |
| C-6 | **Issue #51 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、§6.5、第 14 節與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-7 | **分母 0 的每個比率都記「不適用」、證據有限套用到每個有分母的指標**（D-51-3）：SPEC 只對違規率與數字一致率明寫「不適用」 | Reviewer |
| C-8 | **敏感度以整個凍結的題庫計算**（D-51-7），因預算停止時也不縮減 | Reviewer |
| C-9 | **`compute` 要求凍結清單與凍結集合的雜湊、順序、計數都相符**（D-51-8），比 AC 嚴；E2-7 必須傳入凍結時的同一份清單 | Reviewer；E2-7 的 Executor（資訊） |
| C-10 | **報告沒有逐題逐組的結果**（D-51-10）：只有彙總、題號清單與固定文字；若 W-E2-RUN 需要題目層級的公開表，那是 E2-7 或之後的事 | Reviewer；E2-7 |
| C-11 | **CL-E2-15 的 RT-D1**：已在 `d017b0a` 加入（第 13 節）。CL-E2-15 的其他內容（兩階段的凍結、E2-8、AQ-E2-4）不改變 E2-5 的 AC，本 Ticket 沒有處理 | Reviewer（RT-D1 的位置） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-6、E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\* 與 B-E2-\* 仍 BLOCKED（正式執行與 Pilot NOT RUN）；AQ-E2-1～AQ-E2-3 待 acceptor | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

交接的結果：#50 的 tracked item「E2-5 的 AP2-6 計數只用標為納入的敏感度列」→ `metrics.sensitivity`（`included is True`）與 M10；#49 的 tracked item「E2-5 AC(11)（Pilot 的標示）」→ 第 5 節 AC(11)；#49 C-8（敏感度由凍結的檔重算）→ CL-E2-14 與 `test_ac6_the_counts_equal_the_freeze_time_counts`。

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `d658e22`；SHA-256 是 `git show d658e22:<path> | sha256sum`）：
  - `experiments/e2/metrics.py`：`0a9f7651ef7ec19bf4e232784746c56be7ec839ff23260584cde235b60721f5f`。
  - `experiments/e2/report.py`：`cdc1c3564084b4c6082ebf93d23517552a58e147e5c5173e452e37a855816863`。
  - `tests/test_e2_metrics.py`：`98a2b89b17374a0c2806f6c015c285f32f635a66490c3148f723e61745fa4873`。
  - `tests/test_e2_report.py`：`0cfea3c207307627a2763a353e1374bf167e0df3d2ac468aff9e7c0b259a706a`。
- 修改（第二個實作 commit `d017b0a`，RT-D1）：
  - `experiments/e2/report.py`：`393b58e1945c6d49191d4e51a364b912765b8bb044eef0e4ddf2b60b5c7db041`。
  - `tests/test_e2_report.py`：`a5d94589b27fa57d9ab9c51df215f22709784d8d3386570db60712e48130679e`。
  - `metrics.py`、`tests/test_e2_metrics.py` 與 `d658e22` 相同。兩個 commit 都是 LF（`git ls-files --eol`：`i/lf`）。
- 新增：本 worklog `docs/governance/records/worklog/issue-51.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `d658e22`：實作與測試。
  - `d017b0a`：CL-E2-15 的 RT-D1（受審 subject 的最後一個 commit）。
  - 之後的 record-only commit：本 worklog。
- Stage 時只以明確路徑加入上面的檔（四個實作檔，與本 worklog）；沒有 stage E2-6 的檔（`prompts.py`、`tools.py`、`groups.py`、`transport.py`），沒有 stage `docs/review/ui-delta-review-20261120.zip`、`.env`、GPX 或 `data/` 下的任何檔。Commit message 依 `docs/conventions/git-commit-rules.md`，沒有 Claude 或工具的標記。

## 12. 沒有做的事

- 沒有以真實資料、真實 API 或 Pilot 執行任何東西；沒有產生任何 E2 的結果；沒有寫出任何報告到 repo 內。
- 沒有修改 Oracle、題庫格式、凍結清單或凍結腳本；沒有另寫 Oracle 事實或敏感度的判定。
- 沒有從任何文字抽取數字（CL-E2-2）；沒有計算抵達終點時間誤差（AP2-5）。
- 沒有修改 `DESIGN.md`（TI-E2-NC-DOC 屬 W-DOC-FINAL）、`README.md`、run record 或 GitHub Issue。
- 沒有派工任何 subagent。

## 13. CL-E2-15 的 RT-D1（實作中的 AC 改變）

- **依據**：派工者（Orchestrator）在實作 commit `d658e22` 之後通知：Design Authority 在 commit `5e0a1fb` 把 CL-E2-15 加入 SPEC-E2 第 14 節（record `decision-20261127-e2-aq-answers-qda.md`），**E2-5 AC(9) 增加 RT-D1**（Markdown 結果表與 JSON 的說明欄位）；其他 AC 不變。在通知之前，本 Executor 看到工作目錄中尚未 commit 的該 record，沒有依它修改（當時記為 C-11）。
- **RT-D1 的文字**（CL-E2-15 (1)，逐字）：「E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內。」
- **修改**（`d017b0a`）：`report.RT_D1`；每張表的 `notes.arrival_end_error` 加 `RT-D1`（Markdown 表的說明欄是「AE-NOTE、RT-D1」，表下列出全文）；`statements` 加 `RT-D1`（JSON 與 Markdown 的 AP2-9 一節）。Pilot 的輸出同樣含有。`metrics.py` 不變。
- **測試**：`test_ac9_rt_d1_is_the_words_of_cl_e2_15`（與 `derivation-spec-e2.md` 第 14 節的文字逐字比對）、`test_ac9_rt_d1_is_in_every_table_and_in_the_statements_of_both_outputs`；`test_ac9_every_ap2_9_statement_is_in_both_outputs` 多一項參數。兩個測試檔一起 `140 passed`；突變 R16、R17 被抓到（第 8.1 節）；完整 pytest 第三次 `12172 passed`（第 8.3 節）。
- 用語：RT-D1 不宣稱任何準確度；用語測試照常通過。H-3 的判定不變。

## 14. 結案（P8）

派工者（Orchestrator）的 P8 派工：HEAD `888654e`（branch `oc1-run7-e2`；run record 事件 71～72）。本段是 record-only：沒有修改程式、測試、run record、audit 或 decision records。

### 14.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-51-c1-r1.md`（SHA-256 `3679fafab0e94e6b3d0643277a1a05044ce55ecb7e16bbcf1fed8f09cfb8e89f`，HEAD `888654e` 的工作目錄） |
| Reviewer | `primary_reviewer`：agy `gemini-4-neon-medium`（Bindings m8／m9 的 O-7）；fresh context，worktree `ag51r1`；binding 由派工者核對並記入 run record（record 的 NOT VERIFIED 第 1 列） |
| Subject | detached HEAD `c3cad91`；BASE `9d34dce`；實作 commits `d658e22`＋`d017b0a`。`d017b0a` 到 `888654e` 之間 `experiments/`、`tests/`、`src/` 沒有變更（`git diff --name-only d017b0a 888654e -- experiments tests src` 為空），所以結案的版本與受審的版本相同 |
| Verdict | **PASS**：0 blocking、0 Design Authority routing signal、1 non-blocking（Low，R1-51-01） |
| Reviewer 的核對 | 目標測試 `tests/test_e2_metrics.py`、`tests/test_e2_report.py`（140 passed）；自行植入 14 項突變，13 項被抓到、1 項存活（R1-51-01）；AST 與 `-I` 匯入閉包；同名模組的雙向順序；AC(1)～(11) 逐條附證據。完整套件不在 agy 中執行（record 的 NOT VERIFIED 第 2 列），完整套件的證據是本 worklog 第 8.3 節與派工者的核對 |

### 14.2 R1-51-01

- **內容**：`tests/test_e2_metrics.py` 的 `test_ac5_equal_violation_rate_does_not_support` 只涵蓋 `vio["A3"] == vio["A1"]`（2/12 ＝ 1/6，A2 4/7），沒有 `vio["A3"] == vio["A2"]` 而 `vio["A3"] < vio["A1"]` 的案例；所以把 `metrics.py` 第 366 行 H2 違規率比較中 `vio["A3"] < vio["A2"]` 的 `<` 改為 `<=` 的突變存活。實作是正確的（嚴格比較，AP2-7）。本 Executor 自己的突變 M09 同時改兩個比較，被抓到；只改 A2 那一側的情形沒有測到，Reviewer 的發現成立。
- **Disposition**：本 cycle 保留（keep），不修改測試；在之後經授權的測試維護時補上這個案例（例：`vpy=((3, 7), (4, 7), (5, 7))`、`vio=((5, 8), (1, 6), (2, 12))`，期望「不支持 H2」）。
- **Owner**：Executor／Orchestrator（之後的測試維護）。依派工者的指示，**本次沒有修改測試**。

### 14.3 C-1～C-11 的結果

R1 把 C-1～C-11 全部判為 **within contract**（record 第 6 節）：

| # | 事項 | 結果 |
| --- | --- | --- |
| C-1 | Valid Plan Yield 依計畫自己的 `plan_status` 拆分 | Within contract；結束 |
| C-2 | 完成 12 題以上時驗收標準 2 記為 `not_judged_here` | Within contract；結束（W-E2-RUN 的結案由有權角色判定） |
| C-3 | 封閉的 `STOP_REASONS` | Within contract；**交接 E2-7**（第 14.4 節） |
| C-4 | `write_report` 拒絕 `experiments/e2/freeze/` | Within contract；結束 |
| C-5 | 與 `experiments/e1_lite/metrics.py` 同名 | Within contract（架構安全）；**交接 E2-7 的測試**（第 14.4 節） |
| C-6 | Issue #51 的內文沒有讀回 | Within contract；結束（派工 pack 的內文雜湊與 run record 一致，R1 核對） |
| C-7 | 分母 0 都記不適用、分母 < 5 都標證據有限 | Within contract；結束 |
| C-8 | 敏感度涵蓋整個凍結的題庫 | Within contract；結束 |
| C-9 | `compute` 要求清單與凍結集合相符 | Within contract；結束（E2-7 傳入已核對的同一份清單與 `Frozen`） |
| C-10 | 報告只有彙總與題號 | Within contract；結束（逐題留存屬 E2-7 的 RN-8） |
| C-11 | CL-E2-15 的 RT-D1 已加入；CL-E2-16 不影響 E2-5 | Within contract；結束（CL-E2-16 (6)：E2-5、E2-7 不變） |

### 14.4 交接給 E2-7

- **C-3（停止原因）**：E2-7 的 Runner 呼叫 `metrics.compute(..., stop_reason=...)` 時，必須把 RN-6 的停止原因對到 `metrics.STOP_REASONS` 的六個值：`budget`（預算）；`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`（基礎設施的失敗）；`frozen_defect`（RN-5 的 `catalog_version` 不符與 EA-3 的凍結缺陷）。全部題目都完成時傳 `None`；清單之外的值、或有停止原因而全部完成、或沒有停止原因而未完成，`compute` 都拒絕（D-51-4、D-51-5）。
- **C-5（同名模組）**：`experiments/e2/metrics.py` 與 `experiments/e1_lite/metrics.py` 的模組名稱都是 `metrics`（檔名分別由 DD-E2-4 與 FM-6 固定，不能改名）。`report.py` 在 `metrics` 不是 `experiments/e2/metrics.py` 時拋出 `ImportError`（fail closed）。E2-7 的程式與測試若在同一個 process 中匯入 E2 的 `metrics`／`report`，而 E1 的測試已把 `metrics` 快取在 `sys.modules`，必須像 `tests/test_e2_metrics.py` 那樣在載入前暫時移開 `metrics`、`report`，載入後放回，並以兩種順序與 E1 的測試一起執行核對。
- 其他給 E2-7 的資訊：`compute` 需要 `oracle.load_frozen`（或 `load_frozen_pilot`）的 `Frozen`、凍結時的同一份 E2 清單與它的規則 T 雜湊（C-9）；報告寫到呼叫者給的路徑、只寫一次，不在 `experiments/e2/freeze/` 之內（C-4）；E2-7 AC(1) 的結果表依本 Ticket 自然含三張表、敏感度、H2、`no_answer` 欄、NC-D1～NC-D6、D-A3-1、VP-D1 與 RT-D1。

### 14.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

- E2 的正式執行與 Pilot：NOT RUN（W-E2-RUN、W-E2-PILOT，需要 acceptor 的授權與執行指示）；本 Ticket 沒有產生任何 E2 的結果，合成資料的輸出都標「SYNTHETIC — not an E2 result」。
- E2-6、E2-7、E2-8、SPEC-E2 的 SIA 與 phase acceptance：由 Orchestrator 依 run 推進。
- Push、PR、合併：acceptor（RB-1）。

### 14.6 Binding 與紀錄

- 本段由同一位 Executor（agentId `a7107a704e2ba9099`，`gov-executor`）以續派寫成；binding 的正式核對由派工者進行。
- 只以明確路徑 commit 本 worklog（`git commit --only -- docs/governance/records/worklog/issue-51.md`）；沒有 stage E2-6 的未追蹤檔、`docs/review/ui-delta-review-20261120.zip` 或其他檔；沒有網路、GitHub、API 或 LLM 呼叫；沒有讀取 `data/` 或 `.env`。
