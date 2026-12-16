# W-SLIDES-ETA：第 14 頁加入 ETA 時間軸示意（2026-12-16）

## 1. 契約（派工者）

- **來源**：D-101（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 原文：「好，第 14 頁也改」。D-101 把 D-100 的範圍擴充到第 14 頁；D-100 的其他限制照舊（維持 27 頁、順序不變、不大幅改備忘稿、不改技術事實與結論）。
- **內容（派工者提出、acceptor 接受）**：保留現有公式與「ETA_safe 不是 P90」說明框；以概念示例的時間軸取代右側「短停留／長停留」兩個說明框，兩者的內容濃縮成一行保留；示例：08:00 出發、騎乘 180 分、休息 30 分 → ETA_typ 11:30；餘裕 0.20 × 180 = 36 分 → ETA_safe 12:06；休息不乘餘裕；標示「概念示例，非實驗數據」與「預設餘裕 0.20」；備忘稿不改。
- **lane**：Lightweight，一個 execution unit。
- **Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-101 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以 `py -3` 執行；比較與匯出沿用 W-SLIDES-VIS 放在 session scratchpad `slides-vis/` 的 `cmp.py`、`cmpx.py`、`export.ps1`（未修改），本次的副本放在 `slides-vis/eta/`，都不進 repo。

## 3. 前置與基線重建

- 開始前確認：沒有 `docs/final/~$final-slides.pptx`、沒有 `POWERPNT` 程序、`git diff --quiet HEAD -- docs/final` 為 0（HEAD `5ed2d1b`）。`docs/final/image.png`（acceptor 的未追蹤檔）沒有讀取、沒有修改、沒有 stage。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx 逐頁比較（`cmp.py`）：27 頁；slide XML、notesSlide XML、chart XML 全部相同，其他 part 全部相同；唯一的差異是第 20、22 頁圖表內嵌活頁簿的 `docProps/core.xml` 時間戳（2026-12-16T01:35:10Z → 01:50:44Z，`cmpx.py`），屬非內容差異。`final-slides-script.md` 重建後與 HEAD 相同（`git diff --quiet` 為 0）。

## 4. 改了什麼（只有 `docs/final/build_final_slides.py` 的第 14 頁段落）

- **左側公式區塊**：七行公式文字、字級（15 pt mono）、顏色不變；方塊由 6.9 × 3.6 吋縮為 6.0 × 2.8 吋（原本下半部是空白），讓出右側與下方的空間。
- **右側**：原本三個說明框（配速表、短停留 3–180 秒、長停留 ≥180 秒）改為一個白底細框的「概念示例」時間軸面板：
  - 標頭：「概念示例，非實驗數據」（DARK_ORANGE，粗體）與「示例採預設餘裕 0.20（資料足夠時由留一趟算出）」（MUTED）。
  - 長條（矩形 shape，比例尺 246 分 = 5.45 吋，依分鐘數等比例）：TEAL「騎乘 180 分（移動＋短停留）」、GREY「休息 30 分」、ORANGE「+36 分」。
  - 刻度與標籤：長條上方「08:00 出發」（左）與「ETA_typ 11:30」（右對齊到 11:30 刻度左側）；長條下方「ETA_safe 12:06」（右對齊到 12:06 刻度左側）。11:30 在上、12:06 在下，不會互相重疊。
  - 騎乘長條正下方一條 ORANGE 細線只橫跨騎乘的 180 分，標「× 0.20（只乘騎乘）= 36 分」，讓 +36 分明顯只來自騎乘。
  - 兩行算式：「ETA_typ 11:30 = 08:00 + 騎乘 180 分 + 休息 30 分」「餘裕 36 分 = 0.20 × 騎乘 180 分；休息不乘餘裕」。
  - 圖例：TEAL「騎乘（移動＋短停留）」、GREY「休息（長停留）」、ORANGE「安全餘裕」。
- **濃縮保留的兩行**（公式與時間軸下方、跨全寬的 CARD 底框）：「**配速表**：每個類別 C1／C2／C3 兩個數字（移動速度中位數、短停留比例）」；「**短停留 3–180 秒**（紅燈、車流）計入配速表，作為停等寬放；**長停留 ≥180 秒**（休息、加油、拍照）不進配速表，規劃時安排」。原三框的每一項內容（兩個數字是什麼、短停留的例子與「停等寬放」、長停留的例子與「不進配速表，規劃時安排」）都保留。
- **「ETA_safe 不是 P90」說明框**：位置、大小、文字不變（第 7 節的 XML 比較只有 slide XML 不同；文字核對見第 6 節）。
- **備忘稿**：不改。
- 顏色只用 builder 既有常數（TEAL、GREY、ORANGE、DARK_ORANGE、MUTED、INK、LINE、CARD、WHITE），沒有新增顏色。新增文字全部 13 pt，與本頁現有內容的最小字級（原說明框的 13 pt 內文）相同；頁首 kicker 與頁尾不在此列，未改。
- builder 沒有修改任何 helper；新增的 `TL_X`、`TL_W`、`TL_MIN`、`_tx()`、`BAR_Y`、`BAR_H`、`X_RIDE`、`X_TYP`、`X_SAFE` 只在第 14 頁段落使用。

## 5. 算式核對與出處

| 項目 | 計算 | 出處（DESIGN.md 行號，以本次讀到的版本為準） |
| --- | --- | --- |
| ETA_typ | 08:00 + 180 分（騎乘＝移動＋短停留）+ 30 分（休息）= 08:00 + 210 分 = 11:30 | 第 681 行 `eta_typ`：`departure_time` + 累計的（`typ_seg_time_s` + `stop_allow_s`）+ `break_time_s` |
| 餘裕 | 0.20 × 180 分 = 36 分；休息 30 分不乘 | 第 682 行 `eta_safe`：`eta_typ` + `margin_coeff` × 累計的（`typ_seg_time_s` + `stop_allow_s`）；「休息不乘餘裕係數。不是 P90。」；第 766 行 §6.1 `ETA_safe(k) = ETA_typ(k) + margin_coeff × RIDE(k)` |
| ETA_safe | 11:30 + 36 分 = 12:06（若錯誤地連休息一起乘：0.20 × 210 = 42 分 → 12:12，圖上不是這個值） | 同上 |
| 預設餘裕 0.20 | `margin_basis` = `default` 時 `margin_coeff` 固定 0.20；計入的折數少於 8 時用預設值 | 第 631、632 行；第 652 行（契約檢查 6）；第 774 行（§6.1 餘裕係數的規則，含「沒有覆蓋率的保證」） |
| 時間軸比例 | 總長 180 + 30 + 36 = 246 分對 5.45 吋；騎乘 3.99 吋、休息 0.66 吋、餘裕 0.80 吋 | builder `_tx()` |

我自己再核一次：180 + 30 = 210 分 = 3 小時 30 分，08:00 + 3:30 = 11:30；0.2 × 180 = 36；11:30 + 0:36 = 12:06。

注意（不影響本次修改，列為待確認）：DESIGN.md 第 1676 行記錄研究用配速表的 `margin_coeff` 也是 0.20，但 `margin_basis` 是 `loo_rule`（由留一趟算出，數值恰好等於預設值）。投影片寫的是「示例採預設餘裕 0.20（資料足夠時由留一趟算出）」，沒有宣稱騎士實際的係數；但若現場被問到「你的係數是多少」，正確的回答是研究用配速表依留一趟算出的值也是 0.20，而不是「用了預設值」。

## 6. PNG 核對

- 以 PowerPoint COM 唯讀、無視窗開啟（`export.ps1`：`Presentations.Open(path, $true, $false, $false)`），匯出第 14 頁 1920×1080 PNG，關閉簡報並 `Quit()`；匯出前腳本確認沒有 `POWERPNT` 程序。`Quit()` 後 `POWERPNT` 會殘留數秒，之後確認已結束、也沒有 `~$final-slides.pptx`。
- 第一輪目視：沒有溢出、重疊、截斷；11:30、12:06、+36 分三個標籤分別在長條上方、下方與長條內，互不重疊。只做兩個微調（標頭下移 0.04 吋、圖例方塊上移 0.02 吋，文字不變）後重建、重新匯出。
- 第二輪目視：同上，沒有問題。「ETA_safe 不是 P90」說明框最後的「值。」換到第二行，這是既有的現象：以同一腳本匯出 HEAD 的第 14 頁（`slides-vis/eta/headpng/slide14.png`），同樣換行；說明框未修改。
- 圖檔（session scratchpad，不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-vis\slide14.png`。

## 7. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果，`cmp.py`）：27 頁；只有第 14 頁的 slide XML 不同；第 14 頁 notesSlide 相同；其他 26 頁相同；所有非 slide 的 part 相同。第 20、22 頁內嵌活頁簿的差異只有 `core.xml` 時間戳（每次建置都會變，第 3 節）。
- **講稿 md**：`final-slides-script.md` 與 HEAD 相同（`git diff --quiet HEAD` 為 0），不在 commit 內。
- **用語檢查**：`git diff -U0 HEAD -- docs/final/build_final_slides.py` 的 43 行新增行以 `Select-String` 檢查 `P90`、`百分位`、`覆蓋率`、`Google`、`警特報`、`已驗證`、`只留在`、`實際係數`：0 筆。既有的「ETA_safe 不是 P90」說明框沒有改。
- **未執行**：pytest（`docs/final` 沒有對應的測試）；投影機上的實際可讀性 NOT VERIFIED（只以 1920×1080 PNG 目視）；PowerPoint 以外的檢視器 NOT VERIFIED。

## 8. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有讀取 `docs/final/image.png`；沒有呼叫 API、沒有啟動 Streamlit、沒有 pip install、沒有跑 experiments 腳本。
- 修改的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`（389297 → 390231 bytes）、本 worklog。
- 尚待確認：acceptor 報告前以 PowerPoint 實際翻閱第 14 頁；第 5 節最後一段關於研究用配速表 `margin_coeff` 恰為 0.20（`loo_rule`）的口頭回答。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `cwa-refresh-20261215` 上 path-limited commit 上述三個檔（SA-1）；不 push。

## 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 46}`，與 Bindings 一致。
- Executor commit `d31b3c6`：三個檔，path-limited；message 無 Claude 標記；未 stage `.claude/launch.json`、zip、pdf、`docs/final/image.png`（acceptor 表示保留）；未 push。
- 派工者以 Read 看過 `slide14.png`：公式與「ETA_safe 不是 P90」框保留；時間軸標示「概念示例，非實驗數據」；+36 分以橘線標明只乘騎乘 180 分；11:30、12:06、+36 分沒有重疊；原短停留／長停留的意思保留在下方一框。
- 派工者核對 DESIGN.md 第 1676 行：研究用配速表 `margin_coeff` 0.20，`margin_basis` 是 `loo_rule`。現場若被問到係數，回答「依留一趟算出是 0.20」，不說「用預設值」。
- 未驗證：PowerPoint 實機翻閱與投影機可讀性，留給 acceptor。
