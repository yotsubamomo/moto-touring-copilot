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
