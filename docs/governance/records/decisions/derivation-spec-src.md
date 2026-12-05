# Derivation record — SPEC-SRC：資料工具（預報、暮光終、加油站、路況事件）的取得（G-SRC）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-src`（v1，2026-11-28） |
| Spec | **SPEC-SRC v1**＝第 2 節引用的既有段落＋第 4 節的 DA 決定＋第 5 節的 Tickets 與 work items＋第 7 節的 Spec 層級驗收。v1 只含不依賴氣象署真實回應與加油站資料檔的部分；其餘由 v2 在 W-SRC-PROBE 之後 derive（第 4.1 節） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 66 第 (3)、(5) 項與事件 91 之後的派工（HEAD `7e6ad63`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37a` 接受 |
| 依據的 acceptor 決定 | `decision-20261127-acceptor-authorizations.md`：**D-3**（氣象署授權碼已由 acceptor 填入未追蹤的 `.env`；Agents 依指示在授權的 work item 中使用它取得預報，**網路請求只到氣象署**；不讀出、不印出、不複製其值）、**D-9**（G-SRC 的工具可以在 12/5 之後、E2 第二階段凍結（約 12/9）之前完成，CL-E2-16） |
| Lane | **Formal**（Spec＋Tickets）：多個 execution units 與依賴，並建立 W-CON-WX、W-VAL-R3、E2 的凍結資料與 W-APP-CONF 將依賴的介面（治理 §3.6-B、§3.6-C）。兩個需要網路的執行是 Lightweight work items（W-SRC-PROBE、W-SRC-STATIONS） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；不觸及 FM-6。v1 的三張 Ticket（SRC-1 氣象署 client、SRC-2 結構探測工具、SRC-3 路況事件）只用合成資料，**implementation-ready（Issue 建立後）**。預報、暮光終與加油站的解析與快照（SRC-4～SRC-6）**未 ready**：需要 W-SRC-PROBE 取得的真實回應結構（SB-4）與加油站資料檔，由 v2 derive。期限：全部在第二階段凍結（約 12/9）之前完成並經各自的 audit（D-9、CL-E2-16）。需要 acceptor 確認兩題（第 8 節）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款與既有介面

- OC-1 §2.1 第 1 項：Must 模組 `sources`；FR4（預報、民用暮光終）、FR5（加油站、路況）、NFR4（缺漏為 UNKNOWN）、NFR5（模擬資料有來源標記）。AB-5（至少一次以真實授權碼取得的預報回應紀錄，不含授權碼）、AB-6、AB-10 的部分。
- `DESIGN.md` §5 的來源表：中央氣象署預報（opendata.cwa.gov.tw API，需授權碼）；中央氣象署日出日沒（民用暮光終）；中油加油站資料（data.gov.tw dataset 6065，存成靜態快照；台塑不涵蓋）；路況事件情境檔（人工編寫，每筆帶 `source`：`simulated` 或 `real`）；交通部 TDX 是 Should（不做）。§4.1 的工具表；§4.2 規則 2、3、4。
- 已 phase-accepted 的介面（本 Spec 不重新定義）：SPEC-PLN 的 TL-1 `DuskInput`、TL-2 `StationInputs`、TL-3 `RoadEventsInput`、TL-5 與 CL-PLN-16；SPEC-VAL 的 FU-6（營業時段）；SPEC-RTE 的 FP-1（加油站欄位）與 CL-RTE-5 第 3 項（快照內容不同時 `station_snapshot_version` 必須不同）；SPEC-CON／SPEC-001 的 Evidence（`EV-DUSK`、`EV-STATION`、`EV-ROAD`、`EV-FORECAST`；`live_api`／`snapshot`）。
- 交給 G-SRC 的 tracked items：TI-RTE-SRC-1（FP-1 的欄位、`station_snapshot_version`、資料集的核對、模擬的標記）、R-35-SRC-1（有路況來源時一定附 `EV-ROAD`）、TI-PLN-TL3-1（是否在型別層收緊 `RoadEventsInput`）、C-8-1 與 R-32-SRC-1～3（屬 W-VAL-R3 的部分不在本 Spec）。

## 2. 不屬於本 Spec

逐段天氣（`WeatherSegment`，W-CON-WX）；規則 3 的產品判定（`Rule3Input`，W-VAL-R3）；路段對應鄉鎮與鄉鎮界線檔（W-RTE-TOWN、SB-3）；A2 的天氣工具 T7 與 A3 的提供者的接線（TI-E2-T7、TI-E2-R3，SPEC-E2 的新版本）；正式入口的設定（W-APP-CONF）；氣象署警特報與 TDX（Should）；E2 的凍結資料檔的實際內容（W-E2-DATA）。SIA 不得把它們記為已涵蓋。

## 3. Boundary determination

**在 OC-1 boundary 內。** 本 Spec 實作 `DESIGN.md` §5 已列的 Must 來源；不新增來源、不做 Should。網路請求的範圍：氣象署由 D-3 授權（只到氣象署）；加油站資料集的下載（data.gov.tw）不在 D-3 之內，交 acceptor（第 8 節問題 2）。路況事件沒有即時來源（MVP 的設計，§4.2），只有人工編寫的情境檔，沒有網路。

## 4. DA 決定

### 4.1 分期

| ID | 決定 |
| --- | --- |
| DD-SRC-1 | **v1**：SRC-1（氣象署 client）、SRC-2（結構探測工具）、SRC-3（路況事件）。**W-SRC-PROBE**（Lightweight）：以 SRC-1、SRC-2 對氣象署送出有限的真實請求，取得回應的結構，關閉 SB-4 所需的事實（欄位、時段長度、涵蓋區間、地點的名稱與代號）。**W-SRC-STATIONS**（Lightweight，依第 8 節問題 2）：取得 dataset 6065 的檔。**v2**（W-SRC-PROBE 與 W-SRC-STATIONS 之後，DA 以本檔的修訂 derive）：SRC-4 預報的解析與快照（W-CON-WX、W-VAL-R3、E2 的 `rule3_table` 抽取的共同輸入）、SRC-5 暮光終（TL-1）、SRC-6 加油站快照（TL-2：FP-1、FU-6、`station_snapshot_version`）。理由：它們的格式取決於真實的回應與資料檔，現在寫定就是猜測（治理 §3.4「parent 將必要選擇留待下游決定」不構成 readiness） |
| DD-SRC-2 | **位置**：產品程式在 `src/moto_copilot/sources/`（新檔：`cwa.py`、`road_events.py`；v2 另加）；不修改 `sources/__init__.py` 與 `fuel.py`（各 Ticket 直接匯入自己的模組，避免並行時的衝突）；探測工具在 `experiments/cwa_probe/`。`sources/` 不在 FM-6 之內；它在 E2 的 EF-6 之內，依 D-9 在第二階段之前完成，指紋在第二階段進入 E2 凍結清單 |
| DD-SRC-3 | **金鑰的傳遞**：產品程式不讀 `.env` 也不讀環境變數；氣象署的授權碼由呼叫者以參數交給 `CwaClient`（之後由 W-APP-CONF 的設定提供）。只有 `experiments/cwa_probe/probe.py` 從環境或 repo 根目錄的 `.env` 讀**一個**指定名稱的變數（與 C3 腳本的做法相同），從不印出、不寫入任何檔 |
| DD-SRC-4 | **授權碼只放在 header**：請求以 `Authorization` header 帶授權碼，不放在 URL 的查詢字串，所以 URL、例外與紀錄中不會出現它。氣象署是否接受 header 的形式 **NOT VERIFIED**；W-SRC-PROBE 第一個請求即核對，不接受時停止並 route 至 DA（不得改成放在 URL） |

### 4.2 SRC-1 的介面（`sources/cwa.py`）

`CwaClient(api_key: str, *, opener=None)`；`fetch(dataset_id: str, *, location_names: tuple[str, ...] = (), element_names: tuple[str, ...] = ()) -> CwaResponse | CwaFailure`。

- 端點是常數 `https://opendata.cwa.gov.tw/api/v1/rest/datastore/<dataset_id>`；沒有端點或 URL 的參數，不讀環境變數；不跟隨到其他主機的重新導向；TLS 一律驗證憑證（與 `routing/http_transport.py` 相同的做法）。
- `dataset_id` 的語法：`[A-Z]-[A-Z][0-9]{4}-[0-9]{3}`；查詢參數只有 `format=JSON`、`locationName`、`elementName`（以逗號連接，值不得含逗號與控制字元）。
- 逾時 30 秒；回應上限 20 MB；不重試。
- `CwaResponse(raw: bytes, fetched_at: datetime（+08:00）, dataset_id: str, sha256: str)`（規則 B 的雜湊）；`CwaFailure(reason)`，`reason` 是封閉列舉：`unauthorized`（401／403）、`not_found`、`http_error`、`timeout`、`network`、`too_large`、`not_json`、`redirected`。失敗的訊息不含授權碼、header 或完整 URL。
- 不寫檔、不寫 log。

### 4.3 SRC-2 的探測工具（`experiments/cwa_probe/probe.py`）

- 參數：`--key-env-name <名稱>`；`--request <dataset_id>[;locationName=<名稱,…>][;elementName=<名稱,…>]`（可重複，最多 6 個）；`--raw-dir <repo 之外、已存在的空資料夾>`；`--summary-out experiments/cwa_probe/results/<新檔>.json`。
- 只從環境或 repo 根目錄 `.env` 讀 `--key-env-name` 那一個變數；不印出。
- 依序送出請求，每個一次；任何失敗即停止，不送後面的請求。
- 原始回應以「不存在才建立」寫到 `--raw-dir`（拒絕 repo 之內的位置）；它們是公開資料，但不進 git（大小與授權條款的出處由 v2 決定）。
- **結構摘要**（寫到 `--summary-out`，也印在標準輸出）：每個回應的大小與 SHA-256；JSON 鍵的樹（只有鍵名與型別，陣列取第一項）；地點的數目與最多 5 個地點名稱與代號（公開的行政區名稱）；各元素名稱；每個元素的時段長度的分布（`endTime − startTime` 的相異值與次數）與最早的 `startTime`、最晚的 `endTime`；日出日沒資料的欄位名稱與日期的範圍。**不含**授權碼、header、請求的 URL；不含任何數值以外的大段內容。

### 4.4 SRC-3 路況事件（`sources/road_events.py`）

- **真實日期**：沒有路況來源（MVP），回傳 TL-3 的 `RoadEventsInput(source_available=False, events=(), evidence=None)`；規則 4 因此是 UNKNOWN（`DESIGN.md` §4.2，不得預設為 PASS）。
- **情境檔**（`DESIGN.md` §5「路況事件情境檔，人工編寫」）：UTF-8 的嚴格 JSON（`contracts.freeze_manifest.parse_strict_json`），恰有 `scenario_id`（`RE-[0-9]{3}`）、`events`；每一筆事件恰有 `event_id`（`RE-[0-9]{3}-[0-9]{2}`）、`kind`（`closure`／`control`）、`route_id`（`RS-` 加 10 碼十六進位）、`date`（`YYYY-MM-DD`）、`source`（`simulated` 或 `real`）、`citation`（`real` 時必填的出處文字，`simulated` 時是 `null`）。v1 只接受 `simulated`（沒有真實公告的來源）；`real` 拒絕。
- `events_for(scenario, route_id, plan_date) -> RoadEventsInput`：有情境檔且有該路線該日的事件時 `source_available=True`、`events` 是 `(event_id, kind)`、`evidence` 是 `EV-ROAD` 的 Evidence，並依 SPEC-001 的 Evidence 規則標示模擬（NFR5；R-35-SRC-1：有來源時一定附 `EV-ROAD`）；沒有事件時依 BK-5 的同一原則，**不**回報「有來源、沒有事件」，而是 `source_available=False`。
- TI-PLN-TL3-1（型別層收緊 `RoadEventsInput`）：不在 v1；`events_for` 的輸出一律通過 `planner` 現有的送出前檢查（CL-PLN-16）。

## 5. Tickets 與 work items

### 5.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 本節全文＋該 Ticket 的第 5.x 節全文＋一行引用：「Spec：SPEC-SRC v1，`docs/governance/records/decisions/derivation-spec-src.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。

**禁令。** 不讀取、不列出、不搜尋 `data/`；不得以 `ls`、`test`、`find`、`cat` 探測任何名為 `data` 或 `.env` 的路徑（追蹤狀態只用 `git ls-files -- 'data/*' '.env'` 的計數）；`cd` 失敗就停止。不讀 `.env`，不設定、不印出任何金鑰；**Ticket 中沒有任何網路請求、沒有 API 呼叫**（測試以替身取代傳輸層）；不執行 `experiments/` 下既有的腳本。搜尋一律指定明確路徑。

**不得修改**：FM-6 的 16 個檔、`experiments/e1_lite/`、`experiments/freeze/`、`experiments/e2/`、`src/moto_copilot/sources/__init__.py`、`sources/fuel.py`、`planner/`、`validator/`、`routes/`、`routing/`、`app/`、`DESIGN.md`、`README.md`、`docs/`（該 Ticket 的 worklog 除外）。只能新增或修改該 Ticket 第 5.x 節列出的檔。

**共通的充分證據要求**：pytest 全數通過（摘要記在 worklog）；每一項 AC 對應的測試；測試資料全部是合成的；測試沒有網路；對標示的高風險類別依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification；用語依 root `CLAUDE.md`（降雨機率 ≥70% 不是官方警特報；模擬資料不寫成真實）；FM-6 的指紋不變（以 `contracts.freeze_manifest.code_fingerprint` 核對）。

### 5.1 SRC-1 氣象署 client（`src/moto_copilot/sources/cwa.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 第 4.2 節；DD-SRC-3、DD-SRC-4。檔：`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py` |
| AC | (1) 請求的 URL 恰為常數端點加 `dataset_id` 與第 4.2 節的查詢參數；授權碼只在 `Authorization` header，不在 URL。(2) `dataset_id` 不合語法、查詢值含逗號或控制字元時在送出之前拒絕。(3) 每一種 `CwaFailure` 的原因各有替身的案例（401、403、404、500、逾時、連線錯誤、超過 20 MB、不是 JSON、重新導向到其他主機）；沒有重試（替身的呼叫次數是 1）。(4) 例外與失敗的訊息、`repr` 不含授權碼與 URL（以一個假的授權碼字串掃描證明）。(5) 模組不讀環境變數、不讀 `.env`、不寫檔（AST 與執行期的替身證明）；沒有端點參數。(6) 成功時 `sha256` 是原始位元組的規則 B 雜湊，`fetched_at` 有 `+08:00` |
| 排除 | 回應的解析（v2）；任何真實請求 |
| 依賴 | 無 |
| AB | AB-5、AB-10 的部分 |
| 高風險類別 | **H-1**（憑證傳給 header、端點的決定、例外不輸出憑證，判定 3.1 第 1～3 項）、**H-4**（失敗時明確回報，不補值，判定 3.4 第 3 項） |
| FM-6 | 不觸及 |

### 5.2 SRC-2 結構探測工具（`experiments/cwa_probe/probe.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 第 4.3 節。檔：`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py` |
| AC | (1) 只讀 `--key-env-name` 那一個變數（環境優先，否則 repo 根目錄 `.env`）；其他變數不讀；值不出現在標準輸出、標準錯誤、摘要與原始檔名中。(2) `--request` 超過 6 個、語法不合時在送出之前拒絕。(3) 任一請求失敗即停止，之後的請求不送出（替身計數）。(4) `--raw-dir` 在 repo 之內或不是空的、`--summary-out` 不在 `experiments/cwa_probe/results/` 之下或已存在時，在送出之前拒絕。(5) 以合成的回應產生的摘要恰有第 4.3 節的欄位，不含授權碼、header、URL；地點名稱最多 5 個。(6) 測試全程沒有網路（以替身的 opener 證明） |
| 排除 | 真實執行（W-SRC-PROBE） |
| 依賴 | SRC-1 |
| AB | AB-5 的部分 |
| 高風險類別 | **H-1**（讀取憑證、送出請求，判定 3.1 第 1、2 項）、**H-3**（技術檢查的陳述，判定 3.3 第 3 項） |
| FM-6 | 不觸及 |

### 5.3 SRC-3 路況事件（`src/moto_copilot/sources/road_events.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 第 4.4 節。檔：`src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`、`tests/fixtures/sources/`（合成的情境檔） |
| AC | (1) 真實日期（沒有情境檔）一律 `source_available=False`、沒有事件與 Evidence。(2) 情境檔的每一個鍵缺少、多出、語法不合、`source = real`、重複的 `event_id` 時各被拒絕。(3) 有該路線該日的事件時 `source_available=True`，`evidence` 是 `EV-ROAD` 並標示模擬；其他路線或其他日期的事件不出現。(4) 沒有事件時不回報「有來源、沒有事件」。(5) 輸出通過 `planner` 對 TL-3 的送出前檢查（CL-PLN-16），以 `planner.run` 的既有函式在合成的 `PlanContext` 上證明；規則 4 對 `source_available=False` 是 UNKNOWN、對 `closure` 是 FAIL |
| 排除 | 真實公告的來源；TDX（Should）；TI-PLN-TL3-1 的型別收緊 |
| 依賴 | 無 |
| AB | AB-6（封路情境標示來源）、AB-10（NFR4、NFR5）的部分 |
| 高風險類別 | **H-4**（沒有來源時是 UNKNOWN，不得預設 PASS，判定 3.4 第 3 項）、**H-3**（模擬事件的標示，判定 3.3 第 4 項） |
| FM-6 | 不觸及 |

### 5.4 W-SRC-PROBE（Lightweight，SRC-1、SRC-2 的 audit closure 與第 8 節問題 1 的確認之後）

- 一次執行 `PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name <問題 1 回答的名稱> --request … --raw-dir <repo 之外的暫存資料夾> --summary-out experiments/cwa_probe/results/probe-<YYYYMMDD>.json`；最多 6 個請求。
- 請求的內容（候選代號 **NOT VERIFIED**，由這次執行核對；不符時停止並 route 至 DA，不自行改用其他資料集）：鄉鎮天氣預報的未來 2～3 天逐 3 小時（候選 `F-D0047-089`）與未來 1 週逐 12 小時（候選 `F-D0047-091`），各以 `locationName` 限定問題 1 回答的縣市；日出日沒時刻（候選 `A-B0062-001`），限定同一縣市。
- 網路只到 `opendata.cwa.gov.tw`（D-3）。worklog 記錄指令、exit code、標準輸出（摘要）與原始回應的 SHA-256；摘要檔以本機 commit 進 git；原始回應不進 git。高風險類別 H-1、H-3；**independent audit：必要**。
- 結果是 AB-5「至少一次以真實授權碼取得的預報回應紀錄（不含授權碼）」的紀錄，也是 C3 氣象署半部的執行；不是產品的驗證。

### 5.5 W-SRC-STATIONS（Lightweight，依第 8 節問題 2）

取得 dataset 6065（中油加油站）的檔一次，放在 repo 之外的位置（或由 acceptor 提供）；只記錄檔的 SHA-256、大小、欄位名稱與筆數。轉換成 FP-1／FU-6 的快照屬 v2 的 SRC-6。

## 6. 依賴、檔案邊界、並行與期限

- **依賴**：SRC-2 ← SRC-1；W-SRC-PROBE ← SRC-1、SRC-2（audit closure）與問題 1；v2（SRC-4～SRC-6）← W-SRC-PROBE、W-SRC-STATIONS；W-CON-WX、W-VAL-R3 ← SRC-4 與 W-RTE-TOWN；E2 的凍結資料（W-E2-DATA）← SRC-3～SRC-6。
- **檔案邊界**：SRC-1、SRC-2、SRC-3 各自的檔互不重疊，也不與 W-PLN-LIVE（`planner/llm/transport.py`、`experiments/e2/transport.py`、`experiments/pln_live/`）、E2-7（`experiments/e2/runner.py`、`run_e2.py`、`tests/test_e2_*.py`、`tests/fixtures/e2/`）、W-E1-RUN（只寫 `data/private/e1_run/` 與 worklog）重疊。
- **並行（Bindings m9：並行度 2）**：SRC-1 ∥ W-PLN-LIVE-PREP；SRC-2 ∥ SRC-3；W-SRC-PROBE ∥ W-PLN-LIVE-RUN（網路的主機不同：氣象署與 Anthropic）。
- **期限（D-9、CL-E2-16）**：SRC-1～SRC-6 都必須在第二階段凍結（約 12/9）之前結案；W-CON-WX、W-VAL-R3 另需在那之前完成。關鍵路徑：SRC-1（約 11/29）→ SRC-2（約 11/30）→ W-SRC-PROBE（約 12/1）→ v2 derivation（約 12/1）→ SRC-4～SRC-6（約 12/2～12/5）→ W-CON-WX、W-VAL-R3（約 12/5～12/8）→ E2 的資料與題庫 → 第二階段。沒有餘裕：任一步晚一天，第二階段就延後，Orchestrator 依 CL-E2-16 (5) 向 acceptor 回報。

## 7. Spec 層級的驗收（v1）

| 編號 | 條件 |
| --- | --- |
| SSRC-AC1 | SRC-1～SRC-3 依 orch-default §7 結案 |
| SSRC-AC2 | 授權碼不出現在任何 URL、例外、標準輸出、摘要或 git 中；產品程式不讀環境變數或 `.env` |
| SSRC-AC3 | 沒有路況來源時規則 4 是 UNKNOWN；模擬事件有標示 |
| SSRC-AC4 | FM-6 不變；測試沒有網路 |

**已知不涵蓋、SIA 不得記為已涵蓋**：預報、暮光終、加油站的解析與快照（v2）；任何真實回應的內容與產品對它的處理；AB-5 的 PASS（需要 W-VAL-R3、W-CON-WX）；鄉鎮對應；TDX、警特報。

## 8. 給 acceptor 的問題（原文，供選項提問）

**問題 1：氣象署的結構探測（W-SRC-PROBE）**

> 為了寫定預報與日出日沒的資料格式（SB-4），需要對氣象署送出少量真實請求，看回應的結構。請確認：
> - 網路只連到 `opendata.cwa.gov.tw`；最多 6 個請求，每個一次，不重試
> - 資料集（代號是候選，由這次請求核對）：鄉鎮天氣預報的逐 3 小時與逐 12 小時兩種，以及日出日沒時刻
> - 只查一個縣市：(建議) 南投縣（E2 的山路題可能在這一帶；之後的路線清單仍由您審核）
> - 授權碼由程式從 `.env` 讀取，不印出、不寫入任何檔、不放進 URL；請告訴我 `.env` 中授權碼的**變數名稱**（例如 `CWA_API_KEY`；只要名稱，不要值）
> - 原始回應存在 repo 之外的暫存資料夾、不進 git；只把結構摘要（欄位名稱、時段長度、涵蓋期間、地點數目）寫進 git
>
> - (A) 確認，縣市用南投縣 (Recommended)
> - (B) 確認，但縣市改為我指定的縣市
> - (C) 先不要執行

**問題 2：中油加油站資料（dataset 6065）**

> 規則 2 需要沿線加油站的位置與營業時間（`DESIGN.md` §5：政府資料開放平臺 dataset 6065，存成靜態快照）。下載它的網路請求不在您 D-3 的授權（只到氣象署）之內。要怎麼取得？
> - (A) Agent 下載一次：網路只連到 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外；轉換後的站點快照（公開資料，附出處與快照日期）之後放進 git (Recommended)
> - (B) 我自己下載，放在 repo 之外的一個路徑，再告訴 Agent 這個路徑
> - (C) 先不取得：E2 與 Demo 的加油站一律沒有營業時間資料（規則 2 是 UNKNOWN）

## 9. 是否改變 accepted 語義；escalation

不改變 accepted 語義：實作 `DESIGN.md` §5 已列的 Must 來源；網路範圍依 D-3，超出部分交 acceptor。沒有 escalation：v2 的格式不是能力問題，而是缺少證據（真實回應與資料檔），以 W-SRC-PROBE、W-SRC-STATIONS 取得後再 derive。

## 10. 執行紀錄

讀過：`DESIGN.md` §4.1、§4.2、§5；`decision-20261127-acceptor-authorizations.md`；`derivation-spec-rte.md` 的 FP-1 與 TI-RTE-SRC-1；`derivation-spec-val.md` 的 FU-6；`derivation-spec-pln.md` 的 TL-1～TL-5；各 phase acceptance 中 G-SRC 的 tracked items（限定在 `docs/governance/records/decisions/` 的搜尋）；`docs/cr/CR-01-appendix/research.md` 中 dataset 6065 的一列；`docs/spec/SPEC-001-plan-schema.md` 的 Evidence 列；`src/moto_copilot/sources/` 的追蹤清單；Bindings m9 第 6 節；run record 事件 66。沒有讀 `data/` 或 `.env`，沒有網路、API 或 LLM 呼叫，沒有執行 `experiments/` 的腳本。

Decision: SPEC-SRC v1 derived — Formal；SRC-1（氣象署 client，授權碼只在 header）、SRC-2（結構探測工具）、SRC-3（路況事件，沒有來源時 UNKNOWN）implementation-ready；W-SRC-PROBE（網路只到氣象署，最多 6 個請求）與 W-SRC-STATIONS（待問題 2）是 Lightweight；SRC-4～SRC-6 待 v2；全部在約 12/9 的第二階段之前；兩題交 acceptor；沒有 escalation。

## 11. Clarifications（2026-11-28）

由 Design Authority 依 Issue #55（SRC-1）Executor 的 C-0、C-1、C-4、C-6（`docs/governance/records/worklog/issue-55.md` 第 10 節，commit `7dee5b3`；受審 subject `e253408`）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。上文沒有改動；與本節衝突時以本節為準。派工 pack：#55 的修正附 CL-SRC-1；SRC-2（#56）附 CL-SRC-2、CL-SRC-4；SRC-3（#57）附 CL-SRC-1；v2 的 derivation 附 CL-SRC-2、CL-SRC-3。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-SRC-1 | DD-SRC-2、第 5.0 節「不得修改」；SPEC-VAL VAL-2 的 `tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module`；SRC-1、SRC-3 | **`sources/` 的檔案集合斷言（C-0）。** (1) 該測試最後一行（第 1385 行）`{p.name for p in SOURCES_DIR.glob("*.py")} == {"__init__.py", "fuel.py"}` 記錄的是 SPEC-VAL 當時的檔案集合；DD-SRC-2 依設計在同一目錄新增模組，所以這一行與 SPEC-SRC 衝突。它可以修改：這是 SPEC-VAL 的一個 derived 測試依 SPEC-SRC 的 derived 設計所作的修訂（治理 §5.3 第 2 類），不改變 OC-1 的 accepted 語義，也不改變 DD-VAL-2 的意圖；本條就是它的紀錄，SPEC-VAL 的 phase acceptance 不重開。(2) **改法**：只改這一行，改為兩個斷言——檔案集合包含 `__init__.py` 與 `fuel.py`；檔案集合是 `{"__init__.py", "fuel.py", "cwa.py", "road_events.py"}` 的子集合（SPEC-SRC v1 列出的模組，所以 SRC-1、SRC-3 先後完成都通過）。同一測試的前四個斷言（`__init__.py` 只匯入 `fuel`、沒有 I/O）原樣保留，因此 `__init__.py` 不得匯入新模組（DD-SRC-2）。SPEC-SRC v2 新增模組時，由新增它的 Ticket 在範圍內把它加入這個允許的集合。(3) **由 #55 的修正 K-1 進行**：#55 的可修改檔增加 `tests/test_sources_fuel_val2.py`，只限這一行；不得改動該檔的其他部分。SRC-3（#57）不需要修改它。(4) 修正之後完整 pytest 必須全數通過（§5.0） |
| CL-SRC-2 | 第 4.2 節 `CwaResponse`、第 4.3 節；SRC-1、SRC-2、v2（SRC-4、SRC-5） | **HTTP 200 而內容表示失敗（C-1）。** SRC-1 在傳輸層判定成功；氣象署在內容中表示失敗（例如頂層的 `"success"` 不是 `"true"`）時仍回傳 `CwaResponse`——**在契約內**。v2 的解析（SRC-4、SRC-5）必須把它當成失敗：回報 UNKNOWN 的對應原因（NFR4），不得當成資料。SRC-2 的探測工具：解析後若頂層有 `success` 而值不是 `"true"`，在摘要中只記這個值，並把該請求視為失敗而停止（之後的請求不送出）。SRC-2 的 AC 增加對應的合成案例 |
| CL-SRC-3 | 第 4.2 節（嚴格 JSON、`Authorization` header、沒有 User-Agent 的設定）、DD-SRC-4、第 5.4 節；SRC-1、W-SRC-PROBE | **由 W-SRC-PROBE 核對，SRC-1 現在不改（C-4）。** 嚴格的 JSON 判定（BOM、重複的鍵是 `not_json`）、授權碼只放在 header、請求不另設 User-Agent，都是 fail closed 的選擇；氣象署是否接受是事實問題，W-SRC-PROBE 的第一個請求就會顯示。不被接受時探測停止，依第 5.4 節 route 至 DA；DA 屆時決定（例如接受開頭的 BOM，或加入不含任何個人資訊的通用 User-Agent），**不得**改成把授權碼放在 URL |
| CL-SRC-4 | 第 4.3 節、第 5.2 節 AC(1)；SRC-2 | **原始回應中的授權碼（C-6）。** SRC-2 在寫出每一個原始回應之前，掃描回應的位元組是否含授權碼（原樣，以及 URL 編碼後的形式）；含有時不寫出該回應、不送出之後的請求，以固定訊息 `key_echoed` 停止（不印出任何值）。SRC-2 的 AC(1) 增加：原始回應檔的內容不含授權碼，以一個在合成回應中回顯假授權碼的案例證明 |

**#55 的修正範圍（R1 之前）**：K-1＝CL-SRC-1 (2)，只修改 `tests/test_sources_fuel_val2.py` 第 1385 行那一個斷言與 `worklog/issue-55.md`；`src/moto_copilot/sources/cwa.py` 與 `tests/test_sources_cwa.py` 不需要修改（C-1、C-4 在契約內；C-6 屬 SRC-2）。修正之後以完整 pytest 證明全數通過。

**Clarifications（2026-11-28，續）。** 由 Design Authority 依 Issue #57（SRC-3）Executor 的 C-2、C-3（`docs/governance/records/worklog/issue-57.md`，commit `8bfb41b`；受審 subject `4f9a82f`）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。CL-SRC-1～CL-SRC-4 不變；上文沒有改動，與本段衝突時以本段為準。派工 pack：#57 的修正附 CL-SRC-6；W-E2-DATA 的 derivation 附 CL-SRC-5、CL-SRC-6。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-SRC-5 | 第 4.4 節（情境檔、`events_for`）；SRC-3 | **`events` 是空清單的情境檔（C-2）在契約內。** 第 4.4 節只要求恰有 `scenario_id` 與 `events` 兩個鍵，沒有要求非空；空的情境檔在任何路線與日期都得到「沒有來源」（`source_available=False`），規則 4 是 UNKNOWN，這是 fail closed，也符合「沒有事件時不回報有來源、沒有事件」。D-57-7 不改。題庫的撰寫者若要出封路或管制題，W-E2-DATA 以 BK-5 的跨檔核對（有情境就必須有對應的事件）擋下遺漏，不需要在 SRC-3 另加規則 |
| CL-SRC-6 | 第 4.4 節（`event_id` 的語法 `RE-[0-9]{3}-[0-9]{2}` 與 `scenario_id` 的語法 `RE-[0-9]{3}`）；SRC-3 | **`event_id` 的前綴必須等於所屬情境檔的 `scenario_id`（C-3）。** 兩個語法刻意同形：`event_id` 是「情境檔代號＋兩位序號」。TL-3 的事件只帶 `(event_id, kind)`，規則 4 的結果與 E2 的凍結資料只能以 `event_id` 追溯回情境檔；前綴相等使 `event_id` 在所有情境檔之間唯一，可以直接找到來源檔（NFR1）。所以：`event_id` 的前 6 個字元不等於 `scenario_id` 時，整個情境檔不合格（與其他語法錯誤同樣拒絕）。**#57 的修正 K-1**：`road_events.py` 的情境檔檢查加上這一條；`tests/test_sources_road_events.py` 增加前綴不符被拒絕、相符被接受的案例；現有的三個 fixture 的前綴都已相符（`RE-001`、`RE-901`、`RE-902`），不需要修改。只修改 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py` 與 `worklog/issue-57.md`；修正之後完整 pytest 全數通過 |

**Clarifications（2026-11-28，續二）。** 由 Design Authority 依 Issue #56（SRC-2）Executor 的 C-1、C-2、C-6、C-7（`docs/governance/records/worklog/issue-56.md`，commit `aded49a`；受審 subject `94693ef`）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。依據：`experiments/cwa_probe/probe.py` 第 515～556 行的順序（解析 → CL-SRC-4 的掃描 → 寫出原始回應 → CL-SRC-2 的判定 → 摘要）；acceptor 的 D-13（南投縣，最多 6 個請求，每個一次，不重試）、D-14（變數名稱 `CWA_API_KEY`）。CL-SRC-1～CL-SRC-6 不變；上文沒有改動，與本段衝突時以本段為準。**#56 不需要修正。** 派工 pack：W-SRC-PROBE 附 CL-SRC-8；v2 的 derivation 附 CL-SRC-9。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-SRC-7 | CL-SRC-2、CL-SRC-4、第 4.3 節；SRC-2 | **`success` 不是 `"true"` 的回應仍寫出原始檔（C-1）在契約內。** 原始回應只寫在 repo 之外、不進 git（第 4.3 節），寫出之前已經過 CL-SRC-4 的授權碼掃描；保留它是 CL-SRC-3 的查明所需。CL-SRC-2 規定的是摘要只記該值、並停止之後的請求，現行實作如此 |
| CL-SRC-8 | 第 5.4 節 W-SRC-PROBE；D-13 | **探測在某個請求停止時（C-2）。** 任何停止（含 `summary_error`）：已送出的請求不重送，之後的請求不送出；已寫出的原始回應留在原處（現行的順序使摘要的錯誤發生在寫出之後，原始回應不會遺失）；route 至 DA。之後只有兩種做法：(a) **不需要新的請求**——DA 認定是摘要程式的錯誤時，以新的 work item 修正程式並經 audit，再以離線的方式（只讀 `--raw-dir` 中已保存的原始回應，不連網、不讀授權碼）重新產生摘要；(b) **需要新的請求**——超出 D-13「每個一次、不重試」的範圍，必須先有 acceptor 的確認。Agents 不得自行重跑 W-SRC-PROBE |
| CL-SRC-9 | 第 4.3 節的摘要欄位；v2 的 derivation | **摘要所用的鍵名沒有驗證（C-6）可以接受。** 探測的目的就是取得結構：`key_tree`（鍵名與型別的完整樹）是權威的輸出；依假設的鍵名（`LocationName`／`CountyName`、`Geocode`、`ElementName`、`StartTime`／`EndTime`、`Date`、日出日沒的鍵）擷取的欄位只是方便的摘要。這些鍵名不存在時對應的欄位是空的，它必須與「找到了、但數目是 0」可以區分（以缺少或 `null` 表示，不寫成 0），現行測試若已如此即不修改。v2 的格式以 `key_tree` 與原始回應為準，不以這些擷取的欄位為準 |
| CL-SRC-10 | 第 5.2 節 AC(5)「恰有第 4.3 節的欄位」；SRC-2 | **AC(5) 的讀法（C-7）正確。** 第 4.3 節列的是每個回應的內容欄位；請求的識別、狀態、`stopped`、CL-SRC-2 規定記錄的 `success` 值，以及 H-3 要求的標題與說明，是其他條款要求的框架欄位，屬於「恰有」的範圍。條件不變：摘要中沒有授權碼、header、請求的 URL，地點名稱最多 5 個 |

**Clarification（2026-11-28，續三）。** 由 Design Authority 依 W-SRC-PROBE 的 Q-PROBE-1（`docs/governance/records/worklog/20261128-src-probe.md`，commit `11742c8`：尚未送出任何請求）寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。依據：第 5.4 節；acceptor 的 D-13（南投縣，最多 6 個請求，每個一次，不重試）；CL-SRC-8；`src/moto_copilot/sources/cwa.py` 第 141～151 行（`locationName` 的多個值以逗號連接）。CL-SRC-1～CL-SRC-10 不變；上文沒有改動，與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-SRC-11 | 第 5.4 節的請求內容；D-13；CL-SRC-8；W-SRC-PROBE | **分兩次送出，前兩個請求現在送出，日出日沒的請求等 acceptor。** (1) **第一次執行（現在，在 D-13 之內，不需要新的確認）**：只送兩個預報請求，依序 `F-D0047-089;locationName=南投縣,仁愛鄉` 與 `F-D0047-091;locationName=南投縣,仁愛鄉`。同時給縣市名稱與該縣市內的一個鄉鎮（仁愛鄉，常見的山路一帶），使「`locationName` 篩選縣市」與「篩選鄉鎮」兩種讀法都只得到南投縣之內的資料；摘要依 CL-SRC-9 顯示實際對到的是哪一個。範圍仍是 D-13 的南投縣，每個請求一次。(2) **日出日沒的請求（`A-B0062-001`）不在第一次送出**：現有的工具只能送 `locationName`，它對這個資料集是否有效 NOT VERIFIED；無效時回應可能涵蓋全台各縣市，超出 D-13「只查一個縣市」，而被拒絕時又不能重送（CL-SRC-8）。所以它要等 acceptor 回答下面的問題；回答「可以」時，以第二次執行送出 `A-B0062-001;locationName=南投縣` 一次。回答「不可以」時不送；暮光終的來源由 v2 的 derivation 另行提出（`DESIGN.md` §5 的來源是氣象署日出日沒，改用其他來源需要 acceptor）。(3) 第 (1) 項的兩個請求任何一個停止時，依 CL-SRC-8 處理，不重送。(4) 不新增工具的參數（選項 (c) 不採用：需要新的程式與 audit，而且資料集的參數名稱同樣沒有驗證） |

**給 acceptor 的問題（原文，供選項提問）：**

> W-SRC-PROBE 的日出日沒請求（氣象署資料集 `A-B0062-001`）：程式只能以 `locationName=南投縣` 限定縣市，但這個資料集是否接受這個參數沒有驗證。若參數無效，氣象署可能回傳全台各縣市的日出日沒資料（公開資料；原始檔留在 repo 之外、不進 git；摘要最多列 5 個地點名稱）。這個請求只送一次、不重試，是 D-13 之外的第二次執行（同一個授權碼、網路仍只到 `opendata.cwa.gov.tw`）。
>
> - (A) 可以：送一次，接受回應可能涵蓋全台各縣市 (Recommended)
> - (B) 不可以：不送；暮光終的資料來源之後另提

**Clarification（2026-11-28，續四）。** 由 Design Authority 依 W-SRC-PROBE 第一次執行的結果（`experiments/cwa_probe/results/probe-20261128.json`；worklog `docs/governance/records/worklog/20261128-src-probe.md`，commit `48029f7`）與 acceptor 的 D-17（日出日沒的請求可以送一次，接受涵蓋全台各縣市；run record `73dd0a9` 第 7 節）寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。CL-SRC-1～CL-SRC-11 不變；上文沒有改動，與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-SRC-12 | D-13、D-17、CL-SRC-8、CL-SRC-9、CL-SRC-11、第 5.4 節；W-SRC-PROBE、v2 | **第一次探測的結果。** (1) **預報的回應涵蓋全台 22 縣市**：送出的請求在 D-13 的授權之內（主機、次數、參數），`locationName` 沒有作用而使回應超出「只查一個縣市」的意圖，這是授權的請求的結果，不是違反；但它超出 acceptor 確認時所知的資料範圍，所以向 acceptor **如實告知**，並與 (4) 的保存一起請 acceptor 決定（下方問題）。在 acceptor 回答之前，這些原始回應不擴散：不進 git、不送往任何外部服務、只有探測的摘要被使用。(2) **兩個資料集只有縣市層級的預報**（沒有鄉鎮）：規則 3 依鄉鎮對應（`DESIGN.md` §4.2、SB-3）需要鄉鎮層級的資料集，代號 NOT VERIFIED；這屬 v2 與 W-RTE-TOWN 的 derivation（**TI-SRC-TOWNFC**，owner DA）。若需要再送請求，必須先有 acceptor 的確認（CL-SRC-8）。(3) **`F-D0047-089` 的元素**：10 個元素中 7 個是時點的值、3 個是 3 小時的時段，涵蓋約 96 小時——第 5.4 節「2～3 天逐 3 小時」只是候選的描述；v2 以 `key_tree` 與原始回應的實際結構為準（CL-SRC-9），不以第 5.4 節的描述為準。(4) **原始回應的保存**：它們是 CL-SRC-8 (a) 離線重產摘要與 v2 設計所需，不得只放在可能被清除的 session 暫存資料夾；也不得放進 repo（第 4.3 節）。`data/private/` 是私有騎乘資料的位置（RB-7），不用來放公開資料。保存位置由 acceptor 指定（下方問題）；在回答之前，Executor 不刪除它們，也不移到 acceptor 指定以外的位置，並在 worklog 記錄它們的 SHA-256（已記錄的保持不變）。第二次執行（日出日沒，D-17）的原始回應同樣處理 |

**給 acceptor 的問題（原文，供選項提問）：**

> 氣象署探測的第一次執行（兩個預報請求）已完成。結果：`locationName=南投縣,仁愛鄉` 沒有作用，兩個回應都涵蓋全台 22 個縣市（公開資料，目前存在 session 的暫存資料夾，不在 repo 中、沒有進 git）。這超出您先前確認的「只查南投縣」的範圍，特此告知。這些原始回應之後還需要（離線重產摘要、設計資料格式），請決定保存的方式：
>
> - (A) 保存在 repo 之外、與 repo 同一層的資料夾 `../cwa-probe-raw/`（不進 git；日出日沒的回應也放這裡） (Recommended)
> - (B) 保存在我指定的另一個 repo 之外的資料夾（請給路徑）
> - (C) 不保存：之後只用已進 git 的結構摘要；需要原始內容時再送請求（每次都要您確認）

## 12. SPEC-SRC v2（2026-11-28）

依第 4.1 節 DD-SRC-1 的分期，由 Design Authority 在 W-SRC-PROBE 與 W-SRC-STATIONS 之後 derive（run record 事件 158）。**SPEC-SRC v2＝v1＋本節**；v1 的條文、§11 的 CL-SRC-1～CL-SRC-12 不變，與本節衝突時以本節為準。證據：W-SRC-PROBE 的兩次執行（`docs/governance/records/worklog/20261128-src-probe.md`；摘要 `experiments/cwa_probe/results/probe-20261128.json`、`probe-20261128-2.json`）、W-SRC-STATIONS（`docs/governance/records/worklog/20261128-src-stations.md`，commit `15cbb42`）、acceptor 的 D-3、D-15、D-17、D-18、D-19（`decision-20261127-acceptor-authorizations.md`）。本 DA 只讀了追蹤中的摘要與 worklog，沒有讀 `../cwa-probe-raw/` 或 `../src-stations-raw/` 的原始檔。

### 12.1 證據（摘要）

| # | 事實 |
| --- | --- |
| E-1 | `F-D0047-089`：`records.Locations[].Location[]` 是 22 個**縣市**（`LocationName`、`Geocode` 8 碼，例如 `09007000`、`Latitude`、`Longitude`），`WeatherElement[].ElementName`、`Time[]`；10 個元素中 7 個是時點（`DataTime`），3 個是 3 小時的時段（`StartTime`／`EndTime`，704 筆），含「3小時降雨機率」；涵蓋約 96 小時（2026-11-28T06:00 至 12-02T06:00 `+08:00`）。`ElementValue[]` 的鍵名只觀察到第一個元素的（`Temperature`）；降雨機率的值鍵名 NOT VERIFIED |
| E-2 | `F-D0047-091`：同一結構，22 個縣市，元素都是 12 小時的時段（308 筆），涵蓋 7 天 |
| E-3 | 兩者的 `locationName` 都沒有作用；沒有鄉鎮層級。鄉鎮層級的資料集代號 NOT VERIFIED（TI-SRC-TOWNFC） |
| E-4 | `A-B0062-001`：`records.locations.location[]` 有 `CountyName` 與 `time[]`（`Date`、`BeginCivilTwilightTime`、`SunRiseTime`、`SunRiseAZ`、`SunTransitTime`、`SunTransitAlt`、`SunSetTime`、`SunSetAZ`、`EndCivilTwilightTime`），22 個縣市；**預設的回應只有 2025-01-01 至 2025-06-29**；時刻是否都是 `HH:MM` NOT VERIFIED |
| E-5 | 氣象署接受 header 中的授權碼、嚴格 JSON 可以解析、沒有 User-Agent 的請求被接受（CL-SRC-3 的三項都成立） |
| E-6 | dataset 6065：UTF-8 的 JSON 陣列，1,967 筆、29 個欄位，鍵集合一致；`站代號`（1,967 個相異值）、`站名`、`縣市`、`鄉鎮區`（33 筆空）、`營業中`（2 個相異值）、`國道高速公路`（int，2 個相異值）、`經度`／`緯度`（float，各 1 筆是 int）、`營業時間`（全部有值，89 個相異值）等；metadata 的 `resourceAmount` 是 1,964；`license` 1；資料集的更新日期 2024-05-24 |

### 12.2 DA 決定

| ID | 決定 |
| --- | --- |
| DD-SRC-5 | **預報的層級。** `DESIGN.md` §4.2 與 SPEC-001 7.13 規定路段對應**鄉鎮**的預報（P-4）。E-3 的兩個資料集是縣市層級，**不得**直接作為規則 3 的鄉鎮預報。v2 的預報快照以 `level`（`county`／`township`）標示，W-VAL-R3、W-CON-WX 只使用 `township`。鄉鎮層級的資料集由 W-SRC-APIDOC 找出代號、W-SRC-PROBE-2 核對。若氣象署沒有鄉鎮層級的資料集，改用縣市層級是 accepted 語義的改變，依第 12.6 節的條件式問題處理 |
| DD-SRC-6 | **預報的合併。** 同一個地點，3 小時的資料集涵蓋的時間以它的時段為準，之外以 12 小時（週）的資料集為準；時段重疊時以 3 小時者為準。每一個時段記錄它的起訖與長度（SPEC-001 7.13 第 4、6 項）。只使用降雨機率（PoP）的元素；其他元素不讀 |
| DD-SRC-7 | **暮光終的日期。** 規劃日期的暮光終取自 `A-B0062-001` 的 `EndCivilTwilightTime`（`DESIGN.md` §5 的來源不變）。預設回應不涵蓋 2026 年的日期，所以需要以**日期的查詢參數**取得；參數的名稱由 W-SRC-APIDOC 確認，SRC-7 在 `cwa.py` 中加入封閉的參數集合，W-SRC-PROBE-2 取得 2026-12-01 至 2027-01-31 的資料（涵蓋 E2 的執行期間與 Demo）。取得的表存成快照（Snapshot Mode 讀它） |
| DD-SRC-8 | **加油站快照。** 由 SRC-6 的轉換器把 dataset 6065 轉成 FP-1 的站清單與營業時間的規則；轉換後的快照（公開資料，附出處）放進 git：`src/moto_copilot/sources/snapshots/stations-cpc-<YYYYMMDD>.json`（D-15）。原檔不進 git |
| DD-SRC-9 | **新模組的允許清單。** `tests/test_sources_fuel_val2.py` 的允許集合（CL-SRC-1）一次加入 v2 的全部模組：`forecast.py`、`dusk.py`、`stations.py`；由 SRC-7 進行（第一張），其他 Ticket 不改該檔 |
| DD-SRC-10 | **讀取原始檔的授權。** SRC-4、SRC-5、SRC-6 的 Executor 可以唯讀地讀 `../cwa-probe-raw/`、`../src-stations-raw/` 中的公開資料檔，只用來確認鍵名、值的格式與營業時間的寫法（CL-SRC-9：原始回應是權威）；測試仍只用合成資料；原始檔的任何內容不進 git（轉換後的加油站快照除外，D-15） |

### 12.3 Tickets（v2）

每張 Ticket 的 Issue 內文＝第 5.0 節全文＋本節該 Ticket 的表＋一行引用：「Spec：SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節與第 12 節；所屬 Outcome Contract：OC-1」。第 5.0 節的「不得修改」照用，另加：只能新增或修改該 Ticket 表中列出的檔。

**SRC-7 氣象署的查詢參數**

| 項目 | 內容 |
| --- | --- |
| 範圍 | `cwa.py` 的 `fetch` 增加封閉的查詢參數：`time_from`、`time_to`（→ `timeFrom`、`timeTo`，值 `YYYY-MM-DDThh:mm:ss`）、`dates`（→ `Date`，`YYYY-MM-DD` 以逗號連接，最多 62 個）、`county_names`（→ `CountyName`，名稱以逗號連接）、`limit`、`offset`（非負整數，`limit` 1～10,000）；其他照舊。`probe.py` 的 `--request` 語法對應地增加 `;timeFrom=…`、`;timeTo=…`、`;Date=…`、`;CountyName=…`、`;limit=…`、`;offset=…`。DD-SRC-9 的允許集合 |
| 檔 | `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`、`tests/test_sources_fuel_val2.py`（只限 CL-SRC-1 那一個斷言的允許集合） |
| AC | (1) 每個新參數的 URL 形式正確；不合語法的值在送出之前拒絕；授權碼仍只在 header。(2) 參數名稱是封閉的，沒有任意的鍵值。(3) SRC-1、SRC-2 的既有測試全部通過。(4) 允許集合是 `{__init__, fuel, cwa, road_events, forecast, dusk, stations}.py`，前四個斷言不變。(5) 沒有網路 |
| 依賴 | 無 |
| 高風險類別 | H-1（判定 3.1 第 2 項） |

**SRC-4 預報快照與查詢（`sources/forecast.py`）**

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `parse_forecast(response_bytes, *, dataset_id, fetched_at) -> ForecastSnapshot`：E-1 的結構（`Locations[].Location[]` 的 `LocationName`、`Geocode`、`WeatherElement[]`）；只取降雨機率的元素（3 小時或 12 小時；元素名稱與值的鍵名以 DD-SRC-10 確認後寫成常數）；`success` 不是 `"true"` 是失敗（CL-SRC-2）；值不是 0～100 的整數（含空白、`-`）記為 `null`。`level` 由資料集代號的封閉對照決定（`F-D0047-089`、`F-D0047-091` 是 `county`；鄉鎮層級的代號在 W-SRC-PROBE-2 之後以 CL 加入）。(2) `merge(short, long)`：DD-SRC-6。(3) `pop_for(snapshot, geocodes, window_start, window_end) -> PopResult(pop_max, status, periods)`：SPEC-001 7.13 第 2、4、5 項——所列地點中與窗重疊的時段全部採用、取最高；任一地點在窗內有沒有涵蓋的部分而已涵蓋的部分沒有 ≥70 時是 `null`（`OUT_OF_COVERAGE`）；值是 `null` 時 `FORECAST_UNAVAILABLE`；有 ≥70 時照常回傳（FAIL 優先由 W-VAL-R3 依規則 3 判定）；地點不在快照中時 `null`（`AREA_UNMAPPED`）。(4) 快照的序列化與讀取（嚴格 JSON；`snapshot_at`、`dataset_id`、`level`、原始回應的 SHA-256） |
| 檔 | `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`、`tests/fixtures/sources/`（合成的回應） |
| AC | (1) 合成的 3 小時與 12 小時回應各被正確解析；時點的元素被忽略。(2) `success` 不是 `"true"`、結構缺鍵、重複的鍵、非 UTF-8 時是明確的失敗，不回傳部分的資料。(3) 合併的邊界：3 小時的涵蓋結束之後才用 12 小時的時段。(4) `pop_for` 的每一種狀態各有案例，含窗跨過兩個時段、跨過涵蓋的終點、多個地點取最高、空白值。(5) `level = county` 的快照可以被讀取與查詢，但模組說明與型別清楚標示它不是規則 3 的鄉鎮預報（DD-SRC-5）。(6) 不讀環境變數、不連網、不寫檔（除了呼叫者指定的快照輸出）。(7) 用語：不把降雨機率寫成官方警特報 |
| 依賴 | 無（鍵名以 DD-SRC-10 確認） |
| 高風險類別 | H-4（缺漏、超出涵蓋時是 UNKNOWN 的原因，不補值，判定 3.4 第 3 項）、H-3（判定 3.3 第 4 項） |

**SRC-5 暮光終（`sources/dusk.py`）**

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `parse_dusk_table(response_bytes, *, fetched_at) -> DuskTable`：E-4 的結構；每個 `CountyName` 每個 `Date` 的 `EndCivilTwilightTime`，時刻接受 `HH:MM` 與 `HH:MM:SS`（以 DD-SRC-10 確認實際寫法）；不合格的值記為該日不可用；`success` 不是 `"true"` 是失敗。(2) `dusk_for(table, county_name, plan_date, *, data_mode) -> DuskInput`（TL-1）：有值時 `civil_dusk` 是 `plan_date` 當天該時刻（`+08:00`），`evidence` 是 `EV-DUSK`（`snapshot` 時 `snapshot_at` ＝ `fetched_at`；`live_api` 時 `fetched_at`）；日期不在表中或縣市不在表中是 `NO_SOURCE`；值不合格是 `SOURCE_ERROR`；兩者 `civil_dusk` 都是 `None`。縣市名稱逐字比對（呼叫者給氣象署的 `CountyName`）。(3) 表的序列化與讀取 |
| 檔 | `src/moto_copilot/sources/dusk.py`、`tests/test_sources_dusk.py`、`tests/fixtures/sources/`（合成的回應） |
| AC | (1) 合成回應的每一種情形各有案例（有值、日期缺、縣市缺、值不合格、`success` 不是 `"true"`）。(2) 輸出通過 `planner.types.DuskInput` 的檢查與 `plan` 的 Evidence 驗證。(3) 規則 1 對 `NO_SOURCE` 而 ETA 沒有超過期限時是 UNKNOWN（以 `validator` 的既有函式在合成輸入上證明）。(4) 不連網、不讀環境變數 |
| 依賴 | 無 |
| 高風險類別 | H-4（判定 3.4 第 3 項） |

**SRC-6 加油站快照（`sources/stations.py`）**

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `convert_cpc(raw: bytes, *, retrieved: date) -> dict`：嚴格 JSON 的陣列；每筆恰有 E-6 的 29 個欄位（鍵集合不符就拒絕整份）；FP-1：`station_ref` ＝ `站代號`、`name` ＝ `站名`、`lat` ＝ `緯度`、`lon` ＝ `經度`（int 轉成 float）、`on_freeway` ＝ `國道高速公路 == 1`。**核對**：`站名` 含「服務區」的每一筆 `國道高速公路` 都必須是 1，否則拒絕（無法確認對應，route 至 DA）。座標超出 [21.8, 26.5] × [118.0, 122.2] 的筆排除並計數。`營業中` 的兩個值必須正好是封閉對照中的一組（營業：`營業中`、`是`、`Y`、`1`；不營業：`暫停營業`、`休息中`、`否`、`N`、`0`），否則拒絕；不營業的站的營業時間是 `[]`（FU-6：當天不營業）。(2) **營業時間的規則**（`營業時間` 的字串 → `hours_rule`）：只認封閉的寫法——24 小時（`24小時`、`24H`、`全天`）；每日一段 `HH:MM` 或 `HHMM`，以 `-`、`~`、`～`、`－` 分隔，允許跨午夜；其他一律 `null`（沒有資料 → 規則 2 的 UNKNOWN），不猜測。(3) `station_snapshot_version` ＝ `cpc-6065-<YYYYMMDD>-<轉換後內容的 SHA-256 前 10 碼>`（內容不同時版本不同，CL-RTE-5 第 3 項）。(4) 快照含 `source`：資料集名稱「台灣中油公司加油站服務資訊」、提供機關「台灣中油股份有限公司」、data.gov.tw dataset 6065、授權「政府資料開放授權條款－第1版」、資料集的更新日期 2024-05-24、取得日期、原檔的 SHA-256；`attribution` 一句（供 README 與介面引用）。(5) `station_inputs(snapshot, plan_date, *, evidence) -> StationInputs`（TL-2）：FP-1 的站清單（國道服務區的站也列出，由 `routes` 依 FP-2 排除）、FU-6 的當日時段（跨午夜拆成兩段）、`station_snapshot_version`、`EV-STATION`（`snapshot`，`snapshot_at` ＝ 取得日期） |
| 檔 | `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py`、`tests/fixtures/sources/`（合成的資料） |
| AC | (1) 每一條規則（鍵集合、服務區的核對、座標的排除、`營業中` 的對照、每一種營業時間的寫法與 `null`、跨午夜、版本字串）各有合成案例。(2) 輸出通過 `routes.build_catalog` 的 FP-1 檢查與 `sources.fuel` 的 FU-6 檢查。(3) 轉換是確定的：同一輸入兩次的輸出位元相同。(4) 不連網、不讀環境變數 |
| 依賴 | 無 |
| 高風險類別 | H-4（營業時間不明時是 UNKNOWN、不預設營業，判定 3.4 第 3 項）、H-3（資料來源與限制的陳述，判定 3.3 第 4 項） |

### 12.4 Lightweight 的資料 work items

| ID | 內容 | 網路 | 依賴 |
| --- | --- | --- | --- |
| **W-SRC-APIDOC** | 取得氣象署開放資料 API 的說明文件（OpenAPI／Swagger 的 JSON）一次，存到 `../cwa-probe-raw/`；從中只記錄：鄉鎮層級預報資料集（逐 3 小時與一週）的代號（至少南投縣與 E2 路線可能經過的縣市），它們與 `A-B0062-001` 接受的查詢參數（地點、日期、時間、筆數）。不使用授權碼。最多 2 個 GET；網址是候選（NOT VERIFIED），兩個都不成功就停止並 route 至 DA | 只有 `opendata.cwa.gov.tw`（D-3 的主機；不帶授權碼） | 無 |
| **W-SRC-PROBE-2** | 以 SRC-7 之後的工具，對氣象署送出最多 3 個請求：南投縣的鄉鎮層級 3 小時與一週預報（代號與地點參數依 W-SRC-APIDOC；`仁愛鄉`），以及 `A-B0062-001` 的 2026-12-01～2027-01-31（日期參數依 W-SRC-APIDOC）。CL-SRC-4、CL-SRC-8 照用；原始回應存到 `../cwa-probe-raw/`，摘要進 git。之後以 CL 寫定鄉鎮層級的代號與 SRC-4 的 `level` 對照 | 只有 `opendata.cwa.gov.tw`（D-3；授權碼依 D-14 的變數） | SRC-7 的 audit closure、W-SRC-APIDOC |
| **W-SRC-STATIONS-CONVERT** | 以 SRC-6 的轉換器離線轉換 `../src-stations-raw/stations-6065.json`（先核對 SHA-256 `f5fc0551…7e9d`），寫出 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 並以本機 commit 進 git；worklog 記錄筆數、排除數、各營業時間寫法的計數與 `null` 的計數。`null` 的站超過全部的 20% 時停止並 route 至 DA（營業時間的寫法需要擴充） | 無 | SRC-6 的 audit closure |

### 12.5 依賴、並行（m9）與時程

- **之後的依賴**：W-CON-WX、W-VAL-R3 ← SRC-4、W-SRC-PROBE-2（鄉鎮層級）、W-RTE-TOWN（路段對應鄉鎮；需要鄉鎮界線檔，B-E2-5）；E2 的凍結資料（W-E2-DATA）← SRC-3～SRC-6、W-SRC-PROBE-2、W-SRC-STATIONS-CONVERT。W-CON-WX、W-VAL-R3、W-RTE-TOWN 都還沒有 derive。
- **並行的配對**（檔案不重疊）：SRC-7 ∥ SRC-4 → SRC-5 ∥ W-SRC-APIDOC → SRC-6 ∥ W-SRC-PROBE-2 → W-SRC-STATIONS-CONVERT ∥ W-RTE-TOWN（若界線檔已取得）→ W-CON-WX ∥ W-VAL-R3（derive 時確認檔案不重疊）→ W-E2-DATA、W-E2-BANK → 第二階段。SPEC-E2 的 SIA R2 與 phase acceptance 在另一個 worktree，與這些不衝突。SPEC-SRC 的 SIA 在 SRC-1～SRC-7 結案之後；第二階段只要求 D-9 的項目各自經 audit 結案（CL-E2-16），SIA 可以在第二階段之後。
- **時程的核對**（今天 11/28）：11/29 SRC-7、SRC-4（含 R1）；11/30 SRC-5、W-SRC-APIDOC；12/1 SRC-6、W-SRC-PROBE-2；12/2 W-SRC-STATIONS-CONVERT、鄉鎮層級的 CL；12/2～12/4 W-RTE-TOWN；12/4～12/7 W-CON-WX、W-VAL-R3；12/7～12/8 W-E2-DATA、W-E2-BANK；12/9 第二階段。**每一步都沒有餘裕，而且有三個外部前提**：鄉鎮層級的預報資料集存在（W-SRC-APIDOC）、日期參數有效（W-SRC-PROBE-2）、鄉鎮界線檔（B-E2-5）在 12/2 之前取得。任一步需要第二個 audit cycle，第二階段就會晚於 12/9；本 DA 判斷這個風險高，建議 Orchestrator 現在就向 acceptor 報告「12/9 是最早的日期，延後的可能性高」。

### 12.6 給 acceptor 的問題（D-19：標有建議選項者由 Orchestrator 採用建議選項並記錄）

**問題 S2-1：鄉鎮界線檔（B-E2-5）**

> 規則 3 要把路段對應到鄉鎮（`DESIGN.md` §4.2、P-4：內政部國土測繪中心的鄉鎮市區界線）。界線檔還沒有取得。怎麼取得？
> - (A) Agent 下載一次：網路只連到 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外、與 repo 同一層的 `../src-boundary-raw/`；不進 git；授權依資料集的條款記錄 (Recommended)
> - (B) 我自己下載，放在 repo 之外的路徑，再告訴 Agent
> - (C) 先不取得：規則 3 的產品判定維持 BLOCKED

**問題 S2-2（條件式，只在 W-SRC-APIDOC 找不到鄉鎮層級的預報資料集時才提出）：**

> 氣象署的開放資料沒有鄉鎮層級的預報（只有縣市層級）。規則 3 依 P-4 要以鄉鎮的預報判定。要：
> - (A) 規則 3 改用縣市層級的預報：路段對應到縣市，報告與介面寫明「以縣市預報判定」，比鄉鎮粗 (Recommended)
> - (B) 不改：規則 3 的產品判定維持 BLOCKED，E2 的 A3 不能執行

W-SRC-PROBE-2 的請求在 D-3（網路只到氣象署、在授權的 work item 中使用授權碼）之內，不另外提問。

Decision: SPEC-SRC v2 derived — SRC-4（預報快照與 `pop_for`，`level` 區分縣市與鄉鎮，規則 3 只用鄉鎮）、SRC-5（暮光終，需要日期參數）、SRC-6（加油站快照，封閉的營業時間寫法，其他為 `null`）、SRC-7（查詢參數，含允許清單）；W-SRC-APIDOC、W-SRC-PROBE-2、W-SRC-STATIONS-CONVERT 是 Lightweight；12/9 的第二階段沒有餘裕且有三個外部前提；問題 S2-1（建議 A）與條件式的 S2-2（建議 A）；沒有 escalation。

## 13. Clarifications（SPEC-SRC v2，2026-11-28）

由 Design Authority 在 SRC-7（#60）的 R1 之前寫定（run record 事件 164；orch-default §7 P6）。依據：實作 `6420b13`、允許清單 `0a184d8`、worklog `docs/governance/records/worklog/issue-60.md`（`a97305a`）第 5、7、8、10 節，以及本 DA 對 `git diff 6420b13^ 6420b13 -- tests/test_sources_cwa.py tests/test_cwa_probe.py` 的核對。兩條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**SRC-7 不需要 correction**。CL-SRC-1～CL-SRC-12 與第 12 節不變。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-13 | 第 12.3 節 SRC-7 AC(3)；CL-SRC-1；SRC-7 | **既有測試的三處盤點型斷言（C-1）：在契約內。** (1) AC(3)「SRC-1、SRC-2 的既有測試全部通過」的意思是既有的**行為**斷言不改、全部通過；「介面恰為…」「呼叫恰為…」這類**盤點型**斷言列舉的正是 SRC-7 依範圍要擴充的東西，它們必須隨範圍延伸，否則範圍本身無法完成。延伸的條件：原有的項目全部保留、只加上本 Ticket 範圍內的新項目、斷言仍是「恰為」（不改成「包含」或刪除）。(2) 本 DA 核對 diff：被刪除的既有行只有三處——`fetch` 的參數清單（改為原四個名稱之後接 `SRC7_PARAMETERS`，仍是 `==`，另加上新參數都是 keyword-only、沒有 `**`／`*`）；`EXPECTED_CALLS` 以 `|=` 加入 9 種呼叫（原集合的文字不變）；`MUTANTS["H1 an order of names not checked"]` 的突變點改到新的順序檢查（`REQUEST_PARTS.index(name) <= last` → `name in found`：仍是「去掉順序、保留只出現一次」的同一個突變，標籤與檢查函式不變，仍被抓到）。三處都符合 (1)。(3) Reviewer 的 R1 以 `git diff` 核對同一件事：既有測試沒有其他被刪除或改寫的行；9 種新呼叫只來自新的檢查函式（worklog 第 8.1 節）；沒有新的匯入 |
| CL-SRC-14 | 第 12.3 節 SRC-7 範圍與 AC(1)、(2)；判定 3.1 第 2 項（H-1）；W-SRC-PROBE-2；SRC-5 | **比 §12.3 更嚴格的拒絕（C-2）：在契約內；不阻擋 W-SRC-PROBE-2。** (1) `time_from` 晚於 `time_to` 拒絕（相等接受）、時間與日期必須實際存在、型別恰為 `str`／`int`（`bool` 與子類別拒絕）、探測工具的數字是純十進位：每一項都只拒絕 §12.3 的語法之內不可能是有意的請求、或可能把其他文字帶進 URL 的值，屬 HOW 的範圍；拒絕發生在送出之前、訊息不重複值，符合 H-1 的 fail closed。D-60-5～D-60-11 也在契約內。(2) **W-SRC-PROBE-2**：南投縣的鄉鎮層級預報以 `location_names` 與 W-SRC-APIDOC 找到的代號送出，不受 (1) 影響；`A-B0062-001` 的 2026-12-01～2027-01-31 若用 `dates`，恰為 62 個存在的日期（12 月 31 天＋1 月 31 天），等於上限、不超過；若用 `time_from`／`time_to`，`2026-12-01T00:00:00` 早於 `2027-01-31T23:59:59`。所以 (1) 的任何一項都不會擋住這些請求。(3) **會擋住的情形不在 (1)，而在 §12.3 的語法本身**：W-SRC-APIDOC 若顯示氣象署接受的形式與 §12.3 不同（例如日期參數是 `timeFrom=YYYY-MM-DD`、名稱不是 `Date`、`:` 必須編碼），W-SRC-PROBE-2 不以繞過的方式送出，先停止並 route 至 DA，由 clarification 修改 SRC-7 的封閉語法（之後的修改是 D-9 的錯誤修正或第二張 Ticket）。D-60-5 的「`:` 不編碼」是否被接受仍是 NOT VERIFIED，由 W-SRC-PROBE-2 核對；被拒絕時依 CL-SRC-4、CL-SRC-8 停止並 route 至 DA。(4) **呼叫者的義務**：SRC-5 與之後的取得腳本（W-E2-WX、W-SRC-PROBE-2）傳入恰為 `str` 的時間、日期與名稱，恰為 `int` 的數；`datetime`／`date` 物件由呼叫者先寫成 §12.3 的字串 |

Decision: CL-SRC-13（SRC-7 的三處盤點型斷言依範圍延伸，在 AC(3) 之內）、CL-SRC-14（更嚴格的拒絕在契約內，不阻擋 W-SRC-PROBE-2；若 W-SRC-APIDOC 顯示的形式與 §12.3 不同，先 route 至 DA）；SRC-7 不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續）。** 由 Design Authority 依 SRC-4（#61）的 C-1 寫定（run record 事件 169；worklog `docs/governance/records/worklog/issue-61.md`，`3812290`），在 SRC-5（#62）、SRC-6（#63）派工之前。依據：`tests/test_sources_road_events.py` 的 `test_the_fixture_files_are_hand_written_synthetic_scenarios` 以 `FIXTURES.iterdir()` 斷言 `tests/fixtures/sources/` 恰為 SRC-3 的三個情境檔（`git ls-files tests/fixtures/sources` 也恰為這三個）。Clarification（治理 §5.3 type 2），不改變 accepted 語義；SRC-3、SRC-4 都不需要 correction。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-15 | 第 12.3 節 SRC-4、SRC-5、SRC-6 的「檔」列；SRC-3（#57，已結案）的測試；SRC-5、SRC-6 的 Issue 內文 | **合成的回應與資料不放進 `tests/fixtures/sources/`（C-1，選 (b)）。** (1) `tests/fixtures/sources/` 維持 SRC-3 的三個情境檔；SRC-3 已結案的測試**不修改**（它是「情境檔是手寫的合成資料」這個 dispatch 規則的證據，放寬它要重開已審查的範圍，而 (b) 不需要）。(2) SRC-4、SRC-5、SRC-6 表中的「`tests/fixtures/sources/`（合成的回應／資料）」改讀為：**合成的回應與資料寫在該 Ticket 自己的測試檔中**（以 `bytes` 常數或在測試內組成；非 UTF-8、重複的鍵等位元組層級的案例同樣可以在測試內產生）。確實需要獨立檔案時，只能放在該 Ticket 專用的新目錄 `tests/fixtures/sources_dusk/`（SRC-5）或 `tests/fixtures/sources_stations/`（SRC-6），不得放在 `tests/fixtures/sources/` 之內（含子目錄，`iterdir` 會列出它），檔案仍只能是手寫的合成資料，不得複製 `../cwa-probe-raw/`、`../src-stations-raw/` 的任何內容（DD-SRC-10）。(3) SRC-4 的做法（合成回應在 `tests/test_sources_forecast.py` 內）符合 (2)，「檔」列中沒有用到的 `tests/fixtures/sources/` 不是缺漏。(4) Orchestrator 建立 SRC-5、SRC-6 的派工內容時引用本條；Issue 內文若已含舊的「檔」列，以本條為準，不需要修改 Issue。(5) SPEC-WX 的 WX-1 使用 `tests/fixtures/routes_towns/`，不受影響 |

Decision: CL-SRC-15 — 採 (b)：SRC-5、SRC-6 的合成回應與資料寫在各自的測試檔中（必要時用專用的新目錄 `tests/fixtures/sources_dusk/`、`tests/fixtures/sources_stations/`），`tests/fixtures/sources/` 與 SRC-3 的測試不變；SRC-3、SRC-4 不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續二）。** 由 Design Authority 依 SRC-5（#62）的 C-1、C-5 寫定（run record 事件 177；實作 `19e5117`；worklog `docs/governance/records/worklog/issue-62.md`，`c140ca8`）。C-6 寫在 `derivation-spec-wx.md` 的 CL-WX-5。Clarification（治理 §5.3 type 2），不改變 accepted 語義；SRC-5 不需要 correction，它的 R1 照常進行。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-16 | 第 12.4 節 W-SRC-PROBE-2；SRC-4、SRC-5；DD-SRC-7、DD-SRC-10；W-E2-DATA | **以產品的解析器核對 W-SRC-PROBE-2 的回應（C-1），與模擬的暮光終（C-5）。** (1) **W-SRC-PROBE-2 加一個離線步驟**：原始回應存到 `../cwa-probe-raw/` 之後，以 `sources.dusk.parse_dusk_table` 解析 `A-B0062-001` 的回應，以 `sources.forecast.parse_forecast` 解析兩個鄉鎮層級的預報回應；摘要（進 git）只記錄：成功或失敗的原因（`unsuccessful`、`structure` 等固定代碼）、縣市數或地點數、日期或時段的最早與最晚、沒有值的日數或時段數、`level`。不記錄任何地點名稱以外的值，名稱也只在 CL-SRC-8 已允許的範圍內。(2) **順序**：該步驟只用已經以 independent audit 結案的模組；`parse_forecast` 只在鄉鎮層級的資料集代號經 clarification 加入 `DATASETS` 之後才解析鄉鎮的回應（之前它會以 `unknown_dataset` 拒絕，這是預期的，不是缺陷）。SRC-5 或 SRC-4 在 W-SRC-PROBE-2 執行時還沒有結案，就先只存回應，該步驟在結案後補做並在 worklog 另記一節；不為此重新送出請求。(3) **被拒絕時**：`structure` 或 `unsuccessful` 使該步驟停止並 route 至 DA；Executor 不修改 `dusk.py`、`forecast.py`，也不改寫回應。日期參數的回應若是不同的結構（例如 `locations` 是陣列），由 DA 以 clarification 決定解析器的修改（D-9 的錯誤修正或新的 Ticket）。(4) **模擬的暮光終（C-5）**：`sources.dusk` 只讀氣象署的真實回應與由它寫出的表，所以 `simulated = false` 是正確的，不改。E2 的暮光終預設是真實的（W-SRC-PROBE-2 取得的 2026-12-01～2027-01-31 的表）；W-E2-DATA 若有任何題目使用模擬的暮光終（例如該表沒有取得），**由 W-E2-DATA 負責**：不經 `dusk_for`，另外組成 TL-1 的 `DuskInput`，`EV-DUSK` 依 SPEC-001 的模擬標示（`source_type` `simulated`、`simulated = true`），凍結資料檔中該項的 `origin` 是 `simulated`（BK-5）；這一點寫進 W-E2-DATA 的 derivation，owner 是 DA |

**Clarification（2026-11-28，續三）。** 由 Design Authority 依 W-SRC-APIDOC 的結果寫定（run record 事件 179；worklog `docs/governance/records/worklog/20261128-src-apidoc.md`，`2d02c17`；文件 `../cwa-probe-raw/apidoc/apidoc-v1.yaml`，SHA-256 `7147380d…3487`，Swagger 2.0）。本 DA 只依 worklog 第 3.3 節的參數名稱、格式與資料集代號，沒有另外讀文件。SRC-7（#60）、SRC-4（#61）都已結案（事件 174～176）。CL-SRC-17 是對 SPEC-SRC v1 §4.2 自身錯誤的更正（參數名稱），以新的 Ticket SRC-8 實作；它不改變 accepted 語義（DESIGN、SPEC-001、acceptor 的決定都沒有指定參數的拼法）。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-17 | SPEC-SRC v1 §4.2（SRC-1 的 `locationName`、`elementName`）、SRC-2、SRC-7；E-3、CL-SRC-12；新 Ticket SRC-8；第一階段紀錄 R-S2 | **M-1：查詢參數的名稱是 `LocationName`、`ElementName`。** (1) 文件中本專案使用的資料集（`F-D0047-*` 與 `A-B0062-001`）的名稱是首字大寫的 `LocationName`、`ElementName`；小寫只出現在本專案不使用的 `F-C0032-001`、`O-A0006-002`、`W-C0033-*`。SRC-1 依本 DA 在 §4.2 寫的小寫名稱實作，所以這是**規格的錯誤**，不是 Executor 的缺陷；E-3「`locationName` 沒有作用」的觀察很可能就是這個原因（NOT VERIFIED，由 W-SRC-PROBE-2 的 `ElementName` 篩選核對，CL-SRC-19 (3)）。(2) **以新的 Ticket SRC-8 修正**（下表），不以 SRC-1、SRC-7 的 correction cycle：兩者都已結案。SRC-8 是第一階段紀錄 R-S2 (a) 的錯誤修正（`cwa.py` 在 EF-6；本條就是它的 DA decision record），加上 (b) 的 D-9 項目（`forecast.py` 的資料集代號，CL-SRC-19），以 independent audit 結案。(3) 已存的探測摘要（`experiments/cwa_probe/results/probe-20261128*.json`）與 run 1、run 2 的原始回應不改；它們以當時的名稱如實記錄 |
| CL-SRC-18 | DD-SRC-7；SRC-7 的 `time_from`／`time_to`、`dates`；CL-SRC-14 (2)；W-SRC-PROBE-2；SRC-5；SRC-8 | **M-2：暮光終以 `Date` 取得。** (1) `A-B0062-001` 的 `timeFrom`／`timeTo` 是 `yyyy-MM-dd`，SRC-7 的 `time_from`／`time_to`（`yyyy-MM-ddThh:mm:ss`，預報資料集的形式）不能表達；**W-SRC-PROBE-2 與之後的取得一律用 `dates`**（→ `Date`，`yyyy-MM-dd` 的陣列；文件上限 180 個，SRC-7 的上限 62 個仍適用，DD-SRC-7 的 2026-12-01～2027-01-31 恰為 62 個）。CL-SRC-14 (2) 中「若用 `time_from`／`time_to`」那一句對 `A-B0062-001` 不再適用。(2) SRC-8 使 `fetch` 在 `dataset_id` 是 `A-B0062-001` 時拒絕 `time_from`、`time_to`（送出之前，固定訊息），避免以錯誤的形式送出；SRC-7 的時間語法對預報資料集不變。不為 `A-B0062-001` 的日期形式另加參數（`dates` 已足夠） |
| CL-SRC-19 | DD-SRC-5、第 12.3 節 SRC-4 (1) 的 `level` 對照、第 12.4 節 W-SRC-PROBE-2、第 12.6 節 S2-2；SPEC-WX DD-WX-9、DD-WX-10、CL-WX-2；W-E2-WX | **鄉鎮層級的資料集與 W-SRC-PROBE-2 的計畫（v2）。** (1) **S2-2 不成立**：鄉鎮層級的預報存在（`F-D0047-001`～`-087` 的單號，每個縣市一組 3 天逐 3 小時與 1 週），所以 S2-2 不提出，DD-SRC-5 與 DD-WX-9 的鄉鎮路徑照原設計。(2) **`forecast.DATASETS`**（SRC-8）：加入 worklog 第 3.3 節表中的 **22 個縣市 × 2＝44 個代號**，`level` 都是 `township`；3 天的一組是 `("township", "3小時降雨機率", 3)`，1 週的一組是 `("township", "12小時降雨機率", 12)`；既有的 `F-D0047-089`、`-091` 仍是 `county`。全部加入而不只南投縣，是因為 E2 的路線與 Demo 會經過哪些縣市還沒有決定（G2-5），代號是文件所列的封閉集合，加入不需要網路；資料的結構由 W-SRC-PROBE-2 以南投縣的兩組核對，其他縣市假設同一結構（同一文件的同一說明），在 W-E2-WX 取得時由 `parse_forecast` 的拒絕把關。`forecast.py` 檔中「鄉鎮的代號在 W-SRC-PROBE-2 之後加入」的說明由 SRC-8 改為引用本條。`F-D0047-093`（以 `locationId` 一次查最多 5 個縣市）**不使用**：`locationId` 不在 `cwa.py` 的封閉參數中；W-E2-WX 依縣市逐一取得（請求數由它的 derivation 決定，屬 D-3）。(3) **W-SRC-PROBE-2 的計畫（取代第 12.4 節該列的請求內容）**：SRC-8 結案之後，以 SRC-8 之後的 `probe.py` 送出恰好 3 個請求，各一次、不重試：(a) `F-D0047-021` 加 `ElementName=3小時降雨機率`；(b) `F-D0047-023` 加 `ElementName=12小時降雨機率`；(c) `A-B0062-001` 加 `Date` 的 62 個日期（2026-12-01～2027-01-31），不給 `CountyName`（取得全部 22 個縣市：E2 的路線終點所在的縣市還沒有決定，CL-WX-5）。**(a)、(b) 不給 `LocationName`**：CL-WX-2 (4)(c) 需要南投縣的全部鄉鎮。不給 `limit`、`offset`。CL-SRC-4、CL-SRC-8 照用；原始回應存到 `../cwa-probe-raw/run3/`，摘要進 git。(4) **離線核對**（CL-SRC-16 的步驟，加上）：(a)、(b) 的回應中每個地點的 `WeatherElement` 是否只有所篩選的元素——是，則 M-1 的修正被確認；否則（回應仍有全部元素）記錄並 route 至 DA，但不停止，資料仍可用（`parse_forecast` 只讀降雨機率）。(c) 的回應是否恰有 22 個縣市、每個縣市恰有 62 個日期；不足時記錄並 route 至 DA，不另外送出請求。暮光終的值是否都是 `HH:MM` 或 `HH:MM:SS` 由 `parse_dusk_table` 的結果記錄（沒有值的日數）。(5) **授權**：3 個請求都只到 `opendata.cwa.gov.tw`、授權碼依 D-14 的變數放在 header，屬 D-3（第 12.4 節已寫明不另外提問）。預報只查南投縣，與 D-13 的範圍相同；暮光終的 22 個縣市是一個請求的公開資料，不含任何私有內容，也在 D-3 的「在授權的 work item 中使用它取得」之內。**不需要 acceptor** |

**SRC-8 參數名稱的修正與鄉鎮層級的資料集代號**

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `cwa.py`：`location_names`、`element_names` 寫進查詢時的名稱改為 `LocationName`、`ElementName`（Python 的參數名稱不變；`QUERY_NAMES` 與說明同步）；任何地方都不再送出小寫的 `locationName`、`elementName`。(2) `cwa.py`：`dataset_id == "A-B0062-001"` 時，給了 `time_from` 或 `time_to` 就在送出之前拒絕（CL-SRC-18 (2)）。(3) `probe.py`：`--request` 的部分名稱改為 `LocationName`、`ElementName`（舊的小寫名稱拒絕），`REQUEST_PARTS` 的順序以新名稱取代舊名稱；摘要的 `request` 依新名稱。(4) `forecast.py`：`DATASETS` 加入 CL-SRC-19 (2) 的 44 個代號，說明改為引用本條；解析與查詢的程式不變 |
| 檔 | `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`、`src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py` |
| AC | (1) 給 `location_names`、`element_names` 時 URL 恰含 `LocationName=`、`ElementName=`，不含小寫的名稱；值的編碼與檢查照舊；授權碼仍只在 header。(2) `A-B0062-001` 與 `time_from`／`time_to` 的組合在送出之前拒絕，`dates` 照常接受；預報資料集的 `time_from`／`time_to` 照常接受。(3) 探測工具接受新名稱、拒絕舊名稱，順序與「各一次」的規則照舊。(4) `DATASETS` 恰為 46 個代號（2 個 `county`＋44 個 `township`），與 worklog 第 3.3 節的表逐一相同（測試中寫出整張表）；以一個新代號的合成回應呼叫 `parse_forecast`，`level` 是 `township`。(5) 既有測試中斷言小寫名稱的部分改為新名稱——這些斷言記錄的正是規格的錯誤（CL-SRC-17），worklog 逐一列出；其他既有測試不改（CL-SRC-13 的原則）。(6) 兩個 `prompts.py`、FM-6、`experiments/e2/` 不變；不連網 |
| 依賴 | 無（SRC-7、SRC-4 已結案） |
| 高風險類別 | H-1（判定 3.1 第 2 項；授權碼的位置不變）、H-4（判定 3.4） |
| Audit | Independent R1（第一階段紀錄 R-S2）；R1 的 subject 是 SRC-8 的實作 commit |

W-SRC-PROBE-2 的依賴改為：**SRC-8 的 audit closure**（取代「SRC-7 的 audit closure」）、W-SRC-APIDOC（已完成）。SPEC-SRC v2 的 SIA 範圍包含 SRC-8。時程：SRC-8 約半天（含 R1），W-SRC-PROBE-2 仍可在 12/1 進行；`derivation-spec-wx.md` 第 10 節的其他日期不變。

Decision: CL-SRC-17（M-1：名稱改為 `LocationName`、`ElementName`，以新 Ticket SRC-8 修正，SPEC-SRC v1 §4.2 的錯誤）、CL-SRC-18（M-2：暮光終用 `Date`，SRC-8 對 `A-B0062-001` 拒絕 `time_from`／`time_to`）、CL-SRC-19（S2-2 不成立；`DATASETS` 加入 44 個鄉鎮代號；W-SRC-PROBE-2 是 3 個請求：`F-D0047-021`、`-023` 以 `ElementName` 篩選、`A-B0062-001` 以 62 個 `Date`，依賴 SRC-8 的 closure）；不需要 acceptor；沒有 escalation。

**Clarification（2026-11-28，續四）。** 由 Design Authority 依 SRC-8（#69）的 C-1、C-2 寫定（orch-default §7 P6；實作 `8fba294`，父 commit `e52d2ac`；worklog `docs/governance/records/worklog/issue-69.md`，`20b73c1`，第 8.1 節）。本 DA 以 `git diff 8fba294^ 8fba294 -- tests/test_sources_forecast.py tests/test_sources_cwa.py` 核對被刪除的每一行。兩條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**SRC-8 在 R1 之前不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-20 | SRC-8 AC(5)；CL-SRC-13；`tests/test_sources_forecast.py`、`tests/test_sources_cwa.py` | **三個沒有小寫名稱、但在 AC(1)、AC(4) 之下不可能通過的既有斷言（C-1）：在契約內。** AC(5) 的「其他既有測試不改」以 CL-SRC-13 的原則讀：斷言列舉或依賴的正是本 Ticket 依範圍必須改變的東西時，可以延伸，條件是原意保留、仍是精確的斷言、只改到範圍所需。(a) 「不在表中」的例子由 `F-D0047-001` 改為 `F-D0047-093`：`-001` 依 CL-SRC-19 (2) 成為表中的代號；`-093` 依同一條不加入，仍是「不在表中」的例子，斷言的意思不變。(b) 「每個資料集都是 `county`」改為「`county` 的代號恰為 `F-D0047-089`、`-091`」：原斷言的意思是「縣市層級的資料集不能被當成鄉鎮」，新的寫法保留它並仍是 `==`；44 個 `township` 代號由 AC(4) 的新測試逐一核對。(c) 禁止程式中出現 `Location` 的掃描（它防的是追隨 HTTP `Location` header 的重新導向）：先斷言 `LocationName` 恰出現 2 次，只移除 `'LocationName='` 與 `'LocationName'` 兩個字面值，之後照原清單掃描——其他任何位置的 `Location` 仍被拒絕，而且多出第三個 `LocationName` 也會失敗。原測試能通過只是因為小寫的拼法。三處都符合原則；R1 以 diff 核對沒有其他被刪除或放寬的斷言（worklog 第 8.1 節的清單） |
| CL-SRC-21 | CL-SRC-18 (2)；SRC-8 範圍 (2)、AC(2) | **`time_from`／`time_to` 的拒絕只對 `A-B0062-001`（C-2）：在契約內。** (1) CL-SRC-18 (2) 只要求 `dataset_id == "A-B0062-001"` 時拒絕；那是本專案唯一使用、而且文件寫明 `timeFrom`／`timeTo` 是 `yyyy-MM-dd` 的資料集。其他代號（例如 `A-B0062-002`）本專案不使用、也沒有文件證據，不在 SRC-8 的範圍；不另外推廣規則。(2) 「`None` 以外的任何值都算有給」使空字串等值也在送出之前被拒絕，是 fail closed 的方向，正確。(3) 之後若要使用其他資料集，它的參數形式先以 W-SRC-APIDOC 的文件核對，再由 DA 以 clarification 決定 `cwa.py` 的對照；在那之前不送出其他資料集的時間參數。C-3～C-6 不在本條：C-3 由 W-SRC-PROBE-2 核對（CL-SRC-19 (4)），C-4 是 CL-SRC-19 (2) 已寫明的假設，C-5、C-6 交 R1 與派工者 |

Decision: CL-SRC-20（三處既有斷言依 CL-SRC-13 的原則延伸，在 AC(5) 之內）、CL-SRC-21（只對 `A-B0062-001` 拒絕時間參數，在 CL-SRC-18 之內；任何非 `None` 值都拒絕是正確的）；SRC-8 在 R1 之前不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續五）。** 由 Design Authority 依 SRC-6（#63）的 C-1～C-3 寫定（orch-default §7 P6；實作 `c7d29f9`，父 commit `05e04e9`；worklog `docs/governance/records/worklog/issue-63.md`，`ca79463`，第 8.1、10 節）。本 DA 只依 worklog 記錄的計數與形狀，沒有讀原始檔。依據的方向：缺漏是 UNKNOWN，不預設為營業或 PASS；不主張資料沒有說的事；一筆無法確認的紀錄不使整份公開資料無法使用，但要計數並可見。三條都是 clarification（治理 §5.3 type 2）：它們改的是本 DA 在 §12.3 SRC-6 表寫的封閉寫法（實作的 HOW），不改變 accepted 語義（FP-1、FP-2、FU-6、規則 2 的 UNKNOWN 都不變）。**SRC-6 在 R1 之前需要一個 targeted correction**（本段最後的 K-1～K-4）。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-22 | §12.3 SRC-6 範圍 (2)；D-63-3；W-SRC-STATIONS-CONVERT 的 20% 停止條件 | **`24:00` 作為結束時刻（C-1）。** (1) `24:00` 是一天結束的慣用寫法（ISO 8601 允許它表示當日的結束），意義沒有歧義，加入封閉的寫法**只限作為關的時刻**：`00:00-24:00`（以及 `HHMM` 寫法的 `0000-2400`）是 **24 小時**，與 `24小時`、`24H`、`全天` 相同；`HH:MM-24:00`（`HHMM-2400`）是**每日一段，營業到當日結束**，與 D-63-3 中「關在 `00:00`」的處理相同（一段，不跨日）。分隔符號照 §12.3 的四種。(2) 仍然是 `null`：`24:00` 作為開的時刻、`24:00-24:00`、`24:01` 以上或 `24` 之後的分不是 `00`、兩個時刻的寫法不同（一個 `HH:MM`、一個 `HHMM`）、空白，以及 §12.3 與本條以外的任何寫法。(3) D-63-3 的其他規則不變（時 00～23、分 00～59 對開的時刻與 `24:00` 以外的關的時刻照舊；開與關相同是 `null`） |
| CL-SRC-23 | §12.3 SRC-6 範圍 (1) 的 `營業中`；D-63-2；FU-6；規則 2 | **`營業中` 的值（C-2）。** (1) **`3` 是「營業狀態不明」**：意義 NOT VERIFIED，所以不當成營業、也不當成不營業。該站照常列入快照（FP-1 的站清單），但它的 `hours_rule` 是 `null`（不論 `營業時間` 寫了什麼），所以它被計畫為加油站時規則 2 是 UNKNOWN（`R2_STATION_HOURS_UNKNOWN`），永遠不是 PASS；不排除它，因為排除會使計畫以「沒有加油站」為依據，主張了資料沒有說的事。(2) **允許的值**：§12.3 的營業與不營業的封閉對照，加上 `3`（與檔中 `1` 同一型別）；檔中的值必須都在其中，而且**至少有一個營業的值**；只有一種值（例如全部營業）是允許的——取代 §12.3「兩個值必須正好是一組」與 D-63-2。任何其他值仍使整份拒絕（新的寫法需要 DA 決定，不推廣）。(3) 不營業的值照 §12.3：營業時間是 `[]`（FU-6：當天不營業） |
| CL-SRC-24 | §12.3 SRC-6 範圍 (1) 的「服務區」核對；FP-1、FP-2；W-SRC-STATIONS-CONVERT | **名稱含「服務區」而 `國道高速公路` 是 0 的站（C-3）。** (1) 原因 NOT VERIFIED（可能是國道以外的服務區，也可能是旗標錯誤）。兩種錯誤的後果不對稱：若它其實在國道上而被列入，計畫可能安排機車到不能進入的國道服務區加油；若它不在國道上而被排除，計畫只是少一個候選站（較保守）。(2) 所以**排除這些站**：不寫進快照的站清單，計數為 `excluded_service_area_unflagged`；**不**把它們標成 `on_freeway = true`（那會主張資料沒有說的「在國道上」）。(3) 名稱含「服務區」而旗標是 1：照舊（`on_freeway = true`，由 `routes` 依 FP-2 排除）；名稱不含「服務區」：旗標決定。(4) 取代 §12.3「否則拒絕」：不再整份拒絕。W-SRC-STATIONS-CONVERT 的 worklog 記錄這個計數；超過 10 筆時停止並 route 至 DA（預期是 2） |

**SRC-6 的 targeted correction（cycle 1，R1 之前；只動 `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py` 與 worklog `issue-63.md`）**

| K | 內容 |
| --- | --- |
| K-1 | CL-SRC-22：營業時間的語法加入 `24:00`／`2400` 作為關的時刻的兩種寫法；(2) 的每一種仍為 `null` 的情形各有合成案例 |
| K-2 | CL-SRC-23：`營業中` 的 `3` → 該站 `hours_rule = null`；允許的值與「至少一個營業的值」的規則；只有一種營業值的檔被接受、其他值仍整份拒絕的案例；`station_inputs` 對 `3` 的站給出 FU-6 的 `null`（規則 2 的 UNKNOWN，以既有的 `validator` 函式在合成輸入上證明一次） |
| K-3 | CL-SRC-24：名稱含「服務區」而旗標 0 的站被排除並計數（計數放在轉換結果中供 worklog 使用，不進站清單；它的值不含站名或代號）；旗標 1 照舊 |
| K-4 | 既有測試中斷言「`3`／單一值／服務區旗標 0 使整份拒絕」「`24:00` 是 `null`」的部分依 K-1～K-3 改寫，worklog 逐一列出（CL-SRC-13 的原則：只改到本條所需，其他斷言不變）；新增的突變至少涵蓋：`00:00-24:00` 被當成 `null`、`24:00` 被接受為開的時刻、`3` 被當成營業、服務區旗標 0 的站被列入。完整 pytest 通過；不讀原始檔以外的私有資料，原始檔仍只確認形式（DD-SRC-10），不以真實檔執行 `convert_cpc`（屬 W-SRC-STATIONS-CONVERT） |

W-SRC-STATIONS-CONVERT 的 worklog 另記錄：24 小時中 `00:00-24:00` 寫法的筆數、營業到當日結束的筆數、`營業中` 為 `3` 的筆數、`excluded_service_area_unflagged`；20% 的 `null` 停止條件不變（`3` 的站計入 `null`）。

Decision: CL-SRC-22（`00:00-24:00` 是 24 小時、`HH:MM-24:00` 是營業到當日結束，`24:00` 只能是關的時刻）、CL-SRC-23（`營業中` 的 `3` 是狀態不明：列入、營業時間 `null`，規則 2 UNKNOWN；允許只有一種營業值；其他值仍整份拒絕）、CL-SRC-24（名稱含「服務區」而旗標 0 的站排除並計數，不標成國道，超過 10 筆時 route 至 DA）；SRC-6 需要 targeted correction K-1～K-4（只動 `stations.py`、它的測試與 worklog）；沒有 escalation。

**Clarification（2026-11-28，續六）。** 由 Design Authority 依 W-SRC-PROBE-2 的結果寫定（CL-SRC-16 (3) 的 route；worklog `docs/governance/records/worklog/20261128-src-probe-2.md`，`d94f2df`；摘要 `experiments/cwa_probe/results/probe-20261128-3.json`）。本 DA 只依 worklog，沒有讀原始回應。CL-SRC-25 是本 DA 在 §12.3 SRC-4「時段長度恰為資料集的長度」這個寫法的更正（真實回應的第一個時段較短），以新的 Ticket **SRC-9** 實作；三條都不改變 accepted 語義（DD-SRC-6、SPEC-001 7.13 第 4～6 項：降雨機率屬於它的預報時段，保留起訖與長度）。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-25 | §12.3 SRC-4 (1)（`ForecastPeriod` 的長度）；DD-SRC-6；SPEC-WX DD-WX-6；W-E2-WX；新 Ticket SRC-9 | **Q-P2-1：較短的第一個時段。** (1) `F-D0047-023` 的 13 個地點，第一個時段都是 6 小時、其餘 169 個都是 12 小時；原因很可能是取得時刻之前已經開始的 12 小時區塊被截短（NOT VERIFIED）。三個選項中採用「**接受較短的第一個時段，值只屬於它實際的起訖**」：它就是氣象署給的時段與值，記錄實際的起訖與長度不主張任何資料沒有說的事；丟棄它會在只有一週資料的地方製造缺口（結果是 UNKNOWN，安全但損失資料），而把它延長成 12 小時會使值宣稱更長的時段（禁止）。(2) **規則**（兩種資料集都適用）：每個地點的**第一個**時段可以短於資料集的長度，條件是長度大於 0、是整數小時、而且它的結束時刻等於第二個時段的開始時刻；`ForecastPeriod` 的 `hours` 是實際的長度。其他任何時段（第二個以後、最後一個）的長度不是資料集的長度，仍是 `structure`，整份拒絕；第一個時段長於資料集的長度也拒絕。只有一個時段的地點：該時段必須恰為資料集的長度（沒有第二個時段可以核對）。(3) **值不重新計算**：降雨機率照原值，不按時間比例換算；說明文字仍是「該預報時段的降雨機率」（SPEC-001 7.13 第 6 項）。WX-4 的 `forecast_resolution_h` 依 DD-WX-6 取採用時段中最長的長度，所以一個 6 小時的時段與 12 小時的時段一起採用時寫 12，不會比資料精確。(4) DD-SRC-6 的合併不變（3 小時的涵蓋之外才用一週的時段；重疊時以 3 小時為準）。(5) W-E2-WX 與 DD-SRC-6 的合併依賴 SRC-9 的結案 |
| CL-SRC-26 | CL-SRC-16 (3) | **Q-P2-2：拒絕之後解析另一個回應。** CL-SRC-16 (3) 的「停止」的目的，是在回應被拒絕時不以繞過的方式取得結果：不修改解析器、不改寫回應、不重新送出請求、不改用其他方式解析被拒絕的那一個。以同一個已審查的解析器離線解析**另一個資料集**的回應（`A-B0062-001`）不屬於這些，它的結果與被拒絕的回應無關，所以符合該條的目的；字面上（「該步驟停止」）是一個偏離，記錄在 worklog 的 C-3 即可。**第三個回應的解析結果有效**，不需要重做。之後的讀法：「停止」指被拒絕的那一個回應的處理，同一步驟中其他回應的獨立解析可以繼續，worklog 分開記錄 |
| CL-SRC-27 | CL-SRC-16 (2)（只用已審查結案的模組）；DD-SRC-10 | **Q-P2-3：從 `git archive HEAD src` 的匯出載入解析器：可以接受。** (1) CL-SRC-16 (2) 要的是「已經以 independent audit 結案的模組」：工作目錄中有 WX-3 未提交的修改（`dusk.py` 匯入 `planner.types`），所以從 HEAD（`b701442`，`src` tree `d16dc3d0…`）的匯出載入，比工作目錄更符合這個要求。(2) `sys.path` 保留標準函式庫與 `.venv` 的 site-packages（`contracts` 需要 `jsonschema`）是必要的；條件是 `moto_copilot` 的每個模組都來自該匯出——worklog 記錄了這項核對。(3) W-SRC-PROBE-2 的 independent audit 核對：匯出的 commit 與 tree 雜湊、`moto_copilot` 模組的載入位置、三個解析器在該 commit 的狀態（SRC-4、SRC-5、SRC-8 的已結案版本）。(4) 之後的離線解析（SRC-9 之後重新解析 `run3/02-F-D0047-023.json`）用同一做法 |

**SRC-9 預報時段的較短第一個時段（`sources/forecast.py`）**

| 項目 | 內容 |
| --- | --- |
| 範圍 | CL-SRC-25 (2)、(3)：`ForecastPeriod` 與 `parse_forecast` 接受每個地點較短的第一個時段（長度 > 0、整數小時、結束等於第二個時段的開始），`hours` 是實際長度；其他位置的長度不符仍是 `structure`。模組說明改為引用本條。`merge`、`pop_for`、快照的序列化格式不變（`hours` 已是時段的欄位；讀回時以同一規則核對）。**SRC-9 是第一階段紀錄 R-S2 (a) 的錯誤修正**（`forecast.py` 在 EF-6；本條是它的 DA decision record） |
| 檔 | `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py` |
| AC | (1) 合成的一週回應，每個地點的第一個時段是 6 小時：解析成功，第一個時段的起訖與 `hours = 6` 都是實際值，其餘是 12。(2) 拒絕的案例各一：第二個以後的時段較短、最後一個時段較短、第一個時段長於 12 小時、第一個時段不是整數小時（例如 5.5 小時）、長度 0 或負、第一個時段的結束不等於第二個的開始、只有一個時段而且較短。(3) 3 小時的資料集同一規則（第一個時段 1 或 2 小時接受；其他位置拒絕）。(4) `pop_for` 的窗只與較短的第一個時段重疊時，回傳的時段是它的實際起訖，值不被換算；窗跨過它與第二個時段時兩者都採用。(5) `merge` 的邊界：較短的第一個一週時段落在 3 小時的涵蓋之內時不被採用。(6) 快照寫出再讀回，較短的時段保留，讀回時同一規則核對。(7) 既有測試中斷言「長度必須恰為資料集的長度」的部分依 (2) 改寫，worklog 逐一列出（CL-SRC-13 的原則）；突變至少涵蓋：任何位置的較短時段都被接受、較短的第一個時段的 `hours` 寫成資料集的長度、值被按比例換算。(8) 不連網、不讀環境變數；合成資料寫在測試檔中（CL-SRC-15） |
| 依賴 | 無（SRC-4、SRC-8 已結案） |
| 高風險類別 | H-4（判定 3.4：時段與涵蓋的判定，不補值）、H-3（判定 3.3：時段的說法） |
| Audit | Independent R1（R-S2）；SPEC-SRC v2 的 SIA 範圍包含 SRC-9 |
| 之後 | SRC-9 結案後，W-SRC-PROBE-2 的 worklog 另記一節：以 CL-SRC-27 的做法離線重新解析 `../cwa-probe-raw/run3/02-F-D0047-023.json`，記錄成功與否、地點數、時段數、第一個時段的長度分布；不送出新的請求 |

Decision: CL-SRC-25（接受每個地點較短的第一個時段，值只屬於它實際的起訖，不換算；其他位置的較短時段仍拒絕；以新 Ticket SRC-9 實作，屬 R-S2 (a) 的錯誤修正）、CL-SRC-26（解析另一個回應符合 CL-SRC-16 (3) 的目的，第三個回應的結果有效）、CL-SRC-27（從 HEAD 的匯出載入已審查的解析器可以接受，audit 核對載入位置）；需要新的 Issue（SRC-9，D-3）；沒有 escalation。

**Clarification（2026-11-28，續七）。** 由 Design Authority 依 SRC-9（#70）的 C-1、C-3 寫定（orch-default §7 P6；實作 `ac1500e`，父 commit `ddf76b8`；worklog `docs/governance/records/worklog/issue-70.md`，`9e62474`）。本 DA 另以 `python -I`（`sys.path` 只加 `src`）匯入 `moto_copilot.planner.llm.prompts` 與 `steps`，確認沒有載入任何 `moto_copilot.sources` 模組，`planner/llm/` 的檔也沒有提到 `forecast`。兩條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義。**SRC-9 在 R1 之前需要一個 targeted correction**（CL-SRC-28 的 K-1、K-2）。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-28 | CL-SRC-25 (2)；DD-SRC-6；SRC-9 範圍與 AC(5)、(6)；W-E2-WX | **合併之後失去第二個時段的較短第一個時段（C-1）：接受它，不拒絕合併。** (1) CL-SRC-25 (2) 的「結束時刻等於第二個時段的開始」是對**一份回應**的結構核對：同一資料集的時段應該首尾相接，較短的只能是開頭被截短的那一個。合併之後，那個第二個時段可能因為落在 3 小時的涵蓋之內而依 DD-SRC-6 被捨去；較短的第一個時段仍是氣象署給的、只屬於它實際起訖的值，保留它不主張任何資料沒有說的事。中間若因此留下空檔，查詢落在空檔時是 `OUT_OF_COVERAGE`（UNKNOWN），仍然 fail closed。以合併失敗（`ValueError`）處理會使 W-E2-WX 的取得時刻決定資料能不能用，沒有必要。(2) **規則**（`ForecastLocation` 的核對，解析、合併的輸出與快照讀回都用同一個）：在一個地點中，比資料集長度短的時段必須是**該資料集**在此地點中時間最早的時段（CL-SRC-29）；而且它必須有**下一個時段**（依時間順序，不論資料集）——下一個時段屬於同一資料集時，必須恰好從它的結束時刻開始（CL-SRC-25 (2) 原樣）；屬於另一個資料集時，只要求不重疊（它的結束不晚於下一個的開始）。沒有下一個時段（地點中只有它）仍然拒絕。解析單一回應時下一個時段一定是同一資料集，所以解析的行為與現在相同。(3) **K-1**：`sources/forecast.py` 依 (2) 修改這項核對（只此一處；`merge` 照 DD-SRC-6 捨去重疊的時段，不另外處理）。**K-2**：`tests/test_sources_forecast.py` 增加：一週的回應較早取得、較短的第一個時段在 3 小時的涵蓋之前、它的第二個時段被捨去——合併成功、該時段保留實際起訖、中間的空檔查詢是 `OUT_OF_COVERAGE`；同一合併結果寫出再讀回仍被接受；拒絕的案例：較短的時段不是該資料集最早的、下一個是同一資料集卻不相接、與下一個（另一資料集）重疊、地點中只有它；把現在「合併時拒絕」的測試依本條改寫，worklog 列出（CL-SRC-13 的原則）；突變至少涵蓋「另一資料集的下一個時段也要求相接」「同一資料集的下一個時段不要求相接」「沒有下一個時段被接受」。只動這兩個檔與 worklog。(4) W-E2-WX 因此不需要限制兩份回應的取得間隔；它的 worklog 記錄兩份的取得時刻 |
| CL-SRC-29 | CL-SRC-25 (2) 的「第一個時段」；DD-SRC-6；第一階段紀錄 R-S9；SPEC-WX DD-WX-6 | **「第一個時段」以資料集為單位（C-3）：確認。** (1) 「第一個」指同一地點中**同一資料集**的時段依時間順序最早的一個，不是合併後整個地點的第一個；以整個地點計算會使 3 小時的涵蓋之後才開始的一週時段被誤判，與 DD-SRC-6 衝突。(2) **R-S9 不適用於 SRC-9**：`planner/llm/` 的匯入閉包不含 `sources/forecast.py`（本段開頭的核對），所以 SRC-9 不會改變送給模型的內容；SRC-9 的 R1 不需要做 R-S9 的 (a) 核對。第二階段的 W-E2-FREEZE 照 R-S9 全面核對。(3) C-6 的讀法正確：`ForecastPeriod.hours` 是實際長度，`ForecastSource.hours`／`resolution_h` 是資料集的長度；WX-4 的 `forecast_resolution_h` 依 DD-WX-6 取採用的 `ForecastPeriod.hours` 中最大的值 |

Decision: CL-SRC-28（合併後失去第二個時段的較短第一個時段保留；下一個時段是另一資料集時只要求不重疊；地點中只有它仍拒絕；SRC-9 需要 targeted correction K-1、K-2，只動 `forecast.py`、它的測試與 worklog）、CL-SRC-29（「第一個」以資料集為單位；R-S9 不適用於 SRC-9；C-6 的讀法正確）；沒有 escalation。

**Clarification（2026-11-28，續八）。** 由 Design Authority 依 W-SRC-PROBE-2 的 TI-P2-1（worklog `docs/governance/records/worklog/20261128-src-probe-2.md` 第 11 節，`118c531`；以 CL-SRC-27 的做法從 `bffb419` 匯出，SRC-9 結案後的 `forecast.py`）的 C-6、C-7 寫定。本 DA 只依 worklog 的代碼與計數，沒有讀原始回應。Clarification（治理 §5.3 type 2），不改變 accepted 語義；它是之後的 W-E2-WX、W-E2-DATA、W-E2-BANK 的 derivation 必須照用的條件，也記為那些 derivation 的輸入。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-SRC-30 | DD-SRC-6；CL-SRC-25、CL-SRC-28；SPEC-E2 G2-8、BK-3、BK-5、SCENARIOS 的 `missing_forecast`；W-E2-WX、W-E2-DATA、W-E2-BANK（之後的 derivation）；W-DOC-FINAL；SPEC-WX DD-WX-5 | **可判定規則 3 的預報期間。** (1) **事實**（一次的觀測，13:58 取得）：3 小時的資料有值到取得之後約 4 天（2026-11-28T12:00～12-02T12:00）；一週的資料的第 6～13 個時段都是 `-`（沒有值），有值的最後一個時段在 3 小時的涵蓋之內結束，所以合併之後，3 小時的涵蓋之外沒有任何有值的降雨機率（`FORECAST_UNAVAILABLE`），兩者之間還有一個 6 小時的空檔（`OUT_OF_COVERAGE`）。這是資料本身的樣子，解析與合併都正確；`-` 一律是沒有值，**不補值、不以相鄰時段推估**。一週的資料在其他取得時刻是否同樣只在前幾個時段有值：NOT VERIFIED（只有這一次的觀測）。(2) **(a) W-E2-WX 的取得時刻與題目的規劃日期**：每一題真實預報的題目（`weather_origin = real`），在 A3 可能採用的出發時刻範圍內，**規則 3 範圍內每個路段的抵達時段都必須落在凍結快照中 3 小時資料有值的期間之內**；不依賴一週的資料。實務上：W-E2-WX 在第二階段之前取得一次（每個需要的縣市各一組），規劃日期是取得日的當天之後 1～2 天、出發與最晚抵達都在 3 小時資料有值的期間內；同時必須在 DD-SRC-7 的暮光終表的日期範圍（2026-12-01～2027-01-31）之內。W-E2-BANK 以凍結的快照逐題核對：每一個規則 3 範圍內的路段，以標準答案的抵達時段呼叫 `pop_for`，狀態必須是 `OK`；不成立的題目不得以「預報有值」的題目出題。(3) **(b) 規則 3 為 UNKNOWN 的題目**：只有**刻意設計的** `missing_forecast` 情境（SPEC-E2 的 `SCENARIOS`，標準答案的 `missing_items` 含 `forecast`、規則 3 預期 UNKNOWN）可以讓範圍內的路段落在沒有值的期間；它的原因必須與凍結的快照一致（落在空檔是 `R3_OUT_OF_COVERAGE`，落在 `-` 是 `R3_FORECAST_UNAVAILABLE`，依 SPEC-001 5.2 的固定順序），W-E2-BANK 寫明是哪一種。其他題目都要避免（不是因為取得時刻而意外成為 UNKNOWN）。(4) **(c) 對已接受內容的影響：沒有。** SPEC-E2 的格式、Oracle、凍結清單與第一階段的紀錄不變（Oracle 讀題庫紀錄中的 `rule3_table`，W-E2-WX 由同一快照抽出，`-` 是 `null`）；SPEC-WX 的 DD-WX-5、DD-WX-6 與合併的規則不變（行為就是 fail closed）。G2-8 的 `N_weather_real` ≥ 9 仍要滿足：所有真實預報的題目都要排在 (2) 的期間內。(5) **記錄與交接**：本條是 W-E2-WX、W-E2-DATA、W-E2-BANK 的 derivation 的輸入（它們 derive 時引用本條）；另記 **TI-SRC-HORIZON**（owner DA，交 W-DOC-FINAL）：`DESIGN.md` 的 Limitations 與介面說明要如實寫出「規則 3 只有在抵達時間落在預報有值的期間（本次觀測約為取得之後 4 天）之內才能判定，之後是 UNKNOWN」，不寫成產品可以判定一週內的天氣。(6) **C-7**：真實資料證實第一個時段是整數小時並與第二個相接（13/13）；CL-SRC-28 的情形（第二個時段被捨去而保留較短的第一個）這次沒有發生，只有合成測試的證據，記錄即可 |

Decision: CL-SRC-30（3 小時資料之外沒有有值的降雨機率是資料本身的樣子，不補值；真實預報的題目要把規則 3 範圍內的抵達時段排在 3 小時資料有值的期間內，W-E2-BANK 以 `pop_for` 逐題核對；只有刻意的 `missing_forecast` 題可以落在期間外，原因要與快照一致；已接受的內容不變；TI-SRC-HORIZON 交 W-DOC-FINAL）；不需要 acceptor；沒有 escalation。

## 14. SPEC-SRC v2 的 Spec 層級驗收（2026-11-28）

由 Design Authority 在 SPEC-SRC 的 SIA 之前寫定（第 7 節只有 v1 的 SSRC-AC1～AC4，第 12 節沒有 Spec 層級的驗收）。**SPEC-SRC 的 SIA 以 v1＋v2 為一個整體**：第 7 節的 SSRC-AC1～AC4 照用（AC1 讀作 SRC-1～SRC-3），本節加上 SSRC-AC5～AC14。本節不改變任何 Ticket 的 AC，也不改變 accepted 語義。

### 14.1 Spec 層級的 AC（v2）

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SSRC-AC5 | SRC-4～SRC-9（#61、#62、#63、#60、#69、#70）依 orch-default §7 結案，含 correction cycle（SRC-6 的 K-1～K-4、SRC-9 的 K-1、K-2）；每個 routing signal 都有 CL（CL-SRC-13～CL-SRC-29） | audit records、worklogs、run record §8.1 |
| SSRC-AC6 | **與產品介面的整合**（合成資料）：`dusk_for` 的輸出通過 `planner.types.DuskInput` 與 Evidence 的檢查，`NO_SOURCE` 時規則 1 是 UNKNOWN；`station_inputs` 的輸出通過 `StationInputs`、`routes.build_catalog` 的 FP-1 與 `sources.fuel` 的 FU-6；`pop_for` 的狀態集合恰為 `OK`、`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED`，與 SPEC-WX DD-WX-5 所用的相同；路況事件（v1）照 SSRC-AC3 | 測試；程式閱讀 |
| SSRC-AC7 | **Fail closed**：未知的資料集、`success` 不是 `"true"`、結構不符、非 UTF-8 都是明確的失敗，沒有部分的結果；`-` 與空白是 `null`（不補值）；暮光終的日期缺是 `NO_SOURCE`、值不合格是 `SOURCE_ERROR`；加油站營業時間不明（含 `營業中` 的 `3`）是 `null`，規則 2 是 UNKNOWN；任何一處都不以預設值得到 PASS | 測試；突變紀錄 |
| SSRC-AC8 | **層級**（DD-SRC-5、CL-SRC-19）：`forecast.DATASETS` 恰為 46 個代號（2 個 `county`、44 個 `township`），與 W-SRC-APIDOC worklog 第 3.3 節的表相同；`county` 的快照可以讀取與查詢，但說明與型別標示它不是規則 3 的鄉鎮預報 | 測試；表的逐一比對 |
| SSRC-AC9 | **憑證與網路**（SSRC-AC2 的延伸）：`cwa.py` 的查詢參數是封閉的集合，名稱是 `LocationName`、`ElementName`（CL-SRC-17），`A-B0062-001` 拒絕 `time_from`／`time_to`（CL-SRC-18）；授權碼只在 header；端點是常數；`sources/` 的產品模組不讀環境變數、不寫 log；測試沒有網路 | 測試；AST；程式閱讀 |
| SSRC-AC10 | **預報時段**（CL-SRC-25、CL-SRC-28、CL-SRC-29）：較短的第一個時段只在每個資料集最早的位置被接受，值只屬於它的實際起訖、不換算；合併之後與另一資料集的下一個時段只要求不重疊；其他位置的較短時段拒絕 | 測試；突變紀錄 |
| SSRC-AC11 | **加油站的規則**（CL-SRC-22～CL-SRC-24）：`24:00` 只能是關的時刻；`營業中` 的 `3` 是狀態不明；名稱含「服務區」而旗標 0 的站排除並計數；轉換是確定的 | 測試 |
| SSRC-AC12 | **真實資料的紀錄**（Lightweight 項目）：W-SRC-APIDOC（文件的 SHA-256 與發現）、W-SRC-PROBE-2（3 個請求；`ElementName` 篩選確認了 M-1；暮光終 22 縣市 × 62 日；南投縣 13 個鄉鎮；TI-P2-1 的重新解析成功）、W-SRC-STATIONS-CONVERT（快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`、SHA-256 `b9282ad8…65d1`；`null` 在 20% 之內；CL-SRC-22～24 的計數）的紀錄互相一致；摘要在 git、原始回應在 repo 外；摘要與 worklog 沒有授權碼、私有內容或座標以外的禁止內容（CL-SRC-8） | worklogs；摘要；快照的 `source` |
| SSRC-AC13 | **出處與用語**：加油站快照的 `source`（資料集、提供機關、授權、日期、原檔的 SHA-256）與 `attribution` 正確；降雨機率說成「預報時段的降雨機率」，≥70% 的分類不稱為官方警特報；`營業時間` 為 `null` 的意思是不明，不寫成不營業 | 程式閱讀；測試 |
| SSRC-AC14 | **凍結與模組邊界**：FM-6 不變；兩個 `prompts.py` 與設定檔不變（R-S1）；自第一階段的 commit（`7519dff`）以來 `src/moto_copilot/sources/` 的每個差異都對應到已結案的 SRC Ticket（R-S2）；`planner/llm` 的匯入閉包不含 `sources`（所以 R-S9 不受 SPEC-SRC 影響）；`sources/__init__.py` 不匯入 v2 的模組（DD-SRC-2），允許清單恰為 DD-SRC-9 的集合 | diff；`-I` 的匯入核對；測試 |

### 14.2 v1「已知不涵蓋」中由 v2 涵蓋的部分

- **預報、暮光終、加油站的解析與快照**：由 SRC-4、SRC-9（預報）、SRC-5（暮光終）、SRC-6（加油站）涵蓋，SIA 以 SSRC-AC5～AC11 判定。
- **真實回應的內容與產品對它的處理**：**只涵蓋結構**——W-SRC-PROBE-2 的三個回應與 dataset 6065 的檔被產品的解析器接受（SSRC-AC12）；值的正確性（例如暮光終的時刻、降雨機率是否準確）不涵蓋。
- 其他 v1 的項目仍不涵蓋：AB-5 的 PASS、鄉鎮對應（屬 SPEC-WX）、TDX、警特報。

### 14.3 v2 已知不涵蓋、SIA 不得記為已涵蓋

- **E2 的真實預報**（W-E2-WX，尚未執行）與 E2 的凍結資料（W-E2-DATA）；E2 的任何結果。
- **可判定規則 3 的預報期間**（CL-SRC-30、TI-SRC-HORIZON）：只有一次的觀測；一週資料在其他取得時刻的情形 NOT VERIFIED；文件的說明屬 W-DOC-FINAL。
- 南投縣以外的 42 個鄉鎮代號的回應結構（假設與南投縣相同，CL-SRC-19 (2)）；CL-SRC-28 的情形在真實資料中沒有出現（只有合成的證據）；`LocationName` 的篩選效果（這次沒有送出）；`timeFrom`／`timeTo` 中 `:` 不編碼是否被接受（W-SRC-PROBE-2 沒有用到）。
- `營業中` 的 `3` 的意義、名稱含「服務區」而旗標 0 的原因（NOT VERIFIED，CL-SRC-23、CL-SRC-24）；授權代碼 1 對應條款名稱是推定（CL-WX-3 的同一情形適用於加油站資料）。
- AB-5 的 PASS（需要 SPEC-WX 的 WX-4、WX-5 與真實預報的執行）；規則 3 的產品判定與逐段天氣（SPEC-WX）；產品中預報與暮光終的即時取得（Live Mode、W-PLN-ACQ）與介面的接線（W-APP-WX）；TDX、警特報。

### 14.4 給 SIA reviewer 的指示

| ID | 指示 |
| --- | --- |
| D1 | 以 run record §8.1 與每張 Ticket 的 audit record 逐一核對 SSRC-AC1、AC5（含 correction cycle 與 R2）；Ticket 的 R1 已審的範圍不重開，除非有新的整合層級證據 |
| D2 | **CL 的落實**：逐條核對 CL-SRC-13～CL-SRC-30 中要求程式行為的條文在最終 subject 上成立（特別是 CL-SRC-15 的 fixture 位置、CL-SRC-17 的名稱、CL-SRC-18 的拒絕、CL-SRC-19 的 46 個代號、CL-SRC-22～24、CL-SRC-25／28／29）；只要求紀錄的條文（例如 CL-SRC-26、27、30）核對紀錄存在 |
| D3 | **整合**：在合成資料上把每個模組接到它的產品介面跑一次（SSRC-AC6）；核對 `sources` 的模組之間與它們和 `planner`、`validator` 之間的匯入方向（`dusk.py` 匯入 `planner.types` 是允許的；`sources` 不匯入 `planner.llm`、`validator`） |
| D4 | **憑證**：在程式、測試、摘要、worklog 與 audit records 中搜尋授權碼的值的可能洩漏（只以變數名稱與形式搜尋，不讀 `.env`）；確認 URL 的組成不含授權碼 |
| D5 | **真實資料的紀錄**：以 worklog 與摘要核對 SSRC-AC12；需要時可以唯讀 `../cwa-probe-raw/` 與 `../src-stations-raw/` 中的公開檔以重算雜湊與計數（DD-SRC-10 的同一規則）；不讀 `data/`、`.env`，不把任何原始內容寫進 record |
| D6 | **凍結**：以 `git diff --name-only 7519dff <subject> -- src/moto_copilot experiments/e2` 列出 EF-6 的差異，核對其中 SPEC-SRC 的檔都對應到已結案的 Ticket；其他 Spec（SPEC-WX）的檔不在本 SIA 的判定內，只列出 |
| D7 | 完整 pytest 在 LF 的 checkout 中執行（`git -c core.autocrlf=false worktree add`；TI-E2-EOL-1） |
| D8 | 第 7 節與第 14.3 節的項目不得記為已涵蓋；NOT VERIFIED 的項目照原樣記錄，不以合成的結果代替 |

Decision: SPEC-SRC v2 的 Spec 層級驗收 SSRC-AC5～AC14（與 v1 的 AC1～AC4 一起作為 SIA 的範圍）；v1 的「不涵蓋」中預報、暮光終、加油站的解析與快照由 v2 涵蓋，真實回應只涵蓋結構；v2 的不涵蓋清單與 SIA 的指示 D1～D8；不改變 accepted 語義；沒有 escalation。
