# Worklog — Issue #78（KB-2）：EXPLAIN 接上知識庫（`planner/`）— W-PLN-KB

| 欄位 | 內容 |
| --- | --- |
| Work item | KB-2（GitHub Issue #78），SPEC-KB v1 的 Ticket（§6.2），cycle 1；依賴 KB-1（#77，已結案） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-kb.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 329 是本次派工；同一 checkout 中 ING-1 的 Executor 與 Orchestrator 並行 commit，各自只 commit 自己的檔。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**、**H-3**、**H-2**（SPEC-KB §6.2 的標示；第 0 節逐項判定） |
| 狀態 | cycle 1：實作 `dd01eb0`；DA 裁決（Run 7 事件 335，`docs/governance/records/decisions/decision-20261203-issue78-qda.md`、`derivation-spec-kb.md` 第 16 節，`be24137`）之後的 targeted correction `e78db6b`（CL-KB-3 的四處既有測試修改）。新測試 89 passed；突變 25 個中 24 KILLED、1 個等價突變；修正後的完整 pytest **16351 passed in 967.67s (0:16:07)**（第 8.4 節）。R1（agy，`docs/governance/records/audit/issue-78-c1-r1.md`，`b699672`）**PASS**，0 blocking、0 non-blocking；C-3、C-4 判定在契約內。**P8 closure（cycle 1）：結案，待派工者在新的 worktree 執行完整 pytest**（第 14 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `a22c60b`；工作期間 ING-1 的 Executor 與 Orchestrator 在同一 checkout 加了 `50c62a2`、`6beefdb`、`439c087`、`1074393`、`aa2758e`（只動 ING-1 的檔與紀錄；`git diff --quiet a22c60b aa2758e -- src/moto_copilot/planner src/moto_copilot/kb experiments tests/test_planner_pln2.py tests/test_planner_pln5.py tests/test_integration_pln.py tests/test_plan_con1.py tests/test_planner_pln3.py` 成立）。實作 commit 的 parent 是 `aa2758e` |
| 受審 subject | 實作 commit **`dd01eb0`** 加 targeted correction **`e78db6b`**（第 11 節、第 13 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |
| 中斷 | 工作中途 context 壓縮一次（同一 agent 續接）；壓縮前後沒有遺失的寫入，續接後從撰寫測試檔開始 |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

開始時的判定；結案前以最終 diff 重新判定（第 8.6 節）。DA 已在 SPEC-KB §6.2 標示 H-4、H-3、H-2，依 §4 第 3 項不自行降級。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的對象沒有出現：新程式不讀環境變數、`.env` 或設定，不建立 client 或 `SpendAuthorization`；`LlmPlanner` 的 transport 由呼叫者給（不變）。測試以假的 `anthropic` 模組與拒絕 socket 連線的 fixture 證明沒有 client 與網路（`test_e4_the_guards_are_in_effect`）。本 work item 沒有 API 呼叫 |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示，判定 3.2 第 3 項） | 送給語言模型的內容多了 `kb_excerpts`：只送 `doc_id` 與 `excerpt`，不送 `title`、`locator`、`source`；payload 仍以 `outgoing_problem`／`serialized_problem`（LM-6）核對，摘要像路徑時不送出（`privacy_block`）。測試只有合成的代號、摘要、`https://example.invalid/…` 與以「示範」開頭的名稱 |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示，判定 3.3） | 出處只隨附加的說明（DD-KB-6 (5)）；Citation 可追溯到被檢索的條目（AB-10）；`EXPLAIN_KB_SYSTEM` 禁止寫出 `kb_excerpts` 以外的知識或出處（DD-KB-7）；測試結果是腳本化回覆下的程式行為，不是語言模型的行為，**AB-9 不因 KB-2 記為 PASS** |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示，判定 3.4） | 引用沒有送出的代號 → `invalid_output` → `not_generated`、`citations` 空（step 與 AS-4 兩處核對）；規則 5 拒絕 → `rejected`、`citations` 空；規則 5 本身不變（DD-KB-6 (6)） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-KB v1 → Issue #78。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show aa2758e:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（最後的變更 `01f3ea4`） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-KB v1，`docs/governance/records/decisions/derivation-spec-kb.md`（最後的變更 `1eeb07d`；工作期間沒有變更） | `3856a84d7458aa49eb927f077ae84bfd4ecaba932c727a0980291333acf495d3` |
| KB-1 的 DA 裁決 | `docs/governance/records/decisions/decision-20261203-issue77-qda.md`（`1eeb07d`）：CL-KB-1、CL-KB-2（KB-2 不加控制字元的過濾）、TI-77-1（`dict(KbExcerpt.citation)`） | `98fa329ab2bb5bba6e92c3d2ab8c63fb1b7ccc6e701b346a96afe86da88e7d0d` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #78：SPEC-KB §6.0＋§6.2。**本 Executor 沒有讀取 Issue**（派工禁止），以 SPEC-KB §6.0、§6.2 與 derivation 的原文工作 |

適用於 KB-2 的契約內容：SPEC-KB §5 的 **DD-KB-5**（檢索的關鍵字）、**DD-KB-6** (1)～(6)（EXPLAIN 的知識庫版本）、**DD-KB-7**（`EXPLAIN_KB_SYSTEM` 的 DA 文字）、DD-KB-1（`planner` 只匯入 `kb.store`）、DD-KB-2（`doc_id` 樣式、摘要不含數字）、DD-KB-9（用語）；§6.0 共通規則；§6.2 的範圍 (1)～(6)、檔、AC (1)～(8)、H-4／H-3／H-2；§9 SKB-AC3（沒有知識庫時位元相同）、SKB-AC5；§12、§15 的 CL-KB-1、CL-KB-2。上游程式（唯讀）：`kb/store.py`（`KnowledgeBase`、`KbExcerpt`、`search`、`_DOC_ID`）、`planner/llm/prompts.py`、`planner/llm/privacy.py`、`plan/schema.py`、`plan/tables.py`。

**派工的追加限制**：只建立或修改 `planner/kb_query.py`、`planner/llm/explain_kb.py`（新）、`planner/types.py`、`planner/llm/steps.py`、`planner/assemble.py`、`planner/run.py`、`tests/test_planner_kb.py`（新）、斷言 `citations` 恆為空的既有測試（只能改為「沒有知識庫時恆為空」）與本 worklog；兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`experiments/` 全部、FM-6 位元不變；E2 的指紋測試失敗時回報 BLOCKED、不改 E2 測試；只用合成資料與腳本化 transport；不連網、不呼叫 API 或 LLM、不寫 GitHub；不讀、不列出、不搜尋 `data/` 與 `.env`；以 `git commit --only` 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；契約有改變結果的歧義時回報 BLOCKED 與給 DA 的確切問題。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a6ce7080fa13917ca`（`agent-a6ce7080fa13917ca.meta.json`：`agentType` 是 `gov-executor`，description「Executor KB-2 (#78)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`（assistant 訊息的 `message.model` 與 `effort`），在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 240 則}，沒有其他組合（context 壓縮前後同一個 `.jsonl`）。是否等於事件 329 的 mapping 由派工者核對。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**：

- `src/moto_copilot/planner/kb_query.py`：`query_terms(candidate, route_summary, trip_type) -> frozenset[str]`（DD-KB-5）、`TRIP_TERMS`。只匯入 `collections.abc`、`types`、`plan.schema`（`PLAN_STATUSES`、`RULE_RESULTS`）、`plan.tables`（`REASON_CODES`）與 `planner.assemble` 的 `_fixed`、`_no_chain`、`_road_list`。
- `src/moto_copilot/planner/llm/explain_kb.py`：`EXPLAIN_KB_SYSTEM`、`EXPLAIN_KB_INPUT_SCHEMA`、`EXPLAIN_KB_OUTPUT_SCHEMA`（DD-KB-6 (3)、DD-KB-7）。只匯入 `copy`、`planner.llm._fixed` 與 `planner.llm.prompts`。
- `tests/test_planner_kb.py`（89 個測試，第 5 節）。

**修改**：

- `planner/types.py`：`ExplainInput.kb_excerpts`（預設 `()`，0～3 筆 `KbExcerpt`、`doc_id` 不重複，list 轉為 tuple，`repr` 不變）；`ExplainOutput.cited_doc_ids`（預設 `()`，`repr=False`，0～3 個不重複、符合 DD-KB-2 樣式的字串）；常數 `KB_EXCERPTS_MAX`、`CITED_DOC_IDS_MAX`。匯入 `kb.store` 的 `KbExcerpt` 與 `_DOC_ID`。
- `planner/llm/steps.py`：`explain_payload` 在有摘要時最後加 `kb_excerpts`（每筆只有 `doc_id`、`excerpt`）；`_outgoing` 依 payload 選擇 `EXPLAIN_KB_INPUT_SCHEMA` 並經 LM-6；`_run` 依此選擇 `EXPLAIN_KB_SYSTEM` 與 `EXPLAIN_KB_OUTPUT_SCHEMA`；`_output` 核對每個引用的代號都是送出的 `doc_id`；`StepFailure` 的 step 仍是 `explain`。`parse_reply` 與 `__all__` 不變。
- `planner/assemble.py`：`explain_input(..., *, kb_excerpts=())`；`_citations`（AS-4 再核對一次引用的代號，依 `kb_excerpts` 的順序取 `dict(x.citation)`）；`_ask_explain` 回傳說明與 Citations；`rule5_gate` 只在 `attached` 時填 `citations`；`evidence` 的說明句更新。
- `planner/run.py`：`PlanContext.knowledge: KnowledgeBase | None = None`（最後一個欄位，`_check_context` 核對型別）；有知識庫且有推薦方案時，在 AS-4 之前以 `query_terms` 檢索一次（`_call_fixed` 包住），結果傳入 `explain_input`。

**既有測試檔**：`dd01eb0` 沒有修改既有測試檔；DA 裁決之後，targeted correction `e78db6b` 只做 CL-KB-3 的四處修改（第 13 節）。

**沒有修改**：兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`experiments/`、FM-6、`kb/`、`validator/`、`plan/`、`app/`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`pyproject.toml`、run record、GitHub Issue。斷言 `citations` 恆為空的既有測試：在沒有知識庫的情境下全部仍然通過，**沒有需要改的**。

**排除**（§6.2 之外）：知識庫內容（L1）、詞彙表內容（L2）、UNDERSTAND／REPLAN 使用知識庫（DD-KB-8）、介面的出處顯示與正式入口的接線（SPEC-CONF）、實際執行（W-LIVE-2）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的相關節；`decision-20261117-high-risk-categories.md` 第 3～5 節；SPEC-KB 全文與 `decision-20261203-issue77-qda.md`；worklog `issue-77.md`（格式）。原始碼（唯讀）：`kb/store.py`、`planner/llm/prompts.py`、`planner/llm/privacy.py`、`plan/schema.py`、`plan/tables.py`；既有測試 `test_planner_pln5.py`、`test_planner_pln2.py`、`test_integration_pln.py`、`test_plan_con1.py`、`test_planner_pln3.py`、`test_e2_runner.py`（指紋與輔助函式）。
2. **修改前**以 repo 外的腳本（`<scratchpad>/kb2/test_ac1_baseline.py`）記錄 AC(1) 的基準（第 8.2 節）。
3. 實作（第 3 節），之後以同一腳本記錄修改後的值並逐位元比較。
4. 相關的既有測試檔（pln1～pln5、integration_pln、wx、kb_store、kb_vocabulary、con2）：**4 failed, 2702 passed**；四個失敗都是既有測試中的匯入允許清單與欄位清單（第 10 節 C-1）。
5. 撰寫 `tests/test_planner_kb.py`；第一次執行的三個失敗都是測試本身（`NO_SOURCE` 是 `R4_NO_SOURCE` 的子字串、`EXPLAIN_SYSTEM` 的「- 」規則是 17 條、`EXPLAIN_NEGATIVE_RULES` 是規則的開頭而不是整行），修正後 89 passed。
6. Self-verification（第 8 節）：突變、完整 pytest、`moto_copilot.contracts`、範圍與凍結檔、私有資料閘門。
7. 本機 commit（實作與測試）`dd01eb0`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。K＝`tests/test_planner_kb.py`（89 個測試）。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | `kb_excerpts` 空時 payload 的 JSON 文字與系統提示和修改前相同 | K `test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2[3]`（pln5 的三個合成案例：鍵等於 LM-9 的 12 個鍵、`json.dumps` 的 SHA-256 等於修改前量得的值、`LlmPlanner` 送出的系統提示是 `EXPLAIN_SYSTEM`、文字等於該 payload、`EXPLAIN_SYSTEM` 的 SHA-256 等於修改前）；K `test_ac1_the_lm9_schemas_are_unchanged`；K `test_ac1_with_no_excerpt_a_reply_with_cited_doc_ids_is_invalid_output_as_before`；修改前後的逐位元比較見第 8.2 節 | PASS |
| (1) | 不給 `knowledge` 時 PlanResult 與現在相同 | K `test_ac1_no_knowledge_none_and_a_knowledge_base_with_no_hit_give_the_same_run[2]`（直接流程與澄清流程：不給、`None`、沒有命中的知識庫三者的 PlanResult 與送出的每一則文字都相同，`citations` 是 `[]`）；K `test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none`；修改前後 PlanResult 的 SHA-256 相同（第 8.2 節） | PASS |
| (1) | 完整 pytest（含 E2、示範入口）通過 | 第 8.4 節（`e78db6b` 之後：16351 passed in 967.67s (0:16:07)；`dd01eb0` 時的 4 failed 由 CL-KB-3 的四處修改解決） | PASS |
| (2) | 合成知識庫、腳本化 transport 經 `start_plan` 到 `plan`：payload 含檢索到的 `kb_excerpts`；`cited_doc_ids` 的 Citation 出現在 `explanation.citations`；通過 `validate_plan_response` | K `test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations[2]`（直接與澄清流程；送出 2 次呼叫（RN-3）；系統提示是 `EXPLAIN_KB_SYSTEM`；`kb_excerpts` 等於 `search(KB, query_terms(...))` 的結果與順序；回覆以相反順序引用兩筆，`citations` 依摘要的順序、是一般 `dict`、可追溯到條目與 `https://example.invalid/…`；`rule5_log` 是 template／planner／final_output 都 PASS）；K `test_ac2_a_reply_that_cites_nothing_is_attached_with_no_citation`；K `test_ac2_the_explain_kb_payload_is_built_and_checked_in_the_order_given`；每一次 `run_plan` 都核對 `validate_plan_response == []` 與每則送出文字的 LM-6 | PASS |
| (2) H-2 | 送出的只有代號與摘要；LM-6 仍適用 | K `test_ac2_h2_only_the_code_and_the_excerpt_of_an_entry_are_sent`（`title`、網址、發布者、`locator` 都不在送出的文字與系統提示中）；K `test_ac2_h2_lm6_still_checks_the_excerpts_and_nothing_is_sent`（摘要含路徑 → 不呼叫 EXPLAIN、`not_generated`、`citations` 空；直接呼叫 → `StepFailure("explain", "privacy_block")`、沒有送出） | PASS |
| (3) | 引用不在 `kb_excerpts` 的代號 → `not_generated`、`citations` 空 | K `test_ac3_a_reply_citing_a_code_that_was_not_sent_is_not_generated[11]`（在知識庫但沒送出、不在知識庫、一筆送出一筆沒有、重複、四筆、數字、小寫、尾端換行、尾端空白、空字串、非字串；`planner_text` 是 `None`、`rule5_log` 沒有 planner 列）；K `test_ac3_a_reply_that_does_not_fit_the_kb_output_schema_is_not_generated[3]`；K `test_ac3_the_step_itself_gives_invalid_output_for_a_code_that_was_not_sent`（`StepFailure("explain", "invalid_output")`）；K `test_ac3_as4_checks_the_cited_codes_of_any_planner[6]`（不經 `LlmPlanner` 的 Planner 回傳引用沒有給的代號：有知識庫、沒有知識庫、沒有命中都是 `not_generated`）；K `test_ac3_as4_refuses_cited_codes_changed_after_the_output_was_built` | PASS |
| (4) | 規則 5 拒絕 Planner 的說明 → `rejected`、`citations` 空 | K `test_ac4_a_planner_text_refused_by_rule_5_is_rejected_with_no_citation[2]`（含不可追溯的「23:59」，有效引用與不引用兩例；`rule5_log` 的 planner 列 FAIL；「23:59」不在 explanation 中） | PASS |
| (5) | `query_terms` 每一類關鍵字各一例 | K `test_ac5_each_kind_of_term`（(1) `rule_<n>_<result>`、(2) reason code、(3) `status_*` 三種、(4) `trip_round`／`trip_one_way`、(5) 道路名稱）；K `test_ac5_the_road_names_are_the_explain_road_names_of_cl_pln_4[6]`（等於 `assemble._road_list`：去空白、去重複、有不可用的名稱時整份不用）；K `test_ac5_in_the_integration_the_road_terms_are_the_road_names_sent`（等於送出的 `road_names`）；K `test_ac5_deterministic` | PASS |
| (5) | 不含數值、時間或行程描述（合成字串搜尋） | K `test_ac5_no_value_time_coordinate_or_trip_description_text_is_a_term`（整合流程的候選與路線摘要中的每個值、輸入的行程描述文字都不是關鍵字；每個關鍵字都屬於五類之一；在出發時間、方案代號、ETA、路線名稱、距離放入標記字串 `SECRET-KB2-24.1234, 120.5678`，關鍵字中沒有）；K `test_ac5_a_candidate_that_does_not_fit_is_refused_with_a_fixed_message[14]`（固定訊息、不含值、不連鎖例外） | PASS |
| (6) | `EXPLAIN_KB_SYSTEM` 逐字包含 `EXPLAIN_SYSTEM` 的每一條「- 」規則與 DD-KB-7 的附加規則 | K `test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word`（17 條都是 `EXPLAIN_KB_SYSTEM` 的一整行；開頭依序是 `_ROLE`、`_COMMON_RULES`、EXPLAIN 規則區塊；pln5 的共通與 EXPLAIN 要素都在）；K `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`（新增的行恰為 DD-KB-7 原文的五句，串接等於原文）；K `test_ac6_the_output_schema_text_is_attached_once_at_the_end`；K `test_ac6_the_schemas_of_dd_kb_6_3`；K `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` | PASS |
| (6) | 兩個 `prompts.py` 的位元不變 | K `test_ac6_the_frozen_llm_files_are_unchanged[5]`（兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py` 的 SHA-256 等於 `a22c60b` 的值）；第 8.5 節的 `git diff` | PASS |
| (7) | `kb_query.py`、`explain_kb.py` 不匯入 LLM client、HTTP 或 `logging`；`validator` 不匯入 `planner` | K `test_ac7_kb_query_imports_only_plan_and_the_assembly_by_ast`、`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast`（匯入恰為列出的名稱，沒有 `open`、`print`、`environ` 等）；K `test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging[2]`（`python -I` 載入的模組中沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http`、`socket`、`ssl`、`logging`、`experiments`；`kb_query` 不載入 `planner.llm`；兩者都不載入 `kb.vocabulary`）；K `test_ac7_validator_still_does_not_import_planner`（AST 與 `python -I`）；K `test_ac7_dd_kb_1_the_planner_imports_only_kb_store` | PASS |
| (8) | 突變至少涵蓋：未核對 `cited_doc_ids`、`rejected` 時仍填出處、空的 `kb_excerpts` 時仍送新提示 | 第 8.3 節（M01、M03、M04、M05） | PASS（24／25 KILLED，M21 等價） |
| — | 型別、`repr`、API、換行、用語 | K `test_explain_input_kb_excerpts_default_bounds_and_types`、`test_explain_output_cited_doc_ids`、`test_plan_context_knowledge_must_be_a_knowledge_base_or_none`、`test_the_step_api_is_unchanged`、`test_explain_input_accepts_the_search_results_through_the_assembly`、`test_e7_wording_of_the_new_modules[2]`、`test_lf_line_endings[3]`、`test_e4_the_guards_are_in_effect` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `planner.kb_query.query_terms(candidate, route_summary, trip_type) -> frozenset[str]` | DD-KB-5。`candidate` 的 `rule_results` 必須恰為規則 1～4 各一次、`result` 屬於 `RULE_RESULTS`、`reason_code` 屬於 `REASON_CODES` 且其規則與結果相符；`plan_status` 屬於 `PLAN_STATUSES`；`trip_type` 是 `one_way`／`round_trip`；`road_names` 是 list。任何不符 → 固定訊息的 `TypeError`／`ValueError`，不連鎖（`@_no_chain`）。道路名稱經 `assemble._road_list`（EXPLAIN 的同一份清單） |
| `planner.kb_query.TRIP_TERMS` | 唯讀：`round_trip` → `trip_round`、`one_way` → `trip_one_way` |
| `planner.llm.explain_kb.EXPLAIN_KB_SYSTEM` | `_ROLE`、`_COMMON_RULES`、EXPLAIN 規則區塊（逐字）＋ DD-KB-7 的五句（各為一條「- 」規則）、`EXPLAIN_KB_OUTPUT_SCHEMA` 的 schema 文字；由 `prompts.EXPLAIN_SYSTEM` 拆出，結構不符時匯入即失敗（固定訊息） |
| `EXPLAIN_KB_INPUT_SCHEMA` | `EXPLAIN_INPUT_SCHEMA` 的複本加 `kb_excerpts`（必填，1～3 筆 `{doc_id, excerpt}`，`doc_id` 符合 `^KB(-[A-Z]{2,12}){1,4}$`，`excerpt` 1～120 字元，不允許其他鍵） |
| `EXPLAIN_KB_OUTPUT_SCHEMA` | `{text, cited_doc_ids}`：`text` 與 LM-9 相同；`cited_doc_ids` 最多 3 個、不重複、同一樣式 |
| `ExplainInput.kb_excerpts`、`ExplainOutput.cited_doc_ids` | 第 3 節；既有的建立方式不變 |
| `PlanContext.knowledge` | 最後一個欄位，預設 `None`；不是 `KnowledgeBase`（精確型別）也不是 `None` → `TypeError("PlanContext.knowledge must be a KnowledgeBase or None")` |
| `assemble.explain_input(..., *, kb_excerpts=())` | 以關鍵字傳入；原樣、依順序放進 `ExplainInput` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | DD-KB-6 (6)「另規定不得寫出輸入沒有的數字」由 `EXPLAIN_SYSTEM` 既有的規則「- 不寫輸入沒有的數字，包括序號與次數。」承擔（逐字包含）；`kb_excerpts` 是輸入的一部分，所以沒有在 DD-KB-7 的 DA 文字之外加字 | DD-KB-7 規定了附加文字的全文；不在 DA 文字之外自行加規則（C-2） |
| D-2 | **兩處核對**引用的代號：step（`steps._output`，`invalid_output`）與 AS-4（`assemble._citations`，`not_generated`）。AS-4 的核對適用於任何 `PlannerSteps`，不只 `LlmPlanner`；讀不到、型別不符或數目不符都 fail closed | DD-KB-6 (4)「fail closed」；`PlannerSteps` 是可替換的介面（H-4） |
| D-3 | `kb_query` 從 `assemble` 匯入 `_road_list`，使關鍵字中的道路名稱就是 EXPLAIN 的 `road_names` 的同一份清單（CL-PLN-4 第 4 點的規則：有不可用的名稱時整份不用） | DD-KB-5 (5)「與 EXPLAIN 的 `road_names` 同一份清單」 |
| D-4 | 匯入其他模組的私有名稱：`types.py` 用 `kb.store._DOC_ID`（DD-KB-2 唯一的 `doc_id` 樣式）；`explain_kb.py` 用 `prompts._ROLE`、`_COMMON_RULES`、`_schema_text`、`_object`（DD-KB-7 規定由這些組成；`prompts.py` 不能修改，所以不能把它們改為公開名稱） | DD-KB-7；§6.0 的凍結 |
| D-5 | `cited_doc_ids` 的 JSON Schema 樣式 `$` 允許尾端換行；`ExplainOutput` 以 `fullmatch` 再核對，所以 `"KB-DEMO-STATUS\n"` 被拒絕（K `test_ac3_…[['KB-DEMO-STATUS\n']]`） | DD-KB-2 的樣式；H-4 |
| D-6 | Citation 的順序依 `kb_excerpts`（檢索的順序），不依回覆中 `cited_doc_ids` 的順序 | DD-KB-6 (5)「依 `kb_excerpts` 的順序」 |
| D-7 | 檢索只在有推薦方案（建立 AS-4 的 EXPLAIN 輸入）時進行一次；`search` 的例外以 `_call_fixed` 轉為固定訊息 | DD-KB-6 (2)「AS-4 之前」；DD-PLN-5 的錯誤邊界慣例 |
| D-8 | `KbExcerpt.citation` 以 `dict(...)` 轉為一般 dict 再寫入 PlanResult | TI-77-1；`plan.schema` 的 object 型別 |
| D-9 | 不加控制字元的過濾 | CL-KB-2 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`、`.env`、GPX、保留行程；沒有讀 GitHub Issue。搜尋都指定 `src/`、`tests/`、`docs/governance/` 等明確路徑。沒有執行 `experiments/` 下的任何腳本。測試中所有代號、標題、摘要、網址都是虛構的值（`KB-DEMO-…`、「示範…」、`https://example.invalid/…`）。

### 8.2 AC(1)：修改前後的逐位元比較

腳本 `<scratchpad>/kb2/test_ac1_baseline.py`（repo 之外），以 `KB2_AC1_OUT=<檔> PYTHONPATH=src .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --rootdir=. <腳本>` 執行。修改前（HEAD `a22c60b`、工作目錄乾淨）執行兩次（`ac1-before.json`、`ac1-before2.json`，兩者相同）；全部修改之後執行一次（`ac1-after.json`）。`cmp ac1-before.json ac1-after.json`：**相同**。

| 項目 | SHA-256（修改前＝修改後） |
| --- | --- |
| `EXPLAIN_SYSTEM` | `627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3` |
| `EXPLAIN_INPUT_SCHEMA`（`sort_keys`） | `c0dd3c522a13c73430efa4709cd60d3f104e7ab7c966fac909221ac0d556799a` |
| `EXPLAIN_OUTPUT_SCHEMA` | `15d32b247027db90db5cab299b1e6aec6b8c1c8cddcb0c136ef80c80139de756` |
| payload：pln5 預設案例 | `46560624362d3b857e35af395cbc91f3f72aaf482de944a82181b186ace31553` |
| payload：兩個「示範」道路名稱、沒有加油站 | `e4f8f381bd0eb997c99603bcaca33d33b3f060f839c033e0c9680404847cd37e` |
| payload：兩個清單都空 | `3307de6834922076df80772962f3b1a43fd17db393f4e0e01f8371e1f9e8990e` |
| PlanResult：澄清流程、說明附加 | `bd36315840d3b00611c5d2b4a54f2d7a8c9c38a981a6ac7a0b5466884cfe206c` |
| PlanResult：澄清流程、回覆不合格 | `a1ef3d4c1567435d875346fd7db64cf9e5c6986622ce9bc6dd030ee76f672b7c` |
| PlanResult：澄清流程、規則 5 拒絕 | `bc24e6b024705c65cd0f9efaf1e486aac742a2cf42ddb0a806222fed330596c2` |
| PlanResult：直接流程、說明附加 | `102fbc0c2c25c033bbcf64460830eb8538078727b92e408648e4486524866134` |

每個情境中，送出的 EXPLAIN 文字等於該 payload、系統提示等於 `EXPLAIN_SYSTEM`（修改前後相同）。三個 payload 的值與 `EXPLAIN_SYSTEM` 的值也固定在 K 的 AC(1) 測試中。

### 8.3 AC(8)：突變

腳本 `<scratchpad>/kb2/mutate.py`：把 `git ls-files` 列出的 `src/`、`tests/`、`docs/`、`app/`、`pyproject.toml`、`experiments/e2/prompts.py` 與三個新檔複製到 repo 之外的 `<scratchpad>/kb2/mutwork/`，在複本中逐一套用突變（每次重新複製）、執行 `tests/test_planner_kb.py`（`-x`，排除依賴 git 索引的 `test_lf_line_endings`），最後刪除複本；主 checkout 沒有被修改。判定：測試失敗為 KILLED、全部通過為 SURVIVED。基準（未突變）：**86 passed, 3 deselected**（`test_lf_line_endings[3]`）。結果 `<scratchpad>/kb2/mutations.json`。

| ID | 類別 | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- |
| M01 | AC(8)、H-4 | `steps._output` 不核對 `cited_doc_ids` 是否為送出的代號（派工指定） | KILLED（K `test_ac3_the_step_itself_gives_invalid_output_for_a_code_that_was_not_sent`） |
| M02 | H-4 | `assemble._citations` 不核對子集合與數目 | KILLED（K `test_ac3_as4_checks_the_cited_codes_of_any_planner[not given]`） |
| M03 | AC(8)、H-4 | 規則 5 拒絕時仍填 `citations`（派工指定） | KILLED（K `test_ac4_a_planner_text_refused_by_rule_5_is_rejected_with_no_citation[cited0]`） |
| M04 | AC(8)、AC(1) | 沒有摘要時 payload 仍加 `kb_excerpts`（空清單） | KILLED（K `test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2[default]`） |
| M05 | AC(8)、AC(1) | 沒有摘要時仍送 `EXPLAIN_KB_SYSTEM`（派工指定） | KILLED（K `test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2[default]`） |
| M06 | DD-KB-6 (2) | `run` 不檢索 | KILLED（K `test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations[False]`） |
| M07 | DD-KB-5 (4) | 檢索時固定用 `one_way` | KILLED（同上） |
| M08 | DD-KB-5 (3) | 沒有 `status_*` | KILLED（同上） |
| M09 | DD-KB-5 (4) | 沒有 `trip_*` | KILLED（同上） |
| M10 | DD-KB-5 (5) | 道路名稱不經 `_road_list` | KILLED（K `test_ac5_the_road_names_are_the_explain_road_names_of_cl_pln_4[…]`） |
| M11 | DD-KB-5 (1) | 沒有 `rule_<n>_<result>` | KILLED（K `test_ac2_start_plan_to_plan_…[False]`） |
| M12 | DD-KB-5 (2) | 沒有 reason code | KILLED（K `test_ac5_each_kind_of_term`） |
| M13 | H-4 | 不核對 reason code 與規則、結果相符 | KILLED（K `test_ac5_a_candidate_that_does_not_fit_is_refused_with_a_fixed_message[result and code disagree]`） |
| M14 | H-2 | `excerpt` 後面附上 `title` 送出 | KILLED（K `test_ac2_start_plan_to_plan_…[False]`） |
| M15 | DD-KB-6 (5) | Citations 依回覆的引用順序 | KILLED（K `test_ac2_start_plan_to_plan_…[False]`） |
| M16 | TI-77-1 | 不以 `dict(...)` 轉換 Citation | KILLED（K `test_ac2_start_plan_to_plan_…[False]`） |
| M17 | DD-KB-6 (2) | `kb_excerpts` 沒有 3 筆的上限 | KILLED（K `test_explain_input_kb_excerpts_default_bounds_and_types`） |
| M18 | DD-KB-6 (2) | `kb_excerpts` 允許重複的 `doc_id` | KILLED（同上） |
| M19 | DD-KB-6 (3) | `cited_doc_ids` 不核對 DD-KB-2 樣式 | KILLED（K `test_explain_output_cited_doc_ids`） |
| M20 | DD-KB-6 (3) | `cited_doc_ids` 允許重複 | KILLED（同上） |
| M21 | CL-PLN-14 | `cited_doc_ids` 欄位的 `repr=False` 拿掉 | **SURVIVED**（等價突變：`ExplainOutput` 有自己的 `__repr__`，只回傳 `ExplainOutput()`，欄位的 `repr` 旗標沒有作用；K `test_explain_output_cited_doc_ids` 斷言 `repr` 是 `ExplainOutput()`） |
| M22 | AC(6)、DD-KB-7 | 少一句 DD-KB-7 的規則 | KILLED（K `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`） |
| M23 | AC(6) | `EXPLAIN_KB_SYSTEM` 不含 EXPLAIN 的規則區塊 | KILLED（K `test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word`） |
| M24 | DD-KB-6 (3) | KB 的回覆以 LM-9 的輸出 schema 讀 | KILLED（K `test_ac2_start_plan_to_plan_…[False]`） |
| M25 | DD-KB-6 (1) | `PlanContext.knowledge` 不核對型別 | KILLED（K `test_plan_context_knowledge_must_be_a_knowledge_base_or_none`） |

**25 個突變：24 KILLED、1 SURVIVED（M21，等價突變）、0 未套用。** 派工要求的三類：未核對 `cited_doc_ids`（M01；AS-4 的另一處核對 M02）、`rejected` 時仍填出處（M03）、空的 `kb_excerpts` 時仍送新提示（M05；另 M04）都是 KILLED。第一次執行時複本缺少 `docs/`（`test_plan_con1` 在匯入時讀 SPEC），基準就在收集時失敗、沒有套用任何突變；補上 `docs/`、`app/` 後重跑（上表是重跑的結果）。`mutate.py` SHA-256 `719a793bdd74d058891d0798eceba22bfe00cce13bcda8f4d6d6a574664c671f`、`mutations.json` `5a1c589eb7de4cacc03fb531d308385e946996eb42c4c51e3ddf5ee1c4106b77`（不進 git）。

### 8.4 pytest 與 `moto_copilot.contracts`

- 新測試（主 checkout，commit 之前）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_planner_kb.py`：**89 passed in 21.06s**。
- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit 0。
- **修正後的完整 pytest**（targeted correction `e78db6b` 之後；取代下一項的結果，DA record 第 6 節）：主 checkout，開始時 HEAD `be24137`，結束時 HEAD `e78db6b`，Git Bash，repo 根目錄，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，16:25:40～16:41:51（+08:00）。結果：**16351 passed in 967.67s (0:16:07)**，exit 0；`FAILED`／`ERROR` 的行數是 0。CL-KB-3 的四個測試、`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`、三個負面測試（`test_e9_the_llm_import_checker_catches_what_it_must`、`test_e9_the_import_checker_catches_what_it_must`、`test_e9_the_pln6_import_checker_catches_what_it_must`）都在其中並通過。開始時工作樹的三個測試檔已是之後 `e78db6b` 的內容（commit 在執行期間進行，只含這三個檔），所以受測的內容就是 `e78db6b`；執行期間沒有其他 commit，並行的 ING-2 Executor 沒有造成任何失敗。輸出檔 `<scratchpad>/kb2/full2-pytest.txt`（SHA-256 `9b96928fbf8404eb130f18b2841ea837069105422aab5ec0c061781e26c8a099`，不進 git）。
- 修正前的完整 pytest（已被上一項取代）：（主 checkout，開始時 HEAD `aa2758e`、工作樹的程式與測試等於之後的 `dd01eb0`，Git Bash，repo 根目錄）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，16:04:59～16:20:44（+08:00）。結果：**4 failed, 16347 passed in 942.30s (0:15:42)**，exit 1。失敗的恰為第 10 節 C-1 的四個既有測試：`tests/test_integration_pln.py::test_e9_ast_the_new_modules_import_only_what_dd_pln_3_allows[run]`、`tests/test_planner_pln2.py::test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows[types.py]`、`tests/test_planner_pln5.py::test_ac3_lm7_the_usage_is_only_given_to_the_caller`、`tests/test_planner_pln5.py::test_e9_ast_llm_modules_import_only_what_lm_allows_and_ac9_no_log_no_file[steps.py]`；`ERROR` 的行數是 0；E2 的測試（含 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`）與示範入口的測試都通過。執行期間並行的 commit `dd01eb0`（本 Executor，內容就是受測的工作樹）、`497ac50`、`2f97203`（Orchestrator，只動 run record 與 `docs/handoff/`）沒有改動受測的程式與測試。輸出檔 `<scratchpad>/kb2/full-pytest.txt`（SHA-256 `436d0517fb10e3d92742d086499200a1afe44b1263bf9e25274dda822a49d32c`，不進 git）。

### 8.5 範圍、凍結檔與私有資料閘門

- `git diff --stat aa2758e dd01eb0`：

  ```text
   src/moto_copilot/planner/assemble.py       |  67 ++-
   src/moto_copilot/planner/kb_query.py       |  81 +++
   src/moto_copilot/planner/llm/explain_kb.py |  82 +++
   src/moto_copilot/planner/llm/steps.py      |  71 ++-
   src/moto_copilot/planner/run.py            |  27 +-
   src/moto_copilot/planner/types.py          |  31 +-
   tests/test_planner_kb.py                   | 826 +++++++++++++++++++++++++++++
   7 files changed, 1151 insertions(+), 34 deletions(-)
  ```

  `git diff --name-only aa2758e dd01eb0` 恰為上述七個檔；`git diff --name-only aa2758e dd01eb0 -- tests` 只有 `tests/test_planner_kb.py`（既有測試檔沒有改動）。`a22c60b`～`aa2758e` 之間的五個 commit 是 ING-1 的 Executor 與 Orchestrator 的，不是本 Executor 的變更。
- `git diff --quiet a22c60b dd01eb0 -- experiments src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/kb src/moto_copilot/plan src/moto_copilot/validator app DESIGN.md README.md prototype pyproject.toml docs/requirement docs/spec CLAUDE.md AGENTS.md .claude` 成立：兩個 `prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`experiments/`（含 `experiments/e2/`、`experiments/freeze/`）、FM-6 的檔都沒有改動。工作樹中五個凍結檔的 SHA-256 等於 `a22c60b` 的 blob：`planner/llm/prompts.py` `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`、`experiments/e2/prompts.py` `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`、`budget.py` `c147f4221f8fb2484322f738559937ddb055d93424c403bac6e77e6299200441`、`transport.py` `923fbbe87b5eac64c5b5a4cc80b9b9fb2b99b30d7693da9b079b21741f99d99f`、`privacy.py` `773cbd3e38afb755b9ddbbc48ba8c8e4849e7019d22be28817332d51d31cd9c8`（也固定在 K `test_ac6_the_frozen_llm_files_are_unchanged`）。
- E2 的指紋測試：派工所說「斷言 steps／types／assemble／run 指紋的 E2 測試」在完整 pytest 中沒有失敗（第 8.4 節的失敗清單只有 C-1 的四個，都不是 E2 測試）。
- 換行：`git ls-files --eol` 七個檔都是 `i/lf w/lf`。
- **私有資料閘門**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。

### 8.6 H-2、H-3、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）與最終判定

**H-4（fail closed）**
- 引用沒有送出的代號、回覆不合 KB 輸出 schema：step 回傳 `invalid_output`，PlanResult 是 `not_generated`、`planner_text` 是 `None`、`citations` 是 `[]`、規則 5 沒有對它檢查（AC(3) 的 20 個案例）。AS-4 對任何 Planner 再核對一次（D-2），突變 M01（拿掉 step 的核對）由 step 層的測試抓到、M02（拿掉 AS-4 的核對）由不經 `LlmPlanner` 的測試抓到。
- 規則 5 拒絕 → `rejected`、`citations` 空（M03）。規則 5 的程式沒有改動（`rule5_gate` 只改了 Citations 的來源）。
- 沒有知識庫或沒有命中時與修改前位元相同（第 8.2 節；M04、M05）。

**H-3（出處與宣稱）**
- Citation 只隨 `attached` 的說明出現，值是被檢索的條目的 `doc_id`、`title`、`locator`（一般 dict），可追溯到條目與出處網址（AB-10；K AC(2)）。
- `EXPLAIN_KB_SYSTEM` 逐字包含 DD-KB-7（不得寫出 `kb_excerpts` 以外的知識或出處、不得因摘要改寫狀態）與 LM-10 的三條否定規則；新模組沒有 E-7 禁用詞（`test_e7_wording_of_the_new_modules`）。
- 本 worklog 沒有 AB-9、E2 或任何實驗的 PASS 陳述：測試結果是腳本化回覆下的程式行為，**AB-9 不因 KB-2 記為 PASS**；W-LIVE-2（真實 API）NOT RUN。

**H-2（送給語言模型的內容）**
- 送出的只多 `kb_excerpts` 的 `doc_id` 與 `excerpt`；`title`、`locator`、發布者、網址都不送（K `test_ac2_h2_only_…`；突變 M14 被抓到）。
- 整個 payload 仍經 LM-6（`outgoing_problem`、`serialized_problem`）；摘要像路徑時不送出（K `test_ac2_h2_lm6_…`）。測試沒有真實座標或私有資料。

**最終判定**（以最終 diff）：H-1 不涉及；H-2、H-3、H-4 涉及（與開始時相同，沒有新的類別）。

### 8.7 私有資料、憑證與外部活動

沒有網路、API、LLM 或 GitHub 的呼叫；沒有建立 `anthropic` client 或 `SpendAuthorization`；沒有讀 `.env` 或環境變數中的金鑰；沒有執行 `experiments/` 下的腳本。突變與 pytest 的輸出只在 scratchpad（repo 之外）。

## 9. Audit status

本 work item 是 Formal 的 Ticket，涉及 H-2、H-3、H-4：**需要 independent audit（R1）**，由 Orchestrator 依 Bindings 第 3.7 節派工（subject 是 `dd01eb0`＋`e78db6b`；R1 另加的核對項目見 DA record 第 4 節）。本 worklog 的驗證是 self-verification，不是 audit。

**R1 結果**：PASS（`docs/governance/records/audit/issue-78-c1-r1.md`，commit `b699672`；第 14 節）。

## 10. Concerns、routing signals 與 remaining work

| ID | 內容 | Required authority |
| --- | --- | --- |
| C-1 | **已處置**（`docs/governance/records/decisions/decision-20261203-issue78-qda.md`，CL-KB-3）。原內容：四個既有測試（LM-7 的欄位清單、`steps.py`、PLN2、PLN6 的匯入允許清單）與 §6.2 規定的設計衝突，`dd01eb0` 時完整 pytest 4 failed。DA 判定衝突來自 derivation 漏列的檔，允許只做四處修改；已在 `e78db6b` 完成（第 13 節），修正後完整 pytest 0 failed | DA（已裁決） |
| C-2 | **已處置**（`docs/governance/records/decisions/decision-20261203-issue78-qda.md`，CL-KB-4）：D-1 的做法在契約內，DD-KB-6 (6) 由逐字包含的既有數字規則承擔，`EXPLAIN_KB_SYSTEM` 不另加句子；沒有修改 | DA（已裁決） |
| C-3 | **已處置**（R1 判定 within contract，不構成 finding；`issue-78-c1-r1.md` 第 5 節）。原內容：D-4：`types.py`、`explain_kb.py` 匯入其他模組的私有名稱（`kb.store._DOC_ID`；`prompts._ROLE`、`_COMMON_RULES`、`_schema_text`、`_object`）。這是凍結 `prompts.py` 下重用唯一定義的做法；`explain_kb` 在 `EXPLAIN_SYSTEM` 的結構改變時匯入即失敗 | R1（已判定） |
| C-4 | **已處置**（R1 判定 within contract，不構成 finding；`issue-78-c1-r1.md` 第 5 節）。原內容：突變的複本不是 git repo，所以排除 `test_lf_line_endings`（它在主 checkout 中通過） | R1（已判定） |

Remaining work：派工者在新的 worktree 執行完整 pytest（第 14.3 節）；本 Executor 沒有其他剩餘工作。

## 11. Artifacts、commit 與最終驗證

| 項目 | 值 |
| --- | --- |
| 實作 commit | `dd01eb0`（`dd01eb07a93454d221df6d70169b400688769178`，parent `aa2758e`）：`[Modify] – Connect EXPLAIN to the knowledge base (KB-2, #78)`；7 個檔，1151 行新增、34 行刪除；沒有 Co-Authored-By 或工具標記 |
| 換行 | `git ls-files --eol`：七個檔都是 `i/lf w/lf` |
| 本 worklog | 之後的 record-only commit（`docs/governance/records/worklog/issue-78.md`） |
| 不 stage | `docs/review/ui-delta-review-20261120.zip` |
| 不進 git 的 evidence | `<scratchpad>/kb2/`：`test_ac1_baseline.py`（`9dbc0e4587da74bb1048534652d0616eb768496f5c5eee796bf87e31dfc9b858`）、`ac1-before.json`、`ac1-before2.json`、`ac1-after.json`（三者相同，`c283c430a28098c8fa762723c2c148b434b5c5994d801961ccaf40e78c3ca211`）、`mutate.py`、`mutations.json`、`full-pytest.txt`、`full-start.txt`、`edit_run.py`（修改 `run.py` 用的替換腳本）、`commit_impl.sh`、`checks.sh`（`<scratchpad>` 是本 session 的 scratchpad 目錄，在 repo 之外） |

### 11.1 實作 commit 中各檔的 SHA-256（`git show dd01eb0:<path> | sha256sum`）

- `src/moto_copilot/planner/kb_query.py` `4fa5bde11a4d370e3dd3f4a8481c043a34d5a53a9d3cde393fe1c5a486183972`
- `src/moto_copilot/planner/llm/explain_kb.py` `d424e211b7afc949f1576125aac44b6c04ccc16a44437abe4660fe344755cc1b`
- `src/moto_copilot/planner/types.py` `ab231262a10f39b1261978decac15b5946d22c7efcf9507ab8dd8dcfec1118e1`
- `src/moto_copilot/planner/llm/steps.py` `5a79e120377682ed74ae2cea38c74478858e07043eb68b3f01520f4849705b0e`
- `src/moto_copilot/planner/assemble.py` `86f841a81d4c6e2ecfc74a0fa14c6f8ed25051e5e4f752254eaa928cea882b8d`
- `src/moto_copilot/planner/run.py` `651ee0f1459b4ba1afaff420493f02a0a110036a8f7f61cf43c993ca241f619f`
- `tests/test_planner_kb.py` `bdda620305e1439e983c2abc3518dc859c4231496e58046327f7edd7a4976b53`

## 12. 沒有做的事

- 既有測試檔只有 CL-KB-3 的四處修改（`e78db6b`）；沒有修改 `LLM_FILES`、`LLM_ALLOWED_OTHER`、兩個 `CL_PLN_11_FORBIDDEN`、`FORBIDDEN_STDLIB` 或三個負面測試；沒有修改 `dd01eb0` 的程式；
- 沒有寫知識庫或詞彙表的內容檔（L1、L2）；沒有接 UNDERSTAND／REPLAN（DD-KB-8）或介面（SPEC-CONF）。
- 沒有 push、PR、合併；沒有讀或寫 GitHub Issue；沒有修改 run record。

## 13. Targeted correction（cycle 1，R1 之前；DA 裁決 Run 7 事件 335）

依據：`docs/governance/records/decisions/decision-20261203-issue78-qda.md`（C-1 → CL-KB-3、C-2 → CL-KB-4）與 `derivation-spec-kb.md` 第 16 節（`be24137`），Orchestrator 的指示「make exactly these four edits and nothing else」。

### 13.1 四處修改（`e78db6b`，parent `be24137`）

| CL-KB-3 | 檔與位置 | 修改 |
| --- | --- | --- |
| (a) | `tests/test_planner_pln5.py` 第 660 行，`test_ac3_lm7_the_usage_is_only_given_to_the_caller` | `["text"]` → `["text", "cited_doc_ids"]` |
| (b) | 同檔第 1516～1518 行，`LLM_ALLOWED_PROJECT["steps.py"]` | 在 `"moto_copilot.planner.llm.transport"` 之後加 `"moto_copilot.planner.llm.explain_kb"`（因行長換一行，其他項目不變） |
| (c) | `tests/test_planner_pln2.py` 第 1581 行，`PLN2_ALLOWED_PROJECT` | 最後加 `"moto_copilot.kb.store"` |
| (d) | `tests/test_integration_pln.py` 第 1984～1985 行，`PLN6_ALLOWED_PROJECT` | 最後加 `"moto_copilot.kb.store"`、`"moto_copilot.planner.kb_query"` |

### 13.2 核對

- `git diff --stat dd01eb0 e78db6b -- src tests experiments`：只有三個測試檔，6 行新增、4 行刪除；`git diff -U0` 恰為上表的四個 hunk（第 1984、1581、660、1517 行）；diff 中沒有 `LLM_FILES`、`LLM_ALLOWED_OTHER`、`CL_PLN_11_FORBIDDEN`、`FORBIDDEN_STDLIB` 或負面測試的名稱。`src/` 沒有改動（`dd01eb0` 的程式不變），沒有動態匯入、`TYPE_CHECKING` 或函式內的匯入。
- 修正後先執行 `-k "lm7_the_usage or e9_"`（三個檔）：35 passed；之後完整 pytest：16351 passed in 967.67s (0:16:07)（第 8.4 節）。
- 換行：三個檔 `git ls-files --eol` 都是 `i/lf w/lf`。
- 三個檔在 `e78db6b` 的 SHA-256（`git show e78db6b:<path> | sha256sum`）：`tests/test_planner_pln5.py` `af5ab1e96900c8f1fbb610d7b2f6fa30e59b4354a178f14692e95571f61fa2a8`、`tests/test_planner_pln2.py` `abc15db9e908ce010baed401fa1939b75ec5f1d5a1fcda1be96e7996f3b90fbf`、`tests/test_integration_pln.py` `afd88d3f7e06844ee40fee906b35858971ec716757b67ed6388711c44b299b9b`。
- Commit：`e78db6b`（`e78db6b955c8be224ce70e944a927d3e02204122`）`[Modify] – Allow the KB-2 imports and field in the existing planner tests (#78, CL-KB-3)`，`git commit --only` 只含三個測試檔；沒有 Co-Authored-By 或工具標記；沒有 push。
- 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。

### 13.3 判定

AC(1)～(8) 都 PASS（第 5 節）。C-1、C-2 已處置；C-3（私有名稱的匯入）、C-4（突變複本排除 `test_lf_line_endings`）照 DA record 交 R1。CL-KB-3 的允許項以模組為單位，不構成對私有名稱用法的認可（DA record 第 1.1 節第 5 點）。

## 14. Closure（P8，cycle 1）

### 14.1 R1 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-78-c1-r1.md`（commit `b699672`；`git show b699672:<path> \| sha256sum` → `a08027ece939850278f010c99b9ef82c580aaa6942255e61c707c2d4a00132d6`） |
| Reviewer | `primary_reviewer`，agy `gemini-4-neon-medium`（Bindings O-7；session 層級的 binding 證據由派工者核對，記於 run record） |
| Subject | `a416df3`（BASE `aa2758e`）：實作 `dd01eb0`＋targeted correction `e78db6b`，`c40a845`、`a416df3` 只動本 worklog |
| Verdict | **PASS**；0 blocking、0 non-blocking |
| C-3、C-4 | 都判定 within contract，不構成 finding（該 record 第 5 節） |
| 備註 | R1 的目標 pytest 在 agy 的 sandbox 中有 18 個 `test_lf_line_endings[...]` 因 worktree 的 `.git` 指向 sandbox 外而 exit 128；其餘 960 個通過（該 record 第 2.2 節）。這是審查環境的限制，不是 subject 的失敗；主 checkout 的完整 pytest 全部通過（第 8.4 節） |

### 14.2 派工者的核對（dispatcher evidence，不是本 Executor 的驗證）

以下由 Orchestrator 核對並轉達，本 Executor 沒有重做，照錄：

- 凍結檔：`aa2758e..a416df3` 中，兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/` 都沒有改動（0 個檔）。
- `e78db6b` 只動三個測試檔，相對於 `dd01eb0` 的 diff 恰為 CL-KB-3 的 (a)～(d) 四處。
- 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` = 0。

### 14.3 最終狀態

- **Cycle 1 結案（P8）**：AC(1)～(8) PASS；C-1、C-2 由 DA 處置（CL-KB-3、CL-KB-4），C-3、C-4 由 R1 判定在契約內；沒有未解的 finding 或 concern。
- **待辦（派工者）**：在新的 worktree 對結案後的 commit 執行完整 pytest，作為最終的 full-suite evidence；結果由派工者記錄，不在本 worklog。
- Tracked items：沒有本 Ticket 新增的。L1（W-KB-CONTENT）、L2（W-KB-VOCAB）、SPEC-KB 的 SIA、W-LIVE-2 屬其他 work items（SPEC-KB 第 7～10 節）。**AB-9 不因 KB-2 記為 PASS。**
- 本 closure 只修改本 worklog；沒有 push、PR、合併；沒有修改 run record、ING-2 的檔或其他檔。
