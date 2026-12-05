# Worklog — Issue #24（SPEC-RTE RTE-1）切段與分類（`src/moto_copilot/routes/segmenting.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #24（SPEC-RTE RTE-1），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 6 節 E-2），pytest `3888 passed`。Concerns 都不阻擋（第 7 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `71c4ae9`；實作 commit `5c3510914845092b9788f1277026901a1549f97f`（`5c35109`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #24 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-24-body.md`）以 `sha256sum` 重算為 `48ad70ce40f5769c8629825df0c01e46ace01c52c95aa14d719b430b56bee271`，等於派工內容所述 run record 第 4 節的值；內文的第 6.0、6.1 節與 `derivation-spec-rte.md` 的同名節相同。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`，Issue 引用 commit `457146d`；BASE `71c4ae9` 的內容）：第 4.1 節 DD-RTE-1～DD-RTE-3、第 4.2 節 SG-1～SG-6、第 4.9 節 SP-1～SP-3、第 4.10 節（FM-6、FG-8），第 6.0 節（禁令、E-1～E-7），第 6.1 節（範圍、AC(1)～(8)、排除、依賴、高風險類別 H-2、H-4）。
- **依賴（引用，不修改）**：SPEC-R1 的 `routing.AdoptedRoute`、`AdoptedLeg`、`get_route`（測試中用 Snapshot Mode 與目標 GPX）；SPEC-B1 的 `pace.classify`、`pace.category_scheme`（只在測試中匯入，CL-B1-4）；`ingest.IngestParams`、`curvature_deg_per_km`、`haversine_m`、`ingest.geometry.GeoPoint`；`contracts.schemas` 的 `ROUTE_ID_PATTERN`、`TRIP_TYPES`；Spike `routes/catalog.py` 的 `build_route`（只在測試中交叉核對，SP-1）。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.4（H-4）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a4008569c64de5182.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #24 RTE-1」。
- Executor 自行觀測（實作 commit 之後）：agentId `a4008569c64de5182`，(`claude-opus-5-5`, `high`) 80 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3、impl-default v2 §3–§5、§9，治理 §3.5、§3.7、§3.8；SPEC-RTE 全文；Issue #24 原文（核對雜湊）；高風險類別 record §3.2、§3.4、§5；worklog `issue-23.md`（格式）。程式：`routes/catalog.py`、`routes/__init__.py`、`routing/__init__.py`、`routing/source.py`（`AdoptedRoute`、`AdoptedLeg`、`get_route`、`_from_snapshot`）、`routing/adoption.py` 的 `nearest_on_shape`、`routing/target_gpx.py` 的 `cumulative_m`、`ingest/__init__.py`、`ingest/segments.py` 的 `IngestParams` 與曲率、`ingest/geometry.py` 的 `GeoPoint`、`pace/table.py` 的 `classify`、`category_scheme`、`contracts/schemas.py`、`contracts/validate.py` 的 `validate_route_catalog`；測試 `tests/test_integration_r1.py`、`tests/test_routing_engine.py` 的合成 helper、`tests/conftest.py`。
2. 新增 `src/moto_copilot/routes/segmenting.py`（第 4 節的決定）；在 `routes/__init__.py` 只增加匯出（模組說明與 Spike 的四個名稱不變）。
3. 新增 `tests/test_routes_segmenting.py`（34 個測試函式，參數化後 145 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：50 種突變；第一輪 5 種漏網，補測試後剩 1 種，是等價突變（第 6 節）。每次突變後以 SHA-256 確認 `segmenting.py` 還原。
5. 全套 pytest：`3888 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `5c35109`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 3 個檔案，不含 `.env`、GPX、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何腳本；沒有發出網路請求（測試中所有 socket 呼叫都被替換為失敗）。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-24-1 | **介面**：`parse_category_scheme(scheme) -> (c1, c2)`（範圍 (a)）；`classify_curvature(curvature, c1, c2) -> "C1"/"C2"/"C3"`（範圍 (b)）；`segment_route(route, category_scheme) -> SegmentedRoute`（範圍 (c)、(d)）。沒有可以改變 `IngestParams` 參數的引數（SG-3「沒有參數可以改它們」） | §6.1 範圍 (a)～(d) |
| D-24-2 | **回傳型別**：`SegmentedRoute`（frozen dataclass）：`route_id`、`category_scheme`（原字串）、`thresholds`（c1, c2）、`segments`（契約 2 路線路段紀錄，只有契約的 7 個欄位，`seg_index` 順序）、`curvatures`（每段分類所用的未取位曲率）、`legs`；性質 `n_segments`、`total_length_m`。`SegmentedLeg`：`direction`、`first_seg_index`、`n_segments`、`boundaries_m`（b₀ = 0 … b_k，未取位）、`boundary_point_indices`（各邊界在 `points` 中的索引）、`points`（leg 的點，原順序）。`curvatures` 與 `boundary_point_indices` 是範圍 (d) 以外的附加輸出，不是位置資訊以外的新語義；供測試核對與 RTE-2 使用，不進契約紀錄 | §6.1 範圍 (d)；SG-6 |
| D-24-3 | **錯誤**：一律拋出 `SegmentingError`（`ValueError` 的子類別），`reason` 是固定的原因代碼；訊息只含原因、`route_id`（已核對格式之後才放入）、leg 方向（固定字串 `outbound`／`return`）與 `seg_index`；不含座標、點的索引、點的內容或輸入的不明值。全部的檢查都在回傳之前，沒有部分結果；不以 `from` 串接其他例外 | DD-RTE-3；SG-1、SG-2、SG-4、SG-5；AC(5)、(7) |
| D-24-4 | **切段的實作**：沿 leg 累計 `haversine_m`，第一次 ≥ 1000 m 的點結束一段（每段重新從 0 累計，與 Spike `build_route` 相同）；尾段 ≥ 300 m 自成一段，否則長度與點併入前一段；leg 只有一段時不併。`length_m` 取自每段自己的累計（與 Spike 相同，使 AC(1) 逐段一致）；邊界里程 b_j 是自 leg 起點依點的順序逐步累加的 haversine（與 `nearest_on_shape` 的沿線里程同一個加總方式），所以 b_k 恰等於 leg 長度（AC(2)） | SG-3、SG-6；DD-RTE-1（與 SPEC-R1 同一個量） |
| D-24-5 | **曲率**：`curvature_deg_per_km(該段的點（起點到終點，含兩端）, 該段未取位長度, IngestParams().resample_m)`；`None` 時拋出 `unclassifiable_segment`。`classify_curvature` 另外拒絕 `None`、非數值、`bool`、非有限的曲率，以及非數值、非有限或 c1 > c2 的門檻 | SG-4；H-4（不給預設類別） |
| D-24-6 | **`category_scheme`**：`isinstance(scheme, str)` 之後以 `re.fullmatch(r"curv-tercile-(0\|[1-9][0-9]*)-(0\|[1-9][0-9]*)")` 判定（`[0-9]` 只配 ASCII，`fullmatch` 不允許結尾換行），再要求 c1 ≤ c2。不是字串的物件不轉成字串（即使它的 `str()` 是合法的字串） | SG-5 |
| D-24-7 | **輸入檢查（SG-1、SG-2）的讀法**：`route` 必須是 `AdoptedRoute`；`route_id` 必須符合契約 2 的 `ROUTE_ID_PATTERN`（路段紀錄要帶它，不合格的值也不放進訊息）；`route_source` 是 `routing` 或 `target_gpx`；`trip_type` 是 `TRIP_TYPES` 之一，leg 的數目與方向依序等於 `one_way: (outbound,)`、`round_trip: (outbound, return)`（與 `routing.snapshot.LEG_DIRECTIONS` 相同，測試核對；不匯入它，因為 DD-RTE-1 沒有列出）；每個 leg 是 `AdoptedLeg`，點至少 2 個，每一點是 `GeoPoint`，`lat`／`lon` 是有限的數（`bool` 不算），−90～90、−180～180；leg 的總長度必須 > 0；每段的 `length_m` 取位後必須 > 0。`route_id` 的格式檢查與 `GeoPoint` 型別檢查是 SG 沒有逐字寫出、但契約 2 與 fail closed 所需的最小讀法，不擴大或改變 SG 的語義 | SG-1、SG-2、SG-6；DD-RTE-2 |
| D-24-8 | **不使用的欄位**：`AdoptedLeg.distance_m`、`road_names`、`AdoptedRoute.turnaround_m` 等不讀；長度一律由點的 haversine 計算（SG-3） | SG-3 |
| D-24-9 | **`routes/__init__.py`**：只在 `from .catalog ...` 之後加入 `from .segmenting import (...)`，並把 `__all__` 擴充為原本四個名稱加上六個新名稱；模組說明不變 | §6.0「只增加匯出」；DD-RTE-1 |

沒有需要 Design Authority 裁決的語義問題；沒有依賴未經裁決的假設。

## 5. Artifacts

| 檔案 | 變更 | SHA-256（`5c35109`） |
| --- | --- | --- |
| `src/moto_copilot/routes/segmenting.py` | 新增（259 行） | `2a9ee8f825e8ce4fd928091ef1f06456b3272116e4ba8cff37b586f4195273ce` |
| `tests/test_routes_segmenting.py` | 新增（687 行） | `5c99de7fadf1e35ceac3c6c8be01037c8f8c266446170b6dbb89d153fc5c8b2c` |
| `src/moto_copilot/routes/__init__.py` | 只增加匯出（+20／−1，`__all__` 擴充） | — |
| `docs/governance/records/worklog/issue-24.md` | 本 worklog（record-only commit） | — |

## 6. Verification

### E-1 pytest（subject `5c35109`）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
........................................................................ [100%]
3888 passed in 207.22s (0:03:27)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_segmenting.py` 沒有結果）。新測試檔單獨執行：`145 passed`。BASE 的數目是 3743（SPEC-RTE 第 12 節），3743 + 145 = 3888。

### E-2 AC 對測試（全部 PASS，於 `5c35109`；測試都在 `tests/test_routes_segmenting.py`）

| AC | 內容（SPEC-RTE ID） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | 第一次 ≥ 1000 m 的點切開（SG-3） | `test_ac1_a_segment_ends_at_the_first_point_where_the_sum_reaches_1000_m`、`test_ac1_exactly_1000_m_ends_a_segment_and_a_remainder_of_exactly_300_m_stands_alone`（haversine 在本模組換成取到 1e-6 m 的版本，使 25 m 步長恰好累計到 1000 m 與 300 m） | PASS |
| (1) | 尾段 < 300 m 併入、≥ 300 m 自成一段 | `test_ac1_a_remainder_under_300_m_is_merged_and_from_300_m_on_is_its_own_segment`（290、310、299.9、300.1 m）、上一列的恰為 300 m 與 275 m | PASS |
| (1) | 整條不到 300 m 時是一段；只有一段時不併 | `test_ac1_a_leg_with_one_segment_is_not_merged`（250、60、600、990、1020 m） | PASS |
| (1) | 同一組點以 `TrackPoint` 交給 Spike `build_route`，`length_m`、`end_lat`／`end_lon` 逐段相同（SP-1） | `test_ac1_the_cut_matches_the_spike_build_route_segment_by_segment`（直線、波浪、三段混合、兩種合成步行、含重複點的不等步長）；另外 `assert_matches_spike` 用在 AC(1)、AC(2) 的每一個案例。Spike 的 `IngestParams` 門檻也是 80／250，所以 `seg_category` 與 `cum_length_m` 也逐段相同 | PASS |
| (1) | 參數只取 `IngestParams()`；點原樣使用（SG-2） | `test_ac1_the_parameters_are_ingests_own`、`test_sg2_points_are_used_as_they_are_including_repeated_points` | PASS |
| (2) | 來回：去程 0…n_out − 1、回程接續；沒有路段跨過折返點；去程最後的邊界里程等於去程 leg 長度 | `test_ac2_a_round_trip_is_cut_per_leg_and_no_segment_crosses_the_turnaround`（若合併切段，第二段會跨過折返點；分開切段時是 1020、480、1020、480 m） | PASS |
| (2) | 合成目標 GPX 來回路線（`get_route` 的回傳，兩個 leg 共用折返點） | `test_ac2_a_synthetic_target_gpx_round_trip_through_get_route`；另有單向 `test_ac2_a_synthetic_target_gpx_one_way_through_get_route` | PASS |
| (2) | 合成路線快照來回路線（Snapshot Mode） | `test_ac2_a_synthetic_route_snapshot_round_trip_through_snapshot_mode` | PASS |
| (3) | 每段類別等於 `pace.classify(該段曲率, c1, c2)`（SG-4，CL-B1-4 第 3 項） | `test_ac3_every_class_equals_pace_classify_of_the_segment_curvature`（6 種門檻 × 3 種合成 leg；並以 `curvature_deg_per_km` 重算每段曲率核對 `curvatures`）、`test_ac3_the_mixed_leg_has_all_three_classes`、`test_ac3_classify_curvature_agrees_with_pace_classify_on_a_grid` | PASS |
| (3) | 曲率恰為 c1 是 C2、恰為 c2 是 C3 | `test_ac3_a_curvature_equal_to_c1_is_c2_and_equal_to_c2_is_c3`（直接呼叫，及以曲率恰為 0 的直線配 `curv-tercile-0-250`、`0-0`、`1-1` 經整個切段） | PASS |
| (4) | `curv-tercile-80-250` → (80, 250) | `test_ac4_a_well_formed_scheme_gives_its_thresholds`、`test_ac4_the_pace_tables_own_scheme_strings_are_accepted` | PASS |
| (4) | `curv-spike0-80-250`、`curv-tercile-080-250`、`curv-tercile-250-80`、`curv-tercile-80`、全形數字、結尾換行都是錯誤，沒有回傳 | `test_ac4_a_malformed_scheme_is_an_error_and_nothing_is_returned`（23 種，含 ASCII 後接全形、阿拉伯－印度數字、`\r\n`、前後空白、空字串） | PASS |
| (4) | 不是字串時是錯誤 | `test_ac4_a_scheme_that_is_not_a_string_is_an_error`（`None`、整數、浮點、bytes、tuple、list、`str()` 為合法字串的物件） | PASS |
| (5) | 曲率為 `None`（不到 40 m 的 leg）、少於 2 點、總長度 0、非有限或超出範圍的座標、`route_source = trip` 或不明、leg 數目或方向與 `trip_type` 不符：錯誤，沒有部分結果 | `test_ac5_broken_input_is_an_error_with_no_partial_result`（33 種，逐一核對 `reason`；含回程 leg 才出錯、去程已處理過的情形）、`test_ac5_something_that_is_not_an_adopted_route_is_an_error`、`test_ac5_a_route_failure_from_get_route_is_an_error`、`test_sg4_no_default_class_for_a_missing_or_broken_curvature`、`test_sg4_broken_thresholds_are_an_error`；對照：`test_the_good_routes_used_for_the_error_cases_are_valid`、`test_sg1_the_leg_layout_is_the_same_as_routing` | PASS |
| (6) | `length_m` > 0、`cum_length_m` 是取位後長度的累計、`end_lat`／`end_lon` 六位；邊界里程未取位（SG-6） | `test_ac6_rounding_follows_sg6`（合成步行、含小數的步長）、`test_ac6_the_records_are_valid_contract_2_segments`（以測試用的路線紀錄與 start／turnaround／end 檢查點，`validate_route_catalog == []`；這不是 RTE-2 的路線目錄）、`test_the_result_is_deterministic_and_typed` | PASS |
| (7) | 例外訊息不含座標值 | `test_ac7_error_messages_do_not_contain_coordinates`（8 種錯誤，輸入含 0.0123456、0.0234567、123.456789 等特定座標；核對訊息不含 repr、3～6 位小數的字串與前綴、`nan`；並核對各案例的 `reason`、沒有 `__cause__`／`__context__`） | PASS |
| (8) | AST：不匯入 `moto_copilot.pace`、`experiments` 或 HTTP 模組；沒有 `open`、檔案寫入或 `logging` 的呼叫 | `test_ac8_segmenting_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging`（相對匯入解析成絕對名稱；另禁 `socket`、`ssl`、`os`、`pathlib`、`io`、`subprocess`、`importlib`、`print`、`environ`）、`test_ac8_importing_segmenting_loads_neither_pace_nor_a_network_module`（在子行程中匯入後，`sys.modules` 沒有 `moto_copilot.pace`、`routing.http_transport`、`http.client`、`urllib.request`、`requests`、`logging`） | PASS |
| 範圍 (e) | `routes/__init__.py` 匯出新名稱，Spike 名稱保留 | `test_the_routes_package_keeps_the_spike_names_and_exports_the_new_ones` | PASS |

### E-3 合成資料

- 位置一律以公式產生：`at(x, y)` 是 0°N、0°E 往東 x 公尺、往北 y 公尺（公海）；直線、`y = A(x)·sin(2πx/120)` 的波浪線、三段混合 leg、以固定公式（步長 `7 + (i·37 + seed·11) mod 53`、方向以 sin／cos 變化）產生的步行；錯誤案例另有 0.0123456 這類 0°N、0°E 旁的 placeholder 與 123.456789 等不合法值。
- 目標 GPX 位元組由 `tests/test_routing_engine.py` 的 `gpx`、`out_and_back_points`（同一原點的合成來回線）產生；路線快照由同檔的 `FakeEngine`（合成的路線服務回覆）在 pytest 暫存目錄的 `SnapshotStore` 建立，再以 Snapshot Mode 讀回。Spike 交叉核對用的 `TrackPoint` 時間是 2026-01-01 起逐秒的合成值。
- diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應或真實的加油站資料。

### E-4 沒有網路請求

- 模組的 autouse fixture 把 `socket.socket`、`create_connection`、`getaddrinfo` 換成會讓測試失敗的函式。目標 GPX 以 `ValhallaClient(refusing_transport)` 與不能使用的 store（`Untouchable`）經 `get_route`；快照的建立只經 `FakeEngine`（不連網的傳輸替身），讀回時用 `refusing_transport`。`segmenting.py` 不匯入任何網路模組（AC(8)）。

### E-5 既有檔案與「不得修改」的路徑

- 既有測試檔沒有修改。`git diff --stat 71c4ae9..5c35109`：

```text
 src/moto_copilot/routes/__init__.py   |  21 +-
 src/moto_copilot/routes/segmenting.py | 259 +++++++++++++
 tests/test_routes_segmenting.py       | 687 ++++++++++++++++++++++++++++++++++
 3 files changed, 966 insertions(+), 1 deletion(-)
```

- `git diff --name-only 71c4ae9..5c35109 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py experiments DESIGN.md README.md docs prototype` 沒有輸出：FM-6 程式指紋範圍不受影響（SPEC-RTE 第 4.10 節）。
- `tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`、`tests/test_routes_pace_eta.py` 在 E-1 的全套中通過。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-2（私有騎乘資料與位置）**
- `git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果；Bindings 第 5 節 release gate 所列路徑不在追蹤中。
- 新增檔案中的座標全部來自 E-3 的公式與 placeholder，可追溯產生方式。
- `segmenting.py` 不開檔、不寫檔、不送出請求、不寫 log（AC(8) 的 AST 與子行程測試）；不讀 `data/`。
- 例外訊息不帶座標（D-24-3；AC(7) 測試；突變「在訊息中加入座標」兩種都被抓到）。`route_id` 只在通過格式檢查後才進入訊息，所以不合格的 `route_id` 內容不會被帶出。
- 已知：`SegmentedRoute`／`SegmentedLeg` 的 `repr` 含點的座標（dataclass 的預設），路段紀錄含 `end_lat`／`end_lon`（契約 2）。這是回傳值，不是訊息或 log；保存與否由呼叫者決定（DD-RTE-3）。見 C-24-2。

**H-4（無法分類時報錯而不給預設類別）**
- 曲率為 `None`、非數值、非有限：都拋出錯誤，沒有路徑給預設類別（`test_sg4_no_default_class_for_a_missing_or_broken_curvature`、AC(5) 的 `short_leg_curvature_none`、`short_return_leg_curvature_none`）。
- 門檻字串不合格時不建立任何結果（AC(4)）；不合格的點、leg 或路線不略過、不修補（AC(5)）。
- 突變檢查：50 種突變（切段的比較、尾段的合併、`seg_index` 跨 leg、取位、邊界、曲率的參數、分類邊界、`None` 曲率給 C1 的兩處、門檻字串的 `\d`、前導零、`match`、c1 ≤ c2、非字串轉字串、座標範圍與型別、`route_source`、leg 方向、點數、零長度、`route_id`、訊息帶座標、反轉與去重複、門檻改用 `IngestParams`、匯入 `pace`、匯入 `logging` 等）。第一輪 5 種漏網：`\d`（原本的全形案例第一位就不是 ASCII）、非字串轉字串（原本的非字串都不會轉成合法字串）、leg 數目檢查、訊息帶座標的曲率錯誤（原本的案例實際觸發的是 `zero_length_segment`）、零長度路段檢查；補上 `curv-tercile-8０-250`、`curv-tercile-80-2٥0`、`LooksLikeAScheme`、AC(7) 的 `reason` 核對與 22 m 的短 leg、0.01 m 的 leg 之後，只剩「leg 數目檢查改成 `< 1`」：方向的 tuple 比較已涵蓋數目，是等價突變。每次突變後以 SHA-256 確認檔案還原為 `2a9ee8f8…73ce`。突變腳本在 scratchpad（`rte1/mutate.py`），不在 repo。

### E-7 用語

- 模組說明寫明 1000 m／300 m／20 m 是 `ingest` 的設定、曲率分類在路線引擎折線上的表現沒有以真實路線核對；沒有把任何門檻或對應方式描述為已驗證；沒有 P90、百分位數、Google Maps、`ridden_share_pct`、國道檢查的陳述（`grep -nE "P90|百分位|verified|驗證|Google"` 對兩個新檔案沒有結果）。本 worklog 的數字都是合成資料上的測試結果，不描述產品在真實路線上的表現。

### 其他核對

- 測試後 `git status --short` 為空（commit 之後）；突變與全套 pytest 都以 `-p no:cacheprovider` 執行。

## 7. Concerns（都不阻擋）

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| C-24-1 | D-24-7 的兩項輸入檢查（`route_id` 符合契約 2 的格式、點必須是 `GeoPoint`）不在 SG-1／SG-2 的字面中；方向是 fail closed，`get_route` 的回傳都滿足。若 DA 認為應該放寬或移除，屬本 Ticket 的 targeted correction | Reviewer（R1）；必要時 Design Authority |
| C-24-2 | `SegmentedRoute`／`SegmentedLeg` 的預設 `repr` 含座標。不是例外訊息或 log，DD-RTE-3 沒有禁止；但之後的程式若把它寫進 log 或錯誤畫面會帶出座標。RTE-2 以後的呼叫者與 G-PLN 應避免 `repr` 這些物件 | Design Authority（G-PLN、RTE-2 的整合）；Reviewer 判斷是否需要 `repr=False` |
| C-24-3 | `segments` 是 tuple 中的 dict，呼叫者可以修改其內容。RTE-2 組成路線目錄時應複製 | RTE-2 的 Executor |
| C-24-4 | `curvatures`、`boundary_point_indices` 是範圍 (d) 以外的附加輸出（D-24-2），不是位置資訊（`boundary_point_indices` 是索引）；不進契約紀錄 | Reviewer（R1） |

## 8. Audit status

- Formal：本 Ticket 的 independent audit **required**（Bindings 第 5 節；高風險類別 H-2、H-4，依高風險 record §5 的最低核對範圍）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 不是 audit。

## 9. Remaining work

- Independent audit（Orchestrator 派工）；之後依 findings 作 targeted correction。
- RTE-2～RTE-4 不屬本 Ticket。
- 沒有需要 acceptor 或 Design Authority 才能繼續的事項。

## 10. Audit 結果與 concerns 的最終狀態（P8 紀錄，2026-11-19）

本節只記錄 R1 之後的狀態；第 1～9 節保留原文。本節不是結案宣告，Ticket closure 由 Orchestrator 依 orch-default §7 判定。依派工者指示，本次沒有修改程式或測試。

### 10.1 Audit

- **Cycle 1 R1**：`docs/governance/records/audit/issue-24-c1-r1.md`，`Verdict: PASS`，沒有 blocking finding（run record 事件 75；記錄該 record 的 commit `6dada60`）。
- 最終 audit subject：`7a306d175c078087aedba7a324e640d9f20e798e`（`7a306d1`）。實作 commit：`5c3510914845092b9788f1277026901a1549f97f`（`5c35109`）。`5c35109..7a306d1` 只有 record-only 的 commit（`9cde7f5` 本 worklog、`7a306d1` run record），受審程式與測試和實作 commit 相同（R1 record 第 3 節）。

### 10.2 Concerns 的最終狀態

| # | R1 的判定 | 最終狀態 | Owner |
| --- | --- | --- | --- |
| C-24-1 | 契約內，non-blocking | 維持（`route_id` 格式與 `GeoPoint` 檢查不變） | — |
| C-24-2 | 契約內，non-blocking | 維持。提醒：`SegmentedRoute`／`SegmentedLeg` 的 `repr` 含座標，不得放進 log、送往語言模型的內容或例外畫面 | RTE-2／G-PLN 的整合者與 Design Authority |
| C-24-3 | 契約內，non-blocking | 維持。下游要修改 `segments` 內的 dict 時自行複製 | RTE-2 Executor |
| C-24-4 | 契約內，non-blocking | 維持（`curvatures`、`boundary_point_indices` 是 RTE-2 可使用的明確介面） | — |

### 10.3 Non-blocking finding

- **R1-24-N01**（Low，non-blocking）：極大的整數門檻（例如 c2 為 309 位數）在 `parse_category_scheme` 解析成功後，`classify_curvature` 以 `math.isfinite` 檢查門檻時把 Python int 轉成 float，拋出 `OverflowError`；4301 位數的輸入在 `int()` 就因 Python 的整數字串位數限制拋 `ValueError`。程式停止，沒有部分結果、沒有預設類別、沒有座標外洩。R1 建議 hardening，**owner = Design Authority**（確認是否承接數值範圍與拒絕語義）；不延長本 cycle。**未修復**，尚未成為新的 work item。

### 10.4 留下的 tracked items

| ID | 事項 | Required authority／承接者 |
| --- | --- | --- |
| NV-BIND-24 | R1（Codex）當次 rollout 的 model／effort／sandbox 全程集合、存取核對與 record 的 SHA-256，由派工者在回收 record 時寫入 run record | Dispatcher／Orchestrator（Bindings §3.3） |
| NV-REAL-24 | 真實目標 GPX、私有騎乘資料、保留行程與路線引擎真實折線上的分類表現（SPEC-RTE NV-RTE-2）：NOT VERIFIED，只以合成資料證明程式行為 | acceptor（RB-7；需要時的網路／正式執行授權） |
| NV-MUT-24 | 第 6 節 E-6 的突變檢查（50 種、剩 1 種等價突變）沒有被 Reviewer 獨立重現。突變腳本在 Executor 的 scratchpad：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte1\mutate.py`（不在 repo，可能被清除）；逐次結果只在 Executor 的 transcript（agentId `a4008569c64de5182`）中，沒有另存成檔案。這是補充證據，不是 AC 的必要證據 | Executor／dispatcher（若要作為可重現的證據） |
| R1-24-N01 | 見第 10.3 節 | Design Authority |
