# Decision record — #22 的 Q-DA-22-3（CL-E1-23：地標檔的字串必須是 Unicode scalar value 組成的文字；開啟前可判定的寫出失敗）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue22-qda3`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；同一 DA 續派；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3` 事件 53～55：Alternate `docs/governance/records/audit/issue-22-c1-alt.md` 第 6 節的 routing signal O-ALT-22-01；FA ruling `docs/governance/records/decisions/ruling-20261119-issue22-c1.md` 第 3.3 節把它 route 為 **Q-DA-22-3**（第 3.4 節的分支依本 record 機械選擇） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。裁決是 clarification（治理 §5.3 第 2 類）：CL-E1-23，同日追加到 `derivation-spec-e1.md` 第 13 節末；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `e76d80e`；cycle 1 受審 subject `fdf027c`（程式與 `5bca393` 相同）。本 DA 唯讀 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§4.2、§5.3；Bindings m3 第 3.2 節 E-DA (D1)、(D2)、第 7 節；`derivation-spec-e1.md` RE-1、RE-9、IS-2、IS-5、第 5 節 G-10、第 13 節 CL-E1-1、CL-E1-6、CL-E1-7、CL-E1-18、CL-E1-19、CL-E1-22；`decision-20261119-issue22-qda.md`（R-22-8、R-22-9、R-23-15、R-23-16、§5.2、§5.3）；`decision-20261119-issue22-qda2.md`（§3.5）；FA ruling 第 2～3 節；前例 `decision-20261119-issue18-qda.md`（Q-DA-18-2 的 E-DA 判定） |

## 0. 結論摘要

| 項目 | 內容 |
| --- | --- |
| E-DA | (D1)、(D2) 都不成立（第 2 節）。沒有 escalation |
| 裁決 | **CL-E1-23**：地標檔中的每一個字串（`name` 與 `source`）都必須只由 Unicode scalar value 組成，也就是不含 U+D800～U+DFFF 的任何碼位（以 JSON escape 寫成的未配對代理字元是典型例子）。含這種字串的地標檔依 CL-E1-18 **不合格**：E1-6 在開啟任何 GPX 之前拒絕（IS-2、CL-E1-18 第 7 項），E1-7 依 R-23-15 同樣拒絕，G-10 產生時不得寫出這種字串。另外寫定一般原則：開啟前就能判定「寫出時必然失敗」的輸入，一律在開啟前拒絕；本 DA 的盤點顯示，E1-6 的輸入中只有地標檔的字串需要新增檢查（第 3.3 節） |
| **#22 是否受影響** | **是：#22 的實作要因 Q-DA-22-3 修改**（R-22-19～R-22-21）。可修改的檔案與 FA ruling 第 3.2 節的封閉清單相同：`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、`docs/governance/records/worklog/issue-22.md`；不需要其他檔案；E1-2、`geometry.py` 不變 |
| 是否改變 CL-E1-19 第 (3) 項或 CL-E1-22 第 (3) 項 | **否**。兩項原文照舊；**R2-22-01 的契約前提仍成立**（第 4 節） |
| #23 | R-23-18（第 5.1 節） |
| G-10 | 第 5.2 節 |
| Accepted 語義／boundary | 不改變；在 OC-1 boundary 內 |
| Acceptor | 沒有新增事項；AR-22-1～AR-22-5、G-10 的執行照舊保留給 acceptor |

依 FA ruling 第 3.4 節的順序：(c) 不成立（在 boundary 內，不交 acceptor）；(d) 不成立（不改變 CL-E1-19 第 (3) 項、CL-E1-22 第 (3) 項，R2-22-01 的契約前提仍成立）；**(b) 成立**（#22 要修改）。

## 1. 已核對的事實

1. **O-ALT-22-01**（Alternate 第 6 節）。依現行 CL-E1-18 第 (3)、(5) 項，`name` 以 JSON escape 寫成未配對代理字元（例如 `\ud800`）的地標檔合格：`parse_strict_json` 接受它，它通過 IS-2，E1-3 也能凍結它（R-19-9 只雜湊、不解析，觸發的位元組是純 ASCII）。這樣的名稱進入封存內容時，CL-E1-22 第 5 項的 UTF-8 編碼必然失敗，而且是在保留行程開啟之後。Alternate 把它列為契約是否足夠的 routing signal，不是 finding，也沒有主張 CL-E1-18 的任何既有規則錯誤。
2. **FA 的精確化**（ruling 第 2.3 節末段）。只有某趟保留行程選出的路段用到這個地標、名稱因而進入 `trips[].segments[]` 的 `from`／`to` 時，發布才會失敗；沒有用到時，執行可能成功。不論哪一種，現行 IS-2 都無法在開啟前判定，而一旦失敗，必定在開啟之後。FA 沒有以證據推翻或爭議 CL-E1-18（ruling 第 3.3 節「E-DA」段）。
3. **機制**（FA 第 2.3 節 A1～A3，本 DA 沒有重跑）。`json.loads` 把 `\ud800` 解碼成含孤立代理碼位的 Python `str`；`json.dumps(..., ensure_ascii=False)` 照常序列化；`str.encode("utf-8")` 拋出 `UnicodeEncodeError`。U+D800～U+DFFF 不是 Unicode scalar value，任何合法的 UTF-8 位元組序列都無法表示它。配成對的 escape（例如 `😀`）會被 `json.loads` 合併成一個 scalar value（U+1F600），可以編碼。
4. **現行 `_landmarks`**（`holdout_eval.py` 第 276～314 行）：檢查外形、非空、不重複、座標的型別與範圍；沒有檢查字串能否編碼。`source` 被檢查，但不使用、不寫進任何輸出。
5. **開封紀錄與封存檔的內容來源**（`holdout_eval.py` 第 570～607 行，與第 3.3 節的盤點）：
   - `manifest_id`、`manifest_sha256`、`holdout.count`、`holdout.list_sha256`、`created_at`、`data_origin`、`ingest_version`、`title`、`format`；
   - 保留行程的衍生列（由保留行程 GPX 經 `build_rows` 產生，帶行程對照表的 `trip_id`、`route_id`）；
   - 每趟的 `trip_id`、`overlap`；
   - 每段的地標名稱對、`along_m`、子軌跡的點與 RE-6 的列。
6. **前例。** `decision-20261119-issue18-qda.md` 的 Q-DA-18-2：CL-E1-4 寫了「`NaN` 或無限大」，沒有討論溢位字面 `1e999`；Alternate 與 FA 只請求解釋。該 DA 判定 (D2) 不成立，以 CL-E1-6 澄清為「解析後不是有限數的任何數字」。

## 2. E-DA 判定（先做）

- **(D2) 不成立。**
  - O-ALT-22-01 是經 route 的 Reviewer 觀察，也涉及本 DA 的 CL-E1-18；但它沒有推翻或爭議 CL-E1-18 已寫定的任何一項，指出的是 CL-E1-18 **沒有討論**的一類輸入（無法以 UTF-8 表示的字串）。FA 也明寫沒有推翻或爭議 CL-E1-18。
  - 這與 Q-DA-18-2 的結構相同（第 1 節第 6 項）：先前的決定沒有處理某一類拼寫，Reviewer 指出缺口而請求解釋。本 DA 依同一判準判定 (D2) 不成立。
  - 本 record 寫定的規則沒有收回 CL-E1-18 的任何規則，只是同一條「嚴格 UTF-8 JSON」要求（CL-E1-18 第 1、5 項）在字串上的適用。
  - 若之後 cycle 2 的 Reviewer、FA 或 SIA 以證據爭議 CL-E1-23 或本 record 的盤點，該問題符合 (D2)，應以 escalated mapping 裁決。
- **(D1) 不成立。** 候選：(i) 把這類字串列為不合格，在開啟前拒絕；(ii) CL-E1-18 不變，只靠 R2-22-01 的修正如實回報。兩者後果確實實質不同：(ii) 會白白用掉唯一一次保留行程的讀取（H-3）。但證據足以裁決為 (i)：
  - CL-E1-18 第 (7)、(8) 項的目的，就是讓不合格的地標檔在讀取保留行程之前被發現；IS-2 的設計（D-22-12 預先核對 `trip_id`、`route_id` 的 pattern）也是在開啟前排除開啟後必然的失敗。
  - CL-E1-18 第 (1) 項把地標檔定為 UTF-8 的嚴格 JSON。孤立代理碼位不是 Unicode scalar value，沒有任何 UTF-8 表示；含它的字串不是 UTF-8 文字可以表示的內容，與第 (1) 項的語意不一致。
  - RE-1、RE-9：`name` 是公開地標的名稱，`source` 是出處；兩者都是正常的文字，合理的值不會含孤立代理碼位。(i) 不會誤拒任何合理的值。
  - (ii) 也不是 R2-22-01 的替代：兩者互補（第 4 節），FA 與 Alternate 都已指出這一點。
  - 剩下的子問題（判定的範圍、`source` 是否適用、檢查地點）都由上述目的機械推出（第 3 節），不是後果實質不同而證據不足的選擇。

## 3. 裁決（CL-E1-23）

### 3.1 地標檔的字串

1. **規則。** 地標檔中每一個字串值（每項的 `name` 與 `source`）都必須只由 Unicode scalar value 組成，也就是**不含 U+D800～U+DFFF 的任何碼位**。等價的判定：該字串可以嚴格地以 UTF-8 編碼（`str.encode("utf-8")` 不拋錯）。判定方式屬 HOW，但結果必須與此等價，而且不依賴 Python 版本的特定行為。
2. **範圍。** 只加這一項；不另訂字元集合，不禁止控制字元、空白、非 ASCII 或任何 scalar value（它們都可以寫出；JSON 序列化會跳脫控制字元，不會產生 CR，CL-E1-22 第 5 項的 CR 檢查不受影響）。配成對的代理 escape 被解析成一個 scalar value，是合格的。
3. **`source` 也適用**，雖然它不寫進任何輸出：理由是第 2 節所述的 UTF-8 文字語意，以及讓 E1-6、E1-7、G-10 對同一份檔案的接受與拒絕不依「該字串之後是否被寫出」而定。
4. **不合格的處置**依 CL-E1-18 第 7 項：E1-6 在開啟任何 GPX 之前拒絕（原因 `landmarks`，訊息不含值）；E1-7 在開啟任何 GPX、送出任何請求或寫出任何輸出之前停止；不略過、不改記、不回退。CL-E1-18 第 8 項同樣適用：E1-3 不變；凍結後才發現時，只能在讀取任何保留行程之前重新凍結。
5. **是否依地標有沒有被用到而定：否。** 判定只看已核對的地標位元組，在開啟前完成；沒有被任何路段用到的地標含這種字串時同樣不合格。

### 3.2 一般原則：開啟前可判定的寫出失敗

E1-6 在開啟任何保留行程 GPX 之前，必須確定：凡是**由開啟前已知的輸入決定**、而且之後會寫進開封紀錄或封存檔的值，依 CL-E1-22 第 5 項都可以寫出——字串可以以 UTF-8 編碼，數值是有限數，序列化不會因型別而失敗。不成立的輸入是不合格的輸入，在開啟前拒絕。由保留行程 GPX 的內容或開啟之後的計算決定的值，不在此原則內：它們的失敗依 CL-E1-19 第 3 項、CL-E1-22 第 3 項如實回報（R2-22-01 的範圍）。

### 3.3 E1-6 的盤點（本 DA 依原始碼閱讀；FA ruling 第 3.3 節第 2 項）

| 寫進開封紀錄或封存檔的值 | 來源與開啟前已有的保證 | 是否需要新檢查 |
| --- | --- | --- |
| `manifest_id`、`data_origin`、`holdout.list_sha256`、`holdout.count` | 經 E1-2 `read_manifest`／`verify_freeze` 的結構檢查：`manifest_id` 是 `FM-[0-9]{8}-[0-9]{2}`，`data_origin` 是列舉，雜湊是 64 個小寫十六進位字元，`count` 是整數（FM-3、FM-5、CL-E1-7） | 否 |
| `manifest_sha256` | `read_manifest` 的規則 T 值（十六進位） | 否 |
| `ingest_version` | `IngestParams()`，IS-2 已核對等於清單中符合 CL-E1-7 語法的值 | 否 |
| `created_at`、`format`、`title` | 時鐘的 ISO 字串與程式常數 | 否 |
| 衍生列的 `trip_id`、`route_id`；每趟的 `trip_id` | 行程對照表；D-22-12 在開啟前以契約 1 的 pattern 核對（ASCII） | 否 |
| 衍生列的其他值、`overlap`、子軌跡的點、RE-6 的列、`along_m` | 保留行程 GPX 與開啟後的計算 | 不在第 3.2 節的範圍（開啟後如實回報）。座標與 `trip_role` 等由契約 1 驗證 |
| 每段的地標名稱對（`from`、`to`） | **地標檔的 `name`**（經 `geometry` 原樣帶入） | **是：CL-E1-23 第 3.1 節** |
| 地標的座標 | 地標檔；CL-E1-18 已要求有限數，而且座標不寫進封存檔 | 否 |
| 行程對照表的 `source_file`、`trip_role` | 只用於開啟與角色比較，不寫出 | 否 |

結論：開啟前已知、會寫出、而現行檢查沒有涵蓋的值，只有地標的 `name`。Executor 在 rework 中若發現其他同類路徑，依 FA ruling 第 3.2 節第 4 項在封閉清單內一併處理並在 worklog 列出；需要補語義時 route 至 DA。

## 4. 與 R2-22-01、CL-E1-19 第 (3) 項、CL-E1-22 第 (3) 項的關係

- **不改變** CL-E1-19 第 (3) 項與 CL-E1-22 第 (3) 項：「每一個失敗」都要以規定的階段與陳述離開，原文照舊。
- **R2-22-01 的契約前提仍成立。** CL-E1-23 只把一個**開啟前可判定**的入口移到開啟前；寫出步驟中的序列化與編碼失敗仍可能由其他路徑出現（FA 與 Alternate 的非有限數入口），所以發布點的階段包裝仍是必要的。兩者互補：CL-E1-23 避免白白用掉保留行程的讀取，R2-22-01 的修正保證任何殘餘失敗都被如實回報。
- 對 FA ruling 第 3.2 節 closure 證據第 1 項：地標名稱入口在開啟前就被拒絕，所以第 1 項改為**該拒絕的測試**（R-22-20）；封存檔發布點的「結果 1」證據由第 2 項（`allow_nan=False` 入口）承擔，正如該節所預先寫明。

## 5. 對 #22、#23、G-10 的要求

### 5.1 #22（受影響）

- **R-22-19（行為）。** `_landmarks` 依 CL-E1-23 第 3.1 節，在現行檢查之外，拒絕 `name` 或 `source` 含 U+D800～U+DFFF 碼位的地標檔：開啟任何 GPX 之前，原因 `landmarks`，訊息不含值。`_landmarks` 的說明加上這一條並引用 CL-E1-23。
- **R-22-20（測試）。** 合成地標檔的位元組是純 ASCII、以 JSON escape 寫入代理碼位，地標檔的雜湊依既有 helper 由 E1-3 凍結（使它通過 `verify_landmarks_file`，只有內容不合格）。案例至少包含：
  - `name` 含 `\ud800`；`name` 含 `\udfff`；`source` 含 `\ud800`。每例經 `refused()` 證明 GPX 開啟次數為 0、沒有開封紀錄、沒有封存檔，CLI 的訊息不含值。其中 `name` 的一例，讓該地標位於某趟合成保留行程會選出的路段上（與 FA ruling 第 3.2 節 closure 證據第 1 項的情境相同），證明即使它會被用到，拒絕也發生在開啟前。
  - 接受的案例：`name` 含配成對的 escape（例如 `😀`）與非 ASCII 的一般文字（例如中文的合成名稱）；它們通過開啟前的檢查，執行成功時封存檔可以嚴格解析。
  - 與 R2-22-01 同一 cycle 2 的 rework 一起進行。FA ruling 第 3.2 節 closure 證據第 1 項依第 4 節改為本項的拒絕測試；第 2、3 項照舊。
- **R-22-21（紀錄與突變）。** Worklog：
  - 記載 Q-DA-22-3 已裁決（CL-E1-23，FA ruling 分支 (b)）。
  - E-2 的表加入 R-22-19、R-22-20。
  - E-6 的突變至少加入：去掉代理碼位的檢查；只檢查 `name` 不檢查 `source`；把配成對的 escape 也拒絕。三種都要被測試抓到。
  - E-1 在 cycle 2 的最終 subject 重跑全套 pytest。
- **可以修改的檔案**：與 FA ruling 第 3.2 節的封閉清單相同，`experiments/e1_lite/holdout_eval.py`、`tests/test_e1_holdout_eval.py`、`docs/governance/records/worklog/issue-22.md`。本 record 不要求修改其他檔案；E1-2（`src/moto_copilot/contracts/freeze_manifest.py`）、E1-3、`geometry.py` 不變。

### 5.2 #23（E1-7）

- **R-23-18。** R-23-15 的地標檔檢查包含 CL-E1-23 第 3.1 節。R-23-16 的測試加入 R-22-20 的三個拒絕案例（每例證明沒有開啟 GPX、沒有請求、沒有輸出）與配成對 escape 的接受案例，使 E1-6 與 E1-7 對同一組案例的接受與拒絕一致（SE1-AC4）。E1-7 自己的輸出（幾何檔、公開結果表、逐趟明細）中其他值的寫出失敗，不在本 record 的範圍；#23 若發現開啟前可判定、開啟後必然失敗的輸入，依治理 §2.4 route 至 DA。

### 5.3 G-10（BLOCKED，acceptor）

`decision-20261119-issue22-qda.md` 第 5.2 節的要求之外，G-10 產生地標檔時，`name` 與 `source` 不得含 U+D800～U+DFFF 碼位（正常的地名與出處文字不會含）；凍結前的核對包含這一項。G-10 的執行、名稱範圍與座標來源仍屬 acceptor（A-4、RB-7），本 record 不產生、不授權產生地標檔。

### 5.4 SIA

SE1-AC4：E1-6 與 E1-7 對 R-22-20 的案例一致。SE1-AC3：地標檔的字串檢查在開啟任何 GPX 之前。SIA 不得把真實地標檔是否符合 CL-E1-23 記為已驗證（**NOT VERIFIED**，G-10 未執行，acceptor）。

## 6. 是否改變 accepted 語義；boundary；acceptor

- **是否改變 accepted 語義：否。** CL-E1-23 是 CL-E1-18 第 (1)、(5) 項「UTF-8 的嚴格 JSON」對字串的適用，也是 CL-E1-18 第 (7) 項（開啟前拒絕不合格的地標檔）與 IS-5「只讀一次」在一類開啟前可判定的輸入上的適用。它沒有改變 RE-1 的名稱範圍，也沒有改變 CL-E1-18、CL-E1-19、CL-E1-22 的任何既有規則；屬治理 §5.3 第 2 類。沒有新增 Must，沒有修改 OC-1 Acceptance Boundary，沒有修改 E1-2。
- **在 OC-1 boundary 內**：OC-1 §2.1 第 5 項的 E1 Lite 程式；只用合成資料，不涉及私有資料、網路或付費。
- **需要 acceptor 的事項：沒有新增。** AR-22-1～AR-22-5、G-10、G-13、W-E1-RUN 照舊保留給 acceptor；本 record 沒有替 acceptor 決定其中任何一項，也沒有授權任何真實執行。
- **Escalation：沒有**（第 2 節）。

## 7. 受影響的 work items

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #22 | **受影響**：R-22-19～R-22-21，與 R2-22-01 併入 FA ruling 第 3.2 節的 cycle 2 rework（分支 (b)）；之後 cycle 2 的完整 R1 | Orchestrator；#22 Executor |
| #23 | R-23-18（與既有的 R-23-1～R-23-17 並列） | #23 Executor |
| G-10 | 第 5.3 節 | acceptor |
| #18、#19、#21 | 沒有影響；E1-2、E1-3、`geometry.py` 不變 | — |
| SPEC-E1 SIA | pack 加入本 record；第 5.4 節 | Orchestrator；SIA reviewer |

既有 evidence：#22 的 R-22-8、R-22-9 的測試證據不受影響（CL-E1-23 只增加拒絕的類別）；AC(1)～(7)、R-22-1～R-22-18 照舊。

## 8. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue22-qda3.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續九）」：CL-E1-23；既有文字沒有改動 |

讀過：
- FA ruling `ruling-20261119-issue22-c1.md` 全文；
- Alternate `issue-22-c1-alt.md` 第 5.3、6 節與 Probe 的段落；
- `experiments/e1_lite/holdout_eval.py` 的 `_landmarks`、開封紀錄與封存檔的組成段落；`src/moto_copilot/contracts/schemas.py` 的 `trip_id`、`route_id` pattern；`freeze_manifest.py` 的 `manifest_id` pattern；
- 本 DA 的 `decision-20261119-issue22-qda.md`、`-qda2.md`，與 `derivation-spec-e1.md` 第 13 節；
- 前例 `decision-20261119-issue18-qda.md`、`decision-20261119-issue20-qda.md` 中 (D2) 的段落。

執行：`git log --oneline -8`（HEAD `e76d80e`）；以上檔案的 `grep`／`sed` 閱讀，路徑都在 `docs/`、`experiments/`、`src/` 下。

沒有讀取、列出或搜尋 `data/`，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本或任何探測，沒有執行 pytest，沒有讀 `.env`，沒有網路請求，沒有碰 GitHub。沒有修改實作、測試、worklog、audit／run record、ruling、`DESIGN.md` 或 `docs/spec/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: Q-DA-22-3——E-DA 不成立（O-ALT-22-01 與 FA 都沒有推翻或爭議 CL-E1-18，指出的是它沒有討論的一類字串，與 Q-DA-18-2 同一判準）；CL-E1-23：地標檔的 `name` 與 `source` 必須只由 Unicode scalar value 組成（不含 U+D800～U+DFFF），否則地標檔依 CL-E1-18 不合格。E1-6 在開啟任何 GPX 之前拒絕（不論該地標是否會被用到），E1-7 依 R-23-15 同樣拒絕，G-10 不得寫出這種字串。開啟前可判定的寫出失敗一律在開啟前拒絕；盤點顯示 E1-6 只有地標字串需要新檢查。**#22 受影響**：R-22-19～R-22-21，只改 `holdout_eval.py`、`tests/test_e1_holdout_eval.py`、worklog，FA ruling 分支 (b)。#23 R-23-18。**不改變 CL-E1-19 第 (3) 項或 CL-E1-22 第 (3) 項，R2-22-01 的契約前提仍成立。** 不改變 accepted 語義；在 OC-1 boundary 內；沒有新增 acceptor 事項（AR-22-1～AR-22-5、G-10 照舊）；沒有 escalation。
