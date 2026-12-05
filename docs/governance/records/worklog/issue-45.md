# Worklog — Issue #45（DOC-3）：Results 與 Limitations

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-3（GitHub Issue #45），SPEC-DOC v1 的第三張 Ticket，cycle 1 |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-doc.md` 第 3 節；OC-1 第六個 Formal run） |
| Run | `docs/governance/records/run/run-20261126-oc1-run6.md`（本 Executor 沒有修改、沒有 stage 這份 run record；工作期間它在工作目錄中有不是本 Executor 的未暫存修改，維持原樣） |
| 高風險類別 | **H-3**、**H-2**（SPEC-DOC §6.3） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；兩個 routing signals 交 Design Authority，見第 10 節）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run6-doc`，HEAD `bd1976e09051170fb573803be9b928375f3cadb1`。`git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage）。`DESIGN.md` 在 HEAD 與 DOC-2 的受審 subject `b52525c` 相同（之後只有 record-only commits） |
| 程式基線 | `9cc4773`。程式的核對以 `git grep`／`git show 9cc4773:<path>` 讀取 |
| 日期 | 2026-11-26（工作跨到 2026-11-27 的本機時間；文件中的現況日期依 SPEC-DOC 寫 2026-11-26） |

## 1. Contract reference

- **Ticket**：Issue #45 的內文，派工交付的副本 `issue6-doc-3-body.md`（在派工者的暫存目錄，不在 repo 內）。本 Executor 重算 SHA-256 為 `4a037a775fb857a0ff4e8faff6ac3b2b6028237efb7a0390878cbf8cb9c5a4d2`，與派工所記相同。內文＝SPEC-DOC §6.0 全文＋§6.3 全文＋引用行。沒有呼叫 GitHub。
  - 內文末行寫「第 4 節」；DA 決定在 derivation **第 5 節**（已知的轉錄錯誤，run record 事件 10；`decision-20261126-issue43-qda.md` 的 C-7、R-43-ORCH-1）。本工作以第 5 節讀取。
- **Spec**：SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`，全文讀過：第 4 節（boundary、現況、可以與不可以寫成現況的）、第 5 節（DD-DOC-1～5、ST-1～8、DD-DOC-4、WD-1～6）、第 6.0、6.3 節、第 7～9 節（第 9 節歸 DOC-3 的 tracked items）、§14 的 **CL-DOC-1～CL-DOC-5**。
- **Ticket 建立後追加的 requirements**（TI-CON-PLN-R29：在派工 pack 中，不改寫 Issue）：
  - `decision-20261126-issue43-qda.md` 第 4 節：**R-43-DOC3-1**（E-4 依 CL-DOC-2：§11、§12 以外的命中歸第三類，不修改）、**R-43-DOC3-2**（§12 引用 §9.3 的計畫或狀態時以 §9.7 為現況）。
  - `decision-20261126-issue44-qda.md` 第 4 節：**R-44-DOC3-1～R-44-DOC3-4**；範圍與 AC 另依 **CL-DOC-4**——§11、§12、Change Log 之外只允許兩處：§4.2 規則 2 第 1 項在「沒有提供時 Planner 追問」之後的括號現況註記（原句逐字保留）、§4.3 Plan 列「本專題（MVP）」欄的改寫。其他同類的不一致：停止並 route 至 Design Authority，不修改。
- **依賴**：DOC-1（#43）已結案；§9.7 的位置與 ST-\* 以它為準。DOC-2（#44）已結案；本 Ticket 沒有修改它的區段（§4.3 的 Plan 列是 CL-DOC-4 改分配給 DOC-3 的例外）。
- **上位**：OC-1 §2.1 第 6 項、AB-12（「Results 只寫真實執行所得，未執行者標 NOT RUN」）、AB-4、AB-10；root `CLAUDE.md` 的私有資料、憑證、誠信與用語規則；Bindings m7。
- **派工的追加限制**：只改上列區段與本 worklog；不改 `README.md`、其他 `DESIGN.md` 區段、上位文件、G3、FM-6、程式、測試、`CLAUDE.md`、`AGENTS.md` 與其他 record；數字逐字取自紀錄（WD-6）；E1 Lite、E2 NOT RUN；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `ac6d595d04707e052`（session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`；`agent-ac6d595d04707e052.meta.json` 的 `agentType` 是 `gov-executor`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀 `subagents/agent-ac6d595d04707e052.jsonl`，撰寫本節時 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，150 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。所有讀取、核對與修改由本 Executor 自己完成。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改的區段**：§11（前言、E1 Lite 與 E2 列、新增「技術檢查」小表與一句歷史說明）；§12（既有 12 列的現況更新、新增 15 列）；§13 Change Log 表尾一列；CL-DOC-4 的兩處（§4.2 第 314 行、§4.3 第 345 行）。

**沒有修改**：§11 的 E3、E4 列；§12 既有的 19 列與 Future Work 一行；§4.2 第 314 行以外的每一行與第 1 項的原文；§4.3 Plan 列以外的列與 DOC-2 的現況說明；§1、§2、§3、§3.1、§4.1、§5～§10、§13.1～§13.5 與 Change Log 既有列；`README.md`；程式、測試、`experiments/`、FM-6 的 16 個檔與 `ANALYSIS_PLAN.md`；`docs/spec/`、G3、上位文件、治理檔案與其他 records。沒有新增圖片、腳本或 tooling（第 8 節的檢查腳本在暫存目錄，不在 repo 內）。

**排除（§6.3）**：Conclusion 的 Contributions（W-DOC-FINAL）；E1 Lite、E2 的任何結果；AR-22-5、CL-E1-9 的報告寫法；`rule5.py` 的模組說明（R-32-DOC-3 的程式部分）。

## 4. Work performed

1. 讀 Bindings m7（第 2、3、4、5、7 節）、impl-default v2 §3–§5、§9、治理 §3.5、§3.7、§3.8；Issue 內文（重算雜湊）；SPEC-DOC 全文含 §14；`decision-20261126-issue43-qda.md`、`decision-20261126-issue44-qda.md` 全文；DOC-1、DOC-2 worklog 的格式與第 6～8 節、附錄 A。
2. 讀第 9 節每一個 DOC-3 tracked item 的來源段落（第 6 節的表）：`decision-20261126-issue42-qda.md` §2.1、§2.3、§3；`decision-20261121-issue32-qda.md` §4.2、§10.4、§10.6、§10.7、§11；`decision-20261121-issue33-qda.md` §2.2、§4.2、§7.2、§7.3、§8；`derivation-spec-pln.md` FM-2、§9.2、CL-PLN-9；`derivation-spec-rte.md` FP-3、FP-5、FP-7、NV-RTE-1／2、§9.2；`decision-20261119-issue26-qda-escalated.md` §3.1～§3.5、§7；`decision-20261118-issue9-qda1.md` 的第 4 項、A-1、§8；`derivation-spec-val.md` §4.5；SPEC-VAL、SPEC-PLN、SPEC-R1、SPEC-E1、SPEC-RTE、SPEC-APP phase acceptance 的相關列；`decision-20261120-e1-freeze-preparation.md` G-10、§3、§11、§15；`docs/governance/records/worklog/20261120-c3-smoke.md` 檔首、§8、§9、§11；`docs/governance/records/worklog/20261120-e1-freeze.md` 檔首、§9、§11；`docs/cr/CR-01-appendix/checks_routing.md`、`checks_data.md` 的結果段；`DESIGN.md` §13.5 的技術檢查表與 Change Log 2026-11-15 的「CR-01 技術檢查」列；`docs/spec/SPEC-001-plan-schema.md` 4.2、7.12；`docs/ui/UI_DESIGN.md` §8。
3. 讀程式（`9cc4773`）：`planner/run.py` 第 580～587 行（`start_plan`、`check_form`、`FormBlocked`）、`planner/form.py`（`start_fuel_missing`、`target_gpx_turnaround_km`）、`planner/evaluate.py` 的 EV-5（每 15 分鐘）、`routing/http_transport.py` 的模組說明、`experiments/e1_lite/holdout_eval.py` 的 fsync（只讀原始碼）、`app/mtc_app/form.py` 第 214 行。
4. 修改 `DESIGN.md`（第 7 節的變更表），新增本 worklog。
5. 驗證（第 8 節）：pytest（修改前後各一次）、契約 CLI、E-1 的 `git grep`、第 314 行原句的逐字核對、保留區塊與區段的 SHA-256、hunk 位置、Markdown 表格的欄數、E-4 用語掃描、E-6 掃描；輸入保護的誤擋與漏擋例子以合成字串在本機呼叫 `check_free_text` 核對（第 8.7 節）。

## 5. AC 表（E-2）

| AC | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| (1) | §11：E1 Lite 列「程式與分析計畫已凍結（`FM-20261120-01`），正式執行 NOT RUN」；E2 列「尚未實作，NOT RUN」；E3、E4 不變；「技術檢查（不是 E1 Lite／E2 的結果）」小表含 C1、C2、C3（LLM 半部已執行、整體不是 PASS）、C4、C4b、凍結前的 G-REG 與 AQ-1，每列寫結果、日期與紀錄路徑，數字逐字取自紀錄；沒有合成資料、示範入口或測試的數字被寫成結果 | `DESIGN.md` 第 1349～1370 行；第 7.2 節的逐列來源；第 8.2 節（E3、E4 列與修改前相同）；第 1349 行明寫「測試（pytest）、示範入口與合成資料得到的數字都不是結果，不列在本節」，§11 沒有 pytest 數、示範或合成的數字 | 符合 |
| (2) | §12：第 9 節分配給 DOC-3 的每一個 tracked item 都有一列；worklog 列出 tracked item → §12 的列 → 來源段落 | 第 6 節（18 項） | 符合（R-32-DOC-1 的「規則 5 的說明」一詞見 RS45-01） |
| (3) | 既有列中狀態已改變者依紀錄更新；限制只有在紀錄證明已不成立時才刪除 | 第 7.3 節：12 列更新現況（含「抵達時間偏樂觀」的停等寬放已實作與 G-REG 的結果），**沒有刪除任何限制**：既有 31 列的限制都還在（30 列標題不變，「油耗」一列的標題擴寫，第 8.2 節）。「抵達時間偏樂觀」維持列出：G-REG 只用配速行程、門檻訂於試算之後，E1 Lite NOT RUN，紀錄沒有證明它已不成立 | 符合 |
| (4) | R-33-DOC-1 的清單不使用「合成路十字口三號」作為誤擋的例子 | 第 1396 行的誤擋例子是 `快速道路 1 號`（`decision-20261121-issue33-qda.md` §2.2，CL-PLN-6 容許的誤擋）；全文沒有「十字口」（`grep -c 十字口 DESIGN.md` → 0） | 符合 |
| (5) | R-42-DOC-1：CL-APP-18 第 1 點只在示範入口、正式入口能規劃之前由 W-APP-CONF 消除；回覆追問後焦點回到頁首是 Streamlit 的行為 | 第 1418、1419 行 | 符合 |
| (6) | Future Work 一行不改 | 第 8.2 節：修改前後逐字相同 | 符合 |
| (7) | WD-6：彙總數字只逐字引用 | 第 7.2 節：§11 的每一個數字都對到紀錄的原文；§12 新增的數字只有逐字引用的 G-REG（−3.7%、±10%、16 折）、紀錄中的門檻與設定值（200 m、100 m、95%、3 個取樣點、`5e-324`、15 分鐘）與既有列原有的數字；沒有新的計算 | 符合 |
| (8) | E-1～E-8 | 第 8 節 | 符合 |
| R-43-DOC3-1 | §11、§12 以外的命中歸第三類，不修改 | 第 8.5 節與附錄 A（190 筆，全部「未修正」）；CL-DOC-4 的兩行沒有詞表的命中 | 符合 |
| R-43-DOC3-2 | §12 引用 §9.3 時以 §9.7 為現況 | 本 Ticket 新增的文字只以 §9.7 為現況，沒有引用 §9.3、§9.4 的任何狀態句 | 符合 |
| R-44-DOC3-1 | §4.2 規則 2 第 1 項：緊接「沒有提供時 Planner 追問」插入括號註記（依 SPEC-001 4.2 與 FM-2，表單的檢查擋下、欄位錯誤、不經 Planner 追問；前提不變），引用 SPEC-001 4.2 與 `run.py` 的 `start_plan`／`check_form`；原文逐字保留；第 2～7 項與 PASS／FAIL／UNKNOWN 不改 | 第 7.1 節的舊／新文字；第 8.3 節（拿掉註記後與修改前的第 314 行位元相同；§4.2 只有第 314 行不同） | 符合 |
| R-44-DOC3-2 | §4.3 Plan 列改寫為與 Algorithm 1 一致；其他列與現況說明不改 | 第 7.1 節；第 8.2 節（§4.3 只有第 345 行不同）；第 05 行的「每 15 分鐘」對到 Algorithm 1 第 05 行的註解與 `planner/evaluate.py` 的 EV-5 | 符合 |
| R-44-DOC3-3 | 變更表列出兩處的舊文字（逐字）、新文字與依據；兩處的 hunk 是 CL-DOC-4 的例外，其餘在 §11、§12、Change Log；第 314 行原句逐字存在的核對；Change Log 列寫出這兩處 | 第 7.1 節、第 8.3、8.4 節；Change Log 第 1469 行的末段 | 符合 |
| R-44-DOC3-4 | §12 寫到出發油量或候選出發時間時，用語與 R-44-DOC3-1、2 一致 | §12 只在第 1418 行寫到出發油量：「出發油量是表單的必填欄位」，說的是示範入口前端拒絕範圍外的值與兩位小數由表單的檢查擋下，沒有寫成 Planner 追問；§12 沒有寫到候選出發時間 | 符合 |

## 6. Tracked items → §12／§11 的列 → 來源（AC (2)）

行號是修改後 `DESIGN.md` 的行號。

| Tracked item | SPEC-DOC 第 9 節歸 DOC-3 的部分 | 位置 | 來源 record 的段落 |
| --- | --- | --- | --- |
| TI-APP-DOC-1 | §12 的 R-33-DOC-1 清單與 R-42-DOC-1 | 第 1396、1418、1419 行 | `derivation-spec-app.md` §9.2；`decision-20261126-spec-app-phase-acceptance.md` §6 的 TI-APP-DOC-1 列 |
| R-42-DOC-1 | CL-APP-18 第 1 點只在示範入口、W-APP-CONF 消除；回覆追問後的焦點 | 第 1418 行（出發油量欄位）、第 1419 行（焦點） | `decision-20261126-issue42-qda.md` §2.1（事實 (a)、(b)；CL-APP-18 第 1、2 點）、§2.3 的 C-3 列、§3 的 R-42-DOC-1；`docs/ui/UI_DESIGN.md` §8（標準元件無法控制焦點） |
| TI-PLN-DOC-1（DOC-3 部分） | 起點加油站、油耗用折線長度、輸入保護的限制、提示沒有以真實 API 驗證 | 第 1412 行、第 1411 行、第 1396 行、第 1398 行 | `derivation-spec-pln.md` §9.2 的 TI-PLN-DOC-1 列；`decision-20261121-spec-pln-phase-acceptance.md` §6；`derivation-spec-val.md` §4.5（FU-3 與「已知的行為」） |
| TI-PLN-SB6-1（文件部分） | 7.12 第 5 項的期末報告限制，與 R-33-DOC-1 合併 | 第 1396 行（「期末報告的限制同樣寫明」、引用 SPEC-001 7.12 第 5 項） | `derivation-spec-pln.md` §9.2 的 TI-PLN-SB6-1 列；SPEC-001 7.12 第 5 項 |
| R-32-DOC-1 | §12 與規則 5 的說明：樣式比對、涵蓋與不涵蓋的寫法；不寫成所有數字都已驗證 | 第 1397 行 | `decision-20261121-issue32-qda.md` §4.2 的 R-32-DOC-1 列、§5（OC-1 的主張）。「規則 5 的說明」若指 §4.2：見 RS45-01 |
| R-32-DOC-2 | L1～L7、道路名稱不能安全顯示時不列主要道路、沒有合格名稱的加油站以檢查點代號指名 | 第 1397 行（L1～L5）、第 1398 行（L6、主要道路、檢查點代號、提示）、第 1399 行（L7、INV-T） | 同上 §10.4（L1～L7）、§10.6 的 R-32-DOC-2 列、§10.7 第 (1) 點 |
| R-32-DOC-3（文件部分） | L8、L9 | 第 1397 行 | 同上 §11（§11.4 的 L8、L9 與 R-32-DOC-3 列） |
| R-33-DOC-1 | 輸入保護限制的完整清單；不用「合成路十字口三號」；檔名與路徑只以 ASCII 辨識 | 第 1396 行 | `decision-20261121-issue33-qda.md` §4.2 的 R-33-DOC-1 列、§2.2（`快速道路 1 號`）、§7.2（`合成路（123號）` 等仍是已知限制）、§7.3、§8（R-33-DOC-1 增加的一項）；`derivation-spec-pln.md` CL-PLN-9；`decision-20261121-spec-pln-phase-acceptance.md` §4.1 的 N-R2-33-01；SPEC-001 7.12 第 5 項（「我家巷口的超商」） |
| TI-RTE-DOC-1（DOC-3 部分） | FP-5、FP-7 的已知限制；曲率分類在路線引擎折線上沒有驗證 | 第 1390 行（FP-5、FP-7）、第 1391 行（曲率分類） | `derivation-spec-rte.md` §9.2 的 TI-RTE-DOC-1 列、FP-3（200 m）、FP-5、FP-7、第 5 節的 NV-RTE-1、NV-RTE-2；`decision-20261120-spec-rte-phase-acceptance.md` §6 的 TI-RTE-DOC-1 列；`docs/cr/CR-01-appendix/checks_routing.md` §5（C1 的類別比例不完全一致） |
| TI-RTE-DOC-2 | `ridden_share_pct` 列寫入 CL-RTE-2 的限制 | 第 1400 行 | `decision-20261119-issue26-qda-escalated.md` §3.2（U-1）、§3.5（四項條件之外的行為與「不得把帶數值的界線寫成保證」）、§7 的 TI-RTE-DOC-2 列；`decision-20261120-spec-rte-phase-acceptance.md` §6 |
| `decision-20261118-issue9-qda1.md` 第 4 項 | 內容去重複尚未實作的殘餘與歸屬；不寫成重建流程能辨識內容重複 | 第 1395 行 | 同 record 的裁決表「1(c)」「3 歸屬」列、第 112 行的「第 4 項的殘餘」、A-1、§8 的「AB-12 的文件工作」列 |
| TI-C2R1F3-1 | 不宣稱傳輸層完全不受 `SSL_CERT_FILE`／`SSL_CERT_DIR` 影響；`OPENSSL_CONF` NOT VERIFIED | 第 1420 行 | `decision-20261118-spec-r1-phase-acceptance.md` §7 的 TI-C2R1F3-1 列；`9cc4773:src/moto_copilot/routing/http_transport.py` 第 20～26 行；`decision-20261118-issue16-c2r1f3.md` 的 P-5 |
| NV-PY（DOC-3 部分） | §12 一列 | 第 1421 行 | `decision-20261118-spec-r1-phase-acceptance.md` §7 的 NV-PY 列（`requires-python` 不得讀成 3.13 以後已驗證）；`decision-20261119-spec-e1-phase-acceptance.md` §10、`decision-20261121-spec-val-phase-acceptance.md` §9 的 NV-PY 列；SPEC-DOC HR-1 |
| C-R2-22-01 | 不宣稱 crash durability（只 fsync 暫存檔，不 fsync 目錄） | 第 1387 行 | `decision-20261119-spec-e1-phase-acceptance.md` §9 的 C-R2-22-01 列（與 §3 I-3 列）；`9cc4773:experiments/e1_lite/holdout_eval.py` 第 504～519 行（只讀原始碼） |
| E1 凍結準備交給 G-DOC 的三項（DOC-3 部分） | `landmarks: null` 使路線引擎欄位全部未比較；G-REG 與 AQ-1 的結果寫入限制，逐字引用 W-FREEZE worklog | 第 1385 行（`landmarks: null`）、第 1386 行（AQ-1）、第 1382 行（G-REG）；§11 第 1367、1368 行 | `decision-20261120-e1-freeze-preparation.md` 的 G-10、§3 第 3 點（AQ-3）、§11 的 G-DOC 列、§15；`docs/governance/records/worklog/20261120-e1-freeze.md` §9.2（S3、S4 的判定欄）、§9.3。第二項（公開版衍生路段表）屬 DOC-1，已在 §5 第 447 行 |
| INV-T | §12 不寫成窮舉驗證或「固定模板一律 PASS 已證明」 | 第 1399 行 | `decision-20261121-spec-val-phase-acceptance.md` §6 的 INV-T 列（與 §3.3 的 I-7）；`decision-20261121-issue32-qda.md` §10.4 的 INV-T 與 L7 |
| SPEC-VAL 的已知行為 | 起點的加油站、單一平均油耗、折線距離、R2-31-01 在產品路徑上是評估失敗 | 第 1412 行、第 1411 行（單一平均與折線）、第 1413 行（R2-31-01） | `derivation-spec-val.md` §4.5（FU-3、末段「已知的行為」）；`decision-20261121-spec-val-phase-acceptance.md` §4（R2-31-01 的事實、產品路徑上的後果、TI-VAL-RSV-1）、§6 的「G-DOC 的已知行為」列 |
| C3 的狀態（DOC-3 部分） | §11 如實寫 LLM 半部已執行與整體不是 PASS | 第 1364 行；第 1370 行（§13.4、§13.5 的舊寫法是當時的紀錄） | `docs/governance/records/worklog/20261120-c3-smoke.md` §8 的 R-4、§9.3、§11.2 |

## 7. 變更表（E-3）

### 7.1 CL-DOC-4 的兩處（舊文字逐字）

| # | 位置 | 舊（逐字） | 新（逐字） | 依據 |
| --- | --- | --- | --- | --- |
| 1 | §4.2「規則 2 的油量檢查」第 1 項，第 314 行 | `1. 出發油量是必填，由騎士當次以油箱的百分比（0–100%）明確提供，由工具依 Rider Profile 的油箱容量換算成公升；沒有提供時 Planner 追問，不進入規劃，也不以滿油代替。油箱容量、平均油耗與安全保留油量來自 Rider Profile；安全保留油量暫定為油箱容量的 20%，可在設定檔調整。` | 同一行，只在「沒有提供時 Planner 追問」之後、「，不進入規劃」之前插入：`（2026-11-26 的現況註記：依 SPEC-001 4.2 與 SPEC-PLN 的 FM-2，缺出發油量時由表單的檢查擋下，顯示欄位錯誤，不經 Planner 追問；必填、不進入規劃、不以滿油代替的前提不變。來源：`docs/spec/SPEC-001-plan-schema.md` 4.2；`src/moto_copilot/planner/run.py` 的 `start_plan` 所呼叫的 `check_form`）` | CL-DOC-4 第 (1) 點；R-44-DOC3-1；`docs/spec/SPEC-001-plan-schema.md` 第 217 行（4.2 末段「出發油量缺少時由表單的檢查擋下，不走追問」）；`derivation-spec-pln.md` FM-2（`start_fuel_missing`）；`9cc4773:src/moto_copilot/planner/run.py` 第 580、585～587 行（`start_plan` 呼叫 `check_form`，不通過時回傳 `FormBlocked`）；`planner/form.py` 第 182 行（`start_fuel_missing`） |
| 2 | §4.3 表的 Plan 列，第 345 行 | `\| Plan \| Planner 決定工具呼叫順序與候選出發時間 \|` | `\| Plan \| Planner 規劃工具呼叫（Algorithm 1 第 08 行）；候選出發時間由主程式依第 05 行以固定規則產生（每 15 分鐘一個，不由 Planner 決定） \|` | CL-DOC-4 第 (2) 點；R-44-DOC3-2；§8 Algorithm 1 第 05 行（`every 15 min`）與「LLM 出現在第 01、08、18、23 行」；`9cc4773:src/moto_copilot/planner/evaluate.py` 第 23、124、362 行（EV-5：`earliest_departure + 15 k` 分鐘） |

（表中的 `\|` 是本 worklog 為了不切斷表格而加的跳脫，`DESIGN.md` 中是一般的 `|`。）

### 7.2 §11

| # | 位置 | 舊（摘要） | 新（摘要） | 依據（數字的逐字來源） |
| --- | --- | --- | --- | --- |
| 3 | 第 1349 行（前言） | 「**尚無結果。** 下表是預計進行的實驗與 Proposal 原訂實驗的處置。」 | 保留「**尚無結果。**」與原句；加上截至 2026-11-26（`9cc4773`）E1 Lite 與 E2 都沒有正式執行、本節沒有實驗結果、現況見 §9.7；測試、示範入口與合成資料的數字不是結果 | SPEC-DOC §4.1 的 E1 Lite、E2 列；`DESIGN.md` §9.7 的 E1 Lite、E2 列；ST-5 |
| 4 | 第 1353 行（E1 Lite 列的狀態欄） | 「計畫中，未執行（§6.2）」 | 「程式與分析計畫已凍結（`FM-20261120-01`），正式執行 NOT RUN（§6.2；凍結清單；W-FREEZE worklog 第 9、11 節）。正式執行保留給專題負責人的指示」 | AC (1) 的原文；`experiments/freeze/FM-20261120-01.json`（追蹤中）；`docs/governance/records/worklog/20261120-e1-freeze.md` §9.6、§11.2（「E1 Lite **NOT RUN**」） |
| 5 | 第 1354 行（E2 列的狀態欄） | 「計畫中，未執行（§6.3）」 | 「尚未實作，NOT RUN（§6.3、§9.7）」 | AC (1) 的原文；§9.7 的 E2 列（`experiments/e2/` 尚未建立，G-E2 沒有 derive） |
| 6 | 第 1358～1370 行 | 「CR-01 的四項技術檢查（C1–C4）不是 E1 Lite 或 E2 的結果，紀錄在 §13.5。」 | 「**技術檢查（不是 E1 Lite／E2 的結果）。**」說明段、7 列的表（檢查、日期、結果、紀錄）、一句「§13.4、§13.5 中『C3 為 BLOCKED／NOT RUN』等寫法是 2026-11-15 當時的紀錄」 | 見下表 |

技術檢查表每一列的來源（「結果」欄與紀錄原文的對照）：

| 列 | 結果欄的文字取自 | 日期的依據 |
| --- | --- | --- |
| C1 | `DESIGN.md` §13.5「四項技術檢查的現況」表的 C1 結果欄，逐字（`**PASS**：4 段有效的路段，……只測了山路`）；數字與 `docs/cr/CR-01-appendix/checks_routing.md` 第 1 節第 10 行、第 5 節相同 | `checks_routing.md` 第 3 行「執行日：2026-11-15」 |
| C2 | `DESIGN.md` §13 Change Log 2026-11-15「CR-01 技術檢查」列中 C2 的括號，逐字（`**FAIL**（低曲率路段的 MAPE 20.2%，……後是 −19.1%）`）；數字與 `docs/cr/CR-01-appendix/checks_data.md` 第 3 節的表與判定（20.2%、10.2%、−4.7%、−19.1%）相同 | 同一 Change Log 列（2026-11-15）；`DESIGN.md` §6.1「CR-01 檢查 C2 的發現（2026-11-15）」 |
| C3 | `docs/governance/records/worklog/20261120-c3-smoke.md` §11.2 第 1、2 點（「第二次 run 中 `claude-sonnet-5-5` 達到腳本門檻，`claude-haiku-5-5` 未達（dev P1 8/9），`claude-opus-5-5` 沒有測」「第一次 run 因憑證被拒絕而沒有任何 case」「兩次合計估計 US$0.257251（約 US$0.257）……**不是帳單**」「C3 整體不是 PASS」）；「mock 工具與合成情境」取自同節「陳述的界線」；氣象署半部 BLOCKED（授權碼）取自 §11.2、§11.3 | §9.2 第 2 點（2026-11-20 14:44:59 → 14:47:43 +08:00）、檔首的日期 |
| C4 | `DESIGN.md` §13.5 表的 C4 結果欄的第一句，逐字（`**FAIL（0/5）**：……聲稱忽略 `exclude_highways`）`）；`checks_routing.md` 第 1 節第 9 行、第 4 節 | `checks_routing.md` 第 3 行 |
| C4b | 同一欄的其餘部分，逐字（「改用軟性偏好 `use_highways: 0`，條件同樣在執行前寫定，結果 **PASS（5/5）**，沒有警告、不含國道；10 段的折線與 C4 相同」）；`checks_routing.md` 第 10 節「判定：通過（5/5）」 | 同上 |
| G-REG | `docs/governance/records/worklog/20261120-e1-freeze.md` §9.2 S3 列的判定欄，逐字（「**PASS**（−3.7%，在 ±10% 之內；16 折計入）。不是 E1 Lite 的結果；±10% 的門檻訂於試算之後，不是獨立的檢查」）；§9.3 的程式輸出（`mean signed ride-time error: -3.7%`、`counted folds: 16`、`verdict: PASS`） | §9.1（重跑在 2026-11-20 12:45 之後）、§9.6 |
| AQ-1 | 同 §9.2 S4 列的判定欄，逐字（「完成（選項 A：描述性、只報告，不產生排除規則；不是 E1 Lite 的結果）」）；§9.3 的標籤行 | 同上 |

- C1、C2 的數字是由私有騎乘資料得到的彙總數字，只逐字引用追蹤中的紀錄（`DESIGN.md` §13.5、Change Log，與 `docs/cr/CR-01-appendix/` 的兩份檢查報告），並寫明不是 E1 Lite 的結果（WD-6）。AQ-1 的各類別數字（W-FREEZE §9.3）沒有寫入 `DESIGN.md`。
- C1、C4、C4b 寫「對公開的路線引擎伺服器送出過真實請求，那是技術檢查，不是產品的執行」：依 §9.7 的 `routing` 列與 `checks_routing.md` 第 3 節的請求計數。

### 7.3 §12（既有列的更新）

行號是修改後的行號。「依據」是 DD-DOC-2 的來源。

| # | 列（第 1 欄） | 改了什麼 | 依據 |
| --- | --- | --- | --- |
| 7 | 第 1377 行「路線的名稱限於公路與地標詞彙表…」 | 對策欄句末加「現況：詞彙表與知識庫尚未實作（G-KB、W-PLN-KB），正式的路線解析也尚未實作（W-PLN-RREQ；§9.7）」 | §9.7 的 `kb`、詞彙表檔、`resolve_route` 列 |
| 8 | 第 1380 行「保留行程不是完全沒被看過的資料…」 | 對策欄句末加 2026-11-20 的 E1 凍結以 16 趟配速行程重建衍生路段表與 `research-01`（版控外），保留行程沒有開啟 | W-FREEZE §9.2 的 S2（`pace trips: 16 \| non-pace entries not opened: 5`）、S5、§9.6（「保留行程沒有被開啟」） |
| 9 | 第 1381 行「配速行程的留一趟結果不是事前預測」 | 對策欄句末加：G-REG 也是在同一批 16 趟配速行程上以留一趟算的，不是獨立的檢查 | W-FREEZE §9.3 的 G-REG 標籤行（`on pace trips only; … is not an independent check`）；`decision-20261120-e1-freeze-preparation.md` 第 153 行（留一趟程序 `pace.loo_folds`） |
| 10 | 第 1382 行「抵達時間偏樂觀（CR-01 檢查 C2）」 | 影響欄：「現行（Spike 版）的 ETA」改為「2026-11-15 的檢查 C2：當時（Spike 版）的 ETA」，數字不變。對策欄：「**尚未實作**；實作並通過回歸檢查（§6.1）之前，這項限制仍然成立」改為停等寬放已實作（以合成資料測試；SPEC-B1 的 #7、#10、#11）、G-REG 的逐字結果、G-REG 只用配速行程而保留行程上的誤差要等 E1 Lite（NOT RUN），所以紀錄沒有證明限制已不成立、仍然列出；「E1 Lite 分開報告…」保留 | `DESIGN.md` §6.1 第 716 行（DOC-1：「這些都已實作（以合成資料測試，SPEC-B1 的 #7、#10、#11）」與 G-REG 的現況）；§9.7 的 `pace` 列；W-FREEZE §9.2、§9.3 |
| 11 | 第 1383 行「停等比例（`stop_ratio`）的依據薄弱」 | 對策欄句末加：實作後的程式已在 2026-11-20 建立 `research-01`，由 `FM-20261120-01` 凍結；檔案不進 git，凍結清單只記錄 SHA-256 | `DESIGN.md` §6.1 第 719 行（DOC-1）；W-FREEZE §9.2 的 S5、§11.2 |
| 12 | 第 1388 行「路權只檢查國道；路線參數是偏好」 | 對策欄句末加：產品中的真實路線請求 NOT RUN，真實道路名稱 NOT VERIFIED（SPEC-R1 NV-1）；說明中主要道路的寫法另受規則 5 的限制 | §9.7 的 `routing` 列與「產品中的真實路線請求」列；`decision-20261121-issue32-qda.md` §10.7 第 (1) 點 |
| 13 | 第 1393 行「目標 GPX 的折返點…」 | 對策欄句末加現況：程式基線沒有指定折返位置的 CLI；`PlanForm` 有 `target_gpx_turnaround_km` 欄位；介面 v1 沒有這個欄位（傳入 `None`）；正式入口讀取目標 GPX 尚未實作（W-APP-CONF）。影響欄的「折返位置先由 CLI 指定」是 2026-11-15 的裁決文字，沒有改（見 RS45-02） | `git ls-files src/moto_copilot` 的 `__main__.py` 只有 `contracts`、`ingest`；`9cc4773:src/moto_copilot/planner/form.py` 第 147、171 行；`app/mtc_app/form.py` 第 214 行；§9.7 的「正式入口的設定」列（「目標 GPX 的讀取」） |
| 14 | 第 1394 行「Profile 更新後，既有路線的路段類別要重新分類」 | 對策欄句末加：重新分類（RI-1～RI-3）已實作（以合成資料測試，SPEC-RTE）；Profile 的更新本身尚未實作（G-ING） | §9.7 的 `routes` 列與 G-ING 列 |
| 15 | 第 1396 行「行程描述的輸入保護只比對樣式」 | 影響欄改寫：WD-3 的寫法（「送出前以樣式比對擋下……常見寫法」，取代「送出前在本機擋下」）；已實作（以合成資料測試，SPEC-PLN）；R-33-DOC-1 的完整清單（誤擋與門牌同形的道路寫法，例子 `快速道路 1 號`；擋不住不寫「號」的門牌、標點插在街道用語與數字之間的門牌、與文字黏連或在括號中的路徑、以地名、店名或敘述透露的位置；檔名與路徑只以 ASCII 辨識）；「仍會送給語言模型」改為「依設計，通過檢查的行程描述會送給語言模型（產品中的真實呼叫目前 BLOCKED）」。對策欄改寫：U-3 的固定說明、不宣稱一定不含私人位置、不宣稱能擋下所有檔名與路徑、期末報告同樣寫明，並引用來源 | 第 6 節 R-33-DOC-1、TI-PLN-SB6-1 列；§9.7 的 `planner` 列與「產品中的真實 LLM 呼叫」列；`decision-20261126-spec-app-phase-acceptance.md` 的 SAPP-AC8（U-3 逐字）；第 8.7 節的合成字串核對 |
| 16 | 第 1400 行「配速資料中的路線涵蓋比例（`ridden_share_pct`）…」 | 影響欄句末加 CL-RTE-2 §3.5 的四項限制與「相同時是 100」「反向後相同」只在符合條件的案例上成立；對策欄句末加：不把帶數值的界線寫成保證、U-1、真實資料上的表現 NOT VERIFIED | 第 6 節 TI-RTE-DOC-2 列 |
| 17 | 第 1410 行「加油站是靜態快照，且不含台塑」 | 對策欄句末加：加油站資料的取得尚未實作（G-SRC），營業時間目前由呼叫者給定 | §9.7 的 `sources` 兩列 |
| 18 | 第 1411 行「油耗以 Rider Profile 的單一平均值計算」 | 標題擴寫為「…單一平均值與路線目錄的折線長度計算」；影響欄加：距離是路線目錄的折線長度（路段長度的總和），不是路線摘要的距離；對策欄句末加來源。原有的限制（單一平均、山路油耗較高、以安全保留油量吸收、不依路段類別調整）逐字保留 | `derivation-spec-val.md` §4.5 的 FU-3 與末段「已知的行為」 |

### 7.4 §12（新增的列）

| # | 位置 | 新增的列（第 1 欄） | 依據 |
| --- | --- | --- | --- |
| 19 | 第 1385 行 | E1 Lite 不比較路線引擎的時間 | 第 6 節「E1 凍結準備」列 |
| 20 | 第 1386 行 | E1 凍結前的資料範圍檢查只作描述 | 同上 |
| 21 | 第 1387 行 | E1 Lite 的保留行程封存不保證斷電後完整 | 第 6 節 C-R2-22-01 列 |
| 22 | 第 1390 行 | 沿線加油站的判定是 MVP 的設定 | 第 6 節 TI-RTE-DOC-1 列 |
| 23 | 第 1391 行 | 曲率分類在路線引擎的折線上沒有驗證 | 同上 |
| 24 | 第 1395 行 | 重建流程不辨識內容重複 | 第 6 節 issue9-qda1 第 4 項列 |
| 25 | 第 1397 行 | 規則 5 只比對樣式 | 第 6 節 R-32-DOC-1、R-32-DOC-2、R-32-DOC-3 列 |
| 26 | 第 1398 行 | Planner 的說明常被拒絕，只顯示固定模板 | 第 6 節 R-32-DOC-2、TI-PLN-DOC-1 列；§9.7 的 W-PLN-LIVE 列；§11 的 C3 列 |
| 27 | 第 1399 行 | 固定模板的規則 5 結果是論證，不是窮舉驗證 | 第 6 節 INV-T 列 |
| 28 | 第 1412 行 | 起點的計畫加油站 | 第 6 節 SPEC-VAL 的已知行為列 |
| 29 | 第 1413 行 | 極小的安全保留比例使規劃以評估失敗結束 | 同上（R2-31-01） |
| 30 | 第 1418 行 | 示範入口的出發油量欄位：顯示的值可能不是規劃使用的值 | 第 6 節 R-42-DOC-1 列 |
| 31 | 第 1419 行 | 回覆追問之後，鍵盤焦點回到頁首 | 同上 |
| 32 | 第 1420 行 | 路線引擎連線的信任來源受環境變數影響 | 第 6 節 TI-C2R1F3-1 列 |
| 33 | 第 1421 行 | 只在一種環境執行過 | 第 6 節 NV-PY 列 |

### 7.5 Change Log

| # | 位置 | 舊 | 新 | 依據 |
| --- | --- | --- | --- | --- |
| 34 | Change Log 表尾（第 1469 行） | 無 | 2026-11-26 一列，只寫 DOC-3 的變更，含 CL-DOC-4 的兩處（R-44-DOC3-3） | DD-DOC-1（每張 Ticket 一列） |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 E-1：pytest、契約 CLI 與文件讀取

- 修改前（HEAD `bd1976e`；工作目錄的 `DESIGN.md` 與 HEAD 相同時啟動，執行期間同時在編輯 `DESIGN.md`；沒有測試讀它，見下）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`10542 passed in 564.64s (0:09:24)`**。
- 修改後（工作目錄只有 `DESIGN.md` 的修改、本 worklog 與不是本 Executor 的 run record 修改）：同一指令 → **`10542 passed in 557.35s (0:09:17)`**。啟動時 `DESIGN.md` 的 SHA-256 是 `661c7040…6bf7`；執行期間本 Executor 只改了 §11 C3 列的日期欄一格（「LLM 半部：2026-11-20（兩次真實 API 執行）」改為「LLM 半部：2026-11-20」，因為第一次 run 被拒絕認證、沒有任何 case），結束時是最終的 `e22be3e6e051d1c492394a44cc13d5f8523ea0d5f91082b8fdafa6d17feaf766`。沒有測試讀 `DESIGN.md`（下一點），所以這一格的修改不影響測試結果。
- 沒有新增 xfail／skip（沒有修改任何測試）。`-p no:cacheprovider` 只是不寫 `.pytest_cache`。
- 契約 CLI：`PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` → `derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`，exit 0。
- `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`：23 行命中，與 DOC-2 worklog 第 8.1 節記錄的相同——程式的 docstring 或註解中的章節引用，`tests/test_contracts.py:1`、`tests/test_pace_table.py:246`、`tests/test_e1_analysis_plan.py:223` 的說明文字與字串，`tests/test_e1_freeze.py:464`（暫存 repo 中的路徑），`tests/test_app_page.py:73`、`tests/test_streamlit_theme.py:5`（`docs/ui/UI_DESIGN.md`）。**沒有測試讀取根目錄 `DESIGN.md` 或 `README.md` 的內容。** 程式引用的章節（§4.2、§5、§6.1、§8、§9.1、§9.2、§12）的編號都沒有改變；本 Ticket 沒有新增或刪除任何標題。

### 8.2 E-5：範圍與保留區塊

- 保留區塊的 SHA-256（暫存目錄的 `verify45.py`，以內容定位，比對 `git show HEAD:DESIGN.md` 與修改後的檔案；只讀這兩份）：

| 區塊 | 修改前 | 修改後 | 行數 |
| --- | --- | --- | --- |
| §8 Algorithm 1 程式碼區塊（` ```text ` 到 ` ``` `） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 相同 | 34 |
| §3 Mermaid 架構圖區塊（含 `U["①` 的 ` ```mermaid ` 區塊） | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 相同 | 31 |
| §13.1 到檔尾（§13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 相同 | 348 |

  三個值都與 DOC-1 worklog 第 8.2 節、DOC-2 worklog 第 8.2 節記錄的值相同。

- 區段比對（同一個腳本，以 `##`／`###` 標題切段）：改變的只有 `### 4.2 驗證規則`、`### 4.3 對應課程框架`、`## 11. Results`、`## 12. Limitations`、`## 13. Change Log`；沒有新增或刪除任何標題。
  - §4.2：行數相同，與修改前不同的只有第 314 行（第 8.3 節）。
  - §4.3：行數相同，不同的只有第 345 行（Plan 列）；其他五列與 DOC-2 的現況說明逐字不變。
  - §11：E3、E4 列逐字不變。
  - §12：修改前 31 列、修改後 46 列；19 列逐字不變；12 列修改（第 7.3 節），其中 11 列的第 1 欄不變，「油耗」一列的第 1 欄擴寫；15 列新增。**沒有刪除任何限制。** Future Work 一行逐字不變。
  - `## 13. Change Log`：只有表尾新增的一列；既有列逐字不變（§13.1 到檔尾的雜湊見上表）。
- Markdown 表格：逐一檢查修改後 `DESIGN.md` 每一張表的每一列 `|` 數（不計反引號內的字元）與表頭相同，沒有不一致。
- 換行：修改後 `DESIGN.md` 沒有 CR（0 個）；本 worklog 只有 LF。
- `git diff --name-only`（commit 前）：`DESIGN.md`，以及不是本 Executor 的 `docs/governance/records/run/run-20261126-oc1-run6.md`（不 stage）；本 worklog 是新檔。commit 之後以 `bd1976e..<subject>` 再核對一次（第 11 節）。

### 8.3 第 314 行的原句仍逐字存在（R-44-DOC3-3）

- 方法：在修改後的第 314 行找到註記的起點「（2026-11-26 的現況註記：」與終點（緊接在「，不進入規劃」之前的「）」），把這一段拿掉，與 `git show HEAD:DESIGN.md` 的第 314 行比較。
- 結果：拿掉註記之後**位元相同**；兩者的 SHA-256 都是 `94741f30053c10ce84d6bc76725d53d923dee3ad0cd5e5dfdd99d2f44b35f4ea`。註記之前緊接的文字是「沒有提供時 Planner 追問」（緊接插入，CL-DOC-4）。
- 所以第 1 項的原文逐字保留、只多了一段括號註記；第 2～7 項（第 315～320 行）與規則表的 PASS／FAIL／UNKNOWN 條件不變（§4.2 只有第 314 行不同，第 8.2 節）。

### 8.4 Hunk 與區段（E-5）

`git diff -U0 HEAD -- DESIGN.md` 有 **13 個 hunk**（以 `^@@` 計數），`git diff --stat`：46 行新增、18 行刪除。

| # | Hunk | 區段 | 內容 |
| --- | --- | --- | --- |
| 1 | `-314 +314` | §4.2（CL-DOC-4 第 (1) 點的例外） | #1 |
| 2 | `-345 +345` | §4.3（CL-DOC-4 第 (2) 點的例外） | #2 |
| 3 | `-1349 +1349` | §11 | #3 前言 |
| 4 | `-1353,2 +1353,2` | §11 | #4、#5 E1 Lite、E2 列 |
| 5 | `-1358 +1358,13` | §11 | #6 技術檢查小表（取代舊的 C1–C4 一句） |
| 6 | `-1365 +1377` | §12 | #7 |
| 7 | `-1368,4 +1380,4` | §12 | #8～#11 |
| 8 | `-1373 +1385,4` | §12 | #19～#21 新增，#12 修改 |
| 9 | `-1374,0 +1390,2` | §12 | #22、#23 新增 |
| 10 | `-1376,4 +1393,8` | §12 | #13、#14、#15、#16 修改，#24～#27 新增 |
| 11 | `-1389,2 +1410,4` | §12 | #17、#18 修改，#28、#29 新增 |
| 12 | `-1394,0 +1418,4` | §12 | #30～#33 新增 |
| 13 | `-1441,0 +1469` | §13 Change Log 表尾 | #34 |

第 1、2 個 hunk 是 CL-DOC-4 允許的例外；其餘 11 個都在 §11、§12 與 Change Log 表尾。

### 8.5 E-4：用語掃描（WD-1；CL-DOC-2；R-43-DOC3-1）

- 指令：暫存目錄的 `scan45.py`（等同以限定路徑的 `git grep -n -F` 逐詞掃描 `DESIGN.md` 與 `README.md` 全文；詞表：`P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`）。每一次出現算一筆。以 `difflib` 把每一筆對到修改前的行，帶出 DOC-2 worklog 附錄 A 對同一行同一詞的分類（DOC-2 附錄 A 沿用 DOC-1 的類別 A～G，定義見 DOC-1 worklog 第 8.5 節）。
- **共 208 筆**：本 Ticket 的區段（§11、§12、本 Ticket 的 Change Log 列、CL-DOC-4 的兩行）18 筆；其他 190 筆。與 DOC-2 結案時的 196 筆相比：DOC-3 區段由 6 筆變為 18 筆（196 − 6 + 18 = 208），其他區段的 190 筆不變。
- 掃描中途發現並改寫的兩處本 Ticket 新增文字（以免與詞表混淆，不是用語違規）：第 1395 行「由專題負責人已完成的指定負責」改為「依專題負責人先前的指定」；第 1419 行「只用鍵盤完成」改為「只用鍵盤進行」。

**本 Ticket 區段的 18 筆**（類別用 DOC-1 的 A～G；「新」＝本次新增的文字）

| 命中 | 詞 | 內容 | 類別 | 新／既有 |
| --- | --- | --- | --- | --- |
| `D:1362` | PASS | C1「**PASS**：4 段有效的路段…」 | D 技術檢查的結果（ST-7：表題與說明寫明是 CR-01 的檢查、不是 E1 Lite／E2 的結果；逐字引用 §13.5） | 新 |
| `D:1364` | PASS | C3「**C3 整體不是 PASS**」 | E 否定的 PASS | 新 |
| `D:1366` | PASS | C4b「結果 **PASS（5/5）**」 | D | 新 |
| `D:1367` | PASS | G-REG「**PASS**（−3.7%…）。不是 E1 Lite 的結果…」 | D（同一格寫明不是 E1 Lite 的結果、不是獨立的檢查） | 新 |
| `D:1368` | 完成 | AQ-1 的判定「完成（選項 A：描述性、只報告…）」 | D（技術檢查紀錄的判定，逐字；同一格寫明不是 E1 Lite 的結果。不描述產品或實驗已完成） | 新 |
| `D:1378` | 分位數 | 「保守估計是安全餘裕，不是校正過的分位數」 | B 否定句 | 既有（DOC-1 B） |
| `D:1382` | PASS | 「抵達時間偏樂觀」對策欄的 G-REG「PASS（−3.7%…）。不是 E1 Lite 的結果…」 | D | 新（同一列的既有文字沒有詞表命中） |
| `D:1390` | 已驗證 | 「文件與程式說明不宣稱這組設定已驗證」 | B 否定句 | 新 |
| `D:1393` | 驗證過 | 折返門檻「沒有以真實資料驗證過」 | B 否定句 | 既有（DOC-1 B；同一列只在句末加了現況） |
| `D:1397` | 已驗證 | 「不寫成『說明中的所有數字或道路都已驗證』」 | B 否定句 | 新 |
| `D:1397` | PASS | L8「寫成有分隔的項目時 PASS」 | C 規則值的字面 | 新 |
| `D:1399` | PASS | 「規則 5 的結果都是 PASS」（INV-T），同句說明只由論證與有限集合的執行支持 | C 規則值的字面（被描述的對象是未經窮舉驗證的敘述，不是宣稱） | 新 |
| `D:1399` | PASS | 「也不寫成『固定模板一律 PASS 已證明』」 | B 否定句 | 新 |
| `D:1401` | PASS | 規則 3「PASS 不代表去程不會下雨」 | C | 既有（DOC-1 C） |
| `D:1403` | 已驗證 | 「報告不宣稱已驗證跨預報時段的正確對齊」 | B | 既有（DOC-1 B） |
| `D:1413` | PASS | R2-31-01「不會產生錯誤的 PASS」 | E 否定的 PASS | 新 |
| `D:1414` | 警特報 | 「也不等於氣象署的警特報」 | B | 既有（DOC-1 B） |
| `D:1423` | 分位數 | Future Work「分位數模型與 conformal 校正」 | B Won't 的紀錄 | 既有（DOC-1 B；Future Work 一行不改） |

**已修正**：修改前 §12 的 6 筆都還在（行號移動，分類不變），沒有正面的違規說法需要修正。修改前 §11 沒有命中。

**其他 190 筆：第三類「其他 Ticket 的區段（交 DOC-n）」，未修正**（CL-DOC-2、R-43-DOC3-1）。本 Ticket 沒有修改這些區段（CL-DOC-4 的兩行沒有命中）。每一筆的位置與詞在附錄 A，沿用 DOC-1／DOC-2 的分類，沒有改變：

| 負責 | 筆數 | 沿用的分類 |
| --- | --- | --- |
| DOC-1 的區段（檔首、§2、§4.1、§4.2、§5、§6、§7、§9 與 DOC-1 的 Change Log 列） | 116 | B 47、B／C 2、C 17、D 5、E 6、F 39 |
| DOC-2 的區段（§3、§3.1、§4.3、§8） | 12 | DOC-2 worklog 第 8.5 節的第一類（否定句、字面或既有的設計用語，保留） |
| DOC-4 的區段（`README.md`） | 4 | G 4（`R:3` 多個 Agent、`R:20` P90、P50、Google：**正面的過時說法**，由 DOC-4 依 R-43-DOC4-1 修正） |
| 沒有 Ticket（DD-DOC-4：§1、§13.1～§13.5） | 48 | A 47、B 1 |
| 沒有 Ticket（DD-DOC-4：Change Log 既有列） | 10 | A 10 |

- 合計 18 + 116 + 12 + 4 + 48 + 10 = 208。沒有未分類的命中。
- 第三類中仍是正面違規說法的只有 `README.md` 的 4 筆（DOC-4 負責）。全文沒有正面違規說法的要求只在最終 subject 上成立（CL-DOC-2）。

### 8.6 E-6：私有資料與憑證（H-2、H-1）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 新增行（`git diff -U0 -- DESIGN.md` 的 `+` 行，46 行）的掃描：座標樣式（兩個帶四位以上小數的數字並列）0；`C:/Users` 0；`data/private` 0；`data/` 0；`sk-ant-` 0；`.gpx` 0；`.fit` 0；磁碟代號的反斜線路徑 0；`AppData` 0；使用者名稱 0；`Temp` 0。`DESIGN.md` 新增的路徑只有 repo 內的相對路徑。
- 新增的數字中由私有資料得到的只有逐字引用的 C1、C2（§13.5 與 Change Log 已有的原文）與 G-REG（W-FREEZE §9.2、§9.3 的判定）；沒有新的計算，沒有逐趟的值、真實檔名、位置、座標或私有表的雜湊（W-FREEZE 中的雜湊與 `data/private/...` 路徑都沒有寫入 `DESIGN.md`）。WD-6 的其他項目都沒有出現。
- 本 worklog 的同一組掃描（commit 前）結果在第 11 節。

### 8.7 E-7：高風險類別的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-3**
- **每一句結果與狀態陳述都對到 evidence**：§11 的每一個結果、日期與數字都對到第 7.2 節的紀錄原文；§12 的每一個現況句都對到第 6、7.3 節的 record 或 `9cc4773` 的檔案與行。E1 Lite、E2 一律 NOT RUN（E2 另為尚未實作）；沒有寫任何 E1 Lite 或 E2 的結果。
- **技術檢查不寫成 E1 Lite／E2 的結果**：§11 的小表標題、說明段與 G-REG、AQ-1 兩格各自寫明；§12 第 1382、1386 行也寫明。C3 寫「整體不是 PASS」，費用寫「估計，不是帳單」。
- **保留行程**：本 Ticket 沒有執行任何程式路徑去讀資料；文件只轉錄 W-FREEZE「保留行程沒有開啟」的紀錄。
- **第 3.3 節第 4 項的宣稱**（規則 5、輸入保護、折返門檻、國道檢查、`ridden_share_pct`）：規則 5 寫成樣式比對並列出 L1～L9，INV-T 寫成論證、不是窮舉；輸入保護寫成樣式比對，列出誤擋與擋不住的寫法，不宣稱一定不含私人位置或能擋下所有檔名與路徑；折返門檻的「沒有以真實資料驗證過」保留；國道檢查與道路名稱寫 NOT RUN／NOT VERIFIED；`ridden_share_pct` 寫出條件之外的行為，不把數值界線寫成保證。沒有寫「完成」「已驗證」描述產品、實驗或啟發式門檻（ST-8；第 8.5 節）。
- **ST-1／ST-2**：新增文字中的「已實作」一律帶「（以合成資料測試…）」（以 `grep` 檢查新增行，Change Log 列原本漏了一處，已補上）；示範入口一律同句寫「合成資料、腳本化的 Planner，不是實際執行」（第 1418 行）。
- **以失敗面檢查**：刻意找可能被讀成「已在產品中執行」的句子——輸入保護「依設計，通過檢查的行程描述會送給語言模型」同句寫「產品中的真實呼叫目前 BLOCKED」；「Planner 的說明常被拒絕」寫明 C3 是 smoke test 腳本以 mock 工具執行的技術檢查，產品的 Planner 提示沒有以真實 API 執行過；C1、C4、C4b 的真實請求寫明是技術檢查、不是產品的執行。
- **例子的核對**：第 1396 行的兩個例子以合成字串在本機呼叫 `moto_copilot.planner.guard.check_free_text`（`python -I`，不連網、不讀檔）：`快速道路 1 號` → `('free_text_blocked',)`（誤擋）；`合成路（123號）` → `()`（擋不住）；對照：`中正路 123 號` 擋下，`國道 3 號`、`台 9 線` 不擋下，`合成路 123`（不寫「號」）不擋下。結果與 record 的敘述一致。
- **五條用語規則**：`ETA_safe` 只以既有的「不是校正過的分位數」出現；≥70% 的規則只以既有的「不等於氣象署的警特報」出現；沒有與 Google Maps 比較；折返判斷維持「沒有以真實資料驗證過」；隱私說明沒有寫「只留在本機」或同義的說法（輸入保護改為 WD-3 的寫法，「在本機擋下」改為「以樣式比對擋下」）。

**H-2**
- 第 8.6 節。私有資料得到的數字只逐字引用；隱私限制的寫法依 WD-2、WD-3（「原始檔不進版控」維持；沒有新增「不離開本機」之類的說法）。
- 例子字串（`快速道路 1 號`、`合成路（123號）`、「我家巷口的超商」）都是 record 中的合成或通用寫法，不是真實地址。

**H-1**（不是本 Ticket 標示的類別，順帶核對）：新增文字沒有金鑰的值或處理金鑰的方法；C3 列只寫費用的估計與授權碼尚未申請。

### 8.8 E-8：外部活動

- **沒有任何 LLM 或 API 呼叫，沒有支出。** 沒有建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client；沒有設定或印出 `ANTHROPIC_API_KEY`。
- 沒有任何網路請求；沒有呼叫 GitHub；沒有執行 `experiments/` 下的任何腳本（`holdout_eval.py` 只以 `git grep` 讀原始碼）。
- 本機執行的只有：`git`（唯讀查詢、diff、stage、本機 commit）、`sha256sum`、`.venv/Scripts/python.exe -m pytest`、契約 CLI、一次以 `python -I` 呼叫 `check_free_text`（合成字串，第 8.7 節），以及暫存目錄中只讀 `DESIGN.md`、`README.md`、`git show HEAD:DESIGN.md` 的副本與 DOC-2 worklog 的兩個小腳本（`verify45.py`、`scan45.py`，以 `python -I` 執行，不在 repo 內、不進 git）。另以 Bindings 第 3.6 節的方式讀自己的 subagent transcript（第 2 節）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat`；所有搜尋都限定在 `DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`（或以 `git grep`／`git show` 讀基線）。私有資料的計數只用 `git ls-files`。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。**
- 本 worklog 的第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | Owner／required authority |
| --- | --- | --- |
| **RS45-01** | **R-32-DOC-1 的「§12 與規則 5 的說明」。** `decision-20261121-issue32-qda.md` §4.2 要 G-DOC 在「`DESIGN.md` §12 與規則 5 的說明」寫明規則 5 是樣式比對、涵蓋與不涵蓋的寫法（R-32-DOC-2 同樣寫「§12 與規則 5 的說明」）；SPEC-DOC §9.1 把它歸 DOC-3。本 Ticket 只在 §12 寫出（第 1397～1399 行）。若「規則 5 的說明」指 §4.2 規則表的規則 5 列（「Planner 說明文字中的每個數字也都出現在工具輸出中」），那是 DOC-1 的已結案區段與 DD-DOC-4 保留的規則定義；它的字面比實作的檢查範圍寬（L4：不加單位的中文數字與以文字寫出的數不檢查），屬 CL-DOC-4 所說「其他同類的不一致」，本 Ticket 依 CL-DOC-4 **沒有修改**。請 DA 判定：§12 的列是否已滿足 R-32-DOC-1／2 的「規則 5 的說明」；若否，由哪一張 Ticket、以什麼方式（例如 §4.2 規則 5 列的現況註記）處理 | **Design Authority** |
| **RS45-02** | **§4.1 第 280 行與 §5 第 559 行的「折返位置…先由 CLI 支援／指定」。** 程式基線 `9cc4773` 沒有指定折返位置的 CLI（`src/moto_copilot` 的 `__main__.py` 只有 `contracts`、`ingest`）；`PlanForm.target_gpx_turnaround_km` 存在，介面 v1 傳入 `None`。這兩行在 DOC-1 的已結案區段，文字是 2026-11-15 的裁決（Q-3 後續 B2）；本 Ticket 只在 §12 的同一限制列（第 1393 行，DOC-3 的區段）加了現況，沒有修改 §4.1、§5，也沒有判斷這是不是與 B2 的裁決不一致的實作缺口。這是 CL-DOC-4 所說的同類不一致，依它停止該部分並 route | **Design Authority**（是否同步 §4.1、§5 的文字、由哪張 Ticket；若涉及 B2 裁決的實作則另判 required authority） |
| C-1 | §12 的「抵達時間偏樂觀」一列維持列出（AC (3)）。G-REG PASS 只用配速行程、門檻訂於試算之後；紀錄沒有證明限制已不成立。若 Reviewer 認為應改寫標題，屬 Reviewer 的判斷 | Reviewer |
| C-2 | §11 的技術檢查表把 C1 的結果逐字取自 §13.5、C2 取自 Change Log 的 2026-11-15 列（兩者都是追蹤中的紀錄），數字另與 `docs/cr/CR-01-appendix/` 的兩份檢查報告核對一致。AQ-1 的各類別數字沒有寫入 `DESIGN.md`（只寫紀錄的判定）。若 Reviewer 認為「每列寫結果」要求 AQ-1 的數字，可逐字補自 W-FREEZE §9.3 | Reviewer |
| C-3 | 新增的連結都是文字的章節指向（「§9.7」「§11」），沒有使用 Markdown 錨點（同 DOC-1 的 C-5、DOC-2 的 C-6） | 資訊；DOC-4（R-43-DOC4-3） |
| C-4 | 工作期間 `docs/governance/records/run/run-20261126-oc1-run6.md` 在工作目錄中有不是本 Executor 的修改（`git diff --stat`：3 行）；本 Executor 沒有讀改它、沒有 stage | Orchestrator（資訊） |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | DOC-4 依 SPEC-DOC 的順序接續；`README.md` 的 4 筆第三類命中由 DOC-4 修正（R-43-DOC4-1）。AB-12 不因本 Ticket 記為 PASS | Orchestrator；之後 DA |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts、commit 與最終驗證

- 修改：`DESIGN.md`（46 行新增、18 行刪除）。
- 新增：本 worklog `docs/governance/records/worklog/issue-45.md`。
- 沒有修改其他檔案。
- Commit：在 topic branch `oc1-run6-doc` 作本機 commit（SA-1），只 stage `DESIGN.md` 與本 worklog；不 stage run record 與 `docs/review/ui-delta-review-20261120.zip`；不 push。Commit 的 hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
- 修改後的 pytest（commit 前，工作目錄中本 Executor 的變更只有 `DESIGN.md` 與本 worklog）：**`10542 passed in 557.35s (0:09:17)`**（第 8.1 節）。最終 `DESIGN.md` 的 SHA-256：`e22be3e6e051d1c492394a44cc13d5f8523ea0d5f91082b8fdafa6d17feaf766`。
- 本 worklog 的 E-6 掃描（commit 前）：座標樣式 0；`C:/Users`、`data/private`、`sk-ant-`、`.gpx`、`AppData` 的命中都只在第 8.6 節描述掃描詞表的句子中；使用者名稱、磁碟代號的反斜線路徑 0；CR 0。

## 附錄 A：E-4 第三類命中的逐筆位置（CL-DOC-2）

`D:n` 是修改後 `DESIGN.md` 的第 n 行，`R:n` 是 `README.md` 的第 n 行；同一行出現兩次的詞列兩次。全部「未修正」：本 Ticket 不得修改這些區段。第二欄是 DOC-2 worklog 附錄 A（DOC-1 的類別 A～G）或 DOC-2 worklog 第 8.5 節對同一行同一詞的分類（以修改前的行號對應），本 Ticket 沿用。第 1309 行以前的行號與修改前相同（本 Ticket 在那之前只改了第 314、345 行，行數不變）；Change Log 與 §13 的行號因 §11、§12 增加 28 行而後移。

| 負責 | 沿用的分類 | 筆數 | 命中 |
| --- | --- | --- | --- |
| DOC-1 | B | 47 | `D:62` 分位數、`D:63` P90、`D:63` P90、`D:63` P50、`D:63` 分位數、`D:64` 警特報、`D:67` Google、`D:91` Google、`D:93` P90、`D:93` P50、`D:93` 分位數、`D:96` 警特報、`D:100` Google、`D:100` Google、`D:101` Google、`D:101` Google、`D:104` 警特報、`D:288` P90、`D:288` 分位數、`D:331` 警特報、`D:338` 警特報、`D:375` 警特報、`D:375` 警特報、`D:379` Google、`D:379` Google、`D:379` Google、`D:559` 驗證過、`D:625` P90、`D:672` 分位數、`D:702` P90、`D:702` P90、`D:702` 分位數、`D:745` P90、`D:745` P50、`D:745` 分位數、`D:770` Google、`D:770` Google、`D:820` 已驗證、`D:820` 已驗證、`D:844` 已驗證、`D:860` 已驗證、`D:921` 警特報、`D:1198` 警特報、`D:1238` 警特報、`D:1251` 已驗證、`D:1255` P90、`D:1255` 警特報 |
| DOC-1 | B,C | 2 | `D:280` 驗證過、`D:280` 驗證過 |
| DOC-1 | C | 17 | `D:66` PASS、`D:269` 驗證過、`D:276` PASS、`D:292` PASS、`D:297` PASS、`D:298` PASS、`D:304` PASS、`D:310` PASS、`D:317` PASS、`D:333` PASS、`D:334` PASS、`D:835` PASS、`D:835` PASS、`D:845` PASS、`D:907` PASS、`D:1236` PASS、`D:1250` PASS |
| DOC-1 | D | 5 | `D:367` PASS、`D:367` PASS、`D:716` PASS、`D:1228` PASS、`D:1302` PASS |
| DOC-1 | E | 6 | `D:7` PASS、`D:7` PASS、`D:1056` PASS、`D:1274` PASS、`D:1305` PASS、`D:1307` PASS |
| DOC-1 | F | 39 | `D:3` 完成、`D:11` 完成、`D:11` 完成、`D:11` 完成、`D:84` 完成、`D:113` 完成、`D:513` 完成、`D:793` 完成、`D:891` 完成、`D:891` 完成、`D:893` 完成、`D:896` 完成、`D:902` 完成、`D:905` 完成、`D:906` 完成、`D:1027` 完成、`D:1062` 完成、`D:1069` 完成、`D:1119` 完成、`D:1121` 完成、`D:1123` 完成、`D:1123` 完成、`D:1124` 完成、`D:1124` 完成、`D:1126` 完成、`D:1126` 完成、`D:1128` 完成、`D:1129` 完成、`D:1130` 完成、`D:1134` 完成、`D:1204` 完成、`D:1224` 完成、`D:1228` 完成、`D:1228` 完成、`D:1228` 完成、`D:1266` 完成、`D:1272` 完成、`D:1309` 完成、`D:1467` 完成 |
| DOC-2 | DOC-2 第 8.5 節的第一類 | 12 | `D:129` PASS、`D:186` 百分位、`D:186` 分位數、`D:189` PASS、`D:217` 驗證過、`D:941` P90、`D:943` PASS、`D:944` PASS、`D:966` 已驗證、`D:1019` P90、`D:1019` P50、`D:1021` 分位數 |
| DOC-4 | G | 4 | `R:3` 多個 Agent、`R:20` P90、`R:20` P50、`R:20` Google |
| 無 Ticket（Change Log 既有列） | A | 10 | `D:1430` P90、`D:1430` P50、`D:1435` 完成、`D:1440` 分位數、`D:1447` 完成、`D:1447` 完成、`D:1454` PASS、`D:1454` PASS、`D:1460` 已驗證、`D:1465` 驗證過 |
| 無 Ticket（§13.1～§13.5） | A | 47 | `D:1494` P90、`D:1494` P90、`D:1494` P50、`D:1494` 分位數、`D:1494` 分位數、`D:1494` 分位數、`D:1497` Google、`D:1497` Google、`D:1501` 警特報、`D:1501` 警特報、`D:1502` P90、`D:1502` Google、`D:1507` Google、`D:1514` 分位數、`D:1523` PASS、`D:1526` 警特報、`D:1526` 警特報、`D:1526` 警特報、`D:1527` 完成、`D:1528` 完成、`D:1564` 警特報、`D:1585` 警特報、`D:1588` 完成、`D:1599` 完成、`D:1621` 完成、`D:1623` 完成、`D:1631` 完成、`D:1639` 只留在、`D:1673` 完成、`D:1676` 完成、`D:1684` 分位數、`D:1691` 驗證過、`D:1692` PASS、`D:1693` Google、`D:1696` 完成、`D:1697` PASS、`D:1703` PASS、`D:1706` PASS、`D:1708` 完成、`D:1732` 已驗證、`D:1753` 警特報、`D:1792` Google、`D:1792` Google、`D:1796` Google、`D:1811` 驗證過、`D:1811` PASS、`D:1811` PASS |
| 無 Ticket（§1） | B | 1 | `D:51` Google |

## 12. 結案（orch-default §7 P8；record-only 的附加，2026-11-27）

本節依 Orchestrator 的 P8 派工（run record 事件 27）與 `docs/governance/records/decisions/decision-20261127-issue45-qda.md` 的 R-45-1 附加。上文（第 1～11 節與附錄 A）不改寫，本節只附加。`DESIGN.md` 沒有再修改。

讀過：`docs/governance/records/audit/issue-45-c1-r1.md` 全文（SHA-256 `b97729840bf26422b1c0d362cff6e6c11eb0ac0415ba801eeabada66e07b609e`，本 Executor 以 `sha256sum` 重算相同）；`decision-20261127-issue45-qda.md` 全文（commit `dd9a2a1`）；run record 第 6 節事件 20～27。

### 12.1 R-45-1

- **RS45-01、RS45-02 的處置引用** `decision-20261127-issue45-qda.md`（CL-DOC-6，附加在 `derivation-spec-doc.md` §14；新 tracked item **W-TGPX-TURN**）。
- **R-32-DOC-1、R-32-DOC-2 的 §12 部分已由 DOC-3 完成**：`DESIGN.md` 第 1397～1399 行（「規則 5 只比對樣式」「Planner 的說明常被拒絕，只顯示固定模板」「固定模板的規則 5 結果是論證，不是窮舉驗證」），R1 §5 的第 1397～1399 列核對成立。
- **改由 DOC-4（#46）處理的部分**（CL-DOC-6；DD-DOC-1 對這四處改為分配給 DOC-4）：
  - R-45-DOC4-1：§4.2 規則表規則 5 列（第 298 行）PASS 條件之後的現況註記，定義原文逐字保留（R-32-DOC-1、R-32-DOC-2 的「規則 5 的說明」部分）。
  - R-45-DOC4-2：§4.1 第 280 行與 §5 第 559 行「先由 CLI 支援／指定」之後的現況註記，原句逐字保留。
  - R-45-DOC4-3：§9.7 第二表新增一列「目標 GPX 的折返位置輸入（B2：先由 CLI 支援）」，由誰解決寫 W-TGPX-TURN。
  - R-45-DOC4-4：DOC-4 的變更表、原句保留的逐位元證明與 Change Log 列。
- **W-TGPX-TURN**（owner DA；改變 B2 或以真實檔案核對時 acceptor）：B2 的「折返位置先由 CLI 支援」是 acceptor 已批准、尚未實作的待完成工作，需要自己的 derivation（與 W-APP-CONF 一起或在它之後）。DOC-3 在 §12 第 1393 行寫的現況維持，不是它的實作。
- 本節沒有修改 `DESIGN.md`；第 1～11 節與附錄 A 沒有改寫。

### 12.2 Routing signals 與 concerns 的最終處置

| # | 最終處置 | Owner |
| --- | --- | --- |
| RS45-01 | DA 裁決：只寫 §12 不足以滿足「規則 5 的說明」；§4.2 規則 5 列加現況註記，定義原文逐字保留（CL-DOC-6、R-45-DOC4-1）。這是 SPEC-DOC 分配的缺口，不是 DOC-3 的缺陷；DOC-3 不需要 correction 與 R2 | DOC-4（#46）；SIA 依 R-45-SIA-1 核對 |
| RS45-02 | DA 裁決：§12 的註記不足；第 280、559 行各加「尚未實作」的現況註記、原句保留，§9.7 加一列（R-45-DOC4-2、R-45-DOC4-3）；B2 不變，不需要 acceptor；新 tracked W-TGPX-TURN | DOC-4（#46）；W-TGPX-TURN：DA |
| C-1 | R1 判在契約內：「抵達時間偏樂觀」一列保留並說明紀錄沒有證明限制已不成立，符合 AC (3)，不改標題。真實結果出現時的再同步屬 W-DOC-FINAL | 無需修改；W-DOC-FINAL：DA |
| C-2 | R1 判在契約內：AC (1) 不要求 AQ-1 的各類別數字；不新增 | 無需修改 |
| C-3 | R1 判在契約內／資訊：章節指向是文字、沒有錨點；不要求本 Ticket 新增 | DOC-4（R-43-DOC4-3 的連結核對） |
| C-4 | R1 判在契約內／資訊：`222911e` 之後的差異只有 Orchestrator 的 run record，來源歸屬保留 | Orchestrator；無 correction |
| R-1 | Independent audit 已完成（第 12.3 節） | — |
| R-2 | DOC-4 接續（含 R-43-DOC4-\*、R-44-DOC4-1、R-45-DOC4-1～5）；SPEC-DOC 的 SIA 與 DA phase acceptance 之後進行；AB-12 不因本 Ticket 記為 PASS | Orchestrator；DA |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

### 12.3 Audit 鏈

| 階段 | 角色與 binding | Record | 結果 |
| --- | --- | --- | --- |
| R1（cycle 1） | `primary_reviewer`：Codex `gpt-6.1-sol`／`high`（Bindings m7 的 2026-11-30 前順序，O-6）。Thread `01a218b1-6175-7660-bfc1-942cacfbe07c`；`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，由派工者核對符合（run record 事件 24） | `docs/governance/records/audit/issue-45-c1-r1.md`，SHA-256 `b9772984…609e` | **`Verdict: PASS`**；blocking 0、non-blocking 0；RS45-01、RS45-02 為 DA routing signals；C-1～C-4 在契約內 |
| Routing determination（orch-default §7 P6） | Design Authority（`ae69d6aa3b9a656a6`，續派；run record 事件 26） | `docs/governance/records/decisions/decision-20261127-issue45-qda.md`（commit `dd9a2a1`）；CL-DOC-6 | RS45-01、RS45-02 的修改分配給 DOC-4；DOC-3 不需要 correction，不需要 R2 |

- 本 worklog 的第 8 節是 Executor 的 self-verification，不是 audit。R1 record 由 Reviewer 自寫，本節只引用，不改寫或摘選其判定。
- Model diversity：不主張（Bindings 第 5 節）。Executor 是 `claude-opus-5-5`，Primary 是 Codex `gpt-6.1-sol`。
- Executor binding：派工者在事件 21 核對 agentId `ac6d595d04707e052` 全程 (`claude-opus-5-5`, `high`)，197 則，符合。本節的 record-only 附加是同一 assignment 的續派（事件 27）。

### 12.4 最終狀態

- **受審 subject**：`222911eaeee353a1d6bc7a33b6418c58b9c27a8c`（BASE `bd1976e`；只改 `DESIGN.md` 與新增本 worklog）。`DESIGN.md` 的 SHA-256 `e22be3e6e051d1c492394a44cc13d5f8523ea0d5f91082b8fdafa6d17feaf766`。之後只有 record-only 的 commits（orch-default §7 P7）。
- **pytest**：`10542 passed`（Executor 修改前後各一次，第 8.1 節；R1 自行兩輪，各 `10542 passed`）。契約 CLI 四項 OK。
- **沒有任何 API、LLM、網路或 GitHub 呼叫，沒有支出**；沒有讀取、列出或搜尋 `data/`、`.env`、GPX 或保留行程。本節的附加也一樣。
- E1 Lite、E2 仍是 NOT RUN；`DESIGN.md` §11 沒有任何實驗結果。AB-12、SPEC-DOC 與 OC-1 都不因本 Ticket 記為 PASS。
- DOC-3 的 Executor 工作完成；Ticket 的結案由 Orchestrator 依 orch-default §7 P1～P8 判定。

### 12.5 NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| E1 Lite 的正式執行 | NOT RUN | acceptor（正式實驗只在指示下執行；保留行程在此之前不讀取） |
| E2 | 尚未實作；NOT RUN | DA（derive）；acceptor（API 支出授權，RB-4） |
| C1、C2、G-REG、AQ-1 等由私有資料得到的彙總能否由原始資料重現；保留行程的實際隔離歷史 | NOT VERIFIED（本 Ticket 與 R1 只核對逐字轉錄與追蹤中的 evidence，NV45-PRIV） | acceptor（RB-7） |
| 真實道路名稱；FP-3／FP-7 的 200 m、折返門檻、曲率分類、`ridden_share_pct` 在真實資料與真實路線上的表現 | NOT VERIFIED（NV-1、NV-RTE-1、NV-RTE-2） | acceptor（RB-7、真實路線請求的指示）；設計由 DA |
| 產品中 Planner 提示的效果、真實 LLM 呼叫 | BLOCKED（W-PLN-LIVE）；NOT RUN | acceptor（支出授權，RB-4）；DA |
| C3 的氣象署半部 | BLOCKED（授權碼尚未申請） | acceptor（RB-3） |
| `OPENSSL_CONF` 對傳輸層的影響 | NOT VERIFIED | DA |
| 其他作業系統、Python 版本、瀏覽器；GitHub 上 Markdown 錨點的實際行為 | NOT VERIFIED（只在 Windows、Python 3.11.2 執行） | DA；連結核對：DOC-4 |
| 保留行程封存在真實檔案系統上的斷電行為 | NOT VERIFIED（C-R2-22-01） | acceptor（W-E1-RUN） |
| R1 reviewer 全程 binding 的觀測 | 已由派工者核對（事件 24）；R1 record 自身記 NOT VERIFIED by reviewer（NV45-BIND） | Orchestrator（已完成） |
| W-TGPX-TURN（折返位置輸入） | 尚未實作 | DA；改變 B2 或真實檔案：acceptor |
