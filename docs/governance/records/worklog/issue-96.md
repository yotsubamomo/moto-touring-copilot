# Worklog — Issue #96（TI-RB-KB7）：DD-KB-7 的 UNKNOWN 規則引用規則（SPEC-KB v1.1）

| 欄位 | 內容 |
| --- | --- |
| Work item | TI-RB-KB7（GitHub Issue #96），SPEC-KB v1.1 唯一的一張 Ticket（單 Ticket fast path），cycle 1 |
| Lane | Formal（`derivation-spec-kb-v1.1.md` 第 3 節；OC-1 Run 7） |
| 高風險類別 | **H-2、H-3、H-4**（DA 在 derivation 第 6 節、第 11 節標示）；H-1 不涉及（第 0 節） |
| 狀態 | **DONE**（self-verification；independent audit R1（兼 SIA）由 Orchestrator 依 Bindings 第 3.7 節派工）。經過：第一次執行時 KB7-AC9、AC11 因 `git worktree add` 失敗而停止（第 6 節，當時狀態 BLOCKED（部分））；Orchestrator 核准以 `%TEMP%` 下的短路徑重做後完成（第 6.1 節） |
| 起點 | branch `oc1-run7-e2`，BASE（派工 HEAD）`60e1e330004bc62277fcd0ccfa57ec7985684a06` |
| Subject | `058b19eebb58a0e421e9f1a0d14817353377b313`（程式與測試的 commit；本 worklog 在之後另一個 commit） |
| 日期 | 2026-12-05（本機時間 `+08:00`） |

## 0. 高風險類別的自我核對（`decision-20261117-high-risk-categories.md` 第 4、5 節；derivation 第 6 節「高風險類別」）

| 類別 | 判定（DA 標示） | Self-verification（不是 audit） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 不涉及 | 沒有碰憑證、端點、model id、`max_tokens`、重試、budget guard 或價格表；`budget.py`、`transport.py` 在 `<BASE>..<subject>` 沒有差異（第 5 節 KB7-AC7）。沒有讀 `.env`，沒有呼叫任何 API |
| H-2 私有騎乘資料與位置（判定 3.2 第 3 項：送給語言模型的 prompt） | **涉及** | 新增的是固定的公開文字（SPEC-KB v1.1 第 5.1 節的一行），不含座標、軌跡、時間或行程內容；`text_problem(EXPLAIN_KB_SYSTEM)` 為空（`test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 通過）；`privacy.py` 沒有差異；私有檔計數 0；測試只用既有的合成資料 |
| H-3 實驗與宣稱的誠信（判定 3.3 第 3、4 項） | **涉及** | 模組說明移除了「W-LIVE-2, NOT RUN」的狀態句，換成 Ticket 指定的不含狀態的句子：只說真實模型是否遵守提示只能由真實 API 的執行顯示、紀錄在治理紀錄中，不宣稱任何真實執行的結果。`explain_kb.py` 不再含「NOT RUN」「W-LIVE-2」（`git grep` 在 subject 上 exit 1，沒有命中）。新增行的用語掃描 0 筆命中（KB7-AC10）。本 worklog、程式說明與測試說明都不宣稱新規則會使模型引用、已改善引用或 AB-9 已完成；腳本化 transport 的測試結果只顯示程式怎麼處理那些回覆 |
| H-4 決策關卡的 fail-closed 語義（周邊：判定 3.4 第 2 項） | **涉及**（依 record 第 4 節第 2 項，無法確定時記為涉及） | 判定程式不改：`steps.py`、`assemble.py`、`run.py`、`types.py` 在 `<BASE>..<subject>` 沒有差異（`git diff --quiet` exit 0）。KB-2 AC(2)～AC(5)、AC(8) 的測試（不在 `kb_excerpts` 的代號 → `not_generated`、`citations` 空；規則 5 拒絕 → `rejected`、`citations` 空；`citations` 只隨 `attached`）沒有修改且通過。新規則的文字檢查：只談 `unknown_rules` 中的規則（EXPLAIN 輸入唯一的規則欄位）；要求「使用相關摘要的內容（可以改寫，但不加入摘要以外的內容）」，與既有的「不得寫出 kb_excerpts 以外的知識或出處」一致；「沒有相關的摘要時不必使用」避免為了引用而使用不相關的摘要；不要求、也不允許改寫或質疑 `plan_status` 與規則結果（v1 的「只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。」與 EXPLAIN 規則「也不改變或質疑主程式的狀態與規則結果」逐字保留並在提示中先出現）；沒有放寬「不寫輸入沒有的數字」「text 中不寫 doc_id」與 600 字元的上限。真實模型在新規則下的行為不在本 Ticket 的範圍內（NOT IN SCOPE） |

## 1. Contract reference

契約鏈：OC-1 → acceptor D-65 → SPEC-KB v1.1（`derivation-spec-kb-v1.1.md` 第 5、6 節，沿用 SPEC-KB v1 `derivation-spec-kb.md`）→ Ticket TI-RB-KB7（Issue #96）。

| 層 | 檔案 | 識別（`git show HEAD:<path>` 位元組的 SHA-256；最後的變更） |
| --- | --- | --- |
| Outcome Contract | `docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Acceptor 授權 | `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`（D-65） | `850edc4f6ef46c348c0af632439ab3a38df0e8a25af3cfef7a26524e70cc8406`（`beb79be`） |
| Spec | SPEC-KB v1.1，`docs/governance/records/decisions/derivation-spec-kb-v1.1.md` | `e6855c231c71878e9ce9a25b7df99dcf937ee976431b63873d868c8aec537eed`（`60e1e33`） |
| Spec（沿用） | SPEC-KB v1，`docs/governance/records/decisions/derivation-spec-kb.md` | `947aea93f83c96b8157ccda94659a69090e809f85d1674883929a2cf26f90660`（`acc1513`） |
| 高風險類別 | `docs/governance/records/decisions/decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md` | `d2f132167cf05001500999851ef56df7a5b5b4ccea8264cb316e62001d11931d`（`e65ed98`） |
| Ticket | GitHub Issue #96 | 派工內容指定：Ticket 本文＝derivation 第 6 節「Issue 內文開始」到「Issue 內文結束」之間的文字，與 Issue #96 相同。本 Executor 依禁令不連網，**沒有以 `gh` 讀取 Issue 核對**；契約以 derivation 第 6 節為準 |

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context，由 Orchestrator 派工。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 (model, effort) 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外，本 Executor 無法讀取自己的 agentId）。
- Bounded assignments：沒有派工。Escalation／替代：沒有。
- 程序紀錄：指令以 PowerShell 在 repo 根目錄執行，沒有 `cd` 進任何子資料夾；Grep 都指定 `docs/`、`src/`、`tests/` 下的路徑；沒有讀、列出或搜尋 `data/` 或 `.env`；沒有讀 repo 外的資料夾（暫存檔只在本 session 的暫存區）；沒有連網、沒有呼叫任何 API 或 LLM、沒有支出；沒有執行 `experiments/` 下的腳本、沒有啟動 Streamlit；沒有 push、沒有動 GitHub Issues。

## 3. Work performed

**程式與測試的 commit（回復集合）**：`058b19eebb58a0e421e9f1a0d14817353377b313`，只含下面兩個檔。

`src/moto_copilot/planner/llm/explain_kb.py`：

- `_KB_RULES` 最後加第六個元素，內容逐字是 SPEC-KB v1.1 第 5.1 節的那一行（與 derivation 第 74 行、第 126 行逐碼位相同，以程式比對）。既有五個元素不改、不移動。
- `_KB_RULES` 的 docstring 改為 Ticket 指定的文字（保持一行，不另外換行，使字串與 Ticket 的文字相同）。
- 模組說明只改兩處：(a) 第 1～2 行改為「(SPEC-KB v1 DD-KB-6 (3); SPEC-KB v1.1 DD-KB-7; Algorithm 1 line 23)」；(b) 「W-LIVE-2, NOT RUN」的狀態句換成 Ticket 指定的句子。換行依既有段落寬度（每行不超過 100 字元，與原段落相同）；第 20 行不變。

`tests/test_planner_kb.py`（只改 AC(6) 區段，第 588 行起到 `def _file_sha256` 之前）：

- `DD_KB_7_TEXT` 改為 v1 的五句接新規則去掉「- 」的那一句（獨立的字串字面值）；docstring 改為引用 SPEC-KB v1.1 第 5.1 節。
- 新增常數 `DD_KB_7_V1_TEXT`、`DD_KB_7_V11_RULE`、`EXPLAIN_KB_SYSTEM_V1_SHA256`、`EXPLAIN_KB_SYSTEM_V11_SHA256`。
- 新增 5 個測試：`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_rule_names_only_fields_that_exist`。「必要的測試」第 1 項的 `DD_KB_7_TEXT == DD_KB_7_V1_TEXT + DD_KB_7_V11_RULE` 寫在第二個測試中。
- 既有測試函式的本體不改。

**提示的雜湊**（UTF-8 位元組的 SHA-256）：

| 值 | SHA-256 | 取得方式 |
| --- | --- | --- |
| BASE 的 `EXPLAIN_KB_SYSTEM`（SPEC-KB v1） | `649f29c95a9bde0114827e04210ad2cac20232f69a07cff25e4f907736b60e33` | 在 BASE（工作目錄等於 BASE 時）以 `PYTHONPATH=src` 匯入 `explain_kb` 計算 |
| v1.1 的 `EXPLAIN_KB_SYSTEM` | `454df82b016c8a2f27b94385fe0f24131d39b13d07ac6c6887a81f534ab4c012` | 先由 BASE 的提示在「- text 中不寫 doc_id。」之後插入「\n」與新規則推算；subject 上的測試以實際匯入的值核對相同 |

## 4. Decisions and assumptions

- `DD_KB_7_TEXT` 寫成獨立的字面值，而不是 `DD_KB_7_V1_TEXT + DD_KB_7_V11_RULE` 的運算結果，等式以測試斷言，使三個常數互相核對。
- `_KB_RULES` 的 docstring 依 Ticket 的文字保持一行（約 125 字元）；Ticket 對換行的指示只針對模組說明。repo 沒有行寬的測試。
- 沒有需要 authority 的決定；沒有發現規格缺口。

## 5. Verification

| AC | 證據 | 結果 |
| --- | --- | --- |
| KB7-AC1 | `git diff --quiet 9fefbb7 60e1e330004bc62277fcd0ccfa57ec7985684a06 -- src app tests pyproject.toml .streamlit` | **exit 0**（BASE 程式等於 B3） |
| KB7-AC2 | `test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_the_rule_names_only_fields_that_exist`、`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`；另以程式比對新規則與 derivation 第 74、126 行逐碼位相同（全形標點 U+FF0C、U+FF08、U+FF09、U+FF1B、U+3002；只有句尾一個「。」；沒有 ASCII 數字、「/」「\」） | 通過 |
| KB7-AC3 | `test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`；BASE 的 SHA-256 見第 3 節 | 通過 |
| KB7-AC4 | `test_ac1_*`（`EXPLAIN_SYSTEM_SHA256`、`PAYLOAD_SHA256_BEFORE`、`EXPLAIN_INPUT_SCHEMA_SHA256`）沒有修改且通過；`test_ac6_v11_the_rule_names_only_fields_that_exist` 斷言新規則不在 `prompts.EXPLAIN_SYSTEM` | 通過 |
| KB7-AC5 | KB-2 AC(2)～AC(5)、AC(8) 的測試沒有修改且通過；`git diff --quiet <BASE> <subject> -- src/moto_copilot/planner/llm/steps.py src/moto_copilot/planner/assemble.py src/moto_copilot/planner/run.py src/moto_copilot/planner/types.py` | 通過；exit 0 |
| KB7-AC6 | `ast.dump` 比對（去掉模組、類別、函式的 docstring 與緊接在指派之後的字串節點，含 `_KB_RULES` 的 docstring）：比對對象是 `git show <BASE>:…` 與 `git show <subject>:…` 的 `explain_kb.py`。結果：直接比對不同；`_KB_RULES` 舊 5 項、新 6 項，前 5 項的 `ast.dump` 相同；移除新 tuple 的最後一個字串元素後兩棵樹相同；頂層敘述數 14／14。`git diff -U0` 的 hunk：`@@ -1,2 +1,2 @@`（模組說明 (a)）、`@@ -21,3 +21,3 @@`（模組說明 (b)）、`@@ -43,0 +44 @@`（新元素）、`@@ -45 +46 @@`（`_KB_RULES` 的 docstring）。匯入：`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast` 與 `test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging` 通過 | 通過 |
| KB7-AC7 | `git diff --name-status <BASE>..<subject>`：`M src/moto_copilot/planner/llm/explain_kb.py`、`M tests/test_planner_kb.py`（本 worklog 在之後另一個 commit）；`git diff --quiet <BASE> <subject> -- experiments src/moto_copilot/planner/llm/prompts.py …/budget.py …/transport.py …/privacy.py src/moto_copilot/kb` **exit 0**；`git diff --name-only 9fefbb7 <subject> -- src app tests pyproject.toml .streamlit` 只有這兩個檔；`test_ac6_the_frozen_llm_files_are_unchanged` 與 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 沒有修改且通過 | 通過 |
| KB7-AC8 | `git diff -U0 <BASE> <subject> -- tests/test_planner_kb.py` 只有兩個 hunk：`@@ -592,2 +592,22 @@`（`DD_KB_7_TEXT` 的最後一行與其 docstring，及新增的常數）與 `@@ -655,0 +676,45 @@`（新增的 5 個測試），都在 AC(6) 區段（subject 的第 588～720 行；`def _file_sha256` 在第 721 行）。刪除的行只有 `DD_KB_7_TEXT` 字面值的最後一行與其 docstring；新增行沒有 `skip`、`xfail`、`pytest.mark` 或 `importorskip` | 通過 |
| KB7-AC9 | 突變 M1～M4（第 6.1 節；第一次執行時 NOT RUN，第 6 節） | 通過：每個突變都使 4 個測試失敗 |
| KB7-AC10 | `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 與 `test_e7_wording_of_the_new_modules` 沒有修改且通過；`git grep -c "NOT RUN"`、`git grep -c "W-LIVE-2"` 對 subject 的 `explain_kb.py` 都 exit 1（沒有命中）；`git diff -U0 <BASE>..<subject>` 新增的 74 行掃描「P90」「百分位」「警特報」「Google」「驗證」「保證」「guarantee」「validated」「PASS」「AB-9」（另加「NOT RUN」「W-LIVE-2」）：**0 筆命中**。本 worklog 以同一組詞（不分大小寫）掃描的命中全部分類如下，沒有違反用語禁令的宣稱：(i) 本列列出的掃描詞本身；(ii) 測試名稱與 pytest 輸出中的「passes」「passed」；(iii) 否定或範圍外的陳述——第 0 節 H-3 列「不宣稱……AB-9 已完成」與第 8 節末「本 Ticket 不使 AB-9 記為 PASS」 | 通過 |
| KB7-AC11 | 回復演練（第 6.1 節；第一次執行時 NOT RUN，第 6 節） | 通過：`revert --no-commit` exit 0，對 B3 的 `git diff --quiet` exit 0，沒有產生 commit |
| KB7-AC12 | targeted 與完整套件見下；私有檔計數 0；兩個檔在 subject 的 blob 是 UTF-8、無 BOM、CR 0 個（`git show <subject>:<path>` 的位元組），`test_lf_line_endings` 通過 | 通過 |

**Targeted 指令**（repo 根目錄；PowerShell 呼叫 `.venv\Scripts\python.exe`，參數與 Ticket 相同）：

| 指令 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q tests/test_planner_kb.py` | `94 passed in 24.56s`（subject 的工作目錄） |
| `.venv/Scripts/python.exe -m pytest -q tests/test_kb_integration.py tests/test_conf_integration.py tests/test_product_cli.py tests/test_app_product_entry.py tests/test_planner_pln5.py tests/test_plan_con1.py "tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"` | `739 passed in 68.91s (0:01:08)` |

**完整套件**（`.venv/Scripts/python.exe -m pytest -q`，主 checkout，工作目錄乾淨，只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）：

| Subject | 摘要行 |
| --- | --- |
| BASE `60e1e33`（工作目錄等於 BASE） | `17377 passed in 646.86s (0:10:46)` |
| Subject `058b19e`（工作目錄等於 subject） | `17382 passed in 637.82s (0:10:37)` |

17382＝17377（BASE）＋5（新增的測試）；0 failed；兩次輸出都沒有 skipped、xfail、xpass 或 warning 的字樣。

**私有檔計數**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數是 **0**（Bash 工具在此環境無法啟動，以 PowerShell 計算同一指令輸出的非空行數，代替 `| wc -l`）。

**限制**：完整套件的正式證據是 Orchestrator 在全新 worktree、全新 venv 的執行（Ticket R1 第 8 項）；本節是 Executor 在主 checkout 與既有 `.venv` 的執行。

## 6. 第一次執行時停止的部分：KB7-AC9、KB7-AC11（當時 NOT RUN；已由第 6.1 節完成）

- 指令：`git -C <repo> worktree add --detach <本 session 暫存區下的 wt_mut> 058b19eebb58a0e421e9f1a0d14817353377b313`
- 結果：**exit 128**。git 回報 `Filename too long`，無法建立 `docs/governance/Minimal_Governance_Reusable_Package_v2.2_2026-10-12b/Minimal_Governance_Reusable_Package_v2.2/` 下的數個檔（暫存區路徑加上這些 repo 內路徑超過 Windows 的路徑長度限制），最後 `fatal: cannot create directory`。
- 狀態核對：`git worktree list` 沒有這個 worktree（沒有被註冊）；暫存路徑不存在；`git worktree prune -v` 沒有移除任何項目；主 checkout 不受影響（`git status --short` 只有原本未追蹤的 zip）。列出的其他 worktree 是先前就存在的，本 Executor 沒有動它們。
- 依派工內容「`git worktree add` 或 `cd` 失敗就停止並先回報」，本 Executor **沒有**改用較短的路徑、`core.longpaths` 或其他複本方式重試，也沒有探測任何其他路徑。
- 需要的決定（派工者，Orchestrator）：是否允許以較短的 repo 外暫存路徑（例如 `%TEMP%` 下的短目錄名，與既有 worktree 的形式相同）或單次指令的 `git -c core.longpaths=true worktree add` 重做 KB7-AC9 與 KB7-AC11。這是執行環境的問題，不是規格缺口，不需要 Design Authority。

### 6.1 重做：KB7-AC9、KB7-AC11（Orchestrator 核准，2026-12-05）

**核准的內容**（Orchestrator 以訊息續派同一個 Executor）：環境問題、不是規格缺口；以 `%TEMP%` 下的短路徑 `%TEMP%\kb7mut`、`%TEMP%\kb7rev` 建立 worktree，指令 `git -C <repo> -c core.autocrlf=false worktree add --detach <path> <commit>`；不在 repo 的設定中設 `core.longpaths`；不碰 Orchestrator 同時使用中的 `%TEMP%\fs96`；不 `cd` 進 worktree；再次失敗就停止；結束時 `git worktree remove --force` 並確認 `git worktree list` 不再列出。

**KB7-AC9 突變**

- Worktree：`git -C <repo> -c core.autocrlf=false worktree add --detach %TEMP%\kb7mut 058b19eebb58a0e421e9f1a0d14817353377b313`，exit 0；`git -C %TEMP%\kb7mut rev-parse HEAD` 是 `058b19e…`，工作目錄乾淨。
- 做法：一個暫存區的 Python 腳本依序把 `%TEMP%\kb7mut\src\moto_copilot\planner\llm\explain_kb.py` 改成各突變的內容（以 `_KB_RULES = (` 到 `)` 之間的六行定位），每次執行 `.venv\Scripts\python.exe -m pytest -q -rf -p no:cacheprovider --rootdir %TEMP%\kb7mut -c %TEMP%\kb7mut\pyproject.toml %TEMP%\kb7mut\tests\test_planner_kb.py`（`pythonpath = ["src"]` 依 worktree 的 `pyproject.toml`，匯入的是 worktree 的 `src`；`PYTHONPATH` 未設定），最後寫回原本的位元組，`git -C %TEMP%\kb7mut status --short` 為空。M0 是未突變的對照。M1 在 worktree 中失敗而主 checkout 的檔沒有改，表示測試確實使用 worktree 的程式。
- 每個突變的 `git diff --numstat` 都只有 `explain_kb.py` 一個檔。

| 突變 | 改動 | 結果 | 失敗的測試（`tests/test_planner_kb.py`） |
| --- | --- | --- | --- |
| M0（對照） | 沒有 | exit 0，`94 passed` | — |
| M1 | 刪除 `_KB_RULES` 的第 6 項 | exit 1，`4 failed, 90 passed` | `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first` |
| M2 | 第 6 項的「不必使用」改為「必須使用」 | exit 1，`4 failed, 90 passed` | `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word` |
| M3 | 第 2 項刪除「；沒有使用就不放」 | exit 1，`4 failed, 90 passed` | `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first` |
| M4 | 第 6 項移到 `_KB_RULES` 的第一項 | exit 1，`4 failed, 90 passed` | `test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_prompt_bytes_are_pinned`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first` |

**KB7-AC11 回復演練**

- Worktree：`git -C <repo> -c core.autocrlf=false worktree add --detach %TEMP%\kb7rev 25e1af7e817e507b00948abce65fc7ce394f0150`，exit 0（當時的 branch HEAD：subject 加上只改紀錄的 worklog commit，程式等於 subject）。
- 回復集合（由新到舊）：`058b19eebb58a0e421e9f1a0d14817353377b313`（只有這一個 commit）。

| 起點 | 指令 | exit code |
| --- | --- | --- |
| `25e1af7`（branch HEAD） | `git -C %TEMP%\kb7rev revert --no-commit 058b19eebb58a0e421e9f1a0d14817353377b313` | **0** |
| 同上 | `git -C %TEMP%\kb7rev diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` | **0** |
| `058b19e`（subject；同一 worktree 內 `reset --hard` 後 `checkout --detach 058b19e…`） | `git -C %TEMP%\kb7rev revert --no-commit 058b19eebb58a0e421e9f1a0d14817353377b313` | **0** |
| 同上 | `git -C %TEMP%\kb7rev diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` | **0** |

- 兩次的 `rev-parse HEAD` 在 revert 前後相同（沒有產生 commit）；`status --short` 只有暫存區中的 `M src/moto_copilot/planner/llm/explain_kb.py`、`M tests/test_planner_kb.py`。
- 主 checkout 不受影響：HEAD 仍是 `25e1af7…`，`git status --short` 只有原本未追蹤的 zip。

**清理**：`git -C <repo> worktree remove --force %TEMP%\kb7rev` exit 0；`git -C <repo> worktree remove --force %TEMP%\kb7mut` exit 0；之後 `git worktree list` 不再列出這兩個 worktree，兩個路徑都不存在。`%TEMP%\fs96` 與其他 `ag*` worktree 沒有被碰。

## 7. Audit status

- Formal：R1 必要，並兼作 SPEC-KB v1.1 的 Spec Integration Audit（derivation 第 6 節「R1」；Bindings 第 5 節）。由 Orchestrator 依 Bindings 第 3.7 節派工；尚未派工。
- 本 worklog 的核對都是 self-verification，不是 audit。

## 8. Remaining work

| 項目 | 負責者 | 下一步 |
| --- | --- | --- |
| KB7-AC9、KB7-AC11 | Executor | 已完成（第 6.1 節） |
| 完整套件的正式證據 | Orchestrator | 全新 worktree、全新 venv |
| R1（兼 SIA） | Orchestrator（TI-AGY-VERSION 之後派 agy） | — |

**回復集合**（G-RB；derivation 第 5.3 節）：`058b19eebb58a0e421e9f1a0d14817353377b313`（只含 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`）。本 worklog 不在回復集合內。

本 Ticket 不使 AB-9 記為 PASS；真實模型在新規則下的行為只能由 W-LIVE-4 的真實執行回答，不在本 Ticket 的範圍內。

## 9. P8：R1 結果與結案狀態（Orchestrator 續派，2026-12-05）

- **R1（兼 SPEC-KB v1.1 的 Spec Integration Audit）**：agy，record `docs/governance/records/audit/issue-96-c1-r1.md`（commit `0ff3580`，run record 事件 450）。Record 的結論：`Verdict: PASS`；Blocking findings 0 項，Non-blocking findings 0 項；開頭明寫「本 record 同時是 Spec Integration Audit」。這是 Reviewer 自己的 record，本 Executor 只引用、沒有改寫。
- **Targeted correction**：沒有 finding，所以沒有要修正的項目，也沒有新的程式 commit。
- **派工者的完整套件 `fs96`**（Orchestrator 提供的結果，本 Executor 沒有重跑）：在 `058b19e` 上、全新 worktree、全新 venv（Python 3.11.2），`17382 passed`，exit 0；與第 5 節 Executor 在主 checkout 的通過數相同。
- **最終 audit subject（程式）**：`058b19eebb58a0e421e9f1a0d14817353377b313`。之後的 commit（`25e1af7`、`2d142b0`、`f9cccc1`、`0ff3580` 與本 worklog commit）只改 record-only paths（Bindings 第 7 節）；`git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit` 在本節寫入前 exit 0。回復集合不變（第 8 節）。
- **狀態**：本 work item 的實作與 self-verification 已完成，R1 closure 為 PASS；**結案待 Orchestrator 的 §8.1 區塊**。SPEC-KB v1.1 phase acceptance、B4 的確認、W-LIVE-4 與 G-RB 不屬本 work item。
