# W-CWA-REFRESH：重新取得氣象署預報與暮光終（2026-12-15）

## 1. 契約（派工者）

- **來源**：D-93（acceptor 的指示與 D-19 的採用）；相關的 D-91（PR #109 的 HG-8）、D-92（以真實資料演練正式入口）。
- **lane**：Lightweight，一個 execution unit。照 W-LIVE-4 Phase L4-B 第 1～3 步（`docs/governance/records/decisions/derivation-w-live-4.md` §9.3）的同一方式重做一次，日期換成 G = 20261215；不呼叫 Anthropic、不啟動 Streamlit。
- **目的**：12/05 取得的預報快照只涵蓋到 12/11 左右，所以 12/15 以後的規劃日期天氣全部 UNKNOWN。重新取得之後，12/16 的規劃有真實的預報與暮光終。
- **氣象署請求**（各一次、不重試，只連 `opendata.cwa.gov.tw`；授權碼只由 `probe.py` 的 `load_key` 從 `.env` 讀 `CWA_API_KEY`）：
  - `F-D0047-021;ElementName=3小時降雨機率`
  - `F-D0047-023;ElementName=12小時降雨機率`
  - `A-B0062-001;Date=2026-12-16`
- **寫入**（全部是新檔，以「已存在就拒絕」寫入）：
  - repo 外：`../cwa-probe-raw/live5-20261215/`（原始回應）；`../live2-data/scripts/*live5*.py`；`../live2-data/logs/live5-*`；`../live2-data/forecast/live5-forecast-20261215-F-D0047-021-023.json`；`../live2-data/dusk/live5-dusk-20261215.json`；`../live2-data/config-live5-ready-20261215.json`；`../live2-data/config-live5-b-20261215.json`（`config-live4-b-20261205.json` 換掉預報與暮光終的路徑，`planner.cap_usd` 5.00，`reference` 不變）。
  - 進 git：`experiments/cwa_probe/results/probe-20261215-live5.json`（結構摘要，不含授權碼與預報值）與本 worklog。
- **核對**：`level` 是 `township`；3 小時資料涵蓋 2026-12-16 06:00～21:00；暮光終表含南投縣的 2026-12-16；授權碼掃描命中 0；`config-live5-ready` 的 `readiness()` 恰好是 `('planner',)`。任一不成立就停止並回報，不重試。
- **存取等級**：沿用 `derivation-w-live-4.md` §8.3；`data/` 與 `.env` 一律不碰（`.env` 只由 `probe.load_key` 與產品讀）；W-LIVE-4 以前的 evidence、預報、暮光終與原始回應不碰。
- **不做**：產品的修改（D-93 第 2 項：Snapshot Mode 關閉時即時抓氣象署資料，列為報告後的候選工作）；push、PR（RB-1）。
- **Audit**：H-1（`probe.py` 讀授權碼）涉及，但工具與做法和 W-LIVE-4 相同、已審查，沒有新的程式進產品；本 work item 是報告前的資料更新，不是實驗或 evidence。是否補 independent audit 由 acceptor 決定，預設不做。
