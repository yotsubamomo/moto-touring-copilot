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

## 2. Binding

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（Lightweight），以 subagent 派工；與 W-FR4-WORDING 是同一個 Executor，派工者在 W-FR4-WORDING 續做時以訊息追加本 work item |
| agentType | `gov-executor` |
| 觀測 | 本 agent 自身可見的 model 是 `claude-opus-5-5`（系統提示）；effort 與 agentId 本 agent 無法自行觀測，由派工者依 Bindings 第 3.6 節以 transcript 核對後補記 |
| Bounded assignments | 未使用 |

## 3. 做了什麼

1. 讀取：本 worklog 第 1 節、`docs/final/build_final_slides.py` 的 `new_slide`、第 1 頁、第 25 頁、第 27 頁與檔尾、`docs/final/final-slides-script-short.md` 全文。開始前確認沒有 POWERPNT 程序。沒有讀 `data/`，沒有執行 `experiments/`，沒有啟動 `app/`，沒有呼叫 API。
2. `build_final_slides.py` 第 27 頁原位改成結束頁（總頁數仍 27）：
   - `new_slide` 的分區標籤仍是「結尾」，深色底保留（深色頁本來就不顯示分區標籤，與舊版相同）。
   - **標題**：「結語」。
   - 標題上方一行「Moto Touring Copilot · 重機旅遊規劃顧問」、下方一行「依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據」：都是第 1 頁既有的文字，沒有新增事實或數字。
   - 拿掉指令區塊與其下方的註。
   - 保留「謝謝，歡迎提問」與 repo 那一行（文字與舊版相同）；加一行指引「執行方式與限制：README.md、DESIGN.md」。
3. **備忘稿**（`final-slides-script.md` §27 由同一字串產生）：「以上是我們的報告。總結來說，Moto Touring Copilot 依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據；數值由工具輸出填入，判定與排序由確定性程式執行。執行方式與限制都寫在 GitHub 的 README 與 DESIGN.md。謝謝大家，歡迎提問。」
   - 回顧取自第 1 頁的副標與第 25 頁第 1 項貢獻的說明文字；README 與 DESIGN.md 的那句取自舊的備忘稿。
   - 不再念執行指令。漢字 86 字，以精簡版的估算方式約 20 秒（在 15–25 秒內；英文詞不計）。
4. 與 W-FR4-WORDING 一起執行一次 `py -3 docs/final/build_final_slides.py`，重新產生 `final-slides.pptx` 與 `final-slides-script.md`。
5. **精簡版講稿**：
   - 第 27 頁標題改為「結語」，要念的句子：「以上是我們的報告。Moto Touring Copilot 依騎士自己的 GPX 配速、天氣、日照與加油，規劃一日行程，並說明每一項建議的依據。執行方式與限制在 README 與 DESIGN.md。謝謝大家，歡迎提問。」（57 字，13 秒）。
   - 第 1 節第 27 列、合計列；檔首的合計句與「來源」的版本說明。
   - 第 3 節沒有第 27 頁的列，「只剩 6 分鐘時」的表依新合計更新。
   - 數字由 session scratchpad 的腳本計算：只計 U+4E00–U+9FFF、U+3400–U+4DBF；每頁秒數 = ceil(字數 ÷ 4.5)。腳本先在修改前的檔上跑過，算出的每頁字數、秒數、累計、合計與第 3 節數字都與檔內一致，才用來算新數字。

## 4. Self-verification

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 其他頁不變 | python-pptx 比對舊版（`HEAD` 的 `final-slides.pptx`）與新版每一頁的投影片文字（含表格）與備忘稿 | 總頁數 27；改變的只有第 27 頁與第 6 頁（W-FR4-WORDING），其他 **25/25 頁相同** |
| 第 27 頁的改變 | 同一腳本列出差異 | 移除標題「Demo 與執行方式」、指令區塊與註；新增上述四行；「謝謝，歡迎提問」與 repo 那一行不變 |
| core properties | 同一腳本比對 12 項 | 全部相同；author 與 last_modified_by 都是空字串 |
| 完整講稿 | `git diff --word-diff docs/final/final-slides-script.md` | §27 只有標題與內文；另一處是 §6（W-FR4-WORDING）；檔首說明沒有變 |
| 第 27 頁渲染 | PowerPoint COM 把第 27 頁輸出成 1920×1080 PNG（session scratchpad），看圖 | 所有文字在頁面內，沒有重疊或溢出；字級：標題 44 pt、「謝謝，歡迎提問」30 pt、副標 18 pt、指引 15 pt、repo 13 pt |
| 精簡版時間 | 上述腳本，並檢查檔內寫出的所有數字 | 投影片合計 **1,898 字，約 433 秒（7:13）≤ 450 秒**，餘 17 秒；「只剩 6 分鐘時」省 87 秒，**1,511 字，約 346 秒（5:46）≤ 360 秒**，餘 14 秒；斷言通過，檔內數字與腳本一致 |
| 不新增事實 | 人工對照 | 第 27 頁與備忘稿的每一句都能在第 1 頁、第 25 頁或舊的第 27 頁找到 |
| 用語 | 掃描兩個 work item 改過的文字檔中新增的行與新增的投影片文字，找 CLAUDE.md 用語規則列出的六個詞（兩份 worklog 也一起掃） | 本 work item 的檔 0 命中；唯一的 1 筆在 W-FR4-WORDING 的 `build_dic3.py`，是 FR3 原有的否定說明，見該 worklog 第 4 節 |
| 金鑰與本機路徑 | 以派工列出的四種樣式掃描改過的文字檔全文（含兩份 worklog）與 pptx 的文字（本列不寫出樣式本身） | 0 命中 |
| 語法 | `py_compile` `build_final_slides.py`（`cfile` 指到 session scratchpad） | 通過；repo 內沒有 `__pycache__` |
| pytest | — | NOT RUN：本 work item 沒有改 `src/`、`app/`、`tests/` |

## 5. 沒做的

- **影片沒有重製**：`docs/final/video/` 不動，已上傳的影片仍是舊的第 27 頁（契約第 5 點）。
- **實際念讀計時：NOT RUN。** 精簡版的餘裕從 19 秒降到 17 秒，「只剩 6 分鐘時」從 16 秒降到 14 秒。
- **投影機上的可讀性**：只以 PNG 檢視。
- `final-slides-script.md` 的檔首說明由 `build_final_slides.py` 的固定字串產生，沒有提到 2026-12-14 的第 27 頁修改：契約只允許改第 27 頁那一段。
- `README.md`、`DESIGN.md`、`docs/final/live-demo-script.md` 照契約不動。
- Independent audit：完成且依 policy 未要求 independent audit（Lightweight；是否另派 audit 由派工者依 Bindings 決定）。

## 6. Commit

- 兩個 work item 分成兩個本機 commit，同一個檔只放在一個 commit：
  - 第一個 commit（W-FR4-WORDING）：DIC3 的 `build_dic3.py`、`infographic-a4.*` 與 `20261214-fr4-wording.md`。
  - **第二個 commit（本 work item）**：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、`docs/final/final-slides-script.md`、`docs/final/final-slides-script-short.md` 與本 worklog。前三個檔兩個 work item 都改到（第 6 頁屬 W-FR4-WORDING，第 27 頁屬本 work item），放在這個 commit。
- SHA 見回報與 `git log`。未 push。

## 7. 派工者紀錄（2026-12-14）

- **派工**：W-FR4-WORDING 的 Executor 在 acceptor 關閉 PowerPoint 之後續做時，由主 session 以訊息追加本 work item（D-89）。
- **Binding**（補第 2 節）：同一個 subagent，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 111}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`ad53336`；message 沒有 Co-Authored-By、Generated with 或 Claude 標記。
- **派工者的核對**：
  - `git diff --name-only 4b3549a ad53336` 只有契約允許的 5 個檔。
  - 自行以 PowerPoint 渲染第 27 頁並看圖。標題是「結語」，指令區塊已移除，保留「謝謝，歡迎提問」與 repo 那一行，加上「執行方式與限制：README.md、DESIGN.md」。文字沒有溢出；總頁數 27。
  - 精簡版講稿合計 1,898 字、約 433 秒；「只剩 6 分鐘時」約 346 秒。兩者都在上限內。
- **沒有做的**：
  - 實際念讀計時：NOT RUN。
  - 投影機上的可讀性：未確認（AC-9）。
  - 已上傳的影片仍是舊的第 27 頁。
- 本 worklog 在分支 `final-slides-fr4-wording`，本機 commit，沒有 push（RB-1）。
