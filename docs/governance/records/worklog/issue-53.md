# Worklog — Issue #53（E2-7）：A3 的執行、Runner 與端到端的合成整合（`experiments/e2/runner.py`、`experiments/e2/run_e2.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-7（GitHub Issue #53），SPEC-E2 v1 的第七張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 91 是本次派工；Bindings m9 的並行度 2，Design Authority 同時在同一 checkout 只寫 `docs/governance/records/decisions/`。本 Executor 沒有修改、沒有 stage run record 或 decision records） |
| 高風險類別 | **H-1**（建立付費 transport 的路徑、額度與留存中不含憑證，判定 3.1 第 1、3、4 項）、**H-2**（讀取凍結快照、決定輸出位置、送給語言模型的內容，判定 3.2 第 1、3 項）、**H-3**（Runner、嚴格模式、結果的陳述，判定 3.3 第 1～3 項）、**H-4**（嚴格模式不回退、TL 輸入的缺漏是 UNKNOWN、A3 的狀態不被改寫，判定 3.4 第 1、3、4 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2 給 DA）。DA 以 CL-E2-21～CL-E2-23（`0f7c330`）裁決 C-1、C-2、C-5，C-3、C-8 在契約內；**R1 之前的 targeted correction K-1、K-2：DONE**（第 13 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `f2d6e2d`；工作期間 Design Authority 在同一 checkout 加了 `ce475e9`、`7e6ad63`、`e991642`（只有 `docs/governance/records/decisions/` 的三個新檔，與本 Ticket 的檔不重疊）。實作 commit 的 parent 是 `e991642`。`git status --short`：未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commits `6101504`、`2ddc32b`（修正）、`2f2e1ad`（補測試）、**`8bc557c`（K-1、K-2 的 correction）**；**最後的 subject 是 `8bc557c`**（第 11、13 節）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #53。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show e991642:<path> \| sha256sum`，LF；`f2d6e2d` 與 `e991642` 之間這些檔沒有變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `e2c4e2f`，含第 14 節 CL-E2-1～CL-E2-20 與第 6.8 節） | `79e6b06b60bcfd16797250305bfcc731a1b83f3bd0c28f577970e0d0110d7bd8` |
| Clarification（CL-E2-2） | `decision-20261127-e2-number-consistency-qda.md`（R-NC-7-1：結果表含數字一致率一列） | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| Clarification（CL-E2-3） | `decision-20261127-e2-obs-nc-qda.md` 第 2 節（E2-7 AC(7) 的文字） | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| Clarification（CL-E2-11） | `decision-20261127-issue50-rs-qda.md` 第 2、4 節（(c)、(d)，E2-7 AC(12)） | `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4` |
| Clarification（CL-E2-12、CL-E2-13） | `decision-20261127-issue49-qda.md` 第 2、3、6 節（E2-7 AC(13)、AC(14)） | `f839ce4c1e94d3d8c0e7d190e8631502a97dba819a0f69eeefc60c813307b572` |
| Clarification（CL-E2-15） | `decision-20261127-e2-aq-answers-qda.md`（E2-7 不變） | `aa5bd9fb76dcedd507feca0c8aab6b3b23451aca44fe2962f011185a1fd01a91` |
| Acceptor 的決定 | `decision-20261127-acceptor-authorizations.md`（D-1～D-9；D-1、D-2 經 CL-E2-18 影響 RN-7 的 `--cap-usd`） | `05a6ca109848110e8794fe79b527f03212859f344b11a0e5fd986779412d939d` |
| 分析計畫 | `experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`，現行；`ANALYSIS_PLAN.md` 是 `E2-AP-v1`） | `14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #53：SPEC-E2 §6.0＋§6.7＋引用行 | Body UTF-8 SHA-256 `bda34e99e6bee1b76055d429448f6791d219594ae10c6fe294d622c279f54230`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 SPEC-E2 §6.0、§6.7 與第 14 節的原文工作 |

適用於 E2-7 的契約內容：§5.7 的 RN-1～RN-8；§5.2 的 GR-3、GR-4、GR-5、EA-1～EA-3；AP2-8、AP2-9；§6.0 的禁令、不得修改、FM-6 與 E-1～E-8；§6.7 的範圍、AC(1)～(11)、排除與 H-1～H-4；第 14 節的 **CL-E2-3**（AC(7) 改寫：A3 的 `civil_dusk_at` 一律 null，`rule_results`、`unknown_items` 取自推薦或代表候選）、**CL-E2-11**（(c) 沒有內容的答案的欄位、(d) A3 的不可行報告；新增 AC(12)）、**CL-E2-12**（Pilot；新增 AC(14)）、**CL-E2-13**（沒有途經點＝每個路段方向一個空清單；新增 AC(13)）、**CL-E2-14**（敏感度以 `oracle.sensitivity_rows` 重算，E2-5 已實作）、**CL-E2-15**、**CL-E2-16**、**CL-E2-18**（`--cap-usd` 由執行時的指示提供）、**CL-E2-2**（R-NC-7-1）。

**交接項**（派工所列；結果在第 7 節與第 10 節）：CL-E2-11 (d) 與 AC(12)～(14)；CL-E2-13；#51 C-3（RN-6 的停止原因對到 `metrics.STOP_REASONS`）；#51 C-5（`metrics` 的同名模組，測試隔離、兩種收集順序都通過）；#52 C-3（`privacy_block` 是 RN-6 的停止）；#52 C-11（`groups.py`、`tools.py`、`transport.py` 給 Runner 的介面）；#49 C-9（詞彙檔對固定選項文字的核對）。

**派工的追加限制**：只新增 `experiments/e2/runner.py`、`experiments/e2/run_e2.py`、新的 `tests/test_e2_*.py`、`tests/fixtures/e2/` 的新合成 fixture（只在既有的不夠時）與本 worklog；其他 `experiments/e2/` 檔唯讀，**`experiments/e2/prompts.py` 位元不變**（SHA-256 `d0224234…5c7c`）；只用合成資料、腳本化的 transport；W-E2-PILOT 與 W-E2-RUN 是 BLOCKED；模組匯入時不得匯入 `anthropic`；沒有網路、API、LLM 呼叫與支出；以 `git commit --only` 只 commit 自己的檔；實作與 worklog 分開 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a2cd458509742a669`（`agent-a2cd458509742a669.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 299 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。
- 工作中收到的指示：沒有。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-7 的檔與 §6.0 允許的位置）：

- `experiments/e2/runner.py`（950 行）：`verify`、`run`、`score`（oracle 步驟）、`make_report`（report 步驟）；A3 的一題執行 `run_a3` 與投影 `project_a3`；RN-3 的 `load_routes`。
- `experiments/e2/run_e2.py`（233 行）：四個子命令的命令列；RN-7 的 `authorization`（唯一建立 `SpendAuthorization` 的地方）與 `make_transports`。
- `tests/test_e2_runner.py`（74 個測試函式，collect 為 **120 個測試**）。

**沒有新增 fixture 檔**：測試在 pytest 暫存目錄中建立整個合成世界（第 8.7 節），只讀取 E2-2 的 fixture（`bundle-DB-01／02／05.json`、`E2-PROFILE-v1.json`、`E2-VOCAB-v1.json`）與 E2-4 的 `oracle-confirmation-v1.json`。

**沒有修改**：`experiments/e2/` 的其他檔（`prompts.py` 位元不變，第 8.2 節）與它們的測試、fixture；`src/`（含 FM-6 的 16 個檔）；`app/`；`experiments/e1_lite/`、`experiments/freeze/`；其他既有測試；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、decision records、GitHub Issue。

**排除（§6.7）**：以真實資料、真實 API 或真實路線執行任何子命令（W-E2-PILOT、W-E2-RUN，BLOCKED）；規則 3 與天氣的產品實作（W-VAL-R3、W-CON-WX）；`DESIGN.md`、`README.md` 的同步。也沒有做：A2 的 T7、T8 與 A3 的規則 3／天氣提供者的接線（TI-E2-T7、TI-E2-T8、TI-E2-R3，D-9 項目）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的相關節；SPEC-E2 全文（第 1～14 節，含 CL-E2-1～CL-E2-20 與第 6.8 節）；`decision-20261127-e2-obs-nc-qda.md`、`issue50-rs-qda.md`、`issue49-qda.md` 的相關節、`acceptor-authorizations.md` 全文；`decision-20261117-high-risk-categories.md` 第 5 節；run record 的事件 91；worklog `issue-49.md`、`issue-51.md`、`issue-52.md` 的 concerns 與結案段（交接項）、`issue-52.md` 的格式；工作期間 DA 新增的 `decision-20261128-w-pln-live.md`、`derivation-spec-src.md`、`decision-20261128-w-e1-run.md` 中提到 E2-7 的各行（都只是檔案邊界，與本 Ticket 不重疊）。原始碼（唯讀）：`experiments/e2/` 的 `groups.py`、`transport.py`、`tools.py` 全文，`freeze_e2.py` 全文，`manifest.py`、`oracle.py`、`metrics.py`、`report.py`、`bank.py`、`prompts.py` 的介面；產品的 `planner/run.py` 全文、`planner/types.py` 的 PD-INJ 與 TL-1～TL-4、`planner/profile.py`、`planner/form.py` 的 `PlanForm`、`planner/understand.py` 檔首、`planner/llm/steps.py`、`budget.py`、`transport.py` 的檔首與介面、`planner/assemble.py` 的 `evidence`、`route_name`、`planner/evaluate.py` 的 `prepare_route`、`planner/replan.py` 的 RP-3、`routes/checkpoints.py` 的 `build_catalog` 與 `catalog_version`、`routes/coverage.py` 的 `compute_ridden_share`、`routing/store.py` 的 `FrozenEntry`、`select_strict`、`SnapshotStore`、`contracts/freeze_manifest.py` 的 `verify_freeze`、`plan/schema.py` 的 PlanResult；測試（唯讀）：`test_e2_freeze.py` 的合成世界、`test_e2_groups.py` 的腳本化 transport、`test_e2_metrics.py` 的模組隔離、`test_freeze_manifest.py` 的合成 E1 凍結、`test_integration_pln.py` 的 UNDERSTAND 回應寫法。
2. 撰寫兩個模組（第 6、7 節）與 `tests/test_e2_runner.py`；第一次執行的失敗都是測試本身或一處預設值的寫法（第 8.1 節）。
3. 實作 commit `6101504`；之後的修正與突變（第 8.1 節），修正 commit `2ddc32b` 與補測試的 commit `2f2e1ad`。
4. Self-verification（第 8 節）：新測試、39 個突變、匯入閉包、FM-6、`prompts.py`、私有資料閘門、範圍、`metrics` 同名模組的兩種收集順序、主 checkout 的完整 pytest。
5. 本 worklog 的 record-only commit。

## 5. AC 表（E-2）

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_e2_runner.py`。「共用的執行」是 module 範圍的 fixture `shared_run`：一次完整的合成執行（12 題 × 3 組），在 E-4 的防護下、環境中有合成的 `sk-ant-` 值與另一個合成值、每一個路線引擎的入口都被替換成會失敗的函式、`ResolvedRoute` 被觀察。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 端到端：合成快照（暫存目錄的 `SnapshotStore`）、合成資料檔、12 題（2 題模擬預報、`round_trip` 的兩種必備題）與標準答案 → `freeze_e2.py`（含 `build-catalog`）→ `run_e2.py verify` → `run --set formal`（三組腳本化；A3 經 `planner.run.start_plan`，規則 3 由合成的提供者注入）→ `oracle` → `report`；三張表、敏感度、H2、`no_answer` 欄、`data_origin = synthetic`、標題「SYNTHETIC — not an E2 result」；實際經過每一個環節 | `test_ac1_freeze_verify_run_oracle_report_go_through_every_step`（世界由 `freeze_e2.write_catalog` 與 `freeze_e2.freeze` 凍結；四個子命令經 `run_e2.main` 依序執行，後一步只以前一步印出的 SHA-256 讀它的輸出；`start_plan` 被呼叫 12 次、`oracle.judge`、`metrics.compute`、`report.write_report` 都實際被呼叫；報告的標題、標示、三張表、每組的 `no_answer` 欄、敏感度的兩列與未納入、H2 的結論、完成 12 題、數字一致率一列（A3 不適用，附 D-A3-1；R-NC-7-1））；`test_ac1_the_scripted_a3_answers_are_the_expected_states`（A3 的 12 個答案的 `outcome`、`plan_status` 與規則 1～4 等於標準答案）；另見「步驟之間的鏈」 | PASS |
| (2) | RN-2：竄改 E2 清單、E1 清單、FM-6 或 EF-6 範圍內任一檔、任一被引用的檔案的任一位元組，或 `purpose` 與 `--set` 不同時，在任何 transport 呼叫之前停止（計數 0） | `test_ac2_any_changed_byte_stops_before_any_transport_call[16]`（E2 清單、E1 清單、FM-6 的檔、EF-6 的 `src/` 與 `experiments/e2/` 的檔、E2 與 E1 的計畫、兩張研究用表、題庫、標準答案、Profile、詞彙檔、資料檔、路線目錄、快照：都在任何呼叫之前拒絕、留存目錄是空的，訊息不含路徑）；`test_ac2_a_missing_file_stops_before_any_transport_call[5]`；`test_ac2_an_extra_ef6_file_stops_before_any_transport_call`；`test_ac2_ac14_set_different_from_purpose_stops_before_any_transport_call`（正式清單 `--set pilot`、Pilot 清單 `--set formal`）；`test_ac2_a_wrong_manifest_sha256_stops_before_any_transport_call`；`test_ac2_verify_checks_everything_and_reads_no_transport`；`test_ac2_frozen_files_that_are_not_the_manifests_are_refused`（Oracle 讀到的凍結集合不是清單指名的那一組時拒絕，NFR1） | PASS |
| (3) | RN-3：快照檔不存在或雜湊不符時停止，不回退到其他快照（`select_strict`），沒有路線引擎的呼叫 | `test_ac3_select_strict_reads_only_the_frozen_snapshot_and_does_not_fall_back`（同一請求另存一份較新的快照；凍結的那一份被改一個位元組時停止（`hash_mismatch`），不使用另一份）；`test_ac3_a_missing_snapshot_file_stops_in_strict_mode`（`file_missing`）；`test_ac3_the_strict_entries_are_the_manifest_items_without_route_id`（`select_strict` 收到的是清單的三鍵 `FrozenEntry` 與現行的國道檢查方法）；`test_ac3_no_route_engine_is_called`（共用的執行中 `routing.get_route`、`routing.source.get_route`、`ValhallaClient` 都被替換成失敗，仍完成 12 題；AST：兩個模組沒有這些名稱）；AC(2) 的快照竄改與刪除 | PASS |
| (4) CL-E2-23 (2) | RN-5：A3 的 `catalog_version` 與凍結的值相同時照舊；不同時以凍結的輸入加上 A3 的路線名稱重新 `build_catalog`：相同時答案照常記錄、紀錄有 `route_name_differs: true`、`run.json` 計數；不同或讀不到名稱時停止 | **第 13 節的 K-2 測試**：`test_ac4_cl_e2_23_a_different_route_name_with_the_same_content_keeps_the_answer`（原本的 `test_ac4_another_catalog_version_stops_and_is_not_an_a3_answer` 在 CL-E2-23 之後改寫為此）；`test_ac4_cl_e2_23_a_different_route_name_and_different_content_stops`；`test_ac4_cl_e2_23_a_route_name_that_cannot_be_read_stops[2]`；`test_ac4_cl_e2_23_the_rebuild_is_the_freeze_scripts_on_the_frozen_inputs`；AC(13) 的非空途經點 | PASS |
| (5) | RN-6：`real` 而沒有產品的規則 3 提供者時，`run` 在任何呼叫之前拒絕；`api_error` 使執行停止，已完成的題目照常留存，未完成的題目不計入 N | `test_ac5_a_real_manifest_without_the_product_rule3_provider_is_refused_before_any_call`（以 `data_origin = real` 凍結的合成世界，即使給了提供者也拒絕）；`test_ac5_a_synthetic_run_without_a_rule3_provider_is_refused_before_any_call`；`test_ac5_the_command_line_has_no_rule3_provider_in_v1`；`test_ac5_an_api_error_stops_keeps_what_was_done_and_counts_only_completed_questions`（Q03 的 A2 `api_error`：Q01、Q02 完成並留存，Q03 的 A1 留存但不計入，沒有重試；oracle 與 report 後 N 是 2、`stop_reason = api_error`） | PASS |
| (6) | AP2-8：每題 A1 → A2 → A3，三組完成才進下一題；第 k 題因 `budget` 停止時，報告的 N 只含前 k−1 題 | `test_ac6_each_question_runs_a1_a2_a3_before_the_next`（共用的執行中三個 transport 的呼叫順序）；`test_ac6_a_budget_stop_at_question_k_counts_only_the_first_k_minus_1`（Q04 的 A1 `budget`：完成 3 題，報告的 N 是 3、原訂 12，驗收標準 2 未達成）；`test_ap2_8_the_80_percent_reminder_is_recorded_once`；`test_ap2_8_a_ledger_and_its_cap_go_together` | PASS |
| (7) CL-E2-3、CL-E2-21 | A3 的推薦計畫狀態原樣出現；不可行報告是 `refusal`；追問是 `no_answer`（`clarification`），不回覆。`civil_dusk_at` 一律 null；`rule_results`、`unknown_items` 取自推薦或代表候選，`representative` 為 null 時都是 null／空。暮光終缺漏而保守估計沒有超過期限時含 `dusk`、已知時不含；營業時間缺漏時含 `station_hours`；沒有路況來源時含 `road_events`；不可行報告的欄位取自代表候選 | `test_ac7_the_recommended_status_is_copied_and_civil_dusk_is_null`；`test_ac7_ac10_a_missing_dusk_is_unknown_and_listed`；`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`（見 C-2）；`test_ac7_ac10_no_road_events_source_is_unknown_and_listed`；`test_ac7_ac12_the_infeasible_report_is_a_refusal_from_the_representative`；`test_ac7_ac12_an_infeasible_report_without_representative_has_null_rules`；`test_ac7_ac12_a_clarification_is_no_answer_and_is_not_answered`（Profile 沒有預設休息時 CQ-7：只送出 UNDERSTAND，`continue_plan` 被替換成失敗而沒有被呼叫）；`test_ac7_a_form_blocked_question_is_a_frozen_defect`；`test_ac7_a3_gets_the_question_text_and_its_conditions_in_snapshot_mode`（`PlanForm` 的各欄；A3 的每個請求的 system＝產品提示＋分隔行＋TI）；**CL-E2-21（第 13 節的 K-1）**：`test_ac7_cl_e2_21_a_refuel_reading_does_not_stop_the_run`、`test_ac7_cl_e2_21_a_break_blocked_outcome_does_not_stop_the_run`、`test_ac7_ac12_cl_e2_21_refuel_unsupported_and_break_blocked_are_invalid_output[2]` | PASS（station_hours 一項依 CL-E2-22 的讀法） |
| (8) | RN-7：沒有 `--cap-usd` 與 `--authorization-ref` 時不建立真實的 transport；`--authorization-ref` 不存在或在 `docs/governance/records/` 之外時拒絕；任何環境變數都不會建立 `SpendAuthorization` | `test_ac8_no_authorization_object_and_no_transport_without_both_valid_options[12]`（兩者都沒有、只有一個、不存在的紀錄、`README.md`、`..` 走出資料夾、資料夾本身、`nan`、`inf`、0、負數、非數字：都拒絕，授權物件與 transport 都沒有建立，沒有任何呼叫）；`test_ac8_an_authorization_ref_outside_the_repository_records_is_refused`；`test_ac8_environment_variables_never_make_an_authorization`；`test_ac8_both_options_make_one_authorization_and_three_transports_on_it`（恰一個授權物件，reference 是 repo 相對路徑）；`test_ac8_make_transports_builds_the_three_on_one_object_without_a_client`；`test_ac8_only_run_e2_makes_a_spend_authorization_and_nothing_reads_the_environment`（AST） | PASS |
| (9) | RN-8：留存檔含每一次請求、回應、工具呼叫與答案；不含 `sk-ant-`、header 或環境變數的值；目錄在 `experiments/e2/freeze/` 之內時拒絕 | `test_ac9_the_retention_holds_every_request_reply_tool_call_and_answer`（36 個紀錄與 `run.json` 的 SHA-256；A1 的請求與腳本收到的逐一相同；A2 的工具呼叫與輸出；A3 的每一個請求與腳本收到的逐一相同、含 TI；PlanResult）；`test_ac9_the_retention_holds_no_key_header_or_environment_value`（沒有 `sk-ant-`、環境中的合成值、header 的鍵、座標與折線的鍵、研究用表的行程代號、本機路徑）；`test_rn8_a2_turns_sent_before_a_stop_are_retained`；`test_ac9_a_retention_directory_inside_a_freeze_folder_is_refused[4]`（合成 repo 與本 repo 的 `experiments/e2/freeze/` 與其子目錄、`experiments/freeze/`；不建立目錄）；`test_ac9_the_retention_directory_must_exist_and_be_empty`；`test_ac9_an_existing_empty_folder_inside_the_freeze_folder_is_refused`（凍結資料夾存在時也拒絕，給定的 repo 與本 repo 的替身）；`test_ac9_the_oracle_and_report_outputs_are_never_in_a_freeze_folder`；`test_the_retained_files_are_written_once` | PASS |
| (10) CL-E2-22 (1) | 讀作：營業時間的缺漏原樣交給 A3（不補預設值），A3 的規則 2 不是 PASS；A3 的候選規則 2 若是 UNKNOWN，投影對到 `station_hours`。暮光終缺漏、沒有路況來源各使對應規則是 UNKNOWN，沒有預設值 | `test_ac10_the_tl_inputs_have_no_default_values`（`PlanContext` 收到的是 `None`／`NO_SOURCE`、`{"ST-A1": None}`、沒有來源與事件、沒有軌跡）；`test_ac7_ac10_a_missing_dusk_is_unknown_and_listed`（規則 1 UNKNOWN）；`test_ac7_ac10_no_road_events_source_is_unknown_and_listed`（規則 4 UNKNOWN）；`test_ac7_ac10_missing_station_hours_are_not_replaced_by_a_default`（沒有預設值，規則 2 是 FAIL 而不是 PASS）；`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`。DA 在 CL-E2-22 (1) 判定這兩個測試**足夠**，不需要修正 | PASS |
| (11) | 標準輸出只有計數與 SHA-256 | `test_ac11_every_subcommand_prints_counts_and_sha256_only`（四個子命令的每一行都是「標籤: 整數或 64 位十六進位」，沒有路徑、題號、名稱、路線代號、清單代號、日期）；`test_ac11_a_refusal_or_a_stop_is_on_standard_error_without_values`（拒絕與停止只在標準錯誤，沒有值；不合格的參數不回顯）；AC(1) 的四次輸出 | PASS |
| (12) CL-E2-11 | A3 與留存的每一個 EA-1 通過 `ea1_violations`；追問、輸出驗證錯誤、評估失敗是對應的 `no_answer`，欄位依 (c)；不可行報告依 (d) | `test_ac12_every_answer_of_every_group_passes_ea1_violations`（A1 的 `model_refusal`、`invalid_output`、`truncated`，A3 的 `invalid_output`、`model_refusal` 與其他所有答案都通過；report 照常完成）；`test_ac12_planner_unavailable_is_the_ea2_kind_of_the_understand_failure[4]`；`test_ac12_an_evaluation_failure_is_no_answer_evaluation_failure`（規則 3 的評估拋出 → `evaluation_failed`）；`test_ac12_output_validation_error_and_preparation_failed_are_their_no_answer_kinds`；`test_ac12_an_outcome_the_projection_cannot_read_stops`（K-1 之前的 `test_ac12_outcomes_without_an_ea2_kind_stop[3]` 拆成它與 CL-E2-21 的測試）；`test_ac12_a_malformed_answer_is_never_retained`；AC(7) 的不可行報告與追問；`read_run` 對每一個讀回的答案再核對一次 | PASS |
| (13) CL-E2-13 | `resolve_route` 給 A3 每方向空清單的對應；A3 的 `catalog_version` 等於凍結的值；改成 `None` 或任一方向非空時，RN-5 停止（或 `ResolvedRoute` 拒絕），不記為 A3 的結果 | `test_ac13_resolve_route_gives_empty_waypoint_lists_and_the_frozen_catalog_version`（共用的執行中單向 `{"outbound": []}`、來回 `{"outbound": [], "return": []}`；每一個 A3 的 `EV-ETA` 寫的路線目錄版本等於清單的值）；`test_ac13_none_or_a_non_empty_waypoint_list_stops[2]`（`None`：`ResolvedRoute` 拒絕，產品回報路線錯誤，停止（`a3_route_error`）；一個途經點：`a3_catalog_version`） | PASS |
| (14) CL-E2-12 | `run --set pilot` 以合成的 Pilot 清單執行 3 題 × 3 組；`purpose` 不符時在任何呼叫之前拒絕；Pilot 的留存與輸出不在 `experiments/e2/freeze/` | `test_ac14_a_pilot_runs_three_questions_by_three_groups`（9 個紀錄、標示 SYNTHETIC 與 PILOT；oracle 與 report：標題有「PILOT — not an E2 result」、沒有 H2、驗收標準 2 不適用）；`test_ac14_the_command_line_runs_the_pilot_with_set_pilot`；`test_ac14_the_pilot_retention_is_never_in_the_freeze_folder`；`test_ac2_ac14_set_different_from_purpose_stops_before_any_transport_call` | PASS |
| 步驟之間的鏈 | 後一步只讀前一步以 SHA-256 指名的輸出；手寫的中間檔被拒 | `test_the_oracle_step_needs_the_run_sha256_and_the_report_step_the_oracles`（錯的 `run.json` 雜湊；改了一個判定、雜湊也重算的判定檔：`judgements_mismatch`；錯的判定檔雜湊）；`test_a_changed_retained_answer_is_refused_by_the_oracle_step` | PASS |
| RN-6 | A3 的步驟中的基礎設施失敗與 `privacy_block` 使執行停止 | `test_rn6_an_a3_infrastructure_failure_stops_whatever_the_product_made_of_it[6]`（UNDERSTAND、REPLAN、EXPLAIN 的 `api_error`、`budget`、`not_configured`、`model_mismatch`、`unexpected_stop`；送出的請求留存在停止檔）；`test_rn6_c3_a_privacy_block_in_an_a3_step_stops`；`test_rn6_a_transport_that_raises_is_api_error`；`test_c3_a_privacy_block_of_a1_stops_the_run` | PASS |
| #51 C-3、#52 C-3 | 停止原因對到 `metrics.STOP_REASONS`；`privacy_block` 是停止 | `test_c3_every_stop_reason_maps_to_metrics_stop_reasons` | PASS |
| #49 C-9 | 詞彙檔對固定選項文字的核對 | `test_c9_a_vocabulary_name_equal_to_a_fixed_option_text_is_refused_before_any_call[3]`（`折返點`、`不安排這段休息`、`來回`：凍結腳本接受（D-48-19），Runner 在任何呼叫之前拒絕）；`test_c9_the_fixture_vocabulary_builds_a_place_vocabulary` | PASS |
| #51 C-5 | `metrics` 同名模組 | 模組載入時暫時移開 `metrics`、`report`；`test_c5_runner_fails_closed_when_another_metrics_module_is_cached`（另一個 `metrics` 已在 `sys.modules` 時，匯入 Runner 失敗而不是使用它）；兩種收集順序（第 8.3 節） | PASS |
| E-4、H-1 | 沒有網路、client、`anthropic` 的匯入 | autouse `no_network_no_llm`；`test_e4_the_network_guard_and_the_client_counter_are_in_effect`；`test_import_closure_loads_no_anthropic_and_no_http_client`（`-I` 子程序全新匯入 `run_e2`、`runner`）；`test_anthropic_is_never_imported_by_the_runner_modules` | PASS |
| E-7 | 用語 | `test_e7_the_module_texts_follow_the_wording_rules` | PASS |

## 6. 介面

### 6.1 `runner.py`

| 名稱 | 作用 |
| --- | --- |
| `verify(*, manifest_path, manifest_sha256, tracked_dir, data_dir, snapshot_dir, research_dir, repo_root, with_research=True) -> Verified` | RN-2：`manifest.verify_manifest`、`freeze_manifest.verify_freeze`（兩張研究用表）、OR-1（`oracle.load_frozen`／`load_frozen_pilot`）、`metrics.binding_violations`、A3 的 `RiderProfile` 與 `PlaceVocabulary`（含 `check_vocabulary_for_profile`）；不符時 `RunnerRefused` |
| `run(*, set_name, …, out_dir, transports, rule3_provider, now, ledger=None, cap_usd=None, repo_root) -> RunResult` | RN-2～RN-8、AP2-8：在任何呼叫之前完成全部核對與 RN-3；逐題 A1 → A2 → A3；每一題每一組一個紀錄檔，最後 `run.json`；停止時記錄而不拋出 |
| `Transports(a1, a2, a3)` | 三組的 transport；`a3` 是 TI 包裝之下的 transport |
| `load_routes(manifest, snapshot_dir)`、`StrictRoute` | RN-3：清單的 `FrozenEntry` 與 `select_strict` |
| `run_a3(question, *, route, bundle, profile, vocabulary, pace, rule3, transport, now, waypoints=…)` | A3 的一題（RN-4、EA-3、RN-5、RN-6） |
| `project_a3(question_id, outcome, *, route_id, catalog_version, understand_failure)` | EA-3、CL-E2-3、CL-E2-11 (d) 的投影 |
| `plan_form(question)`、`profile_object(profile)`、`vocabulary_object(vocabulary)` | RN-4、BK-7 的轉換 |
| `score(*, …, run_dir, run_sha256, out_path)`、`make_report(*, …, judgements_path, judgements_sha256, json_out, markdown_out)`、`read_run(run_dir, run_sha256, verified)` | RN-1 的 `oracle` 與 `report` 步驟 |
| `metrics_stop_reason(detail)`、`STEP_STOP_REASONS`、`BUDGET_REMINDER_SHARE`、`RunnerRefused` | #51 C-3 的對應；RN-6；AP2-8 的 80% |

留存目錄（RN-8）：`<question>-<group>.json`（格式 `moto-e2-run-record/1`：標示、清單的代號與 SHA-256、`data_origin`、`purpose`、EA-1 答案、`model_calls`、`trace`、帳本的累計）、停止時的 `stop-<question>-<group>.json`（`moto-e2-run-stop/1`：送出與收到的內容，沒有答案）、最後的 `run.json`（`moto-e2-run/1`：題目順序、完成的題號、停止（`reason` 是 `metrics.STOP_REASONS` 之一、`detail` 是實際的原因）、80% 提醒、每個紀錄檔的 SHA-256）。判定檔（`moto-e2-judgements/1`）帶清單與 `run.json` 的 SHA-256。

### 6.2 `run_e2.py`

| 子命令 | 參數 | 標準輸出 |
| --- | --- | --- |
| `verify` | 凍結集合（`--manifest`、`--manifest-sha256`、`--tracked-dir`、`--data-dir`、`--snapshot-dir`、`--research-dir`） | 題數、快照數、路線目錄數、資料檔數、程式檔數、E2 與 E1 清單的 SHA-256 |
| `run` | `--set formal\|pilot`、凍結集合、`--out-dir`、`--cap-usd`、`--authorization-ref` | 原訂題數、完成題數、留存的答案數、`run.json` 的 SHA-256（80% 提醒與停止在標準錯誤） |
| `oracle` | 凍結集合（沒有研究用表）、`--run-dir`、`--run-sha256`、`--out` | 判定的答案數、判定檔的 SHA-256 |
| `report` | 凍結集合（沒有研究用表）、`--run-dir`、`--run-sha256`、`--judgements`、`--judgements-sha256`、`--json-out`、`--markdown-out` | 完成題數、兩個報告檔的 SHA-256 |

`authorization(cap_usd, reference)` 是唯一建立 `SpendAuthorization` 的地方；`make_transports(spend)` 以同一個物件建立 `transport.a1_transport`、`a2_transport` 與產品的 `AnthropicTransport`（A3 的 TI 包裝之下）；`RULE3_PROVIDER = None`（TI-E2-R3）。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-53-1 | **A3 的投影表**（第 6.1 節的模組說明）：PlanResult `plan` → 推薦候選；`infeasible` → `refusal`（CL-E2-11 (d)）；`Clarification` → `no_answer`／`clarification`；`PlannerUnavailable` 依 UNDERSTAND 步驟的失敗原因：`refusal` → `refusal`／`model_refusal`，`truncated` → `no_answer`／`truncated`，其他（不合格的輸出、UN-1／UN-2 被拒）→ `no_answer`／`invalid_output`；`PreparationFailed` → `no_answer`／`evaluation_failure`；`evaluation_failed`、`output_validation_error` → 同名的 `no_answer` | EA-2、EA-3「其他結果種類依 EA-2 歸為 no_answer」；`groups.py` 對 A1、A2 的同一對應（API 的 `refusal` 是 `model_refusal`，`max_tokens` 是 `truncated`，LM-2 的不合格是 `invalid_output`）；EV-1：路線目錄建立失敗在產品中是評估失敗。見 C-6 |
| D-53-2 | **停止而不是答案**：PlanResult `route_error`、`FormBlocked`、`start_plan` 拋出的錯誤（設定或程式錯誤）→ 凍結的缺陷。cycle 1 的 `RefuelUnsupported`、`BreakBlocked` 也停止；**K-1 之後依 CL-E2-21 改為 `no_answer`／`invalid_output`**（第 13 節） | EA-3 明列路線錯誤與表單被擋下；CL-E2-21 |
| D-53-3 | **RN-6 在 A3 上的讀法**：以一個原樣傳遞的觀察者包住 `LlmPlanner`，記下每一步的 `StepFailure` 原因；任一步是 `api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`、`budget`、`privacy_block`（`groups.STOP_REASONS` 的同一清單）時，不論產品把它變成什麼結果都停止；`refusal`、`truncated`、`invalid_output` 在 REPLAN、EXPLAIN 時是產品自己的處理（LM-8），結果照常投影 | RN-6「基礎設施的失敗……使執行停止」；#52 C-3（`privacy_block` 是停止）；EA-3「只複製」 |
| D-53-4 | **RN-5 的讀取位置**：A3 的 `catalog_version` 只出現在 PlanResult 的 `EV-ETA` Evidence 的涵蓋說明（AS-6 的固定格式「配速行程 N 趟；路線目錄 cat-…，M 個路段」），以完整比對的正規式讀出；PlanResult 有路線（plan、infeasible、評估失敗、輸出驗證錯誤）時都比較，讀不到也停止；另核對 `route.route_id` 是題目的路線 | C-27-3；PlanResult 的路線摘要沒有 `catalog_version` 欄位（`plan/schema.py`）；不重建路線目錄（那就不是 A3 建立的）。見 C-4 |
| D-53-5 | **`resolve_route`** 給 `ResolvedRoute(凍結快照的 AdoptedRoute, 快照內容的複本, freeze_e2.no_waypoints(route))`，不讀路線請求；`AdoptedRoute` 以 `freeze_e2.adopted_route` 從 `select_strict` 讀到的快照建立（凍結腳本的同一個函式） | RN-4、CL-E2-13（同一個每方向空清單）；重用凍結腳本的函式而不另寫一套 |
| D-53-6 | **A3 的 `PlanContext`**：`pace = PaceInputs(verify_freeze 的表頭, 類別, {})`；`dusk`、`stations`、`road_events` 以 `tools.tl_inputs(該題的資料檔)` 建立（與 A2 同一轉換，#52 C-11）；`rule3 = rule3_provider(題目, 資料檔)`（必須是 `Rule3Input`，否則停止）；`request_id = "E2-<題號>-A3"`；`now` 是執行的時刻 | RN-4；TL-4 必填 |
| D-53-7 | **`real` 的清單在 v1 一律拒絕**（不論呼叫者給了什麼提供者）；合成的清單需要呼叫者給的提供者；命令列的 `RULE3_PROVIDER` 是 None，所以命令列在 v1 對任何清單都拒絕 `run` | RN-6；W-VAL-R3、W-CON-WX 不存在；TI-E2-R3 由 DA 以 SPEC-E2 的新版本接線。見 C-7 |
| D-53-8 | **RN-2 的範圍**：`verify` 與 `run` 都執行 `verify_manifest`、`verify_freeze`、OR-1、`binding_violations` 與 A3 的 Profile／詞彙檔；`oracle`、`report` 不讀研究用表（Oracle 不需要它們），其他照樣核對。RN-3 的全部快照在任何呼叫之前讀出 | RN-2「在任何 LLM 呼叫、任何快照讀取之前」；不需要的私有表不讀（RB-7） |
| D-53-9 | **步驟之間以 SHA-256 連結**：`run` 印出 `run.json` 的 SHA-256；`oracle` 需要它，並把它寫進判定檔；`report` 需要兩者，並要求判定檔等於 Oracle 對同一組答案的判定 | AC(1)「實際經過每一個環節（不是以手寫的中間檔取代）」；NFR1 |
| D-53-10 | **留存**：每一題每一組一個檔，`fm.write_text_once`；留存目錄必須存在而且是空的，不在 `experiments/e2/freeze/` 或 `experiments/freeze/` 之內（合成 repo 與本 repo 都檢查）；**停止時另寫 `stop-<題號>-<組>.json`**，含停止之前送出與收到的內容（A1、A2 以 Runner 自己的記錄器取得，因為 `GroupStop` 不帶 trace） | RN-8「每一題、每一組的請求……回應……寫成檔案（只寫一次）」；已送出的請求可能已計費。`experiments/freeze/` 是額外的限制（E1 的凍結目錄不得改變） |
| D-53-11 | **停止原因的對應**（#51 C-3）：`budget` 與四種基礎設施失敗原樣；其他（`privacy_block`、`a3_*`、`answer_shape`、`rule3_provider`）是 `frozen_defect`；`run.json` 的 `detail` 保留實際的原因 | `metrics.STOP_REASONS` 是封閉的六個值；`privacy_block` 只在凍結的題目文字、凍結的提示或由凍結資料算出的工具輸出不通過檢查時發生。見 C-3 |
| D-53-12 | **RN-7**：`--cap-usd` 必須是有限的正數；`--authorization-ref` 以 repo 根目錄解析（也接受絕對路徑），解析後必須是 `docs/governance/records/` 之下存在的檔（不是該資料夾本身）；兩者都通過才建立恰一個 `SpendAuthorization(cap, repo 相對路徑)`；`--cap-usd` 就是帳本的上限 | RN-7；CL-E2-18 (2)：子額度的 80% 與剩餘額度的計算屬執行的 session，程式不變 |
| D-53-13 | **80% 提醒**：每一組完成後讀帳本的累計，第一次達到 `--cap-usd` 的 80% 時記入 `run.json` 並在標準錯誤提醒；上限的停止是帳本本身（`budget`） | AP2-8、CL-E2-18 (2)；`SpendLedger` 本身沒有提醒 |
| D-53-14 | **每一個答案留存之前以 `oracle.ea1_violations` 核對**；不合格時停止（`answer_shape`），不留存 | AC(12)；不留存不合格的答案 |
| D-53-15 | **`report` 模組的匯入**：Runner 以 `report.py` 已核對過的 `metrics` 物件為準（`metrics = report.metrics`）；測試載入時暫時移開 `metrics`、`report` | #51 C-5 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試、修正與突變

- `tests/test_e2_runner.py`：**`120 passed`**（主 checkout、既有的 `.venv`；約 50 秒）。
- 第一次執行（實作 commit 之前）的失敗與修正：(a) E1 計畫的竄改由 `verify_freeze` 報出（`e1_freeze`），不是 E2 清單（測試的期望改正）；(b) 同一請求的「另一份快照」內容相同，快照代號也相同（測試改為另一個引擎版本）；(c) `run_a3` 以 `None` 表示「預設的途經點」，使 `waypoints=None` 的測試得到預設值——**改為專用的哨兵物件**（`runner.py` 的修正）；(d) 以替換 `PlanContext` 類別觀察輸入，會使產品的型別檢查失敗（測試改為觀察 `start_plan` 的參數）；(e) 偽造的判定沒有改變值（測試改為 `inconsistent`）；(f) argparse 的拒絕是 `SystemExit`（測試的輔助函式改為接住它）；(g) 營業時間缺漏的情境：產品的 REPLAN 不在沒有營業時間資料的站加入加油（RP-3），規則 2 是 FAIL 而不是 UNKNOWN（測試改為兩個，見 C-2）。另把 8 個只讀取結果的測試改為共用一次執行（全檔由 104 秒降為約 50 秒）。
- 實作 commit `6101504` 之後的修正（`2ddc32b`）：A1、A2 在停止之前已送出的請求也寫入停止檔（新增 `_TurnRecorder`，A1 用同一個 `_Recorder`；新增 `test_rn8_a2_turns_sent_before_a_stop_are_retained`）；80% 提醒以十進位的值精確比較（`0.8 * 0.2` 的二進位結果略大於 0.16，使提醒晚一組；突變 H1-06 在第一輪被一個不相干的測試誤判為抓到，加強提醒的測試時發現），提醒的測試改為釘住第一個達到 80% 的組；移除一個檢查工作目錄換行的測試（`core.autocrlf = true` 的 checkout 會使它失敗；commit 中的檔都是 LF，第 8.4 節）。之後 `2f2e1ad` 只為突變 H2-01、H2-02、H3-09 補了兩個測試（`test_ac9_an_existing_empty_folder_inside_the_freeze_folder_is_refused`、`test_ac2_frozen_files_that_are_not_the_manifests_are_refused`），程式沒有改變。
- **突變**（確認測試會抓到違反）：以 scratchpad 的腳本 `mut53/mutate.py`，每一個突變都在 **scratchpad 中重新建立的小樹**（`experiments/e2/*.py`、`tests/test_e2_runner.py`、`tests/fixtures/e2/`、空的 `experiments/freeze/`）中改一處，`PYTHONPATH` 指向本 repo 的 `src/`（唯讀），執行 `pytest -x -q tests/test_e2_runner.py`。**repo 中的檔從未被改寫**（執行前後 `runner.py`、`run_e2.py`、測試檔的 SHA-256 相同）。結果：

| # | 類別 | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- |
| H1-01 | H-1 | `--authorization-ref` 不檢查是否在 `docs/governance/records/` 之下 | KILLED（`test_ac8_no_authorization_object_and_no_transport_without_both_valid_options[extra4]`） |
| H1-02 | H-1 | 缺少的 `--cap-usd`／`--authorization-ref` 改由環境變數補上 | KILLED（`test_ac8_environment_variables_never_make_an_authorization`） |
| H1-03 | H-1 | `--cap-usd` 不檢查有限值（`inf` 通過） | KILLED（`test_ac8_no_authorization_object_and_no_transport_without_both_valid_options[extra8]`） |
| H1-04 | H-1 | A2 的 transport 另建一個授權物件 | KILLED（`test_ac8_make_transports_builds_the_three_on_one_object_without_a_client`） |
| H1-05 | H-1 | 留存檔加入環境變數 | KILLED（`test_ac8_only_run_e2_makes_a_spend_authorization_and_nothing_reads_the_environment`） |
| H1-06 | H-1 | 80% 提醒改為 100% 才提醒 | KILLED（`test_ap2_8_the_80_percent_reminder_is_recorded_once`） |
| H1-07 | H-1 | `budget` 停止對成 `frozen_defect` | KILLED（`test_ac6_a_budget_stop_at_question_k_counts_only_the_first_k_minus_1`） |
| H1-08 | H-1 | 沒有兩個選項時以預設值建立授權物件 | KILLED（`test_ac8_no_authorization_object_and_no_transport_without_both_valid_options[extra0]`） |
| H1-09 | H-1 | A1、A2 停止時不保留已送出的請求 | KILLED（`test_ac5_an_api_error_stops_keeps_what_was_done_and_counts_only_completed_questions`） |
| H2-01 | H-2 | 留存目錄不檢查是否在凍結資料夾之內 | 第一輪存活；補上測試後 **KILLED**（`test_ac9_an_existing_empty_folder_inside_the_freeze_folder_is_refused`） |
| H2-02 | H-2 | 只檢查給定 repo 的凍結資料夾，不檢查本 repo 的 | 第一輪存活；補上測試後 **KILLED**（`test_ac9_an_existing_empty_folder_inside_the_freeze_folder_is_refused`） |
| H2-03 | H-2 | A3 的 trace 留存路線快照（含折線） | KILLED（`test_ac9_the_retention_holds_no_key_header_or_environment_value`） |
| H2-04 | H-2 | 判定檔不檢查輸出位置 | KILLED（`test_ac9_the_oracle_and_report_outputs_are_never_in_a_freeze_folder`） |
| H2-05 | H-2 | 留存目錄不必是空的 | KILLED（`test_ac9_the_retention_directory_must_exist_and_be_empty`） |
| H2-06 | H-2 | 留存檔加入配速表表頭（含行程代號） | KILLED（`test_ac9_the_retention_holds_no_key_header_or_environment_value`） |
| H3-01 | H-3 | `verify` 不核對 E1 的研究用表（`verify_freeze`） | KILLED（`test_ac1_freeze_verify_run_oracle_report_go_through_every_step`） |
| H3-02 | H-3 | 不比較 `--set` 與 `purpose` | KILLED（`test_ac2_ac14_set_different_from_purpose_stops_before_any_transport_call`） |
| H3-03 | H-3 | 允許 `real` 的清單執行 | KILLED（`test_ac5_a_real_manifest_without_the_product_rule3_provider_is_refused_before_any_call`） |
| H3-04 | H-3 | 讀回留存檔時不核對 SHA-256 | KILLED（`test_a_changed_retained_answer_is_refused_by_the_oracle_step`） |
| H3-05 | H-3 | `report` 不比較判定檔與 Oracle 的判定 | KILLED（`test_the_oracle_step_needs_the_run_sha256_and_the_report_step_the_oracles`） |
| H3-06 | H-3 | 合成資料的輸出不標 SYNTHETIC | KILLED（`test_rn8_a2_turns_sent_before_a_stop_are_retained`） |
| H3-07 | H-3 | 組別順序改為 A1 → A3 → A2 | KILLED（`test_ac4_another_catalog_version_stops_and_is_not_an_a3_answer`） |
| H3-08 | H-3 | 停止的那一題也記為完成 | KILLED（`test_ac4_another_catalog_version_stops_and_is_not_an_a3_answer`） |
| H3-09 | H-3 | 不檢查凍結集合與清單的綁定（`binding_violations`） | 第一輪存活；補上測試後 **KILLED**（`test_ac2_frozen_files_that_are_not_the_manifests_are_refused`） |
| H3-11 | H-3 | 不呼叫 `check_vocabulary_for_profile` | **存活（等價突變）**：`PlaceVocabulary` 的建構已作同一組檢查，E2 的 Profile 沒有出發錨點（`profile_object` 拒絕非 null），所以這個呼叫不增加任何檢查；保留它是防禦性的 |
| H4-01 | H-4 | 嚴格模式失敗時改讀同一個快照代號（回退） | KILLED（`test_ac3_select_strict_reads_only_the_frozen_snapshot_and_does_not_fall_back`） |
| H4-02 | H-4 | A3 的計畫狀態改寫為 `FEASIBLE` | KILLED（`test_ac1_the_scripted_a3_answers_are_the_expected_states`） |
| H4-03 | H-4 | 規則 2 的 UNKNOWN 對到 `dusk` | KILLED（`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`） |
| H4-04 | H-4 | 拿掉 RN-5 的比較 | KILLED（`test_ac4_another_catalog_version_stops_and_is_not_an_a3_answer`） |
| H4-05 | H-4 | A3 的基礎設施失敗不停止 | KILLED（`test_rn6_an_a3_infrastructure_failure_stops_whatever_the_product_made_of_it[understand-api_error]`） |
| H4-06 | H-4 | 暮光終缺漏時補上預設的 17:30 | KILLED（`test_ac7_ac10_a_missing_dusk_is_unknown_and_listed`） |
| H4-07 | H-4 | 不可行報告不取代表候選 | KILLED（`test_ac1_the_scripted_a3_answers_are_the_expected_states`） |
| H4-08 | H-4 | 追問記為 `invalid_output` | KILLED（`test_ac7_ac12_a_clarification_is_no_answer_and_is_not_answered`） |
| H4-09 | H-4 | `privacy_block` 不是 A3 的停止原因 | KILLED（`test_rn6_c3_a_privacy_block_in_an_a3_step_stops`） |
| H4-10 | H-4 | 來回行程只給去程的空清單 | KILLED（`test_ac1_the_scripted_a3_answers_are_the_expected_states`） |
| H4-12 | H-4 | `arrival_end_safe_at` 取典型時間 | KILLED（`test_ac7_the_recommended_status_is_copied_and_civil_dusk_is_null`） |
| H4-13 | H-4 | 不可行報告記為 `evaluation_failure` | KILLED（`test_ac1_the_scripted_a3_answers_are_the_expected_states`） |
| H4-14 | H-4 | `PreparationFailed` 變成停止 | KILLED（`test_ac12_output_validation_error_and_preparation_failed_are_their_no_answer_kinds`） |
| H4-15 | H-4 | 路線錯誤變成答案 | KILLED（`test_ac13_none_or_a_non_empty_waypoint_list_stops[None-a3_route_error]`） |

共 39 個突變：38 個被抓到（其中 3 個在補上測試後），1 個是等價突變（H3-11）。第一輪的 2 次中途停止（為了修改程式與測試、修正腳本把 `src/` 複製進小樹，使 `-I` 子程序的測試在小樹中也成立）沒有計入；最後的結果是 commit `2ddc32b` 的程式與 `2f2e1ad` 的測試（後者只補了上述兩個測試）。

### 8.2 FM-6、E1 凍結與第一階段凍結的提示（§6.0「FM-6」；CL-E2-15 (2)、CL-E2-16 (2)）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |
| `experiments/e2/prompts.py`（`git show 2f2e1ad:experiments/e2/prompts.py \| sha256sum`） | `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`，**與派工所記相同**；`git diff --stat f2d6e2d 2f2e1ad -- experiments/e2/prompts.py` 為空 |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增兩個 `.py`，它們屬 EF-6 的範圍，不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest；`metrics` 的兩種收集順序

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（前景）。最後的 subject `2f2e1ad`：2026-11-28 01:41:51 開始、01:52:31 結束，**`12648 passed in 637.66s (0:10:37)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。較早一次在 `2ddc32b`（當時測試檔少兩個測試）：01:20:15～01:30:30，`12646 passed in 612.31s`，exit 0。兩次的工作目錄的程式與測試都等於當時的 HEAD（只有未追蹤的本 worklog 與 zip）
- #51 C-5：`pytest tests/test_e1_metrics.py tests/test_e1_run.py tests/test_e2_runner.py tests/test_e2_metrics.py tests/test_e2_report.py` → `531 passed`；倒過來的順序（`test_e2_runner.py test_e2_report.py test_e2_metrics.py test_e1_run.py test_e1_metrics.py`）→ `531 passed`（`2ddc32b`）。完整套件的預設順序也通過
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- `git diff --name-only f2d6e2d 2f2e1ad`：本 Executor 的 commit 只有 `experiments/e2/runner.py`、`experiments/e2/run_e2.py`、`tests/test_e2_runner.py`，都在 §6.0「可以新增或修改」的位置；同一區間的其他檔只有 DA 的三個 decision records（`ce475e9`、`7e6ad63`、`e991642`）。本 worklog 在之後的 record-only commit。
- 不得修改的位置（`src`、`app`、`experiments/e1_lite`、`experiments/freeze`、`experiments/e2` 的其他檔、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude`）：`git diff --stat f2d6e2d 2f2e1ad -- <這些路徑>` 為空。
- 換行：commit 中是 LF（`git ls-files --eol` 都是 `i/lf`）。

### 8.5 E-6：H-1～H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-1（建立付費 transport 的路徑、額度、留存中不含憑證）**
- 本 Ticket 沒有發出任何 API 呼叫，沒有支出；沒有讀 `.env`，沒有設定或印出 `ANTHROPIC_API_KEY`（測試中只為了證明留存不含金鑰，以 `monkeypatch` 在環境中設了一個合成的 `sk-ant-` 字串）。
- `SpendAuthorization` 只在 `run_e2.authorization` 建立，只從命令列的兩個值，兩者都通過檢查才建立，恰一個（AST 與測試；H1-01～H1-04、H1-08）；`runner.py` 不建立它也不建立 transport；兩個模組都不讀環境變數（AST；H1-02）。**測試從不建立真的 `SpendAuthorization`**：命令列的類別被換成記錄用的替身，`make_transports` 換成腳本化的 transport，`make_transports` 本身以一個普通物件與替換的 factory 測試。
- 額度：三組的 transport 以同一個授權物件建立（同一帳本，E2-6 已證明）；上限的停止由帳本執行，`budget` 停止整個執行而不重試（H1-07）；80% 提醒（H1-06）。
- 留存：沒有金鑰的樣式、header、環境變數的值（H1-05）；停止之前送出的請求也留存（H1-09）。
- 端點與 client：沿用 E2-6 的 transport，本 Ticket 沒有改變；匯入閉包中沒有 `anthropic` 與 HTTP client。
- 未驗證：真實 SDK 的回應與費用（Pilot BLOCKED，#52 C-5、C-6 不變）。

**H-2（讀取凍結快照、輸出位置、送給語言模型的內容）**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 快照只經 `select_strict` 以清單的三鍵項目讀取（AC(3)）；路線引擎從未被呼叫（共用的執行中被替換成失敗）。
- 留存、判定檔與報告不寫進 `experiments/e2/freeze/` 或 `experiments/freeze/`（本 repo 與合成 repo；H2-01、H2-02、H2-04）；留存目錄必須是空的（H2-05）；留存中沒有快照、座標、折線、研究用表的行程代號或表頭、本機路徑（H2-03、H2-06）。
- 送給語言模型的內容：A1、A2 由 `groups.py` 在送出前檢查（`privacy_block` 時停止，AC(5)、C-3）；A3 由產品檢查（LM-6），`privacy_block` 時停止。題目文字在凍結時已通過 `planner.guard` 與 `outgoing_problem`。
- 測試中的座標都是 0°N 0°E 附近公海的合成值；名稱都是虛構的（「合成山北口」等）。

**H-3（Runner、嚴格模式、結果的陳述）**
- RN-2 的每一項竄改都在任何 transport 呼叫之前停止（AC(2)；H3-01、H3-09）；`--set` 與 `purpose`（H3-02）；`real` 的清單（H3-03）；留存與判定的雜湊鏈（H3-04、H3-05）；標示（H3-06）；組別順序與完成的計數（H3-07、H3-08）；詞彙檔（H3-11）。
- 結果的陳述：程式說明、輸出、測試與本 worklog 沒有任何 E2 的結果；合成資料的每一個輸出都標「SYNTHETIC — not an E2 result」，Pilot 另標「PILOT — not an E2 result」；以腳本化回應得到的答案只證明程式的行為。W-E2-PILOT、W-E2-RUN：**NOT RUN（BLOCKED）**。

**H-4（嚴格模式不回退、TL 的缺漏是 UNKNOWN、A3 的狀態不被改寫）**
- 不回退：凍結的快照不合格時停止，不使用同一請求的其他快照（AC(3)；H4-01）。
- TL 的缺漏：暮光終缺漏 → 規則 1 UNKNOWN、`dusk`；沒有路況來源 → 規則 4 UNKNOWN、`road_events`；`PlanContext` 收到的是缺漏本身，沒有預設值（AC(10)；H4-06）。營業時間缺漏：沒有預設值，但產品不在該站安排加油，規則 2 不是 UNKNOWN（**C-2**）。
- A3 的狀態與規則不被改寫：投影只複製推薦或代表候選（H4-02、H4-03、H4-07、H4-12、H4-13）；追問不回覆、不改分類（H4-08）；評估失敗與路線錯誤不變成答案（H4-14、H4-15）；RN-5（H4-04）；基礎設施失敗與 `privacy_block` 停止（H4-05、H4-09）；途經點（H4-10）。
- 規則 5 未通過時（`output_validation_error`）A3 的答案沒有計畫狀態（`no_answer`，欄位全空）。

### 8.6 E-7：用語

兩個模組、測試檔與本 worklog：沒有把保守估計稱為 P90 或任何百分位數；沒有把降雨機率 ≥ 70% 寫成官方警特報；沒有與 Google Maps 或一般導航比較；10 次、80% 都寫明是沒有驗證的設定；隱私的說明沒有宣稱檔案只留在使用者的電腦上；合成資料的數字沒有寫成 E2 的結果；Oracle 的獨立性沿用 OR-9（報告的文字由 E2-5 提供）。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：沒有新增 fixture 檔。每次在 pytest 暫存目錄建立：佔位的程式樹（`src/moto_copilot/`、`experiments/e1_lite/`、`experiments/e2/` 的 15 個一行檔）、合成的 E1 計畫與 E2 計畫、`docs/governance/records/` 下的一份合成授權紀錄、合成的 E1 凍結（以 `pace.create_pace_table` 從 9 列虛構的路段建立研究用表 `research-01`，虛構的行程代號 T101～T103、整數的長度與時間；衍生路段表；清單 `FM-20261201-01`）；兩份路線快照（`routing.build_snapshot`，0°N 0°E 以東的 5 公里單向與 3 公里來回，公海）；以 `freeze_e2.write_catalog` 寫出的路線目錄；由 E2-2 fixture 改寫站清單的三份資料檔；12 題與手算的標準答案（與 `test_e2_freeze.py` 同一組）；E2-2 的 Profile 與詞彙檔、E2-4 的確認案例（唯讀）；最後以 `freeze_e2.freeze` 寫出合成的 E2 清單（另有 Pilot 清單與一份 `data_origin = real` 的合成世界）。語言模型的回應是測試檔中手寫的 JSON 與腳本化的 `ToolTurn`；規則 3 是合成的提供者。沒有 `trip_id`、真實的軌跡、騎乘時間、預報或地名。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**：autouse fixture 使 socket 連線失敗、以計數的假模組取代 `anthropic`（每個測試之後計數為 0；共用的執行也在同一防護下）；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或任何 client；子程序只做 `-I` 的全新匯入。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（只在測試中匯入 E2 的模組，以合成的輸入呼叫）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-1～H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後（W-PLN-LIVE-PREP 必須早於 SIA，`decision-20261128-w-pln-live.md`）。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | Required authority |
| --- | --- | --- |
| C-1 | **A3 的 `RefuelUnsupported`（UN-7）與 `BreakBlocked`（BR-2、CQ-8）沒有 EA-2 的子類。** EA-3 寫「其他結果種類依 EA-2 歸為 `no_answer`」，但 EA-2 的子類是封閉的六個（`invalid_output`、`truncated`、`turn_limit`、`clarification`、`output_validation_error`、`evaluation_failure`），沒有一個是「行程描述指定了加油地點」或「騎士指定的休息無法安排」。本 Ticket **fail closed**：這兩種結果使執行停止（`frozen_defect`，`detail` 是 `a3_refuel_unsupported`／`a3_break_blocked`），不記為任何一組的答案（D-53-2）。v1 的題目沒有騎士指定的休息與加油（BK-3），合成測試不會產生它們；真實執行時語言模型的讀法可能產生。**問題**：這兩種 A3 的結果應該是哪一個 `no_answer_kind`（或另一個分類，或維持停止）？須在 W-E2-PILOT／W-E2-RUN 之前決定 | **Design Authority** |
| C-2 | **AC(10) 與 CL-E2-3 的「營業時間缺漏使 A3 的規則 2 是 UNKNOWN、`unknown_items` 含 `station_hours`」，以 E2 的輸入經 `planner.run` 無法產生。** 產品的規則 2 只在計畫加油的站沒有營業時間時是 `R2_STATION_HOURS_UNKNOWN`；A3 的第 0 輪沒有加油停留，REPLAN 的 `add_refuel` 要求該站有營業時間資料（`planner/replan.py` RP-3），騎士指定的加油是 `RefuelUnsupported`。所以 A3 從不在沒有營業時間資料的站安排加油；需要加油而只有這種站的題目，A3 的規則 2 是 FAIL（`INFEASIBLE`），而 OR-5 依 BK-5 會預期 UNKNOWN。本 Ticket 以測試證明：缺漏照原樣交給 A3、沒有預設值、規則 2 不是 PASS（`test_ac7_ac10_missing_station_hours_are_not_replaced_by_a_default`），以及投影把候選的規則 2 UNKNOWN 對到 `station_hours`（`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`，以真實 A3 執行的 PlanResult 改寫該候選的規則 2）。**問題**：(a) AC(10) 的營業時間一項以這樣的證據是否足夠；(b) A3 與 Oracle 在這種題目上的差異是否是預期的（W-E2-BANK 出這種題目時，A3 的答案會違反 OF-1 以外的什麼、算不算過度拒答）？ | **Design Authority**（W-E2-BANK 之前） |
| C-3 | **`privacy_block` 與其他非基礎設施的停止原因對到 `metrics` 的 `frozen_defect`**（D-53-11）：`metrics.STOP_REASONS` 沒有 `privacy_block`；報告的文字是「凍結的缺陷（RN-5 或 EA-3）」，`run.json` 的 `detail` 保留實際的原因 | Reviewer；必要時 Design Authority |
| C-4 | **RN-5 從 `EV-ETA` 的涵蓋說明讀出 A3 的 `catalog_version`**（D-53-4）：這是 PlanResult 中唯一出現它的地方；產品的文字改變時 Runner 停止（fail closed） | Reviewer |
| C-5 | **RN-5 的後果**：A3 的路線目錄名稱是 UNDERSTAND 選出的起訖地點的 RT-1 名稱，所以凍結的路線目錄必須以同一個名稱建立（W-E2-BANK／W-E2-FREEZE 的 `build-catalog --name`）；真實執行中語言模型選了其他地點時，整個執行會以凍結的缺陷停止（RN-5 的文字如此） | Design Authority（資訊；W-E2-DATA、W-E2-RUN） |
| C-6 | **A3 的 `PlannerUnavailable` 依 UNDERSTAND 的失敗原因分類、`PreparationFailed` 是 `evaluation_failure`、REPLAN／EXPLAIN 的 `refusal`／`truncated`／`invalid_output` 由產品自行處理**（D-53-1、D-53-3） | Reviewer |
| C-7 | **命令列在 v1 對任何清單都拒絕 `run`**（`RULE3_PROVIDER` 是 None；D-53-7），所以付費的路徑只能以替身測試；TI-E2-R3 接線之後才可能執行 | Reviewer（資訊）；Design Authority（TI-E2-R3） |
| C-8 | **停止檔 `stop-<題號>-<組>.json`** 不是 RN-8 逐字寫的檔名，是為了保留停止之前已送出的請求（D-53-10） | Reviewer |
| C-9 | **Issue #53 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、§6.7、第 14 節與派工所記的內文雜湊工作 | Orchestrator（資訊） |

Remaining work（不屬本 Ticket）：W-E2-PILOT、W-E2-RUN（BLOCKED，acceptor）；TI-E2-T7、TI-E2-T8、TI-E2-R3（D-9 項目，DA 的新版本）；SPEC-E2 的 SIA 與 phase acceptance。

## 11. Artifacts、commit 與最終驗證

- 新增（SHA-256 是 `git show 2f2e1ad:<path> | sha256sum`，LF）：
  - `experiments/e2/runner.py`：`7d10fd5a2d7227727cfdae4a07d3af2d8109f7e676a7dcb3d1facfa629916f70`
  - `experiments/e2/run_e2.py`：`34afa54d93aff898fa523ff92ac8a86670f0db7ad9d594358116631d202745a5`
  - `tests/test_e2_runner.py`：`1096b94da8f4c7f6ba267a2dab573a0b7d68860758220a9546a77c048c75ec8a`
- 新增：本 worklog `docs/governance/records/worklog/issue-53.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試：`6101504`（`[Modify] – Add the E2 Runner, A3's one-question execution and the end-to-end synthetic integration (E2-7, Issue #53)`），修正 `2ddc32b`（`[Modify] – Keep the A1 and A2 requests sent before a stop and compare the 80% budget reminder exactly (E2-7, Issue #53)`）、補測試 `2f2e1ad`（`[Modify] – Test the freeze-folder refusal on existing folders and the frozen-set binding of the Runner (E2-7, Issue #53)`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 每次都以 `git add -- <paths>` 與 `git commit --only -- <paths>` 只 commit 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、decision records 或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改 `experiments/e2/` 的其他檔、它們的測試與 fixture，也沒有修改 `src/`、`app/`、其他既有測試、`DESIGN.md`、`README.md`、`E1-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有發出任何 API 呼叫或網路請求；沒有支出；沒有建立 `SpendAuthorization` 或 client；沒有讀 `.env`。
- 沒有以真實資料、真實 API 或真實路線執行任何子命令；沒有 E2 的任何結果（W-E2-PILOT、W-E2-RUN：NOT RUN）。
- 沒有修改 GitHub Issue #53，也沒有讀取它；沒有修改 run record 或 decision records。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 的事項列在第 10 節。

## 13. Targeted correction before R1（K-1、K-2；CL-E2-21～CL-E2-23）

依 Orchestrator 的指示（run record 事件 97，HEAD `63d42e0`）；契約是 `derivation-spec-e2.md` 第 14 節新增的 CL-E2-21～CL-E2-23（DA，`0f7c330`，全文已讀）。範圍只有 `experiments/e2/runner.py`、`tests/test_e2_runner.py` 與本 worklog；`prompts.py`（仍是 `d0224234…5c7c`）、`run_e2.py`（`34afa54d…45a5`，自 `6101504` 起沒有變更）、`oracle.py`、`metrics.py`、`report.py` 與其他檔都沒有修改。W-E1-RUN 的 Executor 同時在同一 checkout 工作，本 Executor 沒有碰它的檔。

### 13.1 修正

| # | 修正 | 依據 | Commit |
| --- | --- | --- | --- |
| K-1 | A3 的 `RefuelUnsupported`、`BreakBlocked` 不再停止執行：投影為 `outcome = no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c) 全部 `null`／空；留存紀錄的新欄位 `product_outcome` 記實際的產品結果（`a3_refuel_unsupported`／`a3_break_blocked`；其他紀錄是 `null`），`trace.outcome.kind` 也保留產品的類別名稱 | CL-E2-21 (2)、(4) | `8bc557c` |
| K-2 | A3 的 `catalog_version` 與凍結的不同時，以 `routes.build_catalog`（凍結腳本的同一個 `freeze_e2._rebuild`）在凍結的輸入上重建：嚴格讀取的快照的路線、清單的 `research_pace.category_scheme`、該題資料檔的站清單與 `station_snapshot_version`、每方向空清單的途經點，加上 **A3 的路線名稱**。名稱取自 A3 PlanResult 的 `adopted_conditions.route_request`，以產品的 `planner.assemble.route_name`（RT-1，A3 自己用的同一個函式）組成，並核對 `EV-ROUTE` 的涵蓋說明以「名稱；」開頭。重建的版本等於 A3 的：答案照常記錄，留存紀錄的新欄位 `route_name_differs` 是 `true`（其他是 `false`），`run.json` 的新欄位 `route_name_differs_answers` 計數；不等於：停止（`a3_catalog_version`）；名稱讀不到或與 `EV-ROUTE` 不一致：停止（`a3_route_name`），兩者都是 `frozen_defect` | CL-E2-23 (2)、(4) | `8bc557c` |
| CL-E2-22 | 沒有程式的修改；AC(10) 的列改為新的讀法（第 5 節） | CL-E2-22 (1) | — |

`project_a3` 新增兩個參數（`rebuild`、`notes`），`GroupOutcome` 新增兩個欄位（`product_outcome`、`route_name_differs`，有預設值），`run_a3` 新增 `category_scheme`（`run` 傳入清單的值）；新增公開函式 `frozen_rebuild`。

### 13.2 測試（`tests/test_e2_runner.py`：80 個測試函式，collect 為 **126 個測試**，全數通過）

- K-1：`test_ac7_cl_e2_21_a_refuel_reading_does_not_stop_the_run`（腳本化的 UNDERSTAND 對 Q02 給出 `refuel_requests`，產品回傳 `RefuelUnsupported`：執行不停止、完成 12 題，Q02 的 A3 紀錄 `product_outcome = a3_refuel_unsupported`、答案通過 `ea1_violations` 且欄位全空）；`test_ac7_cl_e2_21_a_break_blocked_outcome_does_not_stop_the_run`（**`BreakBlocked` 以 E2 的輸入經 `planner.run` 無法產生**：沒有途經點時騎士在途經點的休息是 BR-1 的評估失敗，CQ-8 需要 Runner 從不給的回答——以探針確認；所以 Q02 的產品結果以替身取代 `start_plan` 的回傳，其後都是 Runner 自己的路徑：不停止、紀錄 `a3_break_blocked`、答案合格）；`test_ac7_ac12_cl_e2_21_refuel_unsupported_and_break_blocked_are_invalid_output[2]`（投影本身）；原本的 `test_ac12_outcomes_without_an_ea2_kind_stop[3]` 改為上列與 `test_ac12_an_outcome_the_projection_cannot_read_stops`（讀不懂的結果仍停止）。
- K-2：`test_ac4_cl_e2_23_a_different_route_name_with_the_same_content_keeps_the_answer`（原本的 `test_ac4_another_catalog_version_stops_and_is_not_an_a3_answer` 依 CL-E2-23 改寫：A3 指名另兩個地點，版本與凍結的不同、重建後相同：答案照常記錄、`route_name_differs = true`、`run.json` 計數 1、其他紀錄都是 `false`、完成 12 題）；`test_ac4_cl_e2_23_a_different_route_name_and_different_content_stops`（名稱不同而且 A3 的路線目錄多一個途經點：`a3_catalog_version`）；`test_ac4_cl_e2_23_a_route_name_that_cannot_be_read_stops[2]`（路線請求沒有起點、`EV-ROUTE` 的名稱不一致：`a3_route_name`）；`test_ac4_cl_e2_23_the_rebuild_is_the_freeze_scripts_on_the_frozen_inputs`（凍結的名稱重建得到凍結的版本，另一個名稱得到另一個版本）。
- `test_c3_every_stop_reason_maps_to_metrics_stop_reasons` 的清單加上 `a3_route_name`，移除不再是停止原因的兩個。

### 13.3 突變（只寫在 scratchpad 的小樹，同第 8.1 節的腳本；repo 中的檔沒有被改寫）

| # | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- |
| K1-01 | `RefuelUnsupported` 仍停止 | KILLED（`test_ac7_ac12_cl_e2_21_refuel_unsupported_and_break_blocked_are_invalid_output[…a3_refuel_unsupported]`） |
| K1-02 | `BreakBlocked` 記為 `evaluation_failure` | KILLED（同上 `[…a3_break_blocked]`） |
| K1-03 | 紀錄不保留 `product_outcome` | KILLED（`test_ac7_cl_e2_21_a_refuel_reading_does_not_stop_the_run`） |
| K2-01 | 名稱不同一律停止（不重建） | KILLED（`test_ac4_cl_e2_23_a_different_route_name_with_the_same_content_keeps_the_answer`） |
| K2-02 | 不比較重建的版本（名稱讀得到就接受） | KILLED（`test_ac4_cl_e2_23_a_different_route_name_and_different_content_stops`） |
| K2-03 | 不檢查名稱讀不到 | KILLED（`test_ac4_cl_e2_23_a_route_name_that_cannot_be_read_stops[route_request]`） |
| K2-04 | 不核對 `EV-ROUTE` 的名稱 | KILLED（同上 `[ev_route]`） |
| K2-05 | `run.json` 不計數 | KILLED（`test_ac4_cl_e2_23_a_different_route_name_with_the_same_content_keeps_the_answer`） |
| K2-06 | 紀錄不記 `route_name_differs` | KILLED（同上） |
| K2-07 | 重建不用 A3 的名稱 | KILLED（同上） |

10 個全部被抓到。執行前後 `runner.py`（`c8cb1a60…`）、`run_e2.py`（`34afa54d…`）、測試檔（`4ce0323b…`）的 SHA-256 相同。

### 13.4 驗證

- 主 checkout 的完整 pytest（前景指令，工具在 180 秒後轉為背景，等到結束才讀結果）：2026-11-28 02:38:04 開始、02:43:51 結束，當時 HEAD `209477b`（`8bc557c` 之後只有 Orchestrator 的 record-only commit；`git diff --name-only 8bc557c 209477b -- src tests experiments` 為空；工作目錄只有本 worklog 的修改與未追蹤的 zip）：**`12654 passed in 344.87s (0:05:44)`**，exit 0；沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。
- `prompts.py`：`git show 8bc557c:experiments/e2/prompts.py | sha256sum` → `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`，不變。FM-6、私有資料閘門：本修正沒有觸及 `src/` 與 FM-6；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。
- `8bc557c` 的 SHA-256（`git show 8bc557c:<path> | sha256sum`）：`experiments/e2/runner.py` `c8cb1a60ebe983fefd288929a25290767a1f0212c112454d394b7a0aa3a84578`；`tests/test_e2_runner.py` `4ce0323b4bc613bb63e10ec96a0d0ed97f3a3cbaa0b2cf90109292e96b4450c8`。
- 沒有網路、API、LLM 呼叫與支出；沒有讀取 `data/` 或 `.env`。

### 13.5 Concerns 的處置

| # | 處置 |
| --- | --- |
| C-1 | **DA 以 CL-E2-21 裁決**；K-1 完成。結束 |
| C-2 | **DA 以 CL-E2-22 裁決**：兩個測試足夠，差異是預期的（OR-9）；不修改程式。結束（W-E2-BANK、W-DOC-FINAL 的揭露屬之後的 work items） |
| C-3 | **DA：在契約內**（`privacy_block` 等對到 `frozen_defect`、`detail` 保留實際的原因）；W-E2-RUN 的 worklog 須依 `detail` 寫出實際的原因。結束 |
| C-4、C-6、C-7、C-9 | 不變（交 Reviewer） |
| C-5 | **DA 以 CL-E2-23 裁決**；K-2 完成。W-E2-BANK／W-E2-FREEZE 以 RT-1 的名稱建立路線目錄（CL-E2-23 (3)）。結束 |
| C-8 | **DA：在契約內**（停止檔符合 RN-8）。結束 |

新的觀察（不是阻擋）：**C-10**：`BreakBlocked` 以 E2 的輸入經 `planner.run` 無法產生（13.2），它的 K-1 路徑只以替身證明；`RefuelUnsupported` 經真實的產品路徑證明。交 Reviewer 知悉。

### 13.6 Binding 與紀錄

- 同一位 Executor（agentId `a2cd458509742a669`，`gov-executor`）以續派完成；寫本段時自我觀測 {(`claude-opus-5-5`, `high`): 353 則}，只有一個元素。沒有派工 bounded assignment 或其他 subagent。
- 實作只以 `git add -- <paths>` 與 `git commit --only -- experiments/e2/runner.py tests/test_e2_runner.py` commit（`8bc557c`）；本段在之後的 record-only commit。沒有 stage zip、run record、decision records 或 W-E1-RUN 的檔；不 push。

## 14. 結案（P8）

依 Orchestrator 的 P8 指示寫入；record-only，只修改本 worklog。

### 14.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-53-c1-r1.md`（commit `bc3f165`；`git show bc3f165:<path> \| sha256sum` → `187e5c213944f768f63f36911ad954c6638b78820702468d6827e4fd0bffcc32`） |
| Reviewer | `primary_reviewer`：agy `gemini-4-neon-medium`；fresh context，worktree `ag53r1`；binding 由派工者核對並記入 run record（record 的 NV-1）。本 Executor 不代寫、不改寫 Reviewer 的紀錄 |
| Subject | detached HEAD `70344ce`；BASE `f2d6e2d`；受審 commits `6101504`、`2ddc32b`、`2f2e1ad`、`8bc557c`。**最後的 audit subject：`8bc557c`**（`8bc557c` 之後到 `70344ce`，`src/`、`tests/`、`experiments/` 沒有變更，之後的 commit 都是 record-only） |
| Verdict | **PASS**：0 blocking、0 routing signal、1 non-blocking（Low，R1-53-01） |
| 完整套件 | Reviewer 沒有執行（record 的 NV-2）；派工者在 `70344ce` 的完整執行 `12654 passed`（run record）；本 Executor 在主 checkout 對 `8bc557c` 的完整執行也是 `12654 passed`（第 13.4 節） |
| NOT VERIFIED | NV-3：真實的私有資料、真實路線快照、真實預報與真實 Anthropic API 的行為與計費（W-E2-PILOT、W-E2-RUN BLOCKED），required authority = **acceptor**（RB-3、RB-4、RB-7、OC-1 §4.2）；NV-1、NV-2 屬派工者 |

### 14.2 R1-53-01

- **內容**：`runner.py` 的 `__all__` 沒有列出 `frozen_rebuild`（第 13.1 節寫它是新增的公開函式）。不影響以屬性存取（`runner.frozen_rebuild`）或任何 AC。
- **Disposition**：本 cycle 保留（keep），不修改程式；之後經授權的維護時把 `"frozen_rebuild"` 加入 `__all__`。注意：`runner.py` 屬 EF-6 的範圍，第一階段（12/5）之後的修改依 CL-E2-15 (2)、CL-E2-16 (2) 只能是錯誤修正（DA 的 decision record）或 D-9 項目的實作，所以這項最好併入之後的 TI-E2-R3 接線（它本來就要修改 `runner.py`）。
- **Owner**：Executor／Orchestrator（之後的維護）。依派工者的指示，**本次沒有修改程式**。

### 14.3 Concerns 的最後狀態

| # | 事項 | 最後狀態 |
| --- | --- | --- |
| C-1 | A3 的 `RefuelUnsupported`、`BreakBlocked` | **已解決**：CL-E2-21；K-1（`8bc557c`）；R1 確認。結束 |
| C-2 | 營業時間缺漏與 A3 的規則 2 | **已解決**：CL-E2-22（兩個測試足夠，差異是預期的）；不修改程式。結束 |
| C-3 | 停止原因對到 `frozen_defect` | **在契約內**（DA；R1）。結束；W-E2-RUN 的 worklog 須依 `detail` 寫出實際原因 |
| C-4 | RN-5 從 `EV-ETA` 讀出 `catalog_version` | **在契約內**（R1）。結束 |
| C-5 | 路線名稱與 RN-5 | **已解決**：CL-E2-23；K-2（`8bc557c`）；R1 確認。結束 |
| C-6 | A3 的 `PlannerUnavailable`、`PreparationFailed` 的分類 | **在契約內**（R1）。結束 |
| C-7 | 命令列在 v1 拒絕 `run` | **在契約內**（R1）；**tracked**（14.4） |
| C-8 | 停止檔 `stop-<題號>-<組>.json` | **在契約內**（DA；R1）。結束 |
| C-9 | 沒有讀回 Issue #53 的內文 | **在契約內**（R1）。結束 |
| C-10 | `BreakBlocked` 的 K-1 路徑只以替身證明 | **在契約內**（R1）。結束 |
| R1-53-01 | `__all__` 沒有 `frozen_rebuild` | **保留**（14.2）；tracked |

### 14.4 交給之後 work items 的 tracked items

| 項目 | 內容 | 歸屬 |
| --- | --- | --- |
| CL-E2-21 (3) | 題目文字不得要求指定地點的加油或休息（BK-3 的原則擴及加油） | **W-E2-BANK** |
| CL-E2-22 (3) | 可以出「需要加油而沿線只有沒有營業時間資料的站」的題目，也可以不出；出題時題庫紀錄寫明該題屬這一類，E2 的結果寫入 `DESIGN.md` §11 時揭露 A3 在這類題目的拒答計為過度拒答 | **W-E2-BANK**；W-DOC-FINAL |
| CL-E2-23 (3) | `build-catalog --name` 用該路線在詞彙檔中的起點、（途經點、）目的地依 RT-1 組成的名稱，使正常的讀法不需要重建 | **W-E2-BANK**、W-E2-FREEZE |
| C-7 | 沒有產品的規則 3 提供者（W-VAL-R3），`run_e2.RULE3_PROVIDER = None`，命令列的 `run` 對任何清單都拒絕；接線屬 TI-E2-R3（SPEC-E2 的新版本） | DA（TI-E2-R3）；W-VAL-R3 |
| R1-53-01 | `__all__` 加入 `frozen_rebuild` | Executor／Orchestrator（之後的維護，14.2） |
| W-E2-RUN | worklog 依 `run.json` 的 `detail` 寫出停止的實際原因（C-3），依 `product_outcome` 另列 CL-E2-21 的次數、依 `route_name_differs_answers` 另列 CL-E2-23 的次數 | W-E2-RUN |

### 14.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

W-E2-PILOT、W-E2-RUN：**NOT RUN（BLOCKED）**，需要 acceptor 的授權與執行指示；本 Ticket 沒有任何 API 呼叫、支出或 E2 的結果，合成資料的輸出都標「SYNTHETIC — not an E2 result」。TI-E2-T7、TI-E2-T8、TI-E2-R3（D-9 項目）；SPEC-E2 的 SIA 與 phase acceptance：由 Orchestrator 依 run 推進。Push、PR、合併：acceptor（RB-1）。

### 14.6 Binding 與紀錄

- 本段由同一位 Executor（agentId `a2cd458509742a669`，`gov-executor`）以續派寫成；binding 的正式核對由派工者進行。
- 只以 `git commit --only -- docs/governance/records/worklog/issue-53.md` commit 本 worklog；沒有 stage zip、W-PLN-LIVE-PREP 進行中的檔（`experiments/e2/transport.py`、`src/moto_copilot/planner/llm/transport.py`、`experiments/pln_live/`、其新測試）或其他檔；沒有網路、GitHub、API 或 LLM 呼叫；沒有讀取 `data/` 或 `.env`。
