# Derivation record — SPEC-WX：路段對應鄉鎮、逐段天氣與規則 3 的產品判定（W-RTE-TOWN、W-CON-WX、W-VAL-R3）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-wx`（v1，2026-11-28） |
| Spec | **SPEC-WX v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets WX-1～WX-5＋第 7 節的 Lightweight 項目＋第 9 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 161（「derive the remaining stage-2 critical-path work items now」：W-RTE-TOWN、W-CON-WX、W-VAL-R3） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，blob SHA-256 `f5119e48…c302416`）；`docs/requirement`、`docs/spec`、`docs/cr` 自 `873e37a` 起沒有變更 |
| 程式基線 | HEAD `92d5415`：其上有 SPEC-E2 的 phase acceptance 與第一階段紀錄（`7519dff`，`decision-20261128-spec-e2-phase-acceptance.md`）、SRC-7 的實作 `6420b13` 與 CL-SRC-13、CL-SRC-14、SRC-4 的實作 `626c407`（`sources/forecast.py`：`STATUSES = ("OK", "FORECAST_UNAVAILABLE", "OUT_OF_COVERAGE", "AREA_UNMAPPED")`、`LEVELS = ("county", "township")`、快照格式 `moto-forecast-snapshot/1`）。SRC-7、SRC-4 的 audit 都還沒有進行；本 record 依 SPEC-SRC v2 寫定的介面（`derivation-spec-src.md` §12.3）引用它們，實作的細節以 audit 結案的版本為準 |
| Lane | **Formal**（WX-1～WX-5；第 3 節）；W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT 是 **Lightweight**（第 7 節） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義（SPEC-001 7.13 標為「待定」的兩項由本 record 寫定，第 5 節 DD-WX-2、DD-WX-7）；**不修改 FM-6 的 16 個檔、契約 2（路線目錄）、兩個 `prompts.py` 與第一階段凍結的設定**；遵守 DD-SRC-5（規則 3 不用縣市層級的預報）。五張 Ticket 只用合成資料就能完成程式；真實的界線檔與預報只在 Lightweight 項目與 W-E2-DATA 中使用。**12/9 的第二階段沒有任何餘裕**（第 10 節），本 DA 判斷延後的可能性高，提出條件式的問題 Q-WX-1（建議 A）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 AB-5（FR4：依抵達時間查氣象署預報；規則 3 的範圍依 2026-11-15 定案）、AB-7（FR6：規則 1–5 三值判定；`validator` 不匯入 `planner` 或 LLM client）、AB-10（NFR1、NFR2、NFR4、NFR5）、AB-11（E2 的程式；A3 需要規則 3 的產品提供者）、AB-13。
- `DESIGN.md` §4.2（規則 3：範圍、FAIL 優先、UNKNOWN 不補值；P-4：路段在本機對應到國土測繪中心的鄉鎮市區界線，座標不送到外部服務）。
- SPEC-001 4.8（WeatherSegment）、5.2（規則 3 的原因代碼與固定順序）、5.3（人工確認指引）、5.5（固定文字）、6（Evidence；`EV-AREA` 草案）、7.13（路段對應鄉鎮與預報時段，草案）。
- acceptor 的決定：D-9（W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的天氣工具可以在 12/5 之後、第二階段之前完成）；D-19（委任：標有建議選項的問題由 Orchestrator 採用建議選項並記錄，保留項目除外）；D-20（S2-1 (A)：界線檔由 Agent 下載一次，原檔在 `../src-boundary-raw/`，不進 git）。

## 2. Spec 的內容（引用）

- SPEC-001 7.13 第 1～7 項（第 3 項的門檻與第 8 項的存放位置由本 record 寫定）。
- SPEC-SRC v2：DD-SRC-5（只用 `level = township`）、DD-SRC-6（3 小時優先、之後接 12 小時；只讀降雨機率）、SRC-4 的 `parse_forecast`、`merge`、`pop_for(snapshot, geocodes, window_start, window_end) -> PopResult(pop_max, status, periods)` 與快照的序列化；§12.6 的條件式問題 S2-2。
- SPEC-PLN TL-4（`Rule3Input`、`Rule3Context`，必填、沒有預設）；SPEC-CON SC-3（`weather` 暫時只接受空清單，「由承接的 derivation 改版」）；SPEC-VAL 的 `make_rule_result` 與 TX-REASON（規則 3 的模板屬 W-VAL-R3）。
- SPEC-RTE：SG-1～SG-6（路段由 `segment_route` 依 `IngestParams()` 切成約 1 km；`SegmentedLeg` 保留每段的點與邊界索引）；契約 2 的路段只有 `end_lat`、`end_lon`。
- SPEC-E2 v1：GR-4（T7 保留）、BK-5（`weather` 保留為 `null`）、RN-6（沒有產品提供者時拒絕 `real`）、TI-E2-T7、TI-E2-R3、CL-E2-16 (1)～(4)、第一階段紀錄（`decision-20261128-spec-e2-phase-acceptance.md` 第 4、5 節）。

## 3. Lane determination

**Formal。** 五個 execution units 有依賴（WX-1 → WX-2、WX-4；WX-3 → WX-4 → WX-5）；建立新的設計基線（WeatherSegment 的產品形式、鄉鎮快照的格式、規則 3 的產品判定）；修改已接受的介面（SC-3、TL-4 的附加欄位）。合併成一張 Ticket 會使單一 audit 同時涵蓋幾何、資料轉換、Schema、規則判定與 E2 接線，違反 Bindings 第 4 節「一個 execution unit 能完成」的條件。下載與離線轉換是 Lightweight：契約清楚、一次完成、不修改程式。

## 4. Boundary determination

1. **在 OC-1 boundary 內。** 規則 3 的產品判定、逐段天氣與路段對應鄉鎮都是 AB-5、AB-7 的既有內容；D-9 允許它們在 12/5 之後完成。不新增 Must、不恢復 Scope Reduction。
2. **不改變 accepted 語義。** SPEC-001 7.13 是草案，第 3 項（門檻「待定」）與第 8 項（存放位置「還沒有定」）明文留給之後的決定；本 record 寫定它們（DD-WX-2、DD-WX-7）。第 8 項的「記在路線目錄的衍生資料」要改契約 2（SB-3），本 record **不選它**，所以契約 2 不變。SC-3 原文就是「由承接的 derivation 改版」。
3. **DD-SRC-5 照用。** 規則 3 與逐段天氣只接受 `level = township` 的快照；`county` 的快照在 WX-4 被拒絕（fail closed）。只有在 S2-2 被提出並採用 (A) 之後，才由 DA 以 clarification 開放 `county`（第 5 節 DD-WX-9）；S2-2 (A) 是 accepted 語義（P-4）的改變，屬 acceptor（D-19 委任時由 Orchestrator 記錄）。
4. **第一階段凍結。** 本 Spec 修改的 EF-6 檔都是 D-9 項目（第一階段紀錄 R-S2 (b)）：WX-1 `routes/towns.py`（新）、WX-2 `routes/boundary_import.py`（新）、WX-3 `plan/schema.py`、`plan/tables.py`、`plan/validate.py`、`plan/texts.py`、`planner/types.py`、`planner/evaluate.py`、`planner/run.py`、`validator/results.py`（一句說明）、WX-4 `planner/weather.py`（新）、`planner/rule3_provider.py`（新）、WX-5 `experiments/e2/tools.py`、`bank.py`、`runner.py`、`run_e2.py`。**不修改** `experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`（R-S1）與 FM-6 的 16 個檔（R-S3）。
5. **與 SPEC-E2 的關係。** TI-E2-T7、TI-E2-R3 寫「由 DA 發布 SPEC-E2 的新版本」。本 record 把它們放在 WX-5：**SPEC-E2 v2＝SPEC-E2 v1＋本 record 第 6.5 節（WX-5）**；WX-5 與 SPEC-E2 v1 的整合由 SPEC-WX 的 SIA 核對（第 9 節 SWX-AC5），不另開 SPEC-E2 的 SIA cycle。TI-E2-T8（知識庫）不在本 Spec。
6. **隱私（H-2）。** 路線可能從住家附近出發：對應的輸入有座標，但輸出、錯誤訊息、`repr`、log、Evidence、送給語言模型的內容都只有鄉鎮代號或完全沒有地點（DD-WX-8）。界線檔與預報是公開資料。
7. **能確立 boundary**，不需要 acceptor 先行決定；acceptor 的事項只有條件式的 Q-WX-1（時程）與既有的 S2-2。

## 5. DA 決定（SPEC-WX 的一部分）

| ID | 決定 |
| --- | --- |
| DD-WX-1 | **測試點（7.13 第 1 項）。** 路段的折線點取自 `routes.segment_route` 的 `SegmentedLeg`：每一條 leg 的第 j 段（`seg_index = first_seg_index + j`）是該 leg 的 `points[boundary_point_indices[j]]` 到 `points[boundary_point_indices[j+1]]`（含兩端；相鄰兩段共用邊界點）。相鄰兩點距離超過 `DENSIFY_M = 100` m 時，在兩點之間以經緯度的線性內插補點，使相鄰測試點的距離不超過 100 m。補點只用於對應，不改變路段（SG-2 不受影響）。理由：Valhalla 的折線在直路上點距可能數百公尺，只用頂點會漏掉只在兩點之間穿過的鄉鎮，而漏掉鄉鎮只會使 `pop_pct` 偏低（可能把應該 FAIL 的判成 PASS）；補點只會增加鄉鎮或對應失敗，兩者都是保守的方向 |
| DD-WX-2 | **點的對應與門檻（7.13 第 3 項的「待定」）。** (a) 點在某鄉鎮的任一多邊形內（even-odd，外環與內環一起計算），或與該鄉鎮的邊界距離不超過 `ON_EDGE_M = 1.0` m，就屬於該鄉鎮；同時屬於多個鄉鎮時全部採用（邊界上的點兩邊都算，FAIL 優先的保守方向）。(b) 不屬於任何鄉鎮時，取邊界距離最近的鄉鎮，距離不超過 `NEAREST_M = 200` m 才採用（同距離時全部採用）；超過就是這個點**對應失敗**。(c) 距離以該點為中心的等距圓柱投影（公尺）計算。200 m 與 `ALONG_ROUTE_M`、`OFFSET_LIMIT_M` 同值，是本專題自訂的值，**沒有驗證過** |
| DD-WX-3 | **路段的鄉鎮（7.13 第 2、3 項）。** 路段的鄉鎮＝其測試點的鄉鎮的聯集（依代號排序、不重複）；`unmapped_points` 是對應失敗的點數。全部失敗：路段沒有鄉鎮（`AREA_UNMAPPED`）；部分失敗：`partially_unmapped`，規則見 DD-WX-5 |
| DD-WX-4 | **抵達時段（7.13 第 4 項，SPEC-001 4.8）。** `arrival_typ`、`arrival_safe` 是 ETA 輸出該路段那一列的 `eta_typ`、`eta_safe`（契約 4：抵達路段終點的時間），抵達時段是 [`arrival_typ`, `arrival_safe`]。ETA 的 `status = unknown` 時兩者都是 `null`，每個路段的降雨機率都是 `null`，原因 `ETA_UNKNOWN`。與「進入路段的時間」只差一個約 1 km 路段的行駛時間，遠小於預報時段（3 或 12 小時） |
| DD-WX-5 | **路段的降雨機率（7.13 第 2～5 項）。** 依序：(1) ETA unknown → `null`（`ETA_UNKNOWN`）。(2) 路段沒有鄉鎮 → `null`（`AREA_UNMAPPED`）。(3) `pop_for(snapshot, 路段的鄉鎮代號, arrival_typ, arrival_safe)`。(4) `pop_max` ≥ 70 → `pop_pct = pop_max`、`HIGH_ALERT`，不論其餘部分有沒有涵蓋或對應失敗（FAIL 優先，SD-11）。(5) 否則 `status` 不是 `OK` → `null`，原因取 `status`（`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED`）。(6) 否則 `partially_unmapped` → `null`（`AREA_UNMAPPED`）。(7) 否則 `pop_pct = pop_max`，`pop_class` 依 SPEC-001 4.8 的分級（0–39 `LOW`、40–69 `MEDIUM`、70–100 `HIGH_ALERT`）。一個路段有多個原因時取 `FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED` 中最前面的一個（與 SPEC-001 5.2 的固定順序相同）。**不補值**：沒有任何情況把 `null` 當成 `LOW` |
| DD-WX-6 | **預報時段的欄位（7.13 第 4、6 項）。** `pop_pct` 不是 `null` 時：`forecast_period_start`＝採用的時段中最早的起點，`forecast_period_end`＝最晚的終點，`forecast_resolution_h`＝採用的時段中最長的長度（小時，整數；3 小時與 12 小時混用時寫 12，說法不會比資料精確）；`evidence_id = "EV-FORECAST"`。`pop_pct` 是 `null` 時三個欄位與 `evidence_id` 都是 `null` |
| DD-WX-7 | **對應結果的存放（7.13 第 8 項）。** 不寫進路線目錄（契約 2 不變），也不寫進 PlanResult（WeatherSegment 沒有鄉鎮欄位）。對應的結果是 `SegmentTowns`（WX-1）：由呼叫者在有路線幾何的時候計算（產品：路線建立時；E2：W-E2-DATA 以凍結的路線快照計算並存進凍結資料檔），交給 WX-4 的提供者；提供者以 `route_id`、路段數、每段的 `cum_length_m` 與 `end_lat`／`end_lon` 核對它屬於 `Rule3Context` 的路線，不符就拒絕（`ValueError`，fail closed） |
| DD-WX-8 | **隱私。** `SegmentTowns` 只有 `route_id`、每段的鄉鎮代號、縣市代號、點數與對應失敗的點數、界線快照的版本；不保留座標。錯誤訊息只有固定原因、`route_id` 與 `seg_index`；`repr` 只有計數。WeatherSegment、Evidence 與 A2 的 T7 輸出沒有鄉鎮名稱或代號（第一段的鄉鎮可能是住家所在的鄉鎮） |
| DD-WX-9 | **層級。** WX-4 只接受 `level = township` 的 `ForecastSnapshot`，以鄉鎮代號查詢；其他層級拒絕。S2-2 (A) 被採用時，由 DA 以 clarification 寫定 `county` 的開放方式（以 `SegmentTowns` 的縣市代號查詢、固定文字「以縣市預報判定」）；在那之前沒有任何縣市層級的路徑 |
| DD-WX-10 | **代號的對照。** 鄉鎮快照的 `town_code` 必須等於氣象署鄉鎮預報的 `Geocode`（兩者都預期是內政部的 8 碼行政區代碼，**NOT VERIFIED**）。W-RTE-TOWN-CONVERT 以 W-SRC-PROBE-2 的南投縣回應核對；不相等時停止並 route 至 DA，不以名稱比對代替 |
| DD-WX-11 | **鄉鎮快照的格式**（WX-2 寫出、WX-1 讀入；嚴格 JSON、UTF-8）：`{"format": "moto-town-areas/1", "source": {"dataset", "resource_url", "raw_sha256", "retrieved", "license"}, "towns": [{"town_code", "town_name", "county_code", "county_name", "polygons": [[ring, …], …]}]}`；`ring` 是 `[[lon, lat], …]`（十進位度，首尾相同，至少 4 點）；每個 polygon 的第一個 ring 是外環，其餘是內環；`towns` 依 `town_code` 排序、代號不重複；數值是有限的浮點數，經度 118～123、緯度 21～27（台澎金馬的範圍）。快照的版本是檔案的 SHA-256（規則 B）。**快照不進 git**，與原檔一起放在 `../src-boundary-raw/`（D-20）；產品以呼叫者指定的路徑讀取 |
| DD-WX-12 | **Schema 的版本。** `plan_schema_version` 維持 `"0.2"`：WeatherSegment 是 SPEC-001 v0.2 的既有設計，SC-3 只是暫時限制為空清單 |
| DD-WX-13 | **規則 3 的固定文字**（`TX_REASON`，SPEC-VAL 4.3 的形式；文字中沒有數字，規則 5 不受影響）：`R3_NO_ALERT_IN_RANGE`「規則 3 的範圍內每個路段都有降雨機率，沒有高降雨機率提醒的路段。」；`R3_ALERT_IN_RANGE`「規則 3 的範圍內有路段是高降雨機率提醒（本專題自訂的分類，不是氣象署的警特報）。」；`R3_OUT_OF_COVERAGE`「規則 3 的範圍內有路段的抵達時段超出預報的涵蓋期間。」；`R3_FORECAST_UNAVAILABLE`「規則 3 的範圍內有路段取不到降雨機率的預報。」；`R3_AREA_UNMAPPED`「規則 3 的範圍內有路段對不到鄉鎮，或鄉鎮在預報中找不到對應的地點。」；`R3_ETA_UNKNOWN` 與 `R1_ETA_UNKNOWN` 共用模板。`EV-AREA` 的 `coverage`：「路段對應鄉鎮用的界線檔（本機檔案，不是 API）。」；`EV-FORECAST` 的 `coverage`：「預報涵蓋 {start}–{end}；預報時段 {h} 小時一筆。」（多種長度時列出，以「、」連接） |

## 6. Tickets

名稱的對照：**W-RTE-TOWN**＝WX-1、WX-2＋第 7 節的兩個 Lightweight 項目；**W-CON-WX**＝WX-3＋WX-4 的 `planner/weather.py`＋WX-5 的 T7；**W-VAL-R3**＝WX-4 的 `planner/rule3_provider.py`＋WX-5 的 A3 提供者。`derivation-spec-src.md` §12.5 的「W-CON-WX ∥ W-VAL-R3」由本節的依賴取代（第 10 節）。

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

- Spec：SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（commit <建立 Issue 時本檔所在的 commit>）；所屬 Outcome Contract：OC-1。只能新增或修改該 Ticket 表中列出的檔。
- **不得修改**：FM-6 的 16 個檔；`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`；`experiments/freeze/`、`experiments/e2/freeze/`、三份 E2 分析計畫、`experiments/e1_lite/ANALYSIS_PLAN.md`；`src/moto_copilot/contracts/`；`validator/rule3.py`；`docs/requirement/`、`docs/spec/`、`DESIGN.md`、`README.md`、G3 Frozen Baseline。
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對名為 `data` 或 `.env` 的路徑使用 ls、test、find、cat；要知道是否追蹤只用 `git ls-files` 的計數。不讀 GPX 與保留行程。測試只用合成資料；合成的多邊形與路線不得取自真實的界線檔或任何騎乘紀錄。
- **網路與費用**：不連網、不呼叫 API 或 LLM、不讀環境變數。
- 每一次搜尋都指定明確的路徑，不從 repo root 搜尋；不執行 `experiments/` 下的腳本（測試以匯入呼叫者除外）。
- 用語：降雨機率 ≥70% 的分類不稱為官方警特報；`ETA_safe` 不稱為百分位數；不宣稱對應的門檻或補點距離已驗證。
- 完整的 pytest 通過；兩個 `prompts.py` 與 FM-6 的指紋不變（測試核對）；worklog 列出 AC → 測試名稱。

### 6.1 WX-1 路段對應鄉鎮（`routes/towns.py`）— W-RTE-TOWN

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `load_town_areas(raw: bytes) -> TownAreas`：DD-WX-11 的格式，任何不符（多出或缺少的鍵、重複代號、未封閉的 ring、範圍外的座標、非有限數）都拒絕整份；`TownAreas.version` 是輸入位元組的 SHA-256。(2) `locate(areas, lat, lon) -> tuple[str, ...]`：DD-WX-2；以 bounding box（加 200 m 的邊）先篩選。(3) `map_segments(segmented: SegmentedRoute, areas) -> SegmentTowns`：DD-WX-1、DD-WX-3；每段 `SegmentArea(seg_index, town_codes, county_codes, tested_points, unmapped_points)`。(4) `SegmentTowns` 的嚴格 JSON 序列化與讀取（`route_id`、`n_segments`、每段的 `cum_length_m`、`end_lat`、`end_lon`、`areas_version`、各段）——`cum_length_m` 與端點只用於 DD-WX-7 的核對，序列化的檔只存在凍結資料檔中（版控外）。(5) `matches(segment_towns, route, route_segments) -> bool`（DD-WX-7 的核對）。標準函式庫；不匯入 `planner`、`sources`、`validator`、`pace` 與任何 LLM 或 HTTP client；不開檔、不連網、不寫 log |
| 檔 | `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/`（合成） |
| AC | (1) 合成的方形、凹多邊形、有內環（飛地）的鄉鎮與多個 polygon（離島）各有在內、在外、在邊上、在內環中的案例。(2) 邊界上的點兩個鄉鎮都採用；外側 199 m 與 201 m 的點分別採用最近的鄉鎮與對應失敗；同距離兩者都採用。(3) 補點：兩個相距 1 km 的頂點之間只穿過一個窄鄉鎮的合成路線，補點後該鄉鎮被採用、只用頂點時不會（以測試證明 DD-WX-1 的理由）。(4) 路段的聯集、排序、共用邊界點、全部與部分失敗。(5) 每一個格式錯誤各有拒絕的案例；拒絕時不回傳部分結果。(6) 錯誤訊息、`repr`、序列化的 `SegmentTowns` 以外的輸出都沒有座標（測試以合成座標的字串搜尋）。(7) 確定性：同一輸入兩次的序列化位元相同。(8) 效能紀錄：200 段的合成路線對 400 個各 2,000 頂點的合成鄉鎮，worklog 記錄耗時；超過 60 秒時 route 至 DA（可在本檔內加索引，結果不得改變） |
| 依賴 | 無（格式由 DD-WX-11 固定） |
| 高風險類別 | H-2（輸入有座標，判定 3.2）、H-4（對應失敗不補值，判定 3.4） |

### 6.2 WX-2 界線檔的轉換（`routes/boundary_import.py`）— W-RTE-TOWN

| 項目 | 內容 |
| --- | --- |
| 範圍 | `convert_boundaries(zip_bytes: bytes, *, retrieved: date, dataset: str, resource_url: str, license: str) -> bytes`：讀 ZIP（標準函式庫 `zipfile`；成員名稱含 `..`、絕對路徑或磁碟代號就拒絕；只讀 `.shp`、`.shx`、`.dbf`、`.prj`、`.cpg`，不寫檔）；ESRI Shapefile 的 polygon（shape type 5）以 `struct` 解析；DBF（dBASE III）讀欄位；欄位名稱（鄉鎮代號、鄉鎮名稱、縣市代號、縣市名稱）與編碼（`.cpg`，沒有時的預設）寫成常數，以 W-RTE-TOWN-FETCH 的紀錄確認；`.prj` 必須是地理座標（經緯度），投影座標（例如 TWD97 TM2）拒絕；輸出 DD-WX-11 的 JSON（`towns` 排序、座標以 `repr` 寫出、位元確定）。只用標準函式庫 |
| 檔 | `src/moto_copilot/routes/boundary_import.py`、`tests/test_routes_boundary_import.py`（測試內以 `struct` 產生合成的 SHP／SHX／DBF） |
| AC | (1) 合成的 ZIP（兩個鄉鎮、一個有內環、一個有兩個 polygon）轉出的 JSON 能被 WX-1 的 `load_town_areas` 讀入，`locate` 的結果與手算相同。(2) 每一種拒絕各有案例：不安全的成員名稱、缺 `.shp`／`.dbf`、shape type 不是 5、記錄數與 DBF 不符、投影座標的 `.prj`、欄位缺少、代號重複、非有限數。(3) 確定性：同一輸入兩次的輸出位元相同。(4) 不連網、不讀環境變數、不寫檔 |
| 依賴 | WX-1 結案（AC(1) 用它的讀取函式）；欄位名稱以 W-RTE-TOWN-FETCH 的紀錄確認（未完成時以 SHP 規格寫，結案前更新常數） |
| 讀取原始檔的授權 | Executor 可以唯讀 `../src-boundary-raw/` 中的公開檔，只用來確認 DBF 的欄位名稱、編碼與 `.prj` 的寫法（DD-SRC-10 的同一規則）；原始內容不進 git、不進測試 |
| 高風險類別 | H-3（資料來源與授權的陳述，判定 3.3）、H-4（拒絕而不是猜測，判定 3.4） |

### 6.3 WX-3 逐段天氣的 Schema 與評估的接收（`plan/`、`planner/types.py`、`evaluate.py`、`run.py`）— W-CON-WX

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `plan/schema.py`：WeatherSegment（SPEC-001 4.8 的十個欄位，封閉）；`Candidate.weather` 是 WeatherSegment 的陣列，取代 SC-3 的 `maxItems: 0`。(2) `plan/validate.py` 新增的檢查（各有 V-ID）：`weather` 是空清單，或恰有路線的路段數筆、`seg_index` 依序 0～n−1；`pop_pct` 與 `pop_class` 同為 `null` 或符合分級；`pop_pct` 為 `null` 時三個時段欄位與 `evidence_id` 為 `null`，否則都有值、起點早於終點、長度是正整數、`evidence_id` 是 `EV-FORECAST`；`arrival_typ` 不晚於 `arrival_safe`，兩者同為 `null` 或同有值。(3) `plan/tables.py`：`R3_AREA_UNMAPPED`（UNKNOWN、`NO_SOURCE`）加入 TB-2，位置依 SPEC-001 5.2；`EV-AREA` 加入 `EVIDENCE_IDS`。(4) `plan/texts.py`：DD-WX-13 的模板；`TX_FORECAST_PERIOD_NOTE` 的說明改為「天氣表有降雨機率時使用」。(5) `planner/types.py`：`Rule3Input` 加兩個有預設值的欄位 `weather: Callable[[Rule3Context], list[dict]] | None = None`、`area_evidence: dict | None = None`（`EV-AREA`）；既有的建構方式不變。(6) `planner/evaluate.py`：`weather` 不是 `None` 時，以同一個 `Rule3Context` 取得逐段天氣，填入候選的 `weather`；**交叉核對**：以 `validator.judge_rule3` 依 `weather` 的 `pop_class` 與路線的 `cum_length_m`、行程型態、去程段數重算，`in_rule3_range` 與 RuleResult 的 `status` 都必須相同，`arrival_typ`／`arrival_safe` 必須等於 ETA 列的 `eta_typ`／`eta_safe`，否則 `ValueError`（不輸出該候選，與 PLN-3 的同一處理）；`weather` 是 `None` 時維持空清單。(7) `planner/run.py`：`area_evidence` 不是 `None` 時加入 PlanResult 的 Evidence，Snapshot Mode 的檢查（TL-5）同樣適用 |
| 檔 | `src/moto_copilot/plan/schema.py`、`plan/validate.py`、`plan/tables.py`、`plan/texts.py`、`src/moto_copilot/planner/types.py`、`planner/evaluate.py`、`planner/run.py`、`src/moto_copilot/validator/results.py`（只限 `make_rule_result` 說明中「不在 TB-2（含 `R3_AREA_UNMAPPED`）」那一句）、`tests/test_plan_wx.py`、`tests/test_planner_wx.py`（新）；既有測試中斷言 `weather` 只接受空清單、`R3_AREA_UNMAPPED` 不在表內、`EV-AREA` 不在清單內的測試可以更新，worklog 逐一列出 |
| AC | (1) 合成的合格與違反案例覆蓋 (2) 的每一條檢查。(2) 既有的合成 PlanResult（`weather = []`）全部仍然通過。(3) 合成的 `Rule3Input`（有 `weather`）使候選帶有逐段天氣，交叉核對的每一種不一致（範圍、狀態、抵達時間）各有拒絕的案例。(4) `R3_AREA_UNMAPPED` 的 RuleResult 通過 Schema，指引是 (3, `NO_SOURCE`) 的既有文字。(5) `app/` 的測試全部通過（`app` 目前不提供 `weather`，`render_weather` 不變；產品介面的顯示是之後的 W-APP-WX）。(6) `validator/rule3.py` 不變，`validator` 仍不匯入 `planner`。(7) 用語：沒有任何文字把高降雨機率提醒寫成官方警特報（`R3_ALERT_IN_RANGE` 的文字明示它不是） |
| 依賴 | 無（介面由本節固定） |
| 高風險類別 | H-4（交叉核對不一致時不輸出，判定 3.4）、H-3（固定文字，判定 3.3） |

### 6.4 WX-4 逐段天氣與規則 3 的產品提供者（`planner/weather.py`、`planner/rule3_provider.py`）— W-VAL-R3、W-CON-WX

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `planner/weather.py`：`segment_weather(eta_header, eta_segments, segment_towns, snapshot) -> list[SegmentWeather]`，DD-WX-4～DD-WX-6；`SegmentWeather` 有 SPEC-001 4.8 的天氣欄位（不含 `in_rule3_range`）與 `null_reason`；`snapshot.level` 不是 `township` 就拒絕（DD-WX-9）。不匯入 `validator`、`planner.evaluate`、`replan`、`assemble`、`sources.cwa` 與任何 LLM 或 HTTP client（WX-5 的 T7 要用它）。(2) `planner/rule3_provider.py`：`build_rule3_input(snapshot, segment_towns, *, forecast_evidence, area_evidence) -> Rule3Input`；`evaluate(context)`：DD-WX-7 的核對 → `segment_weather` → `judge_rule3`（單向不傳去程段數；來回以 `turnaround` 檢查點的 `after_seg_count` 為 k）→ FAIL 是 `R3_ALERT_IN_RANGE`、PASS 是 `R3_NO_ALERT_IN_RANGE`、UNKNOWN 取範圍內各段原因中依 `R3_ETA_UNKNOWN`、`R3_FORECAST_UNAVAILABLE`、`R3_OUT_OF_COVERAGE`、`R3_AREA_UNMAPPED` 最前面的一個 → `validator.make_rule_result`（模板 DD-WX-13；Evidence 為 `EV-FORECAST` 與 `EV-AREA`）；`weather(context)` 回傳同一計算的 WeatherSegment（加上 `judge_rule3` 的 `in_rule3_range`）。同一個 `context` 的兩個呼叫結果一致（以同一個內部函式計算）。(3) `EV-FORECAST` 由快照各 `sources` 的 `snapshot_at`、`dataset_id` 與涵蓋期間組成（DD-WX-13 的 `coverage`；多個來源時 `snapshot_at` 取最早者） |
| 檔 | `src/moto_copilot/planner/weather.py`、`src/moto_copilot/planner/rule3_provider.py`、`tests/test_planner_weather.py`、`tests/test_planner_rule3_provider.py`（新） |
| AC | (1) DD-WX-5 的每一個分支各有合成案例，含：部分對應失敗而其餘有 `HIGH_ALERT`（FAIL）、部分失敗而其餘沒有（`null`、`R3_AREA_UNMAPPED`）、抵達時段跨過涵蓋的終點、跨兩個預報時段、多個鄉鎮取最高、空白值（`FORECAST_UNAVAILABLE`）、ETA unknown。(2) 範圍以外的 `HIGH_ALERT` 不影響結果（單向與來回各一）；來回行程的 k 取自 `turnaround`。(3) 原因的固定順序：範圍內同時有三種缺漏時取 `R3_FORECAST_UNAVAILABLE`。(4) `county` 的快照被拒絕。(5) `SegmentTowns` 與 `Rule3Context` 的路線不符（`route_id`、段數、`cum_length_m`、端點各一）時拒絕。(6) 經 WX-3 的 `evaluate_round` 端到端：候選的 `weather` 通過 Schema 與交叉核對；RuleResult 通過 `validate_rule_result`。(7) `weather.py` 的匯入閉包沒有 `validator` 與 LLM／HTTP（AST 與 `-I`）。(8) 輸出沒有座標、鄉鎮名稱或代號（WeatherSegment、RuleResult、Evidence） |
| 依賴 | SRC-4（#61）、WX-1、WX-3 結案 |
| 高風險類別 | H-4（判定 3.4：UNKNOWN 的原因、FAIL 優先、不補值）、H-3（判定 3.3） |

### 6.5 WX-5 E2 的接線：A2 的 T7 與 A3 的規則 3 提供者（`experiments/e2/`）— TI-E2-T7、TI-E2-R3（SPEC-E2 v2）

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) `bank.py`：BK-5 的 `weather` 由保留的 `null` 改為 `{origin, snapshot, segment_towns, forecast_evidence, area_evidence}`（`snapshot` 是 SRC-4 序列化的快照，`level` 必須是 `township`；`segment_towns` 是 WX-1 的序列化；`origin` 是 `real` 或 `simulated`，模擬時 Evidence 依 SPEC-001 標示）；BK-3 的 `weather_origin` 必須等於 `weather.origin`。`bank.py` 只以標準函式庫核對 `weather` 的結構（鍵、型別、`level`），**不匯入** `routes.towns`、`sources.forecast` 或 `planner`（Oracle 匯入 `bank`，它的匯入閉包必須不變）。(2) `runner.py`：A3 的提供者由凍結資料檔的 `weather` 以 `build_rule3_input` 建立；`frozen_rebuild` 加入 `__all__`（R1-53-01）。(3) `run_e2.py`：`RULE3_PROVIDER` 改為上述的建立函式；RN-6 的拒絕條件改為「提供者不存在，或凍結資料檔沒有 `weather`」。(4) `tools.py`：T7 `get_weather`（輸入與 T2 相同；以同一個 ETA 計算 `segment_weather`；輸出每段的 `seg_index`、`pop_pct`、`pop_class`、`forecast_period_start`、`forecast_period_end`、`forecast_resolution_h`、`null_reason`，時間的寫法依現有規則）；`TOOL_NAMES` 加在 T6 之後，`RESERVED_TOOLS` 只剩 `T8`；DD-E2-5(3) 的允許匯入加入 `moto_copilot.planner.weather`（與它的匯入閉包 `routes.towns`、`sources.forecast`；仍不含 `validator`）。輸出沒有鄉鎮、座標或檔名，經 `outgoing_problem` 核對 |
| 檔 | `experiments/e2/bank.py`、`runner.py`、`run_e2.py`、`tools.py`、`tests/test_e2_bank.py`、`tests/test_e2_runner.py`、`tests/test_e2_groups.py`（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不得修改） |
| AC | (1) 兩個 `prompts.py` 位元不變；E2-6 AC(11) 仍成立（提示中沒有工具名稱）。(2) 合成的凍結資料檔經 freeze → verify → run → oracle → report 的端到端測試：A3 以產品提供者執行；A2 呼叫 T7 得到與 `segment_weather` 相同的值。(3) `weather` 缺、`level` 不是 `township`、`segment_towns` 與路線目錄不符時，`run` 停止並寫出原因（RN-6）。(4) Oracle 的匯入閉包不變（不含 `planner.weather`、`routes.towns`）；Oracle 仍讀 `rule3_table`，不讀 `weather`。(5) `manifest.py` 不變（凍結資料檔以既有的 `data_bundles` 與規則 B 記錄）。(6) 沒有 API 呼叫 |
| 依賴 | WX-4 結案；SPEC-E2 的 phase acceptance（已完成） |
| 高風險類別 | H-3（E2 的公平與誠信，判定 3.3）、H-2（送給模型的內容，判定 3.2）、H-4（判定 3.4） |

## 7. Lightweight 的資料 work items

| ID | 內容 | 網路 | 依賴 |
| --- | --- | --- | --- |
| **W-RTE-TOWN-FETCH** | D-20 的下載。S1：取得 data.gov.tw 上國土測繪中心「鄉鎮市區界線」資料集的說明頁（候選：「鄉鎮市區界線(TWD97經緯度)」，資料集代號 NOT VERIFIED），記錄資源清單（格式、網址、更新日期）與授權條款的名稱與網址。S2：選經緯度座標的 SHP（ZIP）；只有投影座標或沒有 SHP 時停止並 route 至 DA。S3：下載一次到新建的 `../src-boundary-raw/`，記錄檔名、大小、SHA-256。S4：以 `python -I` 的 `zipfile` 解到該目錄下新建的子目錄（成員名稱不安全就停止；不執行任何內容），記錄成員清單與大小、`.prj` 的座標系統名稱、`.cpg` 的內容、DBF 的欄位名稱、型別與記錄數（不記錄任何列的值）。S5：記錄數不在 300～400（台灣 368 個鄉鎮市區，NOT VERIFIED）時停止並 route 至 DA；授權不是開放授權（例如需要申請）時停止並 route 至 acceptor。S6：worklog `docs/governance/records/worklog/<日期>-rte-town-fetch.md`，本機 commit（SA-1）；原檔與解出的檔不進 git。最多 4 個 GET；腳本放在 scratch 目錄，不放進 repo | 只有 `data.gov.tw` 與資料集指向的下載主機（D-20）；不使用任何憑證 | 無 |
| **W-RTE-TOWN-CONVERT** | 以 WX-2 的 `convert_boundaries` 離線轉換（先核對原檔的 SHA-256 等於 FETCH 的紀錄），寫出 `../src-boundary-raw/town-areas-<YYYYMMDD>.json`；以 WX-1 的 `load_town_areas` 讀回；worklog 記錄 SHA-256、鄉鎮數、縣市數、頂點數。**代號核對**（DD-WX-10）：W-SRC-PROBE-2 的南投縣鄉鎮預報中 `仁愛鄉` 的 `Geocode` 等於快照中仁愛鄉的 `town_code`，而且南投縣預報的每個地點代號都在快照中；不成立就停止並 route 至 DA | 無 | WX-2 結案、W-RTE-TOWN-FETCH、W-SRC-PROBE-2 |

W-E2-DATA（之後的 derivation）使用：每個凍結的路線快照 → `segment_route` → WX-1 的 `map_segments`（快照由 W-RTE-TOWN-CONVERT 產生）→ 凍結資料檔的 `weather.segment_towns`；真實預報由 SRC-4 解析 W-E2-WX 取得的回應。**真實預報的涵蓋只有約 7 天**（E-1、E-2）：題目的規劃日期必須在快照的涵蓋期間內，W-E2-WX 的取得日要配合第二階段的日期。

## 8. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-5 | 依抵達時段查鄉鎮預報的產品判定（WX-4）與逐段天氣（WX-3、WX-4）。「至少一次以真實授權碼取得的預報回應紀錄」屬 W-SRC-PROBE-2，不在本 Spec |
| AB-7 | 規則 3 的產品判定與原因代碼（WX-3、WX-4）；`validator` 不匯入 `planner` |
| AB-10 | NFR2（座標不進輸出與模型）、NFR4（UNKNOWN 不補值）、NFR5（模擬預報的標示） |
| AB-11 | A3 的規則 3 提供者與 A2 的 T7（WX-5） |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

不分配：產品介面的天氣顯示與提供者的接線（W-APP-WX，AB-1、AB-8；之後 derive，不在第二階段的關鍵路徑上）。

## 9. Spec 層級的驗收

| 編號 | 條件 |
| --- | --- |
| SWX-AC1 | WX-1～WX-5 依 orch-default §7 結案 |
| SWX-AC2 | 整合：合成的路線 → `segment_route` → `map_segments` → `build_rule3_input` → `evaluate_round` 的候選通過 Schema 與交叉核對；同一組輸入在 E2 的 A3 與 A2 的 T7 得到相同的逐段值 |
| SWX-AC3 | DD-SRC-5：任何路徑都不能以 `county` 的快照得到規則 3 的結果 |
| SWX-AC4 | 第一階段的凍結：兩個 `prompts.py`、三個設定檔、FM-6、`contracts/`、`validator/rule3.py` 不變；EF-6 的每個差異都在第 4 節第 4 項的清單中 |
| SWX-AC5 | SPEC-E2 v1 的整合：E2 的全部既有測試通過；Oracle 的匯入閉包不變；RN-6 的 fail closed 仍成立 |
| SWX-AC6 | 隱私與用語：DD-WX-8；E-7 的用語；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0 |

## 10. 依賴、並行（m9）與時程

- **依賴**：WX-1（無）→ WX-2（WX-1）；WX-3（無）；WX-4（SRC-4、WX-1、WX-3）→ WX-5（WX-4）→ SPEC-WX 的 SIA → phase acceptance → W-E2-FREEZE。W-RTE-TOWN-FETCH（無）→ W-RTE-TOWN-CONVERT（WX-2、W-SRC-PROBE-2）→ W-E2-DATA 的路段對應。
- **並行的配對**（parallelism 2，檔案不重疊）：SRC-5 與 W-SRC-APIDOC 的 slot 之後接 **W-RTE-TOWN-FETCH**（Lightweight，只寫 worklog）；SRC-6 與 W-SRC-PROBE-2 的 slot 之後接 **WX-1**（`routes/towns.py` 與 `sources/stations.py`、`tests/fixtures/routes_towns/` 與 `tests/fixtures/sources/` 都不重疊）；**WX-3 不依賴任何項目**，可以放進任何一個空出的 slot。WX-2 ∥ WX-3、WX-4 ∥ W-E2-DATA 的前段（路線快照）也不重疊。
- **時程**（今天 11/28；每一步都假設 R1 一次通過）：

| 日期 | Slot A | Slot B |
| --- | --- | --- |
| 11/29 | SRC-7 | SRC-4 |
| 11/30 | SRC-5 | W-SRC-APIDOC → W-RTE-TOWN-FETCH |
| 12/1 | SRC-6 | W-SRC-PROBE-2 → WX-1 |
| 12/2 | W-SRC-STATIONS-CONVERT → WX-3 | WX-1（R1）→ WX-2 |
| 12/3 | WX-3（R1） | WX-2（R1） |
| 12/4 | SPEC-SRC 的 SIA | W-RTE-TOWN-CONVERT；W-E2-DATA 的路線快照 |
| 12/5 | WX-4 | W-E2-DATA |
| 12/6 | WX-4（R1） | W-E2-DATA、W-E2-WX |
| 12/7 | WX-5 | W-E2-BANK |
| 12/8 | WX-5（R1）；SPEC-WX 的 SIA | W-E2-BANK |
| 12/9 | SPEC-WX 的 phase acceptance；W-E2-FREEZE（第二階段） | — |

- **時程的核對**：12/9 只在每一張 Ticket 的 R1 都一次通過、W-SRC-APIDOC 找到鄉鎮層級的資料集、界線檔的格式與代號都符合預期時成立。任一步需要 correction cycle，第二階段就晚於 12/9。本 DA 判斷**延後一到兩天的可能性高**，建議 Orchestrator 現在向 acceptor 報告，並依 Q-WX-1 處理。

## 11. 給 acceptor 的問題（D-19：由 Orchestrator 採用建議選項並記錄）

**問題 Q-WX-1（條件式：12/7 結束時 WX-4 還沒有結案，或任何 D-9 項目確定趕不上 12/9 時提出）**

> 規則 3 與天氣工具（D-9 項目）趕不上 12/9 的 E2 第二階段凍結。依 CL-E2-16 (5)，沒有它們第二階段不能進行。要怎麼辦？
> - (A) 第二階段延到 D-9 項目全部結案的那一天（預估 12/10～12/11），正式 E2 隨之順延同樣的天數，M5（12/13 起）的緩衝相應減少；提示與設定仍維持 12/5 的凍結 (Recommended)
> - (B) 維持 12/9：A3 沒有規則 3 的提供者，正式 E2 不能執行（RN-6），報告寫 E2 NOT RUN
> - (C) 其他做法（請說明）

這是 `DESIGN.md` §9.3 與 CL-E2-15 (2) 已接受日期的改變（contract change，治理 §5.3）；依 D-19 由 Orchestrator 採用 (A) 時，須在 run record 記錄採用的日期與原因。

S2-2（`derivation-spec-src.md` §12.6）維持原樣：只在 W-SRC-APIDOC 找不到鄉鎮層級的預報資料集時提出；採用 (A) 之後由 DA 以 clarification 開放 DD-WX-9 的縣市路徑，WX-4 的時程不變（改動限於層級的檢查與一則固定文字）。

## 12. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-WX-APP | 產品介面的天氣顯示與 `app` 的規則 3 提供者接線（W-APP-WX；`results.py` 的 `render_weather` 目前拒絕非空的 `weather`）；鄉鎮快照的路徑由介面設定 | DA（derive） | 第二階段之後 |
| TI-WX-GIT | 鄉鎮快照是否進 git（大小與授權確認之後） | DA；acceptor（若涉及公開內容） | W-RTE-TOWN-CONVERT 之後 |
| TI-WX-PERF | WX-1 AC(8) 的耗時超過門檻時的索引 | DA | WX-1 |
| TI-E2-TOWN-FMT | W-E2-TOWN（Oracle 的獨立腳本）的代號與 `town_record_ref`；以 DD-WX-10 的代號為準，但 W-E2-TOWN 不匯入 `routes.towns` | DA | W-E2-TOWN 的 derivation |
| TI-E2-T8 | 知識庫工具 | DA（G-KB） | 不在本 Spec |

## 13. 是否改變 accepted 語義；escalation

不改變（第 4 節第 2 項）：DD-WX-2、DD-WX-7 寫定 SPEC-001 7.13 明文待定的兩項；DD-WX-1 的補點只使對應更保守；DD-WX-4 依契約 4 的既有定義；SC-3 依它自己的文字改版。Q-WX-1 是條件式的時程問題，屬 acceptor。**Escalation：沒有**（E-DA/D1：各選擇的後果可由既有規則裁決——FAIL 優先與不補值決定了補點、邊界與原因的方向；E-DA/D2：本 DA 對這些問題沒有被推翻或爭議的先前決定）。

## 14. 受影響的 work items 與 evidence

- **Work items**：WX-1～WX-5（Issues 待建立，D-3）；W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT；W-E2-DATA、W-E2-WX、W-E2-BANK、W-E2-FREEZE（輸入與時程）；SPEC-E2 v2（＝v1＋WX-5）；W-APP-WX（之後）。
- **Evidence**：`derivation-spec-src.md` §12；`decision-20261128-spec-e2-phase-acceptance.md` 第 4、5 節；SPEC-001 4.8、5.2、5.3、7.13；本 record 讀過的程式：`validator/rule3.py`、`planner/types.py`（`Rule3Context`、`Rule3Input`）、`planner/evaluate.py`（`_rule3`、`weather = []`）、`routes/segmenting.py`、`contracts/schemas.py`（契約 2、4）、`plan/schema.py`、`plan/tables.py`、`plan/texts.py`、`experiments/e2/tools.py`、`bank.py`、`runner.py`、`run_e2.py`、`app/mtc_app/results.py`、`app/mtc_app/backend.py`。

Decision: SPEC-WX v1 derived — WX-1（路段對應鄉鎮，補點 100 m、最近鄉鎮 200 m）、WX-2（界線檔的標準函式庫轉換）、WX-3（WeatherSegment 的 Schema、`R3_AREA_UNMAPPED`、`EV-AREA`、`Rule3Input` 的附加欄位與交叉核對）、WX-4（逐段天氣與規則 3 的產品提供者，只用鄉鎮層級）、WX-5（E2 的 T7 與 A3 提供者，SPEC-E2 v2）；W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT 是 Lightweight；契約 2、FM-6、提示與設定不變；12/9 沒有餘裕，條件式問題 Q-WX-1（建議 A）；沒有 escalation。

## 15. Clarifications（2026-11-28）

由 Design Authority 依 W-RTE-TOWN-FETCH 的結果寫定（run record 事件 171；worklog `docs/governance/records/worklog/20261128-rte-town-fetch.md`，`9a3211b`；原檔 `../src-boundary-raw/town-boundary-7441.zip`，SHA-256 `c5dc6c0f…d9dd`），在 WX-2 派工與 WX-1～WX-5 的 Issues 建立之前。本 DA 沒有讀原檔或解出的檔，只依 worklog 記錄的檔名、欄位、型別、計數與檔頭。四條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；CL-WX-4 (4) 更正本 DA 自己在 DD-WX-11 寫的座標範圍。WX-1～WX-5 的 Issue 內文＝第 6.0 節＋該 Ticket 的表＋本節中適用於它的條文。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-1 | DD-WX-11；WX-2 的範圍與 AC(2)；W-RTE-TOWN-CONVERT | **讀哪一組 shapefile（C-1）。** (1) WX-2 只讀**恰好一組**主檔：成員名稱（不分大小寫比較副檔名）的主檔名符合 `TOWN_MOI_[0-9]{7}`、而且 `.shp`、`.shx`、`.dbf`、`.prj`、`.cpg` 五個都在根目錄恰各一個；沒有這樣的一組、或有兩組以上，整份拒絕。(2) **其他 shapefile 組（例如 `Town_Majia_Sanhe`）忽略、不合併**：不讀它的內容；只把主檔名依字典序寫進輸出的 `source.ignored_layers`（字串的清單，沒有時是空清單），使忽略是可見的。主檔名寫進 `source.layer`。其他成員（`.sbn`、`.sbx`、`*.shp.xml`、ISO metadata、`.xlsx` 等）不讀、不記錄。(3) 理由：第二組的語義（可能是爭議或特殊的區域）NOT VERIFIED；合併可能使同一地點對到兩個互相矛盾的鄉鎮或一個不在預報中的代號，忽略則最壞只使該處的點對應失敗或取最近的鄉鎮（DD-WX-2），結果是 UNKNOWN 而不是錯誤的 PASS。(4) **W-RTE-TOWN-CONVERT 另外核對**（離線，以同一個 ZIP）：以 WX-2 的 SHP 解析函式讀出被忽略那一組的每個頂點（只在記憶體中），以 WX-1 的 `locate` 對主檔的快照定位，worklog 只記錄計數：頂點總數、落在某個鄉鎮之內的數、只靠 200 m 最近鄉鎮的數、對應失敗的數（不記錄座標、代號或名稱）。對應失敗的數不是 0 時，不停止轉換，但記為 TI-WX-LAYER 交 DA（該區域是否需要合併，之後以 clarification 決定） |
| CL-WX-2 | DD-WX-10、DD-WX-11；WX-2 的欄位常數；W-RTE-TOWN-CONVERT；S2-2 | **代號的欄位與核對（C-2）。** (1) **欄位常數**：`town_code` ← `TOWNCODE`、`town_name` ← `TOWNNAME`、`county_code` ← `COUNTYCODE`、`county_name` ← `COUNTYNAME`；**`TOWNID`、`COUNTYID`、`TOWNENG` 不使用**（`TOWNID` 寬 8、`COUNTYID` 寬 3，依欄位寬度與內政部行政區代碼的慣例，它們是字母開頭的識別碼，不是數字的行政區代碼——這是推定，NOT VERIFIED）。(2) **值的處理與語法**（WX-2 在轉換時核對，任何一筆不符就整份拒絕，訊息不含值）：DBF 的字元欄位只去掉右側的空白與 NUL（固定寬度的補白），不做其他正規化；`town_code` 必須是 8 位數字、`county_code` 是 5 位數字，`town_code` 的前 5 位等於同一筆的 `county_code`；名稱非空、沒有控制字元；`town_code` 不重複。預期的形式是內政部的 8 碼鄉鎮市區代碼（縣市 5 碼＋鄉鎮 3 碼），**NOT VERIFIED**：若真實檔不符，W-RTE-TOWN-CONVERT 在轉換時就會停止，route 至 DA 改這一條，不由 Executor 改語法。WX-1 的 `load_town_areas` 不加這些語法（它只核對 DD-WX-11 的通用條件），使代號的假設只在一個地方。(3) **與氣象署 `Geocode` 的對應**：鄉鎮預報的 `Geocode` 等於 `town_code`（DD-WX-10）；縣市層級的 `Geocode`（E-1：8 位，例如連江縣 `09007000`）預期等於 `county_code` 後接 `000`——只用於 S2-2 被採用之後的縣市路徑（DD-WX-9），在那之前不使用。(4) **怎麼核對**（全部在 W-RTE-TOWN-CONVERT，離線，worklog 只記錄計數與「相等／不相等」）：(a) 轉換時 (2) 的語法全部成立；(b) **縣市**：讀 `../cwa-probe-raw/run1/` 中已存的 `F-D0047-089` 回應（公開資料；為此授權 W-RTE-TOWN-CONVERT 的 Executor 唯讀該檔的 `LocationName` 與 `Geocode`，DD-SRC-10 的同一規則），22 個縣市各自的 `Geocode` 是否等於快照中同名縣市的 `county_code + "000"`，記錄相等的數——這是 (3) 第二句的證據，也是代號體系一致的間接證據；(c) **鄉鎮**（DD-WX-10，決定性的核對）：W-SRC-PROBE-2 的南投縣鄉鎮預報中，每個地點的 `Geocode` 都等於快照中南投縣同名鄉鎮的 `town_code`（含 `仁愛鄉`），而且快照中南投縣的鄉鎮數等於回應的地點數。(c) 不成立、或 W-SRC-PROBE-2 沒有鄉鎮層級的回應時，停止並 route 至 DA（不以名稱比對代替代號）。(b) 不成立只記錄並交 DA，不停止（縣市路徑目前不使用）。(d) W-SRC-PROBE-2 尚未完成時，W-RTE-TOWN-CONVERT 可以先完成轉換與 (a)、(b)，(c) 留到 W-SRC-PROBE-2 之後補做並另記一節；WX-4 的結案不依賴 (c)，但 W-E2-DATA 使用快照之前 (c) 必須成立 |
| CL-WX-3 | DD-WX-11 的 `source`；WX-2 的參數；W-RTE-TOWN-CONVERT；TI-WX-GIT | **`source` 的字串（C-3）。** W-RTE-TOWN-CONVERT 呼叫 `convert_boundaries` 時給的值（WX-2 原樣寫出，不自行產生）：`dataset` ＝ `內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318）`；`resource_url` ＝ worklog 第 3.1 節記錄的下載網址（`https://www.tgos.tw/tgos/VirtualDir/Product/3fe61d4a-ca23-4f45-8aca-4a536f40f290/鄉(鎮、市、區)界線1140318.zip`，未編碼的形式）；`raw_sha256` ＝ `c5dc6c0f9a8cc1aad6758a0a6fb81b203718b37f42c5aa8e684262ca24a7d9dd`；`retrieved` ＝ `2026-11-28`；**`license` ＝ `政府資料開放授權條款－第1版（https://data.gov.tw/license）`**（「－」是全形的破折號，照該頁的 `<h2>`）。代碼 `1` 對應這個條款是依平台的預設與先例的**推定**：W-RTE-TOWN-CONVERT 的 worklog 要寫明「資料集 metadata 只有代碼 1」。快照不進 git、不再散布（DD-WX-11），所以推定不影響目前的用法；若之後依 TI-WX-GIT 要把快照放進 git 或對外提供，先由 DA 決定是否需要更直接的授權證據（屬 acceptor 時另外提問）。`EV-AREA` 的 `version` ＝ 快照的 SHA-256，`snapshot_at` ＝ `retrieved` 的日期（SPEC-001 7.13 第 7 項）；Evidence 的出處文字依 TB-5 的既有形式寫「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」 |
| CL-WX-4 | DD-WX-11；WX-1 的範圍 (1) 與 AC(5)；WX-2 的範圍與 AC(2) | **編碼、座標系統、成員名稱與座標範圍（C-5、C-6 與一項更正）。** (1) **編碼**：讀該組自己的 `.cpg`（副檔名不分大小寫，例如 `.CPG`）；內容去掉前後的 ASCII 空白之後，不分大小寫等於 `UTF-8` 才接受，DBF 的字元欄位以嚴格的 UTF-8 解碼（錯誤就拒絕）；`.cpg` 缺少或是其他值，**整份拒絕，沒有預設編碼**（取代第 6.2 節「`.cpg`，沒有時的預設」）。DBF 的 language driver 不使用。(2) **座標系統**：`.prj` 以 ASCII 解碼，必須以 `GEOGCS[` 開頭、不含 `PROJCS`、角度單位是 `Degree`（`UNIT["Degree"`），datum 名稱含 `TWD_1997`；不比對 `GCS_TWD97` 之類的完整名稱（實際是 `GCS_TWD97[2020]`）。TWD97 與 WGS84 的差異在 1 m 以內，不做轉換（路線與界線都以經緯度比較）。(3) **成員名稱**：每個成員的原始名稱（`zipfile` 的預設解碼）都先做安全檢查——絕對路徑、`..`、磁碟代號、反斜線或子目錄都使整份拒絕；之後只依 ASCII 的主檔名與副檔名辨識 shapefile 的成員，非 ASCII 名稱的成員不讀（不需要正確解碼它們）。(4) **更正 DD-WX-11 的座標範圍**：本 DA 寫的「經度 118～123、緯度 21～27」沒有依據，而且會拒絕本國行政區中位在該範圍之外的島嶼（例如東沙、南沙），使整份快照無法使用。改為：經度在 −180～180、緯度在 −90～90 之內的有限數（WX-1、WX-2 都只核對這個）；W-RTE-TOWN-CONVERT 的 worklog 記錄快照實際的經緯度外框（四個數，到 0.1 度），供 DA 核對。WX-1 的 bounding box 篩選不受影響 |

Decision: CL-WX-1（只讀恰好一組 `TOWN_MOI_[0-9]{7}`；其他組忽略、不合併，名稱記在 `source.ignored_layers`；W-RTE-TOWN-CONVERT 以計數核對被忽略的區域）、CL-WX-2（`TOWNCODE`／`COUNTYCODE`，8 位與 5 位數字、前綴一致；鄉鎮 `Geocode` ＝ `TOWNCODE`、縣市 ＝ `COUNTYCODE` ＋ `000`，NOT VERIFIED，由 W-RTE-TOWN-CONVERT 以已存的縣市回應與 W-SRC-PROBE-2 的南投縣回應核對）、CL-WX-3（`license` ＝ `政府資料開放授權條款－第1版（https://data.gov.tw/license）`，代碼對應是推定）、CL-WX-4（讀自己的 `.cpg`、只接受 UTF-8、沒有預設；`.prj` 的判定；成員名稱；座標範圍的更正）；沒有給 acceptor 的問題；沒有 escalation。

**Clarification（2026-11-28，續）。** 由 Design Authority 依 SRC-5（#62）的 C-6 寫定（run record 事件 177），在 WX-4 之前。依據：`sources/dusk.py`（`19e5117`）的 `dusk_for(table, county_name, plan_date, *, data_mode)` 以氣象署的 `CountyName` 逐字比對；`DESIGN.md` §4.2 規則 1（路線終點的 `ETA_safe` ≤ 民用暮光終；來回行程的終點是出發點）與 §6.2 的日照工具（輸入「路線所在地、日期」）。WX-1 已在實作中，所以本條**不改 WX-1**，只使用它已定的 `locate` 與 `TownAreas`。Clarification（治理 §5.3 type 2），不改變 accepted 語義。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-5 | WX-4 的範圍、檔、AC 與依賴；W-RTE-TOWN-CONVERT；W-E2-DATA；W-APP-WX | **路線對應暮光終的縣市（C-6）：歸 WX-4。** (1) **地點**：規則 1 比較的是路線終點的抵達時間，所以暮光終取**路線終點所在的縣市**：路線目錄最後一個路段的 `end_lat`／`end_lon`（契約 2；來回行程即出發點）。(2) **WX-4 在 `planner/weather.py` 加兩個函式**（檔不變）：`dusk_county_names(areas, route_segments) -> tuple[str, ...]`——以 WX-1 的 `locate` 定位終點（DD-WX-2 的同一規則），回傳對到的鄉鎮的 `county_name`（快照 DD-WX-11 的欄位），去重、排序；對應失敗是空的 tuple。`dusk_for_route(table, county_names, plan_date, *, data_mode) -> DuskInput`——空的 tuple 是 `NO_SOURCE` 的 UNKNOWN（SRC-5 的 `no_source()`，規則 1 不會預設為 PASS）；一個名稱就是 SRC-5 的 `dusk_for`；終點在縣市界上而有多個名稱時，逐一 `dusk_for`，全部有值則取**最早**的暮光終與它的 Evidence（FAIL 優先的保守方向），任何一個沒有值就是 UNKNOWN（有 `SOURCE_ERROR` 時取它，否則 `NO_SOURCE`）。不連網、不讀檔；錯誤訊息與 `repr` 沒有座標。(3) **WX-4 的 AC 增加**：(9) `dusk_county_names` 的在內、邊界上（兩個縣市）、外側 200 m 以內、對應失敗各一例（合成的多邊形）；(10) `dusk_for_route` 的每一個分支各一例（合成的暮光終表），含多個縣市取最早、一個沒有值時 UNKNOWN；(11) 經 `planner` 的既有函式，`NO_SOURCE` 而 ETA 沒有超過期限時規則 1 是 UNKNOWN。**WX-4 的依賴增加 SRC-5（#62）結案**。(4) **名稱的寫法**：快照的 `county_name` 必須與氣象署 `A-B0062-001` 的 `CountyName` 逐字相同（臺與台不同），**NOT VERIFIED**。W-RTE-TOWN-CONVERT 加一項離線核對：讀 `../cwa-probe-raw/run2/01-A-B0062-001.json`（已存的 `A-B0062-001` 預設回應）（公開資料；為此授權該 Executor 唯讀它的 `CountyName`，DD-SRC-10 的同一規則），比較兩邊縣市名稱的集合是否完全相同，worklog 只記錄兩邊的個數與「相同／不同」以及不同的個數。不同時停止並 route 至 DA（由 DA 以 clarification 決定封閉的對照表；不在程式中做字形的正規化）。(5) **使用者**：產品的介面（W-APP-WX）與 E2 的凍結資料（W-E2-DATA：每題的 `dusk` 以 `dusk_for_route` 建立，縣市名稱由凍結的路線目錄與快照決定）。(6) **隱私**：縣市名稱只用來查表；SRC-5 的 `EV-DUSK` 的 `coverage` 含縣市名稱，來回行程的縣市就是出發點的縣市。縣市層級不在 NFR2 禁止的項目（座標、軌跡、檔名、騎乘日期時間）之內，A2 的 T3 只輸出暮光終與 `unknown_class`（GR-4），所以本條不另加限制；WeatherSegment、規則 3 的輸出與 T7 仍然沒有鄉鎮或縣市（DD-WX-8） |

Decision: CL-WX-5 — 暮光終的縣市是路線終點所在的縣市，由 WX-4 的 `dusk_county_names`、`dusk_for_route` 決定（邊界上取最早、任一缺值即 UNKNOWN、對應失敗是 `NO_SOURCE`）；WX-4 的依賴加上 SRC-5；縣市名稱的寫法由 W-RTE-TOWN-CONVERT 以已存的 `A-B0062-001` 回應核對；WX-1 不改；沒有 escalation。

**Clarification（2026-11-28，續二）。** 由 Design Authority 依 WX-1（#64）的 C-1、C-2 寫定（run record 事件 183；實作 `362e6eb`；worklog `docs/governance/records/worklog/issue-64.md`，`113cd5b`），在它的 R1 之前。本 DA 在主 checkout 以 `python -I`（`sys.path` 只加 `src`）匯入 `moto_copilot.routes.towns` 與 `moto_copilot.sources.forecast`，記錄新載入的模組（結果在 CL-WX-6）。兩條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**WX-1 不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-6 | WX-1 的範圍 (5)（匯入限制）；WX-4 AC(7)；WX-5 範圍 (4)（DD-E2-5(3) 的允許匯入）與 AC(4) | **套件初始化帶進的模組（C-1）：在契約內。** (1) WX-1 的「不匯入」指 `towns.py` 自己的匯入敘述與它的匯入閉包不含 `planner`、`sources`、`validator`、`pace` 與 LLM 或 HTTP client；Python 匯入 `routes.towns` 時一定先執行 `routes/__init__.py`，它帶進的 `routes.*`、`routing.*`、`ingest.*`、`contracts.*` 不違反這一條。本 DA 量到的閉包：`moto_copilot` 的 `contracts`（`schemas`、`validate`）、`ingest`（`geometry`、`gpx`、`segments`）、`routes`（`catalog`、`checkpoints`、`coverage`、`rebuild`、`segmenting`、`towns`）、`routing`（`adoption`、`canonical`、`request_key`、`snapshot`、`source`、`store`、`target_gpx`、`valhalla`）；標準函式庫中與網路相關的只有 `urllib`、`urllib.parse`（字串處理，沒有連線能力）；**沒有** `routing.http_transport`、`http.*`、`urllib.request`、`socket`、`ssl`、`logging`、`anthropic`。`sources.forecast` 的閉包另有 `sources`（`fuel`）、`plan.*` 與 `contracts.freeze_manifest`，同樣沒有上列的網路模組。(2) `routes/__init__.py` 不匯出 `towns` 是正確的（它不在 WX-1 的檔中）；使用者一律寫 `from moto_copilot.routes import towns` 或 `moto_copilot.routes.towns`。(3) **WX-4 AC(7) 的讀法**：它是**禁止清單**，不是允許清單：`planner/weather.py` 的匯入閉包不得含 `moto_copilot.validator`、`moto_copilot.planner.llm`、`moto_copilot.planner.evaluate`／`replan`／`assemble`、`moto_copilot.sources.cwa`、`moto_copilot.routing.http_transport`，以及 `anthropic`、`http.client`、`urllib.request`、`socket`、`ssl`；(1) 所列的模組都允許。(4) **WX-5 的讀法**：`tools.py` 的允許匯入（DD-E2-5(3)）加入 `moto_copilot.planner.weather` 時，連同它的閉包一起允許：(1) 所列的 `contracts`、`ingest`、`routes`、`routing`（不含 `http_transport`）、`sources`（`fuel`、`forecast`）、`plan` 的模組；若 E2 的既有測試以**允許清單**核對 `tools.py` 的閉包，WX-5 把這些模組逐一加入，並保留 (3) 的禁止項目作為另一個斷言。`validator` 仍不允許（A2 沒有確定性的驗證）。Oracle 的匯入閉包不變（WX-5 AC(4)） |
| CL-WX-7 | DD-WX-8；WX-1 的範圍 (4)、(5) 與 AC(6)；DD-WX-7；WX-5 範圍 (1) | **`SegmentTowns` 中的路段端點（C-2）：確認 Executor 的讀法。** (1) DD-WX-8 的「不保留座標」與第 6.1 節 (4)、(5)（序列化含每段的 `cum_length_m`、`end_lat`、`end_lon`，供 DD-WX-7 的核對）是本 DA 寫的兩處互相不一致的文字。以這個讀法統一：**`SegmentTowns` 不保留任何路線幾何**——折線點、補點、測試點、起點都不保留；**只保留契約 2 路段紀錄中已有的 `cum_length_m`、`end_lat`、`end_lon`**，值與路線目錄的同名欄位相同，只用於 `matches` 的核對。理由：這些值與它要核對的路線目錄在同一類儲存（產品在記憶體中；E2 在版控外的凍結資料檔，與凍結的路線目錄同一規則 B），所以不增加新的暴露；以雜湊取代它們也可以，但需要 WX-1 的 correction 而沒有隱私上的差別。(2) **條件**（R1 核對）：端點不出現在 `repr`、錯誤訊息、log、`SegmentArea` 與 `matches` 的回傳值中；序列化只進 E2 的凍結資料檔（版控外）或呼叫者的記憶體，不進 git、PlanResult、Evidence、送給語言模型的內容與 A2 的 T7 輸出；測試只用合成的座標。(3) DD-WX-8 的第一句讀作：「`SegmentTowns` 只有 `route_id`、每段的鄉鎮代號、縣市代號、點數與對應失敗的點數、界線快照的版本，以及契約 2 已有的每段 `cum_length_m`、`end_lat`、`end_lon`（只供核對）；不保留路線幾何。」WX-1 不需要修改 |

Decision: CL-WX-6（`routes/__init__.py` 帶進的 `routes`、`routing`、`ingest`、`contracts` 模組在契約內；WX-4 AC(7) 是禁止清單；WX-5 的允許清單連同 `planner.weather` 的閉包一起加入，`validator` 與網路模組仍禁止）、CL-WX-7（`SegmentTowns` 保留契約 2 的每段端點只供核對，不保留路線幾何，不出現在任何輸出；確認 Executor 的讀法）；WX-1 不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續三）。** 由 Design Authority 依 WX-3（#66）的 C-1、C-2、C-4 寫定（orch-default §7 P6；實作 `fe940a4`，父 commit `fc4d5d9`；worklog `docs/governance/records/worklog/issue-66.md`，`8dcf0b9`，第 8.1 節）。本 DA 以 `git show` 讀了 `planner/llm/prompts.py`、`experiments/e2/prompts.py`、`groups.py`、`transport.py` 的匯入與 `prompts.py` 中各 schema 的用途，以及 `fe940a4` 的 `plan/validate.py` 中 Evidence 的檢查。三條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**WX-3 在 R1 之前不需要 correction**。C-2 另在第一階段紀錄追加 R-S9（`decision-20261128-spec-e2-phase-acceptance.md` 的追加段）。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-8 | WX-3 的「檔」列（既有測試可以更新的三類）；CL-SRC-13 的原則 | **四處既有斷言（C-1）：在契約內。** WX-3 的「檔」列寫了三類可以更新的既有測試，但那是例舉：本 Ticket 範圍 (3)、(4) 要加入的 `R3_*` 模板、新的文字常數、`R3_ALERT_IN_RANGE` 中否定用法的「警特報」、`R3_AREA_UNMAPPED` 的指引，正是這四處斷言所列舉的東西，不改就不可能完成範圍。依 CL-SRC-13 的同一原則（原有的項目全部保留、只加上範圍內的新項目、斷言仍然精確）延伸是允許的。R1 以 worklog 第 8.1 節與 diff 核對：沒有其他被刪除或放寬的斷言；「警特報」允許出現的句子只多了 DD-WX-13 的那一句，而且那一句是否定的說法 |
| CL-WX-9 | 第一階段紀錄 R-S1、R-S2、R-S7；`planner/llm/prompts.py`；WX-3 範圍 (3)；E2 的 A1、A2、A3 | **由表導出的輸入 schema（C-2）：第一階段的凍結仍然成立。** (1) **凍結的是什麼**：R-S1 凍結兩個 `prompts.py` 的位元組與四個設定值，目的是送給模型的內容在兩階段之間不變。`planner/llm/prompts.py` 的 `*_INPUT_SCHEMA` 是送出前核對 payload 的本機檢查，不在任何 system prompt 中（system prompt 只嵌入 `*_OUTPUT_SCHEMA`，該檔第 233、251、272 行）；`REPLAN_INPUT_SCHEMA`、`EXPLAIN_INPUT_SCHEMA` 多了 `R3_AREA_UNMAPPED` 是 WX-3 的 D-9 變更（`plan/tables.py`）的必然結果，不改變送給模型的提示；沒有它，含 `R3_AREA_UNMAPPED` 的重新規劃與說明會被本機擋下。所以 R-S1、R-S2 都成立，提示雜湊的測試也照舊。(2) **E2**：A1、A2 的提示與任務說明完全在 `experiments/e2/prompts.py` 中，它只匯入標準函式庫（`json`、`collections.abc`），不依賴產品的任何 schema，所以不受影響；`groups.py`、`transport.py` 只取用產品的 `privacy`、`transport`、`budget`。A3 使用產品的 `planner/llm/prompts.py`：它的 system prompt 嵌入 `*_OUTPUT_SCHEMA`，而輸出 schema 由 `plan.schema` 的常數組成——worklog 記錄每個 system prompt 與輸出 schema 的雜湊都不變，R1 以 `fc4d5d9` 與 `fe940a4` 兩個 commit 的 `git archive` 匯出分別匯入 `moto_copilot.planner.llm.prompts`，比較三個 system prompt 字串與三個 `*_OUTPUT_SCHEMA` 的 SHA-256，核對這項主張。(3) **凍結的指紋**：EF-6 記錄檔的位元組；`plan/tables.py`、`plan/schema.py` 的差異在第二階段依 R-S7 對應到 WX-3。兩個 `prompts.py` 的位元組不變。(4) **缺口與補上的檢查**：只核對 `prompts.py` 的位元組，不能發現「其他模組的 D-9 變更經由匯入改變送給模型的文字」這類變化。為此在第一階段紀錄追加 **R-S9**（見該紀錄），WX-3 以外不需要修改任何檔 |
| CL-WX-10 | WX-3 範圍 (7)；SPEC-001 6 的 `EV-AREA`（`snapshot`）；V-7；CL-WX-3；WX-4 | **`EV-AREA` 的 `source_type`（C-4）：在契約內。** WX-3 的範圍只要求 `EV-AREA` 經 Evidence 的檢查與 TL-5（Snapshot Mode 不得有 `live_api`）。`plan/validate.py` 的既有做法是只對 `EV-ETA`、`EV-PROFILE` 禁止 `live_api`（V-7），其他本機資料（例如 `EV-STATION`）也沒有依代號限制來源種類，所以 `EV-AREA` 沒有限制與既有的規則一致，不在 WX-3 之內加嚴。保證來自建立端：**WX-4 的 `build_rule3_input` 只接受 `source_type = snapshot` 的 `area_evidence`**（CL-WX-3：`snapshot_at` 是取得日期、`version` 是快照的 SHA-256），其他值拒絕；WX-4 的 AC 增加 (12)：`area_evidence` 的 `source_type` 不是 `snapshot` 時拒絕 |

Decision: CL-WX-8（四處既有斷言依 CL-SRC-13 的原則延伸，在契約內）、CL-WX-9（由表導出的輸入 schema 不是送給模型的內容，第一階段的凍結成立；A1、A2 不依賴產品的 schema；第一階段紀錄追加 R-S9）、CL-WX-10（`EV-AREA` 不依代號限制來源種類與既有做法一致；由 WX-4 只接受 `snapshot`）；WX-3 不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續四）。** 由 Design Authority 依 WX-2（#65）的 C-1、C-2、C-6、C-8 寫定（orch-default §7 P6；實作 `8f7c3ef`，父 commit `cd3a99b`；worklog `docs/governance/records/worklog/issue-65.md`，`f89e3b7`）。本 DA 沒有讀原始的 ZIP。三條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義；**WX-2 在 R1 之前不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-11 | 第 6.2 節 WX-2 的範圍（`convert_boundaries` 的參數）；CL-WX-3 | **`raw_sha256` 由轉換器計算（C-1）：確認。** CL-WX-3 把 `raw_sha256` 列在呼叫者給的值中，但它就是輸入位元組的 SHA-256；由 `convert_boundaries` 自己以 `zip_bytes` 計算，不可能與實際讀到的內容不一致，比由呼叫者傳入更嚴格。WX-2 的簽名照第 6.2 節（沒有 `raw_sha256` 參數）。W-RTE-TOWN-CONVERT 仍在呼叫之前核對原檔的 SHA-256 等於 W-RTE-TOWN-FETCH 的紀錄（`c5dc6c0f…d9dd`），並核對輸出的 `source.raw_sha256` 是同一個值 |
| CL-WX-12 | 第 7 節 W-RTE-TOWN-CONVERT；CL-WX-1 (4)、CL-WX-2 (4)、CL-WX-4 (4)、CL-WX-5 (4)；CL-SRC-27 | **W-RTE-TOWN-CONVERT 的規則（C-2、C-8）。** (1) **被拒絕時**：`convert_boundaries` 或 `load_town_areas` 拒絕真實檔時，停止並 route 至 DA；worklog 只記錄固定的拒絕原因（沒有座標、代號或名稱）；**不放寬任何規則、不修改 WX-1、WX-2 的程式、不手動改寫檔案**。規則的修改由 DA 以 clarification 決定（之後是 D-9 的錯誤修正，R-S2 (a)）。(2) **開始之前**：WX-1、WX-2 都已以 independent audit 結案；程式以 CL-SRC-27 的做法從 HEAD 的 `git archive` 匯出載入，worklog 記錄匯出的 commit 與 `moto_copilot` 模組的載入位置。除此之外不需要其他準備。(3) **增加的核對**（C-8，離線，只記錄計數與「成立／不成立」）：每個 `county_code` 在全部鄉鎮中只對應一個 `county_name`，每個 `county_name` 也只對應一個 `county_code`；不成立時停止並 route 至 DA（CL-WX-5 以 `county_name` 查暮光終，DD-WX-9 的縣市路徑以 `county_code` 查預報，兩者必須一致）。不在 WX-2 的程式中加這項檢查（CL-WX-2 (2) 沒有要求；放在一次性的轉換紀錄即可）。(4) 第 7 節與 CL-WX-1 (4)、CL-WX-2 (4)、CL-WX-4 (4)、CL-WX-5 (4) 的其他核對照舊；W-SRC-PROBE-2 已完成（CL-WX-2 (4)(c) 可以在同一次進行） |
| CL-WX-13 | 第 6.2 節 WX-2（ZIP 的讀取）；W-RTE-TOWN-CONVERT | **沒有解壓縮大小的上限（C-6）：在契約內。** `convert_boundaries` 只用於一個已知的公開檔：W-RTE-TOWN-CONVERT 在呼叫之前核對它的 SHA-256，所以輸入不是不受信任的任意檔，上限不是必要的保護。之後若要轉換其他檔（例如新版本的界線檔），先由 DA 決定（屆時一併決定是否加上限）；在那之前不以其他檔呼叫它 |

Decision: CL-WX-11（`raw_sha256` 由轉換器以輸入位元組計算，確認）、CL-WX-12（W-RTE-TOWN-CONVERT 被拒絕時停止並 route 至 DA、不放寬；開始前 WX-1、WX-2 結案並從 HEAD 匯出載入；增加縣市代號與名稱一對一的核對）、CL-WX-13（沒有解壓縮上限在契約內，只用於核對過雜湊的已知檔）；WX-2 不需要 correction；沒有 escalation。

**Clarification（2026-11-28，續五）。** 由 Design Authority 依 WX-4（#67）的 Q-67-1、C-4、C-6 寫定（orch-default §7 P6；實作 `4a70acd`，父 commit `8242198`；worklog `docs/governance/records/worklog/issue-67.md`，`01a4649`）。本 DA 讀了 `planner/evaluate.py` 中規則 1、2 的 `eta_unknown_detail` 的計算（`evaluate_round` 中 `detail = eta_unknown_detail(header, categories, segments)`，只在 ETA 是 `unknown` 時計算）與既有測試中建立 `Rule3Context` 的方式（`tests/test_planner_pln2.py` 以七個位置參數、`tests/test_app_backend.py` 以關鍵字）。三條都是 clarification（治理 §5.3 type 2），不改變 accepted 語義（DD-WX-13 的模板與 SPEC-PLN EV-7 的細節都不變）。**WX-4 在 R1 之前需要 correction**（CL-WX-14 的 K-1～K-4），範圍擴大到兩個 WX-3 已結案的檔中各一處；不需要新的 Ticket 或 Issue。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-14 | DD-WX-13（`R3_ETA_UNKNOWN` 與 `R1_ETA_UNKNOWN` 共用模板）；SPEC-PLN TL-4、EV-7；WX-3 範圍 (5)、(6)；WX-4 範圍 (2) 與「檔」列；第一階段紀錄 R-S2 (b)、R-S9 | **Q-67-1：採用 (A)，細節由評估傳入 `Rule3Context`。** (1) **理由**：`{eta_unknown_detail}` 是評估已經為規則 1、2 計算的同一個值；由同一處傳給規則 3，三條規則的文字一致，提供者不需要配速表。(B) 會使提供者重算一個評估已有的值，而且改變 §6.4 的簽名；(C) 會改變 DD-WX-13 已定的文字並使規則 3 的說明比規則 1、2 少。(2) **怎麼做**：不重開 #66，也不另開 Ticket——**擴大 #67 的範圍**到下列兩處（WX-4 的「檔」列加入 `src/moto_copilot/planner/types.py` 與 `src/moto_copilot/planner/evaluate.py`，只限 K-1、K-2 所述），因為這兩處只是為 WX-4 的提供者把一個既有的值交出去，與 WX-4 的 audit 一起核對最直接。它屬第一階段紀錄 R-S2 (b) 的 D-9 項目（W-VAL-R3），本條就是列出檔案的 derivation；第二階段比較時，這兩個檔的差異對應到 #67。(3) **K-1**（`planner/types.py`）：`Rule3Context` 在最後加一個欄位 `eta_unknown_detail: str \| None = None`（有預設值，既有的位置參數與關鍵字建立方式都不變）；`__post_init__` 核對：是 `None` 或沒有控制字元的非空字串；`eta_header["status"]` 是 `ok` 時必須是 `None`。`repr` 照既有規則（不列出內容也可以）。(4) **K-2**（`planner/evaluate.py`）：`_rule3` 建立 `Rule3Context` 時傳入 `evaluate_round` 已算出的 `detail`（ETA 是 `ok` 時是 `None`）；不另外計算、不改其他規則。(5) **K-3**（`planner/rule3_provider.py`）：ETA 是 `unknown` 時，結果是 UNKNOWN、`R3_ETA_UNKNOWN`、`UPSTREAM_UNKNOWN`，文字是 DD-WX-13 的模板填入 `context.eta_unknown_detail`；它是 `None`（呼叫者沒有提供）時 `evaluate` 以固定訊息的 `ValueError` 拒絕（fail closed，不以空的細節或其他文字代替）。移除目前的暫時拒絕。`weather` 的 `ETA_UNKNOWN` 路段照舊。(6) **K-4**（測試，只加在 `tests/test_planner_rule3_provider.py`，必要時 `tests/test_planner_weather.py`）：經 `evaluate_round` 的端到端：ETA unknown 時規則 3 是 `R3_ETA_UNKNOWN`，文字中的細節與規則 1 的完全相同；`Rule3Context` 的新核對各一例（型別、控制字元、`ok` 時不是 `None`）；直接呼叫提供者而細節是 `None` 時拒絕；既有的 `Rule3Context` 建立方式不變（既有測試不改）；突變至少涵蓋「`_rule3` 不傳細節」「提供者以其他文字代替細節」「`ok` 時接受非 `None`」。(7) **R-S9 適用**：`planner/types.py` 在 `planner/llm` 的匯入閉包中，#67 的 R1 以 R-S9 (a) 的做法（`8242198` 與 correction commit 各自的 `git archive` 匯出）核對三個 system prompt 與三個 `*_OUTPUT_SCHEMA` 的 SHA-256 不變。(8) E2 的檔與既有的 E2 測試不變（`experiments/e2/` 不建立 `Rule3Context`） |
| CL-WX-15 | DD-WX-13 的 `EV-FORECAST` `coverage`；DD-WX-6；CL-SRC-25 (3)；WX-4 的高風險類別；CL-WX-5；DD-WX-8 | **C-4 與 C-6：確認。** (1) **C-4**：`coverage` 描述的是預報資料本身（DD-WX-13「預報涵蓋 {start}–{end}；預報時段 {h} 小時一筆」，SPEC-001 7.13 第 7 項的涵蓋區間與時段長度），所以 `{h}` 是所用資料集的時段長度（3、12，以「、」連接），不是某一個較短的第一個時段的實際長度；個別時段的實際長度在 WeatherSegment 的 `forecast_resolution_h`（DD-WX-6 取採用時段中最大的實際長度）。時刻寫成 `YYYY-MM-DD HH:MM`（`+08:00` 的當地時間，時段的起訖都在整點，不需要捨入）是正確的讀法。(2) **C-6**：第 6.4 節的高風險類別寫了 H-4、H-3，但 CL-WX-5 之後 WX-4 的 `dusk_county_names` 讀路段的端點座標，`SegmentTowns` 也帶契約 2 的端點（CL-WX-7），所以 **H-2（判定 3.2）也適用於 WX-4**；本條把它加入。Executor 已依 DD-WX-8 測試隱私的條件，所以不需要額外的修改；#67 的 R1 照 H-2 的最低核對範圍（`decision-20261117-high-risk-categories.md` 第 5 節）核對輸出、錯誤訊息、`repr` 與 log 沒有座標 |

Decision: CL-WX-14（Q-67-1 採 (A)：`Rule3Context` 加有預設值的 `eta_unknown_detail`，由 `evaluate._rule3` 傳入規則 1、2 已算出的同一個值；擴大 #67 的範圍到 `planner/types.py`、`planner/evaluate.py` 各一處，K-1～K-4 的 correction，R1 做 R-S9 (a)；不需要新的 Ticket 或 Issue）、CL-WX-15（`{h}` 是資料集的時段長度、時刻 `YYYY-MM-DD HH:MM` 正確；H-2 適用於 WX-4，R1 照它的最低核對）；沒有 escalation。

**Clarification（2026-11-28，續六）。** 由 Design Authority 依 WX-5（#68）的 C-1 寫定（orch-default §7 P6；實作 `cb07ce9`，父 commit `88286d5`；worklog `docs/governance/records/worklog/issue-68.md`，`c0d53f8`）。C-2、C-3 約束第二階段的 work items，寫在 `derivation-e2-stage2-data.md` 的 CL-S2-8、CL-S2-9。Clarification（治理 §5.3 type 2），不改變 accepted 語義；**WX-5 在 R1 之前不需要 correction**。

| ID | 適用 | 內容 |
| --- | --- | --- |
| CL-WX-16 | SPEC-E2 RN-6；WX-5 範圍 (2)、(3) 與 AC(3) | **RN-6 的讀法（C-1）：在契約內。** 每一次 `run`（合成的也一樣）都要求每題的凍結資料檔有可用的 `weather`（`check_weather` 在任何 transport 呼叫之前），因為 A2 的 T7 與 A3 的提供者都讀它；合成的執行仍可使用呼叫者給的合成提供者，`real` 的凍結清單只接受 `product_rule3_input`。這比 RN-6 的原文（「沒有產品提供者時拒絕 `real`」）嚴格，方向是 fail closed，不改變 A1、A2、A3 的公平（三組讀同一個凍結資料檔）。合成的端到端測試因此必須帶合成的 `weather`，這是 WX-5 AC(2) 的範圍 |

## 16. SPEC-WX 的 Spec 層級驗收：補充與 SIA 的指示（2026-11-28）

由 Design Authority 在 SPEC-WX 的 SIA 之前寫定。第 9 節的 SWX-AC1～AC6 是 CL-WX-1～CL-WX-16 之前寫的：它們仍然適用，但不涵蓋 CL-WX-5 移入 WX-4 的暮光終縣市、CL-WX-14 擴大到 `planner/types.py`、`planner/evaluate.py` 的變更、WX-2 與兩個 Lightweight 項目的轉換紀錄，以及 R-S9。本節加上 SWX-AC7～AC14，並更正兩處讀法；不改變任何 Ticket 的 AC，也不改變 accepted 語義。**SPEC-WX 的 SIA 範圍＝SWX-AC1～AC14**。

### 16.1 第 9 節的讀法

- **SWX-AC4** 的「EF-6 的每個差異都在第 4 節第 4 項的清單中」讀作：該清單**加上** CL-WX-14 所加的 `src/moto_copilot/planner/types.py`、`src/moto_copilot/planner/evaluate.py`（#67），以及 CL-WX-6 的模組邊界；第 4 節第 4 項本身不改。
- **SWX-AC2** 的「同一組輸入在 E2 的 A3 與 A2 的 T7 得到相同的逐段值」以 WX-5 的合成端到端測試核對（WX-5 AC(2)），不以真實資料核對。

### 16.2 增加的 Spec 層級 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SWX-AC7 | **暮光終的縣市**（CL-WX-5）：`dusk_county_names` 以 WX-1 的 `locate` 定位路線終點，`dusk_for_route` 接到 SPEC-SRC 的 `dusk_for`；邊界上多個縣市取最早、任一沒有值是 UNKNOWN、對應失敗是 `NO_SOURCE`，規則 1 因此是 UNKNOWN 而不是 PASS | 測試（WX-4 AC(9)～(11)） |
| SWX-AC8 | **ETA 不明的細節**（CL-WX-14）：`Rule3Context.eta_unknown_detail` 由 `evaluate._rule3` 傳入規則 1、2 已算出的同一個值；規則 3 的 `R3_ETA_UNKNOWN` 文字與規則 1 的細節逐字相同；細節是 `None` 時提供者拒絕；既有的 `Rule3Context` 建立方式不變 | 測試；diff |
| SWX-AC9 | **Schema 與評估**（WX-3、CL-WX-8～10）：WeatherSegment 的十個欄位與檢查；`R3_AREA_UNMAPPED` 與 `EV-AREA` 在表中；評估的交叉核對（範圍、狀態、抵達時間）不一致時不輸出候選；`EV-AREA` 由 WX-4 只接受 `snapshot` | 測試 |
| SWX-AC10 | **界線檔的轉換**（WX-2、CL-WX-1～4、CL-WX-11～13）：只讀一組 `TOWN_MOI_[0-9]{7}`，其他組記在 `source.ignored_layers`；代號欄位與語法；自己的 `.cpg` 只接受 UTF-8；`.prj` 的判定；座標的範圍只有經緯度的界限；`raw_sha256` 由輸入計算；`source` 的字串（含 `license`） | 測試；程式閱讀 |
| SWX-AC11 | **真實資料的紀錄**（W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT）：下載的檔（SHA-256 `c5dc6c0f…d9dd`）與快照（`town-areas-20261128.json`，SHA-256 `4cb2270d…fb77`，repo 外）的紀錄一致；CL-WX-1 (4)、CL-WX-2 (4)（含南投縣的鄉鎮代號核對）、CL-WX-4 (4)、CL-WX-5 (4)、CL-WX-12 (3) 的核對都有紀錄；紀錄中沒有座標、代號或名稱以外的禁止內容 | worklogs；audit records |
| SWX-AC12 | **E2 的接線**（WX-5、CL-WX-16）：T7 只以 `tools.py` 的工具定義加入；`RESERVED_TOOLS` 只剩 `T8`；`bank.py` 以標準函式庫核對 `weather` 的結構、不匯入產品的模組；`check_weather` 在任何 transport 呼叫之前；`real` 的凍結清單只接受 `product_rule3_input`；Oracle 的匯入閉包不變 | 測試；AST |
| SWX-AC13 | **第一階段的凍結**（R-S1、R-S2、R-S9）：兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py` 自 `7519dff` 起不變；`7519dff..<subject>` 中 SPEC-WX 的 EF-6 差異都對應到 WX-1～WX-5；R-S9 的比較在 `7519dff` 與 subject 之間成立（產品的三個 system prompt 與三個 `*_OUTPUT_SCHEMA`、A1／A2 的 system 文字與任務說明、T1～T6 的工具定義相同；只多了 T7） | diff；`git archive` 匯出的比較 |
| SWX-AC14 | **隱私**（DD-WX-8、CL-WX-7、CL-WX-15 的 H-2）：WeatherSegment、RuleResult、Evidence、T7 的輸出、錯誤訊息、`repr` 與 log 沒有座標、鄉鎮或縣市（`EV-DUSK` 的縣市名稱依 CL-WX-5 (6) 允許）；`SegmentTowns` 只保留契約 2 的端點並只用於核對 | 測試；程式閱讀 |

### 16.3 已知不涵蓋、SIA 不得記為已涵蓋

- **E2 的任何真實資料的結果**：W-E2-WX、W-E2-DATA-RUN、W-E2-TOWN-RUN、W-E2-BANK、W-E2-FREEZE（尚未完成）；**CL-S2-8 在 W-E2-FREEZE 時的 `check_weather` 核對**與 CL-S2-9 的 `rule3_table` 一致性核對（屬第二階段）。
- 產品中以真實預報與真實路線的端到端判定、Live Mode、介面的天氣顯示與 `app` 的提供者接線（TI-WX-APP、W-APP-WX）；AB-1、AB-5 的 PASS。
- 對應的參數沒有驗證：補點 100 m、最近鄉鎮 200 m、邊界 1 m 都是本專題自訂的值（DD-WX-1、DD-WX-2）。
- 鄉鎮代號與氣象署 `Geocode` 的對應只在南投縣核對（CL-WX-2 (4)(c)）；臺中市、嘉義縣、嘉義市在 W-E2-WX 時才核對。
- 被忽略的 `Town_Majia_Sanhe` 區域的影響以 CL-WX-1 (4) 的計數記錄；之後是否合併（TI-WX-LAYER）不在本 Spec。
- 鄉鎮快照是否進 git（TI-WX-GIT）；真實界線檔上的耗時（TI-WX-PERF、TI-64-1）只有紀錄。
- 可判定規則 3 的預報期間（CL-SRC-30、TI-SRC-HORIZON，屬 SPEC-SRC 與 W-DOC-FINAL）。
- 降雨機率的準確度；規則 3 的門檻是否合適（它是本專題的策略，不是被驗證的事實）。

### 16.4 給 SIA reviewer 的指示

| ID | 指示 |
| --- | --- |
| D1 | 以 run record §8.1 與每張 Ticket 的 audit record 核對 SWX-AC1（#64～#68，含 #67 的 correction 與 CL-WX-14 的範圍擴大）；Ticket 的 R1 已審的範圍不重開，除非有新的整合層級證據 |
| D2 | **CL 的落實**：逐條核對 CL-WX-1～CL-WX-16 中要求程式行為的條文在最終 subject 上成立；只要求紀錄的條文（例如 CL-WX-1 (4)、CL-WX-2 (4)、CL-WX-5 (4)、CL-WX-12 (3)）核對紀錄存在 |
| D3 | **整合**：在合成資料上跑一次完整的鏈：合成路線 → `segment_route` → `map_segments` → `build_rule3_input` → `evaluate_round`（含 ETA unknown 與 `AREA_UNMAPPED` 的路徑）→ PlanResult 的 Schema；同一組輸入經 WX-5 的 `product_rule3_input` 與 T7；`dusk_for_route` 的輸出經規則 1 |
| D4 | **匯入邊界**：`validator/rule3.py` 仍只有標準函式庫；`planner/weather.py` 的閉包不含 CL-WX-6 (3) 的禁止項目；`town_oracle.py`（SPEC-E2 的資料工具，非本 Spec）不在判定內；Oracle 的閉包不變 |
| D5 | **凍結**：以 `git diff --name-only 7519dff <subject> -- src/moto_copilot experiments/e2` 列出 EF-6 的差異並逐一對應到 SPEC-WX 或 SPEC-SRC 已結案的 Ticket；以 `7519dff` 與 subject 的 `git archive` 匯出執行 SWX-AC13 的 R-S9 比較（`python -I`，`sys.path` 只加匯出的 `src` 與 `experiments/e2`）；不執行 `experiments/` 下的腳本作為程式，只匯入模組比較常數 |
| D6 | **真實資料的紀錄**：以 worklog 與 audit records 核對 SWX-AC11；需要時可以唯讀 `../src-boundary-raw/` 中的公開檔重算雜湊（不讀出內容、不寫進 record）；不讀 `data/`、`.env` |
| D7 | **隱私**：以合成座標的字串搜尋所有輸出路徑（SWX-AC14）；確認 worklogs 與 audit records 沒有座標 |
| D8 | 完整 pytest 在 LF 的 checkout 中執行（`git -c core.autocrlf=false worktree add`；TI-E2-EOL-1）；agy 不能執行時由派工者提供 |
| D9 | 第 16.3 節的項目不得記為已涵蓋；NOT VERIFIED 的項目照原樣記錄，不以合成的結果代替 |

Decision: SPEC-WX 的 Spec 層級驗收補上 SWX-AC7～AC14（暮光終的縣市、ETA 不明的細節、Schema 與評估、界線檔的轉換、真實資料的紀錄、E2 的接線、第一階段的凍結與 R-S9、隱私），第 9 節的 SWX-AC2、AC4 依 CL-WX-14 與 WX-5 改讀；已知不涵蓋的清單（含 E2 的真實資料結果與 CL-S2-8 的凍結時核對）；SIA 的指示 D1～D9；不改變 accepted 語義；沒有 escalation。
