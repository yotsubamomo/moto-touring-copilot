# Independent Audit Record — Issue #55（SPEC-SRC v1 SRC-1，CWA Client）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v1（`docs/governance/records/decisions/derivation-spec-src.md` §1–§4、§4.2、§5.0、§5.1、§6、§11 CL-SRC-1～CL-SRC-4，commit `d8a3fb7`）→ GitHub Issue #55（body UTF-8 SHA-256 `ad3091f352aab2f2c130baafc332fdd1d5c2a22f133c7f6aecffe8a6e0b3506b`，對照 Run 7 §4）；acceptor 決定 D-3、D-13、D-14（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`） |
| 受審 Subject | Detached HEAD `935452f`（BASE `bc3f165`）；受審 commits：`e253408`（新增 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`）＋ R1 前修正 `edba973`（修改 `tests/test_sources_fuel_val2.py` 第 1385 行單一斷言，依 CL-SRC-1）。Worklog commits `7dee5b3`、`b5909d6` 僅動 `docs/governance/records/worklog/issue-55.md`。交錯之 W-PLN-LIVE-PREP（`c0baf9d`、`a417145`）、DA 裁決（`d8a3fb7`）與 run-record commits 不屬本次受審 subject |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 高風險類別 | **H-1**（憑證傳給 header、端點固定、例外不輸出憑證，判定 3.1 第 1～3 項）、**H-4**（失敗時明確回報、不補值，判定 3.4 第 3 項）；依 `decision-20261117-high-risk-categories.md` §5 核對 |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30（Bindings m8 生效）、105、107、109、111、112、114（本次派工） |
| 日期 | 2026-11-28（+08:00） |

## 1. Assurance（Independence 與 Model Diversity）

- **(a) Context Independence（治理 §2.3 四項 properties）**
  1. **Independent context**：本次為全新 agy 對話（以 `--new-project` 啟動），未延續先前對話或 Executor context；派工 pack 僅提供契約、subject SHA、worklog 路徑與核對項目，未夾帶結論。
  2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30 生效）與 m9，agy 為 preferred `primary_reviewer`。本次派工之 session-level binding 證據（`init` 事件、`--log-file` model override、LLM Monitor 例外計數與存取掃描）由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 Run 7 事件 114；本 Reviewer 記為 **NOT VERIFIED（待派工者核對）**。
  3. **Autonomous access**：本 Reviewer 於專用 git worktree（`ag55r1`，無 `data/`、無 `.env`）中獨立讀取原始碼、diff、git 歷史與測試，並自行執行目標測試與突變檢查（突變複本與 pytest `--basetemp` 皆置於 agy 自身 scratch 目錄，不修改 worktree 追蹤檔）。
  4. **Self-written record**：本檔 `docs/governance/records/audit/issue-55-c1-r1.md` 由本 Reviewer 親自寫出，為本次於 worktree 中唯一新增的檔案。
- **(b) Model Diversity**
  - **Executor**：`claude-opus-5-5`／`high`（`gov-executor`，agentId `a10e5c9097a13f5b6`，依 Run 7 事件 114 派工者 binding 核對紀錄為單一值）。
  - **Primary Reviewer**：agy `Gemini 4 Neon (Medium)`（model id `gemini-4-neon-medium`，effort 由 model id 指定為 Medium；session-level binding 證據待派工者於 Run 7 事件 114 補記）。
  - 兩者為不同模型家族（Claude Opus 5.5 vs. Gemini 4 Neon Medium）；惟在派工者完成本次 agy session binding 核對前，本 record 不先行宣稱已驗證之 model diversity（pending dispatcher binding verification）。

## 2. 審查範圍與執行之核對項目

### 2.1 指令與測試執行摘要

所有指令皆於本 worktree 內以 PATH 上之 `.venv\Scripts\python.exe`（Python 3.11.2）前景執行，無任何網路連線，未存取 `data/`、`.env` 或 worktree 以外之 repo 路徑，未執行 `experiments/` 下任何腳本。依派工 tool-use 指示，pytest 一律使用 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，且**不執行完整測試套件**（見第 6 節 NOT VERIFIED）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| Git 歷史與受審 commits | `git log --oneline bc3f165..935452f`、`git show --stat e253408 edba973`、`git show edba973`、`git show --name-only --oneline 7dee5b3 b5909d6` | `e253408` 僅新增 `src/moto_copilot/sources/cwa.py`（274 行）與 `tests/test_sources_cwa.py`（880 行）；`edba973` 僅修改 `tests/test_sources_fuel_val2.py` 第 1385 行（`2 insertions(+), 1 deletion(-)`）；`7dee5b3`、`b5909d6` 僅動 `worklog/issue-55.md` |
| 不得修改檔案核對 | `git diff bc3f165..935452f -- src/moto_copilot/sources/__init__.py src/moto_copilot/sources/fuel.py`、`git diff --stat e253408..edba973 -- src/moto_copilot/sources/cwa.py tests/test_sources_cwa.py` | 皆為空輸出（0 變更） |
| 私有資料與金鑰閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key' \| Measure-Object).Count` | **`0`** |
| 目標測試（-q） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_tmp1 tests/test_sources_cwa.py tests/test_sources_fuel_val2.py` | **`451 passed in 2.92s`**（`test_sources_cwa.py` 169 + `test_sources_fuel_val2.py` 282） |
| 目標測試（-rxX） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_tmp2 tests/test_sources_cwa.py tests/test_sources_fuel_val2.py` | **`451 passed in 2.61s`**，0 skipped、0 xfail、0 xpass |
| xfail／skip 標記掃描 | Python regex `\b(xfail\|skip\|skipif)\b` 掃描 `tests/test_sources_cwa.py` 與 `tests/test_sources_fuel_val2.py` | 兩檔皆為 `[]`（0 命中） |
| FM-6 凍結指紋核對 | `$env:PYTHONPATH="src"; python -c "... code_fingerprint(root) == fm['code']['files']; manifest_violations(fm); rule_t_file_sha256(fm_path)"` | 16 個檔完全相符（`True`）、`manifest_violations == []`、`FM-20261120-01.json` SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |

### 2.2 逐項契約核對（項目 (1)–(8) 與 H-1／H-4 最低核對）

| 項目 | 契約條款 | 原始碼／測試證據 | 判定 |
| --- | --- | --- | --- |
| **(1) URL 與授權碼位置** | §4.2、§5.1 AC(1)、DD-SRC-4、H-1 | `cwa.py:62-63` 定義常數 `CWA_HOST = "opendata.cwa.gov.tw"` 與 `ENDPOINT = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/"`；`_request_url`（`cwa.py:141-151`）固定組合 `ENDPOINT + dataset_id + "?" + "&".join(query)`，查詢參數僅 `format=JSON` 與非空時之 `locationName`、`elementName`（逗號連接，UTF-8 percent-encoded，`safe=","`）；`fetch`（`cwa.py:223`）將 `api_key` 僅置於 `headers = {"Authorization": self.__api_key}`；`_tls_context`（`cwa.py:154-160`）採 `PROTOCOL_TLS_CLIENT`、`CERT_REQUIRED`、`check_hostname = True`、`load_default_certs(SERVER_AUTH)`，與 `routing/http_transport.py:76-82` 一致；`_https_get`（`cwa.py:178-193`）以 `_URL` 再次核對並直接連線 `CWA_HOST`（port 443）、無 `set_tunnel`。`test_sources_cwa.py:243-335` 含 FakeOpener、scripted `HTTPSConnection` 與記憶體 wire 層驗證 | **PASS** |
| **(2) 送出前拒絕不合法輸入** | §4.2、§5.1 AC(2) | `DATASET_ID = re.compile(r"[A-Z]-[A-Z][0-9]{4}-[0-9]{3}")`（`cwa.py:82`，ASCII 字元類，於 `_check_dataset_id` 以 `fullmatch` 檢核，非字串拋 `TypeError`、不符拋 `ValueError`）；`_check_names`（`cwa.py:126-138`）要求字串 tuple，拒絕空字串、含 `,`、或任一 Unicode `C*` 控制字元；`_request_url` 於呼叫 `self._opener` 之前執行（`cwa.py:222`）。`test_sources_cwa.py:339-391` 驗證所有非法輸入皆在 `opener.calls == []` 時拒絕 | **PASS** |
| **(3) 全部 `CwaFailure` 原因與不重試** | §4.2、§5.1 AC(3)、H-4 | `FAILURE_REASONS`（`cwa.py:68-69`）恰為 8 個封閉值（`unauthorized`, `not_found`, `http_error`, `timeout`, `network`, `too_large`, `not_json`, `redirected`），`CwaFailure.__post_init__` 拒絕列舉外字串；`fetch`（`cwa.py:224-242`）呼叫 `self._opener` 恰一次且無重試迴圈；`_result`（`cwa.py:245-274`）映射 401/403→`unauthorized`、404→`not_found`、3xx→`redirected`（不跟隨任何重新導向）、其他非 200→`http_error`、逾時→`timeout`、連線／讀取錯誤與無效回覆→`network`、超過 `MAX_RESPONSE_BYTES`（20,000,000 bytes）立即中止讀取回 `too_large`、`parse_strict_json`（含非 UTF-8、BOM、重複鍵、NaN/Infinity、過深巢狀 `RecursionError` 轉 `ValueError`）失敗回 `not_json`。`test_sources_cwa.py:395-524` 涵蓋全部 8 原因（含 401、403、404、500、逾時、連線錯誤、>20 MB、非 JSON、wire 層 302 導向 `elsewhere.invalid`）並斷言呼叫次數為 1、不補值 | **PASS** |
| **(4) 例外與失敗訊息／`repr` 不含金鑰與 URL** | §4.2、§5.1 AC(4)、H-1 | `_FAILURE_MESSAGES`（`cwa.py:70-79`）皆為固定文字，不含金鑰、header、URL 或 `dataset_id`；`CwaFailure` 僅保留 `reason`；`CwaResponse.raw` 標 `repr=False`；`CwaClient` 以 `__slots__` 與 name-mangled `__api_key` 存放金鑰、`__repr__` 回傳 `"CwaClient(api_key=<hidden>)"`、`__reduce_ex__` 禁止 pickle／copy、`__init__` 以固定訊息拒絕非法金鑰；所有 `opener`／讀取例外皆於 `fetch` 被吸收轉為 `CwaFailure` 不外傳。`test_sources_cwa.py:222-239, 528-594` 以合成 `FAKE_KEY` 與 `URL_PARTS` 掃描全部失敗、拒絕、`repr`、`str`、`args` 與 traceback | **PASS** |
| **(5) 不讀環境變數／`.env`、不寫檔、無端點參數** | §4.2、§5.1 AC(5)、DD-SRC-3、H-1 | `cwa.py` 匯入僅 10 個（標準函式庫＋`contracts.freeze_manifest` 之 `parse_strict_json`、`rule_b_sha256`），無 `os`、`io`、`pathlib`、`open`、`logging`、`print`、`urllib.request`、`dotenv`；`CwaClient` 與 `fetch` 簽章無端點／URL 參數。`test_sources_cwa.py:598-818` 提供 AST 匯入／禁用名稱／全 49 種呼叫白名單檢查、執行期 `spying()` 替身（涵蓋成功、失敗、拒絕與預設 opener wire 路徑）以及 `-I` 子程序注入 `HTTPS_PROXY`／`CWA_ENDPOINT`／`CWA_API_KEY` 環境變數驗證 | **PASS** |
| **(6) `sha256`（規則 B）與 `fetched_at`（+08:00）** | §4.2、§5.1 AC(6) | `TAIPEI = timezone(timedelta(hours=8))`（`cwa.py:81`）、`_now()` 回傳 `datetime.now(TAIPEI)`（`cwa.py:113-115`）；`_result`（`cwa.py:274`）以 `rule_b_sha256(raw)`（已核對 `freeze_manifest.py` 為原始位元組 `hashlib.sha256(bytes(data)).hexdigest()`）計算雜湊並於讀取驗證完成後取時間。`test_sources_cwa.py:822-876` 驗證 CR LF 原始位元組雜湊等於 `rule_b_sha256` 且不等於 `rule_t_sha256`、`+08:00` offset 與時鐘呼叫順序 | **PASS** |
| **(7) CL-SRC-1 對 `tests/test_sources_fuel_val2.py` 之單行修正** | §11 CL-SRC-1 (2)-(3) | `git show edba973` 確認僅將 `test_e9_ast_sources_package_imports_only_its_fuel_module` 第 1385 行 `== {"__init__.py", "fuel.py"}` 替換為 CL-SRC-1 (2) 指定之兩個集合斷言（含 `__init__.py`、`fuel.py`，且為 `{"__init__.py", "fuel.py", "cwa.py", "road_events.py"}` 之子集）；前四個斷言（`__init__.py` 僅匯入 `fuel`、無 I/O）原樣保留，該檔其餘部分零變更 | **PASS** |
| **(8) 檔案邊界、FM-6、無網路與用語規則** | §5.0、§5.1、DD-SRC-2 | 受審 commits 僅觸及 3 個允許檔（`cwa.py`、`test_sources_cwa.py`、`test_sources_fuel_val2.py` 單行）；`sources/__init__.py`、`sources/fuel.py` 與 FM-6 16 檔皆未變更；`test_sources_cwa.py:60-68` 以 autouse `no_network` 封鎖 `socket.socket`／`create_connection`／`getaddrinfo`；程式與測試無違反用語規則（未將 ≥70% 降雨規則稱為官方警特報、未將合成資料稱為真實資料） | **PASS** |

### 2.3 獨立突變驗證（於 agy scratch 暫存複本執行）

本 Reviewer 於 `<agy scratch>\audit_mut\work` 複製 `src/`、`tests/`、`pyproject.toml`（worktree 檔案完全未動），先確認基線 `169 passed in 1.00s`，再逐一植入 10 項針對 H-1／H-4／AC(1)–(6) 之突變並執行 `pytest -x -q tests/test_sources_cwa.py`，另以 4 組暫存目錄驗證 `test_e9_ast_sources_package_imports_only_its_fuel_module` 的 CL-SRC-1 檔案集合斷言：

| 突變 ID | 植入變更 | 結果 | 首次捕獲測試 |
| --- | --- | --- | --- |
| M1 | 將 `api_key` 附加進 URL 查詢字串 | **CAUGHT (`rc=1`)** | `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query` |
| M2 | `TimeoutError` 時重試一次 `self._opener` | **CAUGHT (`rc=1`)** | `test_ac3_each_failure_reason_with_one_call_and_no_retry[timeout-open]` |
| M3 | `network` 失敗訊息加入完整端點 URL | **CAUGHT (`rc=1`)** | `test_ac3_each_failure_reason_with_one_call_and_no_retry[refused]` |
| M4 | 在 `CwaClient.__init__` 匯入 `os` 並讀 `os.getenv("CWA_API_KEY")` | **CAUGHT (`rc=1`)** | `test_ac5_ast_the_module_imports_only_the_allowed_modules` |
| M5 | 接受 302 重新導向當作 200 | **CAUGHT (`rc=1`)** | `test_ac3_each_failure_reason_with_one_call_and_no_retry[302]` |
| M6 | 關閉 TLS 憑證與主機名驗證（`CERT_NONE`） | **CAUGHT (`rc=1`)** | `test_ac1_the_default_opener_connects_only_to_the_cwa_host_with_tls_verification` |
| M7 | 以 `rule_t_sha256` 取代 `rule_b_sha256` | **CAUGHT (`rc=1`)** | `test_ac6_sha256_is_the_rule_b_hash_of_the_raw_bytes_and_fetched_at_is_plus_eight` |
| M8 | 將 `TAIPEI` 改為 `timezone.utc` | **CAUGHT (`rc=1`)** | `test_ac5_ast_no_environment_file_log_or_print_access`（另 AC(6) 亦檢查 `+08:00`） |
| M9 | 放寬查詢值含逗號之拒絕條件 | **CAUGHT (`rc=1`)** | `test_ac2_a_query_value_with_a_comma_or_a_control_character_is_refused_before_sending` |
| M10 | `CwaClient.__repr__` 輸出 `self.__api_key` | **CAUGHT (`rc=1`)** | `test_ac4_repr_and_str_of_the_client_hide_the_key` |
| K1-1～4 | CL-SRC-1 檔案集合核對（`{__init__, fuel, cwa}`、`+road_events.py`、`+other.py`、缺 `fuel.py`） | **4/4 符合預期** | 前兩組 `PASS`；多出未列模組 `other.py` 與缺少 `fuel.py` 皆 `FAIL(AssertionError)` |

## 3. Executor Concerns 判定（Worklog `issue-55.md` §10）

（C-0、C-1、C-4、C-6 已於 R1 前由 DA 以 CL-SRC-1～CL-SRC-4 裁決；以下判定交由 Reviewer 之 C-2、C-3、C-5、C-9、C-10。）

| Concern | 判定 | 理由 |
| --- | --- | --- |
| **C-2**（20 MB 取 SI 20,000,000 bytes 而非 20 MiB） | **Within contract** | SPEC-SRC §4.2 規定「回應上限 20 MB」，未指定二進位 MiB；採十進位 SI 20,000,000 bytes 為較嚴格（fail closed）之實作選擇，且邊界值已精確測試。無需 DA 裁決。 |
| **C-3**（30 秒為單次 socket 操作逾時，非整個請求總時限） | **Within contract** | SPEC-SRC §4.2 明確寫明「逾時 30 秒」並參照 `routing/http_transport.py` 的做法（該檔第 46 行 `TIMEOUT_S = 30.0 # seconds, for connecting and for each read`）；契約未要求額外總時限計時器。無缺陷，亦非 DA routing signal。 |
| **C-5**（opener 與回覆讀取之所有 `Exception`（除 `TimeoutError`）皆轉為 `CwaFailure("network")`） | **Within contract** | §4.2 定義封閉 8 類失敗原因，且 AC(4) 要求例外訊息不得外洩金鑰或 URL；吸收 `Exception` 並回傳 `CwaFailure("network")`（同時保留 `BaseException` 如 `KeyboardInterrupt` 上拋）符合 fail-closed 與不外洩原則。 |
| **C-9**（Executor 自測突變之兩點備註：H4-18 重跑、H1-15 僅由 AST 白名單捕獲） | **Within contract**（資訊） | 獨立檢視 `_https_get`（`cwa.py:183-186`）確認 URL 已先以硬編碼 `opendata.cwa.gov.tw` 之 `_URL` 核對，且連線直接傳入 `CWA_HOST` 形成雙重防護；AST 呼叫白名單可捕獲額外解析主機的呼叫。 |
| **C-10**（AST 呼叫白名單 `EXPECTED_CALLS` 於日後重構時會失敗） | **Within contract**（資訊） | 此為針對 H-1／AC(5) 刻意設計的嚴格回歸防護，使模組新增任何呼叫皆須經顯式檢視，不構成缺陷。 |

## 4. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

## 5. H-1 與 H-4 最低核對結論（`decision-20261117-high-risk-categories.md` §5）

- **H-1**：diff 與新檔不含真實憑證值（僅合成 `FAKE_KEY`）；授權碼僅進 `Authorization` header，不出現在 URL、失敗訊息、例外、`repr` 或 stdout；常數端點且無環境變數／設定覆寫，TLS 強制驗證且不跟隨重新導向、不使用代理；不涉及付費呼叫；`git ls-files` 不含 `.env` 或 `*.key`（計數 0）。**通過。**
- **H-4**：每條失敗路徑（401、403、404、500、其他非 200、3xx 重新導向、逾時、連線／讀取錯誤、超過 20 MB、非嚴格 JSON、無效 reply 物件）皆有測試證明回傳封閉列舉之 `CwaFailure`，不截斷、不補值、不將非 200 JSON 當作成功資料；單次請求不重試。**通過。**

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required Authority |
| --- | --- | --- |
| 完整測試套件（`python -m pytest -q`） | 依派工 tool-use 指示，先前 agy session 在 sandbox 執行完整 pytest 曾停滯，故本次僅於前景執行目標測試檔（`tests/test_sources_cwa.py` 與 `tests/test_sources_fuel_val2.py`，共 451 passed）；完整套件結果（`12886 passed`）由派工者另行於 Run 7 事件 114 提供 | Orchestrator／派工者 |
| 本次 agy R1 派工之 session-level binding 證據（Bindings §3.3 (3)） | 依 Bindings §3.3 (3) 與派工指示，須由派工者於本 session 結束後核對 stream-json `init` 事件、`--log-file` 與存取紀錄並寫入 Run 7 事件 114 | Orchestrator／派工者 |
| 氣象署正式伺服器是否接受 `Authorization` header、嚴格 JSON（無 BOM／重複鍵）與無自訂 `User-Agent`，以及真實回應是否可能回顯授權碼 | 本 Ticket 禁止任何網路請求與真實 API 呼叫；依 DD-SRC-4、CL-SRC-3、CL-SRC-4 留待 W-SRC-PROBE（與 SRC-2）核對 | Design Authority（若探測不符時依 §5.4）／acceptor（D-3、D-13、D-14） |
| GitHub 上 Issue #55 的即時遠端內文 | 禁止網路與 GitHub 呼叫；本次係依派工所附逐字內文（UTF-8 SHA-256 `ad3091f3…506b`，與 Run 7 §4 相符）審查 | Orchestrator |

Verdict: PASS
