# Audit record — Issue #83（CONF-2：產品的路線解析 `product/resolver.py`）R1（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md`：§5 DD-CONF-1、DD-CONF-7、DD-CONF-8、DD-CONF-17、DD-CONF-19；§6.0；§6.2；§10；§16 CL-CONF-1～CL-CONF-3 與 `docs/governance/records/decisions/decision-20261203-issue83-qda.md`（`b579eca`）§1 新增之 AC(10)）→ GitHub Issue #83（body UTF-8 SHA-256 `f39033fd2c7c4c41f91576272bb2847f7a96faaf3d23d79ca43b9342939b6fa3`） |
| 受審 Subject | Detached HEAD `01f6715a9aad0ced6ecf55b6ec95b800b551debe`（BASE `b699672`）；受審實作與修正 commits 為 `29a9659`（新增 `src/moto_copilot/product/__init__.py`、`src/moto_copilot/product/resolver.py`、`tests/test_product_resolver.py`）與 `7014834`（R1 之前依 DA 裁決 CL-CONF-1 進行之 targeted correction，只改 `resolver.py` 與 `test_product_resolver.py`）。`9ec82ce`、`88b57ce` 為 worklog 紀錄，其餘 commits 不屬受審對象 |
| Audit 種類 | **Ticket independent audit，R1，cycle 1**（非 Spec Integration Audit；`7014834` 屬 R1 之前同 cycle 內依 DA 裁決之 targeted correction） |
| 角色 | `primary_reviewer`（agy，依 Bindings m8／m9 第 3.3 節 O-7 為 preferred Primary Independent Reviewer，run record `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30） |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 344 |
| 日期 | 2026-12-03（`+08:00`） |

## Assurance 宣告（Bindings 第 5 節）

### (a) Context independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查以全新 agy 對話（`--new-project`，不沿用先前 conversation 或記憶）啟動；派工 pack 僅提供契約、受審 subject 識別與路徑，不包含 Executor 結論作為證據，所有判斷均由本審查者直接讀取 worktree 原始檔案並執行測試與突變得出。
2. **Verifiable binding**：**NOT VERIFIED（由本審查者）**。本次派工的 session-level binding 證據（stream-json `init`、`--log-file`、LLM Monitor 計數與存取稽核）與 Executor 的 transcript binding 核對，依 Bindings 第 3.3 節 (3) 及第 3.6 節由派工者於本審查回傳後核對並記入 run record 事件 344。
3. **Autonomous access**：本審查者在專屬 detached git worktree 內自行讀取原始碼、測試、契約與 worklog，自行執行目標 pytest 與獨立突變測試；未讀取 worktree 以外之任何專案檔案、未存取 `data/` 或 `.env`、未使用網路或瀏覽器工具、未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本 record（`docs/governance/records/audit/issue-83-c1-r1.md`）由本審查者於 worktree 內直接寫出，且為本審查唯一建立之檔案，未修改或提交任何追蹤中檔案。

### (b) Model diversity

- **Executor**：依 run record 事件 336、341、343，以 `gov-executor`（`claude-opus-5-5`／`high`）派工（實際 transcript binding 證據由派工者核對）。
- **Primary Independent Reviewer（本審查）**：agy（Gemini 4 Neon (Medium)，對應 Bindings O-7）。
- **結論**：雖然兩端派工分屬不同模型家族，但因本審查者未自行核對兩端之 binding 證據（見上 (a)(2)），本 record 依保守原則記為 **no model diversity claim**（待派工者於 run record 確認兩端 binding 證據）。

---

## 1. 審查範圍與執行之檢查

### 1.1 受審檔案與雜湊核對

於本 worktree 執行 PowerShell `Get-FileHash -Algorithm SHA256` 核對受審檔案與 worklog（與 worklog §12.7 及 run record 事件 343 一致）：

- `src/moto_copilot/product/__init__.py`：`e6700688e83a84716478a11d42d992f688621acd06d3ba8ff2fd1b50bd1ac51a`
- `src/moto_copilot/product/resolver.py`：`bb78448324d0e0b3e391d802a04c6b1b20d23a5bb884642c6131af075596308b`
- `tests/test_product_resolver.py`：`a8d48a182dd3c7d76d751296f975df399c4b65b6f376e2058af4e6f5ea5f3672`
- `docs/governance/records/worklog/issue-83.md`：`f223f27de42bcf3d725b439c3d4da6fa109688ea2a3990d23571d9b0e7fccd07`

### 1.2 測試執行與靜態檢查

1. **目標測試（`-q`）**（於本 worktree 使用 PATH 上的 `python`，依派工指示加上 `-p no:cacheprovider --basetemp=<agy scratch>` 以避免 agy sandbox 對 `.venv/tmp` 的 `PermissionError`）：
   - 指令：`python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>/pt1 tests/test_product_resolver.py`
   - 結果：`173 passed in 13.53s`（exit code 0）
2. **目標測試（`-rxX`）**：
   - 指令：`python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy scratch>/pt2 tests/test_product_resolver.py`
   - 結果：`173 passed in 11.00s`（exit code 0，無 failed、skipped、xfailed、xpassed）
3. **`xfail`／`skip` 標記掃描**：
   - 指令：`Select-String -Path tests\test_product_resolver.py -Pattern "xfail|skip|pytest\.mark\.skip"`
   - 結果：0 筆命中。
4. **禁止用語與本機路徑掃描**（DD-CONF-19、§6.0）：
   - 指令：`Select-String -Path src\moto_copilot\product\__init__.py, src\moto_copilot\product\resolver.py, tests\test_product_resolver.py, docs\governance\records\worklog\issue-83.md -Pattern "<OS 使用者路徑樣式>|P90|警特報|Google Maps"`
   - 結果：0 筆命中。
5. **完整 pytest 套件**：**NOT RUN（由本審查者）**。依派工 tool-use 指示（Run 6 事件 35、Run 7 事件 23 已知完整套件在 agy sandbox 中會停滯），本審查未執行完整套件；完整套件與 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 之獨立驗證由派工者於乾淨 checkout 補提供。
6. **Git 差異與私有資料閘門**：**NOT VERIFIED（由本審查者）**。在 agy sandbox 中執行 `git rev-parse`、`git diff`、`git show`、`git ls-files` 均因 detached worktree 的 `.git` 指向 sandbox 外之主 checkout 而失敗（`fatal: not a git repository: .../.git/worktrees/ag83r1`，exit code 1）。詳見第 5 節。

### 1.3 獨立突變測試（於 agy scratch 目錄隔離副本執行）

於 `<agy scratch>/mut_conf2` 複製 `src/`、`tests/`、`pyproject.toml` 與 `tests/test_plan_con1.py` 匯入所需之 `docs/spec`、`docs/cr`、`docs/governance/records/decisions`，以 `PYTHONPATH=<mut>/src;<mut>/tests` 與 `--basetemp=<agy scratch>/mut_basetemp/<id>` 逐一執行 `tests/test_product_resolver.py`（未修改本 worktree 任何檔案，結束後清除副本）：

- **Baseline（未突變副本）**：`173 passed in 12.79s`（rc=0）

| ID | 突變內容 | 結果 |
| --- | --- | --- |
| M0（對照） | `__call__` 入口立即 `raise RuntimeError("control")`（確認載入副本） | **KILLED**（126 failed, 47 passed） |
| M1 | `definitions` 放入全部 `self._anchors` 而非只放被引用的代號 | **KILLED**（7 failed, 166 passed） |
| M2 | `data_mode == "live"` 改走 Snapshot Mode（不回傳 `routing_unavailable`） | **KILLED**（7 failed, 166 passed） |
| M3 | `_place` 移除錨點存在檢查並以 `(0.0, 0.0)` 代替缺漏錨點 | **KILLED**（7 failed, 166 passed） |
| M4 | `_places` 允許 `start_anchor` 出現在 `via` | **KILLED**（3 failed, 170 passed） |
| M5 | `_places` 允許 `start_anchor` 出現在 `destination` | **KILLED**（2 failed, 171 passed） |
| M6 | 略過起點 `kind == "start_anchor"` 檢查（只比對 `ref_id == self._start_ref`） | **KILLED**（3 failed, 170 passed） |
| M7 | `_start` 略過 `ref_id != self._start_ref` 比對（AC(10) 指定突變） | **KILLED**（3 failed, 170 passed） |
| M8 | `_start` 略過 `ref_id not in self._anchors` 檢查並以 `(0.0, 0.0)` 代替 | **KILLED**（2 failed, 171 passed） |
| M9 | `_checked_anchors` 錯誤訊息改為包含 `f"bad coord {lat},{lon}"` | **KILLED**（7 failed, 166 passed） |
| M10 | `resolver.py` 匯入 `os` 並在 `__call__` 呼叫 `os.getenv("MTC_TEST_ENV")` | **KILLED**（3 failed, 170 passed） |
| M11 | `_checked_start_anchor` 略過 `ref_id in vocabulary.all_ref_ids()` 檢查 | **KILLED**（4 failed, 169 passed） |
| M12 | `_start` 略過 `place.get("entry_ref_id") is not None` 檢查 | **KILLED**（2 failed, 171 passed） |

**突變結果**：**13／13 KILLED**（0 survived）。

---

## 2. AC(1)–(10) 與契約條款逐項核對

| 條款 | 實作證據（`src/moto_copilot/product/`） | 測試與獨立驗證證據（`tests/test_product_resolver.py`） | 結果 |
| --- | --- | --- | --- |
| DD-CONF-1（套件與匯入） | `__init__.py:1-17` 僅含模組說明與 `__all__ = []`，無任何匯入；`resolver.py:44-59` 僅匯入 stdlib 與允許之 `planner.profile`、`planner.types`、`routing`，無 `logging`、`print`、`os`、`socket`、`anthropic`、`experiments`、`app` | `test_dd_conf_1_*`（AST 檢查、下層 7 套件不匯入 `product`、`python -I` 隔離匯入不載入 LLM／HTTP／app／logging／socket）、`test_lf_line_endings[3]` 皆通過 | 符合 |
| AC(1) 詞彙表路線與 `request_key` 定義指紋 | `resolver.py:191-203, 218-237, 252-271`：單向、來回、含 via、含公路目的地（`entry_ref_id`）皆組裝 `EngineRouteRequest` 並以 `get_route(..., store=self._store, snapshot_mode=True)` 呼叫；`definitions` 僅收錄 `(origin, destination, *via)` 被引用之代號且保留錨點原值（CL-CONF-2） | `test_ac1_the_route_is_get_route_in_snapshot_mode_of_the_same_request[4]`、`test_ac1_more_anchors_do_not_change_the_request_key`、`test_ac1_a_changed_anchor_of_a_referred_code_changes_the_key` 皆通過；獨立突變 M1 KILLED | 符合 |
| AC(2) 缺錨點或不在詞彙表 fail closed | `resolver.py:184-193, 218-237, 252-264`：任一被引用代號缺錨點、不在詞彙表、`kind` 不符、公路缺進入端或進入端不屬該公路、地標帶進入端等皆回傳 `RouteFailure("routing_unavailable")`，不呼叫 `get_route` | `test_ac2_a_place_without_anchor_or_outside_the_vocabulary_is_routing_unavailable[40]`（20 種壞請求 × `snapshot`/`live`，`get_route_calls == []`）、`test_ac2_the_bad_requests_differ_from_a_good_one_only_where_named` 皆通過；M3 KILLED | 符合 |
| AC(3) 無快照原樣回傳 `snapshot_missing` | `resolver.py:199-201`：`get_route` 回傳 `RouteFailure` 時原樣回傳；不捕捉 `SnapshotIntegrityError` 等存放區例外 | `test_ac3_no_snapshot_is_snapshot_missing_as_get_route_gives_it`、`test_ac3_a_route_failure_of_get_route_is_returned_as_it_is`、`test_ac3_errors_of_the_store_are_not_caught` 皆通過 | 符合 |
| AC(4) `live` 無引擎時 `routing_unavailable` 且無網路物件 | `resolver.py:164-165`（CONF-7 前拒絕非 None `engine`）、`resolver.py:194-195`（`data_mode != "snapshot"` 回傳 `RouteFailure("routing_unavailable")` 且不呼叫 `get_route`） | `no_network` autouse fixture（`test_product_resolver.py:72-88` 封鎖 `socket.socket`、`create_connection`、`getaddrinfo`）、`test_ac4_live_without_engine_is_routing_unavailable_and_never_snapshot_mode[4]`、`test_ac4_a_resolver_takes_no_engine_before_conf7`、`test_ac4_no_socket_is_made_through_any_path` 皆通過；M2 KILLED | 符合 |
| AC(5) 目標 GPX 與 `GpxHolder` | `resolver.py:68-106`（`GpxHolder` 以 `__slots__` 僅存記憶體最多一份，以 SHA-256 為鍵且 `get` 每次重算雜湊）、`resolver.py:187-189, 207-214`（`ref` 不符或無資料 → `target_gpx_invalid`；符合 → `TargetGpxRequest(trip_type, data=data, turnaround_km=turnaround_km)`，`ResolvedRoute(route, None, None)`，失敗原樣回傳含 `case`） | `test_ac5_*`（10 筆 `data_mode`×GPX/km、`turnaround_km` 原物件傳入、4 種未持有/取代/清除、5 種畸形 ref、`turnaround_unconfirmed` 與 `end_not_at_start`、`GpxHolder` 介面與竄改偵測）皆通過 | 符合 |
| AC(6) WP-1 `waypoints` | `resolver.py:275-283`：`outbound` 依 `via` 順序產出 `{"name", "lat", "lon"}`，來回另產出反向之新 dict 清單 `return`，單向僅有 `outbound` | `test_ac6_round_trip_waypoints_are_the_via_in_order_and_the_return_reversed`、`test_ac6_one_way_waypoints_have_only_outbound`、`test_ac6_no_via_gives_empty_lists_for_every_leg[2]`、`test_ac6_the_waypoints_pass_the_catalog_check_of_wp1` 皆通過 | 符合 |
| AC(7) `start_plan` 整合與 `validate_plan_response` | 透過 `ProductResolver` 作為 `PlanContext.resolve_route` 整合（依 CL-CONF-3 沿用追蹤中 PLN-6 合成世界並已於 worklog D-9 載明） | `test_ac7_start_plan_with_the_product_resolver_for_a_vocabulary_route`、`test_ac7_start_plan_with_the_product_resolver_for_a_target_gpx`、`test_ac7_a_missing_snapshot_through_start_plan_is_the_route_error` 皆通過且 `plan.validate_plan_response(result) == []` | 符合 |
| AC(8) `repr`、錯誤訊息、不寫檔、不讀環境變數 | `resolver.py:105-106, 115-147, 158-165, 172-175, 180-183`：`repr` 僅含計數；所有例外皆固定字串且無座標／名稱／代號／路徑；無寫檔與環境變數讀取 | `test_ac8_*`（`repr`、`bad_anchors[12]`、`wrong_parts[3]`、`unknown_data_mode[4]`、`not_mapping`、`route_failures`、`io_guard` 0 次環境讀取且快照資料夾位元組前後一致、寫入攔截生效）皆通過；M9、M10 KILLED | 符合 |
| AC(9) 突變測試 | 同上 | 本審查於隔離副本獨立執行 13 項突變（含 `definitions` 放全錨點、`live` 改用 Snapshot Mode、缺錨點以 0 座標代替）全部 KILLED | 符合 |
| AC(10) CL-CONF-1 出發錨點作為起點 | `resolver.py:133-147`（`_checked_start_anchor`：拒絕非 `PlaceOption`、非 `start_anchor` 種類、空或非字串 `ref_id`、與 `vocabulary.all_ref_ids()` 重疊之代號，均以固定訊息拋出）、`resolver.py:155-157, 166, 172-175`（keyword-only `start_anchor=None`，`repr` 含 `start_anchor=0\|1`）、`resolver.py:239-271`（僅起點且 `kind == "start_anchor"`、`ref_id == self._start_ref`、`entry_ref_id is None`、錨點表有此代號時接受，名稱不比對，原值進入 `definitions`，`waypoints` 仍只來自 `via`；其餘皆 `routing_unavailable` 且不呼叫 `get_route`） | `test_ac10_*`（`start_one_way` 與 `start_round_trip`、原物件指紋、waypoints 只來自 via、名稱不比對、詞彙表路線不受影響、13 種無效用法 × 2 種 `data_mode` = 26 案例且 `get_route_calls == []`、11 種建構錯誤固定訊息無 chained exception、keyword-only 與預設 None）皆通過；獨立突變 M4、M5、M6、M7、M8、M11、M12 全部 KILLED | 符合 |

---

## 3. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置；判定 3.2 第 1 項）**：
  - 目標路線 GPX 位元組僅存放於記憶體中之 `GpxHolder`（`__slots__`，最多一份，每次 `get` 重算 SHA-256），`resolver.py` 不開啟、不寫入任何檔案，不接觸路徑或檔名。
  - 錨點僅來自呼叫者傳入之 mapping，且進入 `request_key` 之 `definitions` 僅含該請求實際引用之代號（M1 KILLED）；未提供錨點時 fail closed，不猜測、不以 0 座標替代（M3、M8 KILLED）。
  - `repr` 僅顯示計數，例外訊息均為固定字串且不含座標、名稱、代號或路徑（M9 KILLED，`test_ac8_*` 通過）；不讀取任何環境變數（M10 KILLED，`io_guard` 計數 0）。
  - 測試資料均為可追溯之合成資料（10°N、20°E 附近與 2030 年時刻，或依 CL-CONF-3 沿用追蹤中 PLN-6 合成世界），GPX 僅於記憶體產生。
  - `git ls-files` 私有資料閘門因 sandbox 限制記為 NOT VERIFIED（見第 5 節）。
- **H-4（決策關卡的 fail-closed 語義；判定 3.4 第 4 項）**：
  - 詞彙表路線於 `data_mode == "snapshot"` 一律以 `snapshot_mode=True` 呼叫 `get_route`，不進入一般模式或 30 天重用路徑；`data_mode == "live"` 且無引擎時一律回傳 `RouteFailure("routing_unavailable")`、絕不回退到 Snapshot Mode、且不建立任何網路物件（M2 KILLED，`no_network` guard 通過）。
  - 缺錨點、不在詞彙表、種類或公路進入端不符、或 `start_anchor` 不符任一條件（非起點、未設定、代號不符、`kind` 不符、`entry_ref_id` 非 null、缺錨點）一律 fail closed 回傳 `routing_unavailable` 且 `get_route` 呼叫 0 次（M3～M8、M11、M12 KILLED）。
  - `get_route` 回傳之 `RouteFailure`（含 `snapshot_missing`、`target_gpx_not_round_trip` 之 `case`）原樣回傳；存放區損毀例外（`SnapshotIntegrityError`）不吞掉而向上傳遞。

---

## 4. Findings

**無 blocking findings，無 non-blocking findings。**

備註（依 DA 裁決 `decision-20261203-issue83-qda.md`）：
- worklog §10 之 C-2（CL-CONF-2）、C-3（CL-CONF-3）與 §8.1 單次 repo-root Grep 偏離（已於 worklog §8.1 如實揭露，未觸及私有資料）皆已經 DA 判定在契約內或不需 correction，不列為 finding。

---

## 5. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| Git 範圍與未修改目錄核對（`b699672..01f6715` 確認 `routing/`、`routes/`、`planner/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`experiments/`、兩份 `prompts.py`、`budget.py`、`planner/llm/transport.py` 無變更，且 `docs/governance/records/` 之外僅含三支 CONF-2 檔案） | 本 detached worktree 的 `.git` 指向 agy sandbox 外部主 checkout，sandbox 內執行 git 指令失敗（`fatal: not a git repository`） | Orchestrator／派工者 |
| 私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 | 同上，sandbox 內無法執行 git | Orchestrator／派工者 |
| 完整 pytest 套件與 `tests/test_e2_groups.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | 依派工 tool-use 指示（完整套件於 agy sandbox 會停滯，Run 6 事件 35、Run 7 事件 23），本審查僅執行目標測試 `tests/test_product_resolver.py` | Orchestrator／派工者（於乾淨 checkout 執行並記入 run record） |
| 本次 agy 派工與 Executor 之 binding 證據核對 | 依 Bindings §3.3 (3) 與 §3.6 由派工者於審查回傳後核對並記入 run record 事件 344 | Orchestrator／派工者 |
| 真實私有騎乘資料、真實錨點檔與既有 E2／W-LIVE-2 快照鍵逐位比對（TI-CONF-E2KEY） | Worktree 不含 `data/` 與 `.env`（RB-7）；本審查僅使用合成資料 | acceptor（W-LIVE-2） |

Verdict: PASS
