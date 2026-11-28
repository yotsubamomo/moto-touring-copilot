# Decision record — W-E2-BANK 第一個 session 的 C-1、C-2、C-6 與 repo 外資料的 audit

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-e2-bank-s1-qda`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 278，HEAD `5c83d31`） |
| 依據 | W-E2-BANK 的 worklog `docs/governance/records/worklog/20261128-e2-bank.md`（`a4fdf39`）與檔 `d1d4860`；W-E2-TOWN-RUN（`e70fe62`）；SPEC-E2 BK-4 與 CL-E2-4（`hand_values` 的鍵：`safe_duration_s`、`typ_duration_s`、`safe_duration_norest_s`、`typ_duration_norest_s`）；D-25（`decision-20261127-acceptor-authorizations.md` §11）；`decision-20261128-e2-bank-draft.md` §3；SPEC-PLN AR-1、AR-2（`src/moto_copilot/planner/breaks.py`）；`derivation-e2-stage2-data.md` 第 2 節、CL-S2-1；`decision-20261128-doc-lic-qda.md` C-6（TI-LIC-PUBLIC）；Bindings m8（Reviewer 的順序 agy → Claude） |
| **結論** | C-1 需要 acceptor（Q-S2-7，附建議；D-19 不適用）；第二個 session 可以照常準備，但 `E2-KEY-v1.json` 在回答之前不 commit。C-2 現在沒有影響，記入 TI-LIC-PUBLIC。C-6 的讀法正確。repo 外資料的 audit 的讀取規則與合併如第 4 節。不改變 accepted 語義；沒有 escalation |

## 1. C-1：`hand_values` 的四個鍵

**事實**：BK-4 經 CL-E2-4 (1)（2026-11-27）之後，每題的 `hand_values` 有四個鍵：保守與典型的時間，以及不含休息的保守與典型的時間；`bank.py` 拒絕缺少任何一個的標準答案。D-25 的問題（本 DA 寫的 Q-S2-3）把它描述為「每題兩個秒數」，那是本 DA 的錯誤描述（沒有反映 CL-E2-4）；acceptor 接受的是那個描述。

**判斷**：兩個不含休息的值可以由已記錄的兩個值與公開的資料（Profile 的休息時間、每題的休息次數）算出，所以不帶來任何新的私有資訊，也符合 D-25 的保護（沒有配速表的值、行程代號、座標或日期）。但 D-25 的字面是「兩個秒數」，而私有資料的使用範圍屬 acceptor（RB-7）；本 DA 不擴大 acceptor 的授權。所以**需要 acceptor 的回答**，D-19 不適用。

**在回答之前**：第二個 session 可以照常進行（計算四個值、在記憶體中以 `bank.py` 與 `freeze_e2.py` 的凍結前檢查核對），但 `E2-KEY-v1.json` 與任何含不含休息的值的檔**不寫進 git**，worklog 也只記錄兩個值；四個值先放在 repo 外的 `../e2-freeze-data/bank-work/`。回答是 (A) 之後才寫入並 commit。

**問題 Q-S2-7（acceptor 才能回答：私有資料的使用範圍，RB-7；D-19 不代答）**

> D-25 授權每題的人工驗算值「兩個秒數」（保守與典型的行駛時間）進 git。題庫的格式另外需要每題兩個「不含休息」的時間（同一題的保守與典型時間各減去休息的時間）；它們可以由已授權的兩個秒數加上公開的 Profile 休息設定與每題的休息次數算出，不含任何配速表的值、行程代號、座標或日期。要怎麼處理？
> - (A) 授權：每題的四個秒數都進 git（兩個已授權的，加上兩個不含休息的）(Recommended)
> - (B) 不授權不含休息的兩個值進 git：標準答案改放在 repo 外、只記雜湊（與題庫格式 BK-1 不同，需要 DA 再 derive，第二階段會延後）
> - (C) 不授權：E2 的標準答案無法完成，第二階段不進行

## 2. C-2：由兩個值與路段長度推得各類別的配速

**現在沒有影響。** 推得各類別的實際配速需要各路段的類別與長度，而它們只在 repo 外的路線目錄中；進 git 的標準答案（`rule3_table` 有各段的累計距離，但沒有類別）與題庫沒有類別，所以只用 git 的內容不能推得。記入 **TI-LIC-PUBLIC** 的一條：若之後要公開路線目錄（或任何含各段類別與長度的資料），acceptor 決定時要同時考慮「它與標準答案的時間一起可以推得騎士各類別的配速」；E2 的報告不把各段的類別與長度和 `hand_values` 一起列出。

## 3. C-6：預設休息的讀法

**正確。** BK-4 的「依 Profile 的預設休息」指產品的 SPEC-PLN AR-1、AR-2（`planner/breaks.py`）：來回行程在折返點排一次預設休息，之後依行經順序累加典型騎乘時間，達到 `default_break_interval_min` 後在下一個可休息的檢查點排入。worklog 第 5 節以獨立於產品的程式依這兩條計算，與產品的定義一致。人工驗算的目的就是以同一個策略的定義獨立計算（OR-9），所以照 AR-1、AR-2 是正確的；不需要修改。

## 4. repo 外資料的 audit

**讀取的規則**（W-E2-DATA-RUN、W-E2-TOWN-RUN、之後的 W-E2-BANK 的 audit 適用）：

- Reviewer 可以**唯讀** `../e2-freeze-data/` 與 `../cwa-probe-raw/e2wx/`、`../cwa-probe-raw/run3/03-A-B0062-001.json`、`../src-boundary-raw/town-areas-20261128.json` 中為核對所需的檔：計算雜湊；以產品或 E2 的讀取函式在記憶體中讀入並執行 audit 的檢查（例如 `bank.bundle_violations`、`runner.check_weather`、`routes.towns.matches`、E2D-1 的重算）；讀取非地理的欄位（`route_id`、`catalog_version`、`seg_index`、`cum_length_m`、鄉鎮代號、旗標、計數、`origin`、Evidence）。
- **不得**印出、寫入 record 或複製任何座標、折線、地標的位置或原始回應的內容；record 只寫雜湊、計數、識別碼與逐項的成立／不成立。不得把這些檔複製到任何 git worktree 中（避免意外的 commit）。不讀 `data/`、`.env`。
- **Reviewer 的選擇**：agy 的 sandbox 不能讀 worktree 之外的路徑時，依 Bindings m8 的順序改用 Claude 的 Reviewer path（agy 對這個範圍不可用，照「不可用時立即替代」的規則）；不以把資料複製進 worktree 的方式讓 agy 讀取。

**合併**：W-E2-TOWN-RUN 與 W-E2-DATA-RUN（A、B 兩部分）在 B 部分完成之後**一起**做一次 audit（兩者的輸入與輸出都在 repo 外，核對互相依賴：鄉鎮紀錄與凍結資料檔的 `segment_towns` 依 CL-S2-1 比較）。W-E2-BANK 的 audit 另外做（第二個 session 之後）；它可以引用前者的 audit record。

## 5. 是否改變 accepted 語義；escalation

不改變：Q-S2-7 處理的是 D-25 的字面與題庫格式之間的落差，由 acceptor 決定；其他都是讀法與 audit 的規則。**Escalation：沒有。**

Decision: C-1 需要 acceptor 的回答 Q-S2-7（建議 (A)：四個秒數都進 git），在回答之前 `E2-KEY-v1.json` 不 commit；C-2 現在沒有影響，記入 TI-LIC-PUBLIC；C-6 照 AR-1、AR-2 是正確的；repo 外資料的 audit 可以唯讀、不印出座標，agy 不能讀時改用 Claude 的 Reviewer，W-E2-TOWN-RUN 與 W-E2-DATA-RUN 在 B 部分之後一起 audit；沒有 escalation。
