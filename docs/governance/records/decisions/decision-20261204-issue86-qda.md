# Decision record — CONF-5（#86）的 DA concern C-1、C-2、C-3 與觀察 O-1

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-issue86-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record `run-20261127-oc1-run7.md` 事件 377，由 Orchestrator 寫入）：CONF-5（Issue #86）worklog §9 的 C-1、C-2、C-3 與 O-1 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §4 第 6 項、§5 DD-CONF-1、DD-CONF-8、DD-CONF-14、DD-CONF-15、§6.0、§6.5、§9 SCONF-AC4、§16～§20）→ Issue #86；acceptor 的 D-43（Q-CONF-1＝(A)）、D-45（W-LIVE-2 的子額度，其中 (b) 是 Streamlit 的真實規劃）、D-39（凍結檔）；上游：SPEC-PLN 的 LM-4、DD-PLN-2、SPLN-AC4、E-9（`derivation-spec-pln.md` 第 74、187、249、351 行）、SPEC-APP 的 DD-APP-3、FI-6、E-8、R-41-1；前例 CL-CONF-6、CL-CONF-9、CL-ING-7 (3)、`decision-20261118-issue12-ui0.md` 的 C-2 |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-86.md`（全文，`0c1282b`；當作待驗證的主張）；工作樹中 CONF-5 未提交的 `src/moto_copilot/product/backend.py`（第 51～80、140～150、270～314 行）、`tests/test_app_product_entry.py`（第 1～40、400～421、600～680 行）；HEAD 的 `app/main.py`（全文）、`tests/test_planner_pln5.py`（第 1～130、600～680、1540～1620、2098～2108 行）、`tests/test_planner_pln2.py` 的 `_imports`、`tests/test_app_page.py`（第 60～70、1300～1440、1520～1577 行）、`tests/test_app_results.py`（第 1085～1163 行）、`tests/test_app_weather.py`（第 560～611 行）、`tests/test_app_e2e.py`（第 1094～1153 行）、`tests/test_integration_pln.py`（第 1423～1434、2044～2054 行）、`tests/test_e2_manifest.py`（第 352～384 行）；`derivation-spec-pln.md`、`decision-20261121-spec-pln-phase-acceptance.md`（I-5、SPLN-AC4）、`derivation-spec-app.md`（FI-6、FI-7）、`decision-20261126-issue42-qda.md`（CL-APP-18）、`decision-20261118-issue12-ui0.md`（§3.3）、`decision-20261203-issue85-qda-2.md`、`decision-20261127-acceptor-authorizations.md`（D-19、D-39、D-43～D-45）、`decision-20261117-high-risk-categories.md`（§3.1、§4）、Bindings m9；派工提供的 Issue #86 本文的本機副本（repo 外，只讀第 17～19 行的範圍與檔表） |
| 證據的限制 | 本 session 的 Bash 工具無法啟動（harness 在執行任何指令之前回報錯誤），所以本 DA **沒有**執行 `git show 820e22b`、`git diff`、SHA-256 或任何測試。實作以**工作樹的檔案**閱讀；工作樹與 `conf5-impl-held`（`820e22b`）的位元相同是 Executor 的主張，本 DA **NOT VERIFIED**，由第 6.5 節第 1 步的核對承擔。第 3.3 節的起始行 1346 是本 DA 以行數推算的預期值，不是以 difflib 算出 |
| **結論** | **C-3：SPEC-CONF 的遺漏**（本 DA 在 derivation 中沒有列出 SPEC-PLN 固定「`src/` 中沒有任何地方建立 `SpendAuthorization`」與「`planner/llm/` 以外沒有模組匯入它」的兩個守衛）。以 **CL-CONF-10** 補正：兩個函式本體改為 DD-CONF-1／DD-CONF-14 的規則（只有 `product/backend.py`、只有一個呼叫、在函式之內、兩個引數取自設定的 `cap_usd` 與 `reference`；只匯入 `budget`、`transport`、`steps`），列入 CONF-5 的檔表；`tests/test_planner_pln5.py` **沒有**被雜湊或允許清單固定（只有 LF 的檢查）。**C-1：`app/main.py` 已在 §6.5 的檔表（確認）**；以 **CL-CONF-11** 授權 `tests/test_app_page.py` 的 `_allowed` 本體插入 3 行、`tests/test_app_results.py` 的 `AUTHORIZED_LINES` 追加第 8 對與期望起始行加 1 個、`APP2_PAGE_TEST_SHA256` **不變**；另發現本 DA 在 CL-CONF-9 之後的第二個固定：`tests/test_app_weather.py` 的 CL-CONF-9 自我檢查要求 `AUTHORIZED_LINES` 恰好 7 對，一併授權兩處修改。**C-2：AC(5) 不涵蓋 FI-6 欄位自己的值**（**CL-CONF-12**，釐清；測試的排除要收緊）。**O-1：不屬 CONF-5**，記為 **TI-CONF-FUEL-FMT**（SPEC-DOC v3 揭露）。在 OC-1 boundary 內；不改變 accepted 語義；不需要 acceptor；沒有 escalation |

## 1. 問題

Executor 依 SPEC-CONF v1 實作 CONF-5，保存在本機分支 `conf5-impl-held`（`820e22b`），因下列事項停止並回報（worklog §9）：

- **C-3**：DD-CONF-1 允許 `product` 匯入 `planner.llm` 的 `budget`、`transport`、`steps`；DD-CONF-14 (2) 要求後端建立 `SpendAuthorization`。`tests/test_planner_pln5.py::test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`（第 643 行）禁止 `src/moto_copilot` 中任何名為 `SpendAuthorization` 的呼叫；`::test_e9_nothing_outside_planner_llm_imports_it`（第 1580 行）禁止 `planner/llm/` 以外的任何模組匯入 `moto_copilot.planner.llm`。完整 pytest：2 failed（就是這兩個），17218 passed。
- **C-1**：DD-CONF-15 (1) 要求 `app/main.py` 有 `--config` 時呼叫 `moto_copilot.product.backend.load_backend`；`tests/test_app_page.py::test_e8_dd_app3_the_imports_of_the_app2_files` 以 `_allowed` 不允許這個匯入；修改 `tests/test_app_page.py` 又會觸發 R-41-1 守衛。
- **C-2**：FI-6 的路徑欄（`st.text_input(key=K_GPX)`）的值存在 session state；AC(5)「session state 中沒有路徑」是否涵蓋它。
- **O-1**：輸入 `55.5` 時「採用的條件」顯示 56%（`plan.fmt_pct`），規劃使用 55.5。

Executor 沒有修改、弱化或繞過任何守衛，沒有把依賴衝突的程式 commit 到 run 分支，做法正確。

## 2. C-3：SPEC-PLN 的兩個守衛（CL-CONF-10）

### 2.1 兩個守衛的原意

- **SPLN-AC4**（`derivation-spec-pln.md` 第 351 行）：「沒有支出：程式中沒有**自動**建立 `SpendAuthorization` 的路徑」。**LM-4**（第 187 行）：「程式中沒有任何地方自動建立它（不讀環境變數或設定檔）；**v1** 沒有任何產品入口建立它」。SPEC-PLN 的 phase acceptance（I-5）以「`src/` 中沒有任何建構呼叫」判定成立。測試把「v1 沒有產品入口」實作為「`src/` 中沒有任何呼叫」。
- **DD-PLN-2**（第 74 行）：「`planner/` 中 `llm/` 以外的模組不匯入 `moto_copilot.planner.llm`」——確定性部分與 LLM 部分的隔離。E-9 的測試把範圍擴大為「`src/moto_copilot` 中 `planner/llm/` 以外的全部模組」，當時沒有任何產品程式需要匯入它。
- 兩者的目的是：(i) 程式不會在沒有 acceptor 授權額度的情形下自己產生支出上限；(ii) 確定性的 Planner 不依賴 LLM 的部分。

### 2.2 SPEC-CONF 已經決定、但沒有處理這兩個測試

- `derivation-spec-conf.md` §4 第 6 項：產品建立 `SpendAuthorization` 的上限與出處**由設定檔提供**，數值必須等於 acceptor 授權子額度的 80% 以下（Bindings m9 RB-4）；設定檔沒有 `planner` 一節時 Planner 不就緒、不呼叫 API。DD-CONF-1 允許 `product` 匯入 `planner.llm` 的 `budget`、`transport`、`steps`；DD-CONF-14 (2) 寫定每個行程建立一次。SCONF-AC4 把 SPLN-AC4 改寫為「產品沒有在設定檔之外產生 `SpendAuthorization`」。
- acceptor 已接受這個做法的前提：D-43（正式入口從 `.env` 讀金鑰以使用真實的 Planner）與 D-45（W-LIVE-2 的 (b)「AB-1 的 Streamlit 一條來回行程」，程式上限 US$2.40）。
- 因此 LM-4 的「v1 沒有任何產品入口建立它」與「不讀設定檔」在 SPEC-CONF 中已經被修訂為「只在產品後端、只依設定檔的 `planner` 一節建立」，SPLN-AC4 的「沒有**自動**建立的路徑」照舊成立（沒有 `planner` 一節就沒有授權；上限與出處是 acceptor 授權的子額度）。DD-PLN-2 對 `planner/` 的隔離完全不變。**本 DA 在 derivation 中沒有列出固定舊規則的兩個測試，這是 SPEC-CONF 的遺漏**（與 CL-CONF-6 同類）。

### 2.3 考慮過的做法

| 做法 | 判斷 |
| --- | --- |
| (a) 修改兩個測試的函式本體，改為 DD-CONF-1／DD-CONF-14 的規則，而且比原規則更具體（唯一的檔、唯一的呼叫、在函式內、引數取自設定） | **採用**。守衛的目的（沒有自動的支出路徑；隔離可以列舉）照舊由測試證明 |
| (b) 以字串、`getattr` 或 `importlib` 間接建立或匯入，使 AST 掃描看不到 | 拒絕：規避守衛；也使 SCONF-AC4 無法以 AST 證明 |
| (c) 把建立 Planner 的程式移到 `planner/llm/` | 不可能：`budget.py`、`transport.py` 是 D-39 的凍結檔；新增 `planner/llm/` 的檔會改變 E2 的 EF-6 與 `test_e9_ast_llm_modules…` 的 `LLM_FILES`，比 (a) 動得更多 |
| (d) 由 `app/` 建立 | 拒絕：違反 DD-APP-5、E-8（`app/` 不得含 `SpendAuthorization`），也是兩個測試的 `app/` 部分要防止的 |

### 2.4 CL-CONF-10：可以修改的內容與精確的規則

**增列的檔與位置**：`tests/test_planner_pln5.py` 中**只限**下列兩個函式的本體（`def` 行與函式名稱不改；docstring 改寫並引用 CL-CONF-10）。

1. `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`：
   - 走訪 `src/moto_copilot` 之下全部 `.py`（與原本相同的範圍），收集每一個 `ast.Call`，其 `func` 的名稱（`ast.Name.id`，或 `ast.Attribute.attr`；與原本相同的取法）等於 `SpendAuthorization`。
   - 斷言收集到的呼叫**恰好一個**，位在 `product/backend.py`（相對於 `src/moto_copilot` 的 POSIX 路徑）。
   - 斷言這個呼叫位在某個 `ast.FunctionDef`／`ast.AsyncFunctionDef` 的本體之內（不在模組層級：匯入模組時不會建立）。
   - 斷言這個呼叫沒有 keyword 引數、恰好兩個位置引數，兩者都是 `ast.Attribute`，`attr` 依序是 `cap_usd`、`reference`（值取自設定檔的 `planner` 一節，DD-CONF-2、DD-CONF-14 (2)）。
   - 對 `app/*.py` 的檢查（第 652～654 行）**一字不改**。
2. `test_e9_nothing_outside_planner_llm_imports_it`：
   - 範圍、`len(paths) > 30` 與模組名稱的算法不變；對每個模組以 `pln2._imports` 取得匯入的名稱，取出等於 `moto_copilot.planner.llm` 或以 `moto_copilot.planner.llm.` 開頭的名稱。
   - 模組不是 `moto_copilot.product.backend` → 斷言沒有這類名稱（與原規則相同）。
   - 模組是 `moto_copilot.product.backend` → 每一個這類名稱都必須等於 `moto_copilot.planner.llm.<m>` 或以 `moto_copilot.planner.llm.<m>.` 開頭，`<m>` ∈ {`budget`, `transport`, `steps`}；`moto_copilot.planner.llm` 本身（例如 `from ..planner import llm`）與其他子模組（`privacy`、`prompts`、`explain_kb`）都不允許。
   - 對 `app/*.py` 的檢查（第 1592～1594 行）**一字不改**。
- **不變**：這兩個函式以外的 `tests/test_planner_pln5.py` 一字不改（含 `NEW_FILES`、`LLM_FILES`、其他 E-9 測試）；修改後的位元必須是 LF（`test_lf_line_endings` 涵蓋本檔）。
- **之後的範圍**：CONF-6（`product/__main__.py`）或 CONF-7 若需要在 `product/backend.py` 以外匯入 `planner.llm` 或建立 `SpendAuthorization`，須另有 DA 裁決；本授權只涵蓋 `product/backend.py`。
- **SPEC-PLN 的 phase acceptance 不重開**：它對當時的 subject 的判定（I-5、SPLN-AC4 PASS）照舊有效；LM-4 中「v1 沒有任何產品入口建立它」以本節與 `derivation-spec-conf.md` §4 第 6 項為之後的規則；`budget.py`、`transport.py` 本身仍不讀環境變數以外的設定（LM-3、LM-4 不變）。

### 2.5 這兩個測試是否被其他守衛固定

以 Grep 在 `tests/`、`src/`、`experiments/` 搜尋 `test_planner_pln5`，在 `tests/` 搜尋 `"tests" / "test_`、`tests/test_planner`、`EF-6`：

- `tests/test_planner_pln5.py` 被 `tests/test_e2_groups.py`（第 522 行）與 `tests/test_planner_kb.py`（第 34 行）以 `import test_planner_pln5 as pln5` 使用，只用它的輔助函式與常數（`understand_input`、`explain_from_plan_result`、`COMMON_ELEMENTS`、`STEP_ELEMENTS`、`EXPLAIN_NEGATIVE_RULES`），不呼叫這兩個測試。
- **沒有**任何雜湊、`AUTHORIZED_LINES` 類的允許清單或 `inspect.getsource` 固定 `tests/test_planner_pln5.py` 的內容。唯一的位元條件是同檔第 2100～2103 行的 LF 檢查（`NEW_FILES` 含本檔）。
- E2 的 EF-6 只涵蓋 `src/moto_copilot` 與 `experiments/e2` 的 `.py`（`tests/test_e2_manifest.py` 第 375～383 行），不含 `tests/`；D-39 的凍結檔清單也不含測試檔。
- 其他與 `SpendAuthorization`／`planner.llm` 相關的守衛（`tests/test_integration_pln.py` 第 1423～1434、2044～2054 行；`tests/test_app_backend.py`、`test_app_e2e.py`、`test_app_page.py`、`test_app_results.py` 對 `app/` 的掃描）只檢查 `planner/` 的模組或 `app/` 的檔，CONF-5 的實作不觸及它們（worklog §7.4 的完整 pytest 只有這兩個失敗，與此一致）。
- 搜尋只涵蓋上述樣式；以其他方式固定內容的測試若在完整 pytest 中失敗，CONF-5 照舊停止並回報。

## 3. C-1：`app/main.py` 的 `--config`（CL-CONF-11）

### 3.1 `app/main.py` 在 CONF-5 的檔表：確認

`derivation-spec-conf.md` §6.5 的「檔」列第一項就是 `app/main.py`；DD-CONF-15 (1) 寫定它的行為；DD-CONF-1 寫定「`app/` 中只有 `app/main.py` 可以匯入 `moto_copilot.product`」。缺的是：§6.5 只允許 `tests/test_app_page.py`「BE-2、FI-6、FI-7、E-9 的既有斷言」，而擋住的是 **E-8** 的 `_allowed`（DD-APP-3 的匯入允許清單），以及固定 `tests/test_app_page.py` 的兩個守衛。這是本 DA 在 §6.5 的遺漏（與 CL-CONF-8／CL-CONF-9 同類）。

### 3.2 `tests/test_app_page.py`：只限 `_allowed` 的本體

在 `_allowed`（HEAD 第 1338～1349 行）最後的 `    return False` **之前**，緊接在 `demo.py` 的兩行之後，**插入**下列 3 行（逐字；縮排是 4／8 個空格；LF）：

```python
    if path == APP_DIR / "main.py" and module == "moto_copilot.product.backend":
        # CL-CONF-11 (decision-20261204-issue86-qda §3): DD-CONF-1, DD-CONF-15 (1); only these two names.
        return names is not None and names <= {"ENTRY_ENV_FILE", "load_backend"}
```

- 只有 `app/main.py`、只有 `from moto_copilot.product.backend import …` 的形式（`import moto_copilot.product.backend` 的 `names` 是 None → 不允許）、只有這兩個名稱。`mtc_app` 的模組、`demo.py` 與 `moto_copilot.product` 的其他模組照舊不允許。
- `APP_ALLOWED`、`_imports`、`test_e8_dd_app3_the_imports_of_the_app2_files` 與 `test_e8_the_import_check_catches_what_it_must` 的本體**不改**；新規則的反向檢查放在 CONF-5 自己的新檔 `tests/test_app_product_entry.py`（第 3.5 節）。
- E-9 的 `test_e9_importing_mtc_app_page_and_the_main_entry_loads_no_llm_no_demo_no_skeleton`（第 1560 行）**不改**：它在 `import main` 的同等匯入之後禁止 `moto_copilot.planner.llm`，比 DD-CONF-1 嚴格；`product/backend.py` 在函式內延遲匯入 `planner.llm`，所以應照舊通過。若它失敗，停止並回報，不得放寬。

### 3.3 `tests/test_app_results.py`：R-41-1 的允許清單（CL-ING-7 (3)、CL-CONF-9 的做法）

只限：

1. `AUTHORIZED_LINES`：在既有 7 對之後**追加第 8 對**。「原文」是 APP-2 版本中 `_allowed` 的最後 3 行：
   ```
       if path.name == "demo.py" and (module == "mtc_demo" or module.startswith("mtc_demo.")):
           return True
       return False
   ```
   （連同各行結尾的 `\n`，共 3 行）；「新文」是同樣的前 2 行、第 3.2 節插入的 3 行、再加 `    return False\n`（共 6 行）。既有 7 對一字不改。
2. `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 中期望的起始行清單：原本的 `[321, 511, 1045, 1160, 1307, 1310, 1448, 1496, 1499]` **加上一個**新起始行，依行號排序。本 DA 推算的預期值是 **1346**（APP-2 版本中 `_allowed` 的 `    return False` 那一行：在它之前，現行檔相對 APP-2 的淨行數差只有 CL-CONF-8 在 1307／1310 的 +3，現行第 1349 行 − 3 ＝ 1346；純插入的 difflib opcode 以插入點的行為起始），即 `[321, 511, 1045, 1160, 1307, 1310, 1346, 1448, 1496, 1499]`。**Executor 以守衛同樣的 difflib 計算**；結果不是「原 9 個不變，再加上恰好一個、落在 APP-2 版本 `_allowed` 本體（第 1336～1346 行）之內的起始行」時，停止並回報，不得調整守衛的其他部分。算出的值與 1346 不同但仍在本體內時，照算出的值寫入並在 worklog 說明。
3. 模組上方的註解（第 1096～1100 行）可以**追加一行**引用 CL-CONF-11，不改既有文字。
- **不變**：`APP2_PAGE_TEST_SHA256` **不重算、不修改**；守衛函式除了起始行清單以外的部分與名稱不改；`test_r41_1_the_page_test_still_passes_in_full` 不改。

### 3.4 `tests/test_app_weather.py`：CL-CONF-9 的自我檢查（本 DA 發現的第二個固定）

`test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies`（第 588～610 行）以 `AUTHORIZED_LINES[-2:]` 取 CL-CONF-8 的兩對，並斷言 `len(AUTHORIZED_LINES) == 7`；追加第 8 對必然使它失敗（Executor 沒有回報這一項，因為它沒有修改 `AUTHORIZED_LINES`）。只限這個函式的本體：

- `pairs = test_app_results.AUTHORIZED_LINES[-2:]` 改為 `test_app_results.AUTHORIZED_LINES[5:7]`；
- `assert len(test_app_results.AUTHORIZED_LINES) == 7` 改為 `== 8`；
- docstring 的「the last two pairs」改為「the sixth and seventh pairs」並引用 CL-CONF-11。
- 其他一字不改（函式名稱、兩個函式名稱的對應、逐行的檢查）。

### 3.5 `tests/test_app_product_entry.py`（CONF-5 的新檔）必須增加的檢查

- **第 8 對的位置**：與第 3.4 節同樣的檢查，對 `AUTHORIZED_LINES[7]`：新文在 `tests/test_app_page.py` 中恰好出現一次、落在 `_allowed` 的本體（`def` 行之後）、原文與新文的每一行都以 4 個空格開頭且不是 `def` 行。
- **`_allowed` 的反向檢查**（`import test_app_page`，前例：`tests/test_app_weather.py` 第 574 行）：`mtc_app/page.py` 匯入 `moto_copilot.product.backend` → False；`main.py` 匯入 `moto_copilot.product.components`、`moto_copilot.product` → False；`main.py` 以 `import moto_copilot.product.backend`（names 為 None）→ False；`main.py` 匯入 `{"load_backend", "ConfiguredBackend"}` → False；`main.py` 匯入 `{"load_backend", "ENTRY_ENV_FILE"}` → True。
- 模組說明中「`app/main.py` itself is not changed by CONF-5」改為實際情形。

### 3.6 `app/main.py` 的修改規則（DD-CONF-15 (1) 的落實）

1. 以 `argparse.ArgumentParser(add_help=False, allow_abbrev=False)` 定義唯一的選項 `--config`，呼叫 `parse_known_args()`（**不傳** argv；未知的參數忽略）。**不得** `import sys` 或出現 `sys.path`（`tests/test_app_e2e.py::test_ht2_the_entries_do_not_change_sys_path` 照舊適用），不得匯入 `os`，不得 `open`、讀環境變數或 `.env`（DD-APP-5、E-8）。
2. 沒有 `--config`（值是 None）→ `page.render(ProductBackend())`，與 v1 完全相同。
3. 有 `--config` → 以 `st.cache_resource` 包裝 `load_backend`，以 `(設定檔路徑的原字串, env_file=ENTRY_ENV_FILE)` 呼叫，每個行程、每個路徑只建立一次後端（DD-CONF-14 (2)、R-37-LIVE-1），把它交給 `page.render`。後端的取得與 `page.render` 都在既有的 `try` 之內（PG-5；例外只顯示 TX-APP-INTERNAL）。
4. 從 `moto_copilot.product` 只匯入 `from moto_copilot.product.backend import ENTRY_ENV_FILE, load_backend`（第 3.2 節的允許清單）。
5. 路徑與設定值不顯示在畫面上（DD-CONF-2）；`main.py` 不 `print`、不 `logging`。模組說明改寫，並通過 E-7 與 CL-CONF-8 的用語掃描（`FORBIDDEN_WORDING` 含「只在記憶體」「這台電腦」等）。

## 4. C-2：AC(5) 與 FI-6 欄位自己的值（CL-CONF-12）

- **裁決：AC(5)「session state 中沒有 `bytes`、路徑或檔名」與 DD-CONF-8「路徑、檔名不進……session state」指的是應用程式寫入的 session state**（`SUBMITTED`、結果、`PENDING_CTX`、結果的 meta 與其他由 `app/` 寫入的鍵），**不包括 FI-6 欄位自己的值**（Streamlit 為該元件保存的、使用者輸入的文字）。
- **依據**：(1) FI-6 與 DD-CONF-15 (3) 規定正式入口的 FI-6 是可以輸入的路徑欄；任何文字輸入元件的值都由 Streamlit 保存在該 session 的狀態中，DD-CONF-8 也只排除「畫面上的**其他**位置」，承認欄位本身顯示路徑。(2) 前例 `decision-20261118-issue12-ui0.md` 的 C-2：元件本身呈現的內容是元件，不是應用程式另外保存或列出的資料。(3) 換成其他元件（例如上傳）會改變 FI-6 的設計（依路徑讀取，不上傳），超出本 Ticket。
- **條件（CONF-5 的 correction 必須做到）**：`tests/test_app_product_entry.py` AC(5) 的排除要收緊——目前以「`F.K_GPX in key`」（子字串）排除任何含該字樣的鍵。改為：被排除的項目只能是 FI-6 元件自己的狀態（使用者鍵 `K_GPX` 本身，以及 Streamlit 為同一個元件保存的內部鍵，若有），而且每一個被排除的值都必須是 `str` 並**等於**這次輸入的路徑文字；其他每一個鍵照舊掃描。應用程式不得把 `K_GPX` 的值複製到任何其他鍵（`SUBMITTED.gpx` 是路徑文字的 SHA-256，這是允許的）。
- **H-2 的附帶要求**（`decision-20261118-issue12-ui0.md` §3.3 的同類）：欄位會在騎士自己的畫面上顯示路徑；W-LIVE-2 與 SPEC-DOC v3 的截圖、Demo 影片、README、evidence 與治理紀錄中，FI-6 的欄位只能是合成路徑或空白（TI-CONF-DOC、TI-CONF-LIVE2-FILES 增列）。

## 5. O-1：「採用的條件」的出發油量四捨五入（TI-CONF-FUEL-FMT）

- **不屬 CONF-5。** R-42-CONF-1（CL-APP-18 第 2 點）的條件是「規劃使用的出發油量等於按『規劃』時**欄位**顯示的值」，Executor 以 AppTest 與瀏覽器紀錄證明 (a)、(b) 已消除；「採用的條件」的格式是 RS-12 的既有規則（`plan.fmt_pct`，`plan/` 不在 SPEC-CONF 的修改範圍，E2 也使用它），CONF-5 的 `results.py` 範圍只限公路進入端名稱與 `snapshot_missing` 的說明。
- **影響**：規則 2 的判定使用 55.5（PlanResult 的 `start_fuel_pct`）；畫面的 56% 是同一個值的整數顯示，可以追溯到 PlanResult（SCONF-AC2 的「可追溯」成立），但與欄位的值不逐字相同，可能讓騎士以為採用的是 56。
- **處置**：新的 tracked item **TI-CONF-FUEL-FMT**，owner＝DA（SPEC-DOC v3）：`DESIGN.md` §12 寫明「『採用的條件』的百分比以整數顯示；規劃使用輸入的值（出發油量可以有一位小數）」，不描述捨入的方式。12/12 之前若有時間，另一個 work item 可以只改正式入口「採用的條件」的出發油量格式（例如非整數時顯示一位小數），須另有 DA 的範圍決定；不在 CONF-5 的 correction 中做。SPEC-CONF 的 SIA 不得把它記為 CONF-5 的缺陷，也不得記為已涵蓋，須寫明它的去處。

## 6. CONF-5 的 targeted correction（完整契約）

### 6.1 可以新增或修改的檔

| 檔 | 範圍 |
| --- | --- |
| `app/main.py` | 第 3.6 節（§6.5 已列） |
| `tests/test_planner_pln5.py` | 只限第 2.4 節的兩個函式本體（CL-CONF-10） |
| `tests/test_app_page.py` | 只限 `_allowed` 本體插入第 3.2 節的 3 行（CL-CONF-11） |
| `tests/test_app_results.py` | 只限第 3.3 節：`AUTHORIZED_LINES` 追加第 8 對、期望的起始行加 1 個、註解追加一行（CL-CONF-11） |
| `tests/test_app_weather.py` | 只限第 3.4 節的一個函式本體（CL-CONF-11） |
| `tests/test_app_product_entry.py`、`tests/test_product_backend.py`（CONF-5 的新檔） | 第 3.5 節、第 4 節的收緊、第 6.2 節的 AC 重做與突變需要的測試 |
| `docs/governance/records/worklog/issue-86.md` | 追加（append-only） |

§6.5 原本的其他檔（`product/keys.py`、`product/backend.py`、`app/mtc_app/` 的 6 個、`app/mtc_demo/backend.py`、`tests/app_support.py`）只在 AC 的重做發現它們自己的缺陷時才修改，並在 worklog 逐項說明；修改 `form.py`、`session.py`、`page.py` 時第 6.2 節的 AC(7) 瀏覽器紀錄必須重做。§6.0 的全部禁止（凍結檔、`planner/llm/`、`plan/`、`experiments/`、`data/`、`.env` 等）照舊。

### 6.2 要重做的 AC

- **AC(3)**：以 `AppTest.from_file` 執行 **`app/main.py`**，`sys.argv` 含 `--config <tmp_path 的合成設定>`；一條來回、一條單向，內容同 §6.5 AC(3)（路線確認區塊、規則 1～4、天氣表、`user_text` 的 LM-6 檢查）。
- **AC(2)** 的 AppTest 部分：經 `app/main.py --config` 兩次「規劃」共用同一個 `SpendAuthorization`、`AnthropicTransport`、`LlmPlanner`（`is`）。
- **AC(4)**：經 `app/main.py`：沒有 `--config` → 與 v1 相同（TX-APP-NOT-READY、`start_plan` 0 次）；`--config` 指向損壞的設定 → 全部不就緒（8 項名稱）、`start_plan` 0 次。
- **AC(11)**：`import main` 的同等匯入之後，`sys.modules` 有 `moto_copilot.product.backend`、沒有 `anthropic`、`mtc_demo`、`ui0_*`、`experiments`（新檔中的測試要斷言 `moto_copilot.product.backend` 確實被載入，使檢查有意義）；`tests/test_app_page.py` 既有的 E-9 照舊通過。
- **AC(1)** 的全文掃描（AppTest 畫面、session state、標準輸出／錯誤）在 `main.py --config` 的路徑上再做一次。
- **AC(5)**：依第 4 節收緊排除之後重跑。
- **AC(7)**：既有的瀏覽器紀錄（worklog §7.3）**維持有效**——AC(7) 的原文允許「注入腳本化 transport 的測試入口」，而出發油量欄的程式（`form.py`）不因本 correction 改變（第 6.5 節第 1 步核對位元相同）。不要求以 `app/main.py` 重做。**可以（MAY）**另做一次 `streamlit run app/main.py -- --config <合成設定>` 的實際啟動（只聽 `127.0.0.1`；設定的 `planner` 是 null；啟動前在該 shell 設定假金鑰 `sk-test-not-a-key` 並移除 `ANTHROPIC_BASE_URL`，使 repo 根目錄的 `.env` 不被開啟；不按「規劃」以外的會呼叫 API 的動作——`planner` 不就緒時本來就不規劃），證明 `--` 之後的參數到達 `main.py`；做不到時記為 NOT RUN，不影響結案。
- 其他 AC（(5) 以外的 FI-6、(6)、(8)、(9)、(10)、(12)、(14)、(15)）的證據在程式位元不變時維持有效；R1 依第 6.5 節第 1 步的核對判斷。

**測試的 H-1 條件**（任何執行 `app/main.py --config` 的測試）：
- 以 `monkeypatch` 把 `moto_copilot.product.backend.ENTRY_ENV_FILE` 換成 `tmp_path` 之下的檔（`main.py` 每次執行都重新 `from … import`，所以替換有效），**而且**以 `monkeypatch.setenv` 設定假金鑰；repo 根目錄的 `.env` 在任何測試中都不得被開啟。至少一個測試記錄 `load_backend` 實際收到的 `env_file` 等於替換後的路徑。
- Planner 的回覆只經注入的 `client_factory`：例如以 `monkeypatch` 把 `moto_copilot.product.backend.load_backend` 換成一個只加上腳本化 `client_factory`、其他引數原樣轉交的包裝；worklog 寫明採用的方式。不建立真的 Anthropic client；`tests/app_support.py` 的網路守衛與計數照舊。
- `st.cache_resource` 會跨 AppTest 保留後端：每個測試使用不同的 `tmp_path` 設定，或在測試前後清除快取；worklog 寫明。

### 6.3 突變（AC(13) 之外，CL-CONF-10、CL-CONF-11 必須涵蓋）

每一項都是暫時修改、跑指定的測試、以 SHA-256 核對還原；全部之後 `git status` 與突變前相同。

| # | 突變 | 必須失敗的測試 |
| --- | --- | --- |
| N1 | `product/backend.py` 增加第二個 `SpendAuthorization(...)` 呼叫（例如在 `usage` 中） | SPLN-AC4 的修訂測試 |
| N2 | `product/components.py` 中加一個 `SpendAuthorization(...)` 呼叫 | 同上 |
| N3 | 呼叫的引數改為字面值（例如 `SpendAuthorization(1.0, setting.reference)`） | 同上 |
| N4 | 呼叫移到 `product/backend.py` 的模組層級 | 同上（只跑 AST 測試） |
| N5 | `product/backend.py` 的函式內加 `from ..planner.llm.privacy import outgoing_problem` | E-9 的修訂測試 |
| N6 | `product/components.py` 加 `from ..planner.llm import budget` | 同上 |
| N7 | `app/main.py` 另外匯入 `ConfiguredBackend` | `test_e8_dd_app3_the_imports_of_the_app2_files` |
| N8 | `app/mtc_app/page.py` 匯入 `moto_copilot.product.backend` | 同上，以及 AC(11) |
| N9 | `app/main.py` 忽略 `--config`（一律 `ProductBackend()`） | AC(3) 經 `main.py` 的測試 |
| N10 | `app/main.py` 不用 `st.cache_resource`（每次執行都建立後端） | AC(2) 經 `main.py` 的測試 |
| N11 | `app/main.py` 呼叫 `load_backend` 時不給 `env_file` | 記錄 `env_file` 的測試 |
| N12 | `_allowed` 的新條件改為允許任何 `moto_copilot.product` 模組 | 第 3.5 節的反向檢查 |
| N13 | AC(5) 的排除改回子字串（`F.K_GPX in key`），並使應用程式把路徑另存到一個名稱含 `K_GPX` 的鍵 | 收緊後的 AC(5) |

另以修改後的程式重跑 worklog 的 M1（每次 `new_context` 建立新的授權），對象包含經 `main.py` 的 AppTest。

### 6.4 完整 pytest 與 §6.0 的檢查

- 完整 pytest **0 failed**，在位元等於最終 commit 的乾淨 checkout（worktree）執行（PA-APP-C1），worklog 記錄實際輸出；`tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過；`test_r41_1_the_page_test_still_passes_in_full` 通過。
- `git diff --stat <基線>..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0；修改與新增的檔都是 LF。
- worklog 追加：第 6.1 節每一個既有測試的修改（函式、修改前後的行範圍）；第 8 對的原文與新文；difflib 算出的起始行；AC 重做的測試名稱；N1～N13 與 M1 的結果；`ENTRY_ENV_FILE` 與 `client_factory` 的注入方式；第 6.5 節第 1 步的核對輸出。

### 6.5 實作如何回到 run 分支

1. 在 `oc1-run7-e2`（HEAD 是 `0c1282b` 或 Orchestrator 之後只改 records 的 commit）核對：`git diff --name-only 0731ca9 820e22b` 恰好是 worklog §11 的 11 個檔；對這 11 個檔，工作樹的 `git hash-object <path>` 等於 `git rev-parse 820e22b:<path>`。任何一項不符 → 停止並回報（不以猜測修補）。
2. **Commit A**：只 stage 這 11 個檔，在 `oc1-run7-e2` 作本機 commit（SA-1；訊息依 `docs/conventions/git-commit-rules.md`，不加 Claude 標記）；核對 `git diff 820e22b <A> -- <11 個檔>` 是空的。Commit A 是中間狀態（已知 C-3 的 2 個失敗），**不是** audit 的 subject，也不以它判定 pytest。
3. 套用第 6.1 節的修改，**Commit B**（實作與測試）與 worklog 的追加（可以同一個或另一個 commit）。最終 commit 是 R1 的 subject；完整 pytest 依第 6.4 節。
4. 不 stage `docs/review/ui-delta-review-20261120.zip` 或其他無關的檔；不 push（RB-1）。
5. `conf5-impl-held` **保留**作為證據，不刪除、不改寫；它的去留在 SPEC-CONF phase acceptance 之後另行決定。

### 6.6 R1 的核對（除了一般的 Ticket audit）

1. `tests/test_planner_pln5.py`：`git diff` 只在第 2.4 節的兩個函式本體之內；新規則逐項符合第 2.4 節（唯一的檔、唯一的呼叫、在函式內、`cap_usd`／`reference`；匯入只限三個子模組）；`app/*.py` 的兩段檢查一字不變。
2. `tests/test_app_page.py`：`git diff` 只有 `_allowed` 中插入的 3 行，逐字等於第 3.2 節。
3. `tests/test_app_results.py`：既有 7 對與 `APP2_PAGE_TEST_SHA256` 與 HEAD 的位元相同；第 8 對符合第 3.3 節；起始行清單是原 9 個加上一個落在 `_allowed` 本體內的值；其他沒有變更。
4. `tests/test_app_weather.py`：只有第 3.4 節的兩處與 docstring。
5. `app/main.py` 符合第 3.6 節；沒有任何測試開啟 repo 根目錄的 `.env`（檢查測試程式的 `ENTRY_ENV_FILE` 替換與假金鑰）；N1～N13 有實際的結果。
6. Commit A 與 `820e22b` 的 11 個檔位元相同（第 6.5 節第 2 步）。
7. H-1（判定 3.1 第 1、4 項：支出上限的建立位置與 `.env` 的讀取）照 CONF-5 原本的標示審查。

## 7. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** OC-1 的 intent、scope、constraints、acceptance semantics 不變。CL-CONF-10 只把 SPEC-CONF 已經決定、acceptor 已以 D-43、D-45 接受其前提的做法（產品依設定檔的 `planner` 一節建立唯一的支出上限）登錄到 SPEC-PLN 的兩個守衛，守衛的目的（沒有自動的支出路徑；`planner/` 的確定性部分不依賴 LLM 部分；`app/` 不含付費 client）照舊由測試證明，而且規則比原本更具體。CL-CONF-11 把 DD-CONF-1 已寫定的匯入登錄到 E-8 的允許清單與 R-41-1 的守衛，APP-2 的雜湊不變。CL-CONF-12 是釐清。TI-CONF-FUEL-FMT 是揭露。都屬治理 §5.3 第 2 類（DA 的 Spec 細節）。
- **SPEC-PLN、SPEC-APP、SPEC-CONF 的其他 phase acceptance 不重開**：它們的 evidence 對當時的 subject 照舊有效。
- **Boundary**：在 OC-1 boundary 內（`derivation-spec-conf.md` §4 第 1、5、6 項）。D-39 的凍結檔不修改；不新增 Must；沒有支出、網路或私有資料的新範圍。
- **不需要 acceptor**：沒有 RB-1～RB-7 的事項；沒有需要 acceptor 回答的問題（D-19 不適用）。
- **Escalation：沒有。** E-DA/D1 不成立：C-3 的四種做法中只有 (a) 同時符合 DD-CONF-1、DD-CONF-14、D-39 與守衛的目的（第 2.3 節），C-1 只有依 CL-ING-7 (3)／CL-CONF-9 的前例追加允許清單一種與守衛目的相容的做法，C-2 有 FI-6 的原文與 #12 C-2 的前例，證據足以裁決。E-DA/D2 不成立：這是本 DA 在 SPEC-CONF 的遺漏，沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 8. 受影響的 work items 與 evidence

- **CONF-5（#86）**：targeted correction（第 6 節），之後 R1。
- **CONF-6、CONF-7**：之後若需要在 `product/backend.py` 以外匯入 `planner.llm` 或建立 `SpendAuthorization`，須另有 DA 裁決（第 2.4 節）；修改 `tests/test_app_page.py` 時同樣要更新 `AUTHORIZED_LINES` 與 `tests/test_app_weather.py`／`tests/test_app_product_entry.py` 的自我檢查。
- **SPEC-CONF 的 SIA**：核對 CL-CONF-10～12 與 TI-CONF-FUEL-FMT 的去處；SCONF-AC4 以 CL-CONF-10 的修訂測試為證據之一。
- **SPEC-DOC v3**：TI-CONF-FUEL-FMT；TI-CONF-DOC 增列第 4 節的截圖條件。
- **W-LIVE-2**：TI-CONF-LIVE2-FILES 增列第 4 節的截圖條件；`main.py --config` 的實際啟動。
- **既有 evidence**：worklog §7.2 的 M1～M12、§7.3 的瀏覽器紀錄在程式位元不變時維持有效；§7.4 的完整 pytest（2 failed）由第 6.4 節的新結果取代。

## 9. 執行紀錄

只用 Read、Grep、Glob（每次都指定明確的路徑：`docs/governance/`、`tests/`、`src/`、`experiments/`、`app/main.py`、派工指名的 repo 外 Issue 副本）讀取上列證據。嘗試以 Bash 執行唯讀指令兩次，harness 在執行之前即回報錯誤，**沒有執行任何指令**，因此沒有 `git show`／`git diff`、沒有 SHA-256、沒有測試（見表頭「證據的限制」列）。沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有讀憑證；沒有執行 `experiments/` 的腳本；沒有網路或 API 請求，沒有支出；沒有修改實作、測試、worklog、Issues 或其他人的檔；沒有 checkout、reset、stash 或 commit；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §21 由 Orchestrator 核對後 commit。

Decision: CONF-5 #86 — C-3 是 SPEC-CONF 的遺漏，以 CL-CONF-10 修訂 `tests/test_planner_pln5.py` 的兩個守衛（只有 `product/backend.py` 可以建立唯一一個、在函式內、引數取自設定的 `cap_usd` 與 `reference` 的 `SpendAuthorization`，並只匯入 `planner.llm` 的 `budget`、`transport`、`steps`；`app/` 的檢查不變；該檔沒有被雜湊固定）；C-1 確認 `app/main.py` 在 §6.5，以 CL-CONF-11 授權 `_allowed` 插入 3 行（只有 `main.py`、只有 `ENTRY_ENV_FILE` 與 `load_backend`）、`AUTHORIZED_LINES` 追加第 8 對、期望起始行加一個（預期 1346，以 difflib 核對）、`tests/test_app_weather.py` 的 CL-CONF-9 自我檢查改為第 6～7 對與 8 對，`APP2_PAGE_TEST_SHA256` 不變；C-2 以 CL-CONF-12 釐清 AC(5) 不含 FI-6 欄位自己的值，但測試的排除要收緊為只限該元件、值等於輸入；O-1 不屬 CONF-5，記為 TI-CONF-FUEL-FMT（SPEC-DOC v3 揭露）；targeted correction 重做 AC(1)～(5)、(11) 經 `main.py --config`、突變 N1～N13 與 M1、完整 pytest 0 failed，實作以「核對位元後 commit A、再 commit 修正」回到 `oc1-run7-e2`，`conf5-impl-held` 保留；不改變 accepted 語義；不需要 acceptor；沒有 escalation。
