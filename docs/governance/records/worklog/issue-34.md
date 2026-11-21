# Worklog — Issue #34（SPEC-PLN PLN-2）型別、解讀、追問與休息的安排（`src/moto_copilot/planner/types.py`、`profile.py`、`understand.py`、`breaks.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #34（SPEC-PLN PLN-2），OC-1 第四個 Formal run `run-20261120-oc1-run4` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **回報 `DONE_WITH_CONCERNS`，其中一個部分 `BLOCKED`**：四個新模組與 `tests/test_planner_pln2.py` 完成；AC(1)～AC(9)、R-29-PLN2-1、R-33-PLN2-1 都有測試證據（第 7 節）；full pytest `9182 passed`（第 11 節）；52 項 mutation 全部 KILLED（第 10 節）。**`planner/__init__.py` 的 PLN-2 匯出沒有做**：既有的 PLN-1 測試只允許 `__init__.py` 匯入 PLN-1 的模組，加入匯出就要改既有測試（BLOCKED-34-1，第 6 節，required authority = Design Authority）。其他 concerns 都不阻擋（第 12 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run4-pln`；Ticket BASE `8abe966`（派工時的 HEAD）。派工之後 Orchestrator 另有 record-only commit `7e68f73`（run record 事件 59）；實作 commit **`694b2d1`** 在它之後。本 worklog 在另一個 record-only commit |
| 日期 | 2026-11-21 |

## 1. Contract reference

- **Ticket**：Issue #34 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue4-pln-2-body.md`）以 `sha256sum` 重算為 `6d823a631cbb71a8b8208b682baa1a14b4d018e570cdfa91f538ce17b23ff421`，等於派工內容的值；內文是 `derivation-spec-pln.md` 第 6.0、6.2 節（Issue 引用 commit `284e33b`）。沒有呼叫 GitHub。
- **Spec**：SPEC-PLN v1（`docs/governance/records/decisions/derivation-spec-pln.md`）：DD-PLN-1～DD-PLN-5；第 4.3 節 PD-PRO、PD-VOC、PD-IO、PD-INJ、TL-1～TL-5；第 4.4 節 UN-1～UN-8、CQ-1～CQ-9；第 4.5 節 BR-1～BR-5、AR-1～AR-3；LM-8、LM-9（UNDERSTAND 輸出的形狀與 `invalid_output`）；RP-2、RP-7（REPLAN 的型別）；RN-1、RN-2（Outcome 與流程）；第 4.10 節（FM-6）；第 6.0、6.2 節；第 13 節全部（CL-PLN-1～CL-PLN-9）。
- **Issue 建立之後追加的要求（TI-CON-PLN-R29，派工內容帶入）**：
  - **R-29-PLN2-1**（`decision-20261120-issue29-qda.md` 第 81 行，commit `9370ce0`）：UN-2a。每一個引文（`source_text`、`free_text_value`、`route_text`、`unresolved_names`、`refuel_requests` 的項目）是原文的子字串，而且 `plan.has_coordinate_pair`、`plan.has_gpx_name`、`plan.starts_like_path` 都不成立；否則 `invalid_output`。AC：從「a/b」中間引用「/b」→ `invalid_output`。呼叫三個 `plan` 判斷式，不另寫。
  - **R-33-PLN2-1**（`decision-20261121-issue33-qda.md` 第 83 行，commit `0c702b1`）：UN-2a 不變；加一例：引文含零寬字元而去掉之後是路徑開頭時，依 UN-2a 的原定義判定；不另加 GD-7 的看法。
  - **CL-PLN-2**（§13）：`PreparationFailed` 與第 0 輪的規則。本 Ticket 定義的型別沒有受影響的：`PreparationFailed` 是 RN-1 的 Outcome，屬 PLN-6（第 5 節 D-1）；PLN-2 不產生 PlanResult、`Evaluation` 或 `ReplanRound`。`BreakArrangementError`（BR-1 的內部錯誤）由呼叫者轉成評估失敗，那一步屬 PLN-3／PLN-6。
  - **CL-PLN-1、CL-PLN-5～CL-PLN-9**（§13）：GD 在 `planner/guard.py`（PLN-1，已結案）。本 Ticket 只匯入 `guard.check_free_text`（測試中）與 `form.check_form`（`interpret` 的前提，D-4），沒有修改。
- **SPEC-CON**（`derivation-spec-con.md`）：§6.0（E-7）、DD-CON-2、SC-7（ClarificationRequest）、§4.4 TX（TX-Q-*、TX-CONFLICT、TX-CONFLICT-GPX、TX-BREAK-ENDPOINT、TX-REFUEL-UNSUPPORTED，與 (a) 的 U-10、U-11、U-12 與「行程型態也在同一輪追問時」）、§13 CL-CON-1、CL-CON-2。
- **SPEC-001**（`docs/spec/SPEC-001-plan-schema.md`）：4.1（RouteRequest、PlaceRef、BreakArrangement、騎士明確要求的休息的十項規則與其後的說明、BreakRequest、RefuelStop、ConflictNotice）、4.2、7.10、7.11 第 2、9 項；§9 的 S18、S19、S25、S41、S46～S52、S65～S67、S82、S83、S85。
- **既有程式**（只讀、只匯入，不修改）：`plan/`（`validate_plan_response`、`validate_evidence`、三個判斷式、`texts`、`schema` 的列舉、`tables.REASON_CODES`）；`planner/form.py`（`PlanForm`、`check_form`）；`routing.AdoptedRoute`（函式內匯入）；`pace.compute_eta`（只在測試中呼叫）；`tests/test_plan_con1.py`、`tests/test_plan_con2.py` 的輔助函式（`_wording_violations`、`plan_result()`、`_evidence()`、`cp`、`RID`、`SNAP`）。
- **讀過的教訓**：`worklog/issue-33.md` 第 13 節與其 tracked items、`issue-31.md` 第 12 節、`issue-32.md` 第 16 節；`audit/issue-33-c1-r1.md`、`issue-33-c1-r2.md`。採用：錯誤訊息、例外 `args`、`repr` 與結果物件不回顯輸入值（以 sentinel 測試）；不留例外鏈（DD-CON-2）；公開函式對畸形輸入（含畸形的 Planner 輸出）fail closed、以固定訊息報錯；不默默省略或預設任何值，排不進去的休息以 `BreakBlocked` 或追問呈現（H-4）；「所有輸入」的宣稱只限於實際測過的範圍。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節（本 Ticket 標示 **H-4**）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261120-oc1-run4`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a9294f0e14b36be5f.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: PLN-2 (#34)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a9294f0e14b36be5f`，實作 commit 之後的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 105 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. 範圍與排除

- **範圍（Ticket 6.2＋R-29-PLN2-1＋R-33-PLN2-1）**：新增 `src/moto_copilot/planner/profile.py`（PD-PRO、PD-VOC）、`planner/types.py`（PD-IO、PD-INJ、TL-1～TL-5，另含 SPEC-001 的 BreakRequest 與本 Ticket 產生的三種 Outcome）、`planner/understand.py`（UN-1～UN-8、CQ-1～CQ-9）、`planner/breaks.py`（BR-1～BR-5、AR-1～AR-3）；新測試檔 `tests/test_planner_pln2.py`；本 worklog。沒有建立 `tests/pln_synthetic.py`（合成資料都在測試檔內）。
- **沒有做**：`planner/__init__.py` 的 PLN-2 匯出（BLOCKED-34-1，第 6 節）。
- **排除（Ticket 6.2，未做）**：路線解析（注入）；候選與 ETA（PLN-3；本 Ticket 的 AR-2 接收呼叫者算好的、不含休息的 ETA，D-12）；重新規劃（PLN-4）；LLM（PLN-5；LM-9 的輸入建構函式與 JSON 解析不在本 Ticket）；PlanResult 的組裝與入口 `start_plan`／`continue_plan`（PLN-6）。
- **沒有修改** `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`contracts/`、`ingest/`、`pace/`、`experiments/`（含 `e1_lite/`、`freeze/`、`llm_smoke_test/`）、`app/`、`planner/guard.py`、`planner/form.py`、`planner/__init__.py`、`ANALYSIS_PLAN.md`、既有測試與 `tests/conftest.py`、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、`pyproject.toml`、`.streamlit/`、其他 records（含 run record）。沒有在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`（E-5）。

## 4. Work performed

1. 讀第 1 節列出的契約、治理文件與教訓；以 `sha256sum` 核對 Issue 內文。
2. 讀 `plan/schema.py`（PlanRequest、ClarificationRequest、列舉）、`plan/texts.py`（全部 TX）、`plan/validate.py` 的三個判斷式與 `validate_*`；`planner/form.py`、`guard.py` 開頭；`contracts/schemas.py` 的契約 2、3、4；`routing/source.py` 的 `AdoptedRoute`；`routes/checkpoints.py` 的 `RouteCatalog`；`pace/table.py` 的 `compute_eta` 簽名；`tests/test_planner_pln1.py` 的 E-4、E-9 做法。
3. 以 `tests/test_planner_pln1.py` 自己的 `_imports`／`_violations` 檢查假想的 `__init__.py` 加上 PLN-2 匯入，確認會被該既有測試判為違反（BLOCKED-34-1 的證據，第 6 節）。
4. 實作四個新模組（第 5 節）；寫 `tests/test_planner_pln2.py`（第 7 節）。
5. 暫時性的 mutation checks（第 10 節）：第一輪 52 項中 M19 存活（測試缺口）、M51 是等價 mutant；補一個測試、把 M51 換成真正的洩漏之後，重跑全部 52 項都 KILLED。每一項以原始位元組還原，結束後 `git status` 只剩原本的未追蹤檔。
6. 實作 commit `694b2d1`（只在本機，沒有 push）；在該 subject 上跑 full pytest（第 11 節）；本 worklog。

## 5. Decisions and assumptions

都在 accepted contract 內的 HOW；沒有改變 requirement、AC、invariant 或 gate。需要 DA 確認的讀法另列在第 12 節。

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **模組的分工**：`profile.py` 放 PD-PRO（`RiderProfile`）與 PD-VOC（`PlaceOption`、`PlaceVocabulary`）；`types.py` 放 PD-IO（`StepFailure`、`PlannerSteps` 協定、LM-9 的三組輸入與輸出 dataclass）、PD-INJ（`ResolvedRoute`、`RouteResolver` 協定、`PaceInputs`）、TL-1～TL-5（`DuskInput`、`StationInputs`、`RoadEventsInput`、`Rule3Context`、`Rule3Input`、`check_tool_evidence`），以及 SPEC-001 4.1 的 `BreakRequest` 與本 Ticket 會產生的三種 RN-1 Outcome（`RefuelUnsupported`、`BreakBlocked`、`Clarification`）。其他 Outcome（`FormBlocked`、`PlannerUnavailable`、`PreparationFailed`、`PlanOutcome`）由 PLN-6 定義 | DD-PLN-1 的檔名；第 4.3 節的標題「型別、Rider Profile 與地點詞彙」 |
| D-2 | **`routing` 不在模組層匯入**：`ResolvedRoute` 在建立時才於函式內 `from ..routing import AdoptedRoute`，型別註記用 `TYPE_CHECKING`。理由：`import moto_copilot.planner` 與四個新模組都不載入 `routing`（DD-PLN-3 允許 `AdoptedRoute`；`routing/__init__` 會載入 Valhalla 的 client）。E-9 的子行程測試證明匯入四個模組後沒有 `routing`、`routes`、`pace`、`validator`、`sources`、`urllib.request`、`http.client`、`socket`、`ssl` | DD-PLN-2、DD-PLN-3 |
| D-3 | **LM-9 的形狀與語義分開檢查**：Planner 輸出的 dataclass 在建立時只檢查 LM-9 的形狀（型別、列舉、1～600 分鐘；清單可以給 list，存成 tuple）。UN-1、UN-2、UN-2a 的語義只由 `interpret` 檢查並回報 `invalid_output`。`interpret` 以 `understand_output_problem` 再檢查一次形狀（凍結的 dataclass 仍可被 `object.__setattr__` 改動），形狀不符也是 `invalid_output`。`StepFailure` 傳入時重新建立一次再判斷：UNDERSTAND 的 `StepFailure` 原樣傳回（LM-8 由呼叫者轉成 `PlannerUnavailable`），其他步驟或被改壞的 `StepFailure` 是 `invalid_output` | PD-IO；LM-8；lessons（fail closed） |
| D-4 | **`interpret` 的前提與檢查順序**：參數型別錯誤是 TypeError／ValueError；`form` 必須通過 `check_form`（否則 ValueError，行程描述因此一定已通過 GD）；出發錨點的 `ref_id` 不得與詞彙表任何 `ref_id` 相同（PD-VOC「所有 ref_id（含 entries 與出發錨點）唯一」，在兩者都已知的地方檢查）。之後依 UN 的編號：形狀與 UN-2／UN-2a → UN-1 → UN-3 → UN-4 → UN-5 → UN-7 → 追問。UN-2 的「原文」是 `form.free_text`（NFKC 之前）；沒有行程描述（只有目標 GPX）時任何引文都不合格 | UN-1～UN-8；R-33-PLN2-1「引文由已通過 GD 的行程描述而來」 |
| D-5 | **UN-1**：`origin` 是出發錨點（`kind = start_anchor`，名稱取自 Profile）或詞彙表的 `landmark`；`destination` 是詞彙表的 `landmark`（`entry_ref_id` 必須是 `null`）或 `road`（`entry_ref_id` 是 `null` 或該公路的 entry）；`via` 每一項是 `landmark`。公路的 entry 代號不是選項，當成地點時不合格。`kind`、`name` 一律由主程式從詞彙表或 Profile 填入。有目標 GPX 時 UN-1 照樣檢查（UN-1 是對整份輸出的規則；UN-4 只說地點不使用） | UN-1；4.1 PlaceRef；V-16 |
| D-6 | **UN-3 的 ConflictNotice**：`trip_type` 只在「表單有值、Planner 的值不同、Planner 在 `conflicts` 給了 `trip_type` 的原文」時產生，一筆 conflicts 一則；表單沒有值或兩者相同時，Planner 的 `trip_type` 條目不產生 ConflictNotice（沒有表單的值被採用，產生它會是不實的訊息）。其他四個欄位主程式無法比較（Planner 不輸出那些值），每一筆都產生 TX-CONFLICT（`{field_label}` 取 `CONFLICT_FIELD_LABELS`）。UN-4 的 TX-CONFLICT-GPX 排在 Planner 的條目之後 | UN-3、UN-4；TX-CONFLICT |
| D-7 | **UN-5 與 UN-7**：UN-5 回傳 `RouteNotResolved(unresolved, route_request, conflicts, rest_policy)`，給 PLN-6 組 `not_in_gazetteer`；它在任何追問之前。UN-7 回傳 `RefuelUnsupported`，每一個 `refuel_requests` 一則 TX-REFUEL-UNSUPPORTED，也在追問之前。兩者同時成立時依 UN 的編號回傳 UN-5（concern C-1） | UN-5、UN-7 |
| D-8 | **UN-6 的對應**：`place` 等於目的地的 `ref_id` 而且行程已知是來回 → `turnaround`。可以對應的地點：`via` 中恰好出現一次的代號；行程已知是來回時的 `turnaround`。行程型態未知、或單向時，`turnaround` 不算可以對應（4.1 規則第 2 項）。同一個代號在 `via` 中出現兩次以上而休息指向它：沒有唯一的檢查點，回報 `invalid_output`（concern C-2） | UN-6；4.1 規則第 2、3 項 |
| D-9 | **追問的組成**：順序是 CQ-1、CQ-2、CQ-3，然後每一筆休息依原順序 CQ-4、CQ-5、CQ-6，最後 CQ-7 的 TX-Q-DDUR、TX-Q-DINT。CQ-5 只在「方向是 `null`、行程是或可能是來回，而且地點是途經點（或 CQ-4 待回答而有途經點）」時出現；文字：CQ-4 也待回答 → TX-Q-DIR-PLACE；否則行程型態也在這一輪 → 「行程型態也在同一輪追問時」的模板；否則 U-11。單向時 Planner 給的方向不保留。CQ-7「預設休息可能套用」讀成：`rest_policy = default`，而且沒有休息需求，或每一筆都有 CQ-4 或 CQ-5（兩者都有「不安排這段休息」）。`ClarificationRequest` 在回傳前以 `plan.validate_plan_response` 檢查，有違反就 ValueError（只帶 V-ID）。同一題的選項字串必須互不相同（CQ-8 以選項字串作答），否則 ValueError（concern C-3） | CQ-1～CQ-7；SC-7 |
| D-10 | **`apply_answers`**：`answers` 以題號（0 起算，ClarificationRequest 中 `questions` 的位置）對到選項字串，CQ-6、CQ-7 對到 `int` 分鐘（1～600；`bool`、`float`、字串都不合格）。先檢查全部答案：題號不存在、CQ-1～CQ-3、CQ-6、CQ-7 未答或不在選項、分鐘超出範圍 → ValueError（固定訊息，只含題號）；CQ-4、CQ-5 有答時也必須在選項內。之後每一筆休息：「不安排這段休息」（CQ-4 或 CQ-5，不論行程型態）取消那一筆；CQ-4 未答 → 地點仍不明；來回行程的途經點而方向仍不明（CQ-5 需要而未答）→ 該筆 `BreakBlocked`，每筆一則 U-12。單向時方向的答案不使用（S85）；CQ-5 的文字本身寫「選擇來回時才需要回答」，所以回覆單向而 CQ-5 未答時不擋下（concern C-10）。`rest_policy` 不變。任何答案被用上的休息 `origin = clarification`，其他維持 `free_text`。`PendingPlan` 不會被改動 | CQ-8；S49、S83、S85 |
| D-11 | **BR-1～BR-4 的介面**：`map_rider_breaks(break_requests, route_request, route, checkpoints)` 讀契約 2 的 route 與 checkpoint 紀錄（dict，travel order）。檢查紀錄的形狀（`route_id` 前綴、`after_seg_count` 遞增且在 0～n、kind 是契約 2 的值）。來回以唯一的 `turnaround` 分去程與回程；單向不得有 `turnaround`。`waypoint` 數目與 `via` 不符、`turnaround` 不是恰好一個、`trip_type` 與路線不同：`BreakArrangementError`（帶固定的 `reason`；呼叫者轉成評估失敗與 TX-STEP「路線目錄的準備」）。任何一筆對到位置 0 或 n：整個結果是 `BreakBlocked`，每筆一則 TX-BREAK-ENDPOINT，不搬移。合併後的休息依檢查點的 travel order 排列 | BR-1～BR-4；TI-RTE-PLN-2 |
| D-12 | **AR-2 的 tₖ**：`arrange_round0` 接收呼叫者以 `pace.compute_eta`（`breaks=[]`）算好的 ETA 表頭與各段，不自己呼叫 `compute_eta`（候選與 ETA 屬 PLN-3）。檢查：`route_id` 相同、`breaks` 是空清單、`status` 是 `ok`／`unknown`、每段一列且 `seg_index` 依序；`ok` 時 `typ_seg_time_s` 是有限的正數、`stop_allow_s` 是有限的非負數。測試另以真的 `compute_eta`（合成的路線目錄與配速表）證明它的輸出可以直接使用 | AR-2；DD-PLN-3 |
| D-13 | **AR-1 (2) 與 ETA**：來回行程折返點的預設休息不需要累計，所以 ETA 是 `unknown` 時照樣排；`unknown` 只使 AR-2 的走法不排（concern C-9）。預設休息適用（`rest_policy = default` 而沒有騎士的休息）而兩個設定值任一是 `None`：ValueError（CQ-7 應已問過；不以任何值代替）。加油停留的休息（BR-5）與已排的休息都使累計歸零 | AR-1、AR-2；7.11 第 9 項 |
| D-14 | **BR-5**：`refuel_breaks` 與 `arrange_round0` 對每個 RefuelStop 產生一筆 `purpose = refuel`、`refuel_duration_min × 60` 秒的休息，`origin` 相同。RefuelStop 的 `origin = planner` 沒有對應的 BreakArrangement `origin`（SPEC-001 4.1 的列舉沒有 `planner`），ValueError（concern C-4；v1 第一次規劃沒有加油停留，W-PLN-ACQ）。加油停留不得在位置 0 或 n（契約 4；concern C-5） | BR-5；SPEC-001 4.1 |
| D-15 | **不回顯**：錯誤訊息只寫欄位或題號，不寫值；沒有在 `except` 區塊內 raise，沒有例外鏈。`repr` 不含行程描述的任何部分（`source_text`、`free_text_value`、`route_text`、`unresolved_names`、`refuel_requests`、`free_text` 都是 `repr=False`，`PendingPlan`、`Clarification`、`Understood`、`RouteNotResolved` 只顯示計數或代號），也不含座標或軌跡（`ResolvedRoute`、`PaceInputs`、`StationInputs`、`Rule3Context`）。原文只出現在 TX 模板要求引用的地方（U-10～U-12、TX-Q-BDUR、TX-Q-DIR-PLACE、TX-BREAK-ENDPOINT、TX-REFUEL-UNSUPPORTED、TX-CONFLICT、TX-CONFLICT-GPX）與 ConflictNotice 的 `free_text_value` | DD-CON-2；DD-PLN-5；RN-1 |
| D-16 | **複本**：`Understood`、`RouteNotResolved` 的 `route_request`、`conflicts` 與 `Clarification.request` 每次讀取都是新的深複本；`StationInputs` 保存加油站 dict 的深複本，`fresh_stations()` 每次給新的 `list` of `dict`（C-25-1）；`Rule3Context` 深複製全部紀錄；注入的 Evidence 檢查後深複製；`arrange_round0` 不改動輸入 | TL-2、TL-4；C-25-1、C-27-5 的同類 |
| D-17 | **TL-4、TL-5 的證據代號**：`DuskInput` → `EV-DUSK`、`StationInputs` → `EV-STATION`、`RoadEventsInput` → `EV-ROAD`、`Rule3Input` → `EV-FORECAST`（TB-5 中規則 3 的來源；concern C-12）。每一個都必須通過 `plan.validate_evidence`。`check_tool_evidence(data_mode, …)` 在 Snapshot Mode 拒絕 `live_api`（S8）。`Rule3Input` 沒有預設值，`evaluate` 必須是 callable | TL-4、TL-5 |
| D-18 | **PD-IO 中 REPLAN 與 EXPLAIN 的欄位名稱**：RP-7、LM-9 沒有寫定 JSON 的欄位名稱的部分由本 Ticket 命名：`ReplanInput(round_index, trip_type, deadline_label, candidates, checkpoints, breaks, refuel_stops, refuel_duration_min)`、`ReplanCandidate(departure, plan_status, fail_rules, unknown_rules, eta_safe_end)`、`ReplanCheckpoint(checkpoint_id, kind, label, leg, distance_km)`、`ReplanBreak(…, duration_min, changeable)`、`ReplanRefuelStop(checkpoint_id, origin, changeable)`、`ExplainInput(…, deadline_label, trip_type_label)`；`ReplanChange` 依 RP-2（`to_duration_min` 在 `add_break`、`change_break_duration` 時必填 1～600，其他是 `None`）（concern C-7） | RP-2、RP-7、LM-9 |

## 6. BLOCKED-34-1：`planner/__init__.py` 的 PLN-2 匯出

| 項目 | 內容 |
| --- | --- |
| 衝突 | 派工內容與 6.0 允許本 Ticket「只增加匯出」地修改 `planner/__init__.py`。但既有測試 `tests/test_planner_pln1.py::test_e9_ast_pln1_modules_import_only_the_standard_library_and_plan[__init__.py]` 只允許 `__init__.py` 匯入 `moto_copilot.plan`、`moto_copilot.planner.form`、`moto_copilot.planner.guard`（`PLN1_ALLOWED_PROJECT`）。6.0 同時禁止修改既有測試 |
| 證據 | 以該測試自己的 `_imports`、`_violations` 檢查「現在的 `__init__.py`＋`from . import breaks, profile, types, understand`＋`from .understand import interpret`」：回傳 `['moto_copilot.planner.breaks', 'moto_copilot.planner.profile', 'moto_copilot.planner.types', 'moto_copilot.planner.understand', 'moto_copilot.planner.understand.interpret']`，即該測試會失敗。函式內的匯入或 `importlib` 也被同一個 AST 檢查擋下（它走訪整棵樹，且禁止 `importlib`、`__import__`），所以沒有不改既有測試的合規做法 |
| 處置 | **不修改 `__init__.py`**（停止這一部分）。PLN-2 的公開名稱以子模組匯入使用：`moto_copilot.planner.types`、`.profile`、`.understand`、`.breaks`（每個模組都有 `__all__`）。其他部分不受影響，照常完成。`test_the_pln1_package_exports_are_unchanged` 記錄現況 |
| 需要的決定 | **Required authority：Design Authority**。問題：「PLN-2（以及之後的 PLN-3～PLN-6）要把公開名稱加進 `planner/__init__.py`，必須修改 `tests/test_planner_pln1.py` 的 `PLN1_ALLOWED_PROJECT`（或把那項檢查限定為 PLN-1 自己的匯入）。是否授權在某張 Ticket 中修改這一個既有測試？或者裁定 `__init__.py` 的匯出延到 PLN-6（DD-PLN-1『`__init__.py` 只匯出確定性部分的公開名稱』）一次處理？」同類的問題見 C-13（`import moto_copilot.planner` 之後不得載入 `routes`、`pace`、`validator` 的既有檢查，PLN-3 會遇到） |

## 7. E-2：AC 與測試（`tests/test_planner_pln2.py`，全部 PASS；subject `694b2d1`）

| AC／要求 | 測試（括號內是參數化的案例數） | 結果 |
| --- | --- | --- |
| (1) UN-1 每一種不合格 → `invalid_output` | `test_ac1_un1_every_kind_of_code_error_is_invalid_output`（12：起點不在詞彙表、起點是公路、起點是公路的 entry、目的地不在詞彙表、目的地是出發錨點、目的地是 entry、地標帶 entry、entry 不在詞彙表、entry 不屬於該公路、途經點是公路、途經點是出發錨點、途經點不在詞彙表）、`…the_start_anchor_code_without_a_start_anchor…`、`…codes_are_checked_even_with_a_target_gpx` | PASS |
| (1) UN-2 每一種不合格 → `invalid_output` | `test_ac1_un2_every_quote_field_that_is_not_a_substring_is_invalid_output`（7：五個引文欄位各一、空的 `source_text`、空的 `unresolved_names` 項目）、`…the_quote_is_compared_with_the_text_before_nfkc`（全形數字的原文）、`…no_quote_is_possible_without_a_trip_description`；畸形輸出 `test_ac1_a_malformed_output_is_invalid_output`；`test_ac1_a_step_failure_of_understand_is_passed_through`（LM-8） | PASS |
| **R-29-PLN2-1**（UN-2a） | `test_r29_pln2_1_quoting_slash_b_from_a_slash_b_is_invalid_output`（AC 本身：「a/b」中引用「/b」，五個引文欄位都試；「a/b」本身合格）、`…a_quote_with_a_coordinate_pair…`（整段的「924.1234, 120.5678」不是座標對，引用的「24.1234, 120.5678」是）、`…a_quote_with_a_gpx_name…`（`ride.gpẋ` 整段 NFKC 後沒有 `.gpx`，引用的「ride.gpx」有）。三個判斷式是 `plan` 的函式，`understand.py` 直接匯入呼叫（AST 測試與 M02～M04） | PASS |
| **R-33-PLN2-1** | `test_r33_pln2_1_a_zero_width_quote_is_judged_by_the_original_un2a`：「去程​/tmp」通過 GD；引文「​/tmp」以原定義判定（`starts_like_path` 不成立）→ 合格，雖然去掉零寬字元後是路徑開頭；沒有零寬字元的「/tmp」→ `invalid_output`；GD 會擋下的寫法（前面有空白）在 `check_form` 就擋下 | PASS |
| (2) S19 | `test_ac2_s19_every_ref_id_of_the_result_is_in_the_vocabulary_or_the_start_anchor`、`…a_landmark_origin_takes_its_kind_and_name…`、`…the_form_trip_type_wins_and_a_conflict_notice_is_made`（TX-CONFLICT 逐字寫在測試中）、`test_ac2_un3_no_notice_without_the_planners_quote_or_without_a_difference`、`…the_planners_trip_type_is_used_when_the_form_has_none`、`test_ac2_other_conflicts_use_tx_conflict_with_the_field_label`（4） | PASS |
| (3) UN-4、UN-5、UN-7 | UN-4：`test_ac3_un4_a_target_gpx_route_ignores_the_planners_places_and_notes_the_route_text`（TX-CONFLICT-GPX 逐字）、`…with_a_target_gpx_a_break_can_only_be_at_the_turnaround`、`…the_route_text_without_a_target_gpx_makes_no_notice`；UN-5：`test_ac3_un5_not_in_gazetteer_comes_before_every_question`（3）、`…does_not_apply_with_a_target_gpx`；UN-7：`test_ac3_un7_a_refuel_request_is_refuel_unsupported_with_one_message_each`（逐字）；`test_un5_comes_before_un7_in_the_un_order` | PASS |
| (4) S18 | `test_ac4_s18_topics_are_the_five_values_and_options_come_from_the_vocabulary_or_profile`、`test_ac4_cq1_without_a_start_anchor_offers_the_landmarks_only`；每一個 Clarification 都經 `clar()` 檢查主題 ⊆ 五個值；CQ-9：`test_cq9_no_question_goes_on_to_route_resolution` | PASS |
| (5) S46 | `test_ac5_s46_a_waypoint_break_on_a_one_way_trip_is_mapped_to_its_waypoint`、`…with_a_direction_on_a_round_trip`（解讀與對應；`eta_typ` 含休息長度屬 PLN-3） | PASS |
| (5) S47 | `test_ac5_s47_a_turnaround_break_is_mapped_to_the_turnaround`（2：`turnaround` 與目的地的代號） | PASS |
| (5) S48 | `test_ac5_s48_a_break_that_cannot_be_mapped_is_asked_with_the_rule_3_options`（4：其他地標、`null`、任意字串、單向的 `turnaround`；U-10 逐字） | PASS |
| (5) S49 | `test_ac5_s49_no_break_cancels_only_that_break` | PASS |
| (5) S50 | `test_ac5_s50_unknown_trip_type_has_no_turnaround_option` | PASS |
| (5) S52 | `test_ac5_s52_no_break_requests_means_no_question_and_no_keyword_guess`（「不休息」的文字不改變 `rest_policy`，UN-8） | PASS |
| (5) S65、S66、S67 | `test_ac5_s65_a_return_break_is_mapped_to_the_return_waypoint`、`test_ac5_s66_s67_a_round_trip_waypoint_break_without_direction_is_asked_then_mapped`（U-11 逐字；回覆「回程」對到回程的 `waypoint`、`origin = clarification`） | PASS |
| (5) S82、S83 | `test_ac5_s82_rest_policy_none_has_no_rider_profile_break`、`test_ac5_s83_cancelling_every_rider_break_keeps_the_default_breaks` | PASS |
| (5) S85 | `test_ac5_s85_trip_type_and_direction_in_one_round`（同一輪兩題；回覆單向時方向不使用、未答也不擋；回覆來回時使用、未答則 `BreakBlocked`；沒有第二輪）、`…a_planner_direction_is_not_kept_when_the_trip_is_answered_one_way` | PASS |
| (5) CQ-6、CQ-7 | `test_ac5_cq6_…`、`test_ac5_cq7_missing_profile_settings_are_asked_when_the_defaults_may_apply`（答案不寫回 Profile）、`…not_asked_when_a_rider_break_stays_or_rest_policy_is_none` | PASS |
| (6) CQ-8 | `test_ac6_cq8_full_answers`、`…an_unanswered_required_question_is_a_value_error`（5：起點、進入端、行程型態、休息長度、預設間隔）、`…an_answer_outside_its_options_or_range_is_a_value_error`（12）、`…an_answer_to_no_question_is_a_value_error`、`…an_unanswered_break_question_is_break_blocked_with_u12`（U-12 逐字）、`…no_break_in_the_direction_question_cancels_the_break_for_any_trip_type`、`…every_blocked_break_gets_its_own_message`、`…answering_the_turnaround_option`、`test_ac6_the_pending_plan_is_not_changed_by_applying_answers`；S49（「不安排」只取消那一筆）見上 | PASS |
| (7) BR-2（TI-RTE-PLN-2） | `test_ac7_br2_a_waypoint_at_the_start_or_end_is_break_blocked_not_moved`（`after_seg_count` 0 與 n；TX-BREAK-ENDPOINT 逐字）、`…any_endpoint_break_blocks_the_whole_arrangement` | PASS |
| (7) BR-3、BR-1、BR-5 | `test_ac7_br3_two_breaks_on_one_checkpoint_are_merged`（4：長度相加、`origin` 的規則）；BR-1：`…via_k_and_reversed_via_on_the_return_leg`、`…a_catalog_that_does_not_fit_is_an_internal_error`（5）、`…trip_type_mismatch_and_bad_requests_raise`；BR-5：`…one_refuel_break_per_refuel_stop`、`…a_bad_refuel_stop_raises`（5）、`…a_refuel_stop_at_the_start_raises` | PASS |
| (8) S25 | `test_ac8_s25_the_same_inputs_give_the_same_rider_profile_breaks_after_checkpoints` | PASS |
| (8) S41 | `test_ac8_s41_the_turnaround_has_one_default_break_on_a_round_trip`、`…a_rider_break_means_no_default_break`、`…missing_settings_are_a_cq7_question` | PASS |
| (8) S82 | 見 (5) | PASS |
| (8) 累計歸零的三種情形 | `test_ac8_reset_after_placing_a_default_break`、`…reset_at_a_refuel_stop`、`…reset_at_a_checkpoint_that_already_has_a_break`（每一例都寫出沒有歸零時會不同的位置） | PASS |
| (8) ETA 未知時不排 | `test_ac8_eta_unknown_places_no_accumulated_default_break` | PASS |
| (8) 其他 | `…no_checkpoint_before_the_end_places_nothing_and_is_not_an_error`、`…the_first_breakable_checkpoint_in_travel_order_and_never_at_the_start`、`…missing_settings_when_the_defaults_apply_raise`、`…an_eta_that_cannot_be_used_raises`（6）、`…the_output_of_compute_eta_is_accepted`（真的 `pace.compute_eta`）、`…arrange_does_not_change_its_inputs`、`…rider_breaks_that_are_not_from_map_rider_breaks_raise`（5） | PASS |
| (9) E-4 | autouse fixture `no_network_no_llm`（`socket.socket.connect`、`socket.create_connection` 拋例外；假的 `anthropic.Anthropic` 計數，每個測試結束時必須是 0）；`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect` | PASS |
| (9) E-8（ClarificationRequest） | 每一個 Clarification 都經 `clar()`：`plan.validate_plan_response(request) == []`；`interpret` 本身在回傳前也檢查。另 `test_e8_understood_and_arranged_breaks_fit_a_plan_result`：把本 Ticket 產生的 `route_request`、`conflicts`、`breaks` 放進 CON-2 的合成 PlanResult，仍通過 `validate_plan_response`（本 Ticket 不產生 PlanResult） | PASS |
| (9) E-9 | `test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows`（4）、`test_e9_the_import_checker_catches_what_it_must`、`test_e9_python_isolated_import_of_the_package`（E-9 的指令）、`…pln2_modules_load_no_llm_and_no_routing`、`…a_full_interpretation_loads_no_llm`；PLN-1 既有的 E-9 測試也全部通過 | PASS |
| PD-PRO、PD-VOC、PD-IO、PD-INJ、TL-1～TL-5 | `test_pd_pro_…`、`test_pd_voc_…`（2）、`test_question_options_must_be_distinct`、`test_a_break_on_a_landmark_listed_twice_in_via_is_invalid_output`、`test_pd_io_…`（3）、`test_pd_inj_resolved_route_and_pace_inputs`、`test_tl1_…`～`test_tl5_…` | PASS |
| DD-CON-2、E-7、LF | `test_errors_and_reprs_do_not_echo_the_trip_description_or_values`（sentinel；`__cause__`、`__context__` 都是 `None`）、`test_the_route_not_resolved_and_understood_reads_are_copies`、`test_interpret_checks_its_arguments`、`test_e7_wording`（4）、`test_lf_line_endings`（5） | PASS |

`tests/test_planner_pln2.py` 共 176 個測試。

## 8. E-1、E-3～E-9

- **E-1**：full pytest 在 subject `694b2d1` 上 `9182 passed in 137.23s`，沒有 xfail／skip（第 11 節全文）。
- **E-3**：測試資料全部是合成的：「合成山莊」「合成湖」「合成寺」「合成公路」「合成出發錨點」等虛構地名；路線目錄的檢查點沒有座標，唯一的座標是 `test_ac8_the_output_of_compute_eta_is_accepted` 的 `end_lat`／`end_lon` = 0.0 與 TL 測試中 0.1～0.654321 的虛構值；合成的配速表（`research-01`、`T001`）、合成的 Evidence（取自 CON-2 的輔助函式）。diff 中沒有真實軌跡、住家附近的座標或私人位置。
- **E-4**：見第 7 節；整個測試模組沒有網路，沒有建立 `anthropic.Anthropic`（計數一直是 0）。
- **E-5**：

```text
$ git diff --stat 8abe966..694b2d1
 .../records/run/run-20261120-oc1-run4.md           |    3 +-
 src/moto_copilot/planner/breaks.py                 |  341 +++++
 src/moto_copilot/planner/profile.py                |  223 +++
 src/moto_copilot/planner/types.py                  |  884 +++++++++++
 src/moto_copilot/planner/understand.py             |  560 +++++++
 tests/test_planner_pln2.py                         | 1534 ++++++++++++++++++++
 6 files changed, 3544 insertions(+), 1 deletion(-)
$ git diff --name-only 8abe966..694b2d1 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite
（空）
```

  run record 的那一行是 Orchestrator 的 record-only commit `7e68f73`，不是本 Executor 的變更。對「不得修改」的路徑（`plan`、`validator`、`sources`、`routes`、`routing`、`planner/guard.py`、`form.py`、`__init__.py`、`experiments`、`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`prototype`、`pyproject.toml`、`app`、`tests/conftest.py`）以 `git diff --name-only` 檢查，只有那一個 run record；`--diff-filter=M` 沒有任何既有的程式或測試檔。
- **E-6**：第 9 節。
- **E-7**：四個新模組以 CON-1 AC(7) 的禁用詞清單（`test_plan_con1._wording_violations`）與 `test_e7_wording` 另列的英文詞組清單檢查，沒有違反；本 worklog 不把 mock 或合成的結果寫成 LLM 的表現、AB-1／AB-9 的實際執行或 E2 的結果。
- **E-8**：第 7 節。
- **E-9**：第 7 節。

## 9. E-6：H-4 self-verification（`decision-20261117-high-risk-categories.md` 判定 3.4 第 5 項）

這是 Executor 的 self-verification，不是 audit。

| 檢查 | 證據 |
| --- | --- |
| Planner 產生的每一筆休息需求都有去處：對應、追問、騎士自己取消、或 `BreakBlocked`；沒有任何路徑默默省略 | `interpret`：每一筆都成為 `_Draft`，對應不到就有 CQ-4；沒有題目時每一筆都已對應。`apply_answers`：只有「不安排這段休息」會跳過；其他對應不到的都進 `blocked`。M18（把 `blocked.append` 換成 `continue`）被 KILLED |
| 休息不被搬到相鄰的檢查點 | BR-2：對到 0 或 n 就整個 `BreakBlocked`。M23 被 KILLED；`test_ac7_br2_…not_moved` |
| 合併不縮短 | BR-3 相加。M24（取最大值）被 KILLED |
| 方向不由主程式預設 | 來回行程的途經點沒有方向就追問；未答就 `BreakBlocked`。M16、M22、M19 被 KILLED |
| 騎士的休息存在時不套用預設休息；取消全部之後預設休息照常 | AR-1；M28、M29 被 KILLED；S83 |
| 預設休息的設定缺少時不以值代替 | CQ-7 追問；`arrange_round0` 在設定缺少而預設休息適用時 ValueError。`test_ac8_missing_settings_when_the_defaults_apply_raise` |
| 缺漏與失敗的每一條路徑 | ETA `unknown` → AR-2 不排（M32 被 KILLED）；ETA 不可用 → ValueError（6 例）；路線目錄與請求不符 → `BreakArrangementError`（5 例）；畸形的 Planner 輸出 → `invalid_output`；畸形的答案 → ValueError；畸形的注入輸入 → TypeError／ValueError |
| 計畫狀態與規則結果不能被 Planner 改寫 | 本 Ticket 不產生狀態或規則結果；Planner 的輸出只經 UN-1～UN-8 的固定規則讀取，所有地點的 `kind`、`name` 都由主程式填入，所有文字都是固定模板 |

H-1：不涉及（沒有憑證、端點或付費呼叫）。H-2：不涉及新的私有資料處理（引文只來自已通過 GD 的行程描述；UN-2a 再擋座標、GPX 名稱與路徑；型別的 `repr` 不含座標）；最終 diff 沒有超出開始時標示的類別。H-3：本 worklog 的陳述都對應到實際執行的測試；未執行的寫在第 13 節。

## 10. Mutation checks（暫時性；self-verification，不是 audit）

腳本在 scratchpad（不在交付內）。每一項把一個檔中恰好出現一次的字串換掉，執行 `pytest -q -x tests/test_planner_pln2.py`，再以原始位元組還原；結束後 `git status --short` 只有原本未追蹤的 zip。第一輪：M19 存活（Planner 給了方向、之後回覆單向時沒有測試），補上 `test_ac5_s85_a_planner_direction_is_not_kept_when_the_trip_is_answered_one_way`；M51 原本只輸出 `_drafts` 的 `repr`（`source_text` 已是 `repr=False`，等價 mutant），改成直接輸出 `source_text`。對最終程式重跑：

| # | Mutation | 結果（第一個失敗的測試） |
| --- | --- | --- |
| M01 | UN-2 不檢查子字串 | KILLED `…not_a_substring…[source_text]` |
| M02 | UN-2a 不檢查座標對 | KILLED `test_r29_pln2_1_a_quote_with_a_coordinate_pair…` |
| M03 | UN-2a 不檢查 `.gpx` | KILLED `test_r29_pln2_1_a_quote_with_a_gpx_name…` |
| M04 | UN-2a 不檢查路徑 | KILLED `test_r29_pln2_1_quoting_slash_b…` |
| M05 | 允許空的引文 | KILLED `…[empty-quote]` |
| M06 | 起點可以是公路 | KILLED `…[origin-is-a-road]` |
| M07 | 不檢查 entry | KILLED `…[entry-not-in-the-vocabulary]` |
| M08 | 途經點可以是公路 | KILLED `…[via-is-a-road]` |
| M09 | Planner 的行程型態優先 | KILLED `test_ac2_s19_the_form_trip_type_wins…` |
| M10 | `trip_type` 的 ConflictNotice 一律產生 | KILLED `test_ac2_un3_no_notice…` |
| M11 | GPX 時仍用 Planner 的地點 | KILLED `test_ac3_un4_a_target_gpx_route…` |
| M12 | 拿掉 UN-5 | KILLED `test_ac3_un5_…[unresolved-name]` |
| M13 | 拿掉 UN-7 | KILLED `test_ac3_un7_…` |
| M14 | 一律提供「折返點」 | KILLED `test_ac3_un4_with_a_target_gpx…` |
| M15 | 目的地不轉成 `turnaround` | KILLED `test_ac5_s47_…[LM-B]` |
| M16 | 不問方向 | KILLED `test_ac4_s18_…` |
| M17 | CQ-7 不看「可能套用」 | KILLED `test_ac5_cq7_not_asked…` |
| M18 | 排不進去的休息默默省略（H-4） | KILLED `test_ac5_s85_trip_type_and_direction_in_one_round` |
| M19 | 單向時保留方向 | KILLED `test_ac5_s85_a_planner_direction_is_not_kept…` |
| M20 | `origin` 一律 `free_text` | KILLED `test_ac5_s66_s67_…` |
| M21 | 必答題可以不答 | KILLED `…unanswered_required…[0]` |
| M22 | 方向題的「不安排」無效 | KILLED `…no_break_in_the_direction_question…` |
| M23 | 拿掉 BR-2 | KILLED `test_ac7_br2_…not_moved` |
| M24 | BR-3 取最大值 | KILLED `test_ac7_br3_…[origins0-free_text]` |
| M25 | BR-3 不看 `origin` | KILLED `test_ac7_br3_…[origins1-free_text]` |
| M26 | 回程不倒序 | KILLED `test_ac7_br1_via_k_and_reversed…` |
| M27 | 不檢查 `waypoint` 數目 | KILLED `…[layout0-round_trip-waypoint_count]` |
| M28 | 有騎士的休息仍套用預設 | KILLED `test_ac8_s41_a_rider_break…` |
| M29 | 不排折返點的預設休息 | KILLED `test_ac5_s83_…` |
| M30 | 已有休息的檢查點不歸零 | KILLED `test_ac8_reset_at_a_refuel_stop` |
| M31 | 排了預設休息之後不歸零 | KILLED `test_ac8_reset_after_placing…` |
| M32 | ETA 未知時仍累計 | KILLED `test_ac8_eta_unknown…` |
| M33 | 起點與終點也可以排 | KILLED `test_ac7_br5_a_refuel_stop_at_the_start_raises` |
| M34 | `≥` 換成 `＞` | KILLED `test_ac8_reset_after_placing…` |
| M35 | 加油休息以分鐘當秒 | KILLED `test_ac7_br5_one_refuel_break…` |
| M36 | 接受 `planner` 的加油停留 | KILLED `…bad_refuel_stop_raises[stops2]` |
| M37 | 接受含休息的 ETA | KILLED `…eta_that_cannot_be_used_raises[breaks]` |
| M38 | TL-3 沒有來源時仍接受事件 | KILLED `test_tl3_…` |
| M39 | TL-1 暮光終與未知類別可以並存 | KILLED `test_tl1_…` |
| M40 | 不檢查 Evidence 的代號 | KILLED `test_tl1_…` |
| M41 | Snapshot Mode 接受 `live_api` | KILLED `test_tl5_…` |
| M42 | `ResolvedRoute` 的 `repr` 輸出快照 | KILLED `test_pd_inj_…` |
| M43 | 不再檢查形狀 | KILLED `test_ac1_a_malformed_output…` |
| M44 | `reserve_pct = 100` 合格 | KILLED `test_pd_pro_…` |
| M45 | 不檢查 entry 代號的唯一 | KILLED `test_pd_voc_place_options…` |
| M46 | 不檢查出發錨點與詞彙表的代號重複 | KILLED `test_pd_voc_the_start_anchor…` |
| M47 | 不要求通過 `check_form` | KILLED `test_errors_and_reprs…` |
| M48 | 任何 `StepFailure` 都原樣傳回 | KILLED `test_ac1_a_step_failure…` |
| M49 | 不檢查選項互不相同 | KILLED `test_question_options_must_be_distinct` |
| M50 | 途經點重複時不判為不合格 | KILLED `test_a_break_on_a_landmark_listed_twice…` |
| M51 | `PendingPlan` 的 `repr` 輸出 `source_text` | KILLED `test_errors_and_reprs…` |
| M52 | `StationInputs` 共用呼叫者的 dict | KILLED `test_tl2_…` |

**52／52 KILLED。** Mutation 只說明這些改動會被測試抓到，不代表測試涵蓋所有可能的錯誤。

## 11. E-1：full pytest（subject `694b2d1`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

```text
$ .venv/Scripts/python.exe -m pytest -q
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 25%]
........................................................................ [ 26%]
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
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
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
........................................................................ [ 58%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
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
........................................................................ [ 83%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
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
........................................................................ [ 98%]
........................................................................ [ 99%]
......................................                                   [100%]
9182 passed in 137.23s (0:02:17)
```

## 12. Concerns

都不阻擋本 Ticket 其他部分的完成；BLOCKED-34-1 見第 6 節。

| ID | 內容 | 本 Ticket 的處置 | Owner |
| --- | --- | --- | --- |
| BLOCKED-34-1 | `planner/__init__.py` 的匯出與既有的 PLN-1 AST 測試衝突（第 6 節） | 不修改 `__init__.py` | **Design Authority**（授權修改既有測試或裁定延後）；Orchestrator 傳遞 |
| C-1 | UN-5 與 UN-7 同時成立時回傳哪一個，契約沒有寫 | 依 UN 的編號回傳 UN-5（`RouteNotResolved`）；兩者都不產生計畫、都不省略騎士的約束。`test_un5_comes_before_un7_in_the_un_order` 固定現況 | Design Authority（確認或改定） |
| C-2 | 同一個地標在 `via` 中出現兩次以上而休息指向它：BR-1 沒有唯一的檢查點，契約沒有寫 | 判為 `invalid_output`（fail closed；不猜第幾個）。沒有休息指向它時照常 | Design Authority |
| C-3 | 追問的選項字串相同（詞彙表兩個地標同名、或名稱等於「折返點」「不安排這段休息」等固定選項）時，CQ-8 無法以字串分辨答案 | 建立題目時 ValueError（不產生無法作答的追問）。PLN-6 的入口需要決定如何呈現這個 ValueError | Design Authority；G-KB（詞彙表名稱的唯一性，與 R-33-KB-1 同屬詞彙表的規則）；PLN-6 的 Executor |
| C-4 | BR-5「`origin` 與該 RefuelStop 相同」，但 BreakArrangement 的 `origin` 列舉沒有 `planner`（SPEC-001 4.1）| `origin = planner` 的加油停留 ValueError；v1 第一次規劃沒有加油停留，所以目前不會發生 | Design Authority（W-PLN-ACQ 的 derivation） |
| C-5 | 位置 0 或 n 的 `fuel_station` 若成為加油停留，它的休息違反契約 4；RP-3 的 `add_refuel` 沒有排除起點與終點的加油站 | `refuel_breaks`／`arrange_round0` ValueError | PLN-4 的 Executor（RP-3 的合法性）；需要時 Design Authority |
| C-6 | UN-5 在目的地是 `null`、`unresolved_names` 是空的時，`not_in_gazetteer` 的 `{unresolved}` 會是空字串（「「」不在…」） | `RouteNotResolved.unresolved` 如實是空的 tuple，不補字 | PLN-6 的 Executor（AS-8）；Design Authority（文字） |
| C-7 | PD-IO 的 REPLAN、EXPLAIN 型別中，RP-7、LM-9 沒有寫定名稱的欄位由本 Ticket 命名（D-18）；PLN-4、PLN-5 若需要不同的欄位，必須修改 `types.py`，那不在它們的範圍 | 依 RP-7、LM-9 的內容命名，形狀有測試 | Orchestrator（派 PLN-4、PLN-5 時帶入）；需要修改時 Design Authority |
| C-8 | UN-3：表單沒有行程型態、或兩者相同時，Planner 的 `trip_type` 衝突條目不產生 ConflictNotice（D-6） | 照 UN-3「表單與 Planner 不同時」的字面 | Design Authority（確認） |
| C-9 | AR-1 (2) 折返點的預設休息在 ETA `unknown` 時照樣排（D-13） | 照 AR-1 把 (2) 與 (3) 分開的寫法；ETA 未知時沒有計畫時間，影響只在 `adopted_conditions.breaks` | Design Authority（確認） |
| C-10 | CQ-8「CQ-4 或 CQ-5 沒有回答 → `BreakBlocked`」：本 Ticket 讀成「需要而沒有回答」；回覆單向時 CQ-5 未答不擋（題目文字寫「選擇來回時才需要回答」，S85） | 見 D-10；S85 的測試固定現況 | Design Authority（確認） |
| C-11 | CQ-8 的字面：CQ-6 未答一律 ValueError，即使同一筆休息在 CQ-4／CQ-5 選了「不安排」 | 照字面 | G-APP（介面仍要讓騎士回答，或由 DA 改定）；Design Authority |
| C-12 | `Rule3Input.evidence` 的代號取 `EV-FORECAST`（TB-5 中規則 3 的來源） | D-17 | Design Authority（W-VAL-R3） |
| C-13 | 既有的 `test_planner_pln1.py::test_e9_python_isolated_bare_import` 要求 `import moto_copilot.planner` 之後沒有 `routing`、`routes`、`pace`、`validator`、`sources`；PLN-3 的 `evaluate.py` 要用這些套件，若由 `__init__.py` 匯入就會與它衝突（與 BLOCKED-34-1 同類） | 本 Ticket 以函式內匯入避開（D-2） | Orchestrator（派 PLN-3 時帶入）；Design Authority |
| C-14 | `ResolvedRoute` 另外核對 `snapshot["snapshot_id"] == route.snapshot_id`（PD-INJ 的「`snapshot` 是 `SnapshotStore.load(route.snapshot_id)` 的內容」） | fail closed 的形狀檢查 | 供 reviewer 知悉 |
| C-15 | `apply_answers` 的題號是 0 起算的位置 | 寫在 docstring | G-APP |

## 13. NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NR-34-LIVE | 真實的 LLM、HTTP／API、正式 E1 Lite／E2、費用與模型的表現 | **acceptor**（RB-3、RB-4、正式實驗的指示）。NOT RUN；本 Ticket 的 Planner 輸出全部寫在測試中 |
| NV-34-REAL | 在真實的行程描述、詞彙表、路線與私有資料上的行為 | **acceptor**（RB-7）；詞彙表的內容屬 G-KB。NOT VERIFIED |
| NV-34-INTEGRATION | PLN-3 的 ETA 接線、PLN-4 的重新規劃、PLN-5 的 LM-9 解析、PLN-6 的入口與 PlanResult（AS-7 的 `validate_plan_response`） | 之後各 Ticket 的 Executor；SPEC-PLN 的 SIA。NOT VERIFIED |
| NV-34-ISSUE | GitHub Issue #34 的遠端現況（沒有連網） | Orchestrator；沿用 scratchpad 原文的 hash |
| NV-34-ALL | 「所有輸入」的全稱宣稱 | 不宣稱；只限於第 7、10 節實際測過的案例 |

## 14. 交付與 remaining work

- 實作 commit：**`694b2d1`**（本機，沒有 push）。本 worklog 在另一個 record-only commit。
- Remaining：BLOCKED-34-1 的 DA 決定；第 12 節各 concern 的 owner 處置；independent audit（由 Orchestrator 依 Bindings 第 3.7 節派工）；Ticket closure（Orchestrator，orch-default §7）。

## 15. 續派：DA 對 BLOCKED-34-1、C-13 的裁決（R-34-1、R-34-2）與 CL-PLN-11 的測試

本節是 Orchestrator 續派（run record 事件 62，commit `8eda5c4`）後的追加。上文各節不改；與上文不同的地方以本節為準。

### 15.1 依據

- `docs/governance/records/decisions/decision-20261121-issue34-qda.md`（commit `596474e`，SHA-256 `d758f4d0c688ed24efc06848976b2bbe44522f6bd6180f1536883187a8bd1eec`，本 Executor 以 `sha256sum` 計算），與 `derivation-spec-pln.md` §13 新增的 **CL-PLN-10**、**CL-PLN-11**（同一 commit）。
- CL-PLN-10：`planner/__init__.py` 維持 PLN-1 的內容，PLN-2～PLN-6 都不修改它；§6.0「只增加匯出」的許可撤回；公開名稱由各子模組的 `__all__` 提供；對外的入口是 `moto_copilot.planner.run`（PLN-6）；`import moto_copilot.planner` 只載入 `form`、`guard` 與 `plan` 是永久的不變條件。
- CL-PLN-11：取代 §6.0 E-9 的第二句；每張 Ticket 對自己新增的模組以 AST 與 `python -I -c "import moto_copilot.planner.<module>"` 證明隔離。
- 第一次續派時，本 Executor 回報現有的 E-9 測試沒有逐模組的子行程，禁止清單也缺 `openai`、`experiments`、`httpx`、`requests`、`urllib3`、`aiohttp`（當時沒有修改任何檔，也沒有 commit）。Orchestrator 採選項 (a)：`tests/test_planner_pln2.py` 是 #34 自己新增、尚未審查的檔，不屬於 §6.0 的「既有測試」；在其中補一個符合 CL-PLN-11 的測試屬於契約內的實作方式。

### 15.2 BLOCKED-34-1 與 C-13 的處置

| 項目 | 處置 |
| --- | --- |
| BLOCKED-34-1（第 6 節） | **由 CL-PLN-10 解決**（R-34-1）。`planner/__init__.py` 不修改，它現在的內容就是最終形態；`test_the_pln1_package_exports_are_unchanged` 保留，它記錄這個不變條件。PLN-2 的公開名稱以 `moto_copilot.planner.types`、`.profile`、`.understand`、`.breaks` 的 `__all__` 提供。不再 BLOCKED |
| C-13（第 12 節） | **由 CL-PLN-10 解決**。`import moto_copilot.planner` 只載入 `form`、`guard`、`plan`，PLN-1 的 `RUNTIME_FORBIDDEN` 與兩個 `python -I` 測試照原樣成立；`tests/test_planner_pln1.py` 沒有修改，DA 不授權任何例外 |
| 本 Ticket 的狀態 | **`DONE_WITH_CONCERNS`**（不再有 BLOCKED 的部分）。第 12 節其他 concerns（C-1～C-12、C-14、C-15）不變；C-7 依 R-34-PLN45-1 由之後的 Ticket 沿用本 Ticket 的定義 |

### 15.3 CL-PLN-11 的測試（commit `70f22ef`，只改 `tests/test_planner_pln2.py`，新增 29 行，沒有刪改任何既有案例，程式沒有變更）

新增 `test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation`，以 `PLN2_FILES` 參數化，四個新模組各一次。每一次在新的子行程中執行 `python -I -c` 的程式：套件沒有安裝，`-I` 也不把腳本目錄與目前目錄放進 `sys.path`，所以子行程先 `sys.path.insert(0, <repo>/src)`，再 `import moto_copilot.planner.<module>`，然後回報 `sys.flags.isolated` 與 `sys.modules`。斷言：

- `sys.flags.isolated == 1`；`moto_copilot.planner.<module>` 已載入；
- CL-PLN-11 的禁止清單都不在 `sys.modules` 中（含子模組）：`anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`urllib.request`、`http.client`、`socket`、`ssl`、`experiments`、`moto_copilot.planner.llm`；
- PLN-2 的模組在匯入時不使用、也就不該載入的 `moto_copilot.routing`、`routes`、`pace`、`validator`、`sources`（`types.ResolvedRoute` 只在建立時於函式內匯入 `routing.AdoptedRoute`，D-2）。

### 15.4 CL-PLN-11 的符合表

| 新模組 | 第 1 點（AST） | 第 2 點（逐模組的 `python -I -c "import moto_copilot.planner.<module>"`） |
| --- | --- | --- |
| `types.py` | `test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows[types.py]` | `test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation[types]` |
| `profile.py` | `test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows[profile.py]` | `test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation[profile]` |
| `understand.py` | `test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows[understand.py]` | `test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation[understand]` |
| `breaks.py` | `test_e9_ast_pln2_modules_import_only_what_dd_pln_3_allows[breaks.py]` | `test_e9_cl_pln_11_each_new_module_imports_alone_in_isolation[breaks]` |

第 1 點：AST 測試拒絕 `moto_copilot.plan`、`planner.form`、`guard`、`profile`、`types`、`understand` 與 `routing.AdoptedRoute`／`RouteFailure` 以外的專案模組、任何非標準函式庫（因此含 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`）、`http`、`urllib`、`socket`、`ssl`、`logging`、`os`、`planner.llm`，以及 `open`、`print`、`.write*`、`.environ`、`getenv`；`test_e9_the_import_checker_catches_what_it_must` 證明檢查器本身會抓到這些。第 4 點（共通）：PLN-1、PLN-2 既有的 E-9 測試都沒有修改，全部通過（15.6）。第 3 點只適用 PLN-5。

### 15.5 敏感度檢查（暫時性；self-verification，不是 audit）

每一項在受測模組的 `from __future__ import annotations` 之後插入一行匯入，只執行新測試的那一個參數，再以原始位元組還原，並以 SHA-256 核對還原：

| 受測模組 | 插入的匯入 | 新測試 | 失敗的斷言 | 還原後 SHA-256（＝ HEAD 的 blob） |
| --- | --- | --- | --- | --- |
| `types.py` | `import socket` | FAILED | `('types', 'socket')` | `7c9528a94f4c981fccb36fb1f6e0d613adcdb236273732aff1164484db84b7c3` |
| `profile.py` | `import ssl` | FAILED | `('profile', 'socket')`（`ssl` 先載入 `socket`；清單依序檢查） | `f77e2fb9688f5db093d53ab7b302e092697525a4af67681dd0ded5a403ccb423` |
| `understand.py` | `import http.client` | FAILED | `('understand', 'http.client')` | `b1fbc2f4c627f02a50d9d262152c691a25b9272254f71cc8aa4f9865eb59d054` |
| `breaks.py` | `import urllib.request` | FAILED | `('breaks', 'urllib.request')` | `caddb2ae7cd49a983252ac96697eeb077803a30ec2502fb73eb4897a9f4d1e5f` |
| `breaks.py` | `from .. import routes` | FAILED | `('breaks', 'moto_copilot.routing')`（`routes` 會載入 `routing`） | 同上 |
| `profile.py` | `import experiments` | FAILED | 子行程的 `ModuleNotFoundError`（`CalledProcessError`）：`-I` 之下 `experiments` 不在 `sys.path`，匯入本身失敗，所以是以「子行程失敗」被抓到，而不是以清單的成員檢查 | 同 `profile.py` 上列 |
| `understand.py` | `import anthropic` | FAILED | `('understand', 'anthropic')` | 同 `understand.py` 上列 |

7／7 被新測試抓到。每一項還原後的 SHA-256 都等於 `git show HEAD:<path> | sha256sum`；結束後 `git status --short` 只有原本未追蹤的 zip。第一次執行時腳本以相對路徑呼叫直譯器而在 Windows 上啟動失敗（還沒執行任何一項；`finally` 已還原，`git status` 確認原始碼沒有變更），改用 `sys.executable` 後重跑，上表是重跑的結果。

### 15.6 E-1：full pytest（subject `70f22ef`；工作目錄除了未追蹤的 `docs/review/ui-delta-review-20261120.zip` 之外乾淨）

`tests/test_planner_pln2.py` 現在有 180 個測試（176＋新測試的 4 個參數）；`tests/test_planner_pln1.py` 與 `tests/test_planner_pln2.py` 合跑 `783 passed`。

```text
$ .venv/Scripts/python.exe -m pytest -q
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 25%]
........................................................................ [ 26%]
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
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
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
........................................................................ [ 58%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 68%]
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
........................................................................ [ 83%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 90%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..........................................                               [100%]
9186 passed in 140.89s (0:02:20)
```

### 15.7 交給之後 Ticket 的要求（decision record 第 3.2 節原文的摘要；以原文為準）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-34-PLN-1 | PLN-3～PLN-6 | 不修改 `planner/__init__.py` 與 `tests/test_planner_pln1.py`、`tests/test_planner_pln2.py`；新模組的公開名稱以 `__all__` 在各自的子模組提供；E-9 依 CL-PLN-11 |
| R-34-PLN6-1 | PLN-6 | `moto_copilot.planner.run` 是對外的入口：`start_plan`、`continue_plan`、`Outcome` 的各型別（RN-1、CL-PLN-2 的 `PreparationFailed`）都在 `run` 的 `__all__`；整合測試從 `moto_copilot.planner.run` 匯入，不從 package 匯入 |
| R-34-PLN45-1 | PLN-4、PLN-5 | REPLAN、EXPLAIN 的輸入輸出型別一律使用 PLN-2 在 `planner/types.py` 定義的名稱與欄位（D-18 的 `ReplanInput`、`ReplanCandidate`、`ReplanCheckpoint`、`ReplanBreak`、`ReplanRefuelStop`、`ReplanChange`、`ExplainInput`），不另定一份；若 #34 的 R1 對這些欄位名稱有 finding，以其處置為準 |

### 15.8 交付與 remaining work

- Commits（本機，沒有 push）：實作 `694b2d1`；worklog `5cf5c91`；CL-PLN-11 的測試 **`70f22ef`**；本節在另一個 record-only commit。受審的程式 subject 是 `70f22ef`。
- Binding：自我觀測見第 2 節的方法；派工者在採用 return 前依 Bindings 第 3.6 節全程核對 agentId `a9294f0e14b36be5f`。
- Remaining：第 12 節 concerns 的 owner 處置；independent audit（Orchestrator 依 Bindings 第 3.7 節派工）；Ticket closure（Orchestrator，orch-default §7）。

## 16. Targeted correction：R1-34-01～R1-34-03、N-34-01 與 DA 的 R-34-3～R-34-10（cycle 1，R1 之後）

本節是 Orchestrator 續派後的追加（R-34-10）。上文各節不改；與上文不同的地方以本節為準。

### 16.1 依據

| 項目 | 內容 |
| --- | --- |
| R1 | `docs/governance/records/audit/issue-34-c1-r1.md`（Codex，`primary_reviewer`；commit `2f6be3b`，SHA-256 `85a5e99894fa8a8dc7362fdd1e4e31e6e6be37e617a1bf0fa1126d8313f7580e`，本 Executor 以 `sha256sum` 計算）。Subject `050f1e0`。**Verdict: BLOCKING**：R1-34-01（High）、R1-34-02（Medium）、R1-34-03（Medium）；N-34-01（Low，non-blocking）；§7 的 C-1～C-15 處置與 QDA-34-01～05 |
| DA | `docs/governance/records/decisions/decision-20261121-issue34-r1-qda.md`（commit `2673206`，SHA-256 `977df81dae208fa3243697c1c8d4e97c6039fa51d1f7a6d246d344c092b19b0f`），與 `derivation-spec-pln.md` §13 的 **CL-PLN-12**（`turnaround` 是保留代號；答案保留類別）、**CL-PLN-13**（(1) UN 的順序；(2) 重複的 `via` 是 `invalid_output`；(3) 名稱的唯一性與 `check_vocabulary_for_profile`；(4) AC(8) 只限制 AR-2）、**CL-PLN-14**（`repr` 不含未經驗證或可能取自行程描述的字串）；要求 R-34-3～R-34-10 |
| 修改 commit | **`8312b94`**（只改 `planner/types.py`、`profile.py`、`understand.py`、`breaks.py` 與 `tests/test_planner_pln2.py`；R-34-9）。`planner/__init__.py`、PLN-1 的測試、其他既有測試、`plan/` 等都沒有修改；FM-6 不觸及 |

### 16.2 Findings 的修正

| Finding／要求 | 修正 | 檔 |
| --- | --- | --- |
| **R1-34-01**（High；R-34-4） | 追問的答案原本是 `(類別, 值)`，`apply_answers` 只取值，`map_rider_breaks` 再以 `place == 'turnaround'` 判斷折返點。現在類別一路保留：`BreakRequest` 增加必填的 `place_kind`（`via` 或 `turnaround`），`interpret` 在不需追問時依對應的結果填入，`apply_answers` 直接用答案的類別；`map_rider_breaks` 只依 `place_kind` 對應（`via` → 該方向的 `waypoint`，`turnaround` → 折返點）。`place_kind` 與 `place` 不一致時：`BreakRequest` 建立時 ValueError（`place == 'turnaround'` 若且唯若 `place_kind == 'turnaround'`）；`map_rider_breaks` 遇到被改壞的物件（類別與代號不符、`via` 的代號不在 `route_request.via`、沒有類別）時以固定訊息 ValueError，不改排到別的檢查點 | `types.py`、`understand.py`、`breaks.py` |
| **R-34-3**（CL-PLN-12） | `profile.RESERVED_REF_ID = "turnaround"`。`PlaceOption` 的 `ref_id` 與每個 `entries` 代號等於它時 ValueError（固定訊息，不回顯值；逐字比較，`Turnaround` 合法）。`PlaceVocabulary`、`RiderProfile.start_anchor` 與 `check_vocabulary_for_profile` 都以 `PlaceOption` 的欄位重新建立一次再檢查，所以建立之後以 `object.__setattr__` 改成 `turnaround` 的物件也被拒絕。`understand.TURNAROUND` 就是這個常數。R1 的 P-6 資料（`PlaceOption('turnaround', 'landmark', 'Synthetic waypoint')`）在建立時就被拒絕 | `profile.py` |
| **R-34-5**（CL-PLN-13 (2)） | `via` 中有重複的代號時，UN-1 判為不合格（`invalid_output`），不論有沒有休息、休息是否指向它；原本的「休息指向重複的地標才 `invalid_output`」與「要問選項時 ValueError」兩條路徑都由這一條取代。`map_rider_breaks` 遇到重複的 `via` 也以固定訊息 ValueError | `understand.py`、`breaks.py` |
| **R-34-6**（CL-PLN-13 (3)） | `PlaceVocabulary` 建立時：地點名稱（地標與公路）互不相同；每條公路的入口名稱在該公路內互不相同；地點名稱與入口名稱都不等於 `FIXED_OPTION_TEXTS`（`TX_OPT_TURNAROUND`、`TX_OPT_NO_BREAK`、`TX_OPT_OUTBOUND`、`TX_OPT_RETURN`、`TX_OPT_ONE`、`TX_OPT_ROUND`）；逐字比較。新增公開的 `check_vocabulary_for_profile(vocabulary, profile)`（`profile.__all__`）：再檢查一次詞彙表（含建立之後被改動的偵測），以及出發錨點的種類、代號（不是保留代號、不與詞彙表的代號相同）、名稱（不等於任何地點名稱、不等於固定選項）；不合格是 TypeError／ValueError（設定錯誤，不是 `Outcome`）。`interpret` 在參數型別檢查之後**最先**呼叫它（取代原本只比對代號的檢查）。`_question` 的「選項互不相同」保留為內部斷言 | `profile.py`、`understand.py` |
| **R1-34-02**、**R-34-7**（CL-PLN-14） | PD-IO 的全部型別（`UnderstandForm`、`UnderstandInput`、`PlaceChoice`、`DestinationChoice`、`PlannerBreakRequest`、`PlannerConflict`、`UnderstandOutput`、`ReplanCandidate`、`ReplanCheckpoint`、`ReplanBreak`、`ReplanRefuelStop`、`ReplanInput`、`ReplanChange`、`ReplanOutput`、`ExplainInput`、`ExplainOutput`）、注入的輸入（`DuskInput`、`StationInputs`、`RoadEventsInput`、`Rule3Input`）與中間資料（`BreakRequest`、`RefuelUnsupported`、`BreakBlocked`、`understand._Draft`、`_Question`）改用固定的摘要 `repr`（`types._summary`）：只顯示已驗證的列舉、旗標與計數，不顯示任何代號、名稱、引文、標籤或時間字串。`StepFailure`、`RuleCode`（只有列舉）維持原樣；`ResolvedRoute`、`PaceInputs`、`Rule3Context`、`PendingPlan`、`Clarification`、`Understood`、`RouteNotResolved` 原本就是固定摘要 | `types.py`、`understand.py` |
| **R1-34-03** | `test_lf_line_endings` 改為檢查 Git 中提交的位元組，目的不變（提交的檔案是 LF），也沒有刪除：已追蹤的檔案，`git ls-files --eol` 的索引必須是 `i/lf`，`git show :<path>` 的 blob 不得有 CR；工作目錄只允許 checkout 加上的 CRLF（不得有單獨的 CR）。尚未追蹤的檔案以工作目錄的位元組檢查（那就是 `git add` 會收的內容），不跳過；其他 Git 錯誤一律使測試失敗。參數改為 repo 相對路徑（四個模組與測試檔） | `tests/test_planner_pln2.py` |
| **N-34-01** | `interpret` 重建 `StepFailure` 時另捕捉 `AttributeError`：缺 `step` 或 `reason` 的 `StepFailure` 回到 `invalid_output` | `understand.py` |
| 其他 | 去掉 `types.py`、`breaks.py` 檔尾多餘的空行（R1 G-9 的 `git diff --check`）；`types.py` 不再匯入沒有使用的 `check_ref_id` | `types.py`、`breaks.py` |

### 16.3 R-34-8 的測試（`tests/test_planner_pln2.py`；全部 PASS，subject `8312b94`）

| 項目 | 測試 |
| --- | --- |
| (i) R1 P-6 的資料在建構時被拒絕 | `test_r34_3_the_r1_p6_vocabulary_is_refused_when_it_is_built`（地標代號、公路入口代號、建立後改動的選項；`Turnaround` 合法；訊息不含名稱、沒有例外鏈） |
| (ii) 正常流程選途經點 → 該方向的 `waypoint`；選「折返點」→ `turnaround` | `test_r34_4_the_chosen_place_keeps_its_category_to_the_checkpoint`（4：來回去程 → CP03、來回回程 → CP05、折返點 → CP04、單向 → CP03；都由正常的 constructor → `interpret` → `apply_answers` → `map_rider_breaks`，並核對檢查點的 `kind`）；`test_r34_4_a_category_that_does_not_fit_its_place_is_an_internal_error_not_a_move`（建立時的不一致、被改壞的類別或代號都是固定訊息的 ValueError，訊息不含代號、沒有例外鏈，不會排到別的檢查點） |
| (iii) 出發錨點代號是 `turnaround` | `test_r34_3_a_start_anchor_coded_turnaround_is_refused`（`PlaceOption`、`RiderProfile`、`check_vocabulary_for_profile`、`interpret` 四處） |
| (iv) 重複的 `via` | `test_a_via_code_listed_twice_is_invalid_output`（4：休息指向重複的地標、指向另一個地標、沒有休息、休息沒有地點；另 `map_rider_breaks` 的重複 `via`） |
| (v) 名稱 | `test_r34_6_vocabulary_names_must_be_distinct_and_not_fixed_options`（15：兩個同名地標、地標與公路同名、同一公路的入口同名、地點名稱等於六個固定選項各一、入口名稱等於六個固定選項各一）；`test_r34_6_the_fixed_option_texts_are_the_six_tx_opt_texts`（兩條公路的入口可以同名）；`test_r34_6_the_start_anchor_name_must_not_be_a_place_name_or_a_fixed_option`（8：與地標同名、與公路同名、六個固定選項；`check_vocabulary_for_profile` 與 `interpret` 都拒絕）；`test_r34_6_check_vocabulary_for_profile`（合格、沒有錨點、型別錯誤、代號重複、建立後改名、建立後改代號） |
| (vi) QDA-34-01 | `test_un5_comes_before_un7_in_the_un_order`：docstring 改為引用本 DA record 第 2.2 節（斷言不變） |
| (vii) QDA-34-05 | `test_ac8_eta_unknown_places_no_accumulated_default_break`：docstring 改為引用第 2.6 節（斷言不變） |
| (viii) R1-34-02 的 sentinel | `test_r34_7_no_pd_io_or_intermediate_repr_shows_an_unchecked_string`：以 sentinel 填入每一個 PD-IO 型別與中間資料的每一個字串欄位（含 `place`、`origin`／`via`／`destination` 的代號、`entry_ref_id`、Evidence 的 `coverage`、事件代號、加油站快照版本、REPLAN／EXPLAIN 的標籤與時間），`repr` 都不含它；`interpret` 的 `Clarification`、`PendingPlan` 與其中每一個 `_Draft`、`_Question` 也不含它。既有的 `test_errors_and_reprs_do_not_echo_the_trip_description_or_values`（args 與例外鏈）照舊通過 |
| (ix) R1-34-03 | `test_lf_line_endings`（5）：改寫如 16.2；並在 `core.autocrlf=true` 的 checkout 上跑完 full suite（16.6） |
| N-34-01 | `test_n34_01_a_step_failure_with_a_deleted_field_is_invalid_output`（刪 `step`、刪 `reason`） |

`tests/test_planner_pln2.py` 現在有 217 個測試。

### 16.4 因本次修正而改變的既有斷言（R-34-8 末句；沒有刪除任何案例的檢查目的）

| 測試 | 原本 | 現在 | 依據 |
| --- | --- | --- | --- |
| `test_question_options_must_be_distinct` | 同名的兩個地標可以建立詞彙表，`interpret` 在建 CQ-1 時 ValueError | 詞彙表在建立時就 ValueError（CL-PLN-13）；另以 `_question` 直接證明內部斷言仍在 | CL-PLN-13 (3)、第 2.4 節第 4 點 |
| `test_a_break_on_a_landmark_listed_twice_in_via_is_invalid_output` | 第一個斷言 `invalid_output`；第二個斷言「`via` 重複而沒有休息指向它」是 `Understood` | 以參數化的 `test_a_via_code_listed_twice_is_invalid_output` 取代：四種情形都是 `invalid_output`（第二個斷言反轉） | CL-PLN-13 (2)、第 2.3 節 |
| `test_lf_line_endings` | 參數是相對 `planner/` 的檔名，讀工作目錄的位元組 | 參數是 repo 相對路徑，讀 Git 的索引與 blob（16.2） | R1-34-03、DA 第 2.7 節 |
| `_requests` 輔助函式與 `test_errors_and_reprs_…` 中的 `BreakRequest(...)` | 沒有 `place_kind` | 加上 `place_kind`（輔助函式：`turnaround` 時是 `turnaround`，否則 `via`） | R-34-4 |
| `test_ac7_br1_trip_type_mismatch_and_bad_requests_raise` | — | 斷言沒有改變；其中「不是 `via` 代號」的案例現在由 `place_kind = via` 的檢查以固定訊息拒絕 | R-34-4 |

`BreakRequest` 的形狀因此改變（第 5 節 D-1、D-10、D-11 的更正）：`place` 必填而且非空、新增必填的 `place_kind`。它是對應之前的中間資料，不是 PlanResult 的欄位；SPEC-001 4.1 允許的「`place` 是 `null`」只出現在追問尚未回答時，那時本實作以 `_Draft` 表示，不建立 `BreakRequest`。

### 16.5 Mutation checks（暫時性；self-verification，不是 audit）

同一支 scratchpad 腳本（不在交付內），每一項以原始位元組還原；結束後 `git status --short` 只有原本未追蹤的 zip。原本的 52 項中，M15（目的地轉成折返點）、M45（入口代號的唯一）、M46（錨點代號與詞彙表重複）、M50（重複的 `via`）因程式改寫而換成對應新程式的同一個突變；其餘 48 項的字串照舊。新增 18 項：

| # | Mutation | 結果（第一個失敗的測試） |
| --- | --- | --- |
| N01 | 接受保留代號 | KILLED `test_r34_3_the_r1_p6_vocabulary_is_refused_when_it_is_built` |
| N02 | `map_rider_breaks` 以字串判斷折返點（R1-34-01 的原始缺陷） | KILLED `test_r34_4_a_category_that_does_not_fit…` |
| N03 | `BreakRequest` 不檢查類別與代號一致 | KILLED `test_r34_4_a_category_that_does_not_fit…` |
| N04 | 地點名稱可以重複 | KILLED `test_question_options_must_be_distinct` |
| N05 | 同一公路的入口名稱可以重複 | KILLED `…names_must_be_distinct…[entries-of-one-road]` |
| N06 | 地點名稱可以等於固定選項 | KILLED `…[name-is-fixed-0]` |
| N07 | 入口名稱可以等於固定選項 | KILLED `…[entry-is-fixed-0]` |
| N08 | 錨點名稱可以等於地點名稱 | KILLED `…start_anchor_name…[合成山莊]` |
| N09 | 錨點名稱可以等於固定選項 | KILLED `…start_anchor_name…[不安排這段休息]` |
| N10 | `interpret` 不呼叫 `check_vocabulary_for_profile` | KILLED `test_pd_voc_the_start_anchor_must_not_reuse…` |
| N11 | `PlannerBreakRequest` 的 `repr` 顯示 `place` | KILLED `test_r34_7_…` |
| N12 | `PlaceChoice` 的 `repr` 顯示代號 | KILLED `test_r34_7_…` |
| N13 | 缺欄位的 `StepFailure` 逸出 `AttributeError` | KILLED `test_n34_01_…` |
| N14 | `RiderProfile` 不重新檢查錨點 | KILLED `test_r34_3_a_start_anchor_coded_turnaround_is_refused` |
| N15 | `map_rider_breaks` 接受重複的 `via` | KILLED `test_a_via_code_listed_twice…` |
| N16 | 接受建立後被改動的詞彙表 | KILLED `test_r34_6_check_vocabulary_for_profile` |
| N17 | `map_rider_breaks` 不檢查 `via` 類別的代號 | KILLED `test_r34_4_a_category_that_does_not_fit…`（第一輪**存活**：`list.index` 同樣拋出 ValueError，但它的訊息含代號；把測試收緊為要求固定訊息、訊息不含代號、沒有例外鏈之後 KILLED） |
| N18 | `StationInputs` 的 `repr` 顯示快照版本 | KILLED `test_r34_7_…` |

**70／70 KILLED**（原本的 52 項全部仍被抓到）。Mutation 只說明這些改動會被測試抓到，不代表測試涵蓋所有可能的錯誤。

### 16.6 E-1：full pytest

**主要 checkout**（`D:/nchu/2026/AIoT/git_repository/moto-touring-copilot`，branch `oc1-run4-pln`，subject `8312b94`；`core.autocrlf=true`，但這四個模組與測試檔在本機工作目錄是 LF：它們由本 Executor 寫入，checkout 之後沒有被 Git 重寫；工作目錄除了未追蹤的 zip 之外乾淨）：

```text
$ .venv/Scripts/python.exe -m pytest -q
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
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
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 24%]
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
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 42%]
........................................................................ [ 43%]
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
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 56%]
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
........................................................................ [ 78%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 81%]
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
........................................................................ [ 92%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
........................................................................ [ 99%]
.......                                                                  [100%]
9223 passed in 138.77s (0:02:18)
```

**`core.autocrlf=true` 的新 checkout**（受控條件，R1-34-03 的 closure evidence）：以 `git -c core.autocrlf=true -c core.longpaths=true worktree add --detach <scratchpad>/wt 8312b94` 建立（第一次以較長的目錄名建立時，`docs/governance/` 下 package 的路徑超過 Windows 的長度限制而失敗，沒有建立 worktree；改用 `core.longpaths` 與較短的目錄名）。`git -C <wt> rev-parse HEAD` 是 `8312b9439214…`；`git ls-files --eol` 對四個模組與測試檔都是 **`i/lf w/crlf`**（工作目錄確實是 CRLF）；`git status --short` 乾淨。以主要 checkout 的 `.venv` 直譯器、`cwd = <wt>` 執行（`pyproject.toml` 的 `pythonpath = ["src"]` 使 pytest 匯入 worktree 自己的 `src`；套件沒有安裝在 `.venv`，在 pytest 之外 `import moto_copilot` 是 `ModuleNotFoundError`）：

```text
$ <主要 checkout>/.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider
........................................................................ [  0%]
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 10%]
........................................................................ [ 11%]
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
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 24%]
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
........................................................................ [ 39%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 42%]
........................................................................ [ 43%]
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
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 56%]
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
........................................................................ [ 78%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 81%]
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
........................................................................ [ 92%]
........................................................................ [ 92%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
........................................................................ [ 99%]
.......                                                                  [100%]
9223 passed in 141.42s (0:02:21)
```

之後以 `git worktree remove --force` 移除，目錄已不存在；`git worktree list` 的筆數與建立前相同（43）。

### 16.7 E-5、E-6

```text
$ git diff --stat 2673206..8312b94
 src/moto_copilot/planner/breaks.py     |  24 ++--
 src/moto_copilot/planner/profile.py    | 131 ++++++++++++++----
 src/moto_copilot/planner/types.py      | 157 +++++++++++++++++-----
 src/moto_copilot/planner/understand.py |  87 ++++++------
 tests/test_planner_pln2.py             | 234 +++++++++++++++++++++++++++++++--
 5 files changed, 518 insertions(+), 115 deletions(-)
```

FM-6 的路徑、`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`planner/guard.py`、`form.py`、`__init__.py`、PLN-1 的測試與其他既有測試都沒有變更。

H-4 self-verification（第 9 節的延伸）：R1-34-01 的反例（騎士選定途經點之後被排到折返點）由 N02 與 16.3 (ii) 證明已不可能——類別由答案一路傳到 `map_rider_breaks`，任何不一致都是明確的錯誤；保留代號使 Planner 的 `place = 'turnaround'` 也沒有歧義。重複的 `via` 一律 `invalid_output`，沒有「默默選第一個」。名稱的檢查使每一個追問都能以選項字串無歧義地作答；不合格的設定在 `interpret` 一開始就拒絕，不產生任何追問或結果。

### 16.8 C-1～C-15 的處置（引用 R1 第 7 節與 DA record）

| ID | 處置 | Owner |
| --- | --- | --- |
| C-1 | QDA-34-01 → CL-PLN-13 (1)：維持 UN-5 先於 UN-7（DA 第 2.2 節）。測試改為引用 | — |
| C-2 | QDA-34-02 → CL-PLN-13 (2)：重複的 `via` 一律 `invalid_output`（第 2.3 節）。已實作（R-34-5） | — |
| C-3 | QDA-34-03 → CL-PLN-13 (3)：名稱由詞彙表與 Profile 保證唯一，PLN 端在建立時與 `check_vocabulary_for_profile` 檢查，不合格是設定錯誤（第 2.4 節）。已實作（R-34-6）；PLN-6 在 UNDERSTAND 之前呼叫（R-34-PLN6-2）；G-KB 依 R-34-KB-1 | PLN-6 的 Executor；G-KB |
| C-4 | R1：在 v1 的邊界內。DA 第 2.7 節：新增 TI-PLN-BR5-1（第一次規劃的加油休息的 BreakArrangement `origin`），PLN-4、PLN-5 不得自行擴充列舉 | DA（W-PLN-ACQ） |
| C-5 | QDA-34-04：PLN-4 在 RP-3 的合法性階段拒絕位置 0 或 n 的 `add_refuel`（R-34-PLN4-1）；`breaks.py` 的 ValueError 保留為內部斷言 | PLN-4 的 Executor |
| C-6 | R1：在契約內；文字屬 PLN-6（AS-8）／DA | PLN-6；DA |
| C-7 | R1：在契約內（HOW）；R-34-PLN45-1 使 PLN-4、PLN-5 沿用本 Ticket 的定義 | Orchestrator 傳遞 |
| C-8 | R1：在契約內，不需再確認 | — |
| C-9 | QDA-34-05 → CL-PLN-13 (4)：AC(8) 只限制 AR-2，ETA 未知時折返點的預設休息照常（第 2.6 節）。測試改為引用 | — |
| C-10 | R1：在契約內 | G-APP 知悉 |
| C-11 | R1：在契約內，UX 的已知限制 | G-APP；需要改變時 DA |
| C-12 | R1：在契約內 | W-VAL-R3／DA |
| C-13 | 已由 CL-PLN-10／11 解決（第 15 節） | — |
| C-14 | R1：在契約內 | — |
| C-15 | R1：在契約內（HOW） | G-APP |

### 16.9 新的 concerns

| ID | 內容 | Owner |
| --- | --- | --- |
| NC-34-1 | **一個違反禁令的指令（如實記錄）。** 建立 autocrlf worktree 的第一次嘗試失敗後，同一個 shell 指令中原本要在 worktree 內執行的 `ls data 2>/dev/null \| head -0` 與 `test -e data`，因為 `cd` 失敗而在**主要 checkout** 執行。`head -0` 使 `ls` 的輸出沒有顯示，`test -e` 只回報 `data` 存在；本 Executor 沒有看到 `data/` 的任何檔名或內容，沒有讀取任何檔案，也沒有任何內容進入 log、檔案或 commit。這仍然是對 `data/` 的列出指令，違反「不讀取、不列出、不搜尋 `data/`」的禁令；之後沒有再對 `data/` 執行任何指令 | **Orchestrator**（記入 run record）；**acceptor** 知悉（RB-7） |
| NC-34-2 | CL-PLN-13 (3) 只寫名稱（地點名稱、入口名稱、錨點名稱）；`aliases` 不會成為追問的選項，本實作不檢查它們的唯一性或是否等於固定選項 | DA（確認）；G-KB |
| NC-34-3 | `BreakRequest` 的形狀改變（16.4 末段）：之後的 Ticket 建立 `BreakRequest` 時必須給 `place_kind` | PLN-3～PLN-6 的 Executor；Orchestrator 傳遞 |
| NC-34-4 | `test_lf_line_endings` 需要 `git` 可以執行，而且測試在 Git 的工作目錄中；找不到 `git` 或不在 repo 中時測試失敗（fail closed，不跳過） | 供 dispatcher 知悉（審查的 worktree 需要 Git） |

交給之後 Ticket 的要求（DA record 第 4.2 節原文的摘要）：**R-34-PLN4-1**（PLN-4：RP-3 的 `add_refuel` 拒絕位置 0 或 n，`no_valid_change`）、**R-34-PLN6-2**（PLN-6：`start_plan` 在表單檢查之後、UNDERSTAND 之前呼叫 `check_vocabulary_for_profile`，ValueError 不轉成 `Outcome`，transport 呼叫次數 0）、**R-34-PLN5-1**（PLN-5：UNDERSTAND 的提示寫明 `turnaround` 只表示折返點、途經點不重複）、**R-34-KB-1**（G-KB：詞彙表的保留代號與名稱規則）、**TI-PLN-BR5-1**（DA）。

### 16.10 Binding 與交付

- 自我觀測（Bindings 第 3.6 節的方法）：agentId `a9294f0e14b36be5f`，本節撰寫前 assistant 訊息 (`claude-opus-5-5`, `high`) 238 則，集合有 1 個元素。**這是自我觀測**；派工者在採用 return 前全程核對。沒有派工任何 subagent。
- Commits（本機，沒有 push）：修改 **`8312b94`**；本節在另一個 record-only commit。受審的程式 subject 是 `8312b94`。
- 狀態：**`DONE_WITH_CONCERNS`**（NC-34-1 需要 Orchestrator 記錄）。Remaining：R2（H-4；由 Orchestrator 派工）；Ticket closure（Orchestrator，orch-default §7）。

## 17. 結案

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 69）。審查結果與裁決照各 record 的原文轉錄；record 的 SHA-256 與 commit 由本 Executor 以 `sha256sum` 與 `git log` 重算，與派工內容相同。上文各節不改；與上文不同的地方以本節為準。程式與測試沒有修改。

| 項目 | 內容 |
| --- | --- |
| R1 | Codex（`primary_reviewer`）。Record `docs/governance/records/audit/issue-34-c1-r1.md`（commit `2f6be3b`，SHA-256 `85a5e99894fa8a8dc7362fdd1e4e31e6e6be37e617a1bf0fa1126d8313f7580e`，本 Executor 重算相同）。Subject `050f1e0`，BASE `7e68f73`。Verdict：**BLOCKING**。R1-34-01（High）、R1-34-02（Medium）、R1-34-03（Medium）；N-34-01（Low，non-blocking）；C-1～C-15 的處置與 QDA-34-01～05 |
| DA（BLOCKED-34-1、C-13） | `decision-20261121-issue34-qda.md`（commit `596474e`，SHA-256 `d758f4d0c688ed24efc06848976b2bbe44522f6bd6180f1536883187a8bd1eec`）與 `derivation-spec-pln.md` §13 的 CL-PLN-10、CL-PLN-11；要求 R-34-1、R-34-2（第 15 節） |
| DA（R1-34-01、QDA-34-01～05） | `decision-20261121-issue34-r1-qda.md`（commit `2673206`，SHA-256 `977df81dae208fa3243697c1c8d4e97c6039fa51d1f7a6d246d344c092b19b0f`）與 CL-PLN-12～CL-PLN-14；要求 R-34-3～R-34-10。修改在 `8312b94`，worklog 第 16 節在 `05ce69b` |
| R2 | Codex（`primary_reviewer`，fresh），範圍是 R1-34-01～03、N-34-01 與 R-34-3～R-34-10。Record `docs/governance/records/audit/issue-34-c1-r2.md`（commit `9b7165a`，SHA-256 `4d59f96b89863b82942c06da0561b142967e444f805786ebb4b6f81af49bf781`，本 Executor 重算相同）。Subject `05ce69b`，BASE `050f1e0`。Verdict：**PASS**。R1-34-01～03 都 RESOLVED，N-34-01 RESOLVED；R-34-3～R-34-10 都符合；沒有新的 implementation finding 或 DA routing signal。R2 的 dispatch 與 binding：run record 事件 68（`gpt-6.1-sol`／`high`／`workspace-write`，符合） |
| Executor binding | Dispatcher 核對本 Executor（agentId `a9294f0e14b36be5f`）correction 的全程：(`claude-opus-5-5`, `high`) 245 則，集合只有 1 個元素，**符合**（run record 事件 66）。第 2、16.10 節寫的 105、238 則，是撰寫當時的自我觀測。本專案不宣告 diversity 關係（Bindings 第 5 節），所以不主張 model diversity |

### 17.1 R1 findings 的結案

| Finding | 修正（commit） | R2 的判定 |
| --- | --- | --- |
| R1-34-01（High） | `BreakRequest.place_kind` 保留答案的類別，`map_rider_breaks` 依類別對應；`turnaround` 是保留代號（CL-PLN-12）（`8312b94`，第 16.2 節） | RESOLVED（R2 第 4 節；P-B、P-E、P-K） |
| R1-34-02（Medium） | PD-IO、注入輸入與中間資料改用固定摘要的 `repr`（CL-PLN-14）（`8312b94`） | RESOLVED（R2 第 4 節；P-C：25 種型別、96 次欄位注入） |
| R1-34-03（Medium） | `test_lf_line_endings` 改查 Git 的索引與 blob；在 `core.autocrlf=true` 的新 checkout 上 full suite `9223 passed`（`8312b94`，第 16.6 節） | RESOLVED（R2 第 4 節；P-G；G-4／G-5 `9223 passed`） |
| N-34-01（Low） | 缺欄位的 `StepFailure` 回到 `invalid_output`（`8312b94`） | RESOLVED（R2 第 4 節） |

### 17.2 NC-34-1：違反私有資料規則的指令（事故）

- **事實**（run record 事件 67，Orchestrator 讀過該次呼叫的完整輸出後記錄）：建立 `core.autocrlf=true` 暫時 worktree 的第一次嘗試中，指令結尾是 `ls data 2>/dev/null | head -0; echo "data-dir-present: $(test -e data && echo yes || echo no)"`，本意是確認新 worktree 裡沒有 `data/`。`git worktree add` 因路徑過長失敗、`cd` 也失敗，這兩句便在**主要 checkout** 執行。`ls` 的輸出被 `head -0` 全部丟棄，該次呼叫唯一的相關輸出是 `data-dir-present: yes`；**沒有任何檔名或內容出現在輸出中**，沒有進入任何 log、檔案或 commit，之後也沒有再對 `data/` 執行任何指令。這仍然違反 root `CLAUDE.md` 與派工的「不列出 `data/`」。
- **處置**：Orchestrator 記錄於事件 67，**已告知 acceptor**。之後的派工另外寫明「worktree 建立或 `cd` 失敗時立即停止，不接著執行任何指令」，以及「不得以 `ls`、`test` 等指令檢查任何路徑下的 `data`」。殘留：該暫時 worktree 沒有登記在 `git worktree list`，scratchpad 中也沒有殘留目錄。
- **本 Executor 的做法**：本節的工作沒有使用 `ls`、`test` 或任何指令檢查 `data`；每一個 shell 指令都以 `cd <repo> || exit 1` 開頭。

### 17.3 Concerns 的 disposition

| 項目 | Disposition（依據） | Owner |
| --- | --- | --- |
| BLOCKED-34-1 | CL-PLN-10：`planner/__init__.py` 維持 PLN-1 的內容，就是最終形態（第 15.2 節） | — |
| C-1（UN-5 與 UN-7 的順序） | QDA-34-01 → CL-PLN-13 (1)：維持 UN-5 先於 UN-7 | — |
| C-2（重複的 `via`） | QDA-34-02 → CL-PLN-13 (2)：一律 `invalid_output`；已實作（R-34-5），R2 符合 | — |
| C-3（選項名稱重複） | QDA-34-03 → CL-PLN-13 (3)：詞彙表與 Profile 保證唯一，`PlaceVocabulary` 與 `check_vocabulary_for_profile` 檢查；已實作（R-34-6），R2 符合 | PLN-6 的 Executor（R-34-PLN6-2）；G-KB（R-34-KB-1） |
| C-4（`origin = planner` 的加油休息） | R1：在 v1 的邊界內；DA：TI-PLN-BR5-1，PLN-4、PLN-5 不得自行擴充列舉 | DA（W-PLN-ACQ） |
| C-5（位置 0 或 n 的加油） | QDA-34-04：PLN-4 在 RP-3 的合法性階段拒絕（R-34-PLN4-1）；`breaks.py` 的 ValueError 保留為內部斷言 | PLN-4 的 Executor |
| C-6（UN-5 的空 `unresolved`） | R1：在契約內；文字屬 AS-8 | PLN-6 的 Executor；DA |
| C-7（REPLAN／EXPLAIN 的欄位名稱） | R1：在契約內（HOW）；R-34-PLN45-1 | Orchestrator 傳遞；PLN-4、PLN-5 |
| C-8（UN-3 的 ConflictNotice） | R1：在契約內 | — |
| C-9（ETA 未知時的折返點預設休息） | QDA-34-05 → CL-PLN-13 (4)：AC(8) 只限制 AR-2，維持現行行為 | — |
| C-10（回覆單向時 CQ-5 未答） | R1：在契約內 | G-APP 知悉 |
| C-11（取消之後 CQ-6 仍必答） | R1：在契約內，UX 的已知限制 | G-APP；需要改變時 DA |
| C-12（規則 3 的證據代號） | R1：在契約內 | W-VAL-R3／DA |
| C-13（package 匯入與 PLN-3 之後的模組） | CL-PLN-10／11（第 15.2 節）；R1：已裁決 | Orchestrator 傳遞 R-34-PLN-1、R-34-PLN6-1 |
| C-14（`ResolvedRoute` 的快照代號核對） | R1：在契約內 | — |
| C-15（題號 0 起算） | R1：在契約內（HOW） | G-APP |
| NC-34-1 | 第 17.2 節 | Orchestrator（已記錄，事件 67）；acceptor（已告知） |
| NC-34-2（`aliases` 不檢查） | R2 第 6 節：在契約內，不需新的 DA routing；按現有規則傳遞 | Orchestrator／G-KB |
| NC-34-3（`BreakRequest.place_kind` 必填） | R2 第 6 節：在契約內，屬 R-34-4 的實作方式；之後的 Ticket 必須沿用 | Orchestrator 傳遞；PLN-3～PLN-6 的 Executor |
| NC-34-4（LF 測試需要 Git） | R2 第 6 節：在 operating scope 內 | Dispatcher（維持 Git 環境） |

### 17.4 NOT VERIFIED／NOT RUN

| ID | 項目 | Owner 與現況 |
| --- | --- | --- |
| NV-34-01（R1） | R1 dispatch 的 binding 與存取 | dispatcher／Orchestrator；R1 的 dispatch 記在 run record（事件 64）。不由本 Executor 核對 |
| NV-34-02（R1） | Executor 的全程 binding；第 10 節的 52 項 mutation 沒有由 reviewer 重做 | Orchestrator。Binding 已核對（事件 63、66，245 則，符合）；mutation 是 self-verification evidence，不是 gate |
| NV-34-03（R1） | 真實騎乘、保留行程、真實詞彙表／Profile、凍結產物內容與實際 LLM 行為 | **acceptor**（RB-3、RB-4、RB-7）。維持 NOT VERIFIED／NOT RUN |
| NV-34-04（R1） | PLN-3 的 ETA 含休息、PLN-4 的保留、PLN-5 的提示與 client、PLN-6 的入口與結果 | 之後各 Ticket 的 Executor；SPEC-PLN 的 SIA。維持 NOT VERIFIED |
| NV-34-05（R1） | QDA-34-01～05 的 DA 裁決 | 已由 `decision-20261121-issue34-r1-qda.md`（`2673206`）裁決 |
| NV-R2-34-01（R2） | R2 dispatch 的 binding、存取與 record 原樣保存；correction 的 Executor 全程 binding | dispatcher／Orchestrator。已補齊：R2 dispatch 事件 68（符合；record 原樣複製後 SHA-256 相同），Executor 事件 66（245 則，符合） |
| NV-R2-34-02（R2） | 第 16.5 節 70 項 mutation 與第 16.6 節 CRLF checkout 的 full suite，沒有由 reviewer 在該環境重做 | Orchestrator／本 Executor 保留原 evidence；不是 closure AC。R2 在自己的 subject 上兩次 full pytest `9223 passed` |
| NV-R2-34-03（R2） | 真實騎乘、保留行程、真實詞彙表／Profile、私人位置與凍結產物內容 | **acceptor**（RB-7）。維持 NOT VERIFIED |
| NV-R2-34-04（R2） | 真實 LLM、外部來源 API、E1 Lite／E2；PLN-3～PLN-6 的接線 | 真實資料與支出：**acceptor**；接線：之後各 Ticket 的 Executor、DA、SPEC-PLN 的 SIA。維持 NOT RUN／NOT VERIFIED |
| NV-34-ISSUE | GitHub Issue #34 的遠端現況（沒有連網） | Orchestrator；沿用 dispatch pack 原文的 SHA-256 |
| NV-34-ALL | 「所有輸入」的全稱宣稱 | 不宣稱；只限於第 7、10、16 節實際測過的案例 |

### 17.5 交給之後 Ticket 的 tracked items

| ID | 對象 | 要求（摘要；以 decision record 原文為準） |
| --- | --- | --- |
| R-34-PLN-1 | PLN-3～PLN-6 | 不修改 `planner/__init__.py`、`tests/test_planner_pln1.py`、`tests/test_planner_pln2.py`；公開名稱以各子模組的 `__all__` 提供；E-9 依 CL-PLN-11（`decision-20261121-issue34-qda.md` 第 3.2 節） |
| R-34-PLN6-1 | PLN-6 | `moto_copilot.planner.run` 是對外的入口；`start_plan`、`continue_plan`、`Outcome` 的各型別（含 `PreparationFailed`）在 `run` 的 `__all__`；整合測試從 `run` 匯入（同上） |
| R-34-PLN6-2 | PLN-6 | `start_plan` 在表單檢查之後、UNDERSTAND 之前呼叫 `check_vocabulary_for_profile`；ValueError 不轉成 `Outcome`；整合測試證明此時 transport 的呼叫次數是 0（`decision-20261121-issue34-r1-qda.md` 第 4.2 節） |
| R-34-PLN45-1 | PLN-4、PLN-5 | REPLAN、EXPLAIN 的輸入輸出一律使用 `planner/types.py` 的名稱與欄位（D-18），不另定一份（`decision-20261121-issue34-qda.md` 第 3.2 節） |
| R-34-PLN4-1 | PLN-4 | RP-3 的 `add_refuel`：目標檢查點的 `after_seg_count` 不是 0 也不是 n，否則 `no_valid_change`；測試各一例（`decision-20261121-issue34-r1-qda.md` 第 4.2 節） |
| R-34-PLN5-1 | PLN-5 | UNDERSTAND 的提示寫明 `turnaround` 只表示折返點、地點一律以詞彙表的代號表示、同一個途經點不重複列出（同上） |
| R-34-KB-1 | G-KB | 詞彙表不使用 `turnaround` 為任何代號；地點名稱互不相同、每條道路的入口名稱互不相同、都不等於固定選項的文字；出發錨點的名稱不與地點名稱相同（同上）；NC-34-2 的 `aliases` 依現有規則不受限制 |
| TI-PLN-BR5-1 | W-PLN-ACQ（DA） | 第一次規劃的加油休息的 BreakArrangement `origin`（C-4） |
| NC-34-3 | PLN-3～PLN-6 | 建立 `BreakRequest` 時必須給 `place_kind`（`via` 或 `turnaround`）；`map_rider_breaks` 只依它對應，不以字串推斷類別（R-34-4、CL-PLN-12） |

### 17.6 結案

- Issue #34（PLN-2）完成：R1 BLOCKING → targeted correction（`8312b94`）→ R2 PASS，沒有未解的 blocking finding。
- 已 route 的 design questions 都有 decision：BLOCKED-34-1 與 C-13（`decision-20261121-issue34-qda.md`，`596474e`）；R1-34-01 的型別問題與 QDA-34-01～05（`decision-20261121-issue34-r1-qda.md`，`2673206`）。
- NC-34-1 已由 Orchestrator 記錄並告知 acceptor（事件 67）。
- 第 17.5 節的 tracked items 是之後 Ticket 的要求，不是 #34 的完成條件。
- Ticket closure 由 Orchestrator 依 orch-default §7 判定。
- 最終 audit subject：**`05ce69b`**（程式 `8312b94`）。之後只有 record-only 的變更：run record `d988d2b`、R2 record `9b7165a`，以及本節。本節寫入前的 HEAD 是 `9b7165a`；本節在另一個 record-only commit。
- 沒有 push。
