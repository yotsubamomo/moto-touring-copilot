# Independent Audit Record — Issue #96（TI-RB-KB7，SPEC-KB v1.1）R1 兼 Spec Integration Audit（Cycle 1）

**本 record 同時是 Spec Integration Audit**（Minimal Operational Governance v2.2 §4.4、§4.7；Project Bindings m8 第 5 節單 Ticket fast path；派工時指定，run record 事件 449）。

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ **SPEC-KB v1.1**（`docs/governance/records/decisions/derivation-spec-kb-v1.1.md`，commit `60e1e33`：§2、§5.1–§5.3、§6 Ticket TI-RB-KB7、§7、§8.1 SKB11-AC1～AC7）及其沿用之 **SPEC-KB v1**（`derivation-spec-kb.md`、`decision-20261204-spec-kb-phase-acceptance.md`、`decision-20261204-spec-kb-skb-ac2.md`）→ TI-J-RB 裁決（`decision-20261205-ti-j-rb.md` §4）→ acceptor **D-65**（`decision-20261127-acceptor-authorizations.md` L184，事件 447）→ GitHub Issue **#96**（body UTF-8 SHA-256 `c72f15511b601befedd5b54e42374aac638d2e38797275586c4e0c87cf0bd6c4`）→ 高風險類別 `decision-20261117-high-risk-categories.md` §3–§5 |
| 受審 Subject | 專用 git worktree detached HEAD **`2d142b0`**；**BASE** `60e1e33`（SPEC-KB v1.1 derivation commit）；**B3** `9fefbb7`。受審變更共三個 commit：回復集合 **`058b19e`**（僅含 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`）與 worklog commit **`25e1af7`**、**`2d142b0`**（僅含 `docs/governance/records/worklog/issue-96.md`）。`2d142b0` 之後之任何 run-record commit 均非受審 subject |
| Audit 種類與輪次 | **Ticket independent audit of Issue #96（TI-RB-KB7），R1，cycle 1**，並**同時作為 SPEC-KB v1.1 之 Spec Integration Audit（單 Ticket fast path）**（治理 §4.4、§4.7）。本 record **不將 AB-9、OC-1、E1 Lite、E2 或產品記為 PASS**，亦不評論真實模型在新規則下是否會引用（NOT IN SCOPE） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Project Bindings m8 §3.3 O-7） |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md`（**事件 449** 為本次派工；事件 30 為 Bindings m8 生效；事件 440–448 為 W-OC1-JUDGE、D-62～D-65、W-LIVE-3 與 SPEC-KB v1.1 derivation） |
| 高風險類別 | **H-2**（送給語言模型的 prompt）、**H-3**（模組說明狀態句與宣稱誠信）、**H-4**（fail-closed 語義與規則 5 關卡周邊）；**H-1 不涉及** |
| 審查日期 | 2026-12-05（`+08:00`） |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3；Bindings §3.3、§5）

1. **Independent context**：本審查以全新啟動之 agy 對話（`--new-project`）執行，未承接 Executor、Design Authority 或前次審查 session 的對話脈絡；派工包與 worklog 僅作核對入口，所有結論均由本審查者直接讀取 worktree 內檔案與自行執行檢查形成。
2. **Verifiable binding**：依 Project Bindings m8（run record 事件 30），agy 為 preferred `primary_reviewer`（O-7）；派工前已完成 TI-AGY-VERSION 核對（事件 449，`agy --version` 1.5.24 等於 `binding-verification.md` 第 24 列）。本次派工（run record **事件 449**）與 Executor 之 session 層級 binding 證據由派工者於本審查返回後依 Bindings §3.3 (3) 與 §3.6 核對並記入 run record；本審查者記為 **NOT VERIFIED（pending dispatcher，見第 7 節 NV-3）**。
3. **Autonomous access**：本審查者僅於本專用 git worktree（不含 `data/` 與 `.env`）內讀取追蹤中檔案、以 worktree 內 `.venv` 執行目標 pytest 與獨立 Python 驗證腳本，並於自身 agy scratch 目錄下的暫存副本執行獨立突變測試（結束後已移除）。未讀取、列出或搜尋 worktree 以外之任何 repo 路徑，未接觸 `data/`、`.env` 或任何憑證，未執行 `experiments/` 任何腳本，未啟動 Streamlit，未呼叫任何網路、GitHub 或 LLM API。
4. **Self-written record**：本檔 `docs/governance/records/audit/issue-96-c1-r1.md` 由本審查者親自寫入，為本 worktree 內唯一新增之檔案；未修改、未 stage 亦未 commit 任何其他檔案。

### (b) Model Diversity 與實際模型

- **Executor**：依 run record 事件 449（`gov-executor`，`agent-aebad47699a9f9b7f`，觀測 `('claude-opus-5-5', 'high')` 152 則，單一組合；其正式 binding 紀錄由派工者維護，不在本審查 subject 內）。
- **Primary Independent Reviewer（本審查）**：agy，**Gemini 4 Neon (Medium)**（本次派工事件 449 之 session 層級 binding 證據待派工者於返回後核對並記入 run record）。
- **判定**：**no model diversity claim**（本審查者無法於 sandbox 內獨立驗證雙方之 runtime binding 證據，在派工者完成雙方 binding 核對前不主張 model diversity）。

---

## 2. 審查範圍、自行執行之檢查與派工者證據

### 2.1 自行執行之指令與檢查

所有 pytest 均於**前景**執行並傳入 `-p no:cacheprovider --basetemp=<agy scratch 暫存目錄>`。依 tool-use notes，本審查者**未執行**完整 pytest 套件與 `tests/test_app_*.py`（因 agy sandbox 封鎖 loopback 使 AppTest 無法完成，且先前 agy session 執行完整套件曾停滯；完整套件正式證據由派工者於乾淨 worktree、全新 venv 執行 `fs96` 並記入 run record，見第 7 節 NV-2）。

| # | 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- | --- |
| T-1 | 目標測試套件（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_planner_kb.py tests/test_kb_integration.py tests/test_planner_pln5.py tests/test_plan_con1.py` | **`10 failed, 710 passed in 18.74s`**（exit 1）。全部 10 筆失敗均為 `test_lf_line_endings[...]`（`test_planner_kb.py` 3 筆、`test_planner_pln5.py` 7 筆），因測試內呼叫 `git ls-files --error-unmatch` 於 sandbox 回傳 exit 128（`fatal: not a git repository: .../worktrees/ag96r1`）；其餘 **710／710** 測試全數通過 |
| T-2 | 目標測試套件（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt2 tests/test_planner_kb.py tests/test_kb_integration.py tests/test_planner_pln5.py tests/test_plan_con1.py` | **`10 failed, 710 passed in 16.77s`**（同上 10 筆沙箱 git 失敗；**0 xfailed、0 xpassed、0 skipped**） |
| T-3 | CLI 與凍結提示測試（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt3 tests/test_product_cli.py "tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"` | **exit 0：`67 passed in 20.60s`**（0 xfailed、0 xpassed、0 skipped） |
| V-1 | 逐碼位、SHA-256、AST、LF、內容雜湊、marker 與用語／隱私掃描 | `python <scratch>\verify_kb7.py`（直接讀取 worktree 檔案並匯入 `moto_copilot.planner.llm.explain_kb`） | **exit 0（全數相符）**：<br>1. `len(_KB_RULES) == 6`；第 6 項（147 字元）與 `derivation-spec-kb-v1.1.md` L74、L126 **逐碼位相同**（`[ord(c)]` 一致）；僅句尾 1 個「。」、0 個 ASCII 數字、無 `/`/`\`/`\n`；非 CJK 非 ASCII 標點僅 `U+3002`、`U+FF08`、`U+FF09`、`U+FF0C`、`U+FF1B`。<br>2. `EXPLAIN_KB_SYSTEM` v1.1 UTF-8 SHA-256 ＝ `454df82b016c8a2f27b94385fe0f24131d39b13d07ac6c6887a81f534ab4c012`；移除 `"\n" + rule6` 後 UTF-8 SHA-256 ＝ `649f29c95a9bde0114827e04210ad2cac20232f69a07cff25e4f907736b60e33`（等於以 `_KB_RULES[:5]` 直接重建之 BASE 提示及常數 `EXPLAIN_KB_SYSTEM_V1_SHA256`）；新規則出現恰好 1 次、緊接 `\n- text 中不寫 doc_id。\n` 之後與 `\n\n輸出的 JSON Schema：\n` 之前；不在 `prompts.EXPLAIN_SYSTEM`；`text_problem(EXPLAIN_KB_SYSTEM)` 為 `False`。<br>3. `explain_kb.py` 模組說明僅兩處預期變更；`_KB_RULES` docstring 逐字相符；`NOT RUN` 與 `W-LIVE-2` 均為 `False`；頂層 AST 敘述 20 筆。<br>4. 三個受審檔均為 UTF-8、無 BOM、CR＝0：`explain_kb.py`（4,738 bytes，SHA-256 `b4ad5f72…1471`）、`tests/test_planner_kb.py`（48,934 bytes，SHA-256 `a38049f9…46a`）、`worklog/issue-96.md`（22,581 bytes，SHA-256 `910630e1…c538`，與事件 449 一致）。<br>5. `kb-v1.json`（`02fff4a8…5a1c`）與 `vocabulary-v1.json`（`206d559a…ad66`）SHA-256 與 SPEC-KB v1 phase acceptance §2 完全一致。<br>6. 4 個目標測試檔 `xfail`/`skipif`/`importorskip`/`pytest.skip`/`pytest.mark.skip` 掃描：**0 筆**。<br>7. 用語與隱私掃描：`explain_kb.py` 0 筆、`test_planner_kb.py` L588–720 1 筆（既有測試函式名 `passes`）、`worklog/issue-96.md` 18 行命中均屬合法分類（詳見 §3 KB7-AC10）；worklog 絕對路徑／座標／金鑰均 **0 筆**（時刻樣式僅 L11 `+08:00` 時區與 L94/100/101 pytest 執行耗時） |
| M-1 | 獨立突變重跑（KB7-AC9 M1～M4 ＋ 審查者自增 M5～M6） | `python <scratch>\run_mutations.py`（於 `<scratch>\m` 暫存副本複製 `src/`、`tests/`、`pyproject.toml`、`experiments/e2/prompts.py`、`docs/spec/`、`docs/governance/records/decisions/`，執行 `test_planner_kb.py -k "not test_lf_line_endings"`，結束後刪除暫存目錄） | **M0（對照）**：0 failed（57 passed，含全部 AC(6) 測試；34 筆 `tmp_path` 測試於 scratch 副本因沙箱暫存路徑權限報 error，不影響 AC(6) 判定）。<br>• **M1**（刪除 `_KB_RULES` 第 6 項）：**4 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>• **M2**（第 6 項「不必使用」→「必須使用」）：**4 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>• **M3**（第 2 項刪除「；沒有使用就不放」）：**4 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>• **M4**（第 6 項移至第 1 項）：**4 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>• **M5**（審查者自增：第 6 項 `cited_doc_ids` → `cited_ids`）：**4 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>• **M6**（審查者自增：重複第 6 項成 7 項）：**5 failed**（`test_ac6_the_dd_kb_7_rules_are_added_word_for_word`、`test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_v11_only_one_line_is_added_to_the_v1_prompt`、`test_ac6_v11_the_prompt_bytes_are_pinned`）<br>清理確認：`mut_copy exists = False`、`mut_bt exists = False` |

### 2.2 派工者提供之主 checkout 證據（記錄為派工者證據，非本審查者自行驗證）

- `git diff --name-status 60e1e33..2d142b0`：`A docs/governance/records/worklog/issue-96.md`、`M src/moto_copilot/planner/llm/explain_kb.py`、`M tests/test_planner_kb.py`（僅允許之三個路徑）。
- `git show --stat 058b19e`：`src/moto_copilot/planner/llm/explain_kb.py | 13`、`tests/test_planner_kb.py | 69`（2 files，74 insertions，8 deletions；回復集合不含 worklog）。
- `git diff --quiet 60e1e33 058b19e -- experiments src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py src/moto_copilot/kb app pyproject.toml .streamlit`：exit 0。
- `git diff --name-only 9fefbb7 058b19e -- src app tests pyproject.toml .streamlit`：僅上述兩個檔。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`：**0**。
- 三個受審 commit 訊息：首行 en-dash、無 Claude 標記。
- 完整套件：Executor 回報主 checkout BASE `60e1e33` `17377 passed`、subject `058b19e` `17382 passed`（＋5 個新測試）；派工者乾淨 worktree、全新 venv 之 `fs96`（`058b19e`）結果將於本審查後記入 run record（NV-2）。

---

## 3. KB7-AC1～KB7-AC12 逐項核對

| AC | 條件摘要 | 獨立核對證據與判斷 | 狀態 |
| --- | --- | --- | --- |
| **KB7-AC1** | BASE 程式等於 B3（`9fefbb7`），worklog 記錄完整 SHA 與 exit code | `worklog/issue-96.md:9,76` 記錄 BASE `60e1e330004bc62277fcd0ccfa57ec7985684a06` 與 `git diff --quiet` exit 0；派工者證據確認相對 B3 僅該兩檔變更（git 核對記 NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC2** | `_KB_RULES` 恰好 6 項；前 5 項與 BASE 相同且同序；第 6 項與 §5.1 逐碼位相同 | V-1 逐碼位比對 `explain_kb.py:38-45`：前 5 項與 v1 相同同序；第 6 項（L44）與 `derivation-spec-kb-v1.1.md:74,126` 完全一致（147 字元、僅句尾 1 個「。」、0 ASCII 數字、無 `/`/`\`/`\n`）；T-1／T-2 中 `test_ac6_v11_the_unknown_rule_is_the_last_added_rule_word_for_word`、`test_ac6_v11_the_v1_rules_are_unchanged_and_first`、`test_ac6_the_dd_kb_7_rules_are_added_word_for_word` 全數通過 | **成立** |
| **KB7-AC3** | 新規則於 `EXPLAIN_KB_SYSTEM` 恰好 1 次、位於指定位置；移除 `"\n" + rule6` 等於 BASE SHA-256；v1.1 SHA-256 釘住 | V-1 自行重算：`EXPLAIN_KB_SYSTEM` 含新規則 1 次且緊接 `- text 中不寫 doc_id。` 後、`\n\n輸出的 JSON Schema：\n` 前；移除 `"\n" + rule6` 後 SHA-256 ＝ `649f29c9…60e33`（等於 `tests/test_planner_kb.py:608` `EXPLAIN_KB_SYSTEM_V1_SHA256`、`worklog/issue-96.md:63` 與 `_KB_RULES[:5]` 直接重建值）；v1.1 SHA-256 ＝ `454df82b…c012`（等於 `tests/test_planner_kb.py:612` `EXPLAIN_KB_SYSTEM_V11_SHA256`）；對應測試於 T-1／T-2 通過 | **成立** |
| **KB7-AC4** | 沒有知識庫時位元相同（DD-KB-6 (3)）；AC(1) 測試不改且通過；新規則不在 `prompts.EXPLAIN_SYSTEM` | `tests/test_planner_kb.py:200-267` AC(1) 全部測試於 T-1／T-2 通過；V-1 確認 `actual_rule6 in PR.EXPLAIN_SYSTEM` 為 `False` | **成立** |
| **KB7-AC5** | fail closed 與出處不變（DD-KB-6 (4)、(5)；AS-4）；`steps.py`、`assemble.py`、`run.py`、`types.py` 無差異 | `tests/test_planner_kb.py:271-586`（AC(2)～AC(5)）與 `833-889` 於 T-1／T-2 全數通過；派工者證據確認除 `explain_kb.py` 外無任何 `src/` 檔案變更（NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC6** | `explain_kb.py` AST 差異僅 `_KB_RULES` 多一項；模組說明只改兩處；匯入不變 | 直接閱讀 `explain_kb.py:1-83` 與 V-1：模組說明僅 L1–2 與 L20–23 兩處修改；`_KB_RULES` docstring（L46）與 Issue #96 逐字一致；其餘程式碼結構與匯入不變；`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast` 與 `test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging` 於 T-1／T-2 通過（BASE vs subject `git diff -U0` 記 NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC7** | 僅允許的三路徑；回復集合只含兩檔、worklog 另 commit；凍結檔與 `experiments/` 無差異 | 派工者證據確認 `60e1e33..2d142b0` 僅三檔、`058b19e` 僅兩檔、凍結路徑 `git diff --quiet` exit 0（NV-1）；本審查者直接驗證 `test_ac6_the_frozen_llm_files_are_unchanged`（T-1／T-2）、`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（T-3）通過，且 `kb-v1.json`、`vocabulary-v1.json` SHA-256 不變（V-1） | **成立**（git 採派工者證據） |
| **KB7-AC8** | `tests/test_planner_kb.py` 僅改 AC(6) 區段；不刪除／弱化既有斷言；無新增 `skip`/`xfail`；既有測試本體不變 | 逐行核對 `tests/test_planner_kb.py:588-720`（`def _file_sha256` 於 L721）：僅更新 `DD_KB_7_TEXT` 與其 docstring、新增 4 個常數與 5 個 `test_ac6_v11_*` 函式（含 L696 `DD_KB_7_TEXT == DD_KB_7_V1_TEXT + DD_KB_7_V11_RULE`）；既有 AC(6) 測試函式本體（L621–674）不變；V-1 確認 0 個 `skip`/`xfail` 標記 | **成立** |
| **KB7-AC9** | 突變 M1～M4 各使至少一個測試失敗；副本清除 | M-1 獨立重跑 M1～M4 各殺死 4 個測試（與 `worklog/issue-96.md:127-133` 完全一致），另自增 M5（4 failed）、M6（5 failed）皆殺死；暫存副本已刪除。Executor 第一次因長路徑觸發 `git worktree add` 失敗而停止、經 Orchestrator 核准改以 `%TEMP%\kb7mut` 重做並清理（§6、§6.1），符合停止條件與程序，非 finding | **成立** |
| **KB7-AC10** | 用語與 LM-6；`explain_kb.py` 不再含 `NOT RUN`/`W-LIVE-2`；新增行掃描與分類 | `test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 與 `test_e7_wording_of_the_new_modules` 於 T-1／T-2 通過；V-1 確認 `explain_kb.py` 0 筆 `NOT RUN`/`W-LIVE-2`、0 筆禁令詞；`test_planner_kb.py` L588–720 僅 L666 既有測試名 `passes`；`worklog/issue-96.md` 18 行命中均屬測試名／pytest `passed` 輸出、掃描詞清單、移除歷史句說明或明確否定／範圍外聲明（L19、L167），0 違規 | **成立** |
| **KB7-AC11** | 暫時 worktree 回復演練（G-RB）exit 0、不產生 commit、清理完成 | `worklog/issue-96.md:135-150` 與事件 449 記錄於 `%TEMP%\kb7rev` 分別自 `25e1af7` 與 `058b19e` 執行 `revert --no-commit 058b19e…` exit 0、`diff --quiet 9fefbb7 -- src app tests pyproject.toml .streamlit` exit 0、無新 commit、worktree 已移除、回復集合僅兩檔（沙箱無 git，記 NV-1） | **成立**（git 採派工者證據） |
| **KB7-AC12** | Targeted 與完整套件通過（BASE＋5）、私有檔計數 0、UTF-8 無 BOM LF | 本審查者目標測試 T-1／T-2（710 passed，10 筆沙箱 git 限制之 `test_lf_line_endings`）與 T-3（67 passed）通過；V-1 確認三檔工作樹位元組均 UTF-8、無 BOM、CR＝0；派工者私有檔計數 0（NV-1）；完整套件由 Executor（`17377`→`17382`）與派工者乾淨 worktree `fs96` 承載（NV-2） | **成立**（完整套件與 git 採派工者／run record 證據） |

**Executor 備註判斷（均非 finding）**：
1. **AC9／AC11 首次停止後於 `%TEMP%` 重做**：符合「`git worktree add` 失敗就立即停止」禁令，並經 Orchestrator 核准改用短 `%TEMP%` 路徑、未修改 repo `core.longpaths`、事後已清理（`worklog/issue-96.md` §6、§6.1，事件 449），處置合規。
2. **`_KB_RULES` docstring 保持單行（約 125 字元）**：Ticket 範圍 1 僅對模組說明要求「換行依既有的段落寬度」，`_KB_RULES` docstring 依 Ticket 逐字保留單行且 repo 無行寬限制測試，處置合理。

---

## 4. 高風險類別核對（`decision-20261117-high-risk-categories.md` §5）

| 類別 | 涉及判定 | 獨立核對證據與結論 |
| --- | --- | --- |
| **H-1** | 不涉及 | 未修改憑證、端點、model id、`max_tokens`、重試、budget guard 或價格表；`budget.py`、`transport.py` 凍結未變（KB7-AC7）；無網路、無 API 呼叫、無 `.env` 讀取 |
| **H-2** | **涉及** | 新增之第 6 條規則為固定公開之繁體中文提示文字，不含私有資料、座標、軌跡或路徑；`text_problem(EXPLAIN_KB_SYSTEM)` 為 `False`（V-1），`test_ac6_the_prompt_is_traditional_chinese_passes_lm6_and_keeps_the_wording_rules` 通過（T-1）；`privacy.py` 未變；worklog 隱私與路徑掃描 0 違規（V-1）；私有檔計數 0（派工者證據，NV-1） |
| **H-3** | **涉及** | `explain_kb.py:20-23` 移除過時之 `W-LIVE-2, NOT RUN` 狀態句，改為不含狀態之說明（「真實模型是否遵守僅由紀錄於治理紀錄之真實 API 執行顯示；腳本化 transport 僅顯示程式處理方式」），不再含 `NOT RUN` 或 `W-LIVE-2`；程式、測試與 worklog 均未宣稱新規則會使模型引用、已改善引用或完成 AB-9，亦未將腳本化回覆寫成模型行為或 AB-9／E2 結果（KB7-AC10） |
| **H-4** | **涉及** | (1) **合併與判定程式未改**：`steps.py`、`assemble.py`、`run.py`、`types.py` 無差異（派工者證據，NV-1）；DD-KB-6 (4)、(5) 與規則 5 測試（`test_ac3_*`、`test_ac4_*`）未修改且全數通過（T-1／T-2）。(2) **新規則文字語義判斷**：規則僅針對 `unknown_rules`（`EXPLAIN_INPUT_SCHEMA` 唯一規則欄位），將相關限定為「摘要說明的是該規則的資料或原因」，並明寫「可以改寫，但不加入摘要以外的內容」與「沒有相關的摘要時不必使用」；未誘導 Planner 改寫或質疑 `plan_status` 或規則結果（`prompts._ROLE`、`EXPLAIN_SYSTEM` 第 1 條與 DD-KB-7 v1 第 3 條「只能使用與 plan_status 和規則結果一致的摘要，不得因摘要改寫或質疑主程式的狀態。」均先出現且逐字保留）；不與「不寫輸入沒有的數字」（`kb_excerpts` 為輸入一部分，CL-KB-4）或「text 中不寫 doc_id。」（規則要求把 `doc_id` 放進 `cited_doc_ids`，不寫入 `text`）衝突。真實模型行為屬 NOT IN SCOPE |

---

## 5. Spec Integration Audit of SPEC-KB v1.1（治理 §4.7 五個範圍）

**本 record 同時是 SPEC-KB v1.1 的 Spec Integration Audit**（單 Ticket fast path，Bindings 第 5 節）。以下逐項記載治理 §4.7 五個範圍之結論：

### 範圍 (i)：跨 Ticket Invariants（KB-1～KB-3 與 TI-RB-KB7 之接縫）— **PASS**

- **檢索與輸入接縫**：`kb/store.py`、`kb/content/kb-v1.json`、`vocabulary-v1.json`、`planner/kb_query.py`、`planner/run.py` 均未變更；`kb-v1.json` 與 `vocabulary-v1.json` SHA-256 與 SPEC-KB v1 PA §2 完全一致（V-1）。
- **`kb_excerpts` 與提示接縫**：`explain_kb.py` 僅於 `_KB_RULES` 尾端新增第 6 條規則；`EXPLAIN_KB_INPUT_SCHEMA`（僅送 `{doc_id, excerpt}`）與 `EXPLAIN_KB_OUTPUT_SCHEMA`（`{text, cited_doc_ids}`）不變；新規則引用之四個欄位名（`unknown_rules`、`kb_excerpts`、`doc_id`、`cited_doc_ids`）均經 `test_ac6_v11_the_rule_names_only_fields_that_exist` 驗證存在於 schema。無知識庫時仍走未變更之 `prompts.EXPLAIN_SYSTEM`（位元相同，KB7-AC4）。
- **`cited_doc_ids` 核對與出處附加**：`steps.py` 與 `assemble.py` 之雙層 fail closed（不在 `kb_excerpts` 之代碼 → `not_generated`、`citations` 空；規則 5 拒絕 → `rejected`、`citations` 空；`citations` 只隨 `attached`）維持不變並由 `test_planner_kb.py` AC(2)～AC(4) 與 `test_kb_integration.py` 驗證通過（T-1／T-2）。

### 範圍 (ii)：Spec 層級 AC（SKB11-AC1～SKB11-AC7）與 §7 分配 — **PASS**

| 編號 | 條件摘要 | 獨立核對證據與判斷 | 狀態 |
| --- | --- | --- | --- |
| **SKB11-AC1** | TI-RB-KB7 依 orch-default §7 結案；R1（或 R2）明寫「本 record 同時是 Spec Integration Audit」並逐項記載 §4.7 五個範圍 | 本 record 開頭與本節明寫「本 record 同時是 Spec Integration Audit」並逐項記載 §4.7 五個範圍；TI-RB-KB7 P1～P9 結案紀錄由 Orchestrator 於本審查後完成 | **成立**（待 Orchestrator 結案紀錄） |
| **SKB11-AC2** | `EXPLAIN_KB_SYSTEM` 含 DD-KB-7 v1.1 六條規則與 `EXPLAIN_SYSTEM` 每條規則；`tests/test_kb_integration.py` 於 subject 通過 | V-1 與 T-1／T-2：`test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word`（17 條全含）、`test_ac6_v11_*`（6 條逐字依序）及 `tests/test_kb_integration.py` 6 項全數通過 | **成立** |
| **SKB11-AC3** | 凍結檔與 `kb/` 不變、無知識庫時位元相同；相對 B3 僅兩檔 | V-1、T-1～T-3（AC(1)、5 個凍結 LLM 檔、`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`、`kb-v1.json`/`vocabulary-v1.json` 雜湊）＋派工者 git 證據（相對 B3 僅兩檔，NV-1） | **成立**（git 採派工者證據） |
| **SKB11-AC4** | DD-KB-6 (4)、(5) 與規則 5 關卡測試不改且通過 | T-1／T-2：`tests/test_planner_kb.py` AC(3)、AC(4) 與 `tests/test_planner_pln5.py` 全數通過（除沙箱 git 限制之 `test_lf_line_endings`） | **成立** |
| **SKB11-AC5** | LM-6 通過、無禁用詞、私有檔計數 0、無腳本化宣稱違規 | V-1、T-1／T-2（KB7-AC10）＋派工者私有檔計數 0（NV-1） | **成立**（git 採派工者證據） |
| **SKB11-AC6** | 全部 derived Specs 之分配涵蓋核對（自 `spec-SPEC-DOC-v3-c1-r1.md` SDOC3-AC9 表更新） | 見 **§6 SKB11-AC6 全部分配涵蓋核對表**：已更新 SPEC-DOC v3（PA，C-1 滿足）、SPEC-KB（v1 PA ＋ v1.1 本 SIA）、W-LIVE-3（LW-C）與 W-LIVE-4（待定 owner，未記為有證據）；AB-1～AB-13 全數覆蓋、**0 缺口** | **成立** |
| **SKB11-AC7** | 回復保護可執行：回復集合僅兩檔、KB7-AC11 演練 exit 0 | 派工者證據 `058b19e` 僅兩檔＋`worklog/issue-96.md` §6.1 與事件 449 記錄演練 exit 0（NV-1） | **成立**（git 採派工者證據） |

**§7 分配核對**：SPEC-KB v1.1 分配之 AB-9（v1 全部＋DD-KB-7 v1.1 提示，不含實際執行）、AB-2（v1 詞彙表不變）、AB-10（NFR1 出處可追溯與 fail closed 不變）、AB-13（本 Spec pytest、SIA fast path、DA PA 與全部 Specs 涵蓋核對）均已覆蓋；**AB-9 不因本 Spec 記為 PASS**。

### 範圍 (iii)：整合行為（Integrated Behaviour）— **PASS**

- 本審查者於 v1.1 提示下直接執行 `tests/test_kb_integration.py`（6 項）與 `tests/test_product_cli.py`（66 項）均全數通過（T-1～T-3）；`tests/test_planner_kb.py`、`tests/test_planner_pln5.py`、`tests/test_plan_con1.py` 除 10 筆沙箱 git 限制之 `test_lf_line_endings` 外全數通過（710 passed，0 xfail/skip）。
- AppTest 整合測試（`tests/test_conf_integration.py`、`tests/test_app_product_entry.py`）因沙箱封鎖 loopback 未由本審查者執行（NV-2），由 Executor targeted run（`739 passed`）與派工者乾淨 worktree、全新 venv 完整套件 `fs96` 承載。

### 範圍 (iv)：最終 Subject 之 Verification 與 Audit Coverage（治理 §3.8）— **PASS**

- 受審 subject `2d142b0`（`058b19e` 回復集合＋`25e1af7`、`2d142b0` worklog）完整涵蓋 TI-RB-KB7 之實作、測試、self-verification、突變 M1～M4 與回復演練；本審查完成獨立程式碼與逐碼位核對、雜湊重算、目標測試、獨立突變 M1～M6 與用語／隱私掃描；完整套件正式證據由派工者 `fs96` 補齊。
- **已知不涵蓋（§8.1，本 SIA 不記為已涵蓋）**：AB-9 實際執行（W-LIVE-4）；真實模型在 v1.1 提示下是否引用；SPEC-KB v1 PA §3 的 NOT COVERED 1～6；文件同步（TI-KB11-DOC）；AB-12 在 B4 上的重跑。

### 範圍 (v)：Traceability 與 Boundary 符合性（治理 §1.2、§4.7）— **PASS**

- **Traceability**：OC-1（AB-9、AB-10、AB-13、§3.2、§9.1 C-1）→ `decision-20261205-ti-j-rb.md` §4 → acceptor **D-65**（事件 447）→ `derivation-spec-kb-v1.1.md`（`60e1e33`）→ Issue #96（SHA-256 `c72f1551…`）→ `058b19e`＋`25e1af7`＋`2d142b0` → 本 R1／SIA record。
- **Boundary**：完全在 OC-1 boundary 與 D-65 授權內；屬 DA 文字提示修改（治理 §5.3 第 2 類）；不新增 Must、不恢復 Scope Reduction、不修改 KB-v1 或 D-39 凍結檔、不改變 accepted 語義；不涉及支出、網路、憑證或私有資料。

---

## 6. SKB11-AC6 全部 Derived Specs 之分配涵蓋核對表（治理 §4.7；AB-1～AB-13）

**說明**：本表以 SPEC-DOC v3 SIA 之 SDOC3-AC9 表（`docs/governance/records/audit/spec-SPEC-DOC-v3-c1-r1.md` §4）為起點，更新 SPEC-KB 列為 v1 與 v1.1，並同步反映 SPEC-DOC v3 phase acceptance（事件 438–439，C-1 已滿足）、W-LIVE-3 audit closure（事件 447）與 D-65 授權之待定 work item W-LIVE-4。**本表僅核對分配覆蓋與揭露位置，不是任何 AB 或 OC-1 的 PASS／FAIL 判定**（屬 W-OC1-JUDGE）。狀態代碼：**PA**＝已 SIA closure 且 DA phase acceptance ACCEPT（**PA-cond**＝ACCEPT with conditions）；**LW-C**＝Lightweight 已 independent audit closure；**KB11-SIA**＝SPEC-KB v1.1（本次 R1 兼 SIA，尚待 DA phase acceptance）；**PENDING**＝已獲 D-65 授權、尚待 DA derive 與執行（**不得記為已有 evidence**）；**REL**＝依決定放掉並揭露；**NR**＝NOT RUN 並揭露；**ACC**＝acceptor 直接紀錄。

| AB | 分配之 Derived Specs 與 Lightweight Work Items（證據狀態） | 涵蓋確認與 BLOCKED／NOT RUN／放掉項目之揭露位置 |
| --- | --- | --- |
| **AB-1**（端到端流程 ①–⑧） | **SPEC-R1**（PA）；**SPEC-RTE**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-ING**（PA）；**SPEC-CONF**（PA）；**SPEC-DOC v1**（PA）／**v3**（PA，C-1 滿足，事件 439）；**W-LIVE-2**（LW-C，B3 實際執行）；**W-LIVE-4**（**PENDING**，B4 上 AB-1 實際執行之待定 owner，未記為有證據；若 G-RB 回復 B3 則維持 W-LIVE-2） | **涵蓋完整（0 缺口）**。R-1 依 D-61 放掉（**REL**），揭露於 `DESIGN.md` L8、§8、§9.7、§12 與 `README.md`；`live` 真實路線請求（**NR**）揭露於 `DESIGN.md` §9.7、§10、§12 與 `README.md` |
| **AB-2**（FR1 行程描述、追問、來回／單向、期限） | **SPEC-R1**（PA）；**SPEC-CON**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-KB v1**（PA：詞彙表格式、讀取與內容 L2）與 **SPEC-KB v1.1**（KB11-SIA：沿用 v1，未修改）；**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。僅六個地標有錨點（TI-KB-ANCHOR）與行程描述指定加油 UN-7 揭露於 `DESIGN.md` §12、`README.md` |
| **AB-3**（FR2 歷史 GPX 上傳、合併去重複、Profile 更新、涵蓋度摘要） | **SPEC-B1**（PA）；**SPEC-RTE**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-ING**（PA）；**W-ING-SEED**（LW-C） | **涵蓋完整（0 缺口）**。正式入口以真實 GPX 介面上傳（**NR**）與手動刪除／恢復（CL-ING-5、TI-ING-DELETE）揭露於 `DESIGN.md` §9.7、§10、§12、`README.md` |
| **AB-4**（FR3 典型與保守 ETA、停等寬放、不稱 P90） | **SPEC-B1**（PA）；**SPEC-RTE**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-DOC v1**（PA）／**v3**（PA） | **涵蓋完整（0 缺口）** |
| **AB-5**（FR4 氣象署預報與民用暮光終、規則 3、真實預報回應紀錄） | **SPEC-RTE**（PA）；**SPEC-SRC**（PA，含 W-SRC-PROBE／W-SRC-PROBE-2，LW-C）；**SPEC-WX**（PA）；**SPEC-CONF**（PA）；**W-LIVE-2**（LW-C，B3 實際執行）；**SPEC-DOC v3**（PA）；**W-LIVE-4**（**PENDING**，B4 上 AB-5 實際執行之待定 owner，未記為有證據；若 G-RB 回復 B3 則維持 W-LIVE-2） | **涵蓋完整（0 缺口）**。跨縣市限制、預報有效期間、R-1 **REL** 與 TI-CWA-LIMIT NOT VERIFIED 揭露於 `DESIGN.md` §9.7、§12、`README.md` |
| **AB-6**（FR5 沿線加油站與檢查點、逐段油量檢查、封路模擬來源） | **SPEC-RTE**（PA）；**SPEC-CON**（PA）；**SPEC-VAL**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-SRC**（PA） | **涵蓋完整（0 缺口）**。無真實路況來源（規則 4 UNKNOWN）與首次規劃加油（R-1 **REL**）揭露於 `DESIGN.md` §9.7、§11、§12、`README.md` |
| **AB-7**（FR6 規則 1–5 三值判定、狀態、重規劃、無可行解、`validator` 匯入限制） | **SPEC-B1**（PA）；**SPEC-CON**（PA）；**SPEC-VAL**（PA）；**SPEC-PLN**（PA）；**SPEC-APP**（PA-cond）；**SPEC-WX**（PA） | **涵蓋完整（0 缺口）**。固定模板規則 5 論證（INV-T）與規則 5 限制 L1～L9 揭露於 `DESIGN.md` §12 與 `rule5.py` docstring |
| **AB-8**（FR7 Profile 區與三畫面、UI-0 Skeleton 通過 UI Delta Review） | **SPEC-UI0**（PA）；**UI Delta Review**（ACC）；**SPEC-APP**（PA-cond）；**SPEC-ING**（PA）；**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。UI 實作紀錄（含 DELTA §10 vs §14.1）揭露於 `docs/ui/UI_CR01_DELTA.md` §14 |
| **AB-9**（最小領域知識庫與詞彙表＋實際整合） | **SPEC-KB v1**（PA：KB-1、KB-2、KB-3、L1）＋**SPEC-KB v1.1**（KB11-SIA：DD-KB-7 v1.1 提示，不含實際執行）；**W-LIVE-2**（LW-C，B3 實際執行，`citations` 空）；**W-LIVE-3**（LW-C，`audit/20261205-live3-c1-r1.md` PASS，事件 447，B3 實際執行，`citations` 空）；**W-LIVE-4**（**PENDING**，D-65 授權，B4 上 AB-9 實際執行之待定 owner，未記為有證據）；**SPEC-DOC v3**（PA；後續 TI-J-DOC／TI-KB11-DOC 依 G-RB 更新） | **涵蓋完整（0 缺口）**。W-LIVE-2／W-LIVE-3 皆未產生附來源說明，AB-9 目前維持未完成（FAIL，由 W-OC1-JUDGE 判定）；若 G-RB 未成立則回復 B3 並依 D-65 (B) 於 TI-J-DOC 如實揭露；知識庫深度缺口 G-1～G-4（D-53）揭露於 `DESIGN.md` §7、§12、`README.md` |
| **AB-10**（NFR1–NFR5 可追溯、隱私、UNKNOWN、模擬標示） | 全部功能 Specs（**B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、KB v1、ING、CONF**，全數 PA）＋**SPEC-KB v1.1**（KB11-SIA：出處可追溯與 fail closed 不變，KB7-AC5／AC10）＋**SPEC-DOC v1**（PA）／**v3**（PA）＋release gate 私有檔計數 0 | **涵蓋完整（0 缺口）**。第三方外送內容與不宣稱只留在本機揭露於 `DESIGN.md` §10、§12、`README.md` |
| **AB-11**（E1 Lite 與 E2 程式、題庫、Oracle、凍結清單與分析計畫） | **SPEC-B1**（PA）；**SPEC-R1**（PA）；**SPEC-E1**（PA）；**FM-20261120-01**＋**W-E1-RUN**（LW-C）；**SPEC-E2**（PA）；**SPEC-WX**（PA）；**`derivation-e2-stage2-data.md`**（LW-C）；**E2FM-20261129-01**（LW-C）；**`derivation-e2-run.md`**（LW-C）；**SPEC-DOC v3**（PA） | **涵蓋完整（0 缺口）**。E2 重現以凍結 commit `73a6bfc` 為準（EF-6 指紋差異，TI-KB-E2-VERIFY）揭露於 `DESIGN.md` §10、§12、`README.md`；本 Spec 不觸及 D-39 凍結檔 |
| **AB-12**（`README.md` 與 `DESIGN.md` 依實際狀態更新、實際跑過、對照一致、Results 誠實） | **SPEC-DOC v1**（PA）；**SPEC-DOC v2**（PA）；**SPEC-DOC v3**（PA，B3 基線，C-1 滿足）；後續 **TI-J-DOC**（含 TI-KB11-DOC 與採用 B4 時之 AB-12 11 指令重跑，待 G-RB 後 derive） | **涵蓋完整（0 缺口）**。SPEC-DOC v3 §8.2 已知不涵蓋項維持揭露；採用 B4 或回復 B3 後之文件同步與 AB-12 再判定已由 `derivation-spec-kb-v1.1.md` §9 追蹤 |
| **AB-13**（整合條件：pytest 全通、release gate 私有檢查通過、每份 Spec SIA closure 與 DA phase acceptance） | 先前 18 份 derived Specs（**B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、DOC v1、DOC v2、ING、KB v1、CONF、DOC v3**）均已 SIA closure 且 DA phase acceptance（18／18 PA，SPEC-DOC v3 C-1 已於事件 439 滿足）；第 19 份 **SPEC-KB v1.1**（KB11-SIA，本 record 完成 §4.7 五範圍與本覆蓋表，待派工者 `fs96` 與 DA phase acceptance）；SPEC-ACQ 未 derive（R-1 依 D-61 放掉並揭露） | **涵蓋完整（0 缺口）**。最終合併 commit 之 release gate 與各 AB 最終判定屬 W-OC1-JUDGE |

---

## 7. Findings 與 NOT VERIFIED 項目

### 7.1 Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

### 7.2 NOT VERIFIED／NOT RUN 項目

| ID | 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- | --- |
| **NV-1** | `git` 相關核對（`HEAD`＝`2d142b0`、`git diff --name-status 60e1e33..2d142b0`、`git show --stat 058b19e`、凍結路徑與 B3 之 `git diff --quiet`、`git diff -U0` hunk、KB7-AC11 回復演練、私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`＝0、commit 訊息核對），以及 `test_planner_kb.py`（3 筆）與 `test_planner_pln5.py`（7 筆）之 `test_lf_line_endings`（內含 `git ls-files` 呼叫） | NOT VERIFIED／NOT RUN | 本專用 worktree 之 `.git` 指向 sandbox 外主儲存庫，依硬禁令不繞過 sandbox 或存取 worktree 外路徑；已採派工者主 checkout 證據（§2.2），且三個受審檔工作樹位元組已於 V-1 自行確認無 BOM、CR＝0 | Orchestrator（派工者） |
| **NV-2** | 完整 `python -m pytest -q` 套件與 AppTest（`tests/test_conf_integration.py`、`tests/test_app_product_entry.py`、`tests/test_app_*.py`） | NOT RUN | agy sandbox 封鎖 loopback（AppTest 不可執行）且完整套件於先前 agy session 曾停滯；依 tool-use notes 不執行，由 Executor 回報（`17382 passed`）與派工者乾淨 worktree、全新 venv 之 `fs96` 承載 | Orchestrator（派工者） |
| **NV-3** | 本次派工（run record 事件 449）之 agy session 層級 binding 證據與 model diversity 確立 | NOT VERIFIED | 依 Bindings §3.3 (3) 與派工說明，於本審查返回後由派工者核對並記入 run record | Orchestrator（派工者） |
| **NV-4** | SPEC-KB v1.1 §8.1 已知不涵蓋項及需真實 API／私有資料／外部授權之項目（AB-9 實際執行、真實模型在 v1.1 提示下是否會引用、v1 PA §3 NOT COVERED 1～6、W-LIVE-4 支出與 RB-7 路徑、文件同步 TI-KB11-DOC、AB-12 B4 重跑、GitHub Issues 關閉與 push） | NOT VERIFIED | 屬 §8.1 明確排除範圍（NOT IN SCOPE）或 W-LIVE-4／RB-1／RB-2／RB-4／RB-7 保留範圍 | acceptor / W-LIVE-4 / Design Authority |

---

Verdict: PASS
