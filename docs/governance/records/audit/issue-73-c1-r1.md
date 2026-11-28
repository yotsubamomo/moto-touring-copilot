# Independent Audit Record — Issue #73（SPEC-DOC v2 DOC-6），Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（`docs/governance/records/decisions/derivation-spec-doc.md` §5 DD-DOC-1～DD-DOC-5、ST-\*、WD-\*、HR-\*、§6.0、§14 CL-DOC-1～7、§15.1～§15.7，commit `c91eb00`）→ GitHub Issue #73（DOC-6，body UTF-8 SHA-256 `642df77d2252be42c8aea04ff49300d58b78c1ce6328ab4e3319c691b51be6db`）；併計 DA 裁決 `docs/governance/records/decisions/decision-20261128-issue73-qda.md`（`f055a2f`，C-1～C-3） |
| Subject | Worktree `ag73r1`，detached HEAD `61407847b6c8bc12f1043b1636b42b03442c0e7b`；BASE `15c6cca289af446f503047544744486d10148743`；受審實作 commit **`a5a138d357fcc362c1c34bc02ee3c802dc8bb727`**（只含 `DESIGN.md`、`README.md`；`git diff --quiet a5a138d HEAD -- DESIGN.md README.md` exit 0）；worklog `docs/governance/records/worklog/issue-73.md`（`769ada0bfccec75d3cd1b56678e90042705051fc`） |
| Audit 種類 | Ticket independent audit，**R1**，cycle 1（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy） |
| 高風險類別 | H-3、H-2（SPEC-DOC v2 §15.3 DOC-6 表標示） |
| Run record 參照 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 257、261、**262**；§8.1） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings §5）

| 項目 | 說明 |
| --- | --- |
| (a) Context independence 四項 properties | (1) 獨立對話：本審查在全新 agy conversation（以 `--new-project` 啟動）中執行，未繼承 Executor 對話歷史；(2) 無共用可變狀態：在獨立唯讀 worktree `ag73r1` 檢視受審 commit `a5a138d`，不修改受審檔或測試；(3) 獨立執行證據：自行撰寫雜湊、用語、隱私與突變腳本並自行執行目標 pytest 與契約 CLI，不以 Executor worklog 代替證據；(4) 角色獨立：agy 為 Bindings m8 首選 `primary_reviewer`（run record 事件 30）。本次派工（事件 262）之 session binding 證據由派工者於回傳後核對並記入 run record（Bindings §3.3 (3)），本 reviewer 記為 NOT VERIFIED（pending dispatcher）。 |
| (b) Model diversity | Executor（`gov-executor` `a08112dae042e3857`）：`claude-opus-5-5` / `high`（run record 事件 257、261；bounded `gov-investigator` `ae14c02640f4e7c48` 為 `claude-sonnet-5-5` / `high`）。Primary Reviewer（本 session，agy）：`Gemini 4 Neon (Medium)`（`gemini-4-neon-medium`）。因本次派工之 binding 證據尚待派工者核對，本 record 記為 **no model diversity claim**。 |

## 2. 審查範圍與自行執行的檢查

本審查涵蓋 DOC-6 表列範圍 (1)–(5)、AC (1)–(6)、§6.0 共通規則（E-1～E-8）、§15.2 共通規則（含用語與隱私）、DD-DOC-4 保留文字、DD-DOC-5 BLOCKED 呈現、CL-DOC-7 外部連結限制、DA 對 C-1～C-3 的裁決（`f055a2f`，不重開），以及 Executor 的 C-4～C-7。未讀取 worktree 以外之專案路徑（除本 session 專屬 agy scratch 目錄外），未連線網路，未執行 `experiments/` 下任何腳本，未啟動 Streamlit。

| # | 檢查項目與指令 | 結果 |
| --- | --- | --- |
| 1 | `git diff --name-only 15c6cca a5a138d`、`git show --stat a5a138d 769ada0`、`git diff --quiet a5a138d HEAD -- DESIGN.md README.md` | 只有 `DESIGN.md`（215 行變更）與 `README.md`（37 行變更）；`769ada0` 只新增 `docs/governance/records/worklog/issue-73.md`；worktree 中兩檔與 `a5a138d` 相同（exit 0）。 |
| 2 | 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 | **`0`**（exit 0）。 |
| 3 | 目標 pytest（`-q`，前景，`-p no:cacheprovider --basetemp=<agy scratch>/pytest_run1`）：12 個指定測試檔（`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`） | **`2011 passed in 168.47s (0:02:48)`**，exit 0。 |
| 4 | 目標 pytest（`-q -rxX`，前景，`-p no:cacheprovider --basetemp=<agy scratch>/pytest_run2`）：同上 12 個測試檔 | **`2011 passed in 345.99s (0:05:45)`**，exit 0；無任何 xfail / xpass / skip 輸出。 |
| 5 | xfail/skip 標記掃描：`git grep -n -E "pytest\.mark\.(xfail\|skip\|skipif)\|pytest\.(xfail\|skip)\(" -- <上述 12 檔>` | 0 筆命中（exit 1）。 |
| 6 | 契約 CLI（§10／README 已驗證步驟之一）：`PYTHONPATH=src python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`。 |
| 7 | `rule3_provider` 匯入邊界：`git grep -n "rule3_provider" -- src app experiments` | `app/` 為 0 筆；僅見於 `src/moto_copilot/planner/rule3_provider.py`、`experiments/e2/`（`runner.py`、`run_e2.py`）及 `experiments/e2_data/build_data.py`，與 `DESIGN.md`/`README.md`「只接到 E2 的程式」陳述一致。 |
| 8 | §9.1 與追蹤檔案一致性：比對 `git ls-files src app experiments` 與 `a5a138d:DESIGN.md` §9.1 | 未列入檔案數 **`0`**；`git diff --quiet 9cc4773 b4ed9c6 -- app` exit 0；`git diff --quiet 0a2118f a5a138d -- pyproject.toml` exit 0（`pyproject.toml` 自 2026-11-27 `issue-46.md` §8.1 驗證後無變更）。 |
| 9 | 獨立腳本（agy scratch `audit_verify.py`、`audit_verify2.py`）：逐節與保留區塊 SHA-256 跨 `b4ed9c6`、`63335d5`、`15c6cca`、`a5a138d` 比對 | **全部成立**：(1) 變更區段僅限 DOC-6 分配區段（檔首、§4.1、§4.2、§5 含 GPX 流程、§6.1～§6.3、§7、§9.1、§9.2、§9.5、§9.6、§9.7、§10 含新增「需要網路、本次沒有重新執行」小節、§13 Change Log 一列）；未變更區段 25 個；(2) DD-DOC-4 保留區塊位元相同：Algorithm 1（`4d0f167cbdcf91fd`）、§3 Mermaid（`baa9c213fd1923ed`）、§1–§3.1（`8ccf6b314bca4e92`）、§13.1–檔尾（`e8d2e24c0099436e`）、2026-11-26 檔首現況區塊逐字保留且前加歷史標記；(3) DOC-5（`63335d5`）§11–§12 位元相同（`9784bec81fbb427026c26bca54fb8da4b6fea70a53b84b533f2ffc0fcdb518f3`），DOC-5 Change Log 列完整保留於 DOC-6 列之前；(4) §4.2／§6.2／§6.3 七處加句行（`15c6cca` L336、L764、L833、L848、L891、L893、L897）全數為嚴格 `insert_only=True`。 |
| 10 | 獨立用語與隱私掃描（`DESIGN.md` 新增 124 行、`README.md` 新增 25 行） | 隱私樣式（座標、本機路徑、`data/private`、`data/bmw`、`sk-ant-`、`CWA_API_KEY=`、`T[0-9]{3}`、`.gpx`）：兩檔皆 **0 筆**。用語詞表命中：`DESIGN.md` 28 筆、`README.md` 5 筆，逐筆覆核皆為否定句、ST-7 允許的 audit／gate PASS、計畫時程未來式、HR-\* 小節名或既有知識庫清單，**0 筆違規**。 |
| 11 | README 資料來源／授權與外部連結核對 | 站點快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 的 `attribution` 與 `source` 欄位（`dataset`、`dataset_id`、`dataset_updated`、`licence`、`provider`、`retrieved`、`url`）及 `CL-WX-3` 的 `dataset`/`license` 皆逐字出現於 README（去反引號後比對全為 `true`）；CWA、Valhalla、Nominatim 標為 NOT VERIFIED（符合 DA 裁決 C-3）；新增可點擊外部連結數 **`0`**（CL-DOC-7）。 |
| 12 | 目標突變驗證（於 agy scratch 複本執行 4 項突變） | M1（將 E2 改為已執行）→ 抓到 `e2_marked_done`；M2（加入 `ETA_safe 是 P90`）→ 抓到 `added_P90`；M3（修改 Algorithm 1 第 01 行）→ 抓到 `preserved_modified:Algorithm 1`；M4（修改 §11 DOC-5 區塊）→ `15_eq_a5=False`、`63_eq_a5=False`。4/4 突變皆被捕捉。 |
| 13 | §10 CLI 參數與 §9.2 AST 匯入覆核 | §10 中 `probe.py`、`live_check.py`、`run_e2.py` 的參數與原始碼 `argparse` 一致；§9.2 發現兩處非 `src/` 匯入省略（見 Finding R1-73-02），§9.7 前言發現一處欄名誤植（見 Finding R1-73-01）。 |

註：依派工指示，本 agy session **未執行完整 pytest 套件**（亦未執行 `tests/test_app_*.py` 或啟動 `streamlit`），原因為既知 agy sandbox 中完整套件與 Streamlit 會停滯及 `os.mkdir` 權限問題（Run 6 事件 35；Run 7 事件 23、41、212）。完整套件結果由派工者另行於 run record 提供；三個 Streamlit 入口的 headless 健康檢查係依 `issue-73.md` §8.1 紀錄與原始碼判定。

## 3. DOC-6 AC、範圍與高風險類別（H-2、H-3）核對

### 3.1 DOC-6 AC 逐項判定

| AC | 判定 | 證據摘要 |
| --- | --- | --- |
| (1) §9.7 每列有依據；無未實作或無驗收證據項目寫成完成 | **成立** | §9.7 兩張表每列對應 `issue-73.md` §7.3 來源與實際追蹤檔／phase acceptance／audit PASS；規則 3 標明「已實作（以合成資料測試）；只接到 E2 的程式」；E1 Lite 標明已正式執行（結果只在 §11）；E2 第一階段凍結、Pilot 與正式 E2 標 NOT RUN；第二表每列皆寫明缺什麼與由誰解決（DD-DOC-5）。（前言欄名誤植屬非阻斷 Low，見 R1-73-01。） |
| (2) §15.2 用語全部成立 | **成立** | `ETA_safe` 不稱 P90／百分位數且寫明無涵蓋保證；≥70% 不稱官方警特報；不宣稱個人配速比 Google Maps 準；啟發式門檻（100 m／200 m／1 m、折返門檻）不稱已驗證；隱私不宣稱只留本機；技術檢查（探測、W-PLN-LIVE-1、C3）明確區分於 E1 Lite／E2；無 E2 結果；現況與計畫分離；無座標／行程代號／騎乘日期。 |
| (3) How to Run 每一個「已驗證」指令有執行紀錄 | **成立** | `issue-73.md` §8.1 記錄 6 項指令（pytest、契約 CLI、三組 Streamlit 入口健康檢查、prototype 伺服器）之指令、exit code 與輸出摘要；需網路／金鑰／私有資料／付費步驟均未標為已驗證；安裝步驟依 DA 裁決 C-1（`f055a2f`）置於「需要網路、本次沒有重新執行」並引用 `issue-46.md` §8.1（`pyproject.toml` 無變更）。 |
| (4) 出處與授權文字與快照 `source` 一致 | **成立** | 程式比對 `stations-cpc-20261128.json` 與 `CL-WX-3` 全數吻合；CWA／Valhalla／Nominatim 依 DA 裁決 C-3 記為 NOT VERIFIED。 |
| (5) §5.3（DD-DOC-4）保留文字位元相同 | **成立** | Algorithm 1、§3 Mermaid、§1–§3.1、§13.1–檔尾、2026-11-26 檔首區塊均位元相同；§4.2／§6.2／§6.3 加句為嚴格插入；§9.1 既有列「範圍」欄未改。 |
| (6) `git diff` 只含分配區段 | **成立** | `git diff --name-only 15c6cca a5a138d` 只有 `DESIGN.md`、`README.md`；逐節雜湊確認僅 DOC-6 分配區段與 Change Log 一列變動；§11–§12（DOC-5）位元相同於 `63335d5`。 |

### 3.2 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0；`DESIGN.md`、`README.md` 新增行掃描座標、本機路徑、`data/private`、`data/bmw`、`T[0-9]{3}`、`.gpx` 均為 0 筆；E2 路線僅稱「四條公開路線」／「公開地標」；隱私敘述採 NFR2 形式，未宣稱檔案只留在使用者電腦上。**通過。**
- **H-3（實驗與宣稱的誠信）**：檔首、§4.1、§4.2、§5、§6.1–§6.3、§7、§9.1、§9.2、§9.5–§9.7、§10 與 `README.md` 之每項狀態陳述皆與 `b4ed9c6`/`a5a138d` 程式及已接受紀錄（SPEC-SRC／WX／E2 phase acceptance、W-E1-RUN audit PASS、D-1～D-26）一致；E1 Lite 數字僅在 §11；E2 維持 NOT RUN 且無任何結果；技術檢查均標明非 E1 Lite／E2 結果；§15.2 用語全部成立。**通過。**

### 3.3 Executor Concerns（C-4～C-7）判定

C-1～C-3 已由 Design Authority 於 `decision-20261128-issue73-qda.md`（`f055a2f`）裁決，無新證據故不重開。對 C-4～C-7 之獨立判定：

| ID | 判定 | 理由 |
| --- | --- | --- |
| **C-4** | **Within contract** | `README.md:93-94` 兩個 URL（`https://data.gov.tw/dataset/6065`、`https://data.gov.tw/license`）來自站點快照 `attribution`/`source.url` 與 `CL-WX-3` 原文，均以反引號包住、非可點擊 Markdown 連結（`new_clickable_external = []`），且未發出網路請求、可用性記為 NOT VERIFIED，同時符合 AC (4) 與 CL-DOC-7。 |
| **C-5** | **Within contract** | `DESIGN.md:1365` 已如實標明 2026-11-28 執行使用既有 `.venv` 而非全新虛擬環境；配合 DA 對 C-1 的裁決與 `pyproject.toml` 未變更，無誤導。 |
| **C-6** | **Within contract** | 以 scratch 複本加 `git merge-file` 合併 DOC-5 後，§11–§12 與 `63335d5` 位元相同（SHA-256 `9784bec8…f3`），DOC-5 與 DOC-6 兩列 Change Log 皆完整且順序正確，未造成覆寫或污染。 |
| **C-7** | **程序偏離（非阻斷，無實質影響）** | `gov-investigator`（`ae14c02640f4e7c48`）Q10 搜尋路徑誤含 `docs/handoff/`；該目錄非私有資料亦未被修改，Executor 已於 worklog §2 透明揭露、未採用其結果並自行重新核對所有引用事實。不影響受審 subject 的正確性，無需修正。 |

## 4. Findings

無 Critical／High／Medium 或任何 **blocking** finding。發現 2 項 **Low（non-blocking）** 細節：

| ID | Severity / Blocking | 證據（檔案與行號） | 契約依據與問題說明 | Required fix / Disposition & Owner |
| --- | --- | --- | --- | --- |
| **R1-73-01** | **Low** / **non-blocking** | `DESIGN.md:1289`、`DESIGN.md:1293`（commit `a5a138d`） | §9.7 前言寫「『真實資料或請求』一欄的執行都是技術檢查或實驗的資料準備，不是產品的執行」，但下方第一張表只有四欄（`模組或能力 \| 位置 \| 狀態 \| 說明`），並無名為「真實資料或請求」的欄位（相關內容係寫於「說明」欄中）。不影響任何狀態真實性或 §15.2 用語規則。 | **Disposition**：Accept-as-is（不阻擋 DOC-6 結案）；於 DOC-8（W-DOC-FINAL 第二部分）將該句改為「『說明』欄中以真實資料或請求執行過的項目都是技術檢查或實驗的資料準備……」。**Owner**：Orchestrator（轉交 DOC-8 Executor）。 |
| **R1-73-02** | **Low** / **non-blocking** | `DESIGN.md:1126-1127`（commit `a5a138d`）；`experiments/e2_data/build_data.py`（AST 匯入 `runner`）；`experiments/pln_live/live_check.py:74-75`（匯入 `mtc_demo`） | §9.2 模組依賴表中，`experiments/e2_data` 列之 `build_data.py` 未列出對 `experiments/e2/runner.py`（`runner`）的匯入，`experiments/cwa_probe`／`experiments/pln_live` 列之 `live_check.py` 未列出對 `app/mtc_demo`（`mtc_demo`）的匯入（§10 已正確寫出 `PYTHONPATH="src;app"`）。兩者皆不影響隔離邊界（`town_oracle.py` 與 `oracle.py` 之不匯入聲明皆經 AST 確認成立）。 | **Disposition**：Accept-as-is（不阻擋 DOC-6 結案）；於 DOC-8 視需要補齊該兩列之非 `src/` 依賴。**Owner**：Orchestrator（轉交 DOC-8 Executor）。 |

## 5. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 R1 派工（事件 262）之 session binding 證據 | 依 Bindings §3.3 (3)，由派工者於本 session 回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件與 `tests/test_app_*.py`／Streamlit 互動啟動 | agy sandbox 中完整套件與 Streamlit 會停滯及發生權限問題（Run 6 事件 35；Run 7 事件 23、41、212）；完整套件由派工者另行提供於 run record | Orchestrator（派工者） |
| 外部 URL（保留之 YouTube／GitHub 連結與反引號內 `data.gov.tw` URL）的可用性與內容 | 派工與 CL-DOC-7 禁止發出網路請求（既有 tracked item `NV-DOC-EXT`） | 不適用（依 CL-DOC-7 不於文件 Ticket 核對） |
| 氣象署開放資料、Valhalla、Nominatim 之授權條款與 attribution 文字 | 專案紀錄中尚未收錄，已由 DA 裁決 C-3 derive Lightweight 工作 `W-DOC-LIC`（D-27）於 DOC-8 前處理 | Design Authority / Orchestrator（W-DOC-LIC） |
| 任何需讀取私有騎乘資料（`data/`）或 `.env` 之查證 | 本 worktree 無 `data/` 與 `.env`，且依 RB-7 禁止讀取 | acceptor（RB-7） |

Verdict: PASS
