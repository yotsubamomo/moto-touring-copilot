# Decision record — 模擬暮光終（Q10）的形式：不出這一題，E2D-3 取消

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2d3-sim-dusk-qda`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（HEAD `21a00e8`） |
| 依據 | E2D-3 的 worklog `docs/governance/records/worklog/20261129-e2d3-sim-dusk.md`（`21a00e8`，BLOCKED，沒有修改程式）：凍結的 `experiments/e2/bank.py`（EF-6）的 `_dusk_violations` 拒絕沒有模擬 Evidence 的 `simulated` 項目；SRC-5 與 SPEC-001 4.6（暮光終不可用時沒有 Evidence）；`planner/evaluate.py` 規則 1 在有 Evidence 時引用 `EV-DUSK`；SPEC-E2 BK-3（`N_total` 12～15；`N_weather_sim` ≤ 3；預期可行與 `INFEASIBLE` 各至少一題；有來回行程時「範圍內有提醒」與「範圍內缺預報」兩種必備題）；`decision-20261129-e2-stage2-order.md`；root `CLAUDE.md` 的誠信規則（模擬的不稱為真實） |
| **結論** | **不出 `missing_dusk` 的題（Q10）**；E2D-3 取消，不修改任何程式；不改變 accepted 語義；沒有給 acceptor 的問題；沒有 escalation |

## 1. 三個選項為什麼都不採用

- **(B) `origin` 是 `real`、沒有 Evidence**：把模擬的條件標成真實，違反「模擬的不稱為真實」（NFR5、CL-S2-10 的揭露原則）。不採用。
- **(A) `origin` 是 `simulated`、帶模擬的 `EV-DUSK`**：與 SRC-5、SPEC-001 4.6「不可用時沒有可引用的來源」矛盾，而且會使 A3 的規則 1 在一個沒有來源的情境中引用 `EV-DUSK`，標準答案與 Oracle 也要另外處理這個引用。為了一題而在不可用的值上加一個 Evidence，與產品的語義不一致。不採用。
- **(C) 修改 `bank.py`**：它在 EF-6 中；這不是 D-9 項目，也不是錯誤（它的檢查是 NFR5 的正確要求），所以不屬 R-S2。不採用。

## 2. 裁決：不出 Q10

- **BK-3 不要求 `missing_dusk`**：它要求的是題數（12～15）、`N_weather_sim` ≤ 3、預期可行與 `INFEASIBLE` 各至少一題，以及來回行程的兩種規則 3 必備題；`missing_dusk` 是可以選的情境之一（`SCENARIOS`）。
- **題數**：Q10 是真實預報的題（不計入 `N_weather_sim`）。拿掉之後 `N_total` 14、`N_weather_real` 12（仍 ≥ 9，G2-8）、`N_weather_sim` 2；其他條件不受影響。W-E2-BANK 可以（不是必須）以一題**完全使用真實資料**的題取代它，條件是它通過第一個 session 的設計規則與 (c) 的全部核對；取代題的 `scenario` 不得含 `missing_dusk`，也不得需要模擬的暮光終。
- **E2D-3 取消**：不需要模擬暮光終的選項；`build_data.py` 不修改。E2D-3 的 worklog 以「取消（本 record）」結束，不需要 audit（沒有程式變更）。
- **揭露**：E2 的報告與 DOC-8 的限制寫明：「真實的暮光終表在題目的日期沒有缺值，而凍結資料的格式要求模擬的項目帶有模擬的來源，所以 E2 沒有『暮光終不可用』的題；資料缺漏時的 UNKNOWN 只以預報的缺漏（`missing_forecast`）測試，加油站營業時間不明的題因路線上沒有這種站而沒有出」（後半句是第一個 session 已記錄的事實）。

## 3. 給 W-E2-BANK 的轉達（第二個 session 的第一段）

1. 從工作目錄中的 `E2-BANK-v1.json` 刪除 Q10（或以第 2 節條件下的真實資料題取代，`question_id` 可以沿用 `Q10`）；題目的編號不要求連續以外的調整（BK-2 的 `Q[0-9]{2}` 照舊）。
2. 若 Q10 有對應的 `bundle_id`，取消它（或改為取代題的 bundle）；`road-events-E2-*.json` 中與 Q10 有關的檔一併移除。
3. 題目設計表（worklog）更新：`N_total`、`N_weather_real`、`N_weather_sim`、預期可行與 `INFEASIBLE` 的數目，以及 BK-3 的核對；記錄本 record 的引用。
4. Pilot 的題（`E2-PILOT-v1.json`）若有 `missing_dusk`，同樣處理。
5. 其餘照 `decision-20261129-e2-stage2-order.md`；W-E2-DATA-RUN 的 B 部分不再等待 E2D-3，(a) 完成之後即可進行。

## 4. 是否改變 accepted 語義；escalation

不改變：SPEC-E2 的格式與檢查、SRC-5 的語義、EF-6 都不變；只是不使用一個可選的情境。沒有給 acceptor 的問題（BK-3 與 D-23～D-30 都不要求這一題）。**Escalation：沒有。**

Decision: 不出 `missing_dusk` 的題（Q10）——(A) 與 SRC-5 的語義矛盾、(B) 把模擬標成真實、(C) 修改凍結的 `bank.py` 不屬 R-S2；BK-3 不要求它；`N_total` 14（或以真實資料的題取代為 15）、`N_weather_real` 12；E2D-3 取消，W-E2-DATA-RUN 的 B 部分不再等待它；報告揭露沒有暮光終不可用的題；沒有問題；沒有 escalation。
