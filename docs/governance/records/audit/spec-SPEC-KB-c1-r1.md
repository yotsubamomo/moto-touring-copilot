# Spec Integration Audit Record — SPEC-KB v1（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ **SPEC-KB v1**（`docs/governance/records/decisions/derivation-spec-kb.md` §3–§18，含 DD-KB-1～9、§6.0、§6.1–§6.2、§7 L1／L2、§8、§9 SKB-AC1～AC5、§15 CL-KB-1～2、§16 CL-KB-3～4、§17 CL-KB-5～7、§18 CL-KB-8～9）→ GitHub Issues **#77**（KB-1）、**#78**（KB-2）、**#90**（KB-3）；Lightweight 契約 `decision-20261204-kb-vocab-draft.md`（L2）與 `derivation-spec-kb.md` §7（L1）；DA 決定 `decision-20261203-issue77-qda.md`、`decision-20261203-issue78-qda.md`、`decision-20261204-spec-kb-skb-ac2.md`；acceptor 決定 **D-40、D-41、D-48、D-50、D-51、D-52**（`decision-20261127-acceptor-authorizations.md` §10、§12）；高風險類別 `decision-20261117-high-risk-categories.md` §3–§5 |
| 受審 Subject | detached HEAD `8d7a150beeb0253d0b8409a6b2cfc2559efb4d36`（專用 git worktree `agsiakb`）；**BASE** `db9c793`（SPEC-KB v1 derivation commit）。各 Ticket 最終 audit subject（run record §8.1）：#77 `ade7051`、#78 `e78db6b`、#90 `b26a53d`；Lightweight 內容：L1 `b359f8f`＋`20b2002`（`src/moto_copilot/kb/content/kb-v1.json`）、L2 `5919ff0`（`src/moto_copilot/kb/content/vocabulary-v1.json`） |
| Audit 種類 | **Spec Integration Audit of SPEC-KB v1, R1 (full independent audit), cycle 1**（治理 §4.7；獨立 audit instance，**不是**任何 Ticket audit，亦不重開已閉合的 Ticket finding） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Project Bindings m8／m9 O-7） |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md`（**事件 396** 為本次派工；事件 30 為 Bindings m8 生效；事件 323–395 與 §8.1 為 KB-1～KB-3 與 L1／L2 之執行、R1、派工者完整套件與結案紀錄） |
| 高風險類別 | **H-2**（送給語言模型的內容）、**H-3**（出處與宣稱）、**H-4**（不合格的出處 fail closed 與規則 5 關卡） |
| 審查日期 | 2026-12-04（`+08:00`） |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3）

1. **Independent context**：本審查以全新 agy 對話搭配 `--new-project` 啟動，未繼承 Executor、Design Authority 或前次審查之對話脈絡；僅以 dispatch pack 作為檔案入口，自行讀取契約、原始碼、內容檔、測試與紀錄形成獨立判斷。
2. **Verifiable binding**：依 Project Bindings m8（run record 事件 30）與 m9 O-7，agy 為 preferred `primary_reviewer`。本次派工（run record **事件 396**）的 session 層級 binding 證據由派工者於本審查結束後依 Bindings §3.3 (3) 核對並記入 run record；本審查者記為 **NOT VERIFIED（pending dispatcher，見第 6 節 NV-3）**。
3. **Autonomous access**：本審查者僅在專用 git worktree（`agsiakb`，無 `data/` 與 `.env`）內自行讀取追蹤中的檔案、執行非 AppTest 的目標 pytest 與獨立接縫驗證，並於自身 agy scratch 目錄下的暫存副本執行定向整合突變測試。未讀取或搜尋 worktree 以外之任何 repo 路徑，未接觸 `data/`、`.env`、任何憑證或網路服務，未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/spec-SPEC-KB-c1-r1.md` 由本審查者親自寫入，為本 worktree 內唯一新增的檔案；未修改、未 stage 亦未 commit 任何其他檔案。

### (b) Model Diversity 與實際模型

- **Executors（#77、#78、#90、L1、L2）**：依 run record 事件 325、329、386、390、392 及各 worklog §2 記載，均以 `gov-executor`（`claude-opus-5-5`／`high`）派工（Executor 之正式 binding 證據由派工者記於 run record，屬本審查 subject 之外）。
- **Primary Independent Reviewer（本 SIA）**：agy，**Gemini 4 Neon (Medium)**（本次派工 run record 事件 396 之 session 層級 binding 證據待派工者於返回後核對並記入 run record）。
- **判定**：因本次派工與 Executor 之正式 binding 證據尚未由本審查者驗證（屬派工者職責），依規則記為 **no model diversity claim**。

---

## 2. 審查範圍與執行之檢查

### 2.1 讀取的契約、紀錄、原始碼、內容檔與測試

- 治理與契約：`.claude/agents/gov-primary-reviewer.md`、`docs/governance/project-bindings.md`、`Minimal_Operational_Governance_v2.2_Candidate.md`（§2.2–§5.4，含 §4.7）、`docs/governance/records/outcome-contract.md`、`docs/governance/records/decisions/derivation-spec-kb.md`（全文 §1–§18）、`decision-20261204-kb-vocab-draft.md`、`decision-20261127-acceptor-authorizations.md`（§1–§12，含 D-40、D-41、D-48、D-50、D-51、D-52）。
- Run record、Worklogs 與 Ticket Audit Records：`docs/governance/records/run/run-20261127-oc1-run7.md`（§4、§6 事件 372–396、§8.1）、`worklog/20261204-kb-content.md`、`worklog/20261204-kb-vocab.md`、`audit/issue-77-c1-r1.md`、`audit/issue-78-c1-r1.md`、`audit/issue-90-c1-r1.md`。
- SPEC-KB 程式碼與內容檔：`src/moto_copilot/kb/__init__.py`、`kb/store.py`、`kb/vocabulary.py`、`kb/content/kb-v1.json`、`kb/content/vocabulary-v1.json`、`src/moto_copilot/planner/kb_query.py`、`planner/llm/explain_kb.py`、`planner/types.py`、`planner/llm/steps.py`、`planner/assemble.py`、`planner/run.py`；唯讀參考 `experiments/e2/bank/E2-VOCAB-v1.json`。
- 測試檔：`tests/test_kb_integration.py`（全文）、`tests/test_planner_kb.py`（AC(1) 區段）、`tests/test_planner_pln5.py`、`tests/test_planner_pln2.py`、`tests/test_integration_pln.py`（CL-KB-3 區段）。

### 2.2 自行執行的指令與結果

所有 pytest 均於前景執行，並依工具使用規範帶入 `-p no:cacheprovider --basetemp=<agy scratch 子目錄>`。依派工規則，**未執行** `tests/test_app_*.py`、`tests/test_ing_integration.py` 與完整 `python -m pytest -q` 套件（AppTest loopback 在本沙箱被封鎖且完整套件曾停住，見第 6 節 NV-2，由派工者於 run record 事件 393 與 396 之乾淨 worktree 完整套件結果佐證）。

| # | 指令 / 檢查 | 結果 |
| --- | --- | --- |
| C1 | `git rev-parse HEAD; git status --short; git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` 與 `git diff --name-status db9c793..8d7a150` | 失敗（exit 1：`fatal: not a git repository: D:/nchu/2026/AIoT/git_repository/moto-touring-copilot/.git/worktrees/agsiakb`；worktree `.git` 指向沙箱外主 checkout）。所有 git 檢查記為 **NOT VERIFIED（pending dispatcher，見第 6 節 NV-1）** |
| C2 | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_kb_integration.py tests/test_kb_store.py tests/test_kb_vocabulary.py tests/test_planner_kb.py` | **`3 failed, 360 passed in 25.96s`**。`test_kb_integration.py`（6）、`test_kb_store.py`、`test_kb_vocabulary.py` 全數通過；3 筆失敗均為 `tests/test_planner_kb.py::test_lf_line_endings[...]`（L828 呼叫 `git ls-files --error-unmatch` 於沙箱回傳 exit 128，同 C1；該 3 檔工作樹位元組於 C5 核對皆為純 LF，且於派工者乾淨 worktree 事件 393／396 全數通過） |
| C3 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt2 tests/test_kb_integration.py tests/test_kb_store.py tests/test_kb_vocabulary.py tests/test_planner_kb.py` | **`3 failed, 360 passed in 22.22s`**（同上 3 筆沙箱 git 失敗；**0 xfailed、0 xpassed、0 skipped**） |
| C4 | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt3 tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **PASS**：`1 passed, 177 deselected in 1.51s`（exit 0），確認兩個 `prompts.py` 維持凍結位元組 |
| C5 | 獨立 Python 接縫與內容核對腳本（`<scratch>\check_seams.py`） | **PASS（exit 0）**：(1) `kb-v1.json` 6,606 bytes、SHA-256 `02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c`、無 BOM、無 CR，`load_kb` 成功（10 筆）；(2) `vocabulary-v1.json` 5,216 bytes、SHA-256 `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`、無 BOM、無 CR，`load_vocabulary` 成功（8 sources、19 options＝8 roads＋11 landmarks）；(3) 枚舉 `planner.kb_query.query_terms` 全部可產生關鍵字（37 個），`kb-v1.json` 無法產生之 tag 為 `[]`，`tags` 與 `road_names` 重疊為 `[]`；(4) `kb-v1.json` 與 `vocabulary-v1.json` 均為 0 個 `Cc` 控制字元、0 個數值型別值、0 個座標鍵，`kb-v1.json` 0 筆 `Nd` 數字摘要、0 筆 DD-KB-9 違規用語；(5) `vocabulary-v1.json` 前 9 個 options 與 `E2-VOCAB-v1.json` 逐項逐序相同（`True`），sources 主機僅 `['zh.wikipedia.org']`；(6) `doc_id` 正則一致：`store._DOC_ID.pattern == 'KB(-[A-Z]{2,12}){1,4}'`、`explain_kb._DOC_ID_PATTERN == '^KB(-[A-Z]{2,12}){1,4}$'`、`types._KB_DOC_ID is store._DOC_ID` 為 `True`；(7) AST 掃描 `planner/` 匯入 `kb.vocabulary` 命中 `[]`；(8) 4 個 KB 測試檔 `xfail`/`skip`/`skipif`/`importorskip` 掃描均為 `[]`；(9) 15 個 SPEC-KB 程式、內容與測試檔 CR 位元組皆為 `[]` |
| C6 | 獨立整合層突變測試（`<scratch>\run_sia_mutations.py`，於 `<scratch>\sia_mut_work` 暫存副本執行，完成後已清除） | **BASELINE PASS**（`6 passed in 2.12s`）；**6／6 KILLED**：<br>• **SIA-M1**（`kb/store.py:394` `search` 放寬為子字串比對）→ KILLED（`test_kb_store.py::test_ac3_a_hit_needs_an_exactly_equal_string`）<br>• **SIA-M2**（`kb-v1.json` `KB-CWA-POP` 摘要插入數字 `"1"`）→ KILLED（`test_kb_integration.py::test_ac1_the_two_committed_content_files_are_read_by_kb1`）<br>• **SIA-M3**（`vocabulary-v1.json` `LM-01` 加入 `"lat": 24.0`）→ KILLED（`test_kb_integration.py::test_ac1_the_two_committed_content_files_are_read_by_kb1`）<br>• **SIA-M4**（`planner/run.py:613` 跳過 `search` 呼叫使 `excerpts` 恆空）→ KILLED（`test_kb_integration.py::test_ac3_the_search_gives_the_literal_entries_and_only_their_code_and_excerpt_are_sent`）<br>• **SIA-M5**（`planner/llm/steps.py:353` 移除 `cited_doc_ids` 歸屬檢查改為 `ok = True`）→ KILLED（`test_planner_kb.py::test_ac3_the_step_itself_gives_invalid_output_for_a_code_that_was_not_sent`）<br>• **SIA-M6**（`planner/assemble.py:747` 規則 5 拒絕時仍附加 `citations`）→ KILLED（`test_planner_kb.py::test_ac4_a_planner_text_refused_by_rule_5_is_rejected_with_no_citation[cited0]`） |

---

## 3. 治理 §4.7 五個審查範圍之逐項結論

### 範圍 1：跨 Ticket Invariants（Cross-Ticket Seams & High-Risk Classes）— **PASS**

1. **KB-1 → KB-2 → KB-3 程式接縫**：
   - `kb/__init__.py:1-13` 僅有 docstring 與空 `__all__ = []`，不匯入子模組（DD-KB-1）。
   - `planner/run.py:115, 146, 387, 612-620` 僅匯入 `kb.store`（`KnowledgeBase`、`search`）與 `planner.kb_query.query_terms`（AST 確認 `planner/` 不匯入 `kb.vocabulary`，C5）。當 `ctx.knowledge is not None` 時，於 `rule5_gate` 之前執行 `search(ctx.knowledge, query_terms(recommended, summary, prepared.trip_type))` 並傳入 `explain_input(..., kb_excerpts=excerpts)`；`ctx.knowledge is None` 時 `excerpts = ()`，維持位元相同。
   - `planner/llm/steps.py:217-219, 232-238, 342-356, 373-390` 在 `kb_excerpts` 非空時自動切換為 `explain_kb.EXPLAIN_KB_INPUT_SCHEMA`、`EXPLAIN_KB_SYSTEM`、`EXPLAIN_KB_OUTPUT_SCHEMA`，並通過 LM-6（`outgoing_problem`、`serialized_problem`）；空時維持原有 `EXPLAIN_SYSTEM` 與 schema。
   - `planner/assemble.py:571-597, 676-695, 740-754` 對 `ExplainOutput.cited_doc_ids` 作第二道驗證（防範非 `LlmPlanner` 之 `PlannerSteps` 或遭篡改物件），僅於 `planner_text_status == "attached"` 時依 `kb_excerpts` 順序產出 SPEC-001 4.10 一般 `dict` Citation；否則（`not_generated`／`rejected`）`citations` 恆為 `[]`。
2. **內容檔與程式接縫（L1／L2 ↔ KB-1／KB-2／KB-3）**：
   - `kb-v1.json` 10 筆條目的全部 `tags` 均屬於 `planner.kb_query.query_terms` 可產生之 37 個關鍵字集合，0 個孤立 tag、0 個 `tags`/`road_names` 重疊（DD-KB-5、CL-KB-2 (3)，C5）。
   - `doc_id` 樣式在三個模組完全一致：`kb/store.py:71`（`KB(-[A-Z]{2,12}){1,4}` 搭配 `fullmatch`）、`planner/types.py:41, 652`（直接重用 `kb.store._DOC_ID` 搭配 `fullmatch`）、`planner/llm/explain_kb.py:33, 50, 59`（`^KB(-[A-Z]{2,12}){1,4}$`）（C5）。
   - `vocabulary-v1.json` 前 9 個 options 與 `experiments/e2/bank/E2-VOCAB-v1.json` 完全相同（值與順序一致，維持 E2 路線快照 `request_key` 相容），後 10 個 options（5 條公路 `RD-04`～`RD-08` 與 5 個入口地標 `LM-07`～`LM-11`）與 acceptor D-50 逐字一致，8 筆 `sources` 符合 D-52（`zh.wikipedia.org`、`2026-12-04`）。
   - CL-KB-3 四處既有測試修改（`tests/test_planner_pln5.py:1524-1530`、`tests/test_planner_pln2.py:1581`、`tests/test_integration_pln.py:1984-1985`）在目前 HEAD 均維持完整且無規避匯入。
3. **高風險類別（H-2、H-3、H-4）跨 Spec 核對**：
   - **H-2（送給語言模型的內容）**：`explain_payload`（`steps.py:218`）與 `EXPLAIN_KB_INPUT_SCHEMA`（`explain_kb.py:48-52`）僅送 `{"doc_id", "excerpt"}`，不送 `title`、`locator`、`source` 或 `url`，並經 LM-6 雙重檢查；`test_kb_integration.py:306-311` 驗證實際送出文字通過 `outgoing_problem`／`serialized_problem` 且不含任何 `source.url`。兩份內容檔皆為公開資料、無座標（C5）。
   - **H-3（出處與宣稱）**：`kb-v1.json` 經 L1 C-1 修正（`20b2002`）後，10 筆摘要皆對應出處依據且符合 DD-KB-9（無把高降雨機率提醒寫為官方警特報、無 `ETA_safe` 百分位宣稱、無 Google Maps 準確度比較）；`vocabulary-v1.json` 8 筆出處均為 D-52 實際取得之頁面與日期；`test_kb_integration.py:14-19` 與 `test_planner_kb.py:11-15` 明確聲明腳本化回覆非語言模型行為、非 AB-9 實跑或 E2 結果。
   - **H-4（不合格出處 fail closed 與規則 5 關卡）**：`steps.py:352-353` 與 `assemble.py:676-695, 740-754` 雙層 fail closed；`excerpt` 與 `doc_id` 拒絕 Unicode `Nd` 數字（`kb/store.py:71, 120-121, 144-148`），不會成為規則 5 不可追溯數值來源；突變 SIA-M2、SIA-M3、SIA-M5、SIA-M6 全數 KILLED（C6）。

### 範圍 2：Spec-level AC Coverage（SKB-AC1～AC5、分配之 AB 部分與已知不涵蓋清單）

#### (A) SKB-AC1～AC5 逐項判定

| 編號 | 狀態 | 證據 |
| --- | --- | --- |
| **SKB-AC1** | **COVERED（PASS）** | 依 CL-KB-6 讀為 KB-1～KB-3 依 orch-default §7 結案，L1、L2 有 worklog 且 L2 有 acceptor 審核紀錄（D-50）。Run record §8.1 確認三張 Formal Ticket 均滿足 P1–P8：#77 KB-1（`ade7051`，R1 PASS `e74030c`，L1016-1028）、#78 KB-2（`e78db6b`，R1 PASS `a416df3`，L1044-1056）、#90 KB-3（`b26a53d`，R1 PASS `029bc4b`，L1170-1182）。L1 有完整 worklog `worklog/20261204-kb-content.md`（含 C-1 修正 `20b2002`，事件 388 結案）；L2 有完整 worklog `worklog/20261204-kb-vocab.md`（事件 388 結案），並具 acceptor 逐項審核紀錄 D-50 與來源授權 D-52（`decision-20261127-acceptor-authorizations.md:169-171`）。 |
| **SKB-AC2** | **COVERED（PASS）** | 逐行核對 `tests/test_kb_integration.py:1-335`（KB-3 subject `b26a53d`）符合 §9 與 CL-KB-6 (a)–(d)：(a) `read_content`（L110-114）直接以 `Path.read_bytes()` 讀入 committed 的 `kb-v1.json` 與 `vocabulary-v1.json` 並直交 `load_kb`、`load_vocabulary`，分別設為 `PlanContext.knowledge` 與 `PlanContext.vocabulary`（L191-195）；(b) `VocabularyResolver`（L162-184）核對路線請求代號等於 vocabulary-v1 的 `LM-03`/`LM-04`/`LM-02`、`target_gpx_ref=None`、`data_mode="snapshot"`，並載入合成路線快照；(c) `start_plan` 直接回傳 `PlanOutcome`、`result_kind == "plan"`（L262-275）；(d) `validate_plan_response(result) == []`、`planner_text_status == "attached"`、`citations` 非空且依 `kb_excerpts` 順序為 `["KB-CWA-POP", "KB-CWA-SUNTIME"]`，每筆等於 `kb-v1.json` 同代號條目之 `{"doc_id", "title", "locator"}`、屬於送出之 `kb_excerpts` 且 `source.url` 以 `https://` 開頭，`rule5_log` 依序為 template／planner／final_output PASS（L292-335）。本審查者自行執行 `tests/test_kb_integration.py` 6 項全數通過（C2、C3、C6），且突變 SIA-M2～SIA-M4 全數 KILLED。 |
| **SKB-AC3** | **PARTIALLY COVERED；git diff NOT VERIFIED（pending dispatcher）** | 已自行驗證：(1) `tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過（C4，`1 passed`），確認兩個 `prompts.py` 維持凍結位元組；(2) KB-2 AC(1) 沒有知識庫時位元相同：`tests/test_planner_kb.py:200-250`（`test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2`、`test_ac1_the_lm9_schemas_are_unchanged`、`test_ac1_with_no_excerpt_a_reply_with_cited_doc_ids_is_invalid_output_as_before`、`test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none`）於 C2／C3 全數通過（`PlanContext.knowledge` 預設 `None` 且位於 SPEC-CONF `route_tools` 之前，符合 CL-CONF-6）。未驗證部分：因沙箱 git 失敗（C1），無法自行執行 `git diff --name-status db9c793..8d7a150beeb0253d0b8409a6b2cfc2559efb4d36` 核對 `budget.py`、`transport.py`、`experiments/e2/`、FM-6 等凍結路徑及區間內其他 Spec（SPEC-ING、SPEC-CONF、W-ING-SEED、records）檔案清單，記為 **NOT VERIFIED（pending dispatcher，見第 6 節 NV-1）**。 |
| **SKB-AC4** | **COVERED（PASS）** | 逐行核對 `src/moto_copilot/kb/store.py:30-36, 377-403`：僅匯入標準函式庫（`hashlib`、`json`、`re`、`unicodedata`、`dataclasses`、`datetime`、`types`）；`search` 僅以 `tag in terms` 與 `name in terms` 計算完全相同字串之計數並以 `(-score, index)` 排序，無斷詞、無正規化、無模糊比對、無向量、無嵌入、無外部服務。`tests/test_kb_store.py` 全數通過（C2、C3），突變 SIA-M1 KILLED（C6）。 |
| **SKB-AC5** | **PARTIALLY COVERED；git private-data gate NOT VERIFIED（pending dispatcher）** | 已自行驗證（C5）：(1) `kb-v1.json`（10 筆，全為氣象署與政府資料開放平臺公開摘要）與 `vocabulary-v1.json`（8 條公開公路與 11 個公開地標，D-23＋D-50，出處為 D-52 授權之 `zh.wikipedia.org`）僅含公開內容，0 個座標鍵、0 個數值型別值、0 個 `Cc` 控制字元；(2) DD-KB-9 用語核對通過：無把降雨機率提醒寫為官方警特報（`KB-CWA-WARN` 標題為否定句，摘要於 `20b2002` 移除自我說明後僅述氣象署雨量分級與即時訊息）、無 `ETA_safe` 百分位宣稱、無 Google Maps 準確度比較。未驗證部分：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 因沙箱 git 失敗記為 **NOT VERIFIED（pending dispatcher，見第 6 節 NV-1）**。 |

#### (B) 分配到的 OC-1 Acceptance Boundary 部分（`derivation-spec-kb.md` §8）

- **AB-9**：SPEC-KB 分配到的知識庫格式／讀取／關鍵字檢索與出處（KB-1）、Planner 使用檢索結果產生附出處說明的程式與合成整合證據（KB-2、KB-3）、以及知識庫內容檔（L1）均已覆蓋。**不含**真實 API 執行（屬 W-LIVE-2）；**AB-9 不因 SPEC-KB 記為 PASS**。
- **AB-2**：產品詞彙表檔的格式與讀取（KB-1）及內容（L2，經 acceptor D-50 審核、D-52 出處核對）均已覆蓋。
- **AB-10（NFR1）**：說明中的出處可追溯至被檢索條目與其 `https://` 出處網址，不合格出處 fail closed 不輸出，已覆蓋（私密資料 git 閘門待派工者補驗 NV-1）。
- **AB-13**：派工者於事件 393／396 的完整 pytest（`17235 passed`）、本 SIA record 與後續 DA phase acceptance 對應此分配（git 閘門待派工者補驗 NV-1）。

#### (C) §9 已知不涵蓋清單（以下項目皆 **NOT COVERED / NOT VERIFIED**，本 SIA 絕不記為已涵蓋）

1. **AB-9 的實際執行**（真實 LLM API 呼叫，屬 **W-LIVE-2**）。
2. **知識庫條目內容的正確性超出「出處頁面中有依據」的部分**（DD-KB-9）。
3. **出處頁面在取得日期（2026-12-04）之後的變化**（DD-KB-9）。
4. **UNDERSTAND、REPLAN 使用知識庫**（分階段範圍選擇，DD-KB-8）。
5. **介面的出處顯示調整與正式入口的接線**（屬 **SPEC-CONF**，TI-KB-CONF）。
6. **知識庫深度是否符合老師的期待**（OC-1 §5，TI-KB-DEPTH，required authority = acceptor）。

### 範圍 3：整合行為（Integrated Behaviour）— **PASS**

- 本審查者於前景執行 4 個 SPEC-KB 測試檔（`test_kb_integration.py`、`test_kb_store.py`、`test_kb_vocabulary.py`、`test_planner_kb.py`），360 項功能、Schema、隔離、H-2／H-3／H-4 與整合測試全數通過（0 xfail／0 skip；3 筆失敗皆為沙箱 git 限制之 `test_lf_line_endings`，C2／C3），且 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過（C4）。
- 針對跨 Ticket 接縫於暫存副本執行 6 項獨立整合突變（SIA-M1～SIA-M6），**6／6 全數 KILLED**（C6），驗證 `kb/store.py` 精確比對、真實內容檔 `kb-v1.json`/`vocabulary-v1.json` 經 KB-1 驗證、`planner/run.py` 檢索接線、`steps.py` 與 `assemble.py` 之 H-4 fail-closed 與規則 5 關卡皆有效運作。
- 完整套件與 AppTest 整合行為由派工者於乾淨 worktree 執行之完整套件佐證：事件 393（`b26a53d`）`17235 passed`（671s）、事件 396（`1bef8fe`）`17235 passed`（797s），exit 0（NV-2）。

### 範圍 4：最終 Subject 之 Verification / Audit Coverage（治理 §3.8）— **PASS**

- 三張 Formal Ticket（#77、#78、#90）均有完整 worklog、R1 independent audit PASS（`issue-77-c1-r1.md`、`issue-78-c1-r1.md`、`issue-90-c1-r1.md`）、派工者 git 補驗與乾淨 worktree 完整套件證據（事件 329、339、393、396），結案後無實質程式變更（`#90` 唯一 Low non-blocking `R1-90-01` 已於 P8 `1bef8fe` 更正）。
- 兩項 Lightweight 內容 work items（L1 `W-KB-CONTENT`、L2 `W-KB-VOCAB`）均有完整 worklog 與讀回驗證（268 passed），L1 C-1 經 targeted correction `20b2002` 關閉，L2 經 DA 判定不涉及 H-1～H-4 而不要求獨立 Ticket audit（`decision-20261204-kb-vocab-draft.md` §9），並由本 SIA 完成 SKB-AC2 與 SKB-AC5 整合核對。
- SPEC-CONF CONF-3（#84）於 `PlanContext` 尾端新增 `route_tools`（CL-CONF-6）並於 `tests/test_planner_kb.py:243-249` 更新欄位順序斷言，經核對不影響 `PlanContext.knowledge` 預設 `None` 與 SPEC-KB 行為。

### 範圍 5：Traceability 與 Boundary 符合性（治理 §1.2、§4.7）— **PASS**

- **Traceability 鏈完整**：OC-1（AB-9、AB-2、AB-10、AB-13）→ `derivation-spec-kb.md`（§5 DD-KB-1～9、§6 KB-1／KB-2、§7 L1／L2、§8、§9 SKB-AC1～AC5、§15–§18 CL-KB-1～9）→ Issues #77、#78、#90（body SHA-256 記於 run record §4 與事件 390）、`decision-20261204-kb-vocab-draft.md`、acceptor 決定 D-40／D-41／D-48／D-50／D-51／D-52 → 實作與內容檔 → 測試與 audit records。
- **Boundary 符合性**：完全位於 OC-1 boundary 內，屬 `DESIGN.md` §9.1 Must 模組 `kb`；僅採關鍵字完全比對（不擴張為進階 RAG／Should）；未改變 accepted 語義（規則 5 關卡、SPEC-001 4.10 Citation、無知識庫時位元相同）；未接觸私有資料或憑證（RB-3、RB-7）。
- **非 OC-1 最後一份未結 Spec**：依 run record 事件 395–396，OC-1 仍有 SPEC-CONF（CONF-6、CONF-7）、SPEC-DOC v3 與 W-LIVE-2 未結案，因此治理 §4.7 針對「同一 Outcome Contract 最後一份未結 Spec」之全部 derived Specs 總和涵蓋核對尚未觸發，留待最後一份未結 Spec 之 SIA 執行。

---

## 4. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

---

## 5. 已知追蹤事項（Known Tracked Items，非本 SIA 之 Finding）

下列項目皆已於契約、worklog 或既有紀錄中追蹤，不構成 finding：

1. **TI-KB-DEPTH**：L1 缺口 G-1～G-4（公路局防護頁阻擋使規則 4 無條目；休息與油量／續航一般知識無條目；特定車款規格依 D-41 不放）→ 交 SPEC-DOC v3 揭露、OC-1 §5 由 acceptor 確認。
2. **TI-KB-E2-VERIFY**：KB-2 修改 `steps.py`、`types.py`、`assemble.py`、`run.py` 後，在 HEAD 執行 E2 EF-6 指紋核對會回報不同；E2 重現以凍結 commit `73a6bfc` 為準 → 交 SPEC-DOC v3 寫明。
3. **TI-KB-CONF**：正式入口與示範入口接上 `PlanContext.knowledge` 及介面出處網址顯示 → 交 SPEC-CONF。
4. **TI-KB-ANCHOR**：詞彙表錨點座標與存放位置 → 交 SPEC-CONF（CONF-2／CONF-7／W-LIVE-2）。
5. **L1 C-4**：氣象署常見問答條目之 `source.url` 為 `.txt` 檔 → 已知事項，介面若顯示出處網址由 SPEC-CONF（TI-KB-CONF）處理。
6. **L2 出處與別名備註**：詞彙表出處為社群編輯之維基百科條目（D-52 授權，SPEC-DOC v3 如實標示）；「台21」作為新中橫公路別名之涵蓋範圍較廣（依 D-50 照寫）。
7. **R1-90-01**：KB-3 worklog 行數誤記，已於 P8（`1bef8fe`）更正。

---

## 6. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required Authority |
| --- | --- | --- | --- |
| **NV-1** | `git rev-parse HEAD`、`git diff --name-status db9c793..8d7a150`（含凍結路徑 `budget.py`、`transport.py`、`experiments/e2/`、FM-6 與區間內其他 Spec 檔案清單）與私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`（計數為 0） | 沙箱無法存取 worktree `.git` 所指外部主倉庫路徑（exit 1／128：`fatal: not a git repository: .../worktrees/agsiakb`），亦導致 `test_planner_kb.py` 3 筆 `test_lf_line_endings` 失敗（該 3 檔工作樹位元組已於 C5 確認無 CR） | Dispatcher / Orchestrator |
| **NV-2** | 完整 `python -m pytest -q` 套件與 AppTest 測試（`tests/test_app_*.py`、`tests/test_ing_integration.py`） | 依工具使用規範於 agy 沙箱 **NOT RUN**（loopback 被擋且完整套件曾停住）；以派工者於乾淨 worktree 執行之完整套件（run record 事件 393 `b26a53d` `17235 passed`、事件 396 `1bef8fe` `17235 passed`）為正式證據 | Dispatcher / Orchestrator |
| **NV-3** | 本次 SIA 派工（run record 事件 396）與各 Ticket／Lightweight Executor 之正式 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查返回後核對 stream-json／`--log-file` 並記入 run record；本審查者不自述 binding | Dispatcher / Orchestrator |
| **NV-4** | SPEC-KB §9 已知不涵蓋項目（AB-9 真實 API 執行、條目超出出處依據之正確性、出處頁面取得後之變動、知識庫深度是否符合老師期待） | 超出本 Spec 與本離線合成環境範圍（DD-KB-9、OC-1 §5、W-LIVE-2） | acceptor / W-LIVE-2 |

---

Verdict: PASS
