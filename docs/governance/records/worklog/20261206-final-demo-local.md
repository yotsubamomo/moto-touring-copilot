# Worklog — W-FINAL-DEMO-LOCAL：README 的本機示範步驟

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-DEMO-LOCAL |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無；依 Bindings 第 5 節 Lightweight audit 預設，不要求 independent audit |
| 狀態 | **完成且依 policy 未要求 independent audit** |
| 起點（基線） | branch `final-handover-deliverables`，`f02b1f7` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示（Outcome Contract）**：2026-12-06，主 session 問「Demo site 要怎麼做？」（選項：架設公開示範站／只寫本機執行步驟），acceptor 回答「先做本機」。
- **上位依據**：`docs/requirement/announcement-20261205-final-submission.txt` 的「1. github with demo site」。
- **範圍**：README 的本機示範步驟與交接文件的規劃更新。公開託管的 demo site 不在本項；是否另外架站由 acceptor 之後決定（`docs/handoff/HANDOFF-2026-12-06.md` 的 P5）。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor（進入條件同 `20261205-req-announcement.md` 第 2 節）。
- Bounded assignments：無。

## 3. Work performed

- `README.md` 在簡介之後新增「快速示範（本機）」一節：取得原始碼、Git Bash 與 Windows PowerShell 兩種安裝與啟動指令、開啟 `http://localhost:8501`、選情境與規劃、停止；寫明目前沒有公開的 demo site、示範入口只用合成資料、不需要金鑰、不呼叫 API，結果不是實際執行也不是實驗結果。
- `docs/handoff/HANDOFF-2026-12-06.md`：P3、P4 標為完成；P5、P6 改為選擇性的公開 demo site。
- 沒有修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 本機示範步驟放在 README 的開頭附近，原有的「安裝」「執行」「Demo」各節不改 | 讀者先看到最短的路徑；已驗證步驟的紀錄（W-AB12-B4）維持原樣 |
| D-2 | PowerShell 的啟動指令標示「在本專題的開發環境執行過」，安裝的兩行標示 NOT VERIFIED；macOS 與 Linux 標示 NOT VERIFIED | 只寫實際執行過的範圍 |

## 5. Verification

- 以 PowerShell 執行 `$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m streamlit run app/demo.py`（使用既有的 `.venv`，不是全新環境），在內建瀏覽器開啟 `http://localhost:8501`：頁面顯示示範模式的說明；載入預設情境「示範：可行的計畫（附上 Planner 的補充說明）」並按「規劃」，結果顯示 FEASIBLE、最晚可行出發 16:45、典型與保守抵達 16:51（合成資料）。之後停止伺服器。
- 為了以內建瀏覽器啟動，新增了未追蹤的 `.claude/launch.json`（不 commit）。
- clone 網址與 `CLAUDE.md` 記載的 repo（`yotsubamomo/moto-touring-copilot`）相同。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（見回報）。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 「github with demo site」是否接受本機示範，由 acceptor 判斷；若需要公開網址，見交接文件 P5 | acceptor |

## 7. Remaining work

- 無（本項）。

## 8. 存取

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行 `experiments/` 下的腳本；示範入口不呼叫任何 API；沒有支出；沒有 push。

**Status**：完成且依 policy 未要求 independent audit。
