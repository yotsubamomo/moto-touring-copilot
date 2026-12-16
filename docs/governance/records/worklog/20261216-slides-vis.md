# W-SLIDES-VIS：報告前的簡報視覺改善（第 8、10、16、20、22 頁；2026-12-16）

## 1. 契約（派工者）

- **來源**：D-100（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 原文：「今天的目標是改善報告品質，而不是全面重構簡報」；限制以該列原文為準（維持 27 頁、不調整章節順序、不大幅修改 Speaker Notes、不改變既有技術事實與實驗結論、只確認修改頁面的正確性與可讀性、P1／P2 需要額外研究或大幅重構就保留原版）。
- **lane**：Lightweight，一個 execution unit。
- **範圍（派工者的細節）**：P0 第 10 頁 System Flow 改為水平主流程＋回饋迴圈；P1 第 8 頁分層架構圖；P1 第 16 頁只在有明確不一致時依證據修正；P2 第 20、22 頁只調整視覺重點。以 `docs/final/build_final_slides.py` 修改並重建；重建前先證明未修改的腳本能重現目前的 pptx；以 PowerPoint 匯出修改頁的 PNG 核對可讀性。
- **派工者途中補充的參考**：外部建議 PDF 的圖片（scratchpad `gpt-pdf/p01–p17.png`）與外部模型直接改過的 pptx（scratchpad `gptq/gpt.pptx`），都只是版面參考、不是證據；派工者指明不採用的幾點（第 20 頁「MAPE 降至」與「山路代理」、第 22 頁的詮釋標題與刪掉的理由、第 7、9、14、24、27 頁的改動、第 6 頁的舊備忘稿）都沒有採用。`gpt.pptx` 沒有開啟或讀取，也沒有複製進 repo。
- **Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-100 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以系統 Python `py -3`（python-pptx 1.0.2）執行；比較與匯出用的腳本（`cmp.py`、`cmpx.py`、`splice.py`、`export.ps1`）放在 session scratchpad 的 `slides-vis/`，不進 repo。

## 3. 前置與基線重建

- 開始前確認：沒有 `docs/final/~$final-slides.pptx`、沒有 `POWERPNT` 程序、`git diff --quiet HEAD -- docs/final` 為 0（HEAD `62c8443`）。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx 逐頁比較（依 `ppt/presentation.xml` 的 `sldIdLst` 順序與各 slide 的 `_rels` 對應 slide XML、notesSlide XML、chart XML 與內嵌活頁簿）：27 頁；slide XML、notesSlide XML、chart XML 全部相同；其他 part 全部相同。唯一的差異是第 20、22 頁圖表內嵌活頁簿的 `docProps/core.xml`（`dcterms:created`／`modified` 時間戳 2026-12-14T02:52:46Z → 建置當下），屬非內容差異。
- `final-slides-script.md` 重建後與 HEAD 不同，差異只在第 2、6、18、27 頁，內容與 pptx 中（D-98、D-99 已修補的）備忘稿相同：HEAD 的講稿 md 在 D-98／D-99 時沒有同步，重建把它同步。依派工指示接受並一起 commit。

## 4. 每頁的修改

| 頁 | 結果 | 分類 | 內容 |
| --- | --- | --- | --- |
| 8 | 改了 | 視覺調整 | 八個並列卡片改為分層架構圖：使用者層（① → ②，⑧）、③ Planner & Reasoning（Planner、主程式、Validator）、⑤ Analytics Engine 與 ⑥ Domain Knowledge、④ 資料取得；①–⑧ 編號全部保留；底部 D-61 的說明句原文保留。備忘稿不改 |
| 10 | 改了 | 視覺調整 | 改為五個階段的水平主流程（01 INPUT → 02 UNDERSTAND → 03 ANALYTICS → 04 VALIDATION → 05 OUTPUT），追問、兩個錯誤出口與 REPLAN 迴圈放在主流程下方的獨立區域；兩個入口合併為一個 Mission Input 起點、內部仍分開標示；加圖例。備忘稿不改（見第 5 節最後一段） |
| 16 | 改了 | 事實一致性修正 | 右側說明欄「LLM 出現的位置：第 01、08、18、23 行（及第 02 行追問）」改為「LLM 實際執行的位置：第 01、18、23 行（設計另有第 08 行，沒有實作）」與「人機互動：第 02 行追問騎士」；左側 Algorithm 1 節錄（行號與內容）不變。備忘稿最後一句做最小修改（第 6 節） |
| 20 | 改了 | 視覺調整 | 圖表的 all、C1 兩組柱改為淡色（數值、資料標籤、圖例不變），C2＋C3 保持原色成為焦點；右上改為焦點框「C2＋C3 · 移動時間 MAPE」「B0 14.56% vs M1 9.97%」「相對降幅 31.5%＝(14.56−9.97)／14.56」「H1：supported（結果檔的判定）」；「判讀的限定」五項原文保留。備忘稿不改 |
| 22 | 改了 | 視覺調整 | 右側改為兩個同等醒目的焦點：「有效計畫產出（主要結果表的可行 8 題）」A1 0/8、A2 8/8、A3 8/8 三個數字方塊，以及深色框「判讀：不支持 H2」＋理由「H2 要求 A3 高於 A2 與 A1；主要結果表中 A3 與 A2 相同。」（原文，分兩行）；「判讀的限定」四項原文保留；圖表與左下文字不變。備忘稿不改 |

保留原版的頁：無（五頁都在範圍內完成，沒有需要額外研究或大幅重構的部分）。第 8 頁的連線只用 DESIGN.md §3 已寫明的關係，沒有做新的研究。

數字核對：第 20 頁相對降幅 (14.56−9.97)/14.56 = 4.59/14.56 = 0.31525… → 31.5%，標明「相對降幅」；14.56、9.97 與 H1 的判定取自現有第 20 頁（與其備忘稿）。第 22 頁的 0/8、8/8、8/8 與理由句取自現有第 22 頁的圖表數列與 callout。兩頁的圖表數列、分母、標籤與結論都沒有改。

builder 的結構性修改：`arrow()` 加了預設為 False 的 `both` 參數（第 8 頁 ⑤⇄④ 的雙向箭頭）；`_paras()`、`fbox()` 從第 10 頁段落移到 helper 區，並新增 `label()`；第 10 頁原本的 `diamond()`、`yn()` 不再使用而刪除。其他 22 頁的 XML 在重建後與基線相同（第 7 節），證明這些修改沒有影響其他頁。

## 5. 第 10 頁的行為對照（現有第 10 頁 → 新版）

| 現有第 10 頁的方塊／連線 | 新版的位置 | 行為是否改變 |
| --- | --- | --- |
| 示範入口（合成資料）`app/demo.py`；Planner：腳本化的回覆；不呼叫模型・不需要金鑰 | 01 INPUT 的 Mission Input 起點內第一個入口：「示範入口（合成資料）」「app/demo.py」「Planner 是腳本」「不呼叫模型・不需要金鑰」；底部說明「示範入口的 Planner 步驟是腳本，不呼叫模型」 | 不變 |
| 正式入口 `app/main.py --config`；Planner：Anthropic API；`claude-sonnet-5-5` | 同一起點內第二個入口，文字相同；沒有使用「Live」一詞 | 不變 |
| 兩個入口的箭頭匯入同一條流程 | 一個 Mission Input 起點（「兩個入口，同一條流程」）一條箭頭到 UNDERSTAND | 不變 |
| UNDERSTAND（Planner（LLM）） | 02 UNDERSTAND，橘色，加「理解行程描述」 | 不變 |
| 缺條件？是 → 追問騎士（左側 Mission Input） | UNDERSTAND 下方箭頭「缺條件」→ 下方區域「追問騎士（人機互動）左側 Mission Input 回覆後繼續」，回覆的線接回主流程、在路線解析之前（依 DESIGN.md §3.1 的「騎士回覆後 → L03」） | 不變（多畫出 §3.1 已有的回覆後接續） |
| 路線解析（無 LLM） | 03 ANALYTICS（無 LLM）的第一格：路線解析、路線引擎、路線快照、國道檢查（備忘稿已有這三項） | 不變 |
| 路線錯誤？是 → 明確錯誤（左側 Mission Input） | 路線解析下方箭頭「路線錯誤」→ 下方區域「路線錯誤 明確錯誤 左側 Mission Input 不進入評估」（DESIGN.md §8「不進入候選評估」） | 不變 |
| 評估全部候選：每 15 分鐘一個；配速・天氣・日照・油量・路況（無 LLM） | 03 ANALYTICS 第二格：評估全部候選、每 15 分鐘一個、不截斷、配速・天氣・日照、油量・路況（「不截斷」取自第 16 頁與 DESIGN.md §8 第 09 行） | 不變 |
| Validator 規則 1–4（無 LLM） | 04 VALIDATION，深色：Validator、規則 1–4、（無 LLM） | 不變 |
| 有可用計畫？（菱形） | 併入 Validator 方塊最後一行「有可用計畫？」，「是」往右、「否」往下 | 不變（判斷由菱形改為方塊內的問句） |
| 是 → 說明：模板＋EXPLAIN、Planner（LLM）、規則 5 通過才附加 | 05 OUTPUT：橘色「固定模板先出（無 LLM）＋ EXPLAIN 補充說明 Planner（LLM）」→ 深色「規則 5 可追溯檢查 EXPLAIN 通過才附加」 | 不變（拆成兩格，順序與備忘稿「先用固定模板說明，再附上 EXPLAIN 的補充說明，但只有通過規則五的可追溯檢查才會附加」一致） |
| 否 → REPLAN：Planner（LLM）、最多 2 次、只調休息與加油 | Validator 下方「否」→ 下方區域 REPLAN，文字相同 | 不變 |
| REPLAN → 回到評估全部候選 | 橘色回饋線「重新評估」回到評估全部候選 | 不變 |
| 用盡 → 不可行報告：原因與替代方案 | REPLAN 下方「用盡」→ 不可行報告（原因與替代方案） | 不變 |
| 不可行報告 → 輸出區 | 不可行報告 → Trip Result 區 | 不變 |
| 說明 → 輸出區 | 規則 5 → Trip Result 區 | 不變 |
| 輸出（畫面右側）Trip Result 區：Trip Result 分頁（計畫狀態、Departure Clock、典型／保守抵達、說明、加油、來源證據）；Validation & Replanning 分頁（Mission Validation、Validation Matrix、逐條規則、重新規劃紀錄） | 05 OUTPUT 的「Trip Result 區：兩個分頁」，兩個分頁的項目相同 | 不變 |
| 圖例：Planner（LLM）；確定性程式（無 LLM）；主程式以固定順序呼叫工具，不由 Planner 規劃（D-61） | 圖例：Planner（LLM）、確定性運算（無 LLM）、Validator／驗證、結果輸出、介面與例外出口；底部說明「工具由主程式以固定順序呼叫，不由 Planner 選擇（D-61）」 | 不變（圖例多了顏色類別） |
| 例外出口：路線錯誤 · 評估失敗（不宣稱最晚出發時間）· 不可行報告 · 最終輸出未通過規則 5（不顯示計畫狀態） | 底部第二行原文保留；評估失敗另在下方區域有自己的出口方塊（評估全部候選下方「評估失敗」→「不宣稱最晚出發時間」） | 不變 |

顏色語意：橘色（`ORANGE`／`PALE_ORANGE`）＝ LLM；灰色（`CARD` 底、`GREY` 框）＝確定性運算；深色（`ASPHALT`）＝ Validator 與規則 5；青綠（`TEAL`／`PALE_TEAL`）＝結果輸出；白底框＝介面與例外出口。都沿用 builder 既有的色彩常數，沒有新增顏色。字級：最小 11 pt（階段標題、圖上箭頭標籤、輸出分頁內文、兩個出口方塊中的「左側 Mission Input」、正式入口的指令），與現有第 10 頁的最小字級（11 pt）相同；其餘 12–13 pt。

備忘稿：現有第 10 頁備忘稿提到的「左邊是兩個 Streamlit 入口」「橘色框是 Planner」在新版仍成立；「左側的 Mission Input」「右側 Trip Result 區」指的是介面畫面而不是投影片位置；所以不改。

## 6. 第 16 頁的核對（依證據）

| 外部建議 | 證據 | 決定 |
| --- | --- | --- |
| 「Line 08 應標示 NOT IMPLEMENTED（D-61）」 | 現有第 16 頁的節錄已有 `08: … ▷ not built (D-61)`（灰色），右欄已有「第 08 行現況：沒有實作（D-61 提前放掉）」；DESIGN.md §8 的對照表第 08 列（第 1092 行）與 §3.1（第 280 行）相同 | 已符合，不需要改 |
| 「實際 LLM 執行位置為 01、18、23」 | DESIGN.md §3.1 第 280 行：「L01、L18、L23 的 LLM 步驟以腳本化的 transport 測試」，L08「沒有實作，依 … D-61 提前放掉」；§8 對照表第 08 列：「語言模型不選擇也不呼叫工具」；程式：`src/moto_copilot/planner/run.py` 第 434 行 `planner.understand(request)`、第 618 行 `explain=ctx.planner.explain`、`planner/replan.py` 第 11 行 `planner.replan(ReplanInput)`；第 08 行的輸入由 `run.py` 第 508–536 行 `_bind_route_tools` 呼叫 `ctx.route_tools` 建立，沒有 Planner 呼叫 | 採用。現有右欄「LLM 出現的位置：第 01、08、18、23 行」沿用 §8 第 1064 行的**設計**說明，但放在描述現況的欄位，與實作（第 08 行沒有 LLM）明確不一致。改為「LLM 實際執行的位置：第 01、18、23 行（設計另有第 08 行，沒有實作）」 |
| 「Human interaction 02」 | DESIGN.md §8 對照表第 02 列（第 1086 行）：問題由 `planner/understand.py` 的 `interpret` 組成、`run.py` 的 `Clarification`／`continue_plan`、介面 `render_clarification`；`understand.py` 不匯入任何 LLM 模組（import 只有 `..plan`、`.form`、`.profile`、`.types` 等）；§8 第 1064 行把它寫成「以及第 02 行的追問」 | 採用為「人機互動：第 02 行追問騎士」，不宣稱第 02 行有或沒有 LLM |
| 「Deterministic 03–04、09–15」 | 現有右欄已有「沒有 LLM：第 03–04 行、第 09–15 行」（§8 第 1064 行） | 已符合，不改 |

左側節錄的 12 行（行號與內容）不改；原始行號全部保留；投影片位置不移動、不拆頁。備忘稿最後一句由「語言模型只出現在第 01、08、18、23 行；第 08 行由 Planner 規劃工具呼叫，依專題負責人的決定提前放掉，沒有實作。」改為「設計上語言模型出現在第 01、08、18、23 行；實際執行的是第 01、18、23 行，第 08 行由 Planner 規劃工具呼叫，依專題負責人的決定提前放掉，沒有實作。」（只為了與投影片一致，事實不變）。

## 7. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果）：27 頁；有差異的只有第 8 頁（slide）、第 10 頁（slide）、第 16 頁（slide、notes）、第 20 頁（slide、chart1.xml 與內嵌活頁簿）、第 22 頁（slide、內嵌活頁簿的時間戳）；其他 22 頁與所有非 slide 的 part 相同。第 22 頁 chart2.xml 相同（圖表沒改）；第 20 頁 chart1.xml 的差異是 all、C1 兩點的點層級填色。
- **講稿 md**：與 HEAD 的差異只在第 2、6、18、27 頁（D-98／D-99 的同步，第 3 節）與第 16 頁（第 6 節的一句）。
- **PNG 核對**：以 PowerPoint COM 唯讀、無視窗開啟（`Presentations.Open(path, $true, $false, $false)`），匯出第 8、10、16、20、22 頁為 1920×1080 PNG，關閉簡報並 `Quit()`；匯出前確認沒有 `POWERPNT` 程序（腳本另有檢查），匯出後也沒有殘留。第一輪發現：第 10 頁「02 UNDERSTAND」標題換行、「追問騎士」「路線錯誤」兩個方塊文字溢出；第 8 頁 ⑥ 的第二行溢出方塊、Validator 與 Planner 的一行折行；第 20 頁焦點框下方空白過多；第 22 頁理由句尾字單獨換行。修正（階段標題 11 pt、出口方塊中的「左側 Mission Input」11 pt、⑥ 加寬並用 11 pt、Validator 與 Planner 的一行 11 pt、⑦ 改為兩行、第 20 頁焦點框縮短、第 22 頁理由句分兩行，文字不變）後重建、重新匯出，第二輪目視：五頁都沒有文字溢出、重疊、截斷或箭頭錯位。圖檔在 session scratchpad（不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-vis\slide08.png`、`slide10.png`、`slide16.png`、`slide20.png`、`slide22.png`。
- **用語檢查**：builder 的新增行不含 `P90`、`百分位`、`警特報`、`Google Maps`、`只留在`、`已驗證`、`Live`、`山路代理`（`git diff -U0` 的新增行以 `Select-String` 檢查，0 筆）。既有文字（如第 16 頁的 `▷ not a P90`、第 20 頁的「B0 不是 Google Maps」）沒有改。
- **未執行**：pytest（`docs/final` 沒有對應的測試，依派工指示不跑）；在教室投影機上的實際可讀性 NOT VERIFIED（只以 1920×1080 PNG 目視）；PowerPoint 以外的檢視器（例如 Google Slides）的顯示 NOT VERIFIED。

## 8. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有呼叫 API、沒有啟動 Streamlit、沒有 pip install；沒有開啟 `gpt.pptx`。
- 修改的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`（387097 → 389297 bytes）、`docs/final/final-slides-script.md`（只有重建產生的變更）、本 worklog。
- 尚待確認：acceptor 報告前以 PowerPoint 實際翻閱第 8、10、16、20、22 頁（尤其在投影機上）；第 10 頁階段標題與部分方塊內文是 11 pt，與現有最小字級相同，但仍偏小。第 8 頁沒有畫「② 上傳 GPX → Profile 管理」的連線（② 的文字有寫，⑤ 中有 Profile 管理），是省略不是錯誤的連線。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `cwa-refresh-20261215` 上 path-limited commit 上述四個檔（SA-1）；不 push。

## 9. 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 106}`，與 Bindings 一致。
- Executor commit `0f1ddb1`：四個檔，path-limited；commit message 無 Claude 標記；未 stage `.claude/launch.json`、zip、pdf；未 push。
- 派工者以 Read 看過第 8、10、16、20、22 頁的 PNG（Executor 第二輪匯出）：沒有看到文字溢出或重疊；第 10 頁保留路線錯誤、評估失敗、最多 2 次 REPLAN、規則 5 通過才附加 EXPLAIN、不可行報告與兩個分頁；第 20 頁沒有「降至」「山路代理」；第 22 頁「判讀：不支持 H2」與理由句並列在有效計畫數字旁。
- 派工期間轉給 Executor 兩份外部參考（ChatGPT 建議 PDF 的頁面圖片、ChatGPT 直接改的 pptx），只作第 8、10、16、20、22 頁的版面參考；Executor 回報沒有開啟該 pptx，沒有採用派工者列出的不採用項目。
- 未驗證：PowerPoint 實機翻閱與投影機可讀性（AC-9），留給 acceptor。
