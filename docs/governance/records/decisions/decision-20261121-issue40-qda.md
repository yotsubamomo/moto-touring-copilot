# Decision record — Issue #40（APP-2）的 BLOCKED C-0 與 concerns C-1～C-6

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue40-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md` 事件 14），#40 的 Executor 回報 BLOCKED 之後、targeted correction 與 R1 之前；HEAD `1e1ef3c` |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-APP v1（`derivation-spec-app.md` §6.0 E-1、E-4、§6.2、§6.3、DD-APP-1、RS-4、RS-11、RS-12、RS-15～RS-17、FI-1、§4.10）；SPEC-UI0 v1 的 CL-UI0-1 的適用範圍（第 2.1 節） |
| 讀過的證據 | `docs/governance/records/worklog/issue-40.md` 第 5 節 D-1～D-15、第 12 節 C-0～C-7（APP-2 實作 commit `f38aaae`，worklog commit `7eb5137`）；`tests/test_ui0_skeleton.py` 第 1～140 行（`APP_SOURCES`、`parsed_sources`、`string_constants` 與使用它們的測試）；`derivation-spec-ui0.md` §4 CL-UI0-1、§8；`decision-20261118-spec-ui0-phase-acceptance.md` 第 7～9 節；`prototype/index.html` 第 355 行（`RULE_NAME`）、第 566～606 行（採用的條件、來源證據、天氣、加油安排的表）、第 640～660 行（待確認事項與四張卡片）、第 700～760 行（全部候選、FAIL 統計、重新規劃紀錄）；`docs/ui/UI_DESIGN.md` §6；`docs/ui/UI_FLOW.md` §4、§7；`src/moto_copilot/plan/schema.py` 的 `BEST_STATUSES`；`derivation-spec-app.md` 全文（含 §13） |
| **結論** | **C-0：採 (a)。** CL-UI0-1 的適用範圍是 Skeleton 的檔案（`app/ui0_*.py`），不是 `app/` 的全部；`tests/test_ui0_skeleton.py` 的 `APP_SOURCES` 改為只掃描 `ui0_*.py`（一行），由 APP-2 的 targeted correction 進行，經 APP-2 的 R1 審查。這不重開 SPEC-UI0、不需要 acceptor（CL-APP-6）。**C-1**：APP-3 可以在 `mtc_app/texts.py` 只增加常數；標籤的文字依 CL-APP-7 的表（多數取自 G3 原型與 UI_DESIGN、UI_FLOW）。**C-2**：在 E-4 的範圍內（CL-APP-8）。**C-3**：示範入口的日期固定為情境的日期（CL-APP-9，APP-2 的修改）。**C-5、C-6**：知悉，在契約內。APP-2 需要 targeted correction（R-40-1～R-40-4），之後照常 R1。不改變 accepted 語義、acceptor 已確認的文字或 G3；不重開已結案的 Spec；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

C-0 是 Executor 回報的契約衝突，C-1～C-6 是 Executor 的 concerns；沒有 FA ruling，也沒有 Reviewer finding（#40 還沒有 R1）。本 DA 對這些問題沒有被證據推翻的先前決定：C-0 的衝突來自 SPEC-UI0 的測試寫法與 SPEC-APP 的 DD-APP-1 同時存在，本 DA 在 derivation 時沒有核對到那個測試的掃描範圍。(D1) 也不成立：C-0 的三個選項中 (b) 被 Streamlit 的 `sys.path` 行為與 HT-2 排除，(c) 的字串匯入被 Implementation Profile 的「不弱化既有驗證」排除，(a) 由 CL-UI0-1 的原文裁決（第 2.1 節）。

## 2. 裁決

### 2.1 C-0（BLOCKED）：UI-0 測試的掃描範圍

**事實（獨立核對）。** `tests/test_ui0_skeleton.py` 第 20 行 `APP_SOURCES = sorted(APP_DIR.glob("*.py"))`；`parsed_sources()` 與 `string_constants()` 以它為範圍，供 `test_app_depends_only_on_streamlit_and_the_standard_library`、`test_app_never_reads_writes_or_logs_uploaded_content`、`test_no_green_success_alert_is_used`、`test_app_never_creates_or_writes_a_rule_result_or_plan_status`、`test_screen_text_has_no_forbidden_claims` 等使用。寫這個測試時 `app/` 只有 Skeleton 的四個檔。CL-UI0-1 的原文是：「程式放在 `app/`。只依賴 Streamlit 1.67.0 與標準函式庫；不匯入 `src/moto_copilot/` 的任何模組（DESIGN §9.2：UI Prototype 使用 Mock Data，不依賴 `src/`）。」它規範的是 **UI-0 Skeleton 的程式**；`derivation-spec-ui0.md` §8 同時預告「UI Delta Review 之後的正式整合 Tickets 會以本 Skeleton 為起點」，而 `DESIGN.md` §9.2 的 `app` 列寫明正式介面依賴 `planner`、`ingest`、`pace`。所以「`app/` 下的每一個 `.py` 都不得匯入 `moto_copilot`」不是 SPEC-UI0 的語義，而是當時只有 Skeleton 時的測試寫法。

**三個選項的判斷。**
- **(b) 移動入口：不採用。** `streamlit run` 把腳本所在的目錄放進 `sys.path`；入口移到子目錄就匯入不到 `app/` 下的 `mtc_app`、`mtc_demo`，除非入口自己修改 `sys.path`（HT-2 不允許）或改變 package 的配置。這只為了避開一個測試的掃描範圍而改變 HT-1 的指令與 DD-APP-1 的配置，而且移到 `app/` 以外的位置與 `DESIGN.md` §9.1 的 `app/` 不一致。
- **(c) 其他：不採用。** 以字串匯入規避靜態檢查，是弱化既有驗證以換取通過（Executor 已正確拒絕）；把入口的內容搬進 `ui0_` 前綴的檔名則會把正式入口誤標為 Skeleton。
- **(a) 採用。** 把掃描範圍限定為 Skeleton 的檔案，正好是 CL-UI0-1 規範的對象；Skeleton 的四個檔受到的檢查完全不變。

**裁決（CL-APP-6）。**
1. **CL-UI0-1 的適用範圍是 `app/ui0_*.py`**（Design Authority 對自己在 SPEC-UI0 寫的 clarification 的釐清，治理 §5.3 第 2 類）。`app/` 的其他檔案依各自所屬的 Spec（SPEC-APP 的 DD-APP-3、E-7、E-8）受檢查。
2. **`tests/test_ui0_skeleton.py` 只改一行**：第 20 行改為 `APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`；該檔其他任何部分不修改。SPEC-APP §6.0 E-1「既有測試不修改」對這一行例外，只限這一行。
3. **防止掃描範圍默默變空**：APP-2 在自己的測試檔增加一個測試，斷言 `tests/test_ui0_skeleton.py` 的 `APP_SOURCES` 恰好是 `ui0_guard.py`、`ui0_mock_app.py`、`ui0_scenarios.py`、`ui0_texts.py` 四個檔（R-40-2）。
4. **被移出 UI-0 掃描的新檔案仍受同等的檢查**：UI-0 掃描對所有 `app/*.py` 施加、而對 SPEC-APP 的檔案仍然適用的三項——不呼叫 `open`、`print`、`exec`、`eval`；不使用 `st.success`；畫面文字沒有 E-7 的禁用說法——APP-2 以既有或新增的 SPEC-APP 測試對 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 施加，並在 worklog 列出測試名稱（R-40-2）。另外兩項是 Skeleton 特有的，不延伸：「只匯入 Streamlit 與標準函式庫」由 DD-APP-3 取代；「不建立規則結果或計畫狀態」由 DD-APP-4 取代（示範後端的合成規則 3 依 DM-3 合法地產生 RuleResult，只在 `mtc_demo`）。
5. **由誰、什麼 authority、是否重開 SPEC-UI0。** 這一行由 APP-2（#40）的 targeted correction 修改，屬 SPEC-APP 的工作，經 #40 的 R1 審查，並在 SPEC-APP 的 SIA 中涵蓋；authority 是 Design Authority（本 record），不是 acceptor 的保留事項（RB-5 不含測試；`docs/ui/` 與 `prototype/` 不受影響）。**不重開 SPEC-UI0**：SPEC-UI0 的受審對象（四個 Skeleton 檔）與它們受到的每一項檢查都不變，SPEC-UI0 phase acceptance 引用的 evidence 仍然成立；本 DA 依治理 §3.8 判定不需要對 SPEC-UI0 另作審後驗證，條件是 `tests/test_ui0_skeleton.py` 在修改後仍全數通過（E-1）、diff 只有這一行（R1 核對）。

### 2.2 C-1：APP-3 需要的標籤

**裁決（CL-APP-7）。**
1. **位置**：APP-3 可以在 `app/mtc_app/texts.py` **增加**常數（不修改、不刪除既有的常數），每個常數註明出處類別（(S)、(C)、(G3)、(DA)）。§6.3 的範圍依此擴大到「`texts.py` 的新增常數」；E-7 照常適用。
2. **文字**：RS-\* 與 CL-APP-4 中已以引號寫出的字就是準確的文字。尚未寫出的，以及與 G3 原型不一致而本 DA 改為對齊 G3 的，依下表（G3 表示逐字取自 `prototype/index.html`、`UI_DESIGN.md` 或 `UI_FLOW.md`；DA 表示本 record 新定）：

| 位置 | 文字 | 出處 |
| --- | --- | --- |
| RS-4 四張卡片 | 「最晚的可行出發時間」「典型抵達」「保守抵達」「時間餘裕」 | DELTA §9；UI_DESIGN §6（G3） |
| RS-4 待確認事項的標題 | 出發前要確認的事項（{n} 項） | G3 原型 |
| RS-3 | 「里程」 | DELTA §6 |
| 各區塊的標題 | 「說明」「採用的條件」「加油安排」「天氣」「來源證據」「全部候選」「重新規劃紀錄」「最終輸出的驗證」 | G3 原型、UI_FLOW §6 |
| RS-6 | 「出處」 | DA |
| RS-15 每條規則的標題 | 「規則 1 日照與期限」「規則 2 油量」「規則 3 天氣」「規則 4 路況」；RS-18 的「規則 5 可追溯」 | G3 原型的 `RULE_NAME`（取代 RS-15 的「規則 {n}」） |
| RS-15 UNKNOWN 的四項 | 「缺失的項目」「原因」「來源與時間」「人工確認指引」 | UI_FLOW §7（G3） |
| RS-11 欄名 | 「代號」（`evidence_id`）「資料來源」（`source`）「來源類型」「時間」「版本」「涵蓋範圍」 | G3 原型；「版本」是 DA |
| RS-11 表格說明（示範入口） | 來源證據。示範模式的每一列都是合成的資料；「模擬」旁的文字是結果中標示的類型。 | DA（依 UI_DESIGN §4 的規則） |
| RS-12 列名 | 「日期」「最早可出發時間」「{DEADLINE_LABELS}」「出發油量」「行程型態」「起點」「目的地或公路」「途經點」「路線來源」「休息策略」「休息安排」「補給安排」「資料模式」 | G3 原型（「休息安排」「補給安排」取代 RS-12 的「排入的休息」「加油停留」）；DELTA §8 的新增列 |
| RS-12 的值 | 休息安排：每一筆「{checkpoint_label}：{fmt_minutes(duration_s)}（休息）」或「（加油停留）」，以「、」相接，沒有時「沒有休息」（G3）；補給安排：每一筆計畫加油站的 `checkpoint_label`，以「、」相接，沒有時「不加油」（G3）；資料模式：`snapshot`「Snapshot Mode（固定的資料快照）」、`live`「一般模式」（G3）；途經點沒有時「—」 | 見左 |
| RS-16 欄名 | 「出發時間」「典型抵達」「保守抵達」「時間餘裕」「計畫狀態」「FAIL 或 UNKNOWN 的規則」「標籤」 | G3 原型（加上 RS-16 的「標籤」欄，值是「推薦」或「代表性失敗候選」）；「FAIL 或 UNKNOWN 的規則」的值是「{規則編號}（FAIL）」等以「、」相接，沒有時「—」（G3） |
| RS-16 表格說明 | 最後一輪評估過的候選（唯讀），依出發時間排列。 | DA（G3 的說明提到列的選取，CR-01 之後不適用） |
| RS-7 FAIL 統計 | 欄名「規則」「FAIL 的候選數」；表格說明「各規則的 FAIL 統計（共 {n} 個候選）」；規則列名用上面的 `RULE_NAME` | G3 原型 |
| RS-17 欄名 | 「輪次」「結構化的變更」（值是 `change_summary`，第 0 輪「—」）「評估的候選數」「最佳狀態」；表格說明「初次評估加上最多 2 次重新規劃。只會調整休息與加油安排。」 | G3 原型（取代 RS-17 的「變更」） |
| RS-17 最佳狀態 | `FEASIBLE`、`CONDITIONAL`、`INFEASIBLE` 用 RS-2 的文字；`NO_CANDIDATES`「沒有候選」 | RS-2；G3 原型 |

### 2.3 C-2：E-4 與 Windows 上 AppTest 的 `socketpair`

**裁決（CL-APP-8）：在 E-4 的範圍內。** E-4 的意圖是測試期間沒有對外的網路請求與 LLM 呼叫。Windows 上 asyncio 的 proactor event loop 以 `socket.socketpair()` 建立行程內的自我喚醒管道，標準函式庫以 127.0.0.1 上兩個 socket 的連線模擬它；這不離開行程、不是網路請求。`tests/app_support.py` 的做法可以接受，條件是：(1) `socket.socket.connect` 與 `socket.create_connection` 的拒絕不變；(2) 替換的 `socketpair` 只連到它自己剛在 127.0.0.1 建立的 listening socket，並核對接受的對端就是它自己的 client socket；(3) 有測試證明 (2)，以及其他任何連線仍然失敗（APP-2 已有 `test_e4_the_socketpair_of_the_event_loop_connects_only_to_itself`、`test_e4_the_network_guard_is_in_effect`、`test_e4_an_apptest_run_is_under_the_guard`）。APP-3、APP-4 的 AppTest 沿用同一個 fixture，不另寫。

### 2.4 C-3：示範入口的日期

示範的合成暮光終、加油站營業時間與規則 3 只對應情境的日期（2026-11-22）；騎士改日期時，後端照那些合成輸入判定，例如規則 1 以另一天的暮光終比較，結果會失真。這不是誠實標示能補救的（每一個結果都已標示為模擬），而是示範輸入在別的日期沒有意義。

**裁決（CL-APP-9）。** 示範入口的日期欄位與 Snapshot Mode 開關同樣處理（FI-7）：`disabled=True`，值是目前情境 `preset` 的日期（沒有載入情境時是 `DemoBackend(None)` 的第一個情境的日期），下方 `st.caption` 是 TX-APP-DEMO-DATE「示範模式的合成資料只對應這一天，日期固定。」（DA）。正式入口不受影響（FI-1）。這是 APP-2 的修改（R-40-3）。

### 2.5 C-4～C-7、D-1、D-15

- **C-4**（瀏覽器中 FI-2 的行為）：交 APP-4 的瀏覽器檢查記錄（R-40-APP4-1）；任何到達後端的兩位小數都由 FI-2 擋下，判定不依賴哪一層擋下。
- **C-5**（欄位錯誤等訊息只在當次顯示）：知悉，**在契約內**。SS-2 不增加鍵；這些訊息在下一次互動時消失，畫面上保存的 Outcome 照 SS-4、SS-8 顯示。
- **C-6**（`render` 中途失敗時，之前的元素留在 TX-APP-INTERNAL 之上）：知悉，**在契約內**。PG-5 要求的是不顯示例外的任何內容；之前已畫出的元素都是正常的畫面內容。
- **C-7**：Q-ACC-APP-1 未回覆，RS-8 照 U-16 的現行文字（不變）。
- **D-1**（示範控制以 `render(backend, demo=DemoPanel)` 傳入）：**在契約內**。DD-APP-1 的「呼叫 `mtc_app.page.render(backend)`」包含正式入口不傳 `demo` 的呼叫；DD-APP-2 的「示範後端提供的示範控制」由示範入口依 `DemoBackend.cases()` 組成後傳入，頁面不以模式字串分支判定，只依是否傳入示範控制顯示 PG-4、FI-6、FI-7、CL-APP-9 的元件；「模擬」標籤依 `backend.mode`（PG-3）。寫成 CL-APP-10，避免之後的審查各自解讀。
- **D-15**（`st.set_page_config` 的 `page_title`）：用 PG-1 的標題「Moto Touring Copilot 重機旅遊規劃顧問」，在契約內。

## 3. 必要的 deltas

### 3.1 #40（APP-2）的 targeted correction

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-40-1 | CL-APP-6 第 2 點：`tests/test_ui0_skeleton.py` 第 20 行改為 `APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`；該檔其他部分不修改；修改後 `tests/test_ui0_skeleton.py` 全數通過 | `tests/test_ui0_skeleton.py` |
| R-40-2 | CL-APP-6 第 3、4 點：在 `tests/test_app_page.py` 斷言 UI-0 的 `APP_SOURCES` 恰好是四個 Skeleton 檔；不呼叫 `open`、`print`、`exec`、`eval`，不使用 `st.success`，畫面文字沒有 E-7 的禁用說法——這三項以既有或新增的測試對 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 施加，worklog 列出測試名稱 | `tests/test_app_page.py`；worklog |
| R-40-3 | CL-APP-9：示範入口的日期欄位固定為情境的日期（`disabled=True`），下方 TX-APP-DEMO-DATE；`texts.py` 增加 TX-APP-DEMO-DATE；測試：示範入口中日期不能修改、等於情境的日期、說明逐字相同，正式入口的日期照 FI-1 | `app/mtc_app/page.py`（或 `form.py`）、`texts.py`；`tests/test_app_page.py` |
| R-40-4 | worklog：C-0～C-6 的處置改為「DA 已裁決」並引用本 record；D-12 的 `socketpair` 引用 CL-APP-8；full pytest 的輸出更新（E-1） | `docs/governance/records/worklog/issue-40.md` |

修改後依 E-1～E-9 重新驗證；#40 的 R1 審查包含 R-40-1 的一行 diff（CL-APP-6 第 5 點）。

### 3.2 之後的 Tickets（依 TI-CON-PLN-R29，放在派工 pack 中）

| ID | Ticket | 要求 |
| --- | --- | --- |
| R-40-APP3-1 | APP-3 | 可以在 `app/mtc_app/texts.py` 只增加常數（CL-APP-7 第 1 點）；不修改、不刪除既有常數 |
| R-40-APP3-2 | APP-3 | RS-4、RS-7、RS-11、RS-12、RS-15～RS-18 的標籤、欄名、表格說明與值依 CL-APP-7 第 2 點的表；測試逐字核對 |
| R-40-APP3-3 | APP-3 | AppTest 在 `tests/app_support.py` 的網路 guard 與 `socketpair` fixture 下執行（CL-APP-8），不另寫 guard |
| R-40-APP4-1 | APP-4 | 瀏覽器檢查記錄 FI-2 在前端的實際行為（C-4）；端到端的示範情境以固定的日期執行（CL-APP-9）；AppTest 沿用 CL-APP-8 的 fixture |

## 4. Clarifications（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-6～CL-APP-10，內容如第 2 節。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 都不變）。CL-APP-6 釐清本 DA 在 SPEC-UI0 寫的 CL-UI0-1 的適用範圍，使它與 `DESIGN.md` §9.2 的 `app` 依賴一致；CL-APP-7～CL-APP-10 是 SPEC-APP 內部的設計與釐清。都屬治理 §5.3 第 2 類。
- **不改變 acceptor 已確認的文字或 G3 Frozen Baseline**。CL-APP-7 把 RS-\* 中本 DA 自定的幾個標籤改為逐字使用 G3 原型的文字（原型本身不修改）；新的 (DA) 文字只有「出處」「版本」、RS-11 與 RS-16 的表格說明與 TX-APP-DEMO-DATE。
- **不重開已結案的 Spec**：SPEC-UI0 的受審對象與檢查不變（第 2.1 節第 5 點）；SPEC-APP 尚未結案。
- **不需要 acceptor。** `tests/` 不在 RB-5；本 record 沒有需要 acceptor 回答的問題。
- **Escalation：沒有**（第 1 節）。
- **不觸及 FM-6。**

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git rev-parse --short HEAD`（`1e1ef3c`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；限定在 `docs/`、`tests/`、`prototype/`、`src/` 的搜尋與閱讀。沒有執行 pytest（本 record 沒有修改程式）。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、GitHub、API 或 LLM 請求；沒有修改程式、測試、worklog、run record、`docs/spec/`、`docs/ui/`、`prototype/` 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (C-0～C-6): C-0 採 (a)——CL-UI0-1 的範圍是 `app/ui0_*.py`，`tests/test_ui0_skeleton.py` 的掃描範圍改一行，由 APP-2 修改、經 #40 R1 審查，不重開 SPEC-UI0；C-1 APP-3 可在 `texts.py` 只增加常數，標籤依 CL-APP-7（多數逐字取自 G3）；C-2 在 E-4 的範圍內；C-3 示範入口的日期固定；C-5、C-6 在契約內；APP-2 需要 R-40-1～R-40-4 的 targeted correction；不改變 accepted 語義、已確認的文字或 G3；不需要 acceptor；沒有 escalation。

## 7. 追加裁決（2026-11-21）：#40 R1 的 RS-40-01、F-1 與 OBS-1～OBS-3

| 欄位 | 內容 |
| --- | --- |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md` 事件 18），#40 R1（`Verdict: PASS`）之後、#40 結案與 APP-3 派工之前；HEAD `7678d91` |
| 讀過的證據 | `docs/governance/records/audit/issue-40-c1-r1.md` 全文（R1，Claude path，`Verdict: PASS`，SHA-256 `52153c843ad8de2a922aed5822b2babbd395d05fa218a47bc0dc53a71d7a1cd2`；第 5 節 F-1、第 6 節 RS-40-01 與 OBS-1～OBS-3、第 7 節 NOT VERIFIED）；run record 事件 18；`app/mtc_app/session.py` 第 25～45 行（session state 的鍵常數）；`app/mtc_app/page.py` 與入口中的 `on_click`／`on_change`（只有 `page.py:117` 的載入情境）；`tests/` 中含 `24.1234` 的行（`git grep` 的範圍只限 `tests/`；SPEC-APP 的 `test_app_page.py`、`test_app_backend.py` 與 Run 4 的 `test_plan_con2.py`、`test_planner_pln1.py`～`pln5.py`、`test_validator_val1.py`、`test_integration_pln.py`）；`derivation-spec-pln.md` GD-3；`origin/main` 的 `docs`、`tests`、`src`、`app` 中沒有這個字串（`git grep`，沒有命中）；以 `python -I` 核對 `plan.has_coordinate_pair("0.1234, 0.5678")` 與 `("0.5678 0.1234")` 都是 `True` |
| **結論** | **RS-40-01**：SS-2、PG-4 以反引號寫的是鍵的概念名稱，不是字面值；接受 `mtc-` 前綴，不改名；測試一律經 `session.py` 的常數讀取（CL-APP-11）。**F-1**：DM-1 的 0°N、0°E 規則適用於表示位置的資料（幾何、地點、軌跡、快照、GPX）；偵測器測試的座標樣式哨兵只要求是可追溯的虛構字串。`24.1234, 120.5678` 的出處是本 DA 在 SPEC-PLN GD-3 自訂的範例，可追溯；**APP-1、APP-2 不改**，Run 4 已結案的測試也不改；新的哨兵改用 0°N、0°E 附近的值（CL-APP-12）。這個字串是否與任何私人位置重合是 NOT VERIFIED，只影響 push，列為 acceptor 問題 **Q-ACC-APP-2**（不擋本 run）。**OBS-1～OBS-3**：都在契約內，寫明讀法與 owner（CL-APP-11、CL-APP-13）。**APP-1、APP-2 都不需要程式或測試的修改，不需要 R2**；只有 record-only 的 R-40-5 |

### 7.1 不是 E-DA/D2

RS-40-01 是 routing signal；F-1 是 Low、non-blocking 的 finding，它沒有推翻本 DA 的任何決定（DM-1 沒有寫偵測器哨兵的情形，R1 自己的建議也是「之後需要座標樣式的哨兵時，改用 0°N、0°E 附近的值」）；OBS 只是觀察。(D1) 不成立：F-1 的兩個做法（改測試或不改）後果的差別只在 push 前是否需要 acceptor 確認，而 push 本來就保留給 acceptor（RB-1），可以由現有規則裁決。

### 7.2 RS-40-01：session state 的鍵名

SS-2 的原文是「Session state 的鍵（全部在 `session.py` 定義為常數）」，列出的 `outcome`、`pending`……是各個鍵的角色；SS-2 沒有規定字串值。字串值屬 HOW。**接受**目前的 `mtc-outcome`、`mtc-pending`、`mtc-pending-ctx`、`mtc-submitted`、`mtc-result-meta` 與 `demo_case`，不改名（CL-APP-11）。前綴可以避免與元件的 `key` 衝突，不需要統一 `demo_case`。APP-3、APP-4 的程式與測試一律經 `mtc_app.session` 的常數（`OUTCOME`、`PENDING`、`PENDING_CTX`、`SUBMITTED`、`RESULT_META`、`DEMO_CASE`）讀寫 session state，不寫字面值（R-40-APP3-4、R-40-APP4-2）。

### 7.3 F-1：測試中的座標樣式哨兵

**事實。** `24.1234, 120.5678` 出現在 SPEC-APP 的 `tests/test_app_page.py:64`、`tests/test_app_backend.py:64`、`:742`、`:945`，也出現在 Run 4 已 phase-accepted 的八個測試檔中（SPEC-CON、SPEC-VAL、SPEC-PLN）。它的出處是 `derivation-spec-pln.md` GD-3：本 DA 為「座標」樣式寫的驗收案例（「24.1234, 120.5678」「120.5678 24.1234」擋下），數字是 1234／5678 的順序，不是由任何資料導出。它的用途是測試座標偵測器（`plan.has_coordinate_pair`、GD-3、LM-6）與「不回顯」的哨兵，不是位置資料：它不進入任何路線、軌跡、快照或示範情境。這些 commit 都只在本機；`origin/main` 沒有這個字串。

**裁決（CL-APP-12）。**
1. **DM-1 的範圍。** DM-1 的「座標是 0°N、0°E 附近的虛構值」適用於**表示位置的資料**：示範後端與測試中的路線幾何、地點定義、軌跡點、快照、GPX 位元組、加油站位置。E-3 的「（DM-1）」依此讀。偵測器測試的**座標樣式哨兵**（只為了含有座標的寫法、不表示任何位置的字串）適用 E-3 的另一半：必須是虛構的、出處可以追溯，而且不得取自或接近任何私有資料。
2. **APP-1、APP-2 不改。** 它們的哨兵是 GD-3 的範例，出處可追溯（R1 也判定可追溯）。只為了位置慣例而修改已通過 R1 的測試（APP-1 已結案）會造成審後驗證的成本，而不消除下面第 4 點的問題——同一個字串還在八個已結案的測試檔與 SPEC-PLN 的 record 中。F-1 的處置：**接受（non-blocking），不修改**。
3. **之後的新哨兵**（APP-3、APP-4 與 SPEC-APP 之後的任何 Ticket）用 0°N、0°E 附近的值，例如 `0.1234, 0.5678`（兩個數各有 4 位小數，一個在 −90～90、另一個在 −180～180，符合 GD-3 的條件；本 DA 以 `python -I` 核對 `plan.has_coordinate_pair` 對它與反向寫法都是 `True`）。為使測試仍有意義，每個使用新哨兵的測試模組至少有一個斷言證明偵測器對它成立（R-40-APP3-5、R-40-APP4-3）。
4. **已結案的 Run 4 測試與 GD-3：不修改，交 acceptor 在 push 前確認。** 這個字串是否恰好落在騎士的住家、工作地點或其他私人位置附近，需要私有資料才能核對（NOT VERIFIED；RB-7）。它只在 push 時才會公開，而 push 保留給 acceptor（RB-1），所以以 acceptor 問題 **Q-ACC-APP-2** 處理，不擋本 run 的任何 Ticket。acceptor 回答「需要替換」時，替換已結案的測試是新的 Lightweight work item（acceptor 的直接指示；範圍由 DA 決定：全部測試檔、`derivation-spec-pln.md` GD-3 的範例屬 record 的更正），在 push 之前完成；記為 **TI-APP-SENTINEL-1**（owner DA；Orchestrator 在任何 push 的請求中逐字轉達 Q-ACC-APP-2）。

**Q-ACC-APP-2 的原文**：

> 測試與 SPEC-PLN 的 GD-3 範例使用座標樣式的字串 `24.1234, 120.5678`（以及同一範圍的 `120.5678 24.1234`、`24.12345` 等）來測試座標的偵測與「不回顯」。它是 DA 自訂的虛構範例，不是由資料導出，但大約落在北緯 24.12°、東經 120.57° 附近。這個位置是否接近您的住家、工作地點或其他不希望公開的私人位置？是 → push 之前把這些字串換成 0°N、0°E 附近的值（新的 Lightweight work item，修改 Run 4 與 Run 5 的測試檔與該 record）；不是或您接受 → 維持現狀。這只影響 push；目前所有 commit 都只在本機。

### 7.4 OBS-1～OBS-3

- **OBS-1（間接載入）：在契約內。** DD-APP-3 的「不匯入」規範的是 `app/` 程式自己的 `import`（AST 可以核對的直接匯入）；經由允許的模組（`moto_copilot.planner.run`）在執行時間接載入 `moto_copilot.ingest`、`moto_copilot.routing.valhalla` 不是違反。執行時的不變條件是 E-9 的清單（`anthropic`、`moto_copilot.planner.llm`（正式入口側）、`mtc_demo`（正式入口側）、`ui0_*`、`experiments`）與 E-4、E-8（沒有網路、沒有建立 `ValhallaClient` 或任何 client）。SIA 核對 SAPP-AC5 時依此讀（CL-APP-11）。
- **OBS-2（callback 在 PG-5 的 `try` 之外）：在契約內，加一條限制。** Streamlit 的 callback 在腳本執行之前呼叫，例外會以預設的 `client.showErrorDetails = "full"` 顯示。v1 只有一個 callback（`page.py:117` 的載入情境），它只讀合成的 `preset` 與選單的代號。**限制（CL-APP-13）**：`app/` 的 callback 不處理使用者的輸入（只讀合成資料與元件的 key，不建構 `PlanForm`、`PlanContext` 或前票的輸入型別，不呼叫後端）；需要處理使用者輸入的工作放在腳本本體、PG-5 與 ER-1 的範圍內。之後的工作（G-ING 的上傳、W-APP-CONF）若需要處理使用者輸入的 callback，必須在 callback 內以 `try/except Exception` 只留下一個「下一次執行顯示 TX-APP-INTERNAL」的旗標，或由該 work item 的 derivation 決定是否設定 `client.showErrorDetails`（修改 `.streamlit/config.toml` 需要在該 derivation 中允許）；記入 TI-APP-ING-1、TI-APP-CONF-1。APP-4 列出 `app/` 的全部 callback 並核對這條限制（R-40-APP4-4）。
- **OBS-3（正式入口沒有結果時的「真實 API」標籤）：在契約內，不修改。** PG-3 依 UI_DESIGN §4「還沒有結果時，它描述下一次規劃」；一般模式的下一次規劃，資料模式就是真實 API。v1 的正式入口按「規劃」時以 TX-APP-NOT-READY 明確說明沒有設定，標籤本身不宣稱 API 已設定或已連線。W-APP-CONF 接上提供者時重新檢視（TI-APP-CONF-1 增列）。

### 7.5 Deltas

**#39（APP-1）、#40（APP-2）：不需要程式或測試的修改，不需要 R2。**

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-40-5 | worklog：RS-40-01、F-1、OBS-1～OBS-3 的處置引用本節（CL-APP-11～CL-APP-13）；F-1 記為「DA：接受、不修改；Q-ACC-APP-2 交 acceptor（push 前）」。record-only（orch-default §7 P7），不改變受審 subject 的 identity | `docs/governance/records/worklog/issue-40.md` |
| R-40-APP3-4 | APP-3 | 程式與測試只經 `mtc_app.session` 的常數讀寫 session state（CL-APP-11） |
| R-40-APP3-5 | APP-3 | 新的座標樣式哨兵用 0°N、0°E 附近的值，並在同一個測試模組斷言 `plan.has_coordinate_pair` 對它成立（CL-APP-12） |
| R-40-APP4-2 | APP-4 | 同 R-40-APP3-4 |
| R-40-APP4-3 | APP-4 | 同 R-40-APP3-5 |
| R-40-APP4-4 | APP-4 | 列出 `app/` 的全部 Streamlit callback（`on_click`、`on_change`），以 AST 或程式閱讀核對 CL-APP-13（不處理使用者輸入），worklog 記錄 |

### 7.6 是否改變 accepted 語義；authority

- **不改變 accepted 語義**；CL-APP-11～CL-APP-13 是 SPEC-APP 內部的釐清（治理 §5.3 第 2 類）。**不改變** acceptor 已確認的文字或 G3。**不重開**已結案的 Spec：Run 4 的測試與 `derivation-spec-pln.md` 不修改；SPEC-APP 的 APP-1 不重開。
- **需要 acceptor**：只有 Q-ACC-APP-2，而且只在 push 之前（RB-1、RB-7(3)）；不擋本 run。
- **Escalation：沒有**（第 7.1 節）。**不觸及 FM-6。**

### 7.7 執行紀錄

讀過本節表頭所列的證據。執行：`git rev-parse --short HEAD`（`7678d91`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；R1 record 的 SHA-256（與派工給的 `52153c84…a1cd2` 相同）；限定在 `tests/`、`app/`、`docs/` 的搜尋；`git grep` 限定在 `origin/main` 的 `docs`、`tests`、`src`、`app`；`python -I` 只加入 `src`、只呼叫 `plan.has_coordinate_pair`。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令；沒有網路、API 或 LLM 請求（`git grep` 只讀本機的 remote-tracking ref）；沒有修改程式、測試、worklog、run record 或 FM-6 的檔案。只 stage 本 record 與 `derivation-spec-app.md`，本機 commit，不 push。

Decision (RS-40-01, F-1, OBS-1～3): 鍵名是概念名稱，接受 `mtc-` 前綴；F-1 接受、不修改，DM-1 只規範表示位置的資料，新哨兵用 0°N、0°E 附近的值，`24.1234, 120.5678` 是否接近私人位置交 acceptor 在 push 前確認（Q-ACC-APP-2，TI-APP-SENTINEL-1）；OBS-1～3 在契約內，callback 不處理使用者輸入；APP-1、APP-2 不需要程式修改與 R2；不改變 accepted 語義、已確認的文字或 G3；不重開已結案的 Spec；沒有 escalation。
