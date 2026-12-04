# Decision record — CONF-7（#88）的 DA concern C-1～C-4

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-issue88-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（run record `run-20261127-oc1-run7.md` 事件 406）：CONF-7（Issue #88）worklog §9 的 C-1～C-4 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §4 第 4、7 項，§5 DD-CONF-1、DD-CONF-7、DD-CONF-9、DD-CONF-15、DD-CONF-17，§6.0，§6.5，§6.7，§12，§16～§22）→ Issue #88；D-44、D-49（Q-CONF-2 (A)）；`decision-20261128-doc-lic2-qda.md` 第 2 項（TI-LIC-UA）；`decision-20261117-high-risk-categories.md` §3.2；`derivation-w-live-2.md` 第 2 項（W-LIVE-2 只用 Snapshot Mode）；`DESIGN.md` NFR2、§4 路線工具；前例 `decision-20261204-issue86-qda.md`、`decision-20261204-issue87-qda.md`（CL-CONF-10～15 的形式） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-88.md`（全文；當作待驗證的主張）；工作樹的 `src/moto_copilot/product/resolver.py`、`product/backend.py`、`routing/http_transport.py`、`routing/valhalla.py`、`routing/source.py`（全文），`routing/store.py` 的 `REUSE_WINDOW` 與 `find_reusable`、`routing/__init__.py` 的匯出（Grep）；`tests/test_product_resolver.py`（第 360～420、970～1063 行，`repr` 的斷言以 Grep 定位）、`tests/test_product_backend.py`（第 360～470 行）、`tests/test_product_components.py`（第 740～850 行）、`tests/test_app_backend.py`（第 1030～1165 行）、`tests/test_routing_engine.py` 的 `FakeEngine` 與 `ValhallaClient` 的用法（Grep）、`tests/` 中引用 `http_transport` 的位置（Grep）；`derivation-spec-conf.md`（全文）；`decision-20261204-issue87-qda.md`（前 40 行，格式）；`decision-20261127-acceptor-authorizations.md` 的 D-4、D-21、D-23、D-44、D-47、D-49；`decision-20261117-high-risk-categories.md` §3.2（Grep）；`derivation-w-live-2.md`（Grep）；run record 事件 391、404～406；Bindings m9 |
| 派工清單以外的讀取（照實記錄） | 為了確認 C-1 的影響範圍與 C-2 的依據，另外讀了下列**追蹤中、非私有**的檔：`tests/test_app_product_entry.py`（第 1～265、354～390、560～620、755～780 行與測試函式清單）、`app/mtc_app/form.py`（第 144～173 行）、在 `app/` 中以 Grep 查 `live_routing`、`snapshot_only`、`snapshot_fixed`；在 `tests/` 中以 Grep 查 `live_routing`、`SNAPSHOT_ONLY`、`"live"`、`signature`、`ssl`、`test_app_product_entry`；`DESIGN.md` 的 NFR2（第 95 行）、§4 路線工具與 Rider Profile（第 297、306～310 行）、§12 的 User-Agent 列（第 1702 行）；`experiments/e1_lite/run_e1.py` 第 715～774 行（E1 組成 `positions` 的方式；只讀，沒有執行）。都指定了明確路徑；沒有讀取、列出或搜尋 `data/` 或 `.env` |
| 證據的限制 | 本 session 的 Bash 工具無法啟動（harness 在執行任何指令之前回報錯誤），所以本 DA **沒有**執行 `git show`、`git diff`、`gh issue view`、SHA-256 或任何測試。程式以**工作樹的檔案**閱讀；工作樹與 `b16c15b` 位元相同、Issue #88 的內文（含 §6.0）、`17324 passed` 與 M1～M12 的結果都是 Executor 或 Orchestrator 的主張，本 DA **NOT VERIFIED**，由第 7 節 R1 的核對承擔。SPEC-001 7.11 不在讀取清單，本 DA 沒有重讀；公路目的地的位置以 DD-CONF-7 (6) 與 CL-CONF-2 (1)（本 DA 先前的決定）為準 |
| **結論** | **C-1**：四個既有測試函式的本體可以修改（CL-CONF-16），另外本 DA 發現 `tests/test_app_product_entry.py` 中有三個 CONF-5 的測試也固定了 `live_routing` 是 False 的畫面，Executor 沒有列出；以在該檔**新增一個 autouse fixture**（把 `ConfiguredBackend.live_routing` 固定為 False）處理，使 CONF-5 的證據仍是 DD-CONF-9 False 分支的證據。真的 transport 只在 `product/backend.py` 的一個函式內延後匯入；resolver 以 `isinstance(engine, ValhallaClient)` 接收 engine（`ValhallaClient` 由 `moto_copilot.routing` 套件匯入），不自己建立 client。`load_backend` 新增 keyword `route_transport=None`（None → 真的 `https_transport`；測試注入 transport）。**C-2 (a)**：Executor 的讀法正確，寫定為 CL-CONF-17。**C-2 (b)**：`live` 模式**接受**出發錨點作為起點並送出它的座標（CL-CONF-18）：`DESIGN.md` §4 已寫明「起點在住家附近時，改用出發錨點（代替住家作為起點的公開地標）」，H-2 判定 3.2 第 3 項也把「以出發錨點代替住家」列為請求的組成；§6.7 的「只用公開地標的錨點」依此讀，不衝突。目前沒有任何 work item 被授權以真實錨點送出 `live` 請求（W-LIVE-2 只用 Snapshot Mode、`start_anchor` null），所以**現在不需要 acceptor 的決定**；之後若有 work item 要以真實錨點送出，由該 work item 依 RB-7 交 acceptor 確認（TI-CONF-LIVE-RUN）。**C-2 (c)**：resolver 新增 keyword-only 的 `clock`，後端傳入自己的 clock，同一個 clock 也給 `ValhallaClient`（CL-CONF-19）。**C-3**：授權並要求在 `tests/test_routing_transport.py` 新增一個 autouse fixture，以假時鐘的 `RequestThrottle` 取代模組的 `THROTTLE`（節流仍在路徑上，CL-CONF-20）。**C-4**：`routing/valhalla.py` 不修改；揭露交 SPEC-DOC v3（TI-CONF-UA-DOC）。CONF-7 以本 record 第 6 節的契約**續做** AC(3)～(5)。在 OC-1 boundary 內；不改變 accepted 語義；不需要 acceptor；沒有 escalation |

## 1. 問題

Executor 依 SPEC-CONF v1 開始 CONF-7，完成並 commit 了 DD-CONF-17 (1)、(2)（`b16c15b`，基線 `8cb01ed`：`routing/http_transport.py` 的 `RequestThrottle` 與 `WIRE_USER_AGENT`、新檔 `tests/test_routing_throttle.py`、`tests/test_routing_transport.py` 的一個 User-Agent 斷言），AC(1)、(2)、(6)、(7) 的對應部分自我驗證 PASS。DD-CONF-17 (3)～(5)（AC(3)、(4)、(5)）沒有開始，worklog §9 回報：

- **C-1（阻擋）**：§6.7 檔表以外的四個既有測試固定了 CONF-7 之前的狀態。
- **C-2（語義）**：(a) `live` 請求的位置順序；(b) 出發錨點的座標會送往 Valhalla，與 §6.7 的 H-2 文字是否衝突；(c) 30 天重用窗口的「現在」由誰提供。
- **C-3（觀察）**：真的節流使 `tests/test_routing_transport.py` 由約 1.6 秒變成 48～60 秒。
- **C-4（觀察）**：`routing/valhalla.py` 的 `USER_AGENT = "route-client/1.0"` 與模組說明；E1／E2 腳本在 HEAD 重跑時的行為。

## 2. C-1：檔表以外的既有測試，與 engine 的接法（CL-CONF-16）

### 2.1 事實

- `product/resolver.py` 的建構式在 `engine is not None` 時丟出 `ValueError("ProductResolver takes no routing engine before CONF-7 (DD-CONF-17)")`；`data_mode == "live"` 一律 `routing_unavailable`。`get_route` 的一般模式需要 `isinstance(client, ValhallaClient)`、各方向的 `positions`，並以 `now`（預設為目前的 +08:00 時間）判定 30 天重用。
- `moto_copilot.routing` 套件匯出 `ValhallaClient`（`routing/__init__.py`）；匯入它不會載入 `http_transport`（`http_transport.py` 的說明：「no other module of the package imports it … A caller that needs the real transport imports `moto_copilot.routing.http_transport` explicitly」；`tests/test_routing_store.py` 只掃描 `routing` 套件內的匯入）。
- `tests/test_product_resolver.py`：
  - `test_ac4_a_resolver_takes_no_engine_before_conf7`：`object()`、`eng.FakeEngine()`（transport 的替身，**不是** `ValhallaClient`）、`"engine"` → `ValueError`，訊息逐字是上面那句。
  - `test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes`：`resolver.py` 的 `ast.Name`／`ast.Attribute` 不得含 `ValhallaClient`、`client`（`get_route(..., client=...)` 的 keyword 是 `ast.keyword`，不在掃描內；`from ..routing import ValhallaClient` 的名稱是 `ast.alias`，也不在內；`isinstance(engine, ValhallaClient)` 的 `ValhallaClient` 是 `ast.Name`，會被擋）。
  - `_dd_conf_1_violations` 允許 `moto_copilot.routing`，拒絕 `routing.valhalla`、`routing.http_transport`；`python -I` 匯入 `moto_copilot.product.resolver` 之後不得有 `moto_copilot.routing.http_transport`。
  - `repr` 的斷言（第 785、803～807 行）固定了 `ProductResolver(anchors=…, places=…, held_gpx=…, start_anchor=…)` 的全文。
- `tests/test_product_backend.py`：`test_be1_the_other_methods` 斷言 `live_routing is False`；`test_dd_conf1_the_new_modules_import_only_what_they_may` 對 `keys.py`、`backend.py`（`ast.walk`，含函式內的匯入）要求只能匯入 `ALLOWED_PREFIXES`（沒有 `moto_copilot.routing`），且不得匯入 `routing.valhalla`、`routing.http_transport`。
- **Executor 沒有列出的**：`tests/test_app_product_entry.py`（CONF-5）以 `load_backend` 建立真的 `ConfiguredBackend`，並固定 `live_routing` 是 False 時的畫面：`two_plans`（`test_ac3_a_one_way_and_a_round_trip_plan_end_to_end`、`test_ac3_ac2_ac1_through_main_config` 使用；第 378 行 `TX_CONF_SNAPSHOT_ONLY` 恰好一次、第 387 行 `data_mode == "snapshot"`）、`test_ac6_the_switch_is_fixed_on_with_the_snapshot_only_note`、`test_ac6_snapshot_missing_is_followed_by_the_note_and_ac10_the_entry_is_named`。`app/mtc_app/form.py` 的 `init_defaults` 在 `live_routing` 不是 False 時，Snapshot Mode 開關的預設值是 False（`K_SNAPSHOT: fixed`），所以只把 `live_routing` 改成 True，這些端到端測試會以 `live` 模式規劃（網路守衛會擋下連線，但測試的前提已經不同）。這是本 DA 在 §6.5／§6.7 的遺漏，不是 Executor 的錯。
- `tests/test_product_components.py` 的 `_dd_conf_1_violations` 只用在 `__init__`、`files`、`config`、`components`，`python -I` 的檢查只匯入這三個模組；`tests/test_app_backend.py` 的 E-8 只掃描 `app/` 的檔：**兩者不受影響**（本 DA 讀過該段程式）。`tests/test_product_route_tools.py`、`tests/test_product_cli.py` 沒有掃描 `backend.py` 的匯入，也沒有檢查 `ssl`、`http.client`。

### 2.2 考慮過的做法

| 問題 | 做法 | 判斷 |
| --- | --- | --- |
| 真的 transport 在哪裡匯入 | (a) `backend.py` 在一個函式內延後匯入 `from ..routing.http_transport import valhalla_client` | **採用**。與 `planner.llm` 只在 `_make_planner` 中匯入同一個做法；`import moto_copilot.product.backend` 照舊不載入網路模組；`app/main.py` 不需要修改（CL-CONF-11 固定了它） |
| | (b) `backend.py` 在模組層匯入 | 拒絕：任何匯入後端的程式（CLI、AppTest）都載入 `http.client`、`ssl`，違反 `http_transport.py` 的「明確匯入」約定 |
| | (c) 由 `app/main.py` 建立 engine 再傳入 | 拒絕：`app/` 不在 §6.7 檔表，`main.py` 的匯入被 CL-CONF-11 與 R-41-1 固定；DD-CONF-1 讓 `app/` 不接觸路線引擎 |
| | (d) 在 `resolver.py` 中建立 | 拒絕：resolver 的守衛（不建立 client、不載入 `http_transport`）是 CONF-2 的證據 |
| resolver 怎麼辨識 engine | (a) `isinstance(engine, ValhallaClient)`，`ValhallaClient` 由 `moto_copilot.routing` 匯入 | **採用**。與 `get_route` 自己的核對相同；resolver 只接收、不建立 |
| | (b) duck typing（有 `route`、`status`） | 拒絕：`get_route` 仍要求 `ValhallaClient`，錯的物件會在規劃時才變成 `routing_unavailable`，不如建構時拒絕 |
| | (c) 以別名匯入繞過名稱守衛 | 拒絕（Executor 也沒有這樣做）：那是規避守衛 |
| 測試怎麼注入 transport | `load_backend(..., route_transport=None)`：None → 真的 transport；給了 → `ValhallaClient(route_transport, …)` | **採用**。DD-CONF-17 (6)「測試只用注入的 transport」；`app/main.py` 照舊不給 → 真的 transport；`test_app_product_entry.py` 的 `via_main` 包裝以原本的 keyword 呼叫 `load_backend`，新的 keyword 有預設值，不受影響 |
| CONF-5 的畫面測試 | (a) 在 `test_app_product_entry.py` 新增一個 autouse fixture，把 `ConfiguredBackend.live_routing` 固定為 False | **採用**。CONF-5 的 AC(3)、(6) 本來就是 DD-CONF-9 False 分支的證據（CONF-7 可以被放掉，D-44）；只新增一個函式，其他行不動；True 分支由 CONF-7 的新測試證明 |
| | (b) 逐一改寫三個測試與 `two_plans`，在規劃前把開關打開 | 拒絕：修改的行多，且失去 False 分支在真實後端上的證據（SCONF-AC7「沒有 CONF-7 時不能關閉」） |

### 2.3 CL-CONF-16：規則

1. **`ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None, clock=None)`**：`engine` 是 None 或 `isinstance(engine, ValhallaClient)`（`ValhallaClient` 由 `from ..routing import …` 取得）；其他 → `ValueError("ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)")`。resolver 不建立 client、不匯入 `routing.valhalla` 或 `routing.http_transport`、不持有 transport；`repr` **不變**（不顯示 engine 或 clock）。`clock` 見 CL-CONF-19。
2. **`load_backend(config_path, *, env_file=None, client_factory=None, clock=None, route_transport=None)`**：`route_transport` 不是 None 而且不 callable → 在函式開頭以固定訊息的 `TypeError` 拒絕（與 `client_factory` 的核對同一處、同一形式）。設定檔合格時建立**一個** engine：`route_transport` 是 None → 私有函式（例如 `_make_engine`）在函式內 `from ..routing.http_transport import valhalla_client`，回傳 `valhalla_client(clock=<後端的 clock>)`；不是 None → `ValhallaClient(route_transport, clock=<後端的 clock>)`（`ValhallaClient` 由 `from ..routing import ValhallaClient` 取得）。`<後端的 clock>` 是 `clock or _default_clock`。設定檔不合格時不建立 engine（也不匯入 `http_transport`）。`ConfiguredBackend` 新增 slot `_engine`（建構式的 keyword `engine=None`）；`live_routing = True`（類別屬性，DD-CONF-17 (5)）；`new_context` 以 `ProductResolver(…, self._plan_holder(), self._engine, start_anchor=profile.start_anchor, clock=self._clock)` 建立 resolver——每一次 `new_context` 共用同一個 engine。建立 engine 不送出任何請求。模組說明中「`live_routing` is False」與「Nothing here … opens a network connection」改寫為實際的行為（連線只在 `live` 規劃時由 engine 的 transport 建立）。
3. **`app/main.py` 不修改**：它呼叫 `load_backend(path, env_file=ENTRY_ENV_FILE)`，得到使用真的 transport 的 engine。
4. **§6.7 的檔表增列**（只限下列範圍；函式名稱不改，修改處加一行註解引用 CL-CONF-16）：
   - `tests/test_product_resolver.py::test_ac4_a_resolver_takes_no_engine_before_conf7` 的本體：`object()`、`eng.FakeEngine()`、`"engine"` → `ValueError`，訊息逐字等於第 1 項的新訊息；`engine=None` 照舊可以建立；`eng.ValhallaClient(eng.FakeEngine())`（不改 import 行，經 `test_routing_engine` 模組取得）可以建立，且建立時該 `FakeEngine` 沒有任何呼叫。
   - `tests/test_product_resolver.py::test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes` 的本體：禁止的名稱集合拿掉 `ValhallaClient`、加上 `valhalla_client`、`https_transport`、`http_transport`（`client` 照舊禁止）；另外斷言 `resolver.py` 中每一個 `id == "ValhallaClient"` 的 `ast.Name` 都是某個 `isinstance(...)` 呼叫的第二個引數（至少一個），而且沒有任何 `func` 是 `ValhallaClient` 的 `ast.Call`。
   - `tests/test_product_backend.py::test_be1_the_other_methods` 的本體：只把 `backend.live_routing is False` 改為 `backend.live_routing is True`。
   - `tests/test_product_backend.py::test_dd_conf1_the_new_modules_import_only_what_they_may` 的本體：**只對 `backend.py`** 額外允許恰好兩個模組名稱 `moto_copilot.routing` 與 `moto_copilot.routing.http_transport`；`moto_copilot.routing.valhalla` 與其他 `moto_copilot.routing.*` 照舊拒絕；`keys.py` 的規則一字不改。模組常數 `ALLOWED_PREFIXES`、`LLM_ALLOWED` 與其他函式不改。
   - `tests/test_app_product_entry.py`：**只新增一個** autouse fixture 函式（例如 `snapshot_fixed_formal_entry(monkeypatch)`），本體是 `monkeypatch.setattr(B.ConfiguredBackend, "live_routing", False)`，docstring 寫明「CONF-5 的測試是 DD-CONF-9 False 分支的證據；True 分支在 `tests/test_product_live_routing.py`（CL-CONF-16）」。其他函式、常數、匯入、模組說明都不改；LF 照舊。
5. **不增列**：`tests/test_product_components.py`、`tests/test_app_backend.py`、`tests/test_product_cli.py`、`app/` 的任何檔、`routing/valhalla.py`、`product/__main__.py`。CL-CONF-15 第 4 點照舊：`tests/test_product_cli.py` 必須照舊通過（`_staged` 不修改）。實作中若有本項以外的既有測試失敗，停止並回報，不自行修改。

## 3. C-2：`live` 請求（CL-CONF-17、CL-CONF-18、CL-CONF-19）

### 3.1 (a) 位置的順序（CL-CONF-17）

事實：`EngineRouteRequest.positions` 由呼叫者給各方向的位置，回程不由去程推得（CL-R1-5，`routing/source.py` 的說明）；`DESIGN.md` §4：來回行程是「同一組起訖與途經點的去程與回程」、各送一次請求；DD-CONF-7 (5) 的 WP-1 回程是途經點的反向；DD-CONF-7 (6)、CL-CONF-2 (1)：公路目的地在請求中的位置是**進入端**的錨點，公路代號本身的錨點只作為 `request_key` 的定義；E1（`run_e1.py` `_engine_request`）與 CONF-5 的測試（`test_app_product_entry.py` `store_round_trip`）的角色是 `origin`、`destination`，回程的第一個位置保留 `destination` 的角色。

裁決：**Executor 的讀法正確**。規則：

1. 去程：起點、依序的途經點、目的地；來回時另有回程：目的地、反向的途經點、起點。單向只有去程。方向的集合等於 `routing` 的 `LEG_DIRECTIONS[trip_type]`。
2. 每個位置是 `{"ref_id", "role", "lat", "lon"}`：地標 → 它自己的代號與錨點；公路目的地 → `entry_ref_id` 與它的錨點；出發錨點 → 它的代號與錨點（CL-CONF-18）。`role` 是該地點在請求中的角色：`origin`、`via`、`destination`（回程照舊，不互換）。`lat`、`lon` 是錨點檔的原值（送出時由 `position_from` 轉成浮點數；`definitions` 照舊保留原值，CL-CONF-2 (2)）。
3. 送出的座標只來自被引用的代號的錨點；公路代號本身的錨點不送出。代號、角色、名稱不送出（`valhalla.py` 只送 `lat`、`lon` 與位置類型，CL-R1-5）。
4. Snapshot Mode 與目標 GPX 的路徑**不變**：Snapshot Mode 的 `EngineRouteRequest` 照舊不帶 `positions`（CONF-2 的測試不變）。

### 3.2 (b) 出發錨點的座標送往 Valhalla（CL-CONF-18）

事實：

- `DESIGN.md` NFR2：「對路線服務與地名查詢的請求只使用公開地標」；§4 路線工具（第 308 行）：「對路線服務的請求只使用公開地標；起點在住家附近時，改用**出發錨點（代替住家作為起點的公開地標）**」；§4 的路線工具表：輸入是「起點或出發錨點、途經點、`trip_type`」；NFR2 與 §5：「從住家或出發錨點出發的路線與路線快照不進版控」。
- H-2 判定 3.2 第 3 項：「路線與地名請求的組成（只用公開地標、以出發錨點代替住家）」。§6.7 的「送往第三方的路線請求只用公開地標的錨點」是這一項的摘要。
- CL-CONF-1 已讓起點可以是 Profile 的出發錨點（Snapshot Mode）。D-49 授權的是**產品功能**為新行程向 Valhalla 取得路線；`derivation-w-live-2.md` 第 2 項：W-LIVE-2 只用 Snapshot Mode，D-49 沒有授權 W-LIVE-2 送出請求；W-LIVE-2 的 Rider Profile `start_anchor` 是 null（run record 事件 404）。
- 程式無法判斷一個錨點是不是公開地標：錨點檔由呼叫者提供（DD-CONF-3 (2)），放在 W-LIVE-2 依 RB-7 列出的明確路徑（TI-KB-ANCHOR、TI-CONF-LIVE2-FILES）。

考慮過的做法：

| 做法 | 判斷 |
| --- | --- |
| (A) `live` 接受出發錨點作為起點（與 Snapshot Mode 相同的 CL-CONF-1 規則），它的座標作為去程的第一個、回程的最後一個位置送出 | **採用**。這正是 `DESIGN.md` §4 已接受的設計：出發錨點的用途就是代替住家、作為送給路線服務的起點；H-2 的組成規則明列它。§6.7 的「公開地標」在本專案的定義下包含扮演這個角色的出發錨點 |
| (B) `live` 只接受詞彙表的地標，出發錨點 → `routing_unavailable` | 拒絕：與 §4「起點在住家附近時改用出發錨點」的設計相反，使從住家一帶出發的行程永遠不能取得新路線；隱私的界線已由「出發錨點是公開地標」這個資料規則承擔 |
| (C) 出發錨點只能用 Snapshot Mode | 拒絕：同 (B)；而且 Snapshot Mode 的快照也只能由某次請求建立 |

兩種做法的後果雖然不同，但已接受的設計文字直接決定了答案，不是 E-DA/D1 的「現有證據無法裁決」。

規則：

1. `live` 中出發錨點的接受條件與 CL-CONF-1 完全相同（只能是起點、代號等於建構時給的、`entry_ref_id` 是 null、錨點檔有它）；其他情形照舊 `routing_unavailable`、不送出請求。
2. 由它出發的新快照只寫入設定的快照資料夾（呼叫者的路徑；測試是 `tmp_path`），不進 git（NFR2）。快照不可變、不覆寫既有檔（`DESIGN.md` §4），所以寫入不會改動 E2 或其他已保存的快照。
3. **出發錨點必須是公開地標**是錨點檔的資料規則：組裝錨點檔的人負責；Agent 的 work item 使用的錨點檔依 RB-7 由 acceptor 以明確路徑確認（TI-CONF-LIVE2-FILES）。
4. **TI-CONF-LIVE-RUN**（新）：目前沒有任何 work item 被授權以真實錨點送出 `live` 請求。之後若有 work item 要在產品中以真實錨點（含出發錨點）送出路線請求，該 work item 的 derivation 必須列出會送出的地點與錨點檔的明確路徑，交 acceptor 依 RB-7(3) 與 D-21 的形式確認；確認之前不送出。acceptor 自己操作產品時不在此限（那是 acceptor 自己的動作）。
5. **不需要現在問 acceptor**：CONF-7 的程式與測試只用合成錨點與注入的 transport，不送出任何真實內容；送出真實出發錨點的時點與範圍由第 4 項承擔。

### 3.3 (c) 30 天重用的「現在」（CL-CONF-19）

事實：`get_route(…, now=None)` 以目前的 +08:00 時間判定重用（`find_reusable`：`0 <= now − 取得時間 <= 30 × 24 小時`，取得時間晚於 `now` 的快照不重用）；新快照的取得時間來自 `ValhallaClient` 的 clock（`EngineReply.received_at`）。後端有 `self._clock`（注入的或 `_default_clock`）；resolver 沒有時鐘。

做法：(a) resolver 收 keyword-only `clock`，後端傳入自己的 clock，同一個 callable 也給 engine——**採用**（重用窗口與快照的取得時間用同一個時鐘，測試可以決定）；(b) 讓 `get_route` 用預設的目前時間——拒絕：測試無法決定，且與後端注入的時鐘不一致；(c) 以 `PlanContext.now` 建立 resolver——拒絕：`PlanContext.now` 是規劃開始的時刻，追問之後的 `continue_plan` 可能晚很多，而且 engine 的取得時間仍用另一個時鐘。

規則：

1. `clock` 是 None 或 callable；其他 → 建構時固定訊息的 `TypeError`（例如 `"ProductResolver clock must be callable or None"`）。
2. 只有 `live` 而且有 engine、地點都合格時才呼叫 `clock()`，每次 `__call__` 至多一次，結果以 `get_route(request, store=store, client=engine, now=<結果>)` 傳入；`clock` 是 None → `now=None`（`get_route` 的預設）。Snapshot Mode、目標 GPX、地點不合格、沒有 engine 時**不呼叫** `clock`。resolver 不核對 `clock()` 的值（`find_reusable` 要求有時區，錯的值照 `get_route` 的行為丟出，經 `planner.run._resolve` 成為 `routing_unavailable`，DD-PLN-5）。
3. 後端以 `clock=self._clock` 建立 resolver，並以同一個 callable 作為 engine 的 clock（CL-CONF-16 第 2 項）。

## 4. C-3：`tests/test_routing_transport.py` 的節流（CL-CONF-20）

事實：該檔的測試連續呼叫真的 `https_transport`（stand-in 連線），現在每兩次請求之間真的等待約 1 秒；拿掉節流的突變 M1 下該檔 65 passed（1.61 秒），表示它的斷言不依賴節流的時間。`https_transport` 每次呼叫時查模組的 `THROTTLE`。真的 `THROTTLE`（`time.monotonic`、`time.sleep`、1 秒）由 `tests/test_routing_throttle.py::test_ac1_the_module_throttle_uses_the_real_clock_and_one_second` 固定。

裁決：**授權並要求**在 `tests/test_routing_transport.py` **只新增一個** autouse fixture 函式：以 `monkeypatch.setattr(http_transport, "THROTTLE", http_transport.RequestThrottle(clock=…, sleep=…))` 換成假時鐘的節流——`sleep(s)` 把假時鐘往前推 `s`（不忙等、不真的等待）；節流仍在每一次 `https_transport` 的路徑上（**不是**停用）。該檔的其他函式、常數與 `b16c15b` 改過的那一個斷言之外的行都不改。理由：完整 pytest 已超過 10 分鐘，這 50 秒沒有提供額外的證據；真的節流另有專門的測試。不授權在其他檔做同樣的事。

## 5. C-4：client 層的 User-Agent 與 E1／E2 腳本（TI-CONF-UA-DOC）

事實：`valhalla.py` 的 `USER_AGENT = "route-client/1.0"` 是 client 交給 transport 的 header；`http_transport._headers` 以 `WIRE_USER_AGENT` 取代它後送出。`valhalla.py` 說明的「`USER_AGENT` … holds no … project name」字面上仍成立，但讀者可能誤以為線上送出的是它。`tests/test_routing_engine.py:308` 固定該常數。`DESIGN.md` §12（第 1702 行）把「通用的 User-Agent」與請求頻率記為已知的偏離，並寫明之後的識別資訊由專題負責人決定（TI-LIC-UA）。E1 Lite、E2 的資料取得是在它們的凍結 commit 上進行的；它們的程式在 HEAD 上若送出真實請求，會帶 `WIRE_USER_AGENT` 並被節流（這是符合使用條件的行為），而且任何真實請求本來就需要另外的網路授權。

裁決：

1. **`routing/valhalla.py` 不修改**（不在 §6.7 檔表；常數與說明對 client 層仍正確；修改它不改變任何線上行為，只增加 R1 的範圍）。
2. **TI-CONF-UA-DOC**（新，owner DA，SPEC-DOC v3）：(a) `DESIGN.md` §12 的 User-Agent 列改為現況：自 `b16c15b` 起產品送出的 User-Agent 是 D-49 的專案名稱與公開 repo 網址，每個主機的請求之間至少 1 秒、依序送出；E1、E2 的路線取得是在節流之前、以通用名稱送出的歷史事實照舊揭露。(b) `routing/valhalla.py` 的 `USER_AGENT` 是 client 層的值、線上的值由 `http_transport` 決定——寫在 `DESIGN.md` §9.7 或由之後修改 `routing/` 的 work item 在 `valhalla.py` 的說明加一句指向 `http_transport.WIRE_USER_AGENT`（不是必要條件）。(c) E1、E2 的重現以凍結 commit 為準（與 TI-CONF-E2-VERIFY 一起寫明）；在 HEAD 上重跑 `experiments/` 的取得步驟會帶新的 User-Agent 並被節流，且需要另外的網路授權。CONF-7 放掉時（D-44），(a)～(c) 照舊適用（`b16c15b` 保留）。
3. **TI-CONF-LIVE-DOC**（新，owner DA，SPEC-DOC v3；CONF-7 結案時才適用）：`README.md` 與 `DESIGN.md` 的隱私與執行說明寫明——`live` 模式把被引用的地標與出發錨點的座標（不含名稱、代號）送往 FOSSGIS e.V. 營運的公開 Valhalla 服務；出發錨點應是公開地標（`DESIGN.md` §4）；新的快照寫入設定的快照資料夾、不進 git；30 天內同一個請求重用快照。不得宣稱檔案或座標只留在使用者的電腦上。

## 6. 續做的契約（CONF-7 cycle 1 的剩餘部分）

CONF-7 尚未進入 R1；以下是 Executor 續做的契約，與 Issue #88、§6.7、DD-CONF-17、CL-CONF-1～20 一起適用。Issue 內文不修改；CL-CONF-16～20 經 `derivation-spec-conf.md` §23 生效（前例 CL-CONF-10～15）。

### 6.1 可以修改的檔

| 檔 | 範圍 |
| --- | --- |
| `src/moto_copilot/product/resolver.py` | CL-CONF-16 第 1 項、CL-CONF-17、CL-CONF-18、CL-CONF-19；模組說明的第 4 點（`live`）與「Nothing here writes a file …」改寫為實際行為（`live` 時新的快照由 `get_route` 經 `SnapshotStore.put` 寫入；resolver 自己不寫檔、不開連線） |
| `src/moto_copilot/product/backend.py` | CL-CONF-16 第 2 項、CL-CONF-19 第 3 項；`_staged` 與 `read_target_gpx`、`_plan_holder` 不改（CL-CONF-15） |
| `src/moto_copilot/routing/http_transport.py` | 不需要再修改；若需要，停止並回報 |
| `tests/test_product_live_routing.py`（新） | 第 6.2 節 |
| `tests/test_product_resolver.py`、`tests/test_product_backend.py`、`tests/test_app_product_entry.py` | 只限 CL-CONF-16 第 4 項列出的範圍 |
| `tests/test_routing_transport.py` | 只限 CL-CONF-20 的一個新 fixture（`b16c15b` 的一個斷言照舊） |
| worklog `issue-88.md` | 追加新節（不改寫既有各節），列出 AC → 測試、每一個修改的既有斷言與新增的 fixture、突變、驗證 |

其他檔一律不改（§6.0）。

### 6.2 每個 AC 的做法（`tests/test_product_live_routing.py`，除非另註）

共通：合成資料依 §6.0（緯度 10、經度 20 附近的合成座標，2030 年的合成時刻，「合成」開頭的地名）；快照資料夾一律在 `tmp_path`；engine 是 `ValhallaClient(<transport 替身>, clock=…)`，transport 替身可以沿用 `tests/test_routing_engine.py` 的 `FakeEngine`、`reply`、`route_body`、`trace_body`（匯入既有的測試模組可以，不修改它們）；模組有 autouse 的網路守衛（`socket.socket`、`socket.create_connection`、`socket.getaddrinfo` 都拋出例外），AppTest 的部分使用 `tests/app_support.py` 既有的守衛 fixture。

- **AC(3)**：
  - (3a) 重用：以 resolver 在 `live`、clock = T 規劃一次（engine 收到每個方向一次 `route`、一次 `trace_attributes` 與一次 `status`，新的快照寫入 `tmp_path`）；再以一個沒有任何回覆的 `FakeEngine` 與 clock = T＋29 天規劃同一個請求 → 得到同一個 `snapshot_id`，該 engine 沒有任何呼叫。
  - (3b) 過期：clock = T＋31 天 → engine 被呼叫、快照資料夾有新的檔，既有檔的位元組不變；`ResolvedRoute.snapshot` 等於 `store.load(route.snapshot_id)`。
  - (3c) 引擎失敗：有一個過期的快照，engine 拋出 `TransportError`（以及另一例：非 200 的回覆）→ `RouteFailure`（代碼依 `get_route`，例如 `routing_unavailable`），不是過期的快照；快照資料夾的檔案集合不變。
  - (3d) 請求的內容（CL-CONF-17、CL-CONF-18）：單向、來回、兩個途經點、公路目的地（進入端）、出發錨點作為起點，各一；每一個 `route` 請求的 `locations` 的 `(lat, lon)` 序列逐一等於 CL-CONF-17 的期望（回程是反向）；公路代號本身的錨點不出現在任何請求中；每一個請求本文的位元組不含任何代號、名稱或角色字串。
  - (3e) 以 `planner.run.start_plan`、腳本化的 Planner 與合成的 `PlanContext`（resolver 有 engine、`data_mode = "live"`）跑一次：PlanResult 通過 `plan.validate_plan_response`，`adopted_conditions["data_mode"] == "live"`；CR-R3 的標示依 SPEC-PLN／SPEC-APP 既有的規則（本 Ticket 不修改 `plan/`、`planner/`、`app/`），worklog 寫明它對應的欄位與值；若 CR-R3 要求的標示需要修改這些檔，停止並回報。
  - (3f) Snapshot Mode 與目標 GPX：有 engine 與一個一被呼叫就拋出例外的 clock 時，結果與沒有 engine 時相同，engine 與 clock 都沒有被呼叫（CL-CONF-19 第 2 項）。
- **AC(4)**：`live`、有 engine：起點、目的地、途經點、公路的進入端、公路代號本身各自沒有錨點；不在詞彙表；出發錨點沒有給、代號不同、出現在目的地或途經點 → `routing_unavailable`，engine 沒有任何呼叫、clock 沒有被呼叫、快照資料夾不變。
- **AC(5)**：
  - 後端：`load_backend(<tmp 設定>, env_file=None 或 tmp 的 .env, client_factory=…, clock=…, route_transport=<替身>)` → `live_routing is True`；兩次 `new_context` 的 resolver 持有**同一個** engine（`is`），engine 的 transport 是注入的替身；不給 `route_transport` 時 engine 的 transport 是 `http_transport.https_transport`（只比對物件，不送出請求）；`route_transport` 不 callable → `TypeError`；設定檔損壞 → 沒有 engine。
  - 畫面：以 `tests/app_support.py` 的 `STUB` 與 `stub_test`（`test_app_product_entry.py` 的做法）放入上面的後端：Snapshot Mode 的開關 `proto.disabled is False`；沒有 TX-CONF-SNAPSHOT-ONLY；把開關設為 False 再執行 → 仍是 False（可以切換）。不需要在畫面上以 `live` 規劃。
- **AC(6)**：本檔與 `tests/test_routing_throttle.py` 的全部測試都在網路守衛下通過；一個測試證明守衛有效。
- **匯入與守衛**（本檔）：AST：`backend.py` 中 `routing.http_transport` 的匯入恰好一個，是相對的 `ImportFrom`、名稱只有 `valhalla_client`、位在函式之內（不在模組層）；`resolver.py` 沒有 `routing.valhalla`、`routing.http_transport` 的匯入；`python -I` 子行程匯入 `moto_copilot.product.backend` 之後 `sys.modules` 沒有 `moto_copilot.routing.http_transport`。
- **其他**：resolver 的 `clock` 不 callable → `TypeError`；`repr` 不含座標、名稱或代號，且與 CONF-2 的斷言相同；錯誤訊息不含座標或名稱；新檔 LF。

### 6.3 新增的突變（repo 外的暫存副本，做法同 worklog 第 7 節）

| # | 突變 | 必須抓到的測試 |
| --- | --- | --- |
| N1 | `live` 有 engine 時仍回傳 `routing_unavailable` | AC(3a) |
| N2 | `live` 改用 `snapshot_mode=True` | AC(3b) 或 (3c) |
| N3 | 回程的位置與去程相同（不反向） | AC(3d) |
| N4 | 公路目的地送出公路代號本身的錨點 | AC(3d) |
| N5 | resolver 不傳 `now`（忽略 clock） | AC(3a)（2030 年的快照晚於目前時間而不重用） |
| N6 | 地點不合格時仍呼叫 engine（或先呼叫 clock） | AC(4) |
| N7 | `live` 不接受出發錨點 | AC(3d) 的出發錨點案例 |
| N8 | resolver 接受任何 engine（拿掉 `isinstance`） | `test_ac4_a_resolver_takes_no_engine_before_conf7` |
| N9 | 後端每次 `new_context` 建立新的 engine | AC(5) 的 `is` |
| N10 | 後端的預設 transport 不是 `https_transport`（例如永遠拒絕的替身） | AC(5) 的預設 transport |
| N11 | `live_routing = False` | AC(5) 的畫面與 `test_be1_the_other_methods` |
| N12 | `http_transport` 的匯入移到 `backend.py` 的模組層 | 匯入的 AST 與 `python -I` 檢查 |
| N13 | 引擎失敗時改用過期的快照（resolver 在 `RouteFailure` 後以 Snapshot Mode 重選） | AC(3c) |

M1～M12 不需要重做（`http_transport.py` 不再修改）；若修改了它，M1～M12 全部重做。

### 6.4 驗證

1. TDD：新測試先失敗再實作（記錄紅燈）。
2. 目標測試：`tests/test_product_live_routing.py`、`test_product_resolver.py`、`test_product_backend.py`、`test_app_product_entry.py`、`test_product_cli.py`、`test_routing_throttle.py`、`test_routing_transport.py`、`test_routing_engine.py`、`test_routing_store.py`、`test_product_components.py`、`test_product_route_tools.py`、`test_app_backend.py`、`test_planner_pln5.py`、`test_app_page.py`、`test_app_results.py`；記錄 `tests/test_routing_transport.py` 單獨執行的時間（預期回到數秒）。
3. 完整 pytest（在位元等於 HEAD 的 checkout 上；不與突變同時執行，以免時間失真），最後一行記入 worklog。
4. §6.0 的邊界指令：`git diff --stat 8cb01ed..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數是 0；`git diff --name-only 8cb01ed..HEAD` 只含第 6.1 節的檔。
5. 不連網、不呼叫任何 API、不執行 `experiments/`、不讀 `data/` 或 `.env`。

## 7. R1 必須做的核對

1. **檔案範圍**：`git diff --name-only 8cb01ed..<subject>` 只含第 6.1 節的檔與 worklog；`tests/test_product_resolver.py`、`tests/test_product_backend.py` 的差異只落在 CL-CONF-16 第 4 項列出的四個函式本體內；`tests/test_app_product_entry.py` 只多出一個 fixture 函式；`tests/test_routing_transport.py` 只有 `b16c15b` 的一個斷言與 CL-CONF-20 的一個 fixture。沒有雜湊或允許清單固定這些檔（本 DA 以 Grep 確認 `tests/` 中沒有引用 `test_app_product_entry` 的固定；R1 自行再核對）。
2. **後端**：`http_transport` 只在 `backend.py` 的一個函式內匯入；預設路徑是真的 `https_transport`、注入路徑是 `ValhallaClient(route_transport, clock=…)`；engine 每個後端一個；`app/main.py` 沒有修改；設定檔損壞時不建立 engine。
3. **resolver**：`ValhallaClient` 只出現在 `isinstance` 的第二個引數；位置的順序、角色與座標符合 CL-CONF-17；出發錨點只能是起點（CL-CONF-18 第 1 項）；`clock` 只在 CL-CONF-19 第 2 項的條件下呼叫；`repr` 不變；Snapshot Mode 的請求照舊沒有 `positions`。
4. **H-2**：請求本文只有 `lat`、`lon`、位置類型與固定的路線參數；測試、fixture 與 worklog 的座標、時刻都是合成的；新快照只寫入 `tmp_path`。
5. **AC(3)～(6)** 的測試存在、名稱對應 worklog 的 AC 表、在網路守衛下通過；reviewer 自行重跑至少 N1、N3、N5、N8、N10、N12，並可另做突變。
6. **CONF-5 的證據**：`tests/test_app_product_entry.py` 的全部測試在新的 fixture 下照舊通過，且仍斷言 False 分支（開關固定、TX-CONF-SNAPSHOT-ONLY）；`tests/test_product_cli.py` 照舊通過（CL-CONF-15 第 4 點）。
7. **完整 pytest** 在位元等於 subject 的 checkout 上通過；`tests/test_routing_transport.py` 的時間回到數秒；`tests/test_routing_throttle.py::test_ac1_the_module_throttle_uses_the_real_clock_and_one_second` 照舊通過（真的節流仍被固定）。
8. **§6.0** 的邊界指令與私有檔計數；worklog 逐一列出修改的既有斷言與新增的 fixture。
9. **用語**：沒有把 `live` 的路線或快照寫成驗證過的道路主管機關資料；國道檢查不稱為獨立驗證（`DESIGN.md` §4）。

## 8. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義**（治理 §5.3 第 2 類）。CL-CONF-16 補正本 DA 在 §6.5、§6.7 遺漏的既有守衛與測試前提（規則本身是 DD-CONF-1、DD-CONF-9、DD-CONF-17 已寫定的內容）；CL-CONF-17 是 DD-CONF-7 (5)、(6)、CL-CONF-2 (1) 與 CL-R1-5 的直接組合；CL-CONF-18 依 `DESIGN.md` §4、NFR2 與 H-2 判定 3.2 第 3 項的既有文字；CL-CONF-19、CL-CONF-20 是實作與測試的細節。SPEC-APP、SPEC-PLN、SPEC-R1 的 phase acceptance 不重開；CONF-5 的結案不重開（它的測試只新增一個 fixture，斷言不變）。
- **Boundary**：在 OC-1 boundary 內（`derivation-spec-conf.md` §4 第 4 項；D-44、D-49）。CONF-7 的程式與測試不送出任何真實請求；送出真實內容的時點由 TI-CONF-LIVE-RUN 承擔。
- **acceptor**：**不需要**。理由見第 3.2 節第 5 項。D-44 照舊：12/11 結束時 CONF-7 未完成，R-3 依序放掉並揭露（§6.7 的揭露文字；`b16c15b` 的節流與 User-Agent 保留）。
- **Escalation：沒有。** E-DA/D1 不成立：C-1 的接法以既有的守衛與 `planner.llm` 的前例決定；C-2 (b) 的兩種做法後果不同，但 `DESIGN.md` §4 的文字直接決定答案；C-2 (c) 以「同一個時鐘」決定。E-DA/D2 不成立：本 DA 對這些問題沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 9. 受影響的 work items 與 evidence

- **CONF-7（#88）**：依第 6 節續做 AC(3)～(5)；之後 R1（第 7 節）。
- **CONF-5（#86）**：已結案；`tests/test_app_product_entry.py` 新增一個 fixture，它的 evidence 仍是 DD-CONF-9 False 分支的證據；不重開。
- **CONF-6（#87）**：`tests/test_product_cli.py` 必須照舊通過（CL-CONF-15 第 4 點）。
- **W-LIVE-2**：不變（只用 Snapshot Mode；替代條件 (b)、(c) 依 `derivation-w-live-2.md` 第 5.3 節，CONF-7 的續做會修改 `product/resolver.py`、`product/backend.py`）。
- **SPEC-CONF 的 SIA**：核對 CL-CONF-16～20 與 TI-CONF-LIVE-RUN、TI-CONF-UA-DOC、TI-CONF-LIVE-DOC 的去處。
- **SPEC-DOC v3**：TI-CONF-UA-DOC、TI-CONF-LIVE-DOC（CONF-7 結案時）。
- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有對任何名為 `data` 或 `.env` 的路徑執行指令；沒有讀 repo 外的資料夾；沒有連網、沒有執行 `experiments/` 的腳本或任何測試；沒有修改程式或測試；沒有派工任何 subagent；不 commit（由 Orchestrator 核對並 commit）。

Decision: CONF-7 continues — C-1: four existing test bodies (resolver engine check and name guard, backend `live_routing` and import guard) plus one new autouse fixture in `tests/test_app_product_entry.py` pinning CONF-5's tests to `live_routing = False` are added to §6.7 (CL-CONF-16); the real transport is imported only inside one function of `product/backend.py` via `load_backend(..., route_transport=None)`, and the resolver accepts an engine only by `isinstance(engine, ValhallaClient)`; C-2: live positions are origin, vias, destination (entry anchor for a road) and the reverse for the return (CL-CONF-17), the start anchor is accepted as the live origin per `DESIGN.md` §4 and NFR2 with real-anchor runs gated by TI-CONF-LIVE-RUN (CL-CONF-18), and the resolver takes a keyword-only `clock` shared with the engine (CL-CONF-19); C-3: one fake-clock throttle fixture in `tests/test_routing_transport.py` is authorized and required (CL-CONF-20); C-4: `routing/valhalla.py` unchanged, disclosure via TI-CONF-UA-DOC; within the OC-1 boundary; no change to accepted semantics; no acceptor question; no escalation.
