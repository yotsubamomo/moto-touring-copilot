# Worklog — W-SRC-APIDOC：氣象署開放資料 API 說明文件的一次取得（Lightweight）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-SRC-APIDOC（SPEC-SRC v2 第 12.4 節；Lightweight） |
| 狀態 | **完成，有交 DA 的 mismatch**：說明文件以 1 個無金鑰的 GET 取得（HTTP 200），存在 repo 之外；發現 1～3 已記錄；與 SRC-7 封閉參數集合的比對有 2 項 mismatch（第 6 節 M-1、M-2），依 CL-SRC-14 (3) 是 W-SRC-PROBE-2 的停止條件，route 至 Design Authority。完成且依 policy 未要求 independent audit（第 8 節） |
| 日期 | 2026-11-28 |
| Subject | branch `oc1-run7-e2`；起始 HEAD `f0b989a`；本 work item 只新增本 worklog |
| 派工 | OC-1 Run 7 的 Orchestrator，`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 177 |

## 1. Contract reference

- `docs/governance/records/decisions/derivation-spec-src.md` 第 12.4 節 W-SRC-APIDOC 一列（取得 OpenAPI／Swagger 說明文件一次，存到 `../cwa-probe-raw/`；只記錄鄉鎮層級預報資料集〔逐 3 小時與一週〕的代號，以及它們與 `A-B0062-001` 接受的查詢參數〔地點、日期、時間、筆數〕；不使用授權碼；最多 2 個 GET；網址是候選，兩個都不成功就停止並 route 至 DA）。背景：第 11 節、第 12.1～12.3 節（DD-SRC-5、DD-SRC-7、SRC-7 的範圍）、第 13 節（CL-SRC-13～15，特別是 CL-SRC-14 (3)）。
- 授權：`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` **D-3**（網路只到氣象署）；派工另限：不帶金鑰、不讀 `.env`、主機只有 `opendata.cwa.gov.tw`。
- 比對對象（唯讀）：`src/moto_copilot/sources/cwa.py`（SRC-7 的 `QUERY_NAMES`、`ENDPOINT`、`_request_url` 與模組說明的值格式）。
- 第 12.4 節沒有列出具體的候選 URL；本 work item 以 `https://opendata.cwa.gov.tw/apidoc/v1`（平台 Swagger UI 所載入的文件位置）為第一候選。第一個 GET 就成功，第二個候選沒有用到。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context）。
- Binding：依 Bindings 第 3.6 節的核對指令掃描本 session 的 `subagents/`；`agentType = gov-executor`、mtime 最新的一份是 `agent-a36073f1b06f46430`，寫本 worklog 之前觀測到 `('claude-opus-5-5', 'high')` 40 則，集合只有一個元素，等於有效 mapping。同一 session 另有並行的 `gov-executor` assignment（`agent-abf16364e4e2acb93`，同樣只有 `('claude-opus-5-5', 'high')`），「哪一份是本 assignment」是依 mtime 與則數的推定；全程的核對以派工者為準。
- 沒有使用任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`），沒有 escalation 或替代。

## 3. Work performed

### 3.1 請求

以 Python 標準函式庫 `urllib.request`（`.venv/Scripts/python.exe -I -X utf8`）送出；沒有瀏覽器、沒有 web search；opener 不含 `HTTPCookieProcessor`（沒有 cookie）；沒有任何憑證、沒有授權碼、沒有讀 `.env`；重新導向不自動跟隨（自訂 handler 只印出主機與路徑後拒絕）；header 只有 `Accept` 與一個不含個人資訊的通用 User-Agent（`Mozilla/5.0 (compatible; open-data-fetch)`）。腳本在 repo 之外的 session scratchpad（`.../scratchpad/apidoc-scripts/`），從該資料夾執行；下載的檔以參數傳入。

| # | 請求 | 結果 |
| --- | --- | --- |
| 1 | `GET https://opendata.cwa.gov.tw/apidoc/v1`（2026-11-28T12:36:49+08:00；沒有查詢字串） | **HTTP 200**，`Content-Type: text/yaml; charset=UTF-8`；沒有 `Set-Cookie`；沒有重新導向；`Last-Modified: Wed, 30 Sep 2026 01:19:27 GMT`；回應的 `Date` 是 Sat, 28 Nov 2026 04:36:49 GMT。exit 0 |

**接觸的主機**：只有 `opendata.cwa.gov.tw`，共 1 個 GET（上限 2）。

### 3.2 檔的事實（離線）

| 項目 | 內容 |
| --- | --- |
| 位置（repo 之外，不在任何 git repository 之內，不進 git） | `D:/nchu/2026/AIoT/git_repository/cwa-probe-raw/apidoc/apidoc-v1.yaml` |
| 大小 | **306,587 bytes** |
| SHA-256 | **`7147380d31e1537ef780941e18c6a0cfc0602be92f76f380172b621fe0653487`** |
| 格式 | **Swagger 2.0 的 YAML**（不是 JSON：嚴格 JSON 解析失敗，與 `text/yaml` 一致）；UTF-8、沒有 BOM、沒有 CRLF；`basePath: /api`、82 個 path，形式 `/v1/rest/datastore/<dataset_id>`（與 `cwa.py` 的 `ENDPOINT` `https://opendata.cwa.gov.tw/api/v1/rest/datastore/` 一致） |
| 命名 | 寫出時名為 `apidoc-v1.json`；確認是 YAML 之後改名為 `apidoc-v1.yaml`（同一內容，改名後重算的 SHA-256 相同） |

`cwa-probe-raw/` 是 D-18 的保存位置（第 12.4 節指定）；新建子資料夾 `apidoc/`，與既有的 `run1/`、`run2/` 分開。`git -C D:/nchu/2026/AIoT/git_repository/cwa-probe-raw rev-parse --show-toplevel` 為 `fatal: not a git repository`（rc 128）。

### 3.3 發現（只記參數名稱、格式與資料集代號）

**發現 1：查詢參數（文件中每個 path 的 `parameters`）**

| 參數（SRC-7 的寫法） | `F-D0047-089`（3 天）、`F-D0047-091`（1 週） | 鄉鎮層級 `F-D0047-021`、`-023`（以及 001～087 的單號） | `A-B0062-001` |
| --- | --- | --- | --- |
| `locationName` | **沒有**；文件的名稱是 **`LocationName`**（array of string；089／091 的 enum 是 22 個縣市名） | **沒有**；文件是 **`LocationName`**（鄉鎮名稱，依文件所引的「全臺縣市鄉鎮對照表」） | 沒有 |
| `elementName` | **沒有**；文件是 **`ElementName`**（array；089 的 enum 含 `3小時降雨機率`，091 含 `12小時降雨機率`） | **沒有**；文件是 **`ElementName`**（021 含 `3小時降雨機率`，023 含 `12小時降雨機率`） | 沒有（相近的是 `parameter`，enum 含 `EndCivilTwilightTime`） |
| `timeFrom`、`timeTo` | 有；string，格式「`yyyy-MM-ddThh:mm:ss`」，pattern `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$` | 有；同左 | 有；**格式「`yyyy-MM-dd`」**，pattern `^\d{4}-\d{2}-\d{2}$`；與 `Date` 同用時失效；合併使用時最多 180 天 |
| `Date` | 沒有 | 沒有 | 有；array of string，格式「`yyyy-MM-dd`」，pattern `^\d{4}-\d{2}-\d{2}$`，`maxItems: 180` |
| `CountyName` | 沒有 | 沒有 | 有；array of string，enum 是 22 個縣市名 |
| `limit`、`offset` | 有；`type: number`、`format: int` | 有；同左 | 有；同左 |

其他：每個 path 都列 `Authorization`（`in: query`，required）與 `format`（enum `JSON`、`XML`）；預報另有 `sort`、`StartTime`、`DataTime`（3 天）；`A-B0062-001` 另有 `parameter`、`sort`。文件中沒有任何 `collectionFormat`（Swagger 2.0 的預設是 `csv`，即逗號分隔；這是規格的預設，不是伺服器行為的證據）。全文件中 `LocationName` 48 處、`locationName` 3 處（只在 `F-C0032-001`、`O-A0006-002`、`W-C0033-001`、`W-C0033-002`），`ElementName` 47 處、`elementName` 2 處：同一平台不同資料集的參數大小寫不同。

**發現 2：鄉鎮層級預報資料集的代號**

文件中 `F-D0047-001`～`F-D0047-087`（單號）的 summary 是「鄉鎮天氣預報-<縣市>未來3天天氣預報」／「…未來1週天氣預報」，description 是「臺灣各鄉鎮市區未來3天(逐3小時)及未來1週天氣預報」；`LocationName` 是鄉鎮名稱。

| 縣市 | 3 天（逐 3 小時） | 1 週 |
| --- | --- | --- |
| **南投縣** | **`F-D0047-021`** | **`F-D0047-023`** |
| 宜蘭縣 | `F-D0047-001` | `F-D0047-003` |
| 桃園市 | `F-D0047-005` | `F-D0047-007` |
| 新竹縣 | `F-D0047-009` | `F-D0047-011` |
| 苗栗縣 | `F-D0047-013` | `F-D0047-015` |
| 彰化縣 | `F-D0047-017` | `F-D0047-019` |
| 雲林縣 | `F-D0047-025` | `F-D0047-027` |
| 嘉義縣 | `F-D0047-029` | `F-D0047-031` |
| 屏東縣 | `F-D0047-033` | `F-D0047-035` |
| 臺東縣 | `F-D0047-037` | `F-D0047-039` |
| 花蓮縣 | `F-D0047-041` | `F-D0047-043` |
| 澎湖縣 | `F-D0047-045` | `F-D0047-047` |
| 基隆市 | `F-D0047-049` | `F-D0047-051` |
| 新竹市 | `F-D0047-053` | `F-D0047-055` |
| 嘉義市 | `F-D0047-057` | `F-D0047-059` |
| 臺北市 | `F-D0047-061` | `F-D0047-063` |
| 高雄市 | `F-D0047-065` | `F-D0047-067` |
| 新北市 | `F-D0047-069` | `F-D0047-071` |
| 臺中市 | `F-D0047-073` | `F-D0047-075` |
| 臺南市 | `F-D0047-077` | `F-D0047-079` |
| 連江縣 | `F-D0047-081` | `F-D0047-083` |
| 金門縣 | `F-D0047-085` | `F-D0047-087` |

另有：`F-D0047-089`／`-091` 的 summary 是「鄉鎮天氣預報-臺灣未來3天／1週天氣預報」，但 `LocationName` 的 enum 是 22 個縣市，與 E-1、E-2 的縣市層級一致；`F-D0047-093`「全臺灣各鄉鎮市區預報資料」以 `locationId`（文件：001～091 的單號，最多 5 個）一次查多個縣市的鄉鎮資料。E2 路線實際經過哪些縣市不在本 work item 的輸入中，所以列出全部 22 組；南投縣以外要用哪幾組由 DA 決定。

**發現 3：`A-B0062-001` 的日期範圍**

- **支援**，有兩種寫法：(a) `Date`：`yyyy-MM-dd` 的陣列，最多 180 個；(b) `timeFrom`／`timeTo`：`yyyy-MM-dd`，從 `timeFrom` 到 `timeTo`，最多 180 天（超過時只回傳 `timeFrom` 之後 180 天）；兩者同用時 `timeFrom`／`timeTo` 失效。
- DD-SRC-7 的 2026-12-01～2027-01-31 是 62 天：(a) 恰為 62 個日期 ≤ 180；(b) 62 天 ≤ 180。
- 文件說兩者都不給時「預設會回傳內容中最初180筆的資料」：E-4 的預設回應 2025-01-01～2025-06-29 恰為 180 天，與此一致。資料集中是否已有 2026-12、2027-01 的資料：**NOT VERIFIED**（由 W-SRC-PROBE-2 核對）。

## 4. 執行的指令與 exit code

在 repo 之外的 `.../scratchpad/apidoc-scripts/` 執行（Git Bash）：

| 指令 | exit code | HTTP |
| --- | --- | --- |
| `.venv/Scripts/python.exe -I -X utf8 fetch.py https://opendata.cwa.gov.tw/apidoc/v1 <cwa-probe-raw>/apidoc/apidoc-v1.json` | 0 | 200 |
| `.venv/Scripts/python.exe -I -X utf8 probe1.py <檔>`（離線：BOM、CRLF、JSON 與否） | 0 | — |
| `mv apidoc-v1.json apidoc-v1.yaml`；`sha256sum`；`wc -c` | 0 | — |
| `grep`／`sed`／`awk` 於該檔（離線：path、summary、參數區塊） | 0 | — |
| `.venv/Scripts/python.exe -I -X utf8 table.py <檔>`（離線：每個 `F-D0047` 與 `A-B0062-001` 的參數名稱與 `timeFrom` 的 pattern） | 0 | — |
| Bindings 第 3.6 節的核對指令（本 session 的 `subagents/`） | 0 | — |

## 5. Artifacts

| 產物 | 位置 | 識別 |
| --- | --- | --- |
| API 說明文件（公開，不進 git） | `D:/nchu/2026/AIoT/git_repository/cwa-probe-raw/apidoc/apidoc-v1.yaml` | 306,587 bytes；SHA-256 `7147380d31e1537ef780941e18c6a0cfc0602be92f76f380172b621fe0653487` |
| 本 worklog | `docs/governance/records/worklog/20261128-src-apidoc.md` | 本機 commit（`git commit --only`）；沒有 push |

沒有修改任何程式、測試、`DESIGN.md`、`README.md` 或其他文件；沒有讀 `cwa-probe-raw/run1/`、`run2/` 的既有原始回應。

## 6. Decisions and assumptions；與 SRC-7 的比對

**決定**

- 第一候選 URL 的選擇見第 1 節；成功之後不再送第二個 GET。
- 檔以實際格式（YAML）命名。
- 解讀只用文件本身；伺服器的實際行為（大小寫、`:` 是否需編碼、陣列的寫法）都不是本 work item 能驗證的事，寫 NOT VERIFIED。

**與 SRC-7（`cwa.py` 的 `QUERY_NAMES` 與值格式）的比對**

| # | 項目 | 結論 |
| --- | --- | --- |
| **M-1** | `locationName`、`elementName`（SRC-1 起的名稱，SRC-7 沿用）對 `F-D0047-089`、`-091` 與鄉鎮層級的 `F-D0047-0xx` | **Mismatch**：文件的名稱是 `LocationName`、`ElementName`（首字大寫）。伺服器是否區分大小寫 NOT VERIFIED；但 W-SRC-PROBE 的 E-3（`locationName=南投縣,仁愛鄉` 沒有作用，回應涵蓋 22 縣市）與「區分大小寫、未知的參數被忽略」的讀法一致（推測，未驗證）。W-SRC-PROBE-2 的南投縣鄉鎮請求若以 `location_names=("仁愛鄉",)` 送出，會寫成 `locationName=`，可能同樣沒有作用而得到全縣的回應。**停止條件（CL-SRC-14 (3)），route 至 DA** |
| **M-2** | `time_from`／`time_to`（`YYYY-MM-DDThh:mm:ss`）對 `A-B0062-001` | **Mismatch**：該資料集的 `timeFrom`／`timeTo` 是 `yyyy-MM-dd`（正是 CL-SRC-14 (3) 所舉的例子），SRC-7 的封閉語法寫不出這個形式。**不擋** DD-SRC-7 的取得：`Date`（`yyyy-MM-dd`，逗號連接）與文件一致，62 個日期 ≤ 文件的 180、= SRC-7 的 `MAX_DATES`。用哪一個參數由 DA 決定；**route 至 DA** |
| 一致 | `timeFrom`／`timeTo` 對預報資料集 | 名稱與格式 `yyyy-MM-ddThh:mm:ss` 都與 SRC-7 相同 |
| 一致 | `Date`、`CountyName` 對 `A-B0062-001` | 名稱相同；`Date` 的格式 `yyyy-MM-dd` 相同；陣列以逗號連接與 Swagger 2.0 的預設 `csv` 一致（伺服器行為 NOT VERIFIED） |
| 一致 | `limit`、`offset` | 三種資料集都有，整數；文件沒有寫上限，SRC-7 的 1～10,000 較嚴格 |
| 一致 | `format=JSON`、endpoint | `format` 的 enum 含 `JSON`；`basePath` `/api`＋`/v1/rest/datastore/<id>` 與 `ENDPOINT` 相同 |
| 非 mismatch | `Date`、`CountyName` 在預報資料集中沒有列出 | SRC-7 沒有把參數綁定到資料集；呼叫者不得對預報資料集使用它們（DA 寫定 W-SRC-PROBE-2 的請求時注意） |
| 非 mismatch | `Authorization` 在文件中是 `in: query` | SRC-1 放在 header，E-5 已證實被接受；CL-SRC-3 禁止放進 URL。不改 |
| 非 mismatch | 文件另有的參數（`sort`、`StartTime`、`DataTime`、`parameter`、`locationId`） | 不在 SRC-7 的範圍，DD-SRC-6／DD-SRC-7 不需要 |
| NOT VERIFIED | `timeFrom` 值中的 `:` 不編碼（D-60-5） | 文件沒有說明；由 W-SRC-PROBE-2 核對 |

## 7. Verification

| 項目 | 結果 |
| --- | --- |
| 網路只到允許的主機、GET 次數 ≤ 2 | 是：只有 `opendata.cwa.gov.tw`，1 個 GET；沒有重新導向 |
| 沒有 cookie、憑證、授權碼、`.env` | 是：opener 沒有 cookie 處理；回應沒有 `Set-Cookie`；URL 沒有查詢字串；沒有讀 `.env` |
| 檔在 repo 之外、不在任何 git repository 之內 | 是（第 3.2 節） |
| 檔的雜湊 | `fetch.py` 寫出時計算的 SHA-256 與改名後 `sha256sum` 的結果相同 |
| 發現的出處 | 每一項都由離線的 `grep`／`sed`／`table.py` 在該檔中直接讀到；本 worklog 只引用參數名稱、格式、pattern、資料集代號與 summary 的短句 |
| 沒有讀 `data/`、沒有執行 `experiments/` 的腳本、沒有改程式 | 是 |
| 未執行 | 任何帶金鑰的請求（屬 W-SRC-PROBE-2）；pytest（沒有程式變更，不適用） |

## 8. Audit status

Lightweight；依 Bindings 第 5 節，**完成且依 policy 未要求 independent audit**。派工沒有標示高風險類別，acceptor 與 DA 沒有要求 audit。

## 9. Remaining work 與 concerns

- 鄉鎮層級的代號、SRC-4 的 `level` 對照，依第 12.4 節在 W-SRC-PROBE-2 之後以 CL 寫定（DA）。
- **C-1（DA，停止條件）**＝M-1：預報的地點與元素參數，文件是 `LocationName`／`ElementName`，SRC-7 送 `locationName`／`elementName`；W-SRC-PROBE-2 的鄉鎮請求在 DA 以 clarification 或修正處理之前不應送出。
- **C-2（DA）**＝M-2：`A-B0062-001` 的 `timeFrom`／`timeTo` 是 `yyyy-MM-dd`，SRC-7 寫不出；`Date`（62 個日期）可用。請 DA 寫定 W-SRC-PROBE-2 用 `Date`，或另行修改 SRC-7。
- **C-3（DA）**：鄉鎮層級的資料集存在（發現 2），所以第 12.6 節的條件式問題 S2-2 **不觸發**。
- **C-4（DA）**：E2 路線經過哪些縣市不在本 work item 的輸入中；第 3.3 節列出全部 22 組代號，選用哪幾組（或用 `F-D0047-093` 的 `locationId`）由 DA 決定。
- C-5（說明）：`A-B0062-001` 是否已有 2026-12～2027-01 的資料、`:` 是否需編碼、陣列以逗號連接是否被接受，都 NOT VERIFIED，由 W-SRC-PROBE-2 核對。
- C-6（說明）：第 12.4 節寫的是「OpenAPI／Swagger 的 JSON」，實際取得的是 Swagger 2.0 的 YAML；內容即該文件，不影響用途。
