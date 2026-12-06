# Worklog — W-FINAL-DEVLOG：對話開發 log 的去識別化匯出

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-DEVLOG |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 涉及私有資料的範圍（RB-7）：匯出範圍與內容層級已由 acceptor 決定；匯出結果在審閱前不進 git |
| 狀態 | **完成且依 policy 未要求 independent audit**（匯出結果待 acceptor 審閱，見第 7 節） |
| 起點（基線） | branch `final-handover-deliverables`，`3a16d75` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示（Outcome Contract）**：2026-12-06，acceptor 說「做 log 匯出」。主 session 以 AskUserQuestion 問了範圍與內容層級，acceptor 都選了推薦選項：
  - 「主對話（推薦）」：6 個 moto-touring 主 session 的主對話（排除碩班論文那一個）加上 Proposal 階段的技術審查 session，不含 subagent 與 Codex。
  - 「去掉工具輸出（推薦）」：保留使用者訊息與 Claude 的回覆，工具呼叫各一行，工具輸出全部去掉；遮蔽路徑中的使用者名稱、email、金鑰與座標樣式，並附掃描報告；主 session 只看命中數量，不讀命中的原文。
- **上位依據**：`docs/requirement/announcement-20261205-final-submission.txt` 的「6. 對話開發 log 匯出」；交接文件 P7、P8。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor（進入條件同 `20261205-req-announcement.md` 第 2 節）。
- Bounded assignments：無。

## 3. Work performed

- 清點本機的 transcript，只輸出 metadata（session id、時間範圍、訊息數、標題），不輸出內容：
  - Claude Code：本 repo 7 個主 session，共 249 MB，另有 251 個 subagent 檔案；
  - Codex：100 個提到本 repo 的 session（2026-11-17～11-27）；
  - Proposal 審查：`aiot-classwork` 的 1 個 session。
- 新增 `docs/final/devlog/build_devlog.py`：從 transcript 擷取主對話，套用去識別化規則，依 session 與日期（UTC+08:00）分檔輸出到 `docs/final/devlog/sessions/`，並產生 `scan-report.md`。
- 新增 `docs/final/devlog/README.md`（範圍、保留與去掉的內容、去識別化規則、限制）。另新增 `docs/final/devlog/.gitignore`，把 `sessions/` 排除在 git 之外。
- 產生的匯出：20 個 Markdown 檔，約 24,000 行，1.4 MB。
- 交接文件的 P7、P8 標為完成。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 匯出結果放在 `docs/final/devlog/sessions/`，以 `.gitignore` 排除 | 審閱（P9）前不進 git；放在 repo 內方便 acceptor 開啟 |
| D-2 | 依 session 與日期分檔 | 主 session 從 11-17 跑到 12-06，單一檔案太長 |
| D-3 | 座標遮蔽分三層：台灣範圍、小數 3 位以上的數字；經緯度關鍵字後面的數字；提到座標的行內 4 位以上的數字 | 第一輪掃描發現 2 位小數的「北緯／東經」寫法，以及只有小數部分的片段，原本的規則沒有抓到 |
| D-4 | 腳本中以 `os.path.expanduser` 取得家目錄與使用者名稱，不把使用者名稱寫進原始碼 | 腳本本身要進 git |
| D-5 | AskUserQuestion 的回答保留成使用者訊息 | 這是使用者的決定，屬於對話開發的內容 |

## 5. Verification

- 第三輪產生後，`scan-report.md` 的殘留掃描：
  - email、家目錄路徑、使用者名稱、2 位小數以上的經緯度數對、經緯度關鍵字後的數字、座標行內的長數字：各 0 行。
  - 金鑰樣式 12 行：逐行看過（數字以 `#` 遮蔽），都是在談前綴格式（例如 `sk-ant-api##-`）或掃描規則，沒有金鑰本體。
  - 經緯度關鍵字 10 行、住家關鍵字 5 行：逐行看過，數值都已遮蔽；內容是討論測試用的虛構座標與隱私規則。
- 另以字串搜尋確認：
  - 使用者帳號的 email 前綴與 `gmail` 都是 0 筆。
  - `ANTHROPIC_API_KEY=` 後面的 5 筆都是佔位字（「你的金鑰」、`<SECRET>`、程式片段）。
- 抽看 `2026-12-06_4aa33b53.md` 的開頭，格式正確：標題、時間、工具摘要行。
- `git status --ignored docs/final/devlog`：`sessions/` 顯示為 ignored。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（見回報）。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 自動規則抓不到地名。審閱時要注意對話中是否提到住家附近的地點，或可以推回行程的描述 | acceptor（P9） |
| C-2 | 匯出時本 session 仍在進行，只匯出到產生的時間點為止；繳交前可以重新執行腳本補上 | Executor（P11 前） |
| C-3 | 其他電腦上的 session、subagent 與 Codex 都不在範圍內 | acceptor |

## 7. Remaining work

- ~~P9：acceptor 審閱 `docs/final/devlog/sessions/`，決定要進 repo（移除 `.gitignore` 規則後 commit），或只交給老師。~~
- **P9 結論（2026-12-06）**：acceptor 表示不逐檔審閱，請主 session 下結論。主 session 先以腳本補做一次地址層級的掃描，只輸出數量：
  - 門牌（數字＋號／巷／弄）13、路名樣式 64、村里鄉鎮樣式 43、公路編號 11；和「住家」等關鍵字同一行的：各 0。
  - 這些規則有大量誤判（例如 Issue 編號、一般詞彙），但只看數量無法證明其中沒有真實地點；要證明就得有人逐行讀。
  - 結論：**只交給老師，不進公開 repo**。`sessions/` 保留在 `.gitignore`。理由是 repo 公開、push 後無法收回，而自動規則抓不到地名；交給老師時受眾有限，不需要逐檔審閱也能接受。
  - 繳交前重新執行 `build_devlog.py`（C-2），再由 acceptor 交出（RB-2）。若之後改變主意要公開，需要先逐檔人工審閱。

## 8. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`。
- 本機 transcript 只由腳本在本機處理。主 session 讀到的內容只有：
  - metadata 與數量；
  - 殘留命中行（數字已以 `#` 遮蔽）；
  - 本 session 當天的一段輸出。
- 沒有把 transcript 送到外部服務；沒有執行 `experiments/` 下的腳本；沒有支出；沒有 push。

**Status**：完成且依 policy 未要求 independent audit；匯出結果待 acceptor 審閱。
