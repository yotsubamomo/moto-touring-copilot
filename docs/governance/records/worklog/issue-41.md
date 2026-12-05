# Worklog — Issue #41（SPEC-APP APP-3）結果的呈現（`app/mtc_app/results.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #41（SPEC-APP APP-3），OC-1 第五個 Formal run `run-20261121-oc1-run5` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **以第 15 節為準：targeted correction（R-41-1～R-41-4）之後回報 `DONE`**，full pytest 0 failed。第一次回報是 **`BLOCKED`（部分）**：RS-1～RS-19 與全部 follow-ups 已實作並以本 Ticket 的 85 項測試通過；**full pytest 有 2 項既有測試失敗**（第 12 節 C-0：APP-2 的兩個斷言寫定了 APP-2 的佔位結果區，與 §6.3 的範圍及 E-1「既有測試不修改」不能同時成立）。另有兩個需要 Design Authority 裁決的語義缺口（Q-2、Q-3），目前以標明為暫定的做法實作。Required authority = **Design Authority**。Independent audit（R1）尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run5-app`；Ticket BASE＝派工時的 HEAD `635b077`。實作與本 worklog 的 commit 見第 13 節 |
| 日期 | 2026-11-21 |

**本 Ticket 沒有任何真實 API 呼叫。** 測試與示範的 Planner 一律是示範後端的 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（`tests/app_support.py` 的假模組建構計數在每個測試結束時核對為 0），E-9 的子行程中 `sys.modules` 沒有 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有網路請求（guard 擋下 `socket.socket.connect` 與 `socket.create_connection`，Windows 的 `socketpair` 只連到自己，CL-APP-8）；沒有啟動 Streamlit 伺服器（只用 AppTest）；沒有讀 `.env`、任何憑證或環境變數；沒有任何支出。所有 Planner 的回應都是預先寫好的腳本，只展示程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。畫面與測試的資料全部是合成的。

## 1. Contract reference

- **Ticket**：Issue #41 的內文。scratchpad 原文檔 `issue5-app-3-body.md` 以 `sha256sum` 重算為 `eee735b0a3ece343f0303103b2ac80567ac6bad715dbc40ae271da88d7880341`，與派工內容的值相同。內文是 `derivation-spec-app.md` 第 6.0、6.3 節（Issue 引用 commit `726c32e`）。沒有呼叫 GitHub。
- **Spec**：SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`），讀了全文。特別依據：第 4.8 節 RS-1～RS-19；第 4.9 節 ER-1～ER-4；第 4.10 節（文字與用語）；第 6.0、6.3、9.2 節；**第 13 節 CL-APP-1～CL-APP-13**（Issue 建立之後追加；與上文衝突時以第 13 節為準）。
- **Follow-ups（TI-CON-PLN-R29；派工 pack 附上，屬本 Ticket 的契約）**：
  - `decision-20261121-issue39-qda.md` 第 3.2 節：**R-39-APP3-1**（RS-6 依 CL-APP-2：先 `explanation.text`，`attached` 時其後 `planner_text` 與「Planner 的補充說明」；原「程式錯誤」一句刪除）；**R-39-APP3-2**（RS-13 依 CL-APP-4：欄位、表格說明、`checkpoint_label(None, "fuel_station", id)`、`NOT_APPLICABLE`「不適用」）。
  - `decision-20261121-issue40-qda.md` 第 3.2、7.5 節：**R-40-APP3-1**（`texts.py` 只增加常數）；**R-40-APP3-2**（CL-APP-7 第 2.2 節的表，逐字）；**R-40-APP3-3**（AppTest 用 `tests/app_support.py` 的 guard 與 `socketpair` fixture，CL-APP-8）；**R-40-APP3-4**（session state 只經 `mtc_app.session` 的常數，CL-APP-11）；**R-40-APP3-5**（新哨兵在 0°N、0°E 附近，並斷言 `plan.has_coordinate_pair`，CL-APP-12）；**CL-APP-13**（`app/` 的 callback 不處理使用者輸入）。
  - Run 4（`decision-20261121-spec-pln-phase-acceptance.md` 第 6 節）：**R-PLN-APP-3**（不顯示、不記錄 `rule5_log[*].untraceable_values`；非 `plan` 結果不顯示計畫狀態）；**TI-PLN-UX-1**（Q-ACC-APP-1 未回覆：照 U-16 現行文字，含引號內是空的情形，不新增文字）。
  - 前票 worklog：`issue-39.md` 第 14 節、`issue-40.md` 第 15、16 節（C-1 的標籤、C-6 的部分畫面）。
- **建立在其上（唯讀，沒有修改）**：APP-1 的 `app/mtc_app/backend.py`、`app/mtc_demo/*`；APP-2 的 `app/main.py`、`app/demo.py`、`app/mtc_app/{form,session}.py`；`src/moto_copilot/planner/run.py`、`planner/assemble.py`（`route_error`、`rule5_gate`、`plan_result`）；SPEC-001 4.1～4.13 與 §8；`plan.texts`、`plan.tables`、`plan.display`；G3 的 `docs/ui/UI_DESIGN.md`、`UI_FLOW.md`、`prototype/index.html`（第 355、560～760 行）與 `docs/ui/UI_CR01_DELTA.md` 第 6～9 節。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；run record 第 1 節。
- **讀過的教訓**（派工內容）：不回顯輸入、引文、座標或模型輸出；畸形輸入 fail closed；「所有輸入」的宣稱只限於測過的範圍；模擬的證據一律標示為模擬。

## 2. Executing role and binding reference

- **角色與派工**：`executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ae32243550de739e9.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`（description「Executor: APP-3 (#41)」）。
- **自我觀測**：agentId `ae32243550de739e9`；實作中途以 Bindings 3.6 的方法掃描 jsonl，集合是 `{(claude-opus-5-5, high)}`，127 則（只有一個元素）；結案前的掃描見第 13 節。這是自我觀測，正式核對由派工者進行。
- **Bounded assignments**：沒有使用（沒有派工任何 subagent）。

## 3. 範圍與排除

- **新增或修改**（全部在 §6.3「範圍」、CL-APP-7 與 §6.0 允許之內）：
  - `app/mtc_app/results.py`（新增；RS-1～RS-19）；
  - `app/mtc_app/page.py`：**只改一處**——APP-2 的佔位函式 `render_plan_result`（只顯示 TX-APP-IDLE）換成 `from .results import render_plan_result`（§6.3「把 APP-2 留下的結果區位置換成呼叫 `results.py`（只改那一處）」）。名稱不變，所以 `render_outcome` 的呼叫、ER-1 的 `try` 與 APP-2 以 monkeypatch `P.render_plan_result` 的測試都不受影響；
  - `app/mtc_app/texts.py`：**只在檔尾增加**一節常數（R-40-APP3-1；既有常數一字未改，`git diff` 只有增加的行）；
  - `tests/test_app_results.py`（新增）；
  - `tests/app_support.py`：只增加（模組說明一行；檔尾一節 `RESULTS`、`RESULT_SCRIPT`、`result_test`）；
  - 本 worklog。
- **沒有修改**：APP-1、APP-2 的其他檔案（`backend.py`、`form.py`、`session.py`、`__init__.py`、`main.py`、`demo.py`、`app/mtc_demo/*`）；`src/`、`experiments/`、`app/ui0_*.py`、既有測試（含 `tests/test_app_page.py`；見 C-0）、`tests/conftest.py`、`tests/routing_synthetic.py`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`、run record 與其他 records。FM-6 的 16 個檔與分析計畫檔不觸及；`ingest/`、`pace/`、`experiments/e1_lite/` 下沒有新增 `.py`。
- **排除**（§6.3）：天氣表的實際內容（W-CON-WX；v1 的候選 `weather` 一律是空清單）；知識庫的出處內容（W-PLN-KB；`citations` 只提供顯示）。

## 4. Work performed

1. **`results.py`**：`render_plan_result(result, result_meta, *, mode, route_area, trip_tab, validation_tab)`（APP-2 D-2 的介面）依 `result_kind` 分派（RS-1）：
   - `plan`：路線確認區塊（RS-3、RS-5）；Trip Result 依 DELTA §8 的順序（RS-4：狀態標籤、CONDITIONAL 的待確認事項與 TX-APP-SELF-CHECK、四張卡片、來回行程的 TX-APP-ROUND-ARRIVAL、`TX_ETA_NOTE`、`margin_basis = "default"` 時 `TX_DEFAULT_MARGIN`、路線摘要、涵蓋比例；RS-6 說明；RS-12 採用的條件；RS-13 加油安排；RS-14 天氣；RS-11 來源證據）；Validation & Replanning：推薦候選的逐條規則結果（RS-15）、最終輸出的驗證（RS-18）、全部候選（RS-16）、重新規劃紀錄（RS-17）。
   - `infeasible`：路線確認區塊；RS-7（Trip Result：INFEASIBLE、`summary`、TX-APP-INF-POINTER、採用的條件、來源證據；Validation：原因摘要、FAIL 統計、代表性失敗候選、選法、「這不是有效的建議」、替代方案與 TX-APP-ALT-NOTE、代表候選的逐條規則結果、全部候選、重新規劃紀錄）。
   - `route_error`：RS-8（路線確認區塊的位置：`message`、「可以怎麼做」與 `actions`；兩個分頁 TX-APP-NO-ROUTE；Trip Result 另有採用的條件）。
   - `evaluation_failed`、`output_validation_error`：路線確認區塊；RS-9／RS-10（兩個分頁 `TX_EVALUATION_FAILED`／TX-APP-OUTPUT-ERROR；Trip Result 另有採用的條件與來源證據）。
   - 其他 `result_kind`，以及表中沒有的值（計畫狀態、`planner_text_status`、`station_status`、`stop_reason`、`best_status`、來源類型、資料模式、不是 1～4 各一筆的規則結果、來回行程的燃油清單中沒有折返點、非空的 `weather`）一律拋出例外，由 `page.render_outcome` 的 ER-1 清除結果並只顯示 TX-APP-INTERNAL（fail closed）。
2. **`texts.py`** 增加的常數（每一個註明出處類別）：RS-15、RS-18 的 `RULE_NAMES`（G3 `RULE_NAME`）；RS-4 的 TX_CHECK_TITLE 與三張卡片；RS-3 的「里程」「主要道路名稱」；八個區塊標題；「出處」（DA）；UNKNOWN 的四項（UI_FLOW §7）；RS-7、RS-15 的 G3 標題；RS-11 的欄名、`SOURCE_TYPE_LABELS`（RS-11）、示範入口的表格說明（DA）；RS-12 的列名與值；RS-13 的欄名、表格說明與值；RS-16、RS-7、RS-17 的欄名、表格說明與值。與 (S) 文字相同的字（「日期」「最早可出發時間」「出發油量」「行程型態」「起點」「途經點」「去程」「回程」）以 `import` 取自 `plan.texts.CONFLICT_FIELD_LABELS`、`plan.tables.CHECKPOINT_KIND_LABELS`、`plan.texts.TX_OPT_OUTBOUND`／`TX_OPT_RETURN`，不複製。
3. **`page.py`**：一處（第 3 節）。
4. **測試**：`tests/test_app_results.py`（63 個測試函式，含參數化共 85 項）與 `tests/app_support.py` 的增加內容。

## 5. Decisions and assumptions（HOW；需要 DA 的另列在第 12 節）

- **D-1 結果的文字一律跳脫 markdown。** Streamlit 的 `st.markdown`、`st.caption`、`st.info`、`st.warning`、`st.error`、`st.subheader` 與 `st.table` 的儲存格都解讀 markdown（1.67.0 的 `st.table` 說明：「supports Markdown」）。結果中的文字（模板、`reason`、`message`、名稱、`change_summary` 等）以 `results.md` 把每一個 ASCII 標點加反斜線（CommonMark 的 backslash escape），換行改成空格，所以照原文顯示，不會被解讀成連結、粗體、徽章（`:red-badge[...]`）、LaTeX 或清單。固定的 (C)(G3)(DA) 文字不跳脫。測試以去掉跳脫後的文字比對（`plain`），並有 `test_md_escapes_markdown_and_shows_the_text_literally`。跳脫字元以 `chr(92)` 建立：APP-1 的 `test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter` 以 `plan.starts_like_path` 掃描 `mtc_app` 的每一個字串常數，單獨的反斜線字串會被當成路徑的開頭；以 `chr(92)` 寫是為了讓那個掃描繼續有意義，不是規避（沒有任何路徑字串）。
- **D-2 版面元件。** 區塊標題用 `st.subheader`（G3 的 `<h3>`）；表格說明用表格上方的 `st.caption`（G3 的 `<caption>`）；採用的條件是兩欄、`hide_header=True` 的 `st.table`（G3 是以 `<th scope="row">` 為列名的表）；來源證據、加油安排、FAIL 統計、重新規劃紀錄是 `st.table(hide_index=True)`；全部候選是 `st.expander("全部候選")` 內的 `st.dataframe(hide_index=True)`，`on_select` 維持預設的 `"ignore"`（不開啟列的選取；`test_rs16_the_expander_and_no_row_selection` 核對 proto 沒有 selection mode）。來源類型的顏色以 `st.table` 儲存格中的 badge 指令（`:violet-badge[模擬]` 等）呈現。
- **D-3 RS-11 示範入口的格式**：`:violet-badge[模擬] {結果中的類型文字}`（標籤旁是文字，依 UI_DESIGN §4 與 CL-APP-7 的表格說明）；結果中的類型本來就是 `simulated` 的列寫成「模擬 模擬」——逐字照規則。正式入口（`mode = "product"`）：`simulated = true` 的列一律「模擬」，其他依 `source_type` 的標籤與顏色。
- **D-4 RS-3 的起訖**：`TRIP_TYPE_LABELS[route.trip_type]`、「，」、起點 → 途經點 → 目的地（「 → 」相接）；目標 GPX 時寫「目標路線 GPX」。主要道路名稱是「主要道路名稱」（DELTA §6 的內容欄）之下的清單；`road_names` 是空清單時不顯示這兩項。
- **D-5 RS-4 的路線摘要**：「{行程型態}，{fmt_km} 公里，{前三個不重複的道路名稱以「、」相接}」（G3 原型的「（單向，N 公里）」寫法）；沒有道路名稱時只有前兩項。
- **D-6 RS-5 的快照時間**：`EV-ROUTE`（`route.route_evidence_id` 指到的證據）的 `snapshot_at`，寫成「{fmt_date(+08:00 的日期)} {fmt_time}」。(b) 的「早於」以有時區的 `datetime` 比較；`data_mode` 不是 `snapshot`／`live` 時 fail closed。
- **D-7 RS-12 的值**：日期 `fmt_date`；兩個時間 `fmt_time`；期限的列名 `DEADLINE_LABELS[trip_type]`，`trip_type` 是 None（只在 `route_error`）時「期限」（TX_DEADLINE_UNSET_LABEL）；出發油量「{fmt_pct}%」；沒有的值「—」；`route` 是 None 時路線來源「—」。結構化的列之外不列 `free_text`（RS-19）。
- **D-8 RS-12 休息安排的檢查點種類**（只取自結果的欄位）：`purpose = refuel` 是加油站（RefuelStop 必須是 `fuel_station`）；`route.turnaround_checkpoint_id` 是折返點；任何候選的 `fuel_plan.checkpoints` 寫了種類的，用那個種類；騎士自己的休息（`origin` 是 `free_text`、`clarification`）只能對到 `waypoint` 或折返點（SPEC-001 4.1 規則 2、5），所以是途經點。其他情形見 **Q-2**（第 12 節）。
- **D-9 RS-13**：`fuel_plan.checkpoints` 依原順序；去程／回程依 RS-13（索引不大於折返點的是去程，CL-PLN-17）；來回行程的清單中沒有恰好一個折返點時 fail closed。**travel order 的核對**：`test_ac8_rs13_a_round_trip_station_is_one_row_outbound_and_one_row_return` 在 DM-4 (3) 的結果上核對抵達時間沒有倒退、折返點把去程與回程分開；同一座示範加油站在去程（`…-CP04`）與回程（`…-CP06`）各一列，標籤是「加油站（{checkpoint_id}）」，「補油安排」是「加油」、營業狀態「營業中」。
- **D-10 RS-15**：每條規則一個 `st.container(border=True)`：粗體的 `RULE_NAMES[n]` 與狀態標籤、`reason`；UNKNOWN 時四項以「**{項目}**：{值}」寫出：缺失的項目「{RULE_NAMES[n]}：{reason}」、原因「{REASON_CLASSES[reason_class]}：{reason}」、來源與時間「{source}（{RS-11 的時間}）」以「、」相接（空清單 TX-APP-NO-SOURCE）、人工確認指引，下方 TX-APP-SELF-CHECK。`reason_code` 不讀、不顯示。標題用 G3 的「逐條規則結果：推薦的候選（{時間} 出發）」或「…代表性失敗候選…」。
- **D-11 RS-17 的「輪次」**是 `round_index` 的數字（CL-APP-7 沒有寫值；G3 原型的「初次／重新規劃 N」不採用，以免新增文字）；第 0 輪的「結構化的變更」是「—」；最後一輪 `stop_reason` 是 None 時不顯示 TX-APP-STOP。
- **D-12 RS-8 的 Trip Result** 只顯示採用的條件（RS-8 的原文），不顯示來源證據；DELTA §7.3 寫三種錯誤共用的版面「仍顯示採用的條件與現有的來源證據」，RS-8 只寫採用的條件，本 Executor 照 RS-8（C-4，給 DA 知悉）。
- **D-13 RS-14**：候選的 `weather` 非空時 fail closed（v1 沒有它的顯示，W-CON-WX），而不是在有資料時仍說「沒有逐段的天氣資料」。
- **D-14 卡片與表格的值**：四張卡片的值就是 `fmt_*` 的結果（AC(3)），時間餘裕不加單位；None 是「—」。
- **D-15 session state**：`results.py` 不讀寫 session state（只用傳入的 `result` 與 `result_meta`）；測試一律經 `mtc_app.session` 的常數（`S.OUTCOME`、`S.PENDING_CTX`、`S.RESULT_KEYS`）讀取（R-40-APP3-4）。
- **D-16 `results.py` 沒有 `try`**：ER-1 由 `page.render_outcome` 負責（APP-2），`results.py` 只拋出；所以 ER-2 的「`except` 中不建構輸入型別」在本模組不可能被違反（`test_e8_dd_app5_rs19_…` 斷言沒有 `Try`／`ExceptHandler`）。

## 6. E-2：AC 的測試（`tests/test_app_results.py`，85 項全部 PASS）

| AC／要求 | 內容 | 測試 | 結果 |
| --- | --- | --- | --- |
| AC(1) RS-1（D13、D14、S3、CR-C2） | 示範入口的 `plan`（FEASIBLE、CONDITIONAL）：狀態標籤、路線確認區塊、規則 1～5；`infeasible`：INFEASIBLE、路線確認區塊、沒有 FEASIBLE／CONDITIONAL、沒有「最晚的可行出發時間」；`route_error`、`evaluation_failed`（示範入口）與 RS-10 的 `output_validation_error` dict（由示範的 `plan` 改成、通過 `validate_plan_response`）：畫面沒有 RS-2 的六個狀態文字、沒有「最晚的可行出發時間」、沒有候選表（`Dataframe`）、沒有卡片、沒有規則 1～4 的標題；RS-10 兩個分頁 TX-APP-OUTPUT-ERROR、Trip Result 只有採用的條件與來源證據、路線確認區塊照常；未知的 `result_kind` 與 `plan` 的 INFEASIBLE 狀態 fail closed | `test_ac1_rs1_a_plan_shows_…[2]`、`test_ac1_rs1_infeasible_shows_…`、`test_ac1_rs1_route_error_and_evaluation_failed_show_no_plan[2]`、`test_ac1_rs1_rs10_output_validation_error_shows_no_plan`、`test_rs1_an_unknown_result_kind_or_a_bad_plan_status_fails_closed` | PASS |
| AC(2) RS-3、RS-5（CR-R1～CR-R4） | 路線確認區塊的內容與 DELTA §6 相同（起訖、里程 `fmt_km`、全部道路名稱依序、「路線引擎」gray、「資料快照」blue＋快照時間、去回里程差 `fmt_pct1(2.5)`、路權提醒）；`engine_time_s`、`snapshot_id`、`route_id` 與座標都不出現；目標 GPX：「目標路線 GPX」、沒有「資料快照」、`TX_RIGHT_OF_WAY_GPX_OR_TRIP`、`target_gpx_ref` 不出現；RS-5 (b) 的合成 dict（`live`、快照早於 `requested_at` → 有標籤；晚於 → 沒有；其他 `data_mode` fail closed）；公路的進入端（C-3）與單向沒有里程差提示 | `test_ac2_rs3_the_route_block_is_delta_section_6`、`test_ac2_rs3_target_gpx_has_no_snapshot_label`、`test_ac2_rs5_b_a_live_plan_that_reuses_an_older_snapshot_has_the_label`、`test_ac2_rs3_a_road_destination_shows_its_entry_and_one_way_has_no_leg_note` | PASS |
| AC(3) RS-4（CR-C1、CR-C8） | Trip Result 的順序依 DELTA §8；CONDITIONAL 時待確認事項在狀態標籤之下、最上方，文字是 UNKNOWN 規則的 `manual_check_guidance`（＝ TB-3 `guidance(4, NO_SOURCE)`），下方 TX-APP-SELF-CHECK；四張卡片等於推薦候選的欄位經 `fmt_time`／`fmt_minutes`；`margin_basis = "default"`（`default-margin` 情境）有 `TX_DEFAULT_MARGIN` 而且緊接 `TX_ETA_NOTE`，`loo_rule` 沒有；涵蓋比例的三種句子（50、0 由示範情境，None 由通過驗證的合成 dict）；來回行程兩張抵達卡片下 TX-APP-ROUND-ARRIVAL、單向沒有；None 的卡片「—」 | `test_ac3_rs4_the_order_…`、`test_ac3_rs4_feasible_has_no_items_…`、`test_ac3_rs4_the_default_margin_…`、`test_ac3_rs4_the_three_coverage_sentences`、`test_ac3_rs4_a_card_without_a_value_shows_a_dash` | PASS |
| AC(4) RS-6（CR-C3；**R-39-APP3-1**、CL-APP-2） | `attached`：「說明」之下依序是 `explanation.text`、`planner_text`、「Planner 的補充說明」；`rejected`：被拒絕的腳本文字（含 23:59）不在畫面上，沒有「Planner 的補充說明」，沒有「固定模板」的提示，`text` 之後直接是下一區塊；`citations` 的清單（「出處」）；未知的 `planner_text_status` fail closed；不另設 `text` 與 `planner_text` 的一致性檢查（CL-APP-2） | `test_ac4_rs6_attached_…`、`test_ac4_rs6_rejected_…`、`test_rs6_citations_…` | PASS |
| AC(5) RS-7（CR-D1、CR-D2） | Trip Result：INFEASIBLE、`summary`（`st.error`）、TX-APP-INF-POINTER、採用的條件、來源證據；Validation：原因摘要、FAIL 統計（欄名、44 個候選、每列等於 `fail_counts`）、代表性失敗候選（標題含它的出發時間）、INFEASIBLE、「這不是有效的建議」、TX-APP-REP-METHOD、替代方案的清單與 TX-APP-ALT-NOTE、代表候選的逐條規則結果、全部候選中恰好一列「代表性失敗候選」、TX-APP-STOP（`max_replans`）；沒有 RS-18；`representative` 是 None 時沒有統計與代表候選，替代方案仍在 | `test_ac5_rs7_infeasible_trip_result`、`test_ac5_rs7_infeasible_validation_…`、`test_ac5_rs7_without_a_representative_…` | PASS |
| AC(6) RS-8（CR-R2、S15；**TI-PLN-UX-1**） | 六個代碼（`target_gpx_not_round_trip` 兩則）與 `not_in_gazetteer` 的空引號各一個合成 dict（以 `planner.assemble.route_error` 組成、通過 `validate_plan_response`）：路線確認區塊的位置恰好是 `message`、「可以怎麼做」、`actions` 的清單；兩個分頁 TX-APP-NO-ROUTE；Trip Result 只有採用的條件；沒有「里程」、道路名稱、「{數字} 公里」或狀態；空引號照 U-16 的現行文字「「」」顯示（不新增文字）；示範入口的 `not_in_gazetteer`、`snapshot_missing` 經頁面 | `test_ac6_rs8_each_route_error_…[8]`、`test_ac6_rs8_the_demo_route_errors_through_the_page` | PASS |
| AC(7) RS-11（G3 N5、N6） | 示範入口：表格說明（DA）、六個欄名、每一列「:violet-badge[模擬] {結果中的類型}」、時間依 `SOURCE_TIME_FIELDS` 的 `fmt_time` 或「—」、版本或「—」、涵蓋範圍；結果含 `local_derived`、`local_config`、`snapshot`、`simulated`（AS-6）；`mode = "product"` 的合成 dict：標籤依 `source_type`（含 `live_api` 與 `simulated = true`）、沒有示範的表格說明；未知的 mode fail closed | `test_ac7_rs11_in_the_demo_…`、`test_ac7_rs11_the_product_mode_…` | PASS |
| AC(8) RS-13（CR-C4；**R-39-APP3-2**、CL-APP-4） | DM-4 (3)：同一座示範加油站在去程與回程各一列（「加油站（{checkpoint_id}）」＝ `checkpoint_label(None, "fuel_station", id)`，與 `refuel_stops` 一致）；travel order（D-9）；欄名、表格說明（`reserve_pct` 20）、抵達時段、「{fmt_pct}%（{fmt_liters} 公升）」、「加油」／「不加油」、`NOT_APPLICABLE`「不適用」；單向沒有「去程／回程」欄；`None` 的油量「—」、`reserve_pct` None 時沒有表格說明；未知的 `station_status` 與找不到折返點 fail closed | `test_ac8_rs13_a_round_trip_station_…`、`test_ac8_rs13_the_columns_follow_the_g3_table`、`test_rs13_unknown_values_fail_closed_or_show_a_dash` | PASS |
| AC(9) RS-14 | 三個情境：候選 `weather` 是空清單，顯示 TX-APP-WEATHER-NONE；沒有「高降雨機率提醒」、`TX_OUTBOUND_HIGH_RAIN`、帶數字的降雨機率；「降雨機率」四字只出現在 TX-APP-WEATHER-NONE 與結果本身的規則 `reason`（示範的合成規則 3 的「沒有高降雨機率的時段」，RS-15 照原文）；非空的 `weather` fail closed | `test_ac9_rs14_no_rain_probability_and_no_high_rain_alert` | PASS |
| AC(10) RS-19（**R-PLN-APP-3**） | `rule5_log[1].untraceable_values` 放入可辨識的合成字串 `ZQX-APP3-UNTRACEABLE 0.1234, 0.5678`：不在畫面的任何元素（含 protobuf 文字）；沒有座標樣式；每一個 `reason_code`、`rule5.reason_code`、`status_origin`、`free_text` 都不出現；經頁面時 `final_output`、`untraceable`、`changes[].kind` 也不出現；`evaluation.failure` 不出現；AST：`results.py` 沒有讀 `rule5_log`、`untraceable_values`、`reason_code`、`status_origin`、`engine_time_s`、`free_text`、`failure`、`changes`、`text_origin` 任何一個鍵 | `test_ac10_rs19_untraceable_values_…`、`test_ac10_rs19_through_the_page_…`、`test_rs19_evaluation_failure_text_is_not_shown`、`test_e8_dd_app5_rs19_…` | PASS |
| AC(11) NFR1 | 八個情境的結果區：每一個 `HH:MM` 是結果中某個時間欄位的 `fmt_time`；每一個「N%」是某個 `*pct*` 欄位的 `fmt_pct`／`fmt_pct1`；每一個「N 公里」是 `distance_m` 的 `fmt_km`（或 `*_l` 的 `fmt_liters`）；「里程」等於 `fmt_km(route.distance_m)`；卡片與候選表的時間、時間餘裕逐列等於該候選欄位的格式化結果 | `test_ac11_nfr1_every_time_distance_and_percentage_traces_to_a_field[8]` | PASS |
| AC(12) E-4、E-7、E-8、E-9 | 見第 7 節 | `test_e4_*`（3）、`test_r40_app3_5_*`、`test_e7_*`（6）、`test_e8_*`（5）、`test_e9_*`（3） | PASS |
| RS-12（CL-APP-7；U-22；CR-B2） | 十三列依 CL-APP-7 的順序與值（DM-4 (3)：期限名稱、21%、休息策略 `default`、休息安排「加油站（…CP04）：10（加油停留）、加油站（…CP06）：10（加油停留）、途經點：20（休息）」、補給安排、資料模式）；沒有休息／加油時「沒有休息」「不加油」；`conflicts` 的 `message` 以 `st.info` 在表格之上；檢查點種類的規則（D-8、Q-2）；`route_error` 的「期限」與「—」 | `test_rs12_the_adopted_conditions`、`test_rs12_without_breaks_…`、`test_rs12_the_checkpoint_kind_of_a_break`、`test_rs12_a_route_error_…` | PASS |
| RS-15～RS-18 | UNKNOWN 的四項（含有來源時「{source}（{時間}）」）與 TX-APP-SELF-CHECK；Validation 的順序（逐條規則結果 → 最終輸出的驗證（「規則 5 可追溯」PASS）→ 全部候選 → 重新規劃紀錄 → TX-APP-STOP）；全部候選只有最後一輪、依出發時間、七個欄名、恰好一列「推薦」、「4（UNKNOWN）」；重新規劃紀錄的值；`NO_CANDIDATES`「沒有候選」；未知的 `stop_reason`／`best_status` fail closed；負的時間餘裕（Q-3） | `test_rs15_…`、`test_rs16_rs17_rs18_…`、`test_rs16_the_expander_…`、`test_rs16_a_negative_margin_…`、`test_rs17_…` | PASS |
| ER-1（R-PLN-APP-2） | 結果區內部拋出含 `ZQX-APP3-SECRET 0.1234, 0.5678` 的例外：頁面只有 TX-APP-INTERNAL，字串不在任何元素中，結果的五個 key 都清除，兩個分頁回到 TX-APP-IDLE，路線確認區塊被清空（APP-2 C-6 的部分畫面不留下） | `test_er1_an_exception_inside_the_results_…`、`test_er1_the_page_calls_the_results_module` | PASS |
| H-2 | 七個情境的結果區沒有座標樣式、`.gpx` 名稱或路徑 | `test_h2_no_coordinate_gpx_name_or_path_in_the_result_area[7]` | PASS |
| **R-40-APP3-1** | `texts.py` 只增加常數：`git diff 635b077 -- app/mtc_app/texts.py` 只有 `+` 行（第 13 節）；APP-2 的 `test_e7_*` 對 `texts.py` 照常通過 | 程式閱讀；`tests/test_app_page.py::test_e7_*` | PASS |
| **R-40-APP3-2** | CL-APP-7 第 2.2 節的每一個以「」寫出的字逐字在該 record 中；表格說明與值的格式逐字；G3 的文字逐字在原型（`html.unescape` 後）、UI_FLOW §7、DELTA §6、§9 | `test_e7_r40_app3_2_…`、`test_e7_the_rs_texts_…` | PASS |
| **R-40-APP3-3** | 每個測試與每一次 AppTest 都在 `apptest_socketpair` ← `no_network_no_llm` 之下（autouse `guard`），沒有另寫 guard | `test_e4_*` | PASS |
| **R-40-APP3-4** | `results.py` 沒有 `session_state`（AST）；測試只經 `S.OUTCOME`、`S.PENDING_CTX`、`S.RESULT_KEYS` | `test_e8_dd_app5_rs19_…`；程式閱讀 | PASS |
| **R-40-APP3-5** | 新哨兵 `0.1234, 0.5678`；同一模組斷言 `plan.has_coordinate_pair` 對它與反向寫法成立、兩個值的絕對值 < 1 | `test_r40_app3_5_the_new_sentinel_…` | PASS |
| **CL-APP-13** | `app/`（Skeleton 以外）的全部 callback 只有 APP-2 的 `page._load_case`；`results.py` 沒有 `on_click`／`on_change` | `test_e8_cl_app13_no_callback_in_app_processes_input` | PASS |
| **TI-PLN-UX-1** | 見 AC(6)：空引號照 U-16 現行文字，沒有新增文字 | `test_ac6_rs8_each_route_error_…[not_in_gazetteer-None-unresolved7]` | PASS |

## 7. E-1、E-3～E-9

- **E-1**：第 11 節。**未滿足兩項**（C-0，BLOCKED）：`tests/test_app_page.py::test_ss8_idle_without_a_result_and_the_apptwo_result_place`、`::test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after`。沒有新增 xfail／skip；沒有修改任何既有測試；`tests/test_ui0_skeleton.py`、`tests/test_streamlit_theme.py`、`tests/test_app_backend.py` 與其他既有測試全部通過。
- **E-3**：畫面與測試的資料全部是合成的：示範後端的結果（DM-1：0°N、0°E 附近的公式產生值、「示範」開頭的地名）與由它們改成的 dict。測試中的可辨識字串（`ZQX-APP3-SECRET`、`ZQX-APP3-UNTRACEABLE`）與座標樣式哨兵 `0.1234, 0.5678`（CL-APP-12）是為了證明它們**不**出現在畫面上而寫的虛構字串。diff 與本 worklog 中沒有真實軌跡、住家附近的座標、真實檔名或私人位置；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。
- **E-4**：autouse `guard`（`apptest_socketpair` ← `no_network_no_llm`）：`socket.socket.connect` 與 `socket.create_connection` 拋出 `NetworkUsed`（`test_e4_the_network_guard_is_in_effect`），AppTest 執行期間也是，Windows 的 `socketpair` 是 loopback-only 的那一個（`test_e4_the_socketpair_connects_only_to_itself_and_an_apptest_is_under_the_guard`）；`anthropic` 是假模組，`Anthropic` 的建構計數在每個測試結束時核對為 0（`test_e4_the_anthropic_client_counter_is_in_effect` 證明計數生效）；E-9 的子行程中 `sys.modules` 沒有 `anthropic`。
- **E-5**：第 13 節。
- **E-6**：第 9 節。
- **E-7**：`test_e7_no_plan_text_is_copied_into_results_or_texts`（`results.py` 與 `texts.py` 的字串常數不等於 `plan.texts`／`plan.tables` 的任何文字；代碼與欄位名稱除外）；`test_e7_r40_app3_2_…`、`test_e7_r39_app3_2_…`、`test_e7_the_rs_texts_…`（(C)(G3)(DA) 逐字對 record、DELTA、UI_FLOW 與原型）；`test_e7_no_forbidden_wording_in_results_or_texts` 與 `test_e7_the_screens_have_no_forbidden_wording`（詞表：P90、百分位、分位數、警特報、Google Maps、已驗證、經過驗證、只留在、不寫入磁碟、只在記憶體、這台電腦、只在你的電腦、本機、LLM 的表現、實驗結果顯示、官方；對模組字串與四個情境的畫面）。APP-2 的 `test_r40_2_no_forbidden_wording`、`test_r40_2_no_open_print_exec_or_eval_call`、`test_r40_2_no_st_success` 以 glob 涵蓋新的 `results.py`，照常通過。
- **E-8**：`test_e8_dd_app3_the_imports_of_results`（只有標準函式庫、`streamlit`、`moto_copilot.plan`、`mtc_app`；沒有 `pace`、`planner`、`mtc_demo`、`anthropic`、`experiments`、`ui0_*`、`ingest`、`routing`）；`test_e8_dd_app5_rs19_…`（沒有 `open`、`print`、`logging`、`environ`、`secrets`、`exception`、`unsafe_allow_html`、`success`、`html`、`components`、`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`pickle`、`deepcopy`、`now`、`session_state`、`on_click`、`on_change`、`reason_code_entry`、`rerun` 等；沒有 `try`；沒有原因代碼字串、`repr(`）；`test_e8_cl_app13_…`；`test_e8_the_page_changes_only_the_result_place`（`page.py` 沒有 `def render_plan_result`，恰好一個 `from .results import render_plan_result`）；`test_e8_the_new_files_use_lf`。APP-1 的 `tests/test_app_backend.py` 的 E-8 與 H-4（`test_h4_the_synthetic_rule3_is_only_in_mtc_demo`）以 glob 涵蓋 `results.py`，照常通過。
- **E-9**：子行程 `python -I`，`sys.path` 加入 `src` 與 `app`：匯入 `mtc_app`、`mtc_app.page`、`mtc_app.texts`、`mtc_app.backend`、`streamlit`（`main.py` 的同等匯入）之後 `mtc_app.results` 已載入，`sys.modules` 沒有 `anthropic`、`moto_copilot.planner.llm`、`mtc_demo`、`ui0_*`、任何 `experiments` 模組；只匯入 `mtc_app.results` 也一樣；示範入口的匯入之後沒有 `anthropic`、`ui0_*`、`experiments`；反例（再匯入 `mtc_demo.backend`）會被抓到。APP-2 的 E-9 測試照常通過。

## 8. 1.67.0 的實際行為

- `st.table` 的儲存格解讀 markdown（函式說明：「`st.table` supports Markdown」），所以結果的文字要跳脫（D-1），來源類型的顏色可以用 badge 指令（D-2）。
- AppTest 的 `Table`／`Dataframe` 節點的 `value` 是 DataFrame；`st.badge` 是內容為 `:{color}-badge[{label}]` 的 `Markdown` 節點；`st.dataframe` 在 `on_select="ignore"` 時 proto 的 `selection_mode` 是空的。
- `st.empty()` 的 `container(border=True)` 可以用（路線確認區塊）；ER-1 時 `route_area.empty()` 把它清掉（`test_er1_an_exception_inside_the_results_…`）。

## 9. E-6：H-4、H-3、H-2 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節的清單；self-verification，不是 audit）

- **H-4（判定 3.4 第 2 項：規則 5 的顯示鏈、Planner 文字與 Validator 結果在畫面上的合併、非 `plan` 結果不顯示狀態）**
  - 只有 `plan` 與 `infeasible` 顯示計畫狀態；`route_error`、`evaluation_failed`、`output_validation_error` 的畫面沒有任何狀態文字、卡片、候選表或規則結果（AC(1)、AC(6)）。`output_validation_error` 的 `recommended_plan_id` 指到 FEASIBLE 的候選（內部保留），畫面仍不顯示它（`test_ac1_rs1_rs10_…`）。
  - Planner 的文字只在 `attached` 時顯示，而且分開標示「Planner 的補充說明」；`rejected` 的文字不在結果中、不顯示、沒有提示（AC(4)）。畫面上的計畫狀態、規則結果只取自 `plan_status`、`rule_results`、`explanation.rule5`，介面不讀 Planner 的文字來決定任何東西（DD-APP-4；`results.py` 沒有任何判定）。
  - 缺漏與未知的值：卡片與表格的 None 顯示「—」，不補值；表中沒有的列舉值、`plan` 的非 FEASIBLE／CONDITIONAL 狀態、未完成的評估、規則結果的筆數不對、找不到推薦候選或代表候選、非空的天氣，一律拋出例外 → ER-1 只顯示 TX-APP-INTERNAL（`test_rs1_…`、`test_rs6_citations_…`、`test_rs13_…`、`test_ac9_…`、`test_rs17_…`、`test_er1_…`）。UNKNOWN 顯示四項與 TX-APP-SELF-CHECK，沒有任何把 UNKNOWN 改寫成 PASS 的路徑。
  - 規則 5 未通過時（`output_validation_error`）不顯示計畫狀態（上述）；RS-18 只在 `plan` 顯示。
- **H-3（判定 3.3 第 4 項：保守估計、降雨、國道檢查、涵蓋比例、模擬標示的文字）**
  - 保守估計只稱「保守抵達」（G3），沒有 P90 或百分位；`TX_ETA_NOTE`、`TX_DEFAULT_MARGIN` 照 (S) 原文。
  - 降雨：v1 不顯示降雨機率與高降雨機率提醒（AC(9)）；沒有「警特報」字樣。
  - 國道檢查：`TX_RIGHT_OF_WAY_ROUTING` 照原文（「這不是道路主管機關的驗證」）。
  - 涵蓋比例：`TX_COVERAGE_*` 照原文（不保證走過同一條道路）。
  - 模擬標示：示範入口的來源證據每一列都是「模擬」，結果中的類型寫在旁邊（AC(7)）；頁首的「模擬」與示範橫幅由 APP-2 提供。用語掃描見 E-7。
  - 本 worklog 的狀態陳述都對應實際執行的測試；未執行的項目寫 NOT RUN／NOT VERIFIED（第 14 節）。
- **H-2（判定 3.2 第 4、5 項：路線確認區塊與摘要中可能出現的位置、`untraceable_values`）**
  - 結果中本來就沒有座標與折線（SPEC-001 4.12）；路線確認區塊只顯示名稱、里程、道路名稱與標籤，不顯示 `engine_time_s`、`snapshot_id`、`route_id`（AC(2)）；七個情境的結果區沒有座標樣式、`.gpx` 名稱或路徑（`test_h2_…`）；目標 GPX 的 `target_gpx_ref` 不顯示。
  - `untraceable_values`（OBS-ALT38-5：被規則 5 拒絕的文字中座標樣式的片段可能留在這裡）不讀、不顯示，以含座標樣式哨兵的合成字串證明（AC(10)）。這只證明介面不顯示它；不寫成「結果中絕不可能有座標樣式的片段」（R-PLN-APP-3 的原文）。
  - 加油站的標籤含 `checkpoint_id`（CL-APP-4；由快照雜湊組成，不是位置資訊）；Q-2 的暫定做法同樣只顯示 `checkpoint_id`。
  - 沒有寫檔、log 或 session state（E-8）；沒有送往第三方的內容。

## 10. Mutation checks（暫時性；self-verification，不是 audit）

每一項以 scratchpad 中的腳本把一處程式改成錯誤的版本，執行對應的測試（`-x`），然後還原（`git status` 核對沒有殘留）。實際執行的 28 項最後都被抓到（KILLED）：

| # | 突變 | 抓到它的測試 |
| --- | --- | --- |
| M1 | `evaluation_failed` 顯示狀態標籤 | `test_ac1_rs1_route_error_and_evaluation_failed_show_no_plan` |
| M2 | `rejected` 也顯示「Planner 的補充說明」 | `test_ac4_rs6_rejected_…`（第一次的突變寫錯了位置而存活，修正突變後 KILLED） |
| M3 | `attached` 不顯示 `planner_text` | `test_ac4_rs6_attached_…` |
| M4 | 目標 GPX 也有「資料快照」 | `test_ac2_rs3_target_gpx_…` |
| M5 | 顯示 `engine_time_s` | `test_ac2_rs3_the_route_block_…` |
| M6 | 折返點算成回程 | `test_ac8_rs13_a_round_trip_station_…` |
| M7 | `NOT_APPLICABLE` 顯示「—」 | `test_ac8_rs13_the_columns_…` |
| M8 | 一律顯示 `TX_DEFAULT_MARGIN` | `test_ac3_rs4_the_default_margin_…` |
| M9 | 涵蓋比例 0 用正數的句子 | `test_ac3_rs4_the_three_coverage_sentences` |
| M10 | 顯示 `rule5_log` | `test_ac10_rs19_untraceable_values_…` |
| M11 | 顯示 `reason_code` | `test_ac10_rs19_untraceable_values_…` |
| M12 | 示範入口只標結果的類型 | `test_ac7_rs11_in_the_demo_…` |
| M13 | 全部候選列出每一輪 | `test_rs16_rs17_rs18_…` |
| M14 | 路線錯誤仍有「里程」 | `test_ac6_rs8_each_route_error_…` |
| M15 | `output_validation_error` 顯示推薦候選的狀態 | `test_ac1_rs1_rs10_…` |
| M16 | 時間餘裕顯示秒數 | `test_ac3_rs4_the_order_…` |
| M17 | 沒有「這不是有效的建議」 | `test_ac5_rs7_infeasible_validation_…` |
| M18 | 不跳脫 markdown | `test_md_escapes_…` |
| M19 | 採用的條件列出 `free_text` | `test_ac10_rs19_untraceable_values_…` |
| M20 | 不顯示待確認事項 | `test_ac3_rs4_the_order_…` |
| M21 | 第 0 輪的變更顯示 `None` | `test_rs16_rs17_rs18_…` |
| M22 | `page.py` 保留 APP-2 的佔位 | `test_er1_the_page_calls_the_results_module` |
| M23 | 非空的天氣默默忽略 | `test_ac9_rs14_…` |
| M24 | 負的時間餘裕直接交給 `fmt_minutes`（拋出） | `test_rs16_a_negative_margin_…` |
| M25 | 種類不明的休息猜成途經點 | `test_rs12_the_checkpoint_kind_of_a_break` |
| M26 | `route_error` 顯示狀態標籤 | `test_ac6_rs8_each_route_error_…` |
| M27 | 單向也有「去程／回程」欄 | `test_ac8_rs13_the_columns_…` |
| M28 | 里程差提示一律顯示 | `test_ac2_rs3_a_road_destination_…`（第一次存活：測試沒有核對 AppTest 的例外；改為 `show()` 預設斷言沒有例外、fail closed 的測試明示 `fails=True` 之後 KILLED） |

## 11. E-1：full pytest

`.venv/Scripts/python.exe -m pytest -q`（在本 Ticket 的檔案上執行；2 failed 都是 C-0）：

```text
........................................................................ [  0%]
........................................................................ [  1%]
................................................F........F.............. [  2%]
........................................................................ [  2%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 15%]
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
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 37%]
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
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 57%]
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
........................................................................ [ 99%]
..................                                                       [100%]
================================== FAILURES ===================================
_________ test_ss8_idle_without_a_result_and_the_apptwo_result_place __________

    def test_ss8_idle_without_a_result_and_the_apptwo_result_place():
        at = demo_at("feasible-attached")
        assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE] and in_tab(at, 1, "Info") == [T.TX_APP_IDLE]
        plan(at)
        assert isinstance(outcome(at), RUN.PlanOutcome)
>       assert in_tab(at, 0, "Info") == [T.TX_APP_IDLE] and in_tab(at, 1, "Info") == [T.TX_APP_IDLE]
E       AssertionError: assert (['配速資料中的路線涵蓋比...料，這裡不顯示降雨機率。'] == ['尚未規劃。填好上方的條件後按「規劃」。']
E         
E         At index 0 diff: '配速資料中的路線涵蓋比例：這條路線約有 50% 的里程，幾何和你的配速資料接近（不分方向）。這個比例只比對用來建立個人配速表的行程；它不保證你實際走過同一條道路，也不代表你騎過的所有道路。抵達時間依你的個人配速表估計；配速資料沒有涵蓋的路段，估計的可信度較低。' != '尚未規劃。填好上方的條件後按「規劃」。'
E         Left contains one more item: '這次的結果沒有逐段的天氣資料，這裡不顯示降雨機率。'
E         Use -v to get more diff)

tests\test_app_page.py:1045: AssertionError
---------------------------- Captured stderr call -----------------------------
2026-11-21 22:02:23.524 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
------------------------------ Captured log call ------------------------------
WARNING  streamlit.runtime.scriptrunner_utils.script_run_context:script_run_context.py:522 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
_ test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after _

    def test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after():
        at = main_at()
        assert badges(at) == [":gray-badge[真實 API]"]
        at.toggle(key=F.K_SNAPSHOT).set_value(True).run()
        assert badges(at) == [":blue-badge[資料快照]"]
        at = plan(demo_at("feasible-attached"))
        assert outcome(at).result["adopted_conditions"]["data_mode"] == "snapshot"
>       assert badges(at) == [":blue-badge[資料快照]", ":violet-badge[模擬]"]
E       AssertionError: assert [':blue-badge...ASS 通過]', ...] == [':blue-badge...et-badge[模擬]']
E         
E         Left contains 8 more items, first extra item: ':gray-badge[路線引擎]'
E         Use -v to get more diff

tests\test_app_page.py:1160: AssertionError
---------------------------- Captured stderr call -----------------------------
2026-11-21 22:02:25.181 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2026-11-21 22:02:25.237 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
------------------------------ Captured log call ------------------------------
WARNING  streamlit.runtime.scriptrunner_utils.script_run_context:script_run_context.py:522 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
WARNING  streamlit.runtime.scriptrunner_utils.script_run_context:script_run_context.py:522 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
=========================== short test summary info ===========================
FAILED tests/test_app_page.py::test_ss8_idle_without_a_result_and_the_apptwo_result_place
FAILED tests/test_app_page.py::test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after
2 failed, 10456 passed in 241.20s (0:04:01)
exit=1
```

## 12. Concerns 與需要 Design Authority 的問題

| ID | 內容 | 狀態 | Required authority／owner |
| --- | --- | --- | --- |
| **C-0（BLOCKED）** | **E-1 與 §6.3 的範圍衝突。** APP-2 的兩個既有測試寫定了 APP-2 的佔位結果區：(a) `tests/test_app_page.py:1045`（`test_ss8_idle_without_a_result_and_the_apptwo_result_place` 的最後一行）斷言規劃之後兩個分頁的 `st.info` 只有 TX-APP-IDLE——RS-4 要求 Trip Result 有涵蓋比例的 `st.info`、RS-14 有 TX-APP-WEATHER-NONE；(b) `tests/test_app_page.py:1160`（`test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after` 的最後一行）斷言規劃之後**整頁**的 badge 只有 PG-3 的「資料快照」「模擬」——RS-2 的狀態標籤與 RS-3 的路線來源標籤依規格是 `st.badge`。§6.3 要求把佔位換成 `results.py`，E-1 要求既有測試不修改、全數通過；兩者不能同時成立。本 Executor 沒有修改這兩個測試，也沒有為了通過而改用非 `st.badge` 的元件。**問題**：是否比照 CL-APP-6，允許 APP-3 只修改這兩行，使它們只斷言 APP-2 的範圍（例如 (a) 改為規劃之前兩個分頁是 TX-APP-IDLE、規劃之後 Trip Result 不再是 TX-APP-IDLE；(b) 改為只看頁首 PG-3 的標籤容器）？或由 DA 指定其他做法 | BLOCKED | **Design Authority** |
| **Q-2** | **RS-12 休息安排的檢查點標籤**（CL-APP-7「{checkpoint_label}：…」）需要檢查點的 `kind`，但 PlanResult 只有 `after_checkpoint_id`：系統排入的休息（`origin` 是 `rider_profile`、`replan`）可以在 `waypoint`、`fuel_station` 或折返點（`planner/replan.py` 第 24～25 行），而沒有計畫加油的加油站與途經點都不在 `fuel_plan.checkpoints` 中。示範的 DM-4 (6)（`replan-infeasible`）就有這種休息（`…-CP03`，`origin = replan`）。可由結果推得的情形見 D-8。**暫定做法**：種類不明時只顯示 `checkpoint_id`（不猜種類；`test_rs12_the_checkpoint_kind_of_a_break`）。**問題**：種類不明時要顯示什麼（例如新的 DA 文字「檢查點（{checkpoint_id}）」），或需要後端在結果中提供種類（新的 work item）？ | 暫定實作，待裁決 | **Design Authority** |
| **Q-3** | **RS-16 的時間餘裕是負數**（保守抵達晚於期限的候選）：DF-2 的 `fmt_minutes` 對負數拋出例外。示範的 `replan-infeasible` 與 `replan-found` 最後一輪各有一個 `time_margin_s = -117` 的候選，照字面實作時兩個情境都會成為 TX-APP-INTERNAL。**暫定做法**：「-」加 `fmt_minutes(絕對值)`（-117 → 「-1」；`test_rs16_a_negative_margin_…`）。**問題**：負的餘裕要怎麼顯示（例如「—」、這個寫法或其他）？ | 暫定實作，待裁決 | **Design Authority** |
| C-1 | **單位**：CL-APP-7 的休息安排「{checkpoint_label}：{fmt_minutes(duration_s)}（休息）」與 RS-4 的時間餘裕卡片（AC(3)「等於 `fmt_*` 的結果」）都沒有「分鐘」，畫面是「途經點：20（休息）」與「8」。逐字照契約；可讀性給 DA／acceptor 知悉 | 在契約內（逐字） | DA（知悉；要加單位屬 SPEC-APP 的修訂） |
| C-2 | **RS-8 的 Trip Result 不顯示來源證據**（D-12）：RS-8 只寫採用的條件；DELTA §7.3 的共用版面寫「仍顯示採用的條件與現有的來源證據」 | 照 RS-8 | DA（知悉） |
| C-3 | **公路的進入端**：RS-3、RS-12 的「（公路時加進入端）」，PlaceRef 只有 `entry_ref_id`（詞彙表代號），沒有進入端的名稱；本實作寫成「{name}（{entry_ref_id}）」。v1 的示範沒有公路目的地，只以合成 dict 測試（`test_ac2_rs3_a_road_destination_…`） | 暫定（v1 沒有入口會產生） | DA（知悉；W-PLN-RREQ／G-KB 接上詞彙表時重新檢視） |
| C-4 | RS-14 非空的 `weather` fail closed（D-13）；W-CON-WX 實作天氣表時取代 | 在契約內 | W-CON-WX 的 Executor |
| C-5 | 結果文字的 markdown 跳脫（D-1）與 `chr(92)`：給審查注意 | 在契約內（HOW） | R1 |

## 13. 交付、E-5 與 binding

- **Commits**（topic branch `oc1-run5-app`，只在本機，沒有 push；commit message 沒有任何 Claude 標記）：實作 `14858e8`（`[Modify] – Add the APP-3 result presentation (results.py, RS-1 to RS-19)`，5 個檔），建在 Orchestrator 的 record-only commit `666c031`（run record 的派工紀錄）之上；本 worklog 在其後的 commit。Stage 前核對：staged 清單只有 `app/mtc_app/results.py`、`page.py`、`texts.py`、`tests/app_support.py`、`tests/test_app_results.py`（worklog commit 只有本檔），沒有 `.env`、GPX、`data/`、zip 或 run record；`git ls-files -- 'data/*' '.env' | wc -l` 是 0；committed blob 沒有 CR。
- **E-5**：`git diff --stat 635b077..14858e8`（含 Orchestrator 在 `666c031` 對 run record 的 record-only 修改，不是本 Executor 的變更）：

```text
 app/mtc_app/page.py                                |    8 +-
 app/mtc_app/results.py                             |  635 +++++++++
 app/mtc_app/texts.py                               |  132 ++
 .../records/run/run-20261121-oc1-run5.md           |    3 +-
 tests/app_support.py                               |   27 +
 tests/test_app_results.py                          | 1347 ++++++++++++++++++++
 6 files changed, 2145 insertions(+), 7 deletions(-)
```

  本 Executor 的 commit 本身（`git show --stat 14858e8`）：`page.py` 8、`results.py` 635、`texts.py` 132、`tests/app_support.py` 27、`tests/test_app_results.py` 1347，5 files changed, 2143 insertions(+), 6 deletions(-)；6 行刪除都在 `page.py` 的佔位函式。`git diff --name-only 635b077..14858e8 -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 是空的；`git diff --name-only 635b077..14858e8 -- app/mtc_app/__init__.py app/mtc_app/backend.py app/mtc_app/form.py app/mtc_app/session.py app/main.py app/demo.py app/mtc_demo tests/conftest.py tests/routing_synthetic.py tests/test_app_page.py tests/test_app_backend.py tests/test_ui0_skeleton.py DESIGN.md README.md prototype pyproject.toml .streamlit .gitignore docs` 只有 Orchestrator 的 run record。`git diff 635b077 -- app/mtc_app/texts.py tests/app_support.py` 沒有任何刪除的行（R-40-APP3-1；§6.0 的「只增加內容」）。FM-6 不觸及。
- **Binding**：結案前再次自我觀測 agentId `ae32243550de739e9`：集合 `{(claude-opus-5-5, high)}`，151 則，只有一個元素。正式核對由派工者進行。
- **Audit status**：#41 的 R1 尚未進行；C-0 由 DA 裁決之前，full pytest 不全數通過（E-1）。本 worklog 不宣告 closure。

## 14. NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| C-0 的兩個既有測試 | FAILED（未修改；BLOCKED） | Design Authority |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源、規則 3 的產品實作、逐段天氣與天氣表（W-CON-WX）、知識庫的出處（W-PLN-KB） | NOT RUN（BLOCKED 或未 ready） | DA；acceptor（RB-3） |
| 真實 GPX、真實 Profile、住家附近的位置在結果區的表現（NV-APP-REAL） | NOT VERIFIED | acceptor（RB-7 的逐路徑授權） |
| Streamlit 伺服器的實際啟動、瀏覽器中的畫面（徽章在 `st.table` 儲存格中的顏色、375 像素、鍵盤操作） | NOT RUN（APP-4 的範圍；本 Ticket 只用 AppTest，AppTest 不繪製前端） | APP-4 Executor；沒有瀏覽器時 BLOCKED，由 Orchestrator route |
| 一般模式（`live`）的實際路線取得與 RS-5 (b) 的整合路徑 | NOT RUN（只有合成 dict 的單元測試；SPEC-APP §8.2） | — |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor |

「畫面上不出現某字串」「沒有座標樣式」的結論，只限第 6 節列出的情境與合成輸入。

## 15. Targeted correction：DA 對 C-0、Q-2、Q-3、C-1～C-5 的裁決（R-41-1～R-41-4）

本節是 dispatcher（Orchestrator）續派的 targeted correction（run record 事件 23、24 之後），只追加，上文各節不改；與上文不同的地方以本節為準。依據：`docs/governance/records/decisions/decision-20261121-issue41-qda.md`（R-41-1～R-41-4、R-41-APP4-1）與 `derivation-spec-app.md` §13 的 **CL-APP-14～CL-APP-16**（DA commit `e688d62`）。起點 HEAD `fbd3afb`（`aa83ce3` 之後只有 record-only 的 commit：`9f4928a`、`e688d62`、`fbd3afb`）。狀態：**`DONE`**，full pytest 0 failed。

**本節的工作同樣沒有任何真實 API 呼叫**：Planner 一律是 `LlmPlanner(DemoTransport)`；`anthropic.Anthropic` 的建構計數為 0；沒有網路請求、沒有啟動 Streamlit 伺服器（只用 AppTest；`test_r41_1_the_page_test_still_passes_in_full` 的子行程同樣只跑 AppTest，在該模組自己的 guard 之下）；沒有讀 `.env`、憑證、`data/`、GPX 或保留行程；沒有任何支出。

### 15.1 R-41-n 的對應

| ID | 實作 | 測試 |
| --- | --- | --- |
| **R-41-1**（CL-APP-14） | `tests/test_app_page.py` 只改兩行：第 1045 行改為 `assert T.TX_APP_IDLE not in in_tab(at, 0, "Info") and T.TX_APP_IDLE not in in_tab(at, 1, "Info")`；第 1160 行改為 `assert badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]`（DA record 第 2.1 節第 1 點的原文）。`git diff -U0 635b077..10d12da -- tests/test_app_page.py` 只有 `@@ -1045 +1045 @@` 與 `@@ -1160 +1160 @@` 兩段 | (i) `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（把兩行換回原文後 SHA-256 等於 APP-2 版本 `7ffad655…ba98`，改動的行恰好是 1045、1160，行數不變）；(ii) `test_r41_1_after_the_header_every_badge_is_one_rs2_rs3_or_rs5_requires[11 個示範情境]`（`app/demo.py` 規劃之後最先的兩個 badge 是頁首的「資料快照」「模擬」；其後每一個 badge 都是 RS-2 的狀態標籤、RS-3 的路線來源標籤（gray）或 RS-5 的「資料快照」；`plan`／`infeasible` 有路線來源與狀態標籤，`plan` 的 Trip Result 不再是 TX-APP-IDLE；`route_error`、`evaluation_failed` 沒有狀態標籤）；(iii) `test_r41_1_the_page_test_still_passes_in_full`（子行程執行 `pytest tests/test_app_page.py`，全數通過）。full pytest 中 `tests/test_app_page.py` 的兩個測試已通過 |
| **R-41-2**（CL-APP-15） | `texts.py` 增加 `TX_APP_CP_UNKNOWN = "檢查點（{checkpoint_id}）"`（DA）；`results._break_label` 的四種可確定情形不變（折返點、`purpose = refuel`、`fuel_plan.checkpoints` 記錄的種類、騎士自己的休息 → 途經點），其他情形以 TX-APP-CP-UNKNOWN 組成（取代暫定的裸代號） | `test_rs12_the_checkpoint_kind_of_a_break`（四種可確定的情形各一例；`replan`、`rider_profile` 的不明種類 →「檢查點（C-U）」）；`test_r41_2_the_system_break_of_replan_infeasible_is_an_unknown_checkpoint`（`replan-infeasible` 的系統休息不在結果的任何種類中，畫面是「檢查點（{id}）：10 分鐘（休息）」）；`test_e7_r40_app3_2_…`（文字逐字在 CL-APP-15） |
| **R-41-3**（CL-APP-16） | `results.margin_text`：≥ 0 →「{fmt_minutes} 分」；＜ 0 →「-{fmt_minutes(−s + 59)} 分」；None →「—」；不是 `int` 時 fail closed（`TypeError`）。RS-4 的卡片與 RS-16 的欄都用它（取代暫定的 `_minutes_or_none`）。`texts.py` 增加 `TX_MARGIN`、`TX_MARGIN_NEGATIVE`；APP-3 自己增加的 `TX_BREAK_REST`／`TX_BREAK_REFUEL` 改為「{label}：{minutes} 分鐘（休息）」／「（加油停留）」（相對 BASE `635b077` 仍只有增加的行：`git diff 635b077 -- app/mtc_app/texts.py tests/app_support.py` 沒有刪除的行）。DF-2（`plan.display.fmt_minutes`）與 `src/` 不變 | `test_r41_3_the_time_margin_cl_app_16[6]`（−117 →「-2 分」、−60 →「-1 分」、−61 →「-2 分」、0 →「0 分」、479 →「7 分」、None →「—」）；`test_r41_3_a_margin_that_is_not_an_int_fails_closed`（`True`、1.5、"60" 拒絕；`fmt_minutes(-1)` 仍拋出，DF-2 不變）；`test_r41_3_the_demo_cases_with_a_negative_margin_render_without_the_internal_text[replan-infeasible, replan-found]`（經 `app/demo.py`：沒有 TX-APP-INTERNAL，最後一輪恰好一個 −117 秒的候選，候選表顯示「-2 分」）；`test_ac3_rs4_the_order_…`（卡片「{fmt_minutes} 分」）；`test_rs12_the_adopted_conditions`（「…：10 分鐘（加油停留）」「途經點：20 分鐘（休息）」）；`test_ac11_nfr1_…`（時間餘裕的允許集合改為 CL-APP-16 的格式）；`test_e7_r40_app3_2_…`（CL-APP-16 的文字逐字在 record） |
| **R-41-4** | 本節 | — |
| R-41-APP4-1 | 屬 APP-4，**沒有實作** | — |

### 15.2 Mutation checks（暫時性；self-verification，不是 audit）

以 scratchpad 的腳本逐一套用、執行對應的測試、還原（`git status` 核對沒有殘留）。10 項都被抓到（KILLED）：

| # | 突變 | 抓到它的測試 |
| --- | --- | --- |
| N1 | 負的餘裕取下界（−117 →「-1 分」） | `test_r41_3_the_time_margin_cl_app_16` |
| N2 | 時間餘裕沒有「分」 | `test_r41_3_the_time_margin_cl_app_16`、`test_ac3_rs4_the_order_…` |
| N3 | 種類不明時只顯示裸代號 | `test_r41_2_the_system_break_of_replan_infeasible_…` |
| N4 | 種類不明時猜成途經點 | `test_rs12_the_checkpoint_kind_of_a_break` |
| N5 | 休息安排沒有「分鐘」 | `test_rs12_the_adopted_conditions` |
| N6 | 頁首之後多一個非 RS-2／RS-3／RS-5 的 badge | `test_r41_1_after_the_header_every_badge_…[feasible-attached]` |
| N7 | `tests/test_app_page.py` 的另一行被改動 | `test_r41_1_the_page_test_differs_from_app2_only_…` |
| N8 | 接受不是 `int` 的餘裕 | `test_r41_3_a_margin_that_is_not_an_int_fails_closed` |
| N9 | 第 1160 行保留整頁的 badge 斷言 | `test_r41_1_the_page_test_differs_…`、`test_r41_1_the_page_test_still_passes_in_full` |
| N10 | 負的餘裕直接交給 DF-2（拋出 → TX-APP-INTERNAL） | `test_r41_3_the_demo_cases_with_a_negative_margin_…`（第一次的突變刪掉了整個 `if` 的主體而成為語法錯誤，改為有效的突變後以兩個 AssertionError KILLED） |

第 10 節的 M24、M25 測的是已被取代的暫定做法；對應的新行為由 N1、N3、N4、N10 涵蓋。

### 15.3 Concerns 與問題的最後處置（以本表為準，取代第 12 節）

| ID | 最後處置 | Owner |
| --- | --- | --- |
| C-0（BLOCKED） | DA 裁決（CL-APP-14）→ R-41-1 實作；兩行 diff 與防護測試見 15.1；full pytest 0 failed。**結案** | —（#41 R1 核對兩行 diff；SPEC-APP 的 SIA 涵蓋） |
| Q-2 | DA 裁決（CL-APP-15）→ R-41-2：TX-APP-CP-UNKNOWN。**結案**。在結果中提供檢查點的種類或名稱併入 **TI-APP-FUELNAME-1**（範圍擴大為加油安排與休息安排的名稱與種類） | DA（TI-APP-FUELNAME-1；不是完成 OC-1 所必需） |
| Q-3 | DA 裁決（CL-APP-16）→ R-41-3：負數無條件進位的「-{n} 分」。**結案** | — |
| C-1（單位） | CL-APP-16：時間餘裕「分」、休息安排「分鐘」（G3 原型的單位）→ R-41-3。**結案** | — |
| C-2（RS-8 不顯示來源證據） | DA 確認，不修改（路線錯誤的結果沒有現有的來源證據，`evidence_rows=[]`）。**結案** | 之後後端提供路線錯誤的證據時：DA（SPEC-APP 的修訂） |
| C-3（公路的進入端） | DA 確認為 v1 的暫定做法；v1 沒有入口會產生。**Tracked** | DA（TI-APP-CONF-1 增列；W-PLN-RREQ／G-KB 的 derivation） |
| C-4（非空 `weather` fail closed） | DA 確認，在契約內。**Tracked** | W-CON-WX 的 Executor |
| C-5（markdown 跳脫、`chr(92)`） | DA 確認為 HOW，在契約內。**結案**（R1 照常審查） | #41 R1 |
| R-41-APP4-1 | 交 APP-4（端到端時負的時間餘裕、CL-APP-15 的標示、頁首之後的 badge） | APP-4 Executor |

### 15.4 E-1：full pytest（修正後）

`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q`（在 `10d12da` 的檔案上執行）：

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
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  8%]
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
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 19%]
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
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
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
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 85%]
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
........................................                                 [100%]
10480 passed in 288.07s (0:04:48)
exit=0
```

E-3～E-9 在修正後重新確認：上述 full pytest 包含 `tests/test_app_results.py`（69 個測試函式，含參數化共 107 項）的 E-4、E-7、E-8、E-9 全部測試，以及 `tests/test_app_page.py`、`tests/test_app_backend.py`、`tests/test_ui0_skeleton.py` 的全部測試。

### 15.5 交付、E-5 與 binding

- **Commits**（topic branch `oc1-run5-app`，只在本機，沒有 push；commit message 沒有任何 Claude 標記）：修正 `10d12da`（`[Modify] – Apply the DA ruling on the APP-3 blocker (R-41-1 to R-41-3)`，4 個檔）；本節在其後的 worklog commit。Stage 前核對：staged 清單只有 `app/mtc_app/results.py`、`texts.py`、`tests/test_app_page.py`、`tests/test_app_results.py`，沒有 `.env`、GPX、`data/`、zip 或 run record；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。
- **E-5**：`git diff --stat fbd3afb..10d12da`：

```text
 app/mtc_app/results.py    |  27 +++++-----
 app/mtc_app/texts.py      |  13 ++++-
 tests/test_app_page.py    |   4 +-
 tests/test_app_results.py | 124 ++++++++++++++++++++++++++++++++++++++++------
 4 files changed, 137 insertions(+), 31 deletions(-)
```

  `git diff --name-only 635b077..10d12da -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 是空的；`tests/test_app_page.py` 相對 `635b077` 只有第 1045、1160 行（CL-APP-14）；`texts.py`、`tests/app_support.py` 相對 `635b077` 只有增加的行。FM-6 不觸及。
- **Binding**：自我觀測 agentId `ae32243550de739e9`：集合 `{(claude-opus-5-5, high)}`，186 則，只有一個元素。正式核對由派工者進行。
- **Audit status**：#41 的 R1 尚未進行（包含 R-41-1 的兩行 diff）。本 worklog 不宣告 closure。

## 16. 結案（R-41-5）

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 28 之後），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改；不需要 R2（DA record 第 7.4 節）。

### 16.1 Audit chain

| 步驟 | 內容 |
| --- | --- |
| 實作與 BLOCKED | 實作 `14858e8`、worklog `aa83ce3`（run record 事件 22、23）。pytest `2 failed, 10456 passed`：APP-2 的兩個斷言（`tests/test_app_page.py:1045`、`:1160`）寫定了 APP-2 的佔位結果區，與 §6.3 的 RS-4、RS-2／RS-3 及 E-1「既有測試不修改」不能同時成立。本 Executor 回報 **`BLOCKED`**（C-0，required authority = Design Authority），並提出 Q-2（休息安排中種類不明的檢查點）、Q-3（負的時間餘裕）；沒有修改那兩個測試，也沒有為了通過而改用非 `st.badge` 的元件 |
| DA 裁決（C-0、Q-2、Q-3、C-1～C-5） | `docs/governance/records/decisions/decision-20261121-issue41-qda.md` 第 1～6 節與 `derivation-spec-app.md` §13 的 **CL-APP-14～CL-APP-16**（commit `e688d62`，事件 24）。C-0：比照 CL-APP-6，APP-3 只改那兩行斷言，不重開 #40；Q-2：TX-APP-CP-UNKNOWN「檢查點（{checkpoint_id}）」；Q-3、C-1：時間餘裕「{n} 分」、負數「-{n} 分」（超過的分鐘數無條件進位）、休息安排加「分鐘」；C-2～C-5 確認。要求 R-41-1～R-41-4、R-41-APP4-1。不是 E-DA/D2，沒有 escalation，不需要 acceptor |
| Targeted correction | `10d12da`（`app/mtc_app/results.py`、`texts.py` 的增加、`tests/test_app_results.py`、`tests/test_app_page.py` 第 1045、1160 行兩行），worklog `3a0ce12`（第 15 節；事件 25）。pytest `10480 passed`，0 failed；新的 10 項突變全部 KILLED |
| R1 | `primary_reviewer`，Claude path（R-PR，事件 7 的 Codex usage limit 證據）：`gov-primary-reviewer`（`claude-opus-5-5`／`high`，fresh，agentId `a0838cf476fda57b8`；派工者觀測 103 則，集合只有一個元素，符合；事件 26、27）。Record `docs/governance/records/audit/issue-41-c1-r1.md`（SHA-256 `11e985b912b288afab37d6b726b14cf9a80d42bc16baf6e41b958a3e1a4f84fb`）。Subject `3a0ce12`，BASE `635b077`，專用 worktree `cl41r1`。**`Verdict: PASS`**：沒有 blocking finding；AC(1)～AC(12)、RS-1～RS-19、CL-APP-1～16、follow-ups 與 H-4／H-3／H-2 的 §5 最低核對都符合；全套 pytest（R1 的 K-10）**`10480 passed in 307.83s`**；`tests/test_app_page.py` 相對 BASE 只有第 1045、1160 行且與 CL-APP-14 逐字相同（K-4）；`texts.py`、`tests/app_support.py` 沒有刪除的行（K-5）；reviewer 自己的 27 項 probe 全部通過，兩個 CL-APP-14 防護以暫時的違規副本證明會失敗（P7、P8）。Non-blocking：F-1（Low）；routing signal RS-41-01；OBS-1～OBS-3。**無 model diversity**（Executor 與 Primary 同為 `claude-opus-5-5`），不主張 diversity |
| DA 追加裁決 | `decision-20261121-issue41-qda.md` **第 7 節**（SHA-256 `ff3b8676c5ec4d56f353a96804975a619c9646d2450e68517637b6e2b10fd5a1`）與 `derivation-spec-app.md` §13 的 **CL-APP-17**（SHA-256 `409601d674daa52e763f9b60fa8c5704c39fa9b58a9014eb1de101984ad33a77`；commit `cf23321`，事件 28）。**APP-3 不需要程式或測試的修改，不需要 R2**；唯一的要求是本節（R-41-5，record-only，orch-default §7 P7，不改變受審 subject 的 identity）。不是 E-DA/D2，沒有 escalation |
| Executor binding | agentId `ae32243550de739e9`：派工者在事件 23 觀測 156 則、事件 25 觀測 189 則，集合都只有 (`claude-opus-5-5`, `high`)，符合。本節撰寫前再次自我觀測：集合仍只有 `(claude-opus-5-5, high)`，194 則 |

### 16.2 R-41-5：R1 的 routing signal、finding 與 observations 的處置（DA record 第 7 節）

| 項目 | R1 的判定 | DA 的處置 | 最後狀態 |
| --- | --- | --- | --- |
| **RS-41-01**：CL-APP-14 第 (ii) 點與 R-41-APP4-1 的「頁首之後的 badge」是否包含 RS-11 在 `st.table` 儲存格中的 badge 指令 | Routing signal | 第 7.2 節、**CL-APP-17**：只指 `st.badge` 元素（APP-2 `badges(at)` 的範圍），只能是 RS-2、RS-3、RS-5 的標籤；`st.table`／`st.dataframe` 儲存格中的 badge 指令另由 RS-11 規範，只在來源證據的「來源類型」欄，值只有 RS-11 的類型標籤（示範入口一律「模擬」，結果中的類型寫成旁邊的文字） | **DA 已裁決，結案**。本 Ticket 的 `test_r41_1_after_the_header_every_badge_is_one_rs2_rs3_or_rs5_requires` 只數 `st.badge` 的 Markdown 節點，`test_ac7_rs11_*` 核對來源類型欄，正是這個讀法；APP-4 依 R-41-APP4-2 核對 |
| **F-1**（Low，non-blocking）：`tests/test_app_results.py:552` 的 `assert not explanation["text"].endswith(explanation["planner_text"] + "X")` 幾乎恆真 | Non-blocking；建議改寫或刪除 | 第 7.3 節：接受為 non-blocking，不要求 correction。AC(4)／R-39-APP3-1 的證據是同一測試第 553～557 行的順序斷言與 R1 的 P10；**SPEC-APP 的 SIA 不得把第 552 行引為 AC(4) 的證據**。刪除或改寫只在之後有 Ticket 獲准修改 `tests/test_app_results.py` 時一併進行，記為 **TI-APP-TEST-1** | **DA：接受、不修改；tracked（TI-APP-TEST-1）**。本 worklog 第 6 節 AC(4) 列的證據依此讀：只有順序斷言與 `rejected` 的測試，不含第 552 行 |
| **OBS-1**：示範入口中結果本來就是 `simulated` 的列顯示「模擬」badge 加文字「模擬」 | Non-blocking | 第 7.3 節：**在契約內，不修改**（RS-11 與 UI_DESIGN §4 的規則逐字套用；要省略重複的字屬 SPEC-APP 的修訂） | **結案**（DA 知悉；APP-4 的瀏覽器檢查知悉） |
| **OBS-2**：`app/mtc_app/page.py` 第 14～15 行的模組說明仍寫 APP-2 的佔位 | Non-blocking | 第 7.3 節：**在契約內**（§6.3 只允許改結果區那一處）；說明文字的更新記為 **TI-APP-PAGEDOC-1**，由下一個獲准修改 `page.py` 的 work item（例如 G-ING、W-APP-CONF）一併處理；不影響行為 | **Tracked（TI-APP-PAGEDOC-1）** |
| **OBS-3**：`md()` 把換行換成空格 | Non-blocking | 第 7.3 節：**在契約內**（文字內容照原文顯示，只改變換行的呈現；v1 後端的固定文字沒有換行，只有 `attached` 的 Planner 文字可能有） | **結案**（APP-4 Executor 知悉） |

### 16.3 Concerns 與問題的最後處置（以本表為準，取代第 12 節與 15.3 的 owner 欄）

| ID | 最後處置 | Owner |
| --- | --- | --- |
| C-0（BLOCKED：E-1 與 §6.3 的衝突） | DA 裁決（CL-APP-14）→ R-41-1 實作（`10d12da`）→ R1 核對 diff 恰為那兩行（K-4）並以暫時的違規副本證明兩個防護生效（P7、P8）；RS-41-01 由 CL-APP-17 釐清。**結案** | —（已結案；SPEC-APP 的 SIA 照常涵蓋） |
| Q-2（休息安排中種類不明的檢查點） | CL-APP-15 → R-41-2 實作（TX-APP-CP-UNKNOWN）並經 R1 核對。**結案**；在結果中提供檢查點的種類或名稱併入 TI-APP-FUELNAME-1 | DA（TI-APP-FUELNAME-1；不是完成 OC-1 所必需） |
| Q-3（負的時間餘裕） | CL-APP-16 → R-41-3 實作並經 R1 核對（P6 的邊界）。**結案** | — |
| C-1（單位） | CL-APP-16（「分」「分鐘」）→ R-41-3。**結案** | — |
| C-2（RS-8 不顯示來源證據） | DA 確認（路線錯誤的結果 `evidence` 是空清單），R1 判在契約內。**結案** | 之後後端提供路線錯誤的證據時：DA（SPEC-APP 的修訂） |
| C-3（公路的進入端「{name}（{entry_ref_id}）」） | DA 確認為 v1 的暫定做法；v1 沒有入口會產生；R1 判在契約內。**Tracked** | DA（TI-APP-CONF-1；W-PLN-RREQ／G-KB 的 derivation） |
| C-4（非空 `weather` fail closed） | DA 確認；R1 的 P9 經頁面確認只顯示 TX-APP-INTERNAL。**Tracked** | W-CON-WX 的 Executor（實作天氣表時取代 RS-14） |
| C-5（markdown 跳脫、`chr(92)`） | DA 確認為 HOW；R1 判在契約內，並確認沒有弱化 APP-1 的路徑掃描（K-13、P3）。**結案** | — |

### 16.4 交給之後 Tickets 的要求（DA record 第 3.2、7.4 節；依 TI-CON-PLN-R29 放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-41-APP4-1 | APP-4 | 端到端逐一情境時，`replan-infeasible`、`replan-found` 的全部候選表顯示負的時間餘裕（CL-APP-16）而且沒有 TX-APP-INTERNAL；系統排入的休息依 CL-APP-15 標示；頁首之後的 badge 只有 RS-2、RS-3、RS-5 規定的標籤 |
| R-41-APP4-2 | APP-4 | 依 CL-APP-17 核對：頁首之後的 `st.badge` 只有 RS-2、RS-3、RS-5 的標籤；表格儲存格中的 badge 指令只在來源證據的「來源類型」欄，值只有 RS-11 的類型標籤（示範入口一律「模擬」）；R-41-APP4-1 的 badge 依此讀 |

Tracked items（不屬本 Ticket）：**TI-APP-TEST-1**（DA；F-1）、**TI-APP-PAGEDOC-1**（下一個修改 `page.py` 的 work item；OBS-2）、**TI-APP-FUELNAME-1**（DA；範圍擴大為加油安排與休息安排的檢查點名稱與種類）、**TI-APP-CONF-1** 增列的公路進入端名稱（C-3）。

### 16.5 最後狀態

- **受審 subject**：`3a0ce12`（實作 `14858e8`、修正 `10d12da`；worklog `aa83ce3`、`3a0ce12`）；R1 在這個 subject 上 `Verdict: PASS`，之後沒有程式或測試的變更。本節是其後的 record-only commit。
- **pytest**：`.venv/Scripts/python.exe -m pytest -q` → **`10480 passed`**（15.4 節，Executor 在 `10d12da` 的檔案上執行，0 failed；R1 的 K-10 在 `3a0ce12` 獨立重跑，`10480 passed in 307.83s`）。本節沒有重跑（只修改 worklog）。
- **E-5**：第 13 節與 15.5 節；R1 的 K-2～K-6 以 BASE `635b077` 重算，不得修改的路徑與 FM-6 都沒有變更，`tests/test_app_page.py` 只有那兩行。
- **本 Ticket 在任何階段都沒有任何真實 API 呼叫**：測試與示範的 Planner 一律是 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程中沒有載入 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有網路請求，沒有啟動 Streamlit 伺服器（只用 AppTest），沒有讀 `.env`、任何憑證或環境變數，沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程，沒有執行 `experiments/` 下的任何腳本。所有 Planner 的回應都是預先寫好的腳本，只證明程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。畫面與測試的資料全部是合成的。沒有 push、PR 或 merge。
- **Audit status**：Formal 的每票 independent audit（R1）已完成，`Verdict: PASS`，沒有 blocking finding；routing signal、finding 與 observations 已由 DA 裁決。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 16.6 NOT VERIFIED／NOT RUN（最後）

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 瀏覽器中的實際繪製：markdown 反斜線跳脫在前端的效果（含 emoji 短碼 `:name:`、`:material/…:` 在跳脫後是否仍被轉換）、`st.table` 儲存格中 badge 的顏色、375 像素與鍵盤操作 | NOT RUN（AppTest 不繪製前端；本 Ticket 不啟動伺服器或瀏覽器） | 不需要額外 authority；APP-4 Executor（瀏覽器檢查）；沒有瀏覽器時 BLOCKED，由 Orchestrator route |
| Streamlit 伺服器的實際啟動（HT-1、HT-2） | NOT RUN（APP-4 的範圍） | APP-4 Executor |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源（暮光終、加油站、路況）、規則 3 的產品實作、逐段天氣與天氣表（W-CON-WX）、知識庫的出處（W-PLN-KB）、正式入口的設定（W-APP-CONF） | NOT RUN（BLOCKED 或未 ready） | DA（derivation）；acceptor（RB-3、RB-7） |
| 真實 GPX、真實 Profile、住家附近的位置在結果區的表現（NV-APP-REAL） | NOT VERIFIED（需要私有資料） | acceptor（RB-7 的逐路徑授權） |
| APP-1、APP-2 的測試哨兵 `24.1234, 120.5678` 是否接近私人位置（Q-ACC-APP-2；本 Ticket 用的是 `0.1234, 0.5678`） | NOT VERIFIED（需要私有資料；只影響 push） | acceptor（push 前；RB-1、RB-7） |
| 一般模式（`live`）的實際路線取得與 RS-5 (b) 的整合路徑 | NOT RUN（只有合成 dict 的單元測試；SPEC-APP §8.2） | 之後的 work item（W-APP-CONF 等）；DA |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor（正式實驗只在使用者指示下執行） |

「畫面上不出現某字串」「沒有座標樣式」的結論，仍只限第 6、15 節列出的情境與合成輸入。
