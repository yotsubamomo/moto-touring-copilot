# CR-02 介面改版提案

> 日期：2026-12-12。狀態：**提案，尚未裁決。** 這份文件沒有改任何程式；程式仍凍結在 B4 `058b19e`。前後對照的擷圖、設計系統與樣稿在 [CR-02-appendix/index.html](CR-02-appendix/index.html)。
> 起因：專題負責人 2026-12-10 認為介面不好看，要一份參考其他產品的改版提案。做法：ui-ux-pro-max 的設計系統搜尋、公開資料的參考產品調查、只換 theme 的實測（方案 A）、只用標準元件的版面樣稿（方案 B）。
> 畫面上的資料全部是合成的，不是真實行程的建議，也不是 E1 Lite 或 E2 的結果。

## 1. 結論

建議做方案 A，加上方案 B 的三個低風險項目（B-lite）；完整的方案 B 等交件後再說。

| 範圍 | 內容 | 估計 | 風險 |
| --- | --- | --- | --- |
| 方案 A | 只改 `.streamlit/config.toml` 的 theme：Noto Sans TC、主色 `#0F766E`、暖白底 `#FBFAF7`、沙色次要底色、圓角、粗體數字、柔和的狀態色。不改 Python | 約半天 | 低 |
| B-lite | ① 結果頂端的狀態卡片（狀態、一句話結論、四個有外框的時間）② 規則清單先列 FAIL／UNKNOWN，PASS 收合 ③ 錯誤訊息放在「規劃」按鈕正下方 | 1.5–2 天 | 中 |
| 完整方案 B | 寬版、左側欄（情境與 Profile）、左右兩欄（條件／結果）、時間軸圖、路線卡片 | 3–5 天 | 高 |

工時是估計，不是量測。

## 2. 限制條件

- `app/mtc_app/page.py` 規定只用 Streamlit 1.67.0 的標準元件，不用自訂 HTML、CSS 或 JavaScript。兩個方案都遵守；自訂 CSS 的做法不建議（附錄第 6 節）。
- `tests/test_streamlit_theme.py` 檢查 theme 只有 `primaryColor = "#1E40AF"`；方案 A 要改這個測試與 `docs/ui/UI_CR01_DELTA.md`。
- 完整方案 B 改變 UI 設計的「Trip Planner 固定在上方」（`docs/ui/UI_CR01_DELTA.md` 第 2 節引用 UI_DESIGN 第 5 節）與 Profile 區塊的位置（同文件第 3.1 節）。
- 任何範圍都要重拍 UI 說明、重跑完整測試與 release gate、重新演練（P15）。

## 3. 設計系統

- 色彩：文字 `#1C2430`、底色 `#FBFAF7`、次要底色 `#F2EEE7`、主色 `#0F766E`、連結與強調 `#C2410C`、邊框 `#E4DED4`。狀態色的意義不變（綠、黃、紅、灰），只調整底色與文字色。依 WCAG 公式計算，所有文字與底色的組合都達到 4.5:1（附錄第 3 節列出數值）。
- 主色不用 ui-ux-pro-max 建議的橘色 `#EA580C`：配白字只有 3.56:1，而且接近「有條件可行」與警示的顏色。
- 字型：Noto Sans TC 400／500／700，退回微軟正黑體；內文 16 px；`st.metric` 的數字 2 rem、粗體。

## 4. 參考來源

只借版面與資訊排列的做法，不複製圖、圖示、商標或 CSS；產品行為依公開的說明文件整理，沒有實際操作。Kurviger、Calimoto、Roadtrippers、Waze Planned Drives、Flighty、GitHub status checks、Lighthouse、Streamlit 的 config.toml 文件；各自借了什麼與網址見附錄第 2 節。

## 5. 附錄的檔案

| 檔案 | 內容 |
| --- | --- |
| `CR-02-appendix/index.html` | 提案頁：前後對照、設計系統、樣稿、成本與風險 |
| `CR-02-appendix/img/` | 14 張擷圖：`now-*` 是現行畫面（取自 UI 說明），`a-*` 是方案 A，`b-*` 是方案 B 樣稿 |
| `CR-02-appendix/poc-theme-a/.streamlit/config.toml` | 方案 A 的 theme；在這個資料夾裡啟動示範入口即可套用 |
| `CR-02-appendix/poc-layout-b/mockup_b.py` | 方案 B 的靜態樣稿；不匯入產品程式，數字照抄示範情境 S-01 與 S-06 的畫面 |
| `CR-02-appendix/poc-layout-b/capture_mockup.py` | 樣稿的擷圖程式（重用 UI 說明擷圖程式的 CDP 工具） |

UI 說明的擷圖程式 `docs/final/ui-guide/capture_ui_guide.py` 多了一個環境變數 `UI_GUIDE_URL`（預設仍是 `http://localhost:8501/`），用來對 8502 埠的方案 A 擷圖。

## 6. 待專題負責人裁決

| # | 決定 | 建議 |
| --- | --- | --- |
| D1 | 是否為介面改版開程式凍結的例外，範圍到哪裡 | 方案 A＋B-lite |
| D2 | 接受主色改為 `#0F766E` 與新增的字型、色彩設定（改 UI delta 與 `tests/test_streamlit_theme.py`） | 接受 |
| D3 | 字型來源：Google Fonts（要連網，離線退回微軟正黑體）或把字型檔放進 repo | 待決定；看現場報告的網路狀況 |

裁決之後，lane 與審查依 Bindings 決定；這份提案不決定 lane。
