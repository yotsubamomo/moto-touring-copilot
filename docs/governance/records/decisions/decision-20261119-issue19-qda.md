# Decision record — #19 的 Q-DA-19-1（CL-E1-11、CL-E1-12：凍結清單 `manifest_id` 與 `analysis_plans.e1.plan_id` 的來源與一致性）；C-19-2（CL-E1-13）、C-19-3 的立場

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue19-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`（run record 第 6 節事件 30）。#19 Executor return `NEEDS_DA`：worklog `issue-19.md` 第 7 節 C-19-1（＝Q-DA-19-1），另請 DA 對 C-19-2、C-19-3 表明立場（治理 §2.4、§3.6） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。本 record 的裁決是 clarifications **CL-E1-11、CL-E1-12、CL-E1-13**（治理 §5.3 第 2 類），同日追加到該檔第 13 節末；既有文字沒有改動 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `7bd50a1aef2780fdda63379bf118e18577d01c33`；#19 實作 commit `16a685d`（`experiments/e1_lite/freeze.py`、`tests/test_e1_freeze.py`），worklog commit `f8bb8da`；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§3.4、§3.6、§5.3；Bindings m3 第 2.4、2.6（RB-7）、3.2（E-DA）、4、5、7 節；OC-1 §2.1 第 5 項、§3.1（AB-10、AB-11）、§4.2；`derivation-spec-e1.md` AP-13、FM-1～FM-5、FM-8、「取代與作廢」、DD-E1-5、DD-E1-6、第 5 節 G-4、G-11、第 6.1 節（E1-1）、第 6.3 節（E1-3）、第 13 節 CL-E1-1～CL-E1-10；`decision-20261119-issue18-qda1-escalated.md` 第 3.2 節（L1～L3）、FG-7、FG-9、R-19-9～R-19-11 |

## 0. 結論摘要

| 問題 | 處置 | **#19 是否需要修改** |
| --- | --- | --- |
| **Q-DA-19-1**（`manifest_id`、`analysis_plans.e1.plan_id` 的來源與一致性） | **E-DA 不成立（第 1 節）；裁決：CL-E1-11、CL-E1-12（第 2 節）**。兩者仍由呼叫者明確提供（D-19-8 的這一半維持），但都必須與它們所指的對象一致：`manifest_id` 等於凍結清單輸出檔名的 stem，其中的日期等於 `created_at` 在 `+08:00` 的日期；`plan_id` 等於被雜湊的計畫檔自己宣告的 `plan_id`。任何一項不成立，在寫出任何檔案之前拒絕 | **需要**。R-19-12～R-19-16（第 3 節）；只動 `freeze.py`、`tests/test_e1_freeze.py`、worklog `issue-19.md` |
| **C-19-2**（`synthetic` 時輸出目錄在 `experiments/freeze/` 內也拒絕） | **確認**（CL-E1-13，第 4.1 節）：DD-E1-6 適用於同一次凍結寫出的整組檔案；D-19-5 是 DD-E1-6 的正確讀法，不是越界 | 不需要修改行為；worklog 引用 CL-E1-13（R-19-16） |
| **C-19-3**（不讀 `role_status`） | **知悉**（第 4.2 節）：符合 DD-E1-5；角色是否已確認屬 G-4（acceptor），不是腳本的檢查 | 不需要修改 |

Boundary 與 accepted 語義：在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor，沒有 escalation（第 6 節）。

## 1. E-DA 判定：不成立

- **(D2) 不成立。** 本 DA 與先前的 DA 都沒有就 `manifest_id` 或 `plan_id` 的取值來源作過決定：R-19-9 列出的來源不含這兩個欄位（`decision-20261119-issue18-qda1-escalated.md` 第 6 節）；FG-9 只把它們列為「嚴格格式」的欄位，是格式而不是來源。D-19-8 是 Executor 明寫的暫時做法，不是 DA 決定。沒有 FA ruling 或 Reviewer finding 涉及這個問題。
- **(D1) 不成立。** 候選讀法的後果確實不同（第 2.3 節），但現有證據足以裁決：
  - FM-1 寫定 `manifest_id` 的身分用途（`experiments/freeze/<manifest_id>.json`，以新的 `manifest_id` 取代）與格式；FM-4 只允許 `created_at` 一個日期時間；R-19-9 排除「由呼叫者提供的檔名取值」。
  - AP-13 與 E1-1 範圍寫定計畫以 `plan_id` 識別、計畫檔首寫明自己的 `plan_id`；FG-7 使路徑不能唯一決定 `plan_id`（`ANALYSIS_PLAN.md` 可承載任何版本）。
  - CL-E1-7 L3 要求語法內的值由來源承擔。
  - 這些條文只容許一組結果：值由呼叫者提出，並對它所指的對象核對。其他讀法要不是違反上述條文（由檔名取值、不核對日期），就是與裁決的結果相同而只差介面（由計畫檔取值 vs 呼叫者提出再核對）。

## 2. Q-DA-19-1 的裁決

### 2.1 已核對的事實

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | E1-2 對 `manifest_id` 只檢查 `FM-<YYYYMMDD>-<NN>` 與日期有效；對 `plan_id` 只檢查 `E1-AP-v<N>`，並以 FG-7 檢查 `path` 與 `plan_id` 的對應。`plan_paths(plan_id)` 永遠包含 `experiments/e1_lite/ANALYSIS_PLAN.md` | `freeze_manifest.py` 第 97、99、149～156、312～320、394、516 行 |
| F-2 | FM-8 第 (5) 項對計畫只核對位元組（規則 T）的雜湊，不讀它宣告的 `plan_id`；`verify_freeze` 不知道凍結清單的檔名 | `freeze_manifest.py` 第 833～837、865～889 行 |
| F-3 | `E1-AP-v1`（`ANALYSIS_PLAN.md` 第 3 行）在檔首宣告 `` `plan_id: E1-AP-v1` ``；全檔 `plan_id` 只出現這一次。以 stdin 探測（讀這個已追蹤的公開檔，不寫檔）用第 2.2 節的規則找到恰一個宣告，值是 `E1-AP-v1` | E1-1 範圍；探測 |
| F-4 | #19 目前把 `manifest_id`、`plan_id` 原樣放進清單，不與輸出檔名、`created_at` 或計畫檔核對（D-19-8）。`test_r19_9_a_versioned_plan_path_follows_its_plan_id` 把宣告 `E1-AP-v1` 的合成計畫存成 `ANALYSIS_PLAN_v2.md`，以 `plan_id = E1-AP-v2` 凍結，結果被接受：清單所記的 `plan_id` 與被雜湊的計畫不一致，而且 FM-8 之後的核對也發現不了（F-2） | `freeze.py` 第 208～220、333 行；`tests/test_e1_freeze.py` 第 672～677 行 |
| F-5 | `freeze()` 以同一個 `moment`（`+08:00`、到秒）寫 `created_at` 與 `built_at`；測試的 `NOW` 是 2026-11-19 09:00 `+08:00`，`MANIFEST_ID` 是 `FM-20261119-01`，`Setup.manifest_path` 已經是 `<MANIFEST_ID>.json` | `freeze.py` 第 300～303、333 行；測試第 43、49、160 行 |

### 2.2 裁決

**CL-E1-11（`manifest_id`）**

1. **來源。** 呼叫者明確提供（`freeze()` 的必填參數、CLI 的 `--manifest-id`），不由程式推得。這是唯一的來源：`<NN>` 是凍結的序號，只有發動凍結的人知道；FM-1 的「取代與作廢」也由人以新的 `manifest_id` 發布。
2. **與檔名一致。** 凍結清單輸出檔的檔名必須**恰為** `<manifest_id>.json`：逐字元相等，區分大小寫，不加任何前後綴。
   - 適用於所有輸出位置與兩種 `data_origin`。
   - 方向是由欄位約束檔名，不是由檔名取值，所以與 R-19-9「不把呼叫者提供的檔名放進任何欄位」一致。
   - 依據：FM-1 以 `experiments/freeze/<manifest_id>.json` 作為正式清單的身分。在其他位置先寫出、之後放進 `experiments/freeze/` 時，也必須是這個名稱。一律要求，可以避免清單內的 `manifest_id` 與其檔案名稱分歧，也使呼叫者無法以檔名帶入任何其他內容（H-2）。
3. **日期等於 `created_at` 的日期。** `manifest_id` 的 `<YYYYMMDD>` 必須等於同一份清單 `created_at` 在 `+08:00` 的日曆日期（即 `created_at` 前 10 個字元去掉 `-`）。
   - 依據：FM-4 規定清單不含日期時間，只有 `created_at` 例外。`manifest_id` 中的日期只有在它就是 `created_at` 的日期時，才落在這個例外之內；任何其他日期都是 FM-4 不允許的日期。
   - 這也使 FM-1「以 commit 作為凍結日的紀錄」與清單自身的兩個日期不互相矛盾。
   - 執行跨過午夜而不相等時拒絕，呼叫者以正確的日期重新執行（fail closed）。
4. **其他。** `<NN>` 沒有額外的來源或核對。同一目錄中同名的清單由「不存在才建立」拒絕（AC(3)）；不同日期或不同 `<NN>` 的清單是否構成取代，依 FM-1「取代與作廢」由 DA record 處理，不是腳本的判斷。

**CL-E1-12（`analysis_plans.e1.plan_id`）**

1. **來源。** `plan_id` 的來源是被雜湊的計畫檔自己的宣告（AP-13、E1-1 範圍「檔首寫明 `plan_id: …`」）。呼叫者仍明確提供 `plan_id`（`freeze()` 的必填參數、CLI 的 `--plan-id`），作為對所凍結版本的確認；兩者必須相等，清單記錄的就是這個相等的值。
2. **宣告的判定。** 規則固定如下，不是 Executor 的選擇：
   - 讀取計畫檔的位元組只讀一次；`analysis_plans.e1.sha256`（規則 T）與宣告的判定都使用同一份位元組。
   - 把這份位元組依規則 T 正規化，再以嚴格的 UTF-8 解碼；不能解碼時拒絕。
   - 文字中 ASCII 子字串 `plan_id:` 必須**恰好出現一次**；零次或兩次以上都拒絕（包括 `old_plan_id:` 這類位於其他字中的出現）。
   - 這一次出現之後必須緊接一個空白（U+0020）與 `E1-AP-v<N>`，其中 `<N>` 是 `[1-9][0-9]*`。`<N>` 之後是文字結尾，或不是 ASCII 字母、數字、`_`、`-` 的字元。
   - 宣告的值（`E1-AP-v<N>`）必須與呼叫者的 `plan_id` 逐字元相等。
   - `E1-AP-v1` 符合這條規則（F-3）。
3. **與 FG-7 的關係。** FG-7 的路徑檢查不變，照舊先做。CL-E1-12 補上 FG-7 不能保證的部分：在 `ANALYSIS_PLAN.md` 這個與版本無關的路徑上，路徑不能決定 `plan_id`（F-1）。
4. **核對時不重做。** E1-2 不需要修改：凍結時宣告等於 `plan_id`，FM-8 第 (5) 項再以雜湊把計畫的位元組綁在清單上，所以通過 FM-8 的計畫，它的宣告就是凍結時核對過的那一個。
5. **對之後計畫版本的約束。** AP-13 的新版本（`E1-AP-v2`…）必須同樣在全文中恰有一個 `plan_id: E1-AP-v<N>` 宣告；提到舊版本時不得使用 `plan_id:` 這個寫法，否則凍結時被拒絕。這是 CL-E1-12 對新版本的要求，不是對 `E1-AP-v1` 的修改。

### 2.3 沒有採用的做法

| 做法 | 不採用的理由 |
| --- | --- |
| `manifest_id` 取自輸出檔名的 stem | R-19-9 明文排除「把呼叫者提供的檔名放進任何欄位」。檔名是路徑的一部分，不是凍結的身分來源 |
| 只在 `experiments/freeze/` 內要求檔名等於 `<manifest_id>.json` | 與「一律」的差別只在測試與暫存位置的檔名；一律要求較簡單，而且在之後複製進 `experiments/freeze/` 時不會發生名稱與內容分歧。後果沒有實質不同 |
| 不核對 `manifest_id` 的日期（D-19-8） | 允許清單出現 `created_at` 以外的日期，違反 FM-4（第 2.2 節 CL-E1-11 第 3 項） |
| `manifest_id` 的日期由 `created_at` 產生、呼叫者只給 `<NN>` | 清單內容與核對後的結果相同，只差介面；但檔名要由呼叫者事先決定（CL-E1-11 第 2 項），完整的 `manifest_id` 由呼叫者提出、再核對日期，介面較一致。本 record 選定前者 |
| `plan_id` 只由呼叫者提供、只檢查格式（D-19-8） | F-4：清單可以記錄與被雜湊計畫不同的 `plan_id`，而 FM-8 之後發現不了。AP-13 以 `plan_id` 決定「凍結清單指向的版本才是正式計畫」，這是 H-3 的身分錯誤 |
| `plan_id` 直接由計畫檔讀取、沒有呼叫者參數 | 清單結果與裁決相同；保留呼叫者參數多一道「確認所凍結的版本」，而且 #19 的修改最小。不構成 D1 |
| 在 E1-2 的 `verify_freeze` 加入宣告的核對 | #18 已結案；凍結時核對加上 FM-8 的雜湊綁定已足夠（CL-E1-12 第 4 項） |

## 3. 對 #19 的要求

**#19 需要修改。** 可以修改的檔案：
- `experiments/e1_lite/freeze.py`；
- `tests/test_e1_freeze.py`；
- `docs/governance/records/worklog/issue-19.md`。

不得修改：`src/moto_copilot/`（含 `contracts/freeze_manifest.py`）、`experiments/e1_lite/ANALYSIS_PLAN.md`、其他測試、`DESIGN.md`、`docs/spec/`、其他 records。

以下要求與既有的 R-19-1～R-19-11 並列；除了 D-19-8 被取代之外，既有的行為與證據都不變。

- **R-19-12（凍結清單的檔名）。** 實作 CL-E1-11 第 2 項。
  - 凍結清單的輸出檔名不是 `<manifest_id>.json` 時，在寫出任何檔案之前拒絕。
  - 介面屬 HOW：可以保留 `manifest_path`／`--manifest-out` 並核對名稱，也可以改成由呼叫者提供目錄、以 `<manifest_id>.json` 組成路徑。無論哪一種，`manifest_id` 都不得由檔名推得。
  - `manifest_id` 本身不合 FG-9 時，照舊以格式拒絕。
- **R-19-13（`manifest_id` 的日期）。** 實作 CL-E1-11 第 3 項：`<YYYYMMDD>` 不等於 `created_at`（`+08:00`）的日期時，在寫出任何檔案之前拒絕。比較的是寫進清單的那一個 `created_at`，不得另外再讀一次時鐘。
- **R-19-14（`plan_id` 與計畫檔的宣告）。** 實作 CL-E1-12 第 2 項。
  - 雜湊與宣告的判定使用同一次讀取的位元組，雜湊以 E1-2 的 `rule_t_sha256` 計算（R-19-1：不自行實作雜湊）。
  - 宣告不存在、不只一個、格式不符，或值與呼叫者的 `plan_id` 不同時，在寫出任何檔案之前拒絕。
  - 這項檢查在 FG-7 的路徑檢查之後。
- **R-19-15（測試）。** 只用合成資料（E-3）。
  - **(a) 檔名。** 下列各情形都證明：沒有寫出任何檔案（既有的 `refused()`）、例外訊息不含該名稱或 `manifest_id` 的值、CLI 的標準輸出為空。
    - 檔名用另一個合格的 `manifest_id`（例如 `FM-20261119-02.json` 搭配 `FM-20261119-01`）；
    - 大小寫不同（`fm-20261119-01.json`）；
    - 多了前綴或後綴（`FM-20261119-01.json.json`、`x-FM-20261119-01.json`）；
    - 沒有 `.json`。
  - **(b) 日期。**
    - `manifest_id` 的日期與 `now` 在 `+08:00` 的日期不同時拒絕。
    - `now` 以 UTC 給出、`+08:00` 後跨日時，以 `+08:00` 的日期為準。例如 `2026-11-18T17:30:00+00:00` 在 `+08:00` 是 11 月 19 日：`FM-20261119-01` 被接受，`FM-20261118-01` 被拒絕。
  - **(c) 宣告。** 下列各情形都在寫出任何檔案之前拒絕，訊息不含 `plan_id` 的值或計畫檔名：
    - `ANALYSIS_PLAN.md` 宣告 `E1-AP-v1` 而 `plan_id = E1-AP-v2`；
    - `ANALYSIS_PLAN_v2.md` 宣告 `E1-AP-v1` 而 `plan_id = E1-AP-v2`（F-4 的情形）；
    - 沒有宣告；
    - 兩個宣告（含同值的兩個）；
    - `plan_id:` 出現在其他字中（`old_plan_id: E1-AP-v1`）；
    - 冒號後沒有空白；
    - 宣告 `E1-AP-v12`、`E1-AP-v1x`、`E1-AP-v1-` 而 `plan_id = E1-AP-v1`；
    - 計畫不是合法的 UTF-8。

    合格的情形：
    - 同一份合成計畫以 LF 與 CRLF 存放時都被接受，`sha256` 仍依 R-19-3(a)；
    - 本 repo 的 `E1-AP-v1` 照舊被接受（`test_ac1_freeze_against_the_real_repository_code_and_plan`）。
  - **(d) 值。** `test_r19_9_every_manifest_value_comes_from_its_source`（或取代它的測試）另斷言：`manifest_id` 等於呼叫者的值，也等於輸出檔名的 stem；它的日期等於 `created_at` 的日期；`plan_id` 等於計畫檔的宣告。
  - **(e) 突變**（E-6 的 self-verification）。拿掉 R-19-12、R-19-13、R-19-14 的任一項檢查，或宣告的判定改成「至少一個」、不檢查 `<N>` 之後的字元時，至少一個測試失敗。
  - **(f) 既有測試的調整（E-5）。** 調整只限於讓測試仍到達原斷言，原斷言的對象與嚴格程度不變；每一處在 worklog 的 E-5 列出理由。已知會受影響的（不是完整清單）：
    - `test_ac3_a_second_run_with_the_same_number_changes_nothing`：第二次執行的 `manifest_id` 要與新檔名一致，才能仍然到達 `already_exists`。
    - `test_ac3_the_manifest_path_may_not_be_another_output`：依 R-19-12，凍結清單的檔名不可能等於另外兩個輸出；這個情形改由檔名規則拒絕，斷言改為拒絕且沒有寫出任何檔案。D-19-6 的同路徑檢查可以保留作為防線。
    - `test_r19_9_a_versioned_plan_path_follows_its_plan_id`：`ANALYSIS_PLAN_v2.md` 的內容改為宣告 `E1-AP-v2`。
    - `test_identifiers_outside_their_format_write_nothing`：容許的 `reason` 可以加入新檢查的 reason，但仍須拒絕且訊息不含該值。
- **R-19-16（紀錄）。** 在 worklog 追加一節，既有文字保留：
  - D-19-8 由本 record 的 CL-E1-11、CL-E1-12 取代，C-19-1 標為「已裁決」；
  - D-19-5 的依據欄加入 CL-E1-13，C-19-2 標為「已確認（CL-E1-13）」；
  - C-19-3 標為「DA 知悉（本 record 第 4.2 節）」；
  - E-2 的 R-19-\* 表加入 R-19-12～R-19-15 的測試與結果；
  - E-1 以修改後的 subject 重跑全套 pytest，記錄完整輸出；
  - 第 5 節的執行方式說明改為符合 R-19-12；
  - 模組說明（`freeze.py` 檔首）寫明兩項一致性檢查。模組說明不得描述成腳本核對了行程角色已確認，或核對了保留清單雜湊等於真實值（第 4.2 節）。

修改後的 subject 由 Orchestrator 派 R1。R1 依 CL-E1-11～CL-E1-13 判定 R-19-12～R-19-15，其他 AC 與 R-19-\* 照原 Spec 與既有 records 判定。

## 4. C-19-2、C-19-3

### 4.1 C-19-2：確認（CL-E1-13）

DD-E1-6「以合成資料產生的凍結清單不得放進 `experiments/freeze/`」適用於**同一次凍結寫出的整組檔案**：凍結清單、研究用配速表與公開版衍生路段表。`data_origin = synthetic` 時，三者任一的位置在 `experiments/freeze/` 之內（含子目錄），都在寫出任何檔案之前拒絕。

依據有三項：
- SPEC-E1 第 5 節：「合成資料產生的凍結清單只存在於測試的暫存目錄」。
- E1-3 的排除欄：「把任何檔案放進 `experiments/freeze/`」。
- DD-E1-1：`experiments/freeze/` 只用來放正式的凍結清單。

合成的配速表放在那裡沒有任何合法用途，所以 D-19-5 的讀法沒有誤拒合法的使用。這是 DD-E1-6 的讀法，不是新增的要求，#19 不需要修改行為。D-19-5 所寫的「若 DA 認為只應限制凍結清單……」不適用。

本 record **不**對 `data_origin = real` 的兩張表放在哪裡作任何規定。它們是否進版控屬 A-6（acceptor，預設不進），腳本不決定（H-2）。

### 4.2 C-19-3：知悉，不需要修改

- 腳本只讀 `trip_id` 與 `trip_role`，符合 DD-E1-5「行程對照表只讀角色與代號」。`ingest` 寫在行程對照表中的 `role_status`，不是 E1-3 的輸入，也不是 E1-3 的判斷依據。
- 角色是否已依 CR-01 §13 確認、保留行程代號的雜湊是否等於 `17c33336…8c02`，是 G-4 的核對：要讀 `data/private/` 的行程對照表，required authority = acceptor（RB-7）。G-9、G-11 依賴 G-4，所以以真實資料執行腳本之前，acceptor 的授權本身就以 G-4 為前提；腳本不能、也不應以 `role_status` 代替這個核對。
- 寫出的清單含 `holdout.count` 與 `holdout.list_sha256`。acceptor 在 G-11 commit 之前，可以把它們與 G-4 的值直接比對。這是 G-4／G-11 的做法說明，不是對 #19 的新要求。
- 程式說明、worklog 與報告不得把腳本描述成核對了「角色已確認」或「保留清單雜湊等於真實值」（R-19-16 末項；H-3）。

## 5. 對其他 Tickets、SIA 與 work items 的影響

| 對象 | 影響 |
| --- | --- |
| #22（E1-6） | **沒有新要求。** IS-5 封存資料的 `manifest_id` 取自經 E1-2 讀取與核對的清單內容（R-22-6 已要求只經 E1-2 的函式讀取），不取自檔名或呼叫者。測試用的合成清單由 E1-3 產生，會自動符合 CL-E1-11、CL-E1-12 |
| #23（E1-7） | **沒有新要求。** AP-12 要求的 `manifest_id` 同樣取自經 E1-2 核對的清單內容（R-23-6）。E1-7 AC(1) 的端到端流程經過 E1-3，所以會自動符合 |
| #17（E1-1）、`E1-AP-v1` | 不修改。`E1-AP-v1` 符合 CL-E1-12 的宣告規則（F-3）；計畫檔與 CL-E1-1 記錄的雜湊不變。之後的新版本依 CL-E1-12 第 5 項 |
| #18（E1-2） | 不修改（CL-E1-12 第 4 項）。`plan_paths`、`manifest_violations` 照舊使用 |
| #20、#21 | 沒有影響（不讀寫清單） |
| SPEC-E1 SIA | Pack 加入本 record。SE1-AC6 與 H-3 對凍結清單身分的判定，以 R-19-15 的測試為證據：檔名、日期、計畫宣告三項一致性 |
| W-E1-FREEZE（G-11，BLOCKED，acceptor） | 真實清單的檔名就是 `<manifest_id>.json`；它的日期是凍結執行當天（`+08:00`）。acceptor 的授權照舊是前提，本 record 不授權任何檔案進版控 |

## 6. 是否改變 accepted 語義；boundary；acceptor；escalation

- **是否改變 accepted 語義：否。** 理由如下：
  - CL-E1-11～CL-E1-13 只寫定 SPEC-E1 中由 DA 設計的 FM-1、FM-4、AP-13、DD-E1-6 與 E1-3 對兩個欄位的取值來源，都是既有條文的適用。
  - 沒有新增 Must，沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 AB-10、AB-11 或任何 acceptance boundary。
  - 屬治理 §5.3 第 2 類。
- **Boundary：在 OC-1 boundary 內。** 依據如下：
  - OC-1 §2.1 第 5 項（凍結清單與 E1 的程式），以及 §4.1（DA derive 與 boundary determination）。
  - 影響的只有已 derive 的 E1-3。
  - 不涉及私有資料、網路、付費或任何 reserved boundary。
- **需要 acceptor 的事項：沒有新增。** G-4、G-11、A-6 本來就屬 acceptor。
- **Escalation：沒有**（第 1 節）。
- **Lane：** 不變（Formal，SPEC-E1）。

## 7. 給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| #19 rework | R-19-12～R-19-16。派工內容引用本 record 與 `derivation-spec-e1.md` 第 13 節 CL-E1-11～CL-E1-13 | #19 Executor |
| #19 R1 | 在 rework 之後派工；pack 加入本 record | Orchestrator；Primary Reviewer |
| SIA | 第 5 節 SIA 列 | Orchestrator；SIA Reviewer |

既有 evidence：AC(1)～AC(7)、R-19-1～R-19-11 的測試與 36 個突變不因本 record 失效。R-19-15 (f) 調整的測試，依其 E-5 理由重新記錄。

## 8. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue19-qda.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續四）」：CL-E1-11～CL-E1-13 三列與指向本 record 的說明；既有文字沒有改動 |

讀過：
- Bindings m3 第 0～7 節；
- 治理本文 §1.2、§2.4、§2.5、§3.4～§3.6、§5.3；
- `gov-design-authority` definition；
- `derivation-spec-e1.md` 全文（含第 13 節）；
- `decision-20261119-issue18-qda1-escalated.md` 全文；
- `decision-20261119-issue20-qda.md`（格式）；
- `decision-20261118-issue17-c171.md`、`decision-20261118-issue18-c181.md`、`decision-20261119-issue18-qda.md` 中與 #19 相關的列（以 `grep` 在 `docs/governance/records` 定位 `manifest_id`、`plan_id`）；
- worklog `issue-19.md` 全文；
- `experiments/e1_lite/freeze.py` 全文；
- `tests/test_e1_freeze.py` 的 setup、helpers 與第 328～346、655～720 行；
- `src/moto_copilot/contracts/freeze_manifest.py` 第 60～169、300～339、680～719、820～932 行；
- `experiments/e1_lite/ANALYSIS_PLAN.md` 第 1～30 行；
- OC-1 中 AB-10、AB-11 的列；
- run record 事件 5、9、10、16、17、29、30。

執行：
- `git rev-parse HEAD`（`7bd50a1`）、`git status --short`（空）、`git ls-files --eol`（兩個 record 檔）；
- 一次 stdin 探測（F-3）：讀已追蹤的 `ANALYSIS_PLAN.md`，以第 2.2 節的規則找宣告，並試幾個合成字串。沒有寫入任何檔案。
- 第 13 節的追加，依該檔工作目錄既有的 CRLF 接在檔尾。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）、私人 GPX 或保留行程；沒有使用 `git status --ignored`；沒有執行 `experiments/` 下任何腳本；沒有讀 `.env` 或憑證；沒有網路請求，沒有碰 GitHub。沒有修改實作、測試、worklog、`DESIGN.md` 或 `docs/spec/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1）。

Decision: Q-DA-19-1——E-DA 不成立；CL-E1-11：`manifest_id` 由呼叫者提供，凍結清單檔名必須恰為 `<manifest_id>.json`，日期必須等於 `created_at`（`+08:00`）的日期；CL-E1-12：`plan_id` 由呼叫者提供，必須等於被雜湊計畫檔中唯一的 `plan_id: E1-AP-v<N>` 宣告；三項都在寫出任何檔案之前檢查。**#19 需要修改**（R-19-12～R-19-16，只動 `freeze.py`、`tests/test_e1_freeze.py`、worklog）。C-19-2 確認為 DD-E1-6 的讀法（CL-E1-13），C-19-3 知悉；兩者都不需要修改行為。#22、#23、#17、#18 沒有新要求。在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor，沒有 escalation。
