# Worklog — Issue #27（SPEC-RTE RTE-4）RI-1～RI-3 與 G-RTE 的合成整合（`src/moto_copilot/routes/rebuild.py`、`tests/test_integration_rte.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #27（SPEC-RTE RTE-4），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **實作與測試完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(7)、R-27-1、R-27-2 都有測試證據（第 6 節 E-2），pytest `4790 passed`。Concerns 都不阻擋（第 7 節）。Independent audit 尚未進行；Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `b0978de`；實作 commit `33a7d15ad26dc0f8c6a676175f9af1fa8b695188`（`33a7d15`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **Ticket**：Issue #27 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-27-body.md`）以 `sha256sum` 重算為 `2e58012ef56089fb1a3e5a61a8bead2682b9ec9b4a0e383120cca075f6f050f9`，等於派工內容所述 run record 第 4 節的值；內文的第 6.0、6.4 節與 `derivation-spec-rte.md` 的同名節相同（Issue 引用 commit `457146d`）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-RTE v1（`docs/governance/records/decisions/derivation-spec-rte.md`，BASE `b0978de` 的內容）：第 4.1 節 DD-RTE-1～DD-RTE-3、第 4.8 節 CS-1～CS-4、第 4.7 節 RS-\*（整合中的 `ridden_share_pct`）、第 4.9、4.10 節；第 6.0 節（禁令、E-1～E-7）；第 6.4 節（範圍、AC(1)～(7)、排除、依賴、高風險類別 H-4、H-2）；第 8.1 節 SRTE-AC2；第 13 節 CL-RTE-1～CL-RTE-5。
- **契約的一部分（派工內容指定）**：`decision-20261119-issue26-qda.md` 第 2.2 節（CL-RTE-1）與 **R-27-1**；`decision-20261119-issue26-qda-escalated.md` 第 3.4～3.7 節（CL-RTE-2）與第 5 節 **R-27-2**（R-26-5 (a) 的條件核對方式）；`decision-20261119-issue26-qda3.md` 第 3 節（CL-RTE-3，特別是第 3 項：配速表表頭缺 `category_scheme` 是 RI-3）；`decision-20261120-issue26-qda4.md` 第 3 節（CL-RTE-4，特別是第 4 項：RI-1 與 RI-3 的區分是契約；讀取表頭或目錄的呼叫者例外不得當成相同或進入重建）；`decision-20261120-issue25-qda.md` 第 3 節（CL-RTE-5：重建後 `catalog_version` 因 `category_scheme` 與類別改變而不同；不得斷言站座標變動而無檢查點變動時版本會變；`builder` 不得更改）。
- **依賴（引用，不修改）**：RTE-1 `routes/segmenting.py`（`segment_route`、`parse_category_scheme`、`SegmentingError`）；RTE-2 `routes/checkpoints.py`（`build_catalog`、`RouteCatalog`、`CatalogError`；C-25-4 紀錄是可變 dict、C-25-5 兩種錯誤型別）；RTE-3 `routes/coverage.py`（`compute_ridden_share`、`RouteCoverage`）；SPEC-R1 的 `routing.get_route`、`AdoptedRoute`、`SnapshotStore`、`TargetGpxRequest`、`ValhallaClient`、`routing.adoption.nearest_on_shape`；SPEC-B1 的 `pace.build_pace_table`、`classify`、`compute_eta`；契約的 `validate_route_catalog`、`validate_eta_output`、`validate_pace_table`、`validate_derived_segments`。參考做法（只讀）：已結案的 `checkpoints.py`、`coverage.py` 的 `_call`／`_is`／`_detached`／公開函式包裝。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.4（H-4）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a74830bdd49f7e76f.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #27 RTE-4」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `a74830bdd49f7e76f`，實作 commit 之後的觀測：assistant 訊息 (`claude-opus-5-5`, `high`) 118 則，集合有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（第 3.4～3.7、7 節與相關段落）、SPEC-RTE 全文（含第 13 節）、Issue #27 原文（核對雜湊）、五份 decision records（CL-RTE-1～CL-RTE-5、R-27-1、R-27-2、R-26-5 (a)、第 3.5～3.7 節）、worklog `issue-25.md`（格式與 C-25-4、C-25-5）、`issue-24.md`、`issue-26.md` 中給 RTE-4 的 concerns。程式：`routes/__init__.py`、`segmenting.py`、`checkpoints.py`、`coverage.py`（前 290 行與公開函式）、`pace/__init__.py`、`pace/table.py`（分類、`category_scheme`、`build_pace_table`、`compute_eta`）、`contracts/schemas.py` 檔首、`contracts/validate.py` 的 `expected_break_times`、`validate_eta_output`、`routing/target_gpx.py` 的 `_route`、`detect_out_and_back`；測試 `tests/test_routes_checkpoints.py` 檔首與 helper、`tests/test_routing_engine.py` 的合成 helper、`tests/test_integration_b1.py`、`tests/conftest.py`、mock dataset 的結構（R01、`pace_header`）。
2. 在 scratchpad 以合成幾何試算曲率與 `get_route` 的兩種路徑（`proto.py`、`proto2.py`，不在 repo），用來設計整合測試的幾何與門檻，使每段曲率離門檻 5 deg/km 以上。
3. 新增 `src/moto_copilot/routes/rebuild.py`（第 4 節的決定）；在 `routes/__init__.py` 只增加匯出（`CatalogRebuildError`、`CategorySchemeMismatchError`、`check_category_scheme`、`rebuild_catalog`；模組說明與既有名稱不變）。
4. 新增 `tests/test_routes_rebuild.py`（25 個測試函式，參數化後 69 個案例）與 `tests/test_integration_rte.py`（4 個測試函式，5 個案例），全部以合成資料執行。
5. 突變檢查（第 6 節 E-6）：16 種＋2 種變體；除了一種等價突變之外都被抓到。
6. 全套 pytest：`4790 passed`（E-1）。
7. 依 SA-1 在 topic branch 作本機 commit `33a7d15`；commit 前以 `git diff --cached --name-only` 確認暫存的只有 4 個檔案（`rebuild.py`、`__init__.py`、兩個新測試檔），不含 `.env`、GPX、`data/` 或測試的暫存檔；四個檔案在 index 中都是 LF（`git ls-files --eol` 為 `i/lf`，`grep -c $'\r'` 為 0）。
8. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何腳本；沒有發出網路請求（測試中所有 socket 呼叫都被替換為失敗）。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-27-1 | **介面**：`check_category_scheme(catalog, pace_header) -> None`（CS-1）；`rebuild_catalog(catalog, pace_header, route, *, stations, station_snapshot_version, waypoints=None, name=None) -> RouteCatalog`（CS-2、CS-3；keyword 參數與 `build_catalog` 相同，`stations`、`station_snapshot_version` 沒有預設值）。`catalog` 是 RTE-2 的 `RouteCatalog`；`pace_header` 是配速表表頭的 mapping；`route` 是 `AdoptedRoute` 或 `None` | CS-1、CS-2「輸入既有的路線目錄、配速表表頭、路線的幾何（可以是 `None`）與 `build_catalog` 相同的其他輸入」 |
| D-27-2 | **兩種錯誤型別**：`CategorySchemeMismatchError`（RI-1）只在「兩個 scheme 都讀到、表頭的 scheme 合乎 SG-5、兩者逐字元不同」時拋出；其餘所有失敗都是 `CatalogRebuildError`（RI-3），包括 `check_category_scheme` 中表頭或目錄讀不到、表頭缺鍵或不合 SG-5。兩者都是 `ValueError` 的子類別，彼此沒有繼承關係，`reason` 是固定代碼。檢查函式中「讀不到、不合格」報 RI-3：這不是「不同」（RI-1 的意思），也絕不是「相同」 | CS-1、CS-3；CL-RTE-3 第 3 項（表頭缺 `category_scheme` 或不合 SG-5 是 RI-3）；CL-RTE-4 第 4 項（RI-1 與 RI-3 的區分是契約；讀取失敗不得當成相同或進入重建）；C-27-1 |
| D-27-3 | **表頭的 scheme 先依 SG-5 檢查，再比較**：兩個函式都先讀表頭、以 RTE-1 的 `parse_category_scheme`（在本模組的純 `str` 複本上）檢查 SG-5，不合格就是 RI-3，即使目錄的 `category_scheme` 是同一段文字（mock 的 R01 與 mock 表頭都是 `curv-mock`）。`build_catalog` 產生的目錄的 scheme 一定合乎 SG-5，所以這只影響手工組成的目錄 | CL-RTE-3 第 3 項的字面；CS-3；fail closed（H-4）；C-27-2 |
| D-27-4 | **目錄的讀取**：`catalog` 必須是 `RouteCatalog`（以 `type()` 判定）；`catalog.route` 必須是 mapping，只以 `in` 與 `[]` 讀 `route_id`、`route_source`、`category_scheme` 三個鍵，值必須是字串（純 `str` 複本）；缺鍵、非字串、不是 mapping 都是 RI-3。目錄自己的 `category_scheme` 不依 SG-5 檢查（不合 SG-5 的目錄與合格的表頭必然不同：檢查函式報 RI-1，重建函式進入重建或 RI-3）。不讀 `route_segments`、`checkpoints`，不寫入任何紀錄（C-25-4） | CL-RTE-1 第 2 項；CL-RTE-3 第 3 項；CL-RTE-4 第 4 項；CS-3「不修改既有的路線目錄」 |
| D-27-5 | **相同時**：`rebuild_catalog` 回傳傳入的同一個 `catalog` 物件（`is`），不呼叫 `build_catalog`，也不讀 `route`、`stations` 等其他輸入（所以 `route=None`、`stations=None` 時也回傳） | CS-2「相同時原樣回傳既有的路線目錄（不重建）」；AC(4) |
| D-27-6 | **不同時的順序**：(1) 目錄的 `route_source` 不是 `routing` 或 `target_gpx`（含 `trip` 與未知值）→ RI-3（`route_source_not_rebuildable`），不看幾何；(2) `route is None` → RI-3；(3) 以 `_call` 讀幾何：不是 `AdoptedRoute` 或 `route_id` 不是字串 → RI-3；(4) 幾何的 `route_id` 與目錄不同 → RI-3；(5) 呼叫 `build_catalog(route, <表頭 scheme 的純 str>, ...)` | CS-3（含「`route_source = trip` 的示範路線……一律屬於這一種」）；SP-1 |
| D-27-7 | **`build_catalog` 的失敗**：任何 `Exception`（RTE-2 的 `CatalogError`、RTE-1 的 `SegmentingError`，以及任何其他例外）都換成新的 `CatalogRebuildError(rebuild_failed)`，在 `except` 區塊結束之後才拋出；不依例外型別判斷來源，不回傳部分結果 | C-25-5；CS-3；CL-RTE-4 第 4 項「建立失敗時不回傳部分結果」 |
| D-27-8 | **重建結果的自我核對**：回傳前確認新目錄的 `route_id` 等於既有目錄、`category_scheme` 等於表頭（兩者都是 `build_catalog` 自己的純值）；不符時 RI-3。理由：幾何的 `route_id` 在本模組讀過一次、`build_catalog` 會再讀一次；呼叫者的物件若兩次回傳不同的值，不得因此回傳另一條路線的目錄（測試 `ShiftingRoute`） | H-4 fail closed；CS-3「幾何的 `route_id` 與路線目錄不同」 |
| D-27-9 | **呼叫者物件的讀取（R-27-1、CL-RTE-1、CL-RTE-3、CL-RTE-4）**：與 `checkpoints.py` 相同的結構。表頭、目錄與幾何的每一個操作都在 `_call(固定原因, 固定說明, reader, ...)` 中執行；reader 只回傳純值（`str.__str__` 的複本與標記），從不拋出本模組的錯誤；`_call` 把任何 `Exception`（含呼叫者自建的 `CategorySchemeMismatchError`、`CatalogRebuildError`）換成新的 `CatalogRebuildError`。種類一律以 `issubclass(type(value), ...)` 判定（不讀 `__class__`）。比較只在純複本上進行，所以覆寫 `__eq__` 的字串不能讓兩個 scheme 看起來相同。`in` 為 False 是缺鍵（RI-3），呼叫者 mapping 內部吞掉的例外不可觀察。公開函式攔截本模組的兩種錯誤，清除 `__cause__`、`__context__` 後在該物件的 handler 內重新拋出；不攔截非 `Exception` 的 `BaseException` | CL-RTE-1 第 2、4 項；CL-RTE-3 第 1、3、4 項；CL-RTE-4 第 1、4 項；派工內容的「重要經驗」 |
| D-27-10 | **訊息**：只有固定原因與固定說明；不含座標、scheme 字串、`route_id`、站或途經點的值、路徑（DD-RTE-3 允許 `route_id`，本模組選擇不放） | DD-RTE-3；H-2 |
| D-27-11 | **`builder` 與 `catalog_version`**：本模組不計算版本，也不更改 `builder`；重建後的版本由 `build_catalog` 依 RC-3 計算（`builder` 是 `"rte-1"`），測試以 RC-3 的範圍獨立重算核對 | CL-RTE-5 第 4 項；AC(2) |
| D-27-12 | **測試檔**：RTE-4 的單元測試放在新檔 `tests/test_routes_rebuild.py`（範圍允許「本 Ticket 的其他新測試檔」）；跨 Ticket 整合放在 `tests/test_integration_rte.py`。整合測試沿用 `tests/test_routing_engine.py` 的合成 engine 替身與 GPX helper（以 `import test_routing_engine as eng`，與既有測試相同的做法），不修改它 | 範圍；E-5 |
| D-27-13 | **整合測試的幾何與預期值**（R-27-2）：見 E-3。`ridden_share_pct` 的預期值依各案例的幾何事先寫定：N 由每個 leg 的 haversine 長度依 RS-3 求得（並確認長度不在 100 m 倍數的 ±1 m 內）；n 由條件 D（計入整個 leg）與 Z（不計入任何點）求得；值以測試中另寫的 RS-6 算出。斷言 100 的兩個目標 GPX 案例，每個 leg 都在斷言前核對 D 與 L；快照路線（值 50）在去程核對 D、L，在回程核對 Z。不作反向或「同一條路」的一般性斷言 | R-27-2；CL-RTE-2 第 4～7 項；R-26-5 (a) |
| D-27-14 | **AC(6) 的封閉**：整合測試的 autouse fixture 把 `socket.socket`、`create_connection`、`getaddrinfo` 換成失敗，並把 `builtins.open`、`io.open` 換成：以寫入模式（`w`、`x`、`a`、`+`）開啟 `tmp_path` 以外的路徑時失敗。另有一個測試確認這個封閉本身有效 | AC(6) |

沒有需要 Design Authority 裁決才能繼續的語義問題；D-27-2、D-27-3 與 D-27-6 的讀法列為 concerns（第 7 節）供 Reviewer 判斷。

## 5. Artifacts

| 檔案 | 變更 | SHA-256（`33a7d15`） |
| --- | --- | --- |
| `src/moto_copilot/routes/rebuild.py` | 新增 | `63239d5f005be984ee9bc13bbb0353ea71b8795b411075fea7ddaebe668d6245` |
| `tests/test_routes_rebuild.py` | 新增 | `fe8ccae8a00e71525ba35b98e373823394b64c1d65a1c0fb1ddc95ce25358b21` |
| `tests/test_integration_rte.py` | 新增 | `b7eaeaa4fda3c61828b012570b60d8dbd04a2ee76750523479f65863e71611f1` |
| `src/moto_copilot/routes/__init__.py` | 只增加匯出（+5） | `fb3c7b5a2a93f31d7fc75fa598f5e5e30b1b94548defe1a14e4bf78d611e58c4` |
| `docs/governance/records/worklog/issue-27.md` | 本 worklog（record-only commit） | — |

## 6. Verification

### E-1 pytest（subject `33a7d15`，工作目錄乾淨）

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
........................................................................ [ 28%]
........................................................................ [ 30%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 84%]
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
......................................                                   [100%]
4790 passed in 230.15s (0:03:50)
```

沒有 xfail、skip（輸出只有 `.`）。執行前 `git rev-parse HEAD` 是 `33a7d15ad26dc0f8c6a676175f9af1fa8b695188`、`git status --short` 為空；執行後 `git status --short` 只有執行期間新建的本 worklog（`?? docs/governance/records/worklog/issue-27.md`），測試沒有留下任何檔案。另外兩個新測試檔單獨執行：`74 passed`。

### E-2 AC 對測試（全部 PASS，於 `33a7d15`）

`R` = `tests/test_routes_rebuild.py`，`I` = `tests/test_integration_rte.py`。

| AC | 內容 | 測試 | 結果 |
| --- | --- | --- | --- |
| AC(1) RI-1（CS-1） | `category_scheme` 不同時檢查函式拋出 RI-1；相同時通過；任何一個字元不同都是 RI-1；RI-1 與 RI-3 是不同型別 | R `test_ac1_ri1_different_schemes_raise_the_ri1_error`、`test_ac1_cs1_the_same_scheme_passes_the_check`、`test_ac1_cs1_any_character_difference_is_ri1`（3 例）、`test_cl_rte4_ri1_and_ri3_are_separate_types`；I 的兩個 `test_srte_ac2_*` 在重建前都斷言 RI-1 | PASS |
| AC(2) RI-2（CS-2） | 重建的目錄 `category_scheme` 等於表頭；每段類別等於 `pace.classify(曲率, 200, 500)`（曲率離門檻 > 5，類別確實改變：`C1 C2 C3 C1 C1 C1` → `C1 C1 C2 C1 C1 C1`）；段數、長度、累計長度、終點、檢查點、路線紀錄的其他欄位與 `station_snapshot_version` 不變；`catalog_version` 不同，且等於以 RC-3 範圍（`builder` `"rte-1"`）獨立重算的值；既有目錄沒有被修改；之後 `compute_eta` 成功、`validate_eta_output(...) == []`、`validate_route_catalog(...) == []`；`build_catalog` 恰被呼叫一次，參數是同一個幾何、表頭 scheme 的純 `str` 與原樣的其他輸入 | R `test_ac2_ri2_the_rebuilt_catalog_uses_the_pace_tables_scheme_and_keeps_everything_else`、`test_ac2_a_rebuild_with_a_one_way_target_gpx_catalog`；I `rebuild_and_eta`（三條路線） | PASS |
| AC(3) RI-3（CS-3） | 幾何是 `None`、`route_id` 不同、不是 `AdoptedRoute`（字串、mapping）；表頭 scheme 不合 SG-5（11 種：`curv-spike0-80-250`、前導零、c1 > c2、缺一個值、全形數字、結尾換行、空字串、`curv-mock`、`None`、整數、list）；表頭缺 `category_scheme`、不是 mapping（3 種）——都拋出 RI-3、沒有回傳、既有目錄的紀錄（深複本比較）不變、`build_catalog` 沒有被呼叫；mock 資料集的 R01（`route_source = trip`）配不同的 scheme：幾何是 `None`、`trip` 幾何、甚至一條可用的 `routing` 幾何都得到 RI-3（`route_source_not_rebuildable`）；`trip`、未知、大小寫不同的 `route_source` 都不重建；`build_catalog` 失敗（加油站清單 `None`、壞的加油站、途經點鍵不符、空名稱、空快照版本、壞的 leg、偏離路線的途經點）都是 RI-3（C-25-5 的兩種錯誤型別都涵蓋）；幾何在檢查後改變 `route_id` 時沒有目錄 | R `test_ac3_ri3_without_usable_geometry`（4 例）、`test_ac3_ri3_a_pace_scheme_that_does_not_match_sg5`（11 例）、`test_ac3_cl_rte3_a_pace_header_without_category_scheme_or_not_a_mapping_is_ri3`、`test_ac3_ri3_the_mock_demo_route_r01_with_a_different_scheme`、`test_ac3_cs3_only_routing_and_target_gpx_catalogs_are_rebuilt`（3 例）、`test_ac3_ri3_when_build_catalog_fails_nothing_is_returned`（7 例）、`test_ac3_h4_a_geometry_that_changes_its_route_id_after_the_check_gives_no_catalog`；I `test_cs4_without_geometry_the_guard_gives_no_catalog_to_compute_eta` | PASS |
| AC(4) | 相同時回傳同一個物件（`is`），沒有呼叫 `build_catalog`，紀錄不變；其他輸入不被讀（`route=None`、`stations=None` 也回傳） | R `test_ac4_the_same_scheme_returns_the_existing_catalog_and_does_not_rebuild` | PASS |
| AC(5) 整合（SRTE-AC2） | (i) 合成的來回 engine 回覆經 `FakeEngine` 存入 `tmp_path` 的 `SnapshotStore`，再以 `get_route(..., snapshot_mode=True)` 與拒絕連線的 transport 讀回（與存入的相同）；(ii) 合成的目標 GPX 位元組經 `get_route` 取得單向與來回各一條；(iii) `build_catalog`：兩個方向都經過的站 `SYN-ST-BOTH`（兩個 `fuel_station`，`checkpoint_id` 不同，分在折返兩側）、只在去程的 `SYN-ST-OUT`、在路線上（< 10 m）的國道服務區站 `SYN-ST-FWY`（沒有檢查點）、200 m 外的 `SYN-ST-FAR`（沒有檢查點），距離以 `nearest_on_shape` 核對；途經點兩個方向各一個 `waypoint`，`turnaround` 在 `n_out`；(iv) `compute_ridden_share` 以表頭的 `trip_ids`（T901～T903），T999 不被使用（見 R-27-2）；(v) 合成的衍生路段表（`validate_derived_segments == []`）經 `build_pace_table` 得到 `curv-tercile-200-500`（`validate_pace_table == []`），與目錄的 `curv-tercile-80-250` 不同；(vi) RI-1 → RI-2 → `compute_eta`：快照路線的 `breaks` 一筆在去程的 `waypoint`、一筆在 `turnaround`，每段的 `break_time_s` 依檢查點位置核對，`typ_seg_time_s` 依重建後的類別與新配速核對；`validate_route_catalog`、`validate_eta_output` 都是 `[]`。每一步都呼叫實際的函式 | I `test_srte_ac2_routing_round_trip_from_snapshot_mode_through_every_step`、`test_srte_ac2_target_gpx_routes_through_every_step`（`one_way`、`round_trip`） | PASS |
| AC(6) | 沒有網路、只寫入 `tmp_path`：autouse fixture（D-27-14）；快照路線的測試結束時 `tmp_path` 只有快照檔；目標 GPX 的測試 `tmp_path` 是空的；封閉本身的測試 | I 全部（autouse `sealed`）、`test_ac6_the_seal_refuses_network_and_writes_outside_tmp_path` | PASS |
| AC(7) | AST：`rebuild.py` 不匯入 `moto_copilot.pace`、`experiments`、HTTP／socket 模組、`logging`、`routes.catalog`；沒有 `open`、寫入、刪除、改名、`print`、logging、`urlopen`、`exec`／`eval`、`getenv`、`system`、`popen` 的呼叫；沒有 `environ`、`stdout`、`stderr` 的屬性 | R `test_ac7_rebuild_py_imports_no_pace_experiments_http_or_logging_and_opens_or_writes_nothing` | PASS |
| CS-4 | `compute_eta` 自己接受舊目錄（不比較 scheme），守門以 RI-1 拒絕；沒有幾何時 RI-3、沒有回傳任何目錄 | R `test_cs4_a_catalog_rejected_by_the_guard_is_not_returned_and_compute_eta_does_not_check_by_itself`；I `test_cs4_without_geometry_the_guard_gives_no_catalog_to_compute_eta` | PASS |

**R-27-1（CL-RTE-1、CL-RTE-3、CL-RTE-4）**。每一例都在一般呼叫與呼叫端自己的 `except` 區塊中各執行一次（`raises_in_both`），並斷言：型別恰為本模組的錯誤；`vars(error) == {"reason"}`；`str`、`repr`、`args` 與 `traceback.format_exception` 全文都不含合成的座標字串與 `SYN-SECRET`；`__cause__` 與 `__context__` 都是 `None`；兩次的 reason 相同。

| 情形 | 測試 | 結果 |
| --- | --- | --- |
| 表頭的 `in` 拋出 `ValueError`、`KeyError`；`[]` 拋出 `ValueError`、`TypeError`、呼叫者自建的 `CategorySchemeMismatchError`、`CatalogRebuildError`、任意 `Exception` 子類別；`in` 回傳 `__bool__` 會拋出的物件——檢查函式與重建函式都是 RI-3（`unreadable_pace_header`），**不是 RI-1、不是相同、沒有重建**（目錄的 scheme 與表頭文字相同，`build_catalog` 沒有被呼叫，目錄不變） | R `test_r27_1_a_pace_header_that_raises_is_ri3_never_the_same_and_never_rebuilt`（9 例） | PASS |
| 表頭的值是覆寫 `__eq__`／`__ne__`／`__hash__`／`__str__`（都會拋出）的字串子類別：只讀純複本，它的方法從不執行；「與一切相等」的字串子類別不能讓不同的 scheme 通過 | R 同上第 9 例、`test_r27_1_a_scheme_value_is_compared_as_a_plain_copy` | PASS |
| 表頭以 `__class__` 謊稱 `dict`，或 `__class__` 拋出 `AttributeError`、`ValueError`、`KeyError`：一律 `invalid_pace_header`（reason 不隨例外型別改變，CL-RTE-4 第 1 項） | R `test_r27_1_cl_rte4_the_kind_of_a_header_is_decided_from_its_type_not_its_class_attribute`（4 例） | PASS |
| `collections.abc.Mapping` 的 `[]` 拋出 `KeyError` 時 `in` 為 False：缺鍵，RI-3（`missing_category_scheme`），不是相同 | R `test_cl_rte3_a_key_the_callers_mapping_hides_internally_is_missing_not_the_same` | PASS |
| 目錄：路線紀錄的 `in` 拋出、`[]` 拋出呼叫者自建的 RI-1 型別、`catalog.route` 的讀取拋出、`in` 回傳壞的布林、紀錄不是 mapping、缺 `category_scheme`、scheme 不是字串、不是 `RouteCatalog`、`None`——配不同與相同的表頭都是 RI-3，沒有重建 | R `test_r27_1_cl_rte4_a_catalog_that_cannot_be_read_is_ri3_never_the_same_and_never_rebuilt`（9 例） | PASS |
| 幾何的 `route_id` 讀取拋出呼叫者自建的 RI-1 型別：RI-3（`unreadable_geometry`） | R `test_r27_1_a_geometry_that_raises_while_read_is_ri3` | PASS |
| 加油站物件在 `build_catalog` 內拋出含座標的 RI-1 型別：RI-3（`rebuild_failed`），不帶訊息與 chain | R `test_r27_1_a_station_object_that_raises_inside_build_catalog_is_ri3_without_its_message` | PASS |
| `KeyboardInterrupt`（表頭、目錄、幾何）不被攔截 | R `test_r27_1_exceptions_that_are_not_exception_subclasses_pass`（3 例） | PASS |
| 訊息不含 scheme 文字、`route_id`、`snapshot_id` | R `test_dd_rte3_error_messages_hold_no_scheme_text_or_route_id` | PASS |

**R-27-2（CL-RTE-2）**

| 要求 | 證據 | 結果 |
| --- | --- | --- |
| 配速行程軌跡是合成的，沿路線的點距不超過 50 m | T901 是去程折線本身的點（x 每 10 m 一點，沿線點距不超過約 12 m）；T902、T903 在 2 km 外（點距 40 m）；T999（不是配速行程）點距 25 m | 成立 |
| 斷言值等於依幾何事先算出的 (n, N) 套用 RS-6 | 快照來回路線：`RouteCoverage(50, 32, 63)`，其中 N = 32 + 31 由兩個 leg 的 haversine 長度（約 3101.9 m、3025.1 m）依 RS-3 求得，n = 32 由去程的 D 與回程的 Z 求得，值由測試中另寫的 `rs6`；兩條目標 GPX 路線：n = N = 各 leg 取樣點數的總和、值 100 | 成立 |
| 斷言 100（或 ≥ 95）時核對 D 與 L | 兩條目標 GPX 路線的每個 leg 在斷言前以 `condition_d`（每 ≤ 10 m 一個位置到最近的列出軌跡點 ≤ 45 m，haversine，不經過 `coverage.py`）與 `condition_l`（取樣點 ≥ 3、長度不貼近 200 m）核對 | 成立 |
| 不作一般性的反向或「相同」斷言 | 沒有反向的斷言；「100」只在 D、L 核對之後斷言；模組說明與測試說明沒有把反向相同或「同一條路就是 100」寫成性質 | 成立 |
| RS-1：未列出的行程永不使用 | T999 的軌跡沿著快照路線的回程（`condition_z` 對 T999 不成立），若被使用值會改變；結果是 50 | 成立 |

### E-3 合成資料

- 座標全部以公式產生：`at(x, y)`／`xy(x, y)` 是 0°N、0°E 以東 x 公尺、以北 y 公尺（外海），不是任何人騎乘的地點。去程：x 0～3000 m、每 10 m 一點，y = 0（x < 1000）、8 sin(2πx/250)（1000 ≤ x < 2000）、25 sin(2πx/250)（x ≥ 2000），三段曲率約 0、174、465 deg/km；engine 路線的回程是 y = 140 的直線（x 3000 → −25，每 25 m）；目標 GPX 來回的回程是去程向北平移 10 m 並倒序。
- 加油站 `SYN-ST-BOTH`、`SYN-ST-OUT`、`SYN-ST-FWY`、`SYN-ST-FAR`，名稱 `Synthetic ...`；途經點 `Synthetic via A`（x 1500, y 0，即 `tests/routing_synthetic.py` 的 via 位置）；路線名稱 `Synthetic origin - Synthetic destination`；快照版本 `SYN-STATION-SNAPSHOT-1`。
- 衍生路段表：行程 T901～T903（捏造），每趟 6 段、每段 1000 m，曲率依類別寫定（低 5～42、中 200～262、高 500～652），行進時間 50～105 s，短停 0 或 6 s；`category_scheme`、`ingest_version` 取 `IngestParams()`。三分位因此恰為 200 與 500。
- engine 回覆以 `tests/test_routing_engine.py` 的 `route_body`、`trace_body`（自寫的 polyline6 編碼）由上述點產生；GPX 位元組以同檔的 `gpx()` 產生。mock 資料集 R01（捏造的值）只用於 AC(3)。
- 例外測試的「秘密」值是 `0.0123456, 0.0234567 SYN-SECRET`（合成）。
- diff 中沒有真實軌跡、住家附近的座標、真實行程代號的對應或真實的加油站資料。

### E-4 沒有網路請求

- 兩個新測試檔的 autouse fixture 都把 `socket.socket`、`create_connection`、`getaddrinfo` 換成會讓測試失敗的函式。快照的建立只經 `FakeEngine`（不連網的傳輸替身），讀回時用 `refusing_transport`；目標 GPX 以 `ValhallaClient(refusing_transport)` 與不能使用的 store（`Untouchable`）經 `get_route`。`rebuild.py` 不匯入任何網路模組（AC(7)）。

### E-5 既有檔案與「不得修改」的路徑

- 既有測試檔沒有修改。`git diff --stat b0978de..33a7d15`：

```text
 src/moto_copilot/routes/__init__.py |   5 +
 src/moto_copilot/routes/rebuild.py  | 298 ++++++++++++++
 tests/test_integration_rte.py       | 427 ++++++++++++++++++++
 tests/test_routes_rebuild.py        | 763 ++++++++++++++++++++++++++++++++++++
 4 files changed, 1493 insertions(+)
```

- `git diff --name-only b0978de..33a7d15 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes/catalog.py src/moto_copilot/routes/segmenting.py src/moto_copilot/routes/checkpoints.py src/moto_copilot/routes/coverage.py experiments DESIGN.md README.md docs prototype` 沒有輸出：FM-6 程式指紋範圍不受影響（SPEC-RTE 第 4.10 節）。
- `tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_e1_run.py`、`tests/test_routes_pace_eta.py`、`tests/test_routes_segmenting.py`、`tests/test_routes_checkpoints.py`、`tests/test_routes_coverage.py` 在 E-1 的全套中通過。

### E-6 高風險類別的 self-verification（高風險 record §5 的清單；不是 audit）

**H-4（配速與 ETA 的缺漏與失敗處理）**
- 類別不一致時不計算：檢查函式以 RI-1 拒絕；`compute_eta` 本身不比較（CS-4 的測試證明它會接受舊目錄），所以守門是唯一的保護，接線屬 G-PLN（TI-RTE-PLN-1，C-27-4）。
- 無法重建時報錯：沒有幾何、別條路線、示範路線、表頭讀不到或不合 SG-5、目錄讀不到、`build_catalog` 失敗、重建結果不符——全部是 RI-3，沒有回傳值，既有目錄不變（深複本比較）。
- 不混用舊類別與新配速：重建只以表頭的 scheme 呼叫 `build_catalog`（突變「用目錄的舊 scheme」被抓到）；讀不到的表頭不被當成相同（突變「讀不到時回傳舊目錄」被抓到）；相同時才原樣回傳。
- 突變檢查（腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\mutate.py`，不在 repo；每次突變後以 SHA-256 確認檔案還原為 `63239d5f…6245`；以 `-x` 執行兩個新測試檔）：

| # | 突變 | 結果（第一個失敗的測試） |
| --- | --- | --- |
| M1 | `_call` 讓呼叫者的例外傳出 | 抓到（`test_r27_1_a_pace_header_that_raises_is_ri3_never_the_same_and_never_rebuilt[contains_raises]`） |
| M2 | `_call` 改成 `raise … from exc` | **未抓到：等價突變**。公開函式的 `_detached` 一律清除 `__cause__`、`__context__`，所以向外的錯誤不變；M2＋M3 同時套用時被抓到（`test_ac1_ri1_different_schemes_raise_the_ri1_error`） |
| M3 | 公開函式不清除 chain | 抓到（`test_ac1_ri1_different_schemes_raise_the_ri1_error`） |
| M4 | 表頭的值以呼叫者的物件比較（不複製） | 抓到（`test_r27_1_a_scheme_value_is_compared_as_a_plain_copy`） |
| M5 | 不檢查表頭 scheme 的 SG-5 | 抓到（`test_ac3_ri3_a_pace_scheme_that_does_not_match_sg5[curv-spike0-80-250]`） |
| M6 | 讀不到或不合格的表頭當成相同（回傳舊目錄） | 抓到（同上） |
| M7 | 不比較幾何的 `route_id` | 抓到（`test_ac3_ri3_without_usable_geometry[other_route_id]`） |
| M8 | 以目錄的舊 scheme 重建 | 抓到（`test_ac1_cs1_the_same_scheme_passes_the_check`） |
| M9 | 種類以 `isinstance` 判定 | 抓到（`test_r27_1_cl_rte4_the_kind_of_a_header_is_decided_from_its_type_not_its_class_attribute[None]`） |
| M10 | 不以 `route_source` 拒絕示範路線 | 抓到（`test_ac3_ri3_the_mock_demo_route_r01_with_a_different_scheme`） |
| M11 | 拿掉重建結果的自我核對 | 抓到（`test_ac3_h4_a_geometry_that_changes_its_route_id_after_the_check_gives_no_catalog`） |
| M12 | RI-3 是 RI-1 的子類別 | 抓到，但第一版只因建構子不相容在收集時失敗；變體 M12b（建構子可用）被 `test_cl_rte4_ri1_and_ri3_are_separate_types` 抓到 |
| M13 | `build_catalog` 的失敗不轉成 RI-3 | 抓到（`test_ac3_ri3_when_build_catalog_fails_nothing_is_returned[stations_none]`） |
| M14 | 相同時仍然重建 | 抓到（`test_ac4_the_same_scheme_returns_the_existing_catalog_and_does_not_rebuild`） |
| M15 | 目錄的 scheme 以呼叫者的物件讀取（不複製） | 抓到（`test_r27_1_cl_rte4_a_catalog_that_cannot_be_read_is_ri3_never_the_same_and_never_rebuilt[route_scheme_not_a_string]`） |
| M16 | 不合 SG-5 的表頭報 RI-1 而不是 RI-3 | 抓到（`test_ac3_ri3_a_pace_scheme_that_does_not_match_sg5[curv-spike0-80-250]`） |

**H-2（路線幾何與合成 fixture）**
- `git ls-files | grep -Eic "^data/|\.gpx$|(^|/)\.env"` 是 0。
- 新增檔案中的座標全部來自 E-3 的公式；R01 的座標是 mock 資料集的捏造值。
- `rebuild.py` 不開檔、不寫檔、不送出請求、不寫 log（AC(7) 的 AST 測試）；整合測試在寫入 `tmp_path` 以外的檔案或使用 socket 時失敗（AC(6)）。
- 例外訊息只有固定原因與固定說明（D-27-10）；呼叫者物件的例外全部被取代、不帶 chain（R-27-1 的 9＋1＋4＋1＋9＋1＋1 例，各在兩種呼叫情境）；突變「讓原例外傳出」「拿掉 detach」被抓到，「`raise … from exc`」是等價突變（見上表）。
- 回傳的目錄含路段終點座標（契約 2），保存與否由呼叫者決定（DD-RTE-3）；`RouteCatalog` 的 `repr` 不含座標（RTE-2）。

### E-7 用語

- `rebuild.py` 與兩個新測試檔以 `grep -iE "p90|percentile|validated|verified|accura|google|guarantee|same road|ridden the"` 檢查：`rebuild.py` 沒有命中；測試檔原有一處「the same road」描述合成的 GPX 回程，已改為「the outbound shape shifted 10 m north」，之後沒有命中。
- 沒有把 200 m、100 m、50 m、3 點或 FP-4 的對應描述為已驗證；沒有把 `ridden_share_pct` 寫成騎過同一條路或騎過的全部道路；沒有 P90、百分位數或 Google Maps 的陳述；國道檢查不寫成主管機關的驗證。整合測試的模組說明寫明這些數字只表示程式在這些合成案例上的行為。本 worklog 的數字都是合成資料上的測試結果，不描述產品在真實路線上的表現。

### 其他核對

- 測試後 `git status --short` 為空（commit `33a7d15` 之後、本 worklog 之前）；全套與突變都以 `-p no:cacheprovider` 執行。四個程式與測試檔都是 LF。
- CL-RTE-5 的一致性：整合與單元測試只斷言重建後版本不同（因 `category_scheme` 與類別改變）與 RC-3 的重算；沒有斷言站座標的變動會改變版本；`builder` 沒有被更改。

## 7. Concerns（都不阻擋）

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| C-27-1 | D-27-2：`check_category_scheme` 在表頭或目錄讀不到、表頭缺鍵或不合 SG-5 時拋出的是 RI-3 的型別（`CatalogRebuildError`），雖然該函式不重建。依據是 CL-RTE-3 第 3 項（RTE-4 的表頭缺鍵或不合 SG-5 是 RI-3）與 CL-RTE-4 第 4 項（不得當成相同）；若 DA 認為檢查函式需要第三種失敗型別，屬本 Ticket 的 targeted correction | Reviewer（R1）；必要時 Design Authority |
| C-27-2 | D-27-3：目錄與表頭帶**同一段不合 SG-5 的文字**時（只會出現在手工組成的目錄，例如 mock 的 R01 與 mock 表頭的 `curv-mock`），CS-2「相同時原樣回傳」與 CS-3／CL-RTE-3 第 3 項「表頭不合 SG-5 是 RI-3」字面上都適用；本實作採 RI-3（fail closed）。`build_catalog` 產生的目錄不受影響 | Reviewer（R1）；必要時 Design Authority |
| C-27-3 | D-27-6：CS-3 只要求幾何的 `route_id` 與目錄相同；本實作不比較幾何與既有目錄的其他內容（例如 `snapshot_id`、折線）。同一個 `route_id` 的另一份幾何會得到依該幾何建立、內部一致的新目錄（`catalog_version` 隨之不同）。是否應要求同一份快照，屬 G-PLN 的整合 | Design Authority（G-PLN，TI-RTE-PLN-1） |
| C-27-4 | CS-4：`pace.compute_eta` 不比較兩個 scheme（測試證明它接受舊目錄），本 Ticket 只提供守門；主程式在每一次 ETA 之前呼叫 `rebuild_catalog`（或 `check_category_scheme`）的接線不在本 Ticket | Design Authority（G-PLN，TI-RTE-PLN-1） |
| C-27-5 | C-25-4 的延續：`RouteCatalog` 的紀錄是可變 dict；本模組只讀，但呼叫者在守門之後修改 `catalog.route["category_scheme"]` 或路段類別，守門的結論就不再對應內容 | Design Authority（G-PLN） |
| C-27-6 | 兩個新測試檔各自有一份相同的合成衍生路段表與去程幾何（為了讓整合測試不依賴單元測試檔）；修改其中一份時要同步 | Reviewer（R1）判斷是否需要合併 |
| C-27-7 | NV-RTE-2（真實路線與真實配速行程上的類別、`ridden_share_pct` 的表現）：**NOT VERIFIED**，本 Ticket 只以合成資料證明程式行為 | acceptor（RB-7、第一次真實路線請求的指示） |

## 8. Audit status

- Formal：本 Ticket 的 independent audit **required**（Bindings 第 5 節；高風險類別 H-4、H-2，依高風險 record §5 的最低核對範圍）。尚未進行；由 Orchestrator 依 Bindings 第 3.7 節派工。本 worklog 的 self-verification 與突變檢查不是 audit。

## 9. Remaining work

- Independent audit（Orchestrator 派工）；之後依 findings 作 targeted correction。
- SPEC-RTE 的 Spec Integration Audit（SRTE-AC1～AC6）由 Orchestrator 在四張 Ticket 結案後派工；本 Ticket 提供 SRTE-AC2 的測試。
- 沒有需要 acceptor 或 Design Authority 才能繼續本 Ticket 的事項。

## 10. Audit 之後的狀態（P8 紀錄，2026-11-20）

本節是 record-only 更新（Bindings 第 7 節），不改變受審 subject；第 1～9 節的既有文字保留。

### 10.1 Audit

- R1（cycle 1，Codex `primary_reviewer`）：`docs/governance/records/audit/issue-27-c1-r1.md`，SHA-256 `673778aa6bc9bdd761f040bb1faddb862617e96ea769d3fd195037404b56b01d`（本 Executor 以 `sha256sum` 重算相同），由 commit `d2ed671` 寫入。受審 subject 是 detached `f2dfa81`（含實作 commit `33a7d15`）。**`Verdict: PASS`**：沒有 blocking 或 non-blocking 的 implementation finding，沒有 routing signal。
- Binding：run record 事件 101，Orchestrator 核對 Codex rollout 的 `turn_context` 集合為 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合。
- **不需要 targeted correction，也不需要新的 cycle。** 程式、測試與其他檔案不因本節修改。

### 10.2 Concerns 的最終狀態（依 R1 record 第 6 節）

| # | R1 的 disposition | 最終狀態 | Owner |
| --- | --- | --- | --- |
| C-27-1 | 契約內（CL-RTE-3 第 3 項、CL-RTE-4 第 4 項）；不需要 DA ruling，由 Reviewer 在 R1 處置 | 結案；`check_category_scheme` 讀不到或不合格時報 RI-3 維持 | Reviewer（已處置） |
| C-27-2 | 契約內（第 13 節的 clarification 優先；不合 SG-5 的表頭依 CL-RTE-3 是 RI-3，即使兩邊都是 `curv-mock`）；不需要 DA ruling | 結案；行為維持 | Reviewer（已處置） |
| C-27-3 | 實作符合 CS-3 明寫的 `route_id` 檢查；完整的幾何等價核對不是 #27 的要求，若需要由 G-PLN 設計 | 移交；#27 不修改 | DA／G-PLN（TI-RTE-PLN-1） |
| C-27-4 | 明確排除（CS-4、§6.4 排除）；主程式每次 ETA 前的接線 | 移交 | DA／G-PLN（TI-RTE-PLN-1） |
| C-27-5 | 已知的介面限制（RTE-2 的紀錄是 dict，本 Ticket 不寫入），沒有新的契約違反 | 移交；#27 不修改 | DA／G-PLN |
| C-27-6 | 可接受的測試維護取捨，不列 finding | 結案；不修改 | 之後的測試維護者 |
| C-27-7 | 維持 NOT VERIFIED（NV-RTE-2） | 移交 | acceptor（RB-7） |

### 10.3 移交的 tracked items

| ID | 內容 | Owner／required authority |
| --- | --- | --- |
| TI-RTE-PLN-1 | 主程式在每一次 `compute_eta` 前呼叫守門（C-27-4）；如需快照或折線內容的核對（C-27-3）與守門之後的修改管理（C-27-5），由 G-PLN 設計 | DA（G-PLN derivation） |
| NV-RTE-2 | 真實路線與真實配速行程上的類別、`ridden_share_pct` 的表現：NOT VERIFIED（C-27-7） | acceptor（RB-7、真實請求的指示） |
| NV-27-MUT | R1 沒有取閱 Executor scratchpad 中的突變腳本與逐次輸出（第 6 節 E-6 的表）；R1 的獨立測試與探測不依賴它，不影響 verdict。腳本 `C:\Users\yotsu\AppData\Local\Temp\claude\8019b8ae4c4de958\4aa33b53-7e44-4d34-b9b8-e631fb6f55c2\scratchpad\mutate.py` 不在 repo，可能被清除 | 若需要額外核對：派工者（Orchestrator）向 Executor 取得範圍內的原始證據 |

### 10.4 剩餘工作

- 第 9 節的「Independent audit」已完成（10.1）。#27 的結案由 Orchestrator 依 orch-default §7 判定；本 worklog 不宣告 closure。
- SPEC-RTE 的 Spec Integration Audit 由 Orchestrator 派工（第 9 節第 2 項不變）。
