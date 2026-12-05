# Decision record — W-E2-DATA-RUN 的 B 部分之前：相同內容的 bundles 與兩個縣市的路線

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2-bundles-qda`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（W-E2-BANK 第二個 session 的第一段完成：worklog `20261128-e2-bank.md` 第 14 節，`bf74be1`；工作目錄的 `E2-BANK-v1.json` SHA-256 `b3c9b28d…9d68`） |
| 依據 | `experiments/e2/manifest.py`（`data_bundles` 只以 `bundle_id` 檢查重複；檔名是 `bundle-<bundle_id>.json`）；`experiments/e2/metrics.py`（以 SHA-256 的集合核對 `data_bundles`）；`experiments/e2/bank.py`（凍結資料檔含自己的 `bundle_id`，BK-5 的 `BUNDLE_KEYS`）；`experiments/e2_data/build_data.py`（`bundle` 只接受**一個**預報快照：`--forecast-real` 或 `--forecast-simulated`）；`src/moto_copilot/sources/forecast.py`（`merge` 只合併同一地點的 3 小時與 1 週；沒有合併不同縣市的函式）；W-E2-ROUTE 的紀錄（R4 `RS-6db51cb5d6` 經過嘉義縣與嘉義市）；`decision-20261129-e2-stage2-order.md` |
| **結論** | C-8：**保留設計**，不合併。另發現一個阻擋 R4 的缺口：E2D-2 不能為一條經過兩個縣市的路線組出一個預報快照——新增 **E2D-4**（E2D-2 的小擴充，有 audit）；R4 以外的 bundles 現在就可以建立。不改變 accepted 語義；沒有給 acceptor 的問題；沒有 escalation |

## 1. C-8：相同內容的 bundles

**保留設計（DB-01／DB-03、DB-04／DB-05、DB-10／DB-12 各自獨立）。** 理由：

- 每個凍結資料檔含它自己的 `bundle_id`（BK-5），所以兩個 ID 的檔的位元組不同、SHA-256 不同；凍結清單的 `data_bundles` 只以 `bundle_id` 檢查重複，`metrics.py` 以 SHA-256 的集合核對，兩者都不會拒絕或重複計數。
- 報告依題目計數（每題一個結果），不依 bundle 計數；一題一個 bundle 使每題的輸入可以各自追溯。
- 合併要修改已完成核對的題庫（`bundle_id`），沒有好處。

B 部分的 worklog 記錄：三對 bundles 除了 `bundle_id` 之外內容相同（以去掉 `bundle_id` 之後的正規化內容比較），作為設計的確認。

## 2. 新的缺口：經過兩個縣市的路線（R4）

R4 的 `SegmentTowns` 有嘉義縣與嘉義市的鄉鎮，而 W-E2-WX 的快照是每個縣市各一個；`build_data.py` 的 `bundle` 只接受一個快照，`sources.forecast` 也沒有合併不同縣市的函式（`merge` 是同一地點的 3 小時與 1 週）。以單一縣市的快照組出 R4 的 bundle，另一個縣市的路段會是 `AREA_UNMAPPED`，規則 3 是 UNKNOWN——與題目的設計（真實預報、`pop_for` 是 `OK`）不符，(c) 的 CL-SRC-30 核對會失敗。不得以手動編輯快照的方式合併。

**E2D-4（Lightweight，程式，independent audit，H-3、H-4）**

| 項目 | 內容 |
| --- | --- |
| 範圍 | `build_data.py` 的 `bundle` 接受同一種預報選項**重複**給定（每個縣市一個快照與它的 `--forecast-sha256`，順序對應）；兩個以上時，以 `sources.forecast` 的公開型別（`ForecastSnapshot` 與它的 `sources`、`locations`）組成一個聯集的快照：(1) 全部是同一個 `level`（`township`）、同一種 `origin`；(2) 鄉鎮代號互不重疊（有重疊就拒絕）；(3) `sources` 是各快照的 `sources` 的聯集，`locations` 是聯集，每個地點的時段原樣保留；(4) 以產品型別的檢查（`__post_init__` 等）建立——任何一項被產品拒絕就停止並 route 至 DA，不修改 `sources.forecast`；(5) `EV-FORECAST` 照常以 `make_forecast_evidence` 由聯集的快照建立（它列出每個來源）。只有一個快照時行為完全不變 |
| 檔 | `experiments/e2_data/build_data.py`、`tests/test_e2_data_build.py` |
| AC | (1) 合成的兩個縣市的快照組成的聯集，`pop_for` 對兩個縣市的鄉鎮都是 `OK`，結果與分別查詢相同。(2) 重疊的代號、不同的 `level`、不同的 `origin`、雜湊不符各被拒絕。(3) 只有一個快照時的輸出與現在位元相同。(4) 組出的 bundle 通過 `bank.bundle_violations`、BK-6 的重建比較與 `runner.check_weather`。(5) 不修改 EF-6 的任何檔 |
| 依賴 | 無 |
| 時點 | 與 B 部分的 R4 以外的 bundles 並行；R4 的 bundles 在 E2D-4 結案之後 |

W-E2-BANK 的 (c) 在 R4 的題目上以聯集的快照（或分別的縣市快照，結果相同）核對 CL-SRC-30 與 CL-S2-9。

## 3. B 部分的派工必須包含

1. `--questions` 是工作目錄的 `experiments/e2/bank/E2-BANK-v1.json`，`--questions-sha256` 是 `b3c9b28d…9d68`（完整的值取自 W-E2-BANK worklog 第 14 節）；建立之前再核對一次，不符就停止。
2. 真實預報：每條路線用它經過的縣市的 W-E2-WX 快照（`../e2-freeze-data/forecast/`）；R1、R2（南投縣）、R3（臺中市）現在就可以建立；**R4（嘉義縣與嘉義市）等 E2D-4**。模擬預報：Q11、Q12 用 (a) 的模擬快照（`../e2-freeze-data/forecast/sim/`），以 `--forecast-simulated`。
3. 暮光終：全部用 `../cwa-probe-raw/run3/03-A-B0062-001.json`（SHA-256 `b0ae13a2…89bf`），`--dusk-fetched-at` 用該紀錄的時刻；沒有模擬的暮光終（`decision-20261129-e2d3-sim-dusk-qda.md`）。
4. `--area-source` 用 CL-WX-3 的文字；`--areas` 是 `town-areas-20261128.json`（SHA-256 `4cb2270d…fb77`）；`--segment-towns` 是 W-E2-ROUTE 寫出的檔。
5. 每個 bundle 都通過 `bank.bundle_violations`、BK-6 的重建比較與 `runner.check_weather`（CL-S2-8 (2)）；worklog 逐個 `bundle_id` 記錄 SHA-256 與結果，並記錄第 1 節的三對比較。
6. C-13：模擬的回應只含路線上的鄉鎮與 12/1 的 8 個時段；`check_weather` 與 (c) 的 `pop_for` 若對任何規則 3 範圍內的路段得到 `AREA_UNMAPPED` 或 `OUT_OF_COVERAGE`（而不是設計中的結果），停止並交回 W-E2-BANK 修正模擬的回應（不在 B 部分修改它）。
7. C-9：只記錄；報告依 CL-S2-10 (6) 分開列出模擬題（真實預報在 12/1 的範圍內都是 0–39，規則 3 的 FAIL 與 UNKNOWN 只出現在模擬的 Q11、Q12）。
8. 不送出網路請求；不讀 `data/`、`.env`；不印出座標。

## 4. 是否改變 accepted 語義；escalation

不改變：C-8 是設計的確認；E2D-4 只讓資料工具能組出 BK-5 已允許的內容（一條路線的全部鄉鎮的預報），不修改 EF-6 或產品。**Escalation：沒有。**

Decision: C-8 保留三對內容相同的 bundles（各含自己的 `bundle_id`，不重複計數）；新的缺口——E2D-2 只接受一個預報快照，R4 經過兩個縣市——以 E2D-4（聯集的快照，有 audit）處理；B 部分的 R4 以外現在就可以進行；B 部分的派工依第 3 節；沒有問題；沒有 escalation。
