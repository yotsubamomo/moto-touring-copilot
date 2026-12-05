# Worklog — Issue #59（E2-10）：分析計畫 `E2-AP-v3`

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-10（GitHub Issue #59），SPEC-E2 v1 第 14 節追加的第 6.9 節（CL-E2-25），cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 144 是本次派工；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（§6.9：E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 10 節，C-1 交 Design Authority；沒有阻擋的事項）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run7-e2`，HEAD `ffb43fd`。工作期間別人的 commits `dbece42`～`48029f7`（#56 的 R2 與結案、W-SRC-PROBE 的紀錄、`derivation-spec-src.md`、`experiments/cwa_probe/results/probe-20261128.json`）進入 branch，與本 Ticket 的檔案不重疊。並行：SRC-2（#56）的 R2 在另一個 worktree；SRC-2 的 Executor 可能更新本 checkout 的 `issue-56.md`。本 Executor 不碰它，只以 `git commit --only -- <paths>` 提交自己的檔案 |
| 受審 subject | **`598aef7`**（`experiments/e2/ANALYSIS_PLAN_v3.md` 與 `tests/test_e2_analysis_plan_v3.py`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #59。SHA-256 是 `git show HEAD:<path> | sha256sum`（LF，HEAD `ffb43fd`）；`git diff --stat 22daf32 ffb43fd` 只有 run record 4 行（Issue 建立之後 decisions 沒有變更）。

| 層 | 檔案或位置 | 識別 |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`derivation-spec-e2.md`，commit `22daf32`（加入 CL-E2-25 與第 6.9 節的 commit；run record 事件 143） | `7cb027f33a028e73e8feb632aae38dc9c3834cdf1d5c306b1a201dd7aca42700` |
| Ticket | Issue #59：§6.0 全文＋§6.9 全文＋引用行 | 派工與 run record 第 4 節的 body SHA-256 `a0ec193602fc3d4260294b72f9d66fb79fce4954f278d89ae77086ba4292f537`。**離線重建沒有得到相同的雜湊**（C-4）：以 #54 的做法（`22daf32` 的 §6.0、§6.9 各自去掉首尾空白，以兩個 LF 接上引用行，另試 commit 寫法與結尾 LF 的變化）得到的都不是上值。沒有網路，沒有讀取 GitHub；契約的內容直接讀 `22daf32` 的 §6.0、§6.8、§6.9 與 §14 |
| 觸發的 SIA | `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`（agy，BLOCKING），finding SIA-E2-01 | `36602c321e44975a507ad6ec1e9c93c898faa10ad3b68f74a41db08af98c2d2f` |
| CL-E2-24 的依據 | `decision-20261128-w-pln-live.md` 第 12 節 | `e166fd8fbab577de2e0c9600ca923834e8dccd4972a175e6f48554d811bf7902` |
| acceptor 的決定 D-1～D-16 | `decision-20261127-acceptor-authorizations.md`（D-6、D-7、D-9 的列與 #54 時相同） | `ad42e6cbb33156623dd799aeb87db6bf243c8c4dbb2a68429b90e3cb91eb60e9` |
| CL-E2-15、E2-8 的定義 | `decision-20261127-e2-aq-answers-qda.md` | `aa5bd9fb76dcedd507feca0c8aab6b3b23451aca44fe2962f011185a1fd01a91` |
| CL-E2-2 | `decision-20261127-e2-number-consistency-qda.md` | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| CL-E2-3～CL-E2-5 | `decision-20261127-e2-obs-nc-qda.md` | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |

讀取的契約內容：Bindings（含第 3、5、7 節）、`.claude/agents/gov-executor.md` 的角色指示、治理 §3.5、§3.7、§3.8、impl-default §3～§5、§9；SPEC-E2 第 4.1、4.4、5、6.0、6.8、6.9、14 節（CL-E2-1～CL-E2-25 與各段前言）；SIA record 的 SIA-E2-01（`ANALYSIS_PLAN_v2.md:6`、`:62`、`:266` 的證據）；`decision-20261128-w-pln-live.md` 第 12 節；上表的 decision records。先例：`experiments/e2/ANALYSIS_PLAN_v2.md`、`tests/test_e2_analysis_plan_v2.py`、worklog `issue-54.md`、R1 record `issue-54-c1-r1.md`（R1-54-01：過時的 docstring）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor`），subagent，agentId `a8bfe65081e255ced`（`agent-a8bfe65081e255ced.meta.json`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，實作 commit 之前 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，107 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工** `gov-investigator`、`gov-bounded-worker` 或其他 subagent。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**：`experiments/e2/ANALYSIS_PLAN_v3.md`（298 行）、`tests/test_e2_analysis_plan_v3.py`（280 個測試）、本 worklog。

**沒有修改**：`experiments/e2/ANALYSIS_PLAN.md`（v1）、`experiments/e2/ANALYSIS_PLAN_v2.md`（v2）、`tests/test_e2_analysis_plan.py`、`tests/test_e2_analysis_plan_v2.py`、`experiments/e2/` 下所有 `.py`（含 `prompts.py`）、`src/`（含 FM-6 與 `planner/llm/prompts.py`）、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、既有測試與 fixtures、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外；含 `issue-56.md` 與 run record）、`CLAUDE.md`、`AGENTS.md`、`.claude/`、GitHub Issue。

**排除（§6.9）**：計畫內容的新增或修改（只轉寫；沒有發現需要先由 DA 裁決才能轉寫的矛盾，第 10 節的 C-1 是 AC 之間的張力，交 DA 確認讀法）；E2 凍結清單的產生。

## 4. Work performed

1. 讀第 1 節的契約、SIA record、先例與 R1-54-01。
2. 以 session 暫存目錄中的產生腳本，由追蹤中的 `ANALYSIS_PLAN_v2.md` 出發，作封閉的編輯（每一處 `assert count == 1`）：檔首、第 0 節的編輯清單與讀法、各節前言；新增的每一段原文都由腳本以 `git show 22daf32:` 從 SPEC-E2 抽取（保證逐字）。腳本不進 git；repo 內的測試另寫一套抽取，不依賴腳本。之後逐段讀過新增與修改的文字，以 Edit 改了兩處本檔自己的文字（第 0 節的「CL-E2-21 (1)、(2)」與「改讀表之後的」）。
3. 撰寫 `tests/test_e2_analysis_plan_v3.py`（以 `tests/test_e2_analysis_plan_v2.py` 的方式，另加 §6.9 的檢查與 DA 要求的掃描）。
4. 主 checkout 的完整 pytest（第 8.3 節）；範圍、FM-6、兩個 `prompts.py`、隱私與用語的核對。
5. 實作 commit；新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表

測試檔：`tests/test_e2_analysis_plan_v3.py`（`[n]` 是 parametrize 的案例數）。共 **280 個測試**，在第 8.3 節的完整 pytest 中全部 PASS。它只讀追蹤中的 v3、v2（`git` 工作目錄）、`22daf32` 的 SPEC-E2、五份 decision records 與 `DESIGN.md`（`git show`）、`E2-AP-v1`、`E1-AP-v1`、`FM-20261120-01.json`、FM-6 的程式與兩個 `prompts.py`；突變只寫 `tmp_path`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| 範圍：檔首 | 恰一個 `plan_id: E2-AP-v3`（第 3 行）、寫定日期、「正式執行開始之後不改」、Spec（commit `22daf32`）、CL-E2-25 與 SIA-E2-01、decision records（含 `w-pln-live` 第 12 節）、OC-1、Issue #59；與 v2 的關係（取代 v2 成為第一階段的計畫，v1、v2 保留）；EM-4 接受本檔的路徑 | `test_plan_is_strict_utf8_without_bom_and_ends_with_newline`；`test_header_has_exactly_one_valid_plan_id_declaration`（`manifest.declared_plan_id`、`plan_paths("E2-AP-v3")`）；`test_header_has_date_invariance_spec_commit_records_outcome_contract_and_ticket`；`test_header_states_the_relation_to_e2_ap_v2`；`test_spec_cited_is_the_one_with_cl_e2_25_and_the_e2_10_ticket_section` | PASS |
| 範圍：轉寫的封閉清單 | 每一行轉寫的標記、來源、原文逐字、所屬的節、不重複、不缺（90 個標記）；每一列表格是來源的整列；不轉寫的五段沒有出現；只取一項的 clarification 恰為六個；CL-E2-2～CL-E2-25 每一個都有轉寫；v2 的每一個標記與表格列都在 v3 | `test_closed_edit_list_is_stated`；`test_every_transcription_is_verbatim_known_and_in_its_section`；`test_transcription_equals_its_source[90]`；`test_every_table_row_is_a_source_row_in_its_section`；`test_passages_the_edit_list_excludes_are_not_transcribed`；`test_split_clarifications_are_only_the_six_declared`；`test_every_clarification_cl_e2_2_to_cl_e2_25_is_transcribed`；`test_v2_transcriptions_are_all_carried_into_v3`；`test_corrections_follow_the_passages_they_correct` | PASS |
| (1) §6.8 AC(1) | AP2-1～AP2-10 的條件（含 CL-E2-18）；AP2-4 依 CL-E2-2；AP2-6 依 CL-E2-10 (ii)、CL-E2-14 | `test_ap2_items_appear_once_each_in_spec_order`；`test_ac1_conditions_are_in_their_ap2_item[17]`；`test_ap2_4_nc_definitions_are_cl_e2_2_rows[7]`；`test_ap2_4_is_per_cl_e2_2_and_the_original_is_not_transcribed` | PASS |
| (1) §6.8 AC(2) | EA-2、OF-1～OF-7、OR-3、OR-4、OR-5、OR-9、CL-E2-8、CL-E2-11、CL-E2-12 | `test_ac2_content_is_in_its_transcription_and_section[21]` | PASS |
| (1) §6.8 AC(3) | AP2-9 的各項、D-A3-1、VP-D1、RT-D1、NC-D1～NC-D6、流程差異 | `test_ac3_disclosure_equals_its_record_and_spec_section_14[3]`；`test_ac3_nc_disclosures_are_cl_e2_2_rows_inside_ap2_9[6]`；`test_ac3_ap2_9_wording[10]`；`test_ac3_statements_are_in_their_transcription[8]`；`test_ac3_knowledge_base_state_and_aq_e2_3` | PASS |
| (1) §6.8 AC(4)、(5) | 兩階段的凍結（含 CL-E2-17、CL-E2-25 (4)）；D-6、D-7、D-9 的原文選項 | `test_ac4_two_stage_freeze_content[17]`；`test_ac4_two_stage_section_title_and_reread_freeze_conditions`；`test_ac5_decisions_cite_the_acceptor_answer_options_verbatim`；`test_open_questions_have_the_section_6_8_status[5]` | PASS |
| (1) §6.8 AC(6)～(8) | 見下面 §6.9 的 (5)、(6) 與第 6 節 | — | — |
| (2) | CL-E2-19（8 段、加上 ①）、CL-E2-20（`A2_SYSTEM` 的一句）在第 6 節；CL-E2-21（`no_answer`／`invalid_output`、worklog 另列次數、題目不得要求指定地點的加油或休息）、CL-E2-23（以 A3 的路線名稱重建、`route_name_differs`、`build-catalog --name`）、CL-E2-24（詞彙檔、`no_answer`／`invalid_output`、其他路線錯誤停止）在第 2 節；CL-E2-22（過度拒答、標示、揭露）在第 5 節；CL-E2-25 (2)、(3) 在 AP2-10、(4) 在第 7 節；全部逐字 | `test_ac2_v3_content_is_in_its_transcription_and_section[16]`；逐字比較 | PASS |
| (3) | EA-3 之後緊接 CL-E2-21、CL-E2-23、CL-E2-24；第 0 節的讀法；改讀後仍停止的子句是封閉的五句、沒有「所有／一律／全部」；G2-1 讀 E2-1～E2-10；第一階段的計畫與第二階段的清單指向 `E2-AP-v3` | `test_ac3_ea3_is_followed_directly_by_cl_e2_21_cl_e2_23_cl_e2_24`；`test_ac3_reading_rule_for_ea3_in_section_0`；`test_ac3_route_stops_are_the_closed_list_without_quantifiers`；`test_ac3_g2_1_reads_e2_1_to_e2_10`；`test_ac3_second_stage_list_and_first_stage_plan_point_to_v3` | PASS |
| (4) | 由追蹤中的來源重建、逐字比對、封閉的編輯清單（上列）；**DA 要求的掃描**：全文每一個子句（以「。」「；」切開）中，提到 `not_in_gazetteer`（或詞彙表以外的名稱）或只有名稱不同（`route_name_differs`、「名稱不同」等）的，沒有任何肯定的停止（「停止」「中止」「拒絕執行」等，「不停止」除外） | `test_ac4_no_clause_writes_not_in_gazetteer_or_a_name_only_mismatch_as_a_stop`；突變 `gazetteer_stop`、`name_only_stop`、`cl_e2_24_2_flipped`、`cl_e2_23_2_flipped` | PASS |
| (5) | v1、v2、`E1-AP-v1`、FM-6、兩個 `prompts.py` 位元不變（測試）；`tests/test_e2_analysis_plan_v2.py` 與 `experiments/e2/` 下所有 `.py` 位元不變（第 8.2 節的 git 核對，D-59-8） | `test_ac5_e2_ap_v1_is_byte_identical`；`test_ac5_e2_ap_v2_is_byte_identical`；`test_ac5_e1_ap_v1_is_the_frozen_plan`；`test_ac5_fm6_code_fingerprint_equals_the_e1_manifest`；`test_ac5_both_prompt_files_are_the_first_stage_values`；第 8.2 節 | PASS |
| (6)（含 §6.8 AC(7)） | 沒有 `trip_id`、座標、私有檔名或路徑；日期只有寫定日期、已決定的凍結與執行日期，以及只在四段原文中的 acceptor 決定日期（D-59-4，C-1）；沒有時刻 | `test_ac6_no_trip_id_values`；`test_ac6_no_coordinates`；`test_ac6_no_private_file_names_or_paths`；`test_ac6_dates_are_the_written_date_decided_dates_and_the_cited_decision_date_only` | PASS |
| (7) | pytest 全數通過 | 第 8.3 節 | PASS |
| (8) | 對照表：計畫的每一段 ↔ SPEC-E2 的 ID | 本 worklog 第 6 節 | 完成（文件，沒有測試） |
| E-7 | 用語 | `test_e7_restricted_terms_only_inside_whole_negations`（另允許 CL-E2-19 (2) 的「警特報屬 Should」整句，D-59-5）；`test_e7_heuristic_settings_are_marked_not_validated`；`test_e7_synthetic_and_pilot_outputs_are_not_e2_results` | PASS |
| 突變 | 各檢查會抓到違反 | `test_checks_catch_planted_violations[44]`：v2 的 26 例中 25 例（不再有 `cl_e2_17_3_in_section_0`；改標記的情形由 `relabelled_passage` 涵蓋），另加 19 例：acceptor 決定日期出現在四段之外、「等於警特報」、轉寫 CL-E2-25 (1)（兩例：不轉寫的清單與 `plan_id` 的唯一性）、`not_in_gazetteer` 寫成停止（兩例）、只有名稱不同寫成停止、「所有路線錯誤…都停止」、CL-E2-24 (2) 的「執行不停止」改為「執行停止」（兩例）、CL-E2-23 (2) 的照常記錄改為停止、EA-3 之後插入 CL-E2-3、刪去 CL-E2-24、刪去 CL-E2-25 (4)、G2-1 改回 E2-8、另寫一句 E2-1～E2-8、CL-E2-22 的揭露改字、CL-E2-20 的句子改字、CL-E2-19 移到第 2 節。每一例都先確認追蹤中的計畫沒有違反、複本有 | PASS |
| E-1 | 完整 pytest；不新增 xfail／skip | 第 8.3 節 | PASS |
| E-3、E-4 | 合成；沒有網路與 LLM | 第 8.7 節 | PASS |
| E-5 | 既有測試保持通過，沒有修改 | 第 8.3、8.4 節 | PASS |
| E-6 | H-3 的 self-verification | 第 8.6 節 | 符合 |
| E-8 | 只有允許的位置 | 第 8.4 節 | 符合 |
| FM-6 | 不觸及；EF-6 不變 | 第 8.2 節 | 符合 |

## 6. AC(8)：計畫的每一段 ↔ SPEC-E2 的 ID

粗體是相對於 `E2-AP-v2` 新增或改變的部分。

| 計畫的段落 | 來源的 ID | 轉寫方式 |
| --- | --- | --- |
| 檔首 | §6.9 範圍；AP2-10；EM-4；**CL-E2-25 (1)、(2)**；SIA-E2-01 | 本檔自己的文字（CL-E2-25 (1) 由「與 `E2-AP-v2` 的關係」重述，D-59-2） |
| 第 0 節 編輯清單 1～5 | §14 各段前言；D-54-1～D-54-4；**D-59-2、D-59-3** | 本檔自己的文字（第 2 項加 CL-E2-25；第 4 項加 CL-E2-25 (1)；第 5 項更新） |
| 第 0 節 讀法 | §14 各段前言；CL-E2-16 前言；CL-E2-17、CL-E2-18；**EA-3 與 CL-E2-21 (1)、(2)、CL-E2-23 (2)、CL-E2-24 (2)；G2-1、G2-2 與 CL-E2-25 (2)、(4)** | 本檔自己的文字（重述，D-59-6） |
| 第 0 節 待決事項表；D-6、D-7、D-9；AQ-E2-3 的原文 | 同 v2（§6.8；D-6、D-7、D-9；CL-E2-17 (2)～(4)；CL-E2-2） | 逐字（表為本檔的現況與依據） |
| 第 1 節 | DD-E2-1、CL-E2-2 (8)、DD-E2-2、DD-E2-3、CL-E2-15 (1) | 逐字 |
| 第 2 節 | EA-1、EA-2、EA-3、**CL-E2-21、CL-E2-23、CL-E2-24**（緊接 EA-3）、CL-E2-3、CL-E2-11 | 逐字（三者全文，D-59-3） |
| 第 3 節 | OR-2（OF-1～OF-7）、OR-3、CL-E2-7、OR-4、CL-E2-10 (i)、OR-5、CL-E2-4、CL-E2-9、OR-6、OR-9 | 逐字 |
| 第 4 節 AP2-1～AP2-8 | AP2-1、AP2-2、CL-E2-5、AP2-3、CL-E2-2 (1)～(6)、NC-1～NC-7、AP2-5、AP2-6、CL-E2-10 (ii)、(iii)、CL-E2-14、AP2-7、AP2-8、CL-E2-18 | 逐字 |
| 第 4 節 AP2-9 | AP2-9；NC-D1～NC-D6；D-A3-1；VP-D1；RT-D1；之後兩句（D-6 的原文選項；**指向 CL-E2-22、CL-E2-21 (2)、CL-E2-23 (2)、CL-E2-24 (2) 的位置**） | 逐字；兩句是本檔自己的文字 |
| 第 4 節 AP2-10 | AP2-10、CL-E2-15 (5)、(6)、**CL-E2-25 (2)、(3)、(5)、(6)** | 逐字 |
| 第 5 節 | CL-E2-6、CL-E2-8、CL-E2-12、CL-E2-13、**CL-E2-22**；`DESIGN.md` §6.3 Pilot；前言指向 **CL-E2-21 (3)、CL-E2-23 (3)、CL-E2-24 (1)** | 逐字 |
| 第 6 節 | **GR-2**、GR-3、**CL-E2-19**、GR-4、**CL-E2-20**；CR-01 三項與其後一句；§4.1 知識庫一列；之後兩句（NC-D4；CL-E2-16 (1)、CL-E2-17 (2)～(4)） | 逐字 |
| 第 7 節 | D-7、D-9 的原文選項；**第一階段的計畫是 v3（CL-E2-25 (2)）的一句**；CL-E2-15 (2)、(3)；aq-answers record 第 2 節 (2) 的四項；CL-E2-16 (1)～(6)；CL-E2-17 (1)、(2)、(5)；§4.4 的條件兩欄（G2-1～G2-18）；aq-answers record 第 2 節 (3) 的改讀表；表後三句（**G2-1、G2-2 依 CL-E2-25 (4)、(2)**；G2-10、G2-17；G2-18）；**CL-E2-25 (4)**；CL-E2-17 (3)；§4.4 前言 | 逐字；三句與開頭第二句是本檔自己的文字 |
| 第 8 節 | §6.0 E-7 | 逐字 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-59-1 | **沿用 v2 的形式**（D-54-1）：整段逐字、「- **ID**（來源）：原文」或表格的列、封閉的編輯清單 5 項。v2 的 78 段在 `22daf32` 仍逐字相同（`4120a26..22daf32` 的 decisions 只有追加），所以由 v2 出發、加上新段落；測試仍以 `22daf32` 重新抽取每一段 | §6.9「第 6.8 節的範圍與 AC 照用」；`git diff 4120a26 22daf32 -- docs/governance/records/decisions/` 沒有刪除的行 |
| D-59-2 | **CL-E2-25 (1) 不轉寫**：它的原文含「`plan_id: E2-AP-v3`」。EM-4 與 `experiments/e2/manifest.py` 的 `declared_plan_id` 要求計畫中 `plan_id:` 恰出現一次，否則回傳 `None`，第二階段的凍結腳本會拒絕本檔；§6.9 也要求檔首恰一個。內容（新版本、不修改 v2、新檔的路徑、v1 與 v2 位元不變）由檔首「與 `E2-AP-v2` 的關係」重述，測試逐項核對這些事實在 (1) 的原文中。列入編輯清單第 4 項（C-2） | EM-4；§6.9 範圍；`manifest.py` 第 235～247 行 |
| D-59-3 | **位置**：CL-E2-21、CL-E2-23、CL-E2-24 **全文**緊接 EA-3（§6.9 的要求），不拆項；它們的題庫條件（CL-E2-21 (3)、CL-E2-23 (3)、CL-E2-24 (1)）因此在第 2 節，第 5 節的前言指出位置。CL-E2-22 在第 5 節（題庫與標示），AP2-9 之後一句指出它的揭露。CL-E2-19 在 GR-3 之後、CL-E2-20 在 GR-4 之後（§6.9：在「A2 與 A3 的整體流程差異」一節）；另轉寫 CL-E2-19 所修改的 **GR-2** 原文（同 D-54-5 的做法）。CL-E2-25 (2)、(3)、(5)、(6) 在 AP2-10（版本），(4) 在第 7 節改讀表之後 | §6.9 範圍；SPEC-E2 §14 的對象欄 |
| D-59-4 | **日期**：寫定日期是 2026-11-28（本 Ticket 的 commit 日期）。acceptor 的決定日期 2026-11-27 必須逐字出現在四段原文：CL-E2-15 (1)（含 RT-D1）、RT-D1、CL-E2-18 (1)、改讀表 G2-5～G2-14 一列（§6.8 AC(3) 要求 RT-D1 逐字）。測試把它當成只在這四段中的具名例外，其他位置出現即失敗。這是 #54 C-4 預告的情形（R1：「DA 可視需要把必要揭露中的決定日期列入例外」）；§6.9 AC(6) 的寫法沒有「日期時間」，但 AC(1) 又讓 §6.8 AC(7) 適用。交 DA 確認（C-1） | §6.8 AC(3)、(7)；§6.9 AC(1)、(6)；`issue-54.md` 第 14.3 節 C-4 |
| D-59-5 | **「警特報屬 Should」**（CL-E2-19 (2)，TI 不納入的條列之一）：它說官方警特報屬 Should，不是說 70% 的規則是警特報。用語檢查把這整句加入允許的片語；「降雨機率 ≥70% 等於警特報」之類的寫法仍失敗（突變） | root `CLAUDE.md` 用語規則；E-7 |
| D-59-6 | **分層而不改寫**：EA-3 的原文與改讀表 G2-1 一列（E2-1～E2-8）照原樣轉寫，改讀放在其後（EA-3：緊接的三段；G2-1：表後的第一段轉寫 CL-E2-25 (4)），第 0 節的讀法另以重述指出。§6.9 寫明「EA-3 的轉寫之後必須緊接 CL-E2-21、CL-E2-23、CL-E2-24 的改讀」，即保留原文、以緊接的改讀限定；計畫中沒有任何一句寫「所有路線錯誤」或「所有 `catalog_version` 不符」停止。測試以封閉清單列出全文中所有關於路線錯誤、路線名稱或 `catalog_version` 的停止子句（5 句，各有來源與對象），任何新的此類子句或量詞都失敗 | §6.9 範圍與 AC(3)；SPEC-E2 §14 前言；v2 的讀法 |
| D-59-7 | **不轉寫**：RN-5、RN-6 的原文（v2 也沒有；RN-6「凍結的缺陷（RN-5、EA-3）……都使執行停止」會再加一句一般的停止，而 §6.9 沒有要求它）；§14 中「C-3、C-8：在契約內」一段與各段前言、「#53 在 R1 之前需要 targeted correction」等指示行（不是 clarification，同 v2 的做法） | §6.9 範圍只列 CL-E2-19～CL-E2-25 |
| D-59-8 | **測試只釘住永久凍結的位元**：v1、v2（AP2-10 不允許改寫已發布的版本）、`E1-AP-v1`、FM-6、兩個 `prompts.py`（CL-E2-16 (2)：12/5 之後不得改變，D-9 也不例外）。`tests/test_e2_analysis_plan_v2.py`（R1-54-01 的 docstring 之後可能經授權修改）與 `experiments/e2/` 的其他 `.py`（錯誤修正與 D-9 項目可以修改）只在本 worklog 以 git 核對，不寫進測試，以免合法的後續修改使本測試失敗 | §6.9 AC(5)；CL-E2-15 (2)、CL-E2-16 (2)～(4)；R1-54-01 |
| D-59-9 | **不重複 R1-54-01**：模組與函式的 docstring 都寫明引用的 commit `22daf32` 與以 `git show` 讀取，不寫 run record 的事件編號；清單式的描述（CL-E2-2～CL-E2-25）與常數一致 | R1-54-01 |
| D-59-10 | **掃描的單位**是以「。」「；」切開的子句（整行會把 CL-E2-24 (3) 的 AC (i) 與 (ii) 混在一起）；停止詞包含「停止」「停住」「中止」「終止」「中斷」「不再執行」「拒絕執行」，前一字是「不」時不算 | §6.9 AC(4) |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 計畫的核對

- 計畫由 v2 加上抽取的段落產生，之後逐段讀過新增與修改的文字。repo 內的測試另寫一套抽取，對每一個標記比較整段文字、來源與所在的節，並要求標記集合恰好等於預期（90 個）、表格列恰為來源的列（NC 7 列、NC-D 6 列、知識庫 1 列、G2 18 列、改讀 8 列）。
- 計畫的位元組：UTF-8、沒有 BOM、LF、結尾一個換行、沒有 CR。`plan_id:` 恰一次（第 3 行）；`declared_plan_id` 回傳 `E2-AP-v3`；`plan_paths("E2-AP-v3")` 含本檔的路徑。
- 計畫中全部肯定的停止子句（20 句，含「不再執行」）都讀過：與路線有關的只有第 7 節 D-59-6 的 5 句，其餘是預算、凍結的核對、`refusal` 停止原因、H-4 的類別名稱與 CL-E2-21 (1) 的理由句。

### 8.2 FM-6、E1 凍結、v1、v2 與兩個 `prompts.py`

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（只讀追蹤中的程式與檔案）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`manifest_violations` 為 `[]` |
| `experiments/e2/ANALYSIS_PLAN.md`（v1） | `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`（不變） |
| `experiments/e2/ANALYSIS_PLAN_v2.md`（v2） | `14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302`（不變，＝`c077f79`） |
| `experiments/e2/prompts.py` | `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（不變） |
| `src/moto_copilot/planner/llm/prompts.py` | `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（不變） |
| `tests/test_e2_analysis_plan_v2.py`、`tests/test_e2_analysis_plan.py` | `e022fb07…f3a6af`、`7688942e…ba113`（工作目錄＝HEAD） |
| `experiments/e2/ANALYSIS_PLAN_v3.md`（規則 T＝blob） | `c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608` |

`git diff --quiet ffb43fd 598aef7 -- experiments/e2/ANALYSIS_PLAN.md experiments/e2/ANALYSIS_PLAN_v2.md tests/test_e2_analysis_plan.py tests/test_e2_analysis_plan_v2.py 'experiments/e2/*.py' experiments/e1_lite experiments/freeze src app DESIGN.md README.md docs CLAUDE.md AGENTS.md .claude pyproject.toml .gitignore` → exit 0。TI-FRZ-1：不觸及。計畫是 `.md`、測試在 `tests/`，都不在 EF-6 的範圍內（CL-E2-25 (3)）。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；HEAD **`598aef7`**（實作 commit），`git status --short` 只有未追蹤的 zip（工作目錄等於受審 subject；本 worklog 尚未寫入）。執行期間 HEAD 沒有改變（開始與結束都是 `598aef7`）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（前景啟動，超過 180 秒後由 harness 移到背景；commit worklog 之前等到結果）。2026-11-28 05:32:28 +0800 開始，05:39:37 結束。
- 結果：**`13533 passed in 427.81s (0:07:07)`**，exit 0；摘要中沒有 failed、error、skipped、xfailed。新測試單獨執行：`280 passed`；與 `tests/test_e2_analysis_plan.py`、`tests/test_e2_analysis_plan_v2.py` 一起：`625 passed`（280＋223＋122）。
- 之前一次完整執行（commit 之前，未追蹤的兩個新檔在工作目錄，05:24:11～05:31:36）也是 `13533 passed in 443.95s`；但執行中別人的 commits `c142c4f`、`48029f7`（`derivation-spec-src.md`、`20261128-src-probe.md`、`experiments/cwa_probe/results/probe-20261128.json`）進入 branch，所以只作參考，證據是上面在 `598aef7` 的一次。
- 沒有新增 xfail／skip；既有測試沒有修改（`git diff --name-only ffb43fd 598aef7 -- tests` 只有新檔）。

### 8.4 E-8：範圍

- `git diff-tree --name-only -r 598aef7`：只有 `experiments/e2/ANALYSIS_PLAN_v3.md`、`tests/test_e2_analysis_plan_v3.py`。本 worklog 在之後的 record-only commit。
- 兩次都以 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`，沒有碰 `issue-56.md`。

### 8.5 E-7：用語

- 受限詞（`check_restricted_terms`）：「P90」「百分位」只在 AP2-9 與 E-7 的否定句；「警特報」只在 AP2-9、E-7 的否定句與 CL-E2-19 (2) 的「警特報屬 Should」；「Google」「已驗證」「只留在」只在 E-7 的否定句；沒有「驗證過」「不離開本機」。
- 啟發式的設定都寫沒有驗證：GR-1 的 10 次與 BK-5 的路況設定（E-7）、60 秒（NC-D6、CL-E2-2 (6)）、CL-E2-19 (1) ⑧「門檻是自訂的暫行設定」。折返判斷的啟發式規則沒有出現。
- 計畫沒有任何 E2 的數字或結果；「SYNTHETIC — not an E2 result」「PILOT — not an E2 result」都在。本 worklog 只以否定句提到上述詞。

### 8.6 E-6：H-3 的 self-verification

- **結果與狀態的陳述對應 evidence**：計畫沒有結果、PASS 或「已執行」的陳述；新段落中的現況句（例如 CL-E2-19 (4)「現行的 7 段……在契約內」、CL-E2-22 (1)「#53 的兩個測試……足夠」）是該段寫定時的狀態，依第 0 節的讀法。
- **與程式和契約的矛盾**（SIA-E2-01 的三點）：(a) `:62` 的 EA-3 —— 緊接 CL-E2-21、CL-E2-23、CL-E2-24，與 `runner.py` 的 `not_in_gazetteer`（E2-9）與 `route_name_differs`（E2-7）一致；(b) `:266` 的 G2-1 —— CL-E2-25 (4)；(c) `:6` 只到 CL-E2-18 —— v3 轉寫到 CL-E2-25。`runner.py` 本身沒有讀、沒有改（契約的行為依 SIA record 的引用與 CL-E2-21～CL-E2-24）。
- **以失敗面檢查**：(a) `plan_id:` 的唯一性（D-59-2，突變）；(b) 停止子句的封閉清單（D-59-6，突變）；(c) 決定日期只在四段（D-59-4，突變）；(d) 被取代的原文都照錄而改讀緊接其後，第 0 節寫明讀法。
- **保留行程**：計畫寫 E2 不出真實行程題（D-6、RT-D1）。

### 8.7 E-3、E-4 與外部活動；私有資料

- 沒有測試資料檔；突變的一行都是虛構的。
- 沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出；沒有呼叫 GitHub（Issue #59 沒有讀取，C-4）。測試唯一的子程序是本機的 `git show 22daf32:<path>`。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`tests/`、`experiments/` 下的明確檔案。沒有執行 `experiments/` 的腳本（測試只匯入 `manifest.py` 的函式）。
- 產生腳本與暫存輸出在 repo 外的 session 暫存目錄，不進 git。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工；之後是 SPEC-E2 SIA 的 cycle 1 R2（CL-E2-25 (6)）。**尚未進行。**
- 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 BLOCKED 的部分：下列都不改變計畫的文字（逐字的要求使兩種讀法得到同一份計畫），只影響 AC 的判讀或審查的注意點。

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **決定日期與 AC(7)**（D-59-4）：§6.9 AC(1) 讓 §6.8 AC(7)「不含日期時間（寫定日期與已決定的凍結與執行日期除外）」適用於 v3，而 §6.8 AC(3) 要求 RT-D1（含「2026-11-27 的決定」）逐字，CL-E2-18 (1) 與改讀表也含這個日期。v3 的寫定日期是 2026-11-28，兩者不能同時照字面成立；§6.9 AC(6) 的寫法不含「日期時間」。本 Executor 讀作：acceptor 的決定日期在必須逐字的四段中是允許的例外（測試把它限定在這四段）。請確認或以 clarification 寫定 | **Design Authority** |
| C-2 | **CL-E2-25 (1) 不轉寫**（D-59-2）：逐字轉寫會使計畫有兩個 `plan_id:`，EM-4 的 `declared_plan_id` 不接受。內容由檔首重述並由測試核對。若 Reviewer 認為必須逐字，唯一的辦法是改變 EM-4 的規則或 CL-E2-25 (1) 的文字 | Reviewer；必要時 **Design Authority** |
| C-3 | **分層**（D-59-6）：EA-3 的原文與改讀表 G2-1 一列（E2-1～E2-8）照原樣保留，改讀緊接其後。若 SIA R2 認為這兩處即使緊接改讀仍不可留在計畫中，需要 DA 決定是否改為不轉寫（會偏離「EA-3 的轉寫之後必須緊接」的寫法） | Reviewer（SIA R2）；必要時 **Design Authority** |
| C-4 | **Issue #59 的內文雜湊**沒有離線重建成功（第 1 節）；沒有網路，未讀回。契約依 `22daf32` 的 SPEC-E2 | Orchestrator（資訊） |
| C-5 | 「警特報屬 Should」加入允許的片語（D-59-5） | Reviewer（資訊） |
| C-6 | RN-5、RN-6 與 §14 的非 clarification 段落不轉寫（D-59-7） | Reviewer（資訊） |
| C-7 | R1-54-01（`tests/test_e2_analysis_plan_v2.py` 的兩處 docstring）仍過時；本 Ticket 不得修改該檔（§6.9 AC(5)） | Orchestrator（之後的派工） |
| R-1 | E2-10 的 independent audit（第 9 節）；之後 SPEC-E2 SIA 的 cycle 1 R2 與 DA 的 phase acceptance（第一階段紀錄 `E2-AP-v3` 的 `plan_id` 與規則 T 雜湊 `c5d7e396…e608`，12/5 或之前） | Orchestrator；Design Authority |
| R-2 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增：`experiments/e2/ANALYSIS_PLAN_v3.md`（298 行；blob SHA-256 `c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608`，與規則 T 雜湊相同）。
- 新增：`tests/test_e2_analysis_plan_v3.py`（280 個測試；blob SHA-256 `c424b85577dd9138d0dfa4b819f238235977ca2cadb6ef1d8a4d73cfc9e7effd`）。
- 新增：本 worklog。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `598aef7`：計畫與測試（commit 日期 `2026-11-28 05:32:11 +0800`＝寫定日期）。
  - 本 worklog（record-only）：hash 由 return 記錄。

## 12. 沒有做的事

- 沒有修改 v1、v2、它們的測試、既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`FM-20261120-01`、FM-6、`experiments/freeze/`、兩個 `prompts.py` 或 `experiments/e2/` 的任何 `.py`。
- 沒有修改或讀取 GitHub Issue #59；沒有修改 run record 或 `issue-56.md`。
- 沒有網路、API 或 LLM 請求；沒有支出。
- 沒有執行 `experiments/` 的腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有產生 E2 凍結清單、題庫或任何 E2 的數字；E2 仍是 NOT RUN。
- 沒有派工 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：C-1 交 Design Authority。

## 13. 結案（orch-default §7 P8；record-only 的附加，2026-11-28）

本節是附加的紀錄；第 1～12 節沒有改寫。**本次只修改本 worklog**：沒有修改計畫、測試、run record、audit record、decision records 或其他檔案（`git diff --quiet 598aef7 HEAD -- experiments/e2/ANALYSIS_PLAN_v3.md tests/test_e2_analysis_plan_v3.py` → exit 0）。沒有呼叫 GitHub，沒有網路、API 或 LLM 請求。派工來源：Orchestrator 的 P8 指示（本附加時的 HEAD 是 `15cbb42`）。

### 13.1 R1

- Record：`docs/governance/records/audit/issue-59-c1-r1.md`（commit `5bdbf63`，SHA-256 `6d0753f56c266c1a93fc892ac1c9cc68f811c51c3917a9aa3311785c04701005`）。`primary_reviewer` agy `gemini-4-neon-medium`，Ticket independent audit，cycle 1 R1（不是 SIA）。Subject BASE `ffb43fd`，HEAD `31e8a51`；**實質受審 subject `598aef7`**（計畫與測試）；`dc8337c` 是 record-only 的本 worklog。
- **`Verdict: PASS`**：blocking 0、non-blocking 0、routing signal 0。
- Reviewer 的檢查：三個計畫測試檔兩輪各 `625 passed`（280＋223＋122），沒有 skip／xfail。完整套件 NOT RUN by Reviewer（agy sandbox 的限制）；派工者在 `5bdbf63` 的完整套件由 Orchestrator 記在 run record。本 Executor 在 `598aef7` 的結果是 `13533 passed`（第 8.3 節）。
- Binding 的核對由 Orchestrator 記錄在 run record，本 worklog 不自述。

### 13.2 R1 前的 clarification

- **CL-E2-26**（Design Authority，commit `2448c7e`，`derivation-spec-e2.md` 第 14 節）：裁決本 worklog 的 C-1～C-3，三者都在契約內，#59 不需要修正。(1) acceptor 的決定日期 2026-11-27 只在逐字轉寫的四段（RT-D1、CL-E2-15 (1)、CL-E2-18 (1)、G2-5～G2-14 一列）出現，屬允許的範圍，測試照現狀；(2) CL-E2-25 (1) 不逐字轉寫、以檔首的陳述表達並由測試核對是正確的處理；(3) EA-3 原句與「E2-1～E2-8」一列保留、緊接其改讀是 DA 要的形式，SIA 的 R2 以這個形式核對。
- 計畫與測試在 CL-E2-26 之後沒有改變；受審 subject 仍是 `598aef7`。

### 13.3 Concerns 的最終處置

| # | 事項 | 處置 |
| --- | --- | --- |
| C-1 | 決定日期 2026-11-27 與 §6.8 AC(7) | **已解決**：CL-E2-26 (1)（Design Authority）；R1 判 within contract。**結束** |
| C-2 | CL-E2-25 (1) 不逐字轉寫 | **已解決**：CL-E2-26 (2)；R1 判 within contract。**結束** |
| C-3 | EA-3 原句與 G2-1 改讀列的分層 | **已解決**：CL-E2-26 (3)；R1 判 within contract。**結束** |
| C-4 | Issue #59 內文雜湊的離線重建 | R1 判 **within contract（資訊）**：實際的引用行比 §6.9 的範本多出 DA 決定與 CL-E2-1～25 的說明，所以範本無法重建；派工 pack 的內文與 run record 第 4 節的雜湊 `a0ec1936…f537` 一致；線上狀態 NOT VERIFIED。**結束** |
| C-5 | 「警特報屬 Should」的允許片語 | R1 判 **within contract**。**結束** |
| C-6 | RN-5、RN-6 與 §14 非 clarification 段落不轉寫 | R1 判 **within contract**。**結束** |
| C-7 | R1-54-01 不在本 Ticket 修正 | R1 判 **within contract**（§6.9 AC(5) 要求 `tests/test_e2_analysis_plan_v2.py` 位元不變）。本 Ticket 的部分**結束**；R1-54-01 本身仍開放（第 13.5 節） |

### 13.4 最終狀態

- Work item E2-10：Executor 的工作、self-verification 與 R1（PASS）都已完成；結案判定由 Orchestrator 依 orch-default §7 P1～P8 進行。
- 最終 audit subject：**`598aef7`**（`experiments/e2/ANALYSIS_PLAN_v3.md`，規則 T＝blob `c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608`；`tests/test_e2_analysis_plan_v3.py` `c424b85577dd9138d0dfa4b819f238235977ca2cadb6ef1d8a4d73cfc9e7effd`）；本附加是 record-only（P7）。
- 不是 SPEC-E2 的 SIA closure、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。
- Binding（自我觀測，不是派工者的正式核對）：agentId `a8bfe65081e255ced`，(model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}。

### 13.5 Tracked items 與 remaining work

| # | 事項 | 負責 |
| --- | --- | --- |
| T-1 | **SPEC-E2 SIA 的 cycle 1 R2**（SIA-E2-01）：範圍限 SIA-E2-01 與 E2-10 所改的檔，依 CL-E2-25 (6)、CL-E2-26 (3) 的形式核對 | Orchestrator（派工）；`primary_reviewer` |
| T-2 | **第一階段的紀錄**（SPEC-E2 的 DA phase acceptance，12/5 或之前）必須記錄 `E2-AP-v3` 的 `plan_id` 與規則 T 雜湊 `c5d7e396c0537452ca313470d7947870a402ad2f4918cb0771b0c94cfe28e608`（CL-E2-25 (2)） | Design Authority |
| T-3 | **R1-54-01**（`tests/test_e2_analysis_plan_v2.py` 的兩處 docstring 過時，Low）：**仍開放**，由 Orchestrator 在合法的後續範圍派 Executor | Orchestrator；Executor |
| T-4 | 派工者在 `5bdbf63` 的完整套件結果 | Orchestrator（run record） |
| R-2 | Push、PR、合併 | acceptor（RB-1） |

- NOT RUN：E2 的 Pilot 與正式執行；題庫、標準答案與 E2 凍結清單都不存在。
