# Worklog — Issue #26（SPEC-RTE RTE-3）配速資料中的路線涵蓋比例（`src/moto_copilot/routes/coverage.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #26（SPEC-RTE RTE-3），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 6 節 E-2），pytest `4027 passed`。Concerns 都不阻擋（第 7 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `817f155`；實作 commit `516a0f449638901450b54cc8d727b0d1b621cb61`（`516a0f4`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #26 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-26-body.md`）以 `sha256sum` 重算為 `93a515281a02399108bd99efda04d21830138ba00ba018d6fbd184a65d7dd1fc`，等於派工內容所述 run record 第 4 節的值；內文的第 6.0、6.3 節與 `derivation-spec-rte.md` 的同名節相同。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`，Issue 引用 commit `457146d`；BASE `817f155` 的內容）：第 4.1 節 DD-RTE-1～DD-RTE-3、第 4.7 節 RS-1～RS-8 與 TI-E1-RTE-1 的裁決說明、第 4.10 節（FM-6、FG-8），第 6.0 節（禁令、E-1～E-7），第 6.3 節（範圍、AC(1)～(8)、排除、依賴、高風險類別 H-2、H-3）。
- **依賴（引用，不修改）**：SPEC-R1 的 `routing.AdoptedRoute`、`AdoptedLeg`（產品程式）與 `get_route`、`SnapshotStore`、`ValhallaClient`（只在測試中）；`ingest.haversine_m`（產品程式）與 `ingest.TrackPoint`、`ingest.geometry.GeoPoint`（測試中）。RTE-1 的 `routes/segmenting.py` 不使用、不修改。
- **參考（只讀原始碼，沒有執行）**：`experiments/e1_lite/geometry.py` 的 `_samples`、`overlap`（RS-3「與 E1 AP-8 的取樣相同」的對照）。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a7e73a6bdba7423be.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #26 RTE-3」。
- Executor 自行觀測（實作 commit 之後）：agentId `a7e73a6bdba7423be`，(`claude-opus-5-5`, `high`) 72 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3、impl-default v2 §3–§5、§9，治理 §3.5、§3.7、§3.8；SPEC-RTE 全文；Issue #26 原文（核對雜湊）；高風險類別 record §3.2、§3.3、§5；worklog `issue-24.md`（格式）。程式：`routes/__init__.py`、`routes/segmenting.py`、`routes/catalog.py`（取樣的段落）、`routing/source.py`（`AdoptedRoute`、`AdoptedLeg`）、`routing/__init__.py`、`ingest/segments.py` 的 `haversine_m`、`EARTH_RADIUS_M`、`TrackPoint`、`ingest/geometry.py` 的 `GeoPoint`、`pace/table.py` 的 `trip_ids` 檢查；`experiments/e1_lite/geometry.py` 第 129～265 行（只讀）；測試 `tests/test_routes_segmenting.py`、`tests/test_routing_engine.py` 的合成 helper。
2. 新增 `src/moto_copilot/routes/coverage.py`（第 4 節的決定）；在 `routes/__init__.py` 只增加匯出（模組說明與既有名稱不變）。
3. 新增 `tests/test_routes_coverage.py`（44 個測試函式，參數化後 139 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：59 種突變；第一輪 6 種漏網，補一個測試後剩 5 種，都是等價突變（第 6 節）。每次突變後以 SHA-256 確認 `coverage.py` 還原。
5. 全套 pytest：`4027 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `516a0f4`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 3 個檔案，不含 `.env`、GPX、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何腳本；沒有發出網路請求（測試中所有 socket 呼叫都被替換為失敗）。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-26-1 | **介面**：`compute_ridden_share(route, trip_ids, tracks) -> RouteCoverage`；`share_pct(n, N) -> int`（RS-6 的取整，可單獨測試，AC(2)）；`CoverageError`（`ValueError` 的子類別，`reason` 是固定代碼）。`RouteCoverage` 是 frozen dataclass，只有三個欄位：`ridden_share_pct`（int 或 `None`）、`n_counted`（n）、`n_samples`（N）。沒有座標欄位（AC(7)） | §6.3 範圍；RS-7 |
| D-26-2 | **軌跡點**：任何有 `lat`、`lon` 屬性的物件（`GeoPoint`、`TrackPoint`、只有兩個屬性的物件）；不讀 `time`。tuple 與 dict 沒有這兩個屬性，是錯誤（`invalid_point`）。軌跡必須是 `Sequence`（list／tuple；字串、set、`None` 是錯誤） | RS-1「任何有 lat、lon 的點；不讀時間」 |
| D-26-3 | **只查列出的鍵**：只對 `trip_ids` 中的每一個 id 做 `in` 與 `[]`；不迭代、不列出 mapping，不讀也不檢查未列出的值（保留行程、被排除的行程）。所以未列出的軌跡即使有壞的座標也不影響結果 | RS-1「其他鍵永不使用」；H-3 的保留行程隔離 |
| D-26-4 | **錯誤先於 `null`**：先檢查路線、`trip_ids`、`tracks` 的型別、全部列出且存在的軌跡點，最後才判斷 RS-2 的 `null`。所以「一趟列出的行程沒有軌跡、另一趟列出的軌跡有壞座標」是錯誤，不是 `null`；路線有壞座標而 `trip_ids` 是空的，也是錯誤 | RS-2 把輸入損壞與無法比對分開；fail closed。RS-2 沒有寫兩者同時出現時的順序，這是最保守的讀法（C-26-1） |
| D-26-5 | **路線的檢查**：必須是 `AdoptedRoute`；`trip_type` 是 `one_way` 時 leg 恰為 (`outbound`)，`round_trip` 時恰為 (`outbound`, `return`)；每個 leg 的點是 `Sequence`、至少 2 點、座標有限且在範圍內；每個 leg 的 haversine 長度 > 0。**不檢查** `route_source` 與 `route_id`（RS-\* 不使用它們，訊息也不帶 `route_id`） | RS-1（輸入是 `AdoptedRoute`）、RS-3（每個 leg 分開）、RS-2（座標）；leg 的配置與 SPEC-R1 R1-4 (f)、SG-1 相同。少於 2 點與長度為 0 的 leg 不在 RS-2 的字面中（C-26-2） |
| D-26-6 | **`trip_ids`**：list 或 tuple，元素都是非空字串，沒有重複；其他（字串、set、`None`、非字串元素、空字串）都是錯誤 | RS-2（重複是錯誤）；配速表表頭的 `trip_ids` 是字串的 list（`pace/table.py`）。「非空字串」是最小的型別讀法（C-26-2） |
| D-26-7 | **`null` 時的計數**：`ridden_share_pct = None`、`n_counted = None`，`n_samples` 仍是路線的取樣點數 N（只依路線計算，不是位置資訊） | RS-7 只寫附 n 與 N；與 E1 `overlap` 在沒有參照行程時的輸出（`n_samples` 有值、`n_near` 為 `None`）相同（C-26-3） |
| D-26-8 | **取樣**：與 `experiments/e1_lite/geometry.py` 的 `_samples` 相同的算法（逐步累加 `haversine_m` 的累計里程；`range(int(L // 100) + 1)`；`bisect_right` 找所在的線段；在經緯度上依比例線性插值；落在終點時取最後一點）。只參照原始碼，沒有匯入 `experiments` | RS-3 |
| D-26-9 | **接近的判定**：決定一律是 `ingest.haversine_m(取樣點, 軌跡點) <= 50`（含 50 m）。為了效率，軌跡點放進球面三維座標的 100 m 格子，只檢查同格與相鄰 26 格的點；直線距離不大於 haversine 距離，所以 50 m 內的點一定在這 27 格中，格子只縮小候選、不改變結果（`test_ac5_the_grid_agrees_with_a_full_scan`、`test_ac5_the_grid_finds_points_on_every_side_and_far_from_the_origin` 含經度 ±180 與高緯度） | RS-4 |
| D-26-10 | **片段與合計**：每個 leg 內各自計算連續接近的片段，少於 3 點不算；n、N 是各 leg 的總和；不跨 leg | RS-5 |
| D-26-11 | **取整**：`share_pct` 依 RS-6：n = 0 → 0；否則 `max(1, 100 * n // N)`，全程整數運算。另外要求 n、N 是整數（不是 `bool`）、N ≥ 1、0 ≤ n ≤ N，否則 `invalid_counts` | RS-6、TI-E1-RTE-1 的裁決 |
| D-26-12 | **錯誤訊息**：只有固定的原因與固定的說明（可以含 leg 方向 `outbound`／`return`）；不含座標、軌跡點、`trip_id`、`route_id` 或路徑。DD-RTE-3 允許的識別碼中沒有 `trip_id`，而 `trip_id` 可能是真實行程代號，所以不放。所有 `raise` 都不在 `except` 區塊內，沒有 `__cause__`／`__context__` | DD-RTE-3；H-2 |
| D-26-13 | **`routes/__init__.py`**：只加入 `from .coverage import CoverageError, RouteCoverage, compute_ridden_share, share_pct`，並把這四個名稱加入 `__all__`；其他名稱與模組說明不變 | §6.0「只增加匯出」 |

沒有需要 Design Authority 裁決才能繼續的語義問題；D-26-4、D-26-5、D-26-6、D-26-7 是規格沒有逐字寫出的最小讀法，列在第 7 節供 Reviewer 判斷。

## 5. Artifacts

| 檔案 | 變更 | SHA-256（`516a0f4`） |
| --- | --- | --- |
| `src/moto_copilot/routes/coverage.py` | 新增（270 行） | `4dac149000c98b13c3c87a1907b2f11fb6f7c42d8a85f12312a0044b5d8589eb` |
| `tests/test_routes_coverage.py` | 新增（718 行） | `1d05bd353b606b3b92586d760f942f142660abf6a22a611d3af399294dcd3463` |
| `src/moto_copilot/routes/__init__.py` | 只增加匯出（+5／−0） | — |
| `docs/governance/records/worklog/issue-26.md` | 本 worklog（record-only commit） | — |

## 6. Verification

### E-1 pytest（subject `516a0f4` 的工作目錄內容，commit 前執行；commit 只是把這三個檔案原樣提交）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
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
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 98%]
...................................................................      [100%]
4027 passed in 204.09s (0:03:24)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_coverage.py` 沒有結果）。新測試檔單獨執行：`139 passed`。BASE 的數目是 3888（`issue-24.md` 第 6 節；RTE-1 之後到 BASE 只有 record-only commit），3888 + 139 = 4027。

### E-2 AC 對測試（全部 PASS；測試都在 `tests/test_routes_coverage.py`）

| AC | 內容（SPEC-RTE ID） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | S42：路線與一趟列出的軌跡相同 → 100 | `test_ac1_s42_a_route_equal_to_a_listed_track_is_100`（單向 31／31、來回 62／62） | PASS |
| (1) | 平行相距 30 m → 100 | `test_ac1_s42_a_track_parallel_30_m_away_is_100`（北側與南側） | PASS |
| (1) | 96% 的長度沿著軌跡 → ≥ 95，且等於 RS-6 的值 | `test_ac1_s42_a_route_96_percent_along_the_track_is_at_least_95_and_follows_rs6`（路線 10000.5 m、軌跡 0～9600 m：n = 97、N = 101，值 96 = `max(1, 9700 // 101)`） | PASS |
| (1) | 完全不相交（≥ 200 m）→ 0 | `test_ac1_s42_a_route_apart_from_every_track_is_0`（200、−200、250、500、5000 m） | PASS |
| (1) | 只在一個路口垂直相交 → 0 | `test_ac1_s42_a_track_crossing_the_route_at_one_junction_is_0`（交點在 1500、1530、1550、1575 m；1550 m 時兩個取樣點恰在 50 m，片段 2 點仍不算） | PASS |
| (1) | 路線反向後得到相同的值 | `test_ac1_s42_a_reversed_route_gives_the_same_value`（7 種幾何 × 單向反向、來回、來回反向） | PASS |
| (1) | 只有不在 `trip_ids` 中的行程（代表保留行程）騎過 → 0 | `test_ac1_s42_a_route_ridden_only_by_a_trip_not_in_trip_ids_is_0`（對照：同一條軌跡列出時是 100）；`test_rs1_a_trip_not_in_trip_ids_is_never_looked_up_read_or_checked`（記錄查詢鍵的 mapping：只查列出的鍵、不迭代；未列出的值一被讀就失敗；未列出的軌跡有壞座標也不影響）；`test_rs1_several_listed_trips_are_used_together` | PASS |
| (2) | RS-6：0 → 0；3／1000 → 1；949／1000 → 94；950／1000 → 95；999／1000 → 99；1000／1000 → 100 | `test_ac2_rs6_rounding`（21 組，含 1／1000、19／1000、20／1000、995／1000、3／301）；`test_ac2_rs6_matches_the_three_constraints_on_every_count_up_to_400`（N ≤ 400 的每一組 (n, N)：(a) 0 ⟺ n = 0、(c) 100 ⟺ n = N、(b) 門檻 2、50、94、95、99 時 ≥ T ⟺ n／N ≥ T／100）；`test_ac2_rs6_broken_counts_are_an_error` | PASS |
| (2) | 幾何案例：1 與 94 | `test_ac2_rs6_a_geometric_case_with_a_share_under_1_percent_is_1`（n = 3、N = 301）；`test_ac2_rs6_a_geometric_case_of_94`（n = 95、N = 101） | PASS |
| (2) | 突變表（「`round(100 * n / N)`」「無條件進位」「拿掉至少 1」） | 見本節 E-6 的突變表：三種都被抓到 | PASS |
| (3) | 連續 2 個接近的取樣點不計入、3 個計入 | `test_ac3_two_consecutive_near_samples_do_not_count_and_three_do`、`test_ac3_only_the_runs_of_three_or_more_count`（2、3、6 點三個片段 → n = 9） | PASS |
| (3) | 去程最後 2 點與回程最初 2 點接近時計入 0 點 | `test_ac3_a_run_does_not_cross_from_the_outbound_leg_into_the_return_leg`（n = 0、N = 42；對照：各 3 點時 n = 6） | PASS |
| (4) | 長 250 m 的 leg 有 3 個取樣點（0、100、200 m） | `test_ac4_a_250_m_leg_has_three_samples_at_0_100_and_200_m`（兩點、三點、7 m 步長，各點位置誤差 < 1e-6 m）；`test_ac4_the_end_is_a_sample_only_on_a_multiple_of_100_m`；`test_rs3_on_an_exact_multiple_of_100_m_the_end_is_a_sample`；`test_ac4_samples_are_interpolated_on_the_step_they_fall_on_and_repeated_points_are_harmless`（東西、南北、斜向的插值，含重複點） | PASS |
| (4) | N 是各 leg 取樣點數的總和 | `test_ac4_n_samples_is_the_sum_over_the_legs`（3 + 11 = 14） | PASS |
| (5) | 49.9 m 接近、50.1 m 不接近（haversine） | `test_ac5_near_within_50_m_by_haversine`（北側與南側，先以 `haversine_m` 核對距離）；`test_rs4_exactly_50_m_is_near`（恰為 50 m 算接近，下一個浮點數不算）；`test_ac5_the_track_points_are_not_interpolated`；`test_ac5_the_grid_finds_points_on_every_side_and_far_from_the_origin`；`test_ac5_the_grid_agrees_with_a_full_scan` | PASS |
| (6) | `trip_ids` 空 → `None` | `test_ac6_no_pace_trip_is_null` | PASS |
| (6) | 列出的行程沒有軌跡 → `None` | `test_ac6_a_listed_trip_with_no_track_is_null_even_when_another_listed_trip_matches` | PASS |
| (6) | 列出的行程的軌跡沒有點 → `None` | `test_ac6_a_listed_trip_whose_track_has_no_point_is_null`（`[]`、`()`） | PASS |
| (6) | `trip_ids` 重複、座標非有限或超出範圍是錯誤 | `test_ac6_broken_input_is_an_error_not_a_null`（43 種，逐一核對 `reason`：重複、軌跡與路線的 nan／±inf、緯度 > 90 或 < −90、經度 > 180 或 < −180、10^400、`bool`、字串與 `None` 座標、缺 `lat` 的點、壞軌跡加上缺漏的軌跡、路線的壞點加上空的 `trip_ids`、回程才壞、路線型別、leg 配置、少於 2 點、長度 0、`trip_ids` 型別、`tracks` 不是 mapping）；對照：`test_ac6_the_good_inputs_used_for_the_error_cases_are_valid` | PASS |
| (7) | 沒有時間的點可以使用 | `test_ac7_points_with_or_without_a_time_give_the_same_result`（`GeoPoint`、只有 lat/lon 的物件、`TrackPoint` 結果相同）；`test_ac7_a_time_is_never_read`（讀 `time` 就失敗） | PASS |
| (7) | AST：不匯入 `moto_copilot.pace`、`experiments` 或 HTTP 模組；沒有 `open`、檔案寫入或 `logging` 的呼叫 | `test_ac7_coverage_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging`（相對匯入解析成絕對名稱；另禁 `socket`、`ssl`、`os`、`pathlib`、`io`、`subprocess`、`importlib`、`pickle`、`json`、`csv`、`print`、`environ`）；`test_ac7_importing_coverage_loads_neither_pace_nor_a_network_module`（子行程匯入後 `sys.modules` 沒有 `moto_copilot.pace`、`routing.http_transport`、`http.client`、`urllib.request`、`requests`、`logging`） | PASS |
| (7) | 輸出沒有座標欄位 | `test_ac7_the_result_has_no_coordinate_field`（欄位只有三個整數／`None`；`repr` 不含輸入座標；frozen） | PASS |
| (7)（H-2） | 例外訊息不含座標與 `trip_id` | `test_ac7_error_messages_carry_no_coordinate_and_no_trip_id`（8 種錯誤，輸入含 0.0123456、123.456789、91.2345678、181.2345678 與 `fake-secret-trip-77`；核對訊息與 `repr` 不含這些數字片段、`nan`、`inf`、trip id；沒有 `__cause__`／`__context__`） | PASS |
| (8) | 模組說明寫明 RS-8 的用語限制 | `test_ac8_the_module_docstring_states_the_rs8_limits`（不保證騎過同一條路、不代表騎過的所有道路、100 m／50 m／3 點是 MVP 設定且沒有以真實資料核對、只用來告知；不含 P90、percentile、Google、validated、proven、accurate） | PASS |
| 範圍 | 經 `get_route` 的路線；`routes/__init__.py` 的匯出 | `test_a_synthetic_target_gpx_round_trip_through_get_route`、`test_a_synthetic_route_snapshot_through_snapshot_mode`、`test_the_routes_package_exports_the_new_names_and_keeps_the_others`、`test_the_result_is_deterministic`、`test_the_parameters_are_the_specs` | PASS |

### E-3 合成資料

- 位置一律以公式產生：`at(x, y)` 是 0°N、0°E 往東 x 公尺、往北 y 公尺（公海）；直線 `xs(x0, x1, step, y)`、南北線 `ys(...)`；網格測試另以 (37·i mod 300, 53·i mod 900) 這類公式產生點，以及在固定的合成原點（含經度 ±179.9995、緯度 60、−45、89.999）依方位角與距離計算的位置；錯誤案例另有 0.0123456 這類 0°N、0°E 旁的 placeholder 與 91.2345678、181.2345678 等不合法值。
- 行程代號只有 `fake-pace-01`、`fake-pace-02`、`fake-holdout-01`、`fake-broken-02`、`fake-secret-trip-77`。
- 目標 GPX 位元組由 `tests/test_routing_engine.py` 的 `gpx`、`out_and_back_points` 產生；路線快照由同檔的 `FakeEngine`（`plan`、`round_trip_engine`）在 pytest 暫存目錄的 `SnapshotStore` 建立，再以 Snapshot Mode 讀回。`TrackPoint` 的時間是 2026-01-01 起逐秒的合成值。
- diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應或真實的加油站資料。

### E-4 沒有網路請求

- 模組的 autouse fixture 把 `socket.socket`、`create_connection`、`getaddrinfo` 換成會讓測試失敗的函式。目標 GPX 以 `ValhallaClient(refusing_transport)` 與不能使用的 store（`Untouchable`）經 `get_route`；快照的建立只經 `FakeEngine`，讀回時用 `refusing_transport`。`coverage.py` 不匯入任何網路模組（AC(7)）。

### E-5 既有檔案與「不得修改」的路徑

- 既有測試檔沒有修改。`git diff --stat 817f155..516a0f4`：

```text
 src/moto_copilot/routes/__init__.py |   5 +
 src/moto_copilot/routes/coverage.py | 270 ++++++++++++++
 tests/test_routes_coverage.py       | 718 ++++++++++++++++++++++++++++++++++++
 3 files changed, 993 insertions(+)
```

- `git diff --name-only 817f155..516a0f4 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py experiments DESIGN.md README.md docs prototype` 沒有輸出：FM-6 程式指紋範圍不受影響（SPEC-RTE 第 4.10 節），E1 的 AP-8（`experiments/e1_lite/`）沒有修改。
- `tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`、`tests/test_routes_pace_eta.py`、`tests/test_routes_segmenting.py` 在 E-1 的全套中通過。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-2（私有騎乘資料與位置）**
- `git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果。
- 新增檔案中的座標全部來自 E-3 的公式與 placeholder，可追溯產生方式。
- `coverage.py` 不開檔、不寫檔、不送出請求、不寫 log（AC(7) 的 AST 與子行程測試）；不讀 `data/`。
- 結果只有三個整數／`None`，不保留軌跡或取樣點（`test_ac7_the_result_has_no_coordinate_field`）。
- 例外訊息不帶座標與 `trip_id`（D-26-12；`test_ac7_error_messages_carry_no_coordinate_and_no_trip_id`；突變 `msg_coordinate`、`msg_coordinate_nonfinite`、`msg_trip_id` 都被抓到）。
- 已知：輸入的點如果有會拋例外的屬性（例如 `lat` 是 property 且拋出含值的例外），那個例外會原樣往外傳，不是 `CoverageError`；本模組不製造這種訊息。見 C-26-4。

**H-3（實驗與宣稱的誠信）**
- 保留行程的隔離：只查詢 `trip_ids` 列出的鍵（D-26-3）；測試證明未列出的鍵不被查詢、不被讀取、不被迭代，即使它的值一被讀就失敗（`test_rs1_a_trip_not_in_trip_ids_is_never_looked_up_read_or_checked`），而且只被未列出的行程騎過的路線是 0（AC(1)）。突變 `rs1_all_tracks_used`、`rs1_unlisted_checked` 都被抓到。這是 `routes` 內的保證；保留行程的檔案是否被開啟由呼叫者（G-ING，TI-RTE-ING-1）負責，不在本 Ticket。
- 用語：模組說明寫明 RS-8 的限制（AC(8)）；沒有把 100 m、50 m、3 點描述為已驗證；沒有 P90、百分位數、Google Maps、國道檢查的陳述。`grep -niE "P90|percentile|百分位|Google|validated|verified|proven|accurate"` 對兩個新檔案只命中測試中斷言「這些字不出現」的那一行。本 worklog 的數字都是合成資料上的測試結果，不描述產品在真實路線或真實行程上的表現。
- 沒有執行、也沒有宣稱任何 E1 Lite 或 E2 的結果；AP-8 的程式只被閱讀作 RS-3 的對照。

**突變檢查**（腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte3\mutate.py`，不在 repo；每種突變只替換一段恰出現一次的文字，執行 `tests/test_routes_coverage.py`，再還原並以 SHA-256 確認為 `4dac1490…89eb`）：

| 類別 | 突變 | 結果 |
| --- | --- | --- |
| RS-6（AC(2) 要求的三種） | 改成 `round(100 * n / N)`；改成無條件進位 `math.ceil(100 * n / N)`；拿掉至少 1（`100 * n // N`） | 三種都被抓到 |
| RS-6（其他） | 拿掉 n = 0 的分支；拿掉計數範圍檢查；允許 `bool` 計數 | 被抓到 |
| RS-6（其他） | `int(100 * n / N)`（浮點除法再取整） | **未抓到，等價**：n、N 都是 < 2^53 的整數時，浮點商要被進位成整數，需要 N 大到約 10^14 以上；取樣點數不會到這個量級 |
| RS-3 | 步長 99、101；`range` 拿掉 +1；改為 `ceil` 使終點永遠取樣；不插值緯度；不插值經度；取線段起點；拿掉終點的保護分支 | 被抓到（「不插值緯度」在第一輪漏網，補上南北與斜向的插值測試後被抓到） |
| RS-3 | `bisect_right` → `bisect_left` | **未抓到，等價**：取樣里程恰等於某個點的累計里程時，兩者分別取「前一段的終點」與「下一段的起點」，是同一個位置（重複點時也相同）；起點與終點同理 |
| RS-4 | `<=` → `<`；`NEAR_M` 50.2、49.8 | 被抓到 |
| RS-5 | `MIN_RUN` 2、4；迴圈中 `>=` → `>`；丟掉最後一個片段；片段跨 leg；全部接近點都計入 | 被抓到 |
| RS-1／RS-2 | `trip_ids` 空時照常計算；缺少的軌跡被略過；空軌跡被忽略；改用全部的鍵；檢查未列出的軌跡；拿掉重複檢查；在檢查之前就回傳 `null` | 被抓到 |
| 輸入檢查 | 拿掉座標範圍；只檢查緯度；只檢查經度；允許 `bool`；不檢查數值型別；軌跡不必是 `Sequence`；`tracks` 不必是 mapping；`trip_ids` 型別；空字串 id；路線型別；leg 方向；少於 2 點改成少於 1 點；拿掉長度 0 的檢查 | 被抓到 |
| 輸入檢查 | 拿掉 `isfinite` 檢查 | **未抓到，等價**：nan、±inf 都不滿足 `-90 <= lat <= 90 and -180 <= lon <= 180`，由範圍檢查以同一個 `reason`（`invalid_point`）拒絕；只有說明文字不同 |
| 輸入檢查 | 拿掉缺少 `lat`／`lon` 的檢查 | **未抓到，等價**：缺少時取得的是內部哨兵物件，接著由數值型別檢查以同一個 `reason` 拒絕 |
| 輸入檢查 | leg 數目檢查改成 `< 1` | **未抓到，等價**：方向 tuple 的比較已涵蓋數目（與 RTE-1 的等價突變相同） |
| 訊息（H-2） | 在範圍錯誤的訊息加入座標；在非有限的訊息加入座標；在重複的訊息加入 `trip_ids` | 被抓到 |
| 格子（RS-4 的效率實作） | 格子改成 25 m；不檢查相鄰格；不檢查 z 方向的相鄰格；z 座標寫錯 | 被抓到 |
| 結果 | 計算時 `n_counted` 給 `None`；`null` 時 `n_samples` 給 0 | 被抓到 |
| 依賴 | 匯入 `pace`；匯入 `logging` | 被抓到 |

合計 59 種，54 種被抓到，5 種是上面說明的等價突變。逐次結果只在本 Executor 的 transcript 中，沒有另存成檔案。

### E-7 用語

- 見 E-6 H-3 的用語段。程式說明與例外訊息沒有把任何門檻描述為已驗證；`ridden_share_pct` 只描述為路線幾何與配速行程軌跡接近的比例。

### 其他核對

- 測試後 `git status --short` 為空（實作 commit 之後；本 worklog 的 commit 之後再確認一次）；全套 pytest 與突變都以 `-p no:cacheprovider` 執行。

## 7. Concerns（都不阻擋）

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| C-26-1 | D-26-4：同時出現「無法比對」（RS-2 的 `null`）與「輸入損壞」（RS-2 的錯誤）時，本實作一律回報錯誤。方向是 fail closed；若 DA 認為 `null` 應優先，屬本 Ticket 的 targeted correction | Reviewer（R1）；必要時 Design Authority |
| C-26-2 | D-26-5、D-26-6 中不在 RS-\* 字面的檢查：leg 少於 2 點或長度為 0、leg 配置與 `trip_type` 不符、`trip_id` 是空字串或非字串、`tracks` 不是 mapping、軌跡不是 `Sequence`，都是錯誤。`get_route` 的回傳與配速表表頭都滿足這些條件 | Reviewer（R1）；必要時 Design Authority |
| C-26-3 | D-26-7：`null` 時 `n_counted` 是 `None`、`n_samples` 是 N。RS-7 沒有寫 `null` 時的計數；之後 G-PLN／G-CON 若需要不同的形式，屬它們的整合 | Design Authority（G-PLN、G-CON，TI-RTE-CON-1） |
| C-26-4 | 軌跡點只要求 `lat`、`lon` 屬性；有會拋例外的屬性的物件，其例外原樣往外傳（不是 `CoverageError`，訊息由該物件決定）。G-ING 提供的軌跡點應是 `TrackPoint`／`GeoPoint` 這類單純的資料物件 | Design Authority（G-ING，TI-RTE-ING-1） |
| C-26-5 | `ridden_share_pct` 的效能：以三維格子查詢，每個取樣點最多檢查 27 格；沒有以真實規模的軌跡量測（NV-RTE-2 的一部分） | 不需要處理；記錄供參考 |

## 8. Audit status

- Formal：本 Ticket 的 independent audit **required**（Bindings 第 5 節；高風險類別 H-2、H-3，依高風險 record §5 的最低核對範圍）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 不是 audit。

## 9. Remaining work

- Independent audit（Orchestrator 派工）；之後依 findings 作 targeted correction。
- RTE-2、RTE-4 不屬本 Ticket。真實路線與真實配速行程上的表現（NV-RTE-2）：NOT VERIFIED，只以合成資料證明程式行為（required authority：acceptor，RB-7）。
- 沒有需要 acceptor 或 Design Authority 才能繼續的事項。

## 10. Targeted correction（cycle 1，R1 之後；2026-11-19）

本節記錄 R1 之後的 targeted correction；第 1～9 節保留原文（其中與本節衝突的陳述以本節為準，見 10.6）。本節不是結案宣告，Ticket closure 由 Orchestrator 依 orch-default §7 判定。

### 10.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| 派工 | 同一 Executor（agentId `a7e73a6bdba7423be`）以 SendMessage 續派；BASE `87808c2` |
| R1 | `docs/governance/records/audit/issue-26-c1-r1.md`（Codex，`Verdict: BLOCKING`）：R1-26-01（High，H-2，blocking）；Q-DA-26-1（routing signal，交 DA） |
| DA | `docs/governance/records/decisions/decision-20261119-issue26-qda.md`（SHA-256 `6e58e6811953a2c4d208372c308e6d2f3ae77fc924df66219eb22fb83ae77af0`）：CL-RTE-1，R-26-1～R-26-3 |
| Escalated DA | `docs/governance/records/decisions/decision-20261119-issue26-qda-escalated.md`（SHA-256 `061357a6ce6fd84e657f9d92780b29023054b851973c017951d3f1653bb46f4c`）：CL-RTE-2，R-26-4～R-26-7 |
| Spec | `derivation-spec-rte.md` 第 13 節 CL-RTE-1、CL-RTE-2（BASE `87808c2` 的內容） |
| 修正 commit | `e772d3fb955f5e2948b641f592e6d62c2c560bfe`（`e772d3f`）：只有 `src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`。本節在另外的 record-only commit |
| 兩個 decision record 的 SHA-256 | 以 `sha256sum` 重算，等於派工內容所列的前綴 |
| Binding（自我觀測） | agentId `a7e73a6bdba7423be`：(`claude-opus-5-5`, `high`) 162 則（含第一輪），集合只有一個元素。不是派工者的核對 |
| Bounded assignments | 沒有使用；沒有派工任何 subagent |

### 10.2 Finding 與要求的處理

| 項目 | 處理 | 測試（`tests/test_routes_coverage.py`） |
| --- | --- | --- |
| **R1-26-01**（H-2） | 已修正，依 CL-RTE-1。讀取呼叫者物件的每一個階段都經 `_read(reason, detail, 函式, ...)`：函式內拋出的 `CoverageError` 原樣傳出；其他任何 `Exception` 改為 `CoverageError(固定原因, 固定說明)`，而且這個新的錯誤是在 `except` 區塊之外拋出，所以 `__cause__` 與 `__context__` 都是 `None`。`BaseException` 中不屬於 `Exception` 的不攔截。各階段的原因：路線 `invalid_route`；`trip_ids` `invalid_trip_ids`；`tracks` 的型別、`in` 與 `[]` `invalid_tracks`；軌跡序列與點 `invalid_track` | 見 R-26-2 列 |
| **R-26-1** | 不限制點型別（`GeoPoint`、`TrackPoint`、只有 `lat`／`lon` 的物件照常使用）；不讀時間；不讀未列出的行程。另外把數值與 `trip_id` 以值讀取，使呼叫者的方法不會被執行：`float.__float__`、`int.__int__`、`str.__str__` 取得內建型別的副本後才比較、雜湊與查詢（數值或字串的子類別覆寫的 `__lt__`、`__hash__`、`__eq__`、`__str__` 等不會被呼叫）；`trip_id in tracks` 的結果以 `bool(...)` 在保護範圍內取得。路線的 leg 方向在訊息中使用模組自己的字串，不使用呼叫者物件。`share_pct` 的計數同樣以 `int.__int__` 取得內建整數。模組說明「所有失敗都是 `CoverageError`、訊息只有固定原因」維持並加上 CL-RTE-1 的說明（10.4） | `test_cl_rte_1_number_and_id_subclasses_are_read_by_value_without_running_their_methods`（所有比較、雜湊、轉換方法都會拋出的 float／int／str 子類別：結果與一般值相同；`share_pct(StrangeInt(3), StrangeInt(1000)) == 1`）；`test_cl_rte_1_plain_points_of_every_kind_still_work_and_unlisted_trips_stay_untouched`（三種點得到相同結果；未列出的行程是一被讀就失敗的物件）；既有的 `test_ac7_a_time_is_never_read`、`test_rs1_a_trip_not_in_trip_ids_is_never_looked_up_read_or_checked` 照舊通過 |
| **R-26-2** | 每一例斷言：類型是 `CoverageError`、`reason` 正確、`__cause__` 與 `__context__` 都是 `None`、`str(exc)`、`repr(exc)` 與 `traceback.format_exception(exc)` 全文都不含合成座標字串 `0.0123456` 與 `synthetic coordinate` | `test_cl_rte_1_a_caller_object_that_raises_becomes_a_coverage_error_without_its_values`，10 例：`lat_property`（R1 的重現：`lat` property 拋出含合成座標的 `ValueError`）、`lon_property`（`RuntimeError`）、`lat_property_with_a_missing_listed_track`（另一趟列出的行程沒有軌跡時仍是錯誤，不是 `null`，CL-RTE-1 第 3 項）、`tracks_getitem`、`tracks_contains`、`tracks_key_equality`（mapping 中的鍵的 `__eq__` 拋出）、`track_iteration`、`track_length`（`__len__` 拋出）、`trip_ids_iteration`、`route_point_property`（路線不在 CL-RTE-1 第 4 項的要求內，仍一併保護）；`test_cl_rte_1_only_exceptions_are_converted_not_other_base_exceptions`（`BaseException` 子類別原樣傳出） |
| **R-26-3** | 本節；C-26-4 改為「已依 CL-RTE-1 處置」（10.7） | — |
| **Q-DA-26-1** | **已依 CL-RTE-2 處置**（第一輪時尚無此項；R1 提出，DA 依 E-DA/D2 escalate，escalated DA 裁決） | 見 R-26-4～R-26-7 列 |
| **R-26-4**（算法不改） | `coverage.py` 的取樣、接近、片段、合計、取整都沒有修改；`SAMPLE_STEP_M`、`NEAR_M`、`MIN_RUN` 不變；沒有加入長度、點距、相位或方向的檢查。`git diff 87808c2..e772d3f -- src/moto_copilot/routes/coverage.py` 中 `# --- geometry` 以下的程式只有 `compute_ridden_share` 內讀取輸入的幾行改為經 `_read`；`_cumulative`、`_sample_leg`、`_NearIndex`、`_counted`、`share_pct` 的算式不變（`share_pct` 只多了取得內建整數的一行） | 既有的 AC(2)～AC(5) 測試不變並通過；10.3 的突變（f） |
| **R-26-5 (a)** | 測試檔新增條件核對的 helper：`near_full_scan`（以 `haversine_m` 對全部列出的軌跡點逐點計算，不經 `_NearIndex`、`_counted` 或 `compute_ridden_share`）；`condition_p`（每個 leg 正向與反轉後的取樣位置取自 `coverage._sample_leg`，核對點數相同且接近狀態互為鏡像）；`condition_d`（沿 leg 每不超過 10 m 一個位置〔含兩端〕，到最近的列出軌跡點 ≤ 45 m）；`condition_l`（leg 長度 ≥ 205 m：至少 3 個取樣點且不貼近 200 m）；`assert_d_and_l` | 用於 (b)、(d)、(e) |
| **R-26-5 (b)** | 反向測試的 7 個案例都先斷言 P，再斷言單向與它的反向 `RouteCoverage` 完全相同（原本只比較值）、來回路線的 n、N 是單向的兩倍且值相同；新增去程與回程幾何不同的來回路線（去程向東 3000.5 m；回程北 400 m、西 3000.5 m、南 400 m，共 3800.5 m），先斷言 P，再斷言它與它的反向 `RouteCoverage` 相同（N = 31 + 39） | `test_ac1_s42_a_reversed_route_gives_the_same_value`（7 例）；`test_ac1_s42_a_round_trip_with_different_legs_and_its_reverse_give_the_same_value` |
| **R-26-5 (c)**（U-1） | 4 種幾何：部分接近的單向路線（兩趟列出的行程）；R1 的 1250.5 m 路線（經 `get_route`）正向與反向各一次、軌跡 0～180 m；去回幾何不同的來回路線加兩趟列出的行程。變體：把每一趟列出的軌跡反過來；以種子 1、7、2026 打亂；交換 `trip_ids` 與 mapping 的順序；交換順序並反轉軌跡。每個變體先核對點的集合與原本相同，再斷言 `RouteCoverage` 完全相等 | `test_u1_reversing_or_reordering_the_listed_tracks_or_trip_ids_changes_nothing`（4 例） |
| **R-26-5 (d)** | 「相同」「平行 30 m」與兩個經 `get_route` 的測試中斷言 100 的部分，都先 `assert_d_and_l`。快照測試原本用快照自己的點（相鄰約 100 m），不滿足 (a) 的 D 核對（中點距最近的點約 50 m > 45 m），改用同一條折線每不超過 10 m 一個位置的合成軌跡，並在測試中斷言原本的點不滿足 D（理由見 10.5）。新增：同一組 D、L 成立的幾何在 3000.5、3037、3099 m 三個長度餘數下，軌跡在路線上（點距 50 m）與平行 30 m（點距 10 m）兩種，正向與反向都是 100 且 n = N；軌跡點距約 74.1 m（介於 50 與 80 m）的一例是 100 | `test_ac1_s42_a_route_equal_to_a_listed_track_is_100`、`test_ac1_s42_a_track_parallel_30_m_away_is_100`、`test_a_synthetic_target_gpx_round_trip_through_get_route`、`test_a_synthetic_route_snapshot_through_snapshot_mode`、`test_d_and_l_give_100_both_ways_at_several_length_remainders`（3 例）、`test_d_and_l_with_track_points_between_50_and_80_m_apart_give_100` |
| **R-26-5 (e)** | 名稱與 docstring 都寫明「在 CL-RTE-2 的適用條件之外；已知限制，不是保證」。(e1) 經 `get_route` 的 1250.5 m 單向路線（點距 ≤ 10 m）與它的反向、軌跡 0～180 m：斷言 P 不成立，正向 (23, 3, 13)、反向 (0, 0, 13)。(e2) 經 `get_route` 的三點路線（0、600、1250.5 m），軌跡是同樣三點：斷言 L 成立而 D 不成立，(0, 0, 13)。(e3) 直接建立的單向路線，軌跡與路線相同、點距 ≤ 10 m：150.5 m（斷言 L 不成立）(0, 0, 2)；200.5 m (100, 3, 3)。(e4) 一條以 10° 斜交、別處都不接近的軌跡：`n_counted ≥ 3`；同一交點改為垂直：(0, 0) | `test_outside_cl_rte_2_condition_p_the_reverse_of_a_route_can_differ`、`test_outside_cl_rte_2_condition_d_sparse_equal_points_give_0`、`test_outside_cl_rte_2_condition_l_a_leg_under_200_m_is_never_counted`、`test_outside_cl_rte_2_condition_x_a_road_crossing_at_10_degrees_can_be_counted` |
| **R-26-5 (f)** | 三種突變都被抓到（10.3） | — |
| **R-26-5 (g)** | 既有測試的修改都列在 10.5；斷言的對象與嚴格程度沒有放寬。沒有新增 xfail／skip | — |
| **R-26-6** | 模組說明加入「不分方向」的意思與四項已知限制（文字見 10.4）；`test_ac8_the_module_docstring_states_the_rs8_limits` 擴充為核對這些句子，並禁止「反向相同」「同一條路就是 100／不低於 95」的一般性說法；原有的斷言不變 | `test_ac8_the_module_docstring_states_the_rs8_limits` |
| **R-26-7** | 本節 | — |

### 10.3 突變檢查（self-verification；不是 audit）

腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte3\mutate2.py`（不在 repo；第一輪的 `mutate.py` 更新為修正後的程式碼片段，加入新的突變）。方式與第 6 節 E-6 相同：每種突變只替換一段恰出現一次的文字，執行 `tests/test_routes_coverage.py`，還原後以 SHA-256 確認 `coverage.py` 是 `7e19f5aa7e0cc2545437b2d5be362fee76b0f1588cd36486869de80dfd058d37`（`e772d3f` 的內容）。

| 類別 | 突變 | 結果 |
| --- | --- | --- |
| **CL-RTE-1（R-26-2 要求的兩種）** | 把轉換拿掉（原例外傳出）；改成 `raise CoverageError(...) from exc` | 都被抓到 |
| CL-RTE-1（其他） | 在 `except` 區塊內 `raise`（`__context__` 被設定）；改為攔截 `BaseException`；`float(value)` 取代 `float.__float__`；直接比較呼叫者的 float；`int(value)` 取代 `int.__int__`；`str(trip_id)` 取代 `str.__str__`；`trip_id` 保留呼叫者的物件；`share_pct` 不取內建整數 | 都被抓到 |
| **CL-RTE-2（R-26-5 (f) 要求的三種）** | 對軌跡插值（每一步插入 20 點）；取樣改從 leg 的終點起算；取樣改為置中（起點平移長度餘數的一半） | 都被抓到 |
| RS-6（AC(2) 的三種與其他） | `round(100 * n / N)`；無條件進位；拿掉至少 1；拿掉 n = 0 的分支；拿掉計數檢查；允許 `bool` 計數 | 都被抓到 |
| RS-3～RS-5、RS-1、RS-2、輸入檢查、訊息、格子、結果、依賴 | 第 6 節 E-6 的同類突變（依修正後的程式碼片段更新），另加整數座標的範圍、`trip_id` 型別 | 除下列等價突變外都被抓到 |
| 等價（未抓到） | `int(100 * n / N)`；`bisect_right` → `bisect_left`；拿掉 `isfinite`；拿掉缺少 `lat`／`lon` 的檢查（理由同第 6 節 E-6） | 等價 |
| 等價（未抓到，新） | 拿掉 `isinstance(route, AdoptedRoute)`：其他物件在讀取 `trip_type` 時拋出 `AttributeError`，經 CL-RTE-1 的轉換得到同一個 `invalid_route`。拿掉 `trip_id` 的型別檢查：非字串在 `str.__str__` 拋出 `TypeError`，經轉換得到同一個 `invalid_trip_ids`。兩者只有固定說明的文字不同 | 等價 |

合計 74 種，68 種被抓到，6 種是上面說明的等價突變（其中 `rs2_no_duplicate_check` 在第一次執行時因程式碼片段改名而沒有套用，修正片段後單獨執行，被抓到）。第一輪的 `leg 數目檢查改成 < 1` 在修正後被抓到（`legs` 先轉成 list，數目不符時 `zip` 不再涵蓋）。

### 10.4 R-26-6 與 CL-RTE-1 的模組說明（`coverage.py`，最後的文字）

```text
"Without regard to direction" means: whether a sample is near does not use the direction of travel
of a trip or of the route, the order of the points or their time. Reversing or reordering the
points of a listed track does not change the result.

Known limits of the algorithm (SPEC-RTE CL-RTE-2). They follow from RS-3 to RS-5 and are not
defects; the value can differ from what a reader might expect in these cases:

- Sampling starts at the first point of each leg. The same polyline ridden the other way is
  sampled at other positions, so its value can differ.
- Only track points are compared, not the lines between them. Where track points are more than
  about 100 m apart (a recording gap, a sparse recording), the same road is under-counted, down to 0.
- A leg shorter than 200 m has fewer than 3 samples and is never counted.
- A road that crosses the route at a small angle can be counted.

Every failure raises `CoverageError` before anything is returned; there is no partial result.
An exception raised by an object the caller supplied (`trip_ids`, `tracks`, a track, a track
point, the route) while it is read or checked is replaced by a `CoverageError` with a fixed
reason (CL-RTE-1); the original exception is not chained (`__cause__` and `__context__` are
`None`). Exceptions that are not `Exception` subclasses (for example `KeyboardInterrupt`) pass.
```

RS-8 的段落（同一條路、所有道路、100 m／50 m／3 點是 MVP 設定且沒有以真實資料核對、只用來告知）原文不變。

### 10.5 既有測試的修改與理由（R-26-5 (g)）

| 測試 | 修改 | 理由 |
| --- | --- | --- |
| `test_ac1_s42_a_route_equal_to_a_listed_track_is_100` | 斷言前先 `assert_d_and_l`；加上單向反向的 `RouteCoverage` 相同 | R-26-5 (d)；原有斷言不變 |
| `test_ac1_s42_a_track_parallel_30_m_away_is_100` | 改為對 ±30 m 迴圈，各自先 `assert_d_and_l`；−30 m 原本只斷言 100，現在也斷言 n = N = 31；加上反向相同 | R-26-5 (d)；變得更嚴格 |
| `test_ac1_s42_a_reversed_route_gives_the_same_value` | 先斷言 P；比較由值改為整個 `RouteCoverage`；來回路線斷言 n、N 是兩倍 | R-26-5 (b)；變得更嚴格 |
| `test_a_synthetic_target_gpx_round_trip_through_get_route` | 斷言 100 前先 `assert_d_and_l` | R-26-5 (d) |
| `test_a_synthetic_route_snapshot_through_snapshot_mode` | 軌跡由快照自己的點（相鄰約 100 m）改為同一條折線每不超過 10 m 一個位置；斷言原本的點不滿足 D；斷言 100 之外加上 n = N | R-26-5 (d)：原本的軌跡不滿足 (a) 的 D 核對（中點距最近的點約 50 m），依 (d)「既有的軌跡不滿足 (a) 的核對時，改用滿足的合成軌跡」 |
| `test_ac8_the_module_docstring_states_the_rs8_limits` | 加入 R-26-6 的句子與禁止的一般性說法 | R-26-6；原有斷言不變 |

其餘既有測試沒有修改。`git diff -U0 d187b06 e772d3f -- tests/test_routes_coverage.py` 中被刪除的行只有上表各測試中被改寫的斷言與軌跡。

### 10.6 E-2 的更正（第 6 節 AC(1) 的三列）

第 6 節 E-2 中 AC(1) 的「相同 → 100」「平行 30 m → 100」「反向後得到相同的值」三列寫成沒有條件的 PASS，超出證據（R1 第 3 節）。依 CL-RTE-2 更正為：

| AC(1) 的句子 | 依 CL-RTE-2 的讀法 | 核對條件的測試 | 結果 |
| --- | --- | --- | --- |
| 相同時是 100 | 每個 leg 都滿足 D 與 L 時是 100，正向與反向都是；點完全相同本身不足以得到 100 | `test_ac1_s42_a_route_equal_to_a_listed_track_is_100`、`test_d_and_l_give_100_both_ways_at_several_length_remainders`、`test_d_and_l_with_track_points_between_50_and_80_m_apart_give_100`、兩個經 `get_route` 的測試；條件之外：`test_outside_cl_rte_2_condition_d_sparse_equal_points_give_0`、`test_outside_cl_rte_2_condition_l_a_leg_under_200_m_is_never_counted` | 在 D、L 之內 PASS |
| 平行 30 m 時是 100 | 同上（D、L） | `test_ac1_s42_a_track_parallel_30_m_away_is_100`、`test_d_and_l_give_100_both_ways_at_several_length_remainders` | 在 D、L 之內 PASS |
| 反向後得到相同的值 | P 成立時 n、N 與值都相同 | `test_ac1_s42_a_reversed_route_gives_the_same_value`（7 例）、`test_ac1_s42_a_round_trip_with_different_legs_and_its_reverse_give_the_same_value`；條件之外：`test_outside_cl_rte_2_condition_p_the_reverse_of_a_route_can_differ` | 在 P 之內 PASS |
| 完全不相交時是 0 | Z | `test_ac1_s42_a_route_apart_from_every_track_is_0`（不變） | PASS |
| 只在一個路口垂直相交時是 0 | X；斜交可以被計入 | `test_ac1_s42_a_track_crossing_the_route_at_one_junction_is_0`（不變）；條件之外：`test_outside_cl_rte_2_condition_x_a_road_crossing_at_10_degrees_can_be_counted` | 在 X 之內 PASS |
| 「不分方向」（U-1） | 對所有輸入成立 | `test_u1_reversing_or_reordering_the_listed_tracks_or_trip_ids_changes_nothing`（4 例） | PASS |

其他 AC（(1) 的 96% 與未列出的行程、(2)～(8)）的對照不變。本 worklog 沒有任何一句把反向相同或「相同是 100」寫成 `ridden_share_pct` 的一般性質；所有數字都是合成資料上的測試結果。

### 10.7 Concerns 的狀態

| # | 狀態 |
| --- | --- |
| C-26-1、C-26-2、C-26-3 | R1 判為契約內（R1 record 第 8 節）；維持 |
| C-26-4 | **已依 CL-RTE-1 處置**（R1-26-01 的修正，10.2） |
| C-26-5 | 維持（NOT VERIFIED，NV-RTE-2） |
| C-26-6（新） | CL-RTE-1 第 4 項沒有要求保護 `AdoptedRoute`；本修正同樣以 `invalid_route` 轉換讀取路線時的例外。方向是 fail closed，對 `get_route` 的回傳沒有影響。Owner：Reviewer（R2）判斷是否在範圍內 |
| C-26-7（新） | 讀取階段以外（取樣、格子、計數）的程式只處理內建的 float 與 int，不攔截例外；那裡若有程式錯誤會原樣拋出，不會被當成輸入錯誤。這是刻意的：CL-RTE-1 只涵蓋呼叫者物件拋出的例外。Owner：Reviewer（R2） |

### 10.8 E-1 pytest（`e772d3f` 的工作目錄內容，commit 前執行；commit 只是把這兩個檔案原樣提交）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 14%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 47%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................................ [ 99%]
.....................                                                    [100%]
4053 passed in 223.76s (0:03:43)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_coverage.py` 沒有結果）。新測試檔單獨執行：`165 passed`（56 個測試函式）。第一輪是 4027；4027 + 26 = 4053。

### 10.9 E-5、E-6（修正後）

- `git diff --stat 87808c2..e772d3f`：

```text
 src/moto_copilot/routes/coverage.py | 121 ++++++++---
 tests/test_routes_coverage.py       | 408 ++++++++++++++++++++++++++++++++++--
 2 files changed, 491 insertions(+), 38 deletions(-)
```

  `routes/__init__.py` 沒有修改。
- `git diff --name-only 87808c2..e772d3f -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/__init__.py experiments DESIGN.md README.md docs prototype` 沒有輸出；`git diff --name-only --diff-filter=MD 817f155..e772d3f -- tests` 只有本 Ticket 的 `tests/test_routes_coverage.py`。FM-6 程式指紋範圍、`experiments/e1_lite/`（AP-8）不受影響。
- `git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果。
- **H-2**：新的測試資料全部以公式產生（`at`、`xs`、`ys`、斜交線 `1500 + t·cos10°`、`t·sin10°`）；合成座標字串 `0.0123456` 只出現在拋出的例外中，用來證明它不會傳出；行程代號只有 `fake-*`。R1-26-01 的路徑已修正，並以 10 種呼叫者物件的失敗與突變證明。
- **H-3**：模組說明、測試說明與本 worklog 沒有把反向相同或「同一條路就是 100（或不低於 95）」寫成一般性質；條件之外的測試都標明是已知限制、不是保證；100 m、50 m、3 點仍描述為沒有以真實資料核對的 MVP 設定；沒有 P90、百分位數、Google Maps 的陳述；沒有執行或宣稱任何 E1 Lite、E2 的結果。
- 中途發現並處理：以 Python `write_text` 改寫兩個檔案時被轉成 CRLF，已在 commit 前改回 LF（兩個檔案在 `e772d3f` 都沒有 CR）。

### 10.10 Audit status 與 remaining work

- R2 尚未進行；由 Orchestrator 依 Bindings 第 3.7 節、治理 §4.4 派工，pack 依 CL-RTE-2 第 4 節末與第 10 節。本節的 self-verification 不是 audit。
- 真實路線與真實配速行程上的表現、真實軌跡的點距（NV-RTE-2）：NOT VERIFIED（required authority：acceptor，RB-7）。
- 沒有需要 acceptor 或 Design Authority 才能繼續的事項。

## 11. Cycle 2 rework（Final Adjudication 授權；2026-11-19）

本節記錄 cycle 2 的 rework；第 1～10 節保留原文。**與本節衝突的陳述以本節為準**（11.6 列出被更正的句子）。本節不是結案宣告；cycle 2 從 R1 開始的 audit 由 Orchestrator 依 ruling 第 3.3、3.4 節派工。

### 11.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| 派工 | 同一 Executor（agentId `a7e73a6bdba7423be`）以 SendMessage 續派；BASE `acf6475`（含 FA ruling） |
| R2 | `docs/governance/records/audit/issue-26-c1-r2.md`（Codex，`Verdict: BLOCKING`）：R1-26-01 NOT RESOLVED——殘餘 (A)（`_guarded` 依型別原樣放行呼叫者拋出的 `CoverageError`）與 (B)（`share_pct` 在複製前的 `isinstance(value, bool)`） |
| Alternate | `docs/governance/records/audit/issue-26-c1-alt.md` 第 3 節：(A) 成立、High／blocking、implementation defect；(B) 事實成立，改判 Low；CL-RTE-2／R-26-4～R-26-7 已滿足 |
| FA ruling | `docs/governance/records/decisions/ruling-20261119-issue26-c1.md`：R1-26-01 的 targeted rework，授權 cycle 2；(B) 在同一次 rework 處理；封閉清單 `coverage.py`、`tests/test_routes_coverage.py`、本 worklog；`routes/__init__.py` 不修改 |
| Rework commit | `9edea76249fc5e74bcbbfa38bf1ee8fe06ec6105（`9edea76`）`（只有 `src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`）。本節在另外的 record-only commit |
| Binding（自我觀測） | agentId `a7e73a6bdba7423be`：(`claude-opus-5-5`, `high`) 218 則（含前兩次），集合只有一個元素。不是派工者的核對 |
| Bounded assignments | 沒有使用；沒有派工任何 subagent |
| 分支 (b) 的條件 | 不成立：修正只改封閉清單內的兩個程式檔；沒有限制點型別、改變公開匯出或函式簽名、修改 RS-1～RS-8 或本模組自己的驗證錯誤；(B) 在 ruling 第 3.2 節的限制內處理。沒有 Q-DA-26-2 |

### 11.2 (A) 的修正（ruling 第 3.3 節結果 1、2、4、5）

**根本原因。** `e772d3f` 的 `_guarded` 在同一個 `try` 內執行呼叫者物件的協定與本模組自己的驗證，因此只能以例外的型別（`CoverageError`）區分兩者，而型別是呼叫者也能產生的。

**做法（契約內 HOW）。** 把兩者分開：

- `_call(reason, detail, reader, *args)` 執行一個 **reader**；reader 只執行呼叫者物件的協定並回傳內建型別的值，**永遠不拋出本模組的錯誤**。所以 `_call` 捕捉到的每一個 `Exception` 都來自呼叫者的程式，不論型別（`CoverageError`、其子類別、帶 chain 的都一樣），一律以 `CoverageError(該階段的固定原因, 固定說明)` 取代；捕捉到的例外不被保留（型別、reason、訊息、屬性、chain 都不帶出），新的錯誤在 `except` 區塊結束後才拋出，所以 `__cause__` 與 `__context__` 都是 `None`。只捕捉 `Exception`；`BaseException` 中不屬於 `Exception` 的照常傳出。`_call` 沒有任何依型別或屬性判斷來源的分支。
- Readers：`_plain_route`（`isinstance(route, AdoptedRoute)`、`trip_type`、`legs` 與每個 leg 的型別、`direction`、`points`）、`_plain_trip_ids`（容器型別、`list(...)`、每個元素的型別與 `str.__str__` 副本）、`isinstance(tracks, Mapping)`、`_lookup`（`bool(trip_id in tracks)` 與 `tracks[trip_id]`）、`_plain_sequence`（序列型別與 `list(...)`）、`_plain_point`（`getattr` 取 `lat`／`lon` 與 `_plain_number`）、`_plain_number`（型別判斷與 `float.__float__`／`int.__int__` 副本）、`_plain_count`（`share_pct` 用，見 11.3）。
- 本模組自己的驗證（`_coordinate`、`_points`、`_route_legs`、`_trip_ids`、`compute_ridden_share` 中的 `raise CoverageError`）只處理 reader 回傳的內建值，都在 `_call` 之外，reason 與訊息不變。
- 各階段的固定原因與 cycle 1 對一般例外的轉換相同：路線 `invalid_route`（「the route could not be read」）；`trip_ids` `invalid_trip_ids`；`tracks` 的型別與 `in`／`[]` `invalid_tracks`；列出行程的軌跡序列與點 `invalid_track`。
- 不限制點型別；不讀時間；未列出的行程永不查詢、讀取或檢查；`_cumulative`、`_sample_leg`、`_NearIndex`、`_counted`、三個常數、`LEG_DIRECTIONS`、`CoverageError`、`RouteCoverage` 的 AST 與 `e772d3f` 相同（以 `ast.dump` 逐一比較，全部 `True`）；`share_pct` 的 RS-6 算式（`return max(1, 100 * n // total)` 與 n = 0 的分支、範圍檢查）不變；`routes/__init__.py` 沒有修改。
- 模組說明的 CL-RTE-1 段改為與行為相符：呼叫者的物件（含 `share_pct` 的計數）拋出的例外「不論型別」都被取代，`CoverageError` 或其子類別也一樣，reason 一律是本模組的，訊息不含值。R-26-1 要求保留的「Every failure raises `CoverageError` before anything is returned」照舊。

**ruling 第 3.3 節結果 5（其他同類路徑）。** 修正時另外找到並一併處理的路徑，都在 11.4 的測試中：`isinstance(route, AdoptedRoute)` 與 `isinstance(tracks, Mapping)`、`isinstance(trip_ids, ...)`、`isinstance(track, Sequence)` 會讀取呼叫者物件的 `__class__`；座標值的 `isinstance(value, bool)` 同樣（`float` 子類別覆寫 `__class__`）；`AdoptedRoute` 子類別的屬性（`legs`）讀取。這些在 `e772d3f` 中是在 `_guarded` 之內（被轉換，但同樣受 (A) 影響）；現在都經由 reader 與 `_call`。

### 11.3 (B) 的修正（ruling 第 3.2 節、第 3.3 節結果 3）

`share_pct` 的每一個計數經 `_call(invalid_counts, "the counts could not be read", _plain_count, value)`：`_plain_count` 在保護範圍內判斷 `bool`、`int` 並取 `int.__int__` 副本，回傳 (kind, 值)；之後的 `invalid_counts`（「the counts must be integers」「the counts need 0 <= n <= N and N >= 1」）與 RS-6 都在 `_call` 之外、只處理內建整數。內建整數與 `int` 子類別（`StrangeInt`）的結果不變，`bool`、`float`、字串仍被拒；函式簽名與匯出不變。

### 11.4 新增的測試（`tests/test_routes_coverage.py`；既有測試沒有修改，diff 只有新增）

| Ruling 的 closure 證據 | 測試 | 內容 |
| --- | --- | --- |
| 第 1 項（(A) 的 regression） | `test_cycle2_any_exception_from_caller_code_becomes_a_clean_coverage_error` | 18 個入口 × 6 種例外 = 108 例。入口：`route_class`（`isinstance` 讀 `__class__`）、`route_attribute`（`AdoptedRoute` 子類別的 `legs`）、`trip_ids_class`、`tracks_class`、`track_class`、`coordinate_class`（`float` 子類別的 `__class__`）、`lat`、`lon`、`track_iteration`、`track_len`（`Sequence` 的 `__len__`）、`track_list_len`（`list` 子類別的 `__len__`）、`trip_ids_iteration`、`trip_ids_len`、`tracks_contains`、`tracks_getitem`、`tracks_key_equality`（mapping 鍵的 `__eq__`）、`route_point`、`missing_listed_track_and_bad_point`。例外：`value_error`（一般例外的對照）、(i) `caller_reason`（呼叫者自訂 reason、detail 含合成值的 `CoverageError`）、(ii) `module_reason`（本模組的 `invalid_track`、detail 含合成值）、(iii) `chained_cause`（固定 detail、`raise … from exc`，`exc` 含合成值）、(iv) `implicit_context`（同上但只有隱含的 `__context__`）、(v) `subclass_attribute`（`CoverageError` 的子類別，屬性存放合成值）。每一例以 `assert_clean_coverage_error` 斷言：`type(e) is CoverageError`；reason 是該階段的固定原因；`__cause__`、`__context__` 都是 `None`；`str`、`repr`、`traceback.format_exception` 全文、`repr(vars(e))`、`repr(e.args)` 都不含合成字串、`synthetic coordinate` 與 `caller_reason`；`vars(e)` 只有 `reason` |
| 第 1 項（reason 不取自呼叫者） | `test_cycle2_the_reason_does_not_depend_on_what_the_caller_raised` | 每個入口在 6 種例外下得到的 (reason, 訊息) 完全相同 |
| 第 2 項（(B) 的 regression） | `test_cycle2_share_pct_turns_a_count_that_raises_into_a_clean_invalid_counts` | `__class__` property 會拋出的 `int` 子類別與非 `int` 物件 × 兩個引數位置 × 6 種例外 = 24 例，同樣以 `assert_clean_coverage_error` 斷言 reason `invalid_counts` |
| 第 2 項（對照） | `test_cycle2_share_pct_still_takes_ints_and_int_subclasses_and_refuses_bools` | 內建整數與 `StrangeInt` 的結果不變（3／1000 → 1、949／1000 → 94、0／7 → 0）；`bool`（兩個位置）、`float`、字串仍是 `invalid_counts`，型別恰為 `CoverageError` |
| 第 3 項（本模組自己的驗證錯誤不變） | `test_cycle2_the_modules_own_validation_errors_keep_their_reasons_and_messages` | `ERROR_CASES` 的 43 例：型別恰為 `CoverageError`、reason 不變、兩個 chain 欄位為 `None`；13 種代表性訊息逐字核對 |
| 第 3 項（`BaseException`） | `test_cycle2_base_exceptions_from_caller_code_still_pass_through` | `share_pct` 的計數與軌跡點的 `lat` 拋出不屬於 `Exception` 的例外時原樣傳出 |
| 第 3 項（既有行為） | 既有的 `CALLER_FAILURES` 十例、`ERROR_CASES`、`test_cl_rte_1_*`（三種點、時間不讀、未列出的行程不碰觸、數值與 id 子類別）、AC(1)～AC(8)、R-26-5 的全部測試 | 都不變並通過 |

**對舊程式的反證。** 把 `coverage.py` 暫時換成 `e772d3f` 的版本執行 `-k cycle2`（當時的 ENTRIES 是 12 個）：`85 failed, 15 passed`（通過的是 12 例一般 `ValueError` 與 3 個對照）；之後還原並以 SHA-256 核對。

### 11.5 突變檢查（self-verification；不是 audit）

腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte3\mutate3.py`（不在 repo；由 `mutate2.py` 依修正後的程式碼片段更新，加入新的突變）。方式同 10.3：每種突變只替換一段恰出現一次的文字，執行 `tests/test_routes_coverage.py`，還原後以 SHA-256 確認 `coverage.py` 是 `3c0fbd7cbc505ebb97bcf3277d5ec45a98ec2c3a7e77dc1e41106bb5c2d3eac8`。

| 類別 | 突變 | 結果 |
| --- | --- | --- |
| **Ruling 第 4 項要求的三種** | 依型別原樣放行 `CoverageError`（`except CoverageError: raise`；另一種寫法完全照 cycle 1：捕捉後回傳再拋出）；向外的錯誤保留呼叫者例外的 reason；`share_pct` 的型別檢查回到 `_call` 之外 | 都被抓到 |
| R-26-2 的兩種 | 拿掉轉換（`_call` 直接回傳 reader 的結果）；`raise CoverageError(...) from exc` | 都被抓到 |
| R-26-5 (f) 的三種 | 對軌跡插值；取樣從 leg 的終點起算；取樣置中 | 都被抓到 |
| CL-RTE-1（其他） | 在 `except` 內 `raise`；攔截 `BaseException`；保留呼叫者例外的訊息作為 detail；route、`trip_ids`、mapping 型別檢查、查詢、序列、點的 reader 各自移出 `_call`（6 種）；軌跡的階段 reason 用錯；`float(value)`、`int(value)`（座標與計數各一）、`str(value)` 取代內建方法；直接回傳呼叫者的 float；保留呼叫者的 `trip_id` 物件 | 都被抓到 |
| RS-6、RS-3～RS-5、RS-1、RS-2、輸入檢查、訊息、格子、結果、依賴 | 10.3 的同類突變，依修正後的程式碼片段更新 | 除下列兩種外都被抓到 |
| 等價（未抓到） | `int(100 * n / N)`；`bisect_right` → `bisect_left`（理由同第 6 節 E-6） | 等價 |

合計 86 種，84 種被抓到，2 種等價。第一次執行時 `cl1_route_unguarded` 與 `cl1_mapping_check_unguarded` 漏網（測試沒有從路線本身的屬性、`tracks` 的 `__class__` 拋出）；補上 `route_class`、`route_attribute`、`trip_ids_class`、`tracks_class`、`track_class`、`coordinate_class` 六個入口後都被抓到。10.3 中 4 種「等價」突變（拿掉 `isfinite`、拿掉缺少 `lat`／`lon` 的檢查、拿掉 `isinstance(route, AdoptedRoute)`、拿掉 `trip_id` 的型別檢查）在修正後的結構中被訊息核對測試抓到，不再是等價。

### 11.6 被更正的陳述（ruling 第 3.3 節 closure 證據第 7 項）

| 原處 | 原陳述 | 更正 |
| --- | --- | --- |
| §10.2 R1-26-01 列 | 「函式內拋出的 `CoverageError` 原樣傳出」與「已修正」 | 該設計使呼叫者拋出的 `CoverageError`（含 chain、子類別、本模組的 reason）原樣離開模組，R1-26-01 在 cycle 1 **沒有**修正（R2、Alternate、FA ruling）。Cycle 2 的修正見 11.2；是否已解決由 cycle 2 的 Reviewer 判定，本 worklog 不宣告 |
| §10.2 R-26-1 列 | 「`share_pct` 的計數同樣以 `int.__int__` 取得內建整數」（隱含：不執行呼叫者的方法） | 在 cycle 1 不成立：`isinstance(value, bool)` 在複製前讀取呼叫者的 `__class__`，其例外原樣傳出（殘餘 (B)）。Cycle 2 的修正見 11.3 |
| §10.7 C-26-4 | 「已依 CL-RTE-1 處置」 | 改為：依 CL-RTE-1 的處置在 cycle 1 不完整（殘餘 (A)、(B)）；cycle 2 依 FA ruling 修正，處置是否完成由 cycle 2 的 Reviewer 判定 |
| §10.9 H-2 | 「R1-26-01 的路徑已修正，並以 10 種呼叫者物件的失敗與突變證明」 | 只證明了一般例外型別的轉換；呼叫者拋出的 `CoverageError` 類例外沒有被涵蓋，H-2 的訊息保護在 cycle 1 不成立。Cycle 2 的 H-2 self-verification 見 11.8 |
| 模組說明（`e772d3f`） | 「An exception raised by an object the caller supplied … is replaced by a `CoverageError` with a fixed reason」 | 在 `e772d3f` 對呼叫者拋出的 `CoverageError` 不成立；cycle 2 的說明改寫並補上「whatever its type」與 `share_pct` 的計數（11.2） |
| §10.7 C-26-7 | 讀取階段以外的程式錯誤原樣拋出 | 維持，但依 R2 的處置：它不豁免讀取階段（含 `share_pct` 複製前的讀取）；cycle 2 的讀取階段都在 `_call` 之內 |

### 11.7 E-1 pytest（`9edea76` 的工作目錄內容，commit 前執行；commit 只是把兩個檔案原樣提交）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  5%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 63%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 99%]
.............                                                            [100%]
4189 passed in 214.26s (0:03:34)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_coverage.py` 沒有結果）。新測試檔單獨執行：`301 passed`（62 個測試函式）。Cycle 1 是 4053；4053 + 136 = 4189。

### 11.8 E-2～E-7（cycle 2）

- **E-2**：R1-26-01（ruling-20261119-issue26-c1）的對照見 11.4；AC(1)～AC(8) 與 R-26-5 的對照不變（第 6 節 E-2、10.2、10.6）。
- **E-3**：新的合成資料：`SYNTHETIC = "0.0123456"` 只出現在呼叫者拋出的例外與屬性中，用來證明它不會傳出；路線、軌跡與點沿用 `GOOD_ROUTE`、`GOOD_TRACK`、`at(...)`；行程代號只有 `fake-*`。
- **E-4**：新測試沒有網路請求（模組的 autouse fixture 照舊；新測試不經 `get_route`）。
- **E-5**：

```text
 src/moto_copilot/routes/coverage.py | 218 ++++++++++++++++++++-----------
 tests/test_routes_coverage.py       | 252 ++++++++++++++++++++++++++++++++++++
 2 files changed, 394 insertions(+), 76 deletions(-)
```

  `git diff --name-only acf6475..9edea76 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/__init__.py experiments DESIGN.md README.md docs prototype` 沒有輸出；`git diff --name-only --diff-filter=MD 817f155..9edea76 -- tests` 沒有輸出（既有測試沒有修改；本 Ticket 的測試檔相對 `817f155` 是新增的）；`tests/test_routes_coverage.py` 的 diff 只有新增（0 行刪除）。`git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果。兩個程式檔都是 LF（`\r` 為 0 bytes）。
- **E-6 H-2**：讀取呼叫者物件的每一個操作都在 `_call` 之內，`_call` 不依型別、reason 或屬性判斷來源；108＋24 例的 regression 證明 `str`、`repr`、完整 traceback、實例屬性與 chain 都不帶出合成值；突變「恢復型別放行」「保留呼叫者的 reason」「保留呼叫者的訊息」「`share_pct` 不受保護」都被抓到。只用合成值；沒有證據顯示真實資料被開啟或外洩。
- **E-6 H-3**：本節的「修正」只陳述程式的改變與測試結果，R1-26-01 是否解決由 cycle 2 的 Reviewer 判定；沒有把反向相同或「同一條路就是 100」寫成一般性質；RS-8 與 CL-RTE-2 的模組說明文字沒有改動（只改了 CL-RTE-1 那一段）；沒有執行或宣稱 E1 Lite／E2 的結果。
- **E-7**：用語規則照舊；新增的說明與測試名稱沒有把門檻描述為已驗證。

### 11.9 Concerns

| # | 狀態 |
| --- | --- |
| C-26-6 | 路線同樣經 reader 與 `_call`（11.2）；R2 已判為修正範圍內 |
| C-26-7 | 見 11.6 |
| C-26-8（新） | `getattr(point, "lat", _MISSING)` 會吞掉 `AttributeError`（含其子類別，包括呼叫者定義的、同時繼承 `AttributeError` 的 `CoverageError` 子類別）：這時點被當成缺少 `lat`，得到本模組自己的 `invalid_point`「every track point needs lat and lon」，不帶出任何值。行為與 cycle 1 相同，屬 Python `getattr` 的語義。Owner：cycle 2 的 R1 判斷是否可接受 |
| C-26-9（新） | `Mapping.__contains__` 的預設實作把 `__getitem__` 的 `KeyError` 當成「不在其中」：呼叫者的 mapping 只實作 `__getitem__` 並對列出的鍵拋出 `KeyError`（或其子類別）時，該行程被當成沒有軌跡，結果是 `null`（RS-2），不是錯誤，也不帶出值。這是 Mapping 協定本身的語義，與 cycle 1 相同。Owner：cycle 2 的 R1 判斷是否可接受 |
| C-26-5 | 維持（NOT VERIFIED，NV-RTE-2） |

### 11.10 Audit status 與 remaining work

- Cycle 2 從 R1 開始（完整 audit）；由 Orchestrator 依 ruling 第 3.4 節的分支判定後派工。本節的 self-verification 不是 audit。
- 真實路線與真實配速行程上的表現（NV-RTE-2）：NOT VERIFIED（required authority：acceptor，RB-7）。
- 沒有需要 acceptor 或 Design Authority 才能繼續的事項。

## 12. Cycle 2 targeted correction（cycle 2 R1 之後；2026-11-20）

本節記錄 cycle 2 R1 之後的 targeted correction（仍在 `ruling-20261119-issue26-c1.md` 授權的 cycle 2 內）；第 1～11 節保留原文。**與本節衝突的陳述以本節為準**（12.6）。本節不是結案宣告；cycle 2 R2 由 Orchestrator 派工，R1-26-01 是否解決由 Reviewer 判定。

### 12.1 依據與 subject

| 項目 | 內容 |
| --- | --- |
| 派工 | 同一 Executor（agentId `a7e73a6bdba7423be`）以 SendMessage 續派；BASE `c619a9d` |
| Cycle 2 R1 | `docs/governance/records/audit/issue-26-c2-r1.md`（Codex，`Verdict: BLOCKING`）第 2 節：R1-26-01 仍未完整解決——§2.1（High，H-2）呼叫端正在處理例外時，新的 `CoverageError` 的 `__context__` 是那個帶值的外層例外；§2.2（Medium，blocking；即 C-26-8）`getattr(..., _MISSING)` 把 getter 拋出的 `AttributeError`（含 `CoverageError` 與 `AttributeError` 的雙重子類別）當成缺欄位，reason 變成 `invalid_point`；§2.3 required fix |
| DA | `docs/governance/records/decisions/decision-20261119-issue26-qda3.md`（SHA-256 `6511d59f4acfba67092996d032cd286d5878fbd51caafc89ffdba76452b44d73`，以 `sha256sum` 重算）與 `derivation-spec-rte.md` 第 13 節 CL-RTE-3：行為不改；R-26-8～R-26-10 |
| Correction commit | `dba8937fe4667010f34244df8e643fca85182a7c（`dba8937`）`（只有 `src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`）。本節在另外的 record-only commit |
| Binding（自我觀測） | agentId `a7e73a6bdba7423be`：(`claude-opus-5-5`, `high`) 261 則（含前三次），集合只有一個元素。不是派工者的核對 |
| Bounded assignments | 沒有使用；沒有派工任何 subagent |
| 範圍 | 封閉清單內；`routes/__init__.py` 沒有修改；沒有限制點型別、改變匯出或函式簽名、修改算法或本模組驗證錯誤的 reason 與訊息。不需要 DA（不是分支 (b)） |

### 12.2 §2.1 的修正：呼叫端正在處理例外時也沒有 chain

**原因。** `_call` 在自己的 `except` 結束後才拋出新的錯誤，只能避免連上它捕捉的例外；Python 在拋出時會把**當時正在處理的例外**設為 `__context__`。呼叫 `compute_ridden_share` 或 `share_pct` 的程式若正在自己的 `except` 裡，那個外層例外（可能帶值）就成為 `__context__`，完整 traceback 會印出它。本模組自己的驗證錯誤（`ERROR_CASES`）在這種情形下也一樣。

**做法。** 兩個公開函式各自成為一層薄的包裝：`compute_ridden_share` 呼叫 `_compute_ridden_share`、`share_pct` 呼叫 `_share_pct`（內部的 `_compute_ridden_share` 也改為呼叫 `_share_pct`）。包裝捕捉從內部出來的 `CoverageError`（這裡出來的 `CoverageError` 都是本模組自己建立的：呼叫者的任何例外都已在 `_call` 中被取代），以 `_detached` 把 `__cause__`、`__context__` 設為 `None`、`__suppress_context__` 設為 `False`，再在處理同一個物件的 `except` 區塊中重新拋出同一個物件——此時 Python 不會再設定 `__context__`（它只在新拋出的例外與正在處理的例外不同時設定）。所以不論呼叫端是否正在處理例外，向外的錯誤兩個 chain 欄位都是 `None`，完整 traceback 不含內外層的值；不是只隱藏 traceback 的顯示（`__suppress_context__` 為 `False`，`__context__` 本身是 `None`）。不屬於 `CoverageError` 的例外（`BaseException`、讀取階段之後的程式錯誤，C-26-7）不被包裝改變。

`_call` 本身仍在 `except` 結束後才拋出（第一層）；公開函式的 `_detached` 是第二層。兩層各有測試（12.4）。

### 12.3 §2.2 的修正：getter 拋出的 `AttributeError` 是讀取失敗

**原因。** `getattr(point, "lat", _MISSING)` 的預設值機制依例外的型別（`AttributeError`）判斷「沒有這個屬性」，而 getter 可以拋出 `AttributeError`。

**做法。** `_attribute(obj, name)`（reader，在 `_call` 之內）：先 `getattr(obj, name)`（沒有預設值）；若拋出任何 `Exception`，再以 `_absent(obj, name)` 依物件的**結構**判斷這個屬性是否根本不存在：`inspect.getattr_static(obj, name)` 找不到（不執行 descriptor、property 或 `__getattr__`），而且類別沒有 `__getattr__`，`__getattribute__` 是內建的（`types.WrapperDescriptorType`）。只有這時才回傳 `_MISSING`（本模組的 `invalid_point`「every … point needs lat and lon」）；否則原例外繼續傳給 `_call`，成為該階段的讀取失敗（軌跡 `invalid_track`、路線 `invalid_route`）。判斷不看例外的型別、reason 或屬性，所以 `AttributeError`、`AttrCoverage(CoverageError, AttributeError)`、一般 `ValueError` 在同一個讀取階段得到相同的 reason。

- 真正沒有 `lat`／`lon` 的點（tuple、dict、只有 `lon` 的物件、`object()`）照舊是 `invalid_point`，訊息不變（`ERROR_CASES` 的 `track_point_without_lat`、`track_dict_point` 不變）。
- 泛用點介面不變：`GeoPoint`、`TrackPoint`、只有 `lat`／`lon` 的物件、以 `__getattr__` 提供 `lat`／`lon` 的物件照常使用。
- 一般路徑（屬性存在）只多一次 `getattr`；`inspect.getattr_static` 只在讀取失敗時執行。

### 12.4 測試（`tests/test_routes_coverage.py`；既有測試沒有修改，diff 只有新增）

| 要求 | 測試 | 內容 |
| --- | --- | --- |
| §2.1：108 例的外層 `except` 對照 | `test_cycle2_inside_an_outer_except_a_caller_exception_still_becomes_a_clean_coverage_error` | 18 個入口 × 6 種例外（同 11.4），每一例在一個正在處理的外層 `ValueError`（帶第二個合成值 `0.0234567`）中呼叫。斷言 `assert_clean_coverage_error`（型別恰為 `CoverageError`、階段 reason、`__cause__`／`__context__` 為 `None`、`str`／`repr`／完整 traceback／`vars`／`args` 不含合成值）＋完整 traceback 不含外層的值、`outer synthetic`、`During handling`，`__suppress_context__` 為 `False`。一般呼叫的 108 例是既有的 `test_cycle2_any_exception_from_caller_code_becomes_a_clean_coverage_error` |
| §2.1：24 例的外層 `except` 對照 | `test_cycle2_inside_an_outer_except_share_pct_still_gives_a_clean_invalid_counts` | `share_pct` 的 2 種計數物件 × 2 個位置 × 6 種例外 |
| §2.1：本模組自己的錯誤 | `test_cycle2_inside_an_outer_except_the_modules_own_errors_have_no_chain` | `ERROR_CASES` 43 例在外層 `except` 中：reason 不變、沒有 chain、訊息與一般呼叫相同 |
| §2.1：其他對照 | `test_cycle2_inside_an_outer_except_counts_and_base_exceptions_behave_as_usual` | `share_pct(True, 10)` 在外層 `except` 中仍是乾淨的 `invalid_counts`；`BaseException` 照常傳出 |
| §2.1：第一層獨立有效 | `test_cycle2_the_inner_guard_alone_already_leaves_no_chain` | 直接呼叫 `_call`（不經公開函式的 `_detached`），6 種例外都得到乾淨、沒有 chain 的 `CoverageError` |
| §2.2：lat／lon、route／track 的 `AttributeError` 與雙重子類別 | `test_cycle2_an_attribute_error_from_a_getter_is_a_read_failure_of_the_stage` | {track, route} × {lat, lon} × {`AttributeError`, `AttrCoverage(CoverageError, AttributeError)`} × {一般, 外層 `except`} = 16 例：reason 是 `invalid_track`／`invalid_route`（與 `ValueError` 相同），乾淨、沒有 chain |
| §2.2：動態屬性 hook | `test_cycle2_a_dynamic_attribute_hook_that_raises_is_a_read_failure_not_a_missing_attribute` | `__getattr__` 拋出 `AttributeError`、Python 層的 `__getattribute__` 拋出 `AttrCoverage`，各在一般與外層 `except` 中：`invalid_track` |
| §2.2：真正缺欄位 | `test_cycle2_a_point_with_no_lat_or_lon_at_all_is_still_the_modules_invalid_point` | tuple、dict、只有 `lon`、`object()`，各在一般與外層 `except` 中：`invalid_point: every track point needs lat and lon` |
| §2.2：泛用點介面 | `test_cycle2_points_with_dynamic_attributes_still_work` | 以 `__getattr__` 提供 `lat`／`lon` 的點與一般點結果相同 |
| R-26-8 (a)、(b) | `test_r26_8_a_b_a_key_error_handled_inside_the_default_contains_is_no_track_so_null` | 繼承 `Mapping`、沒有覆寫 `__contains__`，`__getitem__` 拋出含合成值的 `KeyError`／`KeyCoverage(CoverageError, KeyError)`：結果是 `null`，與空 mapping 的缺鍵對照完全相同（`RouteCoverage(None, None, 11)`），沒有例外；一般與外層 `except` 各一次 |
| R-26-8 (c) | `test_r26_8_c_a_contains_that_raises_is_a_clean_tracks_read_error` | `__contains__` 拋出含合成值的 `ValueError`：`invalid_tracks`，乾淨、沒有 chain；一般與外層 `except` |
| R-26-8 (d) | `test_r26_8_d_a_key_error_after_in_said_true_is_a_clean_tracks_read_error_not_null` | `__contains__` 回傳 True、`__getitem__` 拋出 `KeyError`／`KeyCoverage`：`invalid_tracks`，不是 `null`；一般與外層 `except` |
| R-26-9 | `test_r26_9_the_docstring_says_only_that_membership_decides` | 模組說明寫明「Whether a listed trip has a track is decided by `trip_id in tracks`; an exception that the caller's mapping handles internally cannot be observed (CL-RTE-3)」；說明中沒有 `detect` 一字（不宣稱能偵測呼叫者內部吞掉的失敗） |
| 保留的行為 | 既有全部測試 | `BaseException` 不攔截、時間不讀、未列出的行程不碰觸、內建值對照、RS 算法、CL-RTE-2 的條件測試、cycle 2 的 108＋24 例都不變並通過 |

**對上一版程式的反證。** 把 `coverage.py` 暫時換成 `9edea76` 的版本執行本節的測試（`-k "outer or attribute or r26_8 or r26_9 or missing"`）：`200 failed, 42 passed`（通過的是行為本來就相同的 R-26-8 (a)(b)、真正缺欄位與動態屬性的一般呼叫等）；之後還原並以 SHA-256 核對。

### 12.5 突變檢查（self-verification；不是 audit）

腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte3\mutate4.py`（不在 repo；由 `mutate3.py` 更新）。方式同 10.3；還原後以 SHA-256 確認 `coverage.py` 是 `e417147a3c1b059386e6e9a99adcddf6c6b9ad23ba318dcafdb196d684a33a77`。

| 類別 | 突變 | 結果 |
| --- | --- | --- |
| §2.1 | `_detached` 什麼都不做；只清 `__cause__`；以 `__suppress_context__ = True` 代替清除 `__context__`（只隱藏顯示）；`compute_ridden_share` 不包裝；`share_pct` 不包裝；`raise _detached(error) from None` | 都被抓到 |
| §2.2 | `_attribute` 改回 `getattr(obj, name, _MISSING)`；`_absent` 永遠 True；`_absent` 永遠 False；改以 `isinstance(exc, AttributeError)` 判斷缺欄位；`_absent` 不看 `__getattr__`；不看 `__getattribute__`；不看靜態查找 | 都被抓到 |
| FA ruling 第 4 項要求的三種、R-26-2 的兩種、R-26-5 (f) 的三種 | 同 11.5 | 都被抓到（R-26-2 的「`raise … from exc`」「在 `except` 內 `raise`」在第一次執行時因第二層 `_detached` 而沒有在公開函式上顯現；加上直接測試 `_call` 的 `test_cycle2_the_inner_guard_alone_already_leaves_no_chain` 後都被抓到） |
| 其他（CL-RTE-1、RS-*、輸入檢查、訊息、格子、結果、依賴） | 同 11.5，依修正後的程式碼片段更新 | 除下列兩種外都被抓到 |
| 等價（未抓到） | `int(100 * n / N)`；`bisect_right` → `bisect_left`（理由同第 6 節 E-6） | 等價 |

合計 99 種，97 種被抓到，2 種等價（`cl1_int_methods_used` 的程式碼片段在第一次執行時因函式順序改變而沒有套用，修正片段後被抓到）。

### 12.6 被更正的陳述

| 原處 | 原陳述 | 更正 |
| --- | --- | --- |
| §11.2 | 新的錯誤「在 `except` 區塊結束後才拋出，所以 `__cause__` 與 `__context__` 都是 `None`」 | 只在呼叫端沒有正在處理例外時成立；呼叫端在自己的 `except` 中呼叫時，`__context__` 是外層例外（cycle 2 R1 §2.1）。修正見 12.2 |
| §11.2 | 「`_plain_point`（`getattr` 取 `lat`／`lon`）」把 getter 拋出的 `AttributeError` 當成缺欄位 | 依例外型別判斷，違反 ruling 第 3.3 節結果 1（cycle 2 R1 §2.2）。修正見 12.3 |
| §11.8 E-6 H-2 | 「讀取呼叫者物件的每一個操作都在 `_call` 之內……證明 `str`、`repr`、完整 traceback、實例屬性與 chain 都不帶出合成值」 | 只涵蓋呼叫端沒有正在處理例外的情形，而且 `AttributeError` 的分類不正確。見 12.8 |
| §11.9 C-26-8 | 「行為與 cycle 1 相同，屬 Python `getattr` 的語義」 | Cycle 2 R1 判為 blocking（§2.2），已依 12.3 修正 |
| §11.9 C-26-9 | 「Owner：cycle 2 的 R1 判斷是否可接受」 | **已裁決（CL-RTE-3）**，`decision-20261119-issue26-qda3.md`：`routes` 只對呼叫者協定向它呈現的結果與例外負責；`trip_id in tracks` 為 False 是 `null`，為 True 後 `tracks[trip_id]` 拋出的任何 `Exception` 是錯誤；行為不改；測試見 12.4 R-26-8 |
| 模組說明（`9edea76`） | 「The original exception is not chained (`__cause__` and `__context__` are `None`)」 | 補上呼叫端正在處理的例外也不會連上，以及「沒有 `lat`／`lon`」與讀取失敗的區分、CL-RTE-3 的一句（R-26-9）。RS-8、CL-RTE-2 的說明不變 |

### 12.7 E-1 pytest（`dba8937` 的工作目錄內容，commit 前執行；commit 只是把兩個檔案原樣提交）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 63%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 99%]
...................                                                      [100%]
4411 passed in 215.10s (0:03:35)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_coverage.py` 沒有結果）。新測試檔單獨執行：`523 passed`（75 個測試函式）。11.7 是 4189；4189 + 222 = 4411。

### 12.8 E-2～E-7（cycle 2 的最終 subject）

- **E-2**：R1-26-01（cycle 2 R1 §2.1、§2.2）與 R-26-8、R-26-9 的對照見 12.4；R-26-10 即本節。其他 AC 與要求的對照不變（第 6 節、10.2、10.6、11.4）。
- **E-3**：新的合成值 `AMBIENT = "0.0234567"`（外層例外）與 `SYNTHETIC = "0.0123456"`，只出現在呼叫者拋出的例外中；路線與軌跡沿用 `GOOD_ROUTE`、`GOOD_TRACK`、`at(...)`、`xs(...)`；行程代號只有 `fake-*`。
- **E-4**：新測試沒有網路請求，也不經 `get_route`。
- **E-5**：本次 correction 的 delta（`c619a9d..dba8937`）：

```text
 src/moto_copilot/routes/coverage.py |  78 ++++++++++-
 tests/test_routes_coverage.py       | 268 ++++++++++++++++++++++++++++++++++++
 2 files changed, 341 insertions(+), 5 deletions(-)
```

  Ticket BASE（`817f155`）到最終 subject（`dba8937`）的合併 stat（程式與測試；`--` 之後列出路徑）：

```text
 src/moto_copilot/routes/__init__.py |    5 +
 src/moto_copilot/routes/coverage.py |  475 ++++++++++
 tests/test_routes_coverage.py       | 1620 +++++++++++++++++++++++++++++++++++
 3 files changed, 2100 insertions(+)
```

  `git diff --name-only 817f155..dba8937 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py experiments DESIGN.md README.md docs/spec docs/ui prototype` 沒有輸出；`git diff --name-only --diff-filter=MD 817f155..dba8937 -- tests` 沒有輸出（既有測試沒有修改）；`routes/__init__.py` 相對 `817f155` 只有第一輪的 +5 行匯出，之後沒有修改。`git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果。兩個程式檔都是 LF（`\r` 為 0 bytes）。幾何定義、常數、`LEG_DIRECTIONS`、`CoverageError`、`RouteCoverage` 的 AST 與 `e772d3f` 相同（R-26-4）。
- **E-6 H-2**：呼叫者的物件拋出的任何 `Exception` 都在 `_call` 中被取代（不依型別、reason 或屬性），屬性是否存在依物件結構判斷（不依例外型別），向外的錯誤在呼叫端正在處理例外時也沒有 chain；108＋24 例的一般與外層 `except` 對照、16 例 `AttributeError`、4 例動態 hook、43 例本模組錯誤在外層 `except` 中都乾淨；突變（12.5）都被抓到。只用合成值；沒有證據顯示真實資料被開啟或外洩。
- **E-6 H-3**：本節只陳述程式的改變與測試結果，不宣告 R1-26-01 已解決；說明文字沒有宣稱 `routes` 能偵測呼叫者 mapping 內部吞掉的失敗（CL-RTE-3 第 4 項）；沒有把反向相同或「同一條路就是 100」寫成一般性質；沒有執行或宣稱 E1 Lite／E2 的結果。
- **E-7**：用語規則照舊。

### 12.9 Concerns

| # | 狀態 |
| --- | --- |
| C-26-8 | 已依 12.3 修正（cycle 2 R1 §2.2） |
| C-26-9 | **已裁決（CL-RTE-3）**，`decision-20261119-issue26-qda3.md`；測試見 12.4 R-26-8 |
| C-26-10（新） | `__slots__` 中宣告但沒有賦值的 `lat`：靜態查找找得到 slot descriptor，所以讀取失敗算是軌跡的讀取失敗（`invalid_track`），不是 `invalid_point`。依「結構上有沒有定義」的規則一致；不帶出值。Owner：cycle 2 R2 判斷是否可接受 |
| C-26-11（新） | 公開函式的 `_detached` 只處理 `CoverageError`；讀取階段之後的程式錯誤（C-26-7，處理內建型別）若在呼叫端正在處理例外時發生，仍會帶外層例外為 `__context__`。那不是呼叫者物件的例外，也不含本模組讀到的值；但它來自呼叫端自己的例外。Owner：cycle 2 R2 |
| C-26-5 | 維持（NOT VERIFIED，NV-RTE-2） |

### 12.10 Audit status 與 remaining work

- Cycle 2 R2 尚未進行；依 FA ruling 第 3.5 節，R1-26-01 的 root cause 在 cycle 2 R2 之後仍未解時不得以 rework 授權 cycle 3。本節的 self-verification 不是 audit。
- 真實路線與真實配速行程上的表現（NV-RTE-2）：NOT VERIFIED（required authority：acceptor，RB-7）。
- 沒有需要 acceptor 或 Design Authority 才能繼續的事項。

## 13. R-26-11 與 audit／裁決歷史（P8 紀錄，record-only；2026-11-20）

本節是 record-only 的更新（Bindings 第 7 節），沒有修改程式或測試；第 1～12 節保留原文，與本節衝突的陳述以本節為準。本節**不是結案宣告**：#26 的結案由 Orchestrator 依 orch-default §7 判定。派工：同一 Executor（agentId `a7e73a6bdba7423be`）以 SendMessage 續派，HEAD `11fc7f0`。

### 13.1 R-26-11（`decision-20261120-issue26-qda4.md`，CL-RTE-4）

- **(a) Q-DA-26-4：已裁決（CL-RTE-4）。** `docs/governance/records/decisions/decision-20261120-issue26-qda4.md`（SHA-256 `09e76fe11affe49a4b5b0c1864c0690a965f2e6298d7363dd7fbaa52c6a471e6`，以 `sha256sum` 重算）與 `derivation-spec-rte.md` 第 13 節 CL-RTE-4：CL-RTE-1 的「固定原因」是不取自、也不隨呼叫者例外任何性質改變的模組常數，不規定 reason 代碼的分類；`invalid_point` 合乎 CL-RTE-1。程式與測試不需要修改，不授權新的 cycle。
- **(b) Alternate N-1 的限制（記載）。** `_attribute` 在 getter 拋出例外**之後**才以 `_absent` 看物件的靜態結構。getter 在拋出前改變了自身類別的結構，或點是在 C 層轉送屬性讀取的代理物件（例如 `weakref.proxy`）時，讀取之後的結構上找不到該屬性，getter 的失敗由本模組自己的驗證回報為 `invalid_point`（「every … point needs lat and lon」），而不是軌跡或路線的讀取失敗。這時向外的錯誤仍是型別恰為 `CoverageError`、固定原因、不含值、`__cause__` 與 `__context__` 都是 `None` 的錯誤（cycle 2 Alternate `audit/issue-26-c2-alt.md` 第 3.3 節）。Severity：Low／non-blocking（Alternate）。
- **(c) §12.3、§12.8 的更正。** §12.3「否則原例外繼續傳給 `_call`」所隱含的完整性，以及 §12.8 E-6 H-2「呼叫者的物件拋出的任何 `Exception` 都在 `_call` 中被取代」都不精確。更正為：**呼叫者的物件拋出的 `Exception`，或者在 `_call` 中被取代，或者在 `_attribute` 中被捨棄後由本模組自己的驗證報錯；兩種情形向外都是固定原因、不含值、沒有 chain 的 `CoverageError`。** 模組說明 `coverage.py` 第 53～55 行的一句依 CL-RTE-4 第 3 項讀（「defines」指讀取失敗之後以靜態查找在點或其類別上找得到，或類別有動態屬性 hook），不要求改寫（TI-RTE-26-1，可選）。

### 13.2 Audit 與裁決歷史

| 順序 | 紀錄 | 結果 |
| --- | --- | --- |
| Cycle 1 實作 | `516a0f4`（worklog `d187b06`） | RTE-3 首次實作 |
| Cycle 1 R1 | `audit/issue-26-c1-r1.md`（Codex） | `Verdict: BLOCKING`：R1-26-01（High，H-2：軌跡點 getter 的例外原樣傳出）；Q-DA-26-1（S42 與 RS-3～RS-5）交 DA |
| DA | `decisions/decision-20261119-issue26-qda.md` | CL-RTE-1（呼叫者物件的例外一律轉為固定原因、不含值、沒有 chain 的錯誤；R-26-1～R-26-3）；Q-DA-26-1 依 E-DA/D2 escalate |
| Escalated DA | `decisions/decision-20261119-issue26-qda-escalated.md` | CL-RTE-2（S42／AC(1) 是有適用條件的驗收案例，算法不改；R-26-4～R-26-7） |
| Cycle 1 correction | `e772d3f`（worklog §10，`14c3998`） | CL-RTE-1、CL-RTE-2 的修正 |
| Cycle 1 R2 | `audit/issue-26-c1-r2.md`（Codex） | `Verdict: BLOCKING`：R1-26-01 NOT RESOLVED（殘餘 (A)：依型別放行呼叫者的 `CoverageError`；(B)：`share_pct` 複製前的型別檢查） |
| Cycle 1 Alternate | `audit/issue-26-c1-alt.md` | `VERDICT: UNRESOLVED (R1-26-01)`：(A) High／blocking；(B) 改判 Low；CL-RTE-2 已滿足 |
| Final Adjudication | `decisions/ruling-20261119-issue26-c1.md` | R1-26-01 的 targeted rework，授權 cycle 2（自 R1 起）；(B) 一併處理；progress limit（第 3.5 節） |
| Cycle 2 rework | `9edea76`（worklog §11，`aa3f43c`） | reader／`_call` 的分離；`share_pct` 的計數受保護 |
| Cycle 2 R1 | `audit/issue-26-c2-r1.md`（Codex） | `Verdict: BLOCKING`：§2.1（呼叫端正在處理例外時的帶值 `__context__`）、§2.2（`getattr` 預設值依 `AttributeError` 判斷缺欄位）；Q-DA-26-3（C-26-9）交 DA |
| DA | `decisions/decision-20261119-issue26-qda3.md` | CL-RTE-3（`trip_id in tracks` 的結果為準；行為不改；R-26-8～R-26-10） |
| Cycle 2 correction | `dba8937`（worklog §12，`994ff19`） | 公開函式的 `_detached`；以結構判斷缺屬性的 `_attribute`；R-26-8 的測試 |
| Cycle 2 R2 | `audit/issue-26-c2-r2.md`（Codex） | `Verdict: BLOCKING`：§2.1 RESOLVED；§2.2 的原反例已解，但讀取之後的結構檢查使特定 getter 失敗成為 `invalid_point`；Q-DA-26-4 交 DA |
| Cycle 2 Alternate | `audit/issue-26-c2-alt.md` | `VERDICT: CLOSURE`：cycle 2 R1 §2.1、§2.2 的原反例 RESOLVED；R2 的剩餘行為改判 Low／non-blocking（N-1）；FA ruling §3.5 的 progress limit 沒有被觸發 |
| DA | `decisions/decision-20261120-issue26-qda4.md` | CL-RTE-4（固定原因的範圍；`invalid_point` 合乎 CL-RTE-1；程式與測試不改；R-26-11、可選的 TI-RTE-26-1） |

- **最終實作 commits**：`516a0f4`、`e772d3f`、`9edea76`、`dba8937`（各自只含 `src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`，`516a0f4` 另有 `src/moto_copilot/routes/__init__.py` 的 +5 行匯出）。
- **最終 audit subject**：`e6e0de2`（cycle 2 R2 與 Alternate 的受審 subject；`git diff --name-only dba8937 e6e0de2 -- src tests experiments` 沒有輸出，程式與測試和 `dba8937` 相同）。之後到 `11fc7f0` 只有 record-only 的 commit。
- **最終 pytest**：§12.7（`dba8937` 的內容，`4411 passed`）。本節沒有修改程式或測試，沒有重跑。

### 13.3 Concerns 的最終狀態

| # | 內容（摘要） | 最終狀態 | Owner／承接 |
| --- | --- | --- | --- |
| C-26-1 | 「無法比對」與「輸入損壞」同時出現時回報錯誤 | Cycle 1 R1 判為契約內；維持 | — |
| C-26-2 | RS-\* 字面以外的輸入檢查（leg 點數與長度、leg 配置、`trip_id` 型別、mapping、序列） | Cycle 1 R1 判為契約內的 HOW；維持 | — |
| C-26-3 | `null` 時 `n_counted` 為 `None`、`n_samples` 為 N | Cycle 1 R1 判為可接受；序列化留給 TI-RTE-CON-1 | DA（G-CON，TI-RTE-CON-1） |
| C-26-4 | 呼叫者物件的例外原樣傳出 | 成為 R1-26-01；依 CL-RTE-1 處置，cycle 1 不完整，cycle 2 的原反例 RESOLVED（cycle 2 Alternate）；剩餘的 N-1 是 Low／non-blocking（13.1 (b)） | 呼叫端的軌跡點宜為單純的資料物件：DA（G-ING，TI-RTE-ING-1） |
| C-26-5 | `_NearIndex` 沒有以真實規模量測 | NOT VERIFIED（NV-RTE-2） | acceptor（RB-7） |
| C-26-6 | 路線同樣受保護（CL-RTE-1 第 4 項沒有要求） | Cycle 1 R2 判為修正範圍內；維持 | — |
| C-26-7 | 讀取階段之後的程式錯誤不被轉換 | Cycle 1 R2：不豁免讀取階段；讀取階段都已在 `_call` 或 `_attribute` 之內；維持 | — |
| C-26-8 | `getattr` 預設值吞掉 getter 的 `AttributeError` | Cycle 2 R1 判為 blocking（§2.2），依 `dba8937` 修正，原反例 RESOLVED；剩餘的 N-1 依 CL-RTE-4 不是契約違反 | 13.1 |
| C-26-9 | `Mapping.__contains__` 內部處理掉的 `KeyError` | 已裁決（CL-RTE-3）；R-26-8 的測試在 `dba8937` | — |
| C-26-10 | `__slots__` 宣告而未賦值的 `lat` 是讀取失敗 | Cycle 2 R2 接受，沒有新 finding（cycle 2 Alternate：不另作判斷） | — |
| C-26-11 | 讀取之後的程式錯誤在呼叫端正在處理例外時帶外層 `__context__` | Cycle 2 R2 維持（不是呼叫者讀取的例外；FA ruling §3.5 與 cycle 2 R1 已排除這類內部程式錯誤） | — |

### 13.4 留下的 tracked items

| ID | 事項 | Owner／authority |
| --- | --- | --- |
| N-1 | 13.1 (b) 的限制：讀取之後的結構上找不到屬性時，getter 的失敗回報為 `invalid_point`（仍是固定原因、不含值、沒有 chain） | 記載於本節；依 CL-RTE-4 不需要程式修改 |
| TI-RTE-26-1（可選） | `coverage.py` 模組說明第 53～55 行依 CL-RTE-4 第 3 項寫得更精確；不是 #26 的結案條件 | DA（可併入 G-DOC，或另有授權的單點修正） |
| TI-RTE-CON-1 | `ridden_share_pct`（含 C-26-3 的 `null` 計數）在 Plan Schema 中的序列化 | DA（G-CON） |
| TI-RTE-ING-1 | G-ING 提供配速表 `trip_ids` 各行程的裁切後軌跡給 RTE-3，不開啟保留行程與被排除行程的檔案；軌跡點宜為單純的資料物件（C-26-4） | DA（G-ING derivation） |
| TI-RTE-ING-2 | G-ING 交給 RTE-3 的是全部的裁切後軌跡點，不抽稀；紀錄缺口使 CL-RTE-2 的條件 D 在缺口處不成立 | DA（G-ING derivation） |
| NV-RTE-2 | 真實路線、真實配速行程上的 `ridden_share_pct`、真實軌跡的點距與紀錄缺口、真實規模的效能（C-26-5）：**NOT VERIFIED** | acceptor（RB-7） |
| A-5（acceptor 知悉） | CL-RTE-2：`ridden_share_pct` 沒有「反向後數值相同」的一般保證，軌跡點稀疏或有紀錄缺口時同一條路也可能得到低的數值；要改變算法時的選項 S、I 列在 `decision-20261119-issue26-qda-escalated.md` 第 9 節。只供知悉，不是 gate | Orchestrator 轉達 acceptor |
| 突變 evidence | 各輪突變腳本與輸出在 Executor 的 scratchpad，不在 repo，可能被清除：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte3\`（`mutate.py`、`mutate2.py`、`mutate2-out.txt`、`mutate3.py`、`mutate3-out.txt`、`mutate4.py`、`mutate4-out.txt`）。逐次結果另在本 Executor 的 transcript；Reviewer 只獨立重跑了各自 record 所列的必要突變 | Executor／dispatcher（若要作為可重現的證據） |

### 13.5 本次的執行

- 讀取：`audit/issue-26-c2-r2.md`、`audit/issue-26-c2-alt.md`（第 3、7、9 節與結論）、`decision-20261120-issue26-qda4.md`（第 3～5 節與結論）、`derivation-spec-rte.md` 第 13 節。
- 執行：`git log --oneline 994ff19..HEAD`、`git status --short`、`sha256sum` 該 DA record、`git diff --name-only dba8937 e6e0de2 -- src tests experiments`（空）。
- 只修改本 worklog（record-only commit）；沒有修改程式、測試或其他紀錄；沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行 `experiments/` 下任何腳本，沒有網路請求，沒有派工任何 subagent。
