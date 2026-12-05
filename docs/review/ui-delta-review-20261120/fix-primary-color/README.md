# 驗證證據：主要操作色修正（UI Delta Review 的 Blocking Finding）

> 依據：acceptor 2026-11-20 的 UI Delta Review 裁決「ACCEPT WITH FIXES」，唯一的 Blocking Finding 是主要操作色偏離 G3 Design System。
> 修正：branch `ui0-primary-color-theme`，commit `54aa0c3`（設定與回歸測試）、`f368c7e`（worklog）。只在 `.streamlit/config.toml` 新增 `[theme] primaryColor = "#1E40AF"`。
> Worklog：`docs/governance/records/worklog/20261120-ui0-primary-color.md`。
> 本頁只是這項 Finding 的驗證證據，**不是 UI Delta Gate 的裁決**；最終 PASS 由 acceptor 決定。
> 量測方式：重新啟動 `localhost:8501` 後，在內建瀏覽器（Chromium）中操作，以 `getComputedStyle` 讀色碼。Before 的數值與截圖取自修正前同一個 server 的同一套操作。

## 1. 強調色（acceptor 指示第 1、2 項）

| 元件 | Before | After | 截圖 |
| --- | --- | --- | --- |
| 「規劃」按鈕（靜止） | `rgb(197, 57, 72)` ≈ `#C53948`（紅） | `rgb(30, 64, 175)` = `#1E40AF` | `before-00`／`after-00` |
| 「規劃」按鈕（滑鼠停留或按下） | 未量 | `rgb(18, 40, 109)` ≈ `#12286D`（Streamlit 由主題色自動加深） | — |
| Radio 選取的圓點 | 紅 | `#1E40AF` | `before-00`／`after-00` |
| Tabs 選取中的標籤與底線 | 紅 | 標籤文字 `rgb(30, 64, 175)`，底線同色 | `before-01`／`after-01`、`after-06` |
| 焦點提示（日期欄位被鍵盤選取的段落與欄框） | 段落底色紅 | 段落白字配 `#1E40AF`，欄框 `#1E40AF` | `before-02`／`after-02` |
| 日曆彈窗中選取的日期 | 紅 | 藍 | `before-02`／`after-02` |

修正後在 s8、s13、s15 掃描整頁每個元素的 background、border、color、outline、box-shadow，都**找不到**舊的 `rgb(197, 57, 72)`（`after-*.json` 的 `oldPrimaryRemaining` 為空）。

## 2. 狀態色不變（指示第 3 項）

修正前後在同一情境量到的狀態標籤色碼**完全相同**（逐字比對 `before-*.json` 與 `after-*.json`：s8、s13、s15 皆 identical）。

| 標籤 | 文字 on 背景（Before = After） |
| --- | --- |
| FEASIBLE 可行、PASS 通過 | `rgb(12, 90, 68)` on `rgb(241, 251, 246)` |
| CONDITIONAL 有條件可行、高降雨機率提醒 | `rgb(149, 107, 15)` on `rgb(255, 250, 229)` |
| INFEASIBLE 不可行、FAIL 未通過 | `rgb(158, 48, 59)` on `rgb(255, 241, 242)` |
| UNKNOWN 無法判定 | `rgb(104, 98, 85)` on `rgb(245, 244, 242)` |
| 模擬 | `rgb(111, 51, 184)` on `rgb(248, 242, 255)` |

修正之前，主要按鈕的紅色與 INFEASIBLE／FAIL 的紅色同屬紅色系；修正後主要操作色與狀態色已經分開。

## 3. 對比（WCAG 相對亮度公式，由 computed RGB 計算）

| 組合 | 對比 |
| --- | --- |
| 白字 on `#1E40AF`（按鈕，After） | **8.72:1**（等於 `UI_DESIGN.md` §3 的數值） |
| 白字 on `#12286D`（按鈕停留或按下） | 13.55:1 |
| 白字 on `#C53948`（按鈕，Before） | 5.18:1 |
| `#1E40AF` on 白（Tabs 標籤、Radio 圓點） | 8.72:1 |

## 4. 375 px（指示第 4 項）

修正後重新以 375×812 執行 s8 的規劃，含 Validation 分頁與展開的全部候選表：`documentElement.scrollWidth` = `body.scrollWidth` = `stMain.scrollWidth` = 375 = 視窗寬度；沒有被裁切之外的超寬元素（0 個）。全部候選表仍只在自己的容器內橫向捲動（2 個元素被父容器裁切），與修正前相同。截圖：`before-05`／`after-05`、`after-06`。

## 5. 回歸測試

- 新增 `tests/test_streamlit_theme.py`。它驗證三件事：`[theme]` 只有 `primaryColor = "#1E40AF"`；`[browser]`、`[client]`、`[server]` 的值不變；設定檔只有這四個 section。Executor 另外用同樣的判斷式測過三種錯誤設定（色碼錯、多一個 `redColor`、缺少 `[theme]`），三種都會被擋下。
- 全套 pytest：`4791 passed`（Executor 執行；修正前是 4790，多出的 1 個是新測試）。Contracts CLI 四表 OK。
- 派工者重跑 `tests/test_streamlit_theme.py` 與 `tests/test_ui0_skeleton.py`：`59 passed`。

## 6. 範圍與未變更的項目

- 沒有修改 `app/`、G3 凍結基線（`prototype/index.html`、`docs/ui/*`）或治理檔案。
- 指示第 5 項：追問後表單不回填行程型態，已接受為非阻擋事項，沒有修改。
- 指示第 6 項：上一層 `../README.md` 第 4 節的 NOT VERIFIED 項目維持 NOT VERIFIED，本次沒有重新檢查，也沒有改成 PASS。
- 依 Bindings §5，Lightweight 工作不要求 independent audit，本次也沒有執行（不是 audit PASS）。
- 沒有 push、PR 或 merge，也沒有啟動 G-APP。本資料夾未追蹤，也沒有 commit。
