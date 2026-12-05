# Worklog — W-RTE-TOWN-CONVERT：鄉鎮市區界線 ZIP 的離線轉換、讀回與代號核對（Lightweight）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-RTE-TOWN-CONVERT（SPEC-WX v1 第 7 節；Lightweight） |
| 狀態 | **完成**：`convert_boundaries` 與 `load_town_areas` 都接受真實檔；兩次轉換位元相同；全部的停止條件（CL-WX-2 (4)(c)、CL-WX-12 (3)、CL-WX-5 (4)）都不成立，(b) 也成立。**本 work item 涉及 H-3（第 0 節），依 Bindings 第 5 節 independent audit 是必要的**；本 Executor 沒有派 audit（第 8 節） |
| 日期 | 2026-11-28 |
| Subject | branch `oc1-run7-e2`；派工與開始工作時的 HEAD `cb2b0b1`（`cb2b0b1e539404fed707236646ac69395b5d48ba`）；本 work item 只新增本 worklog，沒有修改任何程式 |
| 派工 | OC-1 Run 7 的 Orchestrator，`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 216 |

## 0. 高風險類別（`decision-20261117-high-risk-categories.md` §4 第 1 項；開始時記錄，結案前以最終 diff 重新判定）

| 類別 | 判定 | 依據（該 record 第 3 節的判定項目） |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 3.1 第 1～7 項都不符合：沒有讀環境變數或 `.env`，沒有網路、沒有 API 或 LLM 呼叫，沒有修改任何程式；讀的氣象署回應是 W-SRC-PROBE／W-SRC-PROBE-2 已存的檔，只取 `LocationName`、`Geocode`、`CountyName`，沒有寫出任何回應內容 |
| H-2 私有騎乘資料與位置 | **不涉及** | 3.2 第 1～6 項都不符合：沒有開啟 `data/`、GPX、FIT 或任何路線；輸入只有公開的界線檔與公開的預報回應；沒有送往第三方的內容。本 worklog 中唯一的座標是 CL-WX-4 (4) 要求的快照經緯度外框（公開政府界線資料的國土範圍，到 0.1 度），與騎士、住家或路線無關 |
| H-3 實驗與宣稱的誠信 | **涉及** | 3.3 第 3 項：本 worklog 寫入技術檢查的「已執行／成立／不成立／NOT VERIFIED」陳述（轉換、讀回與 CL-WX-1 (4)、CL-WX-2 (4)、CL-WX-4 (4)、CL-WX-5 (4)、CL-WX-12 (3) 的核對），之後 W-E2-DATA 以這些結果使用快照。快照的 `source`（資料來源與授權的字串）照 CL-WX-3 原樣寫出，沒有新增宣稱 |
| H-4 決策關卡的 fail-closed 語義 | **不涉及** | 3.4 第 1～5 項都是程式的新增或修改；本 work item 沒有修改任何程式（WX-1、WX-2 的程式與已 audit 的版本相同，第 3.1 節），對應失敗不補值等行為不變；快照只是資料 |

結案前的重新判定：最終 diff 只有本 worklog 一個檔（第 5 節），沒有涉及開始時未記錄的類別；判定不變。

## 1. Contract reference

- `docs/governance/records/decisions/derivation-spec-wx.md`：第 7 節 W-RTE-TOWN-CONVERT 列；第 5 節 DD-WX-10、DD-WX-11；§15 **CL-WX-1 (4)**、**CL-WX-2**（全部，特別是 (4)(a)～(d)）、**CL-WX-3**、**CL-WX-4 (4)**、**CL-WX-5 (4)**、**CL-WX-11**、**CL-WX-12**、**CL-WX-13**。
- 已 audit 的程式：`src/moto_copilot/routes/boundary_import.py`（WX-2，#65；audit `docs/governance/records/audit/issue-65-c1-r1.md`；worklog `issue-65.md` §13 的 TI-65-1～6）、`src/moto_copilot/routes/towns.py`（WX-1，#64）。兩者在 run record §8.1（事件 215）都已結案。
- 輸入的紀錄：`docs/governance/records/worklog/20261128-rte-town-fetch.md`（檔名、大小、SHA-256、資料集、下載網址、授權、取得日）；`docs/governance/records/worklog/20261128-src-probe-2.md`（`run3/01-F-D0047-021.json` 的來源與 SHA-256）。
- 派工內容（事件 216）：不修改任何程式；被拒或任何停止條件成立時停止並 route 至 DA，只記固定原因與計數；不放寬規則、不改 WX-1／WX-2、不手動改寫檔案；輸出在 repo 之外。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context），依 `.claude/agents/gov-executor.md`。
- Binding：依 Bindings 第 3.6 節的核對指令掃描本 session（`4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）的 `subagents/`。本 assignment 是 **`agent-aecf84b9c8cf16ab9`**（`agentType = gov-executor`）：以 transcript 的內容確認——只有它含本 work item 的腳本名稱 `ignored_multi.py`（5 處），同時並行的 WX-4 Executor `agent-a7d06ca908fe3767b` 是 0 處。寫本 worklog 之前觀測到 `('claude-opus-5-5', 'high')` **36 則**，集合只有一個元素，等於有效 mapping（事件 216：`claude-opus-5-5`／`high`）。全程核對（含之後的則數）以派工者為準。
- 沒有使用任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`），沒有 escalation 或替代。

## 3. Work performed

全部離線（沒有任何網路請求）。腳本放在 repo 之外的 session scratchpad（`.../scratchpad/town-convert/scripts/`），以 `.venv/Scripts/python.exe -I -X utf8` 從該資料夾執行；下載的 ZIP 與預報回應以參數傳入，只以 bytes 讀入記憶體：**沒有把 ZIP 解壓縮到任何地方、沒有執行其中的任何內容**。

### 3.1 事前核對與匯出（CL-WX-12 (2)、CL-SRC-27）

| 項目 | 結果 |
| --- | --- |
| HEAD | `cb2b0b1`（派工的值） |
| 私有資料 gate | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數 **0** |
| WX-1（#64）、WX-2（#65） | run record §8.1 都是「2026-11-28 結案」（P1～P8 成立；事件 215 記錄可派 W-RTE-TOWN-CONVERT） |
| 原檔 | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-boundary-7441.zip`：12,801,023 bytes，SHA-256 `c5dc6c0f9a8cc1aad6758a0a6fb81b203718b37f42c5aa8e684262ca24a7d9dd`，**兩者都等於 FETCH 的紀錄**（腳本在呼叫轉換器之前核對，不符就停止） |
| 輸出 | `../src-boundary-raw/town-areas-20261128.json` 在執行前不存在（腳本以 `xb` 模式寫出，已存在就失敗） |
| `.git/index.lock` | 不存在 |
| 匯出 | `git -c core.autocrlf=false archive HEAD src \| tar -x`，到新建的 `.../scratchpad/town-convert/export/`。匯出的 commit `cb2b0b1e539404fed707236646ac69395b5d48ba`，`src` tree `9a34892d812fac5eb867d8b0560c1bdbf821147a` |
| 匯出的檔與已 audit 的版本 | 匯出的 `boundary_import.py` SHA-256 `c6b8bfb8…652c28`、`towns.py` `e2a0ffa3…4abc7`，都等於 `git show HEAD:<path>` 的雜湊；`git diff 8f7c3ef HEAD -- routes/boundary_import.py` 與 `git diff 362e6eb HEAD -- routes/towns.py` 都是空的（HEAD 的兩個檔等於 audit 的 subject） |
| `sys.path` | 第一項是匯出的 `src`（腳本核對）；其餘是 `-I` 下的標準函式庫與主 `.venv` 的 site-packages（`contracts/validate.py` 匯入 `jsonschema`）。repo 的 `src` 不在 `sys.path` 中；`-I` 不加入腳本所在的資料夾 |
| 模組的載入位置 | `moto_copilot` 的 **25 個模組全部從匯出載入（匯出之外 0 個）**：`moto_copilot`、`contracts`（`schemas`、`validate`）、`ingest`（`geometry`、`gpx`、`segments`）、`routes`（`boundary_import`、`catalog`、`checkpoints`、`coverage`、`rebuild`、`segmenting`、`towns`）、`routing`（`adoption`、`canonical`、`request_key`、`snapshot`、`source`、`store`、`target_gpx`、`valhalla`）——與 CL-WX-6 (1) 的閉包相同，另加 `boundary_import`。`http.client`、`urllib.request`、`socket`、`ssl`、`logging`、`anthropic`、`routing.http_transport` 都沒有載入 |

### 3.2 轉換（CL-WX-3、CL-WX-11、CL-WX-13）

`convert_boundaries(zip_bytes, retrieved=date(2026, 11, 28), dataset=…, resource_url=…, license=…)`，四個值逐字取自 CL-WX-3：

- `dataset` ＝ `內政部國土測繪中心 鄉鎮市區界線(TWD97經緯度)（data.gov.tw 資料集 7441，版本 1140318）`
- `resource_url` ＝ FETCH 第 3.1 節的下載網址（未編碼的形式，`https://www.tgos.tw/tgos/VirtualDir/Product/3fe61d4a-ca23-4f45-8aca-4a536f40f290/鄉(鎮、市、區)界線1140318.zip`）
- `license` ＝ `政府資料開放授權條款－第1版（https://data.gov.tw/license）`。**資料集 metadata 只有代碼 1**：代碼 1 對應這個條款是依平台的預設與先例的推定（CL-WX-3；FETCH 第 3.4 節）。
- `retrieved` ＝ `2026-11-28`

| 項目 | 結果 |
| --- | --- |
| 被拒絕 | **沒有**（`BoundaryImportError` 沒有發生） |
| 兩次轉換 | **位元相同**；耗時 1.48 s、1.50 s |
| 輸出 | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-areas-20261128.json`（repo 之外；該資料夾不在任何 git repository 之內，`git rev-parse --show-toplevel` 失敗）：**45,376,997 bytes**，SHA-256 **`4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77`**；寫出後讀回的位元等於轉換的結果；結尾只有一個 LF |
| `format` | `moto-town-areas/1` |
| `source` 的鍵 | `dataset`、`ignored_layers`、`layer`、`license`、`raw_sha256`、`resource_url`、`retrieved` |
| `source.raw_sha256`（CL-WX-11） | **等於** FETCH 的紀錄 `c5dc6c0f…d9dd` |
| `source.dataset`／`resource_url`／`license` | 都逐字等於 CL-WX-3 |
| `source.layer` | `TOWN_MOI_1140318` |
| `source.ignored_layers` | `["Town_Majia_Sanhe"]`（CL-WX-1 (2)；ZIP 成員的檔名，FETCH 已記錄） |

### 3.3 以 WX-1 讀回

| 項目 | 結果 |
| --- | --- |
| `load_town_areas` | **接受**（`TownsError` 沒有發生）；耗時 1.37 s |
| `TownAreas.version` | 等於輸出檔的 SHA-256（規則 B） |
| 鄉鎮數 | **368** |
| 縣市數 | **22**（相異的 `county_code` 22、相異的 `county_name` 22） |
| Polygon 數 | **1,034**（有兩個以上 polygon 的鄉鎮 24 個） |
| Ring 數 | **1,036**（外環 1,034、內環 2；有內環的鄉鎮 1 個） |
| 頂點數 | **1,148,670**（每個 ring 的點，含重複首點的封閉點）；單一鄉鎮最多 25,273 |
| 經緯度外框（CL-WX-4 (4)，到 0.1 度，向外取整） | 經度 **114.3～124.6**、緯度 **10.3～26.4**。不在 DD-WX-11 原本寫的「經度 118～123、緯度 21～27」之內，正是 CL-WX-4 (4) 更正的情況（範圍外的本國島嶼）；WX-1、WX-2 只核對 −180～180／−90～90，所以沒有被拒絕 |

整支腳本（轉換兩次、寫出、讀回、全部核對）的實際時間 12.9 s。

### 3.4 核對（CL-WX-2 (4)、CL-WX-12 (3)、CL-WX-1 (4)、CL-WX-5 (4)；只記計數與成立／不成立）

預報回應以程式只讀 `records.Locations[].LocationsName`、`Location[].LocationName`、`Geocode`（DD-SRC-10 的同一規則）與 `A-B0062-001` 的 `CountyName`；沒有讀任何降雨機率、時間或座標的值，也沒有把任何代號或名稱寫進輸出（南投縣、仁愛鄉是契約中已出現的名稱）。

| 核對 | 結果 | 計數 |
| --- | --- | --- |
| **(a)** CL-WX-2 (2) 的語法（轉換器內） | **成立** | 轉換沒有被拒絕。另以輸出獨立重算：`town_code` 8 位數字 368／368、`county_code` 5 位數字 368／368、`town_code` 前 5 位等於 `county_code` 368／368、名稱非空且沒有控制字元 368／368、`town_code` 不重複、`towns` 依 `town_code` 排序 |
| **(b)** 縣市：`run1/01-F-D0047-089.json` 的 `Geocode` ＝ 同名縣市的 `county_code + "000"` | **成立**（不是停止條件） | 回應的地點 22（一個 `Locations` 群組，名稱不重複）；在快照中有同名縣市的 22／22；**相等 22／22**；快照中不在回應裡的縣市 0 |
| **(c)** 鄉鎮（決定性，DD-WX-10）：`run3/01-F-D0047-021.json` 的每個 `Geocode` ＝ 快照中南投縣同名鄉鎮的 `town_code` | **成立** | 回應的地點 13（一個群組，`LocationsName` 是南投縣；名稱不重複）；快照中南投縣的鄉鎮 **13**（名稱不重複）；有同名鄉鎮的 13／13；**相等 13／13**；每個 `Geocode` 都是快照的 `town_code` 13／13；**仁愛鄉相等**；**鄉鎮數等於地點數**。沒有使用名稱比對代替代號——名稱只用來找出要比較的那一筆，比較的是代號 |
| **(d)** `county_code` ↔ `county_name` 一對一（CL-WX-12 (3)） | **成立** | 對應兩個以上名稱的 `county_code` 0／22；對應兩個以上代號的 `county_name` 0／22 |
| **CL-WX-5 (4)** 縣市名稱的集合 ＝ `run2/01-A-B0062-001.json` 的 `CountyName` 的集合 | **相同** | 回應 22 筆、相異 22；快照的相異 `county_name` 22；**不同的個數 0** |
| **CL-WX-1 (4)** 被忽略那一組的頂點（`parse_polygon_shp` 讀 ZIP 中 `Town_Majia_Sanhe.shp` 的 bytes，只在記憶體中；以 WX-1 的 `locate` 對主檔的快照定位） | **對應失敗 0**：不需要 TI-WX-LAYER | 該組 1 筆記錄、2 個 ring；**頂點總數 2,892**（含封閉點）；**落在某個鄉鎮之內 2,892**；只靠 1 m 邊界距離 0；只靠 200 m 最近鄉鎮 **0**；**對應失敗 0**。分類以 `towns` 的 `_inside`、`_distance`、`_margins` 重算（與 `_locate` 同一規則），與 `locate` 的結果不一致 0。補充（`ignored_multi.py`）：每個頂點對到的鄉鎮數——1 個 25、2 個 2,862、3 個 5；所有頂點合計對到 8 個相異的鄉鎮、1 個縣市。耗時 6.87 s（含重算，每點約 2.4 ms） |
| **CL-WX-4 (4)** 外框 | 已記錄 | 第 3.3 節 |

**停止條件**：轉換與讀回都沒有被拒絕；(c)、(d)、CL-WX-5 (4) 都成立。沒有任何停止條件成立，沒有 route 至 DA 的停止。

## 4. 執行的指令與 exit code

| 指令 | exit code |
| --- | --- |
| `git rev-parse HEAD`、`git branch --show-current`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | 0（`cb2b0b1…`、`oc1-run7-e2`、0） |
| `git rev-parse HEAD:src`；`git -c core.autocrlf=false archive HEAD src \| tar -x -C .../town-convert/export`；`sha256sum` 與 `git show HEAD:<path> \| sha256sum`；`git diff --stat 362e6eb HEAD -- …/towns.py`、`git diff --stat 8f7c3ef HEAD -- …/boundary_import.py` | 0（兩個 diff 都是空的） |
| `.venv/Scripts/python.exe -I -X utf8 convert.py <匯出的 src> <原檔> <輸出> <run1 的 089> <run3 的 021> <run2 的 A-B0062-001>`（腳本 SHA-256 `b1b25944d2b73d7a731b3fe4d88332615163ea3d90614445a0de432275825fde`） | **0**；標準錯誤 0 bytes；標準輸出 4,322 bytes，SHA-256 `4bcfa4233554d6556d26cac11763ad55ff7931a1d10e0b88e206a6934f1638be`（只有計數、布林值、雜湊與模組名稱） |
| `.venv/Scripts/python.exe -I -X utf8 ignored_multi.py <匯出的 src> <原檔> <輸出>`（腳本 SHA-256 `910c1c6ee2330b9794416d466b71cdcce885da660f1eece5b90a7695fefd8148`；只讀已寫出的快照，不寫檔） | **0** |
| `git -C ../src-boundary-raw rev-parse --show-toplevel` | 128（不在 git repository 之內） |
| Bindings 第 3.6 節的 binding 掃描（第 2 節） | 0 |

## 5. Artifacts

| 產物 | 位置 | 識別 |
| --- | --- | --- |
| 鄉鎮快照（公開資料的衍生，不進 git；DD-WX-11、D-20） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-areas-20261128.json` | 45,376,997 bytes；SHA-256 `4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77`（＝`EV-AREA` 的 `version`，CL-WX-3） |
| 腳本與標準輸出（session scratchpad，可能被清理） | `.../scratchpad/town-convert/scripts/`、`.../out/` | 第 4 節的雜湊 |
| 本 worklog | `docs/governance/records/worklog/20261128-rte-town-convert.md` | 本機 commit（`git commit --only`）；沒有 push |

沒有修改任何程式、測試、`DESIGN.md`、`README.md` 或其他文件；`docs/review/ui-delta-review-20261120.zip`（未追蹤，非本 work item）沒有暫存。

## 6. Decisions and assumptions

- CL-WX-5 (4) 的核對讀 `../cwa-probe-raw/run2/01-A-B0062-001.json`（只讀 `CountyName`）。這個檔沒有列在派工的「可讀的檔」清單中，但 CL-WX-5 (4) 明文為此授權本 work item 的 Executor、派工第 5 步要求執行 CL-WX-5 (4) 的每一項核對、TI-65-6 也列了它；所以依契約讀取（第 9 節 C-1）。
- CL-WX-1 (4) 的「落在某個鄉鎮之內」以 `_locate` 的成員條件（多邊形之內，或與邊界距離 ≤ `ON_EDGE_M`）分類，再分出「只靠 1 m」與「只靠 200 m 最近鄉鎮」兩類；為此呼叫了 `towns` 的私有函式 `_inside`、`_distance`、`_margins`（只讀，沒有修改），並核對結果與公開的 `locate` 一致。
- 頂點數一律含每個 ring 重複首點的封閉點（ring 在檔中的點數）。
- 外框以向外取整到 0.1 度記錄，使記錄的外框一定包含快照。

## 7. Verification

| 項目 | 結果 |
| --- | --- |
| 原檔的大小與 SHA-256 等於 FETCH 的紀錄 | 是（呼叫之前） |
| 程式從 HEAD 的匯出載入、等於已 audit 的版本 | 是（第 3.1 節） |
| 轉換的確定性 | 兩次位元相同 |
| `source.raw_sha256` 等於 FETCH 的紀錄（CL-WX-11） | 是 |
| WX-1 讀回 | 接受；`version` 等於檔的 SHA-256 |
| (a)～(d)、CL-WX-1 (4)、CL-WX-4 (4)、CL-WX-5 (4) | 第 3.4 節：全部成立；CL-WX-1 (4) 對應失敗 0 |
| 快照在 repo 之外、沒有進 git | 是；`git status` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（既有，非本 work item） |
| 沒有網路、API、LLM；沒有讀 `data/`、`.env` | 是 |
| 本 worklog 沒有代號、名稱（契約已有的南投縣、仁愛鄉與檔名除外）或座標（CL-WX-4 (4) 的外框除外） | 是 |
| 完整 pytest | **NOT RUN**（沒有程式變更，派工不要求） |

本 worklog 是資料轉換與代號的離線技術檢查：不是 E1 Lite 或 E2 的結果，也不是對應門檻（`ON_EDGE_M`、`NEAREST_M`、`DENSIFY_M`）的驗證。

**NOT VERIFIED**：
- CL-WX-3 的授權代碼 1 與「政府資料開放授權條款－第1版」的對應（推定；資料集 metadata 只有代碼 1）。
- `Town_Majia_Sanhe` 的語義：它的頂點全部落在主檔的鄉鎮之內，而且大多數在兩個鄉鎮的共同邊界上（第 3.4 節），但這一組代表什麼（例如爭議或修正的區域）沒有核對；本 work item 沒有讀它的 DBF 值，也沒有讀 `修正清單_11403.xlsx`。
- 鄉鎮代號與氣象署 `Geocode` 的一致只以南投縣 13 個鄉鎮核對（CL-WX-2 (4)(c) 的範圍）；其他 21 個縣市的鄉鎮代號沒有以鄉鎮預報核對（縣市層級的 (b) 22／22 是間接證據）。
- 真實路線的對應結果與耗時（TI-64-1）：本 work item 沒有任何路線；CL-WX-1 (4) 的每點約 2.4 ms 含重算，只是參考。
- Binding 的全程核對（派工者）。

## 8. Audit status

Lightweight；第 0 節判定 **涉及 H-3**，依 Bindings 第 5 節（「變更涉及 Design Authority 確認的高風險類別」）與高風險 record §4 第 1 項，**independent audit 是必要的**。本 Executor 不自行派 audit（Bindings 第 3.7 節：由 Orchestrator 或主 session 派工）；本 worklog 不是 audit，也沒有寫成 audit PASS。

## 9. Remaining work 與 concerns

- **C-1 [Orchestrator]** 派工的「可讀的檔」清單沒有列 `../cwa-probe-raw/run2/01-A-B0062-001.json`，但 CL-WX-5 (4) 為本 work item 授權它、派工第 5 步要求執行 CL-WX-5 (4)；本 Executor 依契約只讀了它的 `CountyName`（第 6 節）。若派工者認為應先確認，請記錄。
- **C-2 [Orchestrator]** 第 0 節判定涉及 H-3，independent audit 是必要的（第 8 節）；W-E2-DATA 使用快照前是否等待 audit，由派工者依 Bindings 決定。
- **C-3 [DA，資訊；TI-WX-GIT]** 快照 45,376,997 bytes（約 45 MB），授權的對應仍是推定（CL-WX-3）；是否進 git 由 TI-WX-GIT 決定。目前依 DD-WX-11 不進 git。
- **C-4 [DA，資訊；CL-WX-1 (4)]** 被忽略的 `Town_Majia_Sanhe` 的 2,892 個頂點全部落在主檔的鄉鎮之內（對應失敗 0，所以依 CL-WX-1 (4) 不記 TI-WX-LAYER），其中 2,862 個同時對到 2 個鄉鎮、5 個對到 3 個：它的外框幾乎都沿著主檔既有的鄉鎮界線（8 個鄉鎮、1 個縣市）。忽略它不會使該區域的點對應失敗。
- **C-5 [DA，資訊；CL-WX-4 (4)]** 快照的外框是經度 114.3～124.6、緯度 10.3～26.4，超出 DD-WX-11 原本的範圍，證實 CL-WX-4 (4) 的更正是必要的。
- CL-WX-2 (4)(c) 成立，W-E2-DATA 使用快照的前提（CL-WX-2 (4)(d) 的最後一句）已滿足。
- 本 work item 沒有剩餘的轉換工作；沒有任何待送的請求。
