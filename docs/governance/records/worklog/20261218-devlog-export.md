# Worklog — W-DEVLOG-2：重新匯出對話開發 log

| 欄位 | 內容 |
| --- | --- |
| Work item | W-DEVLOG-2（承接 W-FINAL-DEVLOG，`20261206-final-devlog.md`） |
| Lane | Lightweight，一個 execution unit |
| 高風險類別 | 涉及 H-2 的範圍：輸出不進 git，只交給老師；repo 內只有腳本、說明與不含命中內容的掃描報告 |
| 狀態 | **完成且依 policy 未要求 independent audit**（審閱清單待 acceptor 看過，繳交屬 RB-2） |
| 起點（基線） | branch `devlog-export-20261218`，`d8cbbe3` |
| 日期 | 2026-12-18 |

## 1. Contract reference

- D-127（`decisions/decision-20261127-acceptor-authorizations.md`）：重新匯出對話開發 log；範圍沿用 2026-12-06 的決定並更新到匯出當時；補強去識別化；自動規則抓不到的項目列成清單交 acceptor，不寫進 repo。
- 上位依據：期末公告第 6 項「對話開發 log 匯出」。

## 2. Executing role and binding reference

- 角色：`executor`（`gov-executor`）。派工限制只能讀主 session 的 transcript，不讀 `subagents/`，所以本 assignment 的 agentId 與 (model, effort) 由派工者在採用前核對。
- Bounded assignments：無。沒有 escalation 或替代。

## 3. Work performed

- `build_devlog.py`：
  - 納入 `d003945e`；`4aa33b53` 更新到最後一則；其餘 6 個 session 在 12-06 之後沒有新的對話。
  - `d003945e` 由 `4aa33b53` 分支而來，共同的 1,286 筆紀錄以 uuid 去重，只留在 `4aa33b53`，並在 `d003945e` 的第一個檔註明。
  - 修正原本會漏掉的內容：附圖或附 system reminder 的途中訊息（2 則）、斜線指令的參數、超過 1,500 字的 AskUserQuestion 回答、被截短的題目與沒有列出的選項。
  - 去除或改標示：side-session 事件、App「Create PR」按鈕的範本、中斷標記、API 錯誤、`pasted_content` 標籤、由另一個 session 代擬的開場訊息。
  - 新增遮蔽：姓名（中英文）、資料夾 slug 中的使用者名稱、私人網址、UUID 與工具 id、deviceId、IP、更多金鑰樣式、小數 2 位的經緯度數對。
  - 新增 `00-INDEX.md`、審閱清單、zip、`--self-test`，以及未列入的主 session 警告。
- `.gitignore`：加入 `*.local.json`（姓名清單與審閱關鍵字）。
- `README.md`、`scan-report.md` 更新。
- 不進 git 的輸出：`sessions/` 的 31 個 session 檔、`00-INDEX.md`、審閱清單、`devlog-20261218.zip`（678,262 bytes）。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 排除 `0653fa47` | 內容只有 2026-11-18 的三則使用者訊息，問題目能不能達到碩班論文標準、要不要投稿，屬論文評估；與 2026-12-06 的決定一致。它談的是本專題的 Proposal，若 acceptor 想納入，改 `SESSIONS` 即可 |
| D-2 | 姓名清單放在 `docs/final/devlog/names.local.json`；缺少時腳本拒絕執行 | 不讓遮蔽在無人察覺時失效 |
| D-3 | 保留 subagent 的短 agentId 與 commit SHA | repo 的公開紀錄本來就有，不是憑證 |
| D-4 | GitHub 帳號保留 | 契約要求保留公開 repo 的網址，兩者分不開 |
| D-5 | 掃描報告分成「必須為 0」與「供人閱讀的關鍵字」兩表 | 舊版把金鑰前綴的討論和金鑰本體算在同一列，無法直接判讀 |

## 5. Verification

- `--self-test`：27 個合成字串（含金鑰樣式與虛構姓名）在遮蔽前都被掃描抓到、遮蔽後殘留為 0；8 個應保留的字串不變；6 個擷取案例通過。
- 殘留掃描：15 列全部為 0，沒有例外。另以獨立寫的掃描檢查 zip 內容：姓名、使用者名稱、email、家目錄、軌跡檔名、金鑰本體、座標、Overleaf 專案、臨時通道、system reminder、任務通知都是 0。
- 使用者訊息數，transcript 與輸出逐類對照，完全相符：一般訊息 336、途中送出 24、AskUserQuestion 回答 31，合計 391。
- 完整性：另寫一支腳本從 transcript 取出每一段使用者文字與 Claude 回覆，逐段比對輸出。Claude 回覆 2,127 段全部找到、順序正確；使用者文字只有 2 段 `/autocompact` 的參數標籤格式不同，內容已在輸出中。
- 工具輸出與 thinking：抽取每個超過 400 字的工具結果與每個 thinking 區塊比對輸出，thinking 0；工具結果 19 筆相符，18 筆是刻意保留的 AskUserQuestion 回答，1 筆是使用者自己也貼過的繳交公告。
- 抽查 12 段（最早、最晚、途中訊息、附圖訊息、AskUserQuestion、Claude 回覆）：都一致。
- 人工讀過：12-18 的 session 檔全文（不含工具行，長段落截到 900 字），以及所有使用者訊息的開頭。其他 Claude 回覆沒有逐行讀過，審閱清單以關鍵字搜尋產生。
- `git check-ignore`：`sessions/`、zip、審閱清單、`names.local.json`、`review.local.json` 都被忽略；`git status` 沒有它們。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。
- pytest：NOT RUN。沒有動到 `src/`、`tests/` 或產品設定。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 審閱清單第 1 節的項目要由 acceptor 決定交不交，包括組內分工的說法與繳交物不一致 | acceptor |
| C-2 | 匯出時主 session 仍在進行，之後的對話不在內；繳交前若要補上，重新執行腳本 | acceptor／派工者 |
| C-3 | 自動規則與關鍵字搜尋都不能證明沒有遺漏的個資；輸出只適合交給老師 | acceptor |

## 7. Remaining work

- acceptor 看過審閱清單後自行繳交（RB-2）。沒有 push。

## 8. 存取

- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、`.env`、`../live2-data/`；沒有讀 `docs/final/image.png`。
- transcript 只讀本專案資料夾的 8 個主 session 檔與 `aiot-classwork` 的 `206fd971`，都在本機處理，沒有連外。沒有支出。

## 派工者紀錄（主 session）

- Binding：派工者從 transcript 讀出 gov-executor `{('claude-opus-5-5', 'high'): 57}`，與 Bindings 一致。
- Executor commit `7e52fe5`：五個檔，path-limited；未 push；`sessions/` 與 zip 沒有被追蹤。
- 派工者另外掃描繳交用 zip（32 個檔，`testzip()` 為 None，不含審閱清單與姓名清單）：座標、email、使用者名稱、組員姓名、Overleaf 專案網址、deviceId、hook 文字、軌跡檔名都是 0；金鑰樣式 8 筆，都是說明金鑰前綴的文字，長度 11～13 字元，不是金鑰。
- 審閱清單交 acceptor 判斷；繳交由 acceptor 自行進行（RB-2）。
