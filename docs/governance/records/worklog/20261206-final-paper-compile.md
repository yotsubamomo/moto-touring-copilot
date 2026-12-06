# Worklog — W-FINAL-PAPER-COMPILE：論文在 Overleaf 的編譯檢查與修正

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-PAPER-COMPILE |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無；依 Bindings 第 5 節 Lightweight audit 預設，不要求 independent audit |
| 狀態 | **完成且依 policy 未要求 independent audit** |
| 起點（基線） | branch `final-handover-deliverables`，`333edc8` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示（Outcome Contract）**：2026-12-06，acceptor 說「已登入，開始編譯」。範圍是：在 Overleaf 編譯 `docs/final/paper/`，回報錯誤、頁數與版面問題，在本機修正並在本機 commit，不 push。
- **上位依據**：`docs/requirement/announcement-20261205-final-submission.txt` 的「2. conference style draft」；交接文件 `docs/handoff/HANDOFF-2026-12-06.md` 的 P1、P2。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor（進入條件同 `20261205-req-announcement.md` 第 2 節）。
- Bounded assignments：無。另以 `claude-code-guide` 查詢瀏覽器擴充功能的連線排查方式，與論文內容無關。

## 3. Work performed

- 以 `git archive HEAD:docs/final/paper` 打包上傳用的 zip（13 個檔案），由 acceptor 在 Overleaf 建立新專案上傳。
- 新專案的 `main.tex` 第 1 行多了一個 `d`（上傳後誤觸，本機檔案沒有），在 Overleaf 上刪除後重新編譯。
- 讀取 Overleaf 的編譯紀錄並逐頁檢查 PDF 版面（見第 5 節）。
- 修正：最後一頁兩欄不平衡（左欄滿、右欄約 1/3）。在 `main.tex` 的 `\bibliographystyle` 前加上 `\IEEEtriggeratref{5}`，先在 Overleaf 上試過，再改本機檔案。
- `docs/final/paper/README.md` 的「編譯」一節改為已編譯的結果；交接文件的第 2 節第 2 項與 P1、P2 標為完成。
- 沒有修改論文的內文、數字、表格或圖，也沒有修改 `src/`、`app/`、`tests/`。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 平衡最後一頁用 `\IEEEtriggeratref{5}`，不加 `flushend` 套件 | IEEEtran 內建的做法，不新增套件；試過後兩欄高度相近 |
| D-2 | 圖 1 的字級（以實際尺寸 7.16 吋繪製，字級 6–7 pt）與 Table II 的窄欄不修改 | 可讀，且沒有 Overfull；修改圖會牽動產生腳本，收益小 |
| D-3 | 作者欄的 `\todo{}` 不填 | 作者與單位由 acceptor 決定（交接文件第 4.3 節） |

## 5. Verification

- Overleaf（pdfLaTeX、IEEEtran `[conference]`），修正前：`Output written on output.pdf (6 pages, 343133 bytes)`；Errors 0、Warnings 0、Info 0；原始紀錄中沒有 `Overfull`、`Underfull`、`LaTeX Warning` 或 `undefined`。
- 修正後重新編譯：`6 pages, 343095 bytes`；Errors 0、Warnings 0；最後一頁左欄是結論與參考文獻 [1]–[4]，右欄是 [5]–[16]，兩欄高度相近。
- 逐頁檢查：第 1 頁標題、作者（TODO）、摘要與緒論；第 2 頁 Table I；第 3 頁 Fig. 1（跨兩欄）與公式 (1)–(3)；第 4 頁 Table II 與 Algorithm 1；第 5 頁 Table III、IV；第 6 頁參考文獻 16 筆。沒有超出欄寬或頁邊的內容。
- 頁數 6 頁，在 README 記載的 ICEIB 2027 範圍（4–8 頁）內；該會議的正式規定 NOT VERIFIED（README「投稿前要處理的事」第 2 項）。
- 本機修改後的 `main.tex` 與 Overleaf 上試過的版本相同（插入的兩行一致）；本機沒有 LaTeX，本機檔案本身沒有再編譯。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（見回報）。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 作者、單位與目標會議未定（`\todo{}` 仍在 PDF 上） | acceptor |
| C-2 | Overleaf 上另有一個 Proposal 階段的舊論文專案（標題「…Personalized Quantile Pace Modeling…」，含 LightGBM、P90 等已移除的內容）。它不是期末稿，不能繳交；是否刪除由 acceptor 決定 | acceptor |

## 7. Remaining work

- 無（本項）。作者欄填入後，在 Overleaf 再編譯一次確認頁數。

## 8. 存取

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；上傳到 Overleaf 的只有 `docs/final/paper/` 已 commit 的檔案（論文與圖），不含私有資料；沒有執行 `experiments/` 下的腳本；沒有支出；沒有 push。

**Status**：完成且依 policy 未要求 independent audit。
