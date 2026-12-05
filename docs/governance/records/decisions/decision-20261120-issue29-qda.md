# Decision record — Issue #29（CON-2）的兩個 routing signals：QDA-29-01（`stop_reason`）與 QDA-29-02（V-9 與輸入保護的邊界）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-issue29-qda`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），轉交 Issue #29 R1 audit 的兩個 design routing signals |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-CON v1（`derivation-spec-con.md`）、SPEC-PLN v1（`derivation-spec-pln.md`），兩者在 `284e33b` 起草 |
| 讀過的證據 | `docs/governance/records/audit/issue-29-c1-r1.md` 全文（受審 subject `854707a`，`Verdict: BLOCKING`；routing signals 在其第 6 節 C-1、C-2 列，派工內容稱第 5 節）；`docs/governance/records/worklog/issue-29.md` 第 5 節 D-16、D-19 與第 8 節 C-1～C-8；`src/moto_copilot/plan/validate.py` 的 `_DECIMAL`、`_PAIR_SEPARATORS`、`_DRIVE`、`_coordinate_pairs`、`_privacy_problems`、`_v9`、`_v10`、`_v13`；`plan/schema.py` 的 RouteSummary 欄位；`plan/__init__.py` 的匯出；SPEC-001 4.3、4.4、4.9、4.12、7.4、7.8；DESIGN §8 第 16～21 行、§9.2 `planner` 列；`derivation-spec-con.md` V-2、V-9、V-13、SC-6；`derivation-spec-pln.md` GD-1～GD-4、UN-2、EV-1、EV-4、EV-8、RP-1、LM-6、AS-7、RN-1 |
| **結論** | **QDA-29-01**：非 `route_error`、而且評估完成的結果，最後一輪的 `stop_reason` **必填**，並且必須與 `result_kind` 一致；`evaluation_failed` 的每一輪都是 `null`，不新增值；`evaluation_failed` 也必須有第 0 輪。**QDA-29-02**：規則放在**輸入端**：PLN-1 新增 GD-5，擋下含 GPX 檔名或檔案路徑寫法的行程描述；V-9 不放寬，保留為最後的守門；三個判斷式只實作一次，放在 `plan`，由 V-9、GD 與 LM-6 共用（C-4）。C-5、C-6 都在契約內。不改變 accepted 語義；沒有 escalation |

## 1. 問題

1. **QDA-29-01（C-1）。** SPEC-001 4.9 的 `stop_reason`「只有最後一輪有值」是「只有最後一輪可以有值」還是「最後一輪必須有值」？`evaluation_failed` 時四個值都不適用，應該怎麼寫？評估在第一個候選之前就失敗的 `evaluation_failed` 需不需要第 0 輪（C-3）？
2. **QDA-29-02（C-2；H-2 的邊界）。** V-9 掃描結果中的每一個字串，包括回顯的騎士原文（`adopted_conditions.free_text`、ConflictNotice、追問的原文）；GD-1～GD-3 不擋 `.gpx` 與以路徑開頭的寫法。依 AS-7，一個通過輸入保護的行程描述會讓整份結果拋出 `PlanResultInvalid`。規則應該放在哪裡？GD-3 的座標判斷在 `plan` 與 `planner` 各寫一份（C-4）要怎麼處理？
3. C-5、C-6 是否在契約內。

## 2. 裁決

### 2.1 QDA-29-01：`stop_reason`

**依據。** `stop_reason` 的四個值都是**重新規劃迴圈的結束原因**（4.9；DESIGN §8 第 17、19 行；SPEC-PLN RP-1）。迴圈在評估完成時一定以其中一個原因結束：有可用候選（`found`）、已重新規劃兩次（`max_replans`）、提案不合格或 Planner 失敗（`no_valid_change`）、沒有實質差異（`not_materially_different`）。所以評估完成的結果，最後一輪沒有值就表示結果的紀錄不完整；寫成「可以沒有」會讓一個漏寫的產生者通過檢查（fail open）。`evaluation_failed` 的迴圈不是因為這四個原因之一結束，而是評估本身中止；它的原因已由 `evaluation.failure` 記錄（4.4）。新增第五個值會改變 4.9 的列舉，而且重複 `failure` 的內容；寫成 `null` 是如實的（「沒有重新規劃的結束原因」）。

**裁決（CL-CON-1）。**

| `result_kind` | 最後一輪的 `stop_reason` | 其他輪 |
| --- | --- | --- |
| `plan`、`output_validation_error` | 必須是 `found` | `null` |
| `infeasible` | 必須是 `max_replans`、`no_valid_change`、`not_materially_different` 之一；`max_replans` ⇔ `replan_rounds` 有 3 筆；另外兩個值 ⇒ 1 或 2 筆（第 3 輪評估之後不再呼叫 REPLAN，RP-1） | `null` |
| `evaluation_failed` | `null` | `null` |
| `route_error` | 沒有任何一輪（V-2） | — |

另外：`found` ⇔ 最後一輪至少有一個 `plan_status` 不是 `INFEASIBLE` 的候選（與 V-12 一致）。

**第 0 輪（C-3）。** 維持 SC-6／V-2 的字面：非 `route_error` 的結果都有 1～3 筆 `replan_rounds`，`evaluation_failed` 也一樣。評估在第一個候選之前中止時，第 0 輪的 `candidates_evaluated = 0`、`best_status = NO_CANDIDATES`（VAL ST-5）、`changes` 空、`change_summary` 與 `stop_reason` 是 `null`。`evaluation.candidates_total` 一律是 EV-5 的出發時間數（每一輪相同），`candidates_evaluated` 是最後一輪完整評估的數量。

**一個由此看出的缺口（CL-PLN-2）。** EV-1 的路線目錄建立失敗時沒有路線目錄，RouteSummary 的 `turnaround_checkpoint_id`（來回行程必填，V-10）無從填寫，所以不可能產生合格的 `evaluation_failed`；依 AS-7 只會拋出 `PlanResultInvalid`。裁決：路線目錄建立失敗不產生 PlanResult，改以新的 Outcome `PreparationFailed` 回報，訊息用 5.5「評估失敗」的文字（U-17，已確認，不新增文字）。單向與來回一律如此（不讓結果的種類隨行程型態不同）。路線目錄建立之後的失敗（EV-3 守門、EV-4 涵蓋比例、EV-8 候選）照 EV-8 產生 `evaluation_failed`，附第 0 輪。

### 2.2 QDA-29-02：V-9 與輸入保護的邊界

**依據。** 行程描述會送給語言模型（SPEC-001 §2）；DESIGN §9.2 `planner` 列已經規定不送「GPX 的路徑與檔名」；SPEC-001 §2「隱私」列說明路徑可能含使用者名稱、檔名可能含日期。現在的設計中，同一段含 `ride.gpx` 的描述會通過 GD，接著被 LM-6 擋在送出之前（`privacy_block` → `PlannerUnavailable`，騎士看到「系統目前無法處理」），即使 LM-6 沒有擋，結果也會被 V-9 拒絕。三個守門對同一個輸入給出三種結果，而騎士得到的訊息都不能說明原因。

三個選項：

| 選項 | 後果 | 判定 |
| --- | --- | --- |
| A. 放寬 V-9，不掃描回顯的騎士原文 | V-9 無法分辨字串的來源；放寬要嘛整個欄位不掃（含 Planner 引文），要嘛靠白名單，兩者都削弱 S10 的守門；而且 LM-6 仍會擋，問題沒有解決 | 不採用（fail open） |
| B. 維持現狀，接受 `PlanResultInvalid` | 騎士只看到失敗；與 DESIGN §9.2 的「不送」重複由下游擋，訊息錯誤 | 不採用 |
| **C. 在輸入端擋下（GD-5），V-9 與 LM-6 不變，保留為後備** | 騎士在送出前得到說明原因的固定訊息；不送給語言模型；回顯的原文不可能觸發 V-9 的檔名與路徑規則；V-9 的範圍不變 | **採用** |

GD-5 是 DESIGN §9.2 已接受限制的輸入端實作，與 7.12 第 1、3、6 項的機制相同；它不改 U-1 對門牌樣式的收窄（公路寫法不受影響），只增加一類擋下的寫法。屬治理 §5.3 第 2 類，acceptor 只供知悉。

**GD-5 的範圍。** V-9 的路徑規則只看字串的開頭。Planner 引用的原文（UN-2）是行程描述的子字串，所以子字串可能以描述中間的 `/` 開頭。因此 GD-5 對路徑以「詞」為單位判斷（以空白分開的每一段），並在 UN-2 補一條：引文本身不得有 V-9 的任何問題，否則 Planner 的輸出不合格。殘餘情形（Planner 從「a/b」的中間開始引用）會成為 `invalid_output`，是 fail closed。

**C-4：一份實作。** `plan` 是最下層，`planner` 可以匯入它（DD-PLN-3），`plan` 不能匯入 `planner`（DD-CON-1）。所以三個判斷式放在 `plan`，公開為函式，V-9、GD-3、GD-5 與 LM-6 都呼叫同一份。語義維持 #29 現在的實作（D-16），不改變 V-9 的結果。

### 2.3 C-5、C-6

- **C-5：在契約內**（同意 reviewer）。D-7、D-8、D-10、D-12、D-15、D-17、D-18、D-19 的檢查都可以回到 SC-2 所引用的欄位表與 4.3、4.5、4.9、4.12、7.3；不需要改寫或撤回。
- **C-6：在契約內**（同意 reviewer）。列出的不變條件不是 CON-2 的 V-\*（CL-CON-1 只把 `stop_reason` 的一致性加入 V-13），SIA 不得記為 CON-2 已涵蓋。它們是產生結果的程式的責任，由本 record 的 R-29-PLN6-2 指定給 PLN-6 以測試證明；V-\* 不增加。

## 3. 必要的 deltas

### 3.1 #29（CON-2）的 targeted correction（與 R1-29-01～03 的修正一起進行）

| ID | Delta | 涉及的檔 |
| --- | --- | --- |
| R-29-1 | **V-13 依 CL-CON-1**：(a) `plan`、`output_validation_error` 的最後一輪 `stop_reason` 必須是 `found`；(b) `infeasible` 的最後一輪必須是 `max_replans`、`no_valid_change`、`not_materially_different` 之一，`max_replans` 若且唯若 3 輪，另外兩個值只在 1 或 2 輪；(c) `evaluation_failed` 的每一輪都是 `null`；(d) `found` 時最後一輪至少有一個不是 `INFEASIBLE` 的候選。既有的「最後一輪以外是 `null`」保留。訊息帶 `V-13`、不回顯值。每一條 (a)～(d) 至少一個違反與一個合格案例；更新 worklog D-19 與 C-1 的處置 | `plan/validate.py`、`tests/test_plan_con2.py` |
| R-29-2 | **公開三個判斷式**（行為不變）：`has_coordinate_pair(text) -> bool`（現在的 `_coordinate_pairs` 的語義，函式內先做 NFKC）、`has_gpx_name(text) -> bool`（NFKC 後 `casefold` 含 `.gpx`）、`starts_like_path(text) -> bool`（NFKC、去掉開頭空白後符合 `[A-Za-z]:\\` 或以 `/`、`\` 開頭）。V-9 的 `_privacy_problems` 改為呼叫這三個函式，回傳的問題名稱與順序不變；在 `plan/__init__.py` 匯出。測試：三個函式各自的正反例（含全形）；以既有 V-9 測試證明行為沒有改變 | `plan/validate.py`、`plan/__init__.py`、`tests/test_plan_con2.py` |
| R-29-3 | **新增固定文字 `TX_GUARD_FILE`**（GD-5 的訊息；本 record 第 2.2 節）：「行程描述中有看起來像檔案名稱或檔案路徑的內容，系統沒有送出這段文字。請刪除這段內容後重新規劃；目標路線 GPX 請另外以檔案提供。」只在 `plan/texts.py` 增加這一個常數，不修改既有常數；測試逐字核對並符合 E-7 的禁用詞掃描 | `plan/texts.py`（本 record 授權 #29 的修正觸及這一個檔，只增加）、`tests/test_plan_con2.py` |

#29 的修正不需要也不得改變 V-9 的範圍、Schema 或其他 V-\*。CON-1（#28）的既有測試不得修改。

### 3.2 之後的 Tickets（R-\*）

| ID | Ticket | Requirement |
| --- | --- | --- |
| R-29-PLN1-1 | PLN-1 | **GD-5**：行程描述（NFKC 後）`has_gpx_name` 成立，或以 Unicode 空白分開的任何一段 `starts_like_path` 成立時擋下，代碼 `free_text_has_file_name`，訊息 `TX_GUARD_FILE`；不送出、不保存原文（同 GD-4）。GD-3 必須呼叫 `plan.has_coordinate_pair`，`planner/guard.py` 不另寫座標對的判斷；`has_high_precision_decimal` 仍在 `guard.py`。AC：「ride.gpx」「RIDE.GPX」「/home/x」「去程 /tmp/a 休息」「C:\Users\x」擋下；「台 9 線」「國道 3 號」「11/28 出發」「去/回」不擋下；與 V-9 一致：每一個通過 GD-1～GD-5 的行程描述，原樣放進合成的 PlanResult 的 `adopted_conditions.free_text` 時 V-9 沒有違反（以 FM-2、GD 的全部合格案例證明） |
| R-29-PLN2-1 | PLN-2 | **UN-2a**：每一個引文（`source_text`、`free_text_value`、`route_text`、`unresolved_names`、`refuel_requests` 的項目）除了是原文的子字串之外，`has_coordinate_pair`、`has_gpx_name`、`starts_like_path` 都必須不成立；否則 Planner 的輸出不合格（`invalid_output`）。AC：從「a/b」中間引用「/b」→ `invalid_output` |
| R-29-PLN3-1 | PLN-3 | **CL-PLN-2**：EV-1 的路線目錄建立失敗回報為 `PreparationFailed`（交給 PLN-6 的 Outcome），不是 `evaluation_failed`。EV-3、EV-4、EV-8 的失敗產生 `evaluation_failed`，附第 0 輪（第 2.1 節）；`candidates_total` 是 EV-5 的出發時間數；每一輪 `candidates_evaluated` 等於 `candidates` 中該輪的候選數；`stop_reason` 全部 `null` |
| R-29-PLN4-1 | PLN-4 | RP-1 寫入的 `stop_reason` 符合 CL-CON-1 的表；AC：四種結束原因與 `evaluation_failed` 各一例，結果通過 R-29-1 之後的 V-13 |
| R-29-PLN5-1 | PLN-5 | LM-6 的座標對、`.gpx` 與路徑檢查呼叫 `plan.has_coordinate_pair`、`has_gpx_name`、`starts_like_path`（另加 `guard.has_high_precision_decimal` 與禁止的鍵），不另寫一份 |
| R-29-PLN6-1 | PLN-6 | RN-1 的 `Outcome` 增加 `PreparationFailed(message)`，`message` 是 5.5「評估失敗」的文字；整合測試以合成的不合格加油站輸入使 `build_catalog` 失敗，得到 `PreparationFailed`，沒有 PlanResult、沒有 `PlanResultInvalid`；`evaluation_failed`（評估在第一個候選中止）的結果通過 V-2、V-13 |
| R-29-PLN6-2 | PLN-6 | **C-6 的產生者不變條件**以整合測試證明（不是 V-\*）：`representative.plan_id` 是最後一輪的候選；`fail_counts` 等於最後一輪候選的 FAIL 數；每一輪的 `best_status`、`candidates_evaluated` 與 `candidates` 一致；`route_error` 的 `message`／`actions` 與 5.5 逐字相同（S14）；`route.trip_type` 等於 `route_request.trip_type`；`RS-` 路線的十六進位與 `snapshot_id` 相同；`fuel_plan.checkpoints` 第一個是 `start`、最後一個是 `end` |

## 4. 是否改變 accepted 語義；boundary；escalation

**否。**
- CL-CON-1 只把 4.9「只有最後一輪有值」寫定為可檢查的形式，四個值的意義與列舉不變；`evaluation_failed` 的 `null` 不新增值。第 0 輪是 SC-6 的字面。
- CL-PLN-2 是本 DA 自己的 SPEC-PLN EV-1 的修正（PLN Tickets 尚未開始）；它使用已確認的 U-17 文字，不新增 `result_kind`，不改變「評估沒有完成時不提供建議的出發時間」的語義。
- GD-5 實作 DESIGN §9.2 已接受的「不送 GPX 的路徑與檔名」，不放寬任何守門，不改 U-1；`TX_GUARD_FILE` 是固定模板的文字（acceptor 只供知悉）。
- V-9 的範圍不變；沒有豁免 audit；高風險類別不變（CON-2：H-2、H-3、H-4；PLN-1：H-2、H-3、H-4）。

**Boundary：在 OC-1 boundary 內。** **Escalation：沒有。** E-DA/D1：QDA-29-01 的兩種讀法後果不同，但 fail-closed 原則與 4.4 的 `failure` 欄位足以裁決；QDA-29-02 的三個選項由 DESIGN §9.2 與 V-9 不能分辨來源的事實裁決。E-DA/D2：本 DA 的先前決定（V-13、V-9、GD）沒有被 FA ruling 推翻；reviewer 的 C-1、C-2 是 routing signals，不是對 DA 決定的爭議性 finding，本 record 採取的方向也沒有否定先前的決定，只補足它們。

## 5. 受影響的 work items 與 evidence

- **#29**：R-29-1～R-29-3 與 R1-29-01～03 一起作 targeted correction，之後 R2。
- **#28（CON-1）**：已結案，不重開；R-29-3 只在 `texts.py` 增加一個常數，由 #29 的修正進行，CON-1 的既有測試不變。
- **PLN-1～PLN-6**：Issue 建立時，內文附上本 record 與對應的 R-\*（或引用 `derivation-spec-pln.md` 第 13 節）。
- **SPEC-CON、SPEC-PLN 的 SIA**：核對 CL-CON-1、CL-PLN-1、CL-PLN-2 與本 record 的 R-\*。

## 6. 執行紀錄

讀過本 record 檔首「讀過的證據」所列檔案與段落；執行 `git log --oneline -6`（HEAD `60597ee`）、`git status --short`、限定在 `src/moto_copilot/plan/` 與 `docs/governance/records/` 的搜尋。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何腳本或測試，沒有網路或 API 請求，沒有修改程式；沒有派工任何 subagent。本 record 與兩份 derivation record 的追加段落由本 DA 在 topic branch 作本機 commit（SA-1），不 push。

Decision: QDA-29-01 — 評估完成的結果最後一輪 `stop_reason` 必填並與 `result_kind` 一致；`evaluation_failed` 全部 `null`、必須有第 0 輪；路線目錄建立失敗改為 `PreparationFailed`（CL-CON-1、CL-PLN-2）。QDA-29-02 — 在輸入端以 GD-5 擋下 GPX 檔名與檔案路徑，V-9 不放寬；三個判斷式在 `plan` 公開並共用（CL-PLN-1）。#29 的修正：R-29-1～R-29-3。不改變 accepted 語義；沒有 escalation。

## 7. 追加裁決：QDA-29-03（2026-11-20；#29 R2 的 routing signal C-9）

| 欄位 | 內容 |
| --- | --- |
| 來源 | `docs/governance/records/audit/issue-29-c1-r2.md` 第 3 節「QDA-29-03」（R2 `Verdict: PASS`，commit `e5c55c7`）；`worklog/issue-29.md` C-9（第 401 行）與第 347、505 行；correction commit `5341fad` 中 `tests/test_plan_con1.py` 的 diff（`TEXT_CONSTANT_NAMES` 增加一行 `"TX_GUARD_FILE"`，第 511 行；第 529 行的集合相等檢查不變）；`src/moto_copilot/plan/texts.py` 第 89 行 |
| 決定者 | Design Authority（以 `gov-design-authority` 續派；binding 由派工者核對） |

**問題。** R-29-3（新增 `TX_GUARD_FILE`）的授權是否涵蓋 `tests/test_plan_con1.py` 中 exact-set 期待值的這一行同步？本 record 第 3.1 節末句「CON-1（#28）的既有測試不得修改」與第 5 節「CON-1 的既有測試不變」是否只限於測試邏輯與既有文字的驗證不變？

**裁決：涵蓋；不需要再改產物。**

1. **第 3.1 節末句與第 5 節的意思**（clarification，CL-QDA-29-03）：CON-1 的既有測試不得**放寬、刪除或改變其邏輯**，既有常數的逐字驗證與它們的期待值不得改變，也不得以排除或跳過的方式讓新常數避開檢查。它**不禁止**為 R-29-3 新增的常數，在列舉 `plan.texts` 全部公開常數的 exact-set 期待值中加入該常數的名稱：那是 R-29-3 的必然結果。`test_texts_module_has_no_text_constant_that_is_not_checked_above` 的用意是「每一個公開文字常數都有對照來源的檢查」；不加這一行，R-29-3 就無法在不弱化這個守門的前提下完成，因為唯一的替代做法是放寬集合相等，或把新常數排除在檢查之外，兩者都正是那句話要禁止的。
2. **與產物核對。** `5341fad` 對 `tests/test_plan_con1.py` 的 diff 只有一行新增的集合元素。R2 reviewer 以 AST 確認移除這一個元素之後，檔案與 BASE `9370ce0` 完全相同；第 529 行的集合相等檢查保留；`TX_GUARD_FILE` 的逐字核對在 `tests/test_plan_con2.py`。這符合第 1 點：既有測試的邏輯、既有常數的驗證與檢查的強度都沒有改變。所以產物**不需要**修改，C-9 依本節結案。
3. **R-29-3 的「涉及的檔」一欄**沒有列出 `tests/test_plan_con1.py`，那是本 DA 的漏列，不是 Executor 越權。本節把它補為：R-29-3 涉及 `plan/texts.py`（只增加）、`tests/test_plan_con2.py`（逐字核對），以及 `tests/test_plan_con1.py`（**只**在 `TEXT_CONSTANT_NAMES` 加入 `"TX_GUARD_FILE"`）。上文原有的文字不刪除，以本節為準。
4. **之後的同類情形。** 之後任何經 DA 授權而在 `plan/texts.py` 新增公開常數的 Ticket，同樣只能在 `TEXT_CONSTANT_NAMES` 加入新名稱，並在該 Ticket 的測試中逐字核對新常數；不得修改這個集合中已有的名稱、其他斷言或檢查方式。

**是否改變 accepted 語義：否。** 這是本 DA 自己的 decision record 的措辭澄清與範圍欄的補漏（治理 §5.3 第 2 類）；R-29-3 的內容、CON-1 的 AC 與任何守門的強度都不變。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（E-DA/D1：只有一種讀法能同時滿足 R-29-3 與 CON-1 守門的用意；E-DA/D2：沒有 FA ruling 或 finding 爭議本 DA 的先前決定，R2 reviewer 只要求確認）。

**受影響的 work items。** #29：C-9 的 DA 確認自本節起成立；ticket completion 依 orch-default §7 核對 P6 時引用本節。沒有需要 Executor 進行的修改，也沒有新的 audit round。本節由本 DA 追加，沒有刪除或改寫上文；依派工指示不由本 DA commit。本 DA 只讀了「來源」列的檔案與 commit，沒有讀取 `data/`、`.env`，沒有執行任何程式。

Decision (QDA-29-03): R-29-3 的授權涵蓋在 `TEXT_CONSTANT_NAMES` 加入 `"TX_GUARD_FILE"` 這一行；「CON-1 的既有測試不得修改」指不放寬、不改邏輯、不改既有期待值，不禁止為新常數同步 exact-set 期待值；產物不需要再改；不改變 accepted 語義；沒有 escalation。
