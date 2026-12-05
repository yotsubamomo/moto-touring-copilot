# Independent Audit Record — Issue #75（SPEC-DOC v2 DOC-8，Formal，R1，Cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-DOC v2（`docs/governance/records/decisions/derivation-spec-doc.md`：v1 §5 DD-DOC-1～5（特別是 DD-DOC-4）、§6.0 共通規則、§14 CL-DOC-1～7；v2 §15.2 共通規則；§16 全文：§16.1、§16.2 DOC-8 表、CL-DOC-8（`33868da`）與 CL-DOC-9（`8ff3e59`））→ GitHub Issue #75（Body UTF-8 SHA-256 `9cdb88fdb941ba2ffa760f1b316e03d850cb630b56379ae7c9eb1eb123789946`，與 run record §4 一致）；高風險類別契約 `decision-20261117-high-risk-categories.md` §5（**H-3**、**H-2**）；相關決策紀錄：`derivation-e2-run.md`、`decision-20261127-acceptor-authorizations.md`（D-1～D-36）、`decision-20261129-e2d3-sim-dusk-qda.md`、`decision-20261129-e2d4-qda.md`、`decision-20261128-doc-lic-qda.md`、`decision-20261128-doc-lic2-qda.md`、`decision-20261128-ti-src-horizon-ui-owner.md` |
| 受審 Subject | 獨立 worktree（detached HEAD **`d5472eb`**），BASE **`d5f157b`**。受審實作 commit 為 **`3da7fd7`**（DOC-8 初版）與 **`12aff6d`**（R1 之前依 CL-DOC-9 之 targeted correction），僅修改 `DESIGN.md`（blob SHA-256 `2ce722fbdc7ff59535fb547ce9a948a44c0dc5e02124217b251cf31515d86dcd`）與 `README.md`（blob SHA-256 `4f59cf26ee7e407735179dcb29dc090078b08b04350c05ae5484461474ed9f09`）。Worklog commit 為 `9094530` 與 `11429aa`（僅 `docs/governance/records/worklog/issue-75.md`）；其餘 commit（`4885795`、`8ff3e59`、`60b3a25`、`d5472eb`）為 run record 與 decision 紀錄 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（含 pre-R1 targeted correction `12aff6d`）。**不是 Spec Integration Audit** |
| 角色 | `primary_reviewer`（agy） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 313（Run 7，OC-1） |
| 高風險類別 | **H-3**（實驗與宣稱的誠信）、**H-2**（私有騎乘資料與位置） |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 3.3、5 節）

### (a) Context independence（治理 §2.3 四項 properties）

1. **Independent context**：本次審查於全新啟動之 agy 對話（`--new-project`）執行，未繼承 Executor、Design Authority 或 Orchestrator 的對話紀錄。Executor 的 worklog（`docs/governance/records/worklog/issue-75.md`）僅視為待驗證之主張，全部結論均由本 reviewer 獨立讀取原始檔案、diff、決策紀錄、報告與自寫腳本／測試驗證得出。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30），agy 為優先 `primary_reviewer`。本次派工的 binding 證據由派工者於本 session 返回後核對並記入 `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 313 之後）；本 reviewer 不自證 binding，列為 NV-1。
3. **Autonomous access**：直接於本 worktree 內讀取追蹤檔案、`git log`、`git diff`、`experiments/e2/results/` 與決策紀錄，並於本 worktree 內執行限定測試、資料契約 CLI 與獨立驗證／突變腳本。全程無網路存取、未存取 worktree 以外之專案路徑、未觸碰 `data/` 或 `.env`（本 worktree 無此二者）。
4. **Self-written record**：本 audit record 由本 reviewer 直接寫入 `docs/governance/records/audit/issue-75-c1-r1.md`，未修改、stage 或 commit 任何其他檔案。

### (b) Model diversity

- Executor：`gov-executor`（`a526fbb3cb3970bfb`），依 `run-20261127-oc1-run7.md` 事件 310～313 與 `worklog/issue-75.md` §2／§13 記載為 `claude-opus-5-5`／`high`（Executor 之正式 binding 核對屬派工者紀錄，不在本次受審範圍）。
- Primary Independent Reviewer：agy，實際模型為 **Gemini 4 Neon (Medium)**。
- 判定：**no model diversity claim**（依 Bindings 第 5 節不宣告 model diversity 關係，且本次 binding 尚待派工者核對；context independence 判定不受影響）。

## 2. 範圍與執行的檢查

全程於本 worktree 內執行，無任何網路請求、無 GitHub 呼叫、未執行 `experiments/` 下任何腳本、未執行 `tests/test_app_*.py` 且未啟動 `streamlit`。

| # | 指令或腳本 | 結果 |
| --- | --- | --- |
| C1 | `git status`；`git log --oneline d5f157b..d5472eb`；`git show --name-only --format="%h %s" 3da7fd7 9094530 12aff6d 11429aa`；`git diff --stat d5f157b 12aff6d -- DESIGN.md README.md` | 工作區乾淨；`3da7fd7` 與 `12aff6d` 僅改 `DESIGN.md`、`README.md`（`171+ / 52-`）；`9094530` 與 `11429aa` 僅改 `worklog/issue-75.md` |
| C2 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **0**（私有資料與憑證 gate 通過） |
| C3 | `python -m pytest -q -p no:cacheprovider --basetemp=<agy_scratch>/pytest_tmp1 <12 個目標測試檔>` | **`2011 passed in 238.06s (0:03:58)`**，exit 0（使用 `-p no:cacheprovider --basetemp=<agy_scratch>` 避免沙盒 `.venv/tmp` PermissionError） |
| C4 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy_scratch>/pytest_tmp2 <12 個目標測試檔>` | **`2011 passed in 161.04s (0:02:41)`**，exit 0；無任何 skipped 或 xfail |
| C5 | `git grep -n -E "xfail\|skip\|pytest\.skip\|pytest\.xfail" -- <12 個目標測試檔>` | 0 個 xfail／skip marker（僅 `tests/test_contracts.py:1157` docstring 說明文字） |
| C6 | `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 四項皆 `OK`（`derived_segments`、`route_catalog`、`pace_table`、`eta_output`），exit 0 |
| C7 | `git grep -n -E "DESIGN\.md\|README\.md" -- tests src app` | 確認無測試讀取 repo 的 `README.md`；讀取 `DESIGN.md` 的測試皆透過歷史 commit 或固定規則驗證 |
| C8 | 自寫獨立驗證與突變腳本 `<agy_scratch>/audit_doc8.py`（重算 (1)、(5)、(6)、用語掃描、隱私掃描與 8 項 targeted mutations） | 主受審版本 **0 errors**；**8／8 targeted mutations 全部捕獲**（暫存複本執行完畢已刪除） |

**未執行完整 pytest 套件之說明**：依派工指示，先前 agy session（Run 6 事件 35、Run 7 事件 23）執行完整 `pytest -q` 曾於沙盒內停滯，且 `.venv/tmp` 之 `os.mkdir` 曾觸發 PermissionError；故本次僅執行派工指定之 12 個目標測試檔（並加上 `-p no:cacheprovider --basetemp=<agy_scratch>`），完整測試套件結果由派工者於 run record 另行提供（NV-2）。

## 3. AC 與契約逐項核對

### 3.1 E2 數字與結果呈現（§16.2 AC(1)、CL-DOC-8 (10)、範圍 (1)）

經 `audit_doc8.py` 逐行比對 `DESIGN.md` §11（`12aff6d`）與 `experiments/e2/results/report-E2FM-20261129-01.md`／`.json` 及 `experiments/e2/results/notes-E2FM-20261129-01.md`：

- **表格逐字吻合**：§11 四張表（主要結果表 N＝13、全部題目表 N＝15、模擬預報題表 Q11／Q12、敏感度分析表）共 **34／34 列**與 `report-E2FM-20261129-01.md`（R24～R33、R67～R76、R102～R111、R133～R136）逐字相同，並與 `report-E2FM-20261129-01.json` 一致。
- **主要結果表與 H2**：Valid Plan Yield 為 A1 `0/8`、A2 `8/8`、A3 `8/8`；Oracle 違規率為 A1 `8/8`、A2 `0/8`、A3 `0/8`；H2 判讀僅以報告原句「**不支持 H2**」呈現（`DESIGN.md` §11、檔首、`README.md:30`），全文新增行與 `README.md` 無任何「證明」「否定」「proved」「refuted」（0 命中）。
- **完成題數與模擬題分離**：15／15 題三組皆跑完（§6.3 驗收標準 2「至少 12 題」照實寫成達成，其他條件不由報告判定）；Q11、Q12 分開列為模擬預報題表並標明「Simulated Weather Scenario」、不用來改變 H2 結論、不是氣象署的預報。
- **補充說明檔三個計數**：`product_outcome` 0、`route_name_differs_answers` 0、`a3_not_in_gazetteer` 0（45 個答案記錄），與 `notes-E2FM-20261129-01.md:11-13` 一致。
- **支出估計**：正式 E2 `US$2.112178`（88 次呼叫）、W-PLN-LIVE-1 `US$0.205356`、Pilot `US$0.46264`、累計 `US$2.780174`，與 `run-20261127-oc1-run7.md` 事件 305、307 一致，且每處均明寫為「token 乘價格的估計，不是帳單」。
- **Pilot 區隔**：Pilot 在檔首、§6.3、§9.7、§11 與 `README.md` 每一處皆明寫「不是 E2 的結果」，只寫通過執行前條件，未列出任何 Pilot 答案或指標。

### 3.2 §15.2 用語規則與隱私掃描（AC(2)、E-4、E-6；H-3、H-2）

對 `DESIGN.md`（`d5f157b..12aff6d`）全部新增行與 `README.md` 全文掃描：

- `P90`（DESIGN 新增 1、README 0）、`百分位`（1、1）、`分位數`（1、1）：全為否定句（「不是 P90」「不是百分位數，也沒有涵蓋率的保證」）。
- `警特報`（2、2）：全為否定句（「不是官方（的）警特報」）。
- `Google`（1、2）：全為否定句（「不宣稱個人配速比 Google Maps 或一般導航準確」「B0 不是 Google Maps」）。
- `已驗證`（2、0）：全為既有列中之否定句；`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`證明`、`否定`、`proved`、`refuted` 皆 **0**。
- `PASS`（24、1）：全為 audit verdict 引用、規則 3 判定值或「沒有任何一項是 PASS」之否定句；`完成`（6、0）：全為標題、既有設計原文、驗收標準 2「完成 15／15 題」或 TI-RTE-THROTTLE 前置條件，無誤用於產品或啟發式門檻。
- 隱私與憑證掃描（H-2、H-1）：座標樣式（排除 `US$` 金額後）0、`C:/Users`／`C:\Users`／`AppData`／`scratchpad`／`data/private`／`data/bmw`／`sk-ant-`／`.gpx`／`.fit`／`trip_id`／`T###` 皆 **0**；路線僅以 `R1`～`R3` 代號出現，無騎乘日期時間。

### 3.3 §12 新列與來源核對（AC(3)、範圍 (2)、CL-DOC-9 (1)/(4)）

14 列新增列均逐一核對其來源紀錄，措辭與來源一致：
1. OR-9（`report-E2FM-20261129-01.md:154`、`derivation-spec-e2.md` OR-9）
2. VP-D1（報告 R35）
3. 數字一致率 NC-D1～NC-D6、D-A3-1（報告 R39～R45）
4. A2／A3 流程差異 AP2-9／GR-4（報告 R147）
5. 事前寫定未驗證設定與小題數（報告 R155～R156、R47）
6. RT-D1 沒有真實行程題（報告 R51、R158、`derivation-spec-e2.md` CL-E2-15 (1)）
7. E2 沒有知識庫 CL-E2-17 與 **D-36** 事後記錄揭露（`decision-20261127-acceptor-authorizations.md` §10 D-36、`derivation-spec-doc.md` CL-DOC-9 (4)）
8. 沒有暮光終不可用與營業時間不明的題（`decision-20261129-e2d3-sim-dusk-qda.md` §2、`notes-E2FM-20261129-01.md:28` 逐字一致）
9. TI-SRC-MULTICOUNTY 與 D-31（`decision-20261129-e2d4-qda.md` §3、`notes-E2FM-20261129-01.md:34-35`）
10. 真實預報題皆在 2026-12-01 且預報為 0–39（`worklog/20261128-e2-bank.md` C-9、`decision-20261129-e2-wx-fetch-day.md`）
11. **CL-DOC-9 (1) 敏感度分析列**：與 `derivation-spec-doc.md` §16 CL-DOC-9 (1) 指定文字**逐字相同**（腳本驗證通過）
12. 路線取得請求頻率與通用 User-Agent：逐字包含 `decision-20261128-doc-lic-qda.md` C-1 固定句（「取得路線快照時，請求的頻率曾超過公開伺服器每秒 1 個請求的使用條件；之後沒有再送出請求」），並揭露 C-3 通用 User-Agent 與 TI-RTE-THROTTLE／TI-LIC-UA
13. 氣象署每個授權碼請求上限 NOT VERIFIED（TI-CWA-LIMIT，`decision-20261128-doc-lic2-qda.md` 第 3 項）
14. OpenStreetMap 出處逐字寫法與產品顯示（`decision-20261128-doc-lic-qda.md` C-5、`decision-20261128-doc-lic2-qda.md` 第 1 項）

### 3.4 出處與介面說明（AC(4)、範圍 (3)、範圍 (4)）

- `README.md`「資料來源與授權」與 `DESIGN.md` §11「E2 的資料出處」、§9.7「外部資料與服務的出處」、§12 OSM 出處列，皆與 `worklog/20261128-doc-lic.md`、`20261128-doc-lic-2.md`、`experiments/cwa_probe/results/ATTRIBUTION.md`、`experiments/e2/bank/ATTRIBUTION.md` 一致（包含 OSM 與其貢獻者、ODbL、`copyright` 與 `fixthemap` 連結、氣象署三項顯名聲明、`data.gov.tw/license`、中油與國土測繪中心 `source`，並寫明 OSMF Attribution Guidelines 頁未取得）。
- 介面說明（`decision-20261128-ti-src-horizon-ui-owner.md` §2 第 3 項）：`DESIGN.md` 檔首、§9.7 前言與規則 3 列，以及 `README.md`「目前狀態」與「Demo」均寫明「介面目前不顯示逐段的降雨機率」，規則 3 可判定期間的限制指向 §12。

### 3.5 DD-DOC-4 保留文字與修改範圍（AC(5)、AC(6)、CL-DOC-8 (7)–(9)、CL-DOC-9）

以 `audit_doc8.py` 跨 `d5f157b`、`3da7fd7`、`12aff6d` 三個版本重算雜湊：

| 區塊 | `d5f157b`＝`3da7fd7`＝`12aff6d` | SHA-256（前 16 碼） |
| --- | --- | --- |
| Algorithm 1（§8 `text` fence） | 位元相同 | `f7c434e925bc175b…` |
| §3、§3.1 兩個 Mermaid 區塊 | 位元相同 | `56c6c460f0d29339…` |
| `### 13.1` 至檔尾（§13.1～§13.5） | 位元相同 | `e8d2e24c0099436e…` |
| 檔首三個歷史區塊（2026-11-28～11-15） | 位元相同 | `6287369854d1b8bf…` |
| §11「E1 Lite 的結果」與「技術檢查」段落 | 位元相同 | 通過（`audit_doc8.py` 驗證） |
| §6.3 原句（舊第 899 行 → 新第 909 行前綴） | 位元相同 | `9ee2a13f389002ba…` |

- **§6.3**：112 行中僅 3 行變更（開頭現況句、第 909 行句尾附加 **CL-DOC-9 (1)** 逐字句、Pilot 現況子句）；原句未改寫。
- **§9.2（R1-73-02）**：僅 2 列變更，分別補上 `experiments/e2_data/build_data.py` 匯入 `experiments/e2/`（`bank`、`freeze_e2`、`manifest`、`runner`）與 `experiments/pln_live/live_check.py` 匯入 `app/mtc_demo/`（`fixtures`、`cases`）；經查對兩檔原始碼（`build_data.py:86-91`、`live_check.py:74-75`）完全相符。
- **§9.7（R1-73-01）**：前言欄名已改為「『說明』欄中以真實資料或真實請求執行過的項目…」，與表欄一致；前言範圍同步為 D-1～D-36；`kb` 列已引用 D-36（事後記錄）。
- **§10（CL-DOC-9 (2)）**：僅修改「需要授權、本次沒有執行」表中 E2（`run_e2.py`）一列的狀態欄，改為已正式執行一次並指向 §11；§10 其他小節與表列皆位元相同。
- **S-2 檢查（CL-DOC-8 (8)、CL-DOC-9 (1)）**：S-2 僅出現在 `DESIGN.md` §11 第 1623 行（與 §12 敏感度列對策欄、Change Log 摘要），§11 引用 S-2 後緊接 EM-10 固定文字說明、兩列皆 0、沒有提供資訊，並已補上 CL-DOC-9 的 Q12 句子（「Q12 的規則 3 在兩個方案下不同（UNKNOWN 與 PASS），但不計入這兩個數（CL-DOC-9）」）；`README.md:32` 已同步為 CL-DOC-9 事實。
- **範圍總結**：`DESIGN.md` 全檔 44 節中僅允許區段變更（檔首、§6.3、§9.2 兩列、§9.7、§10 E2 一列、§11、§12、Change Log 表尾 1 列）；`README.md` 為全文允許區段。

### 3.6 Targeted Mutations（`audit_doc8.py`，於暫存複本執行後刪除）

| # | Mutation | 結果 |
| --- | --- | --- |
| M1 | 修改 §11 主表一格（`8/8` → `7/8`） | 捕獲（表格逐行比對失敗） |
| M2 | 將 `README.md` 的「不支持 H2」改為 `refuted H2` | 捕獲（必要文字缺失與禁用詞命中） |
| M3 | 修改 §6.3 原句最後一個標點（`。` → `！`） | 捕獲（§6.3 原句前綴比對失敗） |
| M4 | 修改 Algorithm 1 內容一字 | 捕獲（DD-DOC-4 與非允許區段檢查失敗） |
| M5 | 修改 §10 非 E2 列一字 | 捕獲（§10 單列 diff 檢查失敗） |
| M6 | 於 `README.md` 插入座標對 `24.1234, 121.1234` | 捕獲（座標樣式掃描命中） |
| M7 | 修改 §12 CL-DOC-9 敏感度列文字 | 捕獲（CL-DOC-9 逐字比對失敗） |
| M8 | 移除 §11 S-2 後的 CL-DOC-9 Q12 句子 | 捕獲（S-2 說明檢查失敗） |

### 3.7 對 Executor C-4～C-8 的審查判斷

- **C-4（§12「鄉鎮代號只在南投縣核對」列未修改）**：可接受。雖然 W-E2-WX 與 W-E2-TOWN-RUN 已在臺中市等路線上成功解析與比對，但未見獨立針對各縣市鄉鎮代號逐一核對之紀錄，維持保守未改符合誠信原則（可於 SIA 視需要同步）。
- **C-5（未將 `TI-E2-TIME-SECONDS` 加入 §12）**：可接受。`derivation-spec-doc.md` §16.2 未列此項，不自行增補符合契約。
- **C-6（新增 OSM 外部連結未做網路可用性檢查）**：可接受。依 CL-DOC-7 與無網路禁令，外部 URL 可用性維持 NOT VERIFIED；文字與兩個 `ATTRIBUTION.md` 逐字相符。
- **C-7（README 執行驗證使用連接埠 8611／8612、`--server.headless true` 與 `.venv` Python）**：可接受。屬合理本機避免衝突之程序偏離，不影響 README 指令之正確性。
- **C-8（§12 四處非 E2 過時狀態更新）**：可接受。四處皆位於 DOC-8 分配區段（§12）內，且更新後陳述皆與 §9.7 事實相符（中油站點快照已進 git、正式入口真實 LLM 呼叫 NOT RUN、Planner 三步驟已於 W-PLN-LIVE-1 與 E2 A3 執行）。其中「Planner 的說明常被拒絕」一列之寫法見 R1-75-02。

## 4. Findings

無 Critical、High 或 Medium finding；**無 blocking finding**。以下兩項為 Low、non-blocking：

| ID | Severity | Blocking | 內容與證據 | 依據 | Disposition & Owner |
| --- | --- | --- | --- | --- | --- |
| **R1-75-01** | Low | 否 | `DESIGN.md` §13 Change Log 的 DOC-8 一列（line 1769）在 pre-R1 targeted correction（`12aff6d`）後未同步補充 CL-DOC-9、§10 E2 列狀態更新與 D-36 之引用（該列仍只寫「含 CL-DOC-8」「依 CL-DOC-8」）。CL-DOC-9 指示 targeted correction 只動指定處與 worklog，故未改 Change Log 屬保守遵循，惟該列摘要與 `12aff6d` 最終內容略有落差 | `derivation-spec-doc.md` §16 CL-DOC-9；DD-DOC-1 | **Accept-as-is**（不阻擋 R1；可於 SPEC-DOC v2 SIA 一併確認）。Owner：Design Authority（SIA） |
| **R1-75-02** | Low | 否 | `DESIGN.md` §12「Planner 的說明常被拒絕，只顯示固定模板」一列（line 1679）保留原句「產品中的 Planner 提示沒有以真實 API 執行過：產品中的真實 LLM 呼叫 BLOCKED（W-PLN-LIVE）…」，並於句尾附加「現況：Planner 的三個 LLM 步驟已在 W-PLN-LIVE-1…與正式 E2 的 A3 中以真實 API 執行；正式入口仍沒有接上真實的呼叫（§9.7）」。同一儲存格內前後狀態並存略顯突兀，但已明確標示「現況：」，不致誤導 | §15.2 現況與預期分開寫；Executor C-8 | **Accept-as-is**（不阻擋 R1）。Owner：Design Authority（SIA） |

## 5. NOT VERIFIED

| # | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-1 | 本次 review assignment 與 Executor 全程的 binding 證據 | 依 Bindings 第 3.3、3.6 節，由派工者於本 session 返回後以 transcript 核對並記入 run record（事件 313 之後） | Orchestrator |
| NV-2 | 完整 `pytest` 測試套件與 `tests/test_app_*.py`／Streamlit 介面啟動檢查 | 依派工指示，本 agy session 不執行完整套件與 `test_app_*.py`／`streamlit`（先前 agy 沙盒曾停滯）；已執行指定之 12 個目標測試檔（`2011 passed`）。完整套件結果由派工者於 run record 另行提供 | Orchestrator |
| NV-3 | 新增外部連結（`openstreetmap.org/copyright`、`fixthemap`、`data.gov.tw/license`）的即時可用性 | 依 CL-DOC-7 與無網路禁令，不發出任何網路請求 | Design Authority / acceptor（依 CL-DOC-7 維持 NOT VERIFIED） |
| NV-4 | 需私有騎乘資料或 Console 實際帳單方可核對之底層項目（如研究用配速表原始值、實際 API 帳單金額） | 本 worktree 無 `data/` 與 `.env`，且無讀取私有資料或 Console 之授權（Bindings 第 3.7 節） | acceptor |

## 6. 高風險類別最低核對範圍總結（`decision-20261117-high-risk-categories.md` §5）

- **H-3（實驗與宣稱的誠信）**：§11 與 `README.md` 所有 E2 數字與 34 列結果表皆逐字對應已審查之 `report-E2FM-20261129-01.md`/`.json` 與 `notes-E2FM-20261129-01.md`；H2 僅用「不支持 H2」；Pilot、模擬預報題、技術檢查均明確區隔；§15.2 全數用語規則與 CL-DOC-8／CL-DOC-9 條款皆成立。
- **H-2（私有騎乘資料與位置）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 **0**；新增行與 `README.md` 掃描座標、私有路徑、行程代號、金鑰前綴皆 **0**；E2 路線僅列公開代號 `R1`～`R3`；無任何已實際外洩之疑慮；需私有資料之底層項目記為 NV-4。

Verdict: PASS
