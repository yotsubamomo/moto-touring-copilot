# Decision record — Issue #34（PLN-2）的 BLOCKED-34-1 與 C-13：`planner` package 的匯出與匯入隔離（PLN-2～PLN-6）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue34-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），在 #34 的 R1 之前轉交 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` DD-PLN-1～DD-PLN-3、§6.0 的禁令與 E-9、PLN-2～PLN-6） |
| 讀過的證據 | `docs/governance/records/worklog/issue-34.md` 第 1、5（D-18）、6、12 節（實作 commit `694b2d1`，worklog `5cf5c91`，pytest `9182 passed`）；`src/moto_copilot/planner/` 全部檔案（`__init__.py` 全文；`types.py`、`profile.py`、`understand.py`、`breaks.py` 的匯入）；`tests/test_planner_pln1.py` 第 48～49 行（`PLANNER_DIR`、`PLN1_FILES`）、第 1117～1275 行（E-9 的常數、`_imports`、`_violations`、四個 E-9 測試、`test_package_exports`）；`tests/test_planner_pln2.py` 的 E-9 測試（第 1440～1520 行附近）；`derivation-spec-pln.md` §4.1、§6.0、§6.2～§6.6、§13；`decision-20261121-issue33-qda.md`；`decision-20261120-issue29-qda.md` 第 7 節（QDA-29-03 的作法） |
| **結論** | **`planner/__init__.py` 維持 PLN-1 現在的內容，之後的 Ticket 一律不修改它**；PLN-2～PLN-6 的公開名稱只由各自的子模組提供，G-APP 的入口是 `moto_copilot.planner.run`（PLN-6）。因此 BLOCKED-34-1 與 C-13 都**不需要修改任何既有測試**：PLN-1 的 E-9 測試照原樣有效，而且成為「`import moto_copilot.planner` 很輕、不載入 `routes`、`pace`、`validator`、LLM 與 HTTP」的永久檢查。#34 的產物**不需要修改程式或測試**，只更新 worklog（R-34-1、R-34-2）。不改變 accepted 語義；沒有 escalation |

## 1. 問題

1. **BLOCKED-34-1。** §6.0 允許每張 PLN Ticket「`planner/__init__.py`（只增加匯出）」，但 PLN-1 的既有測試 `test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan[__init__.py]` 只允許 `__init__.py` 匯入 `moto_copilot.plan`、`planner.form`、`planner.guard`（`PLN1_ALLOWED_PROJECT`），而 §6.0 禁止修改既有測試。
2. **C-13。** PLN-1 的 `RUNTIME_FORBIDDEN` 與兩個 `python -I` 測試斷言 `import moto_copilot.planner` 之後沒有載入 `validator`、`sources`、`routing`、`routes`、`pace`、`ingest`；PLN-3 之後的模組必然使用其中幾個（DD-PLN-3）。若它們在 package 匯入時被載入，這些測試會失敗。
3. 一併：`planner/__init__.py` 最後的匯出方式；每張 PLN Ticket 的 E-9 怎麼表達。

## 2. 裁決

### 2.1 `planner/__init__.py` 的最終形態（CL-PLN-10）

**`planner/__init__.py` 維持 PLN-1 的內容（只匯出 `form` 與 `guard` 的名稱），PLN-2～PLN-6 都不修改它；§6.0 中「`planner/__init__.py`（只增加匯出）」的許可，對 PLN-2～PLN-6 撤回。** 各 Ticket 的公開名稱由它自己的子模組提供（每個模組有 `__all__`）：`moto_copilot.planner.types`、`.profile`、`.understand`、`.breaks`（PLN-2）、`.evaluate`（PLN-3）、`.replan`（PLN-4）、`.llm`（PLN-5）、`.assemble`、`.run`（PLN-6）。**G-APP 與其他呼叫者的入口是 `moto_copilot.planner.run`**（`start_plan`、`continue_plan` 與 `Outcome` 的型別，RN-1）。

理由：

1. **DD-PLN-1 沒有要求 `__init__.py` 匯出全部的名稱**，只限制它「只匯出確定性部分的公開名稱」；§6.0 的那句話是許可，不是要求。所以不匯出不違反任何 AC。
2. **輕的 package 匯入本身是有價值的不變條件。** `import moto_copilot.planner`（例如只為了表單檢查）不應該載入 `routes`、`pace`、`validator`，更不應該接近 LLM 或 HTTP。保持 `__init__.py` 不變，PLN-1 的 E-9 測試就繼續成立，而且自動成為之後每一張 Ticket 都必須維持的檢查——不需要修改既有測試，也不需要延後載入（`__getattr__`）的機制。
3. **不採用的做法。** (a) 授權修改 `PLN1_ALLOWED_PROJECT`（QDA-29-03 的作法）：可以，但它會讓 package 匯入載入 PLN-3 之後的重模組，C-13 的執行期檢查就必須放寬，使「package 匯入不載入 `routes`、`pace`、`validator`」這個保證消失。(b) 延後載入：與 `validator/__init__.py` 相同的機制可行，但這裡沒有需要它的呼叫者，增加的只是複雜度。(c) 延到 PLN-6 一次匯出：與 (a) 有同樣的執行期問題。

### 2.2 C-13：PLN-1 的執行期檢查

**不修改。** 在 2.1 之下，`import moto_copilot.planner` 只載入 `planner.form`、`planner.guard` 與 `moto_copilot.plan`，`RUNTIME_FORBIDDEN` 與兩個 `python -I` 測試照原樣成立。PLN-3 之後的模組只有在呼叫者匯入該子模組時才載入，這不在 PLN-1 那兩個測試的範圍內，所以不會使它們失敗。`test_e9_ast_no_deterministic_planner_module_imports_the_llm_part`（走訪 `planner/` 下 `llm/` 以外的全部 `.py`）也照原樣適用於之後的全部模組，正是 DD-PLN-2 要的檢查。

**PLN-1 的既有測試**（`tests/test_planner_pln1.py`）在 PLN-2～PLN-6 中**一律不得修改**（§6.0 的原則不變；本 record 不授權任何例外）。

### 2.3 每張 PLN Ticket 的 E-9（CL-PLN-11，取代 §6.0 E-9 的第二句）

§6.0 的 E-9 原文是「DD-PLN-2 的隔離以 AST 測試證明；子行程 `python -I -c "import moto_copilot.planner"` 之後 `sys.modules` 沒有 `anthropic` 與 `moto_copilot.planner.llm`」。改寫為每張 Ticket 對**自己新增的模組**證明：

1. **AST**：該 Ticket 新增的每一個 `.py` 只匯入 DD-PLN-3（`llm/` 以外）或 LM-\*（`llm/` 之內）允許的模組；`llm/` 以外的模組不匯入 `moto_copilot.planner.llm`、`anthropic`、`openai`、任何 HTTP client（`httpx`、`requests`、`urllib3`、`aiohttp`、`http`、`urllib`、`socket`、`ssl`）；沒有 `open`、檔案寫入、`logging`、`print`，也不讀環境變數（`llm/transport.py` 依 LM-3 讀 `ANTHROPIC_BASE_URL` 是唯一例外）。
2. **執行期**：`python -I -c "import moto_copilot.planner.<該 Ticket 的每一個新模組>"` 之後，`sys.modules` 沒有 `anthropic`、`openai`、`moto_copilot.planner.llm`（`llm/` 以外的模組）、任何 HTTP client 的請求端模組（`urllib.request`、`http.client`、`socket`、`ssl` 等）、`experiments`；允許出現 DD-PLN-3 列出、而且該模組確實使用的 `moto_copilot` 模組（例如 PLN-3 的 `routes`、`pace`、`validator`）。
3. **PLN-5（`planner/llm/`）**另外證明：`import moto_copilot.planner.llm`（含各子模組）之後 `sys.modules` 沒有 `anthropic`；只有在以假的 `client_factory` 以外的方式建立 `AnthropicTransport` 的 client 時才匯入（LM-3、LM-11；測試只用假的工廠，所以測試中永遠不載入真的 SDK）。
4. **共通**：PLN-1、PLN-2 的既有 E-9 測試保持通過（它們檢查 package 的輕匯入與 PLN-1、PLN-2 自己的模組）。

## 3. 必要的 deltas

### 3.1 #34（PLN-2）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-34-1 | **不修改 `planner/__init__.py`**（現況就是本 record 的最終形態）；BLOCKED-34-1 依本 record 結案。`test_the_pln1_package_exports_are_unchanged` 保留（它記錄 CL-PLN-10 的不變條件） | — |
| R-34-2 | worklog：第 6 節與第 12 節的 BLOCKED-34-1、C-13 改為引用本 record，狀態改為 `DONE_WITH_CONCERNS`（不再 BLOCKED）；說明 PLN-2 的 E-9 已依 CL-PLN-11 第 1、2 點證明（`test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows`、`test_e9_python_isolated_pln2_modules_load_no_llm_and_no_routing` 等）。不改程式、不改測試 | `docs/governance/records/worklog/issue-34.md` |

#34 的 R1 可以直接以現在的 subject（加上 R-34-2 的 record-only 修改）進行；本 record 沒有產生程式的 delta。

### 3.2 PLN-3～PLN-6

| ID | Ticket | Requirement |
| --- | --- | --- |
| R-34-PLN-1 | PLN-3～PLN-6 | 不修改 `planner/__init__.py` 與 `tests/test_planner_pln1.py`、`tests/test_planner_pln2.py`；新模組的公開名稱以 `__all__` 在各自的子模組提供；E-9 依 CL-PLN-11 |
| R-34-PLN6-1 | PLN-6 | `moto_copilot.planner.run` 是對外的入口：`start_plan`、`continue_plan`、`Outcome` 的各型別（RN-1、CL-PLN-2 的 `PreparationFailed`）都在 `run` 的 `__all__`；整合測試從 `moto_copilot.planner.run` 匯入，不從 package 匯入 |
| R-34-PLN45-1 | PLN-4、PLN-5 | REPLAN、EXPLAIN 的輸入輸出型別一律使用 PLN-2 在 `planner/types.py` 定義的名稱與欄位（worklog D-18 的 `ReplanInput`、`ReplanCandidate`、`ReplanCheckpoint`、`ReplanBreak`、`ReplanRefuelStop`、`ReplanChange`、`ExplainInput`），不另定一份；若 #34 的 R1 對這些欄位名稱有 finding，以其處置為準 |
| — | G-APP | 匯入 `moto_copilot.planner.run`（與表單檢查時的 `moto_copilot.planner`），不依賴 package 匯出 PLN-2 之後的名稱 |

C-7（REPLAN／EXPLAIN 的欄位名稱由 PLN-2 命名）：RP-7、LM-9 沒有寫定的欄位名稱由實作的 Ticket 命名屬 HOW，本 DA 不另行裁決；是否合乎 RP-7、LM-9 的內容由 #34 的 R1 判讀。R-34-PLN45-1 只確保之後只有一份定義。

## 4. Clarifications（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-10 | DD-PLN-1、§6.0：`planner/__init__.py` 維持 PLN-1 的內容，PLN-2～PLN-6 不修改它（§6.0 的「只增加匯出」許可對它們撤回）；公開名稱由子模組提供；對外的入口是 `moto_copilot.planner.run`。`import moto_copilot.planner` 只載入 `form`、`guard` 與 `plan`，是永久的不變條件 |
| CL-PLN-11 | §6.0 E-9：每張 Ticket 對自己新增的模組以 AST 與 `python -I -c "import moto_copilot.planner.<module>"` 證明隔離（本 record 第 2.3 節）；`planner/llm/` 的模組在匯入時不載入 `anthropic`；PLN-1、PLN-2 的既有 E-9 測試保持通過、不得修改 |

## 5. 是否改變 accepted 語義；escalation

**否。** DD-PLN-1 與 DD-PLN-2 的內容不變；撤回的是 §6.0 中一句許可，加上 E-9 的表達方式，都是本 DA 自己的 SPEC-PLN 操作定義（治理 §5.3 第 2 類），沒有放寬任何隔離（反而把「package 匯入很輕」變成永久的檢查）；沒有修改既有測試，沒有新增 Must。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（E-DA/D1：三種做法的後果可由 DD-PLN-1、DD-PLN-2 與既有測試的用意裁決；E-DA/D2：本 DA 先前沒有對這個問題作過被推翻或爭議的決定，§6.0 的許可與 PLN-1 的測試之間的衝突是本 DA 起草時沒有注意到的，本 record 由本 DA 自己解決）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (BLOCKED-34-1, C-13): `planner/__init__.py` 維持 PLN-1 的內容，PLN-2～PLN-6 不修改它，公開名稱由子模組提供，入口是 `moto_copilot.planner.run`（CL-PLN-10）；每張 Ticket 對自己的新模組證明匯入隔離（CL-PLN-11）；不修改任何既有測試；#34 只更新 worklog（R-34-1、R-34-2）；不改變 accepted 語義；沒有 escalation。
