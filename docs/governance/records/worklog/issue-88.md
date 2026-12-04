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

## 11. 續做（DA 裁決之後，cycle 1 的剩餘部分）

本節起是追加的紀錄；第 0～10 節照原文保留，其中「狀態」「C-1」「剩餘工作」「回報」寫的是第一階段（`b16c15b`）當時的狀態。現在的狀態以第 17 節為準。

| 欄位 | 內容 |
| --- | --- |
| 依據 | DA 的裁決 `docs/governance/records/decisions/decision-20261204-issue88-qda.md`（run record event 407，commit `c2f8d73`），特別是第 6 節（續做的契約）與第 7 節（R1 的核對）；`derivation-spec-conf.md` §23（CL-CONF-16～20 生效）；協調者的續做指示 |
| 起點 | branch `oc1-run7-e2`，續做開始時 HEAD `3e33f61`；commit 時 HEAD `1047a5c`（`b16c15b` 之後是 Orchestrator／DA 的紀錄 commit `d838308`、`c2f8d73`、`3e33f61`、`03b40aa`、`818caef`、`f9868dd`、`3ded784`、`fbb191e`，只改 `docs/governance/records/`；以及另一個 work item（#91）的 `3dd8277`（五個 `src/` 檔的模組說明與 `issue-91.md`）與 `1047a5c`（`issue-91.md`）） |
| 範圍 | 第 6.1 節的檔：`product/resolver.py`、`product/backend.py`、`tests/test_product_live_routing.py`（新）、`tests/test_product_resolver.py` 與 `tests/test_product_backend.py` 各兩個函式本體、`tests/test_app_product_entry.py` 的一個 fixture、`tests/test_routing_transport.py` 的一個 fixture、本 worklog。`routing/http_transport.py` 沒有再修改（SHA-256 與第 8 節相同），所以 M1～M12 沒有重做 |
| 高風險類別 | H-2：live 請求送出的位置（第 12 節、第 14 節）；H-4：快照的重用與引擎失敗時不改用過期的快照（AC(3a)～(3c)，N2、N5、N13） |

## 12. Work performed（第二階段）

**`src/moto_copilot/product/resolver.py`**

- CL-CONF-16 第 1 項：`engine` 只接受 `None` 或 `routing.ValhallaClient`（`isinstance`），其他值 → `ValueError("ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)")`。`ValhallaClient` 這個名稱只出現在 `isinstance` 的第二個引數；engine 以關鍵字 `client=` 傳給 `get_route`，沒有名為 `client` 的變數或屬性。
- CL-CONF-19：keyword-only 的 `clock`（`None` 或 callable，否則 `TypeError("ProductResolver clock must be callable or None")`）。只在 `data_mode == "live"`、有 engine、所有地點都合格之後呼叫，一次呼叫最多一次，值原樣作為 `now=` 傳給 `get_route`（不檢查它）；`clock=None` 時 `now=None`。
- CL-CONF-17、CL-CONF-18：`live` 且有 engine → `get_route(EngineRouteRequest(..., positions=...), store=store, client=engine, now=now)`。去程的位置＝起點、依序的途經點、目的地；每個位置是 `{"ref_id", "role", "lat", "lon"}`，座標是錨點檔的原值，角色是 `origin`／`via`／`destination`；公路目的地送出它的進入端（`entry_ref_id`）的錨點，公路代號本身的錨點只在 `request_key` 的定義中。來回行程的回程是去程的反向，每個地點保留自己的角色。出發錨點作為起點時沿用 CL-CONF-1 的檢查（`_places` 沒有改）。`get_route` 的 `RouteFailure` 原樣回傳；路線 → `ResolvedRoute(route, store.load(route.snapshot_id), waypoints)`，waypoints 與 Snapshot Mode 相同（WP-1）。
- `live` 沒有 engine → `routing_unavailable`（照舊）；Snapshot Mode 的請求照舊沒有 `positions`、不呼叫 clock、不碰 engine；目標 GPX 的路徑沒有改。
- 模組說明第 4 點與「Nothing here writes a file …」改寫為實際行為（新的快照由 `get_route` 經 `SnapshotStore.put` 寫入；resolver 自己不寫檔、不開連線）。`repr` 不變。

**`src/moto_copilot/product/backend.py`**

- CL-CONF-16 第 2 項：模組層 `from ..routing import ValhallaClient`；`_make_engine(route_transport, clock)`：`route_transport is None` → 在函式內 `from ..routing.http_transport import valhalla_client`，回傳 `valhalla_client(clock=clock)`；否則 `ValhallaClient(route_transport, clock=clock)`。建立 engine 不送出任何請求。
- `load_backend(..., route_transport=None)`：一開始拒絕不 callable 的 `route_transport`（`TypeError("load_backend route_transport must be callable or None")`，沒有 `__cause__`／`__context__`）；設定檔有效時建立一個 engine，設定檔無法讀取或無效時不建立 engine（也不匯入 `http_transport`）。
- `ConfiguredBackend`：`__slots__` 加 `_engine`、建構子加 `engine=None`、`live_routing = True`；`new_context` 的 `ProductResolver` 拿到同一個 engine、Profile 的 `start_anchor` 與後端的 clock（CL-CONF-19 第 3 項：engine 的 clock 也是這個 callable，`clock` 沒給時兩者都是 `_default_clock`）。`_staged`、`read_target_gpx`、`_plan_holder` 沒有改。
- 模組說明補上第 5 點（routing engine），`live_routing` 與「Nothing here … opens a network connection」改寫為實際行為。

**沒有修改**：`routing/http_transport.py`、`routing/valhalla.py`（C-4 的裁決）、`app/`、`plan/`、`planner/`、`product/__main__.py`、任何凍結檔。

## 13. 修改的既有斷言與新增的 fixture（§6.0、CL-CONF-16 第 4 項、CL-CONF-20）

| 檔::函式 | 修改 |
| --- | --- |
| `tests/test_product_resolver.py::test_ac4_a_resolver_takes_no_engine_before_conf7` | 加一行引用 CL-CONF-16 的註解；三個被拒絕的值（`object()`、`eng.FakeEngine()`、`"engine"`）照舊，期望的訊息改為新的逐字訊息；`engine=None` 照舊可用；新增：`eng.ValhallaClient(eng.FakeEngine())` 被接受，且該 FakeEngine 沒有任何呼叫。函式名稱沒有改 |
| `tests/test_product_resolver.py::test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes` | 加註解；禁止名稱的集合拿掉 `ValhallaClient`，加上 `valhalla_client`、`https_transport`、`http_transport`（`client` 與其餘照舊）；新增：每一個 `ast.Name` `ValhallaClient` 都是某個 `isinstance(x, T)` 的第二個引數（至少一個），且沒有以 `ValhallaClient` 為 `func` 的呼叫 |
| `tests/test_product_backend.py::test_be1_the_other_methods` | 加註解；`backend.live_routing is False` → `is True`，其他斷言不變 |
| `tests/test_product_backend.py::test_dd_conf1_the_new_modules_import_only_what_they_may` | 加註解；只對 `backend.py` 另外允許恰好兩個模組名稱 `moto_copilot.routing`、`moto_copilot.routing.http_transport`（`continue`）。`routing.valhalla` 與其他 `routing.*` 照舊被拒絕（不在 `ALLOWED_PREFIXES`），`keys.py` 的規則、`ALLOWED_PREFIXES`、`LLM_ALLOWED` 不變 |
| `tests/test_app_product_entry.py`（新增 fixture） | autouse `snapshot_fixed_formal_entry(monkeypatch)`：`monkeypatch.setattr(B.ConfiguredBackend, "live_routing", False)`，docstring 說明它是 DD-CONF-9 False 分支的證據、True 分支在 `tests/test_product_live_routing.py`。其他行沒有改；CONF-5 的斷言（開關固定、TX-CONF-SNAPSHOT-ONLY）不變 |
| `tests/test_routing_transport.py`（新增 fixture） | autouse `fake_clock_throttle(monkeypatch)`：把 `http_transport.THROTTLE` 換成 `RequestThrottle(clock=<假時鐘>, sleep=<只推進假時鐘>)`。`b16c15b` 的一個 User-Agent 斷言照舊；其他行沒有改 |

`git diff -U0 8cb01ed -- <上面四個檔>` 的每一個 hunk 都落在上表的函式內（`test_routing_transport.py` 另有 `b16c15b` 的 `test_t6` 一行）。

## 14. AC 表（第二階段；`tests/test_product_live_routing.py`，除非另註）

| AC | 測試 | 結果 |
| --- | --- | --- |
| (3a) 30 天內的快照重用、沒有請求 | `test_ac3a_a_snapshot_of_the_last_30_days_is_reused_without_a_request`（clock = T：engine 收到 route、trace_attributes 各兩次與 status 一次，新快照只寫入 `tmp_path`；clock = T＋29 天、沒有任何回覆的 FakeEngine → 同一個 `snapshot_id`、engine 沒有呼叫、資料夾位元組不變） | PASS |
| (3b) 過期 → 一次新請求、新檔 | `test_ac3b_an_expired_snapshot_makes_one_new_request_and_a_new_file`（T＋31 天；既有檔的位元組不變；`ResolvedRoute.snapshot == store.load(id)`） | PASS |
| (3c) 引擎失敗 → 路線錯誤，不是過期的快照 | `test_ac3c_an_engine_failure_is_the_route_error_and_never_the_expired_snapshot[unreachable, error_reply]`（`TransportError`；HTTP 500 → `routing_unavailable`；資料夾不變） | PASS |
| (3d) 請求的內容（CL-CONF-17、CL-CONF-18） | `test_ac3d_the_request_positions_follow_cl_conf_17_and_cl_conf_18[one_way, round_trip, via, road, start_one_way, start_round_trip]`（`positions` 的代號、角色與座標的同一物件；送出的 `locations` 逐一等於期望、回程反向；`locations` 的鍵只有 `lat`、`lon`、`type`；每個請求本文的位元組不含 `SYN-`、`合成`、`ref_id`、`role`、`origin`、`destination`、JSON 鍵 `"name"`；公路代號的錨點不出現）、`test_ac3d_the_waypoints_are_those_of_snapshot_mode`、`test_ac3d_a_road_destination_sends_its_entry_and_keys_on_the_road` | PASS |
| (3e) 經 `start_plan`（CR-R3） | `test_ac3e_a_new_route_through_start_plan_is_live_and_has_no_snapshot_label`、`test_ac3e_a_reused_route_through_start_plan_has_the_snapshot_label`（第 15 節） | PASS |
| (3f) Snapshot Mode 與目標 GPX 不用 engine、不呼叫 clock | `test_ac3f_snapshot_mode_with_an_engine_is_as_without_one[6 個案例]`、`test_ac3f_a_target_gpx_with_an_engine_is_as_without_one[snapshot, live]`（一被呼叫就拋出的 clock；結果與沒有 engine 時相等） | PASS |
| (4) 沒有錨點等 → `routing_unavailable`、沒有請求 | `test_ac4_a_place_without_an_anchor_is_routing_unavailable_with_no_request[11 個案例：起點、目的地、途經點、公路進入端、公路代號各自沒有錨點；不在詞彙表；出發錨點沒有給、代號不同、沒有錨點、作為目的地、作為途經點]`（engine 沒有呼叫、clock 0 次、`get_route` 沒有被呼叫、資料夾不變）、`test_ac4_live_without_an_engine_is_still_routing_unavailable` | PASS |
| (5) 後端與開關 | `test_ac5_the_backend_has_live_routing_and_one_engine_over_the_given_transport`（兩次 `new_context` 的 engine `is` 同一個、transport 是注入的替身、engine 與 resolver 的 clock 是後端的 clock）、`test_ac5_without_a_transport_the_engine_uses_the_real_https_transport`（只比對物件）、`test_ac5_a_route_transport_that_is_not_callable_is_refused`、`test_ac5_a_broken_configuration_has_no_engine`、`test_ac5_a_broken_configuration_loads_no_network_module`（`python -I`）、`test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`（AppTest：`proto.disabled is False`、沒有 TX-CONF-SNAPSHOT-ONLY、設為 True／False／True 都保持）；`tests/test_product_backend.py::test_be1_the_other_methods` | PASS |
| (6) 沒有網路 | 本檔 autouse `guard`（`socket.socket`、`create_connection`、`getaddrinfo` 都拋出；AppTest 的一個測試改用 `tests/app_support.py` 的 `apptest_socketpair`）、`test_ac6_the_network_guard_is_in_effect`；`tests/test_routing_throttle.py` 的守衛（第一階段） | PASS |
| 匯入與守衛 | `test_the_backend_imports_the_transport_once_inside_a_function`、`test_the_resolver_imports_no_transport_and_no_valhalla_module`、`test_python_isolated_import_of_the_backend_loads_no_transport`；`tests/test_product_resolver.py::test_dd_conf_1_…`、`tests/test_product_backend.py::test_dd_conf1_…` | PASS |
| 其他 | `test_the_resolver_takes_only_a_routing_engine_and_a_callable_clock`（含 `https_transport` 本身被拒絕；`repr` 與 CONF-2 相同）、`test_a_clock_value_without_a_time_zone_is_an_exception_not_a_route`（沒有時區的值 → `get_route` 的 `ValueError("now must be timezone-aware")`，訊息不含座標，資料夾空）、`test_lf_line_endings` | PASS |
| (7) 突變 | 第 16 節 | 見第 16 節 |

## 15. CR-R3 的對應欄位（AC(3e)）

`plan/`、`planner/`、`app/` 都沒有修改；標示依 SPEC-APP RS-5 既有的 `mtc_app.results.snapshot_label_time(result)`：

| 欄位 | 新路線（`test_ac3e_a_new_route_…`） | 30 天內重用（`test_ac3e_a_reused_route_…`） |
| --- | --- | --- |
| `adopted_conditions.data_mode` | `"live"` | `"live"` |
| `route.route_source` | `"routing"` | `"routing"` |
| EV-ROUTE 的 `snapshot_at` 與 `adopted_conditions.requested_at`（截到秒） | `snapshot_at` 不早於 `requested_at`（engine 的時鐘從 PLN-6 的 `NOW` 開始） | `snapshot_at` 是兩天前（engine 的時鐘從 `NOW − 2 天` 開始），早於 `requested_at` |
| `snapshot_label_time(result)` | `(False, None)`：不顯示快照標示 | `(True, <時刻>)`：顯示快照標示 |

兩例的 PlanResult 都通過 `plan.validate_plan_response`（`== []`），`result_kind == "plan"`；重用一例的 engine 沒有任何呼叫、快照資料夾不變。不需要修改 `plan/`、`planner/`、`app/`，所以沒有停止條件。

## 16. 突變 N1～N13（repo 外的暫存副本）

做法同第 7 節，副本另含 `app/`（`tests/test_product_live_routing.py` 的 AppTest 與 `mtc_app` 需要它）與 `git ls-files -- docs DESIGN.md README.md` 列出的追蹤檔（`tests/test_product_resolver.py` 經 `test_integration_pln` 匯入的測試模組在收集時讀 `docs/spec/`、`docs/governance/records/decisions/` 的文件）；不含 `data/`、`.env`、未追蹤的檔。每個突變先核對被取代的文字恰好出現一次；在副本中依序執行 `tests/test_product_live_routing.py`、`tests/test_product_resolver.py`、`tests/test_product_backend.py`（各自 `-x`），之後刪除副本。

第一次執行時副本沒有 `docs/`：前兩個檔在收集時就 `FileNotFoundError`（`1 error`），所以那一輪的「抓到」**無效**、不採用。補上追蹤的文件後，未突變的副本 `263 passed in 14.00s`（三個檔），再重跑全部 13 個突變；下表是重跑的結果。

| # | 突變 | 三個檔（`-x`）的第一個失敗 | DA 第 6.3 節指定的測試（另一輪只跑它們、不用 `-x`） | 結果 |
| --- | --- | --- | --- | --- |
| N1 | `live` 有 engine 時仍回傳 `routing_unavailable` | `test_ac3a_…` | `test_ac3a_…` 失敗 | 抓到 |
| N2 | `live` 改用 `snapshot_mode=True` | `test_ac3a_…` | `test_ac3b_…`、`test_ac3c_…[unreachable, error_reply]` 失敗 | 抓到 |
| N3 | 回程的位置與去程相同（不反向） | `test_ac3a_…`（`via` 是來回行程，回程的回覆對不上位置） | `test_ac3d_the_request_positions_…[round_trip, via, start_round_trip]` 失敗（單向的三例照舊通過，符合預期） | 抓到 |
| N4 | 公路目的地送出公路代號本身的錨點 | `test_ac3d_the_request_positions_…[road]` | 同左與 `test_ac3d_a_road_destination_…` 失敗 | 抓到 |
| N5 | 不傳 `now`（忽略 clock） | `test_ac3a_…` | `test_ac3a_…` 失敗（2030 年的快照晚於目前時間而不重用，沒有回覆的 engine 被呼叫） | 抓到 |
| N6 | 先呼叫 clock 再檢查地點（呼叫移到 `_places` 之前） | `test_ac3f_snapshot_mode_…[one_way]`（Snapshot Mode 也呼叫了 clock） | `test_ac4_a_place_without_an_anchor_…` 的 11 例全部失敗（clock 被呼叫） | 抓到 |
| N7 | `live` 不接受出發錨點 | `test_ac3d_the_request_positions_…[start_one_way]` | 同左與 `[start_round_trip]` 失敗 | 抓到 |
| N8 | resolver 接受任何 callable 的 engine（`isinstance` 或 `callable`） | `test_the_resolver_takes_only_a_routing_engine_and_a_callable_clock`；`tests/test_product_resolver.py` 的 `test_ac4_a_resolver_takes_no_engine_before_conf7` | `test_ac4_a_resolver_takes_no_engine_before_conf7` 失敗 | 抓到 |
| N9 | 後端每次 `new_context` 建立新的 engine | `test_ac5_the_backend_has_live_routing_and_one_engine_…` | 同左失敗（`is`） | 抓到 |
| N10 | 預設 transport 不是 `https_transport`（什麼都不做的替身） | `test_ac5_without_a_transport_…` | 同左失敗 | 抓到 |
| N11 | `live_routing = False` | `test_ac5_the_backend_has_live_routing_…`；`tests/test_product_backend.py::test_be1_the_other_methods` | `test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`（畫面）與 `test_be1_the_other_methods` 都失敗 | 抓到 |
| N12 | `http_transport` 的匯入移到 `backend.py` 的模組層 | `test_ac5_a_broken_configuration_loads_no_network_module` | `test_the_backend_imports_the_transport_once_inside_a_function`（AST）與 `test_python_isolated_import_of_the_backend_loads_no_transport`（`python -I`）都失敗 | 抓到 |
| N13 | 引擎失敗時以 Snapshot Mode 重選（過期的快照） | `test_ac3c_…[unreachable]` | `test_ac3c_…[unreachable, error_reply]` 失敗 | 抓到 |

13 個突變全部被抓到，而且每一個都被 DA 第 6.3 節指定的測試抓到。腳本在 session 的暫存資料夾（repo 外），不進 git。

## 17. 驗證、邊界與狀態

| 項目 | 指令（repo 根目錄，PowerShell） | 結果 |
| --- | --- | --- |
| TDD 的紅燈 | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_product_live_routing.py`（實作之前） | `43 failed, 4 passed in 15.64s`（預期的失敗：`ProductResolver` 沒有 `clock`、engine 被拒絕、`load_backend` 沒有 `route_transport`、`live_routing` 是 False；通過的 4 個是守衛、resolver 的匯入檢查、`python -I` 匯入檢查與 LF） |
| 綠燈 | 同上（實作之後） | 第一次 41 passed、6 failed：測試本身的錯（`trace_attributes` 固定的屬性過濾器含 `edge.names`，字串 `name` 因此出現在本文中），改為檢查 JSON 鍵 `"name"` 後 `47 passed in 3.80s` |
| `tests/test_routing_transport.py` 單獨執行 | `… pytest -q -p no:cacheprovider tests/test_routing_transport.py` | `65 passed in 1.09s`（第一階段有真的節流時 48～60 秒；C-3 已由 CL-CONF-20 解決） |
| 目標測試（第 6.4 節第 2 項） | `… pytest -q -p no:cacheprovider tests/test_product_live_routing.py tests/test_product_resolver.py tests/test_product_backend.py tests/test_app_product_entry.py tests/test_product_cli.py tests/test_routing_throttle.py tests/test_routing_transport.py tests/test_routing_engine.py tests/test_routing_store.py tests/test_product_components.py tests/test_product_route_tools.py tests/test_app_backend.py tests/test_planner_pln5.py tests/test_app_page.py tests/test_app_results.py` | `2032 passed in 156.85s (0:02:36)`。`tests/test_product_cli.py` 照舊通過（CL-CONF-15 第 4 點）；`tests/test_app_product_entry.py` 在新的 fixture 下照舊通過 |
| 完整 pytest（第一次，repo 的工作目錄；**不採用為 subject 的證據**） | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（10:46:30 開始，突變結束之後） | 最後一行：`17371 passed in 1119.83s (0:18:39)`。執行期間（10:51～10:53）另一個 session 在同一個 checkout 修改了不屬於本 work item 的 `src/moto_copilot/__init__.py`、`history/store.py`、`routes/__init__.py`、`routes/coverage.py`、`validator/rule5.py`（未 commit；另有未追蹤的 `issue-91.md`），同時也在跑 pytest。所以這一次的工作目錄不是位元等於 subject 的狀態，時間也偏長 |
| 完整 pytest（`f9868dd` 的乾淨副本加本次的檔） | `git -c core.autocrlf=false -c core.eol=lf worktree add --detach <暫存路徑> f9868dd`（repo 外的短路徑，只有追蹤檔，沒有 `data/`、`.env`），覆蓋本次的 7 個程式與測試檔（`git status` 只顯示這 7 個；`http_transport.py` 的 SHA-256 等於第 8 節；匯入解析到副本自己的 `src/`），在副本的根目錄執行 `<repo>/.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，之後 `git worktree remove`。先前以 `git archive` 解開的副本因兩個測試在收集時執行 `git show <commit>:…`（需要 git 歷史）而 `2 errors`，放在 session 暫存資料夾的 worktree 則超過 Windows 的路徑長度而沒有建立；兩者都不是測試結果 | `17371 passed in 1111.78s (0:18:31)`。之後另一個 session commit 了 `3dd8277`（#91，五個 `src/` 檔的模組說明），所以這一次的基底不是本 commit 的 parent |
| 完整 pytest（subject：`3ded784` 的乾淨副本加本次的檔，**採用**） | 同上的做法，基底是 `3ded784`（`3dd8277` 之後的 HEAD）。之後到本 commit 的 parent `1047a5c` 只多了 `fbb191e`、`1047a5c`，`git diff --stat 3ded784 1047a5c -- src tests app pyproject.toml` 是空的，所以程式與測試和本 commit 位元相同 | `17371 passed in 1124.96s (0:18:44)` |

目標測試（約 10:2x）與突變（10:46 以前結束）都在另一個 session 修改那五個檔（10:51 起）之前執行；那五個檔是 `routes/`、`validator/`、`history/` 與套件說明，不在目標測試與突變的對象之內。採用的乾淨副本與本 commit 的程式與測試位元相同（本 worklog 除外；它不是測試的輸入，在完整 pytest 之後才完成）。本 commit 以 `git commit --only` 只收本 work item 的檔，另一個 session 在工作目錄的修改（commit 時是 `DESIGN.md` 與未追蹤的 `issue-92.md`）與未追蹤的 `docs/review/ui-delta-review-20261120.zip` 都沒有 stage。

**實際風險的核對**（治理 §3.5）：

- H-4 快照的重用：重用只經 `get_route` → `find_reusable`（同一 `request_key`、同一方法、`0 ≤ now − acquired ≤ 30 天`）；resolver 沒有自己的重用邏輯。引擎失敗不改用過期的快照（N13 證明有測試）；`live` 不改用 Snapshot Mode（N2）；不傳 `now` 會被抓到（N5）。
- clock 的值：resolver 不檢查它；沒有時區的值讓 `get_route` 拋出 `ValueError`（run 會把任何例外轉為 `routing_unavailable`，DD-PLN-5），訊息不含座標。
- H-2：送給 engine 的只有 `ValhallaClient` 組成的 `lat`、`lon`、位置類型與固定的路線參數；代號、角色、名稱不送出（AC(3d) 檢查每個請求本文的位元組）。出發錨點只能是起點（CL-CONF-18 第 1 項；AC(4) 的三個出發錨點案例）。測試的座標都是合成的（緯度 10、經度 20 附近；PLN-6 的 0、0 附近），時刻是 2030 年的合成時刻；新快照只寫入 `tmp_path`。
- 匯入：`http_transport` 只在 `backend._make_engine` 的函式內匯入；`python -I` 匯入 `backend` 與 `resolver` 之後沒有 `moto_copilot.routing.http_transport`（N12 證明有測試）；設定檔損壞時不建立 engine、不匯入 transport。
- 並行：engine 每個後端一個，多個 plan 共用；請求的節流在 `http_transport.THROTTLE`（行程內，第一階段）。
- 沒有連網、沒有呼叫 Valhalla／Nominatim／Anthropic、沒有讀金鑰、沒有執行 `experiments/`、沒有讀 `data/` 或 `.env`。

**邊界核對**（第 6.4 節第 4 項；commit 之前以工作目錄核對）：

- `git diff --stat 8cb01ed30fbccd682cfd63c68198fcf96ecb5ba0 -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空的。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數：0。
- `git diff --name-only 8cb01ed30fbccd682cfd63c68198fcf96ecb5ba0`（加上新檔）：Executor 的檔是 `src/moto_copilot/product/backend.py`、`src/moto_copilot/product/resolver.py`、`src/moto_copilot/routing/http_transport.py`（`b16c15b`）、`tests/test_app_product_entry.py`、`tests/test_product_backend.py`、`tests/test_product_live_routing.py`（新）、`tests/test_product_resolver.py`、`tests/test_routing_throttle.py`（`b16c15b`）、`tests/test_routing_transport.py`、本 worklog，都在第 6.1 節與 §6.7 的檔表內。另外的檔 `docs/governance/records/decisions/decision-20261204-issue88-qda.md`、`decision-20261127-acceptor-authorizations.md`、`derivation-spec-conf.md`、`derivation-spec-doc-v3.md`、`docs/governance/records/run/run-20261127-oc1-run7.md` 是 Orchestrator／DA 的紀錄 commit（`362c597`、`e6523c3`、`d838308`、`c2f8d73`、`3e33f61`、`03b40aa`、`818caef`、`f9868dd`、`3ded784`、`fbb191e`）改的，`docs/governance/records/audit/issue-91-c1-r1.md` 也是（`fbb191e`）；`src/moto_copilot/__init__.py`、`history/store.py`、`routes/__init__.py`、`routes/coverage.py`、`validator/rule5.py` 與 `docs/governance/records/worklog/issue-91.md` 是 #91 的 `3dd8277`、`1047a5c` 改的。它們都不是本 work item 的變更。R1 的檔案範圍核對可以用 `git log --name-only 8cb01ed..<subject> -- src tests` 只看程式與測試。
- 凍結檔（FM-6、`experiments/`、兩個 `prompts.py`、`planner/llm/*`）沒有修改；`app/main.py` 沒有修改。
- 程式與新測試檔都是 LF、以換行結尾（`test_lf_line_endings`）。

| 檔 | SHA-256（工作目錄的位元組，commit 時的內容） |
| --- | --- |
| `src/moto_copilot/product/resolver.py` | `2bf9076af4724a76fe159b0a040ce5d38299d639363b9a75754e1b22209bc73f` |
| `src/moto_copilot/product/backend.py` | `32d0bff37a34c0e95374357df07972b0aeb4e29adbac19cbaca53339fbe7f29e` |
| `tests/test_product_live_routing.py` | `3281449a35a61534fd4ef8e6441d4d78a701593ac09b7b9aa0ff2a5b6b66716b` |
| `tests/test_product_resolver.py` | `fa3cbc34c74490762acca2dbd97df5fee04282904331efe09c5974802a73767d` |
| `tests/test_product_backend.py` | `03097e018bf12d59c6790602b1a00467c9e8198485173e22c73cb67795193a80` |
| `tests/test_app_product_entry.py` | `493dc09775bf5be62064bcf9c23b5b6f726ae3ea6b41eb6960c5bc31274936a8` |
| `tests/test_routing_transport.py` | `45894ff5b240c89116465f61960ac598ab90b6be9c081447a37747fcecdd22fa` |
| `src/moto_copilot/routing/http_transport.py`（沒有再修改） | `4909fbfb5e25c63755cdd3f9748d5eb354698c9641843c14f91f2f24ce424036` |

**Binding 紀錄**（Bindings 第 3.6 節）：角色 Executor（`gov-executor` definition），subagent；第二階段在第一階段的同一個 subagent 中續做（context 經過一次壓縮後接續）。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外）。Bounded assignments：沒有派工。Escalation／替代：沒有。程序：Bash 工具照舊無法啟動，全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進子資料夾；Grep 都指定 `src/`、`tests/`、`docs/` 下的路徑；突變副本只含 `src/`、`tests/`、`app/`、`pyproject.toml` 的複本。

**狀態**：DD-CONF-17 (1)～(5) 與 AC(1)～(7) 的 Executor 部分完成（self-verification）。Independent audit（R1）由 Orchestrator 依 Bindings 第 3.7 節派工，R1 的核對見 DA 裁決第 7 節；本 worklog 的驗證不是 audit。

**Concerns**（都不阻擋）：

- **CC-1（紀錄的範圍）**：第 6.4 節第 4 項寫「`git diff --name-only 8cb01ed..HEAD` 只含第 6.1 節的檔」；HEAD 上另有 Orchestrator／DA 的紀錄 commit 改的三個 `docs/governance/records/` 檔（上面的邊界核對），所以這個指令的字面結果不會只含第 6.1 節的檔。Executor 的 commit（`b16c15b` 與本次）只改第 6.1 節與 §6.7 的檔；R1 以 `git log --name-only` 或 `-- src tests` 限定路徑核對即可。
- **CC-2（觀察）**：第 0～10 節的「狀態」「C-1」「剩餘工作」「回報」保留第一階段的文字（worklog 只追加）；現在的狀態以本節為準。
- **CC-4（環境）**：另一個 session 在同一個 checkout 工作（第 17 節的五個 `src/` 檔與 `issue-91.md`，後來成為 `3dd8277`），在本次的完整 pytest 期間修改了工作目錄。本 commit 沒有收它們；R1 若在這個 checkout 重跑測試，工作目錄會含那些修改，subject 的證據應在 `git worktree` 的乾淨副本上取得（本節的做法；`git archive` 的副本沒有 git 歷史，兩個測試無法收集）。
- **CC-3（沿用，DA 已裁決）**：TI-CONF-UA-DOC（C-4，`routing/valhalla.py` 的 `USER_AGENT` 說明）由 SPEC-DOC v3 處理，本 work item 沒有修改 `valhalla.py`。

**NOT VERIFIED／NOT RUN**：真實的 HTTPS 連線與真實的 Valhalla 回覆（不連網，NOT RUN；TI-CONF-LIVE-RUN：本 work item 不送出真實的 live 請求）；在畫面上以 `live` 規劃（第 6.2 節 AC(5) 不要求）。

## 18. P8 Closure

| 欄位 | 內容 |
| --- | --- |
| Subject | `6171bdaee8e64cb1e0238e08b9ba4d06bfc4b08f`（第二階段）與 `b16c15b`（第一階段），branch `oc1-run7-e2` |
| R1 record | `docs/governance/records/audit/issue-88-c1-r1.md`（commit `96b18ba`，SHA-256 `83a3aeb1bd53f50a6fcb1f31e63472cfb551afc220b1a1b7dd88096dc37de456`） |
| Verdict | **PASS**。blocking 0、non-blocking 0、routing signal 0；第 17 節的四項 concern 判定不構成 finding |
| Reviewer 的驗證（依 R1 record） | 目標測試 `995 passed, 1 deselected`（被排除的是 AC(5) 畫面的 AppTest `test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`：reviewer 的 sandbox 封鎖 loopback，記為 NOT RUN）；`tests/test_routing_transport.py` 單獨 `65 passed in 1.48s`；重跑突變 N1、N3、N5、N8、N10、N12、N13 並另做 3 項自己的突變，10／10 被抓到 |
| 派工者的核對 | 事件 413：第 17 節 CC-4（共用 checkout）的紀錄。事件 416（NV-1）：以 AST 逐函式比對，四個既有測試檔只改了 CL-CONF-16 第 4 項與 CL-CONF-20 允許的函式或 fixture，模組層不變；禁止修改的檔與凍結路徑不變 |
| 派工者的完整測試 | 乾淨 worktree 上 `6171bda` 的完整 pytest（fs88），結果由 run record §8.1 記錄；本節不等待它 |
| NOT RUN | AC(5) 畫面的 AppTest 在 R1 中 NOT RUN（由 fs88 補；Executor 端在第 17 節的目標測試與兩次完整 pytest 中都有執行並通過）；真實的 HTTPS 連線與真實的 Valhalla 回覆（TI-CONF-LIVE-RUN：本 work item 不送出真實的 live 請求） |
| Executor 端的後續修改 | 沒有。R1 沒有 finding，`6171bda` 之後程式與測試都沒有再修改；本 commit 只追加本節 |
| 狀態 | CONF-7 cycle 1 的 Executor 工作結束；結案由 Orchestrator 依 run record 處理 |
