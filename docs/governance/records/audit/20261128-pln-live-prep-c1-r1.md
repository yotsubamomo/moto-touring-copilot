# Independent Audit Record — W-PLN-LIVE-PREP（R1, cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ acceptor D-12（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` §5，子額度 US$3.00）→ Lightweight contract `docs/governance/records/decisions/decision-20261128-w-pln-live.md` §3（範圍 (1)–(5)、AC(1)–(7)、排除、可修改檔案、H-1／H-3）、§5、§6、§11（`CL-LIVE-1`、`CL-LIVE-2`，commit `d8a3fb7`）→ SPEC-PLN（`derivation-spec-pln.md`、`decision-20261121-spec-pln-phase-acceptance.md`：LM-1、OBS-ALT-4、OBS-ALT-5、R-37-LIVE-1、`SpendAuthorization`） |
| 受審 Subject | Worktree detached HEAD `169900d`；BASE `68921c0`；受審實作 commit `c0baf9d`（5 個檔：`src/moto_copilot/planner/llm/transport.py`、`experiments/e2/transport.py`、`experiments/pln_live/live_check.py`、`tests/test_llm_transport_baseexception.py`、`tests/test_pln_live.py`）。worklog commit `a417145`（`docs/governance/records/worklog/20261128-pln-live-prep.md`）供對照；交錯之 SRC-1（#55：`e253408`、`7dee5b3`）、DA records（`d8a3fb7`）與 run record commits 不屬受審 subject |
| Audit 種類 | Lightweight work item independent audit（Bindings §5），**R1，cycle 1**（非 Spec Integration Audit） |
| 高風險類別 | **H-1**（付費呼叫額度控制、金鑰讀取：`decision-20261117-high-risk-categories.md` §3.1 第 1、4 項）、**H-3**（技術檢查之陳述：§3.3 第 3 項） |
| 角色 | `primary_reviewer`（agy） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` §6 事件 112 |
| 日期 | 2026-11-28 |

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查以全新 agy conversation（`--new-project`）啟動，未承繼 Executor 或派工者對話；僅依 bounded pack 指示自行讀取原始碼、契約、diff 與測試，不以 Executor worklog 結論代替證據。
2. **Verifiable binding**：agy 自 Bindings m8（run record 事件 30）起為 preferred `primary_reviewer`（O-7）。本次派工（事件 112）之 session-level binding 證據與存取紀錄由派工者於本 session 結束後依 Bindings §3.3 (3) 核對並寫入 run record；**本審查者記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：於專用 git worktree 內自行執行 git 檢查、讀檔、目標 pytest 與獨立突變腳本。Worktree 不含 `data/` 與 `.env`；未存取 worktree 以外之 repo 檔案或憑證，未連線網路或 GitHub。
4. **Self-written record**：本 audit record 由本審查者直接寫入 `docs/governance/records/audit/20261128-pln-live-prep-c1-r1.md`，且未修改 worktree 內任何其他追蹤檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 103 與 worklog §2，派工為 `gov-executor`（`claude-opus-5-5`／`high`）；派工者之正式 binding 核對紀錄於本次派工後補記，不在本審查範圍內。
- **Primary Independent Reviewer**：agy，**Gemini 4 Neon (Medium)**（本次派工之 binding 證據由派工者於回傳後依 Bindings §3.3 (3) 核對，本審查者未自行驗證）。
- **Model diversity 聲明**：在派工者完成雙方 binding 核對前，本審查者不自行宣告已確立之 model diversity（**no model diversity claim**，待派工者依事件 112 核對紀錄確立）。

## 2. 審查範圍與執行之檢查

所有 pytest 皆在前景執行，且依派工指示加上 `-p no:cacheprovider --basetemp=<agy scratch 暫存目錄>` 以避開 agy sandbox 對 `.venv/tmp` 的 `PermissionError`。因先前 agy session 執行完整 pytest 會於 sandbox 停住（Run 6 事件 35、Run 7 事件 23），且主線目前有 SRC-1（#55）造成之無關失敗（`test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module`，CL-SRC-1 處理中），本審查者依派工指示**未執行完整套件（NOT RUN）**，完整套件結果由派工者另行於 run record 提供。

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| 受審檔案隔離與 diff 範圍 | `git rev-parse HEAD`、`git show --stat c0baf9d`、`git diff --stat 68921c0..169900d` | `c0baf9d` 僅修改 2 個 transport 檔並新增 `live_check.py` 與 2 個測試檔（5 files, +1614/-4），完全落在契約 §3 允許修改清單內；未觸及 E2-7 檔案 |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_q tests/test_llm_transport_baseexception.py tests/test_pln_live.py` | **PASS**：`63 passed in 75.20s` |
| 目標測試（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_rxx tests/test_llm_transport_baseexception.py tests/test_pln_live.py` | **PASS**：`63 passed in 74.61s`（無 xfail／skip） |
| xfail／skip 標記掃描 | `Select-String -Path tests/test_llm_transport_baseexception.py,tests/test_pln_live.py -Pattern "xfail\|skip"` | **PASS**：0 筆命中 |
| `prompts.py` SHA-256 核對 | Python `hashlib.sha256` 讀取 `src/moto_copilot/planner/llm/prompts.py` 與 `experiments/e2/prompts.py` | **PASS**：兩者分別為 `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3` 與 `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`，位元完全一致 |
| 不變檔案檢查 | `git diff --name-only 68921c0..169900d -- src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/steps.py src/moto_copilot/planner/llm/prompts.py experiments/e2/prompts.py app/` | **PASS**：0 檔變更 |
| FM-6 完整性核對 | `PYTHONPATH="src;app"` 執行 `code_fingerprint` 與 `manifest_violations` 對照 `experiments/freeze/FM-20261120-01.json` | **PASS**：`FM-6 match: True`（16 個檔完全相符）、`violations: []` |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **PASS**：輸出空（計數 0） |
| 金鑰樣式掃描 | `Select-String` 掃描 `c0baf9d` 5 個檔中之 `sk-ant-` | **PASS**：僅出現於 `tests/test_pln_live.py:47` 與 `:357` 之合成假金鑰字串 |
| CL-LIVE-1 獨立等價驗證 | 於 agy scratch 執行獨立腳本 `audit_checks.py`，對全部 17 個 `CASES` 比較無 `_StepRecorder` 與有 `_StepRecorder` 之 `LlmPlanner(AnthropicTransport(...))` | **PASS**：17/17 案例送出的 `messages.create` 請求清單、`start_plan`／`continue_plan` 結果與帳本總計完全一致 |
| 獨立突變測試（scratch 暫存副本） | `audit_checks.py` 植入 7 項突變：(1) 移除 product transport `BaseException` 入帳；(2) 移除 E2 transport `BaseException` 入帳；(3) product transport 加入 `thinking` 參數；(4) `live_check.py` 建立第二份 `SpendAuthorization`；(5) 上限提高至 `2.50`；(6) `--cap-usd` 預設改讀環境變數 `CAP_USD`；(7) 將金鑰寫入報告 | **PASS**：**7/7 全部被抓到（CAUGHT）** |

## 3. 逐項核對（(a)–(h) 與高風險 H-1、H-3 最低核對）

### (a) OBS-ALT-4 保守入帳（AC(1)、H-1）— **PASS**

- `src/moto_copilot/planner/llm/transport.py:217-241` 與 `experiments/e2/transport.py:221-245` 皆以 `returned`／`failed` 旗標搭配內層 `finally` 實作：當 `client.messages.create` 拋出非 `Exception` 之 `BaseException`（`KeyboardInterrupt`、`SystemExit`、自訂子類）時，`not returned and not failed` 成立，立即設 `ended = True` 並呼叫 `self._ledger.settle_unknown(worst)`（累計加 1 次最壞情況、`in_flight` 歸零），外層 `finally` 不再 `release`，同一例外物件原樣向上拋出。
- `src/moto_copilot/planner/llm/__init__.py:83-92` 的 `_no_chain` 僅攔截 `except Exception`，不干擾非 `Exception` 之 `BaseException`。
- `Exception` 路徑維持 `failed = True` → `settle_unknown(worst)` → `TransportFailure("api_error")`；`client_factory` 在送出前拋出 `BaseException` 仍走外層 `finally` 之 `release`。
- 既有測試 20 項（`tests/test_llm_transport_baseexception.py`）全數通過，且獨立突變（移除兩處入帳）皆被抓到。

### (b) 單一 `SpendAuthorization` 與 `--cap-usd`／`--authorization-ref`（AC(2)、AC(3)、R-37-LIVE-1、H-1）— **PASS**

- `experiments/pln_live/live_check.py:460` 為全檔唯一建立 `SpendAuthorization(cap, reference)` 之處，位於 `run()`（由 `main()` 呼叫），未經環境變數或設定檔建立，無 `copy`／`pickle` 等序列化或複製操作（亦由 `test_ac2_no_environment_variable_or_settings_file_makes_the_authorization` 之 AST 檢查涵蓋）。
- `check_cap`（`live_check.py:179-191`）以純十進位正則 `[0-9]+(\.[0-9]+)?` 與 `Decimal` 驗證，拒絕 `<= 0`、`> Decimal("2.40")`（US$3.00 的 80%）、`nan`、`inf`、科學記號與非數字。
- `check_authorization_ref`（`live_check.py:194-202`）以 `resolve()`＋`os.path.commonpath`＋`os.path.normcase` 驗證目標為 `docs/governance/records/` 下存在之檔案。
- 所有 17 個案例之 `AnthropicTransport` 共用該份授權物件與單一帳本；達上限時後續步驟回報 `budget` 並如實記錄（`test_ac3_at_the_cap_later_calls_are_budget_and_the_report_says_so`）。

### (c) `.env` 讀取與金鑰不外洩（AC(5)、H-1）— **PASS**

- `load_api_key`（`live_check.py:216-234`）僅在 `os.environ.get("ANTHROPIC_API_KEY")` 為空時讀取 repo 根目錄 `.env`，且僅解析 `ANTHROPIC_API_KEY`，忽略其他變數；呼叫時點在 `check_cap`、`check_authorization_ref`、`check_out` 全部通過之後（`live_check.py:452-456`）。
- 金鑰值從不印出、回傳或寫入報告；`_SafeArgumentParser`（`live_check.py:133-150`）屏蔽參數值回顯；`run_case`（`live_check.py:363-364`）捕獲 `Exception` 時僅記 `type(error).__name__` 與 `stage`，不記例外訊息。
- 端點檢查由 `AnthropicTransport` 維持固定 `https://api.anthropic.com`（LM-3），不為 `.env` 之 `ANTHROPIC_BASE_URL` 轉向。

### (d) LM-1 請求參數（AC(4)）— **PASS**

- `AnthropicTransport._request`（`src/moto_copilot/planner/llm/transport.py:137-145`）送出恰好五鍵：`model="claude-sonnet-5-5"`、`max_tokens=4096`、`system`、`messages=[{"role": "user", "content": user_text}]`、`output_config={"effort": "medium"}`，無 `tools`、`thinking` 或任何取樣參數。

### (e) 輸出路徑限制與不覆寫（AC(6)、H-1）— **PASS**

- `check_out`（`live_check.py:205-213`）於任何金鑰讀取或執行前強制檢查輸出路徑位於 `experiments/pln_live/results/` 之下、副檔名為 `.json` 且尚未存在（含 symlink）；`_write`（`live_check.py:413-417`）以 `"x"` 模式獨佔寫入一次，不覆寫既有檔。

### (f) CL-LIVE-1 與 CL-LIVE-2 核對 — **CL-LIVE-1 PASS；CL-LIVE-2 有一項非阻斷缺失（見 Finding `R1-PREP-01`）**

- **CL-LIVE-1**：`_StepRecorder`（`live_check.py:272-300`）實作 `understand`／`replan`／`explain`，對每一步僅呼叫同一 `LlmPlanner` 一次，原樣回傳結果或拋出例外，不重試、不改寫請求或回覆、不建立或複製授權物件或 transport。獨立腳本已驗證 17 個案例有無記錄器之請求、結果與帳本完全一致。
- **CL-LIVE-2**：
  - 來源條件：`PRESET_ANSWERS`（`live_check.py:107-111`）內容為 `round-trip-break-direction: ("回程",)`、`one-round-several-questions: ("示範車站", "來回", "示範山莊", "去程")`、`break-blocked: ()`，與 `tests/test_app_e2e.py:81-83,92` 所載 DM-4 (3)、(4)、(13) 完全一致，未另外編寫。
  - 報告記錄條件：CL-LIVE-2 要求「報告逐案例記錄是否套用了預設回覆以及套用了哪一項」。實作 `live_check.py:353-358` 僅記錄 `answered`（布林值）與 `answered_questions`（作答之 0-based 題號清單，如 `[0]`、`[0, 1, 2, 3]`、`[]`），**未記錄各題實際套用了哪一個預設回覆字串（或 DM-4 項目）**。詳見 Finding `R1-PREP-01`。

### (g) 報告標題與 H-3 誠信陳述（H-3）— **PASS**

- `REPORT_TITLE = "W-PLN-LIVE-1 技術檢查（不是 E2 的結果，也不是產品的驗證）"`（`live_check.py:95`）；報告含 `kind="technical_check"`、`is_e2_result=false`、`is_product_validation=false`、`usage_note="估計，不是帳單"` 及 `limitations`（明列合成輸入、估計非帳單、單次不重試、追問比對與 OBS-ALT-5）。
- 報告全文無 P90／百分位數、無官方警特報、無 Google Maps 比較、無產品已驗證宣稱（`test_h3_report_wording` 通過）。

### (h) 不變檔案與 FM-6（AC(7)）— **PASS**

- 兩份 `prompts.py` SHA-256 與指定值位元一致；`budget.py`、`steps.py`、`app/` 無變動；FM-6 16 個檔指紋完全相符；私有資料 `git ls-files` 計數為 0。

### H-1 與 H-3 最低核對總覽（`decision-20261117-high-risk-categories.md` §5）

- **H-1**：diff 與新檔無憑證值；log／stdout／stderr／報告／例外不輸出憑證；端點固定 `https://api.anthropic.com` 不受環境變數轉向；付費呼叫具單一帳本、US$2.40 硬上限與 OBS-ALT-4 保守入帳；`git ls-files` 不含 `.env` 或 `*.key`。**全部通過**。
- **H-3**：本工具未宣稱已執行真實 API 或產品驗證；標題與欄位明示為技術檢查、非 E2 結果、非產品驗證；無觸及保留行程；用語符合 `CLAUDE.md` 與 `DESIGN.md` 限制。**全部通過**。

## 4. Findings

| ID | Severity | Blocking | 依據契約 | 證據 | 說明與處置（Disposition & Owner） |
| --- | --- | --- | --- | --- | --- |
| `R1-PREP-01` | Medium | **Non-blocking** | `decision-20261128-w-pln-live.md` §11 `CL-LIVE-2`（「報告逐案例記錄是否套用了預設回覆以及套用了哪一項」） | `experiments/pln_live/live_check.py:353-358`；本審查者獨立腳本實際輸出：`round-trip-break-direction` → `{"questions": 1, "topics": ["other"], "answered": true, "answered_questions": [0]}`、`one-round-several-questions` → `{"questions": 4, "topics": ["start_point", "trip_type", "other", "other"], "answered": true, "answered_questions": [0, 1, 2, 3]}`、`break-blocked` → `{"questions": 1, "topics": ["other"], "answered": true, "answered_questions": []}` | `record["clarification"]` 記錄了是否套用（`answered`）與作答題號（`answered_questions`），但未記錄各題實際套用了 `PRESET_ANSWERS` 中的哪一個預設選項字串（或對應之 DM-4 編號）。在腳本化案例下雖可由 `case_id` 對應，但真實 API 執行時若 `one-round-several-questions` 僅提出部分 `other` 題或順序不同，僅憑題號無法從報告直接判定送出的是 `"示範山莊"` 還是 `"去程"`。**不列為 blocking 之理由**：DA 於 §11 檢視同一實作後明文裁定「兩項都不需要修正；PREP 可以進入 audit」，且本項不影響 H-1 額度／金鑰控制或 H-3 誠信宣稱。**Disposition**：本 cycle 保留；建議於 W-PLN-LIVE-RUN 執行前（若派工者／DA 欲在真實報告中直接保留逐題選項字串）或日後授權維護時，於 `record["clarification"]` 補入 `applied_answers`（如 `{str(k): v for k, v in sorted(answers.items())}`）與對應 DM-4 來源註記。**Owner**：Orchestrator／Executor（必要時由 DA 確認是否於 RUN 前補入）。 |

## 5. Executor Concerns（worklog §9）判定

- **C-1、C-2**：已於本次 audit 前由 Design Authority 於 `decision-20261128-w-pln-live.md` §11 裁定為 `CL-LIVE-1`、`CL-LIVE-2`（commit `d8a3fb7`）；本審查對其條件之核對結果見第 3 節 (f) 與 `R1-PREP-01`。
- **C-3**（`tests/test_pln_live.py` 因 18 項突變各跑完整 17 案例而耗時約 1–3 分鐘）：**Within contract**，屬可接受之測試成本，不構成缺陷；不需於本 cycle 修改。
- **C-4**（完整套件唯一失敗 `tests/test_sources_fuel_val2.py::test_e9_ast_sources_package_imports_only_its_fuel_module` 來自交錯之 SRC-1 `e253408`）：**不在 W-PLN-LIVE-PREP 範圍內**，已由 DA `CL-SRC-1` 裁決並由 #55 修正，不計入本 work item。

## 6. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次派工（事件 112）之 agy session-level binding 與存取紀錄 | 依 Bindings §3.3 (3)，由派工者於本 session 回傳後核對並記入 run record | Orchestrator（dispatcher） |
| W-PLN-LIVE-PREP Executor（事件 103）之 binding 核對 | 由派工者於 run record 另行記錄，不在本審查範圍 | Orchestrator（dispatcher） |
| 完整 pytest 套件（`python -m pytest -q`） | 依派工工具說明，agy sandbox 跑完整套件曾停住，且目前有 #55 無關失敗待修；本審查者僅執行目標測試檔（63 passed ×2），完整套件結果由派工者於 #55 修正後另行提供 | Orchestrator（dispatcher） |
| 真實 Anthropic API 回應、實際帳單與 `PRICES` 估計之誤差、真實 `.env` 金鑰 | W-PLN-LIVE-PREP 契約 §3 排除任何真實 API 呼叫與連網；worktree 無 `.env` | acceptor（RB-3、RB-4；於 W-PLN-LIVE-RUN 階段） |

Verdict: PASS
