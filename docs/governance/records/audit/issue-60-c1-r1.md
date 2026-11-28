# Independent Audit Record — Issue #60（SPEC-SRC v2 SRC-7，CWA 查詢參數）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md` §5.0 共通規則、§11 CL-SRC-1～12、§12.1–§12.2 DD-SRC-5～10（含 DD-SRC-9）、§12.3 SRC-7 表（commit `cc88e6f`）、§13 CL-SRC-13～14（commit `92d5415`））→ GitHub Issue #60（body UTF-8 SHA-256 `af33eb6307605de4ac02db38a18f73b2eed3021f18c400abbaa8c8d7098663f8`，與 Run 7 §4 所記完全相符）；acceptor 決定 D-3、D-13～D-20（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）；前案閉合紀錄：`issue-55-c1-r1.md`（SRC-1 #55）、`issue-56-c2-r2.md`（SRC-2 #56） |
| 受審 Subject | Detached HEAD `ad6a0d2`（BASE `776a851`）；受審 commits：**`0a184d8`**（`tests/test_sources_fuel_val2.py` 允許集合單一斷言）與 **`6420b13`**（`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`）。`a97305a` 僅新增 worklog `docs/governance/records/worklog/issue-60.md`。交錯之 SRC-4（`626c407`）、DA 裁決（`7519dff`、`92d5415`、`c0c6a1c`）與 run-record commits 不屬本次受審 subject |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 高風險類別 | **H-1**（送出請求、查詢參數與 URL 決定方式、授權碼僅置於 header：判定 3.1 第 2 項）；依 `decision-20261117-high-risk-categories.md` §5 執行最低核對 |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30（Bindings m8 生效）、160～169（事件 169 為本次 R1 派工） |
| 日期 | 2026-11-28（+08:00） |

## 1. Assurance（Independence 與 Model Diversity）

- **(a) Context Independence（治理 §2.3 四項 properties）**
  1. **Independent context**：本次為全新 agy 對話（以 `--new-project` 啟動），未延續先前對話或 Executor context；派工 pack 僅提供契約、受審 subject SHA、worklog 路徑與核對項目，未夾帶結論。
  2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30 生效），agy 為 preferred `primary_reviewer`。本次派工之 session-level binding 證據由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 Run 7 事件 169；本 Reviewer 記為 **NOT VERIFIED（待派工者核對）**。
  3. **Autonomous access**：本 Reviewer 於專用 git worktree（`ag60r1`，無 `data/`、無 `.env`）中獨立讀取原始碼、完整 diff、git 歷史、契約與測試，並自行執行目標測試與獨立突變驗證（所有突變複本與 pytest `--basetemp` 皆置於 agy 自身 scratch 目錄，未修改 worktree 任何追蹤檔）。
  4. **Self-written record**：本檔 `docs/governance/records/audit/issue-60-c1-r1.md` 由本 Reviewer 親自寫出，為本次於 worktree 中唯一新增的檔案。
- **(b) Model Diversity**
  - **Executor**：依 Run 7 事件 161、164 為 `gov-executor`（`claude-opus-5-5`／`high`，agentId `a937219d96e71b865`；派工者對 Executor 之正式 binding 核對紀錄不在本次受審範圍內）。
  - **Primary Reviewer**：agy `Gemini 4 Neon (Medium)`（session-level binding 證據待派工者於 Run 7 事件 169 補記）。
  - 因雙方本次派工之 binding 證據尚未由派工者完成最終核對，本 record **不宣稱 model diversity（no model diversity claim）**。

## 2. 審查範圍與執行之核對項目

### 2.1 指令與測試執行摘要

所有指令皆於本 worktree 內以 PATH 上之 `.venv\Scripts\python.exe` 前景執行，無任何網路連線，未存取 `data/`、`.env` 或 worktree 以外之 repo 路徑，未執行 `experiments/` 下任何腳本。依派工 tool-use 指示，pytest 一律使用 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，且**不執行完整測試套件**（見第 6 節 NOT VERIFIED）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| Git 歷史與受審 commits | `git rev-parse HEAD`、`git log --oneline 776a851..ad6a0d2`、`git show --stat 0a184d8 6420b13 a97305a`、`git show --name-only --pretty=format: 0a184d8 6420b13 a97305a`、`git status --short` | HEAD `ad6a0d2`；`0a184d8` 僅動 `tests/test_sources_fuel_val2.py`（+2/-1）；`6420b13` 僅動 `src/moto_copilot/sources/cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`（+631/-35）；`a97305a` 僅動 `docs/governance/records/worklog/issue-60.md`；工作區乾淨 |
| 私有資料與金鑰閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key' \| Measure-Object).Count` | **`0`** |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pt_q" tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_fuel_val2.py` | **`726 passed in 19.57s`**（exit 0；`test_sources_cwa.py` 343 + `test_cwa_probe.py` 101 + `test_sources_fuel_val2.py` 282） |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pt_rxX" tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_fuel_val2.py` | **`726 passed in 16.98s`**（exit 0；0 skipped、0 xfail、0 xpass） |
| xfail／skip 標記掃描 | Python regex `\b(?:xfail\|skip\|skipif)\b` 掃描 `tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`、`tests/test_sources_fuel_val2.py` | 三檔皆 **`[]`**（0 命中） |
| CL-SRC-13 既有測試 diff 完整核對 | `git diff 776a851..6420b13 -- tests/test_sources_cwa.py`、`git diff 776a851..6420b13 -- tests/test_cwa_probe.py` 及刪除行與 AST 呼叫差異掃描 | `test_sources_cwa.py` 僅刪除 1 行（`fetch` 參數清單）並以 `\|=` 追加 `EXPECTED_CALLS`；`test_cwa_probe.py` 僅刪除 3 行（`MUTANTS["H1 an order of names not checked"]` 指向新順序檢查）；`cwa.py` 新增恰 9 種呼叫、移除 0 種、無新匯入模組 |
| CL-SRC-14 與 W-SRC-PROBE-2 62 日期實測 | 以 `cwa._request_url` 與 `probe.check_requests` 直接測試 `A-B0062-001` 之 `2026-12-01`..`2027-01-31`（62 個日期）及 `timeFrom=2026-12-01T00:00:00`／`timeTo=2027-01-31T23:59:59` | **`URL_DATES_OK True`**、**`URL_TIME_OK True`**、**`PROBE_CHECK_62_OK True`**（兩者皆接受，不阻擋 W-SRC-PROBE-2） |
| FM-6 凍結指紋核對 | `$env:PYTHONPATH="src"; python -c "... code_fingerprint(root) == fm['code']['files']; manifest_violations(fm); rule_t_file_sha256(fm_path)"` | 16 個檔完全相符（`True`）、`manifest_violations == []`、`FM-20261120-01.json` SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |

### 2.2 逐項契約核對（AC(1)–(5)、CL-SRC-13／14 與 H-1）

| 項目 | 契約條款 | 原始碼／測試證據 | 判定 |
| --- | --- | --- | --- |
| **AC(1) 新參數 URL 形式、送出前拒絕、授權碼僅在 header** | §12.3 SRC-7 AC(1)、CL-SRC-14、H-1 | `cwa.py:100-104` 定義 `QUERY_NAMES`、`MAX_DATES = 62`、`MAX_LIMIT = 10_000`、`_TIME`（ASCII `YYYY-MM-DDThh:mm:ss`）、`_DATE`（ASCII `YYYY-MM-DD`）；`_check_time`（`cwa.py:163-175`）、`_check_dates`（`cwa.py:178-193`）、`_check_count`（`cwa.py:196-204`）要求精確型別 `type(x) is str`/`int`（拒絕 `bool` 與子類別）、格式與真實日期時刻、1～62 日期、`limit` 1～10,000、`offset >= 0`，錯誤以固定訊息（`from None`）拋出、不重複輸入值；`_request_url`（`cwa.py:207-239`）檢查 `time_from > time_to`、以 `_check_names` 檢查 `county_names`，依 `format=JSON` 與 `QUERY_NAMES` 固定順序組合查詢（`CountyName` 同 `locationName` 以 `quote(..., safe=",")` 編碼；時間、日期、數字僅含安全 ASCII 字元直接寫出）；`fetch`（`cwa.py:308-316`）先呼叫 `_request_url` 再呼叫 `self._opener(url, {"Authorization": self.__api_key}, TIMEOUT_S)`，授權碼絕不進 URL。`probe.py:126-131, 185-198, 238-278, 582-583, 648-649` 支援六個新部分依 `REQUEST_PARTS` 固定順序各最多一次，純十進位檢查 `_DECIMAL`，並於送出任何請求前呼叫 `cwa._request_url(request.dataset_id, **request.query)` 檢核新值，且 `Request.texts()` 納入全部新值做授權碼掃描。測試覆蓋見 `test_sources_cwa.py:935-1124` 與 `test_cwa_probe.py:1182-1265`（含真實 `http.client` wire 層驗證授權碼僅出現於 `Authorization` 行恰一次） | **PASS** |
| **AC(2) 參數名稱封閉、無任意鍵值** | §12.3 SRC-7 AC(2)、H-1 | `CwaClient.fetch`（`cwa.py:308-311`）與 `_request_url`（`cwa.py:207-209`）僅接受固定之六個新 keyword-only 參數，無 `*args`、無 `**kwargs`；`cwa.QUERY_NAMES` 與 `probe.REQUEST_PARTS` 皆為封閉 8 元組；`probe.py:258` 拒絕任何不在 `REQUEST_PARTS` 中、重複或亂序之名稱。`test_sources_cwa.py:1126-1168`（含 21 種非法關鍵字、位置參數拒絕與 64 種組合窮舉）及 `test_cwa_probe.py:1209-1217, 1267-1270` 完整驗證 | **PASS** |
| **AC(3) SRC-1／SRC-2 既有行為與測試維持；CL-SRC-13 三處盤點型斷言只延伸不放寬** | §12.3 SRC-7 AC(3)、§13 CL-SRC-13 | 檢視 `git diff 776a851..6420b13 -- tests/test_sources_cwa.py tests/test_cwa_probe.py` 全文確認：(1) `test_sources_cwa.py:615-617` 原 `EXPECTED_CALLS` 字面未改，僅以 `\|=` 加入新檢查函式所增之恰 9 種呼叫（`_DATE.fullmatch`、`_TIME.fullmatch`、`_check_count`、`_check_dates`、`_check_time`、`date.fromisoformat`、`datetime.fromisoformat`、`str`、`type`），斷言仍為精確相等 `==`；(2) `test_sources_cwa.py:672-673` `fetch` 參數清單原 4 名保留並接 `*SRC7_PARAMETERS`，仍為精確相等 `==`；(3) `test_cwa_probe.py:1058-1061` `MUTANTS["H1 an order of names not checked"]` 指向新的 `REQUEST_PARTS.index(name) <= last` 順序檢查，原標籤、去除順序而保留唯一性之突變意圖及檢查函式不變且仍被捕獲。其餘所有 SRC-1（169 個）與 SRC-2（88 個）既有測試一字未改且全數通過 | **PASS** |
| **AC(4) DD-SRC-9 允許集合單一斷言變更** | §12.3 SRC-7 AC(4)、§12.2 DD-SRC-9、§11 CL-SRC-1 | `git show 0a184d8` 確認僅修改 `tests/test_sources_fuel_val2.py:1386-1387`，將允許集合擴充為 `{"__init__.py", "fuel.py", "cwa.py", "road_events.py", "forecast.py", "dusk.py", "stations.py"}`（恰加入 `forecast.py`、`dusk.py`、`stations.py`）；第 1382～1385 行前四個斷言（`__init__.py` 僅匯入 `fuel`、無 I/O、包含 `__init__.py` 與 `fuel.py`）一字未改；`test_sources_fuel_val2.py` 全數 282 個測試通過 | **PASS** |
| **AC(5) 測試無網路與檔案邊界** | §5.0、§12.3 SRC-7 AC(5) | `test_sources_cwa.py` 與 `test_cwa_probe.py` 維持 autouse `no_network` 封鎖 socket；`test_src7_ac5_runtime_no_environment_and_no_file_access_with_the_new_parameters`（`test_sources_cwa.py:1171-1184`）驗證帶新參數成功與拒絕路徑均不觸及環境、檔案或 stdout/stderr；受審 commits 僅觸及 5 個允許檔，未改 `sources/__init__.py`、`sources/fuel.py` 或 FM-6 16 檔；測試資料皆為合成（2031／2032 年與公開縣市名稱） | **PASS** |
| **CL-SRC-14 較嚴格規則相容性** | §13 CL-SRC-14、§12.2 DD-SRC-7 | 獨立驗證 `A-B0062-001` 之 W-SRC-PROBE-2 需求（`2026-12-01`..`2027-01-31` 恰 62 個存在日期，及 `2026-12-01T00:00:00`..`2027-01-31T23:59:59`）皆被 `cwa._request_url` 與 `probe.check_requests` 接受，無阻擋 | **PASS** |

### 2.3 獨立突變驗證（於 agy scratch 暫存複本執行）

本 Reviewer 於 `<agy scratch>\audit_mut\work` 建立獨立複本（worktree 檔案完全未動），先確認基線通過（`test_sources_cwa.py`：`343 passed in 1.37s`；`test_cwa_probe.py -k "not test_mutation"`：`57 passed, 44 deselected in 4.57s`），再逐一植入針對 H-1、AC(1)–(4) 與 CL-SRC-13 之獨立突變：

| 突變 ID | 植入變更 | 結果 | 首次捕獲測試／驗證 |
| --- | --- | --- | --- |
| M1 | `cwa.py`：帶 `dates` 時將 `self.__api_key` 附加進 URL 查詢字串 | **CAUGHT (`rc=1`)** | `test_src7_ac1_each_new_parameter_has_its_url_form[kwargs3-format=JSON&Date=2031-01-01]` |
| M2 | `cwa.py`：`CwaClient.fetch` 簽章加入 `**extra` 接受任意關鍵字 | **CAUGHT (`rc=1`)** | `test_ac5_there_is_no_endpoint_parameter` |
| M3 | `cwa.py`：移除 `_check_dates` 之 `date.fromisoformat` 檢查（於 `-k "not ast"` 下確認行為測試捕獲） | **CAUGHT (`rc=1`)** | `test_src7_ac1_dates_outside_their_form_or_over_62_are_refused_before_sending[bad6]` |
| M4 | `cwa.py`：將 `_check_dates` 上限改為 `MAX_DATES + 1`（允許 63 個日期） | **CAUGHT (`rc=1`)** | `test_src7_ac1_dates_outside_their_form_or_over_62_are_refused_before_sending[bad17]` |
| M5 | `cwa.py`：移除 `time_from > time_to` 拒絕條件 | **CAUGHT (`rc=1`)** | `test_src7_ac1_time_from_later_than_time_to_is_refused_and_equal_is_accepted` |
| M6 | `cwa.py`：將 `limit` 範圍放寬為 `0..MAX_LIMIT + 1` | **CAUGHT (`rc=1`)** | `test_src7_ac1_limit_and_offset_outside_their_range_or_type_are_refused_before_sending[limit-0-ValueError]` |
| M7 | `cwa.py`：`_check_count` 改為 `isinstance(value, int)`（允許 `bool` 與 `int` 子類別） | **CAUGHT (`rc=1`)** | `test_src7_ac1_limit_and_offset_outside_their_range_or_type_are_refused_before_sending[limit-True-TypeError]` |
| M8b | `cwa.py`：在 `_check_time` 加入未列於 `EXPECTED_CALLS` 之呼叫 `abs(0)`（驗證盤點斷言仍為精確檢查未放寬） | **CAUGHT (`rc=1`)** | `test_ac5_ast_no_environment_file_log_or_print_access` |
| M9 | `probe.py`：略過送出前之 `_request_url(request.dataset_id, **request.query)` 檢查 | **CAUGHT (`rc=1`)** | `test_src7_ac[src7 ac1 bad parts refused]` |
| M10 | `probe.py`：接受不在 `REQUEST_PARTS` 中之任意部分名稱 | **CAUGHT (`rc=1`)** | `test_src7_ac[src7 ac1 bad parts refused]` |
| M11b | 於 scratch 複本 `sources/` 新增未授權檔 `unexpected.py` 核對 DD-SRC-9 允許集合 | **CAUGHT (`False`)** | `actual <= allowed` 為 `False`（多出 `['unexpected.py']`）；移除後為 `True` |

## 3. Executor Concerns 判定（Worklog `issue-60.md` §10）

| Concern | 判定 | 理由與證據 |
| --- | --- | --- |
| **C-1**（三處盤點型斷言隨範圍延伸） | **Closed by CL-SRC-13（Within contract）** | DA 已於 R1 前以 CL-SRC-13（`92d5415`）裁決在契約內；本 Reviewer 完整核對 `git diff 776a851..6420b13` 確認僅此三處、原項全數保留、精確斷言未放寬，並以突變 M2、M8b 佐證 |
| **C-2**（較嚴格之 fail-closed 檢查規則） | **Closed by CL-SRC-14（Within contract）** | DA 已於 R1 前以 CL-SRC-14（`92d5415`）裁決在契約內；本 Reviewer 獨立驗證 W-SRC-PROBE-2 所需之 62 個日期（`2026-12-01`..`2027-01-31`）與對應 `timeFrom`/`timeTo` 均通過檢查 |
| **C-3**（Executor 於主 checkout 執行 `probe.py --help` 一次，偏離「不執行 `experiments/` 下既有腳本」） | **Procedural deviation, non-blocking（已由 Orchestrator 處置）** | 獨立核對 `experiments/cwa_probe/probe.py:638`：`run()` 第一步即執行 `_parser().parse_args(...)`，`--help` 立即以 exit 0 結束，發生於 `check_requests`、`load_key`、讀取環境或 `.env`、建立 `CwaClient` 與任何網路／寫檔動作之前。無金鑰接觸、無網路、無寫檔、無程式缺陷。Orchestrator 已於 Run 7 事件 164 記為「無安全影響之程序偏差，不需處置」，本 Reviewer 同意且不另立 blocking finding |
| **C-4**（新參數名稱與 `:` 不編碼對氣象署真實 API 是否有效） | **Within contract（NOT VERIFIED）** | 本 Ticket 禁止網路請求；依 DD-SRC-7、CL-SRC-8、CL-SRC-14 留待 W-SRC-APIDOC 與 W-SRC-PROBE-2 核對，若不被接受須停止並 route 至 DA。記入第 6 節 NOT VERIFIED |
| **C-5**（並行時主 checkout 完整 pytest 之 21 失敗皆在 SRC-4 未 commit 檔） | **External to #60 subject** | 不屬 #60 受審範圍；Run 7 事件 169 載明 SRC-4 commit `626c407` 後完整套件為 `13930 passed`，且派工者另於 `pt6061` 執行完整套件（見第 6 節） |

## 4. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

## 5. H-1 最低核對結論（`decision-20261117-high-risk-categories.md` §5）

- **H-1（判定 3.1 第 2 項）**：
  - diff 與新測試不含真實憑證值（僅合成 `FAKE_KEY`）；未讀 `.env` 或環境變數（`cwa.py` AST 與執行期替身證明）。
  - 授權碼僅置於 `Authorization` header，不出現在 URL、失敗訊息、拒絕例外、stdout/stderr 或摘要中（wire 層測試、64 組合測試、`probe.py` `Request.texts()` 掃描及突變 M1 佐證）。
  - 端點維持常數 `ENDPOINT`、無端點覆寫、查詢參數名稱為封閉集合（`QUERY_NAMES`／`REQUEST_PARTS`），無 `**kwargs`（突變 M2、M10 佐證），不合語法值在送出前拒絕（突變 M3～M7、M9 佐證）。
  - 不涉及付費 API 呼叫。
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key'` 計數為 **`0`**。
  - **結論：通過。**

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required Authority |
| --- | --- | --- |
| 完整測試套件（`python -m pytest -q`） | 依派工 tool-use 指示，先前 agy session 在 sandbox 執行完整 pytest 曾停滯，故本次僅於前景執行目標測試檔（`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`、`tests/test_sources_fuel_val2.py`，共 `726 passed`）；完整套件結果由派工者另行於 `pt6061` 執行並記入 run record | Orchestrator／派工者 |
| 本次 agy R1 派工之 session-level binding 證據（Bindings §3.3 (3)） | 依 Bindings §3.3 (3) 與派工指示，須由派工者於本 session 返回後核對並記入 Run 7 事件 169 | Orchestrator／派工者 |
| 氣象署正式伺服器是否接受 `timeFrom`、`timeTo`、`Date`、`CountyName`、`limit`、`offset` 參數名稱與 `timeFrom`/`timeTo` 之 `:` 不編碼寫法（C-4） | 本 Ticket 禁止任何網路請求與真實 API 呼叫；依 DD-SRC-7、CL-SRC-8、CL-SRC-14 留待 W-SRC-APIDOC 與 W-SRC-PROBE-2 核對 | Design Authority（若不被接受時）／W-SRC-APIDOC、W-SRC-PROBE-2 |
| GitHub 上 Issue #60 的即時遠端內文 | 禁止網路與 GitHub 呼叫；本次係依派工所附逐字內文（UTF-8 SHA-256 `af33eb63…63f8`，與 Run 7 §4 相符）審查 | Orchestrator |

Verdict: PASS
