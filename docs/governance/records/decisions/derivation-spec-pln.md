# Derivation record — SPEC-PLN：主程式的確定性部分與 Planner 的 LLM 介面（G-PLN，mock-only）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-pln`（v1，2026-11-20） |
| Spec | **SPEC-PLN v1**＝第 2 節引用的既有段落（commit `cc29dec` 的內容）＋第 4 節的 DA 決定＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261120-oc1-run4.md`（第 5 節 frontier 第 1 列；CP-1 之後，HEAD `cc29dec`，`0e45d77..cc29dec` 只改 run record） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/ui`、`docs/requirement` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD`，exit 0） |
| 同一次 derivation | **SPEC-CON v1**（`derivation-spec-con.md`）、**SPEC-VAL v1**（`derivation-spec-val.md`）。本 record 承載三份 Spec 共用的 boundary determination（第 3 節）、BLOCKED 清單（第 5 節）、tracked items 的歸屬與 acceptor 事項（第 9 節）與 run 的 implementation-readiness 結論（第 8.4 節） |
| 跨 Spec 的依據 | first-run derivation §4、§6（G-PLN、G-VAL、G-CON、G-SRC 列）；SPEC-B1、SPEC-R1、SPEC-UI0、SPEC-E1、SPEC-RTE 的 phase acceptance；`decision-20261120-pd5-model.md`；`decision-20261120-e1-freeze-preparation.md` §1.2、§7、§11；`decision-20261117-high-risk-categories.md` |
| Lane | Formal（Spec＋Tickets＋Orchestrator）：六張 Ticket 與依賴（治理 §3.6-C）；Must 模組 `planner` 的設計基線（§3.6-B） |
| Tickets | PLN-1～PLN-6（第 6 節）。Issues 待建立 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義。**SB-6 由本 DA 審查完成，就 OC-1 §5 的閘門而言關閉**（第 4.2 節）。「主程式」對應到 `src/moto_copilot/planner/`（DD-PLN-1）。PLN-1～PLN-6 只需合成資料與 mock，**implementation-ready（Issue 建立後）**；**任何真實的 LLM 呼叫都 BLOCKED**（W-PLN-LIVE，RB-4、C-1，acceptor）。不觸及 FM-6。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：Must 模組 `planner`；FR1（行程描述、追問、來回與單向、期限）、FR6（重新規劃、無可行解的說明）、NFR1～NFR5；§2.3 Scope Matrix 的 Agent 架構列（單一 Planner LLM＋確定性工具＋獨立 Validator）。
- OC-1 §2.3：私有資料不送第三方；付費只授權 C3 的 US$3（RB-4）；模型依 PD-5（已定案：`claude-sonnet-5-5`）。
- OC-1 §3.1：AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-10、AB-13 的部分（第 7 節）；§3.2：mock 的結果不算 AB-1、AB-9 的實際執行。
- OC-1 §4.1：DA derive `planner` 的 Spec 與 Tickets。§5：SB-6 關閉前不得納入 Tickets。§9.1 C-1：AB-1、AB-9 在另有額度前只能 BLOCKED。
- run record 第 1 節：不新增 API 支出，Planner 的測試只用 mock；不改 FM-6；不讀 `data/`；不 push。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| `DESIGN.md` §3 | ①–⑧ 架構；設計原則 1～6 |
| `DESIGN.md` §4.1 | 元件表（Planner、各工具、Validator 的輸入輸出）；路線工具；Rider Profile；騎士明確要求的休息（O-2、Q-1）；出發油量必填 |
| `DESIGN.md` §4.2 | 期限的語意；規則 1–5；計畫狀態與排序；規則 5 的固定模板優先 |
| `DESIGN.md` §8 | Algorithm 1 第 01～26 行與其說明；測試規格第 9～15 項 |
| `DESIGN.md` §9.1、§9.2 | `planner` 的位置與依賴、送給語言模型的限制；LLM 選型的設定（effort `medium`、max_tokens 4096、不送取樣參數、不啟用 fallback、端點固定） |
| `docs/spec/SPEC-001-plan-schema.md` | §2「隱私」「對語言模型的隱私」；4.1（PlanRequest、RouteRequest、PlaceRef、BreakArrangement、騎士明確要求的休息的十項規則、BreakRequest、RefuelStop、ConflictNotice）；4.2；4.3；4.9；4.12；4.13；5.5；7.1、7.4、7.7、7.8、7.10、7.11 第 9 項；**7.12 全部**；第 9 節 S3、S12～S15、S18、S19、S21、S22、S25、S26、S41、S46～S52、S65～S67、S81～S85、D9～D15、RI-1～RI-3 |
| `docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` | §2.6（預設休息的安排） |
| `docs/cr/CR-01-appendix/ui0_decision_table.md` | U-1、U-2、U-3、U-8、U-10～U-12、U-22 |
| `decision-20261120-pd5-model.md` | 模型 `claude-sonnet-5-5`；第 2 節（API 支出未授權）；第 3 節的技術須知 |
| `experiments/llm_smoke_test/smoke_test.py`（只讀原始碼） | `AnthropicModel`（`base_url` 固定、`output_config={"effort": …}`、不送 thinking 與取樣參數、不啟用 fallback、拒答記為失敗）；`check_endpoint`；`Budget`；`_parse_plan`（取第一個 `{` 到最後一個 `}`、`json.loads`、`jsonschema.validate`）；`PRICES` |
| 既有程式（引用，不修改） | `routing.get_route`、`AdoptedRoute`、`RouteFailure`、`SnapshotStore.load`、`acquired_at`；`routes.build_catalog`、`RouteCatalog`、`check_category_scheme`、`compute_ridden_share`、`CatalogError`、`SegmentingError`、`CategorySchemeMismatchError`、`CatalogRebuildError`、`CoverageError`；`pace.compute_eta`；`contracts.validate.checkpoint_arrival`、`validate_eta_output`；SPEC-CON 與 SPEC-VAL 的全部公開函式 |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：Planner 的工具呼叫迴圈 PLANNER_ACQUIRE（Algorithm 1 第 08 行）與第一次規劃的加油策略（W-PLN-ACQ）；路線請求到引擎請求的解析與詞彙表（G-RREQ、G-KB）；知識庫與出處（W-PLN-KB）；預報、暮光終、加油站、路況資料的取得（G-SRC）；規則 3 的判定（W-VAL-R3）；Streamlit 的整合與畫面（G-APP）；E2 的 A1、A2 與 Runner（G-E2）；真實的 LLM 呼叫（W-PLN-LIVE）；Rider Profile 檔案的讀取（G-APP／G-RREQ）。

## 3. Boundary determination（三份 Spec 共用）

**在 OC-1 boundary 內。**

### 3.1 first-run G-PLN 列的前提逐項判定

| 前提 | 判定 | 誰 | 結果 |
| --- | --- | --- | --- |
| SB-5／C3、PD-5 | C3 的 LLM 部分已執行兩次（W-C3，R2 PASS），acceptor 已選定 `claude-sonnet-5-5`；C3 整體仍不是 PASS（氣象署授權碼） | acceptor（已完成） | 不再擋 G-PLN 的 derivation；氣象署部分擋 G-SRC 與 W-VAL-R3 |
| SB-6（7.12 第 1、3–7 項待審查） | **本 DA 審查完成**（第 4.2 節）。依 first-run derivation 第 6 節補充（SB-6 不需要 acceptor 也能關閉）與 Bindings 第 2.6 節 | DA | 就 OC-1 §5 的閘門而言 **CLOSED**；PLN-1 可以納入。SPEC-001 §11.1 狀態列的文字同步屬 G-DOC |
| 「主程式」沒有模組對應 | **對應到 `src/moto_copilot/planner/`**（DD-PLN-1）。DESIGN §9.1 的 `planner` 列是「Planner（LLM 與工具呼叫迴圈）」，主程式是同一個 Must 模組內、在 LLM 之外執行的確定性部分；以子模組與 AST 測試隔開 | DA | 不新增模組列，不改變 §9.1 的範圍 |
| 依賴 G-RTE | SPEC-RTE 已 phase-accepted | — | 成立 |
| 依賴 G-VAL | G-VAL 中不依賴 SB-3／SB-4 的部分由本次的 **SPEC-VAL** derive；規則 3 的判定 BLOCKED（W-VAL-R3），以注入的介面接收 | DA | 成立（規則 3 除外） |
| 依賴 G-CON | Plan Schema 中不依賴 SB-3／SB-4 的部分由本次的 **SPEC-CON** derive（含 SB-10 的逐項審查） | DA | 成立（WeatherSegment 除外，W-CON-WX） |
| 依賴 G-SRC | 本 Spec 不取得任何資料：暮光終、加油站、路況以已定義形狀的輸入注入（TL-\*）；讀取與正規化屬 G-SRC | DA | 主程式可以 derive 並以合成輸入測試；產品的實際執行要等 G-SRC |
| 開發的 LLM 支出未授權 | Planner 的程式只以 mock 測試；真實呼叫的路徑在程式中預設拒絕（LM-4）。任何真實呼叫 | **acceptor** | **BLOCKED**（W-PLN-LIVE） |

### 3.2 其他判定

1. **範圍。** 本 Spec 實作 DESIGN §8 Algorithm 1 中不需要 G-SRC、G-KB、G-RREQ 的部分：第 01、02 行（UNDERSTAND 與追問）、第 03～04 行的接線（路線解析本身由注入的 resolver 執行）、第 05～17 行（候選、迴圈、評估、狀態、排序）、第 18～20 行（REPLAN 與合法性）、第 21～26 行（不可行報告、固定模板、EXPLAIN、規則 5）。第 08 行 PLANNER_ACQUIRE 需要 G-SRC 的工具介面，**不在本 Spec**（W-PLN-ACQ）；在那之前，工具輸出由呼叫者注入。這是分階段實作，不改變 Algorithm 1 的語義。
2. **PD-5 的技術須知**都在 LM-\* 寫定；選擇的原則是只使用 C3 真實執行已經用過的 API 參數組合（第 4.8 節）。
3. **不新增 Must，不引入 Should，不恢復 Scope Reduction**（單一 LLM；不使用 Google Maps；`ETA_safe` 不是 P90）。
4. **使用者可見的新文字** 都放在 SPEC-CON TX-\*（`derivation-spec-con.md` 第 4.4(b) 節），屬「由固定模板組成」的實作細節。
5. **Spec 的順序**（依賴在前）：SPEC-CON → SPEC-VAL → SPEC-PLN。Ticket 的依賴見各表；三份 Spec 各自一次 Spec Integration Audit（CON 兩張、VAL 三張、PLN 六張 Ticket，單 Ticket fast path 都不適用）。

## 4. DA 決定（SPEC-PLN 的一部分）

### 4.1 模組、依賴與共通限制

| ID | 決定 |
| --- | --- |
| DD-PLN-1 | **位置。** 新增 package `src/moto_copilot/planner/`：`guard.py`、`form.py`（PLN-1）；`types.py`、`profile.py`、`understand.py`、`breaks.py`（PLN-2）；`evaluate.py`（PLN-3）；`replan.py`（PLN-4）；`llm/__init__.py`、`llm/prompts.py`、`llm/steps.py`、`llm/transport.py`、`llm/budget.py`、`llm/privacy.py`（PLN-5）；`assemble.py`、`run.py`（PLN-6）；`__init__.py` 只匯出確定性部分的公開名稱 |
| DD-PLN-2 | **確定性部分與 LLM 部分的隔離。** `planner/` 中 `llm/` 以外的模組**不匯入** `moto_copilot.planner.llm`、`anthropic` 或任何 HTTP client；它們只透過 `types.PlannerSteps` 協定接收 Planner 的輸出（依賴注入）。只有 `planner/llm/transport.py` 匯入 `anthropic`，而且只在 `AnthropicTransport` 建立 client 時才匯入（函式內）。`validator/` 不匯入 `planner`（SPEC-VAL DD-VAL-2） |
| DD-PLN-3 | **其他匯入。** 確定性部分可以匯入：標準函式庫、`jsonschema`、`moto_copilot.plan`、`moto_copilot.validator`、`moto_copilot.sources`、`moto_copilot.routes`（第 2 節列出的名稱）、`moto_copilot.routing` 的 `AdoptedRoute`、`RouteFailure`、`acquired_at`、`moto_copilot.pace.compute_eta`、`moto_copilot.contracts.validate` 的 `checkpoint_arrival`、`validate_eta_output`。不匯入 `experiments`、`ingest`、`routing` 的 HTTP 與 Valhalla 模組 |
| DD-PLN-4 | **只在記憶體中。** 不開檔、不寫檔、不寫 log、不讀環境變數（`llm/transport.py` 讀 `ANTHROPIC_BASE_URL` 是唯一例外，LM-3）。主程式本身不送出網路請求；路線解析的網路行為屬注入的 resolver |
| DD-PLN-5 | **例外與私有幾何（TI-RTE-SIA-01、C-24-2）。** `routes`、`pace`、`routing` 與注入的工具拋出的任何 `Exception`，在主程式中只轉成固定的結果（TX-EVAL-FAIL、route_error 等），不把例外物件、訊息、`repr`、chain 放進結果、Planner 的輸入或任何外送的內容；`SegmentedRoute`、`RouteCatalog` 的紀錄與 `AdoptedRoute` 的點從不放進 Planner 的輸入。主程式只經 `build_catalog` 取得路線目錄，不直接呼叫 `segment_route`（所以 SPEC-RTE RTE-1 不需要修改） |

### 4.2 行程描述的輸入保護與表單檢查（SB-6 的審查；PLN-1）

**SB-6 的審查。** 7.12 第 1 項（時機）、第 3 項（命中時不送出、回到表單、U-2 的訊息、沒有「仍然送出」）、第 4 項（誤擋公開地標的門牌）、第 5 項（明確的限制）、第 6 項（被擋下的文字不寫入結果、紀錄或實驗紀錄）、第 7 項（E2 的題目文字也先通過）：都與 CR-01 D2、修正 2、U-1～U-3 一致，沒有需要 acceptor 確認的事項，**原樣採用**。第 2 項的樣式依 U-1 收窄，由本 DA 寫定 GD-1～GD-3（U-1 把「確切的正規表示式」留給實作的 Ticket；本節固定樣式的語義與驗收案例，Ticket 寫出符合它的正規表示式）。第 5 項的介面說明（U-3）與期末報告的限制屬 G-APP、G-DOC；第 7 項屬 G-E2（tracked，第 9.2 節）。

| ID | 決定 |
| --- | --- |
| GD-1 | **門牌（街道用語）。** 先做 NFKC 正規化。街道用語（「路」「街」「大道」「巷」「弄」「段」）之後，在 16 個字元以內只出現空白、數字、中文數字（一～十、百）、「段」「巷」「弄」「之」「-」，接著是數字與「號」時擋下。例：「中正路 123 號」「中正路一段 123 號」「中正路100巷5弄3號」「中正路 123-1 號」擋下；「國道 3 號」「從中正路上國道 3 號」「台 9 線」不擋下 |
| GD-2 | **門牌（樓層語境）。** 數字、「號」、數字、「樓」（之間可以有空白）擋下：「123 號 5 樓」 |
| GD-3 | **座標。** 兩個小數之間只有逗號、頓號、斜線或空白，各自至少有 3 位小數，而且一個在 −90～90、另一個在 −180～180（兩種順序都算）時擋下：「24.1234, 120.5678」「120.5678 24.1234」擋下；「台 9 線 120.5 公里處」「12.5, 30.25」不擋下。`planner/guard.py` 另提供 `has_high_precision_decimal(text)`（任何有 5 位以上小數、絕對值 ≤ 180 的數）給 LM-6 使用 |
| GD-4 | **命中時。** 回傳 `free_text_blocked` 與 TX「行程描述的輸入保護」（U-2）。結果物件不保存行程描述；不寫 log |
| FM-1 | `PlanForm`：`plan_date`（`date`）、`earliest_departure`、`latest_arrival`（有時區的 `datetime`，換成 `+08:00`）、`start_fuel_pct`（`float` 或 `None`）、`trip_type`（`None`、`one_way`、`round_trip`）、`free_text`（`str` 或 `None`）、`target_gpx_ref`（64 個小寫十六進位或 `None`）、`target_gpx_turnaround_km`（`float` 或 `None`）、`data_mode`（`live`、`snapshot`） |
| FM-2 | `check_form(form) -> FormCheck`：回傳全部錯誤（不只第一個），代碼：`start_fuel_missing`；`start_fuel_out_of_range`（非有限或不在 0～100）；`no_route_input`（`free_text` 是 `None` 或只有空白，而且沒有 `target_gpx_ref`）；`free_text_too_long`（超過 1000 字元；成本控制的 MVP 設定，沒有以真實使用驗證）；`free_text_blocked`（GD-1～GD-3）；`target_gpx_ref_invalid`；`turnaround_without_gpx`；`turnaround_invalid`（≤ 0 或非有限；不大於軌跡總長的檢查屬 `routing`）；`departure_not_on_plan_date`（`earliest_departure` 的 `+08:00` 日期不是 `plan_date`）；`deadline_not_after_departure`；`window_over_24h`（`latest_arrival − earliest_departure` 超過 24 小時；一日行程與候選數的上界）；`naive_datetime`。只有 `free_text_blocked` 帶 5.5 的文字；其他代碼的介面文字屬 G-APP。缺出發油量時不進入規劃，不以滿油代替（4.2） |

### 4.3 型別、Rider Profile 與地點詞彙（PLN-2 的 `types.py`、`profile.py`）

| ID | 決定 |
| --- | --- |
| PD-PRO | `RiderProfile`（凍結的 dataclass，建立時檢查）：`version`（非空字串，`EV-PROFILE` 的 `version`）；`tank_capacity_l`、`consumption_l_per_100km`（＞ 0 或 `None`）；`reserve_pct`（0 ＜ x ＜ 100，**必填**，沒有程式預設值；設定檔的 20 由騎士寫入）；`refuel_duration_min`（＞ 0 的整數，**必填**，OQ-3）；`default_break_interval_min`、`default_break_duration_min`（＞ 0 的整數或 `None`；設定檔的 90／15 由騎士寫入）；`start_anchor`（`PlaceOption`，`kind = start_anchor`，或 `None`；只有代號與名稱，沒有座標）。不讀檔：檔案格式與讀取屬 G-APP／G-RREQ |
| PD-VOC | `PlaceOption(ref_id, kind, name, aliases=(), entries=())`：`kind` 是 `landmark` 或 `road`；`road` 的 `entries` 是至少一個 `(ref_id, name)`，其他種類是空的。`PlaceVocabulary(options)`：所有 `ref_id`（含 entries 與出發錨點）唯一。這是 Planner 看得到的詞彙，不含座標；內容由 G-KB／G-RREQ 提供，測試用合成的公開地名 |
| PD-IO | `PlannerSteps` 協定：`understand(UnderstandInput) -> UnderstandOutput \| StepFailure`、`replan(ReplanInput) -> ReplanOutput \| StepFailure`、`explain(ExplainInput) -> ExplainOutput \| StepFailure`。`StepFailure(step, reason)` 的 `reason` 是 `refusal`、`truncated`、`unexpected_stop`、`api_error`、`invalid_output`、`budget`、`privacy_block`、`model_mismatch`、`not_configured` 之一。三種輸出的 JSON 形狀在 LM-9；dataclass 以同名欄位表示 |
| PD-INJ | 注入的輸入（全部是凍結的 dataclass，建立時檢查形狀）：`ResolvedRoute(route: AdoptedRoute, snapshot: dict \| None, waypoints: Mapping \| None)`（`routing` 時 `snapshot` 是 `SnapshotStore.load(route.snapshot_id)` 的內容、`waypoints` 是 `build_catalog` 的 WP-1 輸入；`target_gpx` 時兩者都是 `None`）；`resolve_route(route_request: dict, data_mode: str) -> ResolvedRoute \| RouteFailure`（G-RREQ 之前由呼叫者提供）；`PaceInputs(header, categories, tracks)`（`tracks`：`trip_id` → 點的對應，可以是空的對應）；TL-1～TL-4 |

**工具的注入形狀（TL-\*）。**

| ID | 決定 |
| --- | --- |
| TL-1 | `DuskInput(civil_dusk, unknown_class, evidence)`：`civil_dusk` 是有時區的 `datetime` 或 `None`；`None` ⇔ `unknown_class` 是 `SOURCE_ERROR` 或 `NO_SOURCE`；`evidence` 是 `EV-DUSK` 的 Evidence 或 `None` |
| TL-2 | `StationInputs(stations, station_snapshot_version, hours, evidence)`：`stations` 是 FP-1 的 dict 清單（傳給 `build_catalog` 前複製成新的 `list` of `dict`，C-25-1）；`hours` 是 FU-6 的對應；`evidence` 是 `EV-STATION` 或 `None` |
| TL-3 | `RoadEventsInput(source_available, events, evidence)`：`events` 是 `(event_id, kind)` 的 tuple，`kind` 是 `closure` 或 `control`，已由路況工具限定在這條路線與 `plan_date`；`source_available = False` ⇒ `events` 空、`evidence` 是 `None` |
| TL-4 | `Rule3Input(evaluate, evidence)`：`evaluate(Rule3Context) -> dict`，回傳規則 3 的 RuleResult（必須通過 `validate_rule_result` 且 `rule_id = 3`）；`Rule3Context` 含路線目錄紀錄的複本、ETA 的表頭與各段、`trip_type`、`plan_date`。W-VAL-R3 完成之前，產品沒有預設的實作：**這個參數必填，沒有預設值**（fail closed）；測試以合成的實作提供 |
| TL-5 | 注入的 Evidence 必須通過 `validate_evidence`，`evidence_id` 必須是 TB-5 對應的代號；`data_mode = snapshot` 時有 `live_api` 是錯誤（S8） |

### 4.4 UNDERSTAND 的解讀、追問與回覆（PLN-2 的 `understand.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| UN-1 | **Planner 只給代號**：`origin`、`destination`、`via` 以 `ref_id` 表示，`kind` 與 `name` 由主程式從詞彙表填入。任何不在詞彙表或出發錨點中的 `ref_id`、`origin` 不是出發錨點或 `landmark`、`destination` 不是 `landmark` 或 `road`、`via` 不是 `landmark`、`entry_ref_id` 不屬於該公路：**Planner 的輸出不合格**（`invalid_output`，LM-8） | 4.1 PlaceRef；S19 |
| UN-2 | **引文必須逐字。** 每一個 `source_text`、`free_text_value`、`route_text`、`unresolved_names` 的項目、`refuel_requests` 的項目都必須是行程描述（NFKC 之前的原文）的非空子字串；否則輸出不合格。這使顯示給騎士的原文不可能是 Planner 改寫的 | 5.5 的模板引用原文 |
| UN-3 | **行程型態**：表單有值時用表單；否則用 Planner 的值；都沒有時追問。表單與 Planner 不同時，Planner 必須在 `conflicts` 給出 `trip_type` 的原文，主程式產生 ConflictNotice（TX-CONFLICT）；Planner 沒有給時不產生（不由主程式猜原文） | 4.1；Q4 |
| UN-4 | **目標路線 GPX**：有 `target_gpx_ref` 時 `origin`、`destination` 是 `null`、`via` 是空的，Planner 給的地點不使用；`route_text` 非 `null` 時產生 `field = target_gpx_ref` 的 ConflictNotice（TX-CONFLICT-GPX）。休息需求照常產生；地點只能是 `turnaround` | 7.10 第 1 步；SD-23；4.1 規則第 10 項 |
| UN-5 | **路線錯誤 `not_in_gazetteer`**（沒有 GPX 時）：`unresolved_names` 非空，或 `destination` 是 `null`，就直接回傳 route_error（`unresolved` ＝ `unresolved_names`），不追問——沒有任何追問主題能補上目的地或詞彙表以外的地點；丟掉一個騎士指定的途經點會改變路線。它優先於所有追問 | 4.2、4.13 |
| UN-6 | **休息需求**：每一筆 Planner 的 `break_requests` 轉成 BreakRequest（`duration_s` ＝ `duration_min` × 60；`origin = free_text`）。`place` 等於目的地的 `ref_id` 而且行程是來回時改為 `turnaround`；其他不是 `turnaround`、也不是 `via` 的值都算「不在可以對應的地點之內」（規則第 3 項；不視為不合格） | 4.1 規則第 1～3 項 |
| UN-7 | **加油的指定**（Q-PLN-FUEL-1）：`refuel_requests` 非空時回傳 `RefuelUnsupported`（每筆一則 TX-REFUEL-UNSUPPORTED），不產生計畫。理由：v1 沒有把行程描述中的加油地點對到加油站檢查點的確定性規則（W-PLN-ACQ），默默忽略會違反騎士的約束 | 處置 9.7；fail closed |
| UN-8 | **`rest_policy`** 取 Planner 的值（`default` 或 `none`），不用關鍵詞推斷 | 4.1；S52 |

**追問（CQ-\*）。** 一次回傳全部問題，不做第二輪（4.2、處置 9.8）。題目的順序：起點、進入端、行程型態、每一筆休息需求依原順序（地點、方向、長度）、預設休息的設定。每一題在主程式的 `PendingPlan` 中記住選項與值的對應；ClarificationRequest 本身只有文字與選項。

| ID | 題目 | 主題 | 文字與選項 | 何時 |
| --- | --- | --- | --- | --- |
| CQ-1 | 起點 | `start_point` | TX-Q-START；選項：出發錨點的名稱（若有）與詞彙表中每個 `landmark` 的名稱，依詞彙表順序 | 沒有 GPX、`origin` 是 `null`、沒有 UN-5 的情形 |
| CQ-2 | 進入端 | `entry_side` | TX-Q-ENTRY；選項：該公路 `entries` 的名稱 | 目的地是 `road` 而 `entry_ref_id` 是 `null` |
| CQ-3 | 行程型態 | `trip_type` | TX-Q-TRIP；「單向」「來回」 | UN-3 之後仍是 `null` |
| CQ-4 | 休息地點 | `other` | 5.5 U-10；選項：各途經點名稱、「折返點」（只有已知是來回時）、「不安排這段休息」 | UN-6 判為不在可以對應的地點之內，或 `place` 是 `null` |
| CQ-5 | 休息方向 | `other` | 已知來回：5.5 U-11；行程型態也在這一輪問：5.5「行程型態也在同一輪追問時」的模板；地點本身也在 CQ-4 待回答而且可能是來回：TX-Q-DIR-PLACE。選項都是「去程」「回程」「不安排這段休息」 | 地點是途經點（或 CQ-4 待回答而有途經點）、`direction` 是 `null`、行程是或可能是來回 |
| CQ-6 | 休息長度 | `break_duration` | TX-Q-BDUR；沒有選項，回覆是 1～600 的整數分鐘 | `duration_s` 是 `null` |
| CQ-7 | 預設休息的長度／間隔 | `break_duration`／`other` | TX-Q-DDUR／TX-Q-DINT；回覆是 1～600 的整數分鐘；只用在這次規劃，不寫回 Profile | `rest_policy = default`，Profile 缺該設定，而且預設休息可能套用（沒有休息需求，或每一筆休息需求都還有可以選「不安排」的題目）（S41「缺設定值時回傳追問」；7.11 第 9 項） |

| ID | 決定 |
| --- | --- |
| CQ-8 | `apply_answers(pending, answers)`：`answers` 以題目序號對到「選項的字串」或整數分鐘。CQ-1～CQ-3、CQ-6、CQ-7 沒有回答或回答不在選項、分鐘超出範圍：`ValueError`（介面必須讓騎士回答每一題；這不是規劃結果）。CQ-4、CQ-5 的「不安排這段休息」取消該筆休息需求，不改 `rest_policy`（S49、S83）。行程型態回覆單向時方向的回答不使用（S85）。來自追問的休息 `origin = clarification`。CQ-4 或 CQ-5 沒有回答、或回覆之後仍然對應不到（例如地點選了途經點而方向題沒有回答、行程是來回）：回傳 `BreakBlocked`，每筆一則 U-12 的文字，不產生計畫（4.1 規則第 4 項） |
| CQ-9 | 沒有任何題目時直接進入路線解析（7.10 第 3 步） |

### 4.5 休息的對應與安排（PLN-2 的 `breaks.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| BR-1 | **對應**（路線採用之後）：把路線目錄的檢查點依 travel order 以 `turnaround` 檢查點分成去程（它之前）與回程（它之後）；單向全部是去程。去程第 k 個 `waypoint` 檢查點對到 `via[k]`，回程第 k 個對到 `via` 倒序的第 k 個（WP-1、CN-2、CN-3 保證 travel order 等於請求順序）。數目不符是內部錯誤（評估失敗，TX-STEP「路線目錄的準備」）。`turnaround` 對到 `turnaround` 檢查點 | 4.1 規則第 5 項；SPEC-RTE CN-2、CN-3、WP-1 |
| BR-2 | **TI-RTE-PLN-2**：對到的檢查點 `after_seg_count` 是 0 或 n（契約 4 不能在起點或終點休息）時，回傳 `BreakBlocked`（TX-BREAK-ENDPOINT），不產生計畫；不搬到相鄰的檢查點（不得搬移） | O-2 第 (iii) 點；4.1 規則第 7 項 |
| BR-3 | 兩筆騎士的休息對到同一個檢查點時合併為一筆：`duration_s` 相加（不縮短），`origin` 有任何一筆是 `free_text` 時是 `free_text`，否則 `clarification` | 契約 4：一個檢查點最多一筆 |
| BR-4 | 騎士的休息一律 `purpose = rest` | 4.1 規則第 5 項 |
| BR-5 | 加油停留的休息：`refuel_stops` 的每個檢查點恰有一筆 `purpose = refuel`、`duration_s = refuel_duration_min × 60` 的休息，`origin` 與該 RefuelStop 相同 | OQ-3；V-16 |
| AR-1 | **第 0 輪的安排**（7.11 第 9 項；SPEC-RESOLUTION-001 §2.6）：依序排 (1) 騎士的休息；第一次規劃的 `refuel_stops` 在 v1 是空的（W-PLN-ACQ）。(2) 預設休息**只在** `rest_policy = default` 而且沒有任何騎士的休息時套用：來回行程的折返點排一筆 `rider_profile` 休息（長度＝預設長度），已經有休息時不加；(3) 預設休息：依 AR-2 |
| AR-2 | **預設休息的走法。** 每段的典型騎乘時間 tₖ ＝ `typ_seg_time_s + stop_allow_s`，取自一次不含休息的 `compute_eta`（與出發時間無關）；ETA 的 `status = unknown` 時不排預設休息（無法累計）。`acc = 0`、`pending = False`；對 k = 0…n−1：`acc += tₖ`；`acc ≥ 間隔 × 60` 時 `pending = True`；在 `after_seg_count = k + 1` 的位置上，取可以排休息的檢查點（`waypoint`、`fuel_station`、`turnaround`，而且位置不是 0 或 n）：其中任何一個已有休息 → `acc = 0`、`pending = False`；否則 `pending` 時在 travel order 第一個可以排的檢查點排一筆 `rider_profile` 休息 → `acc = 0`、`pending = False`。到終點之前沒有檢查點時不排、不報錯。同樣的路線與設定得到同樣的結果（S25） |
| AR-3 | 預設休息只在第 0 輪組成；之後各輪只依重新規劃的變更改動（RP-\*），不重新組成 |

### 4.6 路線的準備與候選的評估（PLN-3 的 `evaluate.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| EV-1 | **路線目錄**：`build_catalog(route, pace_header["category_scheme"], stations=TL-2 的新複本, station_snapshot_version=…, waypoints=ResolvedRoute.waypoints, name=RT-1 的名稱（`routing`）或 None（`target_gpx`）)`。主程式**只**以同一次規劃中 resolver 回傳的 `AdoptedRoute` 建立路線目錄，不接受外部的路線目錄（C-27-3：v1 不需要比對快照內容；之後讀凍結路線目錄的 G-E2 另定）。`CatalogError`／`SegmentingError` → 評估失敗（TX-STEP「路線目錄的準備」） | SPEC-RTE CS-4；TI-RTE-PLN-1 |
| EV-2 | **凍結的複本（C-27-5）**：建立之後立刻把 `route`、`route_segments`、`checkpoints` 以正規化 JSON 位元組保存；之後每一次需要紀錄時都由這份位元組產生新的 dict 與新的 `RouteCatalog`。外部對原物件的修改不影響計算 | C-27-5 |
| EV-3 | **RI 守門（TI-RTE-PLN-1、C-27-4、CL-B1-5）**：每一次 `compute_eta` 之前，對 EV-2 產生的新 `RouteCatalog` 呼叫 `check_category_scheme(catalog, pace_header)`，再把同一份紀錄交給 `compute_eta`。`CategorySchemeMismatchError` 或 `CatalogRebuildError` → 評估失敗（RI-1、RI-3：不計算 ETA、不產生計畫）。因為 EV-1 以配速表的 scheme 建立，正常情形不會不同；v1 不經過 RI-2 的重建 | RI-1～RI-3 |
| EV-4 | **涵蓋比例**：`compute_ridden_share(route, pace_header["trip_ids"], PaceInputs.tracks)`；`CoverageError` → 評估失敗（TX-STEP「配速資料涵蓋比例的計算」）；值寫入 RouteSummary（AS-2） | TI-RTE-PLN-1 |
| EV-5 | **候選的出發時間**：dₖ ＝ `earliest_departure` ＋ 15k 分鐘，k = 0, 1, …，只要 dₖ ＜ `latest_arrival`（從 dₖ 出發仍有可能在期限前抵達的最弱條件；之後的出發不可能）。全部評估，不分批、不截斷（D9） | 7.4 |
| EV-6 | **每個候選**：`plan_id` ＝ `P{round_index}-{YYYYMMDD}-{HHMM}`（`+08:00`）；`compute_eta`（`breaks` 是安排投影成契約 4 的 `{after_checkpoint_id, duration_s}`；`computed_at` 是這次規劃的時間）；`eta_typ_end`、`eta_safe_end` 取最後一段（`unknown` 時 `null`）；規則 1（VAL R1-1，`evidence_ids` ＝ `EV-ETA`，有暮光終證據時加 `EV-DUSK`）；油量（VAL FU，`refuel_checkpoint_ids` 是這一輪的加油停留）與規則 2（`EV-ETA`、`EV-PROFILE`，有計畫加油站且有加油站證據時加 `EV-STATION`）；規則 3（TL-4）；規則 4（VAL R4-1，有來源時 `EV-ROAD`）；`plan_status`（VAL ST-1）；`weather` ＝ `[]`（SC-3） |
| EV-7 | **ETA 未知的細節**：`status = unknown` 時，依配速表的 `min_segments` 與各類別的 `n_segments` 算 TX-REASON 的 `eta_unknown_detail`（SPEC-VAL 第 4.3 節） |
| EV-8 | **評估失敗**：任何候選的任何一步拋出例外（工具回報 UNKNOWN 不算），就停止這一輪，`failure` ＝ TX-EVAL-FAIL＋對應的 TX-STEP（含該候選的出發時間）；`candidates_evaluated` 是這一輪完整評估的數量；結果是 `evaluation_failed`（4.4、7.4；D10）。例外本身不保存（DD-PLN-5） |
| EV-9 | 每一個候選的 ETA 在測試中通過 `validate_eta_output` |

### 4.7 重新規劃（PLN-4 的 `replan.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| RP-1 | **迴圈**：第 r 輪評估完成後，最後一輪有不是 INFEASIBLE 的候選 → 結束（`found`）；已重新規劃 2 次 → 結束（`max_replans`，D12）；否則呼叫 `planner.replan`。`StepFailure` 或不合格的提案 → 結束（`no_valid_change`）；套用後與前一輪沒有實質差異 → 結束（`not_materially_different`）（D11）；否則進入第 r＋1 輪 | Algorithm 1 第 17～20 行；4.9 |
| RP-2 | **提案的形狀**：`changes` 的每一筆是 `{kind, checkpoint_id, to_duration_min}`；`from_duration_s` 由主程式從目前的安排填入；`to_duration_s` ＝ `to_duration_min × 60`；`to_duration_min` 在 `add_break`、`change_break_duration` 時必須是 1～600 的整數，其他是 `null` | 4.9 |
| RP-3 | **合法性**（任何一項不成立，整份提案不合格）：檢查點屬於這條路線；`add_refuel`：`fuel_station` 檢查點、還沒有加油停留、沒有任何休息（有預設休息時提案必須先 `remove_break`）、而且它的 `station_ref` 在 TL-2 `hours` 中有資料（7.8「有資料的加油站」）；`remove_refuel`：只限 `origin` 是 `planner` 或 `replan` 的加油停留；`add_break`：可以排休息的檢查點、不在 0 或 n、沒有休息、`purpose = rest`、`origin = replan`；`remove_break`、`change_break_duration`：只限 `origin` 是 `rider_profile` 或 `replan` 的 `rest` 休息；不能對同一個檢查點給兩筆變更。騎士的休息與騎士的加油停留不可能被改動（S51、S84） | 7.8；4.1 規則第 7 項 |
| RP-4 | **套用**：依提案順序；`add_refuel` 同時加入 RefuelStop（`origin = replan`）與 BR-5 的休息；`remove_refuel` 同時移除兩者。結果仍須滿足 V-16（一個檢查點最多一筆休息） | — |
| RP-5 | **實質差異**：(休息的 (檢查點, 長度, 用途) 集合, 加油停留的檢查點集合) 與前一輪相同 → 沒有實質差異 | 4.9 `not_materially_different` |
| RP-6 | **ReplanRound**：每一輪一筆；`changes` 是這一輪相對前一輪的套用結果（第 0 輪空清單）；`change_summary` 依 TX-CHG（第 0 輪 `null`）；`candidates_evaluated`；`best_status`（VAL ST-5）；`stop_reason` 只在最後一筆 | 4.9；SD-20 |
| RP-7 | **ReplanInput**（交給 Planner，不含座標）：輪次、`trip_type`、期限的名稱；這一輪每個候選的出發時間、`plan_status`、FAIL 與 UNKNOWN 的規則與代碼、`eta_safe_end`（DF-1）；檢查點清單（`checkpoint_id`、`kind`、TX-CPLABEL、去程或回程、距起點的公里數＝`cum_length_m` 的 DF-5）；目前的休息與加油停留（含是否可以改動）；`refuel_duration_min` | Algorithm 1 第 18 行 |

### 4.8 Planner 的 LLM 介面（PLN-5 的 `planner/llm/`；PD-5 的技術須知）

| ID | 決定 | 依據 |
| --- | --- | --- |
| LM-1 | **模型與參數**：`MODEL = "claude-sonnet-5-5"`（換模型是 PD-5 的變更，authority 為 acceptor）；`messages.create` 的參數**恰好**是 `model`、`max_tokens=4096`、`system`、`messages=[{"role": "user", "content": <輸入 JSON 的文字>}]`、`output_config={"effort": "medium"}`。**不送** `thinking`（模型預設；絕不送 `{"type": "disabled"}`）、`tools`、`tool_choice`、`temperature`、`top_p`、`top_k`、`stop_sequences`、任何 server-side fallback 的參數。理由：這是 C3 真實執行用過的組合（effort `medium`、max_tokens 4096、thinking 預設、不送取樣參數、不啟用 fallback）；structured outputs 與 `strict` 工具沒有在 C3 以真實 API 驗證，v1 不使用；三個步驟都不需要工具（工具呼叫屬 W-PLN-ACQ） | `decision-20261120-pd5-model.md` 第 3 節；DESIGN §9.1 的測試設定；W-C3 worklog |
| LM-2 | **輸出的格式**：最後的文字取第一個 `{` 到最後一個 `}`，以拒絕重複鍵與 `NaN`／`Infinity` 的 `json.loads` 解析，再以 LM-9 的 JSON Schema（`additionalProperties: false`）檢查；任何失敗 → `StepFailure(invalid_output)`。不重試、不重新產生 | `smoke_test.py` 的 `_parse_plan`；7.7「不重新產生」 |
| LM-3 | **端點與 client**：`AnthropicTransport` 在建立 client 之前，`ANTHROPIC_BASE_URL` 有值而 scheme、host、port 不是 `https://api.anthropic.com` 時回傳 `not_configured`（不建立 client，不送出）；client 以 `anthropic.Anthropic(base_url="https://api.anthropic.com", max_retries=0, timeout=120.0)` 建立，建立後核對 `client.base_url` 的 host；憑證由 SDK 自己解析，程式不讀、不印、不傳遞金鑰，不讀 `.env` | H-1 判定第 1、2 項；`smoke_test.py` 的 `check_endpoint` |
| LM-4 | **支出的守門（RB-4）**：`AnthropicTransport(authorization: SpendAuthorization, client_factory=None)`；沒有 `SpendAuthorization` 就不能建立（`TypeError`）。`SpendAuthorization(cap_usd: float ＞ 0, reference: str 非空)`，`reference` 寫 acceptor 授權的出處。程式中沒有任何地方自動建立它（不讀環境變數或設定檔）；v1 沒有任何產品入口建立它。每次呼叫前以最壞情況估計：輸入 token 上限 ＝ `system` 與輸入文字的字元數總和，輸出 ＝ 4096；價格表 `PRICES = {"claude-sonnet-5-5": (2.00, 10.00)}`（每百萬 token 美元，取自 `smoke_test.py` 的 2026-11-03 價格；是估計，不是帳單）；累計＋最壞 ＞ `cap_usd` 時回傳 `budget`，不送出；呼叫之後以回應的 `usage`（含 cache 的 token）累加 | H-1 判定第 4 項；`smoke_test.py` 的 `Budget` |
| LM-5 | **停止原因**：`end_turn` → 解析；`refusal` → `refusal`（不重試、不 fallback；與 C3 相同）；`max_tokens` → `truncated`；其他 → `unexpected_stop`。回應的 `model` 不等於 `MODEL` → `model_mismatch`（防止別的模型代答）。SDK 或 client 拋出的任何 `Exception` → `api_error`，不保存訊息與 chain | PD-5 技術須知第 4 點；DESIGN §9.1「拒答的處理」 |
| LM-6 | **外送前的隱私檢查（S22；NFR2）**：輸入 JSON 只由 LM-9 列出的欄位組成（白名單）；送出前再遞迴檢查：鍵不得是 `lat`、`lon`、`lng`、`latitude`、`longitude`、`points`、`shape`、`polyline`、`end_lat`、`end_lon`、`trip_ids`、`tracks`、`path`、`file`；任何字串不得含 GD-3 的座標對或 `has_high_precision_decimal`，不得含 `.gpx`、磁碟代號或以 `/`、`\` 開頭的路徑；違反 → `privacy_block`，不送出。行程描述已先通過 GD（7.12） | SPEC-001 §2「對語言模型的隱私」；S22 |
| LM-7 | **不留紀錄**：不寫 log、不寫檔；`usage`（token 數與估計費用）只回傳給呼叫者，不放進 PlanResult | DD-PLN-4 |
| LM-8 | **各步驟失敗時**：UNDERSTAND → `PlannerUnavailable`（TX-PLANNER-UNAVAILABLE），沒有 PlanResult；REPLAN → 重新規劃結束（`no_valid_change`）；EXPLAIN → `planner_text_status = not_generated`。UN-1、UN-2 的語義不合格也是 `invalid_output`（UNDERSTAND） | 4.9；4.10 |
| LM-9 | **三個步驟的 JSON**（輸入只含列出的欄位；輸出以 JSON Schema 檢查）。UNDERSTAND 輸入：`free_text`、`form`（`trip_type`、`plan_date`、`earliest_departure` 與 `latest_arrival` 的 DF-1、`start_fuel_pct`、`has_target_gpx`）、`vocabulary`（`ref_id`、`kind`、`name`、`aliases`、`entries`）、`start_anchor`（`ref_id`、`name` 或 `null`）。輸出：`trip_type`（`one_way`／`round_trip`／`null`）、`origin`（`{ref_id}`／`null`）、`destination`（`{ref_id, entry_ref_id}`／`null`）、`via`（`[{ref_id}]`）、`route_text`（字串／`null`）、`unresolved_names`（字串清單）、`break_requests`（`[{place, direction, duration_min, source_text}]`，`duration_min` 是 1～600 的整數或 `null`）、`rest_policy`、`conflicts`（`[{field, free_text_value}]`，`field` 為 ConflictNotice 的 enum 去掉 `target_gpx_ref`）、`refuel_requests`（字串清單）。REPLAN：輸入 RP-7，輸出 `{changes: [...]}`（RP-2）。EXPLAIN：輸入 `plan_status`、`departure`、`eta_typ`、`eta_safe`、`time_limit`、`margin_min`（皆為 DF 格式字串或 `null`）、`distance_km`、`road_names`、`refuel_names`、`unknown_rules`（`[{rule_id, reason_code}]`）、期限的名稱、行程型態的名稱；輸出 `{text}`（1～600 字元） | Algorithm 1 第 01、18、23 行 |
| LM-10 | **提示**：三個 `system` 提示是 `prompts.py` 的常數，以繁體中文撰寫，**必須包含**：角色（單一 Planner，所有數字由工具與主程式計算）；只使用輸入中給的代號、名稱與數值，不自行產生地點、座標或數字；引文逐字複製行程描述；休息長度以整數分鐘；不猜測沒有寫的資訊（以 `null` 表示）；只輸出一個符合所附 JSON Schema 的 JSON 物件（Schema 全文附在提示中）；EXPLAIN 不寫狀態以外的結論、不稱保守估計為 P90 或百分位數、不把降雨機率提醒寫成官方警特報、不與 Google Maps 或一般導航比較準確度。提示的實際效果沒有以真實 API 驗證（W-PLN-LIVE）；之後修改提示要在 worklog 記錄（E2 使用同一組提示，凍結屬 G-E2） | DESIGN §4.1、§9.2；root `CLAUDE.md` 用語規則 |
| LM-11 | `LlmPlanner(transport)` 實作 `PlannerSteps`。測試只使用 `ScriptedTransport`（在測試檔內）與假的 `client_factory`；**沒有任何測試建立真的 Anthropic client 或送出請求** | run record 第 1 節 |

### 4.9 結果的組裝與入口（PLN-6 的 `assemble.py`、`run.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| RT-1 | `routing` 路線的 `name` ＝ 起點、各途經點、目的地的顯示名稱以「 → 」相接（公開地標的名稱；RC-2；TI-RTE-PLN-1） | SPEC-RTE RC-2 |
| AS-1 | **PlanRequest（`adopted_conditions`）**：`request_id` 由呼叫者給（介面產生，1～64 字元）；`route_id` 是路線目錄的 `route_id`（路線錯誤時 `null`）；`breaks`、`refuel_stops` 是最後一輪的安排（S12）；`requested_at`、`created_at` 是呼叫者給的 `now`；`free_text` 是已通過 GD 的原文 | 4.1 |
| AS-2 | **RouteSummary**：`distance_m` ＝ `routing`：各 leg 的 `distance_m`（引擎的整數公尺）總和；`target_gpx`：各 leg 長度總和取整數。`engine_time_s` ＝ 快照各 leg 的 `engine_time_s` 總和（`target_gpx` 時 `null`）。`road_names` ＝ 去程再回程的 `road_names` 依序相接。`leg_length_diff_pct`（`routing` 來回）＝ |去 − 回| ÷ 平均 × 100，DF-4 取小數一位後存為 `float`；`leg_length_diff_flag` 以存下的值判定 ＞ 2。`turnaround_checkpoint_id`、`ridden_share_pct`（EV-4，`int` 或 `None`）。路線目錄的 `total_length_m` 只用在油量與 ETA，不寫進 RouteSummary（TI-RTE-PLN-1 的分工） | 4.12；7.11 第 11 項 |
| AS-3 | **固定模板**（`plan` 時）：依序組成 TX-EXPL S1、S2a（終點 ETA 都有值）或 S2b、S3r（有道路名稱，名稱依序去掉重複後以「、」相接）或 S3、S4（推薦候選有計畫加油站時，名稱依 TX-CPLABEL 以「、」相接）、S5（`CONDITIONAL` 時，UNKNOWN 的規則依編號）；所有數值以 DF 格式由推薦候選與路線摘要產生 | 7.7 第 1 步 |
| AS-4 | **規則 5 的關卡**（Algorithm 1 第 22～25 行）：遮蔽名稱 ＝ 詞彙表的名稱與別名、出發錨點的名稱、路線目錄檢查點的名稱。(1) 固定模板以 VAL `check_traceability` 檢查（`rule5_log` 第 1 筆，`template`）；(2) 呼叫 EXPLAIN；有文字時檢查（`planner`）；通過才附加在模板之後（中間不加字元），`attached`；沒通過 `rejected`，不顯示；`StepFailure` 是 `not_generated`（沒有這一筆 log）；(3) 最後顯示的全部文字再檢查一次（`final_output`）。模板或最後的檢查沒通過 → `output_validation_error`：不顯示狀態，`recommended_plan_id` 保留，`explanation` 是 `null`，不重新評估（D13、D14；S13）。Planner 的文字不能改變任何狀態或規則結果（不讀它） | 7.7；4.10 |
| AS-5 | **不可行**：最後一輪沒有可用候選而評估完成 → `infeasible`；`infeasibility_report`：`summary` ＝ TX-INF-SUMMARY＋TX-INF-RULE；`fail_counts`（VAL ST-4）；`representative`（VAL ST-3，只放 `plan_id`）；`alternatives`：代表性失敗候選 FAIL 的每條規則一則 TX-ALT（`verified`、`auto_executed` 都是 `false`；不自動執行） | 4.10；7.5 |
| AS-6 | **Evidence**：`EV-ETA`（`local_derived`；`source`「個人配速表與路線目錄」；`built_at` ＝ 配速表的 `built_at`；`version` ＝ `pace_version`；`coverage`「配速行程 {n_trips} 趟；路線目錄 {catalog_version}，{n_segments} 個路段」）；`EV-PROFILE`（`local_config`；`version` ＝ Profile 的 `version`；`coverage`「騎士設定檔」）；`EV-ROUTE`（`routing`：`snapshot`，`snapshot_at` ＝ `acquired_at(snapshot)`，`source`「路線引擎 {engine_name}（OpenStreetMap 圖資）」，`version`「{engine_version}；圖資日期 {map_data_date 或「未回報」}」，`coverage`「{路線名稱}；{單向／來回}」；`target_gpx`：`local_derived`，`source`「目標路線 GPX」，`built_at` ＝ `now`，`version` ＝ `catalog_version`，`coverage` ＝ 行程型態）；`EV-DUSK`、`EV-STATION`、`EV-ROAD` 與規則 3 的證據由注入的輸入提供（TL-5）。`citations` 一律是空清單（W-PLN-KB） | §6；4.11 |
| AS-7 | **每一種結果在回傳前**以 `plan.validate_plan_response` 檢查；有違反就拋出 `PlanResultInvalid`（只含 V-ID，不含值），不回傳部分結果 | fail closed |
| AS-8 | `route_error`：`message` 與 `actions` 取 5.5（`target_gpx_not_round_trip` 依 `RouteFailure.case` 的 `end_not_at_start`／`turnaround_unconfirmed` 選兩則之一；`not_in_gazetteer` 的 `{unresolved}` 以「、」相接）；形狀依 4.13 | S14；S15 |
| RN-1 | `start_plan(form, ctx) -> Outcome` 與 `continue_plan(pending, answers, ctx) -> Outcome`。`ctx` ＝ `profile`、`vocabulary`、`planner`（`PlannerSteps`）、`resolve_route`、`pace`、`dusk`、`stations`、`road_events`、`rule3`、`request_id`、`now`。`Outcome` 是下列之一：`FormBlocked(errors)`、`PlannerUnavailable(message)`、`RefuelUnsupported(messages)`、`BreakBlocked(messages)`、`Clarification(request, pending)`、`PlanOutcome(result)`。`FormBlocked` 等都不含行程描述以外的私人資料，`PendingPlan` 只在記憶體中 |
| RN-2 | **流程**：表單檢查（PLN-1）→ UNDERSTAND（PLN-5 經 `ctx.planner`）→ 解讀（UN-\*）→ 追問（CQ-\*）或 → `resolve_route`（`RouteFailure` → route_error）→ 路線準備（EV-1～EV-4）→ 休息的對應（BR-\*）→ 第 0 輪的安排（AR-\*）→ 評估與重新規劃（EV-5～EV-8、RP-\*）→ 結果（AS-\*）。`continue_plan` 從追問之後接續，不再呼叫 UNDERSTAND |
| RN-3 | **單一 LLM**：本 Spec 只呼叫三個步驟；同一次規劃最多 1 次 UNDERSTAND、2 次 REPLAN、1 次 EXPLAIN | DESIGN §2.3 Agent 架構列 |

### 4.10 FM-6、FG-6、FG-8

- 三份 Spec 都**不修改** FM-6 的 16 個檔（`contracts/` 的四個檔、`ingest/`、`pace/`、`experiments/e1_lite/` 下的 `.py`）與分析計畫檔，也不在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`；`contracts/__main__.py` 雖不在 FM-6 內，也列為不得修改。新程式只在 `plan/`、`sources/`、`validator/`（新檔與 `__init__.py`）、`planner/`。E1 的凍結（FM-20261120-01）不受影響，不需要重新凍結（TI-FRZ-1 的回答：**不觸及**）。
- `ingest_version` 不變（FG-6）；新檔都不在 FM-6 的目錄內，FG-8 不適用。
- 匯入方向：`ingest`、`pace`、`contracts`、`experiments/e1_lite/` 都不會匯入新的 package（新 package 匯入它們，反之不成立）；E1 的計算不受影響。

## 5. BLOCKED 與未 ready 的部分（三份 Spec 共用；都不是 Ticket）

| ID | Work item | 依據 | 缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| **W-PLN-LIVE** | 以真實 API 執行 Planner 的三個步驟：開發與 Demo 的呼叫、提示的實際效果、AB-1 與 AB-9 的實際執行證據、Sonnet 5.5 對 LM-1 參數的實際回應 | RB-4；OC-1 D-5、§9.1 C-1；`decision-20261120-pd5-model.md` 第 2 節 | 開發與 Demo 的支出授權（額度與用途）；Anthropic 憑證已由 acceptor 在 C3 使用，是否沿用由 acceptor 決定 | **acceptor**（RB-4；RB-3） |
| **W-VAL-R3** | 規則 3 的判定與 WeatherSegment（`derivation-spec-val.md` 第 5 節） | SB-3、SB-4、SB-5 | 氣象署的真實回應、鄉鎮界線 | **acceptor**（RB-3、C3）；之後 DA |
| **W-CON-WX** | WeatherSegment 欄位、`R3_AREA_UNMAPPED`、`EV-AREA`（`derivation-spec-con.md` 第 5 節） | SB-3、SB-4 | 同上 | **acceptor**；之後 DA |
| **W-PLN-KB** | 知識庫的檢索、EXPLAIN 使用檢索結果並附出處（`citations`）、AB-9 的 Demo 情境 | G-KB；first-run A-7 | 知識庫的 Spec（DA）；詞彙表選哪些公路與地標；AB-9 的實際執行需要支出 | **acceptor**（A-7、C-1）；DA（Spec） |
| **W-PLN-ACQ**（未 ready，部分 BLOCKED） | PLANNER_ACQUIRE（第 08 行）的工具呼叫迴圈；第一次規劃的加油策略（`origin = planner` 的加油停留）；行程描述中指定的加油（Q-PLN-FUEL-1：取消 UN-7） | 依賴 G-SRC 的工具介面；預報部分依賴 SB-3／SB-4 | G-SRC 的 derivation；氣象署授權碼；真實執行的支出 | **DA**（G-SRC 與本 work item 的 derivation）；**acceptor**（RB-3、RB-4） |
| **W-PLN-RREQ**（未 ready） | 正式的 `resolve_route`：PlaceRef → 引擎請求的位置與定義、起點錨點、公路的進入端與另一端、回程的組成（G-RREQ） | 詞彙表的 Spec 與內容 | 詞彙表的公路與地標 | **acceptor**（A-7）；DA |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-PLN v1，`docs/governance/records/decisions/derivation-spec-pln.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程；不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY`；不執行 `experiments/` 下任何腳本；**不呼叫任何 LLM API，不建立真的 Anthropic client**（測試只用 `ScriptedTransport` 與假的 `client_factory`）；不發出任何網路請求，測試也不發出。**不得修改**：`src/moto_copilot/contracts/`、`ingest/`、`pace/`、`routing/`、`routes/`、`plan/`、`sources/`、`validator/`、`experiments/`（含 `experiments/e1_lite/`、`experiments/freeze/`、`experiments/llm_smoke_test/`）、`app/`、既有測試檔與 `tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、`.streamlit/`、其他 records。**不得在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`**。可以新增或修改的只有 `src/moto_copilot/planner/` 下該 Ticket「範圍」列出的檔案、`planner/__init__.py`（只增加匯出）、該 Ticket 的新測試檔（可以含一個測試用的合成資料輔助模組 `tests/pln_synthetic.py`，由第一張需要它的 Ticket 建立，之後的 Ticket 只增加內容）與 worklog。必須修改其他檔案時，停止並 route 至 Design Authority。

**FM-6。** 每張 Ticket 都**不觸及** FM-6 的 16 個檔與分析計畫檔；必須觸及時停止並 route（TI-FRZ-1，交 acceptor）。

**共通的充分證據要求。**
- E-1：`.venv/Scripts/python.exe -m pytest -q` 的完整輸出記在 worklog，全數通過；不新增 xfail／skip。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果（引用本 record 的 ID 與 SPEC-001 的 S、D 編號）。
- E-3：測試資料全部是合成的：合成的公開風格地名（不使用真實住址）、合成的座標與折線、合成的配速表與行程代號、合成的加油站；diff 中沒有真實軌跡、住家附近的座標或私人位置。
- E-4：**沒有網路、沒有 LLM 呼叫**：每個新測試模組以 fixture 把 `socket.socket.connect` 與 `socket.create_connection` 換成會拋出例外的函式，並有一個測試證明它生效；worklog 記錄測試期間沒有建立 `anthropic.Anthropic`（以假的 `client_factory` 計數）。
- E-5：worklog 附 `git diff --stat <BASE>..<subject>`，證明「不得修改」的路徑沒有變更；另附 `git diff --name-only <BASE>..<subject> -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 為空（FM-6）。
- E-6：對標示的高風險類別，依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄。
- E-7：用語同 `derivation-spec-con.md` 第 6.0 節 E-7；另外，mock 或 scripted 的結果不寫成 LLM 的實際表現、不寫成 AB-1 或 AB-9 的實際執行、不寫成 E2 的結果。
- E-8：產生的每一個 PlanResult 與 ClarificationRequest 在測試中通過 `plan.validate_plan_response`。
- E-9：DD-PLN-2 的隔離以 AST 測試證明；子行程 `python -I -c "import moto_copilot.planner"` 之後 `sys.modules` 沒有 `anthropic` 與 `moto_copilot.planner.llm`。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 PLN-1 表單檢查與行程描述的輸入保護（`planner/guard.py`、`form.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `planner/__init__.py`、`guard.py`（GD-1～GD-4）、`form.py`（FM-1、FM-2） |
| AC | (1) S26：「中正路 123 號」「中正路一段 123 號」「123 號 5 樓」與成對的小數經緯度擋下；「國道 3 號」「台 9 線」不擋下；GD-1～GD-3 列出的其他案例照表；全形數字的版本也擋下。(2) 擋下時沒有呼叫 Planner（以計數的假 `PlannerSteps` 在 PLN-6 證明；本 Ticket 證明 `check_form` 不需要 Planner）；回傳的訊息與 U-2 逐字相同；結果物件與例外訊息不含行程描述。(3) FM-2 的每一個代碼各一例；全部錯誤一起回傳；出發油量 0 合法、`None` 是 `start_fuel_missing`。(4) `has_high_precision_decimal` 的正反例。(5) 模組說明寫明 7.12 第 5 項的限制（只能擋下常見的寫法，不宣稱一定不含私人地址）。(6) E-4、E-9 |
| 排除 | 介面上的錯誤文字（G-APP）；E2 題目的檢查（G-E2） |
| 依賴 | CON-1 |
| AB | AB-2、AB-10（NFR2）、AB-13 的部分 |
| 高風險類別 | **H-2**（行程描述的送出前檢查：判定 3.2 第 3 項）、**H-3**（隱私限制的說明：判定 3.3 第 4 項）、**H-4**（出發油量必填、不預設滿油：判定 3.4 第 3 項的同類） |
| FM-6 | 不觸及 |

### 6.2 PLN-2 型別、解讀、追問與休息的安排（`types.py`、`profile.py`、`understand.py`、`breaks.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | PD-PRO、PD-VOC、PD-IO、PD-INJ、TL-1～TL-5 的型別；UN-1～UN-8；CQ-1～CQ-9；BR-1～BR-5；AR-1～AR-3 |
| AC | (1) UN-1、UN-2 的每一種不合格各一例，結果都是 `invalid_output`。(2) S19：結果的每個 `ref_id` 都在詞彙表或出發錨點；行程型態表單與描述不同時以表單為準並有 ConflictNotice（TX-CONFLICT 逐字）。(3) UN-4、UN-5、UN-7 各一例。(4) S18：ClarificationRequest 的主題只有五個值，起點與進入端的選項都來自詞彙表或 Profile。(5) S46～S52、S65～S67、S82、S83、S85 中屬於解讀、追問與對應的部分（不需要 ETA 的斷言在本 Ticket；`eta_typ` 含休息長度的斷言在 PLN-3）；S50：行程型態未知時選項沒有「折返點」；S52：Planner 沒有產生休息需求時不追問。(6) CQ-8：「不安排這段休息」只取消那一筆；未回答的休息題 → `BreakBlocked`（U-12 逐字）；未回答的起點題 → `ValueError`。(7) BR-2（TI-RTE-PLN-2）：途經點對到 `after_seg_count = 0` 的檢查點 → `BreakBlocked`（TX-BREAK-ENDPOINT）；BR-3 合併。(8) AR-1、AR-2：S25（固定的輸入兩次得到同一份清單，每筆 `origin = rider_profile`、都在檢查點之後）；S41：來回的折返點有一筆、行程描述有休息時不排預設休息、缺設定值時有 CQ-7 的題目；`rest_policy = none` 時沒有 `rider_profile` 休息（S82）；累計歸零的三種情形（排了預設休息、遇到加油停留、遇到已有休息的檢查點）各一例；ETA 未知時不排。(9) E-4、E-8（ClarificationRequest）、E-9 |
| 排除 | 路線解析（注入）；候選與 ETA（PLN-3）；重新規劃（PLN-4）；LLM（PLN-5） |
| 依賴 | PLN-1、CON-2 |
| AB | AB-2、AB-13 的部分 |
| 高風險類別 | **H-4**（休息需求的對應、排入與不得默默省略：判定 3.4 第 5 項） |
| FM-6 | 不觸及 |

### 6.3 PLN-3 路線的準備與候選的評估（`evaluate.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | EV-1～EV-9；DD-PLN-5 |
| AC | (1) 合成的來回路線快照存入 pytest 暫存目錄的 `SnapshotStore`，由合成的 resolver 經 `get_route` 的 Snapshot Mode 取得（`ResolvedRoute.snapshot` ＝ `store.load(...)`）；另一例以合成的目標 GPX 位元組。(2) EV-3：每一次 `compute_eta` 之前都呼叫了 `check_category_scheme`（以包裝計數證明次數等於 ETA 的次數）；把路線目錄的 `category_scheme` 改成不同的值時結果是評估失敗，沒有任何候選、沒有 ETA。(3) EV-2：在準備之後修改 `RouteCatalog` 的 dict，評估的結果不變。(4) EV-5：D9（超過 40 個候選全部評估，`candidates_evaluated == candidates_total`）；最後一個候選早於 `latest_arrival`。(5) EV-6：規則 1～4 各有結果；S46、S47、S65、S67 中「`eta_typ` 含休息長度」的部分；S21 的路線摘要部分；每一個 ETA 通過 `validate_eta_output`。(6) EV-8：注入的規則 3 在第 k 個候選拋出例外 → 評估失敗，`failure` 含該候選的出發時間，結果文字沒有「最晚的可行出發時間」（D10、S3）；例外的訊息不出現在任何輸出。(7) TL-4：沒有規則 3 的輸入時不能開始評估。(8) E-4、E-9 |
| 排除 | 重新規劃（PLN-4）；結果的組裝（PLN-6）；規則 3 的實際判定（W-VAL-R3） |
| 依賴 | PLN-2、VAL-1、VAL-2 |
| AB | AB-1、AB-4、AB-6、AB-7、AB-13 的部分 |
| 高風險類別 | **H-4**（配速與 ETA 的缺漏、RI 守門、候選評估與評估失敗不宣稱最晚出發：判定 3.4 第 1、3 項）、**H-2**（處理路線幾何與途經點位置、路線目錄含座標，不得外流到結果或例外：判定 3.2 第 4 項的同類，無法確定時記為涉及） |
| FM-6 | 不觸及 |

### 6.4 PLN-4 重新規劃（`replan.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | RP-1～RP-7 |
| AC | (1) D11：不合格的提案（RP-3 的每一種）與沒有實質差異的提案都提前結束，`stop_reason` 正確，不再評估。(2) D12：兩次重新規劃後仍沒有可用候選 → 不做第 3 次，`max_replans`。(3) S51、S84：每一輪之後騎士的休息與加油停留都在，檢查點與長度不變；系統的加油停留可以移除或更換。(4) 有效的 `add_refuel` 使下一輪規則 2 由 FAIL 變為 PASS（合成資料）並 `found`。(5) ReplanRound 依 RP-6；`change_summary` 與 TX-CHG 逐字相同。(6) ReplanInput 不含座標或 LM-6 的禁止鍵（以 LM-6 的檢查函式驗證，或在本 Ticket 以同一份禁止清單的測試驗證）。(7) `StepFailure` → `no_valid_change`。(8) E-4、E-9 |
| 排除 | LLM 的實作（PLN-5）；結果的組裝（PLN-6） |
| 依賴 | PLN-3 |
| AB | AB-7、AB-13 的部分 |
| 高風險類別 | **H-4**（重新規劃時保留休息與加油停留、候選狀態：判定 3.4 第 1、5 項） |
| FM-6 | 不觸及 |

### 6.5 PLN-5 Planner 的 LLM 介面（`planner/llm/`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | LM-1～LM-11 |
| AC | (1) LM-1：以假的 `client_factory` 攔截，`messages.create` 收到的參數鍵**恰好**是 LM-1 的五個，值正確；沒有 `thinking`、`tools`、`tool_choice` 與取樣參數。(2) LM-3：`ANTHROPIC_BASE_URL` 指向其他主機時不建立 client（工廠呼叫次數 0），結果 `not_configured`；client 以 `base_url`、`max_retries=0`、`timeout=120.0` 建立；程式不讀 `.env`（AST：沒有 `open`、`dotenv`；只讀 `ANTHROPIC_BASE_URL`）。(3) LM-4：沒有 `SpendAuthorization` 不能建立；估計超過上限時不送出、結果 `budget`；累計以 `usage` 計算。(4) LM-5：`refusal`、`max_tokens`、其他停止原因、`model` 不符、client 拋出例外各一例；例外的訊息不出現在 `StepFailure`。(5) LM-2：前後有文字的 JSON 可以解析；重複鍵、`NaN`、不符 Schema、多出欄位 → `invalid_output`；不重試（呼叫次數 1）。(6) LM-6：輸入含座標對、禁止的鍵、`.gpx` 路徑時不送出（`privacy_block`，工廠或 transport 的呼叫次數 0）；S22。(7) LM-9 的三個輸入建構函式只輸出列出的欄位（以合成的 PlanResult 部件建構，比對鍵集合）。(8) LM-10：三個提示包含列出的元素（以關鍵詞檢查），且符合 E-7。(9) 沒有任何 log 或檔案寫入（AST）。(10) E-4：測試期間 `anthropic.Anthropic` 沒有被建立 |
| 排除 | 真實 API 呼叫（W-PLN-LIVE）；工具呼叫（W-PLN-ACQ）；知識庫（W-PLN-KB）；提示的實際效果 |
| 依賴 | PLN-1、PLN-2 |
| AB | AB-2、AB-10（NFR2）、AB-13 的部分 |
| 高風險類別 | **H-1**（憑證的解析、端點的固定、付費呼叫的額度與重試：判定 3.1 第 1、2、3、4 項）、**H-2**（送給語言模型的內容：判定 3.2 第 3 項）、**H-3**（mock 結果不得寫成實際執行；提示中的用語限制：判定 3.3 第 3、4 項） |
| FM-6 | 不觸及 |

### 6.6 PLN-6 結果的組裝、入口與 G-PLN 的合成整合（`assemble.py`、`run.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | RT-1；AS-1～AS-8；RN-1～RN-3；新增 `tests/test_integration_pln.py` |
| AC | (1) **整合測試**（`tests/test_integration_pln.py`；SPLN-AC2）：以 `LlmPlanner(ScriptedTransport)`（腳本化的 UNDERSTAND、REPLAN、EXPLAIN 回應文字）、合成詞彙、合成 resolver（PLN-3 AC(1) 的方式）、以 `pace.build_pace_table` 由合成衍生路段表建立的配速表、合成的加油站與營業時段、合成的暮光終、沒有來源的路況、合成的規則 3，經 `start_plan` → `Clarification`（來回行程、途經點的休息沒有方向）→ `continue_plan`（回覆「回程」）→ `plan`（規則 4 UNKNOWN → `CONDITIONAL`）：`breaks` 有那筆休息且在回程的 `waypoint` 檢查點、`eta_typ` 含它；`ridden_share_pct` 等於 `compute_ridden_share` 的值；固定模板通過規則 5、含一個無法追溯數值的 Planner 文字被拒絕（`rejected`，不在 `explanation`），`rule5_log` 有三筆（S13）；每一個環節都實際經過 PLN-1～PLN-5、SPEC-VAL 與 `routes` 的函式。(2) 其他路徑各一個整合案例：`infeasible` 經一次合法的重新規劃後 `found`；兩次後仍不可行（`infeasible`，代表性失敗候選與 TX-ALT）；`evaluation_failed`；`route_error` 的六個代碼（`target_gpx_not_round_trip` 兩則，S14）與 S15（路線錯誤時沒有里程與道路名稱，Planner 的輸出沒有被當成路線）；`FormBlocked`（行程描述被擋下時 Planner 的呼叫次數是 0，S26）；`PlannerUnavailable`（UNDERSTAND 拒答）；`RefuelUnsupported`；`BreakBlocked`；`output_validation_error`（以單元測試直接對 AS-4 的關卡給一個不合格的模板）。(3) S2、S12、S20（涵蓋比例與去回里程差的數值等於路線摘要）、D13、D14。(4) Planner 的文字寫「FEASIBLE」或其他狀態時，結果的狀態不變（H-4）。(5) 每一個 PlanResult 通過 E-8；送給 transport 的每一份輸入都通過 LM-6（S22）。(6) RN-3：一次規劃中 transport 的呼叫次數不超過 4。(7) E-4、E-9 |
| 排除 | 介面（G-APP）；真實 API（W-PLN-LIVE）；正式的 resolver（W-PLN-RREQ）；知識庫（W-PLN-KB）；工具資料的取得（G-SRC） |
| 依賴 | PLN-3、PLN-4、PLN-5、VAL-3 |
| AB | AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-10、AB-13 的部分 |
| 高風險類別 | **H-4**（Planner 輸出與 Validator 結果的合併、規則 5 的關卡、計畫狀態不可被改寫：判定 3.4 第 2 項）、**H-2**（外送內容的組成、結果中不含座標：判定 3.2 第 3、4 項）、**H-3**（顯示的固定文字、模擬證據的標示：判定 3.3 第 4 項） |
| FM-6 | 不觸及 |

建議的執行順序（並行度 1，依賴在前）：PLN-1 → PLN-2 → PLN-3 → PLN-4 → PLN-5 → PLN-6（PLN-5 只依賴 PLN-1、PLN-2，可以在 PLN-3 之前）。三份 Spec 的整體順序：CON-1 → CON-2 → VAL-1 → VAL-2 → VAL-3 → PLN-1 → PLN-2 → PLN-3 → PLN-4 → PLN-5 → PLN-6；各 Spec 的 SIA 在該 Spec 最後一張 Ticket 結案之後。

## 7. 分配到的 acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-1 | ①–⑧ 流程中主程式的確定性部分與 Planner 的介面（第 3.2 節第 1 點），以合成輸入與腳本化的 Planner 證明。**不含**端到端的實際執行證據（W-PLN-LIVE、G-SRC、G-APP、W-PLN-RREQ）；AB-1 在那之前不得記為 PASS |
| AB-2 | 行程描述的解讀與驗證（代號、引文、衝突）、一次追問與回覆的套用、來回與單向、期限的名稱、輸入保護、休息需求。不含詞彙表的內容（G-KB）與提示的實際正確率（W-PLN-LIVE） |
| AB-3 | `ridden_share_pct` 填入 RouteSummary。固定告知句的選用與顯示屬 G-APP |
| AB-4 | 每一次 ETA 之前的 RI 守門接線（TI-RTE-PLN-1）、每個候選的典型與保守估計 |
| AB-6 | 加油停留與加油休息的安排、重新規劃的加油、規則 2 的接線 |
| AB-7 | 候選迴圈、重新規劃的合法性與停止、無可行解的報告、評估失敗、規則 5 的關卡、Planner 不能改寫狀態 |
| AB-10 | NFR1：結果的數值與證據來自工具（AS-6、AS-7）；NFR2：輸入保護與送給 LLM 的內容（GD、LM-6）；NFR4：ETA 未知、工具 UNKNOWN 的傳遞、各種失敗不產生計畫；NFR5：注入證據的 `simulated` 原樣保留 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

不分配：AB-5（W-VAL-R3、W-CON-WX）；AB-8（G-APP）；AB-9（W-PLN-KB）；AB-11（G-E2）；AB-12（G-DOC）。

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SPLN-AC1 | PLN-1～PLN-6 依 orch-default §7 結案 | audit records、worklogs |
| SPLN-AC2 | 跨 Ticket 的整合：PLN-6 AC(1)、(2) 在最終 subject 上通過，實際經過每一個環節 | 測試與 pytest 輸出 |
| SPLN-AC3 | Fail closed：沒有任何路徑在 Planner 失敗、輸出不合格、休息排不進去、守門拒絕、評估失敗或規則 5 失敗時產生可作為建議的計畫；不以 LLM 的輸出代替路線或數值 | 測試與程式閱讀 |
| SPLN-AC4 | 沒有支出：程式中沒有自動建立 `SpendAuthorization` 的路徑；測試沒有網路與 LLM 呼叫（E-4） | AST、測試 |
| SPLN-AC5 | 隔離與範圍：E-9；第 6.0 節不得修改的路徑沒有變更；FM-6 不受影響；SPEC-B1、R1、E1、RTE、CON、VAL 的測試全數通過 | AST、diff、pytest |
| SPLN-AC6 | Tracked items 的接線：TI-RTE-PLN-1、TI-RTE-PLN-2、C-27-3、C-27-4、C-27-5、TI-RTE-SIA-01、C-24-2、C-25-1、CL-B1-5 依第 9.2 節的處置有測試或程式閱讀的證據 | SIA |
| SPLN-AC7 | 用語：E-7 | diff |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

第 5 節的全部 work items；真實資料與真實 API 上的表現（提示的正確率、拒答率、費用）；Rider Profile 與詞彙表的檔案；介面的顯示；E2；`DESIGN.md`、SPEC-001 的文字同步。以合成資料與腳本化 Planner 得到的結果只證明程式的行為。

### 8.3 Implementation readiness（SPEC-PLN）

**Implementation-ready（GitHub Issue 建立後）。** 原本需要 Executor 猜測的設計——主程式的模組位置與隔離、輸入保護的樣式、表單檢查、Profile 與詞彙的形狀、工具輸入的形狀、UNDERSTAND 的輸出與驗證、追問的題目與文字、回覆的套用、休息的對應與合併、預設休息的走法、路線目錄的建立與凍結、RI 守門的位置、候選的時間、`plan_id`、評估失敗的處理、重新規劃的合法性與停止、LLM 的參數、端點、支出守門、拒答與失敗的處理、外送前的隱私檢查、各步驟的 JSON、提示的必要內容、固定模板、規則 5 的關卡、結果與證據的組裝——都已在第 4 節固定。

### 8.4 本 run 的 implementation-readiness 結論（三份 Spec）

**可以執行。** 11 張 Ticket（CON-1、CON-2、VAL-1～VAL-3、PLN-1～PLN-6）在 Issues 建立後即可依第 6 節的順序執行，全部只需要合成資料與 mock，不需要 API 支出、憑證或 `data/`，也不觸及 FM-6。**產品的實際執行仍不可行**：它需要第 5 節的 W-PLN-LIVE（acceptor）、G-SRC、W-VAL-R3（acceptor）、W-PLN-RREQ 與 G-APP；這些完成之前，AB-1、AB-5、AB-9 不得記為 PASS。

## 9. 需要 acceptor 或其他 authority 的事項；tracked items

### 9.1 需要的 authority

| # | 事項 | Authority | 理由 |
| --- | --- | --- | --- |
| A-1 | 建立 11 張 Ticket 的 GitHub Issues | OC-1 §4.1、D-3（Agents；Orchestrator） | 建立前檢查重複 |
| A-2 | 開發、Demo 與之後的 LLM 支出（W-PLN-LIVE；AB-1、AB-9 的實際執行） | **acceptor** | RB-4；OC-1 D-5、§9.1 C-1 |
| A-3 | 氣象署授權碼與 C3 的氣象署部分（W-VAL-R3、W-CON-WX、G-SRC 的預報與暮光終） | **acceptor** | RB-3；SB-3／SB-4／SB-5 |
| A-4 | 詞彙表的公路與地標（W-PLN-RREQ、W-PLN-KB） | **acceptor** | first-run A-7 |
| A-5 | 本 record 第 4 節的 DA 決定，特別是：UN-5（目的地缺或有詞彙表以外的地名時直接 `not_in_gazetteer`）、UN-7（v1 不支援行程描述中指定的加油，以固定訊息擋下）、BR-2（休息對到起點或終點時不產生計畫）、BR-3（合併）、FM-2 的 1000 字元與 24 小時、CQ-7（預設休息缺設定時的追問）、LM-1（不用 structured outputs、不送 thinking）、EV-5 的候選上界 | acceptor（只供知悉；不需要回覆即生效） | 要改變屬 SPEC-PLN 的修訂；改變 Q-1／O-2 的裁決屬 acceptor |
| A-6 | 若要求在 v1 就支援行程描述中指定的加油（取消 UN-7） | acceptor 指示；DA derive（W-PLN-ACQ） | Q-PLN-FUEL-1 |

### 9.2 Tracked items（繼承項目的歸屬）

| ID | 事項 | 處置 | Owner |
| --- | --- | --- | --- |
| TI-RTE-PLN-1 | 每次 ETA 前的守門；途經點交給 `build_catalog`；`routing` 路線的 `name`；`ridden_share_pct` 填入 RouteSummary；`distance_m` 與 `total_length_m` 的分工 | **納入**：EV-1、EV-3（PLN-3）；RT-1、AS-2（PLN-6）；FU-3 | PLN-3、PLN-6 的 Executor；SIA 核對（SPLN-AC6） |
| TI-RTE-PLN-2 | 途經點對到起點或終點時的休息 | **納入**：BR-2（PLN-2），TX-BREAK-ENDPOINT | PLN-2 |
| C-27-3 | RI-2／CS-3 只比 `route_id` | **v1 以設計排除**：EV-1 只用同一次規劃的 `AdoptedRoute`；讀凍結路線目錄時的比對留給 G-E2 | PLN-3；殘餘 → DA（G-E2） |
| C-27-4 | `compute_eta` 不比較 scheme | **納入**：EV-3 | PLN-3 |
| C-27-5 | 路線目錄的 dict 可變 | **納入**：EV-2（凍結的位元組複本）；不修改 `routes` 的介面 | PLN-3 |
| TI-RTE-SIA-01 | `segment_route` 的 `__context__` | **納入**：DD-PLN-5（只經 `build_catalog`，例外不外流）；判定 RTE-1 **不需要**修改 | PLN-3 |
| C-24-2 | `SegmentedRoute` 的 `repr` 含座標 | **納入**：DD-PLN-5、LM-6 | PLN-3、PLN-5 |
| C-25-1 | 加油站與途經點輸入容器的型別 | **納入**：TL-2（新 `list` of `dict`） | PLN-3 |
| CL-B1-5／RI-1～RI-3 | 組合路線目錄與配速表時的 RI 處理 | **納入**：EV-3 | PLN-3 |
| TI-RTE-CON-1、C-26-3 | `ridden_share_pct` 的序列化與計數 | **納入**：SC-4 | CON-2 |
| TI-RTE-SRC-1 | 加油站欄位、`station_snapshot_version`、simulated 標記 | 維持 tracked；介面以 TL-2、FU-6 為準 | DA（G-SRC） |
| C-8-1 | 規則 3 的 k 由折返點產生、`in_range` 寫入 WeatherSegment | 維持 tracked | DA（W-VAL-R3） |
| TI-C13-2、C-13-7 | `contracts/` 的樣式收緊 | 維持 tracked；修改 `contracts/` 觸及 FM-6 | DA（G-CON 之後的修訂；TI-FRZ-1） |
| TI-FRZ-1 | 之後的 derivation 寫明是否觸及 FM-6 | **本次回答：三份 Spec 都不觸及**（第 4.10 節） | DA |
| Q-PLN-FUEL-1 | 行程描述中指定的加油與第一次規劃的加油策略 | 新 tracked；UN-7 暫時擋下 | DA（W-PLN-ACQ）；A-6 |
| TI-PLN-SB6-1 | 7.12 第 5 項的介面說明（U-3）與期末報告的限制、第 7 項的 E2 題目檢查 | 新 tracked | DA（G-APP、G-DOC、G-E2） |
| TI-PLN-DOC-1 | 文字同步（建議，不是 AC）：SPEC-001 §11.1 的 SB-6 狀態、SB-10 中本次審查的項目、OQ-8、5.4 的道路寫法清單；`DESIGN.md` §9.1 的 `planner`（主程式）、`sources`、`plan` 列與 PD-5 的「尚未選定」；§12 的已知行為（起點加油站、油耗用折線長度、輸入保護的限制、提示未以真實 API 驗證） | 新 tracked | DA（G-DOC） |
| TI-PLN-E2-1 | E2 的 A3 使用同一組提示與 `status_origin`；A1／A2 的流程；提示的凍結 | 新 tracked | DA（G-E2） |

## 10. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 本 Spec 只寫定裁決沒有寫、實作必須的操作定義（第 4 節每一項的依據欄），屬治理 §5.3 第 2 類。O-2、Q-1、Q-3 第 3 項、處置 9.5～9.8 的規則原樣實作；BR-2 是 O-2 第 (iii) 點的直接適用；UN-7 是 fail closed 的暫時形態，不刪除任何 Must（加油的檢查與重新規劃的加油照常）；第 08 行的工具呼叫是分階段實作。
- LM-1 只使用 PD-5 的技術須知允許、而且 C3 實際用過的參數；不改變 PD-5 的選擇。
- 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction，沒有修改 OC-1 的 acceptance boundary；沒有契約變更；沒有豁免任何 audit。

**Boundary：在 OC-1 boundary 內**（第 3 節）。

**Escalation：沒有。** E-DA/D1 不成立：Q-PLN-FUEL-1 是唯一兩個合理設計的後果實質不同的問題（由 LLM 對應或以確定性規則對應騎士指定的加油），本 Spec 不需要裁決它——它屬 W-PLN-ACQ，v1 以 UN-7 fail closed，不預先選擇任一設計；其他選擇都可由既有裁決、C3 的證據與 fail-closed 原則裁決。E-DA/D2 不成立：本 DA 對 G-PLN、G-VAL、G-CON 沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 11. 受影響的 work items 與 evidence

- **新 Tickets**：CON-1、CON-2、VAL-1～VAL-3、PLN-1～PLN-6；Issues 待建立（A-1）。
- **SPEC-B1、SPEC-R1、SPEC-RTE、SPEC-E1**：不修改其程式與測試，只呼叫既有函式。
- **E1 Lite**：FM-20261120-01 不受影響（第 4.10 節）。
- **G-SRC**：以 TL-\* 與 FU-6 為介面；**G-RREQ**：以 PD-INJ 的 `resolve_route` 為介面；**G-APP**：以 RN-1 的入口、`Outcome` 與 SPEC-CON 的文字為介面；**G-E2**：TI-PLN-E2-1；**G-DOC**：TI-PLN-DOC-1、TI-RTE-DOC-1。
- **OC-1 的分配核對**：三份 Spec 加入後，AB-7 的大部分、AB-2、AB-6 的剩餘部分有了分配；AB-5、AB-8、AB-9、AB-11、AB-12 仍有未分配或 BLOCKED 的部分。全部分配的核對仍由同一 OC-1 最後一份未結 Spec 的 SIA 進行。

## 12. 執行紀錄（三份 record 共用）

讀過：Bindings m3 全文；治理本文的相關條文（經 Bindings 與既有 records 引用）；run record 全文；OC-1 全文；first-run derivation 全文；`derivation-spec-rte.md` 全文（作為格式範本）；SPEC-RTE phase acceptance 全文；SPEC-R1 phase acceptance 第 7～14 節；SPEC-B1、SPEC-UI0、SPEC-E1 phase acceptance 中 G-PLN、G-VAL、G-CON、CL-B1-5 的相關行；`decision-20261120-pd5-model.md` 全文；`decision-20261120-e1-freeze-preparation.md` 第 0～1.4、7、8 節與 TI-FRZ-1 相關行；高風險類別 record 第 2～8 節；`DESIGN.md` §1～§5 開頭、§7、§8、§9.1、§9.2；SPEC-001 全文；SPEC-RESOLUTION-001 §2.6；`ui0_decision_table.md` 的 U 列；W-C3 worklog 中參數與花費的行；`src/moto_copilot/` 的 `contracts/schemas.py` 全文、`contracts/validate.py` 的函式清單與 `expected_break_times`、`checkpoint_arrival`、`contracts/freeze_manifest.py` 的 `CODE_DIRECTORIES`、`code_fingerprint_paths`、`pace/table.py` 的 `compute_eta`、`routes/` 的公開介面與 `RouteCatalog`、`build_catalog`、`check_category_scheme`、`rebuild_catalog`、`compute_ridden_share`、`routing/source.py` 第 60～194 行、`routing/store.py` 的方法清單、`routing/snapshot.py` 的 `acquired_at`、`routing/target_gpx.py` 的錯誤 case、`validator/` 全部、`app/ui0_guard.py`；`experiments/llm_smoke_test/smoke_test.py` 中 `PRICES`、`Budget`、`AnthropicModel`、`_parse_plan`、`check_endpoint` 等段落（只讀原始碼）；`tests/conftest.py` 開頭、`tests/test_rule3.py` 的匯入檢查位置；`pyproject.toml`。

執行：`git rev-parse HEAD`（`cc29dec`；`0e45d77..cc29dec` 只改 run record）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；`git diff --quiet 873e37a..HEAD -- DESIGN.md docs/spec docs/cr docs/ui docs/requirement`（exit 0）；`.venv` 中 `anthropic` 2.8.0、`jsonschema` 4.26.0 的版本查詢；限定在 `docs/`、`src/`、`experiments/llm_smoke_test/`、`tests/` 的搜尋。沒有執行 pytest（本 derivation 沒有修改程式）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本，沒有讀 C3 的結果檔，沒有讀保留行程；沒有呼叫 GitHub，沒有網路或 API 請求；沒有修改程式、測試、`DESIGN.md`、`docs/spec/` 或既有 records；沒有派工任何 subagent。只 commit 三份 derivation record（SA-1），不 push。

Decision: SPEC-CON v1、SPEC-VAL v1、SPEC-PLN v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義；SB-6 由 DA 審查完成（就 OC-1 §5 而言 CLOSED）；主程式對應 `src/moto_copilot/planner/`；11 張 Ticket implementation-ready（Issue 建立後），只用合成資料與 mock；W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB BLOCKED（acceptor），W-PLN-ACQ、W-PLN-RREQ 未 ready；不觸及 FM-6；沒有 escalation。

## 13. Clarifications（2026-11-20）

以下是 SPEC-PLN v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 Issue #29 R1 audit 的 routing signals 寫定；完整的裁決與 R-29-PLN1-1～R-29-PLN6-2 在 `docs/governance/records/decisions/decision-20261120-issue29-qda.md`。PLN 各 Ticket 的 Issue 內文必須附上對應的 R-\*。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-1 | GD-3、FM-2、UN-2、LM-6；PLN-1、PLN-2、PLN-5 | **檔名與路徑在輸入端擋下（GD-5）。** 行程描述（NFKC 後）`plan.has_gpx_name` 成立，或以空白分開的任何一段 `plan.starts_like_path` 成立時，`check_form` 回傳 `free_text_has_file_name`，訊息 `TX_GUARD_FILE`，不送出、不保存原文。GD-3 呼叫 `plan.has_coordinate_pair`，不另寫一份；LM-6 的座標、`.gpx`、路徑檢查也呼叫這三個函式。**UN-2a**：Planner 的每一個引文本身不得使三個函式任何一個成立，否則 `invalid_output`。V-9 與 AS-7 不變，保留為後備 |
| CL-PLN-2 | EV-1、EV-3、EV-4、EV-8、RP-1、RN-1、AS-7；PLN-3、PLN-4、PLN-6 | **評估失敗與第 0 輪。** 路線目錄建立失敗（EV-1）不產生 PlanResult：`Outcome` 增加 `PreparationFailed(message)`，訊息是 5.5「評估失敗」的文字（U-17）。EV-3、EV-4、EV-8 的失敗產生 `evaluation_failed`，附第 0 輪（評估在第一個候選之前中止時 `candidates_evaluated = 0`、`best_status = NO_CANDIDATES`），`stop_reason` 全部 `null`；`candidates_total` 是 EV-5 的出發時間數。RP-1 寫入的 `stop_reason` 符合 SPEC-CON CL-CON-1 |

**Clarification（2026-11-21）。** 由 Design Authority 依 Issue #32 的 BLOCKED-32-1 寫定；完整內容在 `decision-20261121-issue32-qda.md` 第 8 節（R-32-PLN6-2、R-32-PLN6-3）。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-3 | AS-3（S4）、AS-4；PLN-6 | S4 指名計畫加油站時，`name` 是 `null` 或 `validator.is_mask_eligible(name)` 不成立，就以 `plan.texts.checkpoint_label(None, "fuel_station", checkpoint_id)` 的標籤指名；`mask_names` 只放合格的名稱。固定模板在規則 5 下必須 PASS（規則 5 依 SPEC-VAL CL-VAL-7、CL-VAL-8 自動遮蔽識別碼與 `road_names`） |

**Clarification（2026-11-21，續）。** 由 Design Authority 以 escalated mapping（E-DA/D2）依 Issue #32 R2 audit 的 QDA-R2-32-01、QDA-R2-32-02 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整內容、論證與 R-32-PLN5-2、R-32-PLN6-4、R-32-PLN6-5 在 `decision-20261121-issue32-qda.md` 第 10 節（10.3 的 CL-PLN-4、10.4、10.6）。上文沒有改動；**CL-PLN-3 的規則不變，它的末句（「固定模板在規則 5 下必須 PASS（…CL-VAL-8…）」）由 CL-PLN-4 第 5 點取代**；AS-3 與本項衝突時以本項為準。TX-EXPL、TX-CPLABEL（SPEC-CON，CON-1）不變；AS-4 不變。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-4 | AS-3（S3／S3r、S4）、AS-4、LM-9 的 EXPLAIN 輸入；PLN-5、PLN-6 | (1) **S3／S3r**：道路名稱＝`route.road_names` 的每一個名稱去掉前後空白、去掉空字串、依序去掉重複；這份清單非空而且每一個名稱 `validator.is_road_name_usable(name)` 都成立時用 S3r（照去掉前後空白的原字串、以「、」相接），否則用 S3，不列道路名稱，不得只列出一部分。(2) **S4**：計畫加油站的 `name` 不是 `null` 而且 `validator.is_mask_eligible(name)` 成立時以去掉前後空白的 `name` 指名，否則以 `checkpoint_label(None, "fuel_station", checkpoint_id)` 指名（判斷式的內容依 SPEC-VAL CL-VAL-11）；指名的站都是推薦候選 `fuel_plan.checkpoints` 中的檢查點。(3) `mask_names` 照 AS-4，至少包含 S4 以名稱指名的每一個名稱。(4) **EXPLAIN 的輸入**：`road_names`＝S3r 列出的清單（用 S3 時是空清單），`refuel_names`＝S4 的標籤。(5) PLN-6 只以這兩個判斷式決定模板的形狀，不以試呼叫 `check_traceability` 決定；依 (1)～(3) 組成的固定模板在規則 5 下 PASS（SPEC-VAL 的 INV-T），FAIL 是程式錯誤，結果照 SPEC-001 7.7 第 3 步是 `output_validation_error`（R-32-PLN6-3 不變）；模板與 Planner 文字各自 PASS 時 `final_output` 的檢查必然 PASS（INV-J） |

**Clarifications（2026-11-21，續）。** 由 Design Authority 依 Issue #33 R1 audit 的 routing signals QDA-33-01～03 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整內容、案例與 R-33-1～R-33-6、R-33-PLN2-1、R-33-PLN5-1、R-33-KB-1、R-33-DOC-1 在 `docs/governance/records/decisions/decision-20261121-issue33-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-5 | GD-1；PLN-1 | 「16 個字元以內」只計街道用語之後、最後一段數字之前的填充字元；最後一段數字與其後到「號」之間的空白不計入、不限長度 |
| CL-PLN-6 | GD-1、§7.12 第 2、4 項、U-1；PLN-1、G-KB | 「公路的寫法不得被擋下」的驗收範圍是 SPEC-VAL R5-4 的 P1～P6 寫法與詞彙表中的公路名稱（單獨出現或接在街道名稱之後）；其他與門牌同形的寫法是 §7.12 第 4 項容許的誤擋 |
| CL-PLN-7 | GD-1、GD-2、新增 GD-6、GD-7、LM-6；PLN-1、PLN-5 | GD-1、GD-2 的數字接受 ASCII 數字與中文數字 `〇零一二兩三四五六七八九十百千`（填充字元加入 `〇零兩千`）；GD-6：ASCII 以外的 `Nd` 數字以 `free_text_blocked` 擋下；GD-7：GD-1～GD-5 另在去掉 `Cf`、`Co`、`Cn` 字元的看法上判定，任一成立就擋下；LM-6 同樣在兩種看法上檢查；`has_high_precision_decimal` 維持 ASCII |

**Clarification（2026-11-21，續二）。** 由 Design Authority 依 Issue #33 的 BLOCKED-33-1 與 C-10 寫定；完整內容在 `decision-20261121-issue33-qda.md` 第 7 節。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-8 | GD-1、GD-7、LM-6；PLN-1、PLN-5 | GD-1 從任何一個街道用語（含「段」「巷」「弄」）起算；`decision-20261121-issue33-qda.md` 第 2.1 節第 7 列依第 7.1 節更正為「擋下」。GD-7 的第二種看法去掉 `Cf`、`Co`、`Cn`、`M*`、`S*` 類的字元（不去掉標點）；LM-6 使用同一份類別 |

**Clarification（2026-11-21，續三）。** 由 Design Authority 依 Issue #33 R2 的 QDA-R2-33-01 寫定；完整內容在 `decision-20261121-issue33-qda.md` 第 8 節。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-9 | GD-5、GD-7、LM-6、R-33-DOC-1；PLN-1、PLN-5、G-APP、G-DOC | 檔名與路徑以 ASCII 的寫法辨識；組合記號在 NFKC 時與字母合成（例如 `ride.g\u0301px`、`C\u0301:\…`）或以其他文字系統的相似字母寫成的檔名與路徑，是 7.12 第 5 項的已知限制，GD 與 LM-6 不另外處理；文件與介面說明如實寫出 |

**Clarifications（2026-11-21，續四）。** 由 Design Authority 依 Issue #34 的 BLOCKED-34-1 與 C-13 寫定；完整內容與 R-34-1、R-34-2、R-34-PLN-1、R-34-PLN6-1、R-34-PLN45-1 在 `decision-20261121-issue34-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-10 | DD-PLN-1、§6.0；PLN-2～PLN-6、G-APP | `planner/__init__.py` 維持 PLN-1 的內容，PLN-2～PLN-6 不修改它（§6.0「只增加匯出」的許可對它們撤回）；公開名稱由各子模組的 `__all__` 提供；對外的入口是 `moto_copilot.planner.run`；`import moto_copilot.planner` 只載入 `form`、`guard` 與 `plan`，是永久的不變條件 |
| CL-PLN-11 | §6.0 E-9；PLN-2～PLN-6 | 每張 Ticket 對自己新增的模組以 AST 與 `python -I -c "import moto_copilot.planner.<module>"` 證明匯入隔離：`llm/` 以外不載入 `anthropic`、`openai`、`moto_copilot.planner.llm`、HTTP 的請求端模組與 `experiments`，允許 DD-PLN-3 列出而且確實使用的模組；`planner/llm/` 在匯入時不載入 `anthropic`；PLN-1、PLN-2 的既有 E-9 測試保持通過、不得修改 |

**Clarifications（2026-11-21，續五）。** 由 Design Authority 依 Issue #34 R1 的 R1-34-01 與 QDA-34-01～05 寫定；完整內容與 R-34-3～R-34-10、R-34-PLN4-1、R-34-PLN6-2、R-34-PLN5-1、R-34-KB-1、TI-PLN-BR5-1 在 `decision-20261121-issue34-r1-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-12 | PD-VOC、PD-PRO、SPEC-001 4.1；PLN-2、G-KB | `turnaround` 是保留代號：詞彙表的地點代號、道路入口代號與出發錨點代號都不得是它（逐字比較），建構時以固定訊息的 `ValueError` 拒絕；追問的答案在主程式內保留類別，不以字串推斷 |
| CL-PLN-13 | UN-5、UN-7、UN-1、CQ-8、AR-1、AR-2、§6.2 AC(8)；PLN-2、PLN-6、G-KB | (1) 順序 UN-1／UN-2 → UN-4 → UN-5 → UN-7 → 追問；(2) `via` 重複代號是 `invalid_output`；(3) 地點名稱、每條道路的入口名稱、出發錨點的名稱互不衝突，也不等於固定選項的文字，由 `PlaceVocabulary` 與 `check_vocabulary_for_profile` 檢查，不合格是設定錯誤，PLN-6 在 UNDERSTAND 之前檢查；(4) AC(8) 只限制 AR-2，折返點的預設休息在 ETA 未知時照常 |
| CL-PLN-14 | PD-IO、DD-CON-2；PLN-2～PLN-6 | 輸入輸出型別與中間資料的 `repr` 不含未經驗證或可能取自行程描述的字串 |

**Clarifications（2026-11-21，續六）。** 由 Design Authority 依 Issue #35 R1 的 RS-35-01、RS-35-02 寫定；完整內容與 R-35-PLN6-1～4、R-35-PLN4-1、R-35-SRC-1、TI-PLN-TL3-1 在 `decision-20261121-issue35-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-15 | AR-2、EV-3、EV-4、CL-PLN-2、RN-2；PLN-6 | AR-2 的無休息 ETA 以 `departure_time = earliest_departure`、`breaks = []` 經 `guarded_eta` 計算；失敗時 `evaluation_failed`，`failure` 是 TX-STEP-ETA，`{time}` 是 `earliest_departure` 的 DF-1；RN-2 中第一個失敗的步驟優先（EV-4 已失敗時沿用涵蓋比例的 TX-STEP） |
| CL-PLN-16 | TL-3、EV-6；PLN-6、G-SRC | `source_available = True` 時 `evidence` 必須是 `EV-ROAD`；G-SRC 保證，PLN-6 在 UNDERSTAND 之前檢查，不合格是工具輸入的錯誤（固定訊息的 `ValueError`，不是 `Outcome`）；規則 4 的 `evidence_ids` 維持「有來源時 `EV-ROAD`」 |

**Clarifications（2026-11-21，續七）。** 由 Design Authority 依 Issue #36 R1 的 RS-36-01、RS-36-02 寫定；完整內容與 R-36-1～R-36-3、R-36-PLN5-1、R-36-PLN6-1 在 `decision-20261121-issue36-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-17 | RP-7、LM-10；PLN-4、PLN-5 | 來回行程的檢查點 `leg`：折返點本身與它之前的是 `outbound`，之後的是 `return`（SPEC-RTE CN-2）；單向行程全部是 `outbound` |
| CL-PLN-18 | BR-3、BR-5、AR-1、AR-2、RP-2、RP-7；PLN-2、PLN-4、PLN-6 | 每一筆休息的 `duration_s` 是 60 的正整數倍（不變條件）；PLN-4 的 `plan_rounds` 在評估之前一致拒絕不合格的安排（固定訊息的 `ValueError`，程式錯誤），不取整、不改長度；PLN-3 的 `evaluate_round` 照契約 4 不變 |

**Clarifications（2026-11-21，續八）。** 由 Design Authority 依 Issue #37 R1 的 RS-37-01～03 寫定；完整內容與 R-37-1～R-37-6、R-37-PLN6-1、R-37-APP-1、R-37-LIVE-1、Q-ACC-37-1 在 `decision-20261121-issue37-qda.md`。本表不授權任何 API 支出（RB-4）。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-19 | LM-4；PLN-5 | 最壞情況是保守上界：輸入 token ＝ `system` 與輸入文字的 UTF-8 位元組數＋256，輸出 ＝ `max_tokens`；`usage` 讀不到時以最壞情況累加；`usage` 的費用大於事前最壞情況時，該授權之後的呼叫一律拒絕；上界的假設與保留量 NOT VERIFIED |
| CL-PLN-20 | LM-4；PLN-5、W-PLN-LIVE | 上限的範圍是一份 `SpendAuthorization` 物件在一個程式行程中的總支出，同一份授權建立的 transport 共用一個累計；跨行程的累計不由程式保證，由 acceptor 在授權時決定（Q-ACC-37-1） |
| CL-PLN-21 | LM-6、S22；PLN-5、G-APP | 送出前的檢查也套用到序列化之後的整份 JSON 文字（兩種看法），數值欄位因此受座標樣式的檢查；不取整 |

**Clarification（2026-11-21，續九）。** 由 Design Authority 依 Issue #37 的 C-13 寫定；完整內容在 `decision-20261121-issue37-qda.md` 第 8 節（R-37-7、R-37-8）。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-22 | CL-PLN-21、LM-6；PLN-5 | 序列化之後的整份 JSON 文字只以 `plan.has_coordinate_pair` 與 `guard.has_high_precision_decimal`（兩種看法）檢查；不在序列化文字上套用 `.gpx`、路徑或 `text_problem` 的其他部分；字串的完整檢查照舊逐欄進行。CL-PLN-21 的「與字串相同的檢查」依此讀 |

**Clarification（2026-11-21，續十）。** 由 Design Authority 依 Issue #38 R1 的 QDA-38-01 寫定；完整內容與 R-38-1～R-38-4、R-38-APP-1、TI-PLN-UX-1 在 `decision-20261121-issue38-qda.md`。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-23 | RN-1、CQ-8、CL-PLN-10、R-34-PLN6-1；PLN-6、G-APP | RN-1 的 `Clarification` 是 `planner.run.Clarification`：`request` 與不透明的 `pending`（`PendingRun`，只有 `run` 能建立）；`pending` 只能在同一個行程中原樣交回 `run.continue_plan`，不得讀取、序列化或交給 `apply_answers`；`continue_plan` 拒絕任何不是 `PendingRun` 的值。PLN-2 的 `planner.types.Clarification`（`pending: PendingPlan`）只用在 `interpret` 與 `apply_answers` 之間，不出現在 run 的對外結果中 |

**Clarification（2026-11-21，續十一）。** 由 Design Authority 依 Issue #38 R2 的 QDA-R2-38-01 寫定；完整內容與 R-38-5～R-38-7、TI-PLN-ERR-1 在 `decision-20261121-issue38-qda.md` 第 7 節。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-PLN-24 | RN-1、R-34-PLN6-1、DD-CON-2；PLN-6、G-APP | `run` 轉匯出的 `BreakBlocked`、`RefuelUnsupported`（PLN-2）與 `PreparationFailed`（PLN-3）是同一個類別物件，constructor 的 DD-CON-2 邊界由定義它的模組負責；PLN-6 只對自己定義的類別與函式負責。直接以未知關鍵字或錯誤參數數目建構這三個類別時，Python 的參數綁定錯誤會回顯關鍵字名稱並保留呼叫者的例外，是已知限制；呼叫者不得自行建構 Outcome 物件。硬化屬需要 acceptor 指示的新 Lightweight work item（TI-PLN-ERR-1） |
