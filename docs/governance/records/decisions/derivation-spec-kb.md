# Derivation record — SPEC-KB：最小領域知識庫、產品詞彙表檔與 EXPLAIN 的出處（G-KB、W-PLN-KB）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-kb`（v1，2026-12-03） |
| Spec | **SPEC-KB v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets KB-1、KB-2＋第 7 節的 Lightweight 項目＋第 9 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 323）；本 Spec 是 `derivation-oc1-remaining.md` 第 3 節順序中的第一項 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受） |
| 程式基線 | HEAD `4f27ef3`（`.py` 與程式基線 `d5f157b` 相同；`src/moto_copilot/kb/` 不存在） |
| Lane | **Formal**（KB-1、KB-2；第 3 節）；W-KB-CONTENT、W-KB-VOCAB 是 **Lightweight**（第 7 節） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義。**不修改** E2 第一階段凍結的檔（兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/` 全部）與 FM-6 的 16 個檔：EXPLAIN 的知識庫版本以新模組提供，沒有知識庫時送出的內容與現在位元相同。KB-1、KB-2 只用合成資料就能完成，**implementation-ready（Issue 建立後）**。知識庫與詞彙表的實際內容由 L1、L2 產生；L2 需要 acceptor 審核（Q-KB-1）。AB-9 的實際執行屬 W-LIVE-2，**AB-9 不因本 Spec 記為 PASS**。實作在 12/5 之後的部分以 Q-REM-1 (A) 為前提（`derivation-oc1-remaining.md` 第 5 節）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 AB-9：「最小領域知識庫（關鍵字檢索、附出處）與公路與地標詞彙表，且有實際整合：至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明。只有詞彙表或靜態知識庫檔案不算 PASS。範圍限於關鍵字檢索，不擴張為進階 RAG」；證據要求「可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」。
- OC-1 AB-2（FR1：詞彙表的公路與地標）、AB-10（NFR1：回答中的出處可追溯）、AB-13。
- `DESIGN.md` §7（知識庫的最小集合：氣象署預報與警特報說明、公路局行車資訊、騎乘安全資料、BMW 車系規格；關鍵字檢索、附出處；詞彙表人工整理並附出處，先 5–8 條）、§2.1 FR1、FR7（「回答附出處」）、§2.3 知識列（進階知識檢索是 Should）、§8 Algorithm 1 第 01、23 行（KB 是 UNDERSTAND 與 EXPLAIN 的輸入）、§9.1 `kb` 列（Must）。
- acceptor 的決定：D-5（詞彙表由 Agents 草擬、acceptor 逐項審核；座標由授權的網路查詢取得）、D-23（E2 的四條公開路線與地標）、D-19（委任）。

## 2. Spec 的內容（引用）

- SPEC-001 4.10（Explanation、Citation：`doc_id`、`title`、`locator`）、OQ-7、OQ-14（詞彙表不列為 Evidence，出處以 Citation 表示）。
- SPEC-PLN：PD-VOC、PD-PRO、CL-PLN-12、CL-PLN-13 (3)（`planner/profile.py`）；LM-2、LM-6、LM-9、LM-10、LM-11（`planner/llm/steps.py`、`prompts.py`）；AS-4（`assemble.rule5_gate`：模板先通過規則 5，Planner 的說明通過才附加，不重新產生）；R-34-KB-1（保留代號與名稱唯一）、NC-34-2（別名）。
- `plan/schema.py` 的 `CITATION`、`EXPLANATION`；`app/mtc_app/results.py` 已能顯示非空的 `citations`（RS-6）。
- SPEC-E2 的第一階段凍結（`decision-20261128-spec-e2-phase-acceptance.md` 第 4 節 R-S1、R-S9）；`experiments/e2/bank/E2-VOCAB-v1.json`（D-23 的詞彙，格式與 PD-VOC 相同）。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：詞彙表的座標與 `resolve_route`（SPEC-CONF 的 CONF-2）；正式入口與示範入口接上知識庫、介面的出處顯示調整（SPEC-CONF）；AB-9 的實際執行（W-LIVE-2）；知識庫的內容檔與詞彙表的內容檔本身（L1、L2）；UNDERSTAND、REPLAN 使用知識庫（見 DD-KB-8）。

## 3. Lane determination

**Formal。** 兩個 execution units 有依賴（KB-1 → KB-2）；建立其他工作將依賴的設計基線（知識庫格式、詞彙表檔格式、EXPLAIN 的知識庫輸入與輸出、`PlanContext` 的附加欄位；SPEC-CONF、W-LIVE-2 都依賴它）（Bindings 第 4 節；治理 §3.6-B、C）。L1、L2 是依本 Spec 的格式產生內容檔，契約清楚、一次完成，屬 Lightweight。

## 4. Boundary determination

1. **在 OC-1 boundary 內。** `kb` 是 `DESIGN.md` §9.1 的 Must 模組，AB-9 的既有內容；關鍵字檢索，不做向量檢索或其他進階 RAG（Should）。不新增 Must、不恢復 Scope Reduction。
2. **不改變 accepted 語義。** Citation 的欄位依 SPEC-001 4.10；規則 5 的關卡（AS-4）不變——Planner 的說明仍須通過規則 5 才附加；出處只隨附加的說明出現（DD-KB-6）。
3. **E2 的凍結。** 兩個 `prompts.py`、`budget.py`、`transport.py` 與 `experiments/e2/` 不修改；EXPLAIN 的知識庫版本放在新模組 `planner/llm/explain_kb.py`。KB-2 修改的 `planner/llm/steps.py`、`planner/types.py`、`planner/assemble.py`、`planner/run.py` 在 E2 的 EF-6 指紋中：**修改之後，在 HEAD 上執行 E2 凍結清單的核對會回報指紋不同；E2 的重現一律以凍結的 commit（第二階段 `73a6bfc`）為準**。這是 Q-REM-1 (A) 的範圍；沒有知識庫時，A3 送出的系統提示與內容位元相同（KB-2 AC(1)），E2 的已執行結果不受影響。SPEC-DOC v3 在文件中寫明。
4. **FM-6 不觸及**：本 Spec 不修改 `contracts/`、`ingest/`、`pace/`、`experiments/e1_lite/`。
5. **隱私（H-2）。** 知識庫與詞彙表只含公開資料；送給語言模型的知識庫內容只有條目代號與摘要（公開文字），仍經 LM-6 的送出前檢查。詞彙表檔不含座標（DD-KB-4）。
6. **能確立 boundary**，不需要 acceptor 先行決定。acceptor 的事項只在內容（Q-KB-1、Q-KB-3）與內容的網路取得（Q-KB-2）。

## 5. DA 決定（SPEC-KB 的一部分）

| ID | 決定 |
| --- | --- |
| DD-KB-1 | **模組與匯入。** 新增 `src/moto_copilot/kb/`：`__init__.py`（只有模組說明與空的 `__all__`，不匯入子模組）、`store.py`（知識庫）、`vocabulary.py`（詞彙表檔）。`kb.store` 只匯入標準函式庫；`kb.vocabulary` 只匯入標準函式庫與 `moto_copilot.planner.profile`。`planner` 只匯入 `kb.store`，不匯入 `kb.vocabulary`（避免循環）。`kb` 不開檔、不連網、不讀環境變數、不寫 log：呼叫者讀檔後傳入位元組（TI-57-3 的同一做法） |
| DD-KB-2 | **知識庫檔的格式**（嚴格 JSON、UTF-8、沒有重複的鍵）：`{"format": "moto-kb/1", "kb_version": "KB-v<N>", "entries": [entry, …]}`；`entry` ＝ `{"doc_id", "title", "locator", "source", "excerpt", "tags", "road_names"}`，鍵集合封閉。`doc_id` 符合 `^KB(-[A-Z]{2,12}){1,4}$`（**不含數字**，使代號不會被規則 5 當成數值）、不重複；`title` 1～60 字元、沒有控制字元；`locator` 是 `null` 或 1～200 字元（出處中的章節或網址）；`source` ＝ `{"publisher", "url", "retrieved"}`（`url` 以 `https://` 開頭；`retrieved` 是 `YYYY-MM-DD`）；`excerpt` 1～120 字元、沒有控制字元、**不含任何數字字元**（Unicode 類別 `Nd`，含全形數字）；`tags` 是 0～12 個不重複的字串，各符合 `^[A-Za-z0-9_]{1,64}$`；`road_names` 是 0～8 個不重複的非空字串；`tags` 與 `road_names` 不能同時是空的。`entries` 1～60 筆，依檔案順序。任何不符就拒絕整份；版本是輸入位元組的 SHA-256 |
| DD-KB-3 | **關鍵字檢索。** `search(kb, terms, *, limit=3) -> tuple[KbExcerpt, …]`：`terms` 是字串的集合；條目的分數＝`tags` 與 `road_names` 中與 `terms` **完全相同**的字串數（不做斷詞、正規化或模糊比對）；分數 0 的條目不回傳；依分數由高到低、同分依檔案順序；最多 `limit` 筆（1～3）。確定性：同一輸入同一結果。`KbExcerpt` 是凍結的 dataclass：`doc_id`、`excerpt`、`citation`（`{"doc_id", "title", "locator"}`，SPEC-001 4.10 的 Citation） |
| DD-KB-4 | **詞彙表檔的格式**（嚴格 JSON、UTF-8）：`{"format": "moto-vocabulary/1", "vocabulary_version": "VOCAB-v<N>", "sources": [{"name", "url", "retrieved"}, …], "options": [option, …]}`；`option` 的鍵與值和 `E2-VOCAB-v1.json` 的 `options` 相同（`ref_id`、`kind`、`name`、`aliases`、`entries`），以 `planner.profile.PlaceVocabulary` 建立（PD-VOC、CL-PLN-12、CL-PLN-13 (3) 由它核對）；`sources` 1～10 筆，是人工整理的出處（`DESIGN.md` §7「附出處」）。**不含座標**：錨點的座標屬 SPEC-CONF 的 CONF-2，存放位置由它決定（D-21 的前例是 repo 外）。`load_vocabulary(raw: bytes) -> LoadedVocabulary(version, vocabulary_version, sources, vocabulary)`；版本是輸入位元組的 SHA-256 |
| DD-KB-5 | **檢索的關鍵字由主程式產生**（`planner/kb_query.py`，確定性，不經 LLM）：`query_terms(candidate, route_summary, trip_type) -> frozenset[str]`，含 (1) 每一條規則 1～4 的 `rule_<n>_<PASS\|FAIL\|UNKNOWN>`；(2) 每一條規則的 `reason_code`（`plan.tables` 的原樣代碼）；(3) `status_<plan_status>`；(4) `trip_round` 或 `trip_one_way`；(5) 路線摘要中可用的道路名稱（與 EXPLAIN 的 `road_names` 同一份清單，CL-PLN-4 第 4 點）。不含任何數值、時間、座標或行程描述的文字 |
| DD-KB-6 | **EXPLAIN 的知識庫版本**（Algorithm 1 第 23 行）。(1) `PlanContext` 在最後加一個有預設值的欄位 `knowledge: KnowledgeBase \| None = None`；`None` 時一切與現在相同。(2) 不是 `None` 時，`run` 在 AS-4 之前以 DD-KB-5 的關鍵字檢索，把結果（0～3 筆）放進 `ExplainInput` 的新欄位 `kb_excerpts`（有預設值 `()`）。(3) `kb_excerpts` 是空的時，`LlmPlanner.explain` 用現在的 `EXPLAIN_SYSTEM`、`EXPLAIN_INPUT_SCHEMA`、`EXPLAIN_OUTPUT_SCHEMA`，送出的 payload 與現在位元相同；不是空的時，用 `planner/llm/explain_kb.py` 的 `EXPLAIN_KB_SYSTEM`、`EXPLAIN_KB_INPUT_SCHEMA`（現有欄位加 `kb_excerpts: [{"doc_id", "excerpt"}]`）、`EXPLAIN_KB_OUTPUT_SCHEMA`（`{"text", "cited_doc_ids"}`；`cited_doc_ids` 是 0～3 個不重複、符合 DD-KB-2 樣式的字串）。失敗時 `StepFailure` 的 step 仍是 `explain`。(4) `cited_doc_ids` 中有不在 `kb_excerpts` 的代號，輸出不合格（LM-2 的 `invalid_output`），等同沒有產生說明（`not_generated`），fail closed。(5) **出處只隨附加的說明**：`planner_text_status` 是 `attached` 時，`explanation.citations` 是 `cited_doc_ids` 對應的 Citation，依 `kb_excerpts` 的順序；其他情況是空清單。(6) 規則 5 的關卡不變；`excerpt` 不含數字，`EXPLAIN_KB_SYSTEM` 另規定不得寫出輸入沒有的數字（含摘要中沒有的），所以知識庫不會成為不可追溯數值的來源 |
| DD-KB-7 | **`EXPLAIN_KB_SYSTEM` 的內容**（DA 文字，治理 §5.3 type 2）：由 `prompts.py` 的 `_ROLE`、`_COMMON_RULES` 與 EXPLAIN 規則清單組成，**EXPLAIN_SYSTEM 的每一條「- 」規則逐字包含**，另加：「kb_excerpts 是知識庫的摘要，每筆有 doc_id。說明中使用某筆摘要的內容時，把它的 doc_id 放進 cited_doc_ids；沒有使用就不放。只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。不得寫出 kb_excerpts 以外的知識或出處。text 中不寫 doc_id。」以及 `EXPLAIN_KB_OUTPUT_SCHEMA` 的 schema 文字。`prompts.py` 不修改 |
| DD-KB-8 | **UNDERSTAND、REPLAN 不接知識庫。** Algorithm 1 第 01 行的 KB 輸入由詞彙表承擔（`DESIGN.md` §7：詞彙表「放在知識庫」；`PlaceVocabulary` 已是 UNDERSTAND 的輸入），第 18 行沒有 KB。這是分階段實作的範圍選擇，不改變 Algorithm 1；文件依 SPEC-DOC v3 寫明 |
| DD-KB-9 | **用語與宣稱。** 知識庫條目是公開出處的摘要，不是本專題驗證過的事實；摘要不得把降雨機率的提醒寫成官方警特報、不得稱 `ETA_safe` 為百分位數、不得與 Google Maps 比較準確度。出處的頁面在 L1 取得的日期之後可能改變（NOT VERIFIED） |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

- Spec：SPEC-KB v1，`docs/governance/records/decisions/derivation-spec-kb.md`（commit <建立 Issue 時本檔所在的 commit>）；所屬 Outcome Contract：OC-1。只能新增或修改該 Ticket 表中列出的檔與該 Ticket 的 worklog。
- **不得修改**：`src/moto_copilot/planner/llm/prompts.py`、`experiments/e2/prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`planner/llm/privacy.py`、`experiments/`（全部）、FM-6 的 16 個檔（`contracts/`、`ingest/`、`pace/`、`experiments/e1_lite/` 下的 `.py`）、`validator/`、`plan/`、`app/`、既有測試檔（該 Ticket 表中明列者除外）、`DESIGN.md`、`README.md`、`docs/`（worklog 除外）、`prototype/`、`pyproject.toml`。
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`；要知道是否追蹤只用 `git ls-files` 的計數；`cd` 或 `git worktree add` 失敗就停止。測試只用合成資料：合成的條目代號、標題、摘要、網址（`https://example.invalid/…`）與地名（以「示範」開頭）。
- **網路與費用**：不連網、不呼叫 API 或 LLM、不讀環境變數、不建立 `SpendAuthorization` 或任何 Anthropic client。不執行 `experiments/` 下的腳本。
- 每一次搜尋都指定明確的路徑，不從 repo root 搜尋。
- 用語依 DD-KB-9 與 root `CLAUDE.md`。
- 完整的 pytest 通過；`tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過；worklog 列出 AC → 測試名稱。

### 6.1 KB-1 知識庫與詞彙表檔的讀取（`kb/`）— G-KB

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `kb/store.py`：`load_kb(raw: bytes) -> KnowledgeBase`（DD-KB-2；任何不符拒絕整份，訊息固定、不含值）；`KnowledgeBase`（凍結；`version`、`kb_version`、`entries`；`repr` 只有計數）；`search`（DD-KB-3）；`KbExcerpt`。(2) `kb/vocabulary.py`：`load_vocabulary`（DD-KB-4）。(3) `kb/__init__.py`（DD-KB-1） |
| 檔 | `src/moto_copilot/kb/__init__.py`、`kb/store.py`、`kb/vocabulary.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`（新） |
| AC | (1) 合格的合成知識庫讀入，`version` 是位元組的 SHA-256。(2) DD-KB-2 的每一條規則各有拒絕的案例（多出或缺少的鍵、重複的鍵、重複的 `doc_id`、`doc_id` 含數字、`excerpt` 含 ASCII 或全形數字、超長、控制字元、`tags` 與 `road_names` 都空、`url` 不是 `https://`、日期格式、非 UTF-8）；拒絕時不回傳部分結果。(3) 檢索：完全相同才算命中（相似字串、子字串、大小寫不同都不命中）；分數排序、同分依檔案順序；`limit` 的界限；沒有命中回傳空的 tuple；確定性。(4) 詞彙表：合格的合成檔讀入成 `PlaceVocabulary`；PD-VOC、CL-PLN-12、CL-PLN-13 (3) 的違反由 `PlaceVocabulary` 拒絕；鍵集合封閉；`sources` 的界限；任何座標鍵（`lat`、`lon` 等）被拒絕。(5) 匯入：`kb.store` 的匯入閉包只有標準函式庫；`kb.vocabulary` 只多 `moto_copilot.planner.profile` 的閉包；兩者都不含 LLM、HTTP、`logging`（AST 與 `python -I`）。(6) 錯誤訊息與 `repr` 不含輸入的值 |
| 依賴 | 無 |
| 高風險類別 | H-3（出處與宣稱，判定 3.3）、H-4（拒絕而不是猜測，判定 3.4） |

### 6.2 KB-2 EXPLAIN 接上知識庫（`planner/`）— W-PLN-KB

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `planner/kb_query.py`（新）：`query_terms`（DD-KB-5）。(2) `planner/types.py`：`ExplainInput` 加 `kb_excerpts: tuple[KbExcerpt, …] = ()`（0～3 筆、`doc_id` 不重複）；`ExplainOutput` 加 `cited_doc_ids: tuple[str, …] = ()`；既有的建立方式不變。(3) `planner/llm/explain_kb.py`（新）：DD-KB-6 (3) 的三個常數與 DD-KB-7。(4) `planner/llm/steps.py`：`explain_payload` 在 `kb_excerpts` 是空的時輸出與現在相同的 dict；不是空的時另加 `kb_excerpts`，以 `EXPLAIN_KB_INPUT_SCHEMA` 核對並經 LM-6；`LlmPlanner.explain` 依 DD-KB-6 (3) 選擇系統提示與輸出 schema；DD-KB-6 (4) 的代號核對。(5) `planner/assemble.py`：`explain_input` 接受 `kb_excerpts`；`rule5_gate` 依 DD-KB-6 (5) 填 `citations`；`evidence` 的說明句更新。(6) `planner/run.py`：`PlanContext.knowledge`（DD-KB-6 (1)，核對型別）；有知識庫時檢索並傳入 |
| 檔 | `src/moto_copilot/planner/kb_query.py`、`planner/llm/explain_kb.py`（新）；`planner/types.py`、`planner/llm/steps.py`、`planner/assemble.py`、`planner/run.py`；`tests/test_planner_kb.py`（新）。既有測試中斷言 `citations` 恆為空清單的，可以改為「沒有知識庫時恆為空清單」，worklog 逐一列出 |
| AC | (1) **沒有知識庫時位元相同**：`kb_excerpts` 是空的時，`explain_payload` 的 JSON 文字、送出的系統提示與現在相同（以既有的合成案例比較修改前後的 `json.dumps` 與 `EXPLAIN_SYSTEM` 的 SHA-256）；`PlanContext` 不給 `knowledge` 時的 PlanResult 與現在相同；完整 pytest（含 E2、示範入口）通過。(2) 合成知識庫、腳本化 transport 經 `start_plan` 到 `plan` 的端到端：送出的 payload 含檢索到的 `kb_excerpts`；回覆的 `cited_doc_ids` 對應的 Citation 出現在 `explanation.citations`；PlanResult 通過 `validate_plan_response`。(3) 腳本化回覆引用不在 `kb_excerpts` 的代號 → `not_generated`、`citations` 空。(4) Planner 的說明被規則 5 拒絕 → `rejected`、`citations` 空。(5) `query_terms` 的每一類關鍵字各一例；不含數值、時間或行程描述（合成字串搜尋）。(6) `EXPLAIN_KB_SYSTEM` 包含 `EXPLAIN_SYSTEM` 的每一條「- 」規則（逐字）與 DD-KB-7 的附加規則；兩個 `prompts.py` 的位元不變。(7) `planner/kb_query.py`、`explain_kb.py` 不匯入 LLM client、HTTP 或 `logging`；`validator` 仍不匯入 `planner`。(8) 突變至少涵蓋：未核對 `cited_doc_ids`、`rejected` 時仍填出處、空的 `kb_excerpts` 時仍送新提示 |
| 依賴 | KB-1 結案 |
| 高風險類別 | H-4（不合格的出處 fail closed、規則 5 的關卡，判定 3.4）、H-3（判定 3.3）、H-2（送給語言模型的內容，判定 3.2） |

## 7. Lightweight 的內容 work items

| ID | 內容 | 網路 | 依賴 |
| --- | --- | --- | --- |
| **W-KB-CONTENT**（L1） | 依 DD-KB-2 寫 `src/moto_copilot/kb/content/kb-v1.json`（8～20 筆）：`DESIGN.md` §7 的最小集合——氣象署預報（降雨機率的意義、鄉鎮預報的時段）、民用暮光的定義、警特報與本專題自訂的高降雨機率提醒不同、公路局的山區道路與管制資訊、騎乘安全（山區、夜間、休息）、加油站營業時間與油量的一般知識；車款規格依 Q-KB-3。每一筆的 `excerpt` 必須能在取得的出處頁面中找到依據（worklog 逐筆記錄出處的段落與取得日期）；`tags` 只用 DD-KB-5 能產生的關鍵字（worklog 以 `query_terms` 的定義核對）。以 KB-1 的 `load_kb` 讀回；檔案進 git。原始網頁放在 repo 外，不進 git | Q-KB-2 | KB-1 結案 |
| **W-KB-VOCAB**（L2） | 依 DD-KB-4 寫 `src/moto_copilot/kb/content/vocabulary-v1.json`：D-23 已接受的地標與公路（`E2-VOCAB-v1.json` 的 options），加上 DA 依公開知識草擬的 2～5 條常見重機路線的公開公路與它們的入口地標（不含騎士的出發錨點或私人地點），合計 5～8 條公路；`sources` 寫明出處。**acceptor 逐項審核之前不得使用**（D-5）；審核結果記入 acceptor 決定紀錄。以 KB-1 的 `load_vocabulary` 讀回；檔案進 git。不查座標（屬 CONF-2） | 不需要（依公開知識草擬；若需要查證名稱，列入 Q-KB-2 的主機） | KB-1 結案；Q-KB-1 |

## 8. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-9 | 知識庫的格式、讀取、關鍵字檢索與出處（KB-1）；Planner 使用檢索結果產生附出處的說明的程式與合成的整合證據（KB-2）；內容（L1）。**不含**實際執行（W-LIVE-2）；**AB-9 不因本 Spec 記為 PASS** |
| AB-2 | 產品詞彙表檔的格式與讀取（KB-1）；內容（L2，acceptor 審核） |
| AB-10 | NFR1：說明中的出處可追溯到條目與出處網址；不合格的出處不輸出 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

## 9. Spec 層級的驗收

| 編號 | 條件 |
| --- | --- |
| SKB-AC1 | KB-1、KB-2 依 orch-default §7 結案；L1、L2 有 worklog（L2 有 acceptor 審核的紀錄） |
| SKB-AC2 | 整合：L1 的 `kb-v1.json` 與 L2 的 `vocabulary-v1.json` 能被 KB-1 讀入；以它們與合成的路線、腳本化 transport 走 `start_plan` → `plan`，至少一個情境的 `explanation.citations` 非空並通過 Schema |
| SKB-AC3 | E2 與 E1 的凍結：兩個 `prompts.py`、`budget.py`、`transport.py`、`experiments/e2/`、FM-6 不變；沒有知識庫時送出的內容位元相同（KB-2 AC(1)） |
| SKB-AC4 | 關鍵字檢索的範圍：只有完全相同的字串比對，沒有向量、嵌入或外部服務 |
| SKB-AC5 | 隱私與用語：知識庫與詞彙表只有公開內容、沒有座標；DD-KB-9；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0 |

已知不涵蓋、SIA 不得記為已涵蓋：AB-9 的實際執行；條目內容的正確性超出「出處頁面中有依據」的部分；出處頁面在取得之後的變化；UNDERSTAND、REPLAN 使用知識庫（DD-KB-8）；介面的出處顯示調整與正式入口的接線（SPEC-CONF）；知識庫深度是否符合老師的期待（OC-1 §5）。

## 10. 依賴、並行與時程

- **依賴**：KB-1（無）→ KB-2（KB-1）；KB-1 → L1（Q-KB-2）、L2（Q-KB-1）→ SPEC-KB 的 SIA（需要 L1、L2 完成，SKB-AC2）→ phase acceptance → SPEC-CONF 的 CONF-2。
- **並行**：KB-1、KB-2 與 SPEC-ING 的 Tickets 不修改同一批檔（ING 不改 `planner/`、`kb/`），可以並行；L1、L2 只寫 `kb/content/` 與 worklog，可以與 KB-2 並行。
- **時程**：KB-1 12/4～12/5；KB-2 12/5～12/6；L1 12/5；L2 草擬 12/4～12/5、acceptor 審核 12/5～12/6；SIA 與 phase acceptance 12/7（`derivation-oc1-remaining.md` 第 3.2 節）。L2 的審核晚於 12/7 時，SIA 延到審核之後，SPEC-CONF 的 CONF-2 隨之延後。

## 11. 給 acceptor 的問題

**Q-KB-1（詞彙表的審核；D-19 不適用：D-5 規定 acceptor 逐項審核，前例 D-23）**

> 產品詞彙表 v1 要包含哪些公路與地標？
> - (A) D-23 已接受的三條公路與六個地標，加上 DA 草擬的 2～5 條公開公路（L2 產出後送審，acceptor 逐項刪改）(Recommended)
> - (B) 只用 D-23 的三條公路與六個地標；FR1 的「先 5–8 條」未達，在文件中揭露
> - (C) acceptor 自己提供清單

**Q-KB-2（W-KB-CONTENT 的網路請求；D-19 適用，前例 D-27、D-28）**

> W-KB-CONTENT 要取得出處頁面以寫摘要與出處。
> - (A) Agent 取得公開說明頁各一次：最多 15 個 GET、不重試、通用 User-Agent、不送任何專案資料、座標或憑證；只連中央氣象署（`www.cwa.gov.tw`）、交通部公路局（`www.thb.gov.tw`）、台灣中油（`www.cpc.com.tw`）、政府資料開放平臺（`data.gov.tw`）的網站；原始網頁放在 repo 外 (Recommended)
> - (B) 不連網：只依已在 repo 中的出處（`README.md`、兩個 `ATTRIBUTION.md`、`experiments/cwa_probe/results/` 的摘要）寫條目，其餘主題不放
> - (C) 其他做法

**Q-KB-3（車款規格；`DESIGN.md` §7 列在最小集合中）**

> 知識庫的「BMW 車系規格（油箱、油耗）」要怎麼處理？
> - (A) 不放特定車款的規格；油箱與油耗以 Rider Profile 的值為準（W-LIVE-2 另問 Profile 的值），知識庫只放油量與續航的一般知識，文件揭露最小集合少了這一類 (Recommended)
> - (B) acceptor 提供車款名稱（只是車款，不是車牌或其他識別資訊），DA 依原廠的公開規格頁寫一筆條目（Q-KB-2 的主機加上原廠網站，1 個 GET）
>
> D-19 的適用：(A) 是揭露型的處理（前例 D-36），可以依 D-19 採用；(B) 需要 acceptor 提供的內容，不能由 D-19 代答。

## 12. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-KB-CONF | 正式入口與示範入口接上 `PlanContext.knowledge`；介面的出處顯示是否需要加上出處網址 | DA（SPEC-CONF） | SPEC-CONF |
| TI-KB-ANCHOR | 詞彙表錨點的座標與存放位置（Nominatim 的查詢需要 acceptor 的網路授權，D-21 的形式） | DA（SPEC-CONF CONF-2） | SPEC-CONF |
| TI-KB-E2-VERIFY | KB-2 之後在 HEAD 上執行 E2 凍結核對會回報 EF-6 指紋不同；E2 的重現以 `73a6bfc` 為準 | DA（SPEC-DOC v3 寫明） | SPEC-DOC v3 |
| TI-KB-DEPTH | 知識庫深度是否足夠（老師） | acceptor | OC-1 §5 |

## 13. 是否改變 accepted 語義；escalation

不改變（第 4 節第 2 項）：Citation 依 SPEC-001 4.10；規則 5 的關卡、Algorithm 1 第 22～25 行不變；DD-KB-8 是分階段實作的範圍選擇。**Escalation：沒有**（E-DA/D1：檢索的做法由 AB-9「範圍限於關鍵字檢索」決定，出處的處理由規則 5 的既有關卡與 fail-closed 原則決定；不修改凍結檔的做法由 R-S1 決定。E-DA/D2：本 DA 對這些問題沒有被推翻或爭議的先前決定）。

## 14. 受影響的 work items 與 evidence

- **Work items**：KB-1、KB-2（Issues 待 Orchestrator 建立，OC-1 §4.1、D-3）；W-KB-CONTENT、W-KB-VOCAB；SPEC-CONF（TI-KB-CONF、TI-KB-ANCHOR）；W-LIVE-2（AB-9 的實際執行）；SPEC-DOC v3（DD-KB-8、TI-KB-E2-VERIFY 的揭露）。
- **Evidence**：本 record 讀過的程式：`planner/profile.py`、`planner/run.py`（`PlanContext`、AS-4 的呼叫）、`planner/assemble.py`（`evidence`、`rule5_gate`、`_ask_explain`）、`planner/llm/steps.py`（`explain_payload`、`_outgoing_text`、`_run`、`_output`）、`planner/llm/prompts.py`（EXPLAIN 部分）、`planner/types.py`（`ExplainInput`、`ExplainOutput`）、`plan/schema.py`（CITATION、EXPLANATION）、`app/mtc_app/results.py`（citations 的顯示）、`experiments/e2/bank/E2-VOCAB-v1.json`；以 Grep 確認 `tests/` 中引用 `planner/llm/steps.py` 等路徑的只有合成的指紋 fixture。

Decision: SPEC-KB v1 derived — KB-1（`kb/store.py` 的知識庫格式、讀取與完全比對的關鍵字檢索；`kb/vocabulary.py` 的詞彙表檔，不含座標）、KB-2（主程式產生關鍵字、`PlanContext.knowledge`、EXPLAIN 的知識庫版本在新模組 `explain_kb.py`、`cited_doc_ids` 不在檢索結果中即 fail closed、出處只隨附加的說明）；沒有知識庫時送出的內容位元相同，兩個 `prompts.py`、E2 與 FM-6 不修改；W-KB-CONTENT、W-KB-VOCAB 是 Lightweight；Q-KB-1（acceptor 審核，D-19 不適用）、Q-KB-2（網路，D-19 適用，建議 A）、Q-KB-3（建議 A，D-19 可採用）；AB-9 不因本 Spec 記為 PASS；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。

## 15. Clarifications（2026-12-03）

以下是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義，SPEC-KB 的版本不變），由 Design Authority 依 KB-1（#77）worklog 的 concerns C-1、C-2 寫定；完整的裁決與對進行中工作的指示在 `docs/governance/records/decisions/decision-20261203-issue77-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-KB-1 | DD-KB-3；KB-1 AC(3) | 條目的分數是 `tags` 中等於某個 term 的元素數，加上 `road_names` 中等於某個 term 的元素數。同一個字串同時是 `tags` 與 `road_names` 的元素時，兩個清單各計一次（算 2）；兩個清單不先合併去重 |
| CL-KB-2 | DD-KB-2、DD-KB-4；KB-1；W-KB-CONTENT（L1）、W-KB-VOCAB（L2） | (1) 「沒有控制字元」的拒絕規則只適用於 DD-KB-2 寫明的 `title` 與 `excerpt`；`locator`、`source.publisher`、`source.url`、`road_names` 與 DD-KB-4 的 `sources[].name`、`sources[].url` 在載入時不核對控制字元，KB-1 與 KB-2 都不另加這條規則或過濾。(2) L1 的 worklog 記錄一次內容核對的結果：`kb-v1.json` 中每一個字串值（鍵名以外）都不含 Unicode 類別 `Cc` 的字元。L2 的 worklog 對 `vocabulary-v1.json` 的 `sources[].name`、`sources[].url` 記錄同樣的核對（options 的值由 `PlaceVocabulary` 核對）。核對不合格時改內容，不改載入器。(3) L1 的同一次核對另確認：沒有任何條目的 `tags` 與 `road_names` 含相同的字串 |

Decision: CL-KB-1（DD-KB-3 依清單元素計數，重疊算 2）與 CL-KB-2（控制字元的拒絕規則只在 `title`、`excerpt`；L1、L2 的 worklog 記錄內容核對）寫定；KB-1 不需要 targeted correction；不改變 accepted 語義；沒有 escalation。

## 16. Clarifications（2026-12-03，KB-2）

以下是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義，SPEC-KB 的版本不變），由 Design Authority 依 KB-2（#78）worklog 的 C-1、C-2 寫定；完整的裁決與對進行中工作的指示在 `docs/governance/records/decisions/decision-20261203-issue78-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-KB-3 | §6.0、§6.2 的「檔」；KB-2 AC(1) | KB-2 另外只能修改下列三個既有測試檔中的四處，每處只做所寫的增改，不刪除或改寫其他項目、斷言或測試：(a) `tests/test_planner_pln5.py` 的 `test_ac3_lm7_the_usage_is_only_given_to_the_caller`：`["text"]` 改為 `["text", "cited_doc_ids"]`；(b) 同檔的 `LLM_ALLOWED_PROJECT["steps.py"]`：加一項 `"moto_copilot.planner.llm.explain_kb"`；(c) `tests/test_planner_pln2.py` 的 `PLN2_ALLOWED_PROJECT`：加一項 `"moto_copilot.kb.store"`；(d) `tests/test_integration_pln.py` 的 `PLN6_ALLOWED_PROJECT`：加兩項 `"moto_copilot.kb.store"`、`"moto_copilot.planner.kb_query"`。`LLM_FILES`、`LLM_ALLOWED_OTHER`、兩個 `CL_PLN_11_FORBIDDEN`、`FORBIDDEN_STDLIB` 與三個「檢查器會抓到該抓的」負面測試不修改。不得以動態匯入、`TYPE_CHECKING` 或函式內的匯入避開這些檢查 |
| CL-KB-4 | DD-KB-6 (6)、DD-KB-7 | DD-KB-6 (6) 的「`EXPLAIN_KB_SYSTEM` 另規定不得寫出輸入沒有的數字」，由 DD-KB-7 逐字包含的 `EXPLAIN_SYSTEM` 規則「- 不寫輸入沒有的數字，包括序號與次數。」承擔（`kb_excerpts` 是輸入的一部分）。`EXPLAIN_KB_SYSTEM` 在 DD-KB-7 的文字之外不另加句子 |

Decision: CL-KB-3（KB-2 只能另外修改三個既有測試檔中的四處允許清單與欄位清單）與 CL-KB-4（DD-KB-6 (6) 由逐字包含的既有數字規則承擔）寫定；KB-2 做 targeted correction；不改變 accepted 語義；沒有 escalation。

## 17. Clarifications（2026-12-04，SKB-AC2）

以下是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義，SPEC-KB 的版本不變），由 Design Authority 依 Run 7 事件 388 的派工寫定；完整的裁決與理由在 `docs/governance/records/decisions/decision-20261204-spec-kb-skb-ac2.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-KB-5 | §6（新增 Ticket KB-3）；§9 SKB-AC2；§10 | **KB-3 SKB-AC2 的整合測試**（Formal，SPEC-KB 的第三張 Ticket；§6.0 全文適用，依 CL-KB-7 讀）。**範圍**：以一個情境實作 §9 SKB-AC2（依 CL-KB-6 讀）；只寫測試，不修改產品程式、內容檔或既有測試。**檔**：只新增 `tests/test_kb_integration.py`（UTF-8、無 BOM、LF）；可以**匯入**（不修改）`tests/test_integration_pln.py`、`tests/test_planner_pln3.py`、`tests/test_plan_con1.py`、`tests/test_planner_kb.py` 與它們匯入的測試輔助；缺少的輔助（例如接受 vocabulary-v1 代號的 resolver）寫在新檔內。**AC**：(1) **讀入**：以 `test_plan_con1.ROOT` 加 repo 相對路徑 `src/moto_copilot/kb/content/kb-v1.json`、`src/moto_copilot/kb/content/vocabulary-v1.json`，以 `Path.read_bytes()` 取得位元組，直接交給 KB-1 的 `load_kb`、`load_vocabulary`，不經複製、改寫或合成的替代；斷言 `KnowledgeBase.version` 與 `LoadedVocabulary.version` 各等於所讀位元組的 SHA-256、`kb_version` 是 `KB-v1`、條目 10 筆、`vocabulary_version` 是 `VOCAB-v1`、`sources` 8 筆、options 19 項。除了這兩個檔與 `tmp_path`，不開啟 repo 中的其他資料檔；不讀 `data/`、`.env` 或環境變數。(2) **情境**（一個，不經澄清問題）：`PlanContext` 以 `test_integration_pln.context` 建立，`vocabulary` 是 (1) 讀入的 `PlaceVocabulary`，`knowledge` 是 (1) 讀入的 `KnowledgeBase`，`planner` 是 `LlmPlanner(<腳本化 transport>)`，`resolve_route` 是新檔的 resolver；其他輸入（Profile、配速、TL-1～TL-4、`request_id`、`now`）沿用該檔的合成值。表單是 `test_integration_pln.form(...)`，`free_text` 只含所選三個 landmark 的名稱與固定的中文句子，不含數字（例：「從東勢區公所出發，經谷關到武嶺來回，整趟不休息。」）。腳本化 transport 恰好兩個回覆：UNDERSTAND（`trip_type` 為 `round_trip`；`origin`、`via`（一個）、`destination` 是 vocabulary-v1 中三個不同、`kind` 為 `landmark` 的代號，建議 LM-03、LM-04、LM-02，改用其他 landmark 時理由記入 worklog；`destination.entry_ref_id` 為 null；`break_requests` 空、`rest_policy` 為 `none`；其他欄位同 `test_integration_pln.plain_reply`）與 EXPLAIN（`{"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": ["KB-CWA-SUNTIME", "KB-CWA-POP"]}`）。resolver 斷言路線請求的 `origin`、`via`、`destination` 代號等於 UNDERSTAND 回覆的代號、`target_gpx_ref` 為 null、`data_mode` 為 `snapshot`，並以與 `test_integration_pln.Resolver` 相同的方式從 `test_integration_pln.store_route(tmp_path)` 取得合成路線。`start_plan` 回傳 `PlanOutcome`，`result_kind` 為 `plan`。(3) **檢索與送出**：transport 恰好被呼叫 2 次；第 2 次的系統提示是 `planner.llm.explain_kb.EXPLAIN_KB_SYSTEM`；其 payload 的 `kb_excerpts` 等於 `search(<kb>, query_terms(<推薦候選>, result["route"], "round_trip"))` 的 `[{"doc_id", "excerpt"}]`，而且該結果的代號依序**字面斷言**為 `["KB-CWA-POP", "KB-CWA-ALTITUDE", "KB-CWA-SUNTIME"]`（DA 依 `kb-v1.json` 的 `tags`、DD-KB-3 與 CL-KB-1 推得：規則 1～3 PASS、規則 4 UNKNOWN 的情境中這三筆各 2 分，`KB-CWA-UPDATE` 1 分被 `limit` 排除）；第 1 次（UNDERSTAND）payload 的 `vocabulary` 的 `ref_id` 集合等於 vocabulary-v1 的 19 個 option 代號；每一次送出的文字都通過 LM-6（`outgoing_problem`、`serialized_problem` 都沒有問題）、不含 kb-v1 任何條目的 `source.url`；`kb_excerpts` 每一項的鍵只有 `doc_id`、`excerpt`。(4) **出處**：`plan.validate_plan_response(result) == []`；`explanation.planner_text_status` 為 `attached`；`explanation.citations` 非空，等於 `KB-CWA-POP`、`KB-CWA-SUNTIME` 兩筆的 Citation（依 `kb_excerpts` 的順序，DD-KB-6 (5)），每一筆等於 kb-v1 同代號條目的 `{"doc_id", "title", "locator"}`、是 (3) 送出的 `kb_excerpts` 之一，且該條目的 `source.url` 以 `https://` 開頭；`rule5_log` 依序是 template PASS、planner PASS、final_output PASS。(5) **隔離**：新檔的 autouse fixture 使 socket 連線失敗，並以假的 `anthropic` 模組使 client 無法建立（同 `test_planner_kb.py` 的 `no_network_no_llm`），另有一個測試確認它生效；不建立 `SpendAuthorization`。(6) **突變**（在 repository 外的副本，只執行新檔）三個，都必須使新測試失敗：M1 副本的 `kb-v1.json` 每一筆 `tags` 改為 `["unused_tag"]`；M2 副本的 `vocabulary-v1.json` 中情境的 origin 代號改為不存在的代號（例：LM-03 → LM-93，其他不變）；M3 副本的 `planner/run.py` 的 `_plan` 不呼叫檢索（`excerpts` 恆為 `()`）。worklog 記錄每個突變的改動與使測試失敗的斷言。(7) **不修改**：`git diff --name-status <派工 HEAD>..<結案 subject>` 只有新檔與 worklog；`src/`（含 `kb/content/` 的兩個檔）、既有測試、`experiments/`、凍結檔都不變。(8) 完整 pytest 通過（含 `tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`），記錄執行者、subject 與輸出；worklog 列出 AC → 測試名稱，並記錄兩個內容檔在結案 subject 的 SHA-256。(9) **用語**：新檔的 docstring 與 worklog 寫明：回覆是腳本化的，結果只顯示程式怎麼處理這些回覆，不是語言模型的行為，不是 AB-9 的實際執行或 E2 的結果，AB-9 不因此記為 PASS；路線是合成的，幾何不是所寫地點之間的實際道路；知識庫條目是公開出處的摘要，不是本專題驗證過的事實（DD-KB-9）。**停止條件**：(3) 的字面結果與執行結果不同、三個 landmark 的任何組合都無法得到 `result_kind` 為 `plan`、或需要修改既有檔或內容檔才能寫成時，停止並回報 DA；不得改字面值、內容檔或產品程式去配合。**依賴**：KB-2、W-KB-CONTENT、W-KB-VOCAB 結案（都已滿足）。**高風險類別**：H-3（判定 3.3 第 3 項：驗收陳述的證據與其用語）；H-1、H-2、H-4 不涉及（理由見該 decision record 第 5 節）。**結案**：依 orch-default §7，與 KB-1、KB-2 相同（含 R1）；SIA 不取代 KB-3 的 R1，KB-3 的 R1 也不是 SIA |
| CL-KB-6 | §9 SKB-AC1、SKB-AC2；§10 | **SKB-AC1** 改為：KB-1～KB-3 依 orch-default §7 結案；L1、L2 有 worklog，L2 有 acceptor 審核的紀錄（D-50）。**SKB-AC2** 依下列讀，條件不放寬也不增加：(a)「以它們」＝`vocabulary-v1.json` 讀入的 `PlaceVocabulary` 是 `PlanContext.vocabulary`，`kb-v1.json` 讀入的 `KnowledgeBase` 是 `PlanContext.knowledge`，兩者都以 KB-1 的函式從 committed 檔的位元組讀入；(b)「合成的路線」＝合成的路線快照（Snapshot Mode、合成的道路名稱），resolver 核對路線請求的代號是 vocabulary-v1 的代號，幾何不必是所寫地點之間的實際道路；(c)「至少一個情境」＝`start_plan` 直接得到 `result_kind` 為 `plan` 的 `PlanOutcome`；(d)「`citations` 非空並通過 Schema」＝`plan.validate_plan_response` 沒有問題、`planner_text_status` 為 `attached`、`citations` 非空，且每一筆可追溯到 kb-v1 中被檢索的條目（同代號、同 `title` 與 `locator`、是送給 EXPLAIN 的 `kb_excerpts` 之一）與其出處網址。SKB-AC2 的證據是 KB-3 結案 subject 中的 `tests/test_kb_integration.py`；SIA 核對其整合涵蓋與本項的讀法，不另寫測試。**§10** 的順序改為：KB-3 → R1 → SPEC-KB 的 SIA → phase acceptance。AB-9 不因本項或 KB-3 記為 PASS |
| CL-KB-7 | §6.0 的「私有資料」項與「不得修改」項（只對 KB-3） | §6.0「測試只用合成資料：合成的條目代號、標題、摘要、網址（`https://example.invalid/…`）與地名（以「示範」開頭）」對 KB-3 讀為：除了 (i) committed 的 `kb-v1.json`、`vocabulary-v1.json` 兩個公開內容檔（原樣讀取，不複製其內容到測試檔，字面斷言的 `doc_id` 與 vocabulary 代號除外）與 (ii) 表單 `free_text` 中 vocabulary-v1 的 landmark 名稱之外，其他輸入都是合成的；不使用任何其他非合成資料。這是 SKB-AC2 要求使用 L1、L2 的檔的必然結果。§6.0「不得修改」對 KB-3 另加：`src/` 全部（含 `src/moto_copilot/kb/content/`）與全部既有測試檔 |

Decision: CL-KB-5（新增 Formal Ticket KB-3，只新增 `tests/test_kb_integration.py`，以 committed 的兩個內容檔、合成路線與腳本化 transport 證明 SKB-AC2，檢索結果字面斷言、三個突變；含自己的 R1）、CL-KB-6（SKB-AC1 改為 KB-1～KB-3；SKB-AC2 的讀法；§10 的順序）與 CL-KB-7（§6.0 對 KB-3 的讀法）寫定；高風險類別 H-3；不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。

## 18. Clarifications（2026-12-04，KB-3）

以下是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義，SPEC-KB 的版本不變），由 Design Authority 依 KB-3（#90）worklog `docs/governance/records/worklog/issue-90.md` 的 C-1、C-4（Run 7 事件 392）寫定。依據：該 worklog 第 113、116 行；`tests/test_kb_integration.py` 的 `run_scenario`、`_record_opens` 與 `test_ac1_only_the_two_content_files_and_tmp_path_are_opened_and_no_environment_is_read`；`tests/test_plan_con1.py` 第 31～44 行（模組層的路徑常數與 `_read`）；`tests/conftest.py` 第 11 行；`tests/test_e2_runner.py` 第 2169 行。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-KB-8 | CL-KB-5 AC(1)「除了這兩個檔與 `tmp_path`，不開啟 repo 中的其他資料檔」 | 這一句約束的是 (a) 新檔自己的程式（模組層、fixture、測試函式）開啟的檔，以及 (b) 情境執行期間（`start_plan` 之中）被測程式開啟的檔。它**不包含** CL-KB-5 允許匯入的既有測試模組在匯入時、以及 `tests/conftest.py` 在收集時的讀取：那些是既有測試套件本來就有的讀取（追蹤中的 Spec 與紀錄文件、合成的 `tests/fixtures/` 檔），不是本 Ticket 的情境輸入，不修改既有檔也無法避免，而 CL-KB-7 不允許修改既有檔。該句的目的是確保情境只以兩個內容檔為非合成的輸入，由 (a)、(b) 達成。**不變的部分**：`data/`、`.env` 與環境變數的禁令沒有例外，也適用於匯入與收集時的讀取；R1 核對 CL-KB-5 允許匯入的模組（含它們再匯入的測試輔助）與 `tests/conftest.py` 在匯入、收集時讀取的路徑都不在 `data/` 之下、不是 `.env`，並核對新檔記錄開啟與環境變數的測試確實涵蓋 (b)。KB-3 Executor 在 C-1 的讀法與本項相同 |
| CL-KB-9 | §6.0 最後一項；CL-KB-5 AC(8) | 測試 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 的位置**更正**為 `tests/test_e2_runner.py`（不是 `tests/test_e2_groups.py`；與 SPEC-CONF CL-CONF-7 (1) 同一筆誤）。要求不變：該測試不修改且通過。KB-1、KB-2 的結案不因此重開 |

**對 KB-3 的指示**：不需要 targeted correction。`b26a53d` 依 CL-KB-8、CL-KB-9 讀，可以直接進入 R1；R1 的 bounded pack 列入本節，R1 依 CL-KB-8 的「不變的部分」核對。完整 pytest 的正式證據仍是派工者在 clean worktree 的執行（CL-KB-5 AC(8)）。

Decision: CL-KB-8（CL-KB-5 AC(1) 只約束新檔自己的程式與情境執行期間開啟的檔，不含允許匯入的既有模組在匯入時與 `conftest.py` 在收集時的讀取；`data/`、`.env`、環境變數的禁令沒有例外，由 R1 核對）與 CL-KB-9（凍結位元組測試在 `tests/test_e2_runner.py`）寫定；KB-3 不需要 targeted correction，可以進入 R1；不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。
