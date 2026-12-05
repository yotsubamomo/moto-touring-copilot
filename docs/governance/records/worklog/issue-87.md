# Worklog — Issue #87（CONF-6）：折返位置 CLI（W-TGPX-TURN）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-6（GitHub Issue #87），SPEC-CONF v1 的第六張 Ticket（§6.6，可放掉，R-2），cycle 1 |
| Lane | Formal（`derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（派工＝事件 391；並行度 2：同一 checkout 中有 KB-3（#90）的 Executor，它只新增 `tests/test_kb_integration.py`。本 Executor 沒有修改、stage 或 revert 它的任何檔） |
| 高風險類別 | **H-2**、**H-3**（第 0 節） |
| 狀態 | **DONE**（targeted correction 後，第 12 節）：DA 已裁決 C-1～C-3（`decision-20261204-issue87-qda.md`，CL-CONF-13～15）；CL-CONF-13、CL-CONF-15 的修正與 T1～T6 完成，K1～K6、M1～M14 全部被抓到，完整 pytest 0 failed。C-0 由 Orchestrator 記錄。等待 Orchestrator 派 R1。（第一次回報的狀態：DONE_WITH_CONCERNS，第 9 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `6ea2dd8` |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 涉及（沿用 CONF-5） | CLI 以 CONF-5 的 `load_backend` 建立後端；測試只用 `tmp_path` 的 `.env` 與假金鑰、注入的 `client_factory`；不建立真的 Anthropic client、不連網 |
| H-2 私有騎乘資料與位置 | **涉及**（派工指定） | 目標 GPX 是路線來源：只經 DD-CONF-8 的 `read_target_gpx` 讀取；標準輸出、標準錯誤不得含路徑、檔名、座標或行程描述 |
| H-3 實驗與宣稱的誠信 | **涉及**（派工指定） | 折返判斷不描述為已驗證；CLI 的固定文字依 DD-CONF-19 與 CL-CONF-8 的規則掃描 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1 → Issue #87（§6.0、§6.6）→ DD-CONF-16 與它引用的 DD-CONF-1、DD-CONF-8、DD-CONF-14、DD-CONF-15、DD-CONF-18、DD-CONF-19；CL-CONF-1～12（clarifications 優先於上文）。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`derivation-spec-conf.md`（§5、§6.0、§6.6、§16～§21） | `2eec8663b1289ad9ef596e37afa9a5a5c8629a00c7e87c3c76a8fb265ff2fcbf`（`91fd475`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md`（m9） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #87 | Body SHA-256 `6d2512c98296c0f1862bbb586d67c7347b86b2012128afe0a5a21cffe837fe8b`；沒有 comment |

**派工的檔案範圍**：只新增 `src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py` 與本 worklog。不修改任何既有檔；CONF-5 的後端（`product/backend.py`、`keys.py`、`config.py`、`components.py`、`resolver.py`、`route_tools.py`）照現狀使用。需要改既有檔（含掃描 `product/` 的既有守衛）時停止並回報 CONCERN。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（transcript 在 repo 之外）。
- Bounded assignments：沒有派工。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具在本機無法啟動（harness 的 set-up 超過 Windows 的命令長度），全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾；沒有讀、列出或搜尋 `data/` 或 `.env`。

## 3. 計畫

1. `product/__main__.py`：`main(argv, *, env_file, client_factory, clock, stdout, stderr) -> int`；`python -m moto_copilot.product plan …` 以 `backend.ENTRY_ENV_FILE` 呼叫它。流程：參數 → `load_backend` → `readiness()` → `read_target_gpx` → 折返位置與軌跡總長的核對 → `PlanForm`（`data_mode = "snapshot"`）→ `new_context` → `run.start_plan` → 依結果輸出與 exit code（0／2／3／4）。
2. `tests/test_product_cli.py`：合成世界（`tests/product_synthetic.py`，`tmp_path`）、測試中產生的環狀來回 GPX（軌跡有歧義）、注入的 `client_factory`（腳本化的回覆）、網路守衛與 Anthropic 建構計數。
3. 突變：在 repo 外的暫存資料夾複製並修改 `__main__.py`，以 `PYTHONPATH` 指向副本執行本檔的測試。
4. 目標測試，最後一次完整 pytest。

## 4. Work performed

**新增**（沒有修改任何既有檔，也沒有修改任何既有斷言）

- `src/moto_copilot/product/__main__.py`（SHA-256 `580be733503a26d5966c7f5bbed2be41d63deabf4cf181b01628eac9ed778efa`）：`main(argv, *, env_file=backend.ENTRY_ENV_FILE, client_factory=None, clock=None) -> int`；`python -m moto_copilot.product plan …`。
- `tests/test_product_cli.py`（SHA-256 `28e3f49afc93b61f188d3b6f23faa5220126582a2b1ac3aeedd1578681916c73`；55 個測試）。

**流程**（DD-CONF-16）：參數（argparse 的錯誤訊息丟棄，只顯示參數名稱）→ `load_backend(C, env_file, client_factory, clock)`（DD-CONF-15 同一個後端）→ `readiness()` 不空 → exit 2、只列元件代號 → `read_target_gpx(PATH)`（DD-CONF-8；`GpxReadError` 或空白 → TX-CONF-GPX-UNREADABLE，exit 2）→ `--turnaround-km` 的核對（第 8 節第 1 點）→ `PlanForm`（`target_gpx_ref`、`target_gpx_turnaround_km`、`data_mode = "snapshot"`；`--text` 空字串 → None）→ `new_context(request_id=uuid4().hex, now=backend.now())` → `run.start_plan`。PlanResult 以 `plan.validate_plan_response` 再核對一次（不通過 → exit 4，不顯示、不寫檔），標準輸出只有 `result_kind`、`plan_status`（推薦方案的；沒有 → `-`）、`route_error`（代碼；沒有 → `-`）三行；`--json OUT` 只寫到該路徑（UTF-8 JSON）。追問 → 題目與選項，exit 3，不寫 JSON。其他結果見第 8 節第 2 點。任何例外 → 固定文字，exit 4，不顯示例外的任何部分。

**過程**：第一次執行 52 個測試中 3 個失敗，都是測試本身的錯：`-inf` 作為獨立參數被 argparse 當成選項（測試改用 `--turnaround-km=<值>` 一個 token；直接以 `--turnaround-km -inf` 呼叫仍是 exit 2 的參數錯誤）、`PreparationFailed` 只接受 U-17 文字、子行程在 Windows 的 stderr 是 `\r\n`。第一輪突變有兩個存活（M12、M13，第 7.2 節），各加一個測試後全部被抓到。

## 5. AC 表

| AC | 測試（`tests/test_product_cli.py`） | 結果 |
| --- | --- | --- |
| (1) 歧義軌跡、沒有 `--turnaround-km` → `target_gpx_not_round_trip`（`turnaround_unconfirmed`），exit 0 | `test_the_loop_is_ambiguous_and_the_line_is_out_and_back`、`test_ac1_without_a_turnaround_position_the_loop_is_the_route_error`（JSON 的 `route_error.message` 等於 `turnaround_unconfirmed` 的文字） | PASS |
| (1) 合法的 `--turnaround-km` → PlanResult，`adopted_conditions` 與路線的 `turnaround_m` 對應 | `test_ac1_a_legal_turnaround_position_cuts_the_loop_there`（`route_request.target_gpx_turnaround_km == 3.3`；`route.route_id == target_gpx_route_id(ref, "round_trip", turnaround_m)`，`turnaround_m` 是 `routing.target_gpx` 以騎士位置切開的點，`turnaround_source == "rider"`；`data_mode == "snapshot"`）、`test_ac1_two_positions_give_two_routes`、`test_ac1_a_position_just_under_the_total_is_legal`、`test_ac1_a_clearly_out_and_back_line_turns_at_its_farthest_point_without_a_position`、`test_ac1_a_track_whose_end_is_not_at_its_start_keeps_its_own_route_error` | PASS |
| (1) 不合法（≤ 0、≥ 總長、非數字）→ PlanForm 的錯誤，exit 2 | `test_ac1_an_illegal_turnaround_position_is_the_form_error_exit_2`（13 個值：`0`、`-1`、`-0.5`、≥ 總長兩種、`100`、`abc`、空字串、`nan`、`inf`、`-inf`、`1e400`、`3,3`；Planner 沒有被呼叫、沒有 JSON）、`test_ac1_the_illegal_values_cover_zero_negative_total_and_not_a_number`、`test_ac1_a_position_that_is_not_a_number_is_never_dropped`、`test_ac1_one_way_with_an_illegal_position_is_the_form_check_error` | PASS |
| (2) 追問 → exit 3、標準輸出只有題目與選項 | `test_ac2_a_clarification_prints_only_the_questions_and_exit_3`（沒有選項的兩題）、`test_ac2_the_options_of_a_question_follow_it`（有選項的一題） | PASS（見 C-2） |
| (3) `--json` 通過 `validate_plan_response`；輸出不含路徑、檔名、座標、行程描述（掃描） | `test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location`（三次規劃加 12 種其他結束方式的全部 stdout／stderr：`tmp_path`、資料夾名、檔名、`.gpx`、設定檔名、`.env` 名、行程描述、假金鑰、座標字串、`has_coordinate_pair`／`has_gpx_name`／`starts_like_path`、小數三位以上的數字、磁碟機路徑與反斜線；DD-CONF-19／CL-CONF-8 的用語）、`test_check_no_location_catches_what_it_must`、`test_ac3_json_is_written_only_to_the_given_path`、`test_ac3_an_unwritable_json_path_is_reported_without_the_path`、`test_ac3_a_result_that_does_not_pass_validate_is_not_shown` | PASS |
| (4) 金鑰與 Planner 依 CONF-5（注入的 `client_factory`）；沒有網路 | `test_ac4_main_uses_load_backend_with_the_env_file_and_the_injected_factory`（`load_backend` 收到 `tmp_path` 的 `.env` 與注入的 factory；`main` 的 `env_file` 預設是 `ENTRY_ENV_FILE`，只以 `inspect` 核對、沒有開啟）、`test_ac4_without_a_key_the_planner_is_not_ready_and_no_client_is_made`、`test_ac4_the_key_is_in_no_output`、`test_ac4_the_guards_are_in_effect`、`test_ac4_python_m_runs_the_command_line_without_opening_the_repository_env`（子行程，環境中有假金鑰，所以 `load_api_key` 不開任何檔；設定檔不存在 → exit 2）；每個測試都在 `app_support.no_network_no_llm`（socket 拒絕、`anthropic.Anthropic` 計數為 0）之下 | PASS |
| (5) 突變至少涵蓋忽略 `--turnaround-km`、把路徑印到標準輸出 | 第 7.2 節：14 個突變全部被抓到 | PASS |
| 其他 | `test_exit_2_for_arguments_dates_times_fuel_and_trip_type`、`test_exit_2_for_a_form_error_of_the_deadline`、`test_exit_2_for_an_unreadable_or_empty_gpx_path`、`test_exit_2_for_a_configuration_that_is_not_ready`、`test_outcomes_without_a_plan_result_show_only_their_kind`、`test_exit_4_for_an_exception_with_nothing_of_it_shown`、`test_help_exits_0_and_names_no_path`、`test_the_plan_status_is_the_recommended_candidates`、`test_the_exit_codes_are_dd_conf_16s`；靜態：`test_dd_conf_1_the_command_line_imports_only_what_is_allowed`（沿用 `test_product_components` 的檢查器；不匯入 `planner.llm`；`routing` 只有 `target_gpx`）、`test_no_print_logging_environment_or_spend_authorization_in_the_module`、`test_the_module_texts_follow_the_wording_rules`（H-3：模組說明只以「has not been validated」提到驗證）、`test_lf_line_endings` | PASS |

沿用的合成 fixture（CL-CONF-3）：`tests/product_synthetic.py` 的 `World`（2030 年、10°N 20°E 附近、`合成…` 名稱），以及 `tests/test_integration_pln.py` 的 `understand_reply`、`explain_reply`；它們已審查確認為合成，時刻與座標照原樣。新產生的 GPX 在測試中以 10°N 20°E 附近的座標產生、只寫在 `tmp_path`。Planner 的回覆是腳本化的：結果只表示程式如何處理這些回覆，不是語言模型的行為，也不是真實檔案、E1 Lite 或 E2 的結果。

## 6. 修改的既有斷言

沒有。

## 7. Evidence

### 7.1 合成規劃的結果（腳本化的 Planner）

在 Executor scratchpad 的探測測試中（不在 repo）：環狀 GPX＋`--turnaround-km 3.3`／`1.7`、去回同路的 GPX 不指定位置，三者都是 `result_kind: plan`、`plan_status: CONDITIONAL`、`route_error: -`，exit 0；呼叫順序 UNDERSTAND → EXPLAIN。

### 7.2 突變（AC(5)）

腳本在 Executor 的 scratchpad（`mutate_conf6.py`）：把 `src/`、`tests/`、`app/`、`pyproject.toml` 與 **git 追蹤中的** `docs/` 檔案複製到系統暫存資料夾下的新資料夾（repo 之外），只改副本的 `product/__main__.py`，執行副本的 `tests/test_product_cli.py`，結束後刪除副本。未突變的副本：55 passed。

| 突變 | 結果 | 抓到的測試（節錄） |
| --- | --- | --- |
| M1 忽略 `--turnaround-km`（不核對、表單給 None） | 21 failed | `…legal_turnaround_position_cuts_the_loop_there`、`…two_positions_give_two_routes`、`…illegal_turnaround_position_is_the_form_error_exit_2` |
| M2 只在表單忽略 `--turnaround-km` | 6 failed | `…legal_turnaround_position_cuts_the_loop_there`、`…two_positions_give_two_routes` |
| M3 把 GPX 路徑印到標準輸出 | 35 failed | `…the_outputs_have_no_location` 等 |
| M4 不就緒的訊息附上設定檔路徑（stderr） | 4 failed | `test_exit_2_for_a_configuration_that_is_not_ready`、`…python_m_runs…`、`…outputs_have_no_location` |
| M5 不核對總長（≥ 總長交給 Planner） | 3 failed | `…illegal_turnaround_position_is_the_form_error_exit_2` |
| M6 追問 exit 0 | 2 failed | `test_ac2_…` 兩個 |
| M7 `data_mode = "live"` | 1 failed | `…legal_turnaround_position_cuts_the_loop_there` |
| M8 例外的文字印到 stderr | 2 failed | `test_exit_4_…`、`…outputs_have_no_location` |
| M9 顯示之前不核對 `validate_plan_response` | 1 failed | `…does_not_pass_validate_is_not_shown` |
| M10 顯示 argparse 自己的訊息（可能含值） | 1 failed | `test_exit_2_for_arguments_…` |
| M11 不印選項 | 1 failed | `test_ac2_the_options_of_a_question_follow_it` |
| M12 計畫狀態取第一個候選而不是推薦的 | 1 failed（第一輪存活，加測試後） | `test_the_plan_status_is_the_recommended_candidates` |
| M13 非數字的位置當成沒有位置 | 2 failed（第一輪存活，加測試後） | `test_ac1_a_position_that_is_not_a_number_is_never_dropped` |
| M14 追問時也寫 JSON | 1 failed | `test_ac2_a_clarification_prints_only_the_questions_and_exit_3` |

第一輪的存活：M12（合成規劃中推薦的就是第一個候選，兩者等價）、M13（對環狀軌跡，沒有位置時 `routing.target_gpx` 同樣回傳 `turnaround_unconfirmed`，兩者等價）。各加一個能區分的測試（直接的 `_plan_status` 單元測試；去回同路的軌跡與單向行程上的非數字位置）後重跑整組突變，14 個全部被抓到。

### 7.3 自我驗證的 pytest

- 目標：`tests/test_product_cli.py` → `55 passed`；`tests/test_product_cli.py tests/test_planner_pln5.py tests/test_product_components.py tests/test_product_backend.py tests/test_product_resolver.py` → `875 passed in 39.58s`（加入最後兩個測試之前；之後 `test_product_cli.py` 單獨 55 passed）。
- 完整：見第 7.5 節。

### 7.4 §6.0 與邊界檢查

- `git diff --stat 6ea2dd8..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空的（HEAD 在工作期間由 KB-3 前進到 `acc1513`）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- 兩個新檔都是 LF（測試）；沒有 `.gpx` 檔加入 git（GPX 只在 `tmp_path`）。
- `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（CL-CONF-7 (1)）：在完整 pytest 中（第 7.5 節）。

### 7.5 完整 pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（repo 根目錄，PowerShell）：**`17290 passed in 629.58s (0:10:29)`**。執行的工作樹：committed 部分是 `acc1513`（執行期間 KB-3 又 commit 了只改 records 的 `1bef8fe`），加上本 Ticket 尚未 commit 的兩個新檔（內容與第 4 節的 SHA-256 相同，之後沒有再改）；KB-3 的 `tests/test_kb_integration.py` 已在 `b26a53d` 追蹤並在其中通過。含 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`。

## 8. Implementation decisions（契約內的 HOW）

1. **≥ 總長 → PlanForm 的錯誤（AC(1)）。** `check_form` 不知道軌跡總長，所以 CLI 在呼叫 Planner 之前以 `routing.target_gpx.target_gpx_route_from_bytes(data, "round_trip", km)` 判定：結果是 `target_gpx_not_round_trip`／`turnaround_unconfirmed`（已給位置時只因位置不合法：`turnaround_m_from_km` 不是有限值，或不在 `0 < m < 總長`）→ 標準錯誤「表單錯誤：turnaround_invalid」（FM-2 的代碼），exit 2。這是切開軌跡的同一條規則（CL-R1-18、CL-R1-22），所以 CLI 接受的位置一定不會在規劃時變成 `turnaround_unconfirmed`；終點不在起點（`end_not_at_start`）或軌跡不合格（`target_gpx_invalid`）照舊由規劃回報（CL-R1-10 第 4 項的先後，有測試）。非數字（`float()` 失敗）直接是同一個表單錯誤；`nan`、`inf` 由 `routing.target_gpx` 判為不合法。≤ 0 與非有限值在單向行程由 `check_form` 回報同一個代碼；單向行程不以總長核對（`routing.target_gpx` 對單向不使用位置）。位元組取自後端剛讀入的 holder（`ConfiguredBackend._staged`，見 C-3），不再開一次檔。
2. **DD-CONF-16 沒有列出的結果的 exit code**：`RefuelUnsupported`、`BreakBlocked`（騎士的輸入無法規劃）→ 2；`PlannerUnavailable`、`PreparationFailed` → 4。標準錯誤只有「沒有產生 PlanResult：<kind>」，不顯示它們的訊息（`RefuelUnsupported`／`BreakBlocked` 的訊息引用行程描述）。見 C-1。
3. `--json` 寫不進去 → 標準輸出仍有三行，標準錯誤「無法寫入 --json 指定的檔案。」，exit 2（參數錯誤）。JSON 只在 PlanResult 時寫；追問時不寫。
4. `--date` 必須是 `YYYY-MM-DD`、`--earliest`／`--deadline` 是 `HH:MM`（同一天，+08:00，與正式入口的 `form.compose` 相同）；`--fuel` 是 `float()` 可以讀的數，範圍由 `check_form` 核對。
5. `__main__` 區塊把標準輸出、標準錯誤改為 UTF-8（Windows 的主控台或管線預設不是 UTF-8 時，中文的題目不會變成程式錯誤）；`main` 本身用呼叫時的 `sys.stdout`／`sys.stderr`，不用 `print`。
6. CLI 的固定文字依 DD-CONF-18 放在 `product/__main__.py`；TX-CONF-GPX-UNREADABLE 與正式入口逐字相同（有測試）。
7. 依 DD-CONF-14 (1)，`python -m` 的入口給 `backend.ENTRY_ENV_FILE`（與 `app/main.py` 相同）；測試只給 `tmp_path` 的 `.env`。

## 9. Concerns

- **C-0（程序偏離，給 Orchestrator／acceptor）**：一次 Grep 呼叫以 repo 根目錄為 `path`、以 glob 限定兩個檔（`tests/app_support.py`、`src/moto_copilot/plan/__init__.py`），違反派工的「每一次搜尋都指定明確的路徑，不從 repo root 搜尋」。輸出只有那兩個檔的 4 行（`NetworkUsed`、`ANTHROPIC_CLIENTS`、`has_gpx_name`、`starts_like_path`）；沒有顯示 `data/` 或 `.env` 的任何內容或檔名。ripgrep 預設遵循 `.gitignore`，但我沒有查證它在這次呼叫中是否走訪過 `data/`（查證需要對 `data/` 操作，所以不做）。之後的搜尋都指定了明確路徑。
- **C-1（DA）**：DD-CONF-16 的 exit code 只列 0／2／3／4 的四種情形；`RefuelUnsupported`、`BreakBlocked`、`PlannerUnavailable`、`PreparationFailed` 沒有指定。實作的對應見第 8 節第 2 點，請確認或改定。
- **C-2（DA）**：DD-CONF-16「追問 → 印出題目」與 §6.0／AC(3)「標準輸出不含行程描述」之間：休息地點、方向、長度的題目（`TX_BREAK_PLACE_QUESTION`、`TX_Q_BDUR` 等）依 SPEC-PLN 引用行程描述中的片段（`source_text`）。實作照 AC(2) 逐字印出題目（`test_ac2_the_options_of_a_question_follow_it`），整段行程描述不會印出；AC(3) 的掃描只涵蓋不引用片段的題目。請裁定題目中的引用是否允許出現在標準輸出。
- **C-3（DA，低）**：第 8 節第 1 點為了不再開一次檔，讀了 CONF-5 後端的私有屬性 `ConfiguredBackend._staged`（`GpxHolder.get` 是公開的方法；後端沒有修改）。若要公開的取用方式，需要修改 `product/backend.py`（不在本 Ticket 的檔案列）；另一個做法是 CLI 再讀一次同一個路徑，但那會開檔兩次且可能讀到不同的內容。

## 10. NOT RUN／BLOCKED

- 真實的 Anthropic API、真實的設定檔、GPX 或騎乘資料：NOT RUN（派工禁止；沒有授權）。CLI 對真實資料的行為沒有驗證。
- E1 Lite、E2：與本 Ticket 無關，NOT RUN。
- Independent audit：尚未執行（由 Orchestrator 依 Bindings 第 3.7 節派 R1）。本 worklog 的驗證是 self-verification，不是 audit。

## 11. Commit

`git commit --only` 只含三個新檔：`src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py`、本 worklog；commit 的 hash 由派工者以 `git log -- docs/governance/records/worklog/issue-87.md` 取得（本檔在 commit 之前寫定）。沒有 push；沒有 stage `docs/review/ui-delta-review-20261120.zip` 或其他 session 的檔。

## 12. Targeted correction（cycle 1；DA `decision-20261204-issue87-qda.md`、`derivation-spec-conf.md` §22 CL-CONF-13～15）

- 派工：Run 7 事件 395（Orchestrator 的 targeted correction 訊息），HEAD `9744942`；工作期間 HEAD 由 Orchestrator 的 records commit 前進到 `8d7a150`（只改 records）。
- 角色與 binding：同一個 Executor subagent 的延續（context 曾被壓縮，以壓縮後的摘要與重讀的檔案續做）；環境宣告的模型照舊是 `claude-opus-5-5`，agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對。沒有派任何 bounded assignment 或其他 subagent。
- 修改的檔：只有 `src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py` 與本 worklog（本節追加；前面各節只改了表頭的狀態列）。`product/backend.py`、`plan/texts.py` 沒有修改。
- 依據的契約：CL-CONF-13（C-2 的修正）、CL-CONF-14（C-1 接受，不修改）、CL-CONF-15（C-3 附條件接受）；O-1 接受。C-0 由 Orchestrator 記錄，本節不再重述。

### 12.1 CL-CONF-13 的落實（`__main__.py`）

1. `TX_CLI_QUOTE_HIDDEN = "（這裡引用的行程描述不在命令列顯示）"`（逐字），加入 `__all__`（MAY）。
2. 允許清單：`_FIXED_QUESTIONS = (TX_Q_TRIP, TX_Q_DDUR, TX_Q_DINT)`、`_QUOTING_TEMPLATES`（`TX_BREAK_PLACE_QUESTION`、`TX_BREAK_DIRECTION_QUESTION`、`TX_BREAK_DIRECTION_QUESTION_TRIP_UNKNOWN`、`TX_Q_DIR_PLACE`、`TX_Q_BDUR`），全部自 `moto_copilot.plan.texts` 匯入，沒有字面值複本（有測試）。
3. 純函式 `_question_text(text) -> str | None`：等於三個固定題目之一 → 原樣；否則對每個引用樣板 `prefix, suffix = template.split("{source_text}")`（不是恰好兩段 → `ValueError`，由 `main` 的例外處理成為 `TX_CLI_PROGRAM`／exit 4），`len(text) > len(prefix) + len(suffix)` 且前綴、後綴相符者計入；恰好一個 → `template.format(source_text=TX_CLI_QUOTE_HIDDEN)`，否則 None。函式只比較前綴與後綴，不取出、不回傳、不保存引用。
4. `_questions`：先對每一題求出全部輸出行；任何一題是 None → 標準輸出不寫任何東西、標準錯誤 `TX_CLI_PROGRAM`、exit 4；全部允許 → 照原格式（`{n}. {文字}`、`   - {option}`）輸出、exit 3、不寫 JSON。選項原樣。
5. 模組說明中「the questions of a clarification」一段改寫為上述規則並引用 CL-CONF-13；用語照舊通過 DD-CONF-19、CL-CONF-8 的掃描（`test_the_module_texts_follow_the_wording_rules`，另加斷言說明含 `CL-CONF-13`；「validated」照舊只出現一次，在 has not been validated 中）。

### 12.2 CL-CONF-15 的落實

- `_held_bytes` 的 docstring 引用 CL-CONF-15；本體照舊是 `backend._staged.get(ref)`。holder 不給 `bytes` 時照舊 `TX_CLI_PROGRAM`／exit 4（行為不變，補上 T5）。
- T6（AST 固定）第一次執行時發現模組中另有一個底線屬性：`_UsageError.__init__` 裡的 `super().__init__(name)`（`attr == "__init__"`）。為了使「底線開頭的 `ast.Attribute` 恰好一個」依字面成立，`_UsageError` 改為不定義 `__init__`，參數名稱由 `error.args[0]` 取得（`args` 是公開屬性）；顯示的文字與 exit code 不變（`test_exit_2_for_arguments_dates_times_fuel_and_trip_type` 照舊通過）。這是在 `__main__.py` 內、契約之內的 HOW。

### 12.3 測試（`tests/test_product_cli.py`；55 → 66 個 test case）

| # | 測試 | 內容 |
| --- | --- | --- |
| T1 | `test_ac2_t1_the_quoted_trip_text_is_hidden_and_the_options_follow_their_question` | 取代原本的 `test_ac2_the_options_of_a_question_follow_it`（逐字引用的斷言改為遮蔽後的文字並併入 T1）。腳本化 UNDERSTAND：一筆休息 `place=None`、`duration_min=None`、`source_text="合成哨兵休息片段甲"`（在 `--text` 之中），`rest_policy="none"`、來回、`--turnaround-km=3.3`、`--json`：exit 3、標準錯誤為空、標準輸出逐行等於地點題（遮蔽）、`   - 折返點`、`   - 不安排這段休息`、長度題（遮蔽）；哨兵與 `--text` 全文不在標準輸出或標準錯誤；沒有 JSON；只呼叫 UNDERSTAND |
| T2 | `test_t2_the_quoting_templates_are_shown_with_the_fixed_text`、`test_t2_the_three_fixed_questions_are_shown_as_they_are`、`test_t2_any_other_question_is_refused`、`test_t2_two_matching_templates_are_refused`、`test_t2_the_templates_are_imported_and_never_copied_as_literals` | 五個樣板各恰好一個 `{source_text}`、以哨兵 `format` 後得到遮蔽文字且不含哨兵；CLI 的清單與 `plan.texts` 的物件相同；三個固定題目原樣；`TX_Q_START`、`TX_Q_ENTRY.format(road_name="合成公路")`、任意合成文字、空字串、哨兵本身、五個樣板的空引用（`prefix + suffix`）→ None；兩個樣板同時符合（以 monkeypatch 放入同一樣板兩次）→ None；模組的字串常數不含任何樣板的前綴 |
| T3 | `test_t3_one_refused_question_means_no_question_is_shown[...]`（兩個參數：不含 `TX_Q_BDUR`、不含 `TX_BREAK_PLACE_QUESTION`） | monkeypatch `_QUOTING_TEMPLATES` → `(4, "", "程式錯誤：這次規劃沒有完成。\n")`，沒有 JSON |
| T4 | `test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location`（擴充） | 「其他結束方式」加入 T1 的執行（exit 3 的斷言），`check_no_location` 以哨兵與 `--text` 全文為 extra；`check_wording` 照舊 |
| T5 | `test_t5_a_holder_that_gives_no_bytes_is_a_program_error[...]`（`None`、`"not bytes"`、`bytearray`） | monkeypatch `_held_bytes` → `(4, "", TX_CLI_PROGRAM 一行)`、`cli.steps() == []`、沒有 JSON |
| T6 | `test_t6_the_only_private_member_read_is_staged_in_held_bytes` | 全部 `ast.Attribute` 中底線開頭的恰好一個：`_staged`、`ast.Load`、位在 `_held_bytes` 的本體之內；`_held_bytes` 的 docstring 含 `CL-CONF-15` |

另外 `test_the_module_texts_follow_the_wording_rules` 的固定文字清單加入 `TX_CLI_QUOTE_HIDDEN`。

### 12.4 突變（方法同第 7.2 節：repo 外的暫存副本，只改副本的 `__main__.py`，執行副本的 `tests/test_product_cli.py`）

副本未突變的基準：`66 passed`。結果（全部被抓到）：

| # | 突變 | 失敗的測試（摘要） |
| --- | --- | --- |
| K1 | `_questions` 逐字輸出 `question["text"]` | T1、T4（AC(3) 掃描）、T3 |
| K2 | 允許清單對不認得的題目回傳原文 | T2（`any_other`、`two_matching`）、T3 |
| K3 | 逐題輸出、遇到被拒的題目才停止 | T3 |
| K4 | 取出的引用放回樣板（不是 `TX_CLI_QUOTE_HIDDEN`） | T1、T4、T2（`quoting_templates`） |
| K5 | `_held_bytes` 不是 `bytes` 時略過核對、照常規劃 | T5（3 個參數） |
| K6 | `backend._staged.get(backend._staged_ref)` | T6 |
| M1 | 忽略 `--turnaround-km` | 24 failed（AC(1) 各測試） |
| M2 | 只在表單忽略位置 | 6 failed |
| M3 | 把 GPX 路徑印到標準輸出 | 40 failed |
| M4 | 未就緒時在標準錯誤加上設定檔路徑 | 4 failed |
| M5 | 不核對總長 | `test_ac1_an_illegal_turnaround_position_is_the_form_error_exit_2` |
| M6 | 追問 exit 0 | AC(2) 兩個、T1、AC(3) 掃描 |
| M7 | `data_mode="live"` | `test_ac1_a_legal_turnaround_position_cuts_the_loop_there` |
| M8 | 例外文字印到標準錯誤 | AC(3) 掃描、`test_exit_4_for_an_exception_with_nothing_of_it_shown` |
| M9 | 顯示之前不再 `validate_plan_response` | `test_ac3_a_result_that_does_not_pass_validate_is_not_shown` |
| M10 | argparse 自己的訊息 | `test_exit_2_for_arguments_dates_times_fuel_and_trip_type` |
| M11 | 不印選項（錨點改為 `lines.append(f"   - {option}")`） | T1 |
| M12 | 第一個候選的 plan status | `test_the_plan_status_is_the_recommended_candidates` |
| M13 | 非數字的位置變成沒有位置 | `test_ac1_a_position_that_is_not_a_number_is_never_dropped` |
| M14 | 追問時也寫 JSON | AC(2)、T1、T3 |

### 12.5 O-1

DA 第 4.3 節：位置合法（`0 < m < 總長`）而 `rider_turnaround_index` 沒有可用軌跡點時，`routing.target_gpx` 同樣回傳 `turnaround_unconfirmed`，CLI 因此報 `turnaround_invalid`。在 `MIN_TOTAL_M = 1000`、終點距起點 ≤ 200 m 的條件下實際上不會發生；DA 接受現狀，本 correction 不修改、不另加測試。

### 12.6 驗證的實際輸出（PowerShell，repo 根目錄）

- `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_product_cli.py` → `66 passed in 32.23s`。
- 目標：`tests/test_product_cli.py tests/test_planner_pln5.py tests/test_product_components.py tests/test_product_backend.py tests/test_product_resolver.py` → `889 passed in 64.60s (0:01:04)`。
- 完整：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`17301 passed in 1167.80s (0:19:27)`**（執行後兩個程式檔的 SHA-256 與下列相同；HEAD 為 `8d7a150`，加上本 Ticket 未 commit 的修改）（在本節兩個程式檔的最終內容上執行；之後只追加了本 worklog）。含 `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`。
- `git diff --stat ff18db9 -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空的。
- `git diff --name-only ff18db9`（commit 之前）：本 Ticket 的兩個程式檔，加上 Orchestrator 只改 records 的檔（`docs/governance/records/` 下的 audit、decisions、run）；commit 之後加上本 worklog。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- 兩個程式檔是 LF（`git ls-files --eol`：`i/lf w/lf`；`test_lf_line_endings` 通過）。
- 修改後的 SHA-256：`src/moto_copilot/product/__main__.py` `06528044469351b4f54ca342cc635130892a001e51af129f8fc1eb30c206c321`；`tests/test_product_cli.py` `016c179aec5775f8e9b0c526846b21e31d1e8e106c9d93f95abd34f0f80ce32b`。

### 12.7 NOT RUN 與剩下的事

- 真實 API、真實設定檔、GPX 或騎乘資料：NOT RUN（沒有授權）。E1 Lite、E2：NOT RUN。
- Independent audit：尚未執行（Orchestrator 依 Bindings 第 3.7 節派 R1；DA 第 6 節列了 R1 的核對）。本節是 self-verification。
- Commit：`git commit --only` 只含本 Ticket 的三個檔，hash 由派工者以 `git log -- docs/governance/records/worklog/issue-87.md` 取得；沒有 push；沒有 stage `docs/review/ui-delta-review-20261120.zip`。

## 13. 結案（P8，R1 PASS 之後）

- R1 record：`docs/governance/records/audit/issue-87-c1-r1.md`，SHA-256 `278ded147eb66d2a75622ebbe87112fc6600e79e568ad39390a71c10f7335944`（本 Executor 以 `Get-FileHash` 核對相符；由 Orchestrator 在 `ffd2c24` commit，Run 7 事件 403）。審查的 subject：`e0e69d4`。
- **Verdict：PASS**；blocking 0、routing signal 0。第 12.2 節移除 `_UsageError.__init__` 的修改，R1 判定在 DA record §5.2 之內。
- **R1-87-01**（Low、non-blocking）：第 12 節的 targeted correction 改了表頭狀態列（第 9 行），worklog 的刪除行數因此是 1 而不是 0（DA record §5.1 的 append-only、§6 第 4 項）。§0～§11 的內容與證據沒有遺失。**Disposition：accept-as-is**（不修改，以免增加刪除行）。本節依此嚴格追加：表頭狀態列與前面各行都沒有修改，結案狀態寫在本節。
- R1 的 NOT VERIFIED 項目與補驗來源：
  - NV-1（git 範圍、`product/backend.py`／`plan/texts.py` 與 `ff18db9` 位元相同、凍結檔 diff 為空、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0）：派工者的 git 核對，記在 Run 7 事件 400。本 Executor 在 commit 之後也做了同樣的核對（第 12.6 節，與 commit 後的確認）。
  - NV-2（完整 pytest 與 `tests/test_app_*.py`）：派工者在乾淨 worktree `e0e69d4` 執行的完整套件 `fs87c` 仍在執行中，**pending dispatcher**，這裡不記結果。本 Executor 的完整套件結果（第 12.6 節，`17301 passed`）是 self-verification，不代替派工者的結果。
  - NV-3（R1 派工與 Executor 的執行期 binding 核對）：由派工者依 Bindings 第 3.3 節 (3)、第 3.6 節核對並記在 run record（`ffd2c24`，事件 403）。
  - NV-4（真實設定檔、真實 `.env`／Anthropic API、真實 GPX／騎乘資料下的 CLI 行為）：NOT VERIFIED，required authority = acceptor（RB-3、RB-4、RB-7；屬 W-LIVE-2 的範圍）。
- **結案狀態：DONE**。R1 PASS；沒有未解的 blocking finding；剩下的只有派工者的 `fs87c` 結果（pending dispatcher）。
- 剩下的事：關閉 GitHub Issue #87 與 push 屬 RB-1，保留給使用者；本 Executor 沒有操作 Issue、沒有 push。
- 本節的 commit 只含本檔（`git commit --only`）；hash 由派工者以 `git log -- docs/governance/records/worklog/issue-87.md` 取得。
- 本節的 git diff 顯示 1 行刪除：那一行是第 12.7 節的最後一行，內容不變，只補上 `e0e69d4` 遺漏的檔尾換行（`\ No newline at end of file`）。位元組層面是純追加：`e0e69d4` 的本檔 31972 bytes 是新檔的完整前綴（逐位元組比對為真）；`git diff --numstat --ignore-space-at-eol` 的刪除行數是 0。依 Orchestrator 的指示，這件事併入 R1-87-01 記錄，不另立項目。
