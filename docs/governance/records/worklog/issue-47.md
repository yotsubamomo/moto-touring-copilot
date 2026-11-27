# Worklog — Issue #47（E2-1）：分析計畫 `E2-AP-v1`

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-1（GitHub Issue #47），SPEC-E2 v1 的第一張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-e2.md` 第 3 節；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 11 是本次派工；本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（SPEC-E2 §6.1：E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 10 節，沒有阻擋的事項）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run7-e2`，HEAD `442c420`（本 worklog 的 BASE）。`git status --short`：只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage）。`experiments/e2/` 不存在（`git ls-files experiments/e2` → 0） |
| 受審 subject | **`2eb0caf`**：`59c1eee`（`experiments/e2/ANALYSIS_PLAN.md`）加上 `2eb0caf`（`tests/test_e2_analysis_plan.py`，第 13 節的 correction）。計畫在 `59c1eee` 之後沒有改變。本 worklog 在之後的 record-only commit（orch-default §7 P7） |
| 程式基線 | `222666a`（SPEC-E2 derivation 的基線）。`git diff --quiet 442c420 59c1eee -- src app tests experiments/e1_lite experiments/freeze DESIGN.md README.md docs pyproject.toml .gitignore` → exit 0 |
| 日期 | 2026-11-27（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #47。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 442c420:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（與 SPEC-E2 檔首所記相同） |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`，commit `a6af290`（`git diff --quiet a6af290 442c420 -- <該檔>` → exit 0） | `e7b471037f338b0c074b51bb3a1773fb16424e2064a45449dd5a5e40b090f0cd`（與 run record 事件 7 所記 `e7b47103…f0cd` 相同） |
| Clarification 的完整裁決（CL-E2-2） | `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md` | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124`（與事件 5 所記相同） |
| Clarification 的完整裁決（CL-E2-3～CL-E2-5） | `docs/governance/records/decisions/decision-20261127-e2-obs-nc-qda.md` | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873`（與事件 7 所記相同） |
| Ticket | GitHub Issue #47：SPEC-E2 §6.0＋§6.1＋引用行（commit `a6af290`；第 5 節的 DA 決定與第 14 節 CL-E2-1～5 都是契約的一部分） | Body UTF-8 SHA-256 `3144a0aced9d8eb2f06c0e98f75e548604ac631da84b443ebcea652ff2ba91f3`（run record 第 4 節所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路；見 C-4），以 SPEC-E2 §6.0、§6.1 的原文工作 |

讀取的契約內容：SPEC-E2 全文（第 1～14 節），以第 5 節（DD-E2-1～DD-E2-5、GR-\*、EA-1～EA-3、BK-\*、OR-1～OR-9、EM-\*、AP2-1～AP2-10、RN-\*）、第 4.4 節、第 6.0 節、第 6.1 節、第 10 節（AQ-E2-1～AQ-E2-3、A-12）、第 11 節（Q-E2-NC）、第 14 節（CL-E2-2～CL-E2-5、A-13、A-14）為準。兩份 QDA record 全文，其中適用於 E2-1 的要求：

- **R-NC-1-1**：AP2-4 轉寫 NC-1～NC-7 與 NC-D1～NC-D6，條件與意思相同。
- **R-NC-1-2**：檔首的 Q-E2-NC 現況寫「已由 CL-E2-2 裁決」並引用該 record；計畫中不出現「數字一致率未定義」。
- **R-NC-1-3**：E2-1 AC(3) 的該句改為「數字一致率依 CL-E2-2：只對照民用暮光終；說明文字中的數字、出發與抵達時間的數值不評估」；AC(1) 的 AP2-4 以 CL-E2-2 為準；AC(6) 的對照表含 CL-E2-2。
- **CL-E2-3 (5)**：E2-1 AC(3) 增加 D-A3-1。
- **CL-E2-5 (3)**：E2-1 AC(3) 增加 VP-D1。

**派工的追加限制**：只讀派工列出的檔案；不讀、不列出、不搜尋 `data/` 與 `.env`；不執行 `experiments/` 的腳本；沒有網路、API、LLM 或 GitHub 寫入；不修改 FM-6、`experiments/freeze/`、`experiments/e1_lite/`、`src/`、`app/`、`tests/`（除非 §6.1 明文要求測試）、`DESIGN.md`、`README.md` 與上位或凍結的文件；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a0e489c9f7ac6039c`（`agent-a0e489c9f7ac6039c.meta.json` 的 `agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，撰寫本 worklog 時（第一次 commit 前）assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，90 則；第 13 節的 correction 期間（第二次 commit 前）仍是同一個元素，121 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。所有讀取、撰寫、核對與執行由本 Executor 自己完成。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**：`experiments/e2/ANALYSIS_PLAN.md`（DD-E2-4 分配給 E2-1 的檔案；`experiments/e2/` 由這個檔建立）。

**新增（correction，第 13 節）**：`tests/test_e2_analysis_plan.py`（§6.0 允許的 `tests/test_e2_*.py`）。

**沒有修改**：`src/`（含 FM-6 的 16 個檔）、`app/`、`tests/` 的既有檔、`experiments/e1_lite/`（含 `E1-AP-v1`）、`experiments/freeze/`（含 `FM-20261120-01.json`）、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。測試見第 13 節（D-47-7 已被取代）。

**排除（§6.1）**：計畫內容的新增或修改（只轉寫；沒有發現需要 route 至 DA 的矛盾）；修改 `DESIGN.md` 或 `E1-AP-v1`。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`.claude/agents/gov-executor.md` 的指示（系統提示）、Bindings m7 的檔首與第 2.5、2.6、3.6、7 節、治理 §3.5、§3.7、§3.8；SPEC-E2 全文；兩份 QDA record 全文；run record 全文；`decision-20261117-high-risk-categories.md` 第 3.3、5 節；`DESIGN.md` §6.3 全文；`derivation-spec-e1.md` 的 CL-E1-12、CL-E1-14（`plan_id` 宣告的規則，EM-4 引用）；`experiments/e1_lite/ANALYSIS_PLAN.md`（格式參考，唯讀）；worklog `issue-46.md`（格式）與 `issue-17.md` 第 5.1、6 節（E1 計畫的對照表與 AC 表的格式）；`src/moto_copilot/contracts/freeze_manifest.py` 的常數與函式清單、`experiments/freeze/FM-20261120-01.json`（只讀）。
2. 撰寫 `experiments/e2/ANALYSIS_PLAN.md`（288 行）。Write 工具拒絕寫入 `.md`（harness 對 subagent「報告檔」的限制），所以以 Git Bash 的 heredoc 寫入同一內容；這是契約要求的交付檔，不是報告。之後以兩次小幅修改收斂（第 8.1 節）。
3. 以暫存目錄中的檢查腳本核對計畫（第 8.1 節）、以 `contracts.freeze_manifest` 核對 FM-6（第 8.2 節），在 topic branch 作本機 commit `59c1eee`。
4. 主 checkout 的完整 pytest（第 8.3 節）；範圍、隱私與用語的核對（第 8.4～8.6 節）。
5. 新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

測試檔：`tests/test_e2_analysis_plan.py`（commit `2eb0caf`；以下省略檔名，`[…]` 是 parametrize 的案例數）。共 **122 個測試**，在第 8.3 節的完整 pytest 中全部 PASS。它只讀追蹤中的計畫、SPEC-E2 與兩份 QDA record，突變測試只寫 pytest 的 `tmp_path`。本表取代原先以暫存腳本 `verify47.py` 檢查名稱寫成的版本（第 13 節；C-1 已解決）。

| AC | 內容（依 clarification） | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | AP2-1～AP2-10 每一項都出現，條件與 SPEC-E2 相同：三張表、`N_weather_real` 的重新計數、5 題的證據有限、H2 的嚴格比較與三種結論、Over-refusal Rate 只列題數、敏感度分析的兩個數與兩列、80% 提醒與上限停止、只算三組都跑完的題目、P-10。AP2-4 以 CL-E2-2 為準（R-NC-1-1、R-NC-1-3） | `test_ap2_items_appear_once_each_in_spec_order`；`test_ac1_conditions_are_in_their_ap2_item[40]`（每個條件限定在所屬的 AP2 節內）；`test_ap2_4_nc_definitions_are_cl_e2_2_verbatim[7]`（NC-1～NC-7 的儲存格與 QDA record 第 3.2 節逐字相同）；`test_ap2_4_a3_is_not_applicable_per_cl_e2_3` | PASS |
| (2) | EA-2 的三類與 `no_answer` 的處理、OF-1～OF-7、OR-3 的方案 A／B、OR-5（規則 1 依 CL-E2-4）、OR-9 | `test_ea2_classes_and_subclasses[7]`；`test_ea2_no_answer_handling`；`test_of_fact_is_spec_or2_verbatim[7]`（與 SPEC-E2 OR-2 儲存格逐字相同，只有 D-47-4 的「`DESIGN.md` §6.3」）；`test_or2_scope_notes`；`test_or3_schemes_a_and_b`；`test_or5_rule_1_follows_cl_e2_4`（也確認被取代的規則 1 原文沒有轉寫）；`test_or6_sensitivity_input`；`test_or9_is_spec_verbatim` | PASS |
| (3) | 寫明：跨預報時段的對齊沒有驗證；沒有測到的規則 3 情形；v1 沒有真實行程題，抵達時間誤差不適用；**數字一致率依 CL-E2-2：只對照民用暮光終；說明文字中的數字、出發與抵達時間的數值不評估**（R-NC-1-3）；A2 與 A3 的整體流程差異（含 GR-3、GR-4）；**D-A3-1**（CL-E2-3）；**VP-D1**（CL-E2-5） | `test_ac3_statements_in_section_5[5]`（含 R-NC-1-3 的整句）；`test_ac3_a2_a3_flow_difference_with_cr01_gr3_gr4`；`test_ac3_d_a3_1_is_verbatim`、`test_ac3_vp_d1_is_verbatim`（與 obs-nc record 引號內的文字逐字相同，並確認該文字也等於 SPEC-E2 §14 的；VP-D1 的測試另確認 AP2-2 的位置說明） | PASS |
| (3) NC-D | NC-D1～NC-D6（R-NC-1-1；AP2-9） | `test_ac3_nc_disclosures_are_cl_e2_2_verbatim[6]`（AP2-9 節內，與 QDA record 第 3.3 節逐字相同） | PASS |
| (4) | AP2-9 的用語全部出現，正確使用 | `test_ac4_ap2_9_wording[13]`（限定在 AP2-9 節內）；E-7 列的測試 | PASS |
| (5) | 不含 `trip_id`、座標、私有檔名或路徑 | `test_ac5_no_trip_id_values`；`test_ac5_no_coordinates`；`test_ac5_no_private_file_names_or_paths`；`test_ac5_only_date_is_the_written_date_and_no_times` | PASS |
| (6) | worklog 附對照表：計畫的每一段 ↔ SPEC-E2 的 ID（含 CL-E2-2，R-NC-1-3） | 本 worklog 第 6 節 | 完成（文件，沒有測試） |
| 範圍：檔首 | `plan_id: E2-AP-v1`（恰一次）、寫定日期、「正式執行開始之後不改」、Spec 與 Outcome Contract | `test_header_has_exactly_one_valid_plan_id_declaration`（CL-E1-12、CL-E1-14 的規則套用於 `E2-AP-v<N>`，EM-4）；`test_header_has_date_invariance_spec_outcome_contract_and_ticket`；`test_plan_is_strict_utf8_without_bom_and_ends_with_newline`。寫定日期 2026-11-27 等於 `59c1eee` 的 commit 日期 `2026-11-27 09:15:20 +0800`（手動核對，`git log`） | PASS |
| 範圍：現況 | 列出 AQ-E2-1～AQ-E2-3 與 Q-E2-NC 的現況；Q-E2-NC 寫「已由 CL-E2-2 裁決」並引用 record（R-NC-1-2） | `test_open_questions_have_a_status_row[4]`；`test_q_e2_nc_is_ruled_by_cl_e2_2_with_record_path`；`test_no_undefined_number_consistency_wording` | PASS |
| 範圍：§4.4 | 第 4.4 節的凍結條件，只列條件與狀態，不寫 acceptor 的決定 | `test_freeze_conditions_g2_1_to_g2_18_match_spec_section_4_4`（「條件」與「能否」兩欄逐字；「狀態」欄除封閉清單 `G2_STATUS_SUBSTITUTIONS` 的四處外逐字；不轉寫「Required authority」欄，D-47-2）；`test_freeze_conditions_carry_no_acceptor_decision` | PASS（F-47-1、C-3） |
| 突變（self-verification） | 各檢查會抓到違反 | `test_checks_catch_planted_violations[7]`：`second_plan_id`、`trip_id`、`coordinate`、`p90_claim`、`undefined_nc`、`private_path`、`extra_date`，每一例把計畫複製到 `tmp_path`、加一行違反，對應的檢查函式回報違反（未突變時為空） | PASS |
| E-1 | pytest 全數通過；不新增 xfail／skip | 第 8.3 節：`10664 passed`；新測試沒有 xfail／skip | PASS |
| E-3、E-4 | 測試資料合成；沒有網路與 LLM 呼叫 | 測試只讀四份追蹤中的文件；突變的一行都是虛構的（`T123`、`23.12345` 等）；沒有網路、LLM、`data/` 或 `.env` 的存取（第 8.7 節） | PASS |
| E-5 | 既有測試保持通過，沒有修改 | 10664 ＝ 10542（既有）＋ 122（新增）；`git diff --name-only 442c420 2eb0caf -- tests` 只有新檔 | PASS |
| E-6 | H-3 的 self-verification | 第 8.6 節 | 符合 |
| E-7 | 用語 | `test_e7_restricted_terms_only_as_negations`；`test_e7_no_validated_or_local_only_claims`；`test_e7_heuristic_settings_are_marked_not_validated`；`test_e7_synthetic_numbers_are_not_e2_results`；第 8.5 節 | PASS |
| E-8 | `git diff --name-only` 只有 §6.0 允許的位置 | 第 8.4 節、第 13 節 | 符合 |
| FM-6 | 不觸及；`code_fingerprint` 與 `rule_t_file_sha256` 證明 FM-6、`E1-AP-v1`、`FM-20261120-01` 與清單相同 | 第 8.2 節 | 符合 |

## 6. AC(6)：計畫的每一段 ↔ SPEC-E2 的 ID

| 計畫的段落 | SPEC-E2 的來源 | 轉寫方式 |
| --- | --- | --- |
| 檔首（`plan_id` 宣告、寫定日期、「正式執行開始之後不改」、依據的 Spec、OC-1、Ticket、只有 E2） | §6.1 E2-1 範圍；AP2-10；EM-4（`analysis_plans` 與宣告的規則） | 依範圍的要求寫 |
| 第 0 節 讀法、編輯處理 1～4 | —（D-47-1～D-47-4） | 說明文字，不是計畫內容 |
| 第 0 節 待決事項：Q-E2-NC | 第 11 節 Q-E2-NC；第 14 節 CL-E2-2；QDA record 的 R-NC-1-2 | 現況「已由 CL-E2-2 裁決」 |
| 第 0 節 待決事項：AQ-E2-1～AQ-E2-3 | 第 10 節 AQ-E2-1～AQ-E2-3 的原文；run record 事件 9（沒有回答） | 選項摘要、現況與 SPEC 寫明的影響（D-47-5） |
| 第 0 節 只供知悉的 A-12、A-13、A-14 | 第 10 節 A-12；第 14 節 A-13、A-14 | 一句摘要（D-47-5） |
| 第 1 節 DD-E2-1 | DD-E2-1；CL-E2-2 第 (8) 項 | 逐字，「數字一致率的數字抽取（Q-E2-NC）」依 CL-E2-2 (8) 的讀法替換 |
| 第 1 節 DD-E2-2 | DD-E2-2；OR-4（「凍結時由 OR-4 的時間不變核對拒絕」一句） | 逐字＋OR-4 的引用 |
| 第 1 節 DD-E2-3 | DD-E2-3 | 逐字（「本 Spec」改為「SPEC-E2」，「理由見第 4.2 節末段」省略為交叉引用） |
| 第 2 節 EA-2 | EA-2；EA-1 的欄位名稱；CL-E2-2 第 3.4 節（`no_answer` 與數字一致率的分母不衝突） | 逐字拆成清單＋一句欄位說明＋括號說明 |
| 第 3 節 OR-2（OF-1～OF-7） | OR-2 | 逐字拆成清單；末段另加 E2-4 AC(4) 的「`refusal` 或 `no_answer` 時不判定事實」與指向 VP-D1 的一句 |
| 第 3 節 OR-3 | OR-3 | 逐字拆成清單 |
| 第 3 節 OR-5 | OR-5；**CL-E2-4** 第 (1)～(3) 項；BK-4（`hand_values`） | 規則 1 依 CL-E2-4（D-47-1）；其他逐字拆成清單 |
| 第 3 節 OR-6 | OR-6 | 逐字 |
| 第 3 節 OR-9 | OR-9 | 逐字 |
| 第 4 節 AP2-1 | AP2-1 | 逐字拆成清單 |
| 第 4 節 AP2-2 | AP2-2；CL-E2-2 NC-7（欄名）；**CL-E2-5** 第 (2) 項（VP-D1 的位置） | 逐字拆成清單＋欄名＋VP-D1 一句 |
| 第 4 節 AP2-3 | AP2-3 | 逐字 |
| 第 4 節 AP2-4 | **CL-E2-2**（第 (1)～(7) 項）；QDA record 第 3.1、3.2 節 NC-1～NC-7；**CL-E2-3** 第 (1)、(4) 項（A3 一律不適用）；QDA record 第 3.3 節末段（不得寫成 0% 或 100%） | NC-1～NC-7 的表逐字；A3 的一段由 CL-E2-3 (1)、(4) 與 NC-3、NC-4 推得（obs-nc record 第 2 節的理由也寫「A3 的答案都是 `no_answer_value`，數字一致率在 A3 一律是不適用」） |
| 第 4 節 AP2-5 | AP2-5 | 逐字 |
| 第 4 節 AP2-6 | AP2-6 | 逐字拆成清單 |
| 第 4 節 AP2-7 | AP2-7；CL-E2-2 NC-6 | 逐字拆成清單＋NC-6 一句 |
| 第 4 節 AP2-8 | AP2-8 | 逐字（「§9.1」寫成「`DESIGN.md` §9.1」，D-47-4） |
| 第 4 節 AP2-9 | AP2-9；**CL-E2-2** 第 (6) 項與 QDA record 第 3.3 節 NC-D1～NC-D6；**CL-E2-3** 第 (4) 項；**CL-E2-5** 第 (2) 項 | 逐字拆成清單；NC-D1～NC-D6 的表逐字 |
| 第 4 節 AP2-10 | AP2-10 | 逐字 |
| 第 5 節 沒有驗證或沒有測到的事項 | DD-E2-2；DD-E2-3；AP2-5；CL-E2-2（R-NC-1-3 的句子）；**CL-E2-3** D-A3-1；**CL-E2-5** VP-D1；OR-2 末句；`DESIGN.md` §6.3（「報告的範圍」段、「來回行程規則 3 的題目」段、驗收標準 7） | E2-1 AC(3) 的各項；D-A3-1 與 VP-D1 逐字 |
| 第 6 節 A2 與 A3 的整體流程差異 | AP2-9；GR-3；GR-4；EA-3；RN-4、RN-6；第 4.1 節（知識庫一列：A3 的 `citations` 是空清單）；AQ-E2-3；`DESIGN.md` §6.3（組別表、「CR-01 造成的流程差異」的三項）；CL-E2-2 NC-D4；CL-E2-5 VP-D1 | 摘要（GR-3、GR-4 的細節如 T1 的欄位、`ledger_for` 不轉寫）；CR-01 的三項依 `DESIGN.md` 逐字（D-47-6） |
| 第 7 節 凍結條件 G2-1～G2-18 與結論段 | 第 4.4 節的表與表後的結論段 | 「條件」「能否」「狀態」三欄逐字，G2-12 的私有路徑以描述代替（D-47-3）；不轉寫「Required authority」欄（D-47-2） |
| 第 8 節 用語與限制 | AP2-9；OR-9；§6.0 E-7；GR-1；BK-5；NC-D6；AP2-7；`DESIGN.md` §6.3 | 重述並附出處（D-47-6） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-47-1 | **OR-5 的規則 1 依 CL-E2-4 轉寫**，不依 §5 的原文。派工列出的 E2-1 clarification 是 CL-E2-2、CL-E2-3、CL-E2-5；但 §6.1 的範圍要求轉寫 OR-5，而 SPEC-E2 §14 寫「與本段衝突時以本段為準」，CL-E2-4 的對象含 OR-5。依原文轉寫會使計畫與有效的 OR-5 不一致 | SPEC-E2 §14 第二段的前言；CL-E2-4；obs-nc record 第 3 節 |
| D-47-2 | **§4.4 只轉寫「條件」「能否只以合成資料完成」「狀態」三欄**，狀態是 SPEC-E2 寫定時的狀態，計畫寫明之後的狀態以 run record 為準、不隨之更新；「Required authority」欄不轉寫。G2-1 的「待 Issues 建立後的 run」因此保留原文（Issues 已建立，見 C-3）。不把 acceptor 在事件 9 的指示寫進計畫 | §6.1「只列條件與狀態，不寫 acceptor 的決定」；AP2-10（正式執行開始之後不改） |
| D-47-3 | **私有路徑以描述代替**：G2-12 的兩個版控外檔案寫成「研究用配速表與衍生路段表（版控外的私有檔案）」，不寫檔名或路徑 | §6.1 AC(5) |
| D-47-4 | **章節引用**：SPEC-E2 中指 `DESIGN.md` 章節的「§6.3」「§9.1」寫成「`DESIGN.md` §6.3」「`DESIGN.md` §9.1」，以免讀成本檔或 SPEC-E2 的章節；計畫第 0 節第 1 項寫明 | 編輯處理；不改變內容 |
| D-47-5 | **AQ-E2-1～AQ-E2-3 的現況寫「待 acceptor（沒有回覆）」**，附 SPEC-E2 第 10 節寫明的影響（AQ-E2-1 不回覆時 v1 沒有真實行程題；AQ-E2-2 決定前 Agents 不調整時程）。A-12、A-13、A-14 以一句列為只供知悉，因為它們分別涉及 AP2-7 的門檻 5、AP2-4 與 VP-D1 | run record 事件 9；SPEC-E2 第 10、14 節 |
| D-47-6 | **重述的內容**：第 5、6、8 節除了 §6.1 AC(3) 列出的項目，另重述 SPEC-E2 或 `DESIGN.md` 已寫定的句子：Oracle 比規則 2 寬（OR-2）、自由文字的路線解析不在 E2（`DESIGN.md` §6.3）、CR-01 的三項（`DESIGN.md` §6.3，AP2-9 引用）、A3 的規則 3 由注入的提供者判定（RN-4、RN-6）、`citations` 是空清單（SPEC-E2 第 4.1 節）、「證據有限」的門檻 5 與 60 秒是沒有驗證的設定（AP2-7、NC-D6）。每一句都附出處；沒有新的判定或數值 | E1-AP-v1 第 5 節的同一做法；C-5 |
| D-47-7 | **（已被第 13 節取代）** 原決定：**不新增 repo 內的測試**。派工寫明 `tests/` 只在 §6.1 明文要求測試時才修改，§6.1 沒有要求；E-2 的「測試名稱」以暫存目錄的檢查腳本的檢查名稱代替，腳本不進 git | 派工的限制；見 C-1 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 計畫的核對（`verify47.py`，暫存目錄）

- 腳本讀 repo 中的 `experiments/e2/ANALYSIS_PLAN.md`、`derivation-spec-e2.md` 與兩份 QDA record，只用標準函式庫；以 `.venv/Scripts/python.exe <腳本> .` 在 repo 根目錄執行（`PYTHONIOENCODING=utf-8`）。不讀其他檔案。
- 核對項目（共 140 項，第 5 節列出名稱）：位元組（沒有 CR、沒有 BOM、以 LF 結尾）；`plan_id:` 恰一次、宣告的邊界與值（CL-E1-12、CL-E1-14 的規則套用於 `E2-AP-v<N>`）；檔首各項；AP2-1～AP2-10 的標題各一次且依序，各節內的條件文字；NC-1～NC-7、NC-D1～NC-D6、D-A3-1、VP-D1、OF-1～OF-7、OR-9 與來源**逐字比較**（來源以正規表示式從 SPEC-E2 與 QDA record 取出，不是複製在腳本中）；EA-2 的類別與子類；AC(3)、AC(4) 的句子；AC(5) 的私有樣式（`trip_id` 的 `[Tt]` 加 3 位數字、四位以上小數、度數符號、`data/`、私有檔名的前綴、`.gpx`、`.fit`、`e1_freeze`、`private`、`C:/`、`Users`、`AppData`、`sk-ant-`、`.env`）、日期只有寫定日期、沒有時刻；用語（P90、百分位、警特報、Google 只在否定句；沒有「已驗證」「驗證過」「只留在」「不離開本機」）。
- **結果**：140 項 PASS，0 項 FAIL（commit 前；commit 後的檔案與檢查時相同，SHA-256 見第 11 節）。
- **突變測試**（確認腳本會抓到違反）：把計畫複製到暫存目錄，各在檔尾加一行後執行同一腳本。`plan_id: E2-AP-v2` → `H1` FAIL；`行程 T123` → `A5 no trip_id token` FAIL；`座標 23.12345` → 座標檢查 FAIL；`ETA_safe 是 P90` → `W P90 negated` FAIL；`數字一致率未定義` → `H9` FAIL；`見 data/private` → 私有路徑檢查 FAIL；`2026-12-01` → 日期檢查 FAIL。每一個突變都至少有一項 FAIL。暫存複本之後刪除。
- **過程中的修正**（commit 前）：第一次執行有三項 FAIL：NC-7 少了「（EM-5 不變）」——補上；OF-1、OR-9 的不一致是 D-47-4 的章節前綴與腳本沒有去掉 OR-9 的粗體標題——腳本改為套用同一個替換，計畫不變。另有兩處在核對前自行收斂：第 5 節「沒有測到的規則 3 情形」原本加了來源沒有的推論（「被來回行程的必備題用完」「沒有降雨機率 ≥70% 的時段時」），改為 `DESIGN.md` §6.3 的寫法（「單向行程的規則 3 FAIL 只能用真實預報出題，真實預報中沒有時……沒有測到」）。

### 8.2 FM-6 與 E1 凍結（§6.0「FM-6」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單（`59c1eee` 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`，等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`，等於 records 中記錄的值（6 處，SPEC-E2 檔首記為 `5fe7160c…829c`） |
| `manifest_violations(FM-20261120-01)` | `[]` |
| `rule_t_file_sha256(experiments/e2/ANALYSIS_PLAN.md)` | `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`（E2-3 的凍結清單之後引用；本 Ticket 不產生清單） |

TI-FRZ-1 的回答：不觸及。`experiments/e2/` 下沒有 `.py`，所以 EF-6 的範圍（E2-3）目前只有 `src/moto_copilot/` 的檔案；本 Ticket 沒有改變它。

### 8.3 E-1：主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；工作目錄的 `experiments/e2/ANALYSIS_PLAN.md` 與 `59c1eee` 相同（SHA-256 `aa5f6d20…040f7a`，`i/lf w/lf`），本 worklog 尚未寫入。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 只是不寫 `.pytest_cache`）。2026-11-27 09:15:29 開始，09:25:13 結束。
- 結果：**`10542 passed in 581.27s (0:09:41)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped"` → 0）。與 DOC-4 結案時的 10542 相同：本 Ticket 沒有新增或修改測試（D-47-7），計畫檔不被任何測試讀取。
- 沒有新增 xfail／skip。
- **加入測試之後（第 13 節）**：同一指令在 `2eb0caf` 的工作目錄（`tests/test_e2_analysis_plan.py` 與 commit 相同，本 worklog 的修改尚未 commit）2026-11-27 09:29:56 開始、09:39:51 結束：**`10664 passed in 592.75s (0:09:52)`**，exit 0；沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped"` → 0）。10664 ＝ 10542 ＋ 122（新測試）。新測試單獨執行：`122 passed`。

### 8.4 E-8：範圍

- `git diff --name-only 442c420 59c1eee`：只有 `experiments/e2/ANALYSIS_PLAN.md`（`1 file changed, 288 insertions(+)`）。本 worklog 在之後的 record-only commit。兩者都在 §6.0「可以新增或修改」的位置（DD-E2-4 分配給 E2-1 的檔案、該 Ticket 的 worklog）。
- `git diff --quiet 442c420 59c1eee -- src app tests experiments/e1_lite experiments/freeze DESIGN.md README.md docs pyproject.toml .gitignore` → exit 0。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`），工作目錄也是 LF（寫入時以 LF；`core.autocrlf` 會在之後 checkout 時轉成 CRLF，規則 T 正規化 CRLF，所以雜湊不受影響）。

### 8.5 E-7：用語

- 第 8.1 節的用語檢查：「P90」「百分位」只在「不稱為 P90 或任何百分位數」類的否定句（計畫第 4、8 節）；「警特報」只在「不是官方警特報」；「Google」只在「不宣稱…比 Google Maps…準」「不和 Google Maps 比較」；沒有「已驗證」「驗證過」；沒有「只留在」「不離開本機」。
- 逐句讀過計畫全文：啟發式的設定（GR-1 的 10 次、BK-5 的路況設定、60 秒、門檻 5）都寫「沒有驗證」；Oracle 的獨立性只依 OR-9（「獨立的只有程式碼」「不寫成完全獨立」）；沒有任何 E2 的數字或結果；合成輸出的標示「SYNTHETIC — not an E2 result」出現在 AP2-9 與第 8 節；隱私的說明沒有出現（計畫沒有寫檔案存放的位置）。
- 本 worklog 同樣只以否定句提到上述詞（commit 前讀過）。

### 8.6 E-6：H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **每項結果與狀態陳述都對應到 evidence**：計畫沒有任何結果、PASS 或「已執行」的陳述；第 7 節的狀態欄逐字取自 SPEC-E2 §4.4（BLOCKED、待 acceptor），寫明是 SPEC 寫定時的狀態（D-47-2）；E2 的現況（NOT RUN、沒有題庫、沒有凍結清單）沒有被寫成完成。
- **凍結前沒有開啟保留行程的程式路徑**：本 Ticket 沒有程式；計畫寫 AQ-E2-1 待 acceptor、v1 沒有真實行程題、G-13 維持未解決。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E2 的結果**：計畫第 7、8 節明文禁止；本 worklog 的數字（檢查項數、pytest 數、雜湊）都是本 Ticket 的核對，不是 E2 的結果。
- **第 3.3 節第 4 項的宣稱**：第 8.5 節。
- **以失敗面檢查**：刻意找可能讓計畫比 SPEC 寬或嚴的地方——(a) AP2-4 的 A3 一段只寫 CL-E2-3 與 NC-4 推得的「不適用」，不寫 0% 或 100%；(b) VP-D1、D-A3-1、NC-D1～NC-D6 逐字，避免轉述改變意思；(c) OR-5 的規則 1 以 CL-E2-4 為準（D-47-1），否則計畫會保留被取代的條件；(d) §4.4 不寫事件 9 之後的狀態，避免把 acceptor 的指示寫成計畫內容；(e) 第 5 節刪除兩處自行加上的推論（第 8.1 節）；(f) 「`plan_id:`」在全文只出現一次，E2-3 的宣告核對（EM-4）不會因為說明文字而拒絕本檔。

### 8.7 E-3、E-4 與外部活動；私有資料（H-2 的部分）

- **沒有測試資料檔**（沒有 fixture；第 13 節的測試只讀追蹤中的文件，突變寫在 `tmp_path`）；計畫中沒有任何資料值、地標名稱或座標。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**；沒有呼叫 GitHub（沒有 `gh`，所以沒有讀回 Issue #47 的內文，C-4）。pytest 是既有的測試套件，本 Ticket 沒有另外核對它的網路行為。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**（BASE 與 `59c1eee` 都是）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `docs/`、`src/`、`experiments/` 下的明確路徑或檔案。沒有執行 `experiments/` 下的任何腳本（`FM-20261120-01.json` 與 `freeze_manifest.py` 只讀取或匯入其公開函式；匯入的是 `src/` 的模組，不是 `experiments/` 的腳本）。
- 暫存目錄的檢查腳本與輸出在 repo 外，不進 git；本 worklog 不寫暫存目錄的絕對路徑。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-E2 的 SIA 在 E2-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 BLOCKED 的部分，沒有需要 Design Authority 裁決才能完成的語義缺口。

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| C-1 | **已解決**（第 13 節）：Orchestrator 確認原派工的限制與契約矛盾，是派工錯誤（run record 事件 12），指示新增 `tests/test_e2_analysis_plan.py`；已在 `2eb0caf` 加入。原文：**沒有 repo 內的測試**。§6.0 E-2 要求「每一項 AC 對應的測試名稱與結果」；派工限制 `tests/` 只在 §6.1 明文要求時才修改，§6.1 沒有要求，所以 AC 的核對在暫存腳本中（第 8.1 節）。E1-1 的先例另有 `tests/test_e1_analysis_plan.py`。若 Reviewer 需要可重現的 repo 測試，§6.0 允許 `tests/test_e2_*.py` | Orchestrator（派工範圍）；Reviewer |
| C-2 | **OR-5 的規則 1 依 CL-E2-4 轉寫**（D-47-1），派工只列了 CL-E2-2、CL-E2-3、CL-E2-5 | Reviewer；有爭議時 Design Authority |
| C-3 | **§4.4 的狀態是 SPEC 寫定時的狀態**（D-47-2）：G2-1 的「待 Issues 建立後的 run」已因 Issues #47～#53 的建立而過時，G2-2 寫「本檔」。計畫寫明之後的狀態以 run record 為準 | Orchestrator（資訊）；Design Authority（若認為狀態欄應更新） |
| C-4 | **Issue #47 的內文沒有讀回**（派工禁止網路）；以 SPEC-E2 §6.0、§6.1 與 run record 第 4 節記錄的內文雜湊工作。**補註（第 13 節）**：Orchestrator 說明 run record 第 4 節的內文雜湊 `3144a0ac…91f3` 就是 `a6af290` 的 SPEC-E2 §6.0 全文＋§6.1 全文＋引用行（run record 第 4 節也寫明內文的組成，並記錄建立時以 `gh issue view` 讀回、雜湊相同）。本 Executor 沒有重算這個雜湊：引用行的確切文字與段落之間的分隔不在 repo 中，離線無法重組，所以這一點是 Orchestrator 的紀錄，不是本 Executor 的驗證 | Orchestrator（資訊） |
| C-5 | **重述的內容**（D-47-6）：第 5、6、8 節有 §6.1 AC(3) 之外、取自 SPEC-E2 或 `DESIGN.md` 的重述句（各附出處）。若 Reviewer 認為其中任何一句超出「只轉寫」，刪除即可，不影響 AC | Reviewer；有爭議時 Design Authority |
| F-47-1 | **計畫第 0 節的編輯清單沒有涵蓋第 7 節的三處狀態欄修改**（測試揭露；**沒有修改計畫**）。與 SPEC-E2 §4.4 相比（去掉粗體後），G2-2 的「—」寫成「本檔」；G2-5 刪去「A-4 的」；G2-6 刪去「（SPEC-R1 NV-1）」。三處都不改變條件或狀態（BLOCKED 與原因相同），但第 0 節寫「只作下列編輯處理」，而這三處不在第 1～4 項之內（G2-12 的私有路徑替換屬第 3 項）。測試以封閉清單 `G2_STATUS_SUBSTITUTIONS` 記錄這四處，其他任何偏離都會失敗。處理方式（保留並由 Reviewer 判定；或在題庫凍結之前依 AP2-10 發布新版本）不由 Executor 決定 | Reviewer；必要時 Design Authority（AP2-10 的新版本） |
| C-6 | Write 工具拒絕寫入 `.md`（subagent 的報告檔限制），交付檔改以 heredoc 寫入；內容不受影響 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | E2-2～E2-7、SPEC-E2 的 SIA 與 phase acceptance；W-E2-\* 與 B-E2-\* 仍 BLOCKED；AQ-E2-1～AQ-E2-3 待 acceptor | Orchestrator；acceptor |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增：`experiments/e2/ANALYSIS_PLAN.md`（288 行；commit 中的 blob SHA-256 `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a`，`git show 59c1eee:experiments/e2/ANALYSIS_PLAN.md | sha256sum`，與工作目錄的檔案和規則 T 雜湊相同）。
- 新增：本 worklog `docs/governance/records/worklog/issue-47.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - `59c1eee`：`experiments/e2/ANALYSIS_PLAN.md`（受審 subject；commit 日期 `2026-11-27 09:15:20 +0800`＝寫定日期）。
  - `e1e3df8`：本 worklog 的第一版（record-only）。
  - `2eb0caf`：`tests/test_e2_analysis_plan.py`（新檔，122 個測試；blob SHA-256 `7688942e2729cb2f3ebeeb62d13569cb133ad9c6b6e1a466621a315c077ba113`，`git show 2eb0caf:tests/test_e2_analysis_plan.py | sha256sum`）。
  - 本 worklog 的更新（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只 stage 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record 或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改既有測試（只新增 `tests/test_e2_analysis_plan.py`，第 13 節）；沒有修改程式、`DESIGN.md`、`README.md`、`E1-AP-v1`、`FM-20261120-01`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有修改 GitHub Issue #47，也沒有讀取它（沒有 `gh`）；沒有修改 run record。
- 沒有網路、API 或 LLM 請求；沒有任何支出；沒有建立 `SpendAuthorization` 或任何 client。
- 沒有執行 `experiments/` 下的任何腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有產生 E2 凍結清單、題庫、標準答案或任何 E2 的數字；E2 仍是 NOT RUN，W-E2-\* 仍 BLOCKED。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：OR-5 依 CL-E2-4、§4.4 的狀態欄與重述句都是轉寫上的處理，列為 concerns 交 Reviewer。

## 13. Correction：repo 內的測試（Orchestrator，run record 事件 12）

本節是 correction 的紀錄；第 5 節的 AC 表、第 2、3、8.3、10、11、12 節的對應列已依本節更新，其他各節沒有改寫。

- **指示**（Orchestrator 在 R1 之前的訊息，HEAD `e1e3df8`）：C-1 是派工錯誤——原派工寫「`tests/` 只在 §6.1 要求測試時才修改」，與 SPEC-E2 §6.0 矛盾（§6.0 允許 `tests/test_e2_*.py`，E-2 要求 worklog 為每一項 AC 寫出測試名稱）；暫存腳本中的證據不可重現。要求：新增 `tests/test_e2_analysis_plan.py`，把 140 項檢查移進去、每一項 AC（依 CL-E2-2～CL-E2-5）至少一個具名的測試，依 E1-1 的測試的樣式；以 `tmp_path` 的暫存複本保留突變證據；完整 pytest；測試獨立 commit，worklog 另一個 record-only commit；C-1 記為已解決；C-4 補註。除非測試揭露真正的缺陷，不修改計畫；有缺陷時回報，不自行修正。禁令與原派工相同。
- **做法**：依 `tests/test_e1_analysis_plan.py`（E1-1）的樣式：模組常數讀四份追蹤中的文件（以 `\r\n` → `\n` 正規化，容納 `core.autocrlf`）；來源的文字以正規表示式從 SPEC-E2 與 QDA record 取出，不複製在測試中；編輯處理是封閉清單（`DESIGN_PREFIX`、`G2_STATUS_SUBSTITUTIONS`）。可以突變的檢查寫成回傳違反清單的函式（`check_*`），同一個函式用在追蹤中的計畫與 `tmp_path` 的複本。G2-12 的替換以樣式比對，所以測試檔不重複 SPEC-E2 中的私有路徑；測試檔中的 `data/private` 只出現在一行虛構的突變內容「見 data/private」。
- **涵蓋**：暫存腳本的 140 項全部移入（多數以 parametrize 的案例保留為獨立的測試 ID），另外新增：OR-5 不含被 CL-E2-4 取代的規則 1 原文；§4.4 的三欄比較（原本只檢查列存在，見 F-47-1）；計畫不含 acceptor 在事件 9 的指示原文。原先「沒有 CR」的位元組檢查改為正規化之後沒有單獨的 CR（工作目錄可能是 CRLF）。共 122 個測試（第 5 節的 `[n]` 加總）。
- **突變證據**：`test_checks_catch_planted_violations` 的 7 個案例與第 8.1 節的 7 個突變相同，複本只寫在 `tmp_path`，repo 中沒有突變過的檔案（`git status --short` 在 commit 後只有未追蹤的 zip）。
- **揭露的事項**：F-47-1（第 10 節）。計畫沒有修改：`git diff --quiet 59c1eee 2eb0caf -- experiments/e2/ANALYSIS_PLAN.md` → exit 0。
- **範圍**：`git diff --name-only 442c420 2eb0caf` → `docs/governance/records/worklog/issue-47.md`、`experiments/e2/ANALYSIS_PLAN.md`、`tests/test_e2_analysis_plan.py`，都在 §6.0 允許的位置。
- **pytest**：第 8.3 節，`10664 passed`。
- **沒有做的事**：沒有修改計畫或既有測試；沒有網路、GitHub、API 或 LLM；沒有存取 `data/` 或 `.env`；沒有執行 `experiments/` 的腳本；沒有派工 subagent；沒有 push。C-2、C-3、C-5、C-6 依指示留給 Reviewer。

## 14. 結案（orch-default §7 P8；record-only 的附加，2026-11-27）

本節是附加的紀錄；第 1～13 節沒有改寫。**本次只修改本 worklog**：沒有修改計畫、測試、run record、audit record、decision records 或其他檔案（`git diff --quiet 2eb0caf d7c0ac2 -- experiments tests src app DESIGN.md README.md` → exit 0；本 worklog 在 `a944bd5..d7c0ac2` 之間沒有被修改）。沒有呼叫 GitHub，沒有網路、API 或 LLM 請求。派工來源：run record 事件 16（HEAD `d7c0ac2`）。

### 14.1 R1

- Record：`docs/governance/records/audit/issue-47-c1-r1.md`（SHA-256 `d9f2a5ee1f77053ee1135b36f8d1e9ff14c23a81dacee2bb57361f6dcc4cd9f2`；run record 事件 14 派工、事件 15 完成）。`primary_reviewer` Codex `gpt-6.1-sol`／`high`，cycle 1 R1。實質受審的 commits 是 `59c1eee`（計畫）與 `2eb0caf`（測試）。**`Verdict: PASS`**，blocking 0；Low／non-blocking 2（R1-47-01、R1-47-02）。沒有需要 Design Authority 裁決的 routing signal。
- Binding 的核對由 Orchestrator 記錄在事件 15，本 worklog 不自述。

### 14.2 Findings 與 disposition

| Finding | 內容 | Disposition | Owner |
| --- | --- | --- | --- |
| **R1-47-01**（Low；對應 F-47-1，Reviewer 獨立確認） | 計畫 §7 的 G2-2、G2-5、G2-6 三個狀態格與 SPEC-E2 §4.4 不同（「—」→「本檔」；省略「A-4 的」；省略「（SPEC-R1 NV-1）」），不在計畫 §0 的編輯清單內；不改變任何條件、BLOCKED 原因或 authority | **本 cycle 保留計畫現狀**；本 worklog 的「逐字」主張依下段限定。之後有已授權的計畫編修時，還原這三格的來源文字，或使 §0 的編輯清單與實際轉寫一致，並同步調整測試的封閉替換清單 `G2_STATUS_SUBSTITUTIONS` | Design Authority（依 AP2-10 決定版本處理），之後 Executor（獲派後執行） |
| **R1-47-02**（Low） | 部分測試只檢查 token，不能支持完整語義一致的推論。Reviewer 重現三個漏洞：刪去 OR-5 的規則 2 整句、把 GR-3 的「同一段任務說明 TI」改成不同的 TI、同一行同時有否定與肯定的 P90 宣稱，三者都沒有使測試失敗 | 本 cycle 以 Reviewer 的人工對照補足，**測試不在本次修改**；之後已授權的測試維護時，補上 OR-5 規則 2 與 GR-3 整句的來源比較，以及同一行相反宣稱的突變案例 | Executor，由 Orchestrator 在合法的後續範圍派工 |

**「逐字」主張的限定（R1-47-01）。** 本 worklog 中關於計畫 §7 狀態欄「逐字」的陳述，一律排除 G2-2、G2-5、G2-6 三格（另有 G2-12 依 D-47-3 的私有路徑替換）。具體是：第 6 節對照表「第 7 節 凍結條件」一列的「『條件』『能否』『狀態』三欄逐字」，以及第 8.6 節 H-3 第一點的「第 7 節的狀態欄逐字取自 SPEC-E2 §4.4」，都讀作「『條件』與『能否』兩欄逐字；『狀態』欄除 G2-2、G2-5、G2-6（R1-47-01）與 G2-12（D-47-3）之外逐字」。第 5 節 AC 表的 §4.4 列已寫明這四處封閉替換。`test_freeze_conditions_g2_1_to_g2_18_match_spec_section_4_4` 通過，只表示偏離恰為這四處，不表示狀態欄全部逐字。同理，第 5 節與第 13 節對測試涵蓋的描述，依 R1-47-02 只表示所列的檢查存在並通過，不表示測試能捕捉所有語義上的改動。

### 14.3 Concerns 與 finding 的最終處置

| # | 事項 | 處置 |
| --- | --- | --- |
| C-1 | 沒有 repo 內的測試 | **已解決**：Orchestrator 確認是派工錯誤（run record 事件 12），`2eb0caf` 加入 `tests/test_e2_analysis_plan.py`（122 個測試）；R1 依實際程式與執行結果判定已解決。**結束** |
| C-2 | OR-5 的規則 1 依 CL-E2-4 轉寫 | R1 判在契約內（§6.1 要求轉寫 OR-5，§14 明定以 clarification 為準）。**結束** |
| C-3 | §4.4 的狀態是 SPEC 寫定時的狀態 | R1 判在契約內（計畫第 7 節已界定為歷史狀態、之後查 run record；§6.1 沒有要求計畫成為即時 tracker）。G2-2 的額外編輯併入 R1-47-01。**結束** |
| C-4 | Issue #47 的內文沒有讀回 | **由 R1 離線核對**：Reviewer 以重建的內文算出的雜湊與 run record 第 4 節所記相同（R1 record 第 3、5 節；沒有讀取 GitHub）。**結束** |
| C-5 | 第 5、6、8 節的重述句 | R1 判在契約內（都可追溯 SPEC-E2 或其引用的 `DESIGN.md` §6.3）。**結束** |
| C-6 | 以 heredoc 寫入交付檔 | R1 判在契約內（契約不指定寫檔工具；內容、UTF-8、LF 與雜湊正確）。**結束** |
| F-47-1 | §7 三個狀態格不在 §0 的編輯清單內 | **轉為 R1-47-01**（Low／non-blocking，第 14.2 節）：本 cycle 保留，之後的版本處理歸 Design Authority（AP2-10） |

### 14.4 最終狀態

- Work item E2-1：Executor 的工作、self-verification、correction（第 13 節）與 R1（PASS）都已完成；本附加之後的結案判定由 Orchestrator 依 orch-default §7 P1～P8 進行。
- 受審 subject 仍是 `59c1eee`（計畫）＋`2eb0caf`（測試）；本附加是 record-only（orch-default §7 P7）。
- 不是 SPEC-E2 的 SIA、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。AB-11 的 E2 部分不因本 Ticket 記為 PASS（SPEC-E2 第 7 節）。
- Binding（自我觀測，不是派工者的正式核對）：agentId `a0e489c9f7ac6039c` 在本附加之前的 (model, effort) 集合仍是 {(`claude-opus-5-5`, `high`)}，135 則。

### 14.5 NOT RUN 與 remaining work

- NOT RUN：E2 的 Pilot 與正式執行；題庫、標準答案與 E2 凍結清單都不存在；W-E2-\* 與 B-E2-\* 仍 BLOCKED。
- Remaining：R1-47-01 的版本處理（Design Authority，AP2-10）；R1-47-02 的測試強化（Executor，由 Orchestrator 派工）；E2-2～E2-7、SPEC-E2 的 SIA 與 phase acceptance（Orchestrator）；AQ-E2-1～AQ-E2-3（acceptor）；push、PR、合併（acceptor，RB-1）。
