# Worklog：W-SHORT-SCRIPT（期末報告的精簡版講稿）

| 欄位 | 內容 |
| --- | --- |
| Lane | Lightweight（acceptor 的直接指示即 Outcome Contract） |
| 分支 | `final-slides-short-script`（自 `demo-walkthrough` 的 `862a6e5`） |
| 日期 | 2026-12-13 |

## 1. Contract reference

- **acceptor 指示原文**：「做精簡版講稿」（2026-12-13）。
- **起因**：主 session 回報，期末現場報告約 10 分鐘，扣掉示範 2 分 30 秒，27 頁投影片要在 7 分 30 秒內講完；完整講稿 `docs/final/final-slides-script.md` 約 5,100 字，正常語速約 19 分鐘。
- **契約細節**（D-83，派工者依 D-19 取建議的選項）：
  1. 新增 `docs/final/final-slides-script-short.md`，手寫的 Markdown。不修改 `docs/final/final-slides.pptx`、`docs/final/final-slides-script.md`、`docs/final/build_final_slides.py`。
  2. 27 頁逐頁寫：頁碼與標題、目標秒數、要念的重點句。第 18 頁之後標示「切到瀏覽器示範，約 2 分 30 秒，見 `docs/final/demo-walkthrough/demo-walkthrough-script.md`」。
  3. 投影片部分（不含示範）合計不超過 7 分 30 秒。以每秒 4.5 字估算，要念的字數合計約 2,000 字以內（CJK 字元計），並在檔內列出每頁字數與合計。
  4. 標出時間不夠時可以快速帶過或略過的頁，寫出各自可省下的秒數。
  5. 內容只取自完整講稿與投影片上的文字，不新增事實。數字與限定語不改。遵守 `CLAUDE.md` 的用語規則（`ETA_safe`／保守抵達不稱為 P90 或任何百分位數；≥70% 降雨規則不稱為官方警特報；不宣稱個人配速比 Google Maps 準確；折返啟發式規則不描述為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上）。
  6. `docs/final/live-demo-script.md` 第 1 節「現場需要自己濃縮」那一行，改為指向精簡版講稿；其他地方不動。
- **可修改的檔案**：`docs/final/final-slides-script-short.md`（新增）、`docs/final/live-demo-script.md` 第 1 節那一行、本 worklog。決定紀錄檔由派工者 commit。

## 2. Binding

| 項目 | 內容 |
| --- | --- |
| 角色 | Executor（Lightweight），以 subagent 派工 |
| agentType | `gov-executor` |
| 觀測 | 本 agent 自身可見的 model 是 `claude-opus-5-5`（系統提示）；effort 與 agentId 本 agent 無法自行觀測，由派工者依 Bindings 第 3.6 節以 transcript 核對後補記 |
| Bounded assignments | 未使用（沒有派 `gov-investigator` 或 `gov-bounded-worker`） |

## 3. 做了什麼

1. 讀取契約允許的檔案：`CLAUDE.md`、`docs/governance/project-bindings.md`（相關章節）、`.claude/agents/gov-executor.md`、本 worklog、`docs/final/final-slides-script.md`、`docs/final/live-demo-script.md`、`docs/final/demo-walkthrough/demo-walkthrough-script.md`（檔首）；`docs/final/final-slides.pptx` 以 python-pptx 擷取 27 頁的投影片文字（含表格與群組）到 session scratchpad（不進 repo）。沒有讀 `DESIGN.md`（數字都能在完整講稿或投影片文字中找到）。
2. 新增 `docs/final/final-slides-script-short.md`：檔首寫用途、來源（完整講稿與 pptx，2026-12-13 的版本，起點 `862a6e5`）、估算方式（每秒 4.5 字、只計 CJK 字元、未實際計時 NOT RUN）、不是 pptx 備忘稿；第 1 節每頁時間總表（字數、目標秒數、累計）；第 2 節 27 頁逐頁的要念句子，第 18 頁之後插入示範段落（約 2 分 30 秒，指向 `demo-walkthrough-script.md`，示範後回到第 19 頁）；第 3 節可快速帶過或略過的頁與「只剩 6 分鐘時」的組合。
3. 句子是手寫的，只從完整講稿同頁與該頁投影片文字刪減、改成口語。初稿 2,428 字（553 秒）超過上限，經兩輪刪減到 1,848 字；刪減時保留各頁的限定語（不宣稱、不是 P90、不是警特報、NOT RUN、fail closed、沒有實作、開發的數字、不是事前預測、不支持 H2 等）。
4. 字數與秒數由 scratchpad 的腳本計算後填入檔內（只計 U+4E00–U+9FFF、U+3400–U+4DBF；每頁秒數 = ceil(字數 ÷ 4.5)；合計為各頁之和），腳本並斷言合計 ≤ 450 秒、6 分鐘組合 ≤ 360 秒。
5. `docs/final/live-demo-script.md` 第 1 節第 19 行：把「講稿 … 是逐頁的完整版本，現場需要自己濃縮。」改成指向精簡版，保留完整版的路徑；同一行前半句與其他地方不動。

## 4. Self-verification

| 檢查 | 方法 | 結果 |
| --- | --- | --- |
| 時間 | 腳本計算每頁與合計 CJK 字數、換算秒數 | 投影片合計 **1,848 字，約 422 秒（7:02）** ≤ 450 秒，餘 28 秒；最長的是第 11 頁 121 字／27 秒、第 12 頁 91 字／21 秒。示範另計約 150 秒 |
| 時間不夠時 | 同一腳本 | 略過第 2 頁、快速帶過第 6、10、13、15、16、23、25、26 頁，共省 84 秒；「只剩 6 分鐘時」= 全部採用，1,476 字，約 338 秒（5:38），餘 22 秒 |
| 數字核對 | 腳本抽出精簡稿每頁（標題、要念的句子、快速帶過的句子）的所有含數字的詞與「中文數字＋量詞」，逐一比對完整講稿同頁與該頁投影片文字 | 第一次 1 項不符（第 7 頁「一個 Planner」，來源是「單一 Planner」），改為「單一 Planner」後 **0 項不符**。抽出的數字例：第 20 頁 8.31%、17.75%、9.97%、14.56%、20%、3；第 22 頁 13、8、0/8、8/8；第 17 頁 17,538、17,382；第 26 頁 6.63；第 4 頁 0.6% |
| 結論方向 | 人工逐頁對照完整講稿 | E1 Lite：「結果檔對 H1 的判定是 supported」並附開發數字、不是事前預測、B0 不是 Google Maps、路線引擎沒有比較、保留行程只作描述，與完整講稿同方向；E2：「不支持 H2」，理由與偏差說明同方向；W-LIVE-4 標明不是 E1 Lite 或 E2 的結果 |
| 用語掃描 | 腳本掃描 P90、百分位、警特報、比 Google Maps、比任何導航、準確、已驗證、驗證過、只留在 | 命中全部在否定語境：P90／百分位（第 14 頁「不是 P90，不是任何百分位數」與檔首用語提醒）；警特報（第 11 頁「不是氣象署的警特報」）；比 Google Maps／比任何導航（第 5 頁「不宣稱」、第 20 頁「不表示」）；驗證過（第 11 頁「沒有驗證過」）；只留在（第 12 頁「不宣稱」）。「準確」「已驗證」0 命中。折返啟發式規則沒有出現 |
| 金鑰與本機路徑 | 掃描新檔與 `live-demo-script.md` 的 `sk-`、`D:\`、`C:\Users`、`C:/Users`；新檔另掃 `data/` | 0 命中 |
| Diff 範圍 | `git diff --name-only`、`git status --short` | 本 work item 只動新檔、`live-demo-script.md`（diff 只有第 19 行）與本 worklog；`final-slides.pptx`、`final-slides-script.md`、`build_final_slides.py` 未修改。`decision-20261127-acceptor-authorizations.md` 的修改是派工者的，未暫存 |

## 5. 沒做的

- **實際念讀計時：NOT RUN。** 秒數是每秒 4.5 字的估算，且只計 CJK 字元；英文詞（Planner、Validator、CONDITIONAL 等）與數字（例如 17,538、2026 年 11 月 28 日）念出來的時間不在字數內，由 28 秒（6 分鐘組合 22 秒）的餘裕吸收，是否足夠要演練時確認。
- 示範段落的時間沿用 `live-demo-script.md` 的估計，沒有重新確認。
- Independent audit：完成且依 policy 未要求 independent audit（Bindings 第 5 節 Lightweight 預設）。

## 6. Commit

- 本機 commit（分支 `final-slides-short-script`），暫存新檔、`docs/final/live-demo-script.md` 與本 worklog；SHA 見回報與 `git log`。未 push。

## 7. 派工者紀錄（2026-12-13）

- **派工**：主 session 以 `gov-executor` subagent 派工（背景執行）。派工內容寫明 `data/` 的禁令，並逐一列出可以讀的檔案。
- **Binding**（補第 2 節）：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 47}`，只有一個元素，等於有效 mapping。
- **派工者的核對**（在 `ea8ff4f` 上）：
  - `git diff --name-only 862a6e5 HEAD` 只有契約允許的 3 個檔；`live-demo-script.md` 的 diff 只有第 19 行；
  - 逐頁讀過精簡稿。抽查以下事實，都能在完整講稿找到相同的數字與限定語：模型名稱、E2 的 13 題與 15 題、21 趟、保留行程 3 趟只作描述、計畫最多 CONDITIONAL、W-LIVE-4 的路線、6.63 美元、投影機可讀性未確認；
  - E1 Lite 與 E2 的結論方向和完整講稿相同。
- **沒有做的**：實際念讀計時 NOT RUN（Executor 的疑慮 1、2 照錄，留待 acceptor 演練時確認）。
- 本 worklog 與 D-83 在分支 `final-slides-short-script`，本機 commit，沒有 push（RB-1）。
