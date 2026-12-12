# Worklog — W-UI-REDESIGN-PROPOSAL：介面改版提案（CR-02）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-UI-REDESIGN-PROPOSAL |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」）；產出是提案文件與樣稿，不是實作 |
| 高風險類別 | 無（文件、擷圖與獨立樣稿；不改產品程式；只操作示範入口與合成資料） |
| 狀態 | **提案完成，等待 acceptor 裁決 CR-02 的 D1–D3** |
| 起點（基線） | 本機分支 `record-pr101-merge` 的 `50e323c`（PR #101 合併的紀錄，沒有 push） |
| 日期 | 2026-12-12（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示**（2026-12-10）：認為介面太醜；用 ui-ux-pro-max、到網路上找可以參考的網頁，想辦法把介面做得漂亮；acceptor 回來時要看到**提案**。
- **上位限制**：程式凍結在 B4 `058b19e`；`app/mtc_app/page.py` 規定只用 Streamlit 1.67.0 的標準元件、不用自訂 HTML／CSS／JavaScript；`docs/ui/` 與 `prototype/` 是 G3 Frozen Baseline，介面差異寫在 `docs/ui/UI_CR01_DELTA.md`。這個 work item 只提出提案，不改上述任何檔案。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。
- Bounded assignments：一個唯讀的網路調查 subagent（general-purpose），只用公開網頁，派工內容寫明不得讀取 `data/` 與 `.env`、不讀本機檔案；它回報沒有讀任何本機檔案。

## 3. Work performed

1. **設計系統搜尋**：ui-ux-pro-max 2.13.0 的 `--design-system`（motorcycle trip planner）、產品（road trip planner）、風格（data-dense dashboard）與字型（Traditional Chinese）搜尋。採用「冒險橘＋地圖藍綠」的方向；不採用它的橘色主色、Fira 字型（沒有中文字）與行銷頁風格（第 4 節 D-2、D-3）。
2. **參考產品調查**（subagent，公開資料）：Kurviger、Calimoto、REVER、Roadtrippers、Wanderlog、Google Maps、Waze Planned Drives、Flighty、Windy、GitHub status checks、Lighthouse，以及 Streamlit 的 theme 設定與各版本的新功能。只整理版面與資訊排列的做法；沒有複製任何網站的圖、圖示、商標或 CSS。
3. **確認可用的設定**：本機 `.venv` 的 Streamlit 1.67.0 有 295 個 `theme.*` 設定（字型、網址字型、圓角、邊框、標題與 metric 的字級字重、具名色盤）；Altair 6.3.0。
4. **方案 A（只換 theme）的實測**：`docs/cr/CR-02-appendix/poc-theme-a/.streamlit/config.toml`。在這個資料夾裡啟動示範入口（8502 埠），以 UI 說明的擷圖程式重拍全部畫面。repo 根目錄的 `.streamlit/config.toml` 沒有改。
5. **UI 說明擷圖程式的小改動**：`docs/final/ui-guide/capture_ui_guide.py` 的網址改由環境變數 `UI_GUIDE_URL` 指定，預設仍是 `http://localhost:8501/`；沒有設定時行為不變。
6. **方案 B（版面重整）的樣稿**：`docs/cr/CR-02-appendix/poc-layout-b/mockup_b.py`，只用標準元件，不匯入產品程式，不呼叫 API；狀態、時間、規則文字照抄 S-01、S-06 在示範入口的畫面文字。擷圖程式 `capture_mockup.py` 重用 UI 說明擷圖程式的 CDP 工具，寬 1440 px。
7. **對比度**：依 WCAG 公式計算色票中 13 組文字與底色的對比度（第 5 節）。
8. **提案**：`docs/cr/CR-02-ui-redesign.md`（紀錄）與 `docs/cr/CR-02-appendix/index.html`（前後對照、設計系統、樣稿、成本與風險、待裁決事項），擷圖 14 張放在 `docs/cr/CR-02-appendix/img/`。
9. `.claude/launch.json`（未追蹤，不 commit）新增兩個預覽設定：`demo-theme-a`（8502）與 `mockup-layout-b`（8503）。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 只用 theme 設定與標準元件，不做自訂 CSS 的方案 | `page.py` 的規定；照抄別人的 CSS 也有著作權與維護的問題。提案中列為「不建議」並說明理由 |
| D-2 | 主色用石油藍綠 `#0F766E`，不用 ui-ux-pro-max 建議的橘色 `#EA580C` | 橘色配白字 3.56:1，達不到 AA；且接近「有條件可行」與警示的顏色 |
| D-3 | 字型用 Noto Sans TC，不用建議的 Fira | Fira 沒有中文字 |
| D-4 | 內文 16 px（第一次擷圖用了 15 px，改回後重拍） | ui-ux-pro-max 的檢查清單要求內文 16 px |
| D-5 | 依 D-19 在提案中寫出建議的範圍（方案 A＋B-lite），但不代為裁決 | 改程式需要程式凍結的例外，是 acceptor 的決定 |
| D-6 | 方案 B 的樣稿裡，S-06 畫面上沒有的數字（典型抵達、餘裕）顯示「—」，不補數字 | 不虛構結果 |
| D-7 | 提案放在 `docs/cr/`，編號 CR-02；不改 `docs/ui/` 與 `prototype/` | 前者是 Change Request 的位置；後者是凍結的基線 |

## 5. Verification

- 對比度（WCAG 公式）：文字對底色 14.97、文字對沙色 13.51、次要文字 7.24、白字對主色 5.47、主色對底色 5.24、橘色連結 4.96、綠／黃／紅／灰／藍標籤 6.50／6.35／7.36／6.54／10.30；都 ≥ 4.5。
- 方案 B 樣稿的數字與文字對照示範入口重拍時存下的頁面文字（S-01：16:45／16:51／16:51／8 分、規則 1–5 的說明、加油檢查點；S-06：44 個候選、16:30、保守抵達 16:46、2.3／2.4 公升、規則 4 UNKNOWN、兩輪休息 5→10 分鐘）。
- 提案中引用的事實已核對：`tests/test_streamlit_theme.py` 檢查的 theme 內容；`tests/test_app_page.py` 的 `test_ac1_main_page_order_pg1`；11 個測試檔共 61 處用到 AppTest；`UI_CR01_DELTA.md` 第 2 節（Trip Planner 固定在上方）與第 3.1 節（Profile 的位置）；theme 34 行、樣稿 173 行。
- pytest 的 testpaths 是 `tests`；掃描檔案的測試只看 `app/`，不會讀到 `docs/cr/` 的新檔案。這個 work item 沒有改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`。
- 金鑰與私人內容的檢查（只看是否命中）：6 個文字檔的金鑰樣式、本機使用者路徑、電子郵件、頁面連結、座標樣式命中 0；14 張 PNG 沒有影像以外的 chunk。
- 用語：保守抵達沒有稱為百分位數；開頭標明資料是合成的、不是實驗結果；工時標明是估計。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | CR-02 的 D1（程式凍結例外與範圍）、D2（主色與 theme 設定）、D3（字型來源）待裁決 | acceptor |
| C-2 | 任何範圍的改版都要重拍 UI 說明、重跑完整測試與 release gate、重新演練現場報告；離 12/24 交件不多 | acceptor |
| C-3 | 只在 Windows 的 Chrome、寬 1100／1440 px 擷圖；手機寬度與深色模式沒有檢查 | 記錄 |
| C-4 | 本機 commit 沒有 push（含 `50e323c`） | acceptor（RB-1） |

## 7. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。沒有啟動正式入口 `app/main.py`。
- 外部服務：網路調查只讀公開網頁；方案 A 的字型由瀏覽器向 Google Fonts 下載。示範入口與樣稿不呼叫任何 API。沒有支出。
- 提案頁另外發布成 claude.ai 的私人頁面（可見範圍 owner，只有 acceptor 本人能開啟），讓 acceptor 回來時可以直接看；比照 W-UI-GUIDE 第 8 節的做法。上傳的是 `index.html`、`img/` 的 14 張圖、`mockup_b.py` 與方案 A 的 `config.toml`，共 17 個檔案，上傳前都通過第 5 節的金鑰與私人內容檢查。頁面的連結不記在 repo 裡（本 repo 是公開的）。
