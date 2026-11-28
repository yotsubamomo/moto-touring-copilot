# Audit Record — Issue #64（WX-1）：路段對應鄉鎮（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md`：§5 DD-WX-1～3／7／8／11、§6.0 共通規則、§6.1 WX-1 表、§15 CL-WX-1～CL-WX-7）→ GitHub Issue #64（body UTF-8 SHA-256 `5a3212bfe470fdb9a2e0abe81211e2c1132b11ffe9220f9b1b555da0dbb285f8`，與 run record §4 第 247 行一致）；另引用 SPEC-RTE（`derivation-spec-rte.md`、`decision-20261120-spec-rte-phase-acceptance.md`）與高風險類別決議（`decision-20261117-high-risk-categories.md` §3–§5） |
| Subject | Worktree `ag64r1`，detached HEAD `7973fa3`，BASE `2b8a106`；**受審實作 commit `362e6ebdc4896a05091d1044c6c615414e8a8180`**（新增 `src/moto_copilot/routes/towns.py`、`tests/test_routes_towns.py`、`tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`）；worklog commit `113cd5bf28885b888b8a380c9e9c267895909433`（僅新增 `docs/governance/records/worklog/issue-64.md`）。其他 commits（DA 裁決、run record 紀錄等）不屬本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| 高風險類別 | **H-2**（輸入有座標，判定 3.2：輸出、錯誤、`repr` 與 log 不得洩漏路線座標或位置）、**H-4**（判定 3.4：鄉鎮對應失敗為 UNKNOWN 原因，絕不補預設鄉鎮或預設 PASS；格式錯誤拒絕整份快照） |
| 派工參照 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 185 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查在以 `--new-project` 啟動的全新 agy conversation 中獨立執行；派工 pack 僅提供契約鏈、受審 commit SHA、worklog 路徑與檢查項目，不包含任何結論，所有判斷皆由本審查者直接檢視原始檔、diff、測試與獨立突變驗證而得。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 185）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record，因此由本審查者記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查者在獨立 git worktree（`ag64r1`）內自行讀取原始碼、測試、fixture、契約與 git 歷史，並在前景執行目標測試與獨立突變測試。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、未執行 `experiments/` 下任何腳本、未讀取 worktree 以外之專案路徑（僅使用本 session 的 agy scratch 目錄作為 pytest `--basetemp` 與獨立突變複本位置）。
4. **Self-written record**：本審查紀錄由本審查者直接寫入 `docs/governance/records/audit/issue-64-c1-r1.md`，且未修改 worktree 中任何其他追蹤檔案。

### (b) Model Diversity

- **Executor 實際 model**：`claude-opus-5-5`／`high`（依 run record 事件 173、183 與 `worklog/issue-64.md` §2；Executor 的全程 binding 核對由派工者記錄，屬本次審查範圍之外）。
- **Primary Independent Reviewer 實際 model**：agy（Gemini 4 Neon (Medium)，依 Bindings m8／m9 O-7 與本次派工；session 層級 binding 證據待派工者於回傳後核對）。
- **結論**：因本次審查之 binding 證據尚未由派工者完成最終核對，**no model diversity claim**（不作 model diversity 宣稱）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- |
| Git subject、檔案範圍與換行 | `git log -n 10 --oneline`；`git diff --stat 2b8a106..7973fa3`；`git show --stat 362e6eb`；`git show --stat 113cd5b`；`git ls-files --eol src/moto_copilot/routes/towns.py tests/test_routes_towns.py tests/fixtures/routes_towns/town-areas-synthetic-gallery.json` | HEAD `7973fa3`；`362e6eb` 僅新增 §6.1 所列三檔：`src/moto_copilot/routes/towns.py`（683 行，LF，SHA-256 `e2a0ffa3769474a85796917ff4953229a279e1c8e897aa7cfaa28cfa4cb4abc7`）、`tests/test_routes_towns.py`（1058 行，LF，SHA-256 `b81baa7b3a8af813d0720b32e2cd5e244fe9a498d1e62702e9cdfd0efae1da7a`）、`tests/fixtures/routes_towns/town-areas-synthetic-gallery.json`（73 行，LF，SHA-256 `4aeebcd1bb6c227c60cab3a9d2ac6dac2b21ac335b7a063144a6373877d41b16`）；`113cd5b` 僅新增 `docs/governance/records/worklog/issue-64.md`。未修改 `routes/__init__.py`、FM-6、兩個 `prompts.py` 或任何禁止修改路徑 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **`0`** |
| 目標測試（前景，兩輪） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pt1" tests/test_routes_towns.py`；`python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pt2" tests/test_routes_towns.py` | 兩輪皆 **`206 passed`**（6.36s／5.65s），exit 0，無 failed／error／skipped／xfail |
| xfail／skip 標記檢查 | 以 Python 檢查 `tests/test_routes_towns.py` 中 `xfail`、`skipif`、`mark.skip`、`pytest.skip` 次數 | 皆為 **`0`** 處 |
| FM-6 與兩個 `prompts.py` 指紋核對 | 以 `moto_copilot.contracts.freeze_manifest` 核對 `FM-20261120-01.json` 並計算兩個 `prompts.py` SHA-256 | `FM-6 match: True count: 16`；`manifest_violations: []`；`src/moto_copilot/planner/llm/prompts.py` 為 `de316c50…c1b3`、`experiments/e2/prompts.py` 為 `d0224234…5c7c`（皆與凍結雜湊一致） |
| 獨立匯入閉包檢查（`-I`） | `python -I`（`sys.path` 僅加入 `src`）匯入 `moto_copilot.routes.towns` 並列印載入模組 | 僅載入 `moto_copilot.contracts.*`、`ingest.*`、`routes.*`（含 `towns`）、`routing.*`（不含 `http_transport`）及標準庫 `urllib`、`urllib.parse`；無 `planner`、`sources`、`validator`、`pace`、`http`、`urllib.request`、`socket`、`ssl`、`logging`、`anthropic`；與 CL-WX-6 (1) 完全一致；`routes/__init__.py` 未匯出 `towns`（CL-WX-6 (2)） |
| 獨立突變測試（16 項，scratch 複本） | 於 agy scratch 目錄建立 `src/`、`pyproject.toml`、`tests/test_routes_towns.py`、`tests/conftest.py`、`tests/fixtures/routes_towns/`、`tests/fixtures/contract_v02/` 複本，逐一套用 16 項 H-4／H-2 突變，以 `pytest -x -q -rf --tb=no -p no:cacheprovider --basetemp=...` 執行 | Baseline `206 passed`（5.70s）；**`16/16 caught`**（詳見第 4 節） |
| 完整 pytest 套件 | **NOT RUN by Reviewer** | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），故本審查者未執行完整套件，亦已於前景以 `-p no:cacheprovider --basetemp=...` 執行目標測試；完整套件結果由派工者另行於 run record 提供（見第 7 節） |

## 3. §6.1 AC(1)–(8)、CL-WX-6／CL-WX-7 與高風險類別（H-2、H-4）逐項核對

### 3.1 WX-1 範圍與 AC(1)–(8) 核對

| 項目 | 契約要求 | 程式碼與測試證據（file:line） | 判定 |
| --- | --- | --- | --- |
| AC(1) 多邊形幾何 | 合成方形、凹多邊形、內環（飛地）、多 polygon（離島）各有在內、在外、在邊上、在內環中的案例 | `towns.py:398-408`（`_inside` 對每個 polygon 的外環與內環共同計算 even-odd）、`towns.py:411-436`（`_distance` 計算點到所有 polygon 外環與內環邊界的最小等距圓柱投影距離）。測試：`test_routes_towns.py:163-229`（手寫合成 gallery 18 案 + 移除飛地後內環為外 + 凹槽填補 + 多 polygon 含洞）；fixture `town-areas-synthetic-gallery.json:1-73`（代號 `999xxxxx`、座標在 0°N 0°E 海上） | **符合** |
| AC(2) 邊界、200 m 門檻與同距離 | 邊界上（≤ 1 m）兩鄉鎮皆採用；外側 199 m 採最近鄉鎮、201 m 對應失敗；同距離皆採用；bounding box（+200 m）篩選不改變結果；等距圓柱投影 | `towns.py:92-93, 389-395, 444-469`：`ON_EDGE_M = 1.0`、`NEAREST_M = 200.0`；`_margins` 依該點緯度 `cos(lat)` 換算度數並加 `(1 + 1e-9) + 1e-12` 餘裕（極區退回 360°）做候選外框篩選；`members` 排序回傳，無成員時取 `nearest <= NEAREST_M` 之所有同距離鄉鎮，否則回傳 `()`；非法點拋 `TownsError("invalid_point")`。測試：`test_routes_towns.py:241-402`（共用邊 0/±0.5/0.99/1.5 m、恰 1.0 m 與 +1 ulp、四向與角落 199/201 m、恰 200.0 m 與 +1 ulp、北緯 60° 東西向 199/201 m、鏡像同距離、6,037 格點 + 6 邊界點與 brute-force 參照逐點比對、`±180 / ±90` 極值（CL-WX-4 (4)）） | **符合** |
| AC(3) ≤ 100 m 補點 | 相距 1 km 的兩頂點間僅穿過一窄鄉鎮：補點後採用、僅用頂點時不會；相鄰測試點 ≤ 100 m | `towns.py:91, 474-499`：`DENSIFY_M = 100.0`；`_between` 以 haversine 距離判斷 > 100 m 時以線性內插經緯度取最小 `n` 使每步 `<= 100.0` m，不改變原路線路段。測試：`test_routes_towns.py:406-449`（120 m 窄鄉鎮夾於 1 km 兩頂點間，兩側有/無鄉鎮兩種情形皆證明僅用頂點會漏掉、`map_segments` 補點後皆採用；步長上限 ≤ 100 m、≤ 100 m 不補點） | **符合** |
| AC(4) 路段聯集、排序、共用邊界點、全/部分失敗 | 每段 `SegmentArea(seg_index, town_codes, county_codes, tested_points, unmapped_points)`；聯集、排序、相鄰段共用邊界點、全部與部分失敗；路線不符拒絕 | `towns.py:184-208, 511-569`：依 `SegmentedLeg.points[bounds[j]:bounds[j+1]+1]` 取兩端並補點，以快取呼叫 `_locate`，聯集後以 `sorted()` 排序並去重取得 `county_codes`；`fully_unmapped`（`not town_codes`）與 `partially_unmapped`（`bool(town_codes) and unmapped_points > 0`）分明；輸入採精確型別核對，leg/record 不符拋 `TownsError("invalid_route")` 且不回傳部分結果。測試：`test_routes_towns.py:453-577`（共用邊界點在兩段皆計入、依代號排序非行進順序、縣市去重、部分/全部失敗、H-4 遠離鄉鎮不補預設、經 `segment_route` 產生的來回路線、15 種破損路線拒絕） | **符合** |
| AC(5) 格式錯誤整份拒絕 | DD-WX-11（含 CL-WX-1 (2)、CL-WX-2 (2)、CL-WX-4 (4)）每項格式錯誤各有拒絕案例；不回傳部分結果 | `towns.py:236-380`：`_strict_json`（UTF-8、無 BOM、無重複鍵、無 `NaN`/`Infinity`/`1e999`）+ 封閉鍵集合（含 `source` 7 鍵）+ `raw_sha256` 64 小寫 hex + `retrieved` 嚴格 `YYYY-MM-DD` 有效日期 + `ignored_layers` 排序去重 + `towns` 非空/不重複/已排序 + `polygons`/ring ≥ 4 點/嚴格 float/有限數/`-180..180` & `-90..90`/首尾閉合；任一錯誤拋 `TownsError` 且無模組狀態殘留。測試：`test_routes_towns.py:605-742`（66 項格式錯誤 + 13 項非嚴格 JSON + 非 `bytes` 型別拒絕 + 失敗後重讀合法檔無殘留狀態） | **符合** |
| AC(6) 隱私與無座標外洩（含 CL-WX-7） | 錯誤訊息、`repr`、序列化的 `SegmentTowns` 以外之輸出無座標、鄉鎮代號或名稱；不開檔、不連網、不讀環境變數、不寫 log | `towns.py:110-137, 162-163, 180-181, 205-207, 227-231`：所有 `repr` 僅顯示計數；所有 `TownsError` 僅含固定原因與至多 `route_id`/`seg_index`；無 `open`/`print`/`logging`/`os`/`socket`；`SegmentTowns` 僅保留契約 2 路段端點供 `matches`（CL-WX-7 (1)-(2)），不保留路線折線點或測試點。測試：`test_routes_towns.py:877-994`（獨特原點 `0.0271828, 0.0314159` 與全部座標/代號/名稱字串搜尋、`capsys`/`caplog` 空輸出、AST 匯入與禁用呼叫/屬性檢查、執行期 monkeypatch 封鎖檔案/環境/socket、`-I` 匯入閉包檢查） | **符合** |
| AC(7) 確定性 | 同一輸入兩次序列化位元相同；`TownAreas.version` 為輸入位元組 SHA-256 | `towns.py:380, 588-593`：`hashlib.sha256(raw).hexdigest()`；`segment_towns_to_json` 採 `sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False` 加 `\n` UTF-8。測試：`test_routes_towns.py:752-770, 998-1010`（重複對應位元相同、round-trip 位元相同、僅改鍵序時 `version` 改變而其餘位元不變） | **符合** |
| AC(8) 效能紀錄 | 200 段合成路線對 400 個各 2,000 頂點合成鄉鎮，worklog 記錄耗時；> 60 s 時 route 至 DA | `test_routes_towns.py:1015-1058` 實作該規模之合成測試（本審查執行整體 206 項測試含 AC(8) 僅耗 5.65–6.36 s）；`worklog/issue-64.md` §8.5 記錄 best of 3 為 **0.59 s**（遠低於 60 s，無須加索引或 route 至 DA） | **符合** |
| 範圍 (4)-(5) 序列化與 `matches`（DD-WX-7） | `SegmentTowns` 嚴格 JSON 序列化與讀取；`matches(segment_towns, route, route_segments) -> bool` | `towns.py:574-683`：`segment_towns_to_document`/`_to_json`/`_from_document`/`_from_json` 完整核對鍵集合、型別、SHA-256、順序、計數不變條件與範圍；`matches` 以精確型別核對 `route_id`、`n_segments`、每段 `seg_index`/`route_id`/`cum_length_m`/`end_lat`/`end_lon`，不符或型別不對一律回傳 `False`（fail closed，不拋例外）。測試：`test_routes_towns.py:752-873`（round-trip、28 項破損文件、非嚴格 JSON、14 項 `matches` 不符與 8 項型別測試） | **符合** |

### 3.2 高風險類別 H-2、H-4 與 CL-WX-6／CL-WX-7 最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置）**：
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 **`0`**。
  - 所有測試與 fixture 皆為可追溯之合成資料：手寫 `town-areas-synthetic-gallery.json` 位於 0°N 0°E 海上、代號 `999xxxxx`、名稱 `測試…`、`source` 全欄標示 `SYNTHETIC`；其餘幾何由測試內公式產生，無真實界線檔或騎乘座標。
  - **CL-WX-7 (2) 條件核對**：`SegmentTowns` 不保留路線幾何（折線點、補點、測試點、起點），僅保留契約 2 路段端點（`cum_length_m`、`end_lat`、`end_lon`）供 `matches` 核對；端點不出現在 `repr`、錯誤訊息、log、`SegmentArea` 與 `matches` 回傳值中；本 Ticket 未將任何序列化檔納入 git；模組不開檔、不連網、不讀環境變數、不寫 log，無送往第三方之內容。
- **H-4（決策關卡的 fail-closed 語義）**：
  - 對應失敗的點回傳 `()`，對應失敗的路段記 `unmapped_points` 與 `fully_unmapped`／`partially_unmapped`，絕不補預設鄉鎮或產生 PASS（`towns.py:195-203, 455-456, 558-564`）。
  - 邊界（≤ 1 m）、同距離與補點（≤ 100 m）皆採保守方向（全收錄、不漏鄉鎮）。
  - 快照格式不符、非嚴格 JSON、路線與紀錄不符、`SegmentTowns` 結構破損皆整份拒絕且無部分結果；`matches` 不符或型別錯誤一律回傳 `False`（fail closed）。
  - 用語檢查：`towns.py:40-41, 91-93` 明確標示 100 m、1 m、200 m 為本專題設定之啟發式值、未經驗證；未宣稱官方警特報或百分位數。

## 4. 獨立突變驗證（scratch 複本，16/16 皆被抓到）

於本 session 的 agy scratch 目錄（不觸及 worktree 任何檔案）建立複本，逐一對 `src/moto_copilot/routes/towns.py` 植入 16 項 H-4 與 H-2 突變並以 `tests/test_routes_towns.py` 驗證（Baseline：`206 passed in 5.70s`）：

| 編號 | 類別與突變內容 | 結果 | 首批抓到的測試 |
| --- | --- | --- | --- |
| M01 | H-4：將對應失敗點改預設為第一個鄉鎮 | CAUGHT | `test_ac1_the_hand_written_gallery[square outside (far)]` |
| M02 | H-4：放寬 `NEAREST_M` 200 → 250 m | CAUGHT | `test_ac2_199_m_outside_is_the_nearest_township_and_201_m_is_unmapped[-201.0-500.0-expected1]` |
| M03 | H-4：縮小 `NEAREST_M` 200 → 199 m | CAUGHT | `test_ac2_199_m_outside_is_the_nearest_township_and_201_m_is_unmapped[500.0-1199.0-expected4]` |
| M04 | H-4：略過補點（`_between` 直接回傳 `[]`） | CAUGHT | `test_ac3_a_narrow_township_between_two_vertices_1_km_apart_is_found_only_with_added_points` |
| M05 | H-4：放寬 `DENSIFY_M` 100 → 500 m | CAUGHT | `test_ac2_the_settings_are_the_da_values` |
| M06 | H-4：共用邊界點僅取最小代號的一個鄉鎮 | CAUGHT | `test_ac1_the_hand_written_gallery[on the inner ring: both]` |
| M07 | H-4：同距離最近鄉鎮僅取一個 | CAUGHT | `test_ac2_the_same_distance_gives_both_and_a_nearer_one_gives_one` |
| M08 | H-4：even-odd 僅計外環（忽略內環／洞） | CAUGHT | `test_ac1_the_hand_written_gallery[in the inner ring: the enclave only]` |
| M09 | H-4：`_inside` 僅檢第一個 polygon（忽略離島） | CAUGHT | `test_ac1_the_hand_written_gallery[multi-polygon in the island]` |
| M10 | H-4：接受未封閉 ring（接受部分損壞快照） | CAUGHT | `test_ac5_every_format_error_rejects_the_whole_snapshot[a ring not closed (lat)]` |
| M11 | H-4：`_strict_json` 接受 `NaN`/`Infinity` | CAUGHT | `test_serialization_bytes_that_are_not_strict_json_are_refused` |
| M12 | H-4：`matches` 忽略 `end_lat`/`end_lon` 比對 | CAUGHT | `test_dd_wx_7_matches_refuses_another_route[end_lat]` |
| M13 | H-2：`invalid_point` 錯誤訊息帶出座標 | CAUGHT | `test_ac6_no_coordinate_in_errors_reprs_or_logs` |
| M14 | H-2：`SegmentTowns.__repr__` 帶出 `segment_ends` | CAUGHT | `test_ac6_no_coordinate_in_errors_reprs_or_logs` |
| M15 | H-2：`SegmentArea.__repr__` 帶出 `town_codes` | CAUGHT | `test_ac6_no_coordinate_in_errors_reprs_or_logs` |
| M16 | H-2：`ring_not_closed` 錯誤訊息帶出頂點座標 | CAUGHT | `test_ac6_no_coordinate_in_errors_reprs_or_logs` |

## 5. Executor Concerns（C-3～C-7）判定

C-1 與 C-2 已由 Design Authority 裁決為 CL-WX-6 與 CL-WX-7（`derivation-spec-wx.md` §15，commit `8a06498`，run record 事件 185）；以下就 C-3～C-7 判定：

- **C-3（序列化含 `format: "moto-segment-towns/1"` 鍵並提供 `_document` 形式；讀取時核對計數不變條件）**：**Within contract**。與 `moto-town-areas/1`（DD-WX-11）及 `moto-forecast-snapshot/1`（SRC-4）的版本標記一致，提供 `_document` 便於 WX-5 直接嵌入凍結資料檔，計數不變條件則防止讀入不可能狀態（fail closed）。作為資訊傳遞給 WX-5 Executor 即可。
- **C-4（`source` 恰為 7 個鍵，且 `layer` 樣式不在 WX-1 核對）**：**Within contract**。CL-WX-1 明確適用於 DD-WX-11 且 WX-2 AC(1) 要求轉換結果可被 `load_town_areas` 讀入；將 `layer` 樣式核對留在 WX-2 與 CL-WX-2 (2)「假設只在一個地方」一致。作為資訊傳遞給 WX-2 Executor 即可。
- **C-5（座標只接受 JSON 浮點數，拒絕整數）**：**Within contract**。符合 DD-WX-11「數值是有限的浮點數」與 WX-2 以 `repr` 輸出浮點數之約定，採嚴格型別 fail closed。
- **C-6（補點 ≤ 100 m 不保證找到寬度小於 100 m 且路線斜穿的窄鄉鎮）**：**Within contract（規格已知限制）**。屬 DD-WX-1 固定 100 m 門檻之幾何特性，非 WX-1 實作缺陷；`towns.py:40-41` 已如實標示門檻未經驗證。
- **C-7（AC(8) 效能僅以合成方形鄉鎮量測，真實界線檔耗時 NOT VERIFIED）**：**Within contract**。符合 §6.0 禁止使用真實界線檔與 §6.1 AC(8) 合成量測要求；真實資料耗時誠實標示為 NOT VERIFIED。

## 6. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（run record 事件 185）與 Executor 之 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件 | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），本審查者未執行完整套件；由派工者另行於 run record 提供補充證據 | Orchestrator（派工者） |
| 真實國土測繪中心鄉鎮界線檔之對應結果與效能（C-7） | 本 worktree 不含真實界線檔且派工禁止尋取；屬後續 W-RTE-TOWN-CONVERT 與 W-E2-DATA 驗證範圍 | Design Authority（若日後超過門檻或代號不符） |
| 私有騎乘資料（`data/`） | 不在本 worktree 內且禁止存取；WX-1 不需要私有資料 | acceptor（RB-7，若未來需要） |

Verdict: PASS
