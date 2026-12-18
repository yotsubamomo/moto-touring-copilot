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

## D-124 修訂（2026-12-18）

**契約**：D-124（decision 檔最後一列）與派工者的修訂指示：第 6 節的 F-1～F-6 全部更正。起點 `fbf9e35`。第 3 節的 zip SHA-256 與第 6 節的「正文沒有改」是修訂前的狀態。

行號是修訂後的檔案；`DESIGN.md` 的行號是 `fbf9e35` 的版本。

| # | 位置 | 修改 | 出處 |
| --- | --- | --- | --- |
| F-1 | `05_results.tex` 第 61、63 行 | 「five trips」改為 13 次有紀錄的規劃：較早的後端 8 次（W-LIVE-2、W-LIVE-3 各 4 次）都沒有引用的紀錄；最後 5 次（W-LIVE-4）中，直接呼叫後端的 3 次都有引用，Streamlit 頁面的 2 次中 1 次有。兩個版本之間提示的知識庫規則有增加，不作因果陳述。保留「不是 E1 Lite 或 E2 的結果，也不是產品的驗證」 | `DESIGN.md` 第 1786～1830、1935 行（§11、§12）；第 1023 行（DD-KB-7 v1.1） |
| F-2 | `05_results.tex` 第 61 行 | 13 次都是 CONDITIONAL、規則 4 都是 UNKNOWN。前 8 次：規則 1 另有 4 次、規則 3 另有 3 次 UNKNOWN（都在 W-LIVE-3；S-D 的規則結果與 S-C1 相同）。後 5 次：規則 1 有 4 次（S-E1、S-E2、S-E3、S-F2）、規則 3 有 2 次（S-E1、S-E3）。補上這些日期是刻意選在資料涵蓋之外 | `DESIGN.md` 第 1792、1803、1806、1817、1820、1822、1823 行；worklog `20261204-live2.md`、`20261205-live3.md`、`20261205-live4.md` 的結果表 |
| F-3 | `06_conclusion.tex` 第 5 行 | Limitations 補一句：說明文字可能出現 `eta_safe` 等內部欄位名稱，也不一定引用知識庫。結果段的「Some explanations」改為有紀錄的次數（後 5 次中 4 次） | `DESIGN.md` 第 1825、1934、1935 行 |
| F-4 | `03_system.tex` 第 17、101 行；`06_conclusion.tex` 第 5 行 | 「deployed entry point」改為「product entry point」，並寫明沒有公開部署；示範入口稱「demonstration entry point」，附 demo site 網址，寫明是模擬、合成資料、腳本化的 Planner、不呼叫模型 | `DESIGN.md` 第 5、737、1473 行；`docs/demo-site.md` |
| F-5 | `03_system.tex` 第 101 行 | 17,538（current）改為 commit `3614645`（2026-12-16）的 17,558，不是全新 checkout；17,382 標明程式與 `058b19e` 相同 | `DESIGN.md` 第 6、1441 行；worklog `20261216-default-fields.md` 第 104 行 |
| F-6 | `05_results.tex` 第 9 行 | 補上保留行程 3 趟中 1 趟在保守估計之內；寫明只作描述、不判定 H1 | `DESIGN.md` 第 1686 行；`experiments/e1_lite/results/final/e1-results.md` 第 208 行 |

另改：`03_system.tex`、`05_results.tex` 檔首的來源註解；README「編譯」與待辦，加上正文更正與 demo site 網址要看有沒有超出欄寬。`main.tex` 沒有改。

**驗證**

- 數字比對（修改前後的 `.tex`）：只移除 17,538 與 `05_results.tex` 註解中的兩個 DESIGN.md 行號；新增的都屬上表與來源註解。摘要、Table III、Table IV 與 H1／H2 的判讀沒有改。
- 全文沒有「deployed entry point」；`ETA_safe` 仍寫明不是百分位數；沒有新增與導航服務的比較。
- 第 5 節的靜態檢查以新的 zip 重做，結果相同：10 個 `.tex` 全部通過，唯一的例外仍是 `references.bib` 的中文註解。
- zip 重新產生於同一路徑，12 個檔，SHA-256 `a9f1d11e4680dde1c468932ec8f52600aa7553ce93d629b2b29ce5cf1011dc97`。
- **LaTeX 編譯與頁數：NOT RUN**。三個修改的檔合計增加約 200 個字（2026-12-06 的版本是 6 頁）；是否仍在 8 頁之內要以 Overleaf 編譯的結果為準。

**發現，沒有改**（不在可改的檔案內）：`DESIGN.md` 第 1324、1336 行仍寫論文的作者欄待定（TODO），也只提到 2026-12-13 的正文修改。

存取同第 8 節。Binding（同一 instance 續派，累計，commit 前）：agentId `agent-a93b9213741b22b16`，38 則都是 (`claude-opus-5-5`, `high`)。完成且依 policy 未要求 independent audit。

## 派工者紀錄（主 session）

- Binding：派工者從 transcript 讀出 gov-executor `{('claude-opus-5-5', 'high'): 43}`，與 Bindings 一致。
- Executor commits `b522c93`、`af3cee7`、`ab14ee8`：path-limited；未 push。
- 派工者對照 `DESIGN.md` §11 的 W-LIVE-2～4 與 E1 Lite 的保守估計計數：13 次規劃；前八次規則 1 UNKNOWN 4 次、規則 3 UNKNOWN 3 次；後五次 4 次與 2 次；四次說明出現內部欄位名稱；保留行程 1/3。與論文文字一致。
- Overleaf zip 的 12 個檔與 HEAD 相同。編譯與頁數：NOT RUN，待 Overleaf。

## D-125 排版修訂（2026-12-18）

**契約**：D-125（decision 檔最後一列）與派工者的三項指示。起點 `7e0d2d8`。

| 檔案 | 修改 |
| --- | --- |
| `main.tex` | 移除 `\IEEEtriggeratref{5}` 與其註解，沒有加新的 trigger |
| `references.bib` | 7 筆 `month` 與 `note` 日期重複的條目（`udn2026drop`、`tvbs2026`、`cna2025jul`、`cna2025sep`、`google2018scooter`、`henges2025apps`、`hu2026udn`）：日併入 `month`（例如 `mar # "~12,"`），note 只留 `(in Chinese)`；`henges2025apps` 沒有其他 note，所以刪除該欄。標題的專有名詞加大括號：Meishankou、Xiangyang、Chulai，以及同樣會變小寫的 Southern Cross-Island Highway、Highway Bureau，另有 Taitung、Taiwan's。三行中文註解改為 ASCII（網址參數用 percent-encoding，姓名用 Unicode 碼位），檔首註解寫明修改 |
| `sections/06_conclusion.tex` | 「The software has only been run on Windows with Python 3.11.」改為產品入口與測試只在 Windows、Python 3.11 執行過，公開的示範入口另外在 Streamlit Community Cloud 執行；沒有寫雲端的作業系統。出處：`DESIGN.md` 第 1915 行、`docs/demo-site.md`、D-119 |

沒有改「year 加上 Accessed／Data updated 日期」的條目（例如 `cwa2026opendata`）：那是存取或更新日期，不是同一個日期重複。

**驗證**：第 5 節的靜態檢查以新的 zip 重做，沒有任何錯誤，`references.bib` 也已是全 ASCII；20 筆條目的大括號與引號配對。zip 在同一路徑重新產生，12 個檔，SHA-256 `51276bd1e5af4837b4cec1c3b792133d7501370d294ab12956ed5f9ffb7c9224`。**編譯 NOT RUN**：本機沒有 IEEEtran.bst，`month` 內含日與逗號的寫法依「月、空格、年」的輸出推定印成「Mar. 12, 2026」，要在重新編譯後核對。

**發現，沒有改**（不在可改的檔案內）：`paper/README.md` 仍提到 `\IEEEtriggeratref{5}`，並寫 `references.bib` 是「原樣複製」，兩處都已過時。

完成且依 policy 未要求 independent audit。

## D-125 收尾：文件指向編譯好的論文（2026-12-18）

**編譯結果（出自派工者，不是本 Executor 執行）**：主 session 在 Overleaf 以 pdfLaTeX 編譯 commit `d403a5e` 的 zip：6 頁、0 errors、0 warnings，日期只出現一次，兩欄正常。PDF 由派工者在 `7db9ae1` commit 為 `docs/final/paper/moto-touring-copilot-paper.pdf`。

**本 Executor 的核對**：以 pypdf 讀取該 PDF：6 頁；作者欄與 `main.tex` 相同；參考文獻的日期印成「Mar. 12, 2026」的格式，各出現一次，Meishankou、Xiangyang、Chulai 的大小寫正確。`d403a5e` 之後 `docs/final/paper/` 的原始檔沒有改變。

| 檔案 | 修改 |
| --- | --- |
| `docs/final/paper/README.md` | 編譯結果改為本次，加上 PDF 連結與「改了就要重新編譯並更新 PDF」；移除 `\IEEEtriggeratref{5}` 的說明與已完成的待辦；`references.bib` 的來源說明改為準確的說法 |
| `DESIGN.md` §9.5（第 1324、1336 行） | 作者欄已填、PDF 已編譯（6 頁）；待確認的只留英文拼法 |
| `README.md` 交付物表格 | 論文一列連到 PDF 與原始檔 |

**發現，沒有改**：`docs/final/dic3/project-analysis.md` 第 26 行「Overleaf 編譯 6 頁」仍正確；但第 29、80 行仍把論文的作者欄與重新編譯列為未完成，已過時。依指示不重建 DIC3，所以沒有改，由派工者決定。

完成且依 policy 未要求 independent audit。

## 派工者紀錄：D-125（主 session）

- Executor commits `d403a5e`、`e7678d0`；PDF 由派工者 commit 為 `7db9ae1`（SHA-256 `65dee8bf…cd12d6`）。Binding 累計都是 `claude-opus-5-5`／`high`。
- 派工者在 acceptor 已登入的 Overleaf 編譯兩次：D-124 版 7 頁、`d403a5e` 版 6 頁，都是 0 errors、0 warnings；以 Read 看過 `d403a5e` 版的第 1、2、6 頁與前一版的第 3～5 頁，沒有溢出或空白欄。
