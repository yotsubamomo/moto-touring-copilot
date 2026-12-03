# Worklog — Issue #82（CONF-1）：設定檔、資料檔的格式與元件的讀取（`product/files.py`、`config.py`、`components.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-1（GitHub Issue #82），SPEC-CONF v1 §6.1，cycle 1（fresh dispatch） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 347 是本次派工；並行度 2，同一 checkout 中有 ING-3（#81）的 Executor。本 Executor 沒有修改或 stage 這份 run record，只以 Grep 核對 Issue body 的雜湊出現在其中） |
| 高風險類別 | **H-1**、**H-2**、**H-4**（SPEC-CONF §6.1 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | **R1 PASS，等派工者在新的 worktree 執行完整 pytest**（第 12 節）。經過：AC(1)～(8) 實作與 self-verification（第 0～11 節，當時是 CONCERNS）→ C-1、C-2 由 DA 裁決（CL-CONF-4、CL-CONF-5），不需要 correction → R1（agy，事件 352）PASS，0 個 blocking，2 個 low（第 12 節） |
| 起點 | branch `oc1-run7-e2`，派工的基線 `69ef8de`；工作期間其他 session 加了 `eec7cdd`、`d58c435`（只改 `docs/governance/records/audit/issue-81-c1-r1.md` 與 `worklog/issue-81.md`；`src/`、`tests/` 沒有變更）。實作 commit 的 parent 是 `d58c435` |
| 受審 subject | 實作 commit **`19799be`**（第 3 節的六個檔）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

Formal：DA 已在 SPEC-CONF §6.1 標示 H-1、H-2、H-4，依 §4 第 3 項不自行降級。項目編號是該 record 第 3 節的編號。以最終 diff 重新判定，結果相同。

| 類別 | 判定 | 依據與處理 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及**（DA 標示，3.1 第 1 項） | 檢查 `ANTHROPIC_API_KEY` 是否在環境中。處理：(a) 整個 `product` 只有 `components._key_present()` 一處讀環境變數（AST：`test_ac7_the_environment_is_read_in_one_place_only`），讀的是 `bool(os.environ.get(API_KEY_NAME))`，值不保存、不回傳、不顯示、不寫 log；(b) 執行中的計數：讀到的環境變數名稱恰好是 `{ANTHROPIC_API_KEY}` 一次，`planner` 是 null 時 0 次；值以探針物件代替，只被問過 `__bool__`，參考計數不變（沒有被保存），`Components` 的任何欄位都不是它（`test_ac7_only_the_key_is_read_only_as_a_truth_and_nothing_is_written`、`test_ac7_without_a_planner_setting_no_environment_variable_is_read`）；(c) 沒有 client、端點、付費呼叫；匯入後沒有 `anthropic`、`moto_copilot.planner.llm*`、`socket`、`ssl`、`http.client`、`urllib.request`、`logging`（`python -I` 子行程）；(d) 設定檔的 `planner.cap_usd`、`reference` 只核對樣式，`PlannerSetting`、`AppConfig` 的 `repr` 不含值；(e) 測試只設假的 `sk-test-not-a-key`（monkeypatch，測試後還原），沒有讀 `.env` |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示，3.2 第 1 項） | 開啟保存區與 Profile、錨點檔；錨點可能含出發錨點的座標。處理：(a) `files.py` 不開任何檔，只解析呼叫者給的位元組；`load_config` 只開設定檔本身（開檔紀錄：`test_ac2_load_config_opens_only_the_configuration_file`），其他路徑只解析成絕對路徑，不展開 `~`、環境變數、萬用字元；(b) 錯誤是固定訊息，不含路徑、座標、名稱或設定值，沒有 chained exception；`Anchors`、`AppConfig`、`Components`、`PaceSummary` 的 `repr` 只有計數或布林（AC(1) 與 `test_ac7_the_readiness_and_repr_carry_no_path_name_or_value`）；(c) 讀取期間不寫任何檔（寫入模式的開檔與 `Path` 的寫入方法一律失敗；設定資料夾前後位元相同）；(d) 錨點值原樣保存（CL-CONF-2），唯讀的 mapping；(e) 測試資料全部合成：10°N、20°E 附近、2030 年、「合成」開頭的名稱，所有檔都在 `tmp_path`；沒有 `.gpx` 檔被寫出或進 git |
| H-3 實驗與宣稱的誠信 | **不涉及** | 3.3 的對象都沒有修改：沒有介面文字、文件宣稱、E1／E2 的檔；FM-6 與凍結檔不變（第 8.4 節） |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示，3.4 第 3 項） | 元件缺漏時不就緒，不以預設值規劃。處理：(a) 每一項失敗只使該項不就緒，失敗的項目不保留任何讀到的部分（`test_ac3_nothing_of_a_broken_item_is_kept`，M20）；(b) `pace` 每次 `readiness()` 重新核對（M2）；`pace_inputs()` 在表不就緒、保存區忙碌或不一致、版本與上次核對不同、或在 `current()` 與 `tracks()` 之間改變時，一律拋出固定訊息的 `RuntimeError`（M9～M11）；(c) 不符的 `category_scheme`、非 `user-` 的表、不能建立摘要的表 → `pace` 不就緒（R-39-CONF-1，M6～M8）；(d) `county` 預報 → `rule3` 不就緒（M5）；(e) 金鑰為空字串也算不在（M13） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1（含 §16 CL-CONF-1～3）→ Issue #82。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md` | `bf08b6bbc9259ee4dfb8de7f74e3831b60d4023f07a30a8b63d2f750779d9ba6`（`b579eca`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #82「[SPEC-CONF] CONF-1 設定檔、資料檔的格式與元件的讀取（product/files.py、config.py、components.py）」，OPEN | 以 `gh issue view 82` 讀取；body 的 UTF-8 SHA-256 是 `6c0cf114abbc3bfcb3b27b6adcb386ce3fb4aeaa31a74c51fc8dc67b49fe844e`，**等於派工與 run record 所記的值** |

適用於 CONF-1 的契約內容：SPEC-CONF §5 的 DD-CONF-1～DD-CONF-6；§6.0 的共通規則全文；§6.1 的範圍、檔、AC(1)～(8)、依賴、H-1／H-2／H-4；§10（依賴 ING-2 的 `ProfileStore`、KB-1，均已結案）；§16 的 CL-CONF-2（錨點值不轉型）、CL-CONF-3（新產生的合成資料用 2030 年；沿用的 fixture 要寫明）。

**派工的追加限制**（Orchestrator 的派工訊息）：只新增或修改 `product/__init__.py`（DD-CONF-1 之內）、`product/files.py`、`config.py`、`components.py`、`tests/product_synthetic.py`、`tests/test_product_files.py`、`tests/test_product_components.py` 與本 worklog；不改 `product/resolver.py`、`tests/test_product_resolver.py`；§6.0 的「不得修改」全部不動；ING-3 的檔（`app/mtc_app/*`、`app/mtc_demo/backend.py`、`tests/test_app_*.py`）不 stage、不改、不還原；不讀 `data/`、`.env`，不從 repo 根目錄搜尋，不 `cd` 進子資料夾，不執行 `experiments/`；測試只用 `tmp_path` 與合成資料；不用 `git add -A`、`git stash`、`git checkout -- .`、`git reset`；以 `git commit --only` 只提交自己的路徑；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），由 Run 7 的 Orchestrator（主 session）以 subagent 派工（事件 347），fresh、cycle 1。
- Binding：本 session 的系統資訊是 `claude-opus-5-5`；effort 由 definition 的 frontmatter 決定。**本 Executor 沒有讀自己的 transcript 作自我觀測**；Bindings 第 3.6 節的正式核對由派工者在採用本 return 之前進行。工作中途 context 被壓縮一次，之後依壓縮摘要與檔案的實際內容續作（檔案都重新讀過）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.1 列出的檔，皆新；SHA-256 是 commit 中的 blob）：

| 檔 | SHA-256 | 內容 |
| --- | --- | --- |
| `src/moto_copilot/product/files.py` | `4dd4c8230524059e4f34f12724133248b1e9a2c4925437696eadc6a29e0ea074` | `load_rider_profile(raw) -> RiderProfile`、`load_anchors(raw) -> Anchors`、`ProfileFileError`、`AnchorsError`、`Anchors`；`strict_json`、`finite_number`（與 `config.py` 共用） |
| `src/moto_copilot/product/config.py` | `459045c52283f7a0685c7ac171c00e6988f8b0201fc5b2dcfecda7127890088a` | `load_config(path) -> AppConfig`、`ConfigError`、`AppConfig`、`PlannerSetting` |
| `src/moto_copilot/product/components.py` | `a6e77f07be08dea189aa13d3133998d1eb7f0b54e25a15bad8e07d632b6570a9` | `load_components(config, *, now) -> Components`、`readiness()`、`pace_inputs()`、`vocabulary_names()`、`place_name()`、`margin_basis()`、`profile_summary()`；`pace_summary_from`、`PaceSummary`、`PaceCategory`；`COMPONENT_CODES`、`stations_snapshot_path()` |
| `tests/product_synthetic.py` | `38ab64fbb3d980b6e85c5c11efa48a67df256d45b32a9b7c1d57d0d3438d7b36` | 合成的設定檔、Profile、錨點、詞彙表、知識庫、預報快照、暮光終表、鄉鎮檔、路況情境、保存區的產生器與 `World` |
| `tests/test_product_files.py` | `c99e141943f55d48d5147ae82994059810bcd733265d786939c97541b9e08b24` | AC(1)、AC(2) |
| `tests/test_product_components.py` | `91c4b9b389afc575c3a6c11630783412f91bd52272b5b392bebc86f44e44617a` | AC(2) 的元件部分、AC(3)～(7)、DD-CONF-1、DD-CONF-6 |

**沒有修改**：`product/__init__.py`（CONF-2 建立的檔已符合 DD-CONF-1：只有模組說明與空的 `__all__`，仍是 `e6700688…c51a`）、`product/resolver.py`、`tests/test_product_resolver.py`；`routing/`、`routes/`、`planner/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`sources/`、`experiments/`、兩個 `prompts.py`、`planner/llm/` 的全部檔、FM-6、`app/`、既有測試與合成產生器、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`pyproject.toml`、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；ING-3 的檔。

**排除**（§6.1 之外）：金鑰的讀取與 `.env`（CONF-5 的 `keys.py`，DD-CONF-14）；後端與 `PlanContext` 的組裝（CONF-5）；BE-1 的畫面；resolver（CONF-2）。

## 4. Work performed

1. 讀 Bindings m9、`PKG/references/implementation-profiles/default-v2.md` §3～§5、§9、治理本文 §3.5、§3.7、§3.8；SPEC-CONF 第 1～6.1、10、16 節（含 §6.0 全文、DD-CONF-1～6）；`decision-20261117-high-risk-categories.md` §3～§5；Issue #82（`gh issue view`，body 雜湊核對）；worklog `issue-83.md`（格式）。原始碼與測試（唯讀）：`history/store.py`（`ProfileStore`、`CurrentPace`、`StoreBusy`、`StoreInconsistent`）、`kb/vocabulary.py`、`kb/store.py`、`planner/profile.py`（`RiderProfile`、`PlaceOption`、`check_ref_id`、`check_vocabulary_for_profile`）、`planner/types.py`（`PaceInputs`）、`planner/run.py`（`PlanContext` 的型別檢查）、`pace/`（`timed_rows`、`classify`）、`routing/store.py`（`SnapshotStore`）、`routes/towns.py`、`sources/dusk.py`、`sources/forecast.py`、`sources/stations.py`、`sources/road_events.py`、`product/resolver.py`、`app/mtc_app/backend.py` 的 BE-4（`profile_summary_from`、`summary_from_store`；只讀）、`tests/history_synthetic.py`、`tests/test_product_resolver.py`、`tests/test_history_store.py`、`tests/test_kb_store.py`、`tests/test_planner_weather.py`、`tests/conftest.py`、`pyproject.toml`。
2. 實作三個程式檔與合成產生器（第 6、7 節），以 scratchpad 的 smoke script 確認合成世界全部就緒。
3. 寫兩個測試檔（第 5 節）；第一次執行時 `test_product_files.py` 有 2 個失敗，都是測試本身的錯：一個以「訊息不含數字」判斷固定訊息（`UTF-8` 含數字），改為逐字比對與不含輸入值；一個在開檔紀錄生效之後才寫設定檔，改為先寫檔再清空紀錄。實作沒有因此修改。
4. Self-verification（第 8 節）：新測試、38 個突變（repo 外的副本）、契約 CLI、§6.0 的 git 檢查、完整 pytest。
5. 本機 commit（實作與測試）`19799be`，之後本 worklog 的 record-only commit。**揭露**：第一次 commit（`344a4ab`，同樣的六個檔）的第一行因 shell 的編碼把 en-dash 變成 `??`；在 push 之前以 `git commit --amend --only -F <訊息檔>` 只改訊息（沒有加入任何暫存的變更；檔的內容與樹不變），得到 `19799be`。`344a4ab` 不在任何分支上。

## 5. AC 表

`[n]` 是 parametrize 的案例數。F＝`tests/test_product_files.py`，K＝`tests/test_product_components.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | Rider Profile 檔：每一條規則的拒絕案例 | F `test_ac1_every_profile_rule_rejects_the_whole_file_with_a_fixed_message[44]`（多出、缺少的鍵、缺 `start_anchor`、頂層是 list、重複的鍵（頂層與 `start_anchor` 內）、`format` 的值與型別、非 UTF-8、UTF-16、BOM、非 JSON、`NaN`、`Infinity`、`-Infinity`、`1e400`、`start_anchor` 的形狀與值（保留代號、空、控制字元、空名稱、非字串名稱）、各數值欄的 0、負數、文字、bool、null、小數）：`rule` 與固定訊息逐字相同、訊息與 `repr` 不含標記字串、座標、名稱、假金鑰，沒有 `__cause__`／`__context__`；`test_ac1_load_rider_profile_takes_bytes_only[3]`；接受的案例：`test_ac1_a_good_profile_file_is_a_rider_profile`、`test_ac1_nullable_profile_values_and_no_start_anchor_are_kept_as_null` | PASS |
| (1) | 錨點檔：每一條規則的拒絕案例；值原樣 | F `test_ac1_every_anchor_rule_rejects_the_whole_file_with_a_fixed_message[36]`（鍵、重複的頂層鍵、重複的 `ref_id`、重複的 `lat`、`format`、`anchors_version`（`v0`、沒有 `v`、前導 0、整數）、`anchors` 的型別、`ref_id`（空、控制字元、65 字）、項目的鍵與型別、`lat`／`lon` 的範圍、文字、bool、null、`1e400`、`NaN`、`Infinity`、非 UTF-8、BOM、非 JSON）；`test_ac1_load_anchors_takes_bytes_only[3]`；`test_ac1_a_good_anchor_file_keeps_the_values_as_written`（整數 `10` 仍是 `int`，CL-CONF-2；唯讀）；`test_ac1_anchor_boundaries_and_an_empty_list_are_accepted`；`test_ac1_the_anchors_repr_shows_the_count_only` | PASS |
| (1) | 設定檔：每一條規則的拒絕案例；`repr` | F `test_ac1_every_config_rule_rejects_the_whole_file_with_a_fixed_message[72]`（鍵、`planner` 的鍵與型別、重複的鍵（頂層與 `planner` 內）、`format`、非 UTF-8、UTF-16、BOM、非 JSON、`cap_usd` 的 `NaN`、`Infinity`、`1e400`、0、負數、文字、bool、null；`reference` 在別處、絕對、`..`、`.`、只有資料夾、空段、反斜線、URL、整數；8 個必填路徑的空字串、null、整數、list；2 個可為 null 的路徑的空字串、整數、object；設定檔與資料夾名稱都含標記字串，訊息不含 `tmp_path`）；`test_ac1_an_unreadable_configuration_is_a_fixed_error`；`test_ac1_load_config_takes_a_path[4]`；`test_ac1_the_config_repr_shows_only_whether_each_key_has_a_value`；`test_ac1_null_knowledge_road_events_and_planner_are_none`；`test_ac1_accepted_planner_values`；`test_ac1_every_fixed_message_is_free_of_input_values` | PASS |
| (2) | 相對路徑以設定檔的資料夾解析 | F `test_ac2_relative_paths_are_resolved_against_the_configuration_folder_not_the_working_folder`（工作目錄在別處、以相對路徑給設定檔、`..`、絕對路徑保留）；`test_ac2_a_relative_configuration_path_is_fixed_when_it_is_loaded`；`test_ac2_components_read_relative_paths_from_the_configuration_folder`（工作目錄放一套同名而損壞的誘餌檔，元件仍全部就緒；以誘餌的設定讀則得到對應的代號） | PASS |
| (2) | `~`、`$VAR`、`${VAR}`、`%VAR%`、`*`／`?` 不展開 | F `test_ac2_home_and_environment_variables_are_not_expanded[4]`（`HOME`、`USERPROFILE` 與變數指向一份合格的詞彙表；路徑原樣成為檔名，`vocabulary` 不就緒）；`test_ac2_a_wildcard_is_not_expanded`（`profile`、`resolver` 不就緒） | PASS |
| (2) | `load_config` 只開設定檔 | F `test_ac2_load_config_opens_only_the_configuration_file`（`builtins.open`、`io.open`、`os.open`、`os.stat`、`os.lstat`、`os.listdir`、`os.scandir` 的紀錄恰好是設定檔一筆；合格與被拒絕的設定都核對）；`test_ac2_the_open_log_records_what_it_must` | PASS |
| (3) | 全部合格 → `readiness()` 空 | K `test_ac3_a_good_synthetic_configuration_is_ready`（各元件的型別；`repr` 是 `Components(ready=8, missing=0)`）；`test_dd_conf_4_the_codes_are_be3_then_knowledge` | PASS |
| (3) | 每一項分別損壞 → 只有對應的代號 | K `test_ac3_each_broken_item_gives_only_its_code[29]`（`planner` null；詞彙表不存在、格式錯、`format` 錯、與 Profile 不符（出發錨點的名稱是地名；代號是詞彙表代號）；Profile 不存在、格式錯、值錯；保存區不存在、沒有配速表、`StoreBusy`、`StoreInconsistent`、`store.json` 損壞；快照資料夾不存在、錨點檔不存在或錯；暮光終表不存在或錯、路況情境錯或不存在；預報是 `county`、不存在、錯；鄉鎮檔不存在、錯；知識庫不存在、錯、`format` 錯）；`test_ac3_a_missing_key_or_an_empty_key_is_planner`；`test_ac3_the_stations_snapshot_that_cannot_be_read_is_sources`；`test_ac3_a_broken_profile_leaves_the_vocabulary_unchecked_and_ready` | PASS |
| (3) | 順序依 BE-3，之後 `knowledge` | K `test_ac3_several_broken_items_come_in_be3_order_then_knowledge`、`test_ac3_everything_broken_gives_every_code_in_order` | PASS |
| (3) | `knowledge` 是 null → 不缺少、`None` | K `test_ac3_null_knowledge_is_not_missing_and_is_none`（知識庫檔也刪除）；另 `test_ac3_null_road_events_is_ready_without_a_scenario` | PASS |
| (3) | 其他項在建立後快取 | K `test_ac3_items_other_than_pace_are_fixed_when_loaded`、`test_ac3_nothing_of_a_broken_item_is_kept`、`test_ac3_load_components_checks_its_arguments` | PASS |
| (4) | `readiness()` 之後更新 → 下一次反映新版本 | K `test_ac4_an_update_after_readiness_shows_at_the_next_readiness`（以第四趟合成騎乘更新保存區：中間的 `pace_inputs()` 是 `PACE_CHANGED`；下一次 `readiness()` 之後 `pace_inputs()` 是新版本、4 條軌跡，摘要也是新版本） | PASS |
| (4) | `pace_inputs()` 等於 `current()` 與 `tracks()` | K `test_ac4_pace_inputs_equal_the_store_current_and_tracks` | PASS |
| (4) | 快取以 `pace_version` 為鍵 | K `test_ac4_the_tracks_are_cached_by_pace_version`（`tracks()` 的呼叫次數：同版本兩次只讀一次；新版本再讀一次；只保留最新版本） | PASS |
| (4) | 中途改變 → 固定訊息的 `RuntimeError` | K `test_ac4_a_busy_store_after_readiness_fails_closed`、`test_ac4_an_inconsistent_store_after_readiness_fails_closed`、`test_ac4_a_change_between_current_and_tracks_fails_closed`、`test_ac4_a_lock_between_current_and_tracks_fails_closed`、`test_ac4_a_table_that_disappears_fails_closed`、`test_ac4_a_pace_table_that_is_not_a_user_table_is_not_ready`；訊息逐字等於 `PACE_CHANGED`／`PACE_NOT_READY`，沒有 chained exception | PASS |
| (5) | 摘要的數字等於 `profile_summary_from` | K `test_ac5_the_summary_equals_profile_summary_from`（以 ING-2 合成保存區：有列與沒有列兩種，各欄位逐一相等；`margin_basis`）；`test_ac5_the_rules_are_those_of_profile_summary_from`（27 種表頭、類別、列的變體（第 8.2 節的修正之後；第 12.4 節），接受與拒絕都與 `mtc_app.backend.profile_summary_from` 相同，接受時各欄位相等）。測試匯入 `mtc_app.backend` 作為對照；產品程式不匯入它（C-1） | PASS |
| (5) | `category_scheme` 不合格 → `pace` 不就緒 | K `test_ac5_a_table_with_another_category_scheme_is_not_ready[8]`（`SCHEMES` 的 8 種：`quantile-3`、沒有、表自己的樣式加上多一段、大寫、前置空白、結尾換行、前綴、非字串（list）；`pace_inputs()` 是 `PACE_NOT_READY`。R1-82-02 修正，第 12.4 節）；`test_ac5_profile_summary_passes_busy_and_inconsistent_through`、`test_ac5_a_store_without_a_table_has_no_summary` | PASS |
| (6) | 加油站快照是套件內的追蹤檔，SHA-256 `b9282ad8…65d1` | K `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package`（路徑、`git ls-files --error-unmatch`、全值 `b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1`、`Components.stations_sha256`）；`test_ac6_the_station_snapshot_does_not_depend_on_the_working_folder` | PASS |
| (7) | 匯入限制（AST 與 `python -I`） | K `test_ac7_ast_the_product_modules_import_only_what_is_allowed[4]`、`test_dd_conf_1_the_import_checker_catches_what_it_must`、`test_ac7_python_isolated_import_loads_no_llm_no_http_no_logging_and_no_app`、`test_ac7_no_logging_print_writes_expansion_or_other_environment[3]`、`test_ac7_every_open_reads_bytes[2]`、`test_ac7_the_environment_is_read_in_one_place_only` | PASS |
| (7) | 只讀 `ANTHROPIC_API_KEY`，只看是否非空 | K `test_ac7_only_the_key_is_read_only_as_a_truth_and_nothing_is_written`、`test_ac7_without_a_planner_setting_no_environment_variable_is_read`、`test_ac7_the_guard_catches_what_it_must`、`test_ac7_the_readiness_and_repr_carry_no_path_name_or_value` | PASS |
| (8) | 突變至少涵蓋四項 | 第 8.2 節 M1～M4（皆 KILLED），另 34 個（共 38 個，全部 KILLED） | PASS |
| DD-CONF-6 | `vocabulary` 是 `PlaceVocabulary`；`knowledge` 是 `KnowledgeBase` 或 None | K `test_dd_conf_6_the_plan_context_types`；`test_be1_vocabulary_names_and_place_names`、`test_be1_without_a_vocabulary_there_are_no_names` | PASS |
| 其他 | LF 行尾；網路 | F／K 的 autouse fixture 使 `socket.socket`、`create_connection`、`getaddrinfo` 一被呼叫就失敗（`test_the_network_guard_is_in_effect`）；K `test_lf_line_endings[6]` | PASS |

**修改的既有斷言**：沒有（沒有修改任何既有測試）。

## 6. 介面

| 名稱 | 內容 |
| --- | --- |
| `load_rider_profile(raw: bytes) -> RiderProfile` | DD-CONF-3 (1)；`ProfileFileError(rule)`，rule ∈ `bytes`、`not_utf8`、`not_json`、`duplicate_key`、`file_keys`、`format`、`start_anchor`、`values`（`PROFILE_MESSAGES` 的固定訊息） |
| `load_anchors(raw: bytes) -> Anchors` | DD-CONF-3 (2)；`Anchors` 是唯讀的 `Mapping[str, Mapping]`（每項恰好 `lat`、`lon`，值原樣），另有 `anchors_version` 與 `version`（原始位元組的 SHA-256）；`repr` 是 `Anchors(anchors=n)`；`AnchorsError(rule)`，rule ∈ `bytes`、`not_utf8`、`not_json`、`duplicate_key`、`file_keys`、`format`、`anchors_version`、`anchors`、`ref_id`、`anchor_keys`、`lat`、`lon` |
| `load_config(path) -> AppConfig` | DD-CONF-2；`AppConfig` 的十個路徑都是絕對的 `Path`（`knowledge`、`road_events` 可為 None），`planner` 是 `PlannerSetting(cap_usd, reference)` 或 None；`ConfigError(rule)`，rule ∈ `path_type`、`unreadable`、`not_utf8`、`not_json`、`duplicate_key`、`keys`、`format`、`path`、`nullable_path`、`planner`、`cap_usd`、`reference` |
| `load_components(config: AppConfig, *, now: datetime) -> Components` | DD-CONF-4；`now` 必須有時區，只存為 `loaded_at`，沒有任何規則依它 |
| `Components` | `readiness() -> tuple[str, ...]`（`COMPONENT_CODES` 的順序：`planner`、`vocabulary`、`profile`、`pace`、`resolver`、`sources`、`rule3`、`knowledge`）；`pace_inputs() -> PaceInputs`（失敗是 `RuntimeError(PACE_NOT_READY)` 或 `RuntimeError(PACE_CHANGED)`）；`vocabulary_names()`；`place_name(ref_id)`（選項或公路進入端）；`margin_basis()`；`profile_summary() -> PaceSummary \| None`；欄位 `profile`、`vocabulary`、`loaded_vocabulary`、`knowledge`、`anchors`、`snapshot_store`、`dusk_table`、`stations_snapshot`、`stations_sha256`、`road_events`、`forecast`、`town_areas`、`store`、`config`、`loaded_at`；`repr` 是 `Components(ready=n, missing=m)` |
| `pace_summary_from(header, categories, rows) -> PaceSummary` | BE-4 的規則（C-1）；拒絕一律是 `ValueError("the pace table cannot be summarised (BE-4, R-39-CONF-1)")` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | 產品中另寫一份 `pace_summary_from`（`PaceSummary`／`PaceCategory` 的欄位名稱與 BE-4 的 `ProfileSummary`／`CategoryCoverage` 相同），**不匯入** `mtc_app.backend` | DD-CONF-1 禁止 `product` 匯入 `app/` 的任何模組；DD-CONF-4／5 與 AC(5) 卻指名 ING-3 的 `summary_from_store`／`profile_summary_from`。兩者同時成立的唯一做法是在產品重寫同樣的規則，並以測試逐案比對（AC(5) 的 24 種變體）。這是 **C-1** |
| D-2 | 詞彙表與 Profile 不符時，`vocabulary` 不就緒，`profile` 仍就緒；Profile 讀不到時，詞彙表只以自己的規則核對 | DD-CONF-4 把 `check_vocabulary_for_profile` 寫在 `vocabulary` 一項之下；AC(3)「詞彙表與 Profile 不符」→ 只有對應的代號 |
| D-3 | 加油站快照以 `stations.load_snapshot` 讀同一份位元組（不呼叫 `read_snapshot(path)`） | DD-CONF-4 寫 `read_snapshot`；`read_snapshot` 就是讀檔後呼叫 `load_snapshot`。分開兩步是為了讓 AC(6) 的 SHA-256 正是被解析的那份位元組，而不是另讀一次 |
| D-4 | `pace` 的就緒條件：保存區可以開啟、`current()` 不是 None、不忙碌、一致、版本是 `user-` 開頭、`pace_summary_from` 接受它（有列的完整核對） | DD-CONF-4、DD-CONF-5 的 R-39-CONF-1「以 `user-` 表的表頭呼叫，任何拒絕都使 `pace` 不就緒」。`ProfileStore.current()` 本來只回傳 `user-` 表；非 `user-` 的檢查是防禦，以 monkeypatch 的案例固定 |
| D-5 | `pace_inputs()` 要求目前的版本等於**上一次核對**（`load_components` 或 `readiness()`）看到的版本；軌跡讀完後再讀一次 `current()`，版本不同就失敗；快取只保留最新的一個版本 | DD-CONF-5「表的版本在 `readiness()` 之後改變 → 固定訊息的 `RuntimeError`」與「軌跡以 `pace_version` 為鍵快取」。只保留最新版本是為了不在記憶體留下舊的軌跡 |
| D-6 | `planner` 的就緒在載入時決定並快取（之後金鑰被移除也不改變），與 `pace` 以外的項目相同 | DD-CONF-4「除了 `pace`，其他項在建立後快取」 |
| D-7 | 失敗的項目不保留任何部分：例如預報讀得到而鄉鎮檔讀不到時，`forecast` 與 `town_areas` 都是 None | DD-CONF-4「每一項失敗只使該項不就緒」與 H-4：不以半份資料規劃 |
| D-8 | 設定檔：BOM 視為非 JSON；`1e400` 由數值的有限檢查拒絕（Python 的 `json` 把它解析為 `inf`）；`reference` 的每一段只能是 `[A-Za-z0-9_.-]+`，不可是 `.` 或 `..`，不可有反斜線；路徑以 `os.path.abspath` 只固定設定檔本身的資料夾，其他路徑不正規化（`..` 原樣保留在 `Path` 中） | DD-CONF-2 的「嚴格 JSON、UTF-8」「大於 0 的有限數」「`docs/governance/records/` 之下的相對路徑字串（只核對樣式，不開檔）」「不展開」。不呼叫 `resolve()`（它會查詢檔案系統） |
| D-9 | 錨點檔允許空的 `anchors` | DD-CONF-3 (2) 沒有要求至少一項；空的錨點檔只會使每個路線請求 `routing_unavailable`（CONF-2） |
| D-10 | 合成資料：新產生的都在 10°N、20°E 附近、2030 年、「合成」開頭的名稱（`tests/product_synthetic.py`）。**沿用**追蹤中的 `tests/history_synthetic.py` 的 `curved_gpx`（ING-2 的合成騎乘，也在 10°N、20°E 附近、2030 年）建立保存區，因為 AC(5) 指定「ING-2 合成保存區」；沒有修改該檔 | §6.0 的合成資料規則與 CL-CONF-3 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、`.env`、任何真實 GPX 或 repo 外的資料；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有 `ls` repo 根目錄；沒有執行 `experiments/` 下的任何檔；沒有網路、API 或 LLM 請求（`gh issue view 82` 讀 Issue 除外，是派工指定的契約來源）；搜尋都指定明確的路徑（`src/`、`tests/`、`docs/`、`app/` 之下）；沒有 `cd` 進任何子資料夾（突變的子行程以 repo 外的暫存副本為工作目錄）。

### 8.2 突變（AC(8)）

把 `src/moto_copilot/`、`app/mtc_app/`（AC(5) 的對照）、`pyproject.toml` 與 `tests/` 中的 `conftest.py`、`fixtures/contract_v02/mock_dataset.json`、`history_synthetic.py`、`product_synthetic.py` 與兩個新測試檔複製到 repo 外的 scratchpad 副本，逐一套用以下突變（每次都核對被替換的原文恰好出現一次）、以 `-x` 執行兩個新測試檔（排除需要 git 的 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package`）、之後還原。副本在結束時刪除，主 checkout 沒有任何突變。

| # | 突變 | 結果（`-x` 下第一個失敗的測試） |
| --- | --- | --- |
| M0 | 對照：沒有突變 | PASS：`274 passed, 1 deselected`（M5、M12、M18、M19 等被殺死，也證明測試載入的是副本的程式） |
| **M1** | **拿掉 Profile 與詞彙表的核對**（`check_vocabulary_for_profile` → `pass`；AC(8)） | KILLED：`test_ac3_each_broken_item_gives_only_its_code[vocabulary does not fit the profile (name)]` |
| **M2** | **`pace` 不重新核對**（`readiness()` 不呼叫 `_check_pace`；AC(8)） | KILLED：`test_ac4_an_update_after_readiness_shows_at_the_next_readiness` |
| **M3** | **知識庫失敗時仍就緒**（AC(8)） | KILLED：`test_ac3_each_broken_item_gives_only_its_code[knowledge missing]` |
| **M4** | **相對路徑以目前工作目錄解析**（`os.path.abspath(given)`；AC(8)） | KILLED：`test_ac1_a_good_configuration_gives_absolute_paths_and_the_planner_setting` |
| M5 | `county` 預報也接受 | KILLED：`test_ac2_components_read_relative_paths_from_the_configuration_folder` |
| M6 | 非 `user-` 的表也接受 | KILLED：`test_ac4_a_pace_table_that_is_not_a_user_table_is_not_ready` |
| M7 | `pace` 的核對不建立摘要（R-39-CONF-1） | KILLED：`test_ac5_a_table_with_another_category_scheme_is_not_ready[quantile]` |
| M8 | `category_scheme` 以 `search` 比對小寫 | KILLED：`test_ac5_the_rules_are_those_of_profile_summary_from`（**第一輪存活**，見下） |
| M38 | `category_scheme` 只比對開頭（`match`） | KILLED：`test_ac5_the_rules_are_those_of_profile_summary_from` |
| M9 | 軌跡不快取 | KILLED：`test_ac4_the_tracks_are_cached_by_pace_version` |
| M10 | `pace_inputs()` 不比對版本 | KILLED：`test_ac4_an_update_after_readiness_shows_at_the_next_readiness` |
| M11 | `tracks()` 之後不再核對 `current()` | KILLED：`test_ac4_a_change_between_current_and_tracks_fails_closed` |
| M12 | 金鑰讀自另一個變數名稱 | KILLED：`test_ac2_components_read_relative_paths_from_the_configuration_folder` |
| M13 | 空字串的金鑰也算在 | KILLED：`test_ac3_a_missing_key_or_an_empty_key_is_planner` |
| M14 | 金鑰的值被保存（模組全域） | KILLED：`test_ac3_a_missing_key_or_an_empty_key_is_planner`（保存的舊值使移除金鑰之後仍就緒；參考計數的檢查也會失敗） |
| M15 | `knowledge` 是 null 時列為缺少 | KILLED：`test_ac3_null_knowledge_is_not_missing_and_is_none` |
| M16 | `planner` 是 null 也就緒 | KILLED：`test_ac3_each_broken_item_gives_only_its_code[planner null]` |
| M17 | BE-3 的順序對調 | KILLED：`test_dd_conf_4_the_codes_are_be3_then_knowledge` |
| M18 | resolver 不讀錨點檔 | KILLED：`test_ac2_components_read_relative_paths_from_the_configuration_folder` |
| M19 | 加油站快照以工作目錄的相對路徑找 | KILLED：`test_ac2_components_read_relative_paths_from_the_configuration_folder` |
| M20 | 失敗的項目保留已讀到的部分 | KILLED：`test_ac3_nothing_of_a_broken_item_is_kept` |
| M21 | 軌跡快取保留舊版本 | KILLED：`test_ac4_the_tracks_are_cached_by_pace_version` |
| M22 | 路況情境不解析 | KILLED：`test_ac3_each_broken_item_gives_only_its_code[sources road events bad]` |
| M23 | 展開 `~` 與環境變數 | KILLED：`test_ac2_home_and_environment_variables_are_not_expanded[braces]` |
| M24 | `load_config` 查看設定中的檔是否存在 | KILLED：`test_ac2_load_config_opens_only_the_configuration_file` |
| M25 | `AppConfig` 的 `repr` 顯示值 | KILLED：`test_ac1_null_knowledge_road_events_and_planner_are_none` |
| M26 | `reference` 允許 `.`、`..` | KILLED：`test_ac1_every_config_rule_rejects_…[reference dot]` |
| M27 | `cap_usd` 允許 0 | KILLED：`test_ac1_every_config_rule_rejects_…[cap zero]` |
| M28 | 必填路徑允許 null | KILLED：`test_ac1_every_config_rule_rejects_…[anchors null]` |
| M29 | 不偵測重複的鍵 | KILLED：`test_ac1_every_profile_rule_rejects_…[repeated key]` |
| M30 | 接受 `NaN`、`Infinity` | KILLED：`test_ac1_every_profile_rule_rejects_…[-Infinity]` |
| M31 | 接受無限大的數 | KILLED：`test_ac1_every_config_rule_rejects_…[cap 1e400]` |
| M32 | `lat` 的範圍放寬 | KILLED：`test_ac1_every_anchor_rule_rejects_…[lat -90.5]` |
| M33 | Profile 值的錯誤在 `except` 中拋出（chained） | KILLED：`test_ac1_every_profile_rule_rejects_…[1e400]` |
| M34 | bool 當作數值 | KILLED：`test_ac1_every_anchor_rule_rejects_…[lat bool]` |
| M35 | `anchors_version` 的樣式放寬 | KILLED：`test_ac1_every_anchor_rule_rejects_…[version leading zero]` |
| M36 | 接受 BOM | KILLED：`test_ac1_every_profile_rule_rejects_…[bom]` |
| M37 | 不核對 `lon` | KILLED：`test_ac1_every_anchor_rule_rejects_…[lon -180.1]` |

**第一輪的存活與修正**：第一輪（37 個突變）中 M8 存活：當時 `category_scheme` 的錯誤案例（`curv-tercile-10-20-30`、大寫等）都帶著與表不同的門檻，有列時會因各類別的段數不符而被拒絕，所以沒有真正測到「樣式必須完全相符」。修正是**只改測試**：AC(5) 的案例改為以表自己的 `category_scheme` 加上多一段、大寫、前後空白或換行、前綴、非字串（門檻相同，只有文字不合），比對的變體也加入三個同類案例。第二輪（上表，加入 M38）38 個突變全部 KILLED、對照通過；副本在兩輪結束時都刪除（`copy removed: True`）。實作沒有因突變而修改。

### 8.3 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_product_files.py tests/test_product_components.py`：**`275 passed in 11.04s`**（`test_product_files.py` 185 個、`test_product_components.py` 90 個）。

### 8.4 §6.0 的 git 檢查與契約 CLI

- `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`：`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 都是 OK，exit code 0。
- `git diff --stat 69ef8de -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator src/moto_copilot/plan src/moto_copilot/history src/moto_copilot/kb src/moto_copilot/sources src/moto_copilot/product/resolver.py src/moto_copilot/product/__init__.py tests/test_product_resolver.py`（工作樹對基線；含兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`）：空（實作 commit 之前核對；commit 之後以 `69ef8de..HEAD` 再核對，見下一項）
- commit 之後：同一份清單再加上 `app` 的 `git diff --stat 69ef8de..HEAD`：空。`git diff --name-only 69ef8de..HEAD` 只有本 Ticket 的六個檔與其他 session 的 `audit/issue-81-c1-r1.md`、`worklog/issue-81.md`。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0（commit 前後都核對）。
- FM-6 與 E1／E2 的凍結檔：不在本 Ticket 的 diff 中（上一項為空；`experiments/` 也包含在內）。

### 8.5 私有資料、憑證與凍結檔

- 沒有新的 `.gpx`、`.fit` 或 `data/` 下的檔；測試沒有讀真的金鑰，只以 monkeypatch 設假的 `sk-test-not-a-key`；突變的子行程以移除 `ANTHROPIC_API_KEY` 的環境執行。
- 本 worklog 沒有作業系統使用者名稱的絕對路徑。

### 8.6 完整 pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（repo 根目錄；開始時 HEAD 是 `19799be`，工作樹的追蹤檔沒有未 commit 的變更，只有本 worklog 與與本 Ticket 無關的 `docs/review/ui-delta-review-20261120.zip` 未追蹤）：**`16951 passed in 952.32s (0:15:52)`**，exit code 0，沒有 failed、error、skipped。其中含 `tests/test_e2_groups.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 與本 Ticket 的 275 個測試。執行期間其他 session 加了 `4cf5a58`、`e078a09`（只改 `decisions/decision-20261203-spec-ing-sing-ac2.md`、`decisions/derivation-spec-ing.md` 與 run record；`src/`、`tests/`、`app/` 沒有變更），不影響結果。ING-3 的檔在這次執行時已全部 commit（工作樹沒有它們的變更），所以沒有需要記錄的 `tests/test_app_*` 觀察。

## 9. Audit status

- **Required**（Formal：每張 Ticket 都需要 independent audit；H-1、H-2、H-4 需在 audit record 逐項寫明核對）。尚未派工；由 Orchestrator 依 Bindings 第 3.7 節派 R1。依派工，C-1、C-2 先由 DA 裁決。
- 本 worklog 的「PASS」只是 self-verification 的結果，不是 audit 結論。

## 10. Concerns（給 Design Authority）

- **C-1（需要 DA 裁決；契約內部的衝突）**：DD-CONF-1「`product` …不匯入 `experiments`、**`app/` 的任何模組**」，與以下三處指名 ING-3 在 `app/mtc_app/backend.py` 的函式衝突：DD-CONF-4「`profile_summary()` **依 ING-3 的 `summary_from_store`**」；DD-CONF-5「**`profile_summary_from`** 只接受 `curv-tercile-<c1>-<c2>`（R-39-CONF-1）：以 `user-` 表的表頭呼叫，任何拒絕都使 `pace` 不就緒」；AC(5)「數字等於 `profile_summary_from` 直接計算」。這兩個函式只在 `mtc_app.backend`（不在 `moto_copilot` 中）。本 Executor 的處理（D-1）：在 `components.py` 重寫同樣的規則（`pace_summary_from`），以測試逐案比對兩者（AC(5)），不匯入 `app/`。**風險**：兩份規則日後可能分歧（例如 ING-3 改了 `profile_summary_from`）；目前由 `test_ac5_the_rules_are_those_of_profile_summary_from` 偵測。**請 DA 擇一**：(a) 接受產品中的對照實作與比對測試（現狀）；(b) 把 BE-4 的規則移到 `moto_copilot` 的允許套件（例如 `history` 或 `pace`），`mtc_app.backend` 與 `product` 都從那裡匯入（這會改 ING-3 的檔與本 Ticket 範圍外的套件，需要 DA 決定歸屬）；(c) 其他。
- **C-2（揭露，給 DA／Reviewer）**：AC(1)「錯誤訊息與 `repr` 不含路徑、座標、名稱或設定值」。本 Ticket 自己的型別（`ProfileFileError`、`AnchorsError`、`ConfigError`、`Anchors`、`AppConfig`、`PlannerSetting`、`Components`、`PaceSummary`）都符合。但 `load_rider_profile` 回傳的是 `planner.profile.RiderProfile`（PD-PRO 的既有型別，DD-CONF-3 指定），它的 dataclass `repr` 會顯示 `version`、油箱等數值與出發錨點的名稱（`PlaceOption` 的 `repr`）；`planner/` 不在本 Ticket 可以修改的範圍。若 DA 認為 AC(1) 的 `repr` 規則也涵蓋 `RiderProfile`，需要另一個 work item 修改 `planner/profile.py`；否則確認範圍是本 Ticket 新增的型別即可。產品程式中沒有任何地方輸出 `RiderProfile` 的 `repr`。

## 11. Remaining work

- DA 對 C-1、C-2 的裁決（與可能的 targeted correction）。
- R1（Orchestrator 派工）。
- CONF-5 以 `Components` 組成 `PlanContext`（`vocabulary`、`knowledge`、`pace_inputs()`）、以 Profile 檔的 `start_anchor` 建構 `ProductResolver`（CL-CONF-1），不屬於本 Ticket。

## 12. DA 裁決、R1 結果與結案（P8）

本節依 Orchestrator 的結案指示追加；檔首的「狀態」列同時更新。第 0～11 節保留為 R1 之前的紀錄；與本節不一致之處（檔首的「狀態」、第 9 節的「尚未派工」、第 10 節的 C-1、C-2 待裁決、第 11 節的前兩項）以本節為準。第 5 節的兩處數字依 R1-82-02 直接修正（第 12.4 節）。

### 12.1 DA 對 C-1、C-2 的裁決

- **Record**：`docs/governance/records/decisions/decision-20261203-issue82-qda.md`，commit `fdf85a0`，SHA-256 `dff984e06a3cc14f87a92441945856fece4613da6e03ea86fec7c185c291d210`；同一 commit 在 `derivation-spec-conf.md` 追加第 17 節 CL-CONF-4、CL-CONF-5（檔的 SHA-256 現在是 `a8dba8c405f320a5ed25c19829d468a5a96440616faf25575be79f558ea275e9`）。兩個值都是本 Executor 以 `git show HEAD:<path>` 計算，且等於工作樹中的檔。
- **C-1 → CL-CONF-4**：這是 derivation 的缺口。DD-CONF-4、DD-CONF-5、AC(5) 中的 `summary_from_store`、`profile_summary_from` 讀作「與 BE-4 相同的規則」。產品以自己的 `product.components.pace_summary_from` 套用，不匯入 `app/`（DD-CONF-1 不變），也不把規則移到 `pace/` 或 `history/`。與 `app/mtc_app/backend.py` 的 `profile_summary_from` 逐案比對的測試（`test_ac5_the_rules_are_those_of_profile_summary_from`）是**常設條件**：必須留在完整 pytest 中；之後修改任一方的 work item 都必須使它照舊通過，不得刪除或放寬。D-1 的實作維持原樣；**CONF-1 不需要 correction**。CL-CONF-4 (3) 的畫面摘要來源屬 CONF-5（AC(15)）。
- **C-2 → CL-CONF-5**：在契約內。AC(1) 的「錯誤訊息與 `repr`」指 CONF-1 **新增**的型別與例外。既有型別（`RiderProfile`、`PlaceOption`、`PlaceVocabulary`、`KnowledgeBase`、`history`、`sources` 的型別）的 `repr` 依各自的 Spec，`planner/` 不修改。`product` 的程式不得把它們的 `repr` 或 `str` 放入錯誤訊息、標準輸出、log、session state 或畫面；CONF-1 的程式沒有這麼做（第 10 節 C-2 的最後一句）。不需要 correction。

### 12.2 R1

- **Audit**：R1（cycle 1，OC-1 Run 7 的事件 352；Reviewer 是 agy，由 Orchestrator 依 Bindings 第 3.7 節派工）。受審 subject `19799be`，基線 `69ef8de`。
- **結論：PASS**，0 個 blocking；2 個 low、non-blocking 的 finding（R1-82-01、R1-82-02）。
- **Record**：`docs/governance/records/audit/issue-82-c1-r1.md`，commit `9d1d894`，SHA-256 `142625a35044055e66f2840da8bee680aea99e43b63ee2300ccdf802298e6f04`。本 Executor 以 `git show HEAD:<path>` 核對，與 Orchestrator 給的值（`142625a3…6f04`）相同，工作樹中的檔也相同。本 Executor 沒有修改、篩選或改寫這份 record。

### 12.3 派工者對 agy 的 NOT VERIFIED 項目的核對

agy 的 sandbox 中無法執行 git，以 git 確認的項目標為 NOT VERIFIED。派工者（Orchestrator）補做了以下核對，全部通過。下列是派工者轉告的結果，本 Executor 沒有重新執行：

- `19799be` 只新增 CONF-1 的六個檔。
- 沒有改動 `product/resolver.py`、`product/__init__.py`、`app/`、`routing/`、`routes/`、`planner/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`experiments/`。
- 私有資料的 gate（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的筆數）是 0。

### 12.4 R1 的 findings

| ID | 內容 | Disposition | 處理 |
| --- | --- | --- | --- |
| **R1-82-01**（low） | `tests/test_product_components.py:439` 的變體 `"scheme five digits"`（`curv-tercile-10000-20`）帶非空的 `rows`，有列時會因各類別的段數不符而被拒絕，所以樣式中數字的上限 `{1,4}` 沒有被直接測到；把它放寬為 `{1,5}` 的突變存活 | 本 cycle **accept-as-is**（Orchestrator 轉告的 R1 disposition） | **不修改測試**（修改會改變受審 subject）。記為 **tracked item TI-CONF1-SCHEME5**：下一次在授權下修改 `tests/test_product_components.py` 時，在 `test_ac5_the_rules_are_those_of_profile_summary_from` 的變體中加入 `rows=None`、五位數門檻的案例（例如 `curv-tercile-10000-20`，沒有列），使 `{1,5}` 的突變被殺死；同時保留現有的案例。這個測試是 CL-CONF-4 的常設條件，加入案例只會使它更嚴格，不放寬。負責：之後修改該測試檔的 work item；在此之前由 run record 追蹤 |
| **R1-82-02**（low） | 第 5 節把 `test_ac5_a_table_with_another_category_scheme_is_not_ready` 寫成 `[4]` 個案例；實際的 `SCHEMES` 有 8 種 | 修正 worklog | 已直接修正第 5 節：改為 `[8]` 並列出 8 種（`quantile-3`、沒有、表自己的樣式加上多一段、大寫、前置空白、結尾換行、前綴、非字串）。`[4]` 是第 8.2 節的測試修正（M8 存活之後）之前的數字，修正測試時沒有更新 AC 表。同一原因，第 5 節 `test_ac5_the_rules_are_those_of_profile_summary_from` 的「24 種」變體也一併改為實際的 27 種（修正時加入三個「表自己的門檻、只改樣式文字」的變體）。第 7 節 D-1 的「24 種」是當時的紀錄，以本節為準。只改 worklog，沒有修改測試或程式 |

### 12.5 狀態與剩餘工作

- **R1 PASS**。C-1、C-2 已由 DA 裁決（CL-CONF-4、CL-CONF-5），沒有需要 correction 的項目；R1-82-02 在本節修正；R1-82-01 記為 tracked item TI-CONF1-SCHEME5。
- **剩下**：派工者在新的 worktree、以含本節的 commit 執行完整 pytest。這次執行也涵蓋 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package` 中的 `git ls-files --error-unmatch` 核對（突變副本中排除了這個測試，第 8.2 節）。結果由派工者記錄；本 worklog 不預先寫入它的結果。
- 本節只改本 worklog；沒有修改程式、測試或其他人的檔。同一個 checkout 中 ING-4 的檔（`tests/test_ing_integration.py`、`worklog/issue-89.md`）沒有讀取、修改、stage 或測試。
