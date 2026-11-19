# Worklog — Issue #25（SPEC-RTE RTE-2）檢查點與路線目錄（`src/moto_copilot/routes/checkpoints.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #25（SPEC-RTE RTE-2），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(9) 與 R-25-1 都有測試證據（第 6 節 E-2），pytest `4716 passed`。Concerns 都不阻擋（第 7 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `2b18295`；實作 commit `8cc1e7a70824128a6ecdd49c4c89579f186337f1（`8cc1e7a`）`。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **Ticket**：Issue #25 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-25-body.md`）以 `sha256sum` 重算為 `36cb0e9cdf86ebdcd7642829deada8e46bcaa3027ef826d61d40c10037ecc984`，等於派工內容所述 run record 第 4 節的值；內文的第 6.0、6.2 節與 `derivation-spec-rte.md` 的同名節相同（Issue 引用 commit `457146d`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`，BASE `2b18295` 的內容）：第 4.1 節 DD-RTE-1～DD-RTE-3、第 4.3 節 RC-1～RC-4、第 4.4 節 FP-1～FP-7、第 4.5 節 WP-1～WP-4、第 4.6 節 CN-1～CN-4、第 4.9、4.10 節；第 6.0 節（禁令、E-1～E-7）；第 6.2 節（範圍 (a)～(h)、AC(1)～(9)、排除、依賴、高風險類別 H-2、H-3、H-4）；第 13 節 CL-RTE-1～CL-RTE-4。
- **契約的一部分（派工內容指定）**：`decision-20261119-issue26-qda.md` 第 2.2 節（CL-RTE-1）與第 3 節的 **R-25-1**；`decision-20261119-issue26-qda3.md` 第 3 節（CL-RTE-3，特別是第 1、3 項）；`decision-20261120-issue26-qda4.md` 第 3 節（CL-RTE-4，特別是第 1、4 項）。
- **依賴（引用，不修改）**：RTE-1 `routes/segmenting.py`（`segment_route`、`SegmentedRoute`、`SegmentedLeg`、`SegmentingError`；#24 的 C-24-2、C-24-3）；SPEC-R1 的 `routing.AdoptedRoute`、`AdoptedLeg`、`get_route`、`routing.adoption.nearest_on_shape`、`sha256_hex`；契約 2 的 `validate_route_catalog`；`ingest.geometry.GeoPoint`。參考做法（只讀）：已結案的 `routes/coverage.py` 的 `_call`／`_detached`／公開函式包裝。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§3.4（H-4）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a267c3c7341a6b040.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #25 RTE-2」。
- Executor 自行觀測：agentId `a267c3c7341a6b040`，實作 commit 之後的觀測：(`claude-opus-5-5`, `high`) 203 則，集合有 1 個元素。 **這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3 第 3.4～3.6、7 節與其餘相關段落、impl-default v2 §3～§5、治理 §3.5、§3.7、§3.8；SPEC-RTE 全文；Issue #25 原文（核對雜湊）；三份 #26 的 DA decision records；高風險類別 record §3.2～§5；worklog `issue-24.md`（格式）。程式：`routes/segmenting.py`、`routes/coverage.py`、`routes/__init__.py`、`routing/__init__.py`、`routing/source.py`（`AdoptedRoute`、`AdoptedLeg`、`get_route`）、`routing/adoption.py` 的 `_plane`、`nearest_on_shape`、`offset_reasons`、`routing/snapshot.py` 的 `OFFSET_LIMIT_M`、`routing/canonical.py`、`ingest/geometry.py` 的 `GeoPoint`、`ingest/segments.py` 的 `haversine_m`、`contracts/schemas.py`、`contracts/validate.py` 的 `validate_route_catalog`；測試 `tests/test_routes_segmenting.py`、`tests/test_routing_engine.py` 的合成 helper、`tests/routing_synthetic.py`、`tests/conftest.py`。
2. 新增 `src/moto_copilot/routes/checkpoints.py`（第 4 節的決定）；在 `routes/__init__.py` 只增加匯出（`CatalogError`、`RouteCatalog`、`build_catalog`；模組說明與既有名稱不變）。
3. 新增 `tests/test_routes_checkpoints.py`（65 個測試函式，參數化後 305 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：兩輪。第一輪 53 種，48 種被抓到，漏網 5 種：M07（回程與去程在折返邊界上的次序對調；原測試的兩個途經點同名，看不出差別）、M21（`_call` 改成 `raise … from exc`；外層的 detach 把它遮住）、M44（突變本身太弱：`value + 0.0` 已得到內建 float）、M34 與 M52（等價）。補上：折返邊界的測試改用不同名稱與 3 座站、直接測 `_call`、數值子類別覆寫算術與比較；並把種類判定改為 `type()`（D-25-14）、加入 13 個讀取點 × 10 種例外的矩陣。第二輪 56 種（加上 M53～M55「改回 `isinstance`」，M44 改為直接保留呼叫者的物件），54 種被抓到，只剩 M34、M52 兩種等價突變
5. 全套 pytest：`4716 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `8cc1e7a`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 3 個檔案，不含 `.env`、GPX、`data/` 或測試的暫存檔；三個檔案在 index 中都是 LF（`git ls-files --eol`）。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何腳本；沒有發出網路請求（測試中所有 socket 呼叫都被替換為失敗）。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-25-1 | **介面**：`build_catalog(route, category_scheme, *, stations, station_snapshot_version, waypoints=None, name=None) -> RouteCatalog`。`stations` 是 keyword-only 而且**沒有預設值**（不傳時是 Python 的 `TypeError`；傳 `None` 是 `CatalogError(invalid_stations)`）。`waypoints`、`name` 的預設 `None` 表示「沒有提供」：`target_gpx` 必須是 `None`（RC-2、WP-1），`routing` 時 `None` 是錯誤 | 範圍 (g)；FP-1「沒有預設值」；RC-2；WP-1；CS-2 的輸入清單（加油站、快照版本、途經點、名稱） |
| D-25-2 | **加油站與途經點的容器**：清單是 `list` 或 `tuple`；每一筆是 `collections.abc.Mapping`，只以 `key in record` 與 `record[key]` 讀 FP-1 的五個鍵（途經點三個）；不迭代、不量長度、不讀其他鍵（FP-1「即使存在也不讀」）。途經點是方向 → 清單的 `Mapping`，只用 `len`、`in` 與 `[]`（以本模組的方向字串）。SPEC 沒有寫容器的型別；這是 HOW 的選擇，G-SRC 依 FP-1 提供欄位時以 mapping 交給本函式（TI-RTE-SRC-1；C-25-1） | FP-1、WP-1；CL-RTE-3 第 3 項「欄位或鍵不存在」 |
| D-25-3 | **值的型別**：`station_ref` 非空字串；`name` 非空字串或 `None`（途經點的 `name` 不可 `None`）；`lat`、`lon` 是 `int` 或 `float`（`bool` 不算），有限，−90～90、−180～180；`on_freeway` 必須是 `bool`（`0`、`1`、字串、`None` 都是錯誤）。字串含 lone surrogate 時是錯誤（無法寫成 SPEC-001 §2 的 UTF-8 正規化 JSON，`catalog_version` 無法計算）。`station_ref` 的唯一性對整份清單檢查，包含國道服務區與遠離路線的站 | FP-1；WP-1；RC-3 |
| D-25-4 | **呼叫者物件的讀取（R-25-1、CL-RTE-1、CL-RTE-3、CL-RTE-4）**：與 `coverage.py` 相同的結構。每一個對呼叫者物件的操作都在 `_call(固定原因, 固定說明, reader, ...)` 中執行；reader 只做讀取並回傳**本模組自己的純值**（`str.__str__`、`int.__int__`、`float.__float__` 的複本，與 `("kind", value)` 標記），從不拋出本模組的錯誤；`_call` 把 reader 拋出的任何 `Exception`（含呼叫者自建的 `CatalogError`、`SegmentingError` 與其子類別）換成全新的 `CatalogError`，原因是該階段的常數，在 `except` 區塊結束之後才拋出。本模組的檢查只對純值執行。公開函式 `build_catalog` 攔截 `CatalogError`／`SegmentingError` 後清除 `__cause__`、`__context__`，在處理該物件的 handler 內重新拋出，所以呼叫端正在處理例外時，新錯誤也不帶它。不依例外型別判斷來源；不攔截非 `Exception` 的 `BaseException`。`in` 回報 False 時是缺欄位（錯誤、整個建立失敗），呼叫者 mapping 內部吞掉的例外不可觀察（CL-RTE-3） | CL-RTE-1 第 2～4 項；CL-RTE-3 第 1、3、4 項；CL-RTE-4 第 1、4 項；派工內容的「重要經驗」 |
| D-25-5 | **路線的讀取**：`AdoptedRoute` 不在 CL-RTE-1 的要求內（第 4 項），但本模組仍以 `_call(invalid_route, ...)` 把它讀成純值，重建一個只含純字串與 `GeoPoint(float, float)` 的 `AdoptedRoute` 複本，RTE-1 的 `segment_route` 與投影都只用這個複本。理由：(1) 投影使用的點與 RTE-1 切段的點是同一組值（呼叫者的點物件即使每次讀取回傳不同的值，也不會使兩者不一致）；(2) RTE-1 在複本上執行時沒有呼叫者的程式碼，所以它拋出的 `SegmentingError` 確定來自 RTE-1 自己，可以原樣（detach 後）向外，保留 RTE-1 的原因代碼；(3) RTE-1 在純值上拋出的其他例外（R1-24-N01：極大整數門檻的 `OverflowError`、4301 位數的 `ValueError`）轉為 `CatalogError(unsegmentable_route)`，fail closed。讀成 `None` 的欄位（型別不對）交給 RTE-1 依 SG-1、SG-2 拒絕；超過 ±1000 的整數座標轉為無限大，由 RTE-1 拒絕 | SG-1、SG-2；DD-RTE-2；DD-RTE-3；R1-24-N01 |
| D-25-6 | **錯誤的型別**：加油站、途經點、名稱、快照版本、`snapshot_id` 與自我核對的問題是 `CatalogError`（`ValueError` 的子類別，`reason` 是固定代碼）；路線與門檻字串的問題是 RTE-1 的 `SegmentingError`。訊息只有固定原因與固定說明（可含本模組自己的方向字串）；不含座標、站代號、名稱、版本字串或任何呼叫者的值（DD-RTE-3 允許 `station_ref`，本模組選擇不放）。`validate_route_catalog` 的違反訊息不放進錯誤（jsonschema 的訊息可能含值） | DD-RTE-3；CL-RTE-4 第 1 項 |
| D-25-7 | **`routing` 與 `snapshot_id`**：`routing` 的路線必須有 `snapshot_id`（字串），`target_gpx` 的必須是 `None`，否則 `invalid_route`（契約 2 不變條件 5 也會由自我核對擋下；這裡先給明確的原因） | RC-1；契約 2 不變條件 5 |
| D-25-8 | **投影**：每個 leg、每座 `on_freeway = False` 的站以 `nearest_on_shape(lat, lon, leg 的點)` 取 (d, s)；`d <= 200.0`（`ALONG_ROUTE_M`，測試核對等於 SPEC-R1 的 `OFFSET_LIMIT_M`；DD-RTE-1 沒有列出 `OFFSET_LIMIT_M`，所以不匯入）。邊界 `nearest_boundary(s, b₀…b_k)`：逐一比較 `abs(s − b_j)`，`<=` 使相同時取較後的 j。`after_seg_count` = leg 的 `first_seg_index` + j。b_j 是 RTE-1 的未取位邊界里程，與 `nearest_on_shape` 的沿線里程是同一個加總（D-24-4） | FP-2～FP-5；WP-3；DD-RTE-1 |
| D-25-9 | **順序與編號**：每個檢查點的排序鍵是 (`after_seg_count`, 階段, 種類, 次序, 次序 2)：階段 `start` 0、去程 1、`turnaround` 2、回程 3、`end` 4；種類 `fuel_station` 0、`waypoint` 1；加油站的次序是 (s, `station_ref`)，途經點是 (輸入的索引, "")。排序之後由 1 起編號 `<route_id>-CP{n:02d}`（100 起自然是三位數）；排序前檢查總數 > 999 時是錯誤。同一個 leg 內每座站至多一個檢查點，`station_ref` 在清單中唯一，所以排序鍵沒有完全相同的兩筆，結果與清單順序無關 | CN-1～CN-4 |
| D-25-10 | **`catalog_version`**：`"cat-" + sha256_hex(範圍)[:10]`，範圍完全依 RC-3 的字面，`builder` 是 `"rte-1"`（RC-3 原文的值；本 Ticket 是 RTE-2，但依字面使用，不自行改成 `rte-2`；C-25-3）。路線紀錄去掉 `catalog_version`；`route_segments`、`checkpoints` 是回傳的紀錄。依 RC-3 的範圍，沒有產生檢查點的站（國道服務區的站、200 m 外的站），以及移動後仍對到同一個邊界、`station_ref` 與 `name` 都相同的站，不改變版本；它們由 `station_snapshot_version` 識別（C-25-2） | RC-3、RC-4 |
| D-25-11 | **回傳型別**：`RouteCatalog`（frozen dataclass，`repr=False`）：`route`（路線紀錄 dict，欄位依契約 2 的順序）、`route_segments`（tuple of dict，自 RTE-1 的紀錄複製）、`checkpoints`（tuple of dict，行經的順序）、`station_snapshot_version`；性質 `catalog_version`。自訂的 `__repr__` 只顯示 `route_id`、段數、檢查點數與 `catalog_version`，不含座標（C-24-2 的同類考量）。紀錄是 dict（`validate_route_catalog` 與 jsonschema 需要 dict），呼叫者可以修改它們（C-25-4） | 範圍 (g)；DD-RTE-2；C-24-2、C-24-3 |
| D-25-12 | **自我核對**：回傳前 `validate_route_catalog([route], segments, checkpoints)`；有任何違反就拋出 `CatalogError(self_check_failed)`，不回傳 | DD-RTE-2 |
| D-25-14 | **種類的判定不執行呼叫者的程式**：值是 mapping、list／tuple、字串、數值、`bool`、`AdoptedRoute`、`GeoPoint` 與否，一律以 `issubclass(type(value), ...)`（`_is`）或 `type(value) is bool` 判定，不用 `isinstance`。理由：`isinstance` 會讀物件自己的 `__class__`（呼叫者可以覆寫），而且 Python 內建的檢查把該處拋出的 `AttributeError` 默默當成「不是這個種類」、其他例外則向外拋出；若用 `isinstance`，同一個物件會因呼叫者拋出的例外型別不同而得到不同的 reason（讀取失敗或驗證失敗），不合 CL-RTE-4 第 1 項「不隨呼叫者例外的任何性質改變」。以 `type()` 判定時，自稱是 `dict` 的物件（`__class__` 回傳 `dict`）不被當成 mapping，是錯誤（fail closed） | CL-RTE-1 第 2 項；CL-RTE-4 第 1 項 |
| D-25-13 | **`routes/__init__.py`**：只在 `from .catalog ...` 之後加入 `from .checkpoints import CatalogError, RouteCatalog, build_catalog`，並把三個名稱加入 `__all__`；模組說明與既有名稱不變 | §6.0「只增加匯出」；範圍 (h) |

沒有需要 Design Authority 裁決的語義問題；D-25-2、D-25-3、D-25-5 與 D-25-10 的讀法列為 concerns（第 7 節）供 Reviewer 判斷。

## 5. Artifacts

| 檔案 | 變更 | SHA-256（`8cc1e7a`） |
| --- | --- | --- |
| `src/moto_copilot/routes/checkpoints.py` | 新增 | `266f3f11d99534644d6bef2fcd9d7d83b8a25a2ade57c736f0eed184c805a792` |
| `tests/test_routes_checkpoints.py` | 新增 | `a085f0d43ab7f2b53ae74b283ca2b4246478f4e63c22a0cb0f045374fa7b8633` |
| `src/moto_copilot/routes/__init__.py` | 只增加匯出（+4） | — |
| `docs/governance/records/worklog/issue-25.md` | 本 worklog（record-only commit） | — |

## 6. Verification

### E-1 pytest（subject `8cc1e7a`）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` 的完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  3%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  7%]
........................................................................ [  9%]
........................................................................ [ 10%]
........................................................................ [ 12%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 68%]
........................................................................ [ 70%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 77%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 99%]
....................................                                     [100%]
4716 passed in 220.35s (0:03:40)
```

沒有新增 xfail／skip（`grep -nE "skip|xfail" tests/test_routes_checkpoints.py` 只命中兩個測試名稱中的單字 `skipped`／`skip`，沒有 marker）。新測試檔單獨執行：`305 passed`。BASE `2b18295` 的全套數目沒有在本 work item 中重跑；4716 − 305 = 4411（推算，不是在 BASE 上執行的結果）。

### E-2 AC 對測試（全部 PASS，於 `8cc1e7a`；測試都在 `tests/test_routes_checkpoints.py`）

| AC | 內容（SPEC-RTE ID） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | `routing`（合成快照經 Snapshot Mode）單向與來回，`validate_route_catalog == []`；路線紀錄依 RC-1（欄位與順序、`source_trip_id` 是 `null`、`n_segments`／`total_length_m` 等於 RTE-1、`snapshot_id`、`category_scheme`）；暫存目錄只寫入快照本身 | `test_ac1_a_routing_route_from_snapshot_mode_gives_a_valid_catalog[one_way/round_trip]` | PASS |
| (1) | `target_gpx`（合成位元組經 `get_route`）單向與來回，`validate == []`，`name` 是 `目標路線 GPX`，`snapshot_id` 是 `null` | `test_ac1_a_target_gpx_route_from_synthetic_bytes_gives_a_valid_catalog[one_way/round_trip]` | PASS |
| (1) | RC-2：`target_gpx` 由呼叫者提供 `name`（含空字串、與固定名稱相同的字串、`0`、`False`）是錯誤；`routing` 沒有 `name`、空字串、非字串、含 lone surrogate 是錯誤 | `test_ac1_rc2_a_target_gpx_route_is_always_named_by_the_module_and_a_given_name_is_an_error`、`test_ac1_rc2_a_routing_route_needs_a_non_empty_name` | PASS |
| (1) | RC-1／D-25-7：`routing` 沒有 `snapshot_id`、`target_gpx` 有 `snapshot_id`、`snapshot_id` 不是字串：錯誤 | `test_ac1_a_routing_route_without_snapshot_id_and_a_target_gpx_route_with_one_are_errors` | PASS |
| (1) | 路線與門檻字串由 RTE-1 檢查（`SegmentingError` 的原因代碼；`route_source = trip`、leg 不符、曲率 `None`、非有限或極大整數座標、非 `GeoPoint` 的點等 15 種），不是 `AdoptedRoute` 是錯誤；極大整數門檻（R1-24-N01）是 `unsegmentable_route` 而不是未處理的例外 | `test_a_broken_route_or_scheme_is_rte1s_error_and_nothing_is_returned`、`test_something_that_is_not_an_adopted_route_is_an_error`、`test_a_scheme_with_a_huge_threshold_is_an_error_not_a_crash` | PASS |
| (2) | S38：來回路線恰有一個 `turnaround`，`after_seg_count` 等於去程段數；單向路線沒有 | `test_ac2_s38_a_round_trip_has_exactly_one_turnaround_after_the_outbound_segments`、`test_ac2_s38_a_one_way_route_has_no_turnaround` | PASS |
| (3) | S21：兩個 leg 都在 200 m 內的站有兩個 `fuel_station` 檢查點，`station_ref` 與 `name` 相同、`checkpoint_id` 不同，一個在 0…n_out、一個在 n_out…n；只在去程（或只在回程）200 m 內的站只有一個 | `test_ac3_s21_a_station_along_both_legs_has_one_checkpoint_in_each_direction`、`test_ac3_s21_a_station_only_near_the_outbound_leg_has_one_checkpoint` | PASS |
| (4) | 199.9 m 有、200.1 m 沒有（並以 `nearest_on_shape` 核對兩者的距離）；門檻等於 SPEC-R1 的 `OFFSET_LIMIT_M` | `test_ac4_fp3_199_9_m_is_along_the_route_and_200_1_m_is_not`、`test_ac4_fp3_the_threshold_is_spec_r1s_offset_limit` | PASS |
| (4) | FP-2：`on_freeway = true` 的站在 0 m（兩個 leg 上）也沒有檢查點 | `test_ac4_fp2_a_freeway_station_gives_no_checkpoint_even_on_the_line` | PASS |
| (4) | FP-5：同一個 leg 兩次經過同一座站，只有一個檢查點，位置在最近點（第一次或第二次經過較近時各一例） | `test_ac4_fp5_a_leg_that_passes_a_station_twice_gives_one_checkpoint_at_the_nearest_point` | PASS |
| (4) | FP-4：靠近 b_j 的對到 b_j（每個邊界前後 120 m）；兩個邊界之間較近者；恰在正中間時對到較後面的（`nearest_boundary` 的精確值，及以 monkeypatch 讓投影回傳恰為正中間的浮點數經整個建立）；leg 起點與終點附近的站對到 j = 0 與 j = k（單向與來回） | `test_ac4_fp4_a_station_near_a_boundary_goes_to_that_boundary`、`test_ac4_fp4_between_two_boundaries_the_nearer_wins_and_a_tie_goes_to_the_later`、`test_ac4_fp4_an_exact_tie_from_the_projection_goes_to_the_later_boundary`、`test_ac4_fp4_stations_near_the_start_and_the_end_of_a_leg_go_to_j_0_and_j_k` | PASS |
| (4) | FP-3、FP-4 與 RTE-1 的邊界、SPEC-R1 的 `nearest_on_shape` 一致（波浪路線、52 座站，以獨立的 oracle 重算） | `test_ac4_fp3_fp4_agree_with_the_rte1_boundaries_and_nearest_on_shape_on_a_winding_route` | PASS |
| (5) | S81：同一個邊界的加油站在途經點之前 | `test_ac5_s81_at_one_boundary_the_station_comes_before_the_waypoint` | PASS |
| (5) | 折返的邊界上：去程的檢查點（3 座站依 s，再途經點）在 `turnaround` 之前，回程的（依回程的 s，再途經點）在之後；起點與終點的邊界上 `start` 最先、`end` 最後 | `test_ac5_at_the_turnaround_the_outbound_checkpoints_come_before_it_and_the_return_ones_after`、`test_ac5_at_the_start_and_the_end_the_start_is_first_and_the_end_is_last`、`test_cn2_travel_order_on_a_busy_round_trip` | PASS |
| (5) | `start` 是 `CP01`、`end` 是最後一個、編號連續；第 100 個是 `CP100`；999 個可以（最後是 `CP999`），1000 個是錯誤 | `test_ac5_ids_start_at_cp01_end_last_and_are_contiguous`、`test_ac5_the_100th_checkpoint_is_cp100`、`test_ac5_999_checkpoints_are_allowed_and_1000_are_an_error` | PASS |
| (5) | CN-3：同一邊界的加油站依 s 再依 `station_ref`；途經點依輸入順序 | `test_ac5_cn3_stations_at_one_boundary_are_ordered_by_s_then_station_ref`、`test_ac5_cn3_waypoints_at_one_boundary_keep_their_input_order` | PASS |
| (5) | 加油站清單打亂（8 種排列，含位置相同的兩座站與國道服務區的站），路線、路段與檢查點完全相同 | `test_ac5_shuffling_the_station_list_gives_the_same_catalog` | PASS |
| (6) | S41：每個途經點一個 `waypoint` 檢查點，去程與回程各一個，`name` 是地標名稱，`station_ref` 是 `null`，位置等於 oracle；WP-4：對到起點或終點的照樣建立 | `test_ac6_s41_each_waypoint_has_one_checkpoint_in_each_direction_named_after_the_landmark`、`test_ac6_wp4_a_waypoint_at_the_start_or_the_end_keeps_that_position` | PASS |
| (6) | 偏移 200.1 m、超出 leg 末端、沿線里程倒序或相等、方向的鍵與 leg 不符（多、少、沒有、`None`、不是 mapping）、清單或紀錄不合格：錯誤；回程的途經點對回程的 leg 檢查；`target_gpx` 給任何途經點（含空 mapping、空清單）是錯誤 | `test_ac6_broken_waypoints_are_an_error`（20 種）、`test_ac6_round_trip_waypoint_keys_must_be_both_directions`、`test_ac6_a_return_waypoint_is_checked_against_the_return_leg`、`test_ac6_a_target_gpx_route_takes_no_waypoints` | PASS |
| (7) | 重複、空、非字串、含 surrogate 的 `station_ref`；非有限、超出範圍、極大整數、字串、`None`、`bool` 的座標；不是 `bool` 的 `on_freeway`（`0`、`1`、字串、`None`）；空字串或非字串的 `name`；缺任何一個欄位；不是 mapping；國道服務區與遠離路線的不合格站：放在合格站之前或之後都使建立失敗（30 種 × 2 種順序） | `test_ac7_a_broken_station_fails_the_whole_build_and_is_not_skipped` | PASS |
| (7) | 合格值（整數座標、`name = None`、`-0.0`）被接受；清單不是 list／tuple（`None`、dict、字串、generator、單一 mapping、整數）是錯誤；空清單沒有 `fuel_station`；沒有傳清單是 `TypeError`（沒有預設值）；其他欄位（含 `__iter__`、`__len__`）不被讀取 | `test_ac7_good_station_values_of_every_allowed_kind_are_accepted`、`test_ac7_the_station_list_must_be_a_list_or_tuple`、`test_ac7_an_empty_list_gives_no_fuel_checkpoint_and_a_missing_list_is_an_error`、`test_ac7_other_station_fields_are_never_read`、`test_station_snapshot_version_must_be_a_non_empty_string` | PASS |
| (8) | `^cat-[0-9a-f]{10}$`，等於以回傳紀錄重算的 RC-3 雜湊；同一組輸入相同；門檻字串（兩種）、`station_snapshot_version`、沿線站的增、減、改名、改代號、移到另一個邊界、名稱改為 `null`：版本都不同而且彼此不同；24 種排列版本相同；不產生檢查點的站不影響；路線名稱與途經點改變版本 | `test_ac8_catalog_version_has_the_format_and_is_the_rc3_hash`、`test_ac8_the_same_input_gives_the_same_version`、`test_ac8_the_scheme_the_snapshot_version_or_an_along_route_station_changes_the_version`、`test_ac8_the_order_of_the_station_list_does_not_change_the_version`、`test_rc3_stations_that_give_no_checkpoint_are_not_in_the_scope`、`test_rc3_a_different_route_name_or_waypoint_changes_the_version` | PASS |
| (9) | 例外訊息不含座標（7 種錯誤，含特定座標值的 repr 與 3～6 位小數字串） | `test_ac9_error_messages_do_not_contain_coordinates` | PASS |
| (9) | AST：不匯入 `moto_copilot.pace`、`experiments`、HTTP 模組（另禁 `socket`、`ssl`、`os`、`pathlib`、`io`、`subprocess`、`importlib`、`pickle`）；沒有 `open`、檔案寫入、`print`、`logging` 的呼叫；子行程匯入後 `sys.modules` 沒有 `pace`、`http_transport`、`http.client`、`urllib.request`、`requests`、`logging` | `test_ac9_checkpoints_does_not_import_pace_experiments_or_http_and_does_no_io_or_logging`、`test_ac9_importing_checkpoints_loads_neither_pace_nor_a_network_module` | PASS |
| DD-RTE-2 | 自我核對失敗時不回傳（訊息不帶違反內容） | `test_dd_rte_2_a_catalog_that_fails_validate_route_catalog_is_not_returned` | PASS |
| 範圍 (g)、(h) | 紀錄是新的 dict、`repr` 不含座標；呼叫者的字串與數值以內建型別複製（覆寫 `__eq__`、`__hash__`、`__str__`、`__float__` 與算術、比較的子類別不被呼叫）；匯出新名稱並保留既有名稱；模組說明的 FP-7 用語 | `test_the_records_are_fresh_dicts_and_the_repr_has_no_coordinate`、`test_the_station_and_waypoint_values_are_copied_as_plain_types`、`test_the_routes_package_exports_the_new_names_and_keeps_the_old_ones`、`test_fp7_the_module_docstring_states_the_settings_are_not_checked` | PASS |

**R-25-1（CL-RTE-1、CL-RTE-3、CL-RTE-4）的測試**（每一例都在一般呼叫與呼叫端自己的 `except` 區塊中各執行一次，並斷言：型別恰為本模組的錯誤、原因是該階段的常數、`str`／`repr`／`traceback.format_exception` 全文／`args`／`vars` 都不含合成座標字串與 `SYN-SECRET`、`__cause__` 與 `__context__` 都是 `None`、`vars(error) == {"reason"}`）：

| 項目 | 測試 | 結果 |
| --- | --- | --- |
| 加油站：`[]` 拋出 `ValueError`、`KeyError`（`in` 為 True 之後）、`AttributeError`、呼叫者自建的 `CatalogError` 子類別、`SegmentingError`；`in` 拋出；清單迭代拋出；`__class__` 會拋出或謊稱是 `dict` 的物件（以 `type()` 判定，`__class__` 一次都沒有被讀取，計數核對）；值的 `__class__` 會拋出；mapping 內部把 `KeyError` 轉為 False（CL-RTE-3）→ 缺欄位是錯誤、不略過 | `test_r25_1_station_read_failures_become_the_modules_error`（15 種）、`test_cl_rte_3_a_missing_field_reported_by_the_mapping_is_an_error_not_a_skip` | PASS |
| 途經點：mapping 的 `in`、`[]`、`len` 拋出；清單迭代拋出；途經點的 `[]`、`in` 拋出；`__class__` 會拋出的物件；mapping 內部把 `KeyError` 轉為 False 時是鍵不符或缺欄位的錯誤；偏移超過的合成座標不進訊息 | `test_r25_1_waypoint_read_failures_become_the_modules_error`（12 種） | PASS |
| 名稱、快照版本、門檻字串、路線（`__class__` 會拋出的物件）；路線的點在讀取 `lat` 時拋出含合成座標的 `SegmentingError` | `test_r25_1_name_version_scheme_and_route_read_failures_become_the_modules_error` | PASS |
| **原因不隨呼叫者的例外改變**：13 個讀取點（加油站的 `[]`、`in`、`in` 結果的真值、清單迭代；途經點 mapping 的 `len`、`in`、`[]`、清單迭代、途經點的 `[]`；路線的屬性、leg 的屬性、點序列的迭代、點的屬性）× 10 種例外（`ValueError` 子類、`KeyError`、`AttributeError`、`TypeError`、呼叫者自訂 reason 的 `CatalogError`、帶本模組 reason 的 `CatalogError`、`SegmentingError`、有 `__cause__` 的、有 `__context__` 的、`CatalogError` 子類別） | `test_cl_rte_4_any_exception_from_caller_code_becomes_the_stages_fixed_reason`（130 例） | PASS |
| `_call` 本身：換成新的 `CatalogError`、固定訊息、沒有 chain | `test_cl_rte_1_call_replaces_the_caught_exception_and_chains_nothing` | PASS |
| 本模組自己的失敗（重複、名稱、RTE-1 的門檻與曲率錯誤、`unsegmentable_route`）在呼叫端的 `except` 中也沒有 chain | `test_r25_1_the_modules_own_failures_have_no_chain_inside_the_callers_except_block` | PASS |
| 非 `Exception` 的 `BaseException`（`KeyboardInterrupt`）不被攔截 | `test_cl_rte_1_base_exceptions_that_are_not_exceptions_pass` | PASS |

### E-3 合成資料

- 位置一律以公式產生：`at(x, y)` 是 0°N、0°E 往東 x 公尺、往北 y 公尺（公海）；直線 `line(x0, x1, y)`、`y = 60·sin(x/300)` 的波浪線、去程後折回的單一 leg；錯誤案例另有 0.0123456°、0.0234567° 這類 0°N、0°E 旁的 placeholder 與 91.0123456、123.456789 等不合法值。
- 加油站與途經點：代號 `SYN-ST-…`、名稱 `Synthetic …`，位置由 `at()` 產生；`opening_hours` 是 `"synthetic"`（只用來證明其他欄位不被讀取）。快照版本是 `SYN-STATION-SNAPSHOT-1`／`-2`。
- 目標 GPX 位元組由 `tests/test_routing_engine.py` 的 `gpx`、`out_and_back_points` 產生；路線快照由同檔的 `FakeEngine`（合成的路線服務回覆）在 pytest 暫存目錄的 `SnapshotStore` 建立，再以 Snapshot Mode 讀回（途經點位置與同檔的 `OUT_POSITIONS` 一致）。
- diff 中沒有真實的軌跡、住家附近的座標、真實行程代號的對應或真實的加油站資料。

### E-4 沒有網路請求

- 模組的 autouse fixture 把 `socket.socket`、`create_connection`、`getaddrinfo` 換成會讓測試失敗的函式。目標 GPX 以 `ValhallaClient(refusing_transport)` 與不能使用的 store（`Untouchable`）經 `get_route`；快照的建立只經 `FakeEngine`（不連網的傳輸替身），讀回時用 `refusing_transport`。`checkpoints.py` 不匯入任何網路模組（AC(9)）。

### E-5 既有檔案與「不得修改」的路徑

- 既有測試檔沒有修改。`git diff --stat 2b18295..8cc1e7a`：

```text
 src/moto_copilot/routes/__init__.py    |    4 +
 src/moto_copilot/routes/checkpoints.py |  577 ++++++++++++++
 tests/test_routes_checkpoints.py       | 1360 ++++++++++++++++++++++++++++++++
 3 files changed, 1941 insertions(+)
```

- `git diff --name-only 2b18295..8cc1e7a -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/coverage.py experiments DESIGN.md README.md docs prototype` 沒有輸出：FM-6 程式指紋範圍不受影響（SPEC-RTE 第 4.10 節）。
- `tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`、`tests/test_routes_pace_eta.py`、`tests/test_routes_segmenting.py`、`tests/test_routes_coverage.py` 在 E-1 的全套中通過。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-2（私有騎乘資料與位置）**
- `git ls-files | grep -iE "^data/|\.gpx$|\.fit$|(^|/)\.env$"` 沒有結果。
- 新增檔案中的座標全部來自 E-3 的公式與 placeholder。
- `checkpoints.py` 不開檔、不寫檔、不送出請求、不寫 log（AC(9) 的 AST 與子行程測試）；不讀 `data/`。
- 例外訊息只有固定原因與固定說明（D-25-6），不含座標、站代號、名稱或版本字串；呼叫者物件的例外全部被取代、不帶 chain（R-25-1 的 130＋27 例）；突變「訊息帶站代號與座標」「訊息帶途經點位置」「讓原例外傳出」「`raise … from exc`」「拿掉 detach」都被抓到。
- `RouteCatalog` 的 `repr` 不含座標（D-25-11）；路段紀錄含 `end_lat`／`end_lon`（契約 2），保存與否由呼叫者決定（DD-RTE-3）。

**H-3（用語）**
- 模組說明寫明 200 m 與最近邊界的對應是 MVP 設定、沒有以真實加油站或真實路線核對；列出 FP-5、FP-7 的已知限制；國道服務區的判定依加油站資料自己的欄位、本模組不以其他來源核對（不寫成主管機關的驗證）。`grep -nE "P90|百分位|verified|validated|Google|驗證"` 對兩個新檔案只命中測試中列出禁用字的那一行。

**H-4（fail closed）**
- 不合格的加油站不略過：任何一筆不合格（含國道服務區與遠離路線的站）使整個建立失敗（AC(7) 的 30 種 × 2 種順序；突變「缺欄位時 `continue`」「允許重複」「整數當布林」「缺欄位當 `None`」「`None` 清單當空清單」都被抓到）。
- 國道服務區的站在 0 m 也不投影（突變「不跳過」被抓到）。
- 不補造檢查點：檢查點只來自 start／end／turnaround、200 m 內的非國道站與指定的途經點；途經點（騎士指定休息的對應位置）不略過、不重排、不修正位置：偏移、順序、鍵不符都是錯誤（AC(6)；突變「不檢查偏移」「順序不嚴格」「允許多餘的鍵」都被抓到）。
- 突變檢查（腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte2\mutate.py`，不在 repo；每次突變後以 SHA-256 確認檔案還原）：第二輪 56 種突變，54 種被抓到，2 種是等價突變：M34（拿掉座標的 `math.isfinite`：範圍檢查本身已拒絕 NaN 與無限大；同一處的 M34b「接受 NaN」被抓到）、M52（不複製 RTE-1 的路段 dict：RTE-1 在本模組私有的路線複本上執行，結果物件不外露）。第一輪的漏網與補強見第 3 節第 4 項。逐項結果在 scratchpad 的 `rte2/mutate-1.txt`、`rte2/mutate-2.txt`（不在 repo，可能被清除）。涵蓋：200 m 門檻（兩種）、國道站不跳過、同距取前者、取前一個邊界、站與途經點的次序、去程與回程的次序、站的排序（三種）、編號位數、999 上限、途經點順序與偏移、缺欄位略過、重複、整數當布林、版本範圍缺快照版本、`builder` 字串、讓原例外傳出、`raise … from exc`、拿掉 detach、拿掉自我核對、`target_gpx` 接受名稱與途經點、多餘的鍵、RTE-1 改用呼叫者的路線、RTE-1 的其他例外傳出、surrogate、缺欄位當 `None`、途經點倒序、空字串、範圍、NaN、布林當數值、`snapshot_id` 檢查、沒有 turnaround、leg 偏移（兩種）、加油站名稱、拿掉排序、不複製字串／數值／門檻字串、途經點名稱可為 `None`、`None` 清單當空清單、`routing` 名稱可為空、訊息帶值（兩種）、匯入 `pace`、匯入 `logging`、改回 `isinstance`（三種）

### E-7 用語

- 程式說明、例外訊息與本 worklog 沒有把 200 m 或 FP-4 的對應方式描述為已驗證；沒有 P90、百分位數、Google Maps、`ridden_share_pct` 的陳述；國道檢查不寫成主管機關的驗證。本 worklog 的數字都是合成資料上的測試結果，不描述產品在真實路線上的表現。

### 其他核對

- 測試後 `git status --short` 只有本 worklog（commit 之後為空）；突變與全套 pytest 都以 `-p no:cacheprovider` 執行。三個程式與測試檔都是 LF（`grep -c $'\r'` 為 0；index 中 `git ls-files --eol` 為 `i/lf`）。
- CL-RTE-3 的一致性（派工內容要求的確認）：缺欄位或缺鍵一律是錯誤（不是 `null`，也不略過）；呼叫者 mapping 內部吞掉的例外不宣稱可偵測。

## 7. Concerns（都不阻擋）

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| C-25-1 | D-25-2：SPEC 沒有寫加油站與途經點的容器型別；本 Ticket 採 list／tuple of `Mapping`，途經點是方向 → 清單的 `Mapping`。G-SRC、G-PLN 提供輸入時需依此組成（或由之後的 Ticket 加 adapter） | Reviewer（R1）；G-SRC／G-PLN 的 Design Authority（TI-RTE-SRC-1、TI-RTE-PLN-1） |
| C-25-2 | AC(8)「任何一座沿線站不同時值不同」依 RC-3 的範圍讀為「檢查點的內容不同」：沿線站移動後仍對到同一個邊界、代號與名稱不變時版本不變（不產生檢查點的站也不影響）；那樣的差異由 `station_snapshot_version` 識別（D-25-10）。若 DA 認為 RC-3 應納入站的位置，屬 RC-3 的修訂 | Reviewer（R1）；必要時 Design Authority |
| C-25-3 | RC-3 範圍中的 `"builder": "rte-1"` 依字面使用；本建立程式屬 RTE-2。若原意是 `rte-2`，改變它會改變所有 `catalog_version`，應在 RTE-4 與 E2 使用路線目錄之前決定 | Design Authority |
| C-25-4 | `RouteCatalog` 的紀錄是可變 dict（契約驗證需要 dict）；呼叫者修改後 `catalog_version` 不再對應內容。RTE-4、G-PLN 應視為唯讀，要修改時自行複製 | RTE-4 的 Executor；G-PLN 的 Design Authority |
| C-25-5 | 錯誤有兩個型別：本模組的 `CatalogError` 與（路線、門檻字串的）RTE-1 `SegmentingError`。RTE-4 的 CS-2／CS-3 呼叫 `build_catalog` 時需兩者都處理 | RTE-4 的 Executor |
| C-25-6 | D-25-5、D-25-14 超出 CL-RTE-1 第 4 項的最低要求（`AdoptedRoute` 不在其內；`type()` 判定使謊稱 `__class__` 的物件被拒絕）。方向是 fail closed，`get_route` 的回傳與一般的 dict／list 都不受影響 | Reviewer（R1） |
| C-25-7 | R1-24-N01（極大整數門檻）在 `build_catalog` 中以 `unsegmentable_route` 收斂；`segment_route` 本身沒有修改（§6.0 不允許），直接呼叫 RTE-1 時仍是原本的行為 | Design Authority（R1-24-N01 的 owner） |
| C-25-8 | NV-RTE-1（加油站資料集是否有可判定 `on_freeway` 的欄位、`station_ref` 取哪個欄位）與 NV-RTE-2（真實路線上的 200 m 與邊界對應的表現）：**NOT VERIFIED**，本 Ticket 只以合成資料證明程式行為 | acceptor（網路請求、RB-7）；G-SRC 的 Design Authority |

## 8. Audit status

- Formal：本 Ticket 的 independent audit **required**（Bindings 第 5 節；高風險類別 H-2、H-3、H-4，依高風險 record §5 的最低核對範圍）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與突變檢查不是 audit。

## 9. Remaining work

- Independent audit（Orchestrator 派工）；之後依 findings 作 targeted correction。
- RTE-3、RTE-4 不屬本 Ticket。
- 沒有需要 acceptor 或 Design Authority 才能繼續本 Ticket 的事項。

## 10. R-25-2 與 audit 之後的狀態（P8 紀錄，2026-11-20）

本節只記錄 R1 之後的狀態；第 1～9 節保留原文。本節不是結案宣告，Ticket closure 由 Orchestrator 依 orch-default §7 判定。依派工者指示，本次只修改本 worklog，沒有修改程式或測試（HEAD `86c8fb4` 起）。

### 10.1 R-25-2（`decision-20261120-issue25-qda.md`，CL-RTE-5）

- 引用：`docs/governance/records/decisions/decision-20261120-issue25-qda.md`（SHA-256 `fcf1fc7087b155e69ede0dfd2ab25011454152197351f5a2444eca536de81474`，以 `sha256sum` 重算）與 `derivation-spec-rte.md` 第 13 節的 **CL-RTE-5**（run record 事件 97）。
- **Q-DA-25-01：已裁決（CL-RTE-5）。** E-DA 不成立；AC(8) 的「任何一座沿線站不同」指使 RC-3 範圍內的路線目錄紀錄不同的加油站差異；RC-3 的範圍不改。
- **C-25-2：依 CL-RTE-5 第 1～3 項處置。** 站的原始輸入（座標、`on_freeway`）沒有使任何路線目錄紀錄不同時，`catalog_version` 不變，這是 RC-3 的設計，不是缺陷（第 1 項）；RC-3 的雜湊範圍維持原列舉（第 2 項）；站的座標等資料以檢查點的 `station_ref` 與 `station_snapshot_version` 追溯到加油站快照，「快照內容不同時 `station_snapshot_version` 必須不同」是 G-SRC 的要求（併入 TI-RTE-SRC-1），不是 #25 的 AC（第 3 項）。D-25-10 的讀法與此一致，不需要修改。
- **C-25-3：依 CL-RTE-5 第 4 項維持 `"builder": "rte-1"`。** `rte-1` 識別 SPEC-RTE v1 的路線目錄建立規則，不是 Ticket 名稱；只有 DA 可以以 decision record 更換，Executor 與 Reviewer 不得自行更改。
- **E-2 的 AC(8) 列（範圍依 CL-RTE-5）。** AC(8) 的「沿線站不同」依 CL-RTE-5 第 1 項讀為：某座站在某個 leg 上是否建立 `fuel_station` 檢查點（含 FP-2、FP-3 造成的改變）、它的 `after_seg_count`、`station_ref`、`name`，以及因此改變的順序與編號；另加 RC-3 列出的 `category_scheme` 與 `station_snapshot_version`。證據：
  - 「不同」一側：既有的 `test_ac8_the_scheme_the_snapshot_version_or_an_along_route_station_changes_the_version`（兩種門檻字串、`station_snapshot_version`、沿線站的增、減、改名、改代號、移到另一個邊界、名稱改為 `null`，版本都不同而且彼此不同）、`test_rc3_a_different_route_name_or_waypoint_changes_the_version`；格式與範圍雜湊 `test_ac8_catalog_version_has_the_format_and_is_the_rc3_hash`；重複一致 `test_ac8_the_same_input_gives_the_same_version`；排列不影響 `test_ac8_the_order_of_the_station_list_does_not_change_the_version`。
  - 「不變」一側：`test_rc3_stations_that_give_no_checkpoint_are_not_in_the_scope`（國道服務區與 200 m 外的站），以及 R1 `audit/issue-25-c1-r1.md` 第 5 節的探測 **A4**（同一座站沿線 1000 → 1010 m、仍對同一邊界，檢查點與版本相同）；依 CL-RTE-5 第 1 項，A4 符合 AC(8)。
  - 結果：PASS（範圍依 CL-RTE-5）。測試與程式沒有改變，證據仍是第 6 節 E-1 的 subject `8cc1e7a`。

### 10.2 Audit

- **Cycle 1 R1**：`docs/governance/records/audit/issue-25-c1-r1.md`，`Verdict: PASS`，沒有 blocking 或 non-blocking 的 implementation finding（run record 事件 96）；第 3 節的 routing signal Q-DA-25-01 已由 CL-RTE-5 裁決（10.1）。
- 最終 audit subject：`93861554605026afb5d84280ec46c24eb40a6fae`（`9386155`）。實作 commit：`8cc1e7a70824128a6ecdd49c4c89579f186337f1`（`8cc1e7a`）。`8cc1e7a..9386155` 之間只有 record-only 的 commit，受審程式與測試和實作 commit 相同（R1 record 檔首的 Subject 列）。`9386155` 之後到 `86c8fb4` 也只有 record-only 的 commit（R1 record、DA decision、`derivation-spec-rte.md` 第 13 節的 CL-RTE-5、run record；`git diff --name-only 9386155..86c8fb4` 只有 `docs/governance/records/` 下的四個檔），本節同樣是 record-only。

### 10.3 Concerns 的最終狀態（依 R1 record 第 8 節與 CL-RTE-5）

| # | R1 的判定 | 最終狀態 | Owner |
| --- | --- | --- | --- |
| C-25-1 | 契約內 HOW，無 correction | 維持（list／tuple of `Mapping`；G-SRC／G-PLN 承接時遵守此介面，要擴增公開介面時另由 DA 定義） | G-SRC／G-PLN 的 DA（TI-RTE-SRC-1、TI-RTE-PLN-1） |
| C-25-2 | route DA（Q-DA-25-01） | **已依 CL-RTE-5 第 1～3 項處置**（10.1）；不是缺陷，程式不改 | —（快照版本的要求屬 G-SRC，TI-RTE-SRC-1） |
| C-25-3 | 與 RC-3 一致，無 defect | **依 CL-RTE-5 第 4 項維持 `rte-1`**；更換只能由 DA 以 decision record 並寫明影響 | DA |
| C-25-4 | 契約內，限制成立 | 維持：紀錄是可變 dict，呼叫者修改後不再對應 `catalog_version`；整合中應視為唯讀 | RTE-4 Executor；G-PLN 的 DA |
| C-25-5 | 契約內，non-blocking | 維持：`CatalogError` 與（路線、門檻字串的）`SegmentingError` 兩種錯誤，RTE-4 呼叫 `build_catalog` 時兩者都要處理 | RTE-4 Executor |
| C-25-6 | 契約內 hardening | 維持（路線的純值複本與 `type()` 判定） | — |
| C-25-7 | fail closed；不替 RTE-1 關閉 follow-up | 維持：`build_catalog` 內以 `unsegmentable_route` 收斂；直接呼叫 `segment_route` 時仍是 R1-24-N01 的原行為 | DA（R1-24-N01 的 owner） |
| C-25-8 | NOT VERIFIED，不阻擋 | 維持（NV-25-REAL） | acceptor；G-SRC 的 DA |

### 10.4 留下的 tracked items

| ID | 事項 | Required authority／承接者 |
| --- | --- | --- |
| C-25-4、C-25-5 | 見 10.3；RTE-4（#27）的整合須遵守 | RTE-4 Executor |
| C-25-7／R1-24-N01 | 極大整數門檻在 `segment_route` 本身的 hardening | Design Authority |
| NV-25-REAL（C-25-8：NV-RTE-1、NV-RTE-2） | 真實加油站資料能否提供 `on_freeway` 與 `station_ref` 的來源；200 m、最近邊界的對應與真實路線上的表現。**NOT VERIFIED**，只以合成資料證明程式行為 | acceptor（資料取得與網路指示、RB-7）；G-SRC 的 Design Authority |
| TI-RTE-SRC-1 | G-SRC 依 FP-1 提供加油站欄位（含 `on_freeway`）與 `station_snapshot_version`，並依 CL-RTE-5 第 3 項保證快照內容不同時版本不同；依 C-25-1 以 mapping 交給 `build_catalog` | Design Authority（G-SRC derivation） |
| NV-25-MUT | 第 6 節 E-6 的突變檢查（第二輪 56 種，54 種被抓到，2 種等價）沒有被 Reviewer 獨立重現。腳本與逐項結果在 Executor 的 scratchpad：`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte2\mutate.py`、`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte2\mutate-1.txt`、`C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\rte2\mutate-2.txt`（不在 repo，可能被清除）；逐次輸出也在 Executor 的 transcript（agentId `a267c3c7341a6b040`）。這是補充證據，不是 AC 的必要證據 | Executor／Orchestrator（若要作為可重現的證據） |
| NV-25-BIND | R1 全期間的 runtime binding 與 record 的回收核對（R1 record 第 9 節） | Dispatcher／Orchestrator（Bindings §3.3） |
