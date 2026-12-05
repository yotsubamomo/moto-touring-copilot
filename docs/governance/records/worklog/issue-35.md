# Worklog — Issue #35（SPEC-PLN PLN-3）路線的準備與候選的評估（`src/moto_copilot/planner/evaluate.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #35（SPEC-PLN PLN-3），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **回報 `DONE_WITH_CONCERNS`**：新增 `planner/evaluate.py` 與 `tests/test_planner_pln3.py`（102 個測試）；AC(1)～AC(8) 與每一項 follow-up 都有測試證據（第 6 節）；full pytest `9325 passed`（第 10 節）；最終 45 個 mutation 中 43 個 KILLED、2 個是等價 mutant（第 9 節）。Concerns 都不阻擋，各有 owner（第 11 節）。Independent audit 還沒有進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；派工時的 HEAD 是 `0d0d427`（Ticket BASE）。派工之後 Orchestrator 加了 record-only commit `817cea1`（run record）；實作 commit **`286f084`** 在它之後。本 worklog 在另一個 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #35 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-pln-3-body.md`）以 `sha256sum` 重算為 `b219697a8bd0943a923ea94d94a160fdada412ad7a396cb36b0694d069e156e5`，與派工內容的值相同。內文是 `derivation-spec-pln.md` 第 6.0、6.3 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub。
- **Spec**：SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`），讀了全文。特別依據：DD-PLN-1～DD-PLN-5；PD-INJ；TL-1～TL-5；第 4.6 節 EV-1～EV-9；第 4.10 節（FM-6）；第 6.0、6.3 節；第 13 節 CL-PLN-1～CL-PLN-14（特別是 CL-PLN-2、CL-PLN-10、CL-PLN-11、CL-PLN-14）。
- **共用的契約**：
  - SPEC-RTE：`get_route`、Snapshot Mode、`SnapshotStore`、`RouteCatalog`、`build_catalog`、`check_category_scheme`、`compute_ridden_share`、RI-1～RI-3、CS-4。
  - `pace.compute_eta`。
  - `contracts.validate.validate_eta_output`、`checkpoint_arrival`（後者只在測試中使用）。
  - SPEC-VAL（含 §13 CL-VAL-1）：`judge_rule1`、`judge_rule2`、`judge_rule4`、`plan_status`、`recommend`、`best_status`、`evaluation_record`；`sources.compute_fuel_plan`。
  - SPEC-CON：4.4 TX（TX-EVAL-FAIL、TX-STEP-\*、TX-CPLABEL、TX-REASON 的 ETA 細節）、SC-3、SC-6、DD-CON-2、§13 CL-CON-1。
  - SPEC-001：4.4、4.5、4.9；§9 的 D9、D10、D16、S3、S21、S46、S47、S65、S67。
- **Issue 建立之後追加的要求（TI-CON-PLN-R29，派工內容帶入；各自讀過原始 record）**：
  - **R-29-PLN3-1**（`decision-20261120-issue29-qda.md` 第 82 行；CL-PLN-2）：EV-1 的失敗是 `PreparationFailed`；EV-3、EV-4、EV-8 的失敗是 `evaluation_failed`，附第 0 輪；`candidates_total` 是 EV-5 的出發時間數；每一輪的 `candidates_evaluated` 等於該輪的候選數；`stop_reason` 全部 `null`。
  - **R-30-PLN3-1**（`decision-20261121-issue30-qda.md` 第 38 行；CL-VAL-1）：推薦候選只以 `validator.recommend` 選出；排序時只比較 `rank_key` 的回傳值；`plan_id` 由出發 `datetime` 產生。
  - **#30 worklog 的 C-6**：`judge_rule1` 的 `eta_safe_end` 是 ETA 最後一段的 `eta_safe`；要有整合測試證明來回行程以回到起點判定（D16）。**C-7**：交給 `status.py` 的是完整的 SPEC-001 4.5 候選。
  - **#31 worklog §12 的 C-2**：`checkpoint_labels` 由 `plan.checkpoint_label` 依路線目錄產生，涵蓋 `reason` 可能指名的每一個檢查點。**C-10**：`compute_fuel_plan` 只檢查它用到的欄位，完整的檢查在上游與 PLN。**C-12**：交給 `judge_rule2` 的 `FuelComputation` 必須是 `compute_fuel_plan` 的輸出本身。
  - **TI-VAL-RSV-1**（`decision-20261121-spec-val-phase-acceptance.md`）：已知問題，這裡不修。發生時當成 EV-8 的評估失敗，fail closed，不得 PASS。
  - **R-34-PLN-1、CL-PLN-10、CL-PLN-11**（`decision-20261121-issue34-qda.md`）：不修改 `planner/__init__.py`、`tests/test_planner_pln1.py`、`tests/test_planner_pln2.py`；新名稱放在 `evaluate.py` 的 `__all__`；E-9 以 AST 與 `python -I -c "import moto_copilot.planner.evaluate"` 證明。
  - **NC-34-3**（`decision-20261121-issue34-r1-qda.md`）：`BreakRequest` 必填 `place_kind`；PLN-2 的型別照原樣使用。
- **治理**：
  - `.claude/agents/gov-executor.md`。
  - Bindings m3 第 3.4、3.6、4、5、7 節。
  - `decision-20261117-high-risk-categories.md` 第 3～5 節。本 Ticket 標示 **H-4** 與 **H-2**。
- **讀過的教訓**：
  - `worklog/issue-33.md` §13；`worklog/issue-34.md` §15～§17。
  - `audit/issue-34-c1-r1.md`、`audit/issue-34-c1-r2.md`。
  - 採用的做法：類別不在步驟之間遺失；`repr`、訊息、例外 args 與例外鏈都不回顯輸入值或路線座標；畸形輸入 fail closed；評估失敗後不宣稱最晚出發時間；「所有輸入」的宣稱只限於實際測過的案例。

## 2. Executing role and binding reference

- **角色與派工**：
  - 角色是 `executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。
  - 有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：
  - 檔案：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a3aee9e0bd5f327c3.{meta.json,jsonl}`。
  - `meta.json`：`agentType` 是 `gov-executor`，`description` 是「Executor: PLN-3 (#35)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- **自我觀測**：agentId `a3aee9e0bd5f327c3`。撰寫期間觀測到 assistant 訊息 (`claude-opus-5-5`, `high`) 149 則，集合只有 1 個元素。這是 Executor 的自我觀測，不是派工者的核對；之後的訊息不在這個計數內。派工者在採用 return 前依第 3.6 節做全程核對。
- **Bounded assignments**：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，也沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍**（Ticket 6.3＋第 1 節的 follow-ups）：
  - 新增 `src/moto_copilot/planner/evaluate.py`（EV-1～EV-9、DD-PLN-5）。
  - 新增測試檔 `tests/test_planner_pln3.py`。
  - 本 worklog。
  - 沒有建立 `tests/pln_synthetic.py`：合成資料都在測試檔內，另外匯入既有測試模組的輔助內容，只讀不改：`test_integration_rte`（合成幾何、加油站、配速表、軌跡）、`test_routing_engine`（引擎替身、`gpx()`）、`test_plan_con1`、`test_plan_con2`、`test_planner_pln2`（`_imports`、`_io_violations`、`_git`、`FORBIDDEN_STDLIB`）。
- **排除**（Ticket 6.3，沒有做）：
  - 重新規劃（PLN-4）。`round_record` 接受 PLN-4 給的 `changes` 與 `change_summary`，但不驗證它們的合法性，因為那是 RP-3 的工作。
  - 結果的組裝（PLN-6）：RouteSummary、PlanRequest、Evidence 與 `Outcome` 的流程。測試中組出的 PlanResult 只是驗證用的合成外殼。
  - 規則 3 的實際判定（W-VAL-R3），以注入的 stub 代替。
- **沒有修改的路徑**：
  - `planner/__init__.py`、`guard.py`、`form.py`、`types.py`、`profile.py`、`understand.py`、`breaks.py`。
  - `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`contracts/`、`ingest/`、`pace/`。
  - `experiments/`（含 `e1_lite/`、`freeze/`、`llm_smoke_test/`）、`app/`、`ANALYSIS_PLAN.md`。
  - 既有測試、`tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、`.streamlit/`、其他 records（含 run record；沒有 stage 它）。
  - 沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。

## 4. Work performed

1. 讀第 1 節的契約、follow-up records、教訓與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀要使用的程式：
   - `routes/checkpoints.py`（`RouteCatalog`、`build_catalog`）、`routes/rebuild.py`（`check_category_scheme`）、`routes/coverage.py`。
   - `routing/source.py`（`get_route`、`AdoptedRoute`）。
   - `pace/table.py`（`compute_eta`、`build_pace_table`）、`contracts/validate.py`（`validate_eta_output`、`checkpoint_arrival`、`validate_pace_table`）、`contracts/schemas.py`（契約 3、4）。
   - `validator/`（`rules`、`rule2`、`status`、`results`）、`sources/fuel.py`。
   - `plan/`（`texts`、`tables`、`schema`）。
   - `planner/types.py`、`breaks.py`、`profile.py`。
   - 測試：`test_integration_rte.py`、`test_routing_engine.py` 的合成輔助函式；`test_planner_pln2.py` 的 E-4、E-9 做法。
3. 在 scratchpad 以合成路線試跑一次（第 0 輪 44 個候選），之後實作 `evaluate.py`，寫 `tests/test_planner_pln3.py`。
4. 暫時性的 mutation checks（第 9 節），分三輪：
   - 第一輪 43 個 mutant 中 4 個存活。其中 M33、M40 是測試缺口；補上測試，同時加入 `failed_round` 與它的兩個 mutant。
   - 第二輪只重跑存活與新增的 mutant。
   - 第三輪在最終程式上重跑全部 45 個。
   - 每一輪結束後，以 SHA-256 核對 `evaluate.py` 已還原。
5. 實作 commit `286f084`（本機，沒有 push）；在這個 subject 上執行 full pytest（第 10 節）；撰寫本 worklog。

## 5. Decisions and assumptions

都是 accepted contract 內的 HOW，沒有改變 requirement、AC、invariant 或 gate。可能需要 DA 確認的讀法另列在第 11 節。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **公開介面**（`evaluate.__all__`）：`prepare_route`、`PreparedRoute`、`PreparationFailed`、`evaluate_round`、`RoundEvaluation`、`guarded_eta`、`EvaluationError`、`failed_round`、`candidate_departures`、`candidate_plan_id`、`eta_unknown_detail`、`CANDIDATE_STEP` | R-34-PLN-1、CL-PLN-10 |
| D-2 | **`PreparationFailed` 定義在 `evaluate.py`**：`message` 只接受 U-17（`plan.texts.TX_EVALUATION_FAILED`），唯讀，`repr` 固定。PLN-6 把它當成 RN-1 的 `Outcome`，從 `evaluate` 匯入（`types.py` 不能修改） | CL-PLN-2、R-29-PLN3-1、R-29-PLN6-1 |
| D-3 | **EV-1**：路線目錄只以 `ResolvedRoute.route` 經 `build_catalog` 建立（C-27-3）。傳入的參數：配速表的 `category_scheme`、`StationInputs.fresh_stations()`（C-25-1）、版本、深拷貝的 waypoints、`name`（RT-1 由 PLN-6 給，`target_gpx` 是 None）。在這一步發生的任何 `Exception`（`CatalogError`、`SegmentingError`、讀不到 `category_scheme`、注入物件拋出的例外）都只轉成 `PreparationFailed`，不保存例外（DD-PLN-5） | EV-1、CL-PLN-2 |
| D-4 | **EV-2**：建立之後立刻把三份紀錄存成排序鍵、無空白、UTF-8 的 JSON 位元組。`records()` 與 `catalog()` 每次都產生新的 dict 與新的 `RouteCatalog`。配速表的表頭與類別在準備時深拷貝，之後每次使用前再拷貝一次 | EV-2、C-27-5 |
| D-5 | **EV-4** 的失敗不產生 `PreparationFailed`：結果仍是 `PreparedRoute`，但 `failure` 設為 TX-EVAL-FAIL（TX-STEP「配速資料涵蓋比例的計算」），`ridden_share_pct` 是 None。之後在它上面評估的每一輪都立刻是沒有候選的評估失敗；`guarded_eta` 也拒絕它。`compute_ridden_share` 的回傳值不是 0～100 的 `int`（或 None）時也當成 EV-4 失敗 | EV-4、CL-PLN-2 |
| D-6 | **EV-3**：每個候選都由 EV-2 的位元組產生一個新的 `RouteCatalog`，先 `check_category_scheme(catalog, 表頭)`，再把同一個 `catalog.route` 等物件交給 `compute_eta`，接著以 `validate_eta_output` 自我核對；不合格也是 ETA 步驟的失敗。`guarded_eta` 是同一段程式的公開版本，給 AR-2 的無休息 ETA 使用 | EV-3、EV-9、DD-PLN-3 |
| D-7 | **EV-5**：`candidate_departures` 以 `earliest + 15k` 分鐘計算，換成 `+08:00`，只取 `< latest_arrival` 的時間；沒有任何上限或截斷。`latest_arrival ≤ earliest_departure` 或沒有時區時是錯誤 | EV-5、D9、7.4 |
| D-8 | **EV-6**：<br>• `plan_id` 是出發 `datetime` 在 `+08:00` 的 `strftime('%Y%m%d-%H%M')`（R-30-PLN3-1）。<br>• `departure_time` 是出發時間的 SC-1 字串，保留原本的小數。<br>• `eta_typ_end`、`eta_safe_end` 取 `seg_index = n−1` 那一段（C-6）。<br>• `time_limit` 與 `time_margin_s` 取 `Rule1Outcome`。<br>• `fuel_plan` 是 `computation.plan`；`weather` 是 `[]`。<br>• 規則依 1、2、3、4 的順序放入 `rule_results`；`plan_status` 由 `validator.plan_status` 決定。 | EV-6、SPEC-001 4.5 |
| D-9 | **證據代號**：<br>• 規則 1：`EV-ETA`，`dusk.evidence` 不是 None 時加 `EV-DUSK`。<br>• 規則 2：`EV-ETA`、`EV-PROFILE`，有計畫加油站而且 `stations.evidence` 不是 None 時加 `EV-STATION`。<br>• 油量：`profile_evidence_id = EV-PROFILE`；`station_evidence_id` 在 `stations.evidence` 存在時是 `EV-STATION`，否則 None。<br>• 規則 4：`source_available` 時是 `["EV-ROAD"]`，照 EV-6「有來源時」的字面（見 C-3）。 | EV-6 |
| D-10 | **規則 2**：`checkpoint_labels` 是路線目錄每一個檢查點的 `checkpoint_label(name, kind, checkpoint_id)`（C-2）；`FuelComputation` 原樣交給 `judge_rule2`，不經拷貝或修改（C-10、C-12）；`eta_unknown_detail` 只在 `computation.eta_unknown` 時傳入 | #31 C-2、C-10、C-12 |
| D-11 | **規則 3**：以 `Rule3Context` 呼叫（它會深拷貝路線目錄紀錄與 ETA）。回傳值必須是 `dict`、通過 `validate_rule_result`，而且 `rule_id = 3`，否則是規則判定步驟的失敗。回傳值會被深拷貝 | TL-4 |
| D-12 | **EV-7**：依 TB-6 的順序 C1、C2、C3，只列出**路線用到**而 `speed_kmh` 是 null 的類別，k ＝ max(1, `min_segments` − `n_segments`)，以「；」相接。沒有這種類別時是錯誤，算進規則判定步驟的失敗 | EV-7、SPEC-VAL 4.3 |
| D-13 | **EV-8 的步驟對應**：<br>• ETA（TX-STEP「出發時間 {time} 的抵達時間估計」）：守門、`compute_eta`、`validate_eta_output`。<br>• 油量：`compute_fuel_plan`。<br>• 規則判定：端點時間、EV-7、規則 1～4、`plan_status`、組成候選。<br>`{time}` 是那個候選出發時間的 DF-1。例外在 `except` 中只設旗標，失敗的結果在處理區塊外組成，所以不保存例外物件、訊息或鏈。<br>失敗後停止這一輪：`candidates` 只保留之前完整評估的候選；`recommended` 是 None，不呼叫 `recommend`。 | EV-8、D10、S3、DD-PLN-5 |
| D-14 | **TL-4**：`rule3` 是沒有預設值的 keyword-only 參數；`type(rule3) is not Rule3Input` 時在讀取任何其他東西之前拋出 TypeError | TL-4 |
| D-15 | **評估前的輸入檢查**：以下情形在任何工具呼叫之前拋出固定訊息的 TypeError 或 ValueError，不產生評估結果：<br>• 參數型別錯誤，或 `start_fuel_pct` 缺少、不是有限數或不在 0～100（不以滿油代替，DESIGN §4.2）。<br>• 安排不符契約 4 或 V-16：休息不在可休息的檢查點，或在位置 0 或 n；一個檢查點有兩筆；長度不是正整數；`purpose`／`origin` 不在 4.1 的列舉；加油停留沒有恰好一筆 `refuel` 休息，或反過來。 | fail closed；H-4 |
| D-16 | **`RoundEvaluation`**：<br>• 只有 `evaluate_round` 與 `failed_round` 能建立它（以模組私有的 key 檢查）。<br>• 唯讀；`candidates` 每次讀取都是深拷貝。<br>• `best_status` 用 `validator.best_status`。<br>• `evaluation()` 用 `validator.evaluation_record(EV-5 數, 已評估數, failure)`。<br>• `round_record()`：`stop_reason` 一律 `null`；第 0 輪不接受 changes，之後各輪必須有 changes 與 `change_summary`（V-13）。<br>`PreparedRoute` 也一樣只能由本模組建立，而且唯讀。 | R-29-PLN3-1、C-27-3 |
| D-17 | **`failed_round`**：在第一個候選之前發現的失敗（例如 BR-1 的不符、`guarded_eta` 失敗）由呼叫者回報，產生沒有候選的一輪。`step_text` 只接受兩種：TX-STEP「路線目錄的準備」「配速資料涵蓋比例的計算」，或這一輪某個 EV-5 出發時間的三種候選步驟文字。要用哪一個步驟由呼叫者決定（C-1） | CL-PLN-2、BR-1 |
| D-18 | **例外鏈**：公開函式拋出的 TypeError／ValueError 會清掉 `__cause__` 與 `__context__`，即使呼叫者是在處理另一個例外時呼叫的（`_no_chain`）。`EvaluationError` 的 args 是固定的英文句子 | DD-CON-2、DD-PLN-5 |
| D-19 | **不排序候選**：模組中沒有 `sorted`、`.sort`、`rank_key`；`max`／`min` 只出現在 EV-7 的 k。安排與加油停留依路線目錄的 travel order 投影 | R-30-PLN3-1 |

## 6. E-2：AC 與 follow-ups 的測試（`tests/test_planner_pln3.py`，全部 PASS，subject `286f084`）

| AC／要求 | 測試 | 結果 |
| --- | --- | --- |
| AC(1)（SnapshotStore 在 tmp、合成 resolver、`get_route` Snapshot Mode、`ResolvedRoute.snapshot ＝ store.load(...)`；目標 GPX 位元組） | `test_ac1_round_trip_snapshot_mode_route_from_a_synthetic_resolver`、`test_ac1_target_gpx_bytes_generated_in_the_test[round_trip/one_way]`、`test_ac1_a_target_gpx_route_with_a_name_is_preparation_failed` | PASS |
| AC(2) EV-3（守門次數＝ETA 次數；同一份紀錄；scheme 不同 → 評估失敗、沒有候選、沒有 ETA） | `test_ac2_the_guard_runs_before_every_eta_on_the_same_records`（`["check","eta"]×44`，物件相同）、`test_ac2_guarded_eta_also_checks_first`、`test_ac2_a_catalog_with_another_category_scheme_fails_with_no_candidate_and_no_eta[curv-tercile-81-251（RI-1）/not-a-scheme（RI-3）]`、`test_ac2_a_pace_header_changed_after_preparation_does_not_reach_the_guard` | PASS |
| AC(3) EV-2（準備之後修改 `RouteCatalog` 的 dict，結果不變） | `test_ac3_changing_the_route_catalog_dicts_after_preparation_changes_nothing`、`test_ac3_a_candidate_taken_out_and_changed_does_not_change_the_round` | PASS |
| AC(4) EV-5、D9（44 個候選全部評估；最後一個早於 `latest_arrival`） | `test_ac4_d9_more_than_40_candidates_are_all_evaluated`、`test_ac4_the_last_candidate_is_before_latest_arrival`（3 例，含剛好落在期限）、`test_ac4_departures_in_another_offset_are_given_in_plus_8`、`test_ac4_a_window_that_is_not_one_is_an_error`（4 例） | PASS |
| AC(5) EV-6：規則 1～4 各有結果；每一個 ETA 通過 `validate_eta_output`（EV-9） | `test_ac5_rules_1_to_4_each_have_a_result_and_every_eta_passes_validate_eta_output`、`test_ac5_evidence_and_rule4_with_a_source_and_events`、`test_ac5_the_time_limit_is_the_earlier_of_dusk_and_latest_arrival` | PASS |
| AC(5) S46、S47、S65、S67（`eta_typ` 含休息長度；BreakRequest 經 PLN-2 的 `map_rider_breaks`、`arrange_round0`，依 NC-34-3 給 `place_kind`） | `test_ac5_s46_a_break_at_the_waypoint_of_a_one_way_route_is_in_eta_typ`、`test_ac5_s47_a_break_at_the_turnaround_is_in_eta_typ`、`test_ac5_s65_s67_a_return_break_maps_to_the_return_waypoint_and_is_in_eta_typ[free_text（S65）/clarification（S67 回覆「回程」之後）]` | PASS |
| AC(5) S21（路線摘要的部分：`turnaround_checkpoint_id` 指向 `turnaround`；去回都經過的站出現兩次） | `test_ac5_s21_both_station_checkpoints_and_the_turnaround_of_the_route_summary` | PASS |
| AC(6) EV-8、D10、S3（第 k 個候選的規則 3 拋出例外；`failure` 含出發時間；沒有「最晚的可行出發時間」；例外訊息不出現） | `test_ac6_rule3_raising_at_the_kth_candidate_is_an_evaluation_failure[k=1/3/44]`、`test_ac6_a_failing_step_is_named_with_the_departure`（8 個步驟）、`test_ac6_an_eta_that_does_not_pass_validate_eta_output_is_a_failure`、`test_ac6_a_rule3_result_that_is_not_a_rule3_ruleresult_is_a_failure`（4 例）、`test_ac6_rule3_gets_copies_and_its_result_is_copied`、`test_ac6_no_exception_object_or_chain_is_kept` | PASS |
| AC(7) TL-4（沒有規則 3 的輸入時不開始評估） | `test_ac7_without_the_rule3_input_the_evaluation_does_not_start`（缺參數、None、裸 callable、stub 本身、`.evaluate`；守門、ETA、油量都沒有被呼叫） | PASS |
| AC(8) E-4、E-9 | 第 7 節 | PASS |
| R-29-PLN3-1：EV-1 → `PreparationFailed` | `test_r29_a_catalog_that_cannot_be_built_is_preparation_failed`（FP-1 不合格的加油站）、`test_r29_every_ev1_failure_is_preparation_failed_and_keeps_nothing[scheme/no_scheme/no_name/raising]`、`test_r29_preparation_failed_holds_only_the_u17_text` | PASS |
| R-29-PLN3-1：EV-4 → `evaluation_failed`、第 0 輪、`candidates_evaluated = 0`、`NO_CANDIDATES` | `test_r29_an_ev4_failure_is_an_evaluation_failure_with_round_0_and_no_candidate`（真實的 `CoverageError`）、`test_r29_a_coverage_value_that_is_not_an_int_0_to_100_is_an_ev4_failure`（5 例）、`test_r29_ev4_value_is_the_one_of_compute_ridden_share_with_the_pace_trips`（50，只用表頭的 `trip_ids`） | PASS |
| R-29-PLN3-1：EV-3、EV-8 → 第 0 輪；`candidates_total` 是 EV-5 的數；每一輪 `candidates_evaluated` 等於候選數；`stop_reason` 全部 `null` | `test_ac2_a_catalog_with_another_category_scheme_fails_…`、`test_ac6_rule3_raising_…`、`test_r29_rounds_count_their_candidates_and_have_no_stop_reason`、`test_failed_round_builds_round_0_with_no_candidate_for_a_failure_found_by_the_caller` | PASS |
| R-29-PLN3-1 的結果放進合成 PlanResult 時通過 `plan.validate_plan_response`（`plan` 與 `evaluation_failed`，含第 0 輪沒有候選的情形；V-3、V-5、V-8、V-9、V-11、V-12、V-13、V-15、V-16 都被檢查） | `test_r29_round_results_fit_a_plan_result_of_both_kinds`、`test_r29_round_0_with_no_candidate_fits_an_evaluation_failed_result` | PASS |
| R-30-PLN3-1（只用 `recommend`；不拆開 `rank_key`；`plan_id` 由 `datetime` 產生） | `test_c7_and_r30_status_functions_get_complete_candidates_and_recommend_chooses`、`test_r30_the_plan_id_comes_from_the_departure_datetime`、`test_r30_plan_id_and_departure_time_of_candidates_with_seconds`（06:07:30 → `P1-20261122-0607`）、`test_r30_the_module_never_sorts_candidates_or_uses_rank_key`（AST） | PASS |
| #30 C-6（D16：抵達折返點在期限內、回到起點超過 → FAIL，以最後一段判定） | `test_c6_a_round_trip_is_judged_on_its_return_to_the_start` | PASS |
| #30 C-7（交給 `status.py` 的是完整候選） | `test_c7_and_r30_…`（每一筆有 11 個欄位與 4 筆 `rule_results`） | PASS |
| #31 C-2（每一個檢查點的 TX-CPLABEL；`reason` 指名的站使用它） | `test_c2_rule2_gets_the_label_of_every_checkpoint_of_the_route`（`R2_STATION_HOURS_UNKNOWN` 指名「Synthetic Station Out」） | PASS |
| #31 C-10、C-12（`judge_rule2` 收到的就是 `compute_fuel_plan` 的物件本身） | `test_c10_c12_rule2_gets_the_very_fuel_computation_of_compute_fuel_plan`（`is` 比較） | PASS |
| TI-VAL-RSV-1（`reserve_pct = 5e-324` → EV-8 的評估失敗，不是 PASS） | `test_ti_val_rsv_1_a_subnormal_reserve_is_an_evaluation_failure_never_a_pass` | PASS |
| EV-7 | `test_ev7_an_unknown_eta_names_the_route_categories_without_pace`（以 `build_pace_table(min_segments=10)` 建立；只列出路線上的 C1、C2，k = 4）、`test_ev7_eta_unknown_detail_counts_k_with_a_floor_of_one` | PASS |
| R-34-PLN-1、CL-PLN-10 | `test_r34_the_new_names_are_in_the_all_of_evaluate`、`test_e9_the_package_import_still_does_not_load_evaluate` | PASS |
| 評估前的輸入檢查（D-15） | `test_breaks_and_refuel_stops_are_checked_before_anything_runs`（12 例）、`test_a_break_after_a_breakable_checkpoint_at_position_0_or_n_is_refused[start/end]`、`test_the_other_inputs_are_checked_before_anything_runs`（12 例）、`test_argument_errors_have_no_chain_even_inside_a_handler`、`test_only_this_module_makes_prepared_routes_and_round_evaluations` | PASS |
| H-2、DD-PLN-5 | `test_h2_no_coordinate_reaches_a_candidate_a_record_or_a_repr`，另見第 8 節 | PASS |
| E-7、LF | `test_e7_wording`、`test_lf_line_endings[evaluate.py/test_planner_pln3.py]` | PASS |

## 7. E-1、E-3～E-9

- **E-1**：見第 10 節。沒有新增 xfail 或 skip。
- **E-3**：資料全部是合成的。
  - 幾何：以公式在 0°N、0°E 附近（公海）產生的位置（`test_integration_rte.py` 的 `OUT`、`ENGINE_BACK`、`GPX_BACK`）。
  - 引擎回應：替身產生，存在 pytest 的 tmp。
  - GPX：在測試中產生的位元組。
  - 其他：合成的加油站 `SYN-ST-*`、地名 `Synthetic *`、配速行程 `T901`～`T903`／`T999`、Profile、暮光終、路況與證據。
  - diff 中沒有真實軌跡、住家附近的座標或私人位置。
- **E-4**：每個測試都有 autouse fixture：`socket.socket.connect` 與 `socket.create_connection` 換成會拋出例外的函式；`sys.modules["anthropic"]` 換成會計數的假模組，計數在每個測試結束時必須是 0。
  - 兩者生效的證據：`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`。
  - 測試期間沒有建立 `anthropic.Anthropic`；路線引擎也沒有被呼叫（`refusing_transport`）。
- **E-5**：
  - `git diff --stat 0d0d427..286f084`：

    ```text
     .../records/run/run-20261120-oc1-run4.md           |    3 +-
     src/moto_copilot/planner/evaluate.py               |  786 ++++++++++++
     tests/test_planner_pln3.py                         | 1329 ++++++++++++++++++++
     3 files changed, 2117 insertions(+), 1 deletion(-)
    ```

    run record 那一行是 Orchestrator 的 record-only commit `817cea1`，不是本 Ticket 的變更。
  - `git diff --name-only 0d0d427..286f084 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 的輸出是空的（FM-6）。
  - `git ls-files -- 'data/*' | wc -l` 是 `0`。
- **E-6**：見第 8 節。
- **E-7**：`evaluate.py` 通過 `con1._wording_violations` 與禁用詞掃描（`test_e7_wording`）。本 worklog 的寫法：保守估計不稱為百分位數，降雨的規則不稱為官方警特報，不與 Google Maps 比較，不宣稱門檻已驗證，隱私說明不宣稱檔案只留在本機。scripted 或合成的結果不寫成 LLM、AB-1、AB-9 或 E2 的實際執行。
- **E-8**：PLN-3 不產生 PlanResult 或 ClarificationRequest，所以 E-8 的字面不適用。替代證據：把本 Ticket 的輸出放進合成的 PlanResult 外殼，以 `validate_plan_response` 檢查（第 6 節 R-29 的兩列）。外殼的組裝不是 AS-\*，也不證明 PLN-6。
- **E-9**（CL-PLN-11）：
  - AST（`test_e9_ast_evaluate_imports_only_what_dd_pln_3_allows`）：
    - 允許的匯入：標準函式庫（不含 PLN-2 測試定義的禁止清單）、`plan`、`validator`、`sources`、`routes` 的四個名稱、`pace.compute_eta`、`contracts.validate.validate_eta_output`、`planner.breaks`／`profile`／`types`。
    - 不允許：`routing`、`ingest`、`experiments`、LLM 與 HTTP 的匯入；`segment_route`、`rebuild_catalog`、`get_route`。
    - 也沒有開檔、log 或環境變數的使用。
    - 檢查器本身的正反例：`test_e9_the_pln3_import_checker_catches_what_it_must`。
  - 子行程（`test_e9_python_isolated_import_of_evaluate_loads_no_llm_and_no_http`）：
    - 執行 `python -I -c "import json, sys; sys.path.insert(0, <src>); import moto_copilot.planner.evaluate; …"`。因為 package 沒有安裝，子行程自己把 `src` 加進 `sys.path`，測試的 docstring 寫明了這一點。
    - 確認 `sys.flags.isolated == 1`。
    - `sys.modules` 中沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http.client`、`socket`、`ssl`、`experiments`、`moto_copilot.planner.llm`、`moto_copilot.routing.http_transport`。
    - `routes`、`pace`、`validator` 有載入，這是允許的。
  - `import moto_copilot.planner` 仍然不載入 `evaluate` 或 `routes`（CL-PLN-10）。
  - PLN-1、PLN-2 既有的 E-9 測試照常通過，沒有修改。

## 8. E-6：H-4、H-2 self-verification

依 `decision-20261117-high-risk-categories.md` 第 5 節的清單逐項核對。這是 self-verification，不是 audit。

**H-4（判定 3.4 第 1、3 項）**

| 項目 | 證據 |
| --- | --- |
| 配速缺漏 → UNKNOWN，不補值 | `test_ev7_…`：ETA `status = unknown` 時，端點時間與 `time_margin_s` 是 null，規則 1、2 是 `*_ETA_UNKNOWN`，狀態 CONDITIONAL，不是 FEASIBLE |
| RI 守門 fail closed | `test_ac2_…`：RI-1 與 RI-3 都使評估失敗，沒有 ETA、沒有候選；`guarded_eta` 拋出 `EvaluationError`。M01、M02、M34 KILLED |
| 每一個候選都評估，不截斷 | `test_ac4_d9_…`（44 個）；M04、M05 KILLED |
| 任何一步拋出例外 → 評估失敗，不跳過候選 | `test_ac6_…`（8 個步驟、規則 3 在 k = 1、3、44）；M08、M10 KILLED |
| 評估失敗後不宣稱最晚出發時間 | `recommended` 是 None、不呼叫 `recommend`；所有輸出字串都沒有「最晚的可行出發時間」；`evaluation().completed` 是 false。M11、M15、M16 KILLED |
| 規則 4 不預設 PASS | 沒有來源時是 `R4_NO_SOURCE`（UNKNOWN），候選是 CONDITIONAL（`test_ac5_rules_…`） |
| 不預設滿油 | `start_fuel_pct` 缺少時不開始評估（M30 KILLED） |
| 規則 3 沒有預設 | TL-4（M12 KILLED） |
| D16 | C-6 的測試；M06 KILLED |
| 騎士的休息計入 ETA | S46、S47、S65、S67；M07 KILLED |
| 不合格的規則 3 結果不會 PASS | 結果不是規則 3 的 RuleResult 時評估失敗（`test_ac6_a_rule3_result_…`）；M24 是等價 mutant，因為 `plan_status` 會再檢查一次 |
| TI-VAL-RSV-1 | 評估失敗，不是 PASS |
| 計畫狀態不能被改寫 | 本 Ticket 沒有 Planner 的輸出；`plan_status` 一律由 `validator.plan_status` 決定（M38 KILLED）。Planner 文字的影響屬 PLN-6 |
| 不能偽造「完成」的評估 | `PreparedRoute` 與 `RoundEvaluation` 只能由本模組建立（`test_only_this_module_…`） |

**H-2（判定 3.2 第 4 項的同類）**

| 項目 | 證據 |
| --- | --- |
| 路線目錄的座標不外流 | `test_h2_…`：路線目錄 `end_lat`／`end_lon` 與路線點座標的 `repr` 字串，不出現在任何候選、Evaluation、ReplanRound、`repr`、失敗文字或錯誤訊息中；沒有 LM-6 的禁止鍵；`has_coordinate_pair` 與 `has_gpx_name` 都不成立。M26 KILLED |
| 例外與鏈 | 例外物件、訊息與鏈都不保存（`test_ac6_no_exception_object_or_chain_is_kept`、`test_argument_errors_have_no_chain_even_inside_a_handler`；SECRET 字串內含座標對與 `.gpx` 路徑）。M27、M32 KILLED |
| `repr` | `PreparedRoute` 與 `RoundEvaluation` 的 `repr` 只有代號、種類與計數；`PreparationFailed()` 是固定的 |
| 錯誤訊息不回顯輸入 | 以 SECRET 檢查點代號測試，訊息不回顯它，也不含 `route_id` |
| 測試資料 | 全部合成（E-3）；只寫入 pytest 的 tmp（快照檔） |
| 資料目錄 | 沒有讀取、列出或搜尋 `data/`；沒有對任何名為 `data` 的路徑執行 `ls`、`test`、`find`；`git ls-files -- 'data/*'` 只取計數，是 0 |
| 例外：規則 3 會拿到座標 | 注入的規則 3 收到含座標的 `Rule3Context`，這是 TL-4 的設計。座標交給呼叫者注入的程式，不外送 |

## 9. Mutation checks（暫時性；self-verification，不是 audit）

- **工具**：`scratchpad/pln3/mutate.py`。每個 mutant 是對 `evaluate.py` 的字串替換；套用後執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln3.py`，再寫回原始位元組。
- **還原的證據**：最終一輪結束後，SHA-256 是 `05d3f5bdbe353e3df415a2fdda18433f47795363198a6b0c0a5431ec7a661469`，等於 commit 中的檔案；`git status` 只剩原本的未追蹤檔。
- **第一輪**（43 個 mutant）：39 個 KILLED，4 個存活。
  - M33（位置 0 或 n 的可休息檢查點，原本只被 kind 的檢查擋下）是測試缺口：補上 `test_a_break_after_a_breakable_checkpoint_at_position_0_or_n_is_refused`。
  - M40（不檢查 coverage 的值）是測試缺口：補上 `test_r29_a_coverage_value_that_is_not_an_int_0_to_100_is_an_ev4_failure`。
  - M24、M41 是等價 mutant，理由見下表。
  - 同一輪加入 `failed_round` 與它的 M44、M45。
- **最終一輪**（最終程式上的全部 45 個）：**43 個 KILLED，2 個等價**。

| ID | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- |
| M01 | 拿掉守門 | KILLED（`test_ac2_the_guard_runs_…`） |
| M02 | 守門檢查另一個 catalog | KILLED（同上，物件不同） |
| M03 | `records()` 回傳 `build_catalog` 的原物件 | KILLED（同上） |
| M04 | 候選條件改成 `<=` | KILLED（`test_ac1_round_trip_…`，45 個） |
| M05 | 截斷在 40 個 | KILLED（同上） |
| M06 | 終點時間取第一段 | KILLED（`test_ac5_rules_…`） |
| M07 | 不把休息交給 `compute_eta` | KILLED（`test_ac5_s46_…`） |
| M08 | 失敗之後繼續評估 | KILLED（`test_ac2_a_catalog_…`） |
| M09 | 失敗文字沒有時間 | KILLED（同上） |
| M10 | 油量步驟沒有標記 | KILLED（`test_ac6_a_failing_step_…[compute_fuel_plan]`） |
| M11 | 失敗之後仍然推薦 | KILLED（`test_ac6_rule3_raising_…[1]`） |
| M12 | 拿掉 TL-4 的型別檢查 | KILLED（`test_ac7_…`） |
| M13 | EV-1 只攔 ValueError | KILLED（`test_r29_every_ev1_…[no_scheme]`） |
| M14 | 忽略 EV-4 的失敗 | KILLED（`test_r29_an_ev4_…`） |
| M15 | `stop_reason = found` | KILLED（`test_ac6_rule3_raising_…`） |
| M16 | `candidates_total` 改成已評估數 | KILLED（`test_ac2_a_catalog_…`） |
| M17 | 只給計畫加油站的標籤 | KILLED（`test_c2_…`） |
| M18 | 交給規則 2 的是拷貝 | KILLED（`test_c10_c12_…`） |
| M19 | 一律加 `EV-DUSK` | KILLED（`test_ac5_evidence_…`） |
| M20 | 沒有計畫加油站也加 `EV-STATION` | KILLED（`test_ac5_rules_…`） |
| M21 | `plan_id` 含秒 | KILLED（`test_ac5_evidence_…`） |
| M22 | EV-7 列出路線之外的類別 | KILLED（`test_ev7_an_unknown_eta_…`） |
| M23 | EV-7 的 k 沒有下限 1 | KILLED（`test_ev7_eta_unknown_detail_…`） |
| M24 | 不檢查規則 3 的結果（只要是 dict） | **等價**：不合格的結果都會被 `plan_status` 的 ST-1 檢查擋下，同樣是規則判定步驟的失敗；可觀察的結果相同 |
| M25 | 不呼叫 `validate_eta_output` | KILLED（`test_ac6_a_failing_step_…[validate_eta_output]`） |
| M26 | `repr` 顯示路段 | KILLED（`test_h2_…`） |
| M27 | 失敗文字帶上例外訊息 | KILLED（`test_ac2_a_catalog_…`） |
| M28 | 評估時不看 EV-4 的失敗 | KILLED（`test_r29_an_ev4_…`） |
| M29 | 拿掉 V-16 的檢查 | KILLED（`test_breaks_and_refuel_stops_…`） |
| M30 | 出發油量 None 視為滿油 | KILLED（`test_the_other_inputs_…[start_fuel_pct-None]`） |
| M31 | EV-4 使用全部軌跡（含 T999） | KILLED（`test_r29_ev4_value_…`） |
| M32 | 保留例外鏈 | KILLED（`test_ac6_no_exception_…`） |
| M33 | 允許位置 0 或 n 的休息 | KILLED（`test_a_break_after_a_breakable_checkpoint_…[start]`） |
| M34 | 每個候選共用同一個 catalog | KILLED（`test_ac2_the_guard_runs_…`） |
| M35 | 規則 4 不引用 `EV-ROAD` | KILLED（`test_ac5_evidence_…`） |
| M36 | `time_limit` 改成 `latest_arrival` | KILLED（`test_ac5_the_time_limit_…`） |
| M37 | `round_index` 一律 0 | KILLED（`test_r29_rounds_…`） |
| M38 | `plan_status` 一律 FEASIBLE | KILLED（`test_ac5_rules_…`） |
| M39 | `PreparationFailed` 接受任何文字 | KILLED（`test_r29_preparation_failed_…`） |
| M40 | 不檢查 coverage 的值 | KILLED（`test_r29_a_coverage_value_…[101]`） |
| M41 | 不拷貝規則 3 的結果 | **等價**：`RoundEvaluation` 建立時深拷貝全部候選，讀取時也是拷貝，所以外部修改不可能影響結果 |
| M42 | 不把 waypoints 交給 `build_catalog` | KILLED（`test_ac1_round_trip_…`） |
| M43 | `guarded_eta` 忽略 EV-4 的失敗 | KILLED（`test_r29_an_ev4_…`） |
| M44 | `failed_round` 接受任何文字 | KILLED（`test_failed_round_…`） |
| M45 | `failed_round` 的 `candidates_total` 是 0 | KILLED（同上） |

## 10. E-1：full pytest（subject `286f084`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

指令：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄，Git Bash）。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
.....................................                                    [100%]
9325 passed in 139.61s (0:02:19)
```

## 11. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | **評估在第一個候選之前失敗時的 TX-STEP 由呼叫者決定**：<br>• BR-1 的不符：BR-1 寫明是「路線目錄的準備」，但它發生在路線目錄建立之後，所以 PLN-6 應以 `failed_round(..., step_text=TX_STEP_CATALOG)` 產生 `evaluation_failed`，而不是 `PreparationFailed`。<br>• AR-2 無休息 ETA 的守門失敗（`guarded_eta` 拋出 `EvaluationError`）：契約沒有寫用哪一個 TX-STEP。可行的寫法是以計算時所用出發時間的 TX-STEP-ETA。<br>PLN-6 認為需要猜測時應 route 至 DA | PLN-6 的 Executor；需要時 DA |
| C-2 | **所有 `compute_eta` 都必須經過本模組**：PLN-6 計算 AR-2 的 ETA 時必須用 `guarded_eta`，不得直接呼叫 `pace.compute_eta`（EV-3）。建議 PLN-6 以 AST 測試證明 `run.py`、`assemble.py` 沒有匯入 `compute_eta` | PLN-6 的 Executor；SPEC-PLN SIA |
| C-3 | **規則 4 的證據**：依 EV-6「有來源時 `EV-ROAD`」的字面，`source_available` 時一律引用 `EV-ROAD`。TL-3 沒有排除「有來源、`evidence` 是 None」。這種輸入會使 PLN-6 的結果在 V-5 被拒絕（fail closed），但不會給出說明 | G-SRC（TL-3 的提供者）；PLN-6；需要改變時 DA |
| C-4 | **傳遞載入**：`import moto_copilot.planner.evaluate` 經由已結案的 `routes` 載入 `moto_copilot.routing`（含 `valhalla` 的 client 模組，但不含 `http_transport`、`http.client`、`ssl`、`socket`）與 `moto_copilot.ingest`。`evaluate.py` 自己沒有匯入它們（AST 證明），CL-PLN-11 的禁止清單也都不在 `sys.modules` 中。DD-PLN-3「不匯入 `routing` 的 HTTP 與 Valhalla 模組」照字面是指主程式本身的匯入 | DA（知悉）；SPEC-PLN SIA |
| C-5 | **出發時間的小數**：<br>• 候選的 `departure_time` 保留 `earliest_departure` 的小數。<br>• `compute_eta` 的 ETA 表頭把出發時間取到最近的秒（`pace._iso`）。<br>• FM-1 沒有限制秒，所以出發時間帶秒以下時，兩者最多差 0.5 秒。<br>`plan_id` 依 `datetime` 只取到分。 | DA（知悉）；G-APP（表單只給整分鐘時不發生） |
| C-6 | **評估前的輸入錯誤直接拋出**：不合格的安排（V-16、契約 4）或缺少出發油量時，`evaluate_round` 拋出固定訊息的 TypeError／ValueError，不產生 `evaluation_failed`（D-15）。這是 fail closed，但 PLN-4、PLN-6 不得把這些例外轉成計畫。RP-3 不合格的提案應在套用前就被拒絕 | PLN-4、PLN-6 的 Executor |
| C-7 | **配速表不合契約 3** 時，是第一個候選的 ETA 步驟失敗（`compute_eta` 的檢查），不是 `PreparationFailed`。只有讀不到 `category_scheme` 的情形是 EV-1 的失敗 | DA（知悉） |
| C-8 | **TI-VAL-RSV-1**：subnormal 的 `reserve_pct` 目前在規則判定步驟成為評估失敗（測試已記錄這個行為）；producer 端的修正依該 record 的 trigger 進行 | DA（TI-VAL-RSV-1）；Orchestrator 傳遞 |
| C-9 | **候選數沒有上限**：`evaluate_round` 不截斷候選（EV-5）；24 小時的上限由 FM-2 的 `window_over_24h` 提供。PLN-6 必須先通過 `check_form` | PLN-6 的 Executor |
| C-10 | **E-8 的替代證據**：測試中的 PlanResult 外殼是為了驗證而組的，不是 AS-1～AS-8 的實作，也不證明 PLN-6 | PLN-6；SPEC-PLN SIA |
| C-11 | **`round_record` 的 `changes`**：只檢查是 dict 的清單，以及第 0 輪／之後各輪的有無（V-13）；`ArrangementChange` 的內容與 TX-CHG 由 PLN-4 負責 | PLN-4 的 Executor |

## 12. NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-35-01 | 真實騎乘資料、保留行程、真實路線引擎、真實加油站、暮光終、路況與預報 | **acceptor**（RB-3、RB-7）／G-SRC。NOT VERIFIED。本 Ticket 的結果只說明程式在合成案例上的行為 |
| NV-35-02 | 規則 3 的實際判定 | W-VAL-R3（acceptor）。NOT RUN；以注入的 stub 代替 |
| NV-35-03 | PLN-4、PLN-6 的接線（重新規劃的各輪、`Outcome`、RouteSummary、Evidence） | 之後各 Ticket 的 Executor；SPEC-PLN SIA。NOT VERIFIED |
| NV-35-04 | 真實 LLM、E1 Lite、E2 | NOT RUN（本 Ticket 不需要） |
| NV-35-05 | GitHub Issue #35 的遠端現況（沒有連網） | Orchestrator；本 worklog 只沿用 dispatch pack 原文的 SHA-256 |
| NV-35-06 | 「所有輸入」的全稱宣稱 | 不宣稱；只限於第 6、9 節實際測過的案例 |
| NV-35-07 | 本 Executor 全程的 binding | dispatcher 依 Bindings 第 3.6 節核對（第 2 節的計數只是自我觀測） |

## 13. 交付與 remaining work

- **Commits**（本機，沒有 push）：
  - 實作 `286f084`：只有 `src/moto_copilot/planner/evaluate.py` 與 `tests/test_planner_pln3.py`。
  - 本 worklog 在另一個 record-only commit。
  - 兩次 commit 前都核對過 staged 清單：沒有 `.env`、GPX 或 `data/` 的路徑；沒有 stage run record 與 `docs/review/ui-delta-review-20261120.zip`。
- **Remaining work**：independent audit（由 Orchestrator 依 Bindings 第 3.7 節派工）。第 11 節的 concerns 交給各 owner。

## 14. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 76），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 與 commit 由本 Executor 以 `sha256sum` 與 `git log` 重算，與派工內容相同。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | 原定由 Codex（`gpt-6.1-sol`／`high`）擔任 `primary_reviewer`（run record 事件 72）。Codex 在 9 次工具呼叫後回報 usage limit，依 Profile default v2.4 §6 條件 4 與 Bindings 第 3.1 節 R-PR 立刻改派，不等待解除（事件 73）。改派的 Claude path：`gov-primary-reviewer`（Opus 5.5／`high`），agentId `a2d521b6ea67a74af`，fresh context，worktree 是 detached `005c141`；派工者觀測 (`claude-opus-5-5`, `high`) 110 則，符合（事件 74）。Record `docs/governance/records/audit/issue-35-c1-r1.md`（commit `9abc62e`，SHA-256 `bb7bebed078ca69b416e1bf051e223c86142196370db578f7f93dc1ee972de59`，本 Executor 重算相同）。Subject `005c141`，BASE `817cea1`。**Verdict：PASS**。沒有 Critical、High、Medium finding；N-35-01（Low，non-blocking）；routing signals RS-35-01、RS-35-02 交 DA。依治理，沒有 blocking finding 時不需要 R2 |
| Model diversity | 這次沒有 model diversity：Executor 與 Primary 都是 `claude-opus-5-5`（R1 Assurance (b)）。本專案不宣告 diversity 關係（Bindings 第 5 節） |
| DA（RS-35-01、RS-35-02） | `docs/governance/records/decisions/decision-20261121-issue35-qda.md`（commit `66725b0`，SHA-256 `f4cd995d76262e3de0574bb4289965c9bda5404928d4efd2d2af5bbd94eaf6af`，本 Executor 重算相同）與 `derivation-spec-pln.md` §13 的 CL-PLN-15、CL-PLN-16（同一 commit）。裁決：**#35 的產物不需要修改**，R1 PASS 維持，不需要審後驗證（該 record 第 3.1 節） |
| Executor binding | Orchestrator 核對本 Executor（agentId `a3aee9e0bd5f327c3`）實作階段的全程：(`claude-opus-5-5`, `high`) 183 則，集合只有 1 個元素，**符合**（run record 事件 71）。第 2 節寫的 149 則是撰寫當時的自我觀測 |

### 14.1 R1 的 finding 與 routing signals

| 項目 | Disposition | Owner |
| --- | --- | --- |
| N-35-01（Low，non-blocking）：PLN-3 的測試沒有「Profile 缺 `tank_capacity_l` 或 `consumption_l_per_100km`」的整合案例（行為本身正確，R1 probe P3 確認規則 2 是 UNKNOWN、候選是 CONDITIONAL） | DA 轉為 **R-35-PLN6-4**（PLN-6 的整合測試各加一例）。依派工，**本 Ticket 不補測試** | PLN-6 的 Executor |
| RS-35-01：AR-2 無休息 ETA 的失敗用哪個 TX-STEP | **CL-PLN-15**：以 `departure_time = earliest_departure`、`breaks = []` 經 `guarded_eta` 計算；失敗時結果是 `evaluation_failed`，`failure` 是 TX-STEP-ETA，`{time}` ＝ `fmt_time(earliest_departure)`，以 `failed_round` 組成第 0 輪；第一個失敗的步驟優先（EV-4 已失敗時沿用涵蓋比例的 TX-STEP）。`failed_round` 已能接受這段文字（`test_failed_round_…` 以 06:00 的 TX-STEP-ETA 證明） | PLN-6（R-35-PLN6-1） |
| RS-35-02：`source_available = True` 而 `evidence` 是 None | **CL-PLN-16**：`source_available = True` 時 `evidence` 必須是 `EV-ROAD`；由 G-SRC 保證，PLN-6 在 UNDERSTAND 之前檢查；不合格是工具輸入的錯誤（固定訊息的 `ValueError`）。規則 4 的 `evidence_ids` 維持 EV-6 的字面，`evaluate.py` 不修改 | G-SRC（R-35-SRC-1）；PLN-6（R-35-PLN6-2）；DA（TI-PLN-TL3-1） |
| R1 另外轉交的事項：評估中途失敗的一輪，`best_status` 反映已評估的部分候選，可能是 FEASIBLE | DA 轉為 **R-35-PLN4-1**：`found` 與結束的判定只在該輪 `failure is None` 時進行 | PLN-4 的 Executor |

### 14.2 Concerns 的 disposition（第 11 節）

C-1、C-3 引用 DA record；其他依 R1 第 6 節的判讀。

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（評估在第一個候選之前失敗時的 TX-STEP） | BR-1 的不符：R1 判定在契約內，用 `failed_round(step_text=TX_STEP_CATALOG)`，結果是 `evaluation_failed`（DA record 第 2.1 節第 4 點）。AR-2 的 ETA：**CL-PLN-15**（DA record 第 2.1 節第 1～3 點），見 14.1 | PLN-6 的 Executor（R-35-PLN6-1） |
| C-2（所有 `compute_eta` 都經過本模組） | R1：在契約內，是 PLN-6 的義務。DA 寫成 **R-35-PLN6-3**（AST：`assemble.py`、`run.py` 不匯入 `moto_copilot.pace`） | PLN-6 的 Executor；SPEC-PLN SIA |
| C-3（規則 4 的證據） | **CL-PLN-16**（DA record 第 2.2 節），見 14.1 | G-SRC（R-35-SRC-1）；PLN-6（R-35-PLN6-2）；DA（TI-PLN-TL3-1） |
| C-4（傳遞載入 `routing.valhalla`、`ingest`） | R1：在契約內。DD-PLN-3 約束的是主程式自己的匯入；CL-PLN-11 的禁止清單都不在 `sys.modules`（R1 K-10） | DA、SPEC-PLN SIA（知悉） |
| C-5（出發時間的小數） | R1：在契約內（SC-1 允許小數；ETA 表頭取到秒是凍結的 `pace` 的行為；R1 probe P9） | DA、G-APP（知悉） |
| C-6（評估前的輸入錯誤直接拋出） | R1：在契約內（評估開始前以固定訊息拋出是 fail closed；缺出發油量由 FM-2 在進入規劃前擋下）。PLN-4、PLN-6 不得把這些例外轉成計畫 | PLN-4、PLN-6 的 Executor |
| C-7（配速表不合契約 3） | R1：在契約內（CL-PLN-2 只把 EV-1 列為 `PreparationFailed`；R1 probe P2） | — |
| C-8（TI-VAL-RSV-1） | R1：在契約內（R1 第 4.1 節；probe P3）。producer 端的修正依 TI-VAL-RSV-1 的 trigger | DA（TI-VAL-RSV-1）；Orchestrator 傳遞 |
| C-9（候選數沒有上限） | R1：在契約內（EV-5、D9；FM-2 `window_over_24h`）。PLN-6 必須先通過 `check_form` | PLN-6 的 Executor |
| C-10（E-8 的替代證據） | R1：在契約內，是合理的讀法；不證明 PLN-6 | PLN-6；SPEC-PLN SIA |
| C-11（`round_record` 的 `changes`） | R1：在契約內（RP-3 的合法性屬 PLN-4；`round_record` 只檢查 V-13 的有無） | PLN-4 的 Executor |

### 14.3 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-R1-35-01 | 真實騎乘資料、保留行程、真實路線引擎、真實加油站、暮光終與路況上的行為 | **acceptor**（RB-3、RB-7）；G-SRC。維持 NOT VERIFIED |
| NV-R1-35-02 | 規則 3 的實際判定 | **acceptor**（W-VAL-R3 BLOCKED）。維持 NOT RUN；只以注入的 stub 驗證接線 |
| NV-R1-35-03 | GitHub Issue #35 的遠端現況 | Orchestrator。沒有連網；以 pack 原文的 SHA-256 與 run record §4 比對（同第 12 節 NV-35-05） |
| NV-R1-35-04 | Executor 的 45 個 mutation 結果沒有由 reviewer 重跑 | —（不影響 verdict）。R1 改以自寫的 probes 獨立檢查行為；第 9 節是 self-verification evidence，不是 gate |
| NV-R1-35-05 | R1 review 的 binding | Orchestrator。已核對：事件 74，(`claude-opus-5-5`, `high`) 110 則，符合 |
| NV-R1-35-06 | 「所有輸入」的全稱性質 | 不宣稱；只限於第 6、9 節與 R1 第 3～5 節實際執行的案例 |
| NV-35-01～04、06、07（第 12 節） | 真實資料、規則 3、PLN-4／PLN-6 的接線、真實 LLM／E1 Lite／E2、全稱宣稱、Executor binding | 同第 12 節的 owner；NV-35-07 已由事件 71 核對（183 則，符合）；其他維持原狀 |

### 14.4 交給之後 Ticket 的 tracked items

以 decision record 原文為準。

| ID | 對象 | 要求（摘要） |
| --- | --- | --- |
| R-35-PLN6-1 | PLN-6 | AR-2 的 ETA 依 CL-PLN-15 經 `guarded_eta` 以 `earliest_departure` 計算；失敗時以 `failed_round(step_text=TX_STEP_ETA.format(time=fmt_time(earliest_departure)))` 組成第 0 輪，結果 `evaluation_failed`；`PreparedRoute.failure` 非 None 時不計算它，沿用涵蓋比例的失敗。整合測試各一例 |
| R-35-PLN6-2 | PLN-6 | `start_plan` 在 UNDERSTAND 之前檢查 CL-PLN-16（有路況來源而沒有 `EV-ROAD` → 固定訊息的 `ValueError`，transport 呼叫次數 0） |
| R-35-PLN6-3 | PLN-6 | 不直接呼叫 `pace.compute_eta`，每一次 ETA 都經 `planner.evaluate`（`evaluate_round` 或 `guarded_eta`）；AST 測試 `assemble.py`、`run.py` 不匯入 `moto_copilot.pace`（本 worklog 的 C-2） |
| R-35-PLN6-4 | PLN-6 | N-35-01：整合測試加入「缺 `tank_capacity_l`」與「缺 `consumption_l_per_100km`」各一例，規則 2 是 `R2_PROFILE_INCOMPLETE`（UNKNOWN），沒有 FEASIBLE 的候選 |
| R-35-PLN4-1 | PLN-4（RP-1） | `found` 與結束的判定只在該輪 `failure is None` 時進行；評估失敗的一輪不得以 `best_status` 判定 `found` |
| R-35-SRC-1 | G-SRC | 路況工具在 `source_available = True` 時一定附上 `EV-ROAD`；暮光終與加油站的證據依 TL-1、TL-2 |
| TI-PLN-TL3-1 | DA（G-SRC 的 derivation） | 是否在型別層收緊 `RoadEventsInput` |
| C-2（本 worklog） | PLN-6 | 所有 ETA 只透過 `guarded_eta`（AR-2）或 `evaluate_round`（候選）計算（與 R-35-PLN6-3 相同） |
| C-6（本 worklog） | PLN-4、PLN-6 | `evaluate_round` 在評估前對不合格的安排（契約 4、V-16）或缺出發油量拋出固定訊息的 TypeError／ValueError；不得把這些例外轉成計畫；RP-3 不合格的提案在套用前拒絕 |
| C-9（本 worklog） | PLN-6 | 候選數沒有上限；呼叫 `evaluate_round` 之前必須通過 `check_form`（`window_over_24h`） |
| C-11（本 worklog） | PLN-4 | `round_record` 不驗證 `ArrangementChange` 的內容；RP-2、RP-3、TX-CHG 由 PLN-4 負責 |

### 14.5 結案

- Issue #35（PLN-3）完成：R1 是 Claude path 的 PASS（R-PR substitution），沒有 blocking finding，不需要 R2。
- 已 route 的 design questions 都有 decision：RS-35-01、RS-35-02 由 `decision-20261121-issue35-qda.md`（`66725b0`）與 CL-PLN-15、CL-PLN-16 裁決。
- N-35-01 與第 14.4 節的 tracked items 是之後 Ticket 的要求，不是 #35 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- 最終 audit subject：**`005c141`**（實作 `286f084`）。之後只有 record-only 的變更：run record `f56a29f`、`8409621`；R1 record `9abc62e`；DA record 與 CL-PLN-15／16 `66725b0`；以及本節。本節寫入前的 HEAD 是 `66725b0`；本節在另一個 record-only commit。
- 沒有 push。
