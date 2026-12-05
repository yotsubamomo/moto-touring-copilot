# Derivation record — SPEC-CONF：正式入口的設定與元件、路線解析、依路線綁定的工具與逐段天氣、產品的 Planner、折返位置 CLI（F3）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-conf`（v1，2026-12-03） |
| Spec | **SPEC-CONF v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets CONF-1～CONF-7＋第 9 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 331）；`derivation-oc1-remaining.md` 第 2.1 節 F3 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受） |
| 程式基線 | HEAD `dd01eb0`（KB-2 #78 已 commit，R1 與結案未完成；`history/` 只有 ING-1 的 `reading.py`、`ledger.py`；ING-2、ING-3 尚未開始；`src/moto_copilot/product/` 不存在；`src/moto_copilot/kb/content/` 不存在） |
| Lane | **Formal**（CONF-1～CONF-7；第 3 節）。沒有 Lightweight 項目：真實檔案的組裝屬 W-LIVE-2（第 7 節） |
| **結論** | 在 OC-1 boundary 內；**本 record 不改變 accepted 語義**。新程式放在新的套件 `src/moto_copilot/product/`，**重用** SPEC-APP 的頁面與後端介面、SPEC-PLN 的 `planner.run` 與 `LlmPlanner`、SPEC-SRC v2／SPEC-WX 的預報、暮光終、加油站、路況與規則 3 的提供者、SPEC-RTE 的 `routing.get_route` 與 `routes.towns`、SPEC-KB 的詞彙表與知識庫、SPEC-ING 的保存區。**發現一個既有設計的缺口**：產品的 `PlanContext` 在 UNDERSTAND 之前建立，而暮光終、加油站、路況與規則 3 的輸入要等路線解析之後才知道（E2 的 A3 因題目的路線已知而沒有遇到）；以 `PlanContext` 的新選填欄位 `route_tools` 在路線解析之後、路線準備之前綁定（DD-CONF-10），這是 Algorithm 1 第 08 行的「取得」在路線之後執行的確定性實作，**不是** PLANNER_ACQUIRE（W-PLN-ACQ 仍未做，R-1）。核心 5 張（CONF-1～CONF-5）＋可放掉的 2 張（CONF-6＝W-TGPX-TURN，R-2；CONF-7＝新路線的請求，R-3），各附放掉時的揭露文字。CONF-2 現在就 implementation-ready；其他依第 10 節的依賴。給 acceptor 的問題 3 題（Q-CONF-1、Q-CONF-2 D-19 不適用；Q-CONF-3 D-19 適用）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 AB-1：「在 Streamlit 上，以一條來回行程完成 ①–⑧ 的端到端流程……介面呈現狀態與來源」；證據含「外部 API 不可用時，Snapshot Mode 的結果須標示為 snapshot，不得記為真實資料的執行」。本 Spec 負責**接線**；實際執行屬 W-LIVE-2。
- OC-1 AB-5：「FR4：依抵達時間查氣象署預報與民用暮光終；規則 3 的範圍依 2026-11-15 定案」。本 Spec 負責**產品端**（正式入口實際以預報快照判定規則 3、以暮光終表判定規則 1）；真實授權碼的回應紀錄屬 W-LIVE-2。
- OC-1 AB-8：「FR7：Profile 區塊與三個畫面……」；本 Spec 負責**天氣部分**（DELTA §10、CR-C5、CR-C6）。
- OC-1 AB-2（FR1 的語意；正式入口以詞彙表解析行程描述）、AB-10（NFR1 每個機率可追溯到工具輸出；NFR2 私有資料不進版控；NFR4 缺漏時 UNKNOWN；NFR5 模擬資料有來源標記）、AB-13。
- OC-1 §2.3（RB-3 憑證；RB-4 付費；RB-7 私有資料）、§3.2（PASS／FAIL／BLOCKED 的語義）、§4.2（Must 不擴張、不恢復 Scope Reduction）。
- `DESIGN.md` §2.1 FR1、FR4、FR5、FR7；§2.2 NFR1～NFR5；§3、§4.2（規則 1～4）、§4.3；§5（資料來源）；§8 Algorithm 1（第 05～08 行、第 23 行）；§9.1（`app/`、Planner、路線、天氣列）；§9.3（捨棄順序）；§12。
- acceptor 的決定：D-3、D-14（氣象署授權碼）、D-19（委任的範圍與例外）、D-23（公開路線與地標）、D-24（一般的 Profile 值）、D-31（規則 3 一次一個縣市）、D-35（金鑰的提供方式的前例）、D-37（繼續做 OC-1 的未完成項目）、D-38（12/16 之前 Final Handover）、D-39（12/12 功能截止；E1、E2 的凍結檔不修改）。

## 2. Spec 的內容（引用）

- **SPEC-APP v1**（`derivation-spec-app.md`）：DD-APP-1～DD-APP-7、BE-1～BE-5、FI-1～FI-7、SS-\*、PG-\*、RS-\*（特別是 RS-3、RS-8、RS-11、RS-14）、ER-1～ER-4、HT-1～HT-4、§4.10 的固定文字、§6.0 的 E-1～E-9；CL-APP-1、CL-APP-11、CL-APP-13、CL-APP-18、CL-APP-19、CL-APP-20、CL-APP-21；`decision-20261126-spec-app-phase-acceptance.md` 第 6 節的 TI-APP-CONF-1、TI-APP-ERR-2、TI-APP-PAGEDOC-1、TI-APP-TEST-1、R-39-CONF-1、R-42-CONF-1；`decision-20261121-issue41-qda.md` 的 C-3（公路進入端名稱）；`decision-20261121-issue40-qda.md` §7 的 OBS-3。
- **SPEC-PLN**：`planner/run.py` 的 `PlanContext`、`start_plan`、`continue_plan`、RN-1、RN-2、`_resolve`（DD-PLN-5：resolver 的例外是 `routing_unavailable`）；`planner/types.py` 的 PD-INJ（`ResolvedRoute`、`PaceInputs`）、TL-1～TL-5（`DuskInput`、`StationInputs`、`RoadEventsInput`、`Rule3Input`、`check_tool_evidence`）；`planner/profile.py` 的 PD-PRO（`RiderProfile`）、PD-VOC（`PlaceVocabulary`）、CL-PLN-12、CL-PLN-13 (3)；`planner/llm/` 的 LM-3、LM-4、LM-7、LM-11、CL-PLN-19、CL-PLN-20、R-37-LIVE-1；`planner/assemble.py` 的 AS-6（`EV-ROUTE`）。
- **SPEC-SRC v2、SPEC-WX**：`sources.forecast`（`ForecastSnapshot`、`snapshot_from_json`、`read_snapshot`）、`sources.dusk`（`table_from_json`、`read_table`、`dusk_for`、`no_source`）、`sources.stations`（`read_snapshot`、`station_inputs`；追蹤中的 `sources/snapshots/stations-cpc-20261128.json`）、`sources.road_events`（`parse_scenario`、`events_for`、`no_source`）；`planner.weather`（`dusk_county_names`、`dusk_for_route`、`segment_weather`）、`planner.rule3_provider`（`make_forecast_evidence`、`build_rule3_input`）；`routes.towns`（`load_town_areas`、`map_segments`）、`routes.segmenting.segment_route`；DD-WX-\*、CL-WX-5、CL-WX-14；`decision-20261128-ti-src-horizon-ui-owner.md` 第 2 節第 2 項（TI-SRC-HORIZON 的介面部分）；TI-WX-APP。
- **SPEC-RTE／SPEC-R1**：`routing.get_route`、`EngineRouteRequest`、`TargetGpxRequest`、`SnapshotStore`、`request_key`（CL-R1-2、CL-R1-5）、Snapshot Mode 的選取、30 天的重用；`routing.ValhallaClient`；SPEC-001 7.11（公路目的地的折返）。
- **SPEC-KB v1**（`derivation-spec-kb.md`）：DD-KB-4（詞彙表檔不含座標）、DD-KB-6（`PlanContext.knowledge`，`None` 時與之前相同）、`kb.store.load_kb`、`kb.vocabulary.load_vocabulary`；TI-KB-CONF、TI-KB-ANCHOR。
- **SPEC-ING v1**（`derivation-spec-ing.md`）：DD-ING-8（保存區的位置由呼叫者提供）、DD-ING-10（`ProfileStore.tracks`）、DD-ING-12（BE-1 的 `profile_store()`）；TI-ING-CONF。
- **UI**：`docs/ui/UI_CR01_DELTA.md` §4（CR-B1、CR-B7）、§6（CR-R1～CR-R4）、§8、§10（來回行程的天氣，方案 A）、§11.1 的 CR-C5、CR-C6、§12 的元件對照；UI-0 Skeleton 中已經 acceptor UI Delta Review 的天氣表文字（`app/ui0_texts.py` 的 `HIGH_RAIN_LABEL`、`OUTBOUND_HIGH_RAIN`、`HIGH_RAIN_CLASSIFICATION_NOTE`；`app/ui0_scenarios.py` 天氣表的欄名；`app/ui0_mock_app.py` 的 `weather_tables`）。
- **授權與出處**：`decision-20261128-doc-lic-qda.md` C-1、C-3、C-5（TI-OSM-ATTR）、C-6、C-7；`decision-20261128-doc-lic2-qda.md` 第 2 項（TI-LIC-UA 不使用像瀏覽器的 User-Agent）；`decision-20261127-issue45-qda.md` 第 3 節（W-TGPX-TURN）。
- `experiments/pln_live/live_check.py` 的 `load_api_key`（已審查的做法，D-35 的前例；產品**不匯入** `experiments`，而是依同樣的規則另寫）。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：Algorithm 1 第 08 行的 PLANNER_ACQUIRE、產品中預報與暮光終的即時取得、第一次規劃的加油（W-PLN-ACQ，R-1）；真實檔案（設定檔、Rider Profile 檔、錨點檔、預報快照、暮光終表、鄉鎮檔、路線快照）的組裝與放置，與 AB-1、AB-5、AB-9 的實際執行（W-LIVE-2）；保存區的建立（W-ING-SEED）；知識庫與詞彙表的內容（W-KB-CONTENT、W-KB-VOCAB）；`DESIGN.md`、`README.md`、`docs/ui/UI_CR01_DELTA.md` 的同步（SPEC-DOC v3）；目標路線 GPX 的介面上傳與介面的折返位置欄位（Should）；跨縣市的規則 3（D-31 已揭露）；即時路況來源（TDX，Should）。

## 3. Lane determination

**Formal。** 多個 execution units 有依賴（第 10 節）；建立新的設計基線：正式入口設定檔與三個資料檔的格式、`PlanContext` 的新欄位與路線之後的工具綁定（SPEC-PLN 的 RN-2 增加一步）、產品的路線解析、天氣表的呈現、產品中付費呼叫的建立方式；並修訂 SPEC-APP 的 DD-APP-3、DD-APP-5、BE-2、FI-6、FI-7、RS-14 與 E-9（SPEC-APP 的產物只能經 DA derivation 與 audit 修改，`decision-20261126-spec-app-phase-acceptance.md` 第 6 節）（Bindings 第 4 節；治理 §3.6-B、C）。

## 4. Boundary determination

1. **在 OC-1 boundary 內。** W-APP-CONF、W-APP-WX、W-PLN-RREQ、產品的 Planner 與 W-TGPX-TURN 都是 `derivation-oc1-remaining.md` 第 2.1 節 F3 列出、`DESIGN.md` §9.1 的 Must 模組（`app/`、Planner、路線、天氣）中尚未完成的部分。不新增 Must；不恢復 Scope Reduction（單一 LLM、沒有 LightGBM、`ETA_safe` 不是 P90、沒有 Google Maps）。
2. **路線之後的工具綁定（DD-CONF-10）。** `DESIGN.md` §8 Algorithm 1 第 05 行解析路線、第 08 行取得預報、暮光終、加油站與路況；E2 的 A3 以題目已知的路線預先建立工具輸入。產品在 UNDERSTAND 之前不知道路線，所以依 Algorithm 1 的順序在路線之後綁定。這是 Algorithm 1 已寫定的順序的實作，不是語義變更；它由主程式以確定性的方式完成，LLM 不選擇工具，所以**不**滿足、也**不**宣稱滿足 PLANNER_ACQUIRE（R-1 的揭露照舊）。
3. **Snapshot Mode 只用既有快照（DD-CONF-9）。** 沒有 CONF-7 時，正式入口固定在 Snapshot Mode、不送出新的路線請求（示範入口 FI-7 的前例）。這是 `derivation-oc1-remaining.md` R-3 的情形；**是否可以只做到這裡屬 acceptor 的 Q-REM-3**，本 Spec 不預設它的答案：CONF-7 是獨立、可以放掉的 Ticket（第 6.7 節），兩種答案下其他 Ticket 都不需要修改。
4. **新的外部請求（CONF-7）。** 對 Nominatim、FOSSGIS Valhalla 送出新的請求之前，必須有節流（TI-RTE-THROTTLE）與 acceptor 決定的識別資訊（TI-LIC-UA，`decision-20261128-doc-lic2-qda.md` 第 2 項）；請求的範圍與網路授權屬 acceptor（D-21 的形式）。**required authority = acceptor**（Q-CONF-2），在回答之前 CONF-7 不開始。
5. **憑證（H-1）。** 產品第一次讀取 Anthropic 金鑰：只讀 `ANTHROPIC_API_KEY` 一個變數，不讀氣象署授權碼（產品不呼叫氣象署，預報由檔案提供）。讀取的方式是 RB-3 的範圍，**required authority = acceptor**（Q-CONF-1）。CONF-5 的測試只用假字串與 `tmp_path` 的檔，不需要授權。
6. **付費（RB-4）。** 產品建立 `SpendAuthorization` 的上限與出處由設定檔提供，數值必須等於 acceptor 授權的子額度的 80% 以下（Bindings m9 RB-4）；W-LIVE-2 的子額度是 Q-REM-4，本 Spec 不決定、不預設。程式**不會**自己產生授權：設定檔沒有 `planner` 一節時 Planner 不就緒，不呼叫 API。
7. **私有資料（H-2，RB-7）。** 設定檔、Rider Profile 檔、錨點檔（可能含出發錨點的座標）、保存區都由呼叫者以路徑提供，產品沒有預設路徑；測試只用 `tmp_path` 與合成資料。真實檔案放在哪裡、讀哪些檔，屬 W-LIVE-2 的 derivation 列出、acceptor 依 RB-7 確認（保存區的位置是 Q-ING-2）。目標路線 GPX 依使用者輸入的路徑讀取（FI-6）：只讀那一個檔、只在規劃期間保存位元組（DD-CONF-8）。
8. **出處（TI-OSM-ATTR）。** 產品顯示由 OpenStreetMap 資料計算的路線時，Evidence 與畫面都標示出處與授權（DD-CONF-13）；repo 外的資料維持不公開（C-6、TI-LIC-PUBLIC）。
9. **E1、E2 的凍結。** 不修改 D-39 的凍結檔（FM-6、`experiments/freeze/`、兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/`）。CONF-3 修改 `planner/run.py`、`types.py`、`assemble.py`（都不在 D-39 的清單；KB-2 也修改了它們）；E2 的重現以凍結 commit 為準（與 TI-KB-E2-VERIFY 相同性質，TI-CONF-E2-VERIFY）。
10. **能確立 boundary。** acceptor 的事項只在憑證的提供方式（Q-CONF-1）、新路線請求的識別與網路（Q-CONF-2）、天氣表的呈現（Q-CONF-3，D-19 適用），以及既有的 Q-REM-3、Q-REM-4；它們不擋 CONF-1～CONF-4。

## 5. DA 決定（SPEC-CONF 的一部分）

| ID | 決定 |
| --- | --- |
| DD-CONF-1 | **模組與匯入。** 新增 `src/moto_copilot/product/`：`__init__.py`（只有模組說明與空的 `__all__`）、`files.py`、`config.py`、`components.py`（CONF-1）、`resolver.py`（CONF-2）、`route_tools.py`（CONF-3）、`keys.py`、`backend.py`（CONF-5）、`__main__.py`（CONF-6）。`product` 可以匯入標準函式庫與 `moto_copilot` 的 `plan`、`planner`（`planner.llm` 只限 `budget`、`transport`、`steps`）、`routing`（`valhalla`、`http_transport` 只限 CONF-7）、`routes`、`sources`（不含 `cwa`）、`kb`、`history`、`pace`；不匯入 `experiments`、`app/` 的任何模組、`logging`，不直接匯入 `anthropic`（只經 `AnthropicTransport` 延後載入）。`planner`、`validator`、`history`、`kb`、`sources`、`routes`、`routing` 不得匯入 `product`。**`app/` 中只有 `app/main.py` 可以匯入 `moto_copilot.product`**（DD-APP-3 的修訂）；`mtc_app` 的模組不匯入 `product`，`import mtc_app.page` 之後 `sys.modules` 沒有 `moto_copilot.product`、`moto_copilot.planner.llm`、`anthropic`（E-9 對 `mtc_app.page` 不變）；`import main` 的同等匯入之後可以有 `moto_copilot.product` 與 `moto_copilot.planner.llm`，但沒有 `anthropic`、`mtc_demo`、`ui0_*`、`experiments`（E-9 對 `app/main.py` 的修訂）。DD-APP-5（`app/` 不讀檔、不讀環境變數或 `.env`、不寫 log）**對 `app/` 不變**：讀檔、讀 `.env` 都只在 `product` |
| DD-CONF-2 | **設定檔**（`product/config.py`）。嚴格 JSON、UTF-8、沒有重複的鍵、鍵集合封閉：`{"format": "moto-app-config/1", "rider_profile": P, "anchors": P, "vocabulary": P, "knowledge": P 或 null, "profile_store": P, "route_snapshots": P, "town_areas": P, "forecast": P, "dusk": P, "road_events": P 或 null, "planner": {"cap_usd": 數, "reference": 字串} 或 null}`。`P` 是非空字串：絕對路徑，或相對於**設定檔所在資料夾**的相對路徑；不展開 `~`、環境變數或萬用字元。`cap_usd` 是大於 0 的有限數；`reference` 是 `docs/governance/records/` 之下的相對路徑字串（只核對樣式，不開檔）。載入只解析與核對，不開啟任何其他檔。任何不符就拒絕整份（`ConfigError`，固定訊息，不含路徑或值）。`AppConfig` 是凍結的 dataclass，`repr` 只有各鍵是否有值。**產品沒有預設的設定檔路徑**：由 `streamlit run app/main.py -- --config <路徑>`（或 CONF-6 的 `--config`）提供；路徑與設定值**不顯示在畫面上**（H-1 第 5 項） |
| DD-CONF-3 | **Rider Profile 檔與錨點檔**（`product/files.py`）。(1) `{"format": "moto-rider-profile/1", "version", "tank_capacity_l", "consumption_l_per_100km", "reserve_pct", "refuel_duration_min", "default_break_interval_min", "default_break_duration_min", "start_anchor": {"ref_id", "name"} 或 null}`，鍵集合封閉，值依 PD-PRO 由 `RiderProfile` 核對（`start_anchor` 是 kind `start_anchor` 的 `PlaceOption`，只有代號與名稱）。(2) `{"format": "moto-anchors/1", "anchors_version": "ANCH-v<N>", "anchors": {ref_id: {"lat": 數, "lon": 數}}}`：`ref_id` 符合 `check_ref_id`；`lat` ∈ [−90, 90]、`lon` ∈ [−180, 180]、有限；每個項目恰好兩個鍵。錨點檔可以含出發錨點的座標，所以**只在呼叫者提供的路徑**，不進 git（TI-KB-ANCHOR 的存放位置＝W-LIVE-2 依 RB-7 列出的明確路徑）。兩者的錯誤都是固定訊息、不含座標或名稱；`repr` 只有計數 |
| DD-CONF-4 | **元件的讀取與就緒**（`product/components.py`，取代 BE-2 的固定值；TI-APP-CONF-1）。`load_components(config, *, now) -> Components` 依序讀取，每一項失敗只使該項不就緒、不讓其他項失敗，例外不外漏（固定的代號）：`profile` ← Rider Profile 檔；`vocabulary` ← `kb.vocabulary.load_vocabulary`，並以 `check_vocabulary_for_profile` 與 Profile 核對（CL-PLN-13 (3)）；`knowledge` ← 有設定時 `kb.store.load_kb`，失敗 → 新的代號 `knowledge`（設定為 null 時 `knowledge = None`、不列為缺少，DD-KB-6）；`pace` ← `history.ProfileStore.open(profile_store)` 與 `current()`（`None`、`StoreBusy`、`StoreInconsistent`、開啟失敗 → 不就緒）；`resolver` ← `SnapshotStore(route_snapshots)` 可以開啟且錨點檔合格；`sources` ← 暮光終表（`sources.dusk.read_table`）、追蹤中的加油站快照（`sources.stations.read_snapshot`，路徑固定為套件內的 `sources/snapshots/stations-cpc-20261128.json`）與路況情境檔（有設定時 `parse_scenario`）；`rule3` ← 預報快照（`sources.forecast.read_snapshot`，必須是 `township`）與鄉鎮檔（`routes.towns.load_town_areas`）；`planner` ← 設定檔的 `planner` 不是 null，且 DD-CONF-14 的金鑰已在環境中（只看是否非空，不讀出值）。BE-3 的代號與顯示名稱不變，**加一個** `knowledge`「說明用的知識庫」，排在 `rule3` 之後。`readiness()` 回傳不就緒的代號（依 BE-3 的順序）；除了 `pace`，其他項在建立後快取；`pace` 每次 `readiness()` 重新核對（Profile 更新之後要能反映，CR-P6）。`vocabulary_names()` 是詞彙表各項的名稱；`profile_summary()` 依 ING-3 的 `summary_from_store`；`margin_basis()` 依目前配速表的表頭 |
| DD-CONF-5 | **配速的提供**（TI-ING-CONF）。每次 `new_context`：`ProfileStore.current()` 取得表頭、類別與列；`tracks(header["trip_ids"])` 取得軌跡；組成 `PaceInputs(header, categories, tracks)`。軌跡以 `(pace_version)` 為鍵快取在後端物件中（只在記憶體）。`StoreBusy`、`StoreInconsistent` 或表的版本在 `readiness()` 之後改變 → `new_context` 拋出固定訊息的 `RuntimeError`，由 ER-1 顯示 TX-APP-INTERNAL（fail closed，不以舊的表規劃）。`profile_summary_from` 只接受 `curv-tercile-<c1>-<c2>`（R-39-CONF-1）：以 `user-` 表的表頭呼叫，任何拒絕都使 `pace` 不就緒 |
| DD-CONF-6 | **詞彙表與知識庫在產品中的使用**（TI-KB-CONF）。`PlanContext.vocabulary` 是 `load_vocabulary` 的 `PlaceVocabulary`；`PlanContext.knowledge` 是 `load_kb` 的 `KnowledgeBase` 或 `None`。介面的出處顯示沿用 KB-2 的 `explanation.citations` 與 RS-6（只隨附加的說明顯示）；**不另外加出處網址的連結**（TI-KB-CONF 的第二部分：citations 已有 `source.url` 文字，連結化不是 AB 的條件，記為不做） |
| DD-CONF-7 | **產品的路線解析**（`product/resolver.py`，W-PLN-RREQ）。`ProductResolver(store: SnapshotStore, anchors, vocabulary, gpx_holder, engine=None)` 是 `PlanContext.resolve_route`：`(route_request, data_mode) -> ResolvedRoute \| RouteFailure`。(1) **目標 GPX**（`target_gpx_ref` 不是 null）：由 `gpx_holder` 取回同一個 SHA-256 的位元組（沒有 → `RouteFailure("target_gpx_invalid")`），`get_route(TargetGpxRequest(trip_type, data=bytes, turnaround_km=route_request["target_gpx_turnaround_km"]))`，`ResolvedRoute(route, None, None)`。(2) **詞彙表的地點**：`origin`、`destination`、`via` 的每一個 `ref_id` 與非 null 的 `entry_ref_id` 都必須在詞彙表中**且**在錨點檔中；任何一個沒有錨點 → `RouteFailure("routing_unavailable")`（不猜測、不查詢）。`definitions` 只含被引用的代號 → `{"lat", "lon"}`（`request_key` 只對它們取指紋，CL-R1-2）。(3) `data_mode == "snapshot"`：`get_route(EngineRouteRequest(...), store=store, snapshot_mode=True)`；`RouteFailure` 原樣回傳（例如 `snapshot_missing`）。(4) `data_mode == "live"`：`engine` 是 None（沒有 CONF-7）→ `RouteFailure("routing_unavailable")`；有 `engine` 時依 DD-CONF-17。(5) `waypoints`：`{"outbound": [{"name": 詞彙表名稱, "lat", "lon"} …依 via 的順序]}`，來回時另有 `"return"` 為反向（與示範的 `DemoResolver` 相同的 WP-1 形式）；`ResolvedRoute(route, store.load(route.snapshot_id), waypoints)`。(6) 公路目的地（`kind = road`）的定位與折返依 SPEC-001 7.11 第 2 項：以 `entry_ref_id` 的錨點作為該公路在請求中的位置；本 resolver 不另外推定折返點（快照中的路線已決定）。(7) 不寫檔（`SnapshotStore` 在 Snapshot Mode 只讀）；不連網；`repr` 只有計數；錯誤不含座標或名稱 |
| DD-CONF-8 | **目標路線 GPX 依路徑讀取**（FI-6、TI-APP-CONF-1、W-TGPX-TURN 的共用部分）。`product.backend.read_target_gpx(path_text) -> FormExtras \| GpxReadError`：去掉前後空白；空字串 → `FormExtras(None, None)`；否則只開啟那一個路徑（不展開 `~`、環境變數或萬用字元；不列出資料夾），超過 50 MB（`history.reading.MAX_FILE_BYTES`）或無法讀取 → `GpxReadError`（表單在 FI-6 的欄位下顯示 TX-CONF-GPX-UNREADABLE，不規劃）；成功 → `target_gpx_ref` 是位元組的 SHA-256（64 個小寫十六進位），`target_gpx_label` 是固定文字 TX-CONF-GPX-LABEL（**不是**檔名）。位元組放在後端的 `gpx_holder`（只在記憶體，以 SHA-256 為鍵，最多保留一份），直到下一次讀取或該 session 的規劃結束（含追問之後的 `continue_plan`）；路徑、檔名不進 `PlanForm`、PlanResult、session state、log 或畫面上的其他位置（`decision-20261118-issue12-ui0.md` §3.3）。讀取在 ER-1 的範圍內（TI-APP-ERR-2） |
| DD-CONF-9 | **Snapshot Mode**（FI-7 的修訂、OBS-3、CR-R3）。後端提供 `live_routing: bool`（沒有 CONF-7 時 False）。`live_routing` 是 False：Snapshot Mode 的開關固定開啟（`value=True, disabled=True`），下方 `st.caption(TX-CONF-SNAPSHOT-ONLY)`；`snapshot_missing` 的路線錯誤之後另以 `st.caption(TX-CONF-SNAPSHOT-ONLY)` 說明（`plan/texts.py` 的 `snapshot_missing` 文字不修改；E2 也使用它）。`live_routing` 是 True（CONF-7 完成而且 acceptor 同意）：開關照 FI-1 可以切換。正式入口在沒有結果時的資料模式標籤（PG-3）依 `live_routing` 顯示「Snapshot Mode」或照舊（OBS-3 的重新檢視：只在固定開啟時改變） |
| DD-CONF-10 | **路線之後的工具綁定**（SPEC-PLN 的修訂；`planner/types.py`、`planner/run.py`）。(1) `types.py` 新增凍結的 `RouteTools(dusk: DuskInput, stations: StationInputs, road_events: RoadEventsInput, rule3: Rule3Input)`（各欄型別核對同 TL-1～TL-4；`repr` 只有各欄的摘要）。(2) `PlanContext` 在 `knowledge` 之後新增**最後一個**欄位 `route_tools: Callable[[ResolvedRoute, PlanForm], RouteTools] \| None = None`（不是 None 時必須 callable）；既有的建立方式全部不變。(3) `run._plan`：`_resolve` 成功之後、`prepare_route` 之前，若 `ctx.route_tools` 不是 None：呼叫一次 `ctx.route_tools(resolved, form)`，結果的型別必須是 `RouteTools`，以 `dataclasses.replace(ctx, dusk=…, stations=…, road_events=…, rule3=…)` 得到新的 `PlanContext`（重新執行 `_check_context`），再執行與 `_check_configuration` 相同的 TL-5（`check_tool_evidence`，依 `form.data_mode`）與 CL-PLN-16 核對；之後的步驟（`prepare_route`、`evidence`、評估、重新規劃、組裝）一律使用新的 `PlanContext`。(4) 呼叫丟出的例外、型別或核對不符**都不是 Outcome**：以固定訊息的例外向上傳（不帶 chained exception、不含值），由呼叫者處理（介面的 ER-1 → TX-APP-INTERNAL）；**不改成** `routing_unavailable`，也不以 UNKNOWN 代替（那會把程式錯誤寫成資料缺漏）。(5) `route_tools` 是 None 時，路徑與現在完全相同（KB-2、E2 A3、示範入口的所有測試不變）。(6) 這一步是確定性的程式，不經過 LLM；它不是 PLANNER_ACQUIRE |
| DD-CONF-11 | **產品的依路線工具**（`product/route_tools.py`）。`ProductRouteTools(components)` 是 DD-CONF-10 的 `route_tools`，對每一個 `(resolved, form)`：(1) `segmented = segment_route(resolved.route, header["category_scheme"])`（目前配速表的分類）；`segment_towns = map_segments(segmented, areas)`。(2) **暮光終**：`dusk_for_route(table, dusk_county_names(areas, route_records), form.plan_date, data_mode="snapshot")`（檔案的資料一律是 `snapshot`，不依路線模式）；`route_records` 是 `segmented` 的路段紀錄。(3) **加油站**：`station_inputs(stations_snapshot, form.plan_date, evidence=True)`。(4) **路況**：設定了情境檔 → `events_for(scenario, resolved.route.route_id, form.plan_date)`；否則 `road_events.no_source()`（規則 4 是 UNKNOWN，計畫狀態最多 `CONDITIONAL`，`DESIGN.md` §4.2 已寫明）。(5) **規則 3**：`build_rule3_input(forecast, segment_towns, forecast_evidence=EV-FORECAST, area_evidence=EV-AREA)`；`EV-FORECAST = make_forecast_evidence(forecast, source_type="snapshot")`；`EV-AREA` 的 `source` 是「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」（與 E2 相同的字串）、`source_type` `snapshot`、`version` 是鄉鎮檔的 SHA-256、`coverage` 是 `plan/texts.py` 的 `TX_EV_AREA_COVERAGE`。預報不涵蓋的鄉鎮或時段由既有的提供者給 UNKNOWN（`R3_AREA_UNMAPPED`、`R3_OUT_OF_COVERAGE`），不補值（NFR4；D-31 跨縣市時同樣是 UNKNOWN）。(6) 產品在 `new_context` 中給 `PlanContext` 的四個固定欄位是**佔位**：`sources.dusk.no_source()`、沒有站點的 `StationInputs`、`road_events.no_source()`、`evaluate` 一被呼叫就丟出固定訊息例外的 `Rule3Input`；它們在 `route_tools` 取代之前不會被 `prepare_route` 或評估使用（CONF-3 的 AC 證明）。(7) 不寫檔、不連網、不讀環境變數；錯誤不含座標、鄉鎮名稱或代號 |
| DD-CONF-12 | **逐段天氣的顯示**（W-APP-WX、TI-WX-APP；取代 RS-14；DELTA §10、CR-C5、CR-C6）。`results.render_weather(candidate, trip_type)`：`weather` 是空的 → 照舊顯示 TX_APP_WEATHER_NONE。不是空的：(1) 依 `in_rule3_range` 分兩組：來回行程「去程」與「回程（規則 3 的範圍：折返點之後的全部回程）」；單向行程「規則 3 的範圍以外」與「最後 20%（規則 3 的範圍）」；每組一個 `st.dataframe`（`hide_index=True`）。(2) **列**依 Q-CONF-3 的答案（建議 (A)：相鄰而且「採用的預報時段、時段長度、降雨機率、分類」都相同的路段合成一列）。欄位：「區段」（「第 {a} 段」或「第 {a}–{b} 段」，以 `seg_index + 1` 計）、「抵達時段」（第一段的 `arrival_typ` 到最後一段的 `arrival_safe`，`HH:MM–HH:MM`；null → 「—」）、「採用的預報時段」、「時段長度」（「{h} 小時」）、「降雨機率」（「{pop_pct}%」；null → 「UNKNOWN」）、「分類」（`LOW`「低降雨機率」、`MEDIUM`「中降雨機率」、`HIGH_ALERT`「高降雨機率提醒」、null「UNKNOWN」）。**null 不顯示為低降雨機率**。(3) 有 `HIGH_ALERT` 的列時，表格下方以黃色 badge「高降雨機率提醒」列出它們的區段；固定的 caption：「『高降雨機率提醒』是降雨機率 70% 以上的路段。」＋UI-0 的 `HIGH_RAIN_CLASSIFICATION_NOTE`。(4) 來回行程而去程（`in_rule3_range` 為 false）有 `HIGH_ALERT` → `st.warning(TX_OUTBOUND_HIGH_RAIN)`。(5) 有任何降雨機率時 `st.caption(TX_FORECAST_PERIOD_NOTE)`；**一律**再加 `st.caption(TX-CONF-HORIZON)`（TI-SRC-HORIZON 的介面部分）。(6) 每一個顯示的值都來自 PlanResult 的 `WeatherSegment` 欄位（NFR1；以測試逐項比對）；合併時只合併顯示值完全相同的路段，不取平均、不取最大值。(7) 示範入口照舊（示範的規則 3 沒有 `weather`）；以合成 PlanResult 測試 |
| DD-CONF-13 | **OpenStreetMap 的出處**（TI-OSM-ATTR；C-5 (2)）。(1) `planner/assemble.py` 的 `EV-ROUTE`（`routing` 路線）`source` 改為「路線引擎 {engine_name}（地圖資料 © OpenStreetMap 貢獻者，ODbL）」；目標 GPX 的 `EV-ROUTE` 不變。(2) 介面的路線確認區塊（RS-3）在 `route_source = routing` 時，於區塊最後以 `st.caption(TX-CONF-OSM)` 顯示出處與兩個連結（README、`DESIGN.md`、`experiments/e2/bank/ATTRIBUTION.md` 的同一寫法）。示範入口同樣顯示（示範的快照是合成的，但標示的是 `EV-ROUTE` 的來源類別；示範的「模擬」標籤照舊）。(3) 改變的既有斷言由 CONF-3、CONF-4 在 worklog 逐一列出 |
| DD-CONF-14 | **產品的 Planner 與金鑰**（`product/keys.py`、`product/backend.py`；H-1）。(1) `load_api_key(env_file: Path) -> bool`：環境中已有非空的 `ANTHROPIC_API_KEY` → True；否則讀 `env_file`（UTF-8），只取 `ANTHROPIC_API_KEY=` 一行的值放入本行程的環境（規則與 `experiments/pln_live/live_check.py` 的 `load_api_key` 相同：去掉前後空白與一層引號）；其他變數一律不讀入、不保留；回傳是否已有金鑰。**值不回傳、不印出、不寫入任何檔、log、例外訊息、session state 或畫面**；`env_file` 由呼叫者給（產品入口給 repo 根目錄的 `.env`，依 Q-CONF-1 的答案；答案是 (B) 時不呼叫這個函式）。(2) 設定檔有 `planner` 而且金鑰存在時，後端在**行程中只建立一次**（`app/main.py` 以 `st.cache_resource` 保留後端，R-37-LIVE-1）`SpendAuthorization(cap_usd, reference)`、`AnthropicTransport(authorization)`、`LlmPlanner(transport)`；每一次 `new_context` 共用同一個 `LlmPlanner`。(3) `usage()` 回傳 `ledger_for(authorization).totals()`（只有計數與估計金額），供 W-LIVE-2 的啟動程式記錄累計支出；畫面不顯示。(4) 例外：`AnthropicTransport` 的錯誤照 SPEC-PLN 成為 `api_error` 等既有的結果；建立失敗 → `planner` 不就緒。(5) 測試只用假字串（例如 `"sk-test-not-a-key"`）、`tmp_path` 的 `.env` 與注入的 `client_factory`；**沒有任何測試建立真的 Anthropic client 或連網** |
| DD-CONF-15 | **正式入口的組裝**（`app/main.py`、`product/backend.py`；BE-2 的修訂）。(1) `app/main.py` 以 `sys.argv` 中 `--config <路徑>` 取得設定檔（`argparse.parse_known_args`，未知參數忽略）；沒有 `--config` → 照舊使用 `mtc_app.backend.ProductBackend()`（v1，全部不就緒）；有 → `moto_copilot.product.backend.load_backend(path)`，設定檔不合格時回傳全部不就緒的後端（不顯示原因的細節，只有 TX-APP-NOT-READY 與各項名稱）。後端以 `st.cache_resource` 保留。(2) `ConfiguredBackend` 實作 BE-1（含 ING-3 的 `profile_store()`）、`live_routing`、`read_target_gpx`、`usage()`；`new_context(request_id, now)` 建立含 DD-CONF-11 佔位與 `route_tools`、`knowledge` 的 `PlanContext`。(3) `form.py`：正式入口的 FI-6 欄位可以輸入，按「規劃」時在 ER-1 的範圍內呼叫 `read_target_gpx`；示範入口不變。(4) **R-42-CONF-1**（CL-APP-18 的 (a)、(b)）：規劃使用的出發油量必須等於按「規劃」時欄位顯示的值，否則不規劃；不換元件（`st.number_input`），以瀏覽器紀錄證明；只有換元件才能解決時，停止並回報（acceptor 事項）。(5) **TI-APP-ERR-2、CL-APP-20**：新加入的讀檔、Snapshot Mode 說明、公路進入端名稱與天氣表都在 ER-1 的範圍內，或在 PG-5 中清除結果；以注入例外的測試證明。(6) **CL-APP-13**：新的元件沒有 `on_click`／`on_change`。(7) **公路進入端名稱**（#41 C-3）：PlanRequest 中 `entry_ref_id` 的名稱取自詞彙表（`vocabulary_names` 之外的新方法 `place_name(ref_id)`）；有名稱時寫成「{公路名稱}（進入端：{進入端名稱}）」，沒有時照 v1。(8) `app/demo.py` 與 `mtc_demo` 不變（`DemoBackend` 只加 `live_routing = False` 與 `read_target_gpx` 回傳情境的 `FormExtras`） |
| DD-CONF-16 | **折返位置 CLI**（W-TGPX-TURN，B2；可放掉，R-2）。`python -m moto_copilot.product plan --config C --gpx PATH --trip-type round_trip\|one_way --date YYYY-MM-DD --earliest HH:MM --deadline HH:MM --fuel PCT [--turnaround-km KM] [--text TEXT] [--json OUT]`：以 DD-CONF-15 同一個後端與 DD-CONF-8 讀 GPX，組成 `PlanForm`（`target_gpx_ref`、`target_gpx_turnaround_km`，`data_mode = "snapshot"`），呼叫 `run.start_plan`；追問 → 印出題目並以非零 exit code 結束（CLI 不做互動）；PlanResult → 以 `plan.validate_plan_response` 核對後，標準輸出只有結果類型、計畫狀態與路線錯誤代碼；`--json` 只寫到呼叫者給的路徑。標準輸出、錯誤訊息不含路徑、檔名、座標或行程描述；exit code：0 有 PlanResult、2 參數或設定錯誤、3 追問、4 程式錯誤。B2 不變（CLI 先行；介面的折返欄位仍是 Should） |
| DD-CONF-17 | **新路線的請求**（可放掉，R-3；TI-RTE-THROTTLE、TI-LIC-UA）。只在 Q-REM-3 不同意放掉 R-3、而且 Q-CONF-2 已回答時開始。(1) `routing` 的 HTTP 送出加上**行程內的節流**：同一個主機的兩次請求之間至少 1 秒、依序送出、不並行（以注入的時鐘測試）。(2) User-Agent 依 Q-CONF-2 的答案，是固定字串，不像瀏覽器（`decision-20261128-doc-lic2-qda.md` 第 2 項）。(3) `ProductResolver` 的 `engine` 是 `ValhallaClient`：`data_mode == "live"` 時 `get_route(…, store=store, client=engine)`（30 天內的快照重用，CR-R3），新的快照寫入設定的快照資料夾。(4) 錨點仍只來自錨點檔：沒有錨點的地點 → `routing_unavailable`；**產品不在規劃時呼叫 Nominatim**（新地點的錨點由一次性的資料工作取得，網路範圍屬 Q-CONF-2）。(5) `live_routing = True`。(6) 測試只用注入的 transport，不連網 |
| DD-CONF-18 | **固定文字**（DA 文字，治理 §5.3 type 2；放在 `app/mtc_app/texts.py`，CLI 的放在 `product/__main__.py`）。TX-CONF-SNAPSHOT-ONLY「正式入口目前只使用已保存的路線快照（Snapshot Mode），不向路線服務取得新的路線；沒有快照的行程會顯示路線錯誤。」；TX-CONF-GPX-UNREADABLE「讀不到這個路徑的目標路線 GPX：請確認路徑正確、檔案不超過 50 MB。」；TX-CONF-GPX-LABEL「已讀取指定的目標路線 GPX」；TX-CONF-HORIZON「規則 3 只在預報涵蓋的時段內判定；抵達時間超出預報涵蓋時段的路段是 UNKNOWN，不表示不會下雨。這裡使用的是預報快照取得當時的內容，涵蓋的時段見來源證據的 EV-FORECAST。」；TX-CONF-OSM「地圖資料 © OpenStreetMap 貢獻者（© OpenStreetMap contributors），以 Open Database License（ODbL）提供：https://www.openstreetmap.org/copyright 。路線由 FOSSGIS e.V. 營運的公開 Valhalla 路線服務計算；地圖資料的錯誤可在 https://www.openstreetmap.org/fixthemap 回報。」；天氣表的組名、欄名與分類名依 DD-CONF-12（組名與欄名沿用 UI-0 Skeleton 已審查的寫法）；BE-3 新增的 `knowledge`「說明用的知識庫」；公路進入端「（進入端：{name}）」 |
| DD-CONF-19 | **用語與宣稱。** 「高降雨機率提醒」與 ≥70% 的規則不稱為官方警特報；降雨機率是預報時段的數值，不寫成抵達那一刻的預報；不暗示可以判定一週內的天氣；`ETA_safe`／保守估計不稱為 P90 或百分位數；不宣稱個人配速比 Google Maps 準確；折返判斷的啟發式規則不描述為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上；示範入口的模擬資料維持「模擬」標示，Snapshot Mode 的結果維持「資料快照」標籤，不稱為即時或真實的執行 |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

- Spec：SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md`（commit <建立 Issue 時本檔所在的 commit>）；所屬 Outcome Contract：OC-1。只能新增或修改該 Ticket 表中列出的檔與該 Ticket 的 worklog。
- **不得修改**：FM-6 的 16 個檔（`src/moto_copilot/contracts/`、`ingest/`、`pace/` 與 `experiments/e1_lite/` 下的 `.py`），也不得在 `src/moto_copilot/ingest/`、`pace/`、`contracts/`、`experiments/e1_lite/` 新增任何檔；`experiments/`（全部，含 `experiments/freeze/`、`experiments/e2/`、`experiments/pln_live/`）；兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`planner/llm/privacy.py`、`planner/llm/steps.py`、`planner/llm/explain_kb.py`；`planner/` 的其他檔、`validator/`、`plan/`、`history/`、`kb/`、`sources/`、`routes/`、`routing/`（該 Ticket 表中明列者除外）；`app/ui0_*.py`、`app/mtc_demo/`（該 Ticket 表中明列者除外）；既有測試檔（該 Ticket 表中明列者除外）；`DESIGN.md`、`README.md`、`docs/`（該 Ticket 的 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`。
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）與 `.env`；不對任何名為 `data` 或 `.env` 的路徑使用 `ls`、`test`、`find`、`cat`、`stat`；不 `ls` repo 根目錄；要知道是否被追蹤只用 `git ls-files` 的計數；`cd` 或 `git worktree add` 失敗就停止。不讀 repo 外的資料夾（例如 E2 的路線快照與地標檔）。產品程式沒有預設的設定檔、保存區或資料路徑；**任何測試都不得使用 `data/` 之下、repo 之內或 repo 外既有資料夾的路徑**作為設定檔、資料檔、快照資料夾、保存區或 `.env`，一律用 `tmp_path`。
- **合成資料**：座標使用遠離台灣的合成值（例如緯度 10、經度 20 附近，或示範入口 DM-1 的絕對值 ≤ 1）；時間使用 2030 年的合成時刻；地名以「示範」或「合成」開頭；GPX 在測試執行時產生，**不得把 `.gpx` 檔加入 git**；預報快照、暮光終表、鄉鎮檔、路線快照都在測試中以既有的 `*_to_json`／建立函式產生合成內容。不得複製或改寫任何私有檔或 repo 外資料的內容作為 fixture。測試中的模擬資料不得被稱為真實資料。
- **憑證、網路與費用**：不讀真的 `.env` 或環境中的真金鑰；金鑰在測試中只用假字串（例如 `"sk-test-not-a-key"`），以 `monkeypatch.delenv`／`setenv` 控制環境；**不建立真的 Anthropic client**（`AnthropicTransport` 一律注入 `client_factory`）；不連網、不呼叫任何 API 或 LLM、不花錢；不執行 `experiments/` 下的腳本；不啟動對外連線的伺服器（HT-1 的實際啟動只聽 `localhost`，只在該 Ticket 明列時執行）。程式、log、標準輸出、例外訊息、`repr`、畫面與 worklog **都不得輸出金鑰**。
- 每一次搜尋都指定明確的路徑，不從 repo root 搜尋。
- 錯誤訊息、`repr`、標準輸出與 worklog 不含路徑、檔名、座標、鄉鎮名稱、金鑰、設定值或行程描述；`product` 與修改的 `app/` 檔不使用 `logging`、`print`（CLI 的標準輸出除外，只有 DD-CONF-16 列出的內容）。
- 用語依 DD-CONF-19 與 root `CLAUDE.md`：`ETA_safe` 不是百分位數；≥70% 的規則不是官方警特報；不宣稱比 Google Maps 準確；啟發式規則（含折返判斷）不描述為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上；模擬資料不稱為真實。
- 完整的 pytest 通過（在位元等於 HEAD 的 checkout 上執行，PA-APP-C1）；`tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 不修改且通過；`git diff --stat <Ticket 的基線>..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0；worklog 列出 AC → 測試名稱，以及修改的每一個既有斷言。

### 6.1 CONF-1 設定檔、資料檔的格式與元件的讀取（`product/files.py`、`config.py`、`components.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-1（套件與匯入）、DD-CONF-2、DD-CONF-3、DD-CONF-4、DD-CONF-5、DD-CONF-6：`product/__init__.py`；`files.py`（`load_rider_profile(raw) -> RiderProfile`、`load_anchors(raw) -> Anchors`）；`config.py`（`load_config(path) -> AppConfig`、`ConfigError`）；`components.py`（`Components`、`load_components(config, *, now)`、`readiness()`、`pace_inputs()`、`vocabulary_names()`、`place_name(ref_id)`、`margin_basis()`、`profile_summary()`；BE-3 的代號與新的 `knowledge`） |
| 檔 | `src/moto_copilot/product/__init__.py`、`product/files.py`、`product/config.py`、`product/components.py`、`tests/product_synthetic.py`（合成的設定檔、Profile、錨點、詞彙表、知識庫、預報快照、暮光終表、鄉鎮檔、保存區的產生器）、`tests/test_product_files.py`、`tests/test_product_components.py`（皆新） |
| AC | (1) 三種檔的每一條格式規則各有拒絕的案例（多出或缺少的鍵、重複的鍵、型別、範圍、`format` 值、非 UTF-8、`NaN`／`Infinity`）；錯誤訊息與 `repr` 不含路徑、座標、名稱或設定值。(2) 相對路徑以設定檔所在的資料夾解析；`~`、`$VAR`、`%VAR%`、`*` 不展開（原樣當作檔名而失敗）；`load_config` 除了設定檔本身沒有開啟任何檔（monkeypatch 開檔紀錄）。(3) `load_components`：全部合格的合成設定 → `readiness()` 是空的；每一項分別損壞（不存在、格式錯、詞彙表與 Profile 不符、預報是 `county`、保存區沒有配速表、`StoreBusy`、`StoreInconsistent`、知識庫損壞、`planner` 是 null、金鑰不在環境中）→ 只有對應的代號，順序依 BE-3；`knowledge` 是 null → 不列為缺少、`knowledge is None`。(4) `pace`：保存區在 `readiness()` 之後更新 → 下一次 `readiness()` 反映新版本；`pace_inputs()` 的表頭、類別、軌跡等於 `ProfileStore.current()` 與 `tracks()`；快取以 `pace_version` 為鍵；版本在中途改變 → 固定訊息的 `RuntimeError`。(5) R-39-CONF-1：以 ING-2 合成保存區的表頭建立摘要，數字等於 `profile_summary_from` 直接計算；`category_scheme` 不合格的表 → `pace` 不就緒。(6) 加油站快照固定讀套件內的追蹤檔，讀到的位元組的 SHA-256 等於 `b9282ad8…65d1`。(7) 匯入限制（DD-CONF-1，AST 與 `python -I` 子行程）：沒有 `experiments`、`app`、`logging`、`anthropic`；執行中沒有讀取 `ANTHROPIC_API_KEY` 以外的環境變數（monkeypatch 計數），也沒有讀出它的值（只檢查是否非空）。(8) 突變至少涵蓋：拿掉 Profile 與詞彙表的核對、`pace` 不重新核對、知識庫失敗時仍就緒、相對路徑以目前工作目錄解析 |
| 依賴 | ING-2 結案（`ProfileStore` 的介面）；KB-1 已結案 |
| 高風險類別 | H-1（判定 3.1 第 1 項：檢查金鑰是否在環境中）、H-2（判定 3.2 第 1 項：開啟保存區與 Profile、錨點檔；錨點可能含出發錨點的座標）、H-4（判定 3.4 第 3 項：元件缺漏時不就緒而不以預設值規劃） |

### 6.2 CONF-2 產品的路線解析（`product/resolver.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-7：`ProductResolver`、`GpxHolder`（只在記憶體，最多一份）；Snapshot Mode 的詞彙表路線與目標 GPX；`live` 而沒有引擎時 `routing_unavailable`。`Anchors` 型別由 CONF-1 的 `files.py` 提供；CONF-2 若在 CONF-1 之前開始，`resolver.py` 只依賴 `Mapping[str, Mapping]`（`{ref_id: {"lat", "lon"}}`），由 CONF-1 接上 |
| 檔 | `src/moto_copilot/product/resolver.py`、`tests/test_product_resolver.py`（皆新）；`product/__init__.py` 若尚不存在，以 DD-CONF-1 的內容建立（與 CONF-1 一致） |
| AC | (1) 以合成錨點與合成快照（`tmp_path` 的 `SnapshotStore`，以 `routing` 既有的建立函式產生）：單向、來回、含 via、含公路目的地（`entry_ref_id`）的請求各一，`ResolvedRoute.route` 等於 `get_route` 直接以同一個 `EngineRouteRequest` 在 Snapshot Mode 的結果；`request_key` 只含被引用的代號的指紋（多放無關的錨點不改變鍵）。(2) 被引用的代號沒有錨點、不在詞彙表 → `routing_unavailable`，沒有呼叫 `get_route`（計數）。(3) 沒有快照 → `snapshot_missing` 原樣回傳。(4) `data_mode = "live"` 而 `engine` 是 None → `routing_unavailable`；全程沒有任何網路物件被建立（monkeypatch `socket.socket` 拋出例外而流程仍通過）。(5) 目標 GPX：holder 中有同一 SHA-256 → `target_gpx` 路線，`turnaround_km` 原樣傳入；ref 不符或沒有 → `target_gpx_invalid`；合成的來回 GPX 在有歧義時沒有 `turnaround_km` → `target_gpx_not_round_trip`（case 依 `routing`）。(6) `waypoints` 是 WP-1 的形式；來回的 `return` 是反向。(7) 以 `planner.run.start_plan` 與腳本化的 Planner、合成的 `PlanContext` 跑一次詞彙表路線與一次目標 GPX，結果通過 `plan.validate_plan_response`。(8) `repr`、錯誤不含座標或名稱；沒有寫檔（快照資料夾的檔案集合前後相同）；不讀環境變數。(9) 突變至少涵蓋：`definitions` 放入全部錨點、`live` 時改用 Snapshot Mode、沒有錨點時以 0 座標代替 |
| 依賴 | 無（KB-1 已結案；`routing` 既有） |
| 高風險類別 | H-2（判定 3.2 第 1 項：目標路線 GPX 的路線來源；錨點的使用）、H-4（判定 3.4 第 4 項：Snapshot Mode 的選取與快照的重用） |

### 6.3 CONF-3 路線之後的工具綁定與 `EV-ROUTE` 的出處（`planner/types.py`、`planner/run.py`、`planner/assemble.py`、`product/route_tools.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-10、DD-CONF-11、DD-CONF-13 (1)：`RouteTools`；`PlanContext.route_tools`；`_plan` 的綁定與核對；`ProductRouteTools` 與四個佔位；`EV-ROUTE` 的 `source` 文字 |
| 檔 | `src/moto_copilot/planner/types.py`、`planner/run.py`、`planner/assemble.py`、`src/moto_copilot/product/route_tools.py`（新）、`tests/test_planner_route_tools.py`（新）、`tests/test_product_route_tools.py`（新）；斷言 `EV-ROUTE` `source` 字串的既有測試（只限那些斷言，worklog 逐一列出） |
| AC | (1) `route_tools` 是 None：以既有的 PLN、KB、APP、E2 測試全部不變而通過證明路徑相同；另以一個合成情境比對 PlanResult 與修改前的位元相同（`EV-ROUTE` 文字除外）。(2) 有 `route_tools`：恰好呼叫一次（含追問之後的 `continue_plan`），在 `_resolve` 之後、`prepare_route` 之前（以包裝記錄順序）；`prepare_route`、評估與 `evidence` 收到的是 `RouteTools` 的四個值（以可辨識的合成 Evidence 核對它們出現在 PlanResult 的 `evidence` 中）；佔位的 `Rule3Input.evaluate` 從未被呼叫。(3) `route_tools` 回傳錯的型別、丟出例外、在 Snapshot Mode 給 `live_api` 的 Evidence、`road_events.source_available` 為 True 而沒有 `EV-ROAD` → 固定訊息的例外向上傳，沒有 Outcome、沒有 chained exception、訊息不含值；路線錯誤（`RouteFailure`）時 `route_tools` 不被呼叫。(4) `ProductRouteTools` 以合成的路線（`tmp_path` 快照）、合成鄉鎮檔、合成的 `township` 預報快照與暮光終表：暮光終等於 `dusk_for_route` 直接計算、`EV-DUSK` 是 `snapshot`；加油站等於 `station_inputs`；沒有情境檔 → 規則 4 UNKNOWN、計畫狀態不是 `FEASIBLE`；有合成情境檔（`simulated`）→ 事件帶來源標記；規則 3：預報涵蓋 → PASS／FAIL 依 `pop_class`，候選的 `weather` 非空並通過 V-17～V-20；路段對不到鄉鎮 → `R3_AREA_UNMAPPED`；抵達超出預報 → `R3_OUT_OF_COVERAGE`；兩縣市的合成路線 → UNKNOWN（D-31）；`EV-AREA` 的 `source` 等於「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」。(5) `EV-ROUTE`：`routing` 路線的 `source` 等於 DD-CONF-13 (1) 的字串；目標 GPX 不變。(6) `planner` 不匯入 `product`（AST）；`product/route_tools.py` 不寫檔、不連網、不讀環境變數。(7) 突變至少涵蓋：綁定放在 `prepare_route` 之後、綁定之後不重新核對 TL-5、`route_tools` 的例外改成 `routing_unavailable`、暮光終依 `form.data_mode` 標示 |
| 依賴 | **KB-2 結案**（同一批 `planner/` 檔）；CONF-1 結案（`Components`） |
| 高風險類別 | H-4（判定 3.4 第 1、3 項：規則 1～4 的輸入、缺漏時的 UNKNOWN、計畫狀態）、H-3（判定 3.3 第 4 項：資料來源的宣稱——`EV-ROUTE` 的出處） |

### 6.4 CONF-4 逐段天氣與出處的顯示（`app/mtc_app/results.py`、`texts.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-12、DD-CONF-13 (2)、DD-CONF-18 中天氣、出處的文字；Q-CONF-3 的答案（在 Issue 建立前由 acceptor 或依 D-19 決定，寫進 Issue） |
| 檔 | `app/mtc_app/results.py`、`app/mtc_app/texts.py`；`tests/test_app_weather.py`（新）；`tests/test_app_results.py`（只限 RS-14 的斷言與 `line 552` 的 TI-APP-TEST-1 處置，worklog 逐一列出） |
| AC | (1) 以通過 `plan.validate_plan_response` 的合成 PlanResult（單向、來回各一；含 `LOW`、`MEDIUM`、`HIGH_ALERT`、null）：分組與組名正確；每一列的每一格等於對應 `WeatherSegment` 欄位的格式化結果（逐格比對）；null 顯示 UNKNOWN、從不顯示「低降雨機率」。(2) 合併只發生在顯示值完全相同而相鄰的路段；`in_rule3_range` 不同的路段不在同一列。(3) 去程有 `HIGH_ALERT` → `TX_OUTBOUND_HIGH_RAIN`；單向或只有回程有 → 沒有這句；有 `HIGH_ALERT` → badge 與 caption（含「不是氣象署的警特報」的否定句）。(4) 有降雨機率 → `TX_FORECAST_PERIOD_NOTE`；不論有沒有 → TX-CONF-HORIZON；`weather` 是空的 → TX_APP_WEATHER_NONE，沒有天氣表。(5) 路線確認區塊：`routing` 路線有 TX-CONF-OSM（兩個連結的文字完全相同）；目標 GPX 沒有。(6) 示範入口（AppTest `app/demo.py`）的全部情境照舊通過；正式入口照舊不能規劃。(7) E-7 的禁用說法掃描（`P90`、「百分位」、「警特報」只在否定句、「Google Maps」、「已驗證」、「一週」）。(8) TI-APP-TEST-1：`tests/test_app_results.py:552` 改為有意義的斷言或刪除該斷言，worklog 寫明。(9) ER-1 的範圍：在天氣表的格式化中注入例外 → 只有 TX-APP-INTERNAL，沒有部分的結果（TI-APP-ERR-2）。(10) 突變至少涵蓋：null 顯示為低、合併不同的時段、不顯示 TX-CONF-HORIZON |
| 依賴 | **ING-3 結案**（`texts.py`）；Q-CONF-3 的答案 |
| 高風險類別 | H-3（判定 3.3 第 4 項：降雨機率門檻與官方警特報、預報期間的宣稱）、H-4（判定 3.4 第 3 項：缺漏時的 UNKNOWN 顯示） |

### 6.5 CONF-5 產品的 Planner、金鑰與正式入口的組裝（`product/keys.py`、`product/backend.py`、`app/`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-8、DD-CONF-9、DD-CONF-14、DD-CONF-15、DD-CONF-18 其餘的文字；SPEC-APP 的修訂：DD-APP-3（`app/main.py` 可以匯入 `moto_copilot.product`）、BE-2（設定檔存在時由 `ConfiguredBackend` 取代）、FI-6（正式入口可以依路徑讀取）、FI-7（正式入口在 `live_routing` 是 False 時同樣固定開啟）、E-9（DD-CONF-1）；TI-APP-PAGEDOC-1（若 ING-3 沒有完成）、TI-DOC-CODE-1 中 `app/` 的項目 |
| 檔 | `src/moto_copilot/product/keys.py`、`product/backend.py`（皆新）；`app/main.py`、`app/mtc_app/backend.py`（BE-1 的新方法與 v1 後端的預設值）、`app/mtc_app/form.py`、`app/mtc_app/page.py`、`app/mtc_app/session.py`（只限讀 GPX 的 ER-1 範圍與 `live_routing`）、`app/mtc_app/results.py`（只限公路進入端名稱與 `snapshot_missing` 的說明）、`app/mtc_app/texts.py`、`app/mtc_demo/backend.py`（只限 `live_routing` 與 `read_target_gpx`）；`tests/test_product_backend.py`、`tests/test_app_product_entry.py`（皆新）；`tests/test_app_page.py`、`tests/app_support.py`（只限 BE-2、FI-6、FI-7、E-9 的既有斷言與測試後端，worklog 逐一列出） |
| AC | (1) `load_api_key`：`tmp_path` 的 `.env` 含假金鑰與其他變數 → 只有 `ANTHROPIC_API_KEY` 進入環境；環境已有 → 不開檔；檔不存在、空值、非 UTF-8 → False；金鑰的假字串不出現在任何 `repr`、例外訊息、標準輸出、標準錯誤、session state 與 AppTest 畫面的元素中（全文掃描）。(2) 同一個行程中兩次 `new_context`（與 AppTest 中的兩次「規劃」）共用同一個 `SpendAuthorization`、`AnthropicTransport` 與 `LlmPlanner`（`is`）；`usage()` 等於 `ledger_for(…).totals()`；`planner` 是 null 或沒有金鑰 → 不就緒、沒有建立 transport。(3) 端到端（合成資料、注入的 `client_factory` 回傳腳本化的回覆、`tmp_path` 的設定與全部資料檔）：AppTest 以 `--config` 執行 `app/main.py`，一條來回行程與一條單向行程按「規劃」得到 PlanResult：路線確認區塊有「資料快照」與 TX-CONF-OSM、規則 1～4 都有結果（規則 4 UNKNOWN、計畫狀態 `CONDITIONAL`）、天氣表依 CONF-4、規則 3 的結果與天氣表一致；`client_factory` 收到的每一份 `user_text` 通過 `planner.llm.privacy` 的檢查（LM-6）。(4) 沒有 `--config` → 與 v1 相同（TX-APP-NOT-READY、`start_plan` 0 次）；設定檔損壞 → 全部不就緒。(5) FI-6：輸入合成 GPX 的路徑 → `target_gpx_ref` 等於 SHA-256、畫面上沒有檔名或路徑（掃描）；不存在、超過上限 → TX-CONF-GPX-UNREADABLE、`start_plan` 0 次；session state 中沒有 `bytes`、路徑或檔名。(6) Snapshot Mode：`live_routing` 是 False → 開關 `disabled`、值 True、TX-CONF-SNAPSHOT-ONLY；`snapshot_missing` 的結果之後有 TX-CONF-SNAPSHOT-ONLY。(7) R-42-CONF-1：AppTest 與**瀏覽器紀錄**（HT-1 的實際啟動，只聽 `localhost`，以合成設定、注入的腳本化 transport 的測試入口；不建立真的 client）證明 CL-APP-18 的 (a)、(b) 消除；瀏覽器不可用時記為 BLOCKED、寫明缺少的能力，不記為 PASS。(8) TI-APP-ERR-2：在讀 GPX、`new_context`、公路進入端名稱、Snapshot Mode 說明各注入例外 → 只有 TX-APP-INTERNAL，沒有沒有過期提示的舊結果。(9) CL-APP-13：新元件沒有 `on_click`／`on_change`（AST）。(10) 公路進入端：詞彙表中有名稱 → 「（進入端：{name}）」；沒有 → v1 的寫法。(11) E-9 的修訂（DD-CONF-1）與 DD-APP-5：`app/` 沒有 `open`、`os.environ`、`os.getenv`、`dotenv`、`st.secrets`（AST）；`import mtc_app.page` 之後沒有 `moto_copilot.product`；`import main` 的同等匯入之後沒有 `anthropic`。(12) 示範入口的全部既有測試通過。(13) 突變至少涵蓋：每次規劃建立新的 `SpendAuthorization`、`load_api_key` 讀入所有變數、讀 GPX 不在 ER-1 範圍、開關在沒有 CONF-7 時可以切換 |
| 依賴 | **ING-3 結案**、CONF-1～CONF-4 結案；Q-CONF-1 的答案（決定是否有 `load_api_key` 的呼叫點；測試不需要） |
| 高風險類別 | **H-1**（判定 3.1 第 1、3、4、5 項：讀 `.env`、建立付費呼叫的 client 與上限、持有金鑰的模組的例外與畫面）、H-2（判定 3.2 第 1 項：依路徑開啟目標 GPX）、H-4（判定 3.4 第 4 項：Snapshot Mode 的固定） |

### 6.6 CONF-6 折返位置 CLI（W-TGPX-TURN；**可放掉**，R-2）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-16 |
| 檔 | `src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py`（皆新） |
| AC | (1) 合成設定與合成的來回 GPX（軌跡有歧義）：沒有 `--turnaround-km` → 路線錯誤 `target_gpx_not_round_trip`（`turnaround_unconfirmed`），exit 0；有合法的 `--turnaround-km` → PlanResult，`adopted_conditions` 與路線的 `turnaround_m` 對應；不合法的值（≤ 0、≥ 總長、非數字）→ PlanForm 的錯誤，exit 2。(2) 追問 → exit 3、標準輸出只有題目與選項。(3) `--json` 寫出的內容通過 `plan.validate_plan_response`；標準輸出、標準錯誤不含路徑、檔名、座標、行程描述（掃描）。(4) 金鑰與 Planner 依 CONF-5（注入的 `client_factory`）；沒有任何網路。(5) 突變至少涵蓋：忽略 `--turnaround-km`、把路徑印到標準輸出 |
| 依賴 | CONF-5 結案；Q-REM-3 沒有同意放掉 R-2，或時程允許（第 10 節） |
| 高風險類別 | H-2（判定 3.2 第 1 項：目標 GPX 的路線來源）、H-3（判定 3.3 第 4 項：折返判斷不描述為已驗證） |
| **放掉時的揭露文字**（寫入 `DESIGN.md` §9.7、§12 與 README；SPEC-DOC v3） | 「B2 的『折返位置先由 CLI 支援』沒有實作。目標路線 GPX 仍可在正式入口以檔案路徑指定；沒有指定折返位置時，系統依既有規則在軌跡明確去回同路時採用離起點最遠的點，無法確認折返點時顯示路線錯誤，不規劃。」 |

### 6.7 CONF-7 新路線的請求（**可放掉**，R-3）

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-CONF-17；`live_routing = True` 的介面（DD-CONF-9） |
| 檔 | `src/moto_copilot/routing/http_transport.py`（節流與 User-Agent）、`product/resolver.py`、`product/backend.py`；`tests/test_routing_throttle.py`、`tests/test_product_live_routing.py`（皆新）；`tests/test_routing_*.py` 中斷言 User-Agent 的既有測試（只限那些斷言） |
| AC | (1) 節流：以注入的時鐘與 transport，連續 3 次請求之間的間隔都 ≥ 1 秒、依序、沒有並行（多執行緒的合成測試）。(2) User-Agent 等於 Q-CONF-2 的字串，不含「Mozilla」等瀏覽器字樣；不含金鑰、路徑或座標。(3) `live`：30 天內有快照 → 重用、沒有請求；沒有 → 一次 `route` 請求、新的快照寫入 `tmp_path` 的快照資料夾，`CR-R3` 的標籤正確；引擎失敗 → 路線錯誤，不改用失效的快照。(4) 沒有錨點的地點 → `routing_unavailable`，沒有任何請求。(5) 介面：`live_routing` 是 True → 開關可以切換。(6) 全部測試沒有網路（`socket` 被封鎖而通過）。(7) 突變至少涵蓋：拿掉節流、並行送出、User-Agent 改為空字串 |
| 依賴 | CONF-2 結案（CONF-5 若已結案則一併接上）；**Q-REM-3 沒有同意放掉 R-3**；**Q-CONF-2 的答案**（acceptor） |
| 高風險類別 | H-2（判定 3.2 第 3 項：送往第三方的路線請求只用公開地標的錨點）、H-4（判定 3.4 第 4 項：快照的重用）；送出的請求屬 acceptor 授權的網路範圍 |
| **放掉時的揭露文字**（SPEC-DOC v3） | 「正式入口只使用 Snapshot Mode 的既有路線快照，不向路線服務取得新的路線：詞彙表以外、沒有錨點或沒有快照的行程會顯示明確的路線錯誤，不規劃。既有快照的路線是由路線引擎以 OpenStreetMap 資料計算的實際道路路線（E2 的資料取得），產品本身不能為新的行程取得路線，這是功能的縮小。」 |

## 7. Lightweight 的資料 work item

**沒有。** 正式入口的真實檔案（設定檔、Rider Profile 檔、錨點檔、預報快照、暮光終表、鄉鎮檔、路線快照資料夾、保存區）的組裝與放置，屬 W-LIVE-2 的 derivation：由 DA 以明確路徑列出要讀與寫的檔，交 acceptor 依 RB-7（與 Q-ING-2）確認；預報快照與暮光終表當天以真實授權碼取得（`sources.cwa` 既有的 client，金鑰依 D-3、D-14、D-35 的形式）。本 Spec 只定義格式與讀取，以便 W-LIVE-2 不需要再寫程式。**W-LIVE-2 需要核對、目前 NOT VERIFIED 的事項**：E2 的路線快照的 `request_key` 是否等於產品對同一條 D-23 路線組成的請求（取決於詞彙表的代號、錨點的座標與 `routing_params` 是否相同；TI-CONF-E2KEY）。

## 8. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-1 | 正式入口 ①～⑧ 的**接線**：設定與元件（CONF-1）、路線解析（CONF-2）、路線之後的天氣、日照、加油、路況（CONF-3）、介面呈現狀態與來源（CONF-4、CONF-5）、產品的 Planner（CONF-5）。以合成資料與腳本化 transport 的端到端（CONF-5 AC(3)）證明接線；**AB-1 的實際執行（真實 API、真實預報、真實配速）屬 W-LIVE-2**，本 Spec 不使 AB-1 成立 |
| AB-5 | **產品端**：依抵達時間查預報快照（規則 3，含 `weather`）與民用暮光終（規則 1）的實際接線；預報涵蓋的限制與 UNKNOWN（CONF-3、CONF-4）。至少一次真實授權碼的回應紀錄屬 W-LIVE-2（或 R-4 的讀法） |
| AB-8 | **天氣部分**：DELTA §10、CR-C5、CR-C6 的天氣表、去程的提醒、預報時段的說明、TI-SRC-HORIZON 的固定文字（CONF-4）。SPEC-CONF phase acceptance 之後，連同 SPEC-ING（Profile 部分）與 SPEC-APP 既有的分配，AB-8 的全部分配都有 evidence |
| AB-2 | 正式入口以 SPEC-KB 的詞彙表解析行程描述並解析路線（CONF-1、CONF-2）；FR1 的語意本身已由 SPEC-PLN 涵蓋 |
| AB-10 | NFR1（天氣表每一格可追溯到 `WeatherSegment`；`EV-ROUTE`、`EV-AREA`、`EV-FORECAST`、`EV-DUSK` 的出處）、NFR2（設定與資料檔只在呼叫者的路徑、不進 git；目標 GPX 的位元組只在記憶體；送往語言模型的內容不變）、NFR4（缺漏時 UNKNOWN；元件缺少時不規劃）、NFR5（快照與模擬資料的標記） |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

## 9. Spec 層級的驗收

| 編號 | 條件 |
| --- | --- |
| SCONF-AC1 | 核心 CONF-1～CONF-5 依 orch-default §7 結案；CONF-6、CONF-7 結案，或依 Q-REM-3 的答案放掉並在 SIA 中寫明放掉的根據與揭露文字的去處（SPEC-DOC v3） |
| SCONF-AC2 | 整合（合成資料、`tmp_path`、注入的 transport）：一個合成的保存區（ING-2）＋合成的詞彙表與知識庫（KB-1 的格式）＋合成錨點與快照＋合成預報、暮光終、鄉鎮檔，以 `app/main.py --config` 的 AppTest 完成一條來回行程：PlanResult 通過 `validate_plan_response`；規則 1～4 的 Evidence 依序是 `EV-DUSK`、`EV-STATION`、（沒有情境檔時沒有 `EV-ROAD`）、`EV-FORECAST`、`EV-AREA`；天氣表的回程是規則 3 的範圍；說明有知識庫的出處（KB-2）；畫面上的每一個時間、距離、百分比可追溯到 PlanResult |
| SCONF-AC3 | 凍結：D-39 的凍結檔不變（`git diff --name-status <SPEC-CONF 基線>..<最終 subject>` 沒有這些路徑）；`planner/llm/` 不變；E2 的 EF-6 鍵集合在 HEAD 的差異只來自 SPEC-KB、SPEC-ING 與本 Spec 的新檔與修改（TI-CONF-E2-VERIFY） |
| SCONF-AC4 | 憑證與付費：全部測試沒有建立真的 Anthropic client、沒有連網；金鑰的假字串不出現在任何輸出（CONF-5 AC(1)）；`app/` 沒有讀環境變數與 `.env`；產品沒有在設定檔之外產生 `SpendAuthorization` |
| SCONF-AC5 | 隱私：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0；測試、fixture、紀錄與 evidence 中的座標與時間都是合成的；沒有測試使用 `tmp_path` 以外的資料路徑；畫面與 CLI 的輸出不含路徑、檔名或座標 |
| SCONF-AC6 | 用語：DD-CONF-19；全頁的禁用說法掃描（SPEC-APP E-7 的詞表加「一週」） |
| SCONF-AC7 | fail closed：元件缺少時不規劃（BE-3）；`route_tools` 的錯誤不是 Outcome；預報不涵蓋時是 UNKNOWN 而不是 PASS；Snapshot Mode 在沒有 CONF-7 時不能關閉 |

已知不涵蓋、SIA 不得記為已涵蓋：以真實檔案、真實 API、真實預報執行（W-LIVE-2）；E2 快照的鍵是否與產品的請求相同（TI-CONF-E2KEY，NOT VERIFIED）；PLANNER_ACQUIRE（R-1）；跨縣市的規則 3（D-31）；即時路況；多個瀏覽器 session 同時規劃時共用同一個支出上限之外的行為（上限本身由 `SpendLedger` 的鎖保證，CL-PLN-20）；Streamlit 在伺服器重新啟動之前保留的 `cache_resource`（重新讀設定要重新啟動，SPEC-DOC v3 寫明）。

## 10. 依賴、並行與時程

- **依賴**：
  - CONF-2（無）。
  - CONF-1（ING-2 結案；CONF-2 若已結案則接上 `Anchors` 型別）。
  - CONF-4（ING-3 結案；Q-CONF-3）。
  - CONF-3（KB-2 結案；CONF-1 結案）。
  - CONF-5（ING-3、CONF-1～CONF-4 結案；Q-CONF-1）。
  - CONF-6（CONF-5；R-2）。
  - CONF-7（CONF-2；Q-REM-3 不放掉 R-3；Q-CONF-2）。
  - SPEC-CONF 的 SIA（核心五張結案，CONF-6／CONF-7 結案或放掉）→ phase acceptance。
- **並行**（並行度 2；Bindings m9 第 6 節：只限互不相依、不改同一批檔的 work items）：
  - **不與 KB-2、ING-2、ING-3 改同一批檔**：CONF-1、CONF-2、CONF-6、CONF-7（只新增 `product/` 的檔或修改 `routing/`）。CONF-2 可以和 KB-2 的 R1、ING-2、ING-3 任一個並行。
  - **與 KB-2 改同一批檔**：CONF-3（`planner/types.py`、`run.py`、`assemble.py`）→ 必須在 KB-2 結案之後。
  - **與 ING-3 改同一批檔**：CONF-4（`texts.py`）、CONF-5（`app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`）→ 必須在 ING-3 結案之後。
  - CONF 之間：CONF-3 與 CONF-4 不改同一批檔，可以並行；CONF-4 與 CONF-5 都改 `results.py`、`texts.py`，串行；CONF-7 與 CONF-5 都改 `product/resolver.py`／`backend.py`，CONF-7 排在 CONF-5 之後或只改 `resolver.py` 並在 CONF-5 中接上（由 Orchestrator 依實際順序在 Issue 中寫明）。
- **時程**（`derivation-oc1-remaining.md` 第 3.2 節；D-38、D-39）：

| 日 | 第一條 | 第二條 | 判定點 |
| --- | --- | --- | --- |
| 12/4～12/5 | CONF-2（Issue 建立後即可開始）→ R1 | （ING-2／KB-2 的 R1） | |
| 12/6～12/7 | CONF-1（ING-2 結案後）→ R1 | （ING-3）→ CONF-4（ING-3 結案後） | |
| 12/8 | CONF-3（KB-2、CONF-1 結案後） | CONF-4 → R1 | |
| 12/9 | CONF-3 → R1 | CONF-5 | |
| 12/10 | CONF-6（R-2，若時程允許） | CONF-5 → R1 | |
| 12/11 | SPEC-CONF 的 SIA → phase acceptance | CONF-6 → R1；W-LIVE-2 的 derivation | **AB-8 可以判定** |
| 12/12 | W-LIVE-2 (a)、(b) | | **功能截止**（D-39） |

  CONF-7 只在 Q-REM-3 要求、Q-CONF-2 已回答時排入；排不進 12/12 之前時依 R-5 如實判定，不寫成完成。任何 correction cycle 都使 12/11 延後；核心五張任一張晚於 12/12 時依 `derivation-oc1-remaining.md` 第 4 節 R-5 處理（AB-1、AB-8 如實判定）。

## 11. 給 acceptor 的問題

**Q-CONF-1（正式入口如何取得 Anthropic 金鑰；RB-3，D-19 不適用：憑證）**

> 正式入口要以真實的 Planner 規劃時，需要 `ANTHROPIC_API_KEY`。程式只讀這一個變數，任何時候都不顯示、不印出、不寫入檔或紀錄；氣象署授權碼產品不讀（預報由檔案提供）。要用哪一種方式？
> - (A) 產品啟動時，若環境中沒有這個變數，就從 repo 根目錄、你自己填的 `.env` 只讀這一行到該行程的記憶體（與 C3、E2 已使用的 `load_api_key` 相同的規則）；W-LIVE-2 由 Agent 啟動時也照這個方式 (Recommended)
> - (B) 產品不讀 `.env`：你在啟動之前自己把變數設到 shell 的環境中；W-LIVE-2 改用 D-35 的一次性啟動程式設定環境後再啟動
> - (C) 現在不讓正式入口使用真實的 Planner：W-LIVE-2 (b) 記為 BLOCKED，AB-1 的實際執行另議

理由：(A) 沿用已審查、已兩次使用的讀取規則，金鑰仍只在你填的未追蹤 `.env`；(B) 也安全，但金鑰可能留在 shell 的歷史紀錄中。

**Q-CONF-2（新路線請求的識別資訊與網路範圍；TI-LIC-UA、C-3、`decision-20261128-doc-lic2-qda.md` 第 2 項；D-19 不適用：識別資訊屬 acceptor，網路請求的範圍是 D-21 的形式。只在 Q-REM-3 要求做 R-3 時才需要回答）**

> 若產品要能為新的行程向公開的 Valhalla 路線服務取得路線（以及為新的地標一次查詢 Nominatim 的座標），OpenStreetMap 系服務的使用條件要求可以辨識的 User-Agent，而且每秒不超過 1 個請求。要怎麼做？
> - (A) User-Agent 用專案名稱與公開 repo 的網址（不含個人姓名或 email），每秒最多 1 個請求、依序送出；新地標的座標查詢最多 10 個請求、只查 W-KB-VOCAB 審核過的公開地標 (Recommended)
> - (B) 同 (A)，但另加你提供的聯絡 email
> - (C) 不送新的請求：正式入口只用既有的路線快照（等同 R-3 放掉）

理由：(A) 滿足可辨識的要求而不公開個人資訊；repo 本來就是公開的。

**Q-CONF-3（天氣表的列；DELTA §10、CR-C5、CR-C6；D-19 適用：是介面呈現的選擇，不屬 RB-1、支出、Bindings、憑證、刪除或只有 acceptor 能提供的內容；前例：DELTA §10 本身寫明「去程與回程各分成幾列……在 Streamlit 實作時決定」）**

> 產品的天氣資料是逐路段的（一條 50 公里的路線約有數十段），而 G3 原型的單向行程是「前段、中段、最後 20%」三列。天氣表要怎麼列？
> - (A) 依規則 3 的範圍分兩組（來回：去程／回程；單向：範圍以外／最後 20%），相鄰而且預報時段、降雨機率、分類都相同的路段合成一列；每一格都是原始的值，不取平均或最大值 (Recommended)
> - (B) 單向維持三列（前段、中段、最後 20%），每列顯示該部分降雨機率最高的路段，有任何路段沒有值就顯示 UNKNOWN；來回分去程／回程各兩列
> - (C) 每一個路段一列，不合併

理由：(A) 保留每一格的可追溯性（NFR1），也不會長到不能讀；(B) 需要選代表值，會使某些路段的時段不出現在畫面上。

**不在本 record 提問、但本 Spec 依賴的既有問題**：Q-REM-3（R-1～R-3 是否可以放掉；決定 CONF-6、CONF-7 是否必須做）、Q-REM-4（W-LIVE-2 的支出；決定設定檔 `planner.cap_usd` 的上限）、Q-ING-2（保存區的位置）、Q-KB-1（詞彙表的審核；W-LIVE-2 使用詞彙表的前提）。本 Spec 的設計不預設它們的答案。

## 12. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| TI-CONF-E2KEY | W-LIVE-2 以 RB-7／acceptor 授權的明確路徑核對：E2 的路線快照對產品以 D-23 路線組成的請求是否命中（`request_key` 相同）；不同時，W-LIVE-2 的 derivation 決定改用的路線或資料（不修改 E2 的凍結資料） | DA（W-LIVE-2 derivation） | W-LIVE-2 |
| TI-CONF-LIVE2-FILES | W-LIVE-2 需要的真實檔案與其明確路徑：設定檔、Rider Profile 檔（D-24 的一般值或騎士本人的值，acceptor 才能提供）、錨點檔（D-23 公開地標的座標；出發錨點只在需要時）、當天的預報快照與暮光終表、鄉鎮檔、路線快照資料夾、保存區（Q-ING-2）、`planner` 的上限與出處（Q-REM-4） | DA（W-LIVE-2 derivation） | W-LIVE-2 |
| TI-CONF-E2-VERIFY | 本 Spec 修改的 `planner/` 檔與新套件使 E2 的 EF-6 鍵集合在 HEAD 上不同；E2 的重現以凍結 commit 為準（與 TI-KB-E2-VERIFY、TI-ING-E2-VERIFY 一起寫明） | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-CONF-DOC | `DESIGN.md` §8（Algorithm 1 第 08 行的現況：路線之後的確定性綁定，PLANNER_ACQUIRE 未做）、§9.1、§9.7、§10（`--config` 的啟動方式、設定檔與三個資料檔的格式、重新讀設定要重新啟動）、§12（Snapshot Mode 只用既有快照時的限制、規則 4 在產品中是 UNKNOWN、預報快照的期間）、README 的 How to Run；`docs/ui/UI_CR01_DELTA.md` 是否記錄天氣表與 Snapshot Mode 的差異（依 Q-CONF-3 的答案與 CLAUDE.md 的 DELTA 規則） | DA（SPEC-DOC v3） | SPEC-DOC v3 |
| TI-KB-CONF | DD-CONF-6 處理；出處網址的連結化記為不做 | DA | 本 Spec 的 SIA 核對 |
| TI-KB-ANCHOR | DD-CONF-3 (2) 定義格式；座標的取得：D-23 的公開地標由 W-LIVE-2 依授權的明確路徑轉成錨點檔；L2 新增的公路與地標需要 Nominatim → CONF-7／Q-CONF-2；沒有座標的地點在產品中是 `routing_unavailable` | DA | W-LIVE-2；CONF-7 |
| TI-RTE-THROTTLE、TI-LIC-UA | CONF-7（DD-CONF-17、Q-CONF-2）；放掉 R-3 時兩者維持「在任何新的請求之前」的條件，不關閉 | DA；acceptor（Q-CONF-2） | CONF-7 |
| TI-CWA-LIMIT | 產品不呼叫氣象署，不涉及；W-LIVE-2 取得預報時照 D-3、D-14 的形式，請求上限維持 NOT VERIFIED（W-PLN-ACQ 的範圍） | DA（W-LIVE-2） | W-LIVE-2 |
| W-TGPX-TURN | CONF-6（R-2，可放掉） | DA | 本 Spec |
| R-1（W-PLN-ACQ） | 本 Spec 的 DD-CONF-10 不是 PLANNER_ACQUIRE；R-1 的揭露照舊（Q-REM-3） | acceptor（Q-REM-3） | — |
| 承接並在本 Spec 關閉的 tracked items | TI-APP-CONF-1（DD-CONF-4、DD-CONF-8、DD-CONF-15；C-3 的公路進入端；OBS-3 → DD-CONF-9）；TI-ING-CONF（DD-CONF-5）；R-39-CONF-1（CONF-1 AC(5)）；R-42-CONF-1（CONF-5 AC(7)）；TI-APP-ERR-2 的 CONF 部分（CONF-4 AC(9)、CONF-5 AC(8)）；CL-APP-13（CONF-5 AC(9)）；CL-APP-18（R-42-CONF-1）；CL-APP-20（TI-APP-ERR-2）；TI-WX-APP 與 TI-SRC-HORIZON 的介面部分（DD-CONF-12、CONF-4）；TI-OSM-ATTR（DD-CONF-13）；TI-APP-TEST-1（CONF-4 AC(8)）；TI-APP-PAGEDOC-1 與 TI-DOC-CODE-1 中 `app/` 的項目（ING-3 沒有完成的部分，CONF-5） | DA | 本 Spec 的 SIA 核對 |

## 13. 是否改變 accepted 語義；escalation

**不改變。** FR1、FR4、FR5、FR7、AB-1 的 ①～⑧、DELTA §10 的方案 A、B2、規則 1～4 的語義原樣實作。路線之後的工具綁定實作 Algorithm 1 已寫定的順序（解析路線在取得之前），由主程式確定性地完成，並如實寫明不是 PLANNER_ACQUIRE；正式入口固定 Snapshot Mode 是 FI-7 的同類做法，只在 R-3 的範圍內，而 R-3 是否可以放掉由 acceptor 的 Q-REM-3 承載；天氣表的列是 DELTA §10 留給實作的部分（Q-CONF-3，D-19 適用）；固定文字、設定檔與資料檔的格式、BE-3 新增的一個代號都是 DA 的實作細節（治理 §5.3 第 2 類）。SPEC-APP、SPEC-PLN 的修訂（DD-APP-3、BE-2、FI-6、FI-7、RS-14、E-9；RN-2 的一步）是在已接受的契約內的 Spec 修訂，經本 derivation 與 SIA。

**Escalation：沒有。** E-DA/D1 不成立：路線之後的綁定有三種可能的做法——(a) `PlanContext` 的選填欄位在 `_plan` 中綁定；(b) 不改 `planner`，讓規則 3 的提供者在評估時由 `Rule3Context` 的路線臨時計算鄉鎮；(c) 改變 `start_plan` 的介面，讓呼叫者在 UNDERSTAND 之後才建立 `PlanContext`。(b) 不能處理暮光終（`DuskInput` 是值而不是函式）與依日期的加油站，(c) 改變 SPEC-PLN 的公開介面並使 E2、示範入口與既有測試全部改寫；(a) 是唯一同時涵蓋四項工具而不改變既有呼叫方式的做法，證據足以裁決。憑證、識別資訊、天氣表的列與放掉的範圍不是設計問題，而是 acceptor 的授權或範圍決定（Q-CONF-1～3、Q-REM-3）。E-DA/D2 不成立：本 DA 對這些問題沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 14. 受影響的 work items 與 evidence

- **Work items**：CONF-1～CONF-7（Issues 待 Orchestrator 建立，OC-1 §4.1、D-3）；KB-2（CONF-3 在它之後）；ING-2、ING-3（CONF-1、CONF-4、CONF-5 在它們之後）；W-LIVE-2（TI-CONF-E2KEY、TI-CONF-LIVE2-FILES；Q-CONF-1）；SPEC-DOC v3（TI-CONF-DOC、TI-CONF-E2-VERIFY、CONF-6／CONF-7 放掉時的揭露）；W-OC1-JUDGE（AB-1、AB-5、AB-8）。
- **既有 evidence 的可用範圍**：SPEC-APP 的 phase acceptance 不重開；它的 BE-2、FI-6、FI-7、RS-14、E-9 的測試由 CONF-4、CONF-5 依本 Spec 修改（那些條文本來就標明由 W-APP-CONF、W-CON-WX 取代）。SPEC-PLN、SPEC-WX、SPEC-SRC、SPEC-RTE、SPEC-KB、SPEC-ING 的 evidence 不受影響（`route_tools` 是 None 時路徑相同，CONF-3 AC(1)）。E2 的結果以凍結 commit 為準，不受影響。
- **Evidence**：本 record 讀過的程式：`app/main.py`、`app/mtc_app/backend.py`（全文）、`form.py`、`results.py`（`render_weather`、`source_type_cell`）、`session.py`（`new_context` 的呼叫）、`app/mtc_demo/fixtures.py`（`DemoResolver`）、`app/ui0_texts.py`、`app/ui0_scenarios.py`（天氣表）、`app/ui0_mock_app.py`（`weather_tables`）；`planner/run.py`（`PlanContext`、`_resolve`、`_plan`，HEAD `dd01eb0`）、`planner/types.py`（`ResolvedRoute`、`PaceInputs`、`StationInputs`、`Rule3Input`、`check_tool_evidence`）、`planner/assemble.py`（AS-6 的 `EV-ROUTE`）、`planner/weather.py`、`planner/rule3_provider.py`、`planner/profile.py`（`RiderProfile`）、`planner/llm/budget.py`、`planner/llm/transport.py`（建立與 `client_factory`）、`planner/llm/steps.py`（`LlmPlanner`）；`sources/dusk.py`、`stations.py`、`road_events.py`、`forecast.py` 的函式清單與 Evidence；`routes/towns.py` 的函式清單；`routing/source.py`（`get_route`、`EngineRouteRequest`、`TargetGpxRequest`）、`routing/request_key.py`；`kb/store.py`、`kb/vocabulary.py` 的函式清單；`plan/texts.py`（路線錯誤、天氣的固定文字、規則 3 的原因）；`experiments/pln_live/live_check.py`（`load_api_key`）、`experiments/e2/runner.py`（`_FrozenResolver`、`plan_form`）、`experiments/e2/tools.py`（說明）；`pyproject.toml`。

## 15. 執行紀錄

讀過：Bindings m9（全文；RB-3、RB-4、RB-7、第 4～7 節）；治理本文 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§5.3；OC-1 全文；`decision-20261127-acceptor-authorizations.md`（D-1～D-41）；`derivation-oc1-remaining.md`、`derivation-spec-kb.md`、`derivation-spec-ing.md`（全文，格式的範本）；`derivation-spec-app.md`（DD-APP、BE、FI、RS、ER、E-1～E-9、CL-APP-1～21）；`decision-20261126-spec-app-phase-acceptance.md`（第 4.3 節、第 6 節）；`decision-20261128-spec-wx-phase-acceptance.md`、`decision-20261128-spec-src-phase-acceptance.md`、`decision-20261128-ti-src-horizon-ui-owner.md`、`decision-20261128-doc-lic-qda.md`、`decision-20261128-doc-lic2-qda.md`、`decision-20261128-w-pln-live.md`、`decision-20261127-issue45-qda.md`、`decision-20261121-issue41-qda.md`（C-3）、`decision-20261121-issue40-qda.md`（§7）、`decision-20261126-issue43-qda.md`（TI-DOC-CODE-1）、`decision-20261117-high-risk-categories.md`（§3）、`derivation-e2-stage2-data.md`；worklog `20261128-e2-route.md`、`20261128-e2-data-run.md`、`20261129-e2-wx.md`、`issue-42.md`（瀏覽器檢查的做法）；`DESIGN.md` §2、§4.2、§5、§8、§9；`docs/ui/UI_CR01_DELTA.md` §4、§6、§8～§13；`README.md` 與 `experiments/e2/bank/ATTRIBUTION.md` 的出處寫法；第 14 節列出的程式。以 Grep 在 `docs/governance/records/`、`DESIGN.md`、`README.md`、`docs/ui/`、`app/`、`src/`、`experiments/` 中搜尋（都指定路徑）；以 `git show HEAD:<path>`、`git ls-files`、`git log`、`git status` 取得基線。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`，沒有讀 `.env`、GPX、保留行程、repo 外的資料或憑證；沒有執行 `experiments/` 下的腳本或任何測試；沒有網路、API 或 LLM 請求，沒有支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/requirement/`、`docs/ui/`、`prototype/`、Issues 或其他 records；沒有派工任何 subagent。過程中有幾次 Bash 指令以 `cd` 進入 `docs/governance/records/decisions` 這個子資料夾後執行唯讀的 `grep`／`sed`（違反派工「不 cd 進任何子資料夾」的程序規則；沒有讀到允許範圍以外的檔，也沒有寫入；之後一律在 repo 根目錄以路徑參數執行），照實記錄。只 stage 本 record，在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-CONF v1 derived — CONF-1（`product/` 的設定檔 `moto-app-config/1`、Rider Profile 檔與錨點檔的格式、元件的讀取與 BE-3 的就緒判定、由保存區提供 `PaceInputs`）、CONF-2（產品的路線解析：詞彙表 → 錨點 → Snapshot Mode 的快照，目標 GPX 由記憶體中的位元組，沒有引擎時 `routing_unavailable`）、CONF-3（`PlanContext.route_tools` 在路線解析之後、準備之前綁定暮光終、加油站、路況與規則 3，錯誤不是 Outcome；產品的依路線工具；`EV-ROUTE` 的 OSM 出處）、CONF-4（逐段天氣表依規則 3 的範圍分組、UNKNOWN 不顯示為低、去程提醒、預報時段與 TI-SRC-HORIZON 的固定文字、路線的 OSM 出處）、CONF-5（只讀 `ANTHROPIC_API_KEY` 的金鑰讀取、每個行程一個 `SpendAuthorization`、`--config` 的正式入口、目標 GPX 依路徑讀取、Snapshot Mode 在沒有新路線請求時固定開啟、R-42-CONF-1、TI-APP-ERR-2）；可放掉的 CONF-6（W-TGPX-TURN，R-2）與 CONF-7（節流與識別資訊之後的新路線請求，R-3），各附揭露文字；D-39 的凍結檔與 `planner/llm/` 不修改；沒有 Lightweight 項目，真實檔案屬 W-LIVE-2；Q-CONF-1（憑證）、Q-CONF-2（識別與網路）D-19 不適用，Q-CONF-3（天氣表的列）D-19 適用，皆建議 (A)；CONF-2 現在 implementation-ready，其他依 KB-2、ING-2、ING-3 的結案；SPEC-CONF phase acceptance 預定 12/11，之後 AB-8 可以判定；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。

## 16. Clarifications（2026-12-03，CONF-2 #83 的 DA concern；`decision-20261203-issue83-qda.md`）

由 Design Authority 依 #83 worklog 第 10 節的 C-1～C-3 寫定；上文沒有改動。CL-CONF-1 補正 DD-CONF-7 (2) 的遺漏（使它與 SPEC-PLN 的 UN-1 及 DD-CONF-3 一致），CL-CONF-2、CL-CONF-3 是釐清；都不改變 accepted 語義（治理 §5.3 第 2 類）。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-1 | DD-CONF-7 (2)、DD-CONF-3、DD-CONF-15 (2)；UN-1、PD-PRO、CL-PLN-13 (3)；CONF-2、CONF-5 | **出發錨點作為起點。** `ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None)`：`start_anchor` 是 None 或 `kind = start_anchor` 的 `PlaceOption`（Profile 的 `start_anchor`）；型別、種類不符或它的代號在詞彙表中 → 建構時固定訊息的例外。**只有起點**可以是出發錨點：起點的 `kind` 是 `start_anchor`、`ref_id` 等於建構時給的代號、`entry_ref_id` 是 null、錨點檔有它 → 接受，`definitions` 含它的錨點（原值）；其他情形（沒有給 `start_anchor`、代號不同、沒有錨點、`kind` 不是 `start_anchor`、出現在終點或 via）照舊 `routing_unavailable`、不呼叫 `get_route`；`waypoints` 照舊只來自 via。**CONF-2 在 R1 之前以 targeted correction 實作**（`product/resolver.py`、`tests/test_product_resolver.py`、worklog 追加），新增 AC(10)（全文見 `decision-20261203-issue83-qda.md` 第 1 節）。**CONF-5** 以 Rider Profile 檔的 `start_anchor` 建構 resolver，Issue 新增 AC(14)（同一 record 第 1 節） |
| CL-CONF-2 | DD-CONF-3 (2)、DD-CONF-7 (2)、(6)；CL-R1-2；TI-CONF-E2KEY、TI-CONF-LIVE2-FILES；CONF-1、W-LIVE-2 | **公路代號的錨點與定義的一致性。** (1) `request_key` 對地點的 `ref_id` 與非 null 的 `entry_ref_id` 都要求定義，所以公路目的地的**公路代號本身**也必須在錨點檔中；它的值只作為 `request_key` 的定義，路線請求中公路的位置仍是進入端的錨點。(2) 錨點值原樣進入 `definitions`（不轉型）；只有以逐位相同的定義（相同的數值與 JSON 型別、只有 `lat`、`lon`）建立的快照，Snapshot Mode 才會命中。TI-CONF-E2KEY 與 TI-CONF-LIVE2-FILES 增列：W-LIVE-2 的錨點檔必須與建立所用快照時的定義逐位相同，含公路代號本身 |
| CL-CONF-3 | §6.0「合成資料」；全部 CONF Tickets | §6.0 的「時間使用 2030 年的合成時刻」適用於 Ticket **新產生**的合成資料。沿用追蹤中、已經審查確認為合成的既有 fixture（例如 `tests/test_integration_pln.py` 的合成世界）時，保留它們原本的時刻與座標，worklog 必須寫明沿用的 fixture 與理由；這不是偏離 |

## 17. Clarifications（2026-12-03，CONF-1 #82 的 DA concern；`decision-20261203-issue82-qda.md`）

由 Design Authority 依 #82 worklog 第 10 節的 C-1、C-2 寫定；上文沒有改動。CL-CONF-4 修補 DD-CONF-4、DD-CONF-5 與 §6.1 AC(5) 的指名方式（規則本身不變），CL-CONF-5 是 AC 範圍的釐清；都不改變 accepted 語義（治理 §5.3 第 2 類）。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-4 | DD-CONF-1、DD-CONF-4、DD-CONF-5、§6.1 AC(5)；BE-4、R-39-CONF-1；CONF-1、CONF-5、之後修改 BE-4 的 work item | **BE-4 規則在產品中的對照實作。** (1) DD-CONF-4、DD-CONF-5、AC(5) 中的 `summary_from_store`、`profile_summary_from` 讀作「與 BE-4 相同的規則」：`product` 以自己的 `product.components.pace_summary_from` 套用，不匯入 `app/`（DD-CONF-1 不變）；不把規則移到 `pace/`（FM-6、D-39）或 `history/`。(2) 與 `app/mtc_app/backend.py` 的 `profile_summary_from` 逐案比對（接受與拒絕、接受時每一個欄位）的測試是**常設條件**：必須留在完整 pytest 中；之後修改任一方的 work item 都必須使它照舊通過，不得刪除或放寬；需要不同的規則時屬 BE-4 的修訂（DA derivation）。(3) 畫面上的摘要只有 BE-4 一個來源：CONF-5 的 `ConfiguredBackend.profile_summary()` 在 `profile_store()` 是 None 時回傳 None，不回傳產品的 `PaceSummary`；有保存區時頁面以 `app` 的 `summary_from_store` 顯示。CONF-5 的 Issue 新增 AC(15)（全文見 `decision-20261203-issue82-qda.md` 第 1 節）。CONF-1 不需要 correction |
| CL-CONF-5 | §6.1 AC(1)；DD-CONF-3；CONF-1、CONF-5、CONF-6 | AC(1) 的「錯誤訊息與 `repr`」指 CONF-1 **新增**的型別與例外。CONF-1 回傳的既有型別（`planner.profile.RiderProfile`、`PlaceOption`、`PlaceVocabulary`、`kb.store.KnowledgeBase`、`history`、`sources` 的型別）的 `repr` 依各自的 Spec，不在 AC(1) 的範圍，`planner/` 不因此修改；`product` 的任何程式都不得把它們的 `repr` 或 `str` 放入錯誤訊息、標準輸出、log、session state 或畫面 |

## 18. Clarifications（2026-12-03，CONF-3 #84 的 DA concern；`decision-20261203-issue84-qda.md`）

由 Design Authority 依 #84 worklog 第 10 節的 C-1 與 O-1～O-3 寫定；上文沒有改動。CL-CONF-6 修正 §6.3 的 AC(1) 與檔表之間、本 DA 遺漏的衝突，CL-CONF-7 是更正與釐清；都不改變 accepted 語義（治理 §5.3 第 2 類）。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-6 | DD-CONF-10 (2)、§6.3 AC(1) 與檔表；SPEC-KB DD-KB-6 (1)；CONF-3 | **`PlanContext` 欄位順序的既有 SPEC-KB 測試。** `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 固定 KB-2 當時的完整欄位清單，任何新增的欄位都使它失敗。§6.3 的檔表增列這一個測試函式（只限它的本體）；AC(1) 讀作「既有測試不變而通過，但這個測試的欄位順序斷言改為：`route_tools` 最後且預設 None、`knowledge` 倒數第二且預設 None、其餘 11 欄（`profile` … `now`）順序不變」；函式名稱不改，函式內加註解引用本列。CONF-3 在 R1 之前以 targeted correction 修改並重跑完整 pytest（細節見 `decision-20261203-issue84-qda.md` 第 2 節）。DD-KB-6 (1) 的目的（有預設值、加在既有欄位之後、`None` 時行為不變）照舊成立；SPEC-KB 的 phase acceptance 不重開 |
| CL-CONF-7 | §6.0、DD-CONF-11 (5)、§6.3 AC(4)；TI-CONF-LIVE2-FILES；全部 CONF Tickets、W-LIVE-2 | (1) §6.0 的「`tests/test_e2_groups.py` 的 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`」更正為 `tests/test_e2_runner.py` 的同名測試（要求不變）；之後建立的 CONF Issue 使用更正後的檔名。(2) `EV-AREA` 的 `source` 固定為「內政部國土測繪中心 鄉鎮市區界線（1140318 版）」，只在設定的鄉鎮檔是該版本時正確；W-LIVE-2 必須使用該版本的鄉鎮檔（TI-CONF-LIVE2-FILES 增列），改用其他版本之前須由另一個 work item 更新這個字串。(3) 兩縣市的路線得到 `R3_AREA_UNMAPPED`（UNKNOWN）符合 DD-CONF-11 (5) 與 §6.3 AC(4)，不新增專用代碼 |

## 19. Clarifications（2026-12-03，CONF-4 #85 的 DA concern；`decision-20261203-issue85-qda.md`）

由 Design Authority 依 #85 的 C-1 寫定；上文沒有改動。CL-CONF-8 修正 §6.4 的檔表遺漏的衝突；用語規則（E-7、DD-CONF-19）不變，不改變 accepted 語義（治理 §5.3 第 2 類）；SPEC-APP 的 phase acceptance 不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-8 | DD-CONF-12 (3)、DD-CONF-19、§6.4 AC(3)、AC(7) 與檔表；SPEC-APP E-7、APP-4 AC(4)；DELTA §10；CONF-4、CONF-5 | **「警特報」只能出現在否定句。** §6.4 的檔表增列三個既有測試函式（只限函式本體）：`tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`、`tests/test_app_page.py::test_r40_2_no_forbidden_wording`、`tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts`。它們改為與 `tests/test_app_e2e.py` 的 `check_wording` 相同的規則：`FORBIDDEN_WORDING` 中其他的詞照舊禁止；每個字串移除所有符合 `不是[^。]*警特報` 的片段之後不得再含「警特報」。共用常數 `FORBIDDEN_WORDING` 與其他既有測試不改；不得以拆開字串或執行時組合規避。之後 `app/mtc_app/texts.py` 以一個逐字等於 UI-0 `HIGH_RAIN_CLASSIFICATION_NOTE` 的字串常數加入第二句（`app/` 不匯入 `ui0_texts`）。CONF-4 在 R1 之前以 targeted correction 處理並重跑完整 pytest（細節見 `decision-20261203-issue85-qda.md` 第 3 節）；CONF-5 的全頁用語掃描使用同一規則 |

## 20. Clarifications（2026-12-03，CONF-4 #85 的 DA concern C-2；`decision-20261203-issue85-qda-2.md`）

由 Design Authority 依 #85 的 C-2 寫定；上文沒有改動。CL-CONF-9 補正 CL-CONF-8 遺漏的位元固定；不改變 accepted 語義（治理 §5.3 第 2 類）；SPEC-APP 的 phase acceptance 不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-9 | CL-CONF-8；§6.4 的檔表；SPEC-APP R-41-1（CL-APP-14 (i)、CL-APP-22）；前例 CL-ING-7 (3)；CONF-4 | **R-41-1 的允許清單。** §6.4 的檔表再增列 `tests/test_app_results.py` 的兩個模組常數，只限：(1) `AUTHORIZED_LINES` 在既有 5 對之後追加 2 對，分別是 CL-CONF-8 授權的 `test_e7_no_forbidden_wording_in_the_page_texts` 與 `test_r40_2_no_forbidden_wording` 的 (APP-2 版本 `635b077` 中被取代的本體文字, 修改後的文字)，只涵蓋該函式本體之內的行；(2) `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 中期望的起始行清單改為原本的 `[321, 511, 1045, 1160, 1448]` 加上以守衛同樣的 difflib 算出、只落在那兩個函式本體內的新起始行（不符時停止並回報）。`APP2_PAGE_TEST_SHA256`、既有的 5 對、守衛函式的其他部分與名稱都不改。CL-CONF-8 的其他內容不變。`tests/` 中沒有其他固定 `tests/test_app_results.py` 或 `tests/test_app_page.py` 內容的雜湊；LF 的檢查與 `test_r41_1_the_page_test_still_passes_in_full` 仍適用。R1 的五項核對見該 decision record 第 3 節 |

## 21. Clarifications（2026-12-04，CONF-5 #86 的 DA concern C-1～C-3 與 O-1；`decision-20261204-issue86-qda.md`）

由 Design Authority 依 #86 worklog §9 寫定；上文沒有改動。CL-CONF-10、CL-CONF-11 補正本 DA 在 §6.5 遺漏的既有守衛（規則本身是 DD-CONF-1、DD-CONF-14、DD-CONF-15 已寫定的內容），CL-CONF-12 是釐清；都不改變 accepted 語義（治理 §5.3 第 2 類）；SPEC-PLN、SPEC-APP 的 phase acceptance 不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-10 | §4 第 6 項、DD-CONF-1、DD-CONF-14 (2)、SCONF-AC4；SPEC-PLN LM-4、SPLN-AC4、DD-PLN-2、E-9；D-43、D-45；前例 CL-CONF-6；CONF-5、CONF-6、CONF-7 | **SPEC-PLN 的兩個守衛。** §6.5 的檔表增列 `tests/test_planner_pln5.py` 的兩個函式本體（只限本體）：`test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` 改為「`src/moto_copilot` 中名為 `SpendAuthorization` 的呼叫恰好一個，在 `product/backend.py`、在函式之內、沒有 keyword、兩個位置引數依序是屬性 `cap_usd`、`reference`」；`test_e9_nothing_outside_planner_llm_imports_it` 改為「`planner/llm/` 以外只有 `moto_copilot.product.backend` 可以匯入 `planner.llm`，而且只限 `budget`、`transport`、`steps`」；兩者對 `app/*.py` 的檢查一字不改。該檔沒有被雜湊或允許清單固定（只有 LF 的檢查）。`product/backend.py` 以外的匯入或建立須另有 DA 裁決。細節、突變 N1～N6 見該 record 第 2.4 節、第 6.3 節 |
| CL-CONF-11 | DD-CONF-1、DD-CONF-15 (1)；SPEC-APP DD-APP-3、E-8、R-41-1；CL-CONF-9、CL-ING-7 (3)；CONF-5 | **`app/main.py` 的 `--config` 與 `tests/test_app_page.py` 的固定。** `app/main.py` 已在 §6.5 的檔表（確認）。§6.5 的檔表增列：`tests/test_app_page.py` 的 `_allowed` 本體在最後的 `return False` 之前插入逐字的 3 行（只有 `main.py`、只有 `from moto_copilot.product.backend import` 的 `ENTRY_ENV_FILE`、`load_backend`）；`tests/test_app_results.py` 的 `AUTHORIZED_LINES` 追加第 8 對、期望的起始行加上一個落在 APP-2 版本 `_allowed` 本體內的值（預期 1346，以守衛的 difflib 核對，不符時停止）、註解追加一行，`APP2_PAGE_TEST_SHA256` 不變；`tests/test_app_weather.py::test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` 的本體只把 `[-2:]` 改為 `[5:7]`、`== 7` 改為 `== 8`。`main.py` 的規則（`argparse` 的 `parse_known_args()`、不 `import sys`、`st.cache_resource`、`env_file=ENTRY_ENV_FILE`、在 PG-5 的 `try` 之內）、測試不得開啟 repo 根目錄的 `.env`、AC(1)～(5)、(11) 經 `main.py --config` 重做、突變 N7～N12，見該 record 第 3、6 節 |
| CL-CONF-12 | DD-CONF-8、§6.5 AC(5)；SPEC-APP FI-6；`decision-20261118-issue12-ui0.md` C-2；CONF-5、W-LIVE-2、SPEC-DOC v3 | **AC(5) 的 session state 指應用程式寫入的狀態**，不含 FI-6 欄位自己的值。測試的排除收緊為只限該元件自己的狀態、值必須等於輸入的路徑文字；應用程式不得把路徑複製到其他鍵。截圖、影片、README、evidence 中 FI-6 的欄位只能是合成路徑或空白（TI-CONF-DOC、TI-CONF-LIVE2-FILES 增列） |
| TI-CONF-FUEL-FMT | §6.5 AC(7)、R-42-CONF-1、RS-12；SCONF-AC2；owner DA（SPEC-DOC v3） | 「採用的條件」的出發油量以整數顯示（`plan.fmt_pct`），規劃使用輸入的一位小數值。不屬 CONF-5；`DESIGN.md` §12 揭露；若要改格式，須另一個 work item 與 DA 的範圍決定。SIA 寫明去處，不記為已涵蓋 |

## 22. Clarifications（2026-12-04，CONF-6）

由 Design Authority 依 #87 worklog §9 的 C-1～C-3 寫定（`decision-20261204-issue87-qda.md`）；上文沒有改動。CL-CONF-13 依 §6.0、DD-CONF-16 與 §6.6 AC(3) 的字面寫定 CLI 輸出追問題目的方式，CL-CONF-14 補上 DD-CONF-16 沒有列出的 exit code，CL-CONF-15 是實作的條件；都不改變 accepted 語義（治理 §5.3 第 2 類）；SPEC-PLN、SPEC-R1 的 phase acceptance 不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-13 | §6.0、DD-CONF-16、DD-CONF-18、§6.6 AC(2)、AC(3)；SPEC-PLN UN-2、UN-2a、UN-4、CQ-4～CQ-7；CONF-6、SPEC-DOC v3 | **追問的題目不輸出引用的行程描述。** 題目中的 `source_text` 是行程描述的一部分，不得出現在 CLI 的標準輸出或標準錯誤。CLI 只輸出允許清單中的題目：`plan.texts` 的 `TX_Q_TRIP`、`TX_Q_DDUR`、`TX_Q_DINT` 原樣；五個引用樣板（`TX_BREAK_PLACE_QUESTION`、`TX_BREAK_DIRECTION_QUESTION`、`TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN`、`TX_Q_DIR_PLACE`、`TX_Q_BDUR`）以前綴＋後綴＋非空引用比對、恰好一個符合時輸出 `template.format(source_text=TX_CLI_QUOTE_HIDDEN)`，`TX_CLI_QUOTE_HIDDEN`＝「（這裡引用的行程描述不在命令列顯示）」（DD-CONF-18 的 CLI 文字）；其他任何題目 → 標準輸出什麼都不寫、`TX_CLI_PROGRAM`、exit 4（全有或全無）。選項原樣輸出。AC(2) 讀作「遮蔽後的題目與選項」。CONF-6 在 R1 之前以 targeted correction 實作（T1～T4、突變 K1～K4，見該 record 第 5 節） |
| CL-CONF-14 | DD-CONF-16；SPEC-PLN RN-1；CONF-6 | **DD-CONF-16 沒有列出的結果。** `RefuelUnsupported`、`BreakBlocked`（原因在騎士的輸入）→ exit 2；`PlannerUnavailable`、`PreparationFailed`（這次規劃沒有完成）→ exit 4（DD-CONF-16 的 4 讀作「這次執行沒有完成」）。四者的標準錯誤都只有「沒有產生 PlanResult：{kind}」，不輸出它們的 `message`／`messages`。`--json` 寫不進去 → exit 2、`TX_CLI_JSON_UNWRITABLE`、不顯示路徑。CONF-6 的現行實作符合，不需要修正 |
| CL-CONF-15 | DD-CONF-8、DD-CONF-16、§6.6 AC(1) 與檔表；CL-R1-18、CL-R1-22；CONF-6、CONF-7 | **CLI 讀取後端的 holder。** 為了在呼叫 Planner 之前以 `routing.target_gpx` 的規則核對折返位置，`product/__main__.py` 可以在 `_held_bytes` 一處唯讀存取同一套件的 `ConfiguredBackend._staged`（再呼叫公開的 `GpxHolder.get`）；不得存取其他私有屬性或方法，不另開 GPX 檔；holder 沒有給出 `bytes` → `TX_CLI_PROGRAM`、exit 4、不呼叫 Planner。不授權修改 `product/backend.py`。CONF-6 的 correction 補上對應的測試與 AST 固定（T5、T6、K5、K6）。修改 `_staged` 的之後的 work item（例如 CONF-7）必須使 `tests/test_product_cli.py` 照舊通過；需要修改 `__main__.py` 時另有 DA 裁決 |

## 23. Clarifications（2026-12-04，CONF-7 #88 的 DA concern C-1～C-4；`decision-20261204-issue88-qda.md`）

由 Design Authority 依 #88 worklog §9 寫定；上文沒有改動。CL-CONF-16 補正本 DA 在 §6.5、§6.7 遺漏的既有守衛與 CONF-5 測試的前提（規則本身是 DD-CONF-1、DD-CONF-9、DD-CONF-17 已寫定的內容），CL-CONF-17 是 DD-CONF-7 (5)、(6)、CL-CONF-2 (1) 與 CL-R1-5 的組合，CL-CONF-18 依 `DESIGN.md` §4、NFR2 與 H-2 判定 3.2 第 3 項的既有文字，CL-CONF-19、CL-CONF-20 是實作與測試的細節；都不改變 accepted 語義（治理 §5.3 第 2 類）；SPEC-APP、SPEC-PLN、SPEC-R1 的 phase acceptance 與 CONF-5 的結案不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-16 | DD-CONF-1、DD-CONF-7 (4)、DD-CONF-9、DD-CONF-15、DD-CONF-17 (3)、(5)、(6)、§6.7 的檔表；CL-CONF-11、CL-CONF-15；前例 CL-CONF-6、CL-CONF-10；CONF-7 | **engine 的接法與檔表。** (1) `ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None, clock=None)`：`engine` 是 None 或 `isinstance(engine, ValhallaClient)`（由 `moto_copilot.routing` 套件匯入）；其他 → `ValueError("ProductResolver engine must be a routing.ValhallaClient or None (DD-CONF-17)")`；resolver 不建立 client、不匯入 `routing.valhalla`、`routing.http_transport`；`repr` 不變。(2) `load_backend(…, route_transport=None)`：設定檔合格時建立一個 engine——None → 在函式內 `from ..routing.http_transport import valhalla_client`、`valhalla_client(clock=<後端的 clock>)`；給了（必須 callable，否則 `TypeError`）→ `ValhallaClient(route_transport, clock=<後端的 clock>)`；`live_routing = True`；每次 `new_context` 共用同一個 engine。`app/main.py` 不修改。(3) §6.7 的檔表增列（只限本體、函式名稱不改）：`tests/test_product_resolver.py::test_ac4_a_resolver_takes_no_engine_before_conf7`（新訊息；`ValhallaClient` 可以建立）、`::test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes`（拿掉 `ValhallaClient`、加上 `valhalla_client`、`https_transport`、`http_transport`；`ValhallaClient` 只能是 `isinstance` 的第二個引數，不被呼叫）；`tests/test_product_backend.py::test_be1_the_other_methods`（`live_routing is True`）、`::test_dd_conf1_the_new_modules_import_only_what_they_may`（只對 `backend.py` 另外允許恰好 `moto_copilot.routing` 與 `moto_copilot.routing.http_transport`）；`tests/test_app_product_entry.py` 只新增一個 autouse fixture，把 `ConfiguredBackend.live_routing` 固定為 False（CONF-5 的測試是 DD-CONF-9 False 分支的證據）。其他既有測試失敗時停止並回報。細節、AC(3)～(6) 的做法、突變 N1～N13 與 R1 的核對見該 record 第 2、6、7 節 |
| CL-CONF-17 | DD-CONF-7 (5)、(6)、DD-CONF-17 (3)；CL-CONF-2 (1)、CL-R1-5；CONF-7 | **`live` 請求的位置。** 去程：起點、依序的途經點、目的地；來回時回程：目的地、反向的途經點、起點。公路目的地的位置是 `entry_ref_id` 的錨點（公路代號本身的錨點只作為 `request_key` 的定義，不送出）。每個位置 `{"ref_id", "role", "lat", "lon"}`，`role` 是 `origin`、`via`、`destination`（回程不互換），座標是錨點檔的原值。Snapshot Mode 的請求照舊不帶 `positions` |
| CL-CONF-18 | CL-CONF-1、DD-CONF-3 (2)、§6.7 的高風險類別；`DESIGN.md` §4、NFR2；`decision-20261117-high-risk-categories.md` §3.2 第 3 項；D-49；`derivation-w-live-2.md` 第 2 項；CONF-7、W-LIVE-2、之後以 `live` 送出真實請求的 work item | **出發錨點在 `live` 中。** 依 `DESIGN.md` §4「起點在住家附近時，改用出發錨點（代替住家作為起點的公開地標）」，`live` 以 CL-CONF-1 的同一規則接受出發錨點作為起點並送出它的座標；§6.7 的「只用公開地標的錨點」依此讀。出發錨點必須是公開地標是錨點檔的資料規則（TI-CONF-LIVE2-FILES）；新快照只寫入設定的快照資料夾、不進 git。**TI-CONF-LIVE-RUN**：目前沒有 work item 被授權以真實錨點送出 `live` 請求；之後要送出的 work item 須在 derivation 列出地點與錨點檔的明確路徑，交 acceptor 依 RB-7(3) 與 D-21 的形式確認 |
| CL-CONF-19 | DD-CONF-17 (3)；`routing.get_route` 的 `now`、`find_reusable`；CONF-7 | **30 天重用的「現在」。** resolver 的 keyword-only `clock`（None 或 callable，否則 `TypeError`）只在 `live`、有 engine、地點都合格時呼叫，每次至多一次，以 `get_route(…, client=engine, now=clock())` 傳入；None → `now=None`。Snapshot Mode、目標 GPX、地點不合格時不呼叫。後端以 `clock=self._clock` 建立 resolver，同一個 callable 也是 engine 的 clock |
| CL-CONF-20 | DD-CONF-17 (1)、§6.7 的檔表；CONF-7 | **`tests/test_routing_transport.py` 的節流。** 該檔只新增一個 autouse fixture，以假時鐘（`sleep` 推進時鐘）的 `RequestThrottle` 取代模組的 `THROTTLE`；節流仍在路徑上，不是停用；其他行不改。真的 `THROTTLE` 由 `tests/test_routing_throttle.py` 固定 |
| TI-CONF-UA-DOC | TI-LIC-UA、D-49；`DESIGN.md` §12；TI-CONF-E2-VERIFY；owner DA（SPEC-DOC v3） | `DESIGN.md` §12 的 User-Agent 列改為現況（自 `b16c15b` 起送出 D-49 的字串並節流；E1、E2 的取得以通用名稱送出的歷史照舊揭露）；`routing/valhalla.py` 的 `USER_AGENT` 是 client 層的值、線上的值由 `http_transport` 決定（`valhalla.py` 在 CONF-7 不修改）；E1、E2 以凍結 commit 重現，在 HEAD 上重跑取得步驟會帶新的 User-Agent 並被節流，且需要另外的網路授權。CONF-7 放掉時照舊適用 |
| TI-CONF-LIVE-DOC | CL-CONF-18；NFR2；owner DA（SPEC-DOC v3；CONF-7 結案時） | `README.md`、`DESIGN.md` 寫明 `live` 模式把被引用的地標與出發錨點的座標（不含名稱、代號）送往 FOSSGIS e.V. 的公開 Valhalla 服務、出發錨點應是公開地標、新快照寫入設定的資料夾而不進 git、30 天內重用；不宣稱檔案或座標只留在使用者的電腦上 |

## 24. Clarifications（2026-12-04，SPEC-CONF SIA cycle 1 R1 的 SIA-SCONF-01、SIA-SCONF-02；`decision-20261204-spec-conf-sconf-ac2.md`）

由 Design Authority 依 SPEC-CONF 的 Spec Integration Audit（cycle 1、R1，`docs/governance/records/audit/spec-SPEC-CONF-c1-r1.md`，`Verdict: BLOCKING`；run record 事件 419）寫定；完整的裁決與理由在 `decision-20261204-spec-conf-sconf-ac2.md`。上文沒有改動；與本節衝突時以本節為準。CL-CONF-21 補上本 DA 在 §6 遺漏的 SCONF-AC2 承擔者（derivation gap，與 CL-ING-11、CL-KB-5 同性質），CL-CONF-22 是 SCONF-AC2 的讀法與 SCONF-AC1、SCONF-AC3、§10 的必然修正，CL-CONF-23、CL-CONF-24 是 non-blocking finding 的 disposition 與 SIA R2 的範圍；都不改變 accepted 語義（治理 §5.3 第 2 類），SPEC-CONF 的版本不變；CONF-1～CONF-7 的結案與 audit 不重開。

| ID | 依據；適用 | 內容 |
| --- | --- | --- |
| CL-CONF-21 | §6（新增 Ticket CONF-8）；§9 SCONF-AC2；§10；治理 §4.4、§4.7；orch-default §6；前例 CL-ING-11、CL-KB-5、CL-KB-8 | **CONF-8 SCONF-AC2 的整合測試**（Formal，SPEC-CONF 的第八張 Ticket）。它是 SIA cycle 1 R1 的 SIA-SCONF-01 的 targeted correction 的 worklog identity（SCONF-AC2 沒有既有 Ticket 承擔）；不是新 cycle。範圍、檔、AC、停止條件、§6.0 的讀法、依賴、高風險類別與結案見 §24.1（本列的一部分） |
| CL-CONF-22 | §9 SCONF-AC1、SCONF-AC2、SCONF-AC3；§10 | **SCONF-AC1** 改為：CONF-1～CONF-8 依 orch-default §7 結案（CONF-6、CONF-7 已結案，沒有放掉，D-44）。**SCONF-AC2** 依下列讀，條件不放寬也不增加：(a)「合成的保存區＋……鄉鎮檔」＝CONF-5 的合成世界（`tests/product_synthetic.py`、`tests/test_product_route_tools.py` 的 `World`、`tests/test_app_product_entry.py` 的 `store_round_trip`），沒有情境檔；(b)「以 `app/main.py --config` 的 AppTest 完成一條來回行程」＝AppTest 執行 `app/main.py`、`sys.argv` 含 `--config`，在 Snapshot Mode 按一次「規劃」得到 `result_kind` 為 `plan`、`trip_type` 為 `round_trip` 的 PlanResult（CONF-7 之後的 `live_routing` 不修補，開關由測試開啟）；(c)「PlanResult 通過 `validate_plan_response`」＝直接斷言 `plan.validate_plan_response(result) == []`；(d)「規則 1～4 的 Evidence 依序是……」＝`result["evidence"]` 中屬於 `EV-DUSK`、`EV-STATION`、`EV-ROAD`、`EV-FORECAST`、`EV-AREA` 的列，依出現順序恰好是 `EV-DUSK`、`EV-STATION`、`EV-FORECAST`、`EV-AREA`，`EV-ROAD` 不出現；`EV-ETA`、`EV-PROFILE`、`EV-ROUTE` 的位置不在條件內；(e)「天氣表的回程是規則 3 的範圍」＝`in_rule3_range` 恰好在回程的路段為 True（回程以不依賴 `in_rule3_range` 的方式判定），而畫面上組名為 `TX_WX_GROUP_RETURN` 的表恰好涵蓋這些路段、「去程」的表恰好涵蓋其他路段；(f)「說明有知識庫的出處（KB-2）」＝`planner_text_status` 為 `attached`、`citations` 非空，每一筆可追溯到知識庫中被檢索的條目（同代號、同 `title` 與 `locator`、是送給 EXPLAIN 的 `kb_excerpts` 之一），而且顯示在畫面的「出處」之下；(g)「畫面上的每一個時間、距離、百分比可追溯到 PlanResult」＝CONF-8 AC(6) 的「結果區」中每一個 `HH:MM`、`N%`、`N 公里` 與每一個 Metric 都依 SPEC-APP AC(11)（`tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field`）已審查的規則追溯到 PlanResult 的欄位，天氣表逐格追溯到 `WeatherSegment`（DD-CONF-12 (6)）；Profile 區塊（BE-4，由保存區產生，其追溯屬 SPEC-ING）與表單的輸入值（騎士的輸入）不是 PlanResult 的輸出，不在此條件內。SCONF-AC2 的證據是 CONF-8 結案 subject 中 `tests/test_conf_integration.py` 的 AppTest 測試；CONF-5 AC(3) 仍是 AB-1 接線的輔助證據，單獨不足以涵蓋 SCONF-AC2。**SCONF-AC3** 的 `<最終 subject>` 是 SIA cycle 1 R2 的 subject（CONF-8 結案之後）。**§10** 的順序改為：CONF-8 → R1 → SIA cycle 1 R2 → SPEC-CONF phase acceptance → W-LIVE-2 Phase B。AB-1 不因本項或 CONF-8 記為 PASS |
| CL-CONF-23 | §9 SCONF-AC6；SIA-SCONF-02（Low，non-blocking）；CONF-8 | **SIA-SCONF-02 的 disposition。** `tests/test_app_product_entry.py`（CONF-5 已結案的證據）不修改，`check_wording` 的詞表照舊（accept-as-is）。正式入口規劃後整頁含「一週」的禁用說法掃描由 CONF-8 AC(9) 承擔；天氣畫面與全部新文字由既有的 `tests/test_app_weather.py` 承擔；產品文字中沒有「一週」（SIA R1 的 C7）。SIA R2 不核對本項，只記錄去處；不延長 cycle |
| CL-CONF-24 | 治理 §4.4、§4.7；orch-default §6、§7 P10；Bindings 第 3.3、7 節 | **SIA cycle 1 R2 的範圍。** Record `docs/governance/records/audit/spec-SPEC-CONF-c1-r2.md`；`primary_reviewer` 依 Bindings 第 3.3 節（agy 的 R2 是 fresh context，MUST 重讀 R1 record 與修正後的證據）。Subject 是 CONF-8 結案（含 P8）之後的整合 subject S2，回歸的基準是 R1 的 subject `05ca4db`。Pack 只放路徑與識別：R1 record、`decision-20261204-spec-conf-sconf-ac2.md`、本節、CONF-8 的 Issue、worklog 與 R1 record、run record 的 CONF-8 結案區塊，以及派工者在主 checkout 取得的 `git diff --name-status 05ca4db..S2`、私有檔計數與派工者在乾淨 worktree 對 S2 的完整 pytest 輸出（agy 沙箱不能執行 git 與 AppTest）。**必須核對**：(a) SIA-SCONF-01 已解決——CONF-8 依 orch-default §7 結案（P1～P9、R1 closure record 存在），S2 中的 `tests/test_conf_integration.py` 以閱讀逐項涵蓋 CL-CONF-22 的 SCONF-AC2 (a)～(g)，派工者的完整 pytest 在 S2 通過且含新檔的測試；能執行時重跑 CONF-8 AC(8) 的對照與 M1～M3，不能時寫 NOT RUN 與原因、不記為已驗證；(b) 沒有回歸——`05ca4db..S2` 只有 `tests/test_conf_integration.py` 與 `docs/governance/records/**`，`src/`、`app/`、既有測試、`experiments/` 沒有差異，私有檔計數 0；其中若含其他 work item 的 commit，派工者在 pack 逐一列出其路徑，改到 `src/`、`app/` 或 `tests/` 時派 R2 之前回報 DA；(c) 只檢查修正直接產生或暴露的 blocking defects。**不在 R2 範圍**：§4.7 範圍 1、3、5 與 SCONF-AC4、AC6、AC7 不重審；SCONF-AC1 只核對 CONF-8 的加入；SCONF-AC3、AC5 只以 (b) 的 diff 與計數延伸到 S2；SIA-SCONF-02 只記錄 CL-CONF-23；新的 non-blocking findings 不延長 cycle。R2 沒有未解的 blocking → SIA closure，SPEC-CONF 的 DA phase acceptance 引用 R1、R2 兩份 record；R2 仍 blocking → exactly one Alternate Review（`spec-SPEC-CONF-c1-alt.md`），不派 R3 |
| TI-CONF5-WORDING | CL-CONF-23；owner DA | 之後任何經授權修改 `tests/test_app_product_entry.py` 的 work item，順帶在 `check_wording` 的詞表加入「一週」。不是新工作，不延長任何 cycle |

### 24.1 CL-CONF-21：CONF-8 SCONF-AC2 的整合測試

§6.0 全文適用，依下文「§6.0 的讀法」讀。CONF-8 的 Issue 內文必須逐字含本小節的全部內容（`decision-20261204-spec-conf-sconf-ac2.md` 第 8 節的草稿與本小節逐字相同；不一致時以本小節為準）。

- **範圍**：以 `app/main.py --config` 的 AppTest 規劃一條合成來回行程，實作 §9 SCONF-AC2（依 CL-CONF-22 讀）；另加一個不經 AppTest 的對照（AC(8)）。只寫測試，不修改產品程式、`app/`、既有測試或其他檔。
- **檔**：只新增 `tests/test_conf_integration.py`（UTF-8、無 BOM、LF）與 worklog。可以**匯入**（不修改）`tests/test_app_product_entry.py`、`tests/test_app_results.py`、`tests/app_support.py`、`tests/product_synthetic.py`、`tests/test_product_route_tools.py`、`tests/test_routing_engine.py`、`tests/test_integration_pln.py` 與它們匯入的測試輔助（含 fixture，例如 `via_main`）；不得匯入名稱以 `test_` 開頭的物件，不得 `from … import *`（避免重複收集）。缺少的輔助寫在新檔內。
- **AC**：
  - (1) **世界與入口**：在 `tmp_path` 以 `test_product_route_tools.World` 與 `product_synthetic.store_template` 建立 CONF-5 的合成世界（ING-2 格式的合成保存區、KB-1 格式的合成詞彙表與知識庫 `product_synthetic.kb_doc()`、合成錨點、以 `test_app_product_entry.store_round_trip` 存入的來回快照、合成預報快照、暮光終表、鄉鎮檔），`road_events` 為 null（沒有情境檔），設定檔的 `planner` 是合成的上限與出處。AppTest 執行 `app/main.py`，`sys.argv` 為 `["main.py", "--config", <設定檔>]`；`moto_copilot.product.backend.ENTRY_ENV_FILE` 換成 `tmp_path` 中只含假金鑰的 `.env`，環境中設假金鑰；`load_backend` 只以包裝補上新檔的腳本化 `client_factory` 與合成時鐘（`test_app_product_entry.via_main` 的做法，可以直接使用該 fixture）；`st.cache_resource` 在測試前後清除。斷言 `load_backend` 被呼叫一次、回傳 `ConfiguredBackend`、`readiness() == ()`。**不修補** `ConfiguredBackend.live_routing`（CONF-7 之後為 True）；在按「規劃」之前以 `F.K_SNAPSHOT` 的開關開啟 Snapshot Mode；開關不能開啟時停止並回報 DA。
  - (2) **規劃**：自由文字是 `test_app_product_entry.TEXT_ROUND`，其他欄位同 `test_app_product_entry.fill`。腳本化 client 依 system 回覆：UNDERSTAND → `test_app_product_entry.understand("round_trip")`；`planner.llm.explain_kb.EXPLAIN_KB_SYSTEM` → `{"text": "計畫狀態：CONDITIONAL。", "cited_doc_ids": ["KB-SYN-RAIN"]}`；REPLAN → `{"changes": []}`；其他 system（含 `prompts.EXPLAIN_SYSTEM`）→ 測試失敗；每一個請求都記錄。按一次「規劃」之後：`S.OUTCOME` 是 `run.PlanOutcome`；`result_kind` 為 `plan`；`route.trip_type` 為 `round_trip`、`route.route_source` 為 `routing`；`adopted_conditions.data_mode` 為 `snapshot`；推薦候選的計畫狀態為 `CONDITIONAL`；全程沒有 socket 連線，沒有建立 `anthropic.Anthropic`（AC(10) 的 guard）。
  - (3) **Schema**：`plan.validate_plan_response(result) == []`（直接斷言）。
  - (4) **Evidence**：`ids = [row["evidence_id"] for row in result["evidence"]]` 沒有重複；`"EV-ROAD" not in ids`；`[i for i in ids if i in {"EV-DUSK", "EV-STATION", "EV-ROAD", "EV-FORECAST", "EV-AREA"}] == ["EV-DUSK", "EV-STATION", "EV-FORECAST", "EV-AREA"]`；每一個候選的每一條規則結果的 `evidence_ids` 都在 `ids` 中；推薦候選規則 1 的 `evidence_ids` 含 `"EV-DUSK"`；規則 4 的 `result` 為 `UNKNOWN`、`evidence_ids == []`。
  - (5) **天氣表的回程是規則 3 的範圍**：(a) 資料：推薦候選的 `weather` 非空、`seg_index` 依序是 0～n−1；以**不依賴** `in_rule3_range` 與 `mtc_app.results` 的方式決定回程的路段（例如以 PlanResult 的折返檢查點，或以 `routes`／`routing` 的公開函式對 `store_round_trip` 存入的路線計算去程的路段數；所用方式與理由寫進 worklog），斷言 `in_rule3_range` 在回程的路段恰好為 True、在去程恰好為 False，兩者都非空。(b) 畫面：試算結果 tab 的天氣區中，組名依序恰好是 `plan.texts.TX_OPT_OUTBOUND`（「去程」）與 `mtc_app.texts.TX_WX_GROUP_RETURN`，各接一個 Dataframe；兩個 Dataframe 的「區段」欄涵蓋的 `seg_index + 1` 集合分別等於 (a) 的去程與回程；每一列的每一格等於新檔自己依 DD-CONF-12 (2) 與 D-42（相鄰、`in_rule3_range` 相同、預報時段、時段長度、降雨機率、分類都相同才合併）組成的 run，以 `plan` 的格式化函式與 `mtc_app.texts` 的固定樣板把 `WeatherSegment` 欄位格式化的結果；不得以 `mtc_app.results` 的 `weather_row`、`weather_runs`、`weather_groups` 產生期望值。
  - (6) **畫面數值的追溯**：「結果區」是 AppTest 樹以 `walk` 的順序位於「規劃」按鈕（key `F.K_PLAN`）之後的全部節點（PG-1 的 (4)～(8)：進度、追問、路線區、過期提示與兩個 tab），加上按鈕之前、由結果決定的 PG-3 標籤與 U-9 說明。新檔先斷言結果區含路線確認區塊的距離 Metric、四張卡片的 Metric、`T.TX_CONF_OSM` 與兩個 tab 的全部 Table／Dataframe，而結果區以外沒有 Tab、Dataframe，也沒有路線區或卡片的 Metric（Profile 區塊的 Metric 依 BE-4 由保存區產生，不在範圍內）。對結果區沿用 `tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field` 的規則，以該檔的 `allowed(result)` 為允許集合：每一個 `HH:MM`、`N%`、`N 公里` 都在允許集合中；每一個 Metric 依標籤比對（距離等於 `fmt_km(route.distance_m)`、餘裕在分鐘集合或「—」、其他在時間集合或「—」）；候選表（以欄名辨識）依該測試的方式逐列比對；天氣表依 AC(5)(b) 逐格比對；比對到的 token 總數大於 0。唯一允許的例外是逐字出現在畫面上的固定文字常數（`mtc_app.texts`、`plan.texts` 的模組常數）之中、不是由 PlanResult 格式化的 token：新檔以常數名稱逐一列出並斷言其出現次數。
  - (7) **知識庫出處（KB-2）**：EXPLAIN_KB 的請求至少一次；每一次的 payload 的 `kb_excerpts` 的 `doc_id` 依序字面等於 `["KB-SYN-RAIN"]`（DA 依 `kb_doc()` 的 `road_names` 與合成路線的道路名稱「合成公路」推得），每一項的鍵只有 `doc_id`、`excerpt`；`explanation.planner_text_status` 為 `attached`；`explanation.citations == [{"doc_id": "KB-SYN-RAIN", "title": "合成降雨機率說明", "locator": "合成章節"}]`，期望值由 `kb_doc()` 的條目欄位組成，不取自 result；畫面：試算結果 tab 有 `**出處**`（`T.LABEL_CITATIONS`），其後的 Markdown（去掉跳脫）含 `"- " + 標題 + T.TX_LIST_SEPARATOR + 位置`（以 `kb_doc()` 的欄位組成），`planner_text` 與 `T.TX_PLANNER_SUPPLEMENT` 都顯示；每一份 `user_text` 通過 LM-6（`serialized_problem`、`outgoing_problem` 都沒有問題）且不含 `kb_doc()` 條目的 `source.url`。
  - (8) **審查可重跑的對照（不經 AppTest）**：同一個世界與腳本化 client，以 `load_backend(<設定檔>, env_file=<tmp_path 的 .env>, client_factory=<腳本化>, clock=<合成時鐘>)` → `new_context` → `run.start_plan(<與 (2) 等值的 PlanForm，data_mode 為 snapshot>, ctx)`，對結果執行與 AppTest 測試共用的資料檢查函式（(3)、(4)、(5)(a)、(7) 的資料部分）；PlanForm 的組成方式寫進 worklog。這個測試不是 SCONF-AC2 的證據（SCONF-AC2 要求 AppTest），只是讓不能執行 AppTest 的審查環境可以重跑與做突變。
  - (9) **用語與金鑰**：規劃後整頁（`app_support.page_strings(at)` 的每一行）通過新檔的用語檢查：`test_app_product_entry.check_wording` 的詞表**加上「一週」**，以及 CL-CONF-8 的警特報規則（SCONF-AC6；CL-CONF-23）；假金鑰不出現在畫面、session state（含元件狀態）、標準輸出與標準錯誤。
  - (10) **隔離**：新檔的 autouse fixture 使用 `app_support` 的 network guard 與 client 計數（`apptest_socketpair`、`no_network_no_llm`），刪除開發者環境中的金鑰與端點變數，清空 `STUB`；另有一個測試確認 guard 生效。不開啟 repo 根目錄的 `.env`；不建立真的 Anthropic client（`client_factory` 一律注入）。除了 `tmp_path` 之下的檔，新檔自己的程式（模組層、fixture、測試函式）與情境執行期間不開啟 repo 中的其他資料檔；允許匯入的既有模組在匯入時、`tests/conftest.py` 在收集時的讀取不在此限（CL-KB-8 的同一讀法），但 `data/`、`.env` 與讀出金鑰值的禁令沒有例外。
  - (11) **突變**（在 repository 外的副本，只執行新檔）至少五個，都必須使 AppTest 測試失敗，M1～M3 也必須使 (8) 失敗：M1 KB-2 附加 `explanation.citations` 之處恆為空；M2 `planner/assemble.py` 的 Evidence 列使 `EV-AREA` 排在 `EV-FORECAST` 之前；M3 計算來回行程 `in_rule3_range` 的 planner 程式把去程與回程反轉；M4 `app/mtc_app/results.py` 天氣表「降雨機率」格顯示 `pop_pct + 10`；M5 `app/mtc_app/results.py` 的出發時刻卡片顯示的時刻加 1 分鐘。某個突變沒有使測試失敗時，加強測試使它失敗（不得把突變換成較弱的版本）；做不到時停止並回報 DA。worklog 記錄每個突變的改動與使測試失敗的斷言。
  - (12) **不修改與完整測試**：`git diff --name-status <派工 HEAD>..<結案 subject>` 只有新檔與 worklog；`src/`、`app/`、既有測試、`experiments/` 都不變；完整 pytest 通過（派工者在乾淨 worktree 的執行是正式證據），含 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`；worklog 列出 AC → 測試名稱，以及 SCONF-AC2（依 CL-CONF-22）的 (a)～(g) → 測試名稱。
  - (13) **用語（H-3）**：新檔的 docstring 與 worklog 寫明：回覆是腳本化的，結果只顯示程式怎麼處理這些回覆，不是語言模型的行為；不是 AB-1 的實際執行、W-LIVE-2 或 E2 的結果，AB-1 不因此記為 PASS；路線是合成的，幾何不是所寫地點之間的實際道路；合成知識庫條目不是公開出處的摘要；Snapshot Mode 的結果是資料快照，不稱為即時或真實的執行。
- **停止條件**：(4) 的順序或 (7) 的字面結果與執行結果不同；(5)(a) 找不到獨立的判定方式；(6) 有允許集合與列出的固定文字以外、不能追溯的 token；Snapshot Mode 的開關不能開啟；需要修改既有檔或產品程式才能寫成；或測試揭露產品行為的缺陷。都停止並回報 DA；不得改字面值、允許集合或產品程式去配合。
- **§6.0 的讀法**：§6.0「不得修改」對 CONF-8 另加 `src/` 全部、`app/` 全部與全部既有測試檔（只有新檔與 worklog 可以新增）；§6.0 的「合成資料」由 CONF-5 的既有合成產生器滿足（CL-CONF-3），本 Ticket 不寫 GPX；§6.0 最後一項的完整 pytest 依 AC(12)。
- **依賴**：CONF-1～CONF-7 結案（已滿足，run record 事件 418）。
- **高風險類別**：H-3（判定 3.3 第 3 項：驗收陳述的證據與其用語）；H-1（保守標示，測試面：判定 3.1 第 1 項所涉入口的測試；R1 核對 AC(9)、(10) 的金鑰與 `.env` 項）；H-2、H-4 不涉及（理由見 `decision-20261204-spec-conf-sconf-ac2.md` 第 4 節）。
- **結案**：依 orch-default §7，與 CONF-1～CONF-7 相同（含 R1）。CONF-8 的 R1 不是 SIA；SIA cycle 1 的 R2（CL-CONF-24）也不取代 CONF-8 的 R1。

Decision: CL-CONF-21（新增 Formal Ticket CONF-8，只新增 `tests/test_conf_integration.py`，經 `app/main.py --config` 的 AppTest 證明 SCONF-AC2 的全部條件，加上不經 AppTest 的對照與五個突變；含自己的 R1；SIA-SCONF-01 的 targeted correction，不是新 cycle）、CL-CONF-22（SCONF-AC1 改為 CONF-1～CONF-8；SCONF-AC2 的讀法 (a)～(g)；SCONF-AC3 的最終 subject；§10 的順序）、CL-CONF-23（SIA-SCONF-02 accept-as-is，「一週」的全頁掃描由 CONF-8 承擔；TI-CONF5-WORDING）與 CL-CONF-24（SIA cycle 1 R2 的範圍）寫定；高風險類別 H-1（保守，測試面）、H-3；不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。
