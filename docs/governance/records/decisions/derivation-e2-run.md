# Derivation record — W-E2-PILOT 與 W-E2-RUN（E2 的 Pilot 與正式執行）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-e2-run`（v1，2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 301；HEAD `0c56d80`）；acceptor「回復了，繼續執行」 |
| 依據 | SPEC-E2 §8.3 的 W-E2-PILOT、W-E2-RUN（acceptor；RB-4）、GR-1、AP2-8、RN-1～RN-8、EM-1～EM-10、CL-E2-12、CL-E2-15 (2)、CL-E2-18；第一階段紀錄 R-S1、R-S6；E2 凍結清單 `experiments/e2/freeze/E2FM-20261129-01.json`（`73a6bfc`；audits `5a03084`、`ef6e107`、`7bf4460`）；D-1（整體 US$30）、D-2、D-25（研究用配速表：W-E2-BANK、W-E2-FREEZE、正式 E2）；W-PLN-LIVE-1 的執行紀錄 `20261128-pln-live-run.md`（28 次呼叫、輸入 76,338、輸出 5,268 token、估計 US$0.205356）；`src/moto_copilot/planner/llm/budget.py`（`claude-sonnet-5-5` 的價格 US$2.00／US$10.00 每百萬 token；每次呼叫先保留最壞情況） |
| Lane | 兩個都是 **Lightweight**（執行已審查、已凍結的程式；不修改任何程式），各自需要 independent audit（H-1 憑證與支出、H-3 實驗的誠信、H-2 送出的內容）；留存在 repo 外，所以 audit 用 Claude 的 Reviewer path（`decision-20261128-e2-bank-s1-qda.md` 第 4 節的讀取規則） |
| **結論** | 兩項都需要 acceptor 的支出授權（RB-4，D-19 不適用）；Pilot 另需研究用配速表的讀取授權（D-25 沒有包含 Pilot，RB-7）。問題 Q-RUN-1、Q-RUN-2 見第 4 節。不改變 accepted 語義；沒有 escalation |

## 1. 費用的估計（估計，不是帳單）

W-PLN-LIVE-1 的實際紀錄：每次呼叫平均約 2,730 個輸入、190 個輸出 token，約 US$0.0073。E2 的呼叫比它大（A2 的工具定義與逐輪累積的工具輸出），所以以此為下限推估：

| 組 | 每題的呼叫 | 每題的估計（預期） | 每題的上界（保守） |
| --- | --- | --- | --- |
| A1 | 1 | 約 US$0.015 | 約 US$0.06 |
| A2 | 最多 10（GR-1） | 約 US$0.15 | 約 US$0.90（10 次、每次累積到約 25,000 個輸入、輸出接近 4,096） |
| A3 | 產品的 2～4 個 LLM 步驟（W-PLN-LIVE-1 平均每案 1.65 次） | 約 US$0.02 | 約 US$0.15 |
| **每題合計** | | **約 US$0.19** | **約 US$1.1** |

- **Pilot**（3 題 × 3 組 × 1 次）：預期約 US$0.6，上界約 US$3.3。
- **正式 E2**（15 題 × 3 組 × 1 次，GR-1 的重複次數 1）：預期約 US$2.9，上界約 US$16.5。
- 帳本在每次呼叫之前保留該次的最壞情況（CL-PLN-19），所以實際能用的額度要比預期高；Pilot 的實測值用來修正正式執行的估計（第 3 節）。

## 2. W-E2-PILOT

| 項目 | 內容 |
| --- | --- |
| 目的 | smoke test 與成本的實測（CL-E2-15 (2)）；**不是 E2 的結果**，輸出標明「PILOT — not an E2 result」，不產生 H2（CL-E2-12 (7)） |
| 前提 | Q-RUN-1 的授權 |
| 步驟 | (1) 把凍結的 bundles 與路線目錄複製到一個資料目錄 `../e2-freeze-data/run-data/pilot/`（逐檔核對 SHA-256 等於 W-E2-DATA-RUN 的紀錄；不進 git）。(2) 以不變的 `freeze_e2.py`、`--purpose pilot`、`--data-origin real`、`E2-PILOT-v1.json` 同時作為 bank 與 key（CL-E2-12），寫出 Pilot 的凍結清單到 **`experiments/e2/pilot/`**（不得在 `experiments/e2/freeze/`，CL-E2-12 (6)），本機 commit（SA-1）。(3) `run_e2.py verify`。(4) `run_e2.py run --set pilot`，`--research-dir` 只指向 D-25 的兩個檔所在的目錄並先核對雜湊；`--cap-usd` ＝ min（子額度 × 80%，子額度 − run record 中 Pilot 已累計的支出）；`--authorization-ref` 是記錄 Q-RUN-1 回答的檔；`--out-dir` 是新建的空目錄 `../e2-run-output/pilot/`（repo 外）。(5) `oracle`、`report`（標明 PILOT）。(6) worklog 記錄：每題每組的呼叫數、token 與估計支出，A2 的 `turn_limit` 數，任何停止的原因，帳本的總額；累計支出由 Orchestrator 加進 run record |
| **正式執行之前 Pilot 必須顯示** | (a) 9 次（3 題 × 3 組）都完成，沒有基礎設施的停止（`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`）；(b) RN-5 沒有 `catalog_version` 不符；(c) 每個答案都依 EA-2 歸類（`plan`、`refusal`、`no_answer`），Oracle 能評分；(d) 送出的內容都通過隱私的檢查，留存沒有授權碼或環境變數的值；(e) **成本**：實測的每題平均 × 15 × 1.5 不超過正式執行的每次上限（第 3 節）；不成立時正式執行不進行，依實測值重新提出 Q-RUN-2 |
| 不得 | 依 Pilot 的結果修改提示、工具或設定（R-S1：12/5 之後不改；EM-10）。Pilot 若顯示程式或提示的缺陷，停止並 route 至 DA；任何修改都使正式的凍結清單作廢（EM-10），需要 acceptor 的決定 |
| 停止 | RN-6：任何停止都不自動重試；預算停止時只計三組都完成的題 |

## 3. W-E2-RUN

| 項目 | 內容 |
| --- | --- |
| 前提 | Pilot 的 (a)～(e) 成立；Q-RUN-2 的授權；正式的凍結清單 `E2FM-20261129-01`（`purpose formal`） |
| 組與重複 | A1、A2、A3 三組，每題依 `run_order` 先 A1 → A2 → A3 完成才進下一題（AP2-8）；重複 1 次（GR-1）；設定照凍結清單的 `settings`（`claude-sonnet-5-5`、effort `medium`、`max_tokens` 4096、A2 最多 10 次呼叫）；Snapshot Mode（RN-3、RN-4） |
| 步驟 | (1) 資料目錄 `../e2-freeze-data/run-data/formal/`（逐檔核對 SHA-256 等於凍結清單的 `data_bundles`、`route_catalogs`）。(2) `run_e2.py verify`（RN-2）。(3) `run_e2.py run --set formal`，`--research-dir` 同 Pilot（D-25 已涵蓋正式 E2），`--cap-usd` ＝ min（子額度 × 80%，子額度 − 已累計），`--authorization-ref` 是記錄 Q-RUN-2 回答的檔，`--out-dir` 是新建的空目錄 `../e2-run-output/formal/`。(4) `oracle`、`report`（AP2-\* 的三張表與 OR-6 的敏感度分析）。(5) 結果的彙總表（只有計數與比率，沒有請求或回應的內容）放到 `experiments/e2/results/`，本機 commit；留存（請求、回應、工具輸出）留在 repo 外 |
| 停止 | AP2-8（帳本達上限停止；只計三組都完成的題；完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準，P-10）；RN-6（基礎設施的失敗、RN-5、EA-3、`budget` 都停止，不自動重試，原因如實寫出）；停止之後的再執行只能由 acceptor 新的指示，而且不得修改提示、工具或設定（EM-10）；累計達子額度或整體 US$30 時不再執行（CL-E2-18） |
| 證據 | `run.json`、帳本的總額、留存目錄的雜湊清單、Oracle 的輸出、報告、worklog；report 依 `run.json` 的 `detail` 寫出停止的原因，`product_outcome`、`route_name_differs_answers`、`a3_not_in_gazetteer` 分開計數（#53、#58 的條件）；模擬題（Q11、Q12）分開列出（CL-S2-10 (6)）；揭露 RT-D1、CL-S2-6 的說法、`decision-20261129-e2d3-sim-dusk-qda.md` 第 2 節與 `decision-20261129-e2d4-qda.md` 第 3 節的限制 |
| 時點 | Pilot 通過與 Q-RUN-2 之後即可執行。CL-E2-15 (2) 的「12/10～12/12」是第二階段約在 12/9 時的最晚安排；第二階段已在 2026-11-29 完成，提早執行不改變任何條件 |

## 4. 給 acceptor 的問題（RB-4 的支出；D-19 不適用）

**問題 Q-RUN-1：E2 Pilot（3 題 × 3 組）的支出與讀取**

> E2 的 Pilot 用來確認三組都能跑完並實測成本，不是 E2 的結果。估計支出約 US$0.6（保守上界約 US$3.3；估計，不是帳單）。它也需要讀 E1 凍結的研究用配速表（`data/private/e1_freeze/frozen/research-01.json`、`derived-public-01.json`，先核對雜湊；D-25 沒有包含 Pilot）。要怎麼做？
> - (A) 授權 Pilot：子額度 US$3.00（在整體 US$30 之內；每次執行的程式上限 US$2.40），並授權 Pilot 讀上述兩個檔；Pilot 的凍結清單寫到 `experiments/e2/pilot/` 並在本機 commit (Recommended)
> - (B) 授權 Pilot，但子額度用另一個金額（請寫出）
> - (C) 不做 Pilot，直接進行正式 E2（沒有成本的實測，正式執行的估計只能用第 1 節的推估）

**問題 Q-RUN-2：正式 E2（15 題 × 3 組 × 1 次）的支出**

> 正式 E2 的估計支出約 US$2.9（保守上界約 US$16.5；估計，不是帳單）。Pilot 的實測值會在執行前再核對一次：實測的每題平均 × 15 × 1.5 超過每次上限時，不執行並重新問你。要授權多少？
> - (A) 子額度 US$15.00（在整體 US$30 之內；每次執行的程式上限 US$12.00）；Pilot 通過第 2 節的條件之後才執行 (Recommended)
> - (B) 另一個金額（請寫出）
> - (C) 現在不授權

兩題的累計支出都記在 run record；整體累計達 US$24 時提醒、US$30 時停止（D-1）。push 與 PR 的合併仍屬 RB-1。

## 5. 給 Executor 的要點（兩項共通）

- 只執行已凍結的程式；不修改 `src/`、`experiments/`、`tests/` 的任何檔（Pilot 的凍結清單與正式的結果彙總表除外，各在指定的位置）。
- API key 只經 D-14 的變數，由產品的 transport 在程式內讀取；不讀出、不印出、不寫入任何檔或留存；不讀 `.env` 的內容。
- 私有檔只讀 D-25 與 Q-RUN-1 的兩個路徑（先核對雜湊）；不列出、不搜尋 `data/`；有任何 cd 或路徑失敗就停止。
- `--cap-usd` 依 CL-E2-18 計算並寫在 worklog；不重試、不繞過 `budget` 的停止。
- 留存與資料目錄都在 repo 外，不得複製進 git worktree；回覆與 worklog 不含座標、請求或回應的內容。
- 用語：Pilot 不是 E2 的結果；`ETA_safe` 不是百分位數；≥70% 不是官方警特報；模擬題的結果不寫成對真實天氣的判斷。

## 6. 是否改變 accepted 語義；escalation

不改變：只依 SPEC-E2 已接受的程式、凍結清單與規則執行；支出與私有資料的讀取都交 acceptor。**Escalation：沒有。**

Decision: W-E2-PILOT 與 W-E2-RUN derived（Lightweight，各自 audit；不修改程式）；估計 Pilot 約 US$0.6（上界 3.3）、正式約 US$2.9（上界 16.5）；問題 Q-RUN-1（建議 Pilot 子額度 US$3.00 並授權讀研究用配速表）與 Q-RUN-2（建議正式子額度 US$15.00，Pilot 通過後才執行）都屬 acceptor（RB-4、RB-7）；沒有 escalation。

## 7. Clarification（2026-12-03）

由 Design Authority 依 W-E2-PILOT 的 BLOCKED（worklog `docs/governance/records/worklog/20261203-e2-pilot.md`，`5500c07`；沒有任何付費的呼叫，支出 US$0.00；Pilot 的凍結清單 `E2FM-20261203-01`，`25bde2c`；`verify` 通過）寫定。依據：`experiments/e2/run_e2.py` 與它的 transport 不載入金鑰，由 Anthropic SDK 讀行程環境中的 `ANTHROPIC_API_KEY`；W-PLN-LIVE-1（D-12）的已審查程式 `experiments/pln_live/live_check.py` 的 `load_api_key`：環境中沒有時，只從 repo 根目錄的 `.env` 讀 `ANTHROPIC_API_KEY` 這一個變數到該行程的環境，值不回傳、不印出、不寫入。

| ID | 內容 |
| --- | --- |
| CL-RUN-1 | **(1) 更正第 5 節**：「API key 只經 D-14 的變數」是錯的——D-14 是氣象署的授權碼（`CWA_API_KEY`），E2 不使用它。第 5 節第二點改讀為：「Anthropic 的金鑰是 `ANTHROPIC_API_KEY`（W-PLN-LIVE-1 所用、acceptor 填在未追蹤的 `.env` 中的同一個）；由 Q-RUN-KEY 的回答所定的方式只在執行 `run` 的行程中取得；不讀出、不印出、不寫入任何檔、留存或 worklog」。(2) **三個做法的判斷**：金鑰與它的取得方式屬 acceptor（RB-3），E2 的派工沒有授權任何一種，所以三個都需要 acceptor 的回答。其中「以已審查的 `load_api_key` 在同一個行程中載入」與 acceptor 在 D-12 授權 W-PLN-LIVE-1 的做法相同（程式只讀 `.env` 的這一個變數、值留在記憶體中），是本 DA 的建議；Executor 自己不讀 `.env`，讀取只發生在已審查的函式中。(3) **若採用它**：啟動程式放在 repo 外的 scratch 目錄，內容只有：匯入 `experiments/pln_live/live_check.py` 的 `load_api_key`、以 repo 根目錄呼叫它、確認回傳 `True`（不印出值）、在同一個行程中呼叫 `run_e2` 的 `main` 並傳入 `run` 的參數；不修改任何追蹤中的檔；worklog 記錄啟動程式的 SHA-256 與內容摘要（不含金鑰）；W-E2-PILOT 的 audit 核對它。W-E2-RUN 用同一個做法。(4) 其他步驟照第 2、3 節；`verify` 不需要重做，除非資料或清單有變 |

**問題 Q-RUN-KEY（acceptor 才能回答：憑證，RB-3；D-19 不適用）**

> E2 的 Pilot 與正式執行要用 Anthropic 的金鑰（`ANTHROPIC_API_KEY`），但 E2 的執行程式不會自己載入金鑰，目前執行的環境中也沒有設定它，所以 Pilot 在付費呼叫之前停住（支出 US$0）。要怎麼提供金鑰？
> - (A) 用 W-PLN-LIVE-1 已審查、你在 D-12 授權過的同一個方式：Agent 在 repo 外的一個小啟動程式中呼叫已審查的 `load_api_key`，它只從你填的 `.env` 讀 `ANTHROPIC_API_KEY` 這一個變數到該次執行的記憶體中，不讀出、不印出、不寫入；Pilot 與之後的正式 E2 都用這個方式 (Recommended)
> - (B) 你自己在執行 `run_e2.py` 的環境中設定 `ANTHROPIC_API_KEY`（例如在你開的終端機中執行，或設定使用者層級的環境變數），Agent 不碰金鑰
> - (C) 你自己執行 `run` 這個指令（Agent 準備好指令與資料、之後做 `oracle` 與 `report`）

Decision: CL-RUN-1——第 5 節的「D-14 的變數」更正為 `ANTHROPIC_API_KEY`；金鑰的取得方式需要 acceptor 的回答 Q-RUN-KEY（建議 (A)：沿用 D-12 授權的已審查 `load_api_key`，在 repo 外的啟動程式中載入到記憶體）；沒有 escalation。
