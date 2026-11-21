# Worklog — Issue #39（SPEC-APP APP-1）後端接縫與示範後端（`app/mtc_app/backend.py`、`app/mtc_demo/`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #39（SPEC-APP APP-1），OC-1 第五個 Formal run `run-20261121-oc1-run5` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **回報 `DONE_WITH_CONCERNS`**：新增 `app/mtc_app/`（`__init__.py`、`backend.py`）、`app/mtc_demo/`（`__init__.py`、`fixtures.py`、`scripted.py`、`cases.py`、`backend.py`）、`tests/app_support.py` 與 `tests/test_app_backend.py`；AC(1)～AC(8) 都有測試證據（第 6 節）；full pytest 全數通過（第 10 節）；mutation 見第 9 節。Concerns 第 11 節，C-1、C-2 需要 Design Authority 的確認（C-2 影響 APP-3，不影響本 Ticket）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run5-app`；派工時的 HEAD 是 `d264546`（Ticket BASE）。派工之後 Orchestrator 加了 record-only commit `78ed355`（run record）；實作與本 worklog 在其後的 commit（見第 13 節） |
| 日期 | 2026-11-21 |

**本 Ticket 沒有任何真實 API 呼叫。** 示範後端與測試只用 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程中 `sys.modules` 沒有 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`，沒有網路請求（測試以 guard 擋下 `socket.socket.connect` 與 `socket.create_connection`），沒有讀 `.env`、任何憑證或環境變數，沒有任何支出。所有 Planner 的回應都是預先寫好的腳本，只展示程式對這些回應的處理；不是語言模型的實際表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。示範資料全部是合成的。

## 1. Contract reference

- **Ticket**：Issue #39 的內文。scratchpad 原文檔（`issue5-app-1-body.md`）以 `sha256sum` 重算為 `95093986868e1b84cfe0a43a028ed67f724b8841f69153803c955cf75b1a7d9e`，與派工內容的值相同。內文是 `derivation-spec-app.md` 第 6.0、6.1 節（Issue 引用 commit `726c32e`）。沒有呼叫 GitHub。
- **Spec**：SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`），讀了全文。特別依據：第 3 節（BD-APP-1、BD-APP-2、3.4）；第 4.1 節 DD-APP-1～DD-APP-7；第 4.2 節 BE-1～BE-5；第 4.3 節 DM-1～DM-6；第 4.10 節（用語）；第 6.0、6.1、7、8、9 節。
- **呼叫的後端契約（唯讀，沒有修改）**：`moto_copilot.planner.run`（RN-1～RN-3、CL-PLN-10、CL-PLN-23、CL-PLN-24：`start_plan`、`continue_plan`、`PlanContext`、`OUTCOME_TYPES`）；`planner.assemble`（AS-4 的說明組成）；`planner.types`（TL-1～TL-4 的注入型別、`ResolvedRoute`、`PaceInputs`）；`planner.profile`（`PlaceOption`、`PlaceVocabulary`、`RiderProfile`）；`planner.llm.steps.LlmPlanner`、`planner.llm.transport.TransportFailure`、`planner.llm.prompts`（LM-2、LM-6、LM-11）；`plan`（`validate_plan_response`、`validate_rule_result`、`reason_code_entry`、`guidance`、`texts`）；`routing`（`build_snapshot`、`SnapshotStore`、`request_key`、`routing_params`、`FREEWAY_CHECK_METHOD`、`get_route` 的 Snapshot Mode 與 `TargetGpxRequest`）；`pace`（`build_pace_table`、`timed_rows`、`classify`）；SPEC-001 4.10 的 `planner_text`。`decision-20261121-spec-pln-phase-acceptance.md` §6 的 R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3 屬 APP-2、APP-3；本 Ticket 只提供它們會用到的 Outcome（DM-4 的情境），不實作它們。
- **合成 fixture 的做法**：參考 `tests/test_integration_pln.py`、`tests/test_integration_rte.py`、`tests/test_planner_pln3.py`、`tests/test_routing_engine.py` 的合成世界（0°N、0°E 附近以公式產生的位置、引擎回覆的形狀），但依 DM-1 **沒有匯入任何 `tests/` 模組**，需要的合成輔助都重寫在 `app/mtc_demo/fixtures.py`。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；Implementation Profile default-v2 §3～§5、§9；治理本文 §3.7、§3.8。
- **讀過的教訓**（派工內容）：不回顯值；畸形輸入 fail closed、公開出口清除例外鏈；「所有輸入」的宣稱只限於測過的範圍；模擬的證據一律標示為模擬。

## 2. Executing role and binding reference

- **角色與派工**：角色是 `executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a836d0138b120127e.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: APP-1 (#39)」，`pickedEffortModel` 是 `claude-opus-5-5`。
- **自我觀測**：agentId `a836d0138b120127e`。以 Bindings 3.6 的方法掃描 jsonl：撰寫本節時觀測到的 (model, effort) 集合是 `{(claude-opus-5-5, high)}`，161 則（只有一個元素）。結案前的最後一次掃描見第 13 節。這是自我觀測，正式核對由派工者進行。
- **Bounded assignments**：沒有使用（沒有派工任何 subagent）。

## 3. 範圍與排除

- **新增**（全部是 §6.1「範圍」列出的檔案、§6.0 允許的 `tests/app_support.py` 與本 worklog）：
  - `app/mtc_app/__init__.py`（只有模組說明，不匯入子模組）；
  - `app/mtc_app/backend.py`（BE-1～BE-5）；
  - `app/mtc_demo/__init__.py`（只有模組說明）、`fixtures.py`（DM-1、DM-2、DM-3 與合成的 resolver）、`scripted.py`（DM-5）、`cases.py`（DM-4）、`backend.py`（DM-6）；
  - `tests/app_support.py`（網路與 LLM guard、`app/` 的 `sys.path`、FI-4 形式的合成 `PlanForm`）；
  - `tests/test_app_backend.py`；
  - `docs/governance/records/worklog/issue-39.md`。
- **沒有修改**：`src/`、`experiments/`、`app/ui0_*.py`、既有測試與 `tests/conftest.py`、`tests/routing_synthetic.py`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`、run record 與其他 records。FM-6 的 16 個檔與分析計畫檔不觸及；`ingest/`、`pace/`、`experiments/e1_lite/` 下沒有新增 `.py`（E-5，第 7 節）。
- **排除**（§6.1）：頁面與文字（APP-2）、結果的呈現（APP-3）、任何正式的元件提供者（W-APP-CONF 等）。`app/main.py`、`app/demo.py`、`mtc_app/texts.py`、`form.py`、`session.py`、`page.py`、`results.py` 都沒有建立。

## 4. Work performed

1. **`mtc_app/backend.py`**：
   - BE-3 的 `COMPONENTS`（代號與顯示名稱，依序）與 `COMPONENT_CODES`。
   - BE-5 的 `FormExtras`（凍結；`target_gpx_ref` 是 64 個小寫十六進位或 None，`target_gpx_label` 是非空字串或 None；錯誤是固定訊息、沒有例外鏈；`repr` 只顯示有沒有值）。
   - BE-4 的 `CategoryCoverage`、`ProfileSummary`（凍結，`repr` 只顯示數目）與 `profile_summary_from(header, categories, rows)`：核對表頭（`pace_version`、`n_trips`、與 `n_trips` 一致的 `trip_ids`、`min_segments`、`curv-tercile-<c1>-<c2>` 的 `category_scheme`）與三個類別；`rows` 有值時只由 `pace.timed_rows(rows, header["trip_ids"])` 取得計時路段，以表頭的門檻（`pace.classify`）分類，核對每一類的路段數等於配速表的 `n_segments`（不符：固定訊息的 `ValueError`），計算 `total_km`（路段長度的和 ÷ 1000）與各類別不同 `trip_id` 的數目；`rows = None` 時兩者是 None。
   - BE-1 的 `AppBackend` 協定；BE-2 的 `ProductBackend`（`mode = "product"`；`readiness()` 是七個代號；`profile_summary`、`vocabulary_names`、`margin_basis` 回傳 None；`form_extras()` 是 `FormExtras(None, None)`；`new_context` 拋出固定訊息的 `RuntimeError`）。
2. **`mtc_demo/fixtures.py`**：合成的幾何（與路由測試同一做法的 3 km 去程、北方 140 m 的回程、目標 GPX 的回程）；示範的地點（「示範出發點」「示範車站」「示範山莊」「示範山頂」）、Rider Profile、兩座加油站（「示範加油站甲」在去回兩程附近、「示範加油站乙」只在去程附近）、暮光終、路況（有來源而沒有事件，或沒有來源）、示範用的合成規則 3（PASS／FAIL／UNKNOWN，或在指定出發時間拋出例外；無狀態）；三張合成配速表（`loo`：9 趟、`margin_basis = loo_rule`；`default`：3 趟、`margin_basis = default`、C3 只有 1 段；`far`：9 趟、軌跡都遠離路線）；DM-2 的快照（三條合成路線的快照以 `build_snapshot` 建立並存入 `mkdtemp(prefix="mtc-demo-")` 的 `SnapshotStore`，空的 store 是同一目錄下的子目錄；每個行程只建立一次，結束時刪除）；`DemoResolver`（只在 Snapshot Mode 從合成快照取得 `routing` 路線，或讀取情境的合成目標 GPX 位元組；一般模式、未知地點或不符的 GPX 參照是路線錯誤代碼）。
3. **`mtc_demo/scripted.py`**：`Failure(reason)`、`DemoScript(understand, replan, explain)`、`DemoTransport(script)`（DM-5）。
4. **`mtc_demo/cases.py`**：`DemoPreset`、`DemoTools`、`DemoCase` 與 17 個情境（第 5 節 D-5 的表）。
5. **`mtc_demo/backend.py`**：`DemoBackend(case_id=None, *, clock=None)`（DM-6；唯讀）。
6. **測試**：`tests/test_app_backend.py`（第 6 節）與 `tests/app_support.py`。

## 5. Decisions and assumptions（HOW，都在契約內；需要 DA 確認的另列在第 11 節）

- **D-1 BE-4 的分類方式。** `pace.timed_rows` 的說明寫「seg_category only selects the row; it does not classify it」，配速表的 `n_segments` 是以表頭 `category_scheme` 的門檻重新分類的結果。所以各類別的計時路段數與趟數以表頭的門檻分類（`pace.classify`，與配速表同一個函式），不是用衍生路段表自己的 `seg_category` 欄位；用後者在真實資料上幾乎一定與 `n_segments` 不符（衍生表的分類方案不同）。測試 `test_ac2_be4_the_rows_are_classified_by_the_pace_tables_scheme_not_their_own_field` 證明。匯入 `pace` 的問題見 C-1。
- **D-2 BE-1 的 `now()`。** SS-1 寫「`now` ＝ 後端的時間來源」，DM-6 給示範後端一個 `clock`。所以 `AppBackend` 協定與兩個後端都有 `now()`：示範後端回傳 `clock()`（預設是現在的 `+08:00` 時間），正式後端回傳現在的 `+08:00` 時間（v1 不會用到，因為規劃在 readiness 就停止）。見 C-3。
- **D-3 `ProductBackend.form_extras()`。** AC(1) 寫「其他方法回傳 None」；BE-5 寫「正式入口 v1 一律 None」，而 BE-1 的型別是 `form_extras() -> FormExtras`。依型別回傳 `FormExtras(None, None)`（兩個欄位都是 None）。見 C-3。
- **D-4 BE-3 的顯示名稱放在 `backend.py`。** BE-3 屬第 4.2 節（`mtc_app/backend.py`）；第 4.10 節的 TX-APP-MISSING 是「BE-3 的七個名稱」。所以名稱與代號一起在 `backend.COMPONENTS`，測試以 record 的 BE-3 列逐字核對。APP-2 的 `texts.py` 可以引用它而不必重複。
- **D-5 情境與 DM-4 的對應。**

  | DM-4 | 情境 `case_id` | 做法 |
  | --- | --- | --- |
  | (1) | `feasible-attached` | 從「示範出發點」（出發錨點）的來回、有路況來源而沒有事件、規則 3 PASS → FEASIBLE；EXPLAIN「計畫狀態：FEASIBLE。」`attached`。也提供 FI-3／U-9 需要的「起點是出發錨點」的結果 |
  | (2) | `conditional-rejected` | 單向、沒有路況來源（規則 4 UNKNOWN）→ CONDITIONAL；EXPLAIN「保守抵達 23:59。」被規則 5 拒絕（`rejected`） |
  | (3) | `round-trip-break-direction` | 來回、途經點的休息沒有方向 → 追問（U-11）→ 回覆「回程」；出發油量 21%，第 0 輪不可行，REPLAN 在 CP04（去程）與 CP06（回程）的同一座「示範加油站甲」加油 → `found` |
  | (4) | `one-round-several-questions` | 同一輪：起點（CQ-1）、行程型態（CQ-3）、休息地點（CQ-4）與 TX-Q-DIR-PLACE 的條件式方向題（CQ-5，選項 A） |
  | (5) | `replan-found` | 出發油量 21%，REPLAN 在 CP02 加油 → `found` |
  | (6) | `replan-infeasible` | 出發油量 21%，REPLAN 兩次都只改休息 → `max_replans`、`infeasible`，有代表性失敗候選與替代方案 |
  | (7) | `not-in-gazetteer` | Planner 回報「示範小鎮」不在清單內 |
  | (8) | `snapshot-missing` | `snapshot_present = False`（空的 store） |
  | (9) | `evaluation-failed` | 合成規則 3 在 08:00 的候選拋出例外 |
  | (10) | `preparation-failed` | 加油站記錄無法建立路線目錄 |
  | (11) | `planner-unavailable` | UNDERSTAND 腳本是 `Failure("refusal")`（腳本化的拒答） |
  | (12) | `refuel-unsupported` | 行程描述「在示範加油站乙加油」 |
  | (13) | `break-blocked` | 與 (3) 同樣的追問，方向題不回答 → `BreakBlocked` |
  | (14) | `form-blocked` | 行程描述「從示範路 12 號出發…」（門牌的寫法）→ `free_text_blocked` |
  | (15) | `target-gpx` | 合成的去回同路 GPX 位元組（`FormExtras` 的參照與標籤「示範目標路線（合成）」）|
  | (16) | `coverage-zero` | `far` 配速表：`ridden_share_pct = 0` |
  | (17) | `default-margin` | `default` 配速表：`margin_basis = "default"`；它的 Profile 摘要中 C3 不足（APP-2 AC(2) 的「不足」情境） |

  REPLAN 的腳本需要檢查點代號。它們由合成快照的雜湊決定（`RS-0d274224ac-CP02`～`CP08`），以實際執行取得並寫成常數；測試 (3)、(5)、(6) 以 `result_kind` 與 `stop_reason` 核對它們仍然有效。見 C-5。
- **D-6 示範的時間。** 合成的暮光終、加油站營業時間是 2026-11-22（`DEMO_DAY`），情境的日期預填這一天；`clock` 預設是現在的時間（建立 `requested_at`）。見 C-7。
- **D-7 規則 3 的拋出例外以出發時間指定**（`raise_at = "HH:MM"`），不以呼叫次數：同一個 `Rule3Input` 被多次規劃重用時仍然只在那個候選失敗（無狀態）。
- **D-8 DM-2 的空 store** 是同一個 `mtc-demo-` 目錄下的子目錄 `empty`（`SnapshotStore.snapshot_ids` 只看 `SN-*.json` 的檔名，子目錄不影響）。行程結束時以 `atexit` 刪除整個目錄。
- **D-9 示範 resolver 拒絕一般模式**（`routing_unavailable`）：FI-7 寫示範後端不支援一般模式；這樣即使呼叫者傳了 `live`，也不會向路線服務取得路線。
- **D-10 E-9 對 APP-1 的適用。** `mtc_app.page` 屬 APP-2；本 Ticket 對 `mtc_app` 的每一個模組（`mtc_app`、`mtc_app.backend`）與 `mtc_demo` 的每一個模組執行 E-9 的子行程檢查。

## 6. E-2：AC 的測試（`tests/test_app_backend.py`，全部 PASS）

| AC | 依據 | 測試 |
| --- | --- | --- |
| (1) BE-2 | BE-1、BE-2、BE-3 | `test_ac1_be3_the_codes_and_names_are_the_record_word_for_word`（與 record 的 BE-3 列逐字相同）；`test_ac1_be2_the_product_backend_lists_every_component_and_makes_nothing`（`readiness()` 是七個代號依序；其他方法 None；`new_context` 是固定訊息的 `RuntimeError`、沒有例外鏈；建立與呼叫時環境變數讀取 0 次、開檔 0 次）；`test_ac1_the_io_counter_counts_what_it_must`（計數器本身有效）；`test_ac1_new_context_of_the_product_backend_is_refused_also_inside_a_handler`；`test_ac1_the_product_backend_is_an_app_backend_and_has_no_demo_controls` |
| (1) BE-5 | BE-5 | `test_be5_form_extras_refuses_a_bad_value_without_echoing_it`（7 種）；`test_be5_form_extras_keeps_a_good_value_and_its_repr_shows_none_of_it` |
| (2) BE-4 | BE-4 | `test_ac2_be4_the_counts_are_the_hand_worked_ones`（手算的 9 段、3 趟、9.1 km、各類別 2／3／2 趟；註解寫出手算過程）；`test_ac2_be4_sufficient_is_n_segments_at_least_min_segments`；`test_ac2_be4_only_the_pace_trips_rows_count`；`test_ac2_be4_timed_segments_that_differ_from_n_segments_are_refused`（少一列、多一列、`n_segments` 改變）；`test_ac2_be4_without_rows_total_km_and_the_trips_are_none`；`test_ac2_be4_the_repr_has_no_trip_code`；`test_ac2_be4_a_bad_header_is_refused_with_a_fixed_message`（10 種）；`test_ac2_be4_bad_categories_are_refused`（5 種）；`test_ac2_be4_rows_that_pace_timed_rows_refuses_are_refused_without_their_values`（4 種）；`test_ac2_be4_the_rows_are_classified_by_the_pace_tables_scheme_not_their_own_field`；`test_ac2_the_demo_summaries_have_rows_and_one_of_them_a_category_without_enough_segments` |
| (3) DM-4 | DM-4、RN-1、CL-PLN-23、SPEC-001 S2、D13 | `test_ac3_the_items_cover_the_17_of_dm4_and_every_case`；`test_ac3_dm4_every_item_comes_from_the_real_backend`（17 項各一，參數化：`isinstance` 的 Outcome、`result_kind`、推薦候選的計畫狀態、`planner_text_status`、各輪 `stop_reason`；每一個 PlanResult 與 ClarificationRequest 通過 `plan.validate_plan_response`，而且沒有座標、GPX 名稱或路徑）；`test_ac3_item1_…`（四條規則 PASS、起點是出發錨點）；`test_ac3_item2_…`（規則 4 UNKNOWN `R4_NO_SOURCE`；被拒絕的文字不在 `explanation`）；`test_ac3_item3_…`（追問的文字＝`TX_BREAK_DIRECTION_QUESTION`；同一座加油站在去程與回程各一個計畫加油的檢查點；騎士的休息在回程）；`test_ac3_item4_…`（四題的主題、選項與 TX-Q-DIR-PLACE）；`test_ac3_item4_the_direction_question_may_stay_unanswered_…`；`test_ac3_items5_and_6_the_replanning`；`test_ac3_items7_to_9_…`；`test_ac3_items10_to_14_…`（`TX_EVALUATION_FAILED`、`TX_PLANNER_UNAVAILABLE`、`TX_REFUEL_UNSUPPORTED`、`TX_BREAK_UNPLACEABLE` 逐字；`FormBlocked` 時 transport 0 次，S26）；`test_ac3_items15_to_17` |
| (4) DM-5 | DM-5、RN-3、LM-6、LM-8 | fixture `counting`：每一次規劃的 transport 呼叫 ≤ 4（UNDERSTAND ≤ 1、REPLAN ≤ 2、EXPLAIN ≤ 1），每一份 `user_text` 在 transport 內以 `planner.llm.privacy` 的 `serialized_problem` 與 `outgoing_problem` 檢查並只計數（不保存文字）；`test_ac4_dm5_every_plan_of_every_case_sends_lm6_clean_texts_and_at_most_4_calls`（也證明計數能抓到外洩）；`test_ac4_dm5_the_transport_tells_the_steps_and_gives_the_replies_in_order`（用完、不認得的步驟、非字串的 `system` 都是 `api_error`）；`test_ac4_dm5_a_used_up_script_is_api_error_and_the_planner_is_unavailable`；`test_ac4_dm5_the_transport_keeps_no_user_text`；`test_ac4_dm5_a_script_holds_texts_and_failures_only`；`test_ac4_dm5_a_failure_reason_must_be_a_transport_reason`；`test_ac4_dm5_the_demo_planner_is_a_new_llm_planner_over_a_new_transport_each_time` |
| (5) DM-3 | DM-3、TL-5 | `test_ac5_dm3_every_injected_evidence_is_simulated`（17 個情境的注入證據都是 `simulated`／`simulated = true`，並通過 `validate_evidence`）；`test_ac5_dm3_the_injected_evidence_rows_of_the_results_are_simulated`；`test_ac5_dm3_the_synthetic_rule3_gives_rule_results_that_pass_the_check`（PASS、FAIL、UNKNOWN 都通過 `validate_rule_result`）；`test_ac5_dm3_the_synthetic_rule3_raises_only_at_the_given_departure`；`test_h4_the_synthetic_rule3_is_only_in_mtc_demo` |
| (6) DM-2 | DM-2、DD-APP-5 | `test_ac6_dm2_the_snapshots_are_only_in_one_mtc_demo_temporary_directory`（`mkdtemp` 只呼叫一次、前綴 `mtc-demo-`、位置在系統暫存目錄；所有以寫入模式開啟的檔案都在該目錄內，沒有 repo 內的路徑）；`test_ac6_dm2_running_every_case_adds_no_file_to_the_repository`（`git status --porcelain --untracked-files=all -- app tests` 在 17 個情境前後相同）；`test_ac6_dm2_the_temporary_directory_is_removed_at_exit` |
| (7) DM-1 | DM-1、E-3 | `test_ac7_dm1_every_coordinate_is_at_most_1_degree`（幾何、定義、加油站、三張配速表的全部軌跡、快照的形狀與請求位置、GPX 位元組，共數千點）；`test_ac7_dm1_every_place_name_starts_with_shifan`；`test_ac7_dm1_every_name_in_every_result_that_is_a_place_starts_with_shifan`；`test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter`（新 `app/` 檔案的全部字串常數與情境的全部文字）；`test_ac7_dm1_the_checks_catch_what_they_must`；`test_ac7_dm1_the_pace_trips_are_made_by_formula_and_nothing_is_read_from_data` |
| (8) E-4 | E-4 | autouse fixture `guard`（`tests/app_support.py` 的 `no_network_no_llm`）；`test_e4_the_network_guard_is_in_effect`；`test_e4_the_anthropic_client_counter_is_in_effect` |
| (8) E-8 | DD-APP-3、DD-APP-5 | `test_e8_dd_app3_the_imports_are_the_allowed_ones`；`test_e8_the_import_check_catches_what_it_must`；`test_e8_dd_app5_and_dd_app3_no_forbidden_name_and_no_mention_of_the_paid_or_http_clients`；`test_e8_dm2_mtc_demo_writes_only_in_the_snapshot_store`；`test_e8_get_route_is_called_only_in_snapshot_mode_or_for_target_gpx_bytes`；`test_e8_mtc_app_init_imports_no_submodule`；`test_e8_the_new_files_use_lf` |
| (8) E-9 | E-9 | `test_e9_importing_mtc_app_loads_no_llm_no_demo_and_no_skeleton`；`test_e9_importing_mtc_demo_loads_no_anthropic_no_skeleton_and_no_experiments`；`test_e9_the_check_catches_what_it_must` |
| DM-6 | DM-6 | `test_dm6_the_demo_backend`；`test_dm6_an_unknown_case_is_refused_without_echoing_it`；`test_dm6_a_clock_that_is_not_callable_is_refused`；`test_dm6_the_reprs_show_nothing_of_the_inputs`；`test_dm6_the_resolver_refuses_the_normal_mode_and_unknown_places` |
| C-2 的證據 | AS-4、SPEC-001 4.10 | `test_concern_rs6_the_backend_keeps_the_planner_text_out_of_explanation_text` |

## 7. E-1、E-3～E-9

- **E-1**：full pytest 第 10 節。沒有新增 xfail／skip；`tests/test_ui0_skeleton.py`、`tests/test_streamlit_theme.py` 與其他既有測試沒有修改並通過。
- **E-3**：示範資料與測試資料全部是合成的（第 4 節第 2 點；AC(7) 的測試）。diff 與本 worklog 中沒有真實軌跡、住家附近的座標、真實檔名或私人位置；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。
- **E-4**：第 6 節。測試期間 `anthropic.Anthropic` 的建構計數是 0（每個測試結束時核對）。
- **E-5**：見第 13 節的 `git diff --stat` 與 `git diff --name-only d264546..<subject> -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py`（空）。
- **E-6**：第 8 節。
- **E-7**：APP-1 的 AC(8) 沒有列 E-7；本 Ticket 新增的介面文字只有 BE-3 的七個名稱（與 record 逐字相同的測試）。模組說明與情境的標籤都沒有 P90／百分位數、官方警特報、與 Google Maps 比較、已驗證的啟發式或「檔案只留在電腦上」的說法；腳本化的結果在每個模組說明中都寫明不是語言模型的表現、不是實際執行。
- **E-8**、**E-9**：第 6 節。E-9 的子行程以 `python -I` 執行，明確把 `src` 與 `app` 加入 `sys.path`。另外觀測到（資訊，不是違反）：`import mtc_app.backend` 經由 `moto_copilot.planner.run`（→ `planner.assemble` → `routing`；→ `planner.evaluate` → `pace`）間接載入 `moto_copilot.ingest`、`moto_copilot.pace`、`moto_copilot.routing.valhalla` 與 `urllib.parse`，沒有載入 `moto_copilot.routing.http_transport`、`moto_copilot.planner.llm` 或 `anthropic`。DD-APP-3 限制的是 `app/` 程式自己的匯入（AST），見 C-6。

## 8. E-6：H-3、H-2、H-4 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節的清單；self-verification，不是 audit）

**H-3（判定 3.3 第 3、4 項）**
- 示範的每一個模組說明都寫明：資料是合成的、Planner 的回覆是預先寫好的腳本、結果只展示程式如何處理這些回覆，不是語言模型的表現、不是實際執行、不是 AB-1／AB-9、E1 Lite 或 E2 的結果（`mtc_demo/__init__.py`、`fixtures.py`、`scripted.py`、`cases.py`、`backend.py`）。
- 示範用的合成規則 3 的說明寫明「NOT an implementation of rule 3」（測試核對）。
- 每個情境的 `label` 以「示範：」開頭（`DemoCase` 建構時檢查，測試核對）；注入的證據都標 `simulated`（AC(5)）。
- 本 worklog 對結果的陳述只限測過的情境；沒有把示範的結果寫成實際表現。沒有任何 PASS 是推測得到的：第 10 節的 pytest 是實際執行的輸出。

**H-2（判定 3.2 第 1、3、4 項）**
- 第 1 項（寫出位置）：`mtc_demo` 的唯一寫檔是 DM-2 的 `SnapshotStore`（`mkdtemp(prefix="mtc-demo-")`，系統暫存目錄）；AST 測試證明寫入相關的呼叫（`mkdtemp`、`mkdir`、`put`、`rmtree`、`register`）只在 `fixtures.snapshot_store` 與 `_remove_directory` 中；執行測試證明以寫入模式開啟的檔案都在該目錄中、repo 的 `app/`、`tests/` 前後沒有新檔。`mtc_app` 沒有任何寫檔或讀檔（正式後端以計數證明 0 次開檔）。沒有任何程式依使用者輸入的路徑開檔（FI-6）：示範的目標 GPX 是 `fixtures` 中產生的位元組。
- 第 3 項（送給 transport 的內容）：送出的每一份文字都在 transport 內以 `planner.llm.privacy` 的兩項檢查通過（AC(4)，17 個情境全部）；transport 不保存 `user_text`（`__slots__` 只有回覆清單與計數，測試核對）。合成的座標只存在快照與 resolver 中，不在送出的文字與結果中（`assert_no_location` 以座標的文字形式掃描每一個結果與追問）。
- 第 4 項（fixture 中的座標）：全部座標是 0°N、0°E 附近以公式產生的值，絕對值遠小於 1 度（測試核對數千點）；地名全部以「示範」開頭；沒有 `.gpx` 的路徑或磁碟代號（測試核對全部字串常數與情境文字）。`fixtures.py` 沒有讀任何檔案，沒有匯入 `tests/` 或 `experiments/`。
- `git ls-files -- 'data/*' '.env' | wc -l` 是 0；本 Ticket 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程。

**H-4（判定 3.4 第 1 項）**
- 產生 RuleResult 的程式只有 `mtc_demo/fixtures.py` 的 `_DemoRule3`（測試核對：`app/` 中只有這個檔案用到 `reason_code_entry` 或規則的 reason code）；`mtc_app` 沒有任何判定。它的結果經過 `planner.evaluate` 的 `validate_rule_result` 檢查（產品程式不變），PASS／FAIL／UNKNOWN 都通過；拋出例外時後端是 `evaluation_failed`（AC(3) 第 (9) 項），不是 PASS 或預設值。
- 示範後端不決定任何計畫狀態、`result_kind` 或規則結果：每一個 Outcome 都由 `run.start_plan`／`continue_plan` 產生（AC(3) 以 `isinstance` 判斷，沒有自行建構任何 Outcome）。示範 resolver 在一般模式、未知地點或不符的 GPX 參照時回傳路線錯誤代碼，不回退到其他路線（測試核對）。

## 9. Mutation checks（暫時性；self-verification，不是 audit）

方法：scratchpad 的腳本對一個檔案作一處替換，執行 `tests/test_app_backend.py` 中指定的測試（`-k`，`-x`），再把檔案逐位元組還原（以 SHA-256 核對）。全部做完之後，`fixtures.py` 的 SHA-256 與修改前相同（`60b0d148…37d5`），其他檔案由腳本以 SHA-256 核對還原；之後的 full pytest（第 10 節）在還原後的檔案上執行。

| ID | 檔案 | Mutation | 結果 |
| --- | --- | --- | --- |
| M1 | `mtc_app/backend.py` | `readiness()` 少最後一個代號 | KILLED（`test_ac1_be2_…`） |
| M2 | `mtc_app/backend.py` | BE-3 的「個人配速表」改一個字 | KILLED（`test_ac1_be3_…`） |
| M3 | `mtc_app/backend.py` | 正式後端的 `new_context` 回傳 None 而不拒絕 | KILLED |
| M4 | `mtc_app/backend.py` | 拿掉計時路段數與 `n_segments` 的核對 | KILLED（`…timed_segments_that_differ…`） |
| M5 | `mtc_app/backend.py` | 以衍生列自己的 `seg_category` 分類 | KILLED（`test_ac2_be4_…`） |
| M6 | `mtc_app/backend.py` | `total_km` 以全部列而不是計時路段計算 | KILLED（`…only_the_pace_trips…`） |
| M7 | `mtc_app/backend.py` | `rows = None` 時 `total_km = 0.0` | KILLED（`…without_rows…`） |
| M8 | `mtc_app/backend.py` | `ProfileSummary` 的 `repr` 加上 `pace_version` | KILLED（`…repr_has_no_trip…`） |
| M9 | `mtc_demo/scripted.py` | 腳本用完時回傳空字串而不是 `api_error` | KILLED（`test_ac4_dm5_…`） |
| M10 | `mtc_demo/scripted.py` | 不認得的步驟不計數 | KILLED（`…tells_the_steps…`） |
| M11 | `mtc_demo/fixtures.py` | 注入的證據改為 `snapshot`（沒有 `snapshot_at`） | KILLED，但是由後端的 `StationInputs` 證據檢查在收集測試時擋下（fail closed），不是 AC(5) 的斷言 |
| M11b | `mtc_demo/fixtures.py` | `simulated` 改為 false（類型仍是 `simulated`） | KILLED，同樣由後端的證據檢查（V-9）在收集時擋下 |
| M11c | `mtc_demo/fixtures.py` | 改為合法而非模擬的證據（`local_config`、`simulated = false`；手動執行，同樣還原） | KILLED（`test_ac5_dm3_every_injected_evidence_is_simulated`、`…rows_of_the_results_are_simulated`） |
| M12 | `mtc_demo/fixtures.py` | 合成規則 3 永不拋出例外 | KILLED |
| M13 | `mtc_demo/fixtures.py` | 暫存目錄的前綴改為 `mtc-` | KILLED（`test_ac6_dm2_…`） |
| M14 | `mtc_demo/fixtures.py` | 一座加油站的名稱不以「示範」開頭 | KILLED（`test_ac7_dm1_…`） |
| M15 | `mtc_demo/fixtures.py` | resolver 接受一般模式 | KILLED（`…resolver_refuses…`） |
| M16 | `mtc_app/backend.py` | `_raise` 不清除 `__context__` | KILLED（`…inside_a_handler`） |
| M17 | `mtc_demo/backend.py` | 同一個情境重用同一個 `LlmPlanner` | KILLED（`…new_llm_planner…`） |
| M18 | `mtc_app/backend.py` | 匯入 `mtc_demo.scripted` | KILLED（`test_e8_dd_app3_…`） |
| M19 | `mtc_demo/cases.py` | 情境 (3) 的第二個加油改在 CP02（同一程） | KILLED（`test_ac3_item3_…`） |
| M20 | `mtc_app/backend.py` | `FormExtras` 接受大寫十六進位 | KILLED（`test_be5_…`） |
| M21 | `mtc_demo/fixtures.py` | 一座加油站的座標放大 100 倍（> 1 度） | KILLED（`…every_coordinate…`） |
| M22 | `mtc_demo/fixtures.py` | 路況一律有來源 | KILLED（item (2)：規則 4 不再 UNKNOWN） |

沒有 SURVIVED 的 mutant。M11、M11b 顯示後端本身就拒絕不一致的證據；AC(5) 的斷言由 M11c 證明有效。

## 10. E-1：full pytest

在 subject `7cb3701` 的檔案上（mutation 全部還原之後）執行 `.venv/Scripts/python.exe -m pytest -q`，完整輸出如下（最後一行 `exit=0` 是外層記錄的結束碼）。結果：**10261 passed**，沒有 failed、error、xfail 或 skip。其中 `tests/test_app_backend.py` 單獨執行是 118 passed。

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
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 16%]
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
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 77%]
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
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 87%]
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
.....................................                                    [100%]
10261 passed in 405.22s (0:06:45)
exit=0
```

## 11. Concerns

| ID | Concern | 影響 | Owner |
| --- | --- | --- | --- |
| **C-1** | **DD-APP-3 與 BE-4 的匯入。** DD-APP-3 列出 `mtc_app` 可以匯入的模組，其中沒有 `moto_copilot.pace`（也沒有把它列為不匯入）；BE-4 寫 `profile_summary_from`（在 `mtc_app/backend.py`）「只由 `pace.timed_rows(rows, header["trip_ids"])` 計算」。兩者同時成立的唯一讀法是 BE-4 為 `backend.py` 特別允許 `pace`，所以 `backend.py` 以 `from moto_copilot.pace import classify, timed_rows` 匯入（`classify` 見 D-1）；E-8 的 AST 測試把這一項寫成唯一的例外（只限 `backend.py`、只限這兩個名稱）。執行時這不載入新的模組：`moto_copilot.planner.run` 本來就載入 `moto_copilot.pace`（第 7 節 E-8）。**請 DA 確認**：(a) 這個讀法；(b) `classify` 是否可以（或應改為在 `backend.py` 內依 `category_scheme` 自行分類，或改由呼叫者傳入）。不改變任何行為；只影響匯入的白名單 | 不阻擋本 Ticket；若 DA 改判，修改 `backend.py` 的分類一處與 E-8 的白名單 | **Design Authority** |
| **C-2** | **RS-6 與已 phase-accepted 的後端不一致（影響 APP-3）。** RS-6 寫「`planner_text_status == "attached"` 時，`explanation.text` 必須以 `planner_text` 結尾；…`attached` 而 `text` 不以 `planner_text` 結尾是程式錯誤（ER-1）」。但後端（`planner.assemble.rule5_gate`，AS-4）與 SPEC-001 4.10（`planner_text`：「顯示在 `text` 之後」；`rule5` 檢查「`text` 加上附加的 `planner_text`」）的 `explanation.text` 只是模板，`planner_text` 不在其中。照 RS-6 字面實作，每一個 `attached` 的結果都會成為 TX-APP-INTERNAL。證據：`test_concern_rs6_the_backend_keeps_the_planner_text_out_of_explanation_text`（情境 (1)：`text` 以道路名稱結尾，不以 `planner_text` 結尾）。**APP-3 實作 RS-6 之前需要 DA 的裁決**（例如改為「模板是 `text`，補充說明是 `planner_text`」） | 不影響 APP-1；阻擋 APP-3 的 RS-6 部分 | **Design Authority**（之後 APP-3） |
| C-3 | **BE-1 加上 `now()`；正式後端的 `form_extras()` 回傳 `FormExtras(None, None)`。** SS-1「`now` ＝ 後端的時間來源」與 DM-6 的 `clock` 需要一個方法，BE-1 的清單沒有它（D-2）。AC(1)「其他方法回傳 None」與 BE-1 的型別 `form_extras() -> FormExtras` 不同，依型別回傳兩個欄位都是 None 的 `FormExtras`（D-3） | APP-2 的 SS-1 使用 `backend.now()` | Design Authority（確認）；APP-2 |
| C-4 | **RS-13 的加油站列需要的資料。** `fuel_plan.checkpoints` 依 FU-1 只有起點、計畫加油的加油站、折返點與終點，而且沒有名稱；所以 (a)「同一座加油站在去程與回程各一列」只在兩程都計畫加油時出現（情境 (3) 因此以 REPLAN 在兩程的同一座加油站加油）；(b) 以 `checkpoint_label(None, "fuel_station", checkpoint_id)` 顯示時是「加油站（RS-…-CP04）」，會把檢查點代號顯示在畫面上。名稱目前只出現在 `change_summary` 與說明的模板中 | APP-3 的 RS-13 | Design Authority（之後 APP-3） |
| C-5 | **REPLAN 腳本中的檢查點代號是常數**（`RS-0d274224ac-CP02`、`CP03`、`CP04`、`CP06`），由合成快照的雜湊與路線目錄決定。後端的快照或目錄規則改變時它們會失效；測試 (3)、(5)、(6) 會失敗而不會默默通過（M19 證明） | 維護 | APP-1（之後修改 `cases.py` 的人） |
| C-6 | **間接載入的模組。** `import mtc_app.backend` 經 `planner.run` 間接載入 `moto_copilot.ingest`、`pace`、`routing.valhalla` 與 `urllib.parse`（沒有 `http_transport`、`planner.llm`、`anthropic`）。DD-APP-3 限制的是 `app/` 自己的匯入，E-9 列出的模組都不在其中；只記錄 | 無 | Design Authority（知悉） |
| C-7 | **示範的日期。** 合成的暮光終與加油站營業時間都在 2026-11-22，情境預填這一天；騎士在示範入口改日期時，後端照合成輸入判定（例如營業時間不適用、規則 1 依那一天的暮光終），結果仍由後端產生，但可能令人意外。TX-APP-DEMO-SCRIPT 已說明修改後的結果可能不同 | APP-2 的示範說明 | APP-2；Design Authority（知悉） |
| C-8 | **E-9 的 `mtc_app.page`。** `page.py` 屬 APP-2；本 Ticket 以 `mtc_app` 的現有模組執行 E-9（D-10）。APP-2 需要以 `mtc_app.page` 與 `main` 重跑 | APP-2 | APP-2 |

## 12. NOT VERIFIED／NOT RUN

- **NOT RUN**：真實 API、真實 Planner、真實路線服務、真實資料（W-PLN-LIVE、G-SRC、W-VAL-R3、RB-7）；AB-1、AB-9、E1 Lite、E2。本 Ticket 不需要也沒有執行它們。
- **NOT RUN**：Streamlit 的實際啟動與 AppTest（APP-2、APP-4 的範圍）。
- **NOT VERIFIED**：示範情境在真實資料或真實 Planner 上的表現（不適用：示範只用合成資料與腳本）。
- 「全部座標 ≤ 1 度」「全部地名以示範開頭」「沒有 `.gpx` 路徑」的宣稱只限第 6 節 AC(7) 測試掃描的範圍：`fixtures` 的幾何、定義、加油站、三張配速表的軌跡、DM-2 的三份快照、目標 GPX 位元組、新 `app/` 檔案的全部字串常數與情境文字，以及情境 (1) 的結果中的地點與道路名稱。
- LM-6 的檢查只限 17 個情境（加上情境 (4) 的另一組回答）實際送出的文字。

## 13. Audit status、交付與 remaining work

- **Audit status**：Formal，每票 independent audit 是必要的（Bindings 第 5 節；高風險類別 H-3、H-2、H-4）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與 mutation checks 不是 audit。
- **交付**：實作 commit **`7cb3701`**（`[Modify] – Add the APP-1 backend seam and the synthetic demo backend`），本 worklog 在其後的 record-only commit。沒有 push。staged 清單在 commit 前核對：沒有 `.env`、GPX、`data/`、run record 或 `docs/review/ui-delta-review-20261120.zip`。
- **E-5**：`git diff --stat d264546..7cb3701`（`run-20261121-oc1-run5.md` 的一行是 Orchestrator 的 record-only commit `78ed355`，不是本 Ticket 的變更）：

```text
 app/mtc_app/__init__.py                            |    4 +
 app/mtc_app/backend.py                             |  257 +++++
 app/mtc_demo/__init__.py                           |    5 +
 app/mtc_demo/backend.py                            |  129 +++
 app/mtc_demo/cases.py                              |  210 ++++
 app/mtc_demo/fixtures.py                           |  477 ++++++++
 app/mtc_demo/scripted.py                           |  105 ++
 .../records/run/run-20261121-oc1-run5.md           |    3 +-
 tests/app_support.py                               |   69 ++
 tests/test_app_backend.py                          | 1215 ++++++++++++++++++++
 10 files changed, 2473 insertions(+), 1 deletion(-)
```

  `git diff --name-only d264546..7cb3701 -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 是空的（0 行）；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。commit 中的每一個檔案都是 LF（`git cat-file -p` 的內容沒有 CR）。
- **結案前的 binding 掃描**：agentId `a836d0138b120127e` 的 jsonl，(model, effort) 集合是 `{(claude-opus-5-5, high)}`，212 則（只有一個元素）。
- **Remaining work**：C-1、C-3 待 DA 確認；C-2、C-4 在 APP-3 之前需要 DA 的裁決；APP-2～APP-4 依 SPEC-APP 第 6 節。

## 14. 結案（R-39-1）

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 9 之後），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改；不需要 R2（DA record 第 3.1 節）。

| 項目 | 內容 |
| --- | --- |
| R1 | `primary_reviewer`：原 mapping 是 Codex `gpt-6.1-sol`／`high`（事件 6），當次因 usage limit 不可用，依 Bindings 第 3.1 節 R-PR 改為 Claude path（事件 7）：`gov-primary-reviewer`（`claude-opus-5-5`／`high`，fresh，agentId `a075e2a307dfb6df5`；派工者觀測 86 則，集合只有一個元素，符合；事件 8）。Record `docs/governance/records/audit/issue-39-c1-r1.md`（commit `93b5bdb`，SHA-256 `464d49946ef80d100430dfa48f44f45b2df35b29956ed9ccafe40c585f734056`）。Subject `6576b8e`，BASE `78ed355`。**`Verdict: PASS`**：沒有 blocking finding；AC(1)～AC(8)、E-1～E-9（APP-1 適用的部分）、H-3／H-2／H-4 的 §5 最低核對都符合；full pytest `10261 passed`（R1 的 K7）。C-1、C-2、C-3a、C-4 → routing signals RS-APP1-1～4（＝ RS-39-01～04）；C-3b、C-5～C-8 在契約內；non-blocking 的 OBS-1、OBS-2。R1 與 Executor 同為 `claude-opus-5-5`：無 model diversity，不主張 diversity |
| DA（RS-39-01～04） | `docs/governance/records/decisions/decision-20261121-issue39-qda.md`（SHA-256 `e3128eba5d33db969c85b823bb36ec94d8889398ce05da4c4b6bc7239579b32d`）第 1～5 節與 `derivation-spec-app.md` §13 的 **CL-APP-1～CL-APP-5**（commit `5f49121`，事件 9）。裁決：不是 E-DA/D2，沒有 escalation，不需要 acceptor；**APP-1 不需要程式或測試的修改，不需要 R2**；唯一的要求是本節（R-39-1，record-only，orch-default §7 P7，不改變受審 subject 的 identity） |
| Executor binding | 派工者核對本 Executor（agentId `a836d0138b120127e`）：事件 4、5 觀測 (`claude-opus-5-5`, `high`)，集合只有 1 個元素，符合（R1 record 第 0 節(b) 引用 214 則）。第 2、13 節的計數是撰寫當時的自我觀測。本節撰寫前再次自我觀測，集合仍只有 `(claude-opus-5-5, high)` 一個元素 |

**本 Ticket 在任何階段都沒有任何真實 API 呼叫**：示範後端與測試的 Planner 一律是 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程中沒有載入 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有網路請求，沒有讀 `.env`、任何憑證或環境變數，沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程，沒有執行 `experiments/` 下的任何腳本。所有 Planner 的回應都是預先寫好的腳本，只證明程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。示範資料全部是合成的。

### 14.1 R-39-1：Concerns 與 observations 的最後處置（以本節為準，取代第 11 節的 owner 欄）

| 項目 | R1 的判定 | DA 的處置（`decision-20261121-issue39-qda.md`） | 最後狀態 |
| --- | --- | --- | --- |
| **C-1**：`mtc_app/backend.py` 匯入 `moto_copilot.pace` 的 `timed_rows`、`classify` | Routing signal RS-APP1-1 | 第 2.1 節，**CL-APP-1**：BE-4 是 DD-APP-3 的例外，只限 `app/mtc_app/backend.py`、只限 `from moto_copilot.pace import timed_rows, classify`；`classify` 包含在例外內；`mtc_app` 的其他模組不匯入 `pace` | **DA 已裁決，結案**。APP-1 的實作與 E-8 的白名單已照此（`test_e8_dd_app3_the_imports_are_the_allowed_ones`、`test_e8_the_import_check_catches_what_it_must`）；APP-2 承接 R-39-APP2-2 |
| **C-2**：RS-6 與 AS-4／SPEC-001 4.10 不一致 | Routing signal RS-APP1-2 | 第 2.2 節，**CL-APP-2**：RS-6 更正為「說明區先顯示 `explanation.text`（固定模板）；`attached` 時在它之後顯示 `planner_text` 與「Planner 的補充說明」」；刪除「`text` 不以 `planner_text` 結尾是程式錯誤」一句 | **DA 已裁決，結案**（對 APP-1）。RS-6 的實作交給 APP-3（R-39-APP3-1）；APP-1 沒有要修改的地方 |
| **C-3**：BE-1 的 `now()`（C-3a）；`ProductBackend.form_extras()` 回傳 `FormExtras(None, None)`（C-3b） | C-3a：routing signal RS-APP1-3；C-3b：在契約內 | 第 2.3 節，**CL-APP-3**：BE-1 加入 `now() -> datetime`（有時區），接受；`ProductBackend.now()` 回傳目前的 `+08:00` 時間，接受；`DemoBackend.now()` 回傳 `clock()`；C-3b 同意 R1，在契約內 | **DA 已裁決，結案**。APP-1 的實作已照此；APP-2 承接 R-39-APP2-1 |
| **C-4**：`fuel_plan.checkpoints` 沒有站名 | Routing signal RS-APP1-4 | 第 2.4 節，**CL-APP-4**：v1 接受 TX-CPLABEL 的標籤（加油站是「加油站（{checkpoint_id}）」）；RS-13 的欄位對齊 G3 的原表格，`NOT_APPLICABLE` 改為「不適用」；站名需要後端新增欄位，是新的 work item **TI-APP-FUELNAME-1**（owner DA；不是 APP-3 的範圍，也不是完成 OC-1 所必需） | **DA 已裁決，結案**（對 APP-1）。RS-13 的實作交給 APP-3（R-39-APP3-2）；TI-APP-FUELNAME-1 tracked（DA） |
| **OBS-1**（Low）：`tempfile` 第一次決定暫存目錄時的探測檔不在 `mtc-demo-` 目錄內；DM-2 的寫出位置測試只替換 `builtins.open`／`io.open` | Non-blocking | 第 2.5 節，**CL-APP-5**：DD-APP-5、DM-2 的「唯一的寫檔」指 app 自己的寫入，標準函式庫的探測檔是已知例外；APP-1 不需要修改 | **Tracked**：要陳述「沒有其他寫檔」時依 R-39-APP4-1（APP-4 Executor）。本 worklog 第 8 節「`mtc_demo` 的唯一寫檔是 DM-2 的 `SnapshotStore`」的陳述，依 CL-APP-5 讀為「app 自己的寫入」 |
| **OBS-2**（Low）：`profile_summary_from` 只接受 `curv-tercile-<N>-<N>`（各 1～4 位數） | Non-blocking | 第 2.1 節第 3 點、**CL-APP-1**：fail closed，可以接受 | **Tracked**：**R-39-CONF-1**（W-APP-CONF／G-ING；加入 TI-APP-CONF-1、TI-APP-ING-1）：接上真實配速表時核對表頭的 `category_scheme` 在 CL-APP-1 的範圍內，必要時改用與 `routes.parse_category_scheme` 相同的規則；以騎士的真實資料核對需要 acceptor（RB-7） |

### 14.2 C-5～C-8 的最後 owner

| 項目 | R1 的判定 | 最後 owner |
| --- | --- | --- |
| C-5：REPLAN 腳本中的檢查點代號是常數 | 在契約內；維護事項 | 之後修改 `app/mtc_demo/cases.py` 的 Executor（快照或路線目錄規則改變時，`test_ac3_*` 會失敗而不會默默通過） |
| C-6：`planner.run` 間接載入 `ingest`、`pace`、`routing.valhalla`、`urllib.parse` | 在契約內；給 DA 知悉 | Design Authority（知悉；DA record 第 2.1 節第 4 點引用）；不需要動作 |
| C-7：示範的日期固定為 2026-11-22 | 在契約內 | APP-2 Executor（TX-APP-DEMO-SCRIPT 的示範說明） |
| C-8：E-9 的 `mtc_app.page` | 在契約內 | APP-2 Executor（以 `mtc_app.page` 與 `main` 重跑 E-9） |

### 14.3 交給之後 Tickets 的要求（DA record 第 3.2 節；依 TI-CON-PLN-R29 放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-39-APP2-1 | APP-2 | SS-1 的 `now` 一律取自 `backend.now()`（CL-APP-3）；不在頁面程式中另外讀時鐘 |
| R-39-APP2-2 | APP-2 | E-8 的 AST 白名單：`mtc_app` 中只有 `backend.py` 可以匯入 `moto_copilot.pace`，而且只限 `timed_rows`、`classify`（CL-APP-1）；`page.py`、`session.py`、`form.py`、`texts.py` 不匯入它 |
| R-39-APP3-1 | APP-3 | RS-6 依 CL-APP-2 實作；AC(4) 讀成：`attached` 時畫面依序有 `explanation.text`、`planner_text` 與「Planner 的補充說明」；`rejected` 時畫面上沒有被拒絕的文字、沒有任何提示 |
| R-39-APP3-2 | APP-3 | RS-13 依 CL-APP-4 實作（欄位、表格說明、標籤、TX-APP-STATION 的「不適用」）；畫面上的加油站標籤等於 `checkpoint_label(None, "fuel_station", checkpoint_id)`；不從 PlanResult 以外的地方取站名 |
| R-39-APP4-1 | APP-4 | 若陳述「app 沒有其他寫檔」，以 `sys.addaudithook` 觀測 `open` 與 `os.open` 的寫入，並把 `tempfile` 的探測檔列為已知例外（CL-APP-5）；否則不作這個陳述 |
| R-39-CONF-1 | W-APP-CONF／G-ING（tracked） | 見 14.1 的 OBS-2 |

Tracked item：**TI-APP-FUELNAME-1**（DA；FuelCheckpoint 的站名，需要修改已 phase-accepted 的 `plan/`、`sources/`、`planner/`，開始前由 DA derive）。

### 14.4 最後狀態

- **受審 subject**：`6576b8e`（實作 `7cb3701`，worklog `6576b8e`）；R1 在這個 subject 上 `Verdict: PASS`，之後沒有程式或測試的變更。本節是其後的 record-only commit。
- **pytest**：`.venv/Scripts/python.exe -m pytest -q` → **`10261 passed`**（第 10 節，Executor 在 `7cb3701` 的檔案上執行；R1 的 K7 在 `6576b8e` 獨立重跑，`10261 passed in 397.39s`）。本節沒有重跑（只修改 worklog）。
- **E-5**：第 13 節；R1 的 K2～K5 以 BASE `78ed355` 重算，不得修改的路徑與 FM-6 都沒有變更。
- **沒有任何真實 API 呼叫**（見本節開頭）；沒有 push。
- **Audit status**：Formal 的每票 independent audit（R1）已完成，`Verdict: PASS`，沒有 blocking finding；routing signals 已由 DA 裁決。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 14.5 NOT VERIFIED／NOT RUN（最後）

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源（暮光終、加油站、路況）與規則 3 的產品實作 | NOT RUN（G-SRC 未 ready；W-VAL-R3、W-CON-WX BLOCKED） | DA（G-SRC derivation）；acceptor（RB-3、氣象署授權碼） |
| 真實 GPX、真實 Profile、住家附近的位置在介面與後端接縫上的表現（NV-APP-REAL） | NOT VERIFIED | acceptor（RB-7 的逐路徑授權） |
| 真實配速表的 `category_scheme` 是否在 CL-APP-1 的範圍內（R-39-CONF-1） | NOT VERIFIED | DA（W-APP-CONF／G-ING 的 derivation）；以真實資料核對需要 acceptor（RB-7） |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor（正式實驗只在使用者指示下執行） |
| Streamlit 的實際啟動、AppTest、瀏覽器檢查 | NOT RUN（APP-2～APP-4 的範圍） | 不需要額外 authority；由 Orchestrator 依 SPEC-APP 派工（APP-4 的瀏覽器檢查若缺能力記為 BLOCKED，由 Orchestrator route） |
| 「app 沒有其他寫檔」的完整陳述（含 `os.open` 層級） | NOT VERIFIED（APP-1 只以 `builtins.open`／`io.open` 觀測；CL-APP-5 的已知例外） | 不需要額外 authority；APP-4 Executor 依 R-39-APP4-1 |

「座標 ≤ 1 度」「地名以示範開頭」「沒有 `.gpx` 路徑」與 LM-6 的結論，仍只限第 12 節列出的測試範圍。
