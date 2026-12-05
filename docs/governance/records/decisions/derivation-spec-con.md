# Derivation record — SPEC-CON：Plan Schema v0.2 的固定表、固定文字、顯示格式與機器可檢查的 Schema（G-CON 的前置部分）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-con`（v1，2026-11-20） |
| Spec | **SPEC-CON v1**＝第 2 節引用的既有段落（commit `cc29dec` 的內容；`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/ui`、`docs/requirement` 自 `873e37a` 起沒有變更）＋第 4 節的 DA 決定（SB-10 的逐項審查 RV-\*、表 TB-\*、文字 TX-\*、顯示格式 DF-\*、Schema SC-\*、交叉檢查 V-\*）＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261120-oc1-run4.md`（第 5 節 frontier 第 1 列「G-PLN derivation（以及可 derive 的前置部分）」） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 同一次 derivation 的其他紀錄 | `derivation-spec-val.md`（SPEC-VAL v1，依賴本 Spec）；`derivation-spec-pln.md`（SPEC-PLN v1，依賴本 Spec 與 SPEC-VAL）。**跨 Spec 的 boundary determination、BLOCKED 清單、tracked items 的歸屬、需要 acceptor 的事項與 implementation-readiness 結論寫在 `derivation-spec-pln.md` 第 3、5、9 節**；本 record 只寫 SPEC-CON 自己的部分 |
| Lane | Formal（Spec＋Tickets＋Orchestrator）：建立 `validator`、`planner`、`app/`、E2 都將依賴的 Plan Schema 基線（治理 §3.6-B），兩張 Ticket 有依賴（§3.6-C） |
| Tickets | CON-1、CON-2（第 6 節）。GitHub Issues 尚未建立；依 OC-1 §4.1、D-3 建立，內文依第 6.0 節。Issue 建立前不得啟動 |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；CON-1、CON-2 只需合成資料，**implementation-ready（Issue 建立後）**。WeatherSegment 的預報時段欄位、`R3_AREA_UNMAPPED`、`EV-AREA` 屬 SB-3／SB-4，**BLOCKED**（W-CON-WX，不是 Ticket）。不修改 `src/moto_copilot/contracts/` 或任何 FM-6 範圍的檔案。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 2 項：「完成這些模組所需的 Spec 修訂與 Spec Blockers 的解決」；既有 SPEC-001 是輸入，由 DA 引用或修訂。
- OC-1 §2.1 第 1 項：`validator`、`planner`、`app/` 是 Must 模組，它們輸出與讀取的結構是 SPEC-001 的 Plan Schema。
- OC-1 §3.1：AB-2、AB-6、AB-7、AB-10、AB-13 的部分（第 7 節）。
- OC-1 §4.1：DA derive 目前沒有票的工作的 Spec 與 Tickets。
- OC-1 §5：SB-10 涵蓋的部分在逐項審查定案前不得納入 Tickets；SB-3、SB-4 的部分在 C3 之前不得納入。
- first-run derivation BD-2（SB-10 的剩餘範圍由 DA 逐項審查）與 §6 G-CON 列；`decision-20261118-spec-r1-phase-acceptance.md` §10.2 G07（SB-10 的 SD-2、SD-3、SD-4、SD-10、SD-11、SD-19 與 OQ-6 屬 DA，可以開始逐項審查）。
- run record 第 1 節：不新增 API 支出；不修改 FM-6 的 16 個檔；不讀 `data/`。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| `docs/spec/SPEC-001-plan-schema.md` | §2 全部；§3 物件總覽；§4.1～§4.13 全部欄位表與其下的規則（4.1 的 BreakRequest 不在 PlanResult，屬 SPEC-PLN）；§5.1、§5.2（`R3_AREA_UNMAPPED` 除外）、§5.3；§5.5 全部文字（「預報時段的說明」只收為常數，見 TX）；§6 全部；§7.1、§7.2、§7.3、§7.5、§7.6 中與欄位一致性有關的規則；§8；§9 的 S1～S10、S16（Schema 與交叉檢查的部分）；§10 SD 表；§11.2 OQ 表 |
| `docs/cr/CR-01-appendix/ui0_decision_table.md` | U-1～U-22 的確認文字（照原文；第 4.3 節） |
| `DESIGN.md` §2.2、§4.2、§6.1 | NFR1～NFR5；規則 1–5 與計畫狀態；`ETA_safe` 不是分位數 |
| 既有程式（引用，不修改） | `src/moto_copilot/contracts/schemas.py` 的 `ROUTE_ID_PATTERN`、`CHECKPOINT_ID_PATTERN`、`SNAPSHOT_ID_PATTERN`、`CATEGORIES`、`ROUTE_SOURCES`、`TRIP_TYPES`（只匯入常數） |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：WeatherSegment 的欄位（W-CON-WX）；規則的實際判定（SPEC-VAL）；結果的組裝（SPEC-PLN）；RouteSnapshot（4.14，SPEC-R1 已實作）；資料契約 1–4（`contracts/`，不修改）；E2 的 A1／A2 結果（`status_origin = llm_declared`，G-E2）；介面上的顯示（G-APP）；`DESIGN.md`、`docs/spec/` 的文字同步（G-DOC）。

## 3. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. **範圍。** Plan Schema 是 `planner`、`validator`、`app/` 的輸出結構，OC-1 §2.1 第 2 項明列「Spec 修訂與 Spec Blockers 的解決」；本 Spec 不新增 Must，不引入 Should，不恢復 Scope Reduction。
2. **SB-10 的逐項審查**（第 4.1 節）。依 first-run BD-2 與 Bindings 第 2.6 節（Spec review 不保留給 acceptor），DA 逐項審查本 Spec 用到的 SD 與 OQ。採用的內容都與 acceptor 的裁決一致，沒有一項改變裁決；採用後這些項目就本 Spec 而言已定案，**SB-10 整體沒有關閉**（其餘 Spec 用到的項目仍待各自審查）。
3. **SB-3、SB-4。** WeatherSegment 的 `forecast_period_start`、`forecast_period_end`、`forecast_resolution_h`、`pop_pct` 的時段規則、`R3_AREA_UNMAPPED`、`EV-AREA` 都屬 SB-3／SB-4（SD-32）。本 Spec 不定義它們：`candidates[].weather` 在 v1 只接受空清單（SC-3），`R3_AREA_UNMAPPED` 不在原因代碼表內（TB-2）。這是 fail closed 的暫時形態，不是對 SB-3／SB-4 的決定（W-CON-WX，`derivation-spec-pln.md` 第 5 節）。
4. **OQ-8 與 FM-6。** OQ-8 的暫定做法是「不修改凍結的 `contracts/`」；E1 已凍結（FM-20261120-01），`contracts/` 的四個檔在 FM-6 範圍內。本 Spec 的程式放在新的 package `src/moto_copilot/plan/`，不在 FM-6 範圍內（`code_fingerprint_paths` 只走 `ingest/`、`pace/`、`experiments/e1_lite/` 三個目錄與 `contracts/` 的四個指名檔）。
5. **用語。** 本 Spec 寫定的文字都受 root `CLAUDE.md` 的用語規則約束（第 6.0 節 E-7）。

## 4. DA 決定（SPEC-CON 的一部分）

「裁決」指 acceptor 已裁決的內容，原樣寫入；其餘是 DA 依治理 §3.6-A、§5.3 第 2 類寫定的操作定義。沒有一項需要 acceptor 確認才生效；第 9 節 A-2 只供知悉。

### 4.1 SB-10 的逐項審查（RV-\*）

| SD／OQ | 審查結果 | 說明 |
| --- | --- | --- |
| SD-1 五種 `source_type` | 採用 | G3 N6 的直接結果 |
| SD-2 `evidence_ids` 是清單 | 採用 | |
| SD-3 `reason_code` | 已裁決（P-9） | |
| SD-4 規則 2 兩則指引 | 採用 | |
| SD-5 `result_kind`、ClarificationRequest | 採用 | 含 SD-16、SD-17 的兩個新值 |
| SD-6 保留每一輪的候選 | 採用 | Q14 |
| SD-7 `time_limit` | 採用；`time_limit_basis` 依 P-9 延後（不輸出） | |
| SD-8 Evidence 的 `built_at`、`version` | 採用 | |
| SD-9 `overrun_s` | 依 P-9 延後（不輸出） | |
| SD-10 `R*_ETA_UNKNOWN` 與共用指引 | 採用 | |
| SD-11 FAIL 優先於 UNKNOWN | 採用 | 判定在 SPEC-VAL |
| SD-12 休息的 `origin` 沒有 `form` | 採用 | |
| SD-13 `free_text` | 採用 | |
| SD-14 RouteRequest、PlaceRef | 採用結構；`ref_id` 的內容屬 G-KB／G-RREQ | SC-2 |
| SD-15 RouteSummary | 採用 | `ridden_share_pct` 的型別見 SC-4 |
| SD-16、SD-17、SD-18、SD-19、SD-21、SD-22、SD-23 | 採用 | |
| SD-20 `change_summary` | 採用；模板由 TX-CHG 寫定 | 原文沒有模板 |
| SD-24 5.5 文字與 7.7 兩步檢查 | 5.5：U-1～U-22 確認的照原文；其餘標為「提案」的文字由本 DA 採用（第 4.3 節）；7.7 的道路寫法清單由 SPEC-VAL 寫定 | |
| SD-25～SD-30、SD-33～SD-43 | 已定案（SB-1、SB-2、SB-7、SB-8、SB-9 CLOSED），原樣使用 | |
| SD-31 行程描述的輸入保護 | 屬 SPEC-PLN（SB-6，`derivation-spec-pln.md` 第 4.2 節） | |
| SD-32 鄉鎮與預報時段 | **不採用、不定義**：SB-3／SB-4（W-CON-WX） | |
| OQ-2 油耗單位 | 採用：公升／100 公里，`consumption_l_per_100km` | |
| OQ-3 加油時間 | 採用：一筆 `purpose = refuel` 的 `breaks`，長度是 Rider Profile 的 `refuel_duration_min`（必填，沒有程式預設值；SPEC-PLN PD-PRO） | |
| OQ-4 顯示文字與顏色 | 採用；顯示屬 G-APP | |
| OQ-5 加油站資料 | 採用：`snapshot` | |
| OQ-6 規則 5 的顯示格式 | 採用並寫定（DF-1～DF-7） | |
| OQ-7 Citation | 採用：`doc_id`、`title`、`locator` | |
| OQ-8 Schema 的位置 | 寫定：`src/moto_copilot/plan/`（第 3 節第 4 點） | |
| OQ-13 行程型態選填 | 採用（U-8 已確認） | |
| OQ-14 詞彙表不列為證據 | 採用 | |
| OQ-15 5.5 的文字 | 同 SD-24 | |

### 4.2 模組與共通限制

| ID | 決定 |
| --- | --- |
| DD-CON-1 | **位置。** 新增 package `src/moto_copilot/plan/`：`tables.py`、`texts.py`、`display.py`（CON-1）；`schema.py`、`validate.py`（CON-2）；`__init__.py` 匯出公開名稱。`plan` 只可以匯入標準函式庫、`jsonschema` 與 `moto_copilot.contracts.schemas` 的常數；**不匯入** `planner`、`validator`、`sources`、`routing`、`routes`、`pace`、`ingest`、`experiments`、`anthropic` 或任何 HTTP client |
| DD-CON-2 | **只在記憶體中。** 不開檔、不寫檔、不連網、不寫 log。錯誤訊息與 `validate_*` 回傳的違反訊息只寫欄位路徑與規則名稱，**不回顯值**（與 `contracts/validate.py` 相同） |
| DD-CON-3 | **不修改契約。** `contracts/` 的任何檔不修改；`CONTRACT_VERSION` 不變；`plan_schema_version` 維持 `"0.2"` |

### 4.3 固定表（TB-\*，CON-1 的 `tables.py`）

| ID | 內容 |
| --- | --- |
| TB-1 | `REASON_CLASSES`：5.1 的五個值與顯示文字，逐字 |
| TB-2 | `REASON_CODES`：5.2 的每一列 → (`rule_id`, `result`, 允許的 `reason_class` 集合；PASS／FAIL 為空集合)。`R1_DUSK_UNAVAILABLE` 允許 `SOURCE_ERROR` 與 `NO_SOURCE`。**`R3_AREA_UNMAPPED` 不在表內**（草案，SB-3）；以它建立 RuleResult 是錯誤 |
| TB-3 | `guidance(rule_id, reason_class) -> str`：5.3 依 (規則, 原因分類) 查表，文字逐字；查不到是錯誤。`MANUAL_CHECK_SUFFIX = "自行確認不會把這條規則改為 PASS。"` 由介面附加，不寫進 `manual_check_guidance` |
| TB-4 | `SOURCE_TYPES`：第 6 節五種型別與各自唯一必填的時間欄位（`live_api`→`fetched_at`、`snapshot`→`snapshot_at`、`local_derived`→`built_at`、`simulated`→無、`local_config`→無且 `version` 必填） |
| TB-5 | `EVIDENCE_IDS`：`EV-ETA`、`EV-ROUTE`、`EV-PROFILE`、`EV-DUSK`、`EV-FORECAST`、`EV-STATION`、`EV-ROAD`（第 6 節的建議表；`EV-AREA` 屬 W-CON-WX，不列入）。`evidence_id` 的樣式 `^EV-[A-Z0-9-]+$` |
| TB-6 | `DEADLINE_LABELS`：`round_trip` → 「最晚回到出發點時間」，`one_way` → 「最晚抵達終點時間」（DESIGN §4.2）；`TRIP_TYPE_LABELS`：「單向」「來回」；`CATEGORY_NAMES`：C1「低曲率（直路與緩彎）」、C2「中曲率（一般彎道）」、C3「高曲率（連續彎道）」（U-5）；`CHECKPOINT_KIND_LABELS`：`start`「起點」、`end`「終點」、`turnaround`「折返點」、`fuel_station`「加油站」、`waypoint`「途經點」 |
| TB-7 | `PLAN_SCHEMA_VERSION = "0.2"`；`CANDIDATE_STEP_MIN = 15`；`MAX_REPLANS = 2`（5.4） |

### 4.4 固定文字（TX-\*，CON-1 的 `texts.py`）

每一則都是模組常數（含 `{…}` 時以 `str.format` 的具名欄位填值）。

**(a) 5.5 的文字，逐字取自 SPEC-001 5.5**：路權提醒兩則、去回里程差、涵蓋比例三則、抵達時間的說明、預設的餘裕係數、去程的高降雨機率提醒、評估失敗、休息策略的顯示兩則、行程描述的輸入保護（U-2）、預報時段的說明（U-20；只收為常數，v1 不使用，W-CON-WX）、路線錯誤六個代碼七則的 `message` 與 `actions`、騎士明確要求的休息五則（U-10、U-11、U-12 照原文；「行程型態也在同一輪追問時」的方向模板是提案，本 DA 採用）。

**(b) 本 DA 新增的文字**（理由：SPEC-001 要求「由主程式依固定模板組成」或「不由 LLM 產生」，但沒有寫出文字；不含任何數值宣稱、驗證狀態或比較）：

| ID | 用途 | 文字 |
| --- | --- | --- |
| TX-Q-START | 追問 `start_point` | 行程描述沒有寫起點。請選擇這趟的起點。 |
| TX-Q-ENTRY | 追問 `entry_side` | 要從「{road_name}」的哪一端進入？請選擇進入的位置。 |
| TX-Q-TRIP | 追問 `trip_type`；選項 TX-OPT-ONE「單向」、TX-OPT-ROUND「來回」 | 這趟是單向還是來回？ |
| TX-Q-BDUR | 追問 `break_duration`（休息需求沒有長度） | 行程描述中的這段休息沒有寫要休息多久：「{source_text}」。請輸入休息的分鐘數。 |
| TX-Q-DDUR | 追問 `break_duration`（Rider Profile 缺預設休息的長度） | Rider Profile 沒有預設休息的長度。這次規劃的預設休息每次要休息幾分鐘？請輸入分鐘數。 |
| TX-Q-DINT | 追問 `other`（Rider Profile 缺預設休息的間隔） | Rider Profile 沒有預設休息的間隔。這次規劃中，連續騎乘多少分鐘要休息一次？請輸入分鐘數。 |
| TX-Q-DIR-PLACE | 追問 `other`：地點也待回答時的方向題（SPEC-PLN CQ-5） | （選擇途經點而且是來回行程時才需要回答）行程描述中的這段休息，如果排在途經點，那個地點在去程與回程都會經過：「{source_text}」。請選擇要排在去程或回程，或選擇不安排這段休息。 |
| TX-BREAK-ENDPOINT | 表單層級：休息對到路線起點或終點（TI-RTE-PLN-2） | 行程描述中的這段休息對到路線的起點或終點，系統沒有辦法在那裡安排休息：「{source_text}」。系統沒有產生計畫。請改在其他途經點休息，或刪除這段休息後重新規劃。 |
| TX-REFUEL-UNSUPPORTED | 表單層級：行程描述指定了加油地點（SPEC-PLN UN-7） | 目前還不支援在行程描述中指定加油的地點：「{source_text}」。系統沒有產生計畫。請刪除這段描述後重新規劃；加油安排會依油量檢查的結果提出。 |
| TX-PLANNER-UNAVAILABLE | Planner 無法處理行程描述（SPEC-PLN LM-8） | 系統目前無法處理這段行程描述，這次沒有產生計畫。請稍後再試。 |
| TX-CONFLICT | ConflictNotice 的 `message`（`field` ≠ `target_gpx_ref`）；`{field_label}`：行程型態、日期、最早可出發時間、期限、出發油量 | 行程描述中的「{free_text_value}」和表單的{field_label}不同，系統採用表單的值。 |
| TX-CONFLICT-GPX | ConflictNotice 的 `message`（`field = target_gpx_ref`） | 行程描述中的「{free_text_value}」描述了路線；這次使用目標路線 GPX 的路線，不使用行程描述中的路線。 |
| TX-EVAL-FAIL | `evaluation.failure`；`{step}` 是 TX-STEP-\* 之一 | 評估在{step}失敗或中止。 |
| TX-STEP-\* | `{step}` 的值 | 「路線目錄的準備」「配速資料涵蓋比例的計算」「出發時間 {time} 的抵達時間估計」「出發時間 {time} 的油量計算」「出發時間 {time} 的規則判定」 |
| TX-CHG-\* | `change_summary` 的片段，依 `changes` 的順序相接，沒有分隔字元；`{name}` 是 TX-CPLABEL | `add_refuel`「在{name}加油。」`remove_refuel`「取消在{name}的加油。」`add_break`「在{name}休息 {to_min} 分鐘。」`remove_break`「取消在{name}的休息。」`change_break_duration`「{name}的休息由 {from_min} 分鐘改為 {to_min} 分鐘。」 |
| TX-CPLABEL | 檢查點的顯示名稱 | 檢查點的 `name` 不是 `null` 時用它；否則用 TB-6 的種類名稱，`fuel_station` 另加「（{checkpoint_id}）」 |
| TX-INF-SUMMARY | `infeasibility_report.summary`：第一句，加上每一條 `fail_counts` 大於 0 的規則一句 TX-INF-RULE | 最後一輪評估的 {n} 個出發時間都不可行。 |
| TX-INF-RULE | 同上 | 規則 {rule_id} 不通過的有 {count} 個。 |
| TX-ALT-R1～R4 | `alternatives[].text`：代表性失敗候選 FAIL 的每一條規則一則，依規則編號 | R1「提早最早可出發時間，或延後期限後重新規劃。」R2「提高出發油量後重新規劃，或改走沿線有加油站的路線。」R3「改天出發，或改走回程沒有高降雨機率提醒的路線後重新規劃。」R4「改走沒有封閉或管制事件的路線後重新規劃。」 |
| TX-EXPL-\* | 固定模板的說明（`explanation.text`），由 SPEC-PLN AS-3 依序組成 | S1「計畫狀態：{plan_status}。」S2a「建議出發時間 {departure}，典型抵達 {eta_typ}，保守抵達 {eta_safe}；時間限制 {time_limit}，餘裕 {margin} 分鐘。」S2b（終點的 ETA 是 `null`）「建議出發時間 {departure}；無法估計抵達時間。」S3「路線約 {distance_km} 公里。」S3r（有道路名稱）「路線約 {distance_km} 公里，主要道路：{roads}。」S4「加油安排：在{names}加滿。」S5「需要自行確認：{rules}。」（`{rules}` 是「規則 {n}」以「、」相接） |
| TX-REASON-\* | 規則 1、2、4、5 的 `reason`，見 `derivation-spec-val.md` 第 4.3 節（文字在本模組，數值由 SPEC-VAL 填入） | — |

### 4.5 顯示格式（DF-\*，CON-1 的 `display.py`；OQ-6）

| ID | 函式 | 規則 |
| --- | --- | --- |
| DF-1 | `fmt_time(value)` | 輸入是有時區的 `datetime` 或符合 SC-1 的字串；換成 `+08:00` 後取「HH:MM」（24 小時制，兩位數，**秒以下捨去**）。沒有時區是錯誤 |
| DF-2 | `fmt_minutes(seconds)` | `seconds` 是 ≥ 0 的數；結果是 ⌊seconds ÷ 60⌋ 的十進位整數字串。負數是錯誤 |
| DF-3 | `fmt_pct(value)` | 四捨五入（half up，以 `Decimal(str(value))` 計算）到整數 |
| DF-4 | `fmt_pct1(value)` | 同上，到小數一位（一定寫出一位小數） |
| DF-5 | `fmt_km(meters)` | meters ÷ 1000，half up 到小數一位 |
| DF-6 | `fmt_liters(value)` | half up 到小數一位 |
| DF-7 | `fmt_date(value)` | `YYYY-MM-DD` |

非有限的數、`bool` 與不是數的值都是錯誤。這些格式是 SPEC-VAL 規則 5 的比對格式，也是 SPEC-PLN 固定模板的唯一格式。

### 4.6 Schema（SC-\*，CON-2 的 `schema.py`）

以 JSON Schema 2020-12 的 Python dict 撰寫，與 `contracts/schemas.py` 相同的寫法：每個物件 `additionalProperties: false`，所有列出的欄位都 `required`（可為空的以 `anyOf [..., null]`）。

| ID | 決定 |
| --- | --- |
| SC-1 | **時間與日期。** `datetime`：`^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?\+08:00$(?!\n)`；`date`：`^[0-9]{4}-[0-9]{2}-[0-9]{2}$(?!\n)`。樣式之外，`validate.py` 另以 `datetime.fromisoformat` 確認是真實的日期時間（V-1）。ID 樣式匯入 `contracts.schemas` 的三個常數；`target_gpx_ref` 是 `^[0-9a-f]{64}$(?!\n)`；`request_id`、`plan_id`、`ref_id` 是長度 1～64、不含控制字元的字串 |
| SC-2 | **物件。** SPEC-001 4.1～4.13 列出的每一個物件與欄位，名稱、型別、可否為空依原表。PlaceRef 的 `kind ≠ road` 時 `entry_ref_id` 必須是 `null`（V-16）。ConflictNotice 的 `adopted` 是 `const "form"`。`alternatives[].verified`、`auto_executed` 是 `const false` |
| SC-3 | **W-CON-WX 的暫時形態。** `Candidate.weather` 是 `{"type": "array", "maxItems": 0}`；WeatherSegment 不定義。SB-3／SB-4 關閉後由承接的 derivation 改版（同時改 `plan_schema_version` 與否由那份 derivation 決定） |
| SC-4 | **TI-RTE-CON-1。** `ridden_share_pct` 是 `{"anyOf": [{"type": "integer", "minimum": 0, "maximum": 100}, {"type": "null"}]}`；寫出時是 JSON 整數（Python `int`）。`RouteCoverage` 的計數 n、N 不進 Plan Schema（C-26-3：`null` 時沒有計數可寫） |
| SC-5 | **不輸出的欄位**：`time_limit_basis`、`overrun_s`（P-9）、`representative.label`、`representative.basis`、`explanation.origin`（CR-01 取代）、`unplaced_breaks`（撤回）。因為 `additionalProperties: false`，出現就是違反 |
| SC-6 | `reason_code` 的 enum ＝ TB-2 的鍵；`Candidate.rule_results` 恰好 4 筆；`Evaluation.step_min` 是 `const 15`；`replan_rounds` 1～3 筆（`route_error` 時 0 筆，V-2）；`Rule5Attempt.attempt` 1～3；`citations` 的每一筆是 Citation（v1 的結果一律是空清單，SPEC-PLN AS-6） |
| SC-7 | **PlanResponse** ＝ `oneOf [PlanResult, ClarificationRequest]`。ClarificationRequest 依 4.2：`request_id`、`questions`（至少一題；`topic` 五個值；`options` 是 `null` 或至少一個非空字串的清單） |

### 4.7 交叉檢查（V-\*，CON-2 的 `validate.py`）

`validate_plan_response(response) -> list[str]`、`validate_rule_result(obj) -> list[str]`、`validate_evidence(obj) -> list[str]`：先跑 SC 的 Schema，再跑下列規則；回傳全部違反（空清單＝合格），訊息只含路徑與規則 ID。

| ID | 檢查 | SPEC-001 |
| --- | --- | --- |
| V-1 | Schema；時間與日期可解析 | S1 |
| V-2 | `result_kind` 與 `route`、`route_error`、`evaluation`、`recommended_plan_id`、`explanation`、`infeasibility_report` 的組合符合 4.3 的表；`route_error` 時的完整形狀依 4.13 最後一段（三個清單是空的、`adopted_conditions.route_id` 是 `null`） | S2 |
| V-3 | `completed = true` ⇒ `evaluated = total` 且 `failure` 是 `null`；`completed = false` ⇔ `result_kind = evaluation_failed` 且 `failure` 非空 | S3 |
| V-4 | 每一筆 RuleResult：`(rule_id, reason_code, result)` 等於 TB-2；`reason_class` 在 UNKNOWN 時屬於 TB-2 允許的集合、其他時是 `null`；`manual_check_guidance` 在 UNKNOWN 時等於 `guidance(rule_id, reason_class)`、其他時是 `null`；規則 5 只有 PASS／FAIL | S4、S5 |
| V-5 | 所有 `evidence_ids`、`profile_evidence_id`、`station_evidence_id`、`route_evidence_id` 都指向 `evidence` 中存在的 `evidence_id`；`evidence_id` 不重複 | S6 |
| V-6 | Evidence 的時間欄位只有 TB-4 對應的那一個有值；`simulated = true` ⇔ `source_type = simulated` | S7 |
| V-7 | `adopted_conditions.data_mode = snapshot` 時沒有 `live_api`；`EV-ETA`、`EV-PROFILE` 不是 `live_api` | S8 |
| V-8 | FuelPlan：清單依路線順序；沒有 `waypoint`；`station_status = UNKNOWN` 的檢查點之後（不含它本身）所有 `fuel_on_arrival_*` 是 `null`；非 `fuel_station` 的 `station_status` 是 `NOT_APPLICABLE`、`refuel_planned` 是 `false` | S9、4.7 |
| V-9 | 隱私掃描：結果中的每一個字串值都不含 SPEC-PLN GD-3 的座標對、不含 `.gpx`（不分大小寫）、不以磁碟代號（`[A-Za-z]:\`）或 `/`、`\` 開頭 | S10 |
| V-10 | RouteSummary 依 4.12 的 `route_source` 跨欄位表；`freeway_check` 不是 `fail`；`leg_length_diff_flag = (leg_length_diff_pct > 2)`（值非 `null` 時） | S16 |
| V-11 | 每個候選的 `plan_status` 等於 7.2 由其 `rule_results` 推得的狀態 | 7.2 |
| V-12 | `recommended_plan_id`（非 `null` 時）指向最後一輪的候選，它不是 INFEASIBLE，最後一輪沒有依 7.3 排名更高的候選 | 7.3 |
| V-13 | `plan_id` 不重複；`round_index` 在 0～(`replan_rounds` 筆數 − 1)；`replan_rounds` 的 `round_index` 由 0 連續；只有最後一筆有 `stop_reason`；第 0 輪 `changes` 是空清單、`change_summary` 是 `null`，其他輪 `changes` 非空 | 4.9 |
| V-14 | `explanation.rule5` 是規則 5 的 PASS；`planner_text` 非 `null` ⇔ `planner_text_status = attached` | 4.10 |
| V-15 | `time_margin_s` ＝ ⌊`time_limit` − `eta_safe_end`⌋（秒）；`eta_safe_end` 是 `null` 時是 `null` | 4.5 |
| V-16 | `adopted_conditions.route_id` 等於 `route.route_id`；`breaks` 與 `refuel_stops` 的檢查點都以 `route_id` 為前綴；每個 `refuel_stops` 的檢查點恰有一筆 `purpose = refuel` 的 `breaks`，反之亦然；一個檢查點最多一筆 `breaks`；`latest_arrival` 晚於 `earliest_departure`；PlaceRef 的 `entry_ref_id` 規則 | 4.1 |

## 5. BLOCKED 與未 ready 的部分

| ID | Work item | 依據 | 缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| **W-CON-WX** | WeatherSegment 的完整欄位（含三個預報時段欄位）、`pop_pct` 的時段與鄉鎮規則、`R3_AREA_UNMAPPED`、`EV-AREA`、`weather` 解除 `maxItems: 0` | SB-3、SB-4（SD-32）；OC-1 §5 | C3 的真實氣象署回應；界線資料的版本與授權 | **acceptor**（氣象署授權碼 RB-3、C3 的執行指示）；之後 **DA** 關閉 SB-3／SB-4 並改版 |

tracked（不是 BLOCKED，`derivation-spec-pln.md` 第 9.2 節）：TI-C13-2、C-13-7（`contracts/` 的 `trip_id`／`datetime` 樣式收緊）維持 G-CON 的 tracked item，**本 Spec 不處理**：修改 `contracts/` 會觸及 FM-6（TI-FRZ-1）。

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-CON v1，`docs/governance/records/decisions/derivation-spec-con.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。AB 與 AC 取自該 Ticket 的表格。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程；不讀 `.env` 或任何憑證；不執行 `experiments/` 下任何腳本；不發出網路請求，測試也不發出；不呼叫任何 LLM API，不建立 Anthropic client。**不得修改**：`src/moto_copilot/contracts/`、`ingest/`、`pace/`、`routing/`、`routes/`、`validator/`、`experiments/`（含 `experiments/e1_lite/` 與 `experiments/freeze/`）、`app/`、既有測試檔與 `tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、其他 records。**不得在 `src/moto_copilot/ingest/`、`pace/`、`experiments/e1_lite/` 下新增任何 `.py`**（會進入 FM-6 的程式指紋）。可以修改或新增的只有該 Ticket「範圍」列出的檔案、該 Ticket 的新測試檔與 worklog。必須修改其他檔案時，停止並 route 至 Design Authority。

**FM-6。** 本 Spec 的每張 Ticket 都**不觸及** `decision-20261120-e1-freeze-preparation.md` §1.2 的 16 個檔與分析計畫檔；Executor 若判斷必須觸及，停止並 route（TI-FRZ-1：交 acceptor）。

**共通的充分證據要求。**
- E-1：`.venv/Scripts/python.exe -m pytest -q` 的完整輸出記在 worklog，全數通過；不新增 xfail／skip。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果（引用本 record 的 ID 與 SPEC-001 的 S 編號）。
- E-3：測試資料全部是合成的；diff 中沒有真實座標、軌跡、行程代號的對應、真實加油站或真實地名之外的私人位置。
- E-4：測試沒有網路請求，沒有 LLM 呼叫。
- E-5：worklog 附 `git diff --stat <Ticket 的 BASE>..<結案 subject>`，證明「不得修改」的路徑沒有變更；另附 `git diff --name-only <BASE>..<subject> -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 為空（FM-6）。
- E-6：對標示的高風險類別，依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄。
- E-7：用語：程式、文字常數、例外訊息與 worklog 不把保守估計稱為 P90 或任何百分位數；不把降雨機率 ≥70% 的提醒寫成官方警特報；不宣稱個人配速比 Google Maps 或一般導航準；不把折返判斷或任何門檻寫成已驗證；隱私說明不宣稱檔案只留在使用者的電腦上；國道檢查不寫成道路主管機關的驗證；合成資料的結果不寫成產品表現。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 CON-1 固定表、固定文字與顯示格式（`plan/tables.py`、`texts.py`、`display.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/plan/__init__.py`、`tables.py`（TB-1～TB-7）、`texts.py`（第 4.4 節全部，含 `derivation-spec-val.md` 第 4.3 節的 TX-REASON-\*）、`display.py`（DF-1～DF-7）；DD-CON-1～3 |
| AC | (1) TB-1、TB-3、5.5 的每一則文字與 SPEC-001 的原文逐字相同：測試以讀取 `docs/spec/SPEC-001-plan-schema.md` 的文字抽出比對，或在測試中逐字寫出並附行號（worklog 寫明方式）。(2) TB-2 恰好是 5.2 的 22 列減去 `R3_AREA_UNMAPPED`，共 21 個代碼，每列的規則、結果、允許的原因分類正確；以 `R3_AREA_UNMAPPED` 查表是錯誤。(3) `guidance` 對 5.3 的每一個 (規則, 原因分類) 回傳正確文字，其他組合是錯誤。(4) 第 4.4(b) 節每一則 TX 逐字相同，`str.format` 的欄位名稱與表中相同。(5) DF-1～DF-7：`10:15:59+08:00` → `10:15`；`UTC 02:15` → `10:15`；沒有時區是錯誤；`fmt_minutes(119)` → `1`；`fmt_pct(2.5)` → `3`、`fmt_pct(2.45)` → `2`；`fmt_pct1(2.45)` → `2.5`；`fmt_km(12345)` → `12.3`、`fmt_km(12350)` → `12.4`；NaN、inf、`True`、負的分鐘數都是錯誤。(6) AST 檢查：`plan/` 只匯入 DD-CON-1 允許的模組，沒有 `open`、檔案寫入、`logging`。(7) 全部文字常數符合 E-7（測試以禁用詞清單 `P90`、`百分位`、`分位數`、`警特報`、`Google`、`驗證過`、`已驗證` 掃描 `texts.py`，只允許 5.5 原文中本來就有的否定句） |
| 排除 | Schema 與交叉檢查（CON-2）；規則的判定與 `reason` 的填值（SPEC-VAL）；文字的選用（SPEC-PLN、G-APP） |
| 依賴 | 無 |
| AB | AB-7、AB-10、AB-13 的部分 |
| 高風險類別 | **H-3**（介面與說明的固定文字：判定 3.3 第 4 項）、**H-4**（原因代碼表決定 UNKNOWN 與 FAIL 的語義與指引：判定 3.4 第 1 項的同類） |
| FM-6 | 不觸及 |

### 6.2 CON-2 Plan Schema 與交叉檢查（`plan/schema.py`、`validate.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `src/moto_copilot/plan/schema.py`（SC-1～SC-7）與 `validate.py`（V-1～V-16）；在 `plan/__init__.py` 增加匯出 |
| AC | (1) S1：合成的合格 PlanResult（每一種 `result_kind` 各一）與 ClarificationRequest 通過；缺必填欄位、多出欄位、型別錯誤、沒有時區或時區不是 `+08:00` 的時間、不存在的日期（`2026-02-30`）都被拒絕。(2) V-2～V-16 每一條至少一個違反案例與一個合格案例，違反時訊息含該 V-ID。(3) SC-3：`weather` 有任何一筆就被拒絕。(4) SC-4：`ridden_share_pct` 的 `73` 通過、`73.5`、`101`、`-1` 被拒絕、`null` 通過。(5) SC-5：每一個不輸出的欄位出現時被拒絕。(6) V-4：`R1_DUSK_UNAVAILABLE` 配 `MISSING_INPUT` 被拒絕；UNKNOWN 而 `manual_check_guidance` 少一個字被拒絕。(7) V-9：字串中含「24.1234, 120.5678」、`C:\x.gpx`、`/home/x` 時被拒絕；含「台 9 線」「國道 3 號」時通過。(8) 違反訊息不含被檢查的值（測試以含特定字串的錯誤輸入確認訊息不含該字串）。(9) AST 檢查同 CON-1 AC(6) |
| 排除 | 產生結果的程式（SPEC-PLN）；WeatherSegment（W-CON-WX）；BreakRequest（SPEC-PLN）；修改 `contracts/` |
| 依賴 | CON-1 |
| AB | AB-2、AB-6、AB-7、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（V-9 是結果中不出現座標與路徑的守門：判定 3.2 第 3、4 項的同類）、**H-3**（V-6、V-7：模擬與真實資料的標示，判定 3.3 第 4 項）、**H-4**（V-2、V-3、V-8、V-11：不能顯示狀態的組合、缺漏的 `null` 傳遞，判定 3.4 第 1、3 項） |
| FM-6 | 不觸及 |

建議的執行順序：CON-1 → CON-2。

## 7. 分配到的 acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-2 | ClarificationRequest、RouteRequest、PlaceRef、ConflictNotice 的結構與檢查（不含產生，SPEC-PLN） |
| AB-6 | FuelPlan、FuelCheckpoint 的結構與 `UNKNOWN` 之後 `null` 的檢查（不含計算，SPEC-VAL） |
| AB-7 | RuleResult、原因代碼、指引、計畫狀態與推薦的一致性檢查、InfeasibilityReport、ReplanRound 的結構 |
| AB-10 | NFR1：Evidence 的型別與參照（V-5～V-7）；NFR2：結果中沒有座標與路徑（V-9）；NFR4：`null` 不補值的結構約束（V-8、V-15）；NFR5：`simulated` 與型別一致（V-6） |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

不分配：AB-5（WeatherSegment，W-CON-WX）。

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SCON-AC1 | CON-1、CON-2 都依 orch-default §7 結案 | audit records 與 worklogs |
| SCON-AC2 | 一致性：`validate.py` 使用 `tables.py` 的表（不重複定義代碼或指引）；SPEC-001 4.1～4.13 的每一個欄位都在 Schema 中，或在 SC-3／SC-5 明列為不輸出 | 程式閱讀與測試 |
| SCON-AC3 | Fail closed：任何不合格的結構都有違反訊息；沒有任何規則以預設值補上缺欄位 | 測試 |
| SCON-AC4 | 範圍與 FM-6：第 6.0 節「不得修改」的路徑在整個 Spec 的 diff 中沒有變更；SPEC-B1、SPEC-R1、SPEC-E1、SPEC-RTE 的測試全數通過 | diff、pytest |
| SCON-AC5 | 用語：E-7 在全部新增檔案中成立 | diff |

### 8.2 已知不在本 Spec 涵蓋內

WeatherSegment 與 SB-3／SB-4 的欄位（W-CON-WX）；規則的判定；結果的產生與組裝；E2 的 `llm_declared` 結果；介面的顯示；`contracts/` 的收緊（TI-C13-2、C-13-7）；`DESIGN.md`、SPEC-001 的文字同步（SPEC-001 §11.1 的 SB-10 狀態列、OQ-8 的位置：G-DOC）。

### 8.3 Implementation readiness

**Implementation-ready（Issue 建立後）。** 兩張 Ticket 的必要選擇（位置、依賴、表、文字、格式、Schema、交叉檢查）都已固定，只需要合成資料。

## 9. 需要 acceptor 或其他 authority 的事項

| # | 事項 | Authority |
| --- | --- | --- |
| A-1 | 建立 CON-1、CON-2 的 Issues | OC-1 §4.1、D-3（Agents） |
| A-2 | 第 4.1 節的 SB-10 審查結果與第 4.4(b) 節本 DA 新增的文字 | acceptor（只供知悉；不需要回覆即生效。要改變文字屬本 Spec 的修訂） |
| A-3 | W-CON-WX 的前提 | **acceptor**（RB-3、C3 的執行指示） |

## 10. 是否改變 accepted 語義；escalation

**否。** 採用的 SD／OQ 都與 acceptor 裁決一致；新增的文字是「由固定模板組成」的實作細節；SC-3 不定義 SB-4 的內容，只以空清單 fail closed；沒有契約變更、沒有新增 Must、沒有恢復 Scope Reduction。**Escalation：沒有**（E-DA/D1：每個選擇的後果都可由既有裁決裁決；E-DA/D2：本 DA 對 G-CON 沒有被推翻或爭議的先前決定）。

## 11. 受影響的 work items 與 evidence

- SPEC-VAL、SPEC-PLN 以本 Spec 的表、文字、格式與 Schema 為唯一來源。
- G-APP：介面讀本 Spec 的文字常數；`MANUAL_CHECK_SUFFIX` 由介面附加。
- G-E2：A1／A2 的結果結構沿用本 Schema（`status_origin`）。
- SPEC-001 §11.1、§11.2 的狀態文字：G-DOC 同步（建議，不是 AC）。

## 12. 執行紀錄

見 `derivation-spec-pln.md` 第 12 節（三份 record 同一次派工）。

Decision: SPEC-CON v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義；CON-1、CON-2 implementation-ready（Issue 建立後）；新 package `src/moto_copilot/plan/`，不修改 `contracts/`、不觸及 FM-6；WeatherSegment 與 `R3_AREA_UNMAPPED` BLOCKED（W-CON-WX，SB-3／SB-4，acceptor）；沒有 escalation。

## 13. Clarifications（2026-11-20）

以下是 SPEC-CON v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 Issue #29 R1 audit（`audit/issue-29-c1-r1.md`）的 routing signals QDA-29-01、QDA-29-02 寫定；完整的裁決、依據與各 Ticket 的要求（R-29-1～R-29-3、R-29-PLN\*）在 `docs/governance/records/decisions/decision-20261120-issue29-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-CON-1 | V-13；SPEC-001 4.9；CON-2 | **`stop_reason`。** `plan`、`output_validation_error`：最後一輪必須是 `found`。`infeasible`：最後一輪必須是 `max_replans`（若且唯若 3 輪）、`no_valid_change` 或 `not_materially_different`（只在 1 或 2 輪）。`evaluation_failed`：每一輪都是 `null`，不新增值；仍必須有第 0 輪（SC-6、V-2）。`found` 時最後一輪至少有一個不是 `INFEASIBLE` 的候選。其他輪一律 `null` |
| CL-CON-2 | V-9；DD-CON-1；CON-2 | **共用的判斷式。** `plan/validate.py` 公開 `has_coordinate_pair`、`has_gpx_name`、`starts_like_path`（語義與 #29 的 V-9 相同，函式內先做 NFKC），V-9 經由它們實作，範圍不變；SPEC-PLN 的 GD-3、GD-5、LM-6 呼叫同一份。`plan/texts.py` 增加 `TX_GUARD_FILE`（文字見 decision record R-29-3），由 #29 的修正加入 |
