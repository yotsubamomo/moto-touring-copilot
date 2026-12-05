# Worklog — Issue #61（SRC-4）：預報快照與查詢（`src/moto_copilot/sources/forecast.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-4（GitHub Issue #61），SPEC-SRC v2 的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 12 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 161 是本次派工；Bindings m9 的並行度 2，與 SRC-7（#60）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（缺漏、超出涵蓋時是 UNKNOWN 的原因，不補值，判定 3.4 第 3 項）、**H-3**（判定 3.3 第 4 項：縣市層級不是規則 3 的鄉鎮預報、降雨機率門檻不是官方警特報）；依 SPEC-SRC §12.3 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `626c407` 完成，完整 pytest `13930 passed`：**DONE_WITH_CONCERNS**（第 10 節；C-1 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `776a851`；工作期間 SRC-7 的 Executor 與 Orchestrator 在同一 checkout 加了 commit（`0a184d8` SRC-7 的允許清單、`d99a137`、`7710d4a` record-only、`6420b13` SRC-7 的實作），實作 commit 的 parent 是 `6420b13`。工作期間 `git status --short` 曾有 SRC-7 未 commit 的檔（`src/moto_copilot/sources/cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`，之後由 `6420b13` commit）；commit 時只有未追蹤的 `worklog/issue-60.md`（SRC-7）與 `docs/review/ui-delta-review-20261120.zip`，都不 stage |
| 受審 subject | 實作 commit **`626c407`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #61。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show cc88e6f:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`（commit `cc88e6f`；`git diff --quiet cc88e6f HEAD` 成立，之後沒有變更） | `26b787a9473007493d32849bbb8e2ecd8b5de59eed3032eaed95ec28bdb48ccd` |
| 引用的 Spec 段落 | SPEC-001 7.13 第 2、4、5 項與 5.x 規則 3 的原因代碼順序（`docs/spec/SPEC-001-plan-schema.md`） | `8de283b6fba6810e9bacd69953f4fd1e458f36d5dc294f4d825e5da11fc38f46` |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md`（D-3、D-19；本 Ticket 沒有網路） | `9ed13aee2f734bf7bee07e45618e52c465739c2890385040d0343b42fba10e7c` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #61：SPEC-SRC §5.0＋§12.3 的 SRC-4 表＋引用行 | Body UTF-8 SHA-256 `23eec8c97bfd5d79d8723606ce4a02232f326ea5218c4b944369c9ddcb8fcae2`（派工與 run record 第 222 行所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入；C-9），以 SPEC-SRC §5.0、§12.3 的原文工作 |

適用於 SRC-4 的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；§11 的 CL-SRC-1～CL-SRC-12（特別是 CL-SRC-2：頂層 `success` 不是 `"true"` 是失敗；CL-SRC-9：原始回應是權威）；§12.1 的 E-1～E-3；§12.2 的 DD-SRC-5（`level`，縣市層級不得給規則 3）、DD-SRC-6（3 小時優先、12 小時其次，只讀降雨機率）、DD-SRC-9（允許集合由 SRC-7 加入）、DD-SRC-10（唯讀原始檔，只確認鍵名與值的格式）；§12.3 SRC-4 表的範圍 (1)～(4)、檔、AC(1)～(7)、依賴、H-4、H-3；§12.5 的配對（SRC-7 ∥ SRC-4）。

**派工的追加限制**：只新增或修改 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`、`tests/fixtures/sources/`（合成的回應）與本 worklog；只用合成資料與替身；沒有任何網路請求；不讀 `.env`；fixture 中沒有真實的地點、座標或預報值；DD-SRC-10 的兩個原始檔唯讀、只確認鍵名與值的格式，值不得進 repo、fixture、worklog 或回覆；突變的證據只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過（#56 的教訓）；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；不碰 SRC-7 的檔；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a38c3fdb03324f1d4`（`agent-a38c3fdb03324f1d4.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-4 (#61)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 116 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§12.3 SRC-4 表列出的檔）：

- `src/moto_copilot/sources/forecast.py`（620 行）：`parse_forecast`、`merge`、`pop_for`、`snapshot_to_json`、`snapshot_from_json`、`write_snapshot`、`read_snapshot`；型別 `ForecastPeriod`、`ForecastLocation`、`ForecastSource`、`ForecastSnapshot`、`PopResult`、`ForecastError`；常數 `DATASETS`、`LEVELS`、`STATUSES`、`FAILURE_REASONS`、`HIGH_POP_PCT`、`NOTE`、`SNAPSHOT_FORMAT`。只匯入標準函式庫（`json`、`re`、`dataclasses`、`datetime`、`pathlib`）與 `moto_copilot.contracts.freeze_manifest`（`parse_strict_json`、`rule_b_sha256`、`write_text_once`）。
- `tests/test_sources_forecast.py`（924 行，57 個測試函式，collect 為 **210 個測試**）。

**沒有新增 `tests/fixtures/sources/` 的檔**（D-61-12、C-1）：SRC-3 的既有測試 `tests/test_sources_road_events.py::test_the_fixture_files_are_hand_written_synthetic_scenarios` 斷言該資料夾恰有三個情境檔；第一次加了兩個合成回應檔時它失敗。本 Executor 不能修改那個測試（不在本 Ticket 的檔），所以把合成回應改成在測試檔內產生（`synthetic_reply`），並刪除那兩個檔；該資料夾與 `cc88e6f` 時相同。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`fuel.py`、`cwa.py`、`road_events.py`；SRC-7 的檔（`cwa.py`、`tests/test_sources_cwa.py`、`experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py`、`tests/test_sources_fuel_val2.py`、`worklog/issue-60.md`）；`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/`；其他既有測試與 fixture；`pyproject.toml`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**（§2、§12.3）：逐段天氣（W-CON-WX）、規則 3 的產品判定與 `EV-FORECAST` 的 Evidence（W-VAL-R3）、路段對應鄉鎮（W-RTE-TOWN）、鄉鎮層級資料集的代號（W-SRC-APIDOC、W-SRC-PROBE-2 之後以 CL 加入）、任何真實請求。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 全文；治理本文 §3.5、§3.7、§3.8 與 Implementation Profile §3～§5、§9；SPEC-SRC 全文（第 1～12 節，含 CL-SRC-1～12、v2）；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；SPEC-001 7.13 與第 5 節規則 3 的原因代碼；worklog `issue-55.md`（格式）與 `issue-56.md`、`issue-57.md`、audit `issue-55-c1-r1.md`、`issue-56-c1-r1.md`、`issue-56-c2-r2.md`、`issue-57-c1-r1.md` 的相關段落（`tmp_path` 的教訓、突變的做法）；探測的摘要 `experiments/cwa_probe/results/probe-20261128.json`、`probe-20261128-2.json`（追蹤中的結構摘要）；原始碼（唯讀）：`sources/road_events.py`、`sources/cwa.py` 的說明、`contracts/freeze_manifest.py` 的 `parse_strict_json`、`rule_b_sha256`、`write_text_once`、`code_fingerprint`；`planner/types.py` 的 `Rule3Input`；`tests/test_sources_road_events.py`、`tests/test_sources_fuel_val2.py` 第 1370～1390 行；run record 第 161 列與第 221～224 行。
2. **DD-SRC-10 的鍵名確認**（唯讀，第 8.1 節）：以 scratchpad 的腳本讀 `../cwa-probe-raw/run1/01-F-D0047-089.json` 與 `02-F-D0047-091.json`，只輸出鍵名、型別與值的「形狀」（數字換成 `D`）與計數，不輸出任何值。
3. 撰寫 `forecast.py`（第 6、7 節）與 `tests/test_sources_forecast.py`；第一次執行有 2 處測試本身的錯誤（第 8.2 節）。
4. Self-verification（第 8 節）：新測試、46 個突變（在 scratchpad 的複本上）、AST 與執行期的替身、`tmp_path` 在 repo 之內的執行、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作與測試）`626c407`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_sources_forecast.py`。合成回應：`synthetic_reply(3)`（`RAW3`）與 `synthetic_reply(12)`（`RAW12`），兩個虛構地點 `測試縣甲`（`99000001`）、`測試縣乙`（`99000002`），日期在 2031 年，數值都是虛構的；其餘案例以 `reply_doc`／`location`／`series` 在測試中組成。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合成的 3 小時回應被正確解析 | `test_ac1_the_synthetic_3_hour_reply_is_parsed`（`level = county`、`for_rule3 = False`；`sources` 恰為 (`F-D0047-089`, `fetched_at`, 原始位元組的 SHA-256)；兩個地點的代碼、名稱、8 個時段的起訖與值；`hours = 3`） | PASS |
| (1) | 合成的 12 小時回應被正確解析；`-` 與空白是 `None` | `test_ac1_the_synthetic_12_hour_reply_is_parsed_and_dash_and_blank_are_none` | PASS |
| (1) | 時點的元素被忽略 | `test_ac1_time_point_and_other_elements_are_ignored`（`溫度` 的 `DataTime` 與 `ElementValue` 是壞的內容仍可解析；`天氣現象` 的 3 小時時段值不出現在快照中）；`test_ac1_only_the_datasets_own_element_is_read`（3 小時的回應以 12 小時的資料集讀取是 `structure`） | PASS |
| (1) | 值不是 0～100 的整數記為 `None` | `test_ac1_values_that_are_not_an_integer_from_0_to_100_are_none[28]`（`"0"`、`"7"`、`"69"`、`"70"`、`"100"`、JSON 整數 0、55、100 → 整數；`""`、`" "`、`"-"`、`"101"`、`"-1"`、`"05"`、`"5.0"`、`"50%"`、全形數字、前後空白、`null`、`true`、`false`、`50.0`、101、-1、文字、`[]`、`{}` → `None`） | PASS |
| (1) 補充 | 不需要的鍵被忽略；多個地點群組；未排序的時段；沒有時段的地點 | `test_ac1_keys_that_are_not_needed_are_ignored`、`test_ac1_several_location_groups_and_unsorted_periods`、`test_ac1_a_location_without_periods_is_kept_and_covers_nothing` | PASS |
| (2) | `success` 不是 `"true"` 是明確的失敗 | `test_ac2_success_that_is_not_the_string_true_is_a_failure[12]`（`"false"`、大小寫變體、前後空白、JSON `true`、1、`null`、缺少、`[]`、物件）；`test_ac2_success_false_without_records_is_unsuccessful` | PASS |
| (2) | 結構缺鍵或不合是明確的失敗，不回傳部分的資料 | `test_ac2_a_missing_key_or_a_wrong_structure_is_a_failure_without_partial_data[50]`（每一個需要的鍵缺少或型別不對；`Locations`／`Location` 空；名稱空白或含控制字元；代碼不是數字；沒有降雨機率元素、有兩個；`DataTime` 取代 `StartTime`；時間沒有 offset、UTC、`Z`、只有日期、空格、不存在的日期；時段長度 2 小時與 12 小時、結束早於開始；`ElementValue` 空、兩筆、不是物件、沒有 `ProbabilityOfPrecipitation`；重疊與重複的時段；重複的代碼，含在另一個群組）；`test_ac2_a_top_level_that_is_not_an_object_is_structure[5]` | PASS |
| (2) | 重複的鍵、非 UTF-8 是明確的失敗 | `test_ac2_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures[11]`（兩種重複的鍵、BOM、UTF-16、NaN、`1e999`、不是 UTF-8、Big5、空的、文字、不完整）→ `not_json` | PASS |
| (2) 補充 | 資料集代號不在封閉對照中；參數的型別 | `test_ac2_a_dataset_outside_the_closed_table_is_a_failure[5]`（含 `A-B0062-001`）→ `unknown_dataset`；`test_ac2_arguments_of_the_wrong_type_are_refused[6]`（`str`、`bytearray`、`None`、沒有時區、UTC、字串的 `fetched_at`）；`test_ac2_the_reasons_are_closed_and_every_failure_is_forecast_unavailable` | PASS |
| (2) H-4 | 每一個失敗都是 `ForecastError`，`status = FORECAST_UNAVAILABLE`，訊息是固定文字、沒有 chained exception、不含輸入中的標記 | `assert_failure`（上列每一個失敗案例都經過它：`reason`、`status`、`str` 等於固定文字、`__cause__` 與 `__context__` 都是 None、traceback 與 `repr` 不含 `MARK-SRC4-ZQ`） | PASS |
| (3) | 合併的邊界：3 小時的涵蓋結束之後才用 12 小時的時段 | `test_ac3_the_12_hour_periods_are_used_only_after_the_3_hour_coverage_ends`（對齊的情形：8 個 3 小時＋第 3 個起的 4 個 12 小時；邊界的時刻 `h(24)` 用 12 小時的時段，不用已結束的 3 小時）；`test_ac3_a_12_hour_period_overlapping_the_3_hour_coverage_is_dropped_whole`（不對齊：重疊的 12 小時時段整個丟掉，不裁切；留下的空隙是 `OUT_OF_COVERAGE`）；`test_ac3_12_hour_periods_before_the_3_hour_coverage_are_kept`；`test_ac3_locations_in_only_one_snapshot_keep_their_periods`；`test_ac3_a_location_without_3_hour_periods_takes_all_12_hour_periods` | PASS |
| (3) 補充 | 不合的輸入被拒絕；合併的不變條件 | `test_ac3_merge_refuses_snapshots_that_do_not_fit`（順序顛倒、兩個 3 小時、兩個 12 小時、已合併的、型別、同一代碼兩個名稱）；`test_ac3_a_merged_snapshot_with_an_overlapping_12_hour_period_cannot_be_made` | PASS |
| (4) | `pop_for` 的每一種狀態各有案例 | `OK`：`test_ac4_ok_inside_one_period`；窗跨過兩個時段：`test_ac4_a_window_across_two_periods_takes_the_highest`；多個地點取最高：`test_ac4_several_locations_take_the_highest`；跨過涵蓋的終點：`test_ac4_across_the_end_of_coverage_without_a_high_value_is_out_of_coverage`（含恰好結束在涵蓋終點的窗）與 `…_with_a_high_value_returns_it`；涵蓋中的空隙：`test_ac4_a_gap_inside_the_coverage_is_out_of_coverage`；空白值：`test_ac4_a_blank_value_is_forecast_unavailable` 與 `…_with_a_high_value_elsewhere_returns_the_high_value`；地點不在快照中：`test_ac4_a_location_not_in_the_snapshot_is_area_unmapped`；原因的順序：`test_ac4_the_order_of_reasons_is_unavailable_then_coverage_then_unmapped`；門檻 69／70：`test_ac4_the_threshold_is_70`；時段邊界：`test_ac4_window_ends_on_period_boundaries`；其他 offset 的窗：`test_ac4_windows_in_other_offsets_are_compared_as_instants`；參數：`test_ac4_wrong_arguments_are_refused[9]`；`test_ac4_pop_result_checks_its_fields` | PASS |
| (5) | `level = county` 的快照可以被讀取與查詢，但模組說明與型別清楚標示它不是規則 3 的鄉鎮預報 | `test_ac5_a_county_snapshot_can_be_read_and_queried_but_is_not_for_rule_3`（解析、查詢、寫出、讀回、再查詢；`for_rule3 = False`）；`test_ac5_every_known_dataset_is_county_and_township_cannot_be_claimed`（`DATASETS` 只有 `county`；建構 `township` 的快照與改寫檔中的 `level` 都被拒絕）；`test_ac5_the_module_and_the_type_say_a_county_snapshot_is_not_rule_3s_township_forecast`（模組說明、`ForecastSnapshot` 的說明、`for_rule3` 的說明、`NOTE`） | PASS |
| 範圍 (4) | 快照的序列化與讀取（嚴格 JSON；`snapshot_at`、`dataset_id`、`level`、原始回應的 SHA-256） | `test_file_round_trip_of_one_and_of_two_sources`；`test_file_the_text_is_deterministic_and_has_the_closed_keys`；`test_file_a_snapshot_text_that_breaks_the_format_is_refused[33]`；`test_file_a_merged_snapshot_with_an_overlapping_period_is_refused`；`test_file_bytes_that_are_not_strict_json_are_refused[4]`；`test_file_wrong_argument_types`；`test_file_write_creates_only_the_given_file_and_never_overwrites`；`test_types_check_their_fields` | PASS |
| (6) | 不讀環境變數、不連網、不寫檔（除了呼叫者指定的快照輸出） | `test_ac6_ast_the_module_imports_only_the_allowed_modules`（匯入恰為 7 個）；`test_ac6_ast_no_environment_file_log_network_or_print_access`（沒有 `os`、`environ`、`getenv`、`open`、`print`、`logging`、`sys`、`io`、`socket`、`http`、`urllib`、`ssl`、`subprocess`、`write_text`、`write_bytes`、`mkdir` 等名稱；檔案操作只有 `read_bytes` 與 `write_text_once`）；`test_ac6_runtime_parse_merge_query_and_text_touch_no_environment_and_no_file`（替身生效期間的 `os.environ`、`os.getenv`、`os.open`、`os.stat` 等、`open`、`io.open`、`Path` 的讀寫：紀錄是空的）；`test_ac6_the_spy_detects_access`；`test_ac6_the_network_guard_is_in_effect`（autouse `no_network`）；`test_ac6_there_is_no_endpoint_key_or_client_parameter`；寫檔只寫指定的路徑、不覆寫：`test_file_write_creates_only_the_given_file_and_never_overwrites` | PASS |
| (7) | 用語：不把降雨機率寫成官方警特報 | `test_ac7_the_rain_probability_rule_is_not_called_an_official_warning`（模組中每一處「警特報」都是「不是官方警特報」，每一處 `official` 都是 `not an official`；降雨機率是時段的數值，不是抵達那一刻的預報）；`test_ac7_the_test_data_is_marked_synthetic`（合成回應標示 SYNTHETIC、代碼都以 `99` 開頭、沒有座標鍵） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `parse_forecast(response_bytes, *, dataset_id, fetched_at) -> ForecastSnapshot` | 一個回應（`CwaResponse.raw`）→ 一個來源的快照；失敗是 `ForecastError`（`unknown_dataset`、`not_json`、`unsuccessful`、`structure`），不回傳部分的資料；參數型別不對是 TypeError |
| `merge(short, long) -> ForecastSnapshot` | DD-SRC-6；兩個來源，`short`（3 小時）在前 |
| `pop_for(snapshot, geocodes, window_start, window_end) -> PopResult` | SPEC-001 7.13 第 2、4、5 項 |
| `PopResult(pop_max, status, periods)` | `status` ∈ `OK`、`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED`；`OK` 時 `pop_max` 是 0～100 的整數，其他是 `None`；`periods` 是與窗重疊的 `(geocode, ForecastPeriod)` |
| `ForecastSnapshot(level, sources, locations)`、`.for_rule3`、`.location(geocode)` | `for_rule3` 只有 `township` 才是 True（DD-SRC-5） |
| `ForecastSource(dataset_id, snapshot_at, sha256)`、`.level`、`.element`、`.hours` | 由 `DATASETS` 決定 |
| `ForecastLocation(geocode, name, periods)`、`ForecastPeriod(start, end, pop, dataset_id)`、`.hours` | 時段依時間排序、不重疊，長度等於其資料集的時段長度 |
| `ForecastError(reason)`、`.reason`、`.status` | `status` 一律 `FORECAST_UNAVAILABLE`（CL-SRC-2 的「UNKNOWN 的對應原因」） |
| `snapshot_to_json`、`snapshot_from_json`、`write_snapshot`、`read_snapshot` | 格式 `moto-forecast-snapshot/1`：`format`、`note`、`level`、`sources[]`（`dataset_id`、`element`、`resolution_h`、`snapshot_at`、`sha256`）、`locations[]`（`geocode`、`name`、`periods[]`：`start`、`end`、`hours`、`pop`、`dataset_id`）；排序的鍵、LF；讀取時以全部型別檢查與 `DATASETS` 核對；寫出只建立新檔 |
| `DATASETS` | `F-D0047-089` →（`county`，`3小時降雨機率`，3）；`F-D0047-091` →（`county`，`12小時降雨機率`，12） |
| `HIGH_POP_PCT`（70）、`NOTE` | 規則 3 自訂的門檻；`NOTE` 寫明不是官方警特報、縣市層級不是規則 3 的鄉鎮預報 |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-61-1 | **鍵名與元素名稱的常數**：`ProbabilityOfPrecipitation`（值的鍵）、`3小時降雨機率`、`12小時降雨機率`（元素名稱）；時段的鍵 `StartTime`／`EndTime`，時間格式 `YYYY-MM-DDThh:mm:ss+08:00`；值是字串 | DD-SRC-10 的唯讀確認（第 8.1 節）；E-1 記為 NOT VERIFIED 的「降雨機率的值鍵名」由此確認 |
| D-61-2 | **失敗以 `ForecastError` 表示**（ValueError 的子類），`reason` 是封閉的四個；`status` 一律 `FORECAST_UNAVAILABLE`（規則 3 的 `SOURCE_ERROR`）。`success` **缺少**也是 `unsuccessful`；頂層不是物件是 `structure` | §12.3 的簽章回傳 `ForecastSnapshot`，所以失敗用例外；CL-SRC-2「不是 `"true"`」包含缺少（fail closed） |
| D-61-3 | **值的寫法**：字串只接受 `0`、`1`～`99`（不帶前導零）與 `100`；JSON 整數 0～100（不含 bool）也接受；其他一律 `None`，含 `"05"` 這類前導零（C-6） | §12.3「值不是 0～100 的整數（含空白、`-`）記為 `null`」；觀察到的形狀只有一位與兩位數字及 `-`；不猜測（fail closed） |
| D-61-4 | **結構的嚴格度**：需要的鍵一律檢查型別；不需要的鍵忽略（例如 `Latitude`、`Longitude`、`DatasetDescription`）；`ElementValue` 恰為一筆；時段長度必須等於資料集的時段長度；時段重疊或重複、同一地點兩個降雨機率元素、代碼重複、完全沒有地點都是 `structure`；沒有時段的地點保留（查詢時是 `OUT_OF_COVERAGE`） | AC(2)「結構缺鍵……明確的失敗，不回傳部分的資料」；長度與重疊的不合表示資料不是預期的結構，不能確定取最高值的意義 |
| D-61-5 | **時間只接受 `+08:00`** 的 `YYYY-MM-DDThh:mm:ss+08:00`（`Z`、UTC、沒有 offset 都拒絕）；`fetched_at` 必須是 `+08:00` 的 datetime（`CwaResponse.fetched_at` 即如此） | 觀察到的格式全部是 `+08:00`（第 8.1 節）；不同的寫法是結構的改變，fail closed |
| D-61-6 | **合併**：同一地點，3 小時資料的涵蓋＝第一個時段的開始到最後一個時段的結束；12 小時的時段只要與它有任何重疊就**整個丟掉**，不裁切；涵蓋之外（之後或之前）的 12 小時時段保留；只在其中一個快照的地點保留自己的時段；丟掉後留下的空隙不補，是 `OUT_OF_COVERAGE`（C-2） | DD-SRC-6「3 小時的資料集涵蓋的時間以它的時段為準，之外以 12 小時……時段重疊時以 3 小時者為準」；AC(3)「3 小時的涵蓋結束之後才用 12 小時的時段」；SPEC-001 7.13 第 4、6 項要保留時段真正的起訖與長度，所以不裁切 |
| D-61-7 | **區間的語意**：窗是閉區間 [`window_start`, `window_end`]（SPEC-001 4.8 的 [`arrival_typ`, `arrival_safe`]），時段是半開區間 [開始, 結束)。所以窗結束於某時段的開始時，該時段被採用；窗開始於某時段的結束時，該時段不採用；窗恰好結束在涵蓋的終點時，終點那一刻沒有時段，是 `OUT_OF_COVERAGE`（C-3） | 相鄰的時段共用端點；半開區間使每一刻只屬於一個時段；閉區間的窗照 SPEC-001 的寫法 |
| D-61-8 | **狀態**：有值且無缺漏時是 `OK`；有 ≥70 的值時一律回傳最高值與 `OK`（不論其他地點或時段的缺漏）；否則依 `FORECAST_UNAVAILABLE` → `OUT_OF_COVERAGE` → `AREA_UNMAPPED` 的順序取第一個，`pop_max` 是 `None`（C-4、C-5） | §12.3 (3)「有 ≥70 時照常回傳（FAIL 優先由 W-VAL-R3 依規則 3 判定）」；SPEC-001 7.13 第 3、5 項；順序是 SPEC-001 第 5 節規則 3 的 `reason_code` 的固定順序（`R3_ETA_UNKNOWN` 之後）。正常狀態的名稱 `OK` 是本 Executor 取的 |
| D-61-9 | **`PopResult.periods`** 是所列地點中與窗重疊的每一個 `(geocode, ForecastPeriod)`，不論狀態（`None` 的結果也列出看過的時段） | 追溯（SPEC-001 7.13 第 4 項的 `forecast_period_start`／`end`、`forecast_resolution_h` 由此可得）；§12.3 只列出三個欄位，沒有規定內容 |
| D-61-10 | **快照檔**：格式 `moto-forecast-snapshot/1`，含固定的 `note`（不是官方警特報、時段的數值、縣市層級不是規則 3 的鄉鎮預報）；讀取時每一個鍵集合恰好、每一個值經型別檢查，`dataset_id`／`element`／`resolution_h`／`level` 必須與 `DATASETS` 一致，所以改寫檔中的 `level` 不能把縣市快照變成 `township` | §12.3 (4)；DD-SRC-5；H-3 |
| D-61-11 | **`township` 現在不可達**：`DATASETS` 只有兩個縣市層級的代號；鄉鎮層級的代號由 W-SRC-PROBE-2 之後的 CL 加入。代碼的語法暫定為 1～32 位數字（鄉鎮代碼的格式 NOT VERIFIED，C-7） | §12.3 (1)「鄉鎮層級的代號在 W-SRC-PROBE-2 之後以 CL 加入」 |
| D-61-12 | **合成回應放在測試檔內**，不放 `tests/fixtures/sources/`（C-1） | SRC-3 的既有測試固定了該資料夾的檔案清單；§12.3 列出的 fixtures 是允許，不是必要；不修改其他 Ticket 的測試 |
| D-61-13 | **`geocodes` 必須是非空、不重複的 str tuple**（list 拒絕，與 `cwa.py` 的做法相同）；窗的兩端必須是 aware datetime，`window_start <= window_end`，可以相等（一個時刻） | 呼叫者的錯誤明確拒絕，不猜測 |
| D-61-14 | **快照不含 `simulated` 的標記與 `EV-FORECAST` 的 Evidence**；不保存 `Latitude`／`Longitude` | §12.3 沒有要求；Evidence 屬 W-VAL-R3／W-CON-WX；座標不需要（只以代碼查詢），不保存可避免把位置帶進快照（C-8） |
| D-61-15 | **例外不帶 chained exception**：失敗在 `except` 區塊之外拋出（與 `road_events.py` 相同）；訊息是每個原因固定的文字 | H-4；不讓回應的內容經由例外外洩 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 DD-SRC-10 的唯讀確認（不複製任何值）

- 腳本 `…/scratchpad/src61/shape.py`、`shape2.py`（scratchpad，不進 git），以 `.venv/Scripts/python.exe -I` 執行，原始檔的路徑以參數傳入；兩個檔都只讀，沒有修改、複製或移動。輸出只有鍵名、型別、計數與值的形狀（數字換成 `D`），沒有任何值、地名或座標。
- 確認的事實（格式，不是值）：兩個檔的頂層鍵恰為 `records`、`result`、`success`，`success` 是字串且等於 `"true"`；`records.Locations` 一個群組；每個地點的鍵恰為 `Geocode`、`Latitude`、`LocationName`、`Longitude`、`WeatherElement`，`Geocode` 是 8 位數字的字串，22 個代碼不重複；元素的鍵恰為 `ElementName`、`Time`；降雨機率的元素每個地點恰一個，名稱是 `3小時降雨機率`（`F-D0047-089`）與 `12小時降雨機率`（`F-D0047-091`）；其 `Time[]` 的鍵恰為 `StartTime`、`EndTime`、`ElementValue`，時間的形狀全部是 `DDDD-DD-DDTDD:DD:DD+08:00`；`ElementValue` 全部恰一筆，鍵恰為 `ProbabilityOfPrecipitation`，值是字串；值的形狀：`F-D0047-089` 只有一位與兩位數字，`F-D0047-091` 另有 `-`；數字都在 0～100；每個地點的時段依時間排序、首尾相接、沒有重複的開始時間。時點的元素（`DataTime`）的鍵也確認了，它們不被讀取。

### 8.2 新測試與突變

- `tests/test_sources_forecast.py`：**`210 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) 一個原因順序的案例選錯了窗（該窗內有 80 的時段，結果正確地是 `OK`），改用另一組地點；(b) 執行期的替身沒有正確退出 `monkeypatch.context()`，使 pytest 結束時自己的 `os.stat` 被擋下，修正為保存 context manager 本身；(c) AST 檢查的 `environ` 字串比對誤中說明中的 environment，改為字詞邊界。另：第一次的合成回應放在 `tests/fixtures/sources/`，使 SRC-3 的測試失敗，改放在測試檔內（D-61-12）。實作沒有因此修改。
- **`tmp_path` 的位置**：以 `--basetemp` 指到 repo 之內（`tests/.basetemp-src61`，執行後刪除）執行本測試檔：`210 passed`；預設的位置（repo 之外）也是 `210 passed`。本測試不比較路徑與 repo 的關係，寫檔只用 `tmp_path`。
- **突變**（確認測試會抓到違反）：`…/scratchpad/src61/mut/mutate.py`（SHA-256 `c27bcf29f89c390706ef24ddaf7e058dc40cda3e5ce698324dad3ffa16fe9c3a`）把 `src/`、`pyproject.toml`、本測試檔與 `tests/fixtures/sources/` 複製到 scratchpad（`…/src61/mut/work/`），只在**複本**的 `forecast.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_sources_forecast.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** 未突變的複本 `210 passed`；結束時複本與主 checkout 的 `forecast.py` SHA-256 相同（`56f38684a400099513e9a693f70ede7c680aa50a03e0e014d4522fd5f4fc031d`）。
- 結果：**46 個突變全部被抓到**（H-4 36 個、H-3 10 個）。第一輪 H4-23（涵蓋的終點改為包含）沒有被抓到：既有案例的窗沒有恰好結束在涵蓋的終點；新增「窗恰好結束在涵蓋終點是 `OUT_OF_COVERAGE`」與「早一點結束是 `OK`」兩個斷言後重跑，46 個全部被抓到。證據：`…/scratchpad/src61/mut/mutation-results.json`（SHA-256 `524d6c6f869ffdf6872775aab75cf36bff418819e9c9779d025719187970fdf6`）。這些檔不進 git。

| # | 突變（H-4） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H4-01 | 不檢查 `success` | H4-19 | 門檻改為 71 |
| H4-02 | `success` 接受 JSON `true` | H4-20 | 門檻改為嚴格大於 |
| H4-03 | 回應改用寬鬆的 JSON（接受重複的鍵） | H4-21 | 有高值時不優先回傳 |
| H4-04 | 不合格的值記為 0 | H4-22 | 原因的順序顛倒 |
| H4-05 | 超出 0～100 的整數保留 | H4-23 | 涵蓋的終點改為包含 |
| H4-06 | 值的寫法放寬為任意位數 | H4-24 | 忽略涵蓋中的空隙 |
| H4-07 | 壞的地點被略過（部分的資料） | H4-25 | 窗的終點改為不含 |
| H4-08 | 缺少降雨機率元素時給空的地點 | H4-26 | 時段的終點改為包含 |
| H4-09 | 不檢查時段長度 | H4-27 | 缺漏時預設為 0 |
| H4-10 | 接受重疊的時段 | H4-28 | 快照檔改用寬鬆的 JSON |
| H4-11 | 解析時接受重複的代碼 | H4-29 | 型別不檢查值的範圍 |
| H4-12 | `fetched_at` 接受任何 offset | H4-30 | 失敗的 `status` 不是 `FORECAST_UNAVAILABLE` |
| H4-13 | 合併保留重疊的 12 小時時段 | H4-31 | 讀取時不核對 `hours` |
| H4-14 | 合併丟掉全部 12 小時時段 | H4-32 | 未知的資料集記為 `structure` |
| H4-15 | 合併只保留結束在涵蓋之後的時段 | H4-33 | 在 `except` 中拋出（chained） |
| H4-16 | 忽略不在快照中的地點 | H4-34 | 寫出時覆寫既有的檔 |
| H4-17 | 忽略超出涵蓋 | H4-35 | 訊息帶出輸入的內容 |
| H4-18 | 忽略空白值 | H4-36 | 接受空的 `Locations` |

| # | 突變（H-3） | # | 突變（H-3） |
| --- | --- | --- | --- |
| H3-01 | 3 小時的資料集標成 `township` | H3-06 | 不核對快照的 `level` 與來源 |
| H3-02 | `for_rule3` 一律 True | H3-07 | 讀取時不核對 `note` |
| H3-03 | `note` 把規則寫成官方警特報 | H3-08 | 模組說明刪掉「NOT the township forecast」 |
| H3-04 | 模組說明把門檻寫成官方警告 | H3-09 | 接受來源以外的資料集的時段 |
| H3-05 | `note` 刪掉縣市層級的說明 | H3-10 | `note` 把降雨機率寫成抵達那一刻的預報 |

### 8.3 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout；第一次在 HEAD `7710d4a` 加本 Ticket 未 commit 的檔，commit 之後在 HEAD `75f1b79`（含 `626c407`）重做，結果相同）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`sources/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

`sources/` 屬 E2 的 EF-6，依 DD-SRC-2 在第二階段進入 E2 的凍結清單；本 Ticket 不處理。

### 8.4 主 checkout 的 pytest

- **受審 subject 的執行（權威）**：主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28 11:54:35 開始、12:04:16 結束（+08:00），開始時 HEAD 是 `626c407`，`git diff --quiet HEAD -- src tests experiments` 成立（工作目錄中只有未追蹤的本 worklog 與 zip）。執行期間其他 session 加了 `a97305a`～`75f1b79` 七個 commit，`git diff --name-only 626c407 75f1b79` 只有 `docs/governance/records/` 下的檔（record-only），不影響受測的程式。
- 結果：**`13930 passed in 578.42s (0:09:38)`**，exit 0；輸出中 failed、error、skipped、xfail 的計數都是 0。輸出檔 `…/scratchpad/src61/full-pytest-2.txt`（SHA-256 `99a29fa7d3cc3c663fadf2d198d6b51d9a9a2e49772890ada7e5a3162bfbcd11`，不進 git）。
- 之前的一次（commit 之前）：11:46:18 開始，HEAD `7710d4a` 加本 Ticket 未 commit 的兩個檔與 SRC-7 未 commit 的四個檔：`13930 passed in 466.52s (0:07:46)`，exit 0（`…/scratchpad/src61/full-pytest.txt`，SHA-256 `99335f3cfa3d976023933dbcc257ffe66d4ed8baa850d1fa70efd16130902150`）。SRC-7 在這次執行快結束時（11:53:55）commit 了 `6420b13`，工作目錄中的 SRC-7 檔在執行期間是否有變動無法確認，所以在 `626c407` 上重跑，以上一項為準。
- CL-SRC-1 的 `sources/` 檔案集合測試與 SRC-3 的 fixture 清單測試都通過（`forecast.py` 已在 SRC-7 的允許集合中；本 Ticket 沒有在 `tests/fixtures/sources/` 加檔）。
- 沒有新增 xfail／skip；既有測試沒有修改。
- 執行方式：兩次都以前景指令啟動，180 秒後 harness 自動轉為背景，等待其完成通知後取得結果（C-10）。

### 8.5 範圍

- `git diff --name-only 6420b13 626c407`：只有 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`，都是 §12.3 列出的檔；本 worklog 在之後的 record-only commit。
- CL-SRC-1／DD-SRC-9 的允許集合：SRC-7 的 `0a184d8` 已把 `forecast.py` 加入（`git log --oneline -- tests/test_sources_fuel_val2.py` 的最新一筆）；本 Executor 沒有修改該測試。`sources/__init__.py` 沒有匯入新模組（DD-SRC-2），該測試的前四個斷言照常通過。
- 不得修改的位置：本 Executor 沒有改動。SRC-7 的檔不是本 Ticket 的，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf`）。

### 8.6 H-4、H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-4（缺漏、失敗、超出涵蓋時是 UNKNOWN 的原因，不補值）**
- 解析的每一條失敗路徑（`success`、嚴格 JSON、結構、未知的資料集）都是 `ForecastError`，`status = FORECAST_UNAVAILABLE`，不回傳部分的快照（AC(2) 的 84 個失敗案例：`unsuccessful` 13、`structure` 55、`not_json` 11、`unknown_dataset` 5；H4-01～H4-11、H4-30、H4-32、H4-33、H4-36）。
- 不合格的值是 `None`，不是 0 或其他預設值（AC(1) 的 28 個案例；H4-04～H4-06）；`None` 的時段在查詢時是 `FORECAST_UNAVAILABLE`（H4-18、H4-27）。
- 超出涵蓋、涵蓋中的空隙、恰好結束在涵蓋終點的窗都是 `OUT_OF_COVERAGE`；不在快照中的地點是 `AREA_UNMAPPED`；三者都不回傳值（H4-16、H4-17、H4-23、H4-24）。合併丟掉重疊的時段後留下的空隙不補（H4-13～H4-15）。
- 本模組不產生規則 3 的 PASS／FAIL；`OK` 只表示有值。有 ≥70 時回傳最高值是 SPEC-001 的 FAIL 優先，判定由 W-VAL-R3 進行（H4-19～H4-22）。

**H-3（判定 3.3 第 4 項：降雨機率門檻與官方警特報、模擬與真實資料的標示）**
- 縣市層級：`DATASETS` 只有 `county`；`for_rule3` 只有 `township` 是 True；模組說明、型別說明與快照的 `note` 寫明縣市層級不是規則 3 的鄉鎮預報；檔案中的 `level` 不能被改寫（H3-01、H3-02、H3-05、H3-06、H3-08）。
- 用語：模組中「警特報」只以「不是官方警特報」出現，`official` 只以 `not an official` 出現；降雨機率寫成整個預報時段的數值，不是抵達那一刻的預報（H3-03、H3-04、H3-07、H3-10）。
- 合成資料：測試的回應全部是虛構的（地點 `測試縣甲` 等、代碼 `99xxxxxx`、2031 年、數值），標示 SYNTHETIC，沒有座標；沒有寫成氣象署的資料或任何實驗結果。DD-SRC-10 的原始檔的值沒有進入 repo、測試、本 worklog 或回覆（第 8.1 節）。
- 沒有新的「已執行」「通過」的陳述涉及實驗或技術檢查；本 worklog 的 PASS 只指本 Ticket 的合成測試。

### 8.7 私有資料、憑證與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；模組沒有網路的匯入。沒有呼叫 GitHub。
- 沒有憑證：模組不接觸授權碼（只處理已取得的位元組）；測試沒有任何金鑰字串。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **`tests/fixtures/sources/` 的檔案清單被 SRC-3 的測試固定。** `tests/test_sources_road_events.py::test_the_fixture_files_are_hand_written_synthetic_scenarios` 斷言該資料夾恰為三個情境檔；§12.3 的 SRC-4、SRC-5、SRC-6 都把 `tests/fixtures/sources/` 列為可新增的檔，但新增任何檔都使該測試失敗，而那個測試不在這些 Ticket 的檔中。SRC-4 以在測試檔內產生合成回應避開（D-61-12，結果不受影響）。**SRC-5、SRC-6 會遇到同一衝突**：是否以 CL 允許修改該斷言（例如只核對 `road-events-*.json`），或要求它們同樣把合成資料放在測試檔內？ | **Design Authority**（SRC-5、SRC-6 的派工之前） |
| C-2 | **合併的讀法**（D-61-6）：與 3 小時涵蓋有任何重疊的 12 小時時段整個丟掉、不裁切，留下的空隙是 `OUT_OF_COVERAGE`。另一種讀法是保留它、只在重疊的部分以 3 小時為準。觀察到的結構兩個資料集都從同一時刻開始、12 小時的邊界與 3 小時的終點對齊（第 8.1 節），所以兩種讀法在現有的結構上結果相同；只在不對齊時不同（本讀法較保守） | Reviewer；必要時 Design Authority |
| C-3 | **區間的語意**（D-61-7）：閉區間的窗、半開區間的時段；窗恰好結束在涵蓋終點時是 `OUT_OF_COVERAGE`，窗結束於某時段的開始時採用該時段 | Reviewer；必要時 Design Authority（W-VAL-R3 的 derivation 宜沿用同一語意） |
| C-4 | **有 ≥70 時的結果只有 `OK` 與最高值**（D-61-8）：其他地點或時段同時缺漏的資訊不在 `PopResult.status` 中（`periods` 中可見 `None` 的時段；不在快照中的地點不在 `periods`）。規則 3 的 FAIL 優先不受影響；若 W-CON-WX 的顯示需要「部分缺漏」的標示，需另外的欄位 | Design Authority（W-CON-WX、W-VAL-R3 的 derivation；資訊） |
| C-5 | **原因的順序**（D-61-8）：一次查詢中同時有多個原因時，套用 SPEC-001 第 5 節規則 3 的 `reason_code` 順序；跨路段時取最前者的結果與逐段先取最前者一致 | Reviewer（資訊） |
| C-6 | **值的寫法**（D-61-3）：`"05"` 之類帶前導零的字串是 `None`；觀察到的寫法沒有前導零 | Reviewer |
| C-7 | **鄉鎮層級**：`DATASETS` 只有縣市層級，`township` 現在不可達；鄉鎮的代碼格式 NOT VERIFIED（暫定 1～32 位數字）。W-SRC-PROBE-2 之後的 CL 加入代號時，需同時確認元素名稱、時段長度與代碼格式是否與本模組的常數相同 | **Design Authority**（W-SRC-PROBE-2 之後的 CL；資訊） |
| C-8 | **快照沒有模擬的標記**（D-61-14）：E2 若使用模擬的天氣（`N_weather_sim`），NFR5 的標示需由 W-E2-DATA／W-CON-WX 處理；`EV-FORECAST` 的 Evidence 也由它們組成 | Design Authority（W-E2-DATA、W-CON-WX 的 derivation；資訊） |
| C-9 | **Issue #61 的內文沒有讀回**；以 SPEC-SRC §5.0、§12.3 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-10 | **完整 pytest 被 harness 移到背景**：以前景指令啟動，180 秒後 harness 自動轉為背景；結果以完成通知與輸出檔取得（第 8.4 節） | Orchestrator（資訊） |
| C-11 | **第一次完整 pytest 時工作目錄中有 SRC-7 未 commit 的修改**；因此在 `626c407` 的乾淨工作目錄上重跑，以重跑的結果為準（第 8.4 節）。SPEC-WX（`c0c6a1c`）在本 Ticket 結案前已引用本模組的介面（DD-WX-5 以 `partially_unmapped` 處理 C-4 的情形）；本 Executor 只讀了它的相關行，沒有據以修改 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-CON-WX、W-VAL-R3 的 derivation（使用本模組；只用 `township`，DD-SRC-5）；W-SRC-PROBE-2 之後的鄉鎮代號 CL | Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `626c407`；SHA-256 是 `git show 626c407:<path> | sha256sum`，LF）：
  - `src/moto_copilot/sources/forecast.py`：`56f38684a400099513e9a693f70ede7c680aa50a03e0e014d4522fd5f4fc031d`
  - `tests/test_sources_forecast.py`：`1a78e3bdc35e060ee9b09247083a2ab255121113dde975e1a7a88c12d5305c98`
- 新增：本 worklog `docs/governance/records/worklog/issue-61.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`626c407`（parent `6420b13`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、SRC-7 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`；沒有讀取或寫出任何授權碼。
- 沒有把 DD-SRC-10 的原始檔的任何值寫進 repo、測試、本 worklog 或回覆；沒有修改、複製或移動原始檔。
- 沒有修改 `sources/__init__.py`、`fuel.py`、`cwa.py`、`road_events.py`、SRC-7 的檔、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/`。
- 沒有實作逐段天氣、規則 3 的判定、`EV-FORECAST`、路段對應鄉鎮或鄉鎮層級的代號。
- 沒有修改或讀取 GitHub Issue #61；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. 結案（P8）

依 Orchestrator 的 P8 要求（R1 PASS 之後；record-only）。本節只記錄已發生的結果，不改變第 1～12 節。

### 13.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Round | R1，cycle 1（Ticket independent audit；不是 SIA） |
| Reviewer | `primary_reviewer`：agy，`gemini-4-neon-medium`（Bindings m8／m9 的 preferred）。session 層級的 binding 證據由派工者依 Bindings 第 3.3 節核對並記入 run record（audit record 第 1 節、第 7 節記為待派工者核對；本 Executor 沒有核對它） |
| 紀錄 | `docs/governance/records/audit/issue-61-c1-r1.md`，commit `3c9ea77`，SHA-256 `07b82d4309a89783038622e118d0d00280c03fae41d7823d9ad625a7891bd532`（`git show 3c9ea77:<path> \| sha256sum`） |
| Verdict | **PASS** |
| Findings | blocking 0、non-blocking 0 |
| H-4、H-3 | audit record 第 3.2 節：兩者都核對；獨立突變 16 個全部被抓到（第 4 節） |
| Audit 的 NOT VERIFIED | agy 與 Executor 的 binding（派工者）；完整 pytest（Reviewer 只執行 `tests/test_sources_forecast.py`，`210 passed`；完整套件由派工者在 worktree `pt6061` 提供）；DD-SRC-10 的原始檔（worktree 之外）；鄉鎮層級的代號、`Geocode` 格式與值的形狀（C-7）；`data/`（不需要） |

本 Executor 沒有寫、改或篩選 audit record；上表依它的原文轉記。

### 13.2 最終的受審 subject

**`626c407`**（新增 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`；parent `6420b13`）。之後的 `3812290` 與本節的 commit 只改本 worklog（record-only，Bindings 第 7 節）；Reviewer 在 detached HEAD `ad6a0d2` 審查；`git diff --quiet 626c407 HEAD -- src/moto_copilot/sources/forecast.py tests/test_sources_forecast.py` 成立（`626c407` 之後沒有 SRC-4 的程式或測試變更）。

| 檔 | SHA-256（`git show 626c407:<path> \| sha256sum`，LF） |
| --- | --- |
| `src/moto_copilot/sources/forecast.py` | `56f38684a400099513e9a693f70ede7c680aa50a03e0e014d4522fd5f4fc031d` |
| `tests/test_sources_forecast.py` | `1a78e3bdc35e060ee9b09247083a2ab255121113dde975e1a7a88c12d5305c98` |

### 13.3 Concerns 的最後狀態

| # | 最後狀態 | 依據 |
| --- | --- | --- |
| C-1 | **在契約內，不需要 correction**：合成回應寫在測試檔內符合 CL-SRC-15 (2)、(3)；`tests/fixtures/sources/` 與 SRC-3 的測試不變；SRC-5、SRC-6 依 CL-SRC-15 派工 | CL-SRC-15（commit `1b6ba74`）；R1 第 5 節（交 DA，不裁決） |
| C-2 | **在契約內**（重疊的 12 小時時段整個丟掉、不裁切；空隙是 `OUT_OF_COVERAGE`） | R1 第 5 節 |
| C-3 | **在契約內**（閉區間的窗、半開區間的時段；WX-4 依 DD-WX-5 直接呼叫 `pop_for`，沿用同一語意） | R1 第 5 節 |
| C-4 | **由下游處理（資訊）**：R1 沒有另行判定；SPEC-WX DD-WX-5 以 `pop_max ≥ 70` 的 FAIL 優先與 `partially_unmapped` 處理部分缺漏，本模組的介面不需要變更 | `derivation-spec-wx.md` DD-WX-5 |
| C-5 | **在契約內**（原因的順序與 SPEC-001 5.2、DD-WX-5 一致） | R1 第 5 節 |
| C-6 | **在契約內**（前導零是 `None`，fail closed）；W-SRC-PROBE-2 若觀察到前導零，由 DA 以 clarification 調整 | R1 第 5 節 |
| C-7 | **Tracked item TI-61-1**（下表） | R1 第 7 節（NOT VERIFIED，DA） |
| C-8 | **Tracked item TI-61-2**（下表） | 第 10 節 |
| C-9 | **資訊**：Issue #61 的遠端內文沒有讀回；R1 以 run record 所記的雜湊核對內文的識別 | R1 檔首 |
| C-10 | **資訊**：兩次完整 pytest 都由 harness 在 180 秒後轉到背景，結果以完成通知與輸出檔取得 | 第 8.4 節 |
| C-11 | **資訊**：以 `626c407` 乾淨工作目錄的重跑為準（`13930 passed`） | 第 8.4 節 |

### 13.4 交接的 tracked items

| ID | 內容 | 對象 | 依據 |
| --- | --- | --- | --- |
| TI-61-1 | 鄉鎮層級：`DATASETS` 現在只有縣市層級，`level = township` 不可達；鄉鎮的 `Geocode` 格式（暫定 1～32 位數字）NOT VERIFIED。W-SRC-PROBE-2 取得鄉鎮層級的回應後，加入代號的 CL 必須同時核對元素名稱、值的鍵與形狀（含前導零，C-6）、時段長度與 `Geocode` 格式是否與本模組的常數相同；不同時以 CL 修改 `DATASETS` 或語法 | W-SRC-PROBE-2；Design Authority | §12.3 (1)；DD-SRC-5；R1 第 7 節 |
| TI-61-2 | 快照沒有模擬的標記，也沒有 `EV-FORECAST` 的 Evidence：E2 使用模擬天氣時的 NFR5 標示（`origin = simulated`）與 `EV-FORECAST` 的組成屬 W-E2-DATA 與 W-CON-WX（SPEC-WX），不屬 SRC-4 | W-E2-DATA；W-CON-WX（SPEC-WX）；Design Authority | D-61-14；SPEC-SRC §2 |

### 13.5 仍然 NOT RUN 或不屬本 Ticket 的事

- 對氣象署鄉鎮層級資料集的任何請求：NOT RUN（W-SRC-APIDOC、W-SRC-PROBE-2）。
- 逐段天氣、規則 3 的產品判定、`EV-FORECAST`：SPEC-WX（WX-4、WX-5）與 W-VAL-R3。
- SPEC-SRC 的 SIA：SRC-1～SRC-7 結案之後。

### 13.6 Binding 與紀錄

- 同一 agent（`a38c3fdb03324f1d4`）續接，只修改本 worklog；自我觀測（寫本節時）{(`claude-opus-5-5`, `high`): 131 則}，只有一個元素；沒有派工 subagent，沒有網路，沒有讀 `.env` 或 `data/`。
- 本節的 commit 以 `git commit --only -- docs/governance/records/worklog/issue-61.md`；hash 由 return 記錄。
