# Worklog — Issue #36（SPEC-PLN PLN-4）重新規劃（`src/moto_copilot/planner/replan.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #36（SPEC-PLN PLN-4），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **回報 `DONE_WITH_CONCERNS`**：新增 `planner/replan.py` 與 `tests/test_planner_pln4.py`（115 個測試）；AC(1)～AC(8) 與每一項 follow-up 都有測試證據（第 6 節）；full pytest `9440 passed`（第 10 節）；最終 54 個 mutation 中 51 個 KILLED、3 個是等價 mutant（第 9 節）。Concerns 都不阻擋，各有 owner（第 11 節）。Independent audit 還沒有進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；派工時的 HEAD 是 `d35e412`（Ticket BASE）。派工之後 Orchestrator 加了 record-only commit `f149686`（run record）；實作 commit **`9a8a637`** 在它之後。本 worklog 在另一個 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #36 的內文。scratchpad 原文檔（`issue4-pln-4-body.md`）以 `sha256sum` 重算為 `e4d7e4550f34d66785afd5a454cb26cde85e39da16d54ef68ece928b192a3fbc`，與派工內容的值相同。內文是 `derivation-spec-pln.md` 第 6.0、6.4 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub。
- **Spec**：SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`），讀了全文。特別依據：DD-PLN-1～DD-PLN-5；PD-IO、PD-INJ；第 4.5 節 BR-5、AR-3；第 4.6 節 EV-\*；**第 4.7 節 RP-1～RP-7**；LM-6、LM-8、LM-9；第 4.10 節（FM-6）；第 6.0、6.4 節；第 13 節 CL-PLN-1～CL-PLN-16（特別是 CL-PLN-2、CL-PLN-7、CL-PLN-8、CL-PLN-10、CL-PLN-11、CL-PLN-14）。
- **共用的契約**：
  - SPEC-CON：V-13（R-29-1 之後）、§13 CL-CON-1、4.4(b) 的 TX-CHG、TX-CPLABEL、DF-1、DF-2、DF-5、SC-2 的 ArrangementChange 與 ReplanRound。
  - SPEC-VAL：ST-2 `recommend`、ST-5 `best_status`、規則 2（FU-6 的 `station_hours`）、§13 CL-VAL-1。
  - SPEC-001：4.1（BreakArrangement、RefuelStop 的 `origin`、規則第 7 項）、4.9（ReplanRound、ArrangementChange、使用者的休息）、7.8；§9 的 D11、D12、S12、S51、S84。
  - PLN-2 `planner/types.py` 的 `ReplanInput`、`ReplanCandidate`、`ReplanCheckpoint`、`ReplanBreak`、`ReplanRefuelStop`、`ReplanChange`、`ReplanOutput`、`RuleCode`、`StepFailure`、`BreakRequest`；PLN-3 `planner/evaluate.py` 的 `evaluate_round`、`PreparedRoute`、`RoundEvaluation`。
- **Issue 建立之後追加的要求（TI-CON-PLN-R29，派工內容帶入；各自讀過原始 record）**：
  - **R-29-PLN4-1**（`decision-20261120-issue29-qda.md` 第 83 行）：RP-1 的 `stop_reason` 依 CL-CON-1；四種結束原因與 `evaluation_failed` 各一例，通過 R-29-1 之後的 V-13。
  - **R-30-PLN4-1**（`decision-20261121-issue30-qda.md` 第 39 行）：`best_status`、`found` 與 RP-1 的結束只用 `validator.best_status`、`validator.recommend`，不自行排序（CL-VAL-1）。
  - **R-35-PLN4-1**（`decision-20261121-issue35-qda.md` 第 50 行）：`found` 與結束只在該輪 `failure is None` 時判定。
  - **R-34-PLN4-1**（`decision-20261121-issue34-r1-qda.md` 第 89 行，QDA-34-04）：`add_refuel` 的目標檢查點 `after_seg_count` 不是 0 也不是 n，否則 `no_valid_change`；各一例。
  - **R-34-PLN45-1**（`decision-20261121-issue34-qda.md` 第 64 行）：REPLAN 的輸入輸出只用 `planner/types.py` 的型別。
  - **#30 C-7**：交給 `status.py` 的是完整的 SPEC-001 4.5 候選（含 `rule_results`）。
  - **#31 C-12**：交給 `judge_rule2` 的 `FuelComputation` 來自 `compute_fuel_plan`；重新規劃時重算，不手改。
  - **TI-VAL-RSV-1**：subnormal reserve 是評估失敗（PLN-3 已如此）；不改 `sources/`、`validator/`。
  - **#35 worklog §14 的 C-2、C-6、C-11**：ETA 只經 PLN-3；不合格的安排與缺出發油量拋出錯誤，不轉成計畫；`changes` 的內容檢查屬 PLN-4。
  - **R-34-PLN-1、CL-PLN-10、CL-PLN-11**：不修改 `planner/__init__.py` 與 PLN-1～PLN-3 的測試；新名稱在 `replan.py` 的 `__all__`；E-9 以 AST 與 `python -I -c "import moto_copilot.planner.replan"` 證明。
  - **NC-34-3**：`BreakRequest` 必填 `place_kind`；PLN-2 的型別照原樣使用。
  - **REPLAN 沒有 LLM**：Planner 步驟以注入的假物件代替（PD-INJ）；AC(6) 以 LM-6 的禁止清單在測試中檢查；不實作 `planner/llm/`。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節。本 Ticket 標示 **H-4**（判定 3.4 第 1、5 項）。
- **讀過的教訓**：`worklog/issue-34.md` §16～§17、`worklog/issue-35.md` §11、§14；`audit/issue-34-c1-r1.md`、`audit/issue-35-c1-r1.md`。採用的做法：類別不在步驟之間遺失（`purpose`、`origin` 一路保留）；`repr`、訊息、例外 args 與鏈都不回顯輸入值；畸形輸入與畸形的 Planner 輸出 fail closed；騎士的休息與加油停留不被默默省略或搬移；「所有輸入」的宣稱只限於實際測過的案例；LF 以 Git 的位元組檢查（R1-34-03）。

## 2. Executing role and binding reference

- **角色與派工**：角色是 `executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：
  - 檔案：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ad09255e589971006.{meta.json,jsonl}`。
  - `meta.json`：`agentType` 是 `gov-executor`，`description` 是「Executor: PLN-4 (#36)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- **自我觀測**：agentId `ad09255e589971006`。撰寫本節時，jsonl 中 `"model"` 是 `claude-opus-5-5` 的有 205 筆、`"effort"` 是 `high` 的有 204 筆，兩者的集合都只有 1 個元素。這是 Executor 的自我觀測，不是派工者的核對；之後的訊息不在計數內。派工者在採用 return 前依第 3.6 節做全程核對。
- **Bounded assignments**：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，也沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍**（Ticket 6.4＋第 1 節的 follow-ups）：
  - 新增 `src/moto_copilot/planner/replan.py`（RP-1～RP-7）。
  - 新增測試檔 `tests/test_planner_pln4.py`。
  - 本 worklog。
  - 沒有建立 `tests/pln_synthetic.py`：合成資料都在測試檔內，另外匯入既有測試模組的輔助內容，只讀不改：`test_planner_pln3`（合成路線、resolver、配速表、加油站、Profile、規則 3 的 stub、`_route_summary`、`strings_of`、`_keys`、`FORBIDDEN_KEYS`、LF 檢查）、`test_planner_pln2`（`_imports`、`_io_violations`、`FORBIDDEN_STDLIB`）、`test_plan_con1`（用語掃描）、`test_plan_con2`（PlanResult 外殼）。
- **排除**（Ticket 6.4，沒有做）：
  - LLM 的實作（PLN-5）：REPLAN 步驟只以 `ScriptedPlanner` 代替；LM-6 的檢查函式不在本 Ticket。
  - 結果的組裝（PLN-6）：`result_kind` 的選擇、RouteSummary、PlanRequest、InfeasibilityReport（AS-5）、Evidence、`Outcome`。測試中的 PlanResult 只是驗證用的合成外殼。
  - AR-2 的無休息 ETA 與它失敗時的第 0 輪（CL-PLN-15，屬 PLN-6 經 `guarded_eta`／`failed_round`）。
- **沒有修改的路徑**：
  - `planner/__init__.py`、`guard.py`、`form.py`、`types.py`、`profile.py`、`understand.py`、`breaks.py`、`evaluate.py`。
  - `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`contracts/`、`ingest/`、`pace/`。
  - `experiments/`（含 `e1_lite/`、`freeze/`、`llm_smoke_test/`）、`app/`、`ANALYSIS_PLAN.md`。
  - 既有測試、`tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、`.streamlit/`、其他 records（含 run record；沒有 stage 它）。
  - 沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。

## 4. Work performed

1. 讀第 1 節的契約、follow-up records、教訓與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀要使用的程式：`planner/types.py`、`evaluate.py`、`breaks.py`；`plan/texts.py`（TX-CHG、`checkpoint_label`）、`plan/display.py`（DF-1、DF-2、DF-5）、`plan/schema.py`（`CHANGE_KINDS`、ArrangementChange、ReplanRound）、`plan/validate.py` 的 `_v13`、`_last_stop_reason`；`sources/fuel.py` 的 FU-6 語義；`contracts/validate.py` 的 `station_ref` 規則；`tests/test_planner_pln3.py` 的合成輔助函式。
3. 在 scratchpad 以合成路線探查檢查點、路段與油量（出發油量 21 % 時規則 2 FAIL，在第二個加油站加油後 PASS），之後實作 `replan.py`，寫 `tests/test_planner_pln4.py`。
4. 暫時性的 mutation checks（第 9 節）：第一輪 54 個，8 個存活；其中 5 個是測試缺口，補上測試後在最終程式上重跑全部 54 個。每一輪結束後以 SHA-256 核對 `replan.py` 已還原。
5. 實作 commit `9a8a637`（本機，沒有 push）；在這個 subject 上執行 full pytest（第 10 節）；撰寫本 worklog。

## 5. Decisions and assumptions

都是 accepted contract 內的 HOW，沒有改變 requirement、AC、invariant 或 gate。可能需要 DA 知悉的讀法另列在第 11 節。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **公開介面**（`replan.__all__`）：`plan_rounds`、`ReplanResult`、`CHANGEABLE_BREAK_ORIGINS`（`rider_profile`、`replan`）、`CHANGEABLE_REFUEL_ORIGINS`（`planner`、`replan`） | R-34-PLN-1、CL-PLN-10 |
| D-2 | **`plan_rounds`** 評估第 0 輪（以呼叫者給的 AR-1 安排），之後最多兩輪重新規劃。每一輪都只經 `evaluate_round`（ETA、油量、規則、狀態都在那裡重算），所以沒有任何 ETA 或 `FuelComputation` 在本模組產生或修改 | RP-1；C-2、C-12 |
| D-3 | **RP-1 的順序**：(1) 該輪 `failure` 非 None → 結束，`stop_reason` 全部 null；(2) `validator.recommend(candidates)` 非 None → `found`；(3) 已是第 2 輪 → `max_replans`；(4) 呼叫 REPLAN。`best_status` 由 `RoundEvaluation.round_record`（即 `validator.best_status`）填入；模組中沒有排序 | R-35-PLN4-1、R-30-PLN4-1、CL-CON-1、D12 |
| D-4 | **Planner 的輸出**：只接受 `type(...) is ReplanOutput`，並重新檢查（frozen dataclass 仍可被 `object.__setattr__` 改動）：`changes` 是 tuple、每一筆 `type(...) is ReplanChange`、`kind` 在 `CHANGE_KINDS`、`checkpoint_id` 是 `str`、`to_duration_min` 在 `add_break`／`change_break_duration` 時是 1～600 的 `int`（不含 `bool`）、其他種類是 None。`StepFailure`、其他物件、子類別或步驟拋出例外 → `no_valid_change`；例外不保存（只設旗標，處理區塊外組成結果） | RP-2、LM-8、C-11、DD-PLN-5 |
| D-5 | **RP-3 的合法性以提案之前的安排判定**，任何一筆不合法就整份不合格：檢查點在路線上；每個檢查點最多一筆；`add_refuel` 需要 `fuel_station`、位置不是 0 或 n、沒有加油停留、沒有任何休息、`hours[station_ref]` 存在而且不是 None（FU-6：None 或沒有鍵是沒有資料，空清單是「當天不營業」的資料）；`remove_refuel` 只限 `planner`／`replan` 的加油停留；`add_break` 需要可以排休息的檢查點、沒有休息；`remove_break`、`change_break_duration` 只限 `purpose = rest` 而且 `origin` 是 `rider_profile`／`replan` 的休息 | RP-3、7.8、R-34-PLN4-1、FU-6 |
| D-6 | **RP-4**：依提案順序套用；`add_refuel` 加入 `{checkpoint_id, origin: replan}` 與 BR-5 的休息（`refuel_duration_min × 60`、`purpose = refuel`、`origin = replan`）；`remove_refuel` 移除兩者；`add_break` 加入 `rest`／`replan`；`change_break_duration` 只改長度，`origin` 不變。套用後再核對騎士的休息與加油停留（`free_text`、`clarification`）都在而且相同，否則是內部錯誤（ValueError，不產生下一輪）；下一輪的 `evaluate_round` 會再檢查 V-16 | RP-4、S51、S84、H-4 |
| D-7 | **RP-5**：比較 (休息的 (檢查點, 長度, 用途) 集合, 加油停留的檢查點集合)；`origin` 不算。空的提案套用後沒有差異 → `not_materially_different` | RP-5 |
| D-8 | **RP-6**：ArrangementChange 的 `from_duration_s` 是提案之前該檢查點上的休息長度（沒有休息時 None）；`to_duration_s` ＝ `to_duration_min × 60`（沒有長度的種類是 None）。`change_summary` 是 TX-CHG 依 `changes` 順序以 `TX_CHG_SEPARATOR`（空字串）相接，`{name}` 是 `PreparedRoute.checkpoint_labels()`（TX-CPLABEL），`{from_min}`、`{to_min}` 以 DF-2 | RP-2、RP-6、TX-CHG |
| D-9 | **RP-7**：`deadline_label` ＝ TB-6 `DEADLINE_LABELS[trip_type]`；候選的 `departure`、`eta_safe_end` 以 DF-1；`fail_rules`／`unknown_rules` 依 `rule_results` 的順序；檢查點依 travel order，`distance_km` ＝ DF-5（`after_seg_count = 0` 時 0，否則第 `after_seg_count − 1` 段的 `cum_length_m`）；`leg`：travel order 不晚於折返點的是 `outbound`，之後是 `return`（單向全部 `outbound`）；`ReplanBreak.changeable` ＝ `rest` 而且 `origin` 可改；`ReplanRefuelStop.changeable` ＝ `origin` 是 `planner`／`replan`；休息長度不是整分鐘時拋出 ValueError（不取整） | RP-7、DF-1、DF-5 |
| D-10 | **`ReplanResult`**：只有本模組能建立；唯讀；`rounds`、`stop_reason`、`replan_calls`、`last`、`found`、`evaluation_failed`、`round_records()`、`candidates()`、`breaks()`、`refuel_stops()`（最後一輪評估所用的安排；提案被拒時就是前一輪的安排，S12）；`repr` 只有計數與結束原因 | RP-6、S12、CL-PLN-14 |
| D-11 | **入口的檢查**：`prepared`、`profile`、`stations` 的型別、`planner.replan` 可以呼叫、`breaks`／`refuel_stops` 是 dict 的清單（深拷貝）；其他參數由 `evaluate_round` 在評估前檢查。錯誤是固定訊息的 TypeError／ValueError，以 `_no_chain` 清除例外鏈 | C-6、DD-CON-2 |

## 6. E-2：AC 與 follow-ups 的測試（`tests/test_planner_pln4.py`，全部 PASS，subject `9a8a637`）

| AC／要求 | 測試 | 結果 |
| --- | --- | --- |
| AC(1) D11：RP-3 的每一種不合格 → `no_valid_change`，不再評估 | `test_ac1_d11_each_illegal_proposal_ends_with_no_valid_change_and_is_not_evaluated`（29 例：不在路線、他路線、`add_refuel` 的非加油站／折返點／已有加油停留／已有休息／起點／終點、`remove_refuel` 騎士的／不存在、`add_break` 起點／終點／騎士休息上／預設休息上／加油休息上、`remove_break` 騎士 `free_text`／`clarification`／加油休息／不存在、縮短與延長騎士的休息、改加油休息、不存在、同一檢查點兩筆（3 種）、合法之後接不合法）；`test_ac1_the_refuel_break_of_a_system_refuel_stop_is_not_a_changeable_break`（2）；`test_ac1_add_refuel_at_a_station_without_opening_hours_data_is_refused`（沒有鍵／None）；對照：`test_ac1_the_same_changes_without_the_illegal_one_are_applied`、`test_ac1_add_refuel_at_a_station_known_closed_that_day_is_legal` | PASS |
| AC(1) 畸形的 Planner 輸出（fail closed） | `test_ac1_a_malformed_planner_output_ends_with_no_valid_change`（18 例：None、dict、list、`ExplainOutput`、`changes` 改成 list、change 是 dict 或只是長得像、`kind` 被改、`checkpoint_id` 非 str、長度 None／0／601／bool／float、`remove_break` 帶長度、子類別、步驟拋出含 SECRET 的例外） | PASS |
| AC(1) D11：沒有實質差異 → `not_materially_different`，不再評估 | `test_ac1_d11_a_proposal_with_no_material_difference_ends_and_is_not_evaluated`（空提案、同長度）、`test_ac1_d11_not_materially_different_in_the_second_replan`；對照：`test_rp5_moving_a_default_break_is_a_material_difference` | PASS |
| AC(2) D12：兩次後不做第 3 次，`max_replans` | `test_ac2_d12_after_two_replans_there_is_no_third_and_the_stop_is_max_replans`（REPLAN 2 次、3 輪、第 3 份腳本沒有被取用） | PASS |
| AC(3) S51、S84：騎士的休息與加油停留每一輪都在；系統加油停留可移除或更換 | `test_ac3_s51_s84_rider_breaks_and_refuel_stops_survive_every_round_and_system_refuel_can_be_replaced`（騎士休息經 PLN-2 `map_rider_breaks`，`BreakRequest` 帶 `place_kind`，NC-34-3；每一輪的 `evaluate_round` 輸入都含騎士的兩筆休息、騎士的加油停留與其加油休息，原樣；系統加油停留第 1 輪加入、第 2 輪換站；ReplanInput 的 `changeable` 旗標）、`test_ac3_a_planner_refuel_stop_may_be_removed`、`test_ac3_h4_a_change_that_would_touch_a_rider_part_is_never_applied`（套用後的核對）、`test_rp4_br5_the_refuel_break_has_the_profile_refuel_duration` | PASS |
| AC(4) 有效的 `add_refuel`：規則 2 FAIL → PASS、`found` | `test_ac4_a_valid_add_refuel_turns_rule2_from_fail_to_pass_and_is_found`（第 0 輪每個候選 `R2_BELOW_RESERVE`，第 1 輪每個候選 PASS、CONDITIONAL、`found`） | PASS |
| AC(5) RP-6；`change_summary` 與 TX-CHG 逐字相同 | `test_ac5_replan_rounds_by_rp6_and_the_change_summary_word_for_word`（五種變更在同一份提案；期待文字在測試中照 SPEC-CON 4.4(b) 寫出，不取自 `plan.texts`；`from`／`to_duration_s`；`best_status` ＝ `validator.best_status`；只有最後一輪有 `stop_reason`）、`test_ac5_each_tx_chg_piece_alone`（4 種單獨的片段） | PASS |
| AC(6) ReplanInput 沒有座標或 LM-6 的禁止鍵 | `test_ac6_the_replan_input_has_no_coordinate_and_no_lm6_key_and_follows_rp7`（以 LM-6 的同一份禁止清單：禁止鍵、`has_coordinate_pair`、`has_high_precision_decimal`、`has_gpx_name`、`.gpx`、磁碟代號、`starts_like_path`，在原文與去掉 Cf/Co/Cn/M\*/S\* 的兩種看法上；合成座標的字串不出現；RP-7 逐欄位核對）、`test_ac6_the_lm6_checker_catches_what_it_must`（檢查器的正反例）、`test_ac6_the_replan_input_of_a_one_way_route_is_all_outbound` | PASS |
| AC(7) `StepFailure` → `no_valid_change` | `test_ac7_a_step_failure_ends_with_no_valid_change`（9 種 reason）、`test_ac7_a_step_failure_in_the_second_replan` | PASS |
| AC(8) E-4、E-9 | 第 7 節 | PASS |
| R-29-PLN4-1（四種結束原因與 `evaluation_failed`，通過 V-13） | `test_r29_pln4_1_each_end_reason_and_evaluation_failed_pass_v13`（五種都通過 `validate_plan_response`；同一組輪次配上不符的 `result_kind` 被 V-13 拒絕）；另外每一個 AC 測試的結果都以 `assert_valid` 檢查 | PASS |
| R-30-PLN4-1、#30 C-7 | `test_r30_pln4_1_found_is_decided_by_validator_recommend_on_complete_candidates`（`recommend` 收到完整候選：11 個欄位、4 筆 `rule_results`；把 `recommend` 換成回傳 None 時不判定 `found`）、`test_r30_pln4_1_the_best_status_of_each_round_is_validator_best_status`、`test_r30_pln4_1_the_module_ranks_nothing`（AST：沒有 `sorted`、`max`、`min`、`rank_key`、`.sort`） | PASS |
| R-35-PLN4-1 | `test_r35_pln4_1_a_round_that_fails_after_usable_candidates_is_not_found`（第 1 輪評估 4 個 CONDITIONAL 後失敗：`best_status` 是 CONDITIONAL，但結果是評估失敗、`stop_reason` 全部 null、不再呼叫 REPLAN）、`test_r35_pln4_1_round_0_failing_asks_no_replan`、`test_r35_pln4_1_an_ev4_failure_gives_an_evaluation_failure_with_round_0` | PASS |
| R-34-PLN4-1 | `test_r34_pln4_1_add_refuel_at_a_station_at_position_0_or_n_is_refused[start/end]`（合成目錄把有營業資料的加油站移到位置 0 與 n）、對照 `test_r34_pln4_1_the_same_station_inside_the_route_is_accepted`；以及 AC(1) 的 `add_refuel_start`、`add_refuel_end` | PASS |
| R-34-PLN45-1 | `test_r34_pln45_1_the_replan_types_are_the_ones_of_planner_types`（AST：沒有另定類別；名稱就是 `planner.types` 的物件）；AC(6) 中 `type(request) is ReplanInput` | PASS |
| #31 C-12、#35 C-2 | `test_ac4_…`（每一筆 `judge_rule2` 收到的就是同一輪 `compute_fuel_plan` 的輸出；第 1 輪重算，`refuel_checkpoint_ids` 含新的加油站）、`test_c2_c12_every_eta_and_fuel_computation_comes_from_evaluate_round`（AST：不匯入 `pace`、`sources`、`routes`、`contracts`；沒有 `compute_eta`、`guarded_eta`、`compute_fuel_plan`、`judge_rule2`、`FuelComputation`） | PASS |
| TI-VAL-RSV-1 | `test_ti_val_rsv_1_a_subnormal_reserve_is_an_evaluation_failure_not_a_replan`（`reserve_pct = 5e-324` → 評估失敗，不呼叫 REPLAN，不是 PASS） | PASS |
| #35 C-6 | `test_c6_malformed_arguments_raise_before_anything_runs_and_echo_nothing`（12 例，在另一個例外的處理區塊內呼叫：沒有鏈、訊息與 args 不含 SECRET、Planner 沒有被呼叫）、`test_c6_a_prepared_route_is_required`、`test_rp7_a_break_that_is_not_whole_minutes_is_an_error_not_a_rounded_value` | PASS |
| R-34-PLN-1、CL-PLN-10 | `test_r34_the_new_names_are_in_the_all_of_replan_and_not_in_the_package`、`test_e9_the_package_import_still_does_not_load_replan` | PASS |
| DD-CON-2、CL-PLN-14、唯讀 | `test_dd_con_2_nothing_of_the_input_values_is_in_the_result_repr_or_errors`、`test_the_inputs_are_copied_and_the_caller_cannot_change_a_result` | PASS |
| E-7、LF | `test_e7_wording`、`test_lf_line_endings[replan.py/test_planner_pln4.py]` | PASS |

## 7. E-1、E-3～E-9

- **E-1**：見第 10 節。沒有新增 xfail 或 skip。
- **E-3**：資料全部是合成的（PLN-3 測試的合成路線：公式產生、0°N 0°E 附近的公海位置；替身引擎的回應存在 pytest 的 tmp；`SYN-ST-*` 加油站、`Synthetic *` 地名、合成的配速表、Profile、暮光終、路況、證據與規則 3 的 stub）。diff 中沒有真實軌跡、住家附近的座標或私人位置。
- **E-4**：每個測試都有 autouse fixture：`socket.socket.connect` 與 `socket.create_connection` 換成會拋出例外的函式；`sys.modules["anthropic"]` 換成會計數的假模組，計數在每個測試結束時必須是 0。兩者生效的證據：`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`。測試期間沒有建立 `anthropic.Anthropic`。PLN-5 還不存在，所以「假的 `client_factory`」的計數以這個假模組代替（與 PLN-3 相同，C-12）。REPLAN 步驟是測試檔內的 `ScriptedPlanner`。
- **E-5**：
  - `git diff --stat d35e412..9a8a637`：

    ```text
     .../records/run/run-20261120-oc1-run4.md           |    3 +-
     src/moto_copilot/planner/replan.py                 |  476 ++++++++
     tests/test_planner_pln4.py                         | 1178 ++++++++++++++++++++
     3 files changed, 1656 insertions(+), 1 deletion(-)
    ```

    run record 那一行是 Orchestrator 的 record-only commit `f149686`，不是本 Ticket 的變更。
  - `git diff --name-only d35e412..9a8a637 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 的輸出是空的（FM-6）。
  - `git ls-files -- 'data/*' | wc -l` 是 `0`。
- **E-6**：見第 8 節。
- **E-7**：`replan.py` 通過 `con1._wording_violations` 與禁用詞掃描（`test_e7_wording`）。本 worklog 的寫法：保守估計不稱為百分位數，降雨的規則不稱為官方警特報，不與 Google Maps 比較，不宣稱門檻或折返判斷已驗證，隱私說明不宣稱檔案只留在本機。scripted 或合成的結果不寫成 LLM、AB-1、AB-9 或 E2 的實際執行。
- **E-8**：PLN-4 不產生 PlanResult 或 ClarificationRequest，所以 E-8 的字面不適用。替代證據：把每一個 `ReplanResult` 放進合成的 PlanResult 外殼（`result_kind` 依結束原因：`found` → `plan`，三種其他原因 → `infeasible`，None → `evaluation_failed`），以 `validate_plan_response` 檢查（每一個 AC 測試的 `assert_valid`）。外殼的 InfeasibilityReport 只是為了通過 V-2 而組的，不是 AS-5 的實作，也不證明 PLN-6。
- **E-9**（CL-PLN-11）：
  - AST（`test_e9_ast_replan_imports_only_what_dd_pln_3_allows`）：允許的匯入只有標準函式庫（不含 PLN-2 測試的禁止清單）、`moto_copilot.plan`、`moto_copilot.validator`、`planner.breaks`／`evaluate`／`profile`／`types`；不允許 `routing`、`routes`、`pace`、`sources`、`ingest`、`contracts`、`experiments`、`planner.llm`、LLM 與 HTTP；沒有開檔、log、`print` 或環境變數。檢查器本身的正反例：`test_e9_the_pln4_import_checker_catches_what_it_must`。
  - 子行程（`test_e9_python_isolated_import_of_replan_loads_no_llm_and_no_http`）：執行 `python -I -c "import json, sys; sys.path.insert(0, <src>); import moto_copilot.planner.replan; …"`。**package 沒有安裝，所以子行程明確把 `src` 加進 `sys.path`**（`-I` 不把腳本目錄與工作目錄放進去），測試的 docstring 寫明了這一點。確認 `sys.flags.isolated == 1`；`sys.modules` 中沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http.client`、`socket`、`ssl`、`experiments`、`moto_copilot.planner.llm`（以名稱或前綴比對）。`evaluate` 與它載入的模組是允許的。
  - `import moto_copilot.planner` 仍然不載入 `replan` 或 `evaluate`（CL-PLN-10）。
  - PLN-1、PLN-2、PLN-3 既有的 E-9 測試照常通過，沒有修改。

## 8. E-6：H-4 self-verification（判定 3.4 第 1、5 項）

依 `decision-20261117-high-risk-categories.md` 第 5 節的清單逐項核對。這是 self-verification，不是 audit。

| 項目 | 證據 |
| --- | --- |
| 騎士的休息（`free_text`、`clarification`）不得移除、搬移、縮短或延長 | AC(1) 的 `remove_break_of_the_rider_*`、`shorten_a_rider_break`、`lengthen_a_rider_break`、`add_break_on_a_rider_break` 都是 `no_valid_change`；AC(3) 每一輪的輸入都含原樣的騎士休息。M23、M49 KILLED |
| 騎士的加油停留不得移除 | `remove_refuel_of_the_rider` → `no_valid_change`；AC(3) 每一輪都在。M19、M48 KILLED |
| 套用後再核對（縱深防禦） | `_rider_parts_kept`；`test_ac3_h4_…` 強制 `_apply` 丟掉騎士休息時拋出 ValueError、不評估下一輪。M30 KILLED |
| 系統的加油停留可以移除或更換 | AC(3) 第 2 輪換站、`planner` 的加油停留可移除。M47、M48 KILLED |
| 加油停留一定帶 BR-5 的休息，移除時一起移除 | AC(4)、`test_rp4_br5_…`；M25、M45 KILLED |
| 加油只加在有營業資料、不在起點或終點的加油站 | AC(1) 與 R-34-PLN4-1 的測試；M14、M17、M18 KILLED |
| 候選狀態：`found` 只在評估完成而且 `recommend` 有候選時 | R-35-PLN4-1 的測試（部分候選 CONDITIONAL 的失敗輪不是 `found`）；M01、M02 KILLED |
| 評估失敗後不再重新規劃、不宣稱推薦 | `stop_reason` 全部 null，REPLAN 不被呼叫；`ReplanResult.last.recommended` 是 None（PLN-3） |
| 最多兩次 REPLAN | AC(2)；M03、M04 KILLED |
| Planner 的輸出不能繞過檢查 | 畸形輸出 18 例；M05～M10 KILLED |
| 規則與狀態不在本模組計算 | ETA、油量、規則 1～4、`plan_status` 全部由 `evaluate_round`；AST 證明沒有相關名稱 |
| 結果不能被偽造或在外部修改 | `ReplanResult` 只能由本模組建立、唯讀、讀取時是拷貝。M54 KILLED |
| 不回顯輸入、不保存例外 | DD-CON-2 測試、`the_step_raises`、C-6 測試；M39、M53 KILLED |
| 資料目錄 | 沒有讀取、列出或搜尋 `data/`；沒有對任何名為 `data` 的路徑執行 `ls`、`test`、`find`；`git ls-files -- 'data/*'` 只取計數，是 0 |

## 9. Mutation checks（暫時性；self-verification，不是 audit）

- **工具**：`scratchpad/pln4/mutate.py`。每個 mutant 是對 `replan.py` 的字串替換；套用後執行 `pytest -q -x -p no:cacheprovider tests/test_planner_pln4.py`，再寫回原始位元組。
- **還原的證據**：最終一輪結束後 SHA-256 是 `25f80863ae328928ac1933e0d90cdae90bf4c3007720a3eb589f606c57195d81`，等於 commit `9a8a637` 中的檔案；`git status` 只剩原本的未追蹤檔。
- **第一輪**（54 個）：46 個 KILLED，8 個存活。M07、M08、M12、M22、M52 是測試缺口：補上「只是長得像的 change」、「`kind` 被改而目標有可改的休息」、「同一筆合法變更出現兩次」（2 例）、「系統加油休息的 `remove_break`／`change_break_duration`」、「不是整分鐘的休息」。M13、M15、M28 是等價 mutant。
- **最終一輪**（最終程式與測試上的全部 54 個）：**51 個 KILLED，3 個等價**。

| ID | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- |
| M01 | 不看該輪的 `failure` | KILLED（`test_r29_pln4_1_…`） |
| M02 | 以 `best_status != INFEASIBLE` 代替 `recommend` | KILLED（`test_r30_pln4_1_found_is_decided_…`） |
| M03 | 允許第 3 次 REPLAN | KILLED（`test_ac2_d12_…`） |
| M04 | 第 1 輪後就 `max_replans` | KILLED（`test_ac1_the_same_changes_…`） |
| M05 | 不檢查輸出型別 | KILLED（同上） |
| M06 | 不檢查 `changes` 是 tuple | KILLED（`…[changes_made_a_list]`） |
| M07 | 以 `hasattr` 代替型別檢查 | KILLED（`…[a_change_that_only_looks_like_one]`） |
| M08 | 不檢查 `kind` | KILLED（`…[kind_changed]`） |
| M09 | 不檢查長度範圍 | KILLED（`…[add_break_length_0]`） |
| M10 | 允許沒有長度的種類帶長度 | KILLED（`…[remove_with_a_length]`） |
| M11 | 不檢查檢查點屬於路線 | KILLED（`…[another_route]`） |
| M12 | 允許同一檢查點兩筆 | KILLED（`…[the_same_add_refuel_twice]`） |
| M13 | `add_refuel` 不檢查 `fuel_station` | **等價**：契約 2（`contracts.validate` 第 276～280 行）規定只有 `fuel_station` 有 `station_ref`，其他種類在營業資料的檢查就被拒絕；可觀察的結果相同 |
| M14 | 不檢查位置 0 或 n | KILLED（`test_r34_pln4_1_…[start]`） |
| M15 | `add_refuel` 不檢查已有加油停留 | **等價**：V-16 使每個加油停留都有一筆加油休息，「沒有任何休息」的檢查已拒絕它 |
| M16 | `add_refuel` 不檢查已有休息 | KILLED（`…[add_refuel_on_a_break]`） |
| M17 | 不檢查營業資料 | KILLED（`…without_opening_hours_data…[no_key]`） |
| M18 | 營業資料只看鍵、不看 None | KILLED（同上 `[none]`） |
| M19 | `remove_refuel` 不檢查 `origin` | KILLED（`…[remove_refuel_of_the_rider]`） |
| M20 | `add_break` 不檢查可休息的位置 | KILLED（`…[add_break_end]`） |
| M21 | `add_break` 不檢查已有休息 | KILLED（`…[add_break_on_a_default_break]`） |
| M22 | 可改的休息不檢查 `purpose = rest` | KILLED（`…system_refuel_stop…[remove_break]`） |
| M23 | 可改的休息不檢查 `origin` | KILLED（`…[legal_then_illegal]`） |
| M24 | 新增休息的 `origin` 寫成 `rider_profile` | KILLED（`…not_materially_different_in_the_second_replan`） |
| M25 | 加油休息固定 600 秒 | KILLED（`test_rp4_br5_…`） |
| M26 | 新加油停留的 `origin` 寫成 `planner` | KILLED（`test_ac4_…`） |
| M27 | RP-5 不比較長度 | KILLED（`test_ac2_d12_…`） |
| M28 | RP-5 不比較加油停留 | **等價**：加油停留的增減一定伴隨一筆 `purpose = refuel` 的休息（V-16、RP-4），休息的集合已不同 |
| M29 | 不檢查實質差異 | KILLED（`…[no_changes]`） |
| M30 | 拿掉套用後的騎士核對 | KILLED（`test_ac3_h4_…`） |
| M31 | `change_summary` 順序顛倒 | KILLED（`test_ac5_replan_rounds_…`） |
| M32 | `{from_min}` 用新長度 | KILLED（同上） |
| M33 | `from_duration_s` 一律 None | KILLED（同上） |
| M34 | `to_duration_s` 沒有乘 60 | KILLED（`…[same_length]`） |
| M35 | 折返點算成 `return` | KILLED（`test_ac6_the_replan_input_…`） |
| M36 | 距離取錯一段 | KILLED（同上） |
| M37 | 加油休息也標為可改 | KILLED（`test_ac3_s51_s84_…`） |
| M38 | 不寫 `stop_reason` | KILLED（`test_ac4_…`） |
| M39 | 不攔下 Planner 步驟的例外 | KILLED（`…[the_step_raises]`） |
| M40 | 下一輪沿用舊的安排 | KILLED（`test_ac4_…`） |
| M41 | `eta_safe_end` 一律 None | KILLED（`test_ac6_the_replan_input_…`） |
| M42 | FAIL 規則取成 UNKNOWN | KILLED（同上） |
| M43 | 期限名稱固定為單向的 | KILLED（同上） |
| M44 | `refuel_duration_min` 固定 10 | KILLED（`test_rp4_br5_…`） |
| M45 | `remove_refuel` 不移除加油休息 | KILLED（`test_ac3_s51_s84_…`） |
| M46 | 改長度時把 `origin` 改成 `replan` | KILLED（`test_ac5_replan_rounds_…`） |
| M47 | 加油停留一律標為可改 | KILLED（`test_ac3_s51_s84_…`） |
| M48 | `planner` 的加油停留不可移除 | KILLED（`test_ac3_a_planner_refuel_stop_…`） |
| M49 | `clarification` 的休息可改 | KILLED（`…[lengthen_a_rider_break]`） |
| M50 | UNKNOWN 規則一律空 | KILLED（`test_ac6_the_replan_input_…`） |
| M51 | 結果的安排是呼叫者原本的輸入 | KILLED（`test_ac4_…`） |
| M52 | 不是整分鐘的休息取整 | KILLED（`test_rp7_a_break_that_is_not_whole_minutes_…`） |
| M53 | 保留例外的 `__context__` | KILLED（`test_c6_…[breaks-None]`） |
| M54 | 任何人都能建立 `ReplanResult` | KILLED（`test_the_inputs_are_copied_…`） |

## 10. E-1：full pytest（subject `9a8a637`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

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
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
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
........................................................................ [ 61%]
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
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
........................................................................ [ 99%]
........                                                                 [100%]
9440 passed in 156.07s (0:02:36)
```

## 11. Concerns（都不阻擋）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | **折返點的 `leg`**：RP-7 要求每個檢查點標「去程或回程」，BR-1 以折返點分開（它之前、它之後），折返點本身兩者都不是；`ReplanCheckpoint.leg` 只能是 `outbound` 或 `return`。本 Ticket 把折返點（與 travel order 在它之前的檢查點）標為 `outbound`，`kind = turnaround` 已讓 Planner 辨識它（D-9） | DA（知悉）；PLN-5（提示說明） |
| C-2 | **ArrangementChange 的長度**：`from_duration_s` 一律是提案之前該檢查點的休息長度，所以 `remove_refuel` 的 `from_duration_s` 是加油休息的長度；`to_duration_s` 依 RP-2 的字面在 `add_refuel`、`remove_refuel`、`remove_break` 是 None（`add_refuel` 實際加了一筆 `refuel_duration_min × 60` 的休息，它出現在 `adopted_conditions.breaks`，不在 `to_duration_s`）（D-8） | DA（知悉） |
| C-3 | **`change_break_duration` 不改 `origin`**：`rider_profile` 的預設休息改長度後仍是 `rider_profile`（RP-4 沒有寫；它仍是同一筆休息）（D-6） | DA（知悉） |
| C-4 | **Planner 步驟的例外與畸形輸出**：注入的 `replan` 拋出 `Exception` 或回傳 `ReplanOutput` 以外的東西，都當成 `no_valid_change`（與 `StepFailure` 相同，LM-8；fail closed，不產生計畫），例外不保存（D-4） | DA（知悉）；PLN-5 |
| C-5 | **空的提案**是 `not_materially_different`（RP-5 的字面：套用後與前一輪相同），不是 `no_valid_change`；PLN-5 的 JSON Schema 若要求至少一筆，空提案會先成為 `invalid_output`（D-7） | DA（知悉）；PLN-5 |
| C-6 | **合法性以提案之前的安排判定**：RP-3「有預設休息時提案必須先 `remove_break`」讀成「在之前的一輪」，因為同一份提案不能對同一檢查點給兩筆變更；所以預設休息所在的加油站要兩輪才能改成加油（D-5） | DA（知悉） |
| C-7 | **不是整分鐘的休息**：RP-7 以整分鐘交給 Planner；長度不是 60 的倍數時，第 0 輪評估之後、呼叫 REPLAN 之前拋出 ValueError（不取整）。PLN-2 的路徑只產生整分鐘的休息，所以正常不會發生 | PLN-6 的 Executor（知悉） |
| C-8 | **給 PLN-6 的介面**：`ReplanResult.stop_reason` → `result_kind`（`found` → `plan` 或 `output_validation_error`；三種其他原因 → `infeasible`；None → `evaluation_failed`）；`candidates()` 是全部輪次的候選；`breaks()`、`refuel_stops()` 是最後一輪評估所用的安排（S12）；InfeasibilityReport 由 PLN-6 依 AS-5 以最後一輪的候選組成。AR-2 的 ETA 失敗（CL-PLN-15）發生在 `plan_rounds` 之前，由 PLN-6 以 `failed_round` 處理，不經本模組 | PLN-6 的 Executor |
| C-9 | **AC(6) 以測試中的同一份禁止清單驗證**（LM-6 屬 PLN-5，還不存在）。PLN-5 完成後，PLN-6 的整合測試（AC(5)「送給 transport 的每一份輸入都通過 LM-6」）以真正的 LM-6 再檢查 ReplanInput | PLN-5、PLN-6 的 Executor；SPEC-PLN SIA |
| C-10 | **E-8 的替代證據**：測試中的 PlanResult 外殼（含為了 V-2 而組的 InfeasibilityReport）不是 AS-1～AS-8 的實作，也不證明 PLN-6 | PLN-6；SPEC-PLN SIA |
| C-11 | **傳遞載入**：`import moto_copilot.planner.replan` 經由已結案的 `evaluate` 載入 `routes`、`pace`、`validator`、`sources`（及 #35 C-4 所述的 `routing`、`ingest`）；`replan.py` 自己只匯入 `plan`、`validator` 與 planner 的模組（AST），CL-PLN-11 的禁止清單都不在 `sys.modules` | DA、SPEC-PLN SIA（知悉） |
| C-12 | **E-4 的 client 計數**：PLN-5 還沒有 `client_factory`，以假的 `anthropic` 模組計數 `Anthropic` 的建立（與 PLN-3 相同） | PLN-5；SPEC-PLN SIA |

## 12. NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-36-01 | 真實騎乘資料、保留行程、真實路線引擎、加油站、營業時段、暮光終、路況與預報上的行為 | **acceptor**（RB-3、RB-7）／G-SRC。NOT VERIFIED。本 Ticket 的結果只說明程式在合成案例上的行為 |
| NV-36-02 | 真實 LLM 的 REPLAN（提案的品質、拒答率） | W-PLN-LIVE（acceptor）。NOT RUN；只以 `ScriptedPlanner` 驗證接線 |
| NV-36-03 | 規則 3 的實際判定 | W-VAL-R3（acceptor）。NOT RUN；以注入的 stub 代替 |
| NV-36-04 | PLN-5、PLN-6 的接線（LM-6、`Outcome`、結果的組裝） | 之後各 Ticket 的 Executor；SPEC-PLN SIA。NOT VERIFIED |
| NV-36-05 | E1 Lite、E2 | NOT RUN（本 Ticket 不需要） |
| NV-36-06 | GitHub Issue #36 的遠端現況（沒有連網） | Orchestrator；本 worklog 只沿用 dispatch pack 原文的 SHA-256 |
| NV-36-07 | 「所有輸入」的全稱宣稱 | 不宣稱；只限於第 6、9 節實際測過的案例 |
| NV-36-08 | 本 Executor 全程的 binding | dispatcher 依 Bindings 第 3.6 節核對（第 2 節的計數只是自我觀測） |

## 13. 交付與 remaining work

- **Commits**（本機，沒有 push）：
  - 實作 `9a8a637`：只有 `src/moto_copilot/planner/replan.py` 與 `tests/test_planner_pln4.py`。
  - 本 worklog 在另一個 record-only commit。
  - 兩次 commit 前都核對過 staged 清單：沒有 `.env`、GPX 或 `data/` 的路徑；沒有 stage run record 與 `docs/review/ui-delta-review-20261120.zip`。兩個新檔在 index 是 `i/lf`。
- **Remaining work**：independent audit（H-4；由 Orchestrator 依 Bindings 第 3.7 節派工）。第 11 節的 concerns 交給各 owner。

## 14. Targeted correction：R1-36-01 與 DA 的 R-36-1～R-36-3（cycle 1，R1 之後）

本節是同一 cycle 的 Executor 續派追加，只追加，上文各節不改；與上文不同的地方以本節為準。

### 14.1 依據

| 項目 | 內容 |
| --- | --- |
| R1 | `docs/governance/records/audit/issue-36-c1-r1.md`（Codex，commit `b302620`），`Verdict: BLOCKING`。讀了 §4 與 §6 全文。唯一的 implementation finding 是 **R1-36-01**（Medium，blocking）；RS-36-01、RS-36-02 是交 DA 的 routing signals |
| DA | `docs/governance/records/decisions/decision-20261121-issue36-qda.md` 與 `derivation-spec-pln.md` §13 的 **CL-PLN-17**、**CL-PLN-18**（commit `bc3b48a`），讀了全文。要求 R-36-1～R-36-3；R-36-PLN5-1、R-36-PLN6-1 屬之後的 Ticket |
| Subject | 派工時的 HEAD 是 `bc3b48a`；correction commit **`17c126c`**（只有 `replan.py` 與 `tests/test_planner_pln4.py`）；本節在另一個 record-only commit |
| 範圍 | 只改 `src/moto_copilot/planner/replan.py`、`tests/test_planner_pln4.py` 與本 worklog；`planner/__init__.py`、`types.py`、`evaluate.py`、PLN-1～PLN-3 的模組與測試、CON、VAL、FM-6 都沒有修改 |
| DA 案例與實作 | 都相符，沒有需要回報 BLOCKED 的事項：CL-PLN-17 的定義就是現行的 `i <= turnaround`（本節的新測試在「折返點同一位置上有去程與回程的檢查點」時也確認）；CL-PLN-18 照 R-36-1 實作 |

### 14.2 R1-36-01 的修正

- **原因**：`_proposal` 直接讀 `output.changes` 與三個 change 欄位；以 `object.__delattr__` 刪掉任一欄位時拋出 `AttributeError`，而 `_no_chain` 只清 TypeError／ValueError 的鏈，所以呼叫端正在處理的例外留在 `__context__`。
- **修正**：
  - 新增 `_field(obj, name)`：以 `object.__getattribute__` 讀 slot，被刪掉時回傳模組私有的 `_MISSING`（`AttributeError` 在函式內處理掉，不保存）。`changes`、`kind`、`checkpoint_id`、`to_duration_min` 都經它讀取；`_MISSING` 不是 tuple、不是 str、不是 int，也不是 None，所以既有的型別檢查都拒絕它 → 整份提案 `no_valid_change`，不評估下一輪、不套用任何一筆（合法的變更在前也一樣）。
  - `_no_chain` 改為對任何離開 `plan_rounds` 的 `Exception` 清除 `__cause__`、`__context__`（同一個物件再拋出，型別與訊息不變）。
- **證據**：
  - `test_r1_36_01_a_planner_output_with_a_deleted_field_ends_with_no_valid_change[changes/kind/checkpoint_id/to_duration_min]`：在處理 `RuntimeError(SECRET)`（含合成座標與檔案路徑）時呼叫公開入口；四種都得到 `no_valid_change`、只評估 1 輪、`breaks()` 與 `refuel_stops()` 是空的（提案的第一筆合法變更沒有被套用）、結果的紀錄、候選與 `repr` 都沒有 SECRET；若有例外逸出，測試先斷言 SECRET 不在 `str`、`args`、`__cause__`、`__context__` 中，再判失敗。結果通過 `assert_valid`（V-13）。
  - `test_r1_36_01_an_unexpected_internal_error_leaves_with_no_chain`：強制內部的 `KeyError`，逸出時 `__context__`、`__cause__` 都是 None。

### 14.3 R-36-1（CL-PLN-18）

- `plan_rounds` 在複製 `breaks`、`refuel_stops` 之後、評估第 0 輪之前呼叫 `_check_whole_minutes`：每一筆休息的 `duration_s` 必須是 `int`（不含 `bool`）、大於 0、而且是 60 的倍數；否則拋出固定訊息的 `ValueError`（「every break must last a whole number of minutes (CL-PLN-18)」，不含值；`_no_chain` 清除鏈）。不評估任何一輪、不呼叫 Planner、不取整、不改長度。
- `_whole_minutes` 保留為內部斷言（docstring 寫明），入口通過之後不應失敗。
- 模組說明補上 CL-PLN-17 與 CL-PLN-18。

### 14.4 R-36-2 的測試（`tests/test_planner_pln4.py`，全部 PASS，subject `17c126c`）

| 要求 | 測試 | 結果 |
| --- | --- | --- |
| (i) 第 0 輪含不是整分鐘的休息：不論是否需要 REPLAN，都在入口拒絕；Planner 0 次；沒有評估任何候選 | `test_r36_2_a_break_that_is_not_a_whole_number_of_minutes_is_refused_at_the_entry`（24 例＝12 種長度 × {第 0 輪有可用候選、第 0 輪需要 REPLAN}；長度：90、61、3601、0、−60 秒、`120.0`、`True`、`"120"`、None、缺 `duration_s`、騎士 `free_text` 的 90 秒、加油休息的 90 秒；在處理含 SECRET 的例外時呼叫；訊息逐字、沒有鏈、`evaluate_round` 0 次、`compute_eta` 0 次、REPLAN 0 次）；`test_rp7_a_break_that_is_not_whole_minutes_…`（見 14.5） | PASS |
| (ii) 整分鐘的安排照常 | `test_r36_2_the_same_arrangements_in_whole_minutes_work_as_before`（1、2、60 分鐘原樣進入評估與 ReplanInput）；以及第 6 節的全部既有案例 | PASS |
| (iii) CL-PLN-17：折返點之前與折返點本身 `outbound`，之後 `return`，含同一位置上的回程檢查點 | `test_r36_2_cl_pln_17_the_turnaround_and_checkpoints_at_its_position`（合成目錄把去程站 CP04 與回程站 CP06 移到折返點的位置：CP04 `outbound`、折返點 `outbound`、CP06 `return`）；既有的 `test_ac6_the_replan_input_has_no_coordinate_…`（`i <= 4` 為 `outbound`）與單向案例不變 | PASS |

### 14.5 因本次 records 改動的既有斷言（逐一列出）

| 測試 | 改動 | 理由 |
| --- | --- | --- |
| `test_rp7_a_break_that_is_not_whole_minutes_is_an_error_not_a_rounded_value` | 加入 `evals` fixture 與斷言 `evals == []`（沒有評估任何一輪）；docstring 改為引用 CL-PLN-18。原有的三個斷言（`ValueError`、`planner.requests == []`、訊息不含 `90`）不變 | R-36-1：拒絕移到入口，在評估之前 |

沒有其他既有斷言被改動或刪除。行為改變但斷言不變的情形：`test_c6_malformed_arguments_…[breaks-({after_checkpoint_id: SECRET},)]` 現在由入口的 `ValueError` 拒絕（之前是 `evaluate_round` 的 `TypeError`），斷言接受兩者，`len(evals) <= 1` 現在是 0；`test_ac6_…` 的 `leg` 斷言就是 CL-PLN-17。

### 14.6 第 11 節 concerns 的處置（引用 DA record 與 R1）

| 項目 | 處置 | Owner |
| --- | --- | --- |
| C-1（折返點的 `leg`） | **CL-PLN-17**（`decision-20261121-issue36-qda.md` 第 2.1 節）：折返點本身屬 `outbound`，現行行為維持；PLN-5 的提示說明（R-36-PLN5-1） | PLN-5 |
| C-7（不是整分鐘的休息） | **CL-PLN-18**（同 record 第 2.2 節）：改為在 `plan_rounds` 入口、評估之前一致拒絕（R-36-1，本節 14.3）；PLN-6 只交 `arrange_round0` 與 BR-5 的安排，入口的 `ValueError` 是程式錯誤，不轉成 `Outcome`（R-36-PLN6-1） | PLN-6 |
| C-4（畸形輸出） | R1 判定一般性主張不完全成立；缺欄位的缺口由 R1-36-01 修正（14.2） | — |
| C-2、C-3、C-5、C-6、C-8～C-12 | R1 第 6 節判定在契約內，依該節的 disposition 與 owner | 見 R1 第 6 節 |

### 14.7 Mutation checks（暫時性；self-verification，不是 audit）

- 工具同第 9 節（`scratchpad/pln4/mutate.py`），在 `17c126c` 的程式與測試上執行。原有 54 個加新條件的 10 個（N01～N10），共 64 個。M06 的替換目標因該行加了註解而改寫成新的文字（語義相同）後單獨重跑。
- **結果：60 個 KILLED，4 個等價**。還原後 SHA-256 是 `04f6d1b6f058b3a1c1c736a910f8c39baa30fd3ac86c416d9e6aa6bbc62bd187`，等於 `17c126c` 的 `replan.py`；`git status` 只剩原本的未追蹤檔。
- 原有的 54 個：M13、M15、M28 仍是等價（理由同第 9 節）；**M52 由 KILLED 變為等價**：入口的 CL-PLN-18 檢查先拒絕非整分鐘的休息，`_whole_minutes` 成為 DA 要求保留的內部斷言，已不可能到達。其他 50 個仍 KILLED。

| ID | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- |
| N01 | `changes` 直接讀取 | KILLED（`test_r1_36_01_…[changes]`） |
| N02 | `kind` 直接讀取 | KILLED（`…[kind]`） |
| N03 | `checkpoint_id` 直接讀取 | KILLED（`…[checkpoint_id]`） |
| N04 | `to_duration_min` 直接讀取 | KILLED（`…[to_duration_min]`） |
| N05 | `_field` 不攔 `AttributeError` | KILLED（`…[changes]`） |
| N06 | 拿掉入口的 CL-PLN-18 檢查 | KILLED（`test_rp7_a_break_that_is_not_whole_minutes_…`） |
| N07 | 入口不檢查 60 的倍數 | KILLED（同上） |
| N08 | 入口不檢查大於 0 | KILLED（`test_r36_2_…[0_s-round_0_usable]`） |
| N09 | 入口不檢查 `int` | KILLED（`test_r36_2_…[float_120-round_0_usable]`） |
| N10 | `_no_chain` 只清 TypeError／ValueError | KILLED（`test_r1_36_01_an_unexpected_internal_error_…`） |

### 14.8 E-1、E-5、E-9

- **E-5**：`git diff --stat bc3b48a..17c126c`：

  ```text
   src/moto_copilot/planner/replan.py |  51 +++++++++++--
   tests/test_planner_pln4.py         | 148 ++++++++++++++++++++++++++++++++++++-
   2 files changed, 188 insertions(+), 11 deletions(-)
  ```

  `git diff --name-only bc3b48a..17c126c -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 是空的（FM-6）；`git ls-files -- 'data/*' | wc -l` 是 `0`。兩個檔在 index 是 `i/lf`。
- **E-9**：匯入沒有改變；`test_e9_*` 照常通過。
- **測試數**：`tests/test_planner_pln4.py` 由 115 個增為 146 個；沒有新增 xfail 或 skip。
- **E-1**：full pytest（subject `17c126c`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）。指令 `.venv/Scripts/python.exe -m pytest -q`，完整輸出：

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
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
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
........................................................................ [ 53%]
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
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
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
........................................................................ [ 95%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
.......................................                                  [100%]
9471 passed in 310.34s (0:05:10)
```

### 14.9 NOT VERIFIED 與 remaining work

- 第 12 節的 NV-36-01～08 維持。新增 **NV-36-09**：本 Executor 在 correction 期間的 binding，由 dispatcher 依 Bindings 第 3.6 節核對（agentId `ad09255e589971006`；撰寫時自我觀測的集合仍只有 (`claude-opus-5-5`, `high`)）。
- 「所有輸入」只限於本節與第 6、9 節實際測過的案例。
- Remaining work：R2（由 Orchestrator 派工）；R-36-PLN5-1、R-36-PLN6-1 交給之後的 Ticket。沒有 push。

## 15. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 83），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 與 commit 由本 Executor 以 `sha256sum` 與 `git log` 重算。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | `primary_reviewer`：Codex（`gpt-6.1-sol`／`high`），fresh thread，worktree `cx36r1`（detached `36a5755`），BASE `f149686`（run record 事件 79）。Record `docs/governance/records/audit/issue-36-c1-r1.md`（commit `b302620`，SHA-256 `d6e8a15281cc853955dd71d9efa78dd4860ae76c36427ee4e1826f641b7c5085`，本 Executor 重算，與派工內容的 `d6e8a152…5085` 相同）。Subject `36a5755`。**Verdict：BLOCKING**：R1-36-01（Medium，blocking）；routing signals RS-36-01、RS-36-02 交 DA |
| DA（RS-36-01、RS-36-02） | `docs/governance/records/decisions/decision-20261121-issue36-qda.md` 與 `derivation-spec-pln.md` §13 的 CL-PLN-17、CL-PLN-18（commit `bc3b48a`）。本 Executor 重算該 record 的 SHA-256 為 `34a06b7e164ace6b9f2ecb375900e9816287fb5e86550d6a6502a64128987f3d`（`bc3b48a` 中的 blob 與現在的檔案相同）。**注意**：run record 事件 80 寫的是 `34a06b7e…3d227f`，尾端與重算值不同；本 Executor 不修改 run record，交 Orchestrator 核對（第 15.3 節 NV-36-C-01）。裁決：折返點屬 `outbound`，現行行為維持（CL-PLN-17）；休息長度一律整分鐘，`plan_rounds` 入口一致拒絕（CL-PLN-18）；#36 依 R-36-1～R-36-3 修改 |
| Correction | 同一 Executor（agentId `ad09255e589971006`）續派（事件 81）：commit `17c126c`（`replan.py`、`tests/test_planner_pln4.py`）、worklog commit `af455a1`（第 14 節） |
| R2 | `primary_reviewer`：Codex（`gpt-6.1-sol`／`high`），fresh thread，worktree `cx36r2`（detached `af455a1`），BASE `36a5755`（R1 subject）（事件 82）。Record `docs/governance/records/audit/issue-36-c1-r2.md`（commit `5f8d026`，SHA-256 `45657d9546d162fc77ffdf73b6321b525305cf5d9039192d62efc8a04396bfbc`，本 Executor 重算，與派工內容的 `45657d95…bfbc` 相同）。Subject `af455a1`。**Verdict：PASS**：R1-36-01 RESOLVED；R-36-1～R-36-3 成立；擴大後的 `_no_chain` 以同一個例外物件再拋出，不把程式錯誤轉成業務結果；沒有回歸，沒有新的 finding。R2 自己的 full pytest：`9471 passed`（兩次） |
| Model diversity | Executor 是 `claude-opus-5-5`，Primary 是 Codex。R2 record 記為 **no model diversity claim**；本專案不宣告 diversity 關係（Bindings 第 5 節） |
| Executor binding | Orchestrator 核對本 Executor 的全程（實作與 correction）：(`claude-opus-5-5`, `high`) 188 則，集合只有 1 個元素，**符合**（事件 81）。第 2 節、第 14.9 節的計數是撰寫當時的自我觀測 |

### 15.1 R1 的 finding 與 routing signals

| 項目 | Disposition | Owner |
| --- | --- | --- |
| R1-36-01（Medium，blocking）：缺欄位的 `ReplanOutput`／`ReplanChange` 使 `plan_rounds` 拋出未清鏈的 `AttributeError` | **RESOLVED**（R2 第 4 節）：`_field` 讀 slot，缺欄位時整份提案 `no_valid_change`，不套用部分變更；`_no_chain` 對任何離開 `plan_rounds` 的例外清除鏈（同一物件再拋出）。修正 `17c126c`，證據見第 14.2 節 | #36 Executor（完成） |
| RS-36-01：折返點的 `leg` | **CL-PLN-17**（DA record 第 2.1 節）：折返點本身與它之前的檢查點是 `outbound`，之後是 `return`；`replan.py` 不改，第 14.4 節 (iii) 的測試確認同一位置的情形 | PLN-5（R-36-PLN5-1） |
| RS-36-02：不是整分鐘的休息 | **CL-PLN-18**（DA record 第 2.2 節）：`plan_rounds` 入口、評估之前一致拒絕（R-36-1，第 14.3 節）；PLN-3 的 `evaluate_round` 不變 | PLN-6（R-36-PLN6-1） |

### 15.2 Concerns 的 disposition（第 11 節）

C-1、C-7 引用 DA record；其他依 R1 第 6 節的判讀（R2 第 5 節沒有改變）。

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| C-1（折返點的 `leg`） | **CL-PLN-17**（DA record 第 2.1 節），見 15.1；PLN-5 的提示說明 `leg` 的定義 | PLN-5（R-36-PLN5-1） |
| C-2（`remove_refuel` 的 from／to） | R1：在契約內（RP-2：`from` 取自原安排，其他種類的 `to_duration_min` 是 null）。保留；PLN-6 不把 `add_refuel` 的 `to_duration_s` 當成實際休息長度 | PLN-6 |
| C-3（`change_break_duration` 保留 `origin`） | R1：在契約內（RP-4 沒有要求改來源；騎士的兩種來源不可能走到此分支）。保留 | PLN-6、SIA |
| C-4（步驟拋出例外／畸形輸出） | R1：步驟拋出 `Exception` 在契約內（LM-8、DD-PLN-5）；缺欄位的缺口由 R1-36-01 修正（R2 RESOLVED）。PLN-5 仍回傳 `planner.types` 的既有型別 | PLN-5 |
| C-5（空提案 → `not_materially_different`） | R1：在契約內（沒有 minItems 的明文）。PLN-5 的 JSON Schema 若另行拒絕，屬它的契約核對，不回溯改本 Ticket | PLN-5、SIA |
| C-6（以前一輪的安排判定合法性） | R1：在契約內（同一檢查點不得兩筆；先在前一輪移除，下一輪才能新增）。保留 | PLN-5（提案時遵守） |
| C-7（不是整分鐘的休息） | **CL-PLN-18**（DA record 第 2.2 節）：入口拒絕（R-36-1）；入口的 `ValueError` 是程式錯誤，不轉成 `Outcome` | PLN-6（R-36-PLN6-1） |
| C-8（給 PLN-6 的介面） | R1：在契約內（最後評估的安排、跨輪候選、`evaluation_failed` 與 `stop_reason` 的對應符合 S12、V-13；AR-2 的失敗依 CL-PLN-15 在前一層處理）。交接；PLN-6 的組裝未驗證 | PLN-6 |
| C-9（測試中的 LM-6 清單） | R1：在契約內，本 Ticket 的證據足夠；不取代 PLN-5 真正的隱私檢查與 PLN-6 對每一份 transport 輸入的整合驗證 | PLN-5、PLN-6、SIA |
| C-10（E-8 的外殼） | R1：在契約內；不得宣稱已證明 AS-\* | PLN-6、SIA |
| C-11（傳遞載入） | R1：在契約內（直接匯入符合 DD-PLN-3；禁止清單沒有載入） | SIA |
| C-12（假的 client 計數） | R1：本 Ticket 可接受；PLN-5 仍須依自己的契約測 `client_factory` 與 transport | PLN-5、SIA |

### 15.3 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-36-R1-01 | R1 的全程 binding、Codex 的精確 model、rollout 存取、record 原樣轉錄的雜湊 | **Orchestrator**。已核對：事件 79，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合；record SHA-256 見上表 |
| NV-36-R1-02 | 真實騎乘資料、保留行程、真實加油站與營業時段、預報、路況、暮光終、真實路線品質 | **acceptor**（RB-3、RB-7）；G-SRC、W-PLN-RREQ 的 DA derivation。維持 NOT VERIFIED |
| NV-36-R1-03 | 真實 LLM、拒答率、提案品質、AB-1／AB-9 的實際執行、API 支出；規則 3 的真實判定 | **acceptor**（W-PLN-LIVE、RB-4；W-VAL-R3）。維持 NOT RUN |
| NV-36-R1-04 | PLN-5 的 LM-6／transport、PLN-6 的 AS-\*／`Outcome`、SPEC-PLN 的整合與 phase acceptance | 之後各 Ticket 的 Executor、SIA reviewer、DA。維持 NOT VERIFIED |
| NV-36-R1-05 | E1 Lite、E2 | **acceptor**。NOT RUN（本 Ticket 排除；沒有執行 `experiments/`） |
| NV-36-R1-06 | GitHub Issue #36 的遠端現況 | Orchestrator。沒有連網；以 pack 原文的 SHA-256 比對 |
| NV-36-R2-01 | R2 與 correction 的全程 binding、rollout 存取、record 原樣轉錄 | **Orchestrator**。已核對：R2 是事件 82，`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合；Executor 全程 188 則，符合（事件 81）；R2 record SHA-256 見上表 |
| NV-36-R2-02 | 私有騎乘資料、保留行程上的效果與真實位置的隱私 | **acceptor**（RB-7）。維持 NOT VERIFIED；不以合成 probes 宣稱已驗證 |
| NV-36-R2-03 | 真實 Planner LLM 與外部 API、AB-1／AB-9、E1 Lite／E2 | **acceptor**。維持 BLOCKED／NOT RUN |
| NV-36-R2-04 | 第 9、14.7 節的 mutation 沒有由 reviewer 重跑；暫存工具不在 tracked evidence 內 | —（不影響 verdict）。R2 以完整測試、原始碼與獨立 probes 判定；mutation 是 self-verification，不是 gate |
| NV-36-01～09（第 12、14.9 節） | 真實資料、真實 LLM、規則 3、PLN-5／PLN-6 的接線、E1 Lite／E2、遠端 Issue、全稱宣稱、Executor binding | 同第 12、14.9 節的 owner；NV-36-08、NV-36-09 已由事件 81 核對（188 則，符合）；其他維持原狀 |
| NV-36-C-01 | run record 事件 80 記載的 DA record SHA-256 尾端（`…3d227f`）與本 Executor 重算值（`…28987f3d`）不同 | **Orchestrator**：核對並視需要以 record-only 的方式更正 run record；本 Executor 不修改它 |

### 15.4 交給之後 Ticket 的 tracked items

以 decision record 與 R1 第 6 節的原文為準。

| ID | 對象 | 要求（摘要） |
| --- | --- | --- |
| R-36-PLN5-1 | PLN-5（LM-10） | REPLAN 的提示說明 `leg` 的定義（CL-PLN-17：`outbound` 含折返點本身，`return` 從折返點之後開始）與「休息長度以整數分鐘表示」；`to_duration_min` 維持 1～600 的整數（RP-2） |
| R-36-PLN6-1 | PLN-6 | 交給 `plan_rounds` 的第 0 輪安排只來自 `arrange_round0` 與 BR-5 的加油休息（滿足 CL-PLN-18）；`plan_rounds` 入口的 `ValueError` 是程式錯誤，不轉成 `Outcome`（與 AS-7 的 `PlanResultInvalid` 同類） |
| C-4（本 worklog） | PLN-5 | REPLAN 步驟回傳 `planner.types` 的 `ReplanOutput`／`StepFailure`；拋出例外或其他物件在 PLN-4 都是 `no_valid_change` |
| C-5（本 worklog） | PLN-5、SIA | 空提案在 PLN-4 是 `not_materially_different`；PLN-5 的 JSON Schema 是否允許空的 `changes` 由它的契約核對 |
| C-8（本 worklog） | PLN-6 | `ReplanResult.stop_reason` → `result_kind`；`candidates()` 是全部輪次的候選；`breaks()`、`refuel_stops()` 是最後一輪評估所用的安排（S12）；InfeasibilityReport 依 AS-5；AR-2 的失敗以 `failed_round` 在 `plan_rounds` 之前處理（CL-PLN-15）；不把 `add_refuel` 的 `to_duration_s` 當成實際休息長度（C-2） |
| C-9（本 worklog） | PLN-5、PLN-6、SIA | ReplanInput 以真正的 LM-6 再檢查（PLN-6 AC(5)：送給 transport 的每一份輸入都通過 LM-6） |
| C-10（本 worklog） | PLN-6、SIA | 測試中的 PlanResult 外殼不是 AS-\* 的證明 |
| C-11（本 worklog） | SIA | `replan` 經由 `evaluate` 傳遞載入 `routes`、`pace`、`validator`、`sources`；`replan.py` 自己的匯入只限 DD-PLN-3 |
| C-12（本 worklog） | PLN-5、SIA | `client_factory` 與 transport 的計數由 PLN-5 依自己的契約測試 |

### 15.5 結案

- Issue #36（PLN-4）的 cycle 1：R1 BLOCKING（R1-36-01）→ DA 裁決 RS-36-01、RS-36-02（CL-PLN-17、CL-PLN-18）→ targeted correction（`17c126c`、`af455a1`）→ R2 PASS。沒有剩餘的 blocking finding，沒有新的 finding。
- 已 route 的 design questions 都有 decision：`decision-20261121-issue36-qda.md`（`bc3b48a`）。
- 第 15.4 節的 tracked items 是之後 Ticket 的要求，不是 #36 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- **最終 audit subject：`af455a1`**（實作 `9a8a637`＋correction `17c126c`）。之後只有 record-only 的變更：run record `eb5d36d`、R2 record `5f8d026`，以及本節。本節寫入前的 HEAD 是 `5f8d026`；本節在另一個 record-only commit。
- 沒有 push。
