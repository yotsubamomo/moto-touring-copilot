# Worklog — Issue #83（CONF-2）：產品的路線解析（`product/resolver.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-2（GitHub Issue #83），SPEC-CONF v1 §6.2，cycle 1（fresh dispatch） |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 336 是本次派工；並行度 2，同一 checkout 中有 ING-2（#80）與 KB-2（#78）的工作。本 Executor 沒有讀、修改或 stage 這份 run record） |
| 高風險類別 | **H-2**、**H-4**（SPEC-CONF §6.2 的標示；第 0 節逐項判定）。FM-6 不觸及 |
| 狀態 | **R1 PASS，等派工者在新的 worktree 執行完整 pytest**（第 13 節）。經過：AC(1)～(9) 實作與 self-verification（第 0～11 節）→ C-1～C-3 由 DA 裁決，CL-CONF-1 以 targeted correction 實作，新增 AC(10)（第 12 節）→ R1（agy，事件 344）PASS，沒有 finding（第 13 節） |
| 起點 | branch `oc1-run7-e2`，派工的基線 `b699672`；工作期間其他 session 加了 `948c370`～`4b15cd7`（8 個 commit，只改 `docs/governance/records/`，`src/`、`tests/` 沒有變更）。實作 commit 的 parent 是 `4b15cd7` |
| 受審 subject | 實作 commit **`29a9659`**（第 3 節的三個檔；commit 中的 blob SHA-256 等於第 3 節所列）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

Formal：DA 已在 SPEC-CONF §6.2 標示 H-2、H-4，依 §4 第 3 項不自行降級。項目編號是該 record 第 3 節的編號。結案前以最終 diff 重新判定，結果相同。

| 類別 | 判定 | 依據與處理 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 的對象都沒有修改：`resolver.py` 不讀環境變數、`.env`、金鑰，沒有 client、端點、付費呼叫或 log（AST：`test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes`；執行中的計數：`test_ac8_no_file_is_written_and_no_environment_variable_is_read`；`python -I`：`test_dd_conf_1_python_isolated_import_loads_no_llm_no_http_and_no_app`） |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示） | 3.2 第 1 項：目標路線 GPX 的路線來源與錨點的使用。處理：(a) resolver **不開任何檔**，目標 GPX 只從記憶體中的 `GpxHolder` 依 SHA-256 取回（`get` 每次重算雜湊；路徑、檔名都不經過 resolver）；(b) 錨點只來自呼叫者給的 mapping，給 `request_key` 的 definitions **只含被引用的代號**（AC(1)，M1）；(c) 沒有錨點時不猜測、不查詢、不以 0 座標代替（AC(2)，M3）；(d) 不寫檔（AC(8)：快照資料夾前後位元相同、寫入模式的開檔一律失敗）；(e) `repr` 只有計數，錯誤訊息是固定句，`RouteFailure` 只有代碼（AC(8)）；(f) 測試資料全部合成，`.gpx` 只在記憶體中產生，沒有進 git（第 8.5 節） |
| H-3 實驗與宣稱的誠信 | **不涉及** | 3.3 的對象都沒有修改：沒有介面文字、文件宣稱、E1／E2 的檔；FM-6 與凍結檔不變（第 8.5 節）。測試說明寫明結果只是合成輸入與腳本化回覆下的程式行為 |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示） | 3.4 第 4 項：Snapshot Mode 的選取與快照的重用。處理：詞彙表路線一律以 `get_route(…, snapshot_mode=True)` 取得（AC(1) 核對呼叫的參數），沒有一般模式、沒有 30 天重用的路徑；`live` 而沒有引擎時一律 `routing_unavailable`，**不回退**到 Snapshot Mode（AC(4)，M2）；`get_route` 的 `RouteFailure`（如 `snapshot_missing`）原樣回傳（AC(3)）；快照存放區的錯誤（`SnapshotIntegrityError` 等）不攔截（與 `routing.source` 相同，由 `planner.run._resolve` 轉為 `routing_unavailable`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1 → Issue #83。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`docs/governance/records/decisions/derivation-spec-conf.md` | `8e14d2c2ab16a9286e26aae285121a433db9e53e6eae816214d0c4de06f84fee`（`b8ced6e`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #83「[SPEC-CONF] CONF-2 產品的路線解析（product/resolver.py）」，OPEN | 以 `gh issue view 83` 讀取；body 的 UTF-8 SHA-256 是 `f39033fd2c7c4c41f91576272bb2847f7a96faaf3d23d79ca43b9342939b6fa3`，**等於派工所記的建立時的值** |

適用於 CONF-2 的契約內容：SPEC-CONF §5 的 DD-CONF-1（套件與匯入；`__init__.py` 的內容）、DD-CONF-7（resolver 本身）、DD-CONF-8 中 `gpx_holder` 的部分（只在記憶體、以 SHA-256 為鍵、最多一份）、DD-CONF-17 的界線（沒有 CONF-7 時不接受引擎）、DD-CONF-19（用語，resolver 沒有介面文字）；§6.0 的共通規則全文；§6.2 的範圍、檔、AC(1)～(9)、H-2／H-4；§10（CONF-2 沒有依賴；CONF-1 尚未開始，所以錨點只依賴 `Mapping[str, Mapping]`）。

**派工的追加限制**（Orchestrator 的派工訊息）：只新增 `product/__init__.py`、`product/resolver.py`、`tests/test_product_resolver.py` 與本 worklog；§6.0 的「不得修改」全部不動；需要其他檔時停止並回報 DA；不讀 `data/`、`.env`，不從 repo 根目錄搜尋，不 `cd` 進子資料夾，不執行 `experiments/`；測試只用 `tmp_path` 與合成資料；不碰 ING-2、KB-2 的檔；不用 `git add -A`、`git stash`、`git checkout -- .`、`git reset`；以 `git commit --only` 只提交自己的路徑；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），由 Run 7 的 Orchestrator 以 subagent 派工（事件 336）。
- Binding：本 session 的系統資訊是 `claude-opus-5-5`；effort 由 definition 的 frontmatter 決定（O-1：`high`）。**本 Executor 沒有讀自己的 transcript 作自我觀測**（派工限制不讀 repo 外的資料夾）；Bindings 第 3.6 節的正式核對由派工者在採用本 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.2 列出的檔，皆新）：

- `src/moto_copilot/product/__init__.py`（SHA-256 `e6700688e83a84716478a11d42d992f688621acd06d3ba8ff2fd1b50bd1ac51a`）：只有模組說明（DD-CONF-1 的模組清單與匯入規則）與空的 `__all__ = []`，不匯入任何子模組。CONF-1 依 DD-CONF-1 會建立同樣內容的檔；本檔已存在時 CONF-1 只需沿用。
- `src/moto_copilot/product/resolver.py`（SHA-256 `a7789cfb1f5f67438c339b454bb81c6b178cd11e86f1995520ff2ef3010cb7fd`）：`GpxHolder`、`ProductResolver`、`DATA_MODES`。
- `tests/test_product_resolver.py`（SHA-256 `aae3a23f607f612e7bee4306ce32410f6ba333be80a62bec34d219b73956eb9e`）：41 個測試函式，collect 128 個測試。

**沒有修改**：任何既有檔。`routing/`、`planner/`（含 `run.py`、`types.py`）、`plan/`、`validator/`、`kb/`、`history/`、`sources/`、`routes/`、`ingest/`、`pace/`、`contracts/`、`experiments/`、兩個 `prompts.py`、`planner/llm/` 的全部檔、`app/`、既有測試與合成產生器、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、`pyproject.toml`、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；ING-2、KB-2 的檔。

**排除**（§6.2 之外）：`Anchors` 型別與錨點檔的讀取（CONF-1 的 `files.py`）；`read_target_gpx` 與 `gpx_holder` 在後端的生命週期（CONF-5，DD-CONF-8）；引擎、節流與新路線的請求（CONF-7，DD-CONF-17）；`route_tools`（CONF-3）。

## 4. Work performed

1. 讀 Bindings m9 第 0～3.7、4～7 節；`PKG/references/implementation-profiles/default-v2.md` §3～§5、§9；治理本文 §3.5、§3.7、§3.8；SPEC-CONF 第 1～6.3 節（含 §6.0 全文、§6.2）；`decision-20261117-high-risk-categories.md` §3.2、§3.4、§4、§5；Issue #83（`gh issue view`，body 雜湊核對）；worklog `issue-79.md`（格式）。原始碼（唯讀）：`routing/__init__.py`、`source.py`、`request_key.py`、`store.py`（`SnapshotStore`）、`target_gpx.py`（錯誤的 case）；`planner/run.py`（`PlanContext`、`_resolve`、`_fits`）、`planner/types.py`（`ResolvedRoute`）、`planner/profile.py`（`PlaceOption`、`PlaceVocabulary`、`check_vocabulary_for_profile`）、`planner/understand.py`（RouteRequest 的組成、UN-1 的 `_places`）、`routes/checkpoints.py`（WP-1）。測試（唯讀）：`tests/routing_synthetic.py`、`tests/test_routing_engine.py`（引擎替身、`gpx`）、`tests/test_integration_pln.py`（PLN-6 的合成世界）、`tests/test_integration_rte.py`（幾何）、`tests/test_planner_kb.py`（`run_plan` 的寫法）、`tests/test_app_backend.py`（環境變數的計數器）、`tests/test_planner_pln3.py`（`profile`）、`tests/test_plan_con1.py`（讀取的文件，為了突變的副本）、`pyproject.toml`、`tests/conftest.py`。
2. 實作兩個程式檔與一個測試檔（第 5～7 節）。第一次執行 128 個全部通過。
3. Self-verification（第 8 節）：新測試、11 個突變（repo 外的副本）、§6.0 的 git 檢查、完整 pytest。
4. 本機 commit（實作與測試）`29a9659`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。所有測試都在 `tests/test_product_resolver.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 單向、來回、含 via、含公路目的地（`entry_ref_id`）各一；`ResolvedRoute.route` 等於 `get_route` 直接以同一個 `EngineRouteRequest` 在 Snapshot Mode 的結果 | `test_ac1_the_route_is_get_route_in_snapshot_mode_of_the_same_request[4]`（另核對：`get_route` 恰好呼叫一次、參數只有 `store` 與 `snapshot_mode=True`、`positions` 是 None、definitions 等於被引用的代號且依序、每項只有 `lat`、`lon`；`snapshot` 等於 `store.load`） | PASS |
| (1) | `request_key` 只含被引用的代號的指紋（多放無關的錨點不改變鍵） | `test_ac1_more_anchors_do_not_change_the_request_key`（多 20 個無關錨點、或只給被引用的錨點，路線相同；快照的 `request_key` 等於只以被引用的代號計算的鍵）、`test_ac1_a_changed_anchor_of_a_referred_code_changes_the_key`（被引用的錨點移動 → `snapshot_missing`；無關錨點移動 → 不影響） | PASS |
| (2) | 被引用的代號沒有錨點、不在詞彙表 → `routing_unavailable`，沒有呼叫 `get_route`（計數） | `test_ac2_a_place_without_anchor_or_outside_the_vocabulary_is_routing_unavailable[40]`（20 種請求 × `snapshot`／`live`：起點、終點、via 沒有錨點；起點、終點、via 不在詞彙表（有錨點）；未知代號；公路的進入端沒有錨點、不屬於該公路、沒有進入端；地標帶進入端；公路當起點或 via；`kind` 與詞彙表不符；出發錨點當起點（C-1）；沒有起點、終點；via 不是 list；沒有或未知的行程類型）；對照：`test_ac2_the_bad_requests_differ_from_a_good_one_only_where_named` | PASS |
| (3) | 沒有快照 → `snapshot_missing` 原樣回傳 | `test_ac3_no_snapshot_is_snapshot_missing_as_get_route_gives_it`（沒有存的組合與空的資料夾；等於 `get_route` 直接的結果）、`test_ac3_a_route_failure_of_get_route_is_returned_as_it_is`（同一個物件）、`test_ac3_errors_of_the_store_are_not_caught`（損壞的快照 → `SnapshotIntegrityError` 向上傳） | PASS |
| (4) | `live` 而 `engine` 是 None → `routing_unavailable`；全程沒有網路物件被建立 | `test_ac4_live_without_engine_is_routing_unavailable_and_never_snapshot_mode[4]`（快照存在仍是 `routing_unavailable`，`get_route` 沒有被呼叫）、`test_ac4_a_resolver_takes_no_engine_before_conf7`、`test_ac4_no_socket_is_made_through_any_path`；autouse fixture 使 `socket.socket`、`create_connection`、`getaddrinfo` 一被呼叫就失敗（`test_the_network_guard_is_in_effect` 證明它生效），所有測試在它之下通過 | PASS |
| (5) | holder 中有同一 SHA-256 → `target_gpx` 路線，`turnaround_km` 原樣傳入 | `test_ac5_the_held_gpx_is_the_route_and_turnaround_km_is_passed_as_it_is[10]`（5 種 GPX／km × 2 種資料模式；等於 `get_route` 直接的結果；`TargetGpxRequest.turnaround_km is` 給的物件、`data is` holder 的位元組）、`test_ac5_turnaround_km_changes_the_turnaround`、`test_ac5_the_target_gpx_does_not_use_the_store_or_the_places` | PASS |
| (5) | ref 不符或沒有 → `target_gpx_invalid` | `test_ac5_a_reference_not_held_is_target_gpx_invalid[4]`（沒有、別的檔、被取代、被清除；`get_route` 沒有被呼叫）、`test_ac5_a_malformed_reference_is_target_gpx_invalid[5]`（空字串、64 個 0、整數、bytes、大寫的雜湊） | PASS |
| (5) | 合成的來回 GPX 在有歧義時沒有 `turnaround_km` → `target_gpx_not_round_trip`（case 依 `routing`） | `test_ac5_an_ambiguous_round_trip_without_km_is_not_round_trip_with_its_case`（`turnaround_unconfirmed`；給 km 之後成為路線；另有 `end_not_at_start` 與太短的 `target_gpx_invalid`，都等於 `routing` 的結果） | PASS |
| (5) | `GpxHolder`（範圍：只在記憶體，最多一份） | `test_ac5_gpx_holder_keeps_one_file_in_memory_by_its_sha256`、`test_ac5_gpx_holder_refuses_bytes_that_no_longer_match_their_sha256` | PASS |
| (6) | `waypoints` 是 WP-1 的形式；來回的 `return` 是反向 | `test_ac6_round_trip_waypoints_are_the_via_in_order_and_the_return_reversed`、`test_ac6_one_way_waypoints_have_only_outbound`、`test_ac6_no_via_gives_empty_lists_for_every_leg[2]`、`test_ac6_the_waypoints_pass_the_catalog_check_of_wp1`（`routes.checkpoints` 的 WP-1 檢查）；WP-2（在路線上）由 AC(7) 的路線目錄涵蓋 | PASS |
| (7) | 以 `start_plan`、腳本化的 Planner、合成的 `PlanContext` 跑一次詞彙表路線與一次目標 GPX，結果通過 `plan.validate_plan_response` | `test_ac7_start_plan_with_the_product_resolver_for_a_vocabulary_route`（`result_kind` 是 `plan`、`route_source` 是 `routing`、快照資料夾前後相同）、`test_ac7_start_plan_with_the_product_resolver_for_a_target_gpx`（`plan`、`target_gpx`）；另 `test_ac7_a_missing_snapshot_through_start_plan_is_the_route_error`。三者都經 `integ.outcome_result`（`validate_plan_response == []` 與沒有座標的掃描） | PASS |
| (8) | `repr`、錯誤不含座標或名稱 | `test_ac8_reprs_show_counts_only`、`test_ac8_bad_anchors_are_refused_with_a_fixed_message[12]`（沒有 chained exception）、`test_ac8_wrong_parts_are_refused_with_a_fixed_message[3]`、`test_ac8_an_unknown_data_mode_is_a_fixed_error[4]`、`test_ac8_a_route_request_that_is_not_a_mapping_is_a_fixed_error`、`test_ac8_route_failures_hold_codes_only` | PASS |
| (8) | 沒有寫檔（快照資料夾的檔案集合前後相同）；不讀環境變數 | `test_ac8_no_file_is_written_and_no_environment_variable_is_read`（所有路徑 × 兩種資料模式；環境變數讀取 0 次；快照資料夾的檔名與位元組前後相同；期間任何寫入模式的開檔與 `Path` 的寫入方法都會失敗）、`test_ac8_the_io_guard_catches_what_it_must` | PASS |
| (9) | 突變至少涵蓋：`definitions` 放入全部錨點、`live` 時改用 Snapshot Mode、沒有錨點時以 0 座標代替 | 第 8.2 節 M1、M2、M3（皆 KILLED），另 8 個 | PASS |
| DD-CONF-1 | 匯入限制；下層套件不匯入 `product` | `test_dd_conf_1_the_import_checker_catches_what_it_must`、`test_dd_conf_1_ast_the_product_modules_import_only_what_is_allowed[2]`、`test_dd_conf_1_lower_packages_never_import_product[7]`、`test_dd_conf_1_the_resolver_uses_no_logging_print_environment_or_file_writes`、`test_dd_conf_1_python_isolated_import_loads_no_llm_no_http_and_no_app`（`python -I`：`import moto_copilot.product` 不載入子模組；`import …resolver` 之後沒有 `anthropic`、`moto_copilot.planner.llm*`、`routing.http_transport`、`logging`、`socket`、`http.client`、`urllib.request`、`experiments*`、`mtc_*`、`main`）、`test_lf_line_endings[3]` | PASS |

**修改的既有斷言**：沒有（沒有修改任何既有測試）。

## 6. 介面

| 名稱 | 內容 |
| --- | --- |
| `GpxHolder()` | `put(data: bytes) -> str`（保存並回傳 SHA-256，取代先前的）；`get(ref) -> bytes \| None`（只在 `ref` 等於目前位元組的 SHA-256 時回傳，每次重算雜湊）；`clear()`；`held`（0 或 1）；`repr` 是 `GpxHolder(held=n)`；`__slots__`，只在記憶體 |
| `ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None)` | `store`：`routing.SnapshotStore`；`anchors`：`Mapping[str, Mapping]`，每項恰好 `lat`、`lon`（有限、在範圍內），值保持原樣；`vocabulary`：`PlaceVocabulary`；`gpx_holder`：`GpxHolder`；`engine` 必須是 None。`repr` 是 `ProductResolver(anchors=n, places=m, held_gpx=k)` |
| `ProductResolver(...)(route_request, data_mode)` | `ResolvedRoute \| RouteFailure`；`data_mode` 不是 `snapshot`／`live` → `ValueError`；`route_request` 不是 mapping → `TypeError`；其餘依 DD-CONF-7 (1)～(5)（模組說明） |
| `DATA_MODES` | `("snapshot", "live")` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **地點的種類依 UN-1**：起點與 via 必須是詞彙表的 `landmark`；終點是沒有進入端的 `landmark`，或帶**自己的**進入端（`entry_name` 不是 None）的 `road`；請求中的 `kind` 必須等於詞彙表的種類。其他組合 → `routing_unavailable` | DD-CONF-7 (2) 的原文只要求「在詞彙表中且在錨點檔中」。這些較嚴格的條件只拒絕 `planner.understand` 不會產生的請求（`_places`、CQ-2），不會拒絕任何合法的請求；它們防止以錯誤的公路進入端或以公路名稱作為 via 的路點而得到不對的路線或路點（H-4 的 fail closed）。沒有進入端的公路也依 DD-CONF-7 (6)（公路的位置是進入端的錨點）拒絕。若 DA 認為應照原文放寬，只需刪除 `_place` 的種類與進入端條件 |
| D-2 | 出發錨點（`kind = start_anchor`）作為起點 → `routing_unavailable` | DD-CONF-7 (2) 的原文：起點的 `ref_id` 必須在詞彙表中，而 `check_vocabulary_for_profile` 保證出發錨點**不在**詞彙表中。照原文實作、不猜測；**C-1** |
| D-3 | 有引擎（`engine` 不是 None）時建構就拒絕（固定訊息的 `ValueError`） | DD-CONF-7 (4)「有 `engine` 時依 DD-CONF-17」屬 CONF-7（可放掉、尚未開始）。在那之前接受引擎卻不使用，會讓 `live` 看起來可用；拒絕是 fail closed。CONF-7 修改本檔時移除這個條件 |
| D-4 | 錨點在建構時核對（mapping；代號是非空字串；每項恰好 `lat`、`lon`；數值、有限、在範圍內），任何不符就拒絕整份（固定訊息）；值**保持原樣**放進 definitions | DD-CONF-3 的格式由 CONF-1 的 `files.py` 核對，但 resolver 在 CONF-1 之前只依賴 `Mapping`，所以自己做同樣的最低核對，不以壞的錨點產生鍵。值不轉型：`request_key` 的指紋是 definitions 的 canonical JSON，轉型（例如 `int` → `float`）會改變鍵 |
| D-5 | `route_request` 的內容不合格（缺鍵、型別不符、行程類型不是兩者之一）→ `RouteFailure("routing_unavailable")`；`route_request` 不是 mapping 或 `data_mode` 不合格 → 固定訊息的例外 | 前者是資料的缺漏，依 DD-CONF-7 不猜測；後者是呼叫者的程式錯誤（`planner.run._resolve` 本來就把例外轉為 `routing_unavailable`，不保留任何內容） |
| D-6 | 目標 GPX 不看資料模式，也不看請求中的地點 | DD-CONF-7 (1) 沒有以資料模式為條件；目標 GPX 不使用路線引擎與快照（`routing.source` 的說明）。UN-4 使有 GPX 時的地點本來就是 None |
| D-7 | 快照存放區的錯誤不攔截 | `routing.source` 的規則（CL-R1-17、CL-R1-21）；`planner.run._resolve` 把例外轉為 `routing_unavailable`（DD-PLN-5） |
| D-8 | `GpxHolder` 的介面（`put`／`get`／`clear`／`held`），只收 `bytes`，`get` 每次重算 SHA-256 | §6.2 只列出名稱與「只在記憶體，最多一份」；DD-CONF-8 由後端以 SHA-256 為鍵保存位元組。這是 CONF-5 的 `read_target_gpx` 要用的最小介面；重算雜湊防止被替換的位元組以舊的 ref 取回 |
| D-9 | AC(7) 沿用 `tests/test_integration_pln.py` 既有的合成世界（座標在 0°N、0°E 的 1 度以內、該檔既有的 2026 年合成時刻），只把詞彙表換成「合成…」名稱，並以本檔的錨點重新儲存同一條合成路線 | 執行 `start_plan` 需要完整而互相一致的配速表、加油站、暮光終與規則 3 的替身；重建一套 2030 年的世界不在 CONF-2 的範圍。§6.0 允許「示範入口 DM-1 的絕對值 ≤ 1」的座標；時刻不是 2030 年這一點是 **C-3** 的揭露。AC(1)～(6)、(8) 自己的資料都是 10°N、20°E 附近與 2030 年 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源與一次偏離

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、`.env`、任何真實 GPX 或 repo 外的資料（E2 的路線快照、地標檔）；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；沒有 `ls` repo 根目錄；沒有執行 `experiments/` 下的腳本；沒有網路、API 或 LLM 請求（`gh issue view 83` 讀 Issue 除外，是派工指定的契約來源）；沒有在 shell 中 `cd`（突變的子行程以 repo 外的暫存副本為工作目錄）。

**偏離（如實記錄）**：工作初期有一次 Grep 以 repo 根目錄為路徑、以 glob `app/**/*.py` 過濾（找 `DemoResolver` 的寫法）。這違反「每一次搜尋都指定明確的路徑」；結果只有 `app/mtc_demo/backend.py`、`app/mtc_demo/fixtures.py` 的 5 行（WP-1 路點的寫法），沒有任何 `data/` 的內容。之後的搜尋都指定明確的路徑。`app/` 也不在派工列出的可讀路徑中；這 5 行只用來確認 WP-1 的形式，實作依據的是 `routes/checkpoints.py` 的 WP-1 說明。

測試中的資料：AC(1)～(6)、(8) 的座標都在 10°N、20°E 附近、時間在 2030 年、地名以「合成」開頭、代號是 `SYN-CONF-*`；AC(7) 見 D-9。GPX 都在測試執行時產生（記憶體中的位元組），沒有寫成檔。

### 8.2 突變（AC(9)）

把 `src/`、`tests/`、`pyproject.toml` 與 `tests/test_plan_con1.py` 在匯入時讀取的追蹤中文件（`git ls-files` 列出的 `docs/spec`、`docs/cr`、`docs/governance/records/decisions`）複製到 repo 外的 scratchpad 副本，逐一套用以下突變（每次都核對被替換的原文恰好出現預期的次數）、只執行 `tests/test_product_resolver.py`、之後還原；最後執行未突變的副本（`128 passed`），並確認測試載入的是副本的 `resolver.py`。副本在結束時刪除，主 checkout 沒有任何突變。

| # | 突變 | 結果（失敗的測試函式） |
| --- | --- | --- |
| M0 | 對照：`__call__` 一開始就丟出例外 | KILLED 92（證明測試載入的是副本） |
| **M1** | **`definitions` 放入全部錨點** | KILLED 4：`test_ac1_the_route_is_get_route_in_snapshot_mode_of_the_same_request[4]`（給 `get_route` 的 definitions 不只被引用的代號）。註：`request_key` 本來就只查被引用的代號，所以這個突變**不改變鍵**、路線仍找得到；它由 `get_route` 呼叫參數的核對殺死 |
| **M2** | **`live` 時改用 Snapshot Mode** | KILLED 5：`test_ac4_live_without_engine_…[4]`、`test_ac8_route_failures_hold_codes_only` |
| **M3** | **沒有錨點時以 0 座標代替**（拿掉錨點的核對，`(0.0, 0.0)` 代替） | KILLED 5：`test_ac2_a_place_without_anchor_…`（起點、終點、via 沒有錨點，與公路進入端沒有錨點的案例）、`test_ac8_route_failures_hold_codes_only` |
| M4 | 來回的 `return` 不反向 | KILLED 1：`test_ac6_round_trip_waypoints_are_the_via_in_order_and_the_return_reversed` |
| M5 | 不傳 `turnaround_km`（改為 None） | KILLED 8：`test_ac5_the_held_gpx_…`、`test_ac5_turnaround_km_changes_the_turnaround`、`test_ac5_an_ambiguous_round_trip_…` |
| M6 | holder 不比對 ref（有位元組就回傳） | KILLED 8：`test_ac5_a_reference_not_held_…`、`test_ac5_a_malformed_reference_…`、`test_ac5_gpx_holder_keeps_one_file_…` |
| M7 | 不比對請求的 `kind` 與詞彙表的種類 | KILLED 2：`test_ac2_…`（`kind` 不符的案例）、`test_ac8_route_failures_hold_codes_only` |
| M8 | 不核對進入端屬於該公路 | KILLED 2：`test_ac2_…`（不屬於該公路的進入端）、`test_ac8_route_failures_hold_codes_only` |
| M9 | 未知的資料模式當作 `snapshot` | KILLED 4：`test_ac8_an_unknown_data_mode_is_a_fixed_error[4]` |
| M10 | holder 取回時不重算雜湊 | KILLED 1：`test_ac5_gpx_holder_refuses_bytes_that_no_longer_match_their_sha256` |
| M11 | 不要求在詞彙表中（只要有錨點就當作地標） | KILLED 5：`test_ac2_…`（不在詞彙表的起點、終點、via）、`test_ac8_route_failures_hold_codes_only` |

### 8.3 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_product_resolver.py`：`128 passed in 6.23s`（第一次執行即全部通過）。

### 8.4 §6.0 的 git 檢查

- `git diff --stat b699672..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空（實作 commit 之前與之後都核對；工作樹對 HEAD 也是空）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- `tests/test_e2_groups.py` 沒有修改（最後的變更仍是 `cb07ce9`）；`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在完整 pytest 中通過（第 8.6 節）。
- `b699672..4b15cd7` 期間其他 session 的 8 個 commit 都只改 `docs/governance/records/`（`src`、`tests` 的 diff 是空的）。

### 8.5 私有資料、憑證與凍結檔

- 沒有新的 `.gpx`、`.fit` 或 `data/` 下的檔；沒有金鑰、端點或環境變數的讀取。
- E1／E2 的凍結檔（兩個 `prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/` 全部、FM-6）位元不變（8.4 的 diff 是空的）。
- 本 worklog 沒有作業系統使用者名稱的絕對路徑。

### 8.6 完整 pytest

`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄；工作樹＝`6d8bea0` 的追蹤檔加上本 Ticket 的三個新檔，內容位元等於 `29a9659` 中的檔；`6d8bea0` 到 `29a9659` 之間的 `4b15cd7` 只改 `docs/governance/records/`）：**`16582 passed in 939.83s (0:15:39)`**，exit code 0，沒有 failed、error、skipped。其中含 `tests/test_e2_groups.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（通過）與本 Ticket 的 128 個測試。與 ING-2 並行的工作沒有造成任何失敗。

## 9. Audit status

- **Required**（Formal：每張 Ticket 都需要 independent audit；H-2、H-4 需在 audit record 逐項寫明核對）。尚未派工；由 Orchestrator 依 Bindings 第 3.7 節派 R1（agy 為 preferred）。
- 本 worklog 的「PASS」只是 self-verification 的結果，不是 audit 結論。

## 10. Concerns（給 Design Authority）

- **C-1（需要 DA 裁決；影響 CONF-5 的整合，不影響 CONF-2 的 AC）**：DD-CONF-7 (2) 要求起點的 `ref_id`「在詞彙表中且在錨點檔中」，但出發錨點（Profile 的 `start_anchor`，`kind = start_anchor`）依 `check_vocabulary_for_profile` **一定不在**詞彙表中，且 `ProductResolver` 的參數沒有 Profile。照原文，正式入口**無法規劃從出發錨點出發的行程**（UN-1 在騎士從出發錨點出發時產生 `kind = start_anchor` 的起點）。DD-CONF-3 寫明錨點檔「可以含出發錨點的座標」，看起來原意是要能使用它。本 Executor 照原文實作（D-2，`routing_unavailable`，有測試固定此行為），不自行放寬。**建議**：DA 裁決 resolver 是否另收出發錨點的代號（例如 `ProductResolver(…, start_anchor_ref=profile.start_anchor.ref_id 或 None)`，或直接收 `RiderProfile`），只在起點的 `kind` 是 `start_anchor`、`ref_id` 等於它、且在錨點檔中時接受，路點仍只來自 via。這是一行條件與一個參數的修改，可以在 CONF-1 之前或與 CONF-5 一起做。
- **C-2（揭露，給 CONF-1／W-LIVE-2）**：(a) 依 DD-CONF-7 (2)，公路目的地的**公路代號本身**也必須在錨點檔中（`request_key` 對 `destination.ref_id` 與 `entry_ref_id` 都取指紋），不只進入端。(b) 錨點的值原樣進入 definitions，`request_key` 的指紋依它們的 canonical JSON；所以只有以**同一份錨點值**（同樣的數值與型別、只有 `lat`、`lon` 兩個鍵）建立的快照，正式入口才找得到。既有的快照（例如 E2 的）若以其他形式的定義建立，Snapshot Mode 會是 `snapshot_missing`。這不改變 CONF-2 的實作，但 W-LIVE-2 準備錨點檔與快照時需要知道。
- **C-3（揭露，給 Reviewer；非 blocking 的判斷交給審查）**：AC(7) 沿用 PLN-6 既有的合成世界，其中的時刻是 2026 年的合成值（D-9），不是 §6.0 所寫的 2030 年；座標在 DM-1 的範圍內。所有資料都是既有的合成 fixture，沒有私有內容。若審查認為 §6.0 的 2030 年對沿用的既有產生器也是硬性要求，AC(7) 需要另建一套 2030 年的合成世界。

## 11. Remaining work

- DA 對 C-1 的裁決（與可能的 targeted correction）；C-2、C-3 的確認。
- R1（Orchestrator 派工）。
- CONF-1 建立 `files.py` 時沿用本 Ticket 的 `product/__init__.py`（內容已依 DD-CONF-1）；CONF-5 以 `GpxHolder.put` 保存 `read_target_gpx` 讀到的位元組，並在規劃結束時 `clear`（DD-CONF-8）；CONF-7（若做）移除 D-3 的條件並依 DD-CONF-17 加入引擎。

## 12. Targeted correction（cycle 1，R1 之前；CL-CONF-1）

本節是追加的紀錄；上文第 0～11 節保留為 correction 之前的狀態，與本節不一致之處（檔首的「狀態」「受審 subject」、第 5 節 AC(2) 中「出發錨點當起點（C-1）」的說明、第 7 節 D-2、第 10 節 C-1、第 11 節的第一項）以本節為準。

### 12.1 依據

- DA 裁決：`docs/governance/records/decisions/decision-20261203-issue83-qda.md`（commit `b579eca`，SHA-256 `be558c2eba6f257313bbd9d5cc760d272bdb43f441f42be29a61e304526ae522`，已核對），第 1 節（CL-CONF-1 與 AC(10) 全文）、第 2～5 節；`derivation-spec-conf.md` 第 16 節 CL-CONF-1～3（同一 commit 追加，全文讀過）。
- 派工：Orchestrator 的 targeted correction 訊息（cycle 1，R1 之前）。可改的檔只有 `src/moto_copilot/product/resolver.py`、`tests/test_product_resolver.py` 與本 worklog（只追加）；裁決沒有要求改 `product/__init__.py`，所以沒有改。
- C-1 → CL-CONF-1（本節實作）；C-2 → CL-CONF-2（在契約內，確認 D-4；不需要 correction）；C-3 → CL-CONF-3（在契約內；D-9 已寫明沿用的 fixture 與理由）；第 8.1 節的搜尋偏離不需要 correction（Orchestrator 記在 run record）。

### 12.2 改了什麼

- **介面**：`ProductResolver(store, anchors, vocabulary, gpx_holder, engine=None, *, start_anchor=None)`。`start_anchor` 只能以 keyword 傳入，預設 None。
- **建構時的檢查**（`_checked_start_anchor`，固定訊息、不含代號或座標）：
  - 不是 `PlaceOption` → `TypeError("ProductResolver start_anchor must be a PlaceOption or None")`；
  - `kind` 不是 `start_anchor` → `ValueError("ProductResolver start_anchor must have kind start_anchor")`；
  - `ref_id` 不是非空字串（只會在 `PlaceOption` 建好之後被 `object.__setattr__` 改過時發生）→ `ValueError("ProductResolver start_anchor needs a non-empty ref_id")`；
  - `ref_id` 是詞彙表的代號（選項或公路進入端，`PlaceVocabulary.all_ref_ids()`，與 CL-PLN-13 (3) 相同的範圍）→ `ValueError("ProductResolver start_anchor ref_id is also a vocabulary ref_id")`。
  - 只保存它的代號（字串）；名稱不保存、不比對。
- **規則**（`_start`、`_places`）：只有**起點**會試出發錨點。起點的 `kind` 是 `start_anchor` 時走 `_start`：建構時有給、`ref_id` 是字串且等於建構時的代號、`entry_ref_id` 是 null、錨點檔有這個代號 → 接受，給 `request_key` 的地點是 `{"ref_id": 代號, "entry_ref_id": None}`，`definitions` 以與其他地點相同的迴圈原值放入它的錨點；否則 `routing_unavailable`，不呼叫 `get_route`。起點的 `kind` 不是 `start_anchor` 時照舊走 `_place`（只接受詞彙表的 `landmark`；以 `landmark` 或 `road` 帶出發錨點的代號會因不在詞彙表而失敗）。終點與 via 不經過 `_start`，所以出發錨點在那裡一律失敗。`waypoints` 照舊只由 via 組成。
- **`repr`**：`ProductResolver(anchors=n, places=m, held_gpx=k, start_anchor=0|1)`。
- **D-2 由 CL-CONF-1 取代**：原來「出發錨點作為起點一律 `routing_unavailable`」的行為，現在只在建構時沒有給 `start_anchor` 時成立。固定 D-2 的測試案例保留並改名為 `start anchor origin, none given`（`resolver_of` 不給 `start_anchor`），仍在 `test_ac2_…` 的 20 種請求中。
- 模組 docstring 依 CL-CONF-1 更新（第 2 項）。
- **測試的合成世界**：`START_ANCHOR`（`SYN-CONF-START`，10°N、20°E 以西 300 m）改由 `POSITIONS_X` 產生，另加 `START_OTHER`（`SYN-CONF-START-OTHER`，有錨點、不在詞彙表）；`world` 另以引擎替身在 2030 年的時刻儲存兩條從出發錨點出發的路線（`start_one_way`：單向到終點；`start_round_trip`：經 `VIA_A` 來回）。都是合成資料，沒有新的檔案進 git。

### 12.3 AC(10) → 測試

| AC(10) 的部分 | 測試 | 結果 |
| --- | --- | --- |
| 起點是出發錨點的單向與來回請求各一，`ResolvedRoute.route` 等於 `get_route` 直接以同一個 `EngineRouteRequest`（`definitions` 含出發錨點的錨點）在 Snapshot Mode 的結果 | `test_ac10_a_start_anchor_origin_is_get_route_in_snapshot_mode_of_the_same_request[start_one_way, start_round_trip]`（也核對：只呼叫一次、`store=`、`snapshot_mode=True`、`positions is None`、起點是 `{"ref_id", "entry_ref_id": None}`、`definitions` 只有被引用的代號且依序、出發錨點的 `lat`／`lon` 與錨點檔是同一個物件）；`test_ac10_the_start_anchor_route_through_the_engine_double_differs_from_the_landmark_one`（兩種起點得到不同的快照） | PASS |
| `waypoints` 照舊只來自 via | `test_ac10_the_waypoints_still_come_only_from_the_via`；`test_ac6_the_waypoints_pass_the_catalog_check_of_wp1`（現在對 6 條路線、以有 `start_anchor` 的 resolver 執行） | PASS |
| 名稱不比對 | `test_ac10_the_start_anchor_name_is_not_compared` | PASS |
| 建構時沒有給、代號不同、錨點檔沒有它、`kind` 不是 `start_anchor`、出現在終點或 via → `routing_unavailable`，`get_route` 呼叫 0 次 | `test_ac10_every_other_use_of_a_start_anchor_is_routing_unavailable[26]`（13 種 × `snapshot`／`live`：沒有給；請求的代號不同（另一個有錨點的代號）；建構時的出發錨點是另一個代號；錨點檔沒有它；`kind` 為 `landmark`、`road`、沒有 `kind`；帶進入端；代號不是字串；當終點；以 `landmark` 當終點；當 via 之一；當唯一的 via）；對照：`test_ac10_the_start_bad_requests_are_rejected_for_their_own_reason`；`test_ac2_…[start anchor origin, none given-*]`；`test_ac10_start_anchor_is_keyword_only_and_none_by_default` | PASS |
| `start_anchor` 不是 `PlaceOption`、種類不是 `start_anchor`、代號在詞彙表中 → 建構時固定訊息的例外，訊息不含代號或座標 | `test_ac10_a_wrong_start_anchor_is_refused_at_construction_with_a_fixed_message[11]`（字串、mapping、請求中的地點 dict；`landmark`、`road`；詞彙表的地標、公路、公路進入端的代號；建好後被改為空代號、非字串代號、`landmark`）：型別與訊息逐字比對，沒有 `__cause__`／`__context__`，訊息不含 `SYN-`、`SECRET`、`合成` 或座標樣式；位置參數傳入 → `TypeError` | PASS |
| 有 `start_anchor` 時詞彙表路線與 AC(2) 的失敗不變 | `test_ac10_a_start_anchor_leaves_the_vocabulary_routes_as_they_were` | PASS |
| `repr` 只多 `start_anchor=0|1` | `test_ac8_reprs_show_counts_only`（改為新的格式；有出發錨點時也不含代號、名稱、路徑或座標） | PASS |
| 不寫檔、不讀環境變數（AC(8) 延伸到新路徑） | `test_ac8_no_file_is_written_and_no_environment_variable_is_read`（加入兩條出發錨點路線的 `snapshot`／`live` 與 13 種失敗請求） | PASS |
| 突變：拿掉代號的比對必須被殺死 | 第 12.4 節 M12 | KILLED |

### 12.4 突變（M0～M20，全部重跑）

與第 8.2 節相同的做法（repo 外的 scratchpad 副本、每個替換核對出現次數、只跑 `tests/test_product_resolver.py`、最後跑未突變的副本並確認載入的是副本的 `resolver.py`、結束時刪除副本：`cleaned: True`）。未突變的副本：`173 passed`。M0～M11 以新的測試檔重跑，全部仍 KILLED（M0 125 個失敗；M1 6；M2 6；M3 6；M4 1；M5 8；M6 8；M7 3；M8 3；M9 4；M10 1；M11 11）。新增：

| # | 突變 | 結果（失敗的測試函式） |
| --- | --- | --- |
| **M12** | **不比對出發錨點的代號**（任何 `kind = start_anchor` 的起點都接受；AC(10) 指定） | KILLED 2：`test_ac10_every_other_use_of_a_start_anchor_is_routing_unavailable`（請求的代號不同、建構時的代號不同） |
| **M13** | **出發錨點可以當 via** | KILLED 2：同上（當 via 之一、當唯一的 via） |
| **M14** | **出發錨點可以當終點** | KILLED 1：同上（當終點） |
| **M15** | **不核對請求的 `kind`**（起點一律先試出發錨點） | KILLED 2：同上（`kind` 為 `landmark`、沒有 `kind`） |
| **M16** | **錨點檔沒有它也接受**（拿掉錨點的核對，以 `(0.0, 0.0)` 代替） | KILLED 1：同上（錨點檔沒有它） |
| M17 | 不核對 `entry_ref_id` 是 null | KILLED 1：同上（帶進入端） |
| M18 | 允許代號在詞彙表中 | KILLED 3：`test_ac10_a_wrong_start_anchor_is_refused_…`（地標、公路、進入端的代號） |
| M19 | 建構時不核對種類 | KILLED 3：`test_ac10_a_wrong_start_anchor_is_refused_…`（`landmark`、`road`、建好後改為 `landmark`） |
| M20 | 出發錨點的錨點不放進 `definitions` | KILLED 7：`test_ac10_a_start_anchor_origin_…`、`test_ac10_the_start_anchor_name_is_not_compared`、`test_ac10_the_start_bad_requests_…`、`test_ac10_the_waypoints_…`、`test_ac6_the_waypoints_pass_the_catalog_check_of_wp1`、`test_ac8_no_file_is_written_…` |

21 個突變全部 KILLED，沒有存活。

### 12.5 測試與檢查

- 新測試檔：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_product_resolver.py` → `173 passed in 10.17s`（50 個測試函式；新增 9 個 `test_ac10_*` 函式，共 45 個 test；128 + 45 = 173）。
- 完整 pytest：`.venv/Scripts/python.exe -m pytest -q`（repo 根目錄）→ **`16627 passed in 849.94s (0:14:09)`**，exit code 0，沒有 failed、error、skipped（＝第 8.6 節的 16582 加上本節新增的 45 個 test）。其中含 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`。**揭露**：執行時工作樹的 HEAD 是 `34aabe2`，加上本節的兩個檔（內容位元等於 `7014834` 中的檔）；同一個 checkout 中 ING-3 的 Executor 同時在修改 `app/mtc_app/`、`app/mtc_demo/backend.py`、`tests/app_support.py`、`tests/test_app_page.py`（未 commit），所以這次執行也包含它們在當時的工作中內容（哪一刻的內容無法確定）。本 Ticket 的檔與它們沒有相依；`tests/test_product_resolver.py` 單獨執行的結果見上一項。
- §6.0 的 git 檢查（在 `7014834` 之後）：
  - `git diff --stat b699672..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：空。
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
  - `tests/test_e2_groups.py` 沒有修改（最後的變更仍是 `cb07ce9`）。
  - `9ec82ce..34aabe2` 之間其他人的 commit（`b579eca`、`1e2a7fa`、`34aabe2`）只改 DA record、`derivation-spec-conf.md` 與 run record；`src`、`tests` 的 diff 是空的。`7014834` 只改 `resolver.py` 與 `tests/test_product_resolver.py`。
- 私有資料、憑證與凍結檔：沒有新的 `.gpx`、`.fit` 或 `data/` 下的檔；沒有讀取 `data/` 或 `.env`；沒有網路、API 或 LLM 的呼叫，沒有花費；沒有執行 `experiments/` 下的任何東西；搜尋都指定明確的路徑（`src/`、`docs/` 下的檔）。本節沒有作業系統使用者名稱的絕對路徑。
- 同一個 checkout 中的 ING-3（`app/`、`tests/test_app_*.py`、`tests/app_support.py`、`worklog/issue-81.md`）與其他人的檔：沒有讀取、修改或 stage。

### 12.6 高風險類別（以 correction 後的 diff 重新判定）

- H-2：涉及，處理不變並延伸到出發錨點：它的座標只來自呼叫者給的錨點 mapping，只在被引用時放進本機的 `definitions`（M20 的反向核對：`definitions` 只有被引用的代號），沒有錨點時不猜測（M16）；resolver 不開檔、不寫檔（AC(8) 的延伸）；建構時的錯誤訊息與 `repr` 不含代號、名稱或座標。DA 第 1 節的 H-2 說明（Snapshot Mode 中只進入本機的 `definitions` 與 `request_key` 的指紋）與實作一致。
- H-4：涉及，處理不變：出發錨點只在四個條件都成立時接受，其他一律 `routing_unavailable` 且不呼叫 `get_route`（M12～M17）；`live` 照舊不回退到 Snapshot Mode（M2；AC(10) 的失敗案例也在 `live` 下執行）。
- H-1、H-3：不涉及（理由與第 0 節相同）。

### 12.7 Commits、狀態與剩餘工作

- Correction 的實作與測試：**`7014834`**（parent `34aabe2`；commit 中的 blob `resolver.py` SHA-256 `bb78448324d0e0b3e391d802a04c6b1b20d23a5bb884642c6131af075596308b`，`tests/test_product_resolver.py` SHA-256 `a8d48a182dd3c7d76d751296f975df399c4b65b6f376e2058af4e6f5ea5f3672`；`product/__init__.py` 不變，仍是 `e6700688…c51a`）；本節在之後的 record-only commit。
- **受審 subject（R1）**：`29a9659` 加上 `7014834`（三個檔在 `7014834` 的內容）。
- 狀態：**DONE**。AC(1)～(10) 都有測試且通過，21 個突變全部 KILLED；C-1～C-3 已由 DA 裁決，沒有未解的 concern。
- 剩餘：R1（由 Orchestrator 依 Bindings 第 3.7 節派工，範圍含 CL-CONF-1～3 與 AC(10)）。CONF-5 以 Rider Profile 檔的 `start_anchor` 建構 resolver（CL-CONF-1、CONF-5 的 AC(14)），不屬於本 Ticket。

## 13. R1 結果與結案（P8）

本節依 Orchestrator 的結案指示追加；檔首的「狀態」列同時更新。第 9 節（尚未派工）與第 12.7 節的「剩餘：R1」以本節為準。

### 13.1 R1

- **Audit**：R1（cycle 1，OC-1 Run 7 的事件 344；Reviewer 是 agy，由 Orchestrator 依 Bindings 第 3.7 節派工）。受審 subject：`29a9659` 加上 `7014834`，基線 `b699672`。
- **結論：PASS**。沒有 blocking，也沒有 non-blocking 的 finding；因此沒有需要 targeted correction 的項目。
- **Record**：`docs/governance/records/audit/issue-83-c1-r1.md`，commit `bf32462`，SHA-256 `f43110aabef96a87b4eae40ee1991a13abc6b90fce056a15d867d3361fb692f2`（本 Executor 以 `Get-FileHash` 核對工作樹中的檔，與 Orchestrator 給的值相同；檔的最後一次變更是 `bf32462`）。本 Executor 沒有修改、篩選或改寫這份 record。

### 13.2 派工者對 agy 的 NOT VERIFIED 項目的核對

agy 的 sandbox 中無法執行 git，所以它把以 git 確認的項目標為 NOT VERIFIED。派工者（Orchestrator）補做了以下核對，全部通過。下列是派工者轉告的結果，本 Executor 沒有重新執行：

- 從 `b699672` 到 `01f6715` 都沒有變更的範圍：
  - `routing/`、`routes/`、`planner/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`experiments/`；
  - 兩個 `prompts.py`、`budget.py` 與 `planner/llm/transport.py`。
- 受審的 commit 只改 CONF-2 的三個檔（`product/__init__.py`、`product/resolver.py`、`tests/test_product_resolver.py`）。
- 私有資料的 gate（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的筆數）是 0。

### 13.3 狀態與剩餘工作

- **R1 PASS**，本 work item 沒有未解的 concern 或 finding。
- **剩下**：派工者在新的 worktree、以含本節的 commit 執行完整 pytest。結果由派工者記錄；本 worklog 不預先寫入它的結果。
- 本節只改 worklog；沒有修改程式、測試或其他人的檔。同一個 checkout 中 ING-3 的檔（`app/`、`tests/test_app_*.py`、`tests/app_support.py`）沒有讀取、修改、stage 或測試。
