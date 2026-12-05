# Independent Audit Record — Issue #88（SPEC-CONF v1 CONF-7）R1 Cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md` §4、§5 DD-CONF-1／DD-CONF-7 (5)(6)／DD-CONF-9／DD-CONF-17、§6.0、§6.7、§10、§16～§23 CL-CONF-16～CL-CONF-20）→ DA Decision Record `docs/governance/records/decisions/decision-20261204-issue88-qda.md`（§2.3、§3、§4、§5、§6、§7）→ GitHub Issue #88（內文 UTF-8 SHA-256 `096b651d4a2b5ea4e89467883152de1dfb40a89a8e0dfea21422141250ef7b6a`，見 run record 事件 334） |
| Subject | Worktree detached HEAD `c8345df`；BASE `8cb01ed`；受審 commits：第一階段 `b16c15b`（`routing/http_transport.py`、`tests/test_routing_throttle.py`、`tests/test_routing_transport.py` 單一斷言、worklog `issue-88.md` §0～§10）與續做 `6171bda`（`product/resolver.py`、`product/backend.py`、`tests/test_product_live_routing.py`、`tests/test_product_resolver.py`、`tests/test_product_backend.py`、`tests/test_app_product_entry.py`、`tests/test_routing_transport.py`、worklog `issue-88.md` §11～§17）。交錯的非本票 commits（#91 `3dd8277`／`1047a5c`、DA 紀錄、SPEC-DOC v3 與 run record commits）非本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy，Bindings m8 首選，見 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30） |
| 派工來源 | OC-1 Run 7 Orchestrator（`run-20261127-oc1-run7.md` 事件 413） |
| 日期 | 2026-12-04（`+08:00`） |

## 1. Assurance 資訊（Bindings 第 5 節）

### (a) Context Independence 四項性質

1. **全新對話（Fresh conversation）**：本審查於 `--new-project` 啟動的全新 agy 對話中進行，與 Executor 及 Design Authority 無共用對話歷史或記憶。
2. **獨立工作樹（Isolated worktree）**：於專屬 detached HEAD worktree 內執行，不存取主 checkout 或工作樹以外之專案路徑（本工作樹無 `data/` 與 `.env`；測試暫存與突變副本僅置於本 session 的 agy scratch 目錄）。
3. **獨立查證（Independent verification）**：未採信 Executor worklog 的敘述作為證據；親自逐行閱讀實作檔、測試檔與契約，並於工作樹內獨立執行目標測試、AST／字串／座標掃描與 10 項獨立突變測試。
4. **角色分離與 Binding 證據**：agy 為 Bindings m8（run record 事件 30）之首選 `primary_reviewer`。本派工（run record 事件 413）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record；本審查者對此記為 **NOT VERIFIED（pending dispatcher）**。

### (b) Model Diversity

- **Executor 實際模型**：`claude-opus-5-5`（依 worklog `issue-88.md` §2、§17 與 run record 事件 404、406、413 所載；Executor 之 binding 核對屬派工者職責，不在本審查範圍）。
- **Primary Reviewer 實際模型**：agy `gemini-4-neon-medium`（Gemini 4 Neon (Medium)）。
- **Model diversity 狀態**：兩角色之宣告模型不同，但因本 session 與 Executor 之 binding 證據均由派工者核對，本紀錄不自證 model diversity（no model diversity claim until dispatcher binding verification）。

## 2. 審查範圍與執行之檢查

本次審查涵蓋：
- 實作檔：`src/moto_copilot/routing/http_transport.py`、`src/moto_copilot/product/resolver.py`、`src/moto_copilot/product/backend.py`（並唯讀核對 `src/moto_copilot/routing/valhalla.py` 之請求本文組裝）。
- 新增測試檔：`tests/test_routing_throttle.py`、`tests/test_product_live_routing.py`。
- 修改之既有測試檔：`tests/test_product_resolver.py`、`tests/test_product_backend.py`、`tests/test_app_product_entry.py`、`tests/test_routing_transport.py`。
- 紀錄與契約：`docs/governance/records/worklog/issue-88.md`、`docs/governance/records/decisions/decision-20261204-issue88-qda.md`、`docs/governance/records/decisions/derivation-spec-conf.md`、`docs/governance/records/decisions/decision-20261117-high-risk-categories.md`、`docs/governance/records/run/run-20261127-oc1-run7.md`。

全程未連網、未呼叫 GitHub 或任何外部 API、未存取 `data/` 或 `.env`、未執行 `experiments/` 下任何腳本、未修改任何追蹤檔案。

### 2.1 執行之指令與結果

所有 pytest 均依派工指示於前景執行，並加上 `-p no:cacheprovider --basetemp=<agy scratch 目錄下之新子目錄>`。

| 檢查項目 | 指令摘要 | 結果 |
| --- | --- | --- |
| Git 歷史與私密檔計數 | `git rev-parse HEAD`、`git log --oneline 8cb01ed..c8345df`、`git show --stat --name-status b16c15b`、`6171bda`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **NOT VERIFIED**（沙箱內 `.git` 指向主 repo 之 worktree 中繼資料，超出沙箱邊界：`fatal: not a git repository`；交派工者補驗，見 §5） |
| 檔案 SHA-256 與換行格式 | Python 計算 9 個受審程式／測試檔之 SHA-256 與 CRLF／LF | **PASS**：9 檔皆為 LF；全部 SHA-256 與 worklog §8、§17 所列完全一致 |
| `test_routing_transport.py` 單獨執行（§7 第 7 項） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch> tests/test_routing_transport.py` | **PASS**：`65 passed in 1.48s`（已回到數秒） |
| 真實節流固定測試（§7 第 7 項） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch> tests/test_routing_throttle.py::test_ac1_the_module_throttle_uses_the_real_clock_and_one_second` | **PASS**：`1 passed in 0.32s` |
| 目標測試套件（初次，含 AppTest） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch> tests/test_product_live_routing.py ... tests/test_routing_store.py`（8 檔） | 於第 43 個測試（`test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`，AppTest）因沙箱封鎖 loopback 逾 300 秒無進展而中止；該單一 AppTest 記為 **NOT RUN**（見 §5） |
| 目標測試套件（`-q`，排除單一 AppTest） | 同上 8 檔加 `-k "not test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off"` | **PASS**：`995 passed, 1 deselected in 61.06s` |
| 目標測試套件（`-q -rxX`，排除單一 AppTest） | 同上 8 檔加 `-rxX -k "not test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off"` | **PASS**：`995 passed, 1 deselected in 71.38s`（無 xfail、無 xpass、無 skip） |
| 靜態掃描（測試引用、xfail/skip、H-3 用語、AST、台灣座標） | Python 腳本掃描 `tests/`、3 個實作檔、2 個新測試檔與 worklog | **PASS**：`tests/` 無對修改測試檔之雜湊／允許清單固定；8 個目標測試檔無 `xfail`/`skip`/`skipif`；H-3 禁用語 0 筆；`backend.py`／`resolver.py` AST 符合 §7 第 2、3 項；台灣座標 0 筆（worklog L113 `24.87` 為執行秒數 `24.87 s`） |

### 2.2 獨立突變測試（於 agy scratch 暫存副本執行）

將工作樹內之 `src/`、`tests/`、`app/`、`docs/`、`pyproject.toml`、`DESIGN.md`、`README.md` 複製至 agy scratch 目錄下之暫存副本（不含 `data/` 或 `.env`）。先執行未突變基線測試確認全數通過（`BASELINE | rc=0 | 21 passed in 2.53s`），再逐一套用 10 項突變（每項先核對目標字串恰好出現一次，且要求對應測試回報 `failed` 且無 `error` 才計為 `KILLED`）：

| 突變 ID | 目標檔與變更 | 執行之指定測試 | 結果 |
| --- | --- | --- | --- |
| N1 | `product/resolver.py`：`live` 有 engine 時仍回傳 `routing_unavailable` | `test_product_live_routing.py::test_ac3a_a_snapshot_of_the_last_30_days_is_reused_without_a_request` | **KILLED**（`1 failed in 1.73s`） |
| N3 | `product/resolver.py`：回程 `positions["return"]` 不反向 | `test_product_live_routing.py::test_ac3d_the_request_positions_follow_cl_conf_17_and_cl_conf_18` | **KILLED**（`3 failed, 3 passed in 1.77s`，3 個來回案例全敗） |
| N5 | `product/resolver.py`：`get_route` 不傳 `now`（忽略 clock） | `test_product_live_routing.py::test_ac3a_a_snapshot_of_the_last_30_days_is_reused_without_a_request` | **KILLED**（`1 failed in 1.85s`） |
| N8 | `product/resolver.py`：移除 `isinstance(engine, ValhallaClient)` 檢查 | `test_product_resolver.py::test_ac4_a_resolver_takes_no_engine_before_conf7` | **KILLED**（`1 failed in 1.18s`） |
| N10 | `product/backend.py`：預設 `route_transport=None` 不回傳 `https_transport` | `test_product_live_routing.py::test_ac5_without_a_transport_the_engine_uses_the_real_https_transport` | **KILLED**（`1 failed in 2.09s`） |
| N12 | `product/backend.py`：將 `routing.http_transport` 移至模組層匯入 | `test_product_live_routing.py::test_the_backend_imports_the_transport_once_inside_a_function` 與 `::test_python_isolated_import_of_the_backend_loads_no_transport` | **KILLED**（`2 failed in 2.13s`） |
| N13 | `product/resolver.py`：`live` 引擎失敗後改用 `snapshot_mode=True` 重選過期快照 | `test_product_live_routing.py::test_ac3c_an_engine_failure_is_the_route_error_and_never_the_expired_snapshot` | **KILLED**（`2 failed in 1.77s`） |
| R-EXTRA1 | `product/resolver.py`：於 `snapshot` 分支呼叫 `self._clock()` | `test_product_live_routing.py::test_ac3f_snapshot_mode_with_an_engine_is_as_without_one` | **KILLED**（`6 failed in 1.84s`） |
| R-EXTRA2（M1） | `routing/http_transport.py`：拿掉 `THROTTLE.run` 直接呼叫 `_send` | `test_routing_throttle.py::test_ac1_three_requests_in_a_row_are_at_least_one_second_apart` | **KILLED**（`1 failed in 0.46s`） |
| R-EXTRA3（M3） | `routing/http_transport.py`：`WIRE_USER_AGENT = ""` | `test_routing_throttle.py::test_ac2_the_user_agent_is_the_q_conf_2_string` | **KILLED**（`1 failed in 0.41s`） |

10／10 突變全數被對應測試抓到。

## 3. 逐項契約核對（§6.7 AC(1)～(7)、DA Record §7 九項與高風險類別）

### 3.1 SPEC-CONF v1 §6.7 AC(1)～(7)

- **AC(1) 節流**：**PASS**。`src/moto_copilot/routing/http_transport.py:68,75-113,153-160` 實作 `MIN_INTERVAL_S = 1.0`、`RequestThrottle`（`threading.Lock` 自等待持有至 `send()` 結束；`host.lower()` 不分大小寫；`finally` 記錄結束時間；驗證失敗於節流前拒絕；`repr` 僅顯示主機數）。`tests/test_routing_throttle.py:169-303` 全部通過；R-EXTRA2（M1）被抓到。
- **AC(2) User-Agent**：**PASS**。`http_transport.py:69,133-141` 固定 `WIRE_USER_AGENT = "moto-touring-copilot (+https://github.com/yotsubamomo/moto-touring-copilot)"`（符合 Q-CONF-2 (A)／D-49），覆蓋並補上 `User-Agent`，不含瀏覽器字樣、金鑰、路徑、座標或 email。`tests/test_routing_throttle.py:307-350` 與 `tests/test_routing_transport.py:319-331` 通過；R-EXTRA3（M3）被抓到。
- **AC(3) `live` 模式**：**PASS**。`src/moto_copilot/product/resolver.py:178-183,217-228,302-312` 實作 30 天內重用、過期重取寫入 `tmp_path`、引擎失敗原樣回傳 `RouteFailure` 不回退過期快照或 Snapshot Mode、CR-R3 標示經 `mtc_app.results.snapshot_label_time`（新路線 `(False, None)`、重用 `(True, when)`，未改 `plan/`／`planner/`／`app/`）。`tests/test_product_live_routing.py:193-390` 全數通過；N1、N3、N5、N13、R-EXTRA1 皆被抓到。
- **AC(4) 沒有錨點等**：**PASS**。`resolver.py:209-211,243-298` 於進入 `live` 分支及呼叫 `clock()` 之前完成地點與錨點核對；`tests/test_product_live_routing.py:398-433`（11 種缺錨點／出發錨點誤用案例與無 engine 案例）全數通過，engine／clock／`get_route` 均 0 次呼叫。
- **AC(5) 後端與開關**：**部分 PASS／AppTest NOT RUN**。後端部分（`backend.py:177,260-274,298-304,316-341`）於 `tests/test_product_live_routing.py:496-540` 與 `tests/test_product_backend.py:373-390` 全數通過，N10、N12 被抓到。畫面開關 AppTest（`test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`，L542-559）因沙箱封鎖 loopback 記為 **NOT RUN**，由派工者乾淨 worktree 完整測試（`fs88` on `6171bda`，run record 事件 413）提供證據。
- **AC(6) 沒有網路**：**PASS**。`tests/test_routing_throttle.py:48-55,355-359` 與 `tests/test_product_live_routing.py:77-104` 均以 autouse fixture 封鎖 `socket.socket`、`create_connection`、`getaddrinfo`，並由 `test_ac6_the_network_guard_is_in_effect` 證明守衛生效。
- **AC(7) 突變**：**PASS**。worklog §7（M1～M12）與 §16（N1～N13）涵蓋所有要求，本審查者於 §2.2 獨立重跑 10 項均 KILLED。

### 3.2 DA Record `decision-20261204-issue88-qda.md` §7 九項核對

1. **檔案範圍與每函式差異限制**：
   - 工作樹內容核對 **PASS**：`tests/test_product_resolver.py:394-404,1040-1053`、`tests/test_product_backend.py:373-390,423-440`、`tests/test_app_product_entry.py:90-93`（單一 autouse fixture `snapshot_fixed_formal_entry`）、`tests/test_routing_transport.py:57-70,330`（單一 autouse fixture `fake_clock_throttle` 與 `b16c15b` 單一斷言）之本體與註解完全符合 CL-CONF-16 第 4 項與 CL-CONF-20；獨立掃描 `tests/` 確認無雜湊或允許清單固定這些檔。
   - Git 歷史與跨 commit 差異核對（`b16c15b`、`6171bda` 檔案清單、`git diff -U0`、凍結／禁止檔自 `8cb01ed` 未變動）：**NOT VERIFIED**（沙箱無法執行 git，見 §5；派工者於 run record 事件 406、413 已留核對紀錄）。
2. **後端**：**PASS**。AST 確認 `backend.py` 僅於 `_make_engine`（L298-304，L301）以相對 `ImportFrom` 匯入 `valhalla_client` 一次；預設路徑為 `https_transport`、注入路徑為 `ValhallaClient(route_transport, clock=clock)`；每個後端建立一個 engine（L339）並於 `new_context`（L267-269）共用；設定檔損壞時回傳 `ConfiguredBackend(None, ...)`（L328-329）不建立 engine 且不載入 `http_transport`（`test_ac5_a_broken_configuration_loads_no_network_module` 通過）。`app/main.py` 未修改之 git diff 歸入 §5 NOT VERIFIED。
3. **Resolver**：**PASS**。AST 確認 `ValhallaClient` 在 `resolver.py` 僅於 L178 作為 `isinstance(engine, ValhallaClient)` 之第二引數；`_places`／`_positions`（L277-312）之順序、角色（`origin`/`via`/`destination`，回程反向且角色不互換）、公路進入端（`entry_ref_id`）與錨點原值符合 CL-CONF-17；出發錨點僅允許作起點（L279-280，CL-CONF-18 第 1 項）；`clock` 僅於 L220（`live`、有 engine、地點合格後）呼叫至多一次（CL-CONF-19 第 2 項）；`__repr__`（L190-193）未變；Snapshot Mode（L213-216）之 `EngineRouteRequest` 不帶 `positions`。
4. **H-2**：**PASS**。`src/moto_copilot/routing/valhalla.py:110-128` 確認 `route_locations` 僅送出 `lat`、`lon`、`type` 與固定 `_ROUTING_PARAMS`，不送出代號、名稱或角色字串；`test_ac3d_*` 驗證原始請求位元組不含 `SYN-`、`合成`、`ref_id`、`role`、`origin`、`destination`、`"name"`；測試／worklog 座標與時刻皆為合成（2030 年、緯度 10／經度 20 或 PLN-6 0／0 附近）；新快照僅寫入 `tmp_path`。
5. **AC(3)～(6) 測試與突變**：**PASS**（除 1 個 AppTest 記為 NOT RUN）。測試名稱與 worklog §14 一致，995 passed（網路守衛下），10／10 獨立突變 KILLED。
6. **CONF-5 與 CONF-6 證據**：
   - `tests/test_app_product_entry.py`：確認 L90-93 新增之 `snapshot_fixed_formal_entry` 將 `ConfiguredBackend.live_routing` 固定為 `False`，原有斷言未改動；實際執行因 AppTest loopback 封鎖記為 **NOT RUN**（見 §5）。
   - `tests/test_product_cli.py`：**PASS**（於 8 檔目標套件中全數通過，CL-CONF-15 第 4 點）。
7. **完整 pytest、節流速度與真實節流固定**：
   - 完整 pytest：**NOT RUN**（依派工指示不在 agy 沙箱執行完整套件；由派工者於乾淨 worktree 執行 `fs88` on `6171bda`，見 run record 事件 413）。
   - `tests/test_routing_transport.py` 單獨執行：`65 passed in 1.48s`（**PASS**）。
   - `tests/test_routing_throttle.py::test_ac1_the_module_throttle_uses_the_real_clock_and_one_second`：`1 passed in 0.32s`（**PASS**）。
8. **§6.0 邊界指令、私有檔計數與 worklog**：
   - Worklog §8、§13、§14、§16、§17 逐一列出 AC → 測試、修改之既有斷言與新增之 fixture、突變與驗證，符合 §6.0 要求。
   - Git 邊界指令與 `git ls-files` 計數：**NOT VERIFIED**（沙箱無 git，見 §5）。
9. **用語（H-3）**：**PASS**。掃描實作檔、新測試檔與 worklog，未將 `live` 路線或快照稱為驗證過的道路主管機關資料，未將國道檢查稱為獨立驗證，未將 `ETA_safe` 稱為百分位數或 P90，未違反 DD-CONF-19 與 root `CLAUDE.md` 用語規則。

### 3.3 高風險類別核對（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置）**：對外請求本文（`valhalla.py`、`http_transport.py`）僅含公開地標／出發錨點之 `lat`、`lon`、`type` 與固定路線參數；`WIRE_USER_AGENT` 符合 D-49 且不含個人資訊、路徑或座標；測試與 worklog 皆為合成資料；新快照僅寫入 `tmp_path`；`git ls-files` 與真實網路請求見 §5。
- **H-4（決策關卡的 fail-closed 語義——快照重用）**：30 天內重用由 `get_route` → `find_reusable` 決定；過期快照觸發新請求且不覆寫舊檔；引擎失敗（`TransportError`、HTTP 500）回傳 `RouteFailure("routing_unavailable")`、絕不回退至過期快照或 Snapshot Mode（N1、N5、N13 均 KILLED）。
- **H-3（宣稱與用語誠信）**：無違規用語；未執行／未驗證項目皆照實標示。

## 4. Findings

無 blocking finding；無 non-blocking finding；無 routing signal。

（註：派工說明所列之四項 Executor 註記——與 #91／DOC-11 共用 checkout 之第一次完整測試已作廢、§6.4 第 4 項 `git diff --name-only` 含交錯紀錄 commit 需分開核對、worklog §0～§10 依 append-only 保留 BLOCKED 文字、TI-CONF-UA-DOC 依 DA 交 SPEC-DOC v3——皆屬已紀錄之程序／裁決事項，不構成 finding。）

## 5. NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態 | 原因 | Required Authority / 補充證據 |
| --- | --- | --- | --- | --- |
| NV-1 | Git 歷史、commit 檔清單（`b16c15b`、`6171bda`）、`8cb01ed..c8345df` 之 per-function diff、凍結／禁止檔未變動、`app/main.py` 與 `routing/valhalla.py` 未變動、以及私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | NOT VERIFIED | agy 沙箱禁止讀取工作樹外之 `.git/worktrees/ag88r1` 目錄，`git` 指令回報 `fatal: not a git repository` | Orchestrator／派工者（主 checkout 補驗；run record 事件 406、413 已有核對紀錄） |
| NV-2 | AppTest 測試（`tests/test_product_live_routing.py::test_ac5_the_snapshot_mode_switch_can_be_turned_on_and_off`、`tests/test_app_product_entry.py`）與完整 pytest 套件 | NOT RUN | agy 沙箱封鎖 loopback（AppTest 停滯逾 300 秒）且依派工指示不在 agy 沙箱執行完整 pytest | Orchestrator／派工者乾淨 worktree 完整測試 `fs88`（on `6171bda`，run record 事件 413） |
| NV-3 | 本審查 session（run record 事件 413）與 Executor 之 binding 證據 | NOT VERIFIED | 依 Bindings §3.3 (3) 與 §3.6 由派工者於回傳後核對 transcript 與 stream-json | Orchestrator／派工者 |
| NV-4 | 真實 HTTPS 連線與真實 Valhalla 服務回覆（含真實錨點） | NOT RUN | 本工作項目為合成測試、禁止連網；真實錨點之 `live` 請求由 TI-CONF-LIVE-RUN 管制 | acceptor（依 RB-7(3) 與 D-21 於未來 work item 確認） |

Verdict: PASS
