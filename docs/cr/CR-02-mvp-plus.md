# CR-02 MVP+：Ridgeline 視覺識別的 Spec Delta、Impact Analysis、Acceptance Criteria 與 Implementation Plan

> 日期：2026-12-12。狀態：**ACCEPTED（Project Owner Final Approval，2026-12-12）。** 接受第二版、D4–D15 與 AC-1～AC-13；採用 Wide MVP+（D13）；Design Exploration 正式結束，**批准依既有的 Governance Workflow 進入 Production Implementation**（第 7 節；acceptor 授權紀錄 D-70～D-73）。本文件本身沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`；實作由 Design Authority 的 B4 Freeze 限定例外紀錄（`derivation-mvp-plus-impl.md`）界定範圍。

PoC 與證據都在 `CR-02-art-direction/`：
- `poc-streamlit/app_mvp.py`：在**實際的示範頁**上跑 MVP+。它呼叫產品自己的 `page.render` 與 `DemoBackend`，跟 `app/demo.py` 一樣，只在執行時替換三個結果函式；`app/` 沒有任何修改。`render_wide` 是 `page.render` 的複本，只改版面（標 `# WIDE`）。
- `poc-streamlit/app_wide.py`：Wide 版的入口。`app_wide_sidebar.py` 是探索過、不推薦的側欄變體（第 2.4 節）。
- `poc-streamlit/ridgeline.py`：提議的 Presentation Module 原型。
- `check_ridgeline.py` 與 `checks.txt`：資料一致性、逐格矩陣、安全、邊界條件與對比度的檢查。
- `capture_layouts.py`、`layouts.json` 與 `screens/layout/*.png`：Centered／Wide 在兩種視窗下的完整截圖與版面量測。`screens/mvp-*.png` 是第一版的截圖（寬 1100 px，含低對比模擬）。

## 1. Project Owner 的裁決

第一輪（2026-12-12）：D4–D8。第二輪審查（同日，Conditional Acceptance）：接受 Ridgeline Art Direction、Signature Components、Presentation Module 的隔離與工程治理的方向，不再探索其他 Art Direction。

| # | 裁決 | 本文件的處理 |
| --- | --- | --- |
| D4 | 採用 A Ridgeline，整合 C 的 Validation Matrix；B 保留為未來行程報告的參考 | 維持；第 3 節 |
| D5 | 受限例外：只有指定的 Presentation Module 可以用 `st.html` 與 SVG data URI；不得執行 JavaScript、載入外部資源、依賴 Streamlit internal selectors，也不得全面放寬既有測試 | 維持；第 4.1 節、AC-6、AC-7 |
| D6 | 新增民用暮光與候選狀態的顯示，直接取自既有 PlanResult 與 Evidence，不改資料語義與計算 | 維持；見 D9 |
| D7 | 投影設備未定；保留深色，但要確認低對比環境下的可讀性 | 維持；AC-9 |
| D8 | 限定 Presentation Layer 的 MVP+ 例外 | 維持 |
| D9 | 接受：不新增民用暮光欄位、不修改 Data Model。**但 `time_limit` 等於 `latest_arrival` 時，不得宣稱已識別唯一的限制來源** | 時間限制改為三種標示（第 4.5 節）；相等時只寫「等於最晚抵達時間」；AC-4、AC-13 |
| D10 | 接受既有的時間格式化與精度說明 | TX-VIS-PRECISION 不變 |
| D11 | 接受色票與對比度目標；低對比模擬不等於實際投影驗收 | AC-9 的寫法改為「近似評估」；實際投影列為交件前確認事項 |
| D12 | 接受 Validation Matrix 取代 FAIL 統計表 | 維持；AC-5 改為逐格驗證 |
| D13 | Layout Flexibility：允許在獨立 PoC 中探索 wide layout、columns、containers、tabs、expanders、完整的 Brand Header、Mission Input 與 Trip Result 的分區；不做完整前端重構、不引入前端框架、不改後端與操作流程 | 第 2 節的比較與推薦；第 4.7 節的最小 Spec Delta |

## 2. 版面比較：Centered MVP+ 與 Wide MVP+（D13）

### 2.1 兩個版本

- **Centered MVP+**：第一版的提案。`layout="centered"`，PG-1 由上而下一欄，標題上方是裝飾帶。
- **Wide MVP+**：`layout="wide"`。上方是標題列（logo、原生標題、資料模式標籤）與一條等高線分隔帶。下方分成兩區：
  - 左邊 5/12 是 **Mission Input**（原生 `st.container(border=True)`）：示範面板、Profile、Trip Planner 欄位、進度、追問，以及路線確認區塊。
  - 右邊 7/12 是 **Trip Result**：過期提示與兩個分頁。尚未規劃時，Trip Result 分頁先顯示一張沒有文字的空白儀表圖。

兩個版本的元件、文字、呼叫順序與結果區的內容完全相同；Wide 只改變各元素畫在哪裡。路線確認區塊放在左區，是因為它確認的是輸入的解讀；放在右區分頁之上的話，會把核心結果往下推約 700 px（PoC 的第一次量測）。

### 2.2 量測結果（`layouts.json`）

以 `capture_layouts.py` 在無頭 Chrome 中量測，視窗為 1920×1080 與 1366×768，資料是示範的合成資料。「決策資訊」指 Trip Result 分頁的狀態標籤、Departure Clock 與四張 metric 卡片（不可行時是狀態、原因與時鐘）；「完整核心」再加上 Daylight Window。「按下規劃之後」假設使用者把頁面捲到「規劃」按鈕剛好出現在畫面底部，然後按下它；正值表示要往下捲，負值表示要往上捲。

| 量測 | Centered 1920 | Centered 1366 | Wide 1920 | Wide 1366 |
| --- | --- | --- | --- | --- |
| 決策資訊在首屏內 | 否 | 否 | **是**（S-01、S-06） | **是**（S-01、S-06） |
| 從頁首捲到決策資訊（S-01／S-06） | 1,751／1,813 px | 2,063／2,125 px | 0／0 | 0／0 |
| 從頁首捲到完整核心（S-01／S-06） | 2,084／2,136 px | 2,396／2,448 px | 0／15 px | 188／269 px |
| 按下規劃之後，看到決策資訊要捲 | +1,067／+1,168 px | +1,067／+1,168 px | −360／−322 px | −743／−704 px |
| 按下規劃之後，看到完整核心要捲 | +1,400／+1,491 px | +1,400／+1,491 px | −360／−322 px | −743／−704 px |
| Validation Matrix 的頂端（S-01／S-06） | 2,722／2,585 px | 2,722／2,585 px | 490／368 px | 490／392 px |
| 頁面總高（S-01／S-06） | 5,126／4,425 px | 5,126／4,425 px | 2,830／2,636 px | 2,918／2,751 px |
| 水平捲動（全部 10 個狀態） | 無 | 無 | 無 | 無 |

這些量測的意思如下：
- Wide 把決策資訊放進兩種視窗的首屏；Validation Matrix 也在首屏內。
- Wide 按下規劃之後要**往上**捲 322–743 px，因為「規劃」按鈕在左區底部（y≈1,700）；Centered 要往下捲 1,067–1,491 px。Wide 的距離較短，而且結果的位置固定在右上方。
- 在 1366×768 下，Wide 的 Daylight Window 下緣超出首屏 188–269 px。

### 2.3 Initial Page 的識別

Centered 的首屏是裝飾帶、標題、示範說明與 Profile；Trip Result 分頁在 y≈1,900 以下，看不到。Wide 的首屏有標題列、等高線分隔帶、左區的開頭，以及右區的空白儀表圖，Ridgeline 的識別在第一個畫面就出現。截圖見本文件的 HTML 版，或 `screens/layout/`。

### 2.4 探索過、不推薦的做法

| 做法 | 結果 | 不推薦的原因 |
| --- | --- | --- |
| Mission Input 放在原生側欄（`app_wide_sidebar.py`） | 量測最好：主區不隨側欄捲動，按下規劃之後不用捲（決策資訊 0 px；完整核心 64–365 px） | 側欄只有約 300 px 寬，欄位說明與路線確認區塊被擠成很長的一欄；要調寬側欄必須用 CSS 選取 Streamlit 的元素，D5 不允許；無頭瀏覽器截圖時側欄呈半收合狀態，畫面無法可靠重現（NOT VERIFIED） |
| 左區改用固定高度的捲動容器（`st.container(height=…)`） | 未實作 | 高度是固定的 px，無法隨 1080 與 768 兩種視窗調整；頁面裡再有一層捲動，操作較差 |
| 路線確認區塊放在右區分頁之上 | 核心結果下移約 700 px | 見第 2.1 節 |

### 2.5 推薦與折衷

**推薦：Wide MVP+（兩區、側欄不用）。Project Owner 已選定（D13，2026-12-12）。**
- 它解決了 Project Owner 指出的問題：Initial Page 就有產品識別，結果出現後不必大量捲動就能看到核心決策資訊。
- 它只動 Presentation Layer：`page.render` 改為兩區（約 40 行），加上兩個方向中立的文字（第 4.7 節）。後端、Agent、Validation、Data Model 與操作流程都不變。
- 增加的成本估計 0.5–1 天（第 5 節）。

**折衷（若 Wide 的成本或風險過高）：Centered MVP+。** 這是第一版已完整定義的版本，`page.py` 只多一行裝飾帶，測試影響最小；代價是核心決策資訊要捲動 1,000 px 以上，識別也要捲到結果區才出現。兩個版本共用同一個 `visual.py`，所以實作可以先做 Centered 的部分，最後一個 commit 才切到 Wide（第 7.2 節），Wide 出問題時只要 revert 那一個 commit。

## 3. MVP+ 範圍

| # | 項目 | 做法 | 位置 |
| --- | --- | --- | --- |
| 1 | Ridgeline Theme | 只用 Streamlit 1.67.0 的 theme 設定（色彩、字型、字級字重、metric 字級、按鈕與資料表、各狀態色的文字與底色），讓所有原生元件帶有同一個識別；不寫任何選取 Streamlit 元素的 CSS | 根目錄 `.streamlit/config.toml` |
| 2 | Brand Header、Logo、Topographic Identity | Wide：標題列的 logo、標題下的等高線分隔帶、Trip Result 的空白儀表圖；Centered：標題上方的裝飾帶。全部 `aria-hidden`、沒有文字；標題仍是原生的 `st.title`，文字不變 | PG-1 (1)、(8) |
| 3 | Departure Clock | 半圓儀表：最後一輪每個候選一個刻度（依狀態著色與長短）、時間限制、推薦或代表候選的指針。可行時放在原本四張 metric 卡片的左邊，卡片改成 2×2，內容與順序不變；不可行時放在 Trip Result 的原因摘要下面 | RS-4、RS-7 |
| 4 | Daylight Window | 全日軸（候選刻度）＋放大區間；放大範圍由資料決定。畫出出發、典型與保守抵達、時間限制與餘裕；不可行時畫代表候選與規則 1 未通過的候選 | RS-4、RS-7 |
| 5 | Mission Validation | 規則 1–4（可行時加規則 5）的燈號，作為逐條規則的總覽；下方原有的逐條規則說明不變 | Validation & Replanning 頂端（可行）；代表候選的逐條規則之前（不可行） |
| 6 | Validation Matrix | 規則 1–4 × 最後一輪候選的矩陣與每列的 FAIL／UNKNOWN 數。不可行時**取代**原本的「各規則的 FAIL 統計」表 | Validation & Replanning |
| 7 | 版面（D13） | 依第 2 節選定的版本：Wide 是標題列＋兩區；Centered 維持一欄 | PG-1 |
| 8 | Rider Intelligence、Route Brief 與其他原生元件 | 不自訂重構；由第 1 項的 theme 帶入同一套色彩、字型與狀態色 | Profile 區、路線確認區塊、各表格 |

不做：以自訂元件取代原生區塊、Profile 與路線的自訂圖、B 方向的任何元素、側欄（第 2.4 節）、詳細資訊的重新分組或改收合（規則理由、Evidence、候選與 Replanning 已經在 Validation & Replanning 分頁與既有的 expander 裡，維持原狀）。

## 4. Spec Delta

上位：SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`）與 `docs/ui/UI_CR01_DELTA.md`。接受後由 Design Authority 依 Bindings 寫成 SPEC-APP 的修訂，並在 UI_CR01_DELTA 新增第 15 節。以下是要寫入的內容；第 4.1–4.6 節兩個版本共用，第 4.7 節只屬於 Wide。

### 4.1 PG-2（修訂）

現行：「只用 Streamlit 1.67.0 的標準元件……不注入自訂的 HTML、CSS 或 JavaScript（`unsafe_allow_html` 不使用）」。

修訂為：同上，**但有一個例外：`app/mtc_app/visual.py`（Presentation Module）可以呼叫 `st.html`**。條件如下：
- (a) 只輸出第 3 節第 2–6 項的元件與它們的 `<style>`；外層只用 `div`、`p`、`b`、`span`、`i`、`img`、`style`。
- (b) 不執行 JavaScript：不用 `unsafe_allow_javascript`，不寫 `<script>`、事件屬性或 `javascript:`。
- (c) 不載入外部資源：圖形一律是 `data:image/svg+xml;base64` 的 `<img>`；解碼後的 SVG 不含 `script`、`foreignObject`、`image`、`use`、`a`，沒有指向 `#` 以外的 `href`，沒有 `url()`（`url(#id)` 除外）；CSS 沒有 `url()`、`@import`。除了 SVG 命名空間，不出現任何 URL。
- (d) CSS 只選取本模組自己的 `rg-` class，不選取 Streamlit 的元素、`data-testid` 或內部 class。
- (e) 不放使用者輸入的原文（行程描述、地名輸入）。所有文字先跳脫。
- (f) 只讀傳入的 PlanResult，不呼叫後端、不寫 session state。

其他模組（`page.py`、`results.py` 等）仍然不得使用 `st.html`、`components` 或 `unsafe_allow_html`。它們只呼叫 `visual` 的函式。

「綠色只用在 PASS 與 FEASIBLE」維持不變：矩陣與燈號的綠色只表示 PASS，刻度的綠色只表示 FEASIBLE。

### 4.2 PG-1 (1)（Centered 的補充）

標題之前加上 `visual.render_brand_band()`，是裝飾，沒有文字。標題與資料模式標籤的內容和順序不變。（Wide 改用第 4.7 節。）

### 4.3 RS-4（修訂）

計畫狀態標籤與 CONDITIONAL 提示的部分不變。原本「四張 metric 卡片一列」改為：
1. 左欄是 `visual.render_departure_clock(result)`。
2. 右欄是同樣四張卡片，排成 2×2。標籤、值、順序與來回行程的說明都不變。
3. TX-ETA-NOTE（與預設餘裕的說明）之後是 `visual.render_daylight_window(result)`，再接原本的路線摘要。

其餘不變。

### 4.4 Validation & Replanning（RS-15 之前、RS-7 修訂）

- `plan`：在逐條規則（RS-15）之前加上 `visual.render_mission_validation(result)` 與 `visual.render_validation_matrix(result)`。
- `infeasible`：原因摘要之後，**以 `visual.render_validation_matrix(result)` 取代**「各規則的 FAIL 統計」的說明與兩欄表格。矩陣每列的 FAIL 數就是 `fail_counts`，只是改用矩陣呈現。代表候選的逐條規則之前加上 `visual.render_mission_validation(result)`。
- Trip Result（infeasible）：原因摘要之後加上 `render_departure_clock` 與 `render_daylight_window`，再接 TX-APP-INF-POINTER。
- 沒有候選時，四個元件都不畫（回傳空字串），原生的文字照舊；規則結果缺漏或重複時不猜測，丟出錯誤，由既有的 ER-1 顯示 TX-APP-INTERNAL（AC-13）。

### 4.5 資料來源（D6、D9）

| 顯示 | 欄位 |
| --- | --- |
| 候選刻度、矩陣 | 最後一輪的 `candidates[].plan_id`、`departure_time`、`plan_status`、`rule_results[].result` |
| 推薦／代表候選 | `recommended_plan_id`；`infeasibility_report.representative.plan_id` |
| 出發、典型、保守抵達 | 該候選的 `departure_time`、`eta_typ_end`、`eta_safe_end`（`fmt_time`；缺值為「—」） |
| 時間限制 | 該候選的 `time_limit` |
| 時間限制的標示 | 與 `adopted_conditions.latest_arrival` 比較（SPEC-VAL R1-2：`time_limit` = min(民用暮光, 最晚抵達)）：**較早**時寫「早於最晚抵達時間：民用暮光終，EV-DUSK」；**相等**時只寫「等於最晚抵達時間」，不宣稱唯一來源（民用暮光可能同時刻或更晚）；**較晚或缺值**（R1-2 之外）時只寫時間，不寫來源 |
| 餘裕 | `time_margin_s`（`margin_text`，CL-APP-16） |
| 規則名稱、狀態字 | `T.RULE_NAMES`、`T.STATUS_LABELS` |
| 候選間隔 | `evaluation.step_min` |

**不顯示**民用暮光的時間：PlanResult 與 EV-DUSK 都沒有這個值（第 9 節 F-1）。

### 4.6 新增的固定文字（TX-VIS-*，放在 `texts.py`）

| 代號 | 文字 |
| --- | --- |
| TX-VIS-CLOCK | 「DEPARTURE CLOCK」；說明「候選 {first}–{last}・每 {step} 分鐘・共 {n} 個（{狀態} {k} 個、…）」 |
| TX-VIS-DAY | 「DAYLIGHT WINDOW・放大 {from}–{to}」 |
| TX-VIS-LIMIT | 三種：「時間限制 {t}（等於最晚抵達時間）」／「時間限制 {t}（早於最晚抵達時間：民用暮光終，EV-DUSK）」／「時間限制 {t}」 |
| TX-VIS-PRECISION | 「時間顯示到分鐘，秒數捨去；時間餘裕以秒計算後取整分鐘，所以可能和兩個顯示的時間相減差 1 分鐘。時間限制取最晚抵達時間與民用暮光終之中較早的一個。」 |
| TX-VIS-MISSION | 「MISSION VALIDATION・{推薦的候選／代表性失敗候選}（{t} 出發）」 |
| TX-VIS-MATRIX | 「VALIDATION MATRIX・」＋ 現有的 TX-FAIL-COUNTS-CAPTION；圖例「PASS（短格）」「FAIL（整格）」「UNKNOWN（斜線）」 |
| TX-VIS-ALT-* | 圖片的替代文字，由同一組值組成（例：「出發時鐘：候選出發時間 06:00 到 16:45，每 15 分鐘，共 44 個；可行 44 個；推薦 16:45；時間限制 17:00。」） |

### 4.7 Wide 的最小 Spec Delta（只在選定 Wide 時寫入）

**PG-1（修訂）**：
1. `st.set_page_config(page_title=TX-APP-TITLE, layout="wide")`。
2. 標題列：`st.columns([1, 18, 5], vertical_alignment="center")`，依序是 `visual.render_brand_logo()`、原生 `st.title(TX-APP-TITLE)`、PG-3 標籤的容器。其下是 `visual.render_brand_strip()`。取代第 4.2 節的裝飾帶。
3. 兩區：`st.columns([5, 7], gap="large")`。
   - 左區（`st.container(border=True)`，Mission Input）：PG-4 示範面板、(2) Profile、(3) Trip Planner 標題與欄位、(4) 進度、(5) 追問、**(6) 路線確認區塊**。
   - 右區（Trip Result）：(7) 過期提示、(8) 兩個分頁。沒有結果（`OUTCOME` 為空）時，Trip Result 分頁先畫 `visual.render_idle_art()`（裝飾，沒有文字），再接原本的 TX-APP-IDLE。
4. 每個元素的呼叫、內容、文字，以及在各自區內的順序都不變；PG-1 的編號順序在「先左區、再右區」的閱讀順序下也不變。
5. 視窗很窄時，Streamlit 原生會把兩區上下排列，順序與 Centered 相同（Streamlit 的原生行為；PoC 只在 1920 與 1366 寬下截圖，窄螢幕 NOT VERIFIED）。

**文字（修訂兩個常數，改為不依方向的寫法）**：

| 代號 | 現行 | 修訂 | 原因 |
| --- | --- | --- | --- |
| TX-APP-IDLE | 尚未規劃。填好上方的條件後按「規劃」。 | 尚未規劃。填好 Trip Planner 的條件後按「規劃」。 | Wide 的條件在左區，窄螢幕在上方 |
| TX-APP-NO-PLAN | 這次沒有產生計畫，原因見上方的訊息。 | 這次沒有產生計畫，原因見 Trip Planner 的訊息。 | 訊息在左區的進度位置 |

TX-APP-STALE 的「下方仍是上次規劃的結果」在 Wide 仍然正確（過期提示就在分頁之上），不改。

**PG-2 (a)**：Wide 的 brand 元件是 `render_brand_logo`、`render_brand_strip` 與 `render_idle_art`；Centered 的是 `render_brand_band`。條件 (b)–(f) 相同。

## 5. Impact Analysis

| 範圍 | 變更 | 影響 |
| --- | --- | --- |
| `app/mtc_app/visual.py` | 新增（約 400 行，由 `ridgeline.py` 移植，含 AC-13 的缺值處理） | 唯一使用 `st.html` 的模組 |
| `app/mtc_app/results.py` | RS-4 的卡片區塊、RS-7 的統計表、Validation 的總覽：三處呼叫 `visual` | 不用 `st.html`；既有的禁用名稱測試**不改** |
| `app/mtc_app/page.py` | Centered：標題前一行 `visual.render_brand_band()`。Wide：`render` 改為標題列＋兩區（約 40 行，第 4.7 節） | 同上 |
| `app/mtc_app/texts.py` | 新增 TX-VIS-*；Wide 另改 TX-APP-IDLE、TX-APP-NO-PLAN 的文字 | 新增常數為 CL-APP-7 允許的範圍；改兩個常數的文字是 UI 文字的變更，寫進 UI_CR01_DELTA 第 15 節 |
| `.streamlit/config.toml` | Ridgeline theme（深色；主色 `#A24B0E`；第 3 節第 1 項） | `tests/test_streamlit_theme.py` 的預期值要改 |
| `tests/test_app_visual.py` | 新增：AC-1～AC-10、AC-13 | 這個模組自己的禁用名稱清單（不含 `html`，其餘與 `test_app_results.py` 相同，另加 `components`、`unsafe_allow_javascript`） |
| `tests/test_app_results.py` | `fail_table` 的斷言（第 605 行附近）改為斷言矩陣逐格等於規則結果、每列 FAIL 數等於 `fail_counts`；第 1281、1326 行的文字清單移除 LABEL_FAIL_RULE／LABEL_FAIL_COUNT | 斷言內容等價或更嚴，沒有放寬 |
| `tests/test_app_page.py` | 第 291–304 行的 PG-1 順序：Wide 的節點走訪順序是左區再右區，預期不用改；第 1291 行斷言 TX-APP-IDLE 出現在凍結的 G3 原型裡，Wide 改了文字就要改成對照 UI_CR01_DELTA 第 15 節 | 順序測試 NOT VERIFIED（實作時確認）；第 1291 行是必改，改後仍檢查文字的出處 |
| `tests/test_app_e2e.py` 等 | 計算 `.table` 數量的地方：infeasible 少一個表；TX-APP-IDLE、TX-APP-NO-PLAN 以常數比對，改文字不影響 | `.table` 計數 NOT VERIFIED（實作時確認） |
| `src/`、Agent、Validation、Data Model、實驗結果 | 不改 | — |
| `docs/ui/`、`prototype/` | G3 凍結，不改；UI 差異寫在 UI_CR01_DELTA 第 15 節 | — |
| UI 說明、README 的圖、Demo 影片、PPT | 重拍示範畫面 | 交件準備 |
| Release gate | 重跑完整 pytest 與 gate；新的程式基線 | 依 Bindings |

**回歸風險：中低（Wide 為中低偏中）。** 計算與資料完全不動，原生元件與文字大多保留，所以既有的文字測試大部分不用改。主要風險有五個：
- `st.html` 的清理行為可能隨 Streamlit 版本改變。已鎖定 1.67.0，並由 AC-6 檢查。
- `results.py` 的版面變動。AppTest 測的是 metric 的順序與值，兩者都不變。
- Wide 的 `page.render` 改為兩區。AppTest 不測版面位置，只測節點順序與內容；風險在第 1291 行與順序測試。
- theme 讓某些原生元件的對比不足。由 AC-9 與截圖檢查。
- 投影環境。見 D7、D11。

**估計工時**（估計值，不含審查往返）：

| 版本 | 實作 | 測試 | 文件與重拍 | 合計 |
| --- | --- | --- | --- | --- |
| Centered MVP+ | 1.5 天 | 0.75–1.25 天（含 AC-13 與逐格矩陣） | 0.5–1 天 | 2.75–3.75 天 |
| Wide MVP+ | 2 天（多 `page.render` 兩區與兩個文字） | 1–1.5 天（多第 1291 行、順序測試、兩種視窗的截圖量測） | 0.5–1 天 | 3.5–4.5 天 |

## 6. Acceptance Criteria

每一項都要有自動測試（`tests/test_app_visual.py` 等，只用合成的示範資料）或截圖證據。PoC 上已用 `check_ridgeline.py` 對 6 個示範結果、2 個繪圖變體與 13 個邊界變體執行，0 失敗（`checks.txt`）；那是 PoC 的證據，不是實作的驗收。

| # | 條件 | 證據 |
| --- | --- | --- |
| AC-1 | SVG 中的每個資料標籤都帶 `data-src`，其文字等於該欄位以 `fmt_time`／`margin_text` 格式化的結果（缺值為「—」） | 測試（C1） |
| AC-2 | 每個資料標記（時間限制線、候選刻度）的位置等於其時間在該圖時間軸上的位置，誤差 ≤ 0.6 px | 測試（C2） |
| AC-3 | Departure Clock：刻度數等於最後一輪候選數；時間軸涵蓋全部候選；`alt` 與說明文字寫出第一個與最後一個出發時間、間隔與個數，且與結果相同 | 測試（C3） |
| AC-4 | Daylight Window 的放大區間由資料計算（15 分鐘格、前後各留 15 分鐘），涵蓋它畫出的每個時間；資料平移時區間跟著平移。時間限制的標示依第 4.5 節：早於最晚抵達時寫民用暮光終；**相等時只寫「等於最晚抵達時間」，不宣稱唯一來源**；較晚或缺值時不寫來源 | 測試（C4；AC-13 的四種界線） |
| AC-5 | Validation Matrix **逐格驗證**：列是規則 1–4，依序且名稱等於 `T.RULE_NAMES`；每列一格對應一個最後一輪候選，依出發時間排序，各列的欄順序相同；每格的 Candidate identity（`plan_id`）、Departure time、Rule identity、Rule result 與欄位置都等於來源資料，視覺狀態（短格／整格／斜線）直接由該格的 Rule result 決定；只有推薦或代表候選的那一欄有選取標記。另外，每列 PASS＋FAIL＋UNKNOWN 等於候選數，infeasible 時 FAIL 數等於 `fail_counts` | 測試（C5：S-01、S-06 各 176 格，以及 AC-13 的變體） |
| AC-6 | 安全檢查涵蓋外層 HTML、**Base64 解碼後的 SVG** 與兩者的 CSS：沒有 `<script>`、事件屬性、`javascript:`；沒有外部或其他資源引用（`href`、`src`、`url()`、`@import`、`image`、`use`、`foreignObject`）；每個圖片都是 SVG data URI；CSS 只選取 `rg-` class。檢查本身要有反例自我測試。維持 PG-2 的受限例外，不增加其他 HTML injection 入口 | 測試（C6，含 11 個反例的自我測試）＋AC-7 |
| AC-7 | 只有 `visual.py` 用 `st.html`；`page.py`、`results.py` 等的禁用名稱清單不變且通過 | 既有測試＋新測試 |
| AC-8 | 輸出（含 SVG 文字與 `alt`）沒有 FORBIDDEN_WORDING 的任何詞 | 測試（C7） |
| AC-9 | 保留現有對比度目標：螢幕與暗室投影模型（亮度加 0.04）全部 ≥ 4.5:1；亮室投影模型（加 0.10）全部 ≥ 3:1；狀態一律有文字或形狀，不只靠顏色。**投影模型與低對比截圖只是近似評估；實際投影的可讀性是交件前的確認事項，不在本 AC 內判定** | 測試（C8）＋低對比截圖；實際投影列入第 7 節第 6 步 |
| AC-10 | 民用暮光的時間不出現在畫面上（PlanResult 沒有這個值） | 測試 |
| AC-11 | 原有的 metric 卡片、規則說明、候選表、重新規劃紀錄的文字與順序不變；Wide 時每個元素在各自區內的順序也不變 | 既有 AppTest |
| AC-12 | 以 1920×1080 與 1366×768 的瀏覽器視窗，拍攝 Initial Page、S-01、S-06（兩個分頁）的完整截圖，並確認：Visual Identity 一致（同一套色彩、字型、狀態色與 brand 元件）；核心決策資訊容易取得（選 Wide 時，決策資訊在兩種視窗的首屏內）；沒有不必要的水平捲動（`scrollWidth` ≤ `clientWidth`）；不因版面調整而大量重複資訊（第 10 節） | 截圖＋量測（`capture_layouts.py`） |
| AC-13 | 邊界條件的顯示行為：Empty Results（沒有候選：四個元件都不畫，原生文字照舊）；Missing Optional Data（抵達時間、餘裕、時間限制、規則 5 缺值：顯示「—」或不畫該標記，不補出數值）；Variable Candidate Counts（1 個與 96 個候選：刻度數、`alt` 與矩陣欄數跟著改變）；CONDITIONAL（UNKNOWN 規則以虛線燈號與斜線格表示）；UNKNOWN；INFEASIBLE（含沒有代表候選）；Time Limit 來源界線（相等、較早、較晚、最晚抵達缺值四種）；規則結果缺漏時不猜測，fail closed | 測試（AC-13 的 13 個變體） |

## 7. Implementation Plan

1. **Project Owner 選定版面（D13）並接受本文件**，含第 10 節的 D14、D15。**完成（2026-12-12，Final Approval：ACCEPTED；D-70～D-73）**：D13 Wide、D14、D15 都已接受，Production Implementation 已批准。
2. **Design Authority**（依 Bindings）：
   - 判定 lane。建議 Lightweight：一個 execution unit，契約就是本文件，只涉及 Presentation Layer。若判為 Formal，就拆成三張票，對應第 7.2 節的三個 commit。
   - 寫 B4 Freeze 例外的範圍紀錄。
   - 把第 4 節寫成 SPEC-APP 的修訂與 UI_CR01_DELTA 第 15 節（Wide 時含第 4.7 節）。
3. **Executor**：依第 7.2 節的三個 commit 實作，並依第 5 節調整既有測試。
4. **Self-verification**：
   - 完整 pytest。
   - `check_ridgeline.py` 的同等測試（AC-1～AC-10、AC-13）。
   - 兩種視窗的截圖與量測（AC-12）。
5. **Independent Review**（R1），通過後 commit；push、PR 與合併由 Project Owner 進行（RB-1）。
6. **交件準備**：
   - 重拍 UI 說明與 README 的圖。
   - 現場或同等投影機上看一次 S-01、S-06（D7、D11、AC-9）。
   - 依 Bindings 重跑 release gate。

### 7.1 Rollback Procedure

基線是 B4 `058b19e`。實作在自己的 branch 上進行，透過一個 PR 合併（RB-1），所以任何時候都能回到 B4。

| 情況 | 做法 | 驗證 |
| --- | --- | --- |
| 合併前發現問題 | 不合併 PR，刪除 branch；`main` 沒有變動 | `git diff 058b19e -- app/ tests/ .streamlit/ pyproject.toml` 為空 |
| 合併後、交件前，整個 MVP+ 要撤回 | `git revert -m 1 <PR 的 merge commit>`，另開 PR 由 Project Owner 合併；不改寫歷史 | 同上的 diff 為空；完整 pytest 通過；依 Bindings 重跑 release gate；UI 說明、README 與影片改回 B4 的截圖（它們都在 git 歷史裡） |
| 只有 Wide 版面有問題 | 只 revert 第 7.2 節的 commit C，回到 Centered MVP+ | `test_app_page.py` 與 AC-12 的截圖改用 Centered；其餘 AC 不受影響 |
| 時程不夠 | 建議以 2026-12-20 為界：當天還沒有 R1 通過且 gate PASS 的合併，就停在 B4，交件用現有的畫面 | Project Owner 決定（第 9 節 D15） |

Rollback 不碰 `src/`、資料與實驗結果，因為 MVP+ 本來就不改它們。

### 7.2 Commit 的切法（讓 rollback 可以分段）

- **A**：`visual.py`、`texts.py` 的 TX-VIS-*、`.streamlit/config.toml`、`tests/test_app_visual.py`、`test_streamlit_theme.py`。此時頁面還沒有呼叫 `visual`。
- **B**：`results.py` 的三處接線、`page.py` 的裝飾帶（Centered），以及 `test_app_results.py` 的調整。到這裡就是 Centered MVP+。
- **C**（只在選定 Wide 時）：`page.render` 的標題列與兩區、TX-APP-IDLE 與 TX-APP-NO-PLAN 的文字、`test_app_page.py` 第 1291 行。

## 8. 這次發現的問題（第二輪補充）

第一版的 F-1 到 F-7 見第 9 節。第二輪新增：

| # | 問題 | 處理 |
| --- | --- | --- |
| F-8 | 路線確認區塊若放在右區分頁之上，Wide 的核心結果會下移約 700 px | 放在左區、追問之後（第 4.7 節）；PG-1 的編號順序不變 |
| F-9 | TX-APP-IDLE「填好**上方**的條件」與 TX-APP-NO-PLAN「原因見**上方**的訊息」在 Wide 不正確（條件與訊息在左區） | 改為不依方向的寫法（第 4.7 節，D14）；PoC 沒有改文字，截圖裡仍是現行文字 |
| F-10 | Wide 按下「規劃」之後要往上捲 322–743 px 才看得到結果，因為按鈕在左區底部 | 比 Centered 往下捲 1,067–1,491 px 短；側欄可以解決，但違反 D5（第 2.4 節）。接受，記為限制 |
| F-11 | 第一版的 `limit_source` 在 `time_limit` 等於 `latest_arrival` 時寫「最晚抵達時間」，等於宣稱了唯一來源 | 依 D9 改為三種標示（第 4.5 節），AC-13 檢查四種界線 |
| F-12 | 第一版的繪圖在抵達時間、時間限制或規則 5 缺值時會丟出例外；矩陣遇到缺漏的規則結果會停在 `StopIteration` | 缺值顯示「—」或不畫；規則結果缺漏時明確 fail closed（AC-13） |
| F-13 | 第一版的 C6 只檢查 SVG 解碼後的文字裡有沒有 `http`，沒有檢查 `href`、`url()`、`@import`、外層標籤與 `src` | 改為第 4.1 節 (c) 的完整清單，並加上 11 個反例的自我測試（AC-6） |

## 9. 第一版的問題（Findings F-1 到 F-7）

| # | 問題 | 處理 |
| --- | --- | --- |
| F-1 | **民用暮光的時間不在 PlanResult 裡。** EV-DUSK 只有來源、版本與涵蓋範圍；結果只帶 `time_limit` = min(民用暮光, 最晚抵達)。先前的探索稿從示範 fixture 讀到 17:20，CR 文件也寫成「已在計畫結果裡」，那是錯的，已更正 | 不顯示暮光的時間；用 `time_limit` 與 `latest_arrival` 的比較標示（第 4.5 節，D9） |
| F-2 | **顯示精度。** `fmt_time` 捨去秒數；餘裕依秒計算再取整分鐘（CL-APP-16）。S-01 的保守抵達其實是 16:51:57，餘裕 483 秒顯示「8 分」，但畫面上 17:00 − 16:51 看起來是 9 分。S-06 的 16:45 候選：保守 17:01:57，餘裕 −117 秒顯示「-2 分」，看起來是 1 分 | 不改後端數值與格式。圖形位置用秒，標籤用產品的分鐘格式；加上 TX-VIS-PRECISION 說明（D10） |
| F-3 | **Departure Clock 的範圍與 `aria-label`。** 探索稿寫死 06:00–17:30，`aria-label` 寫「06:00 到 17:30 的 44 個候選」，但候選其實是 06:00–16:45 | 時間軸改由資料計算；`alt` 改為實際的候選範圍、間隔與個數（AC-3） |
| F-4 | **Daylight Window 的放大區間寫死為 16:30–17:30** | 改由資料計算：S-01 為 16:30–17:15，S-06 為 16:15–17:30，平移 2 小時的變體為 14:30–15:15（AC-4） |
| F-5 | **低對比環境。** 原本的色票在亮室投影下，有 11 組文字低於 4.5:1，紅色文字只有 3.25:1 | 紅色改為 `#FF8577`、次要文字改為 `#B2C1C5`、主色改為 `#A24B0E`（D11） |
| F-6 | **資訊重複。** 新元件與原生元件可能重複 | 見第 10 節 |
| F-7 | `st.html` 會移除內嵌的 `<svg>` | 一律用 SVG data URI 的 `<img>`，圖片有 `alt` |

## 10. 待 Project Owner 決定

| # | 決定 | 建議 |
| --- | --- | --- |
| D13 | 選定版面：Wide MVP+（兩區）或 Centered MVP+ | **Wide MVP+**（第 2.5 節）；Centered 是折衷與 rollback 的落點。**已決定：Wide**（acceptor 親自回答，2026-12-12；acceptor 授權紀錄 D-70） |
| D14 | （選 Wide 時）TX-APP-IDLE 與 TX-APP-NO-PLAN 改為不依方向的文字，並修改 `test_app_page.py` 第 1291 行的對照來源 | 接受；不改的話，Wide 的畫面會叫使用者看「上方」。**已決定：接受**（acceptor 在 Final Approval 親自確認，D-71） |
| D15 | Rollback 的時間界線：2026-12-20 還沒有 R1 通過且 gate PASS 的合併，就停在 B4 | 接受；交件預定 12/24，留 4 天給重拍與交件資料。**已決定：接受**（acceptor 在 Final Approval 親自確認，D-72） |

D9–D12 已在第 1 節裁決。Production Implementation 由 Final Approval 批准（D-73）。

## 11. 重複資訊的處理

| 新元件 | 與原生元件的關係 | 處理 |
| --- | --- | --- |
| Departure Clock | 原本的四張卡片 | 卡片保留為唯一顯示這四個值的地方；儀表只畫刻度、限制與指針，限制旁只有一個時間字 |
| Daylight Window | 卡片的出發與抵達時間 | 圖中的時間標籤是圖的一部分（出發、抵達、限制要標在軸上才看得懂）；餘裕標在括號上。可接受的重複 |
| Mission Validation | 逐條規則各自的狀態標籤 | 總覽與明細：燈號只有名稱與狀態，理由與證據只在下方明細 |
| Validation Matrix（infeasible） | FAIL 統計表 | **取代**（D12） |
| Validation Matrix（plan） | 收合的「全部候選」表 | 總覽與明細；候選表預設收合 |
| Brand band／logo／分隔帶／空白儀表圖 | 標題、TX-APP-IDLE | 沒有文字，不重複 |
| Wide 的兩區 | — | 每個元素只出現一次；沒有為了版面複製任何內容 |

## 12. 限制

- 截圖在 Windows 的無頭 Chrome 上拍攝（Centered／Wide：1920×1080 與 1366×768；第一版：寬 1100 px）。量測是 PoC 頁面的 px 值，字型與 Streamlit 版本不同時會有差異。
- 「按下規劃之後」的捲動距離假設使用者把按鈕捲到畫面底部才按；實際操作會不同。
- 低對比截圖是瀏覽器濾鏡（`contrast(0.6) brightness(1.15)`）的模擬；對比度的投影模型是在兩個顏色的相對亮度上各加 0.04 或 0.10。兩者都是估計，不是投影驗收（D11）。
- 示範情境只有一個日期；放大區間隨資料改變、候選數改變與各種缺值的證據，一部分來自只用於繪圖的變體，不是規劃器的輸出。
- 窄螢幕（Streamlit 把兩區上下排列）與側欄變體的實際畫面 NOT VERIFIED。
- PoC 的截圖仍是現行的 TX-APP-IDLE 文字（F-9）。
- 工時是估計值。
