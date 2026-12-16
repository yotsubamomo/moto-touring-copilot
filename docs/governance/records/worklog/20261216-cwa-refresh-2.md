# W-CWA-REFRESH-2：報告當天早上再取得一次氣象署預報與暮光終（2026-12-16）

## 1. 契約（派工者）

- **來源**：D-94（acceptor 原文「明天早上再抓一次氣象署資料」，2026-12-15；派工者依 D-19 取建議的細節）。契約是 W-CWA-REFRESH worklog（`20261215-cwa-refresh.md`）第 1～9 節的同一方式，以及其第 10 節。
- **lane**：Lightweight，一個 execution unit。G = 20261216，名稱樣式由 `live5` 改為 `live6`；不呼叫 Anthropic、不啟動 Streamlit、不修改 `src/`、`app/`、`tests/`。
- **氣象署請求**（各一次、不重試，只經 `experiments/cwa_probe/probe.py`；授權碼只由它的 `load_key` 從 `.env` 讀 `CWA_API_KEY`）：
  - `F-D0047-021;ElementName=3小時降雨機率`
  - `F-D0047-023;ElementName=12小時降雨機率`
  - `A-B0062-001;Date=2026-12-16`
- **寫入**（全部是新檔，以「已存在就拒絕」寫入）：
  - repo 外：`../cwa-probe-raw/live6-20261216/`；`../live2-data/scripts/*-live6.py`（4 個）；`../live2-data/logs/live6-b-20261216/`；`../live2-data/forecast/live6-forecast-20261216-F-D0047-021-023.json`；`../live2-data/dusk/live6-dusk-20261216.json`；`../live2-data/config-live6-ready-20261216.json`；`../live2-data/config-live6-b-20261216.json`（與 `config-live4-b-20261205.json` 相比，除了 `forecast`、`dusk`、`planner.cap_usd` 以外全部相同，`cap_usd` 5.00，`reference` 不變）。
  - 進 git：`experiments/cwa_probe/results/probe-20261216-live6.json` 與本 worklog。
- **涵蓋核對（停止條件）**：`level` 是 `township`；3 小時資料涵蓋 **2026-12-16 09:00～21:00**（全部地點）；暮光終表含南投縣的 2026-12-16；授權碼掃描命中 0；`config-live6-ready` 的 `readiness()` 恰好是 `('planner',)`。任一不成立就停止並回報，不重試。
- **存取等級**：沿用 `derivation-w-live-4.md` §8.3；`data/` 與 `.env` 一律不碰（`.env` 只由 `probe.load_key` 讀）；W-LIVE-4 以前與 live5 的 evidence、預報、暮光終、原始回應、log 不碰（只讀 live5 的 4 個程式作為複製來源，以及 `config-live4-b-20261205.json`、`config-a0.json`、`config-live5-b-20261215.json` 作為比較基準）。
- **不做**：產品的修改；push、PR（RB-1）；重新啟動 `localhost:8772`（D-94 第 4 項，由主 session 進行）。
- **Audit**：與 W-CWA-REFRESH 相同，是否補 independent audit 由 acceptor 決定，預設不做。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-94 派工）；Lightweight，一個 execution unit。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 的全部 assistant 訊息核對 (model, effort) 由派工者在採用本回報之前進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具無法使用，以 PowerShell 工具執行。需要 log 的每一步各自以一次 PowerShell 呼叫執行 Git 的 `C:\Program Files\Git\bin\bash.exe <scratchpad 的 .sh 檔>`（不用 `bash -c` 字串，避免上次 PowerShell 5.1 拆開含空白參數的問題；`C:\Windows\system32\bash.exe` 是 WSL，不使用）。每個 `.sh` 檔只有：`set -o noclobber`、`cd` 到 repo 根目錄（不進任何 evidence／log 資料夾）、一個 `PYTHONUTF8=1 .venv/Scripts/python.exe -I -X utf8 …` 指令（標準輸出與錯誤以「已存在就拒絕」寫進 `../live2-data/logs/live6-b-20261216/`）、印出並回傳該指令的 exit code。每一步的 exit code 都由 bash 印出，並由 PowerShell 的 `$LASTEXITCODE` 再確認一次，兩者一致。

## 3. 第 0 步：前置（2026-12-16 07:28）

| 項目 | 結果 |
| --- | --- |
| `git rev-parse HEAD` | `e77668202dd42135d27110ddee4cd90059e7f599`（branch `cwa-refresh-20261215`） |
| `git rev-parse HEAD:src HEAD:app` | `66c65bd977cff12c0ddb6509d7d481fa9b0a1989`（與 live5 相同）、`3af245e6e59be36bbdfdcc209b2ee612fe032d77`（live5 之後 `app/` 有變更；本項只用 `src/` 的產品程式，照實記錄） |
| `git status --porcelain -- src app tests .streamlit experiments` | 空 |
| 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **0** |
| 環境中的 `ANTHROPIC_API_KEY`、`CWA_API_KEY`（只看是否存在） | 都不存在（CWA 授權碼由 `probe.load_key` 從 `.env` 讀取） |
| 新路徑（第 1 步之前，以明確路徑做存在檢查） | 12 個全部不存在；`../cwa-probe-raw/`、`../live2-data/forecast/`、`dusk/`、`logs/`、`scripts/` 存在 |

## 4. 新的輔助程式（`../live2-data/scripts/`，都是新檔）

| 程式 | 來源 | bytes | SHA-256 | 與來源的行數差異（+／−，`git diff --no-index --numstat`） |
| --- | --- | --- | --- | --- |
| `run_probe-live6.py` | `run_probe-live5.py` | 3,524 | `c0cdcec9f24da8a3e00214166679113e94280f47c5d081d03fbce3529a8d179f` | +16／−14 |
| `parse_cwa-live6.py` | `parse_cwa-live5.py` | 11,051 | `2631f073131b286f73b4bffb49dcb3f9f7a2b41bc0126ca9b07684368646e754` | +44／−37 |
| `build_b_config-live6.py` | `build_b_config-live5.py` | 3,787 | `f7a5a874fb25a7eb78009280b05ce763cc5f87c8dbef7bca20b73d6025dc5b74` | +12／−12 |
| `check_ready_b-live6.py` | `check_ready_b-live5.py` | 4,262 | `8a8e38776498e2d4d2b0096cea576a1273bc59ae7f4ababd934783df9c399549` | +5／−5 |

差異的摘要：

- **`run_probe-live6.py`**：名稱樣式改為 `live6`。規劃日期 `PLAN` 等於 G（D-94：在規劃當天早上取得），所以 `A-B0062-001` 的 `Date` 是 G（live5 是 G+1；兩次都是 2026-12-16）。請求清單、單次執行、「已存在就停止」、以 `x` 模式寫 log 都不變。
- **`parse_cwa-live6.py`**：
  - 名稱樣式改為 `live6`；`PLAN` ＝ G。
  - 涵蓋核對依 D-94：停止條件是 PLAN 的 **09:00～21:00**（live5 是 G+1 的 06:00～21:00）。PLAN 的 06:00～21:00、G+1 的 06:00～21:00 與 G+9 只記錄、不停止。
  - 暮光終核對改為南投縣的 PLAN；暮光終表的日期記錄改為「只有 PLAN」。
  - 新增一項核對：摘要中 `A-B0062-001` 的 `Date` 是 PLAN。
  - `key_scan`、`--scan-only`、解析、合併、寫檔、讀回、雜湊與輸出限制都不變。
- **`build_b_config-live6.py`**：名稱樣式改為 `live6`，輸出檔名必須含 `live6`。比較基準仍是 `config-live4-b-20261205.json`（除了 `forecast`、`dusk`、`planner.cap_usd` 以外全部相同，`planner.reference` 也相同）。
- **`check_ready_b-live6.py`**：只改說明文字與程式名稱字串。§8.1 的明確清單（18 個檔，L1-h）、socket 封鎖、不傳 `env_file` 都不變。

四個程式寫完後都以 `ast.parse` 確認語法（exit 0）。沒有照用或執行其他程式。

## 5. 第 1 步：氣象署（`run_probe-live6.py`）

- 指令（repo 根目錄）：`PYTHONUTF8=1 .venv/Scripts/python.exe -I -X utf8 ../live2-data/scripts/run_probe-live6.py . 2026-12-16`，標準輸出寫進 `live6-b1-20261216-run_probe.log`。它以參數清單呼叫一次 `probe.py`：
  - `--key-env-name CWA_API_KEY`
  - 3 個請求：`F-D0047-021;ElementName=3小時降雨機率`、`F-D0047-023;ElementName=12小時降雨機率`、`A-B0062-001;Date=2026-12-16`
  - `--raw-dir ../cwa-probe-raw/live6-20261216`：wrapper 在執行前建立這個空資料夾
  - `--summary-out experiments/cwa_probe/results/probe-20261216-live6.json`
- **T0 ＝ 2026-12-16T07:30:40+08:00**；結束 07:30:41。
- 結果：wrapper exit **0**（bash 與 PowerShell 都確認）；`probe.py` exit **0**；**3 planned、3 sent、沒有停止、3 個都是 `ok`**；只執行一次，沒有重試；只連 `opendata.cwa.gov.tw`（`probe.py` 的固定主機）。
- 原始回應：`../cwa-probe-raw/live6-20261216/` 共 3 個檔。

| 請求 | 狀態 | 回應 bytes | 回應 SHA-256 |
| --- | --- | --- | --- |
| `F-D0047-021`（3 小時降雨機率） | ok | 58,527 | `ebfb67f73541665b26beb7f6baf846ab2a8f1d1f38e26fc5186208f82d04bfa9` |
| `F-D0047-023`（12 小時降雨機率） | ok | 27,663 | `492c9ff61d2ce9d863955782915626b30a6a8db593834c78c5f23a994c69785a` |
| `A-B0062-001`（`Date` ＝ 2026-12-16） | ok | 6,086 | `76ba2af1bbea7ed512d5ba4a70f60b6ad85b24e81148721fdd1fc9c8cc5548f1` |

- `A-B0062-001` 的回應與 live5 的位元組相同（同一個日期的日出日沒表，SHA-256 相同）；兩個預報回應與 live5 不同。
- 結構摘要 `experiments/cwa_probe/results/probe-20261216-live6.json`（**進 git**）：7,727 bytes，`ea539faaf7c24cdde11b1b659d1d8eab32d0f334d0d703ba13084fc7573f7cb6`。不含授權碼與預報數值。

## 6. 第 2 步：離線解析（`parse_cwa-live6.py`，socket 封鎖）

指令：`PYTHONUTF8=1 .venv/Scripts/python.exe -I -X utf8 ../live2-data/scripts/parse_cwa-live6.py . 2026-12-16`；exit 0。

| 核對 | 結果 |
| --- | --- |
| 摘要的元素名稱、`A-B0062-001` 的 `Date` ＝ 2026-12-16、請求數、每個原始回應的 SHA-256 與 bytes 等於摘要 | OK |
| `level` | **`township`**；13 個地點；來源 `F-D0047-021`、`F-D0047-023` |
| 3 小時資料（合併後） | 2026-12-16T06:00～2026-12-20T06:00，416 個時段 |
| 12 小時資料（合併後） | 2026-12-20T06:00～2026-12-23T06:00，78 個時段 |
| **PLAN（2026-12-16）09:00～21:00 的 3 小時涵蓋** | **13／13（OK）** |
| PLAN 06:00～21:00 的 3 小時涵蓋（只記錄） | 13／13 |
| G+1（2026-12-17）06:00～21:00 的 3 小時涵蓋（只記錄） | 13／13 |
| G+9（2026-12-25）06:00～21:00 的涵蓋（只記錄） | 3 小時 0／13；合併後 0／13 |
| 暮光終表 | 22 個縣市，每個縣市 1 天；**南投縣的 2026-12-16 有可用的值（OK）**；日期只有 2026-12-16 |
| 預報快照 `../live2-data/forecast/live6-forecast-20261216-F-D0047-021-023.json` | 99,100 bytes，`2bdf0fa16fce52e6a4f0199efd9f1f80c5e7ff72f2fe587f03cb24dcbdeb93e0`，讀回相等 |
| 暮光終表 `../live2-data/dusk/live6-dusk-20261216.json` | 4,169 bytes，`b693d31e4d8fec3b32f9f96fb57178af4798c657ff8d21edc96f524221a1ff3c`，讀回相等 |
| 授權碼掃描（`probe.load_key`，只輸出命中數；摘要、快照、暮光終表與 `logs/live6-b-20261216/` 當時的檔） | 8 個檔，命中 **0** |

`fetched_at` ＝ T0。暮光終表的 SHA-256 與 live5 不同，是因為 `fetched_at` 不同（原始回應相同）。第 8 節記錄全部 log 寫完之後的再一次掃描。

## 7. 第 3 步：就緒（不花錢）與設定檔

- **ready 設定檔**：`build_b_config-live6.py . 20261216 config-live6-ready-20261216.json null`；exit **0**（bash 與 PowerShell 都確認）。
  - 寫出 `../live2-data/config-live6-ready-20261216.json`：569 bytes，`77c57bbfd04debcf34092fa7095a9c66a5eb0a749642ac2dce764bb6d6885677`。
  - `load_config` OK；除了 G 的預報與暮光終路徑，其他鍵都等於 `config-a0.json`；`planner` 是 null；兩個資料檔都存在。
- **就緒核對**：`check_ready_b-live6.py . config-live6-ready-20261216.json planner`，socket 封鎖，不傳 `env_file`；exit **0**（另一次呼叫）。
  - **`readiness()` ＝ `('planner',)`，恰好等於期望**。
  - `pace_version` 是 `user-01`；知識庫 10 個條目。
  - `moto_copilot` 的模組全部來自主 checkout 的 `src`。
  - `live_routing` 是 True：產品的既有屬性，與 live5 相同（D-92）。
  - §8.1 的 `../live2-data` 檔（明確清單 18 個）前後相同。
- **`../live2-data/config-live6-b-20261216.json`**：`build_b_config-live6.py . 20261216 config-live6-b-20261216.json 5.00`；exit **0**（另一次呼叫）。
  - 683 bytes，**`d88f19c170655066cfa5fd116a1294d0d09279c936cb26feed9e5b635029fcd4`**（另以 Python 自行重算，相同）。
  - `planner` ＝ `{"cap_usd": 5.0, "reference": "docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md"}`。
  - 與 `config-live4-b-20261205.json`（`cap_usd` 0.8）相比，只有 `forecast`、`dusk`、`planner.cap_usd` 不同（程式核對 True）。
  - 另與 `config-live5-b-20261215.json` 比較：鍵相同，只有 `forecast`、`dusk` 不同。
  - `load_config` OK，`planner` 已設定。

## 8. log、輸出與授權碼掃描

`../live2-data/logs/live6-b-20261216/` 中的檔（第 3 步之後）：

| 檔 | bytes | SHA-256 |
| --- | --- | --- |
| `live6-b1-20261216-t0.txt` | 27 | `e48ce70108b8a4fd20a0e8ba7fdfaebab8232cfb280fc957277b65d9798572c2` |
| `live6-b1-20261216-run_probe.log` | 122 | `8b6cb19fb7a1f36d4c8f197b9a2d7e4865aa91addf232f28ae8b852c71cb0ceb` |
| `live6-b1-20261216-probe-stdout.txt` | 8,021 | `9129f5101cd62d7707014ff0b41cf27af415bf27aa05973fc4d569aeb88e1306` |
| `live6-b1-20261216-probe-stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `live6-b2-20261216-parse_cwa.log` | 2,310 | `4dc014b2714d356c9c82fb89ab7bda6f17d5c3815bcaa49d512ed1cbb2530fd7` |
| `live6-b3-20261216-config-ready.log` | 480 | `0b55d409b0373f303fa8288870e9229a34c53411c531ab2b3102885df5e43ebe` |
| `live6-b3-20261216-ready.log` | 281 | `1fbe7256dade70dc77df8737cae47887388634131ce8927ca1faa22778fe4dbb` |
| `live6-b4-20261216-config-b.log` | 585 | `a042839005601557c2991a49b2c1aee93901e69115b3a2e27e5980180a849806` |

全部 log 寫完之後的掃描：`parse_cwa-live6.py . 2026-12-16 --scan-only <本 worklog>`，log 是 `live6-b5-20261216-scan-only-1.log`。結果見本節最後一段（掃描之後補上）。

- 結果：exit 0（bash 與 PowerShell 都確認），**13 個檔，命中 0**。對象是摘要、快照、暮光終表、`logs/live6-b-20261216/` 的全部檔（含 `live6-b5-20261216-scan-only-1.log`，掃描時它自己是空檔）與本 worklog（定稿前的版本）。
- 本段是掃描之後加上的；加上之後的定稿沒有再掃描，只多了本段的說明文字與掃描結果。

## 9. 結果、沒有做的事與狀態

- 第 1～3 步的核對全部成立；沒有觸發停止條件；氣象署只請求一次，沒有重試，也沒有診斷用的請求。
- **沒有做**：
  - 沒有呼叫 Anthropic，沒有啟動 Streamlit，沒有修改 `src/`、`app/`、`tests/`。
  - 沒有讀取、列出或搜尋 `data/`。`check_ready_b-live6.py` 的 `load_backend` 讀取 profile 是產品程式的讀取，與 live5 相同（D-57、D-65）。
  - `.env` 只由 `probe.load_key` 讀取：`probe.py` 執行時一次，`parse_cwa-live6.py` 掃描時兩次。
  - 沒有碰 W-LIVE-4 以前與 live5 的 evidence、預報、暮光終、原始回應或 log（只讀 live5 的 4 個程式、`config-a0.json`、`config-live4-b-20261205.json`、`config-live5-b-20261215.json`）。
  - 沒有重新啟動 `localhost:8772`（D-94 第 4 項由主 session 進行）。
  - 沒有 push，沒有開 PR。
- **由配速導出的值、座標、授權碼、預報數值與暮光時刻**：都沒有寫進本 worklog 或 git。
- 需要注意：`config-live6-b-20261216.json` 用在正式入口時，Snapshot Mode 的勾選與 live5 相同由操作者負責。預報快照涵蓋 3 小時資料 2026-12-16T06:00～2026-12-20T06:00、12 小時資料到 2026-12-23T06:00。
- **Audit**：依第 1 節，是否補 independent audit 由 acceptor 決定，預設不做。本 Executor 沒有派任何 review。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：只在本機以 path-limited commit 提交本 worklog 與 `probe-20261216-live6.json`（SA-1）；不 push。

## 派工者紀錄（2026-12-16）

- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 57}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`5dd3b20`，只含本 worklog 與 `experiments/cwa_probe/results/probe-20261216-live6.json`；message 沒有 Claude 標記。
- **派工者的核對**：`config-live6-b-20261216.json` 的 SHA-256 自行重算，等於 `d88f19c1…fcd4`（683 bytes）。沒有開啟預報、暮光終與原始回應的內容。
- **之後**：以 live5 設定啟動的伺服器在派工前已被 app 停止。主 session 以 `config-live6-b-20261216.json` 與 D-95、D-96 的全部 `--default-*` 參數在 `localhost:8772` 啟動；健康檢查回 `ok`，伺服器程序的命令列含設定路徑與全部參數。主 session 不讀取頁面、擷圖或伺服器 log（D-92 的同一方式）。
- **沒有做的**：independent audit（依契約預設不做）；push、PR（RB-1）。
