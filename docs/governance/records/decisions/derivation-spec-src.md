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
