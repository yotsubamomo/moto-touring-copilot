# Worklog — W-KB-CONTENT（L1）：知識庫 v1 的內容檔

| 欄位 | 內容 |
| --- | --- |
| Work item | W-KB-CONTENT（L1；`docs/governance/records/decisions/derivation-spec-kb.md` 第 7 節） |
| Lane | Lightweight（同 record 第 3、7 節） |
| 狀態 | **完成（10 筆）；C-1 已依事件 387 修正（第 10 節）；缺口記為 TI-KB-DEPTH**。independent audit 是否需要由派工者依 Bindings 決定，不是本 Executor 的步驟 |
| 授權 | acceptor **D-40**（Q-KB-2 (A)：最多 15 個 GET、不重試、通用 User-Agent、只連 `www.cwa.gov.tw`、`www.thb.gov.tw`、`www.cpc.com.tw`、`data.gov.tw`，原始網頁放在 repo 外）、**D-41**（Q-KB-3 (A)：不放特定車款規格）；`decision-20261127-acceptor-authorizations.md` |
| 起點 | branch `oc1-run7-e2`，HEAD `254ad21`（run record `run-20261127-oc1-run7.md` 事件 386 的派工）。開始時 `git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不是本 work item 的檔，沒有觸及、沒有 stage） |
| Subject | `src/moto_copilot/kb/content/kb-v1.json`（新）與本 worklog，同一個本機 commit |
| 日期 | 2026-12-04（`+08:00`） |

## 1. Contract reference

- `derivation-spec-kb.md`：DD-KB-2（條目格式）、DD-KB-5（`query_terms` 的關鍵字）、DD-KB-9（用語與宣稱）；第 7 節 W-KB-CONTENT 列；第 9 節 SKB-AC2、SKB-AC5；第 15 節 CL-KB-2（內容核對）。
- acceptor D-40、D-41。`DESIGN.md` §7 的最小集合（只讀）。
- 程式：`src/moto_copilot/kb/store.py`（`load_kb`、`search`）、`src/moto_copilot/planner/kb_query.py`（`query_terms`）、`plan/tables.py` 的 `REASON_CODES`、`plan/schema.py` 的 `PLAN_STATUSES`（只讀）。`validator/rule5.py` 的 docstring 與 `NEVER_TRACEABLE`（只讀，用於第 4 節 D-3）。
- 派工：run record 事件 386（Orchestrator 以 `gov-executor` 派工，cycle 1）。

## 2. Executing role and binding reference

- 角色：`executor`，以 `gov-executor` subagent 派工，fresh context。本 session 的 system prompt 標示 model 為 `claude-opus-5-5`；effort 不能由本 Executor 自行觀測。binding 由派工者依 Bindings 第 3.6 節核對，本節不是派工者的核對。
- Bounded assignments：沒有使用。

## 3. Work performed

### 3.1 網路請求（D-40）

以 Git Bash 的 `curl -sS -L --max-redirs 2 --max-time 40 -A 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' -o <repo 外的檔> -w '%{http_code} %{num_redirects} %{url_effective} …'` 逐一執行，每次一個網址，不重試；請求不含任何專案資料、座標、憑證或個人資訊（網址都沒有 query string，沒有送出 body 或 cookie）。原始內容存在 repo 外的 session 暫存資料夾，不進 git。時間是 `+08:00`。

| # | 時間 | 網址 | HTTP | 重導 | 用途與結果 |
| --- | --- | --- | --- | --- | --- |
| 1 | 02:24:47 | `https://www.cwa.gov.tw/V8/C/` | 200 | 0 | 首頁；找到網站導覽的連結 |
| 2 | 02:25:13 | `https://www.cwa.gov.tw/V8/C/sitemap.html` | 200 | 0 | 網站導覽；找到「常見問答」 |
| 3 | 02:25:22 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/index.html` | 200 | 0 | 常見問答（網頁Q&A）；只有題目，答案由 script 載入 |
| 4 | 02:25:53 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast_list.html` | 200 | 0 | 鄉鎮預報Q&A 的題目清單 |
| 5 | 02:26:09 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast_all.html` | 200 | 0 | 全書頁；內容由 script 載入，沒有答案文字 |
| 6 | 02:26:38 | `https://www.cwa.gov.tw/V8/assets/js/full-book.js` | 200 | 0 | 載入程式；得知答案在 `<分類>-<兩位序號>.txt` |
| 7 | 02:26:59 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/meteorology_list.html` | 200 | 0 | 氣象Q&A 的題目清單；第 6 題是降雨機率 |
| 8 | 02:27:06 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/meteorology-06.txt` | 200 | 0 | **出處**：降雨機率的意思 |
| 9 | 02:27:12 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast-01.txt` | 200 | 0 | **出處**：鄉鎮預報是甚麼 |
| 10 | 02:27:32 | `https://www.cwa.gov.tw/Data/data_catalog/8-1-1.pdf` | 200 | 0 | **出處**：產品說明文件「日出日沒時刻」（PDF，3 頁） |
| 11 | 02:27:55 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/rain-01.txt` | 200 | 0 | **出處**：新雨量分級Q&A 第 1 題 |
| 12 | 02:28:15 | `https://www.thb.gov.tw/` | 200 | 0 | **沒有內容**：回應是網站防護（Incapsula）的阻擋頁，不是公路局的網頁。依安全規則不繞過，之後不再連公路局（第 6 節 G-1） |
| 13 | 02:28:42 | `https://data.gov.tw/api/v2/rest/dataset/6065` | 200 | 0 | **出處**：資料集「台灣中油公司加油站服務資訊」的詮釋資料（JSON） |
| 14 | 02:29:14 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast-10.txt` | 200 | 0 | **出處**：鄉鎮預報Q&A 第 10 題 |
| 15 | 02:29:26 | `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast-03.txt` | 200 | 0 | **出處**：鄉鎮預報Q&A 第 3 題 |

**合計 15 個 GET**（請求 15、重導 0），等於 D-40 的上限；沒有重試，沒有連 `www.cpc.com.tw`，沒有其他主機、沒有搜尋引擎。阻擋頁的內容含連線端的位址，本 worklog 不轉錄。

### 3.2 內容檔

`src/moto_copilot/kb/content/kb-v1.json`：`format` `moto-kb/1`、`kb_version` `KB-v1`、**10 筆**。每一筆 `road_names` 是空清單（沒有道路相關的條目，第 6 節 G-1），`tags` 只用 DD-KB-5 能產生的關鍵字（第 5 節）。所有 `retrieved` 是 `2026-12-04`。

### 3.3 逐筆出處（excerpt 的依據）

「依據」欄是出處中支持該筆摘要的段落（節錄；原文以出處為準）。摘要不含任何數字字元（DD-KB-2），所以原文中的阿拉伯數字以中文改寫或省略。

| # | `doc_id` | 主題（DESIGN.md §7／§7 W-KB-CONTENT 列） | 出處（GET #） | 依據 | `tags` |
| --- | --- | --- | --- | --- | --- |
| 1 | `KB-CWA-POP` | 氣象署預報：降雨機率的意義 | 氣象Q&A 第 6 題（#8） | 「預測某一地區在預報時段內降雨機會的百分數」；「降雨機率只是預測降雨的〝機會〞有多少，與下雨時間長短、面積大小及雨量大小並無直接關連」 | `R3_ALERT_IN_RANGE`、`rule_3_FAIL`、`R3_NO_ALERT_IN_RANGE`、`rule_3_PASS` |
| 2 | `KB-CWA-WARN` | 警特報與本專題的高降雨機率提醒不同 | 新雨量分級Q&A 第 1 題（#11） | 「雨量分級是為了讓大家了解所在地方發生不同等級雨量時，可能出現的天氣現象及災情」；「如遇突發性或連日降雨雖未達特報等級，研判有致災之虞，中央氣象署將發布即時訊息」。最後一句「本系統依降雨機率的提醒不是特報」是本系統的自我說明，見 C-1 | `R3_ALERT_IN_RANGE`、`rule_3_FAIL` |
| 3 | `KB-CWA-TOWN` | 氣象署預報：鄉鎮預報的時段 | 鄉鎮預報Q&A 第 1 題（#9） | 「發布鄉鎮天氣預報，在空間上細分到全台…鄉鎮外，時間上也切分得更細，提供三天內每三小時的氣象預報，未來一周提供每十二小時（白天／晚上）的預報」；「短期提供降雨機率」。改寫理由見 D-3 | `R3_OUT_OF_COVERAGE`、`R3_FORECAST_UNAVAILABLE`、`rule_3_UNKNOWN` |
| 4 | `KB-CWA-TERRAIN` | 氣象署預報（山區） | 鄉鎮預報Q&A 第 1 題（#9） | 「縣市內可能包含山區、平地及沿海鄉鎮，通常這些區域的天氣並不相同，很難去概括描述天氣的狀態」；過往預報「以…縣市，或如北部、中部、南部、東部等分區呈現」 | `R3_AREA_UNMAPPED`、`rule_3_UNKNOWN` |
| 5 | `KB-CWA-ALTITUDE` | 氣象署預報（山區） | 鄉鎮預報Q&A 第 10 題（#14） | 「不同高度上的天氣當然會不同，目前鄉鎮預報是預測鄉鎮市區公所附近的天氣，建議亦可透由官網『休閒旅遊』查詢…山區活動地點的天氣預報資訊」 | `R3_NO_ALERT_IN_RANGE`、`rule_3_PASS`、`R3_AREA_UNMAPPED` |
| 6 | `KB-CWA-UPDATE` | 氣象署預報：鄉鎮預報的更新 | 鄉鎮預報Q&A 第 3 題（#15） | 「鄉鎮預報每一天更新四次，如果天氣預報發佈之後，天氣變化不如預期時，將會即時更新」 | `R3_ALERT_IN_RANGE`、`R3_NO_ALERT_IN_RANGE`、`R3_FORECAST_UNAVAILABLE` |
| 7 | `KB-CWA-DUSK` | 民用暮光的定義 | 產品說明文件「日出日沒時刻」2.4 補充說明（#10，第 2 頁） | 「民用曙暮光係指日出前或日沒後，至太陽中心位於地平線以下 6 度之時段…日沒後結束時(位於地平線以下 6 度)稱為『民用暮光終』」；「日出日沒時刻…是指…觀測者所見太陽圓盤面的上緣與地平線相交接之時刻」 | `R1_OVER_CIVIL_DUSK`、`rule_1_FAIL`、`R1_DUSK_UNAVAILABLE`、`rule_1_UNKNOWN` |
| 8 | `KB-CWA-LIGHT` | 騎乘安全（夜間）的相關一般知識 | 同上 2.4（#10，第 2 頁） | 「在民用曙暮光期間…在良好的天氣條件下，地面的物體可以明確區分」；「在民用曙光始之前及民用暮光終之後進行普通的戶外活動，通常需要人工照明」。出處講的是一般戶外活動，不是騎乘；標題與摘要都沒有寫成騎乘的規定 | `R1_OVER_CIVIL_DUSK`、`rule_1_FAIL` |
| 9 | `KB-CWA-SUNTIME` | 民用暮光（資料的性質） | 同上 2.2 科學基礎、2.4（#10，第 2 頁） | 「利用美國海軍天文臺的 MICA 軟體所直接計算出來之資料」；「日出日沒時刻精準度僅提供至分位數」；「在大氣條件為平均的狀況下」 | `R1_WITHIN_LIMIT`、`rule_1_PASS`、`R1_DUSK_UNAVAILABLE` |
| 10 | `KB-CPC-STATION` | 加油站營業時間 | 政府資料開放平臺 資料集 6065（#13） | `description`：「提供台灣中油公司各加油站主要油品銷售類別及各項的多角化服務資訊，以方便客戶就近取得加油站的服務資訊」；`distribution[].resourceDescription`：「中油體系加油站地理位置、銷售產品、營業時間、服務項目」；欄位名稱含「營業中」「營業時間」 | `R2_STATION_CLOSED`、`R2_STATION_HOURS_UNKNOWN`、`rule_2_FAIL`、`rule_2_UNKNOWN` |

- 氣象署常見問答的答案文字只在 `.txt` 檔中（列表頁以 script 載入），所以 `source.url` 寫實際取得、含答案文字的 `.txt` 網址，`locator` 寫它在常見問答中的位置（C-4）。
- 第 10 筆的出處是資料集的詮釋資料，沒有取得加油站資料本身（座標等不在本知識庫中）。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 不繞過公路局網站的防護頁，也不改用其他主機 | 安全規則不允許繞過 bot 偵測；D-40 只授權四個主機。公路局的主題列為缺口（G-1） |
| D-2 | 15 個 GET 中 7 個用於找出處（首頁、導覽、清單、全書頁、載入程式） | 氣象署的答案文字由 script 載入，必須先找出實際的檔名；沒有猜測不存在的網址而浪費請求（全部 200） |
| D-3 | 摘要不寫「中文數字＋小時、分鐘、公里、公升、點、%」 | `validator/rule5.py` 的 `NEVER_TRACEABLE` 把這類寫法當成不可追溯；說明若照抄摘要會被規則 5 拒絕（fail closed，不是不安全，但說明不會附加）。所以「三天內每三小時」改寫為「三天內以較短的固定時段逐段預報」；「三天」「四次」「六度」不在該樣式內。核對結果見第 5 節 |
| D-4 | 所有條目 `road_names` 都是空的 | 取得的出處沒有特定道路的內容；道路名稱屬詞彙表（W-KB-VOCAB），本 work item 不碰 |
| D-5 | `tags` 以規則 1～3 的 reason code 與結果為主，不加 `status_*`、`trip_*` | `status_*`、`trip_*` 與每一筆都相關程度相同，加上會讓排序只依檔案順序；reason code 能讓檢索選到與該規則結果相符的條目 |
| D-6 | 第 2 筆保留否定句「本系統依降雨機率的提醒不是特報」 | §7 的主題是「警特報與本專題自訂的高降雨機率提醒不同」，CLAUDE.md 規定只能以否定句說明兩者不同；出處支持「特報依雨量等級」，降雨機率與雨量無直接關連由第 1 筆的出處支持。是否符合「出處頁面中有依據」交 Reviewer 判斷（C-1） |

## 5. Verification

以 repo 外的核對腳本執行（`PYTHONPATH=src`，`.venv` 的 Python），不連網：

| 檢查 | 結果 |
| --- | --- |
| `load_kb` 讀回 | 成功；`kb_version` `KB-v1`；`version` 等於檔案位元組的 SHA-256 |
| 條目數 | **10**（8～20） |
| 每筆有出處 | 10 筆都有 `source.publisher`、`https://` 的 `source.url`、`retrieved` `2026-12-04`；`locator` 都非空 |
| `tags` 都能由 `query_terms` 產生 | 以合成的候選逐一代入規則 1～4 的每一個 reason code（其他規則用 PASS 的代碼）、三種計畫狀態、兩種行程型態，呼叫 `planner.kb_query.query_terms`，取聯集（37 個關鍵字）；**10 筆的每一個 tag 都在聯集中（不在其中的：0 個）** |
| CL-KB-2 (2)：字串值沒有 `Cc` 字元 | 102 個字串值（鍵名以外），含 `Cc` 的：**0** |
| CL-KB-2 (3)：`tags` 與 `road_names` 沒有相同字串 | 0 筆（`road_names` 都是空的） |
| `excerpt` 沒有 `Nd` 字元、長度 | 0 筆含 `Nd`；長度 33～69（上限 120）；`load_kb` 也核對 |
| D-3 的樣式（中文數字＋單位） | 0 筆 |
| 用語（DD-KB-9、CLAUDE.md） | `title`＋`excerpt` 中「P90」「百分位」「Google」「警報」「已驗證」「只留在」：0 筆。第 2 筆以否定句說明提醒不是特報，沒有把提醒寫成特報 |
| 檢索例 | 合成查詢（規則 1 `R1_OVER_CIVIL_DUSK`、規則 3 `R3_ALERT_IN_RANGE`、`INFEASIBLE`、`round_trip`）→ `KB-CWA-POP`、`KB-CWA-WARN`、`KB-CWA-DUSK` |
| 隱私（SKB-AC5） | 沒有座標、私人地點或車款規格；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 **0** |
| targeted pytest | `.venv/Scripts/python.exe -m pytest -q tests/test_kb_store.py tests/test_kb_vocabulary.py` → **268 passed in 2.02s**。完整 pytest 依派工沒有執行（W-KB-VOCAB 同時在寫檔） |
| `kb-v1.json` 的 SHA-256 | `8ba85b3008c7b0cd6829ef22eacca6c8e98da466007bc550760894d475a23d40` |

**沒有執行的**：SKB-AC2 的整合（`kb-v1.json` 加上 `vocabulary-v1.json` 走 `start_plan` → `plan`）屬 SPEC-KB 的 SIA，需要 L2 完成，不是本 work item 的步驟；條目內容在出處之外的正確性 NOT VERIFIED；出處頁面在取得之後的變化 NOT VERIFIED（DD-KB-9）。

## 6. 缺口（§7 的主題在取得的頁面中找不到依據，沒有寫入）

| # | 主題 | 原因 |
| --- | --- | --- |
| G-1 | 公路局的山區道路與管制資訊 | `www.thb.gov.tw` 回應網站防護的阻擋頁（GET #12），沒有取得任何公路局內容；不繞過。因此**規則 4 沒有任何條目** |
| G-2 | 騎乘安全（山區、夜間、休息） | 四個主機中沒有取得騎乘安全的頁面。只有相關的一般知識：山區天氣隨高度不同（第 5 筆）、民用暮光終之後的戶外活動需要人工照明（第 8 筆，出處不是講騎乘）。**休息沒有任何條目** |
| G-3 | 油量與續航的一般知識（D-41 的替代內容） | 15 個 GET 用完，沒有連 `www.cpc.com.tw`；取得的資料集只支持營業時間（第 10 筆）。規則 2 的 `R2_FUEL_OK`、`R2_BELOW_RESERVE`、`R2_PROFILE_INCOMPLETE` 沒有條目 |
| G-4 | 特定車款規格 | 依 D-41 不放；文件揭露最小集合少了這一類（SPEC-DOC） |

條目數 10，未低於 8，沒有觸發停止條件。

## 7. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | 第 2 筆 `KB-CWA-WARN` 的最後一句是本系統的自我說明（`DESIGN.md` §4.2 的提醒定義），出處頁面（新雨量分級Q&A 第 1 題）本身沒有提到降雨機率。是否符合「每一筆的 excerpt 必須能在取得的出處頁面中找到依據」，由 Reviewer 判斷；不符時的最小修正是刪去該句（摘要仍合格） | Reviewer；必要時 Design Authority |
| C-2 | 公路局網站對本次的 `curl` 回應防護阻擋頁；同時執行的 W-KB-VOCAB（只連 `www.thb.gov.tw`）可能遇到同樣情形 | Orchestrator 知悉 |
| C-3 | 規則 4 沒有條目、規則 2 只有營業時間、`DESIGN.md` §7 的「公路局行車資訊」「騎乘安全資料」沒有或只有部分覆蓋（G-1～G-3）。知識庫深度是否足夠是 TI-KB-DEPTH；若要補，需要新的網路授權（其他主機或不同的取得方式），不在 D-40 之內 | Design Authority／acceptor |
| C-4 | 氣象署常見問答的 `source.url` 是答案文字所在的 `.txt`，不是使用者看到的列表頁（`…/CommonFaq/*_list.html`）。介面若顯示出處網址（TI-KB-CONF），開啟 `.txt` 只看到純文字 | Design Authority（SPEC-CONF） |
| C-5 | 產品說明文件 8-1-1 的修訂紀錄有一列日期是 2026/12/17，晚於取得日期；照原文記錄，原因 NOT VERIFIED，不影響摘要的內容 | 知悉 |

## 8. Remaining work

- 是否需要 independent audit 由派工者依 Bindings 決定。
- SPEC-KB 的 SIA（SKB-AC2）在 L2 完成之後。
- C-1 若被判定不符，做 targeted correction（只改第 2 筆的 `excerpt`）。

## 9. 存取

沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有執行 `experiments/` 下的腳本；沒有修改既有檔；沒有碰 `vocabulary-v1.json` 或 W-KB-VOCAB 的 worklog；網路只有第 3.1 節的 15 個 GET；沒有 GitHub 寫入、沒有 push。

第一次提交時（commit `b359f8f`）的 Status：DONE_WITH_CONCERNS（10 筆，`load_kb` 讀回通過；缺口 G-1～G-4；concerns C-1～C-5）。最終狀態見第 10 節。

## 10. Targeted correction：C-1（Orchestrator 的裁決，run record 事件 387）

- **裁決**：KB-CWA-WARN 的 `excerpt` 最後一句描述的是本系統，不是出處頁面的內容，不符合 `derivation-spec-kb.md` §7「excerpt 必須能在出處頁面中找到依據」。只刪除該句，其他不動。
- **刪除的句子**：「本系統依降雨機率的提醒不是特報。」（原句緊接在「另發布即時訊息。」之後，中間沒有空白，所以沒有空白需要一併刪除）。`git diff` 只有 `kb-v1.json` 的一行（第 27 行，該筆的 `excerpt`）。其他條目、該條目的其他欄位都沒有改；沒有新的 GET、沒有新內容。
- **剩下的摘要**：「氣象署以雨量分級說明不同等級雨量可能出現的天氣現象與災情；未達特報等級但研判有致災之虞時，另發布即時訊息。」（53 字）。以 repo 外保存的 GET #11 原始內容（新雨量分級Q&A 第 1 題）核對，沒有發出新的請求：前半依據「雨量分級是為了讓大家了解所在地方發生不同等級雨量時，可能出現的天氣現象及災情」，後半依據「如遇突發性或連日降雨雖未達特報等級，研判有致災之虞，中央氣象署將發布即時訊息」。兩句都有依據。
- **用語**：剩下的摘要沒有「降雨機率」「提醒」「警報」「警特報」等字，沒有把降雨機率 ≥70% 的規則寫成官方警特報，也沒有任何肯定兩者相同的寫法。該筆的 `title`「高降雨機率提醒不是氣象署的特報」依裁決沒有修改；它是否定句，不是把提醒寫成特報。
- **讀回與核對**（第 5 節的同一個核對腳本，不連網）：`load_kb` 成功，`version` 等於檔案的 SHA-256；10 筆；每一個 tag 都由 `query_terms` 產生（不在其中的 0 個）；字串值含 `Cc` 的 0 個；`excerpt` 含 `Nd` 的 0 筆，KB-CWA-WARN 的長度 53；中文數字加單位的寫法 0 筆；用語檢查 0 筆；檢索例的結果不變（`KB-CWA-POP`、`KB-CWA-WARN`、`KB-CWA-DUSK`）。
- **新的 `kb-v1.json` SHA-256**：`02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c`（取代第 5 節的 `8ba85b30…`）。
- **Targeted pytest**：`.venv/Scripts/python.exe -m pytest -q tests/test_kb_store.py tests/test_kb_vocabulary.py` → **268 passed in 2.01s**。完整 pytest 依派工沒有執行。
- **C-1**：已依裁決關閉。

### 10.1 Tracked 與已知事項（不屬於本次修正）

| ID | 內容 | 追蹤到 |
| --- | --- | --- |
| TI-KB-DEPTH | 缺口 G-1～G-4：公路局的內容（防護頁擋下），所以規則 4 沒有條目；騎乘的休息，以及油量與續航的一般知識沒有條目；特定車款規格依 D-41 不放 | SPEC-KB 的 SIA、SPEC-DOC v3（文件揭露） |
| C-4（已知事項） | 氣象署條目的 `source.url` 是答案文字所在的 `.txt` 檔，不是使用者看到的列表頁 | 已知；介面若顯示出處網址，由 SPEC-CONF（TI-KB-CONF）處理 |

C-2、C-3、C-5 維持第 7 節的內容。

**Status**：DONE。C-1 已修正；缺口 G-1～G-4 記為 TI-KB-DEPTH，C-4 記為已知事項。
