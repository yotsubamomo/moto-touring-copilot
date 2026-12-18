# Worklog — W-PAPER-AUTHORS：論文作者欄

| 欄位 | 內容 |
| --- | --- |
| Work item | W-PAPER-AUTHORS |
| Lane | Lightweight，一個 execution unit |
| 高風險類別 | 無；依 Bindings 第 5 節不要求 independent audit |
| 狀態 | **完成且依 policy 未要求 independent audit**（LaTeX 編譯 NOT RUN） |
| 起點（基線） | branch `paper-authors-20261218`，`cf62f34` |
| 日期 | 2026-12-18 |

## 1. Contract reference

- D-122（`decisions/decision-20261127-acceptor-authorizations.md`）：三位作者的順序、英文拼法與單位，只改 `docs/final/paper/` 的作者欄與 README 的待辦。
- D-123 第 (5) 項：執行中收到的補充指示，系所填 Department of Computer Science and Engineering。收到時還沒有 commit，所以併入同一個 commit。

## 2. Executing role and binding reference

- 角色：`executor`（`gov-executor`）。agentId `agent-a93b9213741b22b16`，commit 前 26 則都是 (`claude-opus-5-5`, `high`)；之後的部分由派工者在採用前核對。
- Bounded assignments：無。沒有 escalation 或替代。

## 3. Work performed

- `docs/final/paper/main.tex`：填入作者欄；移除作者欄的 TODO 註解與已無人使用的 `\todo` 巨集及其說明註解。
- `docs/final/paper/README.md`：更新「投稿前要處理的事」；「編譯」一節註明 2026-12-06 之後的修改還沒有重新編譯。
- Overleaf 用的 zip：`C:\Users\yotsu\AppData\Local\Temp\claude\s\874657825677\scratchpad\paper-overleaf.zip`（不進 git），12 個檔，SHA-256 `d0981d85258d9281bee3f522d2d2b529e55fb111ebb90b21f971252fb13b9c2a`。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 三人合併為一個 `\IEEEauthorblockN` 與一個 `\IEEEauthorblockA`；系所與校名用斜體，地點用正體 | 三人同單位；字體沿用原作者欄與 IEEEtran 範本的寫法 |
| D-2 | `sections/02_related_work.tex` 第 2 行的 `% TODO (optional)` 註解不動 | 不在可改的檔案內；只是註解，不會出現在 PDF |

## 5. Verification

靜態檢查以 zip 內的檔案執行，zip 內容與工作目錄逐位元相同：

- 大括號與環境配對、`$` 配對：通過（10 個 `.tex`）。
- `\input` 9 個與 `\includegraphics` 1 個的檔案都存在；`\cite` 的 16 個 key 都在 bib（20 筆，4 筆沒有被引用）；`\ref` 的 11 個都有 `\label`，沒有重複的 label。
- 10 個 `.tex` 沒有非 ASCII 字元、沒有 BOM、沒有 `\todo`。`references.bib` 有非 ASCII 字元，只在第 7、8、187 行的 `%` 註解；該檔自 `9d9baa8` 起沒有改過，2026-12-06 的編譯用的就是它。
- `main.tex` 在 zip 最上層，路徑都用 `/`，`testzip()` 通過。
- **LaTeX 編譯：NOT RUN**（本機沒有 pdflatex、tectonic、latexmk、xelatex、lualatex；沒有安裝）。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。

## 6. Concerns：正文與 DESIGN.md 的核對（唯讀，正文沒有改）

E1 Lite、E2 的數字（摘要、Table III、Table IV、內文）與 `DESIGN.md` §11 相符；模型 `claude-sonnet-5-5` 與設定相符；沒有單一作者或 one-person 的說法（`n=1` 指騎士，是實驗事實）；沒有提到現場報告。下列由 acceptor 決定是否修改：

| # | 位置 | 發現 |
| --- | --- | --- |
| F-1 | `05_results.tex` 第 61 行 | 「the product planned five trips」只計 W-LIVE-4。§11 另有較早基線上的 W-LIVE-2、W-LIVE-3 各四次，說明都沒有引用知識庫；論文沒有揭露，引用的情形因此看起來比全部紀錄好 |
| F-2 | `05_results.tex` 第 61 行 | 「All five plans were CONDITIONAL because rule~4 was UNKNOWN」不完整。五次中四次的規則 1 也是 UNKNOWN，其中兩次規則 3 也是；那些日期是刻意選在資料涵蓋之外的，論文沒有說明 |
| F-3 | `05_results.tex` 第 61 行、`06_conclusion.tex` 第 5 行 | 結果段說內部欄位名稱「we list as a limitation」，但 Limitations 段沒有列，只出現在 Future work |
| F-4 | `03_system.tex` 第 16 行、`06_conclusion.tex` 第 5 行 | 「the deployed entry point」指正式入口。2026-12-18 起公開部署的是示範入口（demo site），容易誤解；論文也沒有提到 demo site |
| F-5 | `03_system.tex` 第 100 行 | 17,538 是 `85a5c5a` 的數字，寫成「current interface baseline」；加上預填參數後的最新數字是 17,558（`3614645`）。17,382 仍正確 |
| F-6 | `05_results.tex` 第 9 行 | 寫了配速行程 14/16 在保守估計之內，沒有寫保留行程 1/3（§11 有）。不是錯誤，是較不利的數字沒有列出 |

其他：陳浩忻的英文拼法待本人確認；作者欄由 4 行的佔位文字改為實際內容，頁數與最後一頁的平衡要以重新編譯的結果為準。

## 7. Remaining work

- acceptor：在 Overleaf 重新編譯並匯出 PDF；確認拼法；決定 F-1～F-6；push 與 PR（RB-1）。

## 8. 存取

沒有讀取、列出或搜尋 `data/`、`../live2-data/`、`.env` 或 `docs/final/image.png`；沒有連外、上傳、支出或 push。
