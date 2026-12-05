# Worklog — W-SRC-STATIONS：中油加油站資料（data.gov.tw dataset 6065）的一次下載（Lightweight）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-SRC-STATIONS（SPEC-SRC v1 第 5.5 節；Lightweight） |
| 狀態 | **完成**：資料檔已下載一次（HTTP 200，exit 0），放在 repo 之外；只記錄檔的事實。完成且依 policy 未要求 independent audit（見第 8 節） |
| 日期 | 2026-11-28 |
| Subject | branch `oc1-run7-e2`；起始 HEAD `0d1dd6c`；本 work item 只新增本 worklog |
| 派工 | OC-1 Run 7 的 Orchestrator，`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 155 |

## 1. Contract reference

- `docs/governance/records/decisions/derivation-spec-src.md` 第 5.5 節（work item：取得 dataset 6065 的檔一次，放在 repo 之外；只記錄 SHA-256、大小、欄位名稱與筆數；轉換屬 v2 的 SRC-6）；背景：第 1～4 節、第 6 節、第 11 節。
- `DESIGN.md` §5（唯讀）：中油加油站資料，位置與營業時間，data.gov.tw/dataset/6065，存成靜態快照並記錄快照日期；§4.2 規則 2 需要營業時間。
- Acceptor 的授權：`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 5 節 **D-15**（「Agent downloads once (Recommended)」：Agent 下載一次；網路只連 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外；轉換後的站點快照之後放進 git）。原檔的位置 `D:/nchu/2026/AIoT/git_repository/src-stations-raw/`（repo 的同層、repo 之外）由派工指定，依 D-18 的做法與 D-19（同檔第 9 節）的委任。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context）。
- Binding：依 Bindings 第 3.6 節的核對指令掃描本 session 的 `subagents/`；`agentType = gov-executor`、mtime 最新的一份是 `agent-a03e7d3d4b659cbdf`，寫本 worklog 之前觀測到 `('claude-opus-5-5', 'high')` 35 則，集合只有一個元素，等於有效 mapping。同一 session 另有其他 `gov-executor` assignment，「哪一份是本 assignment」是依 mtime 的推定；全程的核對以派工者為準。
- 沒有使用任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`），沒有 escalation 或替代。

## 3. Work performed

所有網路請求都以 Python 標準函式庫 `urllib.request`（`.venv/Scripts/python.exe -I -X utf8`）送出；沒有瀏覽器、沒有 web search；沒有 cookie（opener 不含 `HTTPCookieProcessor`）、沒有任何憑證；重新導向一律不自動跟隨（自訂的 handler 只印出主機與路徑後拒絕）。腳本放在 repo 之外的 session scratchpad（`.../scratchpad/stations-scripts/`），從該資料夾執行；下載的檔以參數傳入，不在下載的資料夾內執行任何程式。

### 3.1 找下載的 URL（data.gov.tw 的公開 API）

| # | 請求 | 結果 |
| --- | --- | --- |
| 1 | `GET https://data.gov.tw/api/v2/rest/dataset/6065`（header 只有 `Accept: application/json`；`urllib` 預設的 User-Agent） | **HTTP 403**，exit 2；沒有內容被使用 |
| 2 | 同一 URL，另加一個通用、不含任何個人資訊的 User-Agent（`Mozilla/5.0 (compatible; open-data-fetch)`） | **HTTP 200**，`application/json`，8,905 bytes，SHA-256 `1e53815d32de00e551cf45eb35958097ee6feb94ad8bf7992687a6286d6c7c87`，exit 0 |

第 2 個請求是 metadata 的重送（不是資料檔的下載）；資料檔「一次」的限制適用於第 3.2 節。metadata 的回應存在 repo 之外（scratchpad 與 `src-stations-raw/dataset-6065-meta.json`，同一個 SHA-256）。之後以離線的程式讀它，只印出資料集的描述欄位與 `distribution` 的格式、URL 的主機與路徑、欄位名稱。

**Metadata 的內容（只記錄派工要求的事實）：**

| 項目 | 內容 |
| --- | --- |
| 資料集標題 | 台灣中油公司加油站服務資訊（英文：Gas Station Service Information）；`identifier` `313504100K-000001`；`type` rawData；`license` 1、`cost` free |
| 提供機關 | 台灣中油（依標題與 `identifier` 的機關代碼前綴 `313504100K`；`publisherOID` `2.16.886.101.20003.20007.20123`）。API 的 metadata 沒有機關名稱的欄位；`dataProvider` 與聯絡人欄位是個人帳號與聯絡資料，不記錄 |
| 日期 | `modifiedDate` **2024-05-24 14:40:15**（資料集的更新日期）；`publishedDate` 2016-01-01；兩個 resource 的 `resourceQualityCheckTime` 2026-09-09；更新頻率：不定期（Irregular updates） |
| Resources | 2 個：(0) XML，Webservice，`https://vipmbr.cpc.com.tw/CPCSTN/STNWebService.asmx/getStationInfo_XML`；(1) **JSON**，`https://vipmbr.cpc.com.tw/openData/getStationInfo`。兩者的描述都是「中油體系加油站地理位置、銷售產品、營業時間、服務項目」，`resourceCharacterEncoding` UTF-8，`resourceAmount` 1964，欄位清單相同；都沒有查詢字串 |

**選擇與理由**：resource (1) JSON。兩者內容相同（同一描述、同一欄位清單、同一筆數），JSON 是派工指定的機器可讀格式之一，而且是站點清單本身（描述即「加油站地理位置…營業時間」）；XML 是 ASMX Webservice 的端點。下載主機 `vipmbr.cpc.com.tw` 是資料集指向的主機（D-15 允許）；它只用於下載本身。metadata 沒有要求登入或金鑰的說明，`resourceRequestMethod` 是空的。

### 3.2 下載（`vipmbr.cpc.com.tw`）

1. 建立 `D:/nchu/2026/AIoT/git_repository/src-stations-raw/`（建立後項目數 0）；`git -C <該資料夾> rev-parse --show-toplevel` 與 `git -C D:/nchu/2026/AIoT/git_repository rev-parse --show-toplevel` 都是 `fatal: not a git repository`（rc 128）：不在任何 git repository 之內。
2. 請求（腳本 `download.py`：目標檔已存在時拒絕；逾時 60 秒；上限 50 MB；不自動跟隨重新導向）：

| # | 請求 | 結果 |
| --- | --- | --- |
| 3 | `GET https://vipmbr.cpc.com.tw/openData/getStationInfo`（2026-11-28T11:17:16+08:00） | **HTTP 301**，重新導向到**同一主機** `vipmbr.cpc.com.tw` 的路徑 `/opendata/getstationinfo`（只差大小寫）。依腳本的設計拒絕跟隨，exit 2；沒有寫出任何檔 |
| 4 | `GET https://vipmbr.cpc.com.tw/opendata/getstationinfo`（2026-11-28T11:17:35+08:00；同樣不跟隨任何重新導向） | **HTTP 200**，`Content-Type: application/json; charset=utf-8`；沒有 `Set-Cookie`；回應的 `Date` 是 Sat, 28 Nov 2026 03:17:49 GMT。寫出 `stations-6065.json`，exit 0 |

第 4 個請求是第 3 個請求的 301 所指向的同一主機的 URL（scheme 沿用 https），不是失敗之後的重試：第 3 個請求沒有取得資料檔。資料檔只成功下載一次；之後沒有任何對 `vipmbr.cpc.com.tw` 的請求。這個判斷列為 concern（第 9 節 C-1）。

### 3.3 檔的事實（離線，`facts.py`：只印出計數、型別與欄位名稱，沒有任何一列的值）

| 項目 | 內容 |
| --- | --- |
| 原檔位置（repo 之外，不進 git） | `D:/nchu/2026/AIoT/git_repository/src-stations-raw/stations-6065.json` |
| 大小 | **1,109,240 bytes** |
| SHA-256 | **`f5fc05519f5e55293c592287f0f7925dcd39e352f8c8fb0e8434b2f989c97e9d`** |
| 編碼 | **UTF-8，沒有 BOM**（嚴格解碼成功；與 `charset=utf-8` 一致）；沒有 CRLF；JSON 中沒有重複鍵的物件 |
| 結構 | 頂層是陣列，每一項是一個物件；所有物件的鍵集合相同（1 種） |
| 筆數 | **1,967**（metadata 的 `resourceAmount` 是 1,964，品質檢查時間 2026-09-09；差 3 筆） |
| 快照日期 | 2026-11-28（下載的日期；回應沒有 `Last-Modified`） |

**欄位名稱（29 個，依檔中的順序）與型別：**

| 欄位 | 型別 | 非空的筆數 |
| --- | --- | --- |
| `站代號` | str | 1,967（相異值 1,967） |
| `類別` | str | 1,967（相異值 3） |
| `站名` | str | 1,967 |
| `縣市` | str | 1,967（相異值 22） |
| `鄉鎮區` | str | 1,934（33 筆是空的） |
| `地址` | str | 1,967 |
| `電話` | str | 1,967 |
| `服務中心` | str | 1,967 |
| `營業中` | str | 1,967（相異值 2） |
| `國道高速公路` | int | 1,967（相異值 2） |
| `無鉛92`、`無鉛95`、`無鉛98`、`酒精汽油`、`煤油`、`超柴`、`會員卡`、`刷卡自助`、`自助柴油站`、`電子發票`、`悠遊卡`、`一卡通`、`HappyCash` | int | 各 1,967（各相異值 2） |
| `經度`、`緯度` | float（各有 1 筆是 int） | 各 1,967 |
| `營業時間` | str | **1,967（相異值 89）** |
| `洗車類別` | str | 268 |
| `etag申裝儲值時間` | str | 59 |
| `保養間時間` | str | 69 |

欄位清單與 metadata 的 `resourceField` 相同。

## 4. 執行的指令與 exit code

在 repo 之外的 `.../scratchpad/stations-scripts/` 執行（Git Bash）：

| 指令 | exit code | HTTP |
| --- | --- | --- |
| `.venv/Scripts/python.exe -I meta.py <scratchpad>/stations-meta/dataset-6065-meta.json`（第一次） | 2 | 403 |
| 同上，加通用 User-Agent（第二次） | 0 | 200 |
| `.venv/Scripts/python.exe -I -X utf8 show_meta.py <metadata 檔>`（離線） | 0 | — |
| `.venv/Scripts/python.exe -I -X utf8 download.py D:/nchu/2026/AIoT/git_repository/src-stations-raw/stations-6065.json`（URL `/openData/getStationInfo`） | 2 | 301 |
| 同上（URL 換成 301 指向的 `/opendata/getstationinfo`） | 0 | 200 |
| `.venv/Scripts/python.exe -I -X utf8 facts.py <原檔>`（離線） | 0 | — |
| `sha256sum`、`wc -c`（`src-stations-raw/` 的兩個檔） | 0 | — |

**接觸的主機**：`data.gov.tw`（2 個請求：403、200）、`vipmbr.cpc.com.tw`（2 個請求：301、200）。沒有其他主機。

## 5. Artifacts

| 產物 | 位置 | 識別 |
| --- | --- | --- |
| 原檔（公開資料，不進 git） | `D:/nchu/2026/AIoT/git_repository/src-stations-raw/stations-6065.json` | 1,109,240 bytes；SHA-256 `f5fc05519f5e55293c592287f0f7925dcd39e352f8c8fb0e8434b2f989c97e9d` |
| Metadata 的回應（公開資料，不進 git；出處與日期的依據） | `D:/nchu/2026/AIoT/git_repository/src-stations-raw/dataset-6065-meta.json` | 8,905 bytes；SHA-256 `1e53815d32de00e551cf45eb35958097ee6feb94ad8bf7992687a6286d6c7c87` |
| 本 worklog | `docs/governance/records/worklog/20261128-src-stations.md` | 本機 commit（`git commit --only`）；沒有 push |

沒有修改任何程式、測試、`DESIGN.md`、`README.md` 或其他文件。

## 6. Decisions and assumptions

- 選 JSON resource 的理由見第 3.1 節。
- metadata 的 403 之後加通用 User-Agent 重送：不含個人資訊，不是憑證；只用於 metadata（資料檔的請求同樣帶這個 User-Agent）。
- 301 指向同一主機、只差路徑大小寫：以一個請求取得它所指的 URL，視為同一次下載，不是重試（C-1）。
- Metadata 的回應另存一份到 `src-stations-raw/`，因為 session 的 scratchpad 可能被清理，而 SRC-6 需要出處與日期。

## 7. Verification

| 項目 | 結果 |
| --- | --- |
| 原檔在 repo 之外、不在任何 git repository 之內 | 是（第 3.2 節第 1 項） |
| 原檔的雜湊 | `download.py` 寫出時計算的 SHA-256 與 `facts.py`、`sha256sum` 的結果相同 |
| 網路只到允許的主機 | 是：`data.gov.tw`、`vipmbr.cpc.com.tw`（資料集指向的下載主機）；沒有跟隨任何自動重新導向 |
| 沒有 cookie、憑證、查詢字串 | 是（opener 沒有 cookie 處理；資料檔的回應沒有 `Set-Cookie`；兩個下載 URL 都沒有查詢字串） |
| 沒有站點的列、地址或座標進入 repo 或本 worklog | 是：本 worklog 只有欄位名稱、型別與計數 |
| 未執行 | pytest（沒有程式變更，不適用）；SRC-6 的轉換（不在本 work item） |

## 8. Audit status

Lightweight；依 Bindings 第 5 節，**完成且依 policy 未要求 independent audit**。派工沒有標示高風險類別，acceptor 與 DA 沒有要求 audit。

## 9. Remaining work 與 concerns

- **轉換成 FP-1／FU-6 的站點快照屬 v2 的 SRC-6**（`derivation-spec-src.md` DD-SRC-1、第 5.5 節），不在本 work item；由 DA 以 v2 derive。
- C-1（給派工者）：資料檔的第一個請求得到同一主機的 301，第二個請求取得它所指的 URL。資料檔只成功下載一次，但對下載主機送了 2 個請求；派工者若認為這超出「no retry」，請記錄並 route。
- C-2（給 DA，SRC-6）：**營業時間是有的**：`營業時間` 欄位在 1,967 筆都非空，相異值 89 種；格式（是否可解析成時段、是否有 24 小時或公休的寫法）NOT VERIFIED，本 work item 沒有讀值。FU-6 的解析規則與無法解析時的 UNKNOWN 由 v2 決定。
- C-3（給 DA，SRC-6）：`營業中` 是有 2 種值的字串欄位，語義（例如是否歇業）NOT VERIFIED；快照是否排除非營業的站由 v2 決定。
- C-4（給 DA，SRC-6／FP-2）：`國道高速公路` 是 0／1 型的 int 欄位（相異值 2），可能是 FP-2「國道服務區的加油站不投影」所依的欄位；NOT VERIFIED。
- C-5（給 DA，SRC-6）：`經度`、`緯度` 各有 1 筆是 int 而不是 float（可能是 0 或缺值的佔位）；`鄉鎮區` 有 33 筆是空的。v2 的檢查要處理它們。
- C-6（給 DA，SRC-6）：檔的筆數 1,967 與 metadata 的 1,964 不同；快照記錄的是檔本身的筆數與 SHA-256。`station_snapshot_version`（CL-RTE-5 第 3 項）可以以原檔的 SHA-256 為依據，由 v2 決定。
- C-7（給 DA）：metadata 的 `license` 是代碼 1，`notes` 的授權說明指向 `https://data.gov.tw/license`；代碼 1 對應的條款名稱 NOT VERIFIED（沒有讀該頁）；快照放進 git 時的出處標示由 v2 決定。
