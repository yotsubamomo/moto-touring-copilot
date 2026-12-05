# Worklog — E2D-4：`bundle` 的多個縣市預報快照（暫停）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2D-4，`decision-20261129-e2-bundles-qda.md`（v1，commit `8f37a21`；SHA-256 `35d82249782f3a60bb489a6c2334cb779664df5a2f3d5062e6cb9e8cb8526d42`）第 2 節 |
| Lane | Lightweight，程式，必須有 independent audit（H-3、H-4） |
| Run | `run-20261127-oc1-run7.md`（事件 287；本 Executor 不修改 run record） |
| 角色 | Executor（`gov-executor`），agentId `a63e0537c3e95b2b6`（E2D-3 的同一個 Executor，續派）；沒有 bounded assignment、沒有其他 subagent |
| 起點 | branch `oc1-run7-e2`，HEAD `9ee3286` |
| 狀態 | **PAUSED**（Orchestrator 的暫停指示：acceptor 的用量上限）；暫停前已發現一個要 route 至 **Design Authority** 的阻擋（第 2 節） |
| 日期 | 2026-11-29（`+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` 第 4 節第 1 項）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 | 不涉及 | 沒有環境變數、憑證、請求或付費呼叫 |
| H-2 | 涉及 | `build_data.py` 決定含座標的凍結資料檔寫到哪裡（E2D-2 的判定照舊）；本次沒有寫出任何資料檔，沒有讀 `../e2-freeze-data/` |
| H-3 | 涉及 | E2 凍結輸入的預報快照與 `EV-FORECAST`（真實／模擬的標示、來源的列出） |
| H-4 | 涉及 | 聯集快照的拒絕條件（重疊、不同 `level`、不同 `origin`、雜湊與數目不符）；缺的縣市會使規則 3 UNKNOWN（`AREA_UNMAPPED`） |

## 1. 完成與未完成

- 完成：讀契約與 `src/moto_copilot/sources/forecast.py`（`ForecastSnapshot`、`merge`、`snapshot_from_json`）、`planner/rule3_provider.py`（`make_forecast_evidence`、`_check_snapshot`）、`experiments/e2/tools.py`（`weather_inputs` 以 `snapshot_from_json` 讀凍結的快照）、W-E2-WX worklog 第 8.7 節（每個縣市的快照是 `merge` 的結果，有 3 小時與 1 週兩個來源）。
- 完成：實作前的記憶體核對（第 2 節）。
- **未完成**：`build_data.py` 與測試**沒有任何修改**；AC (1)～(4)、三組測試、突變、實作 commit 都是 **NOT RUN**。

## 2. 發現：產品型別拒絕聯集（契約第 2 節 (4)：停止並 route 至 DA）

`ForecastSnapshot.__post_init__`（`forecast.py` 第 371～396 行）只接受 1 或 2 個 `sources`，2 個時必須是「3 小時，然後 12 小時」。以 scratchpad 的合成程式 `…/scratchpad/e2d4_union_probe.py`（SHA-256 `6f3fcb3b30b4365846a3d35bfaaf7fda92dc5519dcef46e9194f211cbfdf594f`；合成代號 `999…`，資料集代號只用嘉義縣 `F-D0047-029/031`、嘉義市 `F-D0047-057/059` 的格式）核對：

| 聯集 | 結果 |
| --- | --- |
| 兩個 `merge` 後的縣市快照（4 個來源） | `TypeError: ForecastSnapshot.sources must be a tuple of one or two ForecastSource` |
| 兩個縣市的 3 小時快照（2 個 3 小時來源） | `ValueError: a merged snapshot has a 3-hour source and then a 12-hour source` |

所以 R4（嘉義縣＋嘉義市）的聯集無法以公開型別建立；凍結的 `weather.snapshot` 也由 `snapshot_from_json`（同一個型別）讀回，不能以其他形式繞過。**Q-E2D4-1（給 DA）**：在不修改 EF-6 的前提下 R4 怎麼處理（例如改路線或不出 R4 的題、或另開修改 `sources.forecast` 的 work item）。Executor 沒有修改快照或產品。

## 3. 暫停時的檔案狀態

- `git status --short -- experiments/e2_data/build_data.py tests/test_e2_data_build.py`：**空**（兩個檔都沒有修改、沒有未提交的變更）。
- 只有本 worklog 以 record-only commit 提交。沒有 stage `experiments/e2/bank/` 下未追蹤的檔、run record 或 `docs/review/ui-delta-review-20261120.zip`。
- 私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0。沒有網路、API、LLM 或 GitHub 呼叫。

## 4. 續接的步驟

1. Orchestrator 把 Q-E2D4-1 交給 DA；等待裁決。
2. 若裁決仍要 E2D-4：依裁決的形式實作選項（重複的預報選項與逐一的 `--forecast-sha256`）、聯集、拒絕條件；單一快照的位元相同（對 `8f37a21` 版的輸出比較）；AC (1)～(4) 的測試；突變；執行 `tests/test_e2_data_build.py`、`test_e2_bank.py`、`test_e2_runner.py`；兩個 commit；本 worklog 續寫。
3. Independent audit 由 Orchestrator 派工（有程式變更時）。
