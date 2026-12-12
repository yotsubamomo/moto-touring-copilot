# CR-02 MVP+：Ridgeline 視覺識別的 Spec Delta、Impact Analysis、Acceptance Criteria 與 Implementation Plan

> 日期：2026-12-12。狀態：**提案，等待 Project Owner 審查。** 這份文件依 Project Owner 對 [CR-02 art direction](CR-02-art-direction.md) 的裁決（D4–D8，第 1 節）寫成。它沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`；程式仍凍結在 B4 `058b19e`。接受之後，依既有的 Governance Workflow 進入正式實作（第 6 節）。

PoC 與證據都在 `CR-02-art-direction/`：
- `poc-streamlit/app_mvp.py`：在**實際的示範頁**上跑 MVP+。它呼叫產品自己的 `page.render` 與 `DemoBackend`，跟 `app/demo.py` 一樣，只在執行時替換三個結果函式，`app/` 沒有任何修改。
- `poc-streamlit/ridgeline.py`：提議的 Presentation Module 原型。
- `check_ridgeline.py` 與 `checks.txt`：資料一致性、限制與對比度的檢查。
- `screens/mvp-*.png`：完整頁面的截圖。

## 1. Project Owner 的裁決（2026-12-12）

| # | 裁決 | 本文件的處理 |
| --- | --- | --- |
| D4 | 採用 A Ridgeline，整合 C 的 Validation Matrix；B 保留為未來行程報告的參考 | 第 2 節的範圍 |
| D5 | 受限例外：只有指定的 Presentation Module 可以用 `st.html` 與 SVG data URI；不得執行 JavaScript、載入外部資源、依賴 Streamlit internal selectors，也不得全面放寬既有測試 | 第 3.1 節、第 4 節 |
| D6 | 新增民用暮光與候選狀態的顯示，直接取自既有 PlanResult 與 Evidence，不改資料語義與計算 | 第 7 節 F-1：**民用暮光的時間不在 PlanResult 裡**，提出替代做法，待確認（D9） |
| D7 | 投影設備未定；保留深色，但要確認低對比環境下的可讀性 | 第 5 節 AC-9、第 7 節 F-5 |
| D8 | 原則同意限定 Presentation Layer 的 MVP+ 例外，先調整範圍，不直接實作 | 本文件；實作在接受之後 |

## 2. MVP+ 範圍

維持現有的主要版面：`layout="centered"`，PG-1 的順序不變，不做寬版重構。

| # | 項目 | 做法 | 位置 |
| --- | --- | --- | --- |
| 1 | Ridgeline Theme | 只用 Streamlit 1.67.0 的 theme 設定（色彩、字型、字級字重、metric 字級、按鈕與資料表、各狀態色的文字與底色），讓所有原生元件帶有同一個識別；不寫任何選取 Streamlit 元素的 CSS | 根目錄 `.streamlit/config.toml` |
| 2 | Brand Header、Logo、Topographic Identity | 標題上方一條裝飾帶（logo＋等高線，`aria-hidden`，沒有文字）；標題本身仍是原生的 `st.title`，文字不變 | PG-1 (1) |
| 3 | Departure Clock | 半圓儀表：最後一輪每個候選一個刻度（依狀態著色與長短）、時間限制、推薦或代表候選的指針。可行時放在原本四張 metric 卡片的左邊，卡片改成 2×2，內容與順序不變；不可行時放在 Trip Result 的原因摘要下面 | RS-4、RS-7 |
| 4 | Daylight Window | 全日軸（候選刻度）＋放大區間；放大範圍由資料決定。畫出出發、典型與保守抵達、時間限制與餘裕；不可行時畫代表候選與規則 1 未通過的候選 | RS-4、RS-7 |
| 5 | Mission Validation | 規則 1–4（可行時加規則 5）的燈號，作為逐條規則的總覽；下方原有的逐條規則說明不變 | Validation & Replanning 頂端（可行）；代表候選的逐條規則之前（不可行） |
| 6 | Validation Matrix | 規則 1–4 × 最後一輪候選的矩陣與每列的 FAIL／UNKNOWN 數。不可行時**取代**原本的「各規則的 FAIL 統計」表 | Validation & Replanning |
| 7 | Rider Intelligence、Route Brief 與其他原生元件 | 不自訂重構；由第 1 項的 theme 帶入同一套色彩、字型與狀態色 | Profile 區、路線確認區塊、各表格 |

不做：寬版、側欄、以自訂元件取代原生區塊、Profile 與路線的自訂圖、B 方向的任何元素。

## 3. Spec Delta

上位：SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`）與 `docs/ui/UI_CR01_DELTA.md`。接受後由 Design Authority 依 Bindings 寫成 SPEC-APP 的修訂，並在 UI_CR01_DELTA 新增第 15 節。以下是要寫入的內容。

### 3.1 PG-2（修訂）

現行：「只用 Streamlit 1.67.0 的標準元件……不注入自訂的 HTML、CSS 或 JavaScript（`unsafe_allow_html` 不使用）」。

修訂為：同上，**但有一個例外：`app/mtc_app/visual.py`（Presentation Module）可以呼叫 `st.html`**。條件如下：
- (a) 只輸出本節列出的五個元件與它們的 `<style>`。
- (b) 不執行 JavaScript：不用 `unsafe_allow_javascript`，不寫 `<script>`、事件屬性或 `javascript:`。
- (c) 不載入外部資源：除了 SVG 命名空間，不出現任何 URL。圖形一律是 `data:image/svg+xml;base64` 的 `<img>`。
- (d) CSS 只選取本模組自己的 `rg-` class，不選取 Streamlit 的元素、`data-testid` 或內部 class。
- (e) 不放使用者輸入的原文（行程描述、地名輸入）。所有文字先跳脫。
- (f) 只讀傳入的 PlanResult，不呼叫後端、不寫 session state。

其他模組（`page.py`、`results.py` 等）仍然不得使用 `st.html`、`components` 或 `unsafe_allow_html`。它們只呼叫 `visual` 的函式。

「綠色只用在 PASS 與 FEASIBLE」維持不變：矩陣與燈號的綠色只表示 PASS，刻度的綠色只表示 FEASIBLE。

### 3.2 PG-1 (1)（補充）

標題之前加上 `visual.render_brand_band()`，是裝飾，沒有文字。標題與資料模式標籤的內容和順序不變。

### 3.3 RS-4（修訂）

計畫狀態標籤與 CONDITIONAL 提示的部分不變。原本「四張 metric 卡片一列」改為：
1. 左欄是 `visual.render_departure_clock(result)`。
2. 右欄是同樣四張卡片，排成 2×2。標籤、值、順序與來回行程的說明都不變。
3. TX-ETA-NOTE（與預設餘裕的說明）之後是 `visual.render_daylight_window(result)`，再接原本的路線摘要。

其餘不變。

### 3.4 Validation & Replanning（RS-15 之前、RS-7 修訂）

- `plan`：在逐條規則（RS-15）之前加上 `visual.render_mission_validation(result)` 與 `visual.render_validation_matrix(result)`。
- `infeasible`：原因摘要之後，**以 `visual.render_validation_matrix(result)` 取代**「各規則的 FAIL 統計」的說明與兩欄表格。矩陣每列的 FAIL 數就是 `fail_counts`，只是改用矩陣呈現。代表候選的逐條規則之前加上 `visual.render_mission_validation(result)`。
- Trip Result（infeasible）：原因摘要之後加上 `render_departure_clock` 與 `render_daylight_window`，再接 TX-APP-INF-POINTER。

### 3.5 資料來源（D6）

| 顯示 | 欄位 |
| --- | --- |
| 候選刻度、矩陣 | 最後一輪的 `candidates[].departure_time`、`plan_status`、`rule_results[].result` |
| 推薦／代表候選 | `recommended_plan_id`；`infeasibility_report.representative.plan_id` |
| 出發、典型、保守抵達 | 該候選的 `departure_time`、`eta_typ_end`、`eta_safe_end`（`fmt_time`） |
| 時間限制與它的來源 | 該候選的 `time_limit`；與 `adopted_conditions.latest_arrival` 比較：較早時是民用暮光終（EV-DUSK），相等時是最晚抵達時間（SPEC-VAL R1-2：`time_limit` = min(民用暮光, 最晚抵達)） |
| 餘裕 | `time_margin_s`（`margin_text`，CL-APP-16） |
| 規則名稱、狀態字 | `T.RULE_NAMES`、`T.STATUS_LABELS` |
| 候選間隔 | `evaluation.step_min` |

**不顯示**民用暮光的時間：PlanResult 與 EV-DUSK 都沒有這個值（第 7 節 F-1）。

### 3.6 新增的固定文字（TX-VIS-*，放在 `texts.py`）

| 代號 | 文字 |
| --- | --- |
| TX-VIS-CLOCK | 「DEPARTURE CLOCK」；說明「候選 {first}–{last}・每 {step} 分鐘・共 {n} 個（{狀態} {k} 個、…）」 |
| TX-VIS-DAY | 「DAYLIGHT WINDOW・放大 {from}–{to}」 |
| TX-VIS-LIMIT | 「時間限制 {t}（最晚抵達時間）」／「時間限制 {t}（民用暮光終，EV-DUSK）」 |
| TX-VIS-PRECISION | 「時間顯示到分鐘，秒數捨去；時間餘裕以秒計算後取整分鐘，所以可能和兩個顯示的時間相減差 1 分鐘。時間限制取最晚抵達時間與民用暮光終之中較早的一個。」 |
| TX-VIS-MISSION | 「MISSION VALIDATION・{推薦的候選／代表性失敗候選}（{t} 出發）」 |
| TX-VIS-MATRIX | 「VALIDATION MATRIX・」＋ 現有的 TX-FAIL-COUNTS-CAPTION；圖例「PASS（短格）」「FAIL（整格）」「UNKNOWN（斜線）」 |
| TX-VIS-ALT-* | 圖片的替代文字，由同一組值組成（例：「出發時鐘：候選出發時間 06:00 到 16:45，每 15 分鐘，共 44 個；可行 44 個；推薦 16:45；時間限制 17:00。」） |

## 4. Impact Analysis

| 範圍 | 變更 | 影響 |
| --- | --- | --- |
| `app/mtc_app/visual.py` | 新增（約 300 行，由 `ridgeline.py` 移植） | 唯一使用 `st.html` 的模組 |
| `app/mtc_app/results.py` | RS-4 的卡片區塊、RS-7 的統計表、Validation 的總覽：三處呼叫 `visual` | 不用 `st.html`；既有的禁用名稱測試**不改** |
| `app/mtc_app/page.py` | 標題前一行 `visual.render_brand_band()` | 同上 |
| `app/mtc_app/texts.py` | 新增 TX-VIS-* 常數 | CL-APP-7 允許只增加常數 |
| `.streamlit/config.toml` | Ridgeline theme（深色；主色 `#A24B0E`；第 2 節第 1 項） | `tests/test_streamlit_theme.py` 的預期值要改 |
| `tests/test_app_visual.py` | 新增：AC-1～AC-9 | 這個模組自己的禁用名稱清單（不含 `html`，其餘與 `test_app_results.py` 相同，另加 `components`、`unsafe_allow_javascript`） |
| `tests/test_app_results.py` | `fail_table` 的斷言（第 605 行附近）改為斷言矩陣的 FAIL 數等於 `fail_counts`；第 1281、1326 行的文字清單移除 LABEL_FAIL_RULE／LABEL_FAIL_COUNT | 斷言內容等價或更嚴，沒有放寬 |
| `tests/test_app_page.py` | 第 295 行的元素順序：標題前多一個 Html 元素；第 1202 行的 `at.title` 不變 | 實作時確認是否需要調整（NOT VERIFIED） |
| `tests/test_app_e2e.py` 等 | 計算 `.table` 數量的地方：infeasible 少一個表 | 實作時確認（NOT VERIFIED） |
| `src/`、Agent、Validation、Data Model、實驗結果 | 不改 | — |
| `docs/ui/`、`prototype/` | G3 凍結，不改；UI 差異寫在 UI_CR01_DELTA 第 15 節 | — |
| UI 說明、README 的圖、Demo 影片、PPT | 重拍示範畫面 | 交件準備 |
| Release gate | 重跑完整 pytest 與 gate；新的程式基線 | 依 Bindings |

**回歸風險：中低。** 計算與資料完全不動，原生元件與文字大多保留，所以既有的文字測試大部分不用改。主要風險有四個：
- `st.html` 的清理行為可能隨 Streamlit 版本改變。已鎖定 1.67.0，並由 AC-6 檢查。
- `results.py` 的版面變動。AppTest 測的是 metric 的順序與值，兩者都不變。
- theme 讓某些原生元件的對比不足。由 AC-9 與截圖檢查。
- 投影環境。見 D7 與 F-5。

**估計工時：2.5–3.5 天**（實作 1.5、測試 0.5–1、文件與重拍 0.5–1），不含審查往返。這是估計值。

## 5. Acceptance Criteria

每一項都要有自動測試（`tests/test_app_visual.py`，只用合成的示範資料）或截圖證據。`check_ridgeline.py` 已在 PoC 上對 6 個示範結果與 2 個只用於繪圖的變體執行 C1–C8，0 失敗（`checks.txt`）。

| # | 條件 | 證據 |
| --- | --- | --- |
| AC-1 | SVG 中的每個資料標籤都帶 `data-src`，其文字等於該欄位以 `fmt_time`／`margin_text` 格式化的結果 | 測試（C1） |
| AC-2 | 每個資料標記（時間限制線、候選刻度）的位置等於其時間在該圖時間軸上的位置，誤差 ≤ 0.6 px | 測試（C2） |
| AC-3 | Departure Clock：刻度數等於最後一輪候選數；時間軸涵蓋全部候選；`alt` 與說明文字寫出第一個與最後一個出發時間、間隔與個數，且與結果相同 | 測試（C3） |
| AC-4 | Daylight Window 的放大區間由資料計算（15 分鐘格、前後各留 15 分鐘），涵蓋它畫出的每個時間；資料平移時區間跟著平移；`time_limit` 早於最晚抵達時標為民用暮光終 | 測試（C4，含平移 2 小時與 16:55 兩個變體） |
| AC-5 | Validation Matrix 每列的 PASS＋FAIL＋UNKNOWN 等於候選數；infeasible 時 FAIL 數等於 `fail_counts` | 測試（C5） |
| AC-6 | 輸出不含 `<script>`、事件屬性、`javascript:` 與 SVG 命名空間以外的 URL；CSS 只選取 `rg-` class | 測試（C6） |
| AC-7 | 只有 `visual.py` 用 `st.html`；`page.py`、`results.py` 等的禁用名稱清單不變且通過 | 既有測試＋新測試 |
| AC-8 | 輸出（含 SVG 文字與 `alt`）沒有 FORBIDDEN_WORDING 的任何詞 | 測試（C7） |
| AC-9 | 文字與底色的對比：螢幕與暗室投影（亮度加 0.04）全部 ≥ 4.5:1；亮室投影（加 0.10）全部 ≥ 3:1；狀態一律有文字或形狀，不只靠顏色 | 測試（C8）＋低對比截圖 |
| AC-10 | 民用暮光的時間不出現在畫面上（PlanResult 沒有這個值） | 測試 |
| AC-11 | 原有的 metric 卡片、規則說明、候選表、重新規劃紀錄的文字與順序不變 | 既有 AppTest |
| AC-12 | 示範頁的 Initial Page、S-01、S-06 兩個分頁的完整截圖，整頁的色彩、字型與狀態色一致 | 截圖 |

## 6. Implementation Plan

1. **Project Owner 接受本文件**，含第 8 節的 D9–D12。
2. **Design Authority**（依 Bindings）：
   - 判定 lane。建議 Lightweight：一個 execution unit，契約就是本文件，只涉及 Presentation Layer。若判為 Formal，就拆成三張票：visual 模組、results／page 接線、theme。
   - 寫 B4 Freeze 例外的範圍紀錄。
   - 把第 3 節寫成 SPEC-APP 的修訂與 UI_CR01_DELTA 第 15 節。
3. **Executor**：
   - 移植 `ridgeline.py` 為 `app/mtc_app/visual.py`。
   - 新增 `tests/test_app_visual.py`（AC-1～AC-10）。
   - 修改 `results.py`、`page.py`、`texts.py`、`.streamlit/config.toml`。
   - 依第 4 節調整三個既有測試檔。
4. **Self-verification**：完整 pytest、`check_ridgeline.py` 的同等測試，以及示範頁的截圖（AC-12）。
5. **Independent Review**（R1），通過後 commit；push、PR 與合併由 Project Owner 進行（RB-1）。
6. **交件準備**：
   - 重拍 UI 說明與 README 的圖。
   - 現場或同等投影機上看一次 S-01、S-06（D7）。
   - 依 Bindings 重跑 release gate。

## 7. 這次發現的問題（Findings）

| # | 問題 | 處理 |
| --- | --- | --- |
| F-1 | **民用暮光的時間不在 PlanResult 裡。** EV-DUSK 只有來源、版本與涵蓋範圍；結果只帶 `time_limit` = min(民用暮光, 最晚抵達)。先前的探索稿從示範 fixture 讀到 17:20，CR 文件也寫成「已在計畫結果裡」，那是錯的，已更正 | 不顯示暮光的時間；用 `time_limit` 與 `latest_arrival` 的比較標示時間限制來自哪一個界線（第 3.5 節）。要顯示暮光時間，必須改資料模型，不在本次範圍（D9） |
| F-2 | **顯示精度。** `fmt_time` 捨去秒數；餘裕依秒計算再取整分鐘（CL-APP-16）。S-01 的保守抵達其實是 16:51:57，餘裕 483 秒顯示「8 分」，但畫面上 17:00 − 16:51 看起來是 9 分。S-06 的 16:45 候選：保守 17:01:57，餘裕 −117 秒顯示「-2 分」，看起來是 1 分 | 不改後端數值與格式。圖形位置用秒，標籤用產品的分鐘格式；加上 TX-VIS-PRECISION 說明（D10） |
| F-3 | **Departure Clock 的範圍與 `aria-label`。** 探索稿寫死 06:00–17:30，`aria-label` 寫「06:00 到 17:30 的 44 個候選」，但候選其實是 06:00–16:45 | 時間軸改由資料計算（第一個候選的整點到最晚者後的半點）；`alt` 改為實際的候選範圍、間隔與個數，與說明文字同源（AC-3） |
| F-4 | **Daylight Window 的放大區間寫死為 16:30–17:30** | 改由資料計算：S-01 為 16:30–17:15，S-06 為 16:15–17:30，平移 2 小時的變體為 14:30–15:15（AC-4） |
| F-5 | **低對比環境。** 原本的色票在亮室投影下，有 11 組文字低於 4.5:1，紅色文字只有 3.25:1 | 紅色改為 `#FF8577`、次要文字改為 `#B2C1C5`、主色改為 `#A24B0E`。暗室全部 ≥ 4.5:1，亮室全部 ≥ 3:1。若要在亮室也全部達到 4.5:1，紅色會變成粉紅色、失去語意，所以不採用；改為靠形狀與文字雙重表示（D11） |
| F-6 | **資訊重複。** 新元件與原生元件可能重複 | 見第 9 節的逐項處理 |
| F-7 | `st.html` 會移除內嵌的 `<svg>` | 一律用 SVG data URI 的 `<img>`，圖片有 `alt` |

## 8. 待 Project Owner 決定

| # | 決定 | 建議 |
| --- | --- | --- |
| D9 | 接受 F-1 的做法：不顯示民用暮光的時間，只標示時間限制的來源界線 | 接受；改資料模型不在 MVP+ 範圍 |
| D10 | 接受 TX-VIS-PRECISION 的說明文字 | 接受 |
| D11 | 接受 AC-9 的對比標準（暗室 4.5:1、亮室 3:1，加上非顏色的狀態表示）與 F-5 的色票調整 | 接受，並在現場投影機上看一次 |
| D12 | 不可行時以 Validation Matrix 取代「各規則的 FAIL 統計」表（改 `test_app_results.py` 的對應斷言） | 接受；避免同一組數字出現兩次 |

## 9. 重複資訊的處理

| 新元件 | 與原生元件的關係 | 處理 |
| --- | --- | --- |
| Departure Clock | 原本的四張卡片 | 卡片保留為唯一顯示這四個值的地方；儀表只畫刻度、限制與指針，限制旁只有一個時間字 |
| Daylight Window | 卡片的出發與抵達時間 | 圖中的時間標籤是圖的一部分（出發、抵達、限制要標在軸上才看得懂）；餘裕標在括號上。可接受的重複 |
| Mission Validation | 逐條規則各自的狀態標籤 | 總覽與明細：燈號只有名稱與狀態，理由與證據只在下方明細 |
| Validation Matrix（infeasible） | FAIL 統計表 | **取代**（D12） |
| Validation Matrix（plan） | 收合的「全部候選」表 | 總覽與明細；候選表預設收合 |
| Brand band | 標題 | 沒有文字，不重複 |

## 10. 限制

- PoC 在 Windows 的 Chrome 上截圖，寬 1100 px。低對比截圖是瀏覽器濾鏡（`contrast(0.6) brightness(1.15)`）的模擬，不是實際投影機。
- 對比度的投影模型：在兩個顏色的相對亮度上各加 0.04 或 0.10。這是估計。
- 示範情境只有一個日期；放大區間隨資料改變的證據，一部分來自只用於繪圖的平移變體，不是規劃器的輸出。
- 工時是估計值。
