# Audit record — Issue #42（SPEC-APP APP-4）端到端整合與實際啟動，R1（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`，subject 上 SHA-256 `409601d674daa52e763f9b60fa8c5704c39fa9b58a9014eb1de101984ad33a77`；§3、§4、§6.0、§6.4、§7、§8、§13 CL-APP-1～17）→ GitHub Issue #42（內文 UTF-8 SHA-256 `541152f9efc0925192e5433b67641b5f6182e9368cd2609d57131d28b68108f5`，由派工 pack 逐字提供，未呼叫 GitHub）；另含 TI-CON-PLN-R29 的 follow-ups：R-39-APP4-1、R-40-APP4-1～4、R-41-APP4-1、R-41-APP4-2 |
| 受審 subject | branch `oc1-run5-app`；BASE `ee6d3a5`；HEAD（detached）`c0717c9e7a452b89df760d36011b32b070deddeb`。實作 commit `20f2e97`（只新增 `tests/test_app_e2e.py`）；worklog commit `c0717c9`；其間 Orchestrator 的 record-only commit `f5c205c`（run record 事件 34） |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**。**不是** Spec Integration Audit |
| 角色 | `primary_reviewer`（`gov-primary-reviewer`，Claude path；R-PR substitution：本次派工 Codex 回傳 usage limit，見 run record 事件 37） |
| 高風險類別 | H-3、H-2、H-4、H-1（`decision-20261117-high-risk-categories.md` §5 的最低核對，見第 4 節） |
| 審查日期 | 2026-11-26 |

## 1. Assurance

### (a) Context independence（Bindings 第 3.7 節 Agent tool 派工的四項 properties）

1. **Independent context**：本 review 是 fresh 的非 fork subagent，不繼承派工者或 Executor 的對話。派工內容是 bounded pack（契約鏈、subject 的識別與路徑、要執行的檢查、禁令、Issue #42 內文）；我沒有以 Executor 的結論作為證據，worklog 只作為待核對的 claims 閱讀。
2. **Verifiable binding**：由派工者依 Bindings 第 3.6 節核對並記錄在 run record（本次派工與 Claude-path substitution 的事件在 subject `c0717c9` 之後由派工者寫入，事件 37 起；本 record 不自述 binding）。
3. **Autonomous access**：我在 dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/cl42r1`（detached `c0717c9`，開始時 `git status` 為 clean）自行讀取原始檔案、`git diff`／`git log`，以 worktree 內的 `.venv` 自行執行全套測試、probes 與兩個入口的實際啟動（第 3 節）。
4. **Self-written record**：本檔由我以 Write 工具寫到主 checkout 的 Bindings 第 7 節 audit 路徑；沒有 stage、沒有 commit。

### (b) Model diversity

無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）。Executor 的 binding 證據：run record 事件 34（派工 `gov-executor`，`claude-opus-5-5`／`high`，agentId `a21f9827110f87be9`）；worklog 第 2 節是 Executor 的自我觀測（270 則、單一元素），派工者的正式核對在 subject 之後的 run record 事件中，不在本 worktree 內，我沒有讀取。本 review 的 model 是 `claude-opus-5-5`（O-5 的 R-PR substitution mapping）。不主張任何 diversity；diversity 不影響 independence 的判定。

## 2. 範圍

讀過（全部在 worktree 中）：Bindings m3 第 0～7 節；治理本文 §2.3、§4.1～§4.7；impl-default v2 §6、§7；`derivation-spec-app.md`（§4.1～§4.11、§6.0～§6.4、§7、§8、§9.2、§13 CL-APP-1～17）；`decision-20261121-issue39-qda.md`、`-issue40-qda.md`、`-issue41-qda.md` 中 R-*-APP4-* 與 C-4、CL-APP-8、CL-APP-9 的段落；`decision-20261117-high-risk-categories.md` §3、§5；`decision-20261120-e1-freeze-preparation.md` §1.2；受審的 `tests/test_app_e2e.py`（全文 1185 行）、`docs/governance/records/worklog/issue-42.md`（全文）；`tests/app_support.py`（全文）、`tests/conftest.py`；`app/main.py`、`app/demo.py`、`app/mtc_app/session.py`、`page.py`（全文）、`form.py`（欄位繪製與錯誤部分）、`app/mtc_demo/cases.py`（開頭）；`src/moto_copilot/plan/display.py` 的 `fmt_minutes`；`.streamlit/config.toml`；`pyproject.toml` 的 pytest 設定；Streamlit 1.67.0 的 `streamlit/web/bootstrap.py` 的 `_fix_sys_path`；run record 第 6 節事件 31～34。

## 3. 我執行的檢查與結果

| # | 指令／檢查 | 結果 |
| --- | --- | --- |
| K-1 | `git status`；`git rev-parse HEAD` | clean；`c0717c9e7a452b89df760d36011b32b070deddeb` |
| K-2 | `git diff --stat ee6d3a5..c0717c9`；`--name-only` | 只有 3 檔：`tests/test_app_e2e.py`（+1185）、`worklog/issue-42.md`（+397）、run record（+2 −1，Orchestrator 的 `f5c205c`，record-only path，orch-default §7 P7） |
| K-3 | `git diff --stat ee6d3a5..c0717c9 -- app src experiments DESIGN.md README.md prototype .streamlit pyproject.toml .gitignore tests/app_support.py tests/conftest.py`；`git diff --quiet ee6d3a5 c0717c9 -- app` | 空；`app/` 在 BASE 與 HEAD 位元組相同（另以 `git rev-parse` 比對 `main.py`、`mtc_app/page.py`、`mtc_demo/fixtures.py` 的 blob 相同）。`git cat-file blob HEAD:app/main.py`、`HEAD:tests/test_app_e2e.py` 的 CRLF 數為 0（Executor 的 CRLF 還原問題只在其工作目錄，沒有進入 commit） |
| K-4 | FM-6：16 個檔與 `ANALYSIS_PLAN.md` 以 `git show HEAD:<path>` 去 CR 後的 SHA-256 | 全部等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值（前 16 位比對）；`git diff --name-only ee6d3a5..HEAD -- src experiments` 為空。**不觸及 FM-6** |
| K-5 | `git ls-files -- 'data/*' '.env' \| wc -l`；`git ls-files` 中 `.env`／`.key`／`.gpx`／`.fit`／`data/` 的計數（只輸出計數） | 0；0 |
| K-6 | `PYTEST_DEBUG_TEMPROOT=<worktree>/.venv/tmp .venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider` | **`10542 passed in 315.78s`**，exit 0；`-rxX` 沒有任何 xfail／xpass |
| K-7 | `grep -rnE "pytest\.mark\.(xfail\|skip\|skipif)\|pytest\.(skip\|xfail\|importorskip)\(" tests/` | 0 |
| K-8 | `pytest -q tests/test_app_e2e.py` | `62 passed`（25 個測試函式） |
| K-9 | 獨立的 screen probe（`.venv/tmp/probe_screens.py`，`python -I -B -X utf8`，自設網路拒絕與計數用的假 `anthropic`）：17 個情境經 `app/demo.py` 載入、規劃、回覆；正式入口空白與填值各一 | 見第 4 節 AC(1)、AC(4)；`anthropic` 建構 0、例外 0 |
| K-10 | 獨立的 audit hook probe（`.venv/tmp/probe_audit.py`、`probe_audit2.py`：hook 在**任何 import 之前**安裝，並記錄寫入事件的呼叫堆疊） | 見第 4 節 R-39-APP4-1 |
| K-11 | 記憶體內突變（`.venv/tmp/probe_mut_test.py`，只用 monkeypatch，不改追蹤檔） | (a) `route_error` 的 Validation 分頁多一個「FEASIBLE 可行」badge → `check_route_error` 失敗（被抓到）；(b) U-7 加上「檔案只留在你的電腦上。」→ `check_demo_frame` 失敗（被抓到）；(c) 以 `copy.copy` 存入 Outcome 的突變無效（`PlanOutcome` 不能如此複製，流程走到別的路徑），已捨棄、不作結論 |
| K-12 | AC(3) 的每一個中間畫面與追問畫面的用語／位置掃描（`.venv/tmp/probe_ac3_scan_test.py`，沿用受審模組的 `guard`、`traced` 與 `check_wording`、`check_no_location`） | 17 個畫面全部通過；另核對 `one-round-several-questions` 未答必答題時是 TX-APP-CLARIFY-INCOMPLETE、`continue_plan` 不增加 |
| K-13 | AC(5)：HT-1 兩個指令各啟動一次（見第 4 節 AC(5)） | 兩者 `/_stcore/health` HTTP 200 `ok`；只聽 `127.0.0.1`；停止後行程與 listener 都不在 |
| K-14 | 憑證：`git diff ee6d3a5..c0717c9` 中 `sk-ant`、`api_key`、`ANTHROPIC_API`、`secret`、`token`、`password`、`Bearer` | 只有測試中的禁用名稱清單與 worklog 對它的說明，沒有任何值 |
| K-15 | worklog 與受審測試中的座標樣式與 GPX 檔名（`plan.has_coordinate_pair`、`has_gpx_name`，逐行） | 只有新哨兵 `0.1234, 0.5678`、虛構的 `C:\some\where.gpx`、`示範路線.gpx`（掃描器的自我測試）、說明文字中的 `.gpx` 字樣，以及 worklog 第 389 行引用的既有哨兵（見 OBS-3） |

全部 probe 只在 worktree 的 `.venv/tmp/`（git-ignored）；結束時 `git status --porcelain` 為空。沒有任何對外連線、API、LLM、GitHub 或 Codex 呼叫；沒有建構 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`；沒有執行 `experiments/` 下任何檔案；沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程。

## 4. 逐項核對

### AC(1) 端到端（SAPP-AC2）— PASS

- `test_ac1_every_demo_case_end_to_end_through_the_real_backend` 以 `app_test("demo.py")` 參數化 17 個情境（`CASE_IDS` 取自 `C.CASES`，`test_ac1_the_cases_are_…` 斷言 17 個且與 `EXPECTED` 相同）：選擇、按「載入情境」、按「規劃」，追問時以 `reply_with` 回覆（`tests/test_app_e2e.py:367-389`）。
- 包裝計數（`traced`，`:309-364`）：monkeypatch `moto_copilot.planner.run` 模組的 `start_plan`／`continue_plan`（`session.py` 以 `run.start_plan`、`run.continue_plan` 屬性呼叫，`session.py` 的 `plan`、`_reply`，所以包裝確實在路徑上）、`LlmPlanner` 的三個步驟與 `__init__`（斷言 transport 是 `DemoTransport`）、`DemoTransport.send`、兩個後端的 `new_context`。斷言：`start_plan` 1、`new_context` 1、`LlmPlanner()` 1、`continue_plan` 依情境 0／1；非 `FormBlocked` 時第一步是 `understand`、`send` 次數＝步驟數 ≤ 4；`FormBlocked` 時步驟與 `send` 都是 0；**存下的 `OUTCOME` `is` 包裝函式最後回傳的物件**（`:646`），所以 Outcome 由後端產生。
- 畫面的期望值由 PlanResult 欄位與 `plan.fmt_*`、`plan.texts`、`mtc_app.texts` 的常數獨立計算（`margin_oracle`、`break_label_oracle`、`check_plan`、`check_candidates` 等）；受審模組沒有匯入 `mtc_app.results`，沒有呼叫 `app/` 的顯示函式求期望值。`margin_oracle` 的正值 `seconds // 60` 等於 `fmt_minutes` 的 floor（`plan/display.py:64-69`），負值 `ceil(−s/60)` 等於 CL-APP-16 的 `fmt_minutes(−s + 59)`。
- 我的 probe（K-9）獨立確認：`target-gpx` 的路線來源標籤是「目標路線 GPX」且頁首之後沒有「資料快照」badge（RS-3、RS-5）；其他 `routing` 結果是「路線引擎」＋「資料快照」；有結果的情境來源證據「來源類型」每一格都以 `:violet-badge[模擬] ` 開頭（RS-11、CL-APP-17）；`conditional-rejected` 的腳本補充說明不在畫面上（CR-C3）；`rule5_log` 的 `untraceable_values`、`reason_code` 都不出現（RS-19）；`route_error`、`evaluation_failed` 與非 `PlanOutcome` 的畫面沒有 RS-2 狀態文字與「最晚的可行出發時間」（RS-1、D13、D14）；來回情境的加油表有「去程／回程」欄；17 個情境都有 TX-APP-DEMO-BANNER，沒有 TX-APP-INTERNAL。突變 (a) 證明 `check_no_plan` 會抓到非 `plan` 結果上的狀態標籤。

### AC(2) 正式入口 — PASS

`test_ac2_main_any_input_is_not_ready_with_no_start_plan_and_no_file`（5 種輸入，含 12.34、座標哨兵、門牌、GPX 路徑、Snapshot Mode）：兩個分頁都是 TX-APP-NOT-READY 與 BE-3 的七項；`start_plan`、`continue_plan`、`new_context`、`LlmPlanner()`、`send` 都是 0；按「規劃」那一次的 `builtins.open`／`io.open`／`os.open` 0 次；沒有 `st.status`、沒有錯誤、沒有「模擬」。`app/main.py` 只匯入 `streamlit`、`mtc_app.page`、`texts`、`backend.ProductBackend`（程式閱讀）。spy 方式抓不到 import 時就已綁定 `open` 的程式庫（例如 `tokenize`），但 R-39-APP4-1 的 audit hook 子行程對同一流程另證明 app／`src` 的 frame 在 `main-plan` 階段沒有開檔，我的 K-10 也看到 `main` 階段沒有任何寫入。

### AC(3) 同一 session 兩個情境 — PASS

`test_ac3_two_cases_in_one_session_stale_cancel_and_replace`（`:799-869`）依序核對：結果 → 改出發油量 → TX-APP-STALE 列出「出發油量」、舊結果仍是同一物件（SS-5）→ 再規劃取代（`start_fuel_pct = 70.0`）→ 門牌寫法的 `FormBlocked` 保留結果並標過期（SS-4）→ 載入 B 清除結果（PG-4）→ 追問 → 改欄位 → TX-APP-CLARIFY-CANCELLED、追問元件消失、`continue_plan` 0（SS-7）→ 再規劃並回覆 → B 取代、A 的說明不再出現 → 第三個情境 `infeasible` 取代。K-12 另對每一個中間畫面作用語與位置掃描，全部通過。

### AC(4) 全頁用語掃描 — PASS（另見 F-1）

`FORBIDDEN_WORDING`（`:426-429`）含 Issue 列舉的 `P90`、「百分位」、「Google Maps」、「已驗證」，另有「只留在」「不寫入磁碟」「只在記憶體」「本機」「官方」「E1 Lite」「AB-1」等；「警特報」只允許在「不是…警特報」（`WARNING_NEGATION`）；`test_ac1_the_screen_checks_catch_what_they_must` 證明掃描器會失敗。掃描範圍是每個元素的 label、value、body、placeholder、help、options、metric 與表格欄名、儲存格。我的 K-9 以更寬的詞表（另加 `P50`、`percentile`、`Google`、「準確」「擋下所有」「一定不含」「主管機關」「實驗結果」、`E2`、`AB-9`、`Traceback`、`Exception`）並納入 protobuf 文字掃描 17 個情境、3 個追問畫面與正式入口：命中的只有三則否定句（U-3「無法保證擋下所有私人位置」、TX-APP-DEMO-BANNER「也不是實驗結果」、`plan.texts` 的「這不是道路主管機關的驗證」），以及正式入口欄位中使用者自己輸入的虛構 GPX 路徑。

### AC(5) 實際啟動（HT-1、HT-2）— PASS（我重做）

在 worktree 以背景行程各啟動一次：`STREAMLIT_BROWSER_GATHER_USAGE_STATS=false PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py --server.headless true --server.address localhost --server.port 8711 --browser.gatherUsageStats false`（示範入口同樣以 `app/demo.py`、port 8712）。

| 項目 | `app/main.py`（8711） | `app/demo.py`（8712） |
| --- | --- | --- |
| 啟動前 | port 沒有 listener | port 沒有 listener |
| log | `Uvicorn server started on localhost:8711`，只有 `URL: http://localhost:8711` | `Uvicorn server started on localhost:8712`，只有 `URL: http://localhost:8712` |
| `curl --noproxy '*' http://localhost:<port>/_stcore/health` | `ok`，HTTP 200（`/` 也是 HTTP 200） | `ok`，HTTP 200 |
| listener PID 的全部連線（`netstat -ano`） | `127.0.0.1:8711 LISTENING` 與一對 `127.0.0.1` 之間的自我連線（asyncio），沒有非 loopback 連線 | 同左（`127.0.0.1:8712`） |
| 停止 | `taskkill //PID <啟動器> //T //F`：啟動器與伺服器子行程都終止 | 同左 |
| 停止後 | 兩個 PID 都不在 `tasklist`；沒有 listener；health 連線失敗（curl exit 7） | 同左 |

Streamlit 1.67.0 原始碼中沒有對 PyPI 的版本查詢（`grep pypi.org` 只在 connections 模組）；沒有開啟瀏覽器。HT-2：`bootstrap._fix_sys_path` 把腳本所在目錄插入 `sys.path[0]`（`streamlit/web/bootstrap.py:68-74`、`:434`），入口沒有改 `sys.path`（`test_ht2_the_entries_do_not_change_sys_path`）。health 端點不執行腳本，所以「伺服器 session 中實際匯入 `mtc_app`、`mtc_demo`」由我只以原始碼與 E-9 的匯入核對，伺服器 session 的實際執行 NOT VERIFIED（第 7 節）；Executor 的瀏覽器 session（worklog §8）是這一點的直接證據。

### AC(6) 瀏覽器檢查（SAPP-AC9）— 由 Executor 的紀錄滿足；我 NOT VERIFIED

我沒有瀏覽器，不重做。判斷 worklog §8 的紀錄：具體（viewport 375×812、四個畫面的 `scrollWidth`/`clientWidth`、逐步的按鍵與觀察、FI-2 四種輸入的前端與伺服器行為），並如實標示限制（`replan-infeasible` 以滑鼠選擇、只量寬度；截圖未存檔；只用內建瀏覽器，其他瀏覽器與手機 NOT VERIFIED）。與頁面結構一致：焦點順序（Profile expander → 行程描述 → 「可用的公路與地標」→ 最早可出發時間 → 期限 → 出發油量 → 行程型態 → 「規劃」，跳過 `disabled` 的日期、GPX 路徑與 Snapshot Mode）與 `form.py:247-281` 的繪製順序相同；清單第 4 個情境是 `one-round-several-questions`，preset 油量 80.0、追問 4 題（K-9 也是 4 個 radio）；`replan-infeasible` 的 preset 是 21.0；`DEMO_DAY` 是 2026-11-22。紀錄沒有把未做的項目寫成 PASS。

### AC(7) E-1～E-9 — PASS

- E-1：K-6；沒有 xfail／skip（K-7）；既有測試沒有修改（K-2）。
- E-2：worklog §6 逐條列出測試名稱與結果，引用 DM-4、SS-\*、RS-\*、CR-\*、D13、D14、S3、S26。
- E-3：K-9、K-15；測試只用示範後端的合成情境。
- E-4：autouse `guard` 使用 `apptest_socketpair`（＝`no_network_no_llm`＋CL-APP-8 的 loopback socketpair，`tests/app_support.py`）；`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`、`test_e4_cl_app8_…`；fixture 結束時斷言 `anthropic.Anthropic` 建構計數為 0；子行程自設同樣的 guard。
- E-5：worklog §13 附 `git diff --stat` 與 name-only 為空；我以 K-2、K-3 重做，結果相同。
- E-6：worklog §9；本 record 第 4 節的 H-\* 核對。
- E-7：本 Ticket 沒有新增介面文字；AC(4)。
- E-8：`test_e8_no_spec_app_file_names_a_paid_client_a_secret_or_a_log`、`test_e8_mtc_demo_writes_only_through_dm2`、`test_e8_this_module_…`；APP-1～APP-3 的 E-8 測試照常通過。
- E-9：`_loaded_after` 以 `python -I` 子行程，產品側匯入 `mtc_app.page`、`backend`、`texts`、`results`（等於 `app/main.py` 的匯入）之後沒有 `anthropic`、`moto_copilot.planner.llm`、`mtc_demo`、`ui0_*`、`experiments`；示範側沒有 `anthropic`、`ui0_*`、`experiments`；`test_e9_the_check_catches_what_it_must` 證明檢查有效。

### Follow-ups

- **R-39-APP4-1（CL-APP-5）— PASS。** 受審的子行程（`AUDIT_SCRIPT`）在 import 之後安裝 hook，觀測 `open`（含 `os.open` 的同一事件）與檔案變更事件；三個測試斷言寫入只在 `mtc-demo-` 目錄或 `tempfile` 探測檔、正式入口階段沒有寫入、沒有私有檔或 GPX 的開啟。我重跑通過（K-6、K-8），並以 K-10 作**獨立**觀測（hook 在任何 import 之前安裝）：由 `app/` frame 發出的寫入只有 `mtc_demo/fixtures.py:snapshot_store` 的 `tempfile.mkdtemp`（DM-2）1、`os.mkdir` 2、`routing/store.py:put` 的寫入模式 `open` 3（都在 DM-2 目錄）；`main` 階段沒有任何寫入；`data/`、`.env`、`*.gpx` 的開啟 0。import 階段另有 Streamlit `testing/v1/app_test.py` 自己的 `mkdtemp`、`subprocess` 開啟 NUL、`tempfile` 探測檔的建立與刪除，以及 Streamlit／numpy 的 `os.putenv`——都是測試工具或程式庫，不是 app 的寫入，而且在受審 hook 的觀測窗之外（OBS-2）。
- **R-40-APP4-1 — PASS。** 固定日期：`check_demo_frame` 對每個情境核對日期欄 `== preset.plan_date == DEMO_DAY`、`disabled`、緊接 TX-APP-DEMO-DATE，且 `PlanForm.plan_date == DEMO_DAY`、`data_mode == "snapshot"`；CL-APP-8 的 fixture 沿用；瀏覽器中 FI-2 的行為記在 worklog §8.3（C-1 見 RS-42-01）。
- **R-40-APP4-2 — PASS。** session state 只經 `S.OUTCOME`、`S.PENDING`、`S.PENDING_CTX`、`S.RESULT_META`、`S.DEMO_CASE` 讀取（`stored`）；AST 測試證明模組沒有任何 session 常數的字面值（OBS-1）。
- **R-40-APP4-3 — PASS。** `COORD_SENTINEL = "0.1234, 0.5678"`，`test_r40_app4_3_…` 斷言 `has_coordinate_pair` 對它與反向寫法都成立。
- **R-40-APP4-4 — PASS（範圍疑義見 RS-42-02）。** `test_r40_app4_4_every_callback_of_app_is_listed` 以 AST 列出 `app/` 全部 `on_click`／`on_change`／`on_submit`／`on_select`：SPEC-APP 檔只有 `page.py` 的 `_load_case`；其餘是 `ui0_mock_app.py` 的 `apply_scenario`、`on_clarify_reply`、`on_plan`、`on_update_profile` 與 `on_select="ignore"`。我讀 `page.py` 的 `_load_case`：只讀 `ss.get(K_DEMO_SELECT)` 與合成的 `preset`，呼叫 `S.clear_result` 與 `F.trip_label`，不建構任何輸入型別、不呼叫後端，符合 CL-APP-13。
- **R-41-APP4-1 — PASS。** `replan-infeasible`、`replan-found` 的候選表 −117 秒顯示「-2 分」、沒有 TX-APP-INTERNAL；`replan-infeasible` 的系統休息（`origin = replan`）顯示 TX-APP-CP-UNKNOWN；每個 `plan`／`infeasible` 畫面以 oracle 核對時間餘裕與休息標籤。
- **R-41-APP4-2（CL-APP-17）— PASS。** `check_badges` 在每個受核對的畫面斷言頁首 badge 先出現、之後的 `st.badge` 只屬 RS-2／RS-3／RS-5、表格欄名沒有 badge、儲存格 badge 只在「來源類型」欄且符合 `^:violet-badge\[模擬\] (…)$`；K-9 的 badge 清單一致。

### 高風險類別（`decision-20261117-high-risk-categories.md` §5 的最低核對）

- **H-1**：diff 沒有憑證值（K-14）；`git ls-files` 沒有 `.env`、`*.key`（K-5）；`app/` 沒有 `SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`anthropic.Anthropic` 的建構或環境變數讀取（`grep` 只有 docstring 的否定說明）；`src/` 中這些名稱只在既有的、已 phase-accepted 的定義與工廠（`planner/llm/transport.py`、`routing/http_transport.py`），本 diff 沒有變更，E-9 證明產品側不載入 `moto_copilot.planner.llm`；AC(2) 與 `test_ac2_h1_…` 證明正式入口在任何輸入下不建立 Planner、transport 或 client；實際啟動沒有設定或讀取任何憑證。本 Ticket 沒有新增付費呼叫點。
- **H-2**：`git ls-files` 不含 release gate 所列路徑（K-5）；diff、測試與 worklog 中的位置字串都是合成（K-15）；畫面掃描沒有座標、GPX 檔名或路徑（K-9、K-12）；audit hook 顯示沒有開啟 `data/`、`.env`、GPX（K-10）；子行程與 worklog 不輸出暫存目錄的實際路徑。本 Ticket 沒有送往第三方的內容。
- **H-3**：worklog 的每個 PASS 都對應實際執行的測試、啟動或瀏覽器步驟；未執行者列為 NOT RUN／NOT VERIFIED（worklog §14）；測試模組說明與 worklog 都寫明腳本化的回覆與合成資料不是語言模型的表現、不是 AB-1／AB-9、E1 Lite 或 E2；示範入口全程「模擬」與 TX-APP-DEMO-BANNER。worklog 對 AC(4) 掃描範圍的陳述過寬，見 F-1（實際用語風險我已以 K-12 排除）。
- **H-4**：整合後的顯示鏈：非 `plan`／`infeasible`、非 `PlanOutcome`、缺少元件時沒有計畫狀態、出發時間卡片與候選表（AC(1)、AC(2)、K-9、突變 (a)）；規則 5 PASS 只在 `plan`；Planner 文字只在 `attached`；時間餘裕與休息標籤依 CL-APP-15／16 由結果決定。

## 5. Findings

| ID | Severity | Blocking | 內容與證據 | 依據 | Disposition／owner |
| --- | --- | --- | --- | --- | --- |
| F-1 | Low | non-blocking | worklog `issue-42.md:65`（AC(4) 列）寫「每一個 AC(1)、AC(2)、AC(3) 的畫面都經 `check_wording`」。實際上 AC(1) 只掃描回覆之後的最終畫面（追問畫面沒有掃描，`demo_run` 回覆後才呼叫 `check_demo_frame`）；AC(3) 只在第 (7) 步呼叫 `check_demo_frame`（`tests/test_app_e2e.py:860`），`check_infeasible`（`:553-566`）不呼叫 `check_wording`，所以過期、`FormBlocked`、追問、取消與 `infeasible` 的中間畫面沒有被掃描。陳述超出測試的實際範圍。我以 K-12 掃描 AC(3) 的 17 個中間畫面與追問畫面，全部通過，所以沒有用語上的實際風險，AC(4) 本身成立 | H-3（判定 3.3 第 3 項：陳述須對應實際執行的 evidence）；E-2 | 不需要修改程式或測試。worklog 的這句話在下一次更新時改成實際範圍（「AC(1) 各情境的最終畫面、AC(2) 各輸入、AC(3) 第 (7) 步」），或由 Orchestrator 在 run record 註記本 finding；owner：Orchestrator |

沒有 Critical、High 或 Medium 的 finding。

## 6. Routing signals（required authority = Design Authority）與 Executor concerns 的判定

- **RS-42-01（Executor C-1：瀏覽器中出發油量欄位的顯示與實際使用的值不同）— 不是對現行契約的缺陷，交 DA。** FI-2 要求的「不合格的值不到達 `PlanForm`」成立（AppTest 與 worklog §8.3 的瀏覽器紀錄一致）；`decision-20261121-issue40-qda.md` §2.5 C-4 已裁定「判定不依賴哪一層擋下」，涵蓋 12.34 由 FI-2 擋下的部分。但 worklog 觀察到 C-4 沒有處理的情形：前端拒絕的超出範圍值（`100.1`、`-0.1`）仍顯示在欄位中，而伺服器以**上一次套用的值**規劃；載入另一個情境後欄位仍顯示 `100.1`，規劃使用 preset 的 21.0；這種情形下 SS-5 的過期提示不出現（SS-5 比較的是伺服器端的值）。**問題**：在 SPEC-APP v1（FI-2、PG-4、SS-5）之下，欄位顯示的文字可以與這次規劃實際使用的出發油量不同、只以「採用的條件」顯示實際值，是否可接受？若不可接受，要求的是 (i) 換用別的元件或格式、(ii) 在欄位下方加說明文字、(iii) 載入情境時強制前端重設欄位，還是 (iv) 把這項記為 W-APP-CONF（正式入口可以規劃之前）必須處理的條件？12.34 顯示為 12.3（`format="%.1f"`）而 FI-2 錯誤出現在顯示 12.3 的欄位旁，是否需要同一處理？目前 v1 的正式入口不能規劃，影響只在示範入口。我沒有瀏覽器，這些前端行為我 NOT VERIFIED。
- **RS-42-02（Executor C-2：CL-APP-13 的範圍）— 契約字面有歧義，交 DA。** CL-APP-13 寫「`app/` 的 Streamlit callback 不處理使用者輸入」，而 `app/ui0_mock_app.py`（SPEC-UI0 的 Skeleton，§6.0 禁止修改，DD-APP-7 不進產品路徑，E-9 證明兩個入口不載入它）的 `on_plan`、`on_clarify_reply` 讀取它自己欄位的使用者輸入。CL-APP-13 的對象欄是 PG-5、ER-1（兩個入口的錯誤處理），來源是 APP-2 R1 OBS-2（`page.py` 的 callback）。**問題**：CL-APP-13 的「`app/`」是否只指 SPEC-APP 的檔（`app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/`）？若也包含 `app/ui0_*.py`，Skeleton 的這兩個 callback 應如何處置（例如寫明 Skeleton 例外，或另開 SPEC-UI0 的 work item）？受審的測試與 R-40-APP4-4 的清單已列出全部 callback，兩種讀法下 APP-4 都不需要修改。
- **Executor C-3（回覆追問後焦點回到文件開頭）— 在契約內，不需要 routing。** SAPP-AC9 的基本要求「可以只用鍵盤完成」不受影響；PG-2 禁止注入 JavaScript，v1 沒有改變它的手段；逐元件的鍵盤要求是 §9.2 K9 的 tracked 項目（改變 P-11 屬 acceptor）。DA 知悉即可。
- **Executor C-4（「全部候選」的 `st.dataframe` 工具列含下載）— 在契約內。** 已是 `derivation-spec-app.md` §9.2 的 C-7（owner acceptor）；RS-16 依 DELTA 使用 `st.dataframe`。

## 7. NOT VERIFIED

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| AC(6) 的 375 像素與鍵盤操作、截圖只含合成資料、C-1 的前端行為、C-3 的焦點行為 | 我沒有瀏覽器；只能判斷 worklog §8 的紀錄是否具體且與頁面結構一致（第 4 節 AC(6)） | 不需要另外的 authority 才能結案（SAPP-AC9 要求的是 Executor 的瀏覽器檢查紀錄）；要重做時由 Orchestrator 安排有瀏覽器的環境 |
| HT-2 在 `streamlit run` 的伺服器 session 中實際執行腳本並匯入 `mtc_app`、`mtc_demo` | health 端點不執行腳本，我沒有建立 websocket session；只以 Streamlit 原始碼與 E-9 核對 | 同上 |
| Executor 的 binding 的正式核對 | 派工者的核對事件在 subject 之後，不在本 worktree 中 | 派工者（Bindings 第 3.6 節） |
| 真實資料、真實 GPX、真實 Profile 在介面上的表現（NV-APP-REAL） | 需要私有資料 | acceptor（RB-7） |
| 真實 Planner 與 LLM API（W-PLN-LIVE）、AB-1 的實際執行 | NOT RUN；沒有支出授權 | acceptor（RB-3、RB-4） |
| `24.1234, 120.5678` 是否接近私人位置（Q-ACC-APP-2） | 需要私有位置資訊才能判斷 | acceptor（push 前） |

## 8. Non-blocking observations

| ID | 內容 | Owner |
| --- | --- | --- |
| OBS-1 | 受審測試以字面片段 `"mtc-clarify-"` 與 `"-reply"` 找追問的 radio 與回覆按鈕（`tests/test_app_e2e.py:386`、`:841`、`:845`、`AUDIT_SCRIPT` 第 1012 行），因為 `session.py` 只提供 `question_key`、沒有回覆按鈕 key 的常數。這些是元件的 key，不是 SS-2 的 session state 鍵，不違反 CL-APP-11／R-40-APP4-2 | 不需要處理；之後修改 `session.py` 的 work item 可加常數（Orchestrator 知悉） |
| OBS-2 | 受審 audit hook 在 import 之後才安裝，所以 worklog §6「沒有其他寫入」的陳述範圍是觀測窗內（AppTest 載入與兩個入口的執行）。K-10 顯示觀測窗之外的寫入只屬 Streamlit 測試工具與程式庫，不是 app；陳述成立 | SIA 知悉（若 SIA 要重述 R-39-APP4-1，寫明觀測窗） |
| OBS-3 | worklog 第 389 行再次寫出既有哨兵 `24.1234, 120.5678`（Q-ACC-APP-2、TI-APP-SENTINEL-1 待 acceptor 在 push 前確認）。若 acceptor 判定它接近私人位置，需要處理的位置清單要包含這份 worklog | acceptor（既有 Q-ACC-APP-2）；Orchestrator 在彙整該問題的出現位置時納入 |
| OBS-4 | AC(1) 的測試沒有逐情境核對路線來源標籤與 RS-5「資料快照」標籤在目標 GPX 時不出現（由 APP-3 的測試涵蓋）；K-9 確認整合後的畫面正確 | 不需要處理；SIA 知悉 |

Verdict: PASS
