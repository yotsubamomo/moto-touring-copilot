# Decision record — Issue #41（APP-3）的 BLOCKED C-0、Q-2、Q-3 與 concerns C-1～C-5

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue41-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md` 事件 23），#41 的 Executor 回報 BLOCKED 之後、targeted correction 與 R1 之前；HEAD `9f4928a` |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-APP v1（`derivation-spec-app.md` §6.0 E-1、§6.2 範圍、§6.3、RS-4、RS-8、RS-12、RS-16、CL-APP-7） |
| 讀過的證據 | `docs/governance/records/worklog/issue-41.md` 第 5 節 D-1～D-16、第 12 節 C-0～C-5、Q-2、Q-3、第 13 節（APP-3 實作 commit `14858e8`，worklog commit `aa83ce3`）；`tests/test_app_page.py` 第 1030～1047 行（`test_ss8_idle_without_a_result_and_the_apptwo_result_place`）與第 1140～1162 行（`test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after`）；`src/moto_copilot/plan/display.py` 的 `fmt_minutes`（DF-2）；`derivation-spec-con.md` 的 DF-2、V-15；`src/moto_copilot/planner/run.py` 第 454～466 行（路線錯誤的結果 `evidence_rows=[]`）；`src/moto_copilot/planner/replan.py` 第 20～26 行（RP-3 可以排休息的檢查點）；`prototype/index.html` 中加油安排、採用的條件與卡片的單位寫法（「{n} 分」「休息 {n} 分鐘」）；`derivation-spec-app.md` 全文（含 §13 CL-APP-1～13） |
| **結論** | **C-0：比照 CL-APP-6，允許 APP-3 只改這兩個斷言**，使它們不再斷言 APP-2 的佔位（佔位依 §6.2 本來就由 APP-3 取代）；確切的改法與防護在第 2.1 節（CL-APP-14）。**Q-2**：種類無法由結果確定時顯示新的 DA 文字「檢查點（{checkpoint_id}）」；不需要後端的修改（CL-APP-15）。**Q-3、C-1**：DF-2 沒有有號的寫法；時間餘裕在介面上寫成「{n} 分」，負數寫成「-{n} 分」，n 是超過期限的分鐘數**無條件進位**（保守，不低估超過的時間）；休息安排加上「分鐘」；單位依 G3 原型（CL-APP-16）。**C-2～C-5**：確認，在契約內。APP-3 需要 targeted correction（R-41-1～R-41-4），之後照常 R1。不改變 accepted 語義、acceptor 已確認的文字或 G3；不重開已結案的 Spec 或 Ticket；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

C-0、Q-2、Q-3 是 Executor 回報的契約衝突與缺口，沒有 FA ruling 或 Reviewer finding（#41 還沒有 R1）。C-0 的原因是 APP-2 的測試寫定了 §6.2 明示為暫時的佔位，本 DA 在 CL-APP-6 之後沒有預先處理它；Q-2、Q-3 是 RS-12、RS-16 與 CL-APP-7 沒有寫到的情形。本 DA 沒有被推翻的先前決定。(D1) 不成立：各項都能由 §6.2 的原文、DF-2、G3 原型與 fail-closed／保守原則裁決（第 2 節）。

## 2. 裁決

### 2.1 C-0（BLOCKED）：APP-2 的兩個佔位斷言

**事實（獨立核對）。** §6.2 APP-2 的範圍寫明：「結果區以 APP-3 的函式名稱為介面，APP-2 先放只顯示 TX-APP-IDLE 的位置」；§6.3 APP-3 的範圍是「在 `page.py` 中把 APP-2 留下的結果區位置換成呼叫 `results.py`」。所以下面兩個斷言測的是**明示為暫時**的佔位行為：
- (a) `tests/test_app_page.py` 第 1045 行（`test_ss8_idle_without_a_result_and_the_apptwo_result_place` 的最後一行）：規劃之後兩個分頁的 `st.info` 仍只有 TX-APP-IDLE。APP-3 依 RS-4、RS-14 在 Trip Result 放入涵蓋比例的 `st.info` 與 TX-APP-WEATHER-NONE。
- (b) 同檔第 1160 行（`test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after` 的最後一行）：規劃之後**整頁**的 badge 只有 PG-3 的兩個。APP-3 依 RS-2、RS-3、RS-5 以 `st.badge` 顯示狀態、路線來源與資料快照的標籤。

兩個測試的其他斷言（規劃之前兩個分頁是 TX-APP-IDLE；沒有結果時標籤隨開關改變；規劃之後頁首依結果顯示「資料快照」與「模擬」）測的是 SS-8 與 PG-3 本身，仍然有效。

**裁決（CL-APP-14）。**
1. APP-3 可以在 `tests/test_app_page.py` **只改這兩行**（E-1 對它們例外）：
   - (a) 第 1045 行改為斷言規劃之後兩個分頁都**不再**含 TX-APP-IDLE：`assert T.TX_APP_IDLE not in in_tab(at, 0, "Info") and T.TX_APP_IDLE not in in_tab(at, 1, "Info")`。
   - (b) 第 1160 行改為只斷言頁首（PG-1 第 1 個位置，頁面上最先出現的兩個 badge）：`assert badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]`。
   - 等效的寫法（例如以頁首容器取代 `[:2]`）可以，條件是斷言的意思相同；該檔其他任何行不修改；函式名稱可以不改。
2. **防護**：(i) APP-3 的 diff 中 `tests/test_app_page.py` 只有這兩行的改動（R1 核對）；(ii) APP-3 自己的測試（`tests/test_app_results.py`）以示範情境證明規劃之後 Trip Result 依 RS-4 顯示結果、頁首之後的 badge 都是 RS-2、RS-3、RS-5 規定的標籤（沒有其他 badge），worklog 列出測試名稱；(iii) 修改後 `tests/test_app_page.py` 全數通過。
3. **Authority、是否重開 APP-2。** Authority 是 Design Authority（本 record；`tests/` 不在 RB-5）。**不重開 #40**：被改的是 §6.2 指定由 APP-3 取代的佔位的斷言，APP-2 的受審行為（SS-8、PG-3）與其他斷言不變；#40 R1 的 verdict 不受影響。這兩行的修改經 #41 的 R1 審查，並在 SPEC-APP 的 SIA 中涵蓋。

### 2.2 Q-2：休息安排中種類不明的檢查點

**事實。** BreakArrangement 只有 `after_checkpoint_id`；系統排入的休息（`origin` 是 `rider_profile`、`replan`）可以在 `waypoint`、`fuel_station` 或 `turnaround`（RP-3、AR-2）；沒有計畫加油的加油站與途經點不在任何 `fuel_plan.checkpoints` 中，PlanResult 也沒有路線目錄的檢查點清單。

**裁決（CL-APP-15）。**
1. **可以由結果確定種類的情形**（worklog D-8）照用：`route.turnaround_checkpoint_id` → 折返點；`purpose = refuel` → 加油站（RefuelStop 必定是 `fuel_station`）；任一候選的 `fuel_plan.checkpoints` 記錄了該檢查點的 `kind` → 那個種類；騎士自己的休息（`origin` 是 `free_text` 或 `clarification`）而且不是折返點 → 途經點（SPEC-001 4.1 規則第 2、5 項；BR-1 只把騎士的休息對到 `waypoint` 或 `turnaround`）。標籤由 `checkpoint_label(None, kind, checkpoint_id)` 組成。這些都是由結果欄位與已接受的規則推出的，不是猜測。
2. **其他情形**（無法確定種類）顯示新的 DA 文字 **TX-APP-CP-UNKNOWN「檢查點（{checkpoint_id}）」**，不猜種類，不只顯示裸的代號。
3. **不需要後端的修改。** 在結果中提供檢查點的種類（或名稱）會修改 Plan Schema 與 `planner`，屬新的 work item；它與 TI-APP-FUELNAME-1 同類，併入那一項（範圍改為「加油安排與休息安排的檢查點名稱與種類」），不是完成 OC-1 所必需。

### 2.3 Q-3 與 C-1：時間餘裕的負數與單位

**事實。** DF-2（SPEC-CON）：`fmt_minutes(seconds)` 是 ⌊seconds ÷ 60⌋，「負數是錯誤」；SPEC-CON 沒有有號時間長度的格式。V-15：`time_margin_s` ＝ ⌊`time_limit` − `eta_safe_end`⌋（秒，整數），保守抵達晚於期限的候選是負數。推薦候選（`plan`）的規則 1 不是 FAIL，所以它的餘裕不會是負數；負數只出現在全部候選的表格（RS-16）中 INFEASIBLE 的候選。G3 原型的卡片與候選表把時間餘裕寫成「{n} 分」，採用的條件把休息寫成「休息 {n} 分鐘」。

**裁決（CL-APP-16）。**
1. **時間餘裕**（RS-4 的卡片與 RS-16 的欄）：`time_margin_s` ≥ 0 → 「{fmt_minutes(time_margin_s)} 分」；`time_margin_s` ＜ 0 → 「-{fmt_minutes(−time_margin_s + 59)} 分」，也就是超過期限的分鐘數無條件進位（−117 秒 → 「-2 分」）；`None` → 「—」。理由：DF-2 對正數取下界，會少算餘裕，是保守的方向；對負數取絕對值的下界會少算超過的時間（−117 秒變成「-1」），是不保守的方向，所以負數取上界。`time_margin_s` 依 Schema 是整數，所以 −s＋59 的下界就是 |s| ÷ 60 的上界；介面只做格式化，不改任何值（DD-APP-4）。暫定的「"-" + `fmt_minutes`(絕對值)」不採用。
2. **單位**（C-1）：時間餘裕加「分」（上一點）；RS-12 休息安排的值改為「{checkpoint_label}：{fmt_minutes(duration_s)} 分鐘（休息）」或「（加油停留）」。這兩個單位字逐字取自 G3 原型。CL-APP-7 第 2.2 節的表中這兩處依本點讀。RS-4 AC(3) 的「卡片的值等於 `fmt_*` 的結果」依此讀成：數字部分等於 `fmt_*` 的結果。
3. 其他數值的單位不變（里程是 `fmt_km` 加 RS-3、RS-4 已寫的「公里」；時間是 `fmt_time`）。

### 2.4 C-2～C-5

- **C-2（RS-8 不顯示來源證據）：確認，不修改。** DELTA §7.3 寫共用版面「仍顯示採用的條件與**現有的**來源證據」。路線錯誤的結果由後端以 `evidence_rows=[]` 組成（`planner/run.py` 第 464 行），所以路線錯誤沒有現有的來源證據，RS-8 與 DELTA §7.3 的結果相同。之後後端若在路線錯誤中提供證據，屬 SPEC-APP 的修訂（顯示它）。
- **C-3（公路的進入端寫成「{name}（{entry_ref_id}）」）：確認為 v1 的暫定做法。** PlaceRef 沒有進入端的名稱；v1 沒有任何入口會產生公路目的地（示範沒有，正式入口不能規劃）。W-PLN-RREQ／G-KB 接上詞彙表時，由該 derivation 決定進入端名稱的來源（TI-APP-CONF-1 增列）。
- **C-4（非空的 `weather` fail closed）：確認**，在契約內；W-CON-WX 實作天氣表時取代 RS-14。
- **C-5（結果文字的 markdown 跳脫）：確認為 HOW**，在契約內；它使結果中的文字照原文顯示，不被解讀成格式或徽章。R1 照常審查。
- **D-11（「輪次」寫數字）、D-12、D-13**：在契約內。

## 3. 必要的 deltas

### 3.1 #41（APP-3）的 targeted correction

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-41-1 | CL-APP-14：`tests/test_app_page.py` 只改第 1045、1160 行的兩個斷言（第 2.1 節第 1 點），其他行不改；`tests/test_app_results.py` 加上第 2.1 節第 2 點 (ii) 的測試；worklog 列出測試名稱 | `tests/test_app_page.py`、`tests/test_app_results.py`；worklog |
| R-41-2 | CL-APP-15：種類不明的檢查點顯示 TX-APP-CP-UNKNOWN「檢查點（{checkpoint_id}）」（`texts.py` 只增加這個常數）；可以確定種類的四種情形照 D-8；測試：`replan-infeasible` 的系統休息顯示這個文字、四種可確定的情形各一例 | `app/mtc_app/results.py`、`texts.py`；`tests/test_app_results.py` |
| R-41-3 | CL-APP-16：RS-4 卡片與 RS-16 欄的時間餘裕依「{n} 分」「-{n} 分」（負數無條件進位）「—」；RS-12 休息安排加「分鐘」；測試：−117 秒 → 「-2 分」、−60 → 「-1 分」、−61 → 「-2 分」、0 → 「0 分」、479 → 「7 分」、`None` → 「—」；`replan-infeasible`、`replan-found` 的畫面沒有 TX-APP-INTERNAL | `app/mtc_app/results.py`、`texts.py`（若需要單位常數，只增加）；`tests/test_app_results.py` |
| R-41-4 | worklog：C-0、Q-2、Q-3、C-1～C-5 的處置引用本 record；full pytest 全數通過（E-1） | `docs/governance/records/worklog/issue-41.md` |

修改後依 E-1～E-9 重新驗證；#41 的 R1 審查包含 R-41-1 的兩行 diff。

### 3.2 之後的 Tickets（依 TI-CON-PLN-R29，放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-41-APP4-1 | APP-4 | 端到端逐一情境時，`replan-infeasible`、`replan-found` 的全部候選表顯示負的時間餘裕（CL-APP-16）而且沒有 TX-APP-INTERNAL；系統排入的休息依 CL-APP-15 標示；頁首之後的 badge 只有 RS-2、RS-3、RS-5 規定的標籤 |

## 4. Clarifications（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-14～CL-APP-16，內容如第 2.1～2.3 節。TI-APP-FUELNAME-1 的範圍擴大為「加油安排與休息安排的檢查點名稱與種類」；TI-APP-CONF-1 增列公路進入端名稱的來源（C-3）。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 不變）；CL-APP-14～CL-APP-16 是 SPEC-APP 內部的設計與釐清（治理 §5.3 第 2 類）。
- **不改變 acceptor 已確認的文字或 G3 Frozen Baseline**：「分」「分鐘」逐字取自 G3 原型（原型不修改）；新的 (DA) 文字只有 TX-APP-CP-UNKNOWN 與負數餘裕的寫法。
- **不改變 SPEC-CON 的 DF-2**：介面以 DF-2 的函式格式化，負數的寫法是介面層的組合，不修改 `plan.display`。
- **不重開已結案的 Spec 或 Ticket**：#40 的受審行為與 verdict 不變（第 2.1 節第 3 點）；Run 4 的 Spec 不涉及。
- **不需要 acceptor**；**Escalation：沒有**（第 1 節）；**不觸及 FM-6**。

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git rev-parse --short HEAD`（`9f4928a`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；限定在 `docs/`、`tests/`、`src/`、`prototype/` 的搜尋與閱讀。沒有執行 pytest（本 record 沒有修改程式）。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、API 或 LLM 請求；沒有修改程式、測試、worklog、run record 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (C-0, Q-2, Q-3, C-1～C-5): C-0 允許 APP-3 只改 `tests/test_app_page.py` 兩個佔位斷言（規劃之後分頁不再是 TX-APP-IDLE；只看頁首的兩個 badge），不重開 #40；Q-2 種類不明時顯示「檢查點（{checkpoint_id}）」，不改後端；Q-3 時間餘裕寫成「{n} 分」、負數「-{n} 分」（超過的分鐘數無條件進位）；休息加「分鐘」（G3 的單位）；C-2～C-5 確認；APP-3 需要 R-41-1～R-41-4；不改變 accepted 語義、已確認的文字、G3 或 DF-2；不需要 acceptor；沒有 escalation。
