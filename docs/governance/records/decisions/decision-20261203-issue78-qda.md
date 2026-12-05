# Decision record — Issue #78（KB-2）的 C-1（既有測試的允許清單）與 C-2（數字規則的承擔）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue78-qda`（v1） |
| 日期 | 2026-12-03 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 333；branch `oc1-run7-e2`，HEAD `b8ced6e`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；AB-9、AB-10、AB-13 |
| 受影響的 Spec | SPEC-KB v1（`derivation-spec-kb.md`）：DD-KB-1、DD-KB-6、DD-KB-7、§6.0、§6.2（KB-2） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-78.md`（`c40a845`）第 7 節 D-1、第 8.4 節、第 10 節 C-1～C-4；實作 `dd01eb0` 中各模組的匯入：`planner/types.py`（`..kb.store` 的 `KbExcerpt`、`_DOC_ID`）、`planner/run.py`（`..kb.store` 的 `KnowledgeBase`、`search`；`.kb_query` 的 `query_terms`）、`planner/llm/steps.py`（`from . import … explain_kb …`）、`planner/kb_query.py`（`plan.schema`、`plan.tables`、`assemble` 的三個名稱、`collections.abc`、`types`）、`planner/llm/explain_kb.py`（`_fixed`、`prompts`、`copy`）；`tests/test_planner_pln5.py` 的 `LLM_FILES`、`LLM_ALLOWED_PROJECT`、`LLM_ALLOWED_OTHER`、`CL_PLN_11_FORBIDDEN`、`_llm_violations`、`test_ac3_lm7_the_usage_is_only_given_to_the_caller`；`tests/test_planner_pln2.py` 的 `PLN2_ALLOWED_PROJECT`、`_violations`、`FORBIDDEN_STDLIB`；`tests/test_integration_pln.py` 的 `PLN6_ALLOWED_PROJECT`、`CL_PLN_11_FORBIDDEN`、`_pln6_violations`；`tests/test_planner_kb.py` 的 AC(7) 測試（`test_ac7_kb_query_imports_only_plan_and_the_assembly_by_ast`、`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast`、`test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging`、`test_ac7_dd_kb_1_the_planner_imports_only_kb_store`）；`planner/llm/prompts.py` 第 264 行的 EXPLAIN 規則；KB-1 的 `kb/store.py`（只匯入標準函式庫） |
| **結論** | **C-1：允許 KB-2 以 targeted correction 只做這四處既有測試的修改**（CL-KB-3，固定的允許清單）。這四處失敗是 SPEC-KB §6.2 自己規定的設計（DD-KB-1、DD-KB-6）與既有允許清單的必然衝突，是本 DA 在 derivation 中漏列的檔，不是 Executor 的偏離。新增的匯入不違反 DD-KB-6、DD-PLN-3／CL-PLN-11 的意圖。**C-2：現行實作在契約內**（CL-KB-4）。不改變 accepted 語義；不需要 acceptor；沒有 escalation |

## 1. C-1：四個既有測試

### 1.1 判定

1. **衝突的來源是 derivation，不是實作。** §6.2 (2) 規定 `ExplainOutput` 加 `cited_doc_ids`、`ExplainInput.kb_excerpts` 的型別是 `KbExcerpt`（所以 `types.py` 要匯入 `kb.store`）；§6.2 (3)、(4) 規定 `steps.py` 使用 `explain_kb.py` 的常數；§6.2 (6) 規定 `run.py` 核對 `KnowledgeBase` 並以 `query_terms` 檢索。既有的四個測試把欄位清單與匯入允許清單寫死，§6.2 的「檔」只列了「斷言 `citations` 恆為空」的測試，§6.0 又禁止修改其他既有測試檔。完整 pytest 通過（AC(1)）與這些規定不能同時成立。Executor 沒有以動態匯入繞過允許清單，是正確的處理（繞過會使 CL-PLN-11 的 AST 檢查失效）。
2. **修改允許清單是最小、也是正確的做法。** 其他做法——(a) 以 `TYPE_CHECKING` 或函式內的匯入避開 AST 檢查、(b) 把 `kb_excerpts` 的型別改為一般 tuple 而不是 `KbExcerpt`、(c) 在 `steps.py` 複製 `explain_kb.py` 的常數——都會弱化驗證或違反 §6.2 的設計；(d) 把四個測試從 AC(1) 的範圍排除，會使既有的隔離檢查不再涵蓋這三個模組。所以只把 §6.2 已規定的匯入與欄位加進既有清單。
3. **四個測試的原本意圖不變**：
   - `test_ac3_lm7_the_usage_is_only_given_to_the_caller`（LM-7）的意圖是用量只交給呼叫者、不出現在 `ExplainOutput`。`cited_doc_ids` 是 DD-KB-6 (3) 規定的輸出欄位，不是用量；測試的其他兩個斷言（`transport.usage()` 的型別、`repr`）不變。
   - `steps.py` 加 `moto_copilot.planner.llm.explain_kb`：同一個 `llm` 套件中的模組，它的匯入只有 `planner.llm._fixed`、`planner.llm.prompts` 與 `copy`（`test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast`），以 `python -I` 匯入時不載入 LLM client、HTTP 或 `logging`（`test_ac7_python_isolated_import_loads_no_llm_client_no_http_and_no_logging`）。`steps.py` 的其他允許項與 `LLM_ALLOWED_OTHER` 不變，所以 client 與 HTTP 仍只在 `transport.py`。
   - `types.py`（PLN2）與 `run.py`（PLN6）加 `moto_copilot.kb.store`：DD-KB-1 規定 `kb.store` 只匯入標準函式庫，且 `planner` 只匯入 `kb.store`、不匯入 `kb.vocabulary`。前者由 KB-1 的 AC(5) 測試證明，後者由 `test_ac7_dd_kb_1_the_planner_imports_only_kb_store` 證明。允許項是 `moto_copilot.kb.store`，不是 `moto_copilot.kb`，所以 `kb.vocabulary` 仍會被兩個清單拒絕。
   - `run.py` 加 `moto_copilot.planner.kb_query`：`kb_query` 只匯入 `plan.schema`、`plan.tables` 與 `assemble` 的三個名稱（`test_ac7_kb_query_imports_only_plan_and_the_assembly_by_ast`），不載入 `planner.llm`、LLM client、HTTP 或 `logging`。`assemble` 本來就在 `PLN6_ALLOWED_PROJECT`。
   - 三個 `…_FORBIDDEN`／`FORBIDDEN_STDLIB` 清單與三個「檢查器會抓到該抓的」負面測試（`test_e9_the_llm_import_checker_catches_what_it_must`、`test_e9_the_import_checker_catches_what_it_must`、`test_e9_the_pln6_import_checker_catches_what_it_must`）不修改，仍須通過。
4. **共用清單的副作用可以接受。** `PLN2_ALLOWED_PROJECT` 是 `PLN2_FILES` 四個模組共用的，`PLN6_ALLOWED_PROJECT` 也是共用的；加入的項目使其他模組在 AST 檢查上也能匯入 `kb.store`／`kb_query`。這不違反 DD-KB-1（`planner` 可以匯入 `kb.store`），而且 KB-2 的檔案範圍沒有讓其他模組這樣做。為一個模組拆分共用清單的改動更大，不採用。
5. **私有名稱的使用**（worklog C-3：`types.py` 匯入 `kb.store._DOC_ID`，`explain_kb.py` 匯入 `prompts` 的私有名稱）不由本 record 裁決，照原來的安排交 R1。CL-KB-3 的允許項以模組為單位，**不構成**對私有名稱用法的認可。

### 1.2 誰在哪裡做

**KB-2（#78）的 targeted correction**，同一張 Ticket、由 KB-2 的 Executor 進行：只做 CL-KB-3 的四處修改，重跑完整 pytest（0 failed），更新 worklog（AC(1) 的結果、AC → 測試對照、第 10 節 C-1 的處置引用本 record）。程式（`dd01eb0` 的七個檔）不修改。以 `git commit --only` 提交，只含三個測試檔；worklog 另一個 commit，或同一個 commit，依 Orchestrator 的派工。

## 2. C-2：DD-KB-6 (6) 的數字規則

**判定：現行實作（worklog D-1）在契約內。** DD-KB-7 寫定了 `EXPLAIN_KB_SYSTEM` 的全部附加文字，並要求 `EXPLAIN_SYSTEM` 的每一條「- 」規則逐字包含；其中「- 不寫輸入沒有的數字，包括序號與次數。」（`prompts.py` 第 264 行）就是 DD-KB-6 (6) 所說的規定：`kb_excerpts` 是輸入的一部分，摘要不含數字（DD-KB-2），所以任何來自知識庫的數字都是「輸入沒有的數字」。DD-KB-6 (6) 的「另規定」指的是 `EXPLAIN_KB_SYSTEM` 中有這條規則，不是要求在 DD-KB-7 之外再加一句；在 DD-KB-7 之外加字反而偏離 DA 文字。規則 5 的關卡（AS-4）仍是最後的防線。以 CL-KB-4 寫定。

## 3. Clarifications（追加在 `derivation-spec-kb.md` 第 16 節）

| ID | 對象 | Clarification（固定文字） |
| --- | --- | --- |
| CL-KB-3 | §6.0、§6.2 的「檔」；KB-2 AC(1) | KB-2 另外只能修改下列三個既有測試檔中的四處，每處只做所寫的增改，不刪除或改寫其他項目、斷言或測試：(a) `tests/test_planner_pln5.py` 的 `test_ac3_lm7_the_usage_is_only_given_to_the_caller`：`["text"]` 改為 `["text", "cited_doc_ids"]`；(b) 同檔的 `LLM_ALLOWED_PROJECT["steps.py"]`：加一項 `"moto_copilot.planner.llm.explain_kb"`；(c) `tests/test_planner_pln2.py` 的 `PLN2_ALLOWED_PROJECT`：加一項 `"moto_copilot.kb.store"`；(d) `tests/test_integration_pln.py` 的 `PLN6_ALLOWED_PROJECT`：加兩項 `"moto_copilot.kb.store"`、`"moto_copilot.planner.kb_query"`。`LLM_FILES`、`LLM_ALLOWED_OTHER`、兩個 `CL_PLN_11_FORBIDDEN`、`FORBIDDEN_STDLIB` 與三個「檢查器會抓到該抓的」負面測試不修改。不得以動態匯入、`TYPE_CHECKING` 或函式內的匯入避開這些檢查 |
| CL-KB-4 | DD-KB-6 (6)、DD-KB-7 | DD-KB-6 (6) 的「`EXPLAIN_KB_SYSTEM` 另規定不得寫出輸入沒有的數字」，由 DD-KB-7 逐字包含的 `EXPLAIN_SYSTEM` 規則「- 不寫輸入沒有的數字，包括序號與次數。」承擔（`kb_excerpts` 是輸入的一部分）。`EXPLAIN_KB_SYSTEM` 在 DD-KB-7 的文字之外不另加句子 |

本節是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類），不改變 accepted 語義，SPEC-KB 的版本不變；`derivation-spec-kb.md` 第 1～15 節沒有改動。

## 4. 對進行中工作的指示

| 對象 | 指示 |
| --- | --- |
| **KB-2 的 Executor** | 依 CL-KB-3 做四處修改；不修改 `dd01eb0` 的程式；重跑完整 pytest，結果必須是 0 failed（含 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 與三個負面測試）；worklog 寫明 AC(1) 的新結果、四處修改的位置與 C-1、C-2 的處置引用本 record；狀態由 BLOCKED 改為 DONE 或 DONE_WITH_CONCERNS |
| **KB-2 R1** | subject 是 `dd01eb0` 加上 targeted correction 的 commit（範圍以修正後的 commit 為準）。原本的範圍不變，另加：(1) 三個測試檔相對於 `dd01eb0` 的 diff 恰為 CL-KB-3 的四處、沒有其他增刪；(2) CL-KB-3 列為不修改的清單與負面測試確實沒有改動；(3) C-2 依 CL-KB-4 核對：`EXPLAIN_KB_SYSTEM` 沒有額外的數字句子**不是** finding。C-3（私有名稱）、C-4（突變複本排除 `test_lf_line_endings`）照原來的安排由 R1 核對，本 record 不裁決 |
| **SPEC-KB 的 SIA** | CL-KB-3、CL-KB-4 屬 SPEC-KB 的契約 |
| **E2 凍結** | 不受影響：修改的是既有測試的允許清單，不是 E2 的測試或凍結檔；兩個 `prompts.py` 的位元不變（worklog 第 8.4 節的 E2 測試都通過） |

## 5. 是否改變 accepted 語義；escalation

不改變：CL-KB-3 只把 §6.2 已規定的匯入與欄位加入既有的檢查清單，補上 derivation 漏列的檔，隔離的規則（不匯入 LLM client、HTTP、`logging`；`validator` 不匯入 `planner`；`planner` 只匯入 `kb.store`）不變。CL-KB-4 確認 DD-KB-6 (6) 與 DD-KB-7 的關係。不新增 requirement、AC 或 scope 到 OC-1。不需要 acceptor。**Escalation：沒有**（E-DA/D1：其他做法都會弱化驗證或違反 §6.2，現有證據足以裁決；E-DA/D2：本 DA 對這兩題沒有被推翻或爭議的先前決定。§6.0 的檔案範圍漏列是本 DA 的疏漏，以本 record 補正）。

## 6. 受影響的 work items 與 evidence

- **Work items**：KB-2（#78）的 targeted correction 與 R1；SPEC-KB 的 SIA。
- **Evidence**：`dd01eb0` 的程式維持有效；worklog `c40a845` 的完整 pytest 結果（4 failed）由修正後的重跑取代；AC(2)～(8) 的證據不受影響。

Decision: C-1——允許 KB-2 以 targeted correction 只修改三個既有測試檔中的四處（CL-KB-3：LM-7 的欄位清單加 `cited_doc_ids`、`steps.py` 的允許清單加 `explain_kb`、PLN2 與 PLN6 的允許清單加 `kb.store`，PLN6 另加 `kb_query`；禁止清單與負面測試不變，不得以動態匯入避開）；這些匯入不違反 DD-KB-6、DD-PLN-3／CL-PLN-11 的意圖；C-2——現行實作在契約內，DD-KB-6 (6) 由 DD-KB-7 逐字包含的既有數字規則承擔（CL-KB-4）；R1 的範圍加上 CL-KB-3 的 diff 核對；不改變 accepted 語義；不需要 acceptor；沒有 escalation。
