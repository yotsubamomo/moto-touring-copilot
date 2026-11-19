# Decision record — #22 的 Q-DA-22-1（CL-E1-18：地標檔的外形與嚴格解析）、C-22-3（CL-E1-19：開封紀錄與開啟 GPX 之後的失敗）、C-22-4（CL-E1-20：IS-4「不匯入也不呼叫」的範圍）、C-22-2 與 C-22-5（CL-E1-21：版控外與參考 GPX）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue22-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3` 事件 46：#22（E1-6）Executor return `NEEDS_DA`，worklog `docs/governance/records/worklog/issue-22.md` 第 7 節的 C-22-1（Q-DA-22-1）、C-22-2～C-22-5（治理 §2.4） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。四項裁決都是 clarification（治理 §5.3 第 2 類）：CL-E1-18～CL-E1-21，同日追加到 `derivation-spec-e1.md` 第 13 節末；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `8b03931`；#22 實作 commit `f81e7be`（`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`），worklog commit `212c898`。本 DA 唯讀 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§3.4、§3.6、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.2 節 E-DA (D1)、(D2)、第 7 節；OC-1 §2.1 第 5 項、§2.3、§4.2；`derivation-spec-e1.md` RE-1、RE-2、RE-9、FM-3、FM-6、FM-8、「取代與作廢」、IS-1～IS-7、DD-E1-3、DD-E1-6、第 5 節 G-10、G-13、第 6.5～6.7 節、第 8.1 節、第 9 節 A-8、第 13 節 CL-E1-1～CL-E1-17；`decision-20261118-issue17-c171.md`（R-22-1～R-22-3）；`decision-20261118-issue18-c181.md`（R-22-4）；`decision-20261119-issue18-qda.md`（R-22-5）；`decision-20261119-issue18-qda1-escalated.md`（FG-4、R-19-9、R-22-6）；`decision-20261119-issue19-qda.md`；`decision-20261119-issue21-qda.md`（R-22-7）；`DESIGN.md` §2.2 NFR2、§5、§6.2 |

## 0. 結論摘要

| 問題 | E-DA | 裁決 | **#22 是否需要修改** |
| --- | --- | --- | --- |
| **Q-DA-22-1**（C-22-1，地標檔的 JSON 外形） | 不成立（第 1.2 節） | **CL-E1-18**：維持 Executor 暫採的外形——恰有一個鍵 `landmarks` 的 JSON 物件，值是**非空**清單，每項恰有 `name`、`lat`、`lon`、`source`；以 E1-2 的 `parse_strict_json` 解析（CL-E1-6 全部適用）；鍵集合在兩層都封閉；清單順序沒有意義。E1-2、E1-3 不變（E1-3 依 R-19-9 只雜湊、不解析） | **要修改**：拒絕空清單、去掉「暫定」、補齊測試（R-22-8、R-22-9） |
| **C-22-3**（開啟 GPX 之後失敗時保留行程已被讀過） | 不成立（第 2.2 節） | **CL-E1-19**：開啟第一個保留行程 GPX 之前寫一次「開封紀錄」`e1-holdout-opened.json`；它或封存檔存在時，IS-2 在開啟任何 GPX 之前拒絕。失敗分三種階段回報（沒有開啟 GPX／只開啟了配速行程／開啟了保留行程）。**是否允許第二次讀取、之後怎麼做都屬 acceptor**（第 2.4 節） | **要修改**（R-22-10、R-22-11） |
| **C-22-4**（IS-4／AC(5)「不匯入也不呼叫」） | 不成立（第 3.2 節） | **CL-E1-20**：「不匯入」的對象是 `holdout_eval.py` 這個模組（AC(5) 的 AST 檢查）；「不呼叫」適用於整次執行，包括經其他模組的間接呼叫。Executor 的讀法正確 | 行為不改；執行期測試要補齊所有綁定（R-22-12） |
| **C-22-2**（腳本不判定封存目錄在版控外） | 不成立（第 4.2 節） | **CL-E1-21 第 1 項**：「版控外」是呼叫者的保證（IS-5「呼叫者提供的版控外目錄」）；腳本不以 git 判定。執行時的確認屬解封指示的一部分（acceptor） | 不需要 |
| **C-22-5**（參考 GPX 不與凍結的列核對） | 不成立（第 4.2 節） | **CL-E1-21 第 2 項**：不要求；本 Ticket 也不加入 | 不需要 |

**#22 的 targeted correction 可以現在派工**（治理 §3.4）：R-22-8～R-22-13 不依賴任何未決事項。#22 可以修改的檔案只有 `experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py` 與 worklog `docs/governance/records/worklog/issue-22.md`。

**Boundary 與 accepted 語義。** 四項都在 OC-1 boundary 內（§2.1 第 5 項的 E1 Lite 程式）；都只寫定 SPEC-E1 沒寫的檔案外形、失敗時的事前規則與條文的讀法，不改變 accepted 語義。**需要 acceptor 的**只有第 2.4 節列出的事項，本 record 沒有替 acceptor 決定其中任何一項（第 6 節）。**沒有 escalation。**

## 1. Q-DA-22-1：CL-E1-18 地標檔的外形與嚴格解析

### 1.1 已核對的事實

1. **條文。** RE-1：「地標檔（名稱、緯度、經度、出處）的 SHA-256 與採用的清單範圍……記入凍結清單」；「座標取自對該名稱的地名查詢結果……每筆附出處」。FM-3：`landmarks` 是 `null` 或 `{"file", "sha256", "list_basis"}`。DD-E1-3：「凍結的是 RE-1～RE-9 的規則與地標檔」。SPEC-E1 沒有任何一處寫地標檔的 JSON 外形。
2. **E1-2（已結案，`src/moto_copilot/contracts/freeze_manifest.py`）。** `LANDMARKS_FILE = "landmarks.json"`（FG-4）、`LANDMARK_LIST_BASES`、`LANDMARKS_KEYS`（凍結清單 `landmarks` 段的三個鍵）都是**凍結清單**的規則。`verify_landmarks_file`（第 892–906 行）只做 R-22-2：`null` 時不接受地標檔；否則檔案存在、原始位元組（規則 B）的 SHA-256 相同。**沒有解析地標檔的內容，也沒有任何外形要求。**
3. **E1-3（已結案，`experiments/e1_lite/freeze.py`）。** `_landmarks_record`（第 267–284 行）：檔名必須是 `landmarks.json`、`list_basis` 是兩個值之一、檔案存在，以規則 B 雜湊，說明寫明「its content is not parsed」。這是 escalated DA 的 R-19-9：「地標檔只以位元組計算雜湊（規則 B），不解析內容」。
4. **E1-5（已結案，`experiments/e1_lite/geometry.py`）。** `landmark_passes(track, landmarks)` 接受「含 `name`、`lat`、`lon` 的 mapping」組成的序列；`_check_landmarks` 要求非空且不重複的 `name`、範圍內的有限座標；結果不受清單順序影響（E1-5 AC(3)）。它不讀檔。
5. **R-22-5**（`decision-20261119-issue18-qda.md` §2.4）：「地標檔若以 JSON 解析」，必須使用 E1-2 的公開嚴格解析函式。`parse_strict_json` 拒絕非 UTF-8、BOM、重複的鍵（任何深度）、解析後不是有限數的任何數字（含 `1e999`）。
6. **既有的私有快取的外形**（只讀 `experiments/cr01_checks/routing_landmarks.py` 第 63–68 行的原始碼；沒有開啟任何快取檔）：寫出的是 `{"note", "routes", "landmarks": [...]}` 與 `{"note", "landmarks": [...]}`，每項有 `name`、`lat`、`lon` 與 `osm_type`、`osm_id`、`category`、`type`、`display_name`、`geocoded_at`、`resolved` 等鍵；沒有解析成功的項目沒有座標。所以 G-10 無論採用哪一種外形，都要由快取轉換產生地標檔，不能直接使用快取。
7. **#22 的現況**（`holdout_eval.py` 第 197–231 行 `_landmarks`）：`verify_landmarks_file` 之後讀位元組、再以規則 B 核對一次、以 `parse_strict_json` 解析；恰有 `landmarks` 一個鍵、值是清單；每項恰有四個鍵；`name` 非空、不重複；`source` 非空字串；`lat`、`lon` 是數字（不是布林）而且在範圍內。**空清單被接受**（迴圈不執行，回傳 `[]`）。
8. **E1-7（#23）** 尚未開始（run record 事件 46 之前沒有 #23 的 worklog），`pace-geometry` 也要讀地標檔（第 6.7 節範圍 (a)；R-23-1）。

**與 E1-2、E1-3 沒有矛盾。** E1-2、E1-3 對地標檔只有檔名、存在與規則 B 雜湊三項要求，都與內容無關；CL-E1-18 只加在**解析**它的 E1-6、E1-7 上。R-19-9 的「E1-3 不解析內容」維持，不改，也不要求 #19 修改。

### 1.2 E-DA 判定：不成立

- **(D1) 不成立。**
  - 候選：(a) 單鍵物件 `{"landmarks": [...]}`；(b) 頂層就是清單；另有兩個子問題：每項的鍵集合封閉或開放、空清單接受或拒絕。
  - (a) 與 (b) 的後果不實質不同：資訊相同，任何一種一經寫定，E1-6、E1-7、G-10 都依它產生與解析；真正的風險只有「兩個 Ticket 各自選擇而不一致」，寫定任何一種都消除它。證據指向 (a)：CL-E1-4 對公開版衍生路段表採用單鍵物件；`ingest` 與 `contracts` 的資料集同一外形；既有快取也把地標放在 `landmarks` 鍵下（第 1.1 節第 6 項）。
  - 封閉或開放：SPEC-E1 對它定義的 JSON 一律採封閉的鍵集合（FM-2「缺任何一個或出現其他鍵：不合格」、CL-E1-4「恰有一個鍵」、CL-E1-7 的封閉語法）；開放的鍵集合會使兩個解析程式對多出的鍵各自處理。證據足以裁決。
  - 空清單：見第 1.3 節第 4 項。RE-1 的名稱清單是 12 個（或加上 C1 的候選），不是 0 個；「沒有地標」在 SPEC-E1 中有明確的表達方式（`landmarks: null`，G-10），而且報告的原因不同。證據足以裁決。
- **(D2) 不成立。** 本 DA 與先前的 DA 都沒有就地標檔的**內容外形**作過決定：R-19-9 與 FG-4 只規定 E1-3 不解析內容與檔名；R-22-2、R-22-5 只規定核對與解析函式。沒有 FA ruling 或 Reviewer finding 涉及這個問題；D-22-9 是 Executor 明寫的暫定做法，不是 DA 決定。

### 1.3 裁決（CL-E1-18）

1. **檔案。** 檔名 `landmarks.json`（FG-4，不變）；UTF-8、沒有 BOM 的嚴格 JSON。雜湊依規則 B（CL-E1-1，不變）。換行沒有語意（JSON 的空白）；G-10 產生時應以 LF 寫出（與 CL-E1-1「E1 新寫的檔案只用 LF」一致，便於日後依 CL-E1-1 的 `-text` 規則處理）。
2. **外形。** 一個 JSON 物件，**恰有**一個鍵 `landmarks`；它的值是一個**非空**陣列；陣列的每一項是一個物件，**恰有** `name`、`lat`、`lon`、`source` 四個鍵。任何一層缺鍵或多出鍵都不合格。
3. **值。**
   - `name`：非空字串；在同一檔中不重複（逐字元比較，區分大小寫）。它是公開地標的名稱（RE-1、RE-9），E1-6、E1-7 只用這個值當作地標的名稱。
   - `lat`、`lon`：JSON 數字（整數或小數的字面；`true`／`false`、字串、`null` 都不是），解析後是有限數，`-90 ≤ lat ≤ 90`、`-180 ≤ lon ≤ 180`（含端點）。
   - `source`：非空字串，寫該筆座標的出處（RE-1「每筆附出處」）。E1-6、E1-7 不解讀它，也不把它寫進封存檔、幾何檔或公開結果表。
   - 沒有座標的名稱不列入（不得以 `null` 或省略鍵表示「查詢失敗」）。
4. **空清單不合格。** 理由：RE-1 的名稱範圍不是空的；acceptor 不提供地標時的表達方式是凍結清單的 `landmarks: null`，報告的原因是「地標座標沒有在凍結時提供」（G-10）。空清單會使路線引擎欄位全部沒有路段，卻沒有一個如實的原因，與 NFR4「未比較的行程與路段如實列出原因」不一致。
5. **解析的規則。** 以 E1-2 的 `parse_strict_json` 解析（R-22-5）；CL-E1-6 全部適用：重複的鍵（任何深度）、`NaN`、`Infinity`、`-Infinity`、溢位成無限大的字面（例如 `1e999`）、非 UTF-8、BOM 一律不合格。解析的位元組必須就是通過 `verify_landmarks_file` 的位元組（例如以同一份位元組再以規則 B 核對一次，#22 的現行做法）。
6. **順序。** 陣列的順序沒有意義；E1-6、E1-7 的結果不得依它而不同（E1-5 AC(3) 已保證幾何部分）。
7. **時點與處置。** 任何一項不成立都是「地標檔不合格」：E1-6 在開啟任何 GPX 之前拒絕（IS-2、R-22-2）；E1-7 在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止。不略過不合格的項目、不改記為未比較、不回退到沒有地標檔。
8. **E1-2、E1-3 不變。** E1-3 依 R-19-9 只雜湊、不解析，所以不合格的地標檔可以被凍結；它最晚在 E1-7 `pace-geometry`（凍結之後先執行，第 5 節）或 E1-6 的開啟前檢查被發現，兩者都不讀保留行程。發現時只能在讀取任何保留行程之前，依「取代與作廢」以新的 `manifest_id` 重新凍結（DA 以 decision record 寫明理由）；G-10 的產生步驟應在凍結前就依本列核對檔案（第 5 節）。
9. **計畫。** `E1-AP-v1` 的 RE-1 一句（「地標檔（名稱、緯度、經度、出處）」）與本列一致；本列只寫定檔案外形，不是分析計畫的改變。計畫不改版，計畫檔與 CL-E1-1 記錄的雜湊不變（與 CL-E1-10 同一處理）。

**不採用的做法**

| 做法 | 不採用的理由 |
| --- | --- |
| 頂層直接是清單 | 與 CL-E1-4、`ingest`、`contracts` 的資料集外形不一致；資訊相同，沒有理由增加第二種外形 |
| 每項的鍵集合開放（忽略多出的鍵） | 兩個解析程式對多出的鍵可能不同處理；與 FM-2、CL-E1-4、CL-E1-7 的封閉原則不一致。G-10 由快取轉換時去掉多餘的鍵即可 |
| 接受空清單 | 第 3 項第 4 點 |
| 由 E1-6／E1-7 核對名稱屬於 RE-1 的 12 個名稱 | `public12+c1` 時 C1 的名稱是私有的，程式無法核對；名稱是否如實由來源（G-10，acceptor 授權的步驟）與凍結的雜湊承擔（與 CL-E1-7 第 2 項同一原則）。也不得為此匯入 `experiments/cr01_checks/routing_landmarks.py`：它在匯入時會嘗試讀取 `data/private/` 下的檔案 |
| 修改 E1-2 加入共用的地標解析函式 | #18 已結案；R-19-9 寫定 E1-3 不解析內容；E1-6、E1-7 依同一條 CL 各自實作並以同一組案例測試即可（R-23-16） |

### 1.4 對 #22 的要求

- **R-22-8（行為）。** `_landmarks` 依 CL-E1-18：在現行檢查之外，**拒絕空清單**（開啟任何 GPX 之前，原因 `landmarks`）。去掉「provisional（Q-DA-22-1）」的字樣（`LANDMARKS_KEY` 的註解、`_landmarks` 的說明），改為引用 CL-E1-18。其他現行檢查維持（它們已符合 CL-E1-18 第 2、3、5 項）。
- **R-22-9（測試）。** 地標檔內容的參數化測試（現行 `LANDMARK_CONTENT`）每個案例都經 `refused()` 證明 GPX 開啟次數為 0、封存檔與開封紀錄（CL-E1-19）都不存在。至少包含：頂層是陣列；頂層物件沒有 `landmarks`；`landmarks` 不是陣列；頂層多一個鍵；**空陣列**；某項不是物件；某項多一個鍵；某項少一個鍵；`name` 是空字串或不是字串；`name` 重複；`source` 是空字串或不是字串；`lat` 或 `lon` 是字串、布林或 `null`；`lat` 超出 ±90、`lon` 超出 ±180；`1e999` 與 `NaN` 字面；某項內的重複鍵；帶 BOM 的檔案。另有一個接受的案例：座標恰在端點（例如 `lat = 90`、`lon = -180`）與整數座標的地標檔通過開啟前的檢查。「頂層多一個鍵」的案例改用非空的 `landmarks`，使它不因空清單而被拒絕。

## 2. C-22-3：CL-E1-19 開封紀錄與開啟 GPX 之後的失敗

### 2.1 已核對的事實

1. **條文。** IS-5：「已存在時在開啟任何 GPX 之前拒絕，所以保留行程的原始檔只讀一次」。`DESIGN.md` §6.2：「4 趟保留行程由隔離的評估腳本在凍結之後讀取，產生一份封存的衍生資料……之後不再讀原始檔」。IS-7：以真實資料執行就是解封，屬 acceptor。「取代與作廢」：「讀取保留行程之後，封存資料綁定它所用的凍結清單（IS-5），不再取代」。A-8：同意保留行程讀第二次屬 contract change，acceptor。
2. **#22 的現況。** D-22-7：先開啟配速行程（參考軌跡），後開啟保留行程。D-22-11：開啟之後的任何失敗以 `HoldoutRefused(opened=True)` 回報，不寫封存檔；CLI 印「refused after opening GPX files」。`opened=True` 同時涵蓋「只開啟了配速行程」與「已開啟保留行程」兩種情形。
3. **現況下的缺口。** IS-5 防止第二次讀取的機制只有「封存檔已存在」。開啟保留行程之後失敗時沒有封存檔，所以**同一個封存目錄的第二次執行會通過 IS-2，再讀一次保留行程**。現行測試 `test_ac6_a_failure_after_opening_writes_no_archive_and_says_so`（第 947–959 行）在第一次失敗之後以同一組參數再呼叫 `main`，第二次執行同樣開啟了 GPX（又在開啟之後失敗），正是這個情形；在合成資料上沒有後果，在真實資料上就是未經授權的第二次讀取。
4. **真實資料上是否會在開啟之後失敗** **NOT VERIFIED**（RB-7，required authority = acceptor）；本 DA 沒有讀取任何行程。

### 2.2 E-DA 判定：不成立

- **(D1) 不成立。** 候選：(i) 現況（失敗時不留任何紀錄）；(ii) 開啟第一個保留行程之前寫一次開封紀錄，IS-2 檢查它；(iii) 失敗之後才寫一份失敗紀錄。後果確實不同：(i) 在失敗之後不阻擋第二次讀取；(iii) 在程序被中斷（例如強制結束、斷電）時沒有紀錄；(ii) 兩者都涵蓋。證據足以裁決：IS-5 明寫存在檢查的目的就是「原始檔只讀一次」，(i) 在最需要它的情形失效；(ii) 是同一機制（寫入一次、存在即拒絕）在同一目的上的完整適用，不新增檢查的類別。
- **(D2) 不成立。** 本 DA 對開啟之後的失敗沒有先前的決定；D-22-11 是 Executor 的做法。沒有 FA ruling 或 Reviewer finding 涉及。
- **acceptor 的部分不在 E-DA 範圍內。** 「是否允許第二次讀取」不是設計問題，是 accepted 語義的變更（A-8），照常 route 至 acceptor（治理 §2.5：能力不足不是補契約缺口的方法；這裡也不是能力問題）。

### 2.3 裁決（CL-E1-19）

1. **開封紀錄。** E1-6 在 IS-2、IS-3 的全部檢查通過、配速行程（參考軌跡）都已讀取之後，**在第一次嘗試開啟任何保留行程 GPX 之前**，於封存目錄以「不存在才建立」（E1-2 `write_text_once`，UTF-8、只用 LF、`allow_nan=False`）寫出 `e1-holdout-opened.json`：
   - JSON 物件，鍵集合恰為 `format`（固定 `e1-holdout-opened/1`）、`manifest_id`、`manifest_sha256`（規則 T，與封存檔的同一值）、`holdout`（`count`、`list_sha256`）、`created_at`（`+08:00`，與同一次執行的封存檔相同）、`data_origin`。
   - 不含 `trip_id`、座標、檔名、路徑或任何行程的時間。
   - 寫入失敗（含檔案已出現）時拒絕，**不開啟任何保留行程**。
2. **IS-2 的「封存檔不存在」** 讀作：封存目錄中 `e1-holdout-archive.json` 與 `e1-holdout-opened.json` **都不存在**（以 `lexists` 判定）；任一存在就在開啟任何 GPX 之前拒絕，既有檔案的位元組不變。封存目錄的位置規則（D-22-2）同樣適用於開封紀錄。
3. **失敗的階段。** E1-6 的每一個失敗都屬於下列三種之一，例外（屬性）與 CLI 的標準錯誤都必須明確區分，訊息不含任何值：
   - **開啟任何 GPX 之前**：沒有 GPX 被開啟。
   - **只開啟了配速行程**：至少一個配速行程 GPX 被開啟，**沒有任何保留行程 GPX 被開啟，保留行程仍未解封**；包括開封紀錄寫入失敗。CLI 必須寫明沒有保留行程被開啟。
   - **開啟了保留行程**：自第一次嘗試開啟保留行程 GPX 起（保守計算：嘗試即算），之後的任何失敗（GPX 無法解析、列不符契約 1、熟悉度不是兩個值之一、封存檔寫入失敗等）。CLI 必須寫明保留行程已被開啟、沒有寫出封存檔、開封紀錄留在封存目錄。
4. **失敗之後。** 不寫出部分的封存檔（IS-5、FM-8）；不自動重試；腳本從不刪除、移動或改寫開封紀錄與封存檔。成功時兩個檔都留在封存目錄（標準輸出不變：只有趟數與封存檔的 SHA-256）。
5. **E1-7。** 開封紀錄不是封存檔：`report` 只接受 `format` 是 `e1-holdout-archive/1` 的封存檔（IS-5 的核對），不讀、不需要、不修改開封紀錄。
6. **這一列不替 acceptor 作決定。** 開封紀錄只是機械的防護，與封存檔的存在檢查同一性質；它不判斷授權（IS-7 不變），也無法阻擋改用另一個封存目錄執行——那就是第二次讀取，屬 acceptor（第 2.4 節）。

### 2.4 Acceptor-reserved（本 record 不作決定）

依 SPEC-E1 既有的規則，下列情形會發生，處置全部保留給 acceptor：

| # | 情形 | 依既有規則的後果 | 保留給 acceptor 的決定 |
| --- | --- | --- | --- |
| AR-22-1 | 任何以真實資料執行 E1-6，包括「只開啟了配速行程」之後的再次執行 | 每一次真實執行都是解封的執行（IS-7）；「只開啟了配速行程」之後保留行程仍未被讀過，再執行不是第二次讀取，但仍是一次真實執行 | 是否執行、何時執行（OC-1 §4.2、RB-7(2)、G-13） |
| AR-22-2 | 「開啟了保留行程」之後沒有封存檔 | 第二次讀取違反 `DESIGN.md` §6.2「之後不再讀原始檔」與 IS-5，屬 contract change（與 A-8 同類） | 是否同意第二次讀取、以什麼條件 |
| AR-22-3 | 「開啟了保留行程」之後需要修改 FM-6 範圍內的程式（例如修正造成失敗的錯誤） | 程式一改，凍結清單的 FM-8 核對就不再通過；「取代與作廢」不允許在讀取保留行程之後發布新的凍結清單。任何修改後的再執行都需要 contract change | 是否允許、新的凍結清單如何處置 |
| AR-22-4 | 刪除、移動開封紀錄或封存檔，或改用另一個封存目錄 | 等同允許第二次讀取 | 同 AR-22-2。Agents 不得自行這樣做 |
| AR-22-5 | 沒有封存檔時 E1 報告的保留行程部分 | 不得寫成任何結果；如實寫明「保留行程的評估已執行、在開啟之後失敗、沒有封存資料」（root `CLAUDE.md` 的誠信規則、AP-12） | 之後怎麼處理這一部分（與 G-DOC） |

「只開啟了配速行程」之後若需要修改程式，凍結清單可以在讀取任何保留行程之前依「取代與作廢」由 DA 以 decision record 取代；再執行仍屬 AR-22-1。

### 2.5 對 #22 的要求

- **R-22-10（行為）。** 依 CL-E1-19 第 1～4 項：(a) 開封紀錄的寫出時點、內容與寫入方式；(b) IS-2 的存在檢查涵蓋兩個檔；(c) 三種失敗階段在 `HoldoutRefused` 上可區分（屬性的名稱與值屬 HOW；`opened` 可以保留，但必須另能區分兩種開啟之後的情形），CLI 的標準錯誤依第 3 項寫明是否開啟了保留行程；(d) 不刪除、不改寫兩個檔。模組說明與 D-22-11 的描述同步更新。
- **R-22-11（測試）。** 只用合成資料：
  - (a) 成功的執行：封存目錄恰多出兩個檔；開封紀錄的鍵集合恰為第 1 項所列、`manifest_sha256` 與封存檔相同、只用 LF、不含私有值（以 `_no_private_text` 之類的檢查）。現行「只多出封存檔」的快照斷言改為兩個檔。
  - (b) 只有開封紀錄、沒有封存檔時，API 與 CLI 都在開啟任何 GPX 之前拒絕，開封紀錄的位元組不變。
  - (c) 一個配速行程 GPX 無法讀取：階段是「只開啟了配速行程」，沒有任何保留行程 GPX 被開啟（audit hook 或計數器）、沒有開封紀錄、沒有封存檔；CLI 寫明沒有保留行程被開啟。
  - (d) 開啟了保留行程之後的失敗，至少三種原因各一例（保留行程 GPX 無法解析、列不符契約 1、封存檔寫入失敗）：階段是「開啟了保留行程」、開封紀錄存在、封存檔不存在；**接著以同一組參數再執行（API 與 CLI）在開啟任何 GPX 之前拒絕**，開封紀錄的位元組不變。現行 `test_ac6_a_failure_after_opening_writes_no_archive_and_says_so` 中第二次呼叫 `main` 的斷言依此修改。
  - (e) 開封紀錄寫入失敗（例如檔案在檢查之後出現）：拒絕，沒有任何保留行程 GPX 被開啟。

## 3. C-22-4：CL-E1-20 IS-4「不匯入也不呼叫」的範圍

### 3.1 已核對的事實

1. IS-4：「不建立、不修改任何配速表；不匯入也不呼叫 `create_pace_table`、`build_pace_table`、`loo_folds`、`margin_from_residuals`」。§6.6 AC(5)：「**模組**不匯入也不呼叫……（AST 檢查）」。
2. §6.6 的依賴：E1-2、E1-5。§6.5（E1-5）的依賴是 E1-4，範圍 (f)「呼叫 E1-4 的預測函式」。§6.4（E1-4）AC(1)(2) 要求與 `pace.build_pace_table`、`pace.loo_folds` 的結果相等，`metrics.py` 第 40 行匯入這些函式。所以 SPEC-E1 自己規定的依賴鏈（E1-6 → E1-5 → E1-4 → `pace`）必然把四個函式載入記憶體。
3. #22：AST 測試證明 `holdout_eval.py` 不匯入、不呼叫四個函式，也不直接匯入 `pace` 或 `metrics`；執行期測試 `test_ac5_a_run_calls_no_pace_table_builder`（第 861–870 行）替換了 `moto_copilot.pace.table` 與 `metrics` 命名空間中的四個名稱。**沒有替換 `moto_copilot.pace` 套件命名空間中的同名綁定**（`pace/__init__.py` 由 `.table` 重新匯出），經該路徑的呼叫不會被這個測試抓到。

### 3.2 E-DA 判定：不成立

- **(D1) 不成立。** 「不匯入」若讀作「整個匯入圖都不載入」，與 §6.6、§6.5、§6.4 寫定的依賴同時不可能成立；只有「這個模組自己」的讀法與 SPEC-E1 的其他條文一致，也與 AC(5) 明寫的對象（模組、AST 檢查）一致。IS-4 的目的（不建立、不修改配速表）由「不呼叫」保證，而「不呼叫」可以對整次執行證明。只有一種一致的讀法。
- **(D2) 不成立。** 沒有先前的 DA 決定、FA ruling 或 Reviewer finding 涉及。

### 3.3 裁決（CL-E1-20）

1. **「不匯入」** 的對象是 `experiments/e1_lite/holdout_eval.py` 本身：它的原始碼不匯入這四個函式，也不直接匯入 `moto_copilot.pace` 或 E1-4 的 `metrics`（AST 檢查，AC(5)）。經 SPEC-E1 寫定的依賴（E1-5 → E1-4 → `pace`）間接載入，不違反 IS-4。
2. **「不呼叫」** 適用於 E1-6 的整次執行，包括經任何其他模組的間接呼叫。證據是執行期的測試：在執行之前，把所有已載入模組中綁定到這四個函式物件的名稱都換成會失敗的替身，執行成功而且沒有任何替身被呼叫。
3. Executor 的讀法（D-22-13）正確；Reviewer 依本列判定 AC(5)。

### 3.4 對 #22 的要求

- **R-22-12（測試）。** 執行期測試改為以**物件身分**替換：在 `sys.modules` 中每一個已載入模組的命名空間裡，凡是 `is` 這四個原始函式物件之一的屬性都換成替身（至少涵蓋 `moto_copilot.pace`、`moto_copilot.pace.table`、`metrics`、`geometry`、`holdout_eval`），並斷言替換的綁定數不少於這五處中實際存在的綁定。AST 測試維持。行為不改。

## 4. C-22-2、C-22-5：CL-E1-21

### 4.1 已核對的事實

1. IS-5：「寫到**呼叫者提供的**版控外目錄」；§6.6 範圍：「封存目錄（呼叫者提供、版控外）」；IS-7：「腳本本身不判斷授權」。#22 拒絕凍結檔所在的目錄、凍結清單所在目錄與 `experiments/freeze/`（D-22-2），不判定 git 狀態。`.gitignore` 忽略 `data/private/`、`data/raw/`、`data/bmw/`、`*.gpx`（只讀 `.gitignore` 本身）。
2. IS-3：配速行程「只作 AP-8 的參考軌跡」。FM-3 的 `format` 1 是封閉集合，沒有配速行程 GPX 的雜湊；FM-8 的五項核對不含 GPX；DD-E1-3：「凍結的是 RE-1～RE-9 的規則與地標檔」。參考軌跡只影響保留行程的熟悉度（描述性的分層，不影響 H1、gate 或 M1 的預測；AP-8 依據欄）。

### 4.2 E-DA 判定：不成立（兩題）

- **C-22-2 (D1)**：候選「腳本以 git 判定」與「由呼叫者保證」。條文把「版控外」寫成呼叫者提供的目錄的性質，並寫明腳本不判斷授權；證據足以裁決。**(D2)**：沒有先前的決定或爭議。
- **C-22-5 (D1)**：候選「以參考 GPX 重建的列與凍結的列核對」與「不核對」。SPEC-E1 以封閉的清單列出凍結的內容與核對項目（FM-3、FM-8、IS-2、DD-E1-3），沒有 GPX；參考軌跡的用途只是描述性的分層。另外，在真實資料上增加一項開啟前的比對，若因重建的細節不同而誤拒，會在解封當天擋住執行，而這項比對從未在真實資料上驗證（**NOT VERIFIED**，RB-7）。證據足以裁決為不要求。**(D2)**：沒有先前的決定或爭議。

### 4.3 裁決（CL-E1-21）

1. **版控外。** IS-5 的「版控外」是呼叫者對封存目錄的保證；E1-6 不以 git 或 `.gitignore` 判定，也不為此新增呼叫 git 的程式。E1-6 的責任維持 D-22-2（目錄必須已存在、不是凍結檔所在的目錄、不在 `experiments/freeze/`）與 CL-E1-19（兩個檔都只寫一次）。真實執行時，封存目錄是否在版控外由解封的指示指定、由執行者在該 work item 的紀錄中確認（例如位於 repo 之外，或位於被忽略的私有目錄中）；這是 W-E1-RUN 的一部分（AR-22-1，acceptor）。模組說明與 CLI 說明寫明這是呼叫者的保證（現行 `--archive-dir` 的說明已寫明）。
2. **參考 GPX。** E1-6 不要求、本 Ticket 也不加入「以參考 GPX 重建的列與凍結的列核對」。參考軌跡的完整性由 IS-3 的開啟條件（確切名稱、一般檔案、不是連結、只有一個 hard link）與研究用配速表的 `trip_ids` 承擔。E1-7 `pace-geometry` 有同類的情形，本列不就它裁決；#23 若認為需要，依治理 §2.4 route 至 DA。

## 5. 對 #23、G-10 與 SIA 的影響

### 5.1 #23（E1-7）

- **R-23-15（地標檔）。** 凡是讀地標檔的子命令（至少 `pace-geometry`；`engine-pairs`、`fetch-engine-times` 若讀它也同樣），依 R-22-2（R-23-1）以 `verify_landmarks_file` 核對後，以同一份位元組（再以規則 B 核對）用 `parse_strict_json` 解析，並依 CL-E1-18 第 2～7 項檢查；不合格時在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止。地標的名稱與座標只取自這份檔案。
- **R-23-16（測試與匯入）。** 測試包含 R-22-9 所列的每一類拒絕案例至少一例（每例證明沒有開啟 GPX、沒有請求、沒有輸出）與一個端點座標的接受案例。`run_e1.py` 不匯入 `holdout_eval`（保持 IS-1、SE1-AC3 可由匯入圖核對），也不匯入 `experiments/cr01_checks/` 下的任何模組。E1-7 AC(1) 的合成整合所用的地標檔符合 CL-E1-18。
- **R-23-17（封存目錄）。** `report` 只把 `format = e1-holdout-archive/1` 的檔案當作封存檔；開封紀錄不是封存檔（CL-E1-19 第 5 項）。E1-7 的任何子命令都不寫入、不刪除、不移動封存目錄中的檔案。E1-7 AC(1) 的合成整合經過 E1-6，所以封存目錄中會有開封紀錄，`report` 照常產生輸出。

### 5.2 G-10（地標檔的產生；BLOCKED，acceptor）

本 record 不產生、不授權產生地標檔。G-10 在 acceptor 授權執行時（RB-7 的路徑授權或地名查詢的網路請求指示；AQ-3 的名稱範圍）必須：

- 產生 CL-E1-18 外形的 `landmarks.json`。既有快取的外形不同（第 1.1 節第 6 項），要轉換：每項只留 `name`、`lat`、`lon`，加上 `source`；去掉 `note`、`routes` 與其他鍵；沒有座標的名稱不列入，列入與省略的**名稱與個數**記在 G-10 的工作紀錄（不記座標）。
- `source` 寫座標的出處（例如查詢服務與該筆結果的識別碼）；不得含公開地標以外的位置資訊或任何私有資料。
- 在凍結（G-11）之前以 CL-E1-18 核對該檔；凍結之後才發現不合格時，只能在讀取任何保留行程之前依「取代與作廢」重新凍結。
- acceptor 也可以決定不提供地標檔（`landmarks: null`），不變。地標檔是否進版控仍依 RB-7(3)（不變）。

### 5.3 SPEC-E1 SIA

- SE1-AC2：E1-7 AC(1) 的端到端合成測試所用的地標檔符合 CL-E1-18，而且經過 E1-6 的開封紀錄（CL-E1-19）。
- SE1-AC3：E1-6 只在開封紀錄寫出之後開啟保留行程；開封紀錄或封存檔存在時不開啟任何 GPX；`run_e1.py` 不匯入 `holdout_eval`（R-23-16）。
- SE1-AC4：E1-6 與 E1-7 對 R-22-9 的同一組地標檔案例的接受與拒絕一致。
- SIA 不得把 G-10、AR-22-1～AR-22-5 記為已涵蓋（SPEC-E1 第 8.2 節）。

## 6. 是否改變 accepted 語義；boundary；acceptor

**否。**
- CL-E1-18 寫定 RE-1 只列了欄位的地標檔的外形；CL-E1-19 是 IS-5「只讀一次」與 `DESIGN.md` §6.2「之後不再讀原始檔」在失敗情形的完整適用，沒有放寬它；CL-E1-20、CL-E1-21 是條文的讀法。都屬治理 §5.3 第 2 類。
- 沒有新增 Must、沒有引入 Should、沒有恢復任何 Scope Reduction，沒有修改 OC-1 Acceptance Boundary；E1 Lite 的正式執行與保留行程的解封仍保留給 acceptor（OC-1 §4.2）。
- **在 OC-1 boundary 內**：OC-1 §2.1 第 5 項的 E1 Lite 程式；不涉及私有資料、網路或付費。
- **需要 acceptor 的事項**：第 2.4 節 AR-22-1～AR-22-5，與第 5.2 節 G-10 的執行（既有的 A-4、A-5、A-7、A-8 的具體情形，不是新的請求）。本 record 沒有替 acceptor 決定其中任何一項，也沒有授權任何真實執行。
- **Escalation：沒有**（第 1.2、2.2、3.2、4.2 節）。

## 7. 受影響的 work items 與給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #22 | R-22-8～R-22-13（targeted correction，可以現在派工；只改 `holdout_eval.py`、`tests/test_e1_holdout_eval.py`、worklog）；之後 R1 | Orchestrator；#22 Executor |
| #23 | R-23-15～R-23-17（與既有的 R-23-1～R-23-14 並列） | #23 Executor |
| #18、#19、#20、#21 | 沒有影響；E1-2、E1-3 不變（R-19-9 維持） | — |
| #17 | 沒有影響；`E1-AP-v1` 不改版（CL-E1-18 第 9 項） | — |
| G-10（W-E1-LM） | 第 5.2 節 | acceptor |
| W-E1-RUN | 第 2.4 節 AR-22-1～AR-22-5；CL-E1-21 第 1 項的確認 | acceptor |
| SPEC-E1 SIA | pack 加入本 record；第 5.3 節 | Orchestrator；SIA reviewer |
| C-22-6（封存檔結構是 #23 的輸入） | 本 record 沒有受派工裁決；結構以 #22 結案時的模組說明與 D-22-8 為準，有疑義時 route 至 DA | Orchestrator／#23 Executor |

- **R-22-13（紀錄）。** Worklog：D-22-9 去掉「暫定」，依據欄引用 CL-E1-18 與本 record；D-22-11 依 CL-E1-19 改寫；D-22-13 引用 CL-E1-20；C-22-1～C-22-5 標為已裁決（CL-E1-18～CL-E1-21），C-22-3 的後續寫明 AR-22-1～AR-22-5 屬 acceptor；E-2 的表加入 R-22-8～R-22-12 的測試；E-6 的突變檢查至少加入：接受空的地標清單、不寫開封紀錄、IS-2 不檢查開封紀錄、在開封紀錄之前開啟保留行程、失敗時刪除開封紀錄、把「開啟了保留行程」標成「只開啟了配速行程」、執行期測試只替換部分綁定；E-1 重跑 pytest 並記錄完整輸出。

既有 evidence：#22 的 AC(1)～(7) 與 R-22-1～R-22-7 的測試證據，除了 R-22-11 (a)、(d) 指明要修改的兩個斷言之外，不受本 record 影響。

## 8. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue22-qda.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續七）」：CL-E1-18～CL-E1-21；既有文字沒有改動 |

讀過：
- Bindings m3 第 3.2 節、第 7 節、RB-7、SA-1 的列；治理本文的章節標題與 §5.3；
- `derivation-spec-e1.md` 全文（含第 13 節 CL-E1-1～CL-E1-17）；
- `decision-20261118-issue17-c171.md`、`decision-20261118-issue18-c181.md`、`decision-20261119-issue18-qda.md`、`decision-20261119-issue18-qda1-escalated.md`、`decision-20261119-issue19-qda.md`、`decision-20261119-issue21-qda.md`、`decision-20261119-issue20-qda.md`、`decision-20261119-issue20-qda2-escalated.md` 中提到地標、#22、#23 的行；`decision-20261119-issue21-qda.md` 的格式；
- worklog `issue-22.md` 全文；run record 事件 46；
- `experiments/e1_lite/holdout_eval.py` 全文；`tests/test_e1_holdout_eval.py` 中地標、AC(5)、開啟之後失敗的測試段落；
- `src/moto_copilot/contracts/freeze_manifest.py` 中地標、`parse_strict_json`、`verify_landmarks_file`、`write_text_once` 的段落；`experiments/e1_lite/freeze.py` 中地標的段落；`experiments/e1_lite/geometry.py` 的匯入與 `_check_landmarks`、`landmark_passes`；`experiments/e1_lite/metrics.py` 的匯入；`src/moto_copilot/pace/__init__.py` 的匯出；
- `experiments/cr01_checks/routing_landmarks.py` 前 80 行（只讀原始碼，沒有執行，沒有開啟它所指的任何檔案）；`experiments/e1_lite/ANALYSIS_PLAN.md` 的 RE-1 行；
- `DESIGN.md` §6.2 的「分析計畫」「參數的來源與凍結」「和 E2 Oracle 的先後順序」段落與地標、保留行程、封存相關的行；OC-1 的 §2.1 第 5 項、§4.2、AB-10、AB-11；`.gitignore`。

執行：`git log --oneline -3`（HEAD `8b03931`）；以上檔案的 `grep`／`sed` 閱讀，搜尋都指定 `DESIGN.md`、`docs/`、`src/`、`tests/`、`experiments/` 下的明確路徑。

沒有讀取、列出或搜尋 `data/`，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本，沒有執行 pytest，沒有讀 `.env`，沒有網路請求，沒有碰 GitHub。沒有修改實作、測試、worklog、audit／run record、`DESIGN.md`、`docs/spec/` 或 `docs/requirement/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: Q-DA-22-1——E-DA 不成立；CL-E1-18：地標檔是恰有 `landmarks` 一個鍵的 JSON 物件，值是非空陣列，每項恰有 `name`（非空、不重複）、`lat`、`lon`（範圍內的有限 JSON 數字）、`source`（非空字串），以 `parse_strict_json` 解析（CL-E1-6 全部適用），兩層的鍵集合封閉，順序沒有意義；E1-2、E1-3 不變；#22 要修改（R-22-8、R-22-9），#23 R-23-15、R-23-16，G-10 依第 5.2 節產生。C-22-3——E-DA 不成立；CL-E1-19：開啟第一個保留行程之前寫一次開封紀錄，它或封存檔存在即在開啟任何 GPX 之前拒絕，失敗分三種階段回報；#22 要修改（R-22-10、R-22-11），#23 R-23-17；第二次讀取與之後的處置（AR-22-1～AR-22-5）保留給 acceptor，本 record 不作決定。C-22-4——E-DA 不成立；CL-E1-20：「不匯入」指本模組、「不呼叫」指整次執行；#22 行為不改，執行期測試補齊（R-22-12）。C-22-2、C-22-5——E-DA 不成立；CL-E1-21：版控外是呼叫者的保證，參考 GPX 不另核對；#22 不需要為此修改。紀錄 R-22-13。不改變 accepted 語義；在 OC-1 boundary 內；acceptor-reserved 事項 fail closed 交 acceptor；沒有 escalation。
