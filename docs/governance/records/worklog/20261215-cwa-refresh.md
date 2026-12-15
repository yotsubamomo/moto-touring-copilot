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

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-93 派工）；Lightweight，一個 execution unit。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 `subagents/agent-<agentId>.jsonl` 的全部 assistant 訊息核對 (model, effort) 由派工者在採用本回報之前進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：本 session 的 Bash 工具無法執行（harness 回報 set-up 超過 Windows 的長度限制），與 W-LIVE-4 相同改以 PowerShell 工具執行；需要 log 的步驟以 PowerShell 呼叫 Git 的 `bash.exe -c`（工作目錄是 repo 根目錄，沒有 `cd`），以 `set -o noclobber` 把標準輸出與錯誤以「已存在就拒絕」寫進 `../live2-data/logs/live5-b-20261215/`。程式一律以 `PYTHONUTF8=1 .venv/Scripts/python.exe -I -X utf8 …` 執行。

## 3. 第 0 步：前置

| 項目 | 結果 |
| --- | --- |
| `git rev-parse HEAD` | `54de7b83052769e440196492b350f02149b41120`（branch `cwa-refresh-20261215`） |
| `git rev-parse HEAD:src HEAD:app` | `66c65bd977cff12c0ddb6509d7d481fa9b0a1989`（與 W-LIVE-4 Phase L4-B 相同）、`ef14db8a8aa3a61fcabafe1085841dcbc0bbe0d2`（W-LIVE-4 之後 `app/` 有變更；本項只用 `src/` 的產品程式，契約沒有「程式等於 B4」的條件，照實記錄） |
| `git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit` | exit 1（同上，`app/` 等在 B4 之後有變更；只記錄，不是本項的停止條件） |
| `git status --porcelain -- src app tests .streamlit experiments` | 空 |
| 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **0** |
| 環境中的 `ANTHROPIC_API_KEY`、`CWA_API_KEY`（只看是否存在） | 都不存在（CWA 授權碼由 `probe.load_key` 從 `.env` 讀取） |
| 新路徑（第 1 步之前，以明確路徑做存在檢查） | 11 個全部不存在；`../cwa-probe-raw/`、`../live2-data/forecast/`、`dusk/`、`logs/` 存在 |

## 4. 新的輔助程式（`../live2-data/scripts/`，都是新檔）

| 程式 | 來源 | bytes | SHA-256 | 與來源的行數差異（+／−，`git diff --no-index --numstat`） |
| --- | --- | --- | --- | --- |
| `run_probe-live5.py` | `run_probe-live4.py` | 3,312 | `f200b0e71efed51c926735ad83133bfe6eca1e999529320287d5beb6dac7f15d` | +11／−11 |
| `parse_cwa-live5.py` | `parse_cwa-live4.py` | 10,416 | `8c177e0dbe724aee4555a4da5355a53ec728e44c00dedf406120fd5988f9222d` | +68／−48 |
| `build_b_config-live5.py` | `build_b_config-live4.py` | 3,790 | `80b9b9baeb5de7ffd9c4a61599fdad3f59e150cbc23410ccdaecdbd75ea3cd61` | +24／−11 |
| `check_ready_b-live5.py` | `check_ready_b-live4.py` | 4,249 | `ade79444643b3d64dd35fd3946f57f796448f6eb42f5a9bcb1f2900aefea31c0` | +9／−9 |

差異的摘要：

- **`run_probe-live5.py`**：只改說明文字與名稱樣式（`../cwa-probe-raw/live5-<G>/`、`logs/live5-b-<G>/`、`probe-<G>-live5.json`、`live5-b1-<G>-*`）。請求清單、單次執行、「已存在就停止」、以 `x` 模式寫 log 都不變。
- **`parse_cwa-live5.py`**：
  - 名稱樣式改為 `live5`。
  - 涵蓋核對依 D-93：停止條件只有 G+1 的 06:00～21:00。W-LIVE-4 的 G+2 涵蓋核對是 S-E2 的需要，本項沒有這個情境，所以改為只記錄、不停止。
  - 金鑰掃描的 log 範圍只列本項自己的 `logs/live5-b-<G>/`。W-LIVE-4 的 `logs/live4-a/` 在本項是 L0，已移除。
  - 掃描段落抽成函式 `key_scan`，並新增 `--scan-only [額外檔案 …]`：只重做掃描，不解析、不寫檔。用途是在全部 log 寫完之後再掃一次，並把 worklog 納入掃描。
  - 解析、合併、寫檔、讀回、雜湊與輸出限制都不變。
- **`build_b_config-live5.py`**：
  - 名稱樣式改為 `live5`，輸出檔名必須含 `live5`。
  - 新增一項核對：給定 cap 時，與 `config-live4-b-20261205.json` 比較，除了 `forecast`、`dusk`、`planner.cap_usd` 以外全部相同，`planner.reference` 也相同。不成立時 exit 1。
- **`check_ready_b-live5.py`**：只改說明文字與程式名稱字串。§8.1 的明確清單（18 個檔，L1-h）、socket 封鎖、不傳 `env_file` 都不變。

照用或其他程式：沒有。`hash_check-live4.py` 與 W-LIVE-4 的其他程式都沒有執行。

## 5. 第 1 步：氣象署（`run_probe-live5.py`）

- 指令（repo 根目錄）：`.venv/Scripts/python.exe -I -X utf8 ../live2-data/scripts/run_probe-live5.py . 2026-12-15`。它以參數清單呼叫一次 `probe.py`：
  - `--key-env-name CWA_API_KEY`
  - 3 個請求：`F-D0047-021;ElementName=3小時降雨機率`、`F-D0047-023;ElementName=12小時降雨機率`、`A-B0062-001;Date=2026-12-16`
  - `--raw-dir ../cwa-probe-raw/live5-20261215`：wrapper 在執行前建立這個空資料夾
  - `--summary-out experiments/cwa_probe/results/probe-20261215-live5.json`
- **T0 ＝ 2026-12-15T23:29:42+08:00**；結束 23:29:44。
- 結果：`probe.py` exit **0**；**3 planned、3 sent、沒有停止、3 個都是 `ok`**；只執行一次，沒有重試；只連 `opendata.cwa.gov.tw`（`probe.py` 的固定主機）。
- 原始回應：`../cwa-probe-raw/live5-20261215/` 共 3 個檔。

| 請求 | 狀態 | 回應 bytes | 回應 SHA-256 |
| --- | --- | --- | --- |
| `F-D0047-021`（3 小時降雨機率） | ok | 58,501 | `83f6c53728f123d87b28c1e42f9ded9d718f4c395132e2eddcbd6179b85df629` |
| `F-D0047-023`（12 小時降雨機率） | ok | 29,379 | `94e417465d3fd339c0cec44edb8461f28d101a5fb724f4a13617f48a48bc597f` |
| `A-B0062-001`（`Date` ＝ 2026-12-16） | ok | 6,086 | `76ba2af1bbea7ed512d5ba4a70f60b6ad85b24e81148721fdd1fc9c8cc5548f1` |

- 結構摘要 `experiments/cwa_probe/results/probe-20261215-live5.json`（**進 git**）：7,814 bytes，`25e55db13c032760f64061feac6efaffc9a51b5a5d2ae5ad2f0ba6f59ea97642`。不含授權碼與預報數值。

## 6. 第 2 步：離線解析（`parse_cwa-live5.py`，socket 封鎖）

指令：`.venv/Scripts/python.exe -I -X utf8 ../live2-data/scripts/parse_cwa-live5.py . 2026-12-15`；exit 0。

| 核對 | 結果 |
| --- | --- |
| 摘要的元素名稱、請求數、每個原始回應的 SHA-256 與 bytes 等於摘要 | OK |
| `level` | **`township`**；13 個地點；來源 `F-D0047-021`、`F-D0047-023` |
| 3 小時資料（合併後） | 2026-12-16T00:00～2026-12-20T00:00，416 個時段 |
| 12 小時資料（合併後） | 2026-12-20T06:00～2026-12-23T06:00，78 個時段 |
| **G+1（2026-12-16）06:00～21:00 的 3 小時涵蓋** | **13／13（OK）** |
| G+2（2026-12-17）06:00～21:00 的 3 小時涵蓋（只記錄） | 13／13 |
| G+9（2026-12-24）06:00～21:00 的涵蓋（只記錄） | 3 小時 0／13；合併後 0／13 |
| 暮光終表 | 22 個縣市，每個縣市 1 天；**南投縣的 2026-12-16 有可用的值（OK）**；日期只有 2026-12-16 |
| 預報快照 `../live2-data/forecast/live5-forecast-20261215-F-D0047-021-023.json` | 99,074 bytes，`d9759efdd7f642213db33effbb4a72b0e4211a937af0146e29473abcd4f72640`，讀回相等 |
| 暮光終表 `../live2-data/dusk/live5-dusk-20261215.json` | 4,169 bytes，`ede030bbd54a1171c475019380f9f0ad3bc6bf8a67243c0113cba34b1fe13f1a`，讀回相等 |
| 授權碼掃描（`probe.load_key`，只輸出命中數；摘要、快照、暮光終表與 `logs/live5-b-20261215/` 當時的檔） | 8 個檔，命中 **0** |

`fetched_at` ＝ T0。第 8 節記錄全部 log 寫完之後的再一次掃描。

## 7. 第 3 步：就緒（不花錢）與設定檔

- **ready 設定檔**：`build_b_config-live5.py . 20261215 config-live5-ready-20261215.json null` 寫出 `../live2-data/config-live5-ready-20261215.json`。
  - 569 bytes，`aef84878e1d3e01015822c88ada0a70158373148d7631e32036abb08fc641e10`。
  - `load_config` OK；除了 G 的預報與暮光終路徑，其他鍵都等於 `config-a0.json`；`planner` 是 null；兩個資料檔都存在。
  - 這一步的 exit code 沒有取得：同一個 `bash -c` 字串中的 `echo` 含空白，被 PowerShell 5.1 的參數傳遞拆開，只有這個程式執行，後面的就緒核對沒有執行。程式印出的三個旗標都是 True，依程式邏輯等於 exit 0。
  - 就緒核對以另一次呼叫執行，沒有重跑本程式。
- **就緒核對**：`check_ready_b-live5.py . config-live5-ready-20261215.json planner`，socket 封鎖，不傳 `env_file`；exit 0。
  - **`readiness()` ＝ `('planner',)`，恰好等於期望**。
  - `pace_version` 是 `user-01`；知識庫 10 個條目。
  - `moto_copilot` 的模組全部來自主 checkout 的 `src`。
  - `live_routing` 是 True：產品的既有屬性，Snapshot Mode 關閉時路線請求會以 live 送出，見 D-92。
  - §8.1 的 `../live2-data` 檔（明確清單 18 個）前後相同。
- **`../live2-data/config-live5-b-20261215.json`**：`build_b_config-live5.py . 20261215 config-live5-b-20261215.json 5.00`；exit 0。
  - 683 bytes，**`1b3cd0c75137d3e8a3e3ed6a3e7e96a47f97fb14f12eba74062f8d3563730d46`**。
  - `planner` ＝ `{"cap_usd": 5.0, "reference": "docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md"}`。
  - 與 `config-live4-b-20261205.json`（`cap_usd` 0.8）相比，只有 `forecast`、`dusk`、`planner.cap_usd` 不同（程式核對 True）。
  - `load_config` OK，`planner` 已設定。

## 8. log、輸出與授權碼掃描

`../live2-data/logs/live5-b-20261215/` 中的檔：

| 檔 | bytes | SHA-256 |
| --- | --- | --- |
| `live5-b1-20261215-t0.txt` | 27 | `520e13d7f4d39c0b782b283a007d8d27e2e16deedac24624d541703dcc47b23b` |
| `live5-b1-20261215-run_probe.log` | 122 | `af8176e0e5957905f0f4abafc4e6e575f6ca9aedbd557bdd06b102bb1f2ee1b8` |
| `live5-b1-20261215-probe-stdout.txt` | 8,112 | `f625d37dce392b14b6d5e34d8a96403643accecbd31dbc309cbe1b86f5b2e63d` |
| `live5-b1-20261215-probe-stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `live5-b2-20261215-parse_cwa.log` | 2,140 | `1f9e2242dd12d844fb9ebb33b8b367a2a2b4b508b205c88d390105629b2fca02` |
| `live5-b3-20261215-config-ready.log` | 480 | `0182a5cfc75325740cceb9fbfe05349d629582f83d690e70b49dbf50b97b92d1` |
| `live5-b3-20261215-ready.log` | 281 | `56d241c982939ddee73c1361cfa8a76947b472e61ece56e95fae6fffb2dee272` |
| `live5-b4-20261215-config-b.log` | 585 | `608f9f33e36d30d20f05405e27aa4d99bdcecd27a340fb531b910009ca51a7a8` |

全部 log 寫完之後的掃描：`parse_cwa-live5.py . 2026-12-15 --scan-only <本 worklog>`。對象是摘要、快照、暮光終表、`logs/live5-b-20261215/` 的全部檔與本 worklog（定稿前的版本）。
- 結果：exit 0，**13 個檔，命中 0**。
- log 是 `live5-b5-20261215-scan-only-1.log`，掃描時它自己是空檔，也算在 13 個檔之內。
- 本句是掃描之後加上的；加上之後的定稿沒有再掃描，只多了本句的說明文字與掃描結果。

## 9. 結果、沒有做的事與狀態

- 第 1～3 步的核對全部成立；沒有觸發停止條件；氣象署只請求一次，沒有重試，也沒有診斷用的請求。
- **沒有做**：
  - 沒有呼叫 Anthropic，沒有啟動 Streamlit，沒有修改 `src/`、`app/`、`tests/`。
  - 沒有讀取、列出或搜尋 `data/`。`check_ready_b-live5.py` 的 `load_backend` 讀取 `data/private/profile/` 是產品程式的讀取，與 W-LIVE-4 相同（D-57、D-65）。
  - `.env` 只由 `probe.load_key` 讀取：`probe.py` 執行時一次，`parse_cwa-live5.py` 掃描時兩次。
  - 沒有碰 W-LIVE-4 以前的 evidence、預報、暮光終、原始回應或 log。
  - 沒有 push，沒有開 PR。
- **由配速導出的值、座標、授權碼、預報數值與暮光時刻**：都沒有寫進本 worklog 或 git。
- 需要注意：`config-live5-b-20261215.json` 用在正式入口時，Snapshot Mode 的勾選與 W-LIVE-4 相同由操作者負責。預報快照涵蓋 3 小時資料到 2026-12-20T00:00、12 小時資料到 2026-12-23T06:00。
- **Audit**：依第 1 節，是否補 independent audit 由 acceptor 決定，預設不做。本 Executor 沒有派任何 review。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：只在本機以 path-limited commit 提交本 worklog 與 `probe-20261215-live5.json`（SA-1）；不 push。

## 9. 派工者紀錄（2026-12-15）

- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 66}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`a7094e1`，只含 `experiments/cwa_probe/results/probe-20261215-live5.json` 與本 worklog；message 沒有 Claude 標記。
- **派工者的核對**：`config-live5-b-20261215.json` 的 SHA-256 自行重算，等於第 7 節的 `1b3cd0c7…0d46`。沒有開啟預報、暮光終與原始回應的內容。
- **之後**：主 session 停掉以 `config-live4-b-20261205.json` 啟動的伺服器，改以 `config-live5-b-20261215.json` 在 `localhost:8772` 重新啟動，只做健康檢查（回 `ok`）；頁面由 acceptor 操作，主 session 不讀取頁面、擷圖或伺服器 log（D-92 的同一方式）。
- **沒有做的**：independent audit（依契約預設不做）；產品的即時抓取（D-93 第 2 項）；push、PR（RB-1）。

## 10. 第二次取得的契約（D-94）

- 2026-12-16 早上約 07:30，同一方式再取得一次：G = 20261216，檔名 `live6`，3 個請求各一次（`A-B0062-001` 日期仍是 2026-12-16）。
- 涵蓋核對：3 小時資料涵蓋 2026-12-16 09:00～21:00；暮光終表含南投縣的 2026-12-16。其他核對與第 1 節相同。
- 輸出：`../live2-data/config-live6-b-20261216.json`（`cap_usd` 5.00），通過後以它重新啟動 `localhost:8772`；失敗就保留 live5。
- 這次的執行另寫 worklog `20261216-cwa-refresh-2.md`。
