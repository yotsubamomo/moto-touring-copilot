# Derivation record — E2 第二階段的資料 work items：W-E2-WX、W-E2-DATA、W-E2-TOWN、W-E2-BANK

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-e2-stage2-data`（v1，2026-11-28） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md`（HEAD `dd60c9f` 之後的派工）：「derive the stage-2 data work items so they can be dispatched」 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，blob SHA-256 `f5119e48…c302416`）；`docs/requirement`、`docs/spec`、`docs/cr` 自 `873e37a` 起沒有變更 |
| 上位的 Spec | SPEC-E2 v1（`derivation-spec-e2.md`：§4.4 G2-5～G2-15、§5.3 BK-1～BK-7、§5.4 OR-1～OR-9、§8.3 的 W-E2-\*、§10 的 B-E2-\*；§14 的 CL-E2-13、CL-E2-15、CL-E2-16、CL-E2-21～CL-E2-24）；第一階段紀錄 `decision-20261128-spec-e2-phase-acceptance.md`（R-S1～R-S9）；SPEC-SRC v2（CL-SRC-16、CL-SRC-19、CL-SRC-28、CL-SRC-30）；SPEC-WX v1（第 7 節、DD-WX-7、DD-WX-10、CL-WX-2、CL-WX-5、CL-WX-12）；acceptor 的決定 D-3、D-5、D-6、D-7、D-9、D-19、D-20 |
| 本 record 的性質 | SPEC-E2 第 8.3 節把 W-E2-DATA、W-E2-WX、W-E2-TOWN、W-E2-BANK 列為「之後 derive」的 work items。本 record 是那個 derivation：在 SPEC-E2 已接受的格式（BK-\*、OR-\*、EM-\*）之內寫定做法、檔案、檢查與順序。**不改變 SPEC-E2 或其他已接受的契約**（第 9 節） |
| Lane | 兩張程式的 work item（E2D-1、E2D-2）與七個執行的 work item 都是 **Lightweight**，程式的兩張與 W-E2-BANK **必須有 independent audit**（H-3、H-2，Bindings 第 5 節）；理由見第 2 節 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義。**W-E2-TOWN 仍然需要**，而且必須獨立於 WX-1（第 4 節）。可以派工的：E2D-1、E2D-2（依賴 WX-5）、W-E2-WX（依賴 W-E2-ROUTE）。**需要 acceptor 的**：Q-S2-1（路線與地標，D-5 的審核）、Q-S2-2（Rider Profile 的值）、Q-S2-3（RB-7：研究用配速表的讀取與人工驗算值進 git）——這三題 D-19 不能代答；Q-S2-4、Q-S2-5（地名查詢與路線請求的網路）有建議選項，依 D-19 採用。12/9 的第二階段**沒有餘裕**，而且依賴三題 acceptor 的回答在 11/30 之前到位；Q-WX-1 照用 |

## 1. 依據

- **G2-5～G2-15**（SPEC-E2 §4.4）：G2-5 路線端點、G2-6 凍結的路線快照與國道的獨立核對、G2-7 凍結資料檔、G2-8 真實預報與 Oracle 的預報表、G2-9 路段對應鄉鎮（W-E2-TOWN）、G2-10 規則 3 與天氣的產品實作（WX-4、WX-5）、G2-11 Pilot（不在本 record）、G2-12 研究用配速表的讀取、G2-13 Profile 與詞彙檔的值、G2-14 題庫與標準答案、G2-15b 第二階段的凍結（W-E2-FREEZE，不在本 record，只寫它的輸入）。
- **CL-E2-15、CL-E2-16**：兩階段的凍結；第二階段約 12/9；D-9 項目在第二階段之前完成；正式 E2 在 12/10～12/12。
- **R-S1～R-S9**：本 record 的任何 work item 都**不修改 EF-6**（`src/moto_copilot/` 與 `experiments/e2/` 下的 `.py`）；新的程式放在 `experiments/e2_data/`（不在 EF-6 之內，第 2 節）；題庫等資料檔放在 `experiments/e2/bank/`（`.json`，不在 EF-6，依 BK-1 以規則 T 進凍結清單）。
- **CL-SRC-30**：真實預報的題目，規則 3 範圍內的抵達時段必須落在凍結快照的 3 小時資料有值的期間；只有刻意的 `missing_forecast` 題可以在期間外。
- **D-6**：E2 不出真實行程題，不讀保留行程。本 record 的任何 work item 都不讀 GPX、保留行程或 `data/` 下的任何檔，Q-S2-3 的兩個明確路徑除外（acceptor 授權之後）。

## 2. Lane 與放置

- **為什麼是 Lightweight。** 每個 work item 是一個 execution unit，契約由 SPEC-E2 的 BK-\*、OR-\* 與本 record 寫定；不建立新的設計基線（格式都已在 SPEC-E2 中）。依賴只是先後順序，由 Orchestrator 排程。
- **為什麼要 audit。** E2D-1、E2D-2 產生 Oracle 與 A3 共用的凍結輸入，W-E2-BANK 寫出標準答案：都是 H-3（實驗與宣稱的誠信）；E2D-2 與執行的 work items 處理公開地標的座標（H-2 的判定 3.2：輸出、log、git 不含座標，路線快照除外而它在版控外）。所以 E2D-1、E2D-2、W-E2-BANK 各需要一次 independent audit；網路的 work items 依先例（W-SRC-PROBE）由 Orchestrator 決定是否 audit，本 DA 建議 W-E2-ROUTE 與 W-E2-WX 也做（H-1：路線服務與授權碼）。
- **放置。** 新程式在 `experiments/e2_data/`：它們是產生凍結資料的一次性工具，不是 E2 的程式；放在 EF-6 之外，使第一階段的紀錄不受影響（R-S2）。它們的 SHA-256 記在各自的 worklog 與 W-E2-FREEZE 的 worklog。凍結資料（路線快照、路線目錄、凍結資料檔、鄉鎮紀錄、預報的原始回應與快照）放在 repo 之外的 **`../e2-freeze-data/`**（與 repo 同一層；A-10 的預設：不進版控，只記雜湊，規則 B）；氣象署的原始回應放在 `../cwa-probe-raw/e2wx/`（D-18 的位置）。

## 3. Work items

### 3.1 W-E2-VOCAB 詞彙檔（G2-5、G2-13 的一半；D-5）

| 項目 | 內容 |
| --- | --- |
| 內容 | Q-S2-1 的回答所定的路線，寫出 `experiments/e2/bank/E2-VOCAB-v1.json`（BK-7、`OPTION_KEYS`）：每條路線的起點、折返點或終點、途經點的公開地標（`landmark`）與主要公路（`road`，`entries` 是公路的端點名稱）；名稱與別名只取公開的寫法；CL-E2-24 (1)：之後題目文字中的每個地名都必須在其中 |
| 檔 | `experiments/e2/bank/E2-VOCAB-v1.json`、worklog |
| 依賴 | Q-S2-1 |
| Audit | 不需要另外的 audit（內容由 acceptor 依 D-5 審核；W-E2-BANK 的 audit 再核對 CL-E2-24 (1)） |

### 3.2 W-E2-GEO 地標的座標（G2-5；Q-S2-4）

| 項目 | 內容 |
| --- | --- |
| 內容 | 對 W-E2-VOCAB 中作為路線端點的每個地標，向 Nominatim（`nominatim.openstreetmap.org`）查詢一次（CR-01 的 `experiments/cr01_checks/routing_landmarks.py` 的同一做法：每個名稱一次、以預期位置的 0.1 度範圍排除同名的其他地點）；只送公開的地標名稱，不送任何座標或私有內容；通用的 User-Agent、沒有 cookie 與憑證。結果（名稱、經緯度、OSM 的型別與代號）寫到 `../e2-freeze-data/geo/landmarks.json`，**不進 git**；worklog 只記錄名稱、是否解析、請求數。名稱沒有結果時，以 Q-S2-1 的回答中的替代名稱再查一次；仍沒有結果就停止並 route 至 DA |
| 網路 | 只有 Nominatim；最多「端點數 × 2」個 GET（Q-S2-1 的建議是 7 個端點，最多 14 個） |
| 檔 | worklog（repo 內）；`../e2-freeze-data/geo/`（repo 外） |
| 依賴 | W-E2-VOCAB、Q-S2-4 |

### 3.3 W-E2-ROUTE 真實的路線快照與國道的核對（G2-6；B-E2-8、Q-S2-5）

| 項目 | 內容 |
| --- | --- |
| 內容 | (1) 以產品的 `routing.get_route`（`EngineRouteRequest`，`routing.http_transport` 的 transport，預設的 `VALHALLA_ENDPOINT`）為每條路線取得一次路線，存成產品格式的路線快照（`routing.store`；`route_id` 是 `RS-…`）到 `../e2-freeze-data/routes/`。這是產品的第一次真實路線請求（SPEC-R1 NV-1）。(2) 產品的國道檢查（快照的 `freeway_check`）必須是 `pass`；不是就不採用該路線，route 至 DA。(3) **OR-7 的獨立核對**：從快照的 maneuver 名稱整理該路線經過的道路名稱清單（只有名稱），由 Executor 以人工逐一對照國道的名稱清單（國道 1 號～10 號與其常用名稱，寫在 worklog），結果是 `no_freeway`／`has_freeway`／`unverifiable`，方法 `manual_road_name_list`；只有 `no_freeway` 的路線採用。(4) 以 `routes.segment_route` 與 E1 凍結的 `category_scheme`（`curv-tercile-70-215`，取自已追蹤的 `experiments/freeze/FM-20261120-01.json`，不讀私有檔）切段，以 WX-1 的 `map_segments` 與 `town-areas-20261128.json`（核對 SHA-256 `4cb2270d…fb77`）得到每條路線的 `SegmentTowns`（DD-WX-7；SPEC-WX 第 7 節），存到 `../e2-freeze-data/towns/`；worklog 記錄每條路線經過的**縣市**（W-E2-WX 的輸入）與鄉鎮的個數、對應失敗的點數 |
| 網路 | 只有 `valhalla1.openstreetmap.de`；最多每條路線 4 個請求（含產品的國道檢查所需的請求），不重試 |
| 檔 | worklog；`../e2-freeze-data/routes/`、`../e2-freeze-data/towns/`（repo 外） |
| 依賴 | W-E2-GEO、Q-S2-5；WX-1 已結案 |
| 隱私 | 座標只在 repo 外的快照中；worklog 與回覆只有名稱、計數、`route_id` 與雜湊 |

### 3.4 W-E2-WX 真實預報的取得（G2-8；CL-SRC-30）

| 項目 | 內容 |
| --- | --- |
| 內容 | (1) **縣市與請求數**：W-E2-ROUTE 記錄的每個縣市，取得 3 天（逐 3 小時）與 1 週的鄉鎮預報各一個（CL-SRC-19 (2) 的代號），`ElementName` 篩選降雨機率（CL-SRC-19 (3) 的同一寫法），不給 `LocationName`；每個請求一次、不重試。Q-S2-1 的建議路線經過的縣市預期是南投縣、臺中市、嘉義縣、嘉義市（實際以 W-E2-ROUTE 為準），即 8 個請求。上限 10 個（5 個縣市）；超過時停止並 route 至 DA。屬 D-3（網路只到 `opendata.cwa.gov.tw`、授權碼依 D-14 放在 header）。(2) **時刻**（CL-SRC-30 (2)）：在第二階段之前取得**一次**，取得日記為 F；真實預報的題目的 `plan_date` 是 F+1 或 F+2，出發與最晚抵達都在 3 小時資料有值的期間內。(3) **保存**：原始回應存到 `../cwa-probe-raw/e2wx/`；**每個回應的取得時刻**（送出與收到的時刻）都記在 worklog（CL-SRC-28 (4)）。(4) **離線**：以 CL-SRC-27 的做法從 HEAD 的 `git archive` 匯出載入 `sources.forecast`，每個縣市 `parse_forecast` 兩次、`merge` 一次，寫出快照（SRC-4 的序列化）到 `../e2-freeze-data/forecast/`；worklog 只記錄代碼與計數（地點數、時段數、沒有值的時段數、涵蓋的起訖、空檔的數目）。被拒絕時停止該縣市並 route 至 DA（CL-SRC-26 的讀法）。(5) **`rule3_table` 的預報部分**不在這裡抽出：它屬 W-E2-BANK（以 W-E2-TOWN 的鄉鎮與本項的快照，第 3.8 節） |
| 網路 | 只有 `opendata.cwa.gov.tw`（D-3）；最多 10 個請求 |
| 檔 | worklog；`../cwa-probe-raw/e2wx/`、`../e2-freeze-data/forecast/`（repo 外） |
| 依賴 | W-E2-ROUTE（縣市）；SRC-9 已結案；日期依第 6 節 |

### 3.5 E2D-1 鄉鎮的獨立腳本（W-E2-TOWN 的程式；G2-9）

| 項目 | 內容 |
| --- | --- |
| 範圍 | `experiments/e2_data/town_oracle.py`：輸入是凍結的路線目錄（契約 2 的路段紀錄：`seg_index`、`cum_length_m`、`end_lat`、`end_lon`）與鄉鎮快照（DD-WX-11 的 JSON）。對每個路段，以它的終點與前一個路段的終點（第 0 段只用它的終點）兩點定位鄉鎮：點在某鄉鎮的多邊形內（even-odd，含內環）就屬於它；不在任何多邊形內就是 `outside_boundaries`。**不取最近的鄉鎮、不補點**（與 WX-1 不同，刻意保持簡單、可人工核對）。輸出 `town_record`：每段的鄉鎮代號（排序）或 `null` 與原因（`TOWN_NULL_REASONS`：`outside_boundaries`；鄉鎮不在預報中是 `no_forecast_location`，由 W-E2-BANK 依快照判定）、`partially_unmapped`（CL-E2-7 (b)）。**匯入**：只有標準函式庫與 `moto_copilot.contracts.freeze_manifest`（嚴格 JSON 與雜湊）；**不匯入** `routes`、`routing`、`sources`、`pace`、`validator`、`planner`（SPEC-E2 §8.3 的 W-E2-TOWN 列；Oracle 的獨立性，OR-9） |
| 檔 | `experiments/e2_data/town_oracle.py`、`tests/test_e2_data_town_oracle.py` |
| AC | (1) 合成的多邊形（凸、凹、內環、多個 polygon）與合成路線目錄的每一種情形各有案例，預期值人工寫在測試中。(2) 匯入閉包只有上列（AST 與 `-I` 的檢查）。(3) 輸出沒有座標；確定性（同一輸入兩次位元相同）。(4) TI-E2-TOWN-FMT 的落實：鄉鎮代號必須符合 CL-WX-2 (2) 的 8 位數字；`town_record_ref` 是 `TOWN_RECORD_KEYS` 的 `{file, sha256, manual_check}`，`file` 是 `town-record-<route_id>.json`（repo 外、規則 B）。(5) 不連網、不讀環境變數 |
| 依賴 | 無 |
| Audit | 必須（H-3）。Reviewer 另核對它沒有複製 WX-1 的程式碼 |

### 3.6 E2D-2 凍結資料的組裝（W-E2-DATA 的程式；G2-7）

| 項目 | 內容 |
| --- | --- |
| 範圍 | `experiments/e2_data/build_data.py`，以產品的函式組出 SPEC-E2 格式的凍結檔（只組裝，不判定）：(1) **路線目錄**（BK-6）：`routes.build_catalog(<凍結快照的 AdoptedRoute>, "curv-tercile-70-215", stations=<該路線的站清單>, station_snapshot_version=…, waypoints=None, name=<CL-E2-23 的路線名稱>)` → `catalog-<route_id>.json`。站清單取自已追蹤的 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（核對 SHA-256 `b9282ad8…65d1`）。(2) **凍結資料檔**（BK-5，每個 `bundle_id`）：`dusk` 以 WX-4 的 `dusk_county_names` 與 `dusk_for_route`（暮光終表取自 `../cwa-probe-raw/run3/03-A-B0062-001.json` 經 `parse_dusk_table`，`data_mode = snapshot`）；`stations` 以 SRC-6 的 `station_inputs`；`road_events` 依 SRC-3 的格式（沒有封路或管制情境的題是 `source_available = false`；`closure`／`control` 情境的模擬事件由 W-E2-BANK 手寫的情境檔提供）；`weather` 依 WX-5 的格式（`snapshot`、`segment_towns`、`forecast_evidence`、`area_evidence`；`origin` 是 `real` 或 `simulated`）；模擬的項目依 SPEC-001 的 Evidence 規則標示（NFR5、CL-SRC-16 (4)）。(3) 每個寫出的檔都以 `bank.py` 的既有檢查核對；寫出只用 `write_text_once`，不覆寫 |
| 檔 | `experiments/e2_data/build_data.py`、`tests/test_e2_data_build.py` |
| AC | (1) 合成的輸入（合成的快照、路線、暮光終表與預報）組出的路線目錄與凍結資料檔通過 `bank.py` 的檢查與 `freeze_e2.py` 的重建比較（BK-6）。(2) 每一種 `origin` 與每一種情境（沒有來源、封路、模擬預報）各有案例。(3) 不判定任何規則；不修改產品的輸出。(4) 輸出的 log 與標準輸出只有計數與雜湊，沒有座標。(5) 不連網、不讀環境變數；只讀呼叫者給的路徑 |
| 依賴 | WX-4（`dusk_for_route`）、WX-5（`weather` 的格式）已結案 |
| Audit | 必須（H-3、H-2） |

### 3.7 W-E2-DATA 的執行與 W-E2-TOWN 的執行

| ID | 內容 | 依賴 |
| --- | --- | --- |
| **W-E2-DATA-RUN** | 以 E2D-2 組出每條路線的路線目錄與每個 `bundle_id` 的凍結資料檔到 `../e2-freeze-data/`；`bundle_id` 與題目的對應由 W-E2-BANK 的草稿決定（同一路線同一份站清單，BK-6）。worklog 記錄每個檔的 SHA-256（規則 B）、`catalog_version`、計數。網路：無 | E2D-2、W-E2-ROUTE、W-E2-WX；W-E2-BANK 的題目草稿 |
| **W-E2-TOWN-RUN** | 以 E2D-1 對每條凍結的路線目錄產生 `town-record-<route_id>.json`；**人工核對**：與該路線的 `SegmentTowns`（WX-1，W-E2-ROUTE 產生）逐段比較規則 3 範圍內的路段，一致是 `consistent`；不一致時**不修正**（`corrected` 不使用），該路線的題目在 W-E2-BANK 中只能出「不一致不影響結果」的題（不一致的各鄉鎮在題目的時段中 PoP 的分類相同），否則不用該路線出規則 3 的題。worklog 記錄每條路線的一致與不一致的路段數 | E2D-1、W-E2-DATA-RUN 的路線目錄 |

### 3.8 W-E2-BANK 題庫與標準答案（G2-14；G2-12、G2-13）

| 項目 | 內容 |
| --- | --- |
| 內容 | (1) **檔**（BK-1）：`experiments/e2/bank/E2-BANK-v1.json`、`E2-KEY-v1.json`、`E2-PROFILE-v1.json`（Q-S2-2 的值）、`E2-PILOT-v1.json`（3 題，W-E2-PILOT 用）；道路事件的模擬情境檔 `experiments/e2/bank/road-events-E2-*.json`（SRC-3 的格式，`simulated`）。(2) **題目**：12～15 題（BK-2、BK-3），`N_weather_sim` ≤ 3，`N_weather_real` ≥ 9（G2-8）；預期可行與預期 `INFEASIBLE` 都至少一題；有來回行程時，範圍內有提醒（規則 3 FAIL）與範圍內缺預報（UNKNOWN）兩種必備題都要有——真實預報中沒有 ≥70% 的時段時，前者以模擬預報出題（計入 `N_weather_sim`）；每題是時間不變題（OR-4）。(3) **CL-SRC-30 的核對**：每一題 `weather_origin = real` 的題目，規則 3 範圍內的每個路段，以 E2D-1 的鄉鎮與 W-E2-WX 的快照，對 [`earliest_departure`, `latest_arrival`] 呼叫 `pop_for`，狀態必須是 `OK`（(a)）；`missing_forecast` 題的狀態必須是它所設計的原因，`R3_OUT_OF_COVERAGE` 或 `R3_FORECAST_UNAVAILABLE` 依快照寫明（(b)）；其他狀態的題目不出。(4) **出題的規則**：CL-E2-21（不出指定地點加油或休息的題）、CL-E2-22（只有無營業時間站點的題可以出，出了要標示並在報告中揭露計法）、CL-E2-23（凍結路線目錄的名稱等於 A3 依起點、途經點、終點組成的路線名稱）、CL-E2-24 (1)（題目文字中的地名都在詞彙檔中）；CL-E2-13（A3 的空 waypoint 清單）；BK-5 的加油站營業時間條件。(5) **標準答案**（BK-4）：`rule3_table` 由 E2D-1 的鄉鎮紀錄與 W-E2-WX 的快照抽出（`-` 是 `null`，CL-SRC-30 (1)）；`town_record_ref`；`freeway_check`（W-E2-ROUTE 的 OR-7 結果）；`hand_values` 由 Executor 以研究用配速表**人工驗算**（Q-S2-3 授權之後；只寫兩個秒數，沒有行程代號或座標）。(6) **核對**：以 `bank.py` 的檢查與 `freeze_e2.py` 的凍結前檢查（OR-5 的預期狀態、OR-8 的確認案例、BK-6 的重建）在記憶體中跑過，寫出到 `experiments/e2/freeze/` 之外的暫存位置（EM-9；不是凍結）。(7) **`plan_date` 與執行日**：正式 E2 在 F+1、F+2 之後執行（Snapshot Mode）；W-E2-BANK 以一題做一次不呼叫 API 的合成檢查（`runner` 的合成 transport），確認過去的 `plan_date` 不被產品拒絕；被拒絕時停止並 route 至 DA |
| 檔 | `experiments/e2/bank/` 下上列的檔、worklog |
| 依賴 | W-E2-VOCAB、W-E2-DATA-RUN、W-E2-TOWN-RUN、W-E2-WX；Q-S2-2、Q-S2-3 |
| Audit | 必須（H-3）。Reviewer 核對 (3) 與 (4) 的每一條，以及人工驗算值的方法（不需要讀私有檔：以 worklog 的計算過程與公開的路段長度核對算法） |

## 4. W-E2-TOWN 是否仍然需要：需要

- SPEC-E2 的 Oracle 以題庫紀錄中的 `rule3_table` 判定規則 3（OR-3），而 `rule3_table` 的鄉鎮必須由**獨立的腳本＋人工核對**產生（SPEC-E2 §8.3、BK-4 的 `town_record_ref`、OR-9「Oracle 獨立的只有程式碼」）。WX-1 是 A3 使用的產品程式；若 `rule3_table` 直接取自 WX-1，Oracle 與 A3 的規則 3 會共用同一個對應的程式，任何對應的錯誤都不會被發現。所以 W-E2-TOWN（E2D-1＋W-E2-TOWN-RUN）仍然需要，而且**不得匯入 `routes`**。
- 兩者共用的只有**資料**：凍結的路線目錄與鄉鎮快照（與 OR-9 所說共用的路段長度、Profile 同一類）。兩者的算法刻意不同（E2D-1 只用路段端點、不取最近的鄉鎮；WX-1 用折線點、補點、200 m 最近的鄉鎮）；不一致時依第 3.7 節處理，不修正任何一方。
- TI-E2-TOWN-FMT 在第 3.5 節 AC(4) 結束。

## 5. 給 acceptor 的問題

D-19：標有建議選項、而且不是 acceptor 自己才能提供的內容的問題，由 Orchestrator 採用建議選項並記錄。**Q-S2-1～Q-S2-3 是 acceptor 才能回答的**（D-5 的審核、acceptor 提供的值、RB-7 的私有資料），D-19 不適用；它們仍附建議，acceptor 可以只回「照建議」。

**Q-S2-1（acceptor 審核，D-5／B-E2-7／G2-5）：E2 的路線與地標**

> E2 要用哪些路線？下列是 CR-01 時（讀任何騎乘資料之前）寫定的公開山路與公開地標（`experiments/cr01_checks/routing_landmarks.py` 的 REFERENCE_ROUTES），都不是你的出發錨點。
> - (A) 四條：埔里酒廠 ↔ 武嶺（台14／台14甲，來回）、埔里酒廠 → 武嶺（同一段，單向）、東勢區公所 ↔ 谷關（中橫西段，來回）、嘉義車站 ↔ 阿里山車站（阿里山公路，來回）；地標名稱照上列 (Recommended)
> - (B) 改用 REFERENCE_ROUTES 中的其他組合（請列出）
> - (C) 你另外指定公開地標（請列出名稱）

理由：南投縣的鄉鎮預報已由 W-SRC-PROBE-2 核對；三個縣市的路線使題目有不同的暮光終與天氣；一條單向使兩種行程型態都有題。

**Q-S2-2（acceptor 提供的值，B-E2-11／G2-13）：E2 的 Rider Profile**

> E2 的 Rider Profile 要用哪些值？（油箱容量、平均油耗、安全保留比例、加油停留、預設休息的間隔與時間）
> - (A) 以下的值（一般的重型機車，不是你的車）：`tank_capacity_l` 17、`consumption_l_per_100km` 5.5、`reserve_pct` 20、`refuel_duration_min` 10、`default_break_interval_min` 90、`default_break_duration_min` 10 (Recommended)
> - (B) 你提供自己的值

理由：E2 比較的是三組在同一組條件下的表現，Profile 只需要合理且三組相同；用一般的值不涉及個人資料。

**Q-S2-3（RB-7，acceptor 授權，B-E2-9／G2-12）：研究用配速表的讀取與人工驗算值**

> 標準答案的人工驗算值（每題兩個秒數：保守與典型的行駛時間）與正式 E2 的 `verify_freeze`、A2／A3 的 ETA 都需要 E1 凍結的研究用配速表。要授權嗎？
> - (A) 授權 W-E2-BANK、W-E2-FREEZE 與之後的正式 E2 讀 `data/private/e1_freeze/frozen/research-01.json` 與 `data/private/e1_freeze/frozen/derived-public-01.json`（先核對 `FM-20261120-01` 記錄的雜湊）；人工驗算值（只有秒數，沒有行程代號、座標或日期）隨標準答案進 git (Recommended)
> - (B) 授權讀取，但人工驗算值不進 git（標準答案改放在版控外，W-E2-FREEZE 以規則 B 記錄）
> - (C) 不授權：W-E2-BANK 不能完成，第二階段不進行

**Q-S2-4（D-19 適用）：地名查詢**

> W-E2-GEO 要查 Q-S2-1 所選地標的座標。要怎麼做？
> - (A) Agent 向 Nominatim 每個名稱查一次（最多 14 個 GET，只送公開的地標名稱、通用 User-Agent；結果放在 repo 外）(Recommended)
> - (B) 你提供座標

**Q-S2-5（D-19 適用）：真實的路線請求（B-E2-8，SPEC-R1 NV-1）**

> W-E2-ROUTE 要以產品的路線程式向公開的路線服務送出真實請求。要授權嗎？
> - (A) 授權：只連 `valhalla1.openstreetmap.de`；每條路線最多 4 個請求、不重試；送出的只有公開地標的座標；快照放在 repo 外 (Recommended)
> - (B) 不授權：E2 沒有真實路線，第二階段不進行

W-E2-WX 的氣象署請求屬 D-3，不另外提問。凍結資料不進版控是 A-10 的預設，不另外提問。Q-WX-1（`derivation-spec-wx.md` 第 11 節）照用。

## 6. 依賴、並行（m9）與時程

**依賴**：Q-S2-1 → W-E2-VOCAB → W-E2-GEO（Q-S2-4）→ W-E2-ROUTE（Q-S2-5；WX-1）→ W-E2-WX；E2D-1（無）；E2D-2（WX-4、WX-5）；W-E2-DATA-RUN（E2D-2、W-E2-ROUTE、W-E2-WX、題目草稿）→ W-E2-TOWN-RUN（E2D-1）→ W-E2-BANK（Q-S2-2、Q-S2-3）→ W-E2-FREEZE（R-S7、R-S9；SPEC-WX、SPEC-SRC 的 SIA 與 phase acceptance）。

**檔案不重疊**：E2D-1（`experiments/e2_data/town_oracle.py` 與它的測試）、E2D-2（`build_data.py` 與它的測試）、W-E2-VOCAB（`E2-VOCAB-v1.json`）、W-E2-BANK（`experiments/e2/bank/` 的其他檔）各不相同；執行的 work items 在 repo 內只寫自己的 worklog。WX-4、WX-5 的檔（`planner/`、`experiments/e2/*.py`）與上列都不重疊。

| 日期 | Slot A | Slot B |
| --- | --- | --- |
| 11/29 | E2D-1 | WX-4（進行中）；Q-S2-1～Q-S2-5 交 acceptor／Orchestrator |
| 11/30 | E2D-1（R1） | W-E2-VOCAB → W-E2-GEO（Q-S2-1、Q-S2-4 之後） |
| 12/1 | W-E2-ROUTE（Q-S2-5 之後） | WX-4（R1）→ WX-5 |
| 12/2 | （空） | WX-5（R1） |
| 12/3 | E2D-2 | SPEC-SRC 的 SIA |
| 12/4 | E2D-2（R1） | SPEC-WX 的 SIA |
| 12/5 | W-E2-BANK 的題目草稿（不含預報的部分）| SPEC-SRC、SPEC-WX 的 phase acceptance |
| 12/6 | **W-E2-WX（F = 12/6，上午）** → W-E2-DATA-RUN | W-E2-TOWN-RUN |
| 12/7 | W-E2-BANK（`plan_date` 12/7 或 12/8） | — |
| 12/8 | W-E2-BANK（R1） | — |
| 12/9 | W-E2-FREEZE（第二階段） | — |

**時程的核對**：12/9 只在下列都成立時才達成：Q-S2-1～Q-S2-3 在 11/30 之前回覆；每個 R1 一次通過；Nominatim 與路線服務的請求一次成功；W-E2-WX 的每個縣市都能解析與合併；真實預報中有足夠的時間不變題（9 題以上）。W-E2-WX 的 F 與 W-E2-BANK 的 `plan_date` 綁在一起（CL-SRC-30）：W-E2-WX 晚一天，`plan_date` 也晚一天，但 F+2 之後的題不可以出。**本 DA 判斷延到 12/10～12/11 的可能性高**；Q-WX-1（建議 (A)：第二階段延到 D-9 項目結案之日）同樣適用於本 record 的項目，建議 Orchestrator 在 12/7 結束時評估。

## 7. 不在本 record

W-E2-PILOT（RB-4 的子額度與執行指示，D-1 的 US$30 之內）、W-E2-FREEZE 的執行（SPEC-E2 §8.3，acceptor；commit 依 SA-1）、W-E2-RUN（OC-1 §4.2）、G-KB 與 TI-E2-T8（AQ-E2-3 依 CL-E2-17）。

## 8. 高風險類別

H-3：E2D-1、E2D-2、W-E2-BANK、W-E2-TOWN-RUN（Oracle 的輸入與標準答案）。H-2：W-E2-GEO、W-E2-ROUTE、E2D-2（公開地標的座標只在 repo 外；不進 git、log、回覆）；Q-S2-3 的私有檔（只讀兩個明確路徑，結果只有秒數）。H-1：W-E2-ROUTE（路線服務）、W-E2-WX（授權碼在 header）。H-4：W-E2-WX、W-E2-BANK（`-` 是 `null`、不補值；CL-SRC-30）。

## 9. 是否改變 accepted 語義；escalation

**不改變。** 格式與規則全部來自 SPEC-E2 的 BK-\*、OR-\*、EM-\*：本 record 只寫定 SPEC-E2 第 8.3 節留給之後的做法（地標的取得、路線請求、預報的取得時刻、獨立腳本的算法、出題的核對）。新程式放在 EF-6 之外，第一階段的紀錄不受影響；不修改 FM-6、兩個 `prompts.py` 與設定檔。Q-S2-1～Q-S2-3 是 SPEC-E2 已寫明屬 acceptor 的事項（B-E2-7、B-E2-9、B-E2-11），不是新的 contract change。**Escalation：沒有**（E-DA/D1：各選擇的後果可由既有規則裁決；E-DA/D2：沒有被推翻或爭議的先前決定）。

## 10. 受影響的 work items 與 evidence

- **Work items**：W-E2-VOCAB、W-E2-GEO、W-E2-ROUTE、W-E2-WX、E2D-1、E2D-2、W-E2-DATA-RUN、W-E2-TOWN-RUN、W-E2-BANK（新）；W-E2-FREEZE（輸入）；WX-4、WX-5（依賴）；TI-E2-TOWN-FMT（結束）。
- **Evidence**：`derivation-spec-e2.md` §4.4、§5.3、§5.4、§8.3、§10；`derivation-spec-src.md` CL-SRC-16、19、27、28、30；`derivation-spec-wx.md` 第 7 節、DD-WX-7、CL-WX-2、CL-WX-5、CL-WX-12；`decision-20261128-spec-e2-phase-acceptance.md` R-S1～R-S9；`experiments/e2/bank.py`（`SCENARIOS`、`MISSING_ITEMS`、`TOWN_RECORD_KEYS`、`TOWN_NULL_REASONS`）；`experiments/cr01_checks/routing_landmarks.py`（REFERENCE_ROUTES，只讀程式檔，沒有執行）；`src/moto_copilot/routing/valhalla.py`（`VALHALLA_ENDPOINT`）；`experiments/freeze/FM-20261120-01.json`（`category_scheme`、研究用配速表的雜湊）。

Decision: E2 第二階段的資料 work items derived——Lightweight：W-E2-VOCAB、W-E2-GEO、W-E2-ROUTE、W-E2-WX、W-E2-DATA-RUN、W-E2-TOWN-RUN；Lightweight 而必須 audit：E2D-1（獨立的鄉鎮腳本，不匯入 `routes`）、E2D-2（凍結資料的組裝）、W-E2-BANK（含 CL-SRC-30 的逐題核對）；新程式在 EF-6 之外的 `experiments/e2_data/`，凍結資料在 `../e2-freeze-data/`；W-E2-TOWN 仍然需要；acceptor 才能回答的 Q-S2-1～Q-S2-3（附建議）與 D-19 適用的 Q-S2-4、Q-S2-5；12/9 沒有餘裕，Q-WX-1 照用；不改變 accepted 語義；沒有 escalation。

## 11. Clarifications（2026-11-28）

由 Design Authority 依 E2D-1 的 C-1、C-2、C-4 寫定（audit 之前；實作 `bc87784`；worklog `docs/governance/records/worklog/20261128-e2d1-town-oracle.md`，`eb49622`）。依據：本 record 第 3.5、3.7 節與第 4 節；SPEC-E2 §8.3、BK-4、OR-9、CL-E2-7 (b)；`experiments/e2/bank.py` 的 `MANUAL_CHECKS = ("consistent", "corrected")`（EF-6，凍結，不改）。三條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**E2D-1 在 audit 之前不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-S2-1 | 第 3.7 節 W-E2-TOWN-RUN；BK-4 的 `town_record_ref`；`MANUAL_CHECKS`；W-E2-BANK | **與 WX-1 不一致的路線（C-1）：不加第三個值；`manual_check` 以題目為單位。** (1) `town_record_ref` 是每一題標準答案的欄位（BK-4），所以 `manual_check` 判定的是**該題**：`consistent` 的意思是「人工核對之後，獨立腳本的鄉鎮紀錄與產品的對應之間，沒有會改變這一題規則 3 預期結果的不一致」。`corrected`（人工修改了腳本的結果）不使用，因為第 3.7 節不修正任何一方；`bank.py` 是凍結的，不加第三個值。(2) **做法**：W-E2-TOWN-RUN 對每條路線列出不一致的路段（只有 `seg_index` 與兩邊的鄉鎮數，沒有座標）。W-E2-BANK 為每一題核對：該題規則 3 範圍內的路段兩邊一致；或不一致，但兩邊各自的鄉鎮在該題 [`earliest_departure`, `latest_arrival`] 重疊的每個預報時段中，PoP 的分類都相同（或都是 `null` 且原因相同），使 Oracle（以獨立腳本的鄉鎮）與 A3（以產品的對應）對該題得到同一個規則 3 結果。成立就是 `consistent`；不成立就不出這一題。W-E2-BANK 的 worklog 逐題記錄核對的路段數與不一致而判為不影響的路段數。(3) Oracle 的 `rule3_table` 一律用獨立腳本的鄉鎮（第 4 節），不以產品的對應取代。E2D-1 的 `town_record_ref` 只接受 `consistent` 是正確的 |
| CL-S2-2 | 第 3.5 節 E2D-1 的定位規則 | **點落在兩個重疊的多邊形中（C-2）：兩個代號都採用，不當成資料錯誤拒絕。** 這是規則的字面讀法，也與 SPEC-001 7.13 第 2 項（經過的鄉鎮全部採用、取最高）的保守方向一致；界線資料中少量的重疊不是拒絕整份的理由。W-E2-TOWN-RUN 的 worklog 記錄每條路線中落在兩個以上鄉鎮的點數；任何一條路線超過 5 點時停止並 route 至 DA（可能表示快照有系統性的問題）。C-3（共用邊上的點只屬於一個鄉鎮，WX-1 兩個都算）是預期的差異，由 CL-S2-1 處理 |
| CL-S2-3 | 第 3.5 節 E2D-1 AC(4)；CL-E2-7 (b)；TI-E2-TOWN-FMT | **`partially_unmapped`（C-4）：確認。** 一個路段的測試點（它的終點與前一個路段的終點；第 0 段只有它的終點，所以永遠不會是部分）中至少一點對到鄉鎮、至少一點對不到時是 `true`；全部對不到時鄉鎮是 `null`、原因 `outside_boundaries`；全部對到時是 `false`。加上第 3.5 節 AC(4) 的代號語法與 `town_record_ref` 的形狀，**TI-E2-TOWN-FMT 結束**。C-5 的紀錄格式 `moto-e2-town-record/1` 由 Executor 定義是可以的（它是 E2D-1 自己的輸出檔，BK-4 只要求 `town_record_ref` 的三個鍵），audit 核對它是封閉、嚴格 JSON 而且沒有座標 |

**Clarification（2026-11-28，續）。** 由 Design Authority 依 W-E2-ROUTE 的 C-3、C-4 與請求數的衝突寫定（worklog `docs/governance/records/worklog/20261128-e2-route.md`，`73c4016`）。依據：worklog 記錄的產品路線流程（每個方向一個 `/route`、一個 `/trace_attributes`，最後一個 `/status`；以匯出執行 `tests/test_routing_engine.py` 核對）與 D-22（Q-S2-5 (A)：每條路線最多 4 個請求）。第 3.3 節的「每條路線最多 4 個請求」是本 DA 對產品流程的**錯誤估計**：單向需要 3 個、來回需要 5 個。CL-S2-4 以新的問題 Q-S2-6 處理；三條都不改變 accepted 語義。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-S2-4 | 第 3.3 節 W-E2-ROUTE 的「網路」列；Q-S2-5／D-22；新問題 Q-S2-6 | **請求數的上限。** (1) 已完成的 R2（單向，3 個請求，都在 D-22 之內）有效，不重做。(2) R1、R3、R4（來回）每條需要 5 個請求，超過 D-22 的 4 個；在 Q-S2-6 被採用之前**不送出**。(3) 不以擋下 `/status` 的方式湊進 4 個：快照的引擎版本會被記為 `unreported`，那不是事實（Executor 的判斷正確）。(4) Q-S2-6 只放寬請求數，主機、送出的內容、不重試、快照在 repo 外都與 D-22 相同；屬 D-19 可以代答的網路授權（不涉及 RB-1、支出、憑證、刪除、Bindings 或 acceptor 才能提供的內容），與 D-22 同一類。(5) 採用之後，第 3.3 節的「網路」列讀作：單向最多 3 個、來回最多 5 個，全部路線合計最多 18 個 |
| CL-S2-5 | 第 3.3 節 (3)（OR-7 的 `manual_road_name_list`）；SPEC-E2 OR-7 | **國道名稱的清單（C-4）：在契約內。** OR-7 要的是「獨立於工具的來源」的人工對照，沒有指定清單的出處；Executor 依公開知識寫出的清單（記在 worklog，作為方法的證據）符合它。「只有號碼 1～10、沒有名稱的國道寫法」判為 `unverifiable` 是保守的讀法（不採用該路線），正確。另加兩條（之後的路線適用，R2 不受影響）：(a) 名稱中含「國道」「高速公路」或「國N」（N 是數字）的任何道路都判為 `has_freeway`；(b) 名稱中含「快速公路」或「快速道路」的道路不在國道清單內，但部分路段禁止機車行駛，worklog 記錄它們的名稱與出現的路線，任何一條出現時停止並 route 至 DA（不屬 OR-7 的判定，是另外的保守核對） |
| CL-S2-6 | 第 3.3 節；SPEC-E2 的報告（E2-5）；W-DOC-FINAL | **長度的差與圖資日期（C-3）：記錄，並注意說法。** (1) 路段長度的合計比路線服務回報的距離短 0.10%：路線目錄的長度是產品依折線點的 haversine 計算（SG-3、SG-6 的捨入），與引擎的距離算法不同；E2 的報告與文件寫路線長度時一律引用路線目錄的累計長度，不寫成與路線服務的距離相同，也不寫成實測的里程。(2) `map_data_date` 是路線服務回報的圖資檔修改日期，不是 OpenStreetMap 資料的日期：任何陳述都寫成「路線服務回報的圖資檔日期」，不寫成「地圖資料的日期」或「路況的日期」。這兩點記為 **TI-S2-ROUTE-WORDING**（owner DA，交 W-DOC-FINAL 與 E2 的報告） |

**問題 Q-S2-6（D-19 適用）：W-E2-ROUTE 每條路線的請求數**

> 產品的路線程式每個方向送出一個路線請求（`/route`）與一個國道檢查用的請求（`/trace_attributes`），最後再送一個狀態請求（`/status`，記錄引擎的版本）：單向路線需要 3 個請求，來回路線需要 5 個。D-22 授權的是每條路線最多 4 個，所以三條來回路線還沒有送出。要怎麼做？
> - (A) 放寬為單向最多 3 個、來回最多 5 個請求，全部路線合計最多 18 個（已用 3 個）；其他條件與 D-22 相同：只連 `valhalla1.openstreetmap.de`、不重試、只送公開地標的座標、快照放在 repo 外 (Recommended)
> - (B) 維持 4 個：三條來回路線不取得，E2 只有一條單向路線（題目的種類與 BK-3 的來回必備題都無法滿足）

Decision: CL-S2-4（第 3.3 節的 4 個是本 DA 的錯誤估計；R2 有效；來回路線在 Q-S2-6 之前不送；不擋 `/status`）、CL-S2-5（國道清單依公開知識在 OR-7 之內；加上「國道／高速公路／國N」與「快速公路」的兩條核對）、CL-S2-6（長度與圖資日期的說法，TI-S2-ROUTE-WORDING）；Q-S2-6 建議 (A)，D-19 適用；沒有 escalation。

**Clarification（2026-11-28，續二）。** 由 Design Authority 依 W-E2-ROUTE 的 C-8 寫定（worklog `docs/governance/records/worklog/20261128-e2-route.md` 第 12 節）。D-26（Q-S2-6 (A)）之下合計 18 個請求、都是 200、沒有重試；R1、R2、R4 已採用。Clarification（治理 §5.3 type 2），不改變 accepted 語義。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-S2-7 | CL-S2-5；SPEC-E2 OR-7；第 3.3 節 (3)；W-E2-WX 的縣市 | **與 `台N線` 列在同一個名稱清單中的單獨數字（C-8）：讀作該省道，R3 採用。** (1) CL-S2-5 把「只有號碼 1～10、沒有名稱」判為 `unverifiable`，是因為單獨的數字可能是國道的編號。當**每一次**出現的單獨數字 N 都與 `台N線`（同一個 N）列在**同一個**名稱清單中時，它是該省道的路線編號（同一條路的另一種寫法），不是另一條路。R3 的 `8` 符合：4 個 maneuver、去程 179 個與回程 179 個 edge，全部都與 `台8線` 同列。人工的獨立判斷另有兩個依據：國道 8 號在臺南市，不在東勢至谷關的中橫西段；這段路是省道台 8 線（公開的知識，不取自路線工具）。所以 R3 的 OR-7 結果是 `no_freeway`，方法仍是 `manual_road_name_list`；worklog 記錄這個推理與計數。(2) **範圍**：只在「每一次出現都與同號的 `台N線` 同列」時適用；有任何一次單獨出現、或與不同號的道路同列，仍是 `unverifiable`。CL-S2-5 的其他規則不變。(3) 產品的國道檢查（`pass`）是路線工具的結果，不作為 OR-7 的依據；道路等級（`primary`）也是工具的輸出，只記錄，不作為判定的理由。(4) **R3 採用**：不需要新的請求；以已存的快照寫出 R3 的 `SegmentTowns`（第 3.3 節 (4)）。(5) **最後的路線**：R1 埔里酒廠 ↔ 武嶺（`RS-c91d69bf9d`）、R2 埔里酒廠 → 武嶺（`RS-73512949c4`）、R3 東勢區公所 ↔ 谷關（`RS-eedbf8303f`）、R4 嘉義車站 ↔ 阿里山車站（`RS-6db51cb5d6`），與 D-23 相同。**W-E2-WX 的縣市**：南投縣、臺中市、嘉義縣、嘉義市，8 個請求（上限 10）；縣市以 R3 的 `SegmentTowns` 寫出之後的紀錄為準，若多出縣市而超過 10 個請求，停止並 route 至 DA |

Decision: CL-S2-7（每一次都與同號 `台N線` 同列的單獨數字讀作該省道；R3 的 OR-7 為 `no_freeway`，採用；四條路線與 D-23 相同；W-E2-WX 是南投縣、臺中市、嘉義縣、嘉義市的 8 個請求）；沒有 escalation。

**Clarification（2026-11-28，續三）。** 由 Design Authority 依 WX-5（#68）的 C-2、C-3 寫定（`derivation-spec-wx.md` CL-WX-16 的同一次裁決；`experiments/e2/runner.py` 的 `check_weather(questions, bundles, catalogs)` 與 `product_rule3_input`，`cb07ce9`）。`freeze_e2.py` 在 EF-6 中、已凍結（R-S1、R-S2），所以不修改它；兩項核對放在本 record 的 work items。Clarification（治理 §5.3 type 2），不改變 accepted 語義。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-S2-8 | 第 3.6 節 E2D-2 的 AC；第 3.7 節 W-E2-DATA-RUN；第 3.8 節 W-E2-BANK (6)；W-E2-FREEZE；SPEC-E2 RN-6、EM-9 | **凍結之前以 `check_weather` 核對（C-2）。** `freeze_e2.py` 只核對 `weather` 的結構；`SegmentTowns` 與路線目錄不符、或 `forecast_evidence` 不是該快照的 Evidence 的凍結資料檔可以被凍結，到 `run` 才被拒絕。為了不在第二階段之後才發現：(1) **E2D-2 的 AC 增加 (6)**：每一個寫出的凍結資料檔，以 `experiments/e2/runner.py` 的 `check_weather`（對它的題目與路線目錄）核對通過；E2D-2 匯入 `runner` 只用這個函式與 `product_rule3_input`，不修改它們。(2) **W-E2-DATA-RUN** 對真實的檔執行同一核對，worklog 記錄每個 `bundle_id` 的結果。(3) **W-E2-BANK (6)** 在凍結前的記憶體核對中也呼叫它（題目與凍結資料檔的對應定案之後）。(4) **W-E2-FREEZE**（SPEC-E2 §8.3，acceptor；commit 依 SA-1）在寫出凍結清單之前，以 E2D-2 的核對（不改 `freeze_e2.py`）對全部的題目再執行一次；任何一題不通過就不 commit，route 至 DA。這一條也寫進 W-E2-FREEZE 之後的派工內容 |
| CL-S2-9 | 第 3.8 節 W-E2-BANK (5)；BK-4 的 `rule3_table`；BK-5 的 `weather`；CL-S2-1 | **`rule3_table` 與凍結的 `weather` 的一致（C-3）：歸 W-E2-BANK。** (1) **預報的部分**：每一題的 `rule3_table.forecast` 必須由**同一個**預報快照抽出——該題凍結資料檔的 `weather.snapshot` 的 SHA-256（規則 B）記在 W-E2-BANK 的 worklog，抽出程式以同一個檔為輸入，每個 (鄉鎮, 時段) 的 PoP（含 `null`）與快照相同；W-E2-BANK 以程式逐一比對並記錄比對的筆數。(2) **鄉鎮的部分**：`rule3_table` 的鄉鎮來自 E2D-1（獨立腳本），`weather.segment_towns` 來自 WX-1；兩者不要求相同，依 CL-S2-1 逐題判定（不一致只允許不影響該題規則 3 的預期結果）。(3) **路線**：兩者都屬該題的 `route_id` 與同一份凍結的路線目錄（`catalog_version` 相同）。(4) 任何一項不成立：該題不出，或修正抽出的程式後重做（不修改快照、不修正任何一方的鄉鎮）。W-E2-BANK 的 audit 核對 (1)～(3) |

**Clarification（2026-11-28，續四）。** 由 Design Authority 依 E2D-2 的 C-1、C-3 寫定（audit 之前；實作 `870d04c`，父 commit `7d1f1cc`；worklog `docs/governance/records/worklog/20261128-e2d2-build-data.md`，`1ae49c3`）。本 DA 以 `grep` 核對：`experiments/e2/tools.py`、`planner/weather.py`、`planner/rule3_provider.py` 都不輸出快照的 `note`；`make_forecast_evidence` 接受 `source_type = simulated`，`version` 列出每個來源的資料集代號與回應檔的 SHA-256。兩條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**E2D-2 在 audit 之前不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-S2-10 | TI-61-2；SPEC-001 6 的 `EV-FORECAST`（模擬預報是 `simulated`）；SPEC-E2 BK-2、BK-3、BK-5、NFR5；第 3.6、3.8 節；CL-SRC-30 | **模擬預報題（C-1）：可以出，但有條件。** (1) **為什麼不避免**：BK-3 在有來回行程時要求「範圍內有提醒（規則 3 FAIL）」的必備題；12 月的真實預報中可能沒有時間不變的 ≥70% 時段，那時只能以模擬預報出題（`N_weather_sim` ≤ 3，SPEC-E2 已接受）。(2) **模擬的回應**：由 W-E2-BANK 手寫一份**依氣象署鄉鎮預報格式**的合成回應檔（放在 `../e2-freeze-data/forecast/`，不進 git），以產品的 `parse_forecast` 解析；所以 `EV-FORECAST.version` 中的資料集代號表示**它依循的格式**，SHA-256 是**該合成檔**的雜湊——兩者都是事實，不表示資料來自氣象署。(3) **必須標成模擬的地方**：凍結資料檔的 `weather.origin = simulated`；`EV-FORECAST` 的 `source_type = simulated`、`simulated = true`；`source` 的文字固定為「E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）」；題目的 `weather_origin = simulated`。(4) **快照的 `note`**：它是產品寫定的說明文字（描述氣象署的預報），模擬的快照照樣帶著它；它只存在凍結資料檔中，不出現在 A2 的工具輸出、A3 的 PlanResult 或任何送給模型的內容（本段開頭的核對），所以不構成對外的陳述。W-E2-BANK 的 worklog 與 E2 的報告寫明：「模擬預報題的快照沿用產品的格式與固定說明；資料是模擬的」。任何報告或文件不得引用模擬快照的 `note` 作為資料來源的說明。之後若產品要支援模擬快照的專用說明，記為 **TI-S2-SIM-NOTE**（owner DA，第二階段之後；不在第二階段之前修改 `forecast.py`）。(5) **優先使用真實預報**：模擬只用於真實預報中無法出的必備題（例如規則 3 FAIL）；`missing_forecast` 題優先以真實快照中的空檔或 `-` 出題（CL-SRC-30 (3)）。(6) **W-E2-BANK 的用語規則**：模擬題的 `text` 與 `route_text` 不提氣象署或真實的預報；三組讀同一個凍結資料檔，所以公平不受影響；報告依 SPEC-E2 的 AP2-\*／NFR5 分開列出模擬題，不把模擬題的結果寫成對真實天氣的判斷 |
| CL-S2-11 | BK-6（`stations=<該路線凍結資料檔的站清單>`）；FP-1～FP-3；第 3.6 節 E2D-2 (1)、(2) | **把整份站點快照交給 `build_catalog`（C-3）：在契約內。** BK-6 要求路線目錄與凍結資料檔使用**同一份**站清單；E2D-2 兩處都用整份 `stations-cpc-20261128.json`，符合。哪些站成為沿線的檢查點由 `build_catalog` 自己的規則決定（FP-2 排除國道服務區、FP-3 的 200 m），E2D-2 不另外篩選，避免在資料工具中加入判斷。`catalog_version` 與檢查點兩種做法相同（worklog 的核對）；差別只是凍結資料檔的大小與 A3 收到的 `StationInputs` 的站數。站點是公開資料，沒有隱私的問題。W-E2-DATA-RUN 照此執行 |

Decision: CL-S2-10（模擬預報題可以出：合成回應依氣象署格式、`version` 是格式與合成檔的雜湊、所有欄位與固定的 `source` 文字標成模擬；`note` 不對外輸出，報告揭露；只在必備題需要時使用；TI-S2-SIM-NOTE）、CL-S2-11（整份站點快照交給 `build_catalog` 在 BK-6 之內）；E2D-2 不需要 correction；沒有 escalation。
