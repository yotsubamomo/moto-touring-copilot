# Audit Record — Issue #65（WX-2）：界線檔的轉換（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md`：§5 DD-WX-11、§6.0 共通規則、§6.2 WX-2 表、§15 CL-WX-1～CL-WX-13）→ GitHub Issue #65（body UTF-8 SHA-256 `39ee609088e88004f704f082962179128b093afaea3fe03ac7a98393c0560981`，與 run record §4 第 269 行一致）；另引用高風險類別決議（`decision-20261117-high-risk-categories.md` §3–§5）與 W-RTE-TOWN-FETCH worklog（`docs/governance/records/worklog/20261128-rte-town-fetch.md`） |
| Subject | Worktree `ag65r1`，detached HEAD `c4ba67b`，BASE `cd3a99b`；**受審實作 commit `8f7c3eff6edb24be3a49c0c1d0f73268df681d10`**（新增 `src/moto_copilot/routes/boundary_import.py`、`tests/test_routes_boundary_import.py`）；worklog commit `f89e3b710375b8005f2ae9eebc41cf7f07918f4d`（僅新增 `docs/governance/records/worklog/issue-65.md`）。其他 commits（SRC-9 修正 `b188dff`、DA 裁決 `014f806`、run record 紀錄等）不屬本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| 高風險類別 | **H-3**（判定 3.3：資料來源與授權的陳述——`source` 原樣保留呼叫者字串與輸入 ZIP 的 SHA-256，不自行捏造出處或授權）、**H-4**（判定 3.4：拒絕而不是猜測——任何格式、編碼、座標系統、成員名稱、欄位、代號、幾何或紀錄數不符皆整份拒絕，無預設編碼與部分結果） |
| 派工參照 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 206（Executor 派工為事件 199，回報與 DA 裁決為事件 205、206） |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查在以 `--new-project` 啟動的全新 agy conversation 中獨立執行；派工 pack 僅提供契約鏈、受審 commit SHA、worklog 路徑與檢查項目，不包含任何結論，所有判斷皆由本審查者直接檢視原始檔、diff、測試與獨立突變驗證而得。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 206）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record，因此由本審查者記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查者在獨立 git worktree（`ag65r1`）內自行讀取原始碼、測試、契約與 git 歷史，並在前景執行目標測試與獨立突變測試。本 worktree 不含 `data/` 與 `.env`，亦不含真實界線檔；全程無網路存取、未執行 `experiments/` 下任何腳本、未讀取 worktree 以外之專案路徑（僅使用本 session 的 agy scratch 目錄作為 pytest `--basetemp` 與獨立突變複本位置）。
4. **Self-written record**：本審查紀錄由本審查者直接寫入 `docs/governance/records/audit/issue-65-c1-r1.md`，且未修改 worktree 中任何其他追蹤檔案。

### (b) Model Diversity

- **Executor 實際 model**：`claude-opus-5-5`／`high`（依 run record 事件 199、205 與 `worklog/issue-65.md` §2；Executor 的全程 binding 核對由派工者記錄，屬本次審查範圍之外）。
- **Primary Independent Reviewer 實際 model**：agy（Gemini 4 Neon (Medium)，依 Bindings m8／m9 O-7 與本次派工；session 層級 binding 證據待派工者於回傳後核對）。
- **結論**：因本次審查之 binding 證據尚未由派工者完成最終核對，**no model diversity claim**（不作 model diversity 宣稱）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- |
| Git subject、檔案範圍與換行 | `git status --short`；`git log -n 10 --oneline`；`git diff --stat cd3a99b..c4ba67b`；`git diff --stat cd3a99b..8f7c3ef`；`git show --stat 8f7c3ef`；`git show --stat f89e3b7`；`git ls-files --eol src/moto_copilot/routes/boundary_import.py tests/test_routes_boundary_import.py` | HEAD `c4ba67b`；`8f7c3ef` 僅新增 §6.2 所列兩檔：`src/moto_copilot/routes/boundary_import.py`（574 行，LF，SHA-256 `c6b8bfb8d899baa84f978f3b906df322f603b21734422d0527bb754e89652c28`）、`tests/test_routes_boundary_import.py`（848 行，LF，SHA-256 `0266ab1a7983c6257e754a1d20b3ccbedddaa83664c3eee039a75c0f50c50592`）；`f89e3b7` 僅新增 `docs/governance/records/worklog/issue-65.md`（251 行）。未修改 `routes/__init__.py`、`routes/towns.py`、FM-6、兩個 `prompts.py` 或任何禁止修改路徑 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **`0`** |
| 目標測試（前景，兩輪） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>/pt1" tests/test_routes_boundary_import.py tests/test_routes_towns.py`；`python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>/pt2" tests/test_routes_boundary_import.py tests/test_routes_towns.py` | 兩輪皆 **`372 passed`**（4.91s／4.58s；含 WX-2 166 個 + WX-1 206 個），exit 0，無 failed／error／skipped／xfail |
| xfail／skip 標記檢查 | 以 Python 檢查 `tests/test_routes_boundary_import.py` 與 `tests/test_routes_towns.py` 中 `xfail`、`skipif`、`mark.skip`、`pytest.skip` 次數 | 兩檔皆為 **`0`** 處 |
| FM-6 與兩個 `prompts.py` 指紋核對 | 以 `moto_copilot.contracts.freeze_manifest` 核對 `FM-20261120-01.json` 並計算兩個 `prompts.py` SHA-256 | `FM-6 count: 16 match: True violations: []`；`src/moto_copilot/planner/llm/prompts.py` 為 `de316c50…c1b3`、`experiments/e2/prompts.py` 為 `d0224234…5c7c`（皆與凍結雜湊一致） |
| 獨立匯入閉包檢查（`-I`） | `python -I`（`sys.path` 僅加入 `src`）匯入 `moto_copilot.routes.boundary_import` 並列印載入模組 | 僅載入 `moto_copilot.contracts.*`、`ingest.*`、`routes.*`（不含 `routes.towns`）、`routing.*`（不含 `http_transport`）及標準庫 `urllib`、`urllib.parse`（皆由 `routes/__init__.py` 帶入，符合 CL-WX-6 (1)）；`boundary_import.py` 本身僅匯入標準庫 11 個模組；無 `planner`、`sources`、`validator`、`pace`、`http`、`urllib.request`、`socket`、`ssl`、`logging`、`anthropic` |
| 獨立突變測試（16 項，scratch 複本） | 於 agy scratch 目錄建立 `src/`、`pyproject.toml`、`tests/test_routes_boundary_import.py`、`tests/conftest.py`、`tests/fixtures/contract_v02/` 複本，逐一套用 16 項 H-4／H-3 突變，以 `pytest -x -q -rf --tb=no -p no:cacheprovider --basetemp=...` 執行 | Baseline `166 passed`（1.07s）；**`16/16 caught`**（詳見第 4 節） |
| 完整 pytest 套件 | **NOT RUN by Reviewer** | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），故本審查者未執行完整套件，亦已於前景以 `-p no:cacheprovider --basetemp=...` 執行目標測試；完整套件結果由派工者另行於 run record 提供（見第 7 節） |

## 3. §6.2 AC(1)–(4)、CL-WX-1～CL-WX-13 與高風險類別（H-3、H-4）逐項核對

### 3.1 WX-2 範圍與 AC(1)–(4) 核對

| 項目 | 契約要求 | 程式碼與測試證據（file:line） | 判定 |
| --- | --- | --- | --- |
| 函式簽名與常數（§6.2、CL-WX-1、CL-WX-2、CL-WX-11） | `convert_boundaries(zip_bytes: bytes, *, retrieved: date, dataset: str, resource_url: str, license: str) -> bytes`；`parse_polygon_shp` 公開（CL-WX-1 (4)）；常數依 FETCH 紀錄與 CL-WX-1／CL-WX-2 | `boundary_import.py:99-117, 313-319, 528-539`：`TOWN_AREAS_FORMAT = "moto-town-areas/1"`、`MAIN_LAYER_PATTERN = re.compile(r"TOWN_MOI_[0-9]{7}")`、`SHAPEFILE_EXTENSIONS = ("shp", "shx", "dbf", "prj", "cpg")`、四個 DBF 欄位常數為 `TOWNCODE`／`TOWNNAME`／`COUNTYCODE`／`COUNTYNAME`（不使用 `TOWNID`／`COUNTYID`／`TOWNENG`）；四個關鍵字參數皆為 keyword-only 且無預設值；`raw_sha256` 由 `zip_bytes` 計算（`boundary_import.py:569`，CL-WX-11）。測試：`test_routes_boundary_import.py:341-350, 690-721` | **符合** |
| AC(1) 轉換與 WX-1 整合 | 合成 ZIP（兩鄉鎮、一有內環、一有兩 polygon）轉出 JSON 能被 WX-1 `load_town_areas` 讀入，`locate` 與手算相同；只讀 `.shp`／`.shx`／`.dbf`／`.prj`／`.cpg`、不寫檔；外環與內環依 DD-WX-11 分組 | `boundary_import.py:204-227, 405-523, 540-574`：僅對主層五個成員呼叫 `_read`（其他層與 `.sbn`／`.shp.xml`／metadata／非 ASCII 名稱完全不讀，其他 `.shp` 層名排序記於 `source.ignored_layers`）；`_polygons` 依 Shapefile 慣例（順時針負面積為外環、逆時針正面積為洞）與緯度分帶 `_RingIndex` 分組，取最小包含外環並防外環重疊。測試：`test_routes_boundary_import.py:215-392`（`gallery_zip` 將非主層五成員之所有資料改壞以證明未讀取；與手寫整份 JSON 完全一致；14 個 `LOCATE_CASES` 涵蓋洞中心／洞內／洞邊／共用邊／離島／被忽略層區域；`load_town_areas` 驗證 `version`、`source` 7 鍵與 ring 結構；另測洞先於外環、湖中島含池、接觸頂點之洞與島、`parse_polygon_shp`、`.cpg`／`.prj`／DBF／副檔名大小寫變體與僅去尾端補白） | **符合** |
| AC(2) 拒絕案例 | 每種拒絕各有案例：不安全成員名稱、缺 `.shp`／`.dbf`、shape type ≠ 5、記錄數與 DBF 不符、投影座標 `.prj`、欄位缺少、代號重複、非有限數；拒絕無部分結果且訊息不含檔案值 | `boundary_import.py:129-170, 188-202, 216-225, 232-310, 322-400, 470-523, 533-559`：32 種固定 reason code，`BoundaryImportError` 訊息不含任何代號／名稱／座標／成員名稱；逐層嚴格核對 ZIP、成員名稱（`orig_filename` 與 `filename`）、主層唯一性與五成員齊全、`.cpg` 僅限 UTF-8（無預設）、`.prj` 地理座標 TWD97、SHP／SHX 標頭與每筆 shape type 5 與索引一致、DBF `0x03` 與欄位型別 `C` 與刪除旗標與嚴格 UTF-8、記錄數一致、8／5 碼語法與前綴、名稱非空無控制字元、代號不重複、有限數與 `-180..180 / -90..90`（CL-WX-4 (4)）、ring ≥ 4 點與閉合與非零面積、洞歸屬與外環不重疊。測試：`test_routes_boundary_import.py:449-710`（114 項 `REJECTIONS` 參數化案例 + 11 項跨平台 `_check_member_name` 案例 + 拒絕後無殘留狀態 + 114 案錯誤訊息零洩漏驗證 + 參數型別／空字串／surrogate 拒絕） | **符合** |
| AC(3) 確定性 | 同一輸入兩次輸出位元相同；`towns` 排序、座標以 `repr` 寫出 | `boundary_import.py:565-574`：`towns.sort(key=lambda town: town["town_code"])`；`json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"` UTF-8 編碼，Python 浮點以 `repr` 寫出（整數度數為 `120.0`）。測試：`test_routes_boundary_import.py:726-766`（重複轉換位元相同、反轉成員順序與記錄順序不改 `towns`、格式嚴格比對與整數度數 `load_town_areas` 驗證） | **符合** |
| AC(4) 離線、無環境變數、不寫檔、只用標準庫 | 不連網、不讀環境變數、不寫檔；只用標準函式庫 | `boundary_import.py:74-83, 540-554`：僅匯入標準庫（`__future__`, `hashlib`, `io`, `json`, `math`, `re`, `struct`, `unicodedata`, `zipfile`, `zlib`, `datetime`），ZIP 以 `io.BytesIO` 於記憶體讀取，無任何檔案 I/O、環境變數、socket 或 logging 呼叫。測試：`test_routes_boundary_import.py:55-63, 771-827`（autouse socket 封鎖、AST 匯入與禁用呼叫／屬性檢查、執行期 monkeypatch 封鎖 `open`/`os.*`/`os.environ` 並確認 `tmp_path` 維持空白、`python -I` 匯入閉包檢查） | **符合** |

### 3.2 高風險類別 H-3、H-4 最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-3（資料來源與授權的陳述）**：
  - `source` 恰含 WX-1 `SOURCE_KEYS` 之 7 鍵：`dataset`、`resource_url`、`license` 完全原樣寫出呼叫者字串（無預設值、空字串與非 UTF-8 拒絕）；`raw_sha256` 由 `zip_bytes` 計算（CL-WX-11 確認）；`retrieved` 為 `date.isoformat()`（拒絕 `datetime`）；`layer` 與 `ignored_layers` 如實記錄主層與未讀取之其他 `.shp` 層（`boundary_import.py:535-539, 568-570`）。
  - 模組原始碼中無任何內建 URL、機關名稱、資料集編號、版本或授權條款字串（`test_routes_boundary_import.py:840-848` 與人工全文檢視確認）。
  - 模組 docstring 如實標示代號形式與 CWA `Geocode` 對應皆為 NOT VERIFIED、不決定出處與授權、無預設編碼，並符合用語規則（`boundary_import.py:24-27, 52-61`）。
- **H-4（拒絕而不是猜測）**：
  - 所有格式與語義異常皆整份拒絕（`BoundaryImportError`），無部分結果、無預設編碼（CL-WX-4 (1)）、不略過已刪除或破損記錄、不猜測模糊或重疊的洞／外環分組。
  - 所有拒絕路徑皆有合成測試案例，且經本審查者 16 項獨立突變驗證全部可被測試捕捉。
  - 錯誤訊息僅含固定 reason 與固定英文說明，不洩漏任何檔案內值（`test_routes_boundary_import.py:674-687` 與突變 M16 確認）。

## 4. 獨立突變驗證（scratch 複本，16/16 皆被抓到）

於本 session 的 agy scratch 目錄（不觸及 worktree 任何檔案）建立複本，逐一對 `src/moto_copilot/routes/boundary_import.py` 植入 16 項 H-4 與 H-3 突變並以 `tests/test_routes_boundary_import.py` 驗證（Baseline：`166 passed in 1.07s`）：

| 編號 | 類別與突變內容 | 結果 | 首批抓到的測試 |
| --- | --- | --- | --- |
| M01 | H-4：接受成員名稱中的 `..` | CAUGHT | `test_ac2_the_member_name_check_on_any_platform[a..b.shp]` |
| M02 | H-4：記錄接受 shape type 3（PolyLine） | CAUGHT | `test_ac2_every_rejection[a record is not a polygon]` |
| M03 | H-4：不拒絕含 `PROJCS` 的 `.prj` | CAUGHT | `test_ac2_every_rejection[prj that also has a PROJCS]` |
| M04 | H-4：略過 DBF 與 SHP 記錄數一致性檢查 | CAUGHT | `test_ac2_every_rejection[dbf has one row less]` |
| M05 | H-4：接受重複的 `town_code` | CAUGHT | `test_ac2_every_rejection[duplicate town code]` |
| M06 | H-4：略過座標非有限數（`NaN`/`inf`）檢查 | CAUGHT | `test_ac2_every_rejection[NaN longitude]` |
| M07 | H-4：反轉外環與內環方向判定（逆時針作外環） | CAUGHT | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot` |
| M08 | H-3：改動輸出的 `source.license` 字串 | CAUGHT | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot` |
| M09 | H-3：以內建字串取代 `source.dataset` | CAUGHT | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot` |
| M10 | H-4：`.cpg` 接受非 UTF-8 內容（等同預設編碼） | CAUGHT | `test_ac2_every_rejection[cpg UTF8 without the hyphen]` |
| M11 | H-4：以 `TOWNID` 取代 `TOWNCODE` | CAUGHT | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot` |
| M12 | H-4：略過 `.shx` 索引核對 | CAUGHT | `test_ac2_every_rejection[shx does not index the records]` |
| M13 | H-4：接受已標記刪除的 DBF 記錄 | CAUGHT | `test_ac2_every_rejection[a deleted record]` |
| M14 | H-4：略過 `town_code[:5] == county_code` 前綴核對 | CAUGHT | `test_ac2_every_rejection[town code not starting with the county code]` |
| M15 | H-4：`towns` 不依 `town_code` 排序 | CAUGHT | `test_ac1_the_gallery_converts_to_the_hand_written_snapshot` |
| M16 | H-3／H-4：重複代號錯誤訊息帶出 `town_code` 值 | CAUGHT | `test_ac2_messages_carry_no_value_from_the_file` |

## 5. Executor Concerns（C-3、C-4、C-5、C-7、C-9）判定

C-1、C-2、C-6、C-8 已由 Design Authority 裁決為 CL-WX-11～CL-WX-13（`derivation-spec-wx.md` §15，commit `014f806`，run record 事件 206）；以下就其餘 concerns 判定：

- **C-3（第二個符合 `TOWN_MOI_[0-9]{7}` 樣式的主檔名即使不完整，例如僅有 `.prj`，仍整份拒絕）**：**Within contract**。符合 CL-WX-1 (1)「沒有這樣的一組、或有兩組以上，整份拒絕」之保守 H-4 讀法，避免猜測不完整的第二個 `TOWN_MOI_*` 成員是破損主層或可忽略殘留。
- **C-4（洞的包含僅以頂點判定；頂點皆在凹形外環內但邊穿過缺口的洞不會被拒絕，並以測試記錄限制）**：**Within contract（已記錄之已知限制）**。合法的 ESRI Shapefile 多邊形規格不允許洞邊穿過外環邊界；§6.2 與 DD-WX-11 未要求完整拓撲相交檢查，實作已於 docstring 說明並以 `test_ac2_known_limit_a_hole_is_checked_by_its_vertices`（`test_routes_boundary_import.py:648-655`）固定記錄，日後若變更可見。
- **C-5（輸出為無縮排的單行 JSON，106 萬合成點約 42.8 MB／1.935 s）**：**Within contract**。DD-WX-11 僅要求嚴格 UTF-8 JSON 與位元確定，未要求縮排；相較 WX-1 體積小的 `moto-segment-towns/1`，界線快照採無空白單行格式可避免體積過度膨脹，且可由 `load_town_areas` 正確讀回。
- **C-7（Issue #65 內文未由 GitHub 讀回，改以 SPEC-WX §6.0／§6.2／§15 原文與 run record 雜湊工作）**：**Within contract**。符合離線派工限制，且 run record §4 第 269 行與本審查 pack 所附之 Issue #65 逐字內文雜湊（`39ee6090…0981`）一致，與 SPEC-WX §6.0／§6.2 原文相符。
- **C-9（工作期間 HEAD 由 `ddf76b8` 前進至 `cd3a99b`，實作 commit `8f7c3ef` 的 parent 為 `cd3a99b`）**：**Within contract（資訊）**。經 `git log` 與 `git diff --stat cd3a99b..8f7c3ef` 確認，期間其他 session 的紀錄 commit 未觸及本 Ticket 檔案，且 `8f7c3ef` 僅含 §6.2 列出的兩個新檔。

## 6. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（run record 事件 206）與 Executor 之 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件 | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），本審查者未執行完整套件；由派工者另行於 run record 提供補充證據 | Orchestrator（派工者） |
| 真實國土測繪中心鄉鎮界線檔之轉換結果、ring 方向／洞分組、DBF 代號語法與 CWA `Geocode` 對照及實測耗時（C-2） | 本 worktree 不含真實界線檔且派工禁止尋取；屬後續 W-RTE-TOWN-CONVERT（CL-WX-12）離線驗證範圍 | Design Authority（若真實檔被拒絕或代號不符時停止並 route） |
| 私有騎乘資料（`data/`） | 不在本 worktree 內且禁止存取；WX-2 不需要私有資料 | acceptor（RB-7，若未來需要） |

Verdict: PASS
