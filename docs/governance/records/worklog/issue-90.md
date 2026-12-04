# Worklog — Issue #90（KB-3）：SKB-AC2 的整合測試

| 欄位 | 內容 |
| --- | --- |
| Work item | KB-3（GitHub Issue #90），SPEC-KB v1 的第三張 Ticket（§17 CL-KB-5），cycle 1；依賴 KB-2（#78）、W-KB-CONTENT、W-KB-VOCAB（都已結案） |
| Lane | Formal（SPEC-KB；OC-1 Run 7，事件 390 派工） |
| 高風險類別 | **H-3**（DA 標示，`decision-20261204-spec-kb-skb-ac2.md` 第 5 節）；H-1、H-2、H-4 不涉及（第 0 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `45e094f`；本 Executor 直接在共用 checkout 工作（沒有 worktree） |
| 受審 subject | 本 worklog 與 `tests/test_kb_integration.py` 的同一個 commit（`git commit --only`，commit 的 SHA 由派工者從 git 取得；本檔不能自述自己所在的 commit） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |
| 狀態 | **CLOSED（P8，cycle 1）**：實作 `b26a53d`（新檔 6 passed；字面檢索結果與執行結果相同；M1～M3 都 KILLED）；派工者 clean worktree 完整 pytest **17235 passed**；R1（`docs/governance/records/audit/issue-90-c1-r1.md`，`029bc4b`）**PASS**，blocking 0；R1-90-01（Low）在第 11 節更正。見第 11 節 |

## 0. 高風險類別的涉及判定

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 不涉及 | 不呼叫 API、不讀 `.env`、不建立 client 或 `SpendAuthorization`；autouse fixture 使 socket 連線與 `anthropic.Anthropic()` 失敗（`test_ac5_the_guards_are_in_effect`） |
| H-2 私有騎乘資料與位置 | 不涉及（DA 判定 3.2「不涉及」） | 只用合成資料與兩個已 commit 的公開內容檔；沒有讀取、列出或搜尋 `data/`、`.env`。仍核對送出的文字通過 LM-6、不含出處網址，以及 `start_plan` 執行期間不開啟 repo 中的任何檔、不讀環境變數 |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 本測試是 SKB-AC2 的證據。新檔 docstring 與本 worklog 第 7 節寫明：回覆是腳本化的，不是語言模型的行為、不是 AB-9 的實際執行或 E2 的結果，AB-9 不因此記為 PASS；路線是合成的；知識庫條目是公開出處的摘要（DD-KB-9） |
| H-4 決策關卡的 fail-closed 語義 | 不涉及 | 只新增測試，沒有修改產品程式 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-KB v1 → Issue #90。

- Spec：`docs/governance/records/decisions/derivation-spec-kb.md` §6.0、§15～§17（CL-KB-5、CL-KB-6、CL-KB-7）；DA 裁決 `docs/governance/records/decisions/decision-20261204-spec-kb-skb-ac2.md`。兩檔在 `af14556` 與派工 HEAD `45e094f` 之間沒有變更（`git diff --quiet af14556 HEAD -- <兩檔>` 成立）。
- Issue #90 的內文：嘗試以 `gh issue view 90 --json` 讀一次（唯讀），本機的 JSON 解析因輸出開頭的 BOM 失敗，沒有重試；派工寫明 Issue 內文與 derivation §6.0、§15～§17 相同，本 Executor 以 derivation 的原文工作。
- 讀過的程式（唯讀）：`kb/store.py`（簽名）、`kb/vocabulary.py`、`planner/run.py`（`_plan` 的檢索位置）、`planner/llm/steps.py`（`understand_payload` 的 `vocabulary`）、`tests/test_integration_pln.py`（第 1～926 行）、`tests/test_planner_kb.py`（第 1～320 行）、`tests/test_planner_pln3.py`、`tests/test_plan_con1.py`、`tests/test_routing_engine.py`、`tests/test_integration_rte.py` 的相關定義、`tests/conftest.py`、`pyproject.toml`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），fresh subagent，cycle 1，由 Run 7 的 Orchestrator 在事件 390 派工。
- 自我觀測（不是派工者的正式核對）：system prompt 寫明的模型是 `claude-opus-5-5`；effort 在本 context 內無法觀測。agentId 與 Bindings 第 3.6 節的 binding 核對由派工者從 transcript 進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與做法

**新增**：`tests/test_kb_integration.py`（UTF-8、無 BOM、LF，335 行、15,011 位元組，6 個測試；原寫 270 行有誤，依 R1-90-01 更正，見第 11 節）。**沒有修改任何其他檔**：`src/`（含兩個內容檔）、既有測試、`experiments/`、凍結檔都不變（第 8 節）。

做法：

- 以 `test_plan_con1.ROOT / "src" / "moto_copilot" / "kb" / "content" / <檔名>` 的 `Path.read_bytes()` 取得兩個內容檔的位元組，直接交給 `load_kb`、`load_vocabulary`。測試檔不含兩個內容檔的內容；字面值只有 `doc_id`（`KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME`）、vocabulary 代號（`LM-03`、`LM-04`、`LM-02`）與 `free_text` 中三個 landmark 的名稱（CL-KB-7 (i)、(ii)）。
- `PlanContext` 以 `test_integration_pln.context` 建立，只換 `vocabulary`（vocabulary-v1 的 `PlaceVocabulary`）、`knowledge`（kb-v1 的 `KnowledgeBase`）、`planner`（`LlmPlanner(Recorder)`）、`resolve_route`（新檔的 `VocabularyResolver`）；Profile、配速、TL-1～TL-4、`request_id`、`now` 沿用該檔的合成值。
- 情境的 landmark 用 DA 建議的 LM-03（東勢區公所）、LM-04（谷關）、LM-02（武嶺），沒有換。`free_text` 是「從東勢區公所出發，經谷關到武嶺來回，整趟不休息。」（沒有數字）。
- 腳本化 transport 兩個回覆：UNDERSTAND（`test_integration_pln.plain_reply` 換 `origin`、`via`、`destination`；`entry_ref_id` null、`break_requests` 空、`rest_policy` `none`）與 EXPLAIN（`{"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": ["KB-CWA-SUNTIME", "KB-CWA-POP"]}`）。
- `VocabularyResolver` 斷言路線請求的三個代號、`target_gpx_ref` null、`data_mode` `snapshot`，再以與 `test_integration_pln.Resolver` 相同的方式，從 `test_integration_pln.store_route(tmp_path / "store")` 以 Snapshot Mode 取得合成路線。
- 新檔自己的 transport（`Recorder`），沒有用 `test_integration_pln.ScriptedTransport`：後者的 `SYSTEMS` 對照表沒有 `EXPLAIN_KB_SYSTEM`。
- AC(1) 的「不開啟其他資料檔、不讀環境變數」另以一個測試核對：`start_plan` 執行期間把 `io.open`、`builtins.open`、`os.open` 換成記錄路徑的版本，把 `os.environ` 換成記錄讀取的 mapping（都在 `monkeypatch.context()` 內，離開即還原）。斷言：repo 內沒有任何檔被開啟、`sys.prefix` 以外開啟的檔都在 `tmp_path` 內、沒有讀任何環境變數。記錄有效的佐證：在 repo 外以同一個 `run_scenario(record=...)` 執行一次，記到 2 次開啟，都是 `tmp_path` 中的路線快照 `SN-*.json`，環境變數讀取 0 次。

## 4. AC → 測試名稱

| AC（CL-KB-5） | 測試或證據 |
| --- | --- |
| (1) 讀入 | `test_ac1_the_two_committed_content_files_are_read_by_kb1`（`version` 各等於所讀位元組的 SHA-256、`KB-v1`、10 筆、`VOCAB-v1`、`sources` 8、options 19）；`test_ac1_only_the_two_content_files_and_tmp_path_are_opened_and_no_environment_is_read` |
| (2) 情境 | `test_ac2_start_plan_gives_a_plan_with_the_committed_vocabulary_and_knowledge_base`（`type(outcome) is PlanOutcome`、`result_kind` `plan`、resolver 恰好一次、推薦候選規則 1～3 PASS、規則 4 UNKNOWN、CONDITIONAL） |
| (3) 檢索與送出 | `test_ac3_the_search_gives_the_literal_entries_and_only_their_code_and_excerpt_are_sent`（transport 2 次；第 1 次 `UNDERSTAND_SYSTEM`、`vocabulary` 的 `ref_id` 集合等於 19 個 option 代號；第 2 次 `EXPLAIN_KB_SYSTEM`；`kb_excerpts` 等於 `search(kb, query_terms(<推薦候選>, result["route"], "round_trip"))`，代號依序字面等於 `["KB-CWA-POP", "KB-CWA-ALTITUDE", "KB-CWA-SUNTIME"]`；每項鍵只有 `doc_id`、`excerpt`；每次送出都過 `serialized_problem`、`outgoing_problem`，不含 kb-v1 任何 `source.url`） |
| (4) 出處 | `test_ac4_the_citations_are_not_empty_pass_the_schema_and_lead_to_the_searched_entries`（`validate_plan_response == []`、`attached`、`citations` 依序為 `KB-CWA-POP`、`KB-CWA-SUNTIME`，每筆等於同代號條目的 `{doc_id, title, locator}`、在送出的 `kb_excerpts` 中、`source.url` 以 `https://` 開頭；`rule5_log` 為 template／planner／final_output 都 PASS） |
| (5) 隔離 | autouse fixture `no_network_no_llm`；`test_ac5_the_guards_are_in_effect`；新檔不建立 `SpendAuthorization` |
| (6) 突變 | 第 5 節 |
| (7) 不修改 | 第 8 節 |
| (8) 完整 pytest | 第 6 節 |
| (9) 用語 | 新檔 docstring；第 7 節 |

**停止條件的核對**：執行結果的檢索代號依序是 `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME`，與 DA 推得的字面清單相同；LM-03／LM-04／LM-02 的組合直接得到 `plan`；不需要修改任何既有檔或內容檔。三個停止條件都沒有成立。

新檔的執行（repo 根目錄，`.venv/Scripts/python.exe -m pytest -q tests/test_kb_integration.py`，subject 是派工 HEAD `45e094f` 加未追蹤的新檔）：**`6 passed in 17.25s`**。

## 5. 突變（AC(6)）

方法：以 scratch 腳本把 `git ls-files -- src tests pyproject.toml docs DESIGN.md README.md experiments` 列出的追蹤檔加上新的測試檔複製到 repository 外的暫存目錄（系統暫存資料夾下本 session 的 scratchpad，每個突變一份副本），在副本上做一個改動，於副本根目錄執行 `python -m pytest -q -p no:cacheprovider -rf tests/test_kb_integration.py`（`pyproject.toml` 的 `pythonpath = ["src"]` 使副本的 `src` 被匯入）。只執行新檔；沒有執行 `experiments/` 的任何腳本（只是複製）。`docs/`、`DESIGN.md` 等也複製，是因為允許匯入的 `test_plan_con1` 在匯入時讀 `docs/spec/SPEC-001-plan-schema.md` 與 `docs/governance/records/decisions/derivation-spec-{con,val,wx}.md`（第一次只複製 `src`、`tests` 時副本在收集階段就 `FileNotFoundError`，因此補上；見 C-1）。

| 副本 | 改動 | 結果 | 使測試失敗的斷言 |
| --- | --- | --- | --- |
| baseline | 沒有改動 | `6 passed in 16.99s`（副本本身可用） | — |
| **M1** | 副本的 `kb-v1.json` 每一筆 `tags` 改為 `["unused_tag"]`（`road_names` 原本都空，檔仍可被 `load_kb` 讀入） | **KILLED**：`2 failed, 4 passed` | `test_ac3_…`：`system_2 == XK.EXPLAIN_KB_SYSTEM`（沒有命中，EXPLAIN 用舊的 `EXPLAIN_SYSTEM`）；`test_ac4_…`：`planner_text_status == "attached"`（實際 `not_generated`：回覆引用的代號不在空的 `kb_excerpts` 中，fail closed） |
| **M2** | 副本的 `vocabulary-v1.json` 中 option 代號 `"LM-03"` 改為 `"LM-93"`（全檔只出現 1 次，其他不變） | **KILLED**：`5 failed, 1 passed` | `test_ac1_the_two_…`：`kinds[ORIGIN_REF]` 的 `KeyError: 'LM-03'`；`test_ac2_…`、`test_ac1_only_…`：`type(outcome) is PlanOutcome`（實際 `PlannerUnavailable`：UNDERSTAND 回覆的 origin 不在詞彙表中）；`test_ac3_…`、`test_ac4_…`：`outcome.result` 的 `AttributeError`（同一原因） |
| **M3** | 副本的 `planner/run.py` 的 `_plan` 刪除 `if ctx.knowledge is not None:` 與其下的 `search` 呼叫（3 行），`excerpts` 恆為 `()` | **KILLED**：`2 failed, 4 passed` | 與 M1 相同的兩處：`system_2 == XK.EXPLAIN_KB_SYSTEM`；`planner_text_status == "attached"`（實際 `not_generated`） |

M3 的失敗也證明副本執行的是副本中的 `src`（repo 中的 `run.py` 沒有改動）。突變後 repository 的 `git status --short` 只有兩個新檔與既有的未追蹤 zip。

## 6. 完整 pytest（AC(8)）

- 執行者：本 Executor；在共用 checkout 的 repo 根目錄執行 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（C-2）。
- Subject：tracked 檔是派工 HEAD `45e094f`，加未追蹤的 `tests/test_kb_integration.py`（SHA-256 見第 8 節）與本 worklog。開始時 HEAD `45e094f`；執行期間另一個 session commit 了 `6ea2dd8`（只改 `docs/governance/records/run/run-20261127-oc1-run7.md`，`git show --name-status` 核對），結束時 HEAD `6ea2dd8`；`git diff --quiet 45e094f -- src tests experiments` 成立。
- 時間：2026-12-04 07:54:06～08:04:22（本機）。
- 結果（摘要行）：**`17235 passed in 613.60s (0:10:13)`**，exit 0；沒有 failed、error 或 skipped。
- `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過：它在 `tests/test_e2_runner.py` 第 2169 行（不是 §6.0 寫的 `tests/test_e2_groups.py`，見 C-4）；包含在上面的完整執行中，另單獨執行一次：`1 passed in 0.87s`。

## 7. 用語（AC(9)、DD-KB-9）

- 本測試的 UNDERSTAND 與 EXPLAIN 回覆是腳本化的 JSON 文字。結果只顯示程式怎麼處理這些回覆，**不是語言模型的行為**，**不是 AB-9 的實際執行，也不是 E2 的結果**；**AB-9 不因本 Ticket 記為 PASS**（AB-9 的實際執行屬 W-LIVE-2）。
- 路線是合成的路線快照（Snapshot Mode、合成的道路名稱 `Synthetic Road 1`、`Synthetic Road 2`），**幾何不是東勢區公所、谷關、武嶺之間的實際道路**；地名只出現在 `free_text` 與詞彙表中。
- 知識庫條目是**公開出處的摘要，不是本專題驗證過的事實**；出處頁面在 L1 取得之後可能改變（NOT VERIFIED）。
- 本測試沒有宣稱任何配速、`ETA_safe`、降雨提醒或折返規則的準確度。

## 8. 不修改（AC(7)）與兩個內容檔

- 本 commit 只含 `tests/test_kb_integration.py`（新）與本 worklog（新）。`git status --short` 在 commit 前只列出這兩個新檔與既有的未追蹤 `docs/review/ui-delta-review-20261120.zip`（沒有 stage）。`src/`、既有測試、`experiments/`、凍結檔沒有任何修改。
- 兩個內容檔在派工 HEAD `45e094f` 與本 commit 的 SHA-256（位元組，未改動）：

| 檔 | SHA-256 |
| --- | --- |
| `src/moto_copilot/kb/content/kb-v1.json` | `02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c` |
| `src/moto_copilot/kb/content/vocabulary-v1.json` | `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66` |

兩值與 DA record 引用的 `02fff4a8…575a1c`、`206d559a…ad66` 一致，也由 `test_ac1_the_two_committed_content_files_are_read_by_kb1` 在執行時對所讀位元組重算。

- `tests/test_kb_integration.py` 的 SHA-256：`2fa8ad91ff91149fcc44259c3ff4b2aa19a3e29477675d42c28e763bba14c1ea`。

## 9. Concerns（給 DA／Reviewer）

- **C-1（AC(1) 的範圍）**：CL-KB-5 允許匯入的 `tests/test_plan_con1.py` 在匯入時讀 repo 中的 `docs/spec/SPEC-001-plan-schema.md` 與三份 `derivation-spec-*.md`；`tests/conftest.py` 在收集時讀合成的 `tests/fixtures/contract_v02/mock_dataset.json`。這些不是新檔的程式開啟的，也不是資料檔（是 Spec 文件與合成 fixture），但字面上「除了這兩個檔與 `tmp_path`，不開啟 repo 中的其他資料檔」若讀成包含匯入時的讀取，就會與 CL-KB-5 允許的匯入衝突。本 Executor 的讀法：該句約束新檔自己開啟的檔；新檔另以測試證明 `start_plan` 執行期間不開啟 repo 中的任何檔。若 DA 的讀法不同，需要 DA 裁決（不修改既有檔即無法避免匯入時的讀取）。
- **C-2（完整 pytest 的指令）**：派工指定 `.venv/Scripts/python.exe -m pytest -q`；本 Executor 執行時多加了 `-p no:cacheprovider`（只停用 `.pytest_cache` 的寫入，不影響收集與結果）。派工者在 clean worktree 的執行是正式的那一次。
- **C-3（共用 checkout）**：完整 pytest 在共用 checkout 執行；執行期間其他 session commit 了 `6ea2dd8`（只動 run record），第 6 節記下開始與結束時的 HEAD。
- **C-4（測試位置的筆誤）**：§6.0 與 CL-KB-5 AC(8) 寫 `tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`；該測試實際在 `tests/test_e2_runner.py`（`test_e2_groups.py` 沒有同名測試）。不影響本 Ticket：它不修改且通過。供 DA 在之後的 clarification 順手更正。

## 10. 剩餘工作

- R1（orch-default §7）；之後 SPEC-KB 的 SIA（SKB-AC1～AC5）與 DA phase acceptance。不由本 Executor 進行。（R1 已完成，見第 11 節。）

## 11. Closure（P8，cycle 1）

依派工者（Run 7 Orchestrator）的 P8 指示寫成；事實引自 Run 7 事件 392～394，HEAD `029bc4b`。本節只改 worklog，沒有修改程式或測試。

**DA 對 concerns 的裁決**（`derivation-spec-kb.md` §18，commit `acc1513`；本 Executor 以 `git grep` 核對 CL-KB-8、CL-KB-9 在該 commit 中存在）：

- C-1 → **CL-KB-8**：本 Executor 的讀法正確。CL-KB-5 AC(1) 只約束新檔自己的程式開啟的檔與情境執行期間開啟的檔；允許匯入的既有模組在匯入時、`conftest.py` 在收集時的讀取不在 AC(1) 內，但 `data/`、`.env` 與環境變數的禁令仍適用。
- C-4 → **CL-KB-9**：凍結位元組的測試 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在 `tests/test_e2_runner.py`；要求不變。
- C-2、C-3：記錄為說明，沒有裁決的需要。
- DA 的指示：`b26a53d` 不需要 targeted correction。

**完整 pytest 的 audit evidence**（事件 393）：派工者在 clean worktree 以 `b26a53d` 執行完整 pytest：**17235 passed**（671 s，Python 3.11.2，worktree 中沒有 `data/`、沒有 `.env`）。這是 audit evidence；第 6 節本 Executor 在共用 checkout 的執行（17235 passed in 613.60s）是 self-verification。

**R1**（事件 394）：

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-90-c1-r1.md`（commit `029bc4b`） |
| SHA-256 | `daf93e358e63d4a957758522eb7fecc48822d40bb2d3bd21cc1a3d152f922169`（本 Executor 以 `git cat-file blob 029bc4b:<path>` 重算，一致） |
| Reviewer | agy，`gemini-4-neon-medium`；BASE `45e094f`，subject `b26a53d` |
| Verdict | **PASS**；blocking 0；non-blocking 1（R1-90-01） |

**派工者的 git 核對**（事件 394）：`b26a53d` 只新增本 Executor 的兩個檔；`45e094f..b26a53d` 沒有 `src/` 或 `experiments/` 的變更；私有檔（`data/`、`.env`、GPX、FIT）的追蹤數是 0。

**R1-90-01（Low，non-blocking）與更正**：第 3 節原寫 `tests/test_kb_integration.py` 有 270 行，錯誤。正確值：**335 行**（`\n` 的數目）、**15,011 位元組**、SHA-256 `2fa8ad91ff91149fcc44259c3ff4b2aa19a3e29477675d42c28e763bba14c1ea`、6 個測試（本 Executor 以 Python 讀檔重算 335 行與 15,011 位元組）。錯誤的原因：當時以 PowerShell 的 `Measure-Object -Line` 計數，它不計空行。第 3 節的該句已做最小更正（270 → 335 行，加位元組數與本節的指向）；其他內容不變。這個數字不影響任何 AC 或測試結果。

**結案**：KB-3 cycle 1 依 orch-default §7 結案（P8）。剩餘的 SPEC-KB SIA 與 DA phase acceptance 不屬本 work item。
