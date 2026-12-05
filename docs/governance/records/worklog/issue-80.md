# Worklog — Issue #80（ING-2）：保存區、Profile 更新與由行程對照表建立（`history/store.py`、`history/__main__.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | ING-2（GitHub Issue #80），SPEC-ING v1 的第二張 Ticket（§6.2），cycle 1；G-ING |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-ing.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 334 是本次派工；並行度 2，同一 checkout 中有 KB-2 的 Executor 與 Orchestrator。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-2**、**H-3**、**H-4**（SPEC-ING §6.2 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | **DONE（P8 結案，待派工者在新 worktree 執行完整 pytest）**。cycle 1：實作 `84044d1`，worklog `fbd780a`；DA 對 C-1～C-5 的裁決（`decision-20261203-issue80-qda.md`，commit `916f795`，SPEC-ING §17 CL-ING-4～6）：五項都在契約內，R1 之前不需要修正。**R1（agy）：Verdict PASS，0 blocking、0 non-blocking**（`docs/governance/records/audit/issue-80-c1-r1.md`，commit `bc51460`）。最終 subject **`84044d1`**（第 12 節） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `b8ced6e`；工作期間 Orchestrator、KB-2 的 DA 與 Executor 在同一 checkout 加了 `2efa216`、`be24137`、`e78db6b`、`a416df3`、`18fd8fe`（都不碰本 Ticket 的檔）。實作 commit 的 parent 是 `18fd8fe` |
| 受審 subject | **`84044d1`**（實作與測試）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

開始時的判定；結案前以最終 diff 重新判定（第 8.6 節）。Formal：DA 已在 SPEC-ING §6.2 標示 H-2、H-3、H-4，依 §4 第 3 項不自行降級。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | `history` 不讀環境變數、`.env` 或 secrets，沒有 client、端點、付費呼叫或 log（第 8.3 節的 AST、`python -I` 與執行中的監看） |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示） | 3.2 第 1 項：本 Ticket 決定上傳的 GPX 位元組與衍生輸出寫到哪裡（呼叫者提供的保存區資料夾，沒有預設路徑；`gpx/` 以雜湊命名、不保存原始檔名；`rows/` 只有公開版的列）；3.2 第 5 項：上傳檔的保存。測試只用 `tmp_path` 與測試執行時產生的合成 GPX（10°N、20°E 附近、2030 年），沒有 `.gpx` 進 git；`seed` 只對 `tmp_path` 執行。錯誤訊息、`repr` 與標準輸出沒有檔名、路徑、雜湊、座標、時間或行程代號（第 5 節 AC(10)(12)） |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 3.3 第 1 項：保留行程與被排除行程不開啟、不 stat、不雜湊（`seed` 的開檔紀錄，AC(10)）；它們不進 `gpx/`、列、表頭與 `tracks`（AC(4)）；`user-` 與 `research-` 分離（只以 `kind="user"` 建立配速表；突變 M12） |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示） | 3.4 第 3 項：配速表無法建立時取消更新且什麼都不寫（`no_timed_segment`、`invalid_rows`）；讀取時版本、表頭、`rows` 或保存的 GPX 任何一項不一致 → `StoreInconsistent`、不回傳任何表；鎖存在 → `StoreBusy` |

## 1. Contract reference

契約鏈：OC-1 → SPEC-ING v1 → Issue #80。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path> \| sha256sum`，LF；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-ING v1，`docs/governance/records/decisions/derivation-spec-ing.md`（§1～§15 在 `b0e064c`，§16 CL-ING-1～3 在 `cdc79ba`） | `8f2cb0fcc013c8e2d315ab38733d2cb5514542d5b276f447b86bf33f52991d56`（`cdc79ba`） |
| DA record | `docs/governance/records/decisions/decision-20261203-issue79-qda.md`（CL-ING-3 的依據） | `273ced14594f9ee892874fd81b396ce39d41b9a2b61aef861536b793d14cc8ec`（`cdc79ba`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #80：SPEC-ING §6.0＋§6.2＋引用行 | Body UTF-8 SHA-256 `e7612606f96cfeb91e6fe40a0946a6e2e4c923945dcc95b95e9ab743d42a762c`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止），以 SPEC-ING §6.0、§6.2 與 §16 的原文工作 |

適用的契約內容：SPEC-ING §5 的 DD-ING-1（模組與匯入）、DD-ING-5～DD-ING-11、DD-ING-9（錯誤與輸出）、DD-ING-14（用語）；§6.0 的共通規則；§6.2 的範圍 (1)(2)、檔、AC(1)～(13)、H-2／H-3／H-4；§9 的 SING-AC3～AC5；§16 的 **CL-ING-3**（派工明示：AC(10) 增加「`--reserved-hashes` 中大寫的雜湊被接受，寫出的 `store.json` 中是小寫；之後上傳與它位元組相同的檔被判為 `reserved`」；Issue 本文早於它，以 derivation 為準）。ING-1（#79，最終 subject `50c62a2`）的 `reading`、`ledger` 原樣重用。

**派工的追加限制**：只新增 `src/moto_copilot/history/store.py`、`history/__main__.py`、`tests/test_history_store.py`、`tests/test_history_seed.py`，可以擴充 `tests/history_synthetic.py`，加上本 worklog；不修改 `ingest/`、`pace/`、`contracts/`、FM-6 的目錄與 E1／E2 的凍結檔（D-39）；ING-1 的檔需要修改時停止並回報 BLOCKED（沒有發生）；只用合成資料、不連網、不讀 `.env`、不讀 `data/`；`seed` 只對 `tmp_path` 執行；以 `git commit --only` 只提交自己的路徑；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰 KB-2 的檔。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a12ecf58158ba5af1`（`agent-a12ecf58158ba5af1.meta.json`：`agentType` 是 `gov-executor`，description「Executor ING-2 (#80)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 `{('claude-opus-5-5', 'high'): 153}`，只有一個元素，等於事件 334 的 mapping（O-1）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.2 列出的檔）：

- `src/moto_copilot/history/store.py`：`ProfileStore`（`create`、`open`、`update`、`current`、`tracks`、`status`）、`seed_store`、`StoreBusy`、`StoreInconsistent`、`UpdateRefused`、`SeedRefused`、`UpdateResult`、`CurrentPace`、`StoreStatus`；常數 `MIN_SEGMENTS = 30`、`REFUSALS`、`SEED_REFUSALS`、`CHECKS`、檔名與格式名稱。
- `src/moto_copilot/history/__main__.py`：`seed` 子命令（exit code 0 成功、2 拒絕；寫入失敗 1，D-6）。
- `tests/test_history_store.py`（32 個測試函式）、`tests/test_history_seed.py`（16 個測試函式）；兩檔共 collect 103 個測試。

**擴充**：`tests/history_synthetic.py` 在檔尾新增 `curved_ride`、`curved_gpx`（固定轉彎率的合成行程，可選每 `every_s` 秒一點與一次停留）與 `snapshot`（`tmp_path` 中每個檔的位元組）；既有函式不變，ING-1 的測試照常通過。

**沒有修改**：任何其他既有檔，含 ING-1 的 `__init__.py`、`reading.py`、`ledger.py` 與兩個 ING-1 測試檔；`ingest/`、`pace/`、`contracts/`、`experiments/`（含 `e1_lite/`、`freeze/`、`e2/`）、兩個 `prompts.py`、`budget.py`、`planner/`、`app/`、`kb/`、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；KB-2 的檔。

**排除**（§6.2 之外）：介面（ING-3）；正式入口的保存位置與 `ProductBackend` 的接線（CONF-1，TI-ING-CONF）；以真實 GPX 建立保存區（W-ING-SEED）；文件同步（SPEC-DOC v3，TI-ING-DOC）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首與第 3.6、7 節；SPEC-ING（`derivation-spec-ing.md`）全文（§1～§16）；`decision-20261203-issue79-qda.md` 全文；ING-1 worklog `issue-79.md`（格式與介面）；run record 事件 333～335 的列。原始碼（唯讀）：`history/__init__.py`、`reading.py`、`ledger.py`；`ingest/__init__.py`、`segments.py`（`build_rows`、`trim_ends`、曲率）、`ingest/__main__.py` 全文；`pace/__init__.py`、`table.py`（`build_pace_table`、`create_pace_table`、`latest_user_pace_table`、`load_pace_table`、`timed_rows`、`compute_eta`）；`contracts/validate.py` 的函式清單與 `expected_break_times`；`app/mtc_app/backend.py` 的 `profile_summary_from`；測試（唯讀）：`tests/history_synthetic.py`、`tests/test_history_reading.py`（匯入、`python -I` 與 audit hook 的寫法）、`tests/test_eta.py`（合成路線）、`tests/conftest.py`、`pyproject.toml`。
2. 實作兩個程式檔，擴充 `history_synthetic.py`，寫兩個測試檔（第 5～7 節）。第一次執行只有一個失敗，是測試本身：`test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed` 用來當「另一批」的合成檔與失敗那次的檔只差日期與起點經度，公開版的列（沒有 `start_time`）位元相同，所以孤立的 `rows` 檔被正確地當作相同內容重用；改用不同長度的合成檔。另加 `test_ac11_a_file_already_at_a_target_name_with_other_bytes_is_never_overwritten`（突變 M22 的需要）。
3. Self-verification（第 8 節）：新測試、24 個突變（scratchpad 中的副本）、FM-6 與凍結檔、私有資料閘門、完整 pytest、`contracts` 指令。
4. 本機 commit（實作與測試）`84044d1`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。St＝`tests/test_history_store.py`、Sd＝`tests/test_history_seed.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | `create` 拒絕不存在或非空的資料夾 | St `test_ac1_create_refuses_a_missing_or_non_empty_folder`（不存在、有檔、有空的子資料夾、是檔而不是資料夾；被拒時資料夾內容不變；訊息不含路徑）；St `test_ac1_create_makes_an_empty_store_that_opens`（只有 `store.json`、`gpx/`、`rows/`、`pace/`；`store.json` 等於空清單的 `dump_store`；`current()` 是 `None`；計數都是 0） | PASS |
| (1) | `open` 拒絕不合格的 `store.json` | St `test_ac1_open_refuses_a_store_json_that_breaks_the_format[6]`（不是 JSON、非 UTF-8、多出的鍵、重複的鍵、其他格式名稱、`pace_version` 與 `pace` 行程不一致 → `StoreFormatError`，沒有 chained exception；`current()` 同樣拒絕）；St `test_ac1_open_refuses_a_folder_without_a_store`（沒有 `store.json` → `FileNotFoundError`；缺子資料夾 → `StoreInconsistent`） | PASS |
| (2) | 第一次更新：`gpx/` 只有以雜湊命名的 `pace` 檔、位元組與輸入相同；`rows/user-01.json`、`pace/user-01.json`、`store.json` 的 `pace_version` 都是 `user-01` | St `test_ac2_the_first_update_writes_hash_named_pace_files_rows_pace_table_and_store_json`（3 個合成檔；`gpx/` 的名稱與位元組；資料夾中沒有其他檔；`rows` 檔的鍵順序與格式名稱；清單的代號依雜湊順序、`origin = upload`、兩個雜湊） | PASS |
| (2) | 配速表的速度、停等比例、`margin_coeff`、各類別路段數等於以同一批列直接呼叫 `pace.build_pace_table` 的結果（版本與 `built_at` 除外） | St `test_ac2_the_pace_table_equals_build_pace_table_on_the_same_rows`（列由 `read_gpx`、`build_rows`、`to_public` 獨立重算並等於保存的列；表頭除版本與 `built_at` 外全等、類別的速度、停等比例與路段數全等；為了不是空洞的比較：三個類別都有速度且各不相同、至少一個停等比例大於 0；`MIN_SEGMENTS == 30`） | PASS |
| (3) | 第二次更新（新檔加上改名的舊檔）：建立 `user-02`；既有 `trip_id` 不變 | St `test_ac3_a_new_file_and_a_renamed_old_one_build_user_02_and_keep_the_trip_ids`（判定 `content`、`accepted`；既有三個項目不變；新的是 `T004`；先前的每個檔位元組不變，新增的只有一個 GPX、`rows/user-02.json`、`pace/user-02.json`；列等於獨立重算） | PASS |
| (3) | 只上傳重複的檔時 `added = 0`、沒有新版本、任何檔的位元組不變 | St `test_ac3_only_duplicates_add_nothing_and_change_no_byte`（位元組重複與軌跡重複；整個資料夾的位元組快照不變）；St `test_ac3_unreadable_files_are_counted_and_not_stored`（四種原因中的三種的計數；不可讀取的不保存） | PASS |
| (4) | 保留項目：與它雜湊相同的檔被略過；`gpx/`、列、表頭都沒有保留項目；`tracks` 對保留項目的代號報錯 | St `test_ac4_files_with_the_bytes_of_reserved_entries_are_skipped_and_never_stored[2]`（`holdout`、`excluded` 各一個，另有雜湊未知的 `holdout`；保留雜湊小寫與大寫兩種；`skipped_reserved = 2`；新檔編為 `T008`；`tracks` 對三個保留代號與混合的請求都是 `ValueError`，訊息不含代號）；另 Sd `test_ac10_seed_maps_the_roles_keeps_the_trip_ids_and_builds_user_01` 的後段 | PASS |
| (5) | 在 gpx、rows、pace table、`os.replace` 各步驟注入失敗 → `store.json` 不變，`current()` 回傳先前的表或 `StoreInconsistent`；之後的一次更新成功並恢復一致 | St `test_ac5_a_failure_at_any_step_leaves_store_json_and_the_current_table_unchanged[4]`（以 `OSError` 注入：gpx 是兩個新檔中的第二個、rows、`create_pace_table`、`os.replace`；`store.json` 位元相同、鎖已移除；前三步 `current()` 等於先前的表，`os.replace` 那步留下較新的 `pace/user-02.json` → `StoreInconsistent("version")`；同一批重試成功，版本是 `user-02` 或 `user-03`，表頭、列與 `tracks` 一致）；St `test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed`（C-1）；St `test_ac5_a_refused_update_writes_nothing`（`trip_id_exhausted`） | PASS |
| (6) | `store.lock` 存在時 `update` 與 `current` 都是 `StoreBusy` 且什麼都不寫；成功與失敗後鎖都被移除 | St `test_ac6_a_lock_makes_every_read_and_update_busy_and_nothing_is_written`（`update`、`current`、`status`、`tracks`；整個資料夾的快照不變，既有的鎖也沒有被移除）；St `test_ac6_the_lock_exists_during_an_update_and_is_removed_after_success_and_failure`（更新進行中鎖存在；成功、`UpdateRefused`、注入 `OSError` 與空的批次之後都不存在） | PASS |
| (7) | 孤立的較新配速表、表頭 `trip_ids` 不符、`rows` 版本不符 → `StoreInconsistent` | St `test_ac7_an_orphan_newer_pace_table_is_inconsistent`；St `test_ac7_a_pace_table_or_rows_file_that_disagrees_is_inconsistent[9]`（表頭 `trip_ids`、表頭版本、類別速度違反契約 3、`rows` 版本、`rows` 格式名稱、`rows` 多出的鍵、`rows` 只有一趟、`rows` 有其他代號、`rows` 違反契約 1；各自的檢查代碼）；St `test_ac7_a_missing_or_broken_file_is_inconsistent[3]` | PASS |
| (7) | 保存的 GPX 位元組被改動 → `tracks` 與下一次 `update` 報錯 | St `test_ac7_changed_stored_gpx_bytes_make_tracks_and_the_next_update_fail[2]`（改動與刪除；`StoreInconsistent("gpx")`；`update` 之後整個資料夾不變） | PASS |
| (8) | 配速表無法建立 → `UpdateRefused("no_timed_segment")`，保存區不變 | St `test_ac8_without_a_timed_segment_the_update_is_refused_and_nothing_written`（每 20 秒一點的合成檔：可讀取但每段都是 `suspect`；整個資料夾不變、`current()` 仍是 `None`）；St `test_ac8_a_file_without_timed_segments_joins_an_existing_table`（已有計時路段時照常加入，D-8） | PASS |
| (8) | 只有一個類別足夠的單一檔 → 建立配速表、其他類別沒有速度；`compute_eta` 對含不足類別的合成路線得到 `unknown` | St `test_ac8_one_file_with_one_sufficient_category_builds_a_table_and_other_categories_are_unknown`（44 km 直線的合成檔：一個類別 40 段有速度，另兩個類別速度與停等比例都是 `None`；含不足類別的路線 `status = unknown` 且每段沒有時間；只含足夠類別的路線 `ok`） | PASS |
| (9) | `tracks` 等於 ING-1 `trimmed_track` 的結果；只接受目前表頭的代號 | St `test_ac9_tracks_are_the_trimmed_tracks_of_the_stored_files`（兩次更新後三趟；等於 `trimmed_track(read_gpx(...))`；兩端已裁切；含 120 秒停留的點；重複的請求代號只回一次，順序依請求）；St `test_ac9_tracks_accepts_only_trips_of_the_current_table[5]`（不在表頭的代號、混合、非字串、小寫；一個字串 → `TypeError`） | PASS |
| (10) | `seed`：合成的行程對照表與 `tmp_path` 的 GPX 資料夾；角色對應與 `trip_id` 原樣保留 | Sd `test_ac10_seed_maps_the_roles_keeps_the_trip_ids_and_builds_user_01`（`pace`、`holdout`、`excluded` 與其他角色 → `excluded`；代號不連續且原樣；`origin = seed`；`pace` 的兩個雜湊；保留雜湊來自 `--reserved-hashes`；`user-01` 的表頭只有 `pace`；`gpx/` 只有 `pace` 檔；之後上傳保留檔 → `reserved`，新檔接續為 `T011`）；Sd `test_ac10_without_reserved_hashes_the_non_pace_hashes_are_unknown` | PASS |
| (10) | monkeypatch 開檔紀錄證明非 `pace` 項目從未被開啟、stat 或雜湊 | Sd `test_ac10_non_pace_entries_are_never_opened_stat_or_hashed[2]`（audit hook 的 `open`、monkeypatch 的 `os.stat`、`os.lstat`（因而涵蓋 `Path.stat`、`exists`、`is_file`）與 `ingest.__main__.short_name`；非 `pace` 的四個檔都放在 GPX 資料夾中，名稱一次都沒有出現；正向對照：三個 `pace` 檔都被開啟與 `lstat`，Windows 上也被查短檔名）；Sd `test_ac10_the_watch_sees_an_open_and_a_stat_of_a_non_pace_file`（監看本身會看到事件） | PASS |
| (10) | `--reserved-hashes` 的缺漏、多出、樣式錯誤 → 開啟任何檔之前拒絕 | Sd `test_ac10_reserved_hash_problems_refuse_before_any_gpx_file_is_opened[19]`（缺漏、多出未知代號、多出 `pace` 代號、同一代號兩次、63／65 字元、非十六進位、數字、`null`、代號非字串、項目多出或缺少鍵、其他格式名稱、頂層多出鍵、`entries` 不是陣列、兩個代號同一個雜湊（大小寫不同）、不是 JSON、重複的鍵、非 UTF-8 → `SeedRefused("reserved_hashes")`；沒有任何 GPX 被開啟、stat 或查短檔名；保存區仍是空的）；Sd `test_ac10_a_missing_reserved_hash_file_is_refused` | PASS |
| (10) | `role_status` 不是 `confirmed` → 拒絕 | Sd `test_ac10_a_role_status_other_than_confirmed_refuses[2]`（`pace` 與 `holdout` 項目；開啟任何 GPX 之前） | PASS |
| (10) | `pace` 檔不可讀取或彼此重複 → 整次拒絕、保存區不變 | Sd `test_ac10_a_bad_pace_file_refuses_the_whole_run_and_writes_nothing[7]`（不是 GPX、太短、沒有帶時間的點 → `pace_unreadable`；與另一個 `pace` 位元組相同、軌跡相同、與保留檔位元組相同 → `pace_duplicate`；全部沒有計時路段 → `UpdateRefused("no_timed_segment")`；保存區是空的、行程對照表位元不變）；另 Sd `test_ac10_the_store_folder_must_exist_and_be_empty`、Sd `test_ac10_manifest_problems_are_refused_before_any_gpx_file_is_opened`（沒有對照表、名稱不在資料夾、大小寫不同的名稱、同一檔兩種角色、重複代號） | PASS |
| (10) | 標準輸出只有計數（以合成檔名、路徑、雜湊與代號掃描輸出，皆不出現） | Sd `test_ac10_the_command_prints_counts_only`（輸出整行固定；掃描 `tmp_path`、資料夾名、`synthetic-`、七個雜湊、任何 64 位十六進位與 `T` 加三位數）；Sd `test_ac10_the_command_refuses_with_exit_code_2_and_prints_no_name[3]`；Sd `test_ac10_the_command_needs_the_subcommand_and_its_arguments`；Sd `test_ac10_python_dash_m_runs_the_seed`（`python -I` 以 `runpy` 執行 `moto_copilot.history`：exit 0 與 2） | PASS |
| (10) CL-ING-3 | `--reserved-hashes` 中大寫的雜湊被接受，寫出的 `store.json` 中是小寫；之後上傳與它位元組相同的檔被判為 `reserved` | Sd `test_cl_ing_3_upper_case_reserved_hashes_are_stored_in_lower_case_and_still_match`（四個大寫雜湊；`store.json` 的七個 `content_sha256` 都是小寫；上傳四個保留檔 → 都是 `reserved`、`skipped_reserved = 4`） | PASS |
| (11) | 除了 `store.json` 的取代與 `store.lock` 的刪除，沒有任何檔被刪除或覆寫（monkeypatch `os.remove`、`os.unlink`、`Path.unlink`、`shutil.rmtree` 計數） | St `test_ac11_no_file_is_deleted_or_overwritten_except_store_json_and_the_lock`（另監看 `os.rmdir`、`os.rename`、`Path.rmdir`、`Path.rename`、`os.replace`；建立、三種更新、拒絕的更新、讀取與一次注入失敗：刪除只有 5 次 `store.lock`、`os.replace` 只有 3 次且目的都是 `store.json`、來源都是同資料夾的暫存檔；每一步之前存在的檔（`store.json` 除外）位元組都不變）；St `test_ac11_a_file_already_at_a_target_name_with_other_bytes_is_never_overwritten[2]`（`gpx/`、`rows/` 的目標名稱已有不同位元組 → `StoreInconsistent`、整個資料夾不變）；Sd `test_ac11_the_seed_deletes_and_overwrites_nothing` | PASS |
| (12) | 匯入限制同 ING-1 AC(7)（另加 `pace`、`ingest.__main__`） | St `test_ac12_imports_by_ast[2]`（標準函式庫與 `history`、`ingest`、`pace`、`contracts`；`ingest.__main__` 只在 `store.py`）；St `test_ac12_python_isolated_closure[2]`（`python -I`：在 `contracts`、`pace`、`ingest` 自己載入的模組之外只多了標準函式庫與 `history`；匯入時沒有載入 `ingest.__main__`；禁止清單（LLM、HTTP、`socket`、`ssl`、`logging`、`streamlit`、`planner`、`app`、`kb` 等）都沒有載入） | PASS |
| (12) | 不讀環境變數、不連網、不寫 log | St `test_ac12_store_has_no_environment_log_network_print_or_other_delete_by_ast`（`store.py` 沒有 `environ`、`getenv`、`getLogger`、`print`、`unlink`、`rmtree`、`rename` 等；`remove` 與 `replace` 各只有一處）；St `test_ac12_running_the_store_reads_no_environment_variable_and_makes_no_network_request`（建立、兩次更新、讀取、`tracks`、`status`、拒絕的更新、`open`：`os.environ` 的讀取 0 次、socket／subprocess 的 audit 事件 0 個）；St `test_ac12_the_watchers_see_an_environment_read_and_a_socket`（正向對照） | PASS |
| (12) | 錯誤訊息與 `repr` 不含路徑或值 | St `test_ac12_errors_and_reprs_hold_no_path_or_value`（七類錯誤：`FileNotFoundError`、`FileExistsError`、`ValueError`、`UpdateRefused`、`OSError`、`StoreInconsistent`、`StoreBusy`；不含 `tmp_path`、資料夾名、`synthetic-`、`2030`、座標、任何 64 位十六進位、`T` 加三位數；沒有 chained exception）；`repr` 只有計數 | PASS |
| (13) | 突變至少涵蓋：拿掉一致性核對、`os.replace` 改為直接寫入、拿掉鎖、`seed` 開啟非 `pace` 項目、重新計算時漏掉既有行程 | 第 8.2 節 | PASS |
| §6.0 | 共通規則 | 第 8.3～8.5 節 | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `ProfileStore.create(directory)` | 資料夾必須存在且是空的（否則 `FileNotFoundError`／`FileExistsError`，固定訊息）；建立 `gpx/`、`rows/`、`pace/` 與空清單的 `store.json` |
| `ProfileStore.open(directory)` | 沒有 `store.json` → `FileNotFoundError`；缺子資料夾 → `StoreInconsistent("missing")`；`store.json` 不合格 → `StoreFormatError` |
| `update(datas, *, now) -> UpdateResult` | DD-ING-5～DD-ING-7（第 7 節 D-2～D-4）；`now` 必須是有時區的 `datetime`；`datas` 是 `bytes` 的序列 |
| `current() -> CurrentPace \| None` | DD-ING-7 的核對；`CurrentPace` 有 `header`、`categories`、`rows`（公開版的列） |
| `tracks(trip_ids) -> dict` | DD-ING-10；代號 → `trimmed_track` 的點；只接受目前表頭的代號（否則 `ValueError`） |
| `status() -> StoreStatus` | 各角色的趟數與雜湊未知的趟數 |
| `seed_store(directory, *, trip_manifest, gpx_dir, reserved_hashes=None, now) -> ProfileStore` | DD-ING-11 |
| `StoreBusy`、`StoreInconsistent(check)`、`UpdateRefused(reason)`、`SeedRefused(reason)` | 固定訊息；`check` ∈ `CHECKS`、`reason` ∈ `REFUSALS`（`no_timed_segment`、`trip_id_exhausted`、`invalid_rows`）或 `SEED_REFUSALS`（`store_folder`、`manifest`、`role_status`、`reserved_hashes`、`pace_entries`、`pace_unreadable`、`pace_duplicate`） |
| `UpdateResult` | `verdicts`（依輸入位置）、`added`、`skipped`、`skipped_reserved`、`unreadable`（依 `REASONS` 的順序）、`pace_version`（新版本或 `None`）；`repr` 只有計數 |
| `python -m moto_copilot.history seed --trip-manifest M --gpx-dir D --store S [--reserved-hashes R]` | 標準輸出一行計數；exit 0／2（拒絕，`refused: <代碼>`）／1（寫入失敗） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | 拒絕與不一致帶一個固定的代碼（`UpdateRefused.reason`、`SeedRefused.reason`、`StoreInconsistent.check`），訊息是固定句加該代碼；不含檔名、路徑、雜湊、代號。`SeedRefused` 是 `seed_store` 專用的拒絕，DD-ING-9 沒有列出，但 `UpdateRefused` 的原因是 ING-3 要對應文字的封閉集合，不宜加入 seed 的原因 | DD-ING-9「固定訊息」；DD-ING-11 的各種拒絕；與 ING-1 D-6 相同的做法 |
| D-2 | **任何寫入之前先在記憶體中完成所有判定**：重算全部 `pace` 行程的列、契約 1 核對、計時路段的有無、以 `pace.build_pace_table` 試算配速表並以 `validate_pace_table` 核對，再核對各目標名稱（`pace/<版本>.json` 不存在；`rows/<版本>.json` 與新的 `gpx/<雜湊>.gpx` 不存在或位元相同）。之後才依 DD-ING-7 的順序寫入 | DD-ING-6「整次更新取消、保存區不變」、AC(8)「保存區不變」：若先寫 `gpx/` 再發現沒有計時路段，保存區就變了 |
| D-3 | 新版本號＝`pace/` 中 user- 最大號加 1（與 `create_pace_table` 的編號規則相同，用同一個檔名樣式），先用來命名 `rows/<版本>.json`；`create_pace_table` 回傳的版本不同就 `StoreInconsistent("version")`、不寫 `store.json` | DD-ING-7 的順序是 rows 先於 pace table，而 `create_pace_table` 自己編號 |
| D-4 | `gpx/` 與 `rows/` 的目標名稱已存在時，位元相同就沿用（不寫），不同就 `StoreInconsistent`，什麼都不寫 | DD-ING-7 對 `gpx/` 的原文；`rows/` 比照，使「中途失敗後以同一批重試」能恢復（AC(5)）。見 C-1 |
| D-5 | `os.replace` 的來源是 `tempfile.mkstemp(dir=<保存區>)` 建立的同資料夾暫存檔（排他建立、`fsync` 後取代）；取代失敗時暫存檔留在原處，不刪除 | DD-ING-7「同一資料夾的暫存檔加 `os.replace`」與「不刪除」 |
| D-6 | 檔案系統錯誤（`OSError`）在 `history` 內一律改為固定訊息的 `OSError`（`the history store could not be written` 等），不帶 chained exception；`seed` 的命令列在寫入失敗時印固定一行並 exit 1（DD-ING-11 只定義 0 與 2，1 是「不是拒絕的失敗」） | DD-ING-9：錯誤不含路徑、不帶 chained exception；作業系統的訊息含路徑 |
| D-7 | `seed_store` 在函式內才匯入 `moto_copilot.ingest.__main__` 的 `load_manifest`、`select_pace_trips`、`check_pace_entries`、`ManifestError` | DD-ING-1 允許這個匯入；§6.2 把 `seed_store` 放在 `store.py`。放在函式內使只用 `ProfileStore` 的程式（ING-3 的 app）不載入命令列模組（AC(12) 的 `python -I` 測試核對） |
| D-8 | 已有計時路段時，加入一個沒有計時路段的檔照常建立新版本（它的列都是 `suspect`）；只有全部 `pace` 行程都沒有計時路段時才 `no_timed_segment` | DD-ING-6 的條件是「配速表無法建立」 |
| D-9 | 列的 `route_id` 一律是 `None`（`seed` 不沿用對照表的 `route_id`） | `store.json` 不保存 `route_id`，之後每次更新都以保存的 GPX 重算全部列；沿用會使 `seed` 與之後的版本不一致。DD-ING-6 只寫「預設 `IngestParams`」 |
| D-10 | `current()` 在 DD-ING-7 的三項之外，另以 `validate_derived_segments(rows, "public")` 與 `validate_pace_table(header, categories, rows)` 核對；`rows` 的 JSON 嚴格解析（沒有重複的鍵、沒有 `NaN`） | fail closed（H-4）；較嚴格，沒有反效果 |
| D-11 | `status()` 與 `tracks()` 也在 `store.lock` 存在時 `StoreBusy` | DD-ING-7 只寫 `current()`；`tracks()` 需要 `current()` 的核對，`status()` 比照 |
| D-12 | `--reserved-hashes` 中兩個代號的雜湊相同（不分大小寫）在讀入時就拒絕（`reserved_hashes`）；`seed` 的 `pace` 項目為零時以 `UpdateRefused("no_timed_segment")` 拒絕 | 前者否則要在開檔之後才由 `seed_state` 拒絕；後者是 DD-ING-11「建立第一個 `user-` 配速表」不能成立的情形 |
| D-13 | `create`、`seed` 的「資料夾不存在」也用 `store_folder` 代碼 | 兩者都是保存區資料夾不合格 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`（含 `data/private/`、`data/bmw/`）、`.env`、任何真實 GPX、行程對照表或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有讀 GitHub Issue；沒有網路、API 或 LLM 請求；`seed` 只在測試中對 `tmp_path` 執行。每一次搜尋都指定明確的路徑。測試中的座標都在 10°N、20°E 附近，時間都在 2030 年，檔名都以 `synthetic-` 開頭，代號與雜湊都是虛構或由合成位元組算出。

### 8.2 新測試與突變

新測試：第 5 節。兩檔 collect 103 個；`84044d1` 時全部通過（`103 passed`），與 ING-1 的兩檔一起執行 `254 passed`（實作 commit 之前，ING-1 檔未變）。

突變：把 `src/`、兩個新測試檔、`tests/history_synthetic.py`、`tests/conftest.py`、`tests/fixtures/contract_v02/`、`pyproject.toml` 複製到 scratchpad，逐一套用以下突變（每個突變以精確的字串取代，取代前核對該字串恰好出現一次）、只執行兩個新測試檔，之後還原（主 checkout 沒有任何突變）。基準 `103 passed`。

| # | 突變 | 結果（失敗的測試數與摘錄） |
| --- | --- | --- |
| M1 | **拿掉一致性核對**之一：不核對最新的配速表是不是 `store.json` 的版本（直接讀該版本的檔） | KILLED 3：`test_ac7_an_orphan_newer_pace_table_is_inconsistent`、`test_ac5_…[replace]`、`test_ac12_errors_…` |
| M2 | **拿掉整個一致性核對**（讀該版本的表與列就回傳） | KILLED 15：`test_ac7_*` 的孤立表、表頭、類別、`rows` 各案例，`test_ac5_…[replace]` 等 |
| M3 | 不核對表頭的 `trip_ids` | KILLED 1：`test_ac7_a_pace_table_or_rows_file_that_disagrees_is_inconsistent[header trip_ids]` |
| M4 | 不核對 `rows` 的版本 | KILLED 1：`…[rows version]` |
| M5 | **`os.replace` 改為直接寫入** `store.json`（不經暫存檔，也不呼叫 `os.replace`） | KILLED 6：`test_ac5_…[replace]`、`test_ac11_no_file_is_deleted_…`、`test_ac11_the_seed_deletes_…`、`test_ac12_store_has_no_…_by_ast`、`test_ac6_the_lock_exists_…`、`test_ac12_errors_…` |
| M6 | **拿掉鎖**（不建立也不刪除 `store.lock`） | KILLED 5：`test_ac6_a_lock_makes_every_read_and_update_busy_…`、`test_ac6_the_lock_exists_…`、`test_ac11_*`（2）、`test_ac12_store_has_no_…_by_ast` |
| M7 | `current()` 不看鎖 | KILLED 2：`test_ac6_a_lock_makes_…`、`test_ac12_errors_…` |
| M8 | 只在成功時移除鎖 | KILLED 14：`test_ac5_*`、`test_ac6_the_lock_exists_…`、`test_ac7_changed_…` 等 |
| M9 | **`seed` 開啟並雜湊非 `pace` 項目**（沒有 `--reserved-hashes` 時自己算） | KILLED 3：`test_ac10_non_pace_entries_are_never_opened_stat_or_hashed[lower]`、`[None]`、`test_ac10_without_reserved_hashes_…` |
| M10 | `seed` 只 stat 非 `pace` 項目（`exists()`） | KILLED 2：`test_ac10_non_pace_entries_are_never_opened_stat_or_hashed[lower]`、`[None]` |
| M11 | **重新計算時漏掉既有行程**（只用這次的新檔建立列與配速表） | KILLED 12：`test_ac3_a_new_file_and_a_renamed_old_one_…`、`test_ac5_*`、`test_ac7_changed_…` 等 |
| M12 | **把配速表寫成 `research-`**（`create_pace_table(kind="research")`，`user-` 與 `research-` 不分） | KILLED 51：每次有新增的更新都 `StoreInconsistent("version")`，`store.json` 不更新 |
| M13 | **保留大寫的雜湊**（`--reserved-hashes` 不轉小寫） | KILLED 2：`test_cl_ing_3_upper_case_reserved_hashes_…`、`test_ac10_reserved_hash_problems_…[same hash twice]` |
| M14 | 寫入前不在記憶體中試算配速表（D-2） | KILLED 1：`test_ac8_without_a_timed_segment_the_update_is_refused_and_nothing_written` |
| M15 | `tracks` 接受清單中的任何代號（含保留項目） | KILLED 3：`test_ac4_*`（2）、`test_ac10_seed_maps_…` |
| M16 | 不以雜湊核對保存的 GPX | KILLED 2：`test_ac7_changed_stored_gpx_bytes_…[changed]`、`test_ac12_errors_…` |
| M17 | `tracks` 回傳未清理、未裁切的點 | KILLED 1：`test_ac9_tracks_are_the_trimmed_tracks_of_the_stored_files` |
| M18 | 先取代 `store.json` 再寫配速表（順序錯） | KILLED 6：`test_ac5_…[pace_table]`、`[replace]`、`test_ac5_after_a_failed_…`、`test_ac11_*`（2）、`test_ac12_errors_…` |
| M19 | `seed` 開檔前不核對 `role_status` | KILLED 2：`test_ac10_a_role_status_other_than_confirmed_refuses[0]`、`[1]` |
| M20 | `--reserved-hashes` 不必列出每一個非 `pace` 項目 | KILLED 2：`…[missing entry]`、`test_ac10_the_command_refuses_…[reserved]` |
| M21 | 先開 `pace` 檔、之後才讀 `--reserved-hashes` | KILLED 19：`test_ac10_reserved_hash_problems_refuse_before_any_gpx_file_is_opened[*]` |
| M22 | 目標名稱已有不同位元組時照樣寫入（覆寫） | KILLED 3：`test_ac11_a_file_already_at_a_target_name_…[gpx]`、`[rows]`、`test_ac5_after_a_failed_…` |
| M23 | 命令列印出行程代號 | KILLED 2：`test_ac10_the_command_prints_counts_only`、`test_ac10_python_dash_m_runs_the_seed` |
| M24 | 拒絕時印出例外的 `repr` 與保存區路徑 | KILLED 4：`test_ac10_the_command_refuses_…[*]`、`test_ac10_python_dash_m_runs_the_seed` |

24 個突變全部被殺死。AC(13) 的五項是 M2（與 M1、M3、M4）、M5、M6、M9（與 M10）、M11；派工另列的四項是 M9（開啟並雜湊保留檔）、M12（`research-` 寫入 `user-` 的位置）、M2（拿掉一致性核對）、M13（保留大寫）。M5、M6 第一次的寫法只改了一半（M5 留下 `os.replace(temporary, …)`、M6 留下鎖的刪除），使大量測試因 `NameError`／刪除失敗而失敗；改為完整的突變後重做，上表是重做的結果。

### 8.3 匯入、檔案、環境變數與網路

- AST：`store.py` 的匯入只有標準函式庫（`datetime`、`hashlib`、`json`、`os`、`re`、`tempfile`、`collections.abc`、`dataclasses`、`pathlib`、`__future__`）、`moto_copilot.contracts`、`moto_copilot.ingest`（含函式內的 `ingest.__main__`）、`moto_copilot.pace` 與 `history.ledger`、`history.reading`；`__main__.py` 只有 `argparse`、`datetime`、`pathlib` 與 `history`。St `test_ac12_*`。
- `python -I`：見第 5 節 AC(12)。`contracts` 會載入 `jsonschema` 與它的依賴（含 `urllib.parse`），這是 ING-1 AC(7) 已允許的 `contracts` 本身的閉包；測試以「先匯入 `contracts`、`pace`、`ingest` 再比較」排除。
- 執行中：`os.environ` 的讀取與 socket／subprocess 的 audit 事件都是 0。
- 寫入的位置：只有呼叫者給的保存區資料夾（`store.json`、`gpx/`、`rows/`、`pace/`、`store.lock` 與 `store.json` 的同資料夾暫存檔）；程式中沒有預設路徑，沒有 `data/` 字樣。

### 8.4 私有資訊不出現在輸出

`repr`、錯誤訊息與標準輸出見第 5 節 AC(10)(12)。`store.json` 只有 ING-1 的封閉格式；`rows/` 是 `to_public` 的列（沒有 `start_time`）；`gpx/` 以雜湊命名，不保存原始檔名。`history` 沒有 log；`store.py` 沒有 `print`，`__main__.py` 只印計數與固定的拒絕代碼。

### 8.5 凍結檔、範圍與私有資料閘門

派工時 HEAD 是 `b8ced6e`；SPEC-ING 的基線是 `b0e064c`；實作 commit `84044d1` 的 parent 是 `18fd8fe`。

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| 本 Ticket 的 diff 只有派工列出的檔 | `git diff-tree --no-commit-id --name-status -r 84044d1`；`git show --stat 84044d1` | `A src/moto_copilot/history/__main__.py`（54 行）、`A src/moto_copilot/history/store.py`（673）、`M tests/history_synthetic.py`（+47，0 刪除）、`A tests/test_history_seed.py`（443）、`A tests/test_history_store.py`（894）；`5 files changed, 2111 insertions(+)` |
| FM-6 與凍結的目錄沒有變更、沒有新增檔（SING-AC3、§6.0） | `git diff --stat b0e064c..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments`；同範圍與 `experiments/e1_lite` 的 `--name-status` | 皆空（0 行） |
| E1／E2 凍結檔 | `git diff --stat 18fd8fe..84044d1 -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py src/moto_copilot/planner/llm/privacy.py experiments/freeze experiments/e2` | 空；`tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 未修改、在完整 pytest 中執行（C-4） |
| ING-1 的檔沒有修改 | 同上 `diff-tree` | `__init__.py`、`reading.py`、`ledger.py`、`test_history_reading.py`、`test_history_ledger.py` 都不在 diff 中 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | `0` |
| 換行 | `git ls-files --eol -- <五個檔>` | 都是 `i/lf` |
| 測試的資料位置 | 程式閱讀與 `grep -n "data/" <四個新檔與 history_synthetic.py>` | 每個保存區、GPX 資料夾、行程對照表與雜湊檔都在 `tmp_path` 下（`python -I` 的子程序以 `src/` 為 cwd，但不寫任何檔）；沒有 `data/` 字樣；沒有使用者名稱的絕對路徑 |

E2 的 EF-6 鍵集合在 HEAD 上因新套件 `history/` 不同（SPEC-ING §4 第 3 項、TI-ING-E2-VERIFY，由 SPEC-DOC v3 寫明），不屬本 Ticket。

### 8.6 結案前的高風險類別重新判定

以最終 diff（第 8.5 節，只有 §6.2 的四個新檔與 `history_synthetic.py` 的擴充）重新判定：H-1 不涉及；H-2、H-3、H-4 涉及，範圍與第 0 節相同。沒有第 0 節以外的類別。

### 8.7 完整 pytest 與 `contracts` 指令

- 完整 pytest，subject `84044d1`（`git rev-parse HEAD` 在執行前記錄）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `16454 passed in 901.47s (0:15:01)`，exit 0；沒有 failure，也沒有 error。派工提到的 KB-2 已知失敗（`test_planner_pln5.py`、`test_planner_pln2.py`、`test_integration_pln.py`）在此 HEAD 上都通過（`e78db6b` 之後），本 Ticket 沒有碰這些檔。執行期間 KB-2 加了 `b699672`、`948c370`、`69b5f9d`，`git diff --stat 84044d1..69b5f9d` 只有 `docs/governance/records/` 下三個紀錄檔，不影響此結果。
- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 皆 OK，exit 0。

## 9. 剩餘工作

- R1 已完成（PASS，第 12 節）；本 Ticket 沒有剩餘的 ING-2 程式工作。完整 pytest 的結案確認由派工者在本結案 commit 之後於新 worktree 執行（第 12 節）。
- TI-ING-STORE-DOCSTRING（DA 裁決第 2 節第 4 項）：`store.py` 模組說明第 27～28 行重複了 DD-ING-7 過寬的恢復句；ING-2 若因其他原因進入 correction cycle，在同一 cycle 依 CL-ING-4 改寫，否則由 SPEC-DOC v3 一併處理。本次結案沒有修改 `store.py`。
- ING-3 依賴本 Ticket 結案；它使用 `ProfileStore.update`、`current`、`UpdateResult` 的計數與判定、`StoreBusy`、`StoreInconsistent`、`UpdateRefused.reason`。
- CONF-1（TI-ING-CONF）使用 `current()` 與 `tracks()`；W-ING-SEED 使用 `seed` 子命令（需要 Q-ING-1、Q-ING-2）。
- C-1～C-3 的手動處理（CL-ING-5）由 TI-ING-DOC 寫入 SPEC-DOC v3（README 與 `DESIGN.md`），不屬本 Ticket。

## 10. Concerns

| ID | 內容 | 對象 |
| --- | --- | --- |
| C-1 | **中途失敗後，「下一次成功的更新會建立更大的版本而恢復一致」（DD-ING-7）不是每種情形都成立。** (a) 失敗在 pace table 那一步（`rows/user-N.json` 已寫、`pace/user-N.json` 沒寫）之後，下一次更新的版本仍是 `user-N`（`create_pace_table` 依 `pace/` 編號）；同一批重試時列位元相同而沿用（D-4，AC(5) 已測），**不同的一批**則 `rows/user-N.json` 位元不同，本實作 fail closed（`StoreInconsistent("rows")`，什麼都不寫，St `test_ac5_after_a_failed_pace_table_step_another_batch_fails_closed`），要等騎士手動移除該孤立檔。(b) 寫到一半失敗（例如磁碟滿）留下的不完整 `gpx/<雜湊>.gpx` 或 `rows/` 檔，之後同樣 fail closed 直到手動移除；寫到一半的 `pace/user-N.json` 會使 `pace.latest_user_pace_table` 讀不出而 `current()` 永遠 `StoreInconsistent`。程式不刪除、不覆寫（DD-ING-7），所以只能手動處理。**required authority = Design Authority**：接受為已知限制並由 TI-ING-DOC 寫明手動處理，或另定設計（例如以 `rows/` 與 `pace/` 兩者的最大號決定版本，但 `create_pace_table` 不接受 user- 的指定號碼，需要 FM-6 以外的做法）。**已由 DA 裁決**（`decision-20261203-issue80-qda.md` 第 2 節）：fail closed 的實作在契約內；DD-ING-7 的恢復句寫得過寬，由 CL-ING-4 更正（AC(5) 的恢復解讀為以同一組檔重試）；中途失敗後的情形是已知限制，手動處理見 CL-ING-5，由 TI-ING-DOC 寫入文件；`store.py` 說明文字記為 TI-ING-STORE-DOCSTRING（第 9 節）；不修改程式 | 已處理（DA；程式無變更） |
| C-2 | `store.lock` 在程序被強制結束時會留下，之後 `update`、`current`、`status`、`tracks` 都是 `StoreBusy`，直到手動刪除（DD-ING-7 的設計使然；程式不判斷鎖是否過期）。建議 TI-ING-DOC 寫明。**DA 裁決**（第 3 節）：在契約內，已知限制；手動處理見 CL-ING-5 第 1 步，由 TI-ING-DOC 揭露；D-11 比 DD-ING-7 嚴格，在契約內 | 已處理（DA；程式無變更） |
| C-3 | `pace.latest_user_pace_table` 依 `built_at` 選最新的表。若某次更新的 `now` 早於既有表的 `built_at`（系統時鐘倒退），更新成功但之後 `current()` 是 `StoreInconsistent("version")`（fail closed，不會回傳錯的表）。本實作沒有另外拒絕這種 `now`。**DA 裁決**（第 4 節）：在契約內，已知限制，不擴大 `UpdateRefused` 的封閉集合；手動處理見 CL-ING-5 第 3 步，由 TI-ING-DOC 揭露 | 已處理（DA；程式無變更） |
| C-4 | SPEC-ING §6.0 把 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 寫在 `tests/test_e2_groups.py`，實際在 `tests/test_e2_runner.py`（同 `issue-79.md` 第 8.5 節的註記）；未修改，在完整 pytest 中執行。**DA 裁決**（第 5 節）：Spec 的筆誤，由 CL-ING-6 更正；不修改程式或測試 | 已處理（CL-ING-6） |
| C-5 | 真實檔案的大小、重新匯出的穩定性、真實行程對照表上的 `seed` 行為都沒有以真實資料驗證（NOT VERIFIED，SPEC-ING §9 的已知不涵蓋；W-ING-SEED 需要 RB-7 的授權）。DA 裁決第 6 節與 R1 同樣記為 NOT VERIFIED，不是 finding | 維持 NOT VERIFIED |

## 11. Commits

| Commit | 內容 |
| --- | --- |
| `84044d1` | 實作與測試（四個新檔與 `tests/history_synthetic.py` 的擴充）。**R1 的受審實作，最終 subject** |
| `fbd780a` | record-only：本 worklog 的第一版 |
| `916f795` | DA 對 C-1～C-5 的裁決與 SPEC-ING §17 CL-ING-4～6（DA 自寫，派工者 commit；不是本 Executor 的 commit） |
| `bc51460` | R1 record（agy 自寫，派工者 commit；不是本 Executor 的 commit） |
| 本次結案 commit | record-only：`docs/governance/records/worklog/issue-80.md` 的 P8 結案 |

## 12. R1 與結案（P8）

| 項目 | 內容 |
| --- | --- |
| DA 裁決 | `docs/governance/records/decisions/decision-20261203-issue80-qda.md`，commit `916f795`，SHA-256 `e9702ec037dd92493e255591bdf39c38a27d18e2934c22196e54923540216567`（本 Executor 以 `git show HEAD:<path>` 的位元組核對相同）；SPEC-ING `derivation-spec-ing.md` §17 CL-ING-4～6。結論：C-1～C-5 都在契約內，R1 之前不需要修正（處理方式見第 10 節） |
| R1 | agy（`primary_reviewer`，O-7，`gemini-4-neon-medium`），Ticket independent audit，R1、cycle 1。Record `docs/governance/records/audit/issue-80-c1-r1.md`，commit `bc51460`，SHA-256 `ddc7504dea7578360a88f1ef5509dd48cd8d9b36361aa09b1d5adc27d128a1d4`（本 Executor 以同樣方式核對相同）。**Verdict: PASS**；blocking 0、non-blocking 0。binding 與派工的核對由派工者記在 run record，本 worklog 不轉述 |
| R1 的範圍 | 受審 worktree 是 detached HEAD `916f795`（BASE `18fd8fe`），受審實作 `84044d1` 與 worklog `fbd780a`；契約含 §16 CL-ING-1～3 與 §17 CL-ING-4～6 |
| Reviewer 無法執行的項目，與派工者的核對（**派工者的證據，不是本 Executor 的驗證**） | agy 的 sandbox 內不能執行 `git`，`18fd8fe..916f795` 的範圍與私有資料閘門在 R1 record 記為 NOT VERIFIED（待派工者核對）。依派工者的訊息，派工者核對了：`18fd8fe..916f795` 對 `ingest/`、`pace/`、`contracts/`、`experiments/`、`planner/llm/` 與 ING-1 的 `history/__init__.py`、`reading.py`、`ledger.py` 都是 0 個檔的變更；`tests/history_synthetic.py` 刪除 0 行；`docs/governance/records/` 之外只有本 Ticket 的五個檔有變更；私有資料閘門 = 0 |
| 完整 pytest | 本 Executor 在 `84044d1` 的結果見第 8.7 節（`16454 passed in 901.47s (0:15:01)`）。派工者會在本結案 commit 之後於新 worktree 再執行一次完整 pytest；其結果由派工者記錄，本 worklog 不預先寫入 |
| NOT VERIFIED | C-5（真實 GPX 與真實行程對照表上的行為，W-ING-SEED），required authority = acceptor（RB-7）；不是 finding，不影響 PASS |
| 最終 subject | **`84044d1`**（程式與測試）。之後只有紀錄的 commit，沒有程式變更；`store.py` 依 DA 指示不修改（TI-ING-STORE-DOCSTRING） |
| 結案狀態 | **DONE**，條件是派工者的完整 pytest 通過。ING-2 的 AC(1)～(13)、§6.0 的共通規則與 CL-ING-3 的 AC(10) 文字都有測試證據（第 5 節）；R1 PASS；沒有未解的 finding；C-1～C-4 已由 DA 處理，C-5 維持 NOT VERIFIED。ING-3 依賴本 Ticket 結案 |
| 本次結案的動作 | 只更新本 worklog（狀態列、第 9～11 節、本節），以 `git commit --only` 提交；沒有修改程式、測試或其他紀錄；沒有碰 checkout 中 CONF-2 Executor 的 `src/moto_copilot/product/`、`tests/test_product_resolver.py` 與 `worklog/issue-83.md`；沒有 push |
