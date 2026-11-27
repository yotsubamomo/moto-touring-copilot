# Decision record — W-PLN-LIVE：Planner 的真實 API 執行（子額度、OBS-ALT-4、R-37-LIVE-1）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261128-w-pln-live`（v1） |
| 日期 | 2026-11-28 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 66 第 (3) 項與事件 91 之後的派工（HEAD `ce475e9`） |
| 依據 | `derivation-spec-pln.md` 第 5 節的 **W-PLN-LIVE** 列（以真實 API 執行 Planner 的三個步驟：開發與 Demo 的呼叫、提示的實際效果、AB-1 與 AB-9 的實際執行證據、Sonnet 5.5 對 LM-1 參數的實際回應）；acceptor 2026-11-27 的 **D-1**（整體 US$30）、**D-2**（程式上限是子額度的 80%；授權涵蓋多次執行，跨次累計由 session 記在 run record，超過即停）；Bindings m9 的 RB-4 列與第 6 節（並行度 2）；`decision-20261121-issue37-qda.md` 的 R-37-LIVE-1；`audit/issue-37-c1-alt.md` 第 5 節的 OBS-ALT-4、OBS-ALT-5；SPEC-PLN phase acceptance 的 Q-ACC-37-1（已由 D-2 回答）；CL-E2-15、CL-E2-16（12/5 第一階段凍結 `planner/llm/prompts.py` 與共用設定） |
| **結論** | 分兩段。**W-PLN-LIVE-1（現在可以進行，必須在 12/5 之前）**：以真實 API 對示範入口的 17 個合成案例執行 Planner 的三個步驟，取得提示的實際效果與費用；由兩個 Lightweight work items 完成——**W-PLN-LIVE-PREP**（工具與 OBS-ALT-4 的修正，independent audit 之後才能花錢）與 **W-PLN-LIVE-RUN**（執行）。子額度 **US$3.00**，程式上限每次是 min（US$2.40，US$3.00 減去 run record 中已累計的估計支出）。**W-PLN-LIVE-2（AB-1、AB-9 的實際執行）未 ready**：依賴 W-APP-CONF、G-SRC、W-VAL-R3、G-KB、W-PLN-RREQ，之後另行 derive 與分配子額度。需要 acceptor 確認一題（第 7 節）。沒有 escalation |

## 1. 自行核對的事實

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | 產品的 transport：`AnthropicTransport(authorization)` 沒有 `SpendAuthorization` 就不能建立；端點固定為 `https://api.anthropic.com`；只讀 `ANTHROPIC_BASE_URL`，不讀 `.env`、不讀金鑰（由 SDK 自行解析）；`model = claude-sonnet-5-5`、`max_tokens = 4096`、`effort = medium`；沒有重試、沒有 fallback | `src/moto_copilot/planner/llm/transport.py` 檔首；`budget.py` |
| F-2 | `client.messages.create` 拋出 `Exception` 時以最壞情況入帳（`settle_unknown`）；**拋出不是 `Exception` 的 `BaseException`（例如 `KeyboardInterrupt`）時不在 `except` 之內**，預留被 release、入帳 0，而該次呼叫可能已送出（OBS-ALT-4）。E2 的工具 transport 有同樣的寫法 | `transport.py` 第 205～222 行；`experiments/e2/transport.py` 第 190、221、230 行；`audit/issue-37-c1-alt.md` 第 173 行 |
| F-3 | 帳本以授權物件的 identity 界定；複製或序列化授權物件會得到另一份從 0 開始的帳本；帳本不跨行程保存（CL-PLN-20）。R-37-LIVE-1：一個行程只建立一份物件，不複製、不序列化；每次執行的估計支出記在 worklog 或 run record；跨次累計由該 work item 的紀錄負責 | `budget.py` 檔首；`decision-20261121-issue37-qda.md` 第 36、67 行；`audit/issue-37-c1-alt.md` 第 176 行 |
| F-4 | OBS-ALT-5：`usage` 的 token 數大到無法轉成浮點數時預留留在在途；真實 API 不可能回報這種數值 | `audit/issue-37-c1-alt.md` 第 174 行 |
| F-5 | 示範入口有 17 個合成案例（`app/mtc_demo/cases.py` 的 `CASES`）；`DemoBackend.new_context` 以 `LlmPlanner(DemoTransport(case.script))` 建立 `PlanContext`，其他輸入（合成的路線快照、Profile、詞彙表、工具輸入）由 `mtc_demo.fixtures` 建立 | `app/mtc_demo/backend.py` 檔首；`cases.py`；本 DA 以 `PYTHONPATH="src;app"` 匯入 `CASES` 計數 |
| F-6 | C3 的 smoke test 腳本自行從 repo 根目錄的 `.env` 載入 `ANTHROPIC_API_KEY`（只在環境沒有設定時，從不印出）；Executor 不讀 `.env` | `experiments/llm_smoke_test/smoke_test.py` 第 674～677 行；`worklog/20261120-c3-smoke.md` 第 30 行 |
| F-7 | 12/5 第一階段凍結 `src/moto_copilot/planner/llm/prompts.py`（位元相同）與共用設定的值；`transport.py`、`budget.py` 在 EF-6 之內，第一階段之後只能作錯誤修正（DA 的 decision record）或 D-9 項目 | CL-E2-15 (2)、CL-E2-16 (2) |

## 2. 範圍、lane 與執行者

- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 1 項的 `planner`；§2.3 的付費限制由 D-1、D-2 解除到 US$30 的整體額度）。不改變 accepted 語義；不新增 Must。
- **W-PLN-LIVE-1 的目的**：在 12/5 凍結產品提示之前，取得產品三個 LLM 步驟（UNDERSTAND、REPLAN、EXPLAIN）在真實 API 上的實際行為：LM-1 的參數是否被接受、回覆是否通過 schema 與 `steps.parse_reply`、`invalid_output`／`refusal`／`truncated` 的次數、Planner 說明是否通過規則 5、每次呼叫的估計費用。結果是**描述性的技術檢查**：不是 E2 的結果，不是 AB-1 或 AB-9 的實際執行（工具輸入是合成的、沒有知識庫），也不是產品的驗證。它可以作為 12/5 之前修改產品提示的依據；任何提示的修改是另一個 work item（DA 依結果決定），不屬本 work item。
- **Lane：Lightweight，兩個 work items**（與 W-PREP／W-FREEZE 同一模式，`decision-20261120-e1-freeze-preparation.md` §8）：工具必須在第一次花錢之前經 independent audit（H-1 的額度控制失效不可逆）；兩者之間只有一條線性依賴，不需要 Orchestrator 的 dependency 管理。
  - **W-PLN-LIVE-PREP**：Executor（`gov-executor`）。不花錢、不連網。worklog `docs/governance/records/worklog/20261128-pln-live-prep.md`。
  - **W-PLN-LIVE-RUN**：Executor，在 PREP 的 audit closure 與 acceptor 對第 7 節的確認之後。worklog `docs/governance/records/worklog/<執行日>-pln-live-run.md`。
- **W-PLN-LIVE-2**（AB-1 的端到端實際執行、AB-9 的知識庫整合、Demo 的真實呼叫）：**未 ready**，依賴 W-APP-CONF、G-SRC、W-VAL-R3、G-KB、W-PLN-RREQ；之後另行 derive，分配它自己的子額度。

## 3. W-PLN-LIVE-PREP

| 項目 | 內容 |
| --- | --- |
| 範圍 | (1) **OBS-ALT-4 的修正**：`src/moto_copilot/planner/llm/transport.py` 與 `experiments/e2/transport.py` 中，`client.messages.create` 拋出不是 `Exception` 的 `BaseException` 時，先以最壞情況入帳（與 `Exception` 相同的 `settle_unknown(worst)`，它可能已被計費），再原樣拋出；其他行為不變。(2) **執行工具** `experiments/pln_live/live_check.py`：對 `mtc_demo.cases.CASES` 的每一個案例，以 `mtc_demo.fixtures` 建立與示範入口相同的合成輸入，但 `PlanContext.planner` 是 `LlmPlanner(AnthropicTransport(authorization))`；依案例的表單執行 `planner.run.start_plan`，遇到追問時以案例預設的回覆（沒有時記錄為追問並結束該案例）執行一次 `continue_plan`；每個案例執行一次。(3) **授權物件**（R-37-LIVE-1、D-2）：只在命令列明確給 `--cap-usd <金額>` 與 `--authorization-ref <紀錄路徑>`（必須是 `docs/governance/records/` 下存在的檔）時，在 `main` 中建立**一份** `SpendAuthorization`，所有案例共用；不複製、不序列化、不經環境變數或設定檔建立。`--cap-usd` 大於 2.40 時拒絕（子額度 US$3.00 的 80%）。(4) **金鑰**：環境沒有 `ANTHROPIC_API_KEY` 時，只從 repo 根目錄 `.env` 讀這一個變數（與 C3 的腳本相同的做法），從不印出、不寫入任何檔；`.env` 的其他變數不讀。(5) **輸出**：一個 JSON 報告（只寫一次，到呼叫者給的、repo 內 `experiments/pln_live/results/` 下的新檔），內容是每個案例的結果種類（`Outcome` 的類別）、每一步的回覆狀態（成功或 `StepFailure` 的原因）、規則 5 的結果、帳本的 `usage()` 估計；不含金鑰、header、環境變數的值；標題標明「技術檢查，不是 E2 的結果，也不是產品的驗證」。標準輸出只有計數與估計費用 |
| AC | (1) 修正：以假的 client 使 `create` 拋出 `KeyboardInterrupt`，帳本的累計增加恰好一個最壞情況、在途歸零，例外原樣拋出；`Exception` 的既有行為與所有既有測試不變；兩個 transport 各有測試。(2) 沒有 `--cap-usd` 或 `--authorization-ref` 時不建立 transport，不送出任何請求；`--authorization-ref` 不存在或在 `docs/governance/records/` 之外時拒絕；`--cap-usd` > 2.40、不是有限正數時拒絕；設定任何環境變數都不會建立授權物件。(3) 整個執行只建立一個 `SpendAuthorization`（以計數證明），所有 transport 共用同一個帳本；總額達上限時後續呼叫是 `budget`，報告如實記錄。(4) 以腳本化的 client（不連網）跑完 17 個案例，報告的每一個欄位依案例正確；送出的每一個請求的參數等於 LM-1（`model`、`max_tokens`、`system`、`messages`、`output_config`），沒有 `tools`、`thinking`、取樣參數。(5) `.env` 的讀取只取 `ANTHROPIC_API_KEY`；金鑰的值不出現在報告、標準輸出、標準錯誤與例外訊息中（以一個假的金鑰字串掃描證明）。(6) 輸出位置不在 `experiments/pln_live/results/` 之下時拒絕；目標已存在時拒絕。(7) pytest 全數通過；FM-6 不觸及；`planner/llm/prompts.py` 不變 |
| 排除 | 任何真實的 API 呼叫；修改 `planner/llm/prompts.py`、`budget.py` 的常數或 `steps.py`；修改 `app/`（只匯入 `mtc_demo`）；OBS-ALT-5（真實 API 不可能，不修正，報告寫明限制） |
| 可以修改的檔 | `src/moto_copilot/planner/llm/transport.py`、`experiments/e2/transport.py`（只有第 (1) 項）、新增的 `experiments/pln_live/live_check.py`、新增的 `tests/test_pln_live.py`、`tests/test_llm_transport_baseexception.py`、worklog。**不得**修改 E2-7 的檔（`experiments/e2/runner.py`、`run_e2.py`、`tests/test_e2_*.py`、`tests/fixtures/e2/`、`worklog/issue-53.md`） |
| 高風險類別 | **H-1**（付費呼叫的額度控制、金鑰的讀取，判定 3.1 第 1、4 項）、**H-3**（技術檢查的陳述，判定 3.3 第 3 項）；**H-2** 不涉及（只有合成資料）。**Independent audit：必要**，closure 之前不得執行 RUN |
| 時點 | **12/5 之前**：第 (1) 項改變 EF-6 範圍內的檔，必須在 SPEC-E2 的第一階段紀錄之前完成；RUN 的結果若要用來修改產品提示，也必須在 12/5 之前 |

## 4. W-PLN-LIVE-RUN

| 步驟 | 內容 |
| --- | --- |
| R0 | 讀 run record 中 W-PLN-LIVE-1 已累計的估計支出 S（第一次為 0）；`--cap-usd` ＝ min（2.40，3.00 − S），小於 0.10 時不執行 |
| R1 | `PYTHONPATH="src;app" .venv/Scripts/python.exe experiments/pln_live/live_check.py --cap-usd <金額> --authorization-ref docs/governance/records/decisions/decision-20261128-w-pln-live.md --out experiments/pln_live/results/live-<YYYYMMDD>-<NN>.json`；一次，不重試 |
| R2 | 把報告的帳本估計加到 run record 的累計（D-2；「估計，不是帳單」）；累計達 US$3.00 或整體 US$30 時，W-PLN-LIVE-1 不再執行 |
| R3 | worklog 記錄指令、exit code、標準輸出、報告的 SHA-256；以本機 commit 加入報告與 worklog（合成內容；commit 前掃描沒有金鑰樣式 `sk-ant-`） |
| 網路 | 只有 `api.anthropic.com`（產品 transport 固定的端點） |
| 停止 | `not_configured`、`model_mismatch`、`api_error`、`budget` 等都如實記錄，不重試；金鑰被拒絕時停止，交 acceptor（RB-3）。發現提示需要修改時，route 至 DA（12/5 之前） |
| 高風險類別 | H-1、H-3；**independent audit：必要**（執行的紀錄、費用的記錄與陳述） |

## 5. 子額度（D-1、D-2）

| 項目 | 值 |
| --- | --- |
| W-PLN-LIVE-1 的子額度 | **US$3.00** |
| 每次執行的程式上限 | min（US$2.40，US$3.00 − 已累計），由 R0 計算 |
| 跨次累計 | Orchestrator 記在 run record（估計值；實際帳單由 acceptor 在 Console 確認） |
| 估計 | 17 個案例 × 最多 4 次呼叫；每次的最壞情況約 US$0.07（輸入的位元組加 256 個 token、輸出 4096 個 token，以 `PRICES` 計算），實際通常遠低於最壞情況；C3 的 18 次呼叫實際估計約 US$0.26 |
| 整體額度的規劃（只供參考，正式的子額度由各 work item 的 derivation 分配） | W-PLN-LIVE-1 US$3；W-E2-PILOT 約 US$4；W-E2-RUN 約 US$18；保留約 US$5（W-PLN-LIVE-2、Demo、必要的再執行）；合計 US$30 |

## 6. 依賴、檔案邊界與並行

- W-PLN-LIVE-PREP 沒有依賴；它的檔與 E2-7（#53）、W-E1-RUN、G-SRC 的 Tickets 都不重疊（第 3 節）。**它必須早於 SPEC-E2 的 SIA**（第 (1) 項改變 EF-6 範圍內的檔）。
- W-PLN-LIVE-RUN 依賴 PREP 的 audit closure 與第 7 節的確認；它只寫 `experiments/pln_live/results/` 與自己的 worklog。
- 依事件 66 第 (5) 項，W-PLN-LIVE 與 G-SRC 可以並行（檔案不重疊，見 `derivation-spec-src.md` 第 6 節）。W-PLN-KB 必須晚於 W-PLN-LIVE。

## 7. 給 acceptor 的問題（原文，供選項提問）

> W-PLN-LIVE-1：在 12/5 凍結 Planner 的提示之前，以真實 API 對示範入口的 17 個合成案例各執行一次 Planner 的三個 LLM 步驟，記錄回覆是否合格、規則 5 是否通過與估計費用。這是技術檢查，不是 E2 的結果。請確認：
> - 子額度 US$3.00（從整體 US$30 中分配）；每次執行的程式上限是 US$2.40 與「US$3.00 減去已累計」的較小者；跨次的累計記在 run record（估計值，不是帳單）
> - 使用 `.env` 中 C3 用過的 Anthropic 金鑰（程式只讀 `ANTHROPIC_API_KEY` 這一個變數，不印出）
> - 網路只連到 `api.anthropic.com`
> - 報告（只有合成內容與估計費用）放進 git：`experiments/pln_live/results/`
>
> - (A) 確認 (Recommended)
> - (B) 確認，但子額度改為我指定的金額
> - (C) 先不要執行

## 8. 其他 authority

| # | 事項 | Authority |
| --- | --- | --- |
| A-L1 | 第 7 節的問題 | acceptor（RB-4、RB-3） |
| A-L2 | PREP 與 RUN 各一次 independent audit | `primary_reviewer` |
| A-L3 | RUN 的結果指出產品提示需要修改時 | DA（12/5 之前的新 work item；之後只能是錯誤修正） |
| A-L4 | W-PLN-LIVE-2 的 derivation 與子額度 | DA（依賴完成之後） |

## 9. 是否改變 accepted 語義；escalation

不改變 accepted 語義：本 record 只依 D-1、D-2 分配子額度、依 R-37-LIVE-1 寫定授權物件的建立方式，並把 OBS-ALT-4 的入帳改為保守（與 `Exception` 相同）。沒有 escalation。

## 10. 執行紀錄

讀過：`derivation-spec-pln.md` 中 W-PLN-LIVE 的各行；`decision-20261121-issue37-qda.md` 第 36、67 行；`audit/issue-37-c1-alt.md` 第 116、173～176 行；SPEC-PLN SIA record 中 Q-ACC-37-1、R-37-LIVE-1、OBS-ALT 的各行；`planner/llm/transport.py` 檔首與第 205～222 行；`budget.py` 檔首與常數；`experiments/e2/transport.py` 的例外處理行；`app/mtc_demo/backend.py` 檔首；`experiments/llm_smoke_test/smoke_test.py` 第 674～677 行；Bindings m9 的 RB-4 列與第 6 節；run record 事件 66。執行：`git log`、`git ls-files tests`；以 `PYTHONPATH="src;app"` 匯入 `mtc_demo.cases.CASES` 計數（17）。沒有讀 `data/` 或 `.env`，沒有網路、API 或 LLM 呼叫，沒有執行 `experiments/` 的腳本。

Decision: W-PLN-LIVE — W-PLN-LIVE-1 以兩個 Lightweight work items（PREP：OBS-ALT-4 的保守入帳＋`live_check.py`，audit 之後；RUN：17 個合成案例各一次）在 12/5 之前進行；子額度 US$3.00、每次程式上限 min（US$2.40，剩餘），跨次累計記於 run record；一份授權物件、不複製不序列化（R-37-LIVE-1）；網路只到 `api.anthropic.com`；W-PLN-LIVE-2 未 ready；acceptor 確認一題；沒有 escalation。

## 11. Clarifications（2026-11-28）

由 Design Authority 依 W-PLN-LIVE-PREP 的 C-1、C-2（`docs/governance/records/worklog/20261128-pln-live-prep.md`，commit `a417145`；實作 `c0baf9d`）在 PREP 的 audit 之前寫定（治理 §5.3 第 2 類）。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-LIVE-1 | 第 3 節範圍 (2)「`PlanContext.planner` 是 `LlmPlanner(AnthropicTransport(authorization))`」 | **透傳的記錄器（C-1）在契約內**，條件是：它對每一步只把呼叫原樣轉交給同一個 `LlmPlanner`，回傳值與例外原樣交回，只記錄每一步是成功還是 `StepFailure` 與它的原因；不改寫請求或回覆、不重試、不另外呼叫、不建立或複製 `SpendAuthorization` 或 transport；它實作 `planner.run` 要求的同一組步驟介面。依據：第 (2) 項的目的是 A3 使用產品的 Planner 與 transport，記錄器不改變送出的內容與結果，而 `PlannerUnavailable` 不帶失敗的原因，沒有其他方法取得報告所需的逐步狀態。PREP 的 audit 核對：以腳本化的 client 證明有記錄器與沒有記錄器時，送出的請求與 `start_plan` 的結果相同 |
| CL-LIVE-2 | 第 3 節範圍 (2)「遇到追問時以案例預設的回覆（沒有時記錄為追問並結束該案例）」 | **預設回覆的來源與套用（C-2）在契約內**：`DemoCase` 沒有預設回覆；取自 SPEC-APP 已接受的 DM-4 (3)、(4)、(13) 的回覆（示範的端到端測試所用），以選項的文字比對（與 CQ-8 以選項字串作答相同）。真實模型提出的問題不同、對不到預設回覆時，該案例記為「追問、未作答」並結束——這正是第 (2) 項括號中的處理。條件：回覆只取自上述已追蹤的 DM-4 文字，不另外編寫；報告逐案例記錄是否套用了預設回覆以及套用了哪一項 |

兩項都不需要修正；PREP 可以進入 audit。

## 12. 第一次 W-PLN-LIVE-1 執行的兩個差異（2026-11-28）

由 Design Authority 依第 4 節「發現提示需要修改時，route 至 DA」與 run record 事件 122 寫定。證據：報告 `experiments/pln_live/results/live-20261128-01.json`（commit `ebd83df`）、worklog `docs/governance/records/worklog/20261128-pln-live-run.md`；本 DA 另讀 `app/mtc_demo/cases.py`、`app/mtc_demo/fixtures.py`、`src/moto_copilot/planner/understand.py` 第 395～416 行、`planner/run.py` 第 594～597 行、`planner/llm/prompts.py` 第 196～226 行。上文沒有改動。

| # | 事實 |
| --- | --- |
| F-L1 | 報告：`one-round-several-questions` 與 `refuel-unsupported` 都只有一次 UNDERSTAND 呼叫、回覆 `ok`、沒有追問，結果是 `route_error`。報告依設計不含回覆的文字，原因 **NOT VERIFIED** |
| F-L2 | `understand.interpret` 的順序：先 UN-5——`unresolved_names` 不是空的（或沒有目的地）就回傳 `RouteNotResolved`，主程式的結果是 `route_error`（`not_in_gazetteer`，沒有追問）；之後才是 UN-7（`refuel_requests` → `RefuelUnsupported`）與 CQ-1～CQ-7 的追問 |
| F-L3 | 兩個案例的行程描述都含一個**不在示範詞彙表**的名稱：「示範湖畔」（休息的地點）、「示範加油站乙」（加油站，不是詞彙表的地標）。腳本化的示範假設模型不把它們列為 `unresolved_names` |
| F-L4 | 示範的 resolver 只對預先建立快照的請求（起點、目的地、途經點、行程型態的組合）回傳路線，其他都是 `routing_unavailable`（也是 `route_error`） |
| F-L5 | UNDERSTAND 的提示已寫明「不猜測輸入沒有寫的資訊；沒有寫明的欄位以 null 表示」「trip_type……沒有寫明時是 null」 |

**裁決。** (a) **兩者都不是必須在 12/5 之前修正的提示缺陷，在契約內。** 依 F-L2、F-L3，最可能的原因是模型把詞彙表以外的名稱列為 `unresolved_names`——這是提示要求的讀法之一，產品依 UN-5 回報地點不在清單內；另一種可能是模型填了行程描述沒有寫的起點或行程型態，而示範沒有對應的快照（F-L4）。兩種情形的結果都是**沒有計畫**（fail closed），不會產生錯誤的計畫狀態；提示已有不猜測的規則（F-L5），單一次、原因未查明的觀察不足以支持在凍結前修改 A3 的提示（修改本身有退步的風險，而且 12/5 之後不得再改，CL-E2-16）。差異的內容是使用者看到的回應種類（地點不在清單內，而不是追問），不是安全或正確性的缺陷。(b) **不需要查明原因才能凍結。** 若之後要查明，最小的 work item 是 **TI-PLN-LIVE-DIAG**（可選，owner DA）：讓 `live_check.py` 另以不含座標的欄位記錄 UNDERSTAND 輸出的結構（`unresolved_names` 的數目、`origin`／`trip_type` 是否為 `null`、`refuel_requests` 的數目），對這兩個案例各執行一次；需要一次程式修正與 audit，以及 acceptor 對「只重跑這兩個案例」的確認（D-1 的確認範圍是 17 個案例各一次），估計約 US$0.02，最壞情況約 US$0.15，在剩餘的子額度 US$2.79 之內。它的結果不能用來修改已凍結的提示。(c) **SPEC-E2 的 SIA 可以開始**，前提是 `derivation-spec-e2.md` CL-E2-24 的 E2-9 先結案（它改 `experiments/e2/runner.py`；SIA 的 subject 必須包含它）。`planner/llm/prompts.py` 不變（`de316c50…c1b3`）。

**對 E2 的後果**（寫在 `derivation-spec-e2.md` 的 CL-E2-24）：A3 的 UNDERSTAND 若把題目中的名稱列為 `unresolved_names`，A3 的結果是 `route_error`（`not_in_gazetteer`）；依 EA-3 現在會使整個 E2 停止。
