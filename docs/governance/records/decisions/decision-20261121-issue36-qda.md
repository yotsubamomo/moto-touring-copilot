# Decision record — Issue #36（PLN-4）R1 的 routing signals RS-36-01、RS-36-02

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue36-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），在 #36 的 targeted correction 之前 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` BR-1、BR-3、BR-5、AR-1、AR-2、CQ-6、CQ-7、RP-2、RP-7、LM-9、LM-10） |
| 讀過的證據 | `docs/governance/records/audit/issue-36-c1-r1.md` 第 6 節 C-1～C-9（R1 `Verdict: BLOCKING`，commit `b302620`；唯一的 implementation finding R1-36-01 由 Executor 修正）；`docs/governance/records/worklog/issue-36.md`；`src/moto_copilot/planner/replan.py`（`_Route` 的 `leg`，第 134～136 行；`_whole_minutes`，第 172～176 行；`_replan_input`；`plan_rounds` 的簽名）；`planner/breaks.py` 與 `planner/understand.py` 中產生 `duration_s` 的各處（`* 60`）；`derivation-spec-pln.md` §4.4～§4.7、§13；SPEC-RTE CN-2（檢查點的順序：同一個位置上依序是去程的檢查點、`turnaround`、回程的檢查點） |
| **結論** | **RS-36-01：**折返點本身屬 `outbound`（去程的最後一點）；維持 `replan.py` 的現行行為，寫定為 CL-PLN-17，PLN-5 的提示說明。**RS-36-02：**SPEC-PLN 的每一筆休息都是整分鐘（`duration_s` 是 60 的正整數倍），這是 PLN-2、PLN-4、PLN-6 的不變條件；PLN-4 在 `plan_rounds` 的入口、評估任何一輪之前一致拒絕，不取整、不改長度（CL-PLN-18）。#36 依 R-36-1～R-36-3 修改（與 R1-36-01 同一次 correction）。不改變 accepted 語義；不是 E-DA/D2；沒有 escalation |

## 1. 不是 E-DA/D2

兩項都是 R1 明示「不是 blocker」的契約不足：RP-7 沒有寫折返點的去回標記，SPEC-PLN 也沒有寫定休息長度的粒度。本 DA 先前沒有作過被推翻或爭議的決定。

## 2. 裁決

### 2.1 RS-36-01：折返點的 `leg`（CL-PLN-17）

**折返點本身屬 `outbound`。** 依據：(1) 折返點的 `after_seg_count` 是去程的段數 n_out，也就是去程最後一段的終點（SPEC-RTE SG-6、CN-1：「去程最後一段之後」）；(2) SPEC-RTE CN-2 的行經順序在同一個位置上是「去程的檢查點；`turnaround`；回程的檢查點」，騎士抵達折返點時剛走完去程；(3) 規則 3 的來回範圍是「折返點**之後**的所有路段」（`seg_index ≥ n_out`），折返點本身不在回程的範圍內，兩者一致。`replan.py` 現行的 `i <= turnaround` 即為此定義，維持。

這個標記只供 Planner 理解位置，不控制休息的保留、變更的套用或 ETA（R1 已核對）。PLN-5 的 REPLAN 提示說明：「`leg = outbound` 包含折返點本身；`return` 從折返點之後開始」（R-36-PLN5-1）。

### 2.2 RS-36-02：休息長度的粒度（CL-PLN-18）

**SPEC-PLN 只承諾整分鐘的安排。** 依據：SPEC-PLN 中每一個產生休息長度的地方都是「整數分鐘 × 60」——騎士的休息（LM-9 的 `duration_min`、CQ-6 的整數分鐘回覆）、預設休息（AR-1、AR-2 的 `default_break_duration_min`、CQ-7）、加油休息（BR-5 的 `refuel_duration_min`）、重新規劃（RP-2 的 `to_duration_min`）；BR-3 的合併是整分鐘的和。RP-7、LM-9 以分鐘與 Planner 溝通。所以在 SPEC-PLN 內，**每一筆 BreakArrangement 的 `duration_s` 都是 60 的正整數倍**，這是一個不變條件；契約 4 與 `evaluate_round` 接受任意正整數秒，是因為它們是較下層、較一般的介面，不表示主程式會產生非整分鐘的安排。

**在哪一層一致拒絕：PLN-4 的入口。** `plan_rounds` 在評估第 0 輪**之前**檢查傳入的安排：任何一筆休息的 `duration_s` 不是 60 的正整數倍時，以固定訊息的 `ValueError` 拒絕（程式錯誤：它表示 PLN-2 或呼叫者違反了不變條件），不評估任何一輪、不呼叫 Planner。這樣結果不再取決於「那一輪是否需要 REPLAN」。不取整，不修改任何長度（騎士指定的長度尤其不得改變，4.1 規則第 7 項）。`_replan_input` 中的 `_whole_minutes` 保留為內部斷言（入口通過之後不應失敗）。

PLN-3 的 `evaluate_round` 不改：它照契約 4 接受任意正整數秒，是較下層的元件。

## 3. 必要的 deltas

### 3.1 #36（PLN-4）的 targeted correction（與 R1-36-01 一起）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-36-1 | `plan_rounds` 的入口在評估第 0 輪之前檢查 CL-PLN-18；不合格時以固定訊息的 `ValueError` 拋出（不含值、沒有例外鏈），不評估、不呼叫 Planner | `src/moto_copilot/planner/replan.py` |
| R-36-2 | 測試：(i) 第 0 輪含 90 秒休息時，不論第 0 輪是否需要 REPLAN（有與沒有可用候選各一例），都在入口拒絕，Planner 的呼叫次數是 0，沒有任何候選被評估；(ii) 整分鐘的安排照常（既有案例）；(iii) RS-36-01：來回路線的 ReplanInput 中，折返點的 `leg` 是 `outbound`，折返點之前是 `outbound`、之後是 `return`；同一個位置上的回程檢查點是 `return`。若有既有斷言因本 record 改變，逐一列在 worklog | `tests/test_planner_pln4.py` |
| R-36-3 | worklog：C-1、C-7 的處置引用本 record；R1-36-01 的修正與證據 | `docs/governance/records/worklog/issue-36.md` |

範圍：只改上列三個檔；`planner/__init__.py`（CL-PLN-10）與其他模組不改；FM-6 不觸及。修正後進行 R2。

### 3.2 PLN-5、PLN-6

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-36-PLN5-1 | PLN-5（LM-10） | REPLAN 的提示說明 `leg` 的定義（CL-PLN-17）與「休息長度以整數分鐘表示」；`to_duration_min` 維持 1～600 的整數（RP-2） |
| R-36-PLN6-1 | PLN-6 | 交給 `plan_rounds` 的第 0 輪安排只來自 PLN-2 的 `arrange_round0`（與 BR-5 的加油休息），所以滿足 CL-PLN-18；`plan_rounds` 入口的 `ValueError` 是程式錯誤，不轉成 `Outcome`（與 AS-7 的 `PlanResultInvalid` 同類）；整合測試不需要另外的案例 |

## 4. Clarifications（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-17 | RP-7：檢查點的 `leg` 在來回行程中，折返點本身與它之前的檢查點是 `outbound`，折返點之後的是 `return`（與 SPEC-RTE CN-2 的行經順序一致）；單向行程全部是 `outbound` |
| CL-PLN-18 | SPEC-PLN 的每一筆休息的 `duration_s` 是 60 的正整數倍（不變條件）；PLN-4 的 `plan_rounds` 在評估之前一致拒絕不合格的安排（固定訊息的 `ValueError`，程式錯誤），不取整、不改長度；PLN-3 的 `evaluate_round` 照契約 4 不變 |

## 5. 是否改變 accepted 語義；escalation

**否。** CL-PLN-17 只寫定 RP-7 標記的值，與 SPEC-RTE 的順序及規則 3 的範圍一致；CL-PLN-18 把 SPEC-PLN 已有的「整數分鐘」來源寫成不變條件，並把拒絕放在一致的位置，方向是 fail closed，沒有取整或修改任何休息長度（O-2、Q-1 不受影響）。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（第 1 節）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出、搜尋或檢查 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (RS-36-01, RS-36-02): 折返點屬 `outbound`，維持現行行為（CL-PLN-17）；SPEC-PLN 的休息長度都是整分鐘，PLN-4 在 `plan_rounds` 入口一致拒絕非整分鐘的安排（CL-PLN-18）；#36 依 R-36-1～R-36-3 修改；PLN-5、PLN-6 依 R-36-PLN5-1、R-36-PLN6-1；不改變 accepted 語義；沒有 escalation。
