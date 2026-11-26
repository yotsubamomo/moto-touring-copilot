# Worklog — Issue #46（DOC-4）：`README.md` 與 How to Run（實際執行）

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-4（GitHub Issue #46），SPEC-DOC v1 的第四張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-doc.md` 第 3 節；OC-1 第六個 Formal run） |
| Run | `docs/governance/records/run/run-20261126-oc1-run6.md`（本 Executor 沒有修改、沒有 stage 這份 run record；工作期間它在工作目錄中有不是本 Executor 的未暫存修改，維持原樣） |
| 高風險類別 | **H-3**、**H-2**、**H-1**（SPEC-DOC §6.4） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 10 節，沒有阻擋的事項）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run6-doc`，HEAD `5705674`（本 worklog 的 BASE）。`git status --short`：未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage）與不是本 Executor 的 run record 修改。`DESIGN.md` 在 HEAD 與 DOC-3 的受審 subject `222911e` 相同（SHA-256 `e22be3e6…f766`，與 DOC-3 worklog 第 11 節記錄的值相同） |
| 受審 subject | **`0a2118f`**（`README.md`、`DESIGN.md` 的 commit）。HR-10 在這個 commit 的全新 checkout 中執行。本 worklog 在之後的 record-only commit（orch-default §7 P7） |
| 程式基線 | `9cc4773`。`git diff --quiet 9cc4773 HEAD -- src app tests experiments pyproject.toml .streamlit prototype` → exit 0（程式、測試、設定與原型自基線起沒有變更） |
| 日期 | 2026-11-27（本機時間；文件中的現況日期依 SPEC-DOC 寫 2026-11-26，實際執行日寫 2026-11-27） |

## 1. Contract reference

- **Ticket**：Issue #46 的內文，派工交付的副本 `issue6-doc-4-body.md`（在派工者的暫存目錄，不在 repo 內）。本 Executor 重算 SHA-256 為 `2c2db5e2b7410ee0dda45804dcdc8f4e86ec6066902b8e877d71f7ee9e5d0706`，與派工所記相同。內文＝SPEC-DOC §6.0 全文＋§6.4 全文＋引用行。沒有呼叫 GitHub。
  - 內文末行寫「第 4 節」；DA 決定在 derivation **第 5 節**（已知的轉錄錯誤；`decision-20261126-issue43-qda.md` 的 C-7、R-43-ORCH-1；acceptor 決定 Issue 不加註）。本工作以第 5 節讀取。
- **Spec**：SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`，全文讀過：§4.1～§4.5（§4.3 的 PyPI 與 `localhost`，A-2）、§5（DD-DOC-1～5、ST-1～8、WD-1～6、AF-\*、HR-1～HR-10）、§6.0、§6.4、§7～§9（第 9 節歸 DOC-4 的 tracked items）、§10、§14 的 **CL-DOC-1～CL-DOC-6**。
- **Ticket 建立後追加的 requirements**（TI-CON-PLN-R29：在派工 pack 中，不改寫 Issue）：
  - `decision-20261126-issue43-qda.md` 第 4 節：**R-43-DOC4-1**（README 第 3、20 行的四筆）、**R-43-DOC4-2**（最終 subject 的 E-4 沒有 CL-DOC-2 第三類的命中）、**R-43-DOC4-3**（錨點只用在可核對時）。
  - `decision-20261126-issue44-qda.md` 第 4 節：**R-44-DOC4-1**（出發油量、候選出發時間的寫法）。
  - `decision-20261127-issue45-qda.md` 第 4 節：**R-45-DOC4-1～R-45-DOC4-5**，依 **CL-DOC-6**：README、§10、Change Log 之外只允許四處——§4.2 規則 5 列的註記、§4.1 第 280 行與 §5 第 559 行的註記、§9.7 第二表的一列；原句逐字保留。其他同類的不一致：停止並 route 至 Design Authority，不修改。
- **依賴**：DOC-1（#43）、DOC-2（#44）、DOC-3（#45）都已結案；README 摘要它們的結果，現況以 §9.7 為準。
- **上位**：OC-1 §2.1 第 6 項、AB-12（「Installation、How to Run 實際跑過」）、AB-1 的 README 部分、AB-4、AB-10、AB-13；root `CLAUDE.md` 的私有資料、憑證、誠信與用語規則；Bindings m7（第 5 節的 release gate：README 的安裝與執行要實際跑過）。
- **派工的追加限制**：網路只限 `pip` 連到 PyPI 與 `localhost`；不執行 `experiments/` 下的任何腳本；不呼叫任何 LLM API、不建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization`、`ValhallaClient`；沒有真實路線或天氣請求；沒有 `gh`／GitHub；伺服器只在 `localhost` 啟動、檢查後停止；文件與 worklog 不寫真實檔名與本機絕對路徑；HR-10 的 checkout 在 repo 外的短路徑，結束後移除 worktree 的登記；只 stage `README.md`、`DESIGN.md` 與本 worklog；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a7f00f6fefe8af3b7`（`agent-a7f00f6fefe8af3b7.meta.json` 的 `agentType` 是 `gov-executor`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀 `subagents/agent-a7f00f6fefe8af3b7.jsonl`，撰寫本節時 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，159 則；`meta.json` 的 `model` 是 `claude-opus-5-5`。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。所有讀取、核對、執行與修改由本 Executor 自己完成。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**：`README.md` 全文（AC (1)）；`DESIGN.md` §10 全文；§13 Change Log 表尾一列；CL-DOC-6 的四處（§4.1 第 280 行、§4.2 第 298 行、§5 第 559 行的註記，§9.7 第二表新增一列）。

**沒有修改**：`DESIGN.md` 的其他每一行（第 8.2 節）；程式、測試、`experiments/`、FM-6 的 16 個檔與 `ANALYSIS_PLAN.md`、`pyproject.toml`、`.streamlit/`、`.gitignore`；`docs/spec/`、G3（`prototype/index.html`、`docs/ui/`）、上位文件、`docs/figures/`、治理檔案、root `CLAUDE.md`、`AGENTS.md` 與其他 records。沒有新增圖片、截圖、腳本或 tooling（第 8 節的檢查腳本在 repo 外的暫存目錄，不進 git）。

**排除（§6.4）**：root `CLAUDE.md` 的 Commands（Q-ACC-DOC-1，acceptor）；執行需要私有資料、`.env` 或付費 API 的指令；截圖與圖片。

## 4. Work performed

1. 讀 root `CLAUDE.md`、Bindings m7（第 2～7 節）、impl-default v2 §3～§5、§9、治理 §3.5、§3.7、§3.8；Issue 內文（重算雜湊）；SPEC-DOC 全文含 §14；三份 QDA record 中的 R-43-DOC4-\*、R-44-DOC4-1、R-45-DOC4-\* 與其理由；DOC-3 worklog 的格式、第 8 節與附錄 A。
2. 讀與 README、§10 的陳述有關的來源（第 7 節逐處列出）：`pyproject.toml`、`.streamlit/config.toml`、`.gitignore`、`app/demo.py`、`app/main.py`、`app/ui0_mock_app.py` 的檔首、`app/mtc_app/texts.py` 的畫面文字、`app/mtc_demo/cases.py` 的檔首、`src/moto_copilot/contracts/__main__.py` 與 `ingest/__main__.py` 的 `argparse`、`experiments/e1_lite/run_e1.py`、`holdout_eval.py` 的檔首與 `argparse`、`experiments/llm_smoke_test/smoke_test.py` 的 `--self-test` 路徑（只讀原始碼）、`derivation-spec-app.md` 的 HT-1～HT-4、`DESIGN.md` 的 §2.2、§4.1、§4.2、§9.7、§11、§12、`docs/proposal/source/05-ai-usage.md` 的標題、`decision-20261121-issue32-qda.md` §4.2、`9cc4773` 的 `planner/form.py`、`routing/target_gpx.py`、`app/mtc_app/form.py`。
3. 修改 `DESIGN.md` 與 `README.md`（第 7 節），在 topic branch 作本機 commit `0a2118f`。
4. **HR-10**（第 8.1 節）：在 repo 外的短路徑以 `git worktree add --detach` 建立 `0a2118f` 的 checkout，建立全新的 `.venv`，照 README 的文字逐一執行每一個指令，另執行 §10 的 UI-0 指令；結束後移除 worktree。
5. 其他驗證（第 8 節）：主 checkout 的 pytest、E-1 的 `git grep`、保留區塊的 SHA-256、三處註記拿掉後的位元比對、§9.7 只新增一列、hunk 位置、連結與錨點、E-4 用語掃描、E-6 掃描、阻擋非 loopback 連線的 pytest（「不連網」的核對）。
6. 新增本 worklog，作 record-only 的本機 commit。

## 5. AC 表（E-2）

| AC | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| (1) | README 的組成：專題介紹（單一 Planner LLM＋確定性工具＋獨立 Validator；典型與保守估計，保守估計不是百分位數；≥70% 是自訂的提醒，不是官方警特報）、目前狀態（§5.4 的摘要與 §9.7）、文件（保留 Proposal 的 PDF、PPTX、影片連結）、Installation、How to Run、Demo（WD-4）、資料與隱私（WD-2、WD-3）、AI 使用；刪除過時說法（TI-APP-DOC-1）；架構圖依 WD-5 | README 各節（第 7.1 節逐節的來源）。「Proposal 階段，尚未實作」「P50 / P90 區間」「和 Google Maps 兩輪車預估時間比較」「多個 Agent 分工」都已刪除（第 8.6 節：README 的詞表命中只剩兩筆否定句）。PDF、PPTX、YouTube 三個連結逐字保留（第 8.5 節）。架構圖：Proposal 階段的五個 Agent 圖不再嵌入，README 指向 `DESIGN.md` §3、§3.1、§8 的 MVP 架構（WD-5 的「若保留」不適用） | 符合 |
| (2) | §10：「已驗證的步驟」與「需要授權、本次沒有執行」兩個小節，依 HR-1～HR-9；README 的步驟是 §10 已驗證步驟的子集 | §10 的兩個 `###` 小節；HR 的逐項對照在第 7.2 節。README 的 7 個指令（2 個安裝、pytest、契約 CLI、兩個入口、原型伺服器）逐字出現在 §10 的第一小節；§10 另有 UI-0 一個指令（HR-8，已執行） | 符合 |
| (3) | HR-10：README 的每一個指令在全新的 checkout 與 `.venv` 中照文字執行；pytest 全數通過；契約 CLI 四項 OK；兩個入口的 health 正常；原型伺服器正常 | 第 8.1 節：每一個指令的 exit code 與關鍵輸出；PyPI 可連線（安裝沒有 BLOCKED） | 符合 |
| (4) | HR-1 的環境陳述 | README「安裝」第一段與 §10「環境」：只在 Windows、Git Bash、Python 3.11.2 執行過；其他 NOT VERIFIED；`requires-python` 只是宣告，3.13 以後沒有執行過 | 符合 |
| (5) | README 與 §10 的每一個連結與錨點都指向追蹤中的檔案或存在的標題 | 第 8.5 節的表 | 符合（兩個外部連結無法離線核對，記 NOT VERIFIED；沒有使用錨點） |
| (6) | HR-8：可選項目只在實際跑過時列入 README | UI-0 已執行（第 8.1 節），列在 §10，沒有列在 README；Smoke 的 `--self-test` 沒有執行（派工不允許執行 `experiments/` 的腳本），移到 §10 第二小節並標 NOT RUN，README 沒有列 | 符合 |
| (7) | E-1～E-8 | 第 8 節 | 符合 |
| R-43-DOC4-1 | 修正 README 第 3 行「多個 Agent 分工規劃、互相驗證」與第 20 行「P50 / P90 區間，和 Google Maps 兩輪車預估時間比較」 | 兩句都已刪除；新的專題介紹寫一個 Planner LLM＋確定性工具＋獨立 Validator 與典型／保守估計（第 7.1 節 R1、R3） | 符合 |
| R-43-DOC4-2 | 最終 subject 的 E-4 沒有 CL-DOC-2 第三類的命中；README、§10 的命中修正或屬第一類；其他區段沿用 DOC-1～DOC-3 的分類 | 第 8.6 節：212 筆，全部分類，第三類 0 筆；正面的違規說法 0 筆 | 符合 |
| R-43-DOC4-3 | README 連到 `DESIGN.md` 章節時，錨點只用在可核對時；否則以章節編號的文字指向並記 NOT VERIFIED | README 與 §10 **沒有使用任何錨點**：GitHub 對含全形括號、反引號的標題產生的錨點無法離線核對（NOT VERIFIED），所以一律寫成「[DESIGN.md](DESIGN.md) 的 §9.7」之類的文字指向。舊 README 的 `DESIGN.md#10-how-to-run` 已刪除 | 符合 |
| R-44-DOC4-1 | 寫到出發油量或候選出發時間時：油量是表單必填、缺少時以欄位錯誤擋下；候選出發時間由程式依固定規則產生 | README 第 5 行：「候選出發時間由程式依固定規則產生，不由 Planner 決定」（Algorithm 1 第 05 行；`DESIGN.md` §4.3 的 Plan 列）。README 與 §10 沒有寫到出發油量 | 符合 |
| R-45-DOC4-1 | §4.2 規則 5 列 PASS 條件的原句之後、同一儲存格內的括號現況註記，引用 issue32-qda §4.2（R-32-DOC-1）；原句逐字保留；其他儲存格與規則 1～4 不改 | 第 7.3 節的舊／新文字；第 8.3 節：拿掉註記後與 BASE 第 298 行位元相同；§4.2 只有第 298 行不同 | 符合 |
| R-45-DOC4-2 | §4.1 第 280 行、§5 第 559 行在「先由 CLI 支援／指定」之後各插入括號現況註記（尚未實作；沒有規劃用的 CLI；`PlanForm` 的欄位、`routing` 的函式參數、介面 v1 傳 `None`；見 §9.7、§12）；原句逐字保留 | 第 7.3 節；第 8.3 節：兩行拿掉註記後與 BASE 位元相同；事實的核對在第 7.3 節的「依據」 | 符合 |
| R-45-DOC4-3 | §9.7 第二表新增一列（項目、狀態、缺什麼、由誰解決、FR1 依 record 的文字）；既有各列不改 | 第 7.3 節；第 8.3 節：第二表由 15 列變 16 列，原 15 列逐字且順序不變 | 符合 |
| R-45-DOC4-4 | 變更表逐字列出四處的舊文字、新文字與依據；E-5 的例外；Change Log 列寫出四處 | 第 7.3 節（舊文字逐字）；第 8.3、8.4 節；Change Log 第 1515 行的「另依 CL-DOC-6 修改四處」 | 符合 |
| R-45-DOC4-5 | README 與 §10 不描述折返位置的輸入為可用；寫到目標 GPX 時寫正式入口尚未讀取、示範入口只用合成資料；寫到規則 5 時用語一致 | README Demo 一節：「正式入口在 v1 還不讀取目標 GPX；目標 GPX 的折返位置輸入（命令列或介面）尚未實作」「情境中的目標路線 GPX 也是合成的」。README 與 §10 沒有描述規則 5 的檢查範圍 | 符合 |

## 6. 第 9 節歸 DOC-4 的 tracked items

| Tracked item | 歸 DOC-4 的部分 | 位置 | 來源 |
| --- | --- | --- | --- |
| TI-APP-DOC-1 | README 的改寫與 HT-1～HT-3 | README 全文；§10 第一小節（HT-1 的兩個入口指令、HT-2 的匯入路徑說明、HT-3 的 pytest） | `derivation-spec-app.md` §4.11（HT-1～HT-4）、§9.2 的 TI-APP-DOC-1 列 |
| NV-PY（DOC-4 部分） | §10 與 README 寫明只在 Windows、Python 3.11.2 驗證 | README「安裝」第一段；§10「環境」 | SPEC-DOC HR-1；各 phase acceptance 的 NV-PY 列（DOC-3 worklog 第 6 節已列出） |
| RV-E1-1～RV-E1-3（DOC-4 部分） | §10 的 E1 指令放在 HR-9 小節 | §10 第二小節的 E1 Lite 列 | `derivation-spec-e1.md` §11；SPEC-DOC §9.2 |
| C-19-5 | HR-9 的 E1 指令寫明 `PYTHONPATH=src` | §10 第二小節的前言（「都需要…以 `PYTHONPATH=src` 執行（C-19-5）」）與 E1 Lite 列 | `docs/governance/records/worklog/issue-19.md` 的 C-19-5 列；`experiments/e1_lite/run_e1.py` 檔首 |
| A-6 | 示範不是實際執行（WD-4） | README「目前狀態」第 2 點、「Demo」一節；§10 示範入口的說明 | `derivation-spec-app.md` §9.1 的 A-6 |
| C-2、C-3 的文字條件 | WD-2、WD-6 | README「資料與隱私」；第 8.7 節的掃描 | `decision-20261118-issue12-ui0.md` |
| R-32-DOC-1、R-32-DOC-2（§4.2 的規則 5 說明，CL-DOC-6） | §4.2 規則 5 列的註記 | 第 298 行 | `decision-20261127-issue45-qda.md` R-45-DOC4-1 |

## 7. 變更表（E-3）

### 7.1 `README.md`（全文改寫；新的行號）

舊 README 38 行（BASE blob SHA-256 `e35d25c0…e256`）：標題、一段介紹（多個 Agent 分工）、「Proposal 階段，尚未實作」、文件表、系統概要（嵌入 `docs/figures/architecture.png`；P50／P90 與 Google Maps 的比較；驗證 Agent）、「安裝與執行：尚未實作」（連到 `DESIGN.md#10-how-to-run`）、資料與隱私（「外部 API 金鑰以環境變數提供」）、選題與 Proposal 原稿、AI 使用。

| # | 位置（新） | 舊內容（摘要） | 新內容 | 依據（DD-DOC-2 的來源） |
| --- | --- | --- | --- | --- |
| R1 | 第 3 行 | 第 3 行：「…由多個 Agent 分工規劃、互相驗證…」；第 5 行：「目前為 Proposal 階段，尚未實作」 | 課程名稱、問題與「本專題的設計是…」：依個人配速估計抵達時間、檢查日照／油量／天氣／路況，回答出發時間、加油、風險並說明依據 | `DESIGN.md` §1、§2.1；`docs/requirement/requirements_proposal.txt` 不改；現況另見 R4 |
| R2 | 第 5 行 | 第 22 行「LLM 負責理解與規劃，驗證 Agent…」 | 一個 Planner LLM＋確定性工具＋獨立的 Validator；計畫的數值由主程式從工具輸出填入；候選出發時間由程式依固定規則產生（R-44-DOC4-1）；Validator 決定計畫狀態，Planner 不能改寫 | `DESIGN.md` §4.1（元件表「計畫中的數值由主程式從工具輸出填入」）、§4.2（PD-1「由 Validator 依規則結果決定，Planner 不能改寫」）、§4.3 的 Plan 列與 Algorithm 1 第 05 行 |
| R3 | 第 6、7 行 | 第 20 行「P50 / P90 區間，和 Google Maps 兩輪車預估時間比較」 | `ETA_typ`／`ETA_safe`，「`ETA_safe` 是保守估計，不是百分位數」；規則 3 的 ≥70% 「是本專題自訂的提醒，不是官方的警特報」 | `DESIGN.md` §4.2 的符號段（「它是保守估計，不是分位數」）、規則 3「（專題自訂策略）」；root `CLAUDE.md` 的用語規則；SPEC-DOC §6.4 AC (1) |
| R4 | 第 9 行 | 第 18 行嵌入的 Proposal 架構圖 | MVP 的架構、Flowchart 與 Algorithm 1 指向 `DESIGN.md` 的 §3、§3.1、§8；圖不再嵌入 | WD-5；`DESIGN.md` §3、§3.1（DOC-2）、§8 |
| R5 | 第 11～17 行「目前狀態」 | 第 5 行「Proposal 階段，尚未實作」 | 已實作（以合成資料測試）的清單；示範入口是示範（模擬）；正式入口不能規劃；BLOCKED／NOT RUN／尚未實作的摘要；指向 §9.7 | `DESIGN.md` 檔首的現況區塊與 §9.7（DOC-1）；SPEC-DOC §4.1、§5.4。清單的每一項都在 §9.7 第一表標「已實作（以合成資料測試）」（`contracts`、`ingest`、`routing`、`pace`、`sources`、`validator`、`plan`、`planner`）；ST-1 的括號接在「已實作」之後、清單之前，同 DESIGN 檔首的寫法（CL-DOC-3） |
| R6 | 第 19～28 行「文件」 | 同一張表；DESIGN 的說明是「規劃中的程式結構」 | 表的四列保留，PDF、PPTX、YouTube 三列逐字不變；DESIGN 一列改為現在的章節（含 §9.7、§10）；表下一句：Proposal 是 Scope Reduction 之前的設計，差異見 §13.1、§13.5 | `DESIGN.md` 目錄；檔首的「Proposal 描述的是縮減前的完整設計」；§13.1、§13.5 |
| R7 | 第 30～41 行「安裝」 | 第 26 行「尚未實作」 | HR-1 的環境陳述；`python -m venv .venv` 與 `pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"`；說明三項是依賴與 `dev`、`ui` extras | HR-1、HR-2；`pyproject.toml`（`dependencies`、`dev`、`ui`）；HR-10 的執行（第 8.1 節：測試與兩個入口在沒有 `anthropic` 的環境中都成功） |
| R8 | 第 43～79 行「執行」 | 無 | pytest、契約 CLI、示範入口、正式入口、原型伺服器的指令與說明；`.streamlit/config.toml` 的三項設定；需要授權的指令不列、指向 §10 | HR-3～HR-7；HT-1；`.streamlit/config.toml`（`address = "localhost"`、`gatherUsageStats = false`、`headless = true`）；第 8.1 節（預設網址 `http://localhost:8501` 取自伺服器的輸出；原型的 `http://127.0.0.1:8765/` 以 HR-10 取得）；「不連網」見第 8.2 節 |
| R9 | 第 81～86 行「Demo」 | 無 | 操作步驟（「示範情境（模擬）」「載入情境」「規劃」「回覆並繼續規劃」）；合成資料、腳本化的 Planner、全頁標「模擬」、不是實際執行、不是語言模型的表現或實驗結果；不呼叫 API、不讀上傳的檔案；正式入口還不讀目標 GPX；折返位置的輸入尚未實作 | `app/mtc_app/texts.py` 的 `TX_APP_DEMO_CASE`、`TX_APP_DEMO_LOAD`、`TX_CLARIFY_BUTTON`、`TX_APP_DEMO_BANNER`、`TX_APP_DEMO_SNAPSHOT`、`TX_APP_DEMO_GPX`；`app/mtc_demo/cases.py` 檔首；§9.7 的示範入口、正式入口的設定（W-APP-CONF）兩列；WD-4；R-45-DOC4-5 |
| R10 | 第 88～93 行「資料與隱私」 | 第 30 行：「不放進本 repo」「公開的只會是裁掉起訖附近路段後的衍生資料」「外部 API 金鑰以環境變數提供」 | 原始 GPX 與導出的私有資料不進版控；NFR2 形式的「不送到第三方」「送給語言模型的只有…」（寫成「依設計」）；輸入保護依 WD-3；金鑰只寫「只放在未追蹤的 `.env`，由專題負責人填入」 | WD-2、WD-3、H-1；`DESIGN.md` §2.2 NFR2、§12「行程描述的輸入保護只比對樣式」列；`.gitignore` |
| R11 | 第 95～99 行「AI 使用」 | 第 38 行一句 | Proposal 的附錄 A（連到原稿）；實作與文件依治理進行、紀錄位置；Planner 用 Claude（PD-5 `claude-sonnet-5-5`），產品中的真實呼叫 BLOCKED | `docs/proposal/source/05-ai-usage.md` 的標題「附錄 A：AI 使用說明」；`docs/governance/project-bindings.md`；`docs/governance/records/audit/`（追蹤中 100 個檔）；`decision-20261120-pd5-model.md`；§9.7 的 W-PLN-LIVE 列 |
| R12 | 第 101～103 行「選題與 Proposal 原稿」 | 第 34 行：選題、範圍決策與 Proposal 原稿都在課程 repo | Proposal 原稿指向本 repo 的 `docs/proposal/source/`；選題過程與範圍決策的外部連結保留 | `git ls-files docs/proposal/source` → 15 個檔；外部連結見第 8.5 節 |

### 7.2 `DESIGN.md` §10（全文改寫）

舊 §10（第 1328～1346 行）：「產品功能尚未實作」、`pip install jsonschema pytest`、pytest、契約 CLI、Smoke 的 `--self-test`、原型伺服器。

| HR | 新 §10 的位置與內容 | 依據 |
| --- | --- | --- |
| （前言） | 兩部分的說明、執行日 2026-11-27、紀錄在本 worklog、README 是第一部分的子集、現況見 §9.7 | AC (2)；第 8.1 節 |
| HR-1 | 「環境」段 | NV-PY；HR-1；第 8.1 節的 Python 版本 |
| HR-2 | 「安裝」：兩個指令；三項＝依賴＋`dev`、`ui`；`anthropic` 只有 C3 的真實 API 測試需要 | `pyproject.toml`；第 8.1 節（新的 `.venv` 中 `anthropic` 不存在，pytest 與兩個入口都成功） |
| HR-3 | 「測試」：只用合成資料、不連網、不需要金鑰 | 第 8.1 節（新的 checkout 沒有 `data/`、`.env`、任何 GPX，仍全數通過）；第 8.2 節（阻擋非 loopback 連線的執行） |
| HR-4 | 「資料契約的檢查」與四項 `OK` | 第 8.1 節 |
| HR-5 | 「示範入口」與說明 | HT-1；§9.7 示範入口列；`.streamlit/config.toml`；第 8.1 節 |
| HR-6 | 「正式入口」與「不能規劃」 | HT-1；`app/main.py` 檔首；`TX_APP_NOT_READY`；第 8.1 節 |
| HT-2 | 「兩個入口由 Streamlit 把 `app/` 放進匯入路徑，`PYTHONPATH=src` 提供 `moto_copilot`」 | `derivation-spec-app.md` HT-2；第 8.1 節（兩個入口以文字的指令啟動並回應） |
| HR-8 | 「UI-0 Mock-data Skeleton」（已執行）；Smoke 的 `--self-test` 移到第二小節、NOT RUN | `app/ui0_mock_app.py` 檔首；第 8.1 節；派工的限制 |
| HR-7 | 「UI 原型」：沿用原本的伺服器指令；網址寫成實際核對過的 `http://127.0.0.1:8765/` | 舊 §10 的指令（逐字相同）；第 8.1 節 |
| HR-9 | 第二小節的表：`ingest`、E1 Lite（`run_e1.py` 的四個子命令、`holdout_eval.py`）、C3 的真實 API 測試、Smoke 的 `--self-test`；每列 NOT RUN 與所需的授權；金鑰只寫未追蹤的 `.env`、由專題負責人填入 | `src/moto_copilot/ingest/__main__.py` 第 1～3、210～214 行；`experiments/e1_lite/run_e1.py` 第 1～16、1259～1309 行；`holdout_eval.py` 第 1～13、715～726 行；`smoke_test.py` 第 17～24、615～670、819～857 行（只讀原始碼）；RB-3、RB-4、RB-7；C-19-5 |

### 7.3 CL-DOC-6 的四處（舊文字逐字）

1. **§4.2 規則 5 列（第 298 行）**
   - 舊（BASE 第 298 行）：`| 5 可追溯 | 計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中 | 不適用（只有 PASS／FAIL） |`
   - 新：在「Planner 說明文字中的每個數字也都出現在工具輸出中」之後、同一個儲存格內插入：`（2026-11-26 的現況註記：程式以樣式比對實作這條定義，涵蓋 ASCII 數字、列出的單位與道路寫法，不檢查不加單位的中文數字與以文字寫出的數；PASS 不表示說明中的所有數字都已驗證；其他界線見 §12「規則 5 只比對樣式」。來源：`docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 4.2 節的 R-32-DOC-1）`
   - 依據：R-45-DOC4-1；`decision-20261121-issue32-qda.md` §4.2 的 R-32-DOC-1 列（第 79 行）；§12 的「規則 5 只比對樣式」列存在（第 1442 行）。
2. **§4.1 路線工具段（第 280 行）**
   - 舊（子句）：`折返位置以距起點的公里數輸入，先由 CLI 支援；介面上選填的折返欄位是 Should，…`
   - 新：在「先由 CLI 支援」之後插入：`（2026-11-26 的現況註記：尚未實作。程式基線 `9cc4773` 沒有規劃用的 CLI；`PlanForm` 有 `target_gpx_turnaround_km` 欄位、`routing` 以函式參數接受它，介面 v1 傳入 `None`；見 §9.7、§12。來源：`docs/governance/records/decisions/decision-20261127-issue45-qda.md` 的 R-45-DOC4-2；`9cc4773` 的 `src/moto_copilot/planner/form.py`、`src/moto_copilot/routing/target_gpx.py`、`app/mtc_app/form.py`）`
   - 依據：R-45-DOC4-2；`git ls-tree -r --name-only 9cc4773 src` 的 `__main__.py` 只有 `contracts`、`ingest`（沒有規劃用的 CLI）；`9cc4773:src/moto_copilot/planner/form.py` 第 171 行 `target_gpx_turnaround_km: float | None`；`routing/target_gpx.py` 第 116～117、127～128 行的 `turnaround_km` 參數；`app/mtc_app/form.py` 第 214 行 `target_gpx_turnaround_km=None`。§12 的對應列（第 1438 行，DOC-3 已加現況）存在。
   - 同一句在 Change Log 2026-11-15 的列（第 1466 行）也出現；那是歷史紀錄，沒有修改。
3. **§5 目標 GPX 列（第 559 行）**
   - 舊（子句）：`…騎士指定的合法折返位置優先於自動判定；折返位置先由 CLI 指定，介面上選填的欄位是 Should（2026-11-15 的裁決）。…`
   - 新：在「先由 CLI 指定」之後插入與第 2 處相同的註記。
   - 依據：同第 2 處。
4. **§9.7 第二表（新的第 1321 行）**
   - 舊：無（第二表 15 列）。
   - 新：`| 目標 GPX 的折返位置輸入（B2：先由 CLI 支援） | 尚未實作 | 讀取目標 GPX 路徑與折返位置的規劃入口；依賴正式入口的元件提供者（W-APP-CONF） | 設計（之後的 Spec，W-TGPX-TURN） | FR1 |`，放在「正式入口的設定（W-APP-CONF）」列之後（它依賴的列）。
   - 依據：R-45-DOC4-3 的五欄文字（逐字）。

### 7.4 Change Log

第 1515 行（表尾，DOC-3 的列之後）新增一列：日期 2026-11-27、DOC-4 的範圍、README 的組成、§10 的兩個小節、CL-DOC-6 的四處、逐處依據在本 worklog、沒有修改程式與測試、E1 Lite 與 E2 仍是 NOT RUN。既有列逐字不變。

## 8. Verification（self-verification；不是 independent audit）

### 8.1 HR-10：全新 checkout 與全新 `.venv` 的實際執行

- **Checkout**：`git worktree add --detach <repo 外的短路徑> 0a2118f`（exit 0；HEAD `0a2118f536408d6332d04620796a487f2c85323c`）。`core.autocrlf` = **`true`**（來自 Git for Windows 的系統設定檔；worktree 沒有另外設定），所以 `README.md`、`DESIGN.md` 在工作目錄是 CRLF、在 index 是 LF。新的 checkout 中 `git status --short` 為空；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → 0，未追蹤的 `data/`、`.env` 與任何 GPX 都不在其中。`ANTHROPIC_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 在執行的 shell 中都沒有設定（只核對是否存在，沒有讀值）。
- **工具**：Git Bash（`git version 2.40.0.windows.1`）；`python` 指向系統的 Python 3.11.2；`curl` 只用於 `localhost`／`127.0.0.1`。
- 每一個指令都在 checkout 的根目錄照 README 的文字執行（伺服器由一個暫存目錄中的小腳本以 `eval` 執行同一段文字、放到背景，再以 `curl` 檢查並停止）。

| # | 指令（照 README／§10 的文字） | Exit | 關鍵輸出 |
| --- | --- | --- | --- |
| 1 | `python -m venv .venv` | 0 | 新建（執行前不存在）；`.venv/Scripts/python.exe --version` → `Python 3.11.2`；pip 22.3.1 |
| 2 | `.venv/Scripts/python.exe -m pip install "jsonschema>=4.18" "pytest>=8" "streamlit==1.67.0"` | 0 | `Successfully installed`：jsonschema 4.26.0、pytest 9.2.0、streamlit 1.67.0，以及依賴 MarkupSafe 3.0.4、altair 6.3.0、anyio 4.16.0、attrs 26.1.0、certifi 2026.11.20、charset_normalizer 3.5.3、click 8.5.1、colorama 0.4.6、h11 0.16.0、idna 3.20、iniconfig 2.3.1、itsdangerous 2.2.0、jinja2 3.1.6、jsonschema-specifications 2025.9.1、narwhals 2.29.0、numpy 2.4.6、packaging 26.4、pandas 3.1.1、pillow 13.0.0、pluggy 1.7.0、protobuf 7.36.2、pyarrow 26.0.1、pydeck 0.9.3、pygments 2.21.0、python-dateutil 4.0.0、python-multipart 0.0.34、referencing 0.37.0、requests 2.34.2、rpds-py 2026.9.1、starlette 1.10.0、typing-extensions 4.16.0、tzdata 2026.6、urllib3 2.8.0、uvicorn 0.54.0、watchdog 7.1.1、websockets 17.4（共 39 個）。39 個 wheel 都標 `Using cached`（pip 的本機快取）；版本解析與 pip 的新版提示需要 PyPI。另以 `pip index versions streamlit --no-cache-dir` 確認不經快取也連得到 PyPI 的索引（列出 1.67.0）。`anthropic` 沒有安裝（`importlib.util.find_spec('anthropic')` → `None`） |
| 3 | `.venv/Scripts/python.exe -m pytest -q` | 0 | **`10542 passed in 613.85s (0:10:13)`**（2026-11-27 01:13:40 開始）。沒有 failed、error、skipped 或 xfailed；新的 checkout 沒有 `data/`、`.env`、任何 GPX，也沒有 `anthropic` |
| 4 | `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 0 | `data contracts v0.3: tests\fixtures\contract_v02\mock_dataset.json`；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK` |
| 5 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` | （伺服器，停止） | 啟動前 8501 沒有在聽；`Uvicorn server started on localhost:8501`、`URL: http://localhost:8501`；`GET http://localhost:8501/_stcore/health` → HTTP 200 `ok`（約 1 秒內）；`GET /` → HTTP 200；`netstat` 只有 `127.0.0.1:8501 LISTENING`；停止後 8501 沒有在聽 |
| 6 | `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py` | （伺服器，停止） | 同上：health HTTP 200 `ok`，`GET /` HTTP 200，只聽 `127.0.0.1:8501`，停止後沒有在聽 |
| 7 | `.venv/Scripts/python.exe -m streamlit run app/ui0_mock_app.py`（§10，HR-8） | （伺服器，停止） | 同上：health HTTP 200 `ok`，`GET /` HTTP 200，停止後沒有在聽 |
| 8 | `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | （伺服器，停止） | `GET /index.html` 與 `GET http://127.0.0.1:8765/` → HTTP 200，59302 bytes；取得的內容與 checkout 中的 `prototype/index.html` SHA-256 相同（`5dc28960…7b34`，CRLF 的工作目錄版本）；只聽 `127.0.0.1:8765`；停止後沒有在聽 |

- 伺服器的停止：先對背景行程送 `kill`，再以 `netstat` 找出仍在聽該 port 的 Windows 行程、以 `taskkill /F` 結束（四個伺服器都需要這一步，因為 `eval` 的背景子 shell 與實際的 Python 行程不同）。每一個伺服器停止後都以 `netstat` 確認該 port 沒有在聽。
- Health 只證明伺服器在回應；頁面內容（示範的「模擬」標示、正式入口的 `TX_APP_NOT_READY`）由 pytest 的 AppTest（SPEC-APP 的測試）在同一個 checkout 中涵蓋，本 Ticket 沒有用瀏覽器開啟頁面。
- **移除**：結束後 `git worktree remove --force <該路徑>`（exit 0；`--force` 是因為 checkout 中有 git 忽略的 `.venv`、`.pytest_cache` 與 `__pycache__`，沒有追蹤中的修改——移除前 `git status --short` 為空）。之後 `git worktree list` 沒有這一列，資料夾也不存在。`experiments/e1_lite/__pycache__` 來自測試匯入 `experiments/e1_lite` 的模組（pytest 的既有測試），不是執行該資料夾的腳本

### 8.2 「不連網」的核對（HR-3 的陳述）

- 方法：在同一個全新的 checkout 與 `.venv` 中再執行一次完整的 pytest，另外載入暫存目錄中的一個 pytest plugin（`-p netguard -p no:cacheprovider`，以 `PYTHONPATH` 指向暫存目錄；不在 repo 內）。它在匯入時替換 `socket.socket.connect`、`connect_ex` 與 `socket.getaddrinfo`：目標不是 loopback（`localhost`、`127.*`、`::1`）就記錄並拋出 `OSError`，所以任何對外的名稱查詢或連線都會被擋下並留下紀錄（`create_connection` 先經過 `getaddrinfo`，數字位址也會被記錄）。測試自己的 fixture 暫時替換 `connect` 後會還原成這個版本。
- Plugin 本身的核對：在測試之外以 `example.invalid` 與 `192.0.2.1`（文件用的保留位址）各呼叫一次，兩者都被擋下並記錄，沒有發出請求。
- 結果：**`10542 passed in 527.85s (0:08:47)`**，exit 0；紀錄檔 **0 行**——整個測試套件沒有任何對外的名稱查詢或連線的嘗試。HR-3 與 README 的「不連網」以這次執行為依據。
- 這次執行與第 8.1 節的 #3 不同：它不是 README 的指令，只是 self-verification。

### 8.3 E-1：主 checkout 的 pytest 與文件讀取

- 修改後（主 checkout，既有的 `.venv`；HEAD `0a2118f`，`DESIGN.md`、`README.md` 與 commit 相同，SHA-256 見第 11 節；工作目錄另有本 worklog 與不是本 Executor 的 run record 修改）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`10542 passed in 527.45s (0:08:47)`**，exit 0。與 DOC-3 結案時的 10542 相同。`-p no:cacheprovider` 只是不寫 `.pytest_cache`。
- 全新的 checkout 中照 README 執行的結果在第 8.1 節（`10542 passed`）。
- 沒有新增 xfail／skip（沒有修改任何測試）。
- `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`：23 行，與 DOC-3 worklog 第 8.1 節相同（docstring、註解與說明字串；`tests/test_e1_freeze.py:464` 是暫存 repo 中的路徑；`tests/test_app_page.py:73`、`tests/test_streamlit_theme.py:5` 是 `docs/ui/UI_DESIGN.md`）。**沒有測試讀取根目錄 `DESIGN.md` 或 `README.md` 的內容。** 程式引用的章節編號都沒有改變；本 Ticket 只新增 §10 的兩個 `###` 標題。

### 8.4 E-5：範圍、保留區塊與 CL-DOC-6 的保留

- `git diff --name-only 5705674 0a2118f`：`DESIGN.md`、`README.md`（本 worklog 在之後的 record-only commit）。`git diff --stat`：`DESIGN.md` 62 行變更、`README.md` 95 行變更（合計 134 行新增、23 行刪除）。
- 保留區塊的 SHA-256（暫存目錄的 `verify46.py`，以內容定位，比對 `git show 5705674:DESIGN.md` 與修改後的檔案）：

| 區塊 | 修改前 | 修改後 | 行數 |
| --- | --- | --- | --- |
| §8 Algorithm 1 程式碼區塊 | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 相同 | 34 |
| §3 Mermaid 架構圖區塊（含 `U["①`） | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 相同 | 31 |
| §13.1 到檔尾（§13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 相同 | 348 |

  三個值與 DOC-1～DOC-3 worklog 記錄的值相同。

- **三處註記拿掉後的位元比對**（R-45-DOC4-4）：在修改後的行找到「（2026-11-26 的現況註記：」到與它配對的「）」，拿掉後與 BASE 的同一行比較：

| 行 | 區段 | 拿掉註記後＝BASE | SHA-256（兩者相同） | 註記之前緊接的文字 |
| --- | --- | --- | --- | --- |
| 280 | §4.1 | 位元相同 | `fde1d92235b6dddcac1eec9999c4a488dbe8c761831f35c646a01eee35243a9a` | 「先由 CLI 支援」 |
| 298 | §4.2 規則 5 列 | 位元相同 | `834f6a94a166ddde8632eecb53acf1fc1f53f3449486dbd101dc45761fa3a525` | 「也都出現在工具輸出中」（同一個儲存格內） |
| 559 | §5 | 位元相同 | `5d2a98e4f63f8d530cf6fbd2b3d7d68edac1028b8c1e6a33a8da643ee56ba3bb` | 「先由 CLI 指定」 |

  每一行只有一個註記。所以三處原句逐字保留，規則 5 列的其他儲存格與規則 1～4 各列不變（§4.2 只有第 298 行不同，見下表）。
- **§9.7 第二表**：BASE 15 列，修改後 16 列；原 15 列逐字存在且順序不變；新增的只有第 7.3 節第 4 處的一列。第一表與前言不變。
- **Hunk 與區段**（`git diff -U0 5705674 0a2118f -- DESIGN.md`，12 個 hunk；以 `##`／`###` 標題切段核對）：

| # | Hunk | 區段 | 內容 |
| --- | --- | --- | --- |
| 1 | `-280 +280` | §4.1（CL-DOC-6 第 (2) 點的例外） | 第 7.3 節第 2 處 |
| 2 | `-298 +298` | §4.2（CL-DOC-6 第 (1) 點的例外） | 第 7.3 節第 1 處 |
| 3 | `-559 +559` | §5「最小資料契約 v0.3」的目標 GPX 列（CL-DOC-6 第 (3) 點的例外） | 第 7.3 節第 3 處 |
| 4 | `-1320,0 +1321` | §9.7 第二表（CL-DOC-6 第 (4) 點的例外） | 第 7.3 節第 4 處 |
| 5 | `-1329 +1330` | §10 | 前言 |
| 6 | `-1331 +1332,5` | §10 | 「已驗證的步驟」標題、環境、安裝的說明 |
| 7 | `-1335 +1340,6` | §10 | 安裝指令、測試 |
| 8 | `-1336,0 +1347,5` | §10 | 測試指令、契約 CLI |
| 9 | `-1338 +1352,0` | §10 | 舊的契約 CLI 行移位 |
| 10 | `-1341 +1355,21` | §10 | 示範入口、正式入口、匯入路徑、UI-0 |
| 11 | `-1346,0 +1381,11` | §10 | UI 原型的結尾與「需要授權、本次沒有執行」小節 |
| 12 | `-1469,0 +1515` | §13 Change Log 表尾 | 第 7.4 節 |

  第 1～4 個 hunk 是 CL-DOC-6 允許的例外；其餘 8 個在 §10 與 Change Log 表尾。標題的差異只有 §10 新增的兩個 `###`。
- `README.md` 的 hunk（`git diff -U0 5705674 0a2118f -- README.md`，13 個）：`-3 +3`、`-5 +5,13`、`-11 +23`、`-16 +28`、`-18 +30`、`-20,3 +32`、`-24 +34`、`-26 +36,4`、`-28 +41`、`-30 +43`、`-32 +45,25`、`-34 +71,23`、`-38 +97,7`（全文改寫，AC (1)）。
- 換行：修改後 `DESIGN.md`、`README.md` 與本 worklog 都沒有 CR（0 個）；index 中兩份文件是 LF（`git ls-files --eol`：`i/lf`）。

### 8.5 連結與錨點（AC (5)；R-43-DOC4-3）

**沒有使用任何錨點**（`#…`）。README 與 §10 指向 `DESIGN.md` 章節時一律寫「[DESIGN.md](DESIGN.md) 的 §n」或「§n」的文字；GitHub 對含全形括號與反引號的標題產生的錨點無法離線核對，記 **NOT VERIFIED**，所以不用。

| 位置 | 連結或路徑 | 核對 | 結果 |
| --- | --- | --- | --- |
| README（5 處） | `DESIGN.md` | `git ls-files --error-unmatch` | 追蹤中 |
| README 文件表 | `docs/proposal/proposal.pdf`、`docs/proposal/proposal-slides.pptx` | 同上 | 追蹤中（與 BASE 逐字相同） |
| README 文件表 | `https://youtu.be/9ZBrHomaZoI` | 外部；不連網 | 與 BASE 逐字相同；可用性 NOT VERIFIED |
| README AI 使用 | `docs/proposal/source/05-ai-usage.md` | 同上 | 追蹤中；第 1 行是「# 附錄 A：AI 使用說明」 |
| README AI 使用 | `docs/governance/project-bindings.md` | 同上 | 追蹤中 |
| README 原稿 | `docs/proposal/source/`（資料夾） | `git ls-files docs/proposal/source` | 15 個追蹤中的檔 |
| README 原稿 | `https://github.com/yotsubamomo/aiot-classwork` | 外部；不連網（不呼叫 GitHub） | 與 BASE 相同的連結；內容與可用性 NOT VERIFIED |
| README／§10 的章節指向 | §3、§3.1、§8、§9.7、§10、§12、§13.1、§13.5、§11、§6.2 | `grep -n "^## \|^### " DESIGN.md` | 標題都存在；§12 的「規則 5 只比對樣式」列存在 |
| README／§10 的路徑（不是連結） | `app/demo.py`、`app/main.py`、`app/ui0_mock_app.py`、`.streamlit/config.toml`、`prototype/index.html`、`pyproject.toml`、`.gitignore`、`tests/fixtures/contract_v02/mock_dataset.json`、`src/moto_copilot/ingest/__main__.py`、`experiments/e1_lite/run_e1.py`、`experiments/e1_lite/holdout_eval.py`、`experiments/freeze/FM-20261120-01.json`、`experiments/llm_smoke_test/smoke_test.py`、`docs/governance/records/`、`docs/governance/records/worklog/issue-46.md` | `git ls-files --error-unmatch` | 都追蹤中（`issue-46.md` 由本 worklog 的 commit 加入） |

### 8.6 E-4：用語掃描（WD-1；CL-DOC-2；R-43-DOC4-2）

- 指令：暫存目錄的 `scan46.py`（等同以限定路徑的 `git grep -n -F` 逐詞掃描 `DESIGN.md` 與 `README.md` 全文；詞表：`P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`）。每一次出現算一筆。以 `difflib` 把每一筆對到 BASE 的行：沒有改變的行帶出 DOC-3 worklog（附錄 A 與第 8.5 節的 18 筆）對同一行同一詞的分類；改變的行逐筆人工分類。
- **共 212 筆**（BASE 是 208 筆）。**第三類 0 筆**：DOC-4 是最後一張 Ticket，其他 Ticket 的區段沿用它們的分類，`README.md` 與 §10 的命中都屬第一類（保留）或已修正。

| 來源 | 筆數 | 分類（沿用；類別 A～F 的定義見 DOC-1 worklog 第 8.5 節） |
| --- | --- | --- |
| DOC-1 的區段（沒有改變的行） | 112 | B 46、C 16、D 5、E 6、F 39 |
| DOC-2 的區段 | 12 | DOC-2 worklog 第 8.5 節的第一類 |
| DOC-3 的區段 | 18 | B 7、C 4、D 5、E 2（DOC-3 worklog 第 8.5 節） |
| 沒有 Ticket（Change Log 既有列） | 10 | A |
| 沒有 Ticket（§13.1～§13.5） | 47 | A |
| 沒有 Ticket（§1） | 1 | B |
| **本 Ticket 改變的行** | 12 | 下表 |

| 命中 | 詞 | 內容 | 類別 |
| --- | --- | --- | --- |
| `D:280` | 驗證過 ×2 | 原句中的「沒有以真實資料驗證過，文件與報告都不得宣稱它經過驗證」等（原句逐字保留，註記沒有詞表的命中） | B／C（沿用 DOC-1 對這一行的分類「B,C」；註記不改變它們） |
| `D:298` | PASS | 原儲存格「不適用（只有 PASS／FAIL）」 | C 規則值的字面（沿用 DOC-1） |
| `D:298` | PASS、已驗證 | 註記「PASS 不表示說明中的所有數字都已驗證」 | B 否定句（R-45-DOC4-1 指定的意思；R-32-DOC-1「不得寫成說明中的所有數字都已驗證」） |
| `D:559` | 驗證過 | 原句「沒有以真實資料驗證過」 | B（沿用 DOC-1） |
| `D:1330` | 已驗證 | §10 前言：「『已驗證的步驟』是 2026-11-27 在全新的 checkout…照文字執行過的指令」 | H（新）：AC (2) 指定的小節名稱與它的引用；指的是 HR-10 照文字執行過的安裝與執行步驟，不描述產品、實驗或啟發式門檻（ST-8 的對象之外），同一句寫明它的意思與紀錄位置 |
| `D:1332` | 已驗證 | 標題「### 已驗證的步驟」 | H（同上） |
| `D:1515` | 已驗證 | 本 Ticket 的 Change Log 列引用小節名稱「已驗證的步驟」（括號說明「在全新的 checkout 與全新的虛擬環境中照文字執行過」） | H（同上） |
| `R:6` | 百分位、分位數 | 「`ETA_safe` 是保守估計，不是百分位數」（一個詞命中兩個詞表項） | B 否定句（AC (1) 指定） |
| `R:7` | 警特報 | 「這是本專題自訂的提醒，不是官方的警特報」 | B 否定句（AC (1) 指定） |

- **已修正**：BASE 的 README 4 筆（`R:3` 多個 Agent、`R:20` P90、P50、Google；DOC-1 worklog 的類別 G）都已刪除（R-43-DOC4-1）。BASE 的 §10 沒有命中。
- 合計 112 + 12 + 18 + 10 + 47 + 1 + 12 = 212。沒有未分類的命中，沒有第三類，**沒有正面的違規說法**：README 只剩兩筆否定句；`DESIGN.md` 的正面「PASS」只在 ST-7 允許的技術檢查與 gate（類別 D）與規則值的字面（類別 C），「完成」只在不描述產品或實驗的用法（類別 F）與歷史紀錄（A）。
- 五條用語規則（README 與 §10 的全文另外逐句讀過）：`ETA_safe` 只以「不是百分位數」出現；≥70% 只以「自訂的提醒，不是官方的警特報」出現；沒有與 Google Maps 或一般導航比較；沒有提到折返判斷的門檻；隱私說明沒有「只留在本機」或同義的說法（WD-2 的形式）。

### 8.7 E-6：私有資料與憑證（H-2、H-1）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 新增行（`git diff -U0 5705674 0a2118f -- DESIGN.md README.md` 的 `+` 行，134 行）的掃描：座標樣式（兩個帶四位以上小數的數字並列）0；`C:/Users` 0；磁碟代號的反斜線路徑 0；`data/private` 0；`data/bmw` 0；`sk-ant-` 0；`.gpx` 0；`.fit` 0；`AppData` 0；`Temp/` 0；`ANTHROPIC_API_KEY` 0；`printenv`、`echo $`、`cat .env` 0。`data/` 1（§10 環境段「不讀取 `data/` 或任何私有的 GPX」，是否定的說明）。
- 使用者名稱的掃描：命中 1 行，是 README 末段保留自 BASE 的外部連結 `github.com/yotsubamomo/aiot-classwork`（公開的 GitHub 帳號，本 repo 的擁有者；BASE 的 README 已有同一個連結），不是本機的使用者名稱或路徑。見 C-3。
- 新增的文字中沒有私有資料、由它導出的位置、真實檔名、住家附近的座標、金鑰的值或本機的絕對路徑；HR-9 的指令以 `<GPX 資料夾>`、`<不進版控的輸出資料夾>` 等佔位寫出，沒有寫真實的資料夾名稱。沒有由私有資料得到的數字。
- 金鑰（H-1）：README 與 §10 只寫「金鑰只放在未追蹤的 `.env`，由專題負責人填入」；沒有寫任何值、環境變數的設定方式或印出金鑰的方法。
- 本 worklog 的同一組掃描（commit 前）結果在第 11 節。

### 8.8 E-7：高風險類別的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-3**
- **每一句現況陳述都對到 evidence**：README 的每一節對到第 7.1 節的來源；§10 的每一個「已驗證」的指令都對到第 8.1 節的實際執行，沒有跑過的指令（`git clone`、`anthropic` 的安裝、`ingest`、E1、C3、Smoke）不在 README 的步驟中。README 沒有 `git clone` 指令：它需要連到 GitHub，不在本 Ticket 允許的網路範圍，沒有執行，所以不寫（SDOC-AC3）。
- **示範不寫成實際執行**（A-6、WD-4）：README「目前狀態」與「Demo」、§10 的示範入口與 UI-0 都寫「示範（模擬）」與「合成資料、腳本化的 Planner，不是實際執行」；Demo 一節另寫明不是語言模型的實際表現、不是實驗結果。
- **正式入口不寫成能規劃**：README 第 15 行與第 65 行、§10 都寫「不能規劃」「只會列出缺少的元件」；README 的 AI 使用寫「產品中的真實呼叫目前 BLOCKED」。沒有任何地方寫 Planner 能產生真實的計畫。
- **E1 Lite、E2**：README 與 §10 都寫 NOT RUN（E2 另為尚未實作）；沒有任何結果。C3 的真實 API 測試在 §10 寫「NOT RUN（本次）」並指向 §11 的 2026-11-20 紀錄，沒有寫成 PASS。
- **以失敗面檢查**：刻意找可能被讀成「產品已能做」的句子——README 第 3 行改成「本專題的設計是」；「資料與隱私」的 NFR2 寫成「依設計」；「已實作」一律帶「（以合成資料測試）」；pytest 的「不連網」以第 8.2 節的執行核對，不是照抄 HR-3；「三項是依賴與 extras」以新環境中沒有 `anthropic` 而測試與入口都成功核對。
- **環境**：只寫 Windows、Git Bash、Python 3.11.2；其他 NOT VERIFIED。

**H-2**
- 第 8.7 節。隱私說明依 WD-2（「不進版控」「不送到第三方」「送給語言模型的只有…」）與 WD-3（「以樣式比對擋下門牌與座標的常見寫法」、擋不住所有寫法、連到 §12）；沒有寫「只留在本機」或同義的說法，也沒有寫行程描述一定不含私人位置。舊 README 的「公開的只會是裁掉起訖附近路段後的衍生資料」刪除（E1 凍結準備已決定公開版衍生路段表不進 git，這句不再是現況）。
- HR-10 的 checkout 沒有 `data/`、`.env` 或任何 GPX；本 worklog 只寫「repo 外的短路徑」，沒有寫暫存路徑或使用者名稱。

**H-1**
- 第 8.7 節。C3 的付費呼叫沒有執行；沒有安裝 `anthropic`；沒有建立任何 Anthropic client。

### 8.9 E-8：外部活動

- **沒有任何 LLM 或 API 呼叫，沒有支出。** 沒有建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`；沒有設定或印出 `ANTHROPIC_API_KEY`。
- **網路只有兩種**：(1) HR-10 的 `pip install` 與一次 `pip index versions streamlit --no-cache-dir` 連到 PyPI（套件與索引）；pip 本身也查了新版的 pip（它的預設行為，只是提示）。(2) `localhost`／`127.0.0.1` 的 `curl`（health、`/`、`/index.html`）。沒有真實路線或天氣請求，沒有呼叫 GitHub（沒有 `gh`、`git fetch`、`git push`、`git clone` 遠端）。
- Streamlit 伺服器只聽 `127.0.0.1`（`netstat`）；`.streamlit/config.toml` 的 `gatherUsageStats = false`。伺服器啟動時是否另有對外連線沒有以封包層級核對（NOT VERIFIED），但設定不送使用統計，且只在本機執行數秒。
- 沒有執行 `experiments/` 下的任何腳本（`smoke_test.py`、`run_e1.py`、`holdout_eval.py`、`ingest` 的命令列都只讀原始碼）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；所有搜尋都限定在 `DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/` 或以 `git grep`／`git show`／`git ls-files` 讀取。私有資料的計數只用 `git ls-files`。
- **伺服器**：本 Executor 啟動的五個伺服器（第 8.1 節的 4 個加上原型伺服器的第二次核對）都已停止；結束時 `netstat` 在 8501、8765 沒有任何在聽的行程；`python.exe` 的行程只有與本 repo 無關的四個（兩個 MCP 工具的伺服器與它們的啟動器，不是本 Executor 啟動的）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** DOC-4 結案之後是 SPEC-DOC 的 Spec Integration Audit（SPEC-DOC §6.4 末段）。
- 本 worklog 的第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

沒有 routing signal：沒有發現 CL-DOC-6 以外「同類的不一致」需要 route 至 Design Authority，也沒有其他 Ticket 區段中的正面違規說法需要 route 至 Orchestrator。

| # | 事項 | Owner／required authority |
| --- | --- | --- |
| C-1 | **「已驗證的步驟」一詞**。AC (2) 指定 §10 的小節名稱，因此 §10 與 Change Log 有 3 筆「已驗證」的命中（第 8.6 節的類別 H）。它指的是 HR-10 照文字執行過的步驟，不描述產品、實驗或啟發式門檻；但它不是否定句，若 Reviewer 認為應另立分類或改名，屬 SPEC-DOC 的文字，改名需要 Design Authority | Reviewer；必要時 Design Authority |
| C-2 | **Smoke 的 `--self-test` 沒有執行**。HR-8 允許在三個條件下執行；依原始碼（`smoke_test.py` 第 615～670、819～838 行）這個模式不連網、不讀 `data/` 與 `.env`，但本次派工明文不允許執行 `experiments/` 下的任何腳本，所以依 HR-8 的最後一句移到 HR-9 的小節、標 NOT RUN。舊 §10 原本列有這個指令 | Orchestrator（資訊；要不要另行執行由派工者決定） |
| C-3 | **外部連結**。README 保留 BASE 的 YouTube 與 `aiot-classwork` 兩個外部連結；不連網，可用性與內容 NOT VERIFIED。後者含公開的 GitHub 帳號名稱（BASE 已有），不是本機的使用者名稱 | Reviewer（資訊）；README 公開的時機屬 acceptor（RB-1、A-4） |
| C-4 | **pip 的套件來自本機快取**。新 `.venv` 安裝的 39 個 wheel 都標 `Using cached`；PyPI 的可連線以版本解析與 `pip index … --no-cache-dir` 證明。「全新的虛擬環境」成立；pip 的快取不是 repo 或 `.venv` 的一部分 | Reviewer（資訊） |
| C-5 | **兩個 commit**。受審 subject 是 `0a2118f`（`README.md`、`DESIGN.md`），HR-10 在它的 checkout 上執行；本 worklog 是之後的 record-only commit（orch-default §7 P7）。§10 前言提到的本 worklog 路徑在 worklog 的 commit 之後才存在於樹中 | Orchestrator（資訊） |
| C-6 | **Mermaid、錨點與頁面的實際顯示**。README 不使用錨點；頁面的實際內容沒有以瀏覽器開啟，由 AppTest 涵蓋（第 8.1 節） | 資訊 |
| C-7 | 工作期間 `docs/governance/records/run/run-20261126-oc1-run6.md` 在工作目錄中有不是本 Executor 的修改；本 Executor 沒有讀改它、沒有 stage | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節），之後 SPEC-DOC 的 SIA | Orchestrator |
| R-2 | AB-12、AB-1 不因本 Ticket 記為 PASS（SPEC-DOC 第 7 節；W-DOC-FINAL） | 之後 DA |
| R-3 | Q-ACC-DOC-1（root `CLAUDE.md` 的 Commands）不在本 Ticket | acceptor |
| R-4 | Push、PR、合併與 README 公開的時機 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 修改：`README.md`（全文改寫；新檔 SHA-256 `e767d499646c9c345d5643d1d1b102fc592f2d326128599d9faaef3ab8568755`）、`DESIGN.md`（SHA-256 `ffb4edf644a827177bd04f336c7305c86b6e4fede852a89a4ce2b04d8f74aebd`）。
- 新增：本 worklog `docs/governance/records/worklog/issue-46.md`。
- 沒有修改其他檔案。
- Commit（topic branch `oc1-run6-doc`，本機，SA-1；不 push）：
  - `0a2118f`：`README.md`、`DESIGN.md`（受審 subject）。
  - 本 worklog 的 record-only commit：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都只 stage 上列檔案；stage 前確認沒有 `.env`、GPX 或 `data/`；不 stage run record 與 `docs/review/ui-delta-review-20261120.zip`。
- 本 worklog 的 E-6 掃描（commit 前）：座標樣式 0；`C:/Users`、`data/private`、`data/bmw`、`sk-ant-`、`AppData`、`Temp/` 只在第 8.7 節描述掃描詞表的一行；`.gpx` 只在 `git ls-files` 的指令與詞表描述中；使用者名稱類的命中只有公開的 GitHub 帳號（第 8.5 節的外部連結與第 8.7 節的說明）；磁碟代號的反斜線路徑 0；暫存目錄的路徑、session id 0；CR 0。

## 12. 結案（orch-default §7 P8；record-only 的附加，2026-11-27）

本節是附加的紀錄；第 1～11 節沒有改寫。**本次只修改本 worklog**：沒有修改 `README.md`、`DESIGN.md`、程式、測試或其他 records（`git diff --quiet 0a2118f 12cbe45 -- README.md DESIGN.md src app tests experiments` → exit 0；本 worklog 在 `4dee8e6..12cbe45` 之間沒有被修改）。沒有呼叫 GitHub、沒有網路或 API 請求。

### 12.1 R1

- Record：`docs/governance/records/audit/issue-46-c1-r1.md`（SHA-256 `92ecc359174626a5ae45005a9fb999019bee8c59f7cc380e83d0bd2c3ccd4465`；run record 第 6 節事件 37）。`primary_reviewer` Codex `gpt-6.1-sol`／`high`，cycle 1 R1，受審 commit `0a2118f`。**`Verdict: PASS`**，blocking 0、non-blocking 0；routing signal RS46-01 交 Design Authority。
- 先前的嘗試（事件 31～32：Codex 因 usage limit 中止；事件 34～35：agy timeout）都沒有產生 record，不構成 audit。
- Binding 的核對由 Orchestrator 記錄在事件 37，本 worklog 不自述。

### 12.2 RS46-01 與 R-46-1

- 裁決：`docs/governance/records/decisions/decision-20261127-issue46-qda.md`（commit `decb8ab`，SHA-256 `3dfb4c5150bf8cae4160bc126a3f14acb45614ad2baf854ce146d569532ab0a2`；事件 38）。**CL-DOC-7**：AC(5) 的「追蹤中的檔案或存在的標題」只適用於 repo 內的連結與錨點；外部 URL 以「與 BASE 逐字相同或為 AC(1) 所要求保留、沒有新增外部 URL」滿足 AC(5)，可用性記為 NOT VERIFIED，任何 Ticket 與 SIA 都不為此發出網路請求。CL-DOC-7 已附加在 `derivation-spec-doc.md` §14（commit `12cbe45`）。
- 新 tracked：**NV-DOC-EXT**（README 中 YouTube 與 `aiot-classwork` 兩個外部連結的可用性與內容 NOT VERIFIED；acceptor 只供知悉，可在 push 或發布時自行確認，不擋任何工作）。
- #46 不需要 correction，也不需要 R2；R1 PASS 與 P6 的判定不變。
- **R-46-1**：本節即是 R-46-1 要求的附加。第 8.5 節對兩個外部連結的處理（與 BASE 逐字相同、沒有新增外部 URL、可用性 NOT VERIFIED）符合 CL-DOC-7。

### 12.3 Concerns 的最終處置

| # | 事項 | 處置 |
| --- | --- | --- |
| C-1 | 「已驗證的步驟」一詞（E-4 的類別 H） | R1 判在契約內：AC(2) 明文要求該標題，ST-8 的對象是產品、實驗與啟發式門檻；類別 H 是可追溯的說明，不是未分類或正面的違規命中。不需要改名，**結束** |
| C-2 | Smoke 的 `--self-test` NOT RUN | R1 判在契約內（HR-8 是可選且附條件；派工不允許執行 `experiments/` 的腳本）；Orchestrator 知悉，沒有要求另跑。§10 維持 NOT RUN，**結束** |
| C-3 | 外部連結 NOT VERIFIED | **由 CL-DOC-7 解決**（RS46-01，`decision-20261127-issue46-qda.md`）。外部連結的可用性轉為 NV-DOC-EXT（acceptor 知悉） |
| C-4 | pip 的套件來自本機快取 | R1 判在契約內：新的 `.venv` 與 pip 的全域快取不同，沒有要求清除快取。**結束** |
| C-5 | 實作與 worklog 分兩個 commit | R1 判在契約內（orch-default §7 P7；受審文件在 `0a2118f` 之後沒有改變）。**結束** |
| C-6 | Mermaid、錨點與頁面的實際顯示 | R1 判在契約內，NOT VERIFIED 的範圍保留（SPEC-DOC §8.2；R1 的 NV46-RENDER）。**結束**，NOT VERIFIED 不變 |
| C-7 | 工作期間 run record 有他人的未暫存修改 | R1 判在契約內，Orchestrator 資訊；本 Ticket 的 commits 只含 `README.md`、`DESIGN.md` 與本 worklog。**結束** |

### 12.4 最終狀態

- Work item DOC-4：Executor 的工作、self-verification、R1（PASS）與 RS46-01 的裁決都已完成；本附加之後的結案判定由 Orchestrator 依 orch-default §7 P1～P8 進行。
- 受審 subject 仍是 `0a2118f`；本附加是 record-only（orch-default §7 P7）。
- 不是 SPEC-DOC 的 SIA、phase acceptance、任何 AB 的 PASS、OC-1 completion 或 release authorization。AB-12、AB-1 不因本 Ticket 記為 PASS。

### 12.5 NOT VERIFIED／NOT RUN 與 remaining work

- NOT VERIFIED：外部連結（NV-DOC-EXT）；其他作業系統與 Python 版本；GitHub 上 Mermaid 與錨點的顯示；瀏覽器中的頁面；伺服器的封包層外送監測。
- NOT RUN：Smoke 的 `--self-test`；`ingest` 的真實 GPX；E1 Lite 的正式執行；E2；C3 的真實 API 測試；產品中的真實 Planner 與真實路線請求。
- Remaining：SPEC-DOC 的 Spec Integration Audit（Orchestrator；SIA 依 R-46-SIA-1 讀 CL-DOC-7）與之後的 DA phase acceptance；Q-ACC-DOC-1（acceptor）；push、PR、合併與 README 公開的時機（acceptor，RB-1）。
