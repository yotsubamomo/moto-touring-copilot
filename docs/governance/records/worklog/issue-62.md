# Worklog — Issue #62（SRC-5）：暮光終（`src/moto_copilot/sources/dusk.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | SRC-5（GitHub Issue #62），SPEC-SRC v2 的 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-src.md` 第 12 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 170 是本次派工；第二階段（約 12/9）的關鍵路徑。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-4**（判定 3.4 第 3 項：日照工具在資料缺漏、失敗時回報 UNKNOWN 而不補值）；依 SPEC-SRC §12.3 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `19e5117` 完成，完整 pytest `14160 passed`：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-5、C-6 交 DA，其餘是 Reviewer／Orchestrator 的資訊） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `c7e4e93`；工作期間其他 session 在同一 checkout 加了 record-only 的 commit（到 `a0e5fec` 為止，`git diff --name-only c7e4e93 a0e5fec` 只有 `docs/governance/records/` 下的檔）。工作期間 `git status --short` 另有其他 session 未追蹤的 `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/`（SPEC-WX 的 WX-1，不是本 Ticket 的）與 `docs/review/ui-delta-review-20261120.zip`，都不 stage |
| 受審 subject | 實作 commit **`19e5117`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-SRC v2 → Issue #62。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show <commit>:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 2026-11-17 針對 `873e37a` 接受） | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`cc88e6f` 與 `a0e5fec` 相同） |
| Spec | SPEC-SRC v2，`docs/governance/records/decisions/derivation-spec-src.md`：Ticket 的表在 commit `cc88e6f`（`26b787a9473007493d32849bbb8e2ecd8b5de59eed3032eaed95ec28bdb48ccd`）；CL-SRC-15 在 `1b6ba74`，工作時的版本 `a0e5fec`（`7d5e6c6624e90904391b9601cfe3320ac0af3ec4a84cc5e6dee16be55da16f13`）。`git diff cc88e6f a0e5fec` 只在檔尾加了第 13 節（CL-SRC-13～15），§5.0、§12 沒有改動 | 見左 |
| 引用的 Spec 段落 | SPEC-001 4.6（`evidence_ids`：沒有可用的來源時是空清單）、4.11（Evidence）、第 5 節規則 1 的 `R1_DUSK_UNAVAILABLE`、第 6 節（TB-4、`EV-DUSK` 是 `live_api` 或 `snapshot`）（`docs/spec/SPEC-001-plan-schema.md`）；SPEC-PLN TL-1、TL-5（`derivation-spec-pln.md`） | SPEC-001 `8de283b6fba6810e9bacd69953f4fd1e458f36d5dc294f4d825e5da11fc38f46` |
| Acceptor 決定 | `decision-20261127-acceptor-authorizations.md`（D-3、D-17；本 Ticket 沒有網路） | `a0e5fec`：`f8db6deb4e7acaead28d214e5cfea1aade529147a80435ac1e1879a47eb41b91`（`cc88e6f` 之後只有新增的段落） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #62：SPEC-SRC §5.0＋§12.3 的 SRC-5 表＋引用行 | Body UTF-8 SHA-256 `29ec08845728174249556484100c4aa1ed4a15df2bfdddc0d45a2d604e56ab55`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入；C-8），以 SPEC-SRC §5.0、§12.3 與 §13 的原文工作；CL-SRC-15 取代 Issue 內文的「檔」列 |

適用於 SRC-5 的契約內容：§5.0 的禁令、不得修改的位置與共通的充分證據要求；§11 的 CL-SRC-1～CL-SRC-12（特別是 CL-SRC-2：頂層 `success` 不是 `"true"` 是失敗；CL-SRC-9：原始回應是權威）；§12.1 的 E-4；§12.2 的 DD-SRC-7（`A-B0062-001` 的 `EndCivilTwilightTime`，依 `CountyName` 與 `Date`）、DD-SRC-9（允許集合由 SRC-7 加入）、DD-SRC-10（唯讀原始檔，只確認鍵名與值的格式）；§12.3 SRC-5 表的範圍 (1)～(3)、檔、AC(1)～(4)、依賴、H-4；§13 的 CL-SRC-13、CL-SRC-14（第 (4) 項：呼叫者傳入 `str` 的日期與名稱；本 Ticket 不送請求）、**CL-SRC-15**（合成的回應寫在本 Ticket 自己的測試檔中，不放 `tests/fixtures/sources/`）。

**派工的追加限制**：只新增或修改 `src/moto_copilot/sources/dusk.py`、`tests/test_sources_dusk.py`（必要時新目錄 `tests/fixtures/sources_dusk/`，手寫）與本 worklog；只用合成資料（虛構的縣市、2031 年的日期）；沒有任何網路請求；不讀 `.env`；DD-SRC-10 的原始檔 `../cwa-probe-raw/run2/01-A-B0062-001.json` 唯讀、只確認鍵名與值的格式，值不得進 repo、fixture、worklog 或回覆；H-4 的突變證據只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a4b7736e2443bc864`（`agent-a4b7736e2443bc864.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: SRC-5 (#62)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 126 則}，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§12.3 SRC-5 表與 CL-SRC-15 允許的檔）：

- `src/moto_copilot/sources/dusk.py`：`parse_dusk_table`、`dusk_for`、`no_source`、`source_error`、`table_to_json`、`table_from_json`、`write_table`、`read_table`；型別 `DuskDay`、`DuskCounty`、`DuskTable`、`DuskError`；常數 `DATASET_ID`、`DATA_MODES`、`FAILURE_REASONS`、`NOTE`、`SOURCE_NAME`。只匯入標準函式庫（`json`、`re`、`dataclasses`、`datetime`、`pathlib`）、`moto_copilot.contracts.freeze_manifest`（`parse_strict_json`、`rule_b_sha256`、`write_text_once`）與 `moto_copilot.planner.types`（`DuskInput`，與 `road_events.py` 匯入 `RoadEventsInput` 的做法相同）。
- `tests/test_sources_dusk.py`（collect 為 **230 個測試**）。

**沒有新增 fixture 檔**：合成回應全部在測試檔內產生（`synthetic_reply`、`reply_doc`、`county`、`entry`；CL-SRC-15 (2)）。`tests/fixtures/sources/` 與 `tests/fixtures/sources_dusk/` 都沒有建立或修改。

**沒有修改**：`src/moto_copilot/sources/__init__.py`、`fuel.py`、`cwa.py`、`road_events.py`、`forecast.py`；`tests/test_sources_fuel_val2.py`（`dusk.py` 已由 SRC-7 的 `0a184d8` 加入允許集合，DD-SRC-9）；`planner/`、`validator/`、`routes/`、`routing/`、`app/`；FM-6 的 16 個檔；`experiments/`；其他既有測試與 fixture；`pyproject.toml`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；其他 session 未追蹤的 WX-1 的檔。

**排除**（§2、§12.3）：取得涵蓋規劃日期的回應（日期的查詢參數由 SRC-7 提供、W-SRC-PROBE-2 送出）、路段或路線對應縣市（呼叫者給 `CountyName`）、E2 的凍結資料檔（W-E2-DATA）、任何真實請求。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的第 2.5、2.6、3.4～3.6、7 節；治理本文 §3.5、§3.7、§3.8 與 Implementation Profile §3～§5、§9；SPEC-SRC 第 1～5.0 節、第 11～13 節（含 CL-SRC-1～15、v2）；`decision-20261117-high-risk-categories.md` 第 3.4、5 節；SPEC-001 4.6、4.11、第 5 節規則 1 與第 6 節；SPEC-PLN TL-1；precedent：`sources/forecast.py`、`tests/test_sources_forecast.py`、worklog `issue-61.md`；探測的 worklog `20261128-src-probe.md` 的相關段落與摘要 `experiments/cwa_probe/results/probe-20261128-2.json`；原始碼（唯讀）：`planner/types.py` 的 `DuskInput`、`_evidence`、`check_tool_evidence`，`plan/validate.py` 的 `validate_evidence` 與 V-6、V-7，`plan/tables.py` 的 TB-4，`validator/rules.py` 的 `judge_rule1`，`sources/road_events.py`，`contracts/freeze_manifest.py` 的相關函式，`tests/test_sources_road_events.py`、`tests/test_integration_pln.py` 的相關段落。
2. **DD-SRC-10 的鍵名確認**（唯讀，第 8.1 節）。
3. 撰寫 `dusk.py`（第 6、7 節）與 `tests/test_sources_dusk.py`；第一次執行有 2 處測試本身的錯誤（第 8.2 節）。
4. Self-verification（第 8 節）：新測試、36 個突變（在 scratchpad 的複本上）、AST 與執行期的替身、`tmp_path` 在 repo 之內的執行、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
5. 本機 commit（實作與測試）`19e5117`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_sources_dusk.py`。合成回應：`synthetic_reply()`（`RAW`，解析成 `TABLE`），兩個虛構縣市 `測試縣甲`、`測試市乙`，日期 2031-03-08～2031-03-12，時刻都是虛構的；其餘案例以 `reply_doc`／`county`／`entry` 在測試中組成。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) 有值 | `HH:MM` 與 `HH:MM:SS` 都被接受；`civil_dusk` 是 `plan_date` 當天該時刻（`+08:00`），`evidence` 是 `EV-DUSK` | `test_ac1_the_synthetic_reply_is_parsed`（兩個縣市、五個日期、亂序的日期被排序、雜湊與 `fetched_at`）；`test_ac1_a_value_gives_the_civil_dusk_of_that_day[10]`（兩種 `data_mode`）；`test_ac1_hh_mm_and_hh_mm_ss_are_accepted[6]`（`00:00`、`23:59`、`23:59:59` 等邊界） | PASS |
| (1) 日期缺 | 日期不在表中是 `NO_SOURCE`，`civil_dusk` 與 `evidence` 都是 `None` | `test_ac1_a_date_not_in_the_table_is_no_source[10]`（表的前一天、後一天、其他年份）；`test_ac1_a_date_missing_inside_the_range_is_no_source`（範圍中間的空隙）；`test_ac1_a_county_without_dates_is_kept_and_has_no_source` | PASS |
| (1) 縣市缺 | 縣市不在表中是 `NO_SOURCE`；名稱逐字比對 | `test_ac1_a_county_not_in_the_table_is_no_source[18]`（另一個縣市、前綴、前後空白、換行、空字串、簡體字、標記、連接的名稱）；`test_ac1_the_county_name_is_compared_exactly_tai_and_tai_are_different`（臺／台） | PASS |
| (1) 值不合格 | 該日不可用：`SOURCE_ERROR`，`civil_dusk` 與 `evidence` 都是 `None`；同一回應的其他日期與縣市不受影響 | `test_ac1_a_value_that_is_not_hh_mm_or_hh_mm_ss_makes_that_day_source_error[32]`（空白、`-`、`--:--`、`24:00`、`18:60`、`18:05:60`、一位數、`1805`、`18.05`、小數秒、前後空白、換行、中文時刻、全形數字、帶 offset、帶日期、四段、標記、`null`、整數、浮點數、`true`、`[]`、`{}`、清單） | PASS |
| (1) 綜合 | 整個合成回應的每一種情形 | `test_ac1_the_synthetic_reply_gives_every_case`（有值、`-`、空白、日期缺、縣市缺） | PASS |
| (1) `success` | `success` 不是 `"true"` 是明確的失敗（CL-SRC-2） | `test_ac1_success_that_is_not_the_string_true_is_a_failure[14]`（`"false"`、大小寫變體、前後空白、空字串、標記、JSON `true`、1、`null`、缺少、`[]`、物件）；`test_ac1_success_false_without_records_is_unsuccessful` | PASS |
| (1) 補充 | 結構缺鍵或不合是明確的失敗，不回傳部分的表 | `test_ac1_a_missing_key_or_a_wrong_structure_is_a_failure_without_partial_data[31]`（每一個需要的鍵缺少或型別不對；`locations` 是清單；`location` 空；名稱空白、含換行或 tab；`Date` 的各種寫法（含 `T`、斜線、沒有前導零、basic format、week date、不存在的日期、空白）；缺 `EndCivilTwilightTime`；同一縣市的日期重複；縣市重複）；`test_ac1_a_top_level_that_is_not_an_object_is_structure[6]`；`test_ac1_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures[11]`（兩種重複的鍵、BOM、UTF-16、NaN、`1e999`、不是 UTF-8、Big5、空的、文字、不完整）；`test_ac1_keys_that_are_not_needed_are_ignored_and_only_two_keys_of_an_entry_are_read`；`test_ac1_arguments_of_the_wrong_type_are_refused[7]`；`test_ac1_wrong_arguments_of_dusk_for_raise_instead_of_giving_a_result[12]`；`test_ac1_data_mode_is_keyword_only`；`test_ac1_the_reasons_are_closed_and_every_failure_is_source_error` | PASS |
| (1) H-4 | 每一個失敗都是 `DuskError`，`unknown_class = SOURCE_ERROR`，訊息是固定文字、沒有 chained exception、不含輸入中的標記 | `assert_failure`（上列每一個失敗案例都經過它：`reason`、`unknown_class`、`str` 等於固定文字、`__cause__` 與 `__context__` 都是 None、traceback 與 `repr` 不含 `MARK-SRC5-ZQ`）；參數錯誤經過 `assert_clean_error` | PASS |
| (2) | 輸出通過 `planner.types.DuskInput` 的檢查與 `plan` 的 Evidence 驗證 | `test_ac2_every_output_passes_the_dusk_input_and_the_evidence_checks`（4 個名稱 × 7 個日期 × 2 種 `data_mode` ＝ 56 個輸出：型別恰為 `DuskInput`，以 `DuskInput(*欄位)` 重建得到相同的值；有 Evidence 時 `plan.validate_evidence` 是 `[]`；`check_tool_evidence`（TL-5、S8）在各自的 `data_mode` 接受；計數：有值 16、`NO_SOURCE` 36、`SOURCE_ERROR` 4）；`test_ac2_snapshot_mode_refuses_a_live_output_and_live_mode_takes_both`；`test_ac2_the_evidence_of_each_data_mode`（`snapshot`：`snapshot_at` ＝ `fetched_at`；`live`：`live_api`、`fetched_at`；其他時間欄位是 null；`simulated = false`）；`test_ac2_the_output_does_not_share_state_with_the_table` | PASS |
| (3) | 規則 1 對 `NO_SOURCE` 而 ETA 沒有超過期限時是 UNKNOWN（以 `validator` 的既有函式在合成輸入上證明） | `test_ac3_no_source_with_the_eta_within_the_latest_arrival_is_unknown[3]`（`judge_rule1`：`UNKNOWN`、`R1_DUSK_UNAVAILABLE`、`NO_SOURCE`、`evidence_ids = ["EV-ETA"]`；含 ETA 恰等於 `latest_arrival`）；`test_ac3_no_source_for_a_county_and_source_error_are_unknown`（縣市缺、`-`、空白、`source_error()`、`no_source()`）；`test_ac3_no_source_with_the_eta_over_the_latest_arrival_is_fail`（FAIL 優先）；`test_ac3_a_value_is_used_as_the_limit`（晚一秒 FAIL `R1_OVER_CIVIL_DUSK`、恰好是 PASS、引用 `EV-DUSK`）；`test_ac3_no_unknown_output_can_give_a_pass`（每一個沒有值的輸出，在三種 ETA 下都不是 PASS） | PASS |
| (4) | 不連網、不讀環境變數 | `test_ac4_ast_the_module_imports_only_the_allowed_modules`（匯入恰為 8 個）；`test_ac4_ast_no_environment_file_log_network_or_print_access`（沒有 `os`、`environ`、`getenv`、`open`、`print`、`logging`、`sys`、`io`、`socket`、`http`、`urllib`、`ssl`、`subprocess`、`CwaClient`、`fetch` 等名稱；檔案操作只有 `read_bytes` 與 `write_text_once`；沒有 `.env`、`CWA_API_KEY`、`opendata`、`https`）；`test_ac4_runtime_parse_query_and_text_touch_no_environment_and_no_file`（替身生效期間的 `os.environ`、`os.getenv`、`os.open`、`os.stat` 等、`open`、`io.open`、`Path` 的讀寫：紀錄是空的）；`test_ac4_the_spy_detects_access`；`test_ac4_the_network_guard_is_in_effect`（autouse `no_network`）；`test_ac4_there_is_no_endpoint_key_or_client_parameter` | PASS |
| 範圍 (3) | 表的序列化與讀取 | `test_file_round_trip`（寫出、讀回、每一個查詢的結果相同）；`test_file_the_text_is_deterministic_and_has_the_closed_keys`；`test_file_a_table_text_that_breaks_the_format_is_refused[31]`；`test_file_bytes_that_are_not_strict_json_are_refused[5]`；`test_file_a_top_level_that_is_not_an_object_is_refused[4]`；`test_file_wrong_argument_types`；`test_file_write_creates_only_the_given_file_and_never_overwrites`；`test_types_check_their_fields` | PASS |
| 用語 | 缺漏是 UNKNOWN、不是預設值；合成資料的標示 | `test_the_module_says_missing_data_is_unknown_and_not_a_default`（模組說明與 `NOTE`；模組中沒有 P90、百分位、警特報）；`test_the_test_data_is_marked_synthetic`（SYNTHETIC、縣市名稱都以「測試」開頭、日期都在 2031 年、沒有座標鍵） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `parse_dusk_table(response_bytes, *, fetched_at) -> DuskTable` | 一個 `A-B0062-001` 的回應（`CwaResponse.raw`）→ 暮光終的表；失敗是 `DuskError`（`not_json`、`unsuccessful`、`structure`），不回傳部分的表；參數型別不對是 TypeError |
| `dusk_for(table, county_name, plan_date, *, data_mode) -> DuskInput` | TL-1；`data_mode` 是 `live` 或 `snapshot` |
| `no_source()`、`source_error()` | 沒有表（或縣市、日期不在表中）與來源沒有可用的值（含 `DuskError`）時的 TL-1：`DuskInput(None, "NO_SOURCE"／"SOURCE_ERROR", None)` |
| `DuskTable(fetched_at, sha256, counties)`、`.dataset_id`、`.county(name)` | `fetched_at` 是 `+08:00`；`sha256` 是原始回應的規則 B 雜湊；縣市至少一個、名稱不重複 |
| `DuskCounty(name, days)`、`.day(plan_date)`；`DuskDay(date, end_civil)` | 日期依序、不重複；`end_civil` 是不帶時區的整秒 `time` 或 `None`（該日不可用） |
| `DuskError(reason)`、`.reason`、`.unknown_class` | `unknown_class` 一律 `SOURCE_ERROR` |
| `table_to_json`、`table_from_json`、`write_table`、`read_table` | 格式 `moto-dusk-table/1`：`format`、`note`、`dataset_id`、`fetched_at`、`sha256`、`counties[]`（`county_name`、`days[]`：`date`、`end_civil_twilight`（`HH:MM:SS` 或 null））；排序的鍵、LF；讀取時以全部型別檢查核對；寫出只建立新檔 |
| `DATASET_ID`、`SOURCE_NAME`、`NOTE` | `A-B0062-001`；Evidence 的 `source`「中央氣象署日出日沒（A-B0062-001 的 EndCivilTwilightTime）」；`NOTE` 寫明缺漏不補值、規則 1 不預設 PASS |

Evidence（有值時）：`evidence_id = EV-DUSK`、`source = SOURCE_NAME`、`source_type`（`snapshot` 或 `live_api`）、`fetched_at`／`snapshot_at` ＝ 表的 `fetched_at`（只填對應的那一個）、`built_at = null`、`version` ＝「A-B0062-001 回應 SHA-256 <雜湊>」、`coverage` ＝「<縣市>，<日期> 的民用暮光終」、`simulated = false`。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-62-1 | **鍵名與結構的常數**：`records.locations`（物件）`.location[]`，每個縣市 `CountyName`（字串）與 `time[]`，每一筆 `Date`（`YYYY-MM-DD`）與 `EndCivilTwilightTime`（觀察到的寫法全部是 `HH:MM`）；其他鍵不讀 | DD-SRC-10 的唯讀確認（第 8.1 節）；E-4 記為 NOT VERIFIED 的「時刻是否都是 `HH:MM`」在預設回應上由此確認 |
| D-62-2 | **失敗以 `DuskError` 表示**（ValueError 的子類），`reason` 是封閉的三個；`unknown_class` 一律 `SOURCE_ERROR`。`success` **缺少**也是 `unsuccessful`；頂層不是物件是 `structure` | §12.3 的簽章回傳 `DuskTable`，所以整份回應的失敗用例外；CL-SRC-2「不是 `"true"`」包含缺少（fail closed，與 D-61-2 相同） |
| D-62-3 | **值的寫法**：只接受兩位數字的 `HH:MM` 與 `HH:MM:SS`，且是存在的時刻（時 0～23、分與秒 0～59）；其他一律是該日不可用（`None`），包括 `null`、數字與非字串的值。**`EndCivilTwilightTime` 的鍵缺少**則是整份回應的 `structure`（C-3） | §12.3「時刻接受 `HH:MM` 與 `HH:MM:SS`……不合格的值記為該日不可用」；值存在但不合格是「不合格的值」；鍵不存在是結構的改變（與 D-61-4 相同的嚴格度） |
| D-62-4 | **結構的嚴格度**：需要的鍵一律檢查型別；`Date` 不合格式或不存在、同一縣市的日期重複、縣市名稱重複、名稱空白或含控制字元、沒有任何縣市都是 `structure`；沒有日期的縣市保留（查詢時是 `NO_SOURCE`）；日期依序排序 | AC(1) 的「明確的失敗」；日期或縣市不能確定時無法知道某個值屬於哪一天，不猜測 |
| D-62-5 | **時間**：`fetched_at` 必須是 `+08:00` 的 datetime（`CwaResponse.fetched_at` 即如此）；`civil_dusk` ＝ `datetime.combine(plan_date, 時刻, tzinfo=+08:00)` | §12.3 (2)「`plan_date` 當天該時刻（`+08:00`）」 |
| D-62-6 | **`data_mode` 的值是 `live` 與 `snapshot`**（`PlanForm.data_mode` 與 `check_tool_evidence` 的用語），對應 Evidence 的 `source_type` `live_api` 與 `snapshot`；`live_api` 作為 `data_mode` 是 ValueError（C-2） | §12.3 (2) 的「`snapshot` 時……`live_api` 時」是 `source_type` 的名稱；呼叫者以 planner 的 `data_mode` 傳入，避免兩套名稱 |
| D-62-7 | **沒有值時 `evidence` 是 `None`**，`NO_SOURCE` 與 `SOURCE_ERROR` 都是（C-4）。所以規則 1 的 `evidence_ids` 只有 `EV-ETA`（`planner.evaluate` 在 `dusk.evidence` 是 None 時不加 `EV-DUSK`） | §12.3 (2) 只對「有值時」規定 `evidence`；SPEC-001 4.6「`evidence_ids`……沒有可用的來源時是空清單」；不合格的值不是可用的來源 |
| D-62-8 | **縣市名稱逐字比對**：不去空白、不轉換臺／台、不轉簡繁 | §12.3 (2)「縣市名稱逐字比對（呼叫者給氣象署的 `CountyName`）」 |
| D-62-9 | **Evidence 的 `version`** ＝「A-B0062-001 回應 SHA-256 <原始回應的規則 B 雜湊>」，`coverage` ＝「<縣市>，<日期> 的民用暮光終」；`simulated = false` | SPEC-001 4.11（`version` 可為空，用來識別版本；`coverage` 是時間或地點的涵蓋範圍）；可由雜湊追溯到確切的原始回應（NFR1）；本模組只處理氣象署的回應（C-5） |
| D-62-10 | **表的檔案**：格式 `moto-dusk-table/1`，時刻一律寫成 `HH:MM:SS`，不可用的日期寫 `null`；讀取時鍵集合恰好、`format`／`note`／`dataset_id` 相等、`fetched_at` 是 `+08:00`、`HH:MM`（而不是 `HH:MM:SS`）或範圍外的時刻都是 `structure` | §12.3 (3)；只接受自己寫出的形式，讀錯的檔不會變成值 |
| D-62-11 | **合成回應放在測試檔內** | CL-SRC-15 (2) |
| D-62-12 | **例外不帶 chained exception**：失敗在 `except` 區塊之外拋出；訊息是每個原因固定的文字 | H-4；與 `forecast.py`、`road_events.py` 相同 |
| D-62-13 | **不檢查時刻是否像傍晚**（例如 `05:00` 也被接受為暮光終）| §12.3 只規定語法；加上範圍會是猜測（C-7） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 DD-SRC-10 的唯讀確認（不複製任何值）

- 腳本 `…/scratchpad/src62/shape.py`（scratchpad，不進 git；最終版 SHA-256 `45cec626ce6646740dd1cf356833e6b1bd30bd1412865c8cbcc5d2176a61d69e`），以 `.venv/Scripts/python.exe -I` 執行，原始檔的路徑以參數傳入；原始檔只讀，沒有修改、複製或移動。原始檔的 SHA-256 `2438bcd7…5031d` 等於 `probe-20261128-2.json` 所記。
- 確認的事實（格式與計數，不是值）：沒有 BOM；頂層鍵恰為 `records`、`result`、`success`，`success` 是字串且等於 `"true"`；`records` 的鍵恰為 `dataid`、`locations`、`note`，`locations` 是**物件**，鍵恰為 `location`；`location` 有 22 筆，鍵恰為 `CountyName`、`time`；`CountyName` 都是 3 個漢字、22 個不重複、沒有前後空白；`time[]` 的鍵恰為 E-4 的 9 個；`Date` 的形狀全部是 `DDDD-DD-DD`，`EndCivilTwilightTime`（以及 `BeginCivilTwilightTime`、`SunSetTime`）的形狀全部是 `DD:DD`（3,960 筆，**沒有** `HH:MM:SS`、空白或 `-`），時在 17～19、分小於 60；每個縣市 180 筆、日期不重複、已排序、各縣市的日期集合相同。
- **一次操作上的問題（C-9）**：腳本的第一版因為取代的順序與跳脫錯誤，「形狀」沒有遮蔽字元，使 22 個縣市名稱（公開的行政區名稱）出現在本 Executor 的工具輸出與一個 scratchpad 的輸出檔中。該輸出檔已立即刪除；這些名稱沒有寫進 repo、測試、本 worklog 或回覆。修正後的版本只輸出形狀（字母→A、數字→D、漢字→H，且斷言沒有其他字元）。

### 8.2 新測試與突變

- `tests/test_sources_dusk.py`：**`230 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) AC(2) 的計數算錯（`NO_SOURCE` 是 18 × 2，不是 24 × 2）；(b) AST 檢查的 `environ` 比對誤中說明中的 environment，改為字詞邊界。另加了兩個 `Date` 的結構案例（basic format、week date），使 H4-26 的突變可以被區分。實作沒有因此修改。
- **`tmp_path` 的位置**：以 `--basetemp` 指到 repo 之內（`tests/.basetemp-src62`，執行後刪除）執行本測試檔：`230 passed`；預設的位置（repo 之外）也是 `230 passed`。本測試不比較路徑與 repo 的關係，寫檔只用 `tmp_path`。
- **突變**（確認測試會抓到違反）：`…/scratchpad/src62/mut/mutate.py`（SHA-256 `af740eeb2c2db4c37caa15a68f172fec603b86c72464962e642e6270f08e72a7`）把 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/contract_v02/mock_dataset.json` 與本測試檔複製到 scratchpad（`…/src62/mut/work/`），只在**複本**的 `dusk.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_sources_dusk.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** 未突變的複本 `230 passed`。
- 結果：**36 個突變全部被抓到**（全部是 H-4）。每一項記錄了第一個失敗的測試。證據：`…/scratchpad/src62/mut/mutation-results.json`（SHA-256 `9d937f3bf1d7fdbcece7ff7d550b3ac6a1cb97cd4daf69406aeb79c1231b1a72`；其中記錄了 `dusk.py` 的 SHA-256）。這些檔不進 git。

| # | 突變（H-4） | 抓到它的測試（第一個） |
| --- | --- | --- |
| H4-01 | 不檢查 `success` | `success…is_a_failure['false']` |
| H4-02 | `success` 接受 JSON `true` | `success…[True]` |
| H4-03 | `success` 缺少視為 `"true"` | `success…[Ellipsis]` |
| H4-04 | 回應改用寬鬆的 JSON（重複的鍵、BOM 通過） | `duplicate_keys…[duplicate top key]` |
| H4-05 | 不合格的字串值預設為 18:00 | `the_synthetic_reply_is_parsed` |
| H4-06 | 非字串的值預設為 18:00 | `value_that_is_not_hh_mm…[None]` |
| H4-07 | 不檢查時刻的範圍 | `value_that_is_not_hh_mm…['24:00']` |
| H4-08 | 放寬時刻的語法（一位數、前後空白） | `value_that_is_not_hh_mm…['8:05']` |
| H4-09 | 值不合格的日期被丟掉（`NO_SOURCE` 而不是 `SOURCE_ERROR`） | `the_synthetic_reply_is_parsed` |
| H4-10 | 缺 `EndCivilTwilightTime` 的鍵當成不合格的值 | `structure…[no EndCivilTwilightTime]` |
| H4-11 | 日期或縣市不在表中給 `SOURCE_ERROR` | `date_not_in_the_table…` |
| H4-12 | 值不合格給 `NO_SOURCE` | `value_that_is_not_hh_mm…['']` |
| H4-13 | 缺的日期改用該縣市最後一天 | `date_not_in_the_table…` |
| H4-14 | 缺的縣市改用第一個縣市 | `county_not_in_the_table…` |
| H4-15 | 縣市名稱去掉前後空白再比對 | `county_not_in_the_table…['測試縣甲 ']` |
| H4-16 | 縣市名稱把台與臺視為相同 | `compared_exactly_tai_and_tai_are_different` |
| H4-17 | 值不合格時仍附 `EV-DUSK` | `value_that_is_not_hh_mm…['']` |
| H4-18 | Snapshot Mode 給 `live_api` | `ac2_every_output_passes…` |
| H4-19 | Evidence 一律填 `fetched_at` | `value_gives_the_civil_dusk…snapshot` |
| H4-20 | 暮光終放在 UTC | `value_gives_the_civil_dusk…live` |
| H4-21 | 暮光終放在隔天 | `value_gives_the_civil_dusk…live` |
| H4-22 | `HH:MM:SS` 的秒被丟掉 | `the_synthetic_reply_is_parsed` |
| H4-23 | 同一縣市的日期重複時保留最後一筆 | `structure…[a date twice in a county]` |
| H4-24 | 縣市重複時保留最後一個 | `structure…[a county twice]` |
| H4-25 | 壞的縣市被略過（部分的表） | `structure…[CountyName empty]` |
| H4-26 | 不檢查日期的語法（只靠 `fromisoformat`） | `structure…[Date as a week date]` |
| H4-27 | `fetched_at` 接受任何 offset | `arguments_of_the_wrong_type…[UTC]` |
| H4-28 | 在 `except` 中拋出（chained） | `duplicate_keys…[duplicate top key]` |
| H4-29 | 失敗的 `unknown_class` 是 `NO_SOURCE` | `success…['false']` |
| H4-30 | 表的檔改用寬鬆的 JSON | `file_bytes_that_are_not_strict_json…` |
| H4-31 | 表的檔中的 null 預設為 18:00 | `file_round_trip` |
| H4-32 | 寫出時覆寫既有的檔 | `file_round_trip` |
| H4-33 | 讀取時不核對 `note` | `file_a_table_text_that_breaks_the_format…[another note]` |
| H4-34 | 不明的 `data_mode` 當成 `live` | `wrong_arguments_of_dusk_for…[live_api]` |
| H4-35 | 接受空的 `location` | `structure…[location empty]` |
| H4-36 | 接受含控制字元或空白的縣市名稱 | `structure…[CountyName empty]` |

### 8.3 FM-6 與 E1 凍結（§5.0「FM-6 的指紋不變」）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，HEAD `a0e5fec` 加本 Ticket 未 commit 的兩個檔）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`sources/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |

### 8.4 主 checkout 的 pytest

- **權威的執行**：主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --ignore=tests/test_routes_towns.py`；2026-11-28 12:24:50 開始、12:32:37 結束（+08:00），開始時 HEAD 是 `4659791`（之後成為實作 commit 的 parent），本 Ticket 的兩個檔未追蹤，其 SHA-256 與之後 commit `19e5117` 中的 blob 相同（`dusk.py` `98b40eb4…40b3`、測試 `3b84f859…9656`，執行前與 commit 前各核對一次）。所以受測的內容就是 `19e5117`。
- 結果：**`14160 passed in 465.21s (0:07:45)`**，exit 0；輸出中 failed、error、skipped、xfail 的計數都是 0。輸出檔 `…/scratchpad/src62/full-pytest-2.txt`（SHA-256 `0fea6b22fccbee9f98131403f28b99e462e9c73c2866c907c9979420113bc944`，不進 git）。
- **`--ignore` 的理由（C-10）**：第一次（12:24:13）不加 `--ignore` 執行時，collection 在其他 session 未追蹤、尚未完成的 `tests/test_routes_towns.py`（SPEC-WX 的 WX-1；匯入同樣未追蹤的 `src/moto_copilot/routes/towns.py`）中斷：`ValueError: mutable default <class 'mappingproxy'> for field _county`，`1 error`，exit 2，沒有執行任何測試（HEAD `a0e5fec`；`…/scratchpad/src62/full-pytest.txt`，SHA-256 `8d02877801a5b02afcc6a931cb82e187b51c50d61915d6f6ba91478229ac3e76`）。那兩個檔不在 HEAD、不在本 Ticket 的範圍，本 Executor 沒有讀取或修改它們；`grep` 確認 `tests/` 與 `src/` 中沒有其他檔匯入 `routes.towns`。所以只排除該檔；HEAD 中追蹤的全部測試都被執行。
- CL-SRC-1 的 `sources/` 檔案集合測試（`dusk.py` 已在允許集合中）與 SRC-3 的 fixture 清單測試都通過（本 Ticket 沒有在 `tests/fixtures/` 加檔）。
- 沒有新增 xfail／skip；既有測試沒有修改。
- 執行方式：以背景指令啟動，等待其完成通知後取得結果，之後才 commit。

### 8.5 範圍

- `git diff --name-only 4659791 19e5117`：只有 `src/moto_copilot/sources/dusk.py`、`tests/test_sources_dusk.py`，都是 §12.3 列出的檔；本 worklog 在之後的 record-only commit。`git diff --quiet HEAD -- src tests experiments` 在 commit 後成立（其他 session 未追蹤的 WX-1 的檔不是追蹤中的檔）。
- CL-SRC-1／DD-SRC-9 的允許集合：SRC-7 的 `0a184d8` 已把 `dusk.py` 加入（`tests/test_sources_fuel_val2.py` 第 1387 行）；本 Executor 沒有修改該測試。`sources/__init__.py` 沒有匯入新模組（DD-SRC-2）。
- 不得修改的位置：本 Executor 沒有改動。
- 換行：commit 中是 LF（`git ls-files --eol`：`i/lf w/lf`）。

### 8.6 H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **日期缺、縣市缺**：`NO_SOURCE`，`civil_dusk` 與 `evidence` 都是 `None`；不以鄰近的日期或其他縣市補值（H4-11、H4-13～H4-16）。
- **值不合格**：該日 `SOURCE_ERROR`，不給預設的時刻；同一回應的其他日期不受影響（H4-05～H4-09、H4-12、H4-17、H4-22）。
- **整份回應不能用**（`success`、嚴格 JSON、結構）：`DuskError`，`unknown_class = SOURCE_ERROR`，不回傳部分的表（AC(1) 的 64 個失敗案例：`unsuccessful` 14＋2、`structure` 31＋6、`not_json` 11；另有參數錯誤 7＋12 個是 TypeError／ValueError；H4-01～H4-04、H4-10、H4-23～H4-29、H4-35、H4-36）。呼叫者以 `source_error()` 得到 TL-1 的輸入。
- **規則 1 不預設 PASS**：以 `validator.judge_rule1` 證明 `NO_SOURCE` 與 `SOURCE_ERROR` 在 ETA 沒有超過 `latest_arrival` 時是 UNKNOWN `R1_DUSK_UNAVAILABLE`，超過時是 FAIL；每一個沒有值的輸出在任何 ETA 下都不是 PASS（AC(3)）。本模組不產生規則 1 的判定。
- **Evidence 與 data mode**：有值時 Evidence 通過 `plan.validate_evidence`；Snapshot Mode 只得到 `snapshot`，`live` 的輸出在 Snapshot Mode 被 `check_tool_evidence` 拒絕（H4-18、H4-19、H4-34）。
- **表的檔**：讀取時只接受自己寫出的形式；`null` 讀回仍是不可用；不覆寫（H4-30～H4-33）。
- 用語：模擬資料沒有寫成真實；測試的回應全部是虛構的（`測試縣甲` 等、2031 年），標示 SYNTHETIC，沒有座標；沒有寫成氣象署的資料或任何實驗結果。DD-SRC-10 的原始檔的值沒有進入 repo、測試、本 worklog 或回覆（第 8.1 節；C-9）。本 worklog 的 PASS 只指本 Ticket 的合成測試。

### 8.7 私有資料、憑證與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗；模組沒有網路的匯入。沒有呼叫 GitHub。
- 沒有憑證：模組不接觸授權碼（只處理已取得的位元組）；測試沒有任何金鑰字串。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-SRC 的 SIA 在 SRC-1～SRC-7 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **帶日期參數的回應的結構 NOT VERIFIED。** 本模組依預設回應的結構（`records.locations` 是物件、`location[]`、`CountyName`、`time[]`、`Date`、`EndCivilTwilightTime`）。W-SRC-PROBE-2 以日期參數取得 2026-12-01～2027-01-31 的回應時，若結構或時刻的寫法不同（例如 `locations` 是清單、時刻帶秒或帶日期），`parse_dusk_table` 會以 `structure` 拒絕整份或使各日不可用（fail closed，不會得到錯的值），但 E2 與 Demo 就沒有暮光終。建議 W-SRC-PROBE-2 之後以本模組解析其回應，作為核對 | **Design Authority**（W-SRC-PROBE-2 之後；必要時以 CL 調整） |
| C-2 | **`data_mode` 的名稱**（D-62-6）：接受 planner 的 `live`／`snapshot`，`live_api` 是 ValueError；§12.3 (2) 的文字寫的是 `source_type` 的名稱 | Reviewer |
| C-3 | **缺鍵與值不合格的區分**（D-62-3）：缺 `EndCivilTwilightTime` 的鍵是整份 `structure`；鍵存在而值不合格（含 `null`）是該日不可用 | Reviewer |
| C-4 | **沒有值時不附 `EV-DUSK`**（D-62-7）：`SOURCE_ERROR` 也是 `evidence = None`，規則 1 的 `evidence_ids` 只有 `EV-ETA`。另一種讀法是 `SOURCE_ERROR` 時引用出錯的來源 | Reviewer；必要時 Design Authority |
| **C-5** | **Evidence 一律 `simulated = false`**（D-62-9）：本模組只處理氣象署的回應與自己寫出的表；E2 若使用模擬的暮光終，NFR5 的標示由 W-E2-DATA 處理（BK-5 的 `origin`），不應經過本模組 | **Design Authority**（W-E2-DATA 的 derivation；資訊） |
| **C-6** | **縣市的對應**：`dusk_for` 要求呼叫者給氣象署的 `CountyName`（逐字，例如臺／台的寫法必須與回應相同）；路線或終點對應縣市的方式不在本 Ticket，W-E2-DATA 與正式入口需要定義 | **Design Authority**（W-E2-DATA、W-APP-CONF 的 derivation；資訊） |
| C-7 | **時刻的合理範圍不檢查**（D-62-13）：語法正確的任何時刻都被接受 | Reviewer（資訊） |
| C-8 | **Issue #62 的內文沒有讀回**；以 SPEC-SRC §5.0、§12.3、§13 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-9 | **DD-SRC-10 確認時的操作問題**（第 8.1 節）：腳本第一版的錯誤使 22 個公開的縣市名稱出現在工具輸出與一個 scratchpad 檔中；該檔已刪除，沒有進入 repo、測試、本 worklog 或回覆 | Orchestrator（資訊） |
| C-10 | **完整 pytest 需要排除其他 session 未追蹤的 `tests/test_routes_towns.py`**：它在 collection 時失敗（WX-1 進行中的檔），使整個 suite 中斷；權威的執行以 `--ignore` 排除該檔（第 8.4 節）。WX-1 的 Executor 完成前，其他 Ticket 在主 checkout 的完整 pytest 都會遇到同一情形 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-SRC-PROBE-2 之後以本模組解析其回應（C-1）；W-E2-DATA 的 TL-1 以本模組建立 | Design Authority |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `19e5117`；SHA-256 是 `git show 19e5117:<path> | sha256sum`，LF）：
  - `src/moto_copilot/sources/dusk.py`：`98b40eb47483d22a63850fc99741c03f658db83ace410813d89ad7084c9140b3`
  - `tests/test_sources_dusk.py`：`3b84f859a0c94ac6be8ab764d483980c59494a7032fe8178353ebf80d0139656`
- 新增：本 worklog `docs/governance/records/worklog/issue-62.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`19e5117`（parent `4659791`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、其他 session 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`；沒有讀取或寫出任何授權碼。
- 沒有把 DD-SRC-10 的原始檔的任何值寫進 repo、測試、本 worklog 或回覆；沒有修改、複製或移動原始檔。
- 沒有修改 `sources/__init__.py`、`fuel.py`、`cwa.py`、`road_events.py`、`forecast.py`、`tests/test_sources_fuel_val2.py`、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/`；沒有在 `tests/fixtures/` 下新增任何檔。
- 沒有實作取得回應、日期的查詢、路線對應縣市或 E2 的凍結資料。
- 沒有修改或讀取 GitHub Issue #62；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 177 之後）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-62-c1-r1.md`（commit `9ad275a`）；`primary_reviewer`：agy（fresh，worktree `ag62r1`，BASE `4659791`）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行執行目標測試兩次（`230 passed`）、FM-6 核對（16 個檔相同，`manifest_violations` 是 `[]`）、私有資料閘門（0）、匯入閉包檢查，以及 16 項獨立的 H-4 突變（16 項都被抓到）。
- Reviewer 記為 NOT VERIFIED 的項目：agy 派工的 binding 證據（由派工者核對）；完整 pytest（agy sandbox 中不執行；本 worklog 第 8.4 節的 `14160 passed` 是 Executor 的證據）；repo 之外的原始檔（DD-SRC-10）；帶日期參數的回應結構（C-1，見下）。
- **最終受審 subject：實作 commit `19e5117`**（`src/moto_copilot/sources/dusk.py`、`tests/test_sources_dusk.py`）。R1 之後沒有 correction，subject 不變；之後的 commit 只有 `docs/governance/records/` 下的紀錄。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-SRC-16 (1)～(3)**：W-SRC-PROBE-2 加一個離線步驟，以 `sources.dusk.parse_dusk_table` 解析 `A-B0062-001` 的回應；`structure`／`unsuccessful` 時停止並 route 至 DA，不修改 `dusk.py`。SRC-5 不需要 correction | `derivation-spec-src.md` CL-SRC-16（commit `4c4606b`） |
| C-2 | **Within contract**（R1 判定）：`data_mode` 接受 planner 的 `live`／`snapshot`，`live_api` fail closed | `issue-62-c1-r1.md` 第 5 節 |
| C-3 | **Within contract**（R1 判定）：缺鍵是整份 `structure`；值不合格（含 `null`）是該日 `SOURCE_ERROR` | 同上 |
| C-4 | **Within contract**（R1 判定）：沒有可用值時不附 `EV-DUSK`（SPEC-001 4.6；`planner/evaluate.py` 的判斷一致） | 同上 |
| C-5 | **由 DA 寫定為 CL-SRC-16 (4)**：`simulated = false` 正確，不改；模擬的暮光終由 W-E2-DATA 另外組成 TL-1，不經 `dusk_for` | `derivation-spec-src.md` CL-SRC-16（commit `4c4606b`） |
| C-6 | **由 DA 寫定為 CL-WX-5**：暮光終取路線終點所在的縣市，由 WX-4 的 `dusk_county_names`、`dusk_for_route` 決定；WX-4 依賴 SRC-5 結案；縣市名稱的寫法由 W-RTE-TOWN-CONVERT 核對 | `derivation-spec-wx.md` CL-WX-5（commit `4c4606b`） |
| C-7 | **Within contract**（R1 判定）：不檢查時刻的合理範圍 | `issue-62-c1-r1.md` 第 5 節 |
| C-8 | 資訊；已結：Reviewer 以 run record 核對 Issue 內文的雜湊相符 | `issue-62-c1-r1.md` 檔首 |
| C-9 | 資訊；**Orchestrator 已知悉**並記入 run record 事件 177（縣市名稱曾印到工具輸出與 scratchpad 檔，該檔已刪除，沒有值進 repo） | run record 事件 177 |
| C-10 | 資訊；Orchestrator 已記入 run record 事件 177（完整套件排除 WX-1 未完成的 `tests/test_routes_towns.py`） | run record 事件 177 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-62-1（CL-SRC-16） | W-SRC-PROBE-2 以 `dusk.py` 的 `parse_dusk_table` 離線解析其 `A-B0062-001` 回應（日期參數的 2026-12-01～2027-01-31），摘要只記固定的結果代碼與計數；被拒絕時 route 至 DA | W-SRC-PROBE-2 的 Executor；DA |
| TI-62-2（CL-WX-5） | WX-4 把路線對應到暮光終的縣市（`dusk_county_names`、`dusk_for_route`，路線終點所在的縣市；多個縣市取最早、任一沒有值即 UNKNOWN） | WX-4（DA derive 的範圍） |
| TI-62-3（CL-WX-5 (4)） | W-RTE-TOWN-CONVERT 核對縣市名稱的寫法：快照的 `county_name` 與 `A-B0062-001` 的 `CountyName` 集合是否逐字相同（臺／台），worklog 只記個數與相同／不同；不同時 route 至 DA | W-RTE-TOWN-CONVERT 的 Executor；DA |

### 13.4 Remaining work

- Executor 的工作已完成。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
