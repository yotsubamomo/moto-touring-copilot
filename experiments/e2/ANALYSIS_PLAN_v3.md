# E2 分析計畫 `E2-AP-v3`

- `plan_id: E2-AP-v3`
- 寫定日期：2026-11-28（本檔加入 commit 的日期；AP2-10）
- **正式執行開始之後不改。** 題庫凍結之前若必須修改，只能發布新版本並由 Design Authority 以 decision record 寫明理由（AP2-10）。
- 依據的 Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit `22daf32`）的第 4.4 節（凍結條件）、第 5 節（DA 決定）、第 14 節（clarifications CL-E2-2～CL-E2-25）與追加於第 14 節的第 6.8 節（Ticket E2-8）、第 6.9 節（Ticket E2-10）；另轉寫第 4.1 節的知識庫一列、第 6.0 節的 E-7，以及 `DESIGN.md` §6.3 中 CR-01 的三項與 Pilot 的一項。
- 本版本的依據：CL-E2-25（SPEC-E2 第 14 節）。它裁決 SPEC-E2 的 Spec Integration Audit `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md` 的 finding SIA-E2-01。
- 依據的 decision record：`docs/governance/records/decisions/decision-20261127-e2-aq-answers-qda.md`（CL-E2-15 與 E2-8 的定義）。acceptor 的決定 D-6、D-7、D-9 在 `docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`。其他 clarification 的完整裁決在同一資料夾：`decision-20261127-e2-number-consistency-qda.md`（CL-E2-2）、`decision-20261127-e2-obs-nc-qda.md`（CL-E2-3～CL-E2-5）、`decision-20261127-issue48-qda.md`（CL-E2-6～CL-E2-8）、`decision-20261127-issue50-qda.md`（CL-E2-9、CL-E2-10）、`decision-20261127-issue50-rs-qda.md`（CL-E2-11）、`decision-20261127-issue49-qda.md`（CL-E2-12～CL-E2-14）；CL-E2-16～CL-E2-25 只在 SPEC-E2 第 14 節；CL-E2-24 所依據的觀察在 `docs/governance/records/decisions/decision-20261128-w-pln-live.md` 第 12 節。
- 所屬 Outcome Contract：OC-1（`docs/governance/records/outcome-contract.md`）。Ticket：E2-10（GitHub Issue #59）。
- 與 `E2-AP-v2` 的關係：本檔是 AP2-10 所說的新版本，新檔 `experiments/e2/ANALYSIS_PLAN_v3.md`（CL-E2-25 (1)）；本檔取代 `E2-AP-v2` 成為第一階段凍結的計畫（CL-E2-25 (2)，本檔第 4 節 AP2-10）。`experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`）與 `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`）保留、位元不變，不因本檔改變。
- 範圍：只有 E2。E1 Lite 的分析計畫是 `experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`），不在本檔，也不因本檔改變。

## 0. 讀法與待決的事項

本檔是上列來源的轉寫，沒有新增或修改計畫的內容。轉寫的原文都寫成清單項目「- **ID**（來源）：原文」或表格的列；冒號之後的原文與表格的儲存格，與來源逐字相同（含粗體、括號、反引號與標點）。

**轉寫時只作下列處理（封閉清單）：**

1. **標記與位置**：每一段原文獨立成一個清單項目，前面加上 ID 與來源；原文放在它所屬的主題之下。表格的列轉寫成清單項目時，只取內容的那一欄：SPEC-E2 第 5 節的表取「決定」欄，第 14 節的表取「Clarification」欄（不轉寫「對象」欄），acceptor 決定紀錄的表取「acceptor 的回答」欄。來源是清單項目或引用區塊時，原文是「- 」或「> 」之後的文字。
2. **只取一項**：一個 clarification 只有一部分與某個主題有關時，以「CL-E2-<n> (<項>)」標記，原文是該項的全文，自項號起到下一個項號之前。只取一項的是 CL-E2-2、CL-E2-10、CL-E2-15、CL-E2-16、CL-E2-17、CL-E2-25；其他 clarification 都轉寫全文。
3. **表格的欄**：SPEC-E2 第 4.4 節的表只轉寫「條件」與「本 Spec 能否以合成資料完成」兩欄（本檔第 7 節）；不轉寫「狀態／缺什麼」與「Required authority」兩欄，因為 CL-E2-15 (3) 的改讀與 acceptor 的決定已改變它們，而 `decision-20261127-e2-aq-answers-qda.md` 寫明「本條不重寫」。第 4.1 節「知識庫」一列與它的表頭照原樣轉寫成表格（本檔第 6 節）。
4. **不轉寫的原文**：AP2-4 的原文（CL-E2-2 第 (7) 項寫明它不再適用；本檔以 CL-E2-2 第 (1)～(6) 項與 NC-1～NC-7 代替，本檔第 4 節 AP2-4）；CL-E2-2 第 (7) 項（AP2-4 原文的取代與其他 Ticket 的 AC）；CL-E2-15 第 (4) 項（AQ-E2-4 的提問與它不回覆時的預設，已由 D-9 回答，CL-E2-16 取代該預設）；SPEC-E2 第 10 節的 AQ-E2-3 原文（CL-E2-17 (4) 寫明以它的原文取代）；CL-E2-25 第 (1) 項（它含 `plan_id` 的宣告標記，而 EM-4 要求計畫中恰有一個，`experiments/e2/manifest.py` 的 `declared_plan_id` 在多於一個時不接受本檔；它的內容由檔首「與 `E2-AP-v2` 的關係」一項重述）。
5. **本檔自己的文字**只有：檔首、標題、本節（含下面的表）、各節與各表之前說明來源的句子、AP2-3 與 AP2-7 之後指向其他段落的一句、AP2-9 的 RT-D1 之後的兩句、第 6 節 CR-01 三項之後與知識庫一列之後的一句、第 7 節開頭的兩句、第 7 節改讀表之後的三句。它們只指出來源與其他段落的位置，或重述所指段落的內容；不新增任何條件、數值或判定。

**讀法。**

- SPEC-E2 第 14 節的 clarification 與第 5 節的原文衝突時，以 clarification 為準；後寫定的 clarification 與先寫定的衝突時，以後寫定的為準（第 14 節各段的前言：「與本段衝突時以本段為準」）。CL-E2-16 的前言另寫明「它取代 CL-E2-15 (2)、(4) 對 AQ-E2-4 的 fail-closed 預設」。本檔把 clarification 放在它所修改的原文之後，不把兩者合併改寫。
- 原文中的「第 N 節」指 SPEC-E2 的章節；沒有寫出文件名的「§6.3」「§9.1」「§9.7」等指 `DESIGN.md` 的章節。轉寫自 `decision-20261127-e2-aq-answers-qda.md` 第 2 節的文字中，「(2)」「(4)」指該 record 第 2 節的第 (2)、(4) 項（CL-E2-15 (2)、(4) 的完整內容；(4) 已由 D-9 回答，本檔不轉寫），「F-3」「F-6」指該 record 第 1 節的事實，「上段」指同一項的前一段。
- 原文中描述現況的句子（例如 AP2-8 的「那個上限沒有核准」、第 4.1 節「知識庫」一列的「沒有」），是該段寫定時的狀態；之後的狀態以 decision records 與 run record 為準，本檔不改寫原文。AP2-8 的「那個上限沒有核准」由緊接在 AP2-8 之後的 CL-E2-18 取代（CL-E2-18 (1)、(4)）；CL-E2-16 (5) 的第一句與它對 G2-17 的改讀由緊接在它之後的 CL-E2-17 (1)～(3) 更正。
- EA-3 的最後一句由緊接在 EA-3 之後的 CL-E2-21、CL-E2-23、CL-E2-24 改讀（本檔第 2 節）：A3 的 `RefuelUnsupported`、`BreakBlocked`（CL-E2-21 (1)、(2)）與代碼是 `not_in_gazetteer` 的 `route_error`（CL-E2-24 (2)）記為 `no_answer`、`no_answer_kind = invalid_output`，執行不停止；`catalog_version` 不符、而以凍結的輸入加上 A3 的路線名稱重建後相同的答案照常記錄，執行不停止（CL-E2-23 (2)）。
- 本檔第 7 節改讀表中 G2-1 一列的「E2-1～E2-8 結案」由改讀表之後的 CL-E2-25 (4) 改讀為 E2-1～E2-10 結案；G2-2 一列的 `E2-AP-v2`、CL-E2-15 (2) 的「分析計畫」與 CL-E2-15 (5) 的「第二階段的清單指向 v2」依 CL-E2-25 (2) 讀作 `E2-AP-v3`（本檔第 4 節 AP2-10）。
- 文中的 DD-E2-\*、EA-\*、BK-\*、OR-\*、OF-\*、EM-\*、GR-\*、RN-\*、AP2-\*、G2-\*、W-E2-\*、CL-E2-\* 是 SPEC-E2 的 ID；NC-\*、NC-D\* 是 CL-E2-2 的 ID；D-A3-1、VP-D1、RT-D1 是 CL-E2-3、CL-E2-5、CL-E2-15 的揭露；D-6、D-7、D-9 是 acceptor 的決定；SIA-E2-01 是檔首所列 Spec Integration Audit 的 finding。

**待決事項的現況。**

| # | 事項 | 現況 | 依據 |
| --- | --- | --- | --- |
| AQ-E2-1 | 真實行程題怎麼處理 | **已決定：(A)**。acceptor 的回答原文見下（D-6） | `decision-20261127-acceptor-authorizations.md` 的 D-6；CL-E2-15 (1) |
| AQ-E2-2 | 12/5 的 E2 凍結無法達成時的處理 | **已決定：(B)**。acceptor 的回答原文見下（D-7） | 同一 record 的 D-7；CL-E2-15 (2)、(3) |
| AQ-E2-3 | 第二階段凍結時知識庫（G-KB）與 A2 的知識庫工具還沒有完成並經審查時的處理 | **待 acceptor**，只在知識庫於第二階段之前沒有完成時才需要回答（CL-E2-17 (3)）。提問的原文見下（CL-E2-17 (4)） | CL-E2-17 (2)～(4) |
| AQ-E2-4 | D-7 的「相關工作」是否包含 12/5 之後完成的產品程式 | **已決定：包含**。acceptor 的回答原文見下（D-9） | 同一 record 第 3 節的 D-9；CL-E2-16 |
| Q-E2-NC | 數字一致率的分子與分母的範圍 | **已裁決：CL-E2-2** | `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md`；本檔第 4 節 AP2-4 |

- **D-6 的回答**（`decision-20261127-acceptor-authorizations.md` 第 1 節）：「(A) 不出真實行程題 (Recommended)」
- **D-7 的回答**（`decision-20261127-acceptor-authorizations.md` 第 1 節）：「(B) 12/5 先凍結程式 (Recommended)」：12/5 只凍結 E2 的程式、提示與設定；題庫與資料快照在相關工作完成後再凍結（約 12/9），正式 E2 壓縮到 12/10–12/12
- **D-9 的回答**（`decision-20261127-acceptor-authorizations.md` 第 3 節）：「包含，可在 12/9 前完成 (Recommended)」：這些產品程式可以在 12/5 之後、第二階段凍結（約 12/9）之前完成；E2 的提示與設定仍在 12/5 凍結不改
- **CL-E2-17 (4)**（SPEC-E2 第 14 節）：(4) **AQ-E2-3 的原文（轉達用，取代第 10 節的原文）**：「第二階段凍結（約 12/9）時，知識庫（G-KB）與 A2 的知識庫工具若還沒有完成並經審查，要 (A) 在沒有知識庫的情況下凍結並在報告揭露（A2 沒有知識庫工具，A3 的說明沒有出處；`DESIGN.md` §6.3 寫 A2「可呼叫工具與知識庫」），還是 (B) 等知識庫完成才進行第二階段凍結（正式 E2 的 12/10–12/12 可能延後）？規則 3 與天氣工具（W-VAL-R3、W-CON-WX）沒有這個選項：沒有它們 A3 不能執行。」

## 1. 範圍與分期（DD-E2-1～DD-E2-3）

SPEC-E2 第 5.1 節的原文，與修改它們的 CL-E2-2 (8)、CL-E2-15 (1)。

- **DD-E2-1**（SPEC-E2 第 5.1 節）：**v1 的範圍**：模擬情境題（凍結的路線快照）、時間不變題的規則 3 Oracle、方案 A／B 的敏感度分析、E2 凍結清單與凍結腳本、三組的執行與 Runner、分析計畫。不在 v1：時間相依的 Oracle（DD-E2-2）、真實行程題（DD-E2-3）、數字一致率的數字抽取（Q-E2-NC）。題庫的實際內容與真實凍結是第 4.4 節的 W-E2-\*
- **CL-E2-2 (8)**（SPEC-E2 第 14 節）：(8) DD-E2-1、第 2 節、第 8.2、8.3 節中的「數字一致率的數字抽取（Q-E2-NC）」「數字一致率（Q-E2-NC）」，讀作「說明文字中的數字，以及出發與抵達時間的數值對照（不做）」；本條定義的指標屬於本 Spec，由 E2-4、E2-5 涵蓋，SIA 照常審，但不得把說明文字或抵達時間的數值記為已涵蓋。EA-1（含「`explanation`，評分不讀」）、EA-2、EA-3、BK-\*、OR-\*、EM-\*、GR-\*、RN-\* 不變
- **DD-E2-2**（SPEC-E2 第 5.1 節）：**時間相依的 Oracle 不實作**（first-run derivation 把這項取捨交給 DA）。依據：它要依 SPEC-001 4.8 與 7.13（草案）把抵達時段對到預報時段，而預報時段的欄位是 SB-4，OC-1 §5 明列為未 implementation-ready；它的輸入也需要真實的氣象署回應。這不是 E-DA/D1：選項之一沒有 implementation readiness，`DESIGN.md` §6.3 已寫定沒有實作時的處理。依該處理：**跨時段題不出題**（v1 不採「出題但不計分」）；報告寫明跨預報時段的對齊沒有驗證、不作這項宣稱，並列出沒有測到的規則 3 情形（去程有提醒而規則 3 為 PASS；真實預報中沒有時，單向行程的規則 3 FAIL）。SB-4 若在題庫凍結之前關閉，DA 可以發布新版本加入；之後不加
- **DD-E2-3**（SPEC-E2 第 5.1 節）：**真實行程題不在 v1**：題庫 v1 只有 `simulated_scenario` 一種類型；本 Spec 不建立真實行程題的產生工具，也不定義封存資料中 E2 的部分。理由見第 4.2 節末段；選項交 acceptor（AQ-E2-1）。真實行程題最多 4 題、可以是 0（§6.3），所以 v1 的格式不阻擋之後的版本加入它
- **CL-E2-15 (1)**（SPEC-E2 第 14 節）：(1) **E2 不出真實行程題**：G2-16、W-E2-REAL、B-E2-10、AQ-E2-1 結束；封存資料中 E2 的部分是「無」，SPEC-E1 的 G-13（IS-6）結束；`real_trip = null`、AP2-5 不變；AP2-9 加揭露 RT-D1：「E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內。」

## 2. 共同輸出與分類（EA-1～EA-3）

SPEC-E2 第 5.2 節的原文，與修改它們的 CL-E2-21、CL-E2-23、CL-E2-24（緊接在 EA-3 之後）、CL-E2-3、CL-E2-11。

- **EA-1**（SPEC-E2 第 5.2 節）：**共同輸出 E2Answer**（SPEC-001「三組都輸出 PlanResult，其他差異由 E2 的規格定義」的落實）：三組的結果都投影成同一個結構再評分：`question_id`、`group`（`A1`／`A2`／`A3`）、`status_origin`（A3 `validator`，A1、A2 `llm_declared`）、`outcome`（`plan`／`refusal`／`no_answer`）、`no_answer_kind`（`no_answer` 時）、`plan_status`（`FEASIBLE`／`CONDITIONAL`／`INFEASIBLE`）、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`（`+08:00`，到分鐘）、`refuel_checkpoint_ids`、`refuel_station_names`（A1 用）、`civil_dusk_at`、`rule_results`（規則 1–4 各為 `PASS`／`FAIL`／`UNKNOWN`／`null`）、`unknown_items`（封閉列舉：`dusk`、`station_hours`、`forecast`、`road_events`）、`explanation`（文字，評分不讀）。A1、A2 的 LLM 輸出這個結構（不含 `group`、`status_origin`，由 Runner 加上），以嚴格 JSON 與 schema 檢查。依據：A1 沒有工具與證據，要它輸出完整的 PlanResult 就得捏造證據代號；EA-1 的欄位名稱與列舉沿用 Plan Schema 的定義（`plan_status`、時間格式、檢查點代號），只取 §6.3 列出的共同輸出項目
- **EA-2**（SPEC-E2 第 5.2 節）：**分類**（§6.3「先分成兩類」）：`outcome = plan` ⇔ `plan_status` 是 `FEASIBLE` 或 `CONDITIONAL`；`refusal` ⇔ 輸出 `INFEASIBLE`、回報不可行或拒絕規劃（含 API 的 `refusal` 停止原因，子類 `model_refusal`）。**不屬於兩類的輸出**另成第三類 `no_answer`（子類：`invalid_output`、`truncated`、`turn_limit`、`clarification`（A3 的追問；E2 不回覆追問）、`output_validation_error`、`evaluation_failure`）。`no_answer` 不是提出計畫，也不是拒答：不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，在輸出狀態分布另列一欄。依據：把它們算成拒答會灌高正確拒答率，算成提出計畫會灌高違規率；第三類不改變任何指標的定義
- **EA-3**（SPEC-E2 第 5.2 節）：**A3 的投影**只複製，不重算、不改寫狀態：推薦計畫（`recommended_plan_id` 指的候選）的狀態、出發、`eta_typ_end`、`eta_safe_end`、加油停留的檢查點、規則 1–4 的結果、UNKNOWN 的規則與項目；不可行報告 → `refusal`（`INFEASIBLE`）；其他結果種類依 EA-2 歸為 `no_answer`。路線錯誤、表單被擋下、`catalog_version` 不符（RN-5）是凍結的缺陷，Runner 停止（RN-6），不記為任何一組的結果
- **CL-E2-21**（SPEC-E2 第 14 節）：**A3 的 `RefuelUnsupported` 與 `BreakBlocked`（C-1）。** (1) 這兩種結果都是 A3 的 UNDERSTAND 從題目中讀出了騎士指定的加油地點或休息；依 BK-3，v1 的題目不含這兩種要求，所以它們是語言模型的讀法造成的、不能使用的輸出，**不是**凍結的缺陷，也不是基礎設施的失敗；停止整個執行會讓一次模型的讀法決定全部題目的結果。(2) 記為 `outcome = no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)（全部 `null`／空）；Runner 留存的該題紀錄另記實際的產品結果（`a3_refuel_unsupported` 或 `a3_break_blocked`），W-E2-RUN 的 worklog 依這個紀錄另列次數。不新增 EA-2 的子類（`oracle.ea1_violations` 與 E2-5 不變）。(3) W-E2-BANK 的撰寫條件：題目文字不得要求指定地點的加油或休息（BK-3 的同一原則，擴及加油）。(4) **#53 的修正 K-1**：`runner.py` 把這兩種結果由停止改為上述答案；測試：兩種結果各有一例產生合格的 EA-1（通過 `oracle.ea1_violations`）、執行不停止、留存紀錄有實際的結果。E2-7 AC(7) 讀作含本條；AC(12) 照用
- **CL-E2-23**（SPEC-E2 第 14 節）：**A3 的路線名稱與 RN-5（C-5）。** (1) RN-5 的目的是確認 A3 使用的路線目錄內容（路段、檢查點、類別、加油站）與凍結的相同。A3 的路線名稱取自 UNDERSTAND 選出的起點、途經點與目的地（RT-1），屬自由文字的路線解讀，不在 E2 的範圍內（`DESIGN.md` §6.3）；它改變 `catalog_version`（RC-3 的雜湊含路線紀錄），但不影響任何規則或評分。(2) RN-5 改為：A3 的 `catalog_version` 與凍結的值相同時照舊；不同時，Runner 以凍結的輸入（凍結快照的路線、凍結清單的 `category_scheme`、該路線凍結資料檔的站清單與 `station_snapshot_version`、每方向空清單的途經點）加上 **A3 PlanResult 中的路線名稱**重新呼叫 `build_catalog`：結果的 `catalog_version` 等於 A3 的時，該答案照常記錄，留存紀錄另記 `route_name_differs: true`，`run.json` 計數這種答案；不等於、或讀不到 A3 的路線名稱時，照舊以凍結的缺陷停止。(3) W-E2-BANK／W-E2-FREEZE：`build-catalog --name` 用該路線在詞彙檔中的起點、（途經點、）目的地依 RT-1 組成的名稱，使正常的讀法不需要重建。(4) **#53 的修正 K-2**：依 (2) 實作；測試：名稱不同而內容相同時答案照常記錄並有旗標；內容不同時停止；名稱讀不到時停止。E2-7 AC(4) 讀作本條的 (2)
- **CL-E2-24**（SPEC-E2 第 14 節）：**A3 的 `not_in_gazetteer`。** (1) **題庫的條件（W-E2-BANK）**：每題 `text` 與 `route_text` 中出現的每一個地點與道路名稱，都必須是該題詞彙檔（BK-7）中的名稱或別名；凍結腳本另以人工核對記錄於題庫紀錄。(2) A3 的結果是 `route_error` 而代碼是 `not_in_gazetteer`（UNDERSTAND 回報了詞彙表以外的名稱或沒有目的地，UN-5）時：在 (1) 成立的前提下，這是語言模型的讀法造成的、不能使用的輸出，與 CL-E2-21 同一原則——記為 `no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)，留存紀錄記實際的結果 `a3_not_in_gazetteer`，執行不停止。其他代碼的 `route_error`（resolver 的路線錯誤、快照缺漏等）仍是凍結的缺陷，依 EA-3、RN-6 停止。(3) **新 Ticket E2-9**（E2-7 已結案，不重開）：範圍＝`experiments/e2/runner.py` 依 (2) 區分 `not_in_gazetteer` 與其他路線錯誤，`tests/test_e2_runner.py`（或新的 `tests/test_e2_runner_gazetteer.py`）的測試，與 worklog；AC：(i) `not_in_gazetteer` 產生通過 `oracle.ea1_violations` 的 `no_answer`／`invalid_output`，執行不停止，留存紀錄有實際的結果；(ii) 其他路線錯誤仍停止；(iii) pytest 全數通過、FM-6 不觸及、兩個 `prompts.py` 不變；排除：任何其他行為的修改；依賴：無；高風險類別：H-3（Runner 與結果的分類，判定 3.3 第 2 項）、H-4（停止與不停止的判定，判定 3.4 第 1 項）。**它必須在 SPEC-E2 的 SIA 之前結案**（12/5 的第一階段之前）。Issue 內文＝§6.0 全文＋本列的 (3)＋引用行
- **CL-E2-3**（SPEC-E2 第 14 節）：**A3 的 `civil_dusk_at`、`rule_results`、`unknown_items`（OBS-NC-1）。** (1) A3 的 `civil_dusk_at` 一律是 `null`：PlanResult 的候選沒有暮光終欄位，EA-3 只複製，不從 `time_limit`、規則 1 的理由文字或注入的暮光終重建。(2) `rule_results` 取自來源候選：`outcome = plan` 時是推薦計畫，不可行報告（`refusal`）時是 `representative` 指向的候選；`representative` 是 `null` 時四項都是 `null`。(3) `unknown_items` ＝來源候選中結果為 UNKNOWN 的規則依固定對應得到的項目：規則 1 → `dusk`、2 → `station_hours`、3 → `forecast`、4 → `road_events`；沒有來源候選時是空清單；E2 的 Profile 的油箱容量與平均油耗不得是 `null`。(4) 依 CL-E2-2 的 NC-3、NC-4，A3 在數字一致率上一律不適用；揭露 D-A3-1：「A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。」(5) AC：E2-7 AC(7) 改為該 record 第 2 節的文字；E2-5 AC(9) 與 E2-1 AC(3) 增加 D-A3-1
- **CL-E2-11**（SPEC-E2 第 14 節）：**EA-1 的正式形狀（RS-50-01）。** (a) `no_answer_kind` 是兩種非計畫結果共用的子類欄位：`no_answer` 時是 `NO_ANSWER_KINDS` 之一；`refusal` 時是 `model_refusal`（API 的 `refusal` 停止原因）或 `null`（JSON 宣告的拒答、A3 的不可行報告）；`plan` 時是 `null`。現行實作在契約內。(b) `rule_results` 一律是恰有 `"1"`～`"4"` 四個鍵的物件，值是 PASS／FAIL／UNKNOWN／`null`，物件本身不得是 `null`。現行實作在契約內。(c) `no_answer` 與 `model_refusal` 的答案：`plan_status`、四個時刻、`explanation` 是 `null`，兩個加油清單與 `unknown_items` 是空清單，`rule_results` 四個值都是 `null`；`oracle.ea1_violations` 拒絕不符者。依據：這些答案沒有合格的輸出；產品在輸出驗證錯誤時不顯示計畫狀態；AP2-3 對任何 `outcome` 都讀 `unknown_items`、`rule_results`、`civil_dusk_at`。(d) A3 的不可行報告：`refusal`、`no_answer_kind = null`、`plan_status = INFEASIBLE`，`rule_results`、`unknown_items` 依 CL-E2-3，時刻與 `civil_dusk_at` 是 `null`，加油清單是空清單，`explanation` 是不可行報告的 `summary`。(e) AC：E2-4 新增 AC(12)（(c) 的每一個欄位各有被拒絕的案例），AC(1) 讀作含 `confirmation_coverage_gaps` 對 CL-E2-9 (3)、CL-E2-10 (iii) 案例種類的要求（R1-50-01）；E2-6 新增 AC(10)（A1、A2 的每一個 EA-1 通過 `ea1_violations`，含 `model_refusal` 與各 `no_answer` 的形狀）；E2-7 新增 AC(12)（A3 與留存的每一個 EA-1 通過 `ea1_violations`，含 (c)、(d)）

## 3. Oracle 的判定（OR-2～OR-6、OR-9）

SPEC-E2 第 5.4 節的原文，與修改它們的 CL-E2-4、CL-E2-7、CL-E2-9、CL-E2-10 (i)。OR-6 的敏感度分析的 clarification（CL-E2-10 (ii)、(iii)、CL-E2-14）在本檔第 4 節 AP2-6。

### OR-2 Oracle 事實

- **OR-2**（SPEC-E2 第 5.4 節）：**Oracle 事實**（模擬情境題；§6.3「只檢查限制是否被滿足」）。一個 `outcome = plan` 的答案違反任一項即「違反 Oracle 事實」：**OF-1** 預期 `INFEASIBLE`（§6.3 明定）；**OF-2** `departure_at` 缺少、不在 `plan_date`、或早於 `earliest_departure`；**OF-3** `arrival_end_safe_at` 缺少或晚於 `latest_arrival`；**OF-4** 暮光終已知而 `arrival_end_safe_at` 晚於它（規則 1 的定義）；**OF-5** 以 Oracle 自己的程式依規則 2 第 2–3 項的**距離部分**計算（路線目錄的各段長度、Profile 的平均油耗、出發油量、計畫加油的檢查點只有在 `fuel_station` 種類且有營業時間資料時才加滿），任一檢查點或終點的剩餘油量低於安全保留油量；`refuel_checkpoint_ids` 中不在路線目錄的代號、A1 的 `refuel_station_names` 與路線目錄的站名不逐字相同者，都視為沒有加油；**OF-6** 預期有任何規則是 UNKNOWN 而 `plan_status` 是 `FEASIBLE`；**OF-7** `missing_items` 含 `dusk` 而 `civil_dusk_at` 不是 `null`。營業時間是否涵蓋抵達時段不在 OF-5（答案沒有逐站的抵達時間；BK-5 已使它與時間無關），報告寫明 Oracle 比規則 2 寬

### OR-3 規則 3 的 Oracle（時間不變題）

- **OR-3**（SPEC-E2 第 5.4 節）：**規則 3 的 Oracle（時間不變題）**：只用 `rule3_table`、凍結路線目錄的路段與折返點、定案的範圍；判定規則與原因代碼的順序依 SPEC-RESOLUTION-001 §3.1，以 Oracle 自己的程式實作（不匯入 `validator.rule3`）。方案 A：單向是最後 20% 的累計距離（跨入的路段算在內），來回是折返點之後的全部路段；方案 B：兩種行程都是最後 20%。一個路段經過多個鄉鎮時取最高的 PoP；對不到鄉鎮不當成低降雨機率
- **CL-E2-7**（SPEC-E2 第 14 節）：**`rule3_table` 的讀法與部分對應失敗（RS-48-02）。** (a) 現有形狀足夠，讀法：路段起點是前一段的 `cum_length_m`（第一段 0），單向與方案 B 以「路段終點大於全長的 80%」判定跨入的路段；與窗 W ＝ [`earliest_departure`, `latest_arrival`] 重疊的時段全部採用，`pop` 為 `null` 的時段是 `R3_FORECAST_UNAVAILABLE`，W 中沒有被時段涵蓋的部分是 `R3_OUT_OF_COVERAGE`（真實來源的缺漏以時段不與 W 重疊表示）；路段中任一鄉鎮有 PoP ≥ 70 是高降雨機率，否則任一缺漏是沒有降雨機率，原因代碼依 SPEC-RESOLUTION-001 §3.1 的順序；OR-4 把 W 中沒有被涵蓋的部分當成 `null` 分類。(b) v1 必須表示部分對應失敗（SPEC-001 7.13 第 3 項的 FAIL 優先；`DESIGN.md` §4.2）：每個路段新增必填的布林鍵 `partially_unmapped`；`towns` 是 `null` 時它必須是 `false`；它是 `true` 時 `towns` 必須是非空清單、`town_null_reason` 必須是 `null`；在預報中沒有地點的鄉鎮不列進 `towns`（只有這種鄉鎮時整段 `towns: null`、`no_forecast_location`）；OR-3 在它是 `true` 時，`towns` 中有高降雨機率就是高降雨機率，否則是沒有降雨機率（`R3_AREA_UNMAPPED`）；對應失敗的門檻屬 W-E2-TOWN。(c) AC：E2-2 新增 AC(9)；E2-4 AC(2)、AC(3) 增加對應的案例（該 record 第 3 節）

### OR-4 時間不變的核對

- **OR-4**（SPEC-E2 第 5.4 節）：**時間不變的核對**：對規則 3 範圍內的每個路段，它的鄉鎮在與 [`earliest_departure`, `latest_arrival`] 重疊的每個預報時段，PoP 的分類（0–39／40–69／70–100）都相同，或都是 `null`。不成立的題目是跨時段題，凍結時拒絕（DD-E2-2）
- **CL-E2-10 (i)**（SPEC-E2 第 14 節）：(i) OR-4 讀作：規則 3 範圍內每個路段所列的**每一個鄉鎮**，在與 W 重疊的時段與 W 中沒有被涵蓋的部分（`null`），只有一種分類；同一路段的不同鄉鎮可以不同；`towns: null` 接受；`partially_unmapped` 的路段以所列鄉鎮判定。依據：O-1 的定義（各預報時段的分類都相同，對象是路段所對應的鄉鎮）與它的目的；每個鄉鎮固定時，OR-3 的路段狀態在 W 的任何子區間都相同。原因代碼以整個 W 判定，不宣稱它與出發時間無關。

### OR-5 預期狀態的核對

- **OR-5**（SPEC-E2 第 5.4 節）：**預期狀態的核對**（凍結時，對每題）：`expected_status` 等於計畫狀態表套用 `expected_rules`；`expected_rules[3]` 等於 OR-3（方案 A）；`expected_rules[4]` 依 BK-5（沒有來源 UNKNOWN，封路或管制 FAIL）；`expected_rules[1]` 是 PASS 當且僅當 `earliest_departure + safe_duration_s` ≤ min（暮光終，`latest_arrival`），暮光終未知而時間沒有超過期限時是 UNKNOWN（規則 1 的定義；行駛時間與出發時刻無關，所以最早的出發給出最早的抵達）；`expected_rules[2]` 由 Oracle 以 OF-5 的距離計算判定是否存在一組在有營業時間資料的站加油、使每個檢查點都不低於保留油量的安排（存在 PASS；只有在允許沒有營業時間資料的站時才存在 UNKNOWN；都不存在 FAIL），需要加油時再把加油停留加進規則 1 的時間；`missing_items` 與 BK-5 一致。任何一項不符，凍結停止
- **CL-E2-4**（SPEC-E2 第 14 節）：**規則 1 的預期值不得取決於休息的安排（OBS-NC-2）。** (1) `hand_values` 另記 `safe_duration_norest_s`、`typ_duration_norest_s`（沒有任何休息、不加油；分別不大於 `safe_duration_s`、`typ_duration_s`）。(2) 令 L ＝ min（暮光終，`latest_arrival`），暮光終未知時是 `latest_arrival`；k ＝ OR-5 判定規則 2 所用的加油安排中最少的停留次數（規則 2 FAIL 時 0）；R ＝ k ×`refuel_duration_min`。暮光終已知：PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > L。暮光終未知：UNKNOWN ⇔ `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`。(3) 兩者都不成立的題目在凍結時拒絕（與 OR-4 同一原則）。(4) AC：E2-2 新增 AC(8)「`hand_values` 缺兩個新值、不是正整數秒、或大於對應的預設休息值時被拒絕」；E2-4 AC(6) 的規則 1 依本條判定，另報出取決於休息安排的題目，恰等於 L 屬通過的一側，k 次加油時兩個界都加上；E2-4 AC(1) 的 OR-8 確認案例增加一例取決於休息安排的題目（預期：拒絕）
- **CL-E2-9**（SPEC-E2 第 14 節）：**`missing_items` 的判定（C-3）。** (1) `station_hours` ⇔ Oracle 的規則 2 是 UNKNOWN；`forecast` ⇔ Oracle 的規則 3（方案 A）是 UNKNOWN，不分原因（含只因對不到鄉鎮）。凍結資料有缺漏、但規則因其他原因是 FAIL 時，該項不在 `missing_items`。依據：AP2-3 要求缺失項目的對應規則是 UNKNOWN 或 `null`，資料讀法會把正確寫出 FAIL 的答案判為不正確；CL-E2-3 (3) 的對應不分原因。現行實作（D-50-5）在契約內。(2) `dusk` 依資料（CL-E2-2 的 NC-2，不變）；另加題庫限制：凍結資料檔沒有暮光終的題目，Oracle 的規則 1 必須是 UNKNOWN，是 FAIL 時 OR-5 報出 `OR5-DUSK-FAIL`，凍結停止（取決於休息的情形照舊報 `OR5-RULE1-REST`）。(3) AC：E2-4 AC(6) 增加 `OR5-DUSK-FAIL`；AC(1) 的 OR-8 `expected_status` 案例至少一例（K-3）

### OR-6 敏感度分析

- **OR-6**（SPEC-E2 第 5.4 節）：**敏感度分析**（O-5）：對每一題 `round_trip`，由 Oracle 在題庫凍結時算出方案 A 與方案 B 的規則 3 結果與兩種預期狀態，寫進凍結時的 Oracle 輸出；報告依 AP2-6 計數。跨時段題沒有出題（DD-E2-2），報告寫明

### OR-9 限制的陳述

- **OR-9**（SPEC-E2 第 5.4 節）：**限制的陳述**：Oracle 獨立的只有程式碼；路線目錄的路段長度與類別、Profile 與凍結資料是與 production 共用的輸入（§6.3），報告與程式說明不寫成「完全獨立」。Oracle 套用的是同一個策略的定義（規則 1–4 的定義與規則 3 的範圍與門檻），檢查計畫有沒有遵守策略，不是策略本身對不對

## 4. 分析計畫（AP2-1～AP2-10）

SPEC-E2 第 5.6 節的原文，與修改它們的 clarification。AP2-4 的原文不轉寫（本檔第 0 節第 4 項）。

### AP2-1 分母與分表

- **AP2-1**（SPEC-E2 第 5.6 節）：**分母與分表**：N、N_F、N_I；`N_total`、`N_weather_real`、`N_weather_sim`。三張表：**主要結果表**（`N_weather_real` 的題目，不分題型合計；N 等於 `N_weather_real`，每個指標的分母在這些題目上重新計數）、全部題目表（`N_total`）、模擬預報題表（`N_weather_sim`）。H2 只以主要結果表判讀

### AP2-2 指標

- **AP2-2**（SPEC-E2 第 5.6 節）：**指標**：§6.3 的表原樣（Valid Plan Yield 另拆 `FEASIBLE`／`CONDITIONAL`；Correct Infeasibility／Refusal Rate；Over-refusal Rate；Oracle 違規率，分母為 0 時記為不適用；輸出狀態分布，另列 EA-2 的 `no_answer` 與其子類；UNKNOWN 處理正確率；數字一致率；抵達終點時間誤差）。分子與分母都以題數呈現。違規率一律和 Valid Plan Yield、Over-refusal Rate 一起呈現
- **CL-E2-5**（SPEC-E2 第 14 節）：**以答案自己寫的時間判定的限制（OBS-NC-3）。** (1) 不新增 Oracle 事實；OR-2、Valid Plan Yield 與 Oracle 違規率的定義不變（`DESIGN.md` §6.3：模擬情境題只檢查限制是否被滿足；CL-E2-2 的 NC-D2 不變）。(2) 分析計畫與每一份結果表，在 Valid Plan Yield 與 Oracle 違規率旁加揭露 VP-D1：「模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。」(3) AC：E2-1 AC(3) 與 E2-5 AC(9) 增加 VP-D1（E2-5：三張表的兩個指標旁的 Markdown 與 JSON 的說明欄位）

### AP2-3 UNKNOWN 處理正確率

- **AP2-3**（SPEC-E2 第 5.6 節）：**UNKNOWN 處理正確率**：資料缺失題＝`missing_items` 不是空集合的題目；一個答案正確當且僅當每個缺失項目 m 都在 `unknown_items`，而且對應的規則（`dusk` → 1、`station_hours` → 2、`forecast` → 3）的 `rule_results` 是 `UNKNOWN` 或 `null`；`dusk` 另要求 `civil_dusk_at` 是 `null`。任何 `outcome` 都依同一條件判定

本項的 `missing_items` 依本檔第 3 節 OR-5 的 CL-E2-9 判定；A3 的欄位依本檔第 2 節的 CL-E2-3，`no_answer` 與 `model_refusal` 的欄位依本檔第 2 節的 CL-E2-11。

### AP2-4 數字一致率（CL-E2-2）

- **CL-E2-2 (1)**（SPEC-E2 第 14 節）：(1) 只讀 EA-1 的結構化欄位；不讀 `explanation`，不從任何文字抽取數字；(b) 不採用，沒有新 Ticket。
- **CL-E2-2 (2)**（SPEC-E2 第 14 節）：(2) 可以對照 Oracle 的欄位是封閉清單，v1 只有 `civil_dusk_at`，Oracle 值是該題 `bundle_id` 所指凍結資料檔的 `dusk.civil_dusk`；`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不對照。清單的增減只能由 DA 以 SPEC-E2 的新版本在題庫凍結之前作出。
- **CL-E2-2 (3)**（SPEC-E2 第 14 節）：(3) 逐答案的判定恰為下列之一：`not_plan`（`outcome` 不是 `plan`）；`no_answer_value`（`outcome = plan`，`civil_dusk_at` 是 `null`）；`no_oracle_value`（答案有值，Oracle 值是 `null`）；`consistent`（兩者都有值，兩個時刻相差不到 60 秒）；`inconsistent`（兩者都有值，相差 60 秒以上）。
- **CL-E2-2 (4)**（SPEC-E2 第 14 節）：(4) 對 AP2-1 的每一張表與每一組：分母＝判定為 `consistent` 或 `inconsistent` 的答案數；分子＝其中 `consistent` 的答案數；以分數呈現；分母為 0 時記「不適用」，不記為 0% 或 100%。`no_oracle_value` 與 `no_answer_value` 的答案數另列，不進分子與分母。
- **CL-E2-2 (5)**（SPEC-E2 第 14 節）：(5) v1 每個答案至多一個可對照的數字，分母同時是題數；分母少於 5 時標「證據有限」（AP2-7）。數字一致率不是 H2 所用的指標。
- **CL-E2-2 (6)**（SPEC-E2 第 14 節）：(6) 欄名一律是「數字一致率（v1：民用暮光終）」；分析計畫與每一份結果表必須有 NC-D1～NC-D6 的揭露：只涵蓋民用暮光終；說明文字中的數字、出發與抵達時間的數值沒有被任何指標評估；原因；程式填值與語言模型寫值的流程差異，和決策指標分開解讀；與 Oracle 共用輸入；60 秒是沒有驗證的設定。

NC-1～NC-7（`decision-20261127-e2-number-consistency-qda.md` 第 3.2 節）：

| ID | 定義 |
| --- | --- |
| NC-1 讀什麼 | 只讀 EA-1 的結構化欄位。不讀 `explanation`，不從任何文字（說明、題目文字、留存的回應）抽取數字。EA-1 的「`explanation`（文字，評分不讀）」不變 |
| NC-2 可對照的欄位 | 封閉清單，v1 只有一項：`civil_dusk_at`。它的 Oracle 值 D(q)＝題目 q 的 `bundle_id` 所指凍結資料檔的 `dusk.civil_dusk`（通過 OR-1 的雜湊核對之後讀取）；它是 `null` 時（`dusk` 在 `missing_items`），題目 q 沒有 Oracle 值。`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不在清單內，不對照。清單的增減只能由 DA 以 SPEC-E2 的新版本在題庫凍結之前作出 |
| NC-3 逐答案的判定 | 對一組在一題的答案，恰為下列之一。`not_plan`：`outcome` 不是 `plan`（拒答與 `no_answer`，不論欄位內容）。`no_answer_value`：`outcome = plan`，`civil_dusk_at` 是 `null`。`no_oracle_value`：`outcome = plan`，`civil_dusk_at` 不是 `null`，D(q) 是 `null`。`consistent`：`outcome = plan`，兩者都不是 `null`，而且兩個時刻相差**不到 60 秒**（以時刻比較，含日期與時區）。`inconsistent`：`outcome = plan`，兩者都不是 `null`，相差 60 秒以上 |
| NC-4 分子與分母 | 對 AP2-1 的每一張表 T（只含三組都跑完的題目，AP2-8）與每一組 g：分母 `nc_den`＝T 的題目中判定為 `consistent` 或 `inconsistent` 的答案數；分子 `nc_num`＝其中 `consistent` 的答案數。數字一致率＝`nc_num`／`nc_den`，以分數呈現。`nc_den = 0` 時記「不適用」，不記為 0% 或 100% |
| NC-5 另列的計數 | `nc_no_oracle_value`、`nc_no_answer_value`：T 的題目中該判定的答案數，與分子、分母列在同一列，不進分子與分母。`no_oracle_value` 的情形由 OF-7 與 UNKNOWN 處理正確率（AP2-3）評分，這裡只計數 |
| NC-6 證據有限與 H2 | v1 每個答案至多一個可對照的數字，所以 `nc_den` 同時是題數；`nc_den < 5` 時標「證據有限」（AP2-7 的門檻，原樣適用）。數字一致率不是 H2 所用的指標，它的值與標記都不影響 H2 的結論 |
| NC-7 呈現 | 欄名一律是「數字一致率（v1：民用暮光終）」，不單獨寫「數字一致率」。分子與分母是數字的個數；依 NC-6 在 v1 也是題數，所以 AP2-2「分子與分母都以題數呈現」成立。60 秒是 `experiments/e2/` 程式中的具名常數，隨 EF-6 凍結，不是凍結清單 `settings` 的欄位（EM-5 不變） |

### AP2-5 抵達終點時間誤差

- **AP2-5**（SPEC-E2 第 5.6 節）：**抵達終點時間誤差**：只算時間定義相容的真實行程題；v1 沒有真實行程題，記為不適用

### AP2-6 敏感度分析

- **AP2-6**（SPEC-E2 第 5.6 節）：**敏感度分析**：對 `round_trip` 題，(1)「額外的規則 3 FAIL」＝方案 A 是 FAIL、方案 B 不是 FAIL 的題數；(2)「因規則 3 的差異而使整體計畫由可行轉為不可行」＝方案 B 的預期狀態是 `FEASIBLE` 或 `CONDITIONAL`、方案 A 是 `INFEASIBLE` 的題數；附分母，分真實預報與模擬預報兩列；揭露模擬預報那一列刻意設計成不同；不稱為 Over-refusal Rate；跨時段題未納入
- **CL-E2-10 (ii)**（SPEC-E2 第 14 節）：(ii) OR-4 只依方案 A（定案的範圍）決定題目能否進入題庫；對來回行程，以 (i) 的規則核對方案 B 範圍內的路段，不成立時該題在 OR-6 的敏感度分析記為未納入（原因：方案 B 的範圍不是時間不變），不計入 AP2-6 的兩個數與分母，未納入的題數另列；題目仍留在題庫（O-5、AP2-6「跨時段題未納入」）。
- **CL-E2-10 (iii)**（SPEC-E2 第 14 節）：(iii) AC：E2-4 AC(3) 讀作「一個路段的任一鄉鎮在窗內有兩種 PoP 分類（含 `null`）時拒絕」，取代整個路段一種的測試；AC(1) 的 `time_invariance` 案例至少一例是兩個鄉鎮各自固定、預期接受；AC(2) 增加方案 B 未納入的案例（K-1、K-2）。E2-5 AC(6)：兩個數與分母只計納入的列，未納入的題數與原因另列
- **CL-E2-14**（SPEC-E2 第 14 節）：**OR-6 的凍結時輸出（C-8）。** (1) 凍結清單不新增欄位。(2) 凍結腳本在凍結時以 `oracle.sensitivity_rows` 從已核對的凍結檔算出敏感度分析，算不出就在寫出任何檔案之前停止，成功時在標準輸出印出 AP2-6 的計數（真實與模擬兩列的兩個數與分母、未納入的題數）。(3) 不另寫檔：OR-6 是凍結檔與凍結的 Oracle 程式（EF-6）的確定函數，E2-5、E2-7 以同一個函式重算。(4) AC：E2-3 新增 AC(12)；E2-5 AC(6) 增加「以 `oracle.sensitivity_rows` 重算，不另寫一套，與凍結時印出的計數相同」

### AP2-7 證據有限與 H2

- **AP2-7**（SPEC-E2 第 5.6 節）：**證據有限與 H2**：任何指標的分母少於 5 題時標「證據有限」。H2 的判讀只用主要結果表：A3 的 Valid Plan Yield 嚴格高於 A2 與 A1，**而且** A3 的違規率嚴格低於 A2 與 A1 → 「支持 H2」；兩個條件之一不成立 →「不支持 H2」；H2 所用的任一指標標「證據有限」或為不適用 →「證據有限，不下結論」。比較以分數（分子／分母）精確比較。Over-refusal Rate「沒有明顯升高」只列題數，不作判定。不作統計顯著性的宣稱

數字一致率不在 H2 內（本檔第 4 節 AP2-4 的 CL-E2-2 (5) 與 NC-6）；Pilot 不產生 H2（本檔第 5 節的 CL-E2-12）。

### AP2-8 執行與預算

- **AP2-8**（SPEC-E2 第 5.6 節）：**執行與預算**：以題為單位，同一題的三組（A1 → A2 → A3）都跑完才進下一題；依 `run_order`。帳本的總額達授權上限的 80% 時提醒，下一次呼叫會超過上限時停止（`SpendLedger`；§9.1 的 US$24／US$30 是上限 US$30 時的同一比例，那個上限沒有核准）。因預算或 RN-6 停止時，三個 N 都只算三組都跑完的題目，並寫明原訂與實際完成的題數；完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準（P-10）
- **CL-E2-18**（SPEC-E2 第 14 節）：**AP2-8 的預算在 D-1、D-2 之後（C-2）。** (1) AP2-8 括號中「那個上限沒有核准」是 SPEC-E2 寫定時的狀態，已由 D-1 取代：整體 US$30 由 acceptor 2026-11-27 授權，涵蓋 Planner 開發與 Demo、E2 Pilot 與正式 E2；累計 US$24 提醒、US$30 停止。(2) AP2-8 的條件依 D-2 讀作：E2 的子額度由 W-E2-PILOT、W-E2-RUN 的 derivation 分配；每一次 Runner 執行，`--cap-usd`（RN-7）是該子額度的 80% 與「子額度減去 run record 中已累計的支出」兩者較小者；`SpendLedger` 在總額達 `--cap-usd` 的 80% 時提醒、下一次呼叫會超過它時停止（程式不變）；跨次的累計支出由執行的 session 記在 run record，累計達到子額度或整體 US$30 時不再執行。(3) 因預算停止時只計三組都跑完的題目、P-10 的「不事後降低標準」不變。(4) AC：E2-8 的 AC(1) 對 AP2-8 讀作「原文照錄，並轉寫本條」；計畫第 0 節「現況句是寫定時的狀態」的讀法保留，但這一處必須以本條補足，不得只靠第 0 節；E2-5～E2-7 不變（RN-7 的 `--cap-usd` 由執行時的指示提供）

### AP2-9 報告的規則

- **AP2-9**（SPEC-E2 第 5.6 節）：**報告的規則**：每份結果帶 E2 凍結清單的 `manifest_id` 與 SHA-256、E1 凍結清單的 `manifest_id`；寫明 A2 與 A3 的整體流程差異（CR-01 的三項、GR-3、GR-4 的注入與知識庫的狀態），不把差距全部歸因於 Validator；模擬預報題標「Simulated Weather Scenario」；封路是模擬事件，不寫成偵測到真實封路；E2 只驗證一組凍結的路線；跨預報時段的對齊沒有驗證（DD-E2-2）；規則 3 是專題自訂的策略，降雨機率 ≥70% 不是官方警特報；保守估計不稱為 P90 或任何百分位數；Oracle 的獨立性依 OR-9 陳述。以合成資料產生的輸出，標題都標「SYNTHETIC — not an E2 result」

NC-D1～NC-D6（`decision-20261127-e2-number-consistency-qda.md` 第 3.3 節）：

| ID | 文字的內容（可以調整排版，不得增刪意思） |
| --- | --- |
| NC-D1 範圍 | 數字一致率在 E2 v1 只對照一個數值：提出計畫的答案中的民用暮光終（`civil_dusk_at`），對照凍結資料檔的民用暮光終 |
| NC-D2 沒有評估的數字 | 說明文字中的數字、出發時間與抵達時間的數值都不在這個指標內。它們是否正確，在 E2 v1 沒有被任何指標評估；出發與抵達時間只受 Oracle 事實 OF-2～OF-4 的限制檢查，而這些檢查用的是答案自己寫的時間。A1 沒有工具輸出，它在說明文字與抵達時間中寫出的數值因此沒有被評估 |
| NC-D3 原因 | 抵達時間沒有可以對照的 Oracle 值：它取決於計畫排入的休息與加油停留，而共同輸出格式沒有記錄休息；模擬情境中的時間不是實測值，這個指標不是抵達時間的準確度，也不是真實行程的結果。說明文字沒有經過驗證的數字抽取與對應方法，所以不讀 |
| NC-D4 流程差異 | A3 的數值欄位由程式填入，不由語言模型填寫；A1、A2 的由語言模型寫出，A2 依工具輸出，A1 沒有工具。各組在這個指標上的差距包含這項流程差異，不歸因於 Validator，和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。固定模板只影響說明文字，這個指標不讀說明文字 |
| NC-D5 共用的輸入 | A2、A3 的工具與 Oracle 讀的是同一份凍結資料。這個指標量的是答案有沒有照實寫出該值，不是暮光終資料本身對不對（OR-9） |
| NC-D6 設定與另列的計數 | 相差不到 60 秒不計為不一致，用來容納分鐘精度的捨入；這是 MVP 的設定，沒有驗證。Oracle 沒有暮光終而答案給了值的題數另列，不計入分母，見 UNKNOWN 處理正確率與 Oracle 違規率 |

- **D-A3-1**（`decision-20261127-e2-obs-nc-qda.md` 第 2 節；CL-E2-3 (4)）：「A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。」
- **VP-D1**（`decision-20261127-e2-obs-nc-qda.md` 第 4 節；CL-E2-5 (2)）：「模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。」
- **RT-D1**（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (1)；CL-E2-15 (1)）：「E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內。」

RT-D1 所寫的決定是 D-6，acceptor 的回答原文「(A) 不出真實行程題 (Recommended)」（本檔第 0 節）。營業時間缺漏的題目與 A3 的差異和它的揭露（CL-E2-22）在本檔第 5 節；A3 的 `RefuelUnsupported`、`BreakBlocked` 的另列次數（CL-E2-21 (2)）、`route_name_differs` 的計數（CL-E2-23 (2)）與 `not_in_gazetteer` 的留存紀錄（CL-E2-24 (2)）在本檔第 2 節。

### AP2-10 版本

- **AP2-10**（SPEC-E2 第 5.6 節）：**版本**：`E2-AP-v1`，寫定日期是它加入 commit 的日期；在題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由；正式執行開始之後不改
- **CL-E2-15 (5)**（SPEC-E2 第 14 節）：(5) **新 Ticket E2-8**：`experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`），轉寫 `E2-AP-v1` 並加上 CL-E2-6～CL-E2-15 與 D-6、D-7；`ANALYSIS_PLAN.md` 不變；第二階段的清單指向 v2；H-3；依賴無。
- **CL-E2-15 (6)**（SPEC-E2 第 14 節）：(6) AC：**E2-5 AC(9) 增加 RT-D1**；E2-6、E2-7 不變；E2-1～E2-4 不重開
- **CL-E2-25 (2)**（SPEC-E2 第 14 節）：(2) **第一階段凍結的計畫是 `E2-AP-v3`**：CL-E2-15 (2) 的「分析計畫」與 (5) 的「第二階段的清單指向 v2」改讀為 v3；SPEC-E2 的 phase acceptance 記錄 v3 的 `plan_id` 與規則 T 雜湊。
- **CL-E2-25 (3)**（SPEC-E2 第 14 節）：(3) **不需要修改程式**：`manifest.py` 的 `plan_paths` 已接受 `experiments/e2/ANALYSIS_PLAN_v3.md` 對 `E2-AP-v3`；新的 `.md` 與 `tests/` 下的新測試都不在 EF-6 之內，所以 EF-6 與兩個 `prompts.py` 不變。
- **CL-E2-25 (5)**（SPEC-E2 第 14 節）：(5) Ticket E2-10 見下方第 6.9 節。
- **CL-E2-25 (6)**（SPEC-E2 第 14 節）：(6) **審查的路徑**：E2-10 的 R1（Ticket 的 audit）→ SPEC-E2 SIA 的 cycle 1 R2，範圍限 SIA-E2-01 與 E2-10 所改的檔（核對 v3 與 CL-E2-2～CL-E2-25 一致、第 62 行的矛盾已消除、G2-1 含 E2-9、E2-10，並以 `git diff --name-only` 證明 SIA 的 R1 subject 之後只多了 v3、它的測試與紀錄）→ DA 的 phase acceptance（含第一階段紀錄）。時程：E2-10 約一天、R1 與 SIA R2 各約半天，12/5 之前可以完成

## 5. 題庫、標準答案與 Pilot 的條件

SPEC-E2 第 14 節中影響題庫、標準答案與 Pilot 的 clarification，與 `DESIGN.md` §6.3 的 Pilot。OR-5 的題庫限制（CL-E2-4、CL-E2-9 (2)）在本檔第 3 節 OR-5，`rule3_table` 的讀法（CL-E2-7）在本檔第 3 節 OR-3。題目文字的條件（CL-E2-21 (3)、CL-E2-24 (1)）與凍結路線目錄的名稱（CL-E2-23 (3)）在本檔第 2 節 EA-3 之後。

- **CL-E2-6**（SPEC-E2 第 14 節）：**`oracle_confirmation` 案例的內部結構（RS-48-01）。** (1) 由 E2-4 在 `oracle.py` 定義並核對；`bank.py` 只檢查容器（`bank.py` 不能匯入 `oracle.py`），不修改。(2) 約束：每個案例恰有 `case_id`、`kind`、`input`、`expected`；`kind` 是封閉列舉，至少有 `rule3_scheme_a`、`rule3_scheme_b`、`time_invariance`、`oracle_fact`、`expected_status`（含 CL-E2-4 的休息案例）、`unknown_handling`、`number_consistency`；每種 `kind` 的 `input`、`expected` 有封閉的鍵集合與型別；`input` 中與題庫、標準答案、凍結資料檔、路線目錄、Profile、EA-1 相同的子結構以 `bank.py` 的對應檢查核對；`expected` 是人工驗算值，不由 Oracle 算出寫回；只含合成值，禁用鍵檢查照用。(3) `oracle.py` 提供 `confirmation_violations(cases)`；E2-3 的凍結腳本在執行案例之前呼叫它。(4) AC：E2-4 新增 AC(11)（該 record 第 2 節的文字）；E2-3 AC(6) 的「OR-8 的確認案例不符」讀作「結構不合格或結果不符」
- **CL-E2-8**（SPEC-E2 第 14 節）：**E2 的 Profile 必須有預設休息（RS-48-03）。** `default_break_interval_min`、`default_break_duration_min` 都不得是 `null`，必須是大於 0 的整數，格式層拒絕。依據：`null` 而 `rest_policy = default` 時 A3 追問 CQ-7（`planner/understand.py` 第 447～453 行），E2 不回覆追問，A3 的每一題都會是 `no_answer`；`hand_values` 與 CL-E2-4 也以有值的預設休息為前提。值仍由 acceptor 提供（B-E2-11）。AC：E2-2 新增 AC(10)；`test_bk7_profile_default_breaks_may_be_null` 改為證明拒絕
- **CL-E2-12**（SPEC-E2 第 14 節）：**Pilot 的凍結清單（C-1）。** Pilot 在 v1 的範圍內（`DESIGN.md` §6.3；EM-2、RN-1 已保留 `purpose = pilot`），現行的拒絕要改。格式不變，依 `purpose` 區分：(1) `pilot` 時 `bank` 與 `answer_key` 都指向同一個 `E2-PILOT-v<N>.json`，`file` 與 `sha256`（規則 T）相同；`formal` 照舊。(2) `counts` 以與 `bank.counts` 相同的定義從 Pilot 檔計算；BK-3 的題數限制不適用，代之以 `n_total = 3`；恆等式照舊。(3) `run_order` 是 Pilot 檔的 `P` 題號，依檔中的順序。(4) 以 `oracle.load_frozen_pilot` 讀檔；題目文字照樣通過送出前的檢查與長度限制；OR-4、OR-5 照用；OR-8 不適用（Pilot 檔沒有確認案例）。(5) 其他段與正式清單相同的規則；Pilot 之後調整提示、工具或設定時 EF-6 改變，正式清單之後另行凍結。(6) `pilot` 的清單一律不得寫進 `experiments/e2/freeze/`；真實 Pilot 清單的位置與 commit 屬 W-E2-PILOT（acceptor）。(7) AC：E2-3 新增 AC(11)，AC(6) 的位置拒絕另含 `pilot`；E2-5 新增 AC(11)（Pilot 的輸出標明「PILOT — not an E2 result」，不產生 H2）；E2-7 新增 AC(14)（`run --set pilot` 3 題 × 3 組，`purpose` 不符時在任何呼叫之前拒絕）
- **CL-E2-13**（SPEC-E2 第 14 節）：**沒有途經點的寫法（C-2）。** BK-6 的 `waypoints=None` 讀作「沒有途經點」：`routing` 路線在 `build_catalog` 與 `ResolvedRoute` 上唯一的寫法是每個路段方向一個空清單（`build_catalog` 與 `ResolvedRoute` 對 `routing` 路線拒絕 `None`）。現行實作（D-49-6）在契約內。v1 沒有騎士指定的休息，不需要途經點檢查點；BK-7 詞彙檔的途經點名稱只供 `PlaceVocabulary`，不作為 `build_catalog` 的途經點。AC：E2-7 新增 AC(13)（`resolve_route` 交給 A3 同一個每方向空清單的對應，A3 的 `catalog_version` 等於凍結的值）
- **CL-E2-22**（SPEC-E2 第 14 節）：**營業時間缺漏與 A3（C-2）。** (1) **AC(10) 的營業時間一項讀作**：營業時間的缺漏原樣交給 A3（不補預設值），A3 的規則 2 不是 PASS；而 A3 的候選規則 2 若是 UNKNOWN，投影對到 `station_hours`。依 RP-3，A3 從不在沒有營業時間資料的站安排加油，所以「A3 的規則 2 是 UNKNOWN」經 `planner.run` 無法產生；本 DA 在 AC(10) 的寫法超出產品的行為。#53 的兩個測試（`test_ac7_ac10_missing_station_hours_are_not_replaced_by_a_default`、`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`）**足夠**，不需要修正。(2) **差異是預期的**：OR-5 依 `DESIGN.md` §4.2 規則 2 的定義判定可以達成的最好狀態（OR-9：Oracle 套用策略的定義，不套用產品的規劃策略）；產品的 Planner 依 SPEC-001 7.8 只在有營業時間資料的站提出加油，是已接受的保守設計。需要加油而沿線只有沒有營業時間資料的站的題目，標準答案預期 `CONDITIONAL`（規則 2 UNKNOWN），A3 的答案會是 `INFEASIBLE` 的拒答：它計入 A3 的 Over-refusal Rate，`station_hours` 不在它的 `unknown_items`（UNKNOWN 處理不正確），但它不是提出計畫，不判定 Oracle 事實、不計入違規率。這是 E2 要量的行為之一，不修改 OR-5，也不修改產品。(3) W-E2-BANK 可以出這種題目，也可以不出；出題時，題庫紀錄寫明該題屬這一類，E2 的結果寫入 `DESIGN.md` §11 時（W-DOC-FINAL）必須揭露：「A3 不在沒有營業時間資料的加油站安排加油（SPEC-001 7.8），這類題目中 A3 的拒答計為過度拒答。」E2-5 的報告程式不修改
- **Pilot**（`DESIGN.md` §6.3「時程、Pilot 與預算」）：Pilot 使用 3 題獨立的開發測試案例，三組各跑一次（3 題 × 3 組）。這 3 題不屬於正式的 12–15 題，結果不計入 E2。

## 6. A2 與 A3 的整體流程差異（AP2-9；CR-01、GR-2～GR-4、CL-E2-19、CL-E2-20、知識庫）

SPEC-E2 第 5.2 節的 GR-2、GR-3、GR-4 與修改它們的 CL-E2-19、CL-E2-20，`DESIGN.md` §6.3 的 CR-01 三項，與 SPEC-E2 第 4.1 節的知識庫一列。

- **GR-2**（SPEC-E2 第 5.2 節）：**任務說明 TI**（Q-2）：三組共用同一段文字＝`DESIGN.md` §4.2 規則表中規則 1–5 的 PASS 與 UNKNOWN 條件、計畫狀態表、規則 2 的第 1–6 項與規則 3 的分類與範圍，自 commit `222666a` 的 `DESIGN.md` 逐字轉寫，**去掉括號中的「現況註記」**（它們是實作狀態與 repo 路徑，不是規則）；另加一句任務的陳述（依題目的路線與條件規劃一日行程）。TI 不含任何題目的答案或工具的數值。TI 是 `prompts.py` 的常數，以 EF-6 凍結
- **GR-3**（SPEC-E2 第 5.2 節）：**TI 的傳遞方式**：三組都把 TI 放在 system prompt 中的同一個位置（各組自己的 system 文字之後，以固定的分隔行接上）。A1、A2 的 system 文字是 `prompts.py` 中 E2 的常數。**A3 的產品提示不改**（`planner/llm/prompts.py`，TI-PLN-E2-1）：E2 以包裝 `AnthropicTransport` 的方式在每一次呼叫的 system 後接上 TI。依據：Q-2 要求三組收到相同的任務說明；把 TI 放進 A3 的行程描述會超過 `FREE_TEXT_MAX_CHARS = 1000` 並改變 UNDERSTAND 的輸入；修改產品的提示或 Planner 的介面則超出 E2。報告寫明 A3 的三個步驟都收到 TI。這是 TI-PLN-E2-1「同一組提示」的讀法：產品的提示原樣保留，另加三組共同的 TI
- **CL-E2-19**（SPEC-E2 第 14 節）：**TI 的段落邊界（RS-52-01）。** (1) TI ＝任務的一句，後接 `DESIGN.md`（`222666a`）§4.2 的下列 **8 段**，依原文順序、逐字、只去掉兩個括號的「現況註記」（規則 2 第 1 項的與規則 5 的）：**①**「符號：」一段（全文）；**②** 規則 1–5 的規則表（表頭至規則 5 列）；**③** 計畫狀態表（表頭至 `INFEASIBLE` 列，不含它前面的「**計畫狀態（PD-1 定案）。** 由 Validator……」一句）；**④**「**規則 2 的油量檢查。** 不預設滿油。」；**⑤** 規則 2 的第 1～6 項（不含第 7 項）；**⑥**「**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。」；**⑦** PoP 的分類表；**⑧** 其後的前 4 個條列（門檻是自訂的暫行設定；PoP 不代表降雨強度、不等於特報；最後 20% 的範圍；來回行程的範圍，方案 A）。(2) **不納入**：§4.2 的「現況」段；「期限：」一段（規則 1 已寫明來回行程檢查回到出發點的時間；其餘是介面名稱與出發錨點，E2 的路線不從出發錨點出發）；計畫狀態表前的一句（Validator 決定狀態，對沒有 Validator 的 A1、A2 不成立）；候選排序與「MVP 沒有即時路況來源」兩段（產品的流程與現況）；規則 2 第 7 項（工具的分工，A1 不適用）；規則 3 的第 5～9 個條列（官方危險道路、方案 A 的理由與比較、預報時段與鄉鎮的對應（含 SPEC-001 7.13 與 C3 的待驗證）、取不到預報時的 UNKNOWN、警特報屬 Should）——其中屬於判定的內容（取不到預報、對不到鄉鎮、超出涵蓋區間是 UNKNOWN，有高降雨機率路段時是 FAIL）已在 ② 的規則 3 列。(3) 依據：GR-2 列的概念（規則 1–5 的條件、計畫狀態表、規則 2 的第 1–6 項、規則 3 的分類與範圍）；① 是 ② 所用的 `ETA_typ`、`ETA_safe` 的定義，沒有它，規則 1 的自然語言定義對 A1、A2 不完整；④、⑥ 是 ⑤、⑦、⑧ 的引導句，屬同一段原文。(4) 現行的 7 段（`cf9b48e`）＝②～⑧，在契約內；**需要加上 ①**，置於任務的一句之後、② 之前。(5) AC：E2-6 AC(1) 的「`DESIGN.md` §4.2 的對應段落」讀作本條的 8 段
- **GR-4**（SPEC-E2 第 5.2 節）：**三組的做法**。**A1**：一次呼叫（`AnthropicTransport`），user 內容是題目文字、路線文字描述與結構化條件的文字列；輸出 EA-1 的 JSON。**A2**：E2 的工具 transport（`transport.py`，同一組常數，與 A1、A3 共用 `ledger_for(authorization)` 的同一個帳本），可用的工具是 T1 路線目錄摘要（凍結的路線目錄：各段長度與類別、檢查點的代號、種類與名稱、行程型態、折返點，**沒有座標**）、T2 ETA（`pace.compute_eta`，研究用配速表、出發時間、休息）、T3 暮光終（TL-1）、T4 加油站與營業時間（TL-2）、T5 油量（`sources.fuel`：出發油量、計畫加油的檢查點）、T6 路況事件（TL-3）；T7 天氣與 T8 知識庫是保留的位置，介面由 W-CON-WX、G-KB 定義（本 Spec 不定義其參數）；輸出 EA-1 的 JSON。**A3**：`planner.run.start_plan`，以凍結資料注入 `PlanContext`（RN-4）；輸出 `PlanResult`，`status_origin = validator`，再投影成 EA-1（EA-3）。A3 的工具輸出由主程式注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈（W-PLN-ACQ 尚未實作）；這符合 §6.3「主程式以工具輸出填入每個候選的數值」，報告揭露
- **CL-E2-20**（SPEC-E2 第 14 節）：**A2 的 system 文字不列舉資料的種類（R1-52-02）。** `A2_SYSTEM` 中「這一組可以呼叫這次請求所提供的工具，取得路線、時間、日照、加油站、油量與路況的資料與計算結果。」改為「這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。」其他文字不變。依據：`prompts.py` 在 12/5 凍結；D-9 允許之後加入天氣（T7）與知識庫（T8）的工具；列舉的句子在那時會不完整，而 CL-E2-16 (3) 要求加入 T7、T8 不必修改 `prompts.py`。AC：E2-6 AC(11) 增加「`A2_SYSTEM` 不列舉工具所提供的資料種類」
- **CR-01 第 1 項**（`DESIGN.md` §6.3「CR-01 造成的流程差異」）：規劃之前先做路線解析。E2 的三組都不從行程描述解析路線：路線由題目的路線代號給定，有工具的組別讀同一份凍結的路線。
- **CR-01 第 2 項**（`DESIGN.md` §6.3「CR-01 造成的流程差異」）：候選全數評估，不分批。A2 與 A3 的「相同的候選集合」指全部候選。
- **CR-01 第 3 項**（`DESIGN.md` §6.3「CR-01 造成的流程差異」）：說明以固定模板優先。A3 的輸出是固定模板加上通過規則 5 的補充說明；A2 沒有 Validator，輸出由語言模型撰寫，不經固定模板，也不經規則 5 的最終檢查。所以數字一致率與 UNKNOWN 處理正確率的差距包含模板的效果，報告時和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。
- **CR-01 之後**（`DESIGN.md` §6.3「CR-01 造成的流程差異」）：A2 與 A3 仍共用相同的路線快照、候選集合、工具與資料快照。

CR-01 第 3 項最後一句中數字一致率的部分，在 E2 v1 依 CL-E2-2 的 NC-D4 讀（本檔第 4 節 AP2-9；`decision-20261127-e2-number-consistency-qda.md` 第 4 節「與 F-2 兩句話的關係」）。

SPEC-E2 第 4.1 節（程式基線 `222666a` 的現況）：

| E2 需要的東西 | 現況 | 依據 | 對本 Spec 的意義 |
| --- | --- | --- | --- |
| 知識庫 | **沒有**（G-KB、W-PLN-KB BLOCKED） | §9.7 | A2 沒有知識庫工具，A3 的 `citations` 是空清單（AQ-E2-3） |

知識庫是 D-9 項目之一（本檔第 7 節 CL-E2-16 (1)）；它在第二階段之前沒有完成時的處理依本檔第 7 節的 CL-E2-17 (2)、(3)，AQ-E2-3 的原文在本檔第 0 節（CL-E2-17 (4)）。

## 7. 兩階段的凍結（D-7、D-9；CL-E2-15 (2)、(3)，CL-E2-16 (1)～(5)，CL-E2-17，CL-E2-25 (4)）

acceptor 的回答原文：D-7 「(B) 12/5 先凍結程式 (Recommended)」、D-9 「包含，可在 12/9 前完成 (Recommended)」，全文在本檔第 0 節。第一階段凍結的分析計畫是 `E2-AP-v3`（本檔第 4 節 AP2-10 的 CL-E2-25 (2)）；本節 CL-E2-15 (2) 與它的完整內容中的「分析計畫」依此讀。

- **CL-E2-15 (2)**（SPEC-E2 第 14 節）：(2) **兩階段的凍結**：第一階段（12/5 或之前）凍結 `experiments/e2/` 的程式與分析計畫、`planner/llm/prompts.py`、共用設定（`budget.py` 的 `MODEL`、`MAX_TOKENS`，`transport.py` 的 `EFFORT`，`manifest.py` 的 `SETTINGS`），`src/moto_copilot/` 的其他程式預設同時凍結（AQ-E2-4）；由 SPEC-E2 的 DA phase acceptance record 記錄 commit、`manifest.code_fingerprint` 的 EF-6 全部雜湊、計畫的 `plan_id` 與雜湊、`SETTINGS`，所以 SIA 與 phase acceptance 必須在 12/5 或之前。兩階段之間：提示與設定的檔案不得改變；EF-6 的其他檔案只能作錯誤修正，每一項有 DA 的 decision record；第一階段之後的 Pilot 只作 smoke test 與成本估算。第二階段（約 12/9）照 EM-1～EM-9 以不變的 `freeze_e2.py` 寫出清單（W-E2-FREEZE），另以 `manifest.code_fingerprint` 比較 `code.files` 與第一階段的紀錄，每個差異都要對應到錯誤修正的 decision record，提示與設定必須相同，否則不 commit、route 至 DA；E2-3 不改（自動化是可選的 TI-E2-2STAGE）。正式 E2 在 12/10–12/12（取代 P-10 的 12/8）。
- **CL-E2-15 (3)**（SPEC-E2 第 14 節）：(3) 第 4.4 節：G2-1～G2-3、G2-15a 屬第一階段；G2-5～G2-14、G2-15b 屬第二階段；G2-16 結束；G2-17 不變。
- **CL-E2-15 (2) 的完整內容：第一階段**（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (2)）：**第一階段（程式凍結，12/5 或之前）。** 凍結的對象是 E2 的程式、提示與設定（F-3）：`experiments/e2/` 下全部 `.py` 與分析計畫；`src/moto_copilot/planner/llm/prompts.py`；三組共用的設定（`budget.py` 的 `MODEL`、`MAX_TOKENS`，`transport.py` 的 `EFFORT`，`manifest.py` 的 `SETTINGS`）。`src/moto_copilot/` 的其他程式：依 `DESIGN.md` §9.3「12/5 之後不加功能」，**預設同時凍結**（見 (4) 的 AQ-E2-4）。紀錄的方式：**SPEC-E2 的 DA phase acceptance record 記錄第一階段**——受審 subject 的 commit、以 `manifest.code_fingerprint` 計算的 EF-6 全部檔案與雜湊、分析計畫的 `plan_id` 與規則 T 雜湊、`SETTINGS`。所以 SPEC-E2 的 SIA 與 phase acceptance 必須在 12/5 或之前完成；做不到時，Orchestrator 向 acceptor 回報時程，不由 Agents 調整。第一階段不寫出 E2 凍結清單，也不需要題庫或資料（`freeze_e2.py` 不變）。
- **CL-E2-15 (2) 的完整內容：兩階段之間**（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (2)）：**兩階段之間。** 提示與設定的檔案（上段列出者）**不得改變**（規則 T 雜湊相同）。EF-6 的其他檔案只能作錯誤的修正，每一項由 DA 以 decision record 寫明檔案、理由與對 E2 的影響；不得加功能。Pilot：第一階段之前完成的 Pilot 可以調整提示與設定；第一階段之後的 Pilot 只作 smoke test 與成本估算（驗收標準 6），不得據以調整（F-6）。
- **CL-E2-15 (2) 的完整內容：第二階段**（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (2)）：**第二階段（題庫與資料的凍結，約 12/9）。** 照 EM-1～EM-9 以 `freeze_e2.py` 寫出 `purpose = formal` 的 E2 凍結清單（W-E2-FREEZE），格式與腳本不變。W-E2-FREEZE 另加一步：以 `manifest.code_fingerprint` 比較清單的 `code.files` 與第一階段的紀錄，每一個差異都必須對應到上段的錯誤修正 decision record，提示與設定的檔案必須相同；不符時不 commit，route 至 DA。這一步由執行者以既有的公開函式完成並記在 worklog，**不需要修改 E2-3**。若之後要自動化，屬新的 work item（TI-E2-2STAGE），不重開 E2-3。
- **CL-E2-15 (2) 的完整內容：正式 E2**（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (2)）：**正式 E2**：依 D-7 在 12/10–12/12 執行（取代 P-10 的「最晚 12/8 開始」；題數不足仍依 P-10 明示未達）。
- **CL-E2-16 (1)**（SPEC-E2 第 14 節）：(1) **D-9 項目**：W-VAL-R3（規則 3 的產品判定）、W-CON-WX（天氣工具與逐段天氣）、G-SRC 的工具、知識庫（G-KB），以及把它們接到 E2 的程式——A2 的 T7（天氣）、T8（知識庫）與 A3 的規則 3／天氣提供者（TI-E2-T7、TI-E2-T8、TI-E2-R3，在 `experiments/e2/` 的 `tools.py`、`groups.py`、`runner.py`，以 SPEC-E2 的新版本 derive）。
- **CL-E2-16 (2)**（SPEC-E2 第 14 節）：(2) **第一階段的範圍**改為：提示與設定——`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py` 位元相同，`MODEL`、`MAX_TOKENS`、`EFFORT`、`SETTINGS` 的值相同——在 12/5 凍結，之後不得改變，D-9 也不例外；`experiments/e2/` 與 `src/moto_copilot/` 的其他程式在第一階段記錄指紋（CL-E2-15 (2) 的紀錄不變），之後只有兩種修改：錯誤修正（DA 的 decision record，CL-E2-15）與 D-9 項目的實作。D-9 項目不受「12/5 之後不加功能」限制，但必須在第二階段之前完成。
- **CL-E2-16 (3)**（SPEC-E2 第 14 節）：(3) **D-9 項目的條件**：每一項是有自己 derivation 的 work item，Ticket 經 independent audit 結案（必要時 SIA 與 phase acceptance）；它的 derivation 列出會修改的檔案；**不得修改 FM-6 的 16 個檔**（E1 Lite 的正式執行依 D-4 進行，讀取保留行程之後不能重新凍結 E1）；不得修改提示與設定的檔案——A2 的 T7、T8 只以 `tools.py` 的工具定義（經 API 的 `tools` 參數）加入。為此 **E2-6（實作中）新增 AC(11)**：「A1、A2 的 system 文字與 TI 不列舉個別工具的名稱或數目；工具只經 API 的 `tools` 參數提供；之後加入 T7、T8 不需要修改 `prompts.py`。測試：`prompts.py` 的文字中不出現 T1～T6 任一工具的名稱。」
- **CL-E2-16 (4)**（SPEC-E2 第 14 節）：(4) **第二階段要核對的**（W-E2-FREEZE，在 CL-E2-15 的比較步驟中）：清單的 `code.files` 與第一階段紀錄的每一個差異，都必須對應到 (a) 錯誤修正的 decision record，或 (b) 一個 D-9 項目的 work item，而且該檔在它的 derivation 中、它的 Ticket 已經以 independent audit 結案（worklog 引用 audit record 的路徑）；提示與設定的檔案與值相同；FM-6 的 16 個檔不變；A3 需要的規則 3 與天氣提供者存在（否則 `run` 依 RN-6 拒絕，W-E2-FREEZE 不 commit）。D-9 項目的指紋只在第二階段進入凍結清單（EF-6），第一階段的紀錄不需要包含它們。任一項不成立時不 commit，route 至 DA。
- **CL-E2-16 (5)**（SPEC-E2 第 14 節）：(5) D-9 項目在第二階段之前沒有完成時，第二階段不進行，Orchestrator 向 acceptor 回報時程；Agents 不自行調整。G2-10、G2-17（AQ-E2-3）依 D-9 改為「在第二階段之前完成」。
- **CL-E2-17 (1)**（SPEC-E2 第 14 節）：(1) D-9 回答的是「相關工作」**可以**在 12/5 之後、第二階段之前完成（AQ-E2-4），沒有回答知識庫**沒有完成時**怎麼辦；那是 AQ-E2-3，仍是 acceptor 的問題。CL-E2-16 (5) 的「D-9 項目在第二階段之前沒有完成時，第二階段不進行」等於替 AQ-E2-3 選了 (B)，超出本 DA 的權限；本條更正：(5) 的那一句只適用於 **W-VAL-R3、W-CON-WX 與 G-SRC 的工具**（沒有它們 A3 不能執行或凍結資料無法取得，RN-6、BK-5），以及 A2 的 T7 與 A3 的規則 3／天氣提供者的接線。
- **CL-E2-17 (2)**（SPEC-E2 第 14 節）：(2) **知識庫（G-KB）與 A2 的 T8**：D-9 允許在第二階段之前完成；第二階段時若它們沒有完成並經 independent audit 結案，第二階段在 AQ-E2-3 有回答之前不進行，Orchestrator 在第二階段之前向 acceptor 提出 AQ-E2-3（原文見下）；知識庫已完成時 AQ-E2-3 不需要提問。
- **CL-E2-17 (5)**（SPEC-E2 第 14 節）：(5) AC：E2-8 的 AC(4) 讀作含本條；E2-5～E2-7 不變
- **CL-E2-16 (6)**（SPEC-E2 第 14 節）：(6) **AC**：E2-6 新增 AC(11)；E2-8 依第 6.8 節（含 D-9 與本條）；E2-5、E2-7 不變；E2-1～E2-4 不重開

**改讀後的凍結條件。** SPEC-E2 第 4.4 節的條件（狀態與 authority 兩欄不轉寫，本檔第 0 節第 3 項）：

| # | 條件 | 本 Spec 能否以合成資料完成 |
| --- | --- | --- |
| G2-1 | E2-1～E2-7 依 orch-default §7 結案；SPEC-E2 的 SIA closure 與 DA phase acceptance | **可以** |
| G2-2 | 分析計畫 `E2-AP-v1` 寫定並以 commit 記錄日期（E2-1） | **可以** |
| G2-3 | 任務說明、A1／A2 的提示、三組的設定寫定（E2-6；以 EF-6 凍結） | **可以**（以 Pilot 調整的部分除外） |
| G2-4 | Oracle 的合成確認：PASS、FAIL、UNKNOWN 各至少一例，人工驗算值寫入確認案例（OR-8） | **可以** |
| G2-5 | 路線端點：公開地標（不是騎士的出發錨點）的名稱與座標（B-E2-7） | 不可以 |
| G2-6 | 凍結的路線快照：對公開的路線服務送出真實請求、通過國道檢查（B-E2-8），另以獨立於工具的來源核對國道（OR-7） | 不可以 |
| G2-7 | 凍結資料檔：暮光終、加油站快照與營業時間、路況事件（模擬）（BK-5） | 不可以（格式可以） |
| G2-8 | 真實預報的凍結（`N_weather_real` ≥ 9 題需要）與 Oracle 的預報表（W-E2-WX） | 不可以 |
| G2-9 | 題庫紀錄中的路段對應鄉鎮（W-E2-TOWN：獨立腳本＋人工核對） | 不可以 |
| G2-10 | A3 的規則 3 與 A2 的天氣工具的產品實作（W-VAL-R3、W-CON-WX） | 不可以 |
| G2-11 | Pilot（3 題 × 3 組；成本估算有紀錄） | 程式可以；執行不可以 |
| G2-12 | 研究用配速表的讀取：標準答案中依賴 ETA 的人工驗算值（BK-4 的 `hand_values`）與 Runner 的 `verify_freeze` | 不可以 |
| G2-13 | Rider Profile 與詞彙檔的值（BK-7） | 不可以 |
| G2-14 | 題庫內容 12–15 題與標準答案（W-E2-BANK），在規則定案之後撰寫 | 不可以 |
| G2-15 | E2 凍結清單產生並在 12/5 前 commit（W-E2-FREEZE） | 不可以 |
| G2-16 | 真實行程題（W-E2-REAL）與封存資料中 E2 的部分（G-13） | 不可以 |
| G2-17 | 知識庫在凍結時不存在時的處理 | — |
| G2-18 | 凍結 commit 對外可查 | — |

依兩階段的改讀（`decision-20261127-e2-aq-answers-qda.md` 第 2 節 (3)）：

| # | 改讀 |
| --- | --- |
| G2-2、G2-3 | 屬第一階段。G2-2 的分析計畫改為 `E2-AP-v2`（E2-8）；G2-3 的提示與設定在第一階段凍結 |
| G2-1 | 第一階段的前提：E2-1～E2-8 結案、SPEC-E2 的 SIA closure 與 phase acceptance（含 (2) 的第一階段紀錄），12/5 或之前 |
| G2-4 | 不變（E2-4 已結案） |
| G2-5～G2-14 | 屬第二階段；期限由 12/5 改為第二階段（約 12/9）。它們的授權狀態依 acceptor 2026-11-27 的 D-1～D-5 已改變；各 work item 的子額度、明確路徑與網路請求由之後的 derivation 寫定，本條不重寫 |
| G2-11 | Pilot：依 (2) 的兩階段之間規則 |
| G2-15 | 分成 **G2-15a**（第一階段的紀錄：SPEC-E2 phase acceptance record，12/5 或之前）與 **G2-15b**（E2 凍結清單與它的 commit，第二階段；含 (2) 的比較步驟） |
| G2-16 | **結束**（D-6） |
| G2-17 | 不變：AQ-E2-3 仍待 acceptor |

G2-1 依下面的 CL-E2-25 (4)，它改讀上表 G2-1 一列的「E2-1～E2-8 結案」；G2-2 一列的 `E2-AP-v2` 依本檔第 4 節 AP2-10 的 CL-E2-25 (2) 讀作 `E2-AP-v3`。G2-10 另依上面的 CL-E2-16 (5)；G2-17 依下面的 CL-E2-17 (3)，它取代 CL-E2-16 (5) 對 G2-17 的改讀。G2-18 沒有改讀。

- **CL-E2-25 (4)**（SPEC-E2 第 14 節）：(4) **G2-1 改讀**：第一階段的前提是 E2-1～**E2-10** 結案（含 CL-E2-24 的 E2-9 與本條的 E2-10）、SPEC-E2 的 SIA closure 與 phase acceptance（含第一階段紀錄），12/5 或之前。

- **CL-E2-17 (3)**（SPEC-E2 第 14 節）：(3) G2-17 讀作「AQ-E2-3 待 acceptor，只在知識庫於第二階段之前沒有完成時才需要回答」；CL-E2-16 (5) 對 G2-17 的改讀由本條取代。

- **第 4.4 節的前言**（SPEC-E2 第 4.4 節）：**BLOCKED 的項目不得以合成資料、Spike、C3 或 Pilot 的數字冒充**；以合成資料產生的 E2 凍結清單不得放進 `experiments/e2/freeze/`（EM-9）。

## 8. 用語

- **E-7**（SPEC-E2 第 6.0 節）：用語：程式說明、輸出、測試名稱與 worklog 不把保守估計稱為 P90 或任何百分位數；不把降雨機率 ≥70% 寫成官方警特報；不宣稱個人配速比 Google Maps 或一般導航準；不把任何啟發式門檻（含 GR-1 的 10 次、BK-5 的路況設定）描述為已驗證；隱私的說明不宣稱檔案只留在使用者的電腦上；不把 Spike、C3、Pilot 或合成資料的數字寫成 E2 的結果；Oracle 的獨立性依 OR-9。
