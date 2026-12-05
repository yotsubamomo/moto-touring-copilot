# Worklog — Issue #49（E2-3）：E2 凍結清單與凍結腳本（`experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-3（GitHub Issue #49），SPEC-E2 v1 的第三張 Ticket（建議順序的第四張），cycle 1；R1 之前的 targeted correction 見第 13 節；結案見第 14 節 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 50 是本次派工；派工者在網路中斷後以 checkpoint CP-2 commit `e5d3236` 記錄狀態並續派同一派工。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（凍結清單與 SHA-256 的核對、凍結紀律，判定 3.3 第 1、2 項）、**H-2**（凍結清單與題庫進版控；決定衍生輸出寫到哪裡，判定 3.2 第 1、4 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；C-1 BLOCKED 交 DA，C-2 請 DA 確認）。R1 之前的修正（第 13 節，依 CL-E2-12～CL-E2-14）：**DONE_WITH_CONCERNS**（K-1、K-2 完成；C-1、C-2、C-8 已由 DA 處置；C-3～C-7、C-9～C-11 交 Reviewer 或之後的 Ticket）。R1（`audit/issue-49-c1-r1.md`）PASS，0 blocking、0 non-blocking。**本 worklog 已結案（第 14 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `1188ff3`；續派時 HEAD `e5d3236`（record-only 的 checkpoint，只改 run record）。本 worklog 的 BASE 是 `e5d3236`。`git status --short`：只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | cycle 1 的實作 `f43682a`（第 11 節）；**R1 的 subject 是修正後的 `3c5cc31`**（第 13 節）。本 worklog 的各次更新都在之後的 record-only commit |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #49。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show e5d3236:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `49047c3`，含第 14 節 CL-E2-1～CL-E2-11） | `a4273283d573036b60d50ca9cb3e88a175a67b7db7a6e2cf3b9c4a1b8d73734f` |
| Clarification（CL-E2-2） | `decision-20261127-e2-number-consistency-qda.md`（E2-3：沒有影響） | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| Clarification（CL-E2-3～CL-E2-5） | `decision-20261127-e2-obs-nc-qda.md`（E2-3 的 AC 不變；CL-E2-4 的拒收由 OR-5 經 EM-9 執行） | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| Clarification（CL-E2-6～CL-E2-8） | `decision-20261127-issue48-qda.md`（CL-E2-6：E2-3 AC(6) 擴充） | `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852` |
| Clarification（CL-E2-9、CL-E2-10） | `decision-20261127-issue50-qda.md`（CL-E2-9：`OR5-DUSK-FAIL` 停止凍結） | `49eba2198a569073ddc232c864535c7fcb345522dc257d53004bd7d443e7d6bf` |
| Clarification（CL-E2-11） | `decision-20261127-issue50-rs-qda.md`（E2-3：沒有新 AC） | `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4` |
| Ticket | GitHub Issue #49：SPEC-E2 §6.0＋§6.3＋引用行 | Body UTF-8 SHA-256 `e88e202603b79e0f6d11dfeb6804d2e759484ed47913bf4a061cc0b27801c797`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-6），以 SPEC-E2 §6.0、§6.3 與第 14 節的原文工作 |

適用於 E2-3 的契約內容：§4.4（凍結條件，G2-15 的 W-E2-FREEZE 仍 BLOCKED）；§5 的 EM-1～EM-10、EF-6、BK-1～BK-7（特別是 BK-3、BK-6）、OR-1、OR-4、OR-5、OR-7、OR-8、DD-E2-4、DD-E2-5 與 CL-E2-1；§6.0 的禁令、不得修改與 E-1～E-8；§6.3 的範圍、AC(1)～(10)、排除與 H-3、H-2；第 14 節：**CL-E2-6**（AC(6) 的「OR-8 的確認案例不符」讀作「結構不合格（`confirmation_violations`）或結果不符」）、**CL-E2-4**（規則 1 取決於休息安排的題目在凍結時拒絕，`OR5-RULE1-REST`）、**CL-E2-9**（暮光終缺漏而規則 1 FAIL 的題目停止凍結，`OR5-DUSK-FAIL`）。

**交接**：#48 C-7（`route_id` 在凍結清單 `route_snapshots` 的核對）、#48 C-9（重建比較需要 `build_catalog` 產生的路線目錄）、#50 C-1（以清單建立 `FileRef`）、#50 C-6（Oracle 使用 `bank.py` 的底線名稱，不修改 `bank.py`）。

**派工的追加限制**：只新增或修改 `experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`（DD-E2-4 分配給 E2-3 的兩個檔）、新的 `tests/test_e2_*.py`、新的合成 fixture 與本 worklog；`manifest.py` 只匯入標準函式庫、`moto_copilot.contracts` 與 `bank.py`；不把任何檔放進 `experiments/e2/freeze/`；不以真實資料執行；不取得路線快照或凍結資料；E1 的綁定只用追蹤中的 `FM-20261120-01.json` 與 contracts 的核對函式；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a0a5fe0eb9dce50f1`（`agent-a0a5fe0eb9dce50f1.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在 worklog commit 之前的觀測是 {(`claude-opus-5-5`, `high`): 166 則, (`<synthetic>`, `None`): 2 則}。兩則 `<synthetic>` 是兩次網路中斷時 harness 寫入的 API 錯誤（ENOTFOUND）紀錄，不是模型的輸出；中斷前後的工作都是 (`claude-opus-5-5`, `high`)。是否把它們當成改變點由派工者依第 3.6 節判定。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。
- 中斷與續派：本派工有**兩次網路中斷**（API 錯誤 ENOTFOUND），派工者兩次都以同一份契約、同樣的限制續派（run record 事件 50）。
  - 第一次：宣告要寫 `manifest.py` 之後中斷；當時沒有寫入任何檔案（派工者以 `git status` 核對，並以 record-only 的 checkpoint CP-2 commit `e5d3236` 記錄）。續派後從撰寫 `manifest.py` 開始。
  - 第二次：實作 commit `f43682a` 之後、worklog commit 之前中斷；當時本 worklog 已寫好但未追蹤，完整 pytest 已通過。續派後核對 `f43682a` 恰含四個預定的檔、`f43682a` 之後沒有程式變更（所以沒有重跑完整 pytest），補上本 worklog 的佔位值與本段，再作 record-only commit。
  - 兩次中斷都沒有使任何檔案進入不一致的狀態；本 worklog 涵蓋三段工作。

## 3. 範圍與排除

**新增**（DD-E2-4 分配給 E2-3 的檔與 §6.0 允許的位置）：

- `experiments/e2/manifest.py`（801 行）：E2 凍結清單的格式、核對與寫入一次。
- `experiments/e2/freeze_e2.py`（647 行）：凍結腳本（`freeze`）與 `build-catalog` 子命令。
- `tests/test_e2_manifest.py`（47 個測試函式，collect 為 **288 個測試**）。
- `tests/test_e2_freeze.py`（57 個測試函式，collect 為 **88 個測試**）。

**沒有新增 fixture 檔**：合成的世界（程式樹、E1 清單、路線快照、路線目錄、凍結資料檔、題庫與標準答案）都在每個測試的 `tmp_path` 中產生；既有的 E2-2、E2-4 fixture 只讀取（第 8.7 節）。

**沒有修改**：`experiments/e2/bank.py`、`oracle.py`、`ANALYSIS_PLAN.md` 與它們的測試、fixture；`src/`（含 FM-6 的 16 個檔）；`app/`；`experiments/e1_lite/`、`experiments/freeze/`；其他既有測試；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。沒有建立 `experiments/e2/freeze/` 或 `experiments/e2/bank/`。

**排除（§6.3）**：以真實資料執行（W-E2-FREEZE）；把任何檔案放進 `experiments/e2/freeze/`；路線快照與凍結資料的取得。也沒有做：OR-6 的敏感度輸出（屬 Oracle 與 E2-5）、Runner（E2-7）、Pilot 的凍結清單（C-1）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m8 的檔首與第 3.6、7 節；`decision-20261117-high-risk-categories.md` 第 5 節；SPEC-E2 全文（第 1～14 節）；五份 QDA record（issue48、issue50、issue50-rs 全文；number-consistency 與 obs-nc 中涉及 E2-3 的各行）；run record 中 E2-3 的各行；worklog `issue-48.md`（D-48-\*、C-1～C-9）、`issue-50.md`（格式、C-1～C-8）；原始碼（唯讀）：`contracts/freeze_manifest.py` 全文、`experiments/freeze/FM-20261120-01.json`、`experiments/e1_lite/freeze.py`（凍結腳本的寫法，沒有執行、沒有匯入）、`experiments/e2/bank.py` 與 `oracle.py` 的公開函式、`routing/store.py`、`routing/source.py`、`routing/snapshot.py`、`routes/checkpoints.py`、`routes/segmenting.py` 的檔首與相關函式、`planner/guard.py`、`planner/llm/privacy.py`、`planner/evaluate.py` 的 EV-1、`planner/types.py` 的 `ResolvedRoute`；`tests/test_e2_oracle.py` 的匯入閉包測試、`tests/test_routes_checkpoints.py` 與 `tests/routing_synthetic.py` 的合成快照寫法。
2. 撰寫 `manifest.py`、`freeze_e2.py`（第 6、7 節）。
3. 撰寫兩個測試檔；第一次執行時有 6 處失敗，全部是測試本身的問題或一處契約與產品 API 的落差（第 8.1 節）；後者成為 D-49-6 與 C-2。
4. Self-verification（第 8 節）：新測試、32 個突變、匯入閉包、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit `f43682a`（實作與測試）；第二次網路中斷後補完本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

`[n]` 是 parametrize 的案例數。「合成世界」是 `tests/test_e2_freeze.py` 的 `make_world`（第 8.7 節）。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合成的合格清單沒有違反 | `test_ac1_the_synthetic_valid_manifest_has_no_violation`；凍結腳本寫出的清單：`test_em9_the_synthetic_world_freezes_into_one_conforming_manifest` | PASS |
| (1) | EM-2 每一個頂層欄位缺少時拒絕 | `test_ac1_each_missing_top_level_key_is_refused[20]`；鍵集合：`test_ac1_the_top_level_key_set_is_em2` | PASS |
| (1) | 未知的頂層鍵、段內鍵；段內缺鍵 | `test_ac1_an_unknown_top_level_key_is_refused_without_naming_it`；`test_ac1_an_unknown_key_inside_each_section_is_refused[14]`；`test_ac1_a_missing_key_inside_each_section_is_refused[14]` | PASS |
| (1) | `format` 不是 `moto-e2-freeze-manifest/1` | `test_ac1_a_format_other_than_moto_e2_freeze_manifest_1_is_refused[5]`；`data_origin`、`purpose` 的列舉：`test_ac1_data_origin_and_purpose_are_closed_enumerations[4]`；`test_ac1_a_non_object_manifest_is_refused` | PASS |
| (1) | `real_trip` 不是 `null` | `test_ac1_real_trip_not_null_is_refused[6]` | PASS |
| (1) CL-E2-1 | E1 的核對程式以 `format` 拒絕 E2 清單 | `test_cl_e2_1_the_e1_checker_refuses_the_e2_manifest_by_its_format` | PASS |
| (2) | EM-7：每一個字串欄位有語法之外的值時拒絕（檔名帶 `/`、`\`、`..`、`:`；SHA-256 不是 64 個小寫十六進位；各 id、路徑、設定值），訊息不重複值 | `test_ac2_a_value_outside_its_field_grammar_is_refused[139]`；`test_ac2_code_files_keys_follow_the_ef6_scope_and_fg8_names[10]`；`test_ac2_every_string_field_of_the_valid_manifest_has_a_closed_grammar`（每一個字串欄位加上字元就被拒絕：沒有自由字串欄位）；`test_h2_messages_never_echo_a_value` | PASS |
| (2) | `manifest_id` 的日期與 `created_at` 不同 | `test_ac2_the_manifest_id_date_must_be_the_created_at_date`；凍結腳本：`test_ac6_the_arguments_and_the_manifest_name_are_checked_first[5]` 的 `manifest_date` | PASS |
| (2) 補充 | `counts` 的算術與 BK-3、`run_order`、重複的 id | `test_ac2_counts_must_add_up_and_follow_bk3_for_a_formal_manifest`；`test_ac2_run_order_has_n_total_unique_question_ids`；`test_ac2_duplicated_catalog_or_bundle_ids_are_refused` | PASS |
| (3) | `route_snapshots`：同一組合成案例在 `manifest.py` 與 E1-2 的 `manifest_violations` 得到相同的接受或拒絕 | `test_ac3_route_snapshots_accept_and_refuse_exactly_as_e1_2[15]`（以 repo 的 `FM-20261120-01` 為 E1 的底本換入同一段；3 個接受、12 個拒絕；段的訊息也與 E1-2 逐字相同） | PASS |
| (4) | `research_pace` 任一值與 E1 清單不同 → 寫出任何檔之前拒絕 | `test_ac4_research_pace_different_from_e1_is_refused_before_writing`；`test_ac4_each_research_pace_value_is_bound[4]`（`category_scheme` 不同時先由 BK-6 的重建比較拒絕，見 D-49-10） | PASS |
| (4) | E1 清單的位元組改變 | `test_ac4_changed_e1_manifest_bytes_are_refused_before_writing` | PASS |
| (4) | E1 清單不合格 | `test_ac4_an_e1_manifest_that_does_not_conform_is_refused_before_writing` | PASS |
| (4) | FM-6 任一檔改變（以暫存目錄的合成 E1 清單與合成程式樹） | `test_ac4_any_changed_fm6_file_is_refused_before_writing[3]`；`test_ac4_an_added_fm6_file_is_refused_before_writing` | PASS |
| (4) 補充 | E1 清單的位置與名稱；實的 E2 不綁合成的 E1 | `test_ac4_the_e1_manifest_must_be_in_experiments_freeze_and_named_by_its_id`；`test_ac4_a_real_e2_freeze_does_not_bind_a_synthetic_e1_manifest` | PASS |
| (4) | repo 的 `FM-20261120-01` 核對通過，而且不讀任何版控外的檔案 | `test_ac4_the_repository_fm_20261120_01_passes_and_only_tracked_files_are_read`（`check_e1` 與 `manifest.verify_e1` 都通過；攔截 `Path.read_bytes` 與 `open`：讀到的每一個檔都在 `git ls-files` 中，包含 E1 清單與 FM-6 的 16 個檔，沒有 `data/` 或 `.env`，沒有寫入） | PASS |
| (5) | 同一內容以 LF 與 CRLF 存放得到相同的雜湊 | `test_ac5_lf_and_crlf_give_the_same_hash`；單獨的 CR 不被正規化：`test_ac5_a_lone_cr_is_not_normalised` | PASS |
| (5) | 範圍內多一個、少一個或改變一個檔案時核對失敗 | `test_ac5_one_more_one_fewer_or_one_changed_file_fails_the_check[4]`（多、少、改、改名）；`test_ac5_the_set_is_compared_before_any_file_is_read`；`test_ac5_a_missing_scope_directory_is_an_error_not_a_smaller_scope` | PASS |
| (5) | 範圍等於 `src/moto_copilot/**/*.py` 加 `experiments/e2/**/*.py` | `test_ac5_the_scope_is_every_py_under_src_moto_copilot_and_experiments_e2`（合成樹中的 `.md`、`.json`、`.txt`、`experiments/e1_lite/`、`src/other/` 不在範圍）；`test_ac5_the_scope_on_the_repository_equals_the_two_recursive_globs`（repo 上等於兩個 `rglob` 的聯集；每個路徑都合 FG-8 的名稱語法；包含 FM-6 的 `src/` 檔） | PASS |
| (6) | 題目文字被 `planner.guard` 擋下 | `test_ac6_a_question_text_blocked_by_planner_guard_is_refused`；`route_text`：`test_ac6_a_route_text_blocked_by_planner_guard_is_refused` | PASS |
| (6) | `outgoing_problem` 成立（`guard` 讓它通過的文字） | `test_ac6_a_text_that_outgoing_problem_refuses_is_refused` | PASS |
| (6) | 超過長度 | `test_ac6_a_text_over_the_length_is_refused`（`bank.py` 的限制先擋下）；`test_ac6_the_product_length_limit_is_checked_by_the_script_itself`（`bank.py` 的副本被放寬時，腳本以 `planner.form.FREE_TEXT_MAX_CHARS` 擋下） | PASS |
| (6) CL-E2-6 | OR-8 的確認案例結構不合格（`confirmation_violations`） | `test_ac6_cl_e2_6_a_malformed_confirmation_case_is_refused[4]`（多出的鍵、未知的 `kind`、缺 `expected`、`expected` 的型別錯誤） | PASS |
| (6) | OR-8 的確認案例結果不符 | `test_ac6_a_confirmation_case_whose_result_differs_is_refused`；涵蓋缺口：`test_ac6_confirmation_cases_without_the_or8_coverage_are_refused`（D-49-8） | PASS |
| (6) | 路線目錄重建不同 | `test_ac6_a_route_catalog_that_build_catalog_does_not_give_is_refused`（`catalog_version`）；`test_ac6_a_route_catalog_with_another_checkpoint_name_is_refused`；`test_ac6_a_station_list_other_than_the_catalogs_is_refused`（站移動） | PASS |
| (6) | `counts` 與題庫不符 | `test_ac6_counts_that_do_not_agree_with_the_bank_are_refused`（以替身使腳本自己的計算出錯，證明 `manifest.content_violations` 在寫出之前執行；`counts` 由腳本計算，不由呼叫者提供，D-49-11）；格式層：`test_content_each_disagreement_with_the_bank_is_reported[8]` | PASS |
| (6) | `synthetic` 的清單寫進 `experiments/e2/freeze/` 時拒絕 | `test_ac6_a_synthetic_manifest_inside_experiments_e2_freeze_is_refused[2]`（合成 repo 的該目錄與其子目錄；目錄沒有被建立）；`test_ac6_a_synthetic_manifest_inside_this_repositorys_experiments_e2_freeze_is_refused`（本 repo 的該目錄；之後不存在）；autouse fixture `nothing_in_the_repository_freeze_directory` 在每個測試後核對 | PASS |
| (6) CL-E2-4 | 規則 1 取決於休息安排的題目 | `test_ac6_cl_e2_4_a_question_whose_rule_1_depends_on_the_rest_arrangement_is_refused`（`OR5-RULE1-REST`） | PASS |
| (6) CL-E2-9 | 暮光終缺漏而規則 1 FAIL 的題目 | `test_ac6_cl_e2_9_a_missing_dusk_question_whose_rule_1_fails_is_refused`（`OR5-DUSK-FAIL`）；對照：規則 1 是 UNKNOWN 時照常凍結 `test_ac6_a_missing_dusk_question_with_rule_1_unknown_is_frozen` | PASS |
| (6) 補充 | OR-4、OR-5 的其他不一致；BK-3；快照、凍結資料、計畫 | `test_ac6_or4_a_time_variant_question_is_refused`；`test_ac6_or5_an_inconsistent_expected_state_is_refused[3]`；`test_ac6_a_bank_that_breaks_bk3_is_refused`；`test_ac6_a_missing_route_snapshot_is_refused`；`test_ac6_a_snapshot_checked_with_another_freeway_method_is_refused`；`test_ac6_a_missing_bundle_or_catalog_is_refused`；`test_ac6_frozen_data_that_does_not_fit_the_bank_is_refused`；`test_ac6_the_plan_must_declare_its_plan_id_and_be_at_its_path`；`test_ac6_a_pilot_freeze_is_refused_as_not_defined`（C-1）；`test_ac6_the_output_directory_is_never_created`；`test_ac6_nothing_is_written_when_the_self_check_is_not_reached`；自我核對失敗時記為寫出之後：`test_ac6_a_failed_self_check_is_reported_as_after_writing` | PASS |
| (6) | 每一種拒絕都在寫出任何檔之前 | 共用的 `refused()` 在每一個拒絕測試中斷言 `written is False` 且輸出目錄是空的 | PASS |
| (7) | 目標已存在時報錯，既有位元組不變 | `test_ac7_the_manifest_is_written_once_and_an_existing_file_keeps_its_bytes`；`test_ac7_nothing_is_written_for_a_bad_manifest_or_a_wrong_name`；凍結腳本：`test_ac7_an_existing_manifest_is_not_overwritten`、`test_ac7_freezing_twice_keeps_the_first_file`；路線目錄：`test_ac7_an_existing_route_catalog_is_not_overwritten` | PASS |
| (8) | 凍結清單中沒有 `trip_id`、題目文字或座標（掃描輸出） | `test_ac8_the_manifest_holds_no_trip_id_question_text_or_coordinate`（12 題的 `text`、`route_text` 都不在清單；沒有 `trip_id` 與 `T\d{3}`；凍結資料與路線目錄中的每一個座標值都不在清單；沒有座標、軌跡、文字類的鍵；沒有站名、站代號、鄉鎮代號、暫存路徑；清單只有 ASCII） | PASS |
| (9) | 標準輸出只有計數與 SHA-256 | `test_ac9_freeze_prints_counts_and_sha256_only`；`test_ac9_build_catalog_prints_counts_and_sha256_only`；子程序以腳本執行：`test_ac9_the_script_runs_as_a_script_and_prints_counts_and_sha256_only`；拒絕只寫規則：`test_ac9_a_refusal_prints_its_rule_and_no_value`；參數錯誤不重複輸入：`test_ac9_argument_errors_never_echo_what_was_typed[3]` | PASS |
| (10) | `manifest.py` 的匯入閉包不含 DD-E2-5(1) 所列的模組（AST） | `test_ac10_the_static_import_closure_of_manifest_is_stdlib_contracts_and_bank`（閉包恰為 `{manifest, bank}`）；`test_ac10_no_module_of_dd_e2_5_or_anthropic_anywhere_in_the_closure`；`test_ac10_no_dynamic_import_or_network_or_environment_in_manifest` | PASS |
| (10) | 全新的 `-I` 匯入 | `test_ac10_a_fresh_isolated_import_loads_no_product_module_or_anthropic`（同層模組只有 `bank` 與 `e2_manifest`；`moto_copilot` 只載入 `contracts`） | PASS |
| 範圍：EM-9 | 合成世界的完整凍結；自我核對；寫出的清單可建立 Oracle 的 `FileRef`（#50 C-1） | `test_em9_the_synthetic_world_freezes_into_one_conforming_manifest`；`test_em9_the_written_manifest_feeds_the_oracle_through_file_refs`；`test_file_refs_come_from_the_manifest` | PASS |
| 範圍：核對函式 | 不符時拋出專用的例外（`E2FreezeVerificationError`）：清單、E1、E1 的 FM-6、計畫、EF-6、題庫、標準答案、Profile、詞彙檔、凍結資料檔、路線目錄、路線快照各改一個位元組 | `test_em9_verify_manifest_stops_on_any_changed_byte[12]`；讀取：`test_reading_checks_the_file_name_strict_json_and_the_hash` | PASS |
| 範圍：#48 C-7 | 題目的 `route_id` 不在 `route_snapshots` | `test_content_c7_a_question_route_not_in_route_snapshots_is_refused`；`test_content_a_manifest_that_agrees_with_the_bank_has_no_violation` | PASS |
| 範圍：EM-3 | 綁定的每一項 | `test_binding_the_e1_section_and_research_pace_bind_the_e1_manifest`；`test_binding_any_research_pace_value_other_than_e1_is_refused[5]`；`test_binding_the_e1_id_and_hash_must_be_the_loaded_manifest`；`test_binding_a_real_e2_manifest_needs_a_real_e1_manifest` | PASS |
| 範圍：EM-4 | 計畫恰有一個 `plan_id:` 宣告 | `test_em4_the_plan_declares_exactly_one_plan_id[10]`；`test_em4_the_repository_e2_plan_declares_e2_ap_v1` | PASS |
| 範圍：EM-5 | `settings` 等於 GR-1 與產品常數 | `test_the_settings_are_gr1_and_the_product_constants`；`test_the_grammars_match_the_bank_format` | PASS |
| 範圍：BK-6（#48 C-9） | 路線目錄檔就是 `build_catalog` 的輸出；採用的路線等於產品 Snapshot Mode 的轉換；路線目錄不寫進凍結目錄；E1 雜湊核對 | `test_bk6_the_catalog_file_is_what_build_catalog_returns`；`test_bk6_the_adopted_route_is_the_products_snapshot_mode_route[2]`；`test_bk6_h2_a_route_catalog_is_never_written_into_a_freeze_directory[3]`；`test_bk6_build_catalog_checks_the_e1_manifest_hash` | PASS |
| 範圍：匯入、用語 | 腳本不載入 `anthropic`；用語 | `test_the_script_imports_only_what_dd_e2_5_allows_and_no_anthropic`；`test_h3_the_script_text_follows_the_wording_rules`；`test_h3_the_module_text_follows_the_wording_rules` | PASS |

## 6. 介面

### 6.1 `manifest.py`

| 名稱 | 作用 |
| --- | --- |
| `manifest_violations`、`check_manifest` | EM-1～EM-8 的結構：封閉的鍵集合與每一個字串欄位的封閉語法；訊息不重複值 |
| `content_violations(m, bank, key)` | `counts` 等於 `bank.counts`、`run_order` 是題庫順序、`route_snapshots`／`route_catalogs` 恰為題目的路線、`data_bundles` 恰為題目的凍結資料檔、`bank`／`answer_key` 的檔名是它們的 id（#48 C-7） |
| `e1_binding_violations(m, e1)` | EM-3 |
| `code_paths`、`code_fingerprint`、`verify_code` | EF-6 |
| `read_manifest`、`verify_manifest_file_sha256`、`verify_e1`、`verify_plan`、`verify_files`、`verify_route_snapshot_files`、`verify_manifest` | 核對；不符時拋出 `E2FreezeVerificationError`（格式錯誤是子類 `E2ManifestFormatError`），沒有回傳值 |
| `file_refs(m, tracked_dir, data_dir)` | OR-1 的 (路徑, SHA-256)，呼叫者轉成 `oracle.FileRef`（#50 C-1） |
| `write_manifest_once`、`manifest_text` | 寫入一次（`write_text_once`） |

### 6.2 凍結清單的欄位與語法（EM-2～EM-7）

| 欄位 | 內容與語法 | 來源 | 規則 |
| --- | --- | --- | --- |
| `format` | `moto-e2-freeze-manifest/1` | 常數 | — |
| `manifest_id` | `E2FM-<YYYYMMDD>-<NN>`，日期有效且等於 `created_at` 的日期；檔名恰為 `<manifest_id>.json` | 呼叫者（核對，不推導） | — |
| `created_at` | `YYYY-MM-DDTHH:MM:SS+08:00` | 腳本的時鐘 | — |
| `data_origin`／`purpose` | `real`／`synthetic`；`formal`／`pilot`（凍結腳本只接受 `formal`，C-1） | 呼叫者 | — |
| `e1_manifest` | `{manifest_id: FM-…, path: experiments/freeze/<manifest_id>.json, sha256}` | 讀入並核對的 E1 清單 | T |
| `research_pace` | `{pace_version: research-NN, sha256, category_scheme: FG-5, margin_coeff: 有限數}` | 複製自 E1 清單 | — |
| `analysis_plans.e2` | `{plan_id: E2-AP-v<N>, path: experiments/e2/ANALYSIS_PLAN.md 或 _v<N>.md, sha256}` | 計畫檔（恰一個宣告） | T |
| `bank`、`answer_key`、`profile`、`vocabulary` | `{file: <BK-1 id>.json, sha256}` | `bank.py` 的讀取函式 | T |
| `counts` | BK-3 的六個非負整數，另核對加總與 12–15、`n_weather_sim` ≤ 3、可行與不可行各至少一題 | `bank.counts` | — |
| `run_order` | `Q[0-9]{2}`，不重複，`n_total` 個 | 題庫的順序 | — |
| `settings` | GR-1 的固定值 | 常數（測試比較產品常數） | — |
| `route_snapshots` | FM-7 的四鍵項目（E1-2 的同一函式） | 快照檔的位元組與內容 | B |
| `route_catalogs` | `{route_id, catalog_version: cat-<10 hex>, file: catalog-<route_id>.json, sha256}` | 路線目錄檔 | B |
| `data_bundles` | `{bundle_id: DB-NN, file: bundle-<bundle_id>.json, sha256}` | 凍結資料檔 | B |
| `code` | `{normalization: crlf-to-lf, files: {EF-6 的路徑: sha256}}`，路徑合 FG-8 的名稱語法 | 檔案系統 | T |
| `real_trip` | `null` | DD-E2-3 | — |

### 6.3 `freeze_e2.py`

- `freeze(...)`：EM-9 的順序：(1) 參數與輸出位置（合成清單不進 `experiments/e2/freeze/` 與其子目錄，兩個 repo 根都核對；檔名、日期、目錄存在、目標不存在）；(2) EM-3（`check_e1`）；(3) 計畫；(4) 追蹤檔與凍結資料檔、`oracle.load_frozen`（以草稿清單的 `file_refs`）；(5) BK-3 的 `guard`、`outgoing_problem` 與長度；(6) 路線快照（`select_strict`）與 BK-6 的重建比較；(7) OR-8（結構、結果、涵蓋）；(8) OR-4、OR-5（`freeze_violations`）；(9) EF-6、`counts`、`run_order`、`settings`、格式、內容與綁定；之後寫入一次，再以 `manifest.verify_manifest` 自我核對。
- `write_catalog(...)`（`build-catalog`）：BK-6 的路線目錄檔，寫入一次。
- `check_e1`、`strict_route`、`adopted_route`、`no_waypoints`、`catalog_record`：上述步驟的公開部分。
- 命令列：`freeze`、`build-catalog` 兩個子命令；標準輸出只有計數與 SHA-256；拒絕只在標準錯誤寫規則；參數錯誤不重複輸入（E1 腳本的同一做法）。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-49-1 | **`route_snapshots` 的語法直接呼叫 `contracts.freeze_manifest._route_snapshots_violations`**（底線名稱），不另寫一套 | EM-4「同一語法；以同一組合成案例證明與 E1-2 的檢查結果相同」；該函式在 FM-6 範圍內，改變它會使 E1 的凍結失效，所以兩者不會分歧。見 C-4 |
| D-49-2 | **E1 清單的期望雜湊由呼叫者提供**（`--e1-manifest-sha256`，例如 W-FREEZE 紀錄的 `5fe7160c…829c`），以 `verify_manifest_file_sha256` 比對；E1 清單必須在 `experiments/freeze/<manifest_id>.json`，檔內的 `manifest_id` 等於檔名 | EM-3 指定以 `verify_manifest_file_sha256` 核對（需要期望值）；AC(4)「E1 清單的位元組改變」 |
| D-49-3 | **實的 E2 凍結只能綁定實的 E1 清單**（`data_origin`）；合成的 E2 可以綁定任一種（AC(4) 以 repo 的 `FM-20261120-01` 核對） | H-3 的凍結紀律；fail closed。SPEC 沒有逐字寫這一條，見 C-3 |
| D-49-4 | **快照、路線目錄、凍結資料檔的集合由題庫決定**：題目使用的路線（排序）與凍結資料檔；不使用的檔即使在目錄中也不列入。`content_violations` 要求 `route_snapshots`、`route_catalogs` 恰為題目的路線（一條一次）、`data_bundles` 恰為題目的凍結資料檔 | BK-2（`route_id` 必須在 `route_snapshots`，#48 C-7）；BK-6 的重建需要該路線題目的站清單，沒有題目的路線無法重建 |
| D-49-5 | **凍結資料檔的檔名是 `bundle-<bundle_id>.json`**（`data_bundles[].file` 的封閉語法與來源） | EM-7；D-48-3 把檔名留給 EM-4；E2-2 的 fixture 用同一形式 |
| D-49-6 | **BK-6 的 `waypoints=None` 以每個路段方向的空清單傳入**（`{"outbound": []}`、來回另加 `"return": []`）：`build_catalog` 對 `routing` 路線不接受 `None`（WP-1，`waypoints_do_not_match_legs`），空清單是「沒有途經點」在這個介面上唯一的寫法 | BK-6；`routes/checkpoints.py` 的 `_waypoints`；`planner.types.ResolvedRoute` 對 `routing` 也要求 mapping。見 C-2 |
| D-49-7 | **快照以 `select_strict` 讀取**：`route_id` 對應 `SN-` 加同樣的 10 碼（FM-7）；清單項目的 `sha256` 是快照檔的原始位元組雜湊（規則 B，`SnapshotStore.file_sha256`），`request_key` 取自快照本身；方法必須是目前的 `FREEWAY_CHECK_METHOD`。採用的路線以公開的 `routing` 名稱建立（`decode_polyline6`、`route_id_for`、`AdoptedLeg`、`AdoptedRoute`），測試證明它等於產品 Snapshot Mode 的 `routing.source._from_snapshot` | BK-6「凍結快照的 AdoptedRoute」；RN-3 的同一讀法；EM-8 |
| D-49-8 | **OR-8 的涵蓋缺口（`confirmation_coverage_gaps`）也使凍結停止** | OR-8 列出確認案例必須涵蓋的種類，「凍結腳本執行確認案例，任一不符就停止」；EM-9 要求完成 OR-8 之後才寫出。AC(6) 只寫結構與結果，見 C-5 |
| D-49-9 | **重建比較的名稱取自凍結路線目錄自己的 `route.name`**，站清單取自該路線第一題的凍結資料檔（同一路線的題目使用同一份站清單，由 `bank_data_violations` 核對），`category_scheme` 取自 E1 清單；以排序鍵的正規 JSON 比較整份紀錄 | BK-6「以同一組輸入重新建立並比較紀錄完全相同」；名稱沒有其他凍結來源 |
| D-49-10 | **步驟的順序**：BK-6 的重建在 EM-3 的 `research_pace` 綁定檢查之前，所以 `category_scheme` 不同時先由重建比較拒絕；兩者都在寫出之前 | EM-9 只要求全部在寫出之前 |
| D-49-11 | **`research_pace` 與 `counts` 由腳本複製或計算**，呼叫者不能提供；所以它們與 E1 或題庫不符只可能來自程式缺陷。AC(4)、AC(6) 的這兩種情形以替身使腳本自己的複製或計算出錯（`monkeypatch` `_research_pace`、`_counts`），證明格式層的 `e1_binding_violations`、`content_violations` 在寫出之前執行並拒絕 | EM-3「四個值必須等於 E1 凍結清單的同名值」；EM-4「由凍結腳本從題庫計算，不由呼叫者提供」 |
| D-49-12 | **`build-catalog` 的輸出不得在 `experiments/e2/freeze/` 或 `experiments/freeze/` 之內**（兩種 `data_origin` 都一樣） | 路線目錄含路段終點的座標（契約 2），依 BK-6 在版控外；這兩個目錄是提交凍結清單的位置（H-2：決定衍生輸出寫到哪裡） |
| D-49-13 | **`text` 的長度另以產品的 `planner.form.FREE_TEXT_MAX_CHARS` 核對**；`text` 與 `route_text` 各以 `guard.check_free_text` 與 `outgoing_problem({欄位: 值})` 核對 | BK-3；`bank.py` 只有長度的副本（D-48-15） |
| D-49-14 | **`purpose = pilot` 的凍結拒絕**（`purpose_not_defined`）；格式層仍接受 `pilot` 這個值 | EM-2 列出 `pilot`，但 SPEC 沒有定義 Pilot 清單的 `bank`／`answer_key` 指哪些檔、`counts` 怎麼算（BK-3 的題數不適用於 Pilot，D-48-17）。見 C-1 |
| D-49-15 | **追蹤檔放在同一個目錄**（`--tracked-dir` 加四個 id），凍結資料檔與路線目錄放在同一個目錄（`--data-dir`），快照在快照庫（`--snapshot-dir`）；`verify_manifest` 以同樣三個目錄核對 | 清單只記檔名（EM-7：沒有路徑欄位）；正式的追蹤檔依 BK-1 在 `experiments/e2/bank/`，但腳本不強制位置（C-7） |
| D-49-16 | **`manifest.py` 的核對不讀快照的內容**，只比對快照檔的雜湊；以 `select_strict` 讀成路線是腳本（與 Runner）的工作 | DD-E2-5(1)：`manifest.py` 不得匯入 `routing` |
| D-49-17 | **自我核對失敗時**：`FreezeRefused(..., written=True)`，已寫出的檔不動（E1 腳本的同一做法） | EM-9；EM-10（不修改、不刪除） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_e2_manifest.py` 與 `tests/test_e2_freeze.py` 一起執行：`376 passed`（主 checkout、既有的 `.venv`）。
- 第一次執行時的失敗與修正：(a) E1-2 的段內未知鍵訊息與本模組的文字不同（測試只比對自己的文字，已改為兩者都接受；行為相同）；(b) AST 測試把 `re.compile` 的屬性名稱當成內建的 `compile`（改為只檢查 `Name`）；(c) `build_catalog` 不接受 `waypoints=None`（D-49-6，修改 `freeze_e2.py`，記為 C-2）；(d) `category_scheme` 不同時先被重建比較拒絕（D-49-10，測試的期望改為該原因）；(e) `source_available = true` 而沒有事件時，`bank.read_bundle` 已單檔拒絕（測試改用站快照版本不符的情形來證明 `bank_data`）；(f) 子程序的測試沒有固定時鐘（補上）。除 (c) 之外沒有修改實作。
- **突變**（確認測試會抓到違反）：以 scratchpad 的腳本逐一在原地改掉 `manifest.py` 或 `freeze_e2.py` 的一項檢查，執行 `pytest -x tests/test_e2_manifest.py tests/test_e2_freeze.py`，之後以原內容還原（每次斷言還原後位元相同；結束時兩檔的 SHA-256 前 16 碼 `1e3dcc1e7f41efcd`、`0a025ef4194c76aa` 與突變前相同）。**32 個突變全部被抓到**（一個佔位項沒有套用，不計）：

| # | 突變（`manifest.py`） | # | 突變（`freeze_e2.py`） |
| --- | --- | --- | --- |
| M01 | 不檢查 `real_trip` | F01 | 不拒絕合成清單進 `experiments/e2/freeze/` |
| M02 | 不比較 `manifest_id` 與 `created_at` 的日期 | F02 | 不呼叫 `guard.check_free_text` |
| M03 | 檔名語法改為 `search` | F03 | 不呼叫 `outgoing_problem` |
| M04 | `route_snapshots` 一律接受清單 | F04 | 不檢查產品的長度上限 |
| M05 | EF-6 不比較檔案集合 | F05 | 不比較重建的路線目錄 |
| M06 | EF-6 只含 `src/moto_copilot` | F06 | 不檢查確認案例的結構 |
| M07 | 不核對題目的 `route_id` 在 `route_snapshots`（C-7） | F07 | 不比較確認案例的結果 |
| M08 | 不比較 `counts` | F08 | 不檢查 OR-8 的涵蓋 |
| M09 | 不比較 `research_pace` | F09 | 不執行 OR-4、OR-5 |
| M10 | 追蹤檔與凍結資料檔不比較雜湊 | F10 | 不核對 FM-6 |
| M11 | 不檢查 `settings` | F11 | 不比較 E1 清單的雜湊 |
| M12 | `code.files` 的鍵不檢查語法 | F12 | 不檢查 E1 的綁定 |
| M13 | 計畫的宣告可以多於一次 | F13 | 不檢查清單與題庫的內容一致 |
| M14 | 不比較快照檔的雜湊 | F14 | `build-catalog` 可寫進凍結目錄 |
| | | F15 | 實的 E2 可綁合成的 E1 |
| | | F16 | 來回路線只給一個方向的空途經點清單 |
| | | F17 | 快照不經 `select_strict`（不比較雜湊與方法） |
| | | F18 | 不檢查 `route_text` |

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（實作 commit 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256`（`1465dbee…79cf`） |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

TI-FRZ-1 的回答：不觸及。本 Ticket 在 `experiments/e2/` 新增 `manifest.py` 與 `freeze_e2.py`，它們屬 EF-6 的範圍，不屬 FM-6。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；工作目錄的 `experiments/e2/`、`tests/` 與實作 commit 相同（本 worklog 尚未寫入時開始）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`。
- 2026-11-27 約 15:17 開始，約 15:27 結束。
- 結果：**`11997 passed in 597.64s (0:09:57)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。11997 ＝ 11621（#50 completion check 時的總數，run record 事件 49）＋ 376（新測試：288＋88）。之後的實作 commit `f43682a` 與受測的工作目錄相同（`git diff --quiet f43682a -- experiments tests src` → 沒有差異），所以沒有重跑。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5）。

### 8.4 E-8：範圍

- `git diff --name-only e5d3236 f43682a`：`experiments/e2/freeze_e2.py`、`experiments/e2/manifest.py`、`tests/test_e2_freeze.py`、`tests/test_e2_manifest.py`，都在 §6.0「可以新增或修改」的位置。本 worklog 在之後的 record-only commit。
- 不得修改的位置（`src`、`app`、`experiments/e1_lite`、`experiments/freeze`、`experiments/e2/ANALYSIS_PLAN.md`、`bank.py`、`oracle.py`、既有測試與 fixture、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs`、`CLAUDE.md`、`AGENTS.md`、`.claude`）以 `git diff --quiet` 核對 → 沒有變更（第 11 節）。
- `experiments/e2/freeze/` 不存在（測試的 autouse fixture 也在每個測試之後核對）。
- 換行：commit 中是 LF（`git ls-files --eol`：四個檔都是 `i/lf`）。

### 8.5 E-6：H-3、H-2 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-3**
- **每項結果與狀態陳述都對應到 evidence**：程式說明、測試與本 worklog 沒有任何 E2 的結果；W-E2-FREEZE 仍 BLOCKED，沒有以真實資料執行。兩個模組的說明都寫明以合成資料得到的輸出不是 E2 的結果（測試核對）。
- **凍結前沒有開啟保留行程的程式路徑**：兩個模組都不開啟 GPX、`data/` 或保留行程；E1 的核對只讀 E1 清單與 FM-6 的追蹤檔（AC(4) 的攔截測試），兩張研究用的表不讀（Runner 的 `verify_freeze`，RB-7）。
- **凍結紀律（判定 3.3 第 1 項）**：每一項檢查都在寫出之前（`refused()` 對每種拒絕斷言輸出目錄是空的）；只寫一次；寫出之後以 `verify_manifest` 自我核對；EF-6 的集合在讀任何檔之前比較；雜湊規則固定（EM-8），不是參數。
- **以失敗面檢查**：刻意找可能讓凍結比 SPEC 寬的地方——(a) 確認案例結構不合格不會被執行（F06）；(b) 涵蓋不足不會被接受（F08，D-49-8）；(c) 取決於休息的題目與暮光終缺漏而 FAIL 的題目一定停止（CL-E2-4、CL-E2-9 的測試；F09）；(d) 快照不會從其他檔回退（`select_strict`，F17）；(e) 路線目錄必須是 `build_catalog` 的輸出（F05；三種改法）；(f) 計數不能由呼叫者提供；(g) 實的 E2 不會綁合成的 E1（F15）。

**H-2**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 凍結清單沒有座標、`trip_id`、題目文字或私有路徑：所有字串欄位都有封閉語法（AC(2) 的「加一個字元就被拒絕」）；AC(8) 掃描合成凍結的輸出。
- 衍生輸出的位置：合成清單不進 `experiments/e2/freeze/`；路線目錄（含座標）不進兩個凍結目錄（D-49-12）；兩者都在寫出之前拒絕，目錄不會被建立。
- 送往第三方的內容：本 Ticket 不送出任何東西；題目文字在凍結時通過 `guard` 與 `outgoing_problem`（BK-3），這只是樣式比對，不宣稱通過的文字沒有私人地點（`planner.guard` 的限制原樣適用）。
- 測試中的座標都是 0°N 0°E 附近的合成值（東、北方向的公尺換算），只存在於 `tmp_path`。

### 8.6 E-7：用語

`manifest.py`、`freeze_e2.py`、兩個測試檔與本 worklog：沒有把保守估計稱為 P90 或任何百分位數；沒有把降雨機率 ≥ 70% 寫成官方警特報；沒有與 Google Maps 或一般導航比較；GR-1 的 10 次寫明是 MVP 的設定、沒有驗證；合成資料的數字沒有寫成 E2 的結果。測試檔中這些詞只出現在禁用詞清單。

### 8.7 E-3、E-4 與外部活動；私有資料

- **合成資料的產生方式**：沒有新增 fixture 檔。`tests/test_e2_freeze.py` 的 `make_world` 在每個測試的 `tmp_path` 中產生：(a) 13 個佔位的程式檔（`src/moto_copilot/`、`experiments/e1_lite/`、`experiments/e2/`）與一份合成的 E2 計畫（`plan_id: E2-AP-v1`）；(b) 合成的 E1 清單 `FM-20261201-01`：以 repo 的 `FM-20261120-01` 為底本（唯讀），改 id、`created_at`、`data_origin = synthetic`、兩張表的雜湊為虛構值、`code.files` 為該合成樹的 FM-6 指紋；(c) 兩個路線快照：以 `routing.build_snapshot` 建立、`SnapshotStore.put` 存入，路線是 0°N 0°E 附近的直線（單向 5 km；來回 3 km 去、3 km 回，相距 30 m），形狀由測試中的 polyline6 編碼器產生；(d) 路線目錄由腳本的 `build-catalog`（`build_catalog`）寫出；(e) 四個凍結資料檔：以 E2-2 的 `bundle-DB-01/02/03/05.json` 為模板（唯讀），換上合成的站（「合成加油站甲／乙」，在線旁 15 m）；(f) 12 題的題庫與標準答案：預期狀態是手算的常值（測試檔中 `QUESTIONS` 上方的註解寫出算式：規則 1 08:00 + 3600 s = 09:00 ≤ 17:00；規則 2 9.6 L 用去至多 0.24 L、終點 9.36 L ≥ 2.4 L；規則 3 PoP 20／80／null；規則 4 沒有來源是 UNKNOWN、封路是 FAIL），不是由 Oracle 算出後寫回；Oracle 只在凍結時核對它們；(g) E2-2 的 Profile、詞彙檔與 E2-4 的 53 個確認案例（唯讀複製）。`test_e2_manifest.py` 的清單是手寫的常值（虛構的雜湊）。沒有 `trip_id`、真實的軌跡、騎乘時間、預報或地名。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**；兩個測試檔的 autouse `no_network` 使任何 socket 連線失敗；子程序只執行本 Ticket 的模組（`-I` 匯入，或在 `tmp_path` 的世界上執行 `freeze_e2.py`）。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（`experiments/e1_lite/freeze.py` 只閱讀原始碼）。本 Ticket 的 `freeze_e2.py` 只在測試中對 `tmp_path` 執行。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3、H-2 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **BLOCKED 的子項：Pilot 的凍結清單。** EM-2 的 `purpose` 有 `pilot`，RN-1 的 `run --set pilot` 要求清單的 `purpose` 相同，但 SPEC 沒有定義 Pilot 清單的 `bank`／`answer_key` 指哪些檔（`E2-PILOT-v<N>.json` 沒有對應的段，BK-1 的 Pilot 檔同時含題目與答案）、`counts` 與 `run_order` 怎麼算（BK-3 的 12–15 不適用）、確認案例從哪裡來。**問題**：Pilot 的 E2 凍結清單中，`bank`、`answer_key` 各記哪一個檔，`counts` 的 BK-3 限制與 OR-8 的確認案例是否適用？本 Ticket 讓格式層接受 `pilot` 這個值，凍結腳本拒絕 `purpose = pilot`（D-49-14）；正式（`formal`）的部分不受影響 | **Design Authority**（Pilot 的執行本身仍屬 acceptor，B-E2-1） |
| C-2 | **BK-6 的 `waypoints=None` 與產品介面不合**：`build_catalog` 對 `routing` 路線拒絕 `None`，本 Ticket 以每個方向的空清單表示「沒有途經點」（D-49-6）。E2-7 的 RN-4 `resolve_route` 必須把同樣的空清單交給 A3（`ResolvedRoute.waypoints`），否則 RN-5 的 `catalog_version` 比較會停止；若 DA 的意思是使用詞彙檔的途經點（BK-7 的「途經點名稱」），BK-6、W-E2-DATA 與本腳本都要改 | **Design Authority**（確認讀法）；E2-7 的 Executor（資訊） |
| C-3 | **實的 E2 只綁實的 E1**（D-49-3）：SPEC 沒有逐字寫；若認為超出 EM-3，可移除 | Reviewer |
| C-4 | **呼叫 `contracts.freeze_manifest._route_snapshots_violations`**（底線名稱，D-49-1）：它在 FM-6 範圍內所以不會靜默改變，但不是公開函式 | Reviewer |
| C-5 | **OR-8 的涵蓋缺口也停止凍結**（D-49-8）：AC(6) 只寫結構與結果；若認為涵蓋屬 W-E2-BANK 的人工核對，可移除 | Reviewer |
| C-6 | **Issue #49 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、§6.3、第 14 節與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-7 | **追蹤檔的位置不強制**：BK-1 寫正式的題庫等放在 `experiments/e2/bank/`，但腳本接受呼叫者給的目錄（D-49-15）；W-E2-FREEZE 時由執行者給 `experiments/e2/bank/` | Reviewer；W-E2-FREEZE |
| C-8 | **OR-6「寫進凍結時的 Oracle 輸出」**：EM-2 的封閉鍵集合沒有它的位置，E2-3 的範圍也沒有；本 Ticket 沒有寫出任何 Oracle 輸出。敏感度的列可以由凍結的檔重算（`oracle.sensitivity_rows`），E2-5／E2-7 使用 | Design Authority（資訊）；E2-5 的 Executor |
| C-9 | **詞彙檔對 `plan.texts` 的核對**（D-48-19 寫「凍結腳本、Runner」）：不在 E2-3 的範圍，本腳本沒有建立 `PlaceVocabulary`；Runner 建立時核對 | E2-7 的 Executor（資訊） |
| C-10 | **Binding 觀測中有兩則 `<synthetic>`**：兩次網路中斷時 harness 寫入的錯誤紀錄（第 2 節），不是模型輸出 | 派工者（第 3.6 節的核對） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-5～E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\* 與 B-E2-\* 仍 BLOCKED（W-E2-FREEZE：以真實輸入執行本腳本並 commit）；AQ-E2-1～AQ-E2-3 待 acceptor | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

交接的結果：#48 C-7 → `content_violations` 與 M07；#48 C-9 → 合成世界的路線目錄由 `build_catalog` 產生，重建比較的三種改法都被拒絕；#50 C-1 → `manifest.file_refs`，凍結時以草稿清單、測試中以寫出的清單建立 `FileRef`；#50 C-6 → 沒有修改 `bank.py`。

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `f43682a`；SHA-256 是 `git show f43682a:<path> | sha256sum`）：
  - `experiments/e2/manifest.py`：`1e3dcc1e7f41efcd4153bb57c696ea2db379a5b22193fc42ff28a7b3f8172bcf`。
  - `experiments/e2/freeze_e2.py`：`0a025ef4194c76aa96bc63407c4fab88709209b00e2dbd92f75806556c10c1c7`。
  - `tests/test_e2_manifest.py`：`b4e2a62f5154d07bde1e996b2a118703a8454b1f96453eb0d8c488f9ff21cd9b`。
  - `tests/test_e2_freeze.py`：`4eba946f240242bba1faab2d386d733ac407a80024c5c0dd6290a8eee196935b`。
- 新增：本 worklog `docs/governance/records/worklog/issue-49.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `f43682a`：實作與測試（受審 subject）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改 `bank.py`、`oracle.py`、`ANALYSIS_PLAN.md`、它們的測試與 fixture，也沒有修改其他既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`E2-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有以真實資料執行凍結腳本；沒有取得路線快照、凍結資料或任何真實資料；沒有把任何檔放進 `experiments/e2/freeze/` 或 `experiments/e2/bank/`。W-E2-FREEZE 仍 BLOCKED；E2 仍是 NOT RUN。
- 沒有修改 GitHub Issue #49，也沒有讀取它；沒有修改 run record。
- 沒有網路、API 或 LLM 請求；沒有任何支出；沒有建立 `SpendAuthorization` 或任何 client。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有實作 Pilot 的凍結清單（C-1）、OR-6 的輸出、Runner、指標或報告。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 的讀法列在第 10 節（C-1 BLOCKED 交 DA；C-2 請 DA 確認）。

## 13. Correction before R1（K-1、K-2；CL-E2-12、CL-E2-14）

### 13.1 依據與範圍

- **指示**：Orchestrator 在 R1 之前的修正派工（HEAD `076dd6a`，run record 事件 53～54）。
- **DA 的裁決**：`docs/governance/records/decisions/decision-20261127-issue49-qda.md`（commit `14f592c`；`git show 076dd6a:<path> | sha256sum` → `f839ce4c1e94d3d8c0e7d190e8631502a97dba819a0f69eeefc60c813307b572`），追加 SPEC-E2 第 14 節的 CL-E2-12～CL-E2-14（`derivation-spec-e2.md` 於 `076dd6a` 的 SHA-256 `d6a4ca3fe0f0fabf300c9223ed4d974406fcdf7983a964d48bfebf5f07723822`）。全文讀過。
  - C-1 → **CL-E2-12**：Pilot 的凍結清單在 v1 的範圍內，`f43682a` 的拒絕（D-49-14）不正確 → K-1。
  - C-2 → **CL-E2-13**：每個路段方向一個空清單在契約內（D-49-6 不改）。
  - C-8 → **CL-E2-14**：不新增欄位；凍結時以 `oracle.sensitivity_rows` 算出並印出 AP2-6 的計數，算不出就停止 → K-2。
- **範圍**：只有 K-1、K-2。只修改 `experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`、`tests/test_e2_manifest.py`、`tests/test_e2_freeze.py` 與本 worklog；`bank.py`、`oracle.py` 與它們的測試、fixture 沒有修改；§6.0 的禁令原樣適用。
- **新增的 AC**：E2-3 **AC(11)**（Pilot 清單依 CL-E2-12 凍結與核對）；AC(6) 的位置拒絕另含「`pilot` 的清單一律拒絕」；E2-3 **AC(12)**（CL-E2-14）。

### 13.2 修正

| # | 檔 | 修正 |
| --- | --- | --- |
| K-1 | `manifest.py` | `bank`／`answer_key` 的檔名語法依 `purpose`：`pilot` 時兩段都必須是 `E2-PILOT-v<N>.json`，而且兩段（`file` 與 `sha256`）相等；`formal` 照舊（`E2-BANK`／`E2-KEY`）。`counts`：`pilot` 時 `n_total = 3`，BK-3 的題數限制不適用，恆等式照舊。`run_order`：`pilot` 時是 `P[0-9]`，`formal` 照舊只接受 `Q[0-9]{2}`。新增 `counts_of(questions, answers)`（`bank.counts` 的同一定義，供 Pilot 使用，不修改 `bank.py`）。`content_violations`、`verify_files`、`file_refs` 依 `purpose`：Pilot 檔以 `bank.read_pilot` 讀、以 `bank.pilot_violations`／`pilot_data_violations` 核對，`file_refs` 給 `load_frozen_pilot` 的 `pilot_file` |
| K-1 | `freeze_e2.py` | 移除 `purpose_not_defined`。`pilot` 時 `--bank-id` 與 `--key-id` 必須是同一個 `E2-PILOT-v<N>`（讀一次，兩段共用）；以 `oracle.load_frozen_pilot` 讀檔；題目文字的 `guard`、`outgoing_problem` 與長度、BK-6 的重建、OR-4、OR-5 照常；OR-8（結構、結果、涵蓋）只對 `formal` 執行；`counts` 以 `counts_of` 從 Pilot 檔計算；`pilot` 的清單寫進 `experiments/e2/freeze/`（含子目錄，兩個 repo 根，不論 `data_origin`）時在寫出任何檔之前拒絕（`pilot_in_freeze_directory`，在合成清單的位置檢查之前） |
| K-2 | `freeze_e2.py` | 在 `freeze_violations` 之後執行 `oracle.sensitivity_rows(frozen)`；`OracleInputError` 時在寫出任何檔之前拒絕（`sensitivity`）。新增 `sensitivity_counts(rows)`：真實與模擬兩列各自的分母（納入的列）、額外的規則 3 FAIL（方案 A FAIL、方案 B 不是 FAIL）、由可行轉為不可行（方案 B `FEASIBLE`／`CONDITIONAL`、方案 A `INFEASIBLE`），與未納入的列數（CL-E2-10 (ii)）。`FreezeResult` 多一個 `sensitivity`；標準輸出在清單的 SHA-256 之後加印 7 行計數（`formal` 與 `pilot` 都印）。清單沒有新增欄位（EM-2 不變） |

**D-49-14 改為**：`purpose = pilot` 依 CL-E2-12 凍結。**新增的決定**：

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-49-18 | **Pilot 檔的 id 以 `--bank-id` 與 `--key-id` 同時給同一個 `E2-PILOT-v<N>`**（不另設參數）；兩者不同或不是 Pilot 的 id 時拒絕 | CL-E2-12 (1)：兩段指向同一個檔 |
| D-49-19 | **`pilot` 的位置檢查先於合成清單的位置檢查**，所以合成的 Pilot 放進 `experiments/e2/freeze/` 時報 `pilot_in_freeze_directory` | CL-E2-12 (6)：不論 `data_origin` |
| D-49-20 | **AP2-6 的兩個數只計納入的列**；「額外的規則 3 FAIL」的方案 B 是 PASS 或 UNKNOWN 都算；「由可行轉為不可行」只看兩種預期狀態，不另要求規則 3 不同 | AP2-6 的定義原文；CL-E2-10 (ii) |
| D-49-21 | **標準輸出的順序**：前 6 行照舊（最後一行是清單的 SHA-256），之後 7 行是敏感度的計數 | EM-9（只有計數與 SHA-256）；AC(9) 不變 |

### 13.3 測試（AC 表的更新）

測試檔的新數字：`tests/test_e2_manifest.py` **303 個測試**（新增 15）、`tests/test_e2_freeze.py` **108 個測試**（新增 19、刪除 1：`test_ac6_a_pilot_freeze_is_refused_as_not_defined`，它證明的是已被 CL-E2-12 否定的拒絕）。既有測試的修改：`test_ac6_counts_that_do_not_agree_with_the_bank_are_refused` 的替身配合 `_counts` 的新參數；兩個 AC(9) 測試的行數由 6 改為 13（清單的 SHA-256 仍在第 6 行）。其他既有測試沒有修改，全部通過。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (11) | 合成的 3 題 Pilot 凍結成功並通過自我核對 | `test_ac11_a_synthetic_three_question_pilot_freezes_and_self_verifies`（`bank`＝`answer_key`＝Pilot 檔與它的規則 T 雜湊；`counts` 手算為 3／3／0／2／1／2；`run_order` `P1`～`P3`；`verify_manifest` 通過；`file_refs` 的 `load_frozen_pilot` 沒有 OR-4、OR-5 的違反、沒有確認案例）；格式層：`test_ac11_a_pilot_manifest_has_the_same_format_and_no_violation`；`test_ac11_content_of_a_pilot_manifest_is_checked_against_the_pilot_file`（E2-2 的 Pilot fixture，唯讀）；`test_ac11_file_refs_of_a_pilot_are_the_ones_load_frozen_pilot_takes`；`test_ac11_counts_of_is_the_definition_of_bank_counts` | PASS |
| (11) | 2 題、4 題被拒絕 | `test_ac11_a_pilot_of_two_or_four_questions_is_refused[2]`；格式層：`test_ac11_a_pilot_has_exactly_three_questions[2]`；BK-3 的限制不適用而恆等式照舊：`test_ac11_bk3_limits_do_not_apply_to_a_pilot_but_the_identities_do` | PASS |
| (11) | `bank` 與 `answer_key` 不相等 | `test_ac11_bank_and_answer_key_must_be_the_one_pilot_file`（另一個 Pilot 檔；正式的題庫與標準答案）；格式層：`test_ac11_bank_and_answer_key_of_a_pilot_are_one_file_and_hash`；`test_ac11_a_pilot_names_pilot_files_and_a_formal_manifest_never_does[2]` | PASS |
| (11) | `Q` 題號 | `test_ac11_q_ids_in_a_pilot_are_refused`；格式層：`test_ac11_the_run_order_of_a_pilot_is_three_distinct_p_ids[4]`；正式清單不接受 `P`：`test_ac11_a_formal_manifest_refuses_p_ids` | PASS |
| (11)、(6) | 寫進 `experiments/e2/freeze/` | `test_ac11_ac6_a_pilot_manifest_inside_experiments_e2_freeze_is_refused[4]`（`synthetic`／`real` × 該目錄／子目錄；目錄沒有被建立）；本 repo 的該目錄：`test_ac11_a_pilot_inside_this_repositorys_experiments_e2_freeze_is_refused` | PASS |
| (11) | 題目文字的檢查、OR-4／OR-5 照用；OR-8 不適用 | `test_ac11_the_question_text_checks_apply_to_a_pilot`；`test_ac11_or4_and_or5_apply_to_a_pilot`；`test_ac11_or8_does_not_apply_to_a_pilot`（三個 OR-8 函式被換成會失敗的替身，Pilot 照常凍結） | PASS |
| (11) 補充 | Pilot 的自我核對；正式的凍結不受影響 | `test_ac11_the_pilot_self_check_stops_on_a_changed_pilot_file`；`test_ac11_the_formal_freeze_is_unchanged_by_the_pilot_files` | PASS |
| (12) | 印出的計數等於 `sensitivity_rows` 的彙總 | `test_ac12_the_sensitivity_counts_are_the_rows_of_the_frozen_set`（Q12 改成只有折返點後第一段高降雨機率：方案 A FAIL、方案 B PASS，手算真實列 4／1／1、模擬列 1／0／0、未納入 0；等於由寫出的清單重新載入後 `sensitivity_counts(sensitivity_rows(...))`；清單的鍵集合不變）；`test_ac12_the_counts_are_printed_on_standard_output`；`test_ac12_each_printed_line_carries_its_own_count`（每一行的數字都不同）；`test_ac12_sensitivity_counts_follow_ap2_6`（8 列的合成列，含未納入與方案 B 是 UNKNOWN 的列）；`test_ac12_a_pilot_prints_its_sensitivity_counts_too` | PASS |
| (12) | 使 `sensitivity_rows` 失敗的輸入使凍結停止、沒有寫出檔案 | `test_ac12_a_failing_sensitivity_computation_stops_the_freeze_before_writing`（以替身使 `sensitivity_rows` 拋出 `OracleInputError`：它只在規則 1 取決於休息安排時拋出，而那種題目已由 OR-5 的 `OR5-RULE1-REST` 先停止，所以合格的輸入無法自然觸發） | PASS |

第 5 節 AC(1)～(10) 的其他列不變，仍全部 PASS（第 13.4 節的完整 pytest）。

### 13.4 Self-verification

- `tests/test_e2_manifest.py` 與 `tests/test_e2_freeze.py` 一起執行：`411 passed`。
- **突變**（新程式，`mutate2.py`，同一做法；每次斷言還原後位元相同，結束時兩檔的 SHA-256 前 16 碼 `3b652f261dd0b433`、`408187db5b6309cf` 與突變前相同）：21 個突變，**19 個被抓到**；KF12（交換兩行印出的值）第一次存活，因為合成世界的兩個數相同，新增 `test_ac12_each_printed_line_carries_its_own_count` 之後被抓到；**2 個存活且是等價的**：KF10（以 `rule3_b is not None` 取代 `included`：`oracle.sensitivity` 對未納入的列一律給 `rule3_b = None`、對納入的列一律有值）、KF13（Pilot 的 `answer_key` 再以 `read_pilot` 讀一次同一個檔：內容與雜湊相同，只多一次讀取）。

| # | 突變 | 結果 | # | 突變 | 結果 |
| --- | --- | --- | --- | --- | --- |
| KM1 | Pilot 用正式的檔名語法 | 抓到 | KF5 | 敏感度一律以空列計算 | 抓到 |
| KM2 | 不比較 Pilot 的兩段 | 抓到 | KF6 | 不攔 `OracleInputError` | 抓到 |
| KM3 | 不檢查 `n_total = 3` | 抓到 | KF7 | 方案 B 只有 PASS 才算額外 FAIL | 抓到 |
| KM4 | Pilot 接受 `Q` 題號 | 抓到 | KF8 | 轉為不可行不看方案 A | 抓到 |
| KM5 | 內容不核對兩段是同一檔 | 抓到 | KF9 | 未納入一律 0 | 抓到 |
| KM6 | `counts_of` 只把 FEASIBLE 算可行 | 抓到 | KF10 | 分母以 `rule3_b` 判定納入 | 等價 |
| KM7 | Pilot 的資料核對用正式的函式 | 抓到 | KF11 | Pilot 的 `counts` 用 `bank.counts` | 抓到 |
| KM8 | Pilot 以正式的讀取函式讀 | 抓到 | KF12 | 印出的兩行對調 | 抓到（加測試後） |
| KF1 | 不拒絕 Pilot 進凍結目錄 | 抓到 | KF13 | Pilot 的 `answer_key` 再讀一次 | 等價 |
| KF2 | 不要求兩個 id 相同 | 抓到 | | | |
| KF3 | Pilot 也執行 OR-8 | 抓到 | | | |
| KF4 | Pilot 以 `load_frozen` 讀 | 抓到 | | | |

- **`manifest.py` 的匯入閉包不變**：匯入仍只有標準函式庫、`bank` 與 `moto_copilot.contracts.freeze_manifest`；AC(10) 的四個測試（AST 閉包恰為 `{manifest, bank}`、沒有 DD-E2-5(1) 的模組、沒有動態匯入、全新的 `-I` 匯入只載入 `contracts`）照常通過。
- **FM-6**：`code_fingerprint(repo_root)` 16 個檔與 `FM-20261120-01` 完全相同；`E1-AP-v1` 的規則 T 雜湊相同；`FM-20261120-01` 的規則 T `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`，`manifest_violations` 是 `[]`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- **`experiments/e2/freeze/` 仍不存在**（autouse fixture 在每個測試之後核對）。
- **範圍**：`git diff --name-only 076dd6a 3c5cc31` 只有上列四個檔；`git diff --quiet 076dd6a 3c5cc31 -- src app experiments/e1_lite experiments/freeze experiments/e2/ANALYSIS_PLAN.md experiments/e2/bank.py experiments/e2/oracle.py tests/test_e2_bank.py tests/test_e2_oracle.py tests/fixtures pyproject.toml .gitignore DESIGN.md README.md CLAUDE.md AGENTS.md .claude docs` → exit 0。commit 中是 LF（`i/lf`）。
- **完整 pytest**（主 checkout、既有的 `.venv`；工作目錄的程式與測試與修正 commit `3c5cc31` 相同）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，2026-11-27 約 19:05 開始、約 19:10 結束，**`12032 passed in 308.49s (0:05:08)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。12032 ＝ 11997（cycle 1）＋ 35（新增 15＋20、刪除 1 之後的淨增：288→303、88→108）。沒有新增 xfail／skip；其他 Spec 的既有測試沒有修改（E-5）。
- 用語（E-7）與 H-2、H-3 的核對同第 8.5、8.6 節：Pilot 的輸出不是 E2 的結果（`freeze_e2.py` 的說明寫明）；Pilot 的清單不進凍結目錄（CL-E2-12 (6)）。

### 13.5 Concerns 的現況

| # | 現況 |
| --- | --- |
| C-1 | **已由 CL-E2-12 處置**（K-1 完成）。不再 BLOCKED。真實 Pilot 清單的位置與 commit 屬 W-E2-PILOT（acceptor） |
| C-2 | **已由 CL-E2-13 處置**：D-49-6 在契約內，不改。E2-7 必須以同一個每方向空清單交給 A3（E2-7 的新 AC(13)） |
| C-3～C-5、C-7 | 未變（交 Reviewer） |
| C-6 | 未變（Issue #49 的內文沒有讀回） |
| C-8 | **已由 CL-E2-14 處置**（K-2 完成）；E2-5 以 `oracle.sensitivity_rows` 重算（E2-5 的 AC(6)） |
| C-9 | 未變（交 E2-7） |
| C-10 | 未變（binding 觀測見第 13.6 節） |
| C-11（新） | **AC(12) 的失敗路徑以替身證明**：合格的輸入在 `freeze_violations` 之後不會使 `sensitivity_rows` 失敗（第 13.3 節）。交 Reviewer 知悉 |

### 13.6 Binding、commit

- 本段工作與前段同一個 agent（`a0a5fe0eb9dce50f1`）的續派；binding 的自我觀測（修正 commit 之後、worklog commit 之前，整個 agent 的 `.jsonl`）：{(`claude-opus-5-5`, `high`): 228 則, (`<synthetic>`, `None`): 2 則}；兩則 `<synthetic>` 仍是第 2 節的兩次網路中斷，本段沒有新增。正式核對由派工者進行。沒有派工任何 bounded assignment 或其他 subagent。
- 修正 commit：`3c5cc31`（四個檔；只 stage 它們）。SHA-256（`git show 3c5cc31:<path> | sha256sum`）：`manifest.py` `3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8`；`freeze_e2.py` `408187db5b6309cf06c21612960118fadda6938e9d7c91aaa2bccd1f8a0c00ba`；`tests/test_e2_manifest.py` `b4538fa4914710e65da555219e71b87ec86b0019fe61a41a5304449b6082b916`；`tests/test_e2_freeze.py` `a46ff08591e3f3532fa47903a6c1723b83862c3d85735e03d1a4f0b5a12fd36a`。本 worklog 的更新在之後的 record-only commit；hash 由 return 記錄。沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案；沒有 push。

## 14. 結案（P8）

依 Orchestrator 的結案派工（HEAD `3b258df`，run record 事件 57～58）寫入；record-only，沒有修改程式、測試、run record、audit record 或 decision records，也沒有呼叫 GitHub。

### 14.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-49-c1-r1.md`（SHA-256 `65e017cfa125c4b7064f815502caeea1f2c060699dce456aba813db406fb5462`） |
| 種類 | Ticket independent audit，R1，cycle 1（不是 SIA） |
| Reviewer | `primary_reviewer`：agy `gemini-4-neon-medium`（Medium；Bindings m8 的 O-7）；fresh context，worktree `ag49r1`；session 層級的 binding 證據由派工者核對並記於 run record 事件 57 |
| Subject | `850f403`（BASE `1188ff3`；實作 `f43682a` ＋ R1 前的修正 `3c5cc31`） |
| Verdict | **PASS**：blocking 0、non-blocking 0、routing signal 0 |
| Reviewer 自行執行的核對 | 目標測試兩輪各 `411 passed`；自行植入的 12 個突變全部被抓到；AST 與 `-I` 的匯入閉包；AC(1)～(12) 逐條附證據；FM-6、凍結目錄、私有資料閘門；`freeze_e2.py` 匯入產品模組依 DD-E2-5(4) 判為允許 |
| NOT VERIFIED（Reviewer 記錄） | R1 派工的 binding 證據（派工者核對）；`850f403` 上的完整 pytest（agy shell 的限制；本 worklog 第 13.4 節以修正 commit 的工作目錄執行 `12032 passed`）；以真實資料執行 `freeze_e2.py`（W-E2-FREEZE，acceptor） |

沒有 finding，所以沒有 correction cycle 2，也沒有 R2。

### 14.2 Design Authority 的紀錄

| Record | 內容 |
| --- | --- |
| `decision-20261127-issue49-qda.md`（commit `14f592c`；`076dd6a` 上的 SHA-256 `f839ce4c1e94d3d8c0e7d190e8631502a97dba819a0f69eeefc60c813307b572`） | C-1 → **CL-E2-12**（Pilot 的凍結清單在 v1 範圍內；K-1）；C-2 → **CL-E2-13**（每方向空清單是 `waypoints=None` 的正確寫法，D-49-6 在契約內）；C-8 → **CL-E2-14**（不新增欄位；凍結時以 `sensitivity_rows` 算出並印出 AP2-6 的計數；K-2）；E2-3 新 AC(11)、AC(12)，AC(6) 擴充；E2-5 新 AC(11) 與 AC(6) 補足；E2-7 新 AC(13)、AC(14) |

SPEC-E2 第 14 節因此追加 CL-E2-12～CL-E2-14（`derivation-spec-e2.md` 在 `076dd6a` 的 SHA-256 `d6a4ca3f…3822`）。

### 14.3 實作的歷程

| 階段 | Commit | 內容 |
| --- | --- | --- |
| cycle 1 實作 | `f43682a` | `manifest.py`、`freeze_e2.py`、兩個測試檔（288＋88 個測試）；完整 pytest `11997 passed` |
| cycle 1 worklog | `ce93154` | 第 1～12 節；記錄兩次網路中斷（第 2 節） |
| R1 之前的修正 | `3c5cc31` | K-1（Pilot 清單，CL-E2-12）、K-2（凍結時的 OR-6，CL-E2-14）；303＋108 個測試；完整 pytest `12032 passed` |
| 修正的 worklog | `58fcf2f` | 第 13 節 |
| R1 | （audit record，Reviewer 自寫） | PASS |
| 結案 | 本 commit | 第 14 節 |

### 14.4 C-1～C-11 的結果

| # | 事項 | 結果 | 剩餘工作的 owner |
| --- | --- | --- | --- |
| C-1 | Pilot 的凍結清單（BLOCKED 交 DA） | **CL-E2-12**；K-1 完成（`3c5cc31`），R1 確認正確落實。**結束** | Pilot 的執行與標示：**E2-7**（AC(14)：`run --set pilot` 3 題 × 3 組、`purpose` 不符時拒絕）、**E2-5**（AC(11)：「PILOT — not an E2 result」、不產生 H2）；真實 Pilot 清單的位置與 commit：W-E2-PILOT（acceptor） |
| C-2 | BK-6 的 `waypoints=None` | **CL-E2-13**：每方向空清單在契約內，不改。**對 E2-3 結束** | **E2-7**（AC(13)：`resolve_route` 交給 A3 同一個每方向空清單的對應，A3 的 `catalog_version` 等於凍結的值） |
| C-3 | 實的 E2 只綁實的 E1 | R1：within contract（H-3 的 fail-closed；R1 的突變 `M5_real_e2_real_e1` 被抓到）。**結束** | — |
| C-4 | 重用 `_route_snapshots_violations` | R1：within contract（該函式受 FM-6 凍結）。**結束** | — |
| C-5 | OR-8 的涵蓋缺口也停止凍結 | R1：within contract（EM-9 要求完成 OR-8 之後才寫出）。**結束** | — |
| C-6 | 沒有讀回 Issue #49 的內文 | R1：within contract（派工 pack 附內文，雜湊與 run record 相同）。**結束** | — |
| C-7 | 追蹤檔的位置不強制 | R1：within contract（清單只記檔名；合成測試需要呼叫者指定的目錄）。**對 E2-3 結束** | **W-E2-FREEZE**：以真實輸入執行時以 `--tracked-dir experiments/e2/bank/`（BK-1）給正式的題庫等 |
| C-8 | OR-6 的凍結時輸出 | **CL-E2-14**；K-2 完成（`3c5cc31`），R1 確認。**結束** | E2-5：敏感度以 `oracle.sensitivity_rows` 重算，與凍結時印出的計數相同（E2-5 的 AC(6) 補足） |
| C-9 | 詞彙檔對 `plan.texts` 的核對 | R1：within contract（不在 E2-3 的範圍）。**對 E2-3 結束** | **E2-7**（Runner 建立 `PlaceVocabulary` 時核對） |
| C-10 | Binding 觀測中的兩則 `<synthetic>` | R1：不在 Reviewer 的 subject；派工者已核對為兩次斷網的錯誤紀錄（run record 事件 51、55）。**結束** | — |
| C-11 | AC(12) 的失敗路徑以替身證明 | R1：within contract（`sensitivity()` 只在規則 1 取決於休息時拋出，OR-5 先停止）。**結束** | — |
| R-1 | Independent audit | R1 PASS。**結束** | — |
| R-2 | E2-5～E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\*、B-E2-\*；AQ-E2-1～AQ-E2-3 | 不屬本 Ticket | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | 不屬本 Ticket | acceptor（RB-1） |

### 14.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

- **W-E2-FREEZE**：以真實輸入執行 `freeze_e2.py` 並 commit 正式的 E2 凍結清單——BLOCKED（第 4.4 節 G2-5～G2-15 的 acceptor 輸入與授權）。本 Ticket 沒有產生任何真實的 E2 凍結清單，`experiments/e2/freeze/` 不存在。
- **W-E2-PILOT**、**W-E2-RUN**：Pilot 與正式 E2 的執行——NOT RUN（RB-4 的支出未授權）。
- 本 Ticket 以合成資料得到的任何數字（含敏感度的計數）都不是 E2 的結果。

### 14.6 Binding 與紀錄

- 本段與前兩段是同一個 agent（`a0a5fe0eb9dce50f1`）的續派；正式的 binding 核對由派工者進行（run record）。沒有派工任何 bounded assignment 或其他 subagent。
- 本結案只 stage 本 worklog；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、audit 或 decision records；沒有 push。
- Ticket 的 completion 由 Orchestrator 判定（orch-default §7）。
