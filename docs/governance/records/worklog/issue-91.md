# Worklog — Issue #91（DOC-10）：程式中過時的模組說明（行為不變）

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-10（GitHub Issue #91），SPEC-DOC v3 §6.1，cycle 1 |
| Lane | Formal（`derivation-spec-doc-v3.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（並行度 2：同一 checkout 中有 CONF-7 的 Executor，它修改 `src/moto_copilot/product/`、`src/moto_copilot/routing/` 與數個 `tests/test_product_*`、`tests/test_routing_*`、`tests/test_app_product_entry.py`。本 Executor 沒有修改、stage 或 revert 它的任何檔） |
| 高風險類別 | **H-3**（Issue §6.1）；H-4 不涉及（AC(2) 證明程式碼沒有改變）；H-1、H-2 不涉及 |
| 狀態 | **DONE**：範圍 (1)～(5) 都已修改；五個檔去掉 docstring 之後 `ast.dump` 完全相同；目標測試與完整 pytest 見第 7 節。等待 Orchestrator 派 R1 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `03b40aa5c9d8b620c359170272b6c1ff7ec0d7d0`（以下稱 BASE） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4、§5）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 不涉及 | 只改 docstring；沒有讀 `.env`、沒有 LLM 呼叫、沒有支出 |
| H-2 私有騎乘資料與位置 | 不涉及 | 沒有讀 `data/`；新增的文字不含座標、行程代號、檔名或時刻（第 7.4 節 E-6） |
| H-3 實驗與宣稱的誠信 | **涉及**（派工指定） | 程式說明是對行為與限制的宣稱：L8、L9 是規則 5 的限制；`store.py` 的恢復句；`coverage.py` 的讀取失敗分類。self-verification 見第 7.3 節 |
| H-4 決策關卡的 fail-closed 語義 | 不涉及 | AC(2)：判定的程式碼沒有改變（第 7.1 節） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v3（`derivation-spec-doc-v3.md` §5、§6.0、§6.1、§9）→ Issue #91 → 引用的紀錄：`decision-20261121-issue32-qda.md` 第 573、574 行（L8、L9）與第 581 行（R-32-DOC-3）；`derivation-spec-ing.md` CL-ING-4、CL-ING-5；`decision-20261120-issue26-qda4.md` §3 第 3 項（CL-RTE-4 (3)，TI-RTE-26-1）；`decision-20261203-issue80-qda.md` 第 4 項（TI-ING-STORE-DOCSTRING）。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 03b40aa:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-DOC v3，`derivation-spec-doc-v3.md` | `044b77e153335619c1c16e6a615f2491fbeb535647dbcc84901606a4c998322f`（`03b40aa`） |
| L8、L9 | `decision-20261121-issue32-qda.md` | `c7a6e722d8da266d32663ccf9e31a288eadbd883169132ad0bad4a70de10c2ee`（`1f8f25e`） |
| CL-ING-4、CL-ING-5 | `derivation-spec-ing.md` | `7bcbca904ec6104354d674b9d346d04744cf394f4a2a724598c38024a63e3feb`（`0e2b770`） |
| CL-RTE-4 | `decision-20261120-issue26-qda4.md` | `09e76fe11affe49a4b5b0c1864c0690a965f2e6298d7363dd7fbaa52c6a471e6`（`bb36fdf`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md`（m9） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #91 | Body SHA-256 `7e2a726ba5c0a02f689a472acba84010c6004e468a8fe9f99c998d1d7f94af23`（UTF-8）；沒有 comment |

**派工的檔案範圍**：只有 `src/moto_copilot/__init__.py`、`src/moto_copilot/routes/__init__.py`、`src/moto_copilot/validator/rule5.py`、`src/moto_copilot/history/store.py`、可選的 `src/moto_copilot/routes/coverage.py`（第 53～55 行附近），以及本 worklog。只改 docstring；不修改任何測試。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外）。
- Bounded assignments：沒有派工。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具在本機無法啟動（harness 的 set-up 超過 Windows 的命令長度），全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾；沒有讀、列出或搜尋 `data/` 或 `.env`；沒有連網（`gh issue view 91` 讀取 Ticket 除外）；沒有執行 `experiments/` 的腳本。一次 Glob 的程序偏離見第 9 節 C-0。

## 3. 計畫

1. 讀契約與引用的紀錄；確認測試對這五個模組說明的斷言（`tests/test_routes_coverage.py` 第 757、1571 行；`tests/test_validator_rule5_val3.py` 的 `test_r5_6_…`、`test_e7_wording`、`test_cl_val_10_one_unit_table` 的原始碼計數）。
2. 逐檔只改 docstring。
3. `ast.dump` 比對（含反向對照），以 HEAD 的程式與合成輸入重現 L8、L9 的例子（H-3）。
4. E-4、E-6 掃描；目標測試；完整 pytest；邊界核對；commit。

## 4. Work performed（E-3 變更表）

| # | 位置 | 舊內容 | 新內容（摘要；全文見 diff） | 依據 |
| --- | --- | --- | --- | --- |
| (1) | `src/moto_copilot/__init__.py` 模組說明第 3 行 | 「Only the data-contract package exists so far. See DESIGN.md §9.1 for the planned modules.」 | 列出十二個子套件（`contracts` … `validator`，依 `git ls-files src/moto_copilot` 中有 `__init__.py` 的目錄），說明各子套件的模組說明記載其內容，並指向 `DESIGN.md` §9.1 的模組對應。沒有「目前只有」之類的狀態用語 | Issue §6.1 範圍 (1)；TI-DOC-CODE-1 的殘項 |
| (2) | `src/moto_copilot/routes/__init__.py` 模組說明第 1 行 | 「Route catalog (Pre-Spec Technical Spike, M1-B).」 | 「Routes: what is computed on one adopted route (SPEC-RTE, SPEC-WX).」加上逐模組的職責：`segmenting`（切段與分類，RTE-1）、`checkpoints`（檢查點、加油站與 waypoint 投影、路線目錄，RTE-2）、`coverage`（`ridden_share_pct`，RTE-3）、`rebuild`（RI-1～RI-3，RTE-4）、`towns`（路段對應鄉鎮，WX-1）、`boundary_import`（鄉鎮界線檔的轉換，WX-2）、`catalog`（M1-B Spike 的示範路線目錄與比對 helper）；以及本套件 re-export 哪些模組的名稱。內容取自 BASE 中各模組自己的模組說明與 `__init__.py` 的 import | Issue §6.1 範圍 (2)；F-SIA-RTE-02 |
| (3) | `src/moto_copilot/validator/rule5.py` 模組說明的 Limits 段 | 表頭「(R5-6; decision-20261121-issue32-qda L1 to L7)」；段末沒有 L8、L9 | 表頭改為「L1 to L9」；在「A name that is not usable or not eligible is never masked.」之後、「This is pattern matching; …」之前加入 L8（名稱像不像數值只以 R5-3 的樣式判斷；含 R5-3 不認得的數字寫法的名稱可用，寫成有分隔的項目時 PASS，例：道路名稱 `1,5 公里` 時的「距離：1,5 公里。」）與 L9（規則 5 不核對像識別碼的字串是不是結構中的識別碼，只檢查其中的數字；完整的 `route_id` 之後接 `-` 時被遮蔽、其餘照一般步驟；例 `RS-0a1b2c3d4e-CP0.20`、`RS-0a1b2c3d4e-CP08:00`；不含數字的這類字串不產生片段）。英文，與既有的 L1～L7 寫法一致（不逐條加編號） | Issue §6.1 範圍 (3)；QDA 第 573、574、581 行（R-32-DOC-3） |
| (4) | `src/moto_copilot/history/store.py` 模組說明第 26～28 行 | 「Files left by a failed update are not deleted; the next successful update builds a larger version.」 | 依 CL-ING-4 改寫：留下的檔不刪除也不覆寫，本模組不修復保存區；之後一次成功的更新只在兩種情形建立更大的版本並恢復一致（失敗在 `os.replace` 那一步；或沒有留下與下一版同名、位元組不同的檔）；配速表那一步失敗後 `current` 仍回傳先前的表，同一組檔重試沿用位元組相同的列而成功，不同的一批 `StoreInconsistent("rows")`、什麼都不寫；寫到一半的 `gpx/`、`rows/`、`pace/` 檔使相關的更新或讀取 fail closed；這兩類情形要依 SPEC-ING CL-ING-5 手動處理，程式不執行。沒有寫成程式會自動恢復 | Issue §6.1 範圍 (4)；CL-ING-4、CL-ING-5；TI-ING-STORE-DOCSTRING |
| (5) | `src/moto_copilot/routes/coverage.py` 模組說明第 53～55 行（可選，**有修改**） | 「A point that has no `lat` or no `lon` at all (neither the point nor its class defines it) is an invalid point; an exception raised while reading an attribute the point does define is a read failure of the track.」 | 保留兩種結果的原句（括號移除），補上 CL-RTE-4 (3) 的讀法：是哪一種在讀取失敗之後依靜態結構判斷——靜態查找在點或其類別上找得到該屬性，或類別有動態屬性 hook（`__getattr__`，或不是內建的 `__getattribute__`），就算「定義」；這描述本模組的實際行為，不是對所有 getter 失敗的分類；兩種情形都是固定原因、不含值的 `CoverageError` | Issue §6.1 範圍 (5)；CL-RTE-4 第 3 項；TI-RTE-26-1；`_absent`（`coverage.py` 第 207～216 行）的定義 |

**修改後的 SHA-256**（work tree，LF；`git ls-files --eol` 為 `i/lf w/lf`）：

| 檔 | SHA-256 |
| --- | --- |
| `src/moto_copilot/__init__.py` | `8070f2a182a32e5daf844003a3c66a39b98a6633617add3d4e978f9af28721e8` |
| `src/moto_copilot/routes/__init__.py` | `c0f0367e87500bcd3c2ef190ec35ba3cafd7c92a5965aeafce15c76d5a8bb37c` |
| `src/moto_copilot/validator/rule5.py` | `b7c421907cf78fddbc2cb5dad7727d5047732f9b960ceb601d050a4838d8b4f4` |
| `src/moto_copilot/history/store.py` | `f50d0c95138df49b8d79998700f0a3543485a002be9200d8bf210683e9e94c10` |
| `src/moto_copilot/routes/coverage.py` | `55701dba551f148b709132065c510731ebc085557834596e38552eab73b62789` |

## 5. AC 表（E-2）

| AC | 證據 | 判定 |
| --- | --- | --- |
| (1) 範圍 (1)～(4) 都已修改；(5) 有修改或寫明理由 | 第 4 節 (1)～(5)；(5) 有修改，`tests/test_routes_coverage.py` 第 757、1571 行的斷言照舊通過（第 7.2 節） | 成立 |
| (2) 行為不變：`ast.dump` 去掉 docstring 節點後完全相同 | 第 7.1 節：五個檔都是 `ast_equal_without_docstrings=True`，docstring 數目不變，唯一改變的是模組說明；反向對照證明比對方法會抓到程式碼的改變 | 成立 |
| (3) 完整 pytest 全數通過；不修改任何測試；`test_r5_6_the_module_docstring_states_the_limits`、`test_e7_wording`、coverage 的 docstring 斷言照舊通過 | 第 7.2 節（目標測試）、第 7.5 節（完整 pytest）；`git diff --name-only` 不含 `tests/` 中本 Ticket 的檔（第 7.4 節） | 成立（`17371 passed`；工作樹含 CONF-7 未 commit 的檔，見第 7.5 節） |
| (4) 用語：不寫已驗證、不宣稱找出所有錯誤、不寫自動恢復 | 第 7.4 節 E-4 掃描與分類；`rule5.py` 照舊是「it does not claim to find every error」；`store.py` 寫明「nothing here repairs a store」「the program does not carry them out」 | 成立 |
| (5) `git diff --name-only` 只含上列的檔 | 第 7.4 節 | 成立 |
| (6) TI-APP-PAGEDOC-1 已由 ING-3（#81）處理 | `docs/governance/records/worklog/issue-81.md` 第 57～58 行（`app/mtc_app/session.py` 的 `reply_key` 等與 `app/mtc_app/page.py` 的模組說明，TI-APP-PAGEDOC-1）。`app/mtc_app/page.py` 不在本 Ticket 範圍內，沒有修改 | 成立（只引用） |

## 6. 修改的既有斷言

沒有。沒有修改任何測試檔。

## 7. Evidence

### 7.1 `ast.dump` 比對（AC(2)）

腳本在 Executor 的 scratchpad（repo 之外，`astcmp.py`）。內容：對每個檔取 `git show 03b40aa:<path>` 與 work tree 的原始碼，各自 `ast.parse`；走訪全部 `ast.Module`、`ast.ClassDef`、`ast.FunctionDef`、`ast.AsyncFunctionDef`，第一個敘述是 `ast.Expr(ast.Constant(str))` 時記下並移除；比較兩邊的 `ast.dump`，並列出 docstring 數目與內容有變的節點。

指令（repo 根目錄，PowerShell）：

```text
.venv/Scripts/python.exe -I <scratchpad>/astcmp.py 03b40aa src/moto_copilot/__init__.py src/moto_copilot/routes/__init__.py src/moto_copilot/validator/rule5.py src/moto_copilot/history/store.py src/moto_copilot/routes/coverage.py
```

輸出（最終內容上執行）：

```text
src/moto_copilot/__init__.py: ast_equal_without_docstrings=True docstrings=1->1 changed=[('Module', '<module>')]
src/moto_copilot/routes/__init__.py: ast_equal_without_docstrings=True docstrings=1->1 changed=[('Module', '<module>')]
src/moto_copilot/validator/rule5.py: ast_equal_without_docstrings=True docstrings=30->30 changed=[('Module', '<module>')]
src/moto_copilot/history/store.py: ast_equal_without_docstrings=True docstrings=28->28 changed=[('Module', '<module>')]
src/moto_copilot/routes/coverage.py: ast_equal_without_docstrings=True docstrings=25->25 changed=[('Module', '<module>')]
ALL_EQUAL
```

反向對照（同一個去除方法，BASE 的 `coverage.py`）：把第一個 `return False` 改成 `return True` → `ast.dump` 不同（`code_change_detected True`）；只改模組說明的文字 → 相同（`docstring_change_ignored True`）。

### 7.2 目標測試（AC(3)）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_validator_rule5_val3.py tests/test_validator_val1.py tests/test_routes_coverage.py tests/test_routes_segmenting.py tests/test_routes_checkpoints.py tests/test_routes_rebuild.py tests/test_routes_towns.py tests/test_routes_boundary_import.py tests/test_routes_pace_eta.py tests/test_history_reading.py tests/test_history_store.py tests/test_history_ledger.py tests/test_history_seed.py tests/test_planner_kb.py tests/test_integration_pln.py tests/test_planner_pln2.py tests/test_sources_fuel_val2.py tests/test_planner_pln4.py tests/test_planner_pln3.py tests/test_e1_run.py tests/test_e2_manifest.py` → **`5631 passed in 176.23s (0:02:56)`**（五個檔的最終內容）。

- 含 `test_r5_6_the_module_docstring_states_the_limits`（`pattern matching`、`does not claim to find every error`）、各檔的 `test_e7_wording`（定義 `test_e7_wording` 的 9 個檔全部列入）、`test_cl_val_10_one_unit_table`（原始碼中 `"千米"`、`"公尺"`、`"meters"`、`"hrs"` 各一次：新增的文字不含帶引號的這些字）、`test_ac8_the_module_docstring_states_the_rs8_limits`（`coverage.__doc__`，含禁止 `validated`／`proven`／`accurate` 等字）、`test_r26_9_the_docstring_says_only_that_membership_decides`（含禁止 `detect`）、`tests/test_history_store.py` 的 AST 掃描。
- 測試中沒有斷言舊的文字（以 Grep 在 `tests/` 查 `L1 to L7`、`larger version`、`Files left by`、`not deleted`、`Only the data-contract`、`Route catalog (`、`invalid point`、`read failure of the track`：沒有命中）。

### 7.3 H-3 的 self-verification

- **L8、L9 的例子以 BASE 的程式重現**（合成輸入；以 `tests/test_validator_rule5_val3.py` 的 `route_summary`／`check` helper，候選的出發時間是 08:00）：`route_id="RS-0a1b2c3d4e"` 時 `RS-0a1b2c3d4e-CP0.20`、`RS-0a1b2c3d4e-CP08:00` → PASS；`RS-0a1b2c3d4e-CP08:01` → FAIL（`('08:01',)`）；`RS-abcdefabcd` → PASS（沒有片段）。`road_names=["1,5 公里"]` 時「距離：1,5 公里。」→ PASS，「距離：2,5 公里。」→ FAIL（`('2', '5')`）。`is_road_name_usable` 對 `1,5 公里`、`123:45`、`1.2.3 公里` 都是 True。docstring 的寫法與這些結果一致，也與 QDA 第 555 行記載的重現相同。
- **`store.py` 的句子對照程式**：`_prepare`（BASE 第 477～506 行附近）在寫入之前核對下一版的 `pace/` 檔不存在、同名的 `rows/` 與 `gpx/` 檔位元組相同（否則 `StoreInconsistent("version"／"rows"／"gpx")`）；`_commit` 依 `gpx/` → `rows/` → `create_pace_table` → `store.json`（`os.replace`）的順序寫入；`store.json` 不變時 `current` 讀到先前的版本。句子只描述這些行為與 CL-ING-4 的兩種恢復情形，並明寫程式不修復、不執行手動步驟。
- **`coverage.py` 的句子對照程式**：`_absent`（第 207～216 行）以 `inspect.getattr_static` 查點與類別、類別的 `__getattr__`、非內建的 `__getattribute__` 判斷；`_attribute` 只在 `getattr` 失敗後呼叫 `_absent`。句子照這個讀法寫，並依 CL-RTE-4 (3) 寫明不是對所有 getter 失敗的分類保證、兩種情形都是固定原因、不含值的 `CoverageError`。
- 新的文字沒有「validated／verified」、沒有百分位數或 P90、沒有「找出所有錯誤」、沒有自動恢復（第 7.4 節 E-4）。

### 7.4 §6.0 與邊界檢查

**E-4 用語掃描**（修改後五個檔的全文）：

```text
git grep -n -E "P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成|即時|官方|維基百科|E1 Lite|E2|一般的重型機車|已接上" -- <五個檔>
```

命中全部在 `src/moto_copilot/validator/rule5.py`（第 68、94、122、246、247、649、697、701、709、710、711、712、717、720 行），都是 `PASS`：規則 5 的檢查結果代碼（`PASS`／`FAIL`、`R5_TRACEABLE`）與 `make_rule_result` 的常數，在 BASE 中已存在、本 Ticket 沒有修改的行。分類：固定的結果代碼，不是 AB、OC-1、E1 Lite、E2 或產品的 PASS（保留）。其他詞沒有命中。

補充的英文詞掃描 `git grep -n -i -E "validat|verified|percentile|real-time|realtime|official|automatic|recover|guarantee|accurate|proven|find every"`：`__init__.py` 第 4 行（子套件名稱 `validator`）；`store.py` 第 61、372、393、571、584 行（函式 `validate_derived_segments`、`validate_pace_table` 的名稱）；`coverage.py` 第 27 行（「It does not guarantee that the rider rode the same road」，否定句，BASE 既有）；`rule5.py` 第 91 行（「it does not claim to find every error」，否定句，BASE 既有）。都已分類為識別字或否定句（保留）。沒有未分類的命中。

**E-6 私有資料與憑證**（`git diff -U0 03b40aa -- <五個檔>` 的 47 行新增行）：

| 樣式 | 命中 | 分類 |
| --- | --- | --- |
| 座標（兩個帶四位以上小數的數字並列） | 0 | — |
| 時刻 `\b[0-2]?\d:[0-5]\d\b` | 1 行（`rule5.py`：`RS-0a1b2c3d4e-CP08:00` 與「when 08:00 is one of the times」） | 固定文字：QDA 第 555、574 行的合成例（合成的識別碼與時間集合中的值），不是騎乘時刻 |
| `C:/Users`、`data/private`、`live2-data`、`sk-ant-`、`CWA-` | 0 | — |

其他：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數是 0（commit 前後各一次，第 11 節）。新增的文字不含檔名、路徑、使用者名稱或金鑰。

**E-5 範圍**：工作期間 HEAD 由 Orchestrator 的 records commit 前進到 `f9868dd`（`818caef`、`f9868dd`，只改 `docs/governance/records/run/run-20261127-oc1-run7.md`）。`git diff --name-only 03b40aa`（commit 前）的內容是本 Ticket 的五個檔、上述 run record，加上 CONF-7 未 commit 的檔（`src/moto_copilot/product/backend.py`、`src/moto_copilot/product/resolver.py`、`tests/test_app_product_entry.py`、`tests/test_product_backend.py`、`tests/test_product_resolver.py`、`tests/test_routing_transport.py`；派工時已在工作樹中，不屬本 Ticket）。每個 hunk 都只在各檔的模組說明之內（第 7.1 節的 AST 比對；`coverage.py` 的 hunk 在第 52～60 行）。

**E-8**：沒有 LLM 呼叫、沒有支出、沒有對外的網路請求（`gh issue view 91` 讀取 Ticket 除外）。

### 7.5 完整 pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（repo 根目錄，PowerShell）：**`17371 passed in 1104.13s (0:18:24)`**（最後一行；沒有 failed、xfail 或 skip 的摘要）。執行的工作樹：committed 部分是 `03b40aa`～`f9868dd`（之間只有 records 的 commit），加上本 Ticket 五個檔的最終內容（第 4 節的 SHA-256；執行期間與之後沒有再改），以及 CONF-7 未 commit 的修改與未追蹤的 `tests/test_product_live_routing.py`（派工時已在工作樹中，不屬本 Ticket）。因此這個結果也包含 CONF-7 進行中的檔；在只有本 Ticket 修改的乾淨 subject 上的完整 pytest 由派工者決定是否另外執行（NOT RUN by this Executor）。

## 8. Implementation decisions（契約內的 HOW）

1. (1) 選「列出子套件＋指向 §9.1」。子套件清單取自 BASE 的追蹤中檔案（有 `__init__.py` 的目錄）；之後若新增子套件，清單需要同步，所以同時寫明各子套件的模組說明與 §9.1 才是內容的依據。沒有寫任何狀態用語。
2. (2) 依各模組在 BASE 中自己的模組說明描述職責；`catalog` 照實寫成 M1-B Spike 的示範路線目錄（它自己的模組說明也這樣寫）。
3. (3) L8、L9 不逐條加「L8」「L9」編號，與既有 L1～L7 的寫法一致；表頭的引用範圍改為 L1 to L9。L9 的例子把 `08:00` 寫成「when 08:00 is one of the times」，因為它只在時間集合中有這個值時才是可追溯的值（QDA 第 559 行）；「7.7 的例外」寫成本 docstring 已有的「the exceptions of step 7」，避免同一份說明出現兩種稱呼。
4. (4) 「兩類情形」依 `decision-20261203-issue80-qda.md` 第 86 行的 C-1 寫成「不同的一批在配速表那一步失敗之後」與「寫到一半的檔」。
5. (5) 只能依 CL-RTE-4 (3) 改寫；保留原句的兩個結果（invalid point、read failure of the track），只把「defines」的讀法寫出來並加上固定原因、不含值的一句。`tests/test_routes_coverage.py` 第 757、1571 行斷言的句子沒有更動。

## 9. Concerns

- **C-0（程序偏離，給 Orchestrator／acceptor）**：一次 Glob 呼叫以 repo 根目錄為 `path`、pattern 為 `tests/test_*{rule5,history,routes,validator}*.py`，違反派工的「Grep／Glob 的 `path` 絕對不能是 repo 根目錄」。輸出只有 `tests/` 下的 13 個測試檔名；沒有顯示 `data/` 或 `.env` 的任何內容或檔名。我沒有查證這次呼叫是否走訪過 `data/`（查證需要對 `data/` 操作，所以不做）。之後的搜尋都指定了明確路徑。
- 沒有需要 DA 的語義問題；沒有斷言與修改衝突。

## 10. NOT RUN／BLOCKED／NOT VERIFIED

- 真實的 API、設定檔、GPX 或騎乘資料：NOT RUN（與本 Ticket 無關；沒有授權）。E1 Lite、E2：NOT RUN。
- E2 的 EF-6 指紋涵蓋 `src/moto_copilot/` 下全部 `.py`，本 Ticket 改了其中五個檔的 docstring，所以 HEAD 的指紋與 E2 凍結清單不同（RS-DOC3-2 已預期；由 DOC-13 揭露）。FM-6（E1）的檔不在本 Ticket 範圍內，沒有修改。
- Independent audit：尚未執行（由 Orchestrator 依 Bindings 第 3.7 節派 R1）。本 worklog 的驗證是 self-verification，不是 audit。

## 11. Commit

`git commit --only` 只含本 Ticket 的五個 `.py` 與本 worklog；commit 的 hash 由派工者以 `git log -- docs/governance/records/worklog/issue-91.md` 取得（本檔在 commit 之前寫定）。沒有 push；沒有 stage `docs/review/ui-delta-review-20261120.zip` 或 CONF-7 的任何檔。commit 前 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。

## 12. P8 Closure（R1 PASS 之後）

- 實作 commit：`3dd827707fe3858493085423b82deed12203349a`（BASE `03b40aa`；只含本 Ticket 的五個 `.py` 與本 worklog）。
- R1 record：`docs/governance/records/audit/issue-91-c1-r1.md`，SHA-256 `f2de5c6cef2593231ce74c904671a6594b3d4707a00a59881299a1d772429ded`（本 Executor 以 `Get-FileHash` 核對相符；由 Orchestrator 在 `fbb191e` commit，Run 7 事件 412）。受審 commit：`3dd8277`。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0；沒有需要修改的地方。
- R1 的 NOT VERIFIED 與補驗：NV-1（BASE `03b40aa` 與 `3dd8277` 五個檔去掉 docstring 後的 `ast.dump` 比對）、NV-2（`3dd8277` 的 commit 邊界）由派工者在主 checkout 核對並記在 run record 事件 412：五個檔的 `ast.dump` 相同；`3dd8277` 只含六個檔；受保護路徑的差異為 0。
- 派工者完整測試（`fs91`，乾淨 worktree）的結果由 run record §8.1 記錄；本節不等待、也不記錄該結果。本 Executor 的完整 pytest（第 7.5 節，`17371 passed`）是 self-verification，不代替派工者的結果。
- Executor 端沒有後續修改：`3dd8277` 之後沒有再改五個 `.py`；本節只在本 worklog 檔尾追加（append-only，既有各行沒有修改）。
- **結案狀態：DONE**。R1 PASS；沒有未解的 finding。C-0（第 9 節的程序偏離）照舊由 Orchestrator／acceptor 處置。
- 剩下的事：關閉 GitHub Issue #91 與 push 屬 RB-1，保留給使用者；本 Executor 沒有操作 Issue、沒有 push。本節的 commit 只含本檔（`git commit --only`），hash 由派工者以 `git log -- docs/governance/records/worklog/issue-91.md` 取得。
