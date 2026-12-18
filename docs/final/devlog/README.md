# 對話開發 log 匯出

期末公告第 6 項「對話開發 log 匯出」的交付。內容是本專題開發時，使用者與 Claude Code 的對話紀錄，已去識別化，格式為 Markdown。

> **狀態：只交給老師，不放進公開 repo。** `sessions/` 在 `.gitignore` 內，所以 repo 裡只有腳本、說明與掃描報告。2026-12-18 更新到匯出當時（W-DEVLOG-2，D-127、D-128），由 acceptor 看過審閱清單後繳交。

## 範圍

- **包含**（2026-10-31 到 2026-12-18，31 個檔）：
  - 這台電腦上 moto-touring-copilot 的 7 個 Claude Code 主 session 的主對話；
  - Proposal 階段在 `aiot-classwork` 做的技術審查 session（2026-10-31）。
- **不包含**：
  - subagent（Executor、Reviewer 等）的對話，以及 Codex 的 session；
  - 「碩班論文畢業標準評估」session：問的是題目能不能當論文，不是本專題的開發（2026-12-06 的決定，2026-12-18 再確認一次，之後沒有新內容）；
  - 其他電腦上的 session。
- **不重複**：`d003945e` 是從 `4aa33b53` 分支出來的，開頭帶著同一段對話。共同的部分只放在 `4aa33b53` 的檔案，`d003945e` 的第一個檔在開頭註明。

## `sessions/` 的內容（不進 git）

| 檔案 | 用途 |
| --- | --- |
| `<日期>_<session>.md` | 對話內容，依 session 與日期（UTC+08:00）分檔 |
| `00-INDEX.md` | 索引：本匯出略去的類別與處數，每個檔的日期、主題、訊息數 |
| `devlog-<匯出日期>.zip` | 繳交用，只含上面兩種檔案 |
| `REVIEW-給使用者.md` | 給 acceptor 的審閱清單，**不在 zip 內** |

## 每則對話保留什麼

| 保留 | 去掉 |
| --- | --- |
| 使用者的訊息，包括 Claude 工作中途送出的訊息、貼上的內容、斜線指令與參數、AskUserQuestion 的回答 | 所有工具輸出（指令結果、讀到的檔案內容等） |
| Claude 的回覆文字，以及 AskUserQuestion 的完整題目與選項 | thinking、system reminder、hook 輸出、任務通知、skill 內文 |
| 每個工具呼叫一行：工具名稱，加上說明、檔案路徑或搜尋樣式 | 圖片（以 `[image]` 標示） |

Context compaction、使用者中斷、沒有送出的問題卡與 API 錯誤，各以一行 Note 代替。由另一個 Claude session 代擬的開場訊息會標明。

## 去識別化

`build_devlog.py` 對輸出的每一段文字做以下替換：

- OS 使用者的家目錄 → `<HOME>`，session 暫存資料夾 → `<scratchpad>`，使用者名稱（含資料夾 slug 中的）→ `<USER>`
- 使用者本人的姓名 → `<USER>`，組員的姓名 → `<MEMBER>`，涵蓋中文，以及英文的各種順序與分隔寫法。姓名清單在 `names.local.json`，不進 git；沒有這個檔，腳本會拒絕執行
- email → `<EMAIL>`
- 金鑰樣式（`sk-ant-…`、`ghp_…`、`AKIA…`、氣象署授權碼、JWT、私鑰等），以及 `…API_KEY=值` 的值 → `<SECRET>`
- Overleaf 專案、claude.ai 頁面、Google 文件、YouTube Studio 與臨時通道的網址 → `<URL>`
- UUID、瀏覽器 deviceId、API 與遠端工具的 id → `<ID>`；本機以外的 IP → `<IP>`
- `data/private/` 底下的路徑 → `data/private/<PATH>`；軌跡檔名（`.gpx`、`.fit` 等）→ `<TRACK_FILE>`
- 座標：
  - 台灣經緯度範圍內、小數 3 位以上的數字，以及小數 2 位以上的經緯度數對 → `<COORD>`
  - 經緯度關鍵字（lat、lon、北緯、東經等）後面的數字 → `<COORD>`
  - 提到座標的行內，4 位以上的數字與小數部分 → `<NUM>`
- 網址的 query string → `<QUERY>`

公開的內容保留：GitHub 帳號與 repo、demo site、YouTube 影片網址。

替換的次數與殘留掃描的結果見 `scan-report.md`。掃描報告只列數量與行號，不列命中的內容。

## 略去組內事務（D-128）

談組內人數與組員分工、專題寫成一人或小組的說法、論文作者人選與順序的句子或段落，由學生決定略去。

- **一定留標記**：每一處以 `〔此處略去：組內事務〕` 取代，不做沒有標記的刪除。相鄰的幾句合併為一處。訊息的標題與時間、同一則訊息的其他內容都保留。
- **處數**：2026-12-18 的匯出共 52 處，分布在 4 個檔（`scan-report.md` 列出每個檔的數量）。`00-INDEX.md` 也寫明略去的類別、處數、檔案，以及由學生決定。
- **不受影響的內容**：系統設計上的分工（例如五個 Agent、Planner 與 Validator）、「一位騎士」等資料的說法、給組員審閱 UI 的敘述。
- 規則放在 `omit.local.json`，不進 git，因為規則本身會透露內容；沒有這個檔，腳本會拒絕執行。

## 已知限制

- 自動規則抓不到地名、車輛資訊，或使用者不想交出的內容。這些列在 `REVIEW-給使用者.md`，由 acceptor 判斷。清單是用關鍵字找的，沒有逐行讀完全部回覆。
- 姓名已遮蔽，但 repo 與論文是公開的，仍然可以對應到作者。略去組內事務也只影響這份 log，公開 repo 的紀錄沒有改。
- 最後一個 session 還在進行，匯出內容只到產生的時間點為止；之後的對話要重新執行腳本才會納入。
- 只匯出了這台電腦上的紀錄。

## 重新產生

在 repo 根目錄執行：

```bash
py -3 -I -X utf8 docs/final/devlog/build_devlog.py --self-test
py -3 -I -X utf8 docs/final/devlog/build_devlog.py
```

- 第一行用合成字串檢查遮蔽規則與掃描規則。第二行重新產生 `sessions/`、zip 與 `scan-report.md`，會蓋掉 `sessions/` 內的手動修改。
- 若專案資料夾出現新的主 session，腳本會印出警告，要先決定納入（`SESSIONS`）或排除（`EXCLUDED`）。
- `names.local.json` 的格式：`{"people": [{"tag": "<MEMBER>", "zh": ["全名", "名"], "surname": ["姓的拼法"], "given": [["第一字的拼法"], ["第二字的拼法"]], "extra": ["其他 regex"]}]}`。`review.local.json` 是審閱清單的關鍵字，沒有它就不產生清單。
- 腳本只讀本機的 Claude Code transcript（`~/.claude/projects/`），不讀 `data/`，也不連網。
