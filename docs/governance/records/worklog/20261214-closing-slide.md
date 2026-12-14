# Worklog：W-CLOSING-SLIDE（期末簡報第 27 頁改為結束頁）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight（acceptor 的直接指示即 Outcome Contract） |
| 分支 | `final-slides-fr4-wording`（與 W-FR4-WORDING 同一分支，一起重新產生投影片） |
| 日期 | 2026-12-14 |

## 1. Contract reference

- **acceptor 原文**：「我想調整簡報，我們如果把最後一頁拿掉呢？ 感覺沒有必要。就做結束說明就好了。」（2026-12-14）
- **起因**：第 27 頁「Demo 與執行方式」以 5 行指令為主（建立環境、安裝、pytest、兩個入口），現場報告用不到；執行方式已在 `README.md` 與 `DESIGN.md` §10。
- **契約細節**（D-89，派工者依 D-19 取建議的做法）：
  1. **頁數**：第 27 頁原位改成結束頁，總頁數仍是 27。其他 26 頁的投影片文字與備忘稿不變（W-FR4-WORDING 對第 6 頁的修改除外）。
  2. **結束頁內容**：
     - 拿掉指令區塊與其下方的註（「示範入口不需要金鑰……」那一行）。
     - 保留「謝謝，歡迎提問」與 repo 的那一行（`github.com/yotsubamomo/moto-touring-copilot · README.md · DESIGN.md`）。
     - 可以加一行指引，例如「執行方式與限制：README.md、DESIGN.md」。
     - 不新增其他事實或數字。
     - 頁的分區標籤「結尾」與深色底保留。
     - 標題由 Executor 決定，例如「謝謝聆聽」或「結語」。
  3. **備忘稿**（`docs/final/build_final_slides.py` 第 27 頁的 notes；`docs/final/final-slides-script.md` §27 由同一字串產生）改為結束說明，約 15–25 秒。
     - 可以用一兩句回顧本專題的重點，但只能取自既有投影片上的文字，例如第 25 頁的貢獻或第 1 頁的副標。
     - 然後致謝、請大家提問。
     - 不再念執行指令。
  4. **精簡版講稿**（`docs/final/final-slides-script-short.md`）同步更新：
     - 第 27 頁的標題與要念的句子；
     - 第 1 節總表第 27 列、累計與合計；
     - 檔首的合計句與「來源」的版本說明；
     - 第 3 節若有第 27 頁的列，也一起更新。

     精簡版的投影片合計仍不超過 450 秒，「只剩 6 分鐘時」仍不超過 360 秒。字數與秒數照檔內寫的方法，由腳本計算。
  5. **不改的東西**：`README.md`、`DESIGN.md`、`docs/final/dic3/`（W-FR4-WORDING 的資訊圖表除外）、`docs/final/video/`（已上傳的影片仍是舊的第 27 頁）、`docs/final/demo-walkthrough/`、`docs/final/handover-evidence/`、`docs/final/live-demo-script.md`、`app/`、`src/`、`tests/`。
  6. **pptx 的屬性**：author／last_modified_by 等欄位維持空白。
  7. **用語**：遵守 `CLAUDE.md` 的用語規則。
- **可修改的檔案**：
  - `docs/final/build_final_slides.py`（第 27 頁那一段）
  - `docs/final/final-slides.pptx`、`docs/final/final-slides-script.md`（重新產生）
  - `docs/final/final-slides-script-short.md`（上列各處）
  - 本 worklog

  決定紀錄檔由派工者 commit。
- **前提**：重新產生要用到 PowerPoint；acceptor 開著 `final-slides.pptx` 時不執行，也不關閉 acceptor 的 PowerPoint（同 W-FR4-WORDING 第 5 節）。
