# Independent Audit Record — Issue #76（SPEC-DOC v2 DOC-9，Formal，R1，Cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（`docs/governance/records/decisions/derivation-spec-doc.md`：v1 §5 DD-DOC-1～5（特別是 **DD-DOC-4**）、§6.0 共通規則、§14 CL-DOC-1～7；v2 §15.2 共通規則；**§16 CL-DOC-10**（`c5f83a6`：載具、區段、規則 (a)–(d) 與 DOC-9 的 AC (1)–(6)））→ GitHub Issue #76（Body UTF-8 SHA-256 `1264d7b30891efe0fa031d9b30abbc8317e3d01daca206720c0bb06df30561c9`，與 `run-20261127-oc1-run7.md` §4 一致）；起因：`docs/governance/records/audit/spec-SPEC-DOC-v2-c1-r1.md`（SIA-SDOC2-01、SIA-SDOC2-02）；高風險類別契約 `decision-20261117-high-risk-categories.md` §5（**H-3**、**H-2**）；相關決策紀錄：`decision-20261127-acceptor-authorizations.md`（D-1～D-36）、`derivation-e2-run.md`、`decision-20261129-e2d4-qda.md` |
| 受審 Subject | 本專用 worktree，detached HEAD **`a54860e`**（`a54860e74450b94a01c42a77d8fee9552bcc472b`）；BASE **`c48a6c0`**。受審實作 commit 為 **`6ff1ed3`**（僅修改 `DESIGN.md`，34+／33−，blob SHA-256 `589e395d68918296f27171f14e3f7c35467d97271931e4d819bb4cdedb453714`；`README.md` 未修改，SHA-256 `4f59cf26ee7e407735179dcb29dc090078b08b04350c05ae5484461474ed9f09`）。Worklog commit 為 `be1cefd`（僅新增 `docs/governance/records/worklog/issue-76.md`）；`a54860e` 為 run record commit。HEAD 與 `6ff1ed3` 之 `DESIGN.md`、`README.md` 位元相同 |
| Audit 種類 | **Ticket independent audit，R1，cycle 1**（**不是 Spec Integration Audit**） |
| 角色 | `primary_reviewer`（agy） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **318**（Run 7，OC-1） |
| 高風險類別 | **H-3**（實驗與宣稱的誠信）、**H-2**（私有騎乘資料與位置） |
| 審查日期 | 2026-12-03 |

## 1. Assurance（Minimal Governance v2.2 §2.3；Bindings §3.3、§5）

### (a) Context independence 四項 properties

1. **Independent context**：本次審查在以 `--new-project` 啟動的全新 agy 對話中執行，未繼承任何 Executor、Design Authority 或 Orchestrator 對話歷史。Executor 的 worklog（`docs/governance/records/worklog/issue-76.md`）僅視為待核對主張，所有結論均由本審查者自行讀取契約、SIA 紀錄、run record、`git diff` 與原始檔案，並獨立執行驗證腳本、突變測試與目標測試得出。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30），agy 為首選 `primary_reviewer`。本次派工（run record 事件 318）之 session binding 證據由派工者於本審查回傳後核對並記入 run record（Bindings §3.3 (3)）；本審查者記為 **NOT VERIFIED（NV-1，pending dispatcher）**。
3. **Autonomous access**：於本專用 worktree 內自主讀取追蹤檔案、`git log`、`git diff`、決策紀錄與 SIA 紀錄，並以 PATH 上的 `python` 執行 12 個指定測試檔、契約 CLI 與自寫獨立驗證／突變腳本。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、無 GitHub 呼叫、未執行 `experiments/` 下任何腳本、未執行 `tests/test_app_*.py` 且未啟動 `streamlit`（僅本 session 專屬 agy scratch 目錄用於暫存腳本與 pytest `--basetemp`）。
4. **Self-written record**：本檔 `docs/governance/records/audit/issue-76-c1-r1.md` 由本 `primary_reviewer` 直接撰寫，為本 worktree 唯一新增檔案；未修改、stage 或 commit 任何其他檔案。

### (b) 實際 models 與 model diversity

- **Executor**：`gov-executor`（`a526fbb3cb3970bfb`，續派自 DOC-8），依 `run-20261127-oc1-run7.md` 事件 317～318 與 `worklog/issue-76.md` §2 記載為 `claude-opus-5-5`／`high`（Executor 之正式 binding 核對屬派工者紀錄，不在本次受審主體內）。
- **Primary Independent Reviewer（本 session）**：agy，實際模型為 **Gemini 4 Neon (Medium)**。
- **判定**：**no model diversity claim**（本次派工之 binding 證據尚待派工者核對，見 NV-1，不主張 model diversity；context independence 判定不受影響）。

## 2. 審查範圍與執行的檢查

全程於本 worktree 內執行，無任何網路存取或 GitHub 呼叫，未執行 `experiments/` 下任何腳本，未執行 `tests/test_app_*.py` 或啟動 `streamlit`。

| # | 指令或腳本 | 結果與證據 |
| --- | --- | --- |
| C1 | `git rev-parse HEAD`; `git log --oneline -n 10`; `git diff --name-status c48a6c0..a54860e`; `git diff --name-status c48a6c0 6ff1ed3` | HEAD 為 `a54860e74450b94a01c42a77d8fee9552bcc472b`；`c48a6c0..a54860e` 僅動 `DESIGN.md`、`docs/governance/records/worklog/issue-76.md`、`docs/governance/records/run/run-20261127-oc1-run7.md`；`c48a6c0..6ff1ed3` 僅修改 `DESIGN.md`（`README.md` 未修改），exit 0 |
| C2 | 私有資料與憑證閘門：`(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`**，exit 0 |
| C3 | `git diff -U1 c48a6c0 6ff1ed3 -- DESIGN.md` | 逐行檢視全部 33 處改寫行與 1 行新增 Change Log（L1770），確認每處皆與 2026-12-03 事實、CL-DOC-10 規則及 §9.7／§11 一致 |
| C4 | 目標 pytest（`-q`，前景，`-p no:cacheprovider --basetemp=<agy scratch>/pt1`）：12 個指定測試檔（`test_contracts.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pace_table.py`、`test_pln_live.py`、`test_sources_road_events.py`、`test_streamlit_theme.py`） | **`2011 passed in 158.13s (0:02:38)`**，exit 0（傳入 `-p no:cacheprovider --basetemp=<agy scratch>/pt1` 避開沙盒 `.venv/tmp` 權限問題；因 `test_e2_analysis_plan_v2.py`／`v3.py` 呼叫 `git show` 存取本 worktree 的 gitdir，於沙盒失敗後以相同指令重跑通過） |
| C5 | 同上 12 個測試檔加 `-rxX`（前景，`--basetemp=<agy scratch>/pt2`） | **`2011 passed in 151.32s (0:02:31)`**，exit 0；無任何 skipped／xfailed／xpassed |
| C6 | xfail／skip 標記掃描：`Select-String -Path <12 個測試檔> -Pattern 'pytest\.mark\.(xfail\|skip\|skipif)\|pytest\.(xfail\|skip)\('` | **0 筆命中**，exit 0 |
| C7 | 契約 CLI：`$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK` |
| C8 | 獨立驗證與突變腳本 `python <agy scratch>/verify_doc9.py`（核對 DD-DOC-4 保留區塊 SHA-256、§9.1「範圍」欄、Change Log DOC-8 列不變、44 節區段範圍、SIA-SDOC2-01 19 處、SIA-SDOC2-02 3 項、CL-DOC-10 (3)(c) work items、AC(2) 8 標記掃描、§15.2 用語與隱私掃描、額外殘留 2026-11-28 掃描，以及 5 項記憶體突變測試） | 主受審版本 **0 errors**；**5／5 targeted mutations 全部捕獲**；額外掃描檢出 1 處次要表頭基線標記殘留（`DESIGN.md:194`，見 **R1-76-01**） |

**未執行完整 pytest 套件之說明**：依派工指示，先前 agy session（Run 6 事件 35、Run 7 事件 23）執行完整 `pytest -q` 曾於沙盒內停滯，且 `.venv/tmp` 之 `os.mkdir` 曾觸發 PermissionError；故本次僅執行派工指定之 12 個目標測試檔（並加上 `-p no:cacheprovider --basetemp=<agy scratch>`），完整套件結果由派工者於 run record 另行提供（NV-2）。

## 3. CL-DOC-10 AC (1)–(6) 與規則 (a)–(d) 逐項核對

### 3.1 AC (1)：SIA-SDOC2-01 逐處核對

經比對 `spec-SPEC-DOC-v2-c1-r1.md` 第 5 節 SIA-SDOC2-01 與 `git diff c48a6c0 6ff1ed3 -- DESIGN.md`，SIA 列出的全部 **19 處**均已依 CL-DOC-10 (3)(a) 更新為 2026-12-03 現況，且 worklog `issue-76.md` §6.1 逐處列出位置、舊內容、新內容與依據：

- **E2 凍結、Pilot 與正式 E2 狀態**：`DESIGN.md:220`（§3 `experiments/e2/`）、`L221`（§3 `experiments/e2_data/`）、`L1002`（§8 前言）、`L1071`（§9.1 E2 列）均已更新為第一、二階段已凍結（`E2FM-20261129-01`）、Pilot 已執行一次（標明「不是 E2 的結果」）、正式 E2 已於 2026-12-03 執行一次（結果見 §11）、只用 R1～R3（D-31）、沒有知識庫（D-36），`experiments/e2_data/` 已對真實檔執行（W-E2-TOWN-RUN、W-E2-DATA-RUN）。
- **W-E2-WX 與 E2 路況情境檔**：`DESIGN.md:207`（§3 `T2`）、`L314`（§4.2 現況）已更新為 W-E2-WX 於 2026-11-29 取得（兩次執行各 4 個請求）；`L405`（§5 路況事件情境檔）已更新為三個模擬情境檔已建立（`road-events-E2-RE-001/003/004.json`，W-E2-BANK，audit PASS）；`L1685`（§12 鄉鎮代號列）已更新為 W-E2-WX 已於 2026-11-29 取得四縣市預報，但紀錄中無臺中市／嘉義縣／嘉義市逐一核對結果，維持 `NOT VERIFIED`（忠實反映事實，不推定已核對）並加 D-31。
- **API 累計支出與真實 API 執行範圍**：`DESIGN.md:1123`（§9.1 預算）已更新為累計估計 `US$2.780174`（估計，不是帳單：W-PLN-LIVE-1 `US$0.205356`、Pilot `US$0.46264`（D-33）、正式 E2 `US$2.112178`（D-34），事件 122、129、305、307）；`L201`（§3 `PL`）、`L251`（§3.1）、`L306`（§4.1）、`L381`（§4.3 Understand）、`L1007, 1018, 1023`（§8 L01／L18／L23）、`L1064`（§9.1 Planner）均已改寫，涵蓋 W-PLN-LIVE-1 與 E2 Pilot／正式執行中的 A3，並明寫都是 work item 的執行、不是產品介面中的請求，產品介面中的真實呼叫仍為 `NOT RUN`。
- **SPEC-DOC v2 進度與 Issue 範圍**：`DESIGN.md:1237`（§9.5）已更新為第一部分（DOC-5～DOC-7）與第二部分（DOC-8，#75）已完成更新、SIA 修正（DOC-9，#76）進行中；`L1257`（§9.6）已更新為 `#7～#76`（Run 7 `#47～#76`）。
- **掃描補充更新之同類過時陳述（11 處）**：`L177`（§3）、`L203`（§3 ④）、`L211`（§3 ⑥）、`L379, 384, 385`（§4.3）、`L400, 411`（§5）、`L949`（§7）、`L1028`（§8 測試規格前）、`L1076`（§9.1 氣象署探測列），全部位於 CL-DOC-10 (2) 允許區段內且與 2026-12-03 事實一致。

### 3.2 AC (2)：獨立過時標記掃描與跨章節一致性

以 `verify_doc9.py` 獨立掃描 `DESIGN.md` 與 `README.md` 全文的八個標記（「NOT RUN」、「尚未」、「現況（2026-11-」、「W-E2-WX 沒有」、「只有 W-PLN-LIVE-1」、「US$0.205356」、「第一部分」、「第二階段的凍結沒有」）：

- **總命中數**：**227 個命中（155 行）**，與 worklog `issue-76.md` §8 記載之 227 命中／155 行（已更新 34、仍然正確 97、歷史紀錄（已標明）96、未分類 0）完全一致。
- **高風險過時標記清零**：「W-E2-WX 沒有」、「只有 W-PLN-LIVE-1」、「第二階段的凍結沒有」全文 0 命中；「現況（2026-11-」在 DOC-9 區段為 0（僅餘檔首歷史區塊 L13／L23、§6.2 L779〔不在 DOC-9 區段且 E1 Lite 現況仍成立〕與 §13.5 L2000 歷史紀錄）；「US$0.205356」僅以 W-PLN-LIVE-1 分項金額出現於 L1123、§9.7 與 §11；「第一部分」僅剩 L1237 新句。
- **`README.md`**：僅 L17、L105 命中「尚未」，皆為仍未實作之功能項目（與 §9.7 一致）；全文已於 DOC-8 更新至 2026-12-03，無同類過時陳述，未修改符合契約。
- **與 §11／§9.7 實質一致性**：無任何現況陳述與 §11 或 §9.7 矛盾（E1 Lite 已正式執行；E2 第一、二階段已凍結；Pilot 與正式 E2 於 2026-12-03 執行；15／15 題；只用 R1～R3（D-31）；無知識庫（D-36）；支出估計累計 `US$2.780174`）。額外掃描 `2026-11-28`／`b4ed9c6` 檢出 `DESIGN.md:194` 表頭仍寫「與 §9.7 的基線 `b4ed9c6` 相同」，不構成實質事實矛盾，列為低風險 non-blocking finding **R1-76-01**。

### 3.3 AC (3)：DD-DOC-4 保留區塊與 §9.1「範圍」欄

以 `verify_doc9.py` 跨 `c48a6c0` 與 `6ff1ed3` 獨立計算 SHA-256 並逐節比對：

| 保留區塊 | 比對結果 | SHA-256（`c48a6c0`＝`6ff1ed3`） |
| --- | --- | --- |
| §3、§3.1 兩個 Mermaid 區塊 | 位元相同 | `7c77c5cd9d6dacf72eec6a93bdbf09ff7fc69042c181c5b68a3e1482fd9e2062` |
| §8 Algorithm 1 區塊（含全檔 3 個 `text` fence） | 位元相同 | `196cd72c94fff78a3a6d38aa9bd4cb68f7c819bdd7f5333185186b633b5977c4` |
| `### 13.1` 至檔尾（§13.1～§13.5） | 位元相同 | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| 未修改之 29 個章節（含檔首、§1、§2、§6.1～§6.3、§9.2～§9.4、§9.7、§10「需要網路」「需要授權」、§11 等） | 位元相同 | 29／29 節完全一致 |
| §4.2 規則定義（L314 以外）、§5 契約定義（L400／L405／L411 以外） | 位元相同 | 逐行比對完全一致 |
| §9.1 模組表「範圍」欄（最後一欄） | 位元相同 | 逐列比對完全一致 |
| §13 Change Log 既有列（含 DOC-8 列 L1769） | 位元相同 | 僅表尾新增 1 列（L1770） |

### 3.4 AC (4) 與 CL-DOC-10 (3)(c)/(d)：§15.2 用語、真實 API 列表與隱私

- **§15.2 用語規則**：對全部 34 行新增行掃描，`P90`、`P50`、`百分位`、`分位數`、`Google`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`否定`、`proved`、`refuted` 皆 **0 命中**；`警特報`（L949 既有知識庫列舉）、`已驗證`（L1375 引用 §10 小節標題）、`證明`（L1028 既有「證明的是程式的行為」）、`PASS`（audit verdict）、`完成`（L1237「全部尚未完成」、L1257 既有文字）均符合 §15.2；Pilot 每處皆寫明「不是 E2 的結果」；情境檔標明「模擬的事件」。
- **CL-DOC-10 (3)(c)**：`DESIGN.md:411`（並分散對應至 L201、L203、L207、L251、L306、L381、L1007、L1018、L1023、L1064、L1123）逐項列出所有使用真實 API 或網路的 work item（Anthropic API：W-PLN-LIVE-1、E2 Pilot 與正式執行；氣象署：W-SRC-PROBE、W-SRC-PROBE-2、W-E2-WX；路線服務：W-E2-ROUTE；地名查詢：W-E2-GEO；資料下載：W-SRC-STATIONS、W-RTE-TOWN-FETCH），明寫都是 work item 的執行、不是產品介面中的請求，支出寫累計估計 `US$2.780174`（估計，不是帳單）。
- **CL-DOC-10 (3)(d)**：D-31（只用 R1～R3）與 D-36（無知識庫、於正式 E2 執行之後才記錄）已以加句方式寫入 §3 ⑥（L211）、§3 `experiments/e2/`（L220）、§4.3（L384、L385）、§7（L949）、§9.1（L1071）。
- **隱私與憑證（H-2、H-1）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 **0**；34 行新增行掃描座標、`C:/Users`、`C:\Users`、`data/private`、`sk-ant-`、`.gpx`、`.fit`、`trip_id` 皆為 **0**。

### 3.5 AC (5)：修改範圍

`git diff c48a6c0 6ff1ed3 -- DESIGN.md README.md` 僅修改 `DESIGN.md`（`README.md` 0 變更），共 44 節中僅 15 節有變更（§3、§3.1、§4.1、§4.2 現況句、§4.3、§5 兩列備註與表下現況、§7、§8 對照表前言／L01／L18／L23／測試規格前現況、§9.1 四處、§9.5、§9.6、§10 前言與「已驗證的步驟」2 行、§12 L1685、§13 Change Log 表尾新列 L1770），全部落於 CL-DOC-10 (2) 允許區段內（§10 前言 L1375 之判斷見第 3.7 節 C-1）。

### 3.6 AC (6)：SIA-SDOC2-02 三項

1. **Change Log**：未修改 DOC-8 列（L1769），於表尾新增 DOC-9 列（L1770），明確補記 `12aff6d` 依 CL-DOC-9 更正 §6.3 加句、§12 敏感度列與 §11 Q12 說明、§10 E2 列改為已正式執行，以及 §9.7／§12 引用 D-36。**成立**。
2. **§3 ⑥ 與 §7**：`DESIGN.md:211` 與 `L949` 均已於 D-23 之後補充 D-31（只用 R1～R3）與 D-36（無知識庫、於正式 E2 執行之後才記錄）。**成立**。
3. **§10「已驗證的步驟」再執行日期**：`DESIGN.md:1375`、`L1379`、`L1405` 均已補充 2026-12-03 於 `d5f157b` 再次執行（`issue-75.md` 第 9.4、9.5 節），指令與 HR-\* 內容未改。**成立**。

### 3.7 對 Executor Concerns（C-1～C-4）之審查判斷

- **C-1（§10 前言 `DESIGN.md:1375`）**：**可接受（within contract）**。`L1375` 雖位於 `## 10. How to Run` 與 `### 已驗證的步驟` 之間，但其文字直接定義「已驗證的步驟」的執行日期，且為 `spec-SPEC-DOC-v2-c1-r1.md` SIA-SDOC2-02 (3) 明確點名之行（`DESIGN.md:1375, 1379, 1405`）。於該處補上 2026-12-03 再執行說明符合 AC (6) 與 CL-DOC-10 (2) 意旨，不需撤回。
- **C-2（DOC-8 Change Log 列不修改）**：**可接受**。完全遵循 CL-DOC-10 (2)「不修改 DOC-8 的列，表照『只在表尾新增』的規則」之明文指示。
- **C-3（§12 R1-75-02 不在範圍）**：**可接受**。CL-DOC-10 (2) 明確限定 §12 只改鄉鎮代號核對列（L1685），不越界修改其他列符合契約。
- **C-4（§3 `L215` 小標題保留「（2026-11-28）」）**：**可接受**。該標題標明的是 2026-11-26 後新增模組清單的整理日期，其下兩條過時狀態句（L220、L221）已明確標記 `現況（2026-12-03）`，不致誤導。

### 3.8 Targeted Mutations（`verify_doc9.py`，於記憶體暫存複本執行）

| # | Mutation | 結果 |
| --- | --- | --- |
| M1 | 於 `DESIGN.md:1002` 重新引入「Pilot 與正式 E2 NOT RUN」 | **捕獲**（SIA-SDOC2-01 殘留過時文字檢查失敗） |
| M2 | 改動 Algorithm 1 第 01 行一字元（`KB)` → `KB )`） | **捕獲**（DD-DOC-4 Algorithm 1 雜湊檢查失敗） |
| M3 | 改動 §9.1 E2 列「範圍」欄（`Must` → `Should`） | **捕獲**（§9.1「範圍」欄檢查失敗） |
| M4 | 改動 §13 Change Log DOC-8 列（L1769） | **捕獲**（Change Log 既有列不變檢查失敗） |
| M5 | 於新增行 L201 插入 `P90` 與座標 `24.1234, 121.1234` | **捕獲**（§15.2 用語與座標樣式掃描雙重命中） |

## 4. Findings

無 Critical、High 或 Medium finding；**無 blocking finding**。以下 1 項為 Low、non-blocking：

| ID | Severity | Blocking | 證據與內容 | 契約依據 | Required fix / Disposition & Owner |
| --- | --- | --- | --- | --- | --- |
| **R1-76-01** | Low | 否 | `DESIGN.md:194`（§3 元件對照表標題）：`**①～⑧ 與架構圖元件的實作對照（2026-11-28，程式基線 \`2141ab4\`；\`src/\`、\`app/\`、\`experiments/\` 與 §9.7 的基線 \`b4ed9c6\` 相同）。**` 未如 §8 同類表標題（`L1002`）同步更新為 `現況（2026-12-03；程式與 §9.7 的基線 d5f157b 相同）`，致表頭仍稱 `b4ed9c6` 為 §9.7 基線（§9.7 現基線為 `d5f157b`）。惟 `src/`、`app/` 與 `experiments/*.py` 自 `2141ab4`／`b4ed9c6` 至 `d5f157b` 均無變更，且該表內已更新之列（`L201`、`L203`、`L207`、`L211`）均已標註 `現況（2026-12-03）`，未造成與 §11 或 §9.7 之實質狀態矛盾（亦不在 SIA-SDOC2-01 清單或 AC (2) 八個掃描標記內）。 | CL-DOC-10 (3)(a)、DOC-9 AC (2) | **Accept-as-is**（不阻擋 R1 結案；可於後續文件維護時一併將 `L194` 對齊為 `d5f157b`）。Owner：**Design Authority** |

## 5. NOT VERIFIED

| # | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-1 | 本次 R1 派工（Run 7 事件 318）與 Executor 全程之 session binding 證據 | 依 Bindings §3.3 (3) 與派工說明，本次派工之 binding 由派工者於本審查回傳後核對並記入 run record；Executor binding 不在本次受審範圍內。 | Orchestrator（dispatcher） |
| NV-2 | 完整 `python -m pytest -q` 測試套件與 `tests/test_app_*.py`／Streamlit 介面啟動檢查 | 依派工指示與既有紀錄（Run 6 事件 35、Run 7 事件 23、41），完整套件與 Streamlit 測試會於 agy sandbox 停滯，故本審查者僅執行 12 個指定測試檔（`2011 passed`，`-q` 與 `-q -rxX`）。完整套件結果由派工者於 run record 另行提供。 | Orchestrator |
| NV-3 | 需私有騎乘資料（`data/`）或 Anthropic Console 實際帳單方可核對之底層項目（含臺中市／嘉義縣／嘉義市鄉鎮代號逐一核對） | 本 worktree 無 `data/` 與 `.env`，依 RB-7／RB-3 禁止存取；支出均標明為估計而非帳單；`DESIGN.md:1685` 鄉鎮代號其他縣市核對已如實標記 `NOT VERIFIED`。 | acceptor |

## 6. 高風險類別最低核對範圍總結（`decision-20261117-high-risk-categories.md` §5）

- **H-3（實驗與宣稱的誠信）**：SIA-SDOC2-01 全部 19 處與掃描找到之 11 處過時狀態均已同步為 2026-12-03 事實；真實 API／網路使用逐項列明為 work item 執行而非產品介面請求；API 支出累計 `US$2.780174` 標明估計而非帳單；Pilot 均標明不是 E2 結果；§12 鄉鎮代號其他縣市核對如實標記 `NOT VERIFIED`；§15.2 用語規則全部成立。
- **H-2（私有騎乘資料與位置）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 **0**；34 行新增行掃描座標、私有路徑、行程代號、`.gpx`/`.fit` 與金鑰前綴皆 **0**；E2 路線僅以 `R1`～`R3` 代號出現。

Verdict: PASS
