# Worklog — W-FINAL-PAPER：起草會議論文初稿（conference style draft）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-FINAL-PAPER |
| Lane | Lightweight（Bindings 第 4 節「實作、修正或文件，契約清楚，且能在一個 execution unit 內完成」） |
| 高風險類別 | 無；依 Bindings 第 5 節 Lightweight audit 預設，不要求 independent audit |
| 狀態 | **完成且依 policy 未要求 independent audit**（編譯 NOT VERIFIED，見第 5、6 節） |
| 起點（基線） | branch `final-handover-deliverables`，W-FINAL-PPT 的 commit `d81790e` |
| 日期 | 2026-12-06（`+08:00`） |

## 1. Contract reference

- **acceptor 的直接指示（Outcome Contract）**：2026-12-06，主 session 在 W-FINAL-PPT 結束時問「下一個要做哪一項期末交付？」，acceptor 選「會議論文初稿」。
- **上位依據**：`docs/requirement/announcement-20261205-final-submission.txt` 的「2. conference style draft (把報告轉換成專業論文格式)」；公告列出的會議為 ICEIB 2027、IEEE ICCE-TW 2027 與 2027 International Conference on Intelligent Engineering, Quantum Computing & Innovation Management。
- **範圍**：英文論文初稿的原始檔（IEEEtran `conference` 格式，給 Overleaf 以 pdfLaTeX 編譯）。投稿、Overleaf 帳號操作與繳交是 acceptor 的工作（RB-2、RB-3）。

## 2. Executing role and binding reference

- 角色：`executor`，主 session 依 Bindings 第 3.5 節擔任 Lightweight direct-execution Executor（進入條件同 `20261205-req-announcement.md` 第 2 節）。
- Bounded assignments（Bindings 第 3.4 節；唯讀；輸出經本 Executor 核對才採用）：`gov-investigator` ×1，自 DESIGN.md 擷取論文各節的素材並附行號（只讀 DESIGN.md）。subagent transcript 的 model／effort 為 `claude-sonnet-5-5`／`high`（34 筆，無其他值）；工具只有 Read 與 Grep；tool input 中出現 `data/` 或 `.env` 的次數為 0。本 Executor 抽查第 743–773 行（配速表、ETA 公式、餘裕係數、「不是 P90」）與第 1021–1052 行（Algorithm 1），以及第 344、1000、1001、1043 行的數值，都與擷取內容相符。

## 3. Work performed

- 新增 `docs/final/paper/`：
  - `main.tex`、`sections/*.tex`（摘要、緒論、貢獻、相關研究與比較表、系統設計、實驗、結果、限制與結論）。
  - `references.bib`：原樣複製自 DIC-4 稿（只改檔首註解），沒有新增條目。
  - `figures/make_architecture.py` 與其輸出 `architecture.pdf`、`architecture.png`（Fig. 1，依已實作的系統重畫：單一 Planner LLM、Host program、Validator；沒有多 Agent）。
  - `README.md`：Overleaf 編譯方式與投稿前的待辦。
- 緒論的背景數字（2,858 人、60.9%、279,703 輛、TravelPlanner 0.6%、RETAIL 1.0%、LLM-Modulo 4.4%→20.6%、SMT 93.9%）沿用 DIC-4 稿已查證的段落與引用，沒有新增數字。
- Algorithm 1 以「已實作」的形式呈現：第 08 行寫成主程式以固定順序取得資料，內文說明原設計由 Planner 規劃工具呼叫、依 D-61 提前放掉；行號與 DESIGN.md 一致（01–26）。
- 用語限定：`ETA_safe` 不是百分位數、沒有覆蓋率保證；≥70% 是 high-rain-probability reminder，不是 CWA 的官方警報；B0 不是導航服務，不宣稱比任何導航服務準；E1 Lite 的數字是開發數字、保留行程受污染只作描述；E2 判讀不支持 H2，並列出 VP-D1 偏差、A2–A3 差距不只來自 Validator、沒有真實行程題與知識庫；W-LIVE-4 寫明不是實驗結果，也不是產品的驗證；Snapshot 不是 live；隱私段只寫「原始 GPX 不進版控、不送第三方；語言模型只收到不含座標的內容」，不宣稱檔案只留在使用者的電腦上。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 目標會議與格式採 ICEIB 2027、IEEEtran `[conference]`、pdfLaTeX，沿用 acceptor 在 `aiot-classwork-DIC-4` 的 `ICEIB2027-IEEE/` 設定（4–8 頁）；依 D-19 取建議選項，不另問 | 公告的三個會議都接受 IEEE 雙欄格式；DIC-4 已是 acceptor 先前選定的起點 |
| D-2 | 內容以 DESIGN.md（基線 `058b19e` 之後的現況段落）為準，不沿用 DIC-4 稿中 Scope Reduction 之前的設計（多 Agent、LightGBM、P90、Google Maps、279 趟、E3／E4） | CLAUDE.md：Scope Reduction 是已接受的決定 |
| D-3 | 結果的數字只取 DESIGN.md §11 已公開的彙總值，由本 Executor 自讀，不另外計算 | 實驗誠信規則 |
| D-4 | 參考文獻只沿用 DIC-4 `references.bib` 中已查證的條目，不新增未查證的文獻 | 不虛構引用 |

| D-5 | 只交 LaTeX 原始檔，不在本機編譯；不下載 TeX 發行版 | 本機沒有 pdflatex／tectonic；下載軟體需要授權；DIC-4 的流程也是在 Overleaf 編譯 |
| D-6 | 相關研究只用已查證的文獻，Proposal 的 Related Work 來源（[1]–[19]）沒有加入 | 不新增未查證的引用；README 列為投稿前的選項 |

## 5. Verification

- 數字：摘要、Table III、Table IV 與結果段的數字由本 Executor 對照 DESIGN.md §11（第 1586–1597、1658–1662、1690、1696–1709 行）逐一核對；系統段的數值（15 分鐘、2 次重新規劃、3／180 秒、0.05／0.20、70%／20%、10 筆、8 條公路、17,382）對照 investigator 擷取的行號並抽查。
- 結構：靜態檢查腳本（scratchpad 的 `texcheck.py`）掃描 10 個 `.tex` 檔：沒有非 ASCII 字元、大括號與 `\begin`／`\end` 配對正確、`\ref` 都有對應的 `\label`、`\cite` 的 16 個鍵都在 `references.bib`、`\input` 的檔案都存在。唯一的警告是 `05_results.tex` 的 `$` 個數為奇數，來自跳脫的 `US\$2.11`，不是錯誤。約 3,900 個英文字。
- Fig. 1：以 matplotlib 產生 PDF 與 PNG，本 Executor 看過 PNG，沒有重疊或截斷。
- **編譯：NOT VERIFIED**（本機沒有 LaTeX）。
- 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（見回報）；論文不含座標、住家位置或逐趟數值。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 稿子沒有編譯過；在 Overleaf 第一次編譯時可能有排版或套件問題（例如 Algorithm 1 的長行、表格寬度）。頁數也要編譯後才知道（預估 5–6 頁） | acceptor（編譯後回報，由 Executor 修正） |
| C-2 | 作者、單位與目標會議的最後選擇由 acceptor 決定；目前以 ICEIB 2027 的格式撰寫 | acceptor |
| C-3 | 相關研究篇幅較短，只引用已查證的 9 篇；會議若要求更完整的文獻回顧，需要另外查證 Proposal 的來源 | acceptor |
| C-4 | 投稿與繳交（RB-2）、Overleaf 帳號操作（RB-3）由 acceptor 進行 | acceptor |

## 7. Remaining work

- 無（本項）。Overleaf 編譯後若有錯誤，以 targeted correction 修正。

## 8. 存取

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行 `experiments/` 下的腳本；沒有網路、API 或 LLM 請求，沒有支出；沒有 push。另讀取 acceptor 指定的本機 repo `aiot-classwork-DIC-4` 的 `ICEIB2027-IEEE/`（`main.tex`、`README.md`、`references.bib`、`sections/00_abstract.tex`、`01_introduction.tex`、`02_related_work.tex`、`04_experiments.tex`、`tables/comparison.tex`、`figures/make_architecture.py`）。

**Status**：完成且依 policy 未要求 independent audit。
