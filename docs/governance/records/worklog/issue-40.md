# Worklog — Issue #40（SPEC-APP APP-2）頁面、輸入、流程與 session state（`texts.py`、`form.py`、`session.py`、`page.py`、兩個入口）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #40（SPEC-APP APP-2），OC-1 第五個 Formal run `run-20261121-oc1-run5` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **以第 15 節為準：targeted correction（R-40-1～R-40-4）之後回報 `DONE_WITH_CONCERNS`**，full pytest 0 failed。第一次回報是 `BLOCKED`（E-1 與 DD-APP-1／HT-1 的衝突，第 12 節 C-0）；Design Authority 以 `decision-20261121-issue40-qda.md`（CL-APP-6～CL-APP-10）裁決。第 1～14 節是第一次回報時的紀錄，只在本列與第 15 節之間有差異的地方以第 15 節為準。Independent audit（R1）尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run5-app`；Ticket BASE＝派工時的 HEAD `5f57466`。實作在 commit `f38aaae`，本 worklog 在其後的 commit（第 13 節） |
| 日期 | 2026-11-21 |

**本 Ticket 沒有任何真實 API 呼叫。** 兩個入口與測試的 Planner 一律是示範後端的 `LlmPlanner(DemoTransport)`（腳本化的回覆），或測試中同樣腳本化的 `LlmPlanner(DemoTransport)`；測試期間沒有建立真的 `anthropic.Anthropic`（`tests/app_support.py` 的假模組建構計數為 0），E-9 的子行程中 `sys.modules` 沒有 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有網路請求（guard 擋下 `socket.socket.connect` 與 `socket.create_connection`；第 7 節 E-4 與 D-12）；沒有啟動 Streamlit 伺服器（只用 AppTest）；沒有讀 `.env`、任何憑證或環境變數，沒有任何支出。所有 Planner 的回應都是預先寫好的腳本，只展示程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。畫面與測試的資料全部是合成的。

## 1. Contract reference

- **Ticket**：Issue #40 的內文。scratchpad 原文檔 `issue5-app-2-body.md` 以 `sha256sum` 重算為 `e9b82c4fca65abeb21f02599f744b37d8fe2be9479e9dae0360a23e57d457d02`，與派工內容的值相同。內文是 `derivation-spec-app.md` 第 6.0、6.2 節（Issue 引用 commit `726c32e`）。沒有呼叫 GitHub。
- **Spec**：SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`），讀了全文。特別依據：第 3.3、3.4 節；第 4.1 節 DD-APP-1～7；第 4.2 節 BE-1～BE-5；第 4.4 節 PG-1～PG-5；第 4.5 節 PF-1～PF-6；第 4.6 節 FI-1～FI-7；第 4.7 節 SS-1～SS-8；第 4.9 節 ER-1～ER-4；第 4.10 節（文字與用語）；第 6.0、6.2、9.2 節；**第 13 節 CL-APP-1～CL-APP-5**（Issue 建立之後追加；與上文衝突時以第 13 節為準）。
- **Follow-ups（TI-CON-PLN-R29；派工 pack 附上，屬本 Ticket 的契約）**：
  - `decision-20261121-issue39-qda.md` 第 3.2 節：**R-39-APP2-1**（SS-1 的 `now` 一律取自 `backend.now()`，CL-APP-3；頁面程式不另外讀時鐘）；**R-39-APP2-2**（E-8 的 AST 白名單：`mtc_app` 中只有 `backend.py` 可以匯入 `moto_copilot.pace`，只限 `timed_rows`、`classify`，CL-APP-1；`page.py`、`session.py`、`form.py`、`texts.py` 不匯入它）。
  - APP-1 worklog（`issue-39.md`）第 14 節：**C-7**（示範的合成暮光終與加油站營業時間固定在 2026-11-22，其他日期的結果可能令人意外）；**C-8**（以 `mtc_app.page` 重跑 E-9）。
  - Run 4 交給 G-APP 的要求（`decision-20261121-spec-pln-phase-acceptance.md` 第 6 節與實作它們的 SPEC-APP 決定）：**R-37-APP-1**（FI-2）；**R-38-APP-1**（SS-3、SS-4）；**R-PLN-APP-2**（ER-1～ER-4、SS-4）；**R-PLN-APP-3**（RS-1、RS-19；APP-3 的範圍，本 Ticket 的頁面不顯示 PlanResult 中除了 `data_mode` 與起點的 `kind` 以外的任何欄位）；**TI-PLN-UX-1**（acceptor 回覆前照 U-16 的現行文字；本 Ticket 不顯示路線錯誤的文字，RS-8 屬 APP-3）。
- **建立在其上（唯讀，沒有修改）**：APP-1 的 `app/mtc_app/backend.py`（BE-1～BE-5、`now()`）、`app/mtc_demo/*`（DM-1～DM-6）、`tests/app_support.py` 的既有內容；`src/moto_copilot/planner/run.py`（`start_plan`、`continue_plan`、七種 Outcome、`PlanResultInvalid`）、`planner/form.py`（`PlanForm`、`FormError`、`FREE_TEXT_MAX_CHARS`、`FORM_ERROR_CODES`）、`planner/understand.py`（`apply_answers` 的答案格式：題號 → 選項字串或分鐘數的 `int`）；`plan.texts`、`plan.tables`、`plan.display`；G3 的 `docs/ui/UI_DESIGN.md`、`UI_FLOW.md`、`prototype/index.html` 與 `docs/ui/UI_CR01_DELTA.md`、`docs/cr/CR-01-appendix/ui0_decision_table.md`；`app/ui0_*.py`（只讀過 `ui0_mock_app.py` 的版面做法，沒有匯入、沒有複製其資料）。
- **治理**：`.claude/agents/gov-executor.md`；Bindings m3 第 2.5、2.6、3.4、3.6、4、5、7 節；`decision-20261117-high-risk-categories.md` 第 3～5 節；run record `run-20261121-oc1-run5.md` 第 1 節與事件。
- **讀過的教訓**（派工內容）：不回顯輸入、引文、座標或模型輸出（repr、訊息、例外參數、畫面上的錯誤文字都不含）；畸形輸入 fail closed；公開出口清除例外鏈；「所有輸入」的宣稱只限於測過的範圍；模擬的證據一律標示為模擬，不寫成實際執行。

## 2. Executing role and binding reference

- **角色與派工**：角色是 `executor`，由 Orchestrator（root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation，沒有替代。
- **Binding 證據**（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-aee696293a276707e.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`。
- **自我觀測**：agentId `aee696293a276707e`。以 Bindings 3.6 的方法掃描 jsonl：實作中途觀測到的 (model, effort) 集合是 `{(claude-opus-5-5, high)}`，163 則（只有一個元素）；結案前的掃描見第 13 節。這是自我觀測，正式核對由派工者進行。
- **Bounded assignments**：沒有使用（沒有派工任何 subagent）。

## 3. 範圍與排除

- **新增**（全部是 §6.2「範圍」列出的檔案、§6.0 允許的 `tests/app_support.py` 的增加內容與本 worklog）：
  - `app/mtc_app/texts.py`（第 4.10 節的 (C)、(G3)、(DA) 文字；欄位名稱）；
  - `app/mtc_app/form.py`（FI-1～FI-7）；
  - `app/mtc_app/session.py`（SS-1～SS-8；ER-1～ER-4）；
  - `app/mtc_app/page.py`（PG-1～PG-5、PF-1～PF-6；結果區以 APP-3 的介面 `render_plan_result` 預留，APP-2 只顯示 TX-APP-IDLE）；
  - `app/main.py`、`app/demo.py`；
  - `tests/test_app_page.py`；
  - `tests/app_support.py`：只在檔尾**增加**兩節（AppTest 輔助；Windows 上 AppTest 的 loopback `socketpair`，D-12），並在模組說明加一行；既有的 fixture 與函式一字未改；
  - `docs/governance/records/worklog/issue-40.md`。
- **沒有修改**：APP-1 的 `app/mtc_app/__init__.py`、`backend.py`、`app/mtc_demo/*`；`src/`、`experiments/`、`app/ui0_*.py`、既有測試與 `tests/conftest.py`、`tests/routing_synthetic.py`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`、run record 與其他 records。FM-6 的 16 個檔與分析計畫檔不觸及；`ingest/`、`pace/`、`experiments/e1_lite/` 下沒有新增 `.py`（E-5，第 7 節）。
- **排除**（§6.2）：結果的呈現細節（RS-\*，APP-3）；端到端與實際啟動、瀏覽器檢查（APP-4）；上傳（G-ING）。`app/mtc_app/results.py` 沒有建立。

## 4. Work performed

1. **`texts.py`**：(C) U-3、U-6 三則、U-7、U-9、期限未選時的名稱與說明、「回覆並繼續規劃」、「Planner 的補充說明」「這不是有效的建議」、路線來源的三個標籤與「資料快照」、「沒有可用的路線，尚未規劃」「可以怎麼做」；(G3) RS-2 的六個狀態標籤（文字與顏色）、「模擬」「資料快照」「真實 API」（文字與顏色）、兩個分頁的名稱、TX-APP-IDLE、TX-APP-INF-POINTER、「騎士 Profile 與歷史 GPX」「可用的公路與地標」；(DA) 第 4.10 節表中的每一則（TX-APP-STATION 依 CL-APP-4，`NOT_APPLICABLE` 是「不適用」）與 PG-1 的標題；PF-2 的三張 metric 與表格欄名、SS-5 的欄位名稱。TX-APP-MISSING 取自 `backend.COMPONENTS`（APP-1 的 BE-3），不重複；與 (S) 常數相同的字（「期限」「日期」「最早可出發時間」「行程型態」「出發油量」與 TX-APP-SELF-CHECK）以 `import` 取自 `plan.texts.CONFLICT_FIELD_LABELS` 與 `plan.tables.MANUAL_CHECK_SUFFIX`（D-5）。`u6_category_short` 只替換 U-6 第二則中的〈類別〉、「目前 N 段」「需要 30 段」三處。
2. **`form.py`**：欄位的固定 key；`init_defaults`（日期預設為 `backend.now()` 的 `+08:00` 日期；時間、油量、行程型態為空；Snapshot Mode 正式入口預設關閉、示範入口每次都設為開啟；示範入口的路徑欄位每次都設為情境的 `target_gpx_label` 或空字串）；`render_fields`（DELTA §4 的順序：行程描述、U-3、示範說明、錯誤位置、可用的公路與地標、日期、最早可出發時間、期限（FI-3 的名稱、未選時的說明、U-9 的位置）、出發油量（FI-2 的元件）、行程型態、目標路線 GPX 的路徑（示範入口 `disabled`）、Snapshot Mode（示範入口 `disabled`）、「規劃」）；`FieldValues`（凍結，`repr` 不含任何值）；`changed_fields`；`fuel_is_valid`（FI-2）；`app_errors`（FI-4 的欄位錯誤與 FI-2）；`compose`（FI-4）；`form_errors`（FI-5，FM-2 代碼 → 欄位與固定文字）；`show_errors`。
3. **`session.py`**：SS-2 的 key 常數與 `clear_result`；`NotReady`；`plan`（SS-1、SS-6、ER-1）；`dispatch`（SS-4）；`is_required`、`render_clarification`、`_reply`（SS-3、ER-1）；`cancel_if_changed`（SS-7）；`stale_reason`（SS-5）；`form_messages`、`not_ready_text`（SS-8）。
4. **`page.py`**：`DemoChoice`、`DemoPanel`（PG-4 的示範控制，由示範入口傳入）；`data_mode_label`（PG-3）；`render_demo_panel` 與載入情境的 callback（PG-4）；`render_profile`（PF-1～PF-5）；`render_plan_result`（APP-3 的介面，APP-2 只顯示 TX-APP-IDLE）；`render_outcome`（SS-8 與結果區的 ER-1）；`render`（PG-1 的順序；PG-2；FI-5、SS-8、FI-3 的 U-9、PG-3 的標籤在規劃之後填入預留的位置）。
5. **`main.py`、`demo.py`**：各一個 `main()`，以 `try/except Exception` 包住 `page.render(...)`，捕捉到時只顯示 TX-APP-INTERNAL（PG-5）。`demo.py` 每次執行以 session state 的 `demo_case` 建立 `DemoBackend`，並傳入 `DemoPanel.of(DemoBackend.cases())`。
6. **測試**：`tests/test_app_page.py`（78 個測試函式，含參數化共 101 項）與 `tests/app_support.py` 的增加內容。

## 5. Decisions and assumptions（HOW，都在契約內）

- **D-1 示範入口的差別由 `DemoPanel` 傳入（DD-APP-2、PG-4、FI-6、FI-7）。** DD-APP-2：頁面不以 `isinstance` 或模式字串分支，「兩個入口的差別只在傳入的後端，以及示範後端提供的示範控制」；只有 PG-3、RS-11 的模擬標示依 `backend.mode`。APP-1 的 `DemoBackend` 沒有繪製控制的方法（也不能修改），所以示範入口把情境（`DemoBackend.cases()` 的代號、標籤、`preset`）包成 `page.DemoPanel` 傳給 `render(backend, demo=...)`。頁面只依「有沒有傳入示範控制」決定：示範橫幅與控制、行程描述欄下的 TX-APP-DEMO-SCRIPT、路徑欄位的 `disabled` 與 TX-APP-DEMO-GPX、Snapshot Mode 的固定開啟與 TX-APP-DEMO-SNAPSHOT。「模擬」標籤只依 `backend.mode == "demo"`。頁面沒有任何依入口不同的判定。
- **D-2 APP-3 的介面。** 結果區（PlanOutcome）是 `page.render_plan_result(result, result_meta, *, mode, route_area, trip_tab, validation_tab)` 的一次呼叫；APP-2 的這個函式只在兩個分頁顯示 TX-APP-IDLE（§6.2「APP-2 先放只顯示 TX-APP-IDLE 的位置」）。APP-3 以 `mtc_app.results.render_plan_result`（同一個簽名）取代這一處。呼叫已包在 ER-1 中（例外 → 清除結果、TX-APP-INTERNAL、兩個分頁回到 TX-APP-IDLE），`route_area` 是 PG-1 第 6 個位置的 `st.empty()`。
- **D-3 只在當次執行顯示、不存入 session state 的訊息。** SS-2「不存其他物件」，SS-4「FormBlocked 與 app 層欄位錯誤不清除目前的結果」。所以 FormBlocked 與 app 層的欄位錯誤、TX-APP-CLARIFY-INCOMPLETE、TX-APP-CLARIFY-CANCELLED、ER-1 的 TX-APP-INTERNAL 都只在產生它們的那一次執行中顯示（`session.RunNotes` 是區域變數），不存入 session state；`OUTCOME` 保留目前的結果（FormBlocked 不取代它）。下一次互動時這些訊息消失；儲存的 Outcome（PlannerUnavailable、RefuelUnsupported、BreakBlocked 的訊息，PreparationFailed、NotReady 的分頁文字）每次都依 `OUTCOME` 顯示。
- **D-4 `NotReady` 不存 `submitted`。** NotReady 與欄位的值無關（SS-1 (1) 不讀表單），所以存入時 `SUBMITTED` 是 None，修改欄位不會出現 TX-APP-STALE。其他 Outcome（含 Clarification）都存下產生它的 `FieldValues`。
- **D-5 欄位名稱與 (S) 文字。** FI-1 只寫元件，沒有寫標籤；標籤取自 FI-2（「出發油量（%）」）、FI-1（「目標路線 GPX 的檔案路徑」）與 DELTA §4 的欄位名稱（「行程描述」「日期」「最早可出發時間」「行程型態」「Snapshot Mode」「規劃」），SS-5 的欄位名稱取 DELTA §4 的欄位欄（目標 GPX 是「目標路線 GPX」，期限是目前的名稱）。其中與 `plan.texts.CONFLICT_FIELD_LABELS` 相同的字以 `import` 取得；TX-APP-SELF-CHECK（DA 文字）與 `plan.tables.MANUAL_CHECK_SUFFIX` 一字不差，也以 `import` 取得（E-7 的「不重複 `plan.texts`」，測試另把 `plan.tables` 也算進去）。這些都在 `test_e7_*` 逐字核對。
- **D-6 FM-2 代碼的欄位**（FI-5「每一個欄位旁再一次」）：油量的兩個代碼 → 出發油量；`no_route_input`、`free_text_too_long`、兩個輸入保護代碼 → 行程描述；`target_gpx_ref_invalid`、`turnaround_without_gpx`、`turnaround_invalid` → 目標路線 GPX 的路徑（v1 沒有折返位置欄位）；`departure_not_on_plan_date`、`naive_datetime` → 最早可出發時間；`deadline_not_after_departure`、`window_over_24h` → 期限。`test_ac5_form_errors_cover_every_fm2_code` 覆蓋 `FORM_ERROR_CODES` 的全部 13 個代碼。
- **D-7 位置。** 行程描述欄下方依序是 U-3、（示範入口）TX-APP-DEMO-SCRIPT、錯誤與 SS-8 訊息的位置；ER-1 的 TX-APP-INTERNAL 顯示在 PG-1 第 4 個位置（規劃進度）；TX-APP-CLARIFY-CANCELLED 顯示在第 5 個位置（追問區塊）；NotReady 在兩個分頁以 `st.warning`、TX-APP-IDLE 與 TX-APP-NO-PLAN 以 `st.info`、PreparationFailed 以 `st.error`。綠色只可能出現在 APP-3 的 PASS／FEASIBLE；本 Ticket 不使用 `st.success`。
- **D-8 正式入口的 Snapshot Mode 預設關閉**（G3 原型的勾選框預設不勾）；示範入口固定開啟（FI-7）。所以正式入口沒有結果時的資料模式標籤是「真實 API」（gray），開啟開關時是「資料快照」（PG-3「沒有結果時依 Snapshot Mode 的開關」）。
- **D-9 欄位的初始值。** 以 session state 設定初始值，元件不再傳 `value=`（時間、油量、行程型態照 FI-1 傳 `value=None`／`index=None`），避免 Streamlit 的「同時以 `value` 與 Session State API 設定」警告；載入情境的 callback 直接寫入欄位的 key。欄位 key 定義在 `form.py`（「表單欄位的值由各元件自己的 key 保存」）；SS-2 的 key 定義在 `session.py`。
- **D-10 追問元件的 key 含 `request_id`**（`pending_ctx.request_id`，`uuid4().hex`），所以同一個 session 中下一輪追問不會帶著上一輪的選擇；回覆之後區塊被清空，元件的狀態由 Streamlit 自動清除。
- **D-11 預留位置。** 頁面先以 `st.empty()`／`st.container()` 預留表單上方的摘要、各欄位旁、期限下方、規劃進度、追問、路線確認、過期提示與兩個分頁的位置，規劃之後在同一次執行中填入，所以按「規劃」的那一次就依 PG-1 的順序顯示；沒有使用 `st.rerun()`（規劃進度依 SS-6 在當次收合成一行）。
- **D-12 E-4 的 guard 與 Windows 上的 AppTest。** AppTest 為每個 script runner 建立 asyncio event loop；Windows 的 proactor loop 呼叫 `socket.socketpair()`，標準函式庫以同一行程中 127.0.0.1 上兩個 socket 的 TCP 連線模擬它（`socket.py` 的 fallback），guard 之下這個 `connect` 拋出例外，任何 AppTest 都無法執行（實際觀測：`test_e4_an_apptest_run_is_under_the_guard` 第一次執行時失敗於 `asyncio.proactor_events._make_self_pipe`）。`tests/app_support.py` 增加 `apptest_socketpair` fixture：**`no_network_no_llm` 的兩項拒絕不變**，只在 Windows 把 `socket.socketpair` 換成同一個模擬，它唯一的連線經模組載入時保存的 `connect` 連到它剛在 127.0.0.1 建立的 listening socket，並核對接受的對端就是它自己的 client socket；其他任何 `connect` 與 `create_connection` 仍拋出例外。`test_e4_the_socketpair_of_the_event_loop_connects_only_to_itself`、`test_e4_the_network_guard_is_in_effect`、`test_e4_an_apptest_run_is_under_the_guard` 證明。這不是對外的網路連線（不離開本行程）；列為 C-2 供審查注意。
- **D-13 規劃進度在例外時**仍更新為 TX-APP-STEPS-DONE、`state="complete"`（SS-6 的字面），其下是 TX-APP-INTERNAL。
- **D-14 `import moto_copilot.planner.run as run`**：頁面以 `run.start_plan`、`run.continue_plan` 呼叫（測試以 monkeypatch 計數），匯入的形式也符合 APP-1 的 E-8 白名單（`moto_copilot.planner.run`），APP-1 的 `test_app_backend.py` 對新的 `mtc_app` 檔案照常通過。
- **D-15 PG-2 的 `st.set_page_config(page_title=TX-APP-TITLE, layout="centered")`** 在 `render` 一開始呼叫；`page_title` 是頁首標題（DA 文字），PG-2 沒有指定。

## 6. E-2：AC 的測試（`tests/test_app_page.py`，全部 PASS）

| AC／要求 | 內容 | 測試 | 結果 |
| --- | --- | --- | --- |
| AC(1) | `app/main.py`：PG-1 的順序；沒有示範橫幅、示範控制、「模擬」；Profile 區 TX-APP-PROFILE-NOT-SET、TX-APP-PROFILE-UPLOAD-PENDING、U-7，沒有 U-6 第一則、沒有上傳元件；按「規劃」→ TX-APP-NOT-READY 與七個項目（兩個分頁），`start_plan`、`new_context` 0 次，`builtins.open`、`io.open`、`os.open` 0 次（欄位空白與填好路徑兩種） | `test_ac1_main_page_order_pg1`、`test_ac1_main_has_no_demo_banner_no_demo_controls_and_no_simulated_label`、`test_ac1_main_profile_block_pf3_pf4_pf5`、`test_ac1_main_plan_is_not_ready_with_no_backend_call_and_no_file_opened[False/True]` | PASS |
| AC(2) | `app/demo.py`：「模擬」、TX-APP-DEMO-BANNER、示範控制（PG-4 的順序）；載入**每一個**情境後欄位等於 `preset`、不規劃；三張 metric、類別表、U-6：足夠（`feasible-attached`）、不足（`default-margin` 的 C3：1 段／需要 2 段）、`n_trips = 0`（合成的 StubBackend：U-6 第一則、「—」）；載入時清除結果與追問 | `test_ac2_demo_has_the_simulated_label_the_banner_and_the_controls`、`test_ac2_loading_a_case_fills_the_fields_with_its_preset_and_does_not_plan[17 個情境]`、`test_ac2_loading_clears_the_result_and_the_clarification`、`test_ac2_profile_with_enough_data_pf2`、`test_ac2_profile_with_a_short_category_pf2`、`test_ac2_pf2_no_trips_uses_the_first_u6_text_and_none_shows_a_dash`、`test_pf6_the_vocabulary_names_only`、`test_fi7_the_demo_snapshot_switch_stays_on_and_fi6_the_path_is_the_cases` | PASS |
| AC(3) FI-2（R-37-APP-1） | 12.3、12、0、100 原值（`float`）到達 `PlanForm`；12.34 是 TX-APP-FE-FUEL-PRECISION（摘要與欄位旁），不建立 `PlanForm`、不呼叫 `start_plan`；100.1、−0.1 被 1.67.0 的元件重設為 None（見第 8 節），所以到達 `PlanForm` 的是 None（`start_fuel_missing`），從未是 100.1、−0.1；檢查函式的單元測試（NaN、inf、`True`、字串、1e-7 等） | `test_ac3_fuel_with_at_most_one_decimal_reaches_the_plan_form_unchanged[4]`、`test_ac3_fuel_with_two_decimals_is_a_field_error_and_does_not_reach_the_plan_form`、`test_ac3_fuel_out_of_range_is_reset_by_the_widget_and_never_reaches_the_plan_form[2]`、`test_ac3_fi2_the_check_itself` | PASS |
| AC(4) FI-3 | 未選「期限」與說明；「來回」「單向」時 `DEADLINE_LABELS`；標籤改變時已填的 16:45 保留（**不需要 U-9 的退路**）；起點是出發錨點的結果之後，期限欄與出發油量欄之間有 U-9；結果之前與其他起點時沒有 | `test_ac4_the_deadline_label_follows_the_trip_type_and_keeps_its_value`、`test_ac4_u9_under_the_deadline_after_a_start_anchor_result`、`test_ac4_no_u9_before_a_result_or_for_another_origin` | PASS |
| AC(5) FI-5（S26） | `FormBlocked`：U-2（`TX_INPUT_GUARD`）在行程描述欄與日期欄之間，摘要在 Trip Planner 標題與行程描述欄之間；transport 0 次；錯誤與畫面的其他元素不含行程描述中的可辨識字串（`ZQXMARK`、「12 號」）；檔名的輸入保護用 `TX_GUARD_FILE`；FormBlocked 不取代目前的結果；FI-4 的 app 層錯誤（最早可出發時間、期限、日期）不建立 `PlanForm`；其他 FM-2 代碼（`deadline_not_after_departure` 用目前的期限名稱、`no_route_input`、`free_text_too_long`）；13 個代碼的對應 | `test_ac5_form_blocked_u2_under_the_field_summary_on_top_no_planner_call`、`test_ac5_the_file_name_guard_uses_its_message`、`test_ac5_form_blocked_keeps_the_current_result_ss4`、`test_ac5_app_level_errors_fi4_no_plan_form`、`test_ac5_date_missing_is_a_field_error`、`test_ac5_other_fm2_codes_show_their_fixed_texts`、`test_ac5_form_errors_cover_every_fm2_code` | PASS |
| FI-4 | `PlanForm` 的組成（日期、`+08:00` 的時間、空字串 → None、`target_gpx_ref` 取自 `form_extras()`、折返 None、`data_mode`）；行程描述不修剪；`ctx.now == backend.now()`（R-39-APP2-1）；`request_id` 是 32 個十六進位 | `test_fi4_the_plan_form_is_composed_as_fi4_says`、`test_fi4_the_trip_description_is_not_trimmed` | PASS |
| AC(6) SS-3（R-38-APP-1） | 追問區塊（`st.chat_message`）的題目文字、選項與 ClarificationRequest 相同，初始未選；`PENDING is outcome.pending`；必答題沒答 → TX-APP-CLARIFY-INCOMPLETE、`continue_plan` 0 次；可不答的題目留空能送出（答案只含已答的題號）；DM-4 (4)、(3) 的結果；`continue_plan` 收到的 `pending`、`ctx` 與存下的是同一個物件（`is`），答案的 key 是 `int`；`pickle` 的 `dumps`、`dump`、`loads`、`load`、`Pickler`、`Unpickler` 被換成拋出例外的函式而流程仍通過；`runner.enforceSerializableSessionState` 是 False；分鐘數的題目（合成的 StubBackend 與腳本：`options` 是 None）是 1～600 的整數元件、必答、答案是 `int`；必答規則的單元測試；`continue_plan` 再回傳 Clarification 是程式錯誤 | `test_ac6_the_clarification_block_shows_the_request_as_it_is`、`test_ac6_a_required_question_left_empty_is_incomplete_and_continue_plan_is_not_called`、`test_ac6_optional_questions_may_stay_empty`、`test_ac6_item4_one_round_several_questions_gives_the_dm4_result`、`test_ac6_item3_the_direction_question_gives_the_dm4_result`、`test_ac6_a_minutes_question_is_a_required_whole_number`、`test_ss3_the_required_rule`、`test_ss3_a_second_clarification_is_a_program_error` | PASS |
| AC(7) SS-7 | 追問期間修改欄位 → TX-APP-CLARIFY-CANCELLED，追問區塊與元件消失，五個結果 key 都清除，`continue_plan` 0 次，沒有過期提示 | `test_ac7_changing_a_field_while_a_clarification_is_pending_cancels_it` | PASS |
| AC(8) SS-5 | 有結果後修改欄位 → TX-APP-STALE 列出欄位名稱（「出發油量」；「行程描述、出發油量、行程型態」；期限的目前名稱），位置在分頁之上；舊結果是同一個物件；資料模式標籤仍描述舊結果；改回原值後提示消失；`changed_fields` 的順序 | `test_ac8_changing_a_field_after_a_result_marks_it_stale_and_keeps_it`、`test_ss5_changed_fields_in_form_order` | PASS |
| AC(9) SS-8 | `PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`（追問的方向不答）的訊息在行程描述欄下方，兩個分頁 TX-APP-NO-PLAN；`PreparationFailed` 的 `message` 在兩個分頁（不在行程描述欄下），沒有計畫狀態；沒有結果時 TX-APP-IDLE；APP-2 的結果位置是 TX-APP-IDLE；SS-6 的進度收合、只有 TX-APP-STEPS、沒有百分比 | `test_ac9_outcomes_shown_under_the_trip_description[2]`、`test_ac9_break_blocked_after_the_reply`、`test_ac9_preparation_failed_in_both_tabs`、`test_ss8_idle_without_a_result_and_the_apptwo_result_place`、`test_ss6_the_progress_collapses_into_one_line_and_shows_no_percentage` | PASS |
| AC(10) ER-1～ER-4 | `start_plan` 拋出含可辨識字串（`ZQX-APP2-SECRET`、座標形、Windows 路徑形）的例外：畫面上的錯誤只有 TX-APP-INTERNAL，那個字串不在任何元素（含 protobuf 文字）中，`pending` 與結果都清除，session state 中沒有例外物件；`continue_plan`、`new_context`、結果區、`PlanResultInvalid`、未知的 Outcome 同樣；沒有 retry | `test_ac10_an_exception_of_start_plan_shows_only_the_internal_text`、`test_er1_an_exception_of_continue_plan_shows_only_the_internal_text`、`test_er1_an_exception_of_new_context_shows_only_the_internal_text`、`test_er1_a_plan_result_invalid_is_a_program_error`、`test_er1_an_exception_of_the_result_area_shows_only_the_internal_text`、`test_er1_an_unknown_outcome_is_a_program_error`、`test_er4_no_retry_after_an_exception`、`test_e8_er2_no_input_type_is_built_in_an_except_block` | PASS |
| AC(11) PG-3、PG-5 | PG-3：結果的 `data_mode`（snapshot → 資料快照 blue；live → 真實 API gray；其他值 fail closed）、沒有結果時依開關；正式入口開關關／開；示範入口有結果時「資料快照」＋「模擬」。PG-5：`page.render` 拋出例外時兩個入口都只顯示 TX-APP-INTERNAL（沒有例外的類別、訊息、traceback，`at.exception` 為空）；不存在的示範情境同樣；`RerunException`、`StopException`、`ScriptControlException` 是 `BaseException` 而不是 `Exception` 的子類別（1.67.0 原始碼：`streamlit/runtime/scriptrunner_utils/exceptions.py`）；`st.rerun()` 穿過入口的處理 | `test_ac11_pg3_the_data_mode_label`、`test_ac11_pg3_the_label_follows_the_switch_without_a_result_and_the_result_after`、`test_ac11_pg5_an_exception_of_the_page_shows_only_the_internal_text[main.py/demo.py]`、`test_ac11_pg5_a_bad_demo_case_shows_only_the_internal_text`、`test_ac11_pg5_streamlit_control_exceptions_are_not_caught`、`test_ac11_pg5_a_rerun_passes_through_the_entry` | PASS |
| AC(12) E-4 | 見第 7 節 | `test_e4_*`（4 個） | PASS |
| AC(12) E-7 | 見第 7 節 | `test_e7_*`（5 個） | PASS |
| AC(12) E-8 | 見第 7 節 | `test_e8_*`（10 個） | PASS |
| AC(12) E-9（C-8） | 見第 7 節 | `test_e9_*`（3 個） | PASS |
| R-39-APP2-1 | `now` 只取自 `backend.now()`：`ctx.now == NOW`（示範後端的 clock）；AST：`*.now()` 的呼叫只有 `backend.now()`，沒有 `time.time` 等；FORBIDDEN_NAMES 含 `today`、`utcnow` | `test_fi4_the_plan_form_is_composed_as_fi4_says`、`test_e8_r39_app2_1_the_only_clock_is_backend_now`、`test_e8_dd_app5_no_forbidden_name` | PASS |
| R-39-APP2-2 | `mtc_app` 中只有 `backend.py` 匯入 `moto_copilot.pace`，只限 `{timed_rows, classify}`；APP-2 的檔案與兩個入口不匯入 `pace` | `test_e8_cl_app1_only_backend_imports_pace_and_only_two_names`、`test_e8_dd_app3_the_imports_of_the_app2_files`、`test_e8_the_import_check_catches_what_it_must` | PASS |
| C-7（APP-1） | 見第 12 節 C-3 | 載入情境後日期是 `DEMO_DAY`（`test_ac2_loading_a_case_fills_…[17]`） | 處置見 C-3 |
| C-8（APP-1） | E-9 以 `mtc_app.page` 與 `main.py` 的匯入重跑 | `test_e9_importing_mtc_app_page_and_the_main_entry_loads_no_llm_no_demo_no_skeleton` | PASS |
| TI-PLN-UX-1 | 本 Ticket 不顯示路線錯誤（RS-8 屬 APP-3），U-16 的文字沒有改動 | （沒有相關程式） | N/A |
| R-PLN-APP-3 | 本 Ticket 的頁面只讀 PlanResult 的 `adopted_conditions.data_mode`（PG-3）與 `adopted_conditions.route_request.origin.kind`（FI-3），其他欄位由 APP-3 顯示 | 程式閱讀；`test_ss8_idle_without_a_result_and_the_apptwo_result_place` | 本 Ticket 的部分符合 |

## 7. E-1、E-3～E-9

- **E-1**：第 11 節。**未滿足一項**：`tests/test_ui0_skeleton.py::test_app_depends_only_on_streamlit_and_the_standard_library` 失敗（C-0，BLOCKED）。沒有新增 xfail／skip；沒有修改任何既有測試；`tests/test_ui0_skeleton.py` 的其他測試（含同樣以 `app/*.py` 掃描新入口的 `test_app_never_reads_writes_or_logs_uploaded_content`、`test_no_green_success_alert_is_used`、`test_app_never_creates_or_writes_a_rule_result_or_plan_status`、`test_screen_text_has_no_forbidden_claims`）、`tests/test_streamlit_theme.py`、`tests/test_app_backend.py` 與其他既有測試全部通過。
- **E-3**：測試與畫面的資料全部是合成的：示範後端（DM-1，0°N、0°E 附近的公式產生值，「示範」開頭的地名）、測試中的 StubBackend（合成的配速表表頭與腳本化的 UNDERSTAND 回覆，地點代號是示範後端的 `DEMO-*`）。測試中的「可辨識字串」（`ZQX-APP2-SECRET 24.1234, 120.5678 C:\rider\ride.gpx`、`ZQXMARK`、`ride_0001.gpx`、`C:\some\where.gpx`）是為了證明它們**不**出現在畫面上而寫的虛構字串，不是任何人的位置或檔名。diff 與本 worklog 中沒有真實軌跡、住家附近的座標、真實檔名或私人位置。
- **E-4**：每個測試（含每一次 AppTest 執行）都在 `guard` fixture（`apptest_socketpair` ← `no_network_no_llm`）之下：`socket.socket.connect` 與 `socket.create_connection` 拋出 `NetworkUsed`（`test_e4_the_network_guard_is_in_effect`），AppTest 執行期間也是（`test_e4_an_apptest_run_is_under_the_guard`）；Windows 的 `socketpair` 只連到自己（`test_e4_the_socketpair_of_the_event_loop_connects_only_to_itself`，D-12）。`anthropic` 是假模組，`Anthropic` 的建構計數在每個測試結束時核對為 0（`test_e4_the_anthropic_client_counter_is_in_effect` 證明計數生效）；E-9 的子行程中 `sys.modules` 沒有 `anthropic`。
- **E-5**：第 13 節（`git diff --stat 5f57466..f38aaae`；`git diff --name-only 5f57466..f38aaae -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 為空；FM-6 與 APP-1 的檔案沒有變更）。
- **E-6**：第 9 節。
- **E-7**：`test_e7_no_plan_text_is_copied_into_the_app_modules`（APP-2 的六個檔中沒有任何字串常數等於 `plan.texts` 或 `plan.tables` 的文字；代碼形的大寫字串 PASS／FAIL／UNKNOWN 除外）；`test_e7_the_da_texts_are_word_for_word_the_record`（每一則 (DA) 文字、TX-APP-FE 的 11 個代碼、TX-APP-STOP 的 4 個、TX-APP-STATION 的 4 個（`NOT_APPLICABLE` 依 CL-APP-4）、TX-APP-MISSING 的 7 個名稱都逐字出現在本 record）；`test_e7_the_c_and_g3_texts_are_word_for_word_their_sources`（(C) 文字逐字在 DELTA 與 U-1～U-22 的裁決表；(G3) 文字在 UI_DESIGN 與原型）；`test_e7_u6_replacement_touches_only_the_three_places`；`test_e7_no_forbidden_wording_in_the_page_texts`（P90、百分位、警特報、Google Maps、已驗證、經過驗證、只留在、不寫入磁碟、只在記憶體、這台電腦等都不在 APP-2 的字串中；「不是實驗結果」只以否定句出現）。
- **E-8**：`test_e8_dd_app3_the_imports_of_the_app2_files`（APP-2 的四個模組與兩個入口只匯入標準函式庫（不含 `logging`、`socket`、`urllib`、`http`、`pickle`、`subprocess` 等）、`streamlit`、`moto_copilot.plan`、`planner.run`／`form`／`types`／`profile`、`mtc_app`；`demo.py` 另外 `mtc_demo`；沒有 `pace`、`planner.llm`、`anthropic`、`experiments`、`ui0_*`、`ingest`、`routing`）；`test_e8_cl_app1_only_backend_imports_pace_and_only_two_names`；`test_e8_the_import_check_catches_what_it_must`；`test_e8_dd_app5_no_forbidden_name`（沒有 `open`、`write_text`、`print`、`getenv`、`environ`、`secrets`、`exception`、`unsafe_allow_html`、`dotenv`、`logging`、`success`、`html`、`components`、`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`pickle`、`deepcopy`、`capture_locals`、`excepthook`、`TracebackException` 等）；`test_e8_r39_app2_1_the_only_clock_is_backend_now`；`test_e8_er2_no_input_type_is_built_in_an_except_block`（5 個 `except Exception:`，都不綁定例外、只有一行 `failed = True`，其中沒有建構任何輸入型別）；`test_e8_ss4_outcomes_are_recognised_only_with_isinstance`（沒有 `__name__`、`repr(`、`type(outcome)`、`__class__`、`object.__setattr__`、`del`）；`test_e8_the_new_files_use_lf`；`test_e8_the_entries_are_a_few_lines`。APP-1 的 `tests/test_app_backend.py` 的 E-8 也以 glob 涵蓋 `mtc_app/*.py` 的新檔，照常通過。`mtc_demo` 的寫檔沒有改變（APP-1 的 `test_e8_dm2_*` 通過）。
- **E-9**（C-8）：子行程 `python -I`，`sys.path` 加入 `src` 與 `app`：匯入 `mtc_app.page` 與 `main.py` 的全部匯入（`mtc_app`、`mtc_app.page`、`mtc_app.texts`、`mtc_app.backend`、`streamlit`；以 AST 由 `main.py` 取得，即「與 `import main` 的同等匯入」，不執行 `main()`）之後 `sys.modules` 沒有 `anthropic`、`moto_copilot.planner.llm`、`mtc_demo`、`ui0_mock_app`、`ui0_scenarios`、`ui0_texts`、`ui0_guard`、任何 `experiments` 模組；`demo.py` 的匯入之後沒有 `anthropic`、`ui0_*`、`experiments`；反例（再匯入 `mtc_demo.backend`）會被抓到。

## 8. 1.67.0 的實際行為（AC(3)、AC(4)、PG-5 要求記錄）

- **FI-2 的元件**（`st.number_input(min_value=0.0, max_value=100.0, step=0.1, format="%.1f", value=None)`）：以 AppTest 送入的值，12.3 → 12.3、12 → 12.0、0 → 0.0、100 → 100.0、**12.34 → 12.34**（元件不依 `format` 取捨小數，所以由 app 的 FI-2 檢查擋下）、**100.1 → None、−0.1 → None**。後兩者的原因在 1.67.0 的 `streamlit/elements/widgets/number_input.py` `NumberInputSerde.deserialize`：超出 `[min_value, max_value]` 或非有限的值重設為預設值（這裡是 None；原始碼的註解寫明這在瀏覽器中不會發生，因為前端會限制範圍）。所以 100.1、−0.1 不會到達 `PlanForm`；到達的是 None，由 `check_form` 回報 `start_fuel_missing`（FI-2「None 照樣交給 PlanForm」）。瀏覽器中輸入 12.34 時前端的行為**沒有驗證**（APP-4 的瀏覽器檢查；C-4）。
- **FI-3**：以 AppTest 切換行程型態（未選 → 來回 → 單向）時，期限欄的標籤改變、已填的 16:45 保留（欄位有固定的 `key`）。所以沒有使用 U-9 的退路。
- **PG-5**：1.67.0 的 `RerunException`、`StopException` 繼承 `ScriptControlException`，它繼承 `BaseException`（不是 `Exception`），`except Exception` 不會捕捉它們；`test_ac11_pg5_a_rerun_passes_through_the_entry` 以實際的 `st.rerun()` 證明。
- **AppTest 不允許操作 `disabled` 的元件**（`AppTestError: Cannot update a disabled … widget`），與瀏覽器一致；FI-6、FI-7 的測試因此以 session state 直接送入值，證明頁面每次都把它們設回情境的值與開啟。

## 9. E-6：H-2、H-3、H-4、H-1 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節的清單；self-verification，不是 audit）

- **H-2（判定 3.2 第 3、5 項：行程描述的處理與輸入保護的顯示、目標 GPX 欄位不開檔、例外不外流）**
  - 行程描述只交給 `PlanForm`（不修剪、不正規化），頁面不在其他地方顯示或保存它；`FieldValues` 的 `repr` 不含任何值；錯誤摘要與欄位錯誤只有固定文字或 `FormError.message`（固定），測試以可辨識字串證明行程描述的任何部分不出現在錯誤、提示或其他元素中（`test_ac5_form_blocked_u2_…`、`test_ac5_the_file_name_guard_uses_its_message`）。輸入保護的說明照 U-3 逐字（「無法保證擋下所有私人位置」），擋下時照 U-2、`TX_GUARD_FILE`（R-33-DOC-1 的介面部分）。
  - 目標 GPX 的路徑欄位：正式入口在 readiness 就停止，不讀取它、不開檔（`test_ac1_…[True]` 在填了路徑的情形下 `open`、`io.open`、`os.open` 都是 0 次）；示範入口是 `disabled`、值是情境的合成標籤，不開檔。
  - 例外：所有 `except` 都是 `except Exception:`、不綁定例外、只設旗標；畫面只顯示 TX-APP-INTERNAL；可辨識字串不在任何元素（含 protobuf 文字）中；session state 中沒有例外物件；沒有 log、`print`、traceback（`test_ac10_*`、`test_er1_*`、`test_ac11_pg5_*`、`test_e8_*`）。
  - `git ls-files -- 'data/*' '.env' | wc -l` 是 0；本 Ticket 沒有新增任何含座標、軌跡或時間序列的 fixture（E-3）。送往第三方的內容沒有改變：示範入口的 transport 是腳本，正式入口不建立任何 transport。
- **H-3（判定 3.3 第 4 項：隱私說明、U-3、示範標示、缺少元件的陳述）**
  - 隱私說明照 U-7 裁決後的文字（不宣稱檔案只在使用者的電腦上）；U-3 照原文；兩者都在 E-7 逐字核對，用語掃描沒有禁用說法。
  - 示範入口全程標示：頁首「模擬」（violet）與 TX-APP-DEMO-BANNER（合成資料、腳本化的 Planner，不是建議也不是實驗結果）、示範控制的標籤「示範情境（模擬）」、各欄位的示範說明；正式入口沒有任何「模擬」字樣（`test_ac1_main_has_no_demo_…`）。
  - 缺少元件的陳述：正式入口按「規劃」只顯示 TX-APP-NOT-READY 與 BE-3 的七個名稱，不顯示 TX-PLANNER-UNAVAILABLE 的「請稍後再試」（BD-APP-2 第 2 點）。
  - 本 worklog 的狀態陳述都對應實際執行的測試；未執行的項目寫 NOT RUN／NOT VERIFIED（第 14 節）。
- **H-4（判定 3.4 第 5 項：Outcome 的分派、追問回覆的組成與休息方向）**
  - Outcome 只以 `isinstance` 對 `run` 匯出的類別辨認；未知的 Outcome 與第二次 Clarification 是程式錯誤（fail closed：TX-APP-INTERNAL，不顯示任何計畫）；頁面不建構、不改寫 Outcome（AST 與 `test_er1_an_unknown_outcome_is_a_program_error`、`test_ss3_a_second_clarification_is_a_program_error`）。
  - 追問回覆：只放已答的題目，題號是 `int`、值是選項字串或分鐘數 `int`；必答題沒答不呼叫後端；方向題可以不答，結果由後端決定（不答且需要方向時是 BreakBlocked，`test_ac9_break_blocked_after_the_reply`）；休息方向的結果（去程在折返點前、回程在折返點後）由 DM-4 (3)、(4) 的測試核對。`pending` 原樣交回（`is`），沒有讀取、複製或序列化。
  - 頁面不判定任何規則結果、計畫狀態或時間（DD-APP-4）：PlanOutcome 只交給結果區（APP-2 只顯示 TX-APP-IDLE）；頁面讀的只有 `data_mode` 與起點的 `kind`。非計畫的 Outcome（含 PreparationFailed）不顯示任何計畫狀態（`test_ac9_preparation_failed_in_both_tabs`）。
- **H-1（判定 3.1 第 1、4、5 項，「涉及」處理）**
  - 正式入口的設定狀態區塊（TX-APP-NOT-READY）只列 BE-3 的固定名稱，不顯示任何設定值、環境資訊或錯誤訊息。
  - 沒有讀取環境變數、`.env` 或 `st.secrets` 的程式（AST：`environ`、`getenv`、`secrets`、`dotenv` 不出現）；沒有建立付費呼叫的 client（`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient` 不出現；E-9 沒有 `anthropic`、`planner.llm`）；測試中 `anthropic.Anthropic` 的建構 0 次。
  - 沒有新增或修改端點、log、例外處理中的憑證路徑；沒有修改 `.gitignore`。

## 10. Mutation checks（暫時性；self-verification，不是 audit）

每一項以 scratchpad 中的腳本把一處程式改成錯誤的版本，執行對應的測試，然後還原（`git status` 核對 app 檔案沒有殘留）。實際執行的 21 項最後都被抓到（KILLED）：

| # | 突變 | 抓到它的測試 |
| --- | --- | --- |
| M1 | FI-2 接受兩位小數 | `test_ac3_fuel_with_two_decimals_…` |
| M2 | SS-3 每一題都必答 | `test_ac6_optional_questions_may_stay_empty` |
| M3 | SS-7 不取消追問 | `test_ac7_…` |
| M4 | SS-5 永不過期 | `test_ac5_form_blocked_keeps_the_current_result_ss4`（及 `test_ac8_…`） |
| M5 | ER-1 例外後保留 `pending` | `test_ac10_…` |
| M6 | SS-1 略過 readiness | `test_ac1_main_plan_is_not_ready_…` |
| M7 | FI-4 修剪行程描述 | `test_fi4_the_trip_description_is_not_trimmed` |
| M8 | SS-4 FormBlocked 取代結果 | `test_ac5_form_blocked_u2_…` |
| M9 | PG-3 一律「資料快照」 | `test_ac1_main_page_order_pg1` |
| M10 | SS-3 複製 `pending` | `test_ac6_the_clarification_block_…` |
| M11 | PG-5 改成 `except BaseException` | `test_ac11_pg5_a_rerun_passes_through_the_entry` |
| M12 | U-6 以 `replace("N", …)` 替換 | `test_ac2_profile_with_a_short_category_pf2` |
| M13 | 一則 (DA) 文字改一個字 | `test_e7_the_da_texts_are_word_for_word_the_record` |
| M14 | `page.py` 匯入 `pace` | `test_e8_dd_app3_the_imports_of_the_app2_files` |
| M15 | `session.py` 自己讀時鐘 | `test_fi4_the_plan_form_is_composed_as_fi4_says` |
| M16 | `page.py` 匯入 `mtc_demo` | `test_e8_dd_app3_the_imports_of_the_app2_files` |
| M17 | U-9 一律顯示 | `test_ac4_no_u9_before_a_result_or_for_another_origin` |
| M18 | 錯誤訊息附上行程描述 | `test_ac5_form_blocked_u2_…` |
| M19 | SS-8 不在行程描述欄下顯示訊息 | `test_ac9_outcomes_shown_under_the_trip_description` |
| M20 | NotReady 只列一個項目 | `test_ac1_main_plan_is_not_ready_…` |
| M21 | 示範入口的 Snapshot Mode 不每次設回開啟 | `test_fi7_the_demo_snapshot_switch_stays_on_…`（第一次執行時 M21 **存活**，因此新增這個測試；重跑後 KILLED） |

腳本中另列了一項（結果區的例外不捕捉），標為不執行：結果區的 ER-1 已由 `test_er1_an_exception_of_the_result_area_…` 直接以例外注入測試。實際執行的是上表 21 項。

## 11. E-1：full pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 只是不寫 `.pytest_cache`），在 commit `f38aaae` 的檔案上執行，**`1 failed, 10361 passed in 413.78s`**（exit 1）。失敗的是 C-0 的既有測試；其他全部通過。完整輸出：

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
........................................................................ [  9%]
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
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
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
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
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
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 75%]
......................F................................................. [ 76%]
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
........................................................................ [ 84%]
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
........................................................................ [ 95%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 97%]
........................................................................ [ 98%]
........................................................................ [ 99%]
..................................................................       [100%]
================================== FAILURES ===================================
_________ test_app_depends_only_on_streamlit_and_the_standard_library _________

    def test_app_depends_only_on_streamlit_and_the_standard_library():
        for path, tree in parsed_sources():
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                else:
                    continue
                for name in names:
                    top = name.split(".")[0]
                    assert top not in FORBIDDEN_MODULES, f"{path.name} imports {name}"
>                   assert top in LOCAL_MODULES or top == "streamlit" or top in sys.stdlib_module_names, (
                        f"{path.name} imports {name}"
                    )
E                   AssertionError: demo.py imports mtc_app
E                   assert ('mtc_app' in {'ui0_guard', 'ui0_scenarios', 'ui0_texts'} or 'mtc_app' == 'streamlit'
E                     
E                     - streamlit
E                     + mtc_app or 'mtc_app' in frozenset({'__future__', '_abc', '_aix_support', '_ast', '_asyncio', '_bisect', ...}))
E                    +  where frozenset({'__future__', '_abc', '_aix_support', '_ast', '_asyncio', '_bisect', ...}) = sys.stdlib_module_names

tests\test_ui0_skeleton.py:105: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_ui0_skeleton.py::test_app_depends_only_on_streamlit_and_the_standard_library
1 failed, 10361 passed in 413.78s (0:06:53)
exit=1
```

## 12. Concerns

| ID | Concern | 影響 | Owner |
| --- | --- | --- | --- |
| **C-0** | **BLOCKED：E-1 與 DD-APP-1／HT-1 的衝突。** `tests/test_ui0_skeleton.py` 第 20 行 `APP_SOURCES = sorted(APP_DIR.glob("*.py"))` 把 `app/` 頂層的每一個 `.py` 當成 UI-0 Skeleton 的原始碼；`test_app_depends_only_on_streamlit_and_the_standard_library` 要求它們只匯入 `streamlit`、標準函式庫與 `ui0_texts`／`ui0_scenarios`／`ui0_guard`（禁止 `moto_copilot`）。SPEC-APP 的 DD-APP-1 與 HT-1 把兩個入口定在 `app/main.py`、`app/demo.py`，它們依 DD-APP-1 必須建立後端並呼叫 `mtc_app.page.render`（匯入 `mtc_app`；`demo.py` 另外匯入 `mtc_demo`），而第 6.0 節 E-1 要求 `tests/test_ui0_skeleton.py`「保持通過、不修改」。三者不能同時成立。可能的處置（本 Executor 不決定）：(a) 允許在 `tests/test_ui0_skeleton.py` 把掃描範圍限定為 `ui0_*.py`（修改既有測試，需要 DA 的裁決；SPEC-UI0 的測試意圖是 Skeleton 的隔離，不是 `app/` 的全部）；(b) 改變入口的位置（修改 DD-APP-1、HT-1，且 Streamlit 把腳本所在目錄放進 `sys.path` 的前提會改變）；(c) 其他。**不採用**以 `importlib.import_module` 等字串匯入規避這項靜態檢查：那是弱化既有驗證以換取通過（Implementation Profile §5）。其餘 UI-0 測試對新入口都通過 | full pytest 不是全數通過；本 Ticket 的其他部分不受影響。DA 裁決後的修改預計只在一處（(a) 是既有測試的一行；(b) 是兩個入口的位置與 E-9／E-8 測試中的路徑） | **Design Authority**（required authority；Orchestrator route） |
| C-1 | **APP-3 需要的介面文字沒有位置。** RS-\* 中有些固定字不在第 4.10 節的清單（例如「典型抵達」「保守抵達」「時間餘裕」「里程」「全部候選」「出處」「規則 {n}」、RS-12 的列名、CL-APP-4 的表格說明與欄名），本 Ticket 的 `texts.py` 只收第 4.10 節的文字（加上 APP-2 需要的欄位名稱）；APP-3 的範圍只有 `results.py` 與 `page.py` 的一處，不含 `texts.py`。APP-3 要把這些字放在 `results.py`，或允許它在 `texts.py` 增加內容，需要決定 | 不影響 APP-2；APP-3 開始前需要知道 | **Design Authority**（APP-3 的範圍） |
| C-2 | **E-4 的 guard 在 Windows 上加了 loopback 的 `socketpair`**（D-12）。`connect` 與 `create_connection` 的拒絕不變；只有 AppTest 的 event loop 在同一行程內的 127.0.0.1 socket pair 被允許，它是標準函式庫自己的模擬。沒有這一項，Windows 上任何 AppTest 都無法在 guard 下執行 | 審查請確認這個做法符合 E-4 的意圖；APP-3、APP-4 的 AppTest 可以沿用 | Primary Reviewer（知悉）；有疑義時 Design Authority |
| C-3 | **APP-1 C-7（示範的日期）。** 載入情境時日期設為 `preset` 的 2026-11-22（合成暮光終與營業時間的那一天）；載入之前日期是 `backend.now()` 的今天，騎士也可以改日期，那時後端照合成輸入判定，結果可能令人意外（例如規則 1 依那一天的暮光終）。TX-APP-DEMO-SCRIPT 只說明修改**行程描述**的影響；第 4.10 節沒有說明日期影響的文字，(DA) 文字由 DA 決定，本 Ticket 沒有新增文字 | 示範的說明；不影響正確性（結果仍由後端產生並標示為模擬） | **Design Authority**（是否需要一則說明日期的 (DA) 文字） |
| C-4 | **瀏覽器中 FI-2 的行為沒有驗證**：AppTest 送入 12.34 時元件保留 12.34（由 app 擋下），但瀏覽器的前端以 `format="%.1f"`、`step=0.1` 處理輸入時，送到後端的值是什麼沒有觀測 | 只影響「哪一層擋下」的記錄；任何到達後端的兩位小數都由 FI-2 擋下 | APP-4 Executor（瀏覽器檢查；沒有瀏覽器時 BLOCKED） |
| C-5 | **只在當次顯示的訊息**（D-3）：欄位錯誤、追問不完整、追問已取消、內部錯誤在下一次互動時消失。SS-2「不存其他物件」與 SS-4 使這是唯一不違反契約的做法；若希望它們持續到下一次「規劃」，需要在 SS-2 增加 key | UX；不影響判定或隱私 | Design Authority（知悉） |
| C-6 | **PG-5 的部分畫面**：`render` 中途拋出例外時，例外之前已畫出的元素仍在畫面上，下方是 TX-APP-INTERNAL；那些元素不含例外的任何內容 | 無（不外流）；只是畫面可能不完整 | Design Authority（知悉） |
| C-7 | **TI-PLN-UX-1**：本 Ticket 沒有顯示路線錯誤；Q-ACC-APP-1 的回覆前 RS-8 照 U-16 的現行文字（APP-3） | 無 | acceptor（Q-ACC-APP-1）；之後 DA |

## 13. 交付、E-5 與 binding

- **Commits**（topic branch `oc1-run5-app`，只在本機，沒有 push）：實作 `f38aaae`（`[Modify] – Add the APP-2 page, inputs, flow and session state with both entry points`，8 個檔）；本 worklog 在其後的一個 commit。派工之後 Orchestrator 加了 record-only 的 `bd4e7c3`、`64612ff`（run record；本 Executor 沒有 stage 它）。Commit message 沒有任何 Claude 標記。Stage 前核對：staged 清單只有上述 8 個檔，沒有 `.env`、GPX、`data/`、`docs/review/ui-delta-review-20261120.zip` 或 run record；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。
- **E-5**：`git diff --stat 5f57466..f38aaae`：

```text
 app/demo.py                                        |   29 +
 app/main.py                                        |   26 +
 app/mtc_app/form.py                                |  295 ++++
 app/mtc_app/page.py                                |  233 ++++
 app/mtc_app/session.py                             |  238 ++++
 app/mtc_app/texts.py                               |  217 +++
 .../records/run/run-20261121-oc1-run5.md           |    6 +-
 tests/app_support.py                               |  119 ++
 tests/test_app_page.py                             | 1449 ++++++++++++++++++++
 9 files changed, 2610 insertions(+), 2 deletions(-)
```

  run record 的 6 行是 Orchestrator 的 `bd4e7c3`、`64612ff`（record-only），不是本 Ticket 的變更。`git diff --name-only 5f57466..f38aaae -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 是空的（0 行）；`-- app/mtc_app/__init__.py app/mtc_app/backend.py app/mtc_demo DESIGN.md README.md docs prototype pyproject.toml .streamlit .gitignore tests/conftest.py tests/routing_synthetic.py` 只有 run record 一行；`tests/app_support.py` 的 diff 沒有任何刪除的行（只增加）。FM-6 的檔都在 `src/`、`experiments/` 之下，沒有變更。
- **Binding**：結案前再次自我觀測 agentId `aee696293a276707e` 的 jsonl：集合 `{(claude-opus-5-5, high)}`，200 則，只有一個元素，等於有效 mapping。正式核對由派工者進行。
- **沒有任何真實 API 呼叫**（見本文開頭）；沒有 push、PR、merge。
- **Audit status**：Formal 的每票 independent audit（R1）尚未進行；C-0 需要 DA 的裁決。本 worklog 不宣告 closure。

## 14. NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源、規則 3 的產品實作、正式入口的設定（W-APP-CONF） | NOT RUN（未 ready／BLOCKED，SPEC-APP 第 5 節） | DA；acceptor（RB-3、RB-7） |
| 真實 GPX、真實 Profile、住家附近的位置在介面上的表現（NV-APP-REAL） | NOT VERIFIED | acceptor（RB-7 的逐路徑授權） |
| Streamlit 伺服器的實際啟動（HT-1、HT-2）與瀏覽器檢查（375 像素、鍵盤操作、FI-2 在瀏覽器中的輸入） | NOT RUN（APP-4 的範圍；本 Ticket 只用 AppTest） | 不需要額外 authority；Orchestrator 依 SPEC-APP 派工 APP-4 |
| 結果區（RS-1～RS-19）的呈現 | NOT RUN（APP-3 的範圍；APP-2 只顯示 TX-APP-IDLE） | 不需要額外 authority；APP-3 |
| 「app 沒有其他寫檔」的完整陳述 | 本 Ticket 不作這個陳述（R-39-APP4-1）；只陳述正式入口按「規劃」時 `open`、`io.open`、`os.open` 都是 0 次 | APP-4 Executor（R-39-APP4-1） |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor |

「行程描述的任何部分不出現在錯誤中」「例外的字串不出現在畫面上」的結論，只限於第 6 節列出的測試輸入與情境。

## 15. Targeted correction：DA 對 C-0～C-6 的裁決（R-40-1～R-40-4）

本節是 Orchestrator 續派（run record 事件 14～15 之後）的 targeted correction，只追加；與上文不同的地方以本節為準。

| 項目 | 內容 |
| --- | --- |
| 依據 | `docs/governance/records/decisions/decision-20261121-issue40-qda.md`（DA commit `29556ff`）第 2、3.1 節；`derivation-spec-app.md` §13 **CL-APP-6～CL-APP-10**（同一 commit）。讀了全文 |
| BASE | 續派時的 HEAD `993060c`（`7eb5137` 之後只有 record-only 的 `1e1ef3c`、`29556ff`、`993060c`） |
| Subject | 修正 commit `d3a2ad1`；本節在其後的 worklog commit |
| 範圍 | `app/mtc_app/texts.py`、`form.py`、`page.py`（APP-2 的範圍）；`tests/test_app_page.py`；`tests/test_ui0_skeleton.py` 的**一行**（R-40-1）；本 worklog。沒有修改 APP-1 的模組、`src/`、FM-6、`tests/app_support.py` 或其他既有測試。R-40-APP3-\*、R-40-APP4-1 屬之後的 Tickets，沒有實作 |

**本次修正同樣沒有任何真實 API、LLM 或網路呼叫**，沒有啟動 Streamlit 伺服器，沒有建立 `SpendAuthorization`；資料全部是合成的。

### 15.1 R-40-n 的對應

| ID | 要求 | 程式 | 測試 | 結果 |
| --- | --- | --- | --- | --- |
| **R-40-1**（CL-APP-6 第 2 點） | `tests/test_ui0_skeleton.py` 第 20 行改為 `APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`，其他不修改；修改後該檔全數通過 | `tests/test_ui0_skeleton.py` 第 20 行（`git diff` 只有這一行：`-APP_SOURCES = sorted(APP_DIR.glob("*.py"))`／`+APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`） | `tests/test_ui0_skeleton.py` 全部（含原本失敗的 `test_app_depends_only_on_streamlit_and_the_standard_library`）通過；`test_r40_2_the_ui0_scan_is_exactly_the_four_skeleton_files` 核對檔中 `APP_SOURCES` 那一行逐字相同 | PASS |
| **R-40-2**（CL-APP-6 第 3、4 點） | (1) UI-0 的 `APP_SOURCES` 恰好是四個 Skeleton 檔；(2) UI-0 掃描原本施加、對 SPEC-APP 的檔案仍適用的三項，施加於 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` | 只有測試 | (1) `test_r40_2_the_ui0_scan_is_exactly_the_four_skeleton_files`（匯入 `test_ui0_skeleton`：`APP_SOURCES` 與 `parsed_sources()` 都是 `ui0_guard.py`、`ui0_mock_app.py`、`ui0_scenarios.py`、`ui0_texts.py`）；範圍：`test_r40_2_the_spec_app_files_cover_every_non_skeleton_app_file`（被檢查的檔＝`app/` 下所有不是 `ui0_` 開頭的 `.py`，目前 13 個）；(2a) 不呼叫 `open`、`print`、`exec`、`eval`：`test_r40_2_no_open_print_exec_or_eval_call`（另有 APP-1 的 `test_e8_dd_app5_and_dd_app3_no_forbidden_name_and_no_mention_of_the_paid_or_http_clients` 與本檔的 `test_e8_dd_app5_no_forbidden_name` 以名稱層級禁止）；(2b) 不使用 `st.success`（連同 UI-0 同一項中的 `balloons`、`chat_input`）：`test_r40_2_no_st_success`；(2c) 沒有 E-7 的禁用說法：`test_r40_2_no_forbidden_wording`（UI-0 的詞表 P90、百分位、分位數、這台電腦、只留在、本機、Google Maps 與「警特報只以『不是氣象署的警特報』出現」，再加上本檔 E-7 的詞表），以及本檔的 `test_e7_no_forbidden_wording_in_the_page_texts`；檢查本身會抓到違規：`test_r40_2_the_checks_catch_what_they_must` | PASS |
| **R-40-3**（CL-APP-9） | 示範入口的日期欄位 `disabled=True`、值是目前情境 `preset` 的日期（沒有載入時是第一個情境），下方 `st.caption` TX-APP-DEMO-DATE；`texts.py` 增加它；正式入口照 FI-1 | `texts.py` 新增 `TX_APP_DEMO_DATE`（「示範模式的合成資料只對應這一天，日期固定。」，(DA)）；`page.py`：`DemoPanel.current(case_id)`（session 的 `demo_case`；None → 第一個；不在清單 → 固定訊息的 `ValueError`，由入口的 PG-5 顯示 TX-APP-INTERNAL），`render` 把它的 `preset.plan_date` 交給 `form.init_defaults`；`form.py`：示範入口每次執行都把日期設回該值，日期欄 `disabled=demo is not None`，示範入口在日期欄正下方顯示 TX-APP-DEMO-DATE | `test_r40_3_the_demo_date_is_fixed_to_the_first_case_before_a_case_is_loaded`（未載入時是第一個情境的日期、`disabled`、說明在日期欄正下方且逐字相同、AppTest 不允許修改、以 session state 送入其他日期也被設回）；`test_r40_3_the_demo_date_is_the_loaded_cases_date_and_reaches_the_plan_form`（載入後是該情境的日期，`PlanForm.plan_date` 等於它）；`test_r40_3_the_date_follows_the_current_choice_with_synthetic_dates`（合成的兩個選項日期不同時跟著 session 的情境；不存在的情境 fail closed）；`test_r40_3_the_product_date_is_editable_today_and_has_no_demo_caption`（正式入口可編輯、預設是 `ProductBackend.now()` 的日期、沒有示範說明）；`test_r40_3_a_stub_without_demo_controls_starts_at_backend_now`（TX-APP-DEMO-DATE 的逐字核對在第一個測試中：與 CL-APP-9 引號內的文字相同） | PASS |
| **R-40-4** | worklog：C-0～C-6 的處置引用 DA record；D-12 引用 CL-APP-8；full pytest 的輸出更新 | 本節 | 15.3、15.4 | 完成 |

連帶的測試修改：`test_ac5_date_missing_is_a_field_error` 原本在示範入口清空日期；示範入口的日期現在依 CL-APP-9 不能修改，所以改在沒有示範控制的 StubBackend（日期可編輯，FI-1）上進行，並增加「`start_plan` 0 次」的斷言。TX-APP-DEMO-DATE **沒有**加入 `test_e7_the_da_texts_are_word_for_word_the_record` 的清單；它的逐字核對是 `test_r40_3_the_demo_date_is_fixed_to_the_first_case_before_a_case_is_loaded` 中與 CL-APP-9 引號內文字的比對（M28 證明改一個字就會失敗）。

### 15.2 Mutation checks（暫時性；self-verification，不是 audit）

以 scratchpad 的腳本逐項改壞、執行 `-k r40_2`／`r40_3` 等對應測試、還原（`git status` 核對沒有殘留）：

| # | 突變 | 結果 | 抓到它的測試 |
| --- | --- | --- | --- |
| M23 | 示範入口的日期欄不 `disabled` | KILLED | `test_r40_3_the_demo_date_is_fixed_to_the_first_case_before_a_case_is_loaded` |
| M24 | 示範入口不每次把日期設回情境的日期 | KILLED | 同上 |
| M25 | 沒有 TX-APP-DEMO-DATE 的說明 | KILLED | 同上 |
| M26 | 日期取錯情境（一律最後一個） | 第一次 **SURVIVED**（示範的 17 個情境日期都是 2026-11-22，對真實情境是等價突變），因此新增 `test_r40_3_the_date_follows_the_current_choice_with_synthetic_dates`；重跑 KILLED | 新增的測試 |
| M27 | 正式入口的日期也 `disabled` | KILLED | `test_r40_3_the_product_date_is_editable_today_and_has_no_demo_caption` |
| M28 | TX-APP-DEMO-DATE 改一個字 | KILLED | `test_r40_3_the_demo_date_is_fixed_to_the_first_case_before_a_case_is_loaded` |
| M29 | UI-0 的掃描改回 `*.py` | KILLED | `test_r40_2_the_ui0_scan_is_exactly_the_four_skeleton_files` |
| M30 | UI-0 的掃描默默變空（`ui0-*.py`） | KILLED | 同上 |
| M31 | `mtc_demo/backend.py` 中出現 `st.success` | KILLED | `test_r40_2_no_st_success` |
| M32 | `app/demo.py` 呼叫 `print` | KILLED | `test_r40_2_no_open_print_exec_or_eval_call` |
| M33 | `mtc_demo/cases.py` 的一個情境標籤含「P90」 | KILLED | `test_r40_2_no_forbidden_wording` |

### 15.3 Concerns 的最後處置（以本表為準，取代第 12 節的 owner 欄）

| 項目 | DA 的處置（`decision-20261121-issue40-qda.md`） | 最後狀態 | Owner |
| --- | --- | --- | --- |
| **C-0**（BLOCKED：E-1 與 DD-APP-1／HT-1） | 第 2.1 節、**CL-APP-6**：採 (a)；CL-UI0-1 的範圍是 `app/ui0_*.py`；只改一行；不重開 SPEC-UI0 | **DA 已裁決，已實作（R-40-1、R-40-2），結案**。full pytest 0 failed（15.4）；R1 審查包含這一行的 diff（CL-APP-6 第 5 點） | Primary Reviewer（R1 核對一行 diff） |
| **C-1**（APP-3 的標籤沒有位置） | 第 2.2 節、**CL-APP-7**：APP-3 可以在 `texts.py` 只增加常數；標籤依該節的表 | **DA 已裁決，結案**（對 APP-2）；交 APP-3（R-40-APP3-1、R-40-APP3-2） | APP-3 Executor |
| **C-2**（Windows 的 loopback `socketpair`，D-12） | 第 2.3 節、**CL-APP-8**：在 E-4 的範圍內；條件 (1)～(3) 已由 `test_e4_the_socketpair_of_the_event_loop_connects_only_to_itself`、`test_e4_the_network_guard_is_in_effect`、`test_e4_an_apptest_run_is_under_the_guard` 滿足 | **DA 已裁決，結案**；APP-3、APP-4 沿用同一個 fixture（R-40-APP3-3、R-40-APP4-1） | APP-3、APP-4 Executor（沿用） |
| **C-3**（APP-1 C-7：示範的日期） | 第 2.4 節、**CL-APP-9**：示範入口的日期固定為情境的日期 | **DA 已裁決，已實作（R-40-3），結案** | — |
| **C-4**（瀏覽器中 FI-2 的行為） | 第 2.5 節：交 APP-4 的瀏覽器檢查記錄（R-40-APP4-1） | **Tracked** | APP-4 Executor |
| **C-5**（只在當次顯示的訊息） | 第 2.5 節：知悉，在契約內；SS-2 不增加 key | **結案** | — |
| **C-6**（PG-5 的部分畫面） | 第 2.5 節：知悉，在契約內 | **結案** | — |
| **C-7**（TI-PLN-UX-1） | 第 2.5 節：Q-ACC-APP-1 未回覆，RS-8 照 U-16 的現行文字 | **Tracked**（不屬本 Ticket） | acceptor（Q-ACC-APP-1）；之後 DA |
| D-1（`DemoPanel`） | 第 2.5 節、**CL-APP-10**：在契約內 | 結案；`page.py` 的模組說明引用 CL-APP-10 | — |
| D-15（`page_title`） | 第 2.5 節：在契約內 | 結案 | — |

### 15.4 E-1：full pytest（修正後）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，在 commit `d3a2ad1` 的檔案上執行：**`10373 passed in 429.51s`**（exit 0，**0 failed**；比第一次回報多 12 項：原本失敗的 UI-0 測試通過，加上 `tests/test_app_page.py` 新增的 11 項，該檔共 112 項）。沒有 xfail／skip。完整輸出：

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
........................................................................ [  9%]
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
........................................................................ [ 18%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 20%]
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
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 40%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 43%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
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
........................................................................ [ 74%]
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
........................................................................ [ 93%]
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
.....                                                                    [100%]
10373 passed in 429.51s (0:07:09)
exit=0
```

E-3～E-9 在修正後重新確認：上述 full pytest 包含 `tests/test_app_page.py` 的 E-4、E-7、E-8、E-9 全部測試（E-9 的子行程照常沒有 `anthropic`、`planner.llm`、`mtc_demo`、`ui0_*`、`experiments`）；`tests/test_app_backend.py` 的 E-8 對修改後的 `mtc_app` 檔案照常通過。

### 15.5 交付、E-5 與 binding

- **Commits**（topic branch `oc1-run5-app`，只在本機，沒有 push；commit message 沒有任何 Claude 標記）：修正 `d3a2ad1`（`[Modify] – Apply the DA ruling on the APP-2 blocker (R-40-1 to R-40-3)`，5 個檔）；本節在其後的 worklog commit。Stage 前核對：staged 清單只有 `app/mtc_app/form.py`、`page.py`、`texts.py`、`tests/test_app_page.py`、`tests/test_ui0_skeleton.py`，沒有 `.env`、GPX、`data/`、zip 或 run record；`git ls-files -- 'data/*' '.env' | wc -l` 是 0。
- **E-5**：`git diff --stat 993060c..d3a2ad1`：

```text
 app/mtc_app/form.py        |  18 ++++---
 app/mtc_app/page.py        |  19 +++++--
 app/mtc_app/texts.py       |   2 +
 tests/test_app_page.py     | 123 +++++++++++++++++++++++++++++++++++++++++++--
 tests/test_ui0_skeleton.py |   2 +-
 5 files changed, 151 insertions(+), 13 deletions(-)
```

  `tests/test_ui0_skeleton.py` 的 diff 只有一行刪除與一行增加（第 20 行）；`git diff --name-only 993060c..d3a2ad1 -- src experiments app/ui0_*.py app/mtc_app/__init__.py app/mtc_app/backend.py app/mtc_demo tests/app_support.py tests/conftest.py docs DESIGN.md README.md prototype pyproject.toml .streamlit .gitignore` 是空的；`tests/` 下除了 `test_app_page.py` 只有 `test_ui0_skeleton.py`。FM-6 不觸及。
- **Binding**：結案前再次自我觀測 agentId `aee696293a276707e`：集合 `{(claude-opus-5-5, high)}`，240 則，只有一個元素。正式核對由派工者進行。
- **Audit status**：#40 的 R1 尚未進行（包含 R-40-1 的一行 diff，CL-APP-6 第 5 點）。本 worklog 不宣告 closure。

## 16. 結案（R-40-5）

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 19 之後），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改；不需要 R2（DA record 第 7.5 節）。

### 16.1 Audit chain

| 步驟 | 內容 |
| --- | --- |
| 實作與 BLOCKED | 實作 `f38aaae`、worklog `7eb5137`（run record 事件 14）。pytest `1 failed, 10361 passed`：既有的 `tests/test_ui0_skeleton.py::test_app_depends_only_on_streamlit_and_the_standard_library` 掃描全部 `app/*.py`，與 DD-APP-1／HT-1 的入口位置及 E-1 的「既有測試不修改」不能同時成立。本 Executor 回報 **`BLOCKED`**（C-0，required authority = Design Authority），沒有移動入口、修改測試或以字串匯入規避 |
| DA 裁決（C-0～C-6） | `docs/governance/records/decisions/decision-20261121-issue40-qda.md` 第 1～6 節與 `derivation-spec-app.md` §13 的 **CL-APP-6～CL-APP-10**（commit `29556ff`，事件 15）。C-0 採 (a)：CL-UI0-1 的範圍是 `app/ui0_*.py`，UI-0 測試的掃描改一行，E-1 只對這一行例外，不重開 SPEC-UI0；要求 R-40-1～R-40-4（APP-2）、R-40-APP3-1～3、R-40-APP4-1。不是 E-DA/D2，沒有 escalation，不需要 acceptor |
| Targeted correction | `d3a2ad1`（`app/mtc_app/{form,page,texts}.py`、`tests/test_app_page.py`、`tests/test_ui0_skeleton.py` 第 20 行一行），worklog `6a82c0b`（第 15 節；事件 16）。pytest `10373 passed`，0 failed |
| R1 | `primary_reviewer`，Claude path（R-PR，事件 7 的 Codex usage limit 證據）：`gov-primary-reviewer`（`claude-opus-5-5`／`high`，fresh，agentId `a84541463c9997d0e`；派工者觀測 112 則，集合只有一個元素，符合；事件 17、18）。Record `docs/governance/records/audit/issue-40-c1-r1.md`（SHA-256 `52153c843ad8de2a922aed5822b2babbd395d05fa218a47bc0dc53a71d7a1cd2`）。Subject `6a82c0b`，BASE `5f57466`，專用 worktree `cl40r1`。**`Verdict: PASS`**：沒有 blocking finding；AC(1)～AC(12)、CL-APP-1～10、follow-ups 與 H-1～H-4 的 §5 最低核對都符合；全套 pytest `10373 passed in 438.72s`（R1 的 K1）；reviewer 自己的 30 項 AppTest probe 全部通過；UI-0 測試的 diff 恰為 CL-APP-6 授權的一行（K5）。Non-blocking：F-1（Low）；routing signal RS-40-01；OBS-1～OBS-3。**無 model diversity**（Executor 與 Primary 同為 `claude-opus-5-5`），不主張 diversity |
| DA 追加裁決 | `decision-20261121-issue40-qda.md` **第 7 節**（SHA-256 `214ec1ce397f0945767ee32c3f9f6d53848c8ab6f5ad548d3e3459b4c7578b50`）與 `derivation-spec-app.md` §13 的 **CL-APP-11～CL-APP-13**（SHA-256 `e43aa476b399e808d8e8577e3d20597f3422bde5d631e1c120bd3bef2f315efd`；commit `62038ab`，事件 19）。**APP-1、APP-2 都不需要程式或測試的修改，不需要 R2**；唯一的要求是本節（R-40-5，record-only，orch-default §7 P7，不改變受審 subject 的 identity）。不是 E-DA/D2，沒有 escalation |
| Executor binding | agentId `aee696293a276707e`：派工者在事件 14、16 觀測 (`claude-opus-5-5`, `high`)，集合只有 1 個元素，符合。本節撰寫前再次自我觀測：集合仍只有 `(claude-opus-5-5, high)`，252 則 |

### 16.2 R-40-5：R1 的 routing signal、finding 與 observations 的處置（DA record 第 7 節）

| 項目 | R1 的判定 | DA 的處置 | 最後狀態 |
| --- | --- | --- | --- |
| **RS-40-01**：SS-2、PG-4 的鍵名（`outcome` 等）與程式的常數值（`mtc-outcome` 等） | Routing signal | 第 7.2 節、**CL-APP-11**：反引號中是各鍵的概念名稱，字串值屬 HOW；接受 `mtc-` 前綴與 `demo_case`，不改名；之後的程式與測試只經 `mtc_app.session` 的常數讀寫 | **DA 已裁決，結案**。本 Ticket 的程式與測試本來就只經 `session.py` 的常數（`OUTCOME`、`PENDING`、`PENDING_CTX`、`SUBMITTED`、`RESULT_META`、`DEMO_CASE`）存取；APP-3、APP-4 承接 R-40-APP3-4、R-40-APP4-2 |
| **F-1**（Low，non-blocking）：`tests/test_app_page.py:64` 的哨兵 `24.1234, 120.5678` 不符合 DM-1 的 0°N、0°E 慣例 | Non-blocking；替換與否交 acceptor／Orchestrator | 第 7.3 節、**CL-APP-12**：DM-1 的 0°N、0°E 規則適用於表示位置的資料（幾何、地點、軌跡、快照、GPX、加油站位置）；偵測器測試的座標樣式哨兵只要求虛構、出處可追溯、不取自或接近私有資料。這個字串的出處是 `derivation-spec-pln.md` GD-3 的 DA 範例，可追溯 | **DA：接受、不修改；Q-ACC-APP-2 交 acceptor（push 前）**。APP-1、APP-2 與 Run 4 已結案的測試都不改。這個字串是否接近任何私人位置是 NOT VERIFIED，只影響 push（RB-1、RB-7(3)），以 acceptor 問題 **Q-ACC-APP-2** 處理，不擋本 run；acceptor 回答「需要替換」時，替換是新的 Lightweight work item **TI-APP-SENTINEL-1**（owner DA；Orchestrator 在任何 push 的請求中逐字轉達 Q-ACC-APP-2）。之後的新哨兵用 0°N、0°E 附近的值（R-40-APP3-5、R-40-APP4-3） |
| **OBS-1**：`planner.run` 間接載入 `ingest`、`routing.valhalla` | Non-blocking；SIA／DA 知悉 | 第 7.4 節、**CL-APP-11**：DD-APP-3 的「不匯入」規範 `app/` 程式自己的直接匯入；經由允許的模組間接載入不是違反；執行時的不變條件是 E-9 的清單與 E-4、E-8 | **在契約內，結案**。SIA 核對 SAPP-AC5 時依此讀 |
| **OBS-2**：載入情境按鈕的 callback 在入口的 PG-5 `try` 之外（`client.showErrorDetails` 的預設是 `full`） | Non-blocking；APP-4、DA 知悉 | 第 7.4 節、**CL-APP-13**：`app/` 的 Streamlit callback 不處理使用者輸入（只讀合成資料與元件的 key，不建構 `PlanForm`、`PlanContext` 或前票的輸入型別，不呼叫後端）；之後需要處理使用者輸入的 callback 由該 work item 的 derivation 決定 fail-closed 的做法（記入 TI-APP-ING-1、TI-APP-CONF-1） | **在契約內，結案**（對 APP-2）。v1 唯一的 callback `page._load_case` 只讀合成的 `preset` 與選單的情境代號；APP-4 列出全部 callback 並核對（R-40-APP4-4） |
| **OBS-3**：正式入口沒有結果時顯示「真實 API」（gray） | Non-blocking；DA 知悉 | 第 7.4 節、**CL-APP-13**：PG-3 依 UI_DESIGN §4 描述下一次規劃；標籤不宣稱 API 已設定；TX-APP-NOT-READY 已明確說明沒有設定 | **在契約內，不修改**；**W-APP-CONF** 接上提供者時重新檢視（TI-APP-CONF-1 增列） |

### 16.3 Concerns C-0～C-7 的最後處置（以本表為準，取代第 12 節與 15.3 的 owner 欄）

| ID | 最後處置 | Owner |
| --- | --- | --- |
| C-0（E-1 與 DD-APP-1／HT-1 的衝突） | DA 裁決（CL-APP-6）→ R-40-1、R-40-2 實作（`d3a2ad1`）→ R1 核對 diff 恰為那一行（K5）並以暫時的違規檔證明三項延伸檢查生效。**結案** | —（已結案；SPEC-APP 的 SIA 照常涵蓋） |
| C-1（APP-3 需要的標籤） | CL-APP-7：APP-3 可以在 `texts.py` 只增加常數，標籤依 DA record 第 2.2 節的表。**結案**（對 APP-2） | APP-3 Executor（R-40-APP3-1、R-40-APP3-2） |
| C-2（Windows 的 loopback `socketpair`） | CL-APP-8：在 E-4 的範圍內；R1 獨立核對條件 (1)～(3) 成立。**結案** | APP-3、APP-4 Executor（沿用同一個 fixture，R-40-APP3-3、R-40-APP4-1） |
| C-3（APP-1 C-7：示範的日期） | CL-APP-9 → R-40-3 實作並經 R1 核對。**結案** | — |
| C-4（瀏覽器中 FI-2 的行為） | 交 APP-4 的瀏覽器檢查記錄；任何到達 app 的兩位小數都由 FI-2 擋下（R1 probe `test_p4`）。**Tracked** | APP-4 Executor（R-40-APP4-1） |
| C-5（只在當次顯示的訊息） | DA：在契約內；R1 觀測一致。**結案** | — |
| C-6（PG-5 的部分畫面） | DA：在契約內；R1 觀測一致。**結案** | — |
| C-7（TI-PLN-UX-1） | Q-ACC-APP-1 未回覆；RS-8 照 U-16 的現行文字（APP-3）。**Tracked**（不屬本 Ticket） | acceptor（Q-ACC-APP-1）；之後 DA |

### 16.4 交給之後 Tickets 的要求（DA record 第 3.2、7.5 節；依 TI-CON-PLN-R29 放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-40-APP3-1 | APP-3 | 可以在 `app/mtc_app/texts.py` 只增加常數（CL-APP-7 第 1 點）；不修改、不刪除既有常數 |
| R-40-APP3-2 | APP-3 | RS-4、RS-7、RS-11、RS-12、RS-15～RS-18 的標籤、欄名、表格說明與值依 CL-APP-7 第 2 點的表；測試逐字核對 |
| R-40-APP3-3 | APP-3 | AppTest 在 `tests/app_support.py` 的網路 guard 與 `socketpair` fixture 下執行（CL-APP-8），不另寫 guard |
| R-40-APP3-4 | APP-3 | 程式與測試只經 `mtc_app.session` 的常數讀寫 session state（CL-APP-11） |
| R-40-APP3-5 | APP-3 | 新的座標樣式哨兵用 0°N、0°E 附近的值，並在同一個測試模組斷言 `plan.has_coordinate_pair` 對它成立（CL-APP-12） |
| R-40-APP4-1 | APP-4 | 瀏覽器檢查記錄 FI-2 在前端的實際行為（C-4）；端到端的示範情境以固定的日期執行（CL-APP-9）；AppTest 沿用 CL-APP-8 的 fixture |
| R-40-APP4-2 | APP-4 | 同 R-40-APP3-4 |
| R-40-APP4-3 | APP-4 | 同 R-40-APP3-5 |
| R-40-APP4-4 | APP-4 | 列出 `app/` 的全部 Streamlit callback（`on_click`、`on_change`），以 AST 或程式閱讀核對 CL-APP-13（不處理使用者輸入），worklog 記錄 |

Tracked items（不屬本 Ticket）：**Q-ACC-APP-2**／**TI-APP-SENTINEL-1**（acceptor；之後 DA）；TI-APP-ING-1、TI-APP-CONF-1 增列的 CL-APP-13 與 OBS-3 的重新檢視（DA）。

### 16.5 最後狀態

- **受審 subject**：`6a82c0b`（實作 `f38aaae`、修正 `d3a2ad1`；worklog `7eb5137`、`6a82c0b`）；R1 在這個 subject 上 `Verdict: PASS`，之後沒有程式或測試的變更。本節是其後的 record-only commit。
- **pytest**：`.venv/Scripts/python.exe -m pytest -q` → **`10373 passed`**（15.4 節，Executor 在 `d3a2ad1` 的檔案上執行，0 failed；R1 的 K1 在 `6a82c0b` 獨立重跑，`10373 passed in 438.72s`）。本節沒有重跑（只修改 worklog）。
- **E-5**：13 節與 15.5 節；R1 的 K3～K5 以 BASE `5f57466` 重算，不得修改的路徑與 FM-6 都沒有變更，UI-0 測試只有那一行。
- **本 Ticket 在任何階段都沒有任何真實 API 呼叫**：兩個入口與測試的 Planner 一律是 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程中沒有載入 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`（R1 K10：建構 0 次）；沒有網路請求，沒有啟動 Streamlit 伺服器（只用 AppTest），沒有讀 `.env`、任何憑證或環境變數，沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程，沒有執行 `experiments/` 下的任何腳本。所有 Planner 的回應都是預先寫好的腳本，只證明程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。畫面與測試的資料全部是合成的。沒有 push、PR 或 merge。
- **Audit status**：Formal 的每票 independent audit（R1）已完成，`Verdict: PASS`，沒有 blocking finding；routing signal、finding 與 observations 已由 DA 裁決。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 16.6 NOT VERIFIED／NOT RUN（最後）

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 測試哨兵 `24.1234, 120.5678`（以及 `ride_0001.gpx`、`C:\rider\ride.gpx` 等虛構檔名）是否與騎士的任何私人位置或真實檔名重合（F-1） | NOT VERIFIED（需要私有資料；只影響 push） | acceptor（Q-ACC-APP-2，push 前；RB-1、RB-7） |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源（暮光終、加油站、路況）、規則 3 的產品實作、正式入口的設定（W-APP-CONF） | NOT RUN（G-SRC、W-APP-CONF 未 ready；W-VAL-R3、W-CON-WX BLOCKED） | DA（derivation）；acceptor（RB-3、RB-7） |
| 真實 GPX、真實 Profile、住家附近的位置在介面上的表現（NV-APP-REAL） | NOT VERIFIED | acceptor（RB-7 的逐路徑授權） |
| Streamlit 伺服器的實際啟動（HT-1、HT-2）、瀏覽器檢查（375 像素、鍵盤操作）與 FI-2 在瀏覽器中的前端行為（C-4） | NOT RUN（APP-4 的範圍；本 Ticket 只用 AppTest） | 不需要額外 authority；APP-4 Executor（R-40-APP4-1）；沒有瀏覽器時 BLOCKED，由 Orchestrator route |
| 結果區（RS-1～RS-19）的呈現 | NOT RUN（APP-3 的範圍；APP-2 只顯示 TX-APP-IDLE） | 不需要額外 authority；APP-3 |
| 「app 沒有其他寫檔」的完整陳述 | 本 Ticket 不作這個陳述；只陳述正式入口按「規劃」時 `open`、`io.open`、`os.open` 都是 0 次（R1 的 audit hook 觀測一致） | APP-4 Executor（R-39-APP4-1） |
| app 的全部 callback 是否符合 CL-APP-13 的完整核對 | 本 Ticket 只有一個 callback（`page._load_case`，只讀合成資料）；完整的列出與核對 NOT RUN | APP-4 Executor（R-40-APP4-4） |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor（正式實驗只在使用者指示下執行） |

「行程描述的任何部分不出現在錯誤中」「例外的字串不出現在畫面上」的結論，仍只限第 6、15 節列出的測試輸入與情境。
