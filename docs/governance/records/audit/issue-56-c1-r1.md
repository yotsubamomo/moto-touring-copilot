# Independent Audit Record — Issue #56（SPEC-SRC v1 SRC-2，CWA 結構探測工具）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v1（`docs/governance/records/decisions/derivation-spec-src.md` §1–§4、§4.3、§5.0、§5.2、§6、§11 CL-SRC-1～CL-SRC-10，commit `9dc4b77`）→ GitHub Issue #56（body UTF-8 SHA-256 `7727073e22d368a36896946cf1f08784ecc2a3203f58692313ed1091ca3ad5ea`，對照 Run 7 §4）；acceptor 決定 D-3、D-13、D-14（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）；依賴 SRC-1（`src/moto_copilot/sources/cwa.py`，#55 已結案） |
| 受審 Subject | Detached HEAD `392ab46`（BASE `195c8cc`）；受審 commit：`94693ef`（新增 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`）。Worklog commit `aded49a` 僅新增 `docs/governance/records/worklog/issue-56.md`。交錯之 E2-9 #58（`ee0e70c` 與其 worklog／audit）、SRC-3 #57、DA 裁決（`384a7ee`、`9dc4b77`）與 run-record commits 不屬本次受審 subject |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 高風險類別 | **H-1**（讀取憑證、送出請求，判定 3.1 第 1、2 項；另涉及第 3 項寫出回應與摘要）、**H-3**（技術檢查的陳述，判定 3.3 第 3 項）；依 `decision-20261117-high-risk-categories.md` §5 核對 |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30（Bindings m8 生效）、105、107、109、111、114、127、132、133（本次派工） |
| 日期 | 2026-11-28（+08:00） |

## 1. Assurance（Independence 與 Model Diversity）

- **(a) Context Independence（治理 §2.3 四項 properties）**
  1. **Independent context**：本次為全新 agy 對話（以 `--new-project` 啟動），未延續先前對話或 Executor context；派工 pack 僅提供契約、subject SHA、worklog 路徑與核對項目，未夾帶結論。
  2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30 生效）與 m9，agy 為 preferred `primary_reviewer`。本次派工之 session-level binding 證據由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 Run 7 事件 133；本 Reviewer 記為 **NOT VERIFIED（待派工者核對）**。
  3. **Autonomous access**：本 Reviewer 於專用 git worktree（`ag56r1`，無 `data/`、無 `.env`）中獨立讀取原始碼、diff、git 歷史與測試，並自行執行目標測試、CL-SRC-9 直接驗證與突變檢查（突變複本與 pytest `--basetemp` 皆置於 agy 自身 scratch 目錄，未修改 worktree 任何追蹤檔）。
  4. **Self-written record**：本檔 `docs/governance/records/audit/issue-56-c1-r1.md` 由本 Reviewer 親自寫出，為本次於 worktree 中唯一新增的檔案。
- **(b) Model Diversity**
  - **Executor**：依 Run 7 事件 127、132 為 `gov-executor`（`claude-opus-5-5`／`high`，agentId `a54fbc6e0a1ce7cc2`；派工者對 Executor 之正式 binding 核對紀錄不在本次受審範圍內）。
  - **Primary Reviewer**：agy `Gemini 4 Neon (Medium)`（Bindings O-7；session-level binding 證據待派工者於 Run 7 事件 133 補記）。
  - 因雙方本次派工之 binding 證據皆尚未由派工者完成最終核對紀錄，本 record **不宣稱 model diversity（no model diversity claim）**。

## 2. 審查範圍與執行之核對項目

### 2.1 指令與測試執行摘要

所有指令皆於本 worktree 內以 PATH 上之 `.venv\Scripts\python.exe` 執行，無任何網路連線，未存取 `data/`、`.env` 或 worktree 以外之 repo 路徑，未執行 `experiments/` 下任何腳本。依派工 tool-use 指示，pytest 一律使用 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，且**不執行完整測試套件**（見第 6 節 NOT VERIFIED）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| Git 歷史與受審 commit | `git rev-parse HEAD`、`git log --oneline 195c8cc..392ab46`、`git show --name-status 94693ef`、`git show --name-status aded49a`、`git status --short` | HEAD 為 `392ab46`；`94693ef` 僅新增 `experiments/cwa_probe/probe.py`（630 行）與 `tests/test_cwa_probe.py`（1091 行）；`aded49a` 僅新增 `docs/governance/records/worklog/issue-56.md`（257 行）；工作區乾淨 |
| 私有資料與金鑰閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line`（另加 `'*.key'` 複查） | **`0`** |
| 目標測試（-q） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_tmp1 tests/test_cwa_probe.py` | **`81 passed in 6.70s`** |
| 目標測試（-rxX） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_tmp2 tests/test_cwa_probe.py` | **`81 passed in 6.16s`**，0 skipped、0 xfail、0 xpass |
| xfail／skip 標記掃描 | Python regex `\b(xfail\|skip\|skipif)\b` 掃描 `tests/test_cwa_probe.py` | **`[]`**（0 命中） |
| FM-6 凍結指紋核對 | `$env:PYTHONPATH="src"; python -c "... code_fingerprint(root) == fm['code']['files']; manifest_violations(fm); rule_t_file_sha256(fm_path)"` | 16 個檔完全相符（`True`）、`manifest_violations == []`、`FM-20261120-01.json` SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| CL-SRC-9 直接結構驗證 | 對未修改之 `probe.summarize_reply` 輸入無假設鍵名之合成回應 `{"success": "true", "records": {"Stations": [{"StationName": "南投", "Metrics": [{"MetricName": "Rain"}]}]}}` | 輸出 `{"locations": {"count": 0, "first": []}, "elements": [], "sun": null}`（**`locations.count` 為 `0`，`elements` 為 `[]`，違反 CL-SRC-9**；見第 4 節 **R1-56-01**） |

### 2.2 逐項契約核對（AC(1)–(6)、CL-SRC-2／3／4／7／8／9／10、H-1／H-3）

| 項目 | 契約條款 | 原始碼／測試證據 | 判定 |
| --- | --- | --- | --- |
| **AC(1) 金鑰讀取與保密** | §4.3、§5.2 AC(1)、DD-SRC-3、H-1 | `probe.py:266-293`：`check_key_env_name` 驗證變數名並拒絕 `ANTHROPIC*`；`load_key` 僅呼叫 `environ.get(name)`（不列舉 `environ`），非空即回傳而不讀 `.env`，否則讀 `repo_root/.env` 並只取 `variable.strip() == name` 之第一行；`probe.py:587-594` 拒絕含金鑰之 `--request`、交給 `CwaClient` 後 `del key`；`_SafeArgumentParser` 與所有 `Refused` 訊息皆為固定文字不含值；原始檔名 `<NN>-<dataset_id>.json`（`probe.py:537`）不含金鑰；`probe.py:601-603` 寫出與印出摘要前再掃描整份摘要。`test_cwa_probe.py:300-447` 完整驗證環境優先、`.env` 單一變數、各種失敗／拒絕路徑無金鑰外洩與讀檔防護 | **PASS** |
| **CL-SRC-4 回顯掃描** | §11 CL-SRC-4、AC(1)、H-1 | `probe.py:298-330`：`key_forms` 涵蓋原樣、`quote`／`quote_plus`（`safe=""` 與 `"/"`）、大小寫十六進位、JSON 跳脫（含 `\/`）；`_holds_key` 先掃原始 bytes 再掃解碼後所有字串與鍵名（捕獲 `\uXXXX`）；`probe.py:532-533, 614-615` 命中時不寫原始檔、記錄 `status="key_echoed"`、停止後續請求、stderr 僅印 `key_echoed\n`。`test_cwa_probe.py:372-404` 驗證 6 種形式×（值／鍵名）、`\uXXXX` 與第 2 請求回顯保留第 1 原始檔 | **PASS** |
| **AC(2) `--request` 語法與上限** | §4.3、§5.2 AC(2) | `probe.py:102, 201-225, 578`：`MAX_REQUESTS = 6`；於讀金鑰與送出前驗證 1～6 筆、`DATASET_ID.fullmatch`、固定順序之選用 `locationName=` 與 `elementName=`、非空且無 Unicode `C*` 控制字元。`test_cwa_probe.py:451-500` 覆蓋 25 種非法格式、0／7／6 筆與合法請求對應 `cwa._request_url` | **PASS** |
| **AC(3) 任一失敗即停、CL-SRC-2／3／7／8** | §4.3、§5.2 AC(3)、§11 CL-SRC-2、CL-SRC-3、CL-SRC-7、CL-SRC-8 | `probe.py:514-557`：依序送出，每筆呼叫 `client.fetch` 一次；任一 `CwaFailure`、`key_echoed`、`raw_not_written`、`success_not_true`（頂層為 dict 且 `success != "true"`，先經 CL-SRC-4 掃描並寫出原始檔，符合 CL-SRC-7，摘要僅記 `_success_value`）、`summary_error` 皆設 `stopped` 並立即 `break`；`STOP_NOTES`（`probe.py:122-136`）涵蓋全部 12 類停止原因，每則皆明示依 SPEC-SRC §5.4 與 CL-SRC-3 停止並 route 至 Design Authority、不得將授權碼改放 URL。`test_cwa_probe.py:505-611` 完整覆蓋並以替身計數確認後續未送出 | **PASS** |
| **AC(4) `--raw-dir` 與 `--summary-out`** | §4.3、§5.2 AC(4) | `probe.py:228-263, 579-580`：`check_raw_dir` 以 `resolve()` 檢查不在傳入 `repo_root` 亦不在真實 `REPO_ROOT` 內、必須為已存在且為空之目錄；`check_summary_out` 驗證父目錄恰為 `repo_root/experiments/cwa_probe/results/`、副檔名 `.json`、不存在亦非 symlink；寫入採 `xb`／`x`（不存在才建立）。`test_cwa_probe.py:615-662` 驗證皆於送出與讀金鑰前拒絕 | **PASS** |
| **AC(5) 摘要欄位、CL-SRC-10、H-3 陳述** | §4.3、§5.2 AC(5)、§11 CL-SRC-10、H-3 | 頂層與每筆鍵集合符合 §4.3＋CL-SRC-10 允許之框架欄位；不含授權碼、header、URL、預報數值、經緯度或日出時刻；地點最多顯示 5 筆（`MAX_LOCATIONS_SHOWN = 5`）；`TITLE`／`STATEMENT`（`probe.py:109-113`）符合 H-3 用語（結構技術檢查、非預報、非官方警特報、非驗證、非 E1 Lite／E2 結果、降雨機率 ≥70% 規則非官方警特報）。`test_cwa_probe.py:666-800` 覆蓋上述項目 | **PASS**（框架與 H-3）；**CL-SRC-9 見下列 FAIL** |
| **CL-SRC-9 找不到鍵名不得為 `0`** | §11 CL-SRC-9（`derivation-spec-src.md:200`） | `probe.py:408-412` `_locations` 在找不到 `LocationName`／`CountyName` 鍵時回傳 `{"count": 0, "first": []}`（**寫成 `0`**）；`probe.py:434-463` `_elements` 在找不到 `ElementName` 鍵時回傳 `[]`（而非 `null` 或缺少）；僅 `_sun`（`probe.py:492-493`）回傳 `None`。`test_cwa_probe.py:707, 718-724` 未保證 CL-SRC-9，反而斷言無鍵時 `locations.count == 0` 與 `elements == []`；突變 `M6_found_nothing_locations_stays_0` 存活（`rc=0`） | **FAIL（Blocking：R1-56-01）** |
| **AC(6) 無網路與唯一經 `CwaClient`** | §5.0、§5.2 AC(6)、SRC-1 | `probe.py` 僅匯入標準函式庫、`freeze_manifest.parse_strict_json` 與 `sources.cwa`（`CwaClient` 等），無任何網路／socket／HTTP 模組；`test_cwa_probe.py:60-68, 804-848, 898-910` 以 autouse `no_network` 封鎖 `socket.socket`／`create_connection`／`getaddrinfo`，並以替身 `opener`、預設 `_https_get` 替換與 AST 證明唯一經由 `CwaClient` | **PASS** |
| **檔案邊界與 FM-6** | §5.0、§5.2 | `git show --name-status 94693ef` 僅新增兩允許檔；未觸及任何禁止清單檔案或 FM-6（16 檔指紋不變） | **PASS** |

### 2.3 獨立突變驗證（於 agy scratch 暫存複本執行）

本 Reviewer 於 `<agy scratch>\audit_mut\work` 複製 `experiments/cwa_probe/probe.py` 與 `tests/test_cwa_probe.py`（worktree 檔案完全未動），先確認基線 `41 passed, 40 deselected in 2.51s`（僅跑 AC 與防護測試，排除測試檔自身 `test_mutation_*`），再逐一植入 8 項針對 H-1／H-3／CL-SRC-4／CL-SRC-9／`CwaClient` 之獨立突變：

| 突變 ID | 植入變更 | 結果 | 首次捕獲測試 |
| --- | --- | --- | --- |
| M1 | `load_key` 額外讀取第二個環境變數 `SYNTH_OTHER_SECRET` | **CAUGHT (`rc=1`)** | `test_ac[ac1 environment value used, .env not read]` |
| M2 | `run` 於 `del key` 前將 `key` 輸出至 `stderr` | **CAUGHT (`rc=1`)** | `test_ac[ac1 environment value used, .env not read]` |
| M3 | `CwaFailure` 時重試呼叫 `client.fetch` 一次 | **CAUGHT (`rc=1`)** | `test_ac[ac3 each failure stops]` |
| M4 | 偵測到 `key_echoed` 時仍先將原始回應寫入 `--raw-dir` | **CAUGHT (`rc=1`)** | `test_ac[ac1 key never shown]` |
| M5 | `_sun` 找不到日出日沒鍵時改回傳 `0`（原為 `None`） | **CAUGHT (`rc=1`)** | `test_ac[ac5 values]`（`assert (0 is None)`） |
| M6 | `_locations` 找不到地點鍵時維持回傳 `{"count": 0, "first": []}` | **SURVIVED (`rc=0`, 41 passed)** | 未被任何測試捕獲（證實 **R1-56-01**） |
| M7 | `_probe` 內匯入 `urllib.request` 旁路 `CwaClient` | **CAUGHT (`rc=1`)** | `test_ac[ac6 no network module]` |
| M8 | `_probe` 直接呼叫 `client._opener('https://evil.invalid/', {}, 5.0)` 旁路 `CwaClient.fetch` | **CAUGHT (`rc=1`)** | `test_ac[ac1 environment value used, .env not read]` |

## 3. Executor Concerns 判定（Worklog `issue-56.md` §10）

（C-1、C-2、C-6、C-7 已於 R1 前由 DA 以 CL-SRC-7～CL-SRC-10 裁決；以下判定交由 Reviewer 之 C-3、C-4、C-5、C-9。）

| Concern | 判定 | 理由 |
| --- | --- | --- |
| **C-3**（讀 `.env` 須讀取整檔以尋找 `--key-env-name` 那一行，但只使用該行、不輸出其他變數） | **Within contract** | 檔案系統上定位單一變數本需掃描 `.env` 內容；`load_key`（`probe.py:275-293`）嚴格比對 `variable.strip() == name`，其餘行立即丟棄且未進入任何狀態或輸出，已由 AC(1) 測試證明。 |
| **C-4**（額外拒絕 `ANTHROPIC*` 變數名與含授權碼之 `--request`） | **Within contract** | 屬更嚴格的 fail-closed H-1 防護，防止誤送其他憑證至氣象署或將授權碼帶入 URL 查詢參數；不影響 D-14（`CWA_API_KEY`）與合法請求。 |
| **C-5**（CL-SRC-4 額外掃描小寫十六進位、JSON 跳脫與解析後字串；`quote_plus` 與 `quote` 對 SRC-1 接受之金鑰相同故無獨立突變） | **Within contract** | 較 CL-SRC-4 最低要求更嚴格；因 SRC-1 拒絕含空白之金鑰，`quote_plus` 與 `quote` 結果等價，保留以維持完整且不另造無意義突變屬合理。 |
| **C-9**（兩項自測突變分別由 SRC-1 第二道防線與整份摘要掃描捕獲） | **Within contract**（資訊） | 反映縱深防禦（`CwaClient` 檢查與 `probe.py:601` 整份摘要掃描），未削弱任何 AC 保證。 |

## 4. Findings

### R1-56-01（High／**Blocking**）：違反 CL-SRC-9 — 找不到假設鍵名時摘要寫成 `0`／空清單而非缺少或 `null`，且測試未保證此條件

- **契約依據**：SPEC-SRC v1 §11 **CL-SRC-9**（`docs/governance/records/decisions/derivation-spec-src.md:200`，commit `9dc4b77`；Run 7 事件 133）：「依假設的鍵名（`LocationName`／`CountyName`、`Geocode`、`ElementName`、`StartTime`／`EndTime`、`Date`、日出日沒的鍵）擷取的欄位只是方便的摘要。**這些鍵名不存在時對應的欄位是空的，它必須與『找到了、但數目是 0』可以區分（以缺少或 `null` 表示，不寫成 0），現行測試若已如此即不修改。**」
- **證據**：
  1. `experiments/cwa_probe/probe.py:408-412`：`_locations(data)` 在整個回應中皆找不到 `LocationName` 或 `CountyName` 鍵時，`found` 為 `[]`，直接回傳 `{"count": 0, "first": []}`（`count` 為 `0`，而非 `null` 或省略），無法區分「鍵名不存在」與「找到容器但數目為 0」。
  2. `experiments/cwa_probe/probe.py:434-463`：`_elements(data)` 在找不到 `ElementName` 鍵時回傳 `[]`（而非 `None`／省略）；元素內找不到 `StartTime`／`EndTime` 時 `periods` 亦回傳 `[]`（僅 `earliest_start`、`latest_end` 為 `None`）。相對地，`_sun(data)`（`probe.py:492-493`）在找不到對應鍵名時已正確回傳 `None`（JSON `null`）。
  3. 直接執行驗證（見 2.1 節）：輸入無任何假設鍵名之合成回應 `{"success": "true", "records": {"Stations": [{"StationName": "南投", "Metrics": [{"MetricName": "Rain"}]}]}}`，`probe.summarize_reply` 輸出 `{"locations": {"count": 0, "first": []}, "elements": [], "sun": null}`。
  4. `tests/test_cwa_probe.py:707, 718-724`：測試未驗證 CL-SRC-9，反而對不含 `LocationName`/`CountyName` 鍵的 `forecast(towns=())` 斷言 `entry["locations"]["count"] == 0`，對不含 `ElementName` 鍵的 `sun_reply()` 斷言 `sun["elements"] == []`；獨立突變 `M6_found_nothing_locations_stays_0` 全數通過（`rc=0`, 41 passed）。
- **要求修正（Required fix）**：
  1. 修改 `experiments/cwa_probe/probe.py`：
     - 當回應中找不到 `_LOCATION_NAME_KEYS`（`locationname`、`countyname`）鍵名時，`_locations(data)` 不得回傳 `{"count": 0, "first": []}`，必須回傳 `None`（JSON `null`）或省略該欄（與 `_sun` 一致，且永不以 `0` 表示找不到鍵名）。
     - 當回應中找不到 `_ELEMENT_NAME_KEY`（`elementname`）鍵名時，`_elements(data)` 應回傳 `None`（JSON `null`）或省略該欄；元素中找不到 `StartTime`／`EndTime` 時，`periods` 亦應以 `None` 或省略表示，與「有找到鍵名但數目為 0」區分。
  2. 修改 `tests/test_cwa_probe.py`：
     - 新增明確的 AC(5)／CL-SRC-9 測試案例，以不含假設鍵名的合成回應（例如僅含 `StationName`、`MetricName`）證明 `locations`、`elements`、`sun` 皆為缺少或 `null`、絕不為 `0`；同步更新 `check_at_most_five_locations_are_named`（`count == 0` 案例）與 `check_the_summary_values`（`sun["elements"]`）的預期；並新增對應突變測試以確保回傳 `0` 時測試必定失敗。

- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

## 5. H-1 與 H-3 最低核對結論（`decision-20261117-high-risk-categories.md` §5）

- **H-1**：diff 與新檔不含真實憑證值（僅合成 `FAKE_KEY`、`OTHER_VALUE`）；僅讀 `--key-env-name` 單一變數（環境優先，否則 `repo_root/.env`）；授權碼僅經 `CwaClient` 放入 `Authorization` header，不出現在 stdout、stderr、摘要、原始檔名或已寫出之原始檔（CL-SRC-4 多形式掃描）；無端點或 URL 參數、無自建網路傳輸；最多 6 個請求、不重試、失敗即停；不涉及付費呼叫；`git ls-files` 不含 `.env`、`*.key`（計數 0）。**通過。**
- **H-3**：摘要 `TITLE` 與 `STATEMENT` 明確界定本工具為結構技術檢查，非天氣預報、不含預報數值、非官方警特報、非驗證、非 E1 Lite／E2 結果，且明記降雨機率 ≥70% 規則非官方警特報；測試回應皆為合成資料，未將技術檢查或合成測試寫成真實 CWA 資料或實驗結果；未觸及保留行程或 FM-6。惟因 **R1-56-01（CL-SRC-9）** 存在，結構摘要在鍵名不符時將「找不到鍵名」呈現為 `count: 0`，須於修正後以 R2 覆核。

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required Authority |
| --- | --- | --- |
| 完整測試套件（`python -m pytest -q`） | 依派工 tool-use 指示，先前 agy session 在 sandbox 執行完整 pytest 曾停滯，故本次僅於前景執行目標測試檔（`tests/test_cwa_probe.py`，兩輪皆 81 passed）；完整套件結果由派工者另行於 run record 提供 | Orchestrator／派工者 |
| 本次 agy R1 派工之 session-level binding 證據（Bindings §3.3 (3)） | 依 Bindings §3.3 (3) 與派工指示，須由派工者於本 session 結束後核對並記入 Run 7 事件 133 | Orchestrator／派工者 |
| 氣象署正式伺服器之真實回應結構與行為（header 授權、嚴格 JSON、無 User-Agent、是否回顯授權碼、實際鍵名） | 本 Ticket 排除真實執行且禁止任何網路連線；留待 W-SRC-PROBE（SPEC-SRC §5.4、D-13、D-14）核對 | Design Authority（若探測不符時）／acceptor（D-3、D-13、D-14） |
| GitHub 上 Issue #56 的即時遠端內文 | 禁止網路與 GitHub 呼叫；本次係依派工所附逐字內文（UTF-8 SHA-256 `7727073e…d5ea`，與 Run 7 §4 相符）審查 | Orchestrator |

Verdict: BLOCKING
