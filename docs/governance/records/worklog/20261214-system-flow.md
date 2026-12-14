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

## 2. Binding

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（Lightweight），以 subagent 派工 |
| agentType | `gov-executor` |
| 觀測 | 本 agent 自身可見的 model 是 `claude-opus-5-5`（系統提示）；effort 與 agentId 本 agent 無法自行觀測，由派工者依 Bindings 第 3.6 節以 transcript 核對後補記 |
| Bounded assignments | 未使用（沒有派 `gov-investigator` 或 `gov-bounded-worker`） |

## 3. 做了什麼

1. 讀取派工列出的檔案：`CLAUDE.md` 與 `gov-executor` 的角色定義（派工時已載入 context，沒有另外開檔；`docs/governance/project-bindings.md` 沒有另外讀，依派工內容與角色定義引用的章節行事）、本 worklog 第 1 節、`docs/final/build_final_slides.py`、`docs/final/final-slides-script-short.md`、`docs/final/ui-guide/index.html`（以搜尋讀追問、沒有路線與不可行的段落）、`DESIGN.md` §3 與 §3.1、`app/demo.py`、`app/main.py`、`app/mtc_demo/scripted.py`、`app/mtc_app/page.py`（檔首與 `render`、`render_outcome`）、`app/mtc_app/results.py`（檔首、`render_route_error`、`render_infeasible`、`render_plan_result`）、`app/mtc_app/session.py`（`render_clarification`、`form_messages`）、`src/moto_copilot/planner/llm/budget.py` 的 `MODEL`。參考格式讀了 `docs/governance/records/worklog/20261213-short-script.md`。舊版 pptx 以 `git show HEAD:docs/final/final-slides.pptx` 取到 session scratchpad（不進 repo）。沒有讀 `data/`，沒有執行 `experiments/`，沒有啟動 `app/`，沒有呼叫 API。
2. `docs/final/build_final_slides.py` 只改第 10 頁那一段（diff 的 hunk 都在原第 447–500 行內），以 `py -3 docs/final/build_final_slides.py`（檔首寫的執行方式）重新產生 `docs/final/final-slides.pptx` 與 `docs/final/final-slides-script.md`。新的第 10 頁：
   - **標題**：「System Flow（Flowchart）：入口、LLM、判斷與輸出」。
   - **左欄「入口（Streamlit）」**：示範入口（合成資料）`app/demo.py`，Planner：腳本化的回覆，不呼叫模型・不需要金鑰；正式入口 `app/main.py --config`，Planner：Anthropic API，`claude-sonnet-5-5`。兩個入口以箭頭接到同一個 UNDERSTAND。下方圖例：橘框＝Planner（LLM）、灰框＝確定性程式（無 LLM）、「主程式以固定順序呼叫工具／不由 Planner 規劃（D-61）」。
   - **中間流程**：UNDERSTAND（Planner（LLM））→ 缺條件？（是：追問騎士（左側 Mission Input））→ 路線解析（無 LLM）→ 路線錯誤？（是：明確錯誤（左側 Mission Input））→ 評估全部候選（每 15 分鐘一個；配速・天氣・日照・油量・路況；無 LLM）→ Validator 規則 1–4（無 LLM）→ 有可用計畫？是：說明（模板＋EXPLAIN，Planner（LLM），規則 5 通過才附加）；否：REPLAN（Planner（LLM），最多 2 次，只調休息與加油）回到候選評估，用盡：不可行報告（原因與替代方案）。
   - **右欄「輸出（畫面右側）Trip Result 區」**：Trip Result 分頁（計畫狀態、Departure Clock、典型／保守抵達、說明、加油、來源證據）與 Validation & Replanning 分頁（Mission Validation、Validation Matrix、逐條規則、重新規劃紀錄）；說明與不可行報告都以箭頭接到這一區。
   - **頁尾**：例外出口一行，文字與舊版相同。
3. 備忘稿（notes）改寫為新流程的說明，`final-slides-script.md` §10 由同一個字串產生，兩者相同。
4. 事實來源：入口的說明取自 `app/demo.py`、`app/main.py` 的 docstring、`app/mtc_demo/scripted.py`（不呼叫 API）與 DESIGN.md §3 的 `PL` 列（正式入口在設定檔有 `planner`、而且金鑰存在時建立 Planner）；模型名稱取自 `budget.py` 的 `MODEL = "claude-sonnet-5-5"`；追問在左側取自 `page.py` 的 `render`（clarify_area 在 mission_zone）、`ui-guide` 2.8 節「追問（左側）」與第 18 頁投影片文字；路線錯誤在左側取自 `results.py` 的 `render_route_error`（寫在 `route_area`，位於 mission_zone）與 `ui-guide`「訊息與「可以怎麼做」顯示在左側」；不可行報告在兩個分頁取自 `results.py` 的 `render_infeasible`；兩個分頁的內容取自第 18 頁投影片文字。「工具由主程式以固定順序呼叫」取自第 8 頁與 DESIGN.md §3（D-61）。沒有新增其他事實。
5. `docs/final/final-slides-script-short.md`：第 10 頁的標題、要念的句子（109 字）與「時間不夠時」的句子（50 字）；第 1 節第 10 列、第 10–27 列的累計與合計列；檔首的合計句與「來源」的版本說明；第 3.1 節第 10 列與「全部採用時」；第 3.2 節三列。字數、秒數與累計由 scratchpad 的腳本計算（第 1 節各列由腳本依第 2 節重寫），其他數字依腳本輸出手改，再以同一腳本核對檔內所有寫出的數字。

## 4. Self-verification

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 其他 26 頁不變 | python-pptx 比對舊版（`HEAD` 的 `final-slides.pptx`）與新版每一頁的投影片文字（含表格）與備忘稿 | 第 1–9、11–27 頁：**26/26 相同**；第 10 頁投影片文字與備忘稿都改變；總頁數 27 |
| core properties | 同一腳本比對 author、last_modified_by、title、subject、keywords、comments、category | 全部與舊檔相同；author 與 last_modified_by 都是空字串 |
| 字級 | 同一腳本列出第 10 頁所有 run 的字級 | 方塊、菱形內的字都 ≥ 12 pt；是／否／用盡標籤 11 pt；入口標題 13 pt；例外出口 12 pt。低於 11 pt 的只有每頁共用的頁尾（「Moto Touring Copilot · 第 12 組」與頁碼，10 pt），與其他 26 頁相同，本 work item 沒有改 |
| 渲染 | PowerPoint COM 把第 10 頁輸出成 1920×1080 PNG（session scratchpad，不進 repo），以圖檢視 | 第一次渲染：圖例的「（D-61）」被拆成兩行、Trip Result 分頁的「說明」被拆在兩行之間，改為逐行列出後重新產生；第二次渲染：所有文字在方塊與頁面內，沒有溢出；箭頭沒有穿過文字（回到候選評估的線走在底列空白處，路線錯誤「否」的折線走在上列與中列之間的空隙） |
| 備忘稿與完整講稿 | 比對 pptx 第 10 頁備忘稿與 `final-slides-script.md` §10 的內文 | 相同；`final-slides-script.md` 的 diff 只有 §10 的標題與內文兩行 |
| 模型名稱 | 讀 `budget.py` 的 `MODEL`，檢查是否出現在第 10 頁投影片、備忘稿與精簡稿第 10 頁 | `claude-sonnet-5-5`，三處都有 |
| 示範入口不呼叫模型 | 人工檢查第 10 頁、備忘稿與精簡稿 | 示範入口在三處都寫明 Planner 的回覆是腳本、不呼叫模型；模型名稱只掛在正式入口 |
| D-61 | 掃描新增行的「規劃」「呼叫工具」 | 命中都是「主程式以固定順序呼叫工具」「不由 Planner 規劃」；沒有寫成 Planner 規劃工具呼叫 |
| 用語 | 掃描新增行與第 10 頁的 P90、百分位、警特報、Google Maps、已驗證、只留在 | 0 命中 |
| 精簡版時間 | 腳本（只計 U+4E00–U+9FFF、U+3400–U+4DBF；每頁秒數 = ceil(字數 ÷ 4.5)），先在舊版檔上跑過，與舊版寫出的所有數字一致 | 第 10 頁 109 字／25 秒，快速帶過 50 字／12 秒、省 13 秒。投影片合計 **1,888 字，約 431 秒（7:11）≤ 450 秒**，餘 19 秒；「只剩 6 分鐘時」省 87 秒，**1,501 字，約 344 秒（5:44）≤ 360 秒**，餘 16 秒。斷言通過；檔內寫出的每頁字數、秒數、累計、合計、第 3 節的數字都與腳本一致 |
| 金鑰與本機路徑 | 以派工內容列出的四個樣式（API 金鑰的前綴、D 槽的絕對路徑、C 槽使用者目錄的反斜線與斜線兩種寫法）掃描改過的五個 repo 檔（含本 worklog；本列不寫出樣式本身，以免自我命中） | 0 命中 |
| 語法 | `py -3 -m py_compile docs/final/build_final_slides.py` | 通過（產生的 `__pycache__` 已刪除） |
| pytest | — | NOT RUN：本 work item 沒有改 `src/`、`app/`、`tests/` |

## 5. 沒做的

- **影片沒有重製**：`docs/final/video/` 不動，已上傳的影片仍是舊的第 10 頁（契約第 10 點）。
- **實際念讀計時：NOT RUN。** 第 10 頁的句子有較多英文詞（Planner、API、`claude-sonnet-5-5`、Validator），不計入字數；投影片合計的餘裕從 28 秒降到 19 秒，「只剩 6 分鐘時」從 22 秒降到 16 秒，是否足夠要演練時確認。
- **投影機上的可讀性**：只以 1920×1080 的 PNG 檢視，沒有在投影機上確認。第 10 頁的字比舊版小（方塊內 12 pt，舊版 13 pt），資訊也較多。
- 精簡版第 3 節第 251 行「快速帶過的句子保留了該頁的限定語（…）」的括號列舉沒有加入第 10 頁的「不呼叫模型」：不在契約第 9 點列出的修改處。
- `final-slides-script.md` 的檔首說明（2026-12-13 的版本描述）由 `build_final_slides.py` 的固定字串產生，沒有提到 2026-12-14 的第 10 頁修改：契約只允許改 §10 與第 10 頁那一段。
- Independent audit：完成且依 policy 未要求 independent audit（Lightweight；是否另派 audit 由派工者依 Bindings 決定）。

## 6. Commit

- 本機 commit（分支 `final-slides-system-flow`），暫存 `docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`、`docs/final/final-slides-script.md`、`docs/final/final-slides-script-short.md` 與本 worklog；SHA 見回報與 `git log`。未 push。

## 7. 派工者紀錄（2026-12-14）

- **派工**：主 session 以 `gov-executor` subagent 派工，在背景執行。派工內容寫明 `data/` 的禁令，並逐一列出可以讀的檔案與可以改的檔案。
- **Binding**（補第 2 節）：結案前讀了 subagent transcript。
  - `agentType` = `gov-executor`。
  - 觀測到 `{(claude-opus-5-5, high): 129}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`a7dc788`（主要修改）、`7611f3c`（worklog 小修）。兩者的 message 都沒有 Co-Authored-By 或 Generated with。`claude-sonnet-5-5` 是模型名稱，不是標記。
- **派工者的核對**（在 `7611f3c` 上）：
  - `git diff --name-only 4b58751 HEAD` 只有契約允許的 5 個檔。
  - 自行以 PowerPoint 渲染第 10 頁並看圖：
    - 兩個入口分開標示，示範入口寫明「腳本化的回覆，不呼叫模型，不需要金鑰」；正式入口寫明 Anthropic API 與 `claude-sonnet-5-5`，與 `src/moto_copilot/planner/llm/budget.py` 的 `MODEL` 相同。
    - UNDERSTAND、REPLAN、EXPLAIN 標為 Planner（LLM）；路線解析、候選評估、Validator 標為無 LLM。
    - 圖例寫明工具由主程式以固定順序呼叫，不由 Planner 規劃（D-61）。
    - 原有的判斷、REPLAN 上限與例外出口都還在；流程終點接到 Trip Result 區的兩個分頁。
    - 文字沒有溢出，箭頭沒有穿過文字。
  - 「追問、明確錯誤在左側 Mission Input」：對照 `app/mtc_app/page.py` 檔首說明（追問與路線區塊在 Mission Input 內）相符。
  - 精簡版講稿：第 10 頁 109 字、25 秒；投影片合計 1,888 字、約 431 秒；「只剩 6 分鐘時」約 344 秒。兩者都在上限內，數字與檔內寫的一致。
- **沒有做的**：
  - 實際念讀計時：NOT RUN。
  - 投影機上的可讀性：未確認（AC-9）。
  - 影片：不重製（契約第 10 點）。

  Executor 的疑慮照錄，留待 acceptor 演練時確認。
- 本 worklog 在分支 `final-slides-system-flow`，本機 commit，沒有 push（RB-1）。
