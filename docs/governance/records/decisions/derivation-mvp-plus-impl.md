# Derivation／decision record — W-MVP-IMPL：CR-02 MVP+（Wide）的 Production Implementation

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-mvp-plus-impl`（v1，2026-12-12） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | 無角色主 session（Bindings 第 3.5 節），依 acceptor 2026-12-12「CR-02 MVP+ — Final Approval」的指示派工；branch `cr02-mvp-plus-wide`，HEAD `3bccc55`（派工時的快照） |
| Outcome Contract | **Lightweight：acceptor 的直接指示**（Bindings 第 2.3 節）＝ acceptor 授權紀錄 **D-73**（`decision-20261127-acceptor-authorizations.md` 第 10 節）與 W-MVP-PLUS worklog 第 10 節的原文摘錄；它接受的內容是 `docs/cr/CR-02-mvp-plus.md` 第二版（狀態列於 `3bccc55` 改為 ACCEPTED）全文，含 D4–D15、第 4 節 Spec Delta、AC-1～AC-13、第 7 節 Implementation Plan；另有 D-70（Wide）、D-71（兩個方向中立文字）、D-72（2026-12-20 合併期限，否則維持 B4） |
| Work item | **W-MVP-IMPL**；worklog `docs/governance/records/worklog/20261212-mvp-impl.md`（Executor 建立）；audit record `docs/governance/records/audit/20261212-mvp-impl-c<cycle>-<r1\|r2\|alt>.md` |
| **結論** | **Lane：Lightweight**（第 1 節）。**B4 Freeze 的限定例外成立**，範圍是第 2.2 節的檔案清單（第 2 節）。**SPEC-APP 的修訂寫在 `derivation-spec-app.md` 第 14 節（SPEC-APP v1.1）**，UI 差異寫在 `docs/ui/UI_CR01_DELTA.md` 第 15 節（第 3 節）。執行依 CR §7 的 A／B／C 三個 commit，Centered（commit B）是中間驗收基線與 rollback 落點（第 4 節）。**Independent audit 必要**（acceptor 要求；另涉及 H-3、H-4）（第 6 節）。Release gate 見第 7 節。在 Outcome Contract boundary 內；本 record 的 clarifications 不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation |

## 0. 依據的 Outcome Contract 條款

- **D-73**（acceptor 親自指示，2026-12-12）：接受 CR-02 MVP+ 第二版、D4–D15、AC-1～AC-13；正式結束 Design Exploration，批准依既有 Governance Workflow 進入 Production Implementation；由 DA 判定 lane（傾向 Lightweight）、建立 B4 Freeze 的限定例外紀錄、更新 SPEC-APP 與 UI_CR01_DELTA、依 CR §7 執行；維持 A、B、C 三個 commit；Centered 只作中間驗收基線與 rollback 落點；合併方式必須保留 commit C 可獨立撤回（不 squash），遵守 RB-1；不改 Backend、Agent、Validation Logic、Data Model、`src/` 與實驗結果；完成 self-verification、Independent Review 與 Release Gate 後提供證據；push、PR、merge 由 acceptor 決定。
- **W-MVP-PLUS worklog 第 10 節**（acceptor 原文摘錄）追加的 verification：規劃、修改條件、Stale Result、路線確認、追問、重新規劃的實際操作；PG-1 順序與 table count 的既有測試；ER-1 對 Presentation Module 異常的處理；窄螢幕的基本 smoke test；實際投影維持為交件前驗收。
- **D-70**：Wide MVP+（Mission Input／Trip Result 兩區，不用 Sidebar）。**D-71**：TX-APP-IDLE、TX-APP-NO-PLAN 的方向中立文字與對應的 Spec Delta、測試調整。**D-72**：2026-12-20 為最終合併期限；當日未完成 R1、Release Gate PASS 與 Project Owner 合併時，維持 B4 作為交件版本。
- 上位限制照舊：root `CLAUDE.md` 的私有資料、憑證、用語規則；RB-1～RB-7；D-39 列出的 E1／E2 凍結檔一律不修改；G3 Frozen Baseline（`prototype/index.html`、`docs/ui/` 中標示 G3 Frozen 的文件）不修改。

**Work Contract 的七項 properties（治理 §3.1）**：intent 與 scope＝CR §1–§5、D-73 的限制；acceptance＝CR §6 AC-1～AC-13 加本 record 第 5 節的 V-1～V-7；authority＝D-73（push、PR、merge 保留，RB-1）；context＝CR、SPEC-APP v1 與第 14 節、G-RB、高風險類別紀錄；assurance＝第 1、6、7 節；stable reference＝CR 在 `3bccc55` 的內容、D-70～D-73、本 record。Executor 開始時在 worklog 記錄 CR 檔的 SHA-256（本 DA 沒有可用的 shell，沒有計算；第 11 節）。

## 1. Lane 判定：Lightweight

**判定：Lightweight**（Bindings 第 4 節第 1 列；治理 §3.3、§3.6-A）。理由：

1. **語義已經設計並由 acceptor 接受。** 這個工作改變的是產品介面（SPEC-APP 的 PG-1、PG-2、RS-4、RS-7 與兩個固定文字），屬於治理 §5.3 的 contract change；它的接受已由 acceptor 在 D-70～D-73 完成（CR §4 的 Spec Delta 與 AC 都在被接受的內容裡）。所以治理 §3.6-B 第 1 點（沒有 accepted baseline 可錨定）與第 2 點（裁決會改變 accepted 語義而尚未經 acceptor）都不成立：baseline 就是 acceptor 接受的 CR-02 第 4 節。第 3 點（parent 把必要選擇留給下游）也不成立：CR 留下的只有實作時的 NOT VERIFIED 核對與本 record 第 3.3 節的 clarifications，它們只影響本 work item，屬 §3.6-A，不需要新的設計基線。
2. **一個 execution unit。** 三個 commit 是同一位 Executor 依序完成的同一個工作，不是需要管理 dependencies 的多個 execution units（治理 §3.6-C 不成立）。續接 session 更新同一份 worklog（治理 §3.7）。只需要一次 independent audit，不需要跨多個 Executor／Reviewer 的協調。
3. **Executor 不必對 intent、scope、acceptance、authority 作假設**（治理 §3.3）：可改的檔案（第 2.2 節）、AC 的 PASS／FAIL 語義（CR §6、第 5 節）、授權（D-73）與保留動作（RB-1）都已寫定。執行中第一個需要假設之處就是 routing condition（第 8 節）。
4. **不是拆小以避開 Formal。** 整體結果（CR-02 MVP+ 的 Production Implementation）就是這一個 work item；CR §7 第 6 步「交件準備」是既有交件流程的文件維護，另列 tracked item（第 9 節 TI-MVP-HANDOVER），不是本工作的一部分被拆出。

**SPEC-APP 的修訂與 lane 的關係。** `derivation-spec-app.md` 第 14 節（SPEC-APP v1.1）是治理 §5.3 要求的變更紀錄：把 acceptor 已接受的內容寫進既有的 derived contract，使它與交付的程式一致，並作為之後的引用基線。它不是新的 Formal Spec derivation，不啟動 Orchestrator run，也沒有 Tickets。治理 §4.7 的 Spec Integration Audit 是 Formal 的每份 Spec 的要求；本 work item 是 Lightweight，DA 沒有豁免任何必要的 audit。為了讓修訂後的 SPEC-APP 的整體一致性有獨立覆蓋，第 6 節要求 R1 的範圍包含與 §4.7 五個範圍對應的檢查（第 6.2 節第 8 項）。Assurance 是否足夠若有實質爭議，依治理 §4.1 route 至 DA。

## 2. B4 Freeze 的限定例外（`decision-20261205-g-rb.md` 第 3 節第 0 列「除非 DA 另行裁決」）

### 2.1 裁決

**例外成立，只適用於 W-MVP-IMPL，只涵蓋第 2.2 節的檔案與用途。** 依據：D-73 的批准（acceptor 在 D-39 的功能截止之後親自作出的決定）、CR-02 第 4、5、7 節。程式凍結對其他所有路徑照舊有效，直到 Final Handover。

### 2.2 允許修改的檔案（確切清單）

**程式（B4 例外的範圍）**

| 檔案 | Commit | 允許的修改 |
| --- | --- | --- |
| `app/mtc_app/visual.py` | A（新增） | Presentation Module。唯一可以呼叫 `st.html` 的模組；條件見 SPEC-APP v1.1 §14.2（PG-2 (a)–(g)）。既有以 glob／`rglob` 掃描 `app/` 的測試會自動納入本檔（匯入的允許清單、禁用名稱、callback、讀檔與環境、`history` 的匯入、用語），本檔必須照原樣通過它們；以 LF 提交（TI-APP-EOL-1），`tests/test_app_visual.py` 以 `app_support.assert_committed_lf` 檢查本檔與新測試檔 |
| `app/mtc_app/texts.py` | A；C | A：只新增 TX-VIS-\* 常數。C：只改 TX-APP-IDLE、TX-APP-NO-PLAN 兩個常數的值（SPEC-APP v1.1 §14.6）。**不刪除、不改其他任何常數**（含 `LABEL_FAIL_RULE`、`LABEL_FAIL_COUNT`、`TX_FAIL_COUNTS_CAPTION`） |
| `app/mtc_app/results.py` | B | RS-4 的卡片區塊、`infeasible` 的 FAIL 統計（說明與表格）改為呼叫 `visual`、Validation 的總覽；只以 `from . import visual` 匯入（`test_e8_dd_app3_the_imports_of_results` 只接受 `.`）。不加 `try`／`except`，不使用 `st.html`、`components`、`unsafe_allow_*` |
| `app/mtc_app/page.py` | B；C | B：`from . import visual` 與標題前的 `visual.render_brand_band()`（Centered）。C：`render` 改為標題列＋兩區（SPEC-APP v1.1 §14.1），idle art 依 §14.8 CL-MVP-1 |
| `.streamlit/config.toml`（根目錄） | A | 只改 `[theme]` 表：內容是 PoC `docs/cr/CR-02-art-direction/poc-streamlit/.streamlit/config.toml` 的 `[theme]` 表（逐項相同）；只有 AC-9 的測試在實際值上失敗時才可調整顏色，並在 worklog 記錄每一項的前後值與對比度。**`[browser]`、`[client]`、`[server]` 三個表一字不改**（不得帶入 PoC 的 `showErrorDetails`、`toolbarMode = "minimal"`、`fileWatcherType`，也不得刪除 `address = "localhost"`）；不得出現 `fontFaces` 或任何 URL |

**測試**

| 檔案 | Commit | 允許的修改 |
| --- | --- | --- |
| `tests/test_app_visual.py` | A（新增）；B 可追加 | AC-1～AC-10、AC-13、第 5 節 V-3、V-4、V-5、V-6 中屬於 A、B 的部分 |
| `tests/test_app_wide.py` | C（新增） | Wide 的 PG-1、AC-11 的區內順序、V-1、V-2 的 Wide 部分；第九組 AUTHORIZED_LINES 只落在 `test_e7_the_c_and_g3_texts_are_word_for_word_their_sources` 函式本體內的檢查（前例：`test_app_weather.py` 的 `test_ac7_cl_conf_9_…`、`test_app_product_entry.py` 的 `test_cl_conf_11_…`） |
| `tests/test_streamlit_theme.py` | A | `config["theme"]` 的預期值改為新的 `[theme]` 表（仍是整表相等的斷言）；`browser`、`client`、`server` 與表名集合的四個斷言不改；可追加「沒有 URL、沒有 `fontFaces`」的斷言；docstring 可更新 |
| `tests/test_app_results.py` | B；C | B：第 604～606 行附近的 `fail_table` 斷言，改為斷言矩陣逐格等於規則結果、每列 FAIL 數等於 `fail_counts`（AC-5，等價或更嚴）；第 1281、1326 行附近兩個文字清單移除 `LABEL_FAIL_RULE`、`LABEL_FAIL_COUNT`（畫面上已沒有這兩個欄名）。C：`AUTHORIZED_LINES` 增加第九組（`test_app_page.py` 第 1291 行的前後文），`test_r41_1_…` 中 `changed == [...]` 的清單加入該行在 APP-2 版本中的起始行號。**`APP2_PAGE_TEST_SHA256` 不改**；`FORBIDDEN_NAMES`、`FORBIDDEN_WORDING`、`STDLIB` 與其他斷言不改 |
| `tests/test_app_page.py` | C | **只改第 1291 行**：`T.TX_APP_IDLE in prototype` 改為 TX-APP-IDLE 以「」包住逐字出現在 `docs/ui/UI_CR01_DELTA.md`（同一函式已讀入的 `delta`），即 `f"「{T.TX_APP_IDLE}」" in delta`；`T.TX_APP_INF_POINTER in prototype` 保留 |
| `tests/test_app_product_entry.py` | C | 只把第 793 行的 `== 8` 改為 `== 9` |
| `tests/test_app_weather.py` | C | 只把第 602 行的 `== 8` 改為 `== 9` |
| `tests/test_app_e2e.py` | B（有條件） | 只有在某個斷言的失敗原因是 D12 移除了 FAIL 統計表（`.table` 的數量或內容）時，才可把該斷言改為對 Validation Matrix 的等價或更嚴的斷言；每一處在 worklog 寫出前後與理由。其他失敗一律不改（第 8 節） |

**證據與紀錄（不在 B4 例外內，因為不是程式）**

- `docs/cr/CR-02-mvp-plus-impl/`（新增）：AC-12、V-1、V-7 的截圖、量測 JSON、擷取或核對腳本與輸出。只用示範入口與合成資料；不含本機絕對路徑、使用者名稱、金鑰或私有資料；PNG 不含影像以外的 metadata chunk。
- `docs/governance/records/worklog/20261212-mvp-impl.md`；audit records 由 Reviewer 自寫。

**不得修改**（列舉以免誤讀）：`src/`、`pyproject.toml`、`experiments/`、`app/main.py`、`app/demo.py`、`app/mtc_app/` 的 `backend.py`、`form.py`、`session.py`、`__init__.py`、`app/mtc_demo/`、`app/ui0_*.py`、上表以外的 `tests/`（含 `tests/app_support.py`）、`docs/cr/CR-02-art-direction/`（PoC 是 CR 的證據，保持原樣）、`docs/ui/`（第 15 節由本 DA 寫定）、`docs/spec/`、`prototype/`、`DESIGN.md`、`README.md`、`docs/final/`、`docs/requirement/`、治理檔案。需要動到清單外的任何檔案時，停止該路徑並 route 至 DA（第 8 節）。

### 2.3 對 G-RB 與 AB 證據的影響

- **OC-1 的判定不重開。** OC-1 已結案（`decision-20261205-oc1-judgement-2.md`；PR #71）。AB-1、AB-5、AB-9、AB-12、AB-13 的判定與其證據（W-LIVE-4、W-AB12-B4、`fs96` 的 `17382 passed`）都是**關於 B4（`058b19e`）的**，照舊有效，不因本例外失效，也不移轉到新的程式。
- **合併後交付的程式不再「程式等於 B4」。** 新的程式基線（本 record 稱 **MVP+ 基線**，以 acceptor 合併的 merge commit 的 SHA 識別）＝ B4 ＋ 第 2.2 節的 Presentation Layer 差異。下列仍與 B4 相同，並以第 7 節 G-5 的 diff 證明：`src/`（Backend、Agent、Validation、Data Model）、`pyproject.toml`、`experiments/`（含 D-39 的 E1／E2 凍結檔）。所以 AB-5（資料取得）、AB-9（KB 的引用，在 `src/`）與 E1 Lite、E2 的程式行為不受影響。
- **在 MVP+ 基線上沒有執行、也不得宣稱已執行的事**：正式入口以真實設定與 Snapshot Mode 的實際規劃（W-LIVE-4 的形式；需要私有設定與資料、可能需要付費，RB-4、RB-7）——**NOT RUN**，本 work item 不要求，以 AppTest 對兩個入口的合成資料測試代替其介面部分；在全新 checkout 照 README 執行安裝與「已驗證的步驟」（W-AB12-B4 的形式）——README 的步驟不變，所以 release gate 不要求重跑（Bindings 第 5 節），但文件不得寫成在 MVP+ 基線上執行過。
- **文件中的現況敘述**：`DESIGN.md`、`README.md` 與交件資料以「程式基線 `058b19e`」描述現況的句子，在合併之後不再描述交付的程式。它們的更新不在本 work item（第 2.2 節不允許修改），列為 TI-MVP-HANDOVER（第 9 節），必須在繳交（RB-2）之前完成（H-3）。
- **Rollback**：CR §7.1 照舊。任何時候回到 B4 的驗證是 `git diff 058b19e -- app/ tests/ .streamlit/ pyproject.toml` 為空。

## 3. SPEC-APP 與 UI_CR01_DELTA 的修訂位置

### 3.1 位置的判定

- **SPEC-APP**：寫在 `docs/governance/records/decisions/derivation-spec-app.md` 檔尾新增的**第 14 節（SPEC-APP v1.1）**，上文不改，與上文衝突時以第 14 節為準（第 13 節 clarifications 的前例）。該檔在 `docs/governance/records/`，是工作紀錄，不是 RB-5 的凍結基線。另一個理由是既有測試：`tests/test_app_page.py` 的 `test_e7_the_da_texts_are_word_for_word_the_record` 斷言 TX-APP-NO-PLAN 的文字出現在這個檔；把新文字寫在這裡，該測試不必修改。
- **UI_CR01_DELTA**：檔尾新增**第 15 節**，第 1～14 節不改（第 14 節的前例）。它不是標示 G3 Frozen 的文件（檔首狀態是「提案」；root `CLAUDE.md` 指定 UI 差異寫在此檔），不屬 RB-5。新的 TX-APP-IDLE 以「」包住逐字寫在第 15 節，供第 2.2 節 `test_app_page.py` 第 1291 行的新斷言對照。
- G3 Frozen 的 `UI_DESIGN.md`、`UI_FLOW.md`、`UI_ACCEPTANCE.md`、`prototype/index.html` 不修改；它們與 MVP+ 不一致之處寫在 DELTA 第 15 節。

### 3.2 內容

第 14 節把 CR §4（含 §4.7 Wide 與 D14 的兩個文字）寫成 SPEC-APP 的修訂，加上本 record 第 3.3 節的 clarifications 與 Spec 層級的驗收；第 15 節記錄相對於 G3 與 DELTA 的介面差異。兩節的文字以檔案本身為準，本 record 不重抄。

### 3.3 Clarifications（治理 §3.6-A、§5.3 第 2 類；不改變 accepted 語義，只影響本 work item）

寫在 SPEC-APP v1.1 §14.8，編號 CL-MVP-1～CL-MVP-6：

| ID | 問題 | 裁決（摘要；全文在 §14.8） | 依據 |
| --- | --- | --- | --- |
| CL-MVP-1 | 頁面層級的 brand 元件與 idle art 在 ER-1 之外，例外怎麼處理 | 它們不讀任何資料；例外屬 PG-5（只顯示 TX-APP-INTERNAL，CL-APP-20 的範圍）；不得放在 `render_outcome` 之後，也不得放在任何 `except` 區塊內（ER-2）；ER-1 的失敗路徑照舊只顯示 TX-APP-IDLE，不畫 idle art | CL-APP-20、ER-1、ER-2 |
| CL-MVP-2 | 各元件在缺漏時是否各自 fail closed | 每個元件各自 fail closed：Mission Validation 也要求規則 1～4 每條恰好一個已知結果，否則丟出錯誤（PoC 的 `mission_validation` 只在矩陣中檢查，不足）；未知的 `plan_status` 同樣丟出錯誤 | AC-13、H-4 |
| CL-MVP-3 | `infeasible` 而 `representative` 是 `None` 時畫什麼 | 矩陣與 Mission Validation 繼承 RS-7 的條件，不畫；Departure Clock 只畫候選刻度（沒有指針、沒有時間限制）；Daylight Window 不畫 | RS-7、CR §4.4、PoC |
| CL-MVP-4 | 計畫狀態的顯示鏈 | `visual` 只在 `plan` 與 `infeasible` 的路徑被呼叫；`route_error`、`evaluation_failed`、`output_validation_error` 不畫任何 visual 元件 | RS-1、H-4 |
| CL-MVP-5 | G3 的不使用的互動在 `st.html` 中是否仍然適用 | 適用：不得有只在滑鼠停留時出現的資訊（SVG `<title>`、`title` 屬性不得是唯一載體）；圖中的資訊都要能由 `alt` 或原生元素取得 | UI_DESIGN §7、DELTA §2 |
| CL-MVP-6 | 新文字的逐字來源 | TX-VIS-\* 的固定部分與 TX-VIS-LIMIT、TX-VIS-PRECISION、兩個修訂文字以 §14.6 為準，測試逐字對照該節 | E-7 的前例 |

## 4. 執行安排（CR §7）

### 4.1 Commit 的切法（維持 CR §7.2）

| Commit | 內容（檔案依第 2.2 節） | 該 commit 的驗收 |
| --- | --- | --- |
| **A** | `visual.py`、`texts.py` 的 TX-VIS-\*、`.streamlit/config.toml`、`tests/test_app_visual.py`、`tests/test_streamlit_theme.py`。頁面還沒有呼叫 `visual` | 完整 pytest 通過；AC-1～AC-10、AC-13 的單元測試（對 `visual` 的函式直接測） |
| **B** | `results.py` 的三處接線、`page.py` 的 brand band（Centered）、`tests/test_app_results.py` 的 B 部分、（有條件的）`tests/test_app_e2e.py`、`test_app_visual.py` 的追加。**這是 Centered MVP+ 的中間驗收基線** | 完整 pytest 通過；AC-1～AC-11、AC-13 經 AppTest 在頁面上成立；V-3、V-4、V-5、V-6；SHOULD：Centered 在 1366×768 的 Initial、S-01、S-06 截圖各一張（rollback 時直接可用） |
| **C** | `page.py` 的 Wide、`texts.py` 的兩個文字、`tests/test_app_page.py` 第 1291 行、`tests/test_app_results.py` 的 C 部分、`tests/test_app_product_entry.py`、`tests/test_app_weather.py`、`tests/test_app_wide.py` | 完整 pytest 通過；全部 AC 與 V-1～V-7 |

- 每個 commit 只含它那一層的變更；commit message 依 `docs/conventions/git-commit-rules.md`。
- **Rework**：R1 之後的修正是新的 commit（不改寫歷史，RB-6），而且每個修正 commit 只修一層：只動 A／B 層內容者標為 A-fix／B-fix，只動 C 層內容者標為 C-fix；一個修正同時需要兩層時拆成兩個 commit。**C 集合**＝ commit C 與全部 C-fix。
- **C 可獨立撤回的證明（V-7 的一部分）**：在最終 subject 上，於本 run 建立的暫時分支依序 `git revert --no-edit` C 集合（新到舊），確認沒有衝突、完整 pytest 通過、畫面是 Centered（`layout="centered"`、標題前有 brand band、TX-APP-IDLE 回到 G3 原文）；記錄 SHA 與 pytest 輸出後刪除該暫時分支（本 run 建立的分支，不屬 RB-6）。
- **合併方式**：acceptor 以 merge commit 合併（`--merge`；不 squash、不 rebase），使 commit C 在 `main` 上保持為獨立的 commit（RB-1，第 7 節 G-8）。

### 4.2 Branch 與時程

- 在 `cr02-mvp-plus-wide` 加上本 record 的 commit 之後，開新 topic branch（名稱依 git 規則描述內容）作本機 commit（SA-1）。push、PR、合併屬 acceptor（RB-1）。PR 會一併帶入尚未 push 的 `record-pr101-merge` 與 CR-02 探索期的 commits；acceptor 合併前以 `git log main..<候選>` 檢視（第 7 節）。
- 時程（上限，條件成立就開始）：A ≤ 12/14、B ≤ 12/15、C ≤ 12/16、self-verification 與證據 ≤ 12/17、R1 ≤ 12/18、修正與 R2 ≤ 12/19、release gate 與交給 acceptor ≤ 12/19；**12/20 是 D-72 的硬界線**：當天沒有 R1 closure PASS、gate PASS 與 acceptor 的合併，就停在 B4。
- 沒有 API 呼叫、沒有支出（RB-4 不涉及）；agy 的用量不動用 Anthropic 額度。

## 5. Acceptance 與 verification 的要求

### 5.1 Acceptance

- **AC-1～AC-13**：CR §6 的條文與證據要求逐字有效，不重寫。補充（不放寬）：AC-6 的檢查函式放在測試中，反例自我測試至少涵蓋 CR 所列的 11 類；AC-9 的測試直接讀根目錄 `.streamlit/config.toml` 與 `visual.py` 的實際色值（不在測試裡另抄一份色票）；AC-9 的「實際投影」不在本 work item 判定（D11）。AC-12 以實際的示範入口（`app/demo.py`，從 repo 根目錄啟動，使用根目錄的 `.streamlit/config.toml`）量測，不以 PoC 頁面代替。
- **V-1 實際操作**（acceptor 追加）：以示範入口，在**瀏覽器**（headless Chrome 或同等）與 **AppTest** 兩種方式各走一次下列操作，Wide 版面；瀏覽器部分留截圖與頁面文字的核對結果：
  1. 規劃：載入可行情境（例如 `feasible-attached`）按「規劃」，Trip Result 出現 Departure Clock、四張卡片與 Daylight Window。
  2. 修改條件：規劃之後改一個欄位，右區分頁之上出現 TX-APP-STALE（列出欄位名稱），舊結果保留，不自動重算。
  3. Stale Result：同上，再按「規劃」後過期提示消失、結果更新。
  4. 路線確認：路線確認區塊在左區、追問之後，內容同 RS-3。
  5. 追問：`one-round-several-questions`（或 `round-trip-break-direction`）回答並按「回覆並繼續規劃」，得到結果；未答必答題時出現 TX-APP-CLARIFY-INCOMPLETE。
  6. 重新規劃：`replan-found` 與 `replan-infeasible` 的重新規劃紀錄、Validation Matrix 與 Mission Validation。
  另：不產生計畫的情境（例如 `planner-unavailable`）兩個分頁顯示新的 TX-APP-NO-PLAN；路線錯誤（`snapshot-missing`）不畫任何 visual 元件。
- **V-2 既有測試**：PG-1 元件順序（`test_ac1_main_page_order_pg1` 等）與計算 table 數量或內容的既有測試，除第 2.2 節列出的修改外**原樣通過**；`test_app_wide.py` 另斷言每個元素在左區或右區、各區內的順序與 PG-1 相同。
- **V-3 ER-1／PG-5**：以注入例外的測試證明：(a) 結果區中每一個 `visual` 函式丟出例外時，ER-1 清除結果、顯示 TX-APP-INTERNAL、兩個分頁顯示 TX-APP-IDLE，畫面上沒有例外的類別、訊息或 traceback，也沒有殘留的計畫狀態、候選或規則結果；(b) 頁面層級的 brand 元件與 idle art 丟出例外時，只顯示 TX-APP-INTERNAL（PG-5），不顯示例外內容；(c) AC-13 的缺漏規則結果經 ER-1 fail closed（CL-MVP-2）。
- **V-4 顯示鏈（H-4）**：`route_error`、`evaluation_failed`、`output_validation_error` 不畫任何 visual 元件（CL-MVP-4）；PASS／FAIL／UNKNOWN、FEASIBLE／CONDITIONAL／INFEASIBLE 到圖形狀態的對應逐一測試；綠色只用在 PASS 與 FEASIBLE。
- **V-5 `st.html` 的唯一性（AC-7 的強化）**：新測試掃描 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 中 `visual.py` 以外的每一個檔，沒有 `html`、`components`、`unsafe_allow_html`、`unsafe_allow_javascript` 的名稱；`visual.py` 自己的禁用清單依 CR §5（不含 `html`，另加 `components`、`unsafe_allow_javascript`）。
- **V-6 測試強度**（acceptor：不得降低既有測試強度）：
  1. 不刪除、不跳過、不標 xfail 任何既有測試；不減少 parametrize；不放寬容差；不縮小任何掃描的檔案範圍（`SPEC_APP_FILES`、`NEW_APP_FILES` 等的 glob 會自動納入 `visual.py`，維持）；不改任何 `FORBIDDEN_*`、`STDLIB`、`APP2_PAGE_TEST_SHA256`。
  2. 每一處修改的既有斷言在 worklog 寫出前後與「等價或更嚴」的理由，由 Reviewer 核對。
  3. Executor 在開始時於 `3bccc55`（程式等於 B4）跑一次完整 pytest 作為基準；A、B、C 與最終 subject 的完整 pytest 都是 0 failed、0 error，skipped 與 xfailed 的數量不多於基準，passed 不少於基準。
- **V-7 版面與窄螢幕**：AC-12 的 1920×1080、1366×768 截圖與量測；另以 375 px 寬（DELTA 第 13 節第 8 項的寬度）拍 Initial、S-01、S-06：`scrollWidth` ≤ `clientWidth`、兩區上下排列且 Mission Input 在 Trip Result 之前、每張 visual 圖片都載入（`naturalWidth` > 0）。這是基本 smoke test，不是窄螢幕的完整驗收。C 集合的撤回演練（第 4.1 節）也屬 V-7。

### 5.2 高風險類別（`decision-20261117-high-risk-categories.md` 第 3、4 節）

Executor 在 worklog 開始時逐項記錄，結案前以最終 diff 重新判定。本 DA 的判定：

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 | 不涉及 | 不碰憑證、環境變數、端點、付費呼叫；不新增顯示設定值的區塊。條件：`.streamlit/config.toml` 的 `[browser]`、`[client]`、`[server]` 一字不改 |
| H-2 | 不涉及 | 只用示範入口與合成資料；`st.html` 不載入外部資源（AC-6），theme 不含 URL，所以瀏覽器不會對第三方送出請求；證據不含私有資料或本機路徑。條件同上與第 2.2 節的證據規則 |
| H-3 | **涉及**（第 3.3 節第 4 項） | 新增介面文字（TX-VIS-\*、`alt`）觸及保守估計、時間限制的來源等受約束的宣稱；worklog 與證據的「通過」陳述 |
| H-4 | **涉及**（DA 依第 4 節第 2 項的保守判定） | 新的圖形把規則結果與計畫狀態改以燈號、矩陣與刻度呈現，並取代 FAIL 統計表；對應錯誤會把 FAIL／UNKNOWN 顯示為 PASS（顯示上的 fail-open），缺漏時必須 fail closed。判定程式本身不改 |

## 6. Independent audit

### 6.1 觸發與流程

- **必要。** 觸發條件（Bindings 第 5 節）：acceptor 要求（D-73「Independent Review」）；H-3、H-4 涉及。Executor 或派工者不得取消（治理 §4.1）。
- **流程**：治理 §4.4 的 R1／R2／Alternate；Reviewer 是 `primary_reviewer`：agy（O-7；派工前比對 `agy --version` 與 `binding-verification.md` 最後一列，版本不同先重做 probe），不可用時依 Bindings 第 3.1 節進入 Claude path。Audit record：`docs/governance/records/audit/20261212-mvp-impl-c1-r1.md`（之後依 cycle 與輪次命名）。Bounded pack 只放路徑與識別：D-73 所在的授權紀錄、`docs/cr/CR-02-mvp-plus.md`、本 record、`derivation-spec-app.md` 第 14 節、`docs/ui/UI_CR01_DELTA.md` 第 15 節、高風險類別紀錄、worklog、受審 subject（branch 與 SHA），不放 Executor 的結論；禁止讀 `data/` 與 `.env`。
- **Subject**：最終 subject S（含 C 集合的最後一個 commit）。R1 另須涵蓋 commit B 的狀態與 C 集合撤回後的狀態（rollback 的落點，第 4.1 節）。

### 6.2 R1 的最低範圍

1. AC-1～AC-13：每一項的證據存在，PASS／FAIL 語義依 CR §6；Reviewer 自行執行 `tests/test_app_*.py` 與 `tests/test_streamlit_theme.py`（agy 只跑有針對性的測試即可；完整 pytest 由 Executor 與 gate 提供，Reviewer 核對其輸出對應 subject 的 SHA）。
2. V-1～V-7。
3. B4 例外的範圍：`git diff --name-only 058b19e S -- src app tests pyproject.toml .streamlit` 只含第 2.2 節的檔案；`src/`、`pyproject.toml` 沒有差異；`experiments/` 與 `3bccc55` 相同；每個檔的修改符合第 2.2 節的「允許的修改」。
4. PG-2 例外 (a)–(g)（SPEC-APP v1.1 §14.2）與 AC-6 的反例自我測試。
5. V-6 的測試強度：逐一核對修改過的既有斷言。
6. H-3：新文字與 `alt` 沒有 FORBIDDEN_WORDING；保守抵達不稱為任何百分位數；時間限制的來源依 D9 的三種標示，相等時不宣稱唯一來源；worklog 的每個「通過」都有對應的執行證據。H-4：V-3、V-4 的測試存在且通過；缺漏、重複、未知值都 fail closed；`visual` 不計算、不改寫任何狀態或規則結果。
7. Commit 的分層與 C 集合的撤回演練（第 4.1 節）。
8. SPEC-APP v1.1 的整體一致性（對應治理 §4.7 的五個範圍）：(i) §14 的每一項都有實作與測試；(ii) 跨元素的 invariant：PG-1 的順序、RS-1 的顯示鏈、ER-1／PG-5、「綠色只用在 PASS 與 FEASIBLE」；(iii) §14 與第 15 節、CR §4 之間沒有矛盾；(iv) 修訂沒有改到 §14 以外的 SPEC-APP 行為（其餘既有測試原樣通過）；(v) 已知不涵蓋的項目（§14.10）沒有被記為已涵蓋。
9. 證據檔案：`docs/cr/CR-02-mvp-plus-impl/` 不含私有資料、本機路徑、金鑰，PNG 沒有額外的 metadata。

Audit record 的 (a)、(b) 欄依 Bindings 第 5 節（context independence 與實際 model）。

## 7. Release gate（Bindings 第 5 節；release＝合併進 `main`，由 acceptor 進行，RB-1）

合併候選 commit 記為 M（S 加上只改 `docs/governance/records/` 的 commits）。合併前全部成立，結果與輸出記在 worklog：

| # | 條件 |
| --- | --- |
| G-1 | 本 work item 的 audit 已 closure，verdict PASS；沒有未解且未經合法處置的 blocking finding |
| G-2 | 在 M 上 `.venv/Scripts/python.exe -m pytest -q` 全數通過（V-6 第 3 點的數量條件），輸出與 M 的 SHA 記在 worklog |
| G-3 | `README.md` 的安裝與執行步驟沒有變動（本 work item 不改 README）；若有變動，實際跑過並記錄 |
| G-4 | `git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`；`git diff main..M` 中沒有金鑰字串（只記命中與否，不輸出值） |
| G-5 | B4 例外的範圍：`git diff --name-only 058b19e M -- src app tests pyproject.toml .streamlit` ⊆ 第 2.2 節；`git diff --quiet 058b19e M -- src pyproject.toml` exit 0；`git diff --quiet 3bccc55 M -- experiments` exit 0 |
| G-6 | Audit 之後的變更只在 record-only 路徑：`git diff --name-only S M` ⊆ `docs/governance/records/` |
| G-7 | C 集合的撤回演練成立（第 4.1 節），SHA 與 pytest 輸出在 worklog |
| G-8 | 合併方式是 merge commit（不 squash、不 rebase）；合併在 2026-12-20 之內（D-72），否則停在 B4 |

Work item 的完成不等於 release 的授權（治理 §5.2）。Push、PR 與合併由 acceptor 決定並執行，或由 acceptor 明確指示代為執行（D-68 的形式）。

## 8. Routing conditions（執行中）

- 需要修改第 2.2 節以外的檔案，或以清單外的方式修改清單內的檔案 → 停止該路徑，route 至 DA（boundary）。
- 第 2.2 節之外的既有測試失敗（含 PG-1 順序測試、`test_conf_integration.py`、`test_app_profile_upload.py`）→ 不改測試，route 至 DA；它可能表示 PG-1 或 AC-11 不成立。
- AC 在產品上無法達成（例如 Wide 的決策資訊不在首屏）→ 不得改寫 AC；在 Presentation Layer 內修正，無法修正時 route 至 DA。
- `st.html` 在 Streamlit 1.67.0 的行為與 PoC 不同、使 (a)–(g) 無法同時成立 → route 至 DA。
- 12/19 結束時判斷 12/20 前無法完成 G-1～G-8 → 回報 acceptor：依 D-72 停在 B4（不需要新的決定，D-72 已寫定）。

## 9. 受影響的 work items、evidence 與 tracked items

- **SPEC-APP**：v1 → v1.1（`derivation-spec-app.md` 第 14 節）。v1 的 phase acceptance 與 SIA 仍是 v1 的紀錄；v1.1 的獨立覆蓋是本 work item 的 audit（第 6.2 節第 8 項）。
- **G-RB／B4**：第 2.3 節。OC-1 不重開。
- **W-MVP-PLUS**：已結束；PoC 與 `checks.txt`、`layouts.json` 是 CR 的證據，不是實作的驗收（CR §6）。
- **交件準備**（handoff P15、P16 與 `docs/final/` 的各項）：合併之後，UI 操作說明（`docs/final/ui-guide/`）、README 的圖、PPT、示範操作稿（`docs/final/live-demo-script.md`）與報告用筆電上的演練，都要以 MVP+ 基線重做或確認；影片是否重拍由 acceptor 決定。
- **TI-MVP-HANDOVER**（新 tracked item；owner：派工者在合併後依 CR §7 第 6 步發起，範圍與檔案清單由 DA 以短 derivation 寫定；Lightweight；涉及 H-3，independent audit 必要）：最低要求——`DESIGN.md`、`README.md` 中以「程式基線 `058b19e`」描述現況的句子改為 MVP+ 基線並保留 B4 上的執行紀錄為歷史；`DESIGN.md` 的介面相關段落與 Change Log 記錄 MVP+（含 PG-2 的受限例外）；不得寫成在 MVP+ 基線上執行過正式入口或 README 的全新安裝（第 2.3 節）；實際投影的確認（D7、D11）。必須在繳交（RB-2）之前完成。若 C 被撤回，同樣依實際合併的狀態描述。
- **Observation（不處理）**：`docs/cr/CR-02-mvp-plus.md` 第 3 行的狀態列中有亂碼（列舉 `app/`、`tests/` 的地方各少了首字母並多出控制字元，看起來是反斜線跳脫把 `\a`、`\t` 轉成了控制字元），意思可以由上下文確定（src、app、tests），不影響本 record 的引用。是否修正由派工者決定；本 DA 不修改該檔。

## 10. 是否改變 accepted 語義；boundary；escalation；acceptor 問題

- **Accepted 語義**：本 record 不改變。產品介面的語義變更是 acceptor 已接受的 contract change（D-70～D-73，治理 §5.3 第 1 類，接受已成立）；本 record 只寫定 lane、範圍、驗證與 clarifications（第 2 類）。
- **Boundary：在 Outcome Contract（D-73＋CR-02 第二版）內。** 第 2.2 節的檔案都是 CR §5 Impact Analysis 或 D-73「對應的 tests/」所涵蓋；第 2.2 節中 CR 沒有逐一列名的三個測試檔（`test_app_product_entry.py`、`test_app_weather.py` 的 `== 8`，以及 `test_app_results.py` 的 `AUTHORIZED_LINES`）是 CR §5 已列出的「`test_app_page.py` 第 1291 行是必改」的機械後果：R-41-1 的釘選機制要求每一處對 `test_app_page.py` 的修改都在 `AUTHORIZED_LINES` 登記（CL-APP-22、CL-CONF-9、CL-CONF-11 的前例）。證據資料夾是 AC-12 要求的截圖與量測。
- **Escalation：沒有。** E-DA/D1 不成立：lane 的兩個選擇後果不同，但治理 §3.3、§3.6 與 Bindings 第 4 節足以裁決（第 1 節）；其餘判定由 CR、SPEC-APP、既有測試與前例裁決。E-DA/D2 不成立：本 DA 對這些問題沒有先前被推翻或爭議的決定。
- **給 acceptor 的問題：沒有。** D-19 不適用。保留給 acceptor 的動作照舊：push、PR、合併（RB-1）；繳交（RB-2）；任何支出（RB-4）；`data/` 的讀取（RB-7）。若 acceptor 希望在 MVP+ 基線上以正式入口實際規劃（第 2.3 節的 NOT RUN 項目），那需要 RB-4、RB-7 的授權與新的 work item，本 record 不要求。

## 11. 執行紀錄

- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md` 全文；治理本文 §1.1～§1.5、§2.1（表頭與 DA 列）、§2.4、§2.5、§3.1～§3.8、§4.1、§5.1～§5.4；`docs/cr/CR-02-mvp-plus.md` 全文；`decision-20261127-acceptor-authorizations.md` 第 9 節、第 10 節（D-20～D-32、D-66～D-73 的列）與 D-36～D-41、D-53 的列；W-MVP-PLUS worklog 全文；W-UI-REDESIGN-PROPOSAL worklog 第 1～60 行；`decision-20261205-g-rb.md` 全文；`decision-20261117-high-risk-categories.md` 全文；`derivation-spec-app.md` 第 1～60 行、第 134～282 行、第 455～556 行；`docs/ui/UI_CR01_DELTA.md` 第 1～60 行、第 370～471 行；`docs/handoff/HANDOFF-2026-12-06.md`；`app/mtc_app/page.py` 全文；`.streamlit/config.toml`；PoC 的 `.streamlit/config.toml`、`ridgeline.py`（第 100～307、415～464 行與匯入）、`app_mvp.py`（第 60～169 行）；`checks.txt`（以 Grep）；`tests/test_streamlit_theme.py` 全文；`tests/test_app_page.py`（第 270～314、1238～1314、1380～1423 行）；`tests/test_app_results.py`（第 1080～1179、1365～1476 行）；`tests/test_app_e2e.py`（第 190～249、1095～1134 行）；`tests/test_app_backend.py`（第 1030～1159 行）；`tests/test_app_product_entry.py`（第 724～737、780～804 行）；`tests/test_app_profile_upload.py`（第 830～841 行）；`tests/test_app_weather.py`（第 585～609 行）；`tests/test_conf_integration.py`（第 495～559、670～704 行）；以 Grep 讀 `DESIGN.md`、`README.md`、`app/mtc_app/`、`app/mtc_demo/cases.py`、`tests/` 的相關行。
- **沒有使用 shell**：Bash 工具被 harness 拒絕（set-up 超過 Windows 命令列長度）；沒有執行 git、pytest 或任何程式。CR 檔的 SHA-256、commit 之間的 diff 都沒有計算，由 Executor 與 gate 取得（第 0 節、第 7 節）。Commit `3bccc55` 與 `7770973` 的內容依派工時的 git 快照（commit 訊息），沒有獨立核對。
- **搜尋範圍的揭露**：一次 Grep 以 repo 根目錄為 path、以 glob `{tests/**,app/**,src/**}` 限定檔案（尋找 TX-APP-IDLE 等的舊文字）；回傳的結果只在 `app/`。這不符合「搜尋一律指定明確路徑」的寫法，照實記錄；之後每一次搜尋都指定明確路徑。沒有讀取、列出或搜尋 `data/` 的內容，沒有讀 `.env`。
- **修改的檔案**：本檔（新增）；`derivation-spec-app.md`（檔尾新增第 14 節，上文不改）；`docs/ui/UI_CR01_DELTA.md`（檔尾新增第 15 節，第 1～14 節不改）。沒有修改程式、測試、Bindings、`CLAUDE.md`、`AGENTS.md`、`docs/requirement/`、`prototype/`；沒有 stage 或 commit；沒有派工 subagent；沒有網路、API 或支出。本檔不含私有資料、座標、本機路徑或金鑰。

Decision: W-MVP-IMPL 是 Lightweight（語義已由 acceptor 在 D-70～D-73 接受，一個 execution unit）；B4 Freeze 的限定例外只涵蓋第 2.2 節的程式與測試檔（`visual.py`、`texts.py`、`results.py`、`page.py`、根目錄 `.streamlit/config.toml` 的 `[theme]`，以及列出的測試修改），`src/`、`pyproject.toml`、`experiments/` 不變；OC-1 與 B4 上的 AB 證據不重開、不移轉，正式入口在 MVP+ 基線上的實際規劃 NOT RUN；SPEC-APP v1.1 寫在 `derivation-spec-app.md` 第 14 節，UI 差異寫在 UI_CR01_DELTA 第 15 節；依 A／B／C 三個 commit 執行，Centered 是 commit B 的中間基線與 rollback 落點，C 集合須有撤回演練，合併用 merge commit；independent audit 必要（acceptor 要求，H-3、H-4 涉及），R1 範圍見第 6.2 節；release gate G-1～G-8，期限 2026-12-20（D-72）；TI-MVP-HANDOVER 在繳交前完成；不改變 accepted 語義；在 boundary 內；沒有 acceptor 問題；沒有 escalation。

## 12. Amendment 1（2026-12-12）：commit B 的測試裁決

| 欄位 | 內容 |
| --- | --- |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者核對並記錄） |
| 觸發 | Executor 依第 8 節第 2 項 route（worklog `20261212-mvp-impl.md` 第 6、10 節，狀態 BLOCKED，required authority = DA）：commit B 的完整 pytest 8 failed，全部是第 2.2 節清單以外的既有斷言（F-1：1 個；F-2：6 個 parametrize；F-3：1 個） |
| 依據的 subject | branch `cr02-mvp-plus-impl` 的 commit A `3d1af2b`；B 的未提交變更以 scratchpad 的 `stage-B-final/` 副本閱讀（`results.py` 的 `infeasible` 路徑與 RS-4 接線）；`app/mtc_app/visual.py` 第 394～519 行；`tests/test_app_results.py` 第 197～250、586～592、857～908 行；`tests/test_conf_integration.py` 第 92～94、524～569、663～665 行；`tests/test_app_visual.py` 第 335～369 行 |
| 效力 | **修訂第 2.2 節的允許清單**（第 12.3 節）。與第 2.2 節衝突時以本節為準；第 2.2 節的其他列、第 5、6、7、8 節照舊 |

### 12.1 F-1：`test_ac5_rs7_infeasible_trip_result` 第 591 行（RS-7 的順序）

**事實。** 既有斷言是「`items[1]` 是原因摘要，`items[2]` 緊接著是 TX-APP-INF-POINTER」。SPEC-APP v1.1 §14.4 第 3 點（＝acceptor 接受的 CR §4.4 第 3 點）規定 `infeasible` 的 Trip Result 是「原因摘要之後加上 `render_departure_clock` 與 `render_daylight_window`，再接 TX-APP-INF-POINTER」。B 的 `results.py` 照此實作。兩者直接矛盾：依 accepted Spec 實作，這個斷言就必然失敗。這不是實作錯誤，也不是 D12 的後果；第 2.2 節漏列了這個 accepted 位置變更的機械後果。

**裁決：採用 Executor 的提議（更嚴的順序斷言），條件如下。** 第 591 行改為一組斷言，逐一成立：

1. `items[1] == ("Error", report["summary"])`（不變）。
2. `items[2]` 的 kind 是 `"Html"`，本體等於 `visual.STYLE + visual.departure_clock(result)`（以 `leaves` 相同的 `plain` 正規化比較）。
3. `items[3]` 的 kind 是 `"Html"`，本體等於 `visual.STYLE + visual.daylight_window(result)`（同上）。
4. `visual.departure_clock(result)` 與 `visual.daylight_window(result)` 都不是空字串（`replan-infeasible` 有代表候選，CL-MVP-3 的「不畫」不適用）。
5. `items[4] == ("Caption", T.TX_APP_INF_POINTER)`。

第 590 行（badge）與第 592 行（Subheader 清單）不改。

**為什麼不弱化 RS-7 的順序意圖。**
- 原斷言固定的三件事都保留：badge 在第一、原因摘要在第二、TX-APP-INF-POINTER 在原因摘要之後且只隔著規格指定的元素。
- 新斷言把 `items[0]`～`items[4]` 全部固定，任何規格外的元素插入其間都會失敗。原斷言只固定 `items[0]`～`items[2]`，所以新斷言固定的範圍更大。
- 中間兩個元素以完整本體比對，證明它們恰好是 Departure Clock 與 Daylight Window，而且順序正確。
- 本體的「內容正確」不由此測試證明：預期值取自 `visual` 本身，所以這兩項只證明身分與位置。內容正確由 `tests/test_app_visual.py` 的 AC-1～AC-4、AC-13 證明（commit A）。
- AC-11（「原有的……文字與順序不變」）指原生元素之間的相對順序，仍成立；CR AC-11 不改。

### 12.2 F-2、F-3：每一個 `HH:MM` 都要追到 PlanResult 的欄位（NFR1；SPEC-APP APP-3 AC(11)）

**事實。** TX-VIS-DAY「DAYLIGHT WINDOW・放大 {from}–{to}」（SPEC-APP v1.1 §14.6＝CR §4.6，accepted）的兩個界線，依 CR AC-4（accepted）由資料計算：15 分鐘格、前後各留 15 分鐘，並涵蓋圖中畫出的每個時間。

- 界線不一定等於某個欄位的值（例如 S-01 的 `17:15`）。
- 它們出現在外層 HTML 的標題 `<p class="rg-k">` 中（`visual.py` 第 517～518 行）。AppTest 的 `Html` 本體會進入 `area_strings`，所以這兩個既有測試會掃到這兩個時間。
- 圖片內 SVG 的文字是 base64，不在這個掃描內。SVG 的資料標籤由 AC-1（`data-src`）另外證明。
- 外層 HTML 中其他的 `HH:MM` 都等於欄位，所以 Executor 回報的失敗只有這兩個界線：
  - Departure Clock 的說明與 `alt` 是第一個與最後一個候選、推薦或代表候選、時間限制；
  - Daylight Window 的 `alt` 是出發、典型抵達、保守抵達、時間限制；
  - Mission Validation 的標題是出發時間。

**選項評估。**
- **(b) 不採用。** 把 TX-VIS-DAY 改成不顯示界線，等於改寫 acceptor 接受的 CR §4.6 文字，而且讓 AC-4 要求的「放大區間由資料計算」在畫面上無法辨認。這是 contract change（治理 §5.3 第 1 類），超出 DA 的權限，必須由 acceptor 決定。本裁決不需要它，所以不 route。
- **(c)** 把界線加進全域的允許集合：會讓任何位置出現的同一個時間都通過，是真正的放寬，不採用。
- **(a) 採用，並限縮如下。**

**裁決（CL-MVP-7，寫入 SPEC-APP v1.1 §14.11）。** NFR1／APP-3 AC(11) 的「畫面上每一個時間都可以追到 PlanResult 的欄位」，對 Daylight Window 標題中的兩個放大界線，以「依 AC-4 的規則由欄位決定性地計算」作為追溯。測試要逐值重算這兩個界線，而且只對該標題的確切字串適用。其他任何位置的 `HH:MM` 照舊必須等於欄位的格式化值。這是在兩個都已接受的條文（NFR1 與 TX-VIS-DAY／AC-4）之間寫定讀法（治理 §5.3 第 2 類），不改變 accepted 語義。

**兩個測試的修改（確切規則）。**

1. **新的 helper**：在 `tests/test_app_results.py` 的 `allowed()` 附近新增一個模組層級函式（名稱由 Executor 取，例如 `expected_daylight_title(result) -> tuple[str, int]`），回傳預期的標題字串與預期出現次數 `n`。規則如下：
   - **顯示的候選**：`recommended_plan_id` 不是 `None` 時是推薦候選；否則是 `infeasibility_report.representative` 對應的候選；兩者都沒有時，`n = 0`。
   - **畫出的候選**：顯示的候選，加上最後一輪中排在前面的至多 3 個其他候選。它們要有 `eta_safe_end`，而且規則 1 的結果是 FAIL。
   - **起點 `z0`**：畫出的候選中最早的 `departure_time`，向下取到 15 分鐘格，再減 15 分鐘。
   - **終點 `z1`**：下列時間中最晚的一個，向上取到 15 分鐘格，再加 15 分鐘：畫出的候選的 `eta_typ_end`、`eta_safe_end`（非空者），顯示的候選的 `time_limit`，以及 `adopted_conditions.latest_arrival`（非空者）。這些都沒有時，改用出發時間。
   - **標題**：`T.TX_VIS_DAY.format(**{"from": fmt_time(z0), "to": fmt_time(z1)})`。有顯示的候選時 `n = 1`。
   - **獨立性**：這個 helper 不得匯入或呼叫 `mtc_app.visual` 的任何名稱，也不得匯入 `tests/test_app_visual.py`。它要在本檔自行實作，規則與 commit A 的 `test_app_visual.expected_lens` 相同。
2. **`tests/test_app_results.py::test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field`**：在 `strings = area_strings(at)` 之後、`HH:MM` 的迴圈之前，加入下列步驟：
   - `prefix` 是 TX-VIS-DAY 在 `{from}` 之前的固定部分，從 `T.TX_VIS_DAY` 取得，不另外抄寫。
   - 斷言 `strings.count(prefix) == strings.count(title) == n`。這保證畫面上沒有其他界線的 Daylight Window 標題；在 `evaluation-failed`、`not-in-gazetteer` 也證明沒有 Daylight Window（CL-MVP-4）。
   - `n == 1` 時，以 `strings = strings.replace(title, "")` 只移除該確切字串。
   - 其後的所有迴圈與斷言一字不改。8 個 parametrize 不增不減。
3. **`tests/test_conf_integration.py::check_ac6_every_number_traces_to_the_result`**：在 `FIXED_TOKEN_CONSTANTS` 迴圈（第 557～559 行）之後、`found = 0` 之前，以 `TAR.<helper>(result)` 加入與第 2 點相同的三個步驟（計數斷言、移除確切字串）。
   - 此情境有推薦候選（第 570 行），所以 `n` 必須是 1。
   - `FIXED_TOKEN_CONSTANTS` 維持空的，不把標題放進去，因為它是由 PlanResult 格式化的，不符合該表的定義。
   - 本檔其他任何地方不改。

**為什麼不弱化 NFR1 的回歸意圖。**
- 唯一新增可接受的時間只有兩個：accepted 規格（TX-VIS-DAY、AC-4）要求顯示的兩個界線。它們只在一個確切字串中、只出現預期的次數，而且測試由欄位獨立重算出完全相同的值。
- 寫死或算錯的界線會失敗：例如 CR F-4 的 `16:30–17:30`、不在 15 分鐘格的值、未涵蓋畫出時間的區間。
- 任何其他位置的非欄位時間照舊失敗，包括同一個 Html 本體中的 `alt` 與說明。
- 新增的計數斷言是原測試沒有的檢查：沒有顯示候選的畫面不得出現 Daylight Window。
- 百分比、公里、卡片、候選表的檢查一字不改。

### 12.3 第 2.2 節允許清單的修訂

**測試**（在第 2.2 節「測試」表追加；其他列不變）：

| 檔案 | Commit | 允許的修改 |
| --- | --- | --- |
| `tests/test_app_results.py` | B（追加） | (i) `test_ac5_rs7_infeasible_trip_result`：只改第 591 行，改為第 12.1 節的五項斷言。需要時在檔首匯入 `mtc_app.visual`，寫成 `import mtc_app.visual as V`，與既有的 `import mtc_app.results as R` 同一形式。(ii) 第 12.2 節第 1 點的 helper。(iii) `test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field`：只加第 12.2 節第 2 點的步驟。第 2.2 節原列的 B、C 部分不變 |
| `tests/test_conf_integration.py` | B（新增列） | 只在 `check_ac6_every_number_traces_to_the_result` 加入第 12.2 節第 3 點的步驟。本檔其他任何地方不改，包括 `FIXED_TOKEN_CONSTANTS`、其他 check 函式、fixture 與 parametrize |

**SPEC-APP**：`derivation-spec-app.md` 檔尾新增 §14.11（CL-MVP-7），內容同第 12.2 節的裁決；§14.1～§14.10 不改。`docs/ui/UI_CR01_DELTA.md` 第 15 節不需要修改：界面差異沒有變，文字也沒有變。

**照舊適用。**
- V-6：在 worklog 第 5.2 節寫出每一處修改的前後，並寫出「等價或更嚴」的理由。內容是本節的理由，或 Executor 自己的核對。
- 不刪除、不跳過、不放寬其他任何斷言。
- B 的完整 pytest 必須 0 failed、0 error；passed 不少於 commit A 的 17501。
- 套用本裁決後若還有清單外的失敗，包括 C 之後的 Wide 版本，照第 8 節再 route，不自行擴大本節。

### 12.4 對其他部分的影響

- **R1 範圍**（第 6.2 節追加第 10 項）：Reviewer 要逐項核對第 12.1、12.2 節的修改，確認它們與本節的規則一致：
  - helper 沒有匯入 `mtc_app.visual`；
  - 計數斷言存在；
  - 只移除確切字串；
  - 其他斷言沒有改動。
- **Release gate G-5**：允許的檔案集合依第 12.3 節，增加 `tests/test_conf_integration.py`。
- **CR、AC**：AC-1～AC-13 不改。CR §4.4、§4.6 的位置與文字不改。
- **時程（第 4.2 節）**：仍然成立。本裁決在 2026-12-12 作成，B 的上限是 12/15，剩下的工作只是套用 stash 或 scratchpad 的 B 檔案，再加上第 12.3 節的兩個測試修改與一次完整 pytest。C ≤ 12/16、R1 ≤ 12/18、gate ≤ 12/19 與 D-72 的 12/20 都不變。
- **Accepted 語義**：不改變。F-1 依 accepted 的 §14.4 調整測試；F-2、F-3 是兩個 accepted 條文之間的讀法（第 2 類）。
- **Boundary**：在 Outcome Contract 內。D-73 授權「對應的 tests/」，CR §7 第 3 步是「依第 5 節調整既有測試」。修改只是 accepted 介面變更的機械後果，而且符合 D-73「不得弱化既有 AC 與回歸測試」（第 12.1、12.2 節的理由）。
- **Escalation**：E-DA/D1 不成立。選項 (a)、(b) 的後果不同，但 accepted 的 CR 文字、AC-4 與治理 §5.3 足以裁決：(b) 屬 acceptor，(a) 在 boundary 內。E-DA/D2 不成立。
- **給 acceptor 的問題**：沒有。

### 12.5 執行紀錄

- **讀過**：
  - Bindings 第 1～3.6 節；
  - 本 record 全文；
  - `derivation-spec-app.md` §14 全文；
  - CR 第 4、5、6 節；
  - `UI_CR01_DELTA.md` 第 15 節中與 Daylight Window 相關的行（Grep）；
  - W-MVP-IMPL worklog 全文；
  - 「依據的 subject」欄列出的程式與測試行；
  - `DESIGN.md` 的 NFR1 列（Grep）；
  - `derivation-spec-app.md` 中 APP-3 AC(11) 的文字（Grep）。
- **沒有執行任何程式**：Bash 工具被 harness 拒絕（set-up 超過 Windows 命令列長度）。所以沒有執行 pytest，也沒有核對 stash；失敗的原因以閱讀程式碼核對 Executor 的回報，兩者一致。
- **沒有存取的位置**：沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`；每次搜尋都指定明確路徑。
- **修改的檔案**：
  - 本檔（追加本節）；
  - `derivation-spec-app.md`（檔尾追加 §14.11）。

  沒有修改程式、測試或其他檔案，沒有 stage 或 commit，沒有派工 subagent。

Decision（Amendment 1）：
- **F-1**：`test_ac5_rs7_infeasible_trip_result` 第 591 行改為固定 `items[1]`～`items[4]` 的更嚴順序斷言：摘要、Departure Clock、Daylight Window、TX-APP-INF-POINTER。
- **F-2、F-3**：採用 (a)，並限縮如下。只有 Daylight Window 標題的確切字串可以含兩個由欄位依 AC-4 獨立重算的界線，而且要以計數斷言固定出現次數；其他 `HH:MM` 照舊必須是欄位。修改的位置是 `test_app_results.py` 的 helper 與 NFR1 測試，以及 `test_conf_integration.py::check_ac6_…`。
- **(b) 不採用**：會改寫 accepted 文字，屬 acceptor。
- **第 2.2 節**依第 12.3 節修訂；SPEC-APP 新增 CL-MVP-7（§14.11）。
- 不改變 accepted 語義；在 boundary 內；第 4.2 節的時程成立；沒有 acceptor 問題；沒有 escalation。

## 13. Amendment 2（2026-12-13）：NFR1 百分比掃描與 `<style>` 區塊

| 欄位 | 內容 |
| --- | --- |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者核對並記錄） |
| 觸發 | Executor 第二次 route（worklog 第 11.4、12 節，BLOCKED，required authority = DA）。套用 Amendment 1 之後還有 7 個失敗，原因只有一個。失敗的是 `test_app_results.py::test_ac11_nfr1_…` 的 6 個 parametrize，以及 `test_conf_integration.py::test_sconf_ac2_…`（第 569 行）。它們都失敗在百分比迴圈，第 12.2 節要求這個迴圈一字不改 |
| 依據的 subject | HEAD `5c58394`（A `3d1af2b` 加上 Amendment 1）；B 以 scratchpad 的 `stage-B2/` 副本閱讀（`results.py`、`test_app_results.py`、`test_conf_integration.py`）；`pytest-B2-full.txt` 的失敗摘要（第 268～511、519～526 行）；`nfr1_all.py`；`app/mtc_app/visual.py` 全文；`app/mtc_app/texts.py` 的 TX-VIS-\*；`tests/test_conf_integration.py` 第 480～672 行；`tests/test_app_e2e.py`、`tests/test_app_product_entry.py` 的 `check_wording` |
| 效力 | 修訂第 2.2 節（經第 12.3 節修訂）的允許清單，見第 13.4 節。第 12 節的其他內容照舊 |

### 13.1 事實與本 DA 前一次的疏漏

- 百分比迴圈 `(?<![\d.])(\d+(?:\.\d+)?)%` 掃的是 `area_strings`。AppTest 的每個 `Html` 本體都以 `visual.STYLE` 開頭（`_show` 輸出 `STYLE + body`），所以掃描也讀到 `visual.py` 第 80～126 行這段固定 CSS 裡的 `100%` 與 `45%`。
- 被擋下的值依案例而不同（`100` 或 `45`），因為某些案例剛好有值為 100 的 `*_pct` 欄位。失敗摘要的 7 個 `AssertionError` 都是 `100` 或 `45`，與 STYLE 的內容相符。
- **本 DA 的疏漏**：第 12.2 節寫「Executor 回報的失敗只有這兩個界線」。我當時讀過 STYLE，卻沒有對它套用百分比的掃描規則，所以沒有看出這個原因。第 12.2 節關於 `HH:MM` 的陳述仍然正確，但「只有這個原因」是錯的。之後的裁決都要逐一對照受影響測試中**每一個**迴圈，不只對照第一個失敗的斷言（第 13.3 節照此執行）。

### 13.2 裁決：採用 (a) 的嚴格寫法（CL-MVP-8）

**NFR1 與 APP-3 AC(11) 的讀法**：「畫面上」的範圍包括 `st.html` 本體中讀者看得到的文字、`alt`、標題與說明。它不包括 `visual.STYLE` 這段固定的樣式表：樣式表不顯示，不由 PlanResult 產生，在每個頁面上都相同。這是治理 §5.3 第 2 類的讀法，不改變 accepted 語義，寫入 SPEC-APP v1.1 §14.12。

**兩個 NFR1 檢查的修改**（第 12.2 節第 2、3 點的步驟之後、`found = 0` 或 `HH:MM` 迴圈之前，各加入下列步驟）：

1. 取出掃描範圍內的 `Html` 節點：
   - `test_app_results.py`：`walk(at._tree)` 中 kind 為 `"Html"` 的節點；
   - `test_conf_integration.py`：`inside` 中 kind 為 `"Html"` 的節點。
2. 斷言每個這樣的節點：本體以 `V.STYLE` 開頭，而且本體中 `"<style"` 恰好出現一次。這表示除了 STYLE 之外沒有其他外層 `<style>` 區塊；SVG 內的樣式在 base64 內，不算在內。
   - `test_app_results.py` 用 Amendment 1 已匯入的 `V`。
   - `test_conf_integration.py` 用 `TAR.V.STYLE`，不新增匯入。
3. 斷言 `strings.count(V.STYLE) == len(Html 節點)`，再以 `strings = strings.replace(V.STYLE, "")` 只移除這段確切的常數。
4. 其後的 `HH:MM`、百分比、公里迴圈，以及卡片、候選表等斷言**一字不改**。parametrize 不變。

**不採用正則移除 `<style>…</style>`**：正則會把任何外層樣式區塊都移除，包括將來可能被加進去、含資料值的區塊。確切常數的寫法只移除 STYLE，而且有計數與「沒有第二個 `<style>`」兩個斷言。

**(b) 不採用**：把 CSS 改成不用百分比，是為了配合文字掃描去改 A 層的版面。這會讓 AC-12 的量測與 PoC 的版面基線失效；CR 第 3 節的 art direction 已被接受，D-73 也禁止新的版面探索。這樣做沒有任何驗收上的收益。

**為什麼不弱化 NFR1 的回歸意圖**：
- 移除的只是一段原始碼裡的固定常數。它的內容不隨 PlanResult 改變，所以不可能藏住任何由結果產生的數值。
- STYLE 的內容另外由 AC-6／PG-2 (c)(d) 的測試約束（`test_app_visual.py`，commit A）。
- 外層 HTML 的其他部分照舊受三個迴圈掃描：標題、說明、`alt`、矩陣的 `data-dep`、內嵌的 `style="grid-template-columns:…"`。
- 新增的兩個斷言是原測試沒有的：每個 `Html` 本體以 STYLE 開頭，而且沒有第二個樣式區塊。
- 百分比迴圈仍然檢查畫面上每一個百分比，例如降雨機率與保留油量。

### 13.3 第三個原因的排查（回應派工者的第 1 項要求）

**限制**：Bash 工具仍然被 harness 拒絕，我沒有執行任何測試。以下是靜態分析，**NOT VERIFIED by execution**；Executor 套用後的執行結果才是證據。

這兩個測試在百分比迴圈就失敗了，所以下列斷言在 B 上**還沒有執行過**。我逐一對照 `visual.py` 的實際輸出結構，判定如下：

| 測試 | 尚未執行的斷言 | 判定與理由 |
| --- | --- | --- |
| `test_ac11_nfr1_…`（8 個案例） | 公里迴圈 | 不受影響。TX-VIS-\* 沒有「公里」，STYLE 也沒有；base64 只含 ASCII，不可能出現「公里」 |
| 同上 | Metric 迴圈（`leaves(at._tree)` 的 `Metric`） | 不受影響。卡片仍是原生 `st.metric`，值不變，只是放進 `st.columns`；`leaves` 會走進 `Column` |
| 同上 | Dataframe 迴圈 | 不受影響。`visual` 不產生 Dataframe |
| `check_ac6_…`（第 570 行之後） | 卡片、候選表、天氣表的計數與逐格比對 | 不受影響（同上）。第 594 行的表格計數不包含 `Html` |
| `test_sconf_ac2_…` | `check_ac7_the_sources_on_the_screen` | 不受影響。在 `stage-B2/results.py` 中，`LABEL_CITATIONS` 的 Markdown 在 `render_explanation` 裡，下一個元素仍是 Markdown 清單（第 325～331 行）；`Html` 只插在路線摘要之前（第 366 行） |
| 同上 | `check_ac9_wording_and_key`（`page_strings` 的每一行，用 `APE.check_wording`） | 判定不受影響，但這是唯一不能完全以結構排除的一項，見下方說明 |
| 同上 | AC(10)：socketpair、`check_opens`、`repo_files_opened` | 不受影響。`visual` 不開檔，也不建立連線（PG-2 (f)；AC-7 的測試） |

**`check_ac9_wording_and_key` 的說明**：
- 要禁止的詞中，可能出現在 base64 裡的只有 ASCII 的 `P90`；中文詞與含空白的詞都不可能出現在 base64 中。
- 依 base64 的位元對應，「P90」在四種對齊下解碼後分別需要下列位元組：
  - `0x3F 0xDD`：0xDD 是 U+0740–U+077F（敘利亞文）的 UTF-8 起始位元組，不在本模組的 SVG 中；
  - `0xFF`：在 UTF-8 中不合法；
  - `0xFD`：在 UTF-8 中不合法；
  - `0xF7`：在 UTF-8 中不合法。
- 本模組的 SVG 是 ASCII 加上中文的 UTF-8，所以不可能產生這些位元組。
- `P.FAKE_KEY` 不在 `visual` 的輸入中。
- 「一週」是中文，不可能出現在 base64 中。

**其他檔案**：Executor 回報其他測試都已通過，包括 `test_app_e2e.py` 的 `check_demo_frame` 對各示範頁面的用語與位置檢查。

**我的結論**：套用本節之後，兩個 NFR1 檢查的三個迴圈應該不會再擋下任何值：
- `HH:MM`：只剩欄位（Executor 的 `nfr1_all.py` 已逐一收集確認）；
- 百分比：STYLE 以外的外層 HTML 沒有 `%`；
- 公里：沒有。

**給 Executor 的要求（避免第三次 BLOCKED）**：

1. 先以 collect-all 的方式（例如延伸 `nfr1_all.py`）在 8 個案例收集 `HH:MM`、百分比、公里三類違規，確認都是空集合。
2. 再完整執行 `tests/test_app_results.py` 與 `tests/test_conf_integration.py` 兩個檔，使 `check_ac6` 之後的 `check_ac7`、`check_ac9` 與 AC(10) 都在 B 上實際執行。
3. 最後執行完整 pytest。
4. 結果與本表不符時，照第 8 節 route，不自行擴大修改。

### 13.4 第 2.2 節允許清單的修訂（接第 12.3 節）

| 檔案 | Commit | 允許的修改 |
| --- | --- | --- |
| `tests/test_app_results.py` | B（追加） | 只在 `test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field` 中，緊接第 12.2 節第 2 點的步驟之後，加入第 13.2 節的步驟 1～3。不新增匯入 |
| `tests/test_conf_integration.py` | B（追加） | 只在 `check_ac6_every_number_traces_to_the_result` 中，緊接第 12.2 節第 3 點的步驟之後，加入第 13.2 節的步驟 1～3。用 `TAR.V.STYLE`；匯入與本檔其他地方不改 |
| `app/mtc_app/visual.py` | **A-fix**（獨立的 commit，回應派工者的第 2 項要求） | 只改 `daylight_window` 的 docstring，使它與程式行為一致：除了推薦或代表候選之外，也畫出最後一輪中至多 3 個有保守抵達、而且規則 1 FAIL 的其他候選，不論推薦或代表候選都一樣。不改任何程式碼、常數或其他 docstring |

**docstring 修正的規則**：
- **單獨成為一個 commit**，標為 A-fix（第 4.1 節：每個 commit 只含它那一層的變更；`visual.py` 屬 A 層）。它不混入 B。
- 建議放在 B **之前**，直接疊在 `5c58394` 上，讓 B 的完整 pytest 同時涵蓋這次修改。它不影響 C 集合的撤回演練，因為 C 不動 `visual.py`。
- 新 docstring 用英文，不得含任何 FORBIDDEN_WORDING。既有的模組字串掃描會讀 docstring。
- 以 LF 提交，`assert_committed_lf` 會檢查。
- 該 commit 的 diff 只能有這段 docstring 的行。Reviewer 在 R1 核對這一點（第 6.2 節第 7 項的分層核對）。
- 目前畫出其他 FAIL 候選的行為就是 CR 與 PoC 的行為，本裁決不改變它。這個行為是否符合 H-4（不誤導），照常屬 R1 的範圍（第 6.2 節第 6 項）。

照舊適用：
- V-6：worklog 寫出每一處修改的前後與理由。
- B 的完整 pytest 必須 0 failed、0 error，passed 不少於 17501。
- 第 8 節的 routing。

### 13.5 影響

- **R1 範圍**（第 6.2 節第 10 項追加）：核對第 13.2 節的步驟是否照寫，包括只移除 `V.STYLE`、計數斷言、「沒有第二個 `<style>`」斷言。也核對 A-fix commit 只動 docstring。
- **G-5**：檔案集合不變，因為 `visual.py`、兩個測試檔都已在清單內。
- **CR、AC**：AC-1～AC-13 與 CR 文字不改；TX-VIS-\* 與 STYLE 都不改。
- **時程（第 4.2 節）**：仍然成立。B 的上限是 12/15，剩下的是兩處三行左右的測試修改、一個 docstring commit 與驗證；C、R1、gate 與 D-72 的 12/20 不變。
- **Accepted 語義**：不改變（CL-MVP-8 是第 2 類的讀法）。
- **Boundary**：在 Outcome Contract 內，理由同第 12.4 節。
- **Escalation**：沒有。
  - E-DA/D1 不成立：現有證據足以裁決，(b) 沒有驗收上的收益，而且違反 D-73。
  - E-DA/D2 不成立：我先前的陳述被 Executor 的執行證據補正，但沒有被 FA ruling 或 Reviewer finding 推翻。被補正的是事實的完整性，不是第 12 節的裁決本身；第 12 節的裁決仍然有效。
- **給 acceptor 的問題**：沒有。

### 13.6 執行紀錄

- **讀過**：
  - worklog 第 11、12 節；
  - `nfr1_all.py`、`where_pct.py`；
  - `pytest-B2-full.txt`（以 Grep 讀失敗摘要）；
  - `stage-B2/results.py` 第 315～374 行，以及以 Grep 讀的 `visual` 呼叫位置；
  - `stage-B2/test_conf_integration.py` 第 555～644 行；
  - `visual.py` 全文；
  - `texts.py` 的 TX-VIS-\*；
  - `tests/test_conf_integration.py` 第 46～75、480～523 行；
  - `tests/app_support.py` 的 `page_strings`；
  - 各測試檔的 `check_wording` 與 `FORBIDDEN_WORDING`（Grep）；
  - 本 record 第 12 節。
- **沒有執行任何程式**：Bash 被 harness 拒絕。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`；每次搜尋都指定明確路徑。
- **修改的檔案**：
  - 本檔（追加本節）；
  - `derivation-spec-app.md`（檔尾追加 §14.12）。

  沒有修改程式、測試或其他檔案；沒有 stage、commit、stash 或 checkout；沒有派工 subagent。

Decision（Amendment 2）：
- **7 個失敗的處理**：7 個失敗都是 NFR1 的百分比迴圈讀到 `visual.STYLE` 的 CSS。採用 (a) 的嚴格寫法：兩個 NFR1 檢查先斷言每個 `Html` 本體以 `V.STYLE` 開頭、沒有第二個 `<style>`、STYLE 的出現次數等於 `Html` 節點數，再只移除這段確切常數；三個迴圈與其餘斷言一字不改。
- **(b) 不採用**：會改動已接受的版面，並使 AC-12 的量測失效。
- **SPEC-APP**：新增 CL-MVP-8（§14.12）。
- **第三原因的排查**：以靜態分析判定沒有其他原因（NOT VERIFIED by execution）。Executor 要先 collect-all，再完整執行兩個測試檔。
- **docstring 修正**：允許，作為只動該 docstring 的獨立 A-fix commit，建議放在 B 之前。
- 不改變 accepted 語義；在 boundary 內；時程成立；沒有 acceptor 問題；沒有 escalation。

## 14. Amendment 3（2026-12-13）：S 的定義（第 6、7 節）

| 欄位 | 內容 |
| --- | --- |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者核對並記錄） |
| 觸發 | R2 record `20261212-mvp-impl-c1-r2.md` 的 routing signal「G-6 的 S 與 `ac9eaed`」，由派工者轉來；另有同一 record 的 F-6（Low，non-blocking） |
| 事實 | 程式的最後一個 commit 是 C `d211fa2`。`ac9eaed`（目前的 HEAD）只新增 `docs/cr/CR-02-mvp-plus-impl/` 的證據與 worklog（R2 證據 `20`）。R1、R2 審查的都是 `ac9eaed` 的樹，R1 第 9 項就是這個證據資料夾 |

### 14.1 裁決

第 6、7 節的 **S** 指**受審 subject**：讓本 work item 的 audit 以 PASS closure 的那一輪（含 Alternate）實際審查的 commit。依目前的紀錄，那是 `ac9eaed`。如果之後因修正而產生新的 commit，並由新的一輪審查，S 就改為那一輪審查的 commit。

我另外把程式的最後一個 commit 稱為 **S_code**，目前是 `d211fa2`。它只在需要指名「C 集合的最後一個 commit」時使用（第 4.1 節的撤回演練、第 6.1 節的 rollback 落點）。

**理由**：G-6 的意圖是「audit 之後只允許 record-only 的變更」。證據資料夾是 audit 的審查對象，不是 audit 之後才出現的變更。把 S 定成 `d211fa2`，會讓 G-6 把已受審的證據誤判為未受審的變更；這不符合 G-6 的意圖，也沒有任何好處。

**為了不放寬，附加一個條件 G-6a**：在 M 上執行 `git diff --name-only S_code S`，結果必須 ⊆ `docs/cr/CR-02-mvp-plus-impl/` ∪ `docs/governance/records/`。這保證 S 與 S_code 的程式相同。R2 的證據 `20` 已顯示 `d211fa2..ac9eaed` 符合這個條件；gate 時仍要對最終的 S 重新執行一次。

### 14.2 各處的讀法

| 位置 | 讀法 |
| --- | --- |
| §6.1「Subject：最終 subject S（含 C 集合的最後一個 commit）」 | S＝受審 subject，它包含 S_code |
| §6.2 第 1、3 項 | 用 S。依 G-6a，用 S_code 得到的程式結果相同；R1、R2 以 `d211fa2` 取得的 diff 證據仍然有效 |
| §7 M 的定義、G-2、G-5、G-6 | M＝S 加上只改 `docs/governance/records/` 的 commits。G-6 是 `git diff --name-only S M` ⊆ `docs/governance/records/`，S 是受審 subject。G-2、G-5 照原文在 M 上執行 |
| §4.1、G-7 的 C 集合 | 不變。C 集合是 commit C 與全部 C-fix，其中最後一個就是 S_code |

### 14.3 F-6

- `experiments/` 的比對基準照 G-5 原文：在 M 上執行 `git diff --quiet 3bccc55 M -- experiments`。
- 派工者已有 `git diff --quiet 3bccc55 ac9eaed -- experiments` 的結果，exit 0。只要 G-6 成立，M 相對 `ac9eaed` 就只多了 records，所以 `experiments/` 的結果相同。
- 不需要其他動作。G-5 照常在最終的 M 上執行一次，記入 worklog。

### 14.4 影響與其他

- 不改變 accepted 語義；不改任何 AC、驗證項目或 gate 條件的嚴格度；G-6a 是新增的條件。
- 在 boundary 內；沒有 acceptor 問題；沒有 escalation。
- 第 4.2 節的時程不受影響。
- 本裁決不評論 Alternate Review。我沒有讀它，它仍在進行。
- **讀過**：R2 record 第 1～60、150～184 行（含 Grep）；worklog 第 18 節；本 record 第 4.1、6、7、12、13 節。
- **沒有存取的位置**：沒有執行任何指令。沒有讀取 `data/`、`.env` 或 Alternate Review。
- **修改的檔案**：只有本檔（追加本節），沒有 commit。

Decision（Amendment 3）：
- **S 的定義**：第 6、7 節的 S 是受審 subject，也就是以 PASS closure 的那一輪 audit 實際審查的 commit，目前是 `ac9eaed`。S_code（目前是 `d211fa2`）只用來指名 C 集合的最後一個 commit。
- **G-6**：以 S＝受審 subject 判定，並新增 G-6a：`git diff --name-only S_code S` ⊆ `docs/cr/CR-02-mvp-plus-impl/` ∪ `docs/governance/records/`。
- **F-6**：照 G-5 原文在 M 上執行，不需要其他動作。
- 不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。
