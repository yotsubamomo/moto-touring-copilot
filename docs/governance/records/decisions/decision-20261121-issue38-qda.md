# Decision record — Issue #38（PLN-6）R1 的 routing signal QDA-38-01（`Clarification.pending` 的型別邊界），與 C-1、C-2、C-3、C-14 的確認

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue38-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md` 事件 97～100），在 #38 的 targeted correction 之前；HEAD `26b90e9` |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` RN-1、RN-2、CQ-8、CL-PLN-10、R-34-PLN6-1） |
| 讀過的證據 | `docs/governance/records/audit/issue-38-c1-r1.md` 全文（R1 `Verdict: BLOCKING`，SHA-256 `3f9242b907bb8f013dbc6544cd8980593f4052461c3da732d0178c1a64df808d`；第 3 節 R1-38-01、R1-38-02 只作背景；第 6 節 C-1～C-16 與 C-7 列的 QDA-38-01）；`docs/governance/records/worklog/issue-38.md` 第 5 節 D-5、D-6 與第 11 節 C-1～C-16；`src/moto_copilot/planner/run.py` 的模組說明、`PendingRun`（第 217～237 行）、`Outcome`、第 526 行的 `Clarification(request, PendingRun(...))`、`continue_plan`（第 558 行起）；`src/moto_copilot/planner/types.py` 的 `Clarification`（第 964～980 行，`pending: PendingPlan`，說明寫「for `apply_answers`」）；`src/moto_copilot/planner/understand.py` 的 `apply_answers` 簽名；`derivation-spec-pln.md` §4.9 RN-1～RN-3 與 §13；run record 事件 97～100 |
| **結論** | **QDA-38-01：可以有兩層 pending，但不得共用 PLN-2 的型別。** `planner.run` 定義自己的 `Clarification`（RN-1 的 Outcome），`pending` 是不透明的 `PendingRun`，只能原樣交回 `run.continue_plan`；PLN-2 的 `planner.types.Clarification`（`pending: PendingPlan`）維持只在 `interpret` 與 `apply_answers` 之間使用，不再出現在 run 的對外結果中（CL-PLN-23）。G-APP 可依賴的契約就是 `run` 的 `__all__` 與 CL-PLN-23。**C-1、C-2、C-3、C-14：確認在契約內**（與 R1 第 6 節相同），沒有新增要求。#38 依 R-38-1～R-38-4 修改，與 R1-38-01、R1-38-02 同一次 correction。不改變 accepted 語義；不是 E-DA/D2；不需要 acceptor；沒有 escalation |

## 1. 不是 E-DA/D2

R1 把 C-7 列為 routing signal，明示「非 implementation blocking finding」：RN-1 只寫 `Clarification(request, pending)`，沒有寫 run 層與 PLN-2 層的 pending 是否同一型別。本 DA 先前沒有作過這個決定，R1 也沒有以證據推翻本 DA 的任何決定。

## 2. 裁決

### 2.1 QDA-38-01（CL-PLN-23）

**問題的兩半。** (1) run 入口的 `Clarification.pending` 可否是包含表單、Profile、詞彙表的不透明 `PendingRun`、只交給 `continue_plan`，而 PLN-2 `interpret` 的 `Clarification.pending` 仍是 `PendingPlan`、只交給 `apply_answers`？(2) 若可，這個對外型別與使用邊界如何成為 G-APP 可依賴的契約？

**(1) 可以——內容上 D-6 的 `PendingRun` 是正確的設計。** `continue_plan(pending, answers, ctx)` 需要已檢查的表單（期限、出發油量、原文、`data_mode`），而 RN-1 的簽名沒有讓呼叫者再傳一次表單；把它與 PLN-2 的 `PendingPlan`、`start_plan` 的詞彙表與 Profile 一起保存在只有 `run` 能建立的不透明物件中，使續接只能沿用同一份已檢查的輸入（C-8，R1 判定在契約內）。

**但不得以 `planner.types.Clarification` 承載它。** 已結案的 `types.py` 把 `Clarification.pending` 宣告為 `PendingPlan`、說明為「for `apply_answers`」；run 把 `PendingRun` 放進同一個型別，使同一個公開型別的同一個欄位有兩種不相容的意義，G-APP 依型別說明或型別檢查都會得到錯誤的結論。`types.py` 已結案而且不得修改，所以解決方式放在 `run.py`：

- **`planner.run.Clarification`** 是 RN-1 的 Outcome 之一：`request`（ClarificationRequest，每次讀取時給新的複本，通過 `plan.validate_plan_response`）與 `pending`（`PendingRun`）。它是 `run` 自己定義的類別，列在 `run.__all__`；`run` 的 `Outcome` 型別聯集改用它。
- **`planner.types.Clarification`** 維持 PLN-2 的意義：`interpret` 的結果，`pending` 是 `PendingPlan`，只交給 `apply_answers`。`start_plan` 與 `continue_plan` 的回傳值中**不再出現**它。
- **使用邊界**（G-APP 可依賴的契約，CL-PLN-23）：G-APP 只從 `moto_copilot.planner.run` 匯入（R-34-PLN6-1），以 `isinstance(outcome, run.Clarification)` 辨認追問；`outcome.pending` 是不透明的值，只能在同一個程式行程中、未經修改地交回 `run.continue_plan`，連同同一份 `PlanContext` 的詞彙表與 Profile；不得讀取它的內容、序列化、複製到其他行程，也不得交給 `apply_answers`。`continue_plan` 對任何不是 `PendingRun` 的值（含 PLN-2 的 `PendingPlan`）以固定訊息的 `TypeError` 拒絕；`apply_answers` 對 `PendingRun` 依 PLN-2 既有的型別檢查拒絕。
- 這不改變 RN-1 的語義（Outcome 的種類與欄位名稱不變），只使型別與名稱一致；RN-1 的「`Clarification(request, pending)`」自本 record 起指 `planner.run.Clarification`。

### 2.2 C-1、C-2、C-3、C-14 的確認

都同意 R1 第 6 節的判定，**確認在契約內，不新增要求**：

| Concern | 確認 |
| --- | --- |
| C-1 | 只提供目標 GPX、沒有行程描述時，UNDERSTAND 仍呼叫一次（RN-2；UN-3、UN-8 需要它決定行程型態與 `rest_policy`），以空字串作為 `free_text`；任何引文都不可能合乎 UN-2。維持 |
| C-2 | 注入的 resolver 拋出例外時以 `routing_unavailable` 的 route_error 回報（DD-PLN-5：轉成固定的結果），是 fail closed 的 HOW；正式 resolver 的錯誤映射屬 W-PLN-RREQ |
| C-3 | UN-5 允許 `destination` 缺而 `unresolved_names` 為空，AS-8 以「、」相接代入 5.5 的文字，結果是空引號。文字不理想，但 5.5 的路線錯誤文字已由 acceptor 確認（U-16），沒有被要求的另一則模板；維持。是否為這種情形另訂文字，記為 tracked item TI-PLN-UX-1（owner DA，G-APP／G-DOC 時提出，不是本票的缺陷） |
| C-14 | AS-7 明定任何 V-\* 不合格都拋出 `PlanResultInvalid`、不回傳部分結果；在附加 Planner 文字之前另外過濾 V-9 會改變明定的結果行為。維持；G-APP 把 `PlanResultInvalid` 當成程式錯誤處理 |

## 3. 必要的 deltas

### 3.1 #38（PLN-6）的 targeted correction（與 R1-38-01、R1-38-02 一起；R1 的要求不在此重述）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-38-1 | 在 `run.py` 定義 `Clarification`（RN-1 的 Outcome）：唯讀、`request` 每次讀取給新的複本、`pending` 只接受 `PendingRun`、`repr` 不含任何問題文字或原文（只顯示題數，CL-PLN-14）；它的 constructor 與拒絕修改的 setter 依 R1-38-02 的錯誤邊界（固定訊息、無例外鏈）。`start_plan` 回傳它；`Outcome` 聯集與 `__all__` 改用它；模組說明的 `Clarification` 一節寫明 CL-PLN-23 的使用邊界 | `src/moto_copilot/planner/run.py` |
| R-38-2 | `continue_plan` 對不是 `PendingRun` 的 `pending`（含 PLN-2 的 `PendingPlan`、`planner.types.Clarification` 本身、`None`）以固定訊息的 `TypeError` 拒絕（現行行為；依 R1-38-01／02 確保無回顯、無例外鏈） | 同上 |
| R-38-3 | 測試：(i) `start_plan` 的追問結果的型別是 `planner.run.Clarification`，不是 `planner.types.Clarification`，`pending` 是 `PendingRun`；(ii) 把它的 `pending` 交給 `continue_plan` 得到預期的結果；(iii) 把 PLN-2 的 `PendingPlan`（由 `interpret` 直接取得）或其他值交給 `continue_plan` 是 `TypeError`，訊息固定、`__cause__` 與 `__context__` 都是 `None`；(iv) 把 `PendingRun` 交給 `apply_answers` 被拒絕；(v) `run.Clarification` 的 `repr` 不含問題文字與行程描述的 sentinel；(vi) `run.__all__` 含 `Clarification`、`PendingRun` 與其他 Outcome 型別（R-34-PLN6-1）。既有整合測試中以 `planner.types.Clarification` 判斷型別的地方改為 `run.Clarification`，在 worklog 逐一列出 | `tests/test_integration_pln.py`（或本票的其他新測試檔） |
| R-38-4 | worklog：C-7 的處置引用本 record；C-1、C-2、C-3、C-14 改為「DA 已確認」並引用本 record；TI-PLN-UX-1 記為 tracked | `docs/governance/records/worklog/issue-38.md` |

範圍：只改 `planner/run.py`、`planner/assemble.py`（R1 的修正需要時）、本票的測試檔與 worklog；`planner/types.py`、`planner/__init__.py`（CL-PLN-10）、PLN-1～PLN-5 的模組與測試都不改；FM-6 不觸及。修正後進行 R2。

### 3.2 之後的 work items

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-38-APP-1 | G-APP | 依 CL-PLN-23 使用 `run.Clarification`：只以 `isinstance(outcome, run.Clarification)` 辨認；把 `pending` 存在同一個行程的 session state 中、原樣交回 `continue_plan`；不序列化、不讀取內容；回答以 CQ-8 的題號與選項字串（或整數分鐘）組成 |
| TI-PLN-UX-1 | DA（G-APP、G-DOC） | C-3：`not_in_gazetteer` 而 `unresolved` 為空時的顯示文字是否另訂（5.5 的文字已由 acceptor 確認，改動需要提案） |

## 4. Clarification（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-23 | RN-1 的 `Clarification` 是 `planner.run.Clarification`：`request` 與不透明的 `pending`（`PendingRun`，只有 `run` 能建立，含 PLN-2 的 `PendingPlan`、已檢查的表單、詞彙表與 Profile）；`pending` 只能在同一個行程中原樣交回 `run.continue_plan`，不得讀取、序列化或交給 `apply_answers`；`continue_plan` 拒絕任何不是 `PendingRun` 的值。PLN-2 的 `planner.types.Clarification`（`pending: PendingPlan`）只用在 `interpret` 與 `apply_answers` 之間，不出現在 run 的對外結果中 |

## 5. 是否改變 accepted 語義；escalation；authority

**否。** RN-1 的 Outcome 種類、欄位名稱與 RN-2 的流程都不變；CL-PLN-23 只把已實作的兩層 pending 寫成一致的型別與使用邊界，放在新的 `run.py` 中，不修改已結案的 `types.py`，也不修改 `planner/__init__.py`。C-1、C-2、C-3、C-14 的確認不改變任何規則。沒有涉及任何支出、私有資料或保留事項。**不需要 acceptor。** **Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（第 1 節）。

## 6. 執行紀錄

只讀了「讀過的證據」列的檔案；所有 shell 指令都先 `cd /d/nchu/2026/AIoT/git_repository/moto-touring-copilot || exit 1`；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出、搜尋或檢查 `data/` 或 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。本 record 與 `derivation-spec-pln.md` 的追加由本 DA 依派工指示在 topic branch 作本機 commit（SA-1），不 push。

Decision (QDA-38-01): run 層的追問結果是 `planner.run.Clarification`，`pending` 是不透明的 `PendingRun`、只交回 `run.continue_plan`；PLN-2 的 `planner.types.Clarification` 只在 `interpret` 與 `apply_answers` 之間使用（CL-PLN-23）；C-1、C-2、C-3、C-14 確認在契約內；#38 依 R-38-1～R-38-4，與 R1-38-01、R1-38-02 同一次 correction；不改變 accepted 語義；沒有 escalation。

## 7. 追加裁決：QDA-R2-38-01（轉匯出的 Outcome 類別的 constructor 邊界；2026-11-21）

| 欄位 | 內容 |
| --- | --- |
| 來源 | `docs/governance/records/audit/issue-38-c1-r2.md` 全文（R2 `Verdict: BLOCKING`，SHA-256 `6584bc19e91820243a1ba8b2b62ad03fbe5e4d6d0dbc7aa7aa2d1d1ebd7cc87f`；第 3 節 R2-38-01 只作背景；第 6 節 QDA-R2-38-01）；run record 事件 102～105；`src/moto_copilot/planner/run.py` 的 `__all__`；`planner/types.py` 的 `RefuelUnsupported`、`BreakBlocked`（第 935～962 行，frozen dataclass，`__post_init__` 以固定訊息檢查 `messages`）；`planner/evaluate.py` 的 `PreparationFailed`（第 195～215 行，只接受 U-17 的文字）；`decision-20261121-issue34-qda.md` R-34-PLN6-1；本 record 第 1～6 節 |
| 決定者 | Design Authority（以 `gov-design-authority` 續派；binding 由派工者核對） |

**問題（R2 原文）。** 「RN-1／R-34-PLN6-1 要求 run 轉匯出既有 Outcome 類別時，DD-CON-2 的 constructor 呼叫邊界是否也由 run 承擔？若是，在不得修改 types.py／evaluate.py 且目前 tests 保持 class identity 的條件下，應由哪個 work item 承接；若本票只負責自行定義的類別，請明確記錄轉匯出 constructor 的範圍。」

**裁決：#38 只對它自己定義的類別負責；轉匯出的類別沿用其所屬（已結案）Ticket 建立的錯誤邊界；殘留的部分是記錄在案的已知限制，不在本 run 中修正（CL-PLN-24）。**

1. **範圍。** `run` 轉匯出 `BreakBlocked`、`RefuelUnsupported`（PLN-2，`types.py`）與 `PreparationFailed`（PLN-3，`evaluate.py`），是 R-34-PLN6-1「`run` 是對外入口」的要求；轉匯出是**同一個類別物件**（class identity），不是新的公開介面。DD-CON-2 的 constructor 邊界由**定義該類別的 Ticket** 承擔：PLN-2、PLN-3 各自的 R1、R2 已對這些類別的參數值檢查（固定訊息、不回顯值）作過審查並結案。#38 的責任範圍是 `run.py`、`assemble.py` 中它自己定義的類別與函式（含 `PlanResultInvalid`，即 R2-38-01）。R1 的 required fix 也只指向「本票新公開 class」。
2. **殘留的限制。** 這三個類別在呼叫者**直接**以未知的關鍵字或錯誤的參數數目建構時，會得到 Python 自己的參數綁定 `TypeError`：訊息含呼叫者寫的關鍵字名稱，並保留呼叫者當時正在處理的例外。它們的欄位值檢查是固定訊息、不回顯值；回顯的只是呼叫者程式碼中的關鍵字名稱，不是執行期的資料，而且產品中只有 PLN-2、PLN-3、PLN-6 自己的程式以正確的參數建構它們。這是記錄在案的已知限制，不是 DD-CON-2 對執行期資料的違反。
3. **呼叫者的規則（G-APP 等）。** Outcome 類別只由 `run` 回傳；呼叫者以 `isinstance` 辨認並讀取欄位，**不得自行建構** Outcome 物件（`PlanOutcome`、`PendingRun` 已只能由 `run` 建立）。
4. **之後是否硬化。** 若要讓這三個類別在任何參數綁定錯誤下也只給固定訊息、無例外鏈，必須修改已結案的 `types.py`、`evaluate.py`。依 Bindings 第 4 節，這是「已結案工作之後的單點修正」，屬新的 Lightweight work item，需要 acceptor 的直接指示作為其 Outcome Contract。本 DA 不認為它是完成 OC-1 所必需的，記為 tracked item **TI-PLN-ERR-1**（owner DA；需要時由 acceptor 指示）。本 run 不重開 PLN-2、PLN-3。

**不是 E-DA/D2**：本 DA 先前沒有對轉匯出類別的 constructor 邊界作過決定；R2 明示這是 routing signal，不是 finding。**不需要 acceptor**（TI-PLN-ERR-1 只在 acceptor 想要時才啟動）。**不重開任何已結案的 Ticket。**

**對 #38 的要求（Executor；與 R2-38-01 的修正同一次 correction，之後的 Alternate Review 一併涵蓋）。**

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-38-5 | `run.py` 的模組說明寫明 CL-PLN-24：轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 是 PLN-2、PLN-3 的同一個類別，constructor 的邊界由它們所屬的模組負責；呼叫者不得自行建構 Outcome 物件 | `src/moto_copilot/planner/run.py` |
| R-38-6 | 測試：`run.BreakBlocked is planner.types.BreakBlocked`、`run.RefuelUnsupported is planner.types.RefuelUnsupported`、`run.PreparationFailed is planner.evaluate.PreparationFailed`；`start_plan`／`continue_plan` 回傳的這三種 Outcome 經由產品路徑建構時，錯誤與 `repr` 不含 sentinel（既有案例即可，必要時補一例）。不要求、也不得為這三個類別的直接參數綁定錯誤加測試或包裝 | 本票的測試檔 |
| R-38-7 | worklog：QDA-R2-38-01 的處置引用本節；TI-PLN-ERR-1 記為 tracked | `docs/governance/records/worklog/issue-38.md` |

範圍不變（`planner/run.py`、`planner/assemble.py`、本票測試與 worklog）；`types.py`、`evaluate.py`、`planner/__init__.py` 不改；FM-6 不觸及。

**是否改變 accepted 語義：否。** RN-1 的 Outcome 與 R-34-PLN6-1 都不變；本節只界定 DD-CON-2 的責任範圍並記錄已知限制。本節由本 DA 追加，上文沒有刪除。只讀了「來源」列的檔案；所有 shell 指令都先 `cd … || exit 1`；沒有讀取、列出或檢查 `data/` 或 `.env`，沒有執行任何程式或測試，沒有修改程式或測試；依派工指示在 topic branch 作本機 commit，不 push。

Decision (QDA-R2-38-01): #38 只對自己定義的類別負責 DD-CON-2 的 constructor 邊界；轉匯出的三個 Outcome 類別沿用 PLN-2、PLN-3 的邊界，直接參數綁定時回顯關鍵字名稱是記錄在案的已知限制，呼叫者不得自行建構 Outcome（CL-PLN-24）；硬化需要 acceptor 指示的新 Lightweight work item（TI-PLN-ERR-1）；#38 依 R-38-5～R-38-7；不重開已結案的 Ticket；不改變 accepted 語義；不是 E-DA/D2；不需要 acceptor；沒有 escalation。
