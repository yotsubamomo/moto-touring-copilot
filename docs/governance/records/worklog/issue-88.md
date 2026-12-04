# Worklog — Issue #88（CONF-7）：新路線的請求（可放掉，R-3）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-7（GitHub Issue #88），SPEC-CONF v1 的第七張 Ticket（§6.7，可放掉，R-3），cycle 1 |
| Lane | Formal（`derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| 高風險類別 | **H-2**、**H-4**（§6.7；第 0 節） |
| 狀態 | **BLOCKED（部分完成）**，required authority = **Design Authority**（第 9 節 C-1）。`routing/http_transport.py` 的節流與 User-Agent（DD-CONF-17 (1)、(2)；AC(1)、(2)，AC(6)、(7) 的對應部分）已完成並驗證；`product/resolver.py`、`product/backend.py` 的部分（DD-CONF-17 (3)～(5)；AC(3)、(4)、(5)）沒有開始：它們必須修改 §6.7 檔表以外的既有測試 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `8cb01ed30fbccd682cfd63c68198fcf96ecb5ba0`（Ticket 的基線） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 不涉及 | 沒有讀取憑證或環境變數的程式；端點的決定方式不變（`_target` 照舊；沒有新的端點來源）；路線服務不計費 |
| H-2 私有騎乘資料與位置 | **涉及**（§6.7 指定；判定 3.2 第 3 項） | 修改對外請求的 header 與 User-Agent；User-Agent 不含個人姓名、email、金鑰、檔案路徑或座標（AC(2)）。請求本文不變（照 client 給的位元組送出） |
| H-3 實驗與宣稱的誠信 | 不涉及 | 沒有實驗結果或宣稱的陳述；本 worklog 的 NOT RUN／NOT VERIFIED 照實寫 |
| H-4 決策關卡的 fail-closed 語義 | §6.7 指定（判定 3.4 第 4 項：快照的重用）；**本次 diff 沒有碰到** | 快照的重用在 resolver 的 live 模式（DD-CONF-17 (3)），屬被阻擋的部分（第 9 節 C-1）；`http_transport.py` 的失敗路徑照舊：失敗 → `TransportError`（不重試），節流不改變它 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1 → Issue #88（§6.0、§6.7）→ DD-CONF-17、DD-CONF-9、DD-CONF-7、DD-CONF-14；CL-CONF-1～15（clarifications 優先於上文）；D-44、D-49（Q-CONF-2 (A)）；`decision-20261128-doc-lic2-qda.md` 第 2 項。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`derivation-spec-conf.md`（§4 第 3、4 項，§5，§6.0，§6.7，§10，§12，§16～§22） | `cb7ebc78ddf90e3d212e03d322af4e1a5fa2ecc38f85645379e5513e04952178`（`9744942`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Acceptor 的授權 | `decision-20261127-acceptor-authorizations.md`（D-44、D-49） | `87d71609b967d72b014cbbf2de370507d723a533369e609834a2e61ea457307a`（`97f437d`） |
| TI-LIC-UA | `decision-20261128-doc-lic2-qda.md` 第 2 項 | `3db226b2213ae7738f0b28df52fabb1220a50ef74b601b15b3758e58e803bdf9`（`ca34a11`） |
| Bindings | `docs/governance/project-bindings.md`（m9） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #88 | Body SHA-256 `096b651d4a2b5ea4e89467883152de1dfb40a89a8e0dfea21422141250ef7b6a`（`gh issue view --json body` 的值，去掉結尾換行）；沒有 comment |

**派工的檔案範圍**：`src/moto_copilot/routing/http_transport.py`、`product/resolver.py`、`product/backend.py`；新檔 `tests/test_routing_throttle.py`、`tests/test_product_live_routing.py`；`tests/test_routing_*.py` 中斷言 User-Agent 的既有斷言；本 worklog。需要改其他檔（`app/`、`product/__main__.py`、其他既有測試）時停止並回報 CONCERN。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外）。
- Bounded assignments：沒有派工。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具在本機無法啟動（harness 的 set-up 超過 Windows 的命令長度），全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾；沒有讀、列出或搜尋 `data/` 或 `.env`；沒有讀 repo 外的資料夾（突變的暫存副本除外，它只含 `src/`、`tests/`、`pyproject.toml` 的複本）；沒有連網、沒有呼叫任何 API。

## 3. 計畫

1. `http_transport.py`：行程內的節流 `RequestThrottle`（注入的時鐘與 sleep；模組的 `THROTTLE` 用 `time.monotonic`／`time.sleep`）；`https_transport` 在節流給的時段送出；固定的 `WIRE_USER_AGENT`。`https_transport` 的簽名不變（既有的 `test_t3_the_transport_has_no_switch_for_tls_or_proxies` 固定它是 `url, body, headers`），`valhalla_client()` 照舊傳 `https_transport` 本身（`test_t9`）。
2. `tests/test_routing_throttle.py`：先寫、確認失敗（ImportError），再實作。
3. `resolver.py`／`backend.py`：live 模式接上 `ValhallaClient`、`live_routing = True`、`tests/test_product_live_routing.py`。**沒有做**，見第 9 節 C-1。
4. 突變在 repo 外的暫存副本執行；目標測試；完整 pytest。

## 4. Work performed

**修改**

- `src/moto_copilot/routing/http_transport.py`：
  - `MIN_INTERVAL_S = 1.0`；`RequestThrottle(*, clock=time.monotonic, sleep=time.sleep)`，`run(host, send)`：持有一個 lock 從等待到請求結束（同一時間只有一個請求；多執行緒依序送出）；同一主機（不分大小寫）上一次請求**結束**之後滿 1 秒才開始下一次；失敗的請求也算；`repr` 只有主機數。`THROTTLE = RequestThrottle()`，`https_transport` 每次呼叫時查它。
  - `https_transport`：先照舊檢查 URL、本文、header（被拒絕的呼叫不等待、不佔用時段），再 `THROTTLE.run(host, …)`；送出的部分移到 `_send`（一次連線、一次請求、`finally` 關閉、失敗 → `TransportError` `from None`，與原本相同）。
  - `_headers`：client 的 header 仍限 `Content-Type`、`User-Agent`（其他的在連線前拒絕），送出的是 client 的 `Content-Type` 與固定的 `WIRE_USER_AGENT`（取代 client 給的 `User-Agent`；client 沒給也加上）。
  - 模組說明補上識別與節流兩段。沒有新增 import 以外的網路模組（新增的是 `threading`、`time`、`typing.TypeVar`）。
- `tests/test_routing_transport.py`：**只改一個斷言**，`test_t6_the_wire_request_is_a_post_with_the_given_body_and_only_the_listed_headers` 中 `headers["User-Agent"] == USER_AGENT` 改為 `== http_transport.WIRE_USER_AGENT`（線上的 User-Agent 現在是固定字串，不是 client 的 `route-client/1.0`）。沒有改 import 或其他行。

**新增**

- `tests/test_routing_throttle.py`（23 個測試，第 5 節）。

**選定的 User-Agent 字串**（D-49 的限制內）：`moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)`。專案名稱加公開 repo 的網址，以 `(+URL)` 的慣用寫法標示聯絡頁；沒有個人姓名或 email、沒有版本號（不另外編造版本）、沒有數字；不以 `Mozilla/` 開頭，也不含任何瀏覽器或作業系統的字樣。

**沒有修改**：`routing/valhalla.py`（`USER_AGENT = "route-client/1.0"` 仍是 client 交給 transport 的值，見第 9 節 C-4）、`resolver.py`、`backend.py`、任何凍結檔。

## 5. AC 表

| AC | 測試（`tests/test_routing_throttle.py`，除非另註） | 結果 |
| --- | --- | --- |
| (1) 節流：注入的時鐘與 transport，連續 3 次請求的間隔都 ≥ 1 秒、依序、沒有並行（多執行緒） | `test_ac1_three_requests_in_a_row_are_at_least_one_second_apart`、`test_ac1_three_threads_are_sent_one_at_a_time_and_at_least_one_second_apart`（3 個執行緒以 Barrier 同時開始；stand-in 連線在請求中真實停留 0.05 秒，同時在內的請求數最大值 = 1；每一次的開始 ≥ 上一次的結束 + 1 秒）、`test_ac1_the_first_request_does_not_wait`、`test_ac1_the_interval_counts_from_the_end_of_the_previous_request`、`test_ac1_a_slow_request_makes_no_extra_wait`、`test_ac1_a_failed_request_still_counts`、`test_ac1_a_refused_call_neither_waits_nor_takes_a_turn`（4 種）、`test_ac1_the_host_is_compared_without_case`、`test_ac1_a_route_through_the_client_is_throttled_at_every_request`（`valhalla_client` 的來回：route／trace／route／trace／status 五個請求的間隔都 ≥ 1 秒）、`test_ac1_the_module_throttle_uses_the_real_clock_and_one_second`、`test_ac1_the_throttle_checks_its_arguments_and_its_repr_holds_no_host`、`test_ac1_the_throttle_runs_the_send_and_passes_its_result_and_errors`。間隔以字面值 `ONE_SECOND = 1.0` 比較，不用模組的常數 | PASS |
| (2) User-Agent 等於 Q-CONF-2 的字串，不含瀏覽器字樣、金鑰、路徑或座標 | `test_ac2_the_user_agent_is_the_q_conf_2_string`、`test_ac2_the_user_agent_is_not_a_browser_and_holds_no_key_path_coordinate_or_email`、`test_ac2_the_wire_carries_the_user_agent_instead_of_the_clients`、`test_ac2_the_user_agent_is_sent_even_when_the_client_gives_none`、`test_ac2_every_request_of_a_route_carries_the_user_agent`；`tests/test_routing_transport.py::test_t6_the_wire_request_is_a_post_with_the_given_body_and_only_the_listed_headers`（http.client 實際寫出的位元組中的 User-Agent） | PASS |
| (3) `live`：30 天內的快照重用；新的快照寫入 `tmp_path`；引擎失敗 → 路線錯誤 | — | **NOT RUN（BLOCKED，C-1）** |
| (4) 沒有錨點 → `routing_unavailable`、沒有請求 | — | **NOT RUN（BLOCKED，C-1）**。現狀：live 模式一律 `routing_unavailable`（CONF-2 的 `test_ac4_live_without_engine_is_routing_unavailable_and_never_snapshot_mode` 照舊通過），但這不是 CONF-7 的行為 |
| (5) `live_routing` 是 True → 開關可以切換 | — | **NOT RUN（BLOCKED，C-1）**；`live_routing` 仍是 False |
| (6) 沒有網路（socket 被封鎖而通過） | `tests/test_routing_throttle.py` 的 autouse `no_network`（`socket.socket`、`create_connection`、`getaddrinfo` 都拋出）與 `test_ac6_the_network_guard_is_in_effect`；`tests/test_routing_transport.py` 原本就有同樣的守衛 | PASS（本次新增的測試）；AC(3)～(5) 的測試沒有寫 |
| (7) 突變至少涵蓋拿掉節流、並行送出、User-Agent 改為空字串 | 第 7 節 | 見第 7 節 |
| 其他 | `test_the_module_reads_no_environment_and_does_not_print_or_log`、`test_lf_line_endings` | PASS |

## 6. 驗證

| 項目 | 指令（repo 根目錄，PowerShell） | 結果 |
| --- | --- | --- |
| TDD 的紅燈 | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_routing_throttle.py`（實作之前） | collection error：`ImportError: cannot import name 'MIN_INTERVAL_S'`（預期的失敗） |
| 新測試 | 同上（實作之後） | 第一次 22 passed、1 failed：測試本身的錯（判斷磁碟機路徑的正規式 `[A-Za-z]:[\\/]` 把 `https:/` 當成路徑），改為 `\b[A-Za-z]:[\\/]` 後 `23 passed` |
| 目標測試 | `… pytest -q -p no:cacheprovider tests/test_routing_throttle.py tests/test_routing_transport.py tests/test_routing_engine.py tests/test_routing_snapshot.py tests/test_routing_store.py tests/test_product_cli.py tests/test_product_backend.py tests/test_product_resolver.py tests/test_e1_run.py` | `1591 passed in 114.25s (0:01:54)`。`tests/test_product_cli.py` 照舊通過（CL-CONF-15 第 4 點；`backend.py` 沒有修改） |
| 完整 pytest | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（與第 7 節的突變同時執行，時間因此偏長） | 最後一行：`17324 passed in 704.50s (0:11:44)`。含 `tests/test_e2_groups.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（沒有修改） |

工作目錄在完整 pytest 時與本 commit 的內容相同（另有一個未追蹤、與測試無關的 `docs/review/ui-delta-review-20261120.zip`，沒有 stage）；本 worklog 在完整 pytest 之後才完成，它不是測試的輸入。

**實際風險的核對**（治理 §3.5）：

- 節流的失敗路徑：`send` 拋出時 `finally` 仍記錄結束時間（M7 證明有測試）；lock 以 `with` 釋放，例外不會讓 lock 留在持有狀態（`test_ac1_a_failed_request_still_counts` 在失敗之後再送一次而沒有卡住）。
- 例外的內容：`TransportError` 仍在 `_send` 的 `except` 之外以 `from None` 拋出；經過 `RequestThrottle.run` 的 `try/finally` 不增加 `__context__`（`tests/test_routing_transport.py::test_t5_every_failure_is_a_transport_error_without_content` 的 20 種組合照舊通過）。
- 端點不可轉向（H-1 的既有控制）：URL 與 header 的檢查在節流之前、照舊；沒有新的環境變數或設定（`test_t2`、`test_the_module_reads_no_environment_and_does_not_print_or_log`）。
- 多執行緒：等待（`sleep`）時持有 lock，其他執行緒排隊；這是「依序、不並行」的直接做法，代價是不同主機的請求也排隊（每個請求最多 `TIMEOUT_S` 30 秒）。
- **既有測試變慢**：`tests/test_routing_transport.py` 的測試沒有注入節流、會連續呼叫真的 `https_transport`，現在每兩次請求之間真的等待約 1 秒。量到的數字：拿掉節流的突變 M1 下該檔 `65 passed in 1.61s`，有節流時 48～60 秒（第 7 節）。沒有失敗；見第 9 節 C-3。

## 7. 突變（repo 外的暫存副本）

做法：把 `src/`、`tests/`、`pyproject.toml` 複製到 session 暫存資料夾（repo 外，不含 `data/`、`.env`），對副本的 `routing/http_transport.py` 套用一個突變（每次先核對被取代的文字恰好出現一次），在副本中執行 `tests/test_routing_throttle.py` 與 `tests/test_routing_transport.py`（`-x`），之後刪除副本。

| # | 突變 | `test_routing_throttle.py` | `test_routing_transport.py` | 結果 |
| --- | --- | --- | --- | --- |
| M1 | 拿掉節流（`https_transport` 直接 `_send`） | 失敗：`test_ac1_three_requests_in_a_row_are_at_least_one_second_apart` | 65 passed（1.61 s） | 抓到 |
| M2 | 並行送出（每次呼叫新的 lock，沒有互斥） | 失敗：`test_ac1_three_threads_are_sent_one_at_a_time_and_at_least_one_second_apart` | 65 passed | 抓到 |
| M3 | User-Agent 改為空字串 | 失敗：`test_ac2_the_user_agent_is_the_q_conf_2_string` | 65 passed（`test_t6` 與常數比較，所以不會抓到） | 抓到 |
| M4 | 送出 client 的 User-Agent（不取代） | 失敗：`test_ac2_the_wire_carries_the_user_agent_instead_of_the_clients` | 失敗：`test_t6_…[/route]` | 抓到 |
| M5 | 像瀏覽器的 User-Agent（`Mozilla/5.0 (compatible; …)`） | 失敗：`test_ac2_the_user_agent_is_the_q_conf_2_string` | 65 passed | 抓到 |
| M6 | 間隔 0.5 秒 | 失敗：`test_ac1_three_requests_in_a_row_are_at_least_one_second_apart` | 65 passed（24.87 s） | 抓到 |
| M7 | 失敗的請求不記錄時間 | 失敗：`test_ac1_a_failed_request_still_counts` | 65 passed | 抓到 |
| M8 | 間隔從上一次請求的**開始**算 | 失敗：`test_ac1_the_interval_counts_from_the_end_of_the_previous_request` | 65 passed | 抓到 |
| M9 | 主機名稱分大小寫 | 失敗：`test_ac1_the_host_is_compared_without_case` | 65 passed | 抓到 |
| M10 | 被拒絕的呼叫也佔用時段（檢查之前先取得時段） | 失敗：`test_ac1_the_first_request_does_not_wait` | 65 passed | 抓到 |
| M11 | client 沒有給 User-Agent 時不加上 | 失敗：`test_ac2_the_user_agent_is_sent_even_when_the_client_gives_none` | 65 passed | 抓到 |
| M12 | 等待在 lock 內、送出在 lock 外 | 失敗：`test_ac1_three_threads_are_sent_one_at_a_time_and_at_least_one_second_apart` | 65 passed | 抓到 |

12 個突變全部被抓到；AC(7) 要求的三種（拿掉節流、並行送出、User-Agent 空字串）是 M1、M2（與 M12）、M3。AC(3)～(5) 的突變沒有做（那部分沒有實作）。

## 8. 邊界核對

- `git diff --stat 8cb01ed30fbccd682cfd63c68198fcf96ecb5ba0 -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空的（commit 前以工作目錄核對；commit 後由回報再核對一次 `<基線>..HEAD`）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數：0。
- 修改與新增的檔都在 §6.7 檔表內：`routing/http_transport.py`、`tests/test_routing_throttle.py`（新）、`tests/test_routing_transport.py` 的一個 User-Agent 斷言、本 worklog。凍結檔（FM-6、`experiments/`、兩個 `prompts.py`、`planner/llm/*`）沒有修改。
- 兩個程式檔都是 LF、以換行結尾（`test_lf_line_endings`）。

| 檔 | SHA-256（工作目錄的位元組） |
| --- | --- |
| `src/moto_copilot/routing/http_transport.py` | `4909fbfb5e25c63755cdd3f9748d5eb354698c9641843c14f91f2f24ce424036` |
| `tests/test_routing_throttle.py` | `76bae68a8e116b6ec63983ef3552ef8cd9f183e096019aee6e5fc0d476672194` |
| `tests/test_routing_transport.py` | `54397fd7ca04ae7f068de8baa86c0a13f8eb78a014630191ad09bca03b01b0d6` |

**修改的既有斷言**（§6.0 要求逐一列出）：只有一個，`tests/test_routing_transport.py::test_t6_the_wire_request_is_a_post_with_the_given_body_and_only_the_listed_headers` 的 `headers["User-Agent"] == USER_AGENT` → `== http_transport.WIRE_USER_AGENT`。`tests/test_routing_engine.py::test_user_agent_and_request_content_hold_no_personal_information` 斷言的是 client 交給 transport 的 `USER_AGENT`（`route-client/1.0`），那個值沒有改，所以沒有修改它（C-4）。

## 9. Concerns 與剩餘工作

**C-1（阻擋；required authority = Design Authority）AC(3)、(4)、(5) 與 DD-CONF-17 (3)～(5) 需要修改 §6.7 檔表以外的既有測試。** 這些測試固定的是 CONF-7 之前的狀態，與 DD-CONF-17 直接衝突：

| 既有測試（不在 §6.7 檔表） | 固定的內容 | 與 CONF-7 的衝突 |
| --- | --- | --- |
| `tests/test_product_resolver.py::test_ac4_a_resolver_takes_no_engine_before_conf7` | `engine` 不是 None（`object()`、`eng.FakeEngine()`、`"engine"`）→ `ValueError`，訊息逐字是「ProductResolver takes no routing engine before CONF-7 (DD-CONF-17)」 | DD-CONF-17 (3)：`engine` 是 `ValhallaClient`。只拒絕非 `ValhallaClient` 雖然可以讓這三個值照舊失敗，但訊息必須保留「before CONF-7」的錯誤文字 |
| `tests/test_product_resolver.py::test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes` | `resolver.py` 中不得出現名稱（`Name`／`Attribute`）`ValhallaClient`、`client` | resolver 無法以型別核對傳入的 engine（用別名匯入會是繞過守衛，我沒有這樣做） |
| `tests/test_product_backend.py::test_be1_the_other_methods`（第 372 行） | `backend.live_routing is False` | DD-CONF-17 (5)：`live_routing = True` |
| `tests/test_product_backend.py::test_dd_conf1_the_new_modules_import_only_what_they_may` | `backend.py` 只能匯入 `ALLOWED_PREFIXES`（**沒有** `moto_copilot.routing`），且不得匯入 `routing.valhalla`、`routing.http_transport`（函式內的延遲匯入也會被 `ast.walk` 掃到） | 後端要建立使用真實 transport 的 `ValhallaClient`（`http_transport.valhalla_client()`），`product/` 中能做這件事的檔都被守衛；`product/__init__.py` 的說明與 DD-CONF-1 寫的是「`valhalla` 與 `http_transport` 只限 CONF-7」，但守衛沒有例外 |

另外 `tests/test_product_components.py`（`_dd_conf_1_violations` 一類的檢查，第 766、835 行附近）與 `tests/test_app_backend.py`（第 1042 行附近的模組清單）也提到 `http_transport`；它們是否受影響取決於 DA 決定在哪裡匯入 transport，**NOT VERIFIED**（停止條件成立後依派工沒有再做診斷性的讀取）。前例：CL-CONF-10、CL-CONF-11 以 clarification 把既有測試的函式本體加入檔表。請 DA 決定：(a) 上表各測試的修改範圍與新的斷言；(b) 真實 transport 在哪個檔、以什麼方式匯入（例如只在 `backend.py` 建立後端時延遲匯入），以及對應的守衛；(c) resolver 核對 engine 型別的方式。

**C-2（語義，DA 確認後才能做 C-1 的部分）live 模式的請求位置（`EngineRouteRequest.positions`）。** DD-CONF-17 (3) 只寫 `get_route(…, store=store, client=engine)`；正常模式必須由呼叫者提供各方向的位置（CL-R1-5；`decision-20261118-issue16-c161.md` 第 176 行記錄這個對應曾是 G-RREQ 未定的內容）。我的讀法：去程＝起點、依序的途經點、目的地；回程＝目的地、倒序的途經點、起點（SPEC-001 7.11 第 2 項）；目的地是公路時，請求中的位置是進入端的錨點（CL-CONF-2 (1)「路線請求中公路的位置仍是進入端的錨點」、DD-CONF-7 (6)），公路代號本身的錨點只用於 `request_key`；角色沿用 E1 的 `origin`／`via`／`destination`。另有兩點需要 DA 判定：(i) §6.7 的 H-2 寫「送往第三方的路線請求只用公開地標的錨點」，而 CL-CONF-1 允許起點是 Profile 的出發錨點（不是公開地標；判定 3.2 第 3 項把「以出發錨點代替住家」列為請求組成的一部分）：live 模式中起點是出發錨點時，是否可以把它的座標送給 Valhalla；(ii) 30 天重用窗口的「現在」由誰提供（`ProductResolver` 沒有時鐘；我原本打算加一個 keyword-only 的 `clock`，由後端傳入它的 `clock`）。

**C-3（觀察）節流使既有測試變慢。** `tests/test_routing_transport.py` 從約 1.6 秒變成約 50 秒（第 6、7 節）。這是節流的實際行為（行程內、真實的 `time.monotonic`／`time.sleep`），沒有失敗。若要縮短，需要在該檔加入注入節流的 fixture（該檔只授權修改 User-Agent 的斷言），由 DA 決定；我沒有修改。

**C-4（觀察，文件一致性）client 層的 User-Agent。** `routing/valhalla.py`（不在檔表）的 `USER_AGENT = "route-client/1.0"` 與模組說明「holds no … project name」（CL-R1-9）仍然成立於 client 交給 transport 的 header；線上實際送出的是 `http_transport.WIRE_USER_AGENT`（D-49 取代 CL-R1-9 的識別方式）。`tests/test_routing_engine.py::test_user_agent_and_request_content_hold_no_personal_information` 因此照舊通過，但它描述的已不是線上的值。E1／E2 的程式若在 HEAD 上重跑真實請求，也會帶這個 User-Agent 並受節流；它們已凍結、依凍結 commit 重現（TI-CONF-E2-VERIFY），本 Ticket 沒有執行它們。建議記入 SPEC-DOC v3 或 DA 的 tracked item。

**剩餘工作**：C-1 的裁決之後，`product/resolver.py` 的 live 模式（DD-CONF-17 (3)、(4)，依 C-2 的答案）、`product/backend.py` 的 `live_routing = True` 與 engine 的建立、`tests/test_product_live_routing.py`（AC(3)、(4)、(5)、(6)）與它們的突變。若 12/11 結束時仍未完成，依 D-44 由 acceptor 放掉 R-3 並揭露；`http_transport.py` 的節流與 User-Agent 在放掉時仍是「任何新的請求之前」的條件（§12 TI-RTE-THROTTLE、TI-LIC-UA），本次的實作可以保留。

**NOT VERIFIED**：真實的 HTTPS 連線（不連網，NOT RUN）；C-1 中 `test_product_components.py`、`test_app_backend.py` 是否受影響。

## 10. 回報

- 狀態：**BLOCKED（部分完成）**；required authority = Design Authority（C-1、C-2）。
- 完成：DD-CONF-17 (1)、(2)（AC(1)、(2) PASS；AC(6)、(7) 的對應部分 PASS）。
- 沒有開始：DD-CONF-17 (3)～(5)（AC(3)、(4)、(5) NOT RUN）。
- 選定的 User-Agent：`moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)`。
- Independent audit：Formal，由 Orchestrator 依 Bindings 第 3.7 節在 C-1 處理之後派工；本 worklog 的驗證是 self-verification，不是 audit。
