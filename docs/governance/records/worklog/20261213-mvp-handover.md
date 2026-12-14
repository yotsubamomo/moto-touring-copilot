# Worklog：W-MVP-HANDOVER（TI-MVP-HANDOVER：交付物對 MVP+ 基線 `85a5c5a` 的同步）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-MVP-HANDOVER（TI-MVP-HANDOVER） |
| Lane | Lightweight（`derivation-mvp-handover.md` 第 1 節） |
| 高風險類別 | H-3 涉及；H-1、H-2、H-4 不涉及（第 3 節） |
| 狀態 | **Phase 2 完成（第 5 節）；Phase 3 的修改與 self-verification 完成（第 6、7 節），待 independent audit（H-3，必要）**。audit 由派工者依 Bindings 第 3.7 節安排；本 worklog 沒有任何經審查的 PASS |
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

證據檔都在 `docs/final/handover-evidence/`（下稱 `HE/`）；核對腳本也在那裡，可以重跑。產品程式在整個 Phase 3 都等於 `85a5c5a`（`HE/grep-app-85a5c5a.txt` 第 3 段，exit 0）。

### 6.1 每一列的處理

| ID | 處理 |
| --- | --- |
| HC-01a | 新增檔首「現況（2026-12-13，程式基線 `85a5c5a`）」四點；B4 區塊逐字保留，標為歷史 |
| HC-01b | 不需修改（照 checklist） |
| HC-01c | ⑧ 設計列加 MVP+ 一句；對照表表頭與 5 個現況標籤改為 `85a5c5a`（說明 `src/` 與 B4 相同）；⑧ 實作列列出 Presentation Module 的函式（全部經 `_show` 呼叫 `st.html`）、PG-2、Matrix 取代 FAIL 統計表、MVP+ 上以正式入口實際規劃 NOT RUN |
| HC-01d | §3.1 的說明改標 `85a5c5a`；Mermaid 不改 |
| HC-01e | §4.3 的現況改標；Interact 加 Wide 與 Presentation Module；設計表不改 |
| HC-01f | §8 對照表表頭改為 `85a5c5a`（`app/` 的 `git grep` 見 `HE/`）；RENDER 列加 `visual.py`；Algorithm 1 不改 |
| HC-01g | §9.1 首段與表頭改為 `85a5c5a`；Streamlit 列加 `visual.py`、PG-2、`.streamlit/config.toml`、SPEC-APP v1.1；§9.2 `app` 列加 `visual.py` 的匯入與「只有它呼叫 `st.html`」 |
| HC-01h | §9.5 改為 `85a5c5a` 的交付現況與未完成項；PPT 列（27 頁、2026-12-13 更新、實驗頁不變）；影片列加 D-77 註記；期末公告段落寫論文改句後 Overleaf NOT VERIFIED、DIC3 重新產生、log 繳交前重新匯出、UI 說明與示範稿 |
| HC-01i | §9.7 標題與首段改為 `85a5c5a`；新增 MVP+ 列；正式入口列加 MVP+ NOT RUN；未完成表加 AC-9、375 px、MVP+ 上的全新安裝與正式入口 NOT RUN、P15 NOT RUN |
| HC-01j | §10 首段加 B4 的限定與 MVP+ NOT RUN；6 個現況標籤改為「在 B4 上執行的紀錄（2026-12-05，程式基線 `058b19e`）」；指令字串不改（`HE/command-blocks-check.txt`） |
| HC-01k | 不需修改；§11 與 `85a5c5a` 逐位元相同（`HE/design-blocks-check.txt`） |
| HC-01l | §12 只新增三列（AC-9、375 px、PG-2 例外） |
| HC-01m | Conclusion 加 MVP+ 只改呈現層一句 |
| HC-01n | §13 新增兩列（CR-02 MVP+ Wide、W-MVP-HANDOVER）；既有 403 行依序保留 |
| HC-02 | 「目前狀態」改為 `85a5c5a`（MVP+ 的介面與測試兩點）；W-LIVE-4、W-AB12-B4 與安裝、執行的事實加「在 B4 上」的限定；文件表的影片、示範稿、UI 說明三列；Demo 段新增步驟 3、4（兩區、分頁內容、連到 UI 說明與示範稿）；指令區塊不變 |
| HC-03 | 以 `app/demo.py` 在 `85a5c5a` 上重新擷取 17 個情境（cap2，106 張）；`capture_ui_guide.py` 改為 Wide 的兩區裁切（訊息只取與行程描述同一欄的提示框）；`prepare_images.py` 改為裁空白、256 色、不留 metadata；`build_ui_guide.py` 的部位名稱改為左側／右側；`index.html` 全文改寫（兩區、新元件、第 3 節的值依擷取紀錄、第 4 節 13 項觀察、第 6 節產生方式） |
| HC-04 | `build_final_slides.py` 改第 2、8、17、18、24、27 頁與講稿標頭；第 18 頁改為「介面：寬版的兩區版面」，放 `ui-guide/img/s01-p-page.png` 的上半部與三個說明框；core properties 清掉範本的作者名；重新產生 pptx 與講稿（第 6.3 節） |
| HC-05 | `live-demo-script.md` 全文改寫為 Wide（第 6.4 節）；B4 的演練保留為第 8 節歷史 |
| HC-06 | `video/README.md` 新增「影片與目前介面的關係（2026-12-13）」一節；其他檔不改 |
| HC-07 | demo site 仍寫「沒有架設」；併入 HC-01h、HC-02、DIC3 |
| HC-08 | `sections/03_system.tex` 第 100 行改兩句：介面寫成兩區與兩個分頁、只呈現的模組；測試數寫兩個基線（B4 全新 checkout 17,382；目前介面的基線 17,538，不是全新 checkout）。註解不改。Overleaf 重新編譯 NOT VERIFIED（acceptor 待辦） |
| HC-09 | 同 HC-06 |
| HC-10 | 同 HC-04；27 頁 |
| HC-11 | `project-analysis.md`：基線、② 的位置、⑧（Presentation Module）、測試數兩個基線、影片的 B4 註記與待確認項、PI、結論 1；`build_dic3.py`：docstring、狀態列、⑧ 架構框「Trip Result 區兩分頁／圖只呈現結果」、第 15 區兩點、docx 與 pptx 的 core properties；`py -3 docs/final/dic3/build_dic3.py` 重新產生（報告 5 頁、資訊圖表）。實驗數字的行沒有改（`git diff docs/final/dic3/build_dic3.py` 只有上述行） |
| HC-12 | 不需修改；繳交前重新匯出（acceptor 待辦） |
| HC-13 | 同 HC-01j、HC-02；MVP+ 上的全新安裝 NOT RUN；A-5(c) 的可選檢查沒有做 |
| HC-14 | README 的四段仍在（第 6.6 節） |
| HC-15 | DESIGN 的 13 章仍在（第 6.6 節） |
| HC-16 | 27 頁（≥ 21） |
| HC-17 | 10 分 20 秒，不重拍（D-77） |
| HC-18 | 不改數字；簡報第 19～23 頁文字前後相同（`HE/slides-text-diff.txt`） |
| HC-19 | §12 三列、Conclusion 一句、簡報第 24 頁第 9 項「介面（MVP+）」 |
| HC-20 | 不需修改 |
| HC-21 | DESIGN §12 新列與 §9.7 未完成表、README、簡報第 24 頁、示範稿 §2.1、DIC3 都寫「尚未確認」；投影是 acceptor 的動作 |
| HC-22 | 不需修改 |
| HC-23 | 不需修改 |
| HC-24 | 新增 `HE/`（第 7 節的證據清單） |

37 列：直接修改 22 列（HC-01a、c～j、l～n，HC-02～06、HC-08、HC-11、HC-19、HC-21、HC-24）；隨其他列一併處理 4 列（HC-07、HC-09、HC-10、HC-13）；只做機械檢查 5 列（HC-14～HC-18）；照 checklist 不需修改 6 列（HC-01b、HC-01k、HC-12、HC-20、HC-22、HC-23）。沒有任何列 route。

### 6.2 擷圖（A-2）

- 示範入口：`PYTHONPATH=src .venv/Scripts/python.exe -X utf8 -m streamlit run app/demo.py --server.port 8520 --server.headless true`（背景執行，結束時停止）。擷取前 `git diff --quiet 85a5c5a HEAD -- src app tests pyproject.toml .streamlit` exit 0。
- 第一次擷取（cap1，114 張）發現「行程描述下方的訊息」誤取了右側的涵蓋度提示框；修正 `capture_ui_guide.py`（提示框要與行程描述在同一個 stColumn）後重新擷取 cap2：exit 0，106 張，HEAD `17815f5`，`code_equals_85a5c5a_exit` 0，2026-12-13 10:25:36 開始。擷取紀錄複製在 `HE/ui-guide-capture-log.json`（沒有絕對路徑）。
- cap2 的結果：17 個情境的名稱與 `build_ui_guide.py` 的 SCENARIOS 相同；訊息只出現在 S-11～S-14；S-01～S-06、S-15～S-17 畫出 clock、day、lights、matrix，S-07～S-13 沒有圖，S-14 是 idle art。各情境的值寫在 `index.html` 第 3 節。
- `prepare_images.py cap2` → 106 張、4.1 MB；`check_ui_guide.py`：106 張、106 個引用、缺 0、多 0、重複 id 0；chunk 只有 IHDR、PLTE、IDAT、IEND：PASS。

### 6.3 簡報

- 指令：`py -3 docs/final/build_final_slides.py` → `slides=27 -> final-slides.pptx, final-slides-script.md`。
- 修改前的 pptx SHA-256 `B9F24FEC3195225D263981D5BA8EAD6FC762E80EC91E6E12F771A16ED7830E45`（最後變更於 `6171c36`）；**修改後 `2E8044EF257F68A5785C70DC78C93A946ED1343D04B4FC34E09CC254E78D5093`**，27 頁。python-pptx 的輸出不是逐位元可重現的（同樣的輸入兩次 build 的雜湊不同），所以這個雜湊只對應這次 commit 的檔。
- 文字擷取：`HE/slides-text-before.txt`、`HE/slides-text-after.txt`、`HE/slides-text-diff.txt`；`diff_slides_text.py … 19 23` exit 0：第 19～23 頁 IDENTICAL；有變更的只有第 2、8、17、18、24、27 頁。
- 以 PowerPoint 把第 8、17、18、24、27 頁匯出成圖看過：文字沒有溢出，第 18 頁的圖與三個框沒有重疊（圖在 scratchpad，不進 repo）。
- `check_office_meta.py`：修改前的 `core.xml` 有範本的 `lastModifiedBy`（python-pptx 範本作者的名字）；修改後 creator 與 lastModifiedBy 都是空字串，title 是「Moto Touring Copilot Final PPT」，沒有路徑、使用者名稱或 e-mail。

### 6.4 示範稿與瀏覽器走查（A-5）

- 走查：Claude 桌面應用程式的內建瀏覽器，視窗模擬 1366×768（結束後恢復），`http://localhost:8520/`。結果寫在 `live-demo-script.md` 第 7 節：第一次載入約 12.2 秒；步驟 1 按「規劃」約 0.4 秒出結果（FEASIBLE 16:45）；「規劃」按鈕在頁面約 1700 px、右側結果從約 240 px 開始，按 Home 回到上方（實測可行）；步驟 2 Validation 分頁的兩張圖在第一個畫面內；步驟 3 換情境後分頁停在 Validation；步驟 4 約 0.7 秒出結果（INFEASIBLE，44 個候選，代表候選 16:30，3 輪）；第 3.1 節的四個追問回答後 CONDITIONAL 16:30、規則 4 UNKNOWN。
- 台詞沒有實際念過計時；2 分 30 秒是以字數估計（示範稿第 3 節已寫明）。
- P15（報告用筆電的演練）NOT RUN；AC-9 尚未確認（示範稿 §2.1 第 3 步寫了投影檢查的步驟）。

### 6.5 其他

- DIC3：見 HC-11；`check_office_meta.py`：docx 與 pptx 的 creator、lastModifiedBy 都是空字串（修改前 pptx 有範本作者名、docx 的 creator 是「python-docx」）；`check_pdf_png_meta.py`：兩個 PDF 的 Info 與 XMP 只有標題與 Office 的 Producer，沒有作者、路徑或 e-mail；PNG 的 chunk 是 IHDR、gAMA、pHYs、sRGB、IDAT、IEND（沒有文字或 EXIF）。掃描出的「windows path」三筆（`a:\K`、`v:\k`、`Y:\P`）是壓縮資料中的隨機位元組，不是路徑（PNG 沒有文字 chunk；PDF 的 Info 與 XMP 已逐項列出）。
- `docs/final/video/README.md`：見 HC-06。
- 論文：見 HC-08。改句比原句長，6 頁的版面可能改變（W-FINAL-CONSISTENCY 的 D-1 曾因此不改論文）；是否仍是 6 頁要等 Overleaf 重新編譯。

### 6.6 N-1～N-6（簡報頁與示範步驟）

| 主題 | 簡報頁 | 示範步驟 | 一句摘要 |
| --- | --- | --- | --- |
| N-1 研究動機 | 3、4、5 | — | 騎士出發前要同時判斷日照、油量與天氣；只靠 LLM 規劃不可靠（TravelPlanner、RETAIL 的數字），引出 RQ1、RQ2 |
| N-2 系統架構 | 8、9、10；18（介面頁） | 0、1、2 | ①～⑧ 架構（⑧ 是 Trip Result 區兩個分頁，Presentation Module 只呈現）；一個 Planner、七個工具、一個獨立 Validator；第 18 頁以 MVP+ 擷圖說明左側輸入、右側結果與只呈現的圖 |
| N-3 AIoT 技術 | 6、12、13、14、15 | 1 | 歷史 GPX 配速表、氣象署鄉鎮預報與暮光終、Valhalla 路線引擎、LLM Planner、確定性 Validator 與 ETA；FR8（騎乘中定位與語音）在第 6 頁標 Won't，沒有暗示即時感測；第 11、24 頁寫沒有即時路況來源 |
| N-4 Agent 決策流程 | 10、11、16 | 3、4；第 3.1 節 | 追問、評估全部候選、規則 1～5、重新規劃 ≤ 2 次、例外出口；示範的 INFEASIBLE 與重新規劃紀錄、同一輪追問 |
| N-5 實驗結果 | 19、20、21、22、23 | — | E1 Lite 與 E2 的設計與結果（不支持 H2）、W-LIVE-4 不是實驗結果；文字與修改前相同 |
| N-6 研究限制 | 24、25 | — | 九項限制（第 9 項「介面（MVP+）」：AC-9 投影尚未確認、375 px 只有 smoke test）；Future Work |

時間：示範 2 分 30 秒（時間不夠時 2 分）＋27 頁約 7 分 30 秒＝約 10 分鐘（示範稿第 1 節）。影片 10 分 20 秒（B4，不重拍）。

## 7. Self-verification

### 7.1 A-1～A-6

| 條件 | 結果 | 證據 |
| --- | --- | --- |
| A-1(a) 殘留的 `058b19e`、B4、17,382 | 163 行；自動分類 B4-QUALIFIED 67、HISTORY 75、SRC-EQUAL 5、REVIEW 16。HISTORY 抽看 DESIGN 與 README 的各行：都是日期標示的紀錄、W-LIVE／W-AB12 的事實或 `src/` 在 `058b19e` 上核對的說明。REVIEW 16 行逐行判定：`build_final_slides.py:7`、`build_dic3.py:10、13` 是 docstring 的資料來源（實驗數字取自 `058b19e` 的 DESIGN，§11 未變）；`build_final_slides.py:967`、`build_dic3.py:381、382` 已寫 B4 的限定；`03_system.tex:100` 的 17,382 已寫「backend baseline 的全新 checkout」；論文各節第 1 行的註解、`paper/README.md:3`、`main.tex:3`、`figures/make_architecture.py:3` 是來源註解（禁止範圍或只改正文，T-1）；`video/final-video.srt:399`、`narration.md:3、71` 是 B4 影片的來源（D-77，禁止範圍）。沒有把 B4 寫成現況的行 | `HE/scan-baseline-raw.txt`、`HE/scan_handover.py baseline` |
| A-1(b) diff | 本 commit 的 diff；程式區 `git diff --name-only 85a5c5a HEAD -- src app tests pyproject.toml .streamlit experiments` 為空 | `HE/grep-app-85a5c5a.txt` |
| A-1(c) ⑧ 與 Presentation Module | DESIGN §3 ⑧ 列出 `visual.py` 的函式，與 `85a5c5a` 的 `git grep` 一致；`st.html(` 只在 `visual.py:642`；`app/` 沒有 `unsafe_allow_html`、`components.v1`、`<script`；`page.py`、`results.py` 只新增 `from . import visual`；Mermaid 2 塊、Algorithm 1、§6、§11 與 `85a5c5a` 逐位元相同，§13 既有 403 行依序保留 | `HE/grep-app-85a5c5a.txt`、`HE/design-blocks-check.txt` |
| A-1(d) 簡報與 DIC3 | 簡報第 8、17、18 頁與 DIC3 的 ⑧、PI 都寫 Trip Result 區兩分頁與只呈現的 Presentation Module | `HE/slides-text-after.txt`；`project-analysis.md`；資訊圖表 PNG 看過 |
| A-2(a) 擷圖 | 106 張，`app/demo.py` 在 `85a5c5a` 上擷取 | `HE/ui-guide-capture-log.json` |
| A-2(b) 沒有未標示的 B4 畫面 | `ui-guide/img/` 全部換新（HEAD 的 64 張中 11 張刪除、53 張覆寫，新增 53 張，共 106 張）；B4 的畫面只在影片（README、DESIGN、`video/README.md`、示範稿都標明是 B4） | `git status`；第 6.2 節 |
| A-2(c) 元素名稱 | 20 個元素名稱都出現在 `85a5c5a` 的 `app/` 原始碼；FAIL 統計表只寫成「被 Matrix 取代」；「往下捲」只用於 Wide 實測的「規劃」按鈕位置 | `HE/element-names-check.txt` |
| A-2(d) 17 個情境 | 擷取紀錄與 `build_ui_guide.py` 都是 17 個 | `HE/ui-guide-capture-log.json`；`build_ui_guide.py` 輸出「scenario blocks: 17」 |
| A-2(e) 沒有私人資訊 | 擷圖沒有 `main.py` 的畫面；PNG 沒有 tEXt／iTXt／zTXt／eXIf；pptx、docx 的 `core.xml` 沒有名字；改過的檔與證據檔掃描：絕對路徑只有兩個腳本中 Chrome 的安裝路徑（`C:\Program Files\...`，不含使用者）；home 資料夾名稱只出現在公開的 GitHub 帳號連結（README 兩行、簡報 builder 兩行、文字擷取四行）；e-mail 0 | `HE/check_ui_guide.py`、`HE/check_office_meta.py`、`HE/check_pdf_png_meta.py`、`HE/scan-private.txt` |
| A-3(a) 只改呈現層 | DESIGN 檔首、§3、§9.7、Conclusion、README、簡報第 17、18 頁、DIC3、論文都寫 MVP+ 只改呈現層、`src/` 與 B4 相同 | 各檔；`HE/grep-app-85a5c5a.txt` |
| A-3(b) D-61 三項與 demo site | 仍寫沒有實作、沒有架設 | DESIGN 檔首與 §9.5；README；DIC3 |
| A-3(c) 示範入口的標示 | 簡報第 18、27 頁、示範稿、UI 說明、README Demo 段都寫模擬／合成資料／腳本化 Planner | 同上 |
| A-3(d) 禁止宣稱 | 用語掃描 124 筆（P90／分位數 54、警特報 28、Google Maps 37、只留在 5），本次新增的行中的命中只有否定句（「不是 P90」「不是校正過的分位數」）與 §10 的「已驗證的步驟」章節名；「只留在」5 筆都是否定或 DC-9 的版控外資料；折返沒有寫成已驗證 | `HE/scan-terms.txt` |
| A-3(e) 測試數的基線 | 17,538：W-MVP-IMPL 的 G-2 gate（`785ad9d`）與 merge 後在 `85a5c5a` 上的本機執行，寫明不是全新 checkout；17,382：W-AB12-B4 的全新 checkout（B4） | DESIGN §9.7、§10；README；簡報第 17 頁；DIC3；論文 |
| A-4(a) 數字對來源 | 13 個實驗數字都對到 DESIGN §11 的行，§11 與 `85a5c5a` 逐位元相同；W-FINAL-CONSISTENCY（`6171c36`）已逐項核對；`git diff --name-only 6171c36 HEAD -- experiments` 為空 | `HE/numbers-to-source.md`、`HE/design-blocks-check.txt` |
| A-4(b) 實驗頁 | 第 19～23 頁 IDENTICAL | `HE/slides-text-diff.txt` |
| A-4(c) 標籤 | 實驗頁不變；DIC3 與論文的實驗段落沒有改；W-LIVE-4 仍標「不是 E1 Lite 或 E2 的結果」 | 同上 |
| A-5(a) 示範稿 | 改寫為 Wide，瀏覽器走過並記時間 | 示範稿第 7 節 |
| A-5(b) 頁碼與備案 | 放在第 18 頁之後、回第 19 頁；備案截圖指向 `ui-guide/img/` 的 12 個檔（都存在） | 示範稿第 1、6 節 |
| A-5(c) P15 | NOT RUN | 示範稿檔首 |
| A-5(d) AC-9 | §2.1 第 3 步，標「尚未確認」 | 示範稿 §2.1 |
| A-6(b) 涵蓋 | 簡報 27 頁（≥ 21）；影片 10 分 20 秒；README 有安裝、執行、Demo 與專題介紹；DESIGN 13 章 | 第 6.6 節；`python-pptx` 計數 |
| A-6(c) 未完成項 | 論文作者欄、Overleaf 重新編譯、demo site、AC-9、P15 在 DESIGN §9.5、README、DIC3 照實寫 | 同上 |

### 7.2 其他檢查

- README 16 個、DESIGN 15 個 fenced 區塊與 `85a5c5a` 逐位元相同（`HE/command-blocks-check.txt`）。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。
- 沒有讀取 `data/` 或 `.env`，沒有啟動 `app/main.py`，沒有執行 `experiments/` 的腳本，沒有呼叫付費 API。
- pytest 沒有重跑：本工作沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`（上面的 diff 為空）。

### 7.3 NOT RUN、NOT VERIFIED 與待辦

- NOT RUN：MVP+ 上的全新 checkout 安裝（A-5(c) 的可選檢查沒有做）；MVP+ 上以正式入口實際規劃；P15 演練。
- 尚未確認：AC-9 實際投影。
- NOT VERIFIED：論文改句後的 Overleaf 編譯與頁數。
- Acceptor 待辦：Overleaf 重新編譯；AC-9 投影；P15 演練；論文作者欄；log 繳交前重新匯出；各項上傳與繳交；independent audit（Bindings 第 3.7 節）與 PR、合併。
- Routing：沒有。T-1 仍是追蹤項。

### 7.4 Bounded assignment

沒有派 `gov-investigator` 或 `gov-bounded-worker`。

## 8. Commits（分支 `mvp-handover`，本機，沒有 push）

| Commit | 內容 |
| --- | --- |
| `17815f5` | Handover Checklist（Phase 2，records-only） |
| `5c9c50a` | `DESIGN.md`、`README.md` |
| `e8000e6` | UI Guide（`index.html`、`img/`、三個腳本） |
| `2ed55a3` | 簡報 builder、pptx、講稿 |
| `2eaae32` | 示範操作稿 |
| 本 commit | DIC3、論文第 III 節的兩句、`video/README.md`、`handover-evidence/`、本 worklog 的第 6～8 節 |

每次 commit 前確認暫存的檔不含 `.env`、GPX／FIT、`data/`、`docs/final/devlog/sessions/`、`docs/final/video/build/` 與三個不屬本工作的未追蹤檔；UI Guide 的 commit 以 `git add -A -- docs/final/ui-guide` 限定在該資料夾（為了記錄刪除的 11 張圖），其他 commit 都逐一列出路徑。

## 9. 派工者紀錄：Phase 1、binding、R1（2026-12-13）

**Phase 1**（D-76）：
- PR #102 的 Merge Record、G-8 與新基線寫在 W-MVP-IMPL worklog 第 22 節；授權紀錄新增 D-74～D-77；handoff 的分支、程式與未追蹤檔三列已更新。這些在 commit `75a7d04`。
- 合併 commit `85a5c5a` 上的 gate：完整 pytest **17538 passed**（776.71 秒），`moto_copilot.contracts` 四項都是 OK。
- DA derivation 在 commit `5c199e2`。
- Demo Video 的 Q-1：依 D-19 採 (A)，記為 D-77。

**Binding（Bindings 第 3.6 節）**：派工者讀 subagent transcript，逐則核對 assistant message 的 (model, effort)，全部一致。

| 角色 | agent type | assistant message 數 | (model, effort) |
| --- | --- | --- | --- |
| DA | `gov-design-authority`，fresh | 73 | 全部 (`claude-opus-5-5`, `high`) |
| Executor | `gov-executor`，fresh | 576 | 全部 (`claude-opus-5-5`, `high`) |
| R1 | `gov-primary-reviewer`，fresh | 128 | 全部 (`claude-opus-5-5`, `high`) |

Executor 在第 2 節把 effort 記為 NOT VERIFIED，以上表為準。

**R1 的 reviewer resolution**：
- `agy --version` 是 1.5.28；`binding-verification.md` 最後一次通過 probe 的是第 24 列的 1.5.24。依 Bindings 第 3.3 節的 Qualification，agy 不合格，`primary_reviewer` 因此解析為 Claude path。這是 resolution，不是 substitution。agy 的 re-probe 依 D-74 另外處理。
- Bash 工具在本環境被 harness 拒絕，reviewer 無法執行 git。比照 W-MVP-IMPL 第 18 節的做法，派工者先在主 checkout 原樣執行指令，把 argv、exit code 與原始輸出存在 repo 外的 scratchpad `handover\r1-pack\`，再交給 reviewer 判讀。`MANIFEST.txt` 的 SHA-256 是 `5f09946a80309ddf3d94e10351b51c8b953f85788e91bc90ac31bc2d94b1ca95`，共 20 個檔；產生腳本是 `handover\review_pack.py`。
- 派工時，主 checkout 的 HEAD 是 `318fb4f`，工作樹只有三個不屬本工作的未追蹤檔。

**R1 結果**：
- Record：`docs/governance/records/audit/20261213-mvp-handover-c1-r1.md`，SHA-256 `5610c78f92d8d73abbd739dcf502b78f90ed71bc66499679d83b1c7755d609d9`。
- Verdict：**CLOSURE（PASS）**，沒有 blocking finding。F-1～F-6 都是 Low、non-blocking。

**R1 要求的補充指令**（派工者原樣執行；輸出在 scratchpad `handover\r1-followup.txt`，SHA-256 `66acdb6db8f8f04da07b6b920fd2de08d06f2bd22ac5679b5fce4e221518b17a`）：

1. F-5：對每個 commit 執行 `git show --name-status --format=%H%n%s <c>`，exit 都是 0。各 commit 修改的檔案如下：

   | Commit | 檔數 | 修改的檔案 |
   | --- | --- | --- |
   | `17815f5` | 1 | 本 worklog（Phase 2 checklist，**只動 records**） |
   | `5c199e2` | 1 | `derivation-mvp-handover.md` |
   | `5c9c50a` | 2 | `DESIGN.md`、`README.md` |
   | `e8000e6` | 121 | `docs/final/ui-guide/` 的 `index.html`、三個腳本、`img/*` |
   | `2ed55a3` | 3 | `build_final_slides.py`、`final-slides.pptx`、`final-slides-script.md` |
   | `2eaae32` | 1 | `live-demo-script.md` |
   | `318fb4f` | 33 | `docs/final/dic3/` 的 7 個檔、`docs/final/handover-evidence/*`、`paper/sections/03_system.tex`、`video/README.md`、本 worklog |

2. F-2：`318fb4f:docs/final/paper/figures/architecture.png` 只有一個 tEXt chunk。keyword 是 `Software`，值長 49 bytes，以 pack 12 的 LOCAL 規則檢查**沒有命中**（不含本機路徑、使用者名稱或電子郵件）。這個檔在第 2.2 節的禁止範圍內，本工作沒有修改它。

**Findings 的處理**：

| Finding | 處理 |
| --- | --- |
| F-1 | DIC3 有兩處示範入口的標示少了「模擬」，記為 tracked item **TI-HO-1**。補上需要修改 audit 之後的交付物並再審一輪，本 work item 不做；下次修改 DIC3 時一併補上 |
| F-2 | 已解決，見上面第 2 點 |
| F-3 | 已更正。handoff 的程式列原本寫「`experiments/` 與 B4 相同」，那句是派工者在 Phase 1 寫的，與實際的比對基準不符。現在改為：`experiments/` 與 `3bccc55` 相同，比 B4 多一個 W-LIVE-4 摘要。handoff 是 record-only 路徑（HG-6） |
| F-4 | 資訊，不需處理 |
| F-5 | 已解決，見上面第 1 點 |
| F-6 | `paper/README.md` 第 3 行的基線句，與 Executor 的 T-1 相同，維持 tracked item。R1 標為「可選，需要 DA」：要不要改屬於範圍問題，而且不阻斷，所以本 work item 不 route |

## 10. Release gate（派工者執行；2026-12-13）

S ＝ `318fb4f`，是 R1 以 CLOSURE 結案時審查的 commit。M ＝ `dfeea94ad7d9399222ba92efa653c850bc6052b4`：S 之上只加了 `docs/governance/records/` 與 `docs/handoff/` 的 commit。本節的 commit 同樣只改 `docs/governance/records/`，所以下表對最終的 M 照樣成立。原始輸出在 repo 外的 scratchpad `handover\hg2-pytest.txt`。

| Gate | 結果 | 依據 |
| --- | --- | --- |
| HG-1 | **PASS** | R1（`20261213-mvp-handover-c1-r1.md`）的 verdict 是 CLOSURE，沒有 blocking finding。F-1～F-6 都是 Low：F-2、F-3、F-5 已處理，F-1 記為 TI-HO-1，F-6 與 T-1 相同（第 9 節） |
| HG-2 | **PASS** | 在 M 上執行 `.venv/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider`：`17538 passed in 716.32s`，exit 0。0 failed、0 error，與 W-MVP-IMPL G-2 的數字相同 |
| HG-3 | **PASS** | `git diff --quiet 85a5c5a M -- src app tests pyproject.toml .streamlit experiments` 的 exit 為 0 |
| HG-4 | **PASS** | `git diff --name-only 85a5c5a M` 共 165 個檔，只分布在以下路徑，都在 derivation 第 2.1 節的清單內（Q-1 選 (A)，影片只動 `README.md`）：<br>• `DESIGN.md`、`README.md`<br>• `docs/final/` 中的 `build_final_slides.py`、`final-slides.pptx`、`final-slides-script.md`、`live-demo-script.md`、`video/README.md`、`paper/sections/03_system.tex`<br>• `docs/final/dic3/` 的 7 個檔<br>• `docs/final/ui-guide/` 的 121 個檔<br>• `docs/final/handover-evidence/` 的 23 個檔<br>• `docs/governance/records/` 的 5 個檔<br>• `docs/handoff/` 的 1 個檔 |
| HG-5 | **PASS** | `git ls-files` 列出規定的私有檔、不進 git 的資料夾、`*.zip` 與 `.claude/launch.json`：0 個檔。<br>`git diff 85a5c5a..M` 的新增行：<br>• 金鑰樣式 0；<br>• 經緯度數字組 0；<br>• 本機路徑、使用者名稱與電子郵件 0。公開 repo 網址中的帳號名稱不算，因為它就是公開的 repo 位址。<br>另有 2 行命中 `data/private/`，都是 gate 條件文字中的路徑名稱。<br>二進位交付物（S 上擷取的 pptx、docx 文字與 `core.xml`；`docs/final/` 的 PNG chunk）見 R1 pack 的 09～12：<br>• 本機路徑與使用者名稱 0；<br>• 只有 `paper/figures/architecture.png` 有 tEXt chunk，內容是 `Software`，沒有命中，而且本工作沒有修改這個檔 |
| HG-6 | **PASS** | `git diff --name-only 318fb4f M` 只有 `docs/governance/records/audit/20261213-mvp-handover-c1-r1.md`、本 worklog 與 `docs/handoff/HANDOFF-2026-12-06.md` |
| HG-7 | **PASS** | `README.md`（12 個）與 `DESIGN.md`（15 個）的 fenced code block 在 `85a5c5a` 與 M 上逐字相同。修改的只有說明文字，例如加上「在 B4 上執行」的限定與 NOT RUN 的標示 |
| HG-8 | **待 acceptor** | 必須以 merge commit 合併（`--merge`；不 squash、不 rebase）。合併由 acceptor 決定（D-76） |
| HG-9 | **待 acceptor** | 必須在 acceptor 繳交之前合併（上限 12/24，期限 12/26） |

另外：`git log --format=%B 85a5c5a..M` 中沒有 Co-Authored-By 或 Generated with 等標記。

**仍需 acceptor 進行的事項**：

| 事項 | 現況 |
| --- | --- |
| AC-9 的實際投影 | 示範稿第 2.1 節有步驟，**尚未確認** |
| P15：報告用筆電上的演練 | NOT RUN |
| 論文 | 在 Overleaf 重新編譯、確認頁數（NOT VERIFIED），並補上作者欄 |
| devlog | 繳交前重新匯出 |
| 上傳與繳交 | RB-2 |
| TI-HO-1、T-1／F-6 | tracked item，不阻斷 |

## 11. Push、PR #103、合併（HG-8、HG-9）與合併 commit 上的 gate（派工者；2026-12-13）

**Push、PR 與合併**：
- 第 10 節之後，以 `git push -u origin mvp-handover` 推上遠端，遠端 tip 為 `c193aa1`。
- 開 PR #103「TI-MVP-HANDOVER: deliverables aligned with the MVP+ baseline 85a5c5a, and the PR #102 merge record」，base `main`，PR 說明沒有 Claude 標記。GitHub 回報 `MERGEABLE`／`CLEAN`；本 repo 沒有 CI 檢查。開 PR 是依 D-76「最後提供 Handover Evidence 與 PR」。
- acceptor 指示「幫我合併」（RB-1），派工者執行 `gh pr merge 103 --merge --match-head-commit c193aa18143331837db430cd5209bb2de28a8026`。
- 2026-12-13T03:47:52Z 合併，merge commit 為 `2620bedb6afa301379f93f02527c20a9f49afa3f`，父 commit 是 `85a5c5a` 與 `c193aa1`。`gh pr view 103` 讀回 `MERGED`。
- 合併方式是 merge commit，沒有 squash 或 rebase（HG-8）；在繳交之前合併（HG-9）。
- 本機 `main` 已 fast-forward 到 `2620bed`。遠端 branch `mvp-handover`、`cr02-mvp-plus-impl` 與兩個 stash 都保留。

**合併 commit 上的 gate**（`2620bed`）：在本機 checkout 執行，HEAD 的 tree 與 `2620bed` 相同，追蹤中的檔案在執行前後都沒有修改。

| 檢查 | 結果 |
| --- | --- |
| merge commit 的 tree 與 PR head `c193aa1` 相同（`git diff --quiet c193aa1 2620bed`） | 是，exit 0 |
| `git diff --quiet 85a5c5a 2620bed -- src app tests pyproject.toml .streamlit experiments` | exit 0 |
| 追蹤中的私有檔與不進 git 的檔：`.env`、`*.gpx`、`*.fit`、`data/`、`*.zip`、`.claude/launch.json`、`docs/final/devlog/sessions/`、`docs/final/video/build/` | 0 |
| `.venv/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider` | **17538 passed**（594.43 秒），exit 0 |
| `moto_copilot.contracts`（`tests/fixtures/contract_v02/mock_dataset.json`） | `derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit 0 |

**產物重建的盤點**：比對 `85a5c5a..2620bed`，看 `docs/final/` 中由腳本產生或擷取的檔案在本次是否重新產生。

| 產物 | 本次 | 說明 |
| --- | --- | --- |
| `final-slides.pptx` | 重新產生 | 由 `build_final_slides.py` 產生，27 頁 |
| UI Guide 的 `index.html`、`img/` | 重新產生 | `img/` 的 PNG 有 117 個檔名出現在 diff 中（新增 106 張、刪除 11 張），都由 `app/demo.py` 在 `85a5c5a` 上擷取 |
| DIC3：`project-analysis.docx`／`.pdf`、`infographic-a4.pptx`／`.pdf`／`.png` | 重新產生 | 由 `build_dic3.py` 產生；報告從 4 頁變成 5 頁 |
| 論文的 PDF | 沒有產生 | repo 中沒有論文的 PDF。`sections/03_system.tex` 改了兩句，需要 acceptor 在 Overleaf 重新編譯（NOT VERIFIED）；`figures/architecture.*` 沒有修改，屬於禁止範圍 |
| 影片：MP4、`demo-frames/`、`final-video.srt`、`narration.md`、`build_video.py`、`capture/` | **沒有重建** | 依 D-77 (A)，只在 `video/README.md` 加註。MP4 不進 git，YouTube 上的版本不變 |
| devlog 匯出 | 沒有重建 | 依既有的 P8／P9 步驟，繳交前重新匯出 |

**影片的重現性（觀察，記為 tracked item TI-HO-2）**：
- `build_video.py` 的 deck 步驟會讀 `docs/final/final-slides.pptx`，在第 18 頁之後插入 `demo-frames/`，並逐頁配上 `narration.md` 的旁白。
- 本次的 `final-slides.pptx` 已經是 MVP+ 版本，所以在 `2620bed` 上重跑 `build_video.py`，結果會是新簡報加上 B4 的示範畫面與舊旁白，不會重現 YouTube 上的影片。
- 重現已發布的影片，要用 `85a5c5a`（或更早的 `a433e78`）的 checkout。
- 這不影響已發布影片的內容，也不違反 D-77（影片的原始檔都沒有修改）。不過 `video/README.md` 的建置說明沒有寫明這一點。是否補註，或是否改選 D-77 的 (B) 重拍，由 acceptor 決定。

本節在本機分支 `record-pr103-merge`（從 `2620bed` 開出），只 commit 在本機，沒有 push（RB-1）。

## 12. 第二輪 V1：重拍期末影片（D-78；Executor；2026-12-13）

### 12.1 Contract reference、角色與 binding

- **Acceptor 的決定 D-78**（`decision-20261127-acceptor-authorizations.md` 最後一列）：推翻 D-77，Q-1 改採 (B)「重拍，由 acceptor 上傳」。依 `derivation-mvp-handover.md` 第 9 節，第 6 節 (B) 的範圍自動生效，不需要新的 DA 裁決。分兩段：V1 重拍並經 R1；acceptor 審看 MP4、親自上傳並決定舊影片是否下架（RB-2）；V2 更新網址並在 HG-1 之前納入 audit。
- **V1 的範圍**（派工內容，與 derivation 第 6 節 (B) 一致）：可改 `docs/final/video/` 的 `narration.md`、`final-video.srt`、`demo-frames/`、`capture/`、`build_video.py`、`README.md`，以及本 worklog 第 12 節之後。README、`DESIGN.md`、DIC3、資訊圖表留到 V2。簡報（`final-slides.pptx`、`build_final_slides.py`、`final-slides-script.md`）不改。
- **其他依據**：derivation 第 2.1 節的截圖規則、第 4 節 A-6 (b)（影片 ≥ 10 分鐘）、第 5 節禁止宣稱、第 7 節 audit、第 9 節 routing；root `CLAUDE.md` 的用語規則與私有資料規則。
- **角色**：`executor`，以 `gov-executor` subagent 執行（fresh dispatch）。
- **Binding**（Bindings 第 3.6 節）：本 context 的系統資訊寫的模型是 `claude-opus-5-5`；effort 在本 context 內觀測不到，記為 NOT VERIFIED；agentId 本 context 看不到。兩者由派工者依 transcript 記錄。
- **Bounded assignment**：沒有派 `gov-investigator` 或 `gov-bounded-worker`。
- **起點**：分支 `video-reshoot`，HEAD `693e5e5`（開工時以 `git rev-parse --abbrev-ref HEAD`、`git log --oneline -1` 確認）；`git diff --quiet 85a5c5a HEAD -- src app tests pyproject.toml .streamlit experiments` exit 0。

### 12.2 V1 checklist

| ID | 檔案 | 現況（`693e5e5`） | 修改 | 依據 | 證據 |
| --- | --- | --- | --- | --- | --- |
| V1-1 | `narration.md` | B4 版旁白：S1～S27 對應舊簡報，D1～D5 是 B4 介面（Trip Planner、規則結果分頁等），檔首寫程式基線 `058b19e` | S1～S27 改寫為 PR #103 簡報第 1～27 頁的內容；示範段改為 D1～D6（MVP+ 的輸入、規劃結果、Validation、不可行、代表性失敗候選、重新規劃紀錄），每段都在 D1 說明「模擬、合成資料、腳本化的 Planner，不是實際執行，也不是實驗結果」；檔首改為 MVP+ `85a5c5a` 與 D-78 | D-78；derivation 第 5、6 節；`DESIGN.md` 與簡報的數字 | 第 12.3 節對照表；第 12.5 節 [2]、[3] |
| V1-2 | `build_video.py` | `DEMO_AFTER = 18`、`range(1, 28)` 寫死；DEMO 是 5 張 B4 畫面 | 頁數與示範位置由 `final-slides.pptx` 讀出（python-pptx；示範插在標題含「介面：寬版的兩區版面」的那一頁之後，必須剛好一頁）；`order()` 檢查 `narration.md` 的段落與簡報頁數加 DEMO 完全相符；deck 步驟再以 COM 核對頁數；DEMO 換成 6 張新畫面與標籤 | 派工「頁數要從簡報實際頁數推出，不要寫死」 | 建置紀錄「deck: 27 slides; demo frames after slide 18」；第 12.5 節 [1] |
| V1-3 | `capture/capture_demo.py` | 對 B4 單欄版面的捲動與點擊；viewport 1120×630、縮放 1920/1120；沒有去除 PNG metadata | 改為 MVP+ Wide 版面：viewport 1280×720、縮放 1.5（正好 1920×1080）；可捲到 tab 列或某段文字；情境以篩選後點選（同 UI Guide 腳本的作法）；PNG 以 Pillow 重寫，只留像素；寫出擷取紀錄（viewport、縮放、commit、程式是否等於 `85a5c5a`，不記本機路徑）；Chrome profile 用絕對路徑（相對路徑時 Chrome 把啟動交給正在執行的 Chrome，exit 21） | derivation 第 2.1 節截圖規則；A-2 (e) | 擷取紀錄；第 12.5 節 [4] |
| V1-4 | `capture/feasible.json`、`infeasible.json`；`feasible-validation.json` | 三個 B4 情境檔 | 兩個新步驟檔產生 d1～d3、d4～d6；`feasible-validation.json` 刪除（步驟併入 `feasible.json`） | 同上 | 擷取紀錄 |
| V1-5 | `demo-frames/` | 5 張 B4 畫面（`d1-trip-planner.png` 等） | 刪除 5 張，新增 6 張：`d1-mission-input.png`、`d2-feasible-result.png`（同名覆寫）、`d3-validation.png`、`d4-infeasible-matrix.png`、`d5-failed-candidate.png`、`d6-replanning-log.png`；都由 `app/demo.py` 在程式等於 `85a5c5a` 時擷取，1920×1080 | D-78；derivation 第 2.1 節 | 第 12.4、12.5 節 |
| V1-6 | `final-video.srt` | B4 影片的字幕（10 分 20 秒） | 由 `build_video.py` 重新寫出：175 行，最後一行結束於 00:10:20,460 | D-78 | 第 12.5 節 [2] |
| V1-7 | `video/README.md` | 寫 D-77 (A) 的註明「不重拍、不修改」與 B4 版本的建置說明 | 改寫為現況：D-78 在 MVP+（`85a5c5a`）上重拍、2026-12-13、10 分 22 秒、約 99.4 MB、示範插在第 18 頁之後；新網址寫「待 acceptor 上傳後更新（V2）」，舊網址 `https://youtu.be/kAsRXyvdqr4` 標為 B4 版本；建置說明補上「重建影片要用與 `final-slides.pptx` 相同的 commit」（TI-HO-2）與擷取步驟 | D-78；TI-HO-2（第 11 節） | 該檔 |
| V1-8 | 本 worklog | 第 1～11 節 | 只新增第 12 節 | 派工 | 本節 |
| — | README、`DESIGN.md` §9.5、DIC3、資訊圖表、`live-demo-script.md` | 仍寫舊網址與 D-77 的註明（例如示範稿第 1、5、6 節說影片是 B4） | **V1 不改**，留到 V2（新網址上傳之後一併改寫）。`live-demo-script.md` 的影片句不在 derivation 第 6 節 (B) 列出的 V2 檔案中，V2 要不要改需要確認（見第 12.8 節） | D-78 的 V1／V2 分段 | — |
| — | 簡報與講稿 | PR #103 的版本 | 不改。旁白配合簡報即可，沒有遇到非改簡報不可的地方 | 派工 | `git diff --name-only 693e5e5 HEAD` |

### 12.3 旁白與新簡報的逐頁對照

簡報逐頁文字以 python-pptx 擷取（`py -3`，scratchpad 的 `slides_text.py`），對照 `final-slides-script.md`。

| 頁 | 段落 | 摘要 |
| --- | --- | --- |
| 1 | S1 | 第 12 組、Moto Touring Copilot：依個人 GPX 配速、天氣、日照、加油與路況規劃一日行程並說明依據 |
| 2 | S2 | 六個部分的大綱，實作中有示範畫面 |
| 3 | S3 | 騎士出發前的問題；導航是群體平均、資料分散；出發前決策輔助，不做事故預測 |
| 4 | S4 | TravelPlanner 0.6%；語言模型負責理解與說明，數字由確定性工具計算並獨立驗證 |
| 5 | S5 | RQ1（E1 Lite）、RQ2（E2）；不宣稱比 Google Maps 準 |
| 6 | S6 | FR1～FR7 是 Must，FR8 不做 |
| 7 | S7 | 範圍縮減：單一 Planner＋工具＋Validator、配速表＋安全餘裕、Valhalla；保留規劃與驗證分離與獨立 Oracle |
| 8 | S8 | 八個模組都有實作；⑧ 是 Trip Result 區兩分頁，Presentation Module 只呈現；PLANNER_ACQUIRE 放掉 |
| 9 | S9 | 唯一的 LLM Planner、七個確定性工具、不含 LLM 的 Validator |
| 10 | S10 | 追問、無 LLM 的路線解析、每 15 分鐘的候選、最多兩次重新規劃、不可行報告 |
| 11 | S11 | 規則 1～5；70% 是自訂的高降雨機率提醒、沒有驗證、不是警特報；規則 4 UNKNOWN 使計畫最多 CONDITIONAL |
| 12 | S12 | 八類資料、標示真實或模擬；GPX 不進版控、送 LLM 的內容不含座標；live 路線請求會離開電腦 |
| 13 | S13 | GPX 六步；只以合成 GPX 驗收 |
| 14 | S14 | 配速表兩個數字；ETA_safe 是保守估計，不是 P90、不是任何百分位數 |
| 15 | S15 | KB-v1 10 筆、8 公路 11 地標；fail closed；不宣稱知識庫足夠 |
| 16 | S16 | Algorithm 1：LLM 只在理解、重新規劃與說明；路線解析、ETA、驗證是確定性的 |
| 17 | S17 | 十一個套件；MVP+ 17538 passed 不是全新環境；B4 全新環境 17382 passed；合成資料 |
| 18 | S18 | 寬版兩區版面；圖只呈現 Validator 的結果；接下來看示範入口 |
| 示範 | D1 | 示範入口標「模擬」、合成資料、腳本化 Planner、不是實際執行也不是實驗結果；載入可行情境並規劃 |
| 示範 | D2 | FEASIBLE；Departure Clock 44 個候選全部可行，最晚 16:45；典型與保守抵達 16:51，餘裕 8 分 |
| 示範 | D3 | Validation 分頁：推薦候選規則 1～5 都 PASS；Validation Matrix 規則 1～4 沒有 FAIL；圖只畫 Validator 的結果 |
| 示範 | D4 | 出發油量 21% 的情境：44 個出發時間都不可行，規則 2 整排 FAIL |
| 示範 | D5 | 代表性失敗候選 16:30，標明不是有效的建議；2.3 公升低於 2.4 公升；路況 UNKNOWN；替代方案未經驗證、不自動執行 |
| 示範 | D6 | 重新規劃紀錄：只調整休息，兩次後仍不可行就停止並輸出不可行報告 |
| 19 | S19 | E1 Lite 設計：16 趟留一趟、M1 vs B0、H1 |
| 20 | S20 | 8.31% vs 17.75%；山路 9.97% vs 14.56%，supported；開發的數字、B0 不是 Google Maps、C1 都超過 20% |
| 21 | S21 | E2 三組 A1／A2／A3、獨立 Oracle、H2 |
| 22 | S22 | 13 題中 8 題可行；A1 0/8、A2 與 A3 8/8；不可行拒答 3/5、5/5、5/5；不支持 H2；不作顯著性宣稱 |
| 23 | S23 | 在 B4 上以產品實際規劃五次，都是 CONDITIONAL；不是 E1 Lite 或 E2 的結果 |
| 24 | S24 | 限制：一位騎士、小樣本、沒有即時路況、詞彙表；投影機上的可讀性尚未確認、手機寬度只做過 smoke test |
| 25 | S25 | 五項貢獻與 Future Work |
| 26 | S26 | 一人進行、AI 協作與治理流程；實驗前凍結；支出估計約 6.63 美元，不是帳單 |
| 27 | S27 | README 有執行步驟，示範入口不需要金鑰；謝謝 |

數字的來源：E1 Lite 的 8.31／17.75（`DESIGN.md` 第 1608～1609 行的表）、9.97／14.56、E2 的各比例、17538 與 17382（`DESIGN.md` 檔首第 6 行與 §9.7、§10）、6.63 美元（`DESIGN.md` 第 1816 行的 US$6.629282）都與簡報第 17、20、22、26 頁相同。示範段的值取自本次擷取的文字 dump（`build/capture/` 的 `feasible-result.txt`、`infeasible-validation.txt`：「候選 06:00–16:45・每 15 分鐘・共 44 個（可行 44 個）」「抵達終點時的剩餘油量 2.3 公升，低於安全保留油量 2.4 公升」、重新規劃紀錄的三輪），出發油量 21% 取自 `app/mtc_demo/cases.py` 第 158 行 `fuel=21.0`。

### 12.4 執行過的指令與結果

| # | 指令（repo 根目錄，PowerShell） | 結果 |
| --- | --- | --- |
| 1 | `git rev-parse --abbrev-ref HEAD`；`git log --oneline -1` | `video-reshoot`；`693e5e5` |
| 2 | `git diff --quiet 85a5c5a HEAD -- src app tests pyproject.toml .streamlit experiments` | exit 0 |
| 3 | `py -3 slides_text.py docs/final/final-slides.pptx`（scratchpad） | 27 頁的逐頁文字；示範位置的頁是第 18 頁「介面：寬版的兩區版面」 |
| 4 | `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m streamlit run app/demo.py --server.port 8501 --server.headless true`（背景） | `/_stcore/health` 回 `ok`；用完以 TaskStop 停止，之後 8501 沒有在 listen、沒有 streamlit 程序 |
| 5 | `py -3 docs/final/video/capture/capture_demo.py docs/final/video/build/capture docs/final/video/capture/feasible.json`，再對 `infeasible.json` 執行 | 前兩次失敗：相對的 Chrome profile 路徑使 Chrome 以 exit 21 結束、腳本卡在連線（已修正為絕對路徑並加上連線逾時）。修正後兩個都輸出 `done`。擷取紀錄：head `693e5e5a7e8e…`、`code_equals_85a5c5a_exit` 0、viewport 1280×720、縮放 1.5、埠 8501；6 張的頁面文字都含「模擬」 |
| 6 | 複製 6 張到 `demo-frames/`，`git rm` 舊的 5 張與 `feasible-validation.json` | — |
| 7 | `py -3 docs/final/video/build_video.py tts` | 33 段（S1～S18、D1～D6、S19～S27），旁白文字送到 Microsoft 線上朗讀服務（D-78 允許；旁白不含私有資料） |
| 8 | `py -3 docs/final/video/build_video.py deck`（背景，PowerPoint 匯出） | 「deck: 27 slides; demo frames after slide 18」；33 張投影片；`total 621.3s = 10.36 min; 175 subtitle lines`；`video status 3 (3 = done)` |
| 9 | PowerPoint 匯出 `build/final-video.pptx` 第 18、19、23、24、25 頁的縮圖（scratchpad） | 第 19 頁是 D1、第 25 頁回到簡報第 19 頁（E1 Lite 設計）；示範頁的藍色標籤在左上的空白區，沒有蓋住頁面內容 |

`all` 等於 `tts` 加上 `deck`；這次分兩次執行，中間先估計長度（旁白合計約 619 秒）再匯出。

### 12.5 Self-verification

核對腳本是 scratchpad 的 `verify_video.py`（在 repo 根目錄以 `py -3` 執行；OS 使用者名稱由環境變數讀取，不輸出）。結果：

| 項目 | 結果 |
| --- | --- |
| [6] MP4 長度與大小 | `docs/final/video/build/final-video.mp4`：`mvhd` 621.92 秒＝**10 分 21.9 秒**（≥ 10:00，**PASS**）；99,362,959 bytes（約 99.4 MB）；SHA-256 `BBF4ABF3FB19D2199AD7E5598FD94DEFF8BD7AD3A8E1C58A8E8BFDBD467F6729`。沒有 ffprobe；長度由 MP4 的 `mvhd` 讀出，與建置紀錄的 621.3 秒相符 |
| [1] 頁數與段落 | 簡報 27 頁；示範在第 18 頁之後；順序 33 段＝27＋6；`narration.md` 33 段；6 張畫面都存在。`order()` 與 deck 步驟的 assert 都通過（建置沒有中斷） |
| [2] 字幕與旁白一致 | 175 行；去掉空白與標點後，字幕全文與依播放順序串接的旁白全文完全相同（2663 字）；每一行開始 ≤ 結束；最後一行結束於 00:10:20,460 |
| [3] 用語掃描（`narration.md`、srt、畫面標籤、`video/README.md`） | P90、百分位、分位數：只有「不是 P90，也不是任何百分位數」與 S7「分位數模型改成配速表加安全餘裕」（Proposal → MVP 的縮減）。警特報：只有「不是氣象署的警特報」。Google Maps：只有「不宣稱個人配速比 Google Maps 準」「B0 也不是 Google Maps」。「只留在」：0 筆（S12 只說 live 路線請求會離開使用者的電腦）。折返、已驗證：0 筆。投影：只有「可讀性尚未確認」（沒有宣稱 AC-9 完成）。示範：D1 寫明「模擬」「合成」「不是實際執行，也不是實驗結果」，6 個畫面標籤都含「（模擬，合成資料）」。正式入口：旁白沒有提到，畫面沒有；`video/README.md` 只寫「不開正式入口」 |
| [4] PNG chunk | 6 張都是 1920×1080，chunk 只有 IHDR、IDAT、IEND；tEXt、iTXt、zTXt、eXIf 0 |
| [5] 本機路徑與使用者名稱 | `narration.md`、srt、`README.md`、`build_video.py`、`capture_demo.py`、兩個步驟檔：沒有命中（`capture_demo.py` 只有 Chrome 的安裝路徑 `C:\Program Files\...`，不含使用者）。MP4 位元組：使用者名稱、home 路徑（UTF-8 與 UTF-16）、`X:\Users\`、`\AppData\` 都沒有命中；`©nam`、`©ART`、`©too`、`©cmt` 0 |
| 畫面只有示範入口 | 6 張都由 `app/demo.py` 擷取（擷取紀錄的 entry 欄與頁面上的「示範模式」說明框、「模擬」標籤）；本次沒有執行、開啟或擷取 `app/main.py` |
| 範圍 | `git diff --name-status 693e5e5 HEAD`（第 12.6 節的 commit 之後）只有 `docs/final/video/` 的 18 個路徑（README、`build_video.py`、`capture/` 4 個（含刪除的 `feasible-validation.json`）、`demo-frames/` 10 個（新增 5、修改 1、刪除 4）、srt、`narration.md`）與本 worklog |
| 程式不變 | `git diff --quiet 693e5e5 -- src app tests pyproject.toml .streamlit experiments` exit 0；對 `85a5c5a` 同樣 exit 0 |
| 不進 git | `git check-ignore` 確認 `docs/final/video/build/final-video.mp4` 被 `docs/final/video/.gitignore` 的 `build/` 排除；stage 的路徑沒有 `.env`、GPX／FIT、`data/`、`video/build/`、`devlog/sessions/`、`*.zip`、`.claude/launch.json` |
| pytest | NOT RUN（程式沒有改，依派工由 release gate 執行） |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行 `experiments/` 的腳本；沒有呼叫付費 API。唯一的網路傳送是 TTS（旁白文字）與 Chrome、Streamlit 在本機的連線。

### 12.6 Commits（分支 `video-reshoot`，本機，沒有 push）

| Commit | 內容 |
| --- | --- |
| `ec0da7c` | 影片來源：`narration.md`、`build_video.py`、`capture/`、`demo-frames/`、`final-video.srt`、`video/README.md` |
| 本 commit | 本 worklog 第 12 節（records-only） |

### 12.7 給 acceptor 審看 MP4 時要注意的項目

1. 檔案：`docs/final/video/build/final-video.mp4`（10 分 22 秒、約 99.4 MB；不進 git）。上傳 YouTube 時附上 `docs/final/video/final-video.srt`。
2. 第 19～24 張（約 6:00～7:39）是示範畫面：左上的藍色標籤都寫「（模擬，合成資料）」；畫面是 MVP+ 的寬版兩區介面。請確認標籤沒有蓋住重要內容，以及字在影片中是否看得清楚。
3. D4、D5 的情境行程描述寫的是「示範車站」，D1 是「示範出發點」；旁白在 D4 只說「換一個來回的情境」，沒有說是同一條路線。
4. AI 語音的讀法：英文縮寫（ETA safe、MAPE、CONDITIONAL、Validation and Replanning）與數字（16:30、2.3 公升）請聽一次是否自然。
5. 長度是 10 分 21.9 秒，比 10 分鐘多約 22 秒；若之後要刪減旁白，需注意不要低於 10 分鐘。
6. 上傳之後由 acceptor 決定舊影片（`https://youtu.be/kAsRXyvdqr4`，B4 版本）是否下架；新網址由 V2 寫入 README、`DESIGN.md` §9.5、DIC3、資訊圖表與 `video/README.md`。

### 12.8 未解事項與 routing

- **V1 範圍外、需要確認的一點**：`docs/final/live-demo-script.md` 第 1 節第 2 點、第 5 節「介面和影片裡的不一樣？」、第 6 節最後一段都寫影片是 B4 的介面。新影片上傳後這些句子會變成不正確。derivation 第 6 節 (B) 列出的 V2 檔案是 README、`DESIGN.md` §9.5、DIC3 與資訊圖表，沒有列 `live-demo-script.md`（它在第 2.1 節是「全文可改」的檔，但第 6 節 (B) 沒有提到）。V1 沒有修改它；V2 是否一併修改，由派工者判斷，必要時依第 9 節 route 至 DA。
- **TI-HO-2**：`video/README.md` 已補上建置說明；在 `ec0da7c` 之後，影片的原始檔與 MP4 對應同一份 MVP+ 簡報。
- **沒有停止的路徑**：旁白配合簡報即可，不需要修改簡報；沒有遇到第 2.1 節、第 6 節 (B) 以外的檔案。
- **NOT RUN**：pytest（release gate 執行）；R1（V1 的 independent audit，由派工者依 Bindings 第 3.7 節安排）。
- **Acceptor 待辦**：審看 MP4、上傳 YouTube（RB-2）、決定舊影片是否下架；push、PR、合併（RB-1）。

## 13. 派工者紀錄：V1 的 binding、R1 與 findings 的處理（2026-12-13）

**Binding**（Bindings 第 3.6 節；從 subagent transcript 讀出 agentType 與每則 assistant 訊息的 (model, effort)）：

| 角色 | Definition | 訊息數與 (model, effort) | 判定 |
| --- | --- | --- | --- |
| Executor（V1） | `gov-executor` | 166 則，全部 (`claude-opus-5-5`, `high`) | 符合 |
| Primary Reviewer（C2 R1） | `gov-primary-reviewer` | 97 則，全部 (`claude-opus-5-5`, `high`) | 符合 |

**Reviewer 的決定**：`agy --version` 仍是 1.5.28，與 `binding-verification.md` 最後通過 probe 的 1.5.24 不同，依 Bindings 第 3.3 節 agy 不合格，所以走 Claude path（`gov-primary-reviewer`），fresh context。這與第 9 節的處理相同。

**R1 審查包**：
- 派工者用 `video_pack.py` 對 S = `9a23a38`、基準 `2620bed` 產生原始輸出，MANIFEST 的 sha256 是 `5ec8f4e1…07c8`。另外用 PowerPoint 把建出的影片簡報第 18～25 頁匯出成 PNG。
- Reviewer 這次也不能用 Bash，git 的結果以審查包為準，這一點已寫在 audit record。
- Reviewer 列為 NOT VERIFIED 的兩項，派工者補核：
  - 審查包 12 個檔的 sha256 都和 MANIFEST 相同。
  - `git diff --quiet a433e78 85a5c5a -- docs/final/video` 的 exit 為 0，也就是 PR #103 之前影片的來源檔沒有變動。

**R1 結果**（`docs/governance/records/audit/20261213-mvp-handover-c2-r1.md`）：**CLOSURE**，三項 findings 都是 Low，都不 blocking。

| Finding | 內容 | 處理 |
| --- | --- | --- |
| F-1 | S22 沒有唸出 E2 的限定語：A1、A2 的時間由 LLM 寫出，有效計畫不表示實際可行 | **Targeted correction**：補回旁白後重建影片，再交 R2 |
| F-2 | D2、D3 拿掉了「規則 4 通過是因為示範用合成路況資料」的提醒 | 同 F-1 |
| F-3 | `live-demo-script.md` 的三句、`DESIGN.md` §9.5、`README.md` 的影片列與 DIC3 仍是舊影片的說法 | 列為 V2 的 checklist 項目。`live-demo-script.md` 在 derivation 第 2.1 節是「全文可改」，所以不需要 DA 裁決 |

- F-1、F-2 不 blocking。Reviewer 建議由 acceptor 審看時決定，但派工者選擇在交給 acceptor 之前就修正。
- 理由：這兩句是 H-3 的限定語，補回後更接近簡報與 `DESIGN.md` 的說法；修正只動旁白並重建影片，不改範圍；而且 acceptor 只需要審看一次最後版本的 MP4。
- acceptor 審看時仍可以要求改回。

## 14. Targeted correction：C2 R1 的 F-1、F-2（Executor；2026-12-13）

### 14.1 依據與起點

- 派工者的 targeted correction（第 13 節的處理），對象是 `docs/governance/records/audit/20261213-mvp-handover-c2-r1.md` 的 F-1、F-2（都是 Low、non-blocking）。F-3 是 V2 的事項，本節不處理。
- 範圍：只改 `narration.md`，接著重建 MP4 與 `final-video.srt`。示範畫面不重拍，`build_video.py` 沒有修改。
- 起點：分支 `video-reshoot`，HEAD `7327fc8`（以 `git rev-parse --abbrev-ref HEAD`、`git log --oneline -3` 確認）。
- 角色與 binding 同第 12.1 節：`gov-executor`，模型 `claude-opus-5-5`，effort 在本 context 內觀測不到（NOT VERIFIED）。沒有派 bounded assignment。

### 14.2 修改前後的旁白

| Finding | 段落 | 修改前（`7327fc8`） | 修改後 | 用字的依據 |
| --- | --- | --- | --- | --- |
| F-1 | S22 | 「……因為 A3 與 A2 相同，報告判定不支持 H2。題數少，我們不作統計顯著性的宣稱。」 | 「……因為 A3 與 A2 相同，報告判定不支持 H2。**A1、A2 的時間由 LLM 寫出，有效計畫不表示實際可行；**題數少，我們不作統計顯著性的宣稱。」 | 簡報第 22 頁「判讀的限定」：A1、A2 的時間由 LLM 寫出；有效計畫不表示實際可行（講稿第 22 節同義） |
| F-2 | D3 | 「……下面的矩陣是 44 個候選在規則一到四的結果，沒有 FAIL。圖只是把 Validator 的結果畫出來。」 | 「……下面的矩陣是 44 個候選在規則一到四的結果，沒有 FAIL。**規則四通過，是因為示範情境附了合成的路況資料，裡面沒有封閉或管制事件；真實日期沒有路況來源時，規則四是 UNKNOWN。**圖只是把 Validator 的結果畫出來。」 | 見下 |

F-2 的規則編號與說法的核對：
- `app/mtc_demo/cases.py` 第 130～134 行：情境「示範：可行的計畫（附上 Planner 的補充說明）」使用 `DemoTools(road_source=True)`；`backend.py` 第 134 行以 `fixtures.road_events_input(tools.road_source)` 提供路況事件輸入。其他情境預設 `road_source=False`（第 56 行）。
- 本次 V1 擷取的文字 dump（`build/capture/feasible-validation.txt`）中，規則 4 路況的理由是「事件來源中沒有這條路線在 2026-11-22 的封閉或管制事件。」；畫面 `d3-validation.png` 的規則 4 是 PASS；Trip Result 的來源證據表把 EV-ROAD 標為「示範用的合成資料」（模擬）。
- 不可行情境（`road_source` 預設 False）的規則 4 是 UNKNOWN「沒有可用的路況事件來源」，與 D5 的旁白一致。
- 所以補上的是規則四，放在講 Validation 畫面的 D3。

### 14.3 指令與結果

| # | 指令（repo 根目錄） | 結果 |
| --- | --- | --- |
| 1 | `py -3 docs/final/video/build_video.py tts` | 33 段；D3 156 字、S22 163 字（其他段落與 V1 相同） |
| 2 | `py -3 docs/final/video/build_video.py deck`（背景） | 「deck: 27 slides; demo frames after slide 18」；D3 的音檔 25.82 秒、S22 29.95 秒；`total 638.2s = 10.64 min; 180 subtitle lines`；`video status 3 (3 = done)` |
| 3 | scratchpad 的 `verify_video.py`（同第 12.5 節） | 見第 14.4 節 |

### 14.4 Self-verification

| 項目 | 結果 |
| --- | --- |
| MP4 長度與大小 | `mvhd` 638.80 秒＝**10 分 38.8 秒**（≥ 10:00，**PASS**）；102,567,440 bytes（約 102.6 MB）；SHA-256 `C40CE624C9EC05674E32CA489CFD3254C1D4BD7ED28E032A4F51ECED68FE4594` |
| 頁數與段落 | 簡報 27 頁；示範在第 18 頁之後；33 段＝27＋6；assert 都通過 |
| 字幕與旁白 | 180 行；正規化之後全文完全相同（2741 字）；每一行開始 ≤ 結束；最後一行結束於 00:10:37,350。新句的字幕：00:06:51,142 起「規則四通過，是因為示範情境附了合成的路況資料」；00:09:11,405 起「A1、A2 的時間由 LLM 寫出」「有效計畫不表示實際可行；題數少」 |
| 新句的用語掃描 | 對兩個新句逐一比對 P90、百分位、分位數、警特報、Google Maps、只留在、折返、已驗證、驗證過、AC-9、投影、`main.py`、正式入口、實驗結果：0 命中。F-2 的句子寫明路況資料是「合成的」，也寫明真實日期是 UNKNOWN |
| MP4 的本機路徑與使用者名稱 | 位元組中使用者名稱、home 路徑（UTF-8／UTF-16）、`X:\Users\`、`\AppData\` 都沒有命中；`©nam`、`©ART`、`©too`、`©cmt` 0 |
| 範圍 | commit 前 `git diff --name-only 7327fc8` 只有 `docs/final/video/final-video.srt`、`docs/final/video/narration.md`，加上本節的 worklog |
| 程式不變 | `git diff --quiet 7327fc8 -- src app tests pyproject.toml .streamlit experiments` exit 0 |
| PNG | `demo-frames/` 沒有修改；6 張仍然沒有文字或 EXIF chunk |
| pytest | NOT RUN（程式沒有改） |

### 14.5 Concern：`video/README.md` 的長度與大小已經過時

- `docs/final/video/README.md` 第 12 節寫的「10 分 22 秒、約 99.4 MB、字幕 175 行」是 V1 的值。重建後的實際值是 **10 分 39 秒（`mvhd` 638.80 秒）、約 102.6 MB（102,567,440 bytes）、字幕 180 行**。
- 本 correction 的範圍只有 `narration.md`、srt 與 worklog，所以 README 沒有修改。`video/README.md` 在 V2 的檔案範圍內（derivation 第 6 節 (B)），建議在 V2 寫入新網址時一併更新這三個數字；或者由派工者另外授權在這一輪修改。
- 第 12.7 節第 1、2、5 點的時間點與長度同樣是 V1 的值。新的值是：示範畫面約 6:00～7:51（D1 從 360.31 秒開始，D6 在 471.28 秒結束）；比 10 分鐘多約 39 秒。

### 14.6 Commit

| Commit | 內容 |
| --- | --- |
| 本 commit | `narration.md`（S22、D3）、`final-video.srt`、本 worklog 第 14 節 |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行或擷取 `app/main.py`；沒有呼叫付費 API。網路傳送只有 TTS（旁白文字）。

## 15. 派工者紀錄：C2 R2 與交給 acceptor 的項目（2026-12-13）

**Binding**：

| 對象 | 訊息數 | (model, effort) | 判定 |
| --- | --- | --- | --- |
| Executor（含 correction） | 193 則 | 全部 (`claude-opus-5-5`, `high`) | 符合 |
| Primary Reviewer（R1 與 R2，同一個 context） | 130 則 | 全部 (`claude-opus-5-5`, `high`) | 符合 |

**R2 審查包**：
- 以 `video_pack.py` 產生，S2 = `7c68a57`，基準 `2620bed`。MANIFEST 的 sha256 是 `cea42ee9…ce3f`。
- 派工者在派工時說新增行中 `win-user-path` 的 3 個命中「都在 worklog」。這不正確：兩個在 worklog（第 496、597 行），一個在 R1 紀錄的第 171 行。三個都是樣式字串 `X:\Users\`，不是實際路徑，Reviewer 也已指出。

**R2 結果**（`docs/governance/records/audit/20261213-mvp-handover-c2-r2.md`）：**CLOSURE**。

| Finding | 狀態 |
| --- | --- |
| F-1、F-2 | 已解決（`7c68a57`） |
| F-3 | 開著，列為 V2 的 checklist：`live-demo-script.md` 的三句、`DESIGN.md` §9.5、`README.md` 的影片列、DIC3 與資訊圖表 |
| F-4（新增，Low） | `docs/final/video/README.md` 第 13 行仍是 V1 的長度、大小與字幕行數。V2 一併改正，實際值是 638.80 秒、102,567,440 bytes、180 行。Reviewer 的條件：如果 V2 沒有發生，這一行仍要在 HG-1 之前改正並經審查，才能合併 |

**V1 的狀態**：
- V1 的影片原始檔已完成並經 R1、R2 審查。
- MP4 是 `docs/final/video/build/final-video.mp4`，sha256 `c40ce624…4594`，長度 10 分 38.8 秒，不進 git。
- 示範畫面約在 6:00～7:51。

**交給 acceptor 的項目**（RB-2）：
1. 審看 MP4。
2. 上傳 YouTube，並附上 `final-video.srt`。
3. 決定舊影片 `https://youtu.be/kAsRXyvdqr4` 是否下架。
4. 把新網址交給派工者，之後進行 V2（網址更新、F-3、F-4），再經 audit 與 release gate。

## 16. 派工者紀錄：acceptor 的上傳與 V2 的起點（2026-12-13）

- **上傳（RB-2，acceptor 親自進行）**：
  - acceptor 回覆「可以 我去上傳」，上傳後交回新網址 `https://youtu.be/HSCrkiSuj-M`。
  - 上傳前，派工者依新影片的換頁時間提供了 YouTube 的標題與說明（含章節時間），在對話中交給 acceptor，不進 repo。
- **核對**：派工者以 YouTube 的公開 oEmbed 端點查詢這個網址，回傳的標題是「Moto Touring Copilot 重機旅遊規劃顧問｜AIoT 期末專題 第 12 組_V2」，可以確認影片已公開。
  - 只核對到標題，影片內容是否就是 `c40ce624…4594` 那個 MP4，無法由派工者核對（NOT VERIFIED）。
- **舊影片**：`https://youtu.be/kAsRXyvdqr4` 是否下架，acceptor 尚未表示。repo 的交付文件改用新網址；舊網址只留在 `docs/final/video/README.md`，標成 B4 版本。
- **V2 的範圍**（derivation 第 6 節 (B) 與第 2.1 節）：
  - 新網址寫入 `README.md` 的影片列、`DESIGN.md` §9.5、DIC3（`project-analysis.md` 與重新產生的 docx、pdf、資訊圖表）、`docs/final/video/README.md`。
  - F-3：`docs/final/live-demo-script.md` 第 18、87、114 行。
  - F-4：影片 README 的長度、大小與字幕行數。
  - `docs/final/handover-evidence/scan-baseline-raw.txt` 是當時的掃描證據，不改。
  - `docs/handoff/` 的影片列由派工者更新。

## 17. 第二輪 V2：新影片的網址與現況寫進交付文件（D-78；Executor；2026-12-13）

### 17.1 依據、角色與起點

- **依據**：D-78（授權紀錄最後一列）的 V2；derivation 第 2.1 節（各檔可改的範圍）、第 4 節（A-3 (c)、A-5 (b)、A-6）、第 5 節（不得宣稱）、第 6 節 (B)（新網址需要更新的檔案）、第 9 節（routing）；C2 R1／R2 的 F-3、F-4（`20261213-mvp-handover-c2-r1.md`、`-c2-r2.md`）；本 worklog 第 14～16 節的影片事實。
- **新影片的事實**（核對來源）：
  - 網址 `https://youtu.be/HSCrkiSuj-M`，acceptor 親自上傳（第 16 節）。影片內容是否就是建出的 MP4，派工者無法核對（NOT VERIFIED），所以交付文件只寫「已上傳 YouTube」與網址。
  - 2026-12-13 在 MVP+（`85a5c5a`）上重拍；`mvhd` 638.80 秒（10 分 38.8 秒，寫成 10 分 39 秒）、102,567,440 bytes（約 102.6 MB）、建置紀錄的旁白合計 638.2 秒（第 14.3、14.4 節）；1080p、30 fps（`build_video.py` 第 177 行 `CreateVideo(MP4, True, 5, 1080, 30, 90)`）。
  - 字幕 180 行：本次以 `final-video.srt` 中 `-->` 的行數自行核對為 180，最後一行 `00:10:33,862 --> 00:10:37,350`；`git diff --quiet 7c68a57 HEAD -- docs/final/video` exit 0（R2 審過的影片來源之後沒有變動）。
  - 27 頁簡報＋6 張示範畫面，示範在第 18 頁之後（第 14.4 節；`capture/feasible.json`、`infeasible.json` 的情境是「示範：可行的計畫（附上 Planner 的補充說明）」與「示範：重新規劃兩次之後仍然不可行」）。
  - 舊影片 `https://youtu.be/kAsRXyvdqr4` 是否下架，acceptor 尚未表示；交付文件沒有寫「已下架」。
- **角色**：`executor`，以 `gov-executor` subagent 執行（fresh dispatch）。
- **Binding**（Bindings 第 3.6 節）：本 context 的系統資訊寫的模型是 `claude-opus-5-5`；effort 在本 context 內觀測不到（NOT VERIFIED）；agentId 本 context 看不到。由派工者依 transcript 記錄。
- **Bounded assignment**：沒有派 `gov-investigator` 或 `gov-bounded-worker`。
- **起點**：主 checkout，分支 `video-reshoot`，HEAD `3711529`（`git rev-parse --abbrev-ref HEAD`、`git rev-parse --short HEAD`）；工作樹只有三個不屬本工作的未追蹤檔。沒有切換分支、沒有開 worktree。

### 17.2 V2 checklist

| ID | 檔案 | 現況（`3711529`） | 修改 | 依據 | 證據 |
| --- | --- | --- | --- | --- | --- |
| V2-1 | `README.md` 第 95 行（文件表的期末影片列） | 連結 `kAsRXyvdqr4`、10 分 20 秒、D-77 (A) 的 B4 註明 | 連結改為新網址、10 分 39 秒；B4 的註明改為現況：2026-12-13 在 MVP+（`85a5c5a`）上重拍（D-78），27 頁簡報、第 18 頁之後 6 張示範畫面，示範畫面是 MVP+ 介面、示範入口（模擬，合成資料與腳本化的 Planner，不是實際執行）；前一版（B4）指向 `docs/final/video/README.md`。其他行沒有改 | derivation 第 2.1 節 README 列（期末影片列的說明）；第 6 節 (B)；A-3 (c) | 第 17.4 節 [2]、[3]、[7] |
| V2-2 | `DESIGN.md` §9.5 Final Video 列（第 1327 行） | 「2026-12-06 起」、10 分 20 秒、舊網址、B4 的註明、「影片不重拍、不重新上傳（D-77）」 | 改為現況（2026-12-13，程式基線 `85a5c5a`）：10 分 39 秒、新網址、D-78 重拍、簡報與上一列（Final PPT）相同的版本、示範入口的標示；前一版指向 `docs/final/video/README.md` | 第 2.1 節 DESIGN 列第 2 點（§9.5）；第 6 節 (B) | 同上；「與上一列相同的版本」：`git diff --quiet 2620bed -- docs/final/final-slides.pptx …` exit 0，`video/README.md` 寫明影片用 PR #103 的 pptx |
| V2-3 | `DESIGN.md` 其他講到影片、D-77、「不重拍」的地方 | 檔首現況區塊、§9.7 沒有講影片；第 1248 行（M5 時程）、第 1304 行（工時估計）是計畫表；第 2004 行是 DOC-4 的 Change Log（Proposal 影片連結）；§13 第 2014 行（W-MVP-HANDOVER 的列）沒有提到影片或 D-77；§9.5 首段（第 1317 行）沒有講影片 | **不修改**。理由：計畫表與既有的 Change Log 列不是現況句，Change Log 既有的列不得修改（第 2.1 節）；第 2.1 節第 5 點只允許「一列記本工作」，該列已存在（第 2014 行），它寫的「§9.5 … 改為 `85a5c5a` 的現況」對 V2 仍然成立，所以不再新增第三列 | 第 2.1 節 DESIGN 列「不得修改」欄 | `Grep 影片|Video|video|D-77|不重拍 DESIGN.md` |
| V2-4 | `docs/final/dic3/project-analysis.md` 第 26 行 | 舊網址、10 分 20 秒、「2026-12-06 在 B4 上製作，示範畫面是 B4 的介面」 | 新網址、10 分 39 秒、「2026-12-13 在 MVP+ 上重拍，示範畫面是 MVP+ 的介面，來自標示『模擬』、只用合成資料的示範入口」 | 第 2.1 節 DIC3 列；第 6 節 (B) | 第 17.4 節 [2]、DIC3 文字 diff |
| V2-5 | `docs/final/dic3/build_dic3.py` | docstring 沒有第二輪；第 382 行（第 15 區）「影片（YouTube，B4 畫面）完成」，沒有網址 | 第 382 行改為「PPT 27 頁、論文初稿、log 匯出完成；影片 https://youtu.be/HSCrkiSuj-M（MVP+ 重拍）已上傳；本機示範；投影 AC-9 尚未確認」；docstring 加一句第二輪（D-78）改了報告與第 15 區的影片句。其他行沒有改（實驗數字不動） | 同上 | `git diff 3711529 -- docs/final/dic3/build_dic3.py`（5 行：+3／−2） |
| V2-6 | DIC3 的產出：`project-analysis.docx`／`.pdf`、`infographic-a4.pptx`／`.pdf`／`.png` | 舊網址與 B4 的影片句 | 以 `py -3 docs/final/dic3/build_dic3.py` 重新產生；報告 **5 頁**（與之前相同） | 第 2.1 節 DIC3 列（二進位只能由腳本產生） | 第 17.3 節；第 17.4 節 [2]、[6] |
| V2-7 | `docs/final/live-demo-script.md` 第 18、87、114 行（F-3） | 第 18 行「影片（2026-12-06，B4）… 是 B4 的介面畫面」；第 87 行「影片是 12/06 在 B4 上做的」；第 114 行舊網址「不當作 MVP+ 的備案」 | 第 18 行：期末影片（新網址，2026-12-13 在 MVP+ 上重拍）在同一位置插入 6 張示範畫面、同樣的兩個情境，影片與現場示範都是 MVP+ 的介面；第 87 行：期末影片 12/13 在 MVP+ 上重拍、介面和現場相同，12/06 的前一版是 B4 的舊版面，MVP+ 只改呈現層；第 114 行：影片的示範畫面也是 MVP+ 的介面，但現場的備案以上表的截圖（`docs/final/ui-guide/img/`）為準 | 第 2.1 節（全文可改）；A-5 (b)：備案指向 MVP+ 截圖，不指向 `video/demo-frames/`。影片是投影片中的靜態畫面，不能取代逐步的備案截圖，所以只提到影片也是 MVP+，備案仍是 UI Guide | 稿中的秒數與合計（第 1 節「2 分 30 秒」「7 分 30 秒」、第 3 節的表與「合計約 2 分 30 秒」）沒有改；`git diff 3711529 -- docs/final/live-demo-script.md` 只有這三行 |
| V2-8 | `docs/final/video/README.md`（F-4） | 第 13 行 V1 的 10 分 22 秒、621.92 秒、621.3 秒、99.4 MB、99,362,959 bytes、175 行；第 14 行「新的網址待 acceptor 上傳後更新」；第 16 行「在新網址上傳之後一併更新（V2）」 | 第 13 行改為 10 分 39 秒、638.80 秒、638.2 秒、約 102.6 MB（102,567,440 bytes）、180 行；第 14 行改為新網址「已由 acceptor 上傳」，舊網址標成「B4 版本（2026-12-06；…）」；第 16 行改為各文件已改為新網址（V2） | 第 6 節 (B)；R2 F-4 | 第 17.1 節的數字來源 |
| V2-9 | 本 worklog | 第 1～16 節 | 只新增第 17 節 | 派工 | 本節 |
| — | 簡報與講稿（`final-slides.pptx`、`build_final_slides.py`、`final-slides-script.md`）、`docs/final/paper/`、`docs/final/ui-guide/`、`docs/final/video/` 的其他檔、`docs/handoff/` | — | **不修改**。簡報沒有影片網址；沒有遇到非改不可的地方 | 派工 | 第 17.4 節 [5] |
| — | `docs/final/handover-evidence/scan-baseline-raw.txt` 第 60、115、139、150 行 | 第一輪的掃描輸出，含舊網址與 10 分 20 秒 | **不修改**：當時的證據 | 派工 | — |

### 17.3 執行的指令與結果（repo 根目錄，PowerShell）

| # | 指令 | 結果 |
| --- | --- | --- |
| 1 | `git rev-parse --abbrev-ref HEAD`；`git rev-parse --short HEAD`；`git status --short` | `video-reshoot`；`3711529`；只有三個未追蹤檔 |
| 2 | `py -3 -c "import docx, pptx, win32com.client"`；`.venv\Scripts\python.exe -c "import docx"` | `py -3` 有 python-docx 1.2.0、python-pptx 1.0.2、pywin32；專案 `.venv` 沒有 python-docx（exit 1），所以 `build_dic3.py` 用 `py -3`（同第 6.1 節 HC-11） |
| 3 | `Get-FileHash` 修改前的 DIC3 產出（前 16 碼） | docx `CF6C6A8A39D42684`、報告 pdf `870731F7E30B95FA`、pptx `F3843CF57D0AB854`、資訊圖表 pdf `6F3126436A271FDB`、png `41534A3FAF0C7992` |
| 4 | `py -3 docs/final/dic3/build_dic3.py` | `report pages: 5`、`infographic written`，exit 0 |
| 5 | 修改後的 SHA-256 | `project-analysis.docx` `60C36A556EC20277E4B8E608E62466B2EF817EEEBA058E6AA1F99593805D2223`；`project-analysis.pdf` `73EE8EF9950450B1F76082C1E3CD93DDF53A3F72B8CD10FDFF62FAF7BF71DFFD`；`infographic-a4.pptx` `047E34659CBCA20BCA2B6A874CF47BBA19055E5D1E79F4E8BBC39F0F20F980CB`；`infographic-a4.pdf` `734A3F53C60CDFFA29891F597E359B659FC5B418C249C61048EB03A7E6FD4094`；`infographic-a4.png` `3E9A2D116C47A970B828FB651A034BF68A1A7008D65C1F0647A4EEC49A0C9575`。python-docx／python-pptx 的輸出不是逐位元可重現的，雜湊只對應這次 commit 的檔 |
| 6 | 開啟 `infographic-a4.png` 目視 | 第 15 區五點都在框內，新的影片句（含網址）換成三行，沒有溢出或重疊；其他區與修改前相同 |
| 7 | scratchpad 的 `diff_dic3_text.py 3711529`（`py -3`；擷取 docx 段落與 pptx 文字框，和 `3711529` 比較） | docx 65 → 65 段，只有第 26 行那一段不同；pptx 90 → 90 個文字框，只有第 15 區的文字框不同（第 5 點）。實驗數字的文字沒有差異（A-4） |
| 8 | scratchpad 的 `verify_v2.py`（`py -3`） | 第 17.4 節 |
| 9 | `py -3 docs/final/handover-evidence/check_office_meta.py`（docx、pptx）；`check_pdf_png_meta.py`（兩個 pdf、png） | 見第 17.4 節 [6] |

### 17.4 Self-verification

| # | 項目 | 結果 |
| --- | --- | --- |
| [1] | 舊網址 `kAsRXyvdqr4`、「10 分 20 秒」「10 分 22 秒」、D-77、「不重拍」在 `DESIGN.md`、`README.md`、`docs/final/`（不含 `devlog/sessions/`、`video/build/`）的剩餘位置 | 6 處，逐一說明：<br>• `handover-evidence/scan-baseline-raw.txt:60、115、139、150`：第一輪的掃描證據，派工指定不改。<br>• `video/README.md:9`「D-78（推翻 D-77 的 (A)…）」：版本依據的說明，D-77 是被推翻的決定，保留是為了說明沿革。<br>• `video/README.md:14` 舊網址：標成 B4 版本（2026-12-06），派工與第 16 節指定舊網址只留在這裡。<br>其他交付文件 0 處 |
| [2] | 新網址的出現位置 | `README.md:95`；`DESIGN.md:1327`（§9.5）；`project-analysis.md:26`；`video/README.md:14`；`live-demo-script.md:18、114`。`project-analysis.docx` 的段落文字：有；`project-analysis.pdf`（PyMuPDF 擷取，去掉空白）：有，5 頁，沒有舊網址；`infographic-a4.pdf`：有，沒有舊網址；`infographic-a4.pptx` 的文字框：有，沒有舊網址，也沒有「B4 畫面」 |
| [3] | HG-7：fenced code block 在 `2620bed` 與工作樹 | `README.md` 12 對 12、`DESIGN.md` 15 對 15，逐字相同 |
| [4] | `git diff --name-only 3711529`（commit 前，不含本 worklog） | 11 個檔：`DESIGN.md`、`README.md`、`docs/final/dic3/` 的 7 個檔、`docs/final/live-demo-script.md`、`docs/final/video/README.md`。都在派工允許的範圍內；加上本 worklog 共 12 個 |
| [5] | 程式與不改的交付物 | `git diff --quiet 3711529 -- src app tests pyproject.toml .streamlit experiments` exit 0；`git diff --quiet 2620bed -- docs/final/final-slides.pptx docs/final/build_final_slides.py docs/final/final-slides-script.md docs/final/paper docs/final/ui-guide` exit 0 |
| [6] | 新增文字與 metadata 中的金鑰、本機路徑、使用者名稱 | 新增的 12 行（`git diff -U0 3711529` 的文字檔）：金鑰樣式 0、Windows 路徑 0、e-mail 0、OS 使用者名稱 0、home 路徑 0（名稱由環境變數讀取，不輸出）。`docProps`：docx 與 pptx 的 `core.xml` creator、lastModifiedBy 都是空字串，`app.xml`、縮圖沒有命中；`check_office_meta.py` 兩檔「none」。兩個 PDF 的 Info 與 XMP 只有標題與 Office 的 Producer／CreatorTool，沒有作者、路徑或 e-mail；PNG 的 chunk 是 IHDR、gAMA、pHYs、sRGB、IDAT、IEND（沒有文字或 EXIF）。掃描出的 `a:\K`、`v:\k`（資訊圖表 PDF）與 `Y:\P`（PNG）是壓縮資料中的隨機位元組，與第 6.5 節第一輪記錄的三筆相同，不是路徑 |
| [7] | 新增句子的用語掃描（同一批 12 行） | P90／百分位／分位數 0；警特報 0；Google Maps 0；只留在 0；折返 0；已驗證／驗證過 0；`main.py`／正式入口 0；定稿 0。AC-9／投影 2 行、P15／演練 1 行、demo site 1 行，都是修改行中原有的文字：「投影 AC-9 尚未確認」「仍待完成或確認的：…報告用筆電的演練」「公開的 demo site 沒有架設」，沒有宣稱完成。人工閱讀：示範入口每一處都標「模擬」與合成資料（README、DESIGN 另寫腳本化的 Planner 與「不是實際執行」）；沒有寫舊影片「已下架」；沒有寫影片內容與 MP4 相同 |
| [8] | 私有檔與不進 git 的檔 | `git ls-files -- data .env *.gpx *.fit *.zip .claude/launch.json docs/final/devlog/sessions docs/final/video/build`：0 個 |
| [9] | 示範稿的時間 | 第 1 節、第 3 節的秒數與合計沒有改（diff 只有第 18、87、114 行） |
| — | pytest | NOT RUN（程式沒有改；release gate 由派工者執行） |

沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行 `experiments/` 的腳本或 `app/main.py`；沒有呼叫付費 API；沒有網路傳送（`build_dic3.py` 只用本機的 Word 與 PowerPoint）。

### 17.5 未解事項

- **TI-HO-1（第 9 節）**：記錄為「下次修改 DIC3 時一併補上」資訊圖表第 1 區與 `project-analysis.md` PI 的「模擬」。本次修改了 DIC3，但派工只列影片的句子，所以**沒有做**；要不要在這一輪補上由派工者決定（屬第 2.1 節 DIC3 的範圍，A-3 (c)）。本次新增的影片句已寫「模擬」。
- **舊影片**：是否下架由 acceptor 決定；`video/README.md` 的舊網址標成 B4 版本。
- **NOT VERIFIED**：YouTube 上的影片內容是否就是 `c40ce624…4594` 的 MP4（第 16 節）。
- **NOT RUN**：pytest（release gate）；V2 的 independent audit（HG-1 之前，由派工者依 Bindings 第 3.7 節安排）。
- **Acceptor 待辦**（不變）：AC-9 投影、P15 演練、論文作者欄與 Overleaf 重新編譯、devlog 重新匯出、push／PR／合併（RB-1）、繳交（RB-2）。
- **Routing**：沒有。沒有遇到第 2.1 節、第 6 節 (B) 以外的檔案，也不需要改簡報。

### 17.6 Commit

| Commit | 內容 |
| --- | --- |
| 本 commit | `README.md`、`DESIGN.md`、`docs/final/dic3/` 的 7 個檔、`docs/final/live-demo-script.md`、`docs/final/video/README.md`、本 worklog 第 17 節（分支 `video-reshoot`，本機，沒有 push） |

上表的「本 commit」是 `7201102`。

### 17.7 TI-HO-1：DIC3 示範入口的「模擬」標示（派工者的決定；2026-12-13）

- **依據**：派工者在 V2 進行中決定 TI-HO-1 在這一輪一併處理：第 9 節寫「下次修改 DIC3 時一併補上」，V2 修改了 DIC3；範圍在 derivation 第 2.1 節 DIC3 列內（A-3 (c)），兩處與 V2 一起審查。第 17.5 節第一點的「沒有做」由本小節取代。
- **對象**：`20261213-mvp-handover-c1-r1.md` 的 F-1（第 242～248 行）：資訊圖表第 1 區的「入口」與 `project-analysis.md` 的 PI 只寫合成資料，沒有「模擬」與「腳本化的 Planner」。
- **起點**：HEAD `7201102`。用字沿用 README 與 `DESIGN.md` §9.5 的寫法「（模擬，合成資料與腳本化的 Planner）」。

| 位置 | 修改前 | 修改後 |
| --- | --- | --- |
| `build_dic3.py` 第 1 區（`L("入口", …)`） | 「正式入口（需設定與金鑰）；示範入口（合成資料）」 | 「正式入口（需設定與金鑰）；示範入口（模擬，合成資料與腳本化的 Planner）」 |
| `project-analysis.md` PI（第 51 行） | 「…Streamlit 介面分正式入口與示範入口，兩者共用寬版的兩區頁面（左側 Mission Input、右側 Trip Result）。」 | 「…Streamlit 介面分正式入口與示範入口（模擬，合成資料與腳本化的 Planner），兩者共用寬版的兩區頁面（左側 Mission Input、右側 Trip Result）。」 |
| `build_dic3.py` docstring | 第二輪只寫影片句 | 加上「zone 1 的示範入口標示為模擬（TI-HO-1）」 |

**指令與結果**：

| # | 指令 | 結果 |
| --- | --- | --- |
| 1 | `py -3 docs/final/dic3/build_dic3.py` | `report pages: 5`、`infographic written`，exit 0。報告仍是 **5 頁** |
| 2 | SHA-256 | `project-analysis.docx` `2B7FEE8CE9E1D0DEA3E45B97D93699DA8A52699BC876DD8F5A2212F1D5D2B304`；`project-analysis.pdf` `9A49C19FDBC8BD422585014E78EE6E4A154BEA7A4D3FA4B8002DA284E558A534`；`infographic-a4.pptx` `B360F23316F51F465AB3C7E7A792C0A3EBD4E9D28F0E62C3322F68D47FE787C6`；`infographic-a4.pdf` `694337FB1F39EE713A5EAE768407B4E0D80C367D46F7DDBF30FBF6BA1173A2B0`；`infographic-a4.png` `E72C532BDD74E9254CD21B8BF806D2FAB5497081D3BE043A6B6C3A64AF380258`（取代第 17.3 節 #5 的雜湊） |
| 3 | 開啟 `infographic-a4.png` 目視 | 第 1 區的「入口」換成兩行，四項都在框內，沒有溢出或重疊；第 15 區與第 17.3 節 #6 相同 |
| 4 | scratchpad 的 `diff_dic3_text.py 7201102` | docx 65 → 65 段，只有 PI 一段不同；pptx 90 → 90 個文字框，只有第 1 區的文字框不同 |
| 5 | `diff_dic3_text.py 3711529` | docx 只有第 26 行（影片句）與 PI 兩段不同；pptx 只有第 1 區與第 15 區兩個文字框不同。實驗數字沒有差異（A-4） |
| 6 | `check_office_meta.py`（docx、pptx）；`check_pdf_png_meta.py`（兩個 pdf、png） | docx、pptx 的 creator、lastModifiedBy 是空字串，hits none；兩個 PDF 的 Info／XMP 只有標題與 Office 的 Producer／CreatorTool；PNG 的 chunk 是 IHDR、gAMA、pHYs、sRGB、IDAT、IEND，hits none。資訊圖表 PDF 的 `a:\K` 一筆是壓縮資料的隨機位元組（同第 17.4 節 [6]），不是路徑 |
| 7 | `verify_v2.py` | 新網址仍在 README、DESIGN §9.5、`project-analysis.md`、docx、兩個 PDF（報告 5 頁）、pptx、影片 README、示範稿；HG-7 的 fenced block 12／15 逐字相同；`git diff --quiet 3711529 -- src app tests pyproject.toml .streamlit experiments` exit 0；簡報、論文、ui-guide 對 `2620bed` 沒有差異；追蹤中的私有檔 0 |
| 8 | `git diff --name-only 7201102`（commit 前） | 只有 `docs/final/dic3/` 的 7 個檔（加上本 worklog） |
| 9 | `git diff -U0 7201102` 對 `project-analysis.md`、`build_dic3.py` 的新增行（4 行）的掃描 | P90／百分位／分位數、警特報、Google Maps、只留在、折返、已驗證、本機路徑、金鑰樣式、e-mail、OS 使用者名稱：0。新增的字只有「模擬，合成資料與腳本化的 Planner」與 docstring 的英文句 |

**範圍**：只動 derivation 第 2.1 節 DIC3 列的檔案與本 worklog；pytest NOT RUN（程式沒有改）。

| Commit | 內容 |
| --- | --- |
| 本 commit | `docs/final/dic3/` 的 7 個檔（TI-HO-1）、本 worklog 第 17.7 節（分支 `video-reshoot`，本機，沒有 push；不 amend `7201102`） |

## 18. 派工者紀錄：V2 的 binding、C3 R1 與 handoff（2026-12-13）

**Binding**：

| 對象 | Definition | 訊息數與 (model, effort) | 判定 |
| --- | --- | --- | --- |
| Executor（V2 與 TI-HO-1，fresh dispatch） | `gov-executor` | 100 則，全部 (`claude-opus-5-5`, `high`) | 符合 |
| Primary Reviewer（C3 R1，fresh context） | `gov-primary-reviewer` | 90 則，全部 (`claude-opus-5-5`, `high`) | 符合 |

- Reviewer 的決定與第 13 節相同：agy 1.5.28 不合格，所以走 Claude path。
- **TI-HO-1**：第 9 節寫的是「下次修改 DIC3 時一併補上」。V2 修改了 DIC3，所以派工者指示 Executor 在本輪處理，結果在 `c7578ae`（第 17.7 節）。
- **C3 R1 審查包**：以 `v2_pack.py` 產生，S = `c7578ae`，基準 `3711529`、`2620bed`、`85a5c5a`，MANIFEST 的 sha256 是 `e76efb6d…d3ef`。DIC3 的文字擷取由派工者用自己的程式做，不用 Executor 的腳本。

**C3 R1 結果**（`docs/governance/records/audit/20261213-mvp-handover-c3-r1.md`）：**CLOSURE**。C2 的 F-3、F-4 與 TI-HO-1 都已解決，只有一項新的 finding。

| Finding | 內容 | 處理 |
| --- | --- | --- |
| C3 F-1（Low，不 blocking） | DIC3 `project-analysis.md` 第 26 行的影片句，示範入口只寫「模擬、合成資料」，少了「腳本化的 Planner」；同一份報告的 PI 句與 README、`DESIGN.md` 是三項齊全的寫法 | 記為 tracked item **TI-HO-3**，下次修改 DIC3 時統一。這句沒有寫錯，只是少一項；若在本輪補上，就要再重新產生 DIC3、再審一輪 |

- Reviewer 列為 NOT VERIFIED 的項目：
  - 審查包的雜湊值：派工者產生時已計算並寫在 MANIFEST。
  - YouTube 上的影片是否就是建出的 MP4：派工者也無法核對，第 16 節已寫明。交付文件沒有宣稱兩者相同。

**Handoff**：`docs/handoff/HANDOFF-2026-12-06.md` 的分支列與影片列，改成重拍後的現況：新網址、10 分 39 秒、舊版是否下架由 acceptor 決定。

## 19. 第二輪的 release gate（派工者執行；2026-12-13）

S 與 M 的定義：
- **S** = `c7578ae`：C3 R1 以 CLOSURE 結束時審查的 commit。
- **M** = `957faee`：合併候選，等於 S 加上只改 records 與 handoff 的 commit。之後若再加入只改 records 的 commit（例如本節），不影響下表的結論，HG-6 仍以 `git diff --name-only S <新的 M>` 核對。

各項檢查都在本機 checkout、HEAD = M 上執行，追蹤中的檔案在執行前後都沒有修改。

| # | 結果 | 證據 |
| --- | --- | --- |
| HG-1 | **PASS** | 本輪的三次審查都是 CLOSURE，沒有 blocking finding：C2 R1（`-c2-r1.md`）、C2 R2（`-c2-r2.md`）、C3 R1（`-c3-r1.md`）。C3 R1 的 F-1 記為 TI-HO-3（第 18 節） |
| HG-2 | **PASS** | `.venv/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider` 的結果是 **17538 passed**（594.70 秒），exit 0。`moto_copilot.contracts` 的 4 項都 OK，exit 0 |
| HG-3 | **PASS** | `git diff --quiet 85a5c5a M -- src app tests pyproject.toml .streamlit experiments` 的 exit 為 0 |
| HG-4 | **PASS** | `git diff --name-only 85a5c5a M` 的路徑都在第 2.1 節加上第 6 節 (B) 的清單內。本輪新增的路徑：`docs/final/video/` 的 `README.md`、`build_video.py`、`capture/` 的 4 個檔、`demo-frames/` 的 10 個檔名（新增 6、刪除 4）、`final-video.srt`、`narration.md`；DIC3 的 7 個檔；`README.md`、`DESIGN.md`、`live-demo-script.md`；以及 records 與 handoff |
| HG-5 | **PASS** | `git ls-files` 列出規定的私有檔、不進 git 的資料夾、`*.zip` 與 `.claude/launch.json`，結果是 0 個檔。push 前掃描（`origin/main..M` 的新增行）：0 個命中；追蹤中的禁止檔案 0 個。MP4 與二進位交付物的掃描見第 13、15、18 節的審查包 |
| HG-6 | **PASS** | `git diff --name-only S M` 只有 `docs/governance/records/audit/20261213-mvp-handover-c3-r1.md`、本 worklog 與 `docs/handoff/HANDOFF-2026-12-06.md` |
| HG-7 | **PASS** | README（12 個）與 `DESIGN.md`（15 個）的 fenced code block 在 `2620bed` 與 S 上逐字相同（C3 審查包的 07） |
| HG-8 | **待 acceptor** | 以 merge commit 合併；push、PR 與合併由 acceptor 決定（RB-1） |
| HG-9 | **待 acceptor** | 在 acceptor 繳交之前合併（上限 12/24，期限 12/26） |

另外：`git log --format=%B 2620bed..M` 中沒有 Co-Authored-By 或 Generated with 等標記。

**仍屬於 acceptor 的事項**：

| 事項 | 現況 |
| --- | --- |
| 舊影片 `kAsRXyvdqr4` 是否下架 | 尚未表示 |
| YouTube 上的影片是否就是建出的 MP4、YouTube 顯示的長度 | NOT VERIFIED，只有 acceptor 能核對 |
| AC-9 的實際投影、P15 演練、論文在 Overleaf 重新編譯與作者欄、devlog 重新匯出、上傳與繳交 | 與第 10 節相同，未變 |
| Tracked items | TI-HO-1 已在本輪解決（`c7578ae`）；TI-HO-2 已處理（影片 README 的建置說明，`ec0da7c`）；TI-HO-3、T-1／F-6 不阻斷 |

## 20. Push、PR #104、合併（HG-8、HG-9）與合併 commit 上的 gate（派工者；2026-12-13）

**Push、PR 與合併**：
- acceptor 指示「push 並開 PR」（RB-1）。push 前，對 `origin/main..6ad961e` 的新增行重跑掃描，結果是 0 個命中，追蹤中的禁止檔案也是 0 個。
- 以 `git push -u origin video-reshoot` 推上遠端，遠端 tip 為 `6ad961e`。
- 開 PR #104「Re-shoot the final video on the MVP+ baseline (D-78) and point the deliverables at the new upload」，base `main`。
  - 讀回的 PR 說明沒有 Co-Authored-By 或 Generated with。
  - GitHub 回報 `MERGEABLE`／`CLEAN`；本 repo 沒有 CI 檢查。
- acceptor 指示「幫我合併」（D-79），派工者執行 `gh pr merge 104 --merge --match-head-commit 6ad961ebdf5b977ce4649b1a1763e895e728ad86`。
  - 2026-12-13T08:08:28Z 合併，merge commit 為 `c030391e54f669349d0b0672e480a6155032b08d`，父 commit 是 `2620bed` 與 `6ad961e`。`gh pr view 104` 讀回 `MERGED`。
  - 合併方式是 merge commit，沒有 squash 或 rebase（HG-8）；在繳交之前合併（HG-9）。
- 本機 `main` 已 fast-forward 到 `c030391`。遠端 branch `video-reshoot`、`mvp-handover`、`cr02-mvp-plus-impl` 與兩個 stash 都保留。

**合併 commit 上的 gate**（`c030391`）：
- 在本機 checkout、HEAD = `c030391` 上執行。
- 執行期間追蹤中的檔案只有一處修改：派工者在 `decision-20261127-acceptor-authorizations.md` 加入 D-79，這是 records，不是測試讀取的檔案。

| 檢查 | 結果 |
| --- | --- |
| merge commit 的 tree 與 PR head `6ad961e` 相同（`git diff --quiet 6ad961e c030391`） | 是，exit 0 |
| `git diff --quiet 85a5c5a c030391 -- src app tests pyproject.toml .streamlit experiments` | exit 0 |
| 追蹤中的私有檔與不進 git 的檔：`.env`、`*.gpx`、`*.fit`、`data/`、`*.zip`、`.claude/launch.json`、`docs/final/devlog/sessions/`、`docs/final/video/build/` | 0 |
| `.venv/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider` | **17538 passed**（589.76 秒），exit 0 |
| `moto_copilot.contracts`（`tests/fixtures/contract_v02/mock_dataset.json`） | `derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit 0 |

本節與 D-79 在本機分支 `record-pr104-merge`（從 `c030391` 開出），只 commit 在本機，沒有 push（RB-1）。

## 21. 給組員的資料夾，新版本（派工者；2026-12-13）

- acceptor 指示：「舊影片先不管，我們要給同事看的資料夾建立一份新的」。
  - 舊影片的下架暫不處理。
  - 新資料夾照 W-UI-GUIDE 第 9 節的做法建立：放在 repo 以外的本機資料夾，不進 git，和 2026-12-10 那份放在同一層。
- 內容：
  - `index.html` 與 `img/` 的 106 張圖，取自 `main` 的 `c030391` 上的 `docs/final/ui-guide/`，擷圖日期 2026-12-13，介面是 MVP+ `85a5c5a`；
  - 一份「請先讀我.txt」，寫開啟方式、合成資料的說明、依編號回饋的格式、新影片的網址與 GitHub 位置；
  - 另外壓成 zip，108 個檔案，4.0 MB。
- 讀我檔與 12/10 那份的差異：
  - 寫明 12/10 那份是 B4 的舊介面；
  - 加上新影片的網址；
  - 回饋一節改為「介面的版面與設計已經定案」，依 D-74 不再修改 Art Direction 或 Layout；
  - GitHub 連結改指向 `main` 的資料夾。
- 檢查：
  - 除了讀我檔，107 個檔案的 SHA-256 都與 repo 中的檔案相同；
  - `index.html` 的金鑰樣式、本機路徑、使用者名稱、email、座標與頁面連結都是 0 個命中；
  - 讀我檔有 1 個命中，是公開 repo 網址中的帳號名稱，和 12/10 那份相同；
  - PNG 沒有影像以外的文字或 metadata chunk；
  - zip 通過完整性檢查，內容與資料夾逐檔相同。
- 資料夾的本機路徑與私人頁面的連結不記在 repo 裡，因為本 repo 是公開的。
- 12/10 發布的私人頁面（W-UI-GUIDE 第 8 節）在建立資料夾時仍是 B4 的舊版；acceptor 接著指示「也更新私人頁面」，見第 22 節。

## 22. 私人頁面更新為 MVP+ 版（派工者；2026-12-13）

- acceptor 指示「也更新私人頁面」。同一個私人頁面（12/10 發布的那一個）以 replace 模式重新發布，版本標籤「MVP+ 85a5c5a, 2026-12-13」。
- 上傳的檔案：`main` 的 `c030391` 上的 `docs/final/ui-guide/index.html` 與 `img/` 的 106 張圖，共 107 個檔案，和第 21 節的資料夾內容相同。
  - B4 版的 64 張舊圖已從頁面移除。
  - 讀我檔、擷圖腳本、`.env` 與 `docs/final/ui-guide/` 以外的檔案都沒有上傳。
- 上傳前的檢查沿用第 21 節：金鑰樣式、本機路徑、email 與座標都是 0 個命中，PNG 沒有文字或 metadata chunk。`index.html` 已有正確的 `claude:search` 說明標籤，內容沒有改。
- 讀回確認：
  - 伺服器上有 107 個檔案；
  - `index.html` 與抽查的 3 張圖，SHA-256 都與 repo 中的檔案相同。
- 頁面的可見範圍仍是 owner，只有 acceptor 本人能開啟。分享給組員由 acceptor 在 claude.ai 上進行；若頁面已分享出去，要由 acceptor 在分享選單把分享的版本移到這個新版本。
- 頁面的連結不記在 repo 裡。

## 23. 示範入口與正式入口給 acceptor 手動檢視（派工者；2026-12-13）

- **示範入口**：
  - acceptor 指示啟動伺服器、自己手動看。派工者以 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` 在 `localhost:8501` 啟動。
  - 以第 1 個情境試跑一次：結果 FEASIBLE，主控台沒有錯誤。之後頁面重新整理回初始狀態，交給 acceptor。
- **正式入口**（D-80）：
  - acceptor 問示範入口是否「純 test」。派工者說明：示範入口跑的是實際程式，但資料是合成的，Planner 是腳本。並說明正式入口的條件：私有資料、每次「規劃」的 API 支出、Snapshot Mode、預報快照是 12/05 取得的。
  - acceptor 接著指示「開啟正式版本的」。
  - 啟動前只確認檔案存在，沒有讀內容：
    - repo 外的 `config-live4-b-20261205.json` 存在，SHA-256 `9a03557b…0479`，與 W-LIVE-4 的紀錄（`20261205-live4.md` 第 21 節）相同；
    - `.env` 存在；
    - 8772 埠沒有被占用。
  - 以 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py --server.port 8772 -- --config ../live2-data/config-live4-b-20261205.json` 啟動，程式等於 `85a5c5a`。伺服器只在 `127.0.0.1:8772` 監聽。
  - 啟動之後，派工者沒有讀取頁面內容、擷圖或伺服器 log。按「規劃」與其他操作都由 acceptor 進行，支出上限是設定檔的 US$0.80。
  - 這次是 acceptor 的檢視，不是實驗，結果不作為 evidence；派工者也沒有看到結果，所以不記錄結果。

## 24. Push、PR #105／#106、依序合併（HG-8、HG-9）與合併 commit 上的 gate（派工者；2026-12-13）

**Push、PR 與合併**：
- acceptor 兩次指示「push 並開 PR」（RB-1）。每次 push 前都對新增行重跑掃描：`origin/main..862a6e5` 與 `origin/demo-walkthrough..840c29e` 都是 0 個命中，追蹤中的禁止檔案也是 0 個。
- PR #105「Live demo walkthrough deck and script, and the records after the PR #104 merge」，head `demo-walkthrough`（`862a6e5`），base `main`。內含本 worklog 第 20～23 節、W-DEMO-WALKTHROUGH 與 D-79～D-82。
- PR #106「Short talk script for the 7:30 slide portion of the live presentation (stacked on #105)」，head `final-slides-short-script`（`840c29e`），base `main`。內含 W-SHORT-SCRIPT 與 D-83。
- 兩個 PR 讀回的說明都沒有 Co-Authored-By 或 Generated with；GitHub 都回報 `MERGEABLE`／`CLEAN`；本 repo 沒有 CI 檢查。
- acceptor 指示「依序合併兩個」（D-84）。
  - `gh pr merge 105 --merge --match-head-commit 862a6e5…`：2026-12-13T11:00:52Z 合併，merge commit `ae99f1d049189e3f66a4a7ed0f76a7258695b50c`。
  - 讀回 #106 仍是 `MERGEABLE`／`CLEAN` 後，`gh pr merge 106 --merge --match-head-commit 840c29e…`：2026-12-13T11:01:11Z 合併，merge commit `ea31c8d50b1f8c08a6096399b0b7abde23f7f124`，父 commit 是 `ae99f1d` 與 `840c29e`。
  - 合併方式是 merge commit，沒有 squash 或 rebase（HG-8）；在繳交之前合併（HG-9）。
- 本機 `main` 已 fast-forward 到 `ea31c8d`。遠端 branch `demo-walkthrough`、`final-slides-short-script` 都保留。

**合併 commit 上的 gate**（`ea31c8d`）：
- 在本機 checkout、HEAD = `ea31c8d`（分支 `record-pr105-106-merge`）上執行。
- 執行期間追蹤中的檔案只有 records 的修改（D-84、handoff 的分支列），不是測試讀取的檔案。

| 檢查 | 結果 |
| --- | --- |
| merge commit 的 tree 與 PR #106 head `840c29e` 相同（`git diff --quiet 840c29e ea31c8d`） | 是，exit 0 |
| `git diff --quiet 85a5c5a ea31c8d -- src app tests pyproject.toml .streamlit experiments` | exit 0 |
| 追蹤中的私有檔與不進 git 的檔：`.env`、`*.gpx`、`*.fit`、`data/`、`*.zip`、`.claude/launch.json`、`docs/final/devlog/sessions/`、`docs/final/video/build/` | 0 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` | **17538 passed**（1229.79 秒），exit 0 |
| `moto_copilot.contracts`（`tests/fixtures/contract_v02/mock_dataset.json`） | `derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit 0 |

本節的紀錄在本機分支 `record-pr105-106-merge`，沒有 push（RB-1）。

## 25. Push、PR #107 與合併（HG-8）（派工者；2026-12-14 補記）

- acceptor 指示「push 並開 PR」（RB-1）。push 前對 `origin/main..bfaa47f` 重跑掃描：3 個變更檔，0 個命中，追蹤中的禁止檔案 0 個。
- PR #107「Record the PR #105 and PR #106 merges and the gate on the merge commit」，head `record-pr105-106-merge`（`bfaa47f`），base `main`；說明讀回沒有 Co-Authored-By 或 Generated with；GitHub 回報 `MERGEABLE`／`CLEAN`；沒有 CI 檢查。
- acceptor 指示「Merge it」（D-85）。`gh pr merge 107 --merge --match-head-commit bfaa47f…`：2026-12-13T16:58:32Z 合併，merge commit `cb039f3e1ba7a0f9a9ca920b85d10b8807b6e745`。本機 `main` fast-forward 到 `cb039f3`；遠端 branch 保留。
- 合併 commit 上的檢查：tree 與 `bfaa47f` 相同（exit 0）；`git diff --quiet 85a5c5a cb039f3 -- src app tests pyproject.toml .streamlit experiments` exit 0；`moto_copilot.contracts` 四項 OK，exit 0。PR #107 只改紀錄，程式碼與 `ea31c8d` 相同，完整 pytest 沒有重跑（`ea31c8d` 上 17538 passed）。

## 26. W-SYSTEM-FLOW 的 push、PR #108 與合併（HG-8）（派工者；2026-12-14）

- 內容：期末簡報第 10 頁改為 System Flow（D-86；`docs/governance/records/worklog/20261214-system-flow.md`）。
- acceptor 指示「Push and open PR」（RB-1）。push 前對 `origin/main..9e7620e` 重跑掃描：7 個變更檔，0 個命中，追蹤中的禁止檔案 0 個。
- PR #108「Turn slide 10 into a System Flow with entries, Planner (LLM) and output」，head `final-slides-system-flow`（`9e7620e`），base `main`；說明讀回沒有 Co-Authored-By 或 Generated with（唯一含 claude 的是模型名稱 `claude-sonnet-5-5`）；GitHub 回報 `MERGEABLE`／`CLEAN`；沒有 CI 檢查。
- acceptor 指示「Merge it」（D-87）。`gh pr merge 108 --merge --match-head-commit 9e7620e…`：2026-12-14T01:31:07Z 合併，merge commit `9043325f13e34e667c3f9870eaeef3745c1d0043`。本機 `main` fast-forward 到 `9043325`；遠端 branch 保留。
- 合併 commit 上的檢查：tree 與 `9e7620e` 相同（exit 0）；`git diff --quiet 85a5c5a 9043325 -- src app tests pyproject.toml .streamlit experiments` exit 0；`moto_copilot.contracts` 四項 OK，exit 0。PR #108 只改投影片、講稿與紀錄，完整 pytest 沒有重跑。
