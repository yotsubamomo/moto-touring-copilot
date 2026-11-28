# Decision record — W-E2-WX 以兩次 `probe.py` 執行取得，與取得時刻的記錄方式

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2-wx-two-runs`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（HEAD `d68e0d9`，約 00:55） |
| 依據 | W-E2-WX 的 worklog `docs/governance/records/worklog/20261129-e2-wx.md`（`d68e0d9`，BLOCKED，0 個請求）；`derivation-e2-stage2-data.md` 第 3.4 節（「每個請求一次、不重試」「上限 10 個」）；`experiments/cwa_probe/probe.py` 的 `MAX_REQUESTS = 6`（SRC-2 AC(2)）；CL-SRC-28 (4)；CL-SRC-26；`decision-20261129-e2-wx-fetch-day.md`；W-SRC-PROBE-2 的 worklog `20261128-src-probe-2.md` 第 5、11 節（`fetched_at` 以該次執行記錄的開始時間代替） |
| **結論** | C-1 確認 (A)；C-2：每次執行的開始與結束（外部記錄）加上每個原始回應檔的寫入時刻，滿足 CL-SRC-28 (4)；不修改 `probe.py`。不改變 accepted 語義；沒有 escalation |

## 1. C-1：兩次執行

**確認 (A)。** 第 3.4 節只要求每個請求一次、不重試、最多 10 個；「一次執行送出全部 8 個」是派工的寫法，不是契約。`probe.py` 每次最多 6 個請求（已審查的上限），所以分成兩次、各 4 個：

| 執行 | 請求（各一次） | 原始回應（新建、空的目錄） | 摘要 |
| --- | --- | --- | --- |
| 1 | 南投縣 `F-D0047-021`、`F-D0047-023`；臺中市 `F-D0047-073`、`F-D0047-075` | `../cwa-probe-raw/e2wx/1/` | `experiments/cwa_probe/results/probe-20261129-e2wx-1.json` |
| 2 | 嘉義縣 `F-D0047-029`、`F-D0047-031`；嘉義市 `F-D0047-057`、`F-D0047-059` | `../cwa-probe-raw/e2wx/2/` | `experiments/cwa_probe/results/probe-20261129-e2wx-2.json` |

每個請求的寫法照 CL-SRC-19 (3)：`ElementName` 篩選降雨機率（3 天的是 `3小時降雨機率`，1 週的是 `12小時降雨機率`），不給 `LocationName`、`limit`、`offset`。兩次之間不重送任何請求；第 1 次中任何一個請求被拒絕或失敗時，不在第 2 次補送它（CL-SRC-8 的規則），該縣市照 CL-SRC-26 停止並 route 至 DA，其他縣市照常。合計 8 個請求，在第 3.4 節的上限 10 之內，屬 D-3。資料集代號取自 `derivation-spec-src.md` CL-SRC-19 (2) 的表（W-SRC-APIDOC worklog 第 3.3 節），Executor 送出前逐一核對。

## 2. C-2：取得時刻

**滿足 CL-SRC-28 (4)，不修改 `probe.py`。** CL-SRC-28 (4) 要的是知道兩種資料集各在什麼時刻取得，以理解合併後的涵蓋與空檔；它不要求秒級的精確。所以記錄：

1. 每次執行的**開始與結束時刻**（以外部的指令在執行前後記錄，`+08:00`）。
2. 每個原始回應檔的**寫入時刻**（檔案系統的修改時間，`probe.py` 在收到回應後寫入，所以它是「不早於收到的時刻」的上界）；只記錄時刻，不讀出內容。
3. `probe.py` 的請求順序（摘要中的順序）。

三者合起來，每個回應的取得時刻落在「該次執行的開始」與「該回應檔的寫入時刻」之間；worklog 以這個區間記錄每個回應。解析時的 `fetched_at` 照 W-SRC-PROBE-2 的先例用**該次執行的開始時刻**（兩次執行各用自己的）；它只影響快照的 `snapshot_at`，不影響成敗與計數。worklog 寫明這是區間，不是逐一回應的精確時刻。

`probe.py` 的修改（例如保存 `fetched_at`）不在這裡進行；若之後需要，記為它自己的 work item。

## 3. 給 W-E2-WX 的執行指示（取代派工中「一次執行」的寫法）

1. F＝2026-11-29；所有題目的 `plan_date` 只用 2026-12-01（`decision-20261129-e2-wx-fetch-day.md`）。
2. 建立兩個新的、空的目錄 `../cwa-probe-raw/e2wx/1/`、`../cwa-probe-raw/e2wx/2/`（建立前不存在；不在任何 git repository 之內）。
3. 記錄時刻 → 執行 1（第 1 節的 4 個請求）→ 記錄時刻；記錄時刻 → 執行 2 → 記錄時刻。授權碼依 D-14 的變數，只放在 header；不印出、不寫檔。
4. 記錄第 2 節的三項；摘要照 `probe.py` 寫到上表的兩個路徑；原始回應不進 git。
5. 離線：以 CL-SRC-27 的做法（HEAD 的 `git -c core.autocrlf=false archive` 匯出）載入 `sources.forecast`，每個縣市 `parse_forecast` 兩次、`merge` 一次，寫出快照到 `../e2-freeze-data/forecast/`；被拒絕時照 CL-SRC-26。
6. worklog 另記錄每個縣市的 3 小時資料有值的期間，以及 2026-12-01 00:00～24:00 是否整天在其中（`decision-20261129-e2-wx-fetch-day.md` 第 2 節第 3 項）。
7. 不送出其他任何請求。

## 4. 是否改變 accepted 語義；escalation

不改變：請求的總數、每個請求一次、不重試、主機與授權都與第 3.4 節相同；取得時刻的記錄方式是 CL-SRC-28 (4) 的讀法。**Escalation：沒有。**

Decision: C-1 確認以兩次 `probe.py` 執行、各 4 個請求（南投縣＋臺中市、嘉義縣＋嘉義市），各用新的原始目錄與摘要，合計 8 個、不重試；C-2 以每次執行的開始與結束加上每個原始回應檔的寫入時刻記錄取得時刻的區間，滿足 CL-SRC-28 (4)，`fetched_at` 用各次執行的開始時刻，不修改 `probe.py`；沒有 escalation。
