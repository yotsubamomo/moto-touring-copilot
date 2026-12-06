# Worklog — W-FINAL-CONSISTENCY：期末交付的一致性檢查（P11）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-CONSISTENCY |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無（只改文件與交付物的產生腳本；不改 `src/`、`app/`、`tests/`） |
| 狀態 | **完成且依 policy 未要求 independent audit** |
| 起點（基線） | branch `final-handover-deliverables`，`f6ca29c` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示**：2026-12-06「做 P11 一致性檢查」。
- **上位依據**：交接文件 `docs/handoff/HANDOFF-2026-12-06.md` 的 P11（README、DESIGN.md、PPT、論文、DIC3 的數字與用語相同）；CLAUDE.md 的用語規則。
- **判準**：數字以 `DESIGN.md` §11（結果）與 §9.7（現況）為準；交付物與它不同時改交付物。DESIGN.md 本身前後不一致時，以程式基線 `058b19e` 的追蹤中檔案為準。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。
- Bounded assignments：無。

## 3. Work performed

1. 以腳本從 `final-slides.pptx`（含備忘稿）與 `infographic-a4.pptx` 擷取文字；連同 README、講稿、DIC3 的 Markdown、論文各節，列出含關鍵數字的行與含風險用語的行，逐一與 DESIGN.md §9.7、§11 對照。
2. 核對的數字：E1 Lite（16 趟留一趟；移動時間 MAPE all 8.31／17.75、C1 20.28／25.87、C2+C3 9.97／14.56；H1 supported；餘裕係數 0.20；保留行程 3 趟只作描述）；E2（15 題＝真實預報 13＋模擬 2；主要結果表 8 可行／5 不可行；有效計畫 0/8、8/8、8/8；Oracle 違規 8/8、0/8、0/8；過度拒答 2/8、0/8、0/8；正確拒答 3/5、5/5、5/5；不支持 H2；88 次呼叫、US$2.112178）；W-LIVE-4（5 次規劃、US$0.849108）；API 累計 US$6.629282；pytest 17,382 passed；KB-v1 10 筆；模型 `claude-sonnet-5-5`；程式基線 `058b19e`；簡報 27 頁。以上在各交付物中都一致（論文把 US$2.112178 寫成 US$2.11，是四捨五入，不改）。
3. 用語規則：`ETA_safe` 都寫成保守估計並否定 P90／百分位數；≥70% 都寫成自訂的高降雨機率提醒、不是警特報；Google Maps 只出現在「不宣稱比它準」與 Scope Reduction 的脈絡；隱私說明都沒有宣稱檔案只留在使用者的電腦上。沒有違規。

## 4. 發現與修正

| # | 發現 | 依據 | 修正 |
| --- | --- | --- | --- |
| F-1 | 簡報第 12、15 頁與講稿寫「VOCAB-v1：8 條公路、6 個地標」。詞彙表實際是 8 條公路、11 個地標（19 個選項）；6 是錨點檔中的地標數（D-23） | `src/moto_copilot/kb/content/vocabulary-v1.json`（`road` 8、`landmark` 11）；DESIGN.md §7（8 筆 `sources`、19 個選項）；README 的資料來源表（19 個選項） | `build_final_slides.py`：第 12 頁改為「8 條公路、11 個地標」；第 15 頁的大數字改為「8＋11」，說明改為「8 條公路、11 個地標，其中 6 個有路線錨點」，備忘稿同步 |
| F-2 | 資訊圖表「8 條公路與地標的詞彙表」、DIC3「VOCAB-v1（8 條公路）」沒有寫地標數 | 同 F-1 | `build_dic3.py` 與 `project-analysis.md` 補上 11 個地標（DIC3 另寫明其中 6 個有路線錨點） |
| F-3 | 簡報第 7 頁「現有 21 趟 GPX（配速 16、保留 4）」與 DESIGN.md §12 的限制表「21 趟（配速 16 趟、保留 4 趟）」加總是 20，漏了維持排除的 1 趟 | DESIGN.md §5（21 趟：配速 16、保留 4、排除 1）；資訊圖表與 DIC3 已寫「排除 1」 | 兩處都補上「排除 1」 |
| F-4 | DIC3 與資訊圖表的交付現況寫「影片、demo site、log 匯出進行中」，與之後的決定不符 | 交接文件 P3、P4（本機示範）、P8、P9（log 已匯出，只交給老師） | 改為：PPT、論文初稿、log 匯出完成；Demo 是本機示範，公開 demo site 沒有架設；影片進行中 |
| F-5 | DESIGN.md §9.5 的 Final PPT／Video 對應欄仍是里程碑代號「M5」；README 的文件表沒有任何期末交付物 | `docs/final/` 的實際內容 | DESIGN.md §9.5：PPT 指到 `docs/final/final-slides.pptx`（27 頁），影片寫「尚未錄製」，另補一段期末公告的其他交付位置；README 文件表加上期末簡報、論文初稿、DIC3 與對話 log 四列 |

重新產生：`py -3 docs/final/build_final_slides.py`（27 頁，同時寫出講稿）、`py -3 docs/final/dic3/build_dic3.py`（報告 4 頁、資訊圖表）。

## 5. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 論文的「a gazetteer of 8 highways and their landmarks」不改 | 沒有錯誤的數字；論文已在 Overleaf 平衡版面（W-FINAL-PAPER-COMPILE），小幅改字會讓最後一頁重新排版 |
| D-2 | README 只加文件表的四列，不改任何指令 | W-AB12-B4 的 HR-11 依據是 README 的指令字串逐字不變；文件表不是指令 |
| D-3 | DESIGN.md 的修改只限 §9.5 與 §12 的一列 | 其餘段落的數字與交付物一致；§9.7 與 §11 是判準，不動 |

## 6. Verification

- 簡報第 7、12、15 頁以 PowerPoint 匯出成圖逐頁看過：文字沒有溢出，「8＋11」的大數字在框內。
- 資訊圖表 PNG 看過：第 11 區的 VOCAB-v1 一行、第 15 區的交付現況兩行都在框內。
- 重新擷取簡報文字：第 7 頁「排除 1」、第 12、15 頁「11 個地標」都已出現。
- 沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit`，所以 HEAD 的程式仍等於 B4，不需要重跑 pytest。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（見 commit 後的回報）。

## 7. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 論文的作者欄仍是 TODO（W-FINAL-PAPER-COMPILE C-1）。若之後補上作者或投稿資訊，要重新在 Overleaf 編譯並核對頁數 | acceptor |
| C-2 | 若之後錄完影片或架設公開 demo site，DIC3、資訊圖表、README 與 DESIGN.md §9.5 的交付現況要再更新一次 | Executor（繳交前） |

## 8. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。讀過的檔案：README.md、DESIGN.md、`docs/final/` 下的交付物與產生腳本、`docs/requirement/requirements_proposal.txt`、OC-1 的判定紀錄、`src/moto_copilot/kb/content/vocabulary-v1.json`（只數 `kind`）。
- 沒有呼叫外部服務；沒有支出；沒有 push。

**Status**：完成且依 policy 未要求 independent audit。
