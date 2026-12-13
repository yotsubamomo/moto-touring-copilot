# Worklog：W-MVP-HANDOVER（TI-MVP-HANDOVER：交付物對 MVP+ 基線 `85a5c5a` 的同步）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-MVP-HANDOVER（TI-MVP-HANDOVER） |
| Lane | Lightweight（`derivation-mvp-handover.md` 第 1 節） |
| 高風險類別 | H-3 涉及；H-1、H-2、H-4 不涉及（第 3 節） |
| 狀態 | **Phase 2 完成（Handover Checklist，第 5 節）；Phase 3 進行中**。independent audit 由派工者依 Bindings 第 3.7 節安排，本 worklog 沒有任何經審查的 PASS |
| 起點（基線） | 分支 `mvp-handover` 的 `5c199e2`（產品程式等於 `85a5c5a`） |
| Topic branch | `mvp-handover`（本機，沒有 push） |
| 日期 | 2026-12-13（`+08:00`） |

## 1. Contract reference

- **Acceptor 的決定 D-76**（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 195 行），逐字：

  > | D-76 | 「Project Owner Decision — TI-MVP-HANDOVER」 | acceptor 親自指示：CR-02 MVP+ Wide 完成 G-8、正式結案，新的產品基線為 `85a5c5a`；批准啟動 TI-MVP-HANDOVER。Phase 1：依既有慣例補 PR #102 的 Merge Record、G-8 與新基線紀錄；遠端 branch 與兩個 stash 保留，未追蹤檔案不加入 git。Phase 2：盤點 `DESIGN.md`、`README.md`、UI Guide、PPT、Demo Script、Demo Video 與其他課程要求的交付資料和新基線的差異，建立 Handover Checklist（Artifact／File、Current State、Required Change、Source of Truth、Acceptance Evidence）。Phase 3：依既有 Governance Workflow 執行，交付物須與 `85a5c5a` 的產品實作、已驗證的實驗結果與現行 Spec 一致；確認 Architecture Consistency、UI and Screenshot Consistency、Feature and Capability Claims、Experiment Data Consistency、Demo Reproducibility、Course Deliverable Coverage；PPT 與 Demo Script 不只換截圖，也要檢查能否傳達研究動機、系統架構、AIoT 技術、Agent 決策流程、實驗結果與研究限制。Scope：不再開發產品功能、Art Direction 或 Layout；不修改 Backend、Agent、Validation Logic、Data Model、`src/`、`app/`、`tests/` 或實驗結果；交件阻斷問題另提變更申請；AC-9 實際投影不得以模擬證據宣告完成。依 Bindings 完成獨立審查，最後提供 Handover Evidence 與 PR，由 acceptor 決定合併 | 2026-12-13（acceptor 親自指示） |

- **D-77**（同檔第 196 行）：影片採 (A)，不重拍、不重新上傳，只加註（D-19 委任）。
- **Design Authority 的 derivation**：`docs/governance/records/decisions/derivation-mvp-handover.md`（最後一次變更的 commit `5c199e2`；工作樹位元組的 SHA-256 `08631CCFB516B13DBE8F3AB7D4A7367C2F210C312D47F801E00713CB71F33491`）。用到：第 1 節 lane；第 2.1 節允許修改的檔案；第 2.2 節禁止範圍與 F-5；第 3 節 checklist；第 4 節 A-1～A-6、N-1～N-6；第 5 節禁止宣稱；第 6 節影片 (A)；第 9 節 routing。
- **Source of Truth**：
  - 產品程式：merge commit `85a5c5a`（PR #102）。
  - Spec：SPEC-APP v1.1（`derivation-spec-app.md` 第 14 節）；`docs/ui/UI_CR01_DELTA.md` 第 15 節。
  - 實作與 gate：`docs/governance/records/worklog/20261212-mvp-impl.md`（第 15 節 self-verification、第 20 節 gate、第 22 節 merge 後的檢查）。
  - 實驗結果：`DESIGN.md` §11 與 `experiments/e1_lite/results/`、`experiments/e2/results/`。
  - 課程：`docs/requirement/requirements_proposal.txt` 第六節 B；`docs/requirement/announcement-20261205-final-submission.txt`。
- **派工**：無角色主 session 依 Bindings 第 3.5 節派 `gov-executor`；派工內容列出可讀的檔案、禁止範圍（`data/`、`.env`、`app/main.py`、`experiments/` 的腳本）與回報要求。

## 2. Executing role and binding reference

- **角色**：`executor`，以 `gov-executor` subagent 執行（fresh dispatch），不是主 session 的 direct execution。
- **進入點**：Bindings；`.claude/agents/gov-executor.md`；Implementation Profile §3～§5、§9；治理 §3.5、§3.7、§3.8；派工列出的契約檔。
- **Binding 核對**（Bindings 第 3.6 節）：本 subagent 的系統資訊寫的模型是 `claude-opus-5-5`；effort 在本 context 內觀測不到，記為 NOT VERIFIED。agentId 本 context 內看不到，由派工者依 transcript 記錄。
- **Bounded assignment**：本次沒有派 `gov-investigator` 或 `gov-bounded-worker`。

## 3. 高風險類別

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 | 不涉及 | 不碰憑證、環境變數、端點、付費呼叫 |
| H-2 | 不涉及 | 不讀 `data/`；擷圖只用示範入口與合成資料；證據掃描本機路徑與使用者名稱 |
| H-3 | 涉及 | 改寫交付物中關於能力、狀態、測試數與基線的宣稱（第 5 節禁止宣稱的範圍） |
| H-4 | 不涉及 | 不改 `src/`、`app/`、`tests/`；規則與狀態的判定沒有改動 |

## 4. 基線的事實（Phase 2 開始時，在本機執行）

| 指令 | 結果 |
| --- | --- |
| `git rev-parse HEAD` | `5c199e22c3c2f6b6dcab3c3289c299bb3e38cb5e`（分支 `mvp-handover`） |
| `git diff --quiet 85a5c5a HEAD -- src app tests pyproject.toml .streamlit experiments` | exit 0（HEAD 的產品程式等於 `85a5c5a`） |
| `git diff --quiet 058b19e 85a5c5a -- src pyproject.toml` | exit 0（`src/`、`pyproject.toml` 與 B4 相同） |
| `git diff --quiet 058b19e 85a5c5a -- experiments` | exit 1：只多了 `experiments/cwa_probe/results/probe-20261205-live4.json`（W-LIVE-4 的摘要，B4 之後加入）。所以 `experiments/` **不能**寫成「與 B4 相同」 |
| `git diff --quiet 3bccc55 85a5c5a -- experiments` | exit 0（`experiments/` 與 `3bccc55` 相同） |
| `git diff --name-only 058b19e 85a5c5a -- src app tests pyproject.toml .streamlit` | 13 個檔：`.streamlit/config.toml`；`app/mtc_app/page.py`、`results.py`、`texts.py`、`visual.py`；`tests/` 的 `test_app_page.py`、`test_app_product_entry.py`、`test_app_results.py`、`test_app_visual.py`、`test_app_weather.py`、`test_app_wide.py`、`test_conf_integration.py`、`test_streamlit_theme.py` |
| `git diff --name-only 6171c36 HEAD -- DESIGN.md README.md docs/final experiments` | W-FINAL-CONSISTENCY（`6171c36`）之後，`experiments/` 與 `docs/final/build_final_slides.py`、`docs/final/paper/` 都沒有變更；`DESIGN.md` 只改 §9.5 一行、`README.md` 只加三列文件表（`git diff --stat`：4 insertions、1 deletion） |
| `git status --short` | 只有三個不屬於本工作的未追蹤檔（`.claude/launch.json`、`docs/cr/CR-02-mvp-plus-impl.zip`、`docs/review/ui-delta-review-20261120.zip`） |

## 5. Handover Checklist（Phase 2）

欄位依 derivation 第 3 節。「Acceptance Evidence」在 Phase 3 填入（第 7 節），這裡先寫要對應的條件。行號是 `5c199e2` 的工作樹。

### 5.1 D-76 列名的六項

| ID | Artifact／File | Current State | Required Change | Source of Truth | Acceptance Evidence |
| --- | --- | --- | --- | --- | --- |
| HC-01a | `DESIGN.md` 檔首現況區塊 | 第 3～7 行是「現況（2026-12-05，程式基線 `058b19e`）」，沒有 MVP+ | 新增「現況（2026-12-13，程式基線 `85a5c5a`）」區塊；B4 區塊逐字保留並標為歷史 | `85a5c5a`；W-MVP-IMPL 第 22 節；SPEC-APP v1.1 | A-1(a)、A-3 |
| HC-01b | `DESIGN.md` §2.4 | 第 145～151 行沒有基線的現況句 | 不需修改：沒有描述目前程式的句子 | — | A-1(a) |
| HC-01c | `DESIGN.md` §3 的 ①～⑧ 表與實作對照表 | 第 209 行 ⑧「Trip Result 與 Validation & Replanning 畫面」；第 211 行表頭與第 218～231 行的現況句標 `058b19e`；第 230 行 ⑧ 列只有 `page.py`、`results.py`、`session.py`，沒有 `visual.py` | ⑧ 列加入 Presentation Module `app/mtc_app/visual.py`（PG-2 的受限例外：`app/` 中只有它呼叫 `st.html`；不計算、不改寫判定）；表頭的現況改標 `85a5c5a`，並說明 `src/` 與 `058b19e` 相同；在 B4 上執行的事實保留 B4 的限定 | `85a5c5a` 的 `app/mtc_app/visual.py`、`page.py`（`git grep`）；SPEC-APP v1.1 §14.2 | A-1(a)(c) |
| HC-01d | `DESIGN.md` §3.1 圖下的說明 | 第 271 行「現況（2026-12-05，程式基線 `058b19e`）」 | 改標 `85a5c5a`（圖與 Mermaid 不改） | 同上 | A-1(a)(c) |
| HC-01e | `DESIGN.md` §4.3 | 第 397 行 Interact「Streamlit 的三個畫面」；第 399 行現況標 `058b19e`；第 406 行 Interact 現況 | 第 399 行改標 `85a5c5a`；第 406 行加入 Wide 兩區版面與 Presentation Module。第 397 行是設計表，不改 | SPEC-APP v1.1 §14.1 | A-1(a)、A-2(c) |
| HC-01f | `DESIGN.md` §8 對照表的介面列 | 第 1071 行表頭「`058b19e` 上以 `git grep` 核對」；第 1095 行 RENDER 列只列 `results.py` | 表頭改為 `85a5c5a`（`src/` 與 `058b19e` 相同的說明）；第 26 行加入 `visual.py` 的呈現函式。Algorithm 1 程式碼區塊不改 | `85a5c5a` 的 `git grep` | A-1(a)(c) |
| HC-01g | `DESIGN.md` §9.1、§9.2 的 app 列 | 第 1124、1126 行位置欄標 `058b19e`；第 1137 行 Streamlit 介面列沒有 `visual.py`；第 1210 行 `app` 的依賴列 | 第 1137 行加入 `visual.py` 與 Wide；第 1210 行加入 `visual.py` 的匯入與 PG-2；第 1124、1126 行改為 `85a5c5a`（`src/` 等於 B4 的 diff 證據） | `85a5c5a`；W-MVP-IMPL | A-1(a)(b)(c) |
| HC-01h | `DESIGN.md` §9.5 | 第 1308 行現況標 `058b19e`；第 1317 行 PPT「27 頁」；第 1318 行影片列沒有 B4 的註記 | 現況句改為 `85a5c5a`；PPT 列依重新產生後的頁數；影片列加 D-77 (A) 的註記；UI 操作說明、示範稿、AC-9、P15、論文作者與 demo site 照實寫 | D-77；本工作的產出 | A-6(c)、A-3(b) |
| HC-01i | `DESIGN.md` §9.7 | 第 1378 行標題、第 1380 行、第 1407～1408 行入口列 | 標題與首段加 `85a5c5a`；B4 的敘述標為 B4 的事實；入口列加 Wide 與 Presentation Module；新增 MVP+ 一列（W-MVP-IMPL 的 gate、merge 後檢查）與「未完成」表的 AC-9、P15、MVP+ 上的正式入口與全新安裝 NOT RUN | W-MVP-IMPL 第 15、20、22 節；derivation-mvp-plus-impl 第 2.3 節 | A-1(a)、A-3(b)(e) |
| HC-01j | `DESIGN.md` §10 的狀態句 | 第 1450 行「已驗證的步驟」標 `058b19e` 全新 checkout | 加「在 B4 上執行」的限定與 MVP+ 上的狀態（MVP+ 的 pytest 是 gate 的執行，不是全新 checkout；MVP+ 上的全新安裝 NOT RUN）。指令字串不改 | W-AB12-B4；W-MVP-IMPL 第 20、22 節 | A-3(e)、HG-7 |
| HC-01k | `DESIGN.md` §11 | E1 Lite、E2、W-LIVE 的數字 | 不需修改：§11 是判準，數字不在本工作範圍（derivation 第 2.1 節） | 結果檔 | A-4 |
| HC-01l | `DESIGN.md` §12 | 沒有 MVP+ 的限制 | 只新增三列：AC-9 實際投影尚未確認；375 px 只有 smoke test；PG-2 的受限例外。既有列不刪 | W-MVP-IMPL 第 15 節；SPEC-APP v1.1 §14.2 | A-3(b)、N-6 |
| HC-01m | `DESIGN.md` Conclusion | 第 1940 行「產品的實際執行」沒有介面的現況 | 補一句 MVP+ 只改呈現層（不是新的分析能力） | 同上 | A-3(a) |
| HC-01n | `DESIGN.md` §13 Change Log | 最後一列是 DOC-14（第 1995 行），沒有 CR-02 MVP+ | 新增 CR-02 MVP+（PG-2 例外、SPEC-APP v1.1）與本工作兩列；既有列不改 | D-73、D-76 | A-1(a) |
| HC-02 | `README.md` | 第 46 行「目前狀態：現況（2026-12-05，程式基線 `058b19e`）」；第 91 行「27 頁」；第 92 行影片列；第 94 行 UI 操作說明列；第 258～263 行 Demo 只有文字；第 112、118、173 行在 B4 上執行的事實 | 「目前狀態」改為 `85a5c5a`；文件表的影片列加 D-77 註記、UI 操作說明列寫明以 MVP+ 重新擷取；Demo 段的畫面文字改為 Wide（左側輸入、右側兩個分頁）；執行的事實只加「在 B4 上執行」的限定；指令字串不改（HG-7） | D-77；`85a5c5a`；W-AB12-B4 | A-2(c)、A-3、A-6(b)(c) |
| HC-03 | UI Guide `docs/final/ui-guide/`（`index.html`、`img/`、三個腳本） | 第 74 行「擷圖日期 2026-12-10・程式基線 B4 `058b19e`・寬 1100 px」；第 82 行「程式目前凍結在 B4」；第 89 行 Centered 的單欄流程；V-05 寫「FAIL 統計」；M 節寫「原因見上方的訊息」；66 張 B4 擷圖；`capture_ui_guide.py` 以 Centered 版面裁切 | 以 `app/demo.py` 在 `85a5c5a` 上重新擷取 17 個情境（Wide）；`index.html` 改寫為兩區版面與新元件（Departure Clock、Daylight Window、Mission Validation、Validation Matrix、idle art）；移除 FAIL 統計表的描述；擷取腳本加 Wide 模式並保留 `capture_mvp_impl.py` 用到的 API；PNG 去除 metadata chunk | SPEC-APP v1.1 §14；DELTA §15；`texts.py`；`app/mtc_demo/` | A-2(a)～(e)、A-5(b) |
| HC-04 | PPT 與講稿（`build_final_slides.py`、`final-slides.pptx`、`final-slides-script.md`） | 27 頁，沒有圖片；第 7 行 docstring 與第 968 行講稿標頭「`058b19e`」；第 8 頁 ⑧「Trip Result、Validation & Replanning 畫面」；第 17 頁「17,382…全新 checkout」；第 18 頁「介面：兩個入口與四個區塊」（Centered）；第 24 頁限制沒有 AC-9；第 27 頁「只在 Windows…執行過」 | 第 8 頁 ⑧ 加 Presentation Module；第 17 頁寫兩個基線的測試數與形式；第 18 頁改為 Wide 的兩區版面與 MVP+ 擷圖，寫明 Presentation Module 只負責呈現；第 24 頁加 AC-9 與 375 px；第 27 頁加 B4 的限定；講稿同步；敘事檢查 N-1～N-6。實驗頁的文字不改（A-4(b)） | `85a5c5a`；DESIGN §11；本工作的擷圖 | A-1(d)、A-2、A-3(e)、A-4(b)、A-6(b)、N-1～N-6 |
| HC-05 | Demo Script `docs/final/live-demo-script.md` | 第 8 行「程式基線 B4 `058b19e`」；第 15 行放在第 18 頁之後；第 42 行「頁面很長…要往下捲」；第 50 行「FAIL 統計表」；第 90 行備案截圖指向 `video/demo-frames/`；第 92 行 B4 的演練 | 全文改寫為 Wide：步驟、要指的元件、頁碼、備案截圖改指 `ui-guide/img/`；§2.1 加 AC-9 投影檢查步驟（標「尚未確認」）；在瀏覽器實際走一次並記錄結果與時間；P15 寫 NOT RUN；B4 的演練保留為歷史 | `85a5c5a`；本工作的走查 | A-5(a)～(d)、N-4 |
| HC-06 | Demo Video `docs/final/video/` | `README.md` 第 3、16 行只寫 2026-12-06 的版本，沒有 B4／MVP+ 的註記 | 依 D-77 (A) 只在 `README.md` 加註；其他檔不改；影片不重拍 | D-77；derivation 第 6 節 | A-2(a) 的例外、A-6(b) |

### 5.2 期末公告的六項（`announcement-20261205-final-submission.txt`）

| ID | Artifact／File | Current State | Required Change | Source of Truth | Acceptance Evidence |
| --- | --- | --- | --- | --- | --- |
| HC-07 | 1. GitHub with demo site | README 第 15 行「目前不提供公開的 demo site」；DESIGN §9.5 第 1320 行同 | 不需修改宣稱：demo site 仍「沒有架設」，照實保留；交付現況的句子併入 HC-01h、HC-02 | 交接 P3；D-76 Scope | A-3(b)、A-6(c) |
| HC-08 | 2. Conference style draft `docs/final/paper/` | `sections/03_system.tex` 第 100 行正文：「three screens」與「17,382 tests…fresh checkout of the implementation baseline」；其餘 `058b19e` 都在註解；`paper/README.md` 第 3 行「內容依 DESIGN.md（程式基線 `058b19e`）」；`figures/` 的 ⑧ 寫「Trip Result and Validation & Replanning screens」 | 只改第 100 行正文：介面改為兩區與兩個分頁、只呈現的 Presentation Module；測試數寫兩個基線與形式。註解不改。改正文後要 acceptor 在 Overleaf 重新編譯，之前是 NOT VERIFIED。`paper/README.md` 與 `figures/` 不在第 2.1 節：不改，理由見 T-1 | `85a5c5a`；W-MVP-IMPL | A-3(e)、A-6；acceptor 待辦 |
| HC-09 | 3. Video 10 min | 同 HC-06；10 分 20 秒（`video/README.md` 第 16 行） | 同 HC-06 | D-77 | A-6(b) |
| HC-10 | 4. PPT 20 pages | 同 HC-04；27 頁 | 同 HC-04；重新產生後仍要 ≥ 21 頁 | 公告 | A-6(b) |
| HC-11 | 5. Report：DIC3＋Infograph `docs/final/dic3/` | `project-analysis.md` 第 3 行「程式基線 B4（`058b19e`）」、第 18 行 ⑧、第 21 行「測試 17,382 passed」、第 26 行「PPT 27 頁」；`build_dic3.py` 第 10、233、297、376、377 行同類內容 | `project-analysis.md` 與 `build_dic3.py` 改為 `85a5c5a`、⑧ 加 Presentation Module、測試數寫基線與形式、頁數依重新產生；以 `build_dic3.py` 重新產生 `.docx`、`.pdf`、資訊圖表；實驗數字不改 | `85a5c5a`；DESIGN §11 | A-1(d)、A-3(e)、A-4、A-2(e) |
| HC-12 | 6. 對話開發 log 匯出 `docs/final/devlog/` | 匯出腳本與掃描報告；匯出結果只交給老師、不進 repo | 不需修改：整個資料夾在第 2.2 節的禁止範圍；繳交前的重新匯出是既有的 P8／P9 步驟，不屬本工作 | derivation 第 2.2 節 | A-6(a)；acceptor 待辦 |

### 5.3 `requirements_proposal.txt` 第六節 B

| ID | Artifact／File | Current State | Required Change | Source of Truth | Acceptance Evidence |
| --- | --- | --- | --- | --- | --- |
| HC-13 | GitHub：完整 Source Code、資料／資料來源、執行與測試方式 | README「安裝」「執行」「資料來源與授權」；How to Run 的指令在 B4 的全新 checkout 執行過 | 指令不改；執行事實加 B4 的限定；MVP+ 上的測試數寫 gate 的形式；MVP+ 上的全新安裝 NOT RUN（若做 A-5(c) 的可選檢查，另記） | W-AB12-B4；W-MVP-IMPL | A-3(e)、A-6(b) |
| HC-14 | README.md：專題介紹、Installation、How to Run、Demo | 第 1、101、114、258 行四個段落都在 | 同 HC-02；機械檢查四段仍在 | 課程規範 | A-6(b) |
| HC-15 | DESIGN.md：Architecture～Limitations 各章 | §3～§12 都在 | 同 HC-01；機械檢查章節 | 課程規範 | A-6(b) |
| HC-16 | Final PPT（> 20 頁） | 27 頁 | 同 HC-04 | 課程規範 | A-6(b) |
| HC-17 | Final Video（YouTube、> 10 分鐘） | 10 分 20 秒，https://youtu.be/kAsRXyvdqr4 | 同 HC-06 | 課程規範；D-77 | A-6(b) |
| HC-18 | Experiments：Dataset、Metrics、Results、Comparison | DESIGN §6.2、§6.3、§11；簡報第 19～23 頁 | 不需修改數字；簡報實驗頁的文字前後相同（以文字擷取的 diff 證明） | 結果檔；W-FINAL-CONSISTENCY | A-4(a)(b)(c) |
| HC-19 | Conclusion：Contributions、Limitations、Future Work | DESIGN §12 與 Conclusion 小節；簡報第 24、25 頁 | §12 新增三列（HC-01l）；Conclusion 補 MVP+ 一句（HC-01m）；簡報第 24 頁加 MVP+ 的限制 | W-MVP-IMPL | A-3、N-6 |

### 5.4 F-5 與 AC-9

| ID | Artifact／File | Current State | Required Change | Source of Truth | Acceptance Evidence |
| --- | --- | --- | --- | --- | --- |
| HC-20 | F-5：`docs/ui/UI_CR01_DELTA.md` §15.8「產品程式還沒有修改」 | DELTA 第 474 行聲明該節不記錄實作狀態 | **不需修改**（derivation 第 2.2 節）：(1) §15.8 是提案當時的陳述，不是錯誤的現況；(2) 實作的事實由 `DESIGN.md` §13 新增的 Change Log 列（HC-01n）與 SPEC-APP v1.1 承載；`docs/ui/` 在禁止範圍 | derivation 第 2.2 節 | A-6(a) |
| HC-21 | AC-9 的實際投影 | W-MVP-IMPL 第 15 節：低對比近似 NOT RUN；實際投影沒有做 | 所有交付物寫「尚未確認」，不以模擬證據宣告完成：DESIGN §12 新列、§9.7 未完成表；示範稿 §2.1 加投影檢查步驟（狀態標籤、淺色、Validation Matrix 與 Departure Clock 的可讀性）；簡報第 24 頁。實際投影是 acceptor 的動作 | D-76 Scope；derivation 第 5 節 | A-3(b)(d)、A-5(d)；acceptor 待辦 |

### 5.5 其他盤點到的檔

| ID | Artifact／File | Current State | Required Change | Source of Truth | Acceptance Evidence |
| --- | --- | --- | --- | --- | --- |
| HC-22 | `docs/final/paper/figures/`、`main.tex`、`references.bib` | Fig. 1 的 ⑧ 是「Trip Result and Validation & Replanning screens (Streamlit)」 | 不需修改：禁止範圍；兩個分頁的名稱在 MVP+ 仍成立，圖沒有錯誤的宣稱 | `texts.py` 的 `TAB_NAMES` | A-1(d) |
| HC-23 | `docs/final/video/` 的 `narration.md`、`final-video.srt`、`demo-frames/`、`capture/`、`build_video.py` | B4 的影片來源（第 71、75 行寫 17382 與「兩個入口」） | 不需修改：D-77 (A)；影片的版本由 `video/README.md` 的註記說明（HC-06） | D-77 | A-2(a) 的例外 |
| HC-24 | `docs/final/handover-evidence/`（新） | 不存在 | 新增：簡報文字擷取與 diff、用語與路徑掃描、PNG 與 `core.xml` 掃描、擷取紀錄、`git grep` 輸出、核對腳本 | derivation 第 2.1 節 | A-1～A-6 |

**T-1（追蹤項，不在第 2.1 節，不修改）**：`docs/final/paper/README.md` 第 3 行寫「內容依 DESIGN.md（程式基線 `058b19e`）」。它描述論文初稿寫作時依據的來源，屬歷史陳述；論文正文第 100 行改完之後，這句仍成立（實驗數字與架構沒有變）。若 Reviewer 或 DA 認為它要改成現況，依 derivation 第 9 節 route 給 DA，本工作不動。

**範圍判定**：以上每一列的 Required Change 都落在 derivation 第 2.1 節的清單內，或寫「不需修改」。沒有列要 route。

## 6. Phase 3 的工作

（Phase 3 進行中，完成後寫入。）

## 7. Self-verification

（Phase 3 完成後寫入。）
