# Worklog — W-MVP-PLUS：CR-02 MVP+ 的 Spec Delta、Impact Analysis、Acceptance Criteria、Implementation Plan 與完整頁面 PoC

| 欄位 | 內容 |
| --- | --- |
| Work item | W-MVP-PLUS |
| Lane | Lightweight（Bindings 第 4 節）；產出是提案文件、獨立 PoC 與截圖，不是實作 |
| 高風險類別 | 無（文件與獨立 PoC；不改產品程式；只執行示範後端與合成資料） |
| 狀態 | **提案完成，等待 Project Owner 審查（含 D9–D12）** |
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
