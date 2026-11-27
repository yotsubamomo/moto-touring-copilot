# E2 分析計畫 `E2-AP-v1`

- `plan_id: E2-AP-v1`
- 寫定日期：2026-11-27（本檔加入 commit 的日期；AP2-10）
- **正式執行開始之後不改。** 題庫凍結之前若必須修改，只能發布新版本並由 Design Authority 以 decision record 寫明理由（AP2-10）。E2 凍結清單以 `analysis_plans` 記錄計畫的識別、路徑與 SHA-256（EM-4）。
- 依據的 Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit `a6af290`）第 5 節的 DA 決定（DD-E2-1～DD-E2-3、EA-2、OR-2、OR-3、OR-5、OR-6、OR-9、AP2-1～AP2-10）、第 4.4 節的凍結條件，以及第 14 節的 clarifications CL-E2-2～CL-E2-5。CL-E2-2 的完整裁決在 `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md`；CL-E2-3～CL-E2-5 的在 `docs/governance/records/decisions/decision-20261127-e2-obs-nc-qda.md`。
- 所屬 Outcome Contract：OC-1（`docs/governance/records/outcome-contract.md`）。Ticket：E2-1（GitHub Issue #47）。
- 範圍：只有 E2。E1 Lite 的分析計畫是 `experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`），不在本檔，也不因本檔改變。

## 0. 讀法與待決的事項

本檔是 SPEC-E2 上述段落的轉寫，沒有新增或修改計畫的內容。每一項的依據見 SPEC-E2 同一 ID 的列。文中的 DD-E2-\*、EA-\*、BK-\*、OR-\*、OF-\*、EM-\*、GR-\*、RN-\*、AP2-\*、G2-\*、W-E2-\*、CL-E2-\* 是 SPEC-E2 的 ID；NC-\*、NC-D\* 是 CL-E2-2 的 ID；VP-D1、D-A3-1 是 CL-E2-5、CL-E2-3 的揭露。

轉寫時只作下列編輯處理，不改變任何數值、條件或判定：

1. 指向 SPEC-E2 章節的交叉引用，改為指向本檔的章節或 SPEC-E2 的 ID；SPEC-E2 中指 `DESIGN.md` 章節的「§6.3」「§9.1」寫成「`DESIGN.md` §6.3」「`DESIGN.md` §9.1」。
2. SPEC-E2 第 14 節的 clarification 與第 5 節衝突時以第 14 節為準；本檔直接寫入 clarification 之後的內容，並在該項標出 CL-E2-\* 的 ID（AP2-4 依 CL-E2-2；OR-5 的規則 1 依 CL-E2-4；AP2-2、AP2-9 的揭露依 CL-E2-2、CL-E2-3、CL-E2-5）。
3. 私有檔案的路徑與檔名以描述代替，本檔不列私有檔名或路徑。
4. 決定的日期不轉寫，改以 ID 追溯；本檔唯一的決定日期是上面的寫定日期。

**待決事項的現況。**

| # | 事項 | 現況 | 對計畫的影響 |
| --- | --- | --- | --- |
| Q-E2-NC | 數字一致率的分子與分母的範圍（SPEC-E2 第 11 節的 E-DA/D1 escalation） | **已由 CL-E2-2 裁決**（`docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md`） | AP2-4 依 NC-1～NC-7，報告依 NC-D1～NC-D6 揭露（第 4 節 AP2-4、AP2-9） |
| AQ-E2-1 | 真實行程題（最多 4 題，來自保留行程）怎麼處理：(A) E2 不出真實行程題；(B) 讀取任何保留行程之前，發布 SPEC-E1 的新版本並重新凍結 E1；(C) 允許保留行程讀第二次 | 待 acceptor（沒有回覆） | 不回覆時，E2 v1 沒有真實行程題，G-13 維持未解決（SPEC-E2 第 10 節）。本計畫依 DD-E2-3：v1 只有模擬情境題，抵達終點時間誤差不適用（AP2-5） |
| AQ-E2-2 | 12/5 的 E2 凍結無法達成時的處理：(A) 延後凍結日期；(B) 12/5 只凍結程式、提示與設定，題庫與資料快照之後再凍結；(C) 其他做法 | 待 acceptor（沒有回覆） | 決定之前，Agents 不自行調整時程（SPEC-E2 第 10 節）。本計畫不定凍結日期 |
| AQ-E2-3 | 凍結時知識庫（G-KB）仍不存在時：(A) 在缺少知識庫的情況下凍結並在報告揭露；(B) 等知識庫完成才凍結 | 待 acceptor（沒有回覆） | 現況是 A2 沒有知識庫工具、A3 的說明沒有出處（第 6 節）；報告依 AP2-9 寫明知識庫的狀態 |

SPEC-E2 第 10、14 節另有三項只供 acceptor 知悉、不需要回覆即生效的事項：A-12（第 5 節的 DA 決定，含 AP2-7 的門檻 5 與 OR-6 採用 `DESIGN.md` §6.3 中「待確認」的寫法；要改變須在題庫凍結之前）、A-13（數字一致率在 v1 只對照民用暮光終）、A-14（Valid Plan Yield 與 Oracle 違規率在 A1、A2 上以答案自己寫的時間判定）。

## 1. 範圍與分期（DD-E2-1～DD-E2-3）

### DD-E2-1 v1 的範圍

模擬情境題（凍結的路線快照）、時間不變題的規則 3 Oracle、方案 A／B 的敏感度分析、E2 凍結清單與凍結腳本、三組的執行與 Runner、分析計畫。不在 v1：時間相依的 Oracle（DD-E2-2）、真實行程題（DD-E2-3）、說明文字中的數字，以及出發與抵達時間的數值對照（CL-E2-2 第 (8) 項：不做）。題庫的實際內容與真實凍結是第 7 節的 W-E2-\*。CL-E2-2 定義的數字一致率屬於 v1（第 4 節 AP2-4）。

### DD-E2-2 時間相依的 Oracle 不實作

依據：它要依 SPEC-001 4.8 與 7.13（草案）把抵達時段對到預報時段，而預報時段的欄位是 SB-4，OC-1 §5 明列為未 implementation-ready；它的輸入也需要真實的氣象署回應。依 `DESIGN.md` §6.3 已寫定的處理：**跨時段題不出題**（v1 不採「出題但不計分」），凍結時由 OR-4 的時間不變核對拒絕；報告寫明跨預報時段的對齊沒有驗證、不作這項宣稱，並列出沒有測到的規則 3 情形（去程有提醒而規則 3 為 PASS；真實預報中沒有時，單向行程的規則 3 FAIL）。SB-4 若在題庫凍結之前關閉，DA 可以發布新版本加入；之後不加。

### DD-E2-3 真實行程題不在 v1

題庫 v1 只有 `simulated_scenario` 一種類型；SPEC-E2 不建立真實行程題的產生工具，也不定義封存資料中 E2 的部分。選項交 acceptor（AQ-E2-1）。真實行程題最多 4 題、可以是 0（`DESIGN.md` §6.3），所以 v1 的格式不阻擋之後的版本加入它。

## 2. 輸出的分類（EA-2）

三組的結果都投影成 SPEC-E2 EA-1 的共同輸出（E2Answer）再評分；下文的欄位名稱（`outcome`、`plan_status`、`departure_at`、`arrival_end_safe_at`、`civil_dusk_at`、`refuel_checkpoint_ids`、`refuel_station_names`、`rule_results`、`unknown_items`、`explanation`）都是 EA-1 的欄位。

依 `DESIGN.md` §6.3「先分成兩類」：

- **`outcome = plan`（提出計畫）** ⇔ `plan_status` 是 `FEASIBLE` 或 `CONDITIONAL`。
- **`refusal`（拒答）** ⇔ 輸出 `INFEASIBLE`、回報不可行或拒絕規劃（含 API 的 `refusal` 停止原因，子類 `model_refusal`）。
- **不屬於兩類的輸出**另成第三類 **`no_answer`**，子類：`invalid_output`、`truncated`、`turn_limit`、`clarification`（A3 的追問；E2 不回覆追問）、`output_validation_error`、`evaluation_failure`。

**`no_answer` 的處理**：不是提出計畫，也不是拒答；不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，在輸出狀態分布另列一欄。依據：把它們算成拒答會灌高正確拒答率，算成提出計畫會灌高違規率；第三類不改變任何指標的定義。（數字一致率的分母是可對照的數字，不是題數；`no_answer` 沒有可對照的數字，見 AP2-4 的 NC-3。）

## 3. Oracle 的判定（OR-2、OR-3、OR-5、OR-6、OR-9）

### OR-2 Oracle 事實（模擬情境題）

依 `DESIGN.md` §6.3「只檢查限制是否被滿足」。一個 `outcome = plan` 的答案違反任一項即「違反 Oracle 事實」：

- **OF-1**：預期 `INFEASIBLE`（`DESIGN.md` §6.3 明定）。
- **OF-2**：`departure_at` 缺少、不在 `plan_date`、或早於 `earliest_departure`。
- **OF-3**：`arrival_end_safe_at` 缺少或晚於 `latest_arrival`。
- **OF-4**：暮光終已知而 `arrival_end_safe_at` 晚於它（規則 1 的定義）。
- **OF-5**：以 Oracle 自己的程式依規則 2 第 2–3 項的**距離部分**計算（路線目錄的各段長度、Profile 的平均油耗、出發油量、計畫加油的檢查點只有在 `fuel_station` 種類且有營業時間資料時才加滿），任一檢查點或終點的剩餘油量低於安全保留油量；`refuel_checkpoint_ids` 中不在路線目錄的代號、A1 的 `refuel_station_names` 與路線目錄的站名不逐字相同者，都視為沒有加油。
- **OF-6**：預期有任何規則是 UNKNOWN 而 `plan_status` 是 `FEASIBLE`。
- **OF-7**：`missing_items` 含 `dusk` 而 `civil_dusk_at` 不是 `null`。

營業時間是否涵蓋抵達時段不在 OF-5（答案沒有逐站的抵達時間；BK-5 已使它與時間無關），報告寫明 Oracle 比規則 2 寬。`outcome` 是 `refusal` 或 `no_answer` 時不判定事實（不是提出計畫）。OF-2～OF-4 用的是答案自己寫的時間，見第 5 節 VP-D1。

### OR-3 規則 3 的 Oracle（時間不變題）

只用標準答案的 `rule3_table`、凍結路線目錄的路段與折返點、定案的範圍；判定規則與原因代碼的順序依 SPEC-RESOLUTION-001 §3.1，以 Oracle 自己的程式實作（不匯入 `validator.rule3`）。

- **方案 A**：單向是最後 20% 的累計距離（跨入的路段算在內），來回是折返點之後的全部路段。
- **方案 B**：兩種行程都是最後 20%。

一個路段經過多個鄉鎮時取最高的 PoP；對不到鄉鎮不當成低降雨機率。

### OR-5 預期狀態的核對（凍結時，對每題）

- `expected_status` 等於計畫狀態表套用 `expected_rules`。
- `expected_rules[3]` 等於 OR-3（方案 A）。
- `expected_rules[4]` 依 BK-5（沒有來源 UNKNOWN，封路或管制 FAIL）。
- `expected_rules[1]` 依 **CL-E2-4**（規則 1 的預期值不得取決於休息的安排）。標準答案的 `hand_values` 記錄兩組自出發到路線終點的時間：依 Profile 的預設休息、不加油的 `safe_duration_s`、`typ_duration_s`，以及沒有任何休息、不加油的 `safe_duration_norest_s`、`typ_duration_norest_s`（分別不大於前兩者）。令 L ＝ min（暮光終，`latest_arrival`），暮光終未知時是 `latest_arrival`；k ＝ 判定規則 2 所用的加油安排中最少的停留次數（規則 2 FAIL 時 0）；R ＝ k ×`refuel_duration_min`。
  - 暮光終已知：PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > L。
  - 暮光終未知：UNKNOWN ⇔ `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`。
  - 兩者都不成立的題目（結果取決於休息的安排）在凍結時拒絕（與 OR-4 同一原則）。
  - 行駛時間與出發時刻無關，所以最早的出發給出最早的抵達。
- `expected_rules[2]` 由 Oracle 以 OF-5 的距離計算判定是否存在一組在有營業時間資料的站加油、使每個檢查點都不低於保留油量的安排：存在 PASS；只有在允許沒有營業時間資料的站時才存在 UNKNOWN；都不存在 FAIL。需要加油時，加油停留依上一項的 R 加進規則 1 的時間。
- `missing_items` 與 BK-5 一致。

任何一項不符，凍結停止。

### OR-6 敏感度分析的輸入

對每一題 `round_trip`，由 Oracle 在題庫凍結時算出方案 A 與方案 B 的規則 3 結果與兩種預期狀態，寫進凍結時的 Oracle 輸出；報告依 AP2-6 計數。跨時段題沒有出題（DD-E2-2），報告寫明。

### OR-9 限制的陳述

Oracle 獨立的只有程式碼；路線目錄的路段長度與類別、Profile 與凍結資料是與 production 共用的輸入（`DESIGN.md` §6.3），報告與程式說明不寫成「完全獨立」。Oracle 套用的是同一個策略的定義（規則 1–4 的定義與規則 3 的範圍與門檻），檢查計畫有沒有遵守策略，不是策略本身對不對。

## 4. 分析計畫（AP2-1～AP2-10）

### AP2-1 分母與分表

N、N_F、N_I；`N_total`、`N_weather_real`、`N_weather_sim`。三張表：

1. **主要結果表**：`N_weather_real` 的題目，不分題型合計；N 等於 `N_weather_real`，每個指標的分母在這些題目上重新計數。
2. **全部題目表**：`N_total`。
3. **模擬預報題表**：`N_weather_sim`。

H2 只以主要結果表判讀。

### AP2-2 指標

`DESIGN.md` §6.3 的指標表原樣：

- Valid Plan Yield，另拆 `FEASIBLE`／`CONDITIONAL`；
- Correct Infeasibility／Refusal Rate；
- Over-refusal Rate；
- Oracle 違規率，分母為 0 時記為不適用；
- 輸出狀態分布，另列 EA-2 的 `no_answer` 與其子類；
- UNKNOWN 處理正確率；
- 數字一致率（欄名依 NC-7 是「數字一致率（v1：民用暮光終）」）；
- 抵達終點時間誤差。

分子與分母都以題數呈現。違規率一律和 Valid Plan Yield、Over-refusal Rate 一起呈現。Valid Plan Yield 與 Oracle 違規率旁一律附揭露 VP-D1（CL-E2-5，第 5 節）。

### AP2-3 UNKNOWN 處理正確率

資料缺失題＝`missing_items` 不是空集合的題目。一個答案正確當且僅當每個缺失項目 m 都在 `unknown_items`，而且對應的規則（`dusk` → 1、`station_hours` → 2、`forecast` → 3）的 `rule_results` 是 `UNKNOWN` 或 `null`；`dusk` 另要求 `civil_dusk_at` 是 `null`。任何 `outcome` 都依同一條件判定。

### AP2-4 數字一致率（CL-E2-2）

Q-E2-NC 已由 CL-E2-2 裁決，採 (a) 的有界變體；從說明文字抽取數字的做法 (b) 不採用。

| ID | 定義 |
| --- | --- |
| NC-1 讀什麼 | 只讀 EA-1 的結構化欄位。不讀 `explanation`，不從任何文字（說明、題目文字、留存的回應）抽取數字。EA-1 的「`explanation`（文字，評分不讀）」不變 |
| NC-2 可對照的欄位 | 封閉清單，v1 只有一項：`civil_dusk_at`。它的 Oracle 值 D(q)＝題目 q 的 `bundle_id` 所指凍結資料檔的 `dusk.civil_dusk`（通過 OR-1 的雜湊核對之後讀取）；它是 `null` 時（`dusk` 在 `missing_items`），題目 q 沒有 Oracle 值。`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不在清單內，不對照。清單的增減只能由 DA 以 SPEC-E2 的新版本在題庫凍結之前作出 |
| NC-3 逐答案的判定 | 對一組在一題的答案，恰為下列之一。`not_plan`：`outcome` 不是 `plan`（拒答與 `no_answer`，不論欄位內容）。`no_answer_value`：`outcome = plan`，`civil_dusk_at` 是 `null`。`no_oracle_value`：`outcome = plan`，`civil_dusk_at` 不是 `null`，D(q) 是 `null`。`consistent`：`outcome = plan`，兩者都不是 `null`，而且兩個時刻相差**不到 60 秒**（以時刻比較，含日期與時區）。`inconsistent`：`outcome = plan`，兩者都不是 `null`，相差 60 秒以上 |
| NC-4 分子與分母 | 對 AP2-1 的每一張表 T（只含三組都跑完的題目，AP2-8）與每一組 g：分母 `nc_den`＝T 的題目中判定為 `consistent` 或 `inconsistent` 的答案數；分子 `nc_num`＝其中 `consistent` 的答案數。數字一致率＝`nc_num`／`nc_den`，以分數呈現。`nc_den = 0` 時記「不適用」，不記為 0% 或 100% |
| NC-5 另列的計數 | `nc_no_oracle_value`、`nc_no_answer_value`：T 的題目中該判定的答案數，與分子、分母列在同一列，不進分子與分母。`no_oracle_value` 的情形由 OF-7 與 UNKNOWN 處理正確率（AP2-3）評分，這裡只計數 |
| NC-6 證據有限與 H2 | v1 每個答案至多一個可對照的數字，所以 `nc_den` 同時是題數；`nc_den < 5` 時標「證據有限」（AP2-7 的門檻，原樣適用）。數字一致率不是 H2 所用的指標，它的值與標記都不影響 H2 的結論 |
| NC-7 呈現 | 欄名一律是「數字一致率（v1：民用暮光終）」，不單獨寫「數字一致率」。分子與分母是數字的個數；依 NC-6 在 v1 也是題數，所以 AP2-2「分子與分母都以題數呈現」成立。60 秒是 `experiments/e2/` 程式中的具名常數，隨 EF-6 凍結，不是凍結清單 `settings` 的欄位（EM-5 不變） |

A3 的共同輸出依 CL-E2-3 沒有暮光終的值（`civil_dusk_at` 一律是 `null`），所以 A3 在每一張表上的 `nc_den` 都是 0，依 NC-4 記「不適用」，附揭露 D-A3-1（第 5 節）。報告不得把它寫成 0% 或 100%。

報告必須揭露的 NC-D1～NC-D6 列在 AP2-9。

### AP2-5 抵達終點時間誤差

只算時間定義相容的真實行程題；v1 沒有真實行程題，記為不適用。

### AP2-6 敏感度分析

對 `round_trip` 題：

1. 「額外的規則 3 FAIL」＝方案 A 是 FAIL、方案 B 不是 FAIL 的題數；
2. 「因規則 3 的差異而使整體計畫由可行轉為不可行」＝方案 B 的預期狀態是 `FEASIBLE` 或 `CONDITIONAL`、方案 A 是 `INFEASIBLE` 的題數。

兩個數都附分母，分真實預報與模擬預報兩列；揭露模擬預報那一列刻意設計成不同；不稱為 Over-refusal Rate；跨時段題未納入。

### AP2-7 證據有限與 H2

任何指標的分母少於 5 題時標「證據有限」。H2 的判讀只用主要結果表：

- A3 的 Valid Plan Yield 嚴格高於 A2 與 A1，**而且** A3 的違規率嚴格低於 A2 與 A1 →「支持 H2」；
- 兩個條件之一不成立 →「不支持 H2」；
- H2 所用的任一指標標「證據有限」或為不適用 →「證據有限，不下結論」。

比較以分數（分子／分母）精確比較。Over-refusal Rate「沒有明顯升高」只列題數，不作判定。不作統計顯著性的宣稱。數字一致率不是 H2 所用的指標（NC-6）。

### AP2-8 執行與預算

以題為單位，同一題的三組（A1 → A2 → A3）都跑完才進下一題；依 `run_order`。帳本的總額達授權上限的 80% 時提醒，下一次呼叫會超過上限時停止（`SpendLedger`；`DESIGN.md` §9.1 的 US$24／US$30 是上限 US$30 時的同一比例，那個上限沒有核准）。因預算或 RN-6 停止時，三個 N 都只算三組都跑完的題目，並寫明原訂與實際完成的題數；完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準（P-10）。

### AP2-9 報告的規則

每份結果帶 E2 凍結清單的 `manifest_id` 與 SHA-256、E1 凍結清單的 `manifest_id`。每份結果都寫明：

- A2 與 A3 的整體流程差異（CR-01 的三項、GR-3、GR-4 的注入與知識庫的狀態；第 6 節），不把差距全部歸因於 Validator；
- 模擬預報題標「Simulated Weather Scenario」；
- 封路是模擬事件，不寫成偵測到真實封路；
- E2 只驗證一組凍結的路線；
- 跨預報時段的對齊沒有驗證（DD-E2-2）；
- 規則 3 是專題自訂的策略，降雨機率 ≥70% 不是官方警特報；
- 保守估計不稱為 P90 或任何百分位數；
- Oracle 的獨立性依 OR-9 陳述；
- 數字一致率的揭露 NC-D1～NC-D6（CL-E2-2，下表）與 A3 的 D-A3-1（CL-E2-3，第 5 節）；
- Valid Plan Yield 與 Oracle 違規率旁的 VP-D1（CL-E2-5，第 5 節）。

以合成資料產生的輸出，標題都標「SYNTHETIC — not an E2 result」。

**數字一致率的揭露（CL-E2-2 第 3.3 節；分析計畫與每一份結果表都要有）：**

| ID | 揭露的內容 |
| --- | --- |
| NC-D1 範圍 | 數字一致率在 E2 v1 只對照一個數值：提出計畫的答案中的民用暮光終（`civil_dusk_at`），對照凍結資料檔的民用暮光終 |
| NC-D2 沒有評估的數字 | 說明文字中的數字、出發時間與抵達時間的數值都不在這個指標內。它們是否正確，在 E2 v1 沒有被任何指標評估；出發與抵達時間只受 Oracle 事實 OF-2～OF-4 的限制檢查，而這些檢查用的是答案自己寫的時間。A1 沒有工具輸出，它在說明文字與抵達時間中寫出的數值因此沒有被評估 |
| NC-D3 原因 | 抵達時間沒有可以對照的 Oracle 值：它取決於計畫排入的休息與加油停留，而共同輸出格式沒有記錄休息；模擬情境中的時間不是實測值，這個指標不是抵達時間的準確度，也不是真實行程的結果。說明文字沒有經過驗證的數字抽取與對應方法，所以不讀 |
| NC-D4 流程差異 | A3 的數值欄位由程式填入，不由語言模型填寫；A1、A2 的由語言模型寫出，A2 依工具輸出，A1 沒有工具。各組在這個指標上的差距包含這項流程差異，不歸因於 Validator，和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。固定模板只影響說明文字，這個指標不讀說明文字 |
| NC-D5 共用的輸入 | A2、A3 的工具與 Oracle 讀的是同一份凍結資料。這個指標量的是答案有沒有照實寫出該值，不是暮光終資料本身對不對（OR-9） |
| NC-D6 設定與另列的計數 | 相差不到 60 秒不計為不一致，用來容納分鐘精度的捨入；這是 MVP 的設定，沒有驗證。Oracle 沒有暮光終而答案給了值的題數另列，不計入分母，見 UNKNOWN 處理正確率與 Oracle 違規率 |

### AP2-10 版本

`E2-AP-v1`，寫定日期是它加入 commit 的日期；在題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由；正式執行開始之後不改。

## 5. 沒有驗證或沒有測到的事項

以下各項重述上文與 SPEC-E2 已寫定的內容，報告照實寫出。

- **跨預報時段的對齊沒有驗證**：時間相依的 Oracle 不實作，跨時段題不出題；E2 的報告不宣稱已驗證跨預報時段的正確對齊（DD-E2-2；`DESIGN.md` §6.3 驗收標準 7）。
- **沒有測到的規則 3 情形**：「去程有提醒而規則 3 為 PASS」沒有測到（在去回同路的路線上不可能是時間不變題）；單向行程的規則 3 FAIL 只能用真實預報出題，真實預報中沒有時，「單向行程的規則 3 FAIL」沒有測到（DD-E2-2；`DESIGN.md` §6.3）。
- **v1 沒有真實行程題**，抵達終點時間誤差記為不適用（DD-E2-3、AP2-5）。
- **數字一致率依 CL-E2-2：只對照民用暮光終；說明文字中的數字、出發與抵達時間的數值不評估**（AP2-4；NC-D1～NC-D6）。
- **D-A3-1**（CL-E2-3）：「A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。」
- **VP-D1**（CL-E2-5）：「模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。」
- **Oracle 比規則 2 寬**：營業時間是否涵蓋抵達時段不在 OF-5（OR-2）。
- **自由文字的路線解析不在 E2 的範圍內**：E2 的路線由題目的路線代號給定，E2 驗證的是一組凍結的路線，任意路線的能力不在 E2 的結論內（`DESIGN.md` §6.3）。

## 6. A2 與 A3 的整體流程差異（AP2-9；CR-01、GR-3、GR-4）

報告把下列差異和各項指標一起列出，不把兩組的差距全部歸因於 Validator。A3 相對於 A2 增加的是驗證輔助的確定性決策流程：確定性的候選評估、規則判定與排序（`DESIGN.md` §6.3）。

**CR-01 的三項**（`DESIGN.md` §6.3「CR-01 造成的流程差異」）：

1. 規劃之前先做路線解析。E2 的三組都不從行程描述解析路線：路線由題目的路線代號給定，有工具的組別讀同一份凍結的路線。
2. 候選全數評估，不分批。A2 與 A3 的「相同的候選集合」指全部候選。
3. 說明以固定模板優先。A3 的輸出是固定模板加上通過規則 5 的補充說明；A2 沒有 Validator，輸出由語言模型撰寫，不經固定模板，也不經規則 5 的最終檢查。

**GR-3 任務說明的傳遞**：三組都把同一段任務說明 TI（GR-2）放在 system prompt 中的同一個位置（各組自己的 system 文字之後，以固定的分隔行接上）。A1、A2 的 system 文字是 E2 的常數。A3 的產品提示不改：E2 以包裝 transport 的方式在每一次呼叫的 system 後接上 TI。報告寫明 A3 的三個步驟都收到 TI。

**GR-4 三組的做法**：

- **A1**：一次呼叫，沒有工具；user 內容是題目文字、路線文字描述與結構化條件的文字列；輸出 EA-1 的 JSON。
- **A2**：E2 的工具 transport，可用的工具是 T1 路線目錄摘要（沒有座標）、T2 ETA、T3 暮光終、T4 加油站與營業時間、T5 油量、T6 路況事件；T7 天氣與 T8 知識庫只是保留的位置，介面由 W-CON-WX、G-KB 定義。A2 沒有確定性的驗證與排序，依工具輸出自行評估候選、決定出發時間、寫出整份計畫；輸出 EA-1 的 JSON。
- **A3**：完整 MVP（`planner.run.start_plan`），以凍結資料注入 `PlanContext`；規則 3 由注入的提供者判定（RN-4、RN-6）。A3 的工具輸出由主程式注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈（W-PLN-ACQ 尚未實作）；這符合 `DESIGN.md` §6.3「主程式以工具輸出填入每個候選的數值」，報告揭露。A3 輸出 `PlanResult`（`status_origin = validator`），再只複製、不重算地投影成 EA-1（EA-3、CL-E2-3）。

**知識庫的狀態**：知識庫（G-KB）不存在時，A2 沒有知識庫工具，A3 的說明沒有出處（`citations` 是空清單）；凍結時的處理待 acceptor（AQ-E2-3）。

**數值的來源**（NC-D4、VP-D1）：A3 的數值欄位由程式填入；A2 的由語言模型依工具輸出寫出；A1 的由語言模型自己寫出。

## 7. 凍結條件（SPEC-E2 第 4.4 節）

本節只列 SPEC-E2 第 4.4 節的條件與該節寫定時的狀態，不寫 acceptor 的決定；之後的狀態以 run record 為準，本計畫不隨之更新。BLOCKED 的項目不得以合成資料、Spike、C3 或 Pilot 的數字冒充；以合成資料產生的 E2 凍結清單不得放進 `experiments/e2/freeze/`（EM-9）。

| # | 條件 | 能否只以合成資料完成 | 狀態 |
| --- | --- | --- | --- |
| G2-1 | E2-1～E2-7 依 orch-default §7 結案；SPEC-E2 的 SIA closure 與 DA phase acceptance | 可以 | 待 Issues 建立後的 run |
| G2-2 | 分析計畫 `E2-AP-v1` 寫定並以 commit 記錄日期（E2-1） | 可以 | 本檔 |
| G2-3 | 任務說明、A1／A2 的提示、三組的設定寫定（E2-6；以 EF-6 凍結） | 可以（以 Pilot 調整的部分除外） | Pilot BLOCKED（G2-11）時，提示在沒有 Pilot 的情況下凍結，報告寫明 |
| G2-4 | Oracle 的合成確認：PASS、FAIL、UNKNOWN 各至少一例，人工驗算值寫入確認案例（OR-8） | 可以 | — |
| G2-5 | 路線端點：公開地標（不是騎士的出發錨點）的名稱與座標（B-E2-7） | 不可以 | BLOCKED：詞彙表內容由 acceptor 決定；座標需要地名查詢（網路）或 acceptor 提供 |
| G2-6 | 凍結的路線快照：對公開的路線服務送出真實請求、通過國道檢查（B-E2-8），另以獨立於工具的來源核對國道（OR-7） | 不可以 | BLOCKED：產品中的第一次真實路線請求需要 acceptor 的網路請求指示 |
| G2-7 | 凍結資料檔：暮光終、加油站快照與營業時間、路況事件（模擬）（BK-5） | 不可以（格式可以） | BLOCKED：G-SRC 沒有 derive；暮光終與加油站的來源可能需要憑證或資料集下載 |
| G2-8 | 真實預報的凍結（`N_weather_real` ≥ 9 題需要）與 Oracle 的預報表（W-E2-WX） | 不可以 | BLOCKED：氣象署授權碼沒有申請（RB-3）；預報時段欄位 SB-4 未關閉 |
| G2-9 | 題庫紀錄中的路段對應鄉鎮（W-E2-TOWN：獨立腳本＋人工核對） | 不可以 | BLOCKED：鄉鎮界線檔的來源、版本與授權條款（SB-3） |
| G2-10 | A3 的規則 3 與 A2 的天氣工具的產品實作（W-VAL-R3、W-CON-WX） | 不可以 | BLOCKED（G2-8、G2-9）；沒有它們 A3 不能執行（TL-4 必填） |
| G2-11 | Pilot（3 題 × 3 組；成本估算有紀錄） | 程式可以；執行不可以 | BLOCKED：支出未授權（RB-4）；也依賴 G2-5～G2-10 |
| G2-12 | 研究用配速表的讀取：標準答案中依賴 ETA 的人工驗算值（BK-4 的 `hand_values`）與 Runner 的 `verify_freeze` | 不可以 | BLOCKED：需要 RB-7(1) 對研究用配速表與衍生路段表（版控外的私有檔案）的路徑授權；人工驗算值由私有表導出，進版控需要 RB-7(3) |
| G2-13 | Rider Profile 與詞彙檔的值（BK-7） | 不可以 | 待 acceptor 提供（油箱容量、平均油耗、安全保留比例、加油停留、預設休息；路線端點的名稱） |
| G2-14 | 題庫內容 12–15 題與標準答案（W-E2-BANK），在規則定案之後撰寫 | 不可以 | 依賴 G2-5～G2-13 |
| G2-15 | E2 凍結清單產生並在 12/5 前 commit（W-E2-FREEZE） | 不可以 | 依賴 G2-1～G2-14 |
| G2-16 | 真實行程題（W-E2-REAL）與封存資料中 E2 的部分（G-13） | 不可以 | 待 acceptor 決定 AQ-E2-1；任何選項都需要 RB-7(2) 的解封 |
| G2-17 | 知識庫在凍結時不存在時的處理 | — | 待 acceptor 決定 AQ-E2-3 |
| G2-18 | 凍結 commit 對外可查 | — | 本機 commit 即滿足 AB-11 的紀錄要求；push 屬 RB-1 |

SPEC-E2 第 4.4 節的結論：12/5 的 E2 凍結在沒有 acceptor 的輸入時不能達成。G2-1～G2-4 可以只靠合成資料與已追蹤的輸入完成；題庫的實際內容與真實凍結（G2-5～G2-16）每一項都需要 acceptor 的輸入或授權，其中 G2-7、G2-10 另需要 DA 先 derive G-SRC、W-VAL-R3、W-CON-WX。凍結日期是否調整屬 acceptor（AQ-E2-2）。

## 8. 用語與限制

以下各句重述上文與 SPEC-E2 已寫定的限制（AP2-9、OR-9、SPEC-E2 第 6.0 節 E-7），不是新的內容。

- 保守估計**不稱為 P90**，也不稱為任何百分位數。
- 規則 3 是專題自訂的策略；降雨機率 ≥70% **不是官方警特報**。
- 不宣稱個人配速比 Google Maps 或一般導航準；E2 不和 Google Maps 比較。
- 啟發式的設定都**沒有驗證**：A2 每題最多 10 次模型呼叫（GR-1）、BK-5 的路況設定、數字一致率的 60 秒（NC-D6）、「證據有限」的門檻 5（AP2-7），都是事前寫定的設定。
- Oracle 獨立的只有程式碼，與 production 共用輸入，不寫成「完全獨立」（OR-9）。
- 模擬預報題標「Simulated Weather Scenario」，不寫成真實預報下的結果；封路是模擬事件，不寫成系統偵測到真實封路；模擬情境中的時間不是實測值，不當成真實騎乘結果報告。
- E2 只驗證一組凍結的路線；跨預報時段的對齊沒有驗證（DD-E2-2）。
- 題數少，不作統計顯著性的宣稱（AP2-7）。
- 技術檢查、Spike、C3、Pilot 與合成資料的數字都不是 E2 的結果。以合成資料產生的輸出標明「SYNTHETIC — not an E2 result」（AP2-9）。
