# Derivation record — SPEC-RTE：路線目錄、切段、檢查點、加油站投影與配速資料中的路線涵蓋比例（G-RTE）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-rte`（v1，2026-11-19） |
| Spec | **SPEC-RTE v1**＝第 2 節引用的既有段落（commit `e5a7559` 的內容）＋第 4 節的 DA 決定（切段 SG-\*、路線紀錄 RC-\*、加油站投影 FP-\*、途經點 WP-\*、編號 CN-\*、涵蓋比例 RS-\*、RI 守門 CS-\*、Spike 的處置 SP-\*）＋第 6 節的 Ticket 定義＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（第 5 節 frontier 第 11 列「G-RTE derivation」；事件 71） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec/`、`docs/cr/`、`docs/ui/` 自 `873e37a` 起沒有變更（`git log 873e37a..e5a7559` 對這些路徑為空，見第 12 節）；本 record 引用 `e5a7559` 的內容，與 `873e37a` 相同 |
| 跨 Spec 的決定 | `decision-20261117-oc1-first-run-derivation.md`（BD-1～BD-5、§4、§6 G-RTE 列）；`derivation-spec-r1.md`（R1-4 的共用介面、CL-R1-5、CL-R1-7）；`derivation-spec-b1.md` CL-B1-4（`category_scheme` 格式）；`decision-20261118-spec-r1-phase-acceptance.md` §10（SIA-R1-G06、G10）；`decision-20261119-spec-e1-phase-acceptance.md` §11（TI-E1-RTE-1、FM-6、FG-6、FG-8）；`decision-20261119-issue21-qda.md` §1.5（TI-E1-RTE-1）；`decision-20261117-high-risk-categories.md` |
| Lane | Formal（Spec＋Tickets＋Orchestrator）：四張 Ticket 與依賴（治理 §3.6-C），並建立 `sources`、`planner`、E2 將依賴的路線目錄與檢查點基線（治理 §3.6-B） |
| Tickets | RTE-1～RTE-4（第 6 節）。GitHub Issues 尚未建立；依 OC-1 §4.1、D-3 建立，Issue 內文依第 6.0 節的規則取自本 record。Issue 建立前不得啟動 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；RTE-1～RTE-4 以合成資料可完成，**implementation-ready（Issue 建立後）**。路段對應鄉鎮（SB-3）**BLOCKED**，不建立 Ticket（第 5 節 W-RTE-TOWN）。G-RTE 不修改 FM-6 程式指紋範圍內的任何檔案，不影響 E1 的凍結時點（第 4.10 節）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：Must 模組 `routes`（`DESIGN.md` §9.1：「路線目錄；沿線檢查點、路段對應鄉鎮、配速資料中的路線涵蓋比例」）、`tests/`；功能細節依 FR1、FR5（「加油站與檢查點沿任意路線自動產生」）與 §2.3 Scope Matrix 的 Must 欄（路線列「沿線檢查點、路段對應鄉鎮」；GPX 與 Profile 列「配速資料中的路線涵蓋比例（`ridden_share_pct`）」；補給列）。
- OC-1 §2.1 第 3 項：既有 `routes` Spike 依 Spec 檢視，符合的納入，不符合的返工（第 4.9 節）。
- OC-1 §2.3：私有資料不進版控、不送第三方；測試只用合成資料（RB-7）；本 Spec 不需要任何 API 支出或網路。
- OC-1 §3.1：AB-1、AB-3、AB-4、AB-6、AB-10、AB-13 的部分，AB-5 的鄉鎮對應部分（BLOCKED）（第 7 節）。§3.2：PASS／FAIL／BLOCKED 語義。
- OC-1 §4.1：DA derive「`routes` 等目前沒有票的工作」的 Spec 與 Tickets；建立 derived Issues（D-3）。
- OC-1 §5：SB-3、SB-4、SB-5、SB-6、SB-10 涵蓋的部分在 Blocker 關閉前不得納入 Formal run 的 Tickets。
- acceptor 對本 run 的指示（run record 第 1 節第 4 項）：「接著 derive 並執行 G-RTE（路線目錄、切段、檢查點、加油站投影）。SB-3 尚未解決的部分保持 BLOCKED，其他可執行工作不得因此停止。」

## 2. Spec 的內容（引用）

| 來源（commit `e5a7559`） | 引用的段落 |
| --- | --- |
| `DESIGN.md` §2.1、§2.3 | FR1 的「實際道路路線」「來回行程」；FR5 全文與其差異欄（「檢查點由加油站投影到路段邊界與來回行程的折返點產生，同一座加油站在去程與回程都經過時各一個」）；Scope Matrix 的路線、GPX 與 Profile、補給三列的 Must 欄 |
| `DESIGN.md` §5 | 「目標路線」資料處理流程第 1、2、3、5 項（第 4 項「路段對應鄉鎮」屬 SB-3，第 5 節）；共通規則的 ID、路段類別、來源追溯三列；版控外私有資料表的「裁切後的軌跡」「從住家或出發錨點出發的路線目錄與路線快照」兩列；契約 2 全部（路線、路線路段、檢查點的欄位與不變條件 1–5，及其後兩段：來回行程與 `waypoint` 的說明、`target_gpx` 的來源追溯）；「Profile 更新後的路線（2026-11-15 的裁決）」一段；「路線模組的確定性規則」表中 `ridden_share_pct` 的算法一列 |
| `DESIGN.md` §9.1、§9.2 | `routes` 列；`routes` 的依賴（`routing` 的路線幾何；`ingest` 的衍生路段表與裁切後軌跡）；`pace` 依賴 `routes`（所以 `routes` 不匯入 `pace`，DD-RTE-1） |
| `docs/spec/SPEC-001-plan-schema.md` | §2 的「隱私」「雜湊與正規化」兩列；4.7 FuelPlan 的 `checkpoints` 說明與 FuelCheckpoint 的 `kind`（只作為檢查點來源的約束；FuelPlan 的組裝不屬本 Spec）；4.12 中 `turnaround_checkpoint_id`、`ridden_share_pct` 兩列與「`ridden_share_pct` 只用來告知」一句；5.4 的「涵蓋比例的接近判定」「起點、終點與途經點的偏移門檻」兩列；5.5 涵蓋比例的三則固定文字與其條件欄（不修改，只作為 RS-6 的一致性對象）；7.11 第 2 項（去程、回程與折返點的切段、加油站在兩個方向各自投影、`waypoint`）、第 9 項中「途經點的檢查點」與「檢查點依行經的順序編號；同一個位置有多個檢查點時加油站在前」、第 10 項全部；第 9 節 S21、S38、S41、S42、S81 中屬於路線目錄的部分（第 6 節逐票界定），RI-1～RI-3 |
| `docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` | §2.7（`ridden_share_pct` 的接近判定）；修正 G |
| `docs/ui/UI_CR01_DELTA.md`（G3 之後的 UI 差異，只讀） | 第 246–254 行「配速資料涵蓋比例的句子」的三種情形（有接近的里程／沒有接近的里程／無法比對）；第 241 行與 CR-C4（去程與回程都經過的加油站出現兩次） |
| `docs/cr/CR-01-appendix/ui0_decision_table.md` | U-15（涵蓋比例的三句，2026-11-15 照原文批准） |
| `docs/grill/g1-grill-input.md` | Q5 的 CR-01 取代欄（檢查點由加油站快照沿路線自動產生，落在路段邊界，來源由 `station_ref` 指向加油站快照；模擬的檢查點須標記為 simulated）；第 230 行的實作備註 |
| `docs/cr/CR-01-appendix/research.md`（研究，不是裁決） | 第 329 行「加油站沿線投影（排除國道服務區站）」；第 358 行對中油資料集欄位的研究陳述（本 DA **NOT VERIFIED**，FP-2） |
| 既有程式（引用其行為，不重新定義） | `src/moto_copilot/routing/source.py` 的 `get_route`、`AdoptedRoute`、`AdoptedLeg`（SPEC-R1 R1-4 的共用介面）；`routing/adoption.py` 的 `nearest_on_shape`（CL-R1-7 的點到線段距離與沿線里程）與 `OFFSET_LIMIT_M` 的用法；`routing/canonical.py` 的 `sha256_hex`（SPEC-001 §2 的正規化）；`ingest/segments.py` 的 `IngestParams`、`curvature_deg_per_km`、`haversine_m` 與 `build_rows` 的切段規則；`ingest/geometry.py` 的 `GeoPoint`；`pace/table.py` 的 `classify`、`category_scheme`（CL-B1-4 第 3、4 項）、`compute_eta`；`contracts/validate.py` 的 `validate_route_catalog`；`routes/catalog.py` 的 Spike（第 4.9 節） |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：路段對應鄉鎮（SB-3，第 5 節）；加油站快照的取得、資料集欄位與營業時間的格式、`station_status`、油量計算、FuelPlan 與 FuelCheckpoint 的組裝、模擬檢查點的 simulated 標記（G-SRC）；封路情境（G-SRC）；規則 2 的判定（G-VAL）；RouteSummary 與 PlanResult 的組裝、涵蓋比例句子的選用與顯示（G-PLN、G-CON、G-APP）；路線請求的解析與途經點位置的來源（G-RREQ、G-KB）；主程式在計算 ETA 前呼叫 RI 守門的接線（G-PLN）；路線目錄的檔案格式與凍結（E2 Oracle 讀凍結的路線目錄，G-E2）；配速行程裁切後軌跡的取得流程（G-ING）；`route_source = trip` 的示範路線的重建（R01、R02 維持 fixture）；`DESIGN.md`、`docs/spec/` 的文字同步（G-DOC）。

## 3. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. **範圍。** `routes` 是 OC-1 §2.1 第 1 項的 Must 模組；FR5 的「加油站與檢查點沿任意路線自動產生」與 §2.3 的「沿線檢查點」「配速資料中的路線涵蓋比例」都是 Must。OC-1 §4.1 明列 DA derive `routes` 的 Tickets；first-run derivation §6 G-RTE 列把「投影規則、routes 的 Spec」的 authority 指給 DA，SPEC-R1 phase acceptance SIA-R1-G06 確認「加油站投影規則由 DA 自己定義」。本 Spec 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction（不使用 Google Maps、不做 P90）。
2. **語義的來源。** 切段（`DESIGN.md` §5「方法和歷史 GPX 相同」）、折返點與兩個方向各自投影（7.11 第 2 項，2026-11-15 裁決）、`waypoint` 檢查點與編號（7.11 第 9 項，O-2 與處置第 9.5 節的裁決）、`ridden_share_pct` 的算法（7.11 第 10 項，SPEC-RESOLUTION-001 §2.7 裁決）、RI-1～RI-3（處置第 9.10 節的裁決）都已由 acceptor 裁決。本 Spec 只補上裁決沒有寫、實作必須的操作定義（第 4 節逐項寫明依據），屬治理 §5.3 第 2 類。
3. **與 SB-10 的關係**（first-run derivation BD-2）。本 Spec 碰到的 SPEC-001 第 10 節項目：

| 第 10 節 | 本 Spec 使用的內容 | 定案的依據 |
| --- | --- | --- |
| SD-28 `ridden_share_pct` 的算法 | 全部（取樣、接近、片段、只比對配速行程、分方向比對再合計） | 「已定」：修正 1、SPEC-RESOLUTION-001 §2.7、修正 G |
| SD-40 `waypoint` 檢查點與編號 | 途經點建立 `waypoint` 檢查點、兩個方向各一個、依行經的順序編號、同一個位置加油站在前 | O-2 的裁決；處置第 9.5 節的裁決 |
| SD-15 RouteSummary | **不產生** RouteSummary；只產生 `turnaround_checkpoint_id` 所指的檢查點（契約 2 不變條件 4、7.11 第 2 項）與 `ridden_share_pct` 的值（SD-28） | 不使用 SD-15 的未定部分 |
| SD-32 路段對應鄉鎮 | 不使用（第 5 節 BLOCKED） | — |

   沒有一項的剩餘內容落在 SB-10 之內。
4. **與 SB-3 的關係。** 路段對應鄉鎮（`DESIGN.md` §5 目標路線第 4 項、SPEC-001 7.13）屬 SB-3（未關閉，依賴 C3）。依 OC-1 §5 不納入任何 Ticket，列為第 5 節的 BLOCKED work item；其餘部分不依賴它（7.13 第 8 項「對應結果的存放」尚未決定，本 Spec 的路線目錄不為它預留欄位）。
5. **契約版本與介面。** 本 Spec **不改變**契約 2 v0.3 的欄位、型別或不變條件，不修改 `contracts/`，`CONTRACT_VERSION` 維持 `"0.3"`；不改變 SPEC-R1 的共用介面（只讀取 `get_route` 的回傳值）。路線目錄比契約更嚴的性質（編號順序、投影規則）由 `routes` 的測試保證，不加進契約的驗證程式（DD-RTE-2）。因此沒有契約變更，也沒有既有介面的變更。
6. **限制。** 測試只用合成資料，不連網；`routes` 不讀寫任何檔案、不送出任何請求、不寫 log；不讀 `data/`。

## 4. DA 決定與 clarifications（SPEC-RTE 的一部分）

**誰決定。** 下列每一項都標明依據。「裁決」指 acceptor 已裁決的內容，本 Spec 原樣寫入；其餘是本 DA 依治理 §3.6-A、§5.3 第 2 類寫定的操作定義（裁決沒有寫、實作必須的最小內容）。沒有任何一項需要 acceptor 確認才生效。

### 4.1 模組、依賴與共通限制

| ID | 決定 |
| --- | --- |
| DD-RTE-1 | **位置與依賴。** 新增 `src/moto_copilot/routes/segmenting.py`（RTE-1）、`checkpoints.py`（RTE-2）、`coverage.py`（RTE-3）、`rebuild.py`（RTE-4），並在 `routes/__init__.py` 匯出新的公開名稱（既有的三個 Spike 名稱保留）。`routes` 可以匯入：標準函式庫；`moto_copilot.ingest` 的 `IngestParams`、`curvature_deg_per_km`、`haversine_m`、`ingest.geometry.GeoPoint`；`moto_copilot.routing` 的 `AdoptedRoute`、`AdoptedLeg`、`routing.adoption.nearest_on_shape`、`sha256_hex`；`moto_copilot.contracts` 的 `validate_route_catalog` 與 `contracts.schemas` 的常數。**不匯入** `moto_copilot.pace`（`DESIGN.md` §9.2：`pace` 依賴 `routes`）、`experiments/` 的任何模組、任何 HTTP client。依據：§9.2 的依賴方向；重用 `nearest_on_shape` 使投影的距離與沿線里程和 SPEC-R1 的偏移檢查是同一個量（CL-R1-7） |
| DD-RTE-2 | **契約不改。** 輸出的路線目錄紀錄必須通過既有的 `validate_route_catalog`（零違反）；`build_catalog` 在回傳前自我核對，有任何違反就拋出例外，不回傳部分結果。本 Spec 的其他性質（CN-\*、FP-\*、WP-\*）由 `routes` 的測試保證 |
| DD-RTE-3 | **只在記憶體中。** `routes` 的新程式不開啟、不寫入任何檔案，不送出網路請求，不寫 log。路線目錄含路段終點的座標（契約 2），由呼叫者決定是否保存；從住家或出發錨點出發的路線目錄不進版控（`DESIGN.md` §5）。例外訊息不含任何座標值、軌跡點或檔案路徑；可以含 `route_id`、`checkpoint_id`、`station_ref`、`seg_index` 與固定的原因 |

### 4.2 切段與分類（RTE-1）

| ID | 決定 | 依據 |
| --- | --- | --- |
| SG-1 | **輸入。** 一個 `AdoptedRoute`（`get_route` 的回傳值），`route_source` 是 `routing` 或 `target_gpx`；`trip_type` 是 `one_way` 時恰有一個 `outbound` leg，`round_trip` 時依序是 `outbound`、`return`。其他情形（含 `route_source = trip`、leg 的數目或方向不符）是錯誤 | SPEC-R1 R1-4 (f)；DD-RTE-2 |
| SG-2 | **每個 leg 分開切段**，不讓任何路段跨過折返點。leg 的點依原順序使用，不反轉、不重排、不插值、不去重複。leg 少於 2 點、含非有限或超出範圍的座標、或總長度為 0 是錯誤 | 7.11 第 2 項：「去程與回程分開切段，折返點一定是路段邊界」 |
| SG-3 | **切段規則與 `ingest` 相同**（`DESIGN.md` §5「方法和歷史 GPX 相同」；`build_rows` 與 Spike `build_route` 的做法）：沿 leg 的點累計相鄰兩點的 `haversine_m`；累計長度第一次 ≥ `IngestParams().segment_m`（1000 m）的那一點結束一個路段，下一個路段從同一點開始（路段邊界都在 leg 的點上，不插值）；最後剩下的長度 ≥ `IngestParams().min_last_m`（300 m）時自成一段，否則併入前一段；leg 只有一段時不併。參數一律取 `IngestParams()` 的值，沒有參數可以改它們 | 與 `ingest` 同一組規則，使路線路段與行程路段的長度分布可比 |
| SG-4 | **曲率與分類。** 每個路段以 `ingest.curvature_deg_per_km(路段的點, 路段長度, IngestParams().resample_m)` 計算曲率；結果是 `None` 時是錯誤（契約 2 不允許 `seg_category` 為 `null`），不給預設類別。類別依配速表的門檻：曲率 < c1 是 `C1`；否則 < c2 是 `C2`；其餘是 `C3`（與 `pace.classify` 相同，CL-B1-4 第 3 項） | CL-B1-4 第 3、4 項；RI-2「依新的門檻重新分類」 |
| SG-5 | **`category_scheme` 的解析。** 呼叫者提供配速表表頭的 `category_scheme`（字串）。它必須完全符合 `curv-tercile-<c1>-<c2>`：兩個值都是 ASCII 十進位整數、沒有前導零（`0` 本身可以）、c1 ≤ c2，整個字串沒有其他字元（包括結尾的換行）。不符合時是錯誤，不建立路線目錄。路線目錄的 `category_scheme` 就是這個字串 | CL-B1-4 第 4 項：「格式固定，之後 `routes` 要由它還原門檻（RI-2）」；c1 ≤ c2 是三分位規則的性質，不符合表示輸入損壞（fail closed） |
| SG-6 | **編號與取位。** 路段的 `seg_index` 跨 leg 連續：去程是 0…n_out − 1，回程是 n_out…n − 1（「編號小於去程段數的是去程」）。`length_m` = round(路段長度, 1)，必須 > 0；`cum_length_m` = round(到這一段為止的 `length_m` 總和, 1)；`total_length_m` = 最後一段的 `cum_length_m`；`end_lat`、`end_lon` = round(路段最後一點的座標, 6)。投影與途經點使用的 leg 內邊界里程 b₀ = 0、b₁…b_k（k 是該 leg 的段數）是**未取位**的累計 haversine 長度 | 7.11 第 2 項；契約 2；Spike `build_route` 的取位 |

### 4.3 路線紀錄與 `catalog_version`（RTE-2）

| ID | 決定 |
| --- | --- |
| RC-1 | **路線紀錄。** `route_id`、`route_source`、`trip_type`、`snapshot_id` 取自 `AdoptedRoute`；`source_trip_id` 是 `null`（契約 2 不變條件 5）；`n_segments`、`total_length_m` 取自 SG-6；`category_scheme` 取自 SG-5 |
| RC-2 | **`name`。** `routing`：呼叫者提供的非空字串（路線請求的公開地標名稱，由之後的 Planner 整合組成，TI-RTE-PLN-1）。`target_gpx`：固定為 `目標路線 GPX`，呼叫者不得提供（提供時是錯誤），使檔名或路徑不可能進入路線目錄（SPEC-001 §2 隱私列） |
| RC-3 | **`catalog_version`** ＝ `cat-` 加 `sha256_hex(範圍)` 的前 10 碼（小寫十六進位），範圍是 `{"builder": "rte-1", "route": 路線紀錄去掉 catalog_version, "route_segments": [...], "checkpoints": [...], "station_snapshot_version": ...}`，正規化依 SPEC-001 §2（`routing.canonical`）。相同的輸入得到相同的版本；分級門檻、檢查點或加油站快照的版本任何一項不同，版本不同。依據：`DESIGN.md` §5 來源追溯列（ETA 表頭的 `catalog_version` 要能追回路線目錄）；以內容決定版本，與 `snapshot_id` 的做法一致 |
| RC-4 | **加油站快照的版本**（`station_snapshot_version`）：呼叫者提供的非空字串，識別所用的加油站快照（格式由 G-SRC 定義）。它只進入 RC-3 的範圍，並隨回傳的路線目錄物件一起保留，供之後的來源證據使用；契約 2 沒有它的欄位，不新增 |

### 4.4 加油站投影（RTE-2；first-run derivation G-RTE 列的未定事項）

| ID | 決定 | 依據 |
| --- | --- | --- |
| FP-1 | **加油站的輸入欄位（`routes` 這一側的最小介面）。** 每一筆：`station_ref`（非空字串，在同一份輸入中唯一；契約 2 的「加油站快照中的站代號」）、`name`（非空字串或 `null`）、`lat`、`lon`（有限的數，−90～90、−180～180）、`on_freeway`（布林，是否位於國道服務區）。其他欄位（營業時間、品牌、地址）不屬於 `routes`，即使存在也不讀。任何一筆不合格（缺欄位、型別不符、重複的 `station_ref`）時整個建立失敗，**不略過該筆**。加油站清單是必要的參數，沒有預設值；空清單表示這份快照沒有任何加油站，結果沒有 `fuel_station` 檢查點 | 契約 2 `station_ref`；G1 Q5「來源仍由 `station_ref` 指向加油站快照」；fail closed（H-4）：略過不合格的資料會使油量檢查以為沒有那座站，或用錯的位置 |
| FP-2 | **國道服務區的加油站不投影。** `on_freeway = true` 的加油站不建立任何檢查點，不論它離路線多近。依據：本產品的路線不含國道（7.11 第 5、6 項的採用條件），國道服務區的站只能從國道進出，對路線而言不是「沿線」；把它算進來是 fail-open。研究附錄已把「排除國道服務區站」列為沿線投影的一部分（`research.md` 第 329 行）。**資料集是否確實有可判定這個值的欄位：NOT VERIFIED**（研究附錄第 358 行稱有「國道高速公路」欄位，本 DA 沒有核對資料集），由 G-SRC 在取得資料時核對（TI-RTE-SRC-1） | 7.11 第 5、6 項；fail closed |
| FP-3 | **距路線多遠算沿線。** 對每一個 leg 分開判定：以 `routing.adoption.nearest_on_shape(lat, lon, leg 的點)` 取得加油站到 leg 折線的最近距離 d 與該最近點的沿線里程 s（點到線段；最近點有多個時取沿線最前面的）。**d ≤ 200 m**（含 200 m）時，這座站在這個 leg 上沿線 | 200 m 是本專案已接受的「一個公開地點算在路線上」的容許距離：途經點與公路的進入端到折線的偏移門檻（SPEC-001 5.4、7.11 第 8 項，2026-11-15 裁決）。兩者回答同一個問題（地點與折線的距離），使用同一個量（`nearest_on_shape`）與同一個門檻。較小的門檻只會少算加油站（油量檢查較保守）；較大的門檻會把需要繞路才到得了的站算成沿線（fail-open） |
| FP-4 | **投影到哪一個路段邊界。** 在該 leg 的邊界里程 b₀…b_k（SG-6，未取位）中取 |s − b_j| 最小的 j；兩個邊界一樣近時取較後面的（j 較大）。檢查點的 `after_seg_count` = 該 leg 第一個路段的 `seg_index` + j。所以 leg 的起點（j = 0）與終點（j = k）都可能是加油站檢查點的位置（契約 2 不變條件 3 的「起點同時是加油站」） | 與途經點的規則相同：7.11 第 9 項「在離它最近的路段邊界建立」（O-2 的裁決）。兩種位置的誤差都不超過半個路段；同距時取後者，使抵達這座站前的累計里程不被低估（油量較保守） |
| FP-5 | **每個 leg 每座站最多一個檢查點。** 同一座站在去程與回程都沿線時，各有一個 `fuel_station` 檢查點，`checkpoint_id` 不同、`station_ref` 相同（7.11 第 2 項、契約 2 不變條件 3、S21）。同一個 leg 中折線兩次經過同一座站附近時，只在 FP-3 的最近點建立一個（已知的限制：少算一次補油機會，方向是保守的） | 7.11 第 2 項：「加油站在兩個方向各自投影，各有一個檢查點」；回程不保證經過去程的每一個加油站（4.7） |
| FP-6 | **檢查點的欄位。** `kind = fuel_station`、`station_ref` = 輸入的 `station_ref`、`name` = 輸入的 `name`（可以是 `null`）。投影不決定是否營業、是否加油、剩餘油量；那些屬 G-SRC（4.7 FuelCheckpoint） | 契約 2；4.7 |
| FP-7 | **用語。** 200 m 與 FP-4 的對應方式是 MVP 的設定，沒有以真實資料驗證；文件與程式說明不得宣稱已驗證。已知限制：分隔島另一側或平行道路 200 m 內的站也會被算成沿線；國道服務區的判定依資料集的欄位 | root `CLAUDE.md` 用語規則；H-3 |

### 4.5 途經點的檢查點（RTE-2）

| ID | 決定 | 依據 |
| --- | --- | --- |
| WP-1 | **輸入。** 呼叫者依方向提供途經點清單：每一筆是 `name`（地標名稱，非空字串）、`lat`、`lon`。`one_way` 只有 `outbound`；`round_trip` 有 `outbound` 與 `return` 兩份，各依該方向送出請求的順序（回程是倒序），由呼叫者給，不由去程推導（與 CL-R1-5 相同）。只包含指定的途經點，不包含公路的進入端（`entry_ref_id`）。`target_gpx` 的路線沒有途經點，給任何途經點都是錯誤。方向的鍵與路線的 leg 不一致時是錯誤 | 7.11 第 2、9 項；CL-R1-5 |
| WP-2 | **一致性的再檢查。** 每一筆以 `nearest_on_shape` 對該方向的 leg 取 (d, s)：d > 200 m，或同一方向的 s 沒有依清單順序**嚴格**遞增時是錯誤（輸入與採用的路線不一致；SPEC-R1 已在採用時檢查過，這裡 fail closed，不略過、不重排） | 7.11 第 8 項；CL-R1-7 |
| WP-3 | **位置與名稱。** 每一筆依 FP-4 的同一規則對到該 leg 最近的路段邊界，建立一個 `kind = waypoint` 的檢查點，`name` = 地標名稱，`station_ref` = `null`。來回行程的去程與回程各一個 | 7.11 第 9 項（O-2 的裁決） |
| WP-4 | **不修正位置。** 依「最近的路段邊界」的字面，對到路線起點（`after_seg_count = 0`）或終點（`= n`）的途經點照樣建立；那個檢查點依契約 4 不能排休息，之後由 Planner 的整合依 4.1 處理（TI-RTE-PLN-2）。本 Spec 不改變 O-2 的規則 | 不以 Ticket 改變已裁決的規則 |

### 4.6 檢查點的順序與編號（RTE-2）

| ID | 決定 | 依據 |
| --- | --- | --- |
| CN-1 | **檢查點。** `start`（`after_seg_count = 0`）、`end`（`= n`）各一個；`round_trip` 另有一個 `turnaround`（`= n_out`，去程最後一段之後，S38）；加上 FP 與 WP 的檢查點。`start`、`end`、`turnaround` 的 `name` 與 `station_ref` 都是 `null` | 契約 2 不變條件 1、4；7.11 第 2 項 |
| CN-2 | **行經的順序**（7.11 第 9 項「依行經的順序編號」）：主要依 `after_seg_count` 遞增。同一個 `after_seg_count` 中依序為：`start`；去程 leg 的檢查點；`turnaround`；回程 leg 的檢查點；`end`。（去程的檢查點都在 0…n_out，回程的都在 n_out…n，所以只有在邊界 0、n_out、n 才需要這個次序。） | 騎士先離開起點、先經過去程的站再折返、最後抵達終點 |
| CN-3 | **同一個 leg、同一個邊界。** `fuel_station` 在 `waypoint` 之前（7.11 第 9 項「同一個位置有多個檢查點時加油站在前」，S81）；加油站之間依 FP-3 的沿線里程 s 遞增，相同時依 `station_ref` 的字串順序；途經點之間依輸入的順序 | 處置第 9.5 節的裁決；其餘是確定性的次序 |
| CN-4 | **編號。** 依 CN-2、CN-3 的順序由 01 起連續編號：`<route_id>-CP` 加編號，1～99 寫成兩位數、100～999 寫成三位數（`CP\d{2,3}`）。超過 999 個檢查點是錯誤。結果與加油站輸入清單的順序無關 | SPEC-001 §2 的 `checkpoint_id` |

### 4.7 `ridden_share_pct`（RTE-3；含 TI-E1-RTE-1 的裁決）

| ID | 決定 | 依據 |
| --- | --- | --- |
| RS-1 | **輸入。** 一個 `AdoptedRoute`；所用配速表表頭的 `trip_ids`（「只比對配速行程」：用來建立該配速表的行程）；呼叫者提供的 `trip_id` → 該行程裁切後的軌跡點（任何有 `lat`、`lon` 的點；不讀時間）。只使用 `trip_ids` 列出的行程的軌跡；其他鍵（例如保留行程）**永不使用**，所以保留行程與被排除的行程不參與比對。軌跡怎麼取得屬 G-ING（TI-RTE-ING-1） | 7.11 第 10 項；§9.2 |
| RS-2 | **`null`。** `trip_ids` 是空的（「沒有配速行程時為 `null`」）；或任何一個列出的行程沒有提供軌跡、或軌跡沒有任何點（「無法比對時為 `null`」，4.12）。不以部分的軌跡計算。`trip_ids` 有重複、軌跡或路線含非有限或超出範圍的座標時是錯誤（輸入損壞，不是無法比對） | 4.12、7.11 第 10 項；NFR4 |
| RS-3 | **取樣。** 每個 leg 分開：沿 leg 的折線在里程 0、100、200…、⌊L/100⌋×100 m 處各取一點（L 是該 leg 的 haversine 長度；在所在的線段上線性插值；含起點，終點只在剛好落在 100 m 的倍數時才算）。這與 Spike 的取樣、E1 AP-8 的取樣相同（「沿用路線目錄既有的取樣」） | 7.11 第 10 項；SPEC-RESOLUTION-001 §2.7 |
| RS-4 | **接近。** 取樣點到任何一個列出的行程的任何一個軌跡點的 haversine 距離 ≤ 50 m 時算接近；軌跡點不插值；不分方向 | 7.11 第 10 項：「取樣點 50 m 內有任何一趟配速行程修剪後的軌跡點」 |
| RS-5 | **片段。** 每個 leg 內，連續接近的取樣點組成片段；少於 3 點的片段不算。片段不跨 leg（去程最後兩點與回程最初兩點不合成一個片段）。n = 各 leg 計入的取樣點數總和；N = 各 leg 的取樣點數總和（「去程與回程分開比對再合計」） | 7.11 第 10 項 |
| RS-6 | **取整（TI-E1-RTE-1）。** n = 0 時 `ridden_share_pct` = 0；n > 0 時 = max(1, ⌊100 × n ÷ N⌋)，以整數運算計算（`max(1, 100 * n // N)`）。也就是**捨去小數，但有計入的取樣點時至少是 1**。值是 0～100 的整數 | 見本節下方的裁決說明 |
| RS-7 | **輸出。** `ridden_share_pct`（整數或 `None`），並附 n 與 N 兩個計數（不是位置資訊）。Plan Schema 4.12 的型別是 `float`，值是整數；序列化的寫法屬 G-CON（TI-RTE-CON-1）。結果只用來告知，不改變任何規則結果，也不分級（4.12） | 4.12 |
| RS-8 | **用語。** 這個數值只表示路線的幾何和配速行程的軌跡接近的比例；不保證實際走過同一條道路，也不代表騎士騎過的所有道路（修正 G）。100 m、50 m、3 點是 MVP 的設定，沒有以真實資料驗證 | 修正 G；H-3 |

**TI-E1-RTE-1 的裁決說明。** 7.11 第 10 項寫「乘以 100，取整數」，沒有寫取整的方式。需要同時成立的三件事：

- (a) SPEC-001 5.5／U-15 以 `ridden_share_pct` 等於 0 與大於 0 分支，`UI_CR01_DELTA.md` 把兩者標為「沒有接近的里程」與「有接近的里程」。等於 0 的句子寫「配速資料中沒有幾何和這條路線接近的行程」：只有在**沒有任何計入的取樣點**時才為真（片段少於 3 點的接近依定義不算接近，所以只有短暫交叉的路線也為真）。
- (b) S42「和配速行程同一條路的路線不低於 95%」：整數的比較應與真實比例的比較一致，`ridden_share_pct ≥ 95` 若且唯若 n ÷ N ≥ 0.95。
- (c) 100 只在全部取樣點都計入時出現（「約有 100% 的里程」不誇大）。

| 方案 | (a) 0 ⟺ n = 0 | (b) ≥ T ⟺ n/N ≥ T/100 | (c) 100 ⟺ n = N | 結論 |
| --- | --- | --- | --- | --- |
| 捨去小數（E1 的 CL-E1-15） | 否：0 < n/N < 1% 時是 0，等於 0 的句子為假 | 是 | 是 | 不採用 |
| 四捨五入（半數進位或偶數進位） | 否：0 < n/N < 0.5% 時是 0 | 否：94.5% 得 95 | 否：99.5% 得 100 | 不採用 |
| 無條件進位 | 是 | 否：94.01% 得 95 | 否：99.01% 得 100 | 不採用 |
| 依 n 是否為 0 分支、數值另外捨去 | 是 | 是 | 是 | 不採用：要改 5.5／U-15 已裁決的條件欄（「`ridden_share_pct` 等於 0」），而且 n > 0 時可能顯示「約有 0%」 |
| **捨去小數、有計入時至少 1（採用）** | **是** | **是（T ≥ 2 的每一個整數門檻）** | **是** | **採用** |

採用的規則只在 0 < n/N < 1% 時把值顯示為 1（高估不到 1 個百分點，5.5 的句子寫「約有」）；其餘情形與捨去小數相同。它不改 5.5／U-15 的任何文字與條件，不改 S42，也不改 7.11 第 10 項的算法，只寫定「取整數」的方式，所以是治理 §5.3 第 2 類的 clarification，不需要 acceptor。它**不依據**「E1 已採捨去」：CL-E1-15 只適用 E1 的 AP-8（分類對象是行程對行程、只用於描述分層、不公開），兩者的比對對象、用途與顯示都不同；本裁決不影響 E1，`E1-AP-v1` 不改版。

### 4.8 RI-1～RI-3（RTE-4）

| ID | 決定 | 依據 |
| --- | --- | --- |
| CS-1 | **比較。** 路線目錄的 `category_scheme` 與所用配速表表頭的 `category_scheme` 逐字元比較；不同就是 RI-1 的「不同」。`routes` 提供一個檢查函式，不同時拋出專用的例外（RI-1：不計算 ETA） | RI-1 |
| CS-2 | **重建（RI-2）。** 提供一個函式：輸入既有的路線目錄、配速表表頭、路線的幾何（`AdoptedRoute`，可以是 `None`）與建立路線目錄所需的其他輸入（與 `build_catalog` 相同：加油站、快照版本、途經點、名稱）。相同時原樣回傳既有的路線目錄（不重建）；不同而且幾何存在時，以配速表的 `category_scheme` 呼叫 `build_catalog` 重建，回傳新的路線目錄（`category_scheme` 等於配速表；`catalog_version` 隨之改變） | RI-2；切段不依賴門檻（SG-3），所以重建只改變類別與版本 |
| CS-3 | **無法重建（RI-3）。** 幾何是 `None`、幾何的 `route_id` 與路線目錄不同、或配速表的 `category_scheme` 不符合 SG-5 時，拋出專用的例外，不回傳任何路線目錄；不修改既有的路線目錄；**不以舊的類別搭配新的配速**。`route_source = trip` 的示範路線沒有可用的幾何，一律屬於這一種 | RI-3 |
| CS-4 | **與 `compute_eta` 的關係。** `pace.compute_eta` 不檢查兩者的 `category_scheme`（它的說明已寫明 RI 不在 #11）。`routes` 不匯入 `pace`（DD-RTE-1），所以 RI 的守門由 `routes` 提供，主程式在每一次計算 ETA 之前呼叫它；這個接線屬 G-PLN（TI-RTE-PLN-1）。本 Spec 以整合測試證明「守門通過 → `compute_eta` 成功」與「守門拒絕時沒有路線目錄可以交給 `compute_eta`」 | §9.2；CL-B1-5 |

### 4.9 既有 `routes` Spike 的處置（OC-1 §2.1 第 3 項）

| ID | 決定 |
| --- | --- |
| SP-1 | `routes/catalog.py` 的 `build_route` 是示範路線（`route_source = trip`，R01、R02 fixture）的 Spike，它的 `category_scheme` 是 `IngestParams` 的 Spike 版本，與 CL-B1-4 的配速表不相容。**不收編為產品的路線目錄建立程式，也不修改**；產品路線由 RTE-2 的 `build_catalog` 建立。`build_route` 的切段邏輯是 SG-3 的先例（RTE-1 AC(1) 以它交叉核對長度與邊界）。示範路線遇到 RI-1 時依 CS-3 回報錯誤 |
| SP-2 | `common_stretch`、`align_to_route` 是 M1 Spike 與技術檢查使用的工具，不屬於本 Spec 的產品路徑；不收編、不修改、不刪除（E2 是否使用由 G-E2 決定） |
| SP-3 | 既有測試 `tests/test_routes_pace_eta.py` 與 `routes/catalog.py` 都不修改。SPEC-R1 c131 已說明 `catalog.py` 的 CL-R1-12 三個鍵不是 `routes` 的收編，也不是 G-RTE 的基線；本 Spec 維持這個判定 |

### 4.10 FM-6 程式指紋、FG-6 與 FG-8（SPEC-E1 phase acceptance §11 的須知）

- **G-RTE 不修改 FM-6 範圍內的任何檔案**：`src/moto_copilot/contracts/__init__.py`、`schemas.py`、`validate.py`、`freeze_manifest.py`、`src/moto_copilot/ingest/` 與 `src/moto_copilot/pace/` 下的任何 `.py`、`experiments/e1_lite/` 下的任何檔案都在每張 Ticket 的禁止修改清單中（第 6.0 節）。因此 G-RTE **不影響 E1 的凍結時點**，也不需要重新凍結。Executor 若發現必須修改其中任何一個檔案，停止並 route 至 DA（不自行修改）。
- **FG-8**：新增的 `.py` 都在 `src/moto_copilot/routes/`，不在 FM-6 的三個程式目錄內，FG-8 不直接適用；檔名（`segmenting`、`checkpoints`、`coverage`、`rebuild`）仍符合 `[a-z_]+([0-9][a-z_]*)?`。新增的測試檔在 `tests/`。
- **FG-6**：G-RTE 不變更 `ingest_version`，不新增其他版本字串到 FM-6 的範圍。`catalog_version`（RC-3）不在凍結清單內。
- **SPEC-R1**：G-RTE 不修改 `src/moto_copilot/routing/`；只匯入 DD-RTE-1 列出的名稱。
- **之後的 SB-3**：若 SB-3 關閉時決定把鄉鎮對應存進路線目錄（7.13 第 8 項的前者），那會修改契約 2（`contracts/schemas.py`、`validate.py`），屬 FM-6 範圍，影響 E1 的凍結時點；承接的 derivation 必須寫明（第 5 節）。

## 5. BLOCKED 與未 ready 的部分

**不得放進任何 Ticket 的 work item**（OC-1 §5）：

| ID | Work item | 依據 | 缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| **W-RTE-TOWN** | 路段對應鄉鎮：每個路段的折線點落在哪些鄉鎮市區界線內（7.13 第 1 項）、跨鄉鎮（第 2 項）、對應失敗的門檻（第 3 項，數值待定）、對應結果的存放位置（第 8 項：路線目錄的衍生資料或規劃結果；前者要改契約 2）；`DESIGN.md` §5 目標路線第 4 項 | SB-3（未關閉）；SPEC-001 7.13 的狀態是「草案」 | (1) C3 的真實 API 驗證（SB-5，BLOCKED／NOT RUN）：鄉鎮與氣象署預報地點的對照；(2) 界線資料（內政部國土測繪中心）的版本與授權條款尚未查證，取得需要下載（網路）；(3) 對應失敗門檻的數值、存放位置的決定 | **acceptor**：氣象署授權碼（RB-3）、C3 的執行指示（US$3 已授權，RB-4）、界線資料的取得指示（網路請求）；之後 **DA** 依 C3 結果關閉 SB-3 並 derive。若存放在路線目錄，修改 `contracts/` 影響 E1 的凍結時點（第 4.10 節） |

**以合成資料無法核對、不在本 Spec 驗收內的事項**（不擋 Tickets）：

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| NV-RTE-1 | 加油站資料集（data.gov.tw dataset 6065）是否有經緯度與可判定 `on_freeway` 的欄位、`station_ref` 取哪個欄位 | **NOT VERIFIED**（本 DA 不連網；研究附錄的陳述沒有核對） | G-SRC 的 derivation（DA）；取得資料集需要 acceptor 的網路請求指示 |
| NV-RTE-2 | 真實路線（路線引擎的折線）與真實配速行程上的 FP-3 門檻、`ridden_share_pct`、曲率分類的表現 | **NOT VERIFIED**（需要 RB-7 授權與真實的路線請求，SPEC-R1 NV-1） | **acceptor**（RB-7、第一次真實路線請求的指示） |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** Orchestrator 為每張 Ticket 建立 Issue 時，內文＝本 record 第 6.0 節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-RTE v1，`docs/governance/records/decisions/derivation-spec-rte.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。Issue 的 AB 與 AC 取自該 Ticket 的表格。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何私人 GPX 或保留行程；不執行 `experiments/` 下任何腳本（原始碼可以閱讀作參考）；不讀 `.env`；不發出網路請求，測試也不發出；不以真實資料執行本 Ticket 的程式。**不得修改**：`src/moto_copilot/contracts/`、`src/moto_copilot/ingest/`、`src/moto_copilot/pace/`、`src/moto_copilot/routing/`、`src/moto_copilot/routes/catalog.py`、`experiments/`（含 `experiments/e1_lite/`）、既有的測試檔、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、其他 records。可以修改或新增的只有該 Ticket「範圍」列出的檔案、`src/moto_copilot/routes/__init__.py`（只增加匯出）、該 Ticket 的新測試檔與 worklog。必須修改其他檔案時，停止並 route 至 Design Authority。

**共通的充分證據要求。**
- E-1：`.venv/Scripts/python.exe -m pytest -q` 的完整輸出記在 worklog，全數通過；不新增 xfail／skip。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果（引用 SPEC-001 的 S 編號、RI 編號與本 record 的 ID 時照引）。
- E-3：測試資料全部是合成的（合成的座標、折線、軌跡、加油站與路線快照），worklog 寫明產生方式；diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應或真實的加油站資料。
- E-4：測試沒有網路請求（不使用路線引擎；需要路線時以合成的路線快照經 Snapshot Mode，或以合成的目標 GPX 位元組經 `get_route`；worklog 說明方式）。
- E-5：既有測試不修改；SPEC-B1、SPEC-R1、SPEC-E1 的既有測試（含 `tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`）與 `tests/test_routes_pace_eta.py` 保持通過。worklog 附 `git diff --stat <Ticket 的 BASE>..<結案 subject>`，證明上面「不得修改」的路徑沒有變更（FM-6 程式指紋範圍不受影響，本 record 第 4.10 節）。
- E-6：對標示的高風險類別，Executor 依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄；independent audit 依同一節的最低核對範圍。
- E-7：用語：程式說明、例外訊息與 worklog 不把 200 m、100 m、50 m、3 點、FP-4 的對應方式描述為已驗證；不把 `ridden_share_pct` 寫成騎過同一條路或騎過的全部道路；不把國道檢查寫成道路主管機關的驗證；不把保守估計稱為 P90 或任何百分位數；不宣稱個人配速比 Google Maps 或一般導航準；以合成資料得到的數字不描述為產品在真實路線上的表現。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 RTE-1 切段與分類（`routes/segmenting.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/routes/segmenting.py`（SPEC-RTE SG-1～SG-6、DD-RTE-1、DD-RTE-3）：(a) `category_scheme` 的解析（SG-5），回傳 (c1, c2)；(b) 依門檻分類（SG-4）；(c) 把一個 `AdoptedRoute` 的每個 leg 依 SG-2、SG-3 切段、依 SG-4 計算曲率與類別；(d) 回傳切段結果：契約 2 路線路段的紀錄（`route_id`、`seg_index`、`length_m`、`cum_length_m`、`seg_category`、`end_lat`、`end_lon`，SG-6），以及每個 leg 的方向、第一個 `seg_index`、段數、未取位的邊界里程 b₀…b_k 與該 leg 的點（供 RTE-2）；(e) 在 `routes/__init__.py` 匯出 |
| AC | (1) 切段：合成的單向 leg 上，在累計長度第一次 ≥ 1000 m 的點切開；最後不到 300 m 的部分併入前一段，≥ 300 m 時自成一段；整條不到 300 m 時是一段；同一組點以 `TrackPoint` 交給 Spike 的 `build_route`，得到的 `length_m` 與 `end_lat`／`end_lon` 逐段相同。(2) 來回：去程的 `seg_index` 是 0…n_out − 1、回程接續到 n − 1；沒有任何路段跨過折返點；去程最後的邊界里程等於去程 leg 的長度；以合成的目標 GPX 來回路線（`get_route` 的回傳，兩個 leg 共用折返點）與合成的路線快照來回路線各一例。(3) 分類：每一段的類別等於 `pace.classify(該段曲率, c1, c2)`（在測試中匯入 `pace` 比對）；曲率恰為 c1 時是 `C2`、恰為 c2 時是 `C3`。(4) 解析：`curv-tercile-80-250` → (80, 250)；`curv-spike0-80-250`、`curv-tercile-080-250`、`curv-tercile-250-80`、`curv-tercile-80`、全形數字、結尾有換行、不是字串時都是錯誤，沒有回傳任何結果。(5) 曲率為 `None` 的路段（例如不到 40 m 的 leg）、少於 2 點的 leg、總長度為 0 的 leg、非有限或超出範圍的座標、`route_source = trip` 或不明、leg 的數目或方向與 `trip_type` 不符：都是錯誤，沒有部分結果。(6) 取位依 SG-6：`length_m` > 0、`cum_length_m` 是取位後長度的累計、`end_lat`／`end_lon` 取小數六位；邊界里程未取位。(7) 例外訊息不含座標值（測試以一個含特定座標的錯誤輸入檢查訊息不含該數字字串）。(8) 以 AST 檢查：`segmenting.py` 不匯入 `moto_copilot.pace`、`experiments` 或任何 HTTP 模組，也沒有 `open`、檔案寫入或 `logging` 的呼叫 |
| 排除 | 檢查點、路線紀錄、`catalog_version`（RTE-2）；`ridden_share_pct`（RTE-3）；RI 守門（RTE-4）；路段對應鄉鎮（SB-3，W-RTE-TOWN）；修改 `ingest`、`pace`、`routing`、`contracts`、`routes/catalog.py` |
| 依賴 | 無（SPEC-R1、SPEC-B1 已 phase-accepted） |
| AB | AB-1、AB-4、AB-13 的部分 |
| 高風險類別 | **H-2**（處理可能從住家或出發錨點出發的路線幾何，輸出含路段終點座標，例外訊息不得帶出座標；判定 3.2 第 4 項的同類情形，無法確定時記為涉及）、**H-4**（無法分類時報錯而不給預設類別，屬配速與 ETA 輸入的缺漏處理；判定 3.4 第 3 項） |

### 6.2 RTE-2 檢查點與路線目錄（`routes/checkpoints.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/routes/checkpoints.py`（SPEC-RTE RC-1～RC-4、FP-1～FP-7、WP-1～WP-4、CN-1～CN-4、DD-RTE-2、DD-RTE-3）：(a) 加油站與途經點的輸入型別與檢查（FP-1、WP-1）；(b) 加油站投影（FP-2～FP-6）；(c) 途經點的檢查點（WP-2～WP-4）；(d) `start`、`end`、`turnaround`（CN-1）；(e) 順序與編號（CN-2～CN-4）；(f) 路線紀錄與 `catalog_version`（RC-1～RC-4）；(g) `build_catalog`：以 RTE-1 切段，組成路線、路線路段、檢查點，以 `validate_route_catalog` 自我核對後回傳（含 `station_snapshot_version`）；(h) 在 `routes/__init__.py` 匯出 |
| AC | (1) 單向與來回、`routing`（合成快照經 Snapshot Mode）與 `target_gpx`（合成位元組）各至少一例，`validate_route_catalog(...) == []`；路線紀錄依 RC-1、RC-2（`source_trip_id` 是 `null`；`target_gpx` 的 `name` 是 `目標路線 GPX`，呼叫者提供 `name` 時是錯誤；`routing` 沒有 `name` 或是空字串時是錯誤）。(2) S38 的路線目錄部分：來回路線恰有一個 `turnaround`，`after_seg_count` 等於去程的段數；單向路線沒有。(3) S21 的路線目錄部分：一座站在兩個 leg 上都在 200 m 內時，有兩個 `fuel_station` 檢查點，`station_ref` 相同、`checkpoint_id` 不同，一個在 0…n_out、一個在 n_out…n；只在去程 200 m 內的站只有一個。(4) 投影：距離 199.9 m 的站有檢查點、200.1 m 的沒有；`on_freeway = true` 的站在 0 m 也沒有；同一個 leg 兩次經過同一座站時只有一個檢查點，位置在最近點；FP-4 的邊界：靠近 b_j 的對到 b_j，恰在兩個邊界正中間時對到較後面的；leg 起點與終點附近的站對到 j = 0 與 j = k。(5) 編號：S81——同一個邊界的加油站與途經點，加油站的編號在前；在折返的邊界上，去程的檢查點在 `turnaround` 之前、回程的在之後；`start` 是 `CP01`、`end` 是最後一個；編號連續；第 100 個檢查點是 `CP100`；超過 999 個時是錯誤；把加油站輸入清單的順序打亂，結果完全相同。(6) 途經點：S41 的路線目錄部分——每個指定的途經點有一個 `waypoint` 檢查點，來回行程的去程與回程各一個，`name` 是地標名稱；偏移超過 200 m、同一方向的沿線里程沒有嚴格遞增、`target_gpx` 給了途經點、方向的鍵與 leg 不符：都是錯誤。(7) 加油站的輸入：重複的 `station_ref`、空的 `station_ref`、非有限或超出範圍的座標、`on_freeway` 不是布林、`name` 是空字串、缺欄位：都在回傳任何結果之前拋出錯誤（不略過該筆）；空清單時沒有 `fuel_station` 檢查點；沒有傳加油站清單時是錯誤。(8) `catalog_version`：符合 `^cat-[0-9a-f]{10}$`；同一組輸入兩次得到相同的值；`category_scheme`、`station_snapshot_version` 或任何一座沿線站不同時值不同；加油站清單的順序不影響它。(9) 例外訊息不含座標值；以 AST 檢查 `checkpoints.py` 不匯入 `moto_copilot.pace`、`experiments` 或 HTTP 模組，也沒有 `open`、檔案寫入或 `logging` 的呼叫 |
| 排除 | 加油站快照的取得與資料集欄位的對應（G-SRC，NV-RTE-1）；營業時間、`station_status`、油量、FuelPlan（G-SRC）；RouteSummary（G-PLN、G-CON）；RI 守門（RTE-4）；路段對應鄉鎮（SB-3）；修改契約的驗證程式 |
| 依賴 | RTE-1 |
| AB | AB-6、AB-1、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（處理路線幾何與途經點位置，輸出含座標；判定 3.2 第 4 項的同類情形，無法確定時記為涉及）、**H-3**（200 m 與邊界對應的啟發式設定不得描述為已驗證；判定 3.3 第 4 項）、**H-4**（加油站與油量工具的輸入：不合格的資料不略過、國道服務區的站不算沿線、不補造檢查點，判定 3.4 第 3 項；途經點檢查點是騎士指定休息的對應位置，判定 3.4 第 5 項） |

### 6.3 RTE-3 配速資料中的路線涵蓋比例（`routes/coverage.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/routes/coverage.py`（SPEC-RTE RS-1～RS-8、DD-RTE-1、DD-RTE-3）：輸入一個 `AdoptedRoute`、配速表的 `trip_ids` 與 `trip_id` → 裁切後軌跡點的對應，回傳 `ridden_share_pct`（整數或 `None`）與 n、N；在 `routes/__init__.py` 匯出 |
| AC | (1) S42：路線與一趟列出的配速行程軌跡相同時是 100；與軌跡平行相距 30 m 時是 100；路線有 96% 的長度沿著軌跡時 ≥ 95，且等於 RS-6 的值；完全不相交（相距 ≥ 200 m）時是 0；只在一個路口垂直相交時是 0；把路線反向後得到相同的值；只有一趟不在 `trip_ids` 中的行程（代表保留行程）騎過的路線是 0。(2) 取整（RS-6）：n = 0 → 0；n = 3、N = 1000 → 1；949／1000 → 94；950／1000 → 95；999／1000 → 99；1000／1000 → 100（可以直接測試取整的函式，另以至少一個幾何案例驗證 1 與 94 的情形）；worklog 的突變表至少包含「改成 `round(100 * n / N)`」「改成無條件進位」「拿掉至少 1」三種，都被測試抓到。(3) 片段：連續 2 個接近的取樣點不計入、3 個計入；去程最後 2 點與回程最初 2 點接近時計入 0 點。(4) 取樣：長 250 m 的 leg 有 3 個取樣點（0、100、200 m）；N 是各 leg 取樣點數的總和。(5) 接近：距離 49.9 m 接近、50.1 m 不接近（haversine）。(6) `null`：`trip_ids` 是空的；列出的行程沒有軌跡；列出的行程的軌跡沒有點——都是 `None`；`trip_ids` 重複、座標非有限或超出範圍是錯誤。(7) 只用幾何：沒有時間的點可以使用；以 AST 檢查 `coverage.py` 不匯入 `moto_copilot.pace`、`experiments` 或 HTTP 模組，也沒有 `open`、檔案寫入或 `logging` 的呼叫；輸出沒有座標欄位。(8) 模組說明寫明 RS-8 的用語限制 |
| 排除 | 配速行程裁切後軌跡的取得（G-ING）；RouteSummary 的組裝與涵蓋比例句子的選用（G-PLN、G-APP）；E1 的 AP-8（不修改 `experiments/e1_lite/`） |
| 依賴 | 無 |
| AB | AB-3、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（處理由私有軌跡導出的幾何，輸出不得帶出座標；判定 3.2 第 4 項，無法確定時記為涉及）、**H-3**（`ridden_share_pct` 的宣稱與 50 m／100 m／3 點的驗證狀態；判定 3.3 範圍中的修正 G 與第 4 項） |

### 6.4 RTE-4 RI-1～RI-3 與 G-RTE 的合成整合（`routes/rebuild.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/routes/rebuild.py`（SPEC-RTE CS-1～CS-4）：RI-1 的檢查函式與例外；RI-2 的重建函式；RI-3 的例外。新增 `tests/test_integration_rte.py`：G-RTE 的跨 Ticket 合成整合（SRTE-AC2）。在 `routes/__init__.py` 匯出 |
| AC | (1) RI-1：路線目錄與配速表表頭的 `category_scheme` 不同時，檢查函式拋出 RI-1 的例外。(2) RI-2：不同而且提供了 `route_id` 相同的幾何時，重建的路線目錄 `category_scheme` 等於配速表、每段類別等於以該門檻的 `pace.classify`，路段的數目、長度、終點與檢查點和原本相同，`catalog_version` 不同；之後 `pace.compute_eta` 成功，`validate_eta_output(...) == []`。(3) RI-3：幾何是 `None`、幾何的 `route_id` 不同、配速表的 `category_scheme` 不符合 SG-5——都拋出 RI-3 的例外，沒有回傳任何路線目錄，原本的路線目錄沒有被修改；以模擬資料集的 `route_source = trip` 路線（R01）與不同的 `category_scheme` 也得到 RI-3。(4) 相同時原樣回傳既有的路線目錄，沒有重建。(5) **整合測試**（`tests/test_integration_rte.py`）：(i) 以合成的來回路線快照存入暫存目錄的 `SnapshotStore`，經 `get_route` 的 Snapshot Mode 取得；(ii) 以合成的目標 GPX 位元組經 `get_route` 取得單向與來回各一條；(iii) 以合成的加油站（含兩個方向都經過的站、國道服務區的站、200 m 外的站）與途經點 `build_catalog`；(iv) 以合成的配速行程軌跡計算 `ridden_share_pct`；(v) 以合成的衍生路段表經 `pace.build_pace_table` 建立配速表，其 `category_scheme` 與路線目錄不同；(vi) 經 RI-2 重建後以 `pace.compute_eta` 計算，`breaks` 含一筆在 `waypoint` 檢查點、一筆在 `turnaround` 檢查點；`validate_route_catalog`、`validate_eta_output` 都是 `[]`。每一個環節都實際經過 RTE-1～RTE-3 的函式（不以手寫的中間結果取代）。(6) 測試全程沒有網路；只寫入 pytest 的暫存目錄。(7) 以 AST 檢查 `rebuild.py` 不匯入 `moto_copilot.pace`、`experiments` 或 HTTP 模組，也沒有 `open`、檔案寫入或 `logging` 的呼叫 |
| 排除 | 主程式在計算 ETA 前呼叫守門的接線（G-PLN，TI-RTE-PLN-1）；路線目錄的檔案格式與凍結（G-E2）；`route_source = trip` 示範路線的重建 |
| 依賴 | RTE-1、RTE-2、RTE-3 |
| AB | AB-4、AB-6、AB-1、AB-10、AB-13 的部分 |
| 高風險類別 | **H-4**（配速與 ETA 的缺漏與失敗處理：類別不一致時不計算、無法重建時報錯、不混用舊類別與新配速；判定 3.4 第 3 項）、**H-2**（以路線幾何重建，整合測試的 fixture 必須是可證明的合成資料；判定 3.2 第 4 項） |

建議的執行順序（並行度 1）：RTE-1 → RTE-2 → RTE-3 → RTE-4。RTE-3 沒有依賴，可以在 RTE-1 之前；依賴之外的先後只是建議。

## 7. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-1 | ①–⑧ 流程中「切段並產生沿線檢查點」的能力（`DESIGN.md` §3 路線解析的最後一步）。不含端到端的執行證據 |
| AB-3 | FR2／Scope Matrix 中「配速資料中的路線涵蓋比例（`ridden_share_pct`）」的計算（RS-\*）。不含固定告知句的選用與顯示（G-PLN、G-APP）、多檔上傳與涵蓋度摘要（G-ING） |
| AB-4 | 路線路段依配速表的門檻分類（SG-4、SG-5），以及 RI-1～RI-3（類別與配速表不一致時不計算、重建或報錯）。不含 ETA 本身（SPEC-B1） |
| AB-5 | **路段對應鄉鎮的部分分配給本 Spec，但它是 BLOCKED 的 work item（W-RTE-TOWN），不是 Ticket**；它完成之前，AB-5 不得記為 PASS。預報、暮光終與規則 3 的原因代碼不在本分配 |
| AB-6 | FR5 中「加油站與檢查點沿任意路線自動產生」：加油站投影到路段邊界、去程與回程各自投影、國道服務區的站不算沿線、折返點與途經點的檢查點、編號。不含加油站快照的取得、營業時間、依出發油量逐段檢查、封路情境（G-SRC、G-VAL） |
| AB-10 | NFR1：檢查點來自加油站快照（`station_ref`）與路線幾何，路線目錄以 `catalog_version` 追溯（RC-3、RC-4）。NFR2：`routes` 不寫檔、不送出請求、不寫 log，例外訊息不含座標；涵蓋比例只在本機以幾何比對，只用配速行程。NFR4：不合格的輸入報錯而不略過；無法比對時 `ridden_share_pct` 是 `null`；無法重建時報錯（RI-3）。NFR5：模擬加油站的標記不在本分配（G-SRC，TI-RTE-SRC-1） |
| AB-13 | 本 Spec 的 pytest 全數通過、Spec Integration Audit closure、Design Authority phase acceptance |

## 8. Spec 層級的驗收（Spec Integration Audit 的範圍）與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SRTE-AC1 | RTE-1～RTE-4 都依 orch-default §7 結案 | audit records 與 worklogs |
| SRTE-AC2 | 跨 Ticket 的整合：RTE-4 AC(5) 的整合測試在最終 subject 上通過，而且實際經過 `get_route` → RTE-1 → RTE-2 → RTE-3 → RTE-4 → `compute_eta` 的每一個環節 | 測試與 pytest 輸出 |
| SRTE-AC3 | Fail closed：任何不合格的輸入（路線、門檻字串、加油站、途經點、軌跡）都報錯而不產生部分的路線目錄；沒有任何程式路徑略過不合格的加油站或補上預設類別；類別不一致時沒有路線目錄可以交給 `compute_eta`；`ridden_share_pct` 只在 RS-2 的情形是 `null` | 測試與程式閱讀 |
| SRTE-AC4 | 一致性：路線路段的類別與 `pace.classify` 一致；投影與途經點的距離與 SPEC-R1 的 `nearest_on_shape` 是同一個量；`ridden_share_pct` 的取整符合 RS-6，與 5.5 的 0／大於 0 分支及 S42 一致 | 測試 |
| SRTE-AC5 | 隱私與範圍：`routes` 的新程式沒有檔案讀寫、網路與 log；例外訊息不含座標；第 6.0 節「不得修改」的路徑在整個 Spec 的 diff 中沒有變更（FM-6 程式指紋不受影響）；SPEC-B1、SPEC-R1、SPEC-E1 的測試全數通過 | diff、AST 測試與 pytest 輸出 |
| SRTE-AC6 | 用語：E-7 在全部新增檔案中成立 | diff |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

路段對應鄉鎮（W-RTE-TOWN，SB-3）；加油站資料集的欄位、取得與 `on_freeway` 的來源（NV-RTE-1）；營業時間、`station_status`、油量計算、FuelPlan、規則 2；模擬加油站的 simulated 標記；封路情境；RouteSummary 與 PlanResult 的組裝（含 `distance_m`、`leg_length_diff_pct`、`turnaround_checkpoint_id` 的填寫）與涵蓋比例句子的選用；路線請求的解析與途經點位置的來源；主程式在每一次 ETA 前呼叫 RI 守門的接線；路線目錄的檔案格式、保存與凍結（E2 Oracle）；配速行程裁切後軌跡的取得；真實路線與真實行程上的表現（NV-RTE-2）；`DESIGN.md`、`docs/spec/` 的文字同步。以合成資料得到的結果只證明程式的行為。

### 8.3 Implementation readiness

**Implementation-ready（GitHub Issue 建立後）。** 每張 Ticket 都有範圍、AC、排除、依賴、AB、高風險類別與證據要求，而且只需要合成資料。原本需要 Executor 猜測的設計——切段的規則與參數、類別的門檻來源與 `category_scheme` 的解析、取位、路線紀錄的 `name` 與 `catalog_version`、加油站的輸入欄位、沿線的距離門檻與距離的量法、國道服務區的站、投影到哪一個邊界與同距時的取捨、同一座站在兩個方向與同一方向兩次經過的處理、途經點的輸入與再檢查、檢查點的順序與編號、`ridden_share_pct` 的取樣、接近、片段、`null` 與取整、RI-1～RI-3 的守門與重建、Spike 的處置、模組位置與依賴——已由第 4 節固定。本 Spec 沒有把必要的選擇留給下游（治理 §3.4）。

**不是 implementation-ready、不得放進 Ticket 的 work item**：W-RTE-TOWN（第 5 節，required authority = acceptor 與之後的 DA）。

## 9. 需要 acceptor 或其他 authority 的事項；tracked items

### 9.1 需要的 authority

| # | 事項 | Authority | 理由 |
| --- | --- | --- | --- |
| A-1 | 建立 RTE-1～RTE-4 的 GitHub Issues | OC-1 §4.1、D-3 已授權 Agents | 建立前檢查重複；內文依第 6.0 節 |
| A-2 | W-RTE-TOWN 的前提：氣象署授權碼、C3 的執行指示、界線資料的取得指示 | **acceptor**（RB-3、RB-4、網路請求） | SB-3 依賴 C3；本 run 不連網 |
| A-3 | NV-RTE-1（加油站資料集欄位的核對）、NV-RTE-2（真實路線與行程上的表現） | **acceptor**（網路請求的指示；RB-7） | 不擋本 Spec 的 Tickets |
| A-4 | 第 4 節的 DA 決定（特別是 FP-2、FP-3、RS-6） | acceptor（只供知悉；不需要回覆即生效） | acceptor 若要改變，那是本 Spec 的修訂；若要改變 5.5／U-15 的條件或 S42，屬 acceptor 已裁決的內容 |

**本 record 沒有任何需要 acceptor 才能繼續的事項**：RTE-1～RTE-4 在 Issue 建立後即可執行。

### 9.2 Tracked items（owner 與承接者）

| ID | 事項 | Owner／承接者 |
| --- | --- | --- |
| TI-RTE-PLN-1 | 主程式：每一次 `compute_eta` 之前呼叫 RTE-4 的守門（CS-4）；把路線請求的途經點依方向交給 `build_catalog`（WP-1）；組成 `routing` 路線的 `name`（RC-2）；把 `ridden_share_pct` 填入 RouteSummary；RouteSummary 的 `distance_m`（取自快照的引擎里程）與路線目錄的 `total_length_m`（折線的 haversine 長度）是不同的量，由 G-PLN／G-CON 決定各自用在哪裡 | DA（G-PLN derivation） |
| TI-RTE-PLN-2 | WP-4：對到路線起點或終點的途經點不能排休息，騎士在那裡要求休息時的處理（4.1） | DA（G-PLN derivation） |
| TI-RTE-SRC-1 | G-SRC 提供 FP-1 的加油站欄位（含 `on_freeway`）與 `station_snapshot_version`，核對資料集（NV-RTE-1）；模擬的加油站與檢查點以來源證據標記 simulated（G1 Q5、NFR5） | DA（G-SRC derivation） |
| TI-RTE-ING-1 | G-ING 提供配速表 `trip_ids` 各行程的裁切後軌跡給 RTE-3（RS-1），不開啟保留行程與被排除行程的檔案 | DA（G-ING derivation） |
| TI-RTE-CON-1 | `ridden_share_pct` 在 Plan Schema 中的序列化（4.12 的型別是 `float`，值是整數） | DA（G-CON） |
| TI-RTE-E2-1 | E2 Oracle 讀凍結的路線目錄（`DESIGN.md` §6.3）：檔案格式、`catalog_version` 與凍結清單的關係 | DA（G-E2） |
| TI-RTE-DOC-1 | 文字同步（建議，不是本 Spec 的 AC）：SPEC-001 7.11 第 10 項與 4.12 寫入 RS-6 的取整；5.4 加入 FP-3 的 200 m 與 FP-2；`DESIGN.md` §5「目標路線」第 3 項寫入 FP-2～FP-5；§9.1 `routes` 列；§12 Limitations 寫入 FP-5、FP-7 的已知限制與「曲率分類在路線引擎折線上的表現沒有驗證」 | DA（G-DOC） |
| TI-RTE-TOWN-1 | W-RTE-TOWN 承接時寫明是否修改 `contracts/`（FM-6，第 4.10 節） | DA（SB-3 關閉後的 derivation） |

## 10. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 本 Spec 只寫定已裁決規則沒有寫、實作必須的操作定義（第 4 節每一項的依據欄），屬治理 §5.3 第 2 類。沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics。
- RS-6 寫定 7.11 第 10 項「取整數」的方式，不改 5.5／U-15 的文字與條件、不改 S42、不改算法；它使三者一致（第 4.7 節）。FP-2 是「沿線」在不含國道的路線上的讀法，方向是 fail closed，不新增 requirement 或 AC。FP-3、FP-4 沿用已裁決的 200 m 與「最近的路段邊界」。
- 沒有新增 Must、沒有引入 Should、沒有恢復已接受的 Scope Reduction，沒有修改 OC-1 的 acceptance boundary。
- 沒有契約變更：契約 2 v0.3 與 `CONTRACT_VERSION` 不變；SPEC-R1 的共用介面不變（第 3 節第 5 項）。
- 沒有豁免任何 audit；每張 Ticket 的高風險標示依高風險類別 record 第 4 節第 3 項作出。

**Boundary：在 OC-1 boundary 內**（第 3 節）。路段對應鄉鎮依 OC-1 §5 列為 BLOCKED（第 5 節），不是 boundary 的問題。

**Escalation：沒有。** E-DA/D1 不成立：
- FP-3 的距離門檻：候選（例如 100 m、200 m、500 m）的後果差別是「哪些邊緣的站被算進來」，現有證據可以裁決——本專案已裁決以 200 m 判定一個公開地點是否在折線上（7.11 第 8 項），並且較小的值是 fail-closed 的方向。
- FP-4 的邊界：最近邊界、下一個邊界、上一個邊界的誤差都不超過一個路段（最近邊界不超過半段），後果不實質不同；O-2 對途經點已裁決「最近的路段邊界」。
- RS-6：第 4.7 節的表顯示在三項已裁決的約束下只有一個候選全部成立，證據可以裁決。
E-DA/D2 不成立：本 DA 先前沒有就 G-RTE 作過決定被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議。

## 11. 受影響的 work items 與 evidence

- **新 Tickets RTE-1～RTE-4**：Issues 待建立（A-1）。
- **SPEC-B1、SPEC-R1、SPEC-E1**：不修改其程式與測試；G-RTE 只呼叫其既有函式（`ingest` 的曲率與距離、`routing` 的 `get_route`、`nearest_on_shape`、`sha256_hex`；測試中使用 `pace.classify`、`build_pace_table`、`compute_eta`）。FM-6 的程式指紋不受影響，E1 的凍結時點不變（第 4.10 節）。
- **TI-E1-RTE-1**：由第 4.7 節 RS-6 處置（owner：本 DA）。CL-E1-15 與 `E1-AP-v1` 不受影響。
- **`routes/catalog.py` 的 Spike**：依第 4.9 節處置，不修改。
- **G-SRC、G-PLN、G-ING、G-CON、G-E2、G-DOC**：承接第 9.2 節的 tracked items；G-SRC 的加油站介面以 FP-1 為準。
- **SB-3**：W-RTE-TOWN 在 SB-3 關閉後另行 derive（TI-RTE-TOWN-1）。
- **OC-1 的分配核對**：本 Spec 加入後，AB-6 的路線目錄部分、AB-3 的涵蓋比例部分、AB-4 的 RI 部分有了分配；AB-5 的鄉鎮對應部分分配給本 Spec 的 BLOCKED work item。之後同一 OC-1 最後一份未結 Spec 的 SIA 依 `decision-20261118-spec-r1-phase-acceptance.md` §10.1 第 3 點重新作全部分配的核對。

## 12. 執行紀錄

讀過：Bindings m3 全文；`.claude/agents/gov-design-authority.md`（派工內容所附）；治理 §1.2、§3.4、§3.6、§5.3；OC-1 全文；first-run derivation 全文；`derivation-spec-e1.md` 全文；`derivation-spec-r1.md` 全文；`derivation-spec-b1.md` 中 CL-B1-4、CL-B1-5 與 RI 相關行；SPEC-R1 phase acceptance 中 G-RTE、TI 與 SIA-R1-G\* 相關行；SPEC-E1 phase acceptance 中 G-RTE、FM-6、FG-6、FG-8 相關行；`decision-20261119-issue21-qda.md` §1.1～§1.5；高風險類別 record 第 3～5 節；run record 第 1 節、第 2 節與事件 40、41、70、71；`DESIGN.md` §2.1、§2.3（相關列）、§5 全部、§9.1、§9.2；SPEC-001 的狀態欄、§1、§2、§3、4.7、4.12～4.14、5.4、5.5、7.10～7.13、第 9 節的 S 表與 RI、第 10 節的 SD 表；SPEC-RESOLUTION-001 中 §2.7 相關行；`docs/ui/UI_CR01_DELTA.md` 與 `ui0_decision_table.md` 中涵蓋比例與加油站相關行；`docs/grill/g1-grill-input.md` 中加油站相關行；`docs/cr/CR-01-appendix/research.md` 第 350～362 行與其他加油站相關行；`src/moto_copilot/routes/` 全部、`routing/__init__.py`、`routing/source.py` 第 1～194、272～296 行、`routing/adoption.py` 第 316～378 行、`routing/canonical.py`、`ingest/__init__.py`、`ingest/segments.py` 中 `IngestParams`、`trim_ends`、`moving_path`、曲率與 `build_rows` 的切段、`ingest/geometry.py` 檔首、`pace/__init__.py`、`pace/table.py` 中分類、`category_scheme`、`compute_eta`、`contracts/schemas.py`、`contracts/validate.py` 的 `validate_route_catalog`；`experiments/e1_lite/geometry.py` 的檔首、取樣與重疊比例（只讀原始碼）；`tests/test_routes_pace_eta.py` 檔首、`tests/test_rule3.py` 的匯入限制段；`docs/conventions/git-commit-rules.md`。

執行：`git rev-parse HEAD`（`e5a7559`，工作目錄乾淨）；`git log 873e37a..e5a7559 -- DESIGN.md docs/spec docs/cr docs/ui`（空）；`.venv/Scripts/python.exe -m pytest -q`：**3743 passed**（`e5a7559`）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本，沒有讀保留行程；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試、`DESIGN.md`、`docs/spec/`、`docs/ui/` 或既有 records；沒有派工任何 subagent。

Decision: SPEC-RTE v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義；RTE-1～RTE-4 implementation-ready（Issue 建立後）；加油站投影：國道服務區的站不投影、每個 leg 分開、距折線 ≤ 200 m 算沿線、投影到最近的路段邊界（同距取後者）；`ridden_share_pct`（TI-E1-RTE-1）：捨去小數、有計入的取樣點時至少 1；路段對應鄉鎮 BLOCKED（SB-3，acceptor 與之後的 DA）；不修改 FM-6 範圍的檔案；沒有 escalation。

## 13. Clarifications（2026-11-19）

以下是 SPEC-RTE v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 #26（RTE-3）R1 `audit/issue-26-c1-r1.md` 的 blocking finding R1-26-01 寫定；完整的裁決、依據與各 Ticket 的具體要求（R-26-1～R-26-3、R-25-1、R-27-1）在 `docs/governance/records/decisions/decision-20261119-issue26-qda.md`。上文的既有文字沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-RTE-1 | DD-RTE-3、RS-1、RS-2、FP-1、WP-1、CS-2；RTE-2、RTE-3、RTE-4 | **呼叫者物件拋出的例外。** (1) 維持 RS-1 的泛用點介面（任何有 `lat`、`lon` 的物件），不限制型別；DD-RTE-3 的保證不降低。(2) DD-RTE-3 涵蓋讀取或檢查呼叫者提供的物件時，由該物件的協定拋出的任何 `Exception`（屬性讀取、`Mapping` 的查鍵與 `in`、序列的迭代與長度、數值的轉換與比較、鍵的雜湊與相等）：一律轉為該模組的專用錯誤（固定原因，不含值），向外的錯誤 `__cause__` 與 `__context__` 都是 `None`；不攔截不屬於 `Exception` 的 `BaseException`。(3) 列出的行程的軌跡或點讀取失敗是錯誤，不是 `null`，也不略過。(4) 適用 RTE-3 的 `trip_ids`、`tracks` 與軌跡點，RTE-2 的加油站與途經點輸入，RTE-4 的配速表表頭；`AdoptedRoute`（SG-1：`get_route` 的回傳值）不在本列內，#24（RTE-1）的結案不受影響 |

Q-DA-26-1（S42／§6.3 AC(1) 的反向不變與「相同時是 100」對一般幾何是否為全域要求，以及與 RS-3～RS-5 的衝突如何處理）由本 DA 依 E-DA/D2 提請以 escalated mapping 裁決，本節沒有寫定；在 escalated DA 的 decision record 存在之前，RS-3～RS-5 與 §6.3 AC(1) 的既有文字不改，它們在一般幾何上對反向不變與「相同時 100」的適用視為未定。

**Clarifications（2026-11-19，續）。** 由 Design Authority（E-DA 的 escalated mapping，trigger `E-DA/D2`）依 Q-DA-26-1 寫定；完整的裁決、依據、探測與各 Ticket 的具體要求（R-26-4～R-26-7、R-27-2）在 `docs/governance/records/decisions/decision-20261119-issue26-qda-escalated.md`。治理 §5.3 第 2 類，不改變 accepted 語義。上一段所說的「視為未定」自本段起由 CL-RTE-2 寫定。RS-1～RS-8 與 §6.3 AC(1) 的既有文字沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-RTE-2 | RS-3～RS-5、RS-8、§6.3 AC(1)、§6.4 AC(5)、SRTE-AC4、SRTE-AC6；RTE-3、RTE-4；SPEC-001 S42 | **S42 與 AC(1) 的適用條件。** (1) **性質。** S42 的五句（SPEC-001 第 9 節：「實作時必須有的測試」）與 AC(1) 的各句是有適用條件的驗收案例，不是對所有路線與軌跡的全域保證；每一句仍然必須有測試，門檻（100、≥ 95、0、相同）不變，條件在測試中核對。(2) **算法不改。** RS-1～RS-8 原樣：不改取樣的起點或相位，不對軌跡插值，不加入長度、點距或相位的檢查；RS-6 不重開。(3) **U-1（對所有輸入成立）。** 結果只由路線與列出的行程的軌跡點的集合決定：把列出行程的軌跡點順序反過來或打亂、改變 `trip_ids` 的順序，`RouteCoverage` 完全相同。這是「不分方向」的內容：接近的判定不使用行進方向、點的先後或時間。(4) **條件。** 「接近的位置」指路線上 50 m 內有列出的軌跡點的位置。Z：每個 leg 都沒有接近的位置。X：每個 leg 內接近的位置至多只構成一段連續的範圍，長度不到 200 m。D：leg 上每一個位置都是接近的位置（充分的情形：軌跡點在路線上、沿路線的點距不超過 100 m、兩端各有一個軌跡點在 leg 端點的 50 m 內）。L：leg 至少有 3 個取樣點（長度 200 m 以上）。P：每個 leg 正向的取樣點 p₀…p_K 與把該 leg 反轉後的取樣點 q₀…q_K′ 滿足 K′ = K，而且每一個 p_k 與 q_{K−k} 的接近狀態相同（反向使取樣位置沿路線平移「長度除以 100 m 的餘數」；P 表示這個平移沒有改變任何取樣點的接近狀態）。(5) **各句的讀法。** 「相同時是 100」「平行相距 30 m 時是 100」：每個 leg 都滿足 D 與 L 時是 100，正向與反向都是；路線與軌跡的點完全相同本身不足以得到 100。「完全不相交時是 0」：Z。「只在一個路口垂直相交時是 0」：X。「把路線反向後得到相同的值」：P 成立時 n、N 與值都相同（Z、X、D 與 L 的案例本來就與方向無關）。「96% 的長度沿著軌跡」是案例，值依該案例的 (n, N) 與 RS-6。「只有不在 `trip_ids` 中的行程騎過的路線是 0」：未列出的行程的軌跡永不使用（RS-1，對所有輸入成立），列出的行程符合 Z 時是 0。(6) **條件之外**的值依 RS-3～RS-5 的實際取樣，是算法的已知限制，不是實作缺陷：反向可以得到不同的值（一段 200 m 以上、不到 300 m 的接近範圍可能只在一個方向計入）；軌跡點稀疏或有紀錄缺口時，同一條路可以遠低於 95，甚至是 0；不到 200 m 的 leg 不會被計入；斜交的道路可以被計入。距離恰為 50 m、長度恰為 100 m 的倍數這類浮點邊界不在上述陳述之內。(7) **用語（H-3）。** 不得把「反向後數值相同」「同一條路就是 100 或不低於 95」寫成 `ridden_share_pct` 的一般性質或保證；(6) 的限制寫在 `coverage.py` 的模組說明，並以測試固定。SRTE-AC4 的「與 S42 一致」與 SRTE-AC6 依本列讀；RTE-4 AC(5) 中 `ridden_share_pct` 的斷言依本列（R-27-2）。(8) **範圍。** 只適用 `ridden_share_pct`，不定義、不約束 E1 的 AP-8；5.5／U-15 的句子與條件不改；7.11 第 10 項的算法不改（acceptor 若要改變算法，選項列在該 record 第 9 節 A-5，只供知悉） |
| CL-RTE-3 | CL-RTE-1 第 2、3 項、RS-2、FP-1、WP-1、CS-3；RTE-2、RTE-3、RTE-4 | **呼叫者協定內部已處理的例外**（依 Q-DA-26-3 寫定，`docs/governance/records/decisions/decision-20261119-issue26-qda3.md`）。(1) `routes` 只對呼叫者協定向它呈現的結果與例外負責；呼叫者實作內部捕捉而沒有拋出的例外（例如 `collections.abc.Mapping.__contains__` 把 `__getitem__` 的 `KeyError` 轉為 False）不要求觀察，不構成違反 CL-RTE-1。(2) RTE-3：每個列出的行程，`trip_id in tracks` 為 False 即 RS-2 的「沒有提供軌跡」（`null`）；為 True 時讀 `tracks[trip_id]`，該讀取拋出的任何 `Exception`（含 `KeyError` 及兼具 `CoverageError` 的子類別）是錯誤，不回退成 `null`；求 `in` 本身拋出的例外是錯誤。不加 `KeyError` 的排除，不以例外的型別判定來源，不要求繞過 `in`。(3) RTE-2、RTE-4：公開協定回報欄位或鍵不存在時依 FP-1、WP-1、CS-3 是錯誤，不是 `null`；讀取時拋出的例外依 CL-RTE-1 轉換。(4) 不得宣稱能偵測呼叫者協定內部吞掉的失敗 |
| CL-RTE-4 | CL-RTE-1 第 2 項、DD-RTE-3、RS-2、CS-1、CS-3、FP-1、WP-1；RTE-2、RTE-3、RTE-4 | **「固定原因」的範圍**（依 Q-DA-26-4 寫定，`docs/governance/records/decisions/decision-20261120-issue26-qda4.md`）。(1) 固定原因是本模組自己的原因常數與固定說明，不取自呼叫者的例外，也不隨其任何性質（型別、訊息、`args`、屬性、`reason`、chain）改變；可以依本模組自己對輸入的觀察而不同。CL-RTE-1 不規定哪一種失敗對應哪一個代碼；reason 代碼是診斷標籤，不是契約的分支條件。(2) RTE-3 在 getter 失敗後依讀取之後的靜態結構判為沒有該屬性、由本模組的驗證報 `invalid_point`，合乎 CL-RTE-1。(3) `coverage.py` 模組說明中「the point does define」讀作讀取失敗之後以靜態查找在點或其類別上找得到、或類別有動態屬性 hook；不要求改寫。(4) SPEC-RTE 明文區分的結果仍是契約：錯誤與 `null`（RS-2）、RI-1 與 RI-3 的例外（CS-1、CS-3）、建立失敗時不回傳部分結果；RTE-4 讀配速表表頭或路線目錄時的呼叫者例外，結果是不回傳路線目錄的失敗，不得當成相同或進入重建 |
| CL-RTE-5 | RC-3、RC-4、§6.2 AC(8)；RTE-2、RTE-4；TI-RTE-SRC-1、TI-RTE-E2-1 | **`catalog_version` 與加油站的差異；`builder` 的值**（依 Q-DA-25-01 寫定，`docs/governance/records/decisions/decision-20261120-issue25-qda.md`）。(1) AC(8) 的「任何一座沿線站不同」指使 RC-3 範圍內的路線目錄紀錄不同的差異：某座站在某個 leg 上是否建立 `fuel_station` 檢查點、它的 `after_seg_count`、`station_ref`、`name`，及因此改變的順序與編號；加上 `category_scheme` 與 `station_snapshot_version`。站的原始輸入（座標、`on_freeway`）沒有使任何紀錄不同時，`catalog_version` 不變；這是 RC-3「以內容決定版本」的設計。(2) RC-3 的雜湊範圍不改。(3) 站資料以 `station_ref` 與 `station_snapshot_version` 追溯；快照內容不同時 `station_snapshot_version` 必須不同，是 G-SRC 的要求（TI-RTE-SRC-1），`routes` 不檢查，不是 RTE-2／RTE-4 的 AC。(4) `builder` 維持 `"rte-1"`（識別 SPEC-RTE v1 的路線目錄建立規則，不是 Ticket 名稱）；只有 SPEC-RTE 的修訂使同一組輸入產生不同的紀錄、或使相同的紀錄代表不同的意思時，才由 DA 以 decision record 更換並寫明對已產生或已凍結的路線目錄與 ETA 表頭的影響；Executor 與 Reviewer 不得自行更改 |
