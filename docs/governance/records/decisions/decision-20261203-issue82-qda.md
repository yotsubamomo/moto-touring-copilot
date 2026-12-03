# Decision record — CONF-1（#82）的 DA concern：BE-4 規則在產品中的對照實作、`RiderProfile` 的 `repr`

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue82-qda` |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 351）：CONF-1（Issue #82）R1 之前的 DA 裁決請求 |
| 契約 | OC-1 → SPEC-CONF v1（`derivation-spec-conf.md` §5、§6.0、§6.1、§10、§16）→ Issue #82（CONF-1） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-82.md`（`763b8e9`；第 7 節 D-1、D-4，第 8 節 AC(5) 的列，第 10、11 節）；`app/mtc_app/backend.py` 的匯入與 `profile_summary_from`、`summary_from_store` 的位置（工作樹，ING-3 的版本）；`app/mtc_app/page.py` 的 `render_profile`（第 260～284 行）；`src/moto_copilot/planner/profile.py` 的 `PlaceOption`、`RiderProfile` 的 dataclass 宣告；`derivation-spec-conf.md` DD-CONF-1、DD-CONF-3～DD-CONF-5、§6.1、DD-CONF-15。實作 `19799be` 的程式本身沒有逐行閱讀；Executor 的「275 passed」「38/38 KILLED」「16951 passed」是待 R1 驗證的主張 |
| **結論** | **C-1：(c) derivation 的缺口**（本 DA 在 DD-CONF-4、DD-CONF-5 與 AC(5) 指名只存在於 `app/` 的函式，同時在 DD-CONF-1 禁止 `product` 匯入 `app/`）。採 Executor 的選項 (a)：產品中的對照實作加上逐案比對的測試，**附條件**寫成 CL-CONF-4（附加在新的 §17）；CONF-1 的程式**不需要 correction**，CONF-5 依 CL-CONF-4 (3) 接線。**C-2：(a) 在契約內，不需要修改**；AC(1) 的 `repr` 規則以 CL-CONF-5 釐清為本 Ticket 新增的型別。不改變 accepted 語義；沒有 escalation |

## 1. C-1：BE-4 的規則在 `app/` 與 `product` 各有一份

**問題。** DD-CONF-1：「`product` …不匯入 `experiments`、`app/` 的任何模組」。DD-CONF-4「`profile_summary()` 依 ING-3 的 `summary_from_store`」、DD-CONF-5「`profile_summary_from` 只接受 `curv-tercile-<c1>-<c2>`（R-39-CONF-1）…任何拒絕都使 `pace` 不就緒」、§6.1 AC(5)「數字等於 `profile_summary_from` 直接計算」指名的兩個函式只在 `app/mtc_app/backend.py`。Executor 在 `product/components.py` 寫了同規則的 `pace_summary_from`，以測試（24 種以上的變體）與 `mtc_app.backend.profile_summary_from` 逐案比對（D-1）。

**裁決：(c) derivation 的缺口。** 兩條規則同時成立的做法只有「產品另寫一份」或「把規則移到兩邊都能匯入的套件」。本 DA 寫 DD-CONF-4、DD-CONF-5 時把 BE-4 當成可以直接使用的函式，沒有注意到它在 `app/`；Executor 沒有放寬 DD-CONF-1，而是回報，做法正確。

**選擇 (a)，不選 (b)，理由：**

1. (b) 要修改 `app/mtc_app/backend.py`（ING-3 正在修改的檔，並行規則不允許同時改）與一個 CONF-1 範圍外的套件。`pace/` 屬 FM-6，D-39 不允許修改或新增檔；`history/` 屬 SPEC-ING，改它會使 SPEC-ING 的已審查產物變動。兩者的代價都比對照實作高，而時程（D-38、D-39）沒有空間。
2. 兩份規則的分歧可以由已經存在的比對測試偵測：`tests/test_product_components.py` 的 `test_ac5_the_rules_are_those_of_profile_summary_from` 匯入 `mtc_app.backend` 作為對照（測試匯入 `app/` 不違反 DD-CONF-1，DD-CONF-1 規範的是 `product` 的程式），屬完整 pytest 的一部分；任何一方改變規則而另一方沒有跟著改，pytest gate 就失敗。
3. 讀 `app/mtc_app/page.py` 的 `render_profile`：有保存區時，頁面以 `app/` 自己的 `summary_from_store` 顯示摘要（第 273 行 `_read(store)`），**不**呼叫後端的 `profile_summary()`；只有 `profile_store()` 是 None 時才呼叫 `backend.profile_summary()`（第 265 行）。所以畫面上的摘要只有 BE-4 一個來源；產品的 `pace_summary_from` 只決定 `pace` 是否就緒。CL-CONF-4 (3) 使產品的 `PaceSummary` 不會到達頁面。

**CL-CONF-4（附加在 `derivation-spec-conf.md` §17）：**

1. DD-CONF-4、DD-CONF-5 與 §6.1 AC(5) 中的 `summary_from_store`、`profile_summary_from` 讀作「**與 BE-4 相同的規則**」：`product` 以自己的對照實作（`product.components.pace_summary_from`）套用它，不匯入 `app/`（DD-CONF-1 不變）。
2. **分歧的偵測是常設條件**：比對測試（接受與拒絕的結果、接受時每一個欄位）必須保留在完整 pytest 中；之後修改 BE-4（`app/mtc_app/backend.py` 的 `profile_summary_from`）或 `pace_summary_from` 的任何 work item，都必須讓這個測試照舊通過，不得刪除或放寬它；兩者需要不同的規則時，那是 BE-4 的修訂，屬 DA 的 derivation。
3. **顯示只有一個來源**：CONF-5 的 `ConfiguredBackend.profile_summary()` 在 `profile_store()` 不是 None 時不被頁面使用；在 `profile_store()` 是 None 時（保存區沒有設定或無法開啟）回傳 `None`，**不**回傳產品的 `PaceSummary`。產品的 `Components.profile_summary()` 只供產品內部與測試使用。CONF-5 的 Issue 加一條 AC：「(15) CL-CONF-4 (3)：`ConfiguredBackend.profile_summary()` 在沒有保存區時是 None；有保存區時頁面的摘要等於 `app` 的 `summary_from_store(store)`，`ConfiguredBackend.profile_summary` 的呼叫次數是 0。」
4. `pace` 的就緒仍依 DD-CONF-5：產品的對照實作拒絕的表使 `pace` 不就緒；依第 2 點，同一個表在畫面上也會被 BE-4 拒絕（不會出現「畫面能顯示而不能規劃」或相反的情形）。

**是否需要 correction：不需要。** CONF-1 的實作（D-1）已符合 CL-CONF-4 (1)、(2)；R1 依 CL-CONF-4 核對比對測試的完整性（接受與拒絕的案例都比對、欄位逐一相等）。

## 2. C-2：`RiderProfile` 的 `repr`

**問題。** §6.1 AC(1)：「錯誤訊息與 `repr` 不含路徑、座標、名稱或設定值」。`load_rider_profile` 依 DD-CONF-3 (1) 回傳既有的 `planner.profile.RiderProfile`；它與 `PlaceOption` 是預設 `repr` 的 dataclass，會顯示數值與出發錨點的名稱；`planner/` 不在 CONF-1 的範圍。

**裁決：(a) 在契約內，不需要修改。** AC(1) 的 `repr` 條件指 CONF-1 **新增**的型別與它們的錯誤（`ProfileFileError`、`AnchorsError`、`ConfigError`、`Anchors`、`AppConfig`、`PlannerSetting`、`Components`、`PaceSummary` 等）。`RiderProfile`、`PlaceOption` 是 SPEC-PLN 的 PD-PRO、PD-VOC 型別，它們的 `repr` 屬 SPEC-PLN；DD-CONF-3 指定回傳它，CONF-1 不能也不應修改。產品對它的保護是**不輸出**：§6.0 已禁止 `product` 使用 `logging`、`print`，錯誤訊息不得含設定值；CONF-5 的畫面也不顯示設定值（DD-CONF-2、H-1 第 5 項）。以 CL-CONF-5 寫明，R1 據此核對，不另開 work item 修改 `planner/profile.py`（沒有證據顯示它被輸出到任何地方；改它也會牽動 SPEC-PLN 與 E2 已審查的程式）。

**CL-CONF-5（附加在 §17）：** §6.1 AC(1) 的「錯誤訊息與 `repr`」指 CONF-1 新增的型別與例外。CONF-1 回傳的既有型別（`planner.profile.RiderProfile`、`PlaceOption`、`PlaceVocabulary`、`kb.store.KnowledgeBase`、`history` 與 `sources` 的型別）的 `repr` 依各自的 Spec，不在 AC(1) 的範圍；`product` 的任何程式都不得把它們的 `repr` 或 `str` 放入錯誤訊息、標準輸出、log、session state 或畫面（CONF-1、CONF-5、CONF-6 的 R1 以程式閱讀與既有的輸出掃描核對）。

## 3. 是否改變 accepted 語義；escalation

**不改變。** CL-CONF-4 修補本 DA 在 derivation 中的指名方式，規則（BE-4、R-39-CONF-1）本身不變；CL-CONF-5 是 AC 範圍的釐清（治理 §5.3 第 2 類）。**Escalation：沒有。** E-DA/D1 不成立：(a)、(b) 的後果可以由凍結規則（D-39、FM-6）、並行規則與既有的比對測試裁決；E-DA/D2 不成立：沒有 FA ruling 或 Reviewer finding 推翻本 DA 的先前決定。

## 4. 受影響的 work items

- **CONF-1（#82）**：不需要 correction；R1 的範圍含 CL-CONF-4、CL-CONF-5。
- **CONF-5**：Issue 建立時加入 AC(15)（CL-CONF-4 (3)）與 CL-CONF-5。
- **之後修改 BE-4 的任何 work item**：受 CL-CONF-4 (2) 約束。
- **SPEC-CONF 的 SIA**：核對 CL-CONF-4 (2) 的比對測試仍在、仍通過。

## 5. 執行紀錄

只用 Read、Grep（都指定明確的路徑：`docs/governance/records/worklog/issue-82.md`、`app/`、`src/moto_copilot/planner/profile.py`）讀取上列證據；沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`；沒有執行測試或任何指令；沒有網路或 API 請求；沒有修改實作、測試、worklog 或其他人的檔（ING-3 的 `app/` 檔只讀）；沒有派工 subagent。本 record 與 `derivation-spec-conf.md` §17 由 Orchestrator 核對後 commit。

Decision: #82 C-1 是 derivation 的缺口（DD-CONF-4、DD-CONF-5、AC(5) 指名 `app/` 的函式而 DD-CONF-1 禁止匯入 `app/`）——以 CL-CONF-4 採用產品中的對照實作 `pace_summary_from`，與 BE-4 的逐案比對測試是常設條件、不得刪除或放寬，畫面的摘要只有 BE-4 一個來源（CONF-5 的 `profile_summary()` 在沒有保存區時是 None，新增 AC(15)），不移到 `pace`（FM-6）或 `history`；CONF-1 不需要 correction。C-2 在契約內：AC(1) 的 `repr` 條件只指 CONF-1 新增的型別（CL-CONF-5），既有的 `RiderProfile` 等型別不得被 `product` 輸出；不修改 `planner/`。不改變 accepted 語義；沒有 escalation。
