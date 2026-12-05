# Worklog — Issue #64（WX-1）：路段對應鄉鎮（`src/moto_copilot/routes/towns.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | WX-1（GitHub Issue #64），SPEC-WX v1 的 Ticket（§6.1；W-RTE-TOWN 的一部分），cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-wx.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 173 是本次派工；Bindings m9 的並行度 2，與 SRC-5（#62）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-2**（輸入有座標，判定 3.2 第 4 項：輸出、錯誤、`repr` 不得帶出路線的位置）、**H-4**（判定 3.4 第 3 項：鄉鎮對應失敗不補值，結果是 UNKNOWN 的原因，不是預設的 PASS）；依 SPEC-WX §6.1 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `362e6eb` 完成，完整 pytest `14366 passed in 554.91s (0:09:14)`：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `7ba498b`；工作期間 SRC-5 的 Executor、Orchestrator 與 DA 在同一 checkout 加了 commit（至 `dd04cba`，都不碰本 Ticket 的檔），實作 commit 的 parent 是 `2b8a106`。commit 時 `git status --short` 只有本 Ticket 的三個新檔與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`362e6eb`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-WX v1 → Issue #64。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 7ba498b:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（最後的變更 `7c937ed`，加入 §15 CL-WX-1～4；`7ba498b` 之後到實作 commit 沒有變更） | `c89fd6a9300f3424d43df35da9726785f1e9cb5744511d4b253bd6a5a06fc7ae` |
| 上游的切段 | SPEC-RTE，`derivation-spec-rte.md`（SG-1～SG-6、DD-RTE-3、CL-RTE-1）與 `decision-20261120-spec-rte-phase-acceptance.md` | `0e273acf27131507f7d3b59f37736bd304a937828d799abd35c1355fc50c56ed`；`04a9fa86da866e4e23da2e62c640b8fc5e2f0814933ea3f7df6f45ec52d916b9` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.2、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| Ticket | GitHub Issue #64：SPEC-WX §6.0＋§6.1＋引用行 | Body UTF-8 SHA-256 `5a3212bfe470fdb9a2e0abe81211e2c1132b11ffe9220f9b1b555da0dbb285f8`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入；C-8），以 SPEC-WX §6.0、§6.1、§15 的原文工作 |

適用於 WX-1 的契約內容：§5 的 DD-WX-1（測試點、100 m 補點）、DD-WX-2（點的對應、1 m、200 m、等距圓柱投影）、DD-WX-3（路段的聯集、`unmapped_points`、全部與部分失敗）、DD-WX-7（核對）、DD-WX-8（隱私）、DD-WX-11（格式）；§6.0 的共通規則；§6.1 的範圍 (1)～(5)、檔、AC(1)～(8)、H-2、H-4；§15 的 CL-WX-1 (2)（`source.layer`、`source.ignored_layers`）、CL-WX-2 (2)（代號語法不在 WX-1 核對）、CL-WX-4 (4)（座標範圍只核對 −180～180／−90～90）。

**派工的追加限制**：只新增或修改 `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/`（手寫的合成多邊形、虛構的代號與名稱）與本 worklog；不讀 `../src-boundary-raw/`；不使用任何私人地點的座標；沒有網路；不讀 `.env`；突變的證據只寫到 scratchpad 或 `tmp_path`；測試不論 `tmp_path` 在 repo 之內或之外都要通過；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；不碰 SRC-5 的檔；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `abf16364e4e2acb93`（`agent-abf16364e4e2acb93.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: WX-1 (#64)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 139 則}，只有一個元素，等於事件 173 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.1 列出的檔）：

- `src/moto_copilot/routes/towns.py`：`load_town_areas`、`locate`、`map_segments`、`segment_towns_to_document`、`segment_towns_to_json`、`segment_towns_from_document`、`segment_towns_from_json`、`matches`；型別 `TownArea`、`TownAreas`、`SegmentArea`、`SegmentTowns`、`TownsError`；常數 `DENSIFY_M`（100）、`ON_EDGE_M`（1）、`NEAREST_M`（200）、`TOWN_AREAS_FORMAT`、`SEGMENT_TOWNS_FORMAT`、`SOURCE_KEYS`。匯入只有標準函式庫（`hashlib`、`json`、`math`、`re`、`collections.abc`、`dataclasses`、`datetime`、`types`）與輸入型別（`.segmenting` 的 `SegmentedRoute`、`SegmentedLeg`，`..ingest.geometry` 的 `GeoPoint`）。
- `tests/test_routes_towns.py`：40 個測試函式，collect 為 **206 個測試**。
- `tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`：手寫的 `moto-town-areas/1` 檔，五個虛構的鄉鎮（代號 `999xxxxx`、名稱 `測試…`，座標在 0°N、0°E 附近的海上）：方形、凹多邊形（U 形）、有內環的鄉鎮與填滿內環的飛地、兩個 polygon（離島）。`source` 的每一欄都寫明 SYNTHETIC。其餘的幾何在測試中以公式產生（x 公尺東、y 公尺北）。

**沒有修改**：`src/moto_copilot/routes/__init__.py`（不在 §6.1 的檔中，所以 `towns` 不從 `moto_copilot.routes` 匯出；C-1）、`segmenting.py` 與其他 `routes/`、`routing/`、`ingest/` 的檔；SRC-5 的檔（`sources/dusk.py`、`tests/test_sources_dusk.py`、`worklog/issue-62.md`）；FM-6 的 16 個檔；兩個 `prompts.py`；`experiments/`；其他既有測試與 fixture；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**（§6.1、§6.2～§6.5）：界線檔的轉換與代號語法（WX-2）、逐段天氣與規則 3（WX-3、WX-4）、E2 的接線（WX-5）、真實的界線檔（W-RTE-TOWN-FETCH／CONVERT）、索引（TI-WX-PERF，未觸發，第 8.5 節）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的檔首、第 3.4～3.7、7 節；治理本文 §3.5、§3.7；`decision-20261117-high-risk-categories.md` 第 3.2～3.4、5 節；SPEC-WX 全文（第 1～15 節）；SPEC-RTE 的 DD-RTE-3、CL-RTE-1、CL-RTE-4 與 phase acceptance 的目次；worklog `issue-61.md`（格式、突變與 `tmp_path` 的做法）；原始碼（唯讀）：`routes/segmenting.py`、`routes/__init__.py`、`routes/checkpoints.py` 的說明（`ALONG_ROUTE_M`）、`routing/source.py` 的 `AdoptedRoute`／`AdoptedLeg`、`ingest/geometry.py` 的 `GeoPoint`、`ingest/segments.py` 的地球半徑、`contracts/schemas.py` 的契約 2、`contracts/freeze_manifest.py`（`parse_strict_json`、FM-6）、`sources/forecast.py` 的序列化、`planner/types.py` 的 `Rule3Context`、`experiments/e2/manifest.py` 的 EF-6 說明；`tests/test_routes_segmenting.py` 的合成幾何。
2. 撰寫 `towns.py`、手寫 fixture 與 `tests/test_routes_towns.py`（第 6、7 節）。第一次執行的失敗都是測試本身（第 8.2 節）。
3. Self-verification（第 8 節）：新測試、63 個突變（scratchpad 的複本）、brute-force 參照、效能紀錄、`tmp_path` 的位置、FM-6、私有資料閘門、範圍、主 checkout 的完整 pytest。
4. 本機 commit（實作與測試）`362e6eb`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_routes_towns.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 方形、凹多邊形、有內環（飛地）、多個 polygon（離島）各有在內、在外、在邊上、在內環中的案例 | `test_ac1_the_hand_written_gallery[18]`（方形：內、外、邊、角；凹形：兩臂內、缺口內是外、缺口的壁與底在邊上；環形：兩環之間、外、外環上、內環中只屬於飛地、內環上兩者；離島：主島內、離島內、離島邊上、兩島之間是外）；`test_ac1_without_the_enclave_the_inner_ring_is_outside_the_ring_town`（拿掉飛地：內環中心 556 m 外不屬於任何鄉鎮，56 m 是最近鄉鎮，內環上屬於環形鎮）；`test_ac1_concave_notch_filled_by_another_township`；`test_ac1_rings_are_counted_per_polygon_even_odd`（一個鄉鎮兩個 polygon、其一有洞）；`test_ac1_the_gallery_is_read_as_written` | PASS |
| (2) | 邊界上的點兩個鄉鎮都採用 | `test_ac2_a_point_on_or_within_1_m_of_a_shared_boundary_belongs_to_both[7]`（0、±0.5、0.99 m 兩者；±1.5 m 一個）；`test_ac2_exactly_1_m_from_a_boundary_is_on_it`（恰 1.0 m 屬於，再多 1 ulp 不屬於） | PASS |
| (2) | 外側 199 m 與 201 m 分別採用最近的鄉鎮與對應失敗 | `test_ac2_199_m_outside_is_the_nearest_township_and_201_m_is_unmapped[10]`（四個方向與角落 198／200.8 m）；`test_ac2_exactly_200_m_is_included_and_just_over_is_not`；`test_ac2_the_distance_is_in_metres_at_any_latitude[4]`（北緯 60 度：投影以該點為中心，±199／201 m 東西向） | PASS |
| (2) | 同距離兩者都採用 | `test_ac2_the_same_distance_gives_both_and_a_nearer_one_gives_one`（鏡像的兩個鄉鎮各 150 m → 兩者；149／151 m → 一個；150／180 m → 一個） | PASS |
| (2) 補充 | bounding box（加 200 m）篩選不改變結果；DA 的設定值；不合的點；範圍的極值 | `test_ac2_the_bounding_box_filter_does_not_change_the_result`（6,037 個格點與 6 個邊界點，與不篩選、不略過邊的 brute-force 參照逐點相同，結果含 0、1、2 個鄉鎮）；`test_ac2_the_settings_are_the_da_values`；`test_ac2_invalid_points_are_refused`（NaN、inf、超出範圍、字串、bool、None → `invalid_point`；不是 `TownAreas` → TypeError）；`test_ac2_points_on_the_range_limits_are_accepted`（CL-WX-4 (4)：±180、±90 可用） | PASS |
| (3) | 兩個相距 1 km 的頂點之間只穿過一個窄鄉鎮：補點後被採用、只用頂點時不會 | `test_ac3_a_narrow_township_between_two_vertices_1_km_apart_is_found_only_with_added_points`（120 m 寬的鄉鎮在兩頂點中間；兩側有鄉鎮時頂點只得到兩側，沒有時頂點得到空；`map_segments` 兩種情形都採用窄鄉鎮）；`test_ac3_added_points_keep_neighbours_within_100_m_and_are_only_added_where_needed`（相鄰測試點 ≤ 100 m（haversine）；50 m 不補；100.5 m 補一點；補點在兩頂點的直線上；重複的頂點保留）；`test_ac3_points_at_most_100_m_apart_get_no_added_points` | PASS |
| (4) | 路段的聯集、排序、共用邊界點、全部與部分失敗 | `test_ac4_union_sorted_by_code_with_the_shared_boundary_point_in_both_segments`（邊界點在兩鄉鎮的共用邊上：兩段都因它得到另一個鄉鎮；代號依代號排序而不是行進順序；縣市的聯集；`tested_points` 11＋11）；`test_ac4_county_codes_are_distinct`；`test_ac4_fully_and_partially_unmapped_segments`（部分：3 個點失敗、`partially_unmapped`；全部：22 個點全部失敗、沒有鄉鎮與縣市、`fully_unmapped`）；`test_ac4_an_unmapped_segment_never_gets_a_default_township`（H-4）；`test_ac4_through_segment_route_with_a_round_trip`（以 `segment_route` 的來回路線：`seg_index` 跨 leg 連續、`segment_ends` 等於契約 2 的值、`matches` 成立） | PASS |
| (4) 補充 | leg 與路段紀錄不相符時拒絕，不回傳部分結果 | `test_ac4_a_route_whose_legs_and_records_do_not_fit_is_refused[15]`（`first_seg_index`、邊界數、起點、終點、順序、`seg_index`、缺紀錄、多紀錄、紀錄缺 `end_lon`、紀錄不是 dict、紀錄是 list、`seg_index` 是 bool、點是 NaN、點不是 `GeoPoint`、leg 不是 `SegmentedLeg` → `invalid_route`，訊息以 `invalid_route: RS-…` 開頭）；`test_ac4_map_segments_takes_only_its_own_types` | PASS |
| (5) | 每一個格式錯誤各有拒絕的案例；拒絕時不回傳部分結果 | `test_ac5_every_format_error_rejects_the_whole_snapshot[66]`（頂層的多、缺鍵與非物件；`format`；`source` 的多、缺（7 個鍵各一）、空字串、型別、`raw_sha256` 大寫與長度、`retrieved` 的不存在日期、斜線、時刻、basic form、週日期；`ignored_layers` 的非清單、未排序、重複、空名、數字；`towns` 空與非清單；town 的多、缺（5 個鍵各一）、代號與名稱的空字串與型別；重複代號；未排序；polygons、polygon、ring 的空或型別；3 點的 ring；外環的經度與緯度未封閉、內環未封閉；點的元素數、物件、整數、bool、字串、null；經度 ±180.000001、緯度 ±90.000001、離島的點超出範圍）；`test_ac5_bytes_that_are_not_strict_json_are_refused[13]`（非 UTF-8、BOM、不完整、兩份文件、空、三處重複的鍵 → `not_json`；`NaN`、`Infinity`、`-Infinity`、`1e999`（ring 內與 ring 外）→ `non_finite`）；`test_ac5_only_bytes_are_taken`；`test_ac5_a_valid_variant_is_accepted_and_nothing_is_kept_between_calls`（拒絕之後再讀同一份合格的檔，結果不變；`source` 唯讀） | PASS |
| (6) | 錯誤訊息、`repr`、序列化的 `SegmentTowns` 以外的輸出都沒有座標 | `test_ac6_no_coordinate_in_errors_reprs_or_logs`（以虛構的原點 `0.0271828, 0.0314159` 的路線與鄉鎮；`TownAreas`、`TownArea`、`SegmentTowns`、`SegmentArea` 的 `repr`／`str`，`locate`、`load_town_areas`、`map_segments`、`segment_towns_from_document` 的錯誤訊息與 `repr`：不含那組數字、也不含任何用到的座標的 `repr`／6～4 位小數形式，也不含鄉鎮代號與名稱；stdout、stderr、log 是空的；序列化中的座標只有契約 2 的路段終點，沒有未取位的路線點）；`test_ac6_the_module_opens_no_file_reads_no_environment_and_has_no_network_import`（AST：匯入恰為 10 個；沒有 `open`、`print`、`eval`、`environ`、`getenv`、讀寫檔、`urlopen`、`getLogger`）；`test_ac6_running_the_module_touches_no_file_environment_or_socket`（替身生效期間讀、對應、序列化）；`test_ac6_the_import_closure_has_no_planner_source_validator_pace_or_client`（`python -I`） | PASS |
| (7) | 確定性：同一輸入兩次的序列化位元相同 | `test_ac7_the_same_input_twice_gives_the_same_bytes`（兩次讀取與對應的位元相同；`version` 是輸入位元組的 SHA-256；只改鍵的順序時 `version` 改變、其餘相同）；`test_serialization_round_trip_and_format`（寫出 → 讀回 → 再寫出位元相同） | PASS |
| (8) | 效能紀錄：200 段的合成路線對 400 個各 2,000 頂點的合成鄉鎮 | `test_ac8_performance_200_segments_against_400_townships_of_2000_vertices`（規模、結果的檢查，與 60 秒的界線）；耗時見第 8.5 節：**0.59 s**（best of 3），未超過 60 秒，不 route 至 DA | PASS（紀錄） |
| 範圍 (4) | `SegmentTowns` 的嚴格 JSON 序列化與讀取 | `test_serialization_round_trip_and_format`；`test_serialization_a_malformed_segment_towns_is_refused[28]`；`test_serialization_bytes_that_are_not_strict_json_are_refused` | PASS |
| 範圍 (5) | `matches`（DD-WX-7） | `test_dd_wx_7_matches_refuses_another_route[14]`（`route_id`、路線紀錄的 `n_segments`（值、缺、bool）、清單較短與較長、`cum_length_m`、`end_lat`、`end_lon`（值、缺、字串）、順序、只改 `seg_index`、路段的 `route_id` → False）；`test_dd_wx_7_matches_is_false_for_the_wrong_types`（序列化的 dict、list、字串、非 dict 的紀錄、`OrderedDict`、iterator → False；tuple → True） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `load_town_areas(raw: bytes) -> TownAreas` | DD-WX-11（CL-WX-1 (2)、CL-WX-4 (4)）；任何不符是 `TownsError`，整份拒絕；`bytes` 以外是 TypeError |
| `TownAreas(version, source, towns)`、`.county_of(code)` | `version` ＝ 輸入位元組的 SHA-256；`source` 唯讀（`ignored_layers` 是 tuple）；`towns` 依代號排序 |
| `TownArea(town_code, town_name, county_code, county_name, polygons, bbox)`、`.n_vertices` | polygon ＝ ring 的 tuple（第一個是外環）；ring ＝（經度 tuple，緯度 tuple），封閉 |
| `locate(areas, lat, lon) -> tuple[str, ...]` | DD-WX-2；空 tuple ＝ 對應失敗；不合的點是 `TownsError("invalid_point")` |
| `map_segments(segmented, areas) -> SegmentTowns` | DD-WX-1、DD-WX-3；不相符的路線是 `TownsError("invalid_route")` |
| `SegmentArea(seg_index, town_codes, county_codes, tested_points, unmapped_points)`、`.fully_unmapped`、`.partially_unmapped` | 每段；兩個屬性對應 DD-WX-3 的「全部失敗」（`AREA_UNMAPPED`）與 DD-WX-5 (6) 的 `partially_unmapped` |
| `SegmentTowns(route_id, areas_version, segments, segment_ends)`、`.n_segments` | `segment_ends` ＝ 每段契約 2 的（`cum_length_m`, `end_lat`, `end_lon`），只供 `matches` |
| `segment_towns_to_document` ／ `segment_towns_from_document` | JSON 物件（WX-5 可以直接放進凍結資料檔）；讀取不符是 `TownsError("segment_towns_structure")` |
| `segment_towns_to_json` ／ `segment_towns_from_json` | 位元組：排序的鍵、兩格縮排、UTF-8、LF、最後一個 LF；格式 `moto-segment-towns/1`：`format`、`route_id`、`n_segments`、`areas_version`、`segments[]`（`seg_index`、`cum_length_m`、`end_lat`、`end_lon`、`town_codes`、`county_codes`、`tested_points`、`unmapped_points`） |
| `matches(segment_towns, route, route_segments) -> bool` | DD-WX-7；不符或型別不對都是 False，不拋例外 |
| `TownsError(reason)`、`.reason` | 固定的原因代碼：`not_json`、`non_finite`、`keys`、`format`、`source`、`town_fields`、`no_towns`、`duplicate_town_code`、`unsorted_towns`、`polygons`、`ring_too_short`、`ring_not_closed`、`coordinate_type`、`coordinate_out_of_range`、`invalid_point`、`invalid_route`、`segment_towns_structure` |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-64-1 | **`source` 恰為 7 個鍵**：DD-WX-11 的 5 個＋CL-WX-1 (2) 的 `layer`、`ignored_layers`。`dataset`、`resource_url`、`license`、`layer` 是非空字串；`raw_sha256` 是 64 位小寫十六進位；`retrieved` 是 `YYYY-MM-DD` 的存在日期；`ignored_layers` 是排序、不重複的非空字串清單。`layer` 的 `TOWN_MOI_[0-9]{7}` 樣式**不在 WX-1 核對**（C-4） | CL-WX-1 的「適用」欄含 DD-WX-11，且 WX-2 的輸出必須能被 `load_town_areas` 讀入（WX-2 AC(1)）；「依字典序」寫進輸出；樣式與代號語法同屬轉換時的假設，比照 CL-WX-2 (2)「代號的假設只在一個地方」 |
| D-64-2 | **座標只接受 JSON 浮點數**（`0` 這類整數、bool、字串都拒絕） | DD-WX-11「數值是有限的浮點數」；WX-2 以 `repr` 寫出浮點數，讀回一定是浮點數（C-5） |
| D-64-3 | **`towns` 至少一個、每個鄉鎮至少一個 polygon、每個 polygon 至少一個 ring**；`towns` 以代號的字串順序（code point）排序 | DD-WX-11「`towns` 依 `town_code` 排序」；空的快照使每一點都對應失敗，沒有用途，拒絕較保守 |
| D-64-4 | **幾何的計算**：點在多邊形內以經緯度平面的 even-odd（每個 polygon 的外環與內環一起計算，任一 polygon 內即屬於）；距離以該點為中心的等距圓柱投影計算（`x = R·cos(lat₀)·Δλ`、`y = R·Δφ`，`R` ＝ 6,371,000 m，與 `ingest.haversine_m` 相同）；點到邊界 ＝ 到每一條邊的線段距離的最小值。同距離以浮點數相等判定 | DD-WX-2 (a)、(c)；同距離的測試以鏡像的幾何使兩個距離在浮點數上相等 |
| D-64-5 | **篩選與略過都不改變結果**：候選鄉鎮以 bounding box 加 200 m 的邊（以該點緯度換算成度，再放寬 1e-9 的比例）篩選；距離計算時，邊的外框加上門檻（1 m 或 200 m）不含該點的邊直接略過。兩者只略過距離超過門檻的鄉鎮或邊，所以結果相同；以 brute-force 參照的測試確認 | §6.1 範圍 (2)；AC(8)「結果不得改變」 |
| D-64-6 | **補點**：相鄰兩點的 haversine 距離超過 100 m 時，以經緯度的線性內插加入 n − 1 個等距的點，n 是使每一步都 ≤ 100 m 的最小整數（先取 ⌈d／100⌉，不足再加一）；重複的頂點保留；邊界點在相鄰兩段各算一次（`tested_points` 含它）。同一個測試點的結果在一次 `map_segments` 內快取，結果不變 | DD-WX-1；與 `segmenting` 的距離一致 |
| D-64-7 | **`SegmentTowns` 保留每段的 `cum_length_m`、`end_lat`、`end_lon`**（`segment_ends`），`repr` 不顯示。DD-WX-8 的「不保留座標」讀作不保留路線的幾何（點、測試點）；契約 2 的路段終點是 §6.1 範圍 (4)、(5) 明文要的核對資料，AC(6) 也明文允許序列化中有座標（C-2） | §6.1 範圍 (4)、(5)、AC(6)；DD-WX-7 |
| D-64-8 | **序列化的格式**：加一個 `format: "moto-segment-towns/1"` 的鍵（§6.1 範圍 (4) 列出的欄位之外，作為版本標記）；同時提供 JSON 物件的形式（`_document`），供 WX-5 的凍結資料檔直接嵌入；讀取時核對計數的不變條件（`tested_points ≥ 2`、`unmapped ≤ tested`、沒有鄉鎮 ⇔ 全部失敗、沒有鄉鎮 ⇔ 沒有縣市、縣市數 ≤ 鄉鎮數、代號排序不重複）（C-3） | 與 `moto-town-areas/1`、`moto-forecast-snapshot/1` 的寫法一致；讀回的物件不能有 `map_segments` 不可能產生的狀態 |
| D-64-9 | **`matches` 的核對**：`route_id`、路線紀錄的 `n_segments` 與清單長度、每段的 `seg_index`（＝位置）、`route_id`、`cum_length_m`、`end_lat`、`end_lon`，以 `==` 精確比較（兩邊都是契約 2 取位後的值，JSON 往返不變）；路線紀錄與路段紀錄必須是 dict、清單是 tuple 或 list（與 `Rule3Context` 相同）；其他一律 False | DD-WX-7「以 `route_id`、路段數、每段的 `cum_length_m` 與 `end_lat`／`end_lon` 核對」；多核對的 `seg_index` 與路段的 `route_id` 只使結果更保守 |
| D-64-10 | **輸入以精確型別核對**（`SegmentedRoute`、`SegmentedLeg`、`GeoPoint`、dict 的紀錄、tuple），使呼叫者物件自己的程式不會在讀取時執行，例外訊息只有本模組的固定文字（CL-RTE-1 的精神；`SegmentedRoute` 是 `segment_route` 的回傳值） | DD-WX-8；H-2 |
| D-64-11 | **不合的點是錯誤，不是對應失敗**：`locate` 對 NaN、inf、超出範圍、非數值的輸入拋 `invalid_point`；對應失敗（空 tuple）只用於合格但沒有鄉鎮的點 | 錯誤與 UNKNOWN 分開（H-4）；`segment_route` 已拒絕這類點，所以 `map_segments` 中不會出現 |
| D-64-12 | **已知限制**：經度差直接相減，不處理換日線（±180° 附近）；等距圓柱投影在高緯度與長距離時誤差變大（只在 200 m 的尺度使用）。台澎金馬與 CL-WX-4 提到的東沙、南沙都遠離換日線 | DD-WX-2 (c)；CL-WX-4 (4) 只放寬範圍的核對 |
| D-64-13 | **fixture**：只有一個手寫的檔，代號、名稱、`source` 都是虛構的；需要精確距離的幾何在測試中以公式產生，座標都在 0°N、0°E 附近的海上（或北緯 60 度、±180°、±90° 的極值，用於投影與範圍的案例） | 派工的合成資料限制；§6.0 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

- 沒有讀取 `../src-boundary-raw/` 中的任何檔，沒有讀取真實的界線檔或其轉換結果；fixture 的多邊形是手寫或公式產生的。

### 8.2 新測試與突變

- `tests/test_routes_towns.py`：**`206 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) `TownAreas` 的欄位以 `MappingProxyType` 作為 dataclass 預設值，在 Python 3.11 被視為可變的預設值，改為必填欄位（實作的修正，在任何測試執行之前）；(b) `matches` 的一個案例把 `n_segments` 改成與原值相同的數；(c) 北緯 60 度的案例中鄉鎮的經度沒有乘上 1／cos；(d) 數個以 100 m 為步長的合成路線，因 haversine 的浮點數可能略大於 100 m 而補點，使點數的斷言不穩定，改用 95 m 或 99 m 的步長；(e) 窄鄉鎮原為 40 m，在 100 m 的補點間距下可能被漏掉（兩側的點分別落在兩側的鄉鎮，見 C-6），改為 120 m。之後為加強而加的測試與實作的型別核對（D-64-10）見下一項。
- **`tmp_path` 的位置**：本測試檔不使用 `tmp_path`，也不寫檔；以 `--basetemp tests/.basetemp-wx1`（repo 之內，執行後刪除）執行：`206 passed`；預設的位置（repo 之外）也是 `206 passed`。
- **突變**（確認測試會抓到違反）：`…/scratchpad/wx1/mut/mutate.py`（SHA-256 `35be55e92bc574cb4471c1df447e08e915adf37a43df8d5869b352c6b9d9e0b2`）把 `src/`、`pyproject.toml`、本測試檔、`tests/conftest.py`、`tests/fixtures/routes_towns/`、`tests/fixtures/contract_v02/` 複製到 scratchpad（`…/wx1/mut/work/`），只在**複本**的 `towns.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_routes_towns.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** M00（匯入時拋例外）被抓到，證明測試匯入的是複本；未突變的複本 `206 passed`；複本與主 checkout 的 `towns.py` SHA-256 相同（`e2a0ffa3769474a85796917ff4953229a279e1c8e897aa7cfaa28cfa4cb4abc7`）。
- 結果：**63 個突變全部被抓到**（H-4 51 個、H-2 12 個；另加 M00）。第一輪有 6 個沒有被抓到：H4-36（`1e999` 只在 ring 內測試，ring 的有限數檢查使它仍被拒絕）、H4-41（`date.fromisoformat` 在 3.11 接受 `20310101`）、H4-48（`seg_index` 的核對被其他欄位遮蔽）、H2-02／H2-03（以 dataclass 的預設 `repr` 突變，但類別自己定義的 `__repr__` 優先，是等價突變，改為在 `__repr__` 中加入座標）、H2-11（錯誤訊息帶出 ring 的第一點，但原測試只搜尋原點的數字）。新增「ring 外的 `1e999`」、`retrieved` 的 basic form 與週日期、「只改 `seg_index`」三個案例，並把 AC(6) 的搜尋擴大到每一個用到的座標的 `repr` 與 6～4 位小數形式之後重跑，64 個全部被抓到。證據：`…/scratchpad/wx1/mut/mutation-results.json`（SHA-256 `3a0599678f3c45b8b6f3f3f485154d2308aca59921c4762a4556984ff346b511`）。這些檔不進 git。

| # | 突變（H-4） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H4-01 | `NEAREST_M` 200 → 2000 | H4-27 | 不核對 ring 封閉 |
| H4-02 | `NEAREST_M` 200 → 199 | H4-28 | 接受重複的代號 |
| H4-03 | 最近鄉鎮 `<=` → `<` | H4-29 | 接受未排序的 `towns` |
| H4-04 | 沒有距離上限：永遠取最近的候選 | H4-30 | 不核對座標範圍 |
| H4-05 | 對應失敗給第一個鄉鎮作為預設 | H4-31 | 接受整數座標 |
| H4-06 | `ON_EDGE_M` 1 → 0 | H4-32 | `source` 可以缺鍵 |
| H4-07 | 邊上 `<=` → `<` | H4-33 | 接受頂層多餘的鍵 |
| H4-08 | 同距離只取最小代號 | H4-34 | 接受 town 多餘的鍵 |
| H4-09 | 邊界上的點只取一個鄉鎮 | H4-35 | 接受 `NaN`／`Infinity` |
| H4-10 | even-odd 只用外環 | H4-36 | 接受溢位的數（`1e999`） |
| H4-11 | 只檢查第一個 polygon | H4-37 | 接受重複的 JSON 鍵 |
| H4-12 | `DENSIFY_M` 100 → 1000 | H4-38 | `version` 不是輸入位元組的 SHA-256 |
| H4-13 | 不補點 | H4-39 | 接受 3 點的 ring |
| H4-14 | 只在 200 m 以上補點 | H4-40 | 不核對 `ignored_layers` 的順序 |
| H4-15 | 內插之後不核對步長 | H4-41 | 不核對 `retrieved` 的形式 |
| H4-16 | 不計算對應失敗的點 | H4-42 | 接受 BOM |
| H4-17 | 全部失敗也算 `partially_unmapped` | H4-43 | 接受空的 `towns` |
| H4-18 | `fully_unmapped` 永遠是 False | H4-44 | `matches` 不比較 `end_lon` |
| H4-19 | 縣市只取第一個鄉鎮的 | H4-45 | `matches` 不比較 `route_id` |
| H4-20 | 不測試路段的終點 | H4-46 | `matches` 不比較紀錄的 `n_segments` |
| H4-21 | 共用的起點不再測試 | H4-47 | `matches` 不比較 `cum_length_m` |
| H4-22 | 候選的外框沒有 200 m 的邊 | H4-48 | `matches` 不比較 `seg_index` |
| H4-23 | 略過邊時一律用 1 m 的邊 | H4-49 | 讀回時不核對計數的不變條件 |
| H4-24 | 投影沒有 cos(lat) | H4-50 | 接受不遞增的邊界索引 |
| H4-25 | 路段的代號反序 | H4-51 | 不核對 leg 是否涵蓋全部紀錄 |
| H4-26 | 只量到頂點的距離（不投影到邊上） | | |

| # | 突變（H-2） | # | 突變（H-2） |
| --- | --- | --- | --- |
| H2-01 | `SegmentArea` 的 `repr` 顯示代號 | H2-07 | `map_segments` 印出內容 |
| H2-02 | `SegmentTowns` 的 `repr` 顯示路段終點 | H2-08 | 序列化加入多餘的欄位 |
| H2-03 | `TownArea` 的 `repr` 顯示第一個頂點 | H2-09 | `TownAreas` 的 `repr` 顯示代號 |
| H2-04 | `invalid_point` 的訊息帶出座標 | H2-10 | 模組讀取環境變數 |
| H2-05 | `invalid_route` 的訊息帶出座標 | H2-11 | `ring_not_closed` 的訊息帶出 ring 的第一點 |
| H2-06 | `coordinate_out_of_range` 的訊息帶出值 | H2-12 | `segment_towns_structure` 的訊息帶出文件 |

### 8.3 FM-6、兩個 `prompts.py` 與 E1 凍結（§6.0）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，本 Ticket 的檔在工作目錄中、尚未 commit 時）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`routes/` 不在 FM-6 的範圍內 |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |
| 兩個 `prompts.py` | `git diff --quiet HEAD` 成立；SHA-256 `de316c50…c1b3`（`planner/llm/prompts.py`）、`d0224234…5c7c`（`experiments/e2/prompts.py`）；既有測試（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 等）在完整 pytest 中通過 |

`routes/towns.py` 是 SPEC-WX 第 4 節第 4 項列出的 EF-6 新檔（D-9 項目），在第二階段進入 E2 的凍結清單；本 Ticket 不處理。

### 8.4 主 checkout 的 pytest

- **權威的執行**：主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；12:43:50 開始、12:53:07 結束（+08:00），開始時 HEAD 是 `dd04cba`，工作目錄中只有本 Ticket 未追蹤的三個檔（SHA-256 與第 11 節的 commit 內容相同）與 zip。結果：**14366 passed in 554.91s (0:09:14)**，exit 0；輸出中 failed、error、skipped、xfail 的計數都是 0。輸出檔 `…/scratchpad/wx1/full-pytest-2.txt`（SHA-256 `1e08b1b908245d029fdcfc8bc7eac38345b5f8a0a2f73cd8b47c9bc14426dbc0`，不進 git）。
- 之前的一次（12:33:14 開始，HEAD `19e5117`）：`1 failed, 14361 passed in 609.12s`。失敗的是本 Ticket 的 `test_ac6_the_module_opens_no_file_reads_no_environment_and_has_no_network_import`：執行期間本 Executor 在 `towns.py` 加入 `..ingest.geometry` 的匯入（D-64-10）並同時更新測試的期望，但 pytest 已在收集時載入舊的測試模組，而測試在執行時才讀 `towns.py` 的原始碼，所以兩邊不一致。這是執行中修改檔案造成的，不是缺陷；以上一項（執行期間沒有任何修改）為準（C-9）。
- 執行方式：以背景指令啟動並等待其完成（C-9）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 AC(8) 的效能紀錄

腳本 `…/scratchpad/wx1/perf.py`（SHA-256 `692f0ae3134bb070262b2ba922a7b600016052539d9ca46d878fce5fa8830f28`），以 `.venv/Scripts/python.exe -I` 執行，匯入測試檔的產生函式；結果 `…/scratchpad/wx1/perf-results.json`（SHA-256 `ac50e54a55fc2dbb7b03e395471c9215ffda8320d654afc9e7ed1d71e3f86028`）。機器：Python 3.11.2、AMD64（Intel64 Family 6 Model 183）。

| 情境 | 段數 | 測試點 | 對應失敗 | 兩個以上鄉鎮的段 | 耗時（best of 3） |
| --- | --- | --- | --- | --- | --- |
| AC(8)：20×20 個 5 km 的方形鄉鎮，各 2,000 頂點；路線 200 km、頂點每 250 m（需要補點） | 200 | 2,066 | 0 | 36 | **0.59 s** |
| 沿著鄉鎮界線 50 m 外行進（每點兩個候選，都要算距離） | 200 | 1,800 | 14（路線超出格子的部分） | 38 | 1.198 s |
| 頂點每 20 m（不補點，10,001 個頂點） | 200 | 10,200 | 3,875（路線超出格子的部分） | 40 | 2.018 s |

讀入這份 33.8 MB 的合成快照（`load_town_areas`）：0.979 s。這次量測時同一 checkout 中另一個 Executor（SRC-6）也在執行，實作 commit 之前在較空閒時量到的 AC(8) 情境是 0.296 s、沿界線 0.636 s、每 20 m 1.018 s（同一腳本，型別核對加入之前的版本）。三者都遠低於 60 秒，**不 route 至 DA**，沒有加索引（TI-WX-PERF 不需要）。真實界線檔的頂點數與形狀不同，真實資料的耗時 **NOT VERIFIED**（C-7）。

### 8.6 範圍

- `git diff --name-only 2b8a106 362e6eb`：只有 `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`，都是 §6.1 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（§6.0）：本 Executor 沒有改動。SRC-5 的檔不是本 Ticket 的，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：三個檔都是 `i/lf w/lf`）。

### 8.7 H-2、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-2（輸入有座標）**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- diff 與 fixture 中的座標都是合成的：手寫的 fixture 在 0°N、0°E 附近的海上，其餘以公式產生；沒有取自真實的界線檔、任何騎乘紀錄或私人地點。
- 輸出：`TownAreas`、`TownArea`、`SegmentArea`、`SegmentTowns` 的 `repr` 只有計數；錯誤訊息只有固定的原因與 `route_id`、`seg_index`；不寫 log、不印出；序列化中的座標只有契約 2 的路段終點（AC(6)；H2-01～H2-12）。
- 模組不開檔、不讀環境變數、不連網；匯入閉包沒有 `planner`、`sources`、`validator`、`pace`、HTTP 或 LLM client、`logging`（AC(6) 的四個測試）。沒有送往第三方的內容。

**H-4（對應失敗不補值）**
- 對應失敗的點與路段沒有任何預設的鄉鎮：結果是空的 tuple，`unmapped_points` 計數，全部失敗是 `fully_unmapped`（規則 3 的 `AREA_UNMAPPED`），部分失敗是 `partially_unmapped`（DD-WX-5 (6) 的 `null`／`AREA_UNMAPPED`）；本模組不產生 PASS（H4-04、H4-05、H4-16～H4-18）。
- 門檻的方向：邊界上的點兩個鄉鎮都採用、同距離全部採用、補點使相鄰測試點 ≤ 100 m（H4-06～H4-15、H4-20、H4-21）。
- 格式不符整份拒絕，不略過、不猜測，沒有部分結果（AC(5)；H4-27～H4-43）；路線與紀錄不相符時拒絕（H4-50、H4-51）；`matches` 不符時是 False（H4-44～H4-48）。
- 用語：模組說明寫明 100 m、1 m、200 m 是本專題自訂的值、沒有驗證過；對應失敗「是 UNKNOWN，不是預設的 PASS」。

### 8.8 私有資料、憑證與外部活動

- 沒有讀取、列出或搜尋 `data/`、`.env`、`../src-boundary-raw/`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-2、H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-WX 的 SIA 在 WX-1～WX-5 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **`routes.towns` 的匯入閉包含 `routes/__init__.py`**：匯入 `moto_copilot.routes.towns` 會先執行套件的 `__init__`，載入 `routes.catalog`、`checkpoints`、`coverage`、`rebuild`、`segmenting`，以及 `routing.*`、`ingest.*`、`contracts.*`（與 `urllib.parse`）。`python -I` 確認其中沒有 `planner`、`sources`、`validator`、`pace`、HTTP／LLM client 與 `logging`。`__init__.py` 不在 §6.1 的檔中，所以 `towns` 沒有從 `moto_copilot.routes` 匯出。WX-4 AC(7)（`weather.py` 的匯入閉包）與 WX-5 的 DD-E2-5(3) 允許清單（「`routes.towns`、`sources.forecast` 與它們的匯入閉包」）需要把這些模組算進去 | **Design Authority**（WX-4、WX-5 的派工之前；資訊） |
| **C-2** | **DD-WX-8 與 §6.1 範圍 (4) 的讀法**（D-64-7）：DD-WX-8 說 `SegmentTowns`「不保留座標」，§6.1 範圍 (4)、(5) 要求序列化與 `matches` 使用每段的 `end_lat`、`end_lon`。本 Executor 讀作不保留路線的幾何，保留契約 2 的路段終點（`repr` 不顯示）。若 DA 的意思是物件本身也不得有座標，`matches` 需要改為由呼叫者另外提供核對資料 | **Design Authority**（確認） |
| C-3 | **序列化多了 `format` 鍵，並另有 JSON 物件的形式**（D-64-8）；WX-5 的 `bank.py` 只以標準函式庫核對 `weather.segment_towns` 的結構，需要依這個格式寫鍵的集合 | Reviewer；WX-5 的 Executor（資訊） |
| C-4 | **`source` 的 7 個鍵**（D-64-1）：WX-2 必須恰好寫出這 7 個鍵（`retrieved` 是 `YYYY-MM-DD`、`ignored_layers` 排序）；`layer` 的樣式只由 WX-2 核對 | Reviewer；WX-2 的 Executor（資訊） |
| C-5 | **座標只接受浮點數**（D-64-2）：手寫或其他工具產生的快照若寫 `121` 而不是 `121.0` 會被拒絕 | Reviewer |
| C-6 | **補點不保證找到窄於 100 m 的鄉鎮**：相鄰測試點 ≤ 100 m，但若兩點分別落在窄鄉鎮兩側的鄉鎮內，窄鄉鎮（距離超過 1 m）不會被採用（已有成員時不使用 200 m 的最近鄉鎮）。DD-WX-1 的理由（補點只增加鄉鎮或對應失敗）不受影響；寬度在 100 m 以下、而且路線斜穿的情形仍可能漏掉，與門檻一樣**沒有驗證過** | Design Authority（資訊；限制的陳述） |
| C-7 | **效能只以合成的方形鄉鎮量測**（第 8.5 節）：真實界線檔的頂點數與形狀不同，耗時 NOT VERIFIED；W-RTE-TOWN-CONVERT 或 W-E2-DATA 以真實快照對應時，可以順便記錄耗時 | Orchestrator（資訊） |
| C-8 | **Issue #64 的內文沒有讀回**；以 SPEC-WX §6.0、§6.1、§15 的原文與派工所記的內文雜湊工作 | Orchestrator（資訊） |
| C-9 | **第一次完整 pytest 時本 Executor 修改了檔案**（第 8.4 節）；以第二次（執行期間沒有修改）為準。兩次都以背景指令執行、等待完成後取得結果 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | WX-2（使用 `load_town_areas`、`locate`）與 WX-4（使用 `SegmentTowns`、`matches`、`partially_unmapped`）的派工 | Orchestrator |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `362e6eb`；SHA-256 是 `git show 362e6eb:<path> | sha256sum`，LF）：
  - `src/moto_copilot/routes/towns.py`：`e2a0ffa3769474a85796917ff4953229a279e1c8e897aa7cfaa28cfa4cb4abc7`
  - `tests/test_routes_towns.py`：`b81baa7b3a8af813d0720b32e2cd5e244fe9a498d1e62702e9cdfd0efae1da7a`
  - `tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`：`4aeebcd1bb6c227c60cab3a9d2ac6dac2b21ac335b7a063144a6373877d41b16`
- 新增：本 worklog `docs/governance/records/worklog/issue-64.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`362e6eb`（parent `2b8a106`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、SRC-5 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有讀取 `../src-boundary-raw/`、真實的界線檔或任何私人地點的座標；沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`。
- 沒有修改 `routes/__init__.py`、`segmenting.py`、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔、兩個 `prompts.py` 或 `experiments/`。
- 沒有實作界線檔的轉換、代號的語法核對、逐段天氣、規則 3 的判定或 E2 的接線；沒有加索引。
- 沒有修改或讀取 GitHub Issue #64；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 186 之後，HEAD `45d6f6c`）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-64-c1-r1.md`（commit `70003f5`，SHA-256 `c2ed91a622b8621e61d4db5675d41d569e00af3a60779790ac902f2bb3c65666`）；`primary_reviewer`：agy（fresh，worktree `ag64r1`，HEAD `7973fa3`，BASE `2b8a106`）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行執行目標測試兩次（`206 passed`）、xfail／skip 標記檢查（0）、FM-6 與兩個 `prompts.py` 的核對（16 個檔相同，`manifest_violations` 是 `[]`）、私有資料閘門（0）、`python -I` 的匯入閉包檢查（與 CL-WX-6 (1) 一致），以及 16 項獨立的 H-4／H-2 突變（16 項都被抓到）。
- Reviewer 記為 NOT VERIFIED 的項目：agy 派工與 Executor 的 binding 證據（由派工者核對；run record 事件 186 記錄 Executor `abf16364e4e2acb93` 是單一值）；完整 pytest（agy sandbox 中不執行；本 worklog 第 8.4 節的 `14366 passed` 是 Executor 的證據）；真實界線檔的對應結果與效能（C-7）；私有騎乘資料（WX-1 不需要）。
- **最終受審 subject：實作 commit `362e6eb`**（`src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`）。R1 之後沒有 correction，subject 不變；之後的 commit 只有 `docs/governance/records/` 下的紀錄。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-WX-6**：`routes/__init__.py` 帶進的 `routes.*`、`routing.*`（不含 `http_transport`）、`ingest.*`、`contracts.*` 在契約內；`routes/__init__.py` 不匯出 `towns` 是正確的；WX-4 AC(7) 讀作禁止清單；WX-5 的允許匯入連同 `planner.weather` 的閉包一起加入，`validator` 與網路模組仍禁止。WX-1 不需要 correction | `derivation-spec-wx.md` CL-WX-6（commit `8a06498`） |
| C-2 | **由 DA 寫定為 CL-WX-7**：確認本 Executor 的讀法（D-64-7）——`SegmentTowns` 不保留路線幾何，只保留契約 2 已有的每段 `cum_length_m`、`end_lat`、`end_lon`，只供 `matches` 的核對，不出現在 `repr`、錯誤訊息、log、`SegmentArea` 與 `matches` 的回傳值；DD-WX-8 的第一句依此改讀。R1 核對了 (2) 的條件。WX-1 不需要 correction | `derivation-spec-wx.md` CL-WX-7（commit `8a06498`）；`issue-64-c1-r1.md` 第 3 節 |
| C-3 | **Within contract**（R1 判定）：`format` 鍵與 `_document` 形式；資訊交 WX-5 的 Executor（`bank.py` 依此格式寫 `weather.segment_towns` 的鍵集合） | `issue-64-c1-r1.md` 第 5 節 |
| C-4 | **Within contract**（R1 判定）：`source` 恰為 7 個鍵，`layer` 的樣式由 WX-2 核對；資訊交 WX-2 的 Executor | 同上 |
| C-5 | **Within contract**（R1 判定）：座標只接受 JSON 浮點數 | 同上 |
| C-6 | **Within contract**（R1 判定；規格的已知限制）：補點不保證找到寬度小於 100 m、路線斜穿的鄉鎮；門檻沒有驗證過 | 同上 |
| C-7 | **Within contract**（R1 判定）：效能只以合成資料量測；真實資料的耗時 NOT VERIFIED，屬 W-RTE-TOWN-CONVERT 與 W-E2-DATA | 同上 |
| C-8 | 資訊；已結：Reviewer 以 run record 核對 Issue 內文的雜湊相符 | `issue-64-c1-r1.md` 檔首 |
| C-9 | 資訊；以第二次完整 pytest（執行期間沒有修改）為準 | 本 worklog 第 8.4 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-64-1（C-7） | 以真實的鄉鎮快照執行 `load_town_areas` 與 `map_segments` 的結果與耗時（**NOT VERIFIED**）：W-RTE-TOWN-CONVERT 讀回快照時、W-E2-DATA 對凍結的路線快照對應時記錄 | W-RTE-TOWN-CONVERT、W-E2-DATA 的 Executor；超過門檻或結果不符時 DA |
| TI-64-2（C-3） | WX-5 的 `bank.py` 以 `moto-segment-towns/1` 的鍵集合核對 `weather.segment_towns`（`format`、`route_id`、`n_segments`、`areas_version`、`segments[]` 的 8 個鍵） | WX-5 的 Executor（資訊） |
| TI-64-3（C-4） | WX-2 恰好寫出 `source` 的 7 個鍵（`retrieved` 是 `YYYY-MM-DD`，`ignored_layers` 依字典序），座標以浮點數寫出，使 `load_town_areas` 能讀入（WX-2 AC(1)） | WX-2 的 Executor（資訊） |
| TI-64-4（CL-WX-6 (3)、(4)） | WX-4 AC(7) 以禁止清單核對 `planner/weather.py` 的匯入閉包；WX-5 的允許清單加入 `planner.weather` 的閉包 | WX-4、WX-5 的 Executor |

### 13.4 Remaining work

- Executor 的工作已完成。完整 pytest 由派工者在 P8 之後執行（run record 事件 186）；本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
