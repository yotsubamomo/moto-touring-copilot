# Decision record — W-E2-BANK 的第一階段（不含預報的部分）提前進行

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-e2-bank-draft`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（CP-9、事件 274 之後，HEAD `4044e05`） |
| 依據 | `derivation-e2-stage2-data.md` 第 3.6～3.8 節、第 6 節、§11 CL-S2-1～CL-S2-11；SPEC-E2 BK-1～BK-7、OR-4、OR-5、CL-E2-13、CL-E2-21～24；CL-SRC-30；D-23（路線）、D-24（Profile）、D-25（研究用配速表的讀取與人工驗算值）、D-29（Q-LIC-1 (A)）；`experiments/freeze/FM-20261120-01.json`（`research_pace`：`research-01.json`，SHA-256 `221c3451…b48b5f`；`derived_segments`：`derived-public-01.json`，SHA-256 `648d894d…473912`）；E2D-2 已結案（run record 事件 255） |
| **結論** | 可以現在開始。W-E2-BANK 分成兩個 session、一次 audit；第一個 session 只做與預報與規劃日期無關的部分。不改變 accepted 語義；沒有給 acceptor 的問題；沒有 escalation |

## 1. 是否可以先做、做什麼

**可以。** 題目中只有規劃日期（F＋1 或 F＋2，CL-SRC-30 (2)）、絕對時刻、暮光終、預報與路況事件的日期依賴 W-E2-WX 的取得日 F；其他部分不依賴。依賴關係因此調整為：

| 部分 | 可以在 F 之前 | 說明 |
| --- | --- | --- |
| **W-E2-DATA-RUN 的 A 部分**：四條路線的凍結路線目錄（BK-6；E2D-2 的 `build_catalog`，整份站點快照，CL-S2-11） | 可以 | 不依賴預報或日期；寫到 `../e2-freeze-data/catalogs/`。之後的 B 部分（凍結資料檔）在 F 之後 |
| **W-E2-TOWN-RUN** | 可以（A 部分之後） | 只依賴路線目錄與鄉鎮快照；人工核對與 WX-1 的 `SegmentTowns` 照 CL-S2-1 |
| **W-E2-BANK 第一個 session**（本 record 第 2 節） | 可以（A 部分之後） | 見下 |
| W-E2-DATA-RUN 的 B 部分、W-E2-BANK 第二個 session | 不可以 | 依賴 F 與 W-E2-WX 的快照 |

W-E2-BANK 第一個 session 產出：

1. **`E2-PROFILE-v1.json`**（BK-1、BK-7）：D-24 的值（`tank_capacity_l` 17、`consumption_l_per_100km` 5.5、`reserve_pct` 20、`refuel_duration_min` 10、`default_break_interval_min` 90、`default_break_duration_min` 10、`start_anchor` `null`）。它是最後的檔，不是草稿。
2. **`experiments/e2/bank/ATTRIBUTION.md`**（D-29）：OpenStreetMap（© OpenStreetMap 貢獻者、ODbL、copyright 頁的連結，經 FOSSGIS 的 Valhalla 另加 fixthemap）、中央氣象署（`decision-20261128-doc-lic-qda.md` C-2 的三項）、中油加油站資料（站點快照的 `source`）、內政部國土測繪中心的鄉鎮界線（CL-WX-3 的 `source`）；列出 `experiments/e2/bank/` 中含由它們導出的內容的檔，並寫明這些檔中由 OpenStreetMap 導出的部分依 ODbL 提供。題庫與標準答案的檔尚未存在時，以「將包含」列出它們的 BK-1 檔名，第二個 session 再核對。
3. **題目的設計表**（寫在 W-E2-BANK 的 worklog，不是 BK-1 的檔）：12～15 題的每一題：`question_id`、路線（R1～R4 的 `route_id`）、`trip_type`、`scenario`、`weather_origin` 的計畫（`real`／`simulated`）、`start_fuel_pct`、出發與最晚抵達的**當日時刻**（不含日期）、預期的狀態與規則 1～4 的設計（規則 3 與依賴暮光終的部分標為「待 F」）、`bundle_id` 的對應；`N_weather_real`／`N_weather_sim` 的計畫與必備題（第 3.8 節 (2)）的對照；CL-E2-21～24、CL-E2-13 的逐條核對。Pilot 的 3 題（`E2-PILOT-v1.json`）也在這張表中設計。
4. **`hand_values` 的人工驗算**（第 3 節）：每題兩個秒數。
5. **模擬路況事件的設計**：哪些題有 `closure`／`control` 情境、事件屬於哪條路線與哪個檢查點區間；檔本身（含日期）在第二個 session 寫。

## 2. 是否 commit、放在哪裡

- `E2-PROFILE-v1.json` 與 `ATTRIBUTION.md`：放在 `experiments/e2/bank/`，以本機 commit 進 git（SA-1）；它們是最後的內容。
- 題目的設計表與人工驗算的過程：只在 W-E2-BANK 的 worklog（`docs/governance/records/worklog/<日期>-e2-bank.md`）中，以本機 commit 進 git；worklog 寫明它是設計，不是凍結的題庫。
- **不**在第一個 session 寫出 `E2-BANK-v1.json`、`E2-KEY-v1.json`、`E2-PILOT-v1.json`（BK-1 的名稱只用於最後的檔），也不寫任何「草稿」名稱的 JSON 到 `experiments/e2/bank/`，避免與凍結的檢查或之後的檔混淆。
- `../e2-freeze-data/` 下的檔照第 2 節的原則不進 git。

## 3. `hand_values` 的人工驗算

**可以在第一個 session 進行，條件如下。**

- **允許讀取的路徑只有兩個**（D-25）：`data/private/e1_freeze/frozen/research-01.json` 與 `data/private/e1_freeze/frozen/derived-public-01.json`。讀取之前，以 `contracts.freeze_manifest` 的函式核對兩者的規則 B 雜湊等於 `FM-20261120-01.json` 所記的值（`research_pace.sha256` `221c3451…b48b5f`、`derived_segments.sha256` `648d894d…473912`）；不符就停止並 route 至 DA。**不列出、不搜尋 `data/` 的任何目錄**，不讀其他任何檔，不讀 GPX 或保留行程。
- **輸入**：路線目錄（W-E2-DATA-RUN 的 A 部分）的各段長度與類別、研究用配速表、D-24 的 Profile 與預設休息；不需要日期或預報。BK-4：自出發到路線終點的保守與典型時間，不加油、依 Profile 的預設休息；每次加油停留另加 `refuel_duration_min`（設計中有加油的題，分開記）。
- **進 git 的只有**每題的兩個秒數（D-25）。配速表的任何值（類別的速度、停等比例、餘裕係數以外的數字）、行程代號與私有路徑以外的內容都**不寫**進 worklog、測試或回覆；worklog 記錄的是計算的方法與每題的結果。
- 計算以 repo 外 scratch 目錄中的程式進行（不放進 repo）；它不匯入 `pace`，以人工驗算的方式（獨立於產品）計算，使標準答案可以核對產品（OR-9 的同一精神）。

## 4. Lane 與 audit

W-E2-BANK 仍是**一個** Lightweight work item（`derivation-e2-stage2-data.md` 第 3.8 節），分成兩個 session，**audit 只在最後一次**（第二個 session 結束、所有 BK-1 的檔都寫出之後）。第一個 session 的 worklog 結束時寫明「第一個 session 完成，尚未 audit」。W-E2-DATA-RUN 的 A、B 兩部分也是同一個 work item 的兩個 session。

## 5. 缺口與 acceptor

| 缺口 | 處理 |
| --- | --- |
| 規劃日期與 F | 由 Orchestrator 決定 W-E2-WX 的取得日 F（最早 2026-11-30；規劃日期 F＋1、F＋2 必須在 2026-12-01～2027-01-31 之內）；F 決定之後第二個 session 才開始 |
| 規則 3 FAIL 的必備題 | 真實預報中可能沒有時間不變的 ≥70% 時段；照 CL-S2-10 以模擬預報出題（`N_weather_sim` ≤ 3） |
| `missing_dusk` 的情境 | 真實的暮光終表沒有缺值（22 縣市 × 62 日都有值），這種題只能以模擬的暮光終出題（CL-SRC-16 (4)，由 W-E2-DATA 標示）；它不計入 `N_weather_sim` |
| `low_fuel`、`missing_station_hours` 的情境 | 依路線目錄的加油站檢查點；路線上若沒有無營業時間的站，`missing_station_hours` 不能以真實的站出題，W-E2-BANK 記錄並改以其他必備題滿足 BK-3（BK-3 沒有要求每一種情境都出現）；不以修改站點快照的方式製造 |
| 詞彙檔 | `E2-VOCAB-v1.json` 已存在（W-E2-VOCAB）；題目文字中的地名必須都在其中（CL-E2-24 (1)），不足時停止並 route 至 DA（詞彙檔的修改需要 D-5 的審核） |
| 時間不變的核對（OR-4）、CL-SRC-30 的 `pop_for`、CL-S2-8、CL-S2-9 | 第二個 session |

**給 acceptor 的問題：沒有。** D-23～D-25、D-29 已涵蓋路線、Profile、私有檔的讀取與出處；規劃日期屬 Orchestrator 在 CL-SRC-30 之內的排程。

## 6. 給 Executor 的要點

- 只寫 `experiments/e2/bank/E2-PROFILE-v1.json`、`experiments/e2/bank/ATTRIBUTION.md` 與 W-E2-BANK 的 worklog；不修改 EF-6 的任何檔（`experiments/e2/*.py`、`src/moto_copilot/`）與 `E2-VOCAB-v1.json`。
- 私有檔只依第 3 節；不對名為 `data` 的路徑使用 ls、test、find、cat；有任何 cd 或路徑失敗就停止並回報。
- 用語依 SPEC-E2 與 root `CLAUDE.md`：`ETA_safe` 不是百分位數；模擬的資料不稱為真實；規則 3 的 ≥70% 不是官方警特報。
- 第一個 session 不需要網路、不呼叫任何 API。

Decision: W-E2-BANK 的第一個 session 可以現在開始（Profile、出處說明、題目的設計表、`hand_values` 的人工驗算、模擬事件的設計），在 W-E2-DATA-RUN 的 A 部分（路線目錄）與 W-E2-TOWN-RUN 之後；只有 Profile 與 `ATTRIBUTION.md` 以 BK-1 的位置進 git，設計表在 worklog；`hand_values` 只讀 D-25 的兩個明確路徑並先核對雜湊；一個 work item、最後一次 audit；沒有問題；沒有 escalation。
