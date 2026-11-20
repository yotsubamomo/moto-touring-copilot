# Worklog — Issue #30（SPEC-VAL VAL-1）RuleResult、規則 1 與 4、計畫狀態與排序（`src/moto_copilot/validator/results.py`、`rules.py`、`status.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #30（SPEC-VAL VAL-1），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 7 節 E-2），full pytest 全數通過（E-1）。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `978fe70`（派工時的 HEAD）。派工之後 Orchestrator 另有 record-only commit `0728af4`（run record），實作 commit 在它之後，見第 6 節。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #30 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-val-1-body.md`）以 `sha256sum` 重算為 `c581fa19e989d59e8263205cc8f83d67a584e71fc908b1a10182365bec154718`，等於派工內容與 run record 第 4 節的值；內文是 `derivation-spec-val.md` 第 6.0、6.1 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-VAL v1（`docs/governance/records/decisions/derivation-spec-val.md`）全文，特別是 DD-VAL-1～4、RR-1、R1-1、R1-2、R4-1、第 4.3 節 TX-REASON、ST-1～ST-6、第 6.0、6.1 節、第 8 節（SVAL-AC1～5）。沒有 clarification 節。
- **SPEC-CON**（`derivation-spec-con.md`）：第 6.0 節的禁令與 E-1～E-7；TB-1～TB-7、DF-1～DF-7、SC-1、SC-6、V-4、V-11、V-12、V-15；第 13 節 CL-CON-1、CL-CON-2。
- **上位文字**：SPEC-001 §2、4.4、4.5、4.6、4.9、4.10、5.1、5.2、5.3、7.2、7.3、7.5、7.6；§9 的 S4、S5、S11；DESIGN §8 的 Algorithm 1、`RANK` 與測試規格第 1～8、16 項（D1～D8、D16）。
- **CON-1、CON-2 的程式與紀錄**（只讀、只匯入）：`src/moto_copilot/plan/`；`worklog/issue-28.md`、`worklog/issue-29.md`；`decision-20261120-issue29-qda.md`（含 §7 QDA-29-03）。採用的教訓：錯誤訊息與例外 `args` 不回顯輸入值（R1-28-01、DD-CON-2）；時間比較不得失去小數秒或截斷（R1-29-01）；整數欄位不接受 `float` 與 `bool`；公開函式不洩漏原始例外（R1-29-03）。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節（本 Ticket 是 H-4）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a042af25a5e995642.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: VAL-1 (#30)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a042af25a5e995642`，worklog 撰寫時的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 124 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.1）**：新增 `src/moto_copilot/validator/results.py`（RR-1、DD-VAL-4）、`rules.py`（R1-1、R1-2、R4-1）、`status.py`（ST-1～ST-6）；修改 `validator/__init__.py`（DD-VAL-1：匯出與模組說明）。新測試檔 `tests/test_validator_val1.py`；本 worklog。
- **排除（Ticket 6.1，未做）**：規則 2、5（VAL-2、VAL-3）；規則 3 的判定（W-VAL-R3；`make_rule_result` 可以用規則 3 的代碼建立結果，但本 Ticket 不判定規則 3）；候選的產生、迴圈與結果的組裝（SPEC-PLN）；`sources/`。
- **沒有修改** `plan/`、`validator/rule3.py`、`contracts/`、`ingest/`、`pace/`、`experiments/`、既有測試（含 `tests/test_rule3.py`、`test_plan_con1.py`、`test_plan_con2.py`；新測試只匯入後兩者的輔助函式）。FM-6 的 16 個檔與分析計畫檔沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀 `plan/` 的 `tables.py`、`texts.py`、`display.py`、`validate.py`（V-4、V-11、V-12、V-15 與 `_instant` 的精確比較）與 `__init__.py` 的匯出；讀 `validator/rule3.py` 與 `tests/test_rule3.py` 的靜態與 fresh interpreter 匯入檢查（見 D-1）。
3. 以 venv 的 Python 3.11.2 確認：`python -I` 下 `moto_copilot` 沒有安裝、`PYTHONPATH` 被忽略（D-13）；`import moto_copilot.plan` 會載入 `jsonschema`、`moto_copilot.contracts.{schemas,validate}` 與 `urllib.parse`，不載入 `http`、`socket`、`ssl` 或 `urllib.request`。
4. 實作三個模組並修改 `__init__.py`（第 5 節）。
5. 寫 `tests/test_validator_val1.py`（第 7 節 E-2）。
6. 暫時性的 mutation checks（第 7 節），每一項以原始位元組還原，結束後以 `sha256sum -c` 核對。第一輪有 4 項存活，補強測試後全部 KILLED（見 mutation 一節）。
7. Full pytest；commit（只在本機，沒有 push）；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **`validator/__init__.py` 以模組層級的 `__getattr__` 延後載入** `results`、`rules`、`status`（第一次使用其中的名稱時才載入，之後放進模組的 globals）。原因：既有的 `tests/test_rule3.py::test_importing_rule3_loads_no_forbidden_or_third_party_module` 要求 `import moto_copilot.validator.rule3` 只載入標準函式庫與 `moto_copilot.validator`；在 `__init__.py` 直接匯入新模組會經由 `plan` 載入 `jsonschema` 與 `contracts`，使這個既有測試失敗，而既有測試不得修改。延後載入不使用 `importlib`（`from . import results, rules, status` 寫在函式內），`__all__` 列出全部公開名稱，`from moto_copilot.validator import *` 與 `dir()` 都正常 | DD-VAL-1「增加匯出」；SPEC-B1 CL-B1-6 第 1 項；第 6.0 節不修改既有測試 |
| D-2 | `make_rule_result` 的 `evidence_ids` 必須是 `list` 或 `tuple`（字串、bytes、集合、mapping 是 `TypeError`：順序必須是呼叫者給的），每一項是 `str`；**重複的 ID 是錯誤**（`ValueError`），不自動去重。回傳新的 `list` | RR-1「依給的順序、不重複」；fail closed（見 C-2） |
| D-3 | RR-1 的檢查順序：`rule_id` 必須是 `int`（`bool`、`float` 是 `TypeError`）→ 代碼在 TB-2（`plan.reason_code_entry`）→ `rule_id` 等於代碼的規則 → `reason` 是非空的 `str` → `evidence_ids` → UNKNOWN 時 `reason_class` 屬於 TB-2 允許的集合（`None` 也是錯誤），指引是 `plan.guidance`；PASS／FAIL 給了 `reason_class` 是錯誤（不默默丟掉）。最後 `plan.validate_rule_result`，有違反就拋出 `RuleResultInvalid`（`ValueError` 的子類別，帶違反訊息；違反訊息依 DD-CON-2 不含值）。欄位順序依 SPEC-001 4.6 | RR-1；DD-VAL-4；S4、S5 |
| D-4 | `judge_rule1` 的輸入一致性（全部在判定之前檢查，不論走哪一個分支）：`eta_status` 是 `ok` 或 `unknown`（契約 4）；`ok` ⇒ `eta_safe_end` 是有時區的 `datetime`、`eta_unknown_detail` 是 `None`；`unknown` ⇒ `eta_safe_end` 是 `None`、`eta_unknown_detail` 是非空的 `str`；`civil_dusk` 是 `None` ⇔ `dusk_unknown_class` 是 `SOURCE_ERROR` 或 `NO_SOURCE`（與 SPEC-PLN TL-1 相同；暮光終已知而給了分類也是錯誤）；`trip_type` 是 `one_way` 或 `round_trip`。所以「暮光終未知而沒有原因分類」在 ETA 未知時也是錯誤 | R1-1、R1-2；TL-1；EV-7 |
| D-5 | `time_limit` 回傳被選中的那個 `datetime`（`min(civil_dusk, latest_arrival)`，暮光終未知時 `latest_arrival`），ETA 未知時也照算（Candidate 的 `time_limit` 不可為空）。`time_margin_s` ＝ `timedelta` 的 `days × 86400 + seconds`：`timedelta` 正規化後 `seconds ∈ [0, 86400)`、`microseconds ∈ [0, 10⁶)`，所以這就是精確的 ⌊秒數⌋，負數也正確（−0.000001 秒 → −1）；不經過 `float` | R1-2；7.6；V-15 |
| D-6 | `reason` 以 `plan.texts.TX_REASON` 的模板與 DF-1（`fmt_time`，換成 `+08:00`、秒以下捨去）、DF-7（`fmt_date`）填值；`{deadline_label}` 取 TB-6 `DEADLINE_LABELS[trip_type]`；`R1_WITHIN_LIMIT` 的 `{time_limit}` 是 D-5 的 `time_limit`；`R1_ETA_UNKNOWN` 的細節原樣放入（由 SPEC-PLN EV-7 組成）。`plan/texts.py` 沒有修改 | 第 4.3 節；TB-6；DF-1、DF-7 |
| D-7 | `judge_rule4`：`source_available` 必須是 `bool`；`n_events` 是 `int`（不含 `bool`、`float`）且 ≥ 0；沒有來源時 `n_events` 必須是 0（TL-3：沒有來源時 `events` 是空的）、`evidence_ids` 必須是空清單；`plan_date` 是 `date` 或真實日期的 `YYYY-MM-DD` 字串（`datetime` 是錯誤），三個分支都檢查。沒有來源一律是 UNKNOWN `R4_NO_SOURCE`，沒有任何路徑在沒有來源時得到 PASS | R4-1；TL-3；H-4 判定第 3 項 |
| D-8 | `status.py` 中**每一個讀取候選 `plan_status` 的函式**（`rank_key`、`recommend`、`representative_failure`、`best_status`）都核對它等於由 `rule_results` 依 ST-1 推得的狀態（與 V-11 相同），標錯的候選是錯誤，不被排名、略過或計入。`fail_counts` 讀 `rule_results`，同樣要求規則 1～4 各一筆且每一筆通過 `validate_rule_result` | ST-1～ST-5；V-11；SVAL-AC3 |
| D-9 | **`rank_key` 的出發時間是精確的鍵**：`(狀態等級, (整秒的有時區 datetime, 去掉結尾 0 的小數位數字))`。SC-1 允許任意位數的小數秒，`datetime.fromisoformat` 只保留 6 位並截斷；只用 `datetime` 會讓第 7 位才不同的兩個候選變成「完全相同的 `rank_key`」而報錯，與 V-12 的精確比較不一致（SVAL-AC2）。整秒的部分仍以 `datetime` 解析（含不存在的日期時間的檢查）；`08:00:00.1` 與 `08:00:00.10` 是同一個時刻（平手，錯誤）。`INFEASIBLE` 的候選沒有 `rank_key`（ST-2 只定義兩個等級），要求它是錯誤 | ST-2「解析為 datetime」；R1-29-01；V-12（見 C-1） |
| D-10 | `recommend`：排除 `INFEASIBLE` 後，參與排名的候選之間 `rank_key` 完全相同是錯誤；同一時刻、不同狀態不是平手。`representative_failure`：有不是 `INFEASIBLE` 的候選是錯誤（ST-3 的前提「全部 INFEASIBLE」）；FAIL 規則數與出發時間都相同的兩個候選是錯誤（否則結果依輸入順序而定，違反 S11「和評估的順序無關」；同一輪的出發時間不重複，見 C-3）。FAIL 只數規則 1～4 的 `FAIL`，`UNKNOWN` 不算 | ST-2、ST-3；7.3、7.5；S11 |
| D-11 | `recommend`、`representative_failure` 回傳被選中候選的 **deep copy**；輸入的清單與 dict 不修改（測試核對） | DD-VAL-3「輸出是新的 dict／tuple」 |
| D-12 | `evaluation_record`：兩個計數是 `int`（不含 `bool`、`float`）且 ≥ 0，`evaluated ≤ total`；`failure` 是 `None` 時要求 `evaluated == total`、`completed = true`；否則 `failure` 必須是非空的 `str`，`completed = false`；`step_min` 取 TB-7 `CANDIDATE_STEP_MIN`（15）。**沒有**另外要求有 `failure` 時 `evaluated < total`（ST-6 與 V-3 都沒有寫） | ST-6；4.4；V-3 |
| D-13 | E-9 的子行程是 `sys.executable -I -c …`：`-I` 會忽略 `PYTHONPATH`，而本 repo 沒有把套件安裝進 venv（pytest 以 `pythonpath = ["src"]` 匯入），所以程式碼自己把 `src` 放進 `sys.path`；測試核對 `sys.flags.isolated == 1`。先做單純的 `import moto_copilot.validator`，再取用 `__all__` 的每一個名稱（使三個新模組都載入）與 `from … import *`，兩次都核對 `sys.modules`。「HTTP 模組」以 `http`（含 `http.client`）、`urllib.request`、`urllib3`、`requests`、`httpx`、`aiohttp`、`socket`、`ssl` 判定；`urllib.parse`（`jsonschema` 經 `plan` 載入，只解析字串）不算 | E-9；DD-VAL-2 |
| D-14 | 錯誤一律在 `except` 區塊之外拋出（`_departure`、`_plan_date` 先記下失敗再拋出），所以例外沒有 `__cause__` 或 `__context__`，不會經由例外鏈帶出原始例外的內容；`plan` 的 `fmt_time`、`fmt_date` 只在輸入已檢查過之後才呼叫 | DD-VAL-3；R1-29-03 的教訓 |
| D-15 | E-8：每一個測試中回傳的 RuleResult 都經過 `ok()`（`plan.validate_rule_result(rr) == []`）；另外以 `test_plan_con2.py` 的合成 PlanResult 為底，換上由 `judge_rule1`、`judge_rule4`、`make_rule_result`、`plan_status`、`recommend`、`best_status`、`evaluation_record`、`fail_counts`、`representative_failure` 產生的欄位，`plan`、`infeasible`、`evaluation_failed` 三種結果都通過 `plan.validate_plan_response`（含 V-4、V-5、V-11、V-12、V-15；SVAL-AC2）。FuelPlan 不由本 Ticket 產生（VAL-2），所以 E-8 的 FuelPlan 部分不適用 | E-8；SVAL-AC2 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/validator/results.py`（新增） | `make_rule_result`、`RuleResultInvalid`；內部的 `evidence_list` |
| `src/moto_copilot/validator/rules.py`（新增） | `judge_rule1`、`Rule1Outcome`、`judge_rule4` |
| `src/moto_copilot/validator/status.py`（新增） | `plan_status`、`rank_key`、`recommend`、`representative_failure`、`fail_counts`、`best_status`、`evaluation_record`；狀態常數 `FEASIBLE`、`CONDITIONAL`、`INFEASIBLE`、`NO_CANDIDATES` |
| `src/moto_copilot/validator/__init__.py`（修改） | 模組說明依現況改寫（DD-VAL-1）；延後載入的匯出（D-1）；`rule3` 的既有匯出不變 |
| `tests/test_validator_val1.py`（新增） | 第 7 節 E-2 |

Commit：`0d8ea9e`（`[Modify] – Add RuleResult construction, rules 1 and 4, plan status and ranking to the validator (VAL-1)`），只在本機，沒有 push。五個檔都是 LF（`grep -c $'\r'` 為 0）。

## 7. Verification

### E-1 pytest（subject `0d8ea9e` 的程式與測試；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（在 mutation 的最後一輪與還原核對之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
................................................................         [100%]
6184 passed in 124.94s (0:02:04)
```

本 Ticket 的測試檔單獨執行：`497 passed`。

### E-2 AC 對測試（全部 PASS；`tests/test_validator_val1.py`）

| AC | 內容 | 測試 |
| --- | --- | --- |
| (1) 五種結果 | 5.2 規則 1 的五個代碼 | `test_rule1_pass`、`test_rule1_fail_over_latest_arrival`、`test_rule1_fail_over_civil_dusk`、`test_rule1_unknown_dusk_unavailable[SOURCE_ERROR/NO_SOURCE]`、`test_rule1_unknown_eta`（3 例）、`test_rule1_every_code_is_reachable_and_valid` |
| (1) D8 | 暮光終未知、超過期限 → FAIL | `test_d8_unknown_dusk_and_over_latest_arrival_is_fail`（兩種分類） |
| (1) D16 | 來回：折返點在期限內、回到出發點超過 → FAIL，以終點 ETA 判定；期限名稱「最晚回到出發點時間」 | `test_d16_round_trip_is_judged_on_the_return_to_the_start` |
| (1) 等於 | 等於期限、等於暮光終、兩者都等於 → PASS；多 1 微秒 → FAIL；超過兩者時先報期限；暮光終未知而等於期限 → UNKNOWN | `test_rule1_boundaries`（6 例）、`test_rule1_equal_to_latest_arrival_with_unknown_dusk_is_unknown_not_pass_or_fail` |
| (1) 分類 | 暮光終未知而沒有（或不允許的）分類是錯誤，ETA 未知時也是；暮光終已知而給了分類是錯誤 | `test_unknown_dusk_without_an_allowed_class_is_an_error`（6 例）、`…_even_when_the_eta_is_unknown`、`test_known_dusk_with_a_class_is_an_error` |
| (1) R1-2 | ⌊秒數⌋ 含 1 秒以下的捨去（0.000001、1.5、3599.999999、−0.000001、−0.5、−1、−1.000001 秒、兩天、以暮光終為限）；其他時區得到同一時刻；沒有時區或不是 `datetime` 是錯誤；ETA 未知時 `None` | `test_r1_2_time_margin_is_the_exact_floor`（9 例）、`test_r1_2_other_timezones_give_the_same_instants`、`test_r1_2_a_time_without_timezone_is_an_error`（3 例）、`test_rule1_times_must_be_datetimes`（9 例）、`test_rule1_unknown_eta` |
| (1) 其他 | 不合格的輸入、自我核對、輸入不變 | `test_rule1_malformed_input_is_an_error`（16 例）、`test_rule1_bad_evidence_id_fails_the_self_check`、`test_rule1_does_not_change_its_inputs_and_returns_new_lists` |
| (2) 規則 4 | 三種結果；沒有來源不是 PASS；沒有來源而有 `evidence_ids` 是錯誤；沒有來源而有事件是錯誤；不合格輸入 | `test_rule4_pass_with_a_source_and_no_event`、`test_rule4_fail_with_events`（1、3）、`test_rule4_unknown_without_a_source_is_not_pass`、`test_rule4_no_source_with_evidence_is_an_error`（list、tuple）、`test_rule4_no_source_with_events_is_an_error`、`test_rule4_malformed_input_is_an_error`（14 例）、`test_rule4_plan_date_as_a_string` |
| (3) RR-1 S4、S5 | TB-2 的 21 個代碼、22 個 (代碼, 分類) 組合：UNKNOWN 有分類與 5.3 逐字相同的指引，PASS／FAIL 兩者是 `null` | `test_the_table_has_21_codes`、`test_s4_s5_every_code_and_class`（22 例） |
| (3) 錯誤 | 不在 TB-2 的代碼（含 `R3_AREA_UNMAPPED`）；規則不符；`rule_id` 型別；與代碼不符的分類（13 例，關掉 DD-VAL-4 的自我核對之後仍由 RR-1 本身拒絕）；`reason`；`evidence_ids` | `test_a_code_not_in_tb2_is_an_error`（7 例）、`test_a_rule_that_is_not_the_codes_rule_is_an_error`（3 例）、`test_rule_id_must_be_an_int`（4 例）、`test_a_reason_class_that_does_not_fit_the_code_is_an_error`（13 例）、`test_reason_must_be_a_non_empty_str`、`test_evidence_ids_must_be_an_ordered_list_without_repeats`（7 例）、`test_evidence_ids_keep_the_given_order_in_a_new_list` |
| (3) DD-VAL-4 | 自我核對擋下 V-9 與 evidence ID 樣式；每一次都呼叫 | `test_dd_val_4_the_self_check_rejects`（3 例）、`test_dd_val_4_the_self_check_is_always_called` |
| (4) ST-1 | 3⁴ ＝ 81 種組合（含反序）；D7（規則 3 UNKNOWN＋規則 1、2、4 之一 FAIL → INFEASIBLE；另一例以 `judge_rule1` 的 FAIL）；少一條、重複、規則 5、空清單是錯誤；不通過 `validate_rule_result` 的結果是錯誤 | `test_st1_every_combination`（81 例）、`test_d7_rule3_unknown_and_another_fail_is_infeasible`（3 例）、`test_d7_with_the_rule_1_judgement`、`test_st1_missing_or_repeated_rules_are_an_error`（6 例）、`test_st1_a_result_that_does_not_pass_the_checks_is_an_error`、`test_st1_wrong_types_are_an_error`（5 例） |
| (5) ST-2 | D1～D5；D6：5 個候選的 120 種順序都選到同一個；`rank_key` 的等級；平手是錯誤；同時刻不同狀態不是平手；第 7 位小數；與 V-12 一致；出發時間的格式；標錯的候選；回傳 copy | `test_rank_key_levels`、`test_d1_…`、`test_d2_…`、`test_d3_…`（含列出 UNKNOWN 的規則與指引）、`test_d4_…`（以 `judge_rule1` 的 FAIL）、`test_d5_…`、`test_d6_the_order_does_not_change_the_choice`（120 例）、`test_st2_same_rank_key_is_an_error`、`test_st2_same_departure_different_status_is_not_a_tie`、`test_st2_fractions_beyond_microseconds_are_kept`、`test_st2_agrees_with_v12_on_fractions`、`test_st2_departure_must_be_a_real_sc1_string`（10 例）、`test_a_mislabelled_candidate_is_an_error_everywhere`（5 例）、`test_st2_returns_a_copy_and_leaves_the_input_alone`、`test_st_functions_reject_wrong_containers`（5 例） |
| (6) ST-3 | S11：FAIL 最少；平手取最晚；4 個候選的 24 種順序都選到同一個；UNKNOWN 不算 FAIL；沒有候選 → `None`；非 INFEASIBLE 是錯誤；完全平手是錯誤；回傳 copy | `test_s11_fewest_fail_rules_first`、`test_s11_tie_takes_the_latest`、`test_s11_the_order_does_not_change_the_choice`（24 例）、`test_st3_unknown_rules_do_not_count_as_fail`、`test_st3_no_candidates_is_none`、`test_st3_a_candidate_that_is_not_infeasible_is_an_error`（2 例）、`test_st3_a_full_tie_is_an_error`、`test_st3_returns_a_copy` |
| (7) ST-4 | 3 例（空、混合、沒有 FAIL）＋不合格的 `rule_results` | `test_st4_fail_counts`、`test_st4_counts_need_well_formed_rule_results` |
| (7) ST-5 | 5 例（`NO_CANDIDATES`、INFEASIBLE、CONDITIONAL、FEASIBLE 兩例） | `test_st5_best_status` |
| (7) ST-6 | 5 個合格例（通過 `plan.schema.EVALUATION`）、11 個錯誤例；嵌在 `evaluation_failed` 結果中通過 V-2、V-3 | `test_st6_evaluation_record`、`test_st6_malformed_input_is_an_error`、`test_st6_in_an_evaluation_failed_result_passes_v2_v3` |
| (8) E-8 | 每一個回傳的 RuleResult 通過 `validate_rule_result`（`ok()`）；`plan`、`infeasible` 結果以 VAL-1 的輸出組成，通過 `validate_plan_response`；ST-1 與 V-11 一致 | 上列全部；`test_e8_sval_ac2_a_plan_result_built_with_val1_passes_validation`、`test_e8_sval_ac2_an_infeasible_result_built_with_val1_passes_validation`、`test_sval_ac2_st1_agrees_with_v11` |
| (8) E-9 | AST：四個檔只匯入標準函式庫、`moto_copilot.plan`、`moto_copilot.validator`，沒有開檔、`print`、`logging`；檢查器自測；`python -I` 子行程；`rule3` 單獨匯入仍不載入 `plan` 或 `jsonschema` | `test_the_import_checker_catches_what_it_must`、`test_e9_ast_val1_modules_import_only_what_dd_val_2_allows`（4 例）、`test_e9_val1_modules_exist_and_rule3_is_still_standard_library_only`、`test_e9_fresh_isolated_interpreter_loads_nothing_forbidden`、`test_rule3_import_alone_still_loads_no_plan_module`、`test_package_exports` |
| DD-VAL-3 | 21 種錯誤以 sentinel（`SENTINEL7731`、`7731`、`07:31`、座標樣式 `24.7731, 120.7731`、`/home/SENTINEL7731`）觸發，訊息、`args`、`repr` 都不含它們，而且沒有例外鏈 | `test_errors_do_not_echo_input_values`（21 例） |
| E-7 | 四個模組與測試檔的禁用詞掃描（CON-1 的掃描器） | `test_e7_wording`（4 例）、`test_e7_this_test_file_wording` |

### E-3 合成資料

測試只用合成的值：合成日 2026-11-21 的整點與分鐘時間、`test_plan_con2.py` 的合成 PlanResult（`RS-0a1b2c3d4e` 等代號、「合成出發錨點」等名稱）、合成的配速細節文字。符合座標對樣式的字串只有 V-9 的 sentinel「24.1234, 120.5678」「24.7731, 120.7731」，不對應任何真實位置的指定。沒有讀 `data/`、任何 GPX、保留行程或 `.env`；測試讀取的檔案只有 `src/moto_copilot/validator/*.py`、本測試檔與 `test_plan_con1.py` 既有的 SPEC-001 讀取。

### E-4 沒有網路請求，沒有 LLM 呼叫

新模組沒有網路程式（E-9 的 AST 與子行程）。測試唯一的子程序是本機的 `python -I -c …`。沒有建立 Anthropic client，沒有 API 支出。

### E-5 既有檔案與「不得修改」的路徑

```text
$ git diff --stat 978fe70..0d8ea9e
 .../records/run/run-20261120-oc1-run4.md           |    3 +-
 src/moto_copilot/validator/__init__.py             |   60 +-
 src/moto_copilot/validator/results.py              |  107 ++
 src/moto_copilot/validator/rules.py                |  180 ++++
 src/moto_copilot/validator/status.py               |  244 +++++
 tests/test_validator_val1.py                       | 1120 ++++++++++++++++++++
 6 files changed, 1708 insertions(+), 6 deletions(-)

$ git diff --name-only 978fe70..0d8ea9e -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）
```

run record 的 3 行是 Orchestrator 在派工之後的 record-only commit `0728af4`，不是本 Ticket 的變更。另以 `git diff --name-only 978fe70..0d8ea9e -- src/moto_copilot/plan src/moto_copilot/validator/rule3.py src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py tests/test_rule3.py tests/test_plan_con1.py tests/test_plan_con2.py ANALYSIS_PLAN.md docs/requirement` 核對：空。`git diff --name-status`：`validator/__init__.py` 是 `M`（範圍內），三個模組與測試檔是 `A`。`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`*.key`、`data/raw/`、`data/private/`、`data/bmw/`。staged 清單在 commit 前核對過，只有上述五個檔，沒有 `.env`、GPX、`data/` 或 `docs/review/ui-delta-review-20261120.zip`。`git ls-files --eol`：五個檔都是 `i/lf w/lf`。

### E-6 高風險類別的 self-verification（H-4；高風險 record §5 的清單；不是 audit）

- **三值判定、缺漏不補值。** 規則 1：ETA 未知 → UNKNOWN（`time_margin_s` 是 `None`，不是 0）；暮光終未知 → UNKNOWN，除非已超過期限（FAIL 先於 UNKNOWN，D8）；暮光終未知而沒有分類是錯誤，不預設分類。規則 4：沒有來源一律 UNKNOWN，不預設 PASS；沒有來源而有證據或事件是錯誤。每一條缺漏的路徑都有測試（E-2 AC(1)、(2)）；mutation M9、M13、M14、M15、M46、M49 被抓到。
- **期限與邊界。** `≤` 是 PASS、多 1 微秒是 FAIL（M7、M8）；`time_margin_s` 精確 floor（M10、M11）；`time_limit` 取兩者較早（M12）；來回行程的期限名稱（M45）。
- **計畫狀態。** 81 種組合；FAIL 先於 UNKNOWN（M19）；少一條、重複、規則 5、不合格的 RuleResult 都是錯誤（M20～M22）。
- **排序。** INFEASIBLE 不參與（`rank_key` 拒絕它，M24）；FEASIBLE 高於 CONDITIONAL（M23）；取最晚（M25）；與順序無關（D6 的 120 種順序）；平手是錯誤（M28）；小數秒不截斷（M26、M27、M50）；標錯狀態的候選是錯誤（M31、M32）。代表性失敗候選（M29、M30）、FAIL 計數（M33）、最佳狀態（M34、M35）、評估紀錄的完整性（M36～M40）。
- **Planner 不能改寫狀態。** 本 Ticket 的函式只讀 RuleResult 與候選的結構化欄位，沒有任何文字輸入會改變結果（`reason` 與 `eta_unknown_detail` 只進文字）；`plan_status` 由 `rule_results` 推得，候選上的 `plan_status` 與它不一致時是錯誤（D-8）。規則 5 與輸出關卡不在本 Ticket（VAL-3、SPEC-PLN）。
- **匯入限制（AB-7）。** AST 與 `python -I` 子行程（M41、M42）；`rule3` 的 CL-B1-6 檢查不受影響。
- H-1、H-2、H-3 不是 Ticket 標示的類別。本變更沒有憑證、付費呼叫、外部端點、檔案讀寫或位置資料（判定依高風險 record 3.1～3.3，沒有一項符合）；以最終 diff 重新判定，結論相同。

### Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val1.py`（與只執行指定項目的 `mutate_val1_sel.py`）執行：每一項只改 `validator/` 的一個檔（M24 改同一檔的兩處），執行 `pytest -x tests/test_validator_val1.py tests/test_rule3.py`，再以原始位元組還原；結束後 `sha256sum -c` 確認五個 `validator/*.py` 與測試檔都與 mutation 前相同（全部 `OK`）。

第一輪 50 項中 **M1、M2、M5、M44 存活**：M1、M2、M5 被 DD-VAL-4 的自我核對（`RuleResultInvalid` 也是 `ValueError`）擋下，所以 RR-1 本身的檢查沒有被測試單獨證明；M44（在 `except` 內拋出，留下例外鏈）的鏈中只有 `fromisoformat` 不含值的訊息。補強：新增 `no_backstop` fixture（關掉自我核對），兩個 RR-1 測試改為斷言例外不是 `RuleResultInvalid`；sentinel 測試另斷言沒有 `__cause__`／`__context__`。補強後在最終的測試檔上重跑全部 50 項：

| # | Mutation | 抓到的測試（第一個失敗） |
| --- | --- | --- |
| M1 | RR-1：不檢查分類是否在 TB-2 允許的集合 | `test_a_reason_class_that_does_not_fit_the_code_is_an_error[R1_DUSK_UNAVAILABLE-…]`（第一輪存活，補強後 KILLED） |
| M2 | RR-1：PASS／FAIL 接受分類 | 同上 `[R1_WITHIN_LIMIT-NO_SOURCE]`（第一輪存活，補強後 KILLED） |
| M3 | DD-VAL-4：不呼叫自我核對的結果 | `test_rule1_bad_evidence_id_fails_the_self_check` |
| M4 | 允許重複的 evidence ID | `test_rule1_malformed_input_is_an_error[overrides13]` |
| M5 | 不檢查 `rule_id` 是代碼的規則 | `test_a_rule_that_is_not_the_codes_rule_is_an_error[2-R1_WITHIN_LIMIT]`（第一輪存活，補強後 KILLED） |
| M6 | `rule_id` 接受 `bool` | `test_rule_id_must_be_an_int[True]` |
| M7 | 規則 1：等於期限算 FAIL（`>=`） | `test_rule1_boundaries[…R1_WITHIN_LIMIT]` |
| M8 | 規則 1：等於暮光終算 FAIL | `test_rule1_boundaries[…R1_WITHIN_LIMIT]` |
| M9 | 暮光終未知時不判超過期限（D8） | `test_d8_unknown_dusk_and_over_latest_arrival_is_fail[SOURCE_ERROR]` |
| M10 | 餘裕以四捨五入計算 | `test_r1_2_time_margin_is_the_exact_floor[…-1]` |
| M11 | 餘裕以 `int()`（向 0 截斷） | `test_r1_2_time_margin_is_the_exact_floor[…--1]` |
| M12 | `time_limit` 不看暮光終 | `test_rule1_fail_over_civil_dusk` |
| M13 | 暮光終未知不要求分類 | `test_unknown_dusk_without_a_class_is_an_error_even_when_the_eta_is_unknown` |
| M14 | 規則 4：沒有來源也走「有來源」的分支（→ PASS） | `test_rule4_unknown_without_a_source_is_not_pass` |
| M15 | 規則 4：沒有來源允許 evidence | `test_rule4_no_source_with_evidence_is_an_error[evidence0]` |
| M16 | 規則 4：1 筆事件不算 FAIL | `test_rule4_fail_with_events[1]` |
| M17 | 接受沒有時區的時間 | `test_r1_2_a_time_without_timezone_is_an_error[latest_arrival]` |
| M18 | ETA 未知時接受 `eta_safe_end` | `test_rule1_malformed_input_is_an_error[overrides6]` |
| M19 | ST-1：UNKNOWN 先於 FAIL | `test_st1_every_combination[PASS-PASS-FAIL-UNKNOWN]` |
| M20 | ST-1：允許重複的規則 | `test_st1_missing_or_repeated_rules_are_an_error[<lambda>2]` |
| M21 | ST-1：允許規則 5 | `test_st1_missing_or_repeated_rules_are_an_error[<lambda>4]` |
| M22 | ST-1：不以 `validate_rule_result` 核對 | `test_st1_a_result_that_does_not_pass_the_checks_is_an_error` |
| M23 | FEASIBLE 與 CONDITIONAL 同等級 | `test_rank_key_levels` |
| M24 | INFEASIBLE 也參與排名（等級 0） | `test_rank_key_levels` |
| M25 | 取最早而不是最晚 | `test_d1_two_feasible_take_the_later` |
| M26 | 出發時間的小數截斷到 6 位 | `test_st2_fractions_beyond_microseconds_are_kept` |
| M27 | 小數位不去掉結尾的 0 | `test_st2_same_rank_key_is_an_error` |
| M28 | 允許相同的 `rank_key` | `test_st2_same_rank_key_is_an_error` |
| M29 | ST-3：取 FAIL 最多 | `test_s11_fewest_fail_rules_first` |
| M30 | ST-3：平手取最早 | `test_s11_tie_takes_the_latest` |
| M31 | ST-3：允許非 INFEASIBLE 的候選 | `test_a_mislabelled_candidate_is_an_error_everywhere[CONDITIONAL]` |
| M32 | 不核對 `plan_status` 與 `rule_results` | `test_a_mislabelled_candidate_is_an_error_everywhere[CONDITIONAL]` |
| M33 | ST-4：UNKNOWN 也算 FAIL | `test_st4_fail_counts` |
| M34 | ST-5：沒有候選回傳 INFEASIBLE | `test_st5_best_status[pool0-NO_CANDIDATES]` |
| M35 | ST-5：取最低的狀態 | `test_st5_best_status[pool2-CONDITIONAL]` |
| M36 | ST-6：完成時不要求兩個計數相等 | `test_st6_malformed_input_is_an_error[args0-ValueError]` |
| M37 | ST-6：`step_min` 是 30 | `test_st6_evaluation_record[5-5-None-True]` |
| M38 | ST-6：有 failure 仍 `completed = true` | `test_st6_evaluation_record[5-2-…-False]` |
| M39 | ST-6：允許 `evaluated > total` | `test_st6_malformed_input_is_an_error[args2-ValueError]` |
| M40 | ST-6：計數接受 `bool` | `test_st6_malformed_input_is_an_error[args5-TypeError]` |
| M41 | `__init__.py` 直接匯入 `status`（不延後） | `test_rule3_import_alone_still_loads_no_plan_module`（`tests/test_rule3.py` 的 runtime 檢查也會失敗） |
| M42 | `rules.py` 匯入 `http.client` | `test_e9_ast_val1_modules_import_only_what_dd_val_2_allows[rules.py]` |
| M43 | RR-1 的訊息回顯分類 | `test_errors_do_not_echo_input_values[case01]` |
| M44 | 在 `except` 內拋出（留下例外鏈） | `test_errors_do_not_echo_input_values[case15]`（第一輪存活，補強後 KILLED） |
| M45 | 期限名稱固定為單向 | `test_d16_round_trip_is_judged_on_the_return_to_the_start` |
| M46 | ETA 未知時餘裕是 0 | `test_rule1_unknown_eta[dusk0-None]` |
| M47 | `__getattr__` 的訊息回顯名稱 | `test_errors_do_not_echo_input_values[case20]` |
| M48 | `evidence_ids` 接受集合與 mapping | `test_rule1_malformed_input_is_an_error[overrides15]` |
| M49 | 暮光終未知且在期限內判為 PASS | `test_rule1_unknown_dusk_unavailable[SOURCE_ERROR]` |
| M50 | `rank_key` 只用整秒 | `test_st2_fractions_beyond_microseconds_are_kept` |

最後一輪：**50 項全部 KILLED**，還原後 `sha256sum -c` 全部 `OK`；之後的 full pytest 即 E-1。

### E-7 用語

程式、例外訊息、測試與本 worklog 沒有把保守估計稱為 P90 或任何百分位數（`rules.py` 的模組說明寫明它不是分位數），沒有把降雨機率 ≥70% 的提醒寫成官方警特報，沒有宣稱個人配速比 Google Maps 或一般導航準，沒有把折返判斷或任何門檻寫成已驗證，沒有宣稱檔案只留在使用者的電腦上；合成資料的測試結果沒有寫成產品表現。測試以 CON-1 的禁用詞掃描器掃描四個模組與測試檔。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | ST-2 寫「`departure_time` …比較前先解析為 `datetime`」。本實作的 `rank_key` 第二個元素是 `(整秒的 datetime, 小數位數字)`，不是單一的 `datetime`（D-9），因為 `datetime` 只保留 6 位小數，會與 V-12 的精確比較不一致（R1-29-01）。排序與 V-12 相同；若 DA 要求 `rank_key` 的形狀就是 `(int, datetime)`，需要同時決定超過 6 位小數的處理（拒絕或截斷） | Design Authority（確認或改寫 ST-2 的形狀） |
| C-2 | RR-1「`evidence_ids` 依給的順序、不重複」解讀為「重複是錯誤」（D-2），不是自動去重。SPEC-PLN EV-6 的 `evidence_ids` 本來就不重複，兩種解讀對合格的呼叫者結果相同 | Design Authority（只在要改為去重時） |
| C-3 | 兩個情形的錯誤是 ST-2／ST-3 沒有逐字寫的 fail closed：`representative_failure` 的完全平手（FAIL 數與出發時間都相同）、各函式對標錯 `plan_status` 的候選（D-8、D-10）。同一輪的出發時間不重複（ST-2）、`plan_status` 由 ST-1 產生，所以合格的 SPEC-PLN 呼叫不會遇到 | Design Authority（只在有爭議時） |
| C-4 | DF-1 捨去秒，所以超過期限不到一分鐘時 `reason` 會寫成「保守抵達時間 17:00 晚於最晚抵達終點時間 17:00。」判定正確（以完整的時間比較），只是顯示的分鐘相同 | Design Authority（文字是否需要補充；G-APP 知悉） |
| C-5 | `validator/__init__.py` 延後載入新模組（D-1）。VAL-2、VAL-3 新增的 `rule2`、`rule5` 若要匯出，必須加入 `_LAZY`，不能在 `__init__.py` 直接匯入，否則 `tests/test_rule3.py` 的 CL-B1-6 runtime 檢查會失敗 | Orchestrator（VAL-2、VAL-3 派工時告知） |
| C-6 | `judge_rule1` 只判定它拿到的 `eta_safe_end`；D16 的正確性依賴呼叫者給「終點」（最後一段）的保守估計（4.5；SPEC-PLN EV-6）。PLN-3 的整合測試應證明這一點 | Orchestrator（PLN-3 派工時告知） |
| C-7 | `status.py` 的函式要求完整的 SPEC-001 4.5 候選（含 `rule_results`），只有 `plan_status` 與 `departure_time` 的 dict 會被拒絕（D-8） | Orchestrator（PLN-3、PLN-4 派工時告知） |

## 9. Audit status

Formal：每張 Ticket 的 independent audit 必要（Bindings 第 5 節；高風險類別 H-4，R1 依高風險 record §5 的 H-4 最低核對範圍）。**尚未進行**；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- Independent audit（R1）與其後的 disposition：Orchestrator。
- Ticket closure：Orchestrator 依 orch-default §7。SPEC-VAL 的 Spec Integration Audit 在 VAL-1～VAL-3 結案後。
- 沒有未完成的必要實作或驗證。沒有 push、沒有 PR（RB-1）。

## 11. R1 independent audit 與結案

本節依 dispatcher（Orchestrator）記錄的 audit evidence 轉錄（run record `run-20261120-oc1-run4.md` 的事件 19、20）；Executor 另以 `sha256sum` 與 `git log` 核對了 R1 record 與 DA record 的雜湊與 commit。本節之前的各節維持原文。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex `gpt-6.1-sol`／`high`，worktree `cx30r1`（detached `5633e86`，BASE `0728af4`），thread `01a1f9c4-1261-7913-9160-8477d7004f0c`，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)} 相符（事件 19）。Record `docs/governance/records/audit/issue-30-c1-r1.md`（commit `b5c6778`，SHA-256 `e16c4ee17f1e97dc0d3876118253dc1c024ef7217cf5f22b54ad7a2721a5ded5`，本 Executor 重算相同）。Verdict：**PASS**——沒有 blocking 或 non-blocking finding；C-2～C-7 判為在契約內；routing signal QDA-30-01（C-1）交 DA。R1 PASS，依治理不需要 R2 |
| DA 裁決 | QDA-30-01：`docs/governance/records/decisions/decision-20261121-issue30-qda.md`（SHA-256 `c6b97c47c95f7594989c0361229cdda4eebee34c50b37f014378effabe88cec3`，本 Executor 重算相同）與 `derivation-spec-val.md` §13 CL-VAL-1，commit `a48ea12`（事件 20）。ST-2 的「先解析為 `datetime`」是依時刻比較的語義，不是公開型別的要求；目前的 `rank_key` 在契約內，產物不需要修改；`rank_key` 只供比較 |
| Executor binding | Dispatcher 核對本 Executor（agentId `a042af25a5e995642`）的全程：(`claude-opus-5-5`, `high`) 125 則，集合只有 1 個元素，**符合**（事件 19）。第 2 節的 124 則是 worklog commit 前的自我觀測。Executor 是 Claude、Reviewer 是 Codex，但本專案不宣告 diversity 關係（Bindings 第 5 節），不主張 model diversity |

### 11.1 Concerns 的 closure

| 項目 | Disposition | Owner |
| --- | --- | --- |
| C-1（`rank_key` 的時間元素形狀） | **結案**：依 QDA-30-01（CL-VAL-1），現在的 `(整秒的有時區 datetime, 去掉結尾 0 的小數位數字)` 合乎契約；`status.py`、測試與 D-9 都不需要修改 | Design Authority（已裁決） |
| C-2（重複的 evidence ID 是錯誤） | 契約內的 HOW（R1 §7；DA record §4 同意），不需要修改；只有日後要改為自動去重時才需新的契約 | Design Authority（只在要改時） |
| C-3（完全平手、標錯 `plan_status` 是錯誤） | 契約內（R1 §7：S11 要求順序無關，標錯狀態違反 ST-1／V-11），不需要修改 | Design Authority（只在有爭議時） |
| C-4（DF-1 捨去秒造成相同的分鐘顯示） | 契約內的已知顯示結果，判定用完整時刻，維持現狀 | Design Authority（文字契約，若要改善）；G-APP 知悉 |
| C-5（`validator/__init__.py` 延後載入） | 契約內的整合注意事項；VAL-2、VAL-3 的新匯出必須加入 `_LAZY` | Orchestrator（VAL-2、VAL-3 派工時傳遞） |
| C-6（`eta_safe_end` 必須是終點的保守估計） | 契約內的責任分工（SPEC-001 4.5、SPEC-PLN EV-6）；由 PLN-3 的整合測試核對接線 | Orchestrator／PLN-3 Executor |
| C-7（status 函式需要完整的候選，含 `rule_results`） | 契約內（SPEC-VAL §4.4：候選是 SPEC-001 4.5 的 dict）；R1 另註明它不是完整的 Candidate validator | Orchestrator（PLN-3、PLN-4 派工時傳遞） |

### 11.2 R1 的 NOT VERIFIED／NOT RUN（R1 record 第 8 節）

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-30-01 | 本次 R1 的 runtime binding 在受審 snapshot 尚無事件 | dispatcher／Orchestrator：**已補齊**（run record 事件 19：Codex `turn_context` 相符、record SHA-256 原樣複製後相同） |
| NV-30-02 | #30 Executor 完成後的全程 binding 核對 | dispatcher／Orchestrator：**已補齊**（事件 19：125 則，符合） |
| NV-30-03 | 真實騎乘、暮光終、路況來源上的產品效果 NOT VERIFIED | acceptor（RB-7；外部憑證與費用另依 RB-3／RB-4）：仍未授權，也不是本合成資料 Ticket 的必要輸入；維持 NOT VERIFIED |
| NR-30-01 | 50 項 mutation checks 沒有由 Reviewer 重做（腳本在 Executor 的 scratchpad，派工為唯讀） | Executor：它是 self-verification 的原始 evidence（第 7 節），不是新增的 gate；R1 以自己的 full pytest、source 閱讀與 P1～P8 判定，不需要補驗 |

### 11.3 交給之後 Ticket 的 tracked items

| ID | Ticket | 要求（摘要；全文以來源 record 為準） |
| --- | --- | --- |
| C-5 | VAL-2、VAL-3 | `rule2`、`rule5` 的匯出加入 `validator/__init__.py` 的 `_LAZY`，不在 `__init__.py` 直接匯入（否則 `tests/test_rule3.py` 的 CL-B1-6 runtime 檢查失敗） |
| C-6 | PLN-3 | `judge_rule1` 的 `eta_safe_end` 取 ETA 最後一段的 `eta_safe`（EV-6）；整合測試證明來回行程以回到出發點判定（D16） |
| C-7 | PLN-3、PLN-4 | 呼叫 `status.py` 的函式時傳入完整的 SPEC-001 4.5 候選（含 `rule_results`） |
| R-30-PLN3-1 | PLN-3 | 推薦候選只用 `validator.recommend`；排序只比較 `rank_key` 的回傳值，不拆開或重新組成它；`plan_id` 由候選的出發 `datetime` 產生（DA record 第 3 節） |
| R-30-PLN4-1 | PLN-4 | `best_status`、`found` 與 RP-1 的結束只用 `validator.best_status`、`recommend`，不自行實作排序 |
| R-30-PLN6-1 | PLN-6 | `representative` 只用 `validator.representative_failure`；固定模板中的出發時間以 DF-1 由 `departure_time` 格式化，不由 `rank_key` 取得 |

### 11.4 結案

- Issue #30（VAL-1）完成：R1 PASS，沒有 blocking 或 non-blocking finding；唯一的 routing signal QDA-30-01 已由 DA 裁決，產物不需要修改。Ticket closure 的判定由 Orchestrator 依 orch-default §7 進行。
- 最終 audit subject：`5633e86`（實作 `0d8ea9e`）；之後只有 record-only 的變更（`0fc1bc8` run record、`b5c6778` R1 record、`a48ea12` DA record 與 CL-VAL-1，以及本節）。本節寫入前的 HEAD 是 `a48ea12`；本節在另一個 record-only commit。
- 沒有 push。
