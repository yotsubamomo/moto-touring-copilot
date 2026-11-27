# Decision record — OBS-NC-1～OBS-NC-3 的處置（SPEC-E2 v1；CL-E2-3～CL-E2-5）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-e2-obs-nc-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping，不是 escalation。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 6（HEAD `be17497`，branch `oc1-run7-e2`） |
| 處理的事項 | `decision-20261127-e2-number-consistency-qda.md`（commit `8701a50`）第 7 節的 OBS-NC-1、OBS-NC-2、OBS-NC-3。該 record 的 CL-E2-2 不重新裁決；SPEC-E2 的其他決定也不重新裁決 |
| 所屬 Spec | SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`；本 record 之前的 SHA-256 `5e1c3217…70df`）。三項裁決都是 clarification（治理 §5.3 第 2 類），追加為該檔第 14 節的 CL-E2-3～CL-E2-5；既有文字沒有改動 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 基準 | `git diff --stat 222666a..be17497 -- src app tests experiments DESIGN.md README.md docs/spec pyproject.toml` 為空；`experiments/e2/` 不存在 |

## 0. 結論

| OBS | 處置 | 改變的 AC |
| --- | --- | --- |
| OBS-NC-1 | **Clarification CL-E2-3**：A3 的 `civil_dusk_at` 一律是 `null`；A3 的 `rule_results`、`unknown_items` 的來源與對應寫定 | E2-7 AC(7)、E2-5 AC(9)、E2-1 AC(3) |
| OBS-NC-2 | **Clarification CL-E2-4**：標準答案另記不含任何休息的時間；規則 1 的預期值必須在「沒有休息」與「預設休息」之間都相同，否則凍結時拒絕該題 | E2-2 AC 新增 (8)、E2-4 AC(6) 與 AC(1) |
| OBS-NC-3 | **Clarification CL-E2-5**：不新增 Oracle 事實；Valid Plan Yield 與 Oracle 違規率旁加一段固定的揭露 | E2-1 AC(3)、E2-5 AC(9) |

沒有 E-DA/D1：三項都能以下列證據裁決。不需要 acceptor 的決定；新增 A-14，只供知悉。E2-1～E2-7 仍然 implementation-ready（Issue 建立後）。

## 1. 自行核對的事實（HEAD `be17497`；只讀原始碼，沒有執行）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | PlanResult 的候選有 `departure_time`、`eta_typ_end`、`eta_safe_end`、`time_limit`、`time_margin_s`、`plan_status`、`rule_results`（規則 1–4，恰 4 筆）、`fuel_plan`、`weather`（最多 0 筆）；**沒有暮光終的欄位** | `src/moto_copilot/plan/schema.py` 第 242～254 行（CANDIDATE） |
| F-2 | `time_limit` 是規則 1 的時間限制：主程式以注入的 `inp.dusk.civil_dusk` 與 `latest_arrival` 計算規則 1，`time_limit` 取規則 1 的結果；暮光終的值沒有另外輸出 | `src/moto_copilot/planner/evaluate.py` 第 668～690 行 |
| F-3 | 不可行報告有 `representative`（`plan_id` 或 `null`），指向一個候選 | `plan/schema.py` 第 298～301 行 |
| F-4 | 規則 1 的 UNKNOWN 只在取不到暮光終、而且保守估計沒有超過期限時成立；規則 2 的 UNKNOWN 是缺油箱容量、平均油耗或計畫加油站的營業時間；規則 3 的 UNKNOWN 是範圍內有路段沒有降雨機率；規則 4 的 UNKNOWN 是沒有事件來源 | `DESIGN.md` §4.2 規則表 |
| F-5 | 休息不是固定的：`rest_policy`（`default`／`none`）由 UNDERSTAND 決定，`default` 才套用預設休息；重新規劃可以 `remove_break`、`change_break_duration`（1～600 分鐘）來源為 `rider_profile` 或 `replan` 的休息，也可以 `add_break` | `planner/understand.py` 第 400、449 行；`planner/replan.py` 第 24～26、99～100、318～327 行 |
| F-6 | 配速表沒有依時刻變化的項目：同一組休息與加油停留下，自出發到終點的時間與出發時刻無關；增加休息或加油停留只會使抵達變晚 | `DESIGN.md` §6.1；SPEC-E2 OR-5 的同一前提 |
| F-7 | `DESIGN.md` §6.3：模擬情境題的 Oracle 依據是情境設定的條件（出發油量、封路事件、最晚抵達終點時間、缺漏的資料項目）；「模擬情境題只檢查限制是否被滿足。模擬情境中的時間不是實測值」 | `DESIGN.md` §6.3 題庫表與 Oracle 一節 |
| F-8 | CL-E2-2 的 NC-D2 已寫明出發與抵達時間的數值沒有被任何指標評估、OF-2～OF-4 用的是答案自己寫的時間；R-6、R-7 與不採用表把「以 `hand_values` 對照抵達時間」排除在數字一致率之外 | `decision-20261127-e2-number-consistency-qda.md` 第 3.3、4、4.1 節 |

## 2. OBS-NC-1 → CL-E2-3

**問題。** EA-3 列出 A3 要複製的項目，沒有 `civil_dusk_at`；AP2-3、OF-7、CL-E2-2 都讀這個欄位。另外 EA-3 的「UNKNOWN 的規則與項目」沒有寫定 `unknown_items` 由哪些規則結果得到，不可行報告時也沒有寫欄位的來源；AP2-3 對任何 `outcome` 都判定。

**裁決。** (1) A3 的 `civil_dusk_at` 一律是 `null`。EA-3 只複製 PlanResult 的內容（F-1：沒有暮光終欄位）；不從 `time_limit`、規則 1 的理由文字或注入的 TL-1／凍結資料檔重建。(2) `rule_results` 取自來源候選：`outcome = plan` 時是推薦計畫，`refusal`（不可行報告）時是 `representative` 指向的候選；`representative` 是 `null` 時 `rule_results` 四項都是 `null`。(3) `unknown_items` ＝來源候選中結果為 UNKNOWN 的規則依固定對應得到的項目：規則 1 → `dusk`、規則 2 → `station_hours`、規則 3 → `forecast`、規則 4 → `road_events`；沒有來源候選時是空清單。E2 的 Profile 的油箱容量與平均油耗不得是 `null`（BK-7），所以規則 2 的 UNKNOWN 只來自營業時間。(4) 其他 EA-3 的複製項目不變；`no_answer` 的投影不變。

**理由。** 把注入的暮光終寫進 A3 的答案，等於把輸入當成輸出，A3 的數字一致率會恆為一致，反而違反 EA-3 的「只複製，不重算」；由 `time_limit` 推回暮光終只在它小於期限時可行，而且是推算。依 CL-E2-2 的 NC-3、NC-4，A3 的答案都是 `no_answer_value`，數字一致率在 A3 一律是「不適用」——CL-E2-2 第 3.3 節末段已預見這個結果，所以不改 CL-E2-2，只加一句揭露。OF-7 對 A3 永遠不違反，這是正確的：A3 沒有寫出暮光終。規則與項目的對應依 F-4 是一一的。

**對 AC 的改變。**
- **E2-7 AC(7)** 改為：「EA-3：A3 的推薦計畫狀態原樣出現在 EA-1；不可行報告是 `refusal`；追問是 `no_answer`（`clarification`），Runner 不回覆。A3 的 `civil_dusk_at` 一律是 `null`；`rule_results` 與 `unknown_items` 依 CL-E2-3 取自推薦候選或代表候選，`representative` 為 `null` 時 `rule_results` 都是 `null`、`unknown_items` 是空清單。以合成案例證明：暮光終缺漏而保守估計沒有超過期限時 `unknown_items` 含 `dusk`、暮光終已知時不含；營業時間缺漏時含 `station_hours`；沒有路況來源時含 `road_events`；不可行報告時欄位取自代表候選。」
- **E2-5 AC(9)** 增加：揭露 **D-A3-1**（見下）出現在 Markdown 結果表的數字一致率列旁與 JSON 的說明欄位。
- **E2-1 AC(3)** 增加：計畫寫明 D-A3-1。
- **D-A3-1 的內容**：「A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。」

## 3. OBS-NC-2 → CL-E2-4

**問題。** `hand_values`（BK-4）是「不加油、依 Profile 的預設休息」的時間，OR-5 用它核對規則 1 的預期值。產品可以不排、移除或縮短預設休息（F-5），A1、A2 的休息也沒有限制。題目的時間若落在「有預設休息時趕不上、沒有休息時趕得上」之間，標準答案會是規則 1 FAIL、預期 `INFEASIBLE`，而一份合法地移除了休息的計畫會被 OF-1 記為違規。

**裁決。** (1) `hand_values` 另記 `safe_duration_norest_s`、`typ_duration_norest_s`：沒有任何休息、不加油時，自出發到路線終點的保守與典型時間；兩者必須分別不大於 `safe_duration_s`、`typ_duration_s`。(2) 令 L ＝ min（暮光終，`latest_arrival`）（暮光終未知時是 `latest_arrival`），k ＝ OR-5 判定規則 2 所用的加油安排中最少的停留次數（規則 2 是 FAIL 時 k ＝ 0），R ＝ k ×`refuel_duration_min`。OR-5 對規則 1 的核對改為：暮光終已知時，`expected_rules[1]` 是 PASS 當且僅當 `earliest_departure + safe_duration_s + R` ≤ L，是 FAIL 當且僅當 `earliest_departure + safe_duration_norest_s + R` > L；暮光終未知時，UNKNOWN 當且僅當 `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`，FAIL 當且僅當 `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`。(3) 兩個條件都不成立的題目（結果取決於休息的安排）在凍結時拒絕，與跨時段題的處理相同（OR-4）。(4) 題目依然不含騎士指定的休息（BK-3）。

**理由。** 依 F-6，增加休息只會使抵達變晚，所以「沒有休息」是任何合法安排的下界、「預設休息」之下能通過就表示存在通過的安排；兩端結果相同時，預期值與休息的選擇無關。這是 OR-4 時間不變原則對休息的同一種處理，不改變任何指標的定義，也不改變 OF-1。它只影響題目的撰寫（W-E2-BANK）與凍結時的核對，不影響 E2-1～E2-7 以合成資料完成。人工驗算值仍需要研究用配速表（既有的 B-E2-9，不是新的 acceptor 事項）。

**對 AC 的改變。**
- **E2-2** 新增 **AC(8)**：「`hand_values` 缺 `safe_duration_norest_s` 或 `typ_duration_norest_s`、不是正整數秒、或大於對應的預設休息值時被拒絕。」
- **E2-4 AC(6)** 的「規則 1 與人工值不符」依 CL-E2-4 第 (2) 項判定，另增加：「結果取決於休息安排的題目（沒有休息時通過、有預設休息時不通過）被報出，凍結停止；恰等於 L 屬於通過的一側；加油停留 k 次時兩個界都加上 k 次的加油時間。」
- **E2-4 AC(1)**：OR-8 的確認案例增加一個取決於休息安排的案例（預期：拒絕）。
- E2-3 的 AC 不變（EM-9 已規定 OR-5 不一致時在寫出任何檔案之前停止）。

## 4. OBS-NC-3 → CL-E2-5

**問題。** OF-3、OF-4 以答案自己寫的 `arrival_end_safe_at` 判定，v1 沒有任何指標核對這個時間本身。A1 寫出偏早的抵達時間時，不會因此被記為違規。

**裁決。** (1) **不新增 Oracle 事實**；OR-2 與 Valid Plan Yield、Oracle 違規率的定義不變。(2) 分析計畫與每一份結果表，在 Valid Plan Yield 與 Oracle 違規率旁加揭露 **VP-D1**：「模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。」

**理由。** 依 F-7，`DESIGN.md` §6.3 把模擬情境題的 Oracle 事實定為情境設定的條件，並規定「只檢查限制是否被滿足」、模擬情境中的時間不是實測值；把抵達時間是否可以達成加成 Oracle 事實，是改變 §6.3 對模擬情境題的 Oracle 範圍，不是在它留下的空間中選擇。依 F-8，這也會使 CL-E2-2 的 NC-D2（「沒有被任何指標評估」）不再成立，而本次派工不重開 CL-E2-2。現有證據因此只支持一種做法：照實揭露。這不是 E-DA/D1：另一個方案不在已接受的範圍內，證據可以裁決。CL-E2-4 的 `safe_duration_norest_s` 在技術上提供了一個不取決於休息的下界；要不要用它加一條檢查，屬於範圍的選擇，列為 A-14（只供知悉）。

**對 AC 的改變。**
- **E2-1 AC(3)** 增加：計畫寫明 VP-D1。
- **E2-5 AC(9)** 增加：VP-D1 出現在三張表的 Valid Plan Yield 與 Oracle 違規率旁（Markdown）與 JSON 的說明欄位。
- E2-4、E2-7 的 AC 不變（E2-7 AC(1) 的結果表依 E2-5 自然含 VP-D1、D-A3-1）。

## 5. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-E2-3 是 EA-3 的讀法；CL-E2-4 是題目的撰寫條件與凍結時的核對，與 OR-4 同一原則；CL-E2-5 只加揭露。`DESIGN.md` §6.3 的指標、Oracle 的範圍與 H2 都不變；CL-E2-2 與 SPEC-E2 的其他決定不變。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、AB-11）。
- **Acceptor：不需要決定。** 新增 **A-14**（只供知悉，不需要回覆即生效）：「E2 v1 的 Valid Plan Yield 與 Oracle 違規率，在 A1、A2 上是以答案自己寫的時間判定是否滿足限制，報告會照實寫明（CL-E2-5）。若要另外檢查抵達時間是否可以達成（例如不早於沒有休息時的最短時間），那會改變 `DESIGN.md` §6.3 對模擬情境題的 Oracle 範圍與 CL-E2-2 的揭露，須在題庫凍結之前由專題負責人指示，屬 SPEC-E2 的新版本。」
- **Escalation：沒有。** E-DA/D1 不成立（各節的理由）；E-DA/D2 不成立：本 DA 先前的決定沒有被 FA ruling 或 Reviewer finding 推翻；三項 OBS 是 escalated DA 的觀察，不是推翻。
- **Implementation readiness：** E2-1～E2-7 仍然 implementation-ready（Issue 建立後）；E2-7 開始之前需要的 clarification（OBS-NC-1）由 CL-E2-3 提供。Issue 內文與派工 pack：E2-1、E2-5 附 CL-E2-3、CL-E2-5；E2-2、E2-4 附 CL-E2-4；E2-7 附 CL-E2-3。
- **受影響的 work items**：W-E2-BANK（CL-E2-4 的撰寫條件與兩個新的人工驗算值）；W-DOC-FINAL（TI-E2-DOC 另含 VP-D1、D-A3-1 的文件同步）。既有 evidence 沒有影響：`src/`、`tests/`、`experiments/`、FM-6、`E1-AP-v1`、`FM-20261120-01` 都沒有觸及。

## 6. 執行紀錄

讀過：`decision-20261127-e2-number-consistency-qda.md` 全文；`derivation-spec-e2.md` 第 14 節與 EA-1～EA-3、BK-3～BK-7、OR-2～OR-8、AP2-3、AP2-9、第 6 節；`plan/schema.py` 第 236～301 行與 `dusk`、`time_limit`、`evidence` 的各行；`planner/evaluate.py`、`planner/assemble.py` 中 `dusk`、`time_limit` 的各行；`planner/understand.py` 中 `rest_policy` 的各行；`planner/replan.py` 中休息變更的各行與常數。搜尋只在 `src/moto_copilot/`。執行：`git log`、`git status --short`、`sha256sum` 與 `git ls-files --eol`（`derivation-spec-e2.md`）。沒有執行 pytest 或任何腳本。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有執行 `experiments/`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、`DESIGN.md`、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只 stage 本 record 與 `derivation-spec-e2.md`，在 topic branch 作本機 commit，不 push。

Decision: OBS-NC-1 → CL-E2-3（A3 的 `civil_dusk_at` 一律 `null`；`rule_results`／`unknown_items` 取自推薦或代表候選，規則 1–4 對應 `dusk`／`station_hours`／`forecast`／`road_events`）；OBS-NC-2 → CL-E2-4（`hand_values` 另記沒有休息的時間；規則 1 的預期值在沒有休息與預設休息之間必須相同，否則凍結時拒絕）；OBS-NC-3 → CL-E2-5（不新增 Oracle 事實，加揭露 VP-D1）；不改變 accepted 語義；沒有 escalation；A-14 只供知悉；E2-1～E2-7 仍 implementation-ready。
