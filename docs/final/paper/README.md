# 會議論文初稿（IEEE conference 格式）

期末交付「conference style draft」的英文原始檔。格式是 IEEEtran `[conference]`，目標會議暫定 ICEIB 2027（4–8 頁），沿用 `aiot-classwork-DIC-4` 的 `ICEIB2027-IEEE/` 設定。內容依 DESIGN.md（程式基線 `058b19e`）描述已實作的系統與已執行的實驗，不沿用 Scope Reduction 之前的設計。

## 編譯

編譯好的 PDF：[`moto-touring-copilot-paper.pdf`](moto-touring-copilot-paper.pdf)。2026-12-18 在 Overleaf 以 pdfLaTeX 編譯，共 6 頁，0 個錯誤、0 個警告，對應 commit `d403a5e` 的原始檔（W-PAPER-AUTHORS）。

之後若修改 `.tex`、`references.bib` 或圖，要重新編譯並更新 PDF。本機沒有 LaTeX，在 Overleaf 編譯，步驟：

1. 把本資料夾（`main.tex`、`sections/`、`figures/`、`references.bib`）壓成 zip，`main.tex` 要在 zip 的最上層。
2. Overleaf → New Project → Upload Project，選這個 zip。
3. Compiler 選 **pdfLaTeX**（左下角齒輪 → Compiler）。
4. `.tex` 檔裡不能有中文字，pdfLaTeX 會報錯。

## 檔案

| 檔案 | 內容 |
| --- | --- |
| `moto-touring-copilot-paper.pdf` | 編譯好的 PDF（6 頁） |
| `main.tex` | 文件類別、套件、標題、作者 |
| `sections/00_abstract.tex` | 摘要與 Index Terms |
| `sections/01_introduction.tex`、`01b_contributions.tex` | 緒論（背景數字取自 DIC-4 稿已查證的來源）、研究問題與貢獻 |
| `sections/02_related_work.tex`、`table_comparison.tex` | 相關研究與比較表（Table I） |
| `sections/03_system.tex` | 架構（Fig. 1）、Planner 與工具、資料與隱私、配速與 ETA 公式、驗證規則（Table II）、知識庫、Algorithm 1、實作 |
| `sections/04_experiments.tex` | E1 Lite 與 E2 的設計 |
| `sections/05_results.tex` | E1 Lite（Table III）、E2（Table IV）與產品實際執行的紀錄 |
| `sections/06_conclusion.tex` | 限制與結論 |
| `references.bib` | 參考文獻。書目內容來自 DIC-4 稿，沒有新增未查證的條目；2026-12-18 修正日期重複、標題專有名詞的大小寫與註解 |
| `figures/make_architecture.py` | 產生 Fig. 1（`architecture.pdf`、預覽 `architecture.png`）。要改圖就改這個檔，再執行 `py -3 docs/final/paper/figures/make_architecture.py` |

## 投稿前要處理的事

- 陳浩忻的英文姓名 Hao-Hsin Chen 是依威妥瑪式拼音填的，待本人確認（以護照或本人慣用的拼法為準）；若要更改，改 `main.tex` 後重新編譯。
- 確認目標會議的頁數、摘要字數與匿名審查規定；換會議時只需改格式，不需改內容。
- 相關研究只用了已查證的文獻；若要補 Proposal 的 Related Work 來源，請逐筆查證後再加入 `references.bib`。
- 論文的數字都取自 DESIGN.md §11 的彙總表。重新執行實驗或修改 DESIGN.md 後，要同步修改本稿。
