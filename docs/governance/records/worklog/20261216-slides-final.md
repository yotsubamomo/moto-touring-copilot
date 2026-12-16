# W-SLIDES-FINAL：報告前的最後一輪局部優化（第 18、27、10、24 頁，及第 7、14 頁的一致性修正；2026-12-16）

## 1. 契約（派工者）

- **來源**：D-102（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列）。acceptor 的要求「Final PPT — Final Refinement」：依序 (1) P18 產品介面、(2) P27 結語、(3) P10 微調、(4) P24 限制重排（選做）、(5) P7、P14 一致性檢查。限制（acceptor 原文）：「維持 27 頁與既有章節順序」「不改變實驗數據、研究結論、Spec 或已接受的 Design Decisions」「不新增未經驗證的技術主張」「不大幅修改既有講稿」「不進行全面重構、不開啟 Formal Governance Lane、不重新執行實驗」「直接完成 PPT 修改」。
- **派工者的細節**：Lightweight，一個 execution unit；要求中與證據不一致的用字由 Executor 依 DESIGN.md 與 E1 Lite／E2 結果改為有出處的寫法並記錄；P18 只用 `docs/final/ui-guide/img/` 的示範入口截圖（合成資料），不用 `docs/final/image.png` 或任何正式入口的畫面；第 2、6 頁備忘稿不動；P14 的同一用字若出現在 P14 以外的頁或備忘稿，只記錄不改。
- **Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-102 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；builder 以 `py -3` 執行；比較與匯出沿用 W-SLIDES-VIS 的 `cmp.py`、`cmpx.py`、`export.ps1`（未修改），副本放在 session scratchpad `slides-final/`，不進 repo。

## 3. 前置與基線重建

- 開始前確認：沒有 `docs/final/~$final-slides.pptx`、沒有 `POWERPNT` 程序、`git diff --quiet HEAD -- docs/final` 為 0（HEAD `a4666c2`）。`docs/final/image.png`（acceptor 的未追蹤檔）沒有讀取、沒有修改、沒有 stage。
- 以**未修改**的 builder 重建一次，與 HEAD 的 pptx 比較（`cmp.py`）：27 頁；slide XML、notesSlide XML、chart XML 與其他 part 全部相同；唯一的差異是第 20、22 頁圖表內嵌活頁簿的 `docProps/core.xml` 時間戳（2026-12-16T01:53:04Z → 02:04:13Z，`cmpx.py`），屬非內容差異。`final-slides-script.md` 重建後與 HEAD 相同（`git diff --quiet` 為 0）。

## 4. 每頁的修改

| 頁 | 結果 | 分類 | 內容 |
| --- | --- | --- | --- |
| 18 | 改了 | 視覺調整 | 一張整頁截圖＋右側三個說明框，改為四張放大的元件截圖＋編號（`circle_num`）：① Mission Input、② Departure Clock、③ Daylight Window、④ Validation Matrix；說明文字縮為一句「2–4 由 Presentation Module 畫出：只呈現 Validator 已算出的結果，不另外計算或改變判定」與右下角的標示框「示範入口（模擬）／S-01・合成資料／Planner 是腳本／不呼叫模型／左：Mission Input／右：Trip Result 區（兩個分頁）」。單頁。備忘稿不改（見下） |
| 27 | 改了 | 敘事 | 深色頁改為左右雙欄直接回答 RQ1、RQ2，底部 Engineering Contribution 與「LLM proposes. Tools compute. Validator decides.」，保留「謝謝，歡迎提問」、README.md、DESIGN.md 與 GitHub 網址。原副標「依騎士自己的 GPX 配速……依據」從投影片拿掉（備忘稿仍有同一句）。備忘稿在 D-98 的最後一句之前加入 RQ1、RQ2 的結論（第 6 節） |
| 10 | 改了 | 視覺調整 | 兩個入口方塊拿掉 `app/demo.py`、`app/main.py --config` 與 `claude-sonnet-5-5`；Trip Result 兩個分頁只留分頁名稱。備忘稿把「app/main.py 以設定檔啟動」改為「app/main.py 以 --config 指定設定檔啟動」（`app/demo.py`、`claude-sonnet-5-5` 原本就在備忘稿） |
| 24 | 改了 | 視覺調整 | 3×3 卡片改為 Data／Model／System／Evaluation 四欄，九項內容原文保留（第 8 節對照表）。備忘稿不改 |
| 7 | 改了 | 事實一致性修正 | 左欄第一格「五個獨立 LLM Agent」→「五 Agent 功能分工架構」（第 9 節）。備忘稿不改 |
| 14 | 改了 | 事實一致性修正 | 「短停留 3–180 秒」→「短停留 3 秒以上、未滿 180 秒」（第 10 節）。備忘稿不改 |

保留原版的項目：無。五項都在範圍內完成；P24 只有重排，沒有刪減。

### P18 使用的截圖（全部在 `docs/final/ui-guide/img/`，示範入口 S-01、合成資料）

| 編號 | 檔案 | 原尺寸 | 使用的範圍 | 投影片上的寬 |
| --- | --- | --- | --- | --- |
| ① Mission Input | `s01-a-input.png` | 742×1752 | 上方 1095 px（Trip Planner 標題到「期限」欄與說明） | 3.3 吋 |
| ② Departure Clock | `s01-r2-clock.png` | 1043×634 | 上方 590 px（不含下一個區塊的邊框） | 4.4 吋 |
| ③ Daylight Window | `s01-r3-daylight.png` | 1043×433 | 全部 | 6.14 吋 |
| ④ Validation Matrix | `s01-v2-matrix.png` | 1043×333 | 上方 290 px（不含下一個標題） | 4.0 吋 |

先以 Read 看過 `s01-p-page.png`、`s01-c-mission.png`、`s01-a-input.png`、`s01-r2-clock.png`、`s01-r3-daylight.png`、`s01-v2-matrix.png` 的內容再選；`s01-c-mission.png` 是規劃後的路線摘要，不是輸入表單，沒有採用。原本的 `s01-p-page.png` 不再使用。截圖的放大倍率（吋／原始 px）：以原整頁截圖（7.4 吋／2049 px）為 1：Departure Clock 約 1.2、Daylight Window 約 1.6、Mission Input 約 1.2（假設兩種截圖的擷取倍率相同）、Validation Matrix 約 1.1。編號圈與標籤放在截圖本身的空白深色區，沒有蓋住截圖的標題或數字（第 11 節的 PNG 核對）。

P18 備忘稿：描述的是產品頁面（左右兩區、兩個分頁、Presentation Module 只畫 Validator 的結果、示範入口全頁標示「模擬」），在新版投影片上仍成立；「截圖是示範入口」仍成立（四張都是示範入口）。D-98 的最後一句「報告最後，我會用正式入口實際操作一次。」保留。所以不改。

## 5. 與 acceptor 原文不同的用字與理由

| acceptor 原文 | 投影片用字 | 理由與出處 |
| --- | --- | --- |
| 「C2＋C3 山路代理路段」 | 「C2＋C3（中高曲率，山路的代理路段）」 | DESIGN.md 第 846 行（§6.2）的說法是「在山路的代理路段（C2＋C3）」，第 839 行是「山路的代理（中高曲率，C2＋C3）」；C2、C3 的定義是中曲率、高曲率（第 484 行）。DESIGN.md 有這個說法，所以保留，但照它的字面寫「山路的代理路段」並加上「中高曲率」，不寫成「山路代理」 |
| MAPE 以箭頭表示下降 | 「B0 14.56% vs M1 9.97%」 | 與第 20 頁同一寫法；兩個是不同方法的比較，不是時間上的下降 |
| 「本次實驗中工具增強組表現較佳，但 Validator 的額外量化效益尚未證實」 | 「A2、A3 的有效計畫產出高於 A1（Oracle 只檢查自己宣告的時間）；A3 與 A2 相同，Validator 的額外效益尚未證實」 | 「表現較佳」沒有限定指標；DESIGN.md 第 1712、1723 行（有效計畫產出 A1 0/8、A2 8/8、A3 8/8）與第 1729、1881 行（VP-D1：Oracle 只檢查計畫在自己宣告的時間下是否滿足限制，偏差有利於 A1、A2）；第 1721 行「不支持 H2」 |
| 「LOOCV」 | 「16 趟留一趟（LOOCV）」 | DESIGN.md 第 846、1674 行：H1 以 16 趟配速行程的留一趟判定；這是開發的數字，不是事前預測 |
| 「非導航比較」 | 「B0 是單一移動速度，不是導航比較」 | DESIGN.md 第 1674 行：B0 是單一移動速度，不是 Google Maps 或任何導航服務 |

## 6. P27 的寫法與出處

| 投影片上的項目 | 出處 |
| --- | --- |
| RQ1：B0 14.56% vs M1 9.97%（C2＋C3、移動時間 MAPE） | DESIGN.md 第 1612、1613 行（moving／C2+C3／16 趟：M1 9.97、B0 14.56）；第 1674 行 |
| 相對降幅 31.5% | (14.56−9.97)／14.56 = 0.3152…，與第 20 頁相同 |
| H1：supported（結果檔的判定） | DESIGN.md 第 1674 行 |
| 限定：開發的數字；16 趟留一趟（LOOCV）；B0 是單一移動速度，不是導航比較 | DESIGN.md 第 846、1674 行；第 20 頁的「判讀的限定」 |
| RQ2：A1 0/8 · A2 8/8 · A3 8/8（主要結果表的可行 8 題） | DESIGN.md 第 1712、1723 行；第 22 頁 |
| 判讀：不支持 H2 | DESIGN.md 第 1721 行、第 33 行（「照報告的原句是「不支持 H2」」） |
| A2、A3 高於 A1（Oracle 只檢查自己宣告的時間）；A3 與 A2 相同，Validator 的額外效益尚未證實 | DESIGN.md 第 1729、1881 行（VP-D1）；第 22 頁「H2 要求 A3 高於 A2 與 A1；主要結果表中 A3 與 A2 相同」「A3 與 A2 的差距不只來自 Validator」 |
| Engineering Contribution、「LLM proposes. Tools compute. Validator decides.」 | acceptor 指定的原文（D-102）；與第 4 頁「語言模型負責理解與說明，數字由確定性工具計算，再由獨立驗證檢查」一致 |

備忘稿：原本三句保留；在「執行方式與限制都寫在 GitHub 的 README 與 DESIGN.md。」之後、D-98 的「接下來實際操作一次系統；示範完回到這一頁。謝謝大家，歡迎提問。」之前加入一句 RQ1、RQ2 的結論（與投影片同一寫法：山路的代理路段＝中高曲率的 C2 加 C3、B0 14.56%、M1 9.97%、H1 supported、開發的數字、留一趟、不是和導航比較；A1 0/8、A2 與 A3 8/8、不支持 H2、A3 與 A2 相同、Validator 的額外效益尚未證實）。D-98 的句子仍在最後。

## 7. P10 的行為對照（現版 → 新版）

| 項目 | 新版 | 是否保留 |
| --- | --- | --- |
| 示範入口：合成資料、Planner 是腳本、不呼叫模型・不需要金鑰 | 方塊文字相同，只拿掉 `app/demo.py` | 保留 |
| 正式入口：Planner 經 Anthropic API 呼叫模型 | 「正式入口／Planner 經 Anthropic API／呼叫模型」；拿掉 `app/main.py --config` 與 `claude-sonnet-5-5` | 保留（兩個入口仍分開標示） |
| 啟動指令與模型名稱 | 備忘稿：「示範入口 app/demo.py」「正式入口 app/main.py 以 --config 指定設定檔啟動」「經 Anthropic API 呼叫 claude-sonnet-5-5」 | 移到備忘稿 |
| UNDERSTAND、路線解析、評估全部候選、Validator、模板＋EXPLAIN、規則 5 | 未改 | 保留 |
| 例外出口：追問騎士、路線錯誤、評估失敗（不宣稱最晚出發時間）、不可行報告 | 未改 | 保留 |
| REPLAN：最多 2 次、只調休息與加油；重新評估的回饋線 | 未改 | 保留 |
| 規則 5 通過才附加 EXPLAIN | 未改 | 保留 |
| 底部兩行：D-61 固定順序、示範入口不呼叫模型；例外出口含「最終輸出未通過規則 5（不顯示計畫狀態）」 | 未改 | 保留 |
| Trip Result 區的兩個分頁 | 「Trip Result 分頁」「Validation & Replanning 分頁」，細項清單拿掉（字級 11 → 12 pt） | 分頁名稱保留 |

## 8. P24 對照表（原九項 → 新位置）

| 原編號 | 項目（內容原文不變） | 新位置 | 新編號 |
| --- | --- | --- | --- |
| 1 | n = 1：只有一位騎士，配速不能推廣到其他人 | Data 資料 | 1 |
| 2 | 小樣本：行程 21 趟、E2 15 題；結果是描述性的，不能做統計推論 | Data 資料 | 2 |
| 5 | 路況：沒有即時來源：規則 4 UNKNOWN、計畫最多 CONDITIONAL；封路只有模擬 | Data 資料 | 3 |
| 3 | 保守估計：安全餘裕，不是校正過的分位數，沒有覆蓋率保證 | Model 模型 | 4 |
| 4 | 詞彙表：路線名稱限於詞彙表；任意地名不自動解析 | System 系統 | 5 |
| 6 | 快照：Planner 不規劃工具呼叫；預報是規劃前取得的快照；規則 3 一次只讀一個縣市 | System 系統 | 6 |
| 7 | 國道檢查：與路線同一個引擎與圖資，不是主管機關的獨立驗證 | System 系統 | 7 |
| 8 | E2 範圍：一組凍結路線、沒有真實行程題；真實預報下的規則 3 FAIL 沒有測到 | Evaluation 評估 | 8 |
| 9 | 介面（MVP+）：投影機上的可讀性尚未確認（AC-9）；375 px 只做過 smoke test | Evaluation 評估 | 9 |

九項的標題與內文逐字沿用，沒有縮短也沒有刪除。分類是 Executor 的判斷：「小樣本」同時涉及資料量與 E2 題數，放在 Data；Model 只有一項。備忘稿的敘述順序仍是原順序（1–9），與新版的分組順序不同，但每一項都有提到；依「不大幅修改既有講稿」不改。

## 9. P7 的查證

- 原 Proposal：`docs/proposal/source/04-proposed-scheme.md` 第 78 行「五個 Agent 分工」、第 85–93 行「4.4.1 多 Agent 分工」（規劃、配速分析、天氣、路況與補給、驗證），第 80 行 Analytics Engine「全部是確定性的 Python 工具」，第 311 行「LLM 負責理解與規劃，確定性的驗證規則檢查可行性」；`docs/proposal/source/slides.md` 第 141 行的講稿明確寫「驗證 Agent，它不靠語言模型判斷，而是用寫死的規則檢查計畫」。
- 結論：原 Proposal 只定義五個 Agent 的分工，並明確說驗證 Agent 不靠語言模型；沒有把五個都定義為 LLM。所以投影片左欄改為「五 Agent 功能分工架構」。右欄「單一 Planner LLM＋確定性工具＋獨立 Validator」不變。
- **只記錄、未改的同一用字（後續事項）**：第 7 頁備忘稿「五個獨立的 LLM Agent 收斂為……」；DESIGN.md 第 134 行（Scope Matrix 的 Won't 欄「五個獨立 LLM Agent」）。DESIGN.md 第 321、2038 行寫的是「五個 Agent」「五個 Agent（規劃、配速、天氣、路況與補給、驗證）」，與 Proposal 一致。DESIGN.md 不在本次可修改的檔案內；第 7 頁備忘稿依派工的 P14 同類規則只記錄。若現場被問到，口頭說「Proposal 是五個 Agent 的分工，其中驗證 Agent 本來就是規則」。

## 10. P14 的查證

- 程式：`src/moto_copilot/ingest/segments.py` 第 37、38 行（`false_stop_max_s = 3.0`、`long_stop_min_s = 180.0`）、第 211–213 行：`duration_s < false_stop_max_s` → 疑似 GPS 假停（計入移動）；否則 `duration_s < long_stop_min_s` → short，其餘 → long。即短停留是 3 ≤ d < 180 秒，長停留是 d ≥ 180 秒。
- DESIGN.md 第 517 行「3 秒以上、不到 180 秒」、第 746 行「短停留：長度 3 秒以上、不到 180 秒」、第 747 行「長停留：180 秒以上」；`src/moto_copilot/contracts/schemas.py` 第 66 行「the stops of 3 s to under 180 s」。
- 結論：「3–180 秒」與「≥180 秒」在 180 秒重疊。投影片改為「短停留 3 秒以上、未滿 180 秒」；「長停留 ≥180 秒」正確，不改。
- **只記錄、未改**：第 14 頁備忘稿「短停留是 3 秒到 180 秒的停等」（同樣在 180 秒有歧義；後一句「180 秒以上的長停留」正確）。

## 11. 驗證

- **重建前後比較**（基線＝未修改 builder 的重建結果，`cmp.py`）：27 頁；有差異的只有第 7 頁（slide）、第 10 頁（slide、notes）、第 14 頁（slide）、第 18 頁（slide、rels、四張圖）、第 24 頁（slide）、第 27 頁（slide、notes）；第 20、22 頁只有內嵌活頁簿的時間戳（第 3 節）；其他 19 頁相同；非 slide 的 part 只有 `ppt/media/image1–4.png` 不同（第 18 頁換圖）。
- **講稿 md**：與 HEAD 的差異只在第 10 頁（`--config` 一處）與第 27 頁（加一句），都是重建產生。
- **PNG 核對**：以 PowerPoint COM 唯讀、無視窗開啟（`export.ps1`：`Presentations.Open(path, $true, $false, $false)`），匯出第 7、10、14、18、24、27 頁 1920×1080 PNG，關閉簡報並 `Quit()`；匯出前腳本確認沒有 `POWERPNT` 程序，結束後也確認沒有殘留程序與 `~$final-slides.pptx`。第一輪：第 18 頁「Daylight Window」標籤換行、壓到刻度；第 27 頁兩欄下方空白偏多。修正（標籤加寬；兩欄高度 3.05 → 2.75 吋、底部框上移 0.25 吋，文字不變）後重建，重新匯出第 18、27 頁。第二輪目視：六頁都沒有溢出、重疊或截斷。第 24 頁「（AC-9）」在「AC-」後換行，屬斷行位置，文字完整。
- **字級**：各頁新增文字不小於該頁現有最小字級：第 18 頁 12–14 pt（原最小 11）；第 27 頁 13 pt 以上（原最小 13）；第 10 頁分頁名稱 12 pt（原最小 11）；第 24 頁 12–15 pt（原最小 12）。截圖內的文字是圖片，不在此列。
- **用語檢查**：`git diff -U0 HEAD -- docs/final/build_final_slides.py` 的 115 行新增行以 `Select-String` 檢查 `P90`、`百分位`、`覆蓋率`、`Google`、`警特報`、`已驗證`、`只留在`、`降至`、`山路代理`、`表現較佳`、`Live`、`優於`：只有 1 筆，是第 24 頁「沒有覆蓋率保證」（原有內容，隨重排移動）。
- **未執行**：pytest（`docs/final` 沒有對應的測試）；投影機上的實際可讀性 NOT VERIFIED（只以 1920×1080 PNG 目視）；PowerPoint 以外的檢視器 NOT VERIFIED。

## 12. 結果與狀態

- 沒有讀取、列出或搜尋 `data/`；沒有碰 `.env`、`../live2-data/`；沒有讀取 `docs/final/image.png`；沒有呼叫 API、沒有啟動 Streamlit、沒有 pip install、沒有跑 experiments 腳本。
- 修改的檔：`docs/final/build_final_slides.py`、`docs/final/final-slides.pptx`（390231 → 246502 bytes；第 18 頁不再內嵌 2049×4101 的整頁截圖）、`docs/final/final-slides-script.md`（只有重建產生的兩處）、本 worklog。
- 圖檔（session scratchpad，不進 repo）：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\slides-final\slide07.png`、`slide10.png`、`slide14.png`、`slide18.png`、`slide24.png`、`slide27.png`。
- 尚待確認：acceptor 以 PowerPoint 實際翻閱第 7、10、14、18、24、27 頁；第 7 頁備忘稿與 DESIGN.md 第 134 行「五個獨立 LLM Agent」、第 14 頁備忘稿「3 秒到 180 秒」的後續處理（第 9、10 節）；第 24 頁的分類（尤其「小樣本」放在 Data）是否符合 acceptor 的意圖。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `cwa-refresh-20261215` 上 path-limited commit 上述四個檔（SA-1）；不 push。

## 派工者紀錄（主 session）

- Binding：gov-executor，觀測 `{('claude-opus-5-5', 'high'): 113}`，與 Bindings 一致。
- Executor commit `b841ebc`：四個檔，path-limited；message 無 Claude 標記；未 stage `.claude/launch.json`、zip、pdf、`docs/final/image.png`；未 push。pptx 由 390231 降到 246510 bytes，原因是第 18 頁的整頁截圖 `s01-p-page.png` 換成四張裁切圖；派工者確認 `testzip()` 無誤、157 個 part、`ppt/media` 只有四張圖。
- 派工者以 Read 看過第 10、18、24、27 頁的 PNG：第 18 頁四張都是示範入口的合成資料畫面（日期 2026/11/22、示範模式說明），有「示範入口（模擬）／Planner 是腳本／不呼叫模型」框；第 27 頁 RQ1 用「B0 14.56% vs M1 9.97%」、RQ2 有「判讀：不支持 H2」與 Oracle 限定；第 10 頁保留全部流程與例外出口；第 24 頁九項都在、編號 1–9 不變。
- 觀察（不阻塞）：第 27 頁右下 README.md、DESIGN.md 出現兩次；第 7 頁備忘稿仍有「五個獨立 LLM Agent」、第 14 頁備忘稿「3 秒到 180 秒」，與投影片用字不一致，交 acceptor 決定。
- 未驗證：PowerPoint 實機翻閱與投影機可讀性，留給 acceptor。

## 派工者更正（2026-12-16）

- 上方派工者紀錄寫「第 24 頁九項都在、編號 1–9 不變」，有誤：重排後「路況」由原第 5 項變為第 3 項，「保守估計」第 4、「詞彙表」第 5，其餘不變。九項內容都在。第 24 頁備忘稿沒有唸編號，但敘述順序仍是原順序（路況在詞彙表之後）。由 W-QA-MERGED 的 Executor 發現。
