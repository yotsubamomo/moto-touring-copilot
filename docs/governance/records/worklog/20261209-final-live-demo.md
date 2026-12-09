# Worklog — W-FINAL-LIVE-DEMO：現場報告的示範操作稿與演練，以及 PR #99 合併的紀錄

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-LIVE-DEMO |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無（文件；不改程式；示範只用合成資料） |
| 狀態 | **完成且依 policy 未要求 independent audit** |
| 起點（基線） | `main` 的 `a433e78`（PR #99 的合併 commit）；本機分支 `final-live-demo-script` |
| 日期 | 2026-12-09（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示**：2026-12-09 確認期末有現場報告，約 10 分鐘，用自己的筆電示範；之後指示「寫操作稿並演練」。
- **上位依據**：交接文件 `docs/handoff/HANDOFF-2026-12-06.md` 的 P3（先做本機示範）與第 4.1 節（可以公開的只有示範入口 `app/demo.py`）；README 的「快速示範（本機）」與「Demo」；期末簡報講稿 `docs/final/final-slides-script.md` 第 18、27 頁。
- PR #99 合併的紀錄：W-FINAL-RELEASE 之後的同類紀錄，2026-12-06 決定「下次有修改時一起記」。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor。
- Bounded assignments：無。

## 3. Work performed

1. 從 `main`（`a433e78`）開本機分支 `final-live-demo-script`。交接文件原本寫「接在 `record-final-pr98-merge` 上」，但該分支已經 PR #99 合併，所以改從 `main` 開。
2. **演練**：在開發用的電腦以 `.claude/launch.json` 的設定啟動示範入口（Python 3.11.2、Streamlit 1.67.0，程式等於 `058b19e`），以內建瀏覽器操作。17 個示範情境中走了三個：「可行的計畫」、「重新規劃兩次之後仍然不可行」、「同一輪追問起點、行程型態與休息地點」。時間以頁面上的腳本量測；另以 port 8502 量測伺服器啟動到健康檢查回應的時間，量完即停止該行程。結果寫在操作稿第 7 節。
3. **操作稿** `docs/final/live-demo-script.md`：放在簡報的位置、報告前的準備、五個步驟的操作與台詞（約 2 分 30 秒）、時間多出來時的追問情境、用語、可能的提問、出狀況時的處理、演練紀錄。
4. 交接文件：第 1 節的分支列改為現況（PR #99 已合併、新分支），新增「現場報告」列；P10 的待辦改為已合併；新增 P14（本項）與 P15（acceptor 在筆電上演練）。
5. README 的文件表新增操作稿一列。

## 4. PR #99 的合併與 release gate（2026-12-06 執行，本次補記）

- acceptor 2026-12-06 指示「push 並開 PR」後，`record-final-pr98-merge`（`86b3cd8`、`2efe0d7`、`9b78892`、`a27f4cc` 四個 commit）push 並開 PR #99「Final video and the PR #98 merge record」。之後依「合併並跑 gate」以 `gh pr merge 99 --merge` 合併：2026-12-06T10:08:22Z，合併 commit `a433e78`（父 commit `ca061a0`、`a27f4cc`），`gh pr view 99` 讀回 `MERGED`。本機 `main` 更新到 `a433e78`。

| 檢查（合併 commit `a433e78`） | 結果 |
| --- | --- |
| 合併 commit 的 tree 與 `a27f4cc` 相同 | 是 |
| 追蹤中的私有檔（`data/`、`.env`、`*.gpx`、`*.fit`） | 0 |
| 追蹤中的 `docs/final/devlog/sessions/` 與 `docs/final/video/build/` | 0 |
| 程式與 B4 `058b19e` 的差異（`src`、`app`、`tests`、`pyproject.toml`、`.streamlit`） | 0 個檔案 |
| 金鑰樣式（`sk-ant-`、`ghp_`、`github_pat_`、`AKIA`） | 6 行，全部帶有合成測試值的標記；沒有標記的 0 行 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` | **17382 passed**（658.99 秒） |
| `moto_copilot.contracts`（`tests/fixtures/contract_v02/mock_dataset.json`） | `pace_table: OK`、`eta_output: OK` |

pytest 與契約檢查在本機 checkout 執行：HEAD 的 tree 與 `a433e78` 相同，追蹤中的檔案在執行前後都沒有修改。

## 5. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 示範放在簡報第 18 頁之後，長度約 2 分 30 秒 | 第 18 頁介紹兩個入口；影片也在此插入示範畫面；10 分鐘中簡報仍需 7 分 30 秒 |
| D-2 | 示範兩個情境（可行、重新規劃後仍不可行），追問情境列為選用 | 兩個情境涵蓋結果、逐條規則、UNKNOWN 與重新規劃；時間有限 |
| D-3 | 操作稿不要求手動選「行程型態」 | 演練中兩個情境不選也照常規劃，採用的條件顯示「來回」；少一個操作，少一個出錯的地方 |
| D-4 | 演練只在開發用的電腦做，筆電的演練交給 acceptor（P15） | 主 session 無法操作報告用的筆電 |
| D-5 | 台詞的長度以每秒 4～5 個字估計，沒有實際計時 | 台詞要由報告者念；計時列入 P15 |

## 6. Verification

- 操作稿中的數字都來自本次演練的畫面（第 7 節），或 README「結果摘要」的既有數字（第 5 節的提問表），並標明出處的簡報頁。
- 用語：沒有把保守抵達稱為百分位數，沒有把降雨規則稱為官方警特報，沒有與導航服務比較準確度，示範結果標為腳本化的模擬。
- 程式與 B4 `058b19e` 的差異：0 個檔案（本 work item 只改文件）。

## 7. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 報告用的筆電沒有演練；第一次啟動與頁面載入可能比開發用的電腦慢 | acceptor（P15） |
| C-2 | 現場報告的日期與形式只有 acceptor 的口頭確認，repo 沒有老師的公告 | acceptor |
| C-3 | ~~本紀錄與操作稿只 commit 在本機，沒有 push~~ 已關閉：見第 9 節（PR #100 已合併） | acceptor（RB-1） |

## 8. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。沒有啟動正式入口 `app/main.py`。
- 外部服務：GitHub（push、PR、合併，見第 9 節，都依 acceptor 的指示）。示範入口不呼叫任何 API，演練只連 `localhost`。沒有支出。

## 9. push、PR #100 合併與 release gate（2026-12-09）

- acceptor 2026-12-09 指示「push 並開 PR」。push 前檢查（`13b23e1`）：領先 `origin/main` 1 個 commit、落後 0；改 4 個檔案；diff 裡沒有私有檔、`docs/final/devlog/sessions/`、`docs/final/video/build/`、`docs/review/ui-delta-review-20261120.zip` 或 `.claude/launch.json`；程式與 B4 `058b19e` 相比 0 個檔案不同；commit 訊息沒有 Claude 標記；新增的內容沒有本機使用者路徑或電子郵件。
- `git push -u origin final-live-demo-script`，遠端 tip 為 `13b23e1`。開 PR #100「Live demo script for the in-class presentation and the PR #99 merge record」，base `main`，說明沒有 Claude 標記；GitHub 回報 `MERGEABLE`／`CLEAN`，本 repo 沒有 CI 檢查。
- acceptor 指示「合併並跑 gate」：`gh pr merge 100 --merge --match-head-commit 13b23e1…`，2026-12-09T00:03:08Z 合併，合併 commit `c5c34a2`（父 commit `a433e78`、`13b23e1`），`gh pr view 100` 讀回 `MERGED`。本機 `main` 更新到 `c5c34a2`。

| 檢查（合併 commit `c5c34a2`） | 結果 |
| --- | --- |
| 合併 commit 的 tree 與 `13b23e1` 相同 | 是 |
| 追蹤中的私有檔（`data/`、`.env`、`*.gpx`、`*.fit`） | 0 |
| 追蹤中的 `docs/final/devlog/sessions/` 與 `docs/final/video/build/` | 0 |
| 程式與 B4 `058b19e` 的差異（`src`、`app`、`tests`、`pyproject.toml`、`.streamlit`） | 0 個檔案 |
| 金鑰樣式（`sk-ant-`、`ghp_`、`github_pat_`、`AKIA`） | 6 行，全部帶有合成測試值的標記；沒有標記的 0 行 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` | **17382 passed**（645.32 秒） |
| `moto_copilot.contracts`（`tests/fixtures/contract_v02/mock_dataset.json`） | `pace_table: OK`、`eta_output: OK` |

pytest 與契約檢查在本機 checkout 執行：HEAD 的 tree 與 `c5c34a2` 相同，追蹤中的檔案在執行前後都沒有修改。本節的紀錄在本機分支 `record-pr100-merge`（從 `c5c34a2` 開出），只 commit 在本機，沒有 push（RB-1）。

**Status**：完成且依 policy 未要求 independent audit。
