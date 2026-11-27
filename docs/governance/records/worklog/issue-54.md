# Worklog — Issue #54（E2-8）：分析計畫 `E2-AP-v2`

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-8（GitHub Issue #54），SPEC-E2 v1 第 14 節追加的第 6.8 節，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 74 是本次派工；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（§6.8：E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 10 節，沒有阻擋的事項）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run7-e2`，HEAD `06ac0f4`。並行：E2-6（#52）的 Executor 在同一個 checkout；本 Executor 只 stage 自己的檔案（`git commit --only`）。工作期間別人的 commits `0fbcbf5`、`a078131`（E2-6 的 worklog、run record）進入 branch，與本 Ticket 的檔案不重疊 |
| 受審 subject | **`ba001cc`**：`b381e65`（`experiments/e2/ANALYSIS_PLAN_v2.md` 與 `tests/test_e2_analysis_plan_v2.py`）加上 `ba001cc`（測試的 `DESIGN.md` 來源改為固定 commit，D-54-9）。計畫在 `b381e65` 之後沒有改變。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #54。SHA-256 是 `git show HEAD:<path> | sha256sum`（LF）；`git diff --quiet 7e96ab7 HEAD -- docs/governance/records/decisions/` → exit 0（Issue 建立之後 decisions 沒有變更）。

| 層 | 檔案或位置 | 識別 |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`derivation-spec-e2.md`，commit `7e96ab7`（加入第 6.8 節與 CL-E2-16 的 commit；run record 事件 67、68） | `f9b844d7932feefe439a4c1c512039b2626372fb7931eb2162b599c380568128` |
| Ticket | Issue #54：§6.0 全文＋§6.8 全文＋引用行 | Body UTF-8 SHA-256 `88587edfde5c7d51bfa909b44f2a76210431c1d465f5fef0bd49d918861597ec`。**離線重建相同**：`7e96ab7` 的 §6.0 與 §6.8 各自去掉首尾空白，以兩個 LF 連接，再以兩個 LF 接上引用行「Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit 7e96ab7）第 5 節與第 14 節；所屬 Outcome Contract：OC-1」（沒有結尾 LF），雜湊等於上值。沒有讀取 GitHub |
| acceptor 的決定 D-1～D-9 | `decision-20261127-acceptor-authorizations.md` | `05a6ca109848110e8794fe79b527f03212859f344b11a0e5fd986779412d939d` |
| CL-E2-15、E2-8 的定義 | `decision-20261127-e2-aq-answers-qda.md` | `aa5bd9fb76dcedd507feca0c8aab6b3b23451aca44fe2962f011185a1fd01a91` |
| CL-E2-2 | `decision-20261127-e2-number-consistency-qda.md` | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| CL-E2-3～CL-E2-5 | `decision-20261127-e2-obs-nc-qda.md` | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |
| CL-E2-6～CL-E2-8 | `decision-20261127-issue48-qda.md` | `6e741e86e45e675c00aab7a461f21420d4a2036690fca10b772857a8cb4b8852` |
| CL-E2-9、CL-E2-10 | `decision-20261127-issue50-qda.md` | `49eba2198a569073ddc232c864535c7fcb345522dc257d53004bd7d443e7d6bf` |
| CL-E2-11 | `decision-20261127-issue50-rs-qda.md` | `1a7b0af4dfeb0eec2aacb380ec7366448195f13bab7f872454a5a7c1f6d7e5a4` |
| CL-E2-12～CL-E2-14 | `decision-20261127-issue49-qda.md` | `f839ce4c1e94d3d8c0e7d190e8631502a97dba819a0f69eeefc60c813307b572` |

讀取的契約內容：SPEC-E2 第 4.1、4.2、4.4、5、6.0、6.1、10、11、14 節（含 §6.8、CL-E2-1～CL-E2-16）；上表八份 decision records 全文；`DESIGN.md` §6.3 中 CR-01、Pilot 的段落（只讀）。先例：`experiments/e2/ANALYSIS_PLAN.md`、`tests/test_e2_analysis_plan.py`、worklog `issue-47.md`、R1 record `issue-47-c1-r1.md`（R1-47-01、R1-47-02）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor`），subagent，agentId `a92c0a90e437b2128`（`agent-a92c0a90e437b2128.meta.json`：`agentType` `gov-executor`、`model` `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，第一次 commit 之後 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，95 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工** `gov-investigator`、`gov-bounded-worker` 或其他 subagent。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**：`experiments/e2/ANALYSIS_PLAN_v2.md`（276 行）、`tests/test_e2_analysis_plan_v2.py`（206 個測試）、本 worklog。

**沒有修改**：`experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`）、`tests/test_e2_analysis_plan.py`、`experiments/e2/` 的其他檔（含 E2-6 的 `prompts.py`、`tools.py`、`groups.py`、`transport.py`）、`src/`（含 FM-6）、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、既有測試與 fixtures、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除（§6.8）**：計畫內容的新增或修改（只轉寫；沒有發現需要先由 DA 裁決才能轉寫的矛盾，第 10 節的 C-1、C-2 是交 DA 的觀察）；E2 凍結清單的產生。

## 4. Work performed

1. 讀第 1 節列出的契約、先例與 Bindings、治理 §3.5、§3.7、§3.8 的指示。
2. 決定轉寫的形式（D-54-1）：每段原文寫成「- **ID**（來源）：原文」或表格的列，原文逐字；計畫第 0 節列出封閉的編輯清單（5 項）與讀法。
3. 以 session 暫存目錄中的產生腳本從追蹤中的來源**抽取**每一段原文組成計畫（保證逐字；腳本不進 git，計畫之後的核對由 repo 內的測試獨立重新抽取，不依賴該腳本）。逐段讀過產生的全文，調整本檔自己的文字（章節引用寫成「本檔第 N 節」，與原文的「第 N 節」＝SPEC-E2 區分）。
4. 撰寫 `tests/test_e2_analysis_plan_v2.py`；commit `b381e65`（2026-11-27 20:46:23 +0800＝寫定日期）。
5. 發現測試讀的是工作目錄的 `DESIGN.md`，之後 W-DOC-FINAL 加現況註記就會使凍結的計畫的測試失敗；改為讀 `7e96ab7:DESIGN.md`（D-54-9），commit `ba001cc`。
6. 主 checkout 的完整 pytest（第 8.3 節）；範圍、FM-6、隱私與用語的核對。
7. 新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

測試檔：`tests/test_e2_analysis_plan_v2.py`（`ba001cc`；`[n]` 是 parametrize 的案例數）。共 **206 個測試**，在第 8.3 節的完整 pytest 中全部 PASS。它只讀追蹤中的計畫、SPEC-E2、四份 decision records、`7e96ab7:DESIGN.md`、`E2-AP-v1`、`E1-AP-v1`、`FM-20261120-01.json` 與 FM-6 的程式；突變只寫 `tmp_path`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| 範圍：檔首 | 恰一個 `plan_id: E2-AP-v2`、寫定日期、「正式執行開始之後不改」、Spec（commit `7e96ab7`）、`decision-20261127-e2-aq-answers-qda.md`、OC-1、Issue #54；EM-4 接受本檔的路徑 | `test_plan_is_strict_utf8_without_bom_and_ends_with_newline`；`test_header_has_exactly_one_valid_plan_id_declaration`（以 `experiments/e2/manifest.py` 的 `declared_plan_id` 與 `plan_paths("E2-AP-v2")`）；`test_header_has_date_invariance_spec_commit_records_outcome_contract_and_ticket`；`test_spec_cited_is_the_one_with_the_e2_8_ticket_section` | PASS |
| 範圍：現況 | AQ-E2-1 已決定 (A)／D-6；AQ-E2-2 已決定 (B)／D-7；AQ-E2-3 待 acceptor；AQ-E2-4 已決定：包含／D-9；Q-E2-NC 已裁決 CL-E2-2 | `test_open_questions_have_the_section_6_8_status[5]` | PASS |
| 範圍：轉寫的封閉清單 | 每一行轉寫的標記、來源與原文逐字相同、在所屬的節、不重複、不缺；每一列表格是來源的整列；不轉寫的三段沒有出現；只取一項的 clarification 恰為四個；CL-E2-2～CL-E2-16 每一個都有轉寫 | `test_closed_edit_list_is_stated`；`test_every_transcription_is_verbatim_known_and_in_its_section`；`test_transcription_equals_its_source[73]`；`test_every_table_row_is_a_source_row_in_its_section`；`test_passages_the_edit_list_excludes_are_not_transcribed`；`test_split_clarifications_are_only_the_four_declared`；`test_every_clarification_cl_e2_2_to_cl_e2_16_is_transcribed` | PASS |
| (1) | AP2-1～AP2-10（三張表、重新計數、5 題、H2 的嚴格比較與三種結論、Over-refusal 只列題數、敏感度的兩個數與兩列、80% 與上限停止、只算三組都跑完的題目、P-10 不事後降低標準）；AP2-4 依 CL-E2-2（NC-1～NC-7、NC-D1～NC-D6）；AP2-6 依 CL-E2-10 (ii) 與 CL-E2-14 | `test_ap2_items_appear_once_each_in_spec_order`；`test_ac1_conditions_are_in_their_ap2_item[14]`（整句，限定在所屬的 AP2 節）；`test_ap2_4_nc_definitions_are_cl_e2_2_rows[7]`；`test_ap2_4_is_per_cl_e2_2_and_the_original_is_not_transcribed`；以及上列逐字比較 | PASS |
| (2) | EA-2 的三類、OF-1～OF-7、OR-3（CL-E2-7、`partially_unmapped`）、OR-4（CL-E2-10 (i)）、OR-5（CL-E2-4、CL-E2-9 與 `OR5-DUSK-FAIL`）、OR-9、CL-E2-8、CL-E2-11、CL-E2-12（3 題、不計入 E2、「PILOT — not an E2 result」、不產生 H2） | `test_ac2_content_is_in_its_transcription_and_section[21]`；逐字比較 | PASS |
| (3) | AP2-9 的各項、D-A3-1、VP-D1、RT-D1（與 record 及 SPEC-E2 §14 引號內的文字相同）、NC-D1～NC-D6；跨預報時段的對齊沒有驗證、沒有測到的規則 3 情形、E2 不含真實行程題、A2 與 A3 的流程差異（CR-01 三項、GR-3、GR-4、知識庫） | `test_ac3_disclosure_equals_its_record_and_spec_section_14[3]`；`test_ac3_nc_disclosures_are_cl_e2_2_rows_inside_ap2_9[6]`；`test_ac3_ap2_9_wording[10]`；`test_ac3_statements_are_in_their_transcription[8]`；`test_ac3_knowledge_base_state_and_aq_e2_3` | PASS |
| (4) | 「兩階段的凍結」一節：第一階段的對象與紀錄、兩階段之間只允許錯誤修正與 D-9 項目、提示與設定不變、第一階段之後的 Pilot 不調整、D-9 項目的清單與條件（FM-6、independent audit）、第二階段的比較、正式 E2 12/10–12/12、改讀後的 G2-\*（G2-16 結束） | `test_ac4_two_stage_freeze_content[13]`；`test_ac4_two_stage_section_title_and_reread_freeze_conditions` | PASS |
| (5) | 日期與決定引用 D-6、D-7、D-9 的原文選項 | `test_ac5_decisions_cite_the_acceptor_answer_options_verbatim`；`test_transcription_equals_its_source[D-6 的回答]` 等三例 | PASS |
| (6) | `E2-AP-v1`、`E1-AP-v1`、FM-6 的 16 個檔位元相同 | `test_ac6_e2_ap_v1_is_byte_identical`（規則 T `aa5f6d20…040f7a`）；`test_ac6_e1_ap_v1_is_the_frozen_plan`；`test_ac6_fm6_code_fingerprint_equals_the_e1_manifest`；第 8.2 節 | PASS |
| (7) | 沒有 `trip_id`、座標、日期時間（寫定日期與已決定的凍結與執行日期除外）、私有檔名或路徑 | `test_ac7_no_trip_id_values`；`test_ac7_no_coordinates`；`test_ac7_no_private_file_names_or_paths`；`test_ac7_dates_are_the_written_date_and_decided_dates_only`（C-3、C-4） | PASS |
| (8) | 對照表：計畫的每一段 ↔ SPEC-E2 的 ID | 本 worklog 第 6 節 | 完成（文件，沒有測試） |
| E-7 | 用語 | `test_e7_restricted_terms_only_inside_whole_negations`（受限詞只能出現在整句的否定片語中；同一行另有肯定也會失敗）；`test_e7_heuristic_settings_are_marked_not_validated`；`test_e7_synthetic_and_pilot_outputs_are_not_e2_results` | PASS |
| 突變 | 各檢查會抓到違反 | `test_checks_catch_planted_violations[21]`：第二個 `plan_id`、`trip_id`、座標、私有路徑、多一個完整日期、`12/4`、時刻、「數字一致率未定義」、同一行的否定與肯定 P90（R1-47-02）、「已驗證」宣稱、刪去 OR-5 規則 2 整句（R1-47-02）、GR-3 的「同一個位置」改成不同（R1-47-02）、H2 的嚴格改成不嚴格、CL-E2-4 的 ≤ 改成 <、D-7 的日期、刪去 VP-D1、未列入的轉寫（OR-7）、改標記、NC-3 的 60 秒改 61 秒、G2-16 的改讀列、轉寫 CL-E2-2 (7)。每一例都先確認追蹤中的計畫沒有違反、複本有 | PASS |
| E-1 | 完整 pytest 全數通過；不新增 xfail／skip | 第 8.3 節 | PASS |
| E-3、E-4 | 合成；沒有網路與 LLM | 第 8.7 節 | PASS |
| E-5 | 既有測試保持通過，沒有修改 | 第 8.3、8.4 節 | PASS |
| E-6 | H-3 的 self-verification | 第 8.6 節 | 符合 |
| E-8 | 只有允許的位置 | 第 8.4 節 | 符合 |
| FM-6 | 不觸及 | 第 8.2 節 | 符合 |

## 6. AC(8)：計畫的每一段 ↔ SPEC-E2 的 ID

| 計畫的段落 | 來源的 ID | 轉寫方式 |
| --- | --- | --- |
| 檔首 | §6.8 範圍；AP2-10；EM-4；CL-E2-15 (5) | 依範圍的要求寫（本檔自己的文字） |
| 第 0 節 編輯清單 1～5、讀法 | §14 各段前言（衝突時以 clarification、以後寫定的為準）；CL-E2-16 前言；D-54-1～D-54-4 | 本檔自己的文字 |
| 第 0 節 待決事項表 | §6.8 範圍；D-6、D-7、D-9；§10 AQ-E2-3；CL-E2-2；CL-E2-15 (1)～(3)；CL-E2-16 | 本檔自己的文字（現況與依據） |
| 第 0 節 D-6、D-7、D-9 的回答；AQ-E2-3 的原文 | acceptor record 第 1、3 節的「acceptor 的回答」欄；§10 | 逐字 |
| 第 1 節 | DD-E2-1、**CL-E2-2 (8)**、DD-E2-2、DD-E2-3、**CL-E2-15 (1)** | 逐字 |
| 第 2 節 | EA-1、EA-2、EA-3、**CL-E2-3**、**CL-E2-11** | 逐字（EA-1、EA-3 見 D-54-5） |
| 第 3 節 OR-2 | OR-2（OF-1～OF-7） | 逐字 |
| 第 3 節 OR-3 | OR-3、**CL-E2-7**（`partially_unmapped`、OR-4 的讀法） | 逐字 |
| 第 3 節 OR-4 | OR-4、**CL-E2-10 (i)** | 逐字 |
| 第 3 節 OR-5 | OR-5、**CL-E2-4**、**CL-E2-9** | 逐字 |
| 第 3 節 OR-6、OR-9 | OR-6、OR-9 | 逐字 |
| 第 4 節 AP2-1、AP2-3、AP2-5、AP2-8 | AP2-1、AP2-3、AP2-5、AP2-8 | 逐字；AP2-3 之後一句指向 CL-E2-9、CL-E2-3、CL-E2-11 |
| 第 4 節 AP2-2 | AP2-2、**CL-E2-5**（VP-D1 的位置） | 逐字 |
| 第 4 節 AP2-4 | **CL-E2-2 (1)～(6)**；NC-1～NC-7（CL-E2-2 record 第 3.2 節） | 逐字；AP2-4 原文不轉寫（D-54-2） |
| 第 4 節 AP2-6 | AP2-6、**CL-E2-10 (ii)、(iii)**、**CL-E2-14** | 逐字 |
| 第 4 節 AP2-7 | AP2-7；之後一句指向 CL-E2-2 (5)／NC-6 與 CL-E2-12 | 逐字 |
| 第 4 節 AP2-9 | AP2-9；NC-D1～NC-D6（record 第 3.3 節）；D-A3-1（**CL-E2-3**）；VP-D1（**CL-E2-5**）；RT-D1（**CL-E2-15 (1)**）；之後一句引用 D-6 的原文選項 | 逐字 |
| 第 4 節 AP2-10 | AP2-10、**CL-E2-15 (5)、(6)** | 逐字 |
| 第 5 節 | **CL-E2-6**、**CL-E2-8**、**CL-E2-12**、**CL-E2-13**；`DESIGN.md` §6.3 Pilot 一項 | 逐字（D-54-4） |
| 第 6 節 | GR-3、GR-4；`DESIGN.md` §6.3 CR-01 三項與其後一句；§4.1 知識庫一列；之後兩句指向 NC-D4、**CL-E2-16 (1)**、AQ-E2-3 | 逐字（D-54-5） |
| 第 7 節 | D-7、D-9 的原文選項；**CL-E2-15 (2)、(3)**；aq-answers record 第 2 節 (2) 的四項；**CL-E2-16 (1)～(6)**；§4.4 的條件兩欄（G2-1～G2-18）；aq-answers record 第 2 節 (3) 的改讀表；§4.4 前言的一句 | 逐字（D-54-3） |
| 第 8 節 | §6.0 E-7 | 逐字 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-54-1 | **整段逐字的形式**。原文只放在「- **ID**（來源）：原文」或表格的列，不拆句、不改字、不轉成清單；封閉的編輯清單只有 5 項。這樣每一段都能與來源整段比較，避免 R1-47-01（未列的編輯）與 R1-47-02（只檢查 token）。代價是可讀性：原文是整段的長句 | R1-47-01、R1-47-02；§6.8「只轉寫」 |
| D-54-2 | **被取代的原文**：原文與修改它的 clarification 都轉寫，clarification 放在之後，第 0 節寫明衝突時以 clarification、以後寫定者為準（SPEC-E2 第 14 節各段前言）。例外三段不轉寫：AP2-4 的原文（CL-E2-2 (7) 明定不再適用；也會帶進「未定義」）、CL-E2-2 (7)、CL-E2-15 (4)（AQ-E2-4 的提問與預設，已由 D-9 回答並被 CL-E2-16 取代） | SPEC-E2 §14 前言；CL-E2-2 (7)；CL-E2-16 前言 |
| D-54-3 | **§4.4 只轉寫「條件」與「能否」兩欄**，改讀依 CL-E2-15 (3)、aq-answers record 第 2 節 (3) 的表與 CL-E2-16 (5)；「狀態」「Required authority」欄不轉寫（已被改讀與 acceptor 的決定改變，record 寫「本條不重寫」）。因此沒有 v1 的 `G2_STATUS_SUBSTITUTIONS` 那類替換 | CL-E2-15 (3)；R1-47-01 |
| D-54-4 | **CL-E2-2～CL-E2-16 全部轉寫**，含 AC(2) 沒有列出的 CL-E2-6（標準答案中確認案例的結構）與 CL-E2-13（沒有途經點的寫法），不以判斷排除；不拆的 clarification 轉寫全文，因此含其他 Ticket 的 AC 文字（例如 CL-E2-11 (e)） | §6.8 範圍「CL-E2-2～CL-E2-16 中影響題庫條件、分析與報告的部分」；C-5 |
| D-54-5 | **§6.8 清單之外另轉寫的原文**：EA-1、EA-3（CL-E2-3、CL-E2-11 修改的對象）、OR-4（AC(2)）、GR-3、GR-4 與 CR-01 三項（AC(3) 的流程差異）、§4.1 知識庫一列（AC(3) 的知識庫狀態）、aq-answers record 第 2 節 (2)（改讀表引用的「(2)」，含「第一階段之後的 Pilot … 不得據以調整」，AC(4)）、§4.4 前言的一句、E-7。都逐字，沒有新的判定或數值 | AC(2)～(4)；E2-1 C-5 的先例（R1 判在契約內） |
| D-54-6 | **引用的 Spec commit 是 `7e96ab7`**：Issue #54 的引用行所寫的 commit；內文雜湊離線重建相同（第 1 節） | §6.8「所依據的 Spec（含引用的 commit）」 |
| D-54-7 | **AQ-E2-4 寫為已決定（D-9）**，依 §6.8；aq-answers record 第 2 節 (5) 的 AC(3)（AQ-E2-4 待 acceptor）寫在 D-9 之前，已由 CL-E2-16 與 §6.8 取代 | §6.8；CL-E2-16 前言 |
| D-54-8 | **日期**：保留 CL-E2-15 (2) 與 aq-answers record 中的「12/8」（P-10 原訂、被 D-7 取代的執行日期），計為已決定的執行日期；RT-D1 與改讀表中的「2026-11-27」是 acceptor 決定的日期，與寫定日期同一天（commit `b381e65` 在 2026-11-27） | AC(7)；AC(3) 要求 RT-D1 逐字；C-3、C-4 |
| D-54-9 | **測試讀 `7e96ab7:DESIGN.md`**（`git show`，`tests/test_e2_groups.py` 以 `222666a` 的同一做法），不讀工作目錄的 `DESIGN.md`：凍結的計畫轉寫的是當時的 `DESIGN.md`，之後 W-DOC-FINAL 的現況註記（TI-E2-NC-DOC）不應使測試失敗。`7e96ab7..HEAD` 的 `DESIGN.md` 沒有變更 | `ba001cc` |
| D-54-10 | **`plan_id` 的核對用 `experiments/e2/manifest.py` 的 `declared_plan_id`**，即第二階段凍結腳本對計畫檔套用的同一規則；只匯入模組，不執行腳本 | EM-4；CL-E2-15 (5) |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 計畫的核對

- 計畫由抽取產生，之後逐段讀過全文。repo 內的測試另寫一套抽取（不共用產生腳本），對每一個標記比較整段文字、來源與所在的節，並要求標記集合恰好等於預期（73 個）、表格列恰為來源的列（NC 7 列、NC-D 6 列、知識庫 1 列、G2 18 列、改讀 8 列）。
- 突變（第 5 節）涵蓋 R1-47-02 的三個漏洞：刪去 OR-5 規則 2 整句、GR-3 的同一位置改為不同、同一行的否定與肯定 P90，都使檢查失敗。
- 計畫的位元組：UTF-8、沒有 BOM、LF、結尾一個換行；`git ls-files --eol` 是 `i/lf w/lf`。`plan_id:` 恰一次；`declared_plan_id` 回傳 `E2-AP-v2`。

### 8.2 FM-6 與 E1 凍結；`E2-AP-v1`

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（只讀追蹤中的程式與檔案）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |
| `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`） | `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`，與 `59c1eee` 相同（位元不變） |
| `experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`，規則 T 與 blob） | `e3f77a638474a52d04d5e6846ca06a044b2ea7b36a84838aa10dab5bf06fdf91` |

`git diff --quiet 06ac0f4 ba001cc -- experiments/e2/ANALYSIS_PLAN.md experiments/e1_lite experiments/freeze src app DESIGN.md README.md CLAUDE.md AGENTS.md .claude pyproject.toml .gitignore` → exit 0。TI-FRZ-1：不觸及。計畫是 `.md`，不在 EF-6 的範圍內。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；HEAD `ba001cc`，`git status --short` 只有未追蹤的 zip（工作目錄等於受審 subject；本 worklog 尚未寫入）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`。2026-11-27 20:49:31 開始，20:57:51 結束。
- 結果：**`12510 passed in 497.92s (0:08:17)`**，exit 0；摘要中沒有 failed、error、skipped、xfailed。新測試單獨執行：`206 passed`；與 `tests/test_e2_analysis_plan.py` 一起：`328 passed`。
- 沒有新增 xfail／skip；既有測試沒有修改（`git diff --name-only 06ac0f4 ba001cc -- tests` 只有新檔）。
- 第一次完整執行（`b381e65`）在 `ba001cc` 的修正之前由本 Executor 中止，不作為證據。

### 8.4 E-8：範圍

- `git diff-tree --name-only -r b381e65`：`experiments/e2/ANALYSIS_PLAN_v2.md`、`tests/test_e2_analysis_plan_v2.py`；`ba001cc`：`tests/test_e2_analysis_plan_v2.py`。本 worklog 在之後的 record-only commit。都在允許的位置。
- `06ac0f4..ba001cc` 另有別人的 `0fbcbf5`、`a078131`（`issue-52.md`、run record），不是本 Executor 的修改。
- 沒有 stage `docs/review/ui-delta-review-20261120.zip`。

### 8.5 E-7：用語

- 受限詞的檢查（`check_restricted_terms`）：「P90」「百分位」只在「保守估計不稱為 P90 或任何百分位數」（AP2-9）與「不把保守估計稱為 P90 或任何百分位數」（E-7）；「警特報」只在「降雨機率 ≥70% 不是官方警特報」與「不把降雨機率 ≥70% 寫成官方警特報」；「Google」只在「不宣稱個人配速比 Google Maps 或一般導航準」；「已驗證」只在 E-7 的「不把任何啟發式門檻…描述為已驗證」；沒有「驗證過」「不離開本機」；「只留在」只在 E-7 的否定句。
- 啟發式的設定都寫沒有驗證：GR-1 的 10 次與 BK-5 的路況設定（E-7）、60 秒（NC-D6、CL-E2-2 (6)）。折返判斷的啟發式規則沒有出現。
- 計畫沒有任何 E2 的數字或結果；合成與 Pilot 的輸出標示（「SYNTHETIC — not an E2 result」「PILOT — not an E2 result」）都在。本 worklog 同樣只以否定句提到上述詞。

### 8.6 E-6：H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **結果與狀態的陳述對應 evidence**：計畫沒有結果、PASS 或「已執行」的陳述；現況只有第 0 節的表（每列有依據），原文中的現況句以讀法標明是寫定時的狀態（C-2）。
- **保留行程**：本 Ticket 沒有程式；計畫寫 E2 不出真實行程題（D-6、RT-D1）。
- **技術檢查與合成的數字不寫成 E2 的結果**：本 worklog 的數字（測試數、雜湊）都是本 Ticket 的核對。
- **以失敗面檢查**：(a) AP2-4 原文不轉寫，避免「未定義」；(b) 被取代的 CL-E2-15 (2) 的「預設同時凍結（AQ-E2-4）」照錄，但第 0 節寫明 CL-E2-16 取代它；(c) §4.4 的舊狀態欄不轉寫，避免把 BLOCKED／待決的舊狀態寫成現況；(d) 本檔自己的文字只指向位置或重述，第 0 節列出它們的範圍；(e) `plan_id:` 只在檔首，凍結腳本的宣告核對不會拒絕本檔。

### 8.7 E-3、E-4 與外部活動；私有資料

- 沒有測試資料檔；突變的一行都是虛構的（`T123`、`23.12345`、`2026-12-01` 等）。
- 沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出；沒有呼叫 GitHub。測試唯一的子程序是 `git show 7e96ab7:DESIGN.md`（本機）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`tests/`、`experiments/`、`DESIGN.md`。沒有執行 `experiments/` 的腳本（測試只匯入 `manifest.py` 的函式）。
- 產生腳本與暫存輸出在 repo 外的 session 暫存目錄，不進 git。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。
- 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 BLOCKED 的部分。C-1、C-2 是轉寫時看到的 SPEC-E2 內容之間或與 acceptor 決定之間的張力；計畫照原文轉寫、不裁決，不影響本 Ticket 的 AC。

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **CL-E2-16 (5) 與 AQ-E2-3**：CL-E2-16 (1) 把知識庫（G-KB）列為 D-9 項目，(5) 寫「D-9 項目在第二階段之前沒有完成時，第二階段不進行」，並把 G2-17 改為「在第二階段之前完成」；而 §6.8 與 CL-E2-15 (3) 仍把 AQ-E2-3（缺少知識庫時是否凍結並揭露）列為待 acceptor。若知識庫沒有完成，是第二階段不進行，還是依 AQ-E2-3 的回答處理，SPEC-E2 沒有寫定。計畫照錄兩者 | Design Authority（第二階段之前） |
| C-2 | **AP2-8 的「那個上限沒有核准」**是 SPEC-E2 寫定時的狀態；D-1、D-2 之後整體 US$30 已授權、程式上限是子額度的 80%。計畫照原文轉寫，第 0 節的讀法寫明原文的現況句是寫定時的狀態；AP2-8 的條件本身不受影響 | Design Authority（若要在題庫凍結前以 clarification 更新） |
| C-3 | **「12/8」**（CL-E2-15 (2) 與 aq-answers record 的「取代 P-10 的 12/8」）保留，計為已決定的執行日期（D-54-8）；Reviewer 判斷是否符合 AC(7) 的例外 | Reviewer |
| C-4 | RT-D1 與改讀表中的「2026-11-27」是 acceptor 的決定日期，只因寫定日期同一天才與 AC(7) 一致；若計畫在其他日子重新寫定，這兩處會是寫定日期以外的日期 | Reviewer；必要時 Design Authority |
| C-5 | 不拆的 clarification 轉寫全文，所以計畫含其他 Ticket 的 AC 文字（例如 CL-E2-11 (e)、CL-E2-8 的測試名稱），以及 §6.8 清單之外的原文（D-54-5）。若 Reviewer 認為任何一段超出範圍，刪除即可，不影響 AC | Reviewer；有爭議時 Design Authority |
| C-6 | aq-answers record 第 2 節 (5) 的 E2-8 AC(3) 寫 AQ-E2-4 待 acceptor，與 §6.8 不同；依 §6.8（D-54-7） | Reviewer（資訊） |
| C-7 | 計畫以 session 暫存目錄的抽取腳本產生，腳本不進 git；repo 內的測試獨立重新抽取並整段比較，可重現 | Orchestrator（資訊） |
| C-8 | Issue #54 的內文沒有線上讀回；離線重建的雜湊與 run record 相同（第 1 節） | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | SPEC-E2 的 SIA 與 phase acceptance（第一階段的紀錄，含本計畫的 `plan_id` 與雜湊，12/5 或之前）；第二階段的清單指向 `E2-AP-v2` | Orchestrator；Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增：`experiments/e2/ANALYSIS_PLAN_v2.md`（276 行；blob SHA-256 `e3f77a638474a52d04d5e6846ca06a044b2ea7b36a84838aa10dab5bf06fdf91`，與規則 T 雜湊相同）。
- 新增：`tests/test_e2_analysis_plan_v2.py`（206 個測試；`ba001cc` 的 blob SHA-256 `fe0952bc8848bf4e3e6f81850bd6add74c2b7e958b722f9649edf068df4f7651`）。
- 新增：本 worklog。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `b381e65`：計畫與測試（commit 日期 `2026-11-27 20:46:23 +0800`＝寫定日期）。
  - `ba001cc`：測試的 `DESIGN.md` 來源（D-54-9）。
  - 本 worklog（record-only）：hash 由 return 記錄。
  - 每次都以 `git commit --only -- <paths>` 只提交上列檔案。

## 12. 沒有做的事

- 沒有修改 `E2-AP-v1`、`tests/test_e2_analysis_plan.py`、既有測試、程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`FM-20261120-01`、FM-6 或 `experiments/freeze/`；沒有碰 E2-6 的檔案。
- 沒有修改或讀取 GitHub Issue #54；沒有修改 run record。
- 沒有網路、API 或 LLM 請求；沒有支出。
- 沒有執行 `experiments/` 的腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有產生 E2 凍結清單、題庫或任何 E2 的數字；E2 仍是 NOT RUN。
- 沒有派工 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：C-1、C-2 交 Design Authority。

## 13. Correction before R1（CL-E2-17、CL-E2-18；run record 事件 78、79）

本節是 correction 的紀錄（record-only 的附加）；第 1～12 節沒有改寫，與本節衝突時以本節為準。

- **指示**（Orchestrator，HEAD `c50b9a6`）：Design Authority 就 C-1、C-2 在 `derivation-spec-e2.md` 第 14 節追加 **CL-E2-17**（知識庫與 AQ-E2-3：CL-E2-16 (5) 的「第二階段不進行」只適用於 W-VAL-R3、W-CON-WX、G-SRC 的工具與 T7、A3 規則 3／天氣提供者的接線；知識庫與 T8 沒有完成時第二階段等 AQ-E2-3 的回答；G2-17 改讀；AQ-E2-3 的原文取代第 10 節）與 **CL-E2-18**（AP2-8 的預算依 D-1、D-2；`--cap-usd` ＝ min（子額度的 80%，子額度減去 run record 已累計的支出））（commit `4120a26`；`git diff --stat 7e96ab7 4120a26 -- docs/governance/records/decisions/` 只有該檔 9 行新增）。範圍只有計畫、其測試與本 worklog。兩條都讀過全文；沒有改變結果的歧義，不是 BLOCKED。
- **計畫的修改**（commit **`c077f79`**，2026-11-27 23:44:45 +0800，與寫定日期同一天；`plan_id` 仍是 `E2-AP-v2`）：
  - 檔首：Spec 的 commit 改為 `4120a26`，clarification 範圍寫 CL-E2-2～CL-E2-18；第 10 節 AQ-E2-3 原文不再轉寫，CL-E2-16～CL-E2-18 只在 SPEC-E2 第 14 節。
  - 第 0 節：編輯清單第 2 項加 CL-E2-17（拆成項）；第 4 項加「第 10 節的 AQ-E2-3 原文（CL-E2-17 (4) 取代）」；讀法加一句：AP2-8 的現況句由緊接其後的 CL-E2-18 取代（CL-E2-18 (1)、(4) 要求以本條補足，不只靠讀法），CL-E2-16 (5) 的第一句與 G2-17 的改讀由緊接其後的 CL-E2-17 (1)～(3) 更正；AQ-E2-3 一列改為「**待 acceptor**，只在知識庫於第二階段之前沒有完成時才需要回答（CL-E2-17 (3)）」，依據 CL-E2-17 (2)～(4)；原文改為 **CL-E2-17 (4)** 逐字。
  - 第 4 節 AP2-8：原文照錄，緊接其後轉寫 **CL-E2-18** 全文。
  - 第 6 節：知識庫一列之後的一句改為指向 CL-E2-17 (2)、(3) 與第 0 節的 CL-E2-17 (4)。
  - 第 7 節：CL-E2-16 (5) 之後緊接 **CL-E2-17 (1)、(2)、(5)**；改讀表之後的一句改為「G2-10 另依 CL-E2-16 (5)；G2-17 依下面的 CL-E2-17 (3)，它取代 CL-E2-16 (5) 對 G2-17 的改讀」，接著轉寫 **CL-E2-17 (3)**。改讀表本身是 aq-answers record 的原列，不改（D-54-3）。
- **測試的修改**（同一 commit）：所有來源（SPEC-E2、四份 decision records、`DESIGN.md`）改以 `git show 4120a26:<path>` 讀取；`SPEC_COMMIT = "4120a26"`。新增或修改的測試：
  - `test_transcription_equals_its_source` 由 73 例變為 78 例（加 CL-E2-17 (1)～(5)、CL-E2-18；移除「AQ-E2-3 的原文」）；`test_every_transcription_is_verbatim_known_and_in_its_section` 隨之涵蓋。
  - `test_passages_the_edit_list_excludes_are_not_transcribed`：另要求第 10 節的 AQ-E2-3 原文不出現。
  - `test_open_questions_have_the_section_6_8_status[AQ-E2-3]`：新的寫法與依據。
  - `test_split_clarifications_are_only_the_five_declared`（原 `..._four_declared`）；`test_every_clarification_cl_e2_2_to_cl_e2_18_is_transcribed`（原 `..._cl_e2_16_...`）；`test_spec_cited_is_the_one_with_the_e2_8_ticket_section` 另要求 CL-E2-17、CL-E2-18 存在。
  - **AC(1)**：`test_ac1_conditions_are_in_their_ap2_item` 由 14 例變為 17 例（AP2-8 節內 CL-E2-18 的 `--cap-usd` 公式、跨次累計與停止、「那個上限沒有核准」已由 D-1 取代）。
  - **AC(4)**：`test_ac4_two_stage_freeze_content` 由 13 例變為 16 例（CL-E2-17 (1) 的適用範圍、(2) 的「在 AQ-E2-3 有回答之前不進行」、(3) 的 G2-17 讀法）。
  - 新增 `test_corrections_follow_the_passages_they_correct`：CL-E2-18 緊接 AP2-8、CL-E2-17 (1) 緊接 CL-E2-16 (5)、CL-E2-17 (3) 在 G2-17 改讀列之後、CL-E2-17 (4) 在第 0 節。
  - `test_ac3_knowledge_base_state_and_aq_e2_3`：新的知識庫說明。
  - **突變**：`test_checks_catch_planted_violations` 由 21 例變為 26 例：`cl_e2_18_cap`（80% 改 90%）、`cl_e2_18_deleted`、`cl_e2_17_scope`（只適用於三項改為全部 D-9 項目）、`cl_e2_17_3_in_section_0`（改標記）、`aq_e2_3_old_text`（加回第 10 節原文）。全部只寫 `tmp_path`。
  - 合計 **223 個測試**（原 206）。
- **核對**：`git diff-tree` 的 `c077f79` 只有 `experiments/e2/ANALYSIS_PLAN_v2.md`、`tests/test_e2_analysis_plan_v2.py`；兩檔 `i/lf w/lf`、沒有 CR。計畫的 blob SHA-256（＝規則 T）`14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302`（283 行）；測試 `e022fb07092bd4844ff0035e16dc6d7b7f909ae192bfc6f1c9b44efa57f3a6af`。`plan_id:` 恰一次；計畫中的完整日期只有 `2026-11-27`（CL-E2-18 (1) 的 acceptor 授權日期也是這一天，同 C-4）。FM-6：`code_fingerprint` 與 `FM-20261120-01` 的 16 個檔相同、`E1-AP-v1` 雜湊相同、`manifest_violations` 為 `[]`、`FM-20261120-01.json` 規則 T `5fe7160c…829c`；`E2-AP-v1` 仍是 `aa5f6d20…040f7a`。`git diff --quiet c50b9a6 c077f79 -- experiments/e2/ANALYSIS_PLAN.md experiments/e1_lite experiments/freeze src app DESIGN.md README.md CLAUDE.md AGENTS.md .claude pyproject.toml .gitignore` → exit 0。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。
- **E-1（主 checkout，HEAD `c077f79`）**：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，2026-11-27 23:45:06 開始、23:56:02 結束（開始時 `git status --short` 只有未追蹤的 zip，工作目錄等於 `c077f79`；本節在執行中寫入，不被測試讀取）：**`12527 passed in 653.86s (0:10:53)`**，exit 0；沒有 failed、error、skipped、xfailed。12527 ＝ 12510 ＋ 17（新增的測試案例）。新測試單獨：`223 passed`；與 `tests/test_e2_analysis_plan.py` 一起：`345 passed`。沒有新增 xfail／skip
- **AC 表的更新**（取代第 5 節的對應列；其他列不變）：

| AC | 測試 | 判定 |
| --- | --- | --- |
| 範圍：現況 | `test_open_questions_have_the_section_6_8_status[5]`（AQ-E2-3 依 CL-E2-17） | PASS |
| 範圍：轉寫的封閉清單 | `test_closed_edit_list_is_stated`；`test_every_transcription_is_verbatim_known_and_in_its_section`；`test_transcription_equals_its_source[78]`；`test_every_table_row_is_a_source_row_in_its_section`；`test_passages_the_edit_list_excludes_are_not_transcribed`；`test_split_clarifications_are_only_the_five_declared`；`test_every_clarification_cl_e2_2_to_cl_e2_18_is_transcribed`；`test_corrections_follow_the_passages_they_correct` | PASS |
| (1)（含 CL-E2-18） | `test_ap2_items_appear_once_each_in_spec_order`；`test_ac1_conditions_are_in_their_ap2_item[17]`；`test_ap2_4_nc_definitions_are_cl_e2_2_rows[7]`；`test_ap2_4_is_per_cl_e2_2_and_the_original_is_not_transcribed` | PASS |
| (3) 知識庫 | `test_ac3_knowledge_base_state_and_aq_e2_3` | PASS |
| (4)（含 CL-E2-17） | `test_ac4_two_stage_freeze_content[16]`；`test_ac4_two_stage_section_title_and_reread_freeze_conditions`；`test_corrections_follow_the_passages_they_correct` | PASS |
| 突變 | `test_checks_catch_planted_violations[26]` | PASS |

- **AC(8) 對照表的更新**：第 0 節的 AQ-E2-3 列與原文 ↔ **CL-E2-17 (2)～(4)**；第 4 節 AP2-8 ↔ AP2-8、**CL-E2-18**；第 6 節知識庫之後一句 ↔ CL-E2-16 (1)、**CL-E2-17 (2)、(3)、(4)**；第 7 節 ↔ 另加 **CL-E2-17 (1)、(2)、(5)**（CL-E2-16 (5) 之後）與 **CL-E2-17 (3)**（改讀表之後）。
- **Concerns 的處置**：C-1 由 CL-E2-17、C-2 由 CL-E2-18 解決（Design Authority）。新的觀察 **C-9**（資訊）：CL-E2-17 (2) 逐字寫「（原文見下）」，在計畫中 AQ-E2-3 的原文（CL-E2-17 (4)）位於第 0 節，也就是上方；第 6 節的一句已指出位置，原文不改。C-3～C-8 不變。
- **Binding**（自我觀測，不是派工者的正式核對）：agentId `a92c0a90e437b2128`，(model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}。
- **沒有做的事**：沒有修改 `E2-AP-v1`、既有測試、程式、`DESIGN.md`、run record 或其他檔；沒有網路、GitHub、API 或 LLM；沒有存取 `data/`、`.env`；沒有執行 `experiments/` 的腳本；沒有派工 subagent；沒有 push。受審 subject 改為 **`c077f79`**。

## 14. 結案（orch-default §7 P8；record-only 的附加，2026-11-28）

本節是附加的紀錄；第 1～13 節沒有改寫。**本次只修改本 worklog**：沒有修改計畫、測試、run record、audit record、decision records 或其他檔案（`git diff --quiet c077f79 7a1b512 -- experiments/e2/ANALYSIS_PLAN_v2.md tests/test_e2_analysis_plan_v2.py` → exit 0）。沒有呼叫 GitHub，沒有網路、API 或 LLM 請求。派工來源：run record 事件 85～86（HEAD `7a1b512`；本附加時的 HEAD 是 `12402d7`，其間只有 E2-6 的 worklog commit）。

### 14.1 R1

- Record：`docs/governance/records/audit/issue-54-c1-r1.md`（SHA-256 `1799af403ebdec0923336de0085c769cfec01e8f7e483da3d43029d5de82b3dc`；run record 事件 84 派工）。`primary_reviewer` agy `gemini-4-neon-medium`，cycle 1 R1。受審 subject：BASE `06ac0f4`，HEAD `af78f5c`；實質受審的 commits 是 `b381e65`、`ba001cc`、`c077f79`。**`Verdict: PASS`**，blocking 0；沒有需要 Design Authority 的 routing signal；model diversity 不宣稱（待派工者核對兩端的 binding）。
- Reviewer 的檢查：目標測試兩輪各 `345 passed`；以 `git show 4120a26:` 逐字抽查 15 段，全部一致；獨立突變 12 項中 11 項被檢查抓到，未抓到的一項（文末附加不含受限詞的散文宣稱）由 Reviewer 逐行人工核對計畫中「本檔自己的文字」18 行補足。完整套件 NOT RUN by Reviewer（agy sandbox 的限制）；第 13 節的 `12527 passed`（`c077f79`）是本 Executor 的結果。
- **與派工訊息的差異**：派工訊息寫 R1「0 non-blocking」，但 record 第 2 節有一項 **R1-54-01（Low／non-blocking）**。本 worklog 依 record 記錄：測試檔的兩處 docstring 在 `c077f79` 之後過時——`test_spec_cited_is_the_one_with_the_e2_8_ticket_section` 的 docstring 仍寫事件 68 的 commit 與「tracked SPEC-E2」，模組 docstring 仍寫「CL-E2-2 to CL-E2-16」；常數、註解與所有斷言都已正確更新。Disposition（record）：本 cycle 保留，之後經授權的測試維護時同步這兩處 docstring；**owner：Executor，由 Orchestrator 在合法的後續範圍派工**。本次是 record-only，沒有修改測試。
- Binding 的核對由 Orchestrator 記錄在 run record，本 worklog 不自述。
- Reviewer 另判 CL-E2-19、CL-E2-20（`e2c4e2f`，只針對 E2-6 的 `prompts.py`）不收錄於 `E2-AP-v2` 是正確的、在契約內。

### 14.2 R1 前的 clarification 與 correction

- **CL-E2-17**（C-1）與 **CL-E2-18**（C-2）：Design Authority 在 `derivation-spec-e2.md` 第 14 節追加（commit `4120a26`）。
- **Correction `c077f79`**（第 13 節）：計畫的依據改為 `4120a26`，轉寫 CL-E2-17（第 0 節 AQ-E2-3 一列與 CL-E2-17 (4)、第 6 節的知識庫說明、第 7 節 CL-E2-16 (5) 之後的 (1)、(2)、(5)、G2-17 的 (3)）與 CL-E2-18（AP2-8 之後）；測試以 `git show 4120a26:` 讀所有來源，223 個測試。R1 判 AC(1)（含 CL-E2-18 (4)）與 AC(4)（含 CL-E2-17 (5)）符合。

### 14.3 Concerns 的最終處置

| # | 事項 | 處置 |
| --- | --- | --- |
| C-1 | CL-E2-16 (5) 與 AQ-E2-3 的張力 | **已解決**：Design Authority 以 CL-E2-17 更正；`c077f79` 轉寫。**結束** |
| C-2 | AP2-8 的「那個上限沒有核准」已過時 | **已解決**：Design Authority 以 CL-E2-18 落實 D-1、D-2；`c077f79` 在 AP2-8 之後轉寫。**結束** |
| C-3 | 保留「12/8」 | R1 判 **within contract**（已決定的執行時程變更，逐字轉寫）。**結束** |
| C-4 | RT-D1、改讀表、CL-E2-18 (1) 中的 `2026-11-27` | R1 判 **within contract**（與寫定日期同一天，符合 AC(7)）；資訊：若日後於其他日期發布新版計畫，DA 可視需要把必要揭露中的決定日期列入例外。**結束** |
| C-5 | 整段的 clarification 與 §6.8 清單之外的原文 | R1 判 **within contract**（逐字轉寫、沒有新增條件，同 E2-1 C-5 的先例）。**結束** |
| C-6 | aq-answers record (5) 的 AQ-E2-4 與 §6.8 不同 | R1 判 **within contract**（依 §6.8 與 CL-E2-16 正確）。**結束** |
| C-7 | 產生腳本不進 git | R1 判 **within contract（HOW）**；計畫與測試已追蹤且可獨立重現，腳本本身 NOT VERIFIED、不需依賴。**結束** |
| C-8 | Issue #54 內文沒有線上讀回 | R1 **離線重建核對**，雜湊相同；線上狀態 NOT VERIFIED。**結束** |
| C-9 | CL-E2-17 (2) 的「（原文見下）」而原文在第 0 節 | R1 判 **within contract**（不得改原文；第 0 節表與第 6 節已指出位置）。**結束** |
| R1-54-01 | 測試的兩處 docstring 過時（Low） | 本 cycle 保留；owner Executor，由 Orchestrator 派工（第 14.1 節） |

### 14.4 最終狀態

- Work item E2-8：Executor 的工作、self-verification、R1 前的 correction（第 13 節）與 R1（PASS）都已完成；結案判定由 Orchestrator 依 orch-default §7 P1～P8 進行。
- 受審 subject：`b381e65`＋`ba001cc`＋`c077f79`（計畫 `14dd77ae8721bf71f8a367fdfefaa6c8c46352531f0467bc24103a46e922f302`）；本附加是 record-only（P7）。
- 不是 SPEC-E2 的 SIA、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。`E2-AP-v2` 的 `plan_id` 與雜湊由 SPEC-E2 的 DA phase acceptance 記為第一階段的紀錄（CL-E2-15 (2)，12/5 或之前）。
- Binding（自我觀測，不是派工者的正式核對）：agentId `a92c0a90e437b2128`，(model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}。

### 14.5 NOT RUN 與 remaining work

- NOT RUN：E2 的 Pilot 與正式執行；題庫、標準答案與 E2 凍結清單都不存在；W-E2-\* 仍 BLOCKED 或待 derivation。
- Remaining：R1-54-01 的 docstring 同步（Executor，由 Orchestrator 派工）；SPEC-E2 的 SIA 與 phase acceptance（12/5 或之前）；AQ-E2-3 只在知識庫於第二階段之前沒有完成時才需要回答（acceptor，CL-E2-17）；push、PR、合併（acceptor，RB-1）。
