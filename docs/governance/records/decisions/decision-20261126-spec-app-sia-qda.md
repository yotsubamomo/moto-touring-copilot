# Decision record — SPEC-APP Spec Integration Audit 的 routing signal RS-SIA-01，與 OBS-1～OBS-4、F-1 的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-spec-app-sia-qda`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md` 事件 46），SPEC-APP 的 SIA（`Verdict: PASS`）之後、DA phase acceptance 派工之前；HEAD `2682733` |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-APP v1（`derivation-spec-app.md` SAPP-AC3、ER-1、PG-5、§8.2；TI-APP-SENTINEL-1） |
| 讀過的證據 | `docs/governance/records/audit/spec-SPEC-APP-c1-r1.md` 全文（SIA，Claude path，`Verdict: PASS`，SHA-256 `c7f75d35c7b55c9134fb8607b5add32ae05b7b625517ae4570cfb0d373ec5b28`；第 3 節 K-6、K-16、K-18，第 4 節 SAPP-AC3 列與 §8.2 的核對，第 5 節 RS-SIA-01，第 6 節 OBS-1～OBS-4，F-1）；run record 事件 46；`app/mtc_app/page.py` 第 160～241 行（`render_outcome`、`render`）；`app/main.py` 第 14～26 行（PG-5）；`derivation-spec-app.md` SAPP-AC3、ER-1、PG-5、§8.2、§13 CL-APP-13、CL-APP-18 |
| **結論** | **RS-SIA-01：採 (b)。** SAPP-AC3 的「例外」是 ER-1 範圍內的例外——產生 Outcome 的後端呼叫與結果區的呈現；它們在 `page.py` 中 fail closed（清除結果、清空路線區與分頁、TX-APP-INTERNAL），SIA 的 K-17 證明。結果區畫完之後的輔助程式（過期提示、欄位錯誤、表單訊息、U-9、資料模式標籤）只在 PG-5 的範圍內，SAPP-AC3 不要求它們清除已畫出的、有效的結果。這種情形記為 **§8.2 的已知限制**（CL-APP-20），並由之後在那一段加入程式、特別是處理使用者輸入的 work item（W-APP-CONF、G-ING）重新處理（TI-APP-ERR-2）。**SAPP-AC3 的 PASS 成立，phase acceptance 不需要等待；不需要重做任何已結案的 Ticket。** **OBS-2**：寫一條明確的 clarification，列出 §8.2 經 §13 增加的項目（CL-APP-21）。**F-1**：TI-APP-SENTINEL-1 的範圍是 push 時含舊哨兵的**每一個追蹤中的檔案**，包含 `docs/handoff/`（CL-APP-21）。不改變 accepted 語義、acceptor 已確認的文字或 G3；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

RS-SIA-01 是 routing signal，SIA 明寫「目前沒有可觀察的 H-4 失效，不列為 finding」；它問的是本 DA 的 SAPP-AC3 與 PG-5 的範圍，沒有推翻本 DA 的任何決定。F-1 是 Low、non-blocking 的 finding，關於 Q-ACC-APP-2 的出現位置，不涉及本 DA 的決定。(D1) 不成立：(a)、(b) 的取捨可以由 SAPP-AC3 的來源（ER-1 的列舉）、H-4 的範圍與「目前沒有合法輸入能到達」的事實裁決（第 2.1 節）。

## 2. 裁決

### 2.1 RS-SIA-01：ER-1 範圍之外的例外

**事實（獨立核對 `page.py`）。** `render` 的順序是：表單與規劃（`S.plan`，在 ER-1 內）→ 追問 → 預留位置 → `render_outcome`（結果區；ER-1 的 `try`，失敗時 `route_area.empty()`、`S.clear_result()`、TX-APP-INTERNAL、兩個分頁回到 TX-APP-IDLE）→ 之後是 `S.stale_reason`、`F.show_errors`、`S.form_messages`、U-9 的起點判定、`data_mode_label` 與「模擬」標籤，都不在 ER-1 的 `try` 內。它們拋出例外時，入口的 PG-5（`main.py`、`demo.py`）只加上 TX-APP-INTERNAL；已畫出的、有效的結果仍在畫面上，`outcome` 仍在 session state，下一次執行時重複同樣的情形；而且過期提示、資料模式標籤可能沒有畫出。這些程式只讀已通過 `validate_plan_response` 的結果欄位（`data_mode` 是 enum；`route_request.origin` 必填）與 Streamlit 元件型別化的欄位值；SIA 只有以 monkeypatch 注入例外才觀察到（K-18），沒有找到合法輸入能到達的路徑。

**判斷。**
- SAPP-AC3 的來源是 ER-1：本 DA 寫 ER-1 時列舉的是「`backend.new_context`、`run.start_plan`、`run.continue_plan` 與 RS 的結果呈現」，SAPP-AC3 的「例外……時……不顯示計畫狀態」保證的是：**不會因為產生或呈現結果的過程失敗而顯示一個不完整或不存在的計畫**。RS-SIA-01 的情形中，被顯示的是一個已通過驗證、完整畫出的結果；失敗的是結果之後的輔助顯示。它不是 SAPP-AC3 要防止的「沒有有效結果卻顯示狀態」。
- 但它有一個真實的弱點：若失敗的是 `stale_reason`，舊結果可能在沒有過期提示的情況下留在畫面上；TX-APP-INTERNAL 同時出現，所以畫面不是「看起來正常」，但這不是 fail closed。
- (a) 要求 PG-5 清除結果並使已畫出的結果區消失：PG-5 在入口，拿不到 `page.py` 內的預留位置，需要重整 `render` 的結構；這是已結案的 APP-2、APP-3 檔案的修改，要另開 Ticket 並經 audit。對一個目前沒有合法輸入能到達的路徑，這個成本不成比例（Bindings 的「不增加治理沒有要求的審查循環」）。
- (b) 的條件是這段程式在 v1 只讀已驗證的值；一旦之後的 work item 在這一段加入會處理使用者輸入或外部資料的程式（W-APP-CONF 的設定提供者、G-ING 的上傳與 Profile 更新），失敗就可能由合法輸入觸發。所以 (b) 必須附上重新處理的觸發條件。

**裁決（CL-APP-20）。**
1. **SAPP-AC3 的「例外」是 ER-1 範圍內的例外**（後端呼叫與結果區的呈現），它們由 ER-1 fail closed；**SAPP-AC3 的 PASS 成立**。
2. 結果區之後的輔助程式（過期提示、欄位錯誤、表單訊息、U-9、資料模式與「模擬」標籤）拋出的例外只在 PG-5 的範圍內：只顯示 TX-APP-INTERNAL，不顯示任何例外的內容；已畫出的有效結果不清除。這列入 **§8.2 的已知限制**：此時畫面可能同時有 TX-APP-INTERNAL 與有效的結果，而且可能缺少過期提示或資料模式標籤；v1 中只有注入例外才能到達。
3. **重新處理的觸發條件（TI-APP-ERR-2）**：任何 work item 在 `page.render` 的結果區之後加入程式，或加入任何處理使用者輸入、檔案或外部資料的程式（W-APP-CONF、G-ING 必然如此），都必須在它的 derivation 中先處理這一項：把該段納入 ER-1 的範圍（失敗時清除結果與已畫出的結果區），或在 PG-5 中清除結果並以已畫出的預留位置重畫；並以注入例外的測試證明過期的舊結果不會在沒有提示的情況下留在畫面上。這與 CL-APP-13 同類。
4. 不需要 acceptor；不需要重做 #39～#42；SPEC-APP 的 phase acceptance 不等待這一項。

### 2.2 OBS-2：§8.2 的本文

**裁決（CL-APP-21 第 1 點）。** 寫明 §8.2「已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋」經 §13 增加的項目，讓只讀 §8.2 的人也能找到：(i) CL-APP-18 第 1 點（示範入口的出發油量欄位顯示）；(ii) CL-APP-20 第 2 點（PG-5 範圍的例外）。此外 TI-APP-TEST-1 指出的 `tests/test_app_results.py:552` 不是任何 AC 的證據（SIA OBS-4 已遵守）。§8.2 的本文照 append-only 不改寫。

### 2.3 F-1：舊哨兵的出現位置與 TI-APP-SENTINEL-1 的範圍

**裁決（CL-APP-21 第 2 點）。** TI-APP-SENTINEL-1 的範圍是：**push 時分支中含 Q-ACC-APP-2 所指字串的每一個追蹤中的檔案**——測試檔、records、worklogs、`docs/handoff/` 的交接文件與任何其他文件，不以目錄限定。Orchestrator 在請求 push 之前，以 `git grep -l -F`（限定明確的路徑：`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`）重新產生出現位置清單，與 Q-ACC-APP-2 一起交 acceptor；`docs/handoff/HANDOFF-2026-11-21.md` 依此納入。acceptor 判定需要替換時，替換由那個 Lightweight work item 在 push 之前完成；交接文件與 records 屬紀錄的更正。本 record 不寫出那個字串。

### 2.4 OBS-1、OBS-3、OBS-4

| ID | 處置 | Owner |
| --- | --- | --- |
| OBS-1：`ace7ae2` 修改了 `docs/handoff/HANDOFF-2026-11-21.md`，pack 沒有寫到 | **在契約內**：它不是 Ticket 的 commit，`docs/handoff/` 由 root `CLAUDE.md` 規定為 session 之間的交接文件；不影響受審實作。之後的審查 pack 列出 Ticket 以外、`docs/governance/` 以外被修改的檔案（R-SIA-3） | Orchestrator |
| OBS-3：SIA 的派工紀錄不在受審 subject 內 | **已由 Orchestrator 在事件 46 補記 binding**；不需要其他處置 | Orchestrator（已完成） |
| OBS-4：SIA 沒有引用 `tests/test_app_results.py:552` | 符合 `decision-20261121-issue41-qda.md` 第 7 節；TI-APP-TEST-1 維持 tracked | DA（tracked） |

## 3. 必要的 deltas

**沒有任何 Ticket 需要 rework；沒有程式或測試的修改。**

| ID | 要求 | Owner |
| --- | --- | --- |
| R-SIA-1 | SPEC-APP 的 DA phase acceptance 引用本 record：SAPP-AC3 依 CL-APP-20 判定；§8.2 的已知項目依 CL-APP-21 第 1 點列出（含 CL-APP-18 第 1 點與 CL-APP-20 第 2 點）；TI-APP-ERR-2、TI-APP-SENTINEL-1 的範圍列入 tracked items | Design Authority（phase acceptance）；Orchestrator 放入派工 pack |
| R-SIA-2 | TI-APP-ERR-2（tracked，加入 TI-APP-CONF-1、TI-APP-ING-1）：W-APP-CONF、G-ING 與任何在 `page.render` 結果區之後加入程式的 work item，依 CL-APP-20 第 3 點處理 PG-5 範圍的例外，並以注入例外的測試證明 | DA（那些 work item 的 derivation） |
| R-SIA-3 | Orchestrator：(i) 請求 push 之前依 CL-APP-21 第 2 點重新產生 Q-ACC-APP-2 的出現位置清單（含 `docs/handoff/`）；(ii) 之後的審查 pack 列出 Ticket 以外、`docs/governance/` 以外被修改的檔案（OBS-1） | Orchestrator |

## 4. Clarifications（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-20、CL-APP-21，內容如第 2.1～2.3 節。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 不變）。CL-APP-20 釐清本 DA 在 SAPP-AC3、ER-1、PG-5 的範圍，並把一項目前不可到達的行為記為已知限制、附上重新處理的觸發條件；CL-APP-21 重述 §8.2 的增列項目與 TI-APP-SENTINEL-1 的範圍。都屬治理 §5.3 第 2 類。
- **不改變** acceptor 已確認的文字或 G3。**不重開**已結案的 Spec 或 Ticket；**不需要 rework**。
- **不需要 acceptor**（Q-ACC-APP-2 維持原狀，只在 push 前，出現位置清單擴大）。**Escalation：沒有**（第 1 節）。**不觸及 FM-6。**

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git rev-parse --short HEAD`（`2682733`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；SIA record 的 SHA-256（與派工給的 `c7f75d35…5b28` 相同）；限定在 `docs/`、`app/` 的搜尋與閱讀。沒有執行 pytest、Streamlit 或瀏覽器。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、API 或 LLM 請求；沒有修改程式、測試、worklog、run record、handoff 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS-SIA-01, OBS-1～4, F-1): SAPP-AC3 的「例外」是 ER-1 範圍內的例外，PASS 成立；結果區之後、只由 PG-5 捕捉的例外列為 §8.2 的已知限制，由 W-APP-CONF、G-ING 等之後的 work item 先處理（TI-APP-ERR-2）；§8.2 的增列項目以 CL-APP-21 寫明；TI-APP-SENTINEL-1 涵蓋 push 時含舊哨兵的每一個追蹤中的檔案（含 `docs/handoff/`）；不需要 rework 已結案的 Ticket，phase acceptance 不等待；不改變 accepted 語義、已確認的文字或 G3；不需要 acceptor；沒有 escalation。
