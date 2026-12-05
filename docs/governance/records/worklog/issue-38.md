# Worklog — Issue #38（SPEC-PLN PLN-6）結果的組裝、入口與 G-PLN 的合成整合（`planner/assemble.py`、`planner/run.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #38（SPEC-PLN PLN-6），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **回報 `DONE_WITH_CONCERNS`**：新增 `planner/assemble.py`、`planner/run.py` 與 `tests/test_integration_pln.py`（122 個測試）；AC(1)～AC(7) 與每一項 follow-up 都有測試證據（第 6 節）；full pytest `10110 passed`（第 10 節）；最終 56 個 mutation 中 53 個 KILLED、3 個是等價 mutant（第 9 節）。Concerns 都不阻擋，各有 owner（第 11 節）。Independent audit 還沒有進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；派工時的 HEAD 是 `ac091a6`（Ticket BASE）。派工之後 Orchestrator 加了 record-only commit `2114d88`（run record）；實作 commit **`1f938f2`** 在它之後。本 worklog 在另一個 commit |
| 日期 | 2026-11-21 |

**本 Ticket 沒有任何真實 API 呼叫。** 測試只用 `LlmPlanner(ScriptedTransport)`；測試期間沒有建立 `anthropic.Anthropic`（假模組計數為 0），沒有建立 `SpendAuthorization`，沒有網路請求，沒有讀 `.env`、任何憑證或 `ANTHROPIC_BASE_URL` 以外的環境變數，沒有任何支出。所有 Planner 的回應都是腳本化的文字，只證明程式對這些回應的處理；不是語言模型的實際表現，也不是 AB-1、AB-9 或 E2 的實際執行。

## 1. Contract reference

- **Ticket**：Issue #38 的內文。scratchpad 原文檔（`issue4-pln-6-body.md`）以 `sha256sum` 重算為 `1997a5c900774d07b116a5bd573d550223b945ba2160f52b5bb4ec0e13a12d13`，與派工內容的值相同。內文是 `derivation-spec-pln.md` 第 6.0、6.6 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub。
- **Spec**：SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`），讀了全文。特別依據：DD-PLN-1～DD-PLN-5；PD-IO、PD-INJ、TL-1～TL-5；UN-\*、CQ-\*、BR-\*、AR-\*；EV-\*；RP-\*；LM-6、LM-8、LM-9；**第 4.9 節 RT-1、AS-1～AS-8、RN-1～RN-3**；第 4.10 節（FM-6）；第 6.0、6.6、8 節（SPLN-AC\*）；第 13 節 CL-PLN-1～CL-PLN-22（特別是 CL-PLN-2、3、4、10、11、15、16、18、22）。
- **共用的契約**：
  - SPEC-CON：PlanResult 與各物件（SC-\*）、V-1～V-16、TX-EXPL、TX-INF、TX-ALT、TX-CPLABEL、5.5 的路線錯誤文字、DF-1～DF-7、§13 CL-CON-1、CL-CON-2。
  - SPEC-VAL：ST-2～ST-5、R5-1～R5-6、§13 CL-VAL-1～CL-VAL-15、INV-T、INV-J、L1～L9。
  - SPEC-001：§2「隱私」「對語言模型的隱私」、4.1、4.3、4.4、4.9～4.13、§6、7.7、7.12；§9 的 S2、S12～S15、S20、S22、S26；DESIGN §8 測試規格第 13、14 項（D13、D14）。
- **Issue 建立之後追加的要求（TI-CON-PLN-R29，派工內容帶入；各自讀過原始 record 的該列）**：
  - **R-29-PLN6-1**、**R-29-PLN6-2**（`decision-20261120-issue29-qda.md` 第 85～86 行）。
  - **R-30-PLN6-1**（`decision-20261121-issue30-qda.md` 第 40 行）。
  - **R-32-PLN6-1**（`decision-20261121-issue32-qda.md` 第 76 行）、**R-32-PLN6-2**、**R-32-PLN6-3**（第 148～149 行）、**R-32-PLN6-4**、**R-32-PLN6-5**（第 480～481 行）。
  - **R-34-PLN6-1**（`decision-20261121-issue34-qda.md` 第 63 行）、**R-34-PLN6-2**（`decision-20261121-issue34-r1-qda.md` 第 90 行）。
  - **R-35-PLN6-1～R-35-PLN6-4**（`decision-20261121-issue35-qda.md` 第 46～49 行）。
  - **R-36-PLN6-1**（`decision-20261121-issue36-qda.md` 第 51 行）。
  - **R-37-PLN6-1**（`decision-20261121-issue37-qda.md` 第 65 行）。
  - 之前 Ticket 交給 PLN-6 的事項：`worklog/issue-35.md` §14 的 C-2、C-6、C-9；`worklog/issue-36.md` §15 的 C-8、C-9；`worklog/issue-37.md` §18 的 C-5、C-9、C-12、C-20、OBS-ALT-1～5；`worklog/issue-34.md` §17 的 NC-34-3；`worklog/issue-33.md` §13 的 CL-PLN-9 與輸入保護的限制。
- **其他約束（派工內容）**：CL-PLN-10、CL-PLN-11（R-34-PLN-1）：不修改 `planner/__init__.py`、`planner/llm/*` 與既有測試；新名稱在 `assemble.py`、`run.py` 的 `__all__`；E-9 以 AST 與 `python -I -c` 證明（測試明確把 `src` 加進 `sys.path`）。不修改 `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`pace/`、`ingest/` 與 PLN-1～PLN-5 的 `planner/*`。高風險類別 **H-4**、**H-2**、**H-3**。只用合成證據。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；Implementation Profile default-v2 §3～§5、§9；治理本文 §3.5、§3.7、§3.8。
- **讀過的教訓**：步驟之間不遺失值的類別；`repr`、訊息、例外 args 與鏈都不回顯輸入、引文、座標或模型輸出；畸形輸入 fail closed；公開出口清除例外鏈；「所有輸入」的宣稱只限於測過的範圍。

## 2. Executing role and binding reference

- **角色與派工**：角色是 `executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：
  - 檔案：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ac7d03189e61f4a52.{meta.json,jsonl}`。
  - `meta.json`：`agentType` 是 `gov-executor`，`description` 是「Executor: PLN-6 (#38)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- **自我觀測**：agentId `ac7d03189e61f4a52`。撰寫本節時，jsonl 中 `"model"` 是 `claude-opus-5-5` 的有 349 筆、`"effort"` 是 `high` 的有 347 筆，兩者的集合都只有 1 個元素。這是 Executor 的自我觀測，不是派工者的核對；之後的訊息不在計數內。派工者在採用 return 前依第 3.6 節做全程核對。
- **Bounded assignments**：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，也沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍**（Ticket 6.6＋第 1 節的 follow-ups）：
  - 新增 `src/moto_copilot/planner/assemble.py`（RT-1、AS-1～AS-8）。
  - 新增 `src/moto_copilot/planner/run.py`（RN-1～RN-3，對外的入口）。
  - 新增測試檔 `tests/test_integration_pln.py`（AC(1) 的整合、AC(2) 的各路徑、AC(3)～AC(7) 與 follow-ups，以及組裝函式的單元測試）。
  - 本 worklog。
  - 沒有建立 `tests/pln_synthetic.py`：合成資料在測試檔內，另外唯讀匯入既有測試模組的輔助內容：`test_integration_rte`（合成幾何、衍生路段表、加油站、軌跡）、`test_routing_engine`（引擎替身、GPX 位元組）、`test_planner_pln3`（Profile、證據、規則 3 的 stub、加油站輸入、掃描函式、LF 檢查）、`test_planner_pln2`（匯入與 I/O 的 AST 檢查器）、`test_plan_con1`（用語掃描）。
- **排除**（Ticket 6.6，沒有做）：介面（G-APP）；真實 API（W-PLN-LIVE）；正式的 resolver（W-PLN-RREQ；測試以合成 resolver 代替）；知識庫（W-PLN-KB；`citations` 一律是空清單）；工具資料的取得（G-SRC；暮光終、加油站、路況以合成輸入注入）；規則 3 的實際判定（W-VAL-R3；注入的 stub）。
- **沒有修改的路徑**：
  - `planner/__init__.py`、`guard.py`、`form.py`、`types.py`、`profile.py`、`understand.py`、`breaks.py`、`evaluate.py`、`replan.py`、`planner/llm/*`。
  - `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`contracts/`、`ingest/`、`pace/`。
  - `experiments/`（含 `e1_lite/`、`freeze/`、`llm_smoke_test/`）、`app/`、`ANALYSIS_PLAN.md`。
  - 既有測試、`tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、`.streamlit/`、其他 records（含 run record；沒有 stage 它）、`docs/review/ui-delta-review-20261120.zip`（沒有 stage）。
  - 沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。

## 4. Work performed

1. 讀第 1 節的契約、follow-up records 的各列、各 worklog 的結案節與治理文件；以 `sha256sum` 核對 Issue 內文。
2. 讀要使用的程式：`planner/types.py`、`understand.py`、`breaks.py`、`evaluate.py`、`replan.py`、`profile.py`、`form.py`、`planner/llm/__init__.py`、`steps.py`、`transport.py`、`privacy.py`、`prompts.py` 的 Schema；`plan/__init__.py`、`texts.py`（TX-EXPL、TX-INF、TX-ALT、路線錯誤文字）、`schema.py`、`validate.py`（V-2～V-16）；`validator/__init__.py`、`rule5.py`（`check_traceability`、`is_mask_eligible`、`is_road_name_usable`、`rule5_attempt`、`rule5_result`）；`routing` 的 `AdoptedRoute`、`AdoptedLeg`、`RouteFailure`、`acquired_at`；既有測試的合成輔助內容。
3. 實作 `assemble.py`、`run.py`；在 scratchpad 以合成路線探查主情境（Clarification → 回程 → CONDITIONAL）與只有數字的道路名稱的模板。
4. 寫 `tests/test_integration_pln.py`；full pytest 一次（第 10 節的第一次）；再依 mutation 規劃時找到的缺口補測試（S2b、FEASIBLE 的模板、`engine_time_s`、`snapshot_at`、外來的 `RS-` 代號、EXPLAIN 步驟拋出例外或給出畸形輸出、V-9 拒絕 Planner 文字）。
5. 暫時性的 mutation checks（第 9 節），每一輪結束後以 SHA-256 核對兩個檔已還原。
6. 實作 commit `1f938f2`（本機，沒有 push）；在這個 subject 上執行 full pytest（第 10 節）；撰寫本 worklog。

## 5. Decisions and assumptions

都是 accepted contract 內的 HOW，沒有改變 requirement、AC、invariant 或 gate；每一項都在 fail-closed 的方向。可能需要 DA 知悉的讀法另列在第 11 節（concerns）。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **公開介面**。`run.__all__`：`start_plan`、`continue_plan`、`PlanContext`、`Outcome`（型別聯集）、`OUTCOME_TYPES`、`FormBlocked`、`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`Clarification`、`PreparationFailed`、`PlanOutcome`、`PendingRun`、`PlanResultInvalid`。`RefuelUnsupported`、`BreakBlocked`、`Clarification` 是 `planner.types` 的同一物件，`PreparationFailed` 是 `planner.evaluate` 的同一物件（不另定一份）。`assemble.__all__`：`route_name`、`route_summary`、`plan_request`、`evidence`、`compose_template`、`explain_input`、`mask_names`、`rule5_gate`、`Rule5Gate`、`Template`、`infeasibility_report`、`route_error`、`plan_result`、`PlanResultInvalid`、`ROUTE_NAME_SEPARATOR` | R-34-PLN6-1、CL-PLN-10、CL-PLN-2 |
| D-2 | **`PlanContext`**：RN-1 的十一個欄位（`profile`、`vocabulary`、`planner`、`resolve_route`、`pace`、`dusk`、`stations`、`road_events`、`rule3`、`request_id`、`now`），凍結的 dataclass，建立時與每個入口再檢查型別（`rule3` 必填、沒有預設，TL-4；`request_id` 依 SC-1；`now` 有時區）；`repr` 是 `PlanContext()` | RN-1、TL-4、CL-PLN-14 |
| D-3 | **RN-2 的順序與錯誤**：表單檢查（不通過 → `FormBlocked`，不呼叫任何東西）→ `check_vocabulary_for_profile`（R-34-PLN6-2）→ CL-PLN-16（`source_available = True` 而 `evidence` 不是 `EV-ROAD` → 固定訊息的 ValueError）→ `check_tool_evidence`（TL-5、S8）→ UNDERSTAND。這三項檢查不通過都拋出，不是 `Outcome`，UNDERSTAND 之前所以 transport 呼叫 0 次 | R-34-PLN6-2、R-35-PLN6-2、TL-5 |
| D-4 | **UNDERSTAND**：`UnderstandInput` 依 LM-9（`form` 的時間是 DF-1、日期是 DF-7）；只有目標 GPX、沒有行程描述時，`free_text` 是空字串（見 C-1）。步驟拋出例外 → `StepFailure("understand", "api_error")` → `PlannerUnavailable`；任何 `StepFailure`（含 `privacy_block`）與 `interpret` 判定的 `invalid_output` 都是 `PlannerUnavailable`（TX-PLANNER-UNAVAILABLE） | LM-8、R-37-PLN6-1、#37 C-9 |
| D-5 | **解讀之後**：`RouteNotResolved` → `not_in_gazetteer` 的 route_error（`unresolved` 以「、」相接）；`RefuelUnsupported` 原樣回傳；`Clarification` → `Clarification(request, PendingRun)`（見 D-6）；`Understood` → 路線解析。`continue_plan` 不呼叫 UNDERSTAND | RN-2、UN-5、UN-7、AS-8 |
| D-6 | **`PendingRun`**：RN-1 的 `pending`。PLN-2 的 `PendingPlan` 沒有表單，`continue_plan(pending, answers, ctx)` 又需要表單（期限、出發油量、原文、`data_mode`），所以 `PendingRun` 保存 PLN-2 的 `PendingPlan`、已通過檢查的 `PlanForm` 與 `start_plan` 的詞彙表、Profile；只有 `run` 能建立；`repr` 是 `PendingRun()`。`continue_plan` 再跑 `check_form`、要求同一份詞彙表與 Profile（否則 ValueError）、再做 D-3 的三項檢查，再 `apply_answers`（缺答案的 ValueError 不轉成 `Outcome`）（見 C-7） | RN-1、CQ-8 |
| D-7 | **Resolver**：`ctx.resolve_route` 拋出例外、回傳 `ResolvedRoute` 與 `RouteFailure` 以外的物件、`RouteFailure` 的代碼不在 4.13 的六個（或 `target_gpx_not_round_trip` 的 case 不是兩種之一）、或 `ResolvedRoute` 不是這個請求的路線（行程型態不同、來源與 `target_gpx_ref` 不符、`routing` 的 `RS-` 代號與 `snapshot_id` 不符）→ route_error `routing_unavailable`；例外不保存（見 C-2） | DD-PLN-5、R-29-PLN6-2 |
| D-8 | **路線準備之後的順序**：`prepare_route`（`PreparationFailed` 原樣回傳）→ RouteSummary 與 Evidence → EV-4 已失敗則 `failed_round(TX_STEP_COVERAGE)`，之後什麼都不跑（不算 AR-2 的 ETA、不對應休息）→ `map_rider_breaks`（`BreakArrangementError` → `failed_round(TX_STEP_CATALOG)`；`BreakBlocked` 原樣回傳）→ AR-2 的無休息 ETA：`guarded_eta(departure_time=earliest_departure, breaks=[])`，`EvaluationError` → `failed_round(TX_STEP_ETA.format(time=fmt_time(earliest_departure)))` → `arrange_round0`（第 0 輪只來自它，`refuel_stops = []`）→ `plan_rounds`（入口的 ValueError 是程式錯誤，照原樣拋出）。AR-2 的 ETA 每次都算，因為 `arrange_round0` 的介面一律需要它（見 C-6） | CL-PLN-15、R-35-PLN6-1、R-36-PLN6-1、#35 C-1、C-6 |
| D-9 | **結果的種類**：`stop_reason` 是 None → `evaluation_failed`；`found` → AS-4 的關卡通過是 `plan`、沒通過是 `output_validation_error`（`recommended_plan_id` 保留）；其他三種 → `infeasible`（AS-5）。`evaluation` 是最後一輪的 `evaluation()`；`candidates` 是全部輪次；`replan_rounds` 是 `round_records()`；`adopted_conditions` 的休息與加油停留是 `ReplanResult.breaks()`、`refuel_stops()`（S12）。在第 0 輪安排之前就失敗時，`adopted_conditions` 的兩個清單是空的（第 0 輪沒有形成，見 C-5） | #36 C-8、CL-CON-1、S12 |
| D-10 | **RT-1**：`routing` 路線的名稱是 route request 的 `origin`、各 `via`、`destination` 的 `name` 以「 → 」相接；`target_gpx` 是 None（由 `routes` 命名） | RT-1 |
| D-11 | **AS-2**：`routing` 的 `distance_m` 是 `AdoptedRoute.legs` 的整數 `distance_m` 總和，`engine_time_s` 是快照各 leg 的總和，快照每個 leg 的 `freeway_check` 必須是 `pass`（否則 ValueError，fail closed）；來回的 `leg_length_diff_pct` 以 DF-4 寫出再存成 `float`，旗標以存下的值判定 ＞ 2；`target_gpx` 的 `distance_m` 是各 leg 長度總和以 half up 取整數（見 C-11）；`road_names` 是去程再回程依序相接 | AS-2 |
| D-12 | **AS-6**：`EV-ETA`（`built_at` 是配速表表頭的 `built_at` 換成 `+08:00`，`coverage` 的趟數是表頭的 `n_trips`）、`EV-PROFILE`（`source` 是 SPEC-001 §6 建議表的「Rider Profile」，見 C-9）、`EV-ROUTE`（`routing`：`snapshot_at` ＝ `acquired_at(snapshot)`；`target_gpx`：`built_at` ＝ `now`），再接注入的 `EV-DUSK`、`EV-STATION`、`EV-ROAD`、規則 3 的證據（非 None 才放，深拷貝，`simulated` 原樣）。route_error 的 `evidence` 是空清單（見 C-12） | AS-6、TL-5、NFR5 |
| D-13 | **AS-3／CL-PLN-4**：S1；終點 ETA 都有值時 S2a（`margin` 以 DF-2，`time_margin_s` 是 None 或負數是程式錯誤），否則 S2b；道路名稱依 CL-PLN-4 第 1 點；S4 只列推薦候選 `fuel_plan.checkpoints` 中 `refuel_planned` 的檢查點，依它的順序，名稱依 CL-PLN-4 第 2 點，不去重（見 C-13）；S5 在 `CONDITIONAL` 時以「規則 n」依編號列出 UNKNOWN 的規則。模板的形狀只由兩個判斷式決定，不試呼叫 `check_traceability`。EXPLAIN 的 `road_names`、`refuel_names` 是同一份清單 | AS-3、CL-PLN-3、CL-PLN-4、R-32-PLN6-2、R-32-PLN6-4、R-30-PLN6-1 |
| D-14 | **AS-4 的遮蔽名稱**：詞彙表各地點的 `name` 與 `aliases`、出發錨點的 `name`、路線目錄檢查點非 null 的 `name`，只放 `is_mask_eligible` 成立的，去重；不放入道路入口的名稱（見 C-10），從不放 Planner 的文字 | AS-4、CL-PLN-3、R-32-PLN6-1 |
| D-15 | **AS-4 的關卡**：(1) 模板 FAIL → `output_validation_error`，`rule5_log` 只有這一筆，**不呼叫 EXPLAIN**（見 C-4）；(2) EXPLAIN 只呼叫一次；只接受 `type(...) is ExplainOutput` 而且重新讀出的 `text` 是 1～600 字元的 `str`；`StepFailure`、步驟拋出例外、其他物件或被改過的輸出 → `not_generated`（沒有這一筆 log）；通過 → 附加（中間不加字元）、`attached`；沒通過 → `rejected`，不顯示；(3) 最後顯示的全部文字再檢查（`final_output`），FAIL → `output_validation_error`。`attempt` 依序編號；`checked_at` 是 `ctx.now`。Planner 的文字只交給規則 5，不讀它做任何其他判斷 | AS-4、7.7、D13、D14、H-4、LM-8 |
| D-16 | **AS-5**：`summary` ＝ TX-INF-SUMMARY（`n` 是最後一輪的候選數）＋每條 `fail_counts` ＞ 0 的規則一句 TX-INF-RULE，中間不加字元；`representative` 只用 `validator.representative_failure`，只放 `plan_id`；`alternatives` 是代表性失敗候選 FAIL 的規則依編號各一則 TX-ALT，`verified`、`auto_executed` 都是 `false` | AS-5、R-30-PLN6-1 |
| D-17 | **AS-8**：`message` 與 `actions` 取 5.5（`actions` 是只有那一則文字的清單）；`target_gpx_not_round_trip` 依 `RouteFailure.case` 選兩則之一；`not_in_gazetteer` 的 `unresolved` 寫進訊息、也放在 `unresolved`，其他代碼 `unresolved` 是空清單 | AS-8、S14 |
| D-18 | **AS-7**：所有 PlanResult 都經 `assemble.plan_result` 這一個出口，回傳前 `validate_plan_response`；違反 → `PlanResultInvalid`（`violation_ids` 只有 V-ID，訊息只列 V-ID）。ClarificationRequest 回傳前也再檢查一次 | AS-7、E-8 |
| D-19 | **例外與 repr**：兩個模組的公開函式以 `_no_chain` 包住（同一個例外物件、清除 `__cause__`／`__context__`）；捕捉注入工具的例外時只設旗標，在處理區塊之外組成結果，例外不保存。`FormBlocked` 的 `repr` 只有 FM-2 代碼；`PlannerUnavailable()`、`PlanOutcome(result_kind=...)`、`PendingRun()`、`Rule5Gate(...)`、`Template(...)` 都只有計數或固定值 | DD-CON-2、DD-PLN-5、CL-PLN-14、#37 C-20 |
| D-20 | **隔離**：兩個模組只匯入標準函式庫、`moto_copilot.plan`、`moto_copilot.validator`、`moto_copilot.routing` 的 `RouteFailure` 與 `acquired_at`（DD-PLN-3 列出的名稱），與 `planner` 的 `assemble`、`breaks`、`evaluate`、`form`、`profile`、`replan`、`types`、`understand`；不匯入 `pace`、`routes`、`sources`、`contracts`、`ingest`、`experiments`、`planner.llm`、LLM 或 HTTP client；不建立 `SpendAuthorization`；每一個 ETA 都經 `planner.evaluate` | DD-PLN-2、DD-PLN-3、R-35-PLN6-3、R-37-PLN6-1 |

## 6. E-2：AC 與 follow-ups 的測試（`tests/test_integration_pln.py`，全部 PASS，subject `1f938f2`）

| AC／要求 | 測試 | 結果 |
| --- | --- | --- |
| AC(1) SPLN-AC2：`start_plan` → `Clarification`（來回、途經點的休息沒有方向，U-11 逐字）→ `continue_plan`（「回程」）→ `plan`（規則 4 `R4_NO_SOURCE` UNKNOWN → `CONDITIONAL`） | `test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan` | PASS |
| AC(1) 休息在回程的 `waypoint` 檢查點、`eta_typ` 含它（S65、S67） | 同上：`adopted_conditions.breaks` 一筆 1200 s、`clarification`，檢查點是名為「Synthetic via A」、在折返點之後的 `waypoint`；每一次候選的 `compute_eta` 都收到這筆休息；06:00 候選的 `eta_typ_end` 比 AR-2 的無休息 ETA 晚恰好 1200 s | PASS |
| AC(1) `ridden_share_pct` ＝ `compute_ridden_share` | 同上，並 `test_ac3_s20_…` | PASS |
| AC(1) 模板通過規則 5、無法追溯的 Planner 文字（`23:59`）`rejected` 不在 `explanation`、`rule5_log` 三筆（S13） | 同上：`[(1, template, PASS), (2, planner, FAIL), (3, final_output, PASS)]`，`untraceable_values == ["23:59"]` | PASS |
| AC(1) 每一個環節實際經過 PLN-1～PLN-5、SPEC-VAL 與 `routes` | 同上：spy 記錄 `check_form`、`check_vocabulary_for_profile`、`interpret`、`apply_answers`、`prepare_route`、`build_catalog`、`compute_ridden_share`、`map_rider_breaks`、`guarded_eta`、`arrange_round0`、`plan_rounds`、`check_category_scheme`／`compute_eta`（1＋44 次，次數相等）、`check_traceability`；Planner 是 `LlmPlanner(ScriptedTransport)`；配速表在測試中以 `pace.build_pace_table` 由合成衍生路段表建立；resolver 經 `routing.get_route` 的 Snapshot Mode | PASS |
| AC(2) `infeasible` 經一次合法的重新規劃後 `found` | `test_ac2_infeasible_then_one_legal_replan_then_found`（出發油量 21 % 使規則 2 FAIL；REPLAN `add_refuel` → 第 1 輪 `found`；呼叫 UNDERSTAND、REPLAN、EXPLAIN） | PASS |
| AC(2) 兩次後仍不可行：`infeasible`、代表性失敗候選、TX-ALT | `test_ac2_two_replans_still_infeasible_with_the_representative_and_tx_alt`（`max_replans`；`representative` 在最後一輪、由 `validator.representative_failure` 選出；TX-ALT R2 逐字；`summary` 依 TX-INF 逐字） | PASS |
| AC(2) `evaluation_failed` | `test_ac2_r29_pln6_1_evaluation_failed_by_rule3_raising[1/5]`（第 1 個候選中止：`candidates_evaluated = 0`、`NO_CANDIDATES`；第 5 個：4 個）；`test_ac2_r35_pln6_1_…ar2_eta_failure…`；`test_ac2_r35_pln6_1_an_ev4_failure_…`；`test_ac2_a_catalog_that_does_not_fit_…`（BR-1） | PASS |
| AC(2) `route_error` 六個代碼、`target_gpx_not_round_trip` 兩則（S14）、S15 | `test_ac2_route_error_not_in_gazetteer_from_un5`、`…snapshot_missing_from_an_empty_store`、`…errors_of_the_engine_in_the_normal_mode[highway_in_route/routing_unavailable]`、`test_ac2_s14_route_errors_of_the_target_gpx_…[target_gpx_invalid/end_not_at_start/turnaround_unconfirmed]`（都經真的 `routing.get_route`）、`test_ac2_a_resolver_that_fails_or_misbehaves_…`（7 種）；`assert_route_error`：`message`／`actions` 與測試中逐字寫出的 5.5 相同，`route`、`evaluation` 等是 null，三個清單是空的，沒有任何「數字＋公里」、沒有道路名稱，Planner 的 `route_text` 不被當成路線 | PASS |
| AC(2) `FormBlocked`：行程描述被擋下時 Planner 呼叫 0 次（S26） | `test_ac2_s26_form_blocked_calls_no_planner`（4 種寫法 × `LlmPlanner(ScriptedTransport)` 與計數的假 `PlannerSteps`：transport 0 次、假物件 0 次、resolver 0 次；`repr` 不含原文）；`test_ac2_form_blocked_returns_every_error_…`（缺出發油量不進入規劃） | PASS |
| AC(2) `PlannerUnavailable`（UNDERSTAND 拒答） | `test_ac2_planner_unavailable_when_understand_fails`（`refusal`、`budget`、不是 JSON、transport 拋出）、`…for_an_output_that_breaks_un1`、`test_r37_pln6_1_an_understand_step_that_raises_…` | PASS |
| AC(2) `RefuelUnsupported` | `test_ac2_refuel_unsupported`（TX-REFUEL-UNSUPPORTED 逐字；resolver 0 次） | PASS |
| AC(2) `BreakBlocked` | `test_ac2_break_blocked_when_the_direction_question_is_not_answered`（U-12 逐字） | PASS |
| AC(2) `output_validation_error`（單元測試直接對 AS-4 的關卡給不合格的模板） | `test_ac2_d13_the_gate_given_a_failing_template_is_output_validation_error`（`passed = False`、`rule5_log` 一筆、EXPLAIN 0 次；組成的 `output_validation_error` 通過 E-8）、`test_ac2_d13_a_failing_final_check_…`（第 (3) 步） | PASS |
| AC(3) S2 | 每一個結果都經 `outcome_result` → `validate_plan_response`（含 V-2）；`test_ac3_s2_every_result_kind_has_the_4_3_shape` | PASS |
| AC(3) S12 | `test_ac3_s12_adopted_conditions_are_the_last_round_and_nothing_else_changed`（兩次 REPLAN 後的休息與加油停留；日期、期限、出發油量、路線不變）；AC(2) 的 `found` 測試 | PASS |
| AC(3) S20：涵蓋比例與去回里程差的數值等於路線摘要 | `test_ac3_s20_the_coverage_and_leg_difference_are_the_route_summary_values`（與獨立計算比對；以這兩個值寫出的 5.5 句子通過規則 5；`engine_time_s`、`road_names`、`EV-ROUTE.snapshot_at`） | PASS |
| AC(3) D13、D14 | `test_ac3_d13_d14_end_to_end_a_template_that_fails_is_output_validation_error`（強制模板 FAIL：不顯示狀態、`recommended_plan_id` 保留、不重新評估、不呼叫 EXPLAIN、FAIL 的文字只在 `rule5_log`）；AC(1)、R-32 的 `rejected` 案例（D14） | PASS |
| AC(4) H-4：Planner 寫「FEASIBLE」等狀態時結果不變 | `test_ac4_h4_planner_text_cannot_change_any_status`（4 種文字；與另一段文字的同一計畫比較：`candidates`、`replan_rounds`、`recommended_plan_id`、模板、`rule5` 都相同） | PASS |
| AC(5) E-8；送給 transport 的每一份輸入都通過 LM-6（S22） | `outcome_result` 與 `assert_valid`；autouse fixture 在每個測試結束時對每一個 `ScriptedTransport` 的每一份文字跑 `outgoing_problem`、`serialized_problem`，並確認沒有合成幾何的座標；`test_e4_the_lm6_and_rn3_checks_catch_what_they_must` | PASS |
| AC(6) RN-3：transport 呼叫 ≤ 4 | 同一個 fixture 對每個 transport 檢查（UNDERSTAND ≤ 1、REPLAN ≤ 2、EXPLAIN ≤ 1、合計 ≤ 4）；`test_ac6_rn3_a_plan_with_two_replans_and_an_explanation_makes_four_calls`（恰好 4） | PASS |
| AC(7) E-4、E-9 | 第 7 節 | PASS |
| R-29-PLN6-1 | `test_ac2_r29_pln6_1_a_catalog_that_cannot_be_built_is_preparation_failed`（不合格的合成加油站 → `PreparationFailed`，沒有 PlanResult、沒有 `PlanResultInvalid`）；`…evaluation_failed_by_rule3_raising[1]`（通過 V-2、V-13） | PASS |
| R-29-PLN6-2 | `test_r29_pln6_2_the_producer_invariants_of_c6`；route_error 的 5.5 逐字見 AC(2) | PASS |
| R-30-PLN6-1 | `test_ac2_two_replans_…`（spy：`representative_failure` 收到最後一輪）、`test_r30_pln6_1_the_template_departure_is_df1_of_the_departure_time`（出發 06:00:30 起算）、`test_r30_pln6_1_the_modules_never_rank_or_use_rank_key`（AST） | PASS |
| R-32-PLN6-1 | `test_r32_pln6_1_the_template_and_the_mask_names`（模板與測試中依 SPEC-CON 4.4(b) 寫出的文字逐字相同；遮蔽名稱只來自詞彙表名稱與別名、出發錨點、檢查點；CL-VAL-5 (v) 的剩餘數字 `7` 使 Planner 文字 `rejected`；被拒的文字不顯示、不送出） | PASS |
| R-32-PLN6-2、R-32-PLN6-3 | `test_r32_pln6_2_r32_pln6_5_stations_named_or_labelled_and_the_template_passes`（`null`、`101`、`合成站12`、`合成站 5 公里` 以代號標籤、`Synthetic Station Good` 以名稱指名；模板 PASS） | PASS |
| R-32-PLN6-4 | 同上與 `test_r32_pln6_5_…`：EXPLAIN 的 `road_names`、`refuel_names` 等於模板的清單 | PASS |
| R-32-PLN6-5 | `test_r32_pln6_5_digit_only_road_names_and_the_template_passes`（`330`、`1`、`00`、`84.0`；以及與這個計畫的餘裕 `2`、里程 `6.1`、時間 `16`、`57` 相同的名稱；模板 PASS；「330 公里」的 Planner 文字 `rejected`）、`test_r32_pln6_5_an_unusable_road_name_gives_s3_…`（S3、`road_names` 空；模板與 Planner 文字都 PASS → `final_output` PASS）；R-32-PLN6-2 的測試 | PASS |
| R-34-PLN6-1 | `test_r34_pln6_1_run_is_the_entry_point_with_every_outcome_type`、`test_r34_pln6_1_this_file_imports_the_entry_point_from_run_not_from_the_package` | PASS |
| R-34-PLN6-2 | `test_r34_pln6_2_a_vocabulary_that_does_not_fit_the_profile_raises_before_understand`（ValueError、沒有鏈、transport 0 次） | PASS |
| R-35-PLN6-1 | `test_ac2_r35_pln6_1_an_ar2_eta_failure_…`（`guarded_eta` 以 `earliest_departure`、`breaks = []`；TX-STEP-ETA 06:07）、`test_ac2_r35_pln6_1_an_ev4_failure_…`（沿用涵蓋比例；AR-2 的 ETA 不算） | PASS |
| R-35-PLN6-2 | `test_r35_pln6_2_a_road_source_without_ev_road_raises_before_understand` | PASS |
| R-35-PLN6-3 | `test_r35_pln6_3_and_r37_pln6_1_by_ast`；AC(1) 的 `compute_eta` 次數等於 guard 次數 | PASS |
| R-35-PLN6-4 | `test_r35_pln6_4_a_profile_without_tank_or_consumption_…[tank_capacity_l/consumption_l_per_100km]`（`R2_PROFILE_INCOMPLETE`、沒有 FEASIBLE；對照組 FEASIBLE、模板逐字） | PASS |
| R-36-PLN6-1 | `test_r36_pln6_1_round_0_comes_only_from_arrange_round0_and_a_refused_arrangement_raises` | PASS |
| R-37-PLN6-1 | `test_r37_pln6_1_privacy_block_at_understand_…`（`PlannerUnavailable`，送出 0 次）、`…at_replan_is_no_valid_change`、`…at_explain_is_not_generated`；`test_r35_pln6_3_and_r37_pln6_1_by_ast`（沒有 `SpendAuthorization`、`AnthropicTransport`、`LlmPlanner`、`planner.llm`） | PASS |
| LM-8 的 EXPLAIN | `test_lm8_an_explain_failure_is_not_generated_and_the_plan_stays`、`test_as4_an_explain_step_without_a_usable_text_is_not_generated` | PASS |
| AS-3 S2b、AS-6、RT-1、AS-8、AS-7 | `test_as3_s2b_when_the_end_eta_is_unknown`、`test_as6_the_evidence_of_a_routing_plan`、`test_a_target_gpx_round_trip_plan_without_a_trip_description`、`test_rt1_…`、`test_route_error_records_for_every_code`、`test_plan_result_invalid_names_only_the_v_ids`、`test_as7_a_planner_text_that_rule5_passes_but_v9_refuses_…` | PASS |
| TL-4、TL-5、CQ-8、DD-CON-2、CL-PLN-14、唯讀 | `test_tl4_without_rule3_no_plan_starts`、`test_tl5_live_evidence_in_snapshot_mode_…`、`test_cq8_a_missing_answer_is_an_error_not_an_outcome`、`test_errors_of_the_entry_points_have_no_chain_and_echo_nothing`、`test_cl_pln_14_reprs_show_no_input`、`test_outcomes_are_read_only_and_give_copies`、`test_only_run_makes_plan_outcomes_and_pending_runs`、`test_continue_plan_needs_the_context_of_start_plan`、`test_the_context_is_checked_when_it_is_built` | PASS |
| E-7、LF | `test_e7_wording[assemble/run]`、`test_lf_line_endings[3 個檔]` | PASS |
| AS-2 的旗標 | `test_as2_the_leg_difference_flag_is_decided_on_the_stored_value[2.0/2.1/1.9]` | PASS |

## 7. E-1、E-3～E-9

- **E-1**：見第 10 節。沒有新增 xfail 或 skip。
- **E-3**：資料全部是合成的：路線是 `tests/test_integration_rte.py` 以公式產生、0°N 0°E 附近公海上的合成幾何；引擎回應是 `tests/test_routing_engine.py` 的替身，快照存在 pytest 的 `tmp_path`；目標 GPX 是測試中產生的位元組；配速表在測試中以 `pace.build_pace_table` 由合成衍生路段表建立；詞彙表（`Synthetic origin`、`Synthetic via A`、`Synthetic destination`、別名「合成起點廣場」）、加油站（`SYN-ST-*`）、營業時段、暮光終、路況（沒有來源；R-35-PLN6-4 用合成的 `EV-ROAD`）、證據、Rider Profile 與規則 3 的 stub 都是虛構的。diff 中沒有真實軌跡、住家附近的座標或私人位置。
- **E-4**：每個測試都有 autouse fixture：`socket.socket.connect` 與 `socket.create_connection` 換成會拋出例外的函式；`sys.modules["anthropic"]` 換成會計數的假模組，計數在每個測試結束時必須是 0。生效的證據：`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`。**測試期間沒有建立 `anthropic.Anthropic`**。Planner 一律是 `LlmPlanner(ScriptedTransport)`（`ScriptedTransport` 在測試檔內；PLN-1 AC(2) 另用計數的假 `PlannerSteps`）；沒有使用 `AnthropicTransport`、`client_factory` 或 `SpendAuthorization`，所以「假的 `client_factory` 計數」以假模組的計數代替（與 PLN-3、PLN-4 相同）。同一個 fixture 在每個測試結束時對每一份送給 transport 的文字檢查 LM-6（AC(5)）與 RN-3（AC(6)）。
- **E-5**：見第 10 節的 E-5 段落。
- **E-6**：見第 8 節。
- **E-7**：`assemble.py`、`run.py` 通過 `con1._wording_violations` 與禁用詞掃描（`test_e7_wording`，另掃描「最晚的可行」）。結果文字中沒有「最晚的可行出發時間」（`evaluation_failed` 的測試）。本 worklog 的寫法：保守估計不稱為百分位數，降雨的規則不稱為官方警特報，不與 Google Maps 比較，不宣稱門檻或折返判斷已驗證，隱私說明不宣稱檔案只留在本機；scripted 或合成的結果不寫成 LLM、AB-1、AB-9 或 E2 的實際執行。
- **E-8**：本 Ticket 產生的每一個 PlanResult 都經 `assemble.plan_result` 的 `validate_plan_response`（AS-7）；每一個測試再以 `assert_valid` 檢查一次；ClarificationRequest 在 `run` 中與測試中都檢查。
- **E-9**（CL-PLN-11）：
  - AST（`test_e9_ast_the_new_modules_import_only_what_dd_pln_3_allows[assemble/run]`）：允許的只有標準函式庫（不含 PLN-2 測試的禁止清單）、`moto_copilot.plan`、`moto_copilot.validator`、`moto_copilot.routing` 的 `acquired_at`、`RouteFailure`，與 `planner` 的 `assemble`、`breaks`、`evaluate`、`form`、`profile`、`replan`、`types`、`understand`；沒有開檔、log、`print` 或環境變數。檢查器的正反例：`test_e9_the_pln6_import_checker_catches_what_it_must`。另有 `test_r35_pln6_3_and_r37_pln6_1_by_ast`（沒有 `pace`、`compute_eta`、`planner.llm`、`SpendAuthorization`）。
  - 子行程（`test_e9_python_isolated_import_loads_no_llm_and_no_http[assemble/run]`）：`python -I -c "…; sys.path.insert(0, <src>); import moto_copilot.planner.<module>; …"`。**package 沒有安裝，所以子行程明確把 `src` 加進 `sys.path`**（`-I` 不把腳本目錄與工作目錄放進去），測試的 docstring 寫明了這一點。確認 `sys.flags.isolated == 1`；`sys.modules` 中沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http.client`、`socket`、`ssl`、`experiments`、`moto_copilot.planner.llm`（名稱或前綴）。
  - `import moto_copilot.planner` 仍然不載入 `run`、`assemble`、`anthropic` 與 `planner.llm`（CL-PLN-10，`test_e9_the_package_import_still_loads_only_form_guard_and_plan`）；PLN-1～PLN-5 既有的 E-9 測試照常通過，沒有修改。

## 8. E-6：H-4、H-2、H-3 self-verification

依 `decision-20261117-high-risk-categories.md` 第 5 節的清單逐項核對。這是 self-verification，不是 audit。

**H-4（判定 3.4 第 2 項：Planner 輸出與 Validator 結果的合併、規則 5 的關卡、計畫狀態不可被改寫）**

| 項目 | 證據 |
| --- | --- |
| 計畫狀態與規則結果不能被 Planner 改寫 | Planner 的 EXPLAIN 文字只交給 `check_traceability`，程式不讀它做其他判斷；`test_ac4_h4_…`（4 種狀態字眼）。狀態、規則、候選、推薦都來自 PLN-3／PLN-4／`validator` |
| 規則 5 未通過時不顯示計畫狀態 | 模板 FAIL 或 `final_output` FAIL → `output_validation_error`，`explanation` 是 null（D13 的三個測試）；M07、M10、M38 KILLED |
| 沒通過的 Planner 文字不在輸出、不重新產生 | `rejected` 的案例（AC(1)、R-32 三個）；EXPLAIN 最多一次（RN-3 的 fixture）；M08、M09、M11 KILLED |
| 缺漏、失敗的每一條路徑是明確結果，不是計畫 | `PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`PreparationFailed`、`evaluation_failed`（EV-4、BR-1、AR-2、EV-8 四種）、`route_error`（六個代碼＋resolver 的七種異常）、設定錯誤拋出（R-34-PLN6-2、R-35-PLN6-2、TL-5、CL-PLN-18、CQ-8）；沒有任何一條路徑把 Planner 輸出當成路線或數值（S15） |
| 不預設滿油、規則 4 不預設 PASS、ETA 未知不補值 | `test_ac2_form_blocked_…`（缺出發油量）；AC(1)（`R4_NO_SOURCE` UNKNOWN）；`test_as3_s2b_…`（ETA 未知時 S2b，不寫時間）；`test_r35_pln6_4_…`（缺油箱或油耗 → UNKNOWN，沒有 FEASIBLE） |
| 騎士的休息不被默默省略 | AC(1)（回程的休息進入 `breaks` 與每一次 ETA）；`BreakBlocked` 案例；評估失敗不產生計畫 |
| 評估失敗不宣稱最晚可行出發時間 | `evaluation_failed` 的結果沒有 `recommended_plan_id`、`explanation`，文字沒有「最晚的可行出發時間」 |

**H-2（判定 3.2 第 3、4 項：外送內容的組成、結果中不含座標）**

| 項目 | 證據 |
| --- | --- |
| 送給 transport 的每一份內容通過 LM-6 | autouse fixture：每一份文字都通過 `outgoing_problem` 與 `serialized_problem`，而且不含合成幾何、加油站、途經點座標的寫法；LM-6 擋下時什麼都不送（`privacy_block` 的三個測試，transport 的送出次數證明） |
| 結果中不含座標、折線、軌跡、路徑 | `outcome_result` 對每一個結果：沒有 LM-6 的禁止鍵；每個字串都沒有座標對、`.gpx`、路徑開頭；不含合成座標的寫法；V-9 在每一個結果上執行 |
| 目標 GPX 只以雜湊記錄 | `test_a_target_gpx_round_trip_plan_without_a_trip_description`：`target_gpx_ref` 是 SHA-256；沒有路徑或檔名 |
| 例外、repr 不外流 | resolver、UNDERSTAND、EXPLAIN 拋出含座標與路徑的 `SECRET` 時，結果與 `repr` 都不含它；`test_cl_pln_14_reprs_show_no_input`；`test_errors_of_the_entry_points_have_no_chain_and_echo_nothing` |
| `git ls-files` 不含私有路徑 | `git ls-files -- 'data/*' '.env' \| wc -l` 是 `0`（只取計數）；本 Ticket 沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` |

**H-3（判定 3.3 第 4 項：顯示的固定文字、模擬證據的標示）**

| 項目 | 證據 |
| --- | --- |
| 顯示的文字都是固定文字 | 模板（TX-EXPL）、路線錯誤（5.5）、TX-INF、TX-ALT、TX-PLANNER-UNAVAILABLE、TX-REFUEL-UNSUPPORTED、U-11、U-12 都與測試中逐字寫出的原文相同；本 Ticket 沒有新增使用者可見的文字（`EV-PROFILE` 的 `source` 取 SPEC-001 §6 建議表，C-9） |
| 模擬證據原樣標示 | `test_r35_pln6_4_…`：注入的 `EV-ROAD` 是 `simulated`，結果中 `simulated = true`、`source_type = simulated`；程式產生的三種證據都是 `simulated = false`，型別依 §6 |
| 用語 | E-7 |
| 未執行的檢查如實標示 | 第 12 節 NOT VERIFIED／NOT RUN；沒有任何真實 API 呼叫 |

## 9. Mutation checks（暫時性；self-verification，不是 audit）

- **工具**：`scratchpad/pln6/mutate.py`（不在 tracked evidence 內）。每個 mutant 是對 `assemble.py`（A）或 `run.py`（R）的一處字串替換；套用後執行 `pytest -q -x -p no:cacheprovider tests/test_integration_pln.py`，再寫回原始位元組。
- **還原的證據**：每一輪結束後 SHA-256 是 `assemble.py` `2130af70075e1243c236cd8659c35a3a0ffd86101a96a228c66e84ce1eca15ea`、`run.py` `a1c6d78630bb7bb5af5786ec38b1d10ff0f992031549b5cfcbdf45d9da62c590`，等於 commit `1f938f2` 中的檔案；`git status` 只剩原本的未追蹤檔與本 worklog。
- **第一輪**（56 個，在補測試之前規劃）：52 個 KILLED，4 個存活：M16 是測試缺口（旗標的邊界 2.0），補上 `test_as2_the_leg_difference_flag_is_decided_on_the_stored_value` 後重跑存活的 4 個：M16 KILLED。另外，在規劃 mutation 時先找到並補上的缺口：S2b（M02、M05 的對象）、FEASIBLE 的模板（M04）、`engine_time_s`（M18）、`snapshot_at`（M20）、外來的 `RS-` 代號（M33）、EXPLAIN 步驟拋出例外或畸形輸出（M45、M46）、V-9 拒絕 Planner 文字（M56）。
- **最終**（最終程式與測試）：**56 個中 53 個 KILLED，3 個是等價 mutant**。

| ID | 檔 | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- | --- |
| M01 | A | S3r 不檢查 `is_road_name_usable` | KILLED `test_r32_pln6_5_an_unusable_road_name_…` |
| M02 | A | 道路名稱不去重 | KILLED `test_as3_s2b_…` |
| M03 | A | S4 不檢查 `is_mask_eligible` | KILLED `test_r32_pln6_2_r32_pln6_5_stations_…` |
| M04 | A | S5 在 FEASIBLE 時也加 | KILLED `test_r35_pln6_4_…` |
| M05 | A | S2a 的條件 `and` → `or` | **等價**：`evaluate._end_times` 只會給兩個終點時間都有或都沒有 |
| M06 | A | 模板的餘裕 ＋60 秒 | KILLED `test_ac1_…` |
| M07 | A | 模板 FAIL 不停止 | KILLED `test_ac2_d13_the_gate_given_a_failing_template_…` |
| M08 | A | Planner 文字一律附加 | KILLED `test_ac1_…` |
| M09 | A | 模板與 Planner 文字之間加換行 | KILLED `test_ac2_d13_a_failing_final_check_…` |
| M10 | A | 忽略 `final_output` 的 FAIL | KILLED `test_ac2_d13_a_failing_final_check_…` |
| M11 | A | 不呼叫 EXPLAIN | KILLED `test_ac1_…` |
| M12 | A | 遮蔽名稱不以 `is_mask_eligible` 過濾 | **等價**：`check_traceability` 自己只使用合格的名稱（CL-VAL-11；CL-PLN-3「放不放都一樣」） |
| M13 | A | 不放出發錨點的名稱 | KILLED `test_r32_pln6_1_…` |
| M14 | A | 不放別名 | KILLED `test_r32_pln6_1_…` |
| M15 | A | 去回里程差不以 DF-4 存 | KILLED `test_ac3_s20_…` |
| M16 | A | 旗標 `> 2` → `>= 2` | KILLED `test_as2_the_leg_difference_flag_…[2.0-False]`（第一輪存活，補測試後） |
| M17 | A | target GPX 取整數改為捨去 | KILLED `test_a_target_gpx_round_trip_plan_…` |
| M18 | A | `engine_time_s` 只取第一個 leg | KILLED `test_ac3_s20_…` |
| M19 | A | 道路名稱先回程後去程 | KILLED `test_r32_pln6_5_digit_only_road_names_…` |
| M20 | A | `EV-ROUTE.snapshot_at` 改為 `now` | KILLED `test_ac3_s20_…` |
| M21 | A | 不放注入的證據 | KILLED `test_ac1_…`（V-5 → `PlanResultInvalid`） |
| M22 | R | 不可行報告用第 0 輪的候選 | KILLED `test_ac2_two_replans_…` |
| M23 | A | TX-ALT 給全部四條規則 | KILLED `test_ac2_two_replans_…` |
| M24 | A | 代表性失敗候選不用 `representative_failure` | KILLED `test_ac2_two_replans_…` |
| M25 | A | `unresolved` 以「,」相接 | KILLED `test_route_error_records_for_every_code` |
| M26 | A | `target_gpx_not_round_trip` 固定用第一則 | KILLED `test_ac2_s14_…[turnaround_unconfirmed]` |
| M27 | R | 不擋下表單錯誤 | KILLED `test_ac2_s26_…` |
| M28 | R | 不在 UNDERSTAND 前檢查詞彙表 | KILLED `test_ac1_…`（spy）／`test_r34_pln6_2_…` |
| M29 | R | 不檢查 CL-PLN-16 | KILLED `test_r35_pln6_2_…` |
| M30 | R | 不檢查 TL-5／S8 | KILLED `test_tl5_…` |
| M31 | R | resolver 的例外不攔下 | KILLED `test_ac2_a_resolver_…[raises]` |
| M32 | R | 不核對行程型態 | KILLED `test_ac2_a_resolver_…[other trip type]` |
| M33 | R | 不核對 `RS-` 與 `snapshot_id` | KILLED `test_ac2_a_resolver_…[foreign route id]` |
| M34 | R | EV-4 失敗報成路線目錄的準備 | KILLED `test_ac2_r35_pln6_1_an_ev4_failure_…` |
| M35 | R | EV-4 失敗之後繼續 | KILLED `test_ac2_r35_pln6_1_an_ev4_failure_…` |
| M36 | R | AR-2 的 ETA 晚一分鐘出發 | KILLED `test_ac1_…` |
| M37 | R | AR-2 失敗的時間寫成 `latest_arrival` | KILLED `test_ac2_r35_pln6_1_an_ar2_eta_failure_…` |
| M38 | R | 關卡失敗仍回報 `plan` | KILLED `test_ac3_d13_d14_…` |
| M39 | R | 評估失敗不走 `evaluation_failed` | KILLED `test_ac2_r29_pln6_1_…[1]` |
| M40 | R | `continue_plan` 不核對詞彙表與 Profile | KILLED `test_continue_plan_needs_…` |
| M41 | R | `adopted_conditions` 用第 0 輪的安排 | KILLED `test_ac2_infeasible_then_one_legal_replan_…` |
| M42 | R | `PlanOutcome.result` 不拷貝 | KILLED `test_outcomes_are_read_only_…` |
| M43 | A | RT-1 的分隔改為「 - 」 | KILLED `test_as6_…` |
| M44 | R | 沒有行程描述時送 None | KILLED `test_ac2_s14_…[target_gpx_invalid]` |
| M45 | A | EXPLAIN 的例外不攔下 | KILLED `test_as4_…[raises]` |
| M46 | A | 不檢查 Planner 文字的長度 | KILLED `test_as4_…[empty text]` |
| M47 | R | UNDERSTAND 的 `StepFailure` 不轉成 `PlannerUnavailable` | KILLED `test_ac2_planner_unavailable_…` |
| M48 | R | 拿掉 `start_plan` 的表單型別檢查 | **等價**：`check_form` 以同樣的固定訊息 TypeError 拒絕，鏈同樣清除 |
| M49 | R | 不清除 `__context__` | KILLED `test_errors_of_the_entry_points_…` |
| M50 | A | `not_in_gazetteer` 不填入名稱 | KILLED `test_ac2_route_error_not_in_gazetteer_from_un5` |
| M51 | R | 回傳 PLN-2 的 `Clarification`（沒有表單） | KILLED `test_ac1_…` |
| M52 | A | 不寫 S4 | KILLED `test_ac2_infeasible_then_one_legal_replan_…` |
| M53 | A | EXPLAIN 的 `refuel_names` 是空的 | KILLED `test_r32_pln6_2_…` |
| M54 | A | EXPLAIN 的 `road_names` 不依 CL-PLN-4 | KILLED `test_r32_pln6_2_…` |
| M55 | R | 不做 UNDERSTAND 前的三項檢查 | KILLED `test_r34_pln6_2_…` |
| M56 | A | 不以 `validate_plan_response` 檢查 | KILLED `test_as7_…` |

## 10. E-1：full pytest

- **Subject**：`1f938f2`（實作 commit）；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與本 worklog 之外乾淨。指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 只是不寫 `.pytest_cache`）。
- 實作前的基準：在 mutation 前的版本（110 個 PLN-6 測試）上第一次 full pytest 是 `10098 passed`；之後補了 12 個測試。
- 結果：**`10110 passed`**（其中 `tests/test_integration_pln.py` 收集 122 個）。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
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
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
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
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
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
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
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
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 69%]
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
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 79%]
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
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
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
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..............................                                           [100%]
10110 passed in 345.28s (0:05:45)
```

**E-5**：

- `git diff --stat ac091a6..1f938f2`：

  ```text
   .../records/run/run-20261120-oc1-run4.md           |    1 +
   src/moto_copilot/planner/assemble.py               |  688 ++++++++
   src/moto_copilot/planner/run.py                    |  577 +++++++
   tests/test_integration_pln.py                      | 1771 ++++++++++++++++++++
   4 files changed, 3037 insertions(+)
  ```

  run record 那一行是 Orchestrator 的 record-only commit `2114d88`，不是本 Ticket 的變更。
- `git diff --name-only ac091a6..1f938f2 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 的輸出是空的（FM-6）。
- 「不得修改」的其他路徑（`planner/__init__.py`、`planner/llm`、`plan`、`validator`、`sources`、`routes`、`routing`、`experiments`、`app`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`prototype`、`pyproject.toml`、`tests/conftest.py`）在同一範圍的 `git diff --name-only` 是 0 行；既有測試檔沒有變更。
- `git ls-files -- 'data/*' '.env' | wc -l` 是 `0`。staged 清單沒有 `.env`、GPX 或 `data/` 的路徑。

## 11. Concerns（都不阻擋）

| ID | 內容 | Owner |
| --- | --- | --- |
| C-1 | **#37 C-9（只有目標 GPX）**：沒有行程描述時仍依 RN-2 呼叫 UNDERSTAND，`free_text` 送空字串；行程型態與 `rest_policy` 照 UN-3、UN-8 取自 Planner（任何引文都會因 UN-2 而不合格）。另一種做法（不呼叫 UNDERSTAND、自行決定 `rest_policy`）需要補上語義，所以沒有採用 | **DA**（確認讀法）；G-APP 知悉 |
| C-2 | **Resolver 的異常**（D-7）：例外、非預期物件、六個代碼以外的代碼、未知的 case、或不是這個請求的路線，一律是 route_error `routing_unavailable`。DD-PLN-5 寫「route_error 等」，沒有指定哪一個代碼 | **DA**；W-PLN-RREQ 的 Executor 知悉 |
| C-3 | **UN-5 的空 `unresolved`**（#34 C-6）：目的地缺而沒有詞彙表以外的名稱時，AS-8 的模板照字面得到「行程描述中的「」不在目前支援的公路與地標清單內…」。照 AS-8 實作，沒有另寫文字；resolver 回傳 `not_in_gazetteer` 時同樣 | **DA**（文字是否要另一則）；G-APP |
| C-4 | **模板 FAIL 時不呼叫 EXPLAIN**（D-15）：AS-4 的 (2) 沒有寫條件；模板 FAIL 時沒有要顯示的文字，(3) 也沒有對象，所以停在 (1)，`rule5_log` 只有一筆。兩種讀法的 `result_kind` 與顯示內容相同，差別只在 `rule5_log` 的筆數與一次 LLM 呼叫 | DA 知悉 |
| C-5 | **第 0 輪安排之前的評估失敗**（EV-4、BR-1、AR-2 的 ETA）：`adopted_conditions.breaks`／`refuel_stops` 是空的（沒有形成任何一輪的安排）。S12 只寫「最後一輪的安排」 | DA 知悉；G-APP（不要把空清單顯示成騎士的休息被取消） |
| C-6 | **AR-2 的 ETA 每次都算**（D-8）：`arrange_round0` 的介面一律需要無休息的 ETA，所以 `rest_policy = none` 或有騎士的休息時也算；它失敗時結果是 `evaluation_failed`（TX-STEP-ETA），即使預設休息不會套用。CL-PLN-15「第一個失敗的步驟優先」 | DA 知悉 |
| C-7 | **`Clarification.pending` 是 `run.PendingRun`**（D-6）：它包著 PLN-2 的 `PendingPlan` 與表單、詞彙表、Profile；`planner.types.Clarification` 的說明寫 `pending` 是給 `apply_answers` 的 `PendingPlan`。RN-1 沒有寫 `continue_plan` 怎麼取得表單；沒有修改 `types.py` | **DA**（RN-1 的讀法）；G-APP 只把 `pending` 原樣交回 `continue_plan` |
| C-8 | `continue_plan` 要求與 `start_plan` 相同的詞彙表與 Profile（否則 ValueError），並重新做 D-3 的檢查；`ctx` 其他欄位（resolver、工具輸入、`now`、`request_id`）以續接時的值為準 | G-APP 知悉 |
| C-9 | `EV-PROFILE` 的 `source` 是「Rider Profile」：AS-6 沒有寫，取自 SPEC-001 §6 建議表的「來源」欄（`EV-ETA` 的「個人配速表與路線目錄」與同一欄一致） | DA 知悉 |
| C-10 | 遮蔽名稱只用詞彙表地點的 `name` 與 `aliases`，不含道路入口的名稱（D-14）；方向是遮蔽較少（較保守） | DA、G-KB 知悉 |
| C-11 | `target_gpx` 的 `distance_m`「取整數」以 half up（與 DF 一致） | DA 知悉 |
| C-12 | route_error 的 `evidence` 是空清單（4.13 允許；沒有路線、沒有 ETA） | DA 知悉 |
| C-13 | S4 的加油站名稱不去重（AS-3 只對 S3r 寫了去重）；兩個計畫加油站同名時會列兩次 | DA 知悉 |
| C-14 | **Planner 文字與 V-9**：規則 5 只檢查數值與道路寫法，所以以路徑開頭、含 `.gpx` 或座標對的 Planner 文字可能 `attached`；V-9 隨後拒絕整個結果，`start_plan`／`continue_plan` 拋出 `PlanResultInvalid`（fail closed，沒有部分結果，`test_as7_…` 證明），模板本身沒有問題的計畫因此也不顯示。契約沒有在附加前以 V-9 的判斷式檢查 Planner 文字的規則，本 Ticket 不自行增加 | **DA**（是否在 AS-4 的 (2) 加上這項檢查） |
| C-15 | 合成資料中路線只有約 6.1 km；「只有數字的道路名稱」除了 R-32-PLN6-5 列出的 `330`、`1`、`00`、`84.0`，另以這個計畫實際的餘裕 `2`、里程 `6.1`、時間片段 `16`、`57` 測試。其他數值組合沒有測 | SIA 知悉 |
| C-16 | OBS-ALT-1（不是 `Exception` 的 `BaseException`）：本 Ticket 捕捉注入工具的例外時也只捕捉 `Exception`；`KeyboardInterrupt` 等照原樣離開 | SIA、DA 知悉（擴大屬 DA） |

## 12. NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-38-PRIVATE | 真實 GPX、住家位置、私有騎乘資料、保留行程上的行為與隱私效果 | **acceptor**（RB-7）。NOT VERIFIED；沒有讀取、列出或搜尋 `data/` |
| NR-38-LIVE | 真實 LLM 的三個步驟、拒答率、提示效果、費用；AB-1、AB-9 的實際執行 | **acceptor**（W-PLN-LIVE；RB-3、RB-4）。**BLOCKED／NOT RUN**；沒有任何真實 API 呼叫 |
| NR-38-SRC | 真實的路線引擎、加油站、營業時段、暮光終、路況；規則 3 的實際判定 | **acceptor**（W-VAL-R3）；DA（G-SRC、W-PLN-RREQ）。NOT RUN；只以合成輸入與 stub 驗證接線 |
| NR-38-EXP | E1 Lite、E2 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 |
| NV-38-APP | G-APP 的顯示、`Outcome` 在介面上的處理 | G-APP 的 Executor。NOT VERIFIED |
| NV-38-ISSUE | GitHub Issue #38 的遠端現況 | Orchestrator；沒有連網，以 pack 原文的 SHA-256 比對 |
| NV-38-BIND | Executor 的全程 binding | Orchestrator（第 2 節只是自我觀測） |
| NV-38-ALL | 「所有輸入」的全稱性質 | 不宣稱；只限第 6、9 節實際測過的案例 |
| NV-38-MUT | 第 9 節的 mutation 沒有由 reviewer 重做 | —（self-verification evidence，不是 gate） |

## 13. Audit status、交付與 remaining work

- **Audit status**：Formal，每票 independent audit 是 required（Bindings 第 5 節）；尚未進行，由 Orchestrator 派工。第 6～9 節是 Executor 的 self-verification，不是 audit。

- 本 Ticket 的實作與測試已完成（`1f938f2`），等待 Orchestrator 派工 independent audit（R1）；之後是 SPEC-PLN 的 Spec Integration Audit 與 DA 的 phase acceptance。
- 第 11 節標示 DA 的 concerns（C-1、C-2、C-3、C-7、C-14）需要 DA 確認讀法或決定；都不阻擋本 Ticket 的 audit。
- 沒有 push、沒有開 PR、沒有呼叫 GitHub。

## 14. Targeted correction：R1-38-01、R1-38-02 與 DA 的 R-38-1～R-38-4（cycle 1，R1 之後）

本節是同一 Executor（agentId `ac7d03189e61f4a52`）續派的 targeted correction，只追加，上文各節不改；與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| 派工 | Orchestrator 的續派訊息（run record 事件 98～101 之後），HEAD `c7abf11`（`71a9918..c7abf11` 只有 record-only commits：run record、R1 record、DA record） |
| R1 | `docs/governance/records/audit/issue-38-c1-r1.md`（Codex，subject `71a9918`，BASE `2114d88`），讀了全文。**Verdict：BLOCKING**：R1-38-01（High）、R1-38-02（Medium）；第 6 節 C-1～C-16 的判定；C-7 → QDA-38-01 |
| DA | `docs/governance/records/decisions/decision-20261121-issue38-qda.md` 全文（R-38-1～R-38-4、R-38-APP-1、TI-PLN-UX-1）與 `derivation-spec-pln.md` §13 的 **CL-PLN-23** |
| 範圍 | 只改 `src/moto_copilot/planner/assemble.py`、`run.py`、`tests/test_integration_pln.py` 與本 worklog。`planner/__init__.py`、`types.py`、`planner/llm/*`、PLN-1～PLN-5 的模組、其他 package、#38 之前的測試、FM-6 都沒有修改 |
| Correction commit | **`29464ea`**（本機，沒有 push）；本節在另一個 record-only commit |

### 14.1 每一項要求的對應

| 要求 | 程式 | 測試（全部 PASS） |
| --- | --- | --- |
| **R1-38-01**：公開錯誤出口一律固定訊息，含外來與 builtin 的錯誤與參數綁定錯誤；保留類別與 `PlanResultInvalid` 的 V-ID；`str`、`repr(args)`、`__cause__`、`__context__` 都不回顯 | `assemble.py` 的錯誤邊界（模組說明的「The error boundary」一節）：`_fixed` 標記自己的錯誤；`_no_chain` 讓自己的錯誤以同一物件、無鏈離開，**其他任何 `Exception` 換成同一 builtin 類別（TypeError、ValueError、AttributeError、LookupError、ArithmeticError，否則 RuntimeError）的新錯誤，訊息只寫函式名**；`_call_fixed` 呼叫其他模組時把它的錯誤換成同一類別、寫明步驟的固定訊息（`check_vocabulary_for_profile` → CL-PLN-13 (3)；`check_tool_evidence` → TL-5／S8；`check_ref_id` → `PlanContext.request_id`；`apply_answers` → CQ-8；`plan_rounds` → CL-PLN-18；`datetime.fromisoformat` → 工具時間不是 ISO 8601；`acquired_at` → 快照的取得時間）。兩個模組所有顯式的 `raise` 都改為 `raise _fixed(...)`；`PlanResultInvalid` 本身帶標記，只保留符合 `V-n` 樣式的 ID。`run.py` 匯入同一份邊界，不另寫一份 | `test_r1_38_01_a_malformed_tool_built_at_through_start_plan_is_a_fixed_error`（R1 3.1 的重現，經真的 `start_plan`）；`test_r1_38_01_an_unknown_keyword_is_a_fixed_type_error[start_plan/continue_plan/route_error/plan_result/rule5_gate]`；`test_r1_38_01_errors_of_other_modules_keep_their_kind_and_get_a_fixed_message`（四個外部步驟拋出含 sentinel 的 ValueError）；`test_r1_38_01_a_foreign_lookup_error_keeps_a_builtin_kind`（KeyError → LookupError）；`test_r1_38_01_plan_result_invalid_keeps_its_v_ids_through_the_entry_point`。每一個都在呼叫端正在處理含 sentinel 的例外時呼叫，檢查 `str`、`repr(args)`、`__cause__`、`__context__` |
| **R1-38-02**：新公開類別的 constructor（含 dataclass 產生的）與拒絕修改的 setter 在同一邊界內 | `_guarded(cls)` 對類別的每一個公開或 dunder 函式（含 `dataclasses` 產生的 `__init__`、`__setattr__`、`__eq__`、`__hash__`）套上 `_no_chain`：`run` 的 `FormBlocked`、`PlannerUnavailable`、`PlanOutcome`、`PendingRun`、`Clarification`、`PlanContext`；`assemble` 的 `Template`、`Rule5Gate`。依 OBS-ALT-1～3 **沒有**擴大到非 `Exception` 的 `BaseException`、物件層級的操作或 traceback 的 locals | `test_r1_38_02_constructors_and_setters_are_behind_the_boundary`（19 個出口：`PlanContext()`、未知 keyword、不合格的 `request_id`、凍結欄位與未知名稱的賦值；四種 Outcome 的 constructor 與 setter；`PendingRun`、`Clarification`、`Template`、`Rule5Gate`；呼叫端有待處理的例外時 `__cause__`、`__context__` 都是 None，訊息不含 sentinel） |
| **R-38-1**：`run.Clarification` | `run.py` 定義自己的 `Clarification`：唯讀、`request` 每次讀取給新複本（建立時以 `validate_plan_response` 檢查）、`pending` 只接受 `PendingRun`、`repr` 只有題數；在 `_guarded` 的邊界內。`start_plan` 回傳它；`Outcome`、`OUTCOME_TYPES`、`__all__` 改用它；PLN-2 的 `planner.types.Clarification` 只在 `run` 內部辨認 `interpret` 的結果（名稱 `_UnderstandClarification`），不再出現在回傳值中。模組說明寫明 CL-PLN-23 的使用邊界 | 下面 (i)～(vi) |
| **R-38-2**：`continue_plan` 拒絕不是 `PendingRun` 的值 | `type(pending) is not PendingRun` → 固定訊息 TypeError（經邊界，無回顯、無鏈） | (iii) |
| **R-38-3** (i) 型別是 `run.Clarification`、`pending` 是 `PendingRun` | — | `test_r38_3_i_ii_the_clarification_of_a_run_is_run_clarification_with_a_pending_run` |
| (ii) 交回 `continue_plan` 得到預期結果 | — | 同上（`plan`）；以及原有的 AC(1) 等全部整合測試 |
| (iii) PLN-2 的 `PendingPlan`（由 `interpret` 直接取得）、`planner.types.Clarification`、`run.Clarification` 本身、None、字串、dict → TypeError，訊息固定，`__cause__`／`__context__` 都是 None | — | `test_r38_3_iii_continue_plan_refuses_anything_that_is_not_a_pending_run` |
| (iv) `apply_answers` 拒絕 `PendingRun` | PLN-2 既有的 `type(pending) is not PendingPlan` 檢查；**沒有修改 PLN-2** | `test_r38_3_iv_apply_answers_refuses_a_pending_run` |
| (v) `repr` 不含問題文字與行程描述的 sentinel | — | `test_r38_3_v_the_repr_of_run_clarification_shows_no_question_or_trip_text`；`test_cl_pln_14_reprs_show_no_input` |
| (vi) `run.__all__` 含 `Clarification`、`PendingRun` 與其他 Outcome 型別 | — | `test_r34_pln6_1_run_is_the_entry_point_with_every_outcome_type` |
| 既有測試中以型別判斷 `Clarification` 的地方 | — | 測試檔從 `moto_copilot.planner.run` 匯入 `Clarification`，所以 `type(first) is Clarification` 的四處（AC(1)、`test_cq8_…`、`test_r38_3_…`）現在都指 `run.Clarification`；唯一改寫的斷言是 `test_r34_pln6_1_…`：原本的 `RUN.Clarification is planner_types.Clarification` 改為 `is not`（CL-PLN-23），並加上 (vi) 的檢查 |
| **R-38-4**：worklog | 本節 14.3 | — |

### 14.2 Decisions（HOW，都在契約內）

| # | 決定 | 依據 |
| --- | --- | --- |
| D-21 | 錯誤邊界只放一份，在 `assemble.py`；`run.py` 匯入它（`run` 本來就依賴 `assemble`，不新增模組，範圍只限這兩個檔）。做法與 `planner.llm` 的邊界相同，但不匯入 `planner.llm`（DD-PLN-2），所以是一份獨立的實作 | R1-38-01、R1-38-02、DD-PLN-2 |
| D-22 | 外來錯誤的替換保留 builtin 的類別：`FrozenInstanceError` 是 AttributeError、`KeyError` 是 LookupError；凍結的 slots dataclass 對未知欄位名稱的賦值，CPython 給 TypeError，替換後仍是 TypeError | R1-38-01「保留 configuration／program error 分類」 |
| D-23 | 其他模組已有固定訊息的設定與程式錯誤（PLN-2 的 `check_vocabulary_for_profile`、`apply_answers`，PLN-4 的 `plan_rounds` 等）也經 `_call_fixed` 換成本模組的固定訊息，訊息寫出步驟與條款（例如 CL-PLN-18），而不是原訊息；這樣不必判斷外來訊息是否含值 | DD-CON-2 |
| D-24 | `PlanResultInvalid` 只保留符合 `V-[0-9]{1,2}` 的 ID（`validate_plan_response` 的 ID 都是這種），使它的訊息不可能夾帶別的文字 | AS-7、R1-38-01 |

### 14.3 Concerns 的處置（R-38-4；與第 11 節不同的地方以本節為準）

| 項目 | 處置 | Owner |
| --- | --- | --- |
| C-1 | **DA 已確認在契約內**（`decision-20261121-issue38-qda.md` 第 2.2 節；R1 第 6 節同判）。沒有新增要求 | G-APP 知悉 |
| C-2 | **DA 已確認在契約內**（同上）。正式 resolver 的錯誤映射屬 W-PLN-RREQ | W-PLN-RREQ |
| C-3 | **DA 已確認在契約內**（同上）；文字是否另訂記為 tracked item **TI-PLN-UX-1** | **DA**（G-APP、G-DOC 時提出；不是本票缺陷） |
| C-7 | **QDA-38-01 已裁決**（同 record 第 2.1 節，CL-PLN-23）：`planner.run.Clarification` 帶不透明的 `PendingRun`；PLN-2 的 `planner.types.Clarification` 不出現在 run 的結果中。已依 R-38-1～R-38-3 實作（14.1） | G-APP：R-38-APP-1 |
| C-14 | **DA 已確認在契約內**（同 record 第 2.2 節）：維持 `PlanResultInvalid`，不在附加 Planner 文字之前另外過濾 V-9 | G-APP（把 `PlanResultInvalid` 當成程式錯誤） |
| C-4～C-6、C-8～C-13、C-15、C-16 | R1 第 6 節判定在契約內；維持第 11 節的 owner | 同第 11 節 |
| **TI-PLN-UX-1**（新 tracked） | `not_in_gazetteer` 而 `unresolved` 為空時的顯示文字是否另訂（5.5 的文字已由 acceptor 確認，改動需要提案） | **DA**（G-APP、G-DOC） |
| **R-38-APP-1**（交給 G-APP） | 只以 `isinstance(outcome, run.Clarification)` 辨認追問；`pending` 存在同一行程的 session state、原樣交回 `continue_plan`；不序列化、不讀內容 | G-APP |

### 14.4 新的 concerns

| ID | 內容 | Owner |
| --- | --- | --- |
| C-17 | 外來錯誤被換成只有函式名的固定訊息，原因不再看得到（例如某個工具的 `built_at` 格式不對時，訊息只說工具時間不是 ISO 8601）。這是 R1-38-01 要求的方向；除錯需要詳情時只能在本機重現 | G-APP、SIA 知悉 |
| C-18 | 邊界依 OBS-ALT-1～3 不涵蓋：非 `Exception` 的 `BaseException`（例如 `KeyboardInterrupt`）、物件層級的操作（例如讀取不存在的屬性 `outcome.x`，Python 的 AttributeError 會寫出屬性名稱）、以 `capture_locals=True` 格式化的 traceback | SIA reviewer 知悉；擴大屬 DA；G-APP 不開啟 locals 的擷取 |
| C-19 | `PlanContext` 的凍結欄位賦值是 AttributeError、未知名稱的賦值是 TypeError（CPython 對凍結 slots dataclass 的行為，邊界保留類別）；兩者都是固定訊息、無鏈 | SIA 知悉 |

### 14.5 Mutation checks（暫時性；self-verification，不是 audit）

- **工具**：`scratchpad/pln6/mutate2.py`（沿用第 9 節的 `mutate.py` 的執行與還原；不在 tracked evidence 內）。每個 mutant 套用後執行 `pytest -q -x -p no:cacheprovider tests/test_integration_pln.py`，再寫回原始位元組。
- **還原的證據**：結束後 `assemble.py` 的 SHA-256 是 `a165c621f7d84b81687fb92fe7c87e037101ddbf9fe478f9ca72e8c017a7fe4a`、`run.py` 是 `ffbce7019e9d50875d82340e6ea03cd41235fdfc73648d6aa9f3a8d1aa4379f7`，等於 commit `29464ea` 中的檔案。
- **第一輪**（18 個）：17 個 KILLED；B14 存活，原因是 (i) 的測試把「每次讀取給新複本」寫成沒有 `assert` 的運算式（測試缺口）。改為實際修改取得的複本再讀一次，重跑 B14：KILLED。
- **最終：18 個中 18 個 KILLED。**
- **第 9 節的 56 個 mutation 在修正後的程式上重跑**：49 個 KILLED，M05、M12 仍是等價 mutant；M20、M28、M30、M48、M49 的原字串因修正而不存在（NOT-APPLICABLE）。M49 由 B02 取代；另以修正後的寫法重做 M20b（`EV-ROUTE.snapshot_at` 改為 `now`）、M28b（拿掉詞彙表檢查）、M30b（拿掉 TL-5 檢查）：都 KILLED（`test_ac3_s20_…`、`test_ac1_…`、`test_tl5_…`）；M48b（拿掉 `start_plan` 的表單型別檢查）仍是等價 mutant（`check_form` 以同類別、固定訊息拒絕，邊界清除鏈）。合計：原 56 個的修正後版本 53 個 KILLED、3 個等價

| ID | 檔 | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- | --- |
| B01 | A | 外來錯誤不替換，原樣再拋出 | KILLED `test_r1_38_01_an_unknown_keyword_is_a_fixed_type_error[start_plan]` |
| B02 | A | 不清除 `__context__` | KILLED `test_errors_of_the_entry_points_have_no_chain_and_echo_nothing` |
| B03 | A | `_guarded` 不包 dunder（constructor、setter） | KILLED `test_r1_38_02_…` |
| B04 | R | `PlanContext` 不在邊界內 | KILLED `test_r1_38_02_…` |
| B05 | R | `run.Clarification` 不在邊界內 | KILLED `test_r1_38_02_…` |
| B06 | A | `_call_fixed` 不攔下其他模組的錯誤 | KILLED `test_r36_pln6_1_…`（CL-PLN-18 的固定訊息） |
| B07 | A | 替換一律是 RuntimeError（不保留類別） | KILLED `test_cq8_a_missing_answer_is_an_error_not_an_outcome` |
| B08 | A | 自己的錯誤也被替換（`_is_fixed` 恆為 False） | KILLED `test_as7_…`（V-ID 遺失） |
| B09 | A | `PlanResultInvalid` 沒有標記 | KILLED `test_as7_…` |
| B10 | A | `fromisoformat` 不經 `_call_fixed` | KILLED `test_r1_38_01_a_malformed_tool_built_at_…`（訊息不再寫出步驟） |
| B11 | R | `continue_plan` 也接受 PLN-2 的 `PendingPlan` | KILLED `test_r38_3_iii_…` |
| B12 | R | `start_plan` 回傳 PLN-2 的 `Clarification` | KILLED `test_ac1_…` |
| B13 | R | `run.Clarification` 的 `repr` 顯示 request | KILLED `test_cl_pln_14_reprs_show_no_input` |
| B14 | R | `request` 不拷貝 | KILLED `test_r38_3_i_ii_…`（補斷言後） |
| B15 | R | `run.Clarification` 接受任何 `pending` | KILLED `test_r1_38_02_…` |
| B16 | R | `FormBlocked` 不在邊界內 | KILLED `test_r1_38_02_…` |
| B17 | A | `Template` 不在邊界內 | KILLED `test_r1_38_02_…` |
| B18 | A | `__cause__` 留下一個例外 | KILLED `test_r34_pln6_2_…` |

### 14.6 E-1：full pytest（subject `29464ea`）

- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨。
- 結果：**`10124 passed`**（`tests/test_integration_pln.py` 收集 136 個；比第 10 節多 14 個）。沒有新增 xfail 或 skip。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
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
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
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
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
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
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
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
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 59%]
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
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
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
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 91%]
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
........................................................................ [ 98%]
........................................................................ [ 99%]
............................................                             [100%]
10124 passed in 387.27s (0:06:27)
```

**E-5**（`c7abf11..29464ea`）：

```text
 src/moto_copilot/planner/assemble.py | 204 +++++++++++++++++++++++++----------
 src/moto_copilot/planner/run.py      | 144 ++++++++++++++++---------
 tests/test_integration_pln.py        | 184 ++++++++++++++++++++++++++++++-
 3 files changed, 426 insertions(+), 106 deletions(-)
```

`git diff --name-only c7abf11..29464ea -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 是空的（FM-6）。`git ls-files -- 'data/*' '.env' | wc -l` 是 `0`；staged 清單沒有 `.env`、GPX 或 `data/` 的路徑。

**Binding（自我觀測）**：撰寫本節時，agentId `ac7d03189e61f4a52` 的 jsonl 中 `"model"` 是 `claude-opus-5-5` 的 454 筆、`"effort"` 是 `high` 的 452 筆，集合都只有 1 個元素；全程核對由派工者進行。

### 14.7 NOT VERIFIED／NOT RUN

第 12 節不變。另：NV-38-C1-R2：本 correction 的審查（R2）尚未進行，由 Orchestrator 派工；第 14.5 節的 mutation 沒有由 reviewer 重做。本 correction **沒有任何真實 API 呼叫**，沒有網路、沒有建立 `anthropic.Anthropic` 或 `SpendAuthorization`，沒有讀取、列出或搜尋 `data/`、`.env` 或任何 GPX。

### 14.8 交付

- Correction commit `29464ea`；本節在之後的 record-only commit。沒有 push、沒有呼叫 GitHub。
- 下一步：Orchestrator 派 R2 closure review（R1-38-01、R1-38-02 與 R-38-1～R-38-4）。

## 15. Targeted correction 2：R2-38-01 與 DA 的 R-38-5～R-38-7（cycle 1，R2 之後、Alternate Review 之前）

本節是同一 Executor（agentId `ac7d03189e61f4a52`）續派的第二次 targeted correction，只追加，上文各節不改；與上文不同的地方以本節為準。這是唯一一次 Alternate Review 之前的最後一次修正（沒有 R3）。

| 項目 | 內容 |
| --- | --- |
| 派工 | Orchestrator 的續派訊息，HEAD `c1993ce`（`ae780cd..c1993ce` 只有 record-only commits：run record 事件 102～106、R2 record、DA commit `a81723b`） |
| R2 | `docs/governance/records/audit/issue-38-c1-r2.md`，讀了全文。**Verdict：BLOCKING**：R2-38-01（High）；R1-38-01、R1-38-02 判為 PARTIALLY RESOLVED、NOT CLOSED（同根因的殘餘：`PlanResultInvalid` 的 constructor）；第 5 節 C-17～C-19 判定在契約內；第 6 節 QDA-R2-38-01 |
| DA | `decision-20261121-issue38-qda.md` 第 7 節（R-38-5～R-38-7、TI-PLN-ERR-1）與 `derivation-spec-pln.md` §13 的 **CL-PLN-24** |
| 範圍 | 只改 `src/moto_copilot/planner/assemble.py`、`run.py`、`tests/test_integration_pln.py` 與本 worklog。`planner/__init__.py`、`types.py`、`evaluate.py`、`planner/llm/*`、其他模組、#38 之前的測試、FM-6 都沒有修改 |
| Correction commit | **`99ed2d4`**（本機，沒有 push）；本節在另一個 record-only commit |

### 15.1 每一項要求的對應

| 要求 | 程式 | 測試（全部 PASS） |
| --- | --- | --- |
| **R2-38-01**：`PlanResultInvalid` 的 constructor、參數綁定與建構時的失敗也在固定訊息、無鏈的邊界內；正常 AS-7 出口的類別與 V-ID 不變；不把程式錯誤轉成 Outcome | `assemble.py`：類別定義之後以 `_guarded(PlanResultInvalid)` 包住它的 `__init__`（與其他類別同一份邊界）。未知 keyword、參數數目不對、輸入不能疊代或疊代時拋出的錯誤，都換成同一 builtin 類別、只寫函式名的固定訊息，沒有 `__cause__`／`__context__`；成功建構時照舊帶標記，經邊界以同一物件離開，`violation_ids` 只保留 `V-n` | `test_r2_38_01_the_plan_result_invalid_constructor_is_behind_the_boundary[unknown keyword/too few/too many/iterable raises/not iterable]`（呼叫端正在處理含 sentinel 的例外時直接呼叫公開 constructor；`str`、`repr(args)`、`__cause__`、`__context__`、`traceback.format_exception` 五種觀測面）；`test_r2_38_01_plan_result_invalid_keeps_only_v_ids_when_it_is_built`；正常的 V-ID 經兩個入口：`test_r2_38_01_plan_result_invalid_keeps_its_class_and_v_ids_through_start_plan`（新）、`test_r1_38_01_plan_result_invalid_keeps_its_v_ids_through_the_entry_point`（`continue_plan`）、`test_as7_…` |
| **掃描 #38 定義的每一個類別**（以執行期列舉，不用手寫清單；與 #37 相同的做法） | — | `test_r2_38_01_every_class_of_38_has_every_public_and_dunder_function_behind_the_boundary`：以 `inspect.getmembers` 列出 `planner.run` 與 `planner.assemble` 中 `__module__` 是該模組的每一個類別（目前 9 個：`PlanResultInvalid`、`Template`、`Rule5Gate`、`FormBlocked`、`PlannerUnavailable`、`PlanOutcome`、`PendingRun`、`Clarification`、`PlanContext`），檢查類別字典中每一個公開或 dunder 函式都帶邊界的標記，結果是空清單；`test_r2_38_01_every_class_of_38_refuses_an_unknown_keyword_with_a_fixed_error[9 個]`：每一個類別以 sentinel 的未知 keyword 建構，五種觀測面都乾淨。同時 `assert_fixed` 加上 `traceback.format_exception` 的檢查，cycle 1 的 constructor／setter、入口與外來錯誤的測試也都經過這一面 |
| **R-38-5**：`run.py` 的模組說明寫明 CL-PLN-24 | `run.py` 模組說明的 Outcome 清單：三個轉匯出類別是 PLN-2、PLN-3 的同一個類別物件；constructor 的 DD-CON-2 邊界屬定義它的模組，本模組只對自己定義的類別與函式負責；直接以未知 keyword 或錯誤參數數目建構時會得到 Python 的參數綁定錯誤（已知限制，硬化是 TI-PLN-ERR-1）；呼叫者不自行建構 Outcome 物件 | — |
| **R-38-6**：類別同一性；產品路徑建構的三種 Outcome 沒有 sentinel | 沒有為這三個類別加包裝 | `test_r38_6_the_re_exported_outcome_classes_are_the_classes_of_pln2_and_pln3`（`is` 同一物件；不在 #38 的類別列舉中）；`test_r38_6_the_re_exported_outcomes_built_by_the_product_show_no_sentinel`（`RefuelUnsupported`、`BreakBlocked` 經 `start_plan`／`continue_plan`，行程描述含 sentinel，`repr` 不含它；`PreparationFailed` 由含 sentinel 的不合格加油站輸入產生，`repr` 與 U-17 訊息不含它）；既有的 `test_r34_pln6_1_…` 也檢查同一性。依 R-38-6，**沒有**為這三個類別的直接參數綁定錯誤加測試或包裝 |
| **R-38-7**：worklog | 本節 15.3 | — |

### 15.2 Decisions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-25 | `PlanResultInvalid` 定義在邊界的函式之前，所以在 `_guarded` 定義之後以函式呼叫 `_guarded(PlanResultInvalid)` 套上（效果與裝飾器相同）；它的 `__init__` 是類別字典中唯一的函式，`__str__`、`__reduce__` 等繼承自 `ValueError`，不在範圍內（沒有 #38 的程式） | R2-38-01 |
| D-26 | 類別的掃描以執行期列舉為準：之後在兩個模組中新增的任何類別，若沒有套上 `_guarded`，掃描測試就會失敗 | R2 的要求；#37 的做法 |

### 15.3 QDA-R2-38-01 的處置與 tracked items（R-38-7）

| 項目 | 處置 | Owner |
| --- | --- | --- |
| QDA-R2-38-01 | **DA 已裁決**（`decision-20261121-issue38-qda.md` 第 7 節，CL-PLN-24）：#38 只對自己定義的類別負責 DD-CON-2 的 constructor 邊界；轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 沿用 PLN-2、PLN-3 的邊界；直接參數綁定時回顯 keyword 名稱是記錄在案的已知限制；呼叫者不得自行建構 Outcome。已依 R-38-5、R-38-6 實作（15.1） | — |
| **TI-PLN-ERR-1**（新 tracked） | 若要讓這三個轉匯出類別在任何參數綁定錯誤下也只給固定訊息、無例外鏈，必須修改已結案的 `types.py`、`evaluate.py`：新的 Lightweight work item，需要 acceptor 的直接指示 | **DA**（需要時由 acceptor 指示） |
| C-17～C-19 | R2 第 5 節判定在契約內；維持第 14.4 節的 owner | 同第 14.4 節 |

### 15.4 新的 concerns

| ID | 內容 | Owner |
| --- | --- | --- |
| C-20 | 邊界的範圍以「類別字典中的函式」為準：繼承來的方法（例如 `PlanResultInvalid` 從 `ValueError` 繼承的 `__str__`、`with_traceback`）與 property 的 getter 不另外包裝。它們沒有 #38 的程式；目前的 getter 只做深拷貝 | SIA reviewer 知悉 |
| C-21 | 列舉掃描只涵蓋兩個模組中 `__module__` 是它們自己的類別；轉匯出的三個類別依 CL-PLN-24 不在內（TI-PLN-ERR-1） | SIA reviewer、DA 知悉 |

### 15.5 Mutation checks（暫時性；self-verification，不是 audit）

- **工具**：`scratchpad/pln6/mutate4.py`（沿用第 9 節 `mutate.py` 的執行與還原）。每個 mutant 套用後執行 `pytest -q -x -p no:cacheprovider tests/test_integration_pln.py`，再寫回原始位元組。
- **還原的證據**：結束後 `assemble.py` 的 SHA-256 是 `b57c504d67e922a7dd37e3a5e2daf4e51ebeeac0ae8b99bcf19f1c8839633a7e`、`run.py` 是 `097231ab0e1b6e3e17e8bfd366ee73708d2d9a4b05e62c85c7023f89c2f37509`，等於 commit `99ed2d4` 中的檔案。
- **結果：10 個中 10 個 KILLED**（第一輪就全部攔下）。另外在 `99ed2d4` 上重跑第 14.5 節的 18 個 B-mutants：**18 個 KILLED**。

| ID | 檔 | Mutation | 結果（攔下它的第一個測試） |
| --- | --- | --- | --- |
| C01 | A | 拿掉 `_guarded(PlanResultInvalid)` | KILLED `test_r2_38_01_the_plan_result_invalid_constructor_…[unknown keyword]` |
| C02 | A | `_guarded` 不包 `__init__` | KILLED `test_r1_38_02_constructors_and_setters_…` |
| C03 | A | `violation_ids` 不過濾，收下任何值 | KILLED `test_r2_38_01_plan_result_invalid_keeps_only_v_ids_when_it_is_built` |
| C04 | A | 不清除 `__context__` | KILLED `test_errors_of_the_entry_points_have_no_chain_and_echo_nothing` |
| C05 | A | `PlanResultInvalid` 沒有標記（被當成外來錯誤替換，V-ID 遺失） | KILLED `test_as7_…` |
| C06 | A | `Rule5Gate` 不在邊界內 | KILLED `test_r1_38_02_…` |
| C07 | R | `PlannerUnavailable` 不在邊界內 | KILLED `test_r1_38_02_…` |
| C08 | R | `PlanOutcome` 不在邊界內 | KILLED `test_r1_38_02_…` |
| C09 | R | `PendingRun` 不在邊界內 | KILLED `test_r1_38_02_…` |
| C10 | A | 外來的 TypeError（參數綁定）原樣再拋出 | KILLED `test_r1_38_01_an_unknown_keyword_is_a_fixed_type_error[start_plan]` |

（第一個攔下 C06～C09 的是 cycle 1 的 constructor／setter 測試；新的列舉掃描測試同樣會攔下它們，因為 `-x` 只報第一個。）

### 15.6 E-1：full pytest（subject `99ed2d4`）

- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨。
- 結果：**`10143 passed`**（`tests/test_integration_pln.py` 收集 155 個；比第 14.6 節多 19 個）。沒有新增 xfail 或 skip。完整輸出：

```text
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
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
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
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
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 28%]
........................................................................ [ 29%]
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
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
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
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 56%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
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
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 78%]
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
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
...............................................................          [100%]
10143 passed in 365.73s (0:06:05)
```

**E-5**（`c1993ce..99ed2d4`）：

```text
 src/moto_copilot/planner/assemble.py |   8 ++-
 src/moto_copilot/planner/run.py      |  11 +++-
 tests/test_integration_pln.py        | 117 +++++++++++++++++++++++++++++++++++
 3 files changed, 133 insertions(+), 3 deletions(-)
```

同一範圍對 FM-6 的路徑、`planner/types.py`、`evaluate.py`、`__init__.py`、`planner/llm` 的 `git diff --name-only` 是 0 行。`git ls-files -- 'data/*' '.env' | wc -l` 是 `0`；staged 清單沒有 `.env`、GPX、`data/`、run record 或 zip。

**Binding（自我觀測）**：撰寫本節時，agentId `ac7d03189e61f4a52` 的 jsonl 中 `"model"` 是 `claude-opus-5-5` 的 502 筆、`"effort"` 是 `high` 的 500 筆，集合都只有 1 個元素；全程核對由派工者進行。

### 15.7 NOT VERIFIED／NOT RUN 與交付

- 第 12、14.7 節不變。NV-38-C1-ALT：Alternate Review 尚未進行，由 Orchestrator 派工；第 15.5 節的 mutation 沒有由 reviewer 重做。
- 本 correction **沒有任何真實 API 呼叫**，沒有網路、沒有建立 `anthropic.Anthropic` 或 `SpendAuthorization`，沒有讀取、列出或搜尋 `data/`、`.env` 或任何 GPX。
- Correction commit `99ed2d4`；本節在之後的 record-only commit。沒有 push、沒有呼叫 GitHub。下一步：Orchestrator 派唯一一次 Alternate Review。

## 16. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 109 之後），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | `primary_reviewer`：Codex（`gpt-6.1-sol`／`high`，事件 100）。Record `docs/governance/records/audit/issue-38-c1-r1.md`（commit `26b90e9`，SHA-256 `3f9242b907bb8f013dbc6544cd8980593f4052461c3da732d0178c1a64df808d`）。Subject `71a9918`，BASE `2114d88`。**Verdict：BLOCKING**：R1-38-01（High）、R1-38-02（Medium）；C-7 → routing signal QDA-38-01；C-1～C-6、C-8～C-16 在契約內 |
| DA（QDA-38-01） | `docs/governance/records/decisions/decision-20261121-issue38-qda.md` 第 1～6 節與 `derivation-spec-pln.md` §13 的 **CL-PLN-23**（commit `51a2f5c`，事件 101）。裁決：可以有兩層 pending，但 run 的對外結果不得共用 PLN-2 的型別——`planner.run.Clarification` 帶不透明的 `PendingRun`，只能原樣交回同一行程的 `continue_plan`；PLN-2 的 `planner.types.Clarification` 只在 `interpret` 與 `apply_answers` 之間。C-1、C-2、C-3、C-14 確認在契約內。要求 R-38-1～R-38-4；交給之後的 work items：R-38-APP-1、TI-PLN-UX-1 |
| Correction 1 | `29464ea`（程式與測試）、`ae780cd`（worklog 第 14 節）（事件 102） |
| R2 | `primary_reviewer`：Codex（`gpt-6.1-sol`／`high`，fresh，事件 104）。Record `docs/governance/records/audit/issue-38-c1-r2.md`（commit `a2395fd`，SHA-256 `6584bc19e91820243a1ba8b2b62ad03fbe5e4d6d0dbc7aa7aa2d1d1ebd7cc87f`）。Subject `ae780cd`，BASE `71a9918`。**Verdict：BLOCKING**：<br>• R2-38-01（High）：#38 自己定義的 `PlanResultInvalid` 的 constructor 不在邊界內；<br>• R1-38-01、R1-38-02：PARTIALLY RESOLVED；<br>• R-38-1～R-38-4 符合；C-17～C-19 在契約內；<br>• routing signal QDA-R2-38-01 |
| DA（QDA-R2-38-01） | 同一 record 第 7 節與 **CL-PLN-24**（commit `a81723b`，事件 106）。裁決：#38 只對自己定義的類別負責 DD-CON-2 的 constructor 邊界；轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 沿用 PLN-2、PLN-3 的邊界；直接參數綁定時回顯 keyword 名稱是記錄在案的已知限制；呼叫者不得自行建構 Outcome。要求 R-38-5～R-38-7；tracked item TI-PLN-ERR-1 |
| Correction 2 | `99ed2d4`（程式與測試）、`d253a75`（worklog 第 15 節）（事件 107） |
| Alternate Review | 唯一一次（治理 §4.4）。`alternate_reviewer`：`gov-alternate-reviewer`（Fable 5.2／`high`，agentId `a60807ed3c42f043b`；事件 109 觀測 (`claude-fable-5-2`, `high`) 104 則，符合）。Record `docs/governance/records/audit/issue-38-c1-alt.md`（commit `bb6bbce`，SHA-256 `a31301353f3e4cdd3df6a1f2613e520888c1a4abbf4aba92fd5b4a91bdc8ae35`）。Subject `d253a75`。**`VERDICT: CLOSURE`**：<br>• R2-38-01 有效（在 `ae780cd` 重現）且已解決；<br>• R1-38-01、R1-38-02 的剩餘部分已解決（執行期列舉 9 個 class、31 個公開或 dunder 函式、13 個公開函式；622 次直接呼叫、742 個入口情境，五種觀測面都乾淨；沒有程式錯誤變成 Outcome）；<br>• R-38-1～R-38-7 符合；AC、follow-ups、H-4、H-2、H-3、RN-3、E-9 沒有回歸；<br>• C-17～C-21 在契約內；non-blocking 的 OBS-ALT38-1～5 |
| Executor binding | 派工者核對本 Executor（agentId `ac7d03189e61f4a52`）：(`claude-opus-5-5`, `high`) 事件 98 的 239 則、事件 102 的 297 則、事件 107 的 326 則，集合都只有 1 個元素，**符合**。第 2、14.6、15.6 節的計數是撰寫當時的自我觀測。本專案不宣告 diversity 關係（Bindings 第 5 節），所以不主張 model diversity |

**本 Ticket 在任何階段都沒有任何真實 API 呼叫**：測試期間沒有建立真的 `anthropic.Anthropic`，沒有建立 `SpendAuthorization`，Planner 一律是 `LlmPlanner(ScriptedTransport)`；沒有網路請求，沒有讀 `.env` 或任何憑證，沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程，沒有執行 `experiments/` 下的任何腳本。所有 Planner 的回應都是腳本化的文字，只證明程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9 或 E2 的實際執行。

### 16.1 Findings 與要求的結案

| 項目 | 修正（commit） | 判定 |
| --- | --- | --- |
| R1-38-01（High）：公開錯誤訊息回顯輸入（builtin 錯誤、參數綁定錯誤） | `29464ea`：`assemble.py` 的錯誤邊界（固定訊息、保留 builtin 類別、無鏈；`_call_fixed` 的步驟訊息），`run.py` 共用（第 14.1 節）；`99ed2d4`：`PlanResultInvalid` 的 constructor 也納入（第 15.1 節） | R2：PARTIALLY RESOLVED → Alternate：**RESOLVED**（§3.2、§3.3） |
| R1-38-02（Medium）：新公開 class 的 constructor 與 setter 保留呼叫端的例外鏈 | `29464ea`：`_guarded` 套在每一個 #38 的 class（含 dataclass 生成的方法）；`99ed2d4`：`PlanResultInvalid` | R2：PARTIALLY RESOLVED → Alternate：**RESOLVED**（§3.2） |
| R2-38-01（High）：`PlanResultInvalid` 的 constructor 不在邊界內 | `99ed2d4`：`_guarded(PlanResultInvalid)`；直接呼叫的回歸測試（五種觀測面）與執行期列舉的掃描 | Alternate：有效，**RESOLVED**（§3.1） |
| R-38-1（`run.Clarification`） | `29464ea` | R2：符合；Alternate：**符合**（§4） |
| R-38-2（`continue_plan` 拒絕非 `PendingRun`） | `29464ea` | R2：符合；Alternate：**符合** |
| R-38-3（測試 (i)～(vi)） | `29464ea`（`99ed2d4` 補 traceback 的觀測面） | R2：符合；Alternate：**符合** |
| R-38-4（worklog：C-1、C-2、C-3、C-7、C-14、TI-PLN-UX-1） | `ae780cd`（第 14.3 節） | R2：符合；Alternate：**符合** |
| R-38-5（`run.py` 說明寫明 CL-PLN-24） | `99ed2d4` | Alternate：**符合** |
| R-38-6（三個轉匯出類別的同一性；經產品路徑沒有 sentinel；不加包裝） | `99ed2d4` | Alternate：**符合** |
| R-38-7（worklog：QDA-R2-38-01、TI-PLN-ERR-1） | `d253a75`（第 15.3 節） | Alternate：**符合** |

### 16.2 DA 的決定

| ID | 內容 | 位置 |
| --- | --- | --- |
| CL-PLN-23 | RN-1 的 `Clarification` 是 `planner.run.Clarification`：`request` 與不透明的 `pending`（`PendingRun`，只有 `run` 能建立）；`pending` 只能在同一個行程中原樣交回 `run.continue_plan`，不得讀取、序列化或交給 `apply_answers`；`continue_plan` 拒絕任何不是 `PendingRun` 的值；PLN-2 的 `planner.types.Clarification` 只用在 `interpret` 與 `apply_answers` 之間 | `decision-20261121-issue38-qda.md` 第 2.1、4 節；`derivation-spec-pln.md` §13（`51a2f5c`） |
| CL-PLN-24 | 轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 是同一個類別物件，constructor 的 DD-CON-2 邊界由定義它的模組負責；PLN-6 只對自己定義的類別與函式負責；直接以錯誤參數建構這三個類別時的回顯是已知限制；呼叫者不得自行建構 Outcome；硬化屬 TI-PLN-ERR-1 | 同一 record 第 7 節；`derivation-spec-pln.md` §13（`a81723b`） |

### 16.3 Concerns 的最後處置

| 項目 | 處置（依據） | Owner |
| --- | --- | --- |
| C-1（只有目標 GPX 時以空 `free_text` 呼叫 UNDERSTAND） | **DA 已確認在契約內**（DA record 第 2.2 節；R1 第 6 節） | G-APP 知悉 |
| C-2（resolver 異常 → `routing_unavailable`） | **DA 已確認在契約內** | W-PLN-RREQ（正式 resolver 的錯誤映射） |
| C-3（UN-5 的空 `unresolved` 得到空引號） | **DA 已確認在契約內**；是否另訂文字是 TI-PLN-UX-1 | DA（TI-PLN-UX-1） |
| C-4（模板 FAIL 時不呼叫 EXPLAIN） | R1：在契約內 | — |
| C-5（第 0 輪之前失敗時 `adopted_conditions` 的兩個清單是空的） | R1：在契約內 | G-APP（依 `result_kind` 處理，不顯示成騎士的休息被取消） |
| C-6（AR-2 的 ETA 每次都算） | R1：在契約內 | — |
| C-7（`Clarification.pending` 的型別） | **QDA-38-01 已裁決**（CL-PLN-23），已實作 | G-APP（R-38-APP-1） |
| C-8（`continue_plan` 要求同一份詞彙表與 Profile） | R1：在契約內；型別邊界依 CL-PLN-23 | G-APP |
| C-9（`EV-PROFILE` 的 `source` 取 SPEC-001 §6） | R1：在契約內 | — |
| C-10（遮蔽名稱不含道路入口的名稱） | R1：在契約內 | G-KB 知悉 |
| C-11（`target_gpx` 里程 half up 取整數） | R1：在契約內 | — |
| C-12（route_error 的 `evidence` 是空清單） | R1：在契約內 | — |
| C-13（S4 的站名不去重） | R1：在契約內 | — |
| C-14（Planner 文字通過規則 5 但 V-9 拒絕 → `PlanResultInvalid`） | **DA 已確認在契約內**（不在附加前另外過濾） | G-APP（把 `PlanResultInvalid` 當成程式錯誤） |
| C-15（只有數字的道路名稱的組合不是窮舉） | R1：在契約內 | SIA 知悉 |
| C-16（只捕捉 `Exception`） | R1：在契約內（OBS-ALT-1） | 擴大屬 DA |
| C-17（替換後的錯誤不顯示原因） | R2、Alternate：在契約內 | G-APP、SIA 知悉（除錯以合成資料在本機重現） |
| C-18（OBS-ALT-1～3 不在邊界內） | R2、Alternate：在契約內；擴大屬 DA | SIA 知悉；G-APP 不開啟 locals 的擷取 |
| C-19（凍結欄位的賦值是 AttributeError、未知名稱是 TypeError） | R2、Alternate：在契約內 | SIA 知悉 |
| C-20（繼承的方法與 property getter 不包裝） | Alternate：在契約內。**更正**：第 15.4 節寫「它們沒有 #38 的程式」，對繼承的方法正確，對 6 個 property getter 不精確——getter 有 #38 的程式（各一行）；它們不接受呼叫者的參數，讀取屬性是 OBS-ALT-2 所稱的物件層級操作（Alternate 第 7 節、OBS-ALT38-2） | SIA reviewer 知悉；擴大屬 DA |
| C-21（列舉只涵蓋兩個模組自己的 class） | Alternate：在契約內（CL-PLN-24、R-38-6） | SIA reviewer、DA 知悉 |

### 16.4 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-38-BIND（含 NV-38-R1-BIND、NV-R2-38-BIND、NV-ALT-38-BIND、NV-38-EXEC-BIND） | 各次 reviewer dispatch 與 Executor 的全程 binding | **Orchestrator**。已核對：R1 事件 100、R2 事件 104、Alternate 事件 109、Executor 事件 98／102／107，都符合 |
| NV-38-PRIVATE（含 NV-ALT-38-PRIVATE） | 真實 GPX、住家附近的位置、保留行程、私有凍結產物與真實資料下的隱私效果 | **acceptor**（RB-7）。維持 NOT VERIFIED；沒有讀取、列出或搜尋 `data/` |
| NR-38-LIVE（含 NR-ALT-38-LIVE） | 真實 Planner 的三個步驟、拒答率、提示效果、SDK、token 上界與實際費用；AB-1、AB-9 的實際執行 | **acceptor**（W-PLN-LIVE；RB-3、RB-4）。維持 **BLOCKED／NOT RUN**；本 Ticket 沒有任何真實 API 呼叫 |
| NR-38-SRC（含 NR-ALT-38-SRC） | 正式的 resolver、真實的路線引擎、加油站、營業時段、暮光終、路況；規則 3 的實際判定 | **DA**（G-SRC、W-PLN-RREQ）；**acceptor**（W-VAL-R3）。NOT RUN；只以合成輸入與 stub 驗證接線 |
| NR-38-EXP（含 NR-ALT-38-EXP） | 正式 E1 Lite、E2 | **acceptor**。NOT RUN；沒有執行 `experiments/` 下任何腳本 |
| NV-38-APP | 介面上的顯示、`pending` 的使用、未預期例外的呈現 | G-APP 的 Executor；DA（R-38-APP-1、CL-PLN-23）。NOT VERIFIED |
| NV-38-REMOTE（含 NV-ALT-38-REMOTE） | GitHub Issue #38 的遠端現況 | **Orchestrator**；沒有連網，以 pack 原文的 SHA-256 比對 |
| NV-38-MUT（含 NV-ALT-38-MUT） | 第 9、14.5、15.5 節的 mutation 沒有由 reviewer 重做 | —（self-verification evidence，不是 gate） |
| NV-ALT-38-FULL | Alternate Review 沒有重做完整的 R1 | —（R1 已完整審查；Alternate 以 full suite、diff 與 probes 判定沒有回歸） |
| NV-ALT-38-SCOPE（含 NV-38-UNIVERSAL） | 非 `Exception` 的 BaseException、`capture_locals=True` 的 traceback、並行的呼叫；所有 Unicode、名稱、輸入的全稱性質 | 不在邊界內（OBS-ALT-1、OBS-ALT-3），沒有測；全稱性質不宣稱。擴大屬 **DA** |

### 16.5 交給之後 work items 的 tracked items

以 decision record 與 audit record 的原文為準。

| ID | 對象 | 要求（摘要） | Owner |
| --- | --- | --- | --- |
| TI-PLN-UX-1 | G-APP、G-DOC | `not_in_gazetteer` 而 `unresolved` 為空時的顯示文字是否另訂（5.5 的文字已由 acceptor 確認，改動需要提案）（DA record 第 3.2 節；C-3） | **DA** |
| TI-PLN-ERR-1 | 新的 Lightweight work item（需要 acceptor 的直接指示） | 讓轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 在任何參數綁定錯誤下也只給固定訊息、無例外鏈；須修改已結案的 `types.py`、`evaluate.py`（DA record 第 7 節；CL-PLN-24） | **DA**（需要時由 acceptor 指示） |
| R-38-APP-1 | G-APP | 依 CL-PLN-23 使用 `run.Clarification`：只以 `isinstance(outcome, run.Clarification)` 辨認；把 `pending` 存在同一行程的 session state、原樣交回 `continue_plan`；不序列化、不讀取內容；回答以 CQ-8 的題號與選項字串（或整數分鐘）組成（DA record 第 3.2 節；DA 定義） | G-APP 的 Executor |
| OBS-ALT38-1（Low） | 呼叫者直接建構並傳入型別不對的值時，`Rule5Gate` 與 `FormBlocked` 的 `repr` 會顯示那個值（CL-PLN-14 字面上的缺口；產品路徑不會發生） | 決定是否併入 TI-PLN-ERR-1 或記為已知限制 | **DA**；Orchestrator 轉達 SIA reviewer |
| OBS-ALT38-2（Low） | 6 個 property getter 不在邊界內；手寫的唯讀 class 沒有 `__delattr__`（`del` 會成功）；`assemble.py` 說明沒有寫出 getter 不在內 | 若要擴大邊界或補上 `__delattr__`，由 DA 決定（可與 TI-PLN-ERR-1 一起考慮） | Orchestrator 轉達 SIA reviewer 與 G-APP 的 Executor 知悉；決定屬 **DA** |
| OBS-ALT38-3（Low） | 呼叫者自建並改寫 `args` 的 `PlanResultInvalid` 在 run 內被拋出時會被當成自己的錯誤放行；需要刻意這樣做，沒有資料路徑 | 不需要動作 | Orchestrator 轉達 SIA reviewer 知悉 |
| OBS-ALT38-4（資訊） | G-APP 建構的前票輸入型別（`DuskInput`、`StationInputs`、`RoadEventsInput`、`RiderProfile` 等）拒絕不合格輸入時訊息固定，但保留呼叫端的 `__context__` | TI-PLN-ERR-1 的範圍是否包含它們；G-APP 不在處理含私有資料的例外的 `except` 區塊內建構這些輸入 | **DA**；G-APP 的 Executor |
| OBS-ALT38-5（資訊，H-2 相關） | 被規則 5 拒絕的 Planner 文字若含座標樣式，`rule5_log[*].untraceable_values` 會留下分開的數字片段（V-9 不擋；S13、R-32-PLN6-1 的既定設計） | 不顯示、不記錄 `untraceable_values`；改變留存內容屬 SPEC-VAL／SPEC-CON 的設計 | G-APP 的 Executor；Orchestrator 轉達 SIA reviewer；設計變更屬 **DA** |
| C-17～C-21（本 worklog） | 見 16.3 | — | 見 16.3 |
| 之前 Ticket 交來的事項 | #37 OBS-ALT-1～5、C-20 與 #35、#36 的 C-\* 依第 1 節的 follow-ups 處理；OBS-ALT-1～3 的邊界沿用（C-16、C-18） | — | SIA、DA 知悉 |

### 16.6 結案

- Issue #38（PLN-6）的 cycle 1 走過以下步驟：
  1. R1 BLOCKING（R1-38-01、R1-38-02）；
  2. DA 裁決 QDA-38-01（CL-PLN-23；`51a2f5c`）；
  3. Correction 1（`29464ea`、`ae780cd`）；
  4. R2 BLOCKING（R2-38-01；R1-38-01／02 部分解決）；
  5. DA 裁決 QDA-R2-38-01（CL-PLN-24；`a81723b`）；
  6. Correction 2（`99ed2d4`、`d253a75`）；
  7. 唯一一次 Alternate Review：**`VERDICT: CLOSURE`**（`bb6bbce`）。
- 沒有未解的 blocking finding，沒有需要 Final Adjudication 的事項。
- 已 route 的 design questions 都有 decision：`decision-20261121-issue38-qda.md` 第 1～7 節。
- 第 16.5 節的 tracked items 是之後 work items 的要求，不是 #38 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- **最終 audit subject：`d253a75`**。程式與測試的最後一次修改是 `99ed2d4`。在這個 subject 上的 full pytest 是 **`10143 passed`**（第 15.6 節；Alternate 自己的執行也是 `10143 passed`）。之後只有 record-only 的變更：run record `bfae3a0`、`f8cc45b`、Alternate record `bb6bbce`，以及本節。本節寫入前的 HEAD 是 `bb6bbce`；本節在另一個 record-only commit。
- **沒有任何真實 API 呼叫。** 沒有 push。
