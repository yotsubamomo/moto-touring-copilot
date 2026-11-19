# Decision record — #26 的 Q-DA-26-4（CL-RTE-1「固定原因」的範圍；CL-RTE-4）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-issue26-qda4`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；與寫定 SPEC-RTE、CL-RTE-1、CL-RTE-3 的是同一 DA。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（事件 89～91；HEAD `434b3cd`） |
| Work item | Issue #26（RTE-3，`src/moto_copilot/routes/coverage.py`），cycle 2 之後 |
| 觸發的紀錄 | `audit/issue-26-c2-r2.md` §2.2（cycle 2 R2，`BLOCKING`：getter 拋例外後以 `_absent` 依結構判斷，判為缺欄位時得到 `invalid_point`，而不是讀取階段的 `invalid_track`／`invalid_route`）；`audit/issue-26-c2-alt.md` §3.3（cycle 2 Alternate，`VERDICT: CLOSURE`：事實成立，改判 Low／non-blocking N-1，並 route Q-DA-26-4，§3.3.4） |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§4.2、§4.3、§4.5、§4.6、§5.3；Bindings m3 第 3.2 節（E-DA）、第 7 節（record-only paths）；orch-default v2.2 §7（P6）；`derivation-spec-rte.md` DD-RTE-3、RS-1、RS-2、CS-1、CS-3、§6.3 AC(6)、§13 CL-RTE-1、CL-RTE-3；`decision-20261119-issue26-qda.md` §2.2；`decision-20261119-issue26-qda3.md` §3；FA ruling `ruling-20261119-issue26-c1.md` §3.3 結果 1、2，§3.5 |

## 1. 問題

`coverage.py` 的 `_attribute`（第 219～231 行）讀 `getattr(obj, name)`；拋出 `Exception` 之後以 `_absent`（第 207～216 行）看物件的靜態結構，結構上沒有該屬性、類別也沒有動態屬性 hook 時回傳 `_MISSING`，之後由本模組的驗證拋出 `invalid_point: every … point needs lat and lon`；否則原例外交給 `_call`，轉為讀取階段的 `invalid_track`／`invalid_route`。getter 在拋出之前移除自己的 descriptor、換掉 `__class__`，或點是 `weakref.proxy`（含失效的 proxy）時，getter 的失敗被歸為 `invalid_point`。R2 與 Alternate 都確認：向外的錯誤型別恰為 `CoverageError`、原因是模組的固定常數、不含值、`__cause__` 與 `__context__` 都是 `None`、是錯誤而不是 `null`；分歧只在 reason 的**代碼**是否必須是讀取階段的那一個。

要裁決的：(1) CL-RTE-1 的「固定原因」是否要求 getter 例外一律回報為讀取階段的 reason；(2) 若是，「物件沒有這個屬性」如何定義；(3) 模組說明第 53～55 行的一句是否需要改寫；(4) #26 是否需要修改。

## 2. E-DA 判定：不成立

- **(D2) 不成立。** 本 DA 先前的決定是 CL-RTE-1：呼叫者物件的協定拋出的任何 `Exception`「一律轉為該模組的專用錯誤（固定原因，不含值），向外的錯誤 `__cause__` 與 `__context__` 都是 `None`」，以及「是錯誤，不是 `null`，也不略過」。CL-RTE-1 沒有寫 reason 的代碼，也沒有寫「該讀取階段的 reason」；R2 與 Alternate 都確認 CL-RTE-1 寫定的每一項後置條件在這條路徑上成立。R2 的較嚴讀法的來源是 cycle 2 R1 §2.3 的 required fix 與 FA ruling §3.3 結果 1 括號內的一句（「與一般例外在同一階段轉換時相同」），不是對 CL-RTE-1 內容的推翻。兩位 Reviewer 的分歧是對一個 CL-RTE-1 沒有寫的邊界的讀法，不是本 DA 的先前決定被證據推翻或實質爭議；本 DA 對這個邊界沒有先前的決定。這與 Q-DA-26-3（CL-RTE-3）的判定相同。
- **(D1) 不成立。** 候選有兩種：(A) 任何不取自呼叫者例外、不隨其性質改變的模組常數都是 CL-RTE-1 的固定原因；(B) getter 例外一律回報為讀取階段的 reason，只有「物件沒有這個屬性」時才是 `invalid_point`。證據足以裁決：
  - (B) 沒有可以實作、又不改變其他已定行為的版本。以協定判斷「沒有」（`getattr` 拋出 `AttributeError`）就是依例外的型別決定來源，cycle 2 R1 §2.2 與 FA ruling §3.3 結果 1 已不允許；以讀取之後的結構判斷，就是目前的做法與它的邊界；以讀取之前的結構判斷，對以 C 層轉送屬性讀取的型別（`weakref.proxy`）在靜態查找中與「沒有」無法區分，會把指向正常點、目前可以計算的 proxy 改判為 `invalid_point`（Alternate §3.3.1 的對照：100，11／11），改變有效輸入的結果。CL-RTE-3 對 mapping 的同類問題已寫明：依賴實作細節而不是協定，不是可驗證的保證。
  - 兩案的後果不實質不同：都是同一型別、固定原因、不含值、沒有 chain 的錯誤，都不回傳 `null`、不略過；差別只在診斷標籤。`src/` 中沒有任何程式依 `CoverageError.reason` 分支（Alternate §3.3.3 第 4 點，本 DA 以 SPEC-RTE 核對：沒有任何 AC 或下游介面依 `coverage` 的 reason 代碼分支）。

## 3. 裁決（CL-RTE-4）

1. **「固定原因」的意思。** CL-RTE-1 第 2 項的「固定原因」是本模組自己的原因常數（與固定的說明文字），**不取自呼叫者的例外**，而且**不隨呼叫者例外的任何性質改變**（型別、訊息、`args`、屬性、`reason`、chain）。它可以依本模組自己對輸入的觀察（例如結構）而不同。CL-RTE-1 **不規定**哪一種失敗對應哪一個代碼；`invalid_point` 與 `invalid_track`／`invalid_route` 都是合乎 CL-RTE-1 的固定原因。本模組的 reason 代碼是診斷標籤，不是契約的分支條件。
2. **對 R2 §2.2 的適用。** 目前 `_attribute`／`_absent` 的行為（getter 失敗後依讀取之後的靜態結構判斷，判為沒有該屬性時由本模組的驗證報 `invalid_point`）合乎 CL-RTE-1：結果不取自、也不隨呼叫者例外的性質改變（同一物件上三種例外得到同一個 reason，Alternate §3.3.1），其餘後置條件全部成立。**它不是違反契約的 implementation defect。** 第 1 項的較嚴讀法（任何 getter 例外都必須回報為讀取階段的 reason）不是契約要求，本 DA 不採用；因此第 (2) 問「沒有這個屬性」的定義不需要寫成契約——它是本模組的診斷判斷，以讀取之後的靜態結構為準（第 3 項）。
3. **模組說明第 53～55 行的讀法。** 「A point that has no `lat` or no `lon` at all (neither the point nor its class defines it) is an invalid point; an exception raised while reading an attribute the point does define is a read failure of the track」中的「defines」，依本列讀作「在讀取失敗之後，以靜態查找在點或其類別上找得到，或類別有動態屬性 hook」（`_absent` 的定義）。依這個讀法，該句描述的是本模組的實際行為，不是對所有 getter 失敗的分類保證，也不違反 E-7。**不要求改寫**；之後若改寫，只能寫成這個讀法，並寫明兩種情形都是固定原因、不含值的 `CoverageError`（TI-RTE-26-1，可選）。
4. **對 SPEC-RTE 其他 Tickets 的同類讀取。** 同一原則適用 RTE-2、RTE-4：錯誤的 reason 代碼是各模組的固定常數，契約不規定代碼的分類；但 **SPEC-RTE 明文區分的結果仍是契約**，不受本列影響：錯誤與 `null` 的分別（RS-2）、RI-1 的例外與 RI-3 的例外的分別（CS-1、CS-3）、建立失敗時不回傳任何部分的路線目錄（FP-1、WP-1、DD-RTE-2）。RTE-4 讀配速表表頭或路線目錄時呼叫者物件拋出的例外，依 CL-RTE-1 轉換，結果必須是不回傳任何路線目錄的失敗（CS-3 的 fail closed），不得被當成「`category_scheme` 相同」，也不得進入重建。
5. **不是新的 requirement。** DD-RTE-3、CL-RTE-1、CL-RTE-3 的文字不改；本列寫明 CL-RTE-1「固定原因」的範圍，屬治理 §5.3 第 2 類。FA ruling 不是 requirement 的來源（治理 §4.5），本列不修改、也不解釋 FA ruling 本身；它寫明的是契約（CL-RTE-1）的語義，cycle 2 的 Reviewer 與 Orchestrator 依契約判定。

## 4. 對 #26 的處置

- **程式與測試不需要修改。** 本 record 沒有新的契約要求，R2 §2.2 依 CL-RTE-4 不是契約違反；不要求 correction，**不授權、也不需要任何新的 cycle**。FA ruling §3.5 的 progress limit 不因本 record 被觸發或改變；它所針對的 root cause（呼叫者例外的內容或呼叫者決定的 reason 離開模組）在這條路徑上不存在（Alternate §3.3.3 第 3 點），本 DA 同意這個判斷。R2 與 Alternate 的 records 各自保留（治理 §4.6）；本 record 不覆寫任何 audit record，也不代 Orchestrator 判定 #26 的結案。#26 的結案由 Orchestrator 依 orch-default §7 的 predicates 判定；本 record 滿足 P6 對 Q-DA-26-4 的要求。
- **R-26-11（紀錄，record-only）。** `docs/governance/records/worklog/issue-26.md`（Bindings 第 7 節的 record-only path，不改變受審 subject 的 identity）：(a) 引用本 record 與 CL-RTE-4，把 Q-DA-26-4 標為「已裁決（CL-RTE-4）」；(b) Alternate N-1 的 disposition：記載第 1 節的限制（getter 失敗在讀取之後的結構上找不到屬性時，由本模組的驗證報 `invalid_point`；向外的錯誤仍是固定原因、不含值、沒有 chain）；(c) 更正 §12.3、§12.8 的完整性主張：不寫成「呼叫者的物件拋出的任何 `Exception` 都在 `_call` 中被取代」，改為「在 `_call` 中被取代，或在 `_attribute` 中被捨棄後由本模組的驗證報錯；兩種情形向外都是固定原因、不含值、沒有 chain 的 `CoverageError`」。只改 worklog；`coverage.py`、測試與其他檔案不改。
- **TI-RTE-26-1（可選，tracked item）。** 模組說明第 53～55 行依第 3 項的讀法寫得更精確。它不是 #26 的結案條件，不是新工作；owner DA，之後可併入 G-DOC，或在另有授權的單點修正（Bindings 第 4 節）中處理。在那之前，SIA 依第 3 項讀這一句。

## 5. 對其他 work items 與 evidence 的影響

| 對象 | 影響 | Owner |
| --- | --- | --- |
| #26（RTE-3） | R-26-11（worklog，record-only）；程式、測試不改；不授權新 cycle | Orchestrator；Executor（record-only） |
| #25（RTE-2） | pack 加入本 record：reason 代碼是模組的固定常數，契約不規定分類；FP-1、WP-1 的「整個建立失敗、不回傳部分結果」照舊（CL-RTE-4 第 4 項）。不另增 AC | Orchestrator；Executor；Reviewer |
| #27（RTE-4） | 同上；讀取配速表表頭或路線目錄時的呼叫者例外，結果是不回傳路線目錄的失敗，不得當成相同或進入重建（CL-RTE-4 第 4 項）。RI-1 與 RI-3 的例外區分是契約 | Orchestrator；Executor；Reviewer |
| #24（RTE-1） | 不受影響 | — |
| SPEC-RTE SIA | pack 加入本 record；SRTE-AC3、SRTE-AC5 不以 reason 代碼的分類作為判準，只核對 CL-RTE-1 的後置條件與 SPEC-RTE 明文區分的結果；模組說明第 53～55 行依 CL-RTE-4 第 3 項讀 | Orchestrator；SIA reviewer |
| E1 | 沒有影響 | — |
| `derivation-spec-rte.md` | 第 13 節末追加 CL-RTE-4 一列；既有文字不改 | 本 DA |

## 6. 是否改變 accepted 語義、boundary、是否需要 acceptor

**不改變 accepted 語義**：CL-RTE-4 寫明 CL-RTE-1「固定原因」的範圍，DD-RTE-3 的保證、CL-RTE-1 的後置條件、RS-2 的錯誤與 `null` 的分別都不變（治理 §5.3 第 2 類）。**在 OC-1 boundary 內。不需要 acceptor。**

## 7. 執行紀錄

讀過：`audit/issue-26-c2-r2.md` §2.2；`audit/issue-26-c2-alt.md` 的結論列、§3.3（含 §3.3.1～§3.3.4）、§6 H-3 段、§7 N-1、§9；`src/moto_copilot/routes/coverage.py` 第 40～60 行與第 205～242 行；`derivation-spec-rte.md` 第 13 節；本 DA 的兩份先前 records（`decision-20261119-issue26-qda.md`、`decision-20261119-issue26-qda3.md`）。執行：`git rev-parse HEAD`（`434b3cd`）。沒有執行任何程式或測試。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試或其他 records（`derivation-spec-rte.md` 只在第 13 節末追加一列）；沒有派工任何 subagent。

Decision: Q-DA-26-4——E-DA 不成立（D2：CL-RTE-1 沒有規定 reason 代碼，兩位 Reviewer 都確認它寫定的後置條件成立，分歧是對未寫邊界的讀法；D1：較嚴的讀法沒有不改變其他已定行為的可實作版本，兩案後果只差診斷標籤）；CL-RTE-4：「固定原因」是不取自、也不隨呼叫者例外任何性質改變的模組常數，不規定代碼的分類，`invalid_point` 合乎 CL-RTE-1；R2 §2.2 不是契約違反；模組說明第 53～55 行依讀取之後的靜態結構讀，不要求改寫（可選 TI-RTE-26-1）；#26 程式與測試不改，只更新 worklog（R-26-11，record-only），不授權新 cycle，不觸發 FA §3.5；RTE-2／RTE-4 同一原則，SPEC-RTE 明文區分的結果（錯誤與 `null`、RI-1 與 RI-3、不回傳部分結果）仍是契約；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。
