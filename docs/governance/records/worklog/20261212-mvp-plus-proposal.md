# Worklog — W-MVP-PLUS：CR-02 MVP+ 的 Spec Delta、Impact Analysis、Acceptance Criteria、Implementation Plan 與完整頁面 PoC

| 欄位 | 內容 |
| --- | --- |
| Work item | W-MVP-PLUS |
| Lane | Lightweight（Bindings 第 4 節）；產出是提案文件、獨立 PoC 與截圖，不是實作 |
| 高風險類別 | 無（文件與獨立 PoC；不改產品程式；只執行示範後端與合成資料） |
| 狀態 | **完成：Project Owner Final Approval（ACCEPTED）；Production Implementation 已批准，另開 work item**（第 10 節） |
| 起點（基線） | 本機分支 `record-pr101-merge` 的 `1753857`（沒有 push） |
| 日期 | 2026-12-12（`+08:00`） |

## 1. Contract reference

- **Project Owner 的裁決**（2026-12-12，對 `docs/cr/CR-02-art-direction.md` 的 D4–D8）：
  - D4：採用 A Ridgeline，整合 C 的 Validation Matrix。
  - D5：受限例外，只有指定的 Presentation Module 可以用 `st.html` 與 SVG data URI。
  - D6：顯示的值直接取自 PlanResult 與 Evidence。
  - D7：確認低對比環境的可讀性。
  - D8：先調整 MVP 範圍（七項），不直接實作。
- **六項待處理問題**：
  1. 時鐘的範圍與 `aria-label`。
  2. 放大區間由資料決定。
  3. 餘裕與顯示精度。
  4. SVG 與文字一致。
  5. 避免資訊重複。
  6. 測試例外只限指定模組。
- **交付物**：
  - CR-02、Spec Delta、Impact Analysis、Acceptance Criteria、Implementation Plan 的更新。
  - Initial Page、S-01、S-06 的完整 Streamlit PoC 截圖。
- **限制**：不修改 Backend、Agent、Validation Logic、Data Model 或 Experiment Results。接受之後才依 Governance Workflow 實作。
- **上位限制**：同 W-UI-REDESIGN-PROPOSAL 第 1 節（B4 Freeze、G3 凍結、私有資料與用語規則）。

## 2. Executing role and binding reference

- 角色：`executor`。主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor，沒有派 subagent。

## 3. Work performed

1. **`poc-streamlit/ridgeline.py`**：提議的 `app/mtc_app/visual.py` 的原型。
   - 五個元件：brand band、Departure Clock、Daylight Window、Mission Validation、Validation Matrix。
   - 只讀 PlanResult，用產品的 `fmt_time`、`margin_text`、`last_round` 與 `texts`。
   - 每個資料標籤帶 `data-src`，每張圖帶 `data-axis`。
   - CSS 只選取 `rg-` class。
2. **`poc-streamlit/app_mvp.py`**：
   - 呼叫產品的 `page.render` 與 `DemoBackend`，流程同 `app/demo.py`。
   - 只在執行時替換 `render_trip_plan`、`render_validation_plan`、`render_infeasible`，並在原生標題前加上 brand band。
   - `app/` 沒有修改。
3. **`poc-streamlit/.streamlit/config.toml`**：Ridgeline theme，含 metric、標題、按鈕、資料表與各狀態色的文字與底色。為了 D7，調整了主色、紅色與次要文字。
4. **`check_ridgeline.py`**：檢查 C1–C8，結果寫在 `checks.txt`。
   - 範圍：6 個示範結果，以及 2 個只用於繪圖的變體（全部時間平移 2 小時；時間限制改為 16:55）。
   - 結果：0 failure。
5. **`capture_mvp.py`**：用 headless Chrome（CDP 9337）截圖，寬 1100 px。
   - 拍了 Initial、S-01 兩個分頁、S-06 兩個分頁，以及四張低對比模擬。
   - 256 色量化後放在 `screens/mvp-*.png`。
6. **`docs/cr/CR-02-mvp-plus.md`**：新文件，內容是裁決、範圍、Spec Delta、Impact Analysis、AC-1～AC-12、Implementation Plan、Findings F-1～F-7、D9–D12、重複資訊處理與限制。
7. **`docs/cr/CR-02-art-direction.md`**：
   - 第 4 節「UI 規格」一列，加上 D6 的更正。
   - 第 5 節之後加上裁決紀錄與連結。
8. **比較頁**：`build_comparison.py` → `index.html`。
   - 新增「★ MVP+ 提案」一節，內容是截圖、低對比截圖與檢查輸出。
   - 第 0、6、10 節的暮光敘述加上更正。
9. **`.claude/launch.json`**：新增 `poc-mvp`（8512）。檔案未追蹤，不 commit。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 不顯示民用暮光的時間，只以 `time_limit` 和 `adopted_conditions.latest_arrival` 的比較標示限制的來源界線。列為 D9 待 Project Owner 確認 | PlanResult 與 EV-DUSK 都沒有暮光時間（`rules.py` 以 min(暮光, 最晚抵達) 算出 `time_limit`）。顯示它要改資料模型，D6 與 D8 都不允許 |
| D-2 | 圖形位置用秒，標籤用產品的分鐘格式，另加精度說明文字（D10） | 不改後端數值與 CL-APP-16 的格式 |
| D-3 | 不可行時，以 Validation Matrix 取代「各規則的 FAIL 統計」表（D12） | 避免同一組數字出現兩次；矩陣每列的 FAIL 數與 `fail_counts` 相同，由 AC-5 檢查 |
| D-4 | 調整色票：紅色 `#FF8577`、次要文字 `#B2C1C5`、主色 `#A24B0E`。對比標準是暗室 4.5:1、亮室 3:1（D11） | 亮室也要達到 4.5:1 的話，紅色會變成粉紅色，失去語意；狀態另以形狀與文字表示 |
| D-5 | 原生標題保留，brand band 沒有文字 | `test_app_page.py` 的標題斷言不變；不重複標題 |
| D-6 | 依 D-19，在 D9–D12 寫出建議，但不代為裁決 | 這些是 UI 規格與驗收標準，屬於 Project Owner 的決定 |
| D-7 | Lane 建議 Lightweight，同時寫出 Formal 的拆票方式；由 Design Authority 判定 | Bindings 第 4 節；只涉及 Presentation Layer，契約就是本 CR |

## 5. Verification

- `check_ridgeline.py` 的 C1–C8 全部 PASS，0 failure（`checks.txt`）：
  - C1：資料標籤與結果欄位一致。
  - C2：時間限制線的位置。
  - C3：時鐘刻度數與 `alt`。
  - C4：放大區間由資料決定，有三種不同的區間。
  - C5：矩陣與 `fail_counts`。
  - C6：沒有 script、事件屬性與外部 URL；36 個 selector 全部是 `rg-`。
  - C7：禁用詞。
  - C8：對比度（螢幕、暗室、亮室）。
- **截圖**：9 張都有實際的結果區。
  - 第一次拍攝時，「規劃」按鈕在視窗外，點擊沒有作用；已修正 `capture_mvp.py`，並加上「沒有畫出結果就停止」的檢查。
  - S-01：16:45／16:51／16:51／8 分，規則 1–5 全部 PASS，FAIL 0／0／0／0。
  - S-06：INFEASIBLE，代表候選 16:30，FAIL 1／44／0／0，規則 4 UNKNOWN。
- **比較頁**：在 localhost 開啟，MVP+ 節 9 張圖全部載入，沒有水平捲動，檢查輸出顯示 0 failure。
- **用語**：`CR-02-mvp-plus.md` 與截圖頁面文字的禁用詞命中 0。
- **金鑰與私人內容**：commit 前以 `scan-cr02.py` 掃描新檔案（見第 7 節）。
- **產品程式**：沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | D9–D12 與本提案待審查；接受後才進入實作 | Project Owner |
| C-2 | 第 4 節標為 NOT VERIFIED 的兩處測試影響（頁面元素順序、`.table` 計數），要在實作時確認 | Executor（實作時） |
| C-3 | 低對比截圖是瀏覽器濾鏡的模擬；需要在實際的投影機上看一次 | Project Owner（D7） |
| C-4 | 本機 commit 沒有 push | Project Owner（RB-1） |

## 7. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。沒有啟動正式入口 `app/main.py`；只執行示範後端與合成資料。
- 外部服務：沒有呼叫任何 API，沒有支出。比較頁更新到既有的 claude.ai 私人頁面（只有 Project Owner 本人能開啟），上傳前通過第 5 節的檢查；頁面連結不記在 repo 裡。

## 8. 第二輪：Project Owner 的 Conditional Acceptance 之後（2026-12-12）

**輸入**：Project Owner Review（Conditional Acceptance）。
- D4–D8 維持；D9 接受，但 `time_limit` 等於 `latest_arrival` 時不得宣稱唯一來源；D10、D12 接受；D11 接受，低對比模擬不等於實際投影驗收。
- D13：在獨立 PoC 比較 Centered 與 Wide，優先最小改動；不做前端重構、不改後端與操作流程。
- 補強 AC-5、AC-6、AC-9、AC-12，新增 AC-13；Implementation Plan 補 Rollback Procedure；直接更新 Markdown 正本與既有 HTML。

**工作**：
- `ridgeline.py`：
  - 時間限制改為三種標示（相等／較早／較晚或缺值）。
  - 抵達時間、餘裕、時間限制與規則 5 的缺值處理；沒有候選時不畫。
  - 規則結果缺漏時 fail closed。
  - 矩陣每格帶候選、出發、規則、結果與欄位置。
  - Wide 的 logo、分隔帶與空白儀表圖。
- `app_mvp.py`：
  - 加上 `render_wide`，是 `page.render` 的複本，只改版面。
  - `app_wide.py` 與 `app_wide_sidebar.py` 是兩個入口。
- `check_ridgeline.py`：
  - 逐格矩陣檢查。
  - 外層 HTML、解碼 SVG 與 CSS 的完整安全檢查，加上 11 個反例的自我測試。
  - 13 個邊界變體。
- `capture_layouts.py`：Centered／Wide／側欄在 1920×1080 與 1366×768 的完整截圖與量測（`layouts.json`）。
  - 20 張 Centered／Wide 截圖量化後放在 `screens/layout/`。
  - 側欄的截圖不納入（見 D-10）。
- 更新 `CR-02-mvp-plus.md`（第二版）、`mvp-plus.html`（內嵌 29 張圖，約 4.6 MB），以及 `index.html` 的 MVP+ 節（第二輪說明；「維持 centered」一句以刪除線標示）。

| # | 決定 | 理由 |
| --- | --- | --- |
| D-8 | 推薦 Wide（兩區），Centered 是折衷與 rollback 的落點 | 決策資訊在兩種視窗的首屏內；Centered 要捲動 1,751–2,125 px |
| D-9 | 路線確認區塊放在 Wide 的左區 | 放在右區分頁之上，核心結果會下移約 700 px（第一次量測） |
| D-10 | 側欄變體不推薦，截圖不納入 | 約 300 px 寬；調寬要用 CSS 選取 Streamlit 元素，D5 不允許；無頭截圖時側欄半收合，無法可靠重現 |
| D-11 | PoC 不改 TX-APP-IDLE／TX-APP-NO-PLAN，改由 D14 提出 | 固定文字是 UI 規格；PoC 只替換版面 |
| D-12 | 依 D-19，D13–D15 寫出建議，但不代為裁決 | 版面與 rollback 界線是 Project Owner 的決定 |

**Verification**：
- `check_ridgeline.py` 0 failure：
  - S-01、S-06 各 176 格逐格一致。
  - C6 的 11 個反例全部被擋下。
  - 13 個 AC-13 變體全部 PASS。
- `layouts.json`：10 個 Centered／Wide 狀態都沒有水平捲動。
- `mvp-plus.html` 在 localhost 開啟：
  - 13 個 h2，10 組版面比較。
  - 切換正常，沒有原始 Markdown 字元，沒有水平捲動。
- 禁用詞：Markdown、HTML（去掉 data URI）與 `checks.txt` 都是 0。
- `scan-cr02.py`：key-shaped／private 命中 0；key-name 命中只有「design token」類文字。
- 20 張 PNG 都沒有額外的 metadata chunk。
- pytest 沒有執行：產品程式沒有變動。

**Concerns**：

| # | Concern | Owner |
| --- | --- | --- |
| C-5 | D13（版面）、D14（兩個文字）、D15（rollback 界線）待決定 | Project Owner |
| C-6 | Wide 的 PG-1 順序測試與 `.table` 計數 NOT VERIFIED；`test_app_page.py` 第 1291 行必改 | Executor（實作時） |
| C-7 | 窄螢幕與側欄的實際畫面 NOT VERIFIED | Executor（實作時，AC-12 之外可選） |
| C-8 | 實際投影的可讀性仍是交件前的確認事項（D11） | Project Owner |
| C-9 | 本機 commit 沒有 push；比較頁沒有重新發布到私人頁面 | Project Owner（RB-1） |

## 9. 版面的決定（2026-12-12）

- **D13**：acceptor 對「Which layout should go to implementation?」的回答原文是「Wide MVP+」。記為 acceptor 授權紀錄 D-70。
- **D14、D15**：主 session 依 D-19 委任採建議選項（D-71、D-72），acceptor 可以推翻。
  - D14：TX-APP-IDLE、TX-APP-NO-PLAN 改為不依方向的文字。
  - D15：以 2026-12-20 為 rollback 的界線。
- **不是實作的批准。** 三項都只在 Production Implementation 獲准後才生效。B4 Freeze 仍然有效：這次沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`。
  - Project Owner 在第二輪審查明寫「尚未批准 Production Implementation」。
  - G-RB 的程式凍結（`decision-20261205-g-rb.md` 第 0 列）寫明除非 DA 另行裁決一律不改程式。D-39 的功能截止也是 12/12。
  - 因此實作的開始仍向 acceptor 確認，不以 D-19 代答。
- 更新：
  - `CR-02-mvp-plus.md`：狀態、第 2.5 節、第 7 節第 1 步、第 10 節。
  - `mvp-plus.html`、`index.html`：狀態標示。

| # | Concern | Owner |
| --- | --- | --- |
| C-10 | Production Implementation 的批准（B4 Freeze 例外；之後由 DA 判定 lane 並寫 SPEC-APP 修訂） | Project Owner |

## 10. Final Approval（2026-12-12）

acceptor 的「CR-02 MVP+ — Final Approval」，Review Result：**ACCEPTED**。要點（原文摘錄）：
- 「已接受第二版 CR-02-mvp-plus.md 與 Layout PoC 的比較結果。」
- D13「採用 Wide MVP+，Mission Input / Trip Result 兩區版面，不採用 Sidebar」；D14、D15 由 acceptor 親自接受（取代第 9 節的 D-19 委任，D-71、D-72）；「D4–D12 與新版 AC-1～AC-13 全部接受」。
- 「正式結束 Design Exploration，批准依既有 Governance Workflow 進入 Production Implementation。」由 Design Authority 判定 lane（傾向 Lightweight）、建立 B4 Freeze 的限定例外紀錄、更新 SPEC-APP 與 UI_CR01_DELTA、依 §7 執行（D-73）。
- 維持 A、B、C 三個 commit；Centered 只作中間驗收基線與 rollback 落點；PR 的合併方式要保留 commit C 可獨立撤回，不 squash，遵守 RB-1。
- Verification 另外確認：規劃、修改條件、Stale Result、路線確認、追問、重新規劃的實際操作；PG-1 順序與 table count 的既有測試；ER-1 對 Presentation Module 異常的處理；窄螢幕的基本 smoke test。實際投影維持為交件前驗收。

C-5、C-10 關閉。第 9 節「不是實作的批准」的判斷由本節取代。實作是新的 work item（W-MVP-IMPL），範圍由 DA 的紀錄界定；本 worklog 結束。