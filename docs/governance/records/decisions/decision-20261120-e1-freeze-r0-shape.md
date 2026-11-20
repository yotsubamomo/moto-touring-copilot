# Decision record — W-FREEZE 在 S1（R0）的形狀拒絕

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-e1-freeze-r0-shape`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | 主 session（coordinator）依 W-FREEZE 的停止 route 至 DA |
| Work Contract | acceptor 2026-11-20 的「E1 Freeze RB-7 Authorization（APPROVED WITH GUARDS）」，原文在未追蹤的 `docs/governance/records/worklog/20261120-e1-freeze.md` 第 1.1 節；`decision-20261120-e1-freeze-preparation.md`（第 5.1、5.5、6、9、14、15 節）；`decision-20261120-e1-freeze-prep-qda.md` 第 2 節 |
| 輸入 | W-FREEZE worklog 全文（branch `e1-freeze-20261120`，由 `017fbc3` 分出，沒有新 commit）；原始碼（只讀，沒有執行）：`experiments/e1_prep/prefreeze_checks.py`（`_read_once`、`_roles_manifest_entries`、`_designation`、`_roles_codes`、`align_roles`）、`experiments/m1b_spike/run_m1b.py`（檔首與第 40～131 行）、`src/moto_copilot/ingest/__main__.py` 的 `load_manifest`、`experiments/e1_lite/freeze.py` 的 `_trip_roles`、`experiments/e1_lite/holdout_eval.py` 的 `_trip_entries`、`experiments/e1_lite/run_e1.py` 的匯入行 |
| **結論** | (1) 不合格的行程項目（被排除的那一趟）的 `trip_role` 為 `null` 或缺少，**對 R0 而言是合法的輸入**，語義是「既不是 pace 也不是 holdout」；原 record 第 5.1 節的形狀規則寫得過嚴，是本 DA 的錯誤。但 `ingest`、`freeze.py`、`holdout_eval.py`（與經 `load_manifest` 的 `run_e1.py`）**都不接受**這種項目，而且都不修改。所以凍結所用的對照表必須是每一項都有字串角色的版本，也就是 `align-roles` 寫出的對齊檔。(2) 修正後的 `roles` 印出無代號的彙總診斷，用來確認假設。(3) 修正是新的 Lightweight work item **W-PREP-2**，只改 `experiments/e1_prep/` 與其測試；涉及 H-2、H-3，需要一次 independent audit。(4) 四個空目錄在重跑之前以 `rmdir` 移除，需要 acceptor 的同意。(5) 現有授權**不涵蓋**重跑；需要 acceptor 核准第 5 節的一項請求。(6) **不改變** SPEC-E1 或其他 accepted 語義；沒有 escalation。真實凍結仍是 BLOCKED |

## 1. 契約問題：`trip_role` 為 `null` 或缺少的項目

**事實（只依原始碼與 worklog）。**
- `prefreeze_checks.py` 的 `_roles_manifest_entries` 要求每一項的 `trip_id`、`trip_role`、`inventory_status` 都是非空字串，否則在讀取指定檔之前以 `trip_manifest_shape` 拒絕（exit 2）。W-FREEZE 的 S1 就是在這裡停下。
- `experiments/m1b_spike/run_m1b.py` 第 63～70 行寫出 `data/private/m1b/trip_manifest.json` 時：
  - 被排除的行程寫成 `"inventory_status": "excluded"`、`"trip_role": None`、`"route_id": None`，另有 `exclusion_reason`，沒有 `role_status`。
  - 其他行程寫成 `"inventory_status": "included"`，`trip_role` 依 Spike 的示範路線規則是 `"holdout"` 或 `"pace"`，另有 `role_status`。
  - 頂層是 `{"note": …, "trips": […]}`。
- 檔首說明：「Excluded trips are marked in the private trip inventory and produce no rows; the data contract's trip_role enum is unchanged」。這與 `DESIGN.md` 2026-11-14 的 Change Log「排除記錄在版控外的行程清單，資料契約的 `trip_role` 不變」一致。
- 目前的對照表是否就是這個腳本寫出的版本，仍是 **NOT VERIFIED**（原 record NV-FRZ-2）。若是，它的角色也還是 Spike 時的分配，不是 CR-01 §13 的套用結果。

**裁決（CL-R0-1）。是，對 R0 而言是合法的輸入。**
1. CR-01 §13 與 AP-1 只要求被排除的那一趟不進任何計算、不當保留行程；`DESIGN.md` 與 `run_m1b.py` 都以「不擴充契約 1 的 `trip_role` 列舉」表示排除。私有的行程對照表不是契約 1 的資料，`null` 是「沒有角色」的自然表示。原 record 第 5.1 節 M2 的語義是被排除那一趟「既不是 `pace` 也不是 `holdout`」，`null` 滿足它。第 5.1 節的形狀規則要求每一項都有字串角色，沒有任何來源支持，與已知的寫出程式衝突。這是本 DA 的錯誤，只有一種合理的更正。
2. **R0 的形狀規則更正為**：對照表是物件，有鍵 `trips`，其值是物件的陣列。每一項：
   - `trip_id`、`inventory_status` 是非空字串（不變）；
   - `trip_role` 是非空字串、JSON `null`，或不存在；
   - 其他型別或空字串仍以 `trip_manifest_shape` 拒絕（exit 2）；
   - `role_status` 可有可無（不變）。
   這條規則適用於任何項目，不限被排除的那一趟。沒有角色的項目若屬於 `pace` 或 `holdout`，由 M2 判為 FAIL，不在形狀層拒絕：形狀檢查發生在讀取指定檔之前，那時還無法判斷它屬於哪一組。
3. **M2 的讀法**：`null` 或缺少的角色，視為既不是 `pace` 也不是 `holdout`。
4. **新增 M5**：對照表的每一項都有非空字串的 `trip_role`。理由見第 5 項。M5 列在 M4 之後，PASS 必須包含 M5 OK。CL-PREP-1（FAIL 集合恰為定義必然產生的集合）同樣適用於 M5。
5. **下游程式都不接受 `null` 角色，而且不修改**（讀原始碼確認）：
   - `ingest.load_manifest` 要求每一項的 `trip_id`、`source_file`、`trip_role` 都是非空字串，否則以 `ManifestError` 拒絕，發生在開啟任何 GPX 之前（SPEC-B1 CL-B1-3 的既有行為）。
   - `freeze.py` 的 `_trip_roles` 要求每一項都有 `trip_id` 與 `trip_role` 字串，否則 `FreezeRefused("trip_manifest")`（E1-3）。
   - `holdout_eval.py` 的 `_trip_entries` 要求每一項的 `trip_id`、`source_file`、`trip_role` 都是字串，否則 `HoldoutRefused`（E1-6）。
   - `run_e1.py` 的 `pace-geometry` 經 `ingest.load_manifest` 讀對照表，行為同上。
   - 這些程式都在 FM-6 範圍內，而且是 accepted 的行為，本 record 不改變它們。
   - 因此 S2～S5 與 W-E1-RUN 使用的對照表必須 M5 OK。M5 讓 R0 在任何下游程式之前就指出這一點，而不是讓 S2 才被 `ingest` 拒絕。
6. **`align-roles`（CL-R0-2）**：
   - 使用同一個更正後的形狀規則。
   - 拒絕條件仍是 D1、D2、D3、M1 任一不 OK。
   - 寫出時每一項都依指定檔設定 `trip_role`：`pace`／`holdout`／被排除的那一趟為 `"excluded"`。原本是 `null` 的直接改值；原本沒有這個鍵的，在該項物件的最後加上它。其他欄位與順序不變。
   - 新檔因此一定 M5 OK，必須重跑 `roles` 並 `verdict: PASS`。
   - `"excluded"` 為下游接受：三個程式只依 `pace`／`holdout` 判斷，`holdout_eval.py` 接受 `route_id` 為 `null`。
7. **對 (a′) 前提的影響**：若對照表是 `run_m1b.py` 寫出、之後沒有更新的版本，修正後的 R0 最可能得到的 FAIL 集合是 {M2, M4, M5}。即使角色已依 CR-01 §13 更新，只要被排除那一趟仍是 `null`，集合也是 {M5}。現有 (a′) 的授權文字只涵蓋 {M2} 與 {M2, M4}，所以需要 acceptor 更新（第 5 節）。

## 2. 如何確認假設而不讓任何人讀對照表

**裁決（CL-R0-3）。** 由修正後的程式在授權 (a) 的範圍內讀取：只有程式讀 a-1、a-2，agent 不讀。`roles` 的輸出加上下列彙總行，都是整數計數，不含 `trip_id`、檔名、路徑或任何值。

1. `roles` 的標準輸出，在 `other role` 行之後依序加入六行：
   - `trip_role null: <n>`
   - `trip_role absent: <n>`
   - `no-role entries in designation excluded_pending_ruling: <n>`
   - `no-role entries in designation pace or holdout: <n>`
   - `no-role entries not in designation: <n>`
   - `no-role entries with inventory_status included: <n>`

   「no-role」指 `trip_role` 為 `null` 或缺少的項目。`other role` 改為只計「非空字串、而且不是 `pace` 或 `holdout`」的角色，不再包含沒有角色的項目。
2. 標準輸出的 D／M 代碼行加上 `M5: OK|FAIL`。其他既有的行不變。
3. `trip_manifest_shape` 拒絕時，標準錯誤的單行訊息之後再加一行：`shape problems (entries): trip_id <n>, trip_role <n>, inventory_status <n>`。三個數分別是該欄位不符合更正後規則的項目數，一個項目可以計入多欄。這是為了之後的任何形狀拒絕都能不讀檔就知道是哪一欄。
4. **假設確認的判準**：同時出現下列結果時，即確認「被排除那一趟的 `trip_role` 是 `null`」：
   - `trip_role null: 1`
   - `no-role entries in designation excluded_pending_ruling: 1`
   - `no-role entries with inventory_status included: 0`
   - 其餘 no-role 計數都是 0
   - M3 OK

   其他結果照實記錄並依第 5 節的條件處理。
5. 揭露：這些計數最多是個位數，對應的是已公開的「1 趟被排除」，不暴露任何行程的身分。依授權 (d)，它們可以記入 W-FREEZE worklog。

## 3. 修正的 work item：W-PREP-2

| 項目 | 內容 |
| --- | --- |
| Lane | **Lightweight**，新的 work item。W-PREP 已結案（`de3c42a`），依 Bindings 第 4 節「已結案工作之後的單點修正」列，作為新的 work item，不是 W-PREP 的 targeted correction。Contract reference：acceptor 2026-11-20 的指示第 5 項（「所有不依賴私有資料的準備工作直接完成」，原 record 第 0 節）＋本 record 第 1～2 節。一個 execution unit；不建立新的設計基線（治理 §3.6-A） |
| 範圍 | 修改 `experiments/e1_prep/prefreeze_checks.py`、`tests/test_e1_prefreeze_checks.py`；worklog `docs/governance/records/worklog/20261120-e1-freeze-prep2.md`。不新增檔案以外的模組 |
| AC | (1) **形狀**：`trip_role` 為 `null` 或缺少的項目不被拒絕；`trip_role` 為空字串、數字、布林、陣列或物件時以 `trip_manifest_shape` 拒絕（exit 2）；`trip_id`、`inventory_status` 的規則不變。`roles` 與 `align-roles` 都適用。(2) **M2、M5**：以「`run_m1b.py` 格式」的合成對照表測試（頂層 `note`＋`trips`；被排除那一項有 `inventory_status: "excluded"`、`trip_role: null`、`route_id: null`、`exclusion_reason`，沒有 `role_status`；其他項目有 `role_status`），並斷言確切的 FAIL 集合（CL-PREP-1）：角色正確而被排除那一趟為 `null` → {M5}；同一情形但 `trip_role` 鍵不存在 → {M5}；Spike 式的舊角色（兩趟舊保留行程為 `holdout`、四趟新保留行程為 `pace`）加上 `null` → {M2, M4, M5}；一趟 `pace` 的角色為 `null` → {M2, M5}；一趟 `holdout` 的角色為 `null` → {M2, M4, M5}。全部都有字串角色而且正確時仍為 PASS，既有的 W-PREP 案例的 FAIL 集合不變。(3) **診斷**：第 2 節第 1～3 項的每一行，在上述各案例中的值都等於獨立計算；行的順序與文字逐字相同；輸出白名單測試更新為新的固定行集合，仍不含代號形字串、檔名、路徑、日期或時刻。(4) **`align-roles`**：對第 (2) 項中 D1～D3、M1 都 OK 的各案例，寫出的新檔只差在 `trip_role`（`null` 改值；缺少的鍵加在該項最後），被排除那一趟為 `"excluded"`；以新檔執行 `roles` 得到 PASS（含 M5）；`changed` 的計數包含原本沒有角色的項目。(5) **下游行為的記錄性測試**（不修改下游）：以 `null` 角色的合成對照表呼叫 `ingest` 的 `load_manifest` 時以 `ManifestError` 拒絕，而且沒有任何 `.gpx` 被開啟；以 `align-roles` 的輸出時通過。(6) **合成預演**（AC(10) 的延伸，順序依原 record 第 9 節與第 5 節的 (a′)）：在暫存目錄以 `run_m1b.py` 格式、舊角色＋`null` 的合成對照表執行 `roles`（FAIL {M2, M4, M5}）→ `align-roles` → `roles`（PASS）→ `ingest` 的 `main`（以新檔）→ `greg` → `scope` → `freeze.freeze(..., data_origin="synthetic", landmarks_path=None, landmarks_basis=None)` → `read_manifest`／`verify_freeze` 通過；被指定為保留與排除的合成 GPX 從未被開啟或 stat。(7) W-PREP 的其他 AC（(2) 最小讀取、(3) 固定常數、(5) 零寫入與無網路、(9) AST 限制）在修改後的程式上仍成立。(8) `git diff --name-only 017fbc3..HEAD` 不含 FM-6 的任何檔案、`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md` 或其他既有測試；`tests/test_e1_prefreeze_checks.py` 中被修改的既有斷言，在 worklog 逐項說明理由。(9) `.venv/Scripts/python.exe -m pytest -q` 全數通過 |
| 排除 | 修改 `ingest`、`freeze.py`、`holdout_eval.py`、`run_e1.py` 或任何 FM-6 檔；改變 D1～D3、M1、M3、M4 的定義；改變 `align-roles` 的拒絕集合；以真實資料執行任何子命令；網路 |
| 證據 | SPEC-E1 第 6.0 節的 E-1～E-7 照樣適用 |
| 高風險類別與 assurance | **H-2**（修改讀取 `data/` 檔案並決定輸出內容的程式，判定 3.2 第 1 項）、**H-3**（保留行程隔離的核對與 PASS／FAIL 陳述，判定 3.3 第 1、3 項）。依 Bindings 第 5 節與 `decision-20261117-high-risk-categories.md` §5，需要**一次** independent audit（`primary_reviewer` R1）。審查範圍限於 W-PREP-2 的 diff 與本 record 第 1～3 節，不重審 W-PREP 已 closure 的部分；R2 只在 R1 有 blocking finding 時進行。這是 H-2／H-3 的最低要求，不是額外的 review cycle |
| 完成 | Self-verification＋R1 closure＋dispatcher 的 binding 核對記入 worklog。之後才可以依第 5 節重跑 W-FREEZE |

**關於 W-PREP 的覆蓋缺口（C-2）**：合成資料都使用字串角色，是因為本 DA 的 §5.1 本身就這樣規定，W-PREP 的實作與 audit 都忠於契約。缺口在契約，不是 W-PREP 的 implementation finding；本 record 不重開 W-PREP。AC (2) 與 (6) 以 `run_m1b.py` 的寫出格式為合成資料的樣式，補上這個缺口。

## 4. C-3：這次建立的四個空目錄

**裁決（CL-R0-4）。** 重跑之前移除，不改寫第 9 節第 0 步的檢查。
- 理由：讓第 0 步的檢查「接受已存在但為空的目錄」，需要列出目錄內容才能判斷是否為空，那是對 `data/` 的列出。`rmdir` 不需要列出：目錄不是空的就失敗，所以它不可能刪除任何內容。
- 執行者：W-FREEZE 的 Executor，作為重跑的第一個動作，在 S0 之前。
- 指令（只有這一個，路徑逐一寫出，順序由內而外）：`rmdir data/private/e1_freeze/rebuild data/private/e1_freeze/frozen data/private/e1_freeze/logs data/private/e1_freeze`。
- exit 0 才繼續。失敗表示其中有非預期的內容：停止並回報 acceptor，不查看、不列出、不刪除任何東西。
- 授權 (a) 寫的是「允許建立及寫入」，沒有寫移除，所以這一步列入第 5 節的請求，不由 DA 推定。

## 5. 重跑的條件

**現有授權不涵蓋重跑。** 理由：
- 授權寫明「任一 Gate FAIL、BLOCKED 或 NOT VERIFIED 時，停止後續凍結動作並回報。不得跳步或自行重試。」S1 以 BLOCKED 停止；以修正後的工具重跑同一流程就是重試。
- (a′) 的授權只涵蓋 FAIL 集合 {M2} 與 {M2, M4}，不涵蓋第 1 節第 7 項預期的 {M5}、{M2, M5}、{M2, M4, M5}。
- 移除空目錄不在 (a) 的「建立及寫入」之內。

授權 (a)～(d) 的其他範圍（讀取的路徑、16 趟 pace、G-REG 的 ±10% Gate、AQ-1 scope、`--no-landmarks --data-origin real`、commit 的條件、independent audit）都不需要改變。

**給 acceptor 的單一請求**（請回覆「核准重跑」或修改其範圍）：

> **W-FREEZE 重跑（E1 Freeze RB-7 Authorization 的補充）**
> 1. 前提：W-PREP-2（`decision-20261120-e1-freeze-r0-shape.md` 第 3 節）已 commit，其 independent audit 已 closure；FM-6 的 16 個檔與 `E1-AP-v1` 的指紋仍等於 freeze preparation record 第 1.2 節。
> 2. 重跑的第一步：以 `rmdir data/private/e1_freeze/rebuild data/private/e1_freeze/frozen data/private/e1_freeze/logs data/private/e1_freeze` 移除 2026-11-20 這次建立的四個空目錄。失敗即停止並回報，不列出、不查看其內容。
> 3. 之後依 freeze preparation record 第 9 節，從第 0 步重新完整執行一次。原 (a)～(d) 的範圍與條件不變；不得跳步；這一次之內不得再重試。
> 4. (a′) 的條件改為：R0 的 D1、D2、D3、M1、M3 均通過，而且失敗項目恰為下列之一：{M2}、{M2, M4}、{M5}、{M2, M5}、{M2, M4, M5}。動作與其餘限制同原 (a′)：
>    - 輸出 `data/private/e1_freeze/trip_manifest_e1.json`；
>    - 不修改原始對照表，不開啟 GPX；
>    - 以新檔重跑 R0，必須 PASS 才可繼續。
>    其他失敗組合一律停止。
> 5. 執行日期是實際執行的日期，`manifest_id` 為 `FM-<實際執行日>-01`，必須在 2026-12-05 或之前；不得補填或倒填。

**其他條件。**
- 重跑沿用 W-FREEZE 的同一份 worklog：保留 2026-11-20 這次停止的紀錄，另起一節記錄重跑。
- 凍結的 HEAD 必須包含 W-PREP-2 與其 audit 結案的 commits。若重跑在另一天進行，branch 名稱與 `manifest_id` 都依實際日期。
- 2026-11-20 這次沒有寫出凍結清單，所以 `-01` 仍可使用。
- S8 的 independent audit 在凍結之後照原規定進行一次，涵蓋兩次執行的紀錄。

## 6. 是否改變 accepted 語義；SPEC-E1；escalation

- **是否改變 accepted 語義：否。**
  - CR-01 §13、AP-1、FM-5、16／4／1 的分配、AQ-2 的排除、契約 1 的 `trip_role` 列舉都不變。
  - `ingest`、`freeze.py`、`holdout_eval.py`、`run_e1.py` 的 accepted 行為不變；FM-6 不變；`E1-AP-v1` 不變。
  - 更正的是本 DA 在 freeze preparation record 第 5.1 節寫的工具契約（形狀規則與一個新增的冗餘代碼 M5），屬治理 §5.3 第 2 類。
  - 擴充 (a′) 涵蓋的 FAIL 集合需要 acceptor 授權（第 5 節），本 record 不代行，也不擴大 RB-7 讀取的路徑或欄位：診斷計數由同一次程式讀取產生。
- **SPEC-E1：不需要變更。**
- **Escalation：沒有。**
  - E-DA/D1 不成立：只有一種合理讀法。`null` 是既有寫出程式的表示，M2 的語義已經涵蓋它；下游程式的要求由原始碼直接決定。
  - E-DA/D2 不成立：本 DA 先前的形狀規則是由 Executor 的停止與原始碼證據指出的錯誤，沒有 FA ruling 或經 route 的 Reviewer finding 推翻或爭議它；本 DA 依證據更正，沒有爭議需要升級。
- **停止是正確的**：R0 依設計 fail closed。沒有任何 GPX 被開啟，原始碼顯示指定檔也沒有被開啟。

## 7. 對 freeze preparation record 的影響（以本 record 為準，不修改原 record）

| 原 record 的位置 | 依本 record 讀 |
| --- | --- |
| 第 5.1 節「形狀」 | CL-R0-1 第 2 項 |
| 第 5.1 節 M2 | CL-R0-1 第 3 項 |
| 第 5.1 節代碼表 | 新增 CL-R0-1 第 4 項的 M5 |
| 第 5.1 節輸出 | 加上 CL-R0-3 的各行 |
| 第 5.5 節 `align-roles` | CL-R0-2 |
| qda 第 2 節的 (a′) 前提與文字 | 第 5 節第 4 項（acceptor 核准之後才生效；之前仍是原文） |
| 第 9 節第 0 步之前 | 第 4 節的 `rmdir`（acceptor 核准之後才生效） |
| 第 7 節 B-4 | 仍未解決；W-PREP-2 的診斷提供確認的方法 |

## 8. 狀態與受影響的 work items

- **W-FREEZE**：BLOCKED 於 S1，等 W-PREP-2 與 acceptor 對第 5 節的核准。S2～S7 都 NOT RUN。R0、G-REG、AQ-1、研究用配速表、凍結清單都 NOT RUN；E1 Lite NOT RUN。
- **W-PREP-2**：新增，可以立即派工（第 3 節）。
- **W-PREP**：維持結案，不重開。
- **B-3**（授權）：新增第 5 節的請求。**B-4**：未解決。**B-5、B-6、B-7**：不變。12/5 期限：仍可達成，前提是 W-PREP-2 與重跑都在 2026-12-05 或之前完成。

## 9. 執行紀錄

讀過：W-FREEZE worklog 全文（未追蹤，沒有 stage）；`prefreeze_checks.py` 第 95～300 行；`run_m1b.py` 檔首與第 40～131 行的寫出段落；`holdout_eval.py` 的 `_trip_entries`；`run_e1.py` 對 `load_manifest` 的匯入行；先前讀過的 `ingest/__main__.py` 的 `load_manifest`、`freeze.py` 的 `_trip_roles`（freeze preparation record 第 13 節）。執行：`git branch --show-current`、`git log`、`git status --short`、`sed`、`grep`（只在 `docs/governance/records/`、`experiments/`、`src/`）。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env` 或 GPX，沒有執行 `experiments/` 的任何腳本，沒有網路請求；沒有修改程式、測試或其他 record；沒有派工任何 subagent。本 DA 在 topic branch `e1-freeze-20261120` 作本機 commit（SA-1），只 stage 本檔；沒有 push。

Decision: 對 R0 而言，被排除行程的 `trip_role` 為 `null` 或缺少是合法的輸入（CL-R0-1）；下游的 `ingest`、`freeze.py`、`holdout_eval.py` 不接受它而且不修改，所以凍結必須使用 `align-roles` 的對齊檔；新增 M5 與無代號的診斷計數（CL-R0-3）；修正由新的 Lightweight work item W-PREP-2 進行（H-2／H-3，一次 R1）；四個空目錄以 `rmdir` 移除；重跑需要 acceptor 核准第 5 節的單一請求（含 (a′) 的 FAIL 集合擴充為 {M2}、{M2, M4}、{M5}、{M2, M5}、{M2, M4, M5}）。不改變 accepted 語義或 SPEC-E1；沒有 escalation；真實凍結仍是 BLOCKED。

## 10. Clarification（2026-11-20）：W-PREP-2 audit 的 Q-DA-PREP2-01

由 Design Authority 依 W-PREP-2 R1 audit（`docs/governance/records/audit/20261120-e1-freeze-prep2-c1-r1.md`，commit `a0b0112`，`Verdict: PASS`）第 6 節的 routing signal Q-DA-PREP2-01（Executor 的 C-2）寫定。只追加，上文沒有改動；與上文衝突時以本節為準。治理 §5.3 第 2 類，不改變 accepted 語義。

**CL-R0-5：結構錯誤時三個計數的讀法。確認現行實作，不需要程式變更。** 第 2 節第 3 項「該欄位不符合更正後規則的項目數」讀作：
1. 計數的單位是 `trips` 陣列中的元素。
2. 不是物件的元素，視為一個沒有任何鍵的項目：`trip_id` 與 `inventory_status` 都缺少，各計入一次；`trip_role` 缺少是合法的（CL-R0-1 第 2 項），不計入。所以單一個非物件元素得到 (1, 0, 1)。
3. 對照表不是物件、沒有 `trips`，或 `trips` 不是陣列時，沒有任何項目可以投影，三個數都是 (0, 0, 0)。標準錯誤第一行的結構訊息（`the trip manifest is not an object with a list of trip objects`）已經指出原因。

依據：這是第 2 節第 3 項與 CL-R0-1 第 2 項的直接合成，不新增規則。這一行只是診斷，不影響任何判定。所有這些輸入的結果都不變：`trip_manifest_shape`、exit 2、沒有標準輸出與判定、不寫出任何檔、不讀取指定檔。`prefreeze_checks.py` 的 `_shape_problems` 與 `tests/test_e1_prefreeze_checks.py` 的 `test_prep2_ac3_shape_problem_counts_equal_an_independent_count` 符合本列。

**W-PREP-2 的結案。** 可以結案，條件如下：
1. dispatcher 依 audit 的 N-PREP2-01，把 Executor 與本次 `primary_reviewer` 派工的 binding 與存取核對證據寫入 W-PREP-2 worklog 並建立引用：thread／assignment、實際 model／effort／sandbox、則數、record 原樣複製後的 SHA-256。
2. worklog 引用本節作為 Q-DA-PREP2-01 與 C-2 的處置。

R1 PASS，沒有 blocking finding，不需要 R2 或其他 audit。N-PREP2-01 若發現 mapping 或存取不符，依 Bindings 第 3.1、3.3 節的規則處理，本節不替它作判定。

**第 5 節的重跑請求不變。** 給 acceptor 的請求維持第 5 節的原文，包含 (a′) 的五個 FAIL 集合與 `rmdir` 的步驟。它的第 1 項前提（W-PREP-2 已 commit、其 independent audit 已 closure）在上述結案條件成立時滿足。在 acceptor 核准之前，W-FREEZE 維持 BLOCKED，沒有任何重跑或私有資料讀取。
