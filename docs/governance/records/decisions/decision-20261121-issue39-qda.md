# Decision record — Issue #39（APP-1）R1 的 routing signals RS-39-01～RS-39-04，與 OBS-1、OBS-2 的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue39-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md`），#39 R1（`Verdict: PASS`）之後、APP-2 之前；HEAD `93b5bdb` |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-APP v1（`derivation-spec-app.md` DD-APP-3、DD-APP-5、BE-1、BE-4、SS-1、RS-6、RS-13、§4.10 TX-APP-STATION） |
| 讀過的證據 | `docs/governance/records/audit/issue-39-c1-r1.md` 全文（R1，Claude path，`Verdict: PASS`，SHA-256 `464d49946ef80d100430dfa48f44f45b2df35b29956ed9ccafe40c585f734056`；第 5 節 C-1～C-8、第 6 節 OBS-1、OBS-2、第 7 節 RS-APP1-1～4）；`docs/governance/records/worklog/issue-39.md` 第 5 節 D-1～D-3、D-6 與第 11 節 C-1～C-8；`app/mtc_app/backend.py` 第 1～200 行；`src/moto_copilot/planner/assemble.py` 第 685～708 行（`rule5_gate`）；`src/moto_copilot/pace/table.py` 的 `tercile_thresholds`、`classify`、`category_scheme`；`src/moto_copilot/routes/segmenting.py` 的 `parse_category_scheme`；`src/moto_copilot/plan/texts.py` 的 `checkpoint_label`；`docs/spec/SPEC-001-plan-schema.md` 4.10；`prototype/index.html` 的 `fuelTable`（第 599～606 行）；`docs/ui/UI_CR01_DELTA.md` §8 的加油安排列；`derivation-spec-app.md` 全文 |
| **結論** | **RS-39-01**：BE-4 是 DD-APP-3 的例外，只限 `app/mtc_app/backend.py` 自 `moto_copilot.pace` 匯入 `timed_rows` 與 `classify`；`curv-tercile-<N>-<N>`（各 1～4 位數）以外的寫法 fail closed，可以接受（CL-APP-1）。**RS-39-02**：RS-6 是本 DA 的寫錯，與已接受的 SPEC-001 4.10、AS-4 衝突；改為「模板是 `explanation.text`；`attached` 時在它之後另外顯示 `planner_text` 與「Planner 的補充說明」」，刪除程式錯誤的那一句（CL-APP-2）。**RS-39-03**：BE-1 加入 `now() -> datetime`（有時區）；`ProductBackend.now()` 回傳目前的 `+08:00` 時間，可以接受（CL-APP-3）。**RS-39-04**：v1 接受 TX-CPLABEL 的標籤「加油站（{checkpoint_id}）」；站名需要後端新增欄位，屬新的 work item，不在 APP-3；同時把 RS-13 的欄位對齊 G3 的「原表格」（CL-APP-4）。OBS-1：寫明為已知例外（CL-APP-5）。**APP-1 不需要程式修改，不需要 R2**；只有一項 record-only 的 worklog 更新（R-39-1）。不改變 accepted 語義、acceptor 已確認的文字或 G3；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

Bindings 第 3.2 節的 E-DA (D2) 是「本 DA 對同一問題的先前決定已被 FA ruling 或經 route 的 Reviewer **finding** 以證據推翻或實質爭議」。R1 的四項都是 routing signal，R1 明寫「不是 finding」，verdict 是 PASS。其中 RS-39-02 的證據確實顯示本 DA 的 RS-6 寫錯了；但它不是兩個合理設計之間的爭議，而是 derived contract 與已接受的上游（SPEC-001 4.10、已 phase-accepted 的 AS-4）不一致，修正只有一種讀法，本 DA 同意 R1 的事實。其他三項是本 DA 沒有寫到的缺口（RS-39-01、RS-39-03）或依 Spec 的欄位只有一種做法的事項（RS-39-04）。所以不成立 (D2)；(D1) 也不成立（第 2 節各項都能以現有證據裁決）。

## 2. 裁決

### 2.1 RS-39-01（C-1；OBS-2）：`mtc_app/backend.py` 匯入 `pace`

**事實（獨立核對）。** BE-4 指定 `profile_summary_from` 在 `mtc_app/backend.py`、以 `pace.timed_rows(rows, header["trip_ids"])` 計算，並逐類別核對計時路段數等於配速表的 `n_segments`。`timed_rows` 只篩選，不分類；配速表的 `n_segments` 是 `build_pace_table` 以表頭 `category_scheme` 的門檻、經 `pace.classify` 重新分類的結果（`pace/table.py` 第 110～119 行）。DD-APP-3 的 `mtc_app` 允許清單沒有列 `moto_copilot.pace`，也沒有把它列為禁止。這是本 DA 在同一份 record 中的不一致：BE-4 是後寫的、更具體的規定。

**裁決。**
1. **BE-4 是 DD-APP-3 的例外**，範圍只限 `app/mtc_app/backend.py`，只限 `from moto_copilot.pace import timed_rows, classify`。`mtc_app` 的其他模組不匯入 `moto_copilot.pace`。E-8 的 AST 白名單照此寫（APP-1 已這樣實作）。
2. **`classify` 包含在例外內。** 它是配速表本身使用的分類函式；用它重新分類，是讓逐類別的計數與 `n_segments` 一致而不重寫分類邏輯的唯一做法（重寫一份會造成兩份規則）。替代方案（呼叫者傳入分類後的計數；把 `profile_summary_from` 移到 `mtc_demo`）都不採用：前者把核對交給呼叫者、失去 BE-4 的一致性檢查；後者使正式入口之後（G-ING／W-APP-CONF）沒有同一份函式可用。
3. **只接受 `curv-tercile-<c1>-<c2>`（各 1～4 位數的 ASCII 整數），其他寫法以固定訊息的 `ValueError` 拒絕：可以接受。** `pace.category_scheme` 是唯一的產生者，只產生這個格式；門檻是 5 的倍數的曲率（deg/km），四位數的上限在 v1 的合成資料上足夠；超過時是 fail closed（不顯示錯誤的摘要），不是錯誤的結果。之後接上真實配速表時，W-APP-CONF 或 G-ING 核對真實表頭的門檻在這個範圍內，必要時改用 `routes.parse_category_scheme` 的同一套規則（TI-APP-CONF-1 增列；R-39-CONF-1）。
4. 執行期沒有新的暴露：`moto_copilot.planner.run` 本來就經 `planner.evaluate` 載入 `moto_copilot.pace`（R1 K13、worklog C-6）。

### 2.2 RS-39-02（C-2）：RS-6 的說明切分

**事實（獨立核對）。** `planner/assemble.py` 第 702～706 行：`final = template_text + (attached or "")` 只用在 `final_output` 的規則 5 檢查；回傳的 `explanation` 是 `{"text": template_text, "planner_text": attached, "planner_text_status": status, …}`。SPEC-001 4.10：`text` 是「由固定模板組成」的說明，`planner_text`「通過規則 5 才有值，顯示在 `text` 之後」，`rule5` 檢查的是「`text` 加上附加的 `planner_text`」。RS-6 卻寫「`attached` 時 `explanation.text` 必須以 `planner_text` 結尾」，並把不以它結尾的情形當成程式錯誤——這是本 DA 把 AS-4「通過才附加在模板之後」誤讀成回傳欄位的內容。照字面實作，每一個 `attached` 的結果都會成為 TX-APP-INTERNAL（R1 以 `test_concern_rs6_…` 證明）。

**裁決：RS-6 改為下列內容（CL-APP-2）。**
- 說明區先顯示 `explanation.text`（固定模板）。
- `planner_text_status == "attached"` 時，在它之後顯示 `explanation.planner_text`，下方 `st.caption("Planner 的補充說明")`。
- `rejected` 或 `not_generated` 時只顯示 `text`，沒有任何提示。
- 刪除「`attached` 而 `text` 不以 `planner_text` 結尾是程式錯誤（ER-1）」這一句。不另設一致性檢查：`planner_text` 與 `planner_text_status` 的一致性已由 `plan.validate_plan_response` 在後端（AS-7）保證，介面不重複判定（DD-APP-4）。
- `explanation.citations` 的顯示不變。

這把 RS-6 對齊已接受的 SPEC-001 4.10 與 AS-4，是本 DA 自己的 derived contract 的更正（治理 §5.3 第 2 類）；「Planner 的補充說明」是 DELTA §9 已確認的文字，不變。APP-3 還沒有開始，沒有既有實作要返工。

### 2.3 RS-39-03（C-3a；C-3b）：BE-1 的時間來源

**裁決（CL-APP-3）。** BE-1 的 `AppBackend` 協定加入 `now() -> datetime`，回傳有時區的時間；SS-1 的「`now` ＝ 後端的時間來源」就是 `backend.now()`。`ProductBackend.now()` 回傳目前的 `+08:00` 時間（`datetime.now(timezone(timedelta(hours=8)))`），可以接受：它不讀環境變數或設定，v1 也不會用到（規劃在 readiness 停止）。`DemoBackend.now()` 回傳 DM-6 的 `clock()`。這補上 SS-1 與 DM-6 已經預設、BE-1 漏寫的方法，不改變任何判定。

**C-3b**（`ProductBackend.form_extras()` 回傳兩個欄位都是 `None` 的 `FormExtras`）：同意 R1，在契約內；BE-5 的「正式入口 v1 一律 `None`」指兩個欄位。

### 2.4 RS-39-04（C-4）：加油安排的檢查點標籤

**事實（獨立核對）。** SPEC-001 4.7 的 FuelCheckpoint 沒有站名，也沒有站的參照；SPEC-001 §8 規定加油安排的資料來源是「推薦候選的 `fuel_plan`」；PlanResult 中沒有其他欄位能把 `checkpoint_id` 對到站名（路線目錄的紀錄不在結果中）。站名只出現在說明的模板（S4，CL-PLN-4）與 `change_summary` 中。`plan.texts.checkpoint_label(None, "fuel_station", checkpoint_id)` 是 SPEC-CON 的 TX-CPLABEL：沒有名稱的加油站寫成「加油站（{checkpoint_id}）」。G3 原型的加油安排以模擬的站名顯示檢查點；DELTA §8 寫加油安排沿用「原表格」，再加一欄「去程／回程」。

**裁決（CL-APP-4）。**
1. **v1 接受 TX-CPLABEL 的標籤。** 檢查點欄一律以 `checkpoint_label(None, kind, checkpoint_id)` 組成：起點、折返點、終點是類型名稱，加油站是「加油站（{checkpoint_id}）」。這是 SPEC-CON 已接受的標籤格式，也是 SPEC-001 §8 的欄位能給的唯一內容；它不是 G3 的變更——G3 原型的站名是模擬資料，G3 文件與 DELTA 都沒有規定站名欄，凍結的是表格本身。檢查點代號由快照的雜湊組成，不是位置資訊（H-2）。推薦候選有計畫加油站時，說明區的模板（S4）已以站名指名它們。
2. **要在加油安排顯示站名，需要後端在 FuelCheckpoint 提供名稱**（SPEC-CON 的 Schema 與 SPEC-VAL FU 的輸出、`planner` 的組裝都要改），會修改已 phase-accepted 的 `plan/`、`sources/`、`planner/`。那是**新的 work item**，不是 APP-3 的範圍，也不是完成 OC-1 所必需（記為 TI-APP-FUELNAME-1，owner DA；它不改變 accepted 語義，開始前由 DA derive，依 SPEC-PLN phase acceptance §6「PLN 產物的變更控管」）。
3. **RS-13 的欄位對齊 G3 的「原表格」**（DELTA §8 的「原表格」指 G3 原型的表）：表格說明（G3 文字）「加油安排。安全保留油量 {reserve_pct}%，來自 Rider Profile。」（`fuel_plan.reserve_pct` 以 `fmt_pct` 代入；`None` 時這一句不顯示）；欄：「檢查點」（第 1 點）、來回行程時「去程／回程」（RS-13 原規則）、「抵達時段」（`fmt_time(arrival_typ)`–`fmt_time(arrival_safe)`；任一是 `None` 時「—」）、「抵達時剩餘油量」（`fmt_pct(fuel_on_arrival_pct)`，`fuel_on_arrival_l` 不是 `None` 時加「（{fmt_liters} 公升）」；`None` 時「—」）、「補油安排」（`refuel_planned` 為真時「加油」，否則「不加油」）、「站點營業狀態」（TX-APP-STATION）。TX-APP-STATION 的 `NOT_APPLICABLE` 由「—」改為 G3 原型的「不適用」；其他三個值不變。「補油安排」不沿用原型的「加滿」：補油量的語義由 SPEC-VAL 的 FU 規則決定，介面不另外陳述加多少。
4. CR-C4「去程與回程都經過的加油站出現兩次」在 `fuel_plan` 的內容範圍內成立：`fuel_plan.checkpoints` 依 SPEC-VAL FU-1 只列起點、計畫加油的加油站、折返點與終點，所以同一座站在兩程都計畫加油時出現兩次。介面不另外列出沒有計畫加油的站（那需要 `fuel_plan` 以外的資料）。APP-3 AC(8) 不變。

### 2.5 OBS-1、OBS-2

- **OBS-1**（標準函式庫 `tempfile` 第一次決定暫存目錄時，在系統暫存目錄建立並立即刪除的探測檔）：它是 DM-2 指定的 `tempfile.mkdtemp` 本身的行為，不是 app 的寫入，不含資料，不在 repo 內。DD-APP-5「示範後端的合成快照目錄是唯一例外」指 app 自己的寫入；寫明為已知例外（CL-APP-5）。APP-4 或 SIA 若要證明「沒有其他寫檔」，以 `sys.addaudithook` 觀測 `open` 與 `os.open`，並把這個探測檔列為已知例外（R-39-APP4-1）。APP-1 不需要修改。
- **OBS-2**：併入第 2.1 節第 3 點。

## 3. 必要的 deltas

### 3.1 #39（APP-1）

**不需要程式或測試的修改，不需要 R2。** APP-1 的實作已符合 CL-APP-1（匯入的範圍與 fail closed 的 scheme）與 CL-APP-3（`now()`）；CL-APP-2、CL-APP-4 只影響 APP-3；CL-APP-5 只是說明。

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-39-1 | worklog：C-1～C-4 的處置改為「DA 已裁決」並引用本 record（C-1 → CL-APP-1；C-2 → CL-APP-2；C-3 → CL-APP-3；C-4 → CL-APP-4）；OBS-1、OBS-2 記為 tracked 並引用 CL-APP-5、CL-APP-1。這是 record-only 的更新（orch-default §7 P7），不改變受審 subject 的 identity | `docs/governance/records/worklog/issue-39.md` |

### 3.2 之後的 Tickets（依 TI-CON-PLN-R29，放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-39-APP2-1 | APP-2 | SS-1 的 `now` 一律取自 `backend.now()`（CL-APP-3）；不在頁面程式中另外讀時鐘 |
| R-39-APP2-2 | APP-2 | E-8 的 AST 白名單：`mtc_app` 中只有 `backend.py` 可以匯入 `moto_copilot.pace`，而且只限 `timed_rows`、`classify`（CL-APP-1）；`page.py`、`session.py`、`form.py`、`texts.py` 不匯入它 |
| R-39-APP3-1 | APP-3 | RS-6 依 CL-APP-2 實作；AC(4) 讀成：`attached` 時畫面依序有 `explanation.text`、`planner_text` 與「Planner 的補充說明」；`rejected` 時畫面上沒有被拒絕的文字（不在 `explanation`）、沒有任何提示 |
| R-39-APP3-2 | APP-3 | RS-13 依 CL-APP-4 實作（欄位、表格說明、標籤、TX-APP-STATION 的「不適用」）；畫面上的加油站標籤等於 `checkpoint_label(None, "fuel_station", checkpoint_id)`；不從 PlanResult 以外的地方取站名 |
| R-39-APP4-1 | APP-4 | 若陳述「app 沒有其他寫檔」，以 `sys.addaudithook` 觀測 `open` 與 `os.open` 的寫入，並把 `tempfile` 的探測檔列為已知例外（CL-APP-5）；否則不作這個陳述 |
| R-39-CONF-1 | W-APP-CONF／G-ING（tracked，加入 TI-APP-CONF-1、TI-APP-ING-1） | 接上真實配速表時核對表頭的 `category_scheme` 在 CL-APP-1 的範圍內；必要時改用與 `routes.parse_category_scheme` 相同的規則；屆時以騎士的真實資料核對需要 acceptor（RB-7） |

## 4. Clarifications（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-1～CL-APP-5，內容如第 2 節；完整的表在該節。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 都不變）。CL-APP-1、CL-APP-3 補上 SPEC-APP 自己的不一致與缺口；CL-APP-2 把 RS-6 更正為已接受的 SPEC-001 4.10 與 AS-4；CL-APP-4 依 SPEC-001 §8 與 SPEC-CON 的 TX-CPLABEL 決定標籤，並把 RS-13 對齊 G3 的原表格。都屬治理 §5.3 第 2 類。
- **不改變 acceptor 已確認的文字或 G3 Frozen Baseline**：「Planner 的補充說明」照 DELTA §9；加油安排的表格說明與「不適用」照 G3 原型逐字使用（不修改原型）；TX-APP-STATION 是 (DA) 文字。
- **不需要 acceptor。** 站名的新 work item（TI-APP-FUELNAME-1）由 DA 在需要時 derive，不是 acceptor 的保留事項。
- **Escalation：沒有**（第 1 節）。
- **不觸及 FM-6**（只讀 `pace/table.py`；沒有修改）。

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git rev-parse --short HEAD`（`93b5bdb`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；R1 record 的 SHA-256（與派工給的 `464d4994…4056` 相同）；限定在 `docs/`、`src/`、`app/`、`prototype/` 的搜尋與閱讀。沒有執行 pytest（本 record 沒有修改程式）。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、GitHub、API 或 LLM 請求；沒有修改程式、測試、worklog、run record、`docs/spec/`、`docs/ui/`、`prototype/` 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS-39-01～04): BE-4 是 DD-APP-3 的例外（只限 `mtc_app/backend.py` 的 `pace.timed_rows`、`classify`；`curv-tercile` 以外 fail closed）；RS-6 更正為「模板是 `text`，`attached` 時另顯示 `planner_text` 與「Planner 的補充說明」」；BE-1 加入 `now()`；加油安排接受 TX-CPLABEL 的標籤、欄位對齊 G3 原表格，站名屬新的 work item；APP-1 不需要程式修改與 R2（只有 record-only 的 R-39-1）；不改變 accepted 語義、已確認的文字或 G3；不需要 acceptor；沒有 escalation。
