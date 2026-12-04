# Worklog — Issue #94（DOC-13）：`DESIGN.md` 的現況同步、對照、How to Run、Results 與其餘限制（B3）

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-13（GitHub Issue #94），SPEC-DOC v3 的 Ticket（`docs/governance/records/decisions/derivation-spec-doc-v3.md` §6.4），cycle 1 |
| Lane | Formal（OC-1 Run 7，run record 事件 433 派工；與 DOC-12 並行） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**、**H-1**（Issue 的標示；第 0 節） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；都是記錄或交 SIA／DA 的事項） |
| B3 | `9fefbb7dd7a34f01bf40713680fb75603239911b`（commit 日期 2026-12-05），現況標記「現況（2026-12-05，程式基線 `9fefbb7`）」（DD-DOC3-2） |
| 起點（BASE） | branch `oc1-run7-e2`，派工時 HEAD `6ebb9e9`。工作期間 DOC-12 commit 了 `5327dde`（只含 `README.md`、`docs/ui/UI_CR01_DELTA.md`、`docs/governance/records/worklog/issue-93.md`；`git diff --quiet 6ebb9e9 5327dde -- DESIGN.md` exit 0），所以本 Ticket 的 `DESIGN.md` diff 以 `6ebb9e9` 或 `5327dde` 為基準都相同。本 Executor 沒有讀寫、stage、restore DOC-12 的檔，也沒有 stage 未追蹤的 `docs/review/ui-delta-review-20261120.zip` |
| 受審 subject | 本 worklog 與 `DESIGN.md` 的同一個 commit（`git commit --only`，只含這兩個檔）。修改後的 `DESIGN.md` SHA-256 `78cdbc00acbc1ede785d5fbda45ceadba5ddc828f123b505ec13ee0185d4d69c`（538,607 bytes，LF，沒有 CR，沒有 BOM）；commit hash 由派工者記入 run record |
| 日期 | 2026-12-05（本機時間 `+08:00`） |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4、§5；結案前以最終 diff 重新判定）

| 類別 | 判定 | 依據與 self-verification（E-7） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及**（§10 的 `.env` 說明與付費指令的列） | 只寫變數名稱 `ANTHROPIC_API_KEY` 與「氣象署授權碼的變數名稱由 `--key-env-name` 指定，之前使用 `CWA_API_KEY`」，不寫值或範例值；不指示把金鑰貼進命令列或設定檔。本 Executor 沒有讀 `.env`、沒有建立 Anthropic client、沒有 LLM 呼叫、沒有支出（E-8）。E-6 的 `sk-ant-`、`CWA-` 掃描 0 筆 |
| H-2 私有騎乘資料與位置 | **涉及** | §10 的設定檔與 `live` 模式說明、§11 的 W-LIVE-2。路徑只用占位字（`<設定檔路徑>` 等）；W-LIVE-2 只寫 D-23 的公開地標名稱；沒有座標、行程代號、時刻、ETA、配速、門檻或涵蓋度的數字（E-6：座標 0、時刻 0、`C:/Users` 0、`data/private` 0、`live2-data` 0）。`live` 模式寫明座標會送往 FOSSGIS 的 Valhalla，不宣稱檔案只留在使用者的電腦上 |
| H-3 實驗與宣稱的誠信 | **涉及**（重點） | 所有現況都用單一標記並以 B3 的程式或紀錄為據（第 6 節）；W-LIVE-2 只取 RS-DOC3-1 允許的內容，寫明不是 E1 Lite 或 E2 的結果、引用都是空的、支出是估計；「PASS」沒有用在 AB、OC-1、E1 Lite、E2 或產品（第 8.2 節）；R-1 寫成「沒有實作，……提前放掉；這不是完成」 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 沒有修改程式；文件只描述既有的 fail-closed 規則 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-DOC v3（`derivation-spec-doc-v3.md` 第 5 節、§6.0、§6.4，加上 `derivation-spec-doc.md` 第 5 節、CL-DOC-10 與第 15.2 節中未被修改的部分）→ Issue #94（內文 SHA-256 `6c6b0709…c8c2232`，開始時核對）。

| 層 | 檔案或位置 |
| --- | --- |
| Spec | `docs/governance/records/decisions/derivation-spec-doc-v3.md`：DD-DOC3-1～4、§5.2 的分配、HR-11～HR-15、RS-DOC3-1～4、CC-DOC3-*、§6.0、§6.4 |
| R-1 的處置 | `docs/governance/records/decisions/decision-20261205-r1-disposition.md`（D-61）：TX-R1-1～TX-R1-4 放在指定位置；{依據}＝「依專題負責人 2026-12-05 的決定（D-61）提前放掉」；TI-CWA-LIMIT 維持 NOT VERIFIED，由誰解決＝「R-1 放掉後沒有使用者；產品不呼叫氣象署」；W-PLN-ACQ 那一列改為「放掉」、由誰解決 —；§12 新增 TX-R1-3 的列；Change Log 引用依據 |
| CONF-7 | 已結案（#88）：寫 TI-CONF-LIVE-DOC 與 TI-CONF-LIVE-RUN（NOT RUN），不使用 §6.6／§6.7 的放掉文字（RS-DOC3-3） |
| 承接的 tracked items | TI-CONF-E2-VERIFY、TI-CONF-DOC、TI-CONF-UA-DOC、TI-CONF-FUEL-FMT、TI-CONF-CITE-DISPLAY、TI-KB-ANCHOR、TI-LIVE2-DOC、TI-KB-E2-VERIFY、TI-ING-E2-VERIFY；DOC-11 的 C-1～C-4 |
| W-LIVE-2 的來源 | 只用 git 中的 `docs/governance/records/worklog/20261204-live2.md`、`docs/governance/records/audit/20261205-live2-c1-r1.md`、`20261205-live2-c1-r2.md`、`experiments/cwa_probe/results/probe-20261204-live2.json`、`probe-20261205-live2.json`（RS-DOC3-1）；沒有讀 repo 外的任何資料夾 |

## 2. Executing role and binding reference

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（`.claude/agents/gov-executor.md`） |
| Binding（觀測） | model `claude-opus-5-5`，effort high（Bindings 第 3.6 節；由本 session 的系統資訊觀測） |
| Bounded assignments | 沒有派工任何 `gov-investigator` 或 `gov-bounded-worker`；全部由本 Executor 自己執行與核對 |
| 自我審查 | 本 worklog 的核對是 self-verification，不是 independent audit |

## 3. 範圍與排除

- 修改的只有 `DESIGN.md` 中 §5.2 分配給 DOC-13 的位置（第 9.2 節逐 hunk 對照）與本 worklog。
- 沒有修改：§3 與 §3.1 的 Mermaid、Algorithm 1 的程式碼區塊、§1 與 §2 的需求文字（§2.4 只改括號中的狀態）、§4.2 的規則定義、§6.1～§6.3 的設計與驗收標準、§9.3、§9.4、§13.1～§13.5、Change Log 既有的列、§9.1 的「範圍」欄、檔首 2026-12-03／11-28／11-26／11-15 的歷史區塊（第 9.1 節）。
- DOC-11 的段落只在與 B3 矛盾時修改（DD-DOC3-4）：Conclusion 的 Contribution 1（第 6.10 節）。
- 沒有讀取、列出或搜尋 `data/`；沒有以 `ls`／`test`／`find`／`cat`／`stat` 探測任何名為 `data` 或 `.env` 的路徑；私有檔計數只用 `git ls-files`；所有搜尋都指定明確路徑；沒有執行 `experiments/` 下的任何腳本；沒有 LLM 呼叫；網路只有 `pip` 連 PyPI 與 `localhost`／`127.0.0.1`。

## 4. Work performed

1. 讀 Issue #94、SPEC-DOC v3、`derivation-spec-doc.md` 的相關節、R-1 的處置紀錄、SPEC-CONF 的 derivation 與 phase acceptance、W-LIVE-2 的 worklog 與 audit。
2. HR-11：在 B3 的全新 checkout 與全新 `.venv` 執行 §10 的每一個「已驗證的步驟」（第 5 節），之後移除暫存的 checkout。
3. HR-12 的條件核對（第 5.3 節）。
4. 以 B3 的程式（`git grep … 9fefbb7 --`、`git show 9fefbb7:<path>`；B3 的 `src/`、`app/`、`tests/` 與工作樹相同）核對每一處現況與引用的函式，依序改寫：檔首、§2.4、§3、§3.1、§4.1～§4.3、§5、§6、§7 的既有狀態句、§8、§9.1、§9.2、§9.5、§9.6、§9.7、§10、§11、§12、Conclusion 的一句與 Contribution 1、Change Log（第 6 節）。
5. 全文的舊標記掃描（AC(2)，第 8.1 節）、用語與隱私掃描（第 8.2、8.3 節）、保留區塊的雜湊比對（第 9.1 節）、hunk 的範圍（第 9.2 節）、引用函式的存在（第 7 節）。

## 5. HR-11～HR-15：實際執行與條件核對

### 5.1 暫存的 checkout

- `git -c core.autocrlf=false worktree add --detach ../b3-doc13 9fefbb7`（exit 0）；在其中以 Git Bash 的 `python`（Python 3.11.2）建立全新的 `.venv`。
- 結束時 `git worktree remove --force ../b3-doc13`（exit 0）；之後 `Test-Path` 為 False，`git worktree list` 不含它。DOC-12 的 `b3-doc12` 不屬本 Ticket，沒有碰。

### 5.2 §10「已驗證的步驟」的指令與結果（2026-12-05，B3 的全新 checkout，Windows、Git Bash、Python 3.11.2）

| # | 指令（照 §10 的文字） | exit | 關鍵輸出 |
| --- | --- | --- | --- |
| 1 | `python -m venv .venv` | 0 | — |
| 2 | `.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"` | 0 | pip 22.3.1，來源 PyPI。`pip freeze`：altair 6.3.0、anyio 4.16.0、attrs 26.1.0、certifi 2026.11.20、charset-normalizer 3.5.3、click 8.5.1、colorama 0.4.6、h11 0.16.0、idna 3.21、iniconfig 2.3.1、itsdangerous 2.2.0、Jinja2 3.1.6、jsonschema 4.26.0、jsonschema-specifications 2025.9.1、MarkupSafe 3.0.4、narwhals 2.30.0、numpy 2.4.6、packaging 26.4、pandas 3.1.2、pillow 13.0.0、pluggy 1.7.0、protobuf 7.36.2、pyarrow 26.0.1、pydeck 0.9.3、Pygments 2.21.0、pytest 9.2.0、python-dateutil 4.0.0、python-multipart 0.0.34、referencing 0.37.0、requests 2.34.2、rpds-py 2026.9.1、starlette 1.10.0、streamlit 1.67.0、typing_extensions 4.16.0、tzdata 2026.6、urllib3 2.8.0、uvicorn 0.55.0、watchdog 7.1.1、websockets 17.4 |
| 3 | `.venv/Scripts/python.exe -m pytest -q` | 0 | `17377 passed in 700.66s (0:11:40)` |
| 4 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 0 | `data contracts v0.3: …`；`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 `OK` |
| 5 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`（另加 `--server.port 8611`） | — | `Uvicorn server started on localhost:8611`；`/_stcore/health` 為 `ok`；之後停止 |
| 6 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py`（另加 `--server.port 8612`） | — | health `ok`。以 localhost 的瀏覽器開啟：頁面標「真實 API」、顯示尚未設定個人配速表與歷史 GPX 的保存位置（不能上傳）、Snapshot Mode 開關；按「規劃」顯示「這個環境還沒有完成規劃所需的設定，這次沒有產生計畫。尚未提供：Planner（語言模型）的使用授權、公路與地標詞彙表、Rider Profile 設定檔、個人配速表、路線的解析、暮光終、加油站與路況的資料來源、規則 3（降雨機率）的判定。」；之後停止伺服器、關閉分頁，沒有殘留的 streamlit 程序 |
| 7 | `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py`（另加 `--server.port 8613`） | — | health `ok`；之後停止 |
| 8 | `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | — | `GET /` 為 HTTP 200（58,429 bytes）；之後停止 |
| 9 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan --help` | 0 | 顯示 usage（`--config`、`--gpx`、`--trip-type {round_trip,one_way}`、`--date`、`--earliest`、`--deadline`、`--fuel`、`[--turnaround-km]`、`[--text]`、`[--json]`）；不含任何路徑 |
| 10 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.product plan` | 2 | 標準錯誤「參數錯誤：參數不完整或無法辨識。請以 --help 查看用法。」 |
| 11 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.history seed --help` | 0 | usage `seed --trip-manifest … --gpx-dir … --store … [--reserved-hashes …]` |

這些指令都不需要金鑰，也不讀任何私有檔。

### 5.3 HR-12～HR-15 的條件與處理

| ID | 核對 | 處理（§10 的位置） |
| --- | --- | --- |
| HR-12 | W-LIVE-2 Phase B (b) 在 C＝`2bc3ada` 以 `-- --config` 的形式執行（`derivation-w-live-2.md` 的指令、`worklog/20261204-live2.md` 第 15 節）。`git diff --quiet 2bc3ada 9fefbb7 -- app/ src/moto_copilot/product src/moto_copilot/planner src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/sources src/moto_copilot/kb src/moto_copilot/history` → **exit 0**（條件成立） | 「正式入口的設定檔（`--config`）」小節寫「已在 W-LIVE-2 實際執行（commit `2bc3ada`；`docs/governance/records/worklog/20261204-live2.md` 第 15 節）」；設定檔格式依 `product/config.py` 的模組說明（鍵集合、相對路徑以設定檔所在資料夾為基準、`~`／環境變數／萬用字元不展開）；`st.cache_resource` 與重新啟動（`app/main.py`）；Snapshot Mode 開關在 `--config` 時預設關閉（`ConfiguredBackend.live_routing` 為 True，`app/mtc_app/form.py` 的 `snapshot_fixed`），開關關閉時送出 `live` 請求；`live` 的內容依 TI-CONF-LIVE-DOC。本 Ticket 沒有以設定檔啟動 |
| HR-13 | 用法與 exit code 依 `src/moto_copilot/product/__main__.py` 的模組說明與 `TX_CLI_QUOTE_HIDDEN`（第 114 行）；測試名在 `git show 9fefbb7:tests/test_product_cli.py` 中核對存在 | 「命令列」小節：實際執行的只有 `--help`（exit 0）與缺參數（exit 2）；0、3、4 寫「依程式與測試」，列出 `test_ac1_a_legal_turnaround_position_cuts_the_loop_there`、`test_ac2_a_clarification_prints_only_the_questions_and_exit_3`、`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_exit_4_for_an_exception_with_nothing_of_it_shown`、`test_exit_2_for_arguments_dates_times_fuel_and_trip_type`、`test_ac3_an_unwritable_json_path_is_reported_without_the_path`、`test_help_exits_0_and_names_no_path`、`test_the_exit_codes_are_dd_conf_16s` |
| HR-14 | 只執行 `--help`（exit 0）；exit 0／2／1 的意義取自 `history/__main__.py` 的模組說明 | 用法與 CL-ING-12 放在「需要授權、本次沒有執行」；W-ING-SEED 的一次執行寫出 worklog 與 audit 的路徑，保存位置只寫「不進版控的私有資料夾」 |
| HR-15 | `product/keys.py` 的 `API_KEY_NAME`＝`ANTHROPIC_API_KEY`、環境變數優先、只讀這一行；`ENTRY_ENV_FILE` 是 repo 根目錄的 `.env`；氣象署的變數名稱由 `probe.py --key-env-name` 指定 | 「憑證（`.env`）」小節只寫變數名稱與「由專題負責人親自填入、不進版控」 |

## 6. 變更表（E-3）

依據欄的「B3」指在 `9fefbb7` 上以 `git show`／`git grep` 核對過的程式；「R1 處置」指 `decision-20261205-r1-disposition.md`。新文字的全文見 commit 的 diff；下表列出每一處的舊內容與新內容的要點。

### 6.1 檔首（新 1～11 行）

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| 檔首最前面 | 2026-12-03 的現況區塊在最前面 | 新增「現況（2026-12-05，程式基線 `9fefbb7`）」區塊（已實作、兩個入口、以真實資料或請求執行過的、沒有實作／NOT RUN／NOT VERIFIED，含 TX-R1-1），之後加「以下是 2026-12-03 的狀態紀錄（歷史，不是現況）。」 | DD-DOC3-1、DD-DOC3-2、§5.2；R1 處置；B3 |
| 2026-12-03 及更早的區塊 | — | 不變（第 9.1 節的比對） | §5.2 |

### 6.2 §2、§3、§3.1

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| §2.4 L2 的列（第 142 行）括號 | 舊的狀態 | 加 TX-R1-4 | R1 處置 |
| §3 的狀態段（第 186 行） | 2026-12-03 的狀態 | B3 的路線解析（`ProductResolver`）、`live` 模式與 TI-CONF-LIVE-RUN、Profile 與保存區 | B3；SPEC-CONF、SPEC-ING |
| §3 對照表的表頭（R1-76-01） | 舊基線 | 「程式基線 `9fefbb7`」 | §6.4 (2) |
| §3 對照表 ②、PL、VA、④、⑤、T0、T2、T3、T4、PM、⑥、⑧ 的列 | 2026-12-03 的位置與狀態 | B3 的檔與函式（`product/route_tools.py` 的 `ProductRouteTools`、`planner/run.py` 的 `_bind_route_tools`、`kb/store.py`、`history/store.py`、`app/mtc_app/page.py` 等）；第 08 行與即時取得用 TX-R1-1 的語義 | B3；R1 處置；DD-KB-8 |
| §3 對照表新增列「（不在架構圖）正式入口的設定」 | — | `app/main.py`、`product/config.py`、`product/backend.py` | B3；TI-CONF-DOC |
| §3 新模組清單 | 帶日期的表頭 | `history`、`kb`、`kb_query`、`product`；E2、E2 資料的標記改為單一標記 | B3 |
| §3.1 第 08 行的說明句（第 263 行） | 舊的狀態 | TX-R1-1 | R1 處置 |

### 6.3 §4.1～§4.3、§5、§6、§7

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| §4 ①～⑧ 表 ③ 的列、§4.1 元件表 Planner 的列 | — | 加 TX-R1-4 | R1 處置 |
| §4.1 的狀態段、折返的註記、Rider Profile 的狀態 | 2026-12-03 的狀態；折返沒有 CLI | B3：`ProductRouteTools`、預報與暮光終讀快照、Planner 不規劃工具呼叫；CONF-6 的命令列（`product/__main__.py`）；`product/files.py` 的 `load_rider_profile` | B3；TI-CONF-DOC；R1 處置 |
| §4.2 的狀態句（第 326 行） | 舊的狀態 | 正式入口沒有情境檔時計畫最多 CONDITIONAL、W-LIVE-2 的觀察 | B3（`product/route_tools.py`）；§11 |
| §4.3 表頭與 Understand／Plan／Acquire／Analyze／Generate／Interact 的列 | 2026-12-03 的狀態 | B3 的模組；Plan 列寫第 08 行沒有實作（D-61）；Generate 寫 `citations` 只在引用時出現、W-LIVE-2 都是空的 | B3；R1 處置；RS-DOC3-1 |
| §5 資料表：詞彙表、鄉鎮、氣象署預報、暮光終、加油站、路況事件的狀態欄 | 2026-12-03 的狀態 | 正式入口以設定檔讀入；產品中的即時取得沒有實作（D-61）；W-LIVE-2 取得規劃日的值 | B3；R1 處置；W-LIVE-2 worklog |
| §5 的狀態段（第 423 行） | 2026-12-03 的支出與狀態 | 支出合計 US$5.224340（估計；run record 事件 431）；`live` NOT RUN | run record 事件 431；TI-CONF-LIVE-RUN |
| §5「資料處理流程」第 5、6 項 | 舊的狀態 | 保存區已實作（SPEC-ING）、以真實 GPX 經介面上傳 NOT RUN | B3；SPEC-ING |
| §5 契約 v0.3 一句（第 599 行） | 舊標記 | 單一標記 | DD-DOC3-2 |
| §6.2、§6.3 的現況句（第 814、865 行） | 2026-12-03 的標記 | 單一標記；§6.3 加 E2 指紋的說明（RS-DOC3-2） | DD-DOC3-2；RS-DOC3-2 |
| §7 第 984 行（DOC-11 之前既有的狀態句） | 「知識庫尚未實作」類的舊狀態 | KB-v1、VOCAB-v1 已實作；正式入口以設定檔讀入；E2 沒有知識庫（D-36）；W-LIVE-2 的 `citations` 都是空的，重算的三次檢索各取得三個條目 | B3；§5.2（§7 中 DOC-11 之前既有的狀態句）；RS-DOC3-1 |

### 6.4 §8

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| Algorithm 1 之後的狀態段（第 1060～1062 行） | — | 新增現況段（單一標記＋TX-R1-1） | R1 處置 |
| 對照表表頭與 Input／Output、01、03、08、09～15、18、23、26 的列 | 2026-12-03 的位置與狀態 | B3 的檔與函式；01 的「加油策略」用 TX-R1-1 的語義；08 寫 TX-R1-1 的狀態與 TX-R1-2 的描述；23 依 DD-KB-8 | B3；R1 處置；DD-KB-8；TI-CONF-DOC |
| 對照表下方的測試註記（第 1088 行） | 在 `2141ab4` 核對 | 寫明 `tests/test_integration_pln.py` 之後被 #78、#84 修改，在 `9fefbb7` 上沒有逐項重新核對；排序程式自 `2141ab4` 起沒有變更 | `git log` 的核對 |

### 6.5 §9.1、§9.2、§9.5、§9.6

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| §9.1 說明句與表頭 | 程式基線 `b4ed9c6` | 程式基線 `9fefbb7` | DD-DOC3-2 |
| §9.1 的 GPX、資料工具、Planner、知識庫、Streamlit、E2、氣象署探測工具的列（只改「位置」欄） | 2026-12-03 的位置與狀態；兩處「現況（2026-12-03）」 | B3 的檔與函式；資料工具與 Planner 的列加 TX-R1-1；兩處舊標記改為單一標記 | B3；R1 處置 |
| §9.1 技術選擇、支出的項目 | 舊的狀態 | `pyproject.toml` 自 `9cc4773` 起沒有變更；支出合計 US$5.224340（估計） | `git diff`；run record 事件 431 |
| §9.2 `routing`、`planner`、`kb` 的列；新增 `history`、`product` 的列；`app` 的列改寫 | 2026-12-03 的依賴 | B3 的匯入（DD-CONF-1：只有 `app/main.py` 匯入 `moto_copilot.product`） | B3 |
| §9.5 Final Handover 的段落與 Conclusion 的列 | 「全部尚未完成」「期末補上 Contributions」 | 單一標記：整體還沒有完成；Conclusion 已寫入 | CC-DOC3-1；B3 的紀錄 |
| §9.6 Issues 的範圍與正式入口的句子 | #7～舊範圍；正式入口不能規劃 | #7～#95；不帶 `--config` 不能規劃、以 `--config` 可以規劃 | GitHub Issues；B3 |

### 6.6 §9.7（全部改寫）

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| 標題與導言 | 2026-12-03 的標題與狀態用語 | 「9.7 實作現況與未完成項目（現況（2026-12-05，程式基線 `9fefbb7`））」；狀態用語加「沒有實作（放掉）」 | DD-DOC3-2；DD-DOC-5 |
| 表 1（模組與能力的現況） | 2026-12-03 的列 | 依 B3 重寫：contracts、ingest、history、pace、routing、routes、towns、fuel、cwa／forecast（TX-R1-1）、dusk（TX-R1-1）、stations、road_events（TI-57-3）、validator、規則 3／天氣／介面、plan、planner、LLM 的真實 API、第 08 行（TX-R1-1＋TX-R1-2）、正式的路線解析、kb、Rider Profile 與設定檔、示範入口、正式入口、折返位置的命令列、`live` 模式（CONF-7，#88）、UI-0、E1 Lite、E2、W-LIVE-2、氣象署探測、C3、PD-5、出處（OSM）、API 支出、OC-1 的 AB | B3；各 phase acceptance；run record；R1 處置 |
| 表 2（未完成、放掉、BLOCKED、NOT RUN、NOT VERIFIED） | 2026-12-03 的列（W-PLN-ACQ 是未做） | W-PLN-ACQ 那一列改為「放掉」、由誰解決 —；TI-SRC-MULTICOUNTY、TI-CONF-LIVE-RUN、TI-KB-ANCHOR、TI-WX-GIT、以真實 GPX 上傳、KB 的深度、`citations` 為空的觀察（W-OC1-JUDGE）、TI-CWA-LIMIT（NOT VERIFIED，由誰解決依 R1 處置）、實際帳單、OC-1 AB 的判定 | R1 處置；`derivation-oc1-remaining.md`；W-LIVE-2 worklog |

### 6.7 §10（全節）

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| 導言、「已驗證的步驟」 | 2026-11-28／12-03 在既有 `.venv` 上的核對；安裝放在「需要網路、本次沒有重新執行」；正式入口「v1 不能規劃」 | 2026-12-05 在 B3 的全新 checkout 與全新 `.venv` 執行（第 5.2 節）；安裝移入已驗證的步驟；pytest 17377 passed；正式入口不帶設定檔的頁面訊息；三個 Streamlit 入口的 health；`plan --help`、缺參數（exit 2）、`seed --help` | HR-11；第 5.2 節 |
| 新增「正式入口的設定檔（`--config`）」 | — | HR-12（第 5.3 節） | HR-12；TI-CONF-DOC；TI-CONF-LIVE-DOC |
| 新增「命令列」 | — | HR-13 的用法與結束代碼表（0、3、4 依程式與測試） | HR-13 |
| 新增「憑證（`.env`）」 | — | HR-15 | HR-15 |
| 「需要授權、本次沒有執行」 | ingest、E1、cwa probe（變數名 `CWA_API_KEY`）、pln_live、E2、smoke test 兩列 | 新增 `history seed`（HR-14）與以設定檔的真實規劃；cwa probe 改為 `--key-env-name <金鑰的變數名稱>`；E1 加 UA 與節流；E2 依 RS-DOC3-2（凍結 commit `73a6bfc`；指紋不同；UA 與節流） | HR-14；HR-15；RS-DOC3-2；TI-CONF-UA-DOC |

### 6.8 §11

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| 導言 | 「截至 2026-12-03（`d5f157b`）」 | 單一標記；加 W-LIVE-2 的指向 | DD-DOC3-2 |
| 新增「W-LIVE-2」段（「技術檢查」段之前） | — | 模式、資料的取得（兩次執行、共 6 個請求，第一次未被使用）、計畫狀態與規則（CONDITIONAL；規則 1～3、5 PASS，規則 4 UNKNOWN）、知識庫與引用（`citations` 都是空的；重算的檢索 `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME` 與出處；S-B1 NOT VERIFIED；不判定 AB）、支出（估計 US$0.044166＋S-B1 以上限 US$2.40 計入＝US$2.444166；實際 NOT VERIFIED）、Rider Profile（D-54）、審查（R1 blocking → D-60 → R2 CLOSURE） | RS-DOC3-1；TI-LIVE2-DOC；W-LIVE-2 worklog 第 14、15 節、audit R1／R2、兩個 probe 摘要；`src/moto_copilot/kb/content/kb-v1.json` 的出處 |

### 6.9 §12（DOC-11 新增的列以外）

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| 詞彙表的列 | 「詞彙表與知識庫尚未實作……正式的路線解析也尚未實作」 | 已實作（SPEC-KB、SPEC-CONF 的 `ProductResolver`）；只有六個地標有錨點 | B3；TI-KB-ANCHOR |
| 路權的列 | 「產品中的真實路線請求 NOT RUN」 | 單一標記；`live` 的真實請求 NOT RUN（TI-CONF-LIVE-RUN） | TI-CONF-LIVE-RUN |
| 沿線加油站的列 | 「正式入口還沒有接上」 | 正式入口以快照取得沿線加油站（`product/route_tools.py`） | B3 |
| 目標 GPX 折返的列 | 「現況（程式基線 `9cc4773`）：沒有指定折返位置的 CLI……正式入口讀取目標 GPX 尚未實作（W-APP-CONF）」 | 單一標記：命令列 `--turnaround-km`（CONF-6）；正式入口以路徑讀取目標 GPX 但沒有折返欄位；以真實 GPX 執行命令列 NOT RUN | B3；`product/__main__.py`；`app/mtc_app/form.py` |
| Profile 更新與重新分類的列 | 「Profile 的更新本身尚未實作（G-ING）」 | 已實作（SPEC-ING，`ProfileStore`）；正式入口每次以目前配速表分段；以真實 GPX 在介面上傳 NOT RUN | B3 |
| 重建流程不辨識內容重複的列 | 「以內容去重複尚未實作（G-ING）」 | 重建指令維持原狀（FM-6）；保存區的上傳已以內容去重複（指向 DOC-11 的列） | B3；SPEC-ING |
| 行程描述輸入保護的列 | 「正式入口的真實呼叫目前 NOT RUN」 | 已在 W-LIVE-2 執行（§11） | W-LIVE-2 |
| R1-75-02「Planner 的說明常被拒絕」的列 | 標題斷言「常被拒絕」；對策欄有「BLOCKED（W-PLN-LIVE）」與另一句現況 | 標題改為「可能沒通過規則 5」；單一的現況：W-PLN-LIVE-1、E2 的 A3、W-LIVE-2 的四次都附上說明；拒絕的頻率 NOT VERIFIED | §6.4 (6)；W-LIVE-2 worklog |
| 鄉鎮代號的列 | 「現況（2026-12-03）」 | 單一標記；之後的紀錄中也沒有這項核對 | DD-DOC3-2；`docs/governance/records/` 的 `Geocode` 搜尋 |
| 即時路況來源的列 | — | 加單一標記的現況：路況事件只來自 `road_events` 情境檔，`null` 時規則 4 UNKNOWN；W-LIVE-2 四次都是 UNKNOWN（§6.4 (7) 的「規則 4 在產品中是 UNKNOWN」併入此列） | B3（`product/route_tools.py`）；§11 |
| E2 沒有知識庫的列 | 「知識庫尚未實作（§9.7）」 | 知識庫在 E2 之後才實作，E2 的結果不含知識庫 | B3；D-36 |
| User-Agent 的列 | 通用 UA、「之後若要再送出請求，識別資訊的內容由專題負責人決定」 | TI-CONF-UA-DOC：自 `b16c15b` 起送出 D-49 的字串並節流；`valhalla.py` 的 `USER_AGENT` 是客戶端層的值；E1、E2 以凍結 commit 重現，在目前程式上重跑會送出新的 UA、被節流、需要網路授權 | TI-CONF-UA-DOC；`routing/http_transport.py` 的 `WIRE_USER_AGENT` |
| TI-CWA-LIMIT 的列 | 「產品若要即時取得預報（W-PLN-ACQ），……」 | 仍然 NOT VERIFIED；由誰解決＝「R-1 放掉後沒有使用者；產品不呼叫氣象署」 | R1 處置 |
| OSM 出處的列 | 「產品的路線依據文字只寫『OpenStreetMap 圖資』……不足以滿足顯示的要求」 | B3：`planner/assemble.py` 的依據文字含 © 與 ODbL；正式入口顯示 `TX_CONF_OSM`；TI-OSM-ATTR 由 DD-CONF-13 關閉；指引頁 NOT VERIFIED | B3；SPEC-CONF phase acceptance |
| 加油站靜態快照的列 | 「油量工具的營業時間由呼叫者給定，正式入口還沒有接上」 | 正式入口以快照中的營業時間判定，看不懂的營業時間是 UNKNOWN | B3（`sources/stations.py`） |
| 示範入口出發油量的列 | 「正式入口在 v1 不能規劃」「……由正式入口的設定（W-APP-CONF）消除」 | 刪除過時的半句；R-42-CONF-1 已由 CONF-5 處理，顯示格式指向 TI-CONF-FUEL-FMT 的列 | DD-CONF-15 (4)；TI-CONF-FUEL-FMT |
| 新增的列（表尾，DOC-11 的列之後） | — | TX-R1-3 的列；Snapshot Mode 只用已保存的快照；`live` 模式（TI-CONF-LIVE-DOC、TI-CONF-LIVE-RUN）；改設定要重新啟動；TI-CONF-FUEL-FMT；TI-KB-ANCHOR；E2 的重現（RS-DOC3-2，含 DOC-10 `3dd8277` 改了五個模組的說明使指紋不同）；TI-CONF-CITE-DISPLAY；第一次規劃不安排加油（UN-7、Q-PLN-FUEL-1、TI-PLN-BR5-1）；TI-DOC-SPEC-1 | §6.4 (7)；R1 處置；`derivation-spec-conf.md`；`decision-20261204-spec-conf-phase-acceptance.md`；`derivation-oc1-remaining.md` 第 2.3 節 |

「預報快照的期間」（TI-CONF-DOC）寫在 TX-R1-3 的列（快照取得之後發布的預報不會反映）與既有的 TI-SRC-HORIZON 的列（不修改）。TI-SRC-MULTICOUNTY、TI-SRC-HORIZON 的列內容仍然正確，維持。TI-E2-TIME-SECONDS、TI-S2-SIM-NOTE 依 `derivation-oc1-remaining.md` 第 2.3 節「不做，維持紀錄」，`DESIGN.md` 原本沒有提到，沒有新增。

### 6.10 Conclusion 與 Change Log

| 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- |
| Contribution 1（DOC-11 的文字） | 「Planner（語言模型）負責理解行程描述、規劃工具呼叫、重新規劃與說明」——與 B3 矛盾（第 08 行的工具呼叫沒有實作） | 「Planner（語言模型）負責理解行程描述、重新規劃與說明；工具的資料由主程式在路線解析之後依固定順序取得，Algorithm 1 第 08 行由 Planner 規劃的工具呼叫沒有實作（D-61，§9.7）」，其餘不變 | DD-DOC3-4；R1 處置；B3 |
| Conclusion 末尾 | — | 一句：W-LIVE-2 以產品實際規劃四次，指向 §11，不是 E1 Lite／E2 的結果，也不是 OC-1 的判定 | §5.2；§6.4 (8) |
| Change Log 表尾 | — | 2026-12-05 DOC-13 的一列（引用 D-61 與 B3） | §5.2；R1 處置 |

Future Work（DOC-11 的文字）沒有修改：它沒有與 B3 矛盾的句子；加入 R-1 或 `live` 的缺口不在 DOC-13 的分配內（第 10 節 C-3）。

## 7. 對照的完整性與引用函式的存在（AC(3)）

- ①～⑧（§3、§4 的表）、架構圖的每個元件（§3 的對照表：②、PL、VA、④、⑤、T0～T4、PM、⑥、⑧、K、UI 等）與 Algorithm 1 的第 01～26 行（§8 的對照表）都有 B3 的檔案路徑與函式，或標沒有實作（放掉）、NOT RUN 與依據。
- 以 `git diff -U0 HEAD -- DESIGN.md` 的新增行擷取反引號中的識別字（178 個）與路徑（185 個），在 `9fefbb7` 上核對：
  - 嚴格的定義核對（`def`／`class`／模組層級的指定）通過的包括 `ProductRouteTools`、`ProductResolver`、`placeholder_tools`、`load_backend`、`ConfiguredBackend`、`ENTRY_ENV_FILE`、`load_config`、`CONFIG_FORMAT`、`load_api_key`、`API_KEY_NAME`、`load_components`、`_bind_route_tools`、`start_plan`、`continue_plan`、`query_terms`、`load_kb`、`search`、`load_vocabulary`、`ProfileStore`、`seed_store`、`plan_merge`、`read_upload`、`render_profile`、`update_profile`、`render_plan_result`、`snapshot_fixed`、`TX_CONF_OSM`、`TX_CONF_SNAPSHOT_ONLY`、`TX_CLI_QUOTE_HIDDEN`、`USER_AGENT`、`WIRE_USER_AGENT`、`fmt_pct`、`load_rider_profile`、`validate_plan_response` 與其他。
  - 沒有定義、但以文字存在於 B3 的程式或測試中的都是值或代碼（`ANTHROPIC_API_KEY`、`refuel_unsupported`、`break_blocked`、`planner_unavailable`、`preparation_failed`、`routing_unavailable`、`R4_NO_SOURCE`、`target_gpx_not_round_trip`、`role_status` 等）或模組名（`http_transport`、`mtc_app`、`moto_copilot`）。`PL`、`PM`、`VA` 是 §3 Mermaid 的節點代號，不是程式。
  - 路徑：只有 `app/ui0_*.py`、`derivation-spec-*.md`（萬用字元的寫法）與本 worklog（本 commit 新增）不是單一的既有檔；其餘都存在於 `9fefbb7`。
- 沒有發現語義不同而沒有紀錄的分階段實作（AF-2 不成立）。

## 8. 掃描

### 8.1 全文的舊標記（AC(2)，CL-DOC-10 AC(2) 的方式）

以 `stale.py`（scratchpad）掃描全文的「現況（2026-12-0[1-4]」「現況（2026-11-」「現況（程式基線」`d5f157b`、`b4ed9c6`、`2141ab4`、`9cc4773`、「不能規劃」「尚未實作」「還沒有接上」「正式入口在 v1」「期末補上」`W-PLN-ACQ`、`W-APP-CONF`、`BLOCKED`、`NOT RUN`、「即時取得」「規劃工具呼叫」「工具呼叫規劃」，共 221 筆。分類：

| 範圍 | 筆數的組成 | 判定 |
| --- | --- | --- |
| 檔首第 10～43 行（2026-12-03／11-28／11-26／11-15 的區塊） | `d5f157b`、`b4ed9c6`、`9cc4773`、「尚未實作」「不能規劃」`BLOCKED`、`NOT RUN` 等 | **歷史紀錄（已標明）**：每一段前有「以下是 …… 的狀態紀錄（歷史，不是現況）」，位元相同 |
| §13（Change Log 既有的列、§13.1～§13.5） | 各種舊標記 | **歷史紀錄（已標明）**：保留區塊，位元相同 |
| §2.4、§3、§3.1、§4.1、§4.3、§5、§8、§9.1、§9.7、§12、Conclusion 中的「即時取得」「W-PLN-ACQ」「規劃工具呼叫」 | TX-R1-1～TX-R1-4 的文字與「Planner 不規劃工具呼叫」 | **已更新**（R1 處置的固定文字） |
| §4.3 第 385 行「Planner 規劃工具呼叫（Algorithm 1 第 08 行）」 | 課程框架的設計欄 | **仍然正確**（設計描述）；同表第 394 行的現況欄寫沒有實作（D-61） |
| 各處的「`live` …… NOT RUN（TI-CONF-LIVE-RUN）」「以真實 GPX 經介面上傳 NOT RUN」「以真實 GPX 執行命令列 NOT RUN」與 §10「需要授權」表的「NOT RUN（本次）」 | — | **已更新**（B3 的現況） |
| §4.1 第 320 行、§5 第 599 行、§9.1 第 1120 行、§12 第 1795 行「產品中的真實路線請求 NOT RUN」 | — | **仍然正確**：B3 沒有任何產品中的真實路線請求（W-LIVE-2 只用快照；TI-CONF-LIVE-RUN） |
| §6.2 第 814 行、§9.7 第 1376 行的 `b4ed9c6` | 「自 `b4ed9c6` 起沒有修改」 | **仍然正確**（`git diff` 核對） |
| §8 第 1088 行的 `2141ab4` | 「自 `2141ab4` 起沒有變更」與當時的核對紀錄 | **仍然正確** |
| §9.1 第 1144 行的 `9cc4773` | 「`pyproject.toml` 自 `9cc4773` 起沒有變更」 | **仍然正確** |
| §9.2 第 1191、1192、1194、1196、1202、1204 行 | 「程式基線 `9cc4773`／`b4ed9c6` 匯入……」 | **歷史紀錄（已標明）**：句中寫明基線；同一格的 B3 現況以單一標記另寫 |
| §9.1 第 1146 行「§13.4、§13.5 寫的 NOT RUN 與 BLOCKED 是當時的紀錄」與第 1146 行的「2026-11-28 的現況註記」 | — | **歷史紀錄（已標明）** |
| §4.1 第 338、354 行、§4.2 第 376 行、§5 第 411 行的「2026-11-26／11-28 的現況註記」 | — | **歷史紀錄（已標明）**（帶日期的註記；DOC-6／DOC-1 的文字） |
| §9.3、§9.4 第 1212、1271 行「現況以 §9.7 為準（2026-11-26）」 | — | **歷史紀錄（已標明）**：§9.3、§9.4 是保留的計畫內容，不修改 |
| §9.1 第 1128 行、§9.6 第 1361 行、§9.7 第 1397 行「不帶 `--config` 時不能規劃」 | — | **已更新**（B3 的行為） |
| §9.7 第 1397 行的 `W-APP-CONF` | 「SPEC-CONF 的 CONF-4、CONF-5（W-APP-CONF）」 | **已更新**（work item 名稱的引用） |
| §9.7 第 1423 行 TI-SRC-MULTICOUNTY「尚未實作」 | — | **仍然正確** |
| §11 第 1767、1773 行 C3 的 `BLOCKED` | 技術檢查表的「結果」欄逐字取自紀錄，第 1773 行寫明是當時的紀錄 | **歷史紀錄（已標明）** |
| §9.7 第 1369、1418 行 | 狀態用語的定義與表 2 的標題 | **已更新** |
| 未加日期的「現況：」（§5 第 487 行、§6.1 第 779～782 行、§6.2 第 825 行、§6.3 第 911、956 行、§12 E1／E2 的列） | 已完成的 E1、E2 與凍結的事實 | **仍然正確**（B3 沒有改變這些已完成的事實） |

另外核對 DOC-11 的段落（§5「歷史 GPX 保存區（SPEC-ING）」、§7「知識庫與詞彙表（SPEC-KB）」、§12 DOC-11 的列、Conclusion）：除了 Contribution 1（第 6.10 節）之外，沒有與 B3 矛盾的現況陳述；§7 第 1000 行的「實際執行的紀錄見 §11」與 §11 一致。修改後全文沒有與 §9.7、§11 矛盾的陳述（本 Executor 的判斷）。

### 8.2 E-4 用語（v1 E-4 的詞再加 `即時`、`官方`、`維基百科`、`E1 Lite`、`E2`、`一般的重型機車`、`已接上`）

以 `git diff -U0` 的新增行掃描（`e6scan.py`），並人工讀過全文的對應段落：

| 詞 | 命中 | 分類 |
| --- | --- | --- |
| P90／百分位 | 0 | — |
| 警特報 | 1 | §7 的設計句「氣象署預報與警特報說明」（知識庫的最小集合），不是把 ≥70% 規則稱為官方警特報 |
| Google Maps／一般導航 | 0 | — |
| 只留在 | 1 | 「本系統不宣稱檔案只留在使用者的電腦上」（否定句，符合 §6.0） |
| PASS | 20 | 都是 audit record 的結論（`audit … PASS`）、規則 1～5 的三值結果，或「沒有任何一項是 PASS」「不把……記為 PASS」的否定句；沒有用在 AB、OC-1、E1 Lite、E2 或產品 |
| 已驗證 | 3 | 「已驗證的步驟」（§10 的小節名，HR-1 的用語）兩筆；「不宣稱這組設定已驗證」（否定句） |
| 即時 | 24 | 都是「即時取得：沒有實作／放掉」、「不是規劃時的即時資料」「沒有即時路況來源」等否定或放掉的陳述；沒有寫成已有即時資料 |
| 官方 | 1 | 「Anthropic 官方的 Python SDK」（套件的來源），與警特報無關 |
| 維基百科 | 1 | 「詞彙表的出處是維基百科條目，2026-12-04 取得（D-52）」（RS-DOC3-4 的寫法） |
| E1 Lite／E2 | 202 | 既有實驗的引用；W-LIVE-2 與技術檢查都寫「不是 E1 Lite 或 E2 的結果」 |
| 一般的重型機車 | 2 | D-54 的原句「一般的重型機車，不是騎士的車」 |
| 已接上 | 0 | — |

其他 §6.0 的條件：`ETA_safe` 沒有新的寫法；啟發式規則（折返判斷、鄉鎮對應、熟悉度）沒有寫成已驗證；Snapshot Mode 的結果標「資料快照」，預報與暮光終寫「當天取得的快照」；設計寫定的功能與現況分開寫。

### 8.3 E-6 私有資料與憑證

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- `git diff -U0` 的新增行：座標樣式（兩個帶四位以上小數的數）**0**；時刻樣式 `[0-2]?\d:[0-5]\d` **0**（§10 的 `HH:MM` 是占位字，不符合樣式）；`C:/Users`（與 OS 使用者名稱）**0**；`data/private` **0**；`live2-data`、`cwa-probe-raw` **0**；`sk-ant-` **0**；`CWA-` 後接十六進位 **0**。
- 本 worklog 以同樣的樣式人工核對：沒有座標、時刻（只有指令輸出的耗時 `0:11:40` 與 Streamlit 啟動訊息以外的時刻都沒有寫入）、使用者名稱的路徑或金鑰。

## 9. Verification（self-verification；不是 independent audit）

### 9.1 保留的文字（AC(6)）

以 `blocks.py`（scratchpad）在修改前後計算 SHA-256：

| 區塊 | 修改前 | 修改後 |
| --- | --- | --- |
| §3 的 Mermaid | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 相同 |
| §3.1 的 Mermaid | `2b65a551ba1d5c87752b8f78decfb813470cce88ea3c0af41e9d5e9a3f3dd6b6` | 相同 |
| Algorithm 1（34 行） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 相同 |
| §13.1～§13.5（348 行） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 相同 |
| Change Log 表（修改前的 50 行；修改後取前 50 行） | `c6bcbfeb910a690c6e26d698dc7c26da1c8296aa1fc6ad04732abff4e9f04dd0` | 相同（修改後 51 行，只在表尾新增一列） |

另外以 `git show HEAD:DESIGN.md` 比對：§9.3（59 行）、§9.4（28 行）、§13.1 到檔尾（348 行）、檔首的歷史區塊（2026-12-03 起的 33 行）都相同；§9.1 的表只有第 2 欄（位置）改變，「範圍」欄不變；§1、§2 只有第 142 行（§2.4 的括號）改變。

### 9.2 範圍（AC(8)、E-5）

- 本 commit 的檔：`DESIGN.md`、`docs/governance/records/worklog/issue-94.md`（`git commit --only`）。
- `DESIGN.md` 的 hunk（`git diff -U0`，以新檔的行號）：檔首 1（新 3～11）；§2.4 1（142）；§3 9；§3.1 1（263）；§4.1 4；§4.2 1（326，狀態句）；§4.3 2；§5 6（不含 DOC-11 的小節）；§6.2 1（814）；§6.3 1（865）；§7 1（984，DOC-11 之前既有的狀態句）；§8 8（Algorithm 1 區塊之外）；§9.1 9；§9.2 3；§9.5 2；§9.6 2；§9.7 14；§10 12；§11 2；§12 11；Conclusion 2（Contribution 1 依 DD-DOC3-4；末尾一句）；Change Log 1（表尾）。每個 hunk 都在 §5.2 分配給 DOC-13 的位置或 DD-DOC3-4 的例外。
- 沒有修改 `tests/`、`src/`、`app/`、`experiments/` 或任何其他檔。

### 9.3 測試（E-1）

`git grep -n -E "DESIGN\.md|README\.md|UI_CR01_DELTA" -- tests src app` 有命中：`src/` 與 `app/` 的命中都是 docstring 或註解；`tests/test_app_page.py`、`tests/test_app_results.py` 讀 `docs/ui/UI_CR01_DELTA.md`（DOC-12 的檔，本 Ticket 沒有修改）；`tests/test_e2_analysis_plan_v2.py`、`v3.py`、`tests/test_e2_groups.py` 以 `_at_commit`／`git show 222666a:DESIGN.md` 讀固定 commit 的 `DESIGN.md`；`tests/test_e1_freeze.py`、`test_e2_runner.py`、`test_pln_live.py` 的 `README.md` 是暫存資料夾中的合成檔或參數字串。沒有測試讀取工作樹的 `DESIGN.md`，所以本 Ticket 的修改不影響測試；完整 pytest 已在 B3 的全新 checkout 執行（17377 passed，第 5.2 節）。

### 9.4 Commit

`git add docs/governance/records/worklog/issue-94.md` 之後 `git commit --only -F <UTF-8 訊息檔> -- DESIGN.md docs/governance/records/worklog/issue-94.md`。訊息為英文，第一行 `[Modify] – …`（en-dash），不含 Co-Authored-By 或任何 Claude 標記；沒有 push。

## 10. Concerns 與交接

| # | 內容 | 交給 |
| --- | --- | --- |
| C-1 | §10 與 README（DOC-12，`5327dde`）的指令字串：README 的每一行指令都在 §10 中逐字出現。表現方式的差異：README 以程式碼區塊列出設定檔的 JSON 形式與 `plan`／`seed` 的 argparse usage；§10 以文字列出設定檔的鍵，命令列寫成完整的呼叫形式（含 `PYTHONPATH=src .venv/Scripts/python.exe` 與占位字）。內容沒有矛盾 | SIA（AC(4) 的「差異交 SIA」） |
| C-2 | W-LIVE-2 的 S-B1 的檢索與實際支出 NOT VERIFIED；四次的 `citations` 都是空的。本文件只陳述，不判定 AB-9／⑥ | W-OC1-JUDGE |
| C-3 | Conclusion 的 Future Work（DOC-11 的文字）沒有列 R-1（第 08 行的工具呼叫、即時取得）與 `live` 的缺口。它們沒有與 B3 矛盾，加入不在 DOC-13 的分配內，所以沒有改；§9.7 與 §12 已揭露 | DA（是否需要另一個修改；CC-DOC3-2 允許但分配給 DOC-11） |
| C-4 | TI-E2-TIME-SECONDS、TI-S2-SIM-NOTE：`DESIGN.md` 原本沒有提到，依「不做，維持紀錄」沒有新增。§6.4 (6) 的「依紀錄更新或維持」讀成維持 | SIA |
| C-5 | Scratchpad 與並行的 DOC-12 共用：scratchpad 中的 `pytest.log`（`669.70s`）不是本 Ticket 的輸出；本 Ticket 的 pytest 結果取自本 session 的背景工作輸出（`700.66s`）。兩者都是 17377 passed | 記錄 |
| C-6 | 正式入口的畫面只核對了不帶 `--config` 的情形；以設定檔的畫面依 W-LIVE-2 的紀錄引用，本 Ticket 沒有重新執行 | 記錄 |

## 11. NOT RUN／BLOCKED／NOT VERIFIED

- NOT RUN（本 Ticket）：以設定檔啟動正式入口、以真實設定與 GPX 執行命令列、`history seed` 的實際執行、`experiments/` 下的任何腳本、任何 LLM 或氣象署請求。
- NOT VERIFIED：Windows／Python 3.11.2 以外的環境；W-LIVE-2 的 S-B1 的檢索、實際支出與網路層的請求；API 的實際帳單；說明被規則 5 拒絕的頻率；OSMF Attribution Guidelines 的符合程度；臺中市、嘉義縣、嘉義市的鄉鎮代號核對；氣象署每個授權碼的請求上限（TI-CWA-LIMIT）。

## 12. 回報摘要

DOC-13 cycle 1：`DESIGN.md` 的 DOC-13 位置以 B3（`9fefbb7`）同步，R-1 依 D-61 寫成放掉、不是完成，§10 依 HR-11～HR-15 實際執行並改寫，§11 新增 W-LIVE-2，§12 更新與新增的列依 §6.4 (6)、(7)，保留區塊位元相同。狀態 DONE_WITH_CONCERNS（第 10 節）。

## 13. P8：R1 結果

- 受審的 commit：`24c9e24`（`DESIGN.md` 與本 worklog）。
- R1（cycle 1，`primary_reviewer` agy）：**Verdict: PASS**。Record `docs/governance/records/audit/issue-94-c1-r1.md`；run record `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 435（commit `34da08d`）。Blocking findings 0；non-blocking findings 2，都是 Low：

| ID | 內容 | Disposition |
| --- | --- | --- |
| R1-94-01 | §10「需要授權、本次沒有執行」的 `history seed` 列只引用 CL-ING-12，沒有展開 `role_status` 的規則（`provisional` 時拒絕；角色由使用者依 manifest 的雜湊確認） | accept-as-is；交 SPEC-DOC v3 的 SIA 判斷 `DESIGN.md` 與 `README.md` 兩份文件是否互補 |
| R1-94-02 | §10「正式入口的設定檔（`--config`）」沒有逐一列出所引用資料檔的格式識別字串（`README.md` 有列） | accept-as-is；同上，交 SIA |

- 本 worklog 第 10 節的 concerns：C-1、C-3、C-4 交 SPEC-DOC v3 的 SIA；C-2 交 W-OC1-JUDGE。C-5、C-6 維持記錄。R1 對 C-1～C-6 的判斷：都不是 finding（audit record 第 4 節）。
- 派工者補驗 R1 的 NV-1（事件 435）：在 `9fefbb7` 與 `24c9e24` 的 `DESIGN.md` 中，兩個 Mermaid 區塊與 Algorithm 1 區塊在新檔中逐字存在；§13（Change Log 起至檔尾，含 §13.1～§13.5）的差異只有 Change Log 的一列新增（difflib：一個 insert，0 個 replace／delete）；私有檔計數 0。NV-2 的完整套件由派工者的 `fs94`（`24c9e24`）提供。
- 筆誤：R1 沒有指出本 worklog 的筆誤，本 Executor 也沒有發現，所以沒有「P8 更正」。R1 的掃描數字與本 worklog 不同處是範圍不同，不是筆誤：第 8.2 節的 E-4 只掃 `git diff` 的新增行（PASS 20 筆），R1 掃非歷史的全文（PASS 67 筆）；第 9.1 節的 §13.1～§13.5「348 行」是含結尾換行分割後的元素數，R1 寫實際的 347 行，兩者的 SHA-256 相同。
- 本節只修改本 worklog；`DESIGN.md` 沒有改。
