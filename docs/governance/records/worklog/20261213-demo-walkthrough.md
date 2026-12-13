# Worklog：W-DEMO-WALKTHROUGH（示範操作流程的簡報與逐字稿）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-DEMO-WALKTHROUGH |
| Lane | Lightweight（Bindings 第 4 節：文件，契約清楚，一個 execution unit 可完成） |
| 分支 | `demo-walkthrough`（從 `record-pr104-merge` 的 `c85bde8` 開出），本機，不 push |
| 程式基線 | MVP+ `85a5c5a`（本工作不改程式） |

## 1. Contract reference

**acceptor 的直接指示**（2026-12-13，原文）：

> 好的 都關掉 我星期3報告前再測，然後產一份操作 demo 流程的簡報加逐字稿，

指示沒有寫明格式、示範哪個入口與存放位置。依 D-19（取 Recommended 的選項並記錄），派工者把契約的細節定為以下各項，記為 D-81。

- **目的**：供 2026-12-16（週三）現場報告前演練；現場示範失敗時，也能當備案直接投影。
- **示範的入口**：只有示範入口 `app/demo.py`，合成資料、腳本化的 Planner。正式入口 `app/main.py --config` 不出現在簡報裡，依 `live-demo-script.md` 開頭與 D-80。
- **內容的依據**：`docs/final/live-demo-script.md` 的第 2.2 節（上台前）、第 3 節（步驟 0～5）、第 3.1 節（時間多出來時）、第 4 節（用語）、第 6 節（出狀況時）、第 7 節（2026-12-13 的走查數字）。台詞與數字以該稿為準；改寫時意思與數字都不得改變。
- **圖片**：只用 `docs/final/ui-guide/img/` 既有的 MVP+ 擷圖，主要是 `live-demo-script.md` 第 6 節表中列出的檔案。不重新擷圖。
- **交付物**，放在 `docs/final/demo-walkthrough/`：
  - `build_demo_walkthrough.py`：以 `py -3` 執行、用 python-pptx 產生下面兩個檔；
  - `demo-walkthrough.pptx`：16:9，約 10～12 頁，每頁的備忘稿就是逐字稿；
  - `demo-walkthrough-script.md`：逐字稿，逐頁列出操作、秒數與要念的話，與備忘稿相同。
- **外觀**：沿用 `docs/final/build_final_slides.py` 的字型與色票，讓它可以接在期末簡報後面。每一頁都標示「模擬」或合成資料。
- **時間**：主流程約 2 分 30 秒（步驟 0～5），另有可選的第 3.1 節約 40 秒，與 `live-demo-script.md` 相同。
- **可以修改的檔案**：
  - `docs/final/demo-walkthrough/` 下的上述三個檔；
  - `docs/final/live-demo-script.md` 第 1 節，只加一行指向新簡報；
  - 本 worklog。
- **audit**：依 Bindings 第 5 節，Lightweight 預設不要求 independent audit。

## 2. Executing role

| 欄位 | 內容 |
| --- | --- |
| 角色 | Executor（`gov-executor`，subagent，由主 session 派工） |
| Binding（有效 mapping） | `claude-opus-5-5`／`high`（Bindings 第 3.1 節 O-1） |
| Binding 核對（Bindings 第 3.6 節） | agentId `a09236f7559681907`，`agentType` = `gov-executor`；核對時（第一個 commit 之後）觀測到 `{(claude-opus-5-5, high): 91}`，只有一個元素，等於有效 mapping。之後寫 worklog 與第二個 commit 的訊息不在這次核對內，交由派工者結案前核對 |
| Bounded assignments | 沒有使用 |
| 讀取範圍 | 只讀派工內容列出的檔案；沒有讀取、列出或搜尋 `data/`，沒有碰 repo 外的資料夾；沒有執行 `app/main.py`、沒有呼叫 API、沒有讀 `.env` |

## 3. 做了什麼

- 新增 `docs/final/demo-walkthrough/build_demo_walkthrough.py`：以 `py -3` 執行，用 python-pptx 產生下面兩個檔。字型（Microsoft JhengHei／Consolas）、色票與 helper 寫法沿用 `docs/final/build_final_slides.py`；檔首 docstring 寫明依據（`live-demo-script.md` 第 2.2、3、3.1、4、6、7 節；`ui-guide/img/` 的 MVP+ 擷圖）與基線 `85a5c5a`。
- `demo-walkthrough.pptx`：16:9（13.333×7.5 in），12 頁，每頁右上角都有「模擬・合成資料」標籤；docProps 的 author／lastModifiedBy 為空。頁序：
  1. 封面（模擬的說明、主流程約 2 分 30 秒、可選約 40 秒、時間是估計）；
  2. 上台前 5 分鐘（第 2.2 節，含啟動指令；擷圖 `f02-scenario`）；
  3. 步驟 0 頁面分左右兩區（15 秒；`f00-initial` 上半部）；
  4. 步驟 1 FEASIBLE（40 秒；`s01-r2-clock`、`s01-r3-daylight`）；
  5. 步驟 2 Validation 分頁（25 秒；`s01-v1-mission`、`s01-v2-matrix`）；
  6. 步驟 3 換情境（15 秒；`s06-a-input` 上段）；
  7. 步驟 4 之 1 原因摘要與 Matrix（15 秒；`s06-v1-reason`、`s06-v2-matrix`）；
  8. 步驟 4 之 2 代表性失敗候選（25 秒；`s06-v3-failcand`、`s06-v4-mission`）；
  9. 步驟 4 之 3 重新規劃紀錄（10 秒；`s06-v5-replan`）；
  10. 可選：同一輪的追問（約 40 秒；`s04-b-questions`、`s04-c-result` 上段）；
  11. 出狀況時與備案（第 6 節的表＋步驟與本投影片頁碼、擷圖檔名的對照）；
  12. 步驟 5 結束示範（5 秒；三個結果的摘要與第 4 節的用語提醒）。
  
  步驟 4 的 50 秒拆成 15＋25＋10 秒，台詞依句子切成三段，文字不變。各頁的「累計」為 0:15、0:55、1:20、1:35、1:50、2:15、2:25，第 12 頁合計約 2:30。示範頁的備忘稿就是 `live-demo-script.md` 第 3 節與第 3.1 節的台詞（去掉外層引號）；不念的頁（1、2、11）的備忘稿以「（本頁不念…）」開頭，內容是第 2.2、6 節的操作重述。
- `demo-walkthrough-script.md`：由同一個腳本產生；開頭寫用途、示範入口、依據、基線、合計時間（主流程約 2 分 30 秒＋可選約 40 秒，台詞沒有實際念過計時）與「示範入口是模擬，不是實驗結果」；之後逐頁列出頁碼、標題、操作、秒數與逐字稿。
- `docs/final/live-demo-script.md` 第 1 節加一行，指向新的簡報與逐字稿。其他內容沒有改。
- 擷圖只用 `docs/final/ui-guide/img/` 既有的檔案，部分以 python-pptx 的 crop 只顯示上段，沒有重新擷圖，也沒有修改圖檔。

## 4. Self-verification

驗證腳本在 session 的 scratchpad（`demo-walkthrough/verify.py`，不進版控），對最後一次產生的檔案執行：

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 頁數與尺寸 | python-pptx 重新開啟 | 12 頁；13.333×7.5 in |
| docProps | `core_properties` | author＝''、last_modified_by＝'' |
| 每頁都有備忘稿，且與 md 逐字相同 | 依 `## n.` 切 md，取「逐字稿：」之後的段落，與每頁 `notes_text_frame.text` 比對 | 12／12 有備忘稿且相同；md 共 12 節 |
| 目視 | PowerPoint COM 把 12 頁匯出 1920×1080 PNG 後逐頁看 | 第一輪發現：第 2 頁的編號在指令列之後重新從 1 開始；第 4、8 頁圖下的說明文字貼近頁尾；第 12 頁卡片下方留白過多。修正後再匯出兩輪，有變動的頁都重看：沒有文字溢出或重疊，圖片維持原比例（以 `image.size` 計算寬高，crop 只裁上下） |
| 數字對照 `live-demo-script.md` | 逐項人工對照，並計數出現次數 | FEASIBLE、最晚 16:45、典型與保守 16:51、餘裕 8 分、候選 06:00–16:45 每 15 分鐘共 44 個、限制 17:00（第 3、7 節）；INFEASIBLE、44 個都不可行、規則 1 不通過 1 個、規則 2 不通過 44 個、代表性失敗候選 16:30、2.3 公升低於 2.4 公升、規則 4 UNKNOWN、重新規劃 3 輪（0–2）（第 3、7 節）；出發油量 21%（第 3 節）；CONDITIONAL、最晚 16:30、規則 4 UNKNOWN（第 3.1、7 節）；第一次載入約 12 秒、1366 px、8501（第 2.2 節）。都一致 |
| 用語掃描 | 在投影片文字＋備忘稿與 md 中搜尋 P90、百分位、警特報、Google Maps、已驗證、AI 算出、準確、只留在 | 命中只在第 12 頁第 4 節的用語提醒（「不說成 P90 或任何百分位數」「不是官方的警特報」「不說個人配速比 Google Maps 準」「不說成『AI 算出來的』」），都是否定的提醒；md 與台詞沒有命中；「已驗證」「準確」「只留在」0 |
| 金鑰樣式與本機路徑 | 三個新檔案以正規表示式掃描（`sk-ant-`、`sk-`、`AKIA`、`ghp_`、`api_key=`、`Users` 路徑、`/home/`、`AppData`、帳號名稱、email、`data/private`、repo 外資料夾名） | 0 命中 |
| `git diff --name-only c85bde8`（第一個 commit 之前） | — | `docs/final/live-demo-script.md`，以及 `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`。後者是派工前就存在的工作區修改（gitStatus 快照已列），不是本工作改的，沒有暫存或 commit。新檔案（`docs/final/demo-walkthrough/` 與本 worklog）是 untracked，另外確認 |
| 暫存內容 | `git diff --cached --name-only` | 只有三個新檔與 `live-demo-script.md`；不含 `.env`、GPX、`data/`、`.claude/launch.json`、`*.zip`、`docs/新版畫面.pdf` |

沒有執行或沒有驗證到的事：

- 台詞的實際念讀時間：NOT RUN（秒數沿用 `live-demo-script.md` 第 3 節的估計）。
- 投影片在報告用的筆電與投影機上的顯示：NOT VERIFIED（目視只在本機的 PowerPoint 匯出 PNG）。
- pytest 與合約檢查：沒有執行，本工作沒有改 `src/`、`app/`、`tests/`。

已知的 concern（當時沒有改，依契約不改台詞的意思；已依第 6 節 D-82 修正）：步驟 3 的台詞是「一樣的路線」，但擷圖 `s06-a-input` 的行程描述是「從示範車站出發」，而步驟 1 的情境是從示範出發點出發。是否修改 `live-demo-script.md` 第 3 節的台詞由 acceptor 決定。

## 5. Commits

| Commit | 內容 |
| --- | --- |
| `356a3264761f7e669e6b995abeb1dc8ebb917469` | 新增 `docs/final/demo-walkthrough/` 的三個檔；`live-demo-script.md` 第 1 節加一行 |
| 本 worklog 的 commit | 記錄第 2–5 節（SHA 見 `git log`） |

分支 `demo-walkthrough`，本機 commit，沒有 push、沒有開 PR。

## 6. Targeted correction（D-82）

**依據**：派工者的 targeted correction 指示 D-82（記在 `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`，該檔由派工者 commit，本工作沒有暫存它），處理第 4 節的 concern：示範情境 S-06 從示範車站出發，S-01 從示範出發點出發（`docs/final/ui-guide/index.html` 的 S-01、S-06 行程描述），所以原台詞「一樣的路線」不正確。

**改了什麼**：

- `docs/final/live-demo-script.md` 第 3 節步驟 3 那一列的台詞，由「換一個情境：一樣的路線，但出發油量只有 21%。」改為「換一個情境：一樣經示範山莊到示範山頂來回，但這次從示範車站出發，出發油量只有 21%。」。該列其他欄位與本檔其他地方沒有改（`git diff` 只有這一行）。
- `build_demo_walkthrough.py` 的 `L3` 改成同一句，重跑 `py -3 docs/final/demo-walkthrough/build_demo_walkthrough.py`，重新產生 pptx 與 md。這句只出現在第 6 頁的備忘稿與 md 的逐字稿，投影片本體的文字沒有變。

**驗證**（對重新產生的檔案）：

| 檢查 | 結果 |
| --- | --- |
| 頁數、docProps | 12 頁，13.333×7.5 in；author／last_modified_by 為空 |
| 備忘稿與 md 逐字相同 | 12／12；第 6 頁備忘稿 43 字，等於新台詞 |
| 第 6 頁目視 | PowerPoint COM 重新匯出第 6 頁 PNG：版面與修正前相同，沒有文字溢出或重疊（新台詞在備忘稿，不在投影片本體） |
| 用語掃描 | 命中只在第 12 頁的用語提醒（否定句），與修正前相同；新台詞沒有命中 |
| 金鑰與本機路徑 | 三個產出檔 0 命中 |
| 數字 | 21% 在投影片 4 次、md 2 次，與修正前相同；其他數字不受影響 |
| 範圍 | commit 前：本次暫存的只有 `build_demo_walkthrough.py`、`demo-walkthrough.pptx`、`demo-walkthrough-script.md`、`live-demo-script.md` 與本 worklog，都在 `c85bde8..HEAD` 已有的 5 個檔之內；`decision-20261127-acceptor-authorizations.md` 沒有暫存。commit 後的 `git diff --name-only c85bde8 HEAD` 由 Executor 回報給派工者 |

**時間**：新台詞約 40 字，以第 3 節的每秒 4～5 個字估計約 8～10 秒，仍在步驟 3 的 15 秒內（含操作）；秒數欄沒有改。實際念讀計時仍是 NOT RUN。

**Commit**：本節與修正在同一個 commit（SHA 見 `git log`，訊息第一行 `[Modify] – Correct the step 3 line to name the demo station start (D-82)`）。

完成且依 policy 未要求 independent audit。

## 7. 派工者紀錄（2026-12-13）

- **派工**：主 session 以 `gov-executor` subagent 派工（背景執行）。之後以同一個 agent 做 D-82 的 targeted correction（SendMessage 續接）。派工內容寫明 `data/` 的禁令，也逐一列出可以讀的檔案。
- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 120}`，只有一個元素，等於有效 mapping。這次涵蓋第二、三個 commit 的部分。
- **D-82**：Executor 回報步驟 3 的台詞「一樣的路線」與 S-06 的起點不符。派工者以 `docs/final/ui-guide/index.html` 的 S-01（從示範出發點出發）與 S-06（從示範車站出發）確認後，依 D-19 指示更正。`live-demo-script.md` 的 diff 只有那一列。
- **派工者的核對**（在 `93f5eed` 上）：
  - `git log c85bde8..HEAD` 有三個 commit：`356a326`、`23bcf42`、`93f5eed`；
  - `git diff --name-only c85bde8 HEAD` 只有契約允許的 5 個檔；
  - 以 PowerPoint COM 匯出 12 頁，目視第 2、4、8 頁：文字沒有溢出，數字與 `live-demo-script.md` 第 3、7 節相同，每頁都有「模擬・合成資料」標籤。
- **沒有做的**：台詞實際念讀計時 NOT RUN；在報告用的筆電與投影機上顯示 NOT VERIFIED（AC-9、P15 仍待 acceptor）。
- 本 worklog 與 D-81、D-82 在分支 `demo-walkthrough`，本機 commit，沒有 push（RB-1）。
