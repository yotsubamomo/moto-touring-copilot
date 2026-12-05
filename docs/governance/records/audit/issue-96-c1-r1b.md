# Independent Audit Record — Issue #96（TI-RB-KB7，SPEC-KB v1.1，R1b，Cycle 1）

**本 record 同時是 Spec Integration Audit**（SPEC-KB v1.1，單 Ticket fast path，治理 §4.4、§4.7，派工時指定）。

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-KB v1.1（`docs/governance/records/decisions/derivation-spec-kb-v1.1.md` §2、§5～§8）及其沿用之 SPEC-KB v1（`derivation-spec-kb.md`、`decision-20261204-spec-kb-phase-acceptance.md`）→ `decision-20261205-ti-j-rb.md` §4 → acceptor D-65（`decision-20261127-acceptor-authorizations.md`，Run 7 事件 447）→ GitHub Issue #96（`TI-RB-KB7`，內文 UTF-8 SHA-256 `c72f15511b601befedd5b54e42374aac638d2e38797275586c4e0c87cf0bd6c4`，等於 derivation §6 填入 BASE `60e1e33`） |
| 受審 Subject | 專用 git worktree detached HEAD（受審終點 **`2d142b0`**）；BASE **`60e1e33`**（SPEC-KB v1.1 derivation commit）；B3 **`9fefbb7`**。受審三個 commits：**`058b19e`**（回復集合，僅 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`）、`25e1af7` 與 `2d142b0`（僅 `docs/governance/records/worklog/issue-96.md`）。註：本 worktree HEAD 晚於 `2d142b0`（之後僅 record-only commits，非受審範圍），其程式檔（`src`、`app`、`tests`、`pyproject.toml`、`.streamlit`、`experiments`）等於 `058b19e`（派工者證據）；本 sandbox 無法存取 `.git`，git 相關核對採派工者證據（§2.2、§6.2 NV-1） |
| Audit 種類與輪次 | **Ticket R1 of #96（redispatch R1b under R-PR）and Spec Integration Audit of SPEC-KB v1.1，cycle 1**（Formal，單 Ticket fast path）。起因：前次 R1 因派工者複製 record 程序未先比對 SHA-256 而不可用（派工者程序缺口，非 Executor 或前次 Reviewer 之 finding），依 R-PR 全新獨立重審。**本 record 不將 AB-9、OC-1、E1 Lite、E2 或產品記為 PASS，亦不評論真實模型是否會引用（NOT IN SCOPE）** |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Project Bindings m8／m9 §3.3 O-7） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 453（另參考事件 30、440～449；未讀取事件 450 及之後內容） |
| 高風險類別 | 涉及 **H-2、H-3、H-4**；H-1 不涉及（`decision-20261117-high-risk-categories.md` §3～§5；derivation §6、§11） |
| 日期 | 2026-12-05 |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context independence 四項 properties（治理 §2.3；Bindings §3.3、§5）

1. **Independent context**：本審查於全新啟動之 agy 對話（`--new-project`）中獨立執行；未讀取 `docs/governance/records/audit/issue-96-c1-r1.md`、`docs/governance/records/decisions/decision-20261205-spec-kb-v1.1-phase-acceptance.md` 或 run record 事件 450 及之後之任何內容。（透明揭露：讀取 `docs/governance/records/worklog/issue-96.md` 時以 `EndLine=250` 讀取 §0～§8，因全檔共 175 行而一併顯示第 169～175 行之 §9；本審查者完全忽略該段，所有判斷均獨立由契約、原始碼、測試與本審查者自行執行之檢查得出。）
2. **Verifiable binding**：依 Project Bindings m8／m9（run record 事件 30），agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 453）之 session-level binding 證據由派工者於本審查返回後依 Bindings §3.3 (3) 核對並記入 run record；**本審查者記為 NOT VERIFIED（pending dispatcher，見 §6.2 NV-3）**。
3. **Autonomous access**：本審查者僅讀取本專用 worktree 內之追蹤檔案，並以 worktree 內 `.venv` 於前景執行目標 pytest、獨立驗證腳本與暫存副本突變測試；未讀取、列出或搜尋 worktree 以外任何路徑（pytest `--basetemp` 與暫存驗證／突變腳本均僅置於本審查者自己的 agy scratch 目錄），未接觸 `data/` 或 `.env`（本 worktree 不含 `data/` 與 `.env`），未執行 `experiments/` 任何腳本，未啟動 Streamlit，未連網或呼叫 GitHub／LLM API。
4. **Self-written record**：本 record（`docs/governance/records/audit/issue-96-c1-r1b.md`）由本審查者親自寫入，為本 worktree 內唯一新增之檔案，未修改、stage 或 commit 任何其他檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 449，`gov-executor`（`agent-aebad47699a9f9b7f`，觀測 `('claude-opus-5-5', 'high')` 152 則，單一組合；正式 binding 核對由派工者記入 run record，不在本審查範圍內）。
- **Primary Independent Reviewer（本審查）**：agy，`gemini-4-neon-medium`（Gemini 4 Neon (Medium)；本次派工事件 453 之 session-level binding 證據待派工者核對並記入 run record）。
- **判定**：**no model diversity claim**（本審查者無法於 sandbox 內獨立核對本次派工之 runtime binding 紀錄，在派工者完成核對前不作 model diversity 宣稱）。

---

## 2. 審查範圍、實測檢查與派工者證據

### 2.1 本審查者自行執行之檢查與指令

依 tool-use notes，本審查者**未執行**完整 pytest 套件與 `tests/test_app_*.py`（因 agy sandbox 封鎖 loopback 使 AppTest 無法完成，且先前 agy session 執行完整套件曾停滯；完整套件證據由派工者於乾淨 worktree、全新 venv 獨立執行提供，見 §2.2）。所有 pytest 指令均於前景執行並加上 `-p no:cacheprovider --basetemp=<agy scratch 暫存目錄>`：

| # | 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- | --- |
| T-1 | 目標測試套件（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt_run1 tests/test_planner_kb.py tests/test_kb_integration.py tests/test_planner_pln5.py tests/test_plan_con1.py` | **710 passed, 10 failed（18.63s）**：全部 10 筆失敗均為 `test_lf_line_endings`（`test_planner_kb.py` 3 筆、`test_planner_pln5.py` 7 筆），因 `pln2._git("ls-files", ...)` 在 sandbox 內無法存取主儲存庫 `.git` 回傳 exit 128；**全部 710 個功能與不變量測試全數通過**（含 `tests/test_planner_kb.py` 91/91 非 git 測試與 `tests/test_kb_integration.py` 全數通過） |
| T-2 | 目標測試套件（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt_run2 tests/test_planner_kb.py tests/test_kb_integration.py tests/test_planner_pln5.py tests/test_plan_con1.py` | **710 passed, 10 failed（16.00s）**：0 xfailed、0 xpassed、0 skipped；失敗與 T-1 完全相同（皆為 sandbox `.git` 限制） |
| T-3 | 額外目標測試（`test_conf_integration.py`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt_run3 tests/test_conf_integration.py ...` | 執行逾 300s 停滯（AppTest／loopback 於 sandbox 被封鎖）後主動中止；`tests/test_conf_integration.py` 記為 **NOT RUN（NV-2）** |
| T-4 | CLI 與凍結提示位元組測試 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt_run4 tests/test_product_cli.py "tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"` | **exit 0：`67 passed in 21.32s`**（0 failed、0 xfailed、0 xpassed、0 skipped） |
| C-1 | xfail／skip 標記掃描 | `<scratch>\verify_kb7.py`（正規式掃描 `test_planner_kb.py`、`test_kb_integration.py`、`test_planner_pln5.py`、`test_plan_con1.py`、`test_product_cli.py`） | **0 筆 pytest `xfail`／`skip`／`skipif`／`importorskip` 標記**（`test_planner_pln5.py:479,485,487` 的 3 筆命中皆為 AST 函式內區域變數 `skip = set()`） |
| C-2 | 新規則逐碼位比對（KB7-AC2） | `<scratch>\verify_kb7.py` 比對 `explain_kb._KB_RULES[5]` 與 `derivation-spec-kb-v1.1.md:74`（§5.1） | **逐碼位完全一致**（長度 147 字元，`[ord(c)]` 全等）；`_KB_RULES` 長度 6；標點為 `U+0020`、`U+3002`（僅句尾 1 個「。」）、`U+FF08`、`U+FF09`、`U+FF0C`、`U+FF1B`；0 個 ASCII 數字；不含 `/`、`\`、`\n` |
| C-3 | `EXPLAIN_KB_SYSTEM` 與凍結檔 SHA-256 重算（KB7-AC3、AC4、AC7） | `<scratch>\verify_kb7.py` 匯入 `explain_kb`、`prompts` 自行重算 | (1) v1.1 `EXPLAIN_KB_SYSTEM` SHA-256＝`454df82b016c8a2f27b94385fe0f24131d39b13d07ac6c6887a81f534ab4c012`（與 `EXPLAIN_KB_SYSTEM_V11_SHA256` 相同）；(2) 移除 `"\n" + _KB_RULES[5]` 後之 UTF-8 SHA-256＝`649f29c95a9bde0114827e04210ad2cac20232f69a07cff25e4f907736b60e33`（與 `EXPLAIN_KB_SYSTEM_V1_SHA256` 及 worklog §3 BASE 雜湊完全一致）；(3) `prompts.EXPLAIN_SYSTEM` SHA-256＝`627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3`（與 `EXPLAIN_SYSTEM_SHA256` 一致），且新規則不在其中；(4) `prompts.py`、`experiments/e2/prompts.py`、`budget.py`、`transport.py`、`privacy.py`、`kb-v1.json`、`vocabulary-v1.json` 全部 7 檔 SHA-256 與凍結值完全相符 |
| C-4 | UTF-8／無 BOM／LF、AST 與 docstring 核對（KB7-AC6、AC10、AC12） | `<scratch>\verify_kb7.py` | (1) `explain_kb.py`（4,738 bytes）、`tests/test_planner_kb.py`（48,934 bytes）、`worklog/issue-96.md`（24,024 bytes）皆為有效 UTF-8、無 BOM、CR＝0（純 LF）；(2) `explain_kb.py` 頂層敘述 20 個（含 6 個字串文件節點；去除 docstring 後 14 個），不含 `"NOT RUN"` 與 `"W-LIVE-2"`，`_KB_RULES` docstring（L46）與模組說明 (a)、(b) 與 Ticket §6 指定文字逐字相符 |
| C-5 | H-2／H-3 用語與隱私掃描（KB7-AC10） | `<scratch>\verify_kb7.py`（掃描 `explain_kb.py`、`test_planner_kb.py` AC(6) L588–720、`worklog/issue-96.md` §0–§8 L1–168） | `text_problem(EXPLAIN_KB_SYSTEM) == False`；`explain_kb.py` 0 筆敏感詞命中；`test_planner_kb.py` L588–720 僅 L666 既有函式名含 `passes`；`worklog/issue-96.md` L1–168 共 18 行命中均屬掃描詞列舉、pytest 輸出 `passed`、第一次 NOT RUN 紀錄或否定句（L19「不宣稱……AB-9 已完成」、L167「本 Ticket 不使 AB-9 記為 PASS」），0 筆違規宣稱；座標／使用者路徑／`sk-ant-`／`CWA-` 金鑰皆 **0 筆** |
| C-6 | 獨立突變測試 M0～M6（KB7-AC9） | `<scratch>\run_mutations.py` 複製 `src/` 至 `<scratch>\mut_src`（以 `PYTHONPATH` 與 `-o pythonpath=` 確認匯入暫存副本，排除 `test_lf_line_endings` 執行 `tests/test_planner_kb.py`，結束後移除副本） | **M0（對照）**：exit 0，`91 passed, 3 deselected`；**M1**（刪第 6 項）：exit 1，4 failed；**M2**（第 6 項「不必使用」→「必須使用」）：exit 1，4 failed；**M3**（第 2 項刪「；沒有使用就不放」）：exit 1，4 failed；**M4**（第 6 項移至第 1 項）：exit 1，4 failed；**M5（審查者自加：第 6 項 `unknown_rules`→`rule_results`）**：exit 1，4 failed；**M6（審查者自加：第 6 項尾端多加一句「多加一句。」）**：exit 1，4 failed。M1～M4 失敗測試名稱與 worklog §6.1 完全吻合 |

### 2.2 派工者提供之主 checkout 證據（記錄為派工者證據，非本審查者自行驗證）

- `git diff --name-status 60e1e33..2d142b0`：`A docs/governance/records/worklog/issue-96.md`、`M src/moto_copilot/planner/llm/explain_kb.py`、`M tests/test_planner_kb.py`（恰好允許的三個路徑）。
- `git show --stat 058b19e`：`src/moto_copilot/planner/llm/explain_kb.py | 13`、`tests/test_planner_kb.py | 69`（2 files, 74 insertions, 8 deletions）。
- `git diff --quiet 60e1e33 058b19e -- experiments src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py src/moto_copilot/kb app pyproject.toml .streamlit`：exit 0。
- `git diff --name-only 9fefbb7 058b19e -- src app tests pyproject.toml .streamlit`：僅上述兩個檔。
- `git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit experiments`（審查 worktree HEAD）：exit 0。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`：**0**。
- 受審三個 commits 之 commit message：首行 en-dash，無 Claude 標記。
- 完整 pytest 套件：派工者乾淨 worktree、全新 venv（Python 3.11.2）`fs96` on `058b19e`：**`17382 passed`**（exit 0，647 s）；對照 Executor 主 checkout BASE `60e1e33` `17377 passed` 與 subject `058b19e` `17382 passed`（＋5 個新測試）。

---

## 3. KB7-AC1～KB7-AC12 逐條核對與 Executor 附註判斷

| AC | 條件摘要 | 核對證據與判斷 | 狀態 |
| --- | --- | --- | --- |
| **KB7-AC1** | 前提：BASE 程式等於 B3（`9fefbb7`） | `worklog/issue-96.md:9,76` 記錄 BASE `60e1e330004bc62277fcd0ccfa57ec7985684a06` 與 `git diff --quiet 9fefbb7 <BASE> -- src app tests pyproject.toml .streamlit` exit 0；派工者事件 449 與 §2.2 確認相對 B3 僅有 `explain_kb.py` 與 `tests/test_planner_kb.py`（git 採派工者證據，NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC2** | 新規則逐字、`_KB_RULES` 6 項、前 5 項不變 | `src/moto_copilot/planner/llm/explain_kb.py:38-45`；C-2 逐碼位比對 `actual_rule == derivation §5.1`（L74）全等，前 5 項逐字同序；T-1／T-2 中 `test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`（`test_planner_kb.py:676-686`）、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`（L689-696）、`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`（L634-639）全數通過 | **成立** |
| **KB7-AC3** | 新規則僅一次於「- text 中不寫 doc_id。」後與 Schema 前；移除後等於 BASE SHA-256；v1.1 SHA-256 釘住 | `explain_kb.py:77-82`；`test_planner_kb.py:608-613,676-706`；C-3 獨立重算移除 `"\n" + _KB_RULES[5]` 後 SHA-256＝`649f29c9…60e33`＝`EXPLAIN_KB_SYSTEM_V1_SHA256`，v1.1 SHA-256＝`454df82b…4c012`＝`EXPLAIN_KB_SYSTEM_V11_SHA256`；T-1／T-2 全部通過 | **成立** |
| **KB7-AC4** | 沒有知識庫時位元相同（DD-KB-6 (3)） | `test_planner_kb.py:200-267`（AC(1) 測試，含 `EXPLAIN_SYSTEM_SHA256`、`PAYLOAD_SHA256_BEFORE`、`EXPLAIN_INPUT_SCHEMA_SHA256`）與 L709-718（`DD_KB_7_V11_RULE not in PR.EXPLAIN_SYSTEM`）於 T-1／T-2 全數通過；C-3 獨立重算 `EXPLAIN_SYSTEM` SHA-256 吻合且不含新規則 | **成立** |
| **KB7-AC5** | fail closed 與出處不變（DD-KB-6 (4)、(5)；AS-4） | `test_planner_kb.py:271-585`（AC(2)～AC(5)）與 L827-888 於 T-1／T-2 全數通過；`steps.py:353`、`assemble.py:676-753`、`run.py:613-620` 接縫完好；派工者證據確認 `steps.py`、`assemble.py`、`run.py`、`types.py` 無差異（NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC6** | `explain_kb.py` AST 差異僅 `_KB_RULES` 多一項；模組說明只改兩處；匯入不變 | `explain_kb.py:1-24,38-46`；C-4 確認模組說明 (a)、(b) 與 `_KB_RULES` docstring 逐字符合 §6，頂層敘述去除 docstring 後 14 個；T-1／T-2 中 `test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast`（L760-765）與 `test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging`（L785-792）全數通過；worklog §5 記錄 AST 比對與 4 個 hunk（git diff 採派工者證據，NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC7** | 檔案範圍、回復集合只含 2 檔、凍結檔不變 | 派工者證據（§2.2）：`60e1e33..2d142b0` 僅 3 檔，`058b19e` 僅 2 檔，凍結與禁止路徑 `git diff --quiet` exit 0；C-3 獨立核對 5 個凍結 LLM 檔與 2 個 KB 內容檔 SHA-256 全數吻合；T-1／T-4 中 `test_ac6_the_frozen_llm_files_are_unchanged`（`test_planner_kb.py:734-738`）與 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過 | **成立**（git 採派工者證據） |
| **KB7-AC8** | `tests/test_planner_kb.py` 只改 AC(6) 區段；既有測試本體不改；無 skip／xfail | `test_planner_kb.py:588-720`（`def _file_sha256` 在 L721）：僅更新 `DD_KB_7_TEXT` 與其 docstring，新增 `DD_KB_7_V1_TEXT`、`DD_KB_7_V11_RULE`、`EXPLAIN_KB_SYSTEM_V1_SHA256`、`EXPLAIN_KB_SYSTEM_V11_SHA256` 與 5 個 `test_ac6_v11_*` 測試，既有測試本體均保留；C-1 確認 0 筆 skip／xfail 標記 | **成立** |
| **KB7-AC9** | 突變 M1～M4 各使至少一測試失敗 | worklog §6.1 記錄 M1～M4 各殺 4 個測試；本審查者於 C-6 獨立重跑 M0～M4（並另加 M5、M6），M0 通過（91/91 非 git 測試），M1～M6 各殺 4 個測試且暫存副本已清理 | **成立** |
| **KB7-AC10** | 用語、LM-6、`explain_kb.py` 不再含 NOT RUN／W-LIVE-2 | T-1／T-2 中 `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules`（L666-673）與 `test_e7_wording_of_the_new_modules`（L815-822）通過；C-4／C-5 確認 `explain_kb.py` 不含 `"NOT RUN"`／`"W-LIVE-2"`，且 `explain_kb.py`、`test_planner_kb.py` AC(6) 與 `worklog/issue-96.md` §0–§8 均 0 筆違規用語宣稱 | **成立** |
| **KB7-AC11** | 回復演練（G-RB） | `worklog/issue-96.md:135-150` 與事件 449 記錄於 `%TEMP%\kb7rev`（由 `25e1af7` 與 `058b19e` 分別測試）執行 `revert --no-commit 058b19e` exit 0、`diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` exit 0、未產生 commit 且已移除 worktree；回復集合僅含 `058b19e`（2 檔）（本審查者因 sandbox 限制未自行執行 git worktree，採紀錄與派工者證據，NV-1） | **成立**（git 採紀錄與派工者證據） |
| **KB7-AC12** | 測試與 release gate（targeted、完整套件、私有檔計數 0、UTF-8／無 BOM／LF） | Targeted：T-1／T-2（710 passed；10 `test_lf_line_endings` 因 sandbox git 限制）、T-4（67 passed）；完整套件：派工者 `fs96` on `058b19e` `17382 passed`（exit 0，647s）＝BASE `17377`＋5 新測試，0 failed／skipped／xfail；私有檔計數 0（派工者證據）；C-4 確認受改檔皆 UTF-8、無 BOM、CR＝0 | **成立**（完整套件與 git 採派工者證據） |

### 3.1 對 Executor 兩項附註之獨立判斷

1. **AC9／AC11 先因長路徑停止、後經 Orchestrator 核准改用 `%TEMP%` 短路徑重做**（`worklog/issue-96.md` §6、§6.1；事件 449）：符合 Ticket「`git worktree add` 失敗就立即停止」之禁令，未擅改 `core.longpaths` 或繞過規則；Orchestrator 判定為環境問題並核准短路徑重做、結束後清理完畢，**非 finding**。
2. **`_KB_RULES` docstring 保持單行（約 125 字元）**（`explain_kb.py:46`；`worklog/issue-96.md` §4）：內容與 Ticket §6 指定文字逐字一致；Ticket 對換行寬度之指示僅針對模組說明（「其他文字不改；換行依既有的段落寬度」），repo 亦無行寬測試，**非 finding**。

---

## 4. 高風險類別核對（`decision-20261117-high-risk-categories.md` §5）

- **H-1（憑證、機密與付費呼叫）**：**不涉及**。未觸及憑證、端點、`budget.py`、`transport.py` 或任何 API 呼叫（C-3 凍結檔雜湊相符；派工者 diff 確認）。
- **H-2（私有騎乘資料與位置；涉及）**：新增文字為固定公開提示（SPEC-KB v1.1 §5.1），不含座標、軌跡或行程內容；`text_problem(EXPLAIN_KB_SYSTEM) == False`（C-5），`test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 通過（T-1／T-2）；`privacy.py` 未變更（C-3）；私有檔計數 0（派工者證據，NV-1）；所有測試均為合成資料；worklog §0–§8 隱私掃描 0 命中（C-5）。**符合 §5 最低核對要求。**
- **H-3（實驗與宣稱的誠信；涉及）**：`explain_kb.py` 已移除過時之 `"W-LIVE-2, NOT RUN"` 狀態句（C-4），換為 Ticket 指定之無狀態敘述（L20–23：「Whether a real model follows this prompt is shown only by runs with the real API, which are recorded in the governance records and not in this module; results with a scripted transport show what the program does with those replies only.」）；`explain_kb.py`、`test_planner_kb.py` AC(6) 與 `worklog/issue-96.md` §0–§8 均無宣稱新規則使模型引用、已改善引用或 AB-9 已完成，亦未將腳本化 transport 結果寫成語言模型行為或 E1 Lite／E2 結果（C-5）。**符合 §5 最低核對要求。**
- **H-4（決策關卡的 fail-closed 語義；涉及）**：
  - **程式與測試**：`steps.py`、`assemble.py`、`run.py`、`types.py` 未修改（派工者證據）；DD-KB-6 (4)、(5) 與規則 5 關卡測試（`test_planner_kb.py` AC(2)～AC(5) L271–585、`tests/test_planner_pln5.py`、`tests/test_plan_con1.py`）未修改且全數通過（T-1／T-2）。
  - **新規則文字語義審查**：新規則為「- 說明 `unknown_rules` 中的規則時，若 `kb_excerpts` 中有與該規則相關的摘要（摘要說明的是該規則的資料或原因），要在說明中使用相關摘要的內容（可以改寫，但不加入摘要以外的內容），並把用到的摘要的 `doc_id` 放進 `cited_doc_ids`；沒有相關的摘要時不必使用。」經獨立判斷：(1) 範圍嚴格限於 `unknown_rules`（EXPLAIN 唯一規則輸入欄位），不要求也不誘導 Planner 改寫或質疑 `plan_status` 或任何規則結果；(2)「（可以改寫，但不加入摘要以外的內容）」與「沒有相關的摘要時不必使用」屬收緊條件，與先前逐字保留之「只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。」（`explain_kb.py:41`）、「只說明輸入的 plan_status，不寫狀態以外的結論，也不改變或質疑主程式的狀態與規則結果。」（`prompts.py:258`）、「不寫輸入沒有的數字」（`prompts.py:264`）、「text 中不寫 doc_id。」（`explain_kb.py:43`）皆無衝突；(3) 即使真實模型輸出違反規則 5 或引用未送出之 `doc_id`，`steps.py:353` 與 `assemble.py:676-753` 之 fail-closed 關卡仍完全有效。**符合 §5 最低核對要求。**

---

## 5. Spec Integration Audit — SPEC-KB v1.1（治理 §4.7 五個範圍與 SKB11-AC1～AC7）

**本 record 同時是 SPEC-KB v1.1 之 Spec Integration Audit**（單 Ticket fast path，Bindings §5；derivation §3、§8.1）。

### 5.1 治理 §4.7 五個範圍結論

1. **範圍 (i) 跨 Ticket invariants（KB-1～KB-3 與本 Ticket 的接縫）**：
   - 檢索：`planner/run.py:613-620` 僅在 `ctx.knowledge is not None` 時以 `kb_query.query_terms` 呼叫 `kb.store.search`；`kb/`（`kb-v1.json`、`vocabulary-v1.json`）位元不變（C-3）。
   - `kb_excerpts` 與提示切換：`planner/llm/steps.py:129-131,217-234` 在有 `kb_excerpts` 時使用 `explain_kb.EXPLAIN_KB_SYSTEM` 與 `EXPLAIN_KB_INPUT_SCHEMA`／`EXPLAIN_KB_OUTPUT_SCHEMA`，無摘要時位元組與 KB-2 前完全一致（KB7-AC4）。
   - `cited_doc_ids` 核對與出處附掛：`steps.py:353` 與 `assemble.py:676-715` 雙重核對引用代號必屬已送出之 `kb_excerpts`（否則 fail closed 為 `not_generated`、`citations=[]`）；`assemble.py:719-753`（`rule5_gate`）確保 `citations` 僅隨通過規則 5 且 `planner_text_status == "attached"` 之說明出現（DD-KB-6 (4)、(5)）。接縫完整無回歸（T-1／T-2 通過）。
2. **範圍 (ii) Spec 層級 AC（SKB11-AC1～AC7）與 §7 分配**：詳見 §5.2（全部成立）與 §5.3（SKB11-AC6 全部 derived Specs 分配涵蓋表，0 缺口）。SPEC-KB v1.1 分配到的 AB-9（v1 全部＋DD-KB-7 v1.1 提示，不含實際執行）、AB-2（沿用 v1 未修改）、AB-10（NFR1 出處可追溯與 fail closed）、AB-13（pytest、本 SIA、全部 Specs 覆蓋核對）均有對應證據；§8.1 明列之已知不涵蓋項（AB-9 實際執行、真實模型是否引用、v1 PA §3 NOT COVERED 1～6、文件同步、AB-12 在 B4 重跑）**不記為已涵蓋**。
3. **範圍 (iii) 整合行為**：
   - `tests/test_kb_integration.py`：於 T-1／T-2 在 v1.1 提示下全數通過（含真實 `kb-v1.json`、`vocabulary-v1.json` 載入與端到端腳本化規劃）。
   - `tests/test_product_cli.py`：於 T-4 全數通過（66 tests＋1 frozen prompt test＝67 passed）。
   - `tests/test_conf_integration.py` 與 `tests/test_app_product_entry.py`：因 AppTest／loopback 在 sandbox 受限，本審查者記為 NOT RUN（NV-2），由派工者於 `058b19e` 乾淨 worktree／全新 venv 之完整套件 `fs96`（`17382 passed`，exit 0）承載。
4. **範圍 (iv) 最終 subject 的 verification 與 audit coverage**：受審最終 subject `2d142b0`（程式等於 `058b19e`）涵蓋 TI-RB-KB7 全部變更與 self-verification；本 record 完成 R1b（兼 SIA）獨立核對（含獨立 SHA-256 重算、碼位比對、用語／隱私掃描、M0～M6 突變與目標測試），完整套件與 git 邊界由派工者 `fs96` 與主 checkout 證據補齊。
5. **範圍 (v) Traceability 與 boundary 符合性**：全程可追溯至 OC-1 → `decision-20261205-ti-j-rb.md` §4 → acceptor D-65（Run 7 事件 447）→ `derivation-spec-kb-v1.1.md` → Issue #96；完全在 OC-1 boundary 內，未擴張 Must、未恢復 Scope Reduction、未修改 D-39 凍結檔或 KB-v1、未改變 accepted 語義。

### 5.2 SKB11-AC1～SKB11-AC7 逐條核對

| 編號 | 條件摘要 | 核對證據與判斷 | 狀態 |
| --- | --- | --- | --- |
| **SKB11-AC1** | TI-RB-KB7 依 orch-default §7 結案；R1 明寫「本 record 同時是 Spec Integration Audit」並逐項記載 §4.7 五範圍 | 本 record 檔首明寫「本 record 同時是 Spec Integration Audit」，§5.1 逐項記載 §4.7 五範圍；本審查完畢後交 Orchestrator 完成 §8.1 結案區塊 | **成立**（待 Orchestrator 結案） |
| **SKB11-AC2** | `EXPLAIN_KB_SYSTEM` 含 v1.1 六條規則與 `EXPLAIN_SYSTEM` 每條規則；`tests/test_kb_integration.py` 通過 | C-2／C-3 與 T-1／T-2（`test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word`、`test_ac6_v11_*`、`tests/test_kb_integration.py` 全數通過） | **成立** |
| **SKB11-AC3** | 凍結檔與無知識庫位元相同；相對 B3 僅 2 檔 | C-3 獨立核對 7 檔 SHA-256；T-1／T-2 AC(1) 測試通過；T-4 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過；派工者證據確認相對 B3 僅 2 檔且禁止路徑 diff 空（NV-1） | **成立**（git 採派工者證據） |
| **SKB11-AC4** | DD-KB-6 (4)、(5) 與規則 5 關卡不變 | §4 H-4 核對；T-1／T-2 對應測試未改且全數通過 | **成立** |
| **SKB11-AC5** | 隱私與用語（LM-6、無禁用詞、私有檔計數 0、無把腳本化結果寫成模型行為或 AB-9 證據） | §4 H-2／H-3 與 C-5 核對；派工者私有檔計數 0（NV-1） | **成立**（私有檔計數採派工者證據） |
| **SKB11-AC6** | 全部 derived Specs 分配涵蓋核對（起自 SDOC3-AC9 表，更新 SPEC-KB 為 v1＋v1.1，W-LIVE-4 列為待定 owner） | 見 **§5.3 完整涵蓋核對表**：AB-1～AB-13 每個部分均有 owner，0 缺口；W-LIVE-4 列為 AB-9、AB-1、AB-5 實際執行之待定 owner（未記為已有 evidence） | **成立** |
| **SKB11-AC7** | 回復保護可執行：回復集合僅 2 檔，KB7-AC11 演練 exit 0 | 派工者證據 `058b19e` 僅 2 檔；KB7-AC11 演練記錄 exit 0（worklog §6.1、事件 449；NV-1） | **成立**（git 採紀錄與派工者證據） |

### 5.3 SKB11-AC6 全部 Derived Specs 分配涵蓋核對表（治理 §4.7；AB-1～AB-13）

**說明**：以 `docs/governance/records/audit/spec-SPEC-DOC-v3-c1-r1.md` §4 之 SDOC3-AC9 表為起點更新（SPEC-DOC v3 已於 `decision-20261205-spec-doc-v3-phase-acceptance.md` PA-cond；W-LIVE-3 已於 `audit/20261205-live3-c1-r1.md` LW-C；SPEC-KB 列更新為 v1＋v1.1；W-LIVE-4 列為待定 owner）。**本表不是 AB 的 PASS／FAIL 判定**（屬 W-OC1-JUDGE）。狀態代碼：**PA**＝已 SIA closure 且 DA phase acceptance；**PA-cond**＝ACCEPT with conditions；**LW-C**＝Lightweight 已 independent audit closure；**SIA**＝本 Spec（SPEC-KB v1.1，本次 SIA 審核中，尚待 DA phase acceptance）；**TBD**＝待定 owner（尚未 derive，**無 evidence**）；**REL**＝放掉並揭露；**NR**＝NOT RUN 並揭露；**ACC**＝acceptor 直接紀錄。

| AB | 分配之 Derived Specs 與 Lightweight Work Items（證據狀態） | 涵蓋確認與 BLOCKED／NOT RUN／放掉項目之揭露位置 |
| --- | --- | --- |
| **AB-1**（端到端流程 ①–⑧） | **SPEC-R1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**SPEC-CONF**（PA）、**SPEC-DOC v1**（PA）／**v3**（PA-cond）；B3 實際執行：**W-LIVE-2**（LW-C）、**W-LIVE-3**（LW-C）；B4 實際執行：**W-LIVE-4**（**TBD**，Lightweight，之後 derive，無 evidence） | **涵蓋完整（0 缺口）**。R-1 依 D-61 放掉（**REL**），揭露於 `DESIGN.md`／`README.md`；`live` 真實請求（**NR**）已揭露；若 G-RB 採用 B4 則由 W-LIVE-4 重新取得 B4 證據，若回復 B3 則沿用 B3 既有證據 |
| **AB-2**（FR1 行程描述、追問、來回／單向、期限） | **SPEC-R1**（PA）、**SPEC-CON**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-KB v1**（PA）與 **SPEC-KB v1.1**（**SIA**，沿用 v1 詞彙表未修改）、**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。僅六個地標有錨點（TI-KB-ANCHOR）與行程描述指定加油 UN-7 已揭露於 `DESIGN.md`／`README.md` |
| **AB-3**（FR2 歷史 GPX 上傳、合併去重複、Profile 更新、涵蓋度摘要） | **SPEC-B1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**W-ING-SEED**（LW-C） | **涵蓋完整（0 缺口）**。正式入口以真實 GPX 介面上傳（**NR**）與手動刪除／恢復已揭露於 `DESIGN.md`／`README.md` |
| **AB-4**（FR3 典型與保守 ETA、停等寬放、不稱 P90） | **SPEC-B1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-DOC v1**（PA）／**v3**（PA-cond） | **涵蓋完整（0 缺口）** |
| **AB-5**（FR4 氣象署預報與民用暮光終、規則 3、真實預報回應紀錄） | **SPEC-RTE**（PA）、**SPEC-SRC**（PA，含 W-SRC-PROBE／2 LW-C）、**SPEC-WX**（PA）、**SPEC-CONF**（PA）、**SPEC-DOC v3**（PA-cond）；B3 實際執行：**W-LIVE-2**（LW-C）、**W-LIVE-3**（LW-C）；B4 實際執行：**W-LIVE-4**（**TBD**，Lightweight，之後 derive，無 evidence） | **涵蓋完整（0 缺口）**。跨縣市限制、預報有效期間、R-1 放掉（**REL**）、請求上限（NOT VERIFIED）已揭露；G-RB 採用 B4 時由 W-LIVE-4 重新取得，回復 B3 時沿用 B3 證據 |
| **AB-6**（FR5 沿線加油站與檢查點、逐段油量檢查、封路模擬來源） | **SPEC-RTE**（PA）、**SPEC-CON**（PA）、**SPEC-VAL**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-SRC**（PA） | **涵蓋完整（0 缺口）**。無真實路況來源（規則 4 UNKNOWN）與 R-1 首次規劃加油（**REL**）已揭露 |
| **AB-7**（FR6 規則 1–5 三值判定、狀態、重規劃、無可行解、`validator` 匯入限制） | **SPEC-B1**（PA）、**SPEC-CON**（PA）、**SPEC-VAL**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-WX**（PA） | **涵蓋完整（0 缺口）**。固定模板規則 5 論證（INV-T）與規則 5 限制 L1～L9 已揭露 |
| **AB-8**（FR7 Profile 區與三畫面、UI-0 Skeleton 通過 UI Delta Review） | **SPEC-UI0**（PA）、**UI Delta Review**（ACC，2026-11-20 ACCEPTED）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。UI 實作紀錄（含 DELTA §14）已揭露 |
| **AB-9**（最小領域知識庫與詞彙表＋實際整合） | **SPEC-KB v1**（PA：KB-1～KB-3、L1 內容與合成證據）＋**SPEC-KB v1.1**（**SIA**：沿用 v1 全部＋DD-KB-7 v1.1 提示，不含實際執行）；B3 實際執行：**W-LIVE-2**（LW-C，citations 空）、**W-LIVE-3**（LW-C，`audit/20261205-live3-c1-r1.md` PASS，citations 空，AB-9 仍未完成）；B4 實際執行：**W-LIVE-4**（**TBD**，Lightweight，之後 derive，無 evidence）；**SPEC-DOC v3**（PA-cond；後續 **TI-J-DOC** 於 G-RB 後更新） | **涵蓋完整（0 缺口）**。W-LIVE-2／W-LIVE-3 均無引用（AB-9 未完成），已由 `decision-20261205-ti-j-rb.md` 與 D-65 處理；知識庫深度缺口 G-1～G-4（D-53）已揭露；G-RB 若不成立則回復 B3 並依 (B) 揭露 AB-9 未完成。**本 Spec 不將 AB-9 記為 PASS** |
| **AB-10**（NFR1–NFR5 可追溯、隱私、UNKNOWN、模擬標示） | 全部功能 Specs（B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、ING、CONF，全數 PA；**SPEC-KB v1** PA＋**SPEC-KB v1.1** **SIA**）＋**SPEC-DOC v1**（PA）／**v3**（PA-cond）＋release gate 私有資料檢查 | **涵蓋完整（0 缺口）**。出處可追溯與 fail closed 在 v1.1 不變（KB7-AC5）；第三方外送與隱私限制已揭露 |
| **AB-11**（E1 Lite 與 E2 程式、題庫、Oracle、凍結清單與分析計畫） | **SPEC-B1**（PA）、**SPEC-R1**（PA）、**SPEC-E1**（PA）、**FM-20261120-01**（LW-C）、**SPEC-E2**（PA）、**SPEC-WX**（PA）、`derivation-e2-stage2-data.md`（LW-C）、**E2FM-20261129-01**（LW-C）、`derivation-e2-run.md`（LW-C）、**SPEC-DOC v3**（PA-cond） | **涵蓋完整（0 缺口）**。D-39 凍結檔於 v1.1 未變更（KB7-AC7）；EF-6 指紋差異與重現基線 `73a6bfc` 已揭露 |
| **AB-12**（`README.md` 與 `DESIGN.md` 依實際狀態更新、實際跑過、對照一致、Results 誠實） | **SPEC-DOC v1**（PA）、**SPEC-DOC v2**（PA）、**SPEC-DOC v3**（PA-cond，基線 B3 `9fefbb7`）；採用 B4 時之文件同步與 11 指令重跑歸 **TI-J-DOC**／**AB-12 B4 重跑**（derivation §9，G-RB 後） | **涵蓋完整（0 缺口）**。已知不涵蓋項已揭露；B4 採用或回復後由 TI-J-DOC 同步並由 DA 再判定 |
| **AB-13**（整合條件：pytest 全通、release gate 私有檢查通過、每份 Spec SIA closure 與 DA phase acceptance） | 先前 18 份 derived Specs（B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、DOC v1、DOC v2、ING、KB v1、CONF、DOC v3）均已 SIA closure 且 DA phase acceptance（18／18 PA／PA-cond）；第 19 份 **SPEC-KB v1.1**（**SIA**，本 record 完成 §4.7 覆蓋核對與 release gate 核對，待 DA phase acceptance）；SPEC-ACQ 未 derive（D-61 放掉） | **涵蓋完整（0 缺口）**。本 subject `058b19e` 完整 pytest `17382 passed`（派工者 `fs96`）與私有檔計數 0；最終合併 commit 之 release gate 與 OC-1 判定屬後續流程 |

---

## 6. Findings 與 NOT VERIFIED／NOT RUN 項目

### 6.1 Findings

- **Blocking findings：0。**
- **Non-blocking findings：0。**
- **Routing signals：0。**

### 6.2 NOT VERIFIED／NOT RUN 項目

| ID | 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- | --- |
| NV-1 | `git` 相關核對（`HEAD`、`git diff --name-status 60e1e33..2d142b0`、`058b19e` 檔數、B3 與凍結路徑 diff、commit messages、私有檔計數 `git ls-files`、KB7-AC11 回復演練）及 10 筆 `test_lf_line_endings` 測試 | NOT VERIFIED／NOT RUN | 本專用 worktree 之 `.git` 指向 sandbox 外之主儲存庫，依硬禁令不繞過 sandbox 或存取 worktree 外路徑；已採派工者主 checkout 證據（§2.2）並以 Python 直接驗證受改檔皆 UTF-8、無 BOM、CR＝0（C-4） | Orchestrator（派工者） |
| NV-2 | 完整 pytest 套件與 AppTest 測試（`tests/test_conf_integration.py`、`tests/test_app_product_entry.py`） | NOT RUN | agy sandbox 封鎖 loopback（AppTest 停滯，見 T-3）且完整套件於先前 agy sandbox 曾停滯；依 tool-use notes 不執行完整套件，由派工者乾淨 worktree、全新 venv `fs96` on `058b19e`（`17382 passed`，exit 0，647s）承載 | Orchestrator（派工者） |
| NV-3 | 本次派工（run record 事件 453）之 agy session-level binding 證據與 model diversity 確立 | NOT VERIFIED | 依 Bindings §3.3 (3) 與派工說明，於本審查返回後由派工者核對並記入 run record | Orchestrator（派工者） |
| NV-4 | 真實語言模型在 v1.1 提示下是否會引用、AB-9 實際執行（W-LIVE-4）、SPEC-KB v1 PA §3 NOT COVERED 1～6、需私有資料／憑證／網路之項目（`data/`、`.env`、實際 API 帳單、GitHub Issues 關閉與 push） | NOT VERIFIED | 屬 derivation §2.3／§8.1 明列之 NOT IN SCOPE／NOT COVERED 項目或 RB-1～RB-4／RB-7 保留範圍；真實執行屬 W-LIVE-4 | acceptor（RB-1～RB-4／RB-7）；DA（W-LIVE-4 derivation） |

---

Verdict: PASS
