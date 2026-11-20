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
