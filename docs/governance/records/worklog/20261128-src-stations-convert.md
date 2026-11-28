# Worklog — W-SRC-STATIONS-CONVERT：以 SRC-6 的轉換器離線轉換 dataset 6065 並提交快照（Lightweight）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-SRC-STATIONS-CONVERT（SPEC-SRC v2 第 12.4 節；Lightweight） |
| 狀態 | **完成**：快照已寫出、讀回逐位元相同，並以本機 commit 進 git；兩個停止條件都沒有成立。完成且依 policy 未要求 independent audit（見第 8 節） |
| 日期 | 2026-11-28 |
| Subject | branch `oc1-run7-e2`；派工時的 HEAD `3cfe4c1`，開始時 `28c0447`，匯出時 `9b31024`（之間只有其他 session 的紀錄 commit；`src` tree 不變，第 3.1 節）；本 work item 新增快照與本 worklog |
| 派工 | OC-1 Run 7 的 Orchestrator，`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 205 |

## 1. Contract reference

- `docs/governance/records/decisions/derivation-spec-src.md` 第 12.4 節 **W-SRC-STATIONS-CONVERT** 列：以 SRC-6 的轉換器離線轉換 `../src-stations-raw/stations-6065.json`（先核對 SHA-256 `f5fc0551…7e9d`），寫出 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` 並以本機 commit 進 git；worklog 記錄筆數、排除數、各營業時間寫法的計數與 `null` 的計數；`null` 的站超過全部的 20% 時停止並 route 至 DA。依賴：SRC-6 的 audit closure（已完成，見下）。
- 同檔第 13 節 **CL-SRC-22**（`00:00-24:00` 是 24 小時；`HH:MM-24:00` 是營業到當日結束）、**CL-SRC-23**（`營業中` 的 `3` 是狀態不明：列入、`hours_rule` 是 `null`，計入 20% 的 `null`）、**CL-SRC-24**（名稱含「服務區」而旗標 0 的站排除並計為 `excluded_service_area_unflagged`；超過 10 筆時停止並 route 至 DA，預期是 2），以及續五段末「W-SRC-STATIONS-CONVERT 的 worklog 另記錄」一句。
- **DD-SRC-10**（原始檔的讀取授權；原始檔的任何內容不進 git，轉換後的快照除外，D-15）與 **CL-SRC-27**（從 `git archive HEAD src` 的匯出載入已審查的模組；`sys.path` 保留標準函式庫與 `.venv` 的 site-packages；核對每個 `moto_copilot` 模組都來自匯出）。
- SRC-6 的實作：`src/moto_copilot/sources/stations.py`（受審 subject `c7d29f9`＋`2d0fead`，SHA-256 `030c06e15c62a09d797e14248205e9665e669b1ec3651b8d4b83cfbd4a7eaecd`）；R1 PASS：`docs/governance/records/audit/issue-63-c1-r1.md`；worklog `docs/governance/records/worklog/issue-63.md` 第 13～14 節（tracked items TI-63-1～TI-63-4 由本 work item 執行）。
- 授權：`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` **D-15**（轉換後的站點快照放進 git）。快照含公開的中油站名與座標，是 SRC-6 格式所定義、D-15 授權的內容。
- 取得日期與來源欄位：`docs/governance/records/worklog/20261128-src-stations.md` 第 3.3 節（快照日期 2026-11-28；原檔 1,109,240 bytes、SHA-256 `f5fc05519f5e55293c592287f0f7925dcd39e352f8c8fb0e8434b2f989c97e9d`）。`source` 的其他欄位（資料集名稱、提供機關、dataset ID、URL、授權、更新日期 2024-05-24）是 `stations.py` 的常數，依 §12.3 (4)，本 work item 不另外給。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context）。
- Binding（Bindings 第 3.6 節）：session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2` 的 `subagents/agent-a69ab0ea3babdc0f7`，`meta.json` 的 `agentType` 是 `gov-executor`、`description` 是「Executor: W-SRC-STATIONS-CONVERT」；寫本 worklog 之前觀測到 `('claude-opus-5-5', 'high')` 46 則，集合只有一個元素，等於有效 mapping（O-1）。全程的核對以派工者為準。
- 沒有使用任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`），沒有 escalation 或替代。

## 3. Work performed

### 3.1 Pre-checks

| 項目 | 結果 |
| --- | --- |
| HEAD | 開始時 `28c044778c68595cc8f1cef356ac16f50236f0db`；匯出時 `9b31024c31d89cafb43dca16ba9f48cb97aaf76d`。`3cfe4c1..9b31024` 的 4 個 commit 都是紀錄（`git diff 3cfe4c1 HEAD -- src tests` 沒有差異；`3cfe4c1:src` 與 `9b31024:src` 的 tree 都是 `27cf1b8f724789f4bf2b6bc5fa15ceaa55ae525d`） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的筆數 **0** |
| 原檔的 SHA-256 | `sha256sum` 與轉換程式都是 `f5fc05519f5e55293c592287f0f7925dcd39e352f8c8fb0e8434b2f989c97e9d`，1,109,240 bytes，等於 W-SRC-STATIONS 的紀錄 |
| 輸出路徑 | 寫出之前不存在；`src/moto_copilot/sources/snapshots/` 也不存在（`git ls-files` 0 筆）。本 work item 建立該資料夾 |
| `stations.py` | HEAD 的 blob 與匯出的檔 SHA-256 都是 `030c06e1…7eaecd`，等於 SRC-6 的最終受審 subject |

### 3.2 匯出與載入（CL-SRC-27 的做法）

- `git -c core.autocrlf=false archive 9b31024 src | tar -x -C <scratchpad>/conv/export`。第一次匯出沒有加 `-c core.autocrlf=false`，`core.autocrlf=true` 使檔案變成 CRLF（`stations.py` 的 SHA-256 與 blob 不同），所以刪除後重新匯出；第二次匯出的 68 個檔都與 `git show 9b31024:<path>` 逐位元相同（0 個不同）。
- **匯出的 commit `9b31024c31d89cafb43dca16ba9f48cb97aaf76d`，`src` tree `27cf1b8f724789f4bf2b6bc5fa15ceaa55ae525d`。**
- 程式 `<scratchpad>/conv/scripts/convert.py`（SHA-256 `12d66e6080cd44cd50d5979a8f5fce136ddbf66cd674b8ff454584778e89a16f`，scratchpad，不進 git）以 `.venv/Scripts/python.exe -I -X utf8` 從 scripts 資料夾執行；原檔、匯出與輸出的路徑都以參數傳入，原檔只以 `read_bytes()` 讀成位元組傳給 `convert_cpc`，沒有執行其中任何內容。
- `sys.path` ＝ 匯出的 `src`，加上標準函式庫（`python311.zip`、`DLLs`、`Lib`、安裝目錄）與主 `.venv`、`.venv/Lib/site-packages`；主 checkout 的 `src` 不在其中（`.venv` 沒有安裝 `moto_copilot`，只有 `distutils-precedence.pth`）。
- **載入位置的核對**：載入的 19 個 `moto_copilot` 模組（`moto_copilot`、`contracts`（`freeze_manifest`、`schemas`、`validate`）、`plan`（`display`、`schema`、`tables`、`texts`、`validate`）、`planner`（`form`、`guard`、`profile`、`types`）、`sources`（`fuel`、`stations`））的 `__file__` 都在匯出之內，匯出之外 **0** 個。

### 3.3 轉換與寫出

- `retrieved = date(2026, 11, 28)`；`convert_cpc(raw, retrieved=...)` 執行兩次；先以 `check` 模式（只轉換與計數，不寫檔）執行一次，再以 `write` 模式執行：在寫出之前檢查兩個停止條件，都不成立才以 `write_snapshot` 寫出（只建立新檔），再以 `read_snapshot`／`load_snapshot` 讀回。
- `write` 模式的完整輸出存在 `<scratchpad>/conv/out/write-run.txt`（SHA-256 `2585e1228d5a67acc2ec7a5a24eb0bacee0d156f29d0fa589b7a2a8a0a7d1480`；只有計數、模組名稱與路徑，沒有站名、代號、地址或座標）。`check` 模式用的是同一程式加入 `syntax` 計數之前的版本，其餘輸出與 `write` 模式相同。

## 4. 結果（只有計數）

### 4.1 筆數與排除

| 項目 | 計數 |
| --- | --- |
| 原檔的筆數（`record_count`） | **1,967** |
| 快照的站數 | **1,965** |
| `excluded_out_of_bounds` | **0** |
| `excluded_service_area_unflagged`（CL-SRC-24） | **2** |
| 列入的站中 `on_freeway = true` | **18**（等於原檔中 `國道高速公路 = 1` 的筆數；都列入，由 `routes` 依 FP-2 排除） |
| 不變式 | 1,965 ＋ 0 ＋ 2 ＝ 1,967 |

### 4.2 `營業中`

| 值 | 原檔全部 | 列入的站 |
| --- | --- | --- |
| `1` | 1,960 | 1,958 |
| `3`（CL-SRC-23：狀態不明） | **7** | **7** |

被排除的 2 筆服務區都是 `1`。沒有不營業的值，所以沒有 `not_operating` 的站。

### 4.3 `營業時間` 的寫法與 `hours_rule`

原檔全部 1,967 筆的語法：`HH:MM-HH:MM`（分隔符號 `-`）1,966 筆、其他 1 筆（W-SRC-STATIONS 與 issue-63 第 8.1 節所記的空白形狀）。`HHMM` 的寫法、`~`、`～`、`－`、`24小時`／`24H`／`全天` 都是 0 筆。

| 寫法（`營業中`） | 原檔全部 | 列入的站 | `hours_rule` |
| --- | --- | --- | --- |
| `00:00-24:00`（CL-SRC-22：24 小時） | 845 | **844** | `all_day` |
| `HH:MM-24:00`（開不是 `00:00`，營業到當日結束） | 12 | **12** | `daily`，`close = 00:00`（一段） |
| 跨午夜（關早於開） | 3 | **3** | `daily`（跨午夜） |
| 同一天內（開早於關），`營業中 = 1` | 1,099 | **1,098** | `daily` |
| 同一天內，`營業中 = 3` | 7 | **7** | `null`（CL-SRC-23，不論寫法） |
| 其他寫法（空白） | 1 | **1** | `null` |
| 開與關相同、`24:00` 作為開的時刻、關在 `00:00` | 0 | 0 | — |

列入的站的 `hours_rule`：`daily`（同一天內）1,098、`all_day` 844、`daily`（營業到午夜）12、`daily`（跨午夜）3、**`null` 8**。

### 4.4 `null` 與停止條件

| 停止條件 | 值 | 門檻 | 結果 |
| --- | --- | --- | --- |
| `null` 的站（`營業中 = 3` 計入） | **8**（`3` 的 7 ＋ 空白寫法 1）；佔快照站數 **0.4071%**（佔原檔筆數 0.4067%） | 20% | **不成立** |
| `excluded_service_area_unflagged` | **2** | 10 | **不成立** |
| 轉換器拒絕整份 | 沒有（`StationsError` 沒有發生） | — | **不成立** |

`station_inputs(snapshot, 2026-12-01, evidence=True)` 給出 1,965 站，其中當日時段是 `None` 的正好 8 站（等於 `null` 的站數；FU-6 的 UNKNOWN）。

### 4.5 快照

| 項目 | 值 |
| --- | --- |
| 路徑 | `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` |
| 大小 | **464,752 bytes** |
| SHA-256 | **`b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1`**（`write_snapshot` 的回傳值、讀回檔案的雜湊、`snapshot_to_json` 的文字的雜湊三者相同） |
| `station_snapshot_version` | `cpc-6065-20261128-2564aa6a46` |
| 格式 | `moto-station-snapshot/1`；UTF-8、LF（沒有 CR）、以 LF 結尾 |
| 頂層的鍵 | 恰為 SRC-6 的 9 個：`attribution`、`excluded_out_of_bounds`、`excluded_service_area_unflagged`、`format`、`note`、`record_count`、`source`、`station_snapshot_version`、`stations` |
| `source` 的鍵 | 恰為 8 個：`dataset`、`dataset_id`、`dataset_updated`、`licence`、`provider`、`raw_sha256`、`retrieved`、`url`（`retrieved` 2026-11-28；`raw_sha256` 是原檔的雜湊） |
| 站的鍵 | 恰為 6 個：`hours_rule`、`lat`、`lon`、`name`、`on_freeway`、`station_ref`。沒有地址、電話、縣市、鄉鎮區或其他欄位 |

## 5. 執行的指令與 exit code

| 指令 | exit code |
| --- | --- |
| `git rev-parse HEAD`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l`、`sha256sum`／`wc -c`（原檔）、`git ls-files src/moto_copilot/sources/snapshots`、`test -e`（輸出路徑） | 0 |
| `git archive 9b31024 src \| tar -x`（CRLF，刪除）；`git -c core.autocrlf=false archive 9b31024 src \| tar -x`；逐檔與 `git show` 比對 | 0 |
| `python -I -X utf8 convert.py <export/src> <原檔> <輸出> check` | 0 |
| `mkdir -p src/moto_copilot/sources/snapshots`；`python -I -X utf8 convert.py … write` | 0 |
| 讀取端的 CRLF 容忍度（`load_snapshot` 讀把 LF 換成 CRLF 的位元組，結果與原檔相同；只在記憶體中，沒有寫檔） | 0 |
| `git check-ignore -v`（輸出沒有被忽略，rc 1）、`git check-attr -a`（沒有屬性） | — |
| 目標測試（第 7 節） | 見第 7 節 |

沒有網路、沒有 API 或 LLM 的呼叫、沒有 GitHub 的寫入；沒有執行 `experiments/` 的任何腳本；沒有讀 `data/` 或 `.env`。

## 6. Artifacts

| 產物 | 位置 | 識別 |
| --- | --- | --- |
| 加油站快照（公開資料，D-15） | `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json` | 464,752 bytes；SHA-256 `b9282ad8…65d1`；本機 commit（hash 見 return） |
| 本 worklog | `docs/governance/records/worklog/20261128-src-stations-convert.md` | 同一 commit |
| 轉換程式與輸出（不進 git） | `<scratchpad>/conv/scripts/convert.py`、`<scratchpad>/conv/out/write-run.txt` | SHA-256 見第 3.2、3.3 節；scratchpad 可能被系統清除 |

沒有修改任何程式、測試、`DESIGN.md`、`README.md` 或其他文件。

## 7. Verification

| 項目 | 方法 | 結果 |
| --- | --- | --- |
| 確定性 | 同一 process 中轉換兩次：`snapshot_to_json` 的文字相同、dict 相同；另一個 process（`check` 模式）的文字 SHA-256 也是 `b9282ad8…65d1` | 相同 |
| 讀回 | `read_snapshot(out) == 轉換結果`；`snapshot_to_json(read_snapshot(out))` 的位元組 ＝ 檔案的位元組；`load_snapshot(檔案的位元組) == 轉換結果`；檔案的位元組 ＝ `snapshot_to_json(轉換結果)` 的 UTF-8 | 全部 True：逐位元相同 |
| 載入位置 | 第 3.2 節 | 19 個模組都在匯出之內 |
| 格式 | 第 4.5 節的鍵集合；`load_snapshot` 本身核對全部的鍵、型別、固定文字、計數、順序、規則與版本 | 符合 SRC-6 |
| 計數的一致性 | 列入＋排除＝原檔；`null` 的站數＝`station_inputs` 當日時段 `None` 的站數；計數與 issue-63 第 8.1 節（以形狀推算）一致：`00:00-24:00` 845、營業到當日結束 12、跨午夜 3、`3` 7、服務區旗標 0 2、空白 1 | 一致 |
| 目標測試 | 主 checkout：`.venv/Scripts/python.exe -m pytest -q tests/test_sources_stations.py tests/test_sources_fuel_val2.py` | `766 passed`（第 7.1 節） |

### 7.1 目標測試

- commit 之前（快照已在工作目錄，未追蹤）：`.venv/Scripts/python.exe -m pytest -q tests/test_sources_stations.py tests/test_sources_fuel_val2.py` → **`766 passed`**（11.98 s），與 SRC-6 R1 的 Reviewer 執行的數目相同。CL-SRC-1 的 `sources/` 檔案集合測試（`test_sources_fuel_val2.py` 第 1385～1387 行）只看 `sources/*.py`，不受 `snapshots/` 中的 JSON 影響。
- commit 之後再執行一次；結果寫在 return（本 worklog 不再修改）。

**未執行**：完整 pytest（派工只要求目標測試）；independent audit（第 8 節）。

## 8. Audit status

Lightweight；依 Bindings 第 5 節，**完成且依 policy 未要求 independent audit**。派工沒有要求 audit；acceptor 與 DA 也沒有要求。

## 9. Remaining work、concerns 與 routes

- Push、PR、合併保留給 acceptor（RB-1）。之後的依賴：W-E2-DATA 使用本快照（`derivation-spec-src.md` 第 12.5 節的依賴）；README 與介面引用 `attribution` 屬 TI-63-5。
- 目標測試在 commit 之前是 `766 passed`；commit 之後的再執行記在本 work item 的 return（本 worklog 不再修改）。
- **Route**：沒有。兩個停止條件都不成立，轉換器沒有拒絕，不需要 DA 的決定。
- C-1（資訊，Orchestrator）：派工時的 HEAD 是 `3cfe4c1`，執行期間其他 session 提交了 4 個紀錄 commit；匯出用 `9b31024`，`src` tree 與 `3cfe4c1` 相同（第 3.1 節），所以載入的模組與派工時相同。
- C-2（資訊，Orchestrator）：`core.autocrlf=true` 下 `git archive` 預設輸出 CRLF；本 work item 以 `-c core.autocrlf=false` 重新匯出（第 3.2 節）。之後以 CL-SRC-27 的做法匯出時也應加上，否則匯出的檔與受審的 blob 不是逐位元相同（Python 的行為不受影響）。
- C-3（資訊，DA／之後的 work item）：快照的 blob 是 LF；`core.autocrlf=true` 的 Windows checkout 中工作目錄的檔可能是 CRLF。`load_snapshot` 讀 CRLF 版本的結果與 LF 版本相同（第 5 節），所以讀取不受影響；但工作目錄中檔的 SHA-256 可能不等於 `b9282ad8…65d1`。要以雜湊核對時，用 `git show <commit>:<path>` 的位元組。
- C-4（資訊，DA）：`src/moto_copilot/sources/snapshots/` 是新的資料夾，沒有 `__init__.py`，不是 Python package；之後的程式以路徑讀它（`read_snapshot`）。打包（是否作為 package data）沒有核對，NOT VERIFIED，不在本 work item。
- C-5（資訊）：被排除的 2 筆服務區，以及營業時間是 `null` 的 8 站，名稱與代號沒有記錄（CL-SRC-24 (2) 與派工的規定）。

**NOT VERIFIED**

| 項目 | 現況 | Required authority |
| --- | --- | --- |
| `營業中` 的值 `3` 的意義 | 依 CL-SRC-23 當成「營業狀態不明」（列入、`hours_rule` 是 `null`）；資料集或提供機關的說明沒有查證（禁止網路） | Design Authority（若日後需要查證） |
| 資料集 `license` 代碼 `1` 對應的條款名稱 | 快照的 `licence` 與 `attribution` 依 §12.3 (4) 寫「政府資料開放授權條款－第1版」；對應沒有查證 | Design Authority（若日後需要查證） |
| 名稱含「服務區」而旗標 0 的 2 筆的實際位置 | 依 CL-SRC-24 排除；是否在國道上沒有查證 | — （已依 CL-SRC-24 處理） |
| 原檔的筆數 1,967 與 metadata 的 1,964 的差異 | 快照記錄原檔本身的筆數與 SHA-256（W-SRC-STATIONS 的 C-6） | — |
| 營業時間的內容是否仍正確 | 資料集的更新日期是 2024-05-24，`NOTE` 已寫明可能過時；沒有以其他來源核對 | — |
