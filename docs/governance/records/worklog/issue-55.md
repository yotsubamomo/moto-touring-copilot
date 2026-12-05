# Worklog — Issue #55（SRC-1）：氣象署 client（`src/moto_copilot/sources/cwa.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-1（GitHub Issue #55），SPEC-SRC v1 的第一張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 檔首與第 5 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 107 是本次派工；Bindings m9 的並行度 2，與 W-PLN-LIVE-PREP 並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-1**（憑證傳給 header、端點的決定、例外不輸出憑證，判定 3.1 第 1～3 項）、**H-4**（失敗時明確回報、不補值，判定 3.4 第 3 項）；依 SPEC-SRC §5.1 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `e253408` 的回報是 **BLOCKED**（部分；C-0）；DA 以 CL-SRC-1～CL-SRC-4（`d8a3fb7`）裁決後，R1 之前的 targeted correction K-1（`edba973`）完成，完整 pytest `12886 passed`：**DONE**（第 13 節）。R1（`audit/issue-55-c1-r1.md`，agy）**PASS**，0 blocking、0 non-blocking。**本 worklog 已結案（第 14 節）**；Ticket 的 completion 由 Orchestrator 判定 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `bc3f165`；工作期間 Orchestrator 與 E2-7 的 Executor 在同一 checkout 加了 record-only 的 commit（`0fce1cc`、`b7d65b1`、`1f6b91a`、`2da6b4f`），實作 commit `e253408` 的 parent 是 `2da6b4f`。本 worklog 的 BASE 是 `2da6b4f`。`git status --short`：W-PLN-LIVE-PREP 的未 commit 檔（`planner/llm/transport.py`、`experiments/e2/transport.py`、`experiments/pln_live/`、`tests/test_pln_live.py`、`tests/test_llm_transport_baseexception.py`）與未追蹤的 `docs/review/ui-delta-review-20261120.zip`，都不 stage |
| 受審 subject | 實作 commit `e253408`（第 11 節）＋ K-1 的修正 commit **`edba973`**（第 13 節）；受審的狀態是 `edba973`。本 worklog 的各次更新都在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v1 → Issue #55。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show e253408:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v1，`docs/governance/records/decisions/derivation-spec-src.md`（commit `e991642`；之後沒有變更） | `2e6b6a91cba3b83683779103c73744c1bfb976f1f2cb46b106036586ae586044` |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md` 的 D-3（氣象署授權碼由 acceptor 填入 `.env`，網路只到氣象署）、D-13（W-SRC-PROBE，南投縣）、D-14（變數名稱 `CWA_API_KEY`） | `ad42e6cbb33156623dd799aeb87db6bf243c8c4dbb2a68429b90e3cb91eb60e9` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.1、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #55：SPEC-SRC §5.0＋§5.1＋引用行 | Body UTF-8 SHA-256 `ad3091f352aab2f2c130baafc332fdd1d5c2a22f133c7f6aecffe8a6e0b3506b`（派工與 run record 事件 105 所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub；C-7），以 SPEC-SRC §5.0、§5.1 的原文工作 |

適用於 SRC-1 的契約內容：§4.1 的 DD-SRC-2（位置；不改 `sources/__init__.py` 與 `fuel.py`）、DD-SRC-3（產品程式不讀 `.env` 與環境變數；授權碼由呼叫者以參數交給 `CwaClient`）、DD-SRC-4（授權碼只放在 `Authorization` header）；§4.2 的介面全文；§5.0 的禁令、不得修改的位置與共通的充分證據要求；§5.1 的範圍、AC(1)～(6)、排除、H-1、H-4。D-14 的變數名稱 `CWA_API_KEY` 屬 SRC-2 的探測工具（DD-SRC-3）；依 §5.1 AC(5)，本模組不讀任何環境變數，所以程式中沒有這個名稱（第 8.3 節）。

**派工的追加限制**：只新增 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py` 與本 worklog；任何時候都沒有網路請求（連端點的確認也不做）；不讀 `.env`、不設定或印出任何金鑰；以假的授權碼字串掃描證明它不出現在訊息與 `repr`；突變的證據只寫到 `tmp_path` 或 scratchpad；並行時只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a10e5c9097a13f5b6`（`agent-a10e5c9097a13f5b6.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-1 (#55)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 90 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§5.1 列出的檔）：

- `src/moto_copilot/sources/cwa.py`（274 行）：`CwaClient`、`CwaResponse`、`CwaFailure`、常數 `CWA_HOST`、`ENDPOINT`、`TIMEOUT_S`、`MAX_RESPONSE_BYTES`、`FAILURE_REASONS`、`TAIPEI`、`DATASET_ID`；內部函式 `_request_url`、`_https_get`（預設 opener）、`_tls_context`、`_result`、`_now`。只匯入標準函式庫與 `moto_copilot.contracts.freeze_manifest`（`rule_b_sha256`、`parse_strict_json`）。
- `tests/test_sources_cwa.py`（880 行，40 個測試函式，collect 為 **169 個測試**）。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`sources/fuel.py`（DD-SRC-2：呼叫者以 `from moto_copilot.sources import cwa` 直接匯入模組）；`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/`（含 `e1_lite/`、`freeze/`、`e2/`）；其他既有測試與 fixture；`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除（§5.1）**：回應的解析（v2 的 SRC-4、SRC-5）；任何真實請求（W-SRC-PROBE）。也沒有做：SRC-2 的探測工具（`experiments/cwa_probe/`，#56）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 2.5、2.6、3.1、3.6、7 節；SPEC-SRC v1 全文（第 1～10 節）；`decision-20261127-acceptor-authorizations.md` 全文；`decision-20261117-high-risk-categories.md` 全文；run record 中事件 105、107 與 frontier 的列；worklog `issue-52.md`（格式）；原始碼（唯讀）：`routing/http_transport.py`（TLS 與不跟隨重新導向的做法）、`sources/__init__.py`、`sources/fuel.py` 的說明、`contracts/freeze_manifest.py` 的 `rule_b_sha256`、`parse_strict_json`、`code_fingerprint`；`tests/test_routing_transport.py`（替身的寫法）、`tests/conftest.py`、`pyproject.toml`。沒有讀 `DESIGN.md`（§5 的來源表已由 SPEC-SRC 第 1 節引用，介面由 §4.2 寫定）。
2. 撰寫 `cwa.py`（第 6、7 節）；以假的 opener 在記憶體中作一次冒煙執行（沒有網路）。
3. 撰寫 `tests/test_sources_cwa.py`；第一次執行有 4 處失敗，都是測試本身的問題（第 8.1 節）。
4. Self-verification（第 8 節）：新測試、46 個突變（在 scratchpad 的複本上）、AST 與執行期的替身、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作與測試）`e253408`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_sources_cwa.py`。`FAKE_KEY` 是合成的字串 `CWA-SYNTH0000-TEST-KEY0-FAKE00000001`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 端點是常數 `https://opendata.cwa.gov.tw/api/v1/rest/datastore/` | `test_ac1_the_endpoint_is_the_fixed_constant` | PASS |
| (1) | 請求的 URL 恰為端點＋`dataset_id`＋§4.2 的查詢參數（`format=JSON`，有值時才有 `locationName`、`elementName`，逗號連接） | `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query[5]`（逐字比較測試中另寫的期望 URL；`urlsplit` 與 `parse_qsl` 核對只有這些參數、沒有 fragment；中文以 UTF-8 百分比編碼；值中的 `/`、`&`、`=` 被編碼，不能另加參數） | PASS |
| (1) | 授權碼只在 `Authorization` header，不在 URL | `test_ac1_the_key_is_only_in_the_authorization_header`（opener 收到的 header 恰為 `{"Authorization": FAKE_KEY}`；URL 與解碼後的 URL 都沒有它）；`test_ac1_on_the_wire_the_key_is_only_in_the_authorization_line`（真實的 `http.client` 寫進記憶體 socket 的位元組：請求行是 `GET <路徑與查詢> HTTP/1.1`，header 恰為 `Host`、`Accept-Encoding`、`Authorization`，授權碼在全部位元組中恰出現一次；標準輸出與標準錯誤是空的） | PASS |
| (1) 補充 | 預設 opener 只連 `opendata.cwa.gov.tw`、443、TLS 驗證、逾時 30 秒、沒有 tunnel | `test_ac1_the_default_opener_connects_only_to_the_cwa_host_with_tls_verification`（替身的 `HTTPSConnection`：host、port、timeout、`context.verify_mode = CERT_REQUIRED`、`check_hostname = True`、沒有 `set_tunnel`、連線已關閉）；`test_ac1_the_default_opener_refuses_any_other_url[8]`（其他主機、`http`、其他埠、`@` 的 userinfo、相似的主機名、其他路徑、CR LF、None：ValueError，沒有建立連線）；`test_ac1_the_default_opener_closes_the_connection_when_the_request_fails` | PASS |
| (2) | `dataset_id` 不合語法時在送出之前拒絕 | `test_ac2_a_dataset_id_outside_the_grammar_is_refused_before_sending[19]`（小寫、位數不對、多一碼、空白、換行、`/../`、`?`、`#`、全形字母與數字、阿拉伯數字、底線）；`test_ac2_a_dataset_id_that_is_not_a_string_is_refused_before_sending[4]`；opener 的呼叫次數都是 0 | PASS |
| (2) | 查詢值含逗號或控制字元時在送出之前拒絕 | `test_ac2_a_query_value_with_a_comma_or_a_control_character_is_refused_before_sending[30]`（`location_names`、`element_names` × 逗號、空字串、CR、LF、Tab、NUL、DEL、C1 的 U+0085、零寬空白、方向控制、BOM、私用區、單獨的 surrogate）；`test_ac2_query_values_that_are_not_a_tuple_of_strings_are_refused_before_sending[12]`（字串、list、非字串元素、set）；`test_ac2_the_location_and_element_names_are_keyword_only`；opener 的呼叫次數都是 0 | PASS |
| (3) | 每一種 `CwaFailure` 的原因各有替身的案例；沒有重試（呼叫次數 1） | `test_ac3_each_failure_reason_with_one_call_and_no_retry[38]`：401、403 → `unauthorized`；404 → `not_found`；500、400、429、502、503、201、204 → `http_error`；301、302、303、307、308 → `redirected`；開啟時與讀取時的逾時（`TimeoutError`、`socket.timeout`）→ `timeout`；連線被拒、重設、DNS、TLS 憑證、遠端關閉、不完整的讀取、讀取的 OSError、其他例外 → `network`；超過 20 MB（一塊與多塊）→ `too_large`；空的、文字、HTML、不完整、NaN、`1e999`、重複的鍵、BOM、不是 UTF-8、UTF-16 → `not_json`。每一案：結果恰為該原因，`CwaFailure` 只有 `reason` 一欄，opener 呼叫 1 次，有回覆時 `close` 1 次，沒有輸出 | PASS |
| (3) | 原因是封閉列舉 | `test_ac3_the_failure_reasons_are_the_closed_list`（恰為 §4.2 的八個；上列案例涵蓋全部八個；其他字串 ValueError） | PASS |
| (3) | 重新導向到其他主機不跟隨 | `test_ac3_a_redirect_on_the_wire_to_another_host_is_not_followed`（真實的 `http.client`，302 與 `Location: https://elsewhere.invalid/x`：`redirected`，只有一條連線、一次請求）；`test_ac3_error_statuses_on_the_wire[4]`；`test_ac3_a_timeout_and_a_connection_error_through_the_default_opener` | PASS |
| (3) | 20 MB 的界線 | `test_ac3_exactly_the_limit_is_accepted_and_one_byte_more_is_too_large`（恰 20,000,000 位元組的 JSON 被接受；多 1 位元組是 `too_large`）；`test_ac3_the_read_stops_at_the_limit`（超過後不再讀） | PASS |
| (3) H-4 | 無法讀的回覆是 `network`，不補值；非 200 的 JSON 內容不被採用 | `test_ac3_a_reply_that_cannot_be_read_is_network[7]`（沒有 `status`、`None`、字串、`True`、浮點數、`read` 回傳字串或 None）；`test_ac3_h4_a_non_200_reply_with_a_json_body_is_still_a_failure_and_gives_no_data` | PASS |
| (4) | 例外與失敗的訊息、`repr` 不含授權碼與 URL（以假的授權碼掃描） | `assert_no_key_and_no_url` 掃描 `str`、`repr`、`format`、例外的 `args` 與完整 traceback、`CwaFailure.message`，找 `FAKE_KEY` 與 URL 的片段（主機名、`datastore`、`format=JSON`、`https://`、資料集代號），並斷言例外沒有 `__cause__`：用於 AC(1)～(3) 的每一個失敗與拒絕；`test_ac4_every_failure_and_every_refusal_shows_neither_the_key_nor_the_url`（38 種失敗、各種拒絕、八個原因的 `CwaFailure`）；`test_ac4_repr_and_str_of_the_client_hide_the_key`（`CwaClient(api_key=<hidden>)`；`vars()` 不可用）；`test_ac4_the_client_cannot_be_pickled_or_copied[3]`；`test_ac4_an_opener_error_that_holds_the_key_and_the_url_is_dropped`（opener 或 `read` 拋出含授權碼與 URL 的例外：結果是 `network`，例外不傳出）；`test_ac4_a_key_that_could_break_a_header_is_refused_and_not_echoed[8]`（空字串、空白、換行、Tab、NUL、非 ASCII、513 字元、含 CR LF 的 header 注入：ValueError，訊息不含該值）；`test_ac4_a_key_that_is_not_a_string_is_refused[3]`；`test_ac4_the_response_repr_holds_no_raw_body_or_key` | PASS |
| (5) | 模組不讀環境變數、不讀 `.env`、不寫檔（AST） | `test_ac5_ast_the_module_imports_only_the_allowed_modules`（匯入恰為 10 個：`__future__`、`http.client`、`re`、`ssl`、`unicodedata`、`collections.abc`、`dataclasses`、`datetime`、`urllib.parse`、`moto_copilot.contracts.freeze_manifest`）；`test_ac5_ast_no_environment_file_log_or_print_access`（沒有 `os`、`environ`、`getenv`、`open`、`Path`、`print`、`logging`、`sys`、`io`、`write*`、`dotenv`、`set_tunnel`、`urlopen` 等名稱或屬性；docstring 以外的字串常數沒有 `.env`、`environ`、`CWA_API_KEY`；**模組中全部 49 種呼叫逐一列為允許清單並比較相等**） | PASS |
| (5) | 同上（執行期的替身） | `test_ac5_runtime_no_environment_and_no_file_access`（在替身生效期間：`os.environ` 的每一種讀取、`os.getenv`、`os.open`、`os.stat`、`listdir`、`mkdir`、`remove` 等，`builtins.open`、`io.open`、`Path` 的讀寫與列出都會記錄並失敗；執行成功、每一種失敗、兩種拒絕，以及預設 opener 經真實 `http.client` 與記憶體 socket 的一次請求：紀錄是空的）；`test_ac5_the_spies_detect_access`（替身本身會抓到存取）；`test_ac5_environment_variables_change_neither_the_key_nor_the_host_nor_add_a_proxy`（`-I` 子程序，環境中設了 `HTTPS_PROXY` 等代理、`CWA_ENDPOINT` 等端點變數與另一個 `CWA_API_KEY` 值：連線仍只到 `opendata.cwa.gov.tw`、沒有 tunnel，header 是參數給的假授權碼；工作目錄沒有新檔） | PASS |
| (5) | 沒有端點參數 | `test_ac5_there_is_no_endpoint_parameter`（`CwaClient` 的參數恰為 `api_key`、keyword-only 的 `opener`；`fetch` 恰為 `dataset_id` 與 keyword-only、預設 `()` 的兩個名稱）；`test_ac5_the_module_has_no_switch_for_tls_redirects_or_proxies`（去掉 docstring 的程式碼沒有 `CERT_NONE`、`check_hostname = False`、`set_tunnel`、`urlopen`、`getheader`、`Location`、`retry`、`proxy` 等） | PASS |
| (6) | 成功時 `sha256` 是原始位元組的規則 B 雜湊，`fetched_at` 有 `+08:00` | `test_ac6_sha256_is_the_rule_b_hash_of_the_raw_bytes_and_fetched_at_is_plus_eight`（多塊、含 CR LF 與 UTF-8 的內容：`raw` 逐位元組相同；`sha256` 等於 `hashlib.sha256` 與 `rule_b_sha256`，**不等於** `rule_t_sha256`；`utcoffset() = 8 小時`，ISO 字串以 `+08:00` 結尾，時間在呼叫前後之間）；`test_ac6_fetched_at_comes_from_the_clock_after_the_reply_is_read`（時鐘在讀完回覆之後才讀）；`test_ac6_a_chunked_reply_on_the_wire_is_read_whole`（真實 `http.client` 的 chunked 回覆）；`test_ac6_the_response_and_the_failure_are_frozen` | PASS |
| §5.0 | 測試沒有網路 | autouse `no_network`（`socket.socket`、`create_connection`、`getaddrinfo` 一律失敗）；`test_no_network_guard_is_in_effect` | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `CwaClient(api_key, *, opener=None)` | 授權碼必須是 1～512 個可見的 ASCII 字元（D-55-7）；`opener` 預設為 `_https_get`。`repr` 是 `CwaClient(api_key=<hidden>)`；不能 pickle 或 copy |
| `CwaClient.fetch(dataset_id, *, location_names=(), element_names=())` | 檢查 → 組 URL → 呼叫 opener 一次 → `CwaResponse` 或 `CwaFailure`。不合格的輸入拋出 TypeError／ValueError（送出之前） |
| `CwaResponse(raw, fetched_at, dataset_id, sha256)` | frozen；`raw` 不出現在 `repr` |
| `CwaFailure(reason)`、`.message` | frozen；`reason` 必須是 `FAILURE_REASONS` 之一；`message` 是每個原因固定的文字 |
| `FAILURE_REASONS` | `unauthorized`、`not_found`、`http_error`、`timeout`、`network`、`too_large`、`not_json`、`redirected` |
| `CWA_HOST`、`ENDPOINT`、`TIMEOUT_S`（30.0）、`MAX_RESPONSE_BYTES`（20,000,000）、`TAIPEI`（固定的 +08:00）、`DATASET_ID` | 常數 |
| opener 的約定 | `opener(url, headers, timeout)`，`headers` 是只含 `Authorization` 的新 dict，`timeout` 是 `TIMEOUT_S`；回傳有 int 的 `status`、`read(amount) -> bytes`（結束時 `b""`）與可選的 `close()` 的物件。`fetch` 每次都呼叫 `close()` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-55-1 | **opener 的介面**如第 6 節；預設的 `_https_get` 以 `http.client.HTTPSConnection` 只連 `CWA_HOST`（不從 URL 取主機），並以正規式再核對 URL | §4.2 只寫 `opener=None`，沒有定義它的形狀；這是 HOW。與 `routing/http_transport.py` 相同，不用 `urllib.request`（它跟隨重新導向並從環境取代理） |
| D-55-2 | **任何 3xx 都是 `redirected`**，不論 `Location` 是否同一主機；不讀 `Location` | §4.2「不跟隨到其他主機的重新導向」與原因 `redirected`。完全不跟隨是較嚴格的讀法，同一主機的 3xx 也停止（fail closed） |
| D-55-3 | **20 MB 取 20,000,000 位元組**；恰好 20,000,000 被接受，多 1 位元組是 `too_large`，讀到超過就停止 | §4.2「回應上限 20 MB」。取 SI 的值（比 20 MiB 小），較嚴格。見 C-2 |
| D-55-4 | **逾時 30 秒是連線與每一次讀取各自的上限**（socket 的 timeout），不是整個請求的總時限 | 與 `routing/http_transport.py` 的 `TIMEOUT_S` 相同。總時限需要另外計時，§4.2 沒有要求。見 C-3 |
| D-55-5 | **「不是 JSON」以 `contracts.freeze_manifest.parse_strict_json` 判定**：不是 UTF-8、有 BOM、重複的鍵、NaN 或不有限的數都是 `not_json`；解析的結果不保留（解析是 v2） | 專案既有的嚴格 JSON（SRC-3 也用它）；不接受模糊的輸入。見 C-4 |
| D-55-6 | **200 以外沒有列出的狀態一律 `http_error`**，含 201、204 等其他 2xx | §4.2 的封閉列舉；只有 200 是成功（fail closed，H-4） |
| D-55-7 | **授權碼在建立 client 時檢查**：字串、1～512 個 U+0021～U+007E 的字元；訊息固定、不重複輸入 | 防止 CR LF 注入 header；`http.client` 對不合格的 header 值拋出的 ValueError 會在訊息中引用該值，事先檢查使這條路徑不會發生（AC(4)）。§4.2 沒有寫，屬 HOW 且只會更嚴格 |
| D-55-8 | **opener 或回覆的任何例外**（`TimeoutError` 除外）都成為 `network`，以回傳值而不是例外結束，例外的內容不保留 | AC(4)：例外的訊息可能含 URL 或 header；不傳出就不會外洩。代價：呼叫者自己的 opener 的程式錯誤也記為 `network`（C-5）。`BaseException`（如 KeyboardInterrupt）照常傳出 |
| D-55-9 | **查詢值的編碼**：UTF-8 百分比編碼（`urllib.parse.quote`，`safe=","`），連接用的逗號保持原樣；空白是 `%20`；`/`、`&`、`=`、`?`、`#` 都被編碼 | §4.2「以逗號連接」；值不能另加查詢參數（突變 H1-19） |
| D-55-10 | **控制字元**取 Unicode 一般類別 C 的全部（Cc、Cf、Cs、Co、Cn），比只有 Cc 嚴格；空字串也拒絕；`location_names`、`element_names` 必須是字串的 tuple（字串與 list 拒絕） | §4.2「值不得含逗號與控制字元」；字串本身也可迭代，拒絕可避免逐字拆開 |
| D-55-11 | **參數的順序**是 `format`、`locationName`、`elementName`；名稱只在有值時出現 | §4.2 的列舉順序 |
| D-55-12 | **`fetched_at`** 在讀完回覆並確認是 JSON 之後取得，`datetime.now(TAIPEI)`（固定的 +08:00 offset，不用時區資料庫）；沒有加時鐘參數（§4.2 的介面沒有），測試以 monkeypatch 模組的 `_now` | AC(6)；介面不超出 §4.2 |
| D-55-13 | **`CwaFailure` 只有 `reason` 一欄**（不保留 HTTP 狀態碼），另有固定文字的 `message` 屬性；`CwaResponse.raw` 不出現在 `repr` | §4.2 `CwaFailure(reason)`；「失敗的訊息不含授權碼、header 或完整 URL」；`repr` 不印出最多 20 MB 的內容 |
| D-55-14 | **`CwaClient` 用 `__slots__`**（授權碼存在 name-mangled 的 slot），`repr` 隱藏授權碼，`__reduce_ex__` 拒絕 pickle 與 copy | AC(4)；避免授權碼經序列化寫出 |
| D-55-15 | **送出的 header 只有 `Authorization`**（`http.client` 另加 `Host` 與 `Accept-Encoding: identity`）；沒有 User-Agent | DD-SRC-4；不送任何個人識別資訊（H-2 的判定 3.2 第 3 項的精神）。氣象署是否要求 User-Agent：NOT VERIFIED（C-4） |
| D-55-16 | **200 而內容表示失敗**（例如 `{"success": "false"}`）仍是 `CwaResponse` | 判讀內容是 v2 的解析（§5.1 排除）。見 C-1 |
| D-55-17 | **內部函式不公開**（`_request_url`、`_https_get`）；不修改 `sources/__init__.py` | DD-SRC-2；介面只有 §4.2 所列 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_sources_cwa.py`：**`169 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) 執行期的替身最初以 fixture 對整個測試生效，連 pytest 自己的 `os.stat` 與 traceback 也被擋下；改為只包住受測呼叫的 context manager，並加一個測試證明替身會抓到存取；(b) AST 的禁用名稱誤含 `compile`、`request`（`re.compile` 與連線的 `request` 屬性），改為禁用的內建呼叫另列，並把全部呼叫列成允許清單；(c) 期望的 URL 把 `/` 寫成不編碼，實作依 D-55-9 編碼它，改測試的期望；(d) 測試中切塊的運算子優先順序寫錯。實作沒有因此修改。
- **突變**（確認測試會抓到違反）：scratchpad 的腳本把 `src/moto_copilot/` 與本測試檔複製到 scratchpad（`…/scratchpad/src55/work/`），只在**複本**上逐一套用一項突變，以 `PYTHONPATH=<複本的 src>` 執行 `pytest -x -q tests/test_sources_cwa.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改**（並行的 Executor 不受影響）。核對：複本匯入的是複本的 `cwa.py`；未突變的複本 `169 passed`；結束時複本與主 checkout 的 `cwa.py` SHA-256 都是 `b7a4628d036f06af052248cc4693b1393e9d822e2f7840c1dffeedeb2cc9f57f`（等於 `e253408`）。
- 結果：**46 個突變全部被抓到**（H-1 23 個、H-4 23 個）。兩點說明：(1) H4-18 第一次的替換文字因跳脫字元成了語法錯誤（收集錯誤，不是有效的抓到），以不含反斜線的寫法重跑：被 `test_ac6_sha256…` 與 AST 的呼叫清單抓到；(2) H1-15（預設 opener 改由 URL 取主機）只被 AST 的呼叫清單抓到：因為 URL 已先以只允許 `opendata.cwa.gov.tw` 的正規式核對，行為上等價。另以不停在第一個失敗的方式重跑 H4-19：被 AST 與 `test_ac6_sha256…` 抓到。證據：`…/scratchpad/src55/mutation-results.json`（SHA-256 `6905978181e48ef3d579ec5815128f8a28f958d41dc9d6961859c019cd1691f6`）、`recheck-results.txt`、`recheck-h4-18.txt`；腳本 `mutate.py`（`f1f70809acece3cccce26638e7fbc0a17d109699454210c58f469494aa593e69`）。這些檔不進 git。

| # | 突變（H-1） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H1-01 | 授權碼也放進 URL | H4-01 | 401 記為 `http_error` |
| H1-02 | 授權碼改用其他 header 名稱 | H4-02 | 403 記為 `http_error` |
| H1-03 | 多送一個含授權碼的 header | H4-03 | 404 記為 `http_error` |
| H1-04 | 端點主機改變 | H4-04 | 3xx 的內容被當成回應 |
| H1-05 | 端點取自環境變數 | H4-05 | 任何 2xx 都接受 |
| H1-06 | 授權碼改取 `CWA_API_KEY` 環境變數 | H4-06 | 錯誤狀態的內容被當成資料 |
| H1-07 | `repr` 顯示授權碼 | H4-07 | 超過上限時截斷而不是失敗 |
| H1-08 | 可以 pickle 或 copy | H4-08 | 上限差一 |
| H1-09 | opener 的例外連同其文字傳出 | H4-09 | 上限改為 20 MiB |
| H1-10 | 讀取的例外傳出 | H4-10 | 不檢查 JSON |
| H1-11 | 不檢查授權碼的字元（允許 CR LF） | H4-11 | 寬鬆的 JSON（接受 BOM、NaN、重複的鍵） |
| H1-12 | 授權碼的錯誤訊息重複該值 | H4-12 | 開啟時的逾時記為 `network` |
| H1-13 | 關閉 TLS 驗證 | H4-13 | 讀取時的逾時記為 `network` |
| H1-14 | 預設 opener 接受任何主機的 URL | H4-14 | 連線錯誤記為 `timeout` |
| H1-15 | 預設 opener 由 URL 取主機 | H4-15 | 不檢查 `status` 的型別 |
| H1-16 | 放寬 `dataset_id` 的語法 | H4-16 | 不檢查讀到的型別 |
| H1-17 | 不拒絕查詢值中的逗號 | H4-17 | `raw` 只取第一塊 |
| H1-18 | 不拒絕查詢值中的控制字元 | H4-18 | 雜湊改用規則 T |
| H1-19 | 查詢值的 `/`、`&`、`=` 不編碼 | H4-19 | `fetched_at` 用 UTC |
| H1-20 | 印出 URL | H4-20 | `fetched_at` 沒有時區 |
| H1-21 | 開啟連線的除錯輸出 | H4-21 | 不檢查失敗原因 |
| H1-22 | 失敗後重試一次 | H4-22 | 不關閉回覆 |
| H1-23 | 完全不檢查查詢值 | H4-23 | 回應的 `dataset_id` 被換掉 |

### 8.2 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（實作 commit 的工作目錄）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`sources/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

`sources/` 屬 E2 的 EF-6，依 DD-SRC-2 在第二階段進入 E2 的凍結清單；本 Ticket 不處理。

### 8.3 AST：模組不讀環境變數、不讀檔

對 `git show e253408:src/moto_copilot/sources/cwa.py` 的 AST：匯入恰為 `__future__`、`collections.abc`、`dataclasses`、`datetime`、`http.client`、`moto_copilot.contracts.freeze_manifest`、`re`、`ssl`、`unicodedata`、`urllib.parse`；沒有 `os`、`environ`、`getenv`、`open`、`Path`、`pathlib`、`print`、`logging`、`sys`、`io`、`write*`、`dotenv`、`set_tunnel`、`urlopen` 等名稱；49 種呼叫與測試中的允許清單相等；docstring 以外的字串常數沒有 `.env`、`environ`、`CWA_API_KEY`。`freeze_manifest` 匯入了 `os`（`code_fingerprint` 等的檔案操作），本模組只用它的 `rule_b_sha256` 與 `parse_strict_json`，兩者都不讀環境或檔案；執行期的替身（AC(5)）涵蓋了這兩個函式的實際呼叫。

### 8.4 主 checkout 的 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 03:14:39 開始、03:24:13 結束（+08:00），當時 HEAD 是 `e253408`。工作目錄中另有 W-PLN-LIVE-PREP 未 commit 的檔（`planner/llm/transport.py`、`experiments/e2/transport.py`、`experiments/pln_live/`、`tests/test_pln_live.py`、`tests/test_llm_transport_baseexception.py`），它們也在這次執行中；它們的測試都通過。
- 結果：**`1 failed, 12885 passed in 572.26s (0:09:32)`**，exit 1。輸出檔 `…/scratchpad/src55/full-pytest.txt`（SHA-256 `943705ac66396024df54a46debc19fe84222d293609e1a149a19bd0207302189`，不進 git）。
- 失敗的測試：`tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module`（第 1385 行 `assert {p.name for p in SOURCES_DIR.glob("*.py")} == {"__init__.py", "fuel.py"}`；多出的是 `cwa.py`）。這是 SPEC-VAL VAL-2 的既有測試，寫定時 `sources/` 只有 fuel 模組；它的前四個斷言（`__init__.py` 只匯入 `fuel`、沒有 I/O）仍成立，只有「目錄中恰有兩個檔」與 DD-SRC-2 衝突。**沒有修改它**（§5.0：只能新增或修改第 5.1 節列出的檔），見 C-0。
- 沒有新增 xfail／skip；既有測試沒有修改。
- 執行方式：以前景指令啟動，180 秒後 harness 自動轉為背景（C-8）。

### 8.5 範圍

- `git diff --name-only 2da6b4f e253408`：只有 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`，都是 §5.1 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（`sources/__init__.py`、`sources/fuel.py`、`planner/`、`validator/`、`routes/`、`routing/`、`app/`、`experiments/`、`DESIGN.md`、`README.md`、`docs/`、`pyproject.toml`、`.gitignore`、`CLAUDE.md`、`AGENTS.md`、`.claude`）：本 Executor 沒有改動。`git diff --stat HEAD` 在這些位置只列出 W-PLN-LIVE-PREP 的兩個未 commit 檔（`planner/llm/transport.py`、`experiments/e2/transport.py`），不是本 Ticket 的，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。

### 8.6 H-1、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-1（憑證傳給 header、端點的決定、例外不輸出憑證）**
- diff 與新檔中沒有憑證值：測試只用合成的 `FAKE_KEY`（與子程序中另一個合成的 `CWA-OTHER-VALUE-FROM-THE-ENVIRONMENT`，只設在子程序的環境）。沒有讀 `.env`，沒有設定或印出任何真實的授權碼。
- 授權碼只在 `Authorization` header（AC(1) 的三層證明：opener 收到的參數、真實 `http.client` 寫出的位元組、URL）；不在 URL、失敗、例外、`repr`、標準輸出（AC(4)）；建立時拒絕可注入 header 的值；不能 pickle 或 copy（H1-01～H1-03、H1-07～H1-12、H1-20、H1-21）。
- 端點不可轉向：常數端點、沒有端點參數、不讀環境變數（AST、執行期替身、設了代理與端點變數的子程序）；預設 opener 只連 `CWA_HOST`、再核對 URL、不跟隨重新導向、不使用代理、TLS 一律驗證（H1-04～H1-06、H1-13～H1-16）。
- 付費呼叫：不涉及（氣象署開放資料不計費）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**；`git ls-files` 不含 `.env`、`*.key`。
- 未驗證：氣象署是否接受 header 形式的授權碼（DD-SRC-4 已記為 NOT VERIFIED，由 W-SRC-PROBE 的第一個請求核對）；真實回應的內容是否可能含授權碼（C-6）。

**H-4（失敗時明確回報、不補值）**
- 每一條失敗路徑都有測試，結果是八個原因之一的 `CwaFailure`，不是部分或預設的資料：狀態、逾時、連線、過大、不是 JSON、重新導向、無法讀的回覆（AC(3) 的 38＋7 個案例、H4-01～H4-23）。
- 過大的回應不截斷；非 200 的 JSON 內容不被採用；只保留原因，不保留部分內容。
- 本模組不產生 UNKNOWN 或 PASS 的判定；`CwaFailure` 如何成為規則 3 與暮光終的 UNKNOWN，屬 v2 的 SRC-4、SRC-5 與 W-VAL-R3。

### 8.7 用語、私有資料與外部活動

- 用語：模組與測試沒有降雨機率、警特報、`ETA_safe`、百分位數、Google Maps 或折返的陳述；回覆的內容是合成的 JSON，沒有寫成氣象署的資料或任何實驗結果。
- 合成資料：回覆內容是測試檔中的手寫 JSON 與空白位元組；地名只有公開的「南投縣」「埔里鎮」（作為查詢值的編碼案例）；沒有座標、GPX 或騎乘資料。主機名中的其他主機一律是保留的 `.invalid`。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；預設 opener 只在替身的 `HTTPSConnection` 或以記憶體 socket 取代 `connect` 的真實 `HTTPSConnection` 上執行；子程序同樣以替身取代 `HTTPSConnection`。沒有呼叫 GitHub。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-1、H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-3 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-0** | **BLOCKED：既有的 VAL-2 測試禁止 `sources/` 有新檔。** `tests/test_sources_fuel_val2.py` 第 1385 行斷言 `sources/*.py` 恰為 `{__init__.py, fuel.py}`；SPEC-SRC DD-SRC-2 要求在同一目錄新增 `cwa.py`（本 Ticket）與 `road_events.py`（SRC-3，#57 也會遇到同一失敗）。§5.0 只允許修改第 5.1 節列出的檔，所以本 Executor 不能改那個測試，§5.0 的「pytest 全數通過」因此無法滿足。問題：**是否允許（由哪一張 Ticket）把該斷言改為只核對 `__init__.py` 的匯入（前四個斷言已涵蓋 DD-VAL-2 的意圖），或改為允許 SPEC-SRC 列出的檔？** 實作本身不受影響 | **Design Authority**（boundary：修改 VAL-2 的既有測試） |
| C-1 | **200 而內容表示失敗**（例如氣象署的 `"success": "false"`）在本模組是 `CwaResponse`（D-55-16）；v2 的解析必須把它當成失敗或 UNKNOWN，不得當成資料 | **Design Authority**（v2 的 SRC-4、SRC-5 derivation；資訊） |
| C-2 | **20 MB 取 20,000,000 位元組**（D-55-3）；若意思是 20 MiB，只改一個常數 | Reviewer |
| C-3 | **30 秒是每一次 socket 操作的上限**，不是總時限（D-55-4）；緩慢但持續送資料的回應可能超過 30 秒總長 | Reviewer；必要時 Design Authority |
| C-4 | **嚴格的 JSON 判定**（D-55-5）：若氣象署的真實回應有 BOM 或重複的鍵，W-SRC-PROBE 會以 `not_json` 停止；依 §5.4 停止並 route 至 DA。header 形式的授權碼與不送 User-Agent 是否被接受：NOT VERIFIED（W-SRC-PROBE 的第一個請求核對） | **Design Authority**（W-SRC-PROBE 的結果）；資訊 |
| C-5 | **opener 的任何例外都是 `network`**（D-55-8）：保護授權碼，但呼叫者的 opener 的程式錯誤也被記為 `network` | Reviewer |
| C-6 | **回應的內容是否可能回顯授權碼**沒有證據（NOT VERIFIED）；本模組不檢查 `raw`。SRC-2 的 AC(1) 只要求授權碼不在標準輸出、摘要與原始檔名，原始回應檔的內容不在其列；建議 SRC-2 在寫出原始回應前掃描授權碼，或由 DA 決定是否需要 | **Design Authority**（SRC-2 的範圍） |
| C-7 | **Issue #55 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-SRC §5.0、§5.1 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-8 | **完整 pytest 被 harness 移到背景**：以前景指令啟動，執行 180 秒後 harness 自動轉為背景工作（Bash 工具的前景上限 10 分鐘）；結果由輸出檔與完成通知取得，不是另起的背景執行 | Orchestrator（資訊） |
| C-9 | **突變的兩點說明**（第 8.1 節）：H4-18 第一次無效、已重跑；H1-15 只被 AST 的呼叫清單抓到，行為等價 | Reviewer（資訊） |
| C-10 | **AST 的呼叫允許清單**會在重構時失敗（刻意如此：任何新的呼叫都要經審查） | Reviewer（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | SRC-2（#56，依賴本 Ticket 的 audit closure）、SRC-3（#57）、W-SRC-PROBE、v2 的 derivation 與 SRC-4～SRC-6 | Orchestrator；Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `e253408`；SHA-256 是 `git show e253408:<path> | sha256sum`，LF）：
  - `src/moto_copilot/sources/cwa.py`：`b7a4628d036f06af052248cc4693b1393e9d822e2f7840c1dffeedeb2cc9f57f`
  - `tests/test_sources_cwa.py`：`ddb2daa58cf571d016f58dc9ef574d4b965e3c52f98a1298b07c21e77d093afe`
- 新增：本 worklog `docs/governance/records/worklog/issue-55.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`e253408`（parent `2da6b4f`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、W-PLN-LIVE-PREP 或 E2-7 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有發出任何網路請求（包括端點的確認）；沒有 API 或 LLM 呼叫；沒有讀 `.env`；沒有設定或印出任何真實的授權碼。
- 沒有修改 `sources/__init__.py`、`fuel.py`、其他程式、既有測試、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/`。
- 沒有實作回應的解析（v2）與 SRC-2 的探測工具。
- 沒有修改或讀取 GitHub Issue #55；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Targeted correction K-1（R1 之前，cycle 1；CL-SRC-1～CL-SRC-4）

### 13.1 依據與範圍

- 派工：Orchestrator，run record 事件 112（HEAD `169900d`）。契約：SPEC-SRC 第 11 節 CL-SRC-1～CL-SRC-4（commit `d8a3fb7`；`derivation-spec-src.md` 在 `d8a3fb7` 的 SHA-256 `b278a6f237538bdd18377bb0334da865d793b6f5c95da8bbf2dcfea9fdf09624`），已讀全文。
- 範圍（CL-SRC-1 (3)）：只有 `tests/test_sources_fuel_val2.py` 第 1385 行那一個斷言，與本 worklog。`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py` 沒有變更（`git diff --quiet e253408 edba973 -- src tests/test_sources_cwa.py`）。

### 13.2 修正

`tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module` 的最後一行
`assert {p.name for p in SOURCES_DIR.glob("*.py")} == {"__init__.py", "fuel.py"}` 改為 CL-SRC-1 (2) 的兩個斷言：

- `assert {"__init__.py", "fuel.py"} <= {p.name for p in SOURCES_DIR.glob("*.py")}`（檔案集合包含兩者）
- `assert {p.name for p in SOURCES_DIR.glob("*.py")} <= {"__init__.py", "fuel.py", "cwa.py", "road_events.py"}`（是 SPEC-SRC v1 模組的子集合）

前四個斷言（`__init__.py` 只匯入 `fuel`、沒有 I/O）原樣保留；檔案的其他部分沒有變更（`git diff --numstat 169900d edba973`：`2 1 tests/test_sources_fuel_val2.py`）。檔在 `edba973` 的 SHA-256 `a861987bb65f9faf4c3787d0d588860a79d5b7e6c244707cc4aa10897348bf65`（之前 `1f801acabd36a65d8c5e9c577ed8f192634cf5e060f8b349f10d8b65ee112323`），LF。

### 13.3 Self-verification

- **新斷言的突變檢查**（只在 scratchpad）：`…/scratchpad/src55/k1/check_k1.py`（SHA-256 `8c054cbb0d8e293e98a48c2125518764b917d0d027ec0d105f41967362fdf081`）匯入該測試模組，把 `SOURCES_DIR` 換成 scratchpad 中的替身目錄（`__init__.py` 是真實的那份，其他是空檔），直接呼叫該測試函式。8 個案例全部符合預期：`{__init__, fuel}`、加 `cwa`、加 `road_events`、四者全部 → 通過；多一個沒有列出的模組（`other.py`、`weather.py`）→ 失敗；缺 `fuel.py`（兩種）→ 失敗。真實目錄（`__init__.py`、`cwa.py`、`fuel.py`）通過，原來的斷言在真實目錄上不成立（說明為何需要修改）。結果 `…/k1/dirs/k1-results.json`（SHA-256 `940d4b2d221ebd65e6afb948dd08d0f2b53ba4d0e5051ffccfb659a483e11a48`），不進 git。主 checkout 的 `sources/` 沒有被改動。
- 該測試單獨執行：`1 passed`。
- **完整 pytest**（主 checkout、既有的 `.venv`，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`）：2026-11-28 03:29:30 開始、03:36:17 結束（+08:00），HEAD `edba973`，工作目錄只有未追蹤的 zip：**`12886 passed in 404.87s (0:06:44)`**，exit 0；輸出中沒有 failed、error、skipped、xfail（計數 0）。輸出檔 `…/scratchpad/src55/full-pytest-k1.txt`（SHA-256 `a355988d0f430ec702dbe8e4c462482790fe25b54b5a405fee48ab6192f8fc1f`）。以前景指令啟動，180 秒後 harness 轉為背景，等待其完成通知後取得結果（同 C-8）。
- FM-6：本修正只改 `tests/`，不在 FM-6 的範圍內；第 8.2 節的結果不變。私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。沒有網路、沒有讀 `.env` 或 `data/`。

### 13.4 Concerns 的現況

| # | 現況 |
| --- | --- |
| C-0 | **已解決**：CL-SRC-1 允許修改該斷言；K-1 依 (2) 修改，完整 pytest 全數通過。SRC-3 不需要再改它 |
| C-1 | **在契約內**（CL-SRC-2）：SRC-1 在傳輸層判定成功；內容表示失敗時的處理是 v2（SRC-4、SRC-5）的義務，SRC-2 另依 CL-SRC-2 處理 |
| C-4 | **由探測核對**（CL-SRC-3）：嚴格 JSON、header 的授權碼、不設 User-Agent 現在不改；W-SRC-PROBE 的第一個請求核對，不被接受時依第 5.4 節 route 至 DA，不得改成放在 URL |
| C-6 | **SRC-2 的義務**（CL-SRC-4）：寫出原始回應之前掃描授權碼（原樣與 URL 編碼），含有時以 `key_echoed` 停止 |
| C-2、C-3、C-5、C-9、C-10 | 不變，交 Reviewer |
| C-7、C-8 | 不變（資訊） |

### 13.5 Binding、commit

- 同一 agent（`a10e5c9097a13f5b6`）續接；自我觀測（第 2 節的方式，寫本節時）：{(`claude-opus-5-5`, `high`): 131 則}，只有一個元素。沒有派工 subagent。
- Commit（本機，不 push）：K-1 的測試修正 `edba973`（parent `169900d`，`git commit --only -- tests/test_sources_fuel_val2.py`）；本 worklog 的更新是之後的 record-only commit（hash 由 return 記錄）。沒有 stage zip 或其他檔。

## 14. 結案（P8）

依 Orchestrator 的 P8 要求（R1 PASS 之後；record-only）。本節只記錄已發生的結果，不改變第 1～13 節。

### 14.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Round | R1，cycle 1（Ticket independent audit；不是 SIA） |
| Reviewer | `primary_reviewer`：agy，`gemini-4-neon-medium`（Bindings m8／m9 的 preferred）。session 層級的 binding 證據由派工者依 Bindings 第 3.3 節核對並記入 run record 事件 114（audit record 第 1 節、第 6 節記為待派工者核對；本 Executor 沒有核對它） |
| 紀錄 | `docs/governance/records/audit/issue-55-c1-r1.md`，commit `f3d14f9`，SHA-256 `85fafdbaec640ee6b5919d3f3ac97649f4ba975534dd02d1a1d5f2df0f045306`（`git show f3d14f9:<path> \| sha256sum`） |
| Verdict | **PASS** |
| Findings | blocking 0、non-blocking 0、routing signals 0 |
| H-1、H-4 | audit record 第 5 節：兩者都通過 |
| Audit 的 NOT VERIFIED | 完整 pytest（Reviewer 只執行 `test_sources_cwa.py` 與 `test_sources_fuel_val2.py`，`451 passed`；完整套件由派工者在 `935452f` 執行並記入 run record）；agy 的 session binding（派工者）；氣象署是否接受 header、嚴格 JSON、沒有 User-Agent，以及回應是否回顯授權碼（W-SRC-PROBE、SRC-2）；Issue #55 的遠端內文（Orchestrator） |

本 Executor 沒有寫、改或篩選 audit record；上表依它的原文轉記。

### 14.2 最終的受審 subject

**`edba973`**＝實作 commit `e253408`（`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`）＋ K-1 的修正 `edba973`（`tests/test_sources_fuel_val2.py` 第 1385 行，依 CL-SRC-1）。之後的 `7dee5b3`、`b5909d6` 與本節的 commit 只改本 worklog（record-only，Bindings 第 7 節）。Reviewer 在 detached HEAD `935452f` 審查；`edba973`..`935452f` 之間沒有 SRC-1 的程式或測試變更。

| 檔 | SHA-256（`git show edba973:<path> \| sha256sum`，LF） |
| --- | --- |
| `src/moto_copilot/sources/cwa.py` | `b7a4628d036f06af052248cc4693b1393e9d822e2f7840c1dffeedeb2cc9f57f`（等於 `e253408`） |
| `tests/test_sources_cwa.py` | `ddb2daa58cf571d016f58dc9ef574d4b965e3c52f98a1298b07c21e77d093afe`（等於 `e253408`） |
| `tests/test_sources_fuel_val2.py` | `a861987bb65f9faf4c3787d0d588860a79d5b7e6c244707cc4aa10897348bf65` |

### 14.3 Concerns 的最後狀態

| # | 最後狀態 | 依據 |
| --- | --- | --- |
| C-0 | **已解決**：K-1 依 CL-SRC-1 (2) 修改該斷言；完整 pytest `12886 passed`；R1 確認只改了那一行 | CL-SRC-1；R1 第 2.2 節 (7) |
| C-1 | **在契約內**；轉為 v2 的 tracked item TI-55-1 | CL-SRC-2 |
| C-2 | **在契約內**（20,000,000 位元組） | R1 第 3 節 |
| C-3 | **在契約內**（每一次 socket 操作 30 秒） | R1 第 3 節 |
| C-4 | **由探測核對**；轉為 tracked item TI-55-2 | CL-SRC-3 |
| C-5 | **在契約內**（opener 的例外是 `network`） | R1 第 3 節 |
| C-6 | **SRC-2 的義務**；轉為 tracked item TI-55-3 | CL-SRC-4 |
| C-7 | **資訊**：Issue #55 的遠端內文沒有讀回；R1 也記為 NOT VERIFIED，required authority = Orchestrator | R1 第 6 節 |
| C-8 | **資訊**：兩次完整 pytest 都由 harness 在 180 秒後轉到背景，結果以完成通知與輸出檔取得 | 第 8.4、13.3 節 |
| C-9 | **在契約內**（資訊；H1-15 行為等價，H4-18 已重跑） | R1 第 3 節 |
| C-10 | **在契約內**（資訊；刻意的回歸防護） | R1 第 3 節 |

### 14.4 交接的 tracked items

| ID | 內容 | 對象 | 依據 |
| --- | --- | --- | --- |
| TI-55-1 | v2 的解析（SRC-4 預報、SRC-5 暮光終）必須把 `CwaResponse` 中頂層 `success` 不是 `"true"` 的回應當成失敗，回報對應的 UNKNOWN（NFR4），不得當成資料。SRC-2 的探測工具在摘要中只記這個值，並停止之後的請求 | v2 的 derivation、SRC-4、SRC-5；SRC-2（#56） | CL-SRC-2 |
| TI-55-2 | W-SRC-PROBE 的第一個請求核對：氣象署是否接受 `Authorization` header 的授權碼、回應是否通過嚴格 JSON（有沒有 BOM 或重複的鍵）、不設 User-Agent 的請求是否被接受。不被接受時停止並依第 5.4 節 route 至 DA；不得改成把授權碼放在 URL | W-SRC-PROBE；Design Authority | CL-SRC-3、DD-SRC-4 |
| TI-55-3 | SRC-2 在寫出每一個原始回應之前，掃描位元組是否含授權碼（原樣與 URL 編碼後的形式）；含有時不寫出、不送之後的請求，以固定訊息 `key_echoed` 停止；SRC-2 的 AC(1) 以回顯假授權碼的合成回應證明 | SRC-2（#56） | CL-SRC-4 |

另：`sources/` 新增模組時，由新增它的 Ticket 把它加入 `test_sources_fuel_val2.py` 的允許集合（CL-SRC-1 (2)）；SRC-3 的 `road_events.py` 已在集合內。`sources/` 屬 E2 的 EF-6，依 DD-SRC-2 在第二階段進入 E2 的凍結清單。

### 14.5 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

- 對氣象署的任何真實請求：NOT RUN（W-SRC-PROBE，依賴 SRC-2 的 audit closure）。
- 回應的解析與快照（SRC-4～SRC-6）：v2 尚未 derive。
- AB-5 的 PASS：需要 W-VAL-R3、W-CON-WX（SPEC-SRC 第 7 節）。

### 14.6 Binding 與紀錄

- 同一 agent（`a10e5c9097a13f5b6`）續接，只修改本 worklog；自我觀測（寫本節時）{(`claude-opus-5-5`, `high`): 138 則}，只有一個元素；沒有派工 subagent，沒有網路，沒有讀 `.env` 或 `data/`。
- 本節的 commit 以 `git commit --only -- docs/governance/records/worklog/issue-55.md`；hash 由 return 記錄。
