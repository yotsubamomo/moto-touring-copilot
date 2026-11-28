# Worklog — W-RTE-TOWN-FETCH：國土測繪中心「鄉鎮市區界線(TWD97經緯度)」（data.gov.tw dataset 7441）的一次下載（Lightweight）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-RTE-TOWN-FETCH（SPEC-WX v1 第 7 節；Lightweight） |
| 狀態 | **完成**：界線檔（SHP，ZIP）已下載一次（HTTP 200，沒有重新導向），放在 repo 之外；只記錄檔的事實。完成且依 policy 未要求 independent audit（見第 8 節） |
| 日期 | 2026-11-28 |
| Subject | branch `oc1-run7-e2`；派工時的 HEAD `d392aa1`，開始工作時的 HEAD `75f1b79`（Run 7 record 的派工事件）；本 work item 只新增本 worklog |
| 派工 | OC-1 Run 7 的 Orchestrator，`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 168 |

## 1. Contract reference

- `docs/governance/records/decisions/derivation-spec-wx.md` 第 7 節 W-RTE-TOWN-FETCH 列（S1～S6、網路範圍、記錄項目、停止條件、最多 4 個 GET）；背景：第 1～6 節（特別是 DD-WX-10、DD-WX-11、6.2 WX-2）。
- Acceptor 的授權：`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 10 節 **D-20**（D-19 委任，S2-1 (A)）：Agent 下載一次；網路只連 `data.gov.tw` 與該資料集指向的下載主機；原檔存在 repo 之外、與 repo 同一層的 `../src-boundary-raw/`；不進 git；授權依資料集的條款記錄。
- 做法的先例：`docs/governance/records/worklog/20261128-src-stations.md`（`urllib.request`、沒有 cookie 與憑證、不自動跟隨重新導向、通用 User-Agent）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` subagent，fresh context）。
- Binding：依 Bindings 第 3.6 節的核對指令掃描本 session（`4aa33b53-…`）的 `subagents/`；`agentType = gov-executor`、mtime 最新的一份是 `agent-a6f7080f98c99db67`，寫本 worklog 之前觀測到 `('claude-opus-5-5', 'high')` 37 則，集合只有一個元素，等於有效 mapping。同一 session 另有其他 `gov-executor` assignment（例如 `agent-a38c3fdb03324f1d4`，126 則，同一 mapping），「哪一份是本 assignment」是依 mtime 與則數的推定；全程的核對以派工者為準。
- 沒有使用任何 bounded assignment（`gov-investigator`、`gov-bounded-worker`），沒有 escalation 或替代。

## 3. Work performed

所有網路請求都以 Python 標準函式庫 `urllib.request`（`.venv/Scripts/python.exe -I -X utf8`）送出；沒有瀏覽器、沒有 web search；opener 不含 `HTTPCookieProcessor`（兩個主機的回應都有 `Set-Cookie`，沒有儲存也沒有回送）；沒有任何憑證；重新導向一律不自動跟隨（自訂的 handler 只印出主機與路徑後拒絕；本次沒有發生重新導向）。腳本放在 repo 之外的 session scratchpad（`.../scratchpad/town-scripts/`），從該資料夾執行；下載的檔以參數傳入，不在下載的資料夾內執行任何程式。

**User-Agent**：三個請求都帶通用、不含個人資訊的 User-Agent `Mozilla/5.0 (compatible; open-data-fetch)`，沒有先以 `urllib` 預設的 User-Agent 試送。依據：同日的先例中 `data.gov.tw` 拒絕了預設的 User-Agent（W-SRC-STATIONS 第 3.1 節請求 1，HTTP 403）；在 4 個 GET 的上限內省下一個請求（C-4）。

### 3.1 資料集的說明（`data.gov.tw` 的公開 API）

| # | 請求 | 結果 |
| --- | --- | --- |
| 1 | `GET https://data.gov.tw/api/v2/rest/dataset/7441`（2026-11-28T12:03:35+08:00；`Accept: application/json`） | **HTTP 200**，`application/json`，2,587 bytes，SHA-256 `bf4522b054569efad85d9251f57c4799285b626cb27f5a022e6ed3661d21d9ec` |

資料集代號 7441 是本 Executor 依已知的 data.gov.tw 資料集編號送出的請求；回應的 `title` 與派工的候選完全相同，所以代號由回應確認（derivation 寫的「資料集代號 NOT VERIFIED」由此解除）。之後以離線的程式讀它，只印出描述欄位與 `distribution`；`dataProvider` 與 `publisherContact*` 欄位沒有印出也沒有記錄（`en` 子物件中的同類聯絡欄位在離線檢視時出現在輸出中，未寫進任何檔）。

| 項目 | 內容 |
| --- | --- |
| 資料集標題 | **鄉鎮市區界線(TWD97經緯度)**（英文：Township boundary (TWD97 latitude and longitude)）；`datasetId` 7441；`type` api；描述「我國各鄉(鎮、市、區)行政區域界線圖資」 |
| 提供機關 | API 的 metadata 沒有機關名稱的欄位；`publisherOID` `2.16.886.101.20003.20001.20053`。ZIP 內附的 ISO 19115 metadata（`TW-07-301000100G-614001.xml`）的 `CI_ResponsibleParty`：**內政部國土測繪中心**圖資供應管理科（distributor）、內政部地政司（custodian）、一家民間公司（originator）。與派工的「國土測繪中心」一致 |
| 日期 | `modifiedDate` **2025-12-24 13:40:01**（資料集的更新日期）；`publishedDate` 2015-10-07；resource 的 `resourceQualityCheckTime` 2026-03-01；更新頻率：不定期（Irregular updates）。內附 metadata 的 `dateStamp` 2025-03-18；檔名的版本 `1140318`（民國 114-03-18） |
| 授權 | `license` **代碼 1**；`cost` free；`notes` 空白 |
| Resources | **只有 1 個**：`resourceFormat` SHP，`resourceCharacterEncoding` UTF-8，描述「鄉(鎮、市、區)界線(TWD97經緯度)SHP格式」；`resourceDownloadUrl` 主機 `www.tgos.tw`，路徑 `/tgos/VirtualDir/Product/3fe61d4a-ca23-4f45-8aca-4a536f40f290/鄉(鎮、市、區)界線1140318.zip`，沒有查詢字串；`resourceField`：`TOWNID`、`TOWNCODE`、`COUNTYNAME`、`TOWNNAME`、`TOWNENG`、`COUNTYID`、`COUNTYCODE`；`resourceRequestMethod` 空白；沒有要求登入或金鑰的說明 |
| 相關網址 | `relatedUrl` 指向 `www.tgos.tw` 的 TGOS metadata 頁（沒有請求） |

**選擇與理由**：唯一的 resource（SHP，ZIP）。資料集標題與 resource 描述都是 TWD97 經緯度；`.prj` 在下載後確認是地理座標（第 3.3 節），S2 的停止條件不成立。下載主機 `www.tgos.tw` 是資料集指向的主機（D-20 允許），只用於下載本身。

### 3.2 下載（`www.tgos.tw`）

1. 建立 `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/`（建立前不存在；建立後項目數 0）；`git -C <該資料夾> rev-parse --show-toplevel` 與 `git -C D:/nchu/2026/AIoT/git_repository rev-parse --show-toplevel` 都是 `fatal: not a git repository`（rc 128）：不在任何 git repository 之內。
2. 請求（腳本 `download.py`：URL 取自 metadata 並核對 scheme、主機與沒有查詢字串；路徑以 `urllib.parse.quote` 編碼；目標檔已存在時拒絕；逾時 120 秒；上限 300 MB；不自動跟隨重新導向；沒有重試）：

| # | 請求 | 結果 |
| --- | --- | --- |
| 2 | `GET https://www.tgos.tw/tgos/VirtualDir/Product/3fe61d4a-ca23-4f45-8aca-4a536f40f290/鄉(鎮、市、區)界線1140318.zip`（2026-11-28T12:04:25+08:00） | **HTTP 200**，`Content-Type: application/x-zip-compressed`，`Content-Length` 12,801,023，`Last-Modified: Thu, 10 Apr 2025 06:23:04 GMT`，`ETag "1dba9e104e4c7ff"`，回應的 `Date` Sat, 28 Nov 2026 04:04:25 GMT；沒有 `Content-Encoding`。寫出 `town-boundary-7441.zip`，exit 0 |

資料檔只下載一次；之後沒有任何對 `www.tgos.tw` 的請求。

### 3.3 檔的事實（離線；只印出名稱、計數、型別與檔頭，沒有任何一列的值或座標）

| 項目 | 內容 |
| --- | --- |
| 原檔位置（repo 之外，不進 git） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-boundary-7441.zip` |
| 大小 | **12,801,023 bytes**（等於 `Content-Length`） |
| SHA-256 | **`c5dc6c0f9a8cc1aad6758a0a6fb81b203718b37f42c5aa8e684262ca24a7d9dd`** |
| 格式 | ZIP（`file`：Zip archive data；`zipfile.testzip()` 沒有錯誤）；18 個成員，都在根目錄，沒有子目錄；成員名稱都沒有 UTF-8 旗標（`flag_bits & 0x800` 為 0），中文名稱以 cp950 解碼 |
| 快照日期 | 2026-11-28（下載的日期） |

**ZIP 成員**（名稱、解壓後大小；S4 以 `python -I` 的 `zipfile` 讀出，先檢查全部名稱：沒有絕對路徑、`..`、磁碟代號、反斜線或子目錄，再寫到新建的 `src-boundary-raw/extracted-town-boundary-7441/`；沒有執行任何內容）：

| 成員 | bytes |
| --- | --- |
| `TOWN_MOI_1140318.shp` | 18,402,100 |
| `TOWN_MOI_1140318.shx` | 3,044 |
| `TOWN_MOI_1140318.dbf` | 35,218 |
| `TOWN_MOI_1140318.prj` | 148 |
| `TOWN_MOI_1140318.CPG` | 5 |
| `TOWN_MOI_1140318.sbn` | 108 |
| `TOWN_MOI_1140318.sbx` | 108 |
| `TOWN_MOI_1140318.shp.xml` | 13,120 |
| `Town_Majia_Sanhe.shp` | 46,432 |
| `Town_Majia_Sanhe.shx` | 108 |
| `Town_Majia_Sanhe.dbf` | 353 |
| `Town_Majia_Sanhe.prj` | 148 |
| `Town_Majia_Sanhe.CPG` | 5 |
| `Town_Majia_Sanhe.sbn` | 132 |
| `Town_Majia_Sanhe.sbx` | 116 |
| `Town_Majia_Sanhe.shp.xml` | 1,528 |
| `TW-07-301000100G-614001.xml` | 30,694 |
| `修正清單_11403.xlsx` | 13,137 |

**兩組 shapefile 的檔頭**（`facts.py`）：

| 項目 | `TOWN_MOI_1140318` | `Town_Majia_Sanhe` |
| --- | --- | --- |
| `.CPG` 的內容 | `UTF-8` | `UTF-8` |
| `.prj` | `GEOGCS["GCS_TWD97[2020]"]`，`DATUM["D_TWD_1997"]`，單位 `Degree`；沒有 `PROJCS`（**地理座標，經緯度**） | 與左欄相同（兩個 `.prj` 的 SHA-256 相同） |
| SHP | file code 9994、version 1000、檔長與檔頭一致；shape type **5**（Polygon），每一筆記錄的 shape type 都是 5 | 同左 |
| 記錄數 | SHP **368**、SHX **368**、DBF **368** | SHP 1、SHX 1、DBF 1 |
| DBF | dBASE III（version byte `0x03`）；最後更新 2025-03-21；檔頭 257 bytes、每筆 95 bytes，檔長與「檔頭＋筆數×每筆」一致；language driver `0x00` | dBASE III；最後更新 2023-03-08；其餘同左 |

**DBF 欄位**（兩組相同；名稱、型別、長度、小數位）：`TOWNID` C 8 0、`TOWNCODE` C 12 0、`COUNTYNAME` C 12 0、`TOWNNAME` C 12 0、`TOWNENG` C 39 0、`COUNTYID` C 3 0、`COUNTYCODE` C 8 0。與 metadata 的 `resourceField` 相同（同一順序）。

**S5 的停止條件**：主檔的記錄數 368 在 300～400 之內（也等於 derivation 寫的 368，該數字本身仍是派工時的 NOT VERIFIED 值，這裡只是計數相符）；授權是開放授權（第 3.4 節）。兩者都不成立停止條件。

### 3.4 授權

| # | 請求 | 結果 |
| --- | --- | --- |
| 3 | `GET https://data.gov.tw/license`（2026-11-28T12:06:03+08:00） | **HTTP 200**，`text/html;charset=utf-8`，484,470 bytes，SHA-256 `c80434b908fd228eed8496e5df86991e0a1e70cc576781ce5fd30a68cb036267`；只印出 `<title>`、`<h1>`、`<h2>` |

- 該頁的 `<h2>`：**政府資料開放授權條款－第1版**；授權網址 **`https://data.gov.tw/license`**。
- 資料集 metadata 的 `license` 是代碼 `1`，`notes` 空白；代碼 1 對應該頁的條款，是依平台的預設條款與先例（W-SRC-STATIONS C-7 的同一代碼）推定，**metadata 中沒有直接寫出條款名稱或網址**（C-3）。
- ZIP 內附 metadata 的 `useConstraints`／`accessConstraints` 是 `otherRestrictions`，`otherConstraints` 寫明一般民眾、民間企業、學術與政府單位都可以「自由瀏覽/自由下載」；`resourceConstraints` 是 unclassified。沒有需要申請的條件。

**接觸的主機**：`data.gov.tw`（2 個請求：200、200）、`www.tgos.tw`（1 個請求：200）。共 3 個 GET（上限 4）。沒有其他主機。

## 4. 執行的指令與 exit code

在 repo 之外的 `.../scratchpad/town-scripts/` 執行（Git Bash）：

| 指令 | exit code | HTTP |
| --- | --- | --- |
| `.venv/Scripts/python.exe -I -X utf8 meta.py <scratchpad>/town-meta/dataset-7441-meta.json` | 0 | 200 |
| `.venv/Scripts/python.exe -I -X utf8 show_meta.py <metadata 檔>` 與一個 `-c` 的欄位列印（離線） | 0 | — |
| `mkdir .../src-boundary-raw` 與兩個 `git rev-parse --show-toplevel` | 0；128、128 | — |
| `.venv/Scripts/python.exe -I -X utf8 download.py <metadata 檔> .../src-boundary-raw/town-boundary-7441.zip` | 0 | 200 |
| `.venv/Scripts/python.exe -I -X utf8 list_zip.py <原檔>`、`sha256sum`、`wc -c`、`file`（離線） | 0 | — |
| `.venv/Scripts/python.exe -I -X utf8 extract.py <原檔> .../src-boundary-raw/extracted-town-boundary-7441`（離線） | 0 | — |
| `.venv/Scripts/python.exe -I -X utf8 facts.py <解出的資料夾>`（離線；只讀檔頭與每筆的 shape type） | 0 | — |
| 兩個 `-c` 的 XML 檢視（離線；只印出授權相關的元素、機關名稱與角色、標題與日期） | 0 | — |
| `.venv/Scripts/python.exe -I -X utf8 license.py <scratchpad>/town-meta/data-gov-tw-license.html` | 0 | 200 |

## 5. Artifacts

| 產物 | 位置 | 識別 |
| --- | --- | --- |
| 原檔（公開資料，不進 git） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/town-boundary-7441.zip` | 12,801,023 bytes；SHA-256 `c5dc6c0f9a8cc1aad6758a0a6fb81b203718b37f42c5aa8e684262ca24a7d9dd` |
| 解出的成員（公開資料，不進 git；S4） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/extracted-town-boundary-7441/`（18 個檔） | 主檔：`TOWN_MOI_1140318.shp` SHA-256 `b15d8d32c81783a223326d6beb1e92ebf0d1d9784c08963e16c3e2ff42c1a43b`；`.dbf` `f73fb4c96987ad365fb799883c23a9087243957dc5ab7b48fe9c5bc5970a092a`；`.shx` `48214fb3373f2b93c4256210e7c6615c797a97fd26fb0bcd714eb5c838c307dd`；`.prj` `19bdad19fae40d895303a3ae7948ee1f8ee820488de97c7309a0a639da363ed4`；`.CPG` `3ad3031f5503a4404af825262ee8232cc04d4ea6683d42c5dd0a2f2a27ac9824` |
| Metadata 的回應（公開資料，不進 git；出處與日期的依據） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/dataset-7441-meta.json` | 2,587 bytes；SHA-256 `bf4522b054569efad85d9251f57c4799285b626cb27f5a022e6ed3661d21d9ec` |
| 授權頁的回應（公開資料，不進 git） | `D:/nchu/2026/AIoT/git_repository/src-boundary-raw/data-gov-tw-license.html` | 484,470 bytes；SHA-256 `c80434b908fd228eed8496e5df86991e0a1e70cc576781ce5fd30a68cb036267` |
| 本 worklog | `docs/governance/records/worklog/20261128-rte-town-fetch.md` | 本機 commit（`git commit --only`）；沒有 push |

沒有修改任何程式、測試、`DESIGN.md`、`README.md` 或其他文件。

## 6. Decisions and assumptions

- 選唯一的 SHP resource；理由見第 3.1 節。
- 直接使用通用 User-Agent（C-4）。
- Metadata 與授權頁的回應另存一份到 `src-boundary-raw/`，因為 session 的 scratchpad 可能被清理，而 W-RTE-TOWN-CONVERT 與 WX-2 需要出處、日期與授權的依據。
- 解出的成員依 derivation 第 7 節 S4 放在 `src-boundary-raw/` 的子資料夾（repo 之外）；WX-2 的 `convert_boundaries` 讀的是 ZIP 本身，解出的檔只供確認欄位、編碼與 `.prj`。
- 本 worklog 不記錄任何一列的值（代號、名稱、座標）；`Town_Majia_Sanhe` 是 ZIP 成員的檔名，依派工記錄檔名。

## 7. Verification

| 項目 | 結果 |
| --- | --- |
| 原檔在 repo 之外、不在任何 git repository 之內 | 是（第 3.2 節第 1 項） |
| 原檔的雜湊與大小 | `download.py` 寫出時計算的 SHA-256 與 `sha256sum` 相同；大小與 `Content-Length`、`wc -c` 相同 |
| ZIP 的完整性與成員名稱的安全 | `testzip()` 沒有錯誤；18 個名稱都通過檢查 |
| 經緯度座標 | `.prj` 是 `GEOGCS`、單位 Degree、沒有 `PROJCS` |
| SHP／SHX／DBF 的記錄數一致 | 主檔 368／368／368；另一組 1／1／1 |
| 網路只到允許的主機、請求數 | 是：`data.gov.tw`、`www.tgos.tw`（資料集指向的下載主機）；3 個 GET；沒有重新導向 |
| 沒有 cookie、憑證、查詢字串 | 是（opener 沒有 cookie 處理；三個 URL 都沒有查詢字串） |
| 沒有界線的座標、屬性值或個人聯絡資料進入 repo 或本 worklog | 是：本 worklog 只有檔名、欄位名稱、型別、計數、檔頭與機關名稱 |
| 未執行 | pytest（沒有程式變更，不適用）；W-RTE-TOWN-CONVERT 的轉換與 DD-WX-10 的代號核對（不在本 work item）；`修正清單_11403.xlsx`、`.sbn`／`.sbx`、`*.shp.xml` 的內容沒有讀（只讀了 `TW-07-…xml` 的授權、機關與日期元素） |

## 8. Audit status

Lightweight；依 Bindings 第 5 節，**完成且依 policy 未要求 independent audit**。派工沒有標示高風險類別，acceptor 與 DA 沒有要求 audit。

## 9. Remaining work 與 concerns

- **轉換屬 W-RTE-TOWN-CONVERT**（WX-2 結案後），不在本 work item。
- C-1（給 DA，WX-2／W-RTE-TOWN-CONVERT）：**ZIP 內有兩組 shapefile**：主檔 `TOWN_MOI_1140318`（368 筆）與 `Town_Majia_Sanhe`（1 筆，欄位與 `.prj` 相同）。WX-2 的範圍寫「只讀 `.shp`、`.shx`、`.dbf`、`.prj`、`.cpg`」，沒有說 ZIP 有多組時讀哪一組；第二組的語義（例如是否是爭議或修正區域、是否應與主檔合併或排除）NOT VERIFIED，本 work item 沒有讀它的值，也沒有讀 `修正清單_11403.xlsx`。需要 DA 決定選檔規則（例如以檔名前綴 `TOWN_MOI_` 選取、多組時拒絕，或其他）。
- C-2（給 DA，WX-2／DD-WX-10）：DBF 有兩個鄉鎮代號欄位：`TOWNID`（C 8）與 `TOWNCODE`（C 12）；縣市也有 `COUNTYID`（C 3）與 `COUNTYCODE`（C 8）。哪一個等於氣象署鄉鎮預報的 `Geocode`（DD-WX-10 預期的 8 碼行政區代碼）NOT VERIFIED，本 work item 沒有讀值。欄位長度不等於值的長度（`TOWNCODE` 寬 12 可能有補白）。WX-2 的欄位常數與 W-RTE-TOWN-CONVERT 的代號核對要決定用哪一個。
- C-3（給 DA）：授權的名稱與網址來自 `data.gov.tw/license` 頁（政府資料開放授權條款－第1版）；資料集 metadata 只有代碼 `1`，`notes` 空白，代碼與條款的對應是推定。DD-WX-11 的 `source.license` 要寫什麼字串（代碼、名稱或網址）由 WX-2／W-RTE-TOWN-CONVERT 的契約決定；TI-WX-GIT 的判斷也依它。
- C-4（給派工者）：沒有先以預設 User-Agent 試送，直接使用通用 User-Agent（依同日先例的 403）。若派工者認為應先試預設值，請記錄。
- C-5（給 DA，資訊）：`.prj` 的名稱是 `GCS_TWD97[2020]`（TWD97 的 2020 版），單位 Degree；WX-2 判斷「地理座標」時不應只比對 `GCS_TWD97` 的字串。DBF 的 language driver 是 `0x00`，編碼只由 `.CPG`（`UTF-8`）給出；副檔名是大寫 `.CPG`，WX-2 比對副檔名時要不分大小寫。
- C-6（給 DA，資訊）：ZIP 成員名稱沒有 UTF-8 旗標；`修正清單_11403.xlsx` 的名稱只有以 cp950 解碼才正確。WX-2 檢查成員名稱時，非 ASCII 名稱以 `zipfile` 的預設（cp437）解碼會是亂碼，但仍可依副檔名判斷；不影響 shapefile 成員（都是 ASCII）。
