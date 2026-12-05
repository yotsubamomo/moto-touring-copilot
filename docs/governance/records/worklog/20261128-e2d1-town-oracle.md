# Worklog — E2D-1：E2 Oracle 的鄉鎮獨立腳本（`experiments/e2_data/town_oracle.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2D-1（W-E2-TOWN 的程式；G2-9），`derivation-e2-stage2-data.md` §3.5，cycle 1 |
| Lane | **Lightweight，必須有 independent audit**（該 record 第 2 節：H-3；§3.5「Audit：必須（H-3）。Reviewer 另核對它沒有複製 WX-1 的程式碼」） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 223 是本次派工；與 WX-4（#67）並行，檔案不重疊。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | 見第 0 節：**H-2 涉及（保守）、H-3 涉及、H-4 涉及**；H-1 不涉及 |
| 狀態 | cycle 1：實作 `bc87784` 完成，fresh LF worktree 的完整 pytest `15712 passed in 482.76s (0:08:02)`（第 8.4 節）：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2、C-4 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `8242198`；工作期間 WX-4 的 Executor 在同一 checkout 加了 `4a70acd`、`01a4649`（只有 `planner/weather.py`、`planner/rule3_provider.py`、它們的測試與 `issue-67.md`，都不是本 work item 的檔）。實作 commit 的 parent 是 `01a4649` |
| 受審 subject | 實作 commit **`bc87784f276731d08d90330760b8f859e6e48529`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 0. 高風險類別的涉及紀錄（`decision-20261117-high-risk-categories.md` 第 4 節第 1 項）

開始時依第 3 節的判定項目逐項記錄；結案前以最終 diff（`01a4649..bc87784`：只有兩個新檔）重新判定，結果相同，沒有新增的類別。

| 類別 | 判定 | 依據（第 3 節的判定項目） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 第 1～7 項都不符合：不讀環境變數、`.env` 或 secrets（AST 與執行時的測試，第 8.2 節）；沒有請求、端點、付費呼叫、log 或憑證模組 |
| H-2 私有騎乘資料與位置 | **涉及（保守判定）** | 3.2 第 1 項的「決定衍生輸出寫到哪裡的程式」：腳本讀凍結路線目錄的路段終點座標（契約 2），寫出衍生的鄉鎮紀錄。E2 的路線是公開地標的路線（D-6、Q-S2-1），所以不一定在範圍內；依第 4 節第 2 項，無法確定時記為涉及。第 4 項（fixture 的座標）不涉及：測試的座標都是 0°N 0°E 附近手寫的合成值。要保護的性質：輸出、錯誤、`repr`、標準輸出不帶出座標（AC(3)） |
| H-3 實驗與宣稱的誠信 | **涉及** | 3.3 第 2 項：E2 Oracle 的輸入（`rule3_table` 的鄉鎮由本腳本產生，BK-4、OR-9）；derivation §8 也把 E2D-1 列為 H-3 |
| H-4 決策關卡的 fail-closed 語義 | **涉及** | 3.4 第 3 項「鄉鎮對應」中處理缺漏與失敗的程式：對應失敗是 `null`＋原因，不補預設的鄉鎮；格式不符整份拒絕 |

H-3 與 H-2、H-4 都涉及，independent audit 本來就是必須（derivation §3.5），判定不改變 assurance。

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 §8.3（W-E2-TOWN）→ `derivation-e2-stage2-data.md` §3.5（E2D-1）。這是 Lightweight work item，契約是 DA 的 derivation 與派工內容（Orchestrator，事件 223）。

| 層 | 檔案 | 識別（SHA-256 是 `git show bc87784:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| 本 work item 的契約 | `docs/governance/records/decisions/derivation-e2-stage2-data.md` v1（`7a23887`）：§1、§2、§3.5、§3.7、§4、§8 | `04647766649487897b739c18d84f2853a400d9870e31b054af81883810135595` |
| 上位的 Spec | SPEC-E2 v1，`derivation-spec-e2.md`：§8.3 的 W-E2-TOWN 列、BK-4、OR-9、CL-E2-7 (b)、CL-E2-10 (i) | `95428563e2b5a22ece3b60b47f7ba8a32cb431f71fa6b8c85ca890c1ee37d256` |
| 輸入格式 | SPEC-WX v1，`derivation-spec-wx.md`：DD-WX-11、CL-WX-1 (2)、CL-WX-2 (2)、CL-WX-4 (4) | `ce1d522f34aae4685cd850b75dd525589d8d92ee56a9d31de1ec521db824957c` |
| 契約 2 的路段 | SPEC-RTE，`derivation-spec-rte.md` SG-6；`contracts/schemas.py` 的 `ROUTE_SEGMENT` | `0e273acf27131507f7d3b59f37736bd304a937828d799abd35c1355fc50c56ed` |
| 第一階段的凍結 | `decision-20261128-spec-e2-phase-acceptance.md` R-S1～R-S9（EF-6 不變、FM-6 不變） | `b6e34d3d5c0fe844bf683869f65c74c44afc43ef100af1ea6c326398c76698e0` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3～5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| E2 的格式常數（唯讀） | `experiments/e2/bank.py`：`TOWN_NULL_REASONS`、`TOWN_RECORD_KEYS`、`MANUAL_CHECKS`、`RULE3_SEGMENT_KEYS`、`FORBIDDEN_KEYS` | `8fd7605a9bc1d76e5eaa9ddb710762c66bf883dafcad20a3c3d30dde0ef8871f` |

`8242198..bc87784` 之間上列的契約檔都沒有變更。

**§3.5 的 AC**（原文的要點）：(1) 合成的多邊形（凸、凹、內環、多個 polygon）與合成路線目錄的每一種情形各有案例，預期值人工寫在測試中；(2) 匯入閉包只有標準函式庫與 `moto_copilot.contracts.freeze_manifest`（AST 與 `-I`）；(3) 輸出沒有座標、確定性；(4) TI-E2-TOWN-FMT：8 位數字的鄉鎮代號、`town_record_ref` 是 `{file, sha256, manual_check}`、`file` 是 `town-record-<route_id>.json`；(5) 不連網、不讀環境變數。

**派工的追加限制**：只用合成資料（代號 `999xxxxx`、0°N 0°E 附近），不讀真實的界線檔、`../src-boundary-raw/` 或任何真實路線；不連網；不得複製 `routes/towns.py`（只能為了理解輸入格式而讀）；突變證據只寫到 scratchpad 或 `tmp_path`；`tmp_path` 在 repo 內外都要通過；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；完整 pytest 在 fresh LF worktree；不碰 WX-4 的檔；`git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId **`a94c41db1b6234b89`**（`agent-a94c41db1b6234b89.meta.json`：`agentType` 是 `gov-executor`，`pickedEffortModel` 是 `claude-opus-5-5`，description「Executor: E2D-1 town oracle」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在 worklog commit 之前觀測到 {(`claude-opus-5-5`, `high`): 117 則}，只有一個元素，等於事件 223 的 mapping（`gov-executor`，O-1）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§3.5 列出的兩個檔）：

- `experiments/e2_data/town_oracle.py`（430 行）：`load_areas`、`load_catalog`、`ray_crossings`、`in_polygon`、`towns_at`、`segment_entry`、`town_record`、`town_record_text`、`town_record_file_name`、`write_town_record`、`town_record_ref`、`record_counts`、`parse_options`、`main`；型別 `Area`、`Areas`、`Catalog`、`TownOracleError`；常數 `RECORD_FORMAT`（`moto-e2-town-record/1`）、`TOWN_NULL_REASONS`、`TOWN_RECORD_KEYS`、`MANUAL_CHECKS`、`RECORD_KEYS`、`SEGMENT_KEYS` 等。匯入：`json`、`math`、`re`、`sys`、`pathlib`、`typing`、`__future__` 與 `moto_copilot.contracts.freeze_manifest`（`parse_strict_json`、`rule_b_sha256`、`write_text_once`）。
- `tests/test_e2_data_town_oracle.py`（777 行）：40 個測試函式，collect 為 **130 個測試**。幾何全部寫在測試檔中（第 5 節的圖），沒有新的 fixture 檔。

**沒有修改**：EF-6（`src/moto_copilot/` 與 `experiments/e2/` 下的 `.py`）、FM-6 的 16 個檔、兩個 `prompts.py`、`experiments/e2/bank.py`（只讀）、WX-4 的檔（`planner/weather.py`、`planner/rule3_provider.py`、它們的測試、`issue-67.md`）、既有測試與 fixture、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub。

**排除**（§3.5、§3.7、§3.8）：真實路線目錄與界線快照的執行（W-E2-TOWN-RUN）、與 WX-1 的人工比較、`no_forecast_location` 的判定與 `rule3_table` 的組裝（W-E2-BANK）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9（檔首、第 2.5～2.6、3.4～3.7、4、5、7 節）；Implementation Profile §3～§5、§9；治理本文 §3.5、§3.7、§3.8；`derivation-e2-stage2-data.md` 全文；SPEC-E2 的 W-E2-TOWN、BK-4、OR-9、CL-E2-7、CL-E2-10 段落；SPEC-WX 的 DD-WX-10、DD-WX-11、CL-WX-1～CL-WX-5、CL-WX-12；SPEC-RTE 的 SG-6 與 DD-RTE-3；`decision-20261128-spec-e2-phase-acceptance.md` 的 R-S1～R-S7 與 EF-6 的範圍；`decision-20261117-high-risk-categories.md` 第 3、4 節；worklog `issue-64.md`（版面）；原始碼（唯讀）：`experiments/e2/bank.py` 的常數與 `_rule3_table_violations`、`_town_record_violations`、`read_catalog`；`contracts/freeze_manifest.py`（`parse_strict_json`、`rule_b_sha256`、`write_text_once`）；`contracts/schemas.py` 的契約 2；`experiments/e2/manifest.py` 的 `CODE_DIRECTORIES`；`tests/test_e2_bank.py` 的匯入閉包測試；`tests/conftest.py`。**`routes/towns.py` 只讀了模組說明與常數、函式的名稱**（第 1～120 行與 `grep` 的函式列表），為了確認 `moto-town-areas/1` 的鍵（`source` 的 7 個鍵）；沒有讀它的點與多邊形的實作（`_inside`、`_distance`、`_locate` 的本體）。
2. 撰寫 `town_oracle.py` 與測試（第 6、7 節）。第一次執行的失敗都是測試本身（第 8.2 節）。
3. Self-verification（第 8 節）：新測試、46 個突變（scratchpad 的複本）、`tmp_path` 在 repo 內外、FM-6、EF-6、私有資料閘門、範圍；fresh LF worktree 的完整 pytest。
4. 本機 commit（實作與測試）`bc87784`，之後本 worklog 的 record-only commit。

## 5. AC 表

測試都在 `tests/test_e2_data_town_oracle.py`；`[n]` 是 parametrize 的案例數。合成的鄉鎮（x 是經度、y 是緯度，度）：`99900001` 方形 x 0.00–0.10、y 0.00–0.10（凸）；`99900002` 方形 x 0.10–0.20（與前者共用 x = 0.10 的邊）；`99900003` U 形 x 0.30–0.60、y 0.00–0.30，缺口 x 0.40–0.50、y 0.10–0.30（凹）；`99900004` 外環 x 0.70–1.00、y 0.00–0.30，內環 x 0.80–0.90、y 0.10–0.20（順時針）；`99900006` 兩個 polygon（主體 x 0.00–0.10、y 0.50–0.60；離島 x 0.30–0.35、y 0.50–0.55）；`99900008` x −0.10–0.00、y −0.10–0.00（只在 (0, 0) 與方形相接）。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) 點 | 凸、凹、內環、多個 polygon、負座標各有在內與在外 | `test_ac1_points_of_the_gallery[17]`（凸：內、北、西；凹：兩臂、底、缺口內是外；內環：環的兩處、洞內是外；多個 polygon：主體、離島、兩者之間、離島北方；負座標；遠處） | PASS |
| (1) 點 | 射線穿越數以人工計數 | `test_ac1_ray_crossings_counted_by_hand`（缺口點 2、臂 3、底 1；洞內：外環 1＋內環 1 → 外；不算內環時是內；西側的點 2） | PASS |
| (1) 點 | 內環被另一個鄉鎮填滿；洞中的另一個 polygon；重疊 | `test_ac1_a_township_filling_the_hole_gets_the_point_and_the_ring_town_does_not`；`test_ac1_a_hole_in_one_polygon_does_not_cut_the_towns_other_polygon`（even-odd 以 polygon 為單位）；`test_ac1_overlapping_townships_both_get_the_point` | PASS |
| (1) 點 | 邊上的點依半開的規則；共用邊只屬於一個 | `test_ac1_points_exactly_on_a_boundary_follow_the_half_open_rule[6]`（西、南邊在內；北、東邊在外；x = 0.10 的共用邊只屬於東側；(0, 0) 只屬於方形） | PASS |
| (1) 點 | 沒有最近鄉鎮、沒有容差 | `test_ac1_no_nearest_township_and_no_tolerance`（北邊外約 1 cm、南邊外約 1 cm 都是對應失敗） | PASS |
| (1) 點 | 外框的篩選不改變結果 | `test_ac1_the_box_check_never_changes_a_result`（41 × 41 個格點與不篩選的 brute force 逐點相同） | PASS |
| (1) 路線 | 合成路線目錄的每一種情形，預期值人工寫出 | `test_ac1_one_way_route_segment_by_segment`（11 段：兩個鄉鎮、只有前一端對到（`partially_unmapped`）、兩端都失敗（`outside_boundaries`）、缺口內、凹形、洞內、內環的鄉鎮、多個 polygon、離島與之間）；`test_ac1_round_trip_codes_are_sorted_and_the_turnaround_end_is_shared`（代號依代號排序、不依行進順序；折返點是兩段共用的端點）；`test_ac1_segment_0_uses_only_its_own_end`；`test_ac1_segment_on_overlapping_townships_lists_both_and_is_not_partial`；`test_ac1_an_unmapped_segment_never_gets_a_default_township`（H-4；也不寫 `no_forecast_location`）；`test_ac1_cum_length_and_seg_index_are_copied_from_the_catalog` | PASS |
| (1) 補充 | 輸入格式：拒絕整份，沒有部分結果 | `test_format_every_snapshot_error_rejects_the_whole_file[30]`（頂層、`source`、`format`、`towns` 的空、非清單、未排序、重複；town 的多、缺鍵；代號 7 位、9 位、含字母、全形、數字型別；名稱空、`county_code` 型別；polygons、polygon 空；3 點的 ring；外環、內環未封閉；點的元素數、整數、bool、字串、null；經度、緯度、離島的點超出範圍）；`test_format_bytes_that_are_not_strict_json_are_refused[6]`（BOM、重複鍵、NaN、`1e999`、不完整、非 UTF-8）；`test_format_only_bytes_are_taken`；`test_format_range_limits_are_accepted`（CL-WX-4 (4)）；`test_format_every_catalog_error_is_refused[21]`；`test_format_catalog_with_integer_coordinates_is_read`；`test_format_wrong_call_types_are_refused` | PASS |
| (2) | 匯入閉包只有標準函式庫與 `freeze_manifest`（AST 與 `-I`） | `test_ac2_imports_only_the_standard_library_and_freeze_manifest`（AST：匯入恰為 8 個，都是 stdlib，另加 `moto_copilot.contracts.freeze_manifest`）；`test_ac2_no_dynamic_import_and_no_product_module_name`（沒有 `__import__`、`importlib`、`exec`、`eval`、`os`、`environ`、`getenv`、`socket`、`urllib`、`http`、`subprocess`、`logging`；字串中沒有 `moto_copilot.<產品模組>`）；`test_ac2_fresh_isolated_import_loads_no_product_module`（`python -I`、只有 `SYSTEMROOT` 的環境：載入的 `moto_copilot*` 只有 `moto_copilot`、`moto_copilot.contracts` 與其子模組，沒有 `routes`、`routing`、`sources`、`pace`、`validator`、`planner`、`ingest`、`plan`、`kb`，也沒有 `socket`、`urllib.request`、`http.client`、`logging`、`anthropic`）；`test_ac2_no_identifier_of_wx1_is_used`（粗略的複製檢查：WX-1 的公開與內部名稱都不出現） | PASS |
| (3) | 輸出沒有座標 | `test_ac3_the_record_has_no_coordinate`（三個特殊位數的端點的 `repr` 與 6～4 位小數都不在紀錄中；鍵只有 `RECORD_KEYS`＋`SEGMENT_KEYS`，與 `bank.FORBIDDEN_KEYS` 不相交）；`test_ac3_errors_and_reprs_have_no_coordinate`（快照的範圍外、外環與內環未封閉、代號錯誤；路線目錄的範圍外；`towns_at` 的範圍外；`Catalog`、`Areas`、`Area` 的 `repr`／`str`：不含座標、鄉鎮名稱或代號）；`test_ac3_record_text_refuses_a_changed_shape`（多出 `end_lat` 或 `lat` 的鍵就拒絕寫出） | PASS |
| (3) | 確定性：同一輸入兩次位元相同 | `test_ac3_the_same_input_twice_gives_the_same_bytes`（兩次讀取與產生的位元相同、LF、最後換行；兩個輸入雜湊是規則 B）；`test_ac3_written_file_is_the_text_and_is_never_overwritten`（寫出的位元等於文字；SHA-256 是規則 B；第二次寫出拒絕、原檔不變；目錄不存在時拒絕） | PASS |
| (4) | TI-E2-TOWN-FMT：8 位數字的代號、`town_record_ref` 的形狀、檔名 | `test_ac4_constants_are_the_bank_values`（`TOWN_NULL_REASONS`、`TOWN_RECORD_KEYS`、`MANUAL_CHECKS` 等於 `bank.py`；`SEGMENT_KEYS` 等於 `RULE3_SEGMENT_KEYS` 減 `after_turnaround`）；`test_ac4_every_code_in_a_record_is_8_digits_and_a_bank_town_code`；`test_ac4_record_segments_fit_the_bank_rule3_table`（紀錄的路段加上 `after_turnaround` 與合成的預報，通過 `bank._rule3_table_violations`，含 CL-E2-7 (b)）；`test_ac4_town_record_ref_has_the_bank_shape`（通過 `bank._town_record_violations`）；`test_ac4_town_record_ref_refuses_bad_values[7]`（`corrected`、未知的值、大寫、長度、目錄、其他檔名、GPX）；`test_ac4_file_name_is_town_record_route_id`；代號語法也在 `test_format_every_snapshot_error_rejects_the_whole_file` 的 5 個案例 | PASS |
| (5) | 不連網、不讀環境變數 | autouse fixture：socket 的連線與 `getaddrinfo` 使測試失敗；`test_ac5_the_module_reads_no_environment_and_opens_no_socket_while_running`（`os.environ`、`os.getenv` 被替換成會失敗的物件時，命令列完整執行）；AST 與 `-I`（AC(2)） | PASS |
| (5) 補充 | 命令列 | `test_ac5_command_line_writes_the_record_and_prints_counts_only`（標準輸出只有檔名、SHA-256 與計數，不含路徑）；`test_ac5_command_line_refusals[5]`（快照雜湊不符、目錄檔名不符、檔名與 `route_id` 不符、檔已存在（原檔不變）、讀不到）；`test_ac5_command_line_usage_errors[6]` | PASS |

## 6. 介面與紀錄的格式

| 名稱 | 作用 |
| --- | --- |
| `load_areas(raw: bytes) -> Areas` | `moto-town-areas/1`：頂層恰為 `format`、`source`、`towns`；`source` 必須是物件（內容不使用，以檔的 SHA-256 記錄）；town 恰為 5 個鍵，`town_code` 8 位數字，名稱與 `county_code` 是非空字串；ring 至少 4 點、首尾相同、座標是有限的浮點數、經度 −180～180、緯度 −90～90；`towns` 依代號排序、不重複。任何不符整份拒絕。`Areas.sha256` 是規則 B |
| `load_catalog(raw: bytes) -> Catalog` | BK-6 的 4 個鍵；`route_id` 的語法、`catalog_version` 非空、`n_segments` 等於路段數；每段恰為契約 2 的 7 個鍵、同一 `route_id`、`seg_index` 是位置、`cum_length_m` 正而遞增、端點是範圍內的有限數。`Catalog.sha256` 是規則 B |
| `ray_crossings`、`in_polygon`、`towns_at(areas, lat, lon)` | 第 7 節 D-1、D-2 |
| `town_record(catalog, areas) -> dict` | 紀錄（下列格式） |
| `town_record_text`、`write_town_record(out_dir, record)` | 固定鍵序、兩格縮排、LF、最後換行；`write_text_once`（不覆寫）；回傳檔名與規則 B 的 SHA-256 |
| `town_record_ref(file, sha256, manual_check)` | BK-4 的 `{file, sha256, manual_check}`；`manual_check` 只接受 `consistent`（D-6） |
| `main(argv)` | `--catalog`、`--areas`、`--areas-sha256`、`--out-dir` 各一次；標準輸出只有檔名、SHA-256 與計數；拒絕時 exit 2，訊息是固定的原因 |

紀錄 `town-record-<route_id>.json`（格式 `moto-e2-town-record/1`）：

```json
{"format": "moto-e2-town-record/1", "route_id": "RS-…", "catalog_version": "cat-…",
 "catalog_sha256": "<目錄檔的規則 B>", "areas_sha256": "<鄉鎮快照的規則 B>", "n_segments": 2,
 "segments": [{"seg_index": 0, "cum_length_m": 1000.0, "towns": ["99900001"], "town_null_reason": null,
               "partially_unmapped": false}, …]}
```

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **even-odd 的寫法**：從點向經度增加的方向射出；一條邊在恰好一端的緯度大於點的緯度時（`(y1 > lat) != (y2 > lat)`）才計數，且交點的經度大於點的經度。一個 polygon 的所有 ring 的穿越數相加，奇數是內。點恰在邊上時由這個半開的規則決定，不另設容差：軸向的方形，西、南邊在內，東、北邊在外，所以兩個鄉鎮的共用邊上的點只屬於其中一個 | §3.5「even-odd，含內環」；「刻意保持簡單、可人工核對」；WX-1 的 1 m 容差不採用（§3.5、§4「算法刻意不同」） |
| D-2 | **一點在兩個鄉鎮的多邊形內時兩者都採用**（排序）。真實的界線檔預期沒有重疊；有的話，結果把兩者都列出，由 W-E2-TOWN-RUN 的人工比較看到 | §3.5「點在某鄉鎮的多邊形內就屬於它」的字面讀法：屬於每一個包含它的鄉鎮。C-2 交 DA 確認 |
| D-3 | **`partially_unmapped` 的門檻**：路段的點中至少一個對到、至少一個沒有對到時為 true（本規則每段只有兩點，即「一端對到、另一端沒有」）；全部沒有對到時 `towns: null`、`outside_boundaries`、false；第 0 段只有一點，永遠是 false | CL-E2-7 (b)「對應失敗的門檻屬 W-E2-TOWN」；DD-WX-3 的同一個意思（部分失敗）。C-4 交 DA 確認（TI-E2-TOWN-FMT 的結束） |
| D-4 | **外框的篩選**：每個 polygon 以所有 ring 的外框先篩選；點在外框外時穿越數必為偶數，所以結果不變（測試以 brute force 核對） | 只為了速度；不改變結果，不是最近鄉鎮的規則 |
| D-5 | **紀錄格式**：§3.5 寫明紀錄的內容（每段的代號或 `null` 與原因、`partially_unmapped`），沒有寫明鍵；本 Executor 定為第 6 節的格式：路段的鍵是 `RULE3_SEGMENT_KEYS` 減 `after_turnaround`（`after_turnaround` 屬 W-E2-BANK），另加 `format`、`route_id`、`catalog_version` 與兩個輸入的規則 B 雜湊，使紀錄能追溯到它的輸入。不用 `bank.FORBIDDEN_KEYS` 中的鍵（例如 `file`、`lat`） | §3.5 的 AC(3)、AC(4)；BK-4 的 `rule3_table`；規則 B（§2：凍結資料在版控外） |
| D-6 | **`town_record_ref` 的 `manual_check` 只接受 `consistent`**：§3.7「不一致時不修正（`corrected` 不使用）」 | §3.7。不一致的路線該填什麼沒有寫定：C-1 交 DA |
| D-7 | **快照的座標只接受浮點數**（`1` 拒絕、`1.0` 接受），路線目錄的座標接受整數與浮點數 | DD-WX-11「數值是有限的浮點數」；契約 2 的 `number`。與 WX-1 的 C-5 相同的讀法 |
| D-8 | **`source` 只核對是物件**，不核對它的 7 個鍵：Oracle 不使用它；快照的版本由命令列必填的 `--areas-sha256` 核對（W-E2-TOWN-RUN 給 `town-areas-20261128.json` 的 `4cb2270d…fb77`） | §3.5 只要求讀 DD-WX-11 的 JSON；fail-closed 的對象是 Oracle 使用的部分；版本以規則 B 的雜湊固定 |
| D-9 | **命令列不用 `argparse`**：`argparse` 在 `add_argument` 時建立 help formatter，會讀 `COLUMNS`（環境變數）；改為手寫的四個選項的解析 | AC(5)「不讀環境變數」；突變 IN-03 |
| D-10 | **錯誤訊息**：固定的原因與位置（`segment <n>`），不含座標、名稱、代號或路徑；命令列只印固定的原因 | AC(3)；H-2 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 沒有讀取的來源

- 沒有讀取 `../src-boundary-raw/`、`../e2-freeze-data/`、真實的界線檔或其轉換結果、任何真實的路線目錄或快照；測試的多邊形與路線都是在測試檔中手寫的。
- `routes/towns.py`：只讀了說明、常數與函式名稱（第 4 節第 1 項），沒有讀點與多邊形的實作。

### 8.2 新測試與突變

- `tests/test_e2_data_town_oracle.py`：**`130 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) 一處 `towns_at` 的引數把經度、緯度寫反；(b) 合成的 U 形與內環是模組層級的 list，格式測試的突變改到了它們，使之後的測試失敗——改為每次深拷貝；(c) AST 的禁用名稱中的 `compile` 與 `re.compile` 衝突，移除；(d) 座標洩漏的檢查原本包含「小數點後的位數」這種過寬的形式（`0.15` 的 `15` 出現在雜湊中），改為 `repr` 與 6～4 位小數，並把端點改為特殊位數的值。實作的修改：命令列由 `argparse` 改為手寫的解析（D-9），`towns_at` 加上引數的核對，寫出失敗的 `OSError` 改為固定的原因。
- **`tmp_path` 的位置**：預設的位置（repo 之外）`130 passed`；以 `--basetemp tests/.basetemp-e2d1`（repo 之內，執行後刪除）`130 passed`。
- **突變**：`…/scratchpad/e2d1/mutate.py`（SHA-256 `8a2da7ce823ef7c3c978f58121611b46ac6be27d39af2daae7893d735378aaa8`）把 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/contract_v02/`、本測試檔、`experiments/e2/bank.py` 與 `town_oracle.py` 複製到 scratchpad（`…/e2d1/work/`），只在**複本**的 `town_oracle.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_e2_data_town_oracle.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** BASE（未突變的複本）`130 passed`；M00（匯入時拋例外）被抓到，證明測試載入的是複本；複本的 SHA-256 等於主 checkout 的 `town_oracle.py`（`bfe9c188…0166`）。
- 結果：**46 個突變全部被抓到**（H-4／H-3 34 個、H-2 9 個、獨立性 3 個）。第一輪有 2 個沒有被抓到：H2-07（代號錯誤的訊息帶出鄉鎮名稱：原測試沒有代號錯誤的案例）與 H2-09（ring 未封閉的訊息帶出第一點：原測試改的是最後一點，而第一點是 `(0.0, 0.0)`）。在 `test_ac3_errors_and_reprs_have_no_coordinate` 加入代號錯誤、外環第一點與內環最後一點的案例後重跑，46 個全部被抓到。證據：`…/scratchpad/e2d1/mutation-results.json`（SHA-256 `7dfe924ba56043294a160c913bb71ae5bbc74c1c77fda209d8baae1a14a89b04`）。這些檔不進 git。

| # | 突變（H-4／H-3） | # | 突變（H-4／H-3） |
| --- | --- | --- | --- |
| H4-01 | 洞內的點算在內（只算外環） | H4-18 | 快照的座標範圍不核對 |
| H4-02 | 沒有 polygon 包含時取最近的鄉鎮 | H4-19 | 接受未排序的 `towns` |
| H4-03 | 邊上的點兩側都算（容差） | H4-20 | 接受重複的代號 |
| H4-04 | 拿掉 `partially_unmapped`（永遠 false） | H4-21 | 接受 town 多餘的鍵 |
| H4-05 | 全部失敗的路段也標 `partially_unmapped` | H4-22 | 接受 3 點的 ring |
| H4-06 | 對應失敗的路段給預設的鄉鎮 | H4-23 | 不用嚴格 JSON（重複鍵、NaN、`1e999`） |
| H4-07 | 路段只用自己的終點 | H4-24 | 目錄的 `seg_index` 不核對 |
| H4-08 | 第 0 段也用最後一段的終點（索引 −1） | H4-25 | 接受其他路線的路段 |
| H4-09 | 代號依行進順序、不排序 | H4-26 | 接受不遞增的 `cum_length_m` |
| H4-10 | 只取第一個包含該點的鄉鎮 | H4-27 | `n_segments` 不核對 |
| H4-11 | 只看鄉鎮的第一個 polygon | H4-28 | 目錄接受 bool 座標 |
| H4-12 | 半開的規則改為 `>=` | H4-29 | 紀錄檔被覆寫 |
| H4-13 | 射線改向經度減少的方向（邊的規則反轉） | H4-30 | 命令列不核對快照的 SHA-256 |
| H4-14 | 寫成 `no_forecast_location` | H4-31 | 命令列不比較檔名與 `route_id` |
| H4-15 | 接受 7 位數的代號 | H4-32 | `town_record_ref` 接受 `corrected` |
| H4-16 | ring 的封閉不核對 | H4-33 | `areas_sha256` 不是輸入位元組的規則 B |
| H4-17 | 快照接受整數與 bool 座標 | H4-34 | 外框篩選錯誤（只用外框的西半） |

| # | 突變（H-2 與獨立性） | # | 突變（H-2 與獨立性） |
| --- | --- | --- | --- |
| H2-01 | 紀錄以 `cum_length_m` 帶出端點的緯度 | H2-07 | 代號錯誤的訊息帶出鄉鎮名稱 |
| H2-02 | 紀錄多一個鍵（`end`） | H2-08 | 命令列印出輸出目錄 |
| H2-03 | 快照的錯誤訊息帶出點 | H2-09 | ring 未封閉的訊息帶出第一點 |
| H2-04 | 目錄的錯誤訊息帶出端點 | IN-01 | 匯入產品模組 `moto_copilot.routes` |
| H2-05 | `Catalog` 的 `repr` 顯示第一個端點 | IN-02 | 讀環境變數 |
| H2-06 | `towns_at` 的錯誤訊息帶出點 | IN-03 | 使用 `argparse`（讀 `COLUMNS`） |

### 8.3 FM-6、EF-6 與兩個 `prompts.py`

| 核對 | 結果 |
| --- | --- |
| `freeze_manifest.code_fingerprint(repo_root)` 與 `experiments/freeze/FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| EF-6（`experiments/e2/manifest.py` 的 `CODE_DIRECTORIES` 是 `src/moto_copilot`、`experiments/e2`；`_CODE_PATH` 要求 `experiments/e2/` 之後接 `/`） | `experiments/e2_data/` 不在其中；`git diff --name-only 01a4649 bc87784` 只有本 work item 的兩個新檔，沒有 `src/` 或 `experiments/e2/` 的檔 |
| 兩個 `prompts.py`、`bank.py` | 沒有修改；`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 等在完整 pytest 中通過 |

### 8.4 完整 pytest（fresh LF worktree）

- **權威的執行**：以 `git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/e2d1wt bc87784` 建立的 fresh worktree（repo 之外；scratchpad 下的路徑太長，`git worktree add` 回報 `Filename too long` 而沒有建立，改用較短的暫存路徑）；`git ls-files --eol` 兩個新檔都是 `i/lf w/lf`，worktree 的 `git status --short` 是空的。
- 環境：離線的 venv（`.venv/Scripts/python.exe -m venv --without-pip …/scratchpad/e2d1/venv`），`main-venv.pth` 指向主 `.venv` 的 `Lib/site-packages`；以該 venv 核對 jsonschema 4.26.0、pytest 9.2.0、streamlit 1.67.0。預設的 temp root（repo 之外）。
- 指令（cwd 是 worktree）：`…/e2d1/venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`；2026-11-28T16:02:49+08:00 開始、16:10:53 結束。結果：**15712 passed in 482.76s (0:08:02)**，exit 0；輸出中沒有 FAILED、ERROR、skipped、xfail。輸出檔 `…/scratchpad/e2d1/full-pytest.txt`（SHA-256 `f2c6f33003d045b313b26566f89b2ff3dbe88a7a7859c1804e13f6cb6c706ffd`，不進 git）。
- 執行之後 worktree 的 `git status --short` 仍是空的；以 `git worktree remove` 移除，`git worktree list` 中已沒有它。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 範圍與換行

- `git diff --name-only 01a4649 bc87784`：只有 `experiments/e2_data/town_oracle.py`、`tests/test_e2_data_town_oracle.py`（§3.5 列出的兩個檔）；本 worklog 在之後的 record-only commit。
- 換行：commit 中是 LF（`git ls-files --eol`：兩個檔都是 `i/lf`；LF worktree 中是 `w/lf`）。

### 8.6 H-2、H-3、H-4 的 self-verification

**H-2**
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 測試的座標都是手寫的合成值：合法的點與多邊形在 0°N 0°E 附近（|緯度|、|經度| ≤ 1.0），另有 CL-WX-4 (4) 的 ±180／±90 極值案例與範圍外的拒絕案例（例如緯度 90.5、95.0，經度 200.0），代號 `999xxxxx`，名稱 `測試…`；沒有取自真實的界線檔、路線或私人地點。
- 輸出：紀錄的鍵只有代號、計數、`cum_length_m`、`route_id`、`catalog_version` 與雜湊；`repr` 只有計數與 `route_id`；錯誤訊息是固定的原因；命令列只印檔名、雜湊與計數（AC(3)；H2-01～H2-09）。
- 模組不讀環境變數、不連網；只開呼叫者給的路徑。

**H-3**
- 獨立性：匯入只有標準函式庫與 `freeze_manifest`（AST、`-I`；IN-01）；沒有使用 WX-1 的名稱；算法與 WX-1 刻意不同（只用兩個端點、沒有最近鄉鎮、沒有補點、沒有邊的容差）。OR-9 的限制照舊：共用的是資料（路線目錄、鄉鎮快照）。
- 測試的預期值都在測試檔中由圖人工寫出，不由受測模組計算；brute-force 的比較只用來確認外框不改變結果。
- 沒有任何 E2 的結果；本 work item 沒有執行真實資料（W-E2-TOWN-RUN 才執行）。

**H-4**
- 對應失敗不補值：沒有點對到時 `towns: null`、`outside_boundaries`；部分失敗時 `partially_unmapped`；永遠不寫預設的鄉鎮，也不寫 `no_forecast_location`（H4-02、H4-04～H4-06、H4-14）。
- 格式不符整份拒絕，不略過（H4-15～H4-28）；寫出不覆寫（H4-29）；命令列核對快照的雜湊與目錄的身分（H4-30、H4-31）。

### 8.7 私有資料、憑證與外部活動

- 沒有讀取、列出或搜尋 `data/`、`.env`、`../src-boundary-raw/`、`../e2-freeze-data/`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；沒有在 repo root 執行 `ls`；搜尋都指定 `src/`、`tests/`、`docs/`、`experiments/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：independent audit 一次（`derivation-e2-stage2-data.md` §2、§3.5：H-3；Reviewer 另核對沒有複製 WX-1 的程式碼），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。**
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **不一致的路線的 `manual_check`**：§3.7 說不一致時不修正、`corrected` 不使用，而 `MANUAL_CHECKS` 只有 `consistent` 與 `corrected`；W-E2-TOWN-RUN 判為不一致、但仍出「不一致不影響結果」的題的路線，它的 `town_record_ref.manual_check` 該填什麼沒有寫定。本 Executor 的 `town_record_ref` 只接受 `consistent`（D-6），沒有猜第三個值 | **Design Authority**（W-E2-TOWN-RUN／W-E2-BANK 之前） |
| **C-2** | **重疊的鄉鎮兩者都採用**（D-2）：字面讀法；WX-1 也是全部採用。若 DA 的意思是重疊應拒絕（資料錯誤），需要改成 fail closed | **Design Authority**（確認） |
| C-3 | **邊上的點與 WX-1 不同**（D-1）：本腳本的共用邊上的點只屬於一個鄉鎮，WX-1 在 1 m 內兩者都採用；端點恰在界線附近時 W-E2-TOWN-RUN 會看到不一致，依 §3.7 處理 | Design Authority（資訊；預期的差異） |
| **C-4** | **`partially_unmapped` 的門檻**（D-3）：「至少一點對到、至少一點沒有」；這是 CL-E2-7 (b) 留給 W-E2-TOWN 的門檻，也是 TI-E2-TOWN-FMT 的一部分 | **Design Authority**（確認，TI-E2-TOWN-FMT 的結束） |
| C-5 | **紀錄格式 `moto-e2-town-record/1`** 由本 Executor 定（D-5）；W-E2-BANK 依它組出 `rule3_table`（加 `after_turnaround` 與預報） | Reviewer；W-E2-BANK 的 Executor（資訊） |
| C-6 | **真實資料沒有執行**：真實快照的讀入、耗時與結果 **NOT VERIFIED**（本 work item 禁止讀真實檔；W-E2-TOWN-RUN 執行） | Orchestrator（資訊） |
| C-7 | **並行的 commit**：工作期間 WX-4 加了 `4a70acd`、`01a4649`；本 work item 的 commit 只含自己的兩個檔 | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-E2-TOWN-RUN（依賴 W-E2-DATA-RUN 的路線目錄） | Orchestrator |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts 與 commit

- 新增（實作 commit `bc87784`；SHA-256 是 `git show bc87784:<path> | sha256sum`，LF）：
  - `experiments/e2_data/town_oracle.py`：`bfe9c188bee4d2d02cd9d7b8c49342e8b2c8a50e66dcf11b53aada26be4d0166`
  - `tests/test_e2_data_town_oracle.py`：`074cb55b83cbacb4ec384724a11dbb071bd6d4f66be6fa5faf8a750664663571`
- 新增：本 worklog `docs/governance/records/worklog/20261128-e2d1-town-oracle.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`bc87784f276731d08d90330760b8f859e6e48529`（parent `01a4649`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -m … -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、WX-4 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有執行真實資料、沒有產生任何真實的鄉鎮紀錄、沒有與 WX-1 的結果比較（W-E2-TOWN-RUN）。
- 沒有修改 EF-6、FM-6、`bank.py`、WX-4 的檔或任何治理檔案。
- 沒有 independent audit（第 9 節）；本 worklog 的 PASS 是 self-verification 的結果，不是 audit 的 verdict。
- 沒有 push、PR 或 GitHub 寫入。
