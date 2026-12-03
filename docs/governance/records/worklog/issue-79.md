# Worklog — Issue #79（ING-1）：讀取上傳的檔、行程清單的格式與合併規則（`history/reading.py`、`history/ledger.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | ING-1（GitHub Issue #79），SPEC-ING v1 的第一張 Ticket（§6.1），cycle 1；G-ING |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-ing.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 326 是本次派工；並行度 2，同一 checkout 中有 KB-1 的 Executor 與 Orchestrator。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-2**、**H-3**、**H-4**（SPEC-ING §6.1 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `583f894` 完成；完整 pytest `16258 passed in 503.95s (0:08:23)`。**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2、C-3 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `9c2cb2a`（SPEC-ING 的 derivation 在 `b0e064c`，`9c2cb2a` 只改 run record）；工作期間 KB-1 的 Executor、DA 與 Orchestrator 在同一 checkout 加了 `492c00e`、`1eeb07d`、`bfed5e1`（都不碰本 Ticket 的檔）。實作 commit 的 parent 是 `bfed5e1` |
| 受審 subject | 實作 commit **`583f894`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

開始時的判定；結案前以最終 diff 重新判定（第 8.6 節）。Formal：DA 已在 SPEC-ING §6.1 標示 H-2、H-3、H-4，依 §4 第 3 項不自行降級。項目編號是該 record 第 3 節的編號。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的對象都沒有修改：`history` 不讀環境變數、`.env` 或 secrets，沒有 client、端點、付費呼叫或 log（第 8.3 節的 AST、`python -I` 與執行中的監看）。最終 diff 重新判定仍是不涉及 |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示） | 3.2 第 1 項：`read_upload` 解析上傳的 GPX 位元組（不開檔）；3.2 第 2 項的公開版列（`to_public`，沒有 `start_time`）；3.2 第 4 項：測試 fixture 全部是測試執行時產生的合成資料（10°N、20°E 附近、2030 年），沒有 `.gpx` 進 git。`repr`、錯誤訊息沒有座標、時間、雜湊或行程代號（第 8.4 節） |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 3.3 第 1 項：與保留行程或被排除行程內容相同的檔的去重複（`reserved`，第 5 節 AC(6)）；行程清單的角色與代號。程式不開啟任何檔，保留行程的雜湊只來自呼叫者提供的清單 |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示） | 3.4 第 3 項：不可讀取與太短的檔以原因代碼拒絕、沒有部分結果；清單格式任何一條不符就拒絕整份；`T999` 用完時整批拒絕 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-ING v1 → Issue #79。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path> \| sha256sum`，LF；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-ING v1，`docs/governance/records/decisions/derivation-spec-ing.md` | `1a02979ffc3a631056ccc002a67a08bd4da34759e4e9bbf9bc1a4a9b1d55e319`（`b0e064c`；之後到實作 commit 沒有變更） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #79：SPEC-ING §6.0＋§6.1＋引用行 | Body UTF-8 SHA-256 `8395d38dc4c0a9b41cdbc3672f4ad7029ebdcc0118f6441215c40e4df80ebab9`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 SPEC-ING §6.0、§6.1 的原文工作 |

適用於 ING-1 的契約內容：SPEC-ING §5 的 DD-ING-1（模組與匯入）、DD-ING-2（去重複的鍵）、DD-ING-3（讀取上傳的檔）、DD-ING-4（保存區清單的格式）、DD-ING-5（合併的規則）、DD-ING-9（錯誤與輸出）、DD-ING-10（`trimmed_track` 的清理與裁切）、DD-ING-11（`seed_state` 的項目核對）、DD-ING-14（用語）；§6.0 的共通規則；§6.1 的範圍 (1)～(3)、檔、AC(1)～(9)、H-2／H-3／H-4；§9 的 SING-AC3、SING-AC4；§12 的 CL-B1-11 第 4 項殘餘（產品路徑由保存區的內容去重複涵蓋）。

**派工的追加限制**：只新增 §6.1 的六個檔與本 worklog；不修改 `ingest/`、`pace/` 與 FM-6 涵蓋的目錄，也不在其中新增 `.py`（D-39）；E1、E2 的凍結檔不變；只用合成資料、不連網、不讀 `.env`、不讀 `data/`；以 `git commit --only` 只提交自己的路徑；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰 KB-1 的檔。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `ac32780299a3bf54a`（`agent-ac32780299a3bf54a.meta.json`：`agentType` 是 `gov-executor`，description「Executor ING-1 (#79)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 91 則}，只有一個元素，等於事件 326 的 mapping（O-1）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.1 列出的檔，皆新）：

- `src/moto_copilot/history/__init__.py`：只有模組說明與空的 `__all__`，不匯入子模組（DD-ING-1）。
- `src/moto_copilot/history/reading.py`：`MAX_FILE_BYTES`、`REASONS`、`content_sha256`、`track_sha256`、`trimmed_track`、`UploadRead`、`read_upload`；另有 `PLACEHOLDER_TRIP_ID = "T000"`。
- `src/moto_copilot/history/ledger.py`：`TripEntry`、`StoreState`、`parse_store`、`dump_store`、`plan_merge`、`MergePlan`、`seed_state`、`StoreFormatError`、`MergeRefused`；常數 `STORE_FORMAT`、`STORE_KEYS`、`ENTRY_KEYS`、`ROLES`、`RESERVED_ROLES`、`ORIGINS`、`ACCEPTED`、`DUPLICATES`、`MAX_TRIP_NUMBER`、`MERGE_REASONS`、`RULES`。
- `tests/history_synthetic.py`：合成 GPX 位元組的產生器（`ride`、`gpx_bytes`、`gpx_with_points`、`valid_gpx`、`day`）。
- `tests/test_history_reading.py`（27 個測試函式）、`tests/test_history_ledger.py`（30 個測試函式）；兩檔共 collect 149 個測試。

**沒有修改**：任何既有檔。`ingest/`、`pace/`、`contracts/`、`experiments/`（含 `experiments/e1_lite/`、`experiments/freeze/`、`experiments/e2/`）、兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`app/`、`kb/`、既有測試、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；KB-1 的檔。

**排除**（§6.1 之外）：保存區的讀寫、鎖、Profile 更新與 `seed` 子命令（ING-2）；介面（ING-3）；真實資料（W-ING-SEED）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首與第 0～3.7、4～7 節；SPEC-ING（`derivation-spec-ing.md`）全文；`decision-20261117-high-risk-categories.md` 的第 3 節大綱與第 4 節；worklog `issue-68.md`（格式）。原始碼（唯讀）：`ingest/__init__.py`、`gpx.py`、`segments.py`、`__main__.py`（前段：`load_manifest` 與清單的格式）；`contracts/__init__.py`、`validate.py` 的 `validate_derived_segments` 與匯入；`kb/__init__.py`；測試（唯讀）：`tests/test_kb_store.py` 的匯入與 `python -I` 測試的寫法、`tests/test_ingest_cli.py` 的合成 GPX 與 audit hook、`tests/conftest.py`、`tests/routing_synthetic.py` 的開頭、`pyproject.toml`。
2. 實作三個程式檔與三個測試檔（第 5～7 節）。第一次執行只有一個失敗，是測試本身（格式名稱 `moto-history-store/1` 含 `/`，測試改為先移除格式名稱再檢查）。
3. Self-verification（第 8 節）：新測試、18 個突變（scratchpad 中的副本）、XML 實體的手動檢查、FM-6 與凍結檔、私有資料閘門、完整 pytest、`contracts` 指令。
4. 本機 commit（實作與測試）`583f894`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。Rd＝`tests/test_history_reading.py`、Lg＝`tests/test_history_ledger.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | `content_sha256` 等於 `hashlib.sha256(data).hexdigest()` | Rd `test_ac1_content_sha256_is_hashlib_sha256_of_the_bytes[4]`（空、1 位元組、合成 GPX、二進位；`bytes` 與 `bytearray`；直接呼叫與經 `read_upload`） | PASS |
| (1) | `track_sha256` 是 DD-ING-2 的固定行 | Rd `test_ac1_track_sha256_is_the_sha256_of_the_fixed_lines`（逐字核對 `lat:.6f,lon:.6f,timestamp:.3f\n`，含毫秒與非 UTC 時區） | PASS |
| (1) | 同一組點以不同位元組寫出：`track` 相同、`content` 不同 | Rd `test_ac1_the_same_points_written_with_other_bytes_have_the_same_track_and_another_content`（屬性順序、空白與縮排、`Z`／`+00:00`、`<metadata>` 的 4 種組合） | PASS |
| (1) | 小數第 6 位或時間不同：`track` 不同 | Rd `test_ac1_a_change_at_the_sixth_decimal_or_in_time_changes_the_track[3]`（緯度 +1e-6、經度 +1e-6、時間 +1 ms）；另 Rd `test_ac1_a_change_below_the_sixth_decimal_keeps_the_track`（+1e-9 不變，顯示規則的解析度） | PASS |
| (2) | 合格的合成 GPX：`reason` 是 `None`，列是公開版並通過 `validate_derived_segments(rows, "public")` | Rd `test_ac2_a_valid_synthetic_gpx_gives_public_rows_that_pass_the_contract`（沒有 `start_time`；等於以 `read_gpx`、`build_rows`、`to_public` 直接算出的列；`trip_id` 是 `T000`、`trip_role` 是 `pace`）；Rd `test_ac2_the_read_is_frozen` | PASS |
| (3) | `too_large`：`max_bytes` 加 1 位元組；不解析 | Rd `test_ac3_too_large_is_one_byte_over_the_limit_and_is_not_parsed`（`max_bytes = len - 1` → `too_large` 且 `read_gpx` 呼叫 0 次；`max_bytes = len` → 可讀取） | PASS |
| (3) | 以預設上限核對邊界值 | Rd `test_ac3_the_default_limit_boundary`（`MAX_FILE_BYTES + 1` 位元組 → `too_large`、不解析；`MAX_FILE_BYTES` 位元組 → 進入解析、`not_gpx`）；Rd `test_ac3_reasons_are_the_four_codes_in_order`（`REASONS` 的順序、`MAX_FILE_BYTES == 50 * 1024 * 1024`） | PASS |
| (3) | `not_gpx`：不是 XML、缺 `lat` 屬性或非數值 | Rd `test_ac3_not_gpx[12]`（不是 XML、空、未閉合、未知編碼、缺 `lat`、缺 `lon`、`lat="ten"`、`lon=""`、`nan`、`inf`、時間無法解析、時間超出可表示的範圍）；Rd `test_ac3_a_broken_point_anywhere_refuses_the_whole_file` | PASS |
| (3) | `no_timed_points`：GPX 1.0 或沒有時間的點 | Rd `test_ac3_no_timed_points[4]`（GPX 1.0 命名空間、點沒有 `<time>`、沒有 `trkpt`、空的 `<time>`） | PASS |
| (3) | `too_short`：裁切後太短 | Rd `test_ac3_too_short_after_trimming[4]`（0、1000、3000、4500 m） | PASS |
| (3) | 拒絕時沒有部分結果 | 上列每個案例都經 `_refused`（`track_sha256` 是 `None`、`points == ()`、`rows == ()`）；Rd `test_ac3_a_refused_read_cannot_carry_a_partial_result`（`UploadRead` 本身拒絕帶部分結果的組合）；Rd `test_ac3_the_input_must_be_bytes_and_the_limit_a_whole_number` | PASS |
| (4) | `trimmed_track` 等於 `clean_points` 後 `trim_ends` 的切片，含停留的點、沒有抽稀 | Rd `test_ac4_trimmed_track_is_the_slice_after_clean_points_and_trim_ends_with_stops_kept`（含 120 秒的停留與一個 GPS 跳點：等於切片；跳點被 `clean_points` 移除；停留的點在；點數多於 `moving_path`；輸入不變；list 與 tuple 輸入相同）；Rd `test_ac4_trimmed_track_of_a_short_ride_is_empty` | PASS |
| (5) | DD-ING-4 的每一條規則各有拒絕的案例 | Lg `test_ac5_every_rule_refuses_the_whole_file[47]`：多出或缺少的鍵（頂層、項目、雜湊鍵）、頂層或項目不是物件、`trips` 不是陣列、格式名稱；代號樣式（短、長、小寫、字母、換行、全形數字、數字型別）、代號重複、未排序；角色（未知、大寫、`null`）、`origin`（未知、`upload` 的 `holdout`、`upload` 的 `excluded`）；`pace` 缺任一雜湊、`origin = upload` 的雜湊是 `null`、`pace` 雜湊大寫、63 字元、非十六進位、數字型別；非 `pace` 有 `track_sha256`（`holdout`、`excluded`）、非 `pace` 的雜湊非十六進位、65 字元；雜湊重複（`pace` 與 `holdout`、大小寫不同、`pace` 之間的 `content`、`pace` 之間的 `track`）；`pace_version` 樣式（一位數、`research-`、後綴、數字型別）、`pace_version` 與 `pace` 行程的有無不一致（3 種）。Lg `test_ac5_bytes_that_are_not_strict_utf8_json_are_refused[9]`：非 UTF-8（Latin-1、UTF-16）、BOM、不是 JSON、空、尾端多餘內容、`NaN`、重複的鍵（頂層、項目）；Lg `test_ac5_the_duplicate_entry_key_case_is_otherwise_well_formed`（重複鍵的案例除此之外合格）；Lg `test_ac5_the_input_must_be_bytes`；Lg `test_ac5_a_state_breaking_the_version_rule_cannot_be_dumped`；Lg `test_ac5_states_and_entries_check_their_rules_when_built` | PASS |
| (5) | 解析後再輸出位元相同 | Lg `test_ac5_a_good_store_parses_and_dumps_to_fixed_bytes_that_read_back_the_same`（`parse(dump(s)) == s`、`dump(parse(out)) == out`、等於固定鍵順序縮排 2 加結尾換行的 JSON、沒有 CR）；Lg `test_ac5_an_empty_store_and_an_uppercase_seed_reserved_hash_read_back_the_same`；Lg `test_ac5_the_dump_holds_only_the_closed_keys_and_no_name_path_time_or_coordinate`；Lg `test_ac6_the_merged_state_with_its_new_version_dumps_and_reads_back` | PASS |
| (6) | 批內與清單中的位元組重複 | Lg `test_ac6_byte_duplicates_in_the_batch_and_against_the_list_are_skipped` | PASS |
| (6) | 軌跡重複（不同位元組） | Lg `test_ac6_a_track_duplicate_with_other_bytes_is_skipped_against_the_list_and_the_batch`（對清單的 `pace` 項目與同批先被接受的檔） | PASS |
| (6) | 與 `holdout`、`excluded` 的雜湊相同 → 略過、`skipped_reserved` 加 1、不成為 `pace` | Lg `test_ac6_a_file_with_the_bytes_of_a_reserved_entry_is_skipped_and_never_becomes_pace[2]`；Lg `test_ac6_a_reserved_entry_hash_in_upper_case_is_still_matched` | PASS |
| (6) | 雜湊是 `null` 的保留項目不比對 | Lg `test_ac6_a_reserved_entry_with_a_null_hash_is_not_compared` | PASS |
| (6) | 編號從所有角色的最大號加 1 | Lg `test_ac6_numbering_starts_after_the_largest_number_of_every_role`（最大號是 `holdout` 或 `excluded` 時）；Lg `test_ac6_an_empty_list_numbers_accepted_uploads_from_t001_in_content_hash_order` | PASS |
| (6) | 同一批的所有排列得到相同的「雜湊 → 代號」對應 | Lg `test_ac6_every_order_of_one_batch_gives_the_same_hash_to_trip_id_mapping`（7 個輸入的全部 5040 種排列：3 個新檔、1 個與 `holdout` 相同、1 個與清單 `pace` 軌跡相同、1 個批內位元組重複、1 個不可讀取；對應與計數都只有一種）；批內**軌跡**重複的情形見 C-1 與 Lg `test_ac6_track_duplicates_inside_one_batch_keep_the_first_in_input_order` | PASS（C-1 的情形除外，交 DA） |
| (6) | 既有項目不變 | Lg `test_ac6_existing_entries_keep_their_values_and_order`；Lg `test_ac6_the_same_files_renamed_or_reordered_later_do_not_change_existing_ids`；Lg `test_ac6_without_an_accepted_upload_the_state_is_unchanged` | PASS |
| (6) | `T999` 用完時整批拒絕 | Lg `test_ac6_t999_is_the_last_number_and_an_overflowing_batch_is_refused_whole`（`T998` 後 1 個 → `T999`；2 個 → `MergeRefused("trip_id_exhausted")`；已到 `T999` 而沒有要編號的檔 → 不拒絕） | PASS |
| (6) | 不可讀取的檔不加入 | Lg `test_ac6_unreadable_uploads_are_not_added_and_are_counted_by_reason`（四個原因的計數依 `REASONS` 的順序） | PASS |
| (7) | 匯入閉包只有標準函式庫與 `ingest`、`contracts`；不含 `planner`、`app`、`kb`、LLM、HTTP、`logging`（AST） | Rd `test_ac7_imports_by_ast_are_the_standard_library_ingest_contracts_and_history[2]`；Rd `test_ac7_the_package_init_has_only_a_docstring_and_an_empty_all`；Rd `test_ac7_no_file_environment_network_or_log_use_by_ast[3]` | PASS |
| (7) | 同上（`python -I`） | Rd `test_ac7_python_isolated_closure_is_the_standard_library_ingest_and_history[2]`（載入的 `moto_copilot` 模組只有 `history`、`ingest` 與其子模組；沒有任何第三方套件；禁止清單都沒有載入，含 `ingest.__main__`）；Rd `test_ac7_python_isolated_the_package_loads_no_submodule` | PASS |
| (7) | 執行中沒有開檔與讀環境變數（monkeypatch 計數） | Rd `test_ac7_running_every_function_opens_no_file_and_reads_no_environment_variable`（audit hook 記錄 `open`、`os.listdir`、`os.scandir`、socket、`subprocess.Popen` 事件；`os.environ` 的讀取方法以 monkeypatch 計數；執行 `read_upload`（7 種輸入）、`trimmed_track`、`parse_store`、`plan_merge`、`dump_store`、`seed_state` 與 `repr`：兩者都是 0）；Rd `test_ac7_the_watchers_see_an_open_and_an_environment_read`（證明兩個監看會看到事件） | PASS |
| (8) | 錯誤訊息與 `repr` 不含輸入的值、雜湊或座標 | Rd `test_ac8_the_repr_holds_no_hash_coordinate_or_time`；Rd `test_ac8_errors_hold_no_input_value`；Lg `test_ac8_format_errors_name_a_rule_and_no_value`（47 個格式案例的訊息都是固定句加規則代碼，不含任何雜湊、代號、版本或檔名；帶標記字串的值不出現；沒有 chained exception）；Lg `test_ac8_reprs_hold_counts_only` | PASS |
| (9) | 突變至少涵蓋：拿掉保留項目的比對、拿掉軌跡雜湊的比對、改為依輸入順序編號、編號只看 `pace` 項目 | 第 8.2 節：M1、M2、M3、M4、M5 都被殺死（另 13 個突變） | PASS |
| 範圍 (3) | `seed_state` 的項目核對（DD-ING-11） | Lg `test_seed_maps_the_roles_keeps_the_trip_ids_and_ignores_other_keys`；Lg `test_seed_refuses_a_role_status_other_than_confirmed[4]`；Lg `test_seed_refuses_entries_that_break_the_format[10]`（兩個 `pace` 檔位元組或軌跡相同、`pace` 檔與 `holdout` 位元組相同 → 整份拒絕） | PASS |
| §6.0 | 共通規則 | 第 8.3、8.5 節 | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `reading.read_upload(data, *, max_bytes=MAX_FILE_BYTES) -> UploadRead` | DD-ING-3 的四步；`data` 必須是 `bytes`（或 `bytearray`），否則 `TypeError`；`max_bytes` 必須是非負整數，否則 `ValueError`。對不可用的內容不拋例外 |
| `reading.UploadRead` | 凍結的 dataclass：`content_sha256`、`track_sha256`、`reason`、`points`（tuple）、`rows`（公開版的列，`trip_id` 是 `PLACEHOLDER_TRIP_ID`）；建構時核對「可讀取 ⇔ 有軌跡雜湊、點與列」；`readable` 屬性；`repr` 只有雜湊是否存在、原因與計數 |
| `reading.content_sha256(data)`、`reading.track_sha256(points)` | DD-ING-2 |
| `reading.trimmed_track(points) -> list[TrackPoint]` | 預設 `IngestParams` 的 `clean_points` 後 `trim_ends` 的切片（DD-ING-10） |
| `ledger.TripEntry(trip_id, trip_role, content_sha256, track_sha256, origin)` | 凍結；建構時核對單一項目的規則；`number`、`to_json()`；`repr` 不含代號與雜湊 |
| `ledger.StoreState(pace_version, trips)` | 凍結；建構時核對 DD-ING-4 中「`pace_version` 是 `null` 若且唯若沒有 `pace` 行程」以外的全部規則（D-4）；`pace_trip_ids`、`count(role)`；`repr` 只有計數 |
| `ledger.parse_store(raw: bytes) -> StoreState` | DD-ING-4 全部規則；任何不符 → `StoreFormatError(rule)` |
| `ledger.dump_store(state) -> bytes` | 先核對版本規則，再輸出固定的位元組 |
| `ledger.plan_merge(state, reads) -> MergePlan` | DD-ING-5；`MergePlan` 有 `verdicts`、`trip_ids`（依輸入位置）、`added`、`state`（合併後，`pace_version` 不變；沒有接受任何檔時就是輸入的 `state`）與計數屬性 `n_added`、`skipped`、`skipped_reserved`、`unreadable`（依 `REASONS` 的順序） |
| `ledger.seed_state(entries) -> StoreState` | DD-ING-11 的項目核對（D-5）；回傳的 state 沒有 `pace_version` |
| `ledger.StoreFormatError(rule)` | `ValueError` 的子類別；`rule` 屬於 `RULES`；訊息是固定句加規則代碼 |
| `ledger.MergeRefused(reason)` | `reason` 屬於 `MERGE_REASONS`（`trip_id_exhausted`） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **判定的先後**：不可讀取（原因代碼）→ `reserved`（位元組等於清單中 `holdout` 或 `excluded` 的雜湊）→ `content`（等於清單中其他項目或同批先處理的檔）→ `track`（等於清單的 `pace` 或同批先被接受的檔）→ 接受。同批中與保留項目位元組相同的每一份都記為 `reserved` | DD-ING-5 列出的三類依序是不可讀取、重複、接受；DD-ING-2：與保留項目相同的檔「也記為重複」、另計 `skipped_reserved`。把 `reserved` 放在 `content` 之前，使每一份保留行程的複本都計入 `skipped_reserved`。不可讀取的檔即使與保留項目位元組相同也只計為不可讀取（C-2） |
| D-2 | 非 `pace` 的 `content_sha256` 接受大小寫的十六進位（DD-ING-4 的原文是「64 個十六進位字元」，`pace` 才寫「小寫」），輸出保留原樣；**唯一性與合併的比對一律以小寫比較** | 原文；只照原文接受大寫而以大小寫敏感比較，會使大寫的保留雜湊靜默地比對不到（H-3）。C-3 |
| D-3 | `not_gpx` 另外涵蓋：座標是 `nan` 或無窮大，與時間無法換算（`timestamp()` 或換到 `+08:00` 時 `OverflowError`、`ValueError`） | DD-ING-3 的「非數值」與 H-4 的拒絕而不猜測；否則這些檔會在 `build_rows` 或雜湊時拋出例外，使整批失敗。四個列出的例外類別照原文處理 |
| D-4 | `StoreState` 建構時不核對「`pace_version` 是 `null` 若且唯若沒有 `pace` 行程」；`parse_store` 與 `dump_store` 核對 | DD-ING-7：`store.json` 在同一次寫入中同時更新行程與版本，所以 ING-2 需要「已加入新行程、還沒有新版本」的中間狀態（`plan_merge` 與 `seed_state` 的結果）；`dump_store` 拒絕寫出不一致的狀態 |
| D-5 | `seed_state(entries)` 的每一項是 mapping：`trip_id`、行程對照表的 `trip_role`、選填的 `role_status`，以及 `content_sha256`、`track_sha256`；其他鍵（如 `source_file`）忽略、不複製；任何不符（含 `role_status` 不是 `confirmed`、兩個 `pace` 檔位元組或軌跡相同）以 `StoreFormatError` 整份拒絕 | DD-ING-11 的角色對應與拒絕條件；`--reserved-hashes` 檔的讀取、與行程對照表的逐項核對、開檔都屬 ING-2 |
| D-6 | `StoreFormatError` 帶一個固定的規則代碼（`RULES`），訊息是固定句加該代碼 | DD-ING-4「固定訊息，不含值」；代碼是程式常數，不是輸入的值，使測試能核對每一條規則各自拒絕 |
| D-7 | `UploadRead.rows` 以 `trip_id = "T000"` 建立 | DD-ING-3 原文；正式的列由 ING-2 依 DD-ING-6 以真正的代號重新計算 |
| D-8 | `repr` 也不含行程代號 | AC(8) 只要求不含輸入的值、雜湊、座標；DD-ING-9 的錯誤不含行程代號。較嚴格，沒有反效果 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`（含 `data/private/`、`data/bmw/`）、`.env`、任何真實 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有讀 GitHub Issue；沒有網路、API 或 LLM 請求。每一次搜尋都指定明確的路徑。測試中的座標都在 10°N、20°E 附近，時間都在 2030 年，代號與雜湊都是虛構或由合成位元組算出。

### 8.2 新測試與突變

新測試：第 5 節（兩檔 collect 149 個）。第一次執行 148 passed、1 failed（測試本身，第 4 節第 2 項）。

突變：把 `src/`、兩個測試檔、`tests/history_synthetic.py`、`tests/conftest.py`、`tests/fixtures/contract_v02/mock_dataset.json`、`pyproject.toml` 複製到 scratchpad，逐一套用以下突變、只執行兩個 history 測試檔，之後還原（主 checkout 沒有任何突變）。基準：`149 passed`。

| # | 突變 | 結果（失敗的測試，摘錄） |
| --- | --- | --- |
| M1 | **拿掉保留項目的比對**（`reserved` 的判定改為永不成立） | KILLED 4：`test_ac6_a_file_with_the_bytes_of_a_reserved_entry_is_skipped_and_never_becomes_pace[holdout]`、`[excluded]`、`test_ac6_a_reserved_entry_hash_in_upper_case_is_still_matched`、`test_ac6_every_order_…` |
| M2 | **保留項目完全不比對**（已知雜湊只收 `pace`，保留行程的複本會成為 `pace`） | KILLED 4（同 M1） |
| M3 | **拿掉軌跡雜湊的比對** | KILLED 7：`test_ac6_a_track_duplicate_with_other_bytes_…`、`test_ac6_without_an_accepted_upload_…`、`test_ac6_every_order_…`、`test_ac7_running_every_function_…` 等 |
| M4 | **改為依輸入順序編號** | KILLED 2：`test_ac6_an_empty_list_numbers_accepted_uploads_from_t001_in_content_hash_order`、`test_ac6_every_order_…` |
| M5 | **編號只看 `pace` 項目** | KILLED 7：`test_ac6_numbering_starts_after_the_largest_number_of_every_role`、`test_ac6_a_reserved_entry_with_a_null_hash_is_not_compared`、`test_ac6_a_file_with_the_bytes_of_a_reserved_entry_…[2]` 等 |
| M6 | 批內的位元組重複不比對 | KILLED 1：`test_ac6_byte_duplicates_in_the_batch_and_against_the_list_are_skipped` |
| M7 | 與清單的位元組重複不比對 | KILLED 1（同 M6） |
| M8 | `T999` 的上限差一 | KILLED 1：`test_ac6_t999_is_the_last_number_…` |
| M9 | 允許重複的 JSON 鍵 | KILLED 2：`test_ac5_bytes_that_are_not_strict_utf8_json_are_refused[duplicate …][2]` |
| M10 | 不核對 `trips` 的排序 | KILLED 3：`test_ac5_every_rule_refuses_the_whole_file[unsorted trips]`、`test_ac5_states_and_entries_…`、`test_ac8_format_errors_…` |
| M11 | 不核對 `pace_version` 與 `pace` 行程的一致 | KILLED 5：`test_ac5_every_rule_…[3]`、`test_ac5_a_state_breaking_the_version_rule_cannot_be_dumped` 等 |
| M12 | 保留雜湊以大小寫敏感比對 | KILLED 1：`test_ac6_a_reserved_entry_hash_in_upper_case_is_still_matched` |
| M13 | 不核對 `role_status` | KILLED 4：`test_seed_refuses_a_role_status_other_than_confirmed[4]` |
| M14 | 剛好等於上限也算 `too_large` | KILLED 2：`test_ac3_too_large_is_one_byte_over_the_limit_and_is_not_parsed`、`test_ac3_the_default_limit_boundary` |
| M15 | 軌跡雜湊只取小數 5 位 | KILLED 3：`test_ac1_track_sha256_is_the_sha256_of_the_fixed_lines`、`test_ac1_a_change_at_the_sixth_decimal_…[lat]`、`[lon]` |
| M16 | 接受 `nan`、無窮大的座標 | KILLED 2：`test_ac3_not_gpx[nan lat]`、`[infinite lon]` |
| M17 | `trimmed_track` 抽稀 | KILLED 1：`test_ac4_trimmed_track_is_the_slice_…` |
| M18 | 超過上限的檔先被解析 | KILLED 2（同 M14） |

18 個突變全部被殺死。派工要求的「重複的規則、保留與被排除項目的略過、確定性的編號」分別由 M3／M6／M7、M1／M2、M4／M5 證明；AC(9) 的四項是 M1（與 M2）、M3、M4、M5。

### 8.3 匯入、檔案、環境變數與網路

- AST：`reading.py`、`ledger.py` 的匯入只有標準函式庫（`hashlib`、`io`、`math`、`xml.etree.ElementTree`、`collections.abc`、`dataclasses`、`__future__`、`json`、`re`）、`moto_copilot.ingest`（`reading`）與 `moto_copilot.history.reading`（`ledger`）；沒有 `open`、`print`、`environ`、`getenv`、`getLogger`、`unlink` 等呼叫（Rd `test_ac7_*`）。
- `python -I`：見第 5 節 AC(7)。`contracts` 在 DD-ING-1 中允許，但 ING-1 的兩個模組實際沒有匯入它（`validate_derived_segments` 只在測試中使用）。
- 執行中：audit hook 與 `os.environ` 的監看都是 0（Rd `test_ac7_running_every_function_…`）。
- XML：`python 3.11.2`、`expat_2.5.0`。手動以合成文件核對（沒有寫成測試，因為結果依 expat 的版本而定）：十層實體展開（billion laughs）的文件 0.09 秒內得到 `not_gpx`；`SYSTEM` 外部實體得到 `not_gpx`（ElementTree 不解析外部實體）。

### 8.4 私有資訊不出現在輸出

`repr` 與錯誤訊息見第 5 節 AC(8)。`dump_store` 的輸出只有封閉的鍵、代號、角色、雜湊、`origin` 與版本（Lg `test_ac5_the_dump_holds_only_the_closed_keys_…`）。`history` 沒有 `print`、log 或標準輸出。

### 8.5 凍結檔、範圍與私有資料閘門

派工時 HEAD 是 `9c2cb2a`，SPEC-ING 的基線是 `b0e064c`；實作 commit `583f894` 的 parent 是 `bfed5e1`。

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| 本 Ticket 的 diff 只有 §6.1 的六個新檔 | `git diff-tree --no-commit-id --name-status -r 583f894`；`git show --stat 583f894` | `A` 六個：`src/moto_copilot/history/__init__.py`（15 行）、`ledger.py`（353）、`reading.py`（157）、`tests/history_synthetic.py`（97）、`tests/test_history_ledger.py`（497）、`tests/test_history_reading.py`（448）；`6 files changed, 1567 insertions(+)` |
| FM-6 與凍結的目錄沒有變更、沒有新增檔（SING-AC3、§6.0） | `git diff --stat b0e064c..583f894 -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments`；同範圍與 `experiments/e1_lite` 的 `--name-status` | 皆空（0 行） |
| E1／E2 凍結檔 | `git diff --stat b0e064c..583f894 -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py experiments/freeze experiments/e2` | 空；`tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 未修改、在完整 pytest 中通過（SPEC-ING §6.0 把它寫在 `test_e2_groups.py`，實際在 `test_e2_runner.py`，同 `issue-68.md` 的 C-4） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | `0`；`583f894` 沒有任何 `.gpx` |
| 換行 | `git ls-files --eol -- <六個檔>` | 都是 `i/lf` |
| 測試的資料位置 | 程式閱讀 | ING-1 的測試不建立保存區、不寫 GPX；唯一寫檔的是 Rd `test_ac7_the_watchers_see_an_open_and_an_environment_read`（`tmp_path` 下的 `synthetic-probe.txt`） |

E2 的 EF-6 鍵集合在 HEAD 上因新套件 `history/` 不同（SPEC-ING §4 第 3 項、TI-ING-E2-VERIFY，由 SPEC-DOC v3 寫明），不屬本 Ticket。

### 8.6 結案前的高風險類別重新判定

以最終 diff（第 8.5 節，只有 §6.1 的六個新檔）重新判定：H-1 不涉及；H-2、H-3、H-4 涉及，範圍與第 0 節相同（沒有開檔、寫檔、送出或 log 的程式；保留項目只以呼叫者提供的雜湊比對；不可讀取的檔與不合格的清單都拒絕）。沒有第 0 節以外的類別。

### 8.7 完整 pytest 與 `contracts` 指令

- 完整 pytest（主 checkout、Git Bash、repo 根目錄；`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`）：**`16258 passed in 503.95s (0:08:23)`**，exit 0。執行時本 Ticket 的六個檔與 `583f894` 位元相同（`git diff --quiet 583f894 -- <六個檔>` 成立）；同一 checkout 中其他 Executor 的檔（KB-1）也在其中，沒有失敗。
- 兩個新測試檔單獨執行：`149 passed`。
- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`，exit 0。

## 9. 剩餘工作

- ING-2（`store.py`、`__main__.py`）依賴本 Ticket 結案；它會使用 `plan_merge` 的 `state` 加上新版本寫出，`seed_state` 的輸入由 `load_manifest`、`--reserved-hashes` 與讀取的 `pace` 檔組成（D-4、D-5）。
- C-1～C-3 交 DA（第 10 節）。

## 10. Concerns

| ID | 內容 | 對象 |
| --- | --- | --- |
| C-1 | **DD-ING-5 的兩句在一個邊界情形互相矛盾。** 「依輸入的順序判定每個檔」與 DD-ING-2「同一批中先被接受的檔」使同一批中**軌跡相同、位元組不同**的兩個檔（例如同一趟以兩種格式匯出）由輸入順序決定哪一個被接受（Lg `test_ac6_track_duplicates_inside_one_batch_keep_the_first_in_input_order`）；被接受的檔的 `content_sha256` 不同，接續編號的順序也可能改變，所以「同一批的不同排列得到相同的對應」（AC(6)）在這個情形不成立。其他所有情形（含批內位元組重複、與清單的軌跡重複、保留項目、不可讀取）兩句一致，AC(6) 的 5040 種排列測試通過。本實作依原文的輸入順序。**問 DA**：這個情形以哪一句為準？若以排列不變為準，做法是依 `content_sha256` 由小到大（相同時依輸入位置）處理，判定仍依輸入位置回報；改動是 `plan_merge` 的一行與兩個測試 | **DA** |
| C-2 | 與保留項目位元組相同、但本身不可讀取（例如太短）的檔，記為不可讀取，不計入 `skipped_reserved`（D-1）。兩種計法都不會使它成為 `pace`；只影響畫面上的計數與原因。**問 DA** 是否要改為優先記為 `reserved` | **DA** |
| C-3 | DD-ING-4 對非 `pace` 的 `content_sha256` 只寫「64 個十六進位字元」，本實作接受大寫並以小寫比對（D-2）。若 DA 的意思是一律小寫，改為拒絕大寫只需改一個樣式；但 ING-2 的 `--reserved-hashes` 若來自 Q-ING-1 (B)（acceptor 自己計算，例如 PowerShell 的 `Get-FileHash` 輸出大寫），就需要先轉小寫或明確拒絕。**問 DA** 確認 | **DA** |
| C-4 | D-3 在 DD-ING-3 列出的四類例外之外，把非有限的座標與無法換算的時間也歸為 `not_gpx`（否則整批會因例外而失敗）。Reviewer 可據以判斷是否屬實作細節 | Reviewer |
| C-5 | 真實檔案重新匯出時位元組或軌跡點是否穩定、50 MB 上限是否合適，都沒有以真實資料驗證（NOT VERIFIED，SPEC-ING §9 的已知不涵蓋；需要 RB-7）。XML 的實體防護只在本機的 expat 2.5.0 手動核對 | 記錄 |

## 11. Commits

| Commit | 內容 |
| --- | --- |
| `583f894` | 實作與測試（六個新檔） |
| 本 worklog 的 commit | record-only：`docs/governance/records/worklog/issue-79.md` |
