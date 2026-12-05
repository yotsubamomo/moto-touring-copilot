# Decision record — Issue #35（PLN-3）R1 的 routing signals RS-35-01、RS-35-02

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue35-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`） |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` AR-2、EV-3、EV-4、EV-6、EV-8、TL-3、RN-2、CL-PLN-2） |
| 讀過的證據 | `docs/governance/records/audit/issue-35-c1-r1.md` 第 5～8 節（R1 `Verdict: PASS`，Claude path，commit `9abc62e`；C-1、C-3 列與第 8 節的 RS-35-01、RS-35-02；本 reviewer 另外轉交的 `best_status` 事項；N-35-01）；`docs/governance/records/worklog/issue-35.md`；`src/moto_copilot/planner/evaluate.py` 的 `guarded_eta`（第 420～445 行）、`evaluate_round` 的入口檢查與迴圈（第 725～765 行）、`failed_round`（第 767～790 行）、第 680～682 行的規則 4；`src/moto_copilot/planner/types.py` 的 `RoadEventsInput`（第 795～823 行）；`planner/breaks.py` 的 AR-2；`derivation-spec-pln.md` §4.3（TL-\*）、§4.5（AR-2）、§4.6（EV-\*）、§13 |
| **結論** | **RS-35-01**：AR-2 的無休息 ETA 以 `departure_time = earliest_departure` 計算；它失敗時，`failure` 是 TX-STEP-ETA，`{time}` 是 `earliest_departure` 的 DF-1；EV-4 已失敗時沿用「配速資料涵蓋比例的計算」（第一個失敗的步驟）。**RS-35-02**：`source_available = True` 時 `evidence` 必須存在（TL-3 的契約）；由 G-SRC 保證，由 PLN-6 在 UNDERSTAND 之前檢查；不合格是工具輸入的錯誤，不是 `Outcome`。**#35 的產物不需要修改**（PLN-3 的 `failed_round` 已能表達 RS-35-01，RS-35-02 在入口之前擋下）；不需要審後驗證。不改變 accepted 語義；沒有 escalation |

## 1. 不是 E-DA/D2

兩項都是 R1 明示「不是 blocking finding」的契約不足：AR-2 的 ETA 失敗用哪一個 TX-STEP，與 TL-3 的 `evidence` 是否必填，本 DA 先前都沒有寫定。R1 沒有以證據推翻本 DA 的決定。

## 2. 裁決

### 2.1 RS-35-01：AR-2 的無休息 ETA 失敗時的 `failure`（CL-PLN-15）

1. **AR-2 的 ETA 寫定為以 `departure_time = earliest_departure`、`breaks = []`、`plan_id` 依 EV-6 的樣式（第 0 輪、`earliest_departure`）計算**，經 `planner.evaluate.guarded_eta`（EV-3 的同一個守門）。AR-2 原文說它「與出發時間無關」：典型騎乘時間只依路段類別，取哪一個出發時間結果相同；寫定這一個值只是為了紀錄可以判定。
2. **它失敗時（`guarded_eta` 的 `EvaluationError`），結果是 `evaluation_failed`，`failure` ＝ TX-EVAL-FAIL＋TX-STEP-ETA，`{time}` ＝ `fmt_time(earliest_departure)`**，由 `failed_round(step_text=…)` 組成第 0 輪。理由：這次 ETA 就是「出發時間 `earliest_departure` 的抵達時間估計」；第一個候選（EV-5 的 d₀ ＝ `earliest_departure`）的 ETA 會以同樣的原因失敗；不選「路線目錄的準備」，因為失敗可能來自配速表（契約 3），不一定是路線目錄。
3. **第一個失敗的步驟優先。** RN-2 的順序是：路線目錄的建立（EV-1；失敗是 `PreparationFailed`，CL-PLN-2）→ 涵蓋比例（EV-4）→ AR-2 的 ETA → 候選（EV-5～EV-8）。EV-4 已失敗時（`PreparedRoute.failure` 非 `None`），不再計算 AR-2 的 ETA，`failure` 沿用「配速資料涵蓋比例的計算」（`evaluate_round` 的現行行為）。
4. BR-1 的數目不符照 §4.5 用「路線目錄的準備」並產生 `evaluation_failed`（R1 已判定在契約內）。

### 2.2 RS-35-02：規則 4 的來源與證據（CL-PLN-16）

1. **TL-3 的契約：`source_available = True` 時 `evidence` 必須是 `EV-ROAD` 的 Evidence，不得是 `None`。** 理由：規則 4 的 PASS 或 FAIL 依賴事件來源；SPEC-001 4.6、§6 要求判定引用它的來源證據，NFR1 要求可追溯。若改成「沒有證據時 `evidence_ids` 是空清單」，規則 4 會在沒有任何可追溯來源的情況下判為 PASS 或 FAIL，這是 fail open。
2. **誰保證、在哪裡檢查。**
   - **G-SRC**（路況工具的產生者）保證：有來源時一定附上 `EV-ROAD`（`simulated` 的情境檔是 `source_type = simulated`，NFR5）。
   - **PLN-6** 在 `start_plan` 中、表單檢查之後、UNDERSTAND **之前**，與 `check_vocabulary_for_profile`（R-34-PLN6-2）一起檢查注入的工具輸入：`road_events.source_available` 是 `True` 而 `evidence` 是 `None` 時拋出固定訊息的 `ValueError`（工具輸入的錯誤），不轉成 `Outcome`，不呼叫 Planner，不產生任何外送。
3. **已結案的 PLN-2 `types.py` 不修改。** `RoadEventsInput` 的型別檢查維持現狀（它已拒絕「沒有來源卻有事件或證據」）；收緊型別的檢查記為 tracked item **TI-PLN-TL3-1**（owner DA；在 G-SRC 的 derivation 中決定是否以那張 Ticket 修改 `types.py`，或維持 PLN-6 的入口檢查）。
4. **#35 不修改。** `evaluate_round` 照 EV-6 的字面寫 `EV-ROAD`；不合格的輸入不會到達它（第 2 點）。若仍然到達，結果會被 AS-7 的 V-5 拒絕（fail closed，`PlanResultInvalid`），不會被當成 PASS。

## 3. 必要的 deltas

### 3.1 #35（PLN-3）

**沒有。** `failed_round` 已允許「三個候選步驟以本輪 EV-5 出發時間的 DF-1 寫成的文字」，其中包含 `earliest_departure`；RS-35-02 的檢查放在 PLN-6 的入口。#35 的產物與 R1 PASS 不受影響，不需要審後驗證。worklog 的 C-1、C-3 處置由 Orchestrator 或 Executor 以 record-only 的方式改為引用本 record。

### 3.2 之後的 Tickets 與 gaps

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-35-PLN6-1 | PLN-6 | AR-2 的 ETA 依 CL-PLN-15 第 1 點經 `guarded_eta` 計算；失敗時以 `failed_round(step_text=TX_STEP_ETA.format(time=fmt_time(earliest_departure)))` 組成第 0 輪，結果 `evaluation_failed`；`PreparedRoute.failure` 非 `None` 時不計算它，沿用涵蓋比例的失敗。整合測試各一例 |
| R-35-PLN6-2 | PLN-6 | `start_plan` 在 UNDERSTAND 之前檢查 CL-PLN-16 第 2 點；不合格時拋出固定訊息的 `ValueError`，transport 的呼叫次數是 0（測試） |
| R-35-PLN6-3 | PLN-6 | PLN-6 的模組不直接呼叫 `pace.compute_eta`；每一次 ETA 都經 `planner.evaluate`（`evaluate_round` 或 `guarded_eta`）。AST 測試：`assemble.py`、`run.py` 不匯入 `moto_copilot.pace` |
| R-35-PLN6-4 | PLN-6 | N-35-01：整合測試加入「Profile 缺 `tank_capacity_l`」與「缺 `consumption_l_per_100km`」各一例，規則 2 是 UNKNOWN（`R2_PROFILE_INCOMPLETE`），沒有 FEASIBLE 的候選 |
| R-35-PLN4-1 | PLN-4（RP-1） | `found` 與結束的判定只在該輪 `failure is None`（評估完成）時進行；評估失敗的一輪不得以 `best_status` 判定 `found`（R1 轉交的事項） |
| R-35-SRC-1 | G-SRC | 路況工具在 `source_available = True` 時一定附上 `EV-ROAD`（CL-PLN-16 第 1 點）；暮光終與加油站的證據依 TL-1、TL-2 |
| TI-PLN-TL3-1 | DA（G-SRC 的 derivation） | 是否在型別層收緊 `RoadEventsInput`（CL-PLN-16 第 3 點） |

## 4. Clarifications（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-15 | AR-2 的無休息 ETA 以 `departure_time = earliest_departure`、`breaks = []` 經 `guarded_eta` 計算；失敗時 `evaluation_failed`，`failure` 是 TX-STEP-ETA，`{time}` 是 `earliest_departure` 的 DF-1；RN-2 中第一個失敗的步驟優先（EV-4 已失敗時沿用涵蓋比例的 TX-STEP，不再計算 AR-2 的 ETA） |
| CL-PLN-16 | TL-3：`source_available = True` 時 `evidence` 必須是 `EV-ROAD`；G-SRC 保證，PLN-6 在 UNDERSTAND 之前檢查，不合格是工具輸入的錯誤（固定訊息的 `ValueError`，不是 `Outcome`）；規則 4 的 `evidence_ids` 不改為以證據存在為條件 |

## 5. 是否改變 accepted 語義；escalation

**否。** CL-PLN-15 只寫定 AR-2 的出發時間（AR-2 已說明與它無關）與失敗紀錄的文字，使用既有的 TX-STEP；CL-PLN-16 使 TL-3 與 NFR1、SPEC-001 4.6 一致，方向是 fail closed。沒有修改已結案的程式。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（第 1 節；兩項的替代做法中，一種與既有文字不一致或是 fail open，現有證據可以裁決）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出、搜尋或檢查 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (RS-35-01, RS-35-02): AR-2 的 ETA 以 `earliest_departure` 計算，失敗時 TX-STEP-ETA 加 `earliest_departure`，第一個失敗的步驟優先（CL-PLN-15）；有路況來源時必須有 `EV-ROAD`，G-SRC 保證、PLN-6 在 UNDERSTAND 前檢查（CL-PLN-16）；#35 不修改；PLN-4、PLN-6、G-SRC 依 R-35-\*；不改變 accepted 語義；沒有 escalation。
