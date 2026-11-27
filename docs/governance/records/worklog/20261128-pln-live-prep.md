# Worklog — W-PLN-LIVE-PREP：OBS-ALT-4 的保守入帳與 W-PLN-LIVE-1 的執行工具

| 欄位 | 內容 |
| --- | --- |
| Work item | W-PLN-LIVE-PREP（`docs/governance/records/decisions/decision-20261128-w-pln-live.md` 第 3 節，範圍 (1)～(5)、AC(1)～(7)） |
| Lane | Lightweight（record 第 2 節） |
| 高風險類別 | **H-1**、**H-3**（record 第 3 節）；不涉及 H-2（只有合成資料）→ independent audit **必要**，closure 之前不得執行 W-PLN-LIVE-RUN；audit 由派工者依 Bindings 第 3.7 節派工，不是本 Executor 的步驟 |
| 狀態 | **完成（self-verification 完成；independent audit 未開始）**。沒有任何真實的 API 呼叫、沒有網路、沒有花費 |
| 起點 | branch `oc1-run7-e2`，HEAD `68921c0`（run record 事件 103 的派工）。開始時 `git status --short` 是 `M docs/governance/records/worklog/issue-53.md`（E2-7 Executor 的檔）與未追蹤的 `docs/review/ui-delta-review-20261120.zip`；執行中另出現 SRC-1 Executor（#55）未追蹤的 `src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`。這些都不是本 work item 的檔，沒有觸及、沒有 stage |
| Subject | 實作 commit `c0baf9d`（父 commit `e253408`，見第 6 節）；本 worklog 另一個 commit |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Contract reference

- **契約**：`decision-20261128-w-pln-live.md`（v1）全文，特別是第 2 節（目的：描述性的技術檢查，不是 E2 的結果、不是 AB-1／AB-9、不是產品的驗證）、第 3 節（範圍 (1)～(5)、AC(1)～(7)、排除、可以修改的檔、H-1／H-3）、第 5 節（子額度 US$3.00；每次程式上限 min（2.40，3.00 − 已累計））、第 6 節（檔案邊界與並行）。
- **授權**：acceptor 的 D-12（`decision-20261127-acceptor-authorizations.md` 第 5 節）授權的是之後的 RUN；本 PREP 不花錢、不連網。
- **相關要求**：R-37-LIVE-1（`decision-20261121-issue37-qda.md` 第 3.2 節：一個行程只建立一份授權物件、每次執行的估計支出記錄、跨次累計由 work item 的紀錄負責）；OBS-ALT-4、OBS-ALT-5（`audit/issue-37-c1-alt.md` 第 5 節；SPEC-PLN phase acceptance 第 4.2 節要求 W-PLN-LIVE 在任何真實支出之前決定 OBS-ALT-4——DA 已在本 record 第 3 節 (1) 決定以最壞情況入帳）；LM-1（`derivation-spec-pln.md`）。
- **派工**：run record `run-20261127-oc1-run7.md` 事件 103（Orchestrator 以 `gov-executor` 派工）。派工另外規定：允許修改的檔只有 record 第 3 節所列；`prompts.py`（兩份）、`budget.py` 的常數、`steps.py`、`app/`、FM-6 必須位元不變；E2-7 Executor 同時在同一個 checkout 工作；只以明確路徑與 `git commit --only` 提交；任何測試只用腳本化或假的 client；以假的金鑰字串證明金鑰不出現；不讀 `.env`；不執行 `live_check.py` 對真實 API；每一個 AC 都要有 repo 內的測試；H-1 檢查要有突變證據；實作與 worklog 分開 commit。
- **C3 的先例**：`experiments/llm_smoke_test/smoke_test.py` 第 674～682 行（`_load_dotenv`），只讀程式碼，沒有執行。

## 2. Executing role and binding reference

- 角色：`executor`，以 `gov-executor` subagent 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Agent：`a9e058794059d3ab2`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: W-PLN-LIVE-PREP」，`pickedEffortModel` 是 `claude-opus-5-5`（`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a9e058794059d3ab2.meta.json`）。
- Executor 自行觀測的 (model, effort) 計數記在第 9 節（commit 之前）。這是自我觀測，不是派工者的核對。
- Bounded assignments：沒有使用。

## 3. Work performed

### 3.1 範圍 (1)：OBS-ALT-4 的保守入帳

`src/moto_copilot/planner/llm/transport.py`（`AnthropicTransport.send`）與 `experiments/e2/transport.py`（`ToolTransport.send_turn`）中，`client.messages.create` 的 `try` 加上 `returned` 旗標與 `finally`：

- `create` 正常回傳 → `returned = True`，行為不變；
- 拋出 `Exception` → `failed = True`，既有的 `settle_unknown(worst)` 與 `api_error` 不變；
- 拋出不是 `Exception` 的 `BaseException`（`KeyboardInterrupt`、`SystemExit`、自訂類別）→ `finally` 中 `ended = True`、`settle_unknown(worst)`（恰好一個最壞情況，`in_flight` 歸零），例外不經任何 `except` 而原樣離開（同一個物件）；外層 `finally` 因 `ended` 而不再 release。
- 模組說明各補一句（OBS-ALT-4）。其他行為、`budget.py`、`steps.py`、`prompts.py` 都不變。

寫法的理由（第 4 節 D-1）：最初以 `except BaseException: ...; raise` 實作，但既有測試 `tests/test_planner_pln5.py::test_r2_6_1_every_raise_in_planner_llm_is_a_fixed_error_with_a_constant_message` 規定 `planner/llm/` 內每一個 `raise` 都必須是 `raise _fixed(<kind>, "<常數>")`，裸的 `raise` 違反它（失敗一次，已改）。改為 `finally` 之後沒有新的 `raise` 敘述，該測試通過；不修改既有測試。

### 3.2 範圍 (2)～(5)：`experiments/pln_live/live_check.py`（新檔）

- **(2) 執行**：對 `mtc_demo.cases.CASES` 的 17 個案例依序各執行一次。表單是 FI-4 由 preset 組成的 `PlanForm`（`+08:00`、空的行程描述為 None、案例的合成目標 GPX、Snapshot Mode；`case_form`）；`PlanContext` 是 DM-6 `new_context` 的同一組合成輸入（`mtc_demo.fixtures` 的 Profile、詞彙表、`DemoResolver`、配速表、暮光、加油站、路況、示範用規則 3；`case_context`），只有 Planner 換成 `LlmPlanner(AnthropicTransport(authorization))`。`request_id` 與示範入口相同用 `uuid.uuid4().hex`，`now` 是 `+08:00` 的現在時間。只匯入 `mtc_demo.fixtures` 與 `mtc_demo.cases`，不匯入 `mtc_app`，`app/` 沒有修改。
- **追問**：`start_plan` 回傳 `Clarification` 時，以 `PRESET_ANSWERS`（DM-4 (3)、(4)、(13)，即示範端到端測試的回覆）對每一題「選項中第一個出現的預設值」作答，`continue_plan` 一次；案例沒有預設回覆，或有必答題（地點與方向題以外的題）沒有對應的預設值時，記錄為追問並結束該案例（第 4 節 D-3）。
- **(3) 授權物件**：`run` 中只在 `--cap-usd` 與 `--authorization-ref` 都給、且通過檢查之後建立**一份** `SpendAuthorization(cap, <repo 相對路徑>)`；每個案例一個 `AnthropicTransport`，都以這一份物件建立（同一個帳本）。沒有複製、序列化、環境變數或設定檔。`--cap-usd` 必須是純十進位數字（`[0-9]+(\.[0-9]+)?`）、大於 0、不大於 `Decimal("2.40")`；`--authorization-ref` 必須是 `docs/governance/records/` 之下存在的檔（相對於 repo 根目錄或絕對路徑，`resolve` 之後判定）。
- **(4) 金鑰**：所有檢查通過之後，環境沒有非空的 `ANTHROPIC_API_KEY` 時，只從 repo 根目錄 `.env` 取這一個變數（與 C3 的 `_load_dotenv` 同一個解析方式），放入本行程的環境供 SDK 使用；其他變數不使用；值從不回傳、印出或寫入。仍然沒有金鑰時拒絕（`no_key`），不建立授權物件與 transport。
- **(5) 輸出**：`--out` 必須是 `experiments/pln_live/results/` 之下、副檔名 `.json`、尚不存在的檔，在任何其他動作之前檢查；報告以 `open(..., "x")` 只寫一次。報告內容：`title`（「W-PLN-LIVE-1 技術檢查（不是 E2 的結果，也不是產品的驗證）」）、`kind = technical_check`、`is_e2_result = false`、`is_product_validation = false`、說明、授權紀錄路徑、`cap_usd`、LM-1 的端點／model／`max_tokens`／effort、開始與結束時間、每個案例的 `outcome`（`Outcome` 的類別；程式錯誤時 `error` 與例外類別名稱）、`result_kind`、`steps`（每一步的 `ok` 或 `StepFailure` 的原因）、`rule5`（`planner_text_status` 與每次嘗試的 `text_origin`／`result`，不含 `untraceable_values`）、`clarification`（題數、`topic`、是否作答、作答的題號）、該案例的呼叫數與估計費用；帳本的 `usage()` 估計與「估計，不是帳單」；限制（含 OBS-ALT-5）。不含金鑰、header、環境變數的值、提示或回覆文字。標準輸出只有計數與估計費用；拒絕時標準錯誤一行固定文字，不顯示輸入的值（argparse 的錯誤也改寫為不回顯）。
- **中斷**：執行中出現 `BaseException`（例如 `KeyboardInterrupt`）時，仍寫出報告（`interrupted = true`、`interrupted_case`，帳本含 OBS-ALT-4 的入帳），印出計數，再原樣拋出。
- **每一步的狀態**：`ctx.planner` 是一個透傳的記錄器 `_StepRecorder`，它的 `understand`／`replan`／`explain` 以同一個 request 呼叫 `LlmPlanner` 自己的步驟一次，回傳值不變，只記錄步驟名與狀態（第 4 節 D-2）。

### 3.3 測試（新檔）

- `tests/test_llm_transport_baseexception.py`：20 個測試（AC(1) 與其突變證據）。
- `tests/test_pln_live.py`：43 個測試（AC(2)～(6)、H-3 的用語與 H-1 的突變證據）。所有執行都在 `tests/app_support.py` 的 `no_network_no_llm`（socket 拒絕、假的 `anthropic` 模組計數，測試結束時斷言 0 個 client）之下，以 `client_factory` 給的腳本化 client；每次執行的 repo 根目錄是 `tmp_path` 下合成的（合成的紀錄檔、含假金鑰的 `.env`、`experiments/pln_live/results/`），真實的 `.env` 從未被讀取。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | OBS-ALT-4 以 `returned` 旗標＋`finally` 實作，不用 `except BaseException: raise` | 既有測試禁止 `planner/llm/` 內的裸 `raise`（第 3.1 節）；`finally` 的語義相同：入帳恰好一個最壞情況、例外原樣離開。兩個 transport 用同一個寫法 |
| D-2 | 每一步的回覆狀態以透傳的記錄器取得：`ctx.planner` 是 `_StepRecorder(LlmPlanner(AnthropicTransport(authorization)))`，不是 `LlmPlanner` 物件本身 | record 第 3 節 (5) 要求報告記錄「每一步的回覆狀態（成功或 `StepFailure` 的原因）」；UNDERSTAND 失敗時 `PlannerUnavailable` 不保留原因，`run` 的結果也不保留每一步的原因，所以必須在步驟層觀察。記錄器只轉呼叫 `LlmPlanner` 的方法並原樣回傳，請求、回覆、解析、LM-6 都是 `LlmPlanner` 與 `AnthropicTransport` 自己的；`run` 只以 `callable` 檢查 `planner`。`test_ac4_the_outcomes_equal_the_demo_backends_own_run_of_each_case` 以示範後端本身（不經記錄器）得到相同的結果。**交 Reviewer 判定是否符合 record 的「`PlanContext.planner` 是 `LlmPlanner(AnthropicTransport(authorization))`」**（concern C-1） |
| D-3 | 「案例預設的回覆」：`DemoCase` 沒有回覆欄位；採用 DM-4 (3)、(4)、(13) 的回覆（示範端到端測試 `tests/test_app_e2e.py` 的 `EXPECTED`），定義在 `live_check.PRESET_ANSWERS`，依**選項比對**而不是題號（真實模型的回覆可能使題目的順序或數目不同）；必答題沒有預設值時不呼叫 `continue_plan` | record 沒有寫定回覆的來源與套用方式；以選項比對在腳本化的題目上與 e2e 測試的題號回覆完全相同（`test_ac4_the_preset_answers_are_the_demo_e2e_answers`）。這是 HOW，不改變任何 AC；交 Reviewer 知悉（concern C-2） |
| D-4 | `--cap-usd` 只接受純十進位數字，並以 `Decimal` 與 2.40 比較 | 拒絕 `nan`、`inf`、`1e0`、`+1`、`.5` 等寫法；避免二進位浮點的邊界誤差（`2.4000001` 拒絕，`2.40` 接受） |
| D-5 | `--out` 另外要求副檔名 `.json`；`results/` 不存在時建立（只在 `results/` 之下） | 報告是 JSON；比 AC(6) 嚴格，不放寬任何 AC |
| D-6 | 沒有金鑰時拒絕（`no_key`），不建立 transport | fail closed；不讓 SDK 以其他憑證來源（profile 等）送出 |
| D-7 | 每個案例一個 `AnthropicTransport`（都用同一份授權物件） | 與示範入口每個計畫新建 Planner 相同；帳本共用由 CL-PLN-20 保證並以測試證明 |
| D-8 | 程式錯誤（`start_plan`／`continue_plan` 拋出 `Exception`）記為 `outcome = error`、例外類別名稱與階段，不保留訊息，下一個案例繼續 | 每個案例只執行一次，不重試；訊息不寫入報告 |

## 5. Verification

### 5.1 AC → 測試 → 結果

| AC | 測試（`tests/…`） | 結果 |
| --- | --- | --- |
| (1) `KeyboardInterrupt` 等使帳本增加恰好一個最壞情況、在途歸零、原樣拋出；`Exception` 不變；兩個 transport 各有測試 | `test_llm_transport_baseexception.py`：`test_ac1_product_base_exception_is_charged_as_the_worst_case_and_raised_again`（`KeyboardInterrupt`、`SystemExit`、自訂 `BaseException`；同一物件、`calls = unknown_cost_calls = 1`、`estimated_usd == worst`、`in_flight = 0`）、`…_another_call_in_flight_keeps_its_reservation`（另一筆在途的預留不被誤放）、`…_exception_behaviour_is_unchanged`、`…_passes_through_llmplanner_unchanged`、`…_of_the_factory_sends_nothing_and_releases`；E2 的 `test_ac1_e2_*` 三個同樣的檢查，加上 `test_ac1_e2_a1_and_a3_use_the_product_transport_and_are_charged_too`；既有測試全部通過（第 5.4 節） | PASS |
| (2) 沒有 `--cap-usd` 或 `--authorization-ref` 時不建立 transport、不送出；`--authorization-ref` 不存在或在 records 之外拒絕；`--cap-usd` > 2.40、非有限、非正數拒絕；環境變數不建立授權物件 | `test_pln_live.py`：`test_ac2_without_both_options_nothing_is_made_or_sent`（7 種組合，同時設定 6 個看似相關的環境變數；授權物件、transport、factory、請求計數都是 0，沒有報告）、`test_ac2_cap_above_2_40_not_finite_or_not_positive_is_refused`（25 個值；`2.40`、`2.4`、`2`、`0.10`、`1.5` 接受）、`test_ac2_authorization_ref_missing_or_outside_records_is_refused`（8 種：不存在、records 外、目錄、`..` 跳出、repo 外的絕對路徑；records 內的絕對路徑接受）、`test_ac2_the_cap_limit_is_80_percent_of_the_sub_amount`、`test_ac2_no_environment_variable_or_settings_file_makes_the_authorization`（AST：`os.environ` 只以 `KEY_NAME` 使用、沒有 `getenv`、沒有 copy／pickle／設定檔模組、`SpendAuthorization(...)` 只有一處且在 `run` 內） | PASS |
| (3) 只建立一個 `SpendAuthorization`（計數）、所有 transport 共用一個帳本；達上限時之後是 `budget`，報告如實記錄 | `test_ac3_one_authorization_for_the_run_and_one_shared_ledger`（建構計數 1；17 個 transport 的 `_ledger` 都是 `ledger_for(auth)`；`budget._LEDGERS` 只多 1；報告的 calls = 帳本 = 請求數 = 28）、`test_ac3_at_the_cap_later_calls_are_budget_and_the_report_says_so`（每次都拋出的 client、cap 0.30：先是 `api_error`，之後出現 `budget`；總額 ≤ 0.30；報告的 usage 與帳本一致） | PASS |
| (4) 腳本化 client 跑完 17 案例、每個欄位依案例正確；每個請求的參數等於 LM-1，沒有 `tools`、`thinking`、取樣參數 | `test_ac4_every_case_with_the_scripted_client_gives_its_expected_fields`（17 案例的 outcome、`result_kind`、`steps`、`rule5` 的三次嘗試、`clarification`、呼叫數與估計、`outcome_counts`、`usage`、標題與 LM-1 欄位）、`test_ac4_every_request_is_lm1_and_nothing_else`（28 個請求的鍵正好是五個；factory 參數是 `https://api.anthropic.com`、`max_retries=0`、`timeout=120.0`）、`test_ac4_the_outcomes_equal_the_demo_backends_own_run_of_each_case`（獨立的 oracle：示範後端本身的結果相同）、`test_ac4_the_inputs_are_the_demo_entry_points`（表單等於 `app_support.preset_form`；context 各欄等於 `DemoBackend.new_context`）、`test_ac4_the_preset_answers_are_the_demo_e2e_answers`、`test_ac4_a_clarification_without_preset_answers_ends_the_case`、`test_ac4_standard_output_has_counts_and_the_estimate_only`、`test_ac4_an_interrupted_run_still_writes_its_report_and_raises_again`、`test_ac4_a_program_error_of_a_case_is_recorded_and_the_next_case_runs` | PASS |
| (5) `.env` 只取 `ANTHROPIC_API_KEY`；金鑰的值不出現在報告、標準輸出、標準錯誤與例外訊息（假金鑰掃描） | `test_ac5_dotenv_is_read_for_the_key_only`（合成 `.env` 另含 `PLN_LIVE_OTHER_SECRET`、`ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_BASE_URL=http://127.0.0.1:9`：都沒有進入環境，請求仍是 28 個）、`test_ac5_the_environment_key_wins_and_dotenv_is_not_used`、`test_ac5_the_key_value_appears_nowhere`（假金鑰 `sk-ant-api03-FAKE-pln-live-prep-…`：正常執行、client 的例外訊息含金鑰、金鑰被當成選項值或多餘參數、執行中被中斷，五種情形的報告、stdout、stderr、例外文字都不含它）、`test_ac5_no_key_is_refused_before_anything_is_made`、`test_ac5_refused_runs_do_not_read_dotenv` | PASS |
| (6) 輸出不在 `experiments/pln_live/results/` 之下拒絕；目標已存在拒絕 | `test_ac6_output_outside_results_not_json_or_existing_is_refused`（8 種位置；已存在的檔在任何動作之前拒絕且內容不變；第二次以同一路徑執行拒絕；`_write` 對已存在的檔拋出 `FileExistsError`、不覆寫） | PASS |
| (7) pytest 全數通過；FM-6 不觸及；`planner/llm/prompts.py` 不變 | 第 5.3、5.4 節 | 見下 |
| H-3 | `test_h3_report_wording`（標題含「技術檢查」「不是 E2 的結果」「不是產品的驗證」；報告全文沒有 P90、百分位、percentile、警特報、Google、已驗證、validated 等） | PASS |

### 5.2 突變證據（H-1）

突變的副本只寫到 `tmp_path`，以 `importlib` 載入（product transport 的副本載入為 `moto_copilot.planner.llm` 之下的模組，使相對匯入可用）。每一組都另有「未修改的副本通過全部檢查」的測試，證明 harness 本身不會誤判。

**Transport（`test_llm_transport_baseexception.py::test_mutation_each_mutant_of_the_charge_is_caught`，product 與 E2 各 5 個，10/10 被抓到）**：每個突變都使 BaseException 的檢查失敗，同時 `Exception` 的檢查仍然通過（突變只碰到 BaseException 的路徑）。

| 突變 | 結果 |
| --- | --- |
| 移除入帳（＝修正前的 release） | 被抓到（product、E2） |
| 以 `release` 代替最壞情況的入帳 | 被抓到（product、E2） |
| 入帳後吞掉例外（`return TransportFailure`） | 被抓到（product、E2） |
| 入帳後又 release（`ended` 沒有設定） | 被抓到（product、E2；由「另一筆在途的預留」測試） |
| 改拋出另一個例外 | 被抓到（product、E2） |

**`live_check.py`（`test_pln_live.py::test_mutation_each_h1_mutant_of_live_check_is_caught`，18/18 被抓到）**：

| H-1 檢查 | 突變 | 結果 |
| --- | --- | --- |
| 單一 `SpendAuthorization` | 每個案例建立一份；transport 用第二份 | 被抓到 ×2 |
| 2.40 上限 | 上限改為 3.00；不檢查上限；接受 0；不檢查純十進位（`nan`、`inf`） | 被抓到 ×4 |
| `--authorization-ref` | 接受 records 之外的檔；接受不存在的檔 | 被抓到 ×2 |
| 不經環境變數 | `--cap-usd`／`--authorization-ref` 的預設值取自環境變數 | 被抓到 |
| 輸出位置 | 接受 `results/` 之外；接受已存在的檔（直到最後才失敗）；以 `"w"` 覆寫 | 被抓到 ×3 |
| `.env` | 讀入其他變數；環境已有金鑰仍讀 `.env`；在檢查之前就讀 `.env` | 被抓到 ×3 |
| 金鑰不外露 | 印出金鑰；把金鑰寫入報告 | 被抓到 ×2 |
| 沒有金鑰時拒絕 | 不拒絕 | 被抓到 |

### 5.3 不變的檔與閘門

| 核對 | 結果 |
| --- | --- |
| `src/moto_copilot/planner/llm/prompts.py` | 工作區 SHA-256 `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`，等於 `git show HEAD:…` 的值；不在 diff 中 |
| `experiments/e2/prompts.py` | SHA-256 `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`，等於派工所記與 `git show HEAD:…` |
| `budget.py`、`steps.py`、`app/` | 不在 diff 中（`git diff --stat` 只有兩個 transport） |
| FM-6 | `moto_copilot.contracts.freeze_manifest.code_fingerprint(repo_root)` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files` 16 個檔**完全相同**；`manifest_violations` 為 `[]` |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` → `0` |
| 金鑰樣式 | 變更與新增的檔中，`sk-ant-` 只出現在 `tests/test_pln_live.py` 的兩個假值（第 47 行 `FAKE_KEY = "sk-ant-api03-FAKE-pln-live-prep-…"`、第 357 行 `sk-ant-other-fake-key`）；沒有真實金鑰 |

### 5.4 pytest

- 新測試：`tests/test_pln_live.py tests/test_llm_transport_baseexception.py` → **63 passed in 187.70s**。
- 相關既有測試（修改 transport 之後）：`tests/test_llm_transport_baseexception.py tests/test_planner_pln5.py tests/test_e2_groups.py tests/test_integration_pln.py` → **825 passed in 45.58s**。
- 完整套件（主 checkout，`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`）：**`1 failed, 12885 passed in 596.19s`**（2026-11-28 03:14～03:24，前景啟動；harness 在 180 秒後把同一個行程移到背景，行程沒有中斷，exit 1）。唯一的失敗是 `tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module`：它斷言 `src/moto_copilot/sources/` 只有 `__init__.py` 與 `fuel.py`，而執行當時工作區有 SRC-1 Executor（#55）尚未 commit 的 `src/moto_copilot/sources/cwa.py`（之後由 `e253408` commit）。它與本 work item 的檔無關（不匯入、不觸及 `sources/`），依派工規定只回報、不修正（concern C-4）。本 work item 的 63 個新測試與所有既有的 PLN、E2、APP 測試都通過

## 6. Artifacts

| 檔 | 變更 |
| --- | --- |
| `src/moto_copilot/planner/llm/transport.py` | 修改：OBS-ALT-4 的保守入帳（`git diff --numstat`：+10／−2，含模組說明） |
| `experiments/e2/transport.py` | 修改：同上 |
| `experiments/pln_live/live_check.py` | 新增 |
| `tests/test_llm_transport_baseexception.py` | 新增（20 個測試） |
| `tests/test_pln_live.py` | 新增（43 個測試） |
| 本 worklog | 新增 |

實作 commit：`c0baf9d`（`git commit --only`，5 個檔：兩個 transport、`live_check.py`、兩個測試檔；1614 行新增、4 行刪除）。`experiments/pln_live/results/` 沒有建立（沒有執行）。

## 7. Audit status

- **Required**（H-1、H-3；record 第 3 節）。由派工者依 Bindings 第 3.7 節派工；本 Executor 沒有派任何 review。closure 之前不得執行 W-PLN-LIVE-RUN，也不得花錢。
- 本 worklog 的驗證是 self-verification，不是 independent audit。

## 8. Remaining work

| # | 事項 | Owner／authority |
| --- | --- | --- |
| RW-1 | PREP 的 independent audit（R1） | 派工者（Orchestrator），`primary_reviewer` |
| RW-2 | acceptor 對 record 第 7 節的確認 | acceptor（RB-3、RB-4） |
| RW-3 | W-PLN-LIVE-RUN（R0～R3），audit closure 與 RW-2 之後 | Executor（另一個 work item） |
| RW-4 | OBS-ALT-5：不修正（record 第 3 節排除）；報告的 `limitations` 寫明 | — |

## 9. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | D-2：`ctx.planner` 是包住 `LlmPlanner(AnthropicTransport(authorization))` 的透傳記錄器，以取得每一步的回覆狀態；請判定是否符合 record 第 3 節 (2) 的文字。若不符合，替代方案是在 `run` 之外無法得到 UNDERSTAND 失敗的原因 | Reviewer；必要時 **Design Authority** |
| C-2 | D-3：預設回覆的來源（DM-4 (3)、(4)、(13)）與以選項比對的套用方式，是 record 沒有寫定的 HOW；真實模型的題目若不同，該案例可能記為「追問、未作答」 | Reviewer 知悉；必要時 Design Authority |
| C-3 | `tests/test_pln_live.py` 約需 3 分鐘（突變測試每個都跑完整的 17 案例），使完整套件變長 | Reviewer 知悉 |
| C-4 | 完整套件的唯一失敗 `test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module` 來自 SRC-1（#55）新增的 `sources/cwa.py`（`e253408`），不是本 work item 的檔；本 Executor 沒有修正 | 派工者；SRC-1 的 Executor／Reviewer |

## 10. Binding 自我觀測

- agentId `a9e058794059d3ab2`：寫本節之前的 assistant 訊息 (`claude-opus-5-5`, `high`) 178 則，集合只有 1 個元素。這是自我觀測，不是派工者的核對；之後的訊息不在計數內。
- 存取：沒有讀取、列出或搜尋 `data/`，沒有讀取 `.env`（私有資料閘門只以 `git ls-files` 計數）；沒有執行 `experiments/` 下既有的腳本，沒有執行 `live_check.py` 對真實 API；沒有網路、API 或 LLM 呼叫；沒有 GitHub 寫入、沒有 push。

## 11. Targeted correction（cycle 1，R1-PREP-01；run record 事件 115）

### 11.1 Contract reference

- **Finding**：`docs/governance/records/audit/20261128-pln-live-prep-c1-r1.md`（agy，commit `7673e13`，SHA-256 `81f041120a1fe14f336f15019f99ad7ebf2877822382f9f01d2afe4ebaf1f1f5`，`Verdict: PASS`）的 **R1-PREP-01**（Medium，non-blocking）：`record["clarification"]` 只有 `answered` 與 `answered_questions`（題號），沒有記錄每一題實際送出的預設回覆字串，不完全符合 `decision-20261128-w-pln-live.md` §11 **CL-LIVE-2**（「報告逐案例記錄是否套用了預設回覆以及套用了哪一項」）。RUN 的報告是證據，所以必須在 RUN 之前修正。
- **派工**：Orchestrator 的 targeted correction（事件 115，HEAD `935452f`）。範圍只有 `experiments/pln_live/live_check.py`（在 `record["clarification"]` 加入每題實際送出的預設字串與 DM-4 來源；保留 `answered`、`answered_questions`；請求、帳本、授權、輸出路徑都不變）、`tests/test_pln_live.py`、本 worklog；另要求確認 CL-LIVE-1 的等價仍成立；完整 pytest 0 failures。
- 角色與 binding：同第 2 節（以 SendMessage 續派同一個 agent `a9e058794059d3ab2`）；自我觀測見第 11.5 節。

### 11.2 Work performed

- `live_check.py`：
  - 新增 `PRESET_SOURCES`（`round-trip-break-direction` → `DM-4 (3)`、`one-round-several-questions` → `DM-4 (4)`、`break-blocked` → `DM-4 (13)`），與 `PRESET_ANSWERS` 的鍵相同。
  - 新增 `applied_answers(case_id, answers)`：依題號排序，回傳 `[{"question": <題號>, "answer": <實際交給 continue_plan 的字串>, "source": "DM-4 (n)"}]`；沒有作答（`None` 或空的回覆）時是 `[]`。
  - `record["clarification"]` 加入 `applied_answers`；`questions`、`topics`、`answered`、`answered_questions` 不變。模組說明補一句。
  - 沒有改動請求、帳本、授權、輸出路徑、`preset_answers` 的比對方式或任何其他欄位。`git diff` 只有上述三處加模組說明。
- 記錄的是**實際送出**的字串（`answers` 本身，即 `continue_plan` 收到的同一個 dict），不是預設清單的順序，所以真實模型改變題目的順序或數目時，報告仍對應到實際送出的內容。

### 11.3 Verification

| 項目 | 測試（`tests/test_pln_live.py`） | 結果 |
| --- | --- | --- |
| 三個案例的確切字串與來源 | `test_cl_live_2_the_report_names_each_applied_preset_answer_and_its_source`（`check_applied_answers`：`round-trip-break-direction` → `[{0, 回程, DM-4 (3)}]`；`one-round-several-questions` → `[{0, 示範車站}, {1, 來回}, {2, 示範山莊}, {3, 去程}]`，都是 `DM-4 (4)`；`break-blocked` → `[]`；`answered_questions` 等於這些題號；其他案例沒有 `clarification`）；`test_ac4_every_case_with_the_scripted_client_gives_its_expected_fields` 也逐案比對 `applied_answers` | PASS |
| 沒有作答的案例是空清單 | `test_ac4_a_clarification_without_preset_answers_ends_the_case`（`PRESET_ANSWERS = {}` 時三個案例的 `applied_answers == []`、`answered_questions == []`）；`test_cl_live_2_applied_answers_follow_what_is_sent_not_the_question_order`（`applied_answers(…, None)`、`(…, {})` 是 `[]`） | PASS |
| 題目順序不同 | 同上：題目重新排序時，記錄的字串與題號是實際送出的那一組（`{0: 去程, 1: 來回, 2: 示範車站}`）；`PRESET_SOURCES` 與 `PRESET_ANSWERS` 的鍵相同 | PASS |
| CL-LIVE-1 的等價 | `test_cl_live_1_the_recorder_changes_no_request_no_result_and_no_ledger_total`：17 個案例各以 `LlmPlanner(AnthropicTransport(...))` 本身與包上 `_StepRecorder` 各跑一次（腳本化 client、相同 `request_id` 與 `now`、各自的授權物件），**送出的請求清單（`messages.create` 的全部參數）、結果（整份 PlanResult，或非 PlanOutcome 的類別與 repr）、帳本總計（calls、tokens、unknown、估計、在途）完全相同** | PASS（17/17） |
| 突變 | `test_mutation_each_h1_mutant_of_live_check_is_caught` 新增 4 個：拿掉 `applied_answers` 欄位；兩個送出的字串互換（輪替）；兩個 DM-4 來源互換；只記題號不記字串與來源。**4/4 被抓到**；「未修改的副本通過全部檢查」也涵蓋新的 `check_applied_answers` | PASS |

- 新測試：`tests/test_pln_live.py` 由 43 個增為 50 個（3 個新測試函式、4 個新突變）；`live_check.py` 的突變合計 22/22 被抓到。
- 完整 pytest：主 checkout（HEAD `3e69ce7`，工作區只有本修正的兩個檔與本 worklog，另有未追蹤的 zip），`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`12893 passed in 449.04s`，0 failures**（2026-11-28 03:41 前景啟動；harness 在 180 秒後把同一個行程移到背景，等它結束後才 commit）。第 5.4 節記錄的 `test_sources_fuel_val2.py` 失敗已由 #55 的 `edba973`（CL-SRC-1）解決
- `planner/llm/prompts.py`、`experiments/e2/prompts.py`、FM-6、`budget.py`、`steps.py`、`app/`、兩個 transport：本修正沒有觸及（diff 只有 `live_check.py` 與 `tests/test_pln_live.py`）。私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → `0`。

### 11.4 Artifacts

- 修正 commit：`23d3c47`（父 commit `3e69ce7`；2 個檔，+113／−2）（`experiments/pln_live/live_check.py`、`tests/test_pln_live.py`，以 `git commit --only`）。本節在另一個 commit。
- 沒有建立 `experiments/pln_live/results/`；沒有真實 API、沒有網路、沒有讀取真實的 `.env`。

### 11.5 Audit status、remaining work、binding

- R1-PREP-01 的 closure 由 Reviewer 或派工者判定，本 Executor 的「已修正」不是 closure。RUN 仍須等派工者的判定與 acceptor 對 record 第 7 節的確認。
- Binding 自我觀測：agentId `a9e058794059d3ab2`：至寫本節之前（含 cycle 1 之前的 178 則）assistant 訊息 (`claude-opus-5-5`, `high`) 208 則，集合只有 1 個元素。自我觀測，不是派工者的核對。存取同第 10 節：沒有讀取 `data/` 或 `.env`，沒有網路、API 或 LLM 呼叫，沒有 push。
