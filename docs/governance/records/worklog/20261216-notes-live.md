# W-NOTES-LIVE：簡報備忘稿配合簡報最後的實跑示範（2026-12-16）

## 1. 契約（派工者）

- **來源**：D-98（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的最後一列；acceptor 原文「幫我改簡報備忘稿第 2、18、27 頁 我關了」，2026-12-16）。背景：D-92、D-97，現場示範改在簡報講完之後（第 27 頁之後），用正式入口實際規劃一次。
- **lane**：Lightweight，一個 execution unit。
- **範圍**：只改 `docs/final/final-slides.pptx` 第 2、18、27 頁的備忘稿各一處（文字由派工內容逐字指定），`docs/final/build_final_slides.py` 的同三句同步修改。投影片本文、其他頁、講稿 md、`live-demo-script.md`、問答檔與程式不改。直接修補 pptx 的備忘稿 XML，不重建整份簡報；其他 part 保持位元組相同。
- **限制**：不讀 `data/`、`.env`、`../live2-data/`；不呼叫 API；不開啟 PowerPoint。
- **Audit**：預設不做 independent audit。

## 2. Executor 的派工與 binding

- 角色：Executor（`gov-executor` subagent，由主 session 依 D-98 派工）。
- Binding：本 Executor 在 context 內觀測到的 model 是 `claude-opus-5-5`；effort 在 context 內無法觀測。依 Bindings 第 3.6 節，以 subagent transcript 核對 (model, effort) 由派工者進行，本節不代填。
- Bounded assignments：沒有派任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有派任何 review。
- 執行環境：Bash 工具因 set-up 過長無法執行，改用 PowerShell 工具；Python 用 `.venv/Scripts/python.exe -I -X utf8`，腳本放在 session scratchpad，不進 repo。

## 3. 做法

- 開始前確認：沒有 `docs/final/~$final-slides.pptx` 鎖定檔、沒有 `POWERPNT` 程序；`final-slides.pptx` 與 HEAD（`869c767`）相同。
- 由 `ppt/presentation.xml` 的 `sldIdLst` 順序與各 slide 的 `_rels` 找出備忘稿：第 2、18、27 頁分別是 `ppt/notesSlides/notesSlide2.xml`、`notesSlide18.xml`、`notesSlide27.xml`（已核對，不是假設）。
- 每段要改的舊文字在 XML 中都只出現一次，且完整落在同一個 `<a:t>` 內（腳本以 assert 檢查）；以精確字串替換修改，不以 XML library 改寫整個檔。
- 重新打包時依原本的順序逐一複製每個 part 的原始 bytes，保留各自的 `compress_type` 與 `date_time`；`[Content_Types].xml` 仍是第一個。
- `defusedxml` 與 `python-pptx` 都沒有安裝（依派工指示不 pip install）；讀取驗證改用標準庫 `zipfile` 與 `xml.dom.minidom`（輸入是 repo 自己的檔案）。

## 4. 改前 → 改後

| 頁 | 改前 | 改後 |
| --- | --- | --- |
| 2 | 「第五部分是實作、介面與現場示範，以及兩個正式實驗的結果；」；最後一句是「……以及我們怎麼用 AI 與治理流程完成這個專題。」 | 「第五部分是實作、介面，以及兩個正式實驗的結果；」；最後一句之後加「報告最後，我會用正式入口實際操作一次系統。」 |
| 18 | 最後一句「接下來我直接在示範入口操作一次。」 | 「報告最後，我會用正式入口實際操作一次。」 |
| 27 | 「謝謝大家，歡迎提問。」 | 「接下來實際操作一次系統；示範完回到這一頁。謝謝大家，歡迎提問。」 |

`build_final_slides.py`：第 260–261、761、1021 行改成同樣的文字，只改字串（`git diff --stat`：4 insertions、4 deletions）。

## 5. 驗證

- **備忘稿全文比對**（27 頁，改前取自 HEAD 的副本）：只有第 2、18、27 頁有差異；以 `difflib` 列出的差異恰好是上表三處（第 2 頁刪「與現場示範」並在結尾插入一句；第 18 頁最後一句替換；第 27 頁在「謝謝大家」之前插入一句）。
- **zip 比對**：part 清單與順序相同（154 個 part）；第一個 part 是 `[Content_Types].xml`；bytes 不同的只有 `notesSlide2.xml`、`notesSlide18.xml`、`notesSlide27.xml`；所有 part 的 `compress_type` 相同；`testzip()` 回傳 None。
- **開啟驗證**：三個修改過的 XML 都能被 `xml.dom.minidom` parse，並由新檔讀出上表的三頁新備忘稿。`python-pptx` 未安裝，NOT RUN；PowerPoint 開啟 NOT RUN（依派工指示不開啟）。
- **與建置腳本一致**：以 `ast` 取出 `build_final_slides.py` 的字串常數，新 pptx 第 2、18、27 頁的備忘稿全文都與其中一個字串完全相同；舊文字「與現場示範」「接下來我直接在示範入口操作一次」已不在腳本中。未執行 `build_final_slides.py`（依派工指示不重建）。
- **用語檢查**：新增文字不含 `P90`、`百分位`、`警特報`、`Google Maps`、`只留在`。
- **測試**：`tests/` 中沒有任何檔案引用 `docs/final`、`final-slides` 或 `build_final_slides`，沒有相關測試，未執行 pytest。

## 6. 結果與狀態

- 沒有讀取 `data/`、`.env`、`../live2-data/`；沒有呼叫 API；沒有開啟 PowerPoint；沒有改投影片本文、其他頁的備忘稿、講稿 md、`live-demo-script.md`、問答檔或程式。
- 注意事項：`final-slides.pptx` 檔案大小 387061 → 387153 bytes（三段新增文字）。acceptor 下次開啟時，建議翻到第 2、18、27 頁的備忘稿目視確認一次。
- **完成狀態**：完成，依 policy 未要求 independent audit。
- **Commit**：在 `cwa-refresh-20261215` 上 path-limited commit `final-slides.pptx`、`build_final_slides.py` 與本 worklog（SA-1）；不 push。

## 派工者紀錄（2026-12-16）

- **Binding**：結案前讀 subagent transcript，`agentType` = `gov-executor`，觀測到 `{(claude-opus-5-5, high): 34}`，只有一個元素，等於有效 mapping。
- **Executor 的 commit**：`09c24cb`，只含 `final-slides.pptx`、`build_final_slides.py` 與本 worklog；message 沒有 Claude 標記。
- **派工者的核對**：自行從新的 pptx 讀出第 2、18、27 頁的備忘稿，結尾恰好是三處新文字；`testzip()` 無錯誤，154 個 part。
- **沒有做的**：以 PowerPoint 實際開啟（由 acceptor 上台前確認）；push、PR（RB-1）。
