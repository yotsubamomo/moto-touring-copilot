# W-SLIDES-MODEL：投影片寫出 Planner 使用的 LLM 模型（第 8、9、10 頁；2026-12-16）

## 1. 契約（派工者）

- **來源**：D-105（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 指示（2026-12-16）：「然後架構圖和簡報，我忘了說，應該要把我們用的llm model 寫上去」。
- **派工者的細節**（D-19 取建議做法）：第 8 頁架構圖的 Planner 方塊、第 9 頁的 Planner 區、第 10 頁正式入口方塊寫出 `claude-sonnet-5-5`（Anthropic API）；第 10 頁只放回模型名稱，啟動指令仍留在備忘稿；第 21 頁（E2 設計）若尚未寫出模型，依查證加註 A1–A3 使用同一模型；示範入口仍標示不呼叫模型。備忘稿不改；DESIGN.md 的架構圖不在本項。不得改動任何數據、結論、流程與限定語；字級不小於各頁現有最小字級，不溢出、不重疊。
- **Lane**：Lightweight，一個 execution unit。**Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-105 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以 `py -3` 執行。比較與匯出沿用 W-SLIDES-FINAL 的 `cmp.py`、`cmpx.py`、`export.ps1`（未修改，複製到 session scratchpad `slides-model/`），另寫 `txtdiff.py`（逐頁比較文字 run 與字級）；都不進 repo。
- 同時進行的另一個 work item（W-QA-MERGED）的 `docs/final/final-slides-qa.md` 與其 worklog：沒有讀取、沒有修改、沒有 stage。

## 3. 查證（模型）

| 出處 | 內容 |
| --- | --- |
| `DESIGN.md` 第 1162 行 | 「模型依 PD-5 的決定是 `claude-sonnet-5-5`」 |
| `DESIGN.md` 第 1164 行 | LLM 選型（PD-5）：「已選定 `claude-sonnet-5-5`」（`decisions/decision-20261120-pd5-model.md`） |
| `DESIGN.md` 第 1437 行 | PD-5（Planner 的模型）「已選定 `claude-sonnet-5-5`」；「E2 第一階段凍結的 `MODEL` 也是它」 |
| `DESIGN.md` 第 890 行 | E2 設計：「三組使用同一個模型、同一組設定與同一份輸出格式」 |
| `src/moto_copilot/planner/llm/budget.py` 第 68 行 | `MODEL = "claude-sonnet-5-5"`（docstring：「LM-1 / PD-5: the one model of the Planner」） |

結論：Planner（正式入口）使用 `claude-sonnet-5-5`，經 Anthropic API 呼叫；E2 的三組使用同一個模型，也是它。

## 4. 前置與基線重建

- 開始前確認：沒有 `docs/final/~$final-slides.pptx`、沒有 `POWERPNT` 程序、`git status` 中 builder 與 pptx 沒有變更（HEAD `07939bf`）。`docs/final/image.png`（acceptor 的未追蹤檔）沒有讀取、沒有修改、沒有 stage。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx（`git show HEAD:` 取出）比較（`cmp.py`）：27 頁；slide XML、notesSlide XML、chart XML 與其他 part 全部相同；唯一的差異是第 20、22 頁圖表內嵌活頁簿的 `docProps/core.xml` 時間戳（2026-12-16T02:15:38Z → 02:55:57Z，`cmpx.py`；entry times 相同），屬非內容差異。`final-slides-script.md` 重建後與 HEAD 相同（`git diff --quiet` 為 0）。

## 5. 每頁的修改

| 頁 | 結果 | 內容（`txtdiff.py`：基線 → 新版的文字 run 差異） |
| --- | --- | --- |
| 8 | 改了 | 架構圖 ③ 的 Planner 方塊：在「Planner（單一 LLM）」之後加一行「claude-sonnet-5-5（Anthropic API）」（11 pt，深橘色；本頁現有最小字級 11 pt）。其餘三行原文不變（「UNDERSTAND・REPLAN・EXPLAIN」「由主程式呼叫；不選擇工具」）。方塊位置與尺寸不變；方塊的內距 0.06 → 0.04 吋、標題行段後 2 → 0 pt，讓四行容得下 |
| 9 | 改了 | 左側 Planner 區：在「唯一的 LLM」之後加兩行「claude-sonnet-5-5」（14 pt 粗體，深橘色）、「經 Anthropic API 呼叫」（13 pt；本頁現有最小字級 13 pt）。「唯一的 LLM」的段後間距移到新的第二行之後。其他文字不變 |
| 10 | 改了 | 正式入口方塊第三行「呼叫模型」→「呼叫 claude-sonnet-5-5」（12 pt，粗體深橘色，與原行相同）。「正式入口」「Planner 經 Anthropic API」不變；啟動指令（`app/main.py --config`）沒有放回，仍只在備忘稿。示範入口方塊「Planner 是腳本／不呼叫模型・不需要金鑰」與底部「示範入口的 Planner 步驟是腳本，不呼叫模型」不變 |
| 21 | 沒有改 | 頁面已有「三組同模型 claude-sonnet-5-5、同設定、同輸出格式」（builder 第 994 行附近），與 DESIGN.md 第 890、1437 行一致，不需加註 |

- 其他頁與所有備忘稿沒有改；數據、結論、流程與限定語沒有改。
- Builder 的註解：第 10 頁原註解「W-SLIDES-FINAL (D-102): the start commands and the model name moved to the speaker notes」改為只寫 start commands（模型名稱已放回投影片），並在三處加上 `W-SLIDES-MODEL (D-105)` 的註解。註解不影響輸出。

## 6. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果，`cmp.py`）：27 頁；有差異的只有第 8、9、10 頁的 slide XML；第 20、22 頁只有內嵌活頁簿的時間戳（第 4 節）；所有 notesSlide 相同；非 slide 的 part 相同。最後一次重建（只改註解）與匯出 PNG 用的那一版比較，slide 與其他 part 全部相同（只有活頁簿時間戳）。
- **講稿 md**：`final-slides-script.md` 與 HEAD 相同（builder 只把備忘稿寫進 md；`git diff --quiet` 為 0）。
- **`testzip()`**：None；157 個 part（與 W-SLIDES-FINAL 相同）。pptx 246537 → 246648 bytes。
- **PNG 核對**：以 PowerPoint COM 唯讀、無視窗開啟（`export.ps1`：`Presentations.Open(path, $true, $false, $false)`；腳本先確認沒有 `POWERPNT` 程序），匯出第 8、9、10 頁 1920×1080 PNG，關閉自己開的簡報並 `Quit()`；`Quit()` 後程序約數秒內自行結束，之後確認沒有殘留 `POWERPNT` 程序與 `~$final-slides.pptx`。
  - 第一輪：第 9 頁「claude-sonnet-5-5（Anthropic API）」（13 pt 單行）在「API）」前換行；第 8 頁新行（11 pt 粗體）幾乎貼齊方塊左右邊框。修正：第 9 頁拆成「claude-sonnet-5-5」與「經 Anthropic API 呼叫」兩行；第 8 頁新行改為非粗體。
  - 第二輪目視（第 8 頁另裁切放大 Planner 方塊）：三頁都沒有溢出、重疊或截斷；第 8 頁四行都在方塊內，左右留有空白；第 10 頁「呼叫 claude-sonnet-5-5」單行容得下。
- **字級**：第 8 頁新行 11 pt（本頁最小 11）；第 9 頁 14、13 pt（本頁最小 13）；第 10 頁 12 pt（與原行相同，本頁最小 11）。
- **未執行**：pytest（`docs/final` 沒有對應的測試）；投影機上的實際可讀性 NOT VERIFIED；PowerPoint 以外的檢視器 NOT VERIFIED。

## 7. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有讀取 `docs/final/image.png`；沒有呼叫 API、沒有啟動 Streamlit。
- 修改的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、本 worklog。`docs/final/final-slides-script.md` 重建後沒有變更。
- 圖檔（session scratchpad，不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-model\slide08.png`、`slide09.png`、`slide10.png`（另有 `zoom08.png`：第 8 頁 Planner 方塊的放大）。
- 尚待確認：acceptor 以 PowerPoint 實際翻閱第 8、9、10 頁。DESIGN.md 的架構圖不在本項（D-105）。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `cwa-refresh-20261215` 上 path-limited commit 上述三個檔（SA-1）；不 push。

## 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 51}`，與 Bindings 一致。
- Executor commit `9b5e412`：三個檔，path-limited；message 無 Claude 標記；未 stage 其他檔；未 push。
- 派工者以 Read 看過第 8、9 頁 PNG：Planner 方塊與 Planner 區寫出 `claude-sonnet-5-5`（Anthropic API），沒有溢出或重疊。第 10 頁依 Executor 回報與 PNG 匯出核對。
