# 對話開發 log 匯出

期末公告第 6 項「對話開發 log 匯出」的交付。內容是本專題開發時，使用者與 Claude Code 的對話紀錄，已去識別化，格式為 Markdown。

> **狀態：等 acceptor 審閱（交接文件 P9）。** `sessions/` 在 `.gitignore` 內，審閱前不進 git，也不公開。審閱完成後，由 acceptor 決定要放進 repo，或只交給老師。

## 範圍

acceptor 在 2026-12-06 決定（W-FINAL-DEVLOG）：

- **包含**：這台電腦上 moto-touring-copilot 的 6 個 Claude Code 主 session 的主對話（2026-11-17 起），以及 Proposal 階段在 `aiot-classwork` 做的技術審查 session（2026-10-31）。
- **不包含**：
  - subagent（Executor、Reviewer 等）的對話，以及 Codex 的 session；
  - 與本專題無關的「碩班論文畢業標準評估」session；
  - 其他電腦上的 session。

## 每則對話保留什麼

| 保留 | 去掉 |
| --- | --- |
| 使用者的訊息，包括 Claude 工作中途送出的訊息，以及 AskUserQuestion 的回答 | 所有工具輸出（指令結果、讀到的檔案內容等） |
| Claude 的回覆文字 | thinking、system reminder、hook 輸出、任務通知 |
| 每個工具呼叫一行：工具名稱，加上說明、檔案路徑或搜尋樣式 | 圖片（以 `[image]` 標示）；context compaction 的摘要（以一行說明代替） |

## 去識別化

`build_devlog.py` 對輸出的每一段文字做以下替換：

- OS 使用者的家目錄 → `<HOME>`，session 暫存資料夾 → `<scratchpad>`，使用者名稱 → `<USER>`
- email → `<EMAIL>`
- 金鑰樣式（`sk-ant-…`、`ghp_…`、`AKIA…` 等），以及 `…API_KEY=值` 的值 → `<SECRET>`
- `data/private/` 底下的路徑 → `data/private/<PATH>`；軌跡檔名（`.gpx`、`.fit` 等）→ `<TRACK_FILE>`
- 座標：
  - 台灣經緯度範圍內、小數 3 位以上的數字 → `<COORD>`
  - 經緯度關鍵字（lat、lon、北緯、東經等）後面的數字 → `<COORD>`
  - 提到座標的行內，4 位以上的數字與小數部分 → `<NUM>`
- 網址的 query string → `<QUERY>`

替換的次數與殘留樣式的掃描結果見 `scan-report.md`。掃描報告只列數量與行號，不列命中的內容。

## 已知限制

- 自動規則抓不到地名。若對話提到住家附近的地點，要靠人工審閱。
- 目前這個 session 還在進行，匯出內容只到產生的時間點為止；之後的對話要重新執行腳本才會納入。
- 只匯出了這台電腦上的紀錄。

## 重新產生

在 repo 根目錄執行：

```bash
py -3 -I docs/final/devlog/build_devlog.py
```

腳本只讀本機的 Claude Code transcript（`~/.claude/projects/`），不讀 `data/`，也不連網。
