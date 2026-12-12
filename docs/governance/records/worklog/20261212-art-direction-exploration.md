# Worklog — W-ART-DIRECTION：視覺識別與 Art Direction 探索（CR-02 補充）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-ART-DIRECTION |
| Lane | Lightweight（Bindings 第 4 節）；產出是設計探索文件、樣稿與獨立 PoC，不是實作 |
| 高風險類別 | 無（文件與獨立樣稿；不改產品程式；只執行示範後端與合成資料） |
| 狀態 | **探索完成，等待 Project Owner 裁決 D4–D8** |
| 起點（基線） | 本機分支 `record-pr101-merge` 的 `d3c4dbd`（沒有 push） |
| 日期 | 2026-12-12（`+08:00`） |

## 1. Contract reference

- **Project Owner 的 brief**（2026-12-12，「CR-02 — Visual Identity & Art Direction Exploration」，附參考檔 `MTC_Art_Direction.html`）：至少三個視覺差異明顯的 high-fidelity 方向；使用同一份實際的 S-01、S-06 資料，不得自行產生或修改數值、狀態與驗證結果；招牌元件 Departure Clock、Daylight Window、Mission Validation、Rider Intelligence、Route Brief、Topographic Identity、Evidence & Traceability；交付 mockup、實際渲染的截圖、內嵌全部資源的 HTML 比較頁、設計理由、design tokens 與元件規格、Streamlit 可行性、成本／風險／測試影響／規格差異、推薦與最小範圍。只做 Design Exploration，不改凍結的程式、不解除 B4 Freeze、不改後端、Agent、驗證規則與資料模型。
- **上位限制**：同 W-UI-REDESIGN-PROPOSAL 第 1 節。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。沒有派 subagent。

## 3. Work performed

1. 在瀏覽器中開啟參考檔，切換四個方向閱讀；只取方向，不複製其 HTML。附件的假數值（06:30、P50／P90、279 GPX 等）不使用。
2. `extract_scenarios.py`：以時鐘 2026-11-21 20:00+08 執行示範後端 `run.start_plan`，取 `feasible-attached`（S-01）與 `replan-infeasible`（S-06），用產品的格式化函式輸出 `scenarios.json`。數值與先前存下的示範畫面文字一致。
3. 三個方向（`concepts.py`、`concepts.css`）：A 稜線、B 山徑誌、C 管制塔，各畫 S-01 與 S-06。
4. 比較頁（`build_comparison.py` → `index.html`，約 1.0 MB）：WCAG 對比度由 CSS tokens 計算；截圖以 base64 內嵌。
5. 瀏覽器檢查（1280 × 900）後修正：A 儀表標籤重疊、規則標籤換行、證據圖文字太小、S-06 大字；B 側欄、日弧標籤、腳註上標；C 證據表欄寬；單頁模式的水平捲動。
6. Streamlit PoC（`poc-streamlit/`，8511 埠）：發現 `st.html` 移除內嵌 `<svg>`，改用 SVG data URI 的 `<img>` 後正常（見 CR 第 3 節）。
7. 截圖（`capture_art.py`，headless Chrome）：六個畫面寬 1280 px、PoC 兩張寬 1100 px，256 色量化後共約 620 KB。
8. 紀錄：`docs/cr/CR-02-art-direction.md`。
9. `.claude/launch.json`（未追蹤，不 commit）新增 `art-static`（8510）與 `poc-art`（8511）。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 資料一律從示範後端實際執行取得，再用產品的格式化函式輸出 | brief 要求不得自行產生或修改數值 |
| D-2 | S-06 沒有可行出發時間，大字顯示「––:––」，不補數字；代表性失敗候選的餘裕不顯示 | 畫面上沒有的值不虛構；代表候選不是建議 |
| D-3 | 民用暮光 17:20 與 44 個候選只在探索稿中顯示，並列為待裁決的 D6 | 它們在計畫結果中，但現行畫面沒有顯示，屬於 UI 規格變更。**更正（2026-12-12，W-MVP-PLUS）**：候選在計畫結果中；民用暮光的時間不在（17:20 取自示範 fixture），見 `20261212-mvp-plus-proposal.md` |
| D-4 | 依 D-19 在文件中寫出推薦（A＋C 矩陣、MVP），但不代為裁決 | 需要 PG-2 與 B4 Freeze 的例外，是 Project Owner 的決定 |
| D-5 | 不採用 ui-ux-pro-max design-system 查詢傳回的配色 | 結果是音樂與娛樂類，與本產品不符 |
| D-6 | 文件放在 `docs/cr/`，作為 CR-02 的補充；不改 `docs/ui/` 與 `prototype/` | 凍結的基線 |

## 5. Verification

- 數值：`scenarios.json` 對照先前存下的示範畫面文字（S-01：16:45／16:51／16:51／17:00／8 分、油量檢查點；S-06：44 個候選全部不可行、規則 1 不通過 1 個、規則 2 不通過 44 個、16:30、2.3／2.4 公升、規則 4 UNKNOWN、兩輪休息 5→10 分鐘）。
- 比較頁：瀏覽器中切換方向與情境正常；8 張內嵌圖片全部載入；目錄連結全部有對應的段落；沒有水平捲動。
- PoC：S-01、S-06 都在 `layout="centered"` 下正常顯示（截圖）。
- 用語：三個方向的畫面中，禁用詞（P90、百分位、分位數、警特報、Google Maps、已驗證、經過驗證、只留在、不寫入磁碟、P50）命中 0。比較頁的說明文字在介紹參考附件時提到「P50／P90」兩次，說明為什麼改掉。
- 金鑰與私人內容（只看是否命中）：資料夾內文字檔的金鑰樣式、本機使用者路徑、電子郵件、頁面連結、座標樣式命中 0；「token」只出現在 design tokens 的說明。8 張 PNG 沒有影像以外的 chunk。
- 沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml` 或根目錄的 `.streamlit/`（`git status` 確認）。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | D4–D8 待裁決 | Project Owner |
| C-2 | MVP 需要 PG-2 與 B4 Freeze 的例外、改兩處測試的禁用名稱、重拍 UI 說明、重跑 release gate、重新演練；離 12/24 交件約 12 天 | Project Owner |
| C-3 | 只在 Windows 的 Chrome 截圖；沒有在實際投影機上看過深色介面 | Project Owner（D7） |
| C-4 | 本機 commit 沒有 push（含 `33b520b`、`d3c4dbd` 與本次） | Project Owner（RB-1） |

## 7. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。沒有啟動正式入口 `app/main.py`；只執行示範後端與合成資料。
- 外部服務：沒有呼叫任何 API；沒有支出。比較頁另外發布成 claude.ai 的私人頁面（只有 Project Owner 本人能開啟），上傳前通過第 5 節的檢查；頁面連結不記在 repo 裡。
