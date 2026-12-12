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
