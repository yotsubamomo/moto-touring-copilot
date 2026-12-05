# Audit record — E2D-1：E2 Oracle 的鄉鎮獨立腳本（`experiments/e2_data/town_oracle.py`），R1，cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ Lightweight 契約 `docs/governance/records/decisions/derivation-e2-stage2-data.md`（§2、§3.5 E2D-1、§4、§8、§11 CL-S2-1～CL-S2-3）→ SPEC-E2（`derivation-spec-e2.md` §8.3 W-E2-TOWN 列、BK-4、OR-9、CL-E2-7 (b)；凍結常數 `experiments/e2/bank.py` 的 `TOWN_NULL_REASONS`、`TOWN_RECORD_KEYS`、`MANUAL_CHECKS`）與 SPEC-WX（`derivation-spec-wx.md` DD-WX-11、CL-WX-2 (2)） |
| 受審 Subject | Detached HEAD `d800d9bc66d4a69307bc21a0c22f8c61084e7ae5`（專用 git worktree）；BASE `01a4649`；實作與測試受審 commit **`bc87784f276731d08d90330760b8f859e6e48529`**（新增 `experiments/e2_data/town_oracle.py` 與 `tests/test_e2_data_town_oracle.py`）；worklog commit `eb49622`（僅新增 `docs/governance/records/worklog/20261128-e2d1-town-oracle.md`） |
| Audit 種類 | **E2D-1 Lightweight independent audit，R1，cycle 1**（Bindings 第 5 節；**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 高風險類別 | **H-3**（Oracle 的獨立性與宣稱誠信）、**H-4**（對應失敗為 `null`＋原因，永不補預設值）；另依 worklog 第 0 節保守涉及 **H-2**（輸出、錯誤、`repr` 與標準輸出不含座標） |
| Run record 與派工 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 223 派工 Executor、事件 227 交 DA、**事件 228** 派工本次 audit） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties（治理 §2.3）

1. **Independent context**：本審查以全新的 agy conversation（`--new-project`）啟動，不繼承 Executor 或 Orchestrator 的對話記憶；自行讀取契約、原始碼、測試與 git diff 形成獨立判斷，不以 Executor worklog 的敘述作為證據。
2. **Verifiable binding**：agy 為 Bindings m8（run record 事件 30）生效後的 preferred `primary_reviewer`。本次派工的 session 層級 binding 證據依 Bindings 第 3.3 節 (3) 由派工者於審查返回後核對並記錄於 `run-20261127-oc1-run7.md` 事件 228；本 reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查於專用 git worktree 內自主讀取檔案、檢查 git 歷史、執行目標測試與獨立突變測試；未讀取 worktree 以外之 repo 檔案、未存取 `data/` 或 `.env`、未使用網路。
4. **Self-written record**：本 audit record 由本 reviewer 直接寫入 `docs/governance/records/audit/20261128-e2d1-town-oracle-c1-r1.md`，且 worktree 內未修改任何其他追蹤檔案。

### (b) Model 與 model diversity

- **Executor**：`claude-opus-5-5`／`high`（依 `run-20261127-oc1-run7.md` 事件 223、227；Executor 的 binding 核對由派工者記錄於 run record，不在本審查範圍內）。
- **Primary Independent Reviewer（本次）**：agy，Gemini 4 Neon (Medium)（Bindings m8／O-7 指定之 preferred mapping；本次派工之 binding 證據由派工者事後核對，本 reviewer 記為 NOT VERIFIED）。
- **Model diversity**：**no model diversity claim**（Bindings 第 5 節未宣告 D1–D4 diversity 關係，且本次派工 binding 尚待派工者核對）。

## 2. 審查範圍與執行之檢查

### 2.1 Git 範圍、檔案雜湊與私有資料閘門

- `git show --stat bc87784`：僅新增 2 個檔案（`experiments/e2_data/town_oracle.py` 430 行、`tests/test_e2_data_town_oracle.py` 777 行），無任何既有檔案變更。
- `git show --stat eb49622`：僅新增 `docs/governance/records/worklog/20261128-e2d1-town-oracle.md`（255 行）。
- 獨立計算之檔案 SHA-256（LF，無 CR）與 worklog §11 一致：
  - `experiments/e2_data/town_oracle.py`：`bfe9c188bee4d2d02cd9d7b8c49342e8b2c8a50e66dcf11b53aada26be4d0166`
  - `tests/test_e2_data_town_oracle.py`：`074cb55b83cbacb4ec384724a11dbb071bd6d4f66be6fa5faf8a750664663571`
- 私有資料閘門：`git ls-files -- "data/*" ".env" "*.gpx" "*.fit"` 輸出為空（計數 **0**）。
- `git diff --stat 01a4649..d800d9b`：除上述實作與 worklog 外，其餘皆為治理紀錄檔（`decision-20261127-acceptor-authorizations.md`、`derivation-e2-stage2-data.md`、`derivation-spec-wx.md`、`run-20261127-oc1-run7.md`），無任何 `src/`、`experiments/e2/` 或 `experiments/freeze/` 修改。

### 2.2 目標測試執行（前景）

因先前 agy session 觀測到完整 pytest 套件在 agy shell 中會停滯且 `.venv/tmp` 的 `os.mkdir` 曾出現 PermissionError（Run 6 事件 35、Run 7 事件 23、41），依派工指示**未執行完整測試套件**，僅於前景執行目標測試並傳入 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=".../scratch/pt1" tests/test_e2_data_town_oracle.py tests/test_e2_bank.py` → **`777 passed in 10.67s`**（exit 0；其中 `test_e2_data_town_oracle.py` 130 個、`test_e2_bank.py` 647 個）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=".../scratch/pt2" tests/test_e2_data_town_oracle.py tests/test_e2_bank.py` → **`777 passed in 9.63s`**（exit 0；無任何 xfail、xpass 或 skip）。
3. 獨立掃描 `tests/test_e2_data_town_oracle.py` 與 `tests/test_e2_bank.py` 之 `xfail`／`skip`／`skipif` 標記：兩檔皆為 **0 筆**。

### 2.3 逐項契約與風險核對（檢查項目 (1)–(6)）

| 檢查項目 | 核對結果 | 證據（`file:line` 或指令輸出） |
| --- | --- | --- |
| **(1) §3.5 AC(1)–(5) 與測試覆蓋** | **PASS** | **AC(1)**：`town_oracle.py` 實作 `ray_crossings`（L272-282）、`in_polygon`（L285-287）、`towns_at`（L290-302）、`segment_entry`（L306-314）、`town_record`（L317-327）。`test_e2_data_town_oracle.py` 以手寫合成幾何（0°N 0°E 附近、代號 `999xxxxx`）覆蓋凸、凹（U 形）、內環（含飛地與多邊形在洞內）、重疊、多 polygon（主體＋離島）、負座標、半開邊界、無最近規則／無容差、41×41 外框等價性（L136-239），以及單向 11 段與來回路線（L245-316），所有預期值皆人工手寫。輸入格式拒絕（DD-WX-11 快照 30 例、嚴格 JSON 6 例、路線目錄 21 例、呼叫型別）全部 fail-closed 拒絕整份（L344-470）。**AC(2)–(5)** 見下方各列。 |
| **(2) 獨立性（匯入閉包 & 未複製 WX-1）** | **PASS** | **AST 獨立掃描**：`town_oracle.py` 的匯入恰為 `['__future__', 'json', 'math', 'moto_copilot.contracts.freeze_manifest', 'pathlib', 're', 'sys', 'typing']`，無相對匯入、無動態匯入。**全新 `python -I` 獨立匯入**：`sys.modules` 僅載入 `moto_copilot` 與 `moto_copilot.contracts.{freeze_manifest,schemas,validate}`（不含 `routes`、`routing`、`sources`、`pace`、`validator`、`planner`、`ingest`、`plan`、`kb`、`socket`、`urllib.request`、`http.client`、`logging`、`argparse`、`anthropic`）。**與 `src/moto_copilot/routes/towns.py`（WX-1）逐檔比對**：結構、命名與演算法皆顯著不同——WX-1 使用 `@dataclass`、平行 `(lons, lats)` tuple、整鎮單一 `bbox`、自寫 `_strict_json`、boolean 切換 `_inside`、並含 `DENSIFY_M = 100.0`（`_between`／`_test_points`／`_haversine_m`）、`ON_EDGE_M = 1.0` 與 `NEAREST_M = 200.0`（`_margins`／`_distance` 等距圓柱投影）；`town_oracle.py` 使用 `NamedTuple`（`Area`、`Areas`、`Catalog`）、`(lon, lat)` 點對 tuple、逐 polygon `boxes`、委派 `freeze_manifest.parse_strict_json`、整數穿越計數 `ray_crossings`＋`sum(...) % 2 == 1`，無最近規則、無邊界容差、無補點。僅有之相似處皆由共用輸入格式 `moto-town-areas/1`（DD-WX-11）與標準 even-odd 射線條件 `(y1 > lat) != (y2 > lat)` 所必然決定，確認**未複製 WX-1 程式碼**。 |
| **(3) CL-S2-1～CL-S2-3 裁決落實** | **PASS** | **CL-S2-1**：`REFUSED_MANUAL_CHECKS = ("corrected",)`（L89）且 `town_record_ref` 僅接受 `"consistent"`、拒絕 `"corrected"` 與未知值（L359-368；測試 L676-687）。**CL-S2-2**：`towns_at` 走訪所有 `areas.towns`，一點落入兩個重疊多邊形時回傳排序後之兩個代號（L296-302；測試 L200-204、L296-299）。**CL-S2-3**：`segment_entry` 在 `mapped` 非空且 `unmapped > 0` 時標 `partially_unmapped: True`；全失敗時 `towns: None`、`town_null_reason: "outside_boundaries"`、`partially_unmapped: False`（L306-314）；第 0 段僅使用 `[at_end[0]]`，故永不為部分失敗（L323；測試 L288-293）。 |
| **(4) 紀錄格式 `moto-e2-town-record/1`、TI-E2-TOWN-FMT 與 CLI 輸出** | **PASS** | 鍵集合封閉：`RECORD_KEYS`（L91-92）與 `SEGMENT_KEYS`（L93）由 `town_record_text` 強制依序檢查（L330-336），與 `bank.FORBIDDEN_KEYS` 不相交且 `SEGMENT_KEYS` 等於 `bank.RULE3_SEGMENT_KEYS - {"after_turnaround"}`。`json.dumps(..., allow_nan=False, indent=2, ensure_ascii=False) + "\n"` 為嚴格 JSON 且位元確定（L336）。代號正則 `r"[0-9]{8}"` 僅收 8 位 ASCII 數字（CL-WX-2 (2)，L101、L192；全形數字被拒 L358）。常數 `TOWN_NULL_REASONS`、`TOWN_RECORD_KEYS`、`MANUAL_CHECKS` 與 `bank.py` 一致（L86-88；測試 L639-644）。紀錄、錯誤訊息、`Area`/`Areas`/`Catalog` 的 `repr` 與 CLI 輸出均不含座標或路徑；CLI 僅印出檔名、SHA-256 與四個計數（L424-425；測試 L706-745）。 |
| **(5) 無網路、無環境變數讀取、不覆寫、不寫目標外路徑** | **PASS** | AST 檢查無 `socket`/`urllib`/`http`/`os`/`environ`/`getenv`/`subprocess`；手寫 `parse_options` 避免 `argparse` 讀取 `COLUMNS`（L393-404）；執行時將 `os.environ`/`os.getenv` 與 `socket` 替換為失敗替身仍通過（L47-55、L748-763）。寫檔僅經 `write_town_record` 呼叫 `freeze_manifest.write_text_once(Path(out_dir) / name, text)`，已存在時拋 `TownOracleError("exists", ...)` 且原檔不變（L345-356；測試 L611-624）。 |
| **(6) EF-6 與 FM-6 不變、subject 範圍** | **PASS** | `freeze_manifest.code_fingerprint(worktree)` 與 `experiments/freeze/FM-20261120-01.json` 的 16 個檔完全一致，清單規則 T SHA-256 為 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。`experiments/e2/manifest.py` 的 `code_fingerprint` 共 82 檔，其中包含 `e2_data` 者為 **0 檔**（確認 `experiments/e2_data/` 位於 EF-6 之外）。`bc87784` 僅新增兩個目標檔。 |

### 2.4 H-2、H-3、H-4 高風險核對（`decision-20261117-high-risk-categories.md` §5）

- **H-3（實驗與宣稱誠信）**：Oracle 鄉鎮腳本獨立於產品 `routes/towns.py`（匯入閉包與程式碼皆獨立）；測試預期值均人工手寫；所有測試均使用合成幾何與合成路線，worklog 與程式碼均未宣稱已執行真實資料或產出 E2 結果。
- **H-4（fail-closed 語義）**：所有對應失敗路段皆輸出 `towns: None`、`town_null_reason: "outside_boundaries"`、`partially_unmapped: False`，永不給予預設鄉鎮、永不寫出 `no_forecast_location`；任何快照或路線目錄格式違規整份拒絕；CLI 核對 `--areas-sha256` 與目錄檔名 `route_id` 一致性，不符則 exit 2 且不寫檔。
- **H-2（私有資料與位置，保守）**：`git ls-files` 計數 0；測試座標皆位於 0°N 0°E 海上（或 ±180/±90 規格邊界）且為手寫合成值；輸出 JSON、錯誤訊息、`repr` 與 CLI 均不帶出座標、鄉鎮名稱或路徑。

### 2.5 獨立突變測試（於 agy scratch 目錄複本執行）

於本審查者專屬 scratch 目錄建立 `town_oracle.py` 與測試之暫存複本（未觸動 worktree 任何檔案），先確認未突變基線 `130 passed in 0.68s`，再逐一植入 12 項針對性突變，結果 **`12/12 CAUGHT`**（全數被 `tests/test_e2_data_town_oracle.py` 攔截）：

| # | 突變內容 | 結果 |
| --- | --- | --- |
| M1 | 洞內點計為在內（`in_polygon` 只看外環 `rings[:1]`） | CAUGHT（`1 failed, 10 passed`） |
| M2 | 加入最近鄉鎮回退（無多邊形包含時回傳第一個鄉鎮） | CAUGHT（`1 failed, 2 passed`） |
| M3 | 第 0 段改用 `[at_end[j - 1], at_end[j]]`（使第 0 段可能變 partial） | CAUGHT（`1 failed, 29 passed`） |
| M4 | `town_record_ref` 接受 `corrected`（清空 `REFUSED_MANUAL_CHECKS`） | CAUGHT（`1 failed, 109 passed`） |
| M5 | `towns_at` 錯誤訊息洩漏座標 `{lat},{lon}` | CAUGHT（`1 failed, 101 passed`） |
| M6 | 輸出紀錄 `segment_entry` 加入 `end_lat` 座標鍵 | CAUGHT（`1 failed, 29 passed`） |
| M7 | 匯入產品模組 `moto_copilot.routes` | CAUGHT（`1 failed, 96 passed`） |
| M8 | 重疊多邊形僅回傳第一個鄉鎮（違反 CL-S2-2） | CAUGHT（`1 failed, 20 passed`） |
| M9 | `partially_unmapped` 恆為 `False`（違反 CL-S2-3） | CAUGHT（`1 failed, 29 passed`） |
| M10 | 全失敗路段給予預設鄉鎮 `["99900001"]`（違反 H-4） | CAUGHT（`1 failed, 29 passed`） |
| M11 | `write_town_record` 覆寫既有檔案 | CAUGHT（`1 failed, 103 passed`） |
| M12 | `TOWN_CODE` 接受 7 位數字（違反 CL-WX-2 (2)） | CAUGHT（`1 failed, 45 passed`） |

## 3. Findings

- **Blocking findings**：0 項。
- **Non-blocking findings**：0 項。
- **Routing signals**：無（Executor 之 C-1、C-2、C-4 已於 audit 前由 Design Authority 以 CL-S2-1～CL-S2-3 裁決，本實作完全符合）。

## 4. NOT VERIFIED 與 NOT RUN 項目

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次 audit 派工之 agy session binding 證據 | **NOT VERIFIED** | 依 Bindings 第 3.3 節 (3)，由派工者於本審查返回後核對 stream-json 與 `--log-file` 並記入 run record 事件 228 | Orchestrator／派工者 |
| 完整 pytest 測試套件 | **NOT RUN**（by reviewer） | 依派工工具限制：完整套件曾於 agy shell 停滯（Run 6 事件 35、Run 7 事件 23）；本審查僅於前景執行目標測試（777 passed × 2），完整套件結果由派工者另於 run record 提供 | Orchestrator／派工者 |
| 真實鄉鎮界線快照（`town-areas-20261128.json`）、真實路線目錄之執行結果、耗時及與 WX-1 之逐段比對 | **NOT VERIFIED** | Worktree 不含真實界線檔或路線，且 E2D-1 僅限合成資料測試；真實執行與人工比對屬 W-E2-TOWN-RUN（`derivation-e2-stage2-data.md` §3.7） | W-E2-TOWN-RUN Executor／Orchestrator |

Verdict: PASS
