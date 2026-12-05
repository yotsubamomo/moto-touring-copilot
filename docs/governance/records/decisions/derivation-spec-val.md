# Derivation record — SPEC-VAL：Validator 的規則 1、2、4、5、計畫狀態、候選排序與油量工具（G-VAL 的前置部分）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-val`（v1，2026-11-20） |
| Spec | **SPEC-VAL v1**＝第 2 節引用的既有段落（commit `cc29dec` 的內容）＋第 4 節的 DA 決定（RR-\*、R1-\*、R4-\*、ST-\*、FU-\*、R2-\*、R5-\*）＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者核對，本 record 不自述） |
| 派工來源 | `docs/governance/records/run/run-20261120-oc1-run4.md`（第 5 節第 1 列） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37a` 接受 |
| 同一次 derivation | `derivation-spec-con.md`（本 Spec 依賴它）、`derivation-spec-pln.md`（依賴本 Spec；跨 Spec 的 boundary、BLOCKED 清單、tracked items 與 readiness 在其第 3、5、9 節） |
| Lane | Formal：三張 Ticket 與依賴；建立 `planner` 與 E2 依賴的判定基線（治理 §3.6-B、C） |
| Tickets | VAL-1、VAL-2、VAL-3（第 6 節）。Issues 待建立 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；VAL-1～VAL-3 implementation-ready（Issue 建立後）。**規則 3 的判定**（由預報產生 RuleResult 與 WeatherSegment）BLOCKED（W-VAL-R3，SB-3／SB-4）；本 Spec 只提供規則 3 結果的**接收**（由 SPEC-PLN 注入）。不觸及 FM-6。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：`validator`、`sources` 是 Must 模組；FR5（依出發油量逐段檢查油量）、FR6（規則 1–5、計畫狀態、無可行解的說明）。
- OC-1 §3.1：AB-6、AB-7、AB-10、AB-13 的部分；AB-7 要求「`validator` 不匯入 `planner` 或任何 LLM client」的匯入限制測試。
- OC-1 §5：SB-3、SB-4 的部分（規則 3 的原因代碼與優先順序）不納入 Tickets；SB-10 的部分在逐項審查後才納入（`derivation-spec-con.md` 第 4.1 節已審查 SD-2、SD-3、SD-4、SD-10、SD-11、SD-19、OQ-2、OQ-6）。
- first-run derivation §6 G-VAL 列；`decision-20261118-spec-r1-phase-acceptance.md` §10.2 G07。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| `DESIGN.md` §4.2 | 規則 1、2、4、5 的表；計畫狀態；候選排序；規則 2 的油量檢查第 1～7 項；§4.1 加油站與油量工具的輸入輸出 |
| `DESIGN.md` §8 | 排序與候選搜尋的測試規格第 1～8、16 項；`RANK` 的定義 |
| `DESIGN.md` §9.2 | `validator` 不得匯入 `planner` 或任何 LLM 客戶端；`sources` 失敗時回傳 UNKNOWN，不拋出預設值 |
| `docs/spec/SPEC-001-plan-schema.md` | 4.4、4.5、4.6、4.7、4.10（Rule5Attempt、InfeasibilityReport）；5.2（規則 1、2、4、5 的列）；5.4 的設定值；7.1～7.7；第 9 節 S4、S5、S9、S11、S20（道路寫法的部分）、D1～D8、D16 |
| `derivation-spec-con.md` | TB-\*、TX-\*、DF-\*、SC-\*、`validate_rule_result` |
| 既有程式 | `contracts/validate.py` 的 `checkpoint_arrival`（只匯入呼叫，不修改）；`validator/rule3.py`（不修改） |

**不屬於本 Spec**：規則 3 的判定（W-VAL-R3）；加油站快照、營業時間的取得與格式（G-SRC）；暮光終與路況事件的取得（G-SRC）；候選的產生、迴圈與重新規劃（SPEC-PLN）；結果的組裝（SPEC-PLN）。

## 3. Boundary determination

**在 OC-1 boundary 內**（跨 Spec 的判定見 `derivation-spec-pln.md` 第 3 節）。

1. 規則 1、2、4、5 的判定條件、計畫狀態、排序與代表性失敗候選都已由 DESIGN §4.2、SPEC-001 5.2、7.2～7.7 與 acceptor 的裁決（PD-1、Q17、Q27 的簡化、CR-01 的規則 5 固定模板優先）寫定；本 Spec 只補上實作必須的操作定義（同一條規則多個 UNKNOWN 原因的順序、`reason` 的模板、油量計算的位置與取位、規則 5 的抽取與道路寫法清單），屬治理 §5.3 第 2 類。
2. **加油站與油量工具放在 `sources/`**（DESIGN §9.1「資料工具：…加油站與續航」）。本 Spec 只寫**計算**：輸入是已正規化的營業時段（每個 `station_ref` 一組當日的時段，或「沒有資料」）；資料集的讀取與營業時間的解析屬 G-SRC（TI-RTE-SRC-1、NV-RTE-1）。因此不需要 NOT VERIFIED 的資料集欄位。
3. **規則 3。** 原因代碼的優先順序含 `R3_AREA_UNMAPPED`（SB-3），預報時段的對應屬 SB-4；依 OC-1 §5 不納入。本 Spec 的計畫狀態只要求四條規則各有一筆合格的 RuleResult，不決定規則 3 怎麼得到。
4. **5.4 的「道路寫法的固定樣式……清單由 Tickets 補齊」** 屬治理 §3.4 所說把必要選擇留給下游；本 DA 在 R5-4 寫定完整清單，不留給 Ticket。

## 4. DA 決定（SPEC-VAL 的一部分）

### 4.1 模組與依賴

| ID | 決定 |
| --- | --- |
| DD-VAL-1 | 新增 `src/moto_copilot/validator/results.py`、`rules.py`、`status.py`（VAL-1）、`rule2.py`（VAL-2）、`rule5.py`（VAL-3）；修改 `validator/__init__.py`：增加匯出，並更新模組說明使其與現況一致（不再寫「其他規則沒有建立」）。新增 `src/moto_copilot/sources/__init__.py`、`sources/fuel.py`（VAL-2） |
| DD-VAL-2 | **匯入限制。** `validator/` 的新模組只匯入標準函式庫、`moto_copilot.plan` 與 `validator` 自己的模組；**不匯入** `planner`（含子模組）、`anthropic`、任何 HTTP client、`sources`、`routing`、`routes`、`pace`、`ingest`、`experiments`（AB-7；DESIGN §9.2；與 CL-B1-6 一致）。`sources/fuel.py` 只匯入標準函式庫、`moto_copilot.plan` 與 `moto_copilot.contracts.validate.checkpoint_arrival` |
| DD-VAL-3 | 純函式：不開檔、不連網、不寫 log；輸入不修改；輸出是新的 dict／tuple。錯誤訊息不含座標與輸入值，只含 ID 與固定原因 |
| DD-VAL-4 | 每一筆 RuleResult 回傳前以 `plan.validate_rule_result` 自我核對，有違反就拋出例外，不回傳 |

### 4.2 RuleResult 與規則 1、4（VAL-1）

| ID | 決定 | 依據 |
| --- | --- | --- |
| RR-1 | `make_rule_result(rule_id, reason_code, reason, evidence_ids, reason_class=None) -> dict`：`result` 由 TB-2 決定；UNKNOWN 時 `reason_class` 必須給且屬於允許的集合，`manual_check_guidance = guidance(rule_id, reason_class)`；其他時兩者是 `null`；`reason` 非空；`evidence_ids` 依給的順序、不重複 | SPEC-001 4.6、5.2、5.3；SD-19 |
| R1-1 | `judge_rule1(*, eta_status, eta_safe_end, latest_arrival, civil_dusk, dusk_unknown_class, trip_type, eta_unknown_detail, evidence_ids) -> Rule1Outcome(rule_result, time_limit, time_margin_s)`。判定順序：(1) `eta_status = unknown` → UNKNOWN `R1_ETA_UNKNOWN`（`UPSTREAM_UNKNOWN`）；(2) `eta_safe_end > latest_arrival` → FAIL `R1_OVER_LATEST_ARRIVAL`（暮光終未知也是 FAIL，Q17）；(3) 暮光終已知且 `eta_safe_end > civil_dusk` → FAIL `R1_OVER_CIVIL_DUSK`；(4) 暮光終未知 → UNKNOWN `R1_DUSK_UNAVAILABLE`，原因分類是 `dusk_unknown_class`（`SOURCE_ERROR` 或 `NO_SOURCE`；暮光終未知而沒有給分類是錯誤）；(5) 其他 → PASS `R1_WITHIN_LIMIT`。等於期限或暮光終是 PASS（「≤」） | DESIGN §4.2；5.2；SD-11 |
| R1-2 | `time_limit` ＝ min(`civil_dusk`, `latest_arrival`)，暮光終未知時是 `latest_arrival`（7.6）；`time_margin_s` ＝ ⌊(`time_limit` − `eta_safe_end`) 的秒數⌋，ETA 未知時是 `None`。時間一律是有時區的 `datetime`，沒有時區是錯誤 | 7.6 |
| R4-1 | `judge_rule4(*, source_available, n_events, plan_date, evidence_ids)`：沒有來源 → UNKNOWN `R4_NO_SOURCE`（`NO_SOURCE`；`evidence_ids` 必須是空清單）；有來源且 `n_events ≥ 1` → FAIL `R4_ROAD_EVENT`；有來源且 0 → PASS `R4_NO_EVENT`。事件是否在這條路線、這一天，由路況工具在呼叫前決定（G-SRC）；規則 4 不預設 PASS | DESIGN §4.2 規則 4；5.2 |

### 4.3 `reason` 的模板（TX-REASON-\*，文字放在 `plan/texts.py`，由 CON-1 實作）

時間以 DF-1、公升以 DF-6、日期以 DF-7 格式化；`{deadline_label}` 取 TB-6；`{cp}` 取 TX-CPLABEL。

| 代碼 | 模板 |
| --- | --- |
| `R1_WITHIN_LIMIT` | 保守抵達時間 {eta_safe_end} 不晚於時間限制 {time_limit}。 |
| `R1_OVER_LATEST_ARRIVAL` | 保守抵達時間 {eta_safe_end} 晚於{deadline_label} {latest_arrival}。 |
| `R1_OVER_CIVIL_DUSK` | 保守抵達時間 {eta_safe_end} 晚於民用暮光終 {civil_dusk}。 |
| `R1_DUSK_UNAVAILABLE` | 取不到民用暮光終的資料；保守抵達時間 {eta_safe_end} 不晚於{deadline_label} {latest_arrival}。 |
| `R1_ETA_UNKNOWN`、`R2_ETA_UNKNOWN` | 無法估計抵達時間：{eta_unknown_detail}。 |
| ETA 未知的細節（`eta_unknown_detail`） | 每個缺配速的類別一段「{category_name}的路段配速資料還差 {k} 個路段」，依 C1、C2、C3 以「；」相接；k ＝ max(1, `min_segments` − 該類別的 `n_segments`)，由 SPEC-PLN 依配速表算出（CR-01：寫明缺的類別與還差多少路段） |
| `R2_FUEL_OK` | 每個檢查點的剩餘油量都不低於安全保留油量 {reserve_l} 公升，計畫加油站的抵達時段都在營業時間內。（沒有計畫加油站時省略「，計畫加油站…」一句，改以「。」結尾） |
| `R2_BELOW_RESERVE` | 抵達{cp}時的剩餘油量 {fuel_l} 公升，低於安全保留油量 {reserve_l} 公升。 |
| `R2_STATION_CLOSED` | 抵達{cp}的時段 {arrival_typ}–{arrival_safe} 有部分不在營業時間內。 |
| `R2_STATION_HOURS_UNKNOWN` | {cp}沒有營業時間的資料。 |
| `R2_PROFILE_INCOMPLETE` | Rider Profile 缺少{missing}。（`{missing}`：「油箱容量」「平均油耗」或「油箱容量與平均油耗」） |
| `R4_NO_EVENT` | 事件來源中沒有這條路線在 {plan_date} 的封閉或管制事件。 |
| `R4_ROAD_EVENT` | 路線上有 {n} 筆封閉或管制事件。 |
| `R4_NO_SOURCE` | 沒有可用的路況事件來源。 |
| `R5_TRACEABLE` | 說明文字中的每個數值都能在結構化欄位中找到。 |
| `R5_UNTRACEABLE` | 說明文字中有 {k} 個數值或道路寫法找不到來源。 |

規則 3 的模板屬 W-VAL-R3，不在此表。

### 4.4 計畫狀態、排序與評估（ST-\*，VAL-1 的 `status.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| ST-1 | `plan_status(rule_results)`：恰好規則 1～4 各一筆（否則錯誤）；全部 PASS → `FEASIBLE`；沒有 FAIL、至少一條 UNKNOWN → `CONDITIONAL`；至少一條 FAIL → `INFEASIBLE` | 7.2；D7 |
| ST-2 | `rank_key(candidate) = (狀態等級, departure_time)`，`FEASIBLE` = 2、`CONDITIONAL` = 1；`recommend(candidates)`：排除 `INFEASIBLE`，取 `rank_key` 最大者；沒有時 `None`；兩個候選的 `rank_key` 完全相同是錯誤（同一輪的出發時間不會重複）；結果與輸入順序無關 | 7.3；D1～D6 |
| ST-3 | `representative_failure(candidates)`：最後一輪全部 INFEASIBLE 時，取 FAIL 規則數最少者，平手取 `departure_time` 最晚者；沒有候選時 `None` | 7.5；S11 |
| ST-4 | `fail_counts(candidates)`：`{"rule_1": …, "rule_4": …}`，每條規則 FAIL 的候選數 | 4.10 |
| ST-5 | `best_status(candidates)`：沒有候選是 `NO_CANDIDATES`；否則全部候選中最高的狀態（`FEASIBLE` ＞ `CONDITIONAL` ＞ `INFEASIBLE`） | 4.9 |
| ST-6 | `evaluation_record(total, evaluated, failure)`：`failure` 是 `None` 時要求 `evaluated == total`，`completed = true`；`failure` 非 `None` 時 `completed = false`；`step_min = 15` | 4.4 |

候選是 SPEC-001 4.5 的 dict；`departure_time` 以 SC-1 的字串比較前先解析為 `datetime`。

### 4.5 油量工具（FU-\*，VAL-2 的 `sources/fuel.py`）

`compute_fuel_plan(*, route_segments, checkpoints, eta_header, eta_rows, refuel_checkpoint_ids, tank_capacity_l, consumption_l_per_100km, reserve_pct, start_fuel_pct, station_hours, profile_evidence_id, station_evidence_id) -> FuelComputation`

| ID | 決定 | 依據 |
| --- | --- | --- |
| FU-1 | **清單。** 依路線目錄的檢查點順序（travel order），只取 `start`、`refuel_checkpoint_ids` 中的 `fuel_station`、`turnaround`、`end`。`waypoint` 與沒有安排加油的加油站不列入。`refuel_checkpoint_ids` 中有不是這條路線 `fuel_station` 的檢查點是錯誤 | 4.7；DESIGN §4.2 第 2 項；處置 9.5 |
| FU-2 | **抵達時間。** `start`：兩者 `null`。其他：`contracts.validate.checkpoint_arrival`（在那裡的休息之前抵達）；ETA 的 `status = unknown` 時都是 `null` | 4.7；契約 4 不變條件 4 |
| FU-3 | **油耗。** 相鄰兩個列入的檢查點之間的距離＝`seg_index` 在 [前一個的 `after_seg_count`, 這一個的 `after_seg_count`) 的路段 `length_m` 總和（路線目錄的折線長度，不是 RouteSummary 的 `distance_m`；TI-RTE-PLN-1）。油耗（公升）＝距離 ÷ 1000 × `consumption_l_per_100km` ÷ 100 | DESIGN §4.2 第 2 項 |
| FU-4 | **逐段扣除。** 出發油量（公升）＝`start_fuel_pct` ÷ 100 × `tank_capacity_l`，`start` 的剩餘油量就是它。每到一個列入的檢查點先扣油耗得到抵達時的剩餘油量。計畫加油站：抵達時段已知、營業時段已知時，存在一個時段 (`open`, `close`) 使 `open ≤ arrival_typ` 且 `arrival_safe ≤ close` 是 `OPEN`，否則 `CLOSED`；營業時段是「沒有資料」或抵達時段未知時是 `UNKNOWN`。`OPEN`：抵達之後油量重設為 `tank_capacity_l`（加滿）。`CLOSED`：不重設。`UNKNOWN`：之後每個檢查點的剩餘油量都未知。其他種類的 `station_status` 是 `NOT_APPLICABLE` | DESIGN §4.2 第 3～6 項；4.7 |
| FU-5 | **缺 Profile。** `tank_capacity_l` 或 `consumption_l_per_100km` 是 `None` 時，所有剩餘油量與 `reserve_l` 是 `null`，`profile_missing` 記下缺的項目。不以預設值代替；不預設滿油 | DESIGN §4.2 第 6 項；NFR4 |
| FU-6 | **營業時段的輸入**（`station_hours`）：`station_ref` → 當日（`plan_date`）的時段清單 `[(open, close), …]`（有時區的 `datetime`，`open < close`），或 `None`（沒有資料）；空清單表示當天不營業；缺這個鍵等於 `None`。跨日與 24 小時營業由 G-SRC 表示成時段，本工具不解析營業時間的文字 | G-SRC 的介面（TI-RTE-SRC-1） |
| FU-7 | **輸出。** `FuelComputation.plan`：SPEC-001 4.7 的 FuelPlan（`reserve_pct`、`reserve_l`＝`tank` × `reserve_pct` ÷ 100、`tank_capacity_l`、`consumption_l_per_100km`、`profile_evidence_id`、`checkpoints`）；`fuel_on_arrival_l` 以 DF-6 的規則取小數一位，`fuel_on_arrival_pct`＝公升 ÷ 油箱 × 100 取小數一位（存成 `float`）；`station_evidence_id`：計畫加油站而營業時段不是 `None` 時是 `station_evidence_id`，其他是 `null`。另有給規則 2 用的**未取位**結果：`below_reserve`（依順序，抵達時的剩餘油量 < `reserve_l` 的檢查點；比較的對象是計畫加油站、`turnaround` 與 `end`，**不含 `start`**）、`closed`、`hours_unknown`、`eta_unknown`、`profile_missing`。比較一律用未取位的值 | DESIGN §4.2 第 2、4 項 |
| FU-8 | `reserve_pct` 必須是 0 ＜ x ＜ 100 的數；`start_fuel_pct` 0～100；`tank_capacity_l`、`consumption` 非 `None` 時 ＞ 0；不合格是錯誤（不是 UNKNOWN） | 4.7 |

已知的行為（寫進模組說明，交 G-DOC）：位於起點（`after_seg_count = 0`）的計畫加油站，抵達時的剩餘油量等於出發油量，出發油量低於安全保留油量時規則 2 是 FAIL；油耗以單一平均值計算（DESIGN §12）；距離是折線的長度。

### 4.6 規則 2（R2-\*，VAL-2 的 `validator/rule2.py`）

| ID | 決定 | 依據 |
| --- | --- | --- |
| R2-1 | `judge_rule2(computation, *, eta_unknown_detail, checkpoint_labels, evidence_ids)`：FAIL 先於 UNKNOWN（SD-11）。FAIL 的順序：`below_reserve` 非空 → `R2_BELOW_RESERVE`（`reason` 用第一個）；否則 `closed` 非空 → `R2_STATION_CLOSED`（第一個）。UNKNOWN 的順序：`eta_unknown` → `R2_ETA_UNKNOWN`；否則 `profile_missing` → `R2_PROFILE_INCOMPLETE`；否則 `hours_unknown` → `R2_STATION_HOURS_UNKNOWN`（第一個）。其他 → `R2_FUEL_OK` | 5.2；SD-4；SD-11 |
| R2-2 | UNKNOWN 的順序的理由：ETA 未知時每個計畫加油站的狀態都會是 UNKNOWN，報「沒有營業時間」會誤導；缺 Profile 的指引（補上數值）可以由騎士自己完成。與規則 3 的順序（ETA 優先）同一原則 | — |

### 4.7 規則 5（R5-\*，VAL-3 的 `validator/rule5.py`）

`check_traceability(text, *, candidate, route_summary, mask_names) -> Rule5Check(result, untraceable)`；`rule5_result(check) -> RuleResult`；`rule5_attempt(attempt, text_origin, check, checked_at) -> Rule5Attempt`。

| ID | 決定 | 依據 |
| --- | --- | --- |
| R5-1 | **比對的來源只有推薦候選與路線摘要**（7.7）。值的集合：時間＝候選的 `departure_time`、`eta_typ_end`、`eta_safe_end`、`time_limit`，以及 `fuel_plan.checkpoints` 非 `null` 的 `arrival_typ`、`arrival_safe`（DF-1）；分鐘＝`time_margin_s`（非 `null` 且 ≥ 0，DF-2）；百分比＝`route.ridden_share_pct`（DF-3）、`route.leg_length_diff_pct`、各檢查點的 `fuel_on_arrival_pct`、`fuel_plan.reserve_pct`（DF-3 與 DF-4 兩種寫法）；公里＝`route.distance_m`（DF-5）；公升＝`fuel_on_arrival_l`、`reserve_l`、`tank_capacity_l`、`consumption_l_per_100km`（DF-6）。`null` 不產生任何值 | 7.7；OQ-6 |
| R5-2 | **前處理。** 文字與遮蔽名稱都先做 NFKC 正規化（全形數字與冒號轉為半形）。遮蔽：`route.road_names` 與呼叫者給的 `mask_names`（詞彙表的名稱與別名、出發錨點的名稱、路線目錄檢查點的名稱；SPEC-PLN AS-4）中非空的字串，由長到短，把文字中逐字出現的地方換成 U+FFFC。檢查點名稱也遮蔽：加油站的名稱可能含道路寫法或數字，它們來自工具輸出，不是說明自己產生的數值 | 7.7 第 1 步（遮蔽範圍由本 DA 擴及檢查點名稱） |
| R5-3 | **數值的抽取**（遮蔽之後；每次比對成功或失敗的片段都換成 U+FFFC，避免重複計算）。依序：(a) **永遠找不到來源**：日期（`[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}`、`[0-9]{1,2}\s*月\s*[0-9]{1,2}\s*日`、`[0-9]{1,2}/[0-9]{1,2}`）；小時（`[0-9]+(\.[0-9]+)?\s*個?小時`）；「點」的時刻寫法（`[0-9]+\s*點`）；中文數字加單位（`[〇零一二兩三四五六七八九十百千]+\s*(分鐘|公里|公升|小時|點|%)`）。(b) **5.4 的設定值才算有來源**：公尺（`[0-9]+(\.[0-9]+)?\s*(公尺|米)`，只有 200、100、50）、秒（`[0-9]+\s*秒`，只有 3、180）、天（`[0-9]+\s*天`，只有 30）。(c) 時間 `(?<![0-9])([0-9]{1,2}):([0-9]{2})(?![0-9])`，補成兩位數的「HH:MM」後必須在時間集合中。(d) 百分比 `([0-9]+(\.[0-9]+)?)\s*%`：數字的寫法必須在百分比集合中，或是 5.4 的設定值 70、90、2、20。(e) 分鐘 `([0-9]+(\.[0-9]+)?)\s*分鐘`：在分鐘集合中，或是 5.4 的 15、90。(f) 公里 `([0-9]+(\.[0-9]+)?)\s*(公里|km|KM|Km)`：在公里集合中，或是 5.4 的 1。(g) 公升 `([0-9]+(\.[0-9]+)?)\s*(公升|L)(?![A-Za-z])`：在公升集合中。沒有單位的數字（規則編號、序號）不抽取。比對是字串相等（`12` 與 `12.0` 不同） | 7.7「規則編號與 5.4 的設定值不算在內」；OQ-6 |
| R5-4 | **道路寫法的固定樣式**（取代 5.4「清單由 Tickets 補齊」）：P1 `國道\s*[0-9]+\s*號`；P2 `[台臺]\s*[0-9]+\s*[甲乙丙丁]?\s*線`；P3 `縣道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?`；P4 `市道\s*[0-9]+\s*[甲乙丙丁]?(\s*線)?`；P5 `鄉道(\s*[一-鿿]?\s*[0-9]+\s*線?)?`；P6 `[一-鿿][0-9]+\s*[甲乙丙丁]?\s*線`（鄉道的簡寫，例如「投71線」）。比對在遮蔽之後、數值抽取之前；每一個找到的寫法去掉空白、「臺」換成「台」之後，必須是某一個同樣正規化的 `road_names` 的子字串，否則找不到來源 | 7.7 第 2 步；5.4 |
| R5-5 | **結果。** 沒有任何找不到來源的片段時 PASS（`R5_TRACEABLE`），否則 FAIL（`R5_UNTRACEABLE`）；`untraceable` 依出現順序記錄片段的原文（只進 `rule5_log`，不顯示）。規則 5 的 RuleResult `evidence_ids` 是空清單 | 5.2；4.10 |
| R5-6 | 這是樣式比對：只能擋下上列寫法的數值與道路。不宣稱能找出說明中的所有錯誤（寫進模組說明） | H-3 |

## 5. BLOCKED 與未 ready 的部分

| ID | Work item | 依據 | 缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| **W-VAL-R3** | 規則 3 的 RuleResult 與 WeatherSegment：由預報與鄉鎮對應得到各路段的 `pop_class`、以 `judge_rule3` 判定、原因代碼與優先順序（含 `R3_AREA_UNMAPPED`）、`reason` 模板、`in_rule3_range` 寫入（C-8-1） | SB-3、SB-4；SB-5（C3）；OC-1 §5 | 氣象署的真實回應；鄉鎮界線 | **acceptor**（RB-3 授權碼、C3 的執行指示）；之後 **DA** |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-VAL v1，`docs/governance/records/decisions/derivation-spec-val.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。

**禁令。** 與 `derivation-spec-con.md` 第 6.0 節的禁令相同，差別只有可修改的範圍：本 Spec 的 Ticket 可以新增 `src/moto_copilot/validator/` 下該 Ticket 列出的檔案、修改 `validator/__init__.py`（DD-VAL-1）、新增 `src/moto_copilot/sources/` 下該 Ticket 列出的檔案；**不得修改** `validator/rule3.py`、`plan/`（SPEC-CON 的程式；需要時 route 至 DA）與禁令列出的其他路徑。不讀 `data/`、`.env`；不連網；不呼叫 LLM；不在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。

**FM-6。** 每張 Ticket 都**不觸及** FM-6 的 16 個檔與分析計畫檔；必須觸及時停止並 route（TI-FRZ-1）。

**共通的充分證據要求。** 同 `derivation-spec-con.md` 第 6.0 節的 E-1～E-7，另加：
- E-8：每一個回傳的 RuleResult 與 FuelPlan 在測試中通過 `plan.validate_rule_result`，或嵌在一個合成的 PlanResult 中通過 `plan.validate_plan_response`。
- E-9：AB-7 的匯入限制以 AST 測試證明（DD-VAL-2），並以子行程（`python -I -c "import moto_copilot.validator"`）確認 `sys.modules` 沒有 `anthropic`、`moto_copilot.planner` 或 HTTP 模組。

### 6.1 VAL-1 RuleResult、規則 1 與 4、計畫狀態與排序

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `validator/results.py`（RR-1）、`rules.py`（R1-1、R1-2、R4-1）、`status.py`（ST-1～ST-6）；修改 `validator/__init__.py`（DD-VAL-1） |
| AC | (1) 規則 1：5.2 的五種結果各至少一例；D8（暮光終未知、保守估計超過期限 → FAIL）；D16（來回行程：抵達折返點在期限內、回到出發點超過 → FAIL，以候選的終點 ETA 判定）；等於期限與等於暮光終是 PASS；暮光終未知而沒有原因分類是錯誤；`time_margin_s` 依 R1-2（含 1 秒以下的捨去）。(2) 規則 4：三種結果；沒有來源時不是 PASS；沒有來源而給了 `evidence_ids` 是錯誤。(3) RR-1：S4、S5 的檢查（UNKNOWN 有原因分類與完全相同的指引；PASS／FAIL 沒有）；不在 TB-2 的代碼、與代碼不符的原因分類是錯誤。(4) ST-1：D7（規則 3 UNKNOWN、另一條 FAIL → INFEASIBLE）；少一條或重複是錯誤。(5) ST-2：D1～D6；打亂順序得到同一個。(6) ST-3：S11；平手取最晚。(7) ST-4～ST-6 各至少兩例。(8) E-8、E-9 |
| 排除 | 規則 2、5（VAL-2、VAL-3）；規則 3 的判定（W-VAL-R3）；候選的產生（SPEC-PLN） |
| 依賴 | CON-2 |
| AB | AB-7、AB-10、AB-13 的部分 |
| 高風險類別 | **H-4**（規則 1、4 的三值判定、計畫狀態與候選排序：判定 3.4 第 1 項；規則 4 不預設 PASS：第 3 項） |
| FM-6 | 不觸及 |

### 6.2 VAL-2 油量工具與規則 2

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `sources/__init__.py`、`sources/fuel.py`（FU-1～FU-8）、`validator/rule2.py`（R2-1）；在 `validator/__init__.py` 增加匯出 |
| AC | (1) 合成的單向與來回路線目錄與 ETA（以 `pace.compute_eta` 在測試中產生，或手寫符合契約 4 的資料，worklog 寫明），FuelPlan 依 FU-1 只列出起點、計畫加油站、折返點、終點；`waypoint` 與沒有安排的加油站不在清單（S81 的 FuelPlan 部分）；S21：去程與回程都經過、兩個都安排加油的同一座站出現兩次、`checkpoint_id` 不同。(2) 油耗依 FU-3、FU-4 的算式，與手算值相同（容許 1e-9）。(3) 營業時段：完全在時段內 → OPEN 並加滿；`arrival_safe` 超出 1 秒 → CLOSED 不加；沒有資料 → UNKNOWN，之後全部 `null`（S9）；ETA 未知 → UNKNOWN。(4) 缺油箱或油耗 → 全部 `null`，規則 2 是 `R2_PROFILE_INCOMPLETE`；不預設滿油（出發油量 0% 時剩餘油量從 0 開始）。(5) R2-1 的每一種結果各一例，以及「低於保留油量而且另一站營業時間未知 → FAIL」「CLOSED 與 ETA 未知同時 → FAIL」「ETA 未知與缺 Profile 同時 → `R2_ETA_UNKNOWN`」。(6) 比較用未取位的值：剩餘油量 3.96 公升、保留 4.0 公升時是 FAIL（取位後同為 4.0）。(7) 起點的計畫加油站在出發油量低於保留油量時是 FAIL（第 4.5 節已知的行為）。(8) `refuel_checkpoint_ids` 含非加油站或其他路線的檢查點是錯誤。(9) E-8、E-9；`sources/fuel.py` 的匯入只有 DD-VAL-2 允許的模組 |
| 排除 | 加油站資料集與營業時間的解析（G-SRC）；加油安排的提出與重新規劃（SPEC-PLN） |
| 依賴 | VAL-1 |
| AB | AB-6、AB-7、AB-10、AB-13 的部分 |
| 高風險類別 | **H-4**（加油站與油量工具的缺漏處理、不預設滿油、規則 2 的判定：判定 3.4 第 1、3 項） |
| FM-6 | 不觸及 |

### 6.3 VAL-3 規則 5

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `validator/rule5.py`（R5-1～R5-6）；在 `validator/__init__.py` 增加匯出 |
| AC | (1) 以 CON-1 的 TX-EXPL 模板與 DF 格式組成的文字（合成候選與路線摘要）PASS。(2) 每一種 R5-3 的寫法各一個 PASS 與一個 FAIL 案例：時間差 1 分鐘、分鐘差 1、百分比 `73` 對 `73.0`、公里 `12.3` 對 `12`、公升；小時、日期、「三點半」、「十五分鐘」一律 FAIL；「200 公尺」「30 天」「70%」PASS，「150 公尺」FAIL。(3) 「規則 1」「第 2 站」等沒有單位的數字不影響結果。(4) R5-4：`road_names = ["台9線"]` 時「台 9 線」「臺9線」PASS，「台7甲線」「國道 3 號」「投71線」「縣道 118」FAIL；`road_names` 遮蔽後道路名稱中的數字不被當成數值；名稱為「台9線加油站」的檢查點在 `mask_names` 中時，它的名稱不被當成道路寫法。(5) S20 的道路部分：顯示的文字中所有道路寫法都在 `road_names` 中。(6) 全形數字（「１０：１５」）先正規化再比對。(7) Rule5Attempt 的欄位依 4.10；`untraceable_values` 依出現順序。(8) E-8、E-9 |
| 排除 | 固定模板的組成與附加順序（SPEC-PLN AS-3、AS-4）；5.5 的固定句子（不由規則 5 檢查，S20 的數值部分屬 SPEC-PLN） |
| 依賴 | VAL-1 |
| AB | AB-7、AB-10（NFR1）、AB-13 的部分 |
| 高風險類別 | **H-4**（規則 5 的檢查與 Planner 輸出能否顯示：判定 3.4 第 2 項） |
| FM-6 | 不觸及 |

建議的執行順序：VAL-1 → VAL-2 → VAL-3（VAL-2 與 VAL-3 互不依賴）。

## 7. 分配到的 acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-6 | 依出發油量逐段檢查油量的計算與規則 2（不含加油站資料的取得，G-SRC；不含加油安排的提出，SPEC-PLN） |
| AB-7 | 規則 1、2、4、5 的判定與原因代碼；計畫狀態；候選排序；代表性失敗候選；評估完整性的紀錄；`validator` 的匯入限制測試。規則 3 的原因代碼與判定不在本分配（W-VAL-R3） |
| AB-10 | NFR1：規則 5 的可追溯檢查；NFR4：缺 Profile、缺營業時間、ETA 未知時是 UNKNOWN，不補值 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SVAL-AC1 | VAL-1～VAL-3 依 orch-default §7 結案 | audit records 與 worklogs |
| SVAL-AC2 | 一致性：所有 RuleResult 由 RR-1 建立、通過 CON-2；ST 的結果與 CON-2 的 V-11、V-12 一致（以同一組合成候選在兩邊檢查） | 測試 |
| SVAL-AC3 | Fail closed：沒有任何路徑把缺漏、失敗或未知判為 PASS；油量不預設滿油；規則 4 沒有來源時不是 PASS | 測試與程式閱讀 |
| SVAL-AC4 | 匯入限制與範圍：E-9；第 6.0 節不得修改的路徑沒有變更；FM-6 不受影響；既有測試全數通過 | AST、diff、pytest |
| SVAL-AC5 | 用語：E-7 | diff |

### 8.2 已知不在本 Spec 涵蓋內

規則 3 的判定（W-VAL-R3）；暮光終、加油站、路況的取得（G-SRC）；候選迴圈、重新規劃與結果組裝（SPEC-PLN）；真實資料上的表現。

### 8.3 Implementation readiness

**Implementation-ready（Issue 建立後）。** 三張 Ticket 只需要合成資料；判定順序、模板、油量的算法與取位、規則 5 的抽取與道路寫法都已寫定。

## 9. 需要 acceptor 或其他 authority 的事項

| # | 事項 | Authority |
| --- | --- | --- |
| A-1 | 建立 VAL-1～VAL-3 的 Issues | OC-1 §4.1、D-3 |
| A-2 | R2-1 的 UNKNOWN 順序、FU-7 的「不比較起點」、R5-2 擴及檢查點名稱的遮蔽、R5-4 的道路寫法清單、第 4.5 節「起點的加油站」的已知行為 | acceptor（只供知悉） |
| A-3 | W-VAL-R3 的前提 | **acceptor**（RB-3、C3） |

## 10. 是否改變 accepted 語義；escalation

**否。** 規則的條件、狀態、排序與代表候選照 DESIGN 與 SPEC-001；本 Spec 只寫定順序、模板、格式與清單。R5-2 擴大遮蔽只涵蓋工具輸出的名稱，數值的檢查不放寬。**Escalation：沒有**（各項選擇的後果可由既有裁決與 fail-closed 原則裁決；本 DA 對 G-VAL 沒有被爭議的先前決定）。

## 11. 受影響的 work items 與 evidence

- SPEC-PLN 呼叫本 Spec 的全部函式；規則 3 的結果由 SPEC-PLN 注入，W-VAL-R3 之後以同一介面接上。
- G-SRC：營業時段以 FU-6 的形狀提供；暮光終與路況以 SPEC-PLN TL-\* 的形狀提供。
- G-E2：Oracle 不得匯入本 Spec 的模組（DESIGN §9.2）。
- `validator/rule3.py` 與 `tests/test_rule3.py` 不修改。

## 12. 執行紀錄

見 `derivation-spec-pln.md` 第 12 節。

Decision: SPEC-VAL v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義；VAL-1～VAL-3 implementation-ready（Issue 建立後）；油量工具放在 `sources/fuel.py`，只做計算；規則 3 的判定 BLOCKED（W-VAL-R3，SB-3／SB-4，acceptor）；不觸及 FM-6；沒有 escalation。

## 13. Clarifications（2026-11-21）

以下是 SPEC-VAL v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 Issue #30 R1 audit 的 routing signal QDA-30-01 寫定；完整的裁決與 R-30-PLN3-1、R-30-PLN4-1、R-30-PLN6-1 在 `docs/governance/records/decisions/decision-20261121-issue30-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-VAL-1 | ST-2、ST-3（§4.4 末句「比較前先解析為 `datetime`」）；VAL-1；PLN-3、PLN-4、PLN-6 | **出發時間依時刻比較。** 「先解析為 `datetime`」指依時刻比較，不是公開型別的要求：任何能精確表示 SC-1 允許的全部小數位數、順序等於時刻順序、相同時刻相等的表示都合乎契約；不得截斷小數，也不得因為小數位數多而拒絕合法的 SC-1 時間（與 SPEC-CON V-12 及 #29 R1-29-01 一致）。`rank_key` 的回傳值只供比較：呼叫者只能比較兩個 `rank_key` 或使用 `recommend`、`representative_failure`，不得依賴其元素的內部形狀，也不得把它當成出發時間使用 |

**Clarifications（2026-11-21，續）。** 由 Design Authority 依 Issue #32 R1 audit 的 routing signals QDA-32-01～05 寫定（治理 §5.3 第 2 類，不改變 accepted 語義，方向一律 fail closed）；完整的內容、順序、依據與 R-32-1～R-32-7、R-32-PLN5-1、R-32-PLN6-1、R-32-KB-1、R-32-SRC-1、R-32-DOC-1 在 `docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 3、4 節，本表只是摘要；與 R5-1～R5-6 衝突時以該 record 為準。上文沒有改動。

| ID | 對象 | Clarification（摘要） |
| --- | --- | --- |
| CL-VAL-2 | R5-2、R5-4、R5-3；VAL-3 | 遮蔽或替換後，緊接單位詞的 U+FFFC 是找不到來源的片段 |
| CL-VAL-3 | R5-5 | 片段記錄 NFKC 之後的文字中比對到的那一段；不保留 NFKC 之前的對應 |
| CL-VAL-4 | R5-4 | 道路比對改為有邊界的子字串（前後不得是數字或「甲乙丙丁」）；縣道、市道、鄉道結尾的「線」可省略 |
| CL-VAL-5 | R5-2、R5-3、R5-6 | 格式字元、私用與未指派字元、原文中的 U+FFFC、其他文字系統的數字直接 FAIL；數值片段含正負號、千分位與小數；單位的寫法列舉；剩下的每一個 ASCII 數字都要有來源，例外只有「規則」後的 1～5 與 `0.20` |
| CL-VAL-6 | R5-2 | 遮蔽名稱要有資格（至少 2 字、去掉數字、空白、標點與單位詞後仍有字母）；不合格的名稱不使用 |

**Clarifications（2026-11-21，續二）。** 由 Design Authority 依 Issue #32 的 BLOCKED-32-1、C-11、C-14 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整內容與 R-32-8～R-32-13、R-32-PLN6-2、R-32-PLN6-3 在 `decision-20261121-issue32-qda.md` 第 8 節。上文沒有改動。

| ID | 對象 | Clarification（摘要） |
| --- | --- | --- |
| CL-VAL-7 | R5-1、R5-2；VAL-3 | 規則 5 自動遮蔽候選 `fuel_plan.checkpoints[].checkpoint_id` 與路線摘要的 `route_id`、`snapshot_id`、`turnaround_checkpoint_id`（非 `null` 時），不經 CL-VAL-6；其他識別碼不遮蔽 |
| CL-VAL-8 | CL-VAL-6、R5-2 | CL-VAL-6 只適用於 `mask_names`；`road_names` 的非空名稱一律遮蔽 |
| CL-VAL-9 | CL-VAL-5 (iii) | 數值片段的開頭不得緊接在 ASCII 數字之後，也不得緊接在「前面是 ASCII 數字的 `.` 或 `,`」之後（「，12 公里」是片段；「1,200」「1.30」仍是完整的片段） |

**Clarifications（2026-11-21，續三）。** 由 Design Authority 以 escalated mapping（E-DA/D2）依 Issue #32 R2 audit 的 routing signals QDA-R2-32-01、QDA-R2-32-02（含 C-16）與 R2-32-01 的片段格式寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。完整的內容、論證、限制、R-32-14～R-32-27 與其測試表、R-32-PLN5-2、R-32-PLN6-4、R-32-PLN6-5、R-32-KB-2、R-32-SRC-2、R-32-RTE-1、R-32-DOC-2、R-32-SIA-1 在 `docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 10 節，本表只是摘要，以該節全文為準。上文沒有改動；**與 R5-2、CL-VAL-2、CL-VAL-5 (iv)、CL-VAL-6、CL-VAL-7、CL-VAL-8 及「固定模板一律 PASS」的敘述衝突時，以本表與該節為準**（取代關係見該節 10.8）。

| ID | 對象（取代／補充） | Clarification（摘要） |
| --- | --- | --- |
| CL-VAL-10 | 取代 CL-VAL-2 的單位詞清單與 CL-VAL-5 (iv) 的列舉；CL-VAL-6 的單位詞 | **單位表只有一份**：公里（`公里`、`千米`、`km`）、公升（`公升`、`升`、`L`、`l`、`liter(s)`、`litre(s)`）、分鐘（`分鐘`、`分`、`min`、`mins`、`minute(s)`）、`%`、公尺（`公尺`、`米`、`m`、`meter(s)`、`metre(s)`）、小時（`小時`、`個小時`、`hr`、`hrs`、`hour(s)`、`h`）、秒、天、點；R5-3、CL-VAL-2、CL-VAL-6 都由它產生。CL-VAL-2 的規則本身維持 |
| CL-VAL-11 | 取代 CL-VAL-8；擴充 CL-VAL-6；R5-2 | **可以用來遮蔽的名稱**（NFKC、去前後空白之後）：U1 非空；U2 不含 CL-VAL-5 (i)(ii) 的字元；U3 不含「。」；U4 R5-3 (a)～(g) 的樣式在名稱中沒有比對結果（不像數值）。`road_names` 可用就使用（不經 CL-VAL-6）；CL-VAL-7 的識別碼照舊；`mask_names` 還要符合 CL-VAL-6，而且不以 ASCII 數字開頭或結尾。不使用的名稱不是錯誤 |
| CL-VAL-12 | 取代 R5-2 的「由長到短、逐字出現的地方」與 CL-VAL-7、CL-VAL-8 的「逐字遮蔽」；C-16 | **可以遮蔽的出現處，聯集遮蔽**：在 CL-VAL-5 (i)(ii) 之後的同一份文字上，名稱的出現處只有在 (b1) 兩端合乎邊界（不含字母的名稱：左是文字開頭、`:` `、` `。`，右是文字結尾、`、` `。`；含字母的名稱與識別碼：數字端點的外側要是分隔符號、括號、引號或文字的開頭／結尾，ASCII 英文字母端點的外側不得緊接 ASCII 英文字母或數字）而且 (b2) 不切開受保護的片段（P1～P6、R5-3 的樣式、`規則\s*[1-5]`、數字串 `[0-9]+([.,:][0-9]+)*` 的比對結果）時才遮蔽；所有可以遮蔽的出現處一起遮蔽，順序與長度沒有語義 |
| CL-VAL-13 | 取代 `decision-20261121-issue32-qda.md` 第 3 節末段的順序 | NFKC → CL-VAL-5 (i)(ii) → 遮蔽（CL-VAL-11、CL-VAL-12）→ R5-4（CL-VAL-4）→ CL-VAL-2（CL-VAL-10）→ R5-3 (a)～(g) → CL-VAL-5 (v) |
| CL-VAL-14 | 補充 CL-VAL-3、CL-VAL-5 (ii)（R2-32-01） | 其他文字系統數字的片段：每一段一個片段，記為各字元的碼位，以一個 ASCII 空白相接（`U+0669 U+0669 U+0669`） |
| CL-VAL-15 | R-32-11；VAL-3；PLN-6 | 公開的判斷式：`is_road_name_usable(name)`（CL-VAL-11 的「可用」）與 `is_mask_eligible(name)`（CL-VAL-11 對 `mask_names` 的全部條件）；不是 `str` 是固定訊息的 `TypeError` |

**不變條件（第 10.4 節）。** INV-V：R5-3 樣式的比對結果不被遮到，帶單位的數字、時間、日期一定經過比對；INV-R：道路寫法不被名稱切開；INV-D：被遮蔽的數字都在名稱或識別碼合乎邊界的逐字出現處之內；INV-J：以「。」結尾的文字與後面的文字各自檢查的結果相接就是合起來檢查的結果；INV-T：依 SPEC-PLN CL-PLN-4 組成的固定模板一律 PASS（取代 VAL-3 AC(1) 之外各處「固定模板一律 PASS」的敘述；不能安全顯示的名稱在模板中不顯示）。限制 L1～L7 見該節，R5-6 的說明依其改寫。VAL-3 的 AC(1)～(8) 文字不變；AC(4) 的「道路名稱中的數字不被當成數值」適用於可用的名稱。

**Clarifications（2026-11-21，續四）。** 由 Design Authority 依 Issue #32 Alternate Review（`audit/issue-32-c1-alt.md`，`VERDICT: CLOSURE`）的 routing signal QDA-ALT-32-01 與 C-18 寫定；完整內容在 `decision-20261121-issue32-qda.md` 第 11 節。**沒有新增或修改任何規則**（CL-VAL-1～15 不變），不改變 accepted 語義；上文沒有改動。

| ID | 對象 | 內容（摘要） |
| --- | --- | --- |
| L8 | CL-VAL-11 U4；R5-6 的限制 | U4 的內容就是「R5-3 的樣式在名稱中沒有比對結果」。名稱由 R5-3 不認得的數字寫法構成時（CL-VAL-9 排除的 `1,5 公里`、`1.2.3 公里`；不是時間的 `123:45`）是可用的名稱，寫成有分隔的項目時 PASS。在契約內，不收緊 |
| L9 | CL-VAL-7、CL-VAL-12 (b1)；R5-6 的限制 | 規則 5 不核對看起來像識別碼的字串是不是結構中的識別碼，只檢查其中的數字；完整的 `route_id` 之後接 `-` 與其他字元時，剩下的數字是可追溯的值或 7.7 的例外就 PASS。在契約內，不收緊 |
| TI-VAL-U4 | tracked item（owner：Design Authority；現在不執行） | U4′：可用的名稱中沒有「一個 ASCII 數字，後面（可隔空白）緊接 CL-VAL-10 的單位寫法」。Trigger：真實引擎的道路名稱中有 U4′ 會排除而 U4 不排除的名稱（R-32-RTE-2）、之後有 Ticket 修改 `rule5.py` 的步驟 3，或 acceptor 要求；成立時由 DA 在本 Spec 內 derive 修訂 Ticket。詞彙表與加油站的名稱先在來源端依 U4′ 擋下（R-32-KB-3、R-32-SRC-3） |
| 表 C | `decision-20261121-issue32-qda.md` 第 10.5 節 | 片段清單為準（含 `17`）；「片段中沒有數字 7」更正為「除了 `17` 之外沒有含 7 的片段，C3 的探測文字都不含 `17`」 |
