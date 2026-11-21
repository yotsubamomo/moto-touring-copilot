# Decision record — Issue #34（PLN-2）R1 的型別問題（R1-34-01）與 routing signals QDA-34-01～05

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue34-r1-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），在 #34 的 targeted correction 之前轉交 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` PD-VOC、UN-1、UN-5～UN-7、CQ-1～CQ-8、BR-1、BR-5、AR-1、AR-2、RP-3、§6.2 AC(8)）；SPEC-001 4.1 BreakRequest 的 `place` |
| 讀過的證據 | `docs/governance/records/audit/issue-34-c1-r1.md` 第 4 節（R1-34-01～03、N-34-01）與第 7 節（C-1～C-15；R1 `Verdict: BLOCKING`，commit `2f6be3b`）；`docs/governance/records/worklog/issue-34.md`；`src/moto_copilot/planner/` 全部檔案（特別是 `profile.py` 的 `_REF_ID`、`check_ref_id`、`PlaceVocabulary`；`understand.py` 的 `TURNAROUND`、`_place_question`、`apply_answers` 的第 530～545 行；`breaks.py` 第 150～165 行）；`src/moto_copilot/plan/texts.py` 的 `TX_OPT_*`；`derivation-spec-pln.md` §4.3～§4.5、§4.7、§6.2、§13；`decision-20261121-issue34-qda.md`；SPEC-001 4.1（BreakRequest 的 `place`：「詞彙表中的地標代號，或固定值 `turnaround`」） |
| **結論** | **R1-34-01：採 (b)＋(a) 的防禦**——`turnaround` 是保留代號，PD-VOC 不接受它當任何 `ref_id`（建構時拒絕），而且追問的答案在主程式內保留類別。**QDA-34-01：**維持 UN 的順序（UN-5 先於 UN-7）。**QDA-34-02：**途經點重複同一個代號是 Planner 的輸出不合格（`invalid_output`），兩條路徑統一。**QDA-34-03：**由詞彙表與 Profile 保證選項名稱不重複、不碰固定選項，PLN 端在建構與規劃開始時檢查；不合格是設定錯誤，不是規劃結果。**QDA-34-04：**PLN-4 在提案合法性階段拒絕位置 0 或 n 的加油。**QDA-34-05：**AC(8) 只限制 AR-2 的累計安排，折返點的預設休息照常（維持）。Executor 依 R-34-3～R-34-10 修改。不改變 accepted 語義；不是 E-DA/D2；沒有 escalation |

## 1. 不是 E-DA/D2

R1-34-01 是實作的缺陷：`apply_answers` 丟掉了答案的類別，`map_rider_breaks` 又以字串判斷折返點（R1 第 4 節）。它暴露的型別問題——`ref_id` 可以是 `turnaround`——本 DA 先前**沒有**作過決定：PD-VOC 只寫了樣式與唯一性，SPEC-001 4.1 則把 `place` 定義為「地標代號，或固定值 `turnaround`」。R1 沒有以證據推翻本 DA 的任何決定，而是要求本 DA 補上這個決定。QDA-34-01～05 都是 R1 列為 routing signals、明示「不是 implementation blocking finding」的契約不足。所以由本 DA 直接裁決。

## 2. 裁決

### 2.1 R1-34-01：`turnaround` 是保留代號（CL-PLN-12）

**採 (b)，並加上 (a) 的防禦。**

1. **保留代號（契約）。** SPEC-001 4.1 的 BreakRequest 以同一個字串欄位 `place` 表示「地標代號」或「固定值 `turnaround`」；這個表示只有在 `turnaround` 不可能是地標代號時才沒有歧義。所以 `turnaround` 是保留代號：**PD-VOC 的任何 `ref_id`（`PlaceOption.ref_id`、道路 `entries` 的代號）與 Rider Profile 出發錨點的 `ref_id` 都不得是 `turnaround`**（逐字比較；`Turnaround` 等其他字串照舊合法）。`profile.py` 在建構 `PlaceOption`、`PlaceVocabulary`、`RiderProfile`（`start_anchor`）時以固定訊息的 `ValueError` 拒絕，不回顯值。詞彙表的產生者（G-KB）保證不使用它（R-34-KB-1）。
2. **選 (b) 而不只選 (a) 的理由。** (a) 只在主程式內部分辨，`place` 欄位對外的意義仍然有歧義：UNDERSTAND 的輸出（LM-9 的 `break_requests[].place`）同樣用這個字串，Planner 寫 `turnaround` 時主程式無法知道它指的是折返點還是那個地標。保留代號同時消除兩處的歧義，而且不改變 SPEC-001 4.1 的欄位形狀與 LM-9 的 JSON。
3. **(a) 的防禦（實作）。** 保留代號之後碰撞已不可能，但追問的答案在主程式內仍須保留類別（`('via', ref_id)` 與 `('turnaround', TURNAROUND)`），`map_rider_breaks` 不以字串比較推斷類別以外的含義；任何不一致（例如類別是 `via` 而代號不在 `route_request.via`）是內部錯誤，不得改排到別的檢查點。

### 2.2 QDA-34-01：UN-5 與 UN-7 的順序（CL-PLN-13 第 1 點）

**維持現行順序：UN-1、UN-2（不合格）→ UN-4 → UN-5（`not_in_gazetteer` 的 route_error）→ UN-7（RefuelUnsupported）→ 追問。** 兩者都不產生計畫，沒有 fail open；一個 `Outcome` 只呈現一類結果。先回報 UN-5 的理由：它是目前唯一以 PlanResult 回報的結果（有 `adopted_conditions` 可供介面顯示），而且沒有可用的路線時其他條件都無從評估。騎士修正之後若仍有加油的指定，下一次規劃得到 UN-7；這是兩次回報，不是靜默省略。

### 2.3 QDA-34-02：重複的途經點（CL-PLN-13 第 2 點）

**`via` 中有兩個相同的 `ref_id` 時，Planner 的輸出不合格（`invalid_output` → `PlannerUnavailable`，LM-8），不論有沒有休息需求、休息是否指向它。** 理由：同一個地點在同一方向出現兩次時，SPEC-RTE WP-2 要求沿線里程嚴格遞增，路線目錄無法建立；而且休息需求只以代號指名，無法表示「第幾次經過」。所以這種輸出沒有任何可以完成的路徑，在 UN-1 就拒絕最一致。現在的 `ValueError` 路徑（未指地點而要問選項時）因此不會再出現。

### 2.4 QDA-34-03：選項名稱的唯一性（CL-PLN-13 第 3 點）

**由詞彙表與 Profile 保證，PLN 端檢查。** CQ-8 以選項字串回答，所以同一題的選項必須互不相同。規則：

1. `PlaceVocabulary` 建構時：所有 `PlaceOption` 的 `name` 互不相同；每一條道路的 `entries` 名稱在該道路內互不相同；任何名稱不得等於固定選項的文字（`TX_OPT_TURNAROUND`、`TX_OPT_NO_BREAK`、`TX_OPT_OUTBOUND`、`TX_OPT_RETURN`、`TX_OPT_ONE`、`TX_OPT_ROUND`）。逐字比較。
2. 詞彙表與 Profile 一起使用時（`check_vocabulary_for_profile(vocabulary, profile)`，`interpret` 一開始呼叫）：出發錨點的 `ref_id` 不得與詞彙表中的任何代號相同（現行），它的名稱不得與任何 `PlaceOption` 的名稱相同，也不得等於固定選項的文字。
3. 不合格是**設定錯誤**：以固定訊息的 `ValueError` 拋出，不是規劃結果、不是 `Outcome`。PLN-6 的 `start_plan` 在呼叫 UNDERSTAND **之前**先做這個檢查（R-34-PLN6-2），所以不合格的設定不會產生任何外送；G-APP 把它當成設定的錯誤處理（不是騎士的輸入錯誤）。
4. 在這些前提下，CQ-8 中「同一題的選項重複」不會發生；`interpret` 內的檢查保留為內部斷言。

### 2.5 QDA-34-04：位置 0 或 n 的加油（R-34-PLN4-1）

**PLN-4 在提案合法性階段拒絕**：RP-3 的 `add_refuel` 另加一條——目標檢查點的 `after_seg_count` 不是 0 也不是 n（契約 4：起點與終點不能有休息，而 BR-5 的加油必然伴隨一筆休息）。不合格的提案依 RP-1 結束（`no_valid_change`）。`breaks.py` 中 BR-5 的 `ValueError` 保留為內部斷言（不應被觸發）。之後 W-PLN-ACQ 若產生第一次規劃的加油，同樣適用。

### 2.6 QDA-34-05：ETA 未知時的折返點預設休息（CL-PLN-13 第 4 點）

**維持現行行為。** §6.2 AC(8) 的「ETA 未知時不排」指的是 AR-2 的累計安排（AR-2 的原文：「ETA 的 `status = unknown` 時不排預設休息（無法累計）」）；AR-1 第 (2) 點的折返點預設休息不需要累計時間，SPEC-RESOLUTION-001 §2.6 規定「套用預設休息時，折返點固定排一次休息」，與 ETA 是否可估計無關。所以 ETA 未知的來回行程，`rest_policy = default` 而且沒有騎士的休息時，仍有一筆 `rider_profile` 的折返點休息。

### 2.7 R1-34-02、R1-34-03、N-34-01、C-4

- **R1-34-02**（repr 回顯）：Executor 依 R1 的要求修正；本 DA 補一句：PD-IO 的所有輸入輸出型別與中間資料（`PlannerBreakRequest`、`PlaceChoice`、`DestinationChoice`、`UnderstandOutput`、`BreakRequest` 等）的 `repr` 一律不得含任何未經驗證、或可能取自行程描述的字串（CL-PLN-14）；DD-CON-2 的原則不變。
- **R1-34-03**（LF 測試）：不是契約問題。測試的目的是「提交的檔案是 LF」；它可以改為檢查 Git 中的位元組（例如 `git show :<path>` 或 blob 的內容），只要不刪除檢查、不放寬它的目的。派工端以 `core.autocrlf=false` 建立 worktree 也可以；兩者都要在受審的 checkout 上跑完 E-1 的完整 pytest。
- **N-34-01**：Executor 可以在這次修正中一併處理（缺欄位的 `StepFailure` 也回到 `invalid_output`）；不是必要條件。
- **C-4**（BR-5 的 `origin = planner` 與 BreakArrangement 的 `origin` 沒有 `planner`）：在 v1 不會發生（UN-7）。新增 tracked item **TI-PLN-BR5-1**（owner DA，W-PLN-ACQ 的 derivation）：決定第一次規劃的加油休息的 BreakArrangement `origin`；在那之前 PLN-4、PLN-5 不得自行擴充列舉。

## 3. Clarifications（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-12 | PD-VOC、PD-PRO、SPEC-001 4.1：`turnaround` 是保留代號，任何詞彙表代號、道路入口代號與出發錨點代號都不得是它（逐字比較），建構時以固定訊息的 `ValueError` 拒絕；追問的答案在主程式內保留類別，不以字串推斷 |
| CL-PLN-13 | (1) UN 的順序：UN-1／UN-2 → UN-4 → UN-5 → UN-7 → 追問。(2) `via` 中重複的代號是 `invalid_output`。(3) 詞彙表的地點名稱互不相同、每條道路的入口名稱互不相同、出發錨點的名稱與地點名稱不同，而且都不等於固定選項的文字；`PlaceVocabulary` 建構時與 `check_vocabulary_for_profile` 檢查，不合格是設定錯誤（不是 `Outcome`），PLN-6 在 UNDERSTAND 之前檢查。(4) §6.2 AC(8) 只限制 AR-2；AR-1 的折返點預設休息在 ETA 未知時照常 |
| CL-PLN-14 | PD-IO 的輸入輸出型別與中間資料的 `repr` 不含未經驗證或可能取自行程描述的字串 |

## 4. 必要的 deltas

### 4.1 #34（PLN-2）的 targeted correction（連同 R1-34-01～03 的修正）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-34-3 | CL-PLN-12 的拒絕：`PlaceOption`（`ref_id` 與每個 `entries` 代號）、`PlaceVocabulary`、`RiderProfile.start_anchor` 的代號是 `turnaround` 時以固定訊息的 `ValueError` 拒絕；不回顯值 | `planner/profile.py` |
| R-34-4 | R1-34-01 的修正：`apply_answers` 保留答案的類別；`map_rider_breaks` 依類別對應（`via` → 該方向的 `waypoint` 檢查點，`turnaround` → 折返點）；類別與代號不一致是內部錯誤，不改排到別處 | `planner/understand.py`、`planner/breaks.py` |
| R-34-5 | CL-PLN-13 (2)：`via` 重複代號 → `invalid_output`（兩條路徑都是） | `planner/understand.py` |
| R-34-6 | CL-PLN-13 (3)：`PlaceVocabulary` 的名稱檢查；新增公開的 `check_vocabulary_for_profile(vocabulary, profile)`（在 `profile.py`，列入 `__all__`），`interpret` 一開始呼叫；固定訊息的 `ValueError` | `planner/profile.py`、`planner/understand.py` |
| R-34-7 | CL-PLN-14 與 R1-34-02 的修正 | `planner/types.py`（及其他有 `repr` 的 PLN-2 型別） |
| R-34-8 | 測試：(i) R1 第 4 節 P-6 的資料現在在建構詞彙表時被拒絕；(ii) 一個合法詞彙表上，正常 constructor → clarification → 選途經點 → 對到該方向 `waypoint` 檢查點的 regression，與選「折返點」→ 對到 `turnaround` 的對照；(iii) 出發錨點代號為 `turnaround` 被拒絕；(iv) 重複的 `via` 在有與沒有休息需求、休息指向與不指向它時都是 `invalid_output`；(v) 名稱重複、入口名稱重複、名稱等於每一個固定選項、錨點名稱與地點名稱相同，都被拒絕；(vi) QDA-34-01 的順序（既有測試改為引用本 record）；(vii) QDA-34-05 的現行行為（既有測試改為引用本 record）；(viii) R1-34-02 的 sentinel regression；(ix) R1-34-03 的處理。若有既有斷言因本 record 改變，逐一列在 worklog | `tests/test_planner_pln2.py` |
| R-34-9 | 範圍：只改 `planner/types.py`、`profile.py`、`understand.py`、`breaks.py`、`tests/test_planner_pln2.py` 與 worklog；`planner/__init__.py` 依 CL-PLN-10 不改；PLN-1 的測試不改；FM-6 不觸及 | — |
| R-34-10 | worklog：C-1、C-2、C-3、C-5、C-9 的處置引用本 record；R1-34-01～03 的修正與證據 | `docs/governance/records/worklog/issue-34.md` |

修正後依治理進行 R2（H-4；由 Orchestrator 派工）。

### 4.2 之後的 Tickets 與 gaps

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-34-PLN4-1 | PLN-4（RP-3） | `add_refuel` 的目標檢查點的 `after_seg_count` 不是 0 也不是 n；否則提案不合格（`no_valid_change`）；測試各一例 |
| R-34-PLN6-2 | PLN-6（RN-2） | `start_plan` 在表單檢查之後、UNDERSTAND 之前呼叫 `check_vocabulary_for_profile`；`ValueError` 不轉成 `Outcome`，由 `start_plan` 拋出（設定錯誤）；整合測試證明此時 transport 的呼叫次數是 0 |
| R-34-PLN5-1 | PLN-5（LM-9、LM-10） | UNDERSTAND 的提示寫明：`turnaround` 只表示折返點，地點一律以詞彙表的代號表示；同一個途經點不重複列出 |
| R-34-KB-1 | G-KB | 詞彙表：不使用 `turnaround` 為任何代號；地點名稱互不相同、每條道路的入口名稱互不相同、都不等於固定選項的文字；出發錨點的名稱不與任何地點名稱相同（G-APP／Profile 的設定檢查） |
| TI-PLN-BR5-1 | W-PLN-ACQ（DA） | 第一次規劃的加油休息的 BreakArrangement `origin`（C-4） |

## 5. 是否改變 accepted 語義；escalation

**否。** CL-PLN-12 使 SPEC-001 4.1 已有的「固定值 `turnaround`」成為無歧義的保留代號，不改欄位形狀；CL-PLN-13 只決定 SPEC-PLN 的順序、拒絕與檢查的位置，方向都是 fail closed，騎士的休息不會被搬移或省略（O-2、Q-1）；CL-PLN-14 是 DD-CON-2 的直接適用。PD-VOC 的收窄（保留代號、名稱唯一）是本 DA 自己的操作定義，詞彙表的內容（A-7）仍由 acceptor 選擇，不受影響。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（第 1 節）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (R1-34-01, QDA-34-01～05): `turnaround` 是保留代號，PD-VOC 與出發錨點不接受它，追問答案保留類別（CL-PLN-12）；UN-5 先於 UN-7；重複的途經點是 `invalid_output`；選項名稱由詞彙表與 Profile 保證唯一並在 UNDERSTAND 前檢查（設定錯誤）；PLN-4 拒絕位置 0 或 n 的加油；ETA 未知時折返點的預設休息照常（CL-PLN-13）；repr 不含未驗證的字串（CL-PLN-14）；Executor 依 R-34-3～R-34-10；不改變 accepted 語義；沒有 escalation。
