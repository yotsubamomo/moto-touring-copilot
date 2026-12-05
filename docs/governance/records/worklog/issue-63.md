# Worklog — Issue #63（SRC-6）：加油站快照（`src/moto_copilot/sources/stations.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-6（GitHub Issue #63），SPEC-SRC v2 的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 12 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 181 是本次派工；第二階段（約 12/9）的關鍵路徑。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（判定 3.4 第 3 項：營業時間不明時是 UNKNOWN、不預設營業）、**H-3**（判定 3.3 第 4 項：資料來源與限制的陳述）；依 SPEC-SRC §12.3 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `c7d29f9` 完成，完整 pytest `14895 passed`（`c7d29f9` 的乾淨 worktree）：**DONE_WITH_CONCERNS**（第 10 節；**C-1～C-3 交 DA，且在 W-SRC-STATIONS-CONVERT 之前必須處理**：依契約原文，真實的 dataset 6065 檔會被整份拒絕） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `2efb4fb`；工作期間其他 session 在同一 checkout 加了 commit（到 `05e04e9` 為止，實作 commit 的 parent）：`git diff --name-only 2efb4fb 05e04e9` 是 `docs/governance/records/` 下的檔、SRC-8（#69）的 `cwa.py`、`forecast.py`、`probe.py` 與其測試，以及 WX-1 的 `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/`（SPEC-WX，不是本 Ticket 的）。`derivation-spec-src.md` 在 `dd04cba` 與 `05e04e9` 之前只在檔尾追加 CL-SRC-17～21（0 行刪除），都只涉及 SRC-8，不涉及 SRC-6。SRC-8 的 Executor 在工作期間於同一 checkout 修改它的檔（第 8.4 節）；`docs/review/ui-delta-review-20261120.zip` 未追蹤，不 stage |
| 受審 subject | 實作 commit **`c7d29f9`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #63。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show <commit>:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`：Ticket 的表在 commit `cc88e6f`（`26b787a9473007493d32849bbb8e2ecd8b5de59eed3032eaed95ec28bdb48ccd`）；工作開始時的版本 `dd04cba`（`c527fdd50a93f5a04b726c89c1b2c5c7387eb2b391fa7b634cbbf6047eba1c96`）；commit 時 `05e04e9` 在檔尾另加了 CL-SRC-20、CL-SRC-21（SRC-8）。`cc88e6f` 之後只在檔尾追加、0 行刪除（CL-SRC-13～21），§5.0、§12 沒有改動 | 見左 |
| 引用的 Spec 段落 | SPEC-PLN TL-2（`StationInputs`）、TL-5；SPEC-VAL FU-6（`sources/fuel.py` 的 `station_hours`）；SPEC-RTE FP-1、FP-2、CL-RTE-5 第 3 項；SPEC-001 4.11 與第 6 節（TB-4、TB-5 的 `EV-STATION`） | 以 HEAD 的程式（`planner/types.py`、`sources/fuel.py`、`routes/checkpoints.py`、`plan/validate.py`）核對 |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md`（D-15：轉換後的站點快照之後放進 git；本 Ticket 沒有網路、不寫快照檔） | `f8db6deb4e7acaead28d214e5cfea1aade529147a80435ac1e1879a47eb41b91` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #63：SPEC-SRC §5.0＋§12.3 的 SRC-6 表＋引用行 | Body UTF-8 SHA-256 `507634c5810a3a014764c82c803c5f1c4c5338378daa722524ba0dbcefc029c4`（派工所記；run record 第 4 節同值）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入），以 SPEC-SRC §5.0、§12.3、§13 的原文工作；CL-SRC-15 取代 Issue 內文的「檔」列 |

適用於 SRC-6 的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；§11、§13 的 CL-SRC-1～CL-SRC-16（特別是 CL-SRC-15：合成資料寫在本 Ticket 自己的測試檔，不放 `tests/fixtures/sources/`）；§12.1 的 E-6；§12.2 的 DD-SRC-8（快照的路徑與出處）、DD-SRC-9（`stations.py` 已在允許集合中）、DD-SRC-10（唯讀原始檔，只確認鍵名與值的形式）；§12.3 SRC-6 表的範圍 (1)～(5)、檔、AC(1)～(4)、依賴、H-4、H-3。

**派工的追加限制**：只新增 `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py`（必要時新目錄 `tests/fixtures/sources_stations/`，手寫）與本 worklog；只用合成資料（虛構的站代號、站名、座標）；沒有任何網路請求；不讀 `.env`；DD-SRC-10 的原始檔 `../src-stations-raw/stations-6065.json` 唯讀、只確認鍵名與值的形式，站點的列、地址、座標、名稱不得進 repo、fixture、worklog 或回覆；真實快照的轉換屬 W-SRC-STATIONS-CONVERT；H-4／H-3 的突變證據只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；只以明確路徑 `git commit --only`；實作與 worklog 分兩個 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `af41785f76f2df7da`（`agent-af41785f76f2df7da.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-6 (#63)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 163 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§12.3 SRC-6 表與 CL-SRC-15 允許的檔）：

- `src/moto_copilot/sources/stations.py`：`convert_cpc`、`hours_rule`、`attribution`、`station_inputs`、`snapshot_to_json`、`load_snapshot`、`write_snapshot`、`read_snapshot`；`StationsError`；常數 `FIELDS`、`OPERATING_VALUES`、`NOT_OPERATING_VALUES`、`ALL_DAY_FORMS`、`SEPARATORS`、`SNAPSHOT_FORMAT`、`SOURCE_NAME`、`NOTE`、`FAILURE_REASONS`。只匯入標準函式庫（`copy`、`json`、`re`、`datetime`、`pathlib`）、`moto_copilot.contracts.freeze_manifest`（`parse_strict_json`、`rule_b_sha256`、`write_text_once`）與 `moto_copilot.planner.types`（`StationInputs`）。
- `tests/test_sources_stations.py`（73 個測試函式，collect 為 **404 個測試**）。

**沒有新增 fixture 檔**：合成資料全部在測試檔內產生（`record`、`rows_with`、`SYNTHETIC_ROWS`；CL-SRC-15 (2)）。`tests/fixtures/sources/` 與 `tests/fixtures/sources_stations/` 都沒有建立或修改。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`fuel.py`、`cwa.py`、`road_events.py`、`forecast.py`、`dusk.py`；`tests/test_sources_fuel_val2.py`（`stations.py` 已由 SRC-7 加入允許集合，DD-SRC-9）；`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/`；其他既有測試與 fixture；`pyproject.toml`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；其他 session 的檔。

**排除**（§12.3、§12.4）：真實檔的轉換與 `src/moto_copilot/sources/snapshots/stations-cpc-<YYYYMMDD>.json` 的寫出（W-SRC-STATIONS-CONVERT）；README 與介面引用 `attribution`（之後的 work item）；E2 的凍結資料（W-E2-DATA）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的第 2.5、2.6、3.1、3.4～3.6、7 節；治理本文 §3.7、§3.8 與 Implementation Profile §3～§5、§9；SPEC-SRC 第 1、5.0、11～13 節（含 CL-SRC-1～19、v2）；`decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節；precedent：`sources/dusk.py`、`tests/test_sources_dusk.py`、worklog `issue-62.md`；`20261128-src-stations.md`（29 個欄位、筆數、C-2～C-7）；原始碼（唯讀）：`sources/fuel.py`（FU-6 的 `_hours`、FU-4）、`planner/types.py`（`StationInputs`、`_evidence`、`check_tool_evidence`）、`routes/checkpoints.py`（FP-1 的 `_stations`、`build_catalog`）、`plan/validate.py`（`validate_evidence`、V-6）、`plan/tables.py`（TB-4、TB-5）、`plan/schema.py`（Evidence）、`contracts/freeze_manifest.py` 的相關函式。
2. **DD-SRC-10 的唯讀確認**（第 8.1 節）。
3. 撰寫 `stations.py`（第 6、7 節）與 `tests/test_sources_stations.py`；第一次執行有 5 處測試本身的錯誤（第 8.2 節）。
4. Self-verification（第 8 節）：新測試、43 個突變（在 scratchpad 的複本上）、AST 與執行期的替身、`tmp_path` 在 repo 之內的執行、FM-6、私有資料閘門、範圍、完整 pytest（權威的執行在受審 commit 的乾淨 worktree，第 8.4 節）。
5. 本機 commit（實作與測試）`c7d29f9`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_sources_stations.py`。合成資料：`record()` 產生 29 個鍵齊全的一筆（站代號 `SYN…`、站名 `測試…`，未讀的欄位是虛構值）；`SYNTHETIC_ROWS`（10 筆：各種營業時間、不營業、服務區、路線外、座標 (0, 0)、int 座標）轉成 `SNAP`；其餘案例以 `record`／`rows_with`（補上另一種營業中的值）在測試中組成。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) 鍵集合 | 每筆恰有 29 個欄位，不符就拒絕整份（`structure`） | `test_ac1_one_record_without_one_key_refuses_the_whole_file[29]`；`…_with_another_key_set…[4]`（多一個鍵、改名、大小寫、帶空白）；`test_ac1_a_top_level_that_is_not_an_array_is_structure[7]`；`test_ac1_an_item_that_is_not_an_object_is_structure[5]`；`test_ac1_bytes_that_are_not_strict_utf8_json_are_not_json[10]`（BOM、重複的鍵、NaN、1e999、非 UTF-8、Big5、UTF-16、空、不完整、文字）；`test_ac1_the_fields_are_the_29_of_the_layout` | PASS |
| (1) FP-1 對應 | `站代號`、`站名`、`緯度`、`經度`（int→float）、`國道高速公路 == 1`；讀取欄位的型別 | `test_ac1_the_synthetic_file_is_converted`；`test_ac1_only_the_fp1_keys_and_the_rule_are_kept`；`…_station_code_that_is_not_a_text…[12]`；`…_station_name_that_is_not_a_text…[12]`；`…_station_code_twice…`（含被排除的一筆）；`…_freeway_field_that_is_not_the_int_0_or_1…[10]`；`…_coordinate_that_is_not_a_number…[12]`；`…_operating_value_that_is_not_a_text…[6]`；`test_ac1_the_fields_that_are_not_read_are_not_checked` | PASS |
| (1) 服務區的核對 | `站名` 含「服務區」而 `國道高速公路` 不是 1 → 拒絕（`service_area`） | `test_ac1_a_service_area_station_must_be_a_freeway_station`；`test_ac1_every_name_that_contains_the_word_is_checked[4]`；`…_also_covers_a_station_left_out_by_the_bounds`；`test_ac1_a_name_without_the_word_is_not_checked[4]` | PASS |
| (1) 座標的排除 | 超出 [21.8, 26.5] × [118.0, 122.2] 的筆排除並計數；邊界包含 | `…_inside_the_bounds_are_kept_bounds_included[6]`；`…_outside_the_bounds_are_left_out_and_counted[13]`（邊界外一點、(0, 0)、負值、經緯對調、`10**400`、`1e308`）；`test_ac1_the_counts_add_up` | PASS |
| (1) `營業中` 的對照 | 兩個值正好是封閉對照中的一組（一個營業、一個不營業）；否則拒絕（`operating_values`）；不營業 → `[]` | `test_ac1_one_operating_and_one_not_operating_value_are_accepted[20]`（4 × 5 的每一組）；`test_ac1_the_closed_lists_are_the_ones_of_the_ticket`；`test_ac1_other_operating_values_refuse_the_whole_file[20]`（只有一個值、三個值、兩個營業、兩個不營業、`3`、全形數字、前後空白、`Yes`／`No` 等）；`test_ac1_an_empty_array_has_no_operating_values_and_is_refused`；`test_ac1_a_not_operating_station_is_closed_whatever_its_hours_say` | PASS |
| (1) 營業時間：24 小時 | `24小時`、`24H`、`全天` | `test_ac1_the_all_day_forms[3]` | PASS |
| (1) 營業時間：每日一段 | `HH:MM` 或 `HHMM`，四種分隔符號，跨午夜 | `test_ac1_one_interval_a_day_in_either_form_and_with_every_separator[40]`；`test_h4_the_closed_forms_are_the_ones_of_the_ticket` | PASS |
| (1) 營業時間：`null`（H-4） | 其他寫法一律 `null`，`station_inputs` 的時段是 `None`，不猜測 | `test_h4_every_other_hours_value_has_no_hours_data[69]`（`00:00-24:00`、`0000-2400`、`24:00`、`:60`、開與關相同、兩種寫法混用、一位數、空白、全形冒號與數字、破折號、`至`、多段、星期、`24h`、`24小時營業`、`全天候`、空字串、`     -     `、`null`、數字、清單等）；`test_h4_unknown_hours_are_never_open_at_any_time_of_day`（以 `compute_fuel_plan` 在 8 個時刻都是 UNKNOWN） | PASS |
| (1) 跨午夜 | 拆成兩段：00:00～關、開～次日 00:00；關在 00:00 是一段 | `test_ac1_the_hours_of_the_plan_date`；`test_ac1_an_interval_across_midnight_is_split_into_two[6]`；`…_follow_the_plan_date_across_month_and_year_ends[4]` | PASS |
| (1) 版本字串 | `cpc-6065-<YYYYMMDD>-<轉換後內容的 SHA-256 前 10 碼>`；內容不同時版本不同 | `test_ac1_the_version_string`（以獨立的重算核對）；`test_ac1_a_different_content_gives_a_different_version[10]`（名稱、營業時間、座標、國道、多一站、少一站、多一筆被排除、取得日期、只有原檔位元組不同、營業中）；`test_ac1_the_version_date_part_is_the_retrieval_date` | PASS |
| 範圍 (4)（H-3） | `source` 的七項與原檔 SHA-256；`attribution` 一句；`NOTE` 寫明限制 | `test_h3_the_source_block`；`test_h3_the_attribution_sentence`；`test_h3_the_note_states_the_limits_and_no_claim_of_verification`（更新日期、可能已過時、台塑不在其中、`null`／UNKNOWN／不預設營業、沒有以其他來源核對；模組中沒有 P90、百分位、警特報、已驗證、Google） | PASS |
| (2) | 輸出通過 `routes.build_catalog` 的 FP-1 檢查與 `sources.fuel` 的 FU-6 檢查 | `test_ac2_station_inputs_is_a_checked_tl2`（型別恰為 `StationInputs`；FP-1 的五個鍵；服務區的站也列出）；`test_ac2_the_station_list_passes_the_fp1_check_of_build_catalog`（合成路線上 6 個 `fuel_station`，國道的站依 FP-2 不投影）；`test_ac2_build_catalog_refuses_a_broken_station_so_the_check_is_real`；`test_ac2_the_hours_pass_the_fu6_check_of_the_fuel_tool_by_day`、`…_at_night`（`compute_fuel_plan` 的 OPEN／CLOSED／UNKNOWN、`hours_unknown`、`closed`）；`test_ac2_the_evidence`（`validate_evidence` 是 `[]`；`evidence=False` 時 None）；`test_ac2_the_evidence_is_accepted_in_both_data_modes[2]`（`check_tool_evidence`）；`test_ac2_the_output_does_not_share_state_with_the_snapshot` | PASS |
| (3) | 轉換是確定的：同一輸入兩次的輸出位元相同 | `test_ac3_the_same_input_twice_gives_the_same_bits`；`test_ac3_the_station_order_does_not_depend_on_the_file_order`；`test_ac3_the_same_bits_in_fresh_interpreters_with_other_hash_seeds`（3 個新的直譯器，`PYTHONHASHSEED` 0、1、12345，輸出位元相同） | PASS |
| (4) | 不連網、不讀環境變數 | `test_ac4_ast_the_module_imports_only_the_allowed_modules`；`test_ac4_ast_no_environment_file_log_network_or_print_access`（唯一的 URL 是出處的 `https://data.gov.tw/dataset/6065` 文字）；`test_ac4_runtime_convert_query_and_text_touch_no_environment_and_no_file`；`test_ac4_the_spy_detects_access`；`test_ac4_the_network_guard_is_in_effect`（autouse `no_network`）；`test_ac4_sources_init_does_not_import_the_module` | PASS |
| 快照檔 | 寫出、讀回、不覆寫；讀取時全部的檢查 | `test_file_round_trip`；`test_file_the_text_is_sorted_strict_json`；`test_file_write_never_overwrites`；`test_file_the_tampered_snapshots_carry_a_valid_version_unless_the_version_is_the_change`；`test_file_a_snapshot_that_breaks_the_format_is_refused_everywhere[28]`（`snapshot_to_json`、`station_inputs`、`load_snapshot` 三處都拒絕；除了版本本身的案例，竄改後重算出合法的版本，使只有被改的那一項的檢查能拒絕）；`…_not_strict_json…[6]`；`…_top_level_that_is_not_an_object…[5]` | PASS |
| 參數與錯誤 | 型別錯誤是 TypeError；失敗是固定文字、沒有 chained exception、不含輸入中的標記 | `test_arguments_*`（`raw` 必須是 `bytes`、`retrieved`／`plan_date` 必須是 `date`、`evidence` 必須是 `bool`、keyword-only、`evidence` 沒有預設值）；`test_errors_the_reasons_are_closed`；`test_errors_a_failure_raised_while_the_caller_handles_another_error_has_no_cause_or_value`；每一個失敗案例都經過 `assert_failure`（`reason`、`str` 等於固定文字、`__cause__` 與 `__context__` 都是 None、traceback 與 `repr` 不含 `MARK-SRC6-QX`） | PASS |
| 合成資料 | 標示 | `test_the_test_data_is_marked_synthetic`（站代號以 `SYN`、站名以「測試」開頭；測試檔不含原始檔的資料夾與檔名） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `convert_cpc(raw, *, retrieved) -> dict` | dataset 6065 的檔（位元組）→ 快照；失敗是 `StationsError`（`not_json`、`structure`、`service_area`、`operating_values`），不回傳部分的快照 |
| `hours_rule(text) -> dict \| None` | 一個 `營業時間` 的值 → `{"kind": "all_day"}`、`{"kind": "daily", "open": "HH:MM", "close": "HH:MM"}` 或 None |
| `station_inputs(snapshot, plan_date, *, evidence) -> StationInputs` | TL-2；`evidence` 是 `bool`（C-4） |
| `snapshot_to_json`、`load_snapshot`、`write_snapshot`、`read_snapshot` | 格式 `moto-station-snapshot/1`；排序的鍵、兩格縮排、LF；讀取時核對全部的鍵、型別、固定的文字、計數、站的順序、規則與版本；寫出只建立新檔 |
| `attribution(retrieved)` | 出處的一句 |
| `StationsError(reason)`、`.reason` | ValueError 的子類；訊息是每個原因固定的文字 |

**快照**：`format`、`station_snapshot_version`、`source`（`dataset` 台灣中油公司加油站服務資訊、`provider` 台灣中油股份有限公司、`dataset_id` data.gov.tw dataset 6065、`url`、`licence` 政府資料開放授權條款－第1版、`dataset_updated` 2024-05-24、`retrieved`、`raw_sha256`）、`attribution`、`note`、`record_count`（原檔的筆數）、`excluded_out_of_bounds`、`stations[]`（依 `station_ref` 排序；`station_ref`、`name`、`lat`、`lon`、`on_freeway`、`hours_rule`，不營業的站是 `{"kind": "not_operating"}`）。不保留其他欄位（地址、電話等）。

**Evidence**（`evidence=True`）：`evidence_id = EV-STATION`、`source = SOURCE_NAME`、`source_type = snapshot`、`snapshot_at` ＝ 取得日期的 `00:00:00+08:00`、`fetched_at`／`built_at` 是 null、`version` ＝ `station_snapshot_version`、`coverage` ＝「中油加油站 <n> 站（<取得日期> 取得的快照），<規劃日期> 的營業時段」、`simulated = false`。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-63-1 | **鍵名的常數**：`FIELDS` 是 E-6 的 29 個欄位，依檔中的順序 | DD-SRC-10 的唯讀確認（第 8.1 節）；與 `20261128-src-stations.md` 第 3.3 節相同 |
| D-63-2 | **`營業中` 的讀法**：檔中出現的值的集合必須恰為兩個，一個屬於營業、一個屬於不營業；只有一個值（例如全部營業）或空的陣列也拒絕（C-2） | §12.3「`營業中` 的兩個值必須正好是封閉對照中的一組……否則拒絕」的原文 |
| D-63-3 | **營業時間的語法**：時 00～23、分 00～59（所以 `24:00` 不是合格的時刻）；兩個時刻同一種寫法（`HH:MM` 或 `HHMM`）；分隔符號前後不得有任何字元；開與關相同是 null（24 小時或 0 小時都可能，不猜測）；關在 `00:00` 視為營業到午夜（一段） | §12.3 (2)「只認封閉的寫法……其他一律 `null`……不猜測」；與 SRC-5 的 D-62-3（`24:00` 不合格，R1 判定 within contract）一致（C-1） |
| D-63-4 | **跨午夜**：規劃日期當天拆成 `[00:00, 關)` 與 `[開, 次日 00:00)`（前一段是前一天晚上延續到當天的營業）；24 小時是 `[00:00, 次日 00:00)` | §12.3 (5)「跨午夜拆成兩段」；FU-6 的時段只涵蓋規劃日期（C-5） |
| D-63-5 | **`evidence` 參數是 `bool`**，keyword-only、沒有預設值：True 給 `EV-STATION`、False 給 None | §12.3 (5) 的簽章有 `*, evidence`，同一句又寫定了 Evidence 的內容，所以它不是呼叫者提供的 Evidence，而是開關（C-4） |
| D-63-6 | **`snapshot_at` ＝ 取得日期的 00:00:00+08:00** | §12.3 (5)「`snapshot_at` ＝ 取得日期」；SPEC-001 的 Evidence 需要 SC-1 的日期時間（C-6） |
| D-63-7 | **版本的內容範圍**：快照去掉 `station_snapshot_version` 之後的 canonical JSON（排序的鍵、沒有空白、UTF-8）；`source` 含原檔的 SHA-256，所以原檔的位元組不同時版本也不同 | §12.3 (3)、CL-RTE-5 第 3 項 |
| D-63-8 | **核對的順序與範圍**：鍵集合與型別、`站代號` 重複、服務區的核對都對每一筆（含被座標排除的筆）進行；`營業中` 的集合也包含被排除的筆 | 拒絕整份的條件以檔為單位（「無法確認對應」） |
| D-63-9 | **讀取的欄位更嚴格**：`站代號`、`站名` 必須是沒有控制字元、前後沒有空白的非空字串；`國道高速公路` 必須恰為 int 0 或 1（`bool`、`2`、字串都拒絕）；座標不是數字是 `structure`（不是「超出範圍」） | §12.3 (1) 的 FP-1；只拒絕不可能是有意的值，fail closed（與 CL-SRC-14 的原則相同） |
| D-63-10 | **快照只保留 FP-1 的五個鍵與 `hours_rule`**；`record_count` 與 `excluded_out_of_bounds` 供 W-SRC-STATIONS-CONVERT 記錄 | §12.3 (1)、(4)；地址、電話等不需要，不放進 git |
| D-63-11 | **快照檔的讀寫函式**（`snapshot_to_json` 等）在本模組 | DD-SRC-8 的快照由「SRC-6 的轉換器」寫出，W-SRC-STATIONS-CONVERT 用它 |
| D-63-12 | **合成資料放在測試檔內** | CL-SRC-15 (2) |
| D-63-13 | **例外不帶 chained exception**：失敗在 `except` 區塊之外拋出；訊息是每個原因固定的文字 | H-4；與 `dusk.py`、`forecast.py` 相同 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 DD-SRC-10 的唯讀確認（不複製任何站點資料）

- 腳本 `…/scratchpad/src63/shape.py` 與 `hours.py`（scratchpad，不進 git），以 `.venv/Scripts/python.exe -I -X utf8` 執行，原始檔的路徑以參數傳入；只讀，沒有修改、複製或移動。只印出計數、型別、欄位名稱與遮蔽數字後的形狀；沒有印出任何站代號、站名、地址或座標。
- 原始檔的 SHA-256 `f5fc0551…7e9d`、1,109,240 bytes、沒有 BOM，等於 `20261128-src-stations.md` 所記；1,967 筆、鍵集合 1 種、29 個鍵，順序與 `FIELDS` 相同。
- **確認的值的形式（計數）**：
  - `營業中`：2 種值，`1`（1,960 筆）與 **`3`（7 筆）**。`3` 不在 §12.3 的封閉對照中（C-2）。這 7 筆的 `營業時間` 都是 `DD:DD-DD:DD`、`國道高速公路` 都是 0。
  - `國道高速公路`：int，0（1,949）、1（18）。
  - `站名` 含「服務區」：14 筆，其中 12 筆 `國道高速公路` 是 1、**2 筆是 0**（C-3）。
  - `營業時間`：形狀 `DD:DD-DD:DD`（1,966 筆）與 `     -     `（1 筆，空白）。前者中：同一天內的時段 1,106；**`00:00-24:00` 845**；**關在 `24:00`（開不是 00:00）12**；跨午夜 3；沒有開與關相同的。
  - 座標：1,965 筆兩者都是 float，各 1 筆是 int；超出 §12.3 範圍的 0 筆。
  - `站代號`：都是字串，1,967 個相異值；`站名` 沒有空的、沒有前後空白。
- **依契約原文，真實檔的轉換會失敗**：`營業中` 的 `3`（`operating_values`）與 2 筆服務區（`service_area`）都會拒絕整份；就算通過，`24:00` 的 857 筆加上空白 1 筆是 null，佔 43.6%，超過 W-SRC-STATIONS-CONVERT 的 20%（C-1～C-3）。本 Executor 沒有以真實檔執行 `convert_cpc`（那是 W-SRC-STATIONS-CONVERT 的範圍）；以上是計數的推論。

### 8.2 新測試與突變

- `tests/test_sources_stations.py`：**`404 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) `rows_with` 對缺 `營業中` 的筆取鍵；(b) 同一函式對不可雜湊的 `營業中` 值建集合；(c) 檢查測試說明的字詞寫錯；(d) 「測試檔不含原始檔名」的斷言比對到自己那一行；(e) 第一次突變時 H4-25 存活（見下），因為竄改的快照都同時使版本不符，版本的檢查先拒絕了它們；改為竄改後重算合法的版本，並加一個測試確認這一點。實作沒有因此修改。另外刪除了一個沒有用到的輔助函式。
- **`tmp_path` 的位置**：以 `--basetemp` 指到 repo 之內（`tests/.basetemp-src63`，執行後刪除）執行本測試檔：通過；預設的位置（repo 之外）也通過。本測試不比較路徑與 repo 的關係，寫檔只用 `tmp_path`。
- **突變**：`…/scratchpad/src63/mut/mutate.py`（SHA-256 `87c968806771f852af4d8e7822216b0ad950298c1108d4d69ce933a3c8f54dad`）把 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/contract_v02/mock_dataset.json` 與本測試檔複製到 scratchpad（`…/src63/mut/work/`），只在**複本**的 `stations.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_sources_stations.py`，之後還原並斷言位元相同；也斷言主 checkout 的 `stations.py` 雜湊不變。**主 checkout 的檔案從未被修改。** 未突變的複本 `404 passed`。
- 結果（最終的測試檔）：**43 個突變全部被抓到**（H-4 35 項、H-3 8 項）。證據：`…/scratchpad/src63/mut/mutation-results.json`（SHA-256 `9107efe5f51822c2e3cc9cd3052a724a7fe7702f62a889bd805e8782b03664bc`；其中記錄了 `stations.py` 與測試檔的 SHA-256）。這些檔不進 git。

| # | 突變 | 抓到它的測試（第一個） |
| --- | --- | --- |
| H4-01 | 不認得的營業時間當成 24 小時 | `the_synthetic_file_is_converted` |
| H4-02 | 接受 `24:00` | `every_other_hours_value…['00:00-24:00']` |
| H4-03 | 開與關相同被接受 | `every_other_hours_value…['06:00-06:00']` |
| H4-04 | 非字串的營業時間當成 24 小時 | `every_other_hours_value…[None]` |
| H4-05 | 去掉前後空白 | `every_other_hours_value…[' 06:00-22:00']` |
| H4-06 | 以 `search` 代替完整比對 | `every_other_hours_value…[' 06:00-22:00']` |
| H4-07 | 不營業的站保留營業時間 | `the_synthetic_file_is_converted` |
| H4-08 | 接受不明的 `營業中` 值 | `other_operating_values…[('1',)]` |
| H4-09 | 沒有資料給全天的時段 | `every_other_hours_value…['00:00-24:00']` |
| H4-10 | 不營業給 None 而不是 `[]` | `not_operating_station_is_closed…` |
| H4-11 | 跨午夜成為到次日的一段 | `the_hours_of_the_plan_date` |
| H4-12 | 跨午夜只保留晚上那段 | `the_hours_of_the_plan_date` |
| H4-13 | 沒有服務區的核對 | `service_area_station_must_be_a_freeway_station` |
| H4-14 | 服務區改標為國道，而不是拒絕 | `service_area_station_must_be_a_freeway_station` |
| H4-15 | 範圍外的站計數但保留 | `the_synthetic_file_is_converted` |
| H4-16 | 邊界不包含 | `inside_the_bounds…[21.8-118.0]` |
| H4-17 | 接受多出的鍵 | `another_key_set…[extra key]` |
| H4-18 | 國道欄位接受任何 int 或 bool | `freeway_field…[True]` |
| H4-19 | 接受重複的站代號 | `station_code_twice…` |
| H4-20 | 寬鬆的 JSON | `not_strict_utf8_json…[BOM]` |
| H4-21 | 版本不依內容 | `the_version_string` |
| H4-22 | 站的順序依檔 | `the_synthetic_file_is_converted` |
| H4-23 | 在 `except` 中拋出（chained） | `not_strict_utf8_json…[BOM]` |
| H4-24 | 讀快照不核對版本 | `breaks_the_format…[version changed]` |
| H4-25 | 讀快照不核對營業時間的規則 | `breaks_the_format…[rule unknown kind]` |
| H4-26 | Evidence 是 `live_api` | `not_operating_station_is_closed…` |
| H4-27 | `snapshot_at` 用規劃日期 | `the_evidence` |
| H4-28 | `evidence=False` 仍給 Evidence | `the_evidence` |
| H4-29 | 寫出時覆寫既有的檔 | `write_never_overwrites` |
| H4-30 | 不營業的判斷用營業的清單 | `the_synthetic_file_is_converted` |
| H4-31 | 任何字元都可以分隔兩個時刻 | `every_other_hours_value…['06:00　22:00']` |
| H4-32 | 較長文字中含 24 小時的寫法就是 24 小時 | `every_other_hours_value…['24小時營業']` |
| H4-33 | `station_inputs` 不核對快照 | `breaks_the_format…[extra key]` |
| H4-34 | 接受空白或帶空白的站名 | `station_name_that_is_not_a_text…['']` |
| H4-35 | 座標是字串時當成範圍外 | `coordinate_that_is_not_a_number…` |
| H3-01 | 另一個授權 | `the_source_block` |
| H3-02 | `NOTE` 不再寫「不預設營業」 | `the_note_states_the_limits…` |
| H3-03 | 出處沒有取得日期 | `the_attribution_sentence` |
| H3-04 | 另一個更新日期 | `the_source_block` |
| H3-05 | Evidence 標成模擬 | `not_operating_station_is_closed…` |
| H3-06 | 原檔 SHA-256 不是原檔的 | `the_synthetic_file_is_converted` |
| H3-07 | 另一個提供機關 | `the_source_block` |
| H3-08 | `NOTE` 不再寫可能已過時 | `the_note_states_the_limits…` |

### 8.3 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，HEAD `7973fa3` 加本 Ticket 未 commit 的兩個檔；FM-6 的 16 個檔在 `7973fa3..c7d29f9` 沒有改動，見第 8.4 節的 `git diff --name-only`）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`sources/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

### 8.4 主 checkout 的 pytest

- **權威的執行**：受審 subject `c7d29f9` 本身。以 `git -c core.autocrlf=false worktree add --detach D:/nchu/2026/AIoT/git_repository/pt63 c7d29f9` 建立的乾淨 worktree（repo 之外、沒有分支、`git status` 是空的；只在那一次 checkout 使用 LF，沒有修改 repo 的設定），以主 checkout 既有的 `.venv` 執行 `python -m pytest -q -p no:cacheprovider`；2026-11-28 13:45:15 開始、13:53:43 結束（+08:00），結束時 worktree 的 HEAD 仍是 `c7d29f9`、`git status` 仍是空的。
- 結果：**`14895 passed in 506.28s (0:08:26)`**，exit 0；輸出中 FAILED、ERROR、skipped、xfail、xpass 的計數都是 0。輸出檔 `…/scratchpad/src63/full-pytest-4.txt`（SHA-256 `184a63de48afb66a105223f01c49722cd02c9df266f452e386c49ab58faa2693`，不進 git）。之後該 worktree 以 `git worktree remove` 移除。
- **為什麼不以主 checkout 的執行為準（C-10）**：同一 checkout 的其他 session 在工作期間修改追蹤中的檔，使主 checkout 的執行不對應任何 commit：
  1. 12:58～13:16，主 checkout（HEAD `7973fa3`＋本 Ticket 未追蹤的兩個檔）：`52 failed, 14718 passed`。失敗全部在 `tests/test_cwa_probe.py`（43）與 `tests/test_sources_cwa.py`（9）；執行期間 SRC-8（#69）的 Executor 正在修改 `cwa.py`、`probe.py`、`forecast.py` 與其測試（`git status` 顯示為 M）。輸出 `…/scratchpad/src63/full-pytest.txt`（SHA-256 `cb61b30593e3c1b1efbe0f7d37144dc02ac5458a19dc948d0e08b2742b955d9d`）。
  2. 13:17～13:31，從 `5b596f8` 建立的 worktree（預設的 `core.autocrlf=true`）＋本 Ticket 的兩個檔：`1 failed, 14769 passed`。唯一的失敗 `tests/test_e2_oracle.py::test_or1_the_rule_t_hash_ignores_crlf_and_the_rule_b_hash_does_not` 是 checkout 的產物：該 worktree 中 `tests/fixtures/e2/E2-BANK-v1.json` 是 `w/crlf`（主 checkout 是 `w/lf`），測試再把 `\n` 換成 `\r\n` 得到 `\r\r\n`，規則 T 的雜湊就不同。同一測試在主 checkout 通過（與 `test_e2_oracle.py`、本測試檔、`test_sources_fuel_val2.py`、`test_sources_road_events.py` 一起 `1235 passed`）。輸出 `…/scratchpad/src63/full-pytest-2.txt`（SHA-256 `0cab5d49f42b4e467a65f571976cc7974ceb30027ba87701682c022a85ab20e6`）。
  3. 13:33～13:44，主 checkout（開始時 HEAD `c7d29f9`、追蹤中的檔沒有修改）：`2 failed, 14893 passed`；結束時 HEAD 是 `3a1798c`（之間只有 #69 的 record-only commit），而追蹤中的 12 個檔（`plan/`、`planner/`、`validator/` 與其測試）已被其他 session 修改；兩個失敗（`test_plan_con1.py::test_plan_wording_follows_e7[texts.py]`、`test_plan_con2.py::test_r_29_3_…`）都在被修改的 `plan/texts.py` 的測試。輸出 `…/scratchpad/src63/full-pytest-3.txt`（SHA-256 `5bedd396a4a8542aad06f2ea70486454c432f6ac1d653857b7ad1612a0c0a8f9`）。
  - 三次的失敗都不在本 Ticket 的檔，本 Executor 也沒有修改那些檔。所以以第一項的乾淨 worktree 為準。
- WX-1 的 `tests/test_routes_towns.py` 在工作期間已由其 session commit，所以不需要 `--ignore`。
- CL-SRC-1 的 `sources/` 檔案集合測試（`stations.py` 已在允許集合中）與 SRC-3 的 fixture 清單測試都通過（本 Ticket 沒有在 `tests/fixtures/` 加檔）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 範圍

- `git diff --name-only 05e04e9 c7d29f9`（實作 commit）：只有 `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py`，都是 §12.3 列出的檔；本 worklog 在之後的 record-only commit。
- CL-SRC-1／DD-SRC-9 的允許集合：SRC-7 的 `0a184d8` 已把 `stations.py` 加入；本 Executor 沒有修改該測試。`sources/__init__.py` 沒有匯入新模組（DD-SRC-2）。
- 不得修改的位置：本 Executor 沒有改動。
- 換行：LF。

### 8.6 H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **營業時間不明**：封閉寫法以外的每一種值（69 個案例）都是 `hours_rule = None`、`station_inputs` 的時段是 `None`；以 `compute_fuel_plan` 證明這些站在一天中的 8 個時刻都是 UNKNOWN、列在 `hours_unknown`，從不是 OPEN（H4-01～H4-06、H4-09、H4-31、H4-32）。
- **不營業**：時段是 `[]`，`compute_fuel_plan` 給 CLOSED；不論 `營業時間` 寫什麼（H4-07、H4-10、H4-30）。
- **整份不能用**（嚴格 JSON、鍵集合、型別、重複、服務區、`營業中`）：`StationsError`，不回傳部分的快照（H4-08、H4-13、H4-14、H4-17～H4-20、H4-23、H4-34、H4-35）。
- **快照檔**：讀取時只接受自己寫出的形式；版本與內容一致；不覆寫（H4-24、H4-25、H4-29、H4-33）。
- **Evidence**：`snapshot`、`snapshot_at` ＝ 取得日期、`simulated = false`；通過 `plan.validate_evidence` 與 `check_tool_evidence`（H4-26～H4-28）。

### 8.7 H-3 的 self-verification

- 出處與限制的陳述（`source`、`attribution`、`NOTE`、模組說明）：資料集名稱、提供機關、dataset 6065 與 URL、授權、更新日期 2024-05-24、取得日期、原檔 SHA-256；寫明內容可能已過時、台塑不在其中、營業時間不明是 UNKNOWN 不預設營業、國道欄位沒有以其他來源核對。沒有 P90、百分位、警特報、「已驗證」或與 Google 的比較（H3-01～H3-08）。
- 授權名稱「政府資料開放授權條款－第1版」與提供機關的寫法取自 §12.3 (4)（DA）；`license` 代碼 1 對應的條款名稱本 Executor 沒有另外查證（W-SRC-STATIONS 的 C-7 記為 NOT VERIFIED）。
- 測試資料全部是虛構的（`SYN…`、`測試…`），標示 SYNTHETIC；DD-SRC-10 的原始檔的值沒有進入 repo、測試、本 worklog 或回覆（本 worklog 只有計數與形狀）。本 worklog 的 PASS 只指本 Ticket 的合成測試；沒有任何 E1 Lite／E2 的結果。

### 8.8 私有資料、憑證與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；搜尋都指定 `src/`、`tests/`、`docs/` 下的明確路徑。**一次操作上的事項（C-8）**：為了看 `pyproject.toml` 與 `tests/conftest.py`，執行了一次不帶參數的 `ls`（repo 根目錄），輸出列出了根目錄的項目名稱，其中包含 `data` 這個名稱本身；沒有列出、讀取或探測 `data/` 之內的任何東西。
- 沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；模組沒有網路的匯入。沒有呼叫 GitHub。
- 沒有憑證。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4、H-3 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-8 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **`24:00` 的寫法**：真實檔有 845 筆 `00:00-24:00` 與 12 筆關在 `24:00`。§12.3 的 24 小時寫法沒有 `00:00-24:00`，`HH:MM` 的時是 00～23（D-63-3），所以它們都是 null；加上 1 筆空白，null 是 858／1,967 ＝ 43.6%，超過 W-SRC-STATIONS-CONVERT 的 20% 停止條件。**問題**：`00:00-24:00`（以及 `HH:MM-24:00`）是否加入封閉的寫法——前者是 24 小時、後者是營業到午夜？（ISO 8601 允許 `24:00` 表示一天的結束；本 Executor 依「不猜測」沒有加入） | **Design Authority**（W-SRC-STATIONS-CONVERT 之前；接受時以 CL 與 targeted correction 加入） |
| **C-2** | **`營業中` 的值是 `1` 與 `3`**（1,960 與 7 筆）：`3` 不在封閉對照中，依 §12.3 的原文**整份檔被拒絕**（`operating_values`）。`3` 的語義 NOT VERIFIED（可能是暫停營業，這 7 筆的國道都是 0、營業時間都有值）。另外 D-63-2：只有一個值的檔也被拒絕 | **Design Authority**（W-SRC-STATIONS-CONVERT 之前；`3` 的對應需要依據，例如資料集的說明） |
| **C-3** | **服務區的核對**：14 筆站名含「服務區」，其中 **2 筆 `國道高速公路` 是 0**，依 §12.3 的原文**整份檔被拒絕**（`service_area`）。這 2 筆可能是名稱含「服務區」而不在國道上的站，也可能是欄位錯誤；NOT VERIFIED | **Design Authority**（W-SRC-STATIONS-CONVERT 之前） |
| C-4 | **`evidence` 參數的型別**（D-63-5）：讀為 `bool`。另一種讀法是呼叫者提供 Evidence；§12.3 (5) 已寫定 Evidence 的內容，所以本 Executor 採開關。`evidence=False` 而有營業時段時，`compute_fuel_plan` 對有資料的計畫加油站會拒絕（fail closed，不是 fail open） | Reviewer；必要時 Design Authority |
| C-5 | **跨午夜的前一段**（D-63-4）：`[00:00, 關)` 假設前一天晚上同樣營業（每日一段的規則）；到達的時間窗跨過午夜時，FU-4 不會在兩段之間合併（在規劃日期內的一日行程不影響） | Reviewer（資訊） |
| C-6 | **`snapshot_at` 是取得日期的 00:00**（D-63-6），不是實際下載的時刻（W-SRC-STATIONS 記為 11:17 `+08:00`） | Reviewer |
| C-7 | `NOTE` 與 `attribution` 的文字是本 Executor 依 §12.3 (4) 寫的；README 與介面要引用 `attribution` 屬之後的 work item | Reviewer（資訊） |
| C-8 | **一次不帶參數的 `ls`**（第 8.8 節）：輸出含根目錄的 `data` 這個名稱；沒有探測其內容 | Orchestrator（資訊） |
| C-10 | **主 checkout 的完整 pytest 不穩定**：其他 session 在執行期間修改追蹤中的檔（SRC-8 的 `cwa.py` 等；之後又有 `plan/`、`planner/`、`validator/`），權威的執行改在 `c7d29f9` 的乾淨 worktree（第 8.4 節）。並行度 2 時，派工者的完整套件也建議以 commit 建立的 LF worktree 執行 | Orchestrator（資訊） |
| C-9 | **Issue #63 的內文沒有讀回**；以 SPEC-SRC §5.0、§12.3、§13 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | C-1～C-3 的裁決；W-SRC-STATIONS-CONVERT 在它們處理之前執行會依 §12.3 停止 | Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `c7d29f9`；SHA-256 是 `git show c7d29f9:<path> | sha256sum`，LF）：
  - `src/moto_copilot/sources/stations.py`：`2380b12727d9e50b3591e691173fc13bd839022bd449b5927229dbb83311ea76`
  - `tests/test_sources_stations.py`：`651d234d3e3c212aba3367fc01f8d478f4b0835d02481bc76a2cfc230a5dfc2f`
- 新增：本 worklog `docs/governance/records/worklog/issue-63.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`c7d29f9`（parent `05e04e9`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、其他 session 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`。
- 沒有把 DD-SRC-10 的原始檔的任何站點資料寫進 repo、測試、本 worklog 或回覆；沒有修改、複製或移動原始檔；沒有以真實檔執行 `convert_cpc`、沒有寫出 `sources/snapshots/` 的快照（W-SRC-STATIONS-CONVERT）。
- 沒有修改 `sources/__init__.py`、其他 `sources/` 模組、`tests/test_sources_fuel_val2.py`、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/`；沒有在 `tests/fixtures/` 下新增任何檔。
- 沒有修改或讀取 GitHub Issue #63；沒有修改 run record。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節；C-1～C-3 的現行實作依 §12.3 的原文（fail closed）。

## 13. Correction（cycle 1，CL-SRC-22～24）

本節依 Orchestrator 的 targeted correction 指示追加（run record 事件 193；R1 之前，仍是 cycle 1）；上文沒有改動。與上文不一致時以本節為準（上文第 10 節的 C-1～C-3 由本節處置）。

### 13.1 Contract reference 與 binding

- 依據：`docs/governance/records/decisions/derivation-spec-src.md` §13 的 **CL-SRC-22、CL-SRC-23、CL-SRC-24** 與 targeted correction **K-1～K-4**（commit `976dfa4`）。本 Executor 讀了該段全文。之後在同檔追加的 CL-SRC-25～27（`cfd410e` 之前，0 行刪除）只涉及 SRC-4、SRC-9 與探測，不涉及 SRC-6。
- 範圍：只修改 `src/moto_copilot/sources/stations.py`、`tests/test_sources_stations.py` 與本 worklog。
- 起點：派工時 HEAD `d94f2df`；correction commit 的 parent 是 `cfd410e`（之間只有 `docs/governance/records/` 的 commit）。主 checkout 中其他 session（WX-3）未 commit 的 `plan/`、`planner/`、`validator/` 與其測試的修改不是本 Ticket 的，沒有修改、沒有 stage。
- 角色與 binding：同第 2 節（`gov-executor`，agentId `af41785f76f2df7da`，續派）。自我觀測（不是派工者的正式核對）：寫本節時 {(`claude-opus-5-5`, `high`): 239 則}，只有一個元素。沒有派工任何 subagent 或 bounded assignment。
- DD-SRC-10 的原始檔在 correction 期間**沒有再讀**；`convert_cpc` 沒有以真實檔執行。

### 13.2 Work performed（`stations.py`）

| K | 實作 |
| --- | --- |
| K-1（CL-SRC-22） | `_clock` 加上 `closing`：只有關的時刻可以是 `24:00`（`2400`），而且分必須是 `00`。`00:00-24:00`／`0000-2400` → `{"kind": "all_day"}`；`HH:MM-24:00`／`HHMM-2400` → `{"kind": "daily", "open": HH:MM, "close": "00:00"}`，與「關在 `00:00`」同一條規則（一段，到次日 00:00）。開的時刻仍是 00～23；開與關相同仍是 null；兩種寫法混用、空白與其他寫法仍是 null。快照中的規則形式不變（`24:00` 不寫進快照），`_check_rule` 不需要修改 |
| K-2（CL-SRC-23） | 新常數 `UNKNOWN_OPERATING_VALUES = ("3",)`。檔中的值必須都在營業、不營業與 `3` 之中，而且至少有一個營業的值；否則 `operating_values`。§12.3／D-63-2 的「恰為兩個值」移除（只有一種營業值的檔被接受；依 CL-SRC-23 (2) 的原文，混用兩種營業的寫法也被接受，C-11）。`3` 的站列入，`hours_rule` 是 null（不論 `營業時間`）。不營業照舊 `not_operating` |
| K-3（CL-SRC-24） | 名稱含「服務區」而 `國道高速公路` 是 0 的筆不列入、計入 `excluded_service_area_unflagged`（快照的新鍵，只有計數）；不標成 `on_freeway`。旗標 1 照舊；名稱不含「服務區」由旗標決定。整份拒絕的原因 `service_area` 從 `FAILURE_REASONS` 移除（不再發生）。同時是未標示的服務區且座標超出範圍的筆，只計一次，計為服務區（D-63-14）。`record_count` ＝ 站數＋`excluded_out_of_bounds`＋`excluded_service_area_unflagged`，讀取快照時核對（新計數必須是 int、非負） |
| 說明文字（H-3） | 模組說明與 `NOTE` 加上：`3` 是狀態不明，營業時間 null；未標示的服務區不列入、只計數；`3` 的意義沒有驗證。原有的句子不變 |

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-63-14 | 未標示的服務區的判斷在座標範圍之前，所以兩者都成立的筆計為服務區、不重複計數 | CL-SRC-24 (2) 的計數供 W-SRC-STATIONS-CONVERT 的 10 筆停止條件使用；一筆只計一次，總數仍等於 `record_count` |
| D-63-15 | `24:00` 在 `hours_rule` 中正規化成 `00:00` 的關，快照不出現 `24:00` | CL-SRC-22 (1)「與 D-63-3 中『關在 `00:00`』的處理相同」；快照的格式與檢查不變 |
| D-63-16 | `營業中` 的集合包含被排除的筆（同 D-63-8） | CL-SRC-23 (2)「檔中的值必須都在其中」 |

### 13.3 AC → test（K-1～K-4）

| K | 內容 | 測試（`tests/test_sources_stations.py`） | 判定 |
| --- | --- | --- | --- |
| K-1 | `00:00-24:00`、`0000-2400` 是 24 小時（四種分隔符號） | `test_k1_00_00_to_24_00_is_all_day[8]` | PASS |
| K-1 | `HH:MM-24:00`、`HHMM-2400` 是營業到當日結束，與關在 `00:00` 相同 | `test_k1_a_close_of_24_00_is_one_interval_to_the_end_of_that_day[20]`；`test_k1_the_fu6_intervals_of_the_24_00_forms`（`[06:00, 次日 00:00)`、`[00:00, 次日 00:00)`）；`test_k1_a_station_open_until_24_00_is_open_late_and_closed_early`（`compute_fuel_plan`：23:30 OPEN、05:00 CLOSED） | PASS |
| K-1 | 仍是 null，各自一個案例：`24:00` 作為開（`24:00-06:00`、`2400-0600`、`24:00-22:00`、`24:00-00:00`）、`24:00-24:00`、`2400-2400`、`24:01`／`24:30`／`24:59`／`2401`／`25:00` 作為關、`HH:MM` 與 `HHMM` 混用（4 種）、空白、`     -     `、前後空白、破折號前後空白、帶秒、只有時、一位數的時、破折號、全形冒號、兩段 | `test_k1_every_other_24_form_is_still_null[26]`（`hours_rule`、快照與 `station_inputs` 三處都是 null）；`test_h4_every_other_hours_value_has_no_hours_data` 中原有的 `24:00-06:00`、`24:00-24:00` | PASS |
| K-2 | `3` 的站列入、營業時間 null（不論 `營業時間`） | `test_k2_a_station_with_3_is_listed_without_hours_data_whatever_its_hours_say[8]`；`test_k2_the_unknown_operating_values_are_the_ones_of_the_clarification` | PASS |
| K-2 | 封閉的值且至少一個營業值：接受（含只有一種值） | `test_k2_the_closed_values_with_at_least_one_operating_value_are_accepted[10]` | PASS |
| K-2 | 沒有營業值或有其他值：整份拒絕 | `test_ac1_other_operating_values_refuse_the_whole_file[20]`（改寫後；含 `("3",)`、`("3", "0")`、`("1", "3 ")`、`("1", "３")`、`("1", "2")`、`("1", "4")`、`("1", "未知")`）；`test_ac1_an_empty_array_has_no_operating_values_and_is_refused`（不變） | PASS |
| K-2 | 規則 2 對 `3` 的站是 UNKNOWN `R2_STATION_HOURS_UNKNOWN`（`NO_SOURCE`），不是 PASS——以既有的 `sources.fuel.compute_fuel_plan` 與 `validator.judge_rule2` 在合成輸入上證明一次；同一站改為 `1` 時是 PASS `R2_FUEL_OK`（對照） | `test_k2_rule_2_is_unknown_for_a_station_with_3_and_never_pass`（RuleResult 通過 `plan.validate_rule_result`） | PASS |
| K-3 | 旗標 0 的服務區不列入、計數；旗標 1 照舊 | `test_ac1_an_unflagged_service_area_station_is_left_out_and_counted`、`test_ac1_every_name_that_contains_the_word_is_checked[4]`（改寫後）；`test_ac1_an_unflagged_service_area_out_of_the_bounds_is_counted_once_as_a_service_area`（改寫後）；`test_k3_flagged_unflagged_and_other_stations_together`；`test_ac1_a_name_without_the_word_is_not_checked[4]`（不變） | PASS |
| K-3 | 計數只是數字，不含站名或代號；不標成國道 | `test_k3_the_count_holds_no_name_or_code` | PASS |
| K-3 | 計數在版本的內容範圍中；快照讀取時核對 | `test_k3_the_count_is_part_of_the_version_and_the_synthetic_file_has_none`；`test_file_a_snapshot_that_breaks_the_format_is_refused_everywhere` 新增 `[unflagged count]`、`[unflagged negative]`、`[unflagged a bool]` | PASS |
| H-3 | `NOTE` 與模組說明寫明新的規則 | `test_k_the_note_and_the_module_state_the_corrected_rules` | PASS |
| K-4 | 改寫的既有斷言逐一列出 | 第 13.4 節 | — |

### 13.4 改寫的既有斷言（K-4，CL-SRC-13 的原則）

只改到 CL-SRC-22～24 所需；其他既有斷言沒有改動或刪除（`git diff 2d0fead^ 2d0fead -- tests/test_sources_stations.py` 中被刪除的行只有下列各處）。

| # | 位置 | 原斷言 | 改為 | 依據 |
| --- | --- | --- | --- | --- |
| E-1 | `test_ac1_a_service_area_station_must_be_a_freeway_station` → 改名 `test_ac1_an_unflagged_service_area_station_is_left_out_and_counted` | 旗標 0 的服務區使整份 `service_area` | 該站不在站清單、`excluded_service_area_unflagged == 1`、`excluded_out_of_bounds == 0`、`record_count` 相加；旗標 1 的 `on_freeway is True` 照舊 | CL-SRC-24 (2)、(4) |
| E-2 | `test_ac1_every_name_that_contains_the_word_is_checked[4]` | 旗標 0 → `service_area`；旗標 1 → `on_freeway is True` | 旗標 0 → 站清單只有其他站、計數 1；旗標 1 → `on_freeway is True` 且計數 0 | CL-SRC-24 (2)、(3) |
| E-3 | `test_ac1_the_service_area_check_also_covers_a_station_left_out_by_the_bounds` → 改名 `test_ac1_an_unflagged_service_area_out_of_the_bounds_is_counted_once_as_a_service_area` | 範圍外的旗標 0 服務區也使整份 `service_area` | 計數 1（服務區）、範圍外 0、`record_count` 相加 | CL-SRC-24；D-63-14 |
| E-4 | `test_ac1_other_operating_values_refuse_the_whole_file` 的參數 | 20 組，含現在被接受的 `("1",)`、`("營業中",)`、`("1", "營業中")`、`("1", "0", "N")`、`("1", "Y", "0")`、`("1", "3")`、`("1", "0", "3")` | 這 7 組移到 `test_k2_the_closed_values_with_at_least_one_operating_value_are_accepted`；其餘 13 組照舊；另加沒有營業值的 `("3",)`（原為 `("3", "0")` 等已有）、`("3", "N", "暫停營業")` 與其他值 `("1", "3 ")`、`("1", "３")`、`("1", "2")`、`("1", "4")`、`("1", "未知")`，仍是 20 組 | CL-SRC-23 (2) |
| E-5 | `test_errors_the_reasons_are_closed` | `FAILURE_REASONS` 含 `service_area` | 不含（四個） | CL-SRC-24 (4)：不再整份拒絕 |
| E-6 | `test_errors_a_failure_raised_while_the_caller_handles_another_error_has_no_cause_or_value` | 以旗標 0 的服務區產生失敗 | 以不在封閉對照中的 `營業中` 值（含標記）產生失敗；斷言不變 | 原輸入不再失敗 |
| E-7 | `test_ac4_runtime_convert_query_and_text_touch_no_environment_and_no_file` 的失敗輸入 | 旗標 0 服務區的單筆檔 | 只有 `3` 的單筆檔（沒有營業值，仍拒絕）；斷言不變 | 原輸入不再失敗（CL-SRC-23、24） |
| E-8 | `NULL_HOURS`（`test_h4_every_other_hours_value_has_no_hours_data`） | 含 `00:00-24:00`、`0000-2400`、`06:00-24:00` | 這 3 個移除（現在是封閉寫法，見 K-1 的測試）；其他 66 個照舊 | CL-SRC-22 (1) |
| E-9 | `test_h4_unknown_hours_are_never_open_at_any_time_of_day` 的輸入 | 以 `00:00-24:00` 作為不明的寫法之一 | 改為 `24:00-06:00`（CL-SRC-22 (2) 仍是 null）；斷言不變 | CL-SRC-22 |

另外在測試檔的模組說明加了兩行（指向本 correction 的測試），不是斷言。

### 13.5 Self-verification

- `tests/test_sources_stations.py`：**`484 passed`**（主 checkout；也在下述 worktree 中以 `--basetemp tests/.basetemp-src63k`（tree 之內，執行後刪除）通過，預設的暫存根目錄 `C:\Users\yotsu\AppData\Local\Temp`（repo 之外）也通過）。
- **突變**：`…/scratchpad/src63/mut/mutate_k.py`（SHA-256 `00a9192e9ac8a9f26aae55464838b53d75a15f56c7c1ff068322be0023039102`）。做法同第 8.2 節，另加一步：複本中 `src/` 下凡是主 checkout 與 HEAD 不同的檔（其他 session 未 commit 的 8 個 `plan/`、`planner/`、`validator/` 檔）都以 `git show HEAD:<path>` 還原，所以複本只有 `stations.py` 與 HEAD 不同。未突變的複本 `484 passed`。**主 checkout 的檔案從未被修改**（腳本斷言 `stations.py` 的雜湊前後相同）。
- 結果：**61 個突變全部被抓到**。其中第 8.2 節的 43 個依新的程式重新定位後再執行（H4-03、H4-08、H4-13、H4-14、H4-30 的替換字串改到新的位置；H4-13、H4-14 的意思改為 K-3 的「旗標 0 的服務區被列入」「被標成國道」），另加 K-01～K-16 與 H3-09、H3-10。證據：`…/scratchpad/src63/mut/mutation-results-k.json`（SHA-256 `f5cad13d31a18400435499aa19955016150960e0847e4bc882b83763c7f836b9`；記錄了 `stations.py` `030c06e1…eaecd` 與測試檔 `c59a0ac3…d138c` 的 SHA-256，等於 commit `2d0fead` 中的 blob）。不進 git。

| # | 突變 | 抓到它的測試（第一個） |
| --- | --- | --- |
| K-01 | `00:00-24:00` 被當成 null | `k1_00_00_to_24_00_is_all_day` |
| K-02 | `24:00` 被接受為開的時刻 | `h4_every_other_hours_value…['24:00-06:00']` |
| K-03 | 關在 `24:xx`（任何分）都是當日結束 | `k1_every_other_24_form_is_still_null[24:01 as the close]` |
| K-04 | 每一個關在 `24:00` 都是 24 小時 | `k1_a_close_of_24_00_is_one_interval…` |
| K-05 | `24:00` 不被接受為關（又成為 null） | `k1_00_00_to_24_00_is_all_day` |
| K-06 | `3` 被當成營業（保留營業時間） | `k2_a_station_with_3_is_listed_without_hours_data…` |
| K-07 | `3` 被當成不營業 | `k2_a_station_with_3_is_listed_without_hours_data…` |
| K-08 | `3` 算作檔需要的營業值 | `other_operating_values…[('3',)]` |
| K-09 | `3` 被拒絕 | `k2_a_station_with_3_is_listed_without_hours_data…` |
| K-10 | 只有一種值的檔又被拒絕 | `k2_the_closed_values…[('1',)]` |
| K-11 | 沒有營業值的檔被接受 | `other_operating_values…[('0',)]` |
| K-12 | 不保留未標示服務區的計數 | `an_unflagged_service_area_station_is_left_out_and_counted` |
| K-13 | 未標示的服務區計為範圍外 | `an_unflagged_service_area_station_is_left_out_and_counted` |
| K-14 | 先判斷座標範圍、再判斷服務區 | `an_unflagged_service_area_out_of_the_bounds_is_counted_once…` |
| K-15 | 讀快照時允許負的計數 | `breaks_the_format…[unflagged negative]` |
| K-16 | 快照中沒有未標示服務區的計數（併入範圍外） | `an_unflagged_service_area_station_is_left_out_and_counted` |
| H4-13 | 旗標 0 的服務區被列入（K-3 的指定突變） | `an_unflagged_service_area_station_is_left_out_and_counted` |
| H4-14 | 旗標 0 的服務區被標成國道 | `an_unflagged_service_area_station_is_left_out_and_counted` |
| H4-03 | 開與關相同被接受 | `h4_every_other_hours_value…['06:00-06:00']` |
| H4-08 | 封閉對照以外的 `營業中` 值被接受 | `other_operating_values…[('1', '營業')]` |
| H4-30 | 不營業的判斷用營業的清單 | `the_synthetic_file_is_converted` |
| H3-09 | `NOTE` 不再寫 `3` 的營業時間是 null | `k_the_note_and_the_module_state_the_corrected_rules` |
| H3-10 | `NOTE` 不再寫未標示的服務區不列入 | `k_the_note_and_the_module_state_the_corrected_rules` |
| 其他 38 個 | 第 8.2 節表中其餘的 H4-xx、H3-xx（替換字串不變） | 都被抓到（逐項見 JSON） |

- **FM-6**（在下述 worktree）：`code_fingerprint` 16 個檔與 `FM-20261120-01.json` 完全相同；E1 分析計畫的雜湊相等；清單的規則 T 雜湊 `5fe7160c…829c`；`manifest_violations` 是 `[]`。
- 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。沒有讀取、列出或搜尋 `data/`、`.env`；**沒有在 repo 根目錄執行 `ls`**；搜尋都指定明確路徑。沒有網路、API 或 LLM 呼叫。

### 13.6 完整 pytest（權威的執行）

- 以 `git -c core.autocrlf=false worktree add --detach D:/nchu/2026/AIoT/git_repository/pt63 2d0fead` 建立的乾淨 LF worktree（repo 之外；`git status` 是空的；`ls-files --eol` 確認 `w/lf`）。
- **venv 的做法（C-12）**：派工要求在 worktree 中建立 `jsonschema==4.26.0 pytest==9.2.0 streamlit==1.67.0` 的 venv。以 pip 安裝需要連到套件庫，與本派工的「沒有網路」衝突，所以改為**離線**：以主 checkout `.venv` 的基底直譯器（`Python311`，3.11.2）執行 `python -m venv --without-pip pt63/.venv`，在它的 `site-packages` 放一個 `.pth`，指向主 checkout `.venv` 中已安裝的套件。核對：`sys.prefix` 是 `pt63\.venv`；三個套件的版本恰為 `4.26.0`、`9.2.0`、`1.67.0`；不加 `src` 時 `moto_copilot` 找不到（主 `.venv` 沒有安裝本專案），所以受測的程式只有 worktree 的 `src/`（FM-6 的核對印出 `pt63\src\moto_copilot\__init__.py`）。暫存根目錄是預設的 `C:\Users\yotsu\AppData\Local\Temp`（repo 之外）。
- 指令：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（worktree 中）；2026-11-28 14:14:19 開始、14:23:18 結束（+08:00）；結束時 HEAD 仍是 `2d0fead`、`git status` 仍是空的。
- 結果：**`14975 passed in 536.79s (0:08:56)`**，exit 0；FAILED、ERROR、skipped、xfail、xpass 的計數都是 0。輸出 `…/scratchpad/src63/full-pytest-k.txt`（SHA-256 `28909aa32dd1890806075e87a96cb7588c9ebc4f454cb2ee22f2f03e9904e8ad`，不進 git）。之後以 `git worktree remove --force` 移除 worktree（`--force` 是因為 worktree 中有被忽略的 `.venv`），目錄已不存在。

### 13.7 Concerns 的處置與新的 concerns

| # | 狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-22**；K-1 實作 | §13.2、§13.3 |
| C-2 | **由 DA 寫定為 CL-SRC-23**；K-2 實作（D-63-2 由 CL-SRC-23 (2) 取代） | 同上 |
| C-3 | **由 DA 寫定為 CL-SRC-24**；K-3 實作 | 同上 |
| C-4～C-10 | 不變（交 Reviewer 或資訊） | 第 10 節 |
| C-11（Reviewer；必要時 DA） | CL-SRC-23 (2) 取代了「恰為一組」，所以同一檔中混用兩種營業的寫法（例如 `1` 與 `營業中`）現在被接受（測試 `("1", "營業中")`、`("是", "否", "3", "暫停營業")`）；本 Executor 依原文，不另外限制 | CL-SRC-23 (2) |
| C-12（Orchestrator） | 完整 pytest 的 venv 是離線的（`.pth` 指向主 `.venv` 已安裝的同版本套件），不是以 pip 在 worktree 中安裝；理由是禁止網路 | §13.6 |
| C-13（DA，資訊） | `excluded_service_area_unflagged` 與 `excluded_out_of_bounds` 不重疊（D-63-14）；W-SRC-STATIONS-CONVERT 的 10 筆停止條件讀前者 | D-63-14 |

### 13.8 Artifacts 與 commit

- Correction commit（受審 subject 改為 cycle 1 的 `c7d29f9`＋`2d0fead`）：**`2d0fead`**（parent `cfd410e`）；只含 `src/moto_copilot/sources/stations.py`（`030c06e15c62a09d797e14248205e9665e669b1ec3651b8d4b83cfbd4a7eaecd`）、`tests/test_sources_stations.py`（`c59a0ac3acab71fdf03e4ef116b2611be192e417193c241c718bfd99529d138c`）；SHA-256 是 `git show 2d0fead:<path> | sha256sum`，LF。
- 本節（record-only）：之後的 commit，hash 由 return 記錄。
- 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -m … -m … -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、其他 session 的檔。沒有 push。

### 13.9 Remaining work

- Independent R1（cycle 1）由 Orchestrator 派工；受審的範圍是 `c7d29f9` 與 `2d0fead`。
- W-SRC-STATIONS-CONVERT 依 CL-SRC-22～24 記錄 `00:00-24:00` 的筆數、營業到當日結束的筆數、`營業中` 為 `3` 的筆數與 `excluded_service_area_unflagged`；20% 與 10 筆的停止條件。
- Push、PR、合併保留給 acceptor（RB-1）。

## 14. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 199、200 之後，HEAD `114b84c`）；上文沒有改動。與檔首「狀態」列及第 10、13.7 節不一致時以本節為準。

### 14.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-63-c1-r1.md`（commit `a4d2f77`，SHA-256 `d8d57acda3162b3836fad306c33c9fecdbb9b338e1c17ad483303fdce0111991`）；`primary_reviewer`：agy `gemini-4-neon-medium`（fresh，worktree `ag63r1`，HEAD `ddf76b8`，BASE `05e04e9`）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行執行目標測試兩次（`tests/test_sources_stations.py` 與 `tests/test_sources_fuel_val2.py`，`766 passed`；第二次以 `-rxX` 確認 0 skipped、0 xfail、0 xpass）、檔案雜湊核對（兩檔都等於第 13.8 節）、FM-6 的核對（16 個檔相同，`manifest_violations` 是 `[]`）、私有資料閘門（0），以及 14 項獨立的突變（涵蓋 CL-SRC-22～24、H-4、H-3、FP-1／FP-2、C-5、C-6、C-13；14 項都被抓到）。
- Reviewer 記為 NOT VERIFIED 的項目（record 第 6 節）：R1 派工與 Executor 本 cycle 的 binding 證據（由派工者核對；run record 事件 200 記錄 Executor `af41785f76f2df7da` 是單一值，agy 的 session 只有 `gemini-4-neon-medium`）；完整 pytest（agy 只執行目標測試；本 worklog 第 13.6 節的 `14975 passed` 是 Executor 在 `2d0fead` 的乾淨 worktree 的證據）；真實 dataset 6065 檔的轉換結果（W-SRC-STATIONS-CONVERT）；`license` 代碼 `1` 與 `營業中` 值 `3` 的語義。
- **最終受審 subject：`c7d29f9`（初始實作）＋`2d0fead`（R1 前的 targeted correction，CL-SRC-22～24 的 K-1～K-4）**，只含 `src/moto_copilot/sources/stations.py`（`030c06e15c62a09d797e14248205e9665e669b1ec3651b8d4b83cfbd4a7eaecd`）與 `tests/test_sources_stations.py`（`c59a0ac3acab71fdf03e4ef116b2611be192e417193c241c718bfd99529d138c`）。R1 之後沒有 correction，subject 不變；`2d0fead..114b84c` 對這兩檔沒有差異，之後本 Ticket 的 commit 只有本 worklog（`ca79463`、`7cabaac` 與本節）。

### 14.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-22**：`24:00` 只作為關的時刻；`00:00-24:00`（`0000-2400`）是 24 小時，`HH:MM-24:00`（`HHMM-2400`）是營業到當日結束。**由 correction `2d0fead` 的 K-1 實作**；R1 逐項核對 | `derivation-spec-src.md` CL-SRC-22（`976dfa4`）；本 worklog 第 13 節；`issue-63-c1-r1.md` 第 3 節 |
| C-2 | **由 DA 寫定為 CL-SRC-23**：`3` 是營業狀態不明，列入、營業時間 null，規則 2 UNKNOWN；值是封閉對照或 `3`，至少一個營業值；只有一種值被接受。**由 K-2 實作**（含 `R2_STATION_HOURS_UNKNOWN` 的證明） | CL-SRC-23（`976dfa4`）；第 13 節；R1 第 3 節 |
| C-3 | **由 DA 寫定為 CL-SRC-24**：名稱含「服務區」而旗標 0 的站排除並計為 `excluded_service_area_unflagged`，不標成國道，不再整份拒絕。**由 K-3 實作** | CL-SRC-24（`976dfa4`）；第 13 節；R1 第 3 節 |
| C-4 | **Within contract**（R1 判定）：`station_inputs` 的 `evidence` 是 keyword-only、必傳的 `bool` 開關；缺 Evidence 時下游 `compute_fuel_plan` fail closed | `issue-63-c1-r1.md` 第 4 節 |
| C-5 | **Within contract**（R1 判定）：跨午夜在規劃日期拆成 `[00:00, 關)` 與 `[開, 次日 00:00)` | 同上 |
| C-6 | **Within contract**（R1 判定）：`snapshot_at` 是取得日期的 `00:00:00+08:00` | 同上 |
| C-7 | 資訊；已結：`NOTE` 與 `attribution` 的文字依 §12.3 (4)，R1 的 H-3 核對沒有 finding；README 與介面引用 `attribution` 屬之後的 work item | `issue-63-c1-r1.md` 第 3、5 節 |
| C-8 | 資訊；Orchestrator 已知悉並記為程序偏離、沒有安全影響（一次不帶參數的 `ls` 輸出含根目錄的 `data` 名稱，沒有探測其內容）。之後的派工（correction，事件 193）明文禁止在 repo 根目錄執行 `ls`；correction 與 P8 期間沒有再發生 | run record 事件 192 |
| C-9 | 資訊；已結：Reviewer 以 run record 核對 Issue 內文的雜湊相符 | `issue-63-c1-r1.md` 檔首 |
| C-10 | 資訊；已結：完整 pytest 以受審 commit 的乾淨 LF worktree 為準（cycle 1 的兩次：`c7d29f9` `14895 passed`、`2d0fead` `14975 passed`） | 本 worklog 第 8.4、13.6 節 |
| C-11 | **Within contract**（R1 判定）：CL-SRC-23 (2) 取代「恰為一組」，混用兩種營業的寫法被接受；封閉集合外的值仍整份拒絕 | `issue-63-c1-r1.md` 第 4 節 |
| C-12 | 資訊；Orchestrator 已記入 run record 事件 199（完整 pytest 的 venv 是離線的，`.pth` 指向主 `.venv` 已安裝的同版本套件，因為禁止網路） | run record 事件 199 |
| C-13 | **Within contract**（R1 判定）：同時是未標示服務區且座標超出範圍的筆只計一次，計為 `excluded_service_area_unflagged`；`record_count` 的不變式成立，也不低估 10 筆的停止條件 | `issue-63-c1-r1.md` 第 4 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 14.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-63-1（CL-SRC-22） | W-SRC-STATIONS-CONVERT 的 worklog 記錄：24 小時之中 `00:00-24:00`（含 `0000-2400`）寫法的筆數，以及營業到當日結束（`HH:MM-24:00`、`HHMM-2400`）的筆數 | W-SRC-STATIONS-CONVERT 的 Executor |
| TI-63-2（CL-SRC-23） | 同一 worklog 記錄 `營業中` 為 `3` 的筆數；**20% 的 `null` 停止條件不變，`3` 的站計入 `null`**；超過 20% 時停止並 route 至 DA | W-SRC-STATIONS-CONVERT 的 Executor；超過時 DA |
| TI-63-3（CL-SRC-24） | 同一 worklog 記錄 `excluded_service_area_unflagged`（只有計數，不記站名或代號）；**超過 10 筆時停止並 route 至 DA**（預期是 2） | W-SRC-STATIONS-CONVERT 的 Executor；超過時 DA |
| TI-63-4（DD-SRC-8、D-15） | W-SRC-STATIONS-CONVERT 先核對原檔的 SHA-256（`f5fc0551…7e9d`），以 `convert_cpc` 轉換、`write_snapshot` 寫出 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`，並以 `read_snapshot` 讀回核對 | W-SRC-STATIONS-CONVERT 的 Executor |
| TI-63-5（C-7） | README 與介面引用快照的 `attribution` | 之後的 work item（DA derive 的範圍） |

### 14.4 NOT VERIFIED

| 項目 | 現況 | Required authority |
| --- | --- | --- |
| `營業中` 的值 `3` 的意義 | 依 CL-SRC-23 當成「營業狀態不明」處理（列入、營業時間 null）；資料集或提供機關的說明沒有查證（禁止網路） | Design Authority（若日後需要查證） |
| 資料集 `license` 代碼 `1` 對應的條款名稱 | 快照的 `licence` 與 `attribution` 依 §12.3 (4) 寫「政府資料開放授權條款－第1版」；代碼與名稱的對應沒有查證（W-SRC-STATIONS 的 C-7） | Design Authority（若日後需要查證） |

### 14.5 Remaining work

- Executor 的工作已完成。完整 pytest 由派工者在 P8 之後執行；本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 證據檔（第 8.2、13.5、13.6 節的突變結果與完整 pytest 的輸出）在寫本節時仍在本 Executor 的 scratchpad（`…/scratchpad/src63/`），不進 git；scratchpad 可能被系統清除，它們的 SHA-256 已記在上文。
- 本節的 commit 只含本 worklog。
