# Worklog — Issue #42（APP-4）端到端整合與實際啟動（`tests/test_app_e2e.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | Issue #42，SPEC-APP v1 的 APP-4（OC-1 Run 5，Formal，G-APP） |
| Lane | Formal（run record `docs/governance/records/run/run-20261121-oc1-run5.md`；本 worklog 不修改 run record） |
| 角色 | Executor（`gov-executor`，Bindings m3 第 3.1 節） |
| Branch | `oc1-run5-app`，開始於 HEAD `ee6d3a5` |
| Subject | 測試 commit `20f2e97`；worklog commit 見第 13 節 |
| 高風險類別 | H-3、H-2、H-4、H-1（derivation §6.4；本 worklog 第 9 節） |
| 狀態 | **DONE_WITH_CONCERNS**（第 11 節；沒有 BLOCKED 的項目，沒有修改 `app/`） |

## 1. Contract reference

- **Issue #42 內文**＝SPEC-APP §6.0（共通規則）＋§6.4（APP-4）＋引用行（commit `726c32e`）。派工者提供的檔案 UTF-8 SHA-256 `541152f9efc0925192e5433b67641b5f6182e9368cd2609d57131d28b68108f5`，本 Executor 以 `sha256sum` 重算相同；依派工內容沒有呼叫 GitHub。
- **Spec**：SPEC-APP v1，`docs/governance/records/decisions/derivation-spec-app.md`（HEAD 上 SHA-256 `409601d674daa52e763f9b60fa8c5704c39fa9b58a9014eb1de101984ad33a77`），全文讀過：§4（含 HT-1、HT-2、SS-\*、RS-\*、DM-\*）、§6.0、§6.4、§8（SAPP-AC1～AC9）、§13 的 CL-APP-1～CL-APP-17。
- **Issue 建立後追加的要求（TI-CON-PLN-R29，屬本契約）**：
  - `decision-20261121-issue39-qda.md`（SHA-256 `e3128eba…b32d`）：**R-39-APP4-1**（CL-APP-5）。
  - `decision-20261121-issue40-qda.md`（SHA-256 `214ec1ce…8b50`）：**R-40-APP4-1**（C-4、CL-APP-9、CL-APP-8）、**R-40-APP4-2**（CL-APP-11）、**R-40-APP4-3**（CL-APP-12）、**R-40-APP4-4**（CL-APP-13；含 APP-2 R1 OBS-2）。
  - `decision-20261121-issue41-qda.md`（SHA-256 `ff3b8676…fd5a1`）：**R-41-APP4-1**（CL-APP-15、CL-APP-16、頁首之後的 badge）、**R-41-APP4-2**（CL-APP-17）；知悉 APP-3 R1 OBS-3（`md()` 把換行換成空格）。
  - **TI-APP-TEST-1**：不修改 `tests/test_app_results.py`（沒有修改）。
- 讀過的前票紀錄：`worklog/issue-39.md` §14、`issue-40.md` §8 與 §16、`issue-41.md` §16。
- 治理：`.claude/agents/gov-executor.md`（本 profile）、Bindings m3 第 3.4～3.7、4、5、7 節、`decision-20261117-high-risk-categories.md` §3～§5。

## 2. Executing role and binding reference

- Executor，`gov-executor`，agentId `a21f9827110f87be9`。依 Bindings 第 3.6 節的核對指令，在撰寫本節時自我觀測本 assignment 的 transcript：集合只有 `(claude-opus-5-5, high)` 一個元素（撰寫第 2 節時 209 則；commit 本 worklog 之前再次觀測，仍只有這一個元素，270 則）。派工者在採用本回報前另行核對（Bindings 第 3.6 節）。
- 沒有派工任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`）或其他 subagent。
- 本 worklog 中的檢查都是 self-verification，**不是 independent audit**。

## 3. 範圍與排除

- **新增**：`tests/test_app_e2e.py`（25 個測試函式，參數化後 62 項）；本 worklog。
- **沒有修改**：`app/`（全部）、`src/`、`experiments/`、既有測試（含 `tests/test_app_results.py`、`tests/test_app_page.py`、`tests/conftest.py`）、`tests/app_support.py`（不需要增加內容）、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`、run record 與其他 records；FM-6 不觸及。
- **排除**（§6.4）：真實資料、真實 API、真實檔案的任何操作；`DESIGN.md`、`README.md` 的修改（G-DOC）。
- 突變檢查（第 10 節）暫時修改 `app/` 的檔案，每一項之後以 `git checkout -- <file>` 還原，並以 `git status --porcelain -- app` 確認為空；沒有任何突變進入 commit。

## 4. Work performed

1. 讀契約、Spec、follow-ups、前票 worklog 與 `app/` 全部程式（`main.py`、`demo.py`、`mtc_app/*`、`mtc_demo/*`）與 `tests/app_support.py`、`test_app_page.py`、`test_app_results.py`、`test_app_backend.py` 的相關部分。
2. 寫 `tests/test_app_e2e.py`（AppTest、AST、子行程；全部在 E-4 的 guard 下）。
3. 以 audit hook 的原型在子行程中觀測寫入事件與歸屬（第 6 節 R-39-APP4-1）。
4. 13 項暫時性突變（第 10 節）。
5. HT-1 的兩個指令各實際啟動一次（第 7 節）。
6. 以內建瀏覽器（`mcp__Claude_Browser__*`）對示範入口作 375 像素與鍵盤操作的檢查（第 8 節），之後停止伺服器並確認行程結束。
7. `.venv/Scripts/python.exe -m pytest -q` 全套（第 12 節）。

## 5. Decisions and assumptions（HOW，都在契約內）

- **D-1 包裝計數的位置**：`run.start_plan`、`run.continue_plan` 以 monkeypatch `moto_copilot.planner.run` 模組的屬性（`session.py` 以 `run.start_plan` 呼叫）；`LlmPlanner` 的三個步驟與 `__init__`、`DemoTransport.send`、兩個後端的 `new_context` 以類別屬性包裝；包裝只計數，`send` 不保存任何文字。「Outcome 由後端產生」以 session state 的 `OUTCOME` **`is`** 最後一次被包裝函式回傳的物件證明。
- **D-2 畫面核對的 oracle**：每一種結果的核對以 PlanResult 的欄位獨立計算期望值（時間以 `plan.fmt_time`、里程以 `fmt_km`；時間餘裕依 CL-APP-16 以 `math.ceil` 自行計算；休息安排的檢查點依 CL-APP-15 自行判定），不呼叫 `mtc_app.results` 的函式求期望值。
- **D-3 「沒有其他寫檔」的陳述只依 audit hook**（R-39-APP4-1）：在子行程（`python -I -B`）中安裝 `sys.addaudithook`，讓 hook 不留在 pytest 行程；開始觀測前設 `tempfile.tempdir = None`，使 `tempfile` 的探測檔在觀測期間出現並被分類為已知例外。子行程只輸出分類與計數，不輸出任何路徑（避免暫存目錄的使用者路徑進入紀錄）。
- **D-4 讀檔的分類**：app 或 `src` 的 frame 在呼叫堆疊上、而且不是 import 機制的讀檔中，`.py` 原始碼是 Streamlit／`linecache` 為了組成堆疊資訊讀取的（10 次，全部是 `.py`），另列為 `python-source-by-introspection`；其他讀檔必須在 DM-2 目錄內。
- **D-5 主入口的 AC(2)**：在 AppTest 程序內以 spy 替換 `builtins.open`、`io.open`、`os.open`，只在按「規劃」的那一次執行期間（與 APP-2 相同的做法）；另由 audit hook 的子行程對同一流程作第二個證明。
- **D-6 用語詞表**寫在測試中（`FORBIDDEN_WORDING`），列在第 6 節 AC(4)。
- **D-7 實際啟動**加上 `--server.headless true --server.address localhost --browser.gatherUsageStats false` 與環境變數 `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false`；沒有修改 `.streamlit/`。

## 6. E-2：AC 與 follow-ups 的測試與證據（`tests/test_app_e2e.py`，62 項全部 PASS）

| AC／要求 | 依據 | 測試或證據 | 結果 |
| --- | --- | --- | --- |
| **AC(1)** 端到端（SAPP-AC2） | DM-4 的 17 項；SS-\*、RS-\*、PG-\*、FI-\* | `test_ac1_the_cases_are_every_demo_case_and_cover_the_17_items_of_dm4`；`test_ac1_every_demo_case_end_to_end_through_the_real_backend[<17 個情境>]`：以 `app/demo.py` 載入情境、按「規劃」、追問的情境（`round-trip-break-direction`、`one-round-several-questions`、`break-blocked`）再回覆；斷言 `start_plan` 1 次、`new_context` 1 次、`LlmPlanner()` 1 次、`continue_plan` 依情境 0 或 1 次；`FormBlocked` 以外的情境第一步是 UNDERSTAND，`send` 次數＝步驟次數 ≤ 4（RN-3）；`FormBlocked` 的步驟與 `send` 都是 0（S26）；存下的 Outcome `is` 後端回傳的物件。畫面：`plan` 的狀態標籤、里程、四張卡片、說明與 `attached`／`rejected`（CR-C3）、CONDITIONAL 的待確認事項、`TX_DEFAULT_MARGIN` 只在 `default-margin`、涵蓋比例三種句子、TX-APP-WEATHER-NONE、加油表的去程／回程欄、規則 5 PASS（RS-18）、候選表、休息安排；`infeasible` 的 RS-7；`route_error` 的 RS-8（沒有里程、沒有狀態）；`evaluation_failed` 的 RS-9；`PreparationFailed`、`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`FormBlocked` 的 SS-8 與 FI-5；非 `plan`／`infeasible` 沒有 RS-2 文字、沒有「最晚的可行出發時間」、沒有候選表（D13、D14、S3、CR-C2）；`test_ac1_the_screen_checks_catch_what_they_must` | PASS（18 項） |
| **AC(2)** 正式入口 | BE-2、SS-1 (1)、H-1 | `test_ac2_main_any_input_is_not_ready_with_no_start_plan_and_no_file[nothing/valid/invalid/gpx-path/snapshot-on]`：任何輸入按「規劃」都是 TX-APP-NOT-READY 與七個項目（兩個分頁），`start_plan`、`continue_plan`、`new_context`、`LlmPlanner()`、`send` 都是 0，`open`／`io.open`／`os.open` 0 次，沒有 `st.status`、沒有錯誤，沒有「模擬」；`test_ac2_h1_the_product_entry_never_reaches_a_planner_or_a_paid_client`；另見 R-39-APP4-1 的 `main-plan` 階段 | PASS（6 項） |
| **AC(3)** 同一個 session 兩個情境 | SS-4、SS-5、SS-7、PG-4 | `test_ac3_two_cases_in_one_session_stale_cancel_and_replace`：A 規劃 → 改出發油量 → TX-APP-STALE（「出發油量」）、舊結果仍在 → 再規劃 → 新物件取代、過期提示消失、`start_fuel_pct = 70.0` → 行程描述改成含門牌 → `FormBlocked` 保留結果並標過期（「行程描述」）→ 載入 B 清除結果 → 追問 → 改欄位 → TX-APP-CLARIFY-CANCELLED、追問區塊消失、`continue_plan` 0 次 → 再規劃、回覆 → B 的結果取代、A 的補充說明不再出現 → 載入第三個情境 → `infeasible` 取代 B | PASS |
| **AC(4)** 全頁用語掃描 | E-7、§4.10 末段 | 每一個 AC(1)、AC(2)、AC(3) 的畫面都經 `check_wording`；詞表 `FORBIDDEN_WORDING`＝`P90`、`p90`、「百分位」「分位數」「Google Maps」「Google 地圖」「谷歌」「已驗證」「經過驗證」「驗證過」「已證實」「只留在」「不寫入磁碟」「不會寫入磁碟」「只在記憶體」「這台電腦」「只在你的電腦」「本機」「LLM 的表現」「語言模型的表現」「實驗結果顯示」`E1 Lite`、`AB-1`「官方」「比導航準確」「更準確」；「警特報」只能出現在「不是…警特報」的句子中（`WARNING_NEGATION`）。掃描範圍是畫面上每一個元素的文字、標籤、選項、metric、表格欄名與儲存格（反斜線跳脫去除後）。另外 `check_no_location`：沒有座標樣式、GPX 檔名、`.gpx` 或磁碟路徑（H-2） | PASS（在 AC(1)～(3) 的測試中） |
| **AC(5)** 實際啟動 | HT-1、HT-2 | 第 7 節 | PASS（兩個指令各一次） |
| **AC(6)** 瀏覽器檢查 | DELTA §11.2 F3、F4；SAPP-AC9 | 第 8 節 | PASS（範圍見第 8 節與 NOT VERIFIED） |
| **AC(7)** E-1～E-9 | §6.0 | 第 6.1 節、第 12 節 | PASS |
| **R-39-APP4-1** | CL-APP-5 | `test_r39_app4_1_the_audit_run_went_through_every_case_and_the_product_entry`、`test_r39_app4_1_the_only_writes_are_dm2_and_the_tempfile_probe`、`test_r39_app4_1_no_private_file_and_no_read_outside_dm2_and_main_opens_nothing`；`test_e8_mtc_demo_writes_only_through_dm2`。子行程的觀測結果見下表 | PASS |
| **R-40-APP4-1** | C-4、CL-APP-9、CL-APP-8 | 瀏覽器中 FI-2 的實際行為：第 8.3 節；固定日期：每一個 AC(1) 情境核對日期欄是 `2026-11-22`、`disabled`、緊接 TX-APP-DEMO-DATE，送到 `start_plan` 的 `PlanForm.plan_date` 是同一天（瀏覽器中也核對，第 8.2 節）；本模組的 `guard` 使用 `apptest_socketpair`（CL-APP-8 的同一個 fixture）；`test_e4_cl_app8_the_socketpair_connects_only_to_itself_and_an_apptest_is_under_the_guard` | PASS（C-1 見第 11 節） |
| **R-40-APP4-2** | CL-APP-11 | 測試只經 `S.OUTCOME`、`S.PENDING`、`S.PENDING_CTX`、`S.RESULT_META`、`S.DEMO_CASE` 讀 session state；`test_e8_this_module_builds_no_paid_client_and_uses_the_session_constants` 以 AST 證明本模組沒有任何 session state 鍵的字串常數 | PASS |
| **R-40-APP4-3** | CL-APP-12 | 新哨兵 `COORD_SENTINEL = "0.1234, 0.5678"`（用在 AC(2) 的 `invalid` 輸入與掃描器的自我測試）；`test_r40_app4_3_the_new_sentinel_is_a_coordinate_pair_near_zero` 斷言 `plan.has_coordinate_pair` 對它與反向寫法都成立 | PASS |
| **R-40-APP4-4** | CL-APP-13（APP-2 R1 OBS-2） | `test_r40_app4_4_every_callback_of_app_is_listed`、`test_r40_app4_4_the_case_loader_processes_no_input`、`test_r40_app4_4_loading_any_case_calls_no_backend[<17>]`；清單見下 | PASS（C-2 見第 11 節） |
| **R-41-APP4-1** | CL-APP-15、CL-APP-16 | `test_r41_app4_1_negative_margins_end_to_end[replan-infeasible/replan-found]`（−117 秒 → 「-2 分」，沒有 TX-APP-INTERNAL）；`test_r41_app4_1_the_system_break_of_replan_infeasible_is_an_unknown_checkpoint`；每一個 `plan`／`infeasible` 畫面的候選表時間餘裕與休息安排都以 oracle 核對（`check_candidates`、`check_breaks`）；頁首之後的 badge 見 R-41-APP4-2 | PASS |
| **R-41-APP4-2** | CL-APP-17 | `check_badges`（每一個 AC(1)～(3) 畫面）：頁首最先是 `:blue-badge[資料快照]`、`:violet-badge[模擬]`（正式入口是資料模式的那一個）；之後的 `st.badge` 只能是 RS-2、RS-3、RS-5 的標籤；表格欄名沒有 badge；儲存格中的 badge 只在「來源類型」欄，該欄每一格符合 `^:violet-badge\[模擬\] (真實 API\|資料快照\|模擬\|本地衍生資料\|本地設定檔)$` | PASS |
| OBS-3（APP-3 R1） | 知悉 | 本 Ticket 的腳本回覆沒有換行；比對以 `plain()` 去除跳脫後的文字進行 | 知悉 |

**R-39-APP4-1 子行程的觀測**（全部 17 個情境依序規劃，之後正式入口載入並按兩次「規劃」；只列分類與計數）：

| 項目 | 值 |
| --- | --- |
| 結果 | 17 個情境：`PlanOutcome` 12、`PreparationFailed`、`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked` 各 1、`FormBlocked`（沒有結果）1；例外 0；`anthropic.Anthropic` 建構 0 |
| 寫入類事件（`open` 的寫入模式、`os.mkdir`、`os.remove`、`tempfile.mkdtemp` 等） | `tempfile.mkdtemp` 1、`os.mkdir` 2、寫入模式的 `open` 3（三個合成快照），全部在 DM-2 的 `mtc-demo-` 目錄內；`tempfile` 的探測檔：`O_EXCL` 的 `open` 1 與 `os.remove` 1，位置是系統暫存目錄本身，建立後立即刪除（CL-APP-5 的已知例外）。**沒有其他寫入**；正式入口的階段沒有任何寫入 |
| 讀取 | `data/`、`.env`、`*.gpx`：0；app／`src` 在 DM-2 以外的讀取（`.py` 以外）：0；Streamlit／`linecache` 讀取原始碼 `.py`：10（D-4）；正式入口按「規劃」的階段由 app／`src` 發出的開檔：0（該階段的 3 次開檔都只由 Streamlit 發出） |

**R-40-APP4-4 的 callback 清單**（`app/` 的全部 `on_click`、`on_change`、`on_submit`、`on_select`）：

| 檔案 | 參數 | Callback | CL-APP-13 |
| --- | --- | --- | --- |
| `mtc_app/page.py` | `on_click` | `_load_case` | 符合：只讀 `ss.get(K_DEMO_SELECT)` 與合成的 `preset`，只呼叫 `get`、`len`、`clear_result`、`trip_label`；不建構 `PlanForm`、`PlanContext`，不呼叫後端或 `run`（AST）；17 個情境載入時 `start_plan`、`new_context`、`LlmPlanner()`、`send` 都是 0（AppTest） |
| `ui0_mock_app.py` | `on_change` | `apply_scenario` | Skeleton（SPEC-UI0，不在 SPEC-APP 的產品路徑；E-9 證明兩個入口不載入它）；不修改 |
| `ui0_mock_app.py` | `on_click` | `on_update_profile`、`on_plan`、`on_clarify_reply` | 同上；其中 `on_plan`、`on_clarify_reply` 讀 Skeleton 自己的欄位值（C-2） |
| `ui0_mock_app.py` | `on_select` | `"ignore"`（不是 callback） | — |

### 6.1 E-1～E-9

| 項目 | 證據 |
| --- | --- |
| E-1 | 第 12 節全套 pytest；沒有新增 xfail／skip；既有測試沒有修改 |
| E-2 | 上表 |
| E-3 | 測試資料全部來自示範後端的合成情境；新的字串只有合成的「示範…」文字、`0.1234, 0.5678` 與 APP-2 已用過的 `C:\some\where.gpx`（虛構路徑，只送進正式入口的欄位，正式入口不讀它）；畫面掃描（`check_no_location`）沒有座標、GPX 檔名或路徑；截圖與本 worklog 只含合成資料 |
| E-4 | 本模組 autouse 的 `guard` 使用 `apptest_socketpair`（＝`no_network_no_llm`＋CL-APP-8 的 loopback socketpair）；`test_e4_the_network_guard_is_in_effect`、`test_e4_the_anthropic_client_counter_is_in_effect`、`test_e4_cl_app8_…`；每一個測試結束時 `anthropic.Anthropic` 的建構計數為 0（fixture 的斷言）；子行程中同一做法，計數 0 |
| E-5 | 第 13 節 |
| E-6 | 第 9 節 |
| E-7 | AC(4)；本 Ticket 沒有新增任何介面文字 |
| E-8 | `test_e8_no_spec_app_file_names_a_paid_client_a_secret_or_a_log`（`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`Anthropic`、`getenv`、`environ`、`secrets`、`dotenv`、`unsafe_allow_html`、`exception`、`logging`、`print` 等不出現在任何 SPEC-APP 的 `app/` 檔）；`test_e8_mtc_demo_writes_only_through_dm2`（`mtc_demo` 的檔案系統呼叫只有 `tempfile.mkdtemp(prefix='mtc-demo-')`、`empty.mkdir()` 與結束時的 `shutil.rmtree`）；`test_e8_this_module_…`；APP-2、APP-3 的 E-8 測試照常通過 |
| E-9 | `test_e9_the_product_side_loads_no_llm_no_demo_no_skeleton`、`test_e9_the_demo_side_loads_no_anthropic_no_skeleton_no_experiments`、`test_e9_the_check_catches_what_it_must`（子行程 `python -I`）；`test_ht2_the_entries_do_not_change_sys_path` |

## 7. AC(5)：實際啟動（HT-1、HT-2）

環境：Windows 11、Git Bash、`.venv` 的 Streamlit 1.67.0。指令是 HT-1 的指令加上明確的旗標（D-7），各啟動一次，作為背景行程。

| 項目 | 正式入口 `app/main.py` | 示範入口 `app/demo.py` |
| --- | --- | --- |
| 指令 | `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py --server.headless true --server.address localhost --server.port 8611 --browser.gatherUsageStats false` | 同左，`app/demo.py`，port 8612 |
| 啟動前 | port 8611 沒有 listener | port 8612 沒有 listener |
| 伺服器 log | `Uvicorn server started on localhost:8611`；`URL: http://localhost:8611`（沒有 Network URL） | `Uvicorn server started on localhost:8612`；`URL: http://localhost:8612` |
| `/_stcore/health` | 第一次輪詢即回應：HTTP 200，內容 `ok`；`/` HTTP 200 | 第一次輪詢即回應：HTTP 200，內容 `ok` |
| 監聽位址（`netstat -ano`） | 只有 `127.0.0.1:8611 LISTENING` | 只有 `127.0.0.1:8612 LISTENING` |
| 對外連線 | 啟動器行程沒有非 loopback 的連線；伺服器子行程只有上列 listener 一列可見（它自己的連線清單沒有另外列出，見第 14 節） | 伺服器行程（listener 的 PID）的全部連線都是 `127.0.0.1` 之間（瀏覽器的 websocket 與 asyncio 的自我連線）；**沒有非 loopback 的連線** |
| HT-2 | 啟動後頁面回應 HTTP 200，畫面正常（示範入口由瀏覽器確認畫面，第 8 節）：Streamlit 把 `app/` 放進 `sys.path`，入口匯入 `mtc_app`、`mtc_demo` 成功；入口本身沒有修改 `sys.path`（`test_ht2_the_entries_do_not_change_sys_path`） | 同左 |
| 停止 | `taskkill //PID <啟動器> //T //F`：啟動器與伺服器子行程都已終止 | 瀏覽器檢查之後同樣停止：兩個行程都已終止 |
| 停止後 | 兩個 PID 都不在 `tasklist`；port 8611 沒有 listener；`/_stcore/health` 沒有回應 | 兩個 PID 都不在 `tasklist`；port 8612 沒有 listener；`/_stcore/health` 沒有回應 |

`.streamlit/` 沒有修改；沒有開啟系統瀏覽器（headless）。

## 8. AC(6)：瀏覽器檢查（DELTA §11.2 F3、F4；SAPP-AC9；R-40-APP4-1）

工具：Claude 桌面 app 的內建瀏覽器（`mcp__Claude_Browser__*`），只開啟第 7 節的 `http://localhost:8612`；檢查後恢復 viewport、關閉分頁並停止伺服器。**操作只以鍵盤按鍵**（`Tab`、`Shift+Tab`、方向鍵、`Enter`、`Space`、`Ctrl+A` 與輸入文字）；JavaScript 只用來讀取（`document.activeElement`、寬度、元素文字），沒有用它操作頁面。截圖只在對話中檢視，沒有存成檔案、沒有放進 repo；畫面上只有合成資料。

### 8.1 375 像素寬度（viewport 375×812）

| 畫面 | `documentElement.scrollWidth` / `clientWidth` | 結果 |
| --- | --- | --- |
| 載入後（沒有結果） | 375 / 375 | 沒有整頁的水平溢出 |
| `one-round-several-questions` 回覆後的 CONDITIONAL 結果（Trip Result） | 375 / 375 | 沒有整頁的水平溢出；較寬的 `st.table`（459 px）在自己的容器中捲動，不撐開頁面 |
| 同上，Validation & Replanning 分頁並展開「全部候選」 | 375 / 375 | `st.dataframe` 寬 309 px，在頁內 |
| `replan-infeasible` 的結果（此情境以滑鼠選擇與載入；只量寬度） | 375 / 375 | 沒有整頁的水平溢出 |

### 8.2 只用鍵盤的操作

| 步驟 | 按鍵 | 觀察 |
| --- | --- | --- |
| 示範情境的選擇 | `Tab` 到 combobox「示範情境（模擬）」；`↓` 開啟清單、`↓`、`↓`、`Enter` | 選到「示範：同一輪追問起點、行程型態與休息地點」（清單開啟時的第一個 `↓` 已移動一格，所以是第 4 個情境；這個情境同樣有追問，以它繼續） |
| 載入情境 | `Tab` 到「載入情境」、`Enter` | 行程描述換成情境的文字，出發油量 80.0；日期欄 `2026-11-22`、`disabled`，下方是 TX-APP-DEMO-DATE「示範模式的合成資料只對應這一天，日期固定。」（CL-APP-9） |
| Trip Planner 的焦點順序 | `Tab` | Profile expander → 行程描述 → 「可用的公路與地標」expander → 最早可出發時間（時、分）→ 期限（時、分）→ 出發油量 → 行程型態 radio → 「規劃」→ Trip Result 分頁。`disabled` 的日期、目標 GPX 路徑與 Snapshot Mode 開關被跳過 |
| 規劃 | 焦點在「規劃」、`Enter` | 出現追問區塊（四題）與「規劃結束」的進度列 |
| 追問 | `Tab` 進入每一題：第 1 題 `↓`（示範車站）、第 2 題 `↓`（來回）、第 3 題 `Space`（示範山莊）、第 4 題 `Space`（去程）；`Tab` 到「回覆並繼續規劃」、`Enter` | 四題都選到預期的選項；回覆後是 CONDITIONAL 的結果，標籤列「路線引擎」「資料快照」「CONDITIONAL 有條件可行」，規則 5「PASS 通過」 |
| 分頁 | `Tab` 到 Trip Result 分頁、`→` | 「Validation & Replanning」成為選取的分頁，內容顯示（逐條規則結果） |
| 候選的展開 | `Tab` 到「全部候選」expander、`Enter` | 展開，`st.dataframe` 顯示（時間餘裕欄是「NNN 分」） |

結果：Trip Planner、追問、分頁、候選的展開都可以只用鍵盤完成。觀察（不是失敗）：回覆後重新執行時焦點回到文件開頭，鍵盤使用者需要再按 `Tab` 前進到結果（C-3）。

### 8.3 R-40-APP4-1：出發油量（FI-2）在瀏覽器中的實際行為（C-4 的紀錄）

| 輸入（`Ctrl+A` 後輸入，`Enter`） | 前端的顯示 | 伺服器得到的值與 app 的結果 |
| --- | --- | --- |
| `100.1` | 欄位保留 `100.1`，下方 Streamlit 的錯誤「Number is outside the allowed range. Please enter a value between 0.0 and 100.0.」，值沒有套用（`Tab` 離開後仍是 `100.1` 與錯誤） | 不送出；伺服器保留**上一次套用的值**。實測：先套用 80，再輸入 `100.1`，按「規劃」→ 以 80 規劃（追問出現、結果的採用條件「出發油量 80%」）；之後載入 `replan-infeasible`（preset 21.0）並規劃 → 欄位仍顯示 `100.1`，結果的採用條件是「出發油量 21%」 |
| `-0.1` | 同上（範圍錯誤，不套用） | 同上 |
| `12.34` | `Enter` 後欄位顯示 `12.3`，沒有任何訊息 | 伺服器得到 **12.34**：按「規劃」→ 表單最上方 TX-APP-FIELD-SUMMARY 與 TX-APP-FE-FUEL-PRECISION「出發油量請輸入整數或一位小數（0–100%）。」，欄位旁再一次；沒有規劃（FI-2 擋下） |
| `80` | `80.0` | 80.0，正常規劃 |

結論：FI-2 的要求成立——兩位小數與超出範圍的值都沒有到達 `PlanForm`（兩位小數由 FI-2 擋下；超出範圍的值由前端擋下，不送出）。但畫面上的欄位文字可能與實際使用的值不同（C-1）。AppTest 中 100.1、−0.1 重設為 None 的行為（APP-2 worklog §8）在瀏覽器中不會發生，因為前端不送出。

## 9. E-6：H-3、H-2、H-4、H-1 self-verification（`decision-20261117-high-risk-categories.md` §5 的清單；self-verification，不是 audit）

| 類別 | 判定項目 | 核對 |
| --- | --- | --- |
| **H-3** | 3.3 第 3 項（「已執行」的陳述）、第 4 項（介面用語） | 每一個「PASS」都對應到本 worklog 中實際執行的測試、啟動或瀏覽器步驟；沒有執行的項目列在第 14 節。示範入口的畫面全程有「模擬」標籤與 TX-APP-DEMO-BANNER（每一個 AC(1) 畫面核對）；來源證據每一列「模擬」（R-41-APP4-2）。本 worklog 與測試都寫明：示範的結果是腳本化的回覆與合成資料，**不是語言模型的表現、不是 AB-1 或 AB-9 的實際執行、不是 E1 Lite 或 E2 的結果**。用語掃描見 AC(4)；`ETA_safe` 不稱為百分位數、降雨規則不稱為警特報、沒有與 Google Maps 的比較、啟發式不寫成已驗證、隱私說明不宣稱檔案只留在使用者的電腦 |
| **H-2** | 3.2 第 4 項（紀錄與截圖中的資料） | 測試與畫面只有合成資料（DM-1）；畫面掃描沒有座標、GPX 檔名或路徑；新哨兵在 0°N、0°E 附近並有偵測器斷言（CL-APP-12）；R-39-APP4-1 的子行程證明沒有開啟 `data/`、`.env` 或 GPX，寫入只在 DM-2；子行程與本 worklog 不輸出暫存目錄的實際路徑；瀏覽器截圖沒有存檔，只含合成資料；沒有讀取、列出或搜尋 `data/`；`git ls-files -- 'data/*' '.env'` 的計數是 0 |
| **H-4** | 3.4 第 2 項（整合後的顯示鏈） | 非 `plan`／`infeasible` 的結果、非 `PlanOutcome` 的 Outcome、缺少元件時，畫面上沒有任何 RS-2 狀態文字、「最晚的可行出發時間」或候選表（AC(1) 的 `check_no_plan`、AC(2)）；Planner 的文字只在 `attached` 時出現，`rejected` 的腳本文字不出現在畫面任何地方；規則 5 PASS 只在 `plan`；時間餘裕的負數依 CL-APP-16 進位；系統休息的檢查點種類不猜測（CL-APP-15）；計畫狀態等於推薦候選的 `plan_status`。突變 M1、M4、M5、M6、M10 證明這些核對會失敗 |
| **H-1** | 3.1 第 4 項（付費呼叫點） | 正式入口在任何輸入下 `LlmPlanner()`、`new_context`、`start_plan`、`send` 都是 0，`anthropic.Anthropic` 建構 0（AC(2)）；突變 M12（正式入口改用示範後端）被測試殺死；E-8 的 AST 證明沒有任何 SPEC-APP 檔案提到 `SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`Anthropic`、環境變數或 secrets；E-9 證明正式入口不載入 `moto_copilot.planner.llm` 或 `anthropic`；實際啟動時沒有設定或讀取任何憑證 |

## 10. Mutation checks（暫時性；self-verification，不是 audit）

以 scratchpad 中的腳本逐項替換 `app/` 的一段文字，執行 `tests/test_app_e2e.py` 中相關的測試（`-x`），再以 `git checkout -- <file>` 還原；結束時 `git status --porcelain -- app` 為空。

| # | 突變 | 結果 | 殺死它的測試 |
| --- | --- | --- | --- |
| M1 | 負的時間餘裕改為取下界（CL-APP-16） | KILLED | `test_ac1_every_demo_case_end_to_end_through_the_real_backend[replan-found]` |
| M2 | `FormBlocked` 清除目前的結果（SS-4） | KILLED | `test_ac3_two_cases_in_one_session_stale_cancel_and_replace` |
| M3 | 追問期間修改欄位不取消（SS-7） | KILLED | `test_ac3_…` |
| M4 | `rejected` 也顯示 Planner 的文字（RS-6、CL-APP-2） | KILLED | `test_ac1_…[conditional-rejected]` |
| M5 | 採用的條件前多一個 `st.badge`（CL-APP-17） | KILLED | `test_ac1_…[feasible-attached]` |
| M6 | 來源證據的類型格不標「模擬」（RS-11） | KILLED | `test_ac1_…[feasible-attached]` |
| M7 | `readiness()` 非空時仍繼續規劃（SS-1、BE-2） | KILLED | `test_ac2_main_any_input_is_not_ready_with_no_start_plan_and_no_file[gpx-path]` |
| M8 | TX-APP-STEPS 加上「保守估計是 P90。」（E-7） | KILLED | `test_ac1_…[feasible-attached]` |
| M9 | DM-2 之外在系統暫存目錄寫一個檔（CL-APP-5） | KILLED | `test_r39_app4_1_the_only_writes_are_dm2_and_the_tempfile_probe` |
| M10 | 種類不明的檢查點猜成途經點（CL-APP-15） | KILLED | `test_ac1_…[replan-infeasible]` |
| M11 | 載入情境的 callback 讀取表單（CL-APP-13） | KILLED | `test_r40_app4_4_the_case_loader_processes_no_input` |
| M12 | 正式入口改用示範後端（H-1） | KILLED | `test_ac2_main_…[gpx-path]` |
| M13 | 示範的日期不是情境的日期（CL-APP-9） | KILLED | `test_ac1_…[feasible-attached]` |

13 項全部 KILLED。

**還原時的換行問題（已處理）。** 這台機器的 Git 設定 `core.autocrlf=true`（系統層級的 gitconfig），所以 `git checkout -- <file>` 把還原的 7 個檔（`app/main.py`、`mtc_app/form.py`、`page.py`、`results.py`、`session.py`、`texts.py`、`mtc_demo/fixtures.py`）寫成 CRLF；Git 的內容比較仍是「沒有變更」。第一次全套 pytest 因此有 4 項失敗（`tests/test_app_backend.py`、`test_app_page.py`、`test_app_results.py` 的 `test_e8_the_new_files_use_lf`，以及在子行程中重跑 `test_app_page.py` 的 `test_r41_1_the_page_test_still_passes_in_full`），其餘 10538 項通過。處理：以 `git cat-file blob HEAD:<file>` 把這 7 個檔寫回 commit 中的位元組（LF），逐檔核對與 HEAD 的 blob 位元組相同，`git diff --cached` 為空、`git status --porcelain -- app` 為空；之後重跑全套（第 12 節）。工作目錄中其他含 CRLF 的檔（`app/ui0_*.py`、`src/` 與較早的測試）在本 Ticket 之前就是如此，本 Ticket 沒有碰它們。

## 11. Concerns（每一項有 owner）

| ID | 內容 | 影響與判斷 | Owner |
| --- | --- | --- | --- |
| **C-1**（R-40-APP4-1、C-4 的結果） | 瀏覽器中，(a) 超出範圍的出發油量（`100.1`、`-0.1`）由 Streamlit 前端擋下、不送出，但欄位一直顯示那段文字，頁面以**上一次套用的值**規劃；載入其他情境之後欄位仍顯示 `100.1`，而規劃使用情境的 21.0。(b) `12.34` 在欄位中顯示為 `12.3`，伺服器得到 12.34，FI-2 的錯誤因此出現在顯示 `12.3` 的欄位旁 | FI-2 的要求（不合格的值不到達 `PlanForm`）成立，結果的「採用的條件」顯示實際使用的油量，所以不是對現行契約的缺陷，本 Executor 不記為 BLOCKED、沒有修改 `app/`。但畫面上的欄位文字與實際使用的值可能不同，是否需要 SPEC-APP 的修訂（例如改用別的元件或加說明）由 DA 判斷 | Design Authority |
| **C-2**（R-40-APP4-4） | `app/ui0_mock_app.py`（SPEC-UI0 的 Skeleton）有 4 個 callback，其中 `on_plan`、`on_clarify_reply` 讀取 Skeleton 自己欄位的使用者輸入。CL-APP-13 的文字是「`app/` 的 Streamlit callback」 | Skeleton 不在 SPEC-APP 的產品路徑（DD-APP-7；E-9 證明兩個入口不載入它），§6.0 禁止修改 `app/ui0_*.py`。本 Executor 把 CL-APP-13 讀成對 SPEC-APP 程式的限制（與 APP-3 的 `test_e8_cl_app13_…` 相同範圍），並列出完整清單；範圍的確認交 DA | Design Authority（知悉、確認 CL-APP-13 的範圍） |
| **C-3**（AC(6)） | 回覆追問之後，Streamlit 重新執行使鍵盤焦點回到文件開頭；鍵盤使用者需要重新 `Tab` 到結果 | 不影響「可以只用鍵盤完成」；屬 Streamlit 的行為，v1 沒有改變它的手段（PG-2 不注入 JavaScript） | DA（知悉；UDR／K9 的後續若要逐元件要求屬 acceptor） |
| C-4 | 「全部候選」的 `st.dataframe` 在瀏覽器中有工具列（含下載） | 已是 tracked 的 C-7（`derivation-spec-app.md` §9.2，acceptor） | acceptor（既有 C-7） |

## 12. E-1：full pytest

Executor 在 `20f2e97` 的檔案上（工作目錄的 `app/` 與 HEAD 位元組相同，見第 10 節）執行 `.venv/Scripts/python.exe -m pytest -q`，結束碼 0。**`10542 passed in 533.15s`**（APP-3 結案時 10480 項＋本 Ticket 62 項），0 failed、0 skipped、0 xfail。第一次全套執行（換行問題之前）是 `4 failed, 10538 passed in 564.32s`，原因與處理見第 10 節末段。完整輸出：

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
........................................................................ [ 12%]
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
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 62%]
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
........................................................................ [ 99%]
........................................................................ [ 99%]
..............................                                           [100%]
10542 passed in 533.15s (0:08:53)
```

## 13. 交付、E-5 與 binding

| 項目 | 內容 |
| --- | --- |
| BASE | `ee6d3a5`（派工指定的起點） |
| 實作 commit | `20f2e97`（`20f2e97a4baff386ee36e67341c9862c315997f2`）：只新增 `tests/test_app_e2e.py`（1185 行，LF） |
| worklog commit | 本檔的 commit（record-only，orch-default §7 P7） |
| `git diff --stat ee6d3a5..20f2e97` | `docs/governance/records/run/run-20261121-oc1-run5.md` 3 行（`+2 −1`）與 `tests/test_app_e2e.py` 1185 行。前者是 Orchestrator 的 record-only commit `f5c205c`（APP-4 派工的紀錄），不是本 Executor 的變更；本 Executor 的 commit 自身：`git diff --stat 20f2e97~1..20f2e97` → `tests/test_app_e2e.py | 1185 +++…`，`1 file changed, 1185 insertions(+)` |
| `git diff --name-only ee6d3a5..20f2e97 -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` | **空** |
| 其他不得修改的路徑（`app`、`DESIGN.md`、`README.md`、`docs`、`prototype`、`pyproject.toml`、`.streamlit`、`.gitignore`、既有的 SPEC-APP 測試、`tests/conftest.py`、`tests/app_support.py`） | 只有 Orchestrator 的 run record 一檔（上列）；本 Executor 沒有變更其中任何一個 |
| FM-6 | 不觸及（`src/`、`experiments/` 沒有變更） |
| `git ls-files -- 'data/*' '.env' \| wc -l` | 0 |
| 沒有 stage 的檔 | `docs/review/ui-delta-review-20261120.zip`（未追蹤，不是本 Ticket 的）、run record |
| Push／PR／merge | 沒有 |
| Binding | 第 2 節 |

## 14. NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE）。本 Ticket **沒有任何真實 API 呼叫** | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料、真實 GPX、真實 Profile、住家附近的位置在介面上的表現（NV-APP-REAL） | NOT VERIFIED（需要私有資料） | acceptor（RB-7） |
| 其他瀏覽器（Chrome、Firefox、Safari）、實際手機、作業系統原生的對話框；日曆彈窗的鍵盤操作（日期欄在示範入口是 `disabled`，沒有操作） | NOT VERIFIED（只用 Claude 桌面 app 的內建瀏覽器，viewport 模擬 375×812） | 維持 UDR 的 NOT VERIFIED；acceptor |
| 正式入口在瀏覽器中的畫面與鍵盤操作 | NOT RUN（AC(6) 只要求示範入口；正式入口只有 health 與 HTTP 200） | 不需要 |
| 正式入口啟動時伺服器子行程自己的連線清單 | 只看到它的 listener 一列（`127.0.0.1:8611`）；非 loopback 連線的檢查是對啟動器 PID 做的（示範入口改為對 listener 的 PID 做，結果沒有非 loopback 連線） | 不需要額外 authority |
| 一般模式（`live`）的實際路線取得 | NOT RUN（SPEC-APP §8.2） | 之後的 work item；DA |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor |
| `24.1234, 120.5678`（APP-1、APP-2 的哨兵）是否接近私人位置（Q-ACC-APP-2） | NOT VERIFIED；本 Ticket 用 `0.1234, 0.5678` | acceptor（push 前） |

「畫面上不出現某字串」「沒有座標樣式」的結論只限第 6 節列出的情境與合成輸入。

## 15. Audit status 與 remaining work

- Formal 的每票 independent audit（R1）由 Orchestrator 依 Bindings 第 3.7 節派工；本 worklog 不宣告 closure。
- **本 Ticket 在任何階段都沒有任何真實 API 呼叫**：測試與示範的 Planner 一律是 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程沒有載入 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有對外的網路請求（測試在 guard 下；實際啟動只聽 `localhost`、只有 loopback 連線、usage stats 關閉）；沒有讀 `.env`、任何憑證或環境變數中的憑證；沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程；沒有執行 `experiments/` 下的任何腳本。沒有 push、PR 或 merge。
- Remaining：C-1～C-3 的 DA 判斷；SPEC-APP 的 SIA（APP-4 結案之後）。

## 16. 結案（R-42-1）

本節是 dispatcher（Orchestrator）P8 續派的 record-only 追加（run record 事件 40 之後），只追加，上文各節不改；與上文不同的地方以本節為準。審查與裁決的內容轉錄自各 record 的原文。record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，commit 以 `git log` 核對，都與派工內容相同。程式與測試沒有修改；不需要 R2（DA record 第 3 節）。

### 16.1 R-42-1（F-1）：AC(4) 掃描範圍的更正

**更正第 6 節 AC(4) 列（第 65 行）的陳述。** 該列寫「每一個 AC(1)、AC(2)、AC(3) 的畫面都經 `check_wording`」，比測試實際掃描的範圍寬。第 65 行保留原文不改；以本節為準。`tests/test_app_e2e.py` 中呼叫 `check_wording` 的實際位置與範圍：

| 畫面 | 是否由本 Ticket 的測試掃描 | 位置 |
| --- | --- | --- |
| AC(1)：17 個情境各自的**最終畫面**（有追問的情境是回覆之後的畫面；`FormBlocked` 是按「規劃」之後的畫面） | 是（`check_demo_frame` 內的 `check_wording` 與 `check_no_location`） | `test_ac1_every_demo_case_end_to_end_through_the_real_backend`（第 656 行呼叫 `check_demo_frame`，`check_wording` 在第 463 行） |
| AC(2)：正式入口 5 種輸入各自按「規劃」之後的畫面 | 是 | `test_ac2_main_any_input_is_not_ready_with_no_start_plan_and_no_file`（第 780 行） |
| AC(3)：第 (7) 步（`round-trip-break-direction` 回覆之後的結果） | 是 | `test_ac3_two_cases_in_one_session_stale_cancel_and_replace`（第 860 行呼叫 `check_demo_frame`） |
| **追問畫面**（AC(1) 中 `round-trip-break-direction`、`one-round-several-questions`、`break-blocked` 回覆之前的畫面） | **否** | `demo_run` 在回覆之後才呼叫 `check_demo_frame` |
| **AC(3) 的中間畫面**：第 (1)～(6) 步（第一個結果、過期、再規劃、`FormBlocked`、載入第二個情境、追問、追問取消）與第 (8) 步（`infeasible`；`check_infeasible` 不呼叫 `check_wording`） | **否** | — |

R1（`issue-42-c1-r1.md` 第 3 節 K-12、第 4 節 AC(4)）以受審模組的 `check_wording` 與 `check_no_location` 另外掃描 AC(3) 的中間畫面與追問畫面，**17 個畫面全部通過**；K-9 另以更寬的詞表掃描 17 個情境、3 個追問畫面與正式入口，命中的只有否定句。所以 AC(4) 成立，這項更正只限陳述的範圍（DA record 第 2.3 節 F-1 列：陳述更正，不修改測試）。第 9 節 H-3 列「用語掃描見 AC(4)」依本節的範圍讀。

### 16.2 Audit chain

| 步驟 | 內容 |
| --- | --- |
| 實作 | 實作 `20f2e97`（只新增 `tests/test_app_e2e.py`）、worklog `c0717c9`（run record 事件 34、35）。pytest `10542 passed`（第 12 節）。回報 **`DONE_WITH_CONCERNS`**（C-1～C-4） |
| R1 的 Codex 嘗試 | 事件 36：依 Bindings 第 3.3 節 (2) 先派 Codex（`gpt-6.1-sol`／`high`，worktree `cx42r1`）。事件 37：Codex thread 在 0 次工具呼叫後回報**當次**的 usage limit 錯誤，沒有寫出 record |
| R-PR substitution | 事件 37：依 Profile default v2.4 §6 條件 4、Bindings 第 3.1 節 R-PR，不等待解除，改派 Claude path：`gov-primary-reviewer`（Opus 5.5／`high`），dedicated worktree `cl42r1`（detached `c0717c9`，`core.autocrlf=false`） |
| R1 | 事件 39：agentId `abf0b23129cb3cc7c`；派工者觀測 (`claude-opus-5-5`, `high`) 119 則，集合只有一個元素，符合。Record `docs/governance/records/audit/issue-42-c1-r1.md`（SHA-256 `7e1eb594598ffe6f56cb3b9d8cf6a89e4111dfaab006f4003212917bf7793331`）。Subject `c0717c9`，BASE `ee6d3a5`。**`Verdict: PASS`**：沒有 blocking finding；AC(1)～(7)、follow-ups 與 H-1～H-4 的 §5 最低核對都符合；全套 pytest（K-6）`10542 passed in 315.78s`；`app/` 與 BASE 位元相同、FM-6 的雜湊等於參考值（K-3、K-4）；AC(5) 由 reviewer 重做（K-13）；reviewer 自己在任何 import 之前安裝的 audit hook（K-10）證明 `app/` 只寫 DM-2、產品入口不寫檔、沒有開啟 `data/`、`.env` 或 GPX。Non-blocking：F-1（Low）、routing signals RS-42-01、RS-42-02、OBS-1～OBS-4。**無 model diversity**（Executor 與 Primary 同為 `claude-opus-5-5`），不主張 diversity |
| DA 裁決 | 事件 40：`docs/governance/records/decisions/decision-20261126-issue42-qda.md`（SHA-256 `1c727b6c42a0276546b504386e90c7d31da0c328b2dfa4709f1d9cdf9cb0dc25`）與 `derivation-spec-app.md` §13 的 **CL-APP-18**、**CL-APP-19**（檔案 SHA-256 `a8ceef1a2b588a318d333970b6031a54a9bd41a6b6c89d264cc3371f72a471c6`；commit `8e933ed`）。不是 E-DA/D2，沒有 escalation，不需要 acceptor；**#42 不需要程式或測試的修改，不需要 R2**，已結案的 #39～#41 不需要重做；唯一的要求是本節（R-42-1，record-only，orch-default §7 P7，不改變受審 subject 的 identity） |
| Executor binding | agentId `a21f9827110f87be9`：派工者在事件 34、35 核對。本節撰寫前再次自我觀測：集合仍只有 `(claude-opus-5-5, high)`，281 則 |

### 16.3 Concerns 與 R1 observations 的最後處置（以本表為準，取代第 11 節的 owner 欄）

| ID | 最後處置 | Owner |
| --- | --- | --- |
| **C-1**（＝RS-42-01：出發油量欄位的顯示與實際使用的值） | **CL-APP-18**：SPEC-APP v1 把 (a)（前端拒絕的 `100.1`、`-0.1` 仍顯示在欄位中，規劃沿用上一次套用的值）與 (b)（`12.34` 顯示為 `12.3`，由 FI-2 擋下）接受為**只在示範入口的已知限制**，列入 §8.2；FI-2 成立、「採用的條件」顯示實際值、正式入口 v1 不能規劃。本 run 不修改 `app/`。正式入口能規劃之前必須消除 (a)、(b)：規劃使用的出發油量等於按「規劃」時欄位顯示的值，否則不規劃（**R-42-CONF-1**，加入 TI-APP-CONF-1） | W-APP-CONF（DA derive；需要換元件時交 acceptor）；G-DOC（R-42-DOC-1）；SPEC-APP SIA（R-42-SIA-1） |
| **C-2**（＝RS-42-02：CL-APP-13 的範圍） | **CL-APP-19**：CL-APP-13 的「`app/` 的 Streamlit callback」只指 SPEC-APP 的檔案（`app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/`）；Skeleton 的 callback 屬已結案的 SPEC-UI0，**在契約內，不需要任何處置**。第 6 節的完整 callback 清單是正確的紀錄。**結案** | — |
| **C-3**（回覆追問之後鍵盤焦點回到文件開頭） | **在契約內**：SAPP-AC9 與 DELTA §11.2 的「操作都可以只用鍵盤完成」成立；這是 Streamlit 的行為。G-DOC 在 `DESIGN.md` §12 寫明（**R-42-DOC-1**） | G-DOC |
| **C-4**（「全部候選」的 `st.dataframe` 工具列含下載） | 既有的 **C-7**，tracked（`derivation-spec-app.md` §9.2）；不新增處置 | acceptor（既有 C-7） |
| **F-1**（Low） | 第 16.1 節的更正（R-42-1）。**結案** | — |
| **OBS-1**（測試以元件 key 的字面片段 `"mtc-clarify-"`、`"-reply"` 找追問元件） | **在契約內**：元件的 key 不是 SS-2 的 session state 鍵，CL-APP-11 不適用；之後修改 `session.py` 的 work item 可提供常數（與 TI-APP-PAGEDOC-1 同類的維護事項） | 下一個修改 `session.py` 的 work item |
| **OBS-2**（R-39-APP4-1 的 audit hook 在 import 之後才安裝） | **在契約內**：第 6 節「沒有其他寫入」的陳述範圍是觀測窗（AppTest 載入與兩個入口的執行）；R1 的 K-10（hook 在任何 import 之前安裝）顯示觀測窗之外的寫入只屬 Streamlit 測試工具與程式庫。SIA 重述 R-39-APP4-1 時寫明觀測窗（R-42-SIA-1） | SPEC-APP SIA |
| **OBS-3**（第 389 行寫出既有哨兵） | 本 worklog 第 14 節的 Q-ACC-APP-2 列再次寫出 APP-1、APP-2 的既有哨兵。**本 worklog 加入 Q-ACC-APP-2 的出現位置清單**；acceptor 判定需要替換時（TI-APP-SENTINEL-1），與其他 records 一併處理。本節不再寫出該字串 | Orchestrator（彙整出現位置）；acceptor（Q-ACC-APP-2，push 前） |
| **OBS-4**（AC(1) 沒有逐情境核對路線來源標籤與 RS-5） | **在契約內**：APP-3 的測試涵蓋，R1 的 K-9 確認整合後的畫面 | SPEC-APP SIA（知悉） |

### 16.4 交給之後 work items 的要求（DA record 第 3 節）

| ID | 對象 | 要求 |
| --- | --- | --- |
| R-42-CONF-1 | W-APP-CONF（加入 TI-APP-CONF-1） | 正式入口能規劃之前，消除 CL-APP-18 第 1 點的 (a)、(b)：規劃使用的出發油量等於按「規劃」時欄位顯示的值，否則不規劃；優先採用不偏離 G3 元件對照的做法，需要換元件時交 acceptor；以瀏覽器的紀錄證明 |
| R-42-DOC-1 | G-DOC（加入 TI-APP-DOC-1） | `DESIGN.md` §12 寫明 CL-APP-18 第 1 點的限制（只在示範入口）與 C-3 的焦點行為 |
| R-42-SIA-1 | SPEC-APP 的 SIA | §8.2 的核對包含 CL-APP-18 第 1 點（已知、不涵蓋）；重述 R-39-APP4-1 時寫明觀測窗（OBS-2）；OBS-4 知悉 |

### 16.5 最後狀態

- **受審 subject**：`c0717c9`（實作 `20f2e97`；worklog `c0717c9`）；R1 在這個 subject 上 `Verdict: PASS`，之後沒有程式或測試的變更。本節是其後的 record-only commit。
- **pytest**：`.venv/Scripts/python.exe -m pytest -q` → **`10542 passed`**（第 12 節，Executor 執行，0 failed；R1 的 K-6 在 `c0717c9` 獨立重跑，`10542 passed in 315.78s`）。本節沒有重跑（只修改 worklog）。
- **E-5**：第 13 節；R1 的 K-2～K-4 以 BASE `ee6d3a5` 重算，不得修改的路徑與 FM-6 都沒有變更，`app/` 與 BASE 位元相同。
- **本 Ticket 在任何階段都沒有任何真實 API 呼叫**：測試與示範的 Planner 一律是 `LlmPlanner(DemoTransport)`（腳本化的回覆）；測試期間沒有建立真的 `anthropic.Anthropic`（假模組的建構計數為 0），E-9 的子行程中沒有載入 `anthropic`；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或 `ValhallaClient`；沒有對外的網路請求（實際啟動只聽 `localhost`、只有 loopback 連線、usage stats 關閉；瀏覽器只開啟本機的示範入口）；沒有讀 `.env`、任何憑證或環境變數中的憑證；沒有任何支出；沒有讀取、列出或搜尋 `data/`、任何 GPX 或保留行程；沒有執行 `experiments/` 下的任何腳本。所有 Planner 的回應都是預先寫好的腳本，只證明程式對這些回應的處理；不是語言模型的表現，也不是 AB-1、AB-9、E1 Lite 或 E2 的實際執行。畫面與測試的資料全部是合成的。沒有 push、PR 或 merge。
- **Audit status**：Formal 的每票 independent audit（R1）已完成，`Verdict: PASS`，沒有 blocking finding；routing signals、finding 與 observations 已由 DA 裁決。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 16.6 NOT VERIFIED／NOT RUN（最後）

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 其他瀏覽器（Chrome、Firefox、Safari）、實際手機、作業系統原生的對話框；日曆彈窗的鍵盤操作 | NOT VERIFIED（只用 Claude 桌面 app 的內建瀏覽器，viewport 模擬 375×812；R1 沒有瀏覽器，AC(6) 由第 8 節的紀錄滿足） | 維持 UDR 的 NOT VERIFIED；acceptor（K9、P-11 的語義） |
| 正式入口在瀏覽器中的畫面與鍵盤操作 | NOT RUN（AC(6) 只要求示範入口） | 不需要 |
| 正式入口啟動時伺服器子行程自己的連線清單 | 本 Executor 只看到它的 listener 一列；R1 的 K-13 重做時核對 listener PID 的全部連線，沒有非 loopback 連線 | 不需要額外 authority |
| CL-APP-18 的 (a)、(b) 在正式入口的消除 | NOT RUN（W-APP-CONF 的範圍，R-42-CONF-1） | DA（W-APP-CONF 的 derivation）；換元件時 acceptor |
| 真實 Planner 與 LLM API 的呼叫；AB-1、AB-9 的實際執行 | NOT RUN（BLOCKED：沒有支出授權，W-PLN-LIVE） | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源、規則 3 的產品實作、逐段天氣、知識庫的出處、正式入口的設定 | NOT RUN（BLOCKED 或未 ready） | DA（derivation）；acceptor（RB-3、RB-7） |
| 真實 GPX、真實 Profile、住家附近的位置在介面上的表現（NV-APP-REAL） | NOT VERIFIED（需要私有資料） | acceptor（RB-7 的逐路徑授權） |
| APP-1、APP-2 的既有測試哨兵是否接近私人位置（Q-ACC-APP-2；本 worklog 已列入出現位置，OBS-3） | NOT VERIFIED（需要私有資料；只影響 push） | acceptor（push 前；RB-1、RB-7） |
| 一般模式（`live`）的實際路線取得 | NOT RUN（SPEC-APP §8.2） | 之後的 work item；DA |
| E1 Lite、E2 | NOT RUN（不屬本 Ticket） | acceptor（正式實驗只在使用者指示下執行） |

「畫面上不出現某字串」「沒有座標樣式」的結論，仍只限第 6 節與第 16.1 節列出的畫面與合成輸入。
