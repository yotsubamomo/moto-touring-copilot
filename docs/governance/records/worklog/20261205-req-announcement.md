# Worklog — W-REQ-ANN：把老師 2026-12-05 的期末繳交公告存進 `docs/requirement/`

| 欄位 | 內容 |
| --- | --- |
| Work item | W-REQ-ANN |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無；依 Bindings 第 5 節 Lightweight audit 預設，不要求 independent audit |
| 狀態 | **完成且依 policy 未要求 independent audit** |
| 起點（基線） | branch `final-handover-deliverables`，由 `oc1-run7-e2` 的 `8fe8f3a`（= `origin/oc1-run7-e2`）建立 |
| Subject | 本 worklog 與 `docs/requirement/announcement-20261205-final-submission.txt` 的同一個本機 commit（hash 見回報） |
| 日期 | 2026-12-05（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示（Outcome Contract，Bindings 第 4 節）**：2026-12-05，acceptor 貼上老師的公告「期末報告繳交 12/26 (六)」並說「更新老師又改的東西」；主 session 問「先把公告存進 docs/requirement/，再開始起草 Final PPT？」，acceptor 回答「**好，照這順序**」。
- **RB-5**：`docs/requirement/` 是上位契約，修改保留給 acceptor。本項只**新增**一個檔，不改寫既有的三個檔與 `requirements_proposal.txt`；新增由上述回答授權。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。
- 進入條件（Bindings 第 3.5 節）：(1) acceptor 的直接指示、lane Lightweight；(2) 本 session transcript 最近 400 行的 model／effort 記錄為 `claude-opus-5-5`／`high`（69 筆，無其他值）；(3) 已讀 `.claude/agents/gov-executor.md`；(4) 本 worklog。
- Bounded assignments：沒有使用。

## 3. Work performed

- 新增 `docs/requirement/announcement-20261205-final-submission.txt`：acceptor 貼上的公告原文，逐字保存（含原文的簡體字欄位名稱與分隔線），沒有加註或改寫。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 檔名 `announcement-20261205-final-submission.txt`，純文字 | 與既有的 `requirements_proposal.txt` 同格式；日期是 acceptor 貼上的日期，不是老師發布的日期（公告的開放繳交時間是 2026-11-18，發布或修改日期不明） |
| D-2 | 檔內不加說明文字 | 上位契約保存原文；出處與日期記在本 worklog |

## 5. Verification

- `git diff --name-only` 只有本檔與本 worklog（見回報）。
- 既有的 `docs/requirement/` 檔沒有變動（`git diff --quiet -- docs/requirement/requirements_proposal.txt` 等，見回報）。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | Bindings 第 2 節的上位契約表只列 `docs/requirement/` 既有的檔，沒有這份公告。是否把它列為上位契約、與 `requirements_proposal.txt` §六B 的關係（舊稿寫「>20 pages」「>10 min」，公告寫「20 pages」「10 min」；公告新增 demo site、會議論文初稿、DIC3 專案解析＋資訊圖表、對話開發 log 匯出；繳交日 2026-12-26、不收遲交、占 15%）屬 Bindings 的修改（RB-5），由 acceptor 決定 | acceptor |
| C-2 | 公告中的「DIC3」：acceptor 2026-12-05 指向本機的 `aiot-classwork-DIC-3`、`aiot-classwork-DIC-4` 兩個 repo 作為參考；該兩個 repo 不在本 repo 內，本 worklog 不引用其內容 | acceptor（知悉） |

## 7. Remaining work

- 無（本項）。下一個 work item 是 Final PPT 的起草（acceptor 同一回答的第二步）。

## 8. 存取

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行 `experiments/` 下的腳本；沒有網路、API 或 LLM 請求，沒有支出；沒有 push。

**Status**：完成且依 policy 未要求 independent audit。
