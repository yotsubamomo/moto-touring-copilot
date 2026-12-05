# Decision record — 預報快照的 `snapshot_at` 以整秒重新解析（Q-DR-1）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261129-e2-forecast-seconds`（v1） |
| 日期 | 2026-11-29 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（HEAD `e86c588`）；W-E2-DATA-RUN 的 worklog `20261128-e2-data-run.md` 第 10 節（B 部分 BLOCKED：真實預報的 bundles 被 `bank.bundle_violations` 拒絕，因為 `EV-FORECAST.snapshot_at` 含微秒） |
| 依據 | `decision-20261129-e2-wx-two-runs.md` 第 2 節（`fetched_at` 用各次執行的開始時刻；取得時刻是區間）；CL-SRC-27、CL-SRC-28 (4)；第一階段紀錄 R-S1、R-S2（`bank.py` 在 EF-6）；E2D-2 的「不修改產品函式的輸出」 |
| **結論** | 採用 (1)；由 W-E2-WX 的 Executor（續派）離線重新解析；不送出請求、不修改程式。不改變 accepted 語義；沒有給 acceptor 的問題；沒有 escalation |

## 1. 裁決

**(1) 重新解析，`fetched_at` 用各次執行的開始時刻捨去到整秒**（例如執行 1 的開始 `00:52:58.773548` → `2026-11-29T00:52:58+08:00`）。理由：捨去之後的時刻仍在 `decision-20261129-e2-wx-two-runs.md` 的取得區間的開頭（不晚於實際的開始），所以快照沒有宣稱比事實晚的取得時刻；暮光終的 `fetched_at` 也是整秒的執行開始，做法一致。(2) 會違反 E2D-2 不改產品輸出的規則；(3) 修改 EF-6，不屬 R-S2。

## 2. 指示（W-E2-WX，續派 `a0be80944e00f863f`）

1. 從 HEAD 以 `git -c core.autocrlf=false archive` 匯出 `src/`（CL-SRC-27），在記憶體中以**相同的原始回應**（`../cwa-probe-raw/e2wx/1/`、`/2/`，先核對它們的 SHA-256 等於 W-E2-WX worklog 的值）重做每個縣市的 `parse_forecast` 兩次與 `merge` 一次；唯一的不同是 `fetched_at` 是該次執行的開始時刻捨去到整秒。
2. 寫出新的快照檔到 `../e2-freeze-data/forecast/`，檔名加上可以區分的字尾（例如 `-s`），**不覆寫**舊檔；舊檔保留並在 worklog 記為「被取代（本 record）」。
3. worklog 新增一節：新舊快照的 SHA-256；除了 `snapshot_at`（與由它導出的欄位）之外內容相同的核對（地點數、時段數、每個時段的值相同）；12/1 的有值期間與 62／62 的 `pop_for` 結果重算一次（應與原紀錄相同）。
4. 不送出任何網路請求；不修改 `probe.py`、`sources/forecast.py`、`build_data.py` 或 `bank.py`；不印出座標。
5. 完成之後，W-E2-DATA-RUN 的 B 部分以新的快照（新的 SHA-256）建立真實預報的 bundles，其他照 `decision-20261129-e2-bundles-qda.md` 第 3 節與 `decision-20261129-e2d4-qda.md` 第 2 節。

## 3. 記錄

- **TI-E2-TIME-SECONDS**（owner DA，第二階段之後）：`experiments/e2/bank.py` 對時刻的格式（只接受整秒）比產品的 Schema（接受小數秒）嚴格；目前以整秒的輸入避免，之後若要統一，以 SPEC-E2 的新版本處理。第二階段之前不改。
- B 部分的匯出另外需要 `experiments/e2/*.py`：照記錄（同一 commit `8f37a21`，85 個檔都等於它們的 blob）即可，W-E2-DATA-RUN 的 audit 核對。

## 4. 是否改變 accepted 語義；escalation

不改變。**Escalation：沒有。**

Decision: 採 (1)——W-E2-WX 的 Executor 以相同的原始回應離線重新解析，`fetched_at` 是各次執行的開始時刻捨去到整秒，新快照另存、舊檔保留並記為被取代；之後 B 部分以新快照建立真實預報的 bundles；`bank.py` 的時刻格式記為 TI-E2-TIME-SECONDS；沒有 escalation。
