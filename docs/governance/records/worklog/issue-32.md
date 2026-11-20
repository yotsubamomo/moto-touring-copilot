# Worklog — Issue #32（SPEC-VAL VAL-3）規則 5：顯示文字的可追溯檢查（`src/moto_copilot/validator/rule5.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #32（SPEC-VAL VAL-3），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 7 節 E-2），full pytest 全數通過（E-1），55 項 mutation 中 54 項 KILLED、1 項判為 equivalent（第 7 節）。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `5c86cbc`（派工時的 HEAD）。派工之後 Orchestrator 另有 record-only commit `1e5be0c`（run record）；實作 commit `97250a8` 在它之後。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #32 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-val-3-body.md`）以 `sha256sum` 重算為 `e89d8c96fe0e904f580085d164135ee57e607d09bcd9bdfd930e6f0022fb1efe`，等於派工內容的值；內文是 `derivation-spec-val.md` 第 6.0、6.3 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-VAL v1（`docs/governance/records/decisions/derivation-spec-val.md`）全文，特別是 DD-VAL-1～4、RR-1、第 4.3 節 TX-REASON（`R5_TRACEABLE`、`R5_UNTRACEABLE`）、第 4.7 節 R5-1～R5-6、第 6.0、6.3 節、第 8 節（SVAL-AC1～5）、第 13 節 CL-VAL-1。
- **SPEC-CON**（`derivation-spec-con.md`）：第 6.0 節的禁令與 E-1～E-7；TB-2、TX-EXPL（S1、S2a、S2b、S3、S3r、S4、S5）、TX-CPLABEL、DF-1～DF-7、SC-1、SC-2（Candidate、FuelPlan、RouteSummary、Explanation、Rule5Attempt）、SC-6、V-4、V-9、V-14；第 13 節 CL-CON-1、CL-CON-2。
- **上位文字**：SPEC-001 4.5、4.7、4.10（Rule5Attempt）、4.12、5.2、5.4（設定值與道路寫法）、7.7（規則 5 的關卡與兩步檢查）、§9 的 S20；SPEC-PLN AS-3、AS-4（呼叫端，只讀）。
- **既有程式與紀錄**（只讀、只匯入）：`src/moto_copilot/plan/`；`validator/results.py`、`rules.py`、`status.py`、`rule2.py`、`rule3.py`；`worklog/issue-28.md`～`issue-31.md`；`decision-20261120-issue29-qda.md`、`decision-20261121-issue30-qda.md`。採用的教訓：錯誤訊息與例外 `args` 不回顯輸入值、不留例外鏈（DD-CON-2、DD-VAL-3）；公開函式對不合格輸入 fail closed（#31 R1-31-01）；數值以 DF 的字串形式比對、不失精度；NFKC 一致地套用在文字與遮蔽名稱。
- **Tracked requirement C-5（#30）**：`rule5` 的四個公開名稱加入 `validator/__init__.py` 的 `_LAZY`，不直接匯入；`tests/test_rule3.py` 不修改並且通過（D-1、E-2 AC(8)、M44）。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節（本 Ticket 是 H-4，判定 3.4 第 2 項）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a7d080129d8e6cd46.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: VAL-3 (#32)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a7d080129d8e6cd46`，實作期間的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 80 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.3）**：新增 `src/moto_copilot/validator/rule5.py`（R5-1～R5-6）；修改 `validator/__init__.py`（DD-VAL-1：`Rule5Check`、`check_traceability`、`rule5_result`、`rule5_attempt` 的延後匯出與模組說明）。新測試檔 `tests/test_validator_rule5_val3.py`；本 worklog。
- **排除（Ticket 6.3，未做）**：固定模板的組成與附加順序（SPEC-PLN AS-3、AS-4；測試中的 `template()` 只是以 TX-EXPL 與 DF 組成的替身）；5.5 的固定句子（不由規則 5 檢查；S20 的數值部分屬 SPEC-PLN）；`mask_names` 的來源（詞彙表、出發錨點、路線目錄；SPEC-PLN AS-4 只接收）；`rule5_log` 的組裝與 `planner_text_status`（SPEC-PLN）。
- **沒有修改** `plan/`、`sources/`、`validator/rule3.py`、`results.py`、`rules.py`、`status.py`、`rule2.py`、`contracts/`、`ingest/`、`pace/`、`routing/`、`routes/`、`experiments/`、`ANALYSIS_PLAN.md`、既有測試（含 `tests/test_rule3.py`；新測試只匯入 `test_plan_con1.py`、`test_plan_con2.py`、`test_validator_val1.py` 的輔助函式）。沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。FM-6 的 16 個檔與分析計畫檔沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀 `plan/` 的 `display.py`（DF-1～DF-7 與它們的錯誤）、`texts.py`（TX-EXPL、TX-REASON、`checkpoint_label`）、`schema.py`（Candidate、FuelPlan、RouteSummary、Explanation、Rule5Attempt、`TEXT_ORIGINS`）、`validate.py`（V-4、V-9、V-14）；`validator/` 既有模組與 `__init__.py` 的延後載入；VAL-1、VAL-2 測試的 AST、子行程與 sentinel 檢查。以 venv 的 Python 3.11.2 探查：`fmt_time` 接受 7 位小數；`fmt_time("0001-01-01T00:00:00+08:00")` 拋出 `OverflowError`；DF-3～DF-6 對 `1e300` 拋出帶 `decimal.InvalidOperation` context 的 `ValueError`（所以本模組在呼叫外層另行包裝，D-9）。
3. 實作 `rule5.py` 並修改 `validator/__init__.py`（第 5、6 節）。
4. 寫 `tests/test_validator_rule5_val3.py`（第 7 節 E-2；55 個測試函式，參數化後 338 個測試）。
5. 暫時性的 mutation checks（第 7 節），每一項以原始位元組還原，結束後以 `sha256sum -c` 核對。第一輪 55 項中 M04、M33 存活；補強測試後 M04 KILLED，M33 判為 equivalent。
6. 實作 commit `97250a8`（只在本機，沒有 push）；在該 subject 上跑 full pytest；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。會影響邊界結果的解讀另列在第 8 節的 concerns，owner 是 Design Authority。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **延後匯出**：`_LAZY` 增加 `Rule5Check`、`check_traceability`、`rule5_result`、`rule5_attempt` → `rule5`；`__getattr__` 內的 `from . import results, rule2, rule5, rules, status`。`__init__.py` 的頂層只匯入 `rule3`。模組說明改為「規則 5 已建立，是樣式比對」 | DD-VAL-1；#30 C-5；SPEC-B1 CL-B1-6 第 1 項 |
| D-2 | **介面**：`check_traceability(text, *, candidate, route_summary, mask_names) -> Rule5Check(result, untraceable)`；`Rule5Check` 是 `NamedTuple`，`result` 是 `"PASS"`／`"FAIL"`，`untraceable` 是 `tuple[str, ...]`。`candidate` 是 SPEC-001 4.5 的 Candidate dict，`route_summary` 是 4.12 的 RouteSummary dict，`mask_names` 是 `list`／`tuple` 的 `str`（三者都是必填的 keyword 參數） | R5 的函式簽名 |
| D-3 | **R5-1 的值集合**：時間＝DF-1 的四個候選時間（`eta_*` 可為 `null`）與 `fuel_plan.checkpoints` 非 `null` 的 `arrival_typ`、`arrival_safe`；分鐘＝DF-2 的 `time_margin_s`（非 `null` 且 ≥ 0；負數不產生值）；百分比＝DF-3 的 `ridden_share_pct`，以及 `leg_length_diff_pct`、`fuel_plan.reserve_pct`、每個 `fuel_on_arrival_pct` 的 DF-3 與 DF-4（「DF-3 與 DF-4 兩種寫法」適用於括號前的三項；`ridden_share_pct` 只標 DF-3，所以 AC(2) 的 `73.0%` 是 FAIL）；公里＝DF-5 的 `distance_m`；公升＝DF-6 的每個 `fuel_on_arrival_l`、`reserve_l`、`tank_capacity_l`、`consumption_l_per_100km`。`null` 不產生值。格式一律呼叫 `plan` 的 DF 函式，與模板用同一份 | R5-1；DF-1～DF-6；OQ-6 |
| D-4 | **R5-2**：文字與每一個名稱先 NFKC；遮蔽名稱＝`road_names` 加上 `mask_names`，NFKC 後非空的才用；依 NFKC 後的長度由長到短（長度相同時保持「`road_names` 在前、各自給定的順序」），以 `str.replace` 把逐字出現處換成一個 U+FFFC | R5-2 |
| D-5 | **R5-4 在 R5-3 之前**，P1～P6 依序各掃一次全文；每個找到的寫法以「NFKC、去掉 `\s`、臺→台」正規化後，必須是某一個同樣正規化的非空 `road_names` 的子字串 | R5-4 |
| D-6 | **R5-4 的片段也換成 U+FFFC**（見 C-1）：R5-3 寫明「每次比對成功或失敗的片段都換成 U+FFFC，避免重複計算」；P2 與 P6 都會比對到「台9線」，不替換會把同一個道路寫法算兩次（P6 的用途是鄉道的簡寫）。替換之後，道路寫法本身的編號也不再被當成數值，與「`road_names` 逐字出現時被遮蔽」的效果相同。測試 `test_ac4_a_road_found_by_one_pattern_is_counted_once`（M11、M13） | R5-3「避免重複計算」；R5-4；7.7 第 1 步的用意 |
| D-7 | **R5-3 的順序**：(a) 日期三式、小時、「點」、中文數字加單位；(b) 公尺、秒、天；(c) 時間；(d) 百分比；(e) 分鐘；(f) 公里；(g) 公升。每一個樣式掃一次全文，比對到的片段（不論是否可追溯）換成**同樣長度**的 U+FFFC 串：沒有任何樣式比對得到 U+FFFC，它也不是數字或空白，所以一串與一個的比對結果相同，而位置保持遮蔽後文字的位置，`untraceable` 可以依出現順序排列（M12、M14）。時間的小時以 `zfill(2)` 補成兩位；比對一律是字串相等（`12` ≠ `12.0`，M30）。沒有單位的數字不抽取 | R5-3；R5-5 |
| D-8 | **`untraceable` 的內容**：每一個片段是遮蔽後、NFKC 後文字中比對到的原樣（含樣式吃進的空白，例如 P3 的「縣道 118 」），全形寫法因此記為半形（「１０：１６」記為 `10:16`）；道路寫法與數值寫法都計入，FAIL 的 `reason` 的 `{k}` 是片段數（見 C-2） | R5-5「片段的原文」；第 4.3 節 `R5_UNTRACEABLE` |
| D-9 | **Fail closed 的輸入核對**（固定訊息、不回顯、沒有例外鏈）：`text` 必須是 `str`（`None`、`bytes`、`list` 都是 TypeError，不是 PASS）；候選與路線摘要讀到的每一個欄位都核對：時間是 SC-1 的真實日期時間字串（`departure_time`、`time_limit` 不可為 `null`），整數欄位（`time_margin_s`、`ridden_share_pct`、`distance_m`）是 `int`（不是 `bool` 或 `float`），數值欄位是有限的 `int`／`float`（不是 `bool`），清單是 `list`／`tuple`，名稱是 `str`；缺欄位是 ValueError。DF 寫不出的值（`1e300` 公升、`10**400` 公尺、西元 1 年的時間）在 `except` 區塊外以固定訊息拋出 ValueError。只核對規則 5 讀到的欄位；完整的 Schema 核對由 SPEC-PLN 以 `validate_plan_response` 進行（DD-VAL-2 不允許 `validator` 匯入 `jsonschema`） | SVAL-AC3；DD-VAL-3；#31 R1-31-01 的教訓 |
| D-10 | **空字串與沒有數值的文字是 PASS**：R5-5 的條件是「沒有任何找不到來源的片段」；空字串可以檢查，沒有片段（見 C-8） | R5-5 |
| D-11 | **`rule5_result(check)`**：先核對 `check` 是 `Rule5Check`、`result` 是 PASS／FAIL、片段是非空的 `str`、PASS ⇔ 沒有片段；PASS → `make_rule_result(5, "R5_TRACEABLE", TX_REASON["R5_TRACEABLE"], [])`；FAIL → `R5_UNTRACEABLE`，`reason` 以 `k = len(untraceable)` 填入；`evidence_ids` 是空清單 | R5-5；RR-1；DD-VAL-4 |
| D-12 | **`rule5_attempt(attempt, text_origin, check, checked_at)`**：回傳新的 dict，欄位依 4.10 的順序 `attempt`、`text_origin`、`result`、`untraceable_values`、`checked_at`；`attempt` 是 1～3 的 `int`（`bool`、`float`、字串是錯誤）；`text_origin` 是 `TEXT_ORIGINS` 之一；`untraceable_values` 是新的 `list`；`checked_at` 接受 SC-1 的真實日期時間字串（原樣寫出）或有時區的 `datetime`（換成 +08:00 以 ISO 8601 寫出，保留小數），沒有時區或換不過去是錯誤（見 C-9） | 4.10；SC-1；SC-6 |
| D-13 | **只有推薦候選與路線摘要是來源**：其他候選的時間、`engine_time_s` 等不是來源（`test_ac2_only_the_recommended_candidate_and_the_route_are_sources`） | R5-1；7.7 |
| D-14 | **AC(1) 的資料**：測試的 `template()` 依 SPEC-PLN AS-3 的順序以 CON-1 的 TX-EXPL 常數與 `plan` 的 DF 函式組成（S1、S2a／S2b、S3r／S3、S4、S5），只是本 Ticket 的替身；SPEC-PLN 的實際組成要以自己的測試證明（見 C-10）。候選與路線摘要是 `test_plan_con2.py` 的合成物件，換上不會與 5.4 設定值重疊的油量數值 | AC(1)；E-3 |
| D-15 | **E-8**：每一次 `check()`（測試的輔助函式）都把結果經 `rule5_result` 通過 `plan.validate_rule_result`；另以 VAL-3 的函式組成三個 PlanResult（模板 PASS＋Planner FAIL `rejected`＋最後 PASS；Planner PASS `attached`；`output_validation_error` 的模板 FAIL），通過 `plan.validate_plan_response`（含 V-4、V-9、V-14）；FAIL 的 RuleResult 放進 `explanation.rule5` 時被 V-14 拒絕 | E-8 |
| D-16 | **E-9**：AST 測試（沿用 VAL-1 的 `_imports`、`_violations`、`_io_violations`）證明 `rule5.py` 與 `__init__.py` 只匯入標準函式庫、`moto_copilot.plan`、`moto_copilot.validator`，沒有 `sources`、`open`、`print`、`logging`；`__init__.py` 的頂層不匯入 `rule5`。子行程 `python -I -c …`（程式碼自己把 `src` 放進 `sys.path`，核對 `sys.flags.isolated == 1`）：`import moto_copilot.validator` 再取 `check_traceability` 與 `import *`，不載入 `anthropic`、`openai`、`moto_copilot.planner`、`moto_copilot.sources`、`routing`、`routes`、`pace`、`ingest`、`experiments` 或 HTTP 模組；單純的 `import moto_copilot.validator` 不載入 `rule5`；`import moto_copilot.validator.rule3` 仍只載入標準函式庫與 `validator` 本身 | E-9；DD-VAL-2；AB-7；C-5 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/validator/rule5.py`（新增） | `check_traceability`、`Rule5Check`、`rule5_result`、`rule5_attempt`；樣式常數 `ROAD_PATTERNS`、`NEVER_TRACEABLE`、`SETTINGS_ONLY`、`TIME_PATTERN`、`UNIT_PATTERNS`、`MASK`；模組說明含 R5-6（樣式比對，不宣稱能找出所有錯誤）與 D-6、D-8 的行為 |
| `src/moto_copilot/validator/__init__.py`（修改） | `_LAZY` 增加四個名稱；`__getattr__` 載入 `rule5`；模組說明依現況改寫 |
| `tests/test_validator_rule5_val3.py`（新增） | 第 7 節 E-2（338 個測試） |

Commit：`97250a8`（`[Modify] – Add rule 5, the traceability check of the displayed text (VAL-3)`），只在本機，沒有 push。三個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

`git diff --stat 5c86cbc..97250a8`：

```text
 .../records/run/run-20261120-oc1-run4.md           |   3 +-
 src/moto_copilot/validator/__init__.py             |  19 +-
 src/moto_copilot/validator/rule5.py                | 396 +++++++++
 tests/test_validator_rule5_val3.py                 | 904 +++++++++++++++++++++
 4 files changed, 1315 insertions(+), 7 deletions(-)
```

run record 的一行是 Orchestrator 的 record-only commit `1e5be0c`，不是本 Executor 的變更。

## 7. Verification

### E-1 pytest（subject `97250a8` 的程式與測試；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
....................................                                     [100%]
6804 passed in 250.70s (0:04:10)
```

（commit 之前、mutation 之前在同樣的程式上另跑過一次：`6801 passed in 274.75s`，當時測試檔少 4 個案例。）

### E-2 AC 對測試（全部 PASS；`tests/test_validator_rule5_val3.py`）

| AC | 內容 | 測試 |
| --- | --- | --- |
| (1) | TX-EXPL 與 DF 組成的文字 PASS（7.7 第 1 步） | `test_ac1_template_text_passes`（逐字核對組成的文字）；`test_ac1_every_tested_template_shape_passes`（S2a／S2b × 三組道路名稱 × 四組加油站標籤 × 有無 S5，48 種）；`test_ac1_template_passes_for_the_tested_distances_and_margins`（7 個距離 × 5 組含小數秒的保守抵達與餘裕，35 種；DF-5 half up、DF-1 捨去秒、DF-2 floor）。**只限上述測試過的組合**，不宣稱所有合法輸入 |
| (2) | 每一種 R5-3 寫法各一個 PASS 與 FAIL；小時、日期、三點半、十五分鐘一律 FAIL；200 公尺、30 天、70% PASS，150 公尺 FAIL | `test_ac2_each_r5_3_form`（59 例：時間 11:30／11:31、補位 8:00、緊鄰數字的冒號；分鐘 330／331／329／330.0；百分比 73／73.0、DF-3 與 DF-4、61.25；公升 7.4／7.5、12.0L／12L、L 後接字母；公里 84.0／84／84.1、km／KM／Km；小時、日期三式、11 點、三點半、十五分鐘、七十%、兩公升、一百公里；公尺 200／100／50／150／200.0、天 30／31、秒 3／180／4、70／90／2／20／21%、15／90／16 分鐘、1／1.0 公里）；`test_ac2_kilometres_12_3_against_12`；`test_ac2_hours_dates_and_chinese_numerals_fail_even_when_the_value_exists`；`test_ac2_null_gives_no_value`；`test_ac2_a_negative_margin_gives_no_minutes`；`test_ac2_zero_margin_gives_zero_minutes`；`test_ac2_only_the_recommended_candidate_and_the_route_are_sources` |
| (3) | 「規則 1」「第 2 站」等沒有單位的數字不影響結果 | `test_ac3_rule_and_sequence_numbers_do_not_affect_the_result` |
| (4) | R5-4：`["台9線"]` 時「台 9 線」「臺9線」PASS，「台7甲線」「國道 3 號」「投71線」「縣道 118」FAIL；遮蔽後道路名稱中的數字不是數值；「台9線加油站」在 `mask_names` 時不是道路寫法 | `test_ac4_the_same_road_written_differently_passes`；`test_ac4_other_roads_fail`；`test_ac4_each_road_pattern_passes_and_fails`（P1～P6 各一組）；`test_ac4_a_road_found_by_one_pattern_is_counted_once`；`test_ac4_digits_inside_a_masked_road_name_are_not_values`；`test_ac4_a_masked_road_name_is_not_a_road_writing`；`test_ac4_a_checkpoint_name_in_mask_names_is_not_a_road_writing`；R5-2：`test_r5_2_longest_name_first`、`test_r5_2_empty_names_are_skipped`、`test_r5_2_mask_names_are_normalised_too` |
| (5) | S20 的道路部分 | `test_ac5_s20_every_road_writing_of_the_displayed_text_is_a_road_name`（模板＋Planner 文字＝最後顯示的文字；四例）；`test_ac5_s20_without_road_names_any_road_writing_fails` |
| (6) | 全形先正規化再比對 | `test_ac6_full_width_is_normalised_before_comparing`（「１０：１５」PASS、「１０：１６」FAIL 記為 `10:16`、全形 %、．、Ｌ、ｋｍ、分鐘、全形空白的道路、「國道３號」） |
| (7) | Rule5Attempt 的欄位依 4.10；`untraceable_values` 依出現順序 | `test_ac7_untraceable_values_are_in_order_of_appearance`（處理順序是道路、日期、中文數字、時間、公里，記錄順序是出現順序）；`test_ac7_rule5_attempt_fields_follow_4_10`（鍵的順序與值）；`test_ac7_untraceable_values_is_a_new_list_each_time`；`test_ac7_every_attempt_and_origin_is_accepted`；`test_ac7_checked_at_is_written_in_sc1`；`test_ac7_malformed_attempt_arguments_are_errors`（22 例）；R5-5：`test_r5_5_rule_results`、`test_r5_5_a_check_that_does_not_hold_together_is_an_error`、`test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text` |
| (8) | E-8、E-9 | E-8：每一次 `check()` 內的 `validate_rule_result`；`test_e8_a_plan_result_with_the_rule5_result_and_log_passes_validation`、`test_e8_an_attached_planner_text_passes_validation`、`test_e8_an_output_validation_error_with_a_failed_template_passes_validation`、`test_e8_a_failed_rule5_result_cannot_be_the_explanations_rule5`。E-9：`test_e9_ast_rule5_and_the_validator_package_import_only_what_dd_val_2_allows`、`test_e9_rule5_is_loaded_lazily_by_the_package`、`test_e9_python_isolated_import_validator_and_rule5_load_no_planner_llm_sources_or_http`、`test_e9_python_isolated_bare_import_validator_does_not_load_rule5`、`test_c5_rule3_import_alone_still_loads_the_standard_library_only`；`tests/test_rule3.py`（未修改）在 E-1 中通過 |
| fail closed | 不能檢查的輸入不是 PASS | `test_a_candidate_that_cannot_be_checked_is_an_error_never_pass`（27 例）；`test_a_route_summary_that_cannot_be_checked_is_an_error_never_pass`（14 例）；`test_a_text_that_is_not_a_str_is_an_error_never_pass`；`test_mask_names_must_be_a_list_or_tuple_of_str`；`test_mask_names_is_keyword_only_and_required` |
| DD-VAL-3 | 不回顯、沒有例外鏈 | `test_errors_do_not_echo_input_values`（30 例：`SENTINEL7731`、`7731`、`07:31`、`7:31:31` 不出現在訊息、`args`、`repr` 與鏈中，`__cause__`、`__context__` 是 `None`）；`test_untraceable_fragments_are_output_data_not_error_messages`（片段是回傳的資料，`reason` 只寫數量） |
| 其他 | 純函式、可重複；U+FFFC；負油量；空文字；R5-6；E-7 | `test_inputs_are_not_changed_and_the_check_is_repeatable`；`test_the_text_may_hold_u_fffc`；`test_negative_fuel_is_a_value_written_with_its_sign`；`test_a_text_without_values_passes_and_an_empty_text_passes`；`test_r5_6_the_module_docstring_states_the_limits`；`test_e7_wording` |

### E-3 合成資料

測試資料全部是合成的：`test_plan_con2.py` 的合成 ID（`RS-0a1b2c3d4e`）、合成地名（「合成加油站」「合成 12 公里路」）、合成的日子與整點時間。「台 9 線」「國道 3 號」「投71線」等只作文字樣式，沒有座標、軌跡或真實加油站。沒有讀 `data/`、`.env`、GPX 或保留行程。

### E-4 沒有網路請求，沒有 LLM 呼叫

程式與測試都不連網、不建立任何 client；子行程只執行 `python -I -c` 的匯入檢查。沒有付費 API 呼叫。

### E-5 既有檔案與「不得修改」的路徑

- `git diff --stat 5c86cbc..97250a8` 見第 6 節：只有本 Ticket 的三個檔與 Orchestrator 的 run record。
- `git diff --name-only 5c86cbc..97250a8 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite`：**空**（FM-6）。
- `plan/`、`sources/`、`validator/rule3.py`、`results.py`、`rules.py`、`status.py`、`rule2.py`、`tests/test_rule3.py`、`experiments/`、`ANALYSIS_PLAN.md`：沒有變更（`git status` 與上列 diff）。

### E-6 高風險類別的 self-verification（H-4；高風險 record §5 的清單；不是 audit）

- **H-1～H-3：不涉及**（判定依高風險 record 3.1～3.3）：沒有憑證、付費呼叫、外部端點（H-1）；沒有私有資料、位置或軌跡（H-2）；沒有新增固定文字、實驗結果或狀態宣稱，`reason` 取自 `plan/texts.py`（H-3）。以最終 diff 重新判定，結論相同。
- **H-4 判定 3.4 第 2 項（規則 5 的檢查）**：
  - 不能檢查的輸入一律是固定訊息的錯誤，不是 PASS：非字串的文字（M35）、`bool`／`float` 的整數（M34）、`bool` 的數值（M32）、NaN／inf（由 DF 拒絕，M33 equivalent）、缺欄位、不合 SC-1 的時間、不一致的 `Rule5Check`（M36、M53）。
  - 每一種 R5-3 寫法都有 PASS 與 FAIL；永遠 FAIL 的寫法（M15～M17、M51、M52）與只有設定值才 PASS 的寫法（M18、M49）；字串相等（M30）；值集合的每一類來源（M21、M22、M27、M31、M50、M54）；`null` 不產生值、負餘裕不產生分鐘（M24）；設定值（M23、M25、M26）。
  - 道路寫法：P1～P6（M09、M10）、正規化（M05、M06）、子字串的方向（M07）、不在 `road_names` 是 FAIL（M08）、同一寫法只算一次（M11、M13）；遮蔽：`road_names`（M01）、`mask_names`（M48）、由長到短（M02）、NFKC（M03、M04）、空名稱不遮蔽（M47）。
  - 結果：只要一個片段找不到來源就是 FAIL（M55）；`untraceable_values` 依出現順序（M12、M14）；RuleResult 的 `evidence_ids` 是空清單、`reason` 的數量（M37、M38）；Rule5Attempt 的欄位與範圍（M39～M41）。
  - FAIL 的 RuleResult 不能成為 `explanation.rule5`（V-14，`test_e8_a_failed_rule5_result_cannot_be_the_explanations_rule5`）。規則 5 不讀計畫狀態，也不改寫任何規則結果；Planner 的文字只影響規則 5 自己的 PASS／FAIL。
  - 已知限制（R5-6）寫進模組說明，並列為 C-4、C-5：樣式之外的寫法不會被抽取。
- **匯入限制（AB-7）**：AST 與 `python -I` 子行程（M44、M46）；`tests/test_rule3.py` 的 CL-B1-6 檢查不受影響。

### Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val3.py` 執行：每一項只改 `validator/rule5.py` 或 `validator/__init__.py` 的一處（先確認樣式恰好出現一次），執行 `pytest -x -q -p no:cacheprovider tests/test_validator_rule5_val3.py tests/test_rule3.py tests/test_validator_val1.py tests/test_sources_fuel_val2.py`，再以原始位元組還原；結束後 `sha256sum -c` 確認兩個模組與測試檔都與 mutation 前相同（全部 `OK`）。

第一輪 55 項中 **M04 存活**（遮蔽名稱不做 NFKC）：原測試的路線摘要本來就含「台 9 線」，加油站名稱沒有遮蔽也是 PASS。補強 `test_r5_2_mask_names_are_normalised_too`（道路名稱不含台9線、名稱含全形數字的道路）後重跑 M04 與 M33：M04 KILLED。**M33 存活，判為 equivalent**：拿掉 `_number` 的有限值檢查後，每一個非 `null` 的數值都會交給 DF 函式，`plan.display._number` 以固定訊息拒絕 NaN／inf，`_written` 再在 `except` 區塊外以固定訊息拋出 ValueError，所以可觀察的行為（錯誤、不是 PASS、不回顯、沒有例外鏈）不變；保留這個檢查是為了不依賴 DF 的內部行為。

| # | Mutation | 抓到的測試（第一個失敗） |
| --- | --- | --- |
| M01 | 不遮蔽 `road_names` | `test_ac4_digits_inside_a_masked_road_name_are_not_values` |
| M02 | 由短到長遮蔽 | `test_r5_2_longest_name_first` |
| M03 | 文字不做 NFKC | `test_ac6_full_width_is_normalised_before_comparing[１０：１６…]` |
| M04 | 遮蔽名稱不做 NFKC | `test_r5_2_mask_names_are_normalised_too`（第一輪存活，補強後 KILLED） |
| M05 | 道路正規化不換臺→台 | `test_ac4_the_same_road_written_differently_passes[走臺9線。]` |
| M06 | 道路正規化不去空白 | `test_ac4_the_same_road_written_differently_passes[走台 9 線。]` |
| M07 | 子字串方向相反 | `test_ac4_each_road_pattern_passes_and_fails[names2-縣道118-縣道 119]` |
| M08 | 每個道路寫法都可追溯 | `test_ac4_other_roads_fail[走台7甲線。…]` |
| M09 | 拿掉 P6 | `test_ac4_other_roads_fail[走投71線。…]` |
| M10 | 拿掉 P1 | `test_ac4_other_roads_fail[走國道 3 號。…]` |
| M11 | 道路片段不替換 | `test_ac4_other_roads_fail[走台7甲線。…]`（P2 與 P6 重複） |
| M12 | 每個片段只換一個 U+FFFC（位置偏移） | `test_ac7_untraceable_values_are_in_order_of_appearance` |
| M13 | 片段都不替換 | `test_ac4_other_roads_fail[走台7甲線。…]` |
| M14 | 依處理順序記錄 | `test_ac7_untraceable_values_are_in_order_of_appearance` |
| M15 | 永遠找不到來源的寫法可追溯 | `test_ac2_each_r5_3_form[ac2-33]`（騎 2 小時） |
| M16 | 拿掉「點」 | `test_ac2_each_r5_3_form[ac2-38]`（11 點） |
| M17 | 拿掉中文數字加單位 | `test_ac2_each_r5_3_form[ac2-39]`（三點半） |
| M18 | 接受 150 公尺 | `test_ac2_each_r5_3_form[ac2-46]` |
| M19 | 小時不補兩位 | `test_ac2_each_r5_3_form[ac2-02]`（8:00） |
| M20 | 時間不檢查前後的數字 | `test_ac2_each_r5_3_form[ac2-06]`（123:45、12:345） |
| M21 | 沒有 DF-4 的百分比 | `test_ac2_each_r5_3_form[ac2-13]`（1.3%） |
| M22 | 涵蓋比例也有 DF-4 | `test_ac2_each_r5_3_form[ac2-12]`（73.0%） |
| M23 | 少了 70% 的設定值 | `test_ac2_each_r5_3_form[ac2-52]` |
| M24 | 負餘裕也寫成分鐘 | `test_ac2_a_negative_margin_gives_no_minutes[-1]` |
| M25 | 少了 15 分鐘的設定值 | `test_ac2_each_r5_3_form[ac2-55]` |
| M26 | 少了 1 公里的設定值 | `test_ac2_each_r5_3_form[ac2-57]` |
| M27 | 油箱容量不是來源 | `test_a_candidate_that_cannot_be_checked_is_an_error_never_pass[cand12-TypeError]`（油箱的 `bool` 不再被讀到） |
| M28 | 公升不檢查後面的字母 | `test_ac2_each_r5_3_form[ac2-26]`（12LX） |
| M29 | 少了 KM | `test_ac2_each_r5_3_form[ac2-32]` |
| M30 | 以數值相等代替字串相等 | `test_ac2_each_r5_3_form[ac2-12]` |
| M31 | 檢查點的 `arrival_typ` 不是來源 | `test_ac2_null_gives_no_value` |
| M32 | `bool` 當成數值 | `test_a_candidate_that_cannot_be_checked_is_an_error_never_pass[cand12-TypeError]` |
| M33 | 接受 NaN／inf | **equivalent**（見上） |
| M34 | `float` 當成整數 | `test_a_candidate_that_cannot_be_checked_is_an_error_never_pass[cand7-TypeError]` |
| M35 | 非字串的文字是 PASS | `test_a_text_that_is_not_a_str_is_an_error_never_pass[None]` |
| M36 | 接受不一致的 `Rule5Check` | `test_ac7_malformed_attempt_arguments_are_errors[kwargs16-ValueError]` |
| M37 | 規則 5 有 evidence | `test_r5_5_rule_results` |
| M38 | `reason` 的數量錯 | `test_r5_5_rule_results` |
| M39 | Rule5Attempt 欄位順序 | `test_ac7_rule5_attempt_fields_follow_4_10` |
| M40 | 接受第 4 次 | `test_ac7_malformed_attempt_arguments_are_errors[kwargs1-ValueError]` |
| M41 | 接受沒有時區的 `checked_at` | `test_ac7_malformed_attempt_arguments_are_errors[kwargs8-ValueError]` |
| M42 | 訊息回顯值 | `test_errors_do_not_echo_input_values[case01]` |
| M43 | 在 `except` 內拋出（留下例外鏈） | `test_errors_do_not_echo_input_values[case06]` |
| M44 | `__init__.py` 直接匯入 `rule5` | `test_e9_rule5_is_loaded_lazily_by_the_package`（`tests/test_rule3.py` 的 runtime 檢查也會失敗） |
| M45 | 沒有匯出 `check_traceability` | 測試檔匯入錯誤 |
| M46 | `rule5.py` 匯入 `sources` | `test_e9_ast_rule5_and_the_validator_package_import_only_what_dd_val_2_allows[rule5.py]` |
| M47 | 空名稱也遮蔽 | `test_r5_2_empty_names_are_skipped` |
| M48 | 不遮蔽 `mask_names` | `test_ac1_every_tested_template_shape_passes[…stations3…]` |
| M49 | 任何公尺、秒、天都接受 | `test_ac2_each_r5_3_form[ac2-46]` |
| M50 | 距離不是 DF-5 | `test_ac1_template_text_passes` |
| M51 | 「個小時」不是小時 | `test_ac2_each_r5_3_form[ac2-34]` |
| M52 | 拿掉 M/D 日期 | `test_ac2_each_r5_3_form[ac2-37]` |
| M53 | 任何二元組都當成 `Rule5Check` | `test_ac7_malformed_attempt_arguments_are_errors[kwargs15-TypeError]` |
| M54 | `eta_safe_end` 不是來源 | `test_ac1_template_passes_for_the_tested_distances_and_margins[16:59:01-59-0]` |
| M55 | 只有一個找不到來源時仍 PASS | `test_ac2_each_r5_3_form[ac2-01]` |

結果：**54 項 KILLED，1 項（M33）equivalent**，還原後 `sha256sum -c` 全部 `OK`；之後 commit，再跑 full pytest 即 E-1。

### E-7 用語

程式、例外訊息、測試與本 worklog 沒有把保守估計稱為 P90 或任何百分位數，沒有把降雨機率 ≥70% 的提醒寫成官方警特報（測試中的「降雨機率 70% 以上」只是 5.4 設定值的文字樣式），沒有宣稱個人配速比 Google Maps 或一般導航準，沒有把折返判斷或任何門檻寫成已驗證，沒有宣稱檔案只留在使用者的電腦上；合成資料的測試結果沒有寫成產品表現。測試以 CON-1 的禁用詞掃描器掃描 `rule5.py`、`__init__.py` 與測試檔。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | R5-4 沒有明寫找到的道路寫法是否換成 U+FFFC。本實作替換（D-6），理由是 R5-3 的「避免重複計算」與 P2／P6 的重疊。後果：道路前綴後面緊接的數字是道路寫法的一部分，不再被當成數值。例如「縣道 118 公里」在 `road_names` 有「縣道118」時，「118 公里」不被檢查（與「縣道118 公里」逐字遮蔽時的結果相同）；道路寫法不在 `road_names` 時仍是 FAIL。不替換的讀法會讓「台9線」被 P2、P6 各算一次 | Design Authority（只在要另一種讀法時） |
| C-2 | R5-5「片段的原文」解讀為遮蔽後、NFKC 後文字中的片段（D-8）：全形的寫法記為半形，樣式吃進的空白照記（「縣道 118 」）。PASS／FAIL 與顯示都不受影響，只影響 `rule5_log` 的內容 | Design Authority（只在要記 NFKC 之前的原文時） |
| C-3 | R5-4 的「子字串」規則會讓道路編號的前綴通過：`road_names` 有「縣道118線」時，「縣道 11」可以追溯；有任何含「鄉道」的名稱時，單獨的「鄉道」可以追溯。反過來，名稱是「縣道 136」時，文字寫「縣道 136 線」是 FAIL（片段比名稱長）。都是契約的字面結果 | Design Authority（若要收緊或放寬）；PLN 知悉（Planner 的提示以 `road_names` 原樣為準） |
| C-4 | R5-6 的限制：樣式之外的寫法不會被抽取，所以 Planner 的文字可以帶著沒被檢查的數值。已知的形式：數字與單位之間夾著不是數字也不是空白的字元（零寬空白 U+200B、U+FFFC、軟連字號等 NFKC 不移除的格式字元）、其他文字系統的數字（例如阿拉伯-印度數字）、沒有列出的單位寫法（「12.0 Liters」「kM」）、帶正負號的寫法只比對數字部分。擴充前處理（例如移除格式字元）是語義的變更 | Design Authority（是否擴充前處理）；PLN 知悉 |
| C-5 | 遮蔽名稱依 R5-2 逐字遮蔽所有非空字串。退化的名稱（只有空白、或「公里」「%」「L」、單獨的數字）會遮蔽數值寫法的一部分，使數值不被檢查。名稱來自工具輸出（SPEC-PLN AS-4），本實作沒有另加限制 | Design Authority（是否要限制遮蔽名稱）；Orchestrator（PLN、G-KB 派工時告知名稱的產生者） |
| C-6 | 負數：DF-6 的 `-0.4` 帶正負號，R5-3 的數字群組不含正負號，所以「-0.4 公升」比對的是「0.4」，結果是 FAIL（fail closed）。負油量照實輸出是 #31 C-4 的已知行為；規則 5 只檢查說明文字，不檢查 `reason` | Design Authority 知悉；G-APP 知悉 |
| C-7 | `check_traceability` 只核對它讀到的欄位（D-9），不是完整的 Plan Schema 核對（`validator` 不得匯入 `jsonschema`）；呼叫者以 `validate_plan_response` 核對完整的結果 | Orchestrator（PLN 派工時告知） |
| C-8 | 空字串與沒有數值的文字是 PASS（D-10）。Plan Schema 不允許空的 `text`／`planner_text`（V-1），由 SPEC-PLN 的結果核對擋下 | Design Authority（只在要把空文字當成錯誤時） |
| C-9 | `rule5_attempt` 的 `checked_at` 另接受有時區的 `datetime`（換成 +08:00 寫出，D-12）；4.10 只寫型別 `datetime`，這是介面的便利，不改變輸出的形狀 | Reviewer 知悉 |
| C-10 | AC(1) 的模板由測試以 TX-EXPL 與 DF 組成（D-14），不是 SPEC-PLN 的實作；PLN-\* 必須以自己的組成函式再證明固定模板通過規則 5（7.7 第 1 步、S13、S20） | Orchestrator（PLN 派工時告知） |

## 9. Audit status

Formal：每張 Ticket 的 independent audit 必要（Bindings 第 5 節；高風險類別 H-4，R1 依高風險 record §5 的 H-4 最低核對範圍）。**尚未進行**；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- Independent audit（R1）與其後的 disposition：Orchestrator。
- Ticket closure：Orchestrator 依 orch-default §7。SPEC-VAL 的 Spec Integration Audit 在 VAL-1～VAL-3 結案後。
- 第 8 節 concerns 的傳遞：Orchestrator；需要裁決的只在 DA 決定要改變讀法時。

## 13. Targeted correction：DA 裁決 QDA-32-01～05（R-32-1～R-32-7）

本節依 Orchestrator 的續派寫入；上文各節維持原文，與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| 觸發 | R1 `docs/governance/records/audit/issue-32-c1-r1.md`（Codex，`Verdict: PASS`，沒有 implementation finding；commit `65bb10b`）把 C-1～C-5（含 C-6 的正負號後果）提為 routing signals QDA-32-01～05 |
| 契約 | DA 裁決 `docs/governance/records/decisions/decision-20261121-issue32-qda.md` 與 `derivation-spec-val.md` §13 的 CL-VAL-2～CL-VAL-6（commit `031b003`）；本節讀過 decision record 全文（§3 的 clarifications 與步驟順序、§4.1 的 R-32-1～R-32-7）與 R1 record 第 5、6 節。依 decision record 原文 |
| 範圍（R-32-7） | 只改 `src/moto_copilot/validator/rule5.py`、`tests/test_validator_rule5_val3.py` 與本 worklog。`plan/`、`validator/__init__.py` 與其他 `validator/` 模組、`sources/`、其他既有測試（含 `tests/test_rule3.py`）、FM-6 都沒有變更：`git diff --name-only 031b003..c7a79ac -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite src/moto_copilot/plan src/moto_copilot/sources src/moto_copilot/validator/__init__.py tests/test_rule3.py` 為空 |
| Commits | `c7a79ac`（程式與測試）；本節在另一個 record-only commit。沒有 push |
| 狀態 | **`BLOCKED`（只限 BLOCKED-32-1，第 13.6 節）**：CL-VAL-2～6 都已依 §3 的順序實作並有測試；但 CL-VAL-5 (v) 會讓「以 TX-CPLABEL 的 ID 標籤指名沒有名稱的加油站」的固定模板 FAIL，與 R-32-4 及 decision record 的結論「固定模板不受影響」矛盾。依續派指示，這一點不自行改寫規則，交 Design Authority。其餘都完成 |

`git diff --stat 031b003..c7a79ac`：

```text
 src/moto_copilot/validator/rule5.py | 267 ++++++++++++++++++++++++++---------
 tests/test_validator_rule5_val3.py  | 273 ++++++++++++++++++++++++++++++++++--
 2 files changed, 458 insertions(+), 82 deletions(-)
```

### 13.1 實作（R-32-1、R-32-2）

`check_traceability` 依 decision record §3 的順序：(1) NFKC → (2) CL-VAL-5 (i)、(ii) → (3) CL-VAL-6 的遮蔽 → (4) R5-4 以 CL-VAL-4 比對 → (5) CL-VAL-2 → (6) R5-3 (a)～(g)，數值與單位用 CL-VAL-5 (iii)、(iv) 的寫法 → (7) CL-VAL-5 (v)。每一步比對到的片段照舊換成 U+FFFC。樣式、單位詞與例外都是模組層級的常數（`REJECTED_CATEGORIES`、`OTHER_SCRIPT_DIGITS`、`MASK_NAME_MIN_LENGTH`、`OPTIONAL_LINE_SUFFIX_PATTERNS`、`ROAD_NUMBER_SUFFIXES`、`MASK_BEFORE_UNIT`、`UNIT_WORDS_IN_NAME`、`NUMBER`、`UNIT_KM`、`UNIT_LITERS`、`UNIT_MINUTES`、`UNIT_PERCENT`、`UNIT_METRES`、`UNIT_HOURS`、`LEFTOVER_NUMBER`、`RULE_NUMBER_BEFORE`、`RULE_NUMBERS`、`BARE_SETTINGS`）。R5-1 的值集合、DF 格式、`rule5_result`、`rule5_attempt` 的欄位與輸入核對都沒有改變。模組說明改寫為新的步驟、順序與 R5-2 的限制說明（R-32-2 的文字：每一個 ASCII 數字都要落在可追溯的片段、合格的遮蔽名稱或道路寫法之內；不檢查不加單位的中文數字與以文字寫出的數；樣式比對，不宣稱能找出所有錯誤）。

實作時的解讀（都往 fail closed 的方向；PASS／FAIL 有影響的另列第 13.6 節的 concerns）：

| # | 決定 | 依據 |
| --- | --- | --- |
| D-21 | CL-VAL-2 的片段記為「一個 U+FFFC 字元＋其間的空白＋單位詞」，以文字（字元本身）記錄，不寫成 `U+FFFC` 字串；只有 CL-VAL-5 (i)、(ii) 的字元以碼位記錄（CL-VAL-3） | CL-VAL-2、CL-VAL-3 |
| D-22 | CL-VAL-2 檢查遮蔽與道路替換之後**每一段** U+FFFC，包括 CL-VAL-5 (i)、(ii) 替換產生的。因此「999\u200b公里」記為 `999`、`U+200B`、`￼公里` 三個片段（結果都是 FAIL，只影響片段數） | CL-VAL-2「每一段連續的 U+FFFC」；§3 的順序 |
| D-23 | 不分大小寫的只有 CL-VAL-2、CL-VAL-5 (iv) 明寫的 `km`、`liter(s)`、`litre(s)`；`L` 與 `l` 都列；其他英文單位詞依原文的小寫。英文單位詞後面接英文字母時不是單位 | CL-VAL-2、CL-VAL-5 (iv) |
| D-24 | CL-VAL-6 的資格：NFKC、去掉前後空白後至少 2 個字元；再反覆去掉 ASCII 數字、空白、標點（類別 `P*`）與 CL-VAL-2 的單位詞（名稱中任何位置、不看英文字母的邊界），直到不再變化，仍有類別 `L*` 的字元才合格。反覆去掉是最嚴的讀法（「k m」去掉空白成「km」再去掉，不合格）。遮蔽用的是 NFKC 並去掉前後空白之後的名稱 | CL-VAL-6 |
| D-25 | CL-VAL-4 的比對對象是全部非空的 `road_names`（資格只用在遮蔽）；名稱中 m 的每一處出現都檢查，有一處合乎邊界就可追溯 | CL-VAL-4 |
| D-26 | CL-VAL-5 (v) 的數字段是 `[-+−]?[0-9]+(\.[0-9]+)?`；例外只有：數字段恰好是 `1`～`5` 且前面是「規則」加可有可無的空白；數字段恰好是 `0.20`（`-0.20`、`0.2`、`10.20` 都不是） | CL-VAL-5 (v) |
| D-27 | 遮蔽的名稱與找到的片段都換成**同樣長度**的 U+FFFC 串，位置保持 NFKC 之後的位置，片段可依出現順序排列（R5-5、CL-VAL-3）；CL-VAL-2 把一串當成一段 | CL-VAL-3；R5-5 |
| D-6（更新） | 道路寫法的片段照舊換成 U+FFFC；它或遮蔽的名稱後面緊接單位詞時，依 CL-VAL-2 是找不到來源的片段（「縣道 118 公里」在 `[縣道118]` 時 FAIL） | QDA-32-01；CL-VAL-2 |
| D-8（更新） | 片段記錄 NFKC 之後的文字中比對到的那一段，依出現順序；CL-VAL-5 (i)、(ii) 的片段記為碼位 | QDA-32-02；CL-VAL-3 |

### 13.2 R-32-5：改動的既有斷言（沒有刪除任何案例）

| # | 測試與案例 | 原斷言 | 新斷言 | 理由 |
| --- | --- | --- | --- | --- |
| 1 | `test_ac1_every_tested_template_shape_passes`：`stations` 含 `UNNAMED_STATION`（「加油站（RS-0a1b2c3d4e-CP02）」）的 12 個參數組合 | PASS | FAIL，`("-0", "1", "2", "3", "4", "02")` | CL-VAL-5 (v)：TX-CPLABEL 的 checkpoint ID 中剩下的 ASCII 數字；**BLOCKED-32-1** |
| 2 | `test_ac2_each_r5_3_form`「代碼 123:45 與 12:345。」 | `()` | `("123", "45", "12", "345")` | 不是時間，剩下的數字（CL-VAL-5 (v)） |
| 3 | `test_ac2_each_r5_3_form`「型號 12LX。」 | `()` | `("12",)` | `L` 後接字母不是公升，`12` 剩下 |
| 4 | `test_ac3_…`「需要自行確認：規則 1、規則 4。第 2 站加油，經過 3 個檢查點，第 12 段。」 | `()` | `("2", "3", "12")` | 序號與次數；規則編號仍是例外 |
| 5 | `test_ac3_…`「規則 2 與第 2 站；路線約 12 公里。」 | `("12 公里",)` | `("2", "12 公里")` | 第 2 站的 `2`（FAIL 仍是 FAIL） |
| 6 | `test_ac3_…`「RS-0a1b2c3d4e-CP02、0.20、8 趟。」 | `()` | `("-0", "1", "2", "3", "4", "02", "8")` | ID 中的數字與次數；`0.20` 是例外 |
| 7 | `test_ac5_s20_…`「沿台9線、投 71 線與縣道 136 走。」 | `()` | `("71",)` | 「投 71 線」不是 P6 的寫法（數字要緊接「投」），`71` 剩下 |
| 8 | `test_r5_5_fragments_…`「１０：１６，縣道 118 ，１２ 公里。」 | `("10:16", "縣道 118 ", "12 公里")` | `("10:16", "縣道 118 ", "12")` | NFKC 把「，」寫成 `,`，CL-VAL-5 (iii) 的數字不得接在 `,` 後面，`12` 剩下（見 C-14） |
| 9 | `test_negative_fuel_…`「剩 -0.4 公升。」（來源是 -0.4） | `("0.4 公升",)` | `()` | CL-VAL-5 (iii) 的數字含正負號，`-0.4` 與 DF-6 相等（FAIL 變 PASS） |
| 10 | `test_the_text_may_hold_u_fffc`「\ufffc12 公里\ufffc」 | `("12 公里",)` | `("U+FFFC", "12 公里", "U+FFFC")` | CL-VAL-5 (i) |
| 11 | `test_untraceable_fragments_are_output_data_not_error_messages`「SENTINEL7731 7731 公里。」 | `("7731 公里",)` | `("7731", "7731 公里")` | CL-VAL-5 (v) |

另外**增加**（不是改動）的斷言：`test_ac3_…` 的規則編號、`0.20` 與它們的反例；`test_ac5_…` 的「投71線」；`test_r5_5_…` 的「， １２ 公里」；`test_negative_fuel_…` 的「−0.4」與「0.4」；`test_r5_2_longest_name_first` 的兩字名稱（單獨的「路」依 CL-VAL-6 不合格，原斷言保留且仍通過，另以「路段」證明由長到短）。

### 13.3 R-32-3、R-32-4 與 CL-VAL-2～6 的測試（全部 PASS）

| 對象 | 測試 |
| --- | --- |
| R-32-3 R1 的每一個探測都 FAIL | `test_r_32_3_every_r1_probe_fails`（20 例：「縣道 118 公里。」與「縣道118 公里。」在 `[縣道118]`；「經縣道 11。」在 `[縣道118線]`；`999` 接 U+200B、U+00AD、U+2060、U+FFFC 再接公里；`٩٩٩ 公里`、`९९९ 公里`；`999 kM`、`999 Liters`；`-330 分鐘`、`-12.3 公里`、`-7.4 公升`；`1.30 天`；masks 為 `[ ]`、`[公里]`、`[%]`、`[L]`、`[999]`）；`test_r_32_3_the_sources_of_the_signed_probes_are_positive` |
| R-32-3 反向的 PASS | `test_r_32_3_reverse_cases_pass`（`[縣道136]` 的「縣道 136 線」；`12.3 km`、`12.3 KM`；「規則 4」；`0.20`；有含「鄉道」的名稱時的「鄉道」；`mask_names` 中的「台9線加油站」） |
| R-32-4 固定模板 | `test_r_32_4_every_fixed_template_shape_passes_under_the_new_rules`（S2a／S2b × 四組道路名稱（含空清單，即 S3）× 四組加油站（含沒有 S4、名稱含數字與單位的「合成 12 公里站」）× 四組 S5（含沒有 S5）× 四組距離與餘裕：512 種，全部 PASS）；原本的 `test_ac1_*` 三個測試也都在新規則下執行。**只限測過的組合，且不含 BLOCKED-32-1 的 ID 標籤** |
| CL-VAL-4 | `test_cl_val_4_road_writings_match_with_boundaries`（20 例：decision record 的全部例子，另加數字在前、甲在後、P2 不去「線」、第二處出現才合乎邊界） |
| CL-VAL-6 | `test_cl_val_6_names_that_qualify_for_masking`（22 例）；`test_cl_val_6_a_qualifying_name_is_masked_and_one_that_does_not_is_not` |
| CL-VAL-2 | `test_cl_val_2_a_masked_name_followed_by_a_unit_is_untraceable`（14 例，含 `morning`、`lunch` 不是單位） |
| CL-VAL-5 (i)、(ii) | `test_cl_val_5_i_ii_characters_and_other_digits`（Cf、Co、Cn、語言標籤、其他文字系統的數字，全形數字在 NFKC 後是 ASCII） |
| CL-VAL-5 (iii)、(iv) | `test_cl_val_5_iii_iv_number_and_unit_writings`（22 例：`+330`、`−330`、`1,200`、`330.0`；升、l、litres、Litre、千米、Km、分、min、mins、minutes、m、meters、metres；h、hr、hours；`2 hp`、`330 minx`） |
| CL-VAL-3 | `test_cl_val_3_fragments_are_recorded_in_order_of_appearance_in_the_normalised_text` |
| BLOCKED-32-1 | `test_blocked_32_1_a_template_naming_an_unnamed_station_by_its_id_fails`（記錄規則照字面的結果，不是認定它是想要的行為） |

測試檔現在 967 個測試（原 338 個加上新增與參數化）。E-8（每一次 `check()` 都經 `rule5_result` 通過 `validate_rule_result`；三個 PlanResult 通過 `validate_plan_response`）、E-9、錯誤不回顯與沒有例外鏈、fail closed 的既有測試都沒有放寬，全部通過。

### 13.4 Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val3_r32.py`（沿用 `mutate_val3.py` 的方法：一次只改一處、跑四個測試檔、以原始位元組還原，結束後 `sha256sum -c` 全部 `OK`）。N 系列是第 7 節的 mutation 在新程式文字上的對應；K 系列是新步驟的 mutation。第 7 節其餘的 mutation 在 `c7a79ac` 上另以原腳本 `mutate_val3.py` 重跑：M20、M22、M32、M34、M37、M40、M41、M44、M45、M53、M54 全部 KILLED；M33 仍存活（equivalent，同第 7 節）；M28、M47、M49、M51 的原樣式已不在程式中（PATTERN COUNT 0），改以 K22（英文單位後接字母，對應 M28）與 N47、N49、N51 在新文字上重做，三項都 KILLED（N47 `test_cl_val_6_names_that_qualify_for_masking[-False]`、N49 `test_ac2_each_r5_3_form[ac2-46]`、N51 `test_ac2_each_r5_3_form[ac2-34]`）。

第一輪 75 項中 7 項存活（K09、K11、K12、K13、K16、K17、K18），K26 之後因主控台編碼在印出時中斷（檔案已還原）。補強測試（`test_cl_val_4_…` 的四個邊界例子、`test_cl_val_6_…` 的「k m」「k.m」與去掉前後空白的名稱）後，重跑存活的 7 項與 K26～K38：

| # | Mutation | 結果（第一個失敗的測試） |
| --- | --- | --- |
| N01 | 不遮蔽 `road_names` | KILLED `test_ac1_template_text_passes` |
| N02 | 由短到長遮蔽 | KILLED `test_r5_2_longest_name_first` |
| N03 | 文字不做 NFKC | KILLED `test_r5_2_mask_names_are_normalised_too` |
| N04 | 名稱不做 NFKC | KILLED `test_r5_2_mask_names_are_normalised_too` |
| N05 | 道路不換臺→台 | KILLED `test_ac4_the_same_road_written_differently_passes[走臺9線。]` |
| N06 | 道路不去空白 | KILLED `test_ac4_the_same_road_written_differently_passes[走台 9 線。]` |
| N08 | 每個道路寫法都可追溯 | KILLED `test_ac4_other_roads_fail[…台7甲線]` |
| N09 | 拿掉 P6 | KILLED `test_ac4_other_roads_fail[…投71線]` |
| N10 | 拿掉 P1 | KILLED `test_ac4_other_roads_fail[…國道 3 號]` |
| N11 | 道路片段不替換 | KILLED `test_ac4_the_same_road_written_differently_passes[走台 9 線。]` |
| N12 | 每個片段只換一個 U+FFFC | KILLED `test_ac7_untraceable_values_are_in_order_of_appearance` |
| N13 | 片段都不替換 | KILLED `test_ac1_template_text_passes` |
| N14 | 依處理順序記錄 | KILLED `test_ac3_rule_and_sequence_numbers_do_not_affect_the_result` |
| N15 | 永遠找不到來源的寫法可追溯 | KILLED `test_ac2_each_r5_3_form[ac2-33]` |
| N16 | 拿掉「點」 | KILLED `test_ac2_each_r5_3_form[ac2-38]` |
| N17 | 拿掉中文數字加單位 | KILLED `test_ac2_each_r5_3_form[ac2-39]` |
| N18 | 接受 150 公尺 | KILLED `test_ac2_each_r5_3_form[ac2-46]` |
| N19 | 小時不補兩位 | KILLED `test_ac2_each_r5_3_form[ac2-02]` |
| N21 | 沒有 DF-4 的百分比 | KILLED `test_ac2_each_r5_3_form[ac2-13]` |
| N23 | 少了 70% | KILLED `test_ac2_each_r5_3_form[ac2-52]` |
| N24 | 負餘裕寫成分鐘 | KILLED `test_ac2_a_negative_margin_gives_no_minutes[-1]` |
| N25 | 少了 15 分鐘 | KILLED `test_ac2_each_r5_3_form[ac2-55]` |
| N26 | 少了 1 公里 | KILLED `test_ac2_each_r5_3_form[ac2-57]` |
| N27 | 油箱容量不是來源 | KILLED `test_a_candidate_that_cannot_be_checked_is_an_error_never_pass[cand12-TypeError]` |
| N29 | km 只認小寫 | KILLED `test_ac2_each_r5_3_form[ac2-30]` |
| N30 | 以數值相等代替字串相等 | KILLED `test_ac2_each_r5_3_form[ac2-12]` |
| N31 | 檢查點的 `arrival_typ` 不是來源 | KILLED `test_ac2_null_gives_no_value` |
| N35 | 非字串的文字是 PASS | KILLED `test_a_text_that_is_not_a_str_is_an_error_never_pass[None]` |
| N36 | 接受不一致的 `Rule5Check` | KILLED `test_ac7_malformed_attempt_arguments_are_errors[kwargs16-ValueError]` |
| N38 | `reason` 的數量錯 | KILLED `test_r5_5_rule_results` |
| N39 | Rule5Attempt 欄位順序 | KILLED `test_ac7_rule5_attempt_fields_follow_4_10` |
| N42 | 訊息回顯值 | KILLED `test_errors_do_not_echo_input_values[case01]` |
| N43 | 在 `except` 內拋出 | KILLED `test_errors_do_not_echo_input_values[case06]` |
| N46 | 匯入 `sources` | KILLED `test_e9_ast_rule5_and_the_validator_package_import_only_what_dd_val_2_allows[rule5.py]` |
| N48 | 不遮蔽 `mask_names` | KILLED `test_ac1_every_tested_template_shape_passes[…stations3…]` |
| N50 | 距離不是 DF-5 | KILLED `test_ac1_template_text_passes` |
| N52 | 拿掉 M/D 日期 | KILLED `test_ac2_each_r5_3_form[ac2-37]` |
| N55 | 一個找不到來源時仍 PASS | KILLED `test_ac2_each_r5_3_form[ac2-01]` |
| K01 | (i) 不擋原文的 U+FFFC | KILLED `test_the_text_may_hold_u_fffc` |
| K02 | (i) 不擋 Cf | KILLED `test_r_32_3_every_r1_probe_fails[probe-03]` |
| K03 | (i) 不擋 Co | KILLED `test_cl_val_5_i_ii_…[\ue000…]` |
| K04 | (i) 不擋 Cn | KILLED `test_cl_val_5_i_ii_…[\u0378…]` |
| K05 | (i) 記錄字元而不是碼位 | KILLED `test_the_text_may_hold_u_fffc` |
| K06 | (ii) 不擋其他文字系統的數字 | KILLED `test_r_32_3_every_r1_probe_fails[probe-07]` |
| K07 | CL-VAL-6 沒有長度條件 | KILLED `test_cl_val_6_names_that_qualify_for_masking[站-False]` |
| K08 | CL-VAL-6 不去單位詞 | KILLED `test_r_32_3_every_r1_probe_fails[probe-16]` |
| K09 | CL-VAL-6 不去數字、空白、標點 | 第一輪存活；補強後 KILLED `test_cl_val_6_…[k m-False]` |
| K10 | 不套用 CL-VAL-6 | KILLED `test_r_32_3_every_r1_probe_fails[probe-16]` |
| K11 | 名稱不去前後空白 | 第一輪存活；補強後 KILLED `test_cl_val_6_a_qualifying_name_is_masked_and_one_that_does_not_is_not` |
| K12 | CL-VAL-4 不看前一個數字 | 第一輪存活；補強後 KILLED `test_cl_val_4_…[names16-台9線-False]` |
| K13 | CL-VAL-4 允許後面是甲乙丙丁 | 第一輪存活；補強後 KILLED `test_cl_val_4_…[names17-縣道 118-False]` |
| K14 | CL-VAL-4 允許後面是數字 | KILLED `test_r_32_3_every_r1_probe_fails[probe-02]` |
| K15 | 寫法不去結尾的「線」 | KILLED `test_ac4_each_road_pattern_passes_and_fails[…市道12線-市道 13]` |
| K16 | 名稱不去結尾的「線」 | **存活，判為 equivalent**：名稱結尾的「線」只會是 m 後面的字元，它不是數字也不是甲乙丙丁，所以去不去都不改變邊界判定；P3～P5 的 m 去掉結尾「線」後中間不含「線」 |
| K17 | P2 也去「線」 | 第一輪存活；補強後 KILLED `test_cl_val_4_…[names18-台9線-False]` |
| K18 | 只看第一處出現 | 第一輪存活；補強後 KILLED `test_cl_val_4_…[names19-縣道 11-True]` |
| K19 | 不做 CL-VAL-2 | KILLED `test_r_32_3_every_r1_probe_fails[probe-00]` |
| K20 | CL-VAL-2 記錄整串 | KILLED `test_r_32_3_every_r1_probe_fails[probe-00]` |
| K21 | CL-VAL-2 少了「點」 | KILLED `test_cl_val_2_…[在合成站點餐。…]` |
| K22 | 英文單位後可接字母 | KILLED `test_ac2_each_r5_3_form[ac2-26]` |
| K23 | (iii) 沒有正負號與前置條件 | KILLED `test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text` |
| K24 | (iii) 可接在 `.`、`,` 後 | KILLED `test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text` |
| K25 | (iii) 沒有千分位 | KILLED `test_cl_val_5_iii_iv_…[1,200 公尺。…]` |
| K26 | (iii) − 不讀成 - | KILLED `test_negative_fuel_is_a_value_written_with_its_sign` |
| K27 | (iv) 公升只有公升與 L | KILLED `test_r_32_3_every_r1_probe_fails[probe-10]` |
| K28 | (iv) 少了「分」與 min | KILLED `test_cl_val_5_iii_iv_…[餘裕 330 分。…]` |
| K29 | (iv) 少了英文公尺 | KILLED `test_cl_val_5_iii_iv_…[偏移 200 m。…]` |
| K30 | (iv) 少了英文小時 | KILLED `test_cl_val_5_iii_iv_…[騎 2 h。…]` |
| K31 | (v) 之後的文字不更新 | **存活，判為 equivalent**：(v) 是最後一步，之後不再讀 `work` |
| K32 | (v) 剩下的數字都可追溯 | KILLED `test_ac1_every_tested_template_shape_passes[…stations2…]` |
| K33 | (v) `0.20` 不是例外 | KILLED `test_ac3_rule_and_sequence_numbers_do_not_affect_the_result` |
| K34 | (v) 接受規則 6 | KILLED `test_ac3_rule_and_sequence_numbers_do_not_affect_the_result` |
| K35 | (v) 沒有「規則」也接受 1～5 | KILLED `test_ac1_every_tested_template_shape_passes[…stations2…]` |
| K36 | (v) 不記錄正負號 | KILLED `test_ac1_every_tested_template_shape_passes[…stations2…]` |
| K37 | 不遮蔽 | KILLED `test_ac1_every_tested_template_shape_passes[…stations3…]` |
| K38 | 拿掉 CL-VAL-2 這一步 | KILLED `test_r_32_3_every_r1_probe_fails[probe-00]` |

結果：`mutate_val3_r32.py` 的 78 項（上表 75 項加 N47、N49、N51）中 **76 項 KILLED，2 項（K16、K31）equivalent**；第 7 節原腳本重跑的 12 項中 11 項 KILLED、M33 equivalent；每一輪結束後 `sha256sum -c` 全部 `OK`。

### 13.5 E-1 pytest（subject `c7a79ac`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
.................                                                        [100%]
7433 passed in 127.98s (0:02:07)
```

### 13.6 H-4 self-verification、BLOCKED-32-1 與 concerns

- **H-4（判定 3.4 第 2 項）**：收緊的每一個方向都有 FAIL 測試與 mutation（第 13.3、13.4 節）；不能檢查的輸入仍是固定訊息的錯誤（既有測試全部通過，沒有放寬）；錯誤不回顯值、沒有例外鏈；`untraceable_values` 是輸出資料，依 CL-VAL-3 記錄。H-1～H-3 仍不涉及（最終 diff 重新判定）。
- **E-7**：用語掃描通過（`test_e7_wording`）。

**BLOCKED-32-1（required authority：Design Authority）。** TX-CPLABEL 對 `name` 為 `null` 的 `fuel_station` 寫成「加油站（{checkpoint_id}）」，例如「加油站（RS-0a1b2c3d4e-CP02）」，AS-3 的 S4 以它指名計畫加油站。AS-4 的 `mask_names` 只有詞彙表的名稱與別名、出發錨點的名稱與路線目錄檢查點的**名稱**（沒有名稱的檢查點沒有可遮蔽的字串）；R5-1 的值集合不含 checkpoint ID；CL-VAL-5 (v) 的例外只有規則編號與 `0.20`。因此這種固定模板依 CL-VAL-5 (v) FAIL（片段 `-0`、`1`、`2`、`3`、`4`、`02`），結果會是 `output_validation_error`。這與 R-32-4 及 decision record 的結論「固定模板不受影響（AS-3 的模板在所有新規則下仍是 PASS）」矛盾。**給 DA 的問題**：有名稱為 `null` 的計畫加油站時，S4 的 TX-CPLABEL 標籤中的 checkpoint ID 要怎麼處理？可能的做法之一是：(a) 在 CL-VAL-5 (v) 之前把符合 `CHECKPOINT_ID_PATTERN` 的片段（或 TX-CPLABEL 的完整標籤）當成可追溯或遮蔽；(b) 修改 AS-4，讓呼叫者把沒有名稱的計畫加油站的 TX-CPLABEL 標籤放進 `mask_names`（標籤合乎 CL-VAL-6 的資格）；(c) 修改 TX-CPLABEL 或 AS-3，使 S4 不出現 checkpoint ID；(d) 接受這種模板 FAIL，並修改 R-32-4 與 decision record 的結論。本 Executor 不自行選擇。現在的程式與測試照 CL-VAL-5 (v) 的字面（`test_blocked_32_1_…` 與 `test_ac1_every_tested_template_shape_passes` 中的 12 個組合斷言 FAIL）；DA 裁決後依裁決修正。

**C-1～C-5 的處置**改為引用 `decision-20261121-issue32-qda.md`：C-1 → QDA-32-01 / CL-VAL-2（D-6 更新）；C-2 → QDA-32-02 / CL-VAL-3（D-8 更新）；C-3 → QDA-32-03 / CL-VAL-4；C-4 與 C-6 的正負號 → QDA-32-04 / CL-VAL-5；C-5 → QDA-32-05 / CL-VAL-6。都已依裁決實作（第 13.1 節）。之後 Ticket 的要求見該 record 第 4.2 節（R-32-PLN5-1、R-32-PLN6-1、R-32-KB-1、R-32-SRC-1、R-32-DOC-1），由 Orchestrator 傳遞。

新的 concerns：

| # | Concern | Owner |
| --- | --- | --- |
| BLOCKED-32-1 | 見上 | **Design Authority** |
| C-11 | 路線引擎的道路名稱（`road_names`）不在 R-32-KB-1、R-32-SRC-1 的資格保證之內。沒有字母的名稱（例如單獨的「61」）依 CL-VAL-6 不遮蔽，出現在 S3r 時依 CL-VAL-5 (v) FAIL，固定模板會 FAIL。本 Ticket 沒有這樣的合成名稱以外的證據（真實引擎輸出 NOT VERIFIED） | Design Authority（是否要求 RTE／G-SRC 對 `road_names` 也保證資格）；Orchestrator 知悉 |
| C-12 | D-22：CL-VAL-5 (i)、(ii) 替換產生的 U+FFFC 後面接單位時，CL-VAL-2 再記一個片段（片段數比字元數多），結果都是 FAIL | Design Authority（只在要排除這種重複時） |
| C-13 | D-21、D-23、D-24 的解讀（CL-VAL-2 片段以字元記錄 U+FFFC；只有明寫的英文單位不分大小寫；資格檢查反覆去掉到不再變化）都只影響片段的內容或往更嚴的方向 | Design Authority 知悉 |
| C-14 | NFKC 把全形逗號「，」寫成 `,`，所以緊接在「，」之後、沒有空白的數字不是 CL-VAL-5 (iii) 的數值片段，在 (v) 被當成剩下的數字（「，12 公里」FAIL）。固定模板的數字前面都有空白，不受影響（512 種與原 AC(1) 的組合都 PASS）；Planner 的文字更常被拒絕 | Design Authority（是否改為以 NFKC 之前的字元判斷）；Orchestrator 告知 PLN-5（提示要求數字前加空白或照輸入的格式） |

### 13.7 Binding

Executor 自行觀測（agentId `a7d080129d8e6cd46`，同一個 assignment 續派）：撰寫本節時 assistant 訊息 (`claude-opus-5-5`, `high`) 196 則，集合有 1 個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment，沒有派工 subagent。

### 13.8 Audit status 與 remaining work

- 依 decision record 第 4.1 節，修改後需要一次 independent review（H-4；修改發生在 R1 之後）；形式（R2 或新的 cycle）由 Orchestrator 依 orch-default 決定。**尚未進行。**
- BLOCKED-32-1 需要 Design Authority 裁決；裁決後由 Executor 依裁決修正 `rule5.py` 與測試（若裁決落在 `plan/` 或 SPEC-PLN，則由該處的 Ticket 處理）。
- 沒有 push。

## 14. Targeted correction：BLOCKED-32-1、C-11、C-14 的 DA 裁決（R-32-8～R-32-13）

本節依 Orchestrator 的續派寫入；上文各節維持原文。**第 13 節的狀態（`BLOCKED`，BLOCKED-32-1）自本節起不再成立**：BLOCKED-32-1 已由 `decision-20261121-issue32-qda.md` 第 8.1 節（CL-VAL-7）裁決並實作；C-11 依第 8.2 節（CL-VAL-8）、C-14 依第 8.3 節（CL-VAL-9）處置；C-12、C-13 依第 8.4 節在契約內，不修改。與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| 契約 | `decision-20261121-issue32-qda.md` 第 8 節（全文讀過，以原文為準）；`derivation-spec-val.md` §13 的 CL-VAL-7～CL-VAL-9；`derivation-spec-pln.md` 的 CL-PLN-3（只讀）；commit `579977b` |
| 範圍 | `src/moto_copilot/validator/rule5.py`；`src/moto_copilot/validator/__init__.py`（只限 R-32-11：延後載入表增加 `is_mask_eligible`，模組說明的名稱清單同步）；`tests/test_validator_rule5_val3.py`；本 worklog。`plan/`、其他 `validator/` 模組、`sources/`、其他既有測試（含 `tests/test_rule3.py`）、FM-6：沒有變更（下列 diff 為空） |
| Commits | `a5c89c2`（程式與測試）；本節在另一個 record-only commit。沒有 push |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**（concerns 見第 14.6 節，都不阻擋）。修改後的 independent review 依 decision record 第 4.1、8.5 節（同一次審查涵蓋 R-32-1～R-32-13），由 Orchestrator 派工，尚未進行 |

`git diff --stat 579977b..a5c89c2`：

```text
 src/moto_copilot/validator/__init__.py |   5 +-
 src/moto_copilot/validator/rule5.py    | 101 +++++++++++++++++------
 tests/test_validator_rule5_val3.py     | 146 ++++++++++++++++++++++++++-------
 3 files changed, 198 insertions(+), 54 deletions(-)
```

`git diff --name-only 579977b..a5c89c2 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite src/moto_copilot/plan src/moto_copilot/sources tests/test_rule3.py src/moto_copilot/validator/results.py src/moto_copilot/validator/rules.py src/moto_copilot/validator/status.py src/moto_copilot/validator/rule2.py src/moto_copilot/validator/rule3.py`：空。

### 14.1 實作

| ID | 實作 |
| --- | --- |
| R-32-8（CL-VAL-7） | `_structure_identifiers`：依序取候選 `fuel_plan.checkpoints[]` 的每一個 `checkpoint_id`，再取路線摘要的 `route_id`、`snapshot_id`、`turnaround_checkpoint_id`（後兩者為 `null` 時略過）。每一個先以 `plan.schema` 的樣式核對（`CHECKPOINT_ID`、`ROUTE_ID`、`SNAPSHOT_ID` 的 `pattern`，即 `contracts.schemas` 的 `*_ID_PATTERN`；`validator` 不直接匯入 `contracts`，DD-VAL-2）；缺欄位、非字串或不符樣式都是固定訊息的 `ValueError`（不回顯值）；`checkpoint_id`、`route_id` 不得是 `null`。它們與道路名稱一起在 R5-2 遮蔽，不經 CL-VAL-6 |
| R-32-9（CL-VAL-8） | `_masked(work, structure_names, caller_names)`：`road_names` 與識別碼（NFKC、去掉前後空白後非空的）一律遮蔽；`mask_names` 只有通過 CL-VAL-6 的才遮蔽。全部依長度由長到短（長度相同時依「道路名稱、識別碼、呼叫者名稱」的給定順序），換成同樣長度的 U+FFFC |
| R-32-10（CL-VAL-9） | `NUMBER` 的前置條件改為 `(?<![0-9])(?<![0-9][.,])`：不得緊接在 ASCII 數字之後，也不得緊接在「前面是 ASCII 數字的 `.` 或 `,`」之後 |
| R-32-11 | `is_mask_eligible(name) -> bool`：NFKC、去掉前後空白後套用 CL-VAL-6（第 13.1 節 D-24 的反覆去除）；`name` 不是 `str` 時以固定訊息 `TypeError`。`validator/__init__.py` 的 `_LAZY` 增加 `"is_mask_eligible": "rule5"`（`__all__` 由 `_LAZY` 產生，因此也只增加這一個名稱），延後載入不變（E-9、`tests/test_rule3.py` 照舊通過） |
| R-5-6 說明 | 模組說明的第 3 步改寫為三類遮蔽，R5-6 的限制改為「每一個 ASCII 數字都要落在可追溯的片段、遮蔽的道路名稱、識別碼或合格的名稱、或道路寫法之內」 |

### 14.2 再次改動的既有斷言（R-32-13；沒有刪除案例）

| # | 對應第 13.2 節 | 測試與案例 | 第 13 節的斷言 | 本節的斷言 | 理由 |
| --- | --- | --- | --- | --- | --- |
| 1 | 第 1 項 | `test_ac1_every_tested_template_shape_passes` 含 `UNNAMED_STATION` 的 12 個組合 | FAIL `("-0","1","2","3","4","02")` | PASS | CL-VAL-7：候選的 `checkpoint_id` 被遮蔽（第 8.1 節） |
| 2 | — | `test_blocked_32_1_…`（改名為 `test_blocked_32_1_resolved_a_template_naming_an_unnamed_station_by_its_id_passes`） | FAIL | PASS | 同上 |
| 3 | 第 6 項 | `test_ac3_…`「RS-0a1b2c3d4e-CP02、0.20、8 趟。」 | `("-0","1","2","3","4","02","8")` | `("8",)` | CL-VAL-7：CP02 是候選的燃油檢查點 |
| 4 | 第 8 項 | `test_r5_5_fragments_…`「１０：１６，縣道 118 ，１２ 公里。」 | `("10:16","縣道 118 ","12")` | `("10:16","縣道 118 ","12 公里")` | CL-VAL-9：「，」前面不是數字，`12 公里` 是數值片段（回到第 13 節之前的斷言） |
| 5 | — | `test_cl_val_6_names_that_qualify_for_masking` 的資格判斷 | 呼叫內部的 `_qualifies_for_masking` | 呼叫公開的 `rule5.is_mask_eligible` 與 `validator.is_mask_eligible`（期待值不變） | R-32-11 |

第 13.2 節的其他各項不變。`UNNAMED_LABEL_DIGITS` 常數已不再使用而移除（它只是第 1、2 項的期待值）。

### 14.3 新增的測試（R-32-12；全部 PASS）

| 對象 | 測試 |
| --- | --- |
| R-32-4 的列舉 | `test_r_32_4_every_fixed_template_shape_passes_under_the_new_rules`：道路名稱增加 `["61"]` 與 `["61", "台 9 線"]`，加油站增加「沒有名稱的計畫加油站」（TX-CPLABEL 的 ID 標籤）與它加上有名稱的站：2 × 6 × 6 × 4 × 4 ＝ **1152 種，全部 PASS**（只限這些組合） |
| CL-VAL-7 | `test_cl_val_7_identifiers_of_the_checked_structures_are_masked`（結構中的 CP05、路線、快照、折返點 PASS；不在結構中的 `RS-0a1b2c3d4e-CP04`、`-CP09` → `04`、`09` FAIL；別條路線 `RS-ffffffff00-CP02` → `00`、`02` FAIL）；`test_cl_val_7_identifiers_are_masked_without_the_eligibility_test`（快照、折返點為 `null` 時不遮蔽）；`test_cl_val_7_identifiers_must_match_their_pattern`（10 例，全部 ValueError）；`test_cl_val_7_a_missing_identifier_field_is_an_error` |
| CL-VAL-8 | `test_cl_val_8_road_names_are_masked_without_the_eligibility_test`（`road_names = ["61"]` 時「主要道路：61。」PASS、「走 61 分鐘。」FAIL `("\ufffc 分鐘",)`（CL-VAL-2）；不是道路名稱或只是呼叫者名稱時 FAIL；前後有空白的「  61  」也遮蔽） |
| CL-VAL-9 | `test_cl_val_9_numbers_after_punctuation`（「，12.3 公里」PASS（12.3 在集合中）、「，12 公里」FAIL `12 公里`、「、12.3 公里」PASS、「1,200 公里」FAIL、「1.30 天」FAIL、「12,3 公里」→ `12`、`3`、「12.3.4 公里」→ `12.3`、`4`） |
| R-32-11 | `test_is_mask_eligible`（9 例正反，含全形）；`test_is_mask_eligible_rejects_a_name_that_is_not_a_str`（4 例，TypeError，固定訊息、沒有例外鏈） |

測試檔現在 1646 個測試。E-8、E-9、錯誤不回顯與沒有例外鏈、fail closed 的既有測試都沒有放寬，全部通過。

### 14.4 Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val3_r32b.py`（第 13.4 節的清單，依新的程式文字更新 N01、N04、N48、K10、K11、K37，增加 N04b 與 L01～L12）。方法同上；每一輪結束後 `sha256sum -c` 全部 `OK`。

**更正第 13.4 節的 N01。** 第 13.4 節的 N01 腳本行在當時沒有被改寫成功（舊的替換文字引用了 `_masked` 中不存在的 `road_names`），所以那一輪的 N01 是因 `NameError` 而 KILLED，不是因為少遮蔽道路名稱。本輪的 N01（`_masked(work, identifiers, masks)`）是正確的 mutation，被 `test_ac4_digits_inside_a_masked_road_name_are_not_values` 抓到。

第一輪 91 項：85 項 KILLED；K16、K31 存活（equivalent，同第 13.4 節）；K23、K24 的原樣式已改為 CL-VAL-9 的寫法（PATTERN COUNT 0），由 L07、L08、L12 取代；**L09、L10 存活**。補強 `test_is_mask_eligible_rejects_a_name_that_is_not_a_str`（訊息必須是模組的固定訊息，不能只是 `unicodedata` 的 TypeError）與 `test_cl_val_8_…`（「  61  」）後重跑：L09、L10 KILLED；L12 KILLED。

新的 mutation（L 系列）：

| # | Mutation | 結果（第一個失敗的測試） |
| --- | --- | --- |
| L01 | 不遮蔽識別碼 | KILLED `test_ac1_every_tested_template_shape_passes[…stations2…]` |
| L02 | 不遮蔽燃油檢查點的 ID | KILLED 同上 |
| L03 | 不遮蔽折返點的 ID | KILLED `test_cl_val_7_identifiers_are_masked_without_the_eligibility_test` |
| L04 | 不核對 ID 的樣式 | KILLED `test_cl_val_7_identifiers_must_match_their_pattern[checkpoint-RS-0a1b2c3d4e-CPX-ValueError]` |
| L05 | 不遮蔽快照 ID | KILLED `test_cl_val_7_identifiers_of_the_checked_structures_are_masked[路線 RS-…]` |
| L06 | 道路名稱也要通過資格 | KILLED `test_r_32_4_…[84000-19800-unknown_rules0-stations0-roads4-True]`（`["61"]`） |
| L07 | 回到 CL-VAL-5 (iii) 的前置條件 | KILLED `test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text` |
| L08 | 任何 `.`、`,` 之後都可以 | KILLED `test_cl_val_9_numbers_after_punctuation[約 12,3 公里。…]` |
| L09 | `is_mask_eligible` 不核對型別 | 第一輪存活；補強後 KILLED `test_is_mask_eligible_rejects_a_name_that_is_not_a_str[None]` |
| L10 | 道路名稱與識別碼不去前後空白 | 第一輪存活；補強後 KILLED `test_cl_val_8_road_names_are_masked_without_the_eligibility_test` |
| L11 | 不匯出 `is_mask_eligible` | KILLED `test_cl_val_6_names_that_qualify_for_masking[台9線加油站-True]` |
| L12 | 數字不含正負號 | KILLED `test_negative_fuel_is_a_value_written_with_its_sign` |

N、K 系列在本輪全部重跑：N01～N55（含 N04b、N47、N49、N51）與 K01～K38 除 K16、K31（equivalent）、K23、K24（樣式已改寫，由 L07、L08、L12 取代）外全部 KILLED（各項第一個失敗的測試見 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/r32/mutate3.out`）。第 7 節原腳本 `mutate_val3.py` 在新程式上重跑 M20、M22、M32、M33、M34、M37、M40、M41、M44、M45、M53、M54：11 項 KILLED，M33 equivalent。

合計（`mutate_val3_r32b.py` 的 92 項，以最終的測試檔計）：**88 項 KILLED，2 項 equivalent（K16、K31），2 項的樣式已不存在（K23、K24，已由 L07、L08、L12 涵蓋）**；原腳本 12 項中 11 項 KILLED、1 項 equivalent（M33）。

### 14.5 E-1 pytest（subject `a5c89c2`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
................................................                         [100%]
8112 passed in 124.69s (0:02:04)
```

### 14.6 H-4 self-verification 與 concerns

- **H-4**：CL-VAL-7、CL-VAL-8 只遮蔽規則 5 自己核對的兩個結構中的值；不在結構中的識別碼與不合格的呼叫者名稱仍 FAIL（L01～L06、L10 的測試）；識別碼不合格是固定訊息的錯誤，不是 PASS（L04）。CL-VAL-9 只改變數字的開頭判斷，比對仍須在集合中（「，12 公里」FAIL）。固定模板在測過的 1152 種組合（含沒有名稱的計畫加油站、只有數字的道路名稱）與原 AC(1) 的 48＋35 種組合下全部 PASS。H-1～H-3 仍不涉及。
- **E-7**：用語掃描通過。

| # | Concern | Owner |
| --- | --- | --- |
| C-15 | CL-VAL-7 的 `checkpoint_id` 與 `route_id` 依 SC-2 不可為 `null`，`snapshot_id`、`turnaround_checkpoint_id` 可為 `null`；不合格（含缺欄位）一律是 `ValueError`，包括非字串的值（第 8.5 節寫「不合格是固定訊息的 ValueError」，所以型別錯誤也用 ValueError，與其他欄位用 TypeError 不同） | Reviewer 知悉 |
| C-16 | 遮蔽的長度相同時的順序是「道路名稱、識別碼、呼叫者名稱」的給定順序（第 14.1 節）；不同名稱長度相同而重疊時，先遮蔽的優先。沒有測試出現這種重疊 | Design Authority 知悉 |
| C-17 | 第 13.4 節 N01 的結果是錯誤的證據（`NameError`），本節已更正並以正確的 mutation 重做（第 14.4 節）。第 13 節的其他 mutation 已在本輪以新程式文字重跑 | Reviewer 知悉 |

第 13.6 節的 C-11～C-14 由本裁決處置：C-11 → 第 8.2 節（CL-VAL-8，已實作）；C-12、C-13 → 第 8.4 節（在契約內，不修改）；C-14 → 第 8.3 節（CL-VAL-9，已實作）。之後 Ticket 的要求見 decision record 第 8.6 節（R-32-PLN6-2、R-32-PLN6-3），由 Orchestrator 傳遞。

### 14.7 Binding

Executor 自行觀測（agentId `a7d080129d8e6cd46`，同一個 assignment 續派）：撰寫本節時 assistant 訊息 (`claude-opus-5-5`, `high`) 255 則，集合有 1 個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment，沒有派工 subagent。

### 14.8 Audit status 與 remaining work

- 修改後的 independent review（H-4；涵蓋 R-32-1～R-32-13）：Orchestrator 依 orch-default 決定形式並派工。**尚未進行。**
- Ticket closure：Orchestrator 依 orch-default §7。
- 沒有 push。

## 15. Targeted correction：R2-32-01 與 escalated DA 裁決（R-32-14～R-32-27）

本節依 Orchestrator 的續派寫入；上文各節維持原文，與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| 觸發 | R2 `docs/governance/records/audit/issue-32-c1-r2.md`（Codex，`Verdict: BLOCKING`，commit `d2eb4fc`）：R2-32-01（Medium，blocking）與 routing signals QDA-R2-32-01、QDA-R2-32-02（E-DA/D2）。本 Executor 讀了 R2 的 §4～§8 |
| 契約 | `decision-20261121-issue32-qda.md` **第 10 節**（全文讀過，以原文與表 A～E 為準）；`derivation-spec-val.md` §13 的 CL-VAL-10～CL-VAL-15；`derivation-spec-pln.md` 的 CL-PLN-4（只讀）；commit `844f4b7` |
| 範圍（R-32-27） | `src/moto_copilot/validator/rule5.py`；`src/moto_copilot/validator/__init__.py`（只限 R-32-18：延後載入表增加 `is_road_name_usable`，模組說明的名稱清單同步）；`tests/test_validator_rule5_val3.py`；本 worklog。`plan/`（TX-EXPL、TX-CPLABEL、DF、Schema）、其他 `validator/` 模組、`sources/`、其他既有測試（含 `tests/test_rule3.py`）、FM-6：沒有變更 |
| Commits | `aa42756`（程式與測試）；本節在另一個 record-only commit。沒有 push |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：表 A～E 與實作的結果逐列相符（第 15.3 節），沒有需要 route 回 DA 的不符；concerns 見第 15.8 節，都不阻擋。之後依 decision record 第 10.7 節是恰好一次 Alternate Review（Orchestrator 派工），尚未進行 |

E-5：`git diff --stat 844f4b7..aa42756`：

```text
 src/moto_copilot/validator/__init__.py |   6 +-
 src/moto_copilot/validator/rule5.py    | 335 +++++++++++++++++++++--------
 tests/test_validator_rule5_val3.py     | 377 +++++++++++++++++++++++++++++++--
 3 files changed, 610 insertions(+), 108 deletions(-)
```

`git diff --name-only 844f4b7..aa42756 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite src/moto_copilot/plan src/moto_copilot/sources tests/test_rule3.py src/moto_copilot/validator/results.py src/moto_copilot/validator/rules.py src/moto_copilot/validator/status.py src/moto_copilot/validator/rule2.py src/moto_copilot/validator/rule3.py`：空（FM-6 與不得修改的路徑）。三個檔 `git ls-files --eol` 都是 `i/lf w/lf`。

### 15.1 R2-32-01 的修正（R-32-17，CL-VAL-14）

CL-VAL-5 (ii) 的 `_scan` 現在以 `record=lambda m: _code_points(m.group(0))` 記錄：每一段連續的其他文字系統數字是一個片段，內容是每個字元的碼位以一個 ASCII 空白相接（`٩` → `U+0669`，`٩٩٩` → `U+0669 U+0669 U+0669`）。(i) 也改用同一個 `_code_points`。片段數、出現順序與 FAIL 的判定不變。測試：表 A 的 A36（`٩`、`९`、`٩٩٩ 公里`）；表 E 的 E4（probe-07、probe-08）、E6（`٩٣ 與 ๑`）。R2 指出的 `tests/…:948`、`:1073` 的錯誤期待值依 E4、E6 改正。

### 15.2 實作（R-32-14～R-32-16、R-32-18、R-32-19）

| ID | 實作 |
| --- | --- |
| R-32-14（CL-VAL-10） | 模組層級的 `UNIT_TABLE`（九列：km、liters、minutes、percent、metres、hours、seconds、days、點；中文寫法與英文寫法分開，`(?i:…)` 標明不分大小寫的）與 `_unit_writing(*quantities, boundary=True)`。R5-3 的小時、點、公尺、秒、天、百分比、分鐘、公里、公升的單位、CL-VAL-2 的 `MASK_BEFORE_UNIT`（全部九列）與 CL-VAL-6 的 `UNIT_WORDS_IN_NAME`（全部九列，不看英文字母的邊界）都由它產生；模組中沒有第二份單位詞清單（`test_cl_val_10_one_unit_table`）。R5-3 (a)「中文數字加單位」的六個單位是那個樣式自己的範圍（第 10.3 節），維持原樣。「點」的樣式維持 R5-3 的 `[0-9]+\s*點`，單位取自表 |
| R-32-15（CL-VAL-11、CL-VAL-15） | `_usable(name)`：U1 非空；U2 沒有 Cf、Co、Cn、U+FFFC、ASCII 以外的 Nd；U3 沒有「。」；U4 R5-3 (a)～(g) 的每一個樣式（與步驟 6 同一組，`VALUE_PATTERNS`）在名稱中都沒有比對結果。`_usable_mask_name`：`_usable` 且 CL-VAL-6（`_eligible`，D-24 不變）且第一個與最後一個字元都不是 ASCII 數字。公開 `is_road_name_usable(name)`、`is_mask_eligible(name)`：先 NFKC、去前後空白；`name` 不是 `str` 時以固定訊息 `TypeError("name must be a str")`（沒有例外鏈、不回顯值） |
| R-32-16（CL-VAL-12、CL-VAL-13） | `_masked(W, names)`：W 是 CL-VAL-5 (i)(ii) 之後的文字；受保護的片段＝P1～P6、`VALUE_PATTERNS`、`規則\s*[1-5]`、`[0-9]+([.,:][0-9]+)*` 各自 `finditer` 的比對結果去掉前後空白（空的略過）；每一個名稱在 W 中的每一個逐字出現處（重疊的也算，`find(name, start + 1)`）在 (b1) 的邊界合格而且不切開任何受保護的片段（與它重疊的每一個片段都完全在它之內）時標記；所有標記一次換成同樣長度的 U+FFFC（聯集）。使用的名稱：可用的 `road_names`（不經 CL-VAL-6）、CL-VAL-7 的識別碼（清單與樣式核對不變）、合格的 `mask_names`。「由長到短」的依序替換已移除。步驟 4～7 的樣式、R5-1 的值集合、DF、`rule5_result`、`rule5_attempt` 的欄位與輸入核對都沒有改變 |
| R-32-18 | `validator/__init__.py` 的 `_LAZY` 增加 `"is_road_name_usable": "rule5"`，模組說明的名稱清單同步；延後載入不變（E-9、`tests/test_rule3.py` 照舊通過） |
| R-32-19 | 模組說明改寫：單位表的用途、步驟 1～7（步驟 3 的可用名稱、可以遮蔽的出現處與聯集）、限制（L1～L5 的內容與 L7 的範圍）；保留「This is pattern matching」「does not claim to find every error」的陳述；E-7 掃描通過 |

### 15.3 表 A～E 的實際符合情形

| 表 | 結果 |
| --- | --- |
| **A**（R-32-20） | `test_table_a_r2_probes_and_their_extensions`：A01～A47 全部（多例的列拆成 A18a～e、A23a～b、A32a～b、A35a～d、A36a～c、A45a～d、A47a～c，共 64 例），`untraceable` 與表中**完全相同**；`test_table_a_has_every_row` 確認 47 列都在。沒有不符的列 |
| **B**（R-32-21） | `test_table_b_every_fixed_template_composed_by_cl_pln_4_passes`：18 組道路名稱 × 8 組計畫加油站（每個參數組合內迴圈 2 × 5 × 3 × 2）＝ **8,640 組全部 PASS**；每一組另斷言形狀：前 14 組道路名稱中非空的 13 組含「主要道路：」、空清單與最後四組不含；`null`、`101`、`合成 12 公里站`、`合成站12`、`7-11 門市` 的站以「加油站（RS-0a1b2c3d4e-CP0…）」指名，其他以名稱指名。替身函式：`template()` 的 S3／S3r 依 CL-PLN-4 第 1 點（`validator.is_road_name_usable`），`pln4_station_labels()` 依第 2 點（`validator.is_mask_eligible`），`pln4_masks()` 依第 3 點；第二座計畫加油站以 `with_stations()` 在合成候選中加一列（`RS-0a1b2c3d4e-CP04`）。R2 的原例 `test_table_b_the_r2_example_passes`：`plan_result()` 只換 `road_names = ["330"]`，`validate_plan_response` 是空清單，模板文字與表中逐字相同，PASS。反向 `test_table_b_why_cl_pln_4_is_needed`：`("12 公里",)`。**只限這些組合；INV-T 是論證，不是窮舉的執行結果（L7）** |
| **C**（R-32-22） | `test_table_c_generated_names`（20 個參數，每個 100 組）：`random.Random(20261121)` 產生 **2,000 組**（每組 0～5 個道路名稱、0～2 座站（30% 是 `null`）、0～6 個另外的 `mask_names`、隨機的 S5、0～10 個片段的 P）；C1 每組模板 PASS；C2 `check(T + P)` 的片段＝`check(T)`＋`check(P)`；C3 四個探測的片段都與表中相同。全部通過。片段清單照表 C 原文（見 C-18） |
| **D**（R-32-23） | `test_table_d_is_road_name_usable`（成立 11、不成立 13）、`test_table_d_is_mask_eligible`（成立 6、不成立 14）全部與表相同；`test_table_d_predicates_reject_a_name_that_is_not_a_str`（兩個判斷式 × 5 種非字串：固定訊息、沒有例外鏈、不回顯）；`test_table_d_predicates_are_lazy_exports`（在 `_LAZY`、`__all__`、`dir()` 中，與 `rule5` 模組的物件相同，`__init__.py` 頂層不匯入 `rule5`） |
| **E**（R-32-24） | 新規則下未改動的既有測試失敗的，恰好是表 E 的九組（改動前實跑：E1、E2、E3 各 1 個測試，E4 3 個（probe-01、07、08），E5、E6 各 1，E7 192，E8 2，E9 1，共 203 個；另 1 個是本次改寫的模組說明折行使 `"pattern matching"` 斷開，屬程式文字而非斷言，已改說明的折行）。每一組的實際結果與表 E 的新期待值相同；依表 E 改動，沒有刪除案例（第 15.4 節）。**表 E 以外沒有改動任何既有斷言** |

### 15.4 表 E 的逐項改動（R-32-24、R-32-26）

| # | 測試 | 改動 |
| --- | --- | --- |
| E1 | `test_ac4_digits_inside_a_masked_road_name_are_not_values` | 前兩個斷言改為 `("12 公里",)`、`("12 公里", "12 公里")`；增加 `合成 12 號路` 的三個斷言（PASS；加上「，另 12 公里」是 `("12 公里",)`；不是道路名稱時是 `("12",)`） |
| E2 | `test_r5_2_longest_name_first` | 含 `路 5 公里處`、`路段 5 公里處` 的四個斷言改為 `("5 公里",)`；增加 A47 的三個斷言 |
| E3 | `test_r5_2_mask_names_are_normalised_too` | `合成１２公里路` 的斷言改為 `("12公里",)`；增加可用的全形名稱 `合成１２號路`（PASS） |
| E4 | `test_r_32_3_every_r1_probe_fails` | probe-01 改為 `("￼公里",)`；probe-07、probe-08 的第一個片段改為 `U+0669 U+0669 U+0669`、`U+096F U+096F U+096F` |
| E5 | `test_cl_val_6_names_that_qualify_for_masking` | `合成 12 公里路` 由合格改為不合格 |
| E6 | `test_cl_val_5_i_ii_characters_and_other_digits` | `٩٣ 與 ๑` 改為 `("U+0669 U+0663", "U+0E51")` |
| E7 | `test_r_32_4_every_fixed_template_shape_passes_under_the_new_rules` | 替身函式依 CL-PLN-4（S4 由 `pln4_station_labels` 決定，`UNNAMED_STATION` 代表名稱為 `null` 的站，兩座站時加第二列）；斷言仍是 PASS；`合成 12 公里站` 的 192 個組合改以代號標籤指名後 PASS |
| E8 | `test_cl_val_7_identifiers_of_the_checked_structures_are_masked` | 「在 RS-0a1b2c3d4e-CP05 結束。」改為 `("05",)`；「RS-0a1b2c3d4e-CP02 12 公里。」改為 `("02", "12 公里")` |
| E9 | `test_cl_val_8_road_names_are_masked_without_the_eligibility_test` | 「走 61 分鐘。」改為 `("61 分鐘",)`；說明改為 CL-VAL-11、CL-VAL-12（測試名稱不變） |

`template()` 的 S3／S3r 改為依 CL-PLN-4 第 1 點選擇；既有使用它的 AC(1)、AC(5) 測試的道路名稱都可用，斷言與結果沒有改變。

### 15.5 R-32-25：每一個條件「拿掉就失敗」的測試（以 mutation 實測；self-verification，不是 audit）

每一項以 `mutate_val3_r32c.py` 只拿掉那一個條件（其他不變），列出第一個失敗的測試。

| 條件 | Mutation | 第一個失敗的測試 |
| --- | --- | --- |
| U2（CL-VAL-5 (i)(ii) 的字元） | P01 | `test_table_c_generated_names[0]` |
| U3（「。」） | P02 | `test_table_b_…[stations0-roads17]`（`A。B`） |
| U4（不像數值） | P03 | `test_ac4_digits_inside_a_masked_road_name_are_not_values` |
| `mask_names` 不以 ASCII 數字開頭或結尾 | P04 | `test_table_b_…[stations5-roads00]`（`合成站12`） |
| (b1) 不含字母的名稱，左端 | P05 | `test_table_a_…[A18c]`（`#61。`）；另 P23（左端多允許 `,`）→ `test_cl_val_12_a_name_without_a_letter_after_a_comma_is_not_masked` |
| (b1) 不含字母的名稱，右端 | P06 | `test_table_a_…[A18e]`（`：61‰。`） |
| (b1) 數字端點 | P07 | `test_cl_val_7_identifiers_of_the_checked_structures_are_masked[在 RS-…-CP05 結束。]` |
| (b1) ASCII 英文字母端點 | P08 | `test_table_a_…[A15]` |
| (b2) 道路寫法 | P09 | `test_table_c_generated_names[1]` |
| (b2) R5-3 的比對結果 | P10 | `test_table_b_…[stations0-roads09]` |
| (b2) 規則編號 | P11 | `test_table_b_…[stations0-roads00]`（另外的 `mask_names` 含「規則」） |
| (b2) 數字串 | P12 | `test_table_a_…[A21]`；P22（數字串不含 `.` `,` `:`）→ 同一個測試 |
| 受保護片段去掉前後空白 | P13 | `test_table_a_…[A46]` |
| 聯集（與順序無關） | N02（先遮蔽的名稱擋住後面重疊的） | `test_r5_2_longest_name_first`（A47 的兩種順序）；P19（略過重疊的出現處）→ `test_cl_val_12_overlapping_occurrences_of_one_name_are_all_masked` |
| CL-VAL-10 新增的寫法（CL-VAL-2 的 `meter(s)`、`metre(s)`、`h`、`hr(s)`、`個小時`） | P16（CL-VAL-2 拿掉公尺與小時兩列） | `test_cl_val_2_a_masked_name_followed_by_a_unit_is_untraceable[在合成站 hrs。]`（A35a～d 也是） |
| CL-VAL-10 用於 CL-VAL-6 | P17（CL-VAL-6 拿掉公尺與小時兩列） | `test_cl_val_6_names_that_qualify_for_masking[km m-False]` |
| CL-VAL-14 碼位以空白相接 | P18 | `test_r_32_3_every_r1_probe_fails[probe-07]` |
| (b1)、(b2) 整個拿掉 | P15、P14 | `test_cl_val_7_…[CP05]`、`test_table_a_…[A21]` |
| `is_road_name_usable` 的型別核對、匯出 | P21、P20 | `test_table_d_predicates_reject_a_name_that_is_not_a_str[None-is_road_name_usable]`、`test_ac1_template_text_passes` |

P19、P23 在第一輪存活（沒有測試以重疊的同名出現處或「，」之後只有數字的名稱檢驗），補上兩個測試後重跑都 KILLED。

### 15.6 Mutation checks 的總結

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_val3_r32c.py`（第 14.4 節的清單，目標文字改變的 22 項依新程式改寫，K23、K24 的文字已不存在而移除（CL-VAL-9 與正負號由 L07、L08、L12 涵蓋），加上 P01～P23）；方法同上，每一輪結束後 `sha256sum -c` 全部 `OK`。完整輸出：`C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/r32c/mutate.out`。

- 第一輪 113 項：108 項 KILLED；存活 5 項：N47、K16、K31（equivalent）與 P19、P23。補兩個測試後重跑 P19、P23：都 KILLED。
- 合計 **113 項中 110 項 KILLED，3 項 equivalent**：
  - N47（空名稱也遮蔽）：`_usable_mask_name` 先要求 `_usable`，U1 已排除空字串，所以 `_eligible` 對空字串的結果不影響任何輸出。
  - K16（名稱不去結尾的「線」）、K31（(v) 之後的文字不更新）：同第 13.4 節。
- 第 7 節原腳本 `mutate_val3.py` 在新程式上重跑 M20、M22、M32、M33、M34、M37、M40、M41、M44、M45、M53、M54：11 項 KILLED，M33 equivalent（同第 7 節）。
- N、K、L 系列每一項第一個失敗的測試見完整輸出；第 14.4 節所列的項目除上述三項 equivalent 外全部 KILLED。

### 15.7 E-1 pytest（subject `aa42756`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`.venv/Scripts/python.exe -m pytest -q` 的完整輸出（commit 之後執行，exit code 0；沒有新增 xfail／skip）：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
...................................................                      [100%]
8403 passed in 146.85s (0:02:26)
```

測試檔現在 1,937 個測試。

### 15.8 E-6 H-4 self-verification、處置與 concerns

- **H-4（判定 3.4 第 2 項）**：遮蔽相對於 `a5c89c2` 只會減少（除重疊出現處的聯集），每一個被遮蔽的位置都在可用名稱或識別碼的逐字、有分隔、不切開受保護片段的出現處之內；不可用、不合格的名稱永遠不遮蔽（表 D、P01～P04）；R2 第 7 節的 fail-open 探測在新程式上都是 FAIL（表 A 的 A01～A36）；固定模板在測過的 8,640＋2,000 組下 PASS（表 B、C；INV-T 不是窮舉證明）。不能檢查的輸入仍是固定訊息的錯誤；錯誤不回顯值、沒有例外鏈（既有測試與表 D）。`untraceable_values` 是輸出資料，依 CL-VAL-3、CL-VAL-14 記錄。H-1～H-3 仍不涉及（以最終 diff 重新判定）。
- **E-7**：用語掃描通過（`test_e7_wording`）。
- **處置**：R2-32-01 → 第 15.1 節（R-32-17）；QDA-R2-32-01 → decision record 第 10.2.1 節（CL-VAL-8 撤銷，CL-VAL-11、CL-VAL-12，INV-T 與 CL-PLN-4），已實作；QDA-R2-32-02 → 第 10.2.2 節（完整、有分隔的出現處；一份單位表），已實作；C-16 → 第 10.2.2 節（聯集，順序沒有語義），已實作並以 N02、P19 驗證。C-15、C-17 維持 R2 的判讀（第 8 節：C-15 在契約內；C-17 的更正方式在契約內，舊的 N01 證據不再採信）。之後 Ticket 的要求見 decision record 第 10.6 節（R-32-PLN5-2、R-32-PLN6-4、R-32-PLN6-5、R-32-KB-2、R-32-SRC-2、R-32-RTE-1、R-32-DOC-2、R-32-SIA-1），由 Orchestrator 傳遞。

| # | Concern | Owner |
| --- | --- | --- |
| C-18 | 表 C 寫「片段中沒有數字 7」，但它列出的片段含 `17`（模板時間限制的小時）。本實作照列出的片段（含 `17`）產生；`17` 是唯一含 7 的片段（`test_table_c_fragments_have_no_seven_except_17`），C3 的四個探測在 2,000 組中都與預期相同 | Design Authority 知悉 |
| C-19 | 「點」的樣式維持 R5-3 的 `[0-9]+\s*點`（單位取自表），沒有改為 CL-VAL-5 (iii) 的數字寫法：CL-VAL-5 (iii) 只列 (b)、(d)～(g)，CL-VAL-10 只說各取對應的列。小時的樣式沿用 `a5c89c2` 的 CL-VAL-5 (iii) 寫法。兩者在表 A～E 中的結果都與 DA 的原型相同 | Design Authority 知悉 |
| C-20 | INV-T 只在表 B 的 8,640 組與表 C 的 2,000 組上執行；全稱的敘述是 decision record 第 10.4 節的論證（L7），不是本實作的執行結果 | Reviewer、SIA 知悉 |

### 15.9 Binding

Executor 自行觀測（agentId `a7d080129d8e6cd46`，同一個 assignment 續派）：撰寫本節時 assistant 訊息 (`claude-opus-5-5`, `high`) 326 則，集合有 1 個元素。這是自我觀測，不是派工者的核對。沒有使用 bounded assignment，沒有派工 subagent。

### 15.10 Audit status 與 remaining work

- 依治理 §4.4 與 decision record 第 10.7 節：恰好一次 Alternate Review，涵蓋 R2-32-01 與 R-32-1～R-32-27（Orchestrator 派工）。**尚未進行。**
- Ticket closure：Orchestrator 依 orch-default §7。
- 沒有 push。

## 16. 結案

本節依 dispatcher（Orchestrator）的 P8 續派寫入，record-only。審查結果與裁決依各 record 原文轉錄；Executor 以 `sha256sum` 與 `git log` 重算了三份 audit record 的雜湊與 commit（與派工內容相同）。本節之前的各節維持原文；與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex（`primary_reviewer`）。Record `docs/governance/records/audit/issue-32-c1-r1.md`（commit `65bb10b`，SHA-256 `df9cc18d63fe2ba6860c45e5584128f3ebedf775272eb444d701a89cb15b1a74`，本 Executor 重算相同）。Verdict：**PASS**——沒有 implementation finding；C-1～C-5（含 C-6 的正負號後果）提為 routing signals QDA-32-01～05 |
| DA（QDA-32） | `decision-20261121-issue32-qda.md` 第 1～7 節與 `derivation-spec-val.md` §13 的 CL-VAL-2～CL-VAL-6（commit `031b003`）：五項都收緊，要求修改（R-32-1～R-32-7）。修改 `c7a79ac`，worklog 第 13 節（`24d2ce7`） |
| DA（BLOCKED-32-1） | 同一 record 第 8 節與 CL-VAL-7～CL-VAL-9（commit `579977b`）：R-32-8～R-32-13。修改 `a5c89c2`，worklog 第 14 節（`23ad31a`） |
| R2 | Codex（`primary_reviewer`，fresh）。Record `docs/governance/records/audit/issue-32-c1-r2.md`（commit `d2eb4fc`，SHA-256 `a32ef0491e0997e579cd124e1566b3b5b5fea2921b6d373e10629d0c917dfc57`，本 Executor 重算相同）。Verdict：**BLOCKING**——R2-32-01（Medium）；routing signals QDA-R2-32-01、QDA-R2-32-02（含 C-16） |
| DA（E-DA，escalated） | 同一 record 第 9 節（escalation）與第 10 節（Fable 5.2／`xhigh`，fresh），CL-VAL-10～CL-VAL-15、CL-PLN-4（commit `844f4b7`）：R-32-14～R-32-27。修正 `aa42756`，worklog 第 15 節（`998bf9a`） |
| Alternate Review（唯一一次） | `gov-alternate-reviewer`（Fable 5.2／`high`，fresh）。Record `docs/governance/records/audit/issue-32-c1-alt.md`（commit `899cc5b`，SHA-256 `f866154b1cbac2763050d981b05dc690c497d42623c6a6110ed716f254bc11aa`，本 Executor 重算相同）。Verdict：**CLOSURE**——R2-32-01 已解決；R-32-14～R-32-27 與契約相符；沒有回歸；C-15～C-20 都不阻擋；non-blocking：QDA-ALT-32-01（routing signal）、N-ALT-32-01（Low） |
| DA（第 11 節） | 同一 record 第 11 節與 `derivation-spec-val.md` §13（commit `1f8f25e`）：QDA-ALT-32-01 與 C-18 都在契約內，**不改產物**、不需要審後驗證；QDA-ALT-32-01 第 1 點記為限制 L8 並建立 tracked item TI-VAL-U4（owner DA），第 2 點記為限制 L9；C-18 以片段清單為準、說明文字更正 |
| Executor binding | Dispatcher 核對本 Executor（agentId `a7d080129d8e6cd46`）的全程：(`claude-opus-5-5`, `high`) 335 則，集合只有 1 個元素，**符合**（run record 事件 39）。第 2、13.7、14.7、15.9 節的 80、196、255、326 則是撰寫當時的自我觀測。Reviewer 是 Codex 與 Fable，但本專案不宣告 diversity 關係（Bindings 第 5 節），不主張 model diversity |

### 16.1 R2-32-01 的 closure

**RESOLVED**（Alternate Review 第 4.1 節）：CL-VAL-5 (ii) 的每一段其他文字系統數字記為各字元的碼位、以一個 ASCII 空白相接（`aa42756` 的 `_code_points`；第 15.1 節）；Reviewer 獨立重現 `٩`、`९`、`٩٩٩ 公里`，`rule5_attempt` 原樣帶出；R2 指出的兩處錯誤期待值依表 E 的 E4、E6 改正，表 A 的 A36 另有三例；把碼位改回原字元的 mutant 被抓到。Finding 當時有效，分類正確，沒有殘留。

### 16.2 更正：第 15.3 節的表 A 案例數（N-ALT-32-01）

第 15.3 節寫表 A「共 64 例」。**正確是 47 列、63 例**（Alternate Review 以 `pytest --collect-only -k test_table_a_r2_probes` 收集到 63 個；47 列齊全，`test_table_a_has_every_row` 也確認）。64 是計數錯誤，不影響任何判定或測試。第 15.3 節原文依 append-only 不改，以本節為準。

### 16.3 Concerns 的 disposition

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（道路片段換成 U+FFFC） | QDA-32-01 → CL-VAL-2（第 2.1 節）；之後由第 10 節的 CL-VAL-11、CL-VAL-12 取代遮蔽的範圍，CL-VAL-2 維持。已實作 | — |
| C-2（片段的原文） | QDA-32-02 → CL-VAL-3（第 2.2 節）；CL-VAL-14 補充 (ii) 的格式（第 10.2.3 節）。已實作 | — |
| C-3（道路的子字串） | QDA-32-03 → CL-VAL-4（第 2.3 節）。已實作 | — |
| C-4（樣式之外的寫法）、C-6（正負號） | QDA-32-04 → CL-VAL-5（第 2.4 節）；單位寫法由 CL-VAL-10 取代。已實作 | — |
| C-5（退化的遮蔽名稱） | QDA-32-05 → CL-VAL-6（第 2.5 節），由 CL-VAL-11 擴充。已實作 | G-KB、G-SRC：R-32-KB-\*、R-32-SRC-\*（Orchestrator 傳遞） |
| C-7（只核對讀到的欄位） | 契約內的責任分工（R1 第 6 節） | Orchestrator（PLN 派工時傳遞） |
| C-8（空文字是 PASS） | 契約內（R1 第 6 節） | — |
| C-9（`checked_at` 接受有時區的 `datetime`） | 契約內的介面便利（R1 第 6 節） | — |
| C-10（AC(1) 的模板是替身） | 契約內，界線清楚（R1 第 6 節）；替身依 CL-PLN-4 改寫（第 15.4 節 E7） | Orchestrator（PLN-6：R-32-PLN6-4、R-32-PLN6-5） |
| C-11（沒有字母的道路名稱） | 第 8.2 節（CL-VAL-8），之後由第 10 節的 CL-VAL-11、CL-VAL-12 取代（可用的名稱、有分隔的出現處）。已實作 | DA（R-32-RTE-1、R-32-RTE-2） |
| C-12（同一位置記兩個片段） | 第 8.4 節：在契約內，不要求去重 | — |
| C-13（D-21、D-23、D-24 的解讀） | 第 8.4 節：在契約內，接受 | — |
| C-14（全形逗號之後的數字） | 第 8.3 節（CL-VAL-9）。已實作 | — |
| C-15（識別碼不合格一律 ValueError） | 契約內（R2 第 8 節；Alternate 第 4.5 節） | — |
| C-16（同長名稱的遮蔽順序） | 第 10.2.2 節：聯集，順序與長度沒有語義。已實作，Alternate 確認不再成立 | — |
| C-17（第 13.4 節 N01 的錯誤證據） | 契約內的更正方式（R2 第 8 節；Alternate 第 4.5 節）；舊證據不再採信 | — |
| C-18（表 C 的「沒有數字 7」與 `17`） | 第 11.3 節：以片段清單為準（含 `17`），說明文字已更正；實作不需要修改 | — |
| C-19（「點」與小時的樣式） | 契約內（Alternate 第 4.5 節；第 11.3 節知悉）；名稱可用性的差別屬 L8 | — |
| C-20（INV-T 只在有限集合上執行） | 契約內（L7、R-32-SIA-1；Alternate 第 4.5 節） | SPEC-VAL 的 SIA（R-32-SIA-1、R-32-SIA-2）；G-DOC（R-32-DOC-2） |
| QDA-ALT-32-01 | 第 11.1、11.2 節：在契約內，不收緊；L8、L9；TI-VAL-U4 | DA（TI-VAL-U4） |
| N-ALT-32-01 | 第 16.2 節更正 | — |

### 16.4 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-32-01（R1） | R1 dispatch 的 binding 與 Executor 的全程 binding | dispatcher／Orchestrator：Executor 的全程核對已補齊（run record 事件 39，335 則符合）；R1 的 dispatch 核對由 Orchestrator 記在 run record |
| NV-32-02（R1） | 真實 GPX、位置資料、holdout、真實天氣／加油站與真實 Planner／API 的表現 NOT RUN | acceptor（RB-7、RB-3、RB-4）；本合成資料 Ticket 不需要。維持 NOT RUN |
| NV-32-03（R1） | 正式的 PLN 組成、工具名稱的 producer、UI 顯示鏈 | Orchestrator（PLN-6、G-KB、G-APP）；DA 的處置已完成（第 2、8、10、11 節）。維持 NOT VERIFIED，屬之後的 Tickets 與 SIA |
| NV-32-04（R1） | Executor 暫存 mutation 腳本的逐項執行 | Orchestrator（self-verification evidence 的保管）；不是 gate |
| NV-R2-32-01（R2） | R2 dispatch 的 binding 與 R1 之後 Executor 的全程 binding | dispatcher／Orchestrator：Executor 部分已補齊（事件 39）；R2 dispatch 的核對記在 run record（事件 35） |
| NV-R2-32-02（R2） | 真實騎乘／GPX／holdout／真實道路名稱與加油站／天氣／Planner API 的表現 | acceptor（逐路徑的資料授權與 API 支出）。維持 NOT VERIFIED |
| NV-R2-32-03（R2） | 正式的 PLN、G-SRC、G-KB、UI 整合 | Orchestrator、DA（PLN-6、producers、SIA）；QDA-R2-32-01／02 已由第 10 節處置。維持 NOT VERIFIED |
| NV-R2-32-04（R2） | Executor 在 worktree 外的 mutation 腳本與整批統計 | Orchestrator（self-verification evidence）；不是 gate |
| NV-ALT-32-01（Alternate） | Alternate Review 全程 transcript 的 binding | 派工者／Orchestrator（Bindings 第 3.6 節；run record 事件 40） |
| NV-ALT-32-02（Alternate） | Executor 的 mutation 腳本、完整輸出與總數（「113 項中 110 項 KILLED」等），只抽查 5 項 | Orchestrator（self-verification evidence 的保管）；不是 gate |
| NV-ALT-32-03（Alternate） | 真實路線引擎的道路名稱、真實加油站名稱、真實 Planner（API）輸出；PLN-6 實際的模板組裝、`mask_names` 的來源與顯示鏈 | acceptor（NV-1 的資料與 API 支出的授權）；DA 與 Orchestrator（PLN-5、PLN-6、G-KB、G-SRC 的 Tickets）。維持 NOT VERIFIED |
| NV-ALT-32-04（Alternate） | INV-T、INV-J、INV-V、INV-R 的全稱敘述只在有限集合上執行；A4 只檢查了單一碼位的相鄰 | SPEC-VAL 的 SIA（R-32-SIA-1、R-32-SIA-2）；G-DOC（R-32-DOC-2、R-32-DOC-3）。維持 NOT VERIFIED |
| NV-ALT-32-05（Alternate） | GitHub 上 Issue #32 的現況（沒有連網） | Orchestrator |

### 16.5 交給之後 Ticket 的 tracked items

| ID | 對象 | 要求（摘要；以 decision record 原文為準） |
| --- | --- | --- |
| R-32-PLN5-1 | PLN-5（LM-10） | EXPLAIN 的提示要求數字照輸入的字串原樣寫出、不寫輸入沒有的數字、道路名稱只照 `road_names`、不用零寬字元或其他文字系統的數字（第 4.2 節） |
| R-32-PLN5-2 | PLN-5（LM-9、LM-10） | 道路與加油站名稱只從輸入原樣複製、不單獨寫識別碼；以數字開頭或結尾的名稱前後要有分隔；只有數字的道路名稱只寫在「：」「、」之後、「、」「。」之前；清單以「、」分隔；名稱後不接單位（第 10.6 節） |
| R-32-PLN6-1 | PLN-6（AS-3、AS-4） | 固定模板只用 TX-EXPL 與 DF；`mask_names` 只來自詞彙表、出發錨點與檢查點名稱；`untraceable_values` 不顯示、不送出；整合測試含一個因 CL-VAL-5 (v) 被拒絕的 Planner 文字（第 4.2 節） |
| R-32-PLN6-2 | PLN-6 | S4：名稱為 `null` 或 `is_mask_eligible` 不成立時以代號標籤指名（第 8.6 節；判斷式內容依 CL-VAL-11） |
| R-32-PLN6-3 | PLN-6 | 固定模板因規則 5 失敗是程式錯誤，照 7.7 是 `output_validation_error`；整合測試證明在 R-32-PLN6-2 的組合下不會發生（第 8.6 節） |
| R-32-PLN6-4 | PLN-6（AS-3、AS-4） | 依 CL-PLN-4 第 1～5 點組成模板與 EXPLAIN 的輸入（第 10.6 節） |
| R-32-PLN6-5 | PLN-6 的整合測試 | 數字道路名稱（`330`、`1`、`00`、`84.0`）、不可用的道路名稱（S3）、`null`／`101`／`合成站12`／含「數字＋單位」的站（代號標籤）都 PASS；接上單位的數字道路名稱的 Planner 文字被拒絕；模板與 Planner 文字各自 PASS 時 `final_output` PASS（第 10.6 節） |
| R-32-KB-1 | G-KB | 由 R-32-KB-2 取代（第 10.8 節） |
| R-32-KB-2 | G-KB 的 derivation | 詞彙表名稱、別名與出發錨點名稱滿足 U1～U4，否則建立失敗（第 10.6 節） |
| R-32-KB-3 | G-KB 的 derivation | 另外滿足 U4′（第 11.4 節） |
| R-32-SRC-1 | G-SRC | 由 R-32-SRC-2 修訂（第 10.8 節） |
| R-32-SRC-2 | G-SRC 的 derivation | 加油站名稱的「合格」指 `is_mask_eligible`；不合格的保留、改 `null` 或使建立失敗，由 G-SRC 寫明（第 10.6 節） |
| R-32-SRC-3 | G-SRC 的 derivation | 不滿足 U4′ 的名稱不得原樣保留（第 11.4 節） |
| R-32-RTE-1 | 路線引擎的道路名稱（SPEC-R1 NV-1；owner DA） | 不需要格式限制；第一次取得真實輸出時記錄不可用、只有數字、以數字開頭或結尾的名稱的比例（第 10.6 節） |
| R-32-RTE-2 | 同上 | 另外記錄「可用但不滿足 U4′」的名稱數；大於 0 是 TI-VAL-U4 的 trigger (a)（第 11.4 節） |
| R-32-DOC-1 | G-DOC | 規則 5 是樣式比對；不寫成說明中的所有數字都已驗證（第 4.2 節） |
| R-32-DOC-2 | G-DOC | 寫明 L1～L7 與 S3、代號標籤的行為（第 10.6 節） |
| R-32-DOC-3 | G-DOC | 寫明 L8、L9；`rule5.py` 的模組說明在下一次修改 `rule5.py` 的 Ticket 中一併補上（第 11.4 節） |
| R-32-SIA-1 | SPEC-VAL、SPEC-PLN 的 SIA | 核對 CL-VAL-1～15 與第 10.8 節的取代關係；INV-T 不得記為窮舉；核對 CL-PLN-4（第 10.6 節） |
| R-32-SIA-2 | SPEC-VAL 的 SIA | 核對 L8、L9 與 TI-VAL-U4 已記錄（第 11.4 節） |
| TI-VAL-U4 | Design Authority | U4′ 的收緊；trigger：R-32-RTE-2 發現這種名稱、之後修改 `rule5.py` 步驟 3 的 Ticket、或 acceptor 要求（第 11.1 節）。現在不執行 |
| L1～L9 | G-DOC、SIA、PLN | 規則 5 的限制（第 10.4 節 L1～L7；第 11.4 節 L8、L9）；L1～L5 已在 `rule5.py` 的模組說明，L8、L9 依 R-32-DOC-3 |

### 16.6 結案

- Issue #32（VAL-3）完成：R2 的 blocking finding R2-32-01 經 targeted correction 後由唯一一次 Alternate Review 判定 RESOLVED，verdict CLOSURE；沒有未解的 blocking finding；已 route 的 design questions（QDA-32-01～05、BLOCKED-32-1 與 C-11～C-14、QDA-R2-32-01、QDA-R2-32-02 與 C-16、QDA-ALT-32-01、C-18）都有 decision（decision record 第 2、8、10、11 節）；TI-VAL-U4 是 tracked item，不是 #32 的完成條件。Ticket closure 的判定由 Orchestrator 依 orch-default §7 進行。
- 最終 audit subject：**`998bf9a`**（程式 `aa42756`）；之後只有 record-only 的變更（run record、Alternate record `899cc5b`、DA 第 11 節 `1f8f25e`，以及本節）。本節寫入前的 HEAD 是 `1f8f25e`；本節在另一個 record-only commit。
- 沒有 push。
