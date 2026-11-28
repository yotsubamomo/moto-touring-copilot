# Independent Audit Record — Issue #74（SPEC-DOC v2 DOC-7），Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（`docs/governance/records/decisions/derivation-spec-doc.md` v1 §5 DD-DOC-1～DD-DOC-5（特別是 DD-DOC-4）、ST-\*、WD-\*、AF-\*、§6.0 E-1～E-8、§14 CL-DOC-1～7；v2 §15.1～§15.7（特別是 §15.2 與 §15.3 DOC-7 表），commit `c91eb00`）→ GitHub Issue #74（DOC-7，body UTF-8 SHA-256 `3bb429fec393d1bb56fb15c4104cbe608a2ef938d1fad33f36b6ffc0bdc8b528`） |
| Subject | Worktree `ag74r1`，detached HEAD `4549b05`；BASE `2141ab4`；受審實作 commit **`1531dab`**（parent `dbf7e2c`；`git diff --quiet 2141ab4 dbf7e2c -- DESIGN.md` exit 0，`git diff --quiet 1531dab -- DESIGN.md` exit 0；`1531dab` 僅修改 `DESIGN.md`，40+／31−）；worklog `docs/governance/records/worklog/issue-74.md`（`e9ef80e`） |
| Audit 種類 | Ticket independent audit，**R1**，cycle 1（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy） |
| 高風險類別 | **H-3**（SPEC-DOC v2 §15.3 DOC-7 表標示；`decision-20261117-high-risk-categories.md` §3.3、§5） |
| Run record 參照 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 30、261、**270**；§8.1） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings §5）

| 項目 | 說明 |
| --- | --- |
| (a) Context independence 四項 properties | (1) 獨立對話：本審查於全新 agy conversation（以 `--new-project` 啟動）中執行，未繼承 Executor 對話歷史；(2) 無共用可變狀態：於獨立唯讀 worktree `ag74r1` 檢視受審 commit `1531dab`，不修改受審檔或測試（僅新增本 audit record）；(3) 獨立執行證據：自行撰寫並執行雜湊、用語、隱私、`path:line` 抽查與目標突變腳本，並自行執行兩次目標 pytest 與契約 CLI，不以 Executor worklog 代替證據；(4) 角色獨立：agy 為 Bindings m8／m9 首選 `primary_reviewer`（run record 事件 30）。本次派工（事件 270）之 session binding 證據由派工者於本 session 回傳後核對並記入 run record（Bindings §3.3 (3)），本 reviewer 記為 NOT VERIFIED（pending dispatcher）。 |
| (b) Model diversity | Executor（`gov-executor` `a0df9800f4b66c231`）：`claude-opus-5-5` / `high`（run record 事件 261、270；正式 binding 由派工者核對）。Primary Reviewer（本 session，agy）：Gemini 4 Neon (Medium)（`gemini-4-neon-medium`）。因本次派工之 binding 證據尚待派工者核對，本 record 記為 **no model diversity claim**。 |

## 2. 審查範圍與自行執行的檢查

本審查涵蓋 DOC-7 表列區段與範圍、AC (1)–(4)、§6.0 共通規則（E-1～E-8）、§15.2 共通規則（含用語與隱私）、DD-DOC-4 保留區塊、H-3 最低核對範圍（`decision-20261117-high-risk-categories.md` §5）、與 DOC-6（`a5a138d`）§9.7 的一致性，以及 Executor 的 C-1～C-3。未讀取 worktree 以外之專案路徑（除本 session 專屬 agy scratch 目錄外），未連線網路，未呼叫 GitHub，未執行 `experiments/` 下任何腳本，未執行 `tests/test_app_*.py`，未啟動 Streamlit。

| # | 檢查項目與指令 | 結果 |
| --- | --- | --- |
| 1 | Commit 邊界與 diff 範圍：`git diff --name-only dbf7e2c 1531dab`、`git diff --name-only 1531dab e9ef80e`、`git diff --quiet 2141ab4 dbf7e2c -- DESIGN.md`、`git diff --quiet 1531dab -- DESIGN.md`、`git diff -U0 2141ab4 1531dab -- DESIGN.md \| Select-String "^@@"` | `1531dab` 僅修改 `DESIGN.md`；`e9ef80e` 僅新增 `docs/governance/records/worklog/issue-74.md`；`2141ab4` 與 `dbf7e2c` 之 `DESIGN.md` 相同（exit 0）；worktree `DESIGN.md` 與 `1531dab` 相同（exit 0）。17 個 `-U0` hunks 全部位於 DOC-7 區段：§3（L167、L184、L191–193、L195–199、L201–211）、§3.1（L241）、§4.3（L369、L371–376）、§8（L992、L996–997、L999、L1004–1005、L1008、L1013、L1016、L1018）、§13 Change Log 表尾一列（L1670）。 |
| 2 | 程式基線等價性：`git diff --stat b4ed9c6..2141ab4 -- src app experiments tests pyproject.toml` 與 `b4ed9c6..1531dab` | `b4ed9c6..2141ab4` 為空（證明 `DESIGN.md` 所稱「`2141ab4` 的 `src/`、`app/`、`experiments/` 與 §9.7 基線 `b4ed9c6` 相同」成立）；`b4ed9c6..1531dab` 僅多出 `experiments/cwa_probe/results/ATTRIBUTION.md`（W-SRC-ATTR，`d454328`，非程式碼）。 |
| 3 | 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **`0`**（exit 0）。 |
| 4 | 目標 pytest（`-q`，`-p no:cacheprovider --basetemp=<agy scratch>/pytest_tmp1`）：12 個指定測試檔（`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`） | **`2011 passed in 161.44s (0:02:41)`**，exit 0。 |
| 5 | 目標 pytest（`-q -rxX`，`-p no:cacheprovider --basetemp=<agy scratch>/pytest_tmp2`）：同上 12 個測試檔 | **`2011 passed in 154.71s (0:02:34)`**，exit 0；無任何 xfail / xpass / skip 輸出。 |
| 6 | xfail / skip 標記掃描：`git grep -n -E "xfail\|pytest\.mark\.skip\|pytest\.skip" -- <上述 12 檔>` | 0 筆命中（exit 1）。 |
| 7 | 契約 CLI：`PYTHONPATH=src python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`。 |
| 8 | 模組接線與匯入邊界核對：`git grep` 掃描 `app/`、`src/moto_copilot/validator/`、`src/moto_copilot/planner/llm/`、`SpendAuthorization(`、`build_rule3_input`、`dusk_for_route`、`station_inputs`、`events_for`、`segment_weather` 及 `git ls-files src/moto_copilot/kb` | `app/` 匯入 `rule3_provider`/`moto_copilot.sources`/`planner.weather` 為 **0 筆**；`validator/` 匯入 `planner`/`sources` 為 **0 筆**；`planner/llm/` 匯入 `rule3_provider` 為 **0 筆**；`src/moto_copilot/kb` 為 **0 筆**；`build_rule3_input` 僅由 `experiments/e2/runner.py:805` 呼叫；`dusk_for_route`/`station_inputs`/`events_for` 僅由 `experiments/e2_data/build_data.py` 呼叫；`segment_weather` 由 `planner/rule3_provider.py:196` 與 `experiments/e2/tools.py:520` 呼叫；`SpendAuthorization(` 見於 `experiments/pln_live/live_check.py:480` 與 `experiments/e2/run_e2.py:158`（見 Finding R1-74-01）。 |
| 9 | 獨立腳本（agy scratch `audit_doc7_check.py`）：跨 `2141ab4`、`a5a138d`、`63335d5`、`1531dab` 之區塊與區段 SHA-256 比對 | **全部成立**：9 個保護區段於 `2141ab4`、`1531dab`、`a5a138d` 皆位元相同，包含 §3 Mermaid 架構圖（`baa9c213fd1923ed`）、§3.1 Mermaid Flowchart（`6bf381c75126d8c7`）、§8 Algorithm 1 程式碼區塊（`4d0f167cbdcf91fd`）、檔首至 §3（`20f0afe461a45b99`）、§4–§4.3 標題（`0fc242e23e421bcc`）、§5–§8 標題（`666df88687c18855`）、§9–§10（`8e6d2f39fe7b2cf6`）、§11–§12（`e9177147d64e15bb`，亦與 DOC-5 `63335d5` 位元相同）、§13.1–檔尾（`e8d2e24c0099436e`）；`README.md` 與 DOC-6 `a5a138d` 位元相同（`47369384881ee2be`）；Change Log 原有 46 列不變，表尾恰增 1 列。 |
| 10 | 獨立用語與隱私掃描（`git diff -U0 2141ab4 1531dab -- DESIGN.md` 之 40 行新增行） | 用語命中：`百分位`／`分位數` 1 筆（`T1` 列既有的否定句「保守估計 `ETA_safe` 不是百分位數」）；`PASS` 2 筆（`T4` 列否定句「不預設為 PASS」、`experiments/e2_data/` 紀錄「audit PASS」，符合 ST-7）；`P90`、`P50`、`警特報`、`官方`、`Google`、`準確`、`保證`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`完成` 皆 **0 筆**。隱私樣式：座標、`C:/Users`、`data/private`、`sk-ant-`、`.gpx`、行程代號皆 **0 筆**；日期僅有 `2024-05-24`（中油公開資料集更新日）、`2026-11-26`、`2026-11-28`（文件日期），無騎乘日期。 |
| 11 | 目標突變驗證（於 agy scratch 複本執行 3 項突變） | (1) 突變 A（改動 Algorithm 1 第 08 行）→ 抓到 `Protected region changed: s8_alg1_block (4d0f167cbdcf -> 1e771b3cfbb4)`；(2) 突變 B（將第 08 行改為 `PLANNER_ACQUIRE：已實作`）→ 抓到 `Row 08 PLANNER_ACQUIRE status violated`；(3) 突變 C（加入 `P90`）→ 抓到 `Forbidden term 'P90'`。**3/3 突變皆被捕捉。** |
| 12 | `path:line` 獨立抽查（20 處，涵蓋 §3 與 §8 對照表，對照 `1531dab` 之程式碼） | **20/20 全部吻合**：`planner/rule3_provider.py:237`（`build_rule3_input`）、`planner/weather.py:226`（`segment_weather`）、`:290`（`dusk_for_route`）、`planner/evaluate.py:630`（`_rule3`）、`:650`（`_checked_weather`）、`:755`（`evaluate_round`）、`sources/cwa.py:301`（`CwaClient`）、`sources/forecast.py:472`（`parse_forecast`）、`sources/dusk.py:320`（`dusk_for`）、`sources/stations.py:489`（`station_inputs`）、`sources/road_events.py:253`（`events_for`）、`routes/towns.py:511`（`map_segments`）、`routes/boundary_import.py:528`（`convert_boundaries`）、`plan/schema.py:271`（`"weather"`）、`app/mtc_app/results.py:420`（`render_weather`）、`experiments/e2/runner.py:795`（`product_rule3_input`）、`experiments/e2/groups.py:243`（`run_a1`）、`:274`（`run_a2`）、`experiments/e2_data/build_data.py:463`（`dusk_for_route`）、`planner/assemble.py:707`（`"citations": []`）。 |

註：依派工指示，本 agy session **未執行完整 pytest 套件**（亦未執行 `tests/test_app_*.py` 或啟動 `streamlit`），原因為既知 agy sandbox 中完整套件與 Streamlit 會停滯及 `os.mkdir` 權限問題（Run 6 事件 35；Run 7 事件 23、41、212）。完整套件結果由派工者另行於 run record 提供。

## 3. DOC-7 AC、高風險類別（H-3）與 Executor Concerns 核對

### 3.1 DOC-7 AC 逐項判定

| AC | 判定 | 證據摘要 |
| --- | --- | --- |
| (1) 逐行對照表每列及 §3、§4.3 新陳述皆有依據；無未實作或無驗收證據項目被標為已實作／完成／PASS | **成立** | §8 逐行對照表（Input/Output、第 01–26 行）與 §3、§4.3 每項新陳述皆對應 `1531dab` 實際程式（20/20 抽查吻合）或已接受紀錄（Run 7 §8.1、SPEC-SRC／WX／E2 phase acceptance、W-E1-RUN／W-PLN-LIVE-1／W-E2-ROUTE／E2D-1／E2D-2 audit PASS）。關鍵邊界皆準確：第 08 行 `PLANNER_ACQUIRE` 標「尚未實作（W-PLN-ACQ）」，工具已實作（以合成資料測試）、由呼叫者注入、即時取得仍未實作；規則 3 由 `planner/rule3_provider.py` 實作、只接到 E2（`app/` 未匯入）、真實預報產品端到端判定 NOT RUN；LLM 三步驟於產品中真實呼叫 NOT RUN（W-PLN-LIVE-1 標明為技術檢查，非 E2 結果亦非產品驗證）；Pilot 與正式 E2 標 NOT RUN、無結果；圖／虛擬碼與實作差異（`PL`、`VA`、`T2`、`T4`、L08）皆於說明欄以「圖中的 X 目前由 Y 實作」寫明且未改圖。與 DOC-6（`a5a138d`）§9.7 逐項一致。 |
| (2) 兩個保留區塊（§3 兩張 Mermaid 圖與 §8 Algorithm 1 程式碼區塊）位元相同 | **成立** | 獨立雜湊比對證實 §3 架構圖（`baa9c213fd1923ed`）、§3.1 Flowchart（`6bf381c75126d8c7`）與 §8 Algorithm 1 區塊（`4d0f167cbdcf91fd`）均與 BASE `2141ab4` 位元相同。 |
| (3) §15.2 用語全部成立 | **成立** | 獨立掃描與逐行覆核確認：`ETA_safe` 不稱 P90 或百分位數；≥70% 不稱官方警特報；未宣稱個人配速比 Google Maps 準；啟發式規則未描述為已驗證；隱私未宣稱檔案只留在使用者電腦上；技術檢查明確區分於 E1 Lite／E2 結果；無任何 E2 結果；現況與計畫分開；無座標、行程代號或騎乘日期。 |
| (4) `git diff` 只含分配區段；DOC-5 與 DOC-6 區段位元相同 | **成立** | `1531dab` 僅改 `DESIGN.md`，17 個 hunks 全落於 §3（Mermaid 以外）、§4.3、§8（Algorithm 1 以外）與 §13 Change Log 表尾一列；§11–§12 與 `63335d5` 位元相同，檔首／§2／§4.1–§4.2／§5–§7／§9–§10／`README.md` 與 `a5a138d` 位元相同。 |

### 3.2 高風險類別 H-3 最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **每項結果與狀態陳述對應實際執行的 evidence**：成立（已實作均附「（以合成資料測試）」，未執行者標 NOT RUN 或「尚未實作」）。
- **凍結前沒有開啟保留行程的程式路徑**：不適用（本次未修改程式或測試，FM-6 與 E1 凍結未觸及）。
- **技術檢查／預覽／Spike 未寫成 E1 Lite 或 E2 結果**：成立（W-PLN-LIVE-1、W-SRC-PROBE、W-SRC-PROBE-2、W-E2-ROUTE 均明確標明為技術檢查或 E2 資料準備，非產品執行亦非 E2 結果）。
- **第 3.3 節第 4 項受約束宣稱符合 root `CLAUDE.md` 與 §15.2 用語規則**：成立（見 §2 檢查 #10 與 §3.1 AC (3)）。

### 3.3 Executor Concerns（C-1～C-3）獨立判定

| ID | 判定 | 理由 |
| --- | --- | --- |
| **C-1** | **Within contract（資訊）** | `DESIGN.md` §3、§8 兩張對照表改指 `issue-74.md`（對應 `2141ab4` 行號），同時保留 `issue-44.md` 為 2026-11-26 版本紀錄，追溯清楚無歧義。 |
| **C-2** | **Within contract** | §4.3 末段「六大能力」僅記述 MVP 相對於 Proposal §4.4.2 的設計差異，`DESIGN.md` 與追蹤紀錄中未定義 `KNOW`，且 Proposal 非上位契約。DOC-7 的「§4.3 對應課程框架的狀態」已由更新後的六步 Workflow 現況（含 ①～⑧ 標註）滿足，亦與 DOC-2（#44）先例及 DD-DOC-2「無法判定時不猜測」一致；維持末段不改屬合理作法，無需補寫或交 DA。 |
| **C-3** | **Within contract（資訊）** | 第 08 行維持 `PLANNER_ACQUIRE：尚未實作（W-PLN-ACQ）`，不自行判定其 readiness，與 §9.7 及 ST-3 一致；待後續 derivation 或 DOC-8 再同步。 |

## 4. Findings

無 Critical／High／Medium 或任何 **blocking** finding。發現 1 項 **Low（non-blocking）** 細節（僅存於 worklog，受審 `DESIGN.md` 本身無誤）：

| ID | Severity / Blocking | 證據（檔案與行號） | 契約依據與問題說明 | Required fix / Disposition & Owner |
| --- | --- | --- | --- | --- |
| **R1-74-01** | **Low** / **non-blocking** | `docs/governance/records/worklog/issue-74.md:120`；`experiments/e2/run_e2.py:158`（`return SpendAuthorization(cap, ...)`） | Worklog §6.1 `PL` 列記載「`git grep -n "SpendAuthorization(" -- src app experiments` 只有 `experiments/pln_live/live_check.py:480`（與 `budget.py` 的說明）；`app/` 沒有」，漏列了 `experiments/e2/run_e2.py:158`。受審檔 `DESIGN.md:191` 本身敘述正確（「沒有任何產品入口建立 `SpendAuthorization`；W-PLN-LIVE-1 的 `SpendAuthorization` 由技術檢查的腳本 `experiments/pln_live/live_check.py` 建立」），因 `run_e2.py` 屬實驗 CLI 而非產品入口，故不構成 `DESIGN.md` 缺陷。 | **Disposition**：Accept-as-is（不阻擋 DOC-7 結案；無需修改 `DESIGN.md`；可於 P8 worklog 結案時附註更正）。**Owner**：Orchestrator / Executor（P8 worklog 結案）。 |

## 5. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 R1 派工（事件 270）之 session binding 證據 | 依 Bindings §3.3 (3)，由派工者於本 session 回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件與 `tests/test_app_*.py`／Streamlit 互動啟動 | agy sandbox 中完整套件與 Streamlit 會停滯及發生權限問題（Run 6 事件 35；Run 7 事件 23、41、212）；完整套件由派工者另行於 run record 提供 | Orchestrator（派工者） |
| Mermaid 圖於 GitHub 上的實際顯示 | 兩張 Mermaid 圖與 BASE 位元相同，且派工禁止連線網路；`DESIGN.md:241` 已標記 NOT VERIFIED | 不適用（既有限制） |
| 任何需讀取私有騎乘資料（`data/`）或 `.env` 之查證 | 本 worktree 無 `data/` 與 `.env`，且依 RB-7 禁止讀取 | acceptor（RB-7） |

Verdict: PASS
