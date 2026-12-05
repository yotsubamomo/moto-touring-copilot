# Worklog — Issue #65（WX-2）：界線檔的轉換（`src/moto_copilot/routes/boundary_import.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | WX-2（GitHub Issue #65），SPEC-WX v1 的 Ticket（§6.2；W-RTE-TOWN 的一部分），cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-wx.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 199 是本次派工；Bindings m9 的並行度 2，與 SRC-9（#70）並行。本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（判定 3.3：資料來源與授權的陳述——`source` 的字串由呼叫者給、原樣寫出，本模組不自行產生出處或授權）、**H-4**（判定 3.4：拒絕而不是猜測——任何不符整份拒絕，沒有預設編碼、沒有部分結果）；依 SPEC-WX §6.2 的標示。FM-6 不觸及 |
| 狀態 | cycle 1：實作 `8f7c3ef` 完成，乾淨 LF worktree 的完整 pytest `15386 passed in 555.12s`：**DONE_WITH_CONCERNS**（第 10 節；C-1、C-2 交 DA） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `ddf76b8`；工作期間其他 session 在同一 checkout 加了 commit（至 `cd3a99b`，都不碰本 Ticket 的檔），實作 commit 的 parent 是 `cd3a99b`。commit 時 `git status --short` 除了本 Ticket 的兩個新檔，只有 SRC-9 的 `sources/forecast.py`、`tests/test_sources_forecast.py`（未 stage、未觸碰）與 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 受審 subject | 實作 commit **`8f7c3ef`**（第 11 節）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-WX v1 → Issue #65。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show cd3a99b:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-WX v1，`docs/governance/records/decisions/derivation-spec-wx.md`（最後的變更 `5547cc1`，加入 §15 CL-WX-8～10；派工到實作 commit 之間沒有變更） | `12af40f25c009422824b4573b164819ce9cc61ca44434ec76a639c2fca97be90` |
| 高風險類別 | `decision-20261117-high-risk-categories.md` 第 3.3、3.4、5 節 | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| 上游 | WX-1（#64，已結案）：`src/moto_copilot/routes/towns.py`（`362e6eb`）、worklog `issue-64.md`（含 §13；C-4、C-5）、`audit/issue-64-c1-r1.md`；W-RTE-TOWN-FETCH 的 worklog `20261128-rte-town-fetch.md` | — |
| Ticket | GitHub Issue #65：SPEC-WX §6.0＋§6.2＋引用行 | Body UTF-8 SHA-256 `39ee609088e88004f704f082962179128b093afaea3fe03ac7a98393c0560981`（run record 第 262 行，事件 172 建立）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub 寫入；C-7），以 SPEC-WX §6.0、§6.2、§15 的原文工作 |

適用於 WX-2 的契約內容：§5 的 DD-WX-10（代號對照，只作為不在本 Ticket 核對的背景）、DD-WX-11（格式）；§6.0 的共通規則；§6.2 的範圍、檔、AC(1)～(4)、依賴、讀取原始檔的授權、H-3、H-4；§15 的 CL-WX-1 (1)～(3)（恰好一組 `TOWN_MOI_[0-9]{7}`、其他組忽略並寫進 `source.ignored_layers`、`source.layer`；(4) 屬 W-RTE-TOWN-CONVERT）、CL-WX-2 (1)～(2)（欄位常數、值的處理與語法；(3)、(4) 屬 W-RTE-TOWN-CONVERT）、CL-WX-3（`source` 的字串由呼叫者給、原樣寫出）、CL-WX-4 (1)～(4)（編碼、座標系統、成員名稱、座標範圍）；CL-WX-6 (1)（`routes/__init__.py` 帶進的模組在契約內）。CL-WX-5、CL-WX-7～10 與本 Ticket 無關（WX-3、WX-4、WX-5 的事項）。

**派工的追加限制**：只新增 `src/moto_copilot/routes/boundary_import.py`、`tests/test_routes_boundary_import.py` 與本 worklog；只用合成資料（測試內以 `struct` 產生 SHP／SHX／DBF）；沒有網路；不讀 `.env`；突變的證據只寫到 scratchpad；測試不論 `tmp_path` 在 repo 之內或之外都要通過；FM-6 不變；私有資料閘門只用 `git ls-files` 的計數；完整 pytest 在由實作 commit 建立的乾淨 LF worktree 中執行（離線的 venv）；不碰 SRC-9、WX-3、SRC-6 的檔；只以明確路徑 stage 並用 `git commit --only`；實作與 worklog 分兩個 commit；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`。`../src-boundary-raw/` 只能唯讀，只用來確認 DBF 的欄位名稱、編碼與 `.prj` 的寫法（第 8.1 節）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a14644c9288a36f80`（`agent-a14644c9288a36f80.meta.json`：`agentType` 是 `gov-executor`，description「Executor: WX-2 (#65)」，`pickedEffortModel` 是 `claude-opus-5-5`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時觀測到 {(`claude-opus-5-5`, `high`): 115 則}，只有一個元素，等於事件 199 的 mapping。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**（§6.2 列出的檔）：

- `src/moto_copilot/routes/boundary_import.py`：`convert_boundaries(zip_bytes, *, retrieved, dataset, resource_url, license) -> bytes`、`parse_polygon_shp(shp_bytes)`、`BoundaryImportError`；常數 `TOWN_AREAS_FORMAT`、`MAIN_LAYER_PATTERN`、`SHAPEFILE_EXTENSIONS`、`TOWN_CODE_FIELD`（`TOWNCODE`）、`TOWN_NAME_FIELD`（`TOWNNAME`）、`COUNTY_CODE_FIELD`（`COUNTYCODE`）、`COUNTY_NAME_FIELD`（`COUNTYNAME`）、`TOUCH_EPS_DEG`。匯入只有標準函式庫（`hashlib`、`io`、`json`、`math`、`re`、`struct`、`unicodedata`、`zipfile`、`zlib`、`datetime`）；不匯入 `routes.towns` 或任何其他專案模組。
- `tests/test_routes_boundary_import.py`：27 個測試函式，collect 為 **166 個測試**（其中 114 個是 AC(2) 的拒絕案例）。合成的 SHP／SHX／DBF 以 `struct` 產生，ZIP 以 `zipfile` 在記憶體中產生；沒有 fixture 檔。

**沒有修改**：`routes/__init__.py`（不在 §6.2 的檔中，所以 `boundary_import` 不從 `moto_copilot.routes` 匯出，與 CL-WX-6 (2) 對 `towns` 的處理相同）、`routes/towns.py` 與其他 `routes/`、`routing/`、`ingest/` 的檔；SRC-9 的檔（`sources/forecast.py`、`tests/test_sources_forecast.py`、`worklog/issue-70.md`）；WX-3、SRC-6 可能修改的 `plan/`、`planner/`、`sources/stations.py` 與其測試；FM-6 的 16 個檔；兩個 `prompts.py`；`experiments/`；其他既有測試與 fixture；`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue。

**排除**（§6.2、§7）：真實界線檔的轉換、讀回與代號核對（W-RTE-TOWN-CONVERT：CL-WX-1 (4)、CL-WX-2 (3)～(4)、CL-WX-4 (4) 的外框紀錄、CL-WX-5 (4)）；路段對應（WX-1）；逐段天氣與規則 3（WX-3、WX-4）；E2 的接線（WX-5）；鄉鎮快照是否進 git（TI-WX-GIT）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 全文；Implementation Profile §3～§5、§9；`decision-20261117-high-risk-categories.md` 第 3.3～5 節；SPEC-WX 全文（第 1～15 節）；`routes/towns.py`（`load_town_areas` 的核對、`SOURCE_KEYS`、`locate`）；worklog `issue-64.md`（全文，含 §13）與 `audit/issue-64-c1-r1.md` 的前段；W-RTE-TOWN-FETCH 的 worklog（全文）；run record 事件 187、197、199 與第 262 行；`issue-63.md` 的 venv 做法（C-12）；`tests/test_routes_towns.py` 的網路替身與匯入閉包測試的寫法；`routes/__init__.py`；`contracts/freeze_manifest.py` 的函式清單。
2. 唯讀檢視原始 ZIP 的檔頭（第 8.1 節），確認 FETCH worklog 記錄的欄位、編碼與 `.prj`。
3. 撰寫 `boundary_import.py` 與 `tests/test_routes_boundary_import.py`（第 6、7 節）。第一次執行的失敗都是測試本身（第 8.2 節）。
4. Self-verification（第 8 節）：新測試、73 個突變（scratchpad 的複本）、效能紀錄、`tmp_path` 的位置、FM-6、私有資料閘門、範圍、乾淨 LF worktree 的完整 pytest。
5. 本機 commit（實作與測試）`8f7c3ef`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。測試都在 `tests/test_routes_boundary_import.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | 合成的 ZIP（兩個鄉鎮、一個有內環、一個有兩個 polygon）轉出的 JSON 能被 WX-1 的 `load_town_areas` 讀入，`locate` 的結果與手算相同 | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot`（鄉鎮 A：2,000 m 方形＋600 m 的洞；鄉鎮 B：與 A 共用一段東邊的 1,000 m 方形＋東北方 500 m 的島；DBF 中 B 在 A 之前。ZIP 另有被忽略的一組、`.sbn`、`.shp.xml`、metadata 與一個 cp950 名稱而沒有 UTF-8 旗標的成員，這些成員的資料都被改壞，讀到任何一個都會失敗。輸出與手寫的整份文件完全相同）；`test_ac1_locate_on_the_converted_snapshot_matches_the_hand_calculation[14]`（A 內、洞中心 300 m 外＝對應失敗、洞內離邊 150 m＝A、洞的邊上、共用邊上＝兩者、B 內、兩者之外 100／150 m 取最近、島內、島外 100 m、只有被忽略那一組的位置＝對應失敗、島外 300 m＝對應失敗）；`test_ac1_the_snapshot_reads_with_wx1_and_keeps_the_rings`（`version` ＝ 輸出的 SHA-256；`source` 7 個鍵；polygon 與 ring 的數目） | PASS |
| (1) 補充 | 外環與內環的分組（DD-WX-11：每個 polygon 的第一個 ring 是外環） | `test_ac1_a_hole_listed_before_its_outer_ring_still_follows_it`；`test_ac1_an_island_in_a_lake_with_its_own_hole`（外環、湖、湖中的島、島上的池：兩個 polygon，每個洞跟著包含它的最小外環；以 WX-1 的 even-odd 確認湖與池是洞、島是陸地）；`test_ac1_holes_that_touch_their_outer_ring_or_an_island_are_assigned_correctly`（湖與外環共用一個頂點；另一個島與湖共用湖的北頂點；ring 的順序反過來也相同）；`test_ac1_parse_polygon_shp_gives_the_rings_in_file_order` | PASS |
| (1) 補充 | 接受的寫法；只去掉補白；被忽略的組 | `test_ac1_accepted_variants_of_the_cpg_prj_dbf_and_extensions`（`.cpg` 的 `utf-8\r\n`、` Utf-8 `、小寫副檔名；`.prj` 有換行、`GCS_TWD97` 沒有 `[2020]`；DBF 沒有 `0x1A`；`.Shp`／`.SHX`／`.DBF`；deflate 壓縮）；`test_ac1_only_the_padding_is_removed_from_dbf_values`（NUL 的補白；名稱的前導與中間空白保留）；`test_ac1_ignored_layers_are_listed_sorted_and_never_read`（`Alpha_Layer`（只有 `.SHP`，內容壞掉）與 `Zeta_Layer` 依字典序；只有 `.prj` 的主檔名不列；非 ASCII 的 `.shp` 不列、不讀；沒有其他組時是空清單） | PASS |
| (2) | 每一種拒絕各有案例：不安全的成員名稱、缺 `.shp`／`.dbf`、shape type 不是 5、記錄數與 DBF 不符、投影座標的 `.prj`、欄位缺少、代號重複、非有限數 | `test_ac2_every_rejection[114]`，依原因：`unsafe_member_name` 10（絕對路徑、`..`、名稱中的 `..`、磁碟代號、子目錄、目錄項、主檔在子目錄、反斜線、NUL、非 ASCII 名稱的子目錄）、`not_zip` 3、`no_main_layer` 6（沒有、6 位、8 位、小寫、全形數字、空的 ZIP）、`several_main_layers` 2（兩組；第二個主檔名只有 `.prj`）、`main_layer_members` 6（缺 `.shp`、`.dbf`、`.shx`、`.prj`、`.cpg`；兩個 `.shp`）、`member_read` 1（主檔的成員讀不出）、`encoding` 5、`projection` 9（TM2、`GEOGCS` 之後另有 `PROJCS`、不是 `GEOGCS[` 開頭、單位不是 Degree、datum 不是 TWD_1997、沒有 datum、兩個 datum、非 ASCII、空的）、`shape_type` 4（PolyLine、null shape、一筆不是 polygon、`.shx` 的 shape type）、`shp_header` 4、`shp_record` 8、`shx` 3、`record_count` 3（DBF 多一筆、少一筆；`.shx` 少一筆）、`no_towns` 1、`dbf_header` 8、`field_missing` 5（四個欄位各一；只有 `TOWNID`、`COUNTYID`）、`field_type` 1、`dbf_record` 1（刪除旗標）、`text_encoding` 2、`code_syntax` 9、`name` 5、`duplicate_town_code` 1、`non_finite` 3（NaN、inf、−inf）、`coordinate_out_of_range` 2、`ring_too_short` 1、`ring_not_closed` 2、`degenerate_ring` 1、`no_outer_ring` 1、`hole_outside` 4、`hole_ambiguous` 1、`overlapping_outer` 2；`test_ac2_the_member_name_check_on_any_platform[11]`（直接呼叫成員名稱的檢查：`zipfile` 只在 Windows 把反斜線改成 `/`，檢查本身兩者都拒絕）；`test_ac2_safe_member_names_pass_the_check[4]` | PASS |
| (2) 補充 | 拒絕時沒有部分結果；訊息不含值；參數 | `test_ac2_rejection_gives_no_partial_result_and_keeps_nothing_between_calls`；`test_ac2_messages_carry_no_value_from_the_file`（114 個案例的 `str`、`repr`、`args` 都不含合成的代號、名稱、主檔名、成員名稱與座標的 `repr`／6 位小數形式；`reason` 是模組的固定代碼）；`test_ac2_wrong_argument_types_and_empty_strings_are_refused`（`datetime`、字串、`None` 的 `retrieved`，非字串的來源參數，`bytearray`／`memoryview` 的 ZIP → TypeError；空字串與孤立的 surrogate → `argument`；四個參數都是沒有預設值的 keyword-only）；`test_ac2_the_settings_are_the_contract_values`（樣式、欄位常數、副檔名、代號語法；程式中沒有 `TOWNID`、`COUNTYID`、`TOWNENG` 的字串常數） | PASS |
| (2) 已知限制 | 洞是否在外環內以頂點判定 | `test_ac2_known_limit_a_hole_is_checked_by_its_vertices`（頂點都在凹形外環內、邊穿過缺口的洞**不會**被拒絕；記錄限制，D-65-4、C-4） | 記錄 |
| (3) | 確定性：同一輸入兩次的輸出位元相同 | `test_ac3_the_same_input_twice_gives_the_same_bytes`；`test_ac3_member_order_and_record_order_do_not_change_the_towns`（成員順序反過來、SHP 與 DBF 的記錄同時換序：`towns` 相同，只有 `raw_sha256` 隨輸入的位元組改變）；`test_ac3_the_output_form_is_fixed`（排序的鍵、沒有空白、只有最後一個 LF、名稱是 UTF-8 而不是跳脫；座標都是 JSON 浮點數，整數度數寫成 `120.0`）；`test_ac3_only_the_given_source_changes_the_source` | PASS |
| (4) | 不連網、不讀環境變數、不寫檔 | `test_ac4_the_module_imports_only_the_standard_library_and_has_no_file_environment_or_network_call`（AST：匯入恰為 11 個、都在 `sys.stdlib_module_names`；沒有 `open`、`print`、`eval`、`environ`、`getenv`、讀寫檔、`extract`、`write`、`urlopen`、`getLogger`）；`test_ac4_converting_touches_no_file_environment_or_socket`（替身生效期間 `open`、`io.open`、`os.open`／`getenv`／`listdir`／`scandir`／`stat`／`mkdir`／`makedirs`／`remove`／`replace`／`rename` 與 `os.environ` 都不能用，工作目錄是 `tmp_path`：轉換結果相同、`tmp_path` 仍是空的）；`test_ac4_the_import_closure_has_no_client_logging_or_other_project_package`（`python -I`：沒有 `planner`、`sources`、`validator`、`pace`、`plan`、`routes.towns`、`routing.http_transport`、`http`、`urllib.request`、`socket`、`ssl`、`logging`、`email`、`anthropic`）；autouse fixture 使 socket 的連線與名稱解析失敗 | PASS |
| H-3 | 資料來源與授權的陳述 | `test_h3_the_source_is_the_callers_strings_and_the_zips_hash`（`source` 的鍵等於 WX-1 的 `SOURCE_KEYS`；三個字串原樣；`raw_sha256` ＝ ZIP 的 SHA-256；`retrieved` 是 ISO 日期）；`test_h3_the_module_has_no_built_in_source_licence_or_address`（模組中沒有 `data.gov.tw`、`tgos`、URL、授權條款名稱、機關名稱、資料集代號與版本；說明寫明代號形式 NOT VERIFIED、本模組不決定出處與授權、沒有預設編碼） | PASS |

## 6. 介面

| 名稱 | 作用 |
| --- | --- |
| `convert_boundaries(zip_bytes: bytes, *, retrieved: date, dataset: str, resource_url: str, license: str) -> bytes` | 讀 ZIP（記憶體中），輸出 `moto-town-areas/1` 的位元組；任何不符是 `BoundaryImportError`，整份拒絕；型別不對是 TypeError |
| `parse_polygon_shp(shp_bytes: bytes)` | Polygon `.shp` 的讀取：記錄 → ring（依檔中的順序，不分組）→（經度, 緯度）點；供 W-RTE-TOWN-CONVERT 讀出被忽略那一組的頂點（CL-WX-1 (4)） |
| `BoundaryImportError(reason)`、`.reason` | `ValueError` 的子類別；固定的原因代碼：`argument`、`not_zip`、`unsafe_member_name`、`no_main_layer`、`several_main_layers`、`main_layer_members`、`member_read`、`encoding`、`projection`、`shp_header`、`shp_record`、`shape_type`、`shx`、`dbf_header`、`dbf_record`、`field_missing`、`field_type`、`text_encoding`、`record_count`、`no_towns`、`code_syntax`、`name`、`duplicate_town_code`、`non_finite`、`coordinate_out_of_range`、`ring_too_short`、`ring_not_closed`、`degenerate_ring`、`no_outer_ring`、`hole_outside`、`hole_ambiguous`、`overlapping_outer` |
| 輸出 | 嚴格 JSON、UTF-8（名稱不跳脫）、排序的鍵、沒有空白、最後一個 LF；`source` 恰為 WX-1 的 7 個鍵（TI-64-3）；`towns` 依 `town_code`；座標是 JSON 浮點數（`repr`；C-5 of #64） |

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-65-1 | **`raw_sha256` ＝ `zip_bytes` 的 SHA-256**，由本模組計算。Ticket 的函式簽名沒有 `raw_sha256` 參數；CL-WX-3 寫的值（`c5dc6c0f…d9dd`）就是 W-RTE-TOWN-CONVERT 先核對過的原檔雜湊，所以計算的結果與 CL-WX-3 相同（C-1） | §6.2 的簽名；CL-WX-3；W-RTE-TOWN-CONVERT「先核對原檔的 SHA-256 等於 FETCH 的紀錄」 |
| D-65-2 | **主檔的判定**：只看 ASCII 名稱；以最後一個 `.` 分出主檔名與副檔名（副檔名不分大小寫）；主檔名以區分大小寫、只接受 ASCII 數字的 `TOWN_MOI_[0-9]{7}` 全字比對。符合樣式的主檔名**只要出現兩個以上就拒絕**，不論另一個是否五個成員都齊（例如只有一個 `.prj`）；唯一的主檔名必須五個副檔名各恰一個（C-3） | CL-WX-1 (1)「沒有這樣的一組、或有兩組以上，整份拒絕」；較保守的讀法（H-4） |
| D-65-3 | **「其他 shapefile 組」**＝主檔以外、有 `.shp` 成員的 ASCII 主檔名；只有 `.prj` 等其他副檔名的主檔名不算，非 ASCII 名稱不算（不讀）。它們的內容完全不讀 | CL-WX-1 (2)；CL-WX-4 (3) |
| D-65-4 | **外環與內環**：依 Shapefile 的慣例，順時針（經緯度平面的有號面積為負）是外環、逆時針是洞；有號面積以第一點為原點計算以減少相消誤差。洞歸給同一筆記錄中**包含它**的外環：洞的每個頂點都在外環內或與外環的距離不超過 `TOUCH_EPS_DEG`（1e-9 度，約 0.1 mm），而且至少一個頂點嚴格在內；多個外環包含它時取面積最小的。面積為 0 的 ring、沒有外環的記錄、沒有外環包含的洞、兩個同樣小的外環、在另一個外環內卻不在它任何洞中的外環（重疊）都拒絕。外環依記錄中的順序、每個 polygon 的洞依記錄中的順序。外環的邊以緯度分帶索引，使點在環內的判定不必掃過每一條邊。**已知限制**：包含只以頂點判定，頂點都在凹形外環內、但邊穿過外環的洞不會被發現；Shapefile 規格中的合格資料不會有這種洞。沒有做完整的拓撲檢查（自交、外環之間的交叉）（C-2、C-4） | DD-WX-11「每個 polygon 的第一個 ring 是外環，其餘是內環」；ESRI Shapefile 規格的 ring 方向；H-4（分組錯誤會使洞內的點被判為在鄉鎮內） |
| D-65-5 | **DBF 的核對**：版本位元組必須是 `0x03`（dBASE III、沒有 memo）；欄位描述以 `0x0D` 結束；欄位名稱是非空 ASCII、不重複、寬度至少 1；記錄長度 ＝ 1＋欄寬總和；檔長 ＝ 檔頭＋筆數×每筆，或再多一個 `0x1A`；每筆的刪除旗標必須是空白（`*` 拒絕）；四個欄位必須存在且型別是 `C`；其他欄位不讀 | CL-WX-2 (1)～(2)；FETCH worklog 第 3.3 節記錄的檔頭（257 bytes、每筆 95 bytes、`0x03`） |
| D-65-6 | **SHP／SHX 的核對**：file code 9994、version 1000、檔頭的長度等於檔長、shape type 5；記錄編號從 1 連續、內容長度恰為 44＋4×parts＋16×points；parts 從 0 開始、遞增、在點數之內；`.shx` 的每一項（偏移、長度）必須等於 `.shp` 的記錄 | §6.2「ESRI Shapefile 的 polygon（shape type 5）以 `struct` 解析」、AC(2)「記錄數與 DBF 不符」 |
| D-65-7 | **成員名稱**：對 `zipfile` 的原始名稱（`orig_filename`）與正規化後的名稱（`filename`；Windows 上 `zipfile` 把反斜線改成 `/`）都檢查；空名稱、NUL、反斜線、`/`、名稱中任何位置的 `..`、開頭的磁碟代號都使整份拒絕 | CL-WX-4 (3)；§6.2「成員名稱含 `..`、絕對路徑或磁碟代號就拒絕」 |
| D-65-8 | **值與名稱**：只去掉右側的空白與 NUL，之後以嚴格的 UTF-8 解碼；代號以 `[0-9]`（不接受全形或其他 Unicode 數字）全字比對；「控制字元」讀作 Unicode 類別 `Cc`；名稱的前導與中間空白保留 | CL-WX-2 (2)「不做其他正規化」 |
| D-65-9 | **`.prj`**：ASCII 解碼；不去掉前導空白就比對 `GEOGCS[` 開頭；不含 `PROJCS`；含 `UNIT["Degree"`；`DATUM["…"` 恰一個而且名稱含 `TWD_1997` | CL-WX-4 (2) |
| D-65-10 | **`.cpg`**：ASCII 解碼（非 ASCII 拒絕），只去掉前後的 ASCII 空白（不用 `str.strip()`，它也會去掉 `\x1c`～`\x1f` 與 Unicode 空白），小寫後等於 `utf-8` | CL-WX-4 (1) |
| D-65-11 | **參數**：`zip_bytes` 必須是 `bytes`；`retrieved` 必須恰為 `datetime.date`（`datetime` 拒絕，否則 `isoformat` 會帶時刻）；三個來源字串必須是非空、可以編成 UTF-8 的 `str`，原樣寫出；四個參數都沒有預設值 | CL-WX-3（WX-2 原樣寫出，不自行產生）；WX-1 的 `source` 核對 |
| D-65-12 | **輸出的形式**：`json.dumps(…, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)`＋LF。不縮排：合成的 368 個鄉鎮、106 萬點約 42.8 MB（第 8.5 節） | DD-WX-11（嚴格 JSON、UTF-8、位元確定）；AC(3) |
| D-65-13 | **`parse_polygon_shp` 公開**：W-RTE-TOWN-CONVERT 要「以 WX-2 的 SHP 解析函式」讀出被忽略那一組的頂點 | CL-WX-1 (4) |
| D-65-14 | **沒有加的核對**：同一個 `county_code` 的 `county_name` 是否一致（C-8）；ZIP 成員解壓後的大小上限（C-6）。兩者都不在契約中；加入只會增加拒絕的情形 | §6.2、CL-WX-2 (2) 的條列 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 原始檔的唯讀檢視（§6.2 的授權）

- 以 scratchpad 的腳本 `…/scratchpad/wx2/inspect_headers.py`（SHA-256 `b640d7c656482a8bb1a48dd8600ab3de35d39ee2863a0ff85e87981605103189`），`.venv/Scripts/python.exe -I -X utf8`，以路徑參數讀 `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-boundary-7441.zip`：只用 `zipfile` 在記憶體中讀，**沒有解壓到任何資料夾**，沒有執行其中的任何內容；沒有讀解出的資料夾（FETCH 建立的 `extracted-…/`）。
- 只印出：成員數與 ASCII 成員名稱（非 ASCII 名稱只印 `<non-ascii>`）、UTF-8 旗標、名稱中是否有反斜線／`/`／`..`、壓縮方式；兩組的 `.CPG` 內容、`.prj` 全文；DBF 的版本、筆數、檔頭與每筆長度、檔長、最後一個位元組、欄位描述（名稱、型別、寬度、小數位）；SHP／SHX 的 file code、檔長是否一致、version、shape type。**沒有印出、讀取或記錄任何一列的值（代號、名稱）或座標。**
- 結果與 FETCH worklog 第 3.3 節相同：18 個成員都在根目錄、沒有 UTF-8 旗標、名稱都沒有反斜線、`/` 或 `..`（cp950 名稱的那一個也沒有 `0x5C`）；`.CPG` 都是 `UTF-8`；`.prj` 是 `GEOGCS["GCS_TWD97[2020]",DATUM["D_TWD_1997",…],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]`，沒有 `PROJCS`、沒有結尾換行；DBF `0x03`、368 筆（另一組 1 筆）、檔頭 257、每筆 95、最後一個位元組 `0x1A`、7 個欄位 `TOWNID` C 8、`TOWNCODE` C 12、`COUNTYNAME` C 12、`TOWNNAME` C 12、`TOWNENG` C 39、`COUNTYID` C 3、`COUNTYCODE` C 8、結束符在 256；SHP／SHX 9994、1000、shape type 5、檔長一致。本模組的常數與核對依這些事實寫定，與 CL-WX-1、CL-WX-2 (1)、CL-WX-4 一致。
- **沒有以 `convert_boundaries` 轉換真實的 ZIP**（屬 W-RTE-TOWN-CONVERT；授權只涵蓋確認欄位名稱、編碼與 `.prj`）。所以真實資料的 ring 方向、洞的分組與代號語法是否都通過，**NOT VERIFIED**（C-2）。
- 測試的合成 `.prj` 是 TWD97 經緯度的 ESRI WKT 標準寫法（座標系統的定義文字，不是界線內容）；欄位清單與真實檔的名稱、型別、寬度相同，值都是虛構的。

### 8.2 新測試與突變

- `tests/test_routes_boundary_import.py`：**`166 passed`**（主 checkout、既有的 `.venv`，`-p no:cacheprovider`）。
- 第一次執行時的失敗與修正（都是測試本身）：(a) 湖中島的測試把鄉鎮 B 放在外環之內，使共用邊上的點得到兩個鄉鎮，改把 B 移到遠處；(b) 全形數字的代號超過合成 DBF 的欄寬，改為 7 個 ASCII 數字＋1 個全形數字；(c) 檢查「不使用 `TOWNID`」的測試原本搜尋原始碼文字（會命中註解），改為只看 AST 的字串常數；(d) 說明文字的比對要先把換行正規化。之後為補強突變而加的案例見下一項。
- **`tmp_path` 的位置**：以 `--basetemp tests/.basetemp-wx2`（repo 之內，執行後刪除）執行本檔與 `tests/test_routes_towns.py`：`372 passed`；預設的位置（repo 之外）也是 `372 passed`。
- **突變**（確認測試會抓到違反）：`…/scratchpad/wx2/mutate.py`（SHA-256 `3e7043b51162d1f42d7b220608939dcf069c75863f7bb2432b24e5425c009a73`）把 `src/`、`pyproject.toml`、本測試檔、`tests/conftest.py`、`tests/fixtures/contract_v02/` 複製到 scratchpad（`…/wx2/work/`），只在**複本**的 `boundary_import.py` 上逐一套用一項突變（每一個要替換的字串在檔中恰出現一次），執行 `pytest -x -q tests/test_routes_boundary_import.py`，之後還原並斷言位元相同。**主 checkout 的檔案從未被修改。** M00（匯入時拋例外）被抓到，證明測試匯入的是複本；未突變的複本 `166 passed`；複本的 `boundary_import.py` 與 commit 的內容相同（SHA-256 `c6b8bfb8…2c28`）。
- 結果：**73 個突變全部被抓到**（M00＋H-4 55 個＋H-3 17 個）。第一輪有 3 個沒有被抓到：H4-02（拿掉反斜線的檢查：在 Windows 上 `zipfile` 已把反斜線改成 `/`，被 `/` 的檢查擋下，是這個平台上的等價突變——加入直接呼叫成員名稱檢查的 11 個案例）、H4-39（洞的一個頂點在外面也接受：原有的「洞穿過外環」案例被外框的篩選先擋下——加入凹形外環缺口中有一個頂點的洞）、H4-46（polygon 記錄比 parts 與 points 長也接受——加入多 8 個位元組的記錄）。加入之後重跑，73 個全部被抓到。證據：`…/scratchpad/wx2/mutation-results.json`（SHA-256 `b9648b9ddfec314dfd585b1c1e1bb1029d6dda199bdc82e72ebc06b38ca6f53f`）。這些檔不進 git。

| # | 突變（H-4） | # | 突變（H-4） |
| --- | --- | --- | --- |
| H4-01 | 接受成員名稱中的 `..` | H4-29 | 接受空的名稱 |
| H4-02 | 接受反斜線 | H4-30 | 接受重複的鄉鎮代號 |
| H4-03 | 接受子目錄 | H4-31 | 接受非有限數 |
| H4-04 | 接受磁碟代號 | H4-32 | 接受範圍外的點 |
| H4-05 | 只檢查正規化後的名稱 | H4-33 | 接受 3 點的 ring |
| H4-06 | 接受兩組主檔 | H4-34 | 接受未封閉的 ring |
| H4-07 | 樣式接受 6～8 位數字 | H4-35 | 接受面積為 0 的 ring |
| H4-08 | 樣式不分大小寫 | H4-36 | 逆時針是外環 |
| H4-09 | 接受重複的主檔成員 | H4-37 | 沒有外環也不報錯 |
| H4-10 | 不核對 `.cpg` | H4-38 | 丟掉沒有外環包含的洞 |
| H4-11 | 接受其他編碼 | H4-39 | 洞的頂點在外面也接受 |
| H4-12 | 不拒絕 `PROJCS` | H4-40 | 不需要嚴格在內的頂點 |
| H4-13 | 不要求 `GEOGCS[` 開頭 | H4-41 | 取最大的包含外環 |
| H4-14 | 不要求 Degree | H4-42 | 忽略兩個同樣小的外環 |
| H4-15 | 不核對 datum | H4-43 | 不核對外環的重疊 |
| H4-16 | 接受其他 shape type 的記錄 | H4-44 | 沒有「在環上」的容差 |
| H4-17 | 接受其他 shape type 的檔頭 | H4-45 | 接受 DBF 之後多餘的位元組 |
| H4-18 | 不核對 `.shx` | H4-46 | 接受長度不符的 polygon 記錄 |
| H4-19 | 接受 DBF 比記錄多 | H4-47 | 不核對 parts |
| H4-20 | 以 `TOWNID` 作為鄉鎮代號 | H4-48 | 接受沒有記錄 |
| H4-21 | 接受型別不是 C 的欄位 | H4-49 | 讀不出的成員當作空的 |
| H4-22 | 接受已刪除的記錄 | H4-50 | 讀非 ASCII 名稱的成員 |
| H4-23 | 以替代字元取代錯誤的 UTF-8 | H4-51 | 接受有 memo 的 dBASE 版本 |
| H4-24 | 也去掉前導的補白 | H4-52 | 接受錯誤的 SHP file code |
| H4-25 | 鄉鎮代號 7 或 8 位 | H4-53 | 接受錯誤的 SHP 記錄編號 |
| H4-26 | 代號接受 Unicode 數字 | H4-54 | `towns` 不排序 |
| H4-27 | 不核對縣市代號的前綴 | H4-55 | 鍵不排序 |
| H4-28 | 接受控制字元 | | |

| # | 突變（H-3） | # | 突變（H-3） |
| --- | --- | --- | --- |
| H3-01 | 內建的授權字串 | H3-10 | 接受空的來源字串 |
| H3-02 | 改動 `dataset` | H3-11 | 訊息帶出代號 |
| H3-03 | 改動 `resource_url`（去掉非 ASCII） | H3-12 | 訊息帶出名稱 |
| H3-04 | `raw_sha256` 是別的位元組的雜湊 | H3-13 | 訊息帶出成員名稱 |
| H3-05 | `retrieved` 的其他寫法 | H3-14 | 訊息帶出座標 |
| H3-06 | 改動 `layer` | H3-15 | 重複代號的訊息帶出代號 |
| H3-07 | 隱藏被忽略的組 | H3-16 | 名稱被跳脫（不是 UTF-8 文字） |
| H3-08 | 被忽略的組不排序 | H3-17 | 轉換時印出內容 |
| H3-09 | 接受 `datetime` 作為 `retrieved` | | |

### 8.3 FM-6、兩個 `prompts.py` 與 E1 凍結（§6.0）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`（主 checkout，本 Ticket 的檔在工作目錄中、尚未 commit 時）：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同**；`routes/` 不在 FM-6 的範圍內 |
| `manifest_violations(FM-20261120-01)` | `[]` |
| 兩個 `prompts.py` | `git diff --quiet HEAD` 成立；SHA-256 `de316c50…`（`planner/llm/prompts.py`）、`d0224234…`（`experiments/e2/prompts.py`）；既有測試在完整 pytest 中通過 |

`routes/boundary_import.py` 是 SPEC-WX 第 4 節第 4 項列出的 EF-6 新檔（D-9 項目），在第二階段進入 E2 的凍結清單；本 Ticket 不處理。

### 8.4 完整 pytest（乾淨的 LF worktree）

- **權威的執行**：以實作 commit 建立的乾淨 worktree（`git -c core.autocrlf=false worktree add --detach C:/Users/yotsu/AppData/Local/Temp/pt65 8f7c3ef`；預設暫存根目錄，repo 之外；`git ls-files --eol` 為 `i/lf w/lf`）。指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，14:49:00 開始、14:58:18 結束（+08:00）。結果：**15386 passed in 555.12s (0:09:15)**，exit 0；輸出中 failed、error、skipped、xfail 的計數都是 0。執行後 worktree 的 `git status --short` 是空的。輸出檔 `…/scratchpad/wx2/full-pytest.txt`（SHA-256 `3561b5b9f76390e40d43710faab720cef8eb6554eb33e04e71b91bda297c7fe0`，不進 git）。之後以 `git worktree remove --force` 移除，確認路徑已不存在（其他 session 的 worktree 沒有碰）。
- **venv 的做法**（與 `issue-63.md` 的 C-12 相同）：以 pip 安裝需要網路，與本派工衝突，所以**離線**建立：以主 `.venv` 的基底直譯器（`Python311`，3.11.2）執行 `python -m venv --without-pip pt65/.venv`，在它的 `site-packages` 放一個 `.pth`，指向主 checkout `.venv` 已安裝的套件。核對：`sys.prefix` 是 `pt65\.venv`；三個套件的版本恰為 `jsonschema 4.26.0`、`pytest 9.2.0`、`streamlit 1.67.0`；不加 `src` 時 `moto_copilot` 找不到（主 `.venv` 沒有安裝本專案），所以受測的程式只有 worktree 的 `src/`。
- 主 checkout 在 commit 前的目標測試：`tests/test_routes_boundary_import.py` 與 `tests/test_routes_towns.py` 共 `372 passed`（第 8.2 節）；worklog commit 前在主 checkout 再跑一次：`372 passed`，兩個檔與 `8f7c3ef` 相同（`git diff --quiet`）。
- 沒有新增 xfail／skip；既有測試沒有修改。

### 8.5 效能紀錄（資訊；不是 AC）

腳本 `…/scratchpad/wx2/perf.py`（SHA-256 `3c864d23db9457ad73abc945a02b73a5742e7e224fa0a0afd95650f8b97723de`），以 `.venv/Scripts/python.exe -I` 執行，匯入測試檔的產生函式；結果 `…/scratchpad/wx2/perf-results.json`（SHA-256 `c396ff74097e7f271869f5db0c1cacef82ced2aad4eef6d68fef9c934d864ef1`）。機器：Python 3.11.2、AMD64。合成資料：368 個圓形的鄉鎮（各 2,800 頂點），46 個有 400 頂點的洞，74 個有 200 頂點的島，共 1,064,088 點；ZIP（deflate）9,444,837 bytes。`convert_boundaries`：**1.935 s**（best of 3）；輸出 42,757,259 bytes；`load_town_areas` 讀回 1.509 s、368 個鄉鎮。真實檔的耗時 **NOT VERIFIED**（W-RTE-TOWN-CONVERT 可以記錄）。

### 8.6 範圍

- `git diff --name-only cd3a99b 8f7c3ef`：只有 `src/moto_copilot/routes/boundary_import.py`、`tests/test_routes_boundary_import.py`，都是 §6.2 列出的檔；本 worklog 在之後的 record-only commit。
- 不得修改的位置（§6.0）：本 Executor 沒有改動。SRC-9 的檔不是本 Ticket 的，沒有 stage。
- 換行：commit 中是 LF（`git ls-files --eol`：兩個檔都是 `i/lf w/lf`）。

### 8.7 H-3、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-3（資料來源與授權的陳述）**
- `source` 的 `dataset`、`resource_url`、`license` 是呼叫者的字串，原樣寫出；`raw_sha256` 是輸入的雜湊，`retrieved` 是給定的日期；本模組沒有任何內建的出處、網址、授權或版本字串，參數都沒有預設值（`test_h3_*`、`test_ac2_wrong_argument_types_and_empty_strings_are_refused`；H3-01～H3-10）。
- 被忽略的組寫進 `source.ignored_layers`，使「沒有合併」是可見的（H3-07、H3-08）。
- 陳述：模組說明寫明代號形式與 `Geocode` 的對應 NOT VERIFIED、TWD97 不轉換的理由（差異在 1 m 以內，CL-WX-4 (2)）、本模組不決定出處與授權。本 worklog 的狀態陳述都對應到第 8 節實際執行的證據；沒有執行的（真實 ZIP 的轉換、真實資料的耗時）標為 NOT VERIFIED。

**H-4（拒絕而不是猜測）**
- 每一種格式不符都整份拒絕，沒有部分結果、沒有預設編碼、沒有略過的記錄（AC(2) 的 114 個案例；H4-01～H4-53）。拒絕之後再轉換同一份合格的 ZIP，結果不變。
- 洞的分組不猜：找不到外環、兩個同樣小的外環、外環重疊都拒絕（H4-35～H4-44）；已知限制見 D-65-4。
- 錯誤訊息只有固定原因，沒有檔中的值（`test_ac2_messages_carry_no_value_from_the_file`；H3-11～H3-15）。

### 8.8 私有資料、憑證與外部活動

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`docs/` 下的明確路徑。`../src-boundary-raw/` 只依第 8.1 節唯讀一次。沒有執行 `experiments/` 下的既有腳本（scratchpad 的腳本是本 Executor 自己寫的）。
- 測試與本 worklog 中的多邊形、代號、名稱與來源字串都是合成的；沒有任何界線的內容、代號、名稱或座標進入 repo、測試或本 worklog（第 8.1 節列出的是檔頭與 `.prj` 的座標系統定義）。
- **沒有網路請求、沒有 API 或 LLM 呼叫**：autouse fixture 使 socket 的連線與名稱解析失敗。沒有呼叫 GitHub。沒有憑證。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3、H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。SPEC-WX 的 SIA 在 WX-1～WX-5 結案之後。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | 建議的 authority |
| --- | --- | --- |
| **C-1** | **`raw_sha256` 由 WX-2 計算**（D-65-1）：CL-WX-3 把 `raw_sha256` 列在「呼叫時給的值」中，但 §6.2 的簽名沒有這個參數。本 Executor 以 `zip_bytes` 的 SHA-256 寫出；W-RTE-TOWN-CONVERT 先核對原檔的雜湊，所以結果與 CL-WX-3 的值相同。若 DA 要求呼叫者另外給值並核對兩者相等，需要改簽名 | **Design Authority**（確認） |
| **C-2** | **真實 ZIP 是否能通過，NOT VERIFIED**：ring 方向與洞的分組（D-65-4）、DBF 的嚴格核對（D-65-5）與代號語法（CL-WX-2 (2)）都只以合成資料驗證；授權不涵蓋以本模組轉換真實檔。若 W-RTE-TOWN-CONVERT 在轉換時被拒絕（例如 `no_outer_ring`、`hole_outside`、`overlapping_outer`、`code_syntax`），依 CL-WX-2 (2) 的同一原則停止並 route 至 DA，不由 Executor 放寬規則 | **Design Authority**（資訊；W-RTE-TOWN-CONVERT 的停止條件） |
| C-3 | **主檔的判定較嚴**（D-65-2）：第二個符合樣式的主檔名即使不完整（例如只有 `.prj`）也使整份拒絕，而不是當作其他組忽略 | Reviewer |
| C-4 | **洞的包含只以頂點判定**（D-65-4）：邊穿過凹形外環、頂點都在內的洞不會被拒絕；沒有完整的拓撲檢查。合格的 Shapefile 不會有這種洞；以 `test_ac2_known_limit_a_hole_is_checked_by_its_vertices` 記錄 | Reviewer |
| C-5 | **輸出不縮排**（D-65-12）：約 40 MB 的單行 JSON；`moto-segment-towns/1`（WX-1）用兩格縮排，兩者的形式不同，但 DD-WX-11 沒有規定 | Reviewer（資訊） |
| C-6 | **沒有解壓大小的上限**（D-65-14）：輸入是一次下載、雜湊已核對的檔；不受信任的 ZIP 若有壓縮炸彈，會耗用記憶體（不寫檔） | Reviewer（資訊） |
| C-7 | **Issue #65 的內文沒有讀回**；以 SPEC-WX §6.0、§6.2、§15 的原文與 run record 所記的內文雜湊工作 | Orchestrator（資訊） |
| C-8 | **沒有核對縣市代號與縣市名稱的一致**（同一個 `county_code` 是否都是同一個 `county_name`）：不在 CL-WX-2 (2) 的條列中；CL-WX-5 (4) 的縣市名稱核對屬 W-RTE-TOWN-CONVERT | Design Authority（資訊） |
| C-9 | **工作期間 HEAD 前進**（`ddf76b8` → `cd3a99b`，其他 session 的紀錄 commit）；實作 commit 的 parent 是 `cd3a99b` | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | W-RTE-TOWN-CONVERT（使用 `convert_boundaries`、`parse_polygon_shp`） | Orchestrator |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 新增（實作 commit `8f7c3ef`；SHA-256 是 `git show 8f7c3ef:<path> | sha256sum`，LF）：
  - `src/moto_copilot/routes/boundary_import.py`：`c6b8bfb8d899baa84f978f3b906df322f603b21734422d0527bb754e89652c28`
  - `tests/test_routes_boundary_import.py`：`0266ab1a7983c6257e754a1d20b3ccbedddaa83664c3eee039a75c0f50c50592`
- 新增：本 worklog `docs/governance/records/worklog/issue-65.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試（受審 subject）：`8f7c3ef`（parent `cd3a99b`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 兩次都以明確路徑 `git add -- <paths>` 與 `git commit --only -- <paths>`；沒有 stage `docs/review/ui-delta-review-20261120.zip`、run record、SRC-9 的檔，或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有以本模組轉換真實的 ZIP；沒有解壓原檔；沒有讀解出的資料夾、任何一列的值或座標；沒有發出任何網路請求；沒有 API 或 LLM 呼叫；沒有讀 `.env`。
- 沒有修改 `routes/__init__.py`、`routes/towns.py`、其他程式、既有測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔、兩個 `prompts.py` 或 `experiments/`。
- 沒有實作代號與氣象署 `Geocode` 的核對、縣市名稱的核對或被忽略區域的計數（W-RTE-TOWN-CONVERT）。
- 沒有修改或讀取 GitHub Issue #65；沒有修改 run record。
- 沒有執行 `experiments/` 下的既有腳本；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 確認的讀法列在第 10 節。

## 13. Closure（P8，cycle 1）

本節依 Orchestrator 的 P8 指示追加（run record 事件 209 之後，HEAD `f909766`）；上文沒有改動。與檔首「狀態」列不一致時以本節為準。

### 13.1 R1 的結果

- Audit record：`docs/governance/records/audit/issue-65-c1-r1.md`（commit `4230b1d`，SHA-256 `8e121120f17d32961a5f68f66a013b4d8b60dad1b8da4f25d50d655196e3b825`）；`primary_reviewer`：agy（fresh，worktree `ag65r1`，HEAD `c4ba67b`，BASE `cd3a99b`；派工是 run record 事件 206，結果與派工者的 binding 核對是事件 209）。
- **Verdict：PASS**；blocking findings 0、non-blocking findings 0。Reviewer 自行執行目標測試兩次（`tests/test_routes_boundary_import.py` 與 `tests/test_routes_towns.py`，`372 passed`）、xfail／skip 標記檢查（0）、FM-6 與兩個 `prompts.py` 的核對（16 個檔相同，`manifest_violations` 是 `[]`）、私有資料閘門（0）、`python -I` 的匯入閉包檢查（與 CL-WX-6 (1) 一致；不含 `routes.towns`），以及 16 項獨立的 H-4／H-3 突變（16 項都被抓到）；逐項核對 AC(1)～(4)、CL-WX-1～13 與 H-3、H-4 的最低核對範圍。
- Reviewer 記為 NOT VERIFIED 的項目：agy 派工與 Executor 的 binding 證據（由派工者核對；事件 209 記錄 Executor `a14644c9288a36f80` 是單一值）；完整 pytest（agy sandbox 中不執行；本 worklog 第 8.4 節的 `15386 passed` 是 Executor 的證據，派工者在 P8 之後另外執行）；真實界線檔的轉換結果（C-2）；私有騎乘資料（WX-2 不需要）。
- **最終受審 subject：實作 commit `8f7c3ef`**（`src/moto_copilot/routes/boundary_import.py`、`tests/test_routes_boundary_import.py`）。R1 之後沒有 correction，subject 不變；之後的 commit 只有 `docs/governance/records/` 下的紀錄。

### 13.2 Concerns 的最終狀態

| # | 最終狀態 | 依據 |
| --- | --- | --- |
| C-1 | **由 DA 寫定為 CL-WX-11**：`raw_sha256` 由 `convert_boundaries` 以 `zip_bytes` 計算，確認；簽名照 §6.2（沒有 `raw_sha256` 參數）。W-RTE-TOWN-CONVERT 在呼叫前核對原檔的 SHA-256，並核對輸出的 `source.raw_sha256`。WX-2 不需要 correction | `derivation-spec-wx.md` CL-WX-11（commit `014f806`）；`issue-65-c1-r1.md` 第 3.1 節 |
| C-2 | **由 DA 寫定為 CL-WX-12 (1)、(2)、(4)**：真實檔被 `convert_boundaries` 或 `load_town_areas` 拒絕時，W-RTE-TOWN-CONVERT 停止並 route 至 DA，只記錄固定的拒絕原因，不放寬規則、不改 WX-1／WX-2 的程式、不手改檔案；程式從 `git archive` 的匯出載入。真實檔的結果仍是 **NOT VERIFIED**（第 13.4 節） | `derivation-spec-wx.md` CL-WX-12（commit `014f806`）；`issue-65-c1-r1.md` 第 7 節 |
| C-3 | **Within contract**（R1 判定）：第二個符合樣式的主檔名即使不完整也整份拒絕，是 CL-WX-1 (1) 的保守讀法 | `issue-65-c1-r1.md` 第 5 節 |
| C-4 | **Within contract**（R1 判定；已記錄的已知限制）：洞的包含只以頂點判定；以 `test_ac2_known_limit_a_hole_is_checked_by_its_vertices` 固定記錄 | 同上 |
| C-5 | **Within contract**（R1 判定）：輸出是不縮排的單行 JSON；DD-WX-11 沒有規定縮排 | 同上 |
| C-6 | **由 DA 寫定為 CL-WX-13**：沒有解壓大小的上限在契約內——只用於一個雜湊已核對的已知公開檔；轉換其他檔之前先由 DA 決定（屆時一併決定是否加上限） | `derivation-spec-wx.md` CL-WX-13（commit `014f806`） |
| C-7 | **Within contract**（R1 判定）：Reviewer 以 run record 核對 Issue #65 內文的雜湊（`39ee6090…0981`）相符 | `issue-65-c1-r1.md` 第 5 節 |
| C-8 | **由 DA 寫定為 CL-WX-12 (3)**：`county_code` ↔ `county_name` 的一對一核對放在 W-RTE-TOWN-CONVERT（一次性的轉換紀錄），不加進 WX-2 的程式；不成立時停止並 route 至 DA | `derivation-spec-wx.md` CL-WX-12（commit `014f806`） |
| C-9 | **Within contract**（R1 判定；資訊）：工作期間其他 session 的紀錄 commit 沒有觸及本 Ticket 的檔；`8f7c3ef` 只含 §6.2 列出的兩個新檔 | `issue-65-c1-r1.md` 第 5 節 |

沒有未解或未處置的 blocking finding；沒有需要 correction 的事項。

### 13.3 Tracked items（不在本 Ticket 執行，owner 如列）

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-65-1（CL-WX-11） | 呼叫 `convert_boundaries` 之前核對原檔 `../src-boundary-raw/town-boundary-7441.zip` 的 SHA-256 等於 W-RTE-TOWN-FETCH 的紀錄（`c5dc6c0f…d9dd`）；轉換之後核對輸出的 `source.raw_sha256` 是同一個值 | W-RTE-TOWN-CONVERT 的 Executor |
| TI-65-2（CL-WX-12 (1)，C-2） | 真實檔被 `convert_boundaries` 或 `load_town_areas` 拒絕時：停止並 route 至 DA；worklog 只記錄固定的拒絕原因（沒有座標、代號或名稱）；**不放寬任何規則、不修改 WX-1／WX-2 的程式、不手動改寫檔案** | W-RTE-TOWN-CONVERT 的 Executor；規則的修改屬 DA |
| TI-65-3（CL-WX-12 (2)） | 程式以 `git -c core.autocrlf=false archive` 從 HEAD 匯出載入（CL-SRC-27 的做法；`-c core.autocrlf=false` 依事件 208 的 C-2）；worklog 記錄匯出的 commit 與 `moto_copilot` 模組的載入位置 | W-RTE-TOWN-CONVERT 的 Executor |
| TI-65-4（CL-WX-2 (4)(c)、CL-WX-12 (4)） | 鄉鎮代號的核對：W-SRC-PROBE-2 的南投縣鄉鎮預報中，每個地點的 `Geocode` 都等於快照中同名鄉鎮的 `town_code`（含 `仁愛鄉`），且鄉鎮數等於地點數；不成立時停止並 route 至 DA（不以名稱比對代替） | W-RTE-TOWN-CONVERT 的 Executor |
| TI-65-5（CL-WX-12 (3)，C-8） | 每個 `county_code` 只對應一個 `county_name`，每個 `county_name` 也只對應一個 `county_code`；只記錄計數與成立與否；不成立時停止並 route 至 DA | W-RTE-TOWN-CONVERT 的 Executor |
| TI-65-6（CL-WX-12 (4)） | 其他照舊的核對：CL-WX-1 (4)（被忽略那一組的頂點計數，以 `parse_polygon_shp`）、CL-WX-2 (4)(a)、(b)、CL-WX-4 (4)（快照的經緯度外框）、CL-WX-5 (4)（縣市名稱與 `A-B0062-001` 的比對）；可順便記錄真實檔的轉換耗時（第 8.5 節只有合成資料） | W-RTE-TOWN-CONVERT 的 Executor |

### 13.4 NOT VERIFIED

- **真實界線檔的結果（C-2）**：以 `convert_boundaries` 轉換真實的 ZIP 是否通過（ring 方向與洞的分組、DBF 的嚴格核對、代號語法）、輸出的鄉鎮數與頂點數、`load_town_areas` 能否讀回、與氣象署 `Geocode` 的對應、真實資料的耗時。本 Ticket 的授權只涵蓋確認欄位名稱、編碼與 `.prj`（第 8.1 節），所以都沒有執行；屬 W-RTE-TOWN-CONVERT（第 13.3 節）。

### 13.5 Remaining work

- Executor 的工作已完成。完整 pytest 由派工者在 P8 之後執行（run record 事件 209）；本節沒有修改程式或測試，也沒有執行完整套件。結案（completion checks）由 Orchestrator 依 Bindings 與治理 §3.8 進行；push、PR、合併保留給 acceptor（RB-1）。
- 本節的 commit 只含本 worklog。
