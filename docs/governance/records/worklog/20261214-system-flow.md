# Worklog：W-SYSTEM-FLOW（期末簡報第 10 頁改為 System Flow）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight（acceptor 的直接指示即 Outcome Contract） |
| 分支 | `final-slides-system-flow`（自 `main` 的 `cb039f3`） |
| 日期 | 2026-12-14 |

## 1. Contract reference

- **acceptor 原文**：「我們的簡報是不是應該要有一張SYSTEM FLOW , 說明入口 , LLM AGENT(MODEL)  ，然後判斷執行輸出？」；主 session 回報兩個做法後，acceptor 選「Revise slide 10」（2026-12-14）。
- **起因**：`docs/final/final-slides.pptx` 第 10 頁「Flowchart：追問、重新規劃與例外」已畫出判斷與執行，但：
  - 沒有畫出 Streamlit 入口；
  - 只寫「LLM」，沒寫模型名稱（模型名稱只在第 17、21 頁）；
  - 流程停在「說明」，沒有接到畫面上的輸出。
- **契約細節**（D-86，派工者依 D-19 取建議的選項）：
  1. **範圍**：只改第 10 頁，總頁數仍是 27。其他 26 頁的投影片文字與備忘稿不變。修改 `docs/final/build_final_slides.py` 第 10 頁那一段，重新產生 `docs/final/final-slides.pptx`。
  2. **標題**：同時含「System Flow」與「Flowchart」兩個詞（課程要求的 Flowchart 仍可在投影片上找到），例如「System Flow（Flowchart）：入口、Planner（LLM）、驗證與輸出」。實際用字由 Executor 決定。
  3. **入口**：畫出 Streamlit 的兩個入口。
     - `app/demo.py` 示範入口：合成資料、腳本化的 Planner 回覆、不呼叫模型、不需要金鑰。
     - `app/main.py --config` 正式入口：Planner 經 Anthropic API 呼叫 `claude-sonnet-5-5`。
     - 兩個入口後接同一條流程。
  4. **LLM 步驟**：UNDERSTAND、REPLAN、EXPLAIN 標為 Planner（LLM），並在投影片上寫出正式入口的模型是 `claude-sonnet-5-5`。路線解析、候選評估、Validator 照舊標示不經 LLM。**不得**寫成 Planner 規劃工具呼叫：工具由主程式以固定順序呼叫，D-61。
  5. **保留現有內容**：缺條件→追問騎士、路線錯誤→明確錯誤、評估全部候選（每 15 分鐘）、Validator 規則 1–4、有可用計畫？、REPLAN 最多 2 次只調休息與加油、用盡→不可行報告、說明（模板＋EXPLAIN，規則 5 通過才附加），以及頁尾的例外出口。
  6. **輸出**：流程終點接到 Trip Result 區的兩個分頁（Trip Result 分頁、Validation & Replanning 分頁）。追問、錯誤與不可行報告在畫面上的位置，只寫能在來源中找到的內容（第 18 頁投影片文字、`docs/final/ui-guide/index.html`、`app/` 的程式碼）；找不到就不寫。
  7. **事實來源**：只取自 repo 既有內容，不新增事實。來源包括第 9、17、18 頁的投影片文字、完整講稿、`DESIGN.md` §3／§3.1／§10、`app/` 與 `src/moto_copilot/planner/llm/` 的程式碼。遵守 `CLAUDE.md` 的用語規則。
  8. **可讀性**：
     - 投影片上的字不小於 11 pt（是／否標籤）；方塊內的字不小於 12 pt。
     - 不溢出方塊或頁面；箭頭不穿過文字。
     - 以實際渲染的 PNG 檢查。
  9. **講稿**：第 10 頁的備忘稿（`build_final_slides.py` 的 notes）與 `docs/final/final-slides-script.md` §10 一起改，兩者內容一致。`docs/final/final-slides-script-short.md` 要同步更新這幾處：
     - 第 10 頁的標題與要念的句子；
     - 第 1 節總表的這一列、累計與檔首的合計；
     - 第 3 節「快速帶過」這一列與「只剩 6 分鐘時」的合計；
     - 檔首「來源」的版本說明。

     精簡版的投影片合計仍不超過 450 秒，「只剩 6 分鐘時」仍不超過 360 秒。字數與秒數照檔內寫的方法，由腳本計算。
  10. **不改的東西**：
      - 不重製影片：`docs/final/video/` 不動。已上傳的影片仍是舊的第 10 頁，記在本 worklog 的「沒做的」。
      - `docs/final/demo-walkthrough/`、`docs/final/handover-evidence/`、`DESIGN.md`、`docs/ui/`、`prototype/`、`app/`、`src/`、`tests/` 都不動。
  11. **pptx 的屬性**：author／last_modified_by 等欄位維持空白，與目前的檔案相同。
- **可修改的檔案**：
  - `docs/final/build_final_slides.py`（第 10 頁那一段）
  - `docs/final/final-slides.pptx`（重新產生）
  - `docs/final/final-slides-script.md` §10
  - `docs/final/final-slides-script-short.md`（上列各處）
  - 本 worklog

  決定紀錄檔與 W-MVP-HANDOVER worklog 由派工者 commit。
