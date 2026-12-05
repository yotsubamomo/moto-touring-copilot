# Decision record — 第二階段剩下的資料工作的順序與界線

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2-stage2-order`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 283，HEAD `67513df`） |
| 依據 | W-E2-WX 的 worklog `20261129-e2-wx.md`（`e4a9c1b`：8 個請求都成功；四個縣市的 3 小時資料有值的期間是 2026-11-29T00:00～12-03T00:00；2026-12-01 整天在其中，62／62 個鄉鎮的 `pop_for` 是 `OK`）；`experiments/e2_data/build_data.py`（E2D-2：`bundle` 的參數 `--questions`、`--forecast-real`／`--forecast-simulated`、`--road-events`、`--dusk-reply`；**暮光終只由氣象署的回應以 `dusk_for_route` 建立，沒有模擬暮光終的選項**）；`derivation-e2-stage2-data.md` 第 3.6～3.8 節、CL-S2-8～CL-S2-10；`decision-20261128-e2-bank-draft.md`；`decision-20261128-e2-bank-s1-qda.md`（第 1、4 節）；`decision-20261129-e2-wx-fetch-day.md`；D-30（Q-S2-7 (A)） |
| **結論** | 順序：W-E2-BANK 第二個 session 的第一段 ∥ **E2D-3**（新：模擬暮光終的選項）→ W-E2-DATA-RUN 的 B 部分 → W-E2-BANK 第二個 session 的第二段 → audits → W-E2-FREEZE。BK-1 的檔在第二段的檢查全部通過之後**一起** commit。不改變 accepted 語義；沒有給 acceptor 的問題；沒有 escalation |

## 1. 順序與每一段的產出

| 步驟 | 內容 | 寫在哪裡 | commit |
| --- | --- | --- | --- |
| **(a) W-E2-BANK 第二個 session 的第一段** | (1) `experiments/e2/bank/E2-BANK-v1.json`（BK-2；所有題的 `plan_date` 是 2026-12-01；`bundle_id` 照第一個 session 的設計）。(2) 模擬路況事件的情境檔 `experiments/e2/bank/road-events-E2-*.json`（SRC-3 的格式，`simulated`，日期 2026-12-01）。(3) **模擬預報**（Q11、Q12；CL-S2-10）：手寫依氣象署鄉鎮預報格式的合成回應檔，放在 `../e2-freeze-data/forecast/sim/`；以 CL-SRC-27 的做法載入 `sources.forecast`，`parse_forecast`（與需要時 `merge`）後寫出快照到同一目錄；worklog 記錄合成檔與快照的 SHA-256。(4) **模擬暮光終**（Q10）：只在題目的設計中寫明它是哪一種不可用（`SOURCE_ERROR` 或 `NO_SOURCE`）；凍結資料檔由 E2D-3 的選項建立 | (1)(2) 在工作目錄中，(3) 在 repo 外 | **不 commit**（第二段的檢查之後一起 commit）；worklog 照常 commit |
| **E2D-3**（新，與 (a) 並行） | E2D-2 加一個選項：`bundle` 的 `--dusk-simulated-unavailable <SOURCE_ERROR\|NO_SOURCE>`，與 `--dusk-reply` 互斥；建立 TL-1 的不可用形式（`civil_dusk` 是 `null`、`unknown_class` 是給定的值、Evidence 是 `None`，SRC-5 的規則），凍結資料檔中 `dusk` 的 `origin` 是 `simulated`（BK-5、NFR5）；其他行為不變 | `experiments/e2_data/build_data.py`、`tests/test_e2_data_build.py` | Executor 的本機 commit；**independent audit**（H-3），結案之後才進行 (b) |
| **(b) W-E2-DATA-RUN 的 B 部分** | 以 E2D-2／E2D-3 對每個 `bundle_id` 建立凍結資料檔到 `../e2-freeze-data/bundles/`：真實預報用 W-E2-WX 的快照（`--forecast-real`），Q11、Q12 用 (a)(3) 的模擬快照（`--forecast-simulated`），Q10 用 `--dusk-simulated-unavailable`，其他題用 `../cwa-probe-raw/run3/03-A-B0062-001.json`（`--dusk-fetched-at` 用該紀錄的時刻）；`--questions` 是 (a)(1) 的工作目錄中的檔（記錄它的 SHA-256）；`--area-source` 用 CL-WX-3 的文字。每個檔都通過 `bank.bundle_violations`、BK-6 的重建比較與 `runner.check_weather`（CL-S2-8 (2)） | repo 外 | worklog |
| **(c) W-E2-BANK 第二個 session 的第二段** | `E2-KEY-v1.json`（BK-4；`hand_values` 的四個鍵都寫入，D-30）、`E2-PILOT-v1.json`；核對：OR-4（時間不變）、CL-SRC-30 的逐題 `pop_for`、CL-S2-8 (3) 的 `check_weather`、CL-S2-9（`rule3_table.forecast` 與凍結的快照逐筆相同）、CL-S2-1（逐題的鄉鎮一致；W-E2-TOWN-RUN 是 0 個不一致）、CL-S2-10 的用語、BK-3、BK-5、`bank.py` 的檢查與 `freeze_e2.py` 的凍結前檢查（在記憶體中，寫到 `experiments/e2/freeze/` 之外）、第 3.8 節 (7) 的過去日期的合成檢查；`ATTRIBUTION.md` 依實際的檔更新「將包含」的清單 | `experiments/e2/bank/` | **全部的 BK-1 檔與情境檔一起本機 commit**（只在全部檢查通過之後）；worklog |

**(c) 若修改了 (b) 讀過的任何欄位**（`bundle_id`、`route_id`、`plan_date`、`scenario`、`weather_origin` 或情境檔），受影響的凍結資料檔要以 (b) 的做法重建，worklog 記錄新舊的 SHA-256；commit 的 `E2-BANK-v1.json` 必須等於最後一次 (b) 所記錄的 SHA-256。

**(a) 與 (c) 是同一個 work item（W-E2-BANK）的兩段**，可以由同一個 Executor 在 (b) 之後續派，或由新的 Executor 依 worklog 接續；audit 只有一次，在 (c) 之後。

## 2. audits

- **W-E2-WX** 與 W-E2-TOWN-RUN、W-E2-DATA-RUN（A、B）**一起**以 Claude 的 Reviewer path 做一次 audit（`decision-20261128-e2-bank-s1-qda.md` 第 4 節的讀取規則），在 (b) 之後。W-E2-WX 的部分核對：8 個請求、每個一次、沒有重試；原始回應的雜湊與摘要一致；取得時刻的區間（`decision-20261129-e2-wx-two-runs.md` 第 2 節）；四個合併的快照與有值的期間；「2026-12-01 整天在期間內、62／62 是 `OK`」以 `pop_for` 重算；H-1：摘要與 worklog 中沒有授權碼。
- **E2D-3** 自己的 audit（agy 可以，因為它是 repo 內的程式與合成測試）。
- **W-E2-BANK** 的 audit 在 (c) 之後（Claude 的 Reviewer path，因為要讀 repo 外的凍結資料檔）；可以引用前一項的 audit record。

## 3. D-30 的效果

確認：D-30（Q-S2-7 (A)）授權每題的四個秒數進 git。`decision-20261128-e2-bank-s1-qda.md` 第 1 節的「回答之前不 commit」與 `decision-20261129-e2-wx-fetch-day.md` 第 2 節最後一句由 D-30 解除；`E2-KEY-v1.json` 在 (c) 照常寫入四個鍵。配速表的值、行程代號、座標與日期仍不寫入。

## 4. 之後

W-E2-FREEZE（SPEC-E2 §8.3；acceptor；commit 依 SA-1）在三個 audit 都結案之後：CL-S2-8 (4) 的 `check_weather`、R-S7、R-S9 的核對；任何一項不成立就不 commit，route 至 DA。

## 5. 是否改變 accepted 語義；escalation

不改變：E2D-3 只是讓 E2D-2 能產出 BK-5 已允許的模擬暮光終（CL-SRC-16 (4)）；其他是順序與讀法。**Escalation：沒有。**

Decision: (a) W-E2-BANK 第二段的第一部分寫出題庫、情境檔與模擬預報（不 commit）∥ E2D-3（模擬暮光終的選項，有 audit）→ (b) W-E2-DATA-RUN 的 B 部分 → (c) 標準答案、Pilot 與全部的核對，之後一起 commit；W-E2-WX 與 W-E2-TOWN-RUN、W-E2-DATA-RUN 一起以 Claude 的 Reviewer path audit；D-30 解除標準答案的等待；沒有問題；沒有 escalation。
