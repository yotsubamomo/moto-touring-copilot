# Worklog — Issue #29（SPEC-CON CON-2）Plan Schema 與交叉檢查（`src/moto_copilot/plan/schema.py`、`validate.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #29（SPEC-CON CON-2），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(9) 都有測試證據（第 7 節 E-2），full pytest 全數通過（E-1）。Concerns 都不阻擋（第 8 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `482e11a`（派工時的 HEAD）；實作 commit 見第 6 節。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **Ticket**：Issue #29 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-con-2-body.md`）以 `sha256sum` 重算為 `cc7c08a634d04160e48f0902ee55b7f84a2fceb9fcffab4b971359911c09d9df`，等於派工內容與 run record 第 4 節的值；內文的第 6.0、6.2 節與 `derivation-spec-con.md` 的同名節相同（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-CON v1（`docs/governance/records/decisions/derivation-spec-con.md`，commit `284e33b`）全文，特別是第 4.1 節 RV-\*、第 4.2 節 DD-CON-1～3、第 4.6 節 SC-1～SC-7、第 4.7 節 V-1～V-16、第 6.0 節（禁令、FM-6、E-1～E-7）、第 6.2 節（範圍、AC(1)～(9)、排除、高風險類別 H-2、H-3、H-4）、第 7、8 節。
- **引用的上位文字**：SPEC-001 §2（型別、時間、缺值、隱私）、§3、§4.1～§4.13（欄位表與其下的規則）、§5.2、§5.3、§6、§7.2、§7.3、§9 的 S1～S10、S16。
- **共用部分**：`derivation-spec-pln.md` 第 3 節（boundary）、第 4.2 節 GD-3（V-9 引用的座標對定義）、第 4.10 節（FM-6）、第 9.2 節（TI-RTE-CON-1、C-26-3 由本 Ticket 以 SC-4 承接）。
- **CON-1**：`src/moto_copilot/plan/`（`tables.py`、`texts.py`、`display.py`、`__init__.py`）與 `docs/governance/records/worklog/issue-28.md`（含 R1-28-01 的教訓：錯誤訊息與例外的 `args` 不回顯輸入值）。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；Implementation Profile default-v2 §3～§5、§9；治理本文 §3.5、§3.7、§3.8。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a61fe625e5a03b45b.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: CON-2 (#29)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a61fe625e5a03b45b`，worklog commit 之前的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 138 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.2）**：新增 `src/moto_copilot/plan/schema.py`（SC-1～SC-7）與 `validate.py`（V-1～V-16）；在 `plan/__init__.py` 增加匯出。新測試檔 `tests/test_plan_con2.py`；本 worklog。
- **排除（Ticket 6.2，未做）**：產生結果的程式（SPEC-PLN）；WeatherSegment（W-CON-WX；`weather` 只接受空清單）；BreakRequest（SPEC-PLN）；修改 `contracts/`。RouteSnapshot（4.14）不在 PlanResult 內，不定義。
- **沒有修改**任何既有檔案，除了範圍內的 `plan/__init__.py`；既有測試（含 `tests/test_plan_con1.py`）沒有修改。第 6.0 節「不得修改」的路徑與 FM-6 的 16 個檔都沒有變更（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀 CON-1 的程式與測試（特別是 `test_plan_con1.py` 掃描 `plan/*.py` 的 AST 檢查、`_public_values` 對公開 mapping 的檢查、fresh interpreter 的匯入檢查），以及 `contracts/schemas.py`、`contracts/validate.py` 的寫法。
3. 以 venv 的 Python 3.11.2 與 jsonschema 4.26.0 確認行為：`integer` 接受 `73.0`、`number` 接受 NaN 與 ±inf、`additionalProperties` 的訊息帶出多出的鍵名、`fromisoformat` 接受 6 位以上的小數秒（截斷）。這些決定了第 5 節的 D-2～D-4。
4. 實作 `plan/schema.py`、`plan/validate.py`，修改 `plan/__init__.py`（第 5 節）。
5. 寫 `tests/test_plan_con2.py`（第 7 節 E-2）。
6. 暫時性的 mutation checks（第 7 節），每一項以原始位元組還原，結束後以 `sha256sum -c` 核對。
7. Full pytest；commit（只在本機，沒有 push）；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。標「依原表」的是 SPEC-001 4.x 欄位表或其下規則的字面，V-\* 沒有逐字列出但 SC-2 要求「名稱、型別、可否為空依原表」。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | Schema 以 JSON Schema 2020-12 的 Python dict 撰寫，每個物件 `additionalProperties: false`、全部欄位 `required`，可為空以 `anyOf [X, null]`。列舉與固定值取自 `tables.py`（`REASON_CODES`、`REASON_CLASSES`、`SOURCE_TYPES`、`CANDIDATE_STEP_MIN`、`MAX_REPLANS`、`PLAN_SCHEMA_VERSION`、`CHECKPOINT_KIND_LABELS`）、`texts.py`（`TX_CHG` 的五種變更、`CONFLICT_FIELD_LABELS`、`ROUTE_ERROR_CODES`）與 `contracts.schemas`（三個 ID 樣式、`ROUTE_SOURCES`、`TRIP_TYPES`）；`DATETIME_PATTERN`、`DATE_PATTERN` 重用 `display.py`（CON-1 D-14） | SC-1、SC-2、SC-6；SCON-AC2 |
| D-2 | `integer` 是 Python `int`（不含 `bool`、不含 `73.0`）；`number` 是有限的 `int`／`float`（不含 `bool`、NaN、±inf）。以 `jsonschema.validators.extend` 的 type checker 實作，套用在全部的整數與數值欄位 | SC-4「寫出時是 JSON 整數（Python int）」；AC(1) 型別錯誤被拒；NaN 不是 JSON |
| D-3 | V-1 的日期時間：Schema 的 `format` 用自訂名稱 `plan-datetime`、`plan-date`，`validate.py` 以 `FormatChecker` 實作（`datetime.fromisoformat`／`date.fromisoformat`）。不符合 SC-1 樣式的字串由 `pattern` 報告，format 不重複報告 | SC-1、V-1 |
| D-4 | **訊息不回顯值（DD-CON-2）**：訊息是「V-ID: 路徑: 規則」，路徑只由 Schema 的欄位名稱與清單索引組成，規則是固定文字。V-1 不使用 jsonschema 的 `message`（它引用值與多出的鍵名），只依 keyword 與 Schema 本身的值（欄位名稱、界限）寫出規則；可為空的欄位不是 `null` 時，回報非 `null` 形式失敗的原因（例如 `breaks maximum 100`）。`validate.py` 對任何輸入都不拋出例外 | DD-CON-2；R1-28-01 的教訓；AC(8) |
| D-5 | V-2～V-16 只在 V-1 沒有違反時執行：交叉檢查假設結構合格；Schema 違反本身已使清單非空（fail closed）。V-9 也在這之後執行，因此路徑中的鍵一定是 Schema 的欄位名稱（不會回顯多出的鍵） | 4.7「先跑 SC 的 Schema，再跑下列規則」；DD-CON-2 |
| D-6 | 驗證器以 `copy.deepcopy` 的私有副本建立：匯入之後修改 `plan.schema` 的公開 dict 不會改變接受的範圍 | H-4：不能在執行時放寬守門 |
| D-7 | 非 `null` 的字串不得是空字串（`minLength: 1`），`free_text` 除外（騎士的原文，表單層級由 PLN-1 檢查）；`request_id`、`plan_id`、`ref_id`（含 `entry_ref_id`，同為詞彙表代號）是 1～64 字元、不含控制字元（`\u0000-\u001f`、`\u007f-\u009f`），樣式加 `(?!\n)` | SPEC-001 §2「缺值…不得用 0、−1 或空字串代替」；SC-1 |
| D-8 | 依原表加上的值域：`start_fuel_pct` 0～100；`duration_s`、`from_duration_s`、`to_duration_s` ≥ 1；`target_gpx_turnaround_km` ＞ 0；`round_index` 0～2；`attempt` 1～3；`rule_id` 1～5；計數（`candidates_total`、`candidates_evaluated`、`fail_counts`）、`distance_m`、`engine_time_s`、`leg_length_diff_pct` ≥ 0。油量與 `time_margin_s` 不設界限（剩餘油量可能是負數，SPEC-VAL FU-4） | 4.1、4.5、4.9、4.10、4.12 的欄位說明 |
| D-9 | PlanResponse ＝ `oneOf [PlanResult, ClarificationRequest]`（SC-7）。不合格時，若是有 `questions`、沒有 `result_kind` 的 dict，回報 ClarificationRequest 的違反，否則回報 PlanResult 的違反。ClarificationRequest 合格之後跑 V-9（它的文字可能引用行程描述的原文） | SC-7；V-9「結果中的每一個字串值」 |
| D-10 | V-2：除了 4.3 的表與 4.13 最後一段，另檢查 `route_request.trip_type` 只有 `route_error` 時可以是 `null`（依原表 4.1）；非 `route_error` 時 `replan_rounds` 1～3 筆（SC-6） | 4.1、4.3、4.13、SC-6 |
| D-11 | V-3：`completed = true` ⇒ 兩個計數相等、`failure` 是 `null`、`result_kind` 不是 `evaluation_failed`；`completed = false` ⇒ `result_kind = evaluation_failed`、`failure` 非 `null` | V-3 |
| D-12 | V-4：`(rule_id, result)` 等於 TB-2 該代碼的列；UNKNOWN 時 `reason_class` 屬於 TB-2 允許的集合、`manual_check_guidance` 等於 `guidance(rule_id, reason_class)`（TB-3 沒有這一組時另報一則）；其他結果兩者是 `null`；規則 5 只有 PASS／FAIL。另檢查每個候選的 `rule_results` 恰好是規則 1～4 各一筆（4.5「規則 1–4 各一筆」；SC-6 只限定 4 筆）。`explanation.rule5` 也套用 V-4 | V-4、4.5、4.6 |
| D-13 | V-5 收集的參照：每個候選每條規則的 `evidence_ids`、`fuel_plan.profile_evidence_id`、非 `null` 的 `station_evidence_id`、`explanation.rule5.evidence_ids`、`route.route_evidence_id` | V-5 |
| D-14 | V-6 依 TB-4：對應的時間欄位必須有值、其他兩個是 `null`；`local_config` 的 `version` 必須有值；`simulated` ⇔ `source_type = simulated`。V-7：`data_mode = snapshot` 時沒有 `live_api`；`EV-ETA`、`EV-PROFILE` 不論模式都不是 `live_api`（`validate_evidence` 也檢查這一半） | V-6、V-7、TB-4 |
| D-15 | V-8 的「依路線順序」以 `checkpoint_id` 的 CP 編號嚴格遞增判定（SPEC-001 §2：依路線順序由 01 起編），並要求檢查點屬於 `adopted_conditions.route_id` 的路線。`UNKNOWN` 的檢查點本身可以有值，之後的 `fuel_on_arrival_pct`、`fuel_on_arrival_l` 都必須是 `null`。沒有檢查「第一個是 start、最後一個是 end」（V-8 沒有寫） | V-8、§2 ID 列、4.7 |
| D-16 | V-9：每個字串先做 NFKC（全形數字、全形斜線也算）。座標對依 GD-3：相鄰兩個小數之間只有逗號、頓號、斜線或空白，各至少 3 位小數，一個絕對值 ≤ 90、另一個 ≤ 180（兩種順序）；`.gpx` 以 `casefold` 比對；磁碟代號與 `/`、`\` 開頭在去掉開頭空白之後判定。`plan` 不能匯入 `planner`（DD-CON-1），所以 GD-3 在 `validate.py` 自己實作（見 C-4） | V-9；GD-3；DD-CON-1 |
| D-17 | V-10：4.12 的跨欄位表（`snapshot_id`、`freeway_check`、`engine_time_s`、`leg_length_diff_*`、`route_request.target_gpx_ref` 的有值或 `null`）；`freeway_check` 不是 `fail`；`leg_length_diff_flag = (pct > 2)`。另依原表 4.12：`turnaround_checkpoint_id` 在來回行程有值、單向行程是 `null`（契約 2 不變條件 4 保證來回行程恰有一個折返點） | V-10、4.12 |
| D-18 | V-11 依 7.2 由規則 1～4 推得狀態。V-12：推薦的候選存在、在最後一輪（`replan_rounds` 最後一筆的 `round_index`）、不是 INFEASIBLE、最後一輪沒有依 7.3（狀態，其次 `departure_time` 較晚）排名更高的候選；同狀態同時間的候選不算更高。另檢查 `result_kind = infeasible` 時最後一輪沒有不是 INFEASIBLE 的候選（4.3「顯示 INFEASIBLE」與 7.3；否則有可用候選卻宣稱不可行，H-4 的不能顯示狀態的組合） | V-11、V-12、7.2、7.3、4.3 |
| D-19 | V-13：`plan_id` 不重複；候選的 `round_index` 有對應的輪；`replan_rounds[k].round_index = k`；最後一筆以外的 `stop_reason` 是 `null`；第 0 輪 `changes` 空、`change_summary` 是 `null`；其他輪 `changes` 非空，`change_summary` 有值（依原表 4.9：只有第 0 輪為 `null`）。**沒有**要求最後一筆一定有 `stop_reason`（見 C-1） **（更新，cycle 1 correction，R-29-1：「沒有要求最後一筆一定有 `stop_reason`」已由 CL-CON-1 取代。最後一筆現在依 `result_kind` 檢查：`plan`、`output_validation_error` 是 `found`；`infeasible` 是 `max_replans`（若且唯若 3 輪）、`no_valid_change` 或 `not_materially_different`（只在 1 或 2 輪）；`evaluation_failed` 每一輪都是 `null`；`found` 時最後一輪至少有一個不是 INFEASIBLE 的候選。見第 11 節。）** | V-13、4.9；CL-CON-1 |
| D-20 | V-14：`explanation` 有值時 `rule5` 是規則 5 的 PASS；`planner_text` 有值 ⇔ `planner_text_status = attached`。V-15：`time_margin_s = ⌊time_limit − eta_safe_end⌋`（秒，以 `timedelta` 的 `days × 86400 + seconds` 精確取 floor，負數也正確）；`eta_safe_end` 是 `null` ⇔ `time_margin_s` 是 `null` | V-14、V-15 |
| D-21 | V-16：`adopted_conditions.route_id = route.route_id`（`route` 有值時）；`breaks`、`refuel_stops` 的檢查點以 `route_id + "-CP"` 為前綴（`route_id` 是 `null` 時任何一筆都是違反）；每個加油停留恰有一筆同檢查點的 `purpose = refuel` 休息，每筆加油休息恰有一個加油停留；一個檢查點最多一筆休息；`latest_arrival` 晚於 `earliest_departure`；`kind ≠ road` 的 PlaceRef 的 `entry_ref_id` 是 `null`（`road` 可以是 `null`，例如 route_error 時） | V-16、4.1 |
| D-22 | `plan/__init__.py` 匯出三個函式與 `schema`、`validate` 兩個模組，**不**在 `plan` 層級匯出 Schema dict：CON-1 的 `test_the_public_mappings_are_all_fixed_tables` 要求 `plan` 的公開 mapping 都是 `FixedTable`；Schema dict 經 `plan.schema.<名稱>` 使用 | 範圍「在 `__init__.py` 增加匯出」；不修改既有測試 |
| D-23 | 測試的 SCON-AC2 檢查讀取 SPEC-001 §4.1～§4.13 的欄位表（依章節標題與粗體物件名稱定位，不依行號），比對每個物件的欄位集合等於 Schema 的欄位加上 SC-5 的不輸出欄位；`unplaced_breaks` 已從 4.1 的表刪除，只在 SC-5 的清單與 Schema 的拒絕測試中出現 | SCON-AC2 |

## 6. Artifacts

| 檔案 | 內容 |
| --- | --- |
| `src/moto_copilot/plan/schema.py`（新增） | SC-1 的值（`DATETIME`、`DATE`、`SHORT_ID`、ID 樣式、`TARGET_GPX_REF_PATTERN`）；SC-2 的全部物件（`PLACE_REF`、`ROUTE_REQUEST`、`BREAK_ARRANGEMENT`、`REFUEL_STOP`、`CONFLICT_NOTICE`、`PLAN_REQUEST`、`EVALUATION`、`RULE_RESULT`、`FUEL_CHECKPOINT`、`FUEL_PLAN`、`CANDIDATE`、`ARRANGEMENT_CHANGE`、`REPLAN_ROUND`、`CITATION`、`EXPLANATION`、`RULE5_ATTEMPT`、`INFEASIBILITY_REPORT`、`EVIDENCE`、`ROUTE_SUMMARY`、`ROUTE_ERROR`、`PLAN_RESULT`）；SC-3 `weather`；SC-4 `ridden_share_pct`；SC-5 `NOT_OUTPUT_FIELDS`；SC-6；SC-7 `CLARIFICATION_QUESTION`、`CLARIFICATION_REQUEST`、`PLAN_RESPONSE`；列舉的 tuple |
| `src/moto_copilot/plan/validate.py`（新增） | `validate_plan_response`、`validate_rule_result`、`validate_evidence`；V-1（type checker、format checker、不回顯的訊息）與 V-2～V-16 |
| `src/moto_copilot/plan/__init__.py`（修改） | 模組說明；匯出 `validate_plan_response`、`validate_rule_result`、`validate_evidence`、`schema`、`validate` |
| `tests/test_plan_con2.py`（新增） | 第 7 節 E-2 |

Commit：`fe7cddd`（`[Modify] – Add the Plan Schema and cross-field checks to the plan package (CON-2)`），只在本機，沒有 push。四個檔在 index 與工作目錄都是 LF（`git ls-files --eol`：`i/lf w/lf`）。

## 7. Verification

### E-1 pytest（subject `fe7cddd`，工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`。沒有新增 xfail 或 skip。完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
................................................................         [100%]
5608 passed in 244.07s (0:04:04)
```

`5608` ＝ #28 結案時的 `5048` ＋ `tests/test_plan_con2.py` 的 556 個＋ CON-1 既有的參數化 AST 檢查自動涵蓋兩個新檔而多出的 4 個（`test_plan_imports_only_what_dd_con_1_allows`、`test_plan_opens_and_writes_no_file_and_logs_nothing` 各 `[schema.py]`、`[validate.py]`）。CON-1 與 CON-2 的測試檔一起執行：`659 passed`。

### E-2 AC 對測試（全部 PASS，於 `fe7cddd`；`tests/test_plan_con2.py`）

| AC | 內容（SPEC-CON ID；SPEC-001 S 編號） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | 每一種 `result_kind` 各一個合格的合成 PlanResult（5 種，且等於 Schema 的列舉）與 ClarificationRequest 通過；另有 `target_gpx`、`trip`、單向三種路線（SC-7、V-1；S1） | `test_each_result_kind_passes`（5 例）、`test_every_result_kind_of_the_schema_has_a_passing_case`、`test_other_route_shapes_pass`（3 例）、`test_clarification_request_passes`、`test_plan_response_is_one_of_the_two` | PASS |
| (1) | 缺必填欄位（12 個位置，訊息寫出缺的欄位名稱）、ClarificationRequest 缺欄位、多出欄位（15 個物件）、型別錯誤（19 例：字串數字、`bool`、NaN、inf、`0.0` 當整數、tuple 當清單、`null`） | `test_a_missing_required_field_is_rejected`、`test_a_missing_field_of_a_clarification_is_rejected`、`test_an_extra_field_is_rejected`、`test_a_wrong_type_is_rejected` | PASS |
| (1) | 沒有時區、`+09:00`、`Z`、`+00:00`、結尾換行、空白代替 `T`、少秒、`2026-02-30`、`24:00`、`08:60`、全形數字、空字串（12 種 × 5 個時間欄位）；日期 `2026-02-30`、`2026-13-01` 等被拒，訊息是 `not a real date or date and time`；閏日與小數秒通過（SC-1、V-1） | `test_a_datetime_without_the_plus_8_offset_or_that_does_not_exist_is_rejected`（60 例）、`test_a_date_that_does_not_exist_is_rejected`、`test_real_times_with_fractions_and_a_leap_day_pass` | PASS |
| (1) SC-1 | ID 樣式（大寫、結尾換行、長度、65 字元、空字串、`\n`、`\x00`、`\x85`、非 ASCII 合法、`entry_ref_id` 的 tab、`evidence_id` 小寫）；樣式等於 `contracts.schemas` 與 `tables` 的常數 | `test_sc1_id_patterns`（17 例）、`test_sc1_patterns_are_the_contract_and_table_patterns` | PASS |
| (1) SC-2、SC-6、SC-7 | `adopted` 不是 `form`、`verified`／`auto_executed` 不是 `false`（含 `0`）、`step_min ≠ 15`、版本不是 `"0.2"`、`R3_AREA_UNMAPPED`、表外分類、`attempt` 0／4、`round_index` 3、油量 −0.1／100.5、`duration_s` 0、折返 0 km、空字串、負的里程差都被拒；`free_text` 空字串與 `null`、負的剩餘油量、`llm_declared`、`none`、`NO_CANDIDATES` 通過；`rule_results` 3 筆與 5 筆、`replan_rounds` 4 筆被拒；ClarificationRequest 的 `questions` 空、`break_location`、`options` 空清單或空字串或字串被拒，五個 `topic` 都通過 | `test_sc2_sc6_values`（33 例）、`test_sc6_counts`、`test_sc7_clarification_shape` | PASS |
| (2) | V-2～V-16 每一條至少一個違反案例（共 129 例：V-2 19、V-3 6、V-4 13、V-5 7、V-6 9、V-7 3、V-8 9、V-10 21、V-11 4、V-12 7、V-13 8、V-14 5、V-15 5、V-16 13；V-9 見 AC(7)），每例先確認原物件合格、變更後 Schema 仍合格，再確認訊息含該 V-ID；且每一條都有案例的集合等於 V-2～V-16 | `test_each_cross_check_rejects_its_violation`（129 例）、`test_every_cross_check_has_violation_cases` | PASS |
| (2) | 每一條至少一個合格案例（35 例＋每一種 `result_kind` 的基準物件）：例如 `R1_DUSK_UNAVAILABLE` 配 `SOURCE_ERROR` 或 `NO_SOURCE`、`UNKNOWN` 的加油站本身保留數值而之後是 `null`、里程差 2.0 配 `false` 與 2.1 配 `true`、同狀態同時間的候選、晚出發的 INFEASIBLE 不影響推薦、負的餘裕、小數秒的 floor（0.5 秒 → 0、−0.5 秒 → −1）、`road` 的 `entry_ref_id` 是 `null` | `test_each_cross_check_accepts_its_passing_case`（35 例）、`test_every_cross_check_has_a_passing_case` | PASS |
| (2) | 訊息的形狀一律是「V-ID: 路徑: 規則」；Schema 不合格時不跑交叉檢查 | `test_every_message_has_the_v_id_path_rule_shape`、`test_cross_checks_run_only_on_a_schema_valid_object` | PASS |
| (3) | SC-3：`weather` 有任何一筆（`{}`、合成的路段、字串、`null`、`0`、`[]`）就被拒絕，訊息 `breaks maxItems 0`；`null` 也被拒；Schema 是 `{"type": "array", "maxItems": 0}` | `test_sc3_weather_with_any_item_is_rejected`（6 例）、`test_sc3_weather_is_an_empty_list` | PASS |
| (4) | SC-4：`73`、`0`、`100`、`null` 通過；`73.5`、`101`、`-1`、`73.0`、`True`、`"73"`、NaN 被拒，訊息只在 `route/ridden_share_pct`，並寫出違反的界限或型別 | `test_sc4_ridden_share_pct`（11 例）、`test_sc4_messages_name_the_broken_bound` | PASS |
| (5) | SC-5：`time_limit_basis`、`overrun_s`、`representative.label`、`representative.basis`、`explanation.origin`、`unplaced_breaks` 出現時各被拒，訊息恰好一則；`NOT_OUTPUT_FIELDS` 與 Schema 一致 | `test_sc5_a_field_that_is_not_output_is_rejected`（6 例）、`test_sc5_list_matches_the_schema` | PASS |
| (6) | V-4：`R1_DUSK_UNAVAILABLE` 配 `MISSING_INPUT` 被拒（兩則：分類不在 TB-2 允許的集合、TB-3 沒有這一組）；UNKNOWN 而 `manual_check_guidance` 少一個字（尾或頭）被拒；`validate_rule_result` 同樣 | `test_ac6_messages`、`test_each_cross_check_rejects_its_violation[V-4-26]`、`[V-4-27]`、`test_validate_rule_result` | PASS |
| (7) | V-9：「24.1234, 120.5678」、`C:\x.gpx`、`/home/x` 被拒，另有 15 種（反序、斜線、頓號、無空白、負數、全形、`.GPX`、`\\server`、開頭空白、全形斜線…）× 5 個位置；「台 9 線」「國道 3 號」通過，另有「台 9 線 120.5 公里處」「12.5, 30.25」、兩位小數、超出範圍的數對等 15 種；ClarificationRequest、`validate_rule_result`、`validate_evidence` 也掃描；一個字串的多個問題各一則（S10） | `test_v9_rejects_coordinates_gpx_and_paths`（90 例）、`test_v9_accepts_road_names_and_other_text`（15 例）、`test_v9_scans_clarifications_rule_results_and_evidence`、`test_v9_names_each_problem` | PASS |
| (8) | 違反訊息不含被檢查的值：46 個含 `SENTINEL7731` 或 `7731` 的錯誤輸入（多出的鍵與非字串鍵、列舉、樣式、不存在的日期、界限、型別、NaN、錯誤代碼、指引、不存在的證據、重複的 `plan_id`、推薦、座標與路徑、餘裕、`weather`、`adopted`、里程差、`UNKNOWN` 之後的油量、他路線的檢查點、`entry_ref_id`、控制字元、根層級的字串／數字／清單／dict、ClarificationRequest）與 13 個 `validate_rule_result`／`validate_evidence` 的輸入：每一則訊息都不含 `SENTINEL` 或 `7731`；16 種奇怪的輸入（`None`、`bytes`、`set`、`object()`…）三個函式都不拋出例外、回傳 V-1 | `test_messages_do_not_echo_the_checked_value`（46 例）、`test_rule_result_and_evidence_messages_do_not_echo_the_checked_value`、`test_no_function_raises_for_odd_input` | PASS |
| (9) | AST 檢查同 CON-1 AC(6)：CON-1 的參數化檢查（glob `plan/*.py`）涵蓋兩個新檔；另以 CON-1 的檢查器明確檢查兩檔的匯入與檔案／log 操作，並列出 `validate.py` 的頂層匯入只有標準函式庫、`jsonschema` 與 `moto_copilot`（`schema.py` 只匯入 `contracts.schemas`、`plan.display`、`plan.tables`、`plan.texts`）；fresh interpreter 匯入 `moto_copilot.plan` 載入 `schema`、`validate`、`jsonschema`，沒有任何 CON-1 禁止清單中的模組 | `test_plan_con1.py::test_plan_imports_only_what_dd_con_1_allows[schema.py]`、`[validate.py]`、`test_plan_opens_and_writes_no_file_and_logs_nothing[schema.py]`、`[validate.py]`、`test_plan_has_no_subpackages_outside_the_static_check`、`test_importing_plan_loads_no_forbidden_module`；`test_con2_modules_pass_the_con1_static_checks`（2 例）、`test_con2_imports_are_what_dd_con_1_allows`、`test_importing_plan_loads_the_con2_modules_and_nothing_forbidden` | PASS |
| SCON-AC2 | SPEC-001 §4.1～§4.13 的 19 張欄位表（讀取原文件，依標題與粗體物件名稱定位）與 Schema 的欄位集合相同（加上 SC-5 的不輸出欄位），每個物件 `additionalProperties: false` 且全部 `required`；ClarificationRequest、InfeasibilityReport 的巢狀欄位與 Citation 的行內欄位相同；列舉等於 `tables`、`texts`、`contracts.schemas` 的鍵；Schema 本身是合格的 2020-12 Schema | `test_every_spec_field_is_in_the_schema_or_listed_as_not_output`（19 例）、`test_nested_spec_fields`、`test_enumerations_come_from_the_tables`、`test_schemas_are_valid_2020_12_schemas` | PASS |
| H-4、D-2、D-6 | 修改公開的 Schema dict 不會放寬驗證；`integer`／`number` 的型別判定 | `test_changing_the_public_schema_dicts_does_not_change_validation`、`test_the_number_and_integer_types` | PASS |
| E-7 | `schema.py`、`validate.py` 以 CON-1 的禁用詞掃描（字串常數、docstring、註解）：沒有禁用詞 | `test_con2_wording_follows_e7`（2 例） | PASS |
| 匯出 | `plan` 匯出三個函式與兩個模組；CON-1 的公開 mapping 檢查仍通過（Schema dict 沒有在 `plan` 層級匯出） | `test_package_exports_the_con2_names`、`test_plan_con1.py::test_the_public_mappings_are_all_fixed_tables` | PASS |

SPEC-001 的 S 編號：S1（AC(1)）、S2（V-2）、S3（V-3）、S4、S5（V-4）、S6（V-5）、S7（V-6）、S8（V-7）、S9（V-8）、S10（V-9）、S16（V-10）。S3 的「結果的文字中沒有『最晚的可行出發時間』」與 S14 的 `message`／`actions` 和 5.5 相同屬產生結果的程式（SPEC-PLN），本 Ticket 只檢查結構。

### E-3 合成資料

測試只用合成的值：路線代號 `RS-0a1b2c3d4e`、`RG-0a1b2c3d4e`、`R01`、`RS-ffffffffff`；合成的地點名稱（「合成出發錨點」「合成公路」「合成地標」「合成地名」）；合成日 `2026-11-21` 的時間；公開的道路名稱寫法（「台 9 線」「縣道 136」「國道 3 號」）。diff 中符合座標對樣式的字串只有 V-9 的測試輸入：AC(7) 與 GD-3 原文的範例「24.1234, 120.5678」與其變形（反序、斜線、頓號、負數、全形、`124.1234`／`95.1234` 等超出範圍的數對），以及由 sentinel 組成的「24.7731, 120.7731」；都不是由私有資料導出的值，也不對應任何真實位置的指定。沒有讀 `data/`、任何 GPX、保留行程或 `.env`；測試讀取的檔案只有 `docs/spec/SPEC-001-plan-schema.md`（經 `test_plan_con1` 的常數）與 `src/moto_copilot/plan/*.py`。

### E-4 沒有網路請求，沒有 LLM 呼叫

`plan/` 沒有網路程式（AC(9) 的 AST 與 fresh interpreter 檢查）。測試唯一的子程序是本機的 `python -c "import moto_copilot.plan …"`。diff 中沒有 `anthropic`、`httpx`、`requests`、`urllib`、`socket`。沒有建立 Anthropic client，沒有 API 支出。

### E-5 既有檔案與「不得修改」的路徑

```text
$ git diff --stat 482e11a..fe7cddd
 src/moto_copilot/plan/__init__.py |   15 +-
 src/moto_copilot/plan/schema.py   |  370 ++++++++++
 src/moto_copilot/plan/validate.py |  705 ++++++++++++++++++
 tests/test_plan_con2.py           | 1459 +++++++++++++++++++++++++++++++++++++
 4 files changed, 2546 insertions(+), 3 deletions(-)

$ git diff --name-only 482e11a..fe7cddd -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）
```

另以 `git diff --name-only 482e11a..fe7cddd -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py ANALYSIS_PLAN.md` 核對：空。`git diff --name-status`：`plan/__init__.py` 是 `M`（範圍內），其他三個是 `A`；既有測試沒有修改。`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`*.key`、`data/raw/`、`data/private/`、`data/bmw/`。staged 清單在 commit 前核對過，沒有 `.env`、GPX、`data/` 或 `docs/review/ui-delta-review-20261120.zip`。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-2（V-9：結果中不出現座標與路徑的守門）**

- V-9 掃描 PlanResult 與 ClarificationRequest 中的**每一個**字串值（遞迴走過全部 dict 與清單），也用在 `validate_rule_result`、`validate_evidence`；字串先做 NFKC，所以全形的數字、逗號與斜線也會被抓到；路徑判定先去掉開頭空白。案例見 E-2 AC(7)（90＋15 例）。mutation M18～M21、M36 確認每一個部分都有測試抓到。
- 守門不回顯：V-9 的訊息只寫路徑與三種固定的問題名稱，不寫出字串本身（AC(8) 的 `24.7731, 120.7731`、`C:\SENTINEL7731.gpx`、`/SENTINEL7731` 案例）。V-9 只在 Schema 合格之後執行，所以路徑中的鍵都是 Schema 的欄位名稱。
- Ticket 把 V-9 標為高風險 record 3.2 第 3、4 項的同類（結果中不出現座標與路徑的守門）。本 Ticket 本身沒有新增開檔、寫檔、對外送出或產生衍生輸出的程式（AC(9)），所以第 1、2、5、6 項不適用；fixture 中的座標樣式（第 4 項）只有 E-3 所列的合成範例。
- 限制：V-9 只比對 GD-3 的樣式、`.gpx` 與路徑開頭，不保證字串中沒有私人地址（與 SPEC-001 §2「本機輸入保護只比對樣式」相同）；GD-1、GD-2 的門牌樣式不在 V-9 內（V-9 沒有寫）。

**H-3（V-6、V-7：模擬與真實資料的標示）**

- V-6：每一種 `source_type` 只有 TB-4 對應的時間欄位有值（`simulated`、`local_config` 三個都是 `null`），`local_config` 必須有 `version`，`simulated` ⇔ `source_type = simulated`（雙向都測：模擬的來源標為 `false`、快照標為 `true` 都被拒）。V-7：Snapshot Mode 沒有 `live_api`；`EV-ETA`、`EV-PROFILE` 在任何模式都不是 `live_api`。案例 V-6 9 例、V-7 3 例與 `test_validate_evidence`；mutation M14、M15 被抓到。
- 用語（E-7）：新檔沒有禁用詞（測試掃描）；本 worklog 只陳述實際執行的測試結果；沒有 E1 Lite、E2 或真實 API 的結果；合成資料的結果沒有寫成產品表現。

**H-4（V-2、V-3、V-8、V-11：不能顯示狀態的組合、缺漏的 `null` 傳遞）**

- V-2 依 4.3 的表逐一檢查五種 `result_kind` 的六個欄位（有值或 `null`），`route_error` 的完整形狀依 4.13；`plan`、`output_validation_error` 一定要有推薦，`infeasible`、`evaluation_failed`、`route_error` 一定沒有推薦與說明（19 例）。V-3：`completed = false` 只能出現在 `evaluation_failed`，而且一定有 `failure`；`completed = true` 時兩個計數相等（6 例）。V-12 另擋「`infeasible` 卻有可用的候選」（D-18）。
- V-8：`UNKNOWN` 的加油站之後兩個剩餘油量欄位都必須是 `null`（只把一個改成 `null` 仍被拒）；V-15：`eta_safe_end` 是 `null` ⇔ `time_margin_s` 是 `null`；沒有任何規則以預設值補上缺欄位。
- V-11：每個候選的 `plan_status` 由規則 1～4 依 7.2 推得（FAIL 優先於 UNKNOWN；FAIL＋UNKNOWN 標成 CONDITIONAL 被拒）；V-4 確認每個候選恰好有規則 1～4 各一筆，規則 5 不能混入。
- Fail closed：任何 Schema 違反都有訊息（交叉檢查不在不合格的結構上執行）；三個函式對任何輸入都不拋出例外（AC(8)）；公開的 Schema dict 在執行時被修改也不會放寬驗證（D-6）。mutation M8～M11、M16、M24～M26、M29、M34、M35、M38 被抓到。

H-1 不是 Ticket 標示的類別；本次變更不涉及憑證、付費呼叫或外部端點（判定依高風險 record 3.1，沒有一項符合）。

### Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_con2.py` 執行：每一項只改 `schema.py` 或 `validate.py` 的一處，執行 `pytest tests/test_plan_con2.py tests/test_plan_con1.py`，再以原始位元組還原；全部結束後 `sha256sum -c` 確認六個 `plan/*.py` 與 `tests/test_plan_con2.py` 都與 mutation 前相同（全部 `OK`）。44 項全部 **KILLED**：

| # | Mutation | 抓到的測試（舉例） |
| --- | --- | --- |
| M1 | SC-3：`weather` 拿掉 `maxItems: 0` | `test_sc3_weather_with_any_item_is_rejected` |
| M2 | SC-4：`ridden_share_pct` 改為 `number` | `test_sc4_ridden_share_pct[73.5-False]`、`[73.0-False]` |
| M3 | `integer` 接受 `73.0` | `test_a_wrong_type_is_rejected`、`test_sc4_ridden_share_pct[73.0-False]` |
| M4 | `number` 接受 NaN | `test_a_wrong_type_is_rejected[…nan]`、`test_the_number_and_integer_types` |
| M5 | 物件 `additionalProperties: true` | `test_an_extra_field_is_rejected`（等 50 個） |
| M6 | 時間欄位沒有 `format` | `test_a_datetime_…_rejected['2026-02-30T08:00:00+08:00'-…]` |
| M7 | 日期的 format 一律通過 | `test_a_date_that_does_not_exist_is_rejected` |
| M8 | V-2：`plan` 不要求推薦 | `test_each_result_kind_passes[plan]`（等 254 個） |
| M9 | V-2：非 `route_error` 的 `trip_type` 可為 `null` | `test_each_cross_check_rejects_its_violation[V-2-5]` |
| M10 | V-3：不比較兩個計數 | `[V-3-19]` |
| M11 | V-4：不檢查分類是否在 TB-2 允許的集合 | `test_ac6_messages` |
| M12 | V-4：指引以前綴比對（少一個字也過） | `[V-4-26]`、`[V-4-27]`、`test_validate_rule_result` |
| M13 | V-5：允許重複的 `evidence_id` | `[V-5-43]` |
| M14 | V-6：不檢查 `simulated` | `[V-6-51]`、`[V-6-53]`、`test_validate_evidence` |
| M15 | V-7：Snapshot Mode 允許 `live_api` | `[V-7-54]` |
| M16 | V-8：`UNKNOWN` 的加油站本身也要求 `null` | `test_each_cross_check_accepts_its_passing_case[V-8-13]` |
| M17 | V-8：允許 `waypoint` | `[V-8-57]` |
| M18 | V-9：座標要 4 位小數 | `test_v9_rejects_…['24.123/120.567']` 等 |
| M19 | V-9：不做 NFKC | `test_v9_rejects_…`（全形） |
| M20 | V-9：`.gpx` 區分大小寫 | `test_v9_rejects_…['合成.GPX']` 等 |
| M21 | V-9：不去掉開頭空白 | `test_v9_rejects_…[' /home/x']` |
| M22 | V-10：旗標以 `≥ 2` 判定 | `[V-10-73]`、`test_each_cross_check_accepts_its_passing_case[V-10-16]` |
| M23 | V-10：允許 `freeway_check = fail` | `[V-10-67]` |
| M24 | V-11：忽略 UNKNOWN | `test_each_result_kind_passes[plan]`（等 257 個） |
| M25 | V-12：只依出發時間排名 | `test_each_result_kind_passes[plan]`（等 257 個） |
| M26 | V-12：`infeasible` 允許可用的候選 | `[V-12-97]` |
| M27 | V-13：允許重複的 `plan_id` | `[V-13-98]`、`test_messages_do_not_echo_…[case-21]` |
| M28 | V-14：不檢查 `planner_text` 與狀態 | `[V-14-106]`～`[V-14-108]` |
| M29 | V-15：四捨五入代替 floor | `[V-15-115]`、`test_each_cross_check_accepts_its_passing_case[V-15-31]` |
| M30 | V-16：加油停留可以沒有加油休息 | `[V-16-120]` |
| M31 | V-16：期限可以等於最早出發 | `[V-16-124]` |
| M32 | V-1 使用 jsonschema 的 `message`（回顯值） | `test_a_missing_required_field_is_rejected`（等 134 個） |
| M33 | V-4 的訊息附上被檢查的指引 | `test_ac6_messages`、`test_validate_rule_result`、`test_messages_do_not_echo_…[case-18]` |
| M34 | 驗證器不用私有副本 | `test_changing_the_public_schema_dicts_does_not_change_validation` |
| M35 | Schema 不合格時仍跑交叉檢查 | `test_a_missing_required_field_is_rejected`（等 23 個） |
| M36 | ClarificationRequest 不跑 V-9 | `test_v9_scans_clarifications_rule_results_and_evidence` |
| M37 | `reason_code` 的列舉加入 `R3_AREA_UNMAPPED` | `test_sc2_sc6_values[…R3_AREA_UNMAPPED…]`、`test_enumerations_come_from_the_tables`、`test_validate_rule_result` |
| M38 | V-4：不檢查規則 1～4 各一筆 | `[V-4-34]`、`[V-4-35]` |
| M39 | `validate.py` 匯入 `logging` | `test_con2_modules_pass_the_con1_static_checks[validate.py]`、`test_plan_con1.py::test_plan_imports_only_what_dd_con_1_allows[validate.py]` |
| M40 | `step_min` 不固定為 15 | `test_sc2_sc6_values[…step_min-30]`、`test_enumerations_come_from_the_tables` |
| M41 | V-10：單向行程允許折返點 | `[V-10-77]` |
| M42 | V-16：`landmark` 允許 `entry_ref_id` | `[V-16-126]`、`[V-16-127]` |
| M43 | 短 ID 允許控制字元 | `test_sc1_id_patterns[…'REQ\\n'…]` 等 |
| M44 | V-13：第 0 輪允許變更 | `[V-13-102]` |

（只寫方括號的是 `test_each_cross_check_rejects_its_violation` 的參數 ID：V-ID 與案例在 `VIOLATIONS` 中的序號。第一次執行之後，把 `test_sc2_sc6_values`、`test_sc5_a_field_that_is_not_output_is_rejected`、`test_every_spec_field_is_in_the_schema_or_listed_as_not_output` 的參數 ID 改成不含函式位址的固定名稱（案例與斷言沒有改變），所以在 commit `fe7cddd` 上以同一個腳本重跑：44 項仍全部 KILLED，還原後 `sha256sum -c` 全部 `OK`，`git diff fe7cddd -- src tests` 為空。）

### E-7 用語

程式、Schema、例外與違反訊息、測試與本 worklog 都沒有把保守估計稱為 P90 或任何百分位數，沒有把降雨機率 ≥70% 的提醒寫成官方警特報，沒有宣稱個人配速比 Google Maps 或一般導航準，沒有把折返判斷或任何門檻寫成已驗證，沒有宣稱檔案只留在使用者的電腦上，沒有把國道檢查寫成道路主管機關的驗證；合成資料的測試結果沒有寫成產品表現。禁用詞只出現在本 worklog 引述 E-7 本身的這一段。

## 8. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | V-13「只有最後一筆有 `stop_reason`」：本實作只要求最後一筆以外是 `null`，**沒有**要求最後一筆一定有值，因為 `evaluation_failed` 時四個 `stop_reason` 都不適用（D-19）。若 DA 的意思是 `plan`／`infeasible`／`output_validation_error` 的最後一輪必須有值，需要寫定，以及 `evaluation_failed` 時的值 **（更新，cycle 1 correction：DA 已裁決（QDA-29-01，`decision-20261120-issue29-qda.md`；`derivation-spec-con.md` §13 CL-CON-1），依 R-29-1 實作於第 11 節；本 concern 已處置，不再未決。）** | Design Authority（已裁決） |
| C-2 | V-9 掃描結果中的每一個字串，包括 `adopted_conditions.free_text`、ConflictNotice 的 `free_text_value` 與追問文字中的原文。這些原文只通過 GD-1～GD-3（PLN-1），GD 不擋 `.gpx` 或以 `/` 開頭的寫法；騎士的行程描述若含這類寫法，PLN-6 的 AS-7 會因 V-9 拋出 `PlanResultInvalid`，不產生結果（fail closed，但騎士只會看到失敗）。是否要讓 PLN-1 的表單檢查也擋這兩種寫法，或接受這個行為，屬 SPEC-PLN 的決定 | Design Authority（SPEC-PLN） |
| C-3 | SC-6／V-2 要求非 `route_error` 的結果有 1～3 筆 `replan_rounds`。評估在第一個候選之前失敗（例如 TX-STEP「路線目錄的準備」）的 `evaluation_failed`，產生者仍須寫出一筆第 0 輪（`candidates_evaluated = 0`），否則 AS-7 會拒絕。這是 SC-6 的字面，提醒 PLN-3／PLN-6 | Orchestrator（PLN-3、PLN-6 派工時告知） |
| C-4 | V-9 的 GD-3 座標對在 `plan/validate.py` 自己實作（`plan` 不能匯入 `planner`，DD-CON-1）；PLN-1 的 `planner/guard.py` 會另寫一份。兩份語義必須相同（目前以 GD-3 的範例與 D-16 的細節實作：NFKC、可有正負號、相鄰兩個小數）。`planner` 可以匯入 `moto_copilot.plan`（DD-PLN-3），PLN-1 若要重用，需要把函式公開（目前是私有的 `_coordinate_pairs`），那是 `plan` 的修改，不在 PLN-1 的範圍 | Design Authority（PLN-1 的範圍與重用方式） |
| C-5 | 依原表或 fail closed 加上的檢查（D-7、D-8、D-10 的 `trip_type`、D-12 的規則 1～4 各一筆、D-15 的同一路線、D-17 的折返點、D-18 的 `infeasible`、D-19 的 `change_summary`）都寫在 V-\* 的訊息之下，但 V-\* 沒有逐字列出。Reviewer 若認為其中任何一項超出契約，屬 DA 的裁決 | Design Authority（只在有爭議時） |
| C-6 | V-\* 沒有要求、本 Ticket 也沒有檢查：`representative.plan_id` 指向最後一輪的候選、`fail_counts` 與候選一致、`ReplanRound.best_status`／`candidates_evaluated` 與候選一致、`route_error.message`／`actions` 與 5.5 相同（S14）、`route.trip_type` 與 `route_request.trip_type` 相同、RS- 路線的 hex 與 `snapshot_id` 相同、`fuel_plan.checkpoints` 首尾是 start／end。它們屬產生結果的程式（SPEC-PLN、SPEC-VAL）或尚未寫定；SIA 不應記為 CON-2 已涵蓋 | Design Authority（SIA 時判定是否需要） |
| C-7 | `test_plan_con2.py` 讀取 SPEC-001 §4.1～§4.13 的欄位表（SCON-AC2）。G-DOC 若修改這些表的欄位，Schema 與測試要同步（與 #28 C-5 同類） | Orchestrator（G-DOC 排程時告知） |
| C-8 | Python 3.11 的 `datetime.fromisoformat` 接受 6 位以上的小數秒並截斷到微秒；SC-1 的樣式允許任意位數。V-15 的 floor 在截斷之後計算，差距小於 1 微秒，不影響整數秒的結果 | 無需動作（記錄） |

## 9. Audit status

Formal：每張 Ticket 的 independent audit 必要（Bindings 第 5 節；高風險類別 H-2、H-3、H-4，R1 依高風險 record §5 的最低核對範圍）。**尚未進行**；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。

## 10. Remaining work

- Independent audit（R1）與其後的 disposition：Orchestrator。
- Ticket closure：Orchestrator 依 orch-default §7。SPEC-CON 的 Spec Integration Audit（CON-1、CON-2 兩張 Ticket）在本 Ticket 結案後。
- 沒有未完成的必要實作或驗證。沒有 push、沒有 PR（RB-1）。

## 11. Targeted correction：cycle 1（R1-29-01～03、R-29-1～R-29-3）

本節之前的各節維持 R1 前的原文，只有第 5 節 D-19 與第 8 節 C-1 依 R-29-1 加上標明「更新」的附註。第 5 節 D-20 與第 8 節 C-8 中「差距小於 1 微秒，不影響整數秒的結果」的陳述**不正確**（R1-29-01 的反例），由本節 11.2 的 R1-29-01 取代；為了不改寫 R1 前的紀錄，原文保留。

### 11.1 Findings、裁決與派工

- Audit record：`docs/governance/records/audit/issue-29-c1-r1.md`（commit `60597ee`），`Verdict: BLOCKING`。第 2 節三個 Medium、blocking findings：**R1-29-01**（SC-1 允許任意位數的小數秒，`datetime` 截斷到微秒，V-12、V-15、V-16 判斷失真）、**R1-29-02**（`Evaluation.step_min` 只有 `const`，`15.0` 通過）、**R1-29-03**（`10 ** 5000` 等 malformed 輸入使三個公開 validator 拋出 `ValueError`）。第 6 節：C-1、C-2 是 routing signals（QDA-29-01、QDA-29-02），C-3～C-7 在契約內，C-8 併入 R1-29-01。
- DA 裁決：`docs/governance/records/decisions/decision-20261120-issue29-qda.md`（commit `9370ce0`）第 3.1 節 R-29-1～R-29-3；`derivation-spec-con.md` §13 CL-CON-1、CL-CON-2。
- 派工：Orchestrator 以 SendMessage 續派同一個 Executor（agentId `a61fe625e5a03b45b`）做 targeted correction（治理 §4.3）。範圍：`plan/validate.py`、`schema.py`、`__init__.py`、`texts.py`、`tests/test_plan_con2.py`，以及 R-29-3 需要時的 `tests/test_plan_con1.py`。原派工的其他規則不變。
- 自我觀測（correction commit 之後）：assistant 訊息 (`claude-opus-5-5`, `high`) 200 則，集合仍只有 1 個元素；**不是派工者的核對**。沒有派工任何 subagent。

### 11.2 修改（commit `5341fad`）

| ID | 檔案 | 修改 |
| --- | --- | --- |
| R1-29-01 | `plan/validate.py` | 移除 `_dt`（`datetime.fromisoformat` 截斷）。新增 `_whole_seconds(value)`：只以 `fromisoformat` 解析去掉小數的部分（`value[:19] + "+08:00"`），得到距 epoch 的整數秒；`_instant(value)`：（整數秒, 去掉結尾 0 的小數位數字串），兩個這樣的數字串以字串順序比較等於它們所寫的小數的大小，所以不會遺失任何位數，也不把長數字串轉成 `int`；`_floor_seconds_between(later, earlier)`：整數秒的差減去「較晚者的小數較小時的 1」，是精確的 floor（兩個小數都在 [0, 1)）。V-12 的排名、V-15 的 floor、V-16 的嚴格比較改用它們。V-1 的 `plan-datetime` format 也改為只解析去掉小數的部分（小數的位數已由 SC-1 的 `pattern` 限定為數字），所以任意長的小數都是真實的日期時間。SC-1 的接受範圍沒有改變 |
| R1-29-02 | `plan/schema.py` | `step_min` ＝ `{"type": "integer", "const": 15}`：嚴格的整數型別（D-2）與固定值同時成立；`15.0`、`True` 被拒，JSON round-trip 後的 `15.0` 也被拒。整數 type checker 沒有放寬 |
| R1-29-03 | `plan/validate.py` | 三個 `validate_*` 以 `_never_raises` 包裝：任何 `Exception`（例如 jsonschema 以 `repr` 建立內部訊息時超過 Python 的整數字串長度限制、超過遞迴上限的巢狀、`repr`／`==`／`hash` 會拋出的物件）都變成一則固定的 `UNCHECKABLE`＝「`V-1: (root): the object cannot be checked against the Schema`」；例外本身、訊息與 chain 都不回傳、不保存。沒有修改 Python 的整數字串限制或遞迴上限，沒有放寬 Schema |
| R-29-1 | `plan/validate.py` | V-13 新增 `_last_stop_reason`（CL-CON-1）：(a) `plan`、`output_validation_error` 最後一輪必須是 `found`；(b) `infeasible` 必須是 `max_replans`、`no_valid_change`、`not_materially_different` 之一，`max_replans` 只在 3 輪，3 輪時必須是 `max_replans`；(c) `evaluation_failed` 最後一輪是 `null`（較早的輪已由既有規則要求 `null`）；(d) `found` 時最後一輪至少有一個不是 INFEASIBLE 的候選。既有的「最後一輪以外是 `null`」保留。訊息只寫路徑 `replan_rounds/<k>/stop_reason` 與固定文字 |
| R-29-2 | `plan/validate.py`、`plan/__init__.py` | 公開 `has_coordinate_pair`、`has_gpx_name`、`starts_like_path`，各自在函式內先做 NFKC，語義與 D-16 相同；不是 `str` 時拋出固定文字的 `TypeError`（「`<name> takes a str`」，不回顯值）。`_privacy_problems` 改為依序呼叫這三個函式，問題名稱與順序不變。`plan/__init__.py` 匯出三者 |
| R-29-3 | `plan/texts.py`、`tests/test_plan_con1.py` | `texts.py` 只增加 `TX_GUARD_FILE`（文字與 DA record R-29-3 逐字相同），沒有修改既有常數或模組說明。`tests/test_plan_con1.py` 只在 `TEXT_CONSTANT_NAMES` 加入 `"TX_GUARD_FILE"` 一行（見 11.5 C-9） |
| — | `tests/test_plan_con2.py` | `test_enumerations_come_from_the_tables` 對 `step_min` 的斷言改為 `{"type": "integer", "const": 15}`（R1-29-02 的要求）；新增 11.3 的測試。其他既有測試（含全部 V-9 測試）沒有修改 |

### 11.3 測試（`tests/test_plan_con2.py`）

| Finding／delta | 測試 | 內容 |
| --- | --- | --- |
| R1-29-01 | `test_r1_29_01_reviewer_probes` | R1 record 的四個 probe：`17:00:00.0000001`／`.0000002` 時 `time_margin_s = -1` 通過、`0` 被 V-15 拒；`08:00:00.0000001`／`.0000002` 出發的兩個 FEASIBLE，推薦前者被 V-12 拒、推薦後者通過；`earliest_departure`／`latest_arrival` 差 0.0000001 秒通過，數值相等（`.0000001` 與 `.00000010`）被 V-16 拒 |
| R1-29-01 | `test_v15_floor_is_exact_for_any_fraction`（9 例）、`test_v12_v16_compare_long_fractions_exactly`、`test_long_fractions_are_real_datetimes`、`test_instant_keys` | 20 位與 40 位小數、相等的小數（結尾 0）、跨午夜、跨日的 floor，每例正確值通過、加 1 被 V-15 拒；5001 位小數的 V-12、V-16（超過整數字串限制的長度）；6000 位小數的 `created_at` 通過、`2026-02-30` 加長小數被 V-1 拒；`_instant` 的順序與相等 |
| R1-29-02 | `test_r1_29_02_step_min_is_the_int_15`（7 例）、`test_step_min_15_0_after_a_json_round_trip` | `15` 通過；`15.0`、`True`、`"15"`、`30`、`None`、`15.5` 只在 `evaluation/step_min` 被 V-1 拒，JSON round-trip 後結果相同 |
| R1-29-03 | `test_r1_29_03_reviewer_probes`、`test_r1_29_03_no_public_validator_raises`、`test_uncheckable_is_one_fixed_message`、`test_a_huge_int_in_an_unbounded_field_is_checked_without_echo` | R1 record 的三個 probe（`10 ** 5000` 放在 `created_at`、`rule_id`、`source`）；8 個位置 × 5 種值（`±10 ** 5000`、`repr`／`==`／`hash` 都拋出的物件、5000 層的清單與 dict）、大整數鍵、根層級的大整數與 100000 層巢狀、ClarificationRequest 的大整數，以及 RuleResult、Evidence 各 12 例：三個函式都回傳非空、以 `V-1: ` 開頭、不含 sentinel 的清單；100000 層巢狀恰好得到 `UNCHECKABLE`；無界欄位（`time_margin_s`）中的大整數由 V-15 回報而不回顯，`distance_m` 的大整數合格 |
| R-29-1 (a)～(d) | `test_r_29_1_v13_rejects`（14 例）、`test_r_29_1_v13_accepts`（9 例）、`test_r_29_1_every_part_has_both_cases`、`test_r_29_1_earlier_rounds_stay_null` | (a) `plan` 以 `null`／`max_replans`／`no_valid_change` 結束、`output_validation_error` 以 `null`／`not_materially_different` 結束被拒，基準通過；(b) 2 輪 `max_replans`、`null`、`found`、3 輪 `no_valid_change`／`not_materially_different` 被拒，2 輪 `no_valid_change`、2 輪 `not_materially_different`、1 輪 `no_valid_change`、3 輪 `max_replans` 通過；(c) `evaluation_failed` 以 `found`／`no_valid_change` 結束被拒，基準與「第一個候選之前中止」（第 0 輪 `candidates_evaluated = 0`、`NO_CANDIDATES`）通過；(d) 最後一輪全是 INFEASIBLE 而 `found` 被拒，只有一個可用候選時通過；每一部分都有違反與合格案例 |
| R-29-2 | `test_r_29_2_predicates`（24 例）、`test_r_29_2_predicates_apply_nfkc_themselves`、`test_r_29_2_predicates_are_exported_and_reject_non_strings_without_echo`、`test_r_29_2_v9_calls_the_public_predicates` | 三個函式各自的正反例（含全形的數字、句點、斜線、反斜線與冒號，`.GPX`，開頭空白，`C:/x` 不算，句中的 `/tmp/a` 不算）；每例 `_privacy_problems` 等於三個函式依序的結果；原文與 NFKC 後的結果相同；三者由 `plan` 匯出、非 `str` 拋出固定文字的 `TypeError`；V-9 實際呼叫這三個公開函式。既有 V-9 測試（`test_v9_*`，90＋15＋2 例）沒有修改，全部通過 |
| R-29-3 | `test_r_29_3_tx_guard_file_is_verbatim`、`test_r_29_3_tx_guard_file_follows_e7_and_the_other_texts_are_unchanged` | 讀取 DA record 的 R-29-3 列，抽出「…」中的文字與常數逐字相同；沒有欄位、前後空白；E-7 禁用詞掃描（常數與整個 `texts.py`）；`texts` 的公開常數都在 CON-1 的清單內 |

`tests/test_plan_con2.py` 單獨執行：`635 passed`；CON-1 與 CON-2 一起：`738 passed`。

### 11.4 Mutation checks（暫時性；self-verification，不是 audit）

以 `C:/Users/yotsu/AppData/Local/Temp/claude/8019b8ae4c4de958/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/scratchpad/mutate_con2_c1.py` 在 correction 的程式上執行（commit 前；與 `5341fad` 相同的檔案）：每一項只改一處，執行 `pytest tests/test_plan_con2.py tests/test_plan_con1.py`，以原始位元組還原；全部結束後 `sha256sum -c` 確認六個 `plan/*.py`、`tests/test_plan_con2.py`、`tests/test_plan_con1.py` 都與 mutation 前相同（全部 `OK`）。**67 項全部 KILLED**：

- 第 7 節原有的 M1～M44 全部重跑。目標程式已移動的 8 項改寫成同義的 mutation：M19（`_nfkc` 不做 NFKC）、M20（`has_gpx_name` 不 casefold）、M21（`starts_like_path` 不去開頭空白）、M25（排名只用 `_instant` 的時間）、M29（V-15 只用整數秒的差）、M31（V-16 以 `>=` 比較 `_instant`）、M40（`step_min` 改為 `COUNT`）；其他 37 項原樣。44 項全部 KILLED。
- 新增 23 項：

| # | Mutation | 抓到的測試（舉例） |
| --- | --- | --- |
| N1 | R1-29-01：小數只留 6 位 | `test_r1_29_01_reviewer_probes`、`test_v15_floor_is_exact_for_any_fraction` |
| N2 | R1-29-01：保留結尾的 0 | `test_r1_29_01_reviewer_probes`、`test_instant_keys` |
| N3 | R1-29-01：floor 忽略小數 | `[V-15-115]`、`test_each_cross_check_accepts_its_passing_case[V-15-30]` 等 9 個 |
| N4 | R1-29-01：floor 以 `<=` 判斷 | `test_each_result_kind_passes` 等 307 個 |
| N5 | R1-29-01：datetime 的 format 不檢查日期是否存在 | `test_a_datetime_…['2026-02-30T08:00:00+08:00'-…]` 等 11 個 |
| N6 | R1-29-02：`step_min` 只有 `const` | `test_r1_29_02_step_min_is_the_int_15[15.0-False]`、`test_step_min_15_0_after_a_json_round_trip`、`test_enumerations_come_from_the_tables` |
| N7 | R1-29-03：不攔例外 | `test_r1_29_03_reviewer_probes`、`test_r1_29_03_no_public_validator_raises`、`test_uncheckable_is_one_fixed_message` |
| N8 | R1-29-03：例外變成空清單（fail open） | 同上 |
| N9 | R1-29-03：訊息附上例外的 args | `test_r1_29_03_no_public_validator_raises`、`test_uncheckable_is_one_fixed_message` |
| N10 | R-29-1(a) 拿掉 | `test_r_29_1_v13_rejects[a-0]`～`[a-4]` |
| N11 | R-29-1(b)：少於 3 輪也允許 `max_replans` | `[b-5]` |
| N12 | R-29-1(b)：3 輪允許其他值 | `[b-8]`、`[b-9]` |
| N13 | R-29-1(b)：`infeasible` 允許 `null` | `[b-6]` |
| N14 | R-29-1(c) 拿掉 | `[c-10]`、`[c-11]` |
| N15 | R-29-1(d) 拿掉 | `[d-12]`、`[d-13]` |
| N16 | R-29-2：`has_gpx_name` 不做 NFKC | `test_r_29_2_predicates['合成．ＧＰＸ'…]`、`test_r_29_2_predicates_apply_nfkc_themselves` |
| N17 | R-29-2：`has_coordinate_pair` 不做 NFKC | `test_v9_rejects_…`（全形）等 8 個 |
| N18 | R-29-2：V-9 的問題順序改變 | `test_v9_names_each_problem`、`test_r_29_2_predicates[…]` |
| N19 | R-29-2：`TypeError` 回顯值 | `test_r_29_2_predicates_are_exported_and_reject_non_strings_without_echo` |
| N20 | R-29-2：V-9 不經 `has_gpx_name` | `test_r_29_2_v9_calls_the_public_predicates` |
| N21 | R-29-2：接受非 `str` | `test_r_29_2_predicates_are_exported_and_reject_non_strings_without_echo` |
| N22 | R-29-3：`TX_GUARD_FILE` 改一個字 | `test_r_29_3_tx_guard_file_is_verbatim` |
| N23 | R-29-3：`TX_GUARD_FILE` 不存在 | `test_r_29_3_tx_guard_file_is_verbatim` 等 3 個 |

### 11.5 新的 concern

| # | Concern | Owner |
| --- | --- | --- |
| C-9 | DA record 第 3.1 節寫「CON-1（#28）的既有測試不得修改」，第 5 節寫「CON-1 的既有測試不變」；但 CON-1 的 `test_texts_module_has_no_text_constant_that_is_not_checked_above` 以集合相等核對 `texts` 的全部公開常數，R-29-3 加入 `TX_GUARD_FILE` 後它必然失敗。Orchestrator 的派工明確授權「CON-1 測試若列舉 `texts.py` 的常數，最小幅度擴充並在 worklog 說明」。因此只在 `TEXT_CONSTANT_NAMES` 加一行 `"TX_GUARD_FILE"`；檢查本身（集合相等）沒有放寬，`TX_GUARD_FILE` 的逐字核對在 `test_plan_con2.py`。請 DA 確認這一行與第 3.1 節的意圖一致 | Design Authority（確認） |

C-1 已由 QDA-29-01 處置（第 8 節的更新）；C-8 由 R1-29-01 取代（本節開頭）。其餘 C-2～C-7 依 R1 record 第 6 節與 DA record 的處置，本次不動作。

### 11.6 Verification

- Full pytest（subject `5341fad`，工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 的修改之外乾淨），`.venv/Scripts/python.exe -m pytest -q`。沒有新增 xfail 或 skip。完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
.......................................................................  [100%]
5687 passed in 235.14s (0:03:55)
```

- `git diff --stat 9370ce0..5341fad`（`c167da7` 是 Orchestrator 自己的 run record commit，不是本 correction 的修改）：

  ```text
   .../records/run/run-20261120-oc1-run4.md           |   5 +
   src/moto_copilot/plan/__init__.py                  |  12 +-
   src/moto_copilot/plan/schema.py                    |   2 +-
   src/moto_copilot/plan/texts.py                     |   7 +
   src/moto_copilot/plan/validate.py                  | 150 ++++++--
   tests/test_plan_con1.py                            |   1 +
   tests/test_plan_con2.py                            | 403 ++++++++++++++++++++-
   7 files changed, 556 insertions(+), 24 deletions(-)
  ```

- FM-6：`git diff --name-only 9370ce0..5341fad -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 為空；第 6.0 節其他「不得修改」的路徑也為空。只改了派工允許的六個檔；`git ls-files --eol` 都是 `i/lf w/lf`。`tests/test_plan_con1.py` 的 diff 只有一行（C-9）；`texts.py` 的 diff 只有新增 `TX_GUARD_FILE` 與它的說明字串。
- E-3、E-4：新測試只用合成值與 sentinel（`SENTINEL7731`、`10 ** 5000`、合成日的時間）；沒有網路、沒有 LLM、沒有讀 `data/`。
- E-7：新增的程式、文字與測試沒有禁用詞（diff 掃描與 `test_r_29_3_…_follows_e7…`、`test_con2_wording_follows_e7`）。
- 高風險：H-2（V-9 的行為不變，三個判斷式公開；既有 V-9 測試全部通過）、H-3（`TX_GUARD_FILE` 逐字，符合 E-7）、H-4（時間比較與 floor 精確；`stop_reason` 依 CL-CON-1 fail closed；malformed 輸入一律得到 V-1 而不是例外或空清單）。

### 11.7 狀態

- Correction commit：`5341fad`；本節在另外的 record-only commit。沒有 push。
- R1-29-01～03 的 closure 由 Reviewer 判定（R2）；本 worklog 不宣告 closure。

## 12. R2 closure review 與結案

本節依 dispatcher（Orchestrator）記錄的 audit evidence 轉錄（run record `run-20261120-oc1-run4.md` 的事件 14、15）；Executor 另以 `sha256sum` 與 `git log` 核對了 R2 record 的雜湊與 commit。本節之前的各節維持原文。

| 項目 | 內容 |
| --- | --- |
| R1 | Record `docs/governance/records/audit/issue-29-c1-r1.md`（commit `60597ee`）。Verdict：**BLOCKING**（R1-29-01、R1-29-02、R1-29-03，都是 Medium）；routing signals QDA-29-01（C-1）、QDA-29-02（C-2） |
| DA 裁決 | `docs/governance/records/decisions/decision-20261120-issue29-qda.md`（commit `9370ce0`；第 1～6 節，R-29-1～R-29-3、R-29-PLN\*）；`derivation-spec-con.md` §13 CL-CON-1、CL-CON-2 |
| Correction | `5341fad`（R1-29-01～03 與 R-29-1～3 的 targeted correction）；worklog 第 11 節在 `a7f68f6` |
| R2 | Codex `gpt-6.1-sol`／`high`，worktree `cx29r2`（detached `a7f68f6`），thread `01a1f99c-881d-7eb2-bc02-295ae614b796`，`turn_context` 相符（事件 14）。Record `docs/governance/records/audit/issue-29-c1-r2.md`（commit `e5c55c7`，SHA-256 `01d3a6604ae4cbb21a4e79c396c0379a3018e760f5f90264f1c7c5db5182f9b1`，本 Executor 重算相同）。Verdict：**PASS**——R1-29-01～03 RESOLVED；R-29-1～3 符合；沒有新的 implementation finding；另有 routing signal QDA-29-03（C-9） |
| QDA-29-03 | `decision-20261120-issue29-qda.md` 第 7 節（commit `eb84f4b`）：R-29-3 的授權涵蓋 `tests/test_plan_con1.py` 中 `TEXT_CONSTANT_NAMES` 加入 `"TX_GUARD_FILE"` 這一行（CL-QDA-29-03）；產物不需要再改 |
| Executor binding | Dispatcher 核對本 Executor（agentId `a61fe625e5a03b45b`）的整個 session：(`claude-opus-5-5`, `high`) 214 則，集合只有 1 個元素，**符合**（事件 14）。Executor 是 Claude、Reviewer 是 Codex，但本專案不宣告 diversity 關係（Bindings 第 5 節），不主張 model diversity |

### 12.1 各 finding 與 concern 的 closure

| 項目 | Closure |
| --- | --- |
| R1-29-01（時間截斷） | **RESOLVED**（R2 §2）。R2 親自重現 R1 的四個 probe，另以 5,000 組 1～149 位小數的獨立 `Fraction` oracle 核對 floor、嚴格順序與日期存在性；第 5 節 D-20、第 8 節 C-8 的錯誤主張由第 11 節取代 |
| R1-29-02（`step_min`） | **RESOLVED**（R2 §2）。只有 `int` 15 通過，`15.0`、`"15"`、`True`、`None`、`30` 直接驗證與 JSON round-trip 都被拒 |
| R1-29-03（malformed 輸入拋出例外） | **RESOLVED**（R2 §2）。R1 的 probe 與另外三個位置、hostile 物件、正負巨大整數、循環結構都回傳固定的 V-1，沒有例外、沒有回顯 |
| R-29-1～R-29-3 | **符合**（R2 §3）：V-13 依 CL-CON-1 的 (a)～(d)；三個公開判斷式與 V-9 行為不變；`TX_GUARD_FILE` 逐字且只新增這一個常數 |
| C-1 | 已由 QDA-29-01 裁決並依 R-29-1 實作（第 8 節的更新、第 11 節） |
| C-2 | 已由 QDA-29-02 裁決：規則放在輸入端（SPEC-PLN GD-5），V-9 不放寬；之後的 Ticket 依 R-29-PLN1-1、R-29-PLN2-1 實作 |
| C-3～C-7 | 依 R1 record 第 6 節與 DA record 第 2.3 節的處置：都在契約內；C-6 的產生者不變條件交給 R-29-PLN6-2；C-3、C-7 的提醒 owner 是 Orchestrator |
| C-8 | 併入 R1-29-01，已 RESOLVED |
| C-9 | **結案**：依 QDA-29-03（CL-QDA-29-03），`tests/test_plan_con1.py` 的一行在 R-29-3 的授權內，產物不需要再改 |

### 12.2 R2 的 NOT VERIFIED／NOT RUN（R2 record 第 6 節）

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-R2-29-01 | R2 dispatch 的 binding 與 record hash、correction 的 Executor 最終 binding 在受審 run record 尚無事件 | dispatcher／Orchestrator：**已補齊**（run record 事件 14：Codex `turn_context` 相符、record SHA-256 相同；Executor 214 則符合） |
| NV-R2-29-02 | 私有 GPX、保留行程、真實騎乘資料與私人凍結內容 NOT VERIFIED；E1 Lite／E2 NOT RUN | acceptor（RB-7、正式執行授權）：仍未授權，也不是本合成資料 Ticket 的必要輸入；維持 NOT VERIFIED／NOT RUN |
| NV-R2-29-03 | 67 項 mutation self-verification 沒有由 Reviewer 重做 | Executor：它是 self-verification 的原始 evidence（第 11.4 節；腳本在 Executor 的 scratchpad），不是新增的 gate；R2 以自己的 suite、新舊版比較、sentinels 與精度 oracle 判定 |
| NV-R2-29-04 | 沒有 GitHub Issue 的原始 bytes，沒有獨立核對 byte identity | dispatcher／Orchestrator：Issue 內文的 SHA-256 `cc7c08a6…d9df` 與 run record 第 4 節相同（第 1 節）；若需要 byte artifact，由 Orchestrator 在合法的 worktree 提供 |
| NV-R2-29-05 | GD-5、LM-6 等之後的 PLN 整合、W-CON-WX、真實來源、LLM transport、UI NOT VERIFIED／NOT RUN | Design Authority 與之後 Ticket 的 Executor；真實資料與 API 的授權仍屬 acceptor。本 Ticket 只提供共用判斷式、文字與 validators |

### 12.3 交給之後 Ticket 的 tracked items（DA record 第 3.2 節）

| ID | Ticket | 要求（摘要；全文以 DA record 為準） |
| --- | --- | --- |
| R-29-PLN1-1 | PLN-1 | GD-5：`has_gpx_name` 或任一空白分開的段落 `starts_like_path` 時擋下（`free_text_has_file_name`、`TX_GUARD_FILE`）；GD-3 呼叫 `plan.has_coordinate_pair`，不另寫一份 |
| R-29-PLN2-1 | PLN-2 | UN-2a：每一個引文的三個判斷式都必須不成立，否則 `invalid_output` |
| R-29-PLN3-1 | PLN-3 | CL-PLN-2：路線目錄建立失敗是 `PreparationFailed`；之後的失敗是 `evaluation_failed` 附第 0 輪，`stop_reason` 全部 `null` |
| R-29-PLN4-1 | PLN-4 | RP-1 寫入的 `stop_reason` 符合 CL-CON-1，結果通過 R-29-1 之後的 V-13 |
| R-29-PLN5-1 | PLN-5 | LM-6 呼叫三個公開判斷式，不另寫一份 |
| R-29-PLN6-1 | PLN-6 | Outcome 增加 `PreparationFailed(message)`；整合測試 |
| R-29-PLN6-2 | PLN-6 | C-6 的產生者不變條件以整合測試證明（不是 V-\*） |

另外：#28 C-5 與本 Ticket C-7（G-DOC 修改 SPEC-001 的表時同步常數、Schema 與測試）owner 是 Orchestrator；之後在 `plan/texts.py` 新增公開常數的 Ticket，依 QDA-29-03 第 4 點只能在 `TEXT_CONSTANT_NAMES` 加入新名稱。

### 12.4 結案

- Issue #29（CON-2）完成：R1 的三個 blocking findings 經 targeted correction 後由 R2 判定 RESOLVED，沒有未解的 blocking finding；三個 routing signals（QDA-29-01～03）都已由 DA 裁決。Ticket closure 的判定由 Orchestrator 依 orch-default §7 進行。
- 最終 audit subject：`a7f68f6`（實作 `fe7cddd`、`5341fad`）；之後只有 record-only 的變更（`e5c55c7` R2 record、`eb84f4b` DA 第 7 節，以及本節）。本節寫入前的 HEAD 是 `eb84f4b`；本節在另一個 record-only commit。
- 沒有 push。
