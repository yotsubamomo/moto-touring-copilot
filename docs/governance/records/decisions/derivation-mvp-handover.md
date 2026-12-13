# Derivation／decision record — W-MVP-HANDOVER：TI-MVP-HANDOVER（MVP+ 基線的交件資料同步）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-mvp-handover`（v1，2026-12-13） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | 無角色主 session（Bindings 第 3.5 節），依 D-76 派工；branch `mvp-handover`（從 `85a5c5a` 開出） |
| Outcome Contract | **Lightweight：acceptor 的直接指示 D-76**（`decision-20261127-acceptor-authorizations.md` 第 195 行，「Project Owner Decision — TI-MVP-HANDOVER」，2026-12-13，acceptor 親自指示）。另依 `derivation-mvp-plus-impl.md` 第 2.3、9 節的 TI-MVP-HANDOVER 列 |
| Work item | **W-MVP-HANDOVER**；worklog `docs/governance/records/worklog/20261213-mvp-handover.md`（Executor 建立，Contract reference 逐字引用 D-76）；audit record `docs/governance/records/audit/20261213-mvp-handover-c<cycle>-<r1\|r2\|alt>.md` |
| **結論** | **Lane：Lightweight**（第 1 節）。允許修改的範圍是第 2.1 節的清單，第 2.2 節列出禁止的範圍。Handover Checklist 寫在 worklog，不需要 acceptor 或 DA 確認就可以開始 Phase 3，除非觸發第 9 節的 routing（第 3 節）。Phase 3 的 acceptance 是 A-1～A-6 與 N-1～N-6（第 4 節）。Demo Video 建議 (A)：不重拍，在交付文件中註明（第 6 節，Q-1）。Independent audit 必要：acceptor 要求，而且涉及 H-3（第 7 節）。Release gate 是 HG-1～HG-9（第 8 節）。不改變 accepted 語義；在 boundary 內；沒有 escalation |

## 0. 依據的 Outcome Contract 條款

- **D-76**（逐字見授權紀錄）：
  - CR-02 MVP+ Wide 已完成 G-8 並結案，新的產品基線是 `85a5c5a`。
  - **Phase 1**：補 PR #102 的 Merge Record、G-8 與新基線的紀錄。遠端 branch 與兩個 stash 保留，未追蹤檔案不加入 git。
  - **Phase 2**：盤點 `DESIGN.md`、`README.md`、UI Guide、PPT、Demo Script、Demo Video 與其他課程要求的交付資料，找出它們和新基線的差異，建立 Handover Checklist。欄位是 Artifact／File、Current State、Required Change、Source of Truth、Acceptance Evidence。
  - **Phase 3**：交付物要與 `85a5c5a` 的產品實作、已驗證的實驗結果、現行 Spec 一致。要確認六個面向。PPT 與 Demo Script 要做敘事檢查。
  - **Scope**：
    - 不開發產品功能、Art Direction 或 Layout。
    - 不修改 Backend、Agent、Validation Logic、Data Model、`src/`、`app/`、`tests/` 或實驗結果。
    - 交件阻斷問題另提變更申請。
    - AC-9 的實際投影不得以模擬證據宣告完成。
  - 依 Bindings 完成獨立審查。最後提供 Handover Evidence 與 PR，由 acceptor 決定是否合併。
- **`derivation-mvp-plus-impl.md`**：
  - 第 2.3 節：在 MVP+ 基線上 NOT RUN 的事項，以及文件中現況敘述的處理。
  - 第 9 節 TI-MVP-HANDOVER 列的最低要求。
  - R1／R2 的 F-5 交給本工作處理（第 2.3 節）。
- **上位限制照舊**：
  - root `CLAUDE.md` 的私有資料、憑證、用語規則。
  - RB-1～RB-7。
  - G3 Frozen Baseline。
  - D-39 的 E1／E2 凍結檔。
  - 課程交付清單以 `docs/requirement/announcement-20261205-final-submission.txt`（六項）與 `docs/requirement/requirements_proposal.txt` 第六節 B（Final Handover Package）為準。

**七項 properties（治理 §3.1）**：

| Property | 來源 |
| --- | --- |
| intent／scope | D-76 加本 record 第 2 節 |
| acceptance | 第 4 節 |
| authority | D-76。push、PR、合併、上傳、繳交保留給 acceptor（RB-1、RB-2） |
| context | 第 0 節列出的紀錄、SPEC-APP v1.1（`derivation-spec-app.md` 第 14 節）、`docs/ui/UI_CR01_DELTA.md` 第 15 節、`DESIGN.md` §11 與實驗結果檔 |
| assurance | 第 7、8 節 |
| stable reference | D-76 原文、`85a5c5a`、本 record |

## 1. Lane：Lightweight

依據是 Bindings 第 4 節第 1 列與「行政作業／文件維護」列，以及治理 §3.3、§3.6。

1. **沒有要設計的語義**（§3.6-B 不成立）。
   - 交付物描述的是已實作、已接受的產品：CR-02 由 D-70～D-73 接受，SPEC-APP v1.1 已寫定。
   - 本工作不建立任何產品行為、介面、invariant 或 gate 的新基線，也不改任何 Spec。
   - `DESIGN.md` 的修改只是現況同步：把既有的實作與紀錄寫進設計文件。
2. **一個 execution unit**（§3.6-C 不成立）。
   - 交付物多，但都由同一位 Executor 依序完成：先盤點（Phase 2），再修改與驗證（Phase 3）。
   - 交付物之間沒有需要 Orchestrator 管理的 dependencies。
   - 跨 session 時續寫同一份 worklog（§3.7）。
   - 等待 acceptor 的動作（Q-1、AC-9 投影、上傳）屬於 reserved boundary 的停等，不會因此變成多個 execution units。
3. **Executor 不必作假設。**
   - 可改的檔案（第 2 節）、PASS／FAIL 的語義（第 4 節）與授權（D-76）都已寫定。
   - 執行中第一個需要假設的地方，就是 routing condition（第 9 節）。
4. **沒有拆小來避開 Formal。** TI-MVP-HANDOVER 的整體結果就是這一個 work item。

Executor 可以是 Lightweight direct-execution Executor（Bindings 第 3.5 節的四個條件都成立時），也可以是派工的 `gov-executor`。

## 2. 範圍

### 2.1 允許修改的檔案（確切清單）

每一處修改都要對應 Handover Checklist 的一列 Required Change。Checklist 寫「不需修改」的檔案，就不得修改。

| 檔案或資料夾 | 允許的修改 | 不得修改 |
| --- | --- | --- |
| `DESIGN.md` | 1. 檔首新增 MVP+ 的現況區塊，標「現況（2026-12-13，程式基線 `85a5c5a`）」。B4 的區塊逐字保留，標為歷史（DOC-13、DOC-14 的前例）。<br>2. 描述「目前程式」的現況句：§2.4、§3 的 ①～⑧ 對照表與 ⑧／`app/` 的列、§3.1 圖下的說明、§4.3、§8 對照表的介面列、§9.1／§9.2 的 `app` 列、§9.5、§9.7、§10 的狀態句、§12 中與介面有關的列。<br>3. §12 只新增列，例如：AC-9 的實際投影尚未確認、375 px 只做了 smoke test、PG-2 的受限例外。<br>4. Conclusion 中描述介面的句子。<br>5. §13 Change Log 的表尾新增列：一列記 CR-02 MVP+ 的實作（含 PG-2 的受限例外、SPEC-APP v1.1），一列記本工作 | Mermaid 區塊；Algorithm 1 的程式碼區塊；需求、Must 與 Scope Matrix；規則定義；§6 的設計與驗收標準；§11 中 E1 Lite、E2、W-LIVE-2～4 小節的內容與數字；§10 的指令字串；§13.1～§13.5；Change Log 既有的列；§12 既有的列不得刪除 |
| `README.md` | 「目前狀態」一節；文件表（UI 操作說明、期末影片兩列的說明）；Demo 一節中描述畫面的文字與圖 | 安裝與執行的指令字串（HG-7）；W-LIVE-4、W-AB12-B4 等執行紀錄的事實（只能加上「在 B4 上執行」的限定） |
| `docs/final/ui-guide/` | `index.html`；`img/*.png`（依 Wide 版面重拍，可新增、替換、刪除）；`capture_ui_guide.py`、`prepare_images.py`、`build_ui_guide.py` | — |
| `docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、`docs/final/final-slides-script.md` | 介面頁、截圖、現況與基線的敘述，以及第 4.2 節敘事檢查要求的修改。`.pptx` 只能由 commit 中的 `build_final_slides.py` 產生，不在 PowerPoint 中手動編輯；產生的指令與輸出檔的 SHA-256 記在 worklog | 實驗數字（A-4） |
| `docs/final/live-demo-script.md` | 全文可改：改成 Wide 版面的操作、指向新的頁碼與備案截圖，並加入 AC-9 投影確認的步驟（A-5） | — |
| `docs/final/video/README.md` | 第 6 節選項 (A) 的註明 | 選 (A) 時，`narration.md`、`final-video.srt`、`demo-frames/`、`capture/`、`build_video.py` 都不改，它們是已發布影片的來源。選 (B) 時這些可以改，見第 6 節 |
| `docs/final/dic3/` | `project-analysis.md`；`build_dic3.py`；由它產生的 `project-analysis.docx`、`.pdf`、`infographic-a4.*`，只在 checklist 列出需要時修改（例如第 3 行的程式基線、第 21 行的測試數）。二進位檔只能由腳本重新產生 | 實驗數字 |
| `docs/final/paper/sections/*.tex` | 只改正文中與 `85a5c5a` 不一致的句子。只是註解（例如 `% ... baseline 058b19e`）的不改，因為它記錄的是撰寫時的來源。正文有修改時，要由 acceptor 在 Overleaf 重新編譯（第三方帳號，RB-3）；編譯之前，worklog 記為 NOT VERIFIED | `figures/`、`main.tex`、`references.bib` |
| `docs/final/handover-evidence/`（新增） | 不能直接寫在 worklog 的證據：簡報逐頁文字（python-pptx 擷取）、用語與路徑的掃描輸出、截圖的擷取紀錄、核對腳本；需要時另附簡報的縮圖或 PDF（給無法開啟 `.pptx` 的 Reviewer） | 不得含本機絕對路徑、使用者名稱、金鑰或私有資料 |
| `docs/governance/records/` | worklog、audit records、本 record，以及 Phase 1 的紀錄（PR #102 的 Merge Record、G-8、新基線，依既有慣例寫在 W-MVP-IMPL worklog 與授權紀錄） | — |
| `docs/handoff/` | 主 session 的交接文件 | 不是交付物，也不是本工作的 acceptance 對象 |

**截圖與執行的規則**：

- 產品畫面的截圖一律由示範入口 `app/demo.py` 擷取：從 repo 根目錄啟動，使用根目錄的 `.streamlit/config.toml`，只用合成情境，以無頭 Chrome 或同等工具擷取。
- 擷取之前確認 `git diff --quiet 85a5c5a HEAD -- src app tests pyproject.toml .streamlit` 的 exit 為 0。
- 每張截圖的情境、viewport 與 commit 記在擷取紀錄。
- **正式入口 `app/main.py` 不執行、不擷取、不展示**。簡報可以用文字描述它，但不得有它的畫面。
- 不需要網路、API 或任何支出。選 (B) 時影片的 TTS 例外，見第 6 節。

### 2.2 禁止的範圍

- **程式、測試與實驗**：`src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/`（含結果檔與 D-39 的凍結檔）。
- **凍結的文件**：
  - `docs/ui/`（含 `UI_CR01_DELTA.md`）、`prototype/`、`docs/requirement/`。
  - `docs/spec/`。
  - `docs/cr/`，含 `CR-02-mvp-plus-impl/` 的證據與 PoC。
  - `docs/proposal/`、`docs/grill/`、`docs/ticket/`、`docs/review/`、`docs/agents/`、`docs/conventions/`。
  - RB-5 的治理檔案（`PKG/`、Bindings、`binding-verification.md`、`.claude/agents/`、`CLAUDE.md`、`AGENTS.md`）。
- **`docs/final/` 中不在清單內的部分**：
  - `docs/final/devlog/` 整個資料夾。去識別化匯出在繳交前重新執行，是既有的 P8／P9 步驟，不屬本工作。
  - `docs/final/paper/figures/`。
  - 選 (A) 時，`docs/final/video/` 中 `README.md` 以外的所有檔案。
- **不進 git**：
  - `docs/final/devlog/sessions/`、`docs/final/video/build/`。
  - 未追蹤的 `docs/cr/CR-02-mvp-plus-impl.zip`、`docs/review/ui-delta-review-20261120.zip`、`.claude/launch.json`。
  - 各資料夾的 `.gitignore` 不改。
- **R1／R2 的 F-5**（DELTA §15.8「產品程式還沒有修改」）：**不修改 `docs/ui/`**。
  - 依據一：該節第 474 行已聲明它不記錄實作狀態，所以 §15.8 是提案當時的陳述，不是錯誤的現況。
  - 依據二：實作的事實由 `DESIGN.md` §13 新增的 Change Log 列與 SPEC-APP v1.1 承載。
  - Checklist 的 F-5 列寫「不需修改」並附上這個理由。

## 3. Phase 2：Handover Checklist

- **位置**：worklog `20261213-mvp-handover.md` 的一節「Handover Checklist」。它是工作紀錄，不是交付物。
- **欄位**：ID、Artifact／File、Current State、Required Change、Source of Truth、Acceptance Evidence。後五欄就是 D-76 指定的欄位。
  - Current State 要附檔案與行號，或頁碼。
  - Required Change 可以寫「不需修改」並附理由。
  - Source of Truth 指向 `85a5c5a` 的程式、SPEC-APP v1.1 §14、DELTA 第 15 節、`DESIGN.md` §11 與結果檔、W-MVP-IMPL worklog、課程公告等。
  - Acceptance Evidence 在 Phase 3 填入，並對應第 4 節的條件編號。
- **最少的列**：
  - D-76 列名的六項：`DESIGN.md` 依章節分列、`README.md`、UI Guide、PPT 與講稿、Demo Script、Demo Video。
  - 公告的六項：GitHub／demo site、論文、影片、PPT、DIC3 與資訊圖表、devlog 匯出。
  - `requirements_proposal.txt` 第六節 B 的各列：GitHub、README、DESIGN、Final PPT、Final Video、Experiments、Conclusion。
  - F-5。
  - AC-9 的實際投影。
- **時點**：Executor 在 Phase 3 開始之前完成 checklist，並以**獨立的 commit** 提交（只動 records），讓 R1 看得到修改之前的盤點。
- **確認**：checklist **不需要 acceptor 或 DA 確認**就可以進入 Phase 3，條件是每一列的 Required Change 都落在第 2.1 節的清單內。有任何一列不符合時，該列依第 9 節 route，其他列照常進行。Checklist 的完整性由 R1 核對（第 7.2 節第 1 項）。

## 4. Phase 3 的 acceptance

證據一律寫在 worklog 或 `docs/final/handover-evidence/`，其他位置的證據 Reviewer 無法審查。只寫「已確認」而沒有指令、輸出或逐項對照的，不算證據。

### 4.1 六個面向

**A-1 Architecture Consistency**

- (a) 現況基線的敘述：盤點範圍內每一個描述「目前程式」的句子都寫 `85a5c5a`（或「MVP+ 基線 `85a5c5a`」）。
  - Executor 列出 `DESIGN.md`、`README.md`、`docs/final/`（不含 devlog 與 video/build）中每一處剩下的 `058b19e`、`B4`、`17,382`／`17382`，並逐一說明它為什麼成立。
  - 成立的情形只有兩種：標為歷史，或是在 B4 上執行的事實（W-LIVE-4、W-AB12-B4、OC-1、E2 等）。
- (b) 「`src/`、`pyproject.toml` 與 B4 相同」這類陳述必須有 `85a5c5a` 上 `git diff --quiet` 的輸出支持，並記在 worklog。
  - `src`、`pyproject.toml` 對 `058b19e` 比對；`experiments` 對 `3bccc55` 比對。
  - 文件的寫法要與實際比對的基準相符，不得把 `experiments/` 寫成「與 B4 相同」，除非真的對 `058b19e` 比對過。
- (c) `DESIGN.md` 的 ①～⑧ 與實作對照把 `app/mtc_app/visual.py` 列為 ⑧ 的 Presentation Module。
  - 寫明 PG-2 的受限例外：只有它可以呼叫 `st.html`（SPEC-APP v1.1 §14.2）。
  - 寫明它不計算、不改寫任何判定。
  - 引用的函式名稱在 `85a5c5a` 上以 `git grep` 核對。
  - Mermaid 與 Algorithm 1 的程式碼區塊沒有改動（以 diff 證明）。
- (d) 簡報的架構頁與介面頁、DIC3 的 ⑧ 描述，與 (c) 一致。

**A-2 UI and Screenshot Consistency**

- (a) UI Guide、README、簡報與示範稿的備案截圖中，每一張產品畫面都依第 2.1 節的規則由 `app/demo.py` 在程式等於 `85a5c5a` 的狀態下擷取，而且有擷取紀錄。
  - 例外只有兩個：選 (A) 時的影片（第 6 節），以及 `docs/cr/` 的證據（它不是交付物）。
- (b) 交付物中沒有未標示的 B4 畫面。
- (c) 文字中的介面元素名稱都和 `app/mtc_app/texts.py` 在 `85a5c5a` 的值、SPEC-APP v1.1 §14 與 DELTA 第 15 節一致：Mission Input、Trip Result、分頁名稱、Departure Clock、Validation Matrix、Mission Validation、Daylight Window 等。
  - 不得把已移除的 FAIL 統計表寫成現有的畫面（D12）。
  - 操作說明要符合 Wide 的兩區版面，例如不得再寫「往下捲到規劃」這類 Centered 版面的指示。
- (d) UI Guide 涵蓋與前一版相同的 17 個示範情境。`app/mtc_demo/` 沒有改，所以情境集合不變；有差異時要說明原因。
- (e) 不得出現：正式入口的畫面；本機絕對路徑；OS 使用者名稱或電子郵件。
  - PNG 沒有 `tEXt`、`iTXt`、`zTXt`、`eXIf` chunk。
  - `.pptx`、`.docx` 的 `docProps/core.xml` 不含 OS 使用者名稱或電子郵件。
  - 以掃描輸出證明以上各項。

**A-3 Feature and Capability Claims**

- (a) MVP+ 只能描述為呈現層的變更：新圖形呈現既有的 PlanResult 與 Validator 結果，不是新的分析能力，也不是新的資料來源。
- (b) 不得宣稱 `85a5c5a` 沒有的能力。
  - D-61 放掉的三項仍寫「沒有實作」。
  - 公開的 demo site 仍寫「沒有架設」。
  - 第 5 節的 NOT RUN 事項照實標示。
- (c) 示範入口在每一處出現時，都標明「模擬」、合成資料、腳本化的 Planner。
- (d) 第 5 節的禁止宣稱一處都沒有：以掃描與人工閱讀兩種方式核對，含簡報逐頁文字與 HTML。
- (e) 每個測試數與 gate 狀態都寫明它的基線與形式，例如：
  - MVP+：`17538 passed`，是 W-MVP-IMPL G-2 的 gate 執行，不是全新 checkout。
  - B4：`17,382 passed`，是 W-AB12-B4 的全新 checkout。
  - 本工作 HG-2 的結果也可以引用，同樣寫明基線與形式。

**A-4 Experiment Data Consistency**

- (a) 簡報、`DESIGN.md`、`README.md`、論文、DIC3 與資訊圖表中的 E1 Lite、E2 數字，都等於 `DESIGN.md` §11 與對應的結果檔（`experiments/e1_lite/results/`、`experiments/e2/results/` 的報告，只讀不執行）。
  - Executor 列出對照表：每個數字對應到來源的檔案與行號。
  - 本工作沒有修改的檔案，可以引用 W-FINAL-CONSISTENCY 的核對，但要以 `git diff --name-only` 證明這些檔案從那時起沒有變動。
- (b) 簡報的實驗頁在修改前後逐頁文字相同，或者差異只有基線的標示（以文字擷取的 diff 證明）。
- (c) 標示不得錯置：技術檢查、Pilot、W-LIVE-2～4 不得寫成 E1 Lite 或 E2 的結果；W-LIVE-4 仍然是「在 B4 上的執行」；H2 仍然是「不支持」。

**A-5 Demo Reproducibility**

- (a) `live-demo-script.md` 改寫為 Wide 版面的操作。Executor 在瀏覽器中，對程式等於 `85a5c5a` 的 `app/demo.py` 實際走過第 3 節（含 3.1）的每一步。
  - 記錄每一步的實際結果（例如 FEASIBLE 16:45、44 個候選、追問之後 CONDITIONAL 16:30，以實際值為準）與所需時間。
  - 結果和稿子不符時，改的是稿子，不是程式。
- (b) 稿中引用的簡報頁碼在新簡報中存在，而且內容相符。備案截圖改為指向 MVP+ 的截圖（例如 UI Guide 的 `img/`），不再指向 `docs/final/video/demo-frames/`。
- (c) 文件中寫明哪些演練還沒做：報告用筆電上的安裝與演練（P15）仍由 acceptor 進行，做之前寫 NOT RUN。
  - **MAY**：Executor 可以在全新 checkout 中，對 `85a5c5a` 照 README 執行安裝、pytest 與示範入口的啟動（W-AB12-B4 的形式；需要網路安裝套件，不需要金鑰）。
  - 這次執行**不含**任何 `app/main.py` 的步驟。
  - 做了而且有紀錄，才可以寫成「在 MVP+ 基線上執行過」；沒做就照第 5 節處理。
- (d) 示範稿第 2.1 節加入 **AC-9 實際投影的確認步驟**，由 acceptor 在報告用的筆電與投影機上進行。
  - 要確認的項目：狀態標籤、燈號顏色、Validation Matrix 與 Departure Clock 的可讀性。
  - 文件中寫明「尚未確認」，直到 acceptor 回報結果；結果之後以紀錄更新。
  - 本工作的完成與合併**不以投影結果為條件**，但不得宣告 AC-9 已完成（第 5 節）。

**A-6 Course Deliverable Coverage**

- (a) Checklist 涵蓋第 3 節列出的每一項，每一列都有現況與位置。
- (b) 可以機械核對的條件都附上輸出：
  - 簡報頁數 ≥ 21。公告寫「20 pages」，規範寫「>20」，W-FINAL-PPT 的 D-3 已裁決兩者都要符合。
  - 影片長度 ≥ 10 分鐘（10 分 20 秒）。
  - README 有專題介紹、Installation、How to Run、Demo。
  - `DESIGN.md` 有規範列出的各章。
- (c) `DESIGN.md` §9.5 與 README 的交付現況，和 checklist 一致。仍未完成的事項照實寫出，例如論文的作者欄、公開的 demo site、AC-9 的投影、P15 的演練。

### 4.2 PPT 與 Demo Script 的敘事檢查

Executor 在 worklog 寫一張對照表：每個主題 → 簡報頁碼（以及示範稿的步驟）→ 一句內容摘要。只換截圖、沒有這張表的，不算通過。

| ID | 主題 | 條件 |
| --- | --- | --- |
| N-1 | 研究動機 | 有問題、公開證據與研究問題的頁；內容與 `DESIGN.md` §1 一致 |
| N-2 | 系統架構 | 有架構圖與 ①～⑧ 的頁；介面頁呈現 MVP+ 的兩區版面，並說明 Presentation Module 只做呈現（A-1 (c)） |
| N-3 | AIoT 技術 | 說明實際用到的資料取得與 AI：騎乘記錄裝置的 GPX、氣象署預報與暮光終、路線引擎、LLM Planner、確定性的 Validator 與配速分析。不得暗示有即時感測或騎乘中的定位（FR8 確定不做） |
| N-4 | Agent 決策流程 | Planner → 工具 → 候選評估 → Validator → 重新規劃 → 說明，與 Algorithm 1／Flowchart 一致。示範稿至少展示規劃、Validation、不可行時的重新規劃；追問是選擇性的 |
| N-5 | 實驗結果 | E1 Lite、E2 的結果與限定語（A-4） |
| N-6 | 研究限制 | 限制與 Future Work 的頁，包括 MVP+ 帶來的新限制，例如 AC-9 的投影尚未確認 |

另外：
- 示範稿的時間合計不超過稿中寫定的段落長度。
- 簡報加上示範仍然能在約 10 分鐘的現場報告內完成；超過時寫出應該刪減的步驟。

## 5. 不得宣稱的事項

1. 在 MVP+ 基線上執行過正式入口的實際規劃：**NOT RUN**。W-LIVE-4 是 B4 上的執行，不得移轉到 MVP+。
2. 在 MVP+ 基線上照 README 做過全新安裝：**NOT RUN**，除非 A-5 (c) 的 MAY 執行了而且有紀錄。
3. AC-9 的實際投影已完成：在 acceptor 實際確認之前一律寫「尚未確認」。不得以截圖、對比度計算或任何模擬證據宣告完成（D-74、D-76）。
4. 報告用筆電上的演練（P15）已完成：做之前不得宣稱。
5. root `CLAUDE.md` 的用語規則：
   - `ETA_safe`（保守抵達）不稱為 P90，也不稱為任何百分位數。
   - 降雨機率 ≥70% 的規則不稱為官方警特報。
   - 不宣稱個人配速比 Google Maps 準確。
   - 折返判斷的啟發式規則不寫成已驗證。
   - 隱私說明不得宣稱檔案只留在使用者的電腦上。
6. 不得把示範入口的畫面寫成實際執行或實驗結果；不得把技術檢查、預覽或 Spike 寫成 E1 Lite 或 E2 的結果。
7. 不得宣稱公開的 demo site 已架設，也不得宣稱論文已定稿或作者欄已完成，除非事實如此。

## 6. Demo Video

**事實**：
- YouTube 上的影片 `https://youtu.be/kAsRXyvdqr4` 是 2026-12-06 的版本，10 分 20 秒，由當時的簡報加上 5 張 `app/demo.py` 的 B4 畫面組成。
- 這個網址出現在 README、`DESIGN.md` §9.5、DIC3 與資訊圖表。
- 重新上傳會產生新的網址，屬於 RB-2，由 acceptor 進行。

**選項（Q-1）**：

- **(A) 不重拍、不重新上傳 (Recommended)。**
  - 在 `docs/final/video/README.md`、README 的影片列、`DESIGN.md` §9.5 的影片列加註一句，內容如下：
    - 影片是 2026-12-06 在 B4（`058b19e`）上製作的，示範畫面是 B4 的介面，簡報也是當時的版本。
    - MVP+（`85a5c5a`）只改了呈現層。Backend、Agent、Validation、Data Model 與實驗結果都沒有變，所以影片中的架構、流程、實驗與限制仍然成立。
    - 目前的介面請看 UI 操作說明與現場示範。
  - 影片的來源檔不改，第 2.1 節已列明。
  - A-2 對影片的判定是「已標示的歷史版本」。
  - 理由：
    - 課程要求的「YouTube 專題簡報與 Demo，超過 10 分鐘」已經滿足。
    - 影片的實質內容與 MVP+ 基線一致，差異只在畫面，而且已經照實標示（H-3）。
    - 現行介面由 UI Guide 與現場示範呈現。
    - 不需要公開重新上傳，也不會連帶要求 DIC3、資訊圖表與 README 在上傳之後再改一輪、再審一輪。
  - 不涉及支出、上傳或繳交，所以主 session 可以依 D-19 採用。
- **(B) 重拍，由 acceptor 上傳。**
  - 允許修改的範圍擴大到：`docs/final/video/` 的 `narration.md`、`final-video.srt`、`demo-frames/`、`capture/capture_demo.py`、`build_video.py`，以及因新網址而需要更新的 README、`DESIGN.md` §9.5、DIC3、資訊圖表。
  - 旁白中的示範段落（D1～D5）與介面頁要改寫，屬於 H-3。
  - `build_video.py all` 會把旁白文字送到 Microsoft 的線上朗讀服務；旁白不含私有資料，與 W-FINAL-VIDEO 的做法相同。
  - MP4 不進 git。acceptor 審看之後上傳（RB-2），並決定舊影片是否下架。
  - 上傳之後的網址修改不是只動 records 的變更，所以要在 HG-1 之前納入 audit（R2 或新的 cycle）。
  - 代價：多一輪修改與審查，壓縮 12/24 之前的緩衝。
- (C) 只在本機重新產生、暫不上傳：**不建議**。它會在 repo 中產生和已發布影片不一致的來源檔，對交付沒有任何作用。

## 7. Independent audit

### 7.1 觸發與高風險類別

- **必要。** 理由一：acceptor 要求（D-76「依 Bindings 完成獨立審查」，治理 §4.1）。理由二：涉及 H-3。Executor 與派工者都不得取消。
- 高風險類別的判定（`decision-20261117-high-risk-categories.md` 第 3 節）：

| 類別 | 判定 | 依據與條件 |
| --- | --- | --- |
| H-1 | 不涉及 | 不碰憑證與付費呼叫。條件：證據與交付物不含任何金鑰；HG-5 |
| H-2 | 不涉及 | 截圖只用示範入口的合成資料，不讀 `data/`。條件：第 2.1 節的截圖規則與 A-2 (e) |
| H-3 | **涉及** | 判定的第 3 項：改寫「已執行／通過／未執行」的陳述，例如基線、測試數、NOT RUN 事項。判定的第 4 項：簡報、README、`DESIGN.md`、示範稿中受用語規則約束的宣稱，以及模擬與真實資料的標示 |
| H-4 | 不涉及 | 不改任何程式 |

- **流程**：
  - 依治理 §4.4 的 R1／R2／Alternate。
  - Reviewer 是 `primary_reviewer`。agy（O-7）是 preferred：派工前比對 `agy --version` 與 `binding-verification.md` 的最後一列，版本不同時先重做 probe。agy 不可用時，依 Bindings 第 3.1 節進入 Claude path。
  - Bounded pack 只放路徑與識別：D-76 所在的授權紀錄、本 record、`derivation-mvp-plus-impl.md`、高風險類別紀錄、worklog、受審 subject（branch 與 SHA）、兩份課程規範。不放 Executor 的結論。禁止讀 `data/` 與 `.env`。
- **Subject S**：讓 audit 以 PASS closure 的那一輪實際審查的 commit（`derivation-mvp-plus-impl.md` 第 14.1 節的定義）。

### 7.2 R1 的最低範圍

1. Checklist 的完整性：涵蓋第 3 節的每一項；每一列的 Required Change 都已完成，或者「不需修改」有合理的理由；Acceptance Evidence 指向實際存在的證據。
2. A-1～A-6 逐項核對，以 Reviewer 自己的執行或閱讀為準，不採信 worklog 的敘述。agy 可以只做有針對性的核對：`git grep`、`git diff`、文字擷取、PNG chunk 與 `docProps` 的檢查。
3. N-1～N-6：依簡報逐頁文字（或縮圖）與示範稿判定。
4. H-3：
   - 第 5 節的每一條都在 S 的交付物中檢查。
   - 每個「已執行」「通過」的陳述都對應到實際的證據。
   - 用語掃描涵蓋 `.pptx`、`.html`、`.docx` 的文字，不只 `.md`。
5. 範圍：
   - `git diff --name-only 85a5c5a S` 包含於第 2.1 節的清單，而且每個檔案的修改都對應到 checklist 的一列。
   - `src app tests pyproject.toml .streamlit experiments` 沒有差異。
   - 二進位交付物（`.pptx`、DIC3）是由 commit 中的腳本產生的：比對擷取出的文字，或重跑腳本比較文字。不要求位元組相同。
6. 截圖：
   - 抽查 UI Guide 至少 5 個情境，以及簡報中的全部產品截圖。
   - 和 `app/demo.py` 在 S 上的畫面一致：agy 不能開瀏覽器時，以擷取紀錄和 `texts.py` 對照，並在 record 中寫明核對方式。
   - 沒有正式入口的畫面。
   - A-2 (e) 的各項掃描。
7. F-5 的處理符合第 2.2 節。

Audit record 的 (a)、(b) 欄依 Bindings 第 5 節。

## 8. Release gate（release＝合併進 `main`，由 acceptor 進行，RB-1）

**M** 是合併候選 commit：S 加上只改 `docs/governance/records/`（以及 `docs/handoff/`）的 commits。合併之前下列條件都要成立，結果與輸出記在 worklog：

| # | 條件 |
| --- | --- |
| HG-1 | 本 work item 的 audit 已 closure，verdict PASS；沒有未解決、也沒有經合法處置的 blocking finding |
| HG-2 | 在 M 上執行 `.venv/Scripts/python.exe -m pytest -q`：0 failed、0 error，passed 不少於 17538（W-MVP-IMPL 的 G-2；程式與測試相同）。數量不同時，記錄原因並 route 至 DA |
| HG-3 | `git diff --quiet 85a5c5a M -- src app tests pyproject.toml .streamlit experiments` 的 exit 為 0 |
| HG-4 | `git diff --name-only 85a5c5a M` 包含於第 2.1 節的清單（選 (B) 時加上第 6 節 (B) 的檔案） |
| HG-5 | `git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`、`docs/final/devlog/sessions/`、`docs/final/video/build/`、`*.zip`、`.claude/launch.json`。`git diff 85a5c5a..M` 中沒有金鑰字串（只記錄有沒有命中，不輸出值）；沒有本機絕對路徑或 OS 使用者名稱（含二進位交付物中擷取出的文字與 metadata） |
| HG-6 | Audit 之後的變更只在 record-only 的路徑：`git diff --name-only S M` 包含於 `docs/governance/records/` ∪ `docs/handoff/` |
| HG-7 | README 與 `DESIGN.md` §10 的安裝、執行指令字串沒有變動。若有變動，要實際執行過並記錄（Bindings 第 5 節） |
| HG-8 | 以 merge commit 合併（`--merge`；不 squash、不 rebase）。push、PR、合併由 acceptor 決定並執行，或由 acceptor 明確指示代為執行（D-68、D-75 的形式） |
| HG-9 | 時程：合併要在 acceptor 繳交（RB-2；handoff P13 的上限是 12/24，期限是 12/26）之前完成。來不及時回報 acceptor，由 acceptor 決定以 `85a5c5a` 時的交付物繳交，或延後繳交日 |

Work item 的完成不等於 release 的授權（治理 §5.2）。

## 9. Routing conditions

- **需要修改第 2.1 節以外的檔案，或以清單外的方式修改清單內的檔案**：停止該路徑，route 至 DA 作 boundary determination。
- **交件阻斷問題**：發現產品、測試、Spec 或實驗結果與交付物不一致，而且只能靠修改禁止範圍（第 2.2 節）才能解決。
  1. 停止該路徑，**不在本工作內修**。
  2. Executor 在 worklog 寫明問題、證據與影響的交付物，route 至 DA 判定性質。
  3. 屬於產品或 Spec 的變更，由派工者另提變更申請（新的 CR 或新的 work item）給 acceptor（治理 §5.3）。
  4. 不阻斷的問題記為 tracked item。
  5. 其他列照常進行。
- **`DESIGN.md` §11 與結果檔不一致**：不改結果，route 至 DA。
- **需要 `app/main.py`、`data/`、金鑰、支出、上傳、繳交或第三方帳號**（例如論文在 Overleaf 的編譯）：屬於 acceptor（RB-2、RB-3、RB-4、RB-7）。只停止該路徑。
- **acceptor 對 Q-1 選 (B)**：第 6 節 (B) 的範圍自動生效，不需要新的 DA 裁決。上傳之後的網址修改要在 HG-1 之前納入 audit。

## 10. 語義、boundary、escalation、acceptor 問題

- **Accepted 語義：本 record 不改變。**
  - D-76 是 acceptor 接受的 Outcome Contract。本 record 寫定 lane、檔案範圍、驗證條件與 F-5 的處理，屬於治理 §5.3 的第 2 類。
  - 第 6 節對影片的判定（「已標示的歷史版本」是否滿足 D-76 的「一致」）會影響交付內容，所以以 Q-1 交給 acceptor。
- **Boundary：在 D-76 之內。**
  - 第 2.1 節的檔案都是 D-76 列名的交付物或「其他課程要求的交付資料」，加上證據與紀錄。
  - 產生交付物的腳本（`build_final_slides.py`、`docs/final/ui-guide/` 的腳本、`build_dic3.py`）不是 D-76 禁止的 `src/`、`app/`、`tests/`，也不改產品的行為。修改它們是更新交付物的必要手段。
  - 以 `app/demo.py` 重拍只是執行既有的程式，不修改它，也不使用私有資料。
- **Escalation：沒有。**
  - E-DA/D1 不成立：lane、範圍與 audit 由治理 §3.3、§3.6、§4.1、Bindings 第 4、5 節與高風險類別紀錄就能裁決。影片的選項是 acceptor 的問題，不是無法裁決的設計問題。
  - E-DA/D2 不成立：本 DA 對這些問題沒有被推翻或有爭議的先前決定。
- **給 acceptor 的問題**：
  - **Q-1**（第 6 節）：Demo Video 怎麼處理？**(A) 不重拍，在交付文件中註明影片是 B4 的畫面，MVP+ 只改呈現層 (Recommended)**；(B) 重拍，由 acceptor 審看並上傳；(C) 只在本機重新產生、暫不上傳。
    - (A) 不涉及支出、上傳或繳交，主 session 可以依 D-19 採用並記錄。
    - 選 (B) 時，上傳由 acceptor 親自進行（RB-2）。
- **保留給 acceptor 的動作**（不是問題）：
  - push、PR、合併（RB-1）。
  - 繳交、上傳（RB-2）。
  - AC-9 的實際投影與 P15 的演練。
  - 論文正文有修改時，在 Overleaf 重新編譯（RB-3）。

## 11. 執行紀錄

- **讀過**：
  - root `CLAUDE.md`。
  - Bindings 全文（第 1～9 節）。
  - 治理本文 §1.2、§3.1～§3.6、§4.1、§5.3。
  - 授權紀錄 D-67～D-76 的列。
  - `derivation-mvp-plus-impl.md` 全文（含 Amendment 1～3）。
  - 高風險類別紀錄第 3.3 節與第 5 節。
  - R1 record 的 F-4、F-5（第 175～199 行）；R2 record 的 F-3～F-5（第 138～153 行）。
  - `HANDOFF-2026-12-06.md`。
  - 兩份課程規範：公告全文；`requirements_proposal.txt` 第 160～207 行。
  - `docs/final/video/README.md`；`docs/final/live-demo-script.md` 第 1～60 行。
  - `DESIGN.md` 的章節標題、§9.5、§13 Change Log 表。
  - 以 Grep 讀過：`DESIGN.md`、`README.md`、`build_final_slides.py`、`capture_ui_guide.py`、DIC3 的 `project-analysis.md`、論文 `sections/` 中與基線、介面、影片相關的行；UI_CR01_DELTA 的狀態行；兩份 final 類 worklog 的 lane／audit 行。
- **揭露**：以 Glob 列出 `docs/final/**/*` 時，結果包含 `docs/final/devlog/sessions/` 與 `docs/final/video/build/` 的檔名。我沒有開啟或讀取這兩個資料夾中的任何檔案。
- **沒有使用 shell**：Bash 工具被 harness 拒絕（set-up 過長）。沒有執行 git、pytest 或任何程式。第 0 節與第 8 節的 git 事實依派工內容，以及 W-MVP-IMPL worklog 的紀錄；HG-2～HG-6 由 Executor 與 gate 取得。
- **沒有存取的位置**：沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`。每次搜尋都指定明確的路徑。
- **修改的檔案**：只有本檔（新增）。沒有 stage 或 commit，沒有派工 subagent，沒有使用網路、API，沒有支出。本檔不含私有資料、座標、本機路徑或金鑰。

Decision: W-MVP-HANDOVER 是 Lightweight（一個 execution unit，不需要新的設計基線），只能修改第 2.1 節的交付物、腳本、證據與紀錄，`src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/`、`docs/ui/`、`docs/spec/`、`docs/cr/`、`docs/requirement/`、`prototype/` 不變；截圖只由 `app/demo.py` 的合成情境擷取，不執行 `app/main.py`；Handover Checklist 寫在 worklog，以獨立的 commit 提交後不需要確認就進入 Phase 3，除非觸發第 9 節；acceptance 是 A-1～A-6 與 N-1～N-6，AC-9 投影與 MVP+ 上的全新安裝在有實際證據之前不得宣稱；independent audit 必要（acceptor 要求，涉及 H-3），release gate 是 HG-1～HG-9；交件阻斷問題另提變更申請；Demo Video 建議 (A) 不重拍並加註（Q-1）；不改變 accepted 語義，在 boundary 內，沒有 escalation。
