# CR-02 補充：視覺識別與 Art Direction 探索

> 日期：2026-12-12。狀態：**Design Exploration，尚未裁決。** 沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`；程式仍凍結在 B4 `058b19e`。這份文件是 [CR-02 介面改版提案](CR-02-ui-redesign.md) 的補充：前一份只換主題與調整版面，這一份依 Project Owner 的 brief 探索品牌層級的視覺方向。

完整內容在可以直接開啟的單一檔案 [CR-02-art-direction/index.html](CR-02-art-direction/index.html)：圖片全部內嵌，沒有相對路徑。

## 1. 結論

- **推薦 A「稜線 Ridgeline」**：深石墨底、訊號橘、等高線與切角幾何；最晚出發時間做成半圓儀表。最接近參考附件中偏好的 Adventure Mission Control。不可行的情境另外借用 C 的「規則 × 候選」矩陣。
- **最小可行範圍（MVP，估計 2–3 天）**：深色主題（只改設定檔），加上一個新模組，用 `st.html` 畫三個招牌元件：Departure Clock、Daylight Window、Mission Validation。元件只加在結果的最上方，原生元件與文字全部保留，版面維持 `layout="centered"`。
- **不建議在 12/24 前做**：A 的完整版面（左側欄、寬版、用自訂元件取代原生區塊），估計 6–9 天。

## 2. 三個方向

| 方向 | 色彩與字型 | 版面與元件幾何 | 資料視覺化 |
| --- | --- | --- | --- |
| A 稜線 Ridgeline | 深石墨 `#0D1417`、訊號橘 `#FFB547`；Bahnschrift 數字＋微軟正黑體 | 左側欄＋主區；切角卡片、六角形規則燈 | 出發儀表、全日時間軸加 16:30–17:30 放大鏡、規則燈、證據連線 |
| B 山徑誌 Field Journal | 米白紙色、朱紅印記；Cambria 襯線＋正黑體 | 單欄手帳；圓形印章、§ 章節、腳註 | 日弧、檢核印記、路程目錄、證據腳註 |
| C 管制塔 Ops Board | 近黑、琥珀與青色；Consolas 等寬 | 高密度三欄看板；方格、翻牌字 | 4 × 44 規則矩陣、候選時刻表、事件紀錄式證據 |

三個方向都用同一份 S-01（可行）與 S-06（不可行）的資料。資料由 `extract_scenarios.py` 執行示範後端 `run.start_plan` 取得，再用產品自己的格式化函式輸出（`scenarios.json`）；畫面沒有自行產生或修改任何數值、狀態或驗證結果。依 WCAG 公式計算，三個方向的文字與底色組合最低對比度分別是 6.88、5.15、6.39。

## 3. Streamlit 可行性（實測）

`CR-02-art-direction/poc-streamlit/app.py` 是獨立的 Streamlit 1.67.0 程式，用 `st.html` 畫 A 的三個招牌元件，下方保留原生的分頁與表格。

- **發現**：`st.html` 會用 DOMPurify 清理內容，**內嵌的 `<svg>` 被整段移除**（第一次執行時儀表、時間軸與圖示都消失，DOM 中沒有任何 svg）。改成把每張圖轉為自帶樣式的 SVG data URI `<img>` 之後正常顯示。
- **代價**：圖中的文字不能選取，也不在 AppTest 讀得到的文字裡；所以每個數值都必須另外以 HTML 文字出現在圖旁邊（目前的設計已經如此），圖片要有 `alt`。
- 截圖：`CR-02-art-direction/screens/poc-s01.png`、`poc-s06.png`（Chrome，寬 1100 px）。

## 4. 規格差異與影響（Change Impact）

| 項目 | 影響 |
| --- | --- |
| SPEC-APP PG-2 | 現行規定只用標準元件、不用自訂 HTML／CSS／JavaScript。MVP 需要例外：只允許一個模組使用 `st.html`，不執行 JavaScript、不載入外部資源、不放使用者輸入的原文 |
| 測試 | `tests/test_app_page.py` 與 `tests/test_app_results.py` 的禁用名稱包含 `html`；MVP 需要調整這兩處，並為新模組加測試（數值與資料一致、沒有禁用詞、沒有 script） |
| UI 規格 | 新增兩個顯示欄位：民用暮光（EV-DUSK）與 44 個候選的狀態列。~~兩者已在計畫結果中~~，只是目前畫面沒有顯示；寫進 `docs/ui/UI_CR01_DELTA.md`。**更正（2026-12-12）**：候選狀態在計畫結果中，民用暮光的時間不在（EV-DUSK 只有來源與版本；結果只帶 `time_limit` = min(民用暮光, 最晚抵達)）。探索稿的 17:20 取自示範 fixture。處理方式見 [CR-02-mvp-plus.md](CR-02-mvp-plus.md) 第 7 節 F-1 |
| 主題 | 深色主題取代 CR-02 方案 A 的淺色主題（D2）；`tests/test_streamlit_theme.py` 要隨之修改 |
| 其他 | 重拍 UI 說明、重跑完整測試與 release gate、重新演練現場報告 |

不改後端、Agent、驗證規則或資料模型。

## 5. 待 Project Owner 裁決

| # | 決定 | 建議 |
| --- | --- | --- |
| D4 | 採用哪一個方向：A、B 或 C | A（加 C 的矩陣） |
| D5 | 是否修改 PG-2，讓一個受限的模組可以用 `st.html` | 同意，限定一個模組與三個元件 |
| D6 | 是否新增民用暮光與候選狀態列兩個顯示欄位 | 同意，寫進 UI_CR01_DELTA |
| D7 | 現場用投影機還是筆電螢幕（深色介面在部分投影機上會發灰） | 先在實際的投影機上看一次 A 的截圖 |
| D8 | B4 Freeze 例外的範圍：只做 MVP，或連 CR-02 的方案 A／B-lite 一起做 | 只做 MVP |

D4 若選 A，CR-02 的 D2（淺色主色 `#0F766E`）就不再適用。

**裁決（2026-12-12）**：Project Owner 已裁決 D4–D8（A Ridgeline＋C 的 Validation Matrix；受限的 `st.html` 例外；D6 只用 PlanResult 與 Evidence 既有的值；D7 確認低對比可讀性；D8 先調整範圍再實作）。後續的 MVP+ 範圍、Spec Delta、Impact Analysis、Acceptance Criteria、Implementation Plan 與待決定的 D9–D12 在 [CR-02-mvp-plus.md](CR-02-mvp-plus.md)。

## 6. 檔案

| 檔案 | 內容 |
| --- | --- |
| `CR-02-art-direction/index.html` | 獨立的比較頁：結論、參考附件的讀法、三個方向的即時畫面與截圖、差異對照、設計理由、Design Tokens、招牌元件規格、可行性、成本與風險、MVP 範圍、限制 |
| `extract_scenarios.py`、`scenarios.json` | 從示範後端取出 S-01、S-06 的資料 |
| `concepts.py`、`concepts.css` | 三個方向的 HTML／SVG 產生器與樣式 |
| `build_comparison.py` | 產生 `index.html`，計算對比度，內嵌截圖 |
| `capture_art.py` | 以 headless Chrome 拍六個畫面與 PoC 的截圖 |
| `poc-streamlit/` | Streamlit 可行性證明（不在 `app/` 下） |
| `screens/` | 8 張截圖（256 色量化） |

## 7. 限制

- 成本與工時都是估計。截圖只在 Windows 的 Chrome、寬 1280／1100 px；沒有檢查手機寬度與實際投影機。
- 字型用 Windows 內建字型；其他系統會換成相近的字型。
- ui-ux-pro-max 的 design-system 查詢傳回與本產品不符的配色（音樂與娛樂類），沒有採用；採用的是它的圖表規則（標出數值與門檻、不只用顏色表達狀態）。
- 比較頁在說明參考附件時提到附件原本的「P50／P90」字樣，是為了說明為什麼改掉；三個方向的畫面本身沒有這些字。
