# Derivation record — SPEC-APP：Streamlit 介面的正式整合（G-APP，mock-only）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-app`（v1，2026-11-21） |
| Spec | **SPEC-APP v1**＝第 2 節引用的既有段落（commit `2a8b838` 的內容）＋第 4 節的 DA 決定＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261121-oc1-run5.md`（第 5 節 frontier 第 1 列；HEAD `2a8b838`，branch `oc1-run5-app`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/ui`、`docs/requirement`、`prototype` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD -- …`，exit 0） |
| 跨 Spec 的依據 | first-run derivation（`decision-20261117-oc1-first-run-derivation.md`）§6 的 G-APP、G-ING、G-RREQ、G-SRC、G-KB 列；`decision-20261120-ui-delta-gate.md`（UI Delta Gate PASS／ACCEPTED，SHA-256 `774cee94…1abe`）；SPEC-UI0 的 derivation、phase acceptance 與 `decision-20261118-issue12-ui0.md`、`-issue12-q1.md`；`derivation-spec-pln.md`（SHA-256 `9b9af082…c5ac`，含 §13 CL-PLN-1～24）；`decision-20261121-spec-pln-phase-acceptance.md`（SHA-256 `0ecd7eca…e1e7`）§4.2、§6；SPEC-CON、SPEC-VAL、SPEC-RTE、SPEC-R1、SPEC-B1、SPEC-E1 的 derivation 與 phase acceptance；`decision-20261120-e1-freeze-preparation.md` §1.2（FM-6）；`decision-20261120-pd5-model.md`；`decision-20261117-high-risk-categories.md` |
| Lane | Formal（Spec＋Tickets＋Orchestrator）：四張 Ticket 與依賴（治理 §3.6-C）；Must 模組 `app/` 的介面設計基線，之後的 G-ING、W-APP-CONF、W-PLN-LIVE 都依賴它（§3.6-B） |
| Tickets | APP-1～APP-4（第 6 節）。Issues 待 Orchestrator 建立（OC-1 §4.1、D-3） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；不改變 acceptor 已確認的文字或 G3 Frozen Baseline。**SPEC-APP v1 把 Streamlit 頁面接上已 phase-accepted 的真實後端程式**（`moto_copilot.planner.run` 經 `validator`、`routes`、`routing` 的 Snapshot Mode、`pace`），以兩個入口提供：**正式入口** `app/main.py`（v1 的每一個產品元件都尚未提供，就在規劃前以固定訊息列出缺少的元件，不呼叫後端、不讀任何檔案）與**示範入口** `app/demo.py`（全部是合成資料、Planner 是腳本化的回覆，畫面全程標示為模擬）。APP-1～APP-4 只需合成資料與腳本化的 transport，**implementation-ready（Issue 建立後）**。真實 Planner、真實資料來源、規則 3、詞彙表與 Profile 檔、GPX 上傳與 Profile 更新（G-ING）、正式入口的設定（W-APP-CONF）都 **BLOCKED 或未 ready**（第 5 節）。AB-1、AB-8 都不能因本 Spec 記為 PASS。不觸及 FM-6。一個 acceptor 問題（Q-ACC-APP-1，不擋執行）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：Must 模組 `app/`；FR7（Profile 區塊與三個畫面、路線摘要、狀態與來源以獨立區塊呈現）、FR1 與 FR6 的介面部分、NFR1～NFR5。
- OC-1 §2.1 第 4 項：UI-0 之後的正式介面整合；UI Delta Review 已由 acceptor 判 PASS／ACCEPTED（2026-11-20），G-APP 的 UI Gate 阻擋解除。
- OC-1 §2.2：不修改 G3 Frozen Baseline（`prototype/index.html`、`docs/ui/` 中標示 G3 Frozen 的文件）；UI 差異只寫在 `docs/ui/UI_CR01_DELTA.md`。本 Spec 不修改 `UI_CR01_DELTA.md`（第 4.1 節 DD-APP-6）。
- OC-1 §2.3：私有資料、付費、憑證的限制；技術選擇 Streamlit 1.67.0。
- OC-1 §3.1：AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-8、AB-10、AB-13 的部分（第 7 節）。§3.2：mock／scripted 的結果不算 AB-1 的實際執行；憑證、付費授權或私有資料授權未到位的部分記為 BLOCKED。§9.1 C-1：AB-1、AB-9 在另有額度前只能 BLOCKED。
- OC-1 §4.1：DA derive `app/` 的 Spec 與 Tickets；Issues 由 Agents 建立（D-3）。
- run record 第 1 節：不新增 API 支出、不建立 `SpendAuthorization`；不讀 `data/`；不改 FM-6、G3；已 phase-accepted 的後端模組不重開；不 push。
- 上位契約（`docs/requirement/requirements_proposal.txt` 第一、四、六節）：①–⑧ 的完整工作流程與 ⑧ Output & Interaction；有依據、可追溯的建議；下一位開發者能依 README 執行。課程文件本身沒有指名 Streamlit；Streamlit 是 OC-1 §2.3 的技術選擇。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| `DESIGN.md` §2.1、§2.2 | FR1、FR2、FR3、FR6、FR7；NFR1～NFR5 |
| `DESIGN.md` §9.1、§9.2 | `app/` 的位置與依賴（`planner`；`ingest`、`pace`；凍結的 UI 規範與 UI 差異說明；不另外增加互動） |
| `DESIGN.md` §9.6 | 單頁設計；設計要求（只在按「規劃」時規劃、過期標示、步驟文字不顯示百分比、推薦候選突出、Snapshot Mode 與模擬標籤、狀態標籤顏色加文字、CONDITIONAL 待確認事項置頂、規則 5 固定模板優先、保守估計與降雨用語） |
| G3 Frozen：`docs/ui/UI_DESIGN.md` | §2 原則、§3 Tokens、§4 狀態的呈現與標籤文字、§5 版面、§6 元件對應、§7 不使用的互動、§8 已知差異（唯讀） |
| G3 Frozen：`docs/ui/UI_FLOW.md` | §1 主要流程、§2 畫面狀態、§3、§4、§5、§6、§7（CR-01 取代的部分依 DELTA）（唯讀） |
| G3 Frozen：`docs/ui/UI_ACCEPTANCE.md` | 第 2 節的條件中 DELTA 第 11.2 節列為「不受影響」或「修改」的部分（唯讀） |
| `docs/ui/UI_CR01_DELTA.md` | 第 2～12 節全部（介面差異、固定句子、CR-P1～CR-D2、元件對應） |
| `docs/cr/CR-01-appendix/ui0_decision_table.md` | 裁決後的 U-1～U-22 |
| `docs/spec/SPEC-001-plan-schema.md` | §2「隱私」；4.1～4.13 的欄位；5.3 指引；**5.5 的固定文字**；§8「介面讀取的欄位」全表；9 節中屬介面的 S 項 |
| `decision-20261120-ui-delta-gate.md` | 第 2 節裁決原文；第 4 節維持不變的 Low 與 NOT VERIFIED 項目 |
| `decision-20261118-issue12-ui0.md` | §2.4（C-1 的整合語義）、§3.3、§4.4（上傳與保存的整合條件） |
| `decision-20261118-issue12-q1.md` | §3.2（「資料快照」標籤）、§7（示範路線） |
| `derivation-spec-pln.md` | RN-1～RN-3、CQ-1～CQ-9、FM-1、FM-2、LM-4、LM-8、LM-11、PD-PRO、PD-VOC、PD-INJ、TL-1～TL-5、AS-1～AS-8；CL-PLN-10、CL-PLN-23、CL-PLN-24 |
| `decision-20261121-spec-pln-phase-acceptance.md` | §4.2（OBS-ALT-1～5、OBS-ALT38-1～5 的處置）；§6 的 R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3、TI-PLN-UX-1、R-33-DOC-1 |
| `decision-20261121-issue37-qda.md` §3.2、`-issue38-qda.md` §2.2～§3.2、`-issue33-qda.md` R-33-DOC-1 | 交接要求的原文 |
| 既有程式（引用，**不修改**） | `moto_copilot.planner.run`（`start_plan`、`continue_plan`、`PlanContext`、`OUTCOME_TYPES` 與七種 Outcome 類別、`PlanResultInvalid`）；`moto_copilot.planner.form`（`PlanForm`、`FormError`、`FREE_TEXT_MAX_CHARS`）；`moto_copilot.planner.types`、`planner.profile`（注入型別）；`moto_copilot.planner.llm.steps.LlmPlanner`、`planner.llm.transport.TransportFailure`、`planner.llm.prompts`（只在示範後端）；`moto_copilot.plan`（`texts`、`tables`、`display`、`validate_plan_response`）；`moto_copilot.routing`（Snapshot Mode、`SnapshotStore`、`build_snapshot`、`request_key`、`target_gpx_route_from_bytes`）；`moto_copilot.pace.build_pace_table`、`timed_rows` |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：歷史 GPX 的上傳、合併、去重複、Profile 更新與涵蓋度的實際計算（G-ING）；正式入口的設定與真實檔案的讀取（W-APP-CONF）；真實的 Planner 呼叫（W-PLN-LIVE）；規則 3 的判定與逐段天氣（W-VAL-R3、W-CON-WX）；暮光終、加油站、路況的真實資料（G-SRC）；詞彙表的內容與知識庫（G-KB、W-PLN-KB）；正式的路線解析（W-PLN-RREQ）；選填的折返位置欄位與目標路線 GPX 的介面上傳（Should）；`DESIGN.md`、`README.md` 的文字同步（G-DOC）；E2。

## 3. Boundary determination

**在 OC-1 boundary 內。**

### 3.1 first-run G-APP 列的前提逐項判定

| 前提 | 判定 | 結果 |
| --- | --- | --- |
| UI Delta Review 通過（acceptor，AB-8） | 已由 `decision-20261120-ui-delta-gate.md` 判 PASS／ACCEPTED；「G-APP 的 UI Gate 阻擋正式解除」「可以依 OC-1 與現行 Bindings 啟動 G-APP Derivation 與 Formal Implementation」 | 成立 |
| 依賴後端各模組 | `planner`（確定性部分與 mock-only 的 LLM 介面）、`plan`、`validator`、`sources`（油量）、`routes`、`routing`、`pace`、`ingest`、`contracts` 都已 phase-accepted。`run` 的入口需要的 `PlanContext` 有十一個欄位，其中**沒有任何一個在產品中有現成的真實來源**（第 3.3 節） | 介面與後端的**程式**可以整合；產品的實際規劃不可能（第 5 節） |

### 3.2 「正式 UI 須接入真實後端」的讀法（BD-APP-1）

acceptor 的 UI Delta Gate 裁決寫：「正式 UI 須接入真實後端並完成自己的驗收，不得將 Mock-data Skeleton 的 PASS 當成正式整合 PASS。」本 DA 的讀法：

1. 「真實後端」相對的是 Skeleton 的做法——情境資料直接寫定狀態，不經過任何判定程式（CL-UI0-5）。所以本 Spec 要求：**畫面上的每一個狀態、規則結果、數值與文字，都由已 phase-accepted 的後端程式產生**（`planner.run` → `validator`、`routes`、`pace`、`plan`），介面不寫定、不計算、不改寫任何判定（DD-APP-4）。
2. 真實的資料來源與真實 API 在 OC-1 §3.2、§9.1 C-1 與 run record 第 1 節已知為 BLOCKED；acceptor 在 Run 4 結束時以「開 G-APP run」指示在這些限制下開始。所以這句話不能讀成「在真實 API 與真實資料到位之前不做 G-APP」。真實資料與真實 API 的部分依 OC-1 §3.2 記為 BLOCKED，**AB-1、AB-8 不因本 Spec 記為 PASS**（第 7 節）。
3. 「完成自己的驗收」＝本 Spec 的 Spec 層級 AC、Spec Integration Audit 與 DA phase acceptance（OC-1 §3.1 AB-8 的「derived Spec 的 AC」）。裁決同時寫「不需要再安排本次 UI Delta 的額外審查」；本 Spec 不安排額外的 acceptor 介面審查。

這是對 acceptor 裁決文字的唯一合理讀法（第 2 點的反面讀法會使 acceptor 同一天的指示自相矛盾），所以不是 acceptor 問題；列為知悉事項 A-5（第 9.1 節）。acceptor 若另有意思，以 acceptor 為準，屆時本 Spec 依治理 §5.3 處理。

### 3.3 不花費時的行為（BD-APP-2）

`PlanContext` 的欄位在產品中的狀態：

| 欄位 | 產品中的來源 | 狀態 |
| --- | --- | --- |
| `planner` | `LlmPlanner(AnthropicTransport(SpendAuthorization))` | **BLOCKED**：沒有支出授權；LM-4「v1 沒有任何產品入口建立它」（W-PLN-LIVE，acceptor） |
| `rule3` | 規則 3 的判定 | **BLOCKED**：TL-4「W-VAL-R3 完成之前，產品沒有預設的實作：這個參數必填，沒有預設值（fail closed）」 |
| `dusk`、`stations`、`road_events` | G-SRC 的工具 | 未 ready（G-SRC 未 derive；暮光終需要氣象署授權碼，RB-3） |
| `vocabulary` | 詞彙表（G-KB） | 未 ready；選哪些公路與地標是 acceptor 的決定（A-4） |
| `profile` | Rider Profile 檔（PD-PRO：「檔案格式與讀取屬 G-APP／G-RREQ」） | 未 ready：檔案格式與位置屬 W-APP-CONF；內容是騎士本人的設定 |
| `resolve_route` | 正式的路線解析（W-PLN-RREQ） | 未 ready |
| `pace` | 騎士的 `user-` 配速表與裁切後軌跡 | 未 ready：讀取與更新屬 G-ING／W-APP-CONF；資料是私有的（RB-7） |

依此，本 Spec 的決定：

1. **正式入口不建立不完整的 `PlanContext`，也不以替代品補上缺少的元件。** 按「規劃」時，先由後端接縫的 `readiness()` 列出缺少的元件；有任何一項缺少就顯示固定訊息 TX-APP-NOT-READY 與缺少的項目，**不呼叫** `start_plan`、不讀任何檔案、不建立任何 transport（BE-2）。
2. **不以 `PlannerUnavailable` 表示「沒有支出授權」。** 另一個可行的做法是以一個總是回報 `not_configured` 的 transport 建立 Planner，讓 `start_plan` 回傳 `PlannerUnavailable`。不採用：(a) 在 v1 它根本到不了 UNDERSTAND，因為 `rule3` 沒有產品實作、`PlanContext` 建不起來；(b) TX-PLANNER-UNAVAILABLE 寫「請稍後再試」，用在設定缺口上是不實的說法（H-3 判定 3.3 第 4 項）。`PlannerUnavailable` 只表示 UNDERSTAND 真的失敗（拒答、輸出不合格、送出前的隱私檢查擋下等，LM-8），介面照它的文字顯示。
3. **示範入口**以合成的輸入與腳本化的 transport 建立完整的 `PlanContext`，經 `LlmPlanner` 與 `planner.run` 走完全部流程（DM-\*）。腳本化 transport 的回覆經 LM-2 的解析與 LM-6 的送出前檢查，和真實呼叫走同一段程式；**它不呼叫任何 API、不產生任何支出**。示範的結果依 H-3、NFR5 全程標示為模擬，不寫成 LLM 的實際表現、AB-1 或 AB-9 的實際執行、E1 Lite 或 E2 的結果（OC-1 §3.2、§9.1 C-1）。
4. 選擇的依據：OC-1 §3.1 AB-1 的證據要求本身就預期「外部 API 不可用時，Snapshot Mode 的結果須標示為 snapshot」；`DESIGN.md` §9.6「Snapshot Mode 供 Demo 使用固定資料，畫面上要有明確的 simulated／snapshot 標籤」；課程要求的是完整的工作流程可以在 Streamlit 上端到端操作。示範入口讓介面與後端的整合在不花費的前提下可以被操作、被測試、被審查；正式入口讓「缺什麼」如實可見。兩者共用同一份頁面程式，所以示範驗證的就是正式入口之後會用的頁面（DD-APP-2）。

### 3.4 其他判定

1. **不新增 Must、不引入 Should、不恢復 Scope Reduction。** 示範入口不是新的產品功能：它不出現在正式入口，不提供任何正式入口沒有的規劃能力，是 `DESIGN.md` §9.6 Snapshot Mode Demo 在 mock-only 條件下的形態。不使用 Google Maps；`ETA_safe` 不是 P90；單一 Planner。
2. **GPX 上傳與 Profile 更新不在 v1。** FR2 的處理（合併、以內容去重複、行程清單接續編號、重建配速表）是 first-run 的 **G-ING**，它有自己未解的設計問題：去重複的鍵、上傳資料的保存位置與期間（DA），以及與保留行程、被排除行程內容相同的檔案如何辨識——凍結前不得開啟那些檔案，雜湊從哪裡來沒有定義（first-run A-4：**acceptor**，RB-7）。`ingest/` 屬 FM-6，不得新增 `.py`。所以 G-ING 不併入本 Spec；v1 的 Profile 區只顯示配速表的涵蓋度摘要與隱私說明，不放上傳元件（PF-\*）。這是分階段實作，不改變 CR-P1、CR-P2 的語義（它們留在 G-ING，第 8.2 節）。
3. **不修改任何已 phase-accepted 的模組**（`src/moto_copilot/` 全部），也不修改 `app/ui0_*.py`、`.streamlit/config.toml`、`pyproject.toml`（第 6.0 節）。本 Spec 需要的所有東西都能由既有的公開介面組成；不需要新的後端 work item。
4. **文字。** 介面上的文字分四類（第 4.10 節）：(S) 直接引用 `plan.texts` 與 `plan.tables` 的常數；(C) acceptor 已確認的文字，逐字複製並寫明出處；(G3) G3 Frozen 文件與原型中的文字，逐字；(DA) 本 record 新定的文字，只用在既有來源沒有文字的地方。**本 Spec 不改動任何 (S)、(C)、(G3) 的文字。** (DA) 文字屬 derived contract 的設計（治理 §5.3 第 2 類），與 SPEC-CON 的 TX-\* 同類，列為知悉事項 A-4。
5. **TI-PLN-UX-1** 需要改動 acceptor 已確認的 U-16 文字的適用方式，本 DA 不決定，列為 acceptor 問題 Q-ACC-APP-1（第 9.1 節）；在回覆前照現行文字顯示。

## 4. DA 決定（SPEC-APP 的一部分）

### 4.1 模組、入口、依賴與共通限制

| ID | 決定 |
| --- | --- |
| DD-APP-1 | **位置。** 新增 `app/main.py`（正式入口）、`app/demo.py`（示範入口）、package `app/mtc_app/`（頁面與後端接縫：`__init__.py`、`backend.py`、`texts.py`、`form.py`、`session.py`、`page.py`、`results.py`）、package `app/mtc_demo/`（示範後端：`__init__.py`、`fixtures.py`、`scripted.py`、`cases.py`、`backend.py`）。檔案分配見各 Ticket。兩個入口都只有幾行：建立後端、呼叫 `mtc_app.page.render(backend)` |
| DD-APP-2 | **同一份頁面程式。** `mtc_app.page.render(backend)` 只透過 BE-1 的接縫取得資料；兩個入口的差別只在傳入的後端，以及示範後端提供的示範控制（DM-6）。頁面程式不以 `isinstance` 或模式字串分支出不同的判定或顯示規則；只有 PG-3、RS-11 的模擬標示依 `backend.mode` |
| DD-APP-3 | **匯入的限制。** `mtc_app`、`app/main.py` 可以匯入：`streamlit`、標準函式庫、`moto_copilot.plan`、`moto_copilot.planner.run`、`moto_copilot.planner.form`、`moto_copilot.planner.types`、`moto_copilot.planner.profile`。**不匯入** `mtc_demo`、`app/ui0_*`、`moto_copilot.planner.llm`、`anthropic`、`experiments`、`moto_copilot.ingest`、`moto_copilot.routing` 的 `valhalla` 與 `http_transport` 模組。`mtc_demo`、`app/demo.py` 另外可以匯入 `mtc_app`、`moto_copilot.planner.llm.steps`、`planner.llm.transport`（只用 `TransportFailure`）、`planner.llm.prompts`、`moto_copilot.routing`（Snapshot Mode、快照與目標 GPX 的函式）、`moto_copilot.pace`（`build_pace_table`、`timed_rows`）；不匯入 `anthropic`、`app/ui0_*`、`experiments`。**沒有任何 `app/` 程式提到** `SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`get_route` 的 live 呼叫或任何 HTTP client |
| DD-APP-4 | **介面不判定。** `app/` 的程式不計算、不寫定、不改寫任何規則結果、計畫狀態、`result_kind`、出發時間、ETA、油量或里程；不讀 Planner 的文字來決定任何東西。介面顯示的每一個數值都取自 Outcome 或 PlanResult 的欄位，以 `plan.display` 的 `fmt_*` 格式化（NFR1）。例外：示範後端的合成規則 3（DM-3）在 `mtc_demo` 內、只供示範入口使用 |
| DD-APP-5 | **只在記憶體中；不留紀錄。** `app/` 不寫檔、不讀檔（示範後端經 `SnapshotStore` 寫入與讀取它自己的合成快照目錄是唯一例外，DM-2）、不寫 log（不使用 `logging`、`print`、`st.write` 例外物件）、不讀環境變數、`.env` 或 `st.secrets`。Session state 不序列化：不開啟 `runner.enforceSerializableSessionState`，不把 Outcome、`PendingRun`、`PlanContext` 或行程描述寫到 session state 以外的任何地方 |
| DD-APP-6 | **不修改 G3 與 DELTA。** `prototype/`、`docs/ui/` 全部（含 `UI_CR01_DELTA.md`）不修改。本 Spec 與 DELTA 的差異（例如 v1 沒有上傳元件）只寫在本 record 與 worklog；需要寫進 DELTA 時屬之後的 work item，依 DELTA 的既有程序 |
| DD-APP-7 | **Skeleton 不進產品路徑**（`derivation-spec-ui0.md` §8）。`app/ui0_*.py` 與其測試維持原狀；新程式不匯入它們，也不複製它們的情境資料。示範後端的情境是經過後端的輸入（DM-4），不是寫定的結果 |

### 4.2 後端接縫（APP-1 的 `mtc_app/backend.py`）

| ID | 決定 |
| --- | --- |
| BE-1 | **`AppBackend` 協定**（`typing.Protocol`）：`mode`（`"product"` 或 `"demo"`）；`readiness() -> tuple[str, ...]`（缺少的元件，取自 BE-3 的代號，依該表順序；空的 tuple 表示可以規劃）；`profile_summary() -> ProfileSummary \| None`；`vocabulary_names() -> tuple[str, ...] \| None`（詞彙表中地點與公路的名稱，依詞彙表順序，只有名稱）；`margin_basis() -> str \| None`（這次規劃所用配速表表頭的 `margin_basis`）；`new_context(*, request_id: str, now: datetime) -> PlanContext`（`readiness()` 非空時呼叫它是程式錯誤：固定訊息的 `RuntimeError`）；`form_extras() -> FormExtras`（BE-5） |
| BE-2 | **`ProductBackend`（v1）**：`mode = "product"`；`readiness()` 回傳 BE-3 的全部代號；`profile_summary()`、`vocabulary_names()`、`margin_basis()` 回傳 `None`；`new_context` 依 BE-1 拒絕。它不讀環境變數、不讀檔、不建立任何 transport 或 client。之後 W-APP-CONF 以各元件的提供者取代這些固定值 |
| BE-3 | **缺少元件的代號與顯示名稱**（TX-APP-MISSING，依此順序）：`planner`「Planner（語言模型）的使用授權」；`vocabulary`「公路與地標詞彙表」；`profile`「Rider Profile 設定檔」；`pace`「個人配速表」；`resolver`「路線的解析」；`sources`「暮光終、加油站與路況的資料來源」；`rule3`「規則 3（降雨機率）的判定」 |
| BE-4 | **`ProfileSummary`**（凍結的 dataclass）：`pace_version`、`n_trips`（表頭的 `n_trips`）、`n_segments`（各類別 `n_segments` 的和）、`total_km`（`float` 或 `None`）、`min_segments`、`categories`（`C1`、`C2`、`C3` 三筆 `CategoryCoverage(category, n_segments, n_trips, sufficient)`；`n_trips` 是 `int` 或 `None`；`sufficient` ⇔ `n_segments ≥ min_segments`）。由 `profile_summary_from(header, categories, rows)` 建立：`rows` 是衍生路段表；`total_km` 與各類別的 `n_trips` 只由 `pace.timed_rows(rows, header["trip_ids"])` 計算（路段長度的和 ÷ 1000；各類別中不同 `trip_id` 的數目），並在建立時核對各類別的計時路段數等於配速表的 `n_segments`，不符時固定訊息的 `ValueError`。`rows` 是 `None` 時這兩項是 `None`。不含座標、日期時間或行程代號以外的任何行程資訊，`repr` 只顯示數目 |
| BE-5 | **`FormExtras`**：`target_gpx_ref: str \| None`（64 個小寫十六進位）與 `target_gpx_label: str \| None`。正式入口 v1 一律 `None`。示範後端由示範情境提供（DM-4 的目標 GPX 情境）。**v1 沒有任何程式依使用者輸入的路徑開啟檔案**（FI-6） |

### 4.3 示範後端（APP-1 的 `app/mtc_demo/`）

| ID | 決定 |
| --- | --- |
| DM-1 | **合成資料的規則**（E-3）：座標是 0°N、0°E 附近的虛構值（公海，與 `tests/routing_synthetic.py` 同一做法），不是任何人騎乘的地點；地名是虛構的中文名稱，一律以「示範」開頭（例如「示範車站」「示範山頂」「示範公路」），不使用真實的地名、住址或店名；行程代號、加油站、配速、時間全部由固定公式產生；沒有任何資料取自 `data/`、GPX 檔或 `experiments/`。不匯入 `tests/` 的輔助模組（產品目錄不依賴測試目錄），需要的合成輔助自己寫在 `fixtures.py` |
| DM-2 | **合成路線快照**：以 `routing.build_snapshot` 建立，存入一個 `SnapshotStore`，根目錄是每個行程（process）以 `tempfile.mkdtemp(prefix="mtc-demo-")` 建立一次的暫存目錄（`st.cache_resource` 或模組層級的懶建立）；不寫到 repo 內、不寫到 `data/`。快照的內容只有 DM-1 的合成資料。這是 `app/` 唯一的寫檔 |
| DM-3 | **合成的工具輸入**：`RiderProfile`（合成的值；`start_anchor` 是合成的「示範出發點」）、`PlaceVocabulary`（合成名稱）、`PaceInputs`（以 `pace.build_pace_table` 在記憶體中由合成衍生路段表建立，不寫檔；`tracks` 是合成的點）、`DuskInput`、`StationInputs`、`RoadEventsInput`、`Rule3Input`。注入的證據都是 `source_type = "simulated"`、`simulated = true`。合成的 `Rule3Input.evaluate` 依情境回傳 PASS、FAIL 或 UNKNOWN 的 RuleResult（必須通過 `validate_rule_result`），或在指定的候選拋出例外（評估失敗的情境）；它**只在 `mtc_demo` 內**，名稱與模組說明寫明「示範用的合成規則 3，不是規則 3 的實作」 |
| DM-4 | **示範情境**（`cases.py`）：每一個情境是凍結的 `DemoCase(case_id, label, preset, script, tools, snapshot_present, target_gpx)`：`preset` 是表單欄位的預填值（FI-\* 的欄位）；`script` 是 UNDERSTAND、REPLAN、EXPLAIN 各步驟依序回覆的文字或 `TransportFailure` 的原因；`tools` 選擇 DM-3 的變化。`label` 以「示範：」開頭。情境合起來**至少**涵蓋：(1) `plan`／FEASIBLE（Planner 的補充說明 `attached`）；(2) `plan`／CONDITIONAL（沒有路況來源，規則 4 UNKNOWN；補充說明被規則 5 拒絕，`rejected`）；(3) 來回行程，途經點的休息沒有方向 → 追問 → 回覆後 `plan`，同一座加油站在去程與回程各一個檢查點；(4) 同一輪追問中有起點、行程型態與休息地點（含 CL-PLN 的 CQ-5 條件式方向題，即 `decision-20261118-issue12-ui0.md` §2.4 的選項 A）；(5) 重新規劃後 `found`；(6) 兩次重新規劃後仍 `infeasible`（有代表性失敗候選與替代方案）；(7) `route_error` 的 `not_in_gazetteer`；(8) `route_error` 的 `snapshot_missing`；(9) `evaluation_failed`；(10) `PreparationFailed`；(11) `PlannerUnavailable`（腳本化的拒答）；(12) `RefuelUnsupported`；(13) `BreakBlocked`；(14) `FormBlocked`（行程描述含門牌的寫法）；(15) 目標路線 GPX（合成位元組）的來回行程；(16) 配速資料涵蓋比例為 0；(17) 配速表的 `margin_basis = "default"`。一個情境可以涵蓋多項。`output_validation_error` 在正常的後端路徑上不會發生（CL-PLN-4 第 5 點：INV-T），不為它造情境；它的顯示以 RS-10 的方式測試。若其他任何一項無法以已 phase-accepted 的公開介面與合法的合成輸入得到，Executor 停止並 route 至 Design Authority，不修改後端、不以 monkeypatch 後端代替 |
| DM-5 | **腳本化的 transport**（`scripted.py`）：`DemoTransport(script)` 實作 `send(system, user_text) -> str \| TransportFailure`；以 `system` 是否等於 `planner.llm.prompts` 的三個常數判斷步驟，依該步驟的清單依序回覆；清單用完或不認得的步驟回傳 `TransportFailure("api_error")`。它不保存 `user_text`、不寫 log。Planner 是 `LlmPlanner(DemoTransport(...))`，所以回覆經過 LM-2 的解析與 LM-6 的送出前檢查。模組說明寫明：腳本化的回覆只展示程式如何處理這些回覆，不是語言模型的行為 |
| DM-6 | **`DemoBackend(case_id: str \| None, *, clock=None)`**（凍結；`None` 表示 `cases()` 的第一個情境）：`mode = "demo"`；`readiness()` 是空的；`cases()` 回傳 DM-4 的情境；`new_context`、`profile_summary`、`margin_basis`、`form_extras` 依 `case_id` 的情境。`app/demo.py` 每次重新執行時以 session state 的 `demo_case`（PG-4）建立它，所以不同 session 的情境互不影響；合成的快照目錄、配速表等不變的資源每個行程只建立一次（`st.cache_resource` 或模組層級的懶建立）。`profile_summary()` 由 BE-4 以合成資料建立（`rows` 有值，所以 `total_km` 與各類別的趟數有值）。`new_context` 每次建立新的 `LlmPlanner(DemoTransport(...))`，其他輸入可以重用（凍結的 dataclass）。`clock` 是時間的來源（測試用固定的 `now`） |

### 4.4 頁面結構（APP-2 的 `page.py`；對應 G3 與 DELTA）

| ID | 決定 |
| --- | --- |
| PG-1 | **由上到下**（UI_DESIGN §5、DELTA §3.1、§5、§6、§12）：(1) 頁首：標題「Moto Touring Copilot 重機旅遊規劃顧問」與資料模式的標籤（PG-3）；示範入口另有示範橫幅與示範控制（PG-4）。(2) Profile 區：`st.expander`「騎士 Profile 與歷史 GPX」（PF-\*）。(3) Trip Planner（FI-\*）。(4) 規劃進度（`st.status`，只在規劃時出現，結束後收合成一行，SS-6）。(5) 追問區塊（SS-3）。(6) 路線確認區塊（RS-3；兩個分頁之上，兩個分頁都看得到）。(7) 結果過期的提示（SS-5）。(8) `st.tabs(["Trip Result", "Validation & Replanning"])`，Trip Result 在第一個 |
| PG-2 | **只用 Streamlit 1.67.0 的標準元件**，元件依 UI_DESIGN §6 與 DELTA §12 的對照；不使用 UI_DESIGN §7 列出的互動；不注入自訂的 HTML、CSS 或 JavaScript（`unsafe_allow_html` 不使用）；`st.set_page_config(layout="centered")`。綠色只用在 PASS 與 FEASIBLE；提示框不使用 `st.success` |
| PG-3 | **資料模式的標籤**（UI_DESIGN §4）：描述畫面上的結果，沒有結果時描述下一次規劃。結果的 `adopted_conditions.data_mode` 是 `snapshot` 時「資料快照」（blue）；是 `live` 時「真實 API」（gray）；沒有結果時依 Snapshot Mode 的開關。示範入口**另外一律**顯示「模擬」（violet），不論結果 |
| PG-4 | **示範入口的頁首**：「模擬」標籤之下是 TX-APP-DEMO-BANNER（`st.info`），之下是示範控制：`st.selectbox`（標籤 TX-APP-DEMO-CASE，選項是情境的 `label`）與 `st.button`（TX-APP-DEMO-LOAD）。按下按鈕時把情境的 `case_id` 存入 session state 的 `demo_case`、以情境的 `preset` 填入表單欄位、清除目前的結果與追問（SS-2）；不自動規劃。正式入口沒有這兩項 |
| PG-5 | **執行中的錯誤**（ER-\*）：兩個入口的 `main` 把 `render` 包在 `try/except Exception`；捕捉到時只顯示 TX-APP-INTERNAL（`st.error`），不顯示例外的類別、訊息或 traceback，不呼叫 `st.exception`。Streamlit 自己的控制例外（`st.rerun`、`st.stop` 使用的 `BaseException` 子類別）不被捕捉；Executor 以 1.67.0 的原始碼核對它們不是 `Exception` 的子類別並記錄 |

### 4.5 Profile 區（APP-2 的 `page.py`）

| ID | 決定 |
| --- | --- |
| PF-1 | 位置與預設狀態依 DELTA §3.1：還沒有配速表（`profile_summary()` 是 `None`）時預設展開，否則預設收合 |
| PF-2 | **有摘要時**（DELTA §3.2）：三張 `st.metric`：「可用的行程數」（`n_trips`）、「可用的路段數」（`n_segments`）、「累計公里」（`fmt_km(total_km × 1000)`；`None` 時顯示「—」）；`st.table` 三列：類別（`plan.tables.CATEGORY_NAMES`）、路段數、來自幾趟（`None` 時「—」）、資料夠不夠（「足夠」／「不足」）；白話說明依 DELTA §3.3：三類都足夠 → U-6 的第三則（`st.info`）；任何一類不足 → 每一個不足的類別一則 U-6 的第二則，〈類別〉換成類別名稱、N 換成路段數、30 換成 `min_segments`（`st.warning`）。`n_trips = 0` 時改用 U-6 的第一則 |
| PF-3 | **沒有摘要時**（正式入口 v1）：TX-APP-PROFILE-NOT-SET（`st.info`）。不得顯示 U-6 的第一則「還沒有歷史 GPX」：那是對資料的陳述，而正式入口 v1 只是沒有設定 |
| PF-4 | **上傳**：v1 不放 `st.file_uploader` 與「更新 Profile」按鈕；固定顯示 TX-APP-PROFILE-UPLOAD-PENDING（`st.caption`）。理由見第 3.4 節第 2 點；之後由 G-ING 加入，並承接 `decision-20261118-issue12-ui0.md` §3.3、§4.4 的條件（TI-APP-ING-1） |
| PF-5 | **隱私說明**：U-7 裁決後的文字（`st.caption`），兩個入口都顯示。摘要不顯示座標、騎乘的日期時間、路線名稱或行程代號，不逐趟列出行程（CR-P5） |
| PF-6 | **可用的公路與地標**（DELTA §4）：Trip Planner 中一個 `st.expander`「可用的公路與地標」，內放 `st.table`（一欄「名稱」），內容是 `vocabulary_names()`；`None` 時內放 TX-APP-VOCAB-NOT-SET。不列座標或代號 |

### 4.6 Trip Planner 的輸入（APP-2 的 `form.py`）

| ID | 決定 |
| --- | --- |
| FI-1 | **欄位**（CR-B1；DELTA §4）：行程描述 `st.text_area`（下方 `st.caption` 是 U-3 的文字）；日期 `st.date_input`（預設是 `+08:00` 的今天）；最早可出發時間 `st.time_input(value=None)`；期限 `st.time_input(value=None)`（FI-3）；出發油量 `st.number_input`（FI-2）；行程型態 `st.radio(["單向", "來回"], index=None, horizontal=True)`；目標路線 GPX 的檔案路徑 `st.text_input`（FI-6）；Snapshot Mode `st.toggle`；「規劃」`st.button(type="primary")`。沒有路線下拉選單；沒有折返位置欄位（Should）。每個欄位有固定的 `key`，值存在 session state |
| FI-2 | **R-37-APP-1**：`st.number_input("出發油量（%）", min_value=0.0, max_value=100.0, step=0.1, format="%.1f", value=None)`。建立 `PlanForm` 之前，app 核對值是有限的數、在 0～100、而且以 `decimal.Decimal(str(v))` 表示時小數最多一位；不符時是欄位錯誤 TX-APP-FE-FUEL-PRECISION，不呼叫後端。值不取整、不修改。`None` 照樣交給 `PlanForm`（`start_fuel_missing` 由 `check_form` 回報；不以滿油代替） |
| FI-3 | **期限的名稱**（CR-B2；DELTA §4、U-9）：行程型態選「來回」時標籤是 `DEADLINE_LABELS["round_trip"]`，「單向」時是 `["one_way"]`；沒選時標籤是「期限」，下方 `st.caption`「來回：最晚回到出發點的時間；單向：最晚抵達終點的時間」（DELTA §4 表中的文字）。Executor 以 AppTest 核對標籤改變時已填的值保留；不保留時改用 U-9 的退路（固定標籤「期限」，名稱寫在欄位下方的 `st.caption`），並在 worklog 記錄。畫面上的結果的起點是出發錨點（`adopted_conditions.route_request.origin.kind == "start_anchor"`）時，期限欄位下方另有 U-9 的句子 |
| FI-4 | **`PlanForm` 的組成**（FM-1）：`plan_date` ＝ 日期；`earliest_departure`、`latest_arrival` ＝ 日期與時間以 `timezone(timedelta(hours=8))` 組成（同一天；一日行程）；`start_fuel_pct` ＝ FI-2 的值；`trip_type` ＝ `None`、`"one_way"`、`"round_trip"`；`free_text` ＝ 欄位的原文（不修剪、不正規化），空字串時是 `None`；`target_gpx_ref` ＝ `form_extras().target_gpx_ref`；`target_gpx_turnaround_km` ＝ `None`；`data_mode` ＝ 開關開啟時 `"snapshot"`，否則 `"live"`。日期或任一時間沒有填時是欄位錯誤（TX-APP-FE-DATE、TX-APP-FE-DEPARTURE、TX-APP-FE-DEADLINE），不建立 `PlanForm`。不建立沒有時區的時間 |
| FI-5 | **欄位錯誤的呈現**（UI_DESIGN §8；DELTA §4）：表單最上方 `st.error` 的錯誤摘要（TX-APP-FIELD-SUMMARY 加每一則錯誤），每一個欄位旁再一次。`FormBlocked.errors` 中有 `message` 的（`free_text_blocked`、`free_text_has_file_name`）顯示它的 `message`，位置是行程描述欄下方（U-2、CR-B6）；其他代碼顯示 TX-APP-FE-\* 中對應的文字（第 4.10 節）。只顯示代碼對應的固定文字，不顯示行程描述的任何部分 |
| FI-6 | **目標路線 GPX 的路徑欄位**：正式入口 v1 中，規劃在 BE-2 的 readiness 之前就停止，所以這個欄位的值不被讀取、不開啟檔案。示範入口中這個欄位是 `disabled=True`，值是情境的 `target_gpx_label` 或空的，下方 `st.caption` 是 TX-APP-DEMO-GPX。**依路徑開啟檔案、計算內容雜湊、在規劃期間保存位元組的做法屬 W-APP-CONF**（第 5 節），不在 v1 |
| FI-7 | 示範入口的 Snapshot Mode 開關固定開啟（`value=True, disabled=True`），下方 `st.caption` 是 TX-APP-DEMO-SNAPSHOT；示範後端不支援一般模式（一般模式會向路線服務取得路線，違反不連網） |

### 4.7 流程、session state 與追問（APP-2 的 `session.py`）

| ID | 決定 |
| --- | --- |
| SS-1 | **按「規劃」**（唯一會觸發規劃的操作，UI_FLOW §1）：(1) `backend.readiness()` 非空 → 存下 `NotReady(items)`，顯示 TX-APP-NOT-READY，結束（不建立表單、不讀檔、不呼叫後端）。(2) FI-4 的 app 層欄位錯誤 → 顯示，結束。(3) 建立 `PlanForm`；`request_id` ＝ `uuid.uuid4().hex`；`now` ＝ 後端的時間來源；`ctx = backend.new_context(...)`；`outcome = run.start_plan(form, ctx)`，整段包在 ER-1。(4) 依 SS-4 存下並顯示 |
| SS-2 | **Session state 的鍵**（全部在 `session.py` 定義為常數）：`outcome`（最後一個 Outcome 或 `NotReady`）；`pending`（`run.Clarification` 的 `pending`）與 `pending_ctx`（它的 `PlanContext`）；`submitted`（產生目前顯示結果的那一次的欄位值快照）；`result_meta`（那一次的 `margin_basis()`）；示範入口另有 `demo_case`（情境代號字串，PG-4）。表單欄位的值由各元件自己的 `key` 保存。不存其他物件。清除目前的結果時，`outcome`、`pending`、`pending_ctx`、`submitted`、`result_meta` 一起清除 |
| SS-3 | **追問（R-38-APP-1、CL-PLN-23）**：只以 `isinstance(outcome, run.Clarification)` 辨認。把 `outcome.pending` 與這次的 `ctx` 原樣存入 `pending`、`pending_ctx`（同一個行程的 session state；不讀取、不序列化、不複製、不交給 `apply_answers`）。區塊是 `st.chat_message("assistant")`，內容：TX-APP-CLARIFY-INTRO；`outcome.request["questions"]` 依序每一題一個元件——`options` 不是 `None` 時 `st.radio(options, index=None)`，是 `None` 時 `st.number_input(min_value=1, max_value=600, step=1, value=None)`（整數分鐘）；題目文字照 `text` 顯示，不改寫；最後 `st.button("回覆並繼續規劃")`。**必答**的題目是 `options` 為 `None` 或 `topic` 不是 `"other"` 的題目（CQ-1～CQ-3、CQ-6、CQ-7）；其他題目（CQ-4、CQ-5）可以不答。按下時有必答題沒有答 → TX-APP-CLARIFY-INCOMPLETE，不呼叫後端。否則 `answers` ＝ `{題目序號: 選項字串或 int}`（只放有回答的題目），呼叫 `run.continue_plan(pending, answers, pending_ctx)`（ER-1），然後清除 `pending`、`pending_ctx`，依 SS-4 處理新的 Outcome。只有一輪：`continue_plan` 不會再回傳 `Clarification`；若回傳，視為程式錯誤（ER-1） |
| SS-4 | **Outcome 的分派**：只以 `isinstance` 對 `run` 匯出的類別辨認（`FormBlocked`、`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`Clarification`、`PreparationFailed`、`PlanOutcome`），不讀 `repr`、不以類別名稱字串判斷、不自行建構任何 Outcome（CL-PLN-24），不以 `del` 或 `object.__setattr__` 改動它們（OBS-ALT38-2）。`PlanOutcome` 依 `result_kind` 交給 RS-\*。`FormBlocked` 與 app 層欄位錯誤不清除目前的結果（舊結果保留、依 SS-5 標示過期）；其他 Outcome 取代目前的結果；`Clarification` 時舊結果清除 |
| SS-5 | **結果過期**（UI_FLOW §1；DELTA §3.5）：`submitted` 存下產生目前結果時的欄位值（行程描述、日期、兩個時間、出發油量、行程型態、目標 GPX 欄位、Snapshot Mode）；目前的欄位值與它不同時，在 PG-1 第 7 個位置顯示 `st.warning`：TX-APP-STALE，`{原因}` 是 TX-APP-STALE-FIELDS（列出變更的欄位名稱，以「、」相接）。舊結果保留，不自動重算；資料模式標籤仍描述舊結果。v1 沒有 Profile 更新，所以沒有 Profile 的過期原因 |
| SS-6 | **規劃進度**：呼叫後端之前 `st.status(TX-APP-STEPS-RUNNING, expanded=True)`，內容是 TX-APP-STEPS（固定的步驟清單，說明這次會做的步驟，不宣稱進度、不顯示百分比）；呼叫結束後 `update(label=TX-APP-STEPS-DONE, state="complete", expanded=False)`。規劃同步執行 |
| SS-7 | **表單在追問期間被修改**：`pending` 存在而目前的欄位值與 `submitted` 不同時，清除 `pending`、`pending_ctx` 與追問區塊，顯示 TX-APP-CLARIFY-CANCELLED（`st.warning`）。理由：`continue_plan` 使用的是 `pending` 中的舊表單，修改之後再回覆會默默用舊的條件規劃 |
| SS-8 | **不顯示計畫的 Outcome**：`PlannerUnavailable` 的 `message`、`RefuelUnsupported` 與 `BreakBlocked` 的每一則 `messages`，顯示在行程描述欄下方（`st.error`；DELTA §7.1「回到表單，在行程描述欄下方顯示固定訊息」）；兩個分頁顯示 TX-APP-NO-PLAN。`PreparationFailed` 的 `message`（U-17）以 RS-9 的共用版面顯示在兩個分頁（沒有採用的條件與來源證據，因為沒有 PlanResult）。`NotReady` 在兩個分頁顯示 TX-APP-NOT-READY 與項目。沒有結果時兩個分頁顯示 TX-APP-IDLE |

### 4.8 結果的呈現（APP-3 的 `results.py`）

欄位的來源一律依 SPEC-001 §8「介面讀取的欄位」。函式以 PlanResult（`PlanOutcome.result` 的複本）與 `result_meta` 為輸入，可以在沒有 Outcome 的情況下以已通過 `validate_plan_response` 的 dict 測試。

| ID | 決定 |
| --- | --- |
| RS-1 | **依 `result_kind` 的總表**：`plan` → 計畫狀態標籤（推薦候選的 `plan_status`）＋RS-3＋RS-4＋RS-6。`infeasible` → INFEASIBLE 標籤＋RS-3＋RS-7。`route_error` → RS-8。`evaluation_failed` → RS-3＋RS-9。`output_validation_error` → RS-3＋RS-10。**只有 `plan` 與 `infeasible` 顯示計畫狀態標籤**；`route_error`、`evaluation_failed`、`output_validation_error` 不顯示任何計畫狀態、候選、逐條規則結果、出發時間或「最晚的可行出發時間」（R-PLN-APP-3；H-4 的顯示鏈；DELTA §7、CR-C2） |
| RS-2 | **狀態標籤**（UI_DESIGN §4 的文字與顏色；`st.badge`）：FEASIBLE「FEASIBLE 可行」green；CONDITIONAL「CONDITIONAL 有條件可行」yellow；INFEASIBLE「INFEASIBLE 不可行」red；PASS「PASS 通過」green；FAIL「FAIL 未通過」red；UNKNOWN「UNKNOWN 無法判定」gray。搜尋狀態的標籤不使用（DELTA §9） |
| RS-3 | **路線確認區塊**（DELTA §6；CR-R1～CR-R4）：`st.container(border=True)`：行程型態（`TRIP_TYPE_LABELS`）與起訖（`adopted_conditions.route_request` 的 `origin`、`destination`（公路時加進入端）、`via` 的 `name`，以「 → 」相接；目標 GPX 時寫「目標路線 GPX」）；`st.metric("里程", fmt_km(route.distance_m))`；主要道路名稱依 `route.road_names` 的順序全部列出；路線來源標籤（gray）：`routing`「路線引擎」、`target_gpx`「目標路線 GPX」、`trip`「示範路線」；「資料快照」標籤（blue）與快照時間（RS-5）；`route.leg_length_diff_flag` 為真時 `st.info(TX_LEG_LENGTH_DIFF)`，百分比以 `fmt_pct1(route.leg_length_diff_pct)` 代入；路權提醒：`routing` 時 `TX_RIGHT_OF_WAY_ROUTING`，其他 `TX_RIGHT_OF_WAY_GPX_OR_TRIP`（`st.caption`）。**不顯示** `engine_time_s`、座標、`snapshot_id` 以外的任何識別碼 |
| RS-4 | **Trip Result（`plan`）**，順序依 DELTA §8：狀態標籤；CONDITIONAL 時待確認事項（推薦候選中每一條 UNKNOWN 規則的 `manual_check_guidance`，`st.warning`，下方 TX-APP-SELF-CHECK）；四張 `st.metric`：TX-APP-CARD-DEPART（只在 `evaluation.completed` 為真時使用這個標題；`plan` 必然如此）、「典型抵達」（`eta_typ_end`）、「保守抵達」（`eta_safe_end`）、「時間餘裕」（`fmt_minutes(time_margin_s)`）；來回行程時兩張抵達卡片下方 `st.caption` TX-APP-ROUND-ARRIVAL；`st.caption(TX_ETA_NOTE)`，`result_meta.margin_basis == "default"` 時再加 `TX_DEFAULT_MARGIN`；路線摘要一行（行程型態、里程、`road_names` 依序去掉重複後的前三個，以「、」相接）；涵蓋比例的句子（`ridden_share_pct` 是正整數 → `TX_COVERAGE_POSITIVE`，0 → `TX_COVERAGE_ZERO`，`None` → `TX_COVERAGE_NULL`；`st.info`）；說明（RS-6）；採用的條件（RS-12）；加油安排（RS-13）；天氣（RS-14）；來源證據（RS-11）。值是 `None` 時卡片顯示「—」，不補值 |
| RS-5 | **「資料快照」標籤**（`decision-20261118-issue12-q1.md` §3.2、§5；CR-R3）：`route.route_source == "routing"`，而且 (a) `adopted_conditions.data_mode == "snapshot"`，或 (b) `data_mode == "live"` 而 `EV-ROUTE` 的 `snapshot_at` 早於 `adopted_conditions.requested_at`（一般模式重用既有快照）時顯示，旁邊是 TX-APP-SNAPSHOT-AT（`snapshot_at` 以 `fmt_time` 格式化，含日期）。目標 GPX 與示範路線沒有這個標籤。(b) 在 v1 沒有任何入口會產生，以單元測試證明 |
| RS-6 | **說明**（DELTA §9；CR-C3；AS-4）：`planner_text_status == "attached"` 時，`explanation.text` 必須以 `planner_text` 結尾；顯示模板部分（`text` 去掉結尾的 `planner_text`），再顯示 `planner_text`，下方 `st.caption("Planner 的補充說明")`。不是 `attached` 時只顯示 `text`，沒有任何提示（不顯示「已改用固定模板」）。`attached` 而 `text` 不以 `planner_text` 結尾是程式錯誤（ER-1）。`explanation.citations` 非空時，在說明下方以清單列出每一筆的 `title` 與 `locator`（標題「出處」）；v1 的後端一律是空清單（W-PLN-KB） |
| RS-7 | **無可行解**（UI_FLOW §4；DELTA §9；CR-D1、CR-D2）。Trip Result：INFEASIBLE 標籤、`infeasibility_report.summary`（`st.error`）、TX-APP-INF-POINTER、採用的條件、來源證據。Validation & Replanning：原因摘要；各規則的 FAIL 統計（`fail_counts`，`st.table`）；`representative` 不是 `None` 時：代表性失敗候選（對應 `plan_id` 的候選）的出發時間、INFEASIBLE 標籤、TX-APP-REP-METHOD、TX-APP-NOT-VALID；替代方案（`alternatives[].text` 的清單，下方 TX-APP-ALT-NOTE）；代表性失敗候選的逐條規則結果（RS-15）；全部候選（RS-16）；重新規劃紀錄（RS-17）。`representative` 是 `None` 時不顯示統計與代表候選 |
| RS-8 | **路線錯誤**（DELTA §7.1；CR-R2）：在路線確認區塊的位置 `st.error`：`route_error.message`，再「可以怎麼做」與 `route_error.actions` 的清單；文字照結果顯示，不改寫（TI-PLN-UX-1 見 Q-ACC-APP-1）。兩個分頁顯示 TX-APP-NO-ROUTE；Trip Result 分頁仍顯示採用的條件（RS-12）。沒有路線確認區塊、里程、道路名稱或狀態 |
| RS-9 | **評估失敗**（DELTA §7.2、§7.3；CR-C2）：兩個分頁 `st.error(TX_EVALUATION_FAILED)`；Trip Result 分頁照常顯示採用的條件與來源證據；路線確認區塊照常。不顯示 `evaluation.failure`、候選數、狀態、出發時間或任何「無可行解」的說法 |
| RS-10 | **輸出驗證錯誤**（UI_FLOW §2；DELTA §7.3；D13、D14）：兩個分頁 `st.error(TX-APP-OUTPUT-ERROR)`；Trip Result 分頁顯示採用的條件與來源證據；路線確認區塊照常。不顯示狀態、`explanation`（它是 `null`）、`recommended_plan_id` 指向的候選或任何候選。測試以一個由示範後端的 `plan` 結果改成 `output_validation_error` 形狀、並通過 `validate_plan_response` 的 dict 進行 |
| RS-11 | **來源證據**（UI_DESIGN §4；DELTA §8；G3 N5、N6）：每一列：`source`、類型標籤、時間（依 `plan.tables.SOURCE_TIME_FIELDS` 取 `fetched_at`／`snapshot_at`／`built_at`，以 `fmt_time` 格式化；沒有時「—」）、`version`（沒有時「—」）、`coverage`。類型標籤：`live_api`「真實 API」gray、`snapshot`「資料快照」blue、`simulated`「模擬」violet、`local_derived`「本地衍生資料」gray、`local_config`「本地設定檔」gray；`simulated = true` 的列一律「模擬」。**示範入口中每一列都標「模擬」，結果中的類型寫成標籤旁的文字**（UI_DESIGN §4「原型的資料全部是模擬的…正式產品預計標示的類型寫成標籤旁的文字」）：示範的 `EV-ETA`、`EV-PROFILE`、`EV-ROUTE` 由後端標為本地衍生資料、本地設定檔與資料快照（AS-6），但它們的內容是合成的，所以畫面上不得只標它們的結果類型 |
| RS-12 | **採用的條件**（DELTA §8；U-22；CR-B2）：`st.table` 的列：日期、最早可出發時間、期限（名稱依 `DEADLINE_LABELS[trip_type]`）、出發油量（`fmt_pct`）、行程型態、起點、目的地或公路（含進入端）、途經點、路線來源、休息策略（`TX_REST_POLICY[rest_policy]`）、排入的休息（每一筆：檢查點標籤（`checkpoint_label`）、分鐘數、用途）、加油停留、資料模式。`conflicts` 的每一筆 `message` 以 `st.info` 顯示在表格之上，照原文 |
| RS-13 | **加油安排**（DELTA §8；CR-C4）：推薦候選的 `fuel_plan.checkpoints` 依原順序，每列：檢查點標籤、來回行程時「去程／回程」（索引不大於 `route.turnaround_checkpoint_id` 的檢查點是「去程」，之後是「回程」；CL-PLN-17）、典型抵達、保守抵達、抵達時油量（`fmt_pct`；`None` 時「—」）、「計畫加油」（是／否）、營業狀態（TX-APP-STATION：`OPEN`「營業中」、`CLOSED`「未營業」、`UNKNOWN`「無法確認」、`NOT_APPLICABLE`「—」）。Executor 核對 `fuel_plan.checkpoints` 是 travel order 並記錄 |
| RS-14 | **天氣**：v1 的候選 `weather` 一律是空清單（SC-3，W-CON-WX），顯示 TX-APP-WEATHER-NONE；不顯示任何降雨機率、預報時段或高降雨機率提醒。之後 W-CON-WX 有資料時依 DELTA §10 另行實作 |
| RS-15 | **逐條規則結果**（UI_FLOW §6、§7；SPEC-001 4.6 的 Q25 對應）：規則 1～4 各一個 `st.container(border=True)`：標題「規則 {n}」與 RS-2 的標籤、`reason`；UNKNOWN 時再列四項：「缺失的項目」（規則編號與 `reason`）、「原因」（`plan.tables.REASON_CLASSES[reason_class]`，加 `reason`）、「來源與時間」（`evidence_ids` 指到的證據的 `source` 與時間；空清單時 TX-APP-NO-SOURCE）、「人工確認指引」（`manual_check_guidance`），下方 TX-APP-SELF-CHECK。`reason_code` 不顯示 |
| RS-16 | **全部候選**（DELTA §9；CR-D1）：`st.expander("全部候選")` 內 `st.dataframe(hide_index=True)`，不開啟列的選取；只放最後一輪的候選（`round_index` 最大者），依出發時間排列；欄：出發時間、典型抵達、保守抵達、計畫狀態（RS-2 的文字）、標籤（「推薦」或「代表性失敗候選」）。只在 `plan` 與 `infeasible` 顯示 |
| RS-17 | **重新規劃紀錄**（UI_FLOW §5）：`st.table`：輪次、變更（`change_summary`；第 0 輪「—」）、評估的候選數、最佳狀態；表格下方是最後一輪 `stop_reason` 的 TX-APP-STOP。只在 `plan` 與 `infeasible` 顯示 |
| RS-18 | **最終輸出的驗證**（UI_FLOW §6）：`plan` 時在 Validation & Replanning 顯示一次：「規則 5」與 `explanation.rule5.result` 的標籤（必然是 PASS）。`infeasible` 時不顯示這一區塊（沒有說明輸出） |
| RS-19 | **R-PLN-APP-3**：不顯示、不記錄 `rule5_log` 的任何部分（含 `untraceable_values`）、`status_origin`、`reason_code`、`evaluation.failure`、`replan_rounds[].changes` 的原始內容（只顯示 `change_summary`）、`adopted_conditions.free_text`（採用的條件只列結構化的欄位；行程描述只在它自己的欄位中）。後端固定模板中依規則引用的原文（追問的 `text`、`conflicts[].message`、U-12 的訊息）照原文顯示 |

### 4.9 錯誤的處理（ER-\*；R-PLN-APP-2）

| ID | 決定 |
| --- | --- |
| ER-1 | `backend.new_context`、`run.start_plan`、`run.continue_plan` 與 RS 的結果呈現，各包在 `try/except Exception`：捕捉到任何例外（含 `PlanResultInvalid`、設定或程式錯誤的 `TypeError`／`ValueError`／`RuntimeError`）時，清除 `pending`、`pending_ctx` 與目前的結果，顯示 TX-APP-INTERNAL；**不顯示**例外的類別、訊息、V-ID 或 traceback，不寫 log，不把例外物件存入 session state |
| ER-2 | 不在任何 `except` 區塊內建構 `DuskInput`、`StationInputs`、`RoadEventsInput`、`Rule3Input`、`RiderProfile`、`PlaceVocabulary`、`PaceInputs`、`PlanForm` 或 `PlanContext`（OBS-ALT38-4）；`except` 區塊內只做 ER-1 的清除與顯示 |
| ER-3 | 不開啟 traceback 的 locals 擷取（不使用 `traceback.TracebackException(capture_locals=True)`、`logging.exception`、`st.exception`、`sys.excepthook` 的改寫）；不以 `except BaseException` 的處理作為隱私保證（OBS-ALT-1～3） |
| ER-4 | 例外之後沒有 retry；騎士可以再按一次「規劃」 |

### 4.10 介面文字

**(S) 引用**：`plan.texts` 的 `TX_RIGHT_OF_WAY_ROUTING`、`TX_RIGHT_OF_WAY_GPX_OR_TRIP`、`TX_LEG_LENGTH_DIFF`、`TX_COVERAGE_POSITIVE`、`TX_COVERAGE_ZERO`、`TX_COVERAGE_NULL`、`TX_ETA_NOTE`、`TX_DEFAULT_MARGIN`、`TX_EVALUATION_FAILED`、`TX_REST_POLICY`；`plan.tables` 的 `DEADLINE_LABELS`、`TRIP_TYPE_LABELS`、`CATEGORY_NAMES`、`CHECKPOINT_KIND_LABELS`、`REASON_CLASSES`、`SOURCE_TIME_FIELDS`；`plan.texts.checkpoint_label`。以 `import` 使用，不複製。Outcome 與 PlanResult 中的文字（`FormError.message`、`PlannerUnavailable.message`、`messages`、追問的 `text` 與 `options`、`route_error`、`conflicts[].message`、`explanation`、`infeasibility_report`、RuleResult 的 `reason` 與 `manual_check_guidance`、`change_summary`）照原文顯示。

**(C) acceptor 已確認的文字**（逐字，複製到 `mtc_app/texts.py`，每個常數註明出處）：U-3（`UI_CR01_DELTA.md` §4 行程描述欄的說明）；U-6 三則（DELTA §3.3）；U-7（DELTA §3.4）；U-9「出發點不是住家；回到家的時間請自行加上。」（DELTA §4）；DELTA §4 期限未選時的說明「來回：最晚回到出發點的時間；單向：最晚抵達終點的時間」；DELTA §5 的按鈕「回覆並繼續規劃」；DELTA §9 的「Planner 的補充說明」「這不是有效的建議」；DELTA §6 的路線來源標籤「路線引擎」「目標路線 GPX」「示範路線」與「資料快照」；DELTA §7.1 的「沒有可用的路線，尚未規劃」與「可以怎麼做」。

**(G3) G3 Frozen 的文字**（逐字）：UI_DESIGN §4 的狀態標籤文字（RS-2）與「模擬」「資料快照」「真實 API」；UI_DESIGN §5 的分頁名稱；`prototype/index.html` 的「尚未規劃。填好上方的條件後按「規劃」。」（TX-APP-IDLE）與「原因、代表候選與替代方案在「Validation & Replanning」分頁。」（TX-APP-INF-POINTER）；DELTA §3.1 的區塊標題「騎士 Profile 與歷史 GPX」與 §4 的「可用的公路與地標」。

**(DA) 本 record 新定的文字**（用在既有來源沒有文字的地方；APP-2 寫入 `mtc_app/texts.py`，每個常數註明「DA，derivation-spec-app §4.10」）：

| ID | 文字 |
| --- | --- |
| TX-APP-NOT-READY | 這個環境還沒有完成規劃所需的設定，這次沒有產生計畫。尚未提供：{items}。 |
| TX-APP-MISSING | BE-3 的七個名稱；`{items}` 以「、」相接 |
| TX-APP-PROFILE-NOT-SET | 尚未設定個人配速表，這裡沒有涵蓋度摘要。 |
| TX-APP-PROFILE-UPLOAD-PENDING | 歷史 GPX 的上傳與 Profile 的更新尚未提供；這裡的摘要來自目前的個人配速表。 |
| TX-APP-VOCAB-NOT-SET | 公路與地標詞彙表尚未設定。 |
| TX-APP-INTERNAL | 系統發生內部錯誤，這次沒有產生計畫。請再按一次「規劃」；仍然失敗時，請回報這個問題。 |
| TX-APP-NO-PLAN | 這次沒有產生計畫，原因見上方的訊息。 |
| TX-APP-OUTPUT-ERROR | 由固定模板組成的說明沒有通過規則 5（可追溯檢查），這次不顯示計畫狀態與建議的出發時間。請回報這個問題；你可以再按一次「規劃」。 |
| TX-APP-FIELD-SUMMARY | 請修正下列欄位後再按「規劃」： |
| TX-APP-FE-DATE | 請選擇日期。 |
| TX-APP-FE-DEPARTURE | 請填寫最早可出發時間。 |
| TX-APP-FE-DEADLINE | 請填寫{deadline_label}。（`{deadline_label}` 是 FI-3 的目前名稱；沒選行程型態時是「期限」） |
| TX-APP-FE-FUEL-PRECISION | 出發油量請輸入整數或一位小數（0–100%）。 |
| TX-APP-FE（FM-2 代碼） | `start_fuel_missing`：出發油量是必填的（0–100%）。`start_fuel_out_of_range`：出發油量要在 0 到 100% 之間。`no_route_input`：請填寫行程描述，或提供目標路線 GPX 的檔案路徑。`free_text_too_long`：行程描述最多 {n} 個字元。（`{n}` ＝ `FREE_TEXT_MAX_CHARS`）`target_gpx_ref_invalid`：目標路線 GPX 無法使用，請確認檔案。`turnaround_without_gpx`、`turnaround_invalid`：折返位置的設定不正確。`departure_not_on_plan_date`：最早可出發時間要在所選的日期當天。`deadline_not_after_departure`：{deadline_label}要晚於最早可出發時間。`window_over_24h`：最早可出發時間到期限不能超過 24 小時。`naive_datetime`：時間的設定不正確，請重新選擇。（`free_text_blocked`、`free_text_has_file_name` 用 `FormError.message`） |
| TX-APP-CLARIFY-INTRO | 規劃前還需要你補充下列項目。只有這一輪；回答完後按一次「回覆並繼續規劃」。 |
| TX-APP-CLARIFY-INCOMPLETE | 還有必須回答的題目沒有回答。 |
| TX-APP-CLARIFY-CANCELLED | 表單已修改，先前的追問已取消；請再按一次「規劃」。 |
| TX-APP-STALE | 結果已過期。{reason}下方仍是上次規劃的結果；請按「規劃」重新計算。 |
| TX-APP-STALE-FIELDS | 已修改的欄位：{fields}。 |
| TX-APP-STEPS-RUNNING | 規劃中… |
| TX-APP-STEPS | 這次規劃依序：理解行程描述、取得路線、估計抵達時間、驗證計畫與重新規劃、組成結果。 |
| TX-APP-STEPS-DONE | 規劃結束 |
| TX-APP-CARD-DEPART | 最晚的可行出發時間（DELTA §9 的標題） |
| TX-APP-ROUND-ARRIVAL | 回到出發點的時間 |
| TX-APP-SELF-CHECK | 自行確認不會把這條規則改為 PASS。 |
| TX-APP-NO-SOURCE | 沒有可用的來源 |
| TX-APP-SNAPSHOT-AT | 快照時間：{time} |
| TX-APP-REP-METHOD | 選法：FAIL 的規則數最少；平手時取出發時間最晚的。 |
| TX-APP-ALT-NOTE | 替代方案未經驗證，不會自動執行。 |
| TX-APP-STATION | RS-13 的四個值 |
| TX-APP-STOP | `found`：找到可用的出發時間，停止重新規劃。`max_replans`：已重新規劃 2 次，不再重新規劃。`no_valid_change`：沒有提出合法的調整，提前停止。`not_materially_different`：提出的調整和前一輪沒有實質差異，提前停止。 |
| TX-APP-WEATHER-NONE | 這次的結果沒有逐段的天氣資料，這裡不顯示降雨機率。 |
| TX-APP-DEMO-BANNER | 示範模式：畫面上的資料全部是合成的，Planner 的回覆是預先寫好的腳本，不是語言模型的輸出。結果只用來展示介面與程式的流程，不是真實行程的建議，也不是實驗結果。 |
| TX-APP-DEMO-CASE | 示範情境（模擬） |
| TX-APP-DEMO-LOAD | 載入情境 |
| TX-APP-DEMO-SCRIPT | 示範模式的 Planner 依情境的腳本回覆，不會理解修改後的文字；修改行程描述之後，結果可能是「系統目前無法處理這段行程描述」。（行程描述欄的 U-3 說明之下，只在示範入口） |
| TX-APP-DEMO-SNAPSHOT | 示範模式只使用合成的路線快照，不呼叫路線服務。 |
| TX-APP-DEMO-GPX | 示範模式不讀取檔案；目標路線 GPX 由示範情境提供（合成）。 |

**用語**（E-7）：上表與介面上的任何文字都不把保守估計稱為 P90 或任何百分位數；不把降雨機率的提醒稱為官方警特報；不宣稱個人配速比 Google Maps 或一般導航準確；不把折返判斷或其他啟發式門檻寫成已驗證；隱私說明不宣稱檔案只留在使用者的電腦上、不寫入磁碟或只留在記憶體；國道檢查不寫成道路主管機關的驗證；腳本化的結果不寫成語言模型的表現、AB-1 或 AB-9 的實際執行、E1 Lite 或 E2 的結果；輸入保護不寫成能擋下所有私人位置、檔名或路徑（R-33-DOC-1、CL-PLN-9）。

### 4.11 How to Run（HT-\*）

| ID | 決定 |
| --- | --- |
| HT-1 | 在 repo 根目錄、Git Bash：示範入口 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`；正式入口 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py`。環境需要 `.venv` 中的 Streamlit 1.67.0（`pyproject.toml` 的 `ui` extra）。`.streamlit/config.toml` 使伺服器只聽 `localhost`、不送使用統計 |
| HT-2 | 兩個入口在 Streamlit 把腳本所在的 `app/` 放進 `sys.path` 的前提下匯入 `mtc_app`、`mtc_demo`；Executor 以實際啟動核對並記錄（APP-4）。入口不修改 `sys.path`（`PYTHONPATH=src` 提供 `moto_copilot`） |
| HT-3 | 測試：`.venv/Scripts/python.exe -m pytest -q`（AppTest，headless，不啟動伺服器） |
| HT-4 | `DESIGN.md` §10 與 `README.md` 的「安裝與執行」以 HT-1～HT-3 更新，屬 G-DOC（TI-APP-DOC-1）；本 Spec 不修改這兩份文件 |

### 4.12 FM-6、FG-6、FG-8

- 本 Spec **不修改** FM-6 的 16 個檔（`contracts/` 的四個檔、`ingest/`、`pace/`、`experiments/e1_lite/` 下的 `.py`）與分析計畫檔，也不在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`。新程式只在 `app/` 的新檔與新測試。E1 的凍結（FM-20261120-01）不受影響（TI-FRZ-1 的回答：**不觸及**）。
- `ingest_version` 不變（FG-6）；新檔都不在 FM-6 的目錄內，FG-8 不適用。
- `app/` 匯入 `pace`（示範後端）與 `planner`；`pace`、`ingest`、`contracts`、`experiments/e1_lite/` 都不會匯入 `app/`。

## 5. BLOCKED 與未 ready 的部分（都不是 Ticket）

| ID | Work item | 缺什麼 | Required authority |
| --- | --- | --- | --- |
| **W-PLN-LIVE** | 正式入口的真實 Planner（`LlmPlanner(AnthropicTransport(SpendAuthorization))`）；AB-1、AB-9 的實際執行；OBS-ALT-4、5 與 R-37-LIVE-1、Q-ACC-37-1 | 開發與 Demo 的支出授權（額度、用途、跨次累計） | **acceptor**（RB-4、RB-3）；之後 DA derive |
| **W-VAL-R3**、**W-CON-WX** | 規則 3 的產品實作（沒有它 `PlanContext` 建不起來，TL-4）；逐段天氣與 DELTA §10 的天氣表 | 氣象署的真實回應、鄉鎮界線（SB-3、SB-4、SB-5） | **acceptor**（RB-3、C3）；之後 DA |
| **G-SRC** | 暮光終、加油站與營業時間、路況事件的產品來源（TL-1～TL-3 的提供者） | G-SRC 的 derivation；暮光終需要氣象署授權碼 | **DA**（derivation）；**acceptor**（RB-3） |
| **W-PLN-KB**、**G-KB** | 詞彙表的內容與檔案、知識庫與 `citations` | 詞彙表選哪些公路與地標 | **acceptor**（A-4、C-1）；DA（Spec） |
| **W-PLN-RREQ** | 正式的 `resolve_route`（PlaceRef → 引擎請求；目標 GPX 的路線來源接線） | 詞彙表的 Spec 與內容 | **acceptor**（A-4）；DA |
| **G-ING**（未 ready，部分需要 acceptor） | 歷史 GPX 多檔上傳、合併、以內容去重複、行程清單接續編號、重建 `user-` 配速表、涵蓋度摘要的實際計算（FR2；CR-P1、CR-P2、CR-P6 的 Profile 部分） | 去重複的鍵、上傳資料的保存位置與期間、行程清單與雜湊欄位的設計（DA）；與保留行程、被排除行程內容相同的檔案如何辨識（凍結前不得開啟它們；雜湊從哪裡來）；`ingest/` 屬 FM-6 | **DA**（derivation）；**acceptor**（first-run A-4、RB-7：保留行程與被排除行程的內容或雜湊；TI-FRZ-1：若需要改 FM-6） |
| **W-APP-CONF**（新，未 ready） | 正式入口的設定：Rider Profile 檔的格式與位置（PD-PRO）、詞彙表檔、配速表目錄、快照目錄、目標路線 GPX 依路徑讀取（內容雜湊、位元組只在規劃期間保存、路徑不進結果）；把 BE-2 的固定值換成各元件的提供者 | 依賴 G-KB、G-ING、W-PLN-RREQ、G-SRC、W-VAL-R3、W-PLN-LIVE；Profile 檔的內容是騎士本人的設定 | **DA**（derivation，在上述依賴有 Spec 之後）；以騎士的真實檔案核對：**acceptor**（RB-7） |
| **NV-APP-REAL** | 真實 GPX、真實檔名、住家附近的位置、真實 Profile 在介面上的表現 | 讀取私有資料的授權 | **acceptor**（RB-7 的逐路徑授權） |
| **AB-1 的實際執行** | ①–⑧ 在 Streamlit 上以真實資料與真實 Planner 的端到端紀錄 | 上列全部 | **acceptor**（RB-3、RB-4、A-4、RB-7）；之後 DA |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-APP v1，`docs/governance/records/decisions/derivation-spec-app.md`（commit <建立 Issue 時本檔所在的 commit>）第 4 節；所屬 Outcome Contract：OC-1」。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程；**不得以 `ls`、`test`、`find`、`cat` 或類似指令探測任何名為 `data` 或 `.env` 的路徑**，需要核對追蹤狀態時只用 `git ls-files -- 'data/*' '.env'` 的計數；`cd` 或 `git worktree add` 失敗就立即停止。不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY`；不執行 `experiments/` 下任何腳本；**不呼叫任何 LLM API，不建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client**；不發出任何對外的網路請求，測試也不發出。搜尋一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。

**不得修改**：`src/`（全部）、`experiments/`（全部）、`app/ui0_*.py`、既有測試檔與 `tests/conftest.py`、`tests/routing_synthetic.py`、`DESIGN.md`、`README.md`、`docs/`（`docs/governance/records/worklog/` 下該 Ticket 的 worklog 除外）、`prototype/`、`pyproject.toml`、`.streamlit/`、`.gitignore`、其他 records。**不得在 `ingest/`、`pace/`、`experiments/e1_lite/` 下新增 `.py`**。可以新增或修改的只有該 Ticket「範圍」列出的 `app/` 檔案、該 Ticket 的新測試檔、`tests/app_support.py`（測試的共用輔助：網路 guard、`app/` 的 `sys.path`、合成的上傳等；由第一張需要它的 Ticket 建立，之後的 Ticket 只增加內容）與 worklog。必須修改其他檔案時，停止並 route 至 Design Authority。

**FM-6。** 每張 Ticket 都**不觸及** FM-6 的 16 個檔與分析計畫檔；必須觸及時停止並 route（TI-FRZ-1，交 acceptor）。

**共通的充分證據要求。**
- E-1：`.venv/Scripts/python.exe -m pytest -q` 的完整輸出記在 worklog，全數通過；不新增 xfail／skip；`tests/test_ui0_skeleton.py`、`tests/test_streamlit_theme.py` 與其他既有測試保持通過、不修改。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果（引用本 record 的 ID、DELTA 的 CR-\* 與 SPEC-001 的 S、D 編號）。
- E-3：測試與示範資料全部是合成的（DM-1）；diff、截圖與 worklog 中沒有真實軌跡、住家附近的座標、真實檔名或私人位置。
- E-4：**沒有網路、沒有 LLM 呼叫**：每個新測試模組以 fixture 把 `socket.socket.connect` 與 `socket.create_connection` 換成會拋出例外的函式，並有一個測試證明它生效；AppTest 在同一個 guard 下執行；worklog 記錄測試期間沒有建立 `anthropic.Anthropic`（以 `sys.modules` 沒有 `anthropic` 或以 monkeypatch 計數證明）。
- E-5：worklog 附 `git diff --stat <BASE>..<subject>`，證明「不得修改」的路徑沒有變更；另附 `git diff --name-only <BASE>..<subject> -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py` 為空。
- E-6：對標示的高風險類別，依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄。
- E-7：用語依第 4.10 節末段；(S) 文字以 `import` 使用（AST 證明 `mtc_app/texts.py` 沒有重複 `plan.texts` 的字串常數）；(C)、(G3)、(DA) 文字與本 record 逐字相同（測試以本 record 列出的字串為準）。
- E-8：AST 測試證明 DD-APP-3 的匯入限制、DD-APP-5 的禁止事項（沒有 `open`、`write_text`、`logging`、`print`、`os.environ`、`os.getenv`、`st.secrets`、`dotenv`、`st.exception`、`unsafe_allow_html`；`mtc_demo` 只在 DM-2 的位置寫檔）、DD-APP-3 的禁止名稱（`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`）。
- E-9：子行程 `python -I` 加入 `src` 與 `app` 後 `import mtc_app.page`（與 `import main` 的同等匯入）之後 `sys.modules` 沒有 `anthropic`、`moto_copilot.planner.llm`、`mtc_demo`、`ui0_mock_app`、`ui0_scenarios`、`ui0_texts`、`ui0_guard`、任何 `experiments` 模組；`import mtc_demo` 之後沒有 `anthropic`、`ui0_*`、`experiments`。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 APP-1 後端接縫與示範後端（`app/mtc_app/backend.py`、`app/mtc_demo/`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `app/mtc_app/__init__.py`（不匯入任何子模組）、`app/mtc_app/backend.py`（BE-1～BE-5）、`app/mtc_demo/__init__.py`、`fixtures.py`、`scripted.py`、`cases.py`、`backend.py`（DM-1～DM-6）；新測試 `tests/test_app_backend.py` |
| AC | (1) BE-2：`ProductBackend().readiness()` 等於 BE-3 的七個代號依序；`new_context` 拋出固定訊息的 `RuntimeError`；其他方法回傳 `None`；建立與呼叫時沒有讀環境變數、沒有開檔（monkeypatch 計數）。(2) BE-4：`profile_summary_from` 以合成資料得到的數目與手算相同；計時路段數與 `n_segments` 不符時拒絕；`rows = None` 時兩項是 `None`；`repr` 不含行程代號。(3) DM-4 的 17 項每一項都由至少一個情境以 `run.start_plan`（追問的情境再 `run.continue_plan`）實際得到，`isinstance` 判斷的 Outcome 與 `result_kind`、計畫狀態、`planner_text_status`、`stop_reason` 都符合該項；每一個 PlanResult 與 ClarificationRequest 通過 `plan.validate_plan_response`。(4) DM-5：每一次規劃 transport 的呼叫次數不超過 4（RN-3）；送出的每一份 `user_text` 通過 `planner.llm.privacy` 的檢查（LM-6；以 transport 內計數，不保存文字到測試之外）；腳本用完時是 `api_error`。(5) DM-3：注入的證據都是 `simulated`；`Rule3Input.evaluate` 的結果通過 `validate_rule_result`。(6) DM-2：快照只寫在 `mtc-demo-` 前綴的暫存目錄；repo 的工作目錄在測試前後沒有新增檔案（`git status --porcelain` 比對，只限 `app/`、`tests/`）。(7) DM-1：全部座標的絕對值 ≤ 1；全部地名以「示範」開頭；沒有任何字串含 `.gpx` 的真實路徑或磁碟代號。(8) E-4、E-8、E-9 |
| 排除 | 頁面與文字（APP-2）；結果的呈現（APP-3）；任何正式的元件提供者（W-APP-CONF 等） |
| 依賴 | 無（只依賴已 phase-accepted 的後端） |
| AB | AB-1、AB-8、AB-10、AB-13 的部分 |
| 高風險類別 | **H-3**（腳本化的 Planner 與合成資料不得寫成實際表現；示範的標示：判定 3.3 第 3、4 項）、**H-2**（合成快照的寫出位置、示範資料中的座標與地名、送給 transport 的內容：判定 3.2 第 1、3、4 項）、**H-4**（示範用的合成規則 3 產生規則結果，必須只在 `mtc_demo`：判定 3.4 第 1 項） |
| FM-6 | 不觸及 |

### 6.2 APP-2 頁面、輸入、流程與 session state（`texts.py`、`form.py`、`session.py`、`page.py`、兩個入口）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `app/mtc_app/texts.py`（第 4.10 節的全部 (C)、(G3)、(DA) 文字）、`form.py`（FI-1～FI-7）、`session.py`（SS-1～SS-8；ER-1～ER-4）、`page.py`（PG-1～PG-5、PF-1～PF-6；結果區以 APP-3 的函式名稱為介面，APP-2 先放只顯示 TX-APP-IDLE 的位置）、`app/main.py`、`app/demo.py`；新測試 `tests/test_app_page.py` |
| AC | (1) AppTest 執行 `app/main.py`：頁面順序符合 PG-1；沒有示範橫幅、示範控制與「模擬」標籤；Profile 區顯示 TX-APP-PROFILE-NOT-SET、TX-APP-PROFILE-UPLOAD-PENDING 與 U-7，沒有 U-6 的第一則、沒有上傳元件；按「規劃」後顯示 TX-APP-NOT-READY 與七個項目，而且 `start_plan`、`new_context` 的呼叫次數是 0、沒有開檔（monkeypatch 計數）。(2) AppTest 執行 `app/demo.py`：「模擬」標籤、TX-APP-DEMO-BANNER、示範控制；載入情境後欄位是 `preset` 的值；Profile 區有三張 metric、類別表與正確的 U-6 文字（不足與足夠的情境各一）。(3) FI-2（R-37-APP-1）：12.3、12、0、100 可以送出；12.34、100.1、−0.1 不會到達 `PlanForm`（欄位錯誤或元件限制，worklog 記錄 1.67.0 的實際行為）。(4) FI-3：標籤隨行程型態改變；改變時已填的時間保留（或依 U-9 的退路並記錄）；起點是出發錨點的結果之後期限欄下有 U-9 的句子。(5) FI-5：`FormBlocked` 的情境中 U-2 的文字在行程描述欄下方、摘要在表單最上方；`start_plan` 之後 transport 的呼叫次數是 0（S26）；錯誤摘要與欄位錯誤不含行程描述的任何部分。(6) SS-3（R-38-APP-1）：追問區塊的題目、選項與文字和 ClarificationRequest 相同；必答題沒答時是 TX-APP-CLARIFY-INCOMPLETE 而且沒有呼叫 `continue_plan`；可答可不答的題目留空時能送出；回覆後得到 DM-4 第 (3)、(4) 項的結果；`pending` 在 session state 中是同一個物件（`is`），從未被序列化（不開啟 `enforceSerializableSessionState`；以 `pickle` 被 monkeypatch 成拋出例外的函式而流程仍通過證明）。(7) SS-7：追問期間修改欄位 → TX-APP-CLARIFY-CANCELLED，追問區塊消失。(8) SS-5：有結果後修改欄位 → TX-APP-STALE 列出該欄位名稱，舊結果仍在。(9) SS-8：`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`PreparationFailed` 的情境各一，文字與位置符合；兩個分頁的文字符合。(10) ER-1：以 monkeypatch 使 `start_plan` 拋出含可辨識字串的例外，畫面只有 TX-APP-INTERNAL，那個字串不出現在畫面的任何元素中；`pending` 已清除。(11) PG-3、PG-5。(12) E-4、E-7、E-8、E-9 |
| 排除 | 結果的呈現細節（APP-3）；端到端與實際啟動（APP-4）；上傳（G-ING） |
| 依賴 | APP-1 |
| AB | AB-2、AB-3、AB-8、AB-10、AB-13 的部分 |
| 高風險類別 | **H-2**（行程描述的處理與輸入保護的顯示、目標 GPX 欄位不開檔、例外不外流：判定 3.2 第 3、5 項）、**H-3**（隱私說明、U-3、示範標示、缺少元件的陳述：判定 3.3 第 4 項）、**H-4**（Outcome 的分派、追問回覆的組成與休息方向：判定 3.4 第 5 項）、**H-1**（正式入口的設定狀態區塊不顯示設定值，不讀環境變數，不建立付費呼叫的 client：判定 3.1 第 1、4、5 項，以「涉及」處理） |
| FM-6 | 不觸及 |

### 6.3 APP-3 結果的呈現（`results.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `app/mtc_app/results.py`（RS-1～RS-19）；在 `page.py` 中把 APP-2 留下的結果區位置換成呼叫 `results.py`（只改那一處）；新測試 `tests/test_app_results.py` |
| AC | (1) RS-1：以示範後端得到的 `plan`（FEASIBLE、CONDITIONAL）、`infeasible`、`route_error`、`evaluation_failed`，以及 RS-10 的 `output_validation_error` dict，各自的畫面符合總表；後三種的畫面中沒有任何 RS-2 的計畫狀態文字、沒有「最晚的可行出發時間」、沒有候選表與逐條規則結果（D13、D14、S3、CR-C2）。(2) RS-3、RS-5：路線確認區塊的內容與 DELTA §6 相同；`engine_time_s` 與座標不出現；去回里程差的百分比等於 `fmt_pct1(leg_length_diff_pct)`（CR-R4）；「資料快照」標籤在 Snapshot Mode 的 `routing` 結果出現、在目標 GPX 結果不出現；RS-5 (b) 以合成 dict 的單元測試出現。(3) RS-4：Trip Result 的順序與 DELTA §8 相同；CONDITIONAL 時待確認事項在最上方、文字等於 UNKNOWN 規則的 `manual_check_guidance`；四張卡片的值等於推薦候選的欄位經 `fmt_*` 的結果；`margin_basis = "default"` 的情境有 `TX_DEFAULT_MARGIN`，其他沒有；涵蓋比例三種句子各一（CR-C1、CR-C8）。(4) RS-6：`attached` 時模板與補充說明分開顯示並有「Planner 的補充說明」；`rejected` 時畫面上沒有被拒絕的文字、沒有任何提示（CR-C3）。(5) RS-7：代表性失敗候選、選法、「這不是有效的建議」、替代方案的說明都在（CR-D1、CR-D2）。(6) RS-8：六個路線錯誤代碼（`target_gpx_not_round_trip` 兩則）以合成的 PlanResult dict 或示範情境各一，畫面文字等於 `route_error` 的 `message` 與 `actions`，沒有里程與道路名稱（CR-R2、S15）。(7) RS-11：示範入口中每一列都是「模擬」標籤，結果類型寫在旁邊；以 `backend.mode = "product"` 的合成 dict 測試時標籤依 `source_type`。(8) RS-13：來回行程的情境中同一座加油站在去程與回程各一列（CR-C4）。(9) RS-14：沒有任何降雨機率或「高降雨機率提醒」的文字。(10) RS-19：在 `rule5_log` 的 `untraceable_values` 放一個可辨識的合成字串，它不出現在畫面的任何元素中；`reason_code` 不出現。(11) 畫面上每一個時間、距離、百分比都可以追到 PlanResult 的欄位（以測試逐項比對，NFR1）。(12) E-4、E-7、E-8、E-9 |
| 排除 | 天氣表的實際內容（W-CON-WX）；知識庫的出處內容（W-PLN-KB） |
| 依賴 | APP-1、APP-2 |
| AB | AB-1、AB-3、AB-4、AB-6、AB-7、AB-8、AB-10、AB-13 的部分 |
| 高風險類別 | **H-4**（規則 5 的顯示鏈、Planner 文字與 Validator 結果在畫面上的合併、非 `plan` 結果不顯示狀態：判定 3.4 第 2 項）、**H-3**（保守估計、降雨、國道檢查、涵蓋比例、模擬標示的文字：判定 3.3 第 4 項）、**H-2**（路線確認區塊與摘要中可能出現的位置、`untraceable_values`：判定 3.2 第 4、5 項） |
| FM-6 | 不觸及 |

### 6.4 APP-4 端到端整合與實際啟動（`tests/test_app_e2e.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `tests/test_app_e2e.py`；不修改 `app/` 的程式（發現缺陷時停止並 route，由 Orchestrator 決定交回 APP-2 或 APP-3 的 rework）；worklog 記錄 HT-\* 的實際啟動與瀏覽器檢查 |
| AC | (1) **端到端**（SAPP-AC2）：以 AppTest 執行 `app/demo.py`，逐一載入每一個示範情境並按「規劃」（追問的情境再回覆），每一個情境的畫面符合 APP-2、APP-3 的對應規則；以包裝計數證明每一次都實際經過 `run.start_plan`（與 `continue_plan`）、`LlmPlanner` 的步驟與 `DemoTransport.send`，Outcome 由後端產生（不是測試建構的）。(2) 以 AppTest 執行 `app/main.py`：任何輸入按「規劃」都是 TX-APP-NOT-READY，`start_plan` 0 次，沒有開檔。(3) 同一個 session 連續規劃兩個不同情境、中間修改欄位：過期提示、追問取消、結果取代都符合 SS-\*。(4) 全頁的文字掃描：E-7 的禁用說法都不出現（`P90`、「百分位」、「警特報」除了「不是…警特報」的否定句、「Google Maps」、「已驗證」等，詞表寫在測試中並在 worklog 列出）。(5) **實際啟動**（HT-1、HT-2）：以 HT-1 的兩個指令各啟動一次（只聽 `localhost`），以 `http://localhost:<port>/_stcore/health` 確認可以回應後停止；不對外連線。環境不能啟動時記為 BLOCKED 並寫明缺少的能力。(6) **瀏覽器檢查**（DELTA §11.2 的 F3、F4 基本要求；SAPP-AC9）：以示範入口在 375 像素寬度沒有整頁的水平溢出、操作都可以只用鍵盤完成（Trip Planner、追問、分頁、候選的展開），截圖只含合成資料；Executor 沒有瀏覽器時記為 BLOCKED，寫明缺少的能力，不記為 PASS、不以推測代替（同 CL-UI0-4），由 Orchestrator route。(7) E-1～E-9 |
| 排除 | 真實資料、真實 API、真實檔案的任何操作；`DESIGN.md`、`README.md` 的修改（G-DOC） |
| 依賴 | APP-1、APP-2、APP-3 |
| AB | AB-1、AB-8、AB-10、AB-13 的部分 |
| 高風險類別 | **H-3**（端到端的陳述不得寫成實際執行；用語掃描：判定 3.3 第 3、4 項）、**H-2**（截圖與紀錄中只有合成資料、不出現真實檔名：判定 3.2 第 4 項）、**H-4**（整合後的顯示鏈：判定 3.4 第 2 項）、**H-1**（正式入口沒有建立付費呼叫：判定 3.1 第 4 項） |
| FM-6 | 不觸及 |

建議的執行順序（並行度 1，依賴在前）：APP-1 → APP-2 → APP-3 → APP-4；SPEC-APP 的 SIA 在 APP-4 結案之後（四張 Ticket，單 Ticket fast path 不適用）。

## 7. 分配到的 acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-1 | ①–⑧ 流程在 Streamlit 上的接線：輸入、追問、Planner 的介面、路線快照、ETA、工具、Validator、Planner 的說明、狀態與來源的呈現，全部經過已 phase-accepted 的後端程式，以合成輸入與腳本化的 Planner 證明（示範入口）。**不含**實際執行的證據（W-PLN-LIVE、W-VAL-R3、G-SRC、G-KB、W-PLN-RREQ、W-APP-CONF、RB-7）；**AB-1 不得因本 Spec 記為 PASS**（OC-1 §3.2、§9.1 C-1） |
| AB-2 | 介面部分：行程描述欄與 U-3、行程型態與期限的名稱、一次追問的呈現與回覆的組成、輸入保護與表單錯誤的顯示、衝突提示 |
| AB-3 | 介面部分：Profile 區的涵蓋度摘要與白話說明（依配速表）、隱私說明、配速資料涵蓋比例的句子。**不含**上傳、合併、去重複、Profile 更新（G-ING） |
| AB-4 | 介面部分：典型與保守估計的卡片與用語、抵達時間的固定句子、預設餘裕係數的句子 |
| AB-6 | 介面部分：加油安排（含去程／回程）、路線錯誤的呈現 |
| AB-7 | 介面部分：逐條規則結果、計畫狀態、重新規劃紀錄、無可行解的報告、評估失敗、規則 5 的顯示鏈（非 `plan` 結果不顯示狀態） |
| AB-8 | FR7 的正式介面整合：Profile 區與三個畫面接上真實後端程式、自己的 Spec 層級驗收（BD-APP-1）。**不含** UI Delta Review（已由 acceptor 完成，是 AB-8 的另一項證據）、上傳（G-ING）與實際執行。**AB-8 不因本 Spec 單獨記為 PASS**：它的分配另含 G-ING 的 Profile 部分 |
| AB-10 | NFR1：畫面的數值只取自結果欄位；NFR2：正式入口 v1 不讀任何檔案、例外與內部紀錄不外流、輸入保護的說明；NFR4：UNKNOWN 的四項與待確認事項；NFR5：示範入口全程標示模擬、來源證據每一列標「模擬」 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

不分配：AB-5（W-VAL-R3、W-CON-WX，BLOCKED）；AB-9（W-PLN-KB，BLOCKED；RS-6 只提供 `citations` 的顯示）；AB-11（G-E2）；AB-12（G-DOC；HT-\* 交給它，TI-APP-DOC-1）。

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SAPP-AC1 | APP-1～APP-4 依 orch-default §7 結案 | audit records、worklogs |
| SAPP-AC2 | 跨 Ticket 的整合：APP-4 AC(1)～(3) 在最終 subject 上通過；DM-4 的 17 項都經過真實後端程式在畫面上呈現 | 測試與 pytest 輸出 |
| SAPP-AC3 | 顯示鏈 fail closed：沒有任何路徑在非 `plan`／`infeasible` 的結果、Outcome 不是 `PlanOutcome`、例外或缺少元件時顯示計畫狀態、出發時間或「最晚的可行出發時間」；Planner 的文字只在 `attached` 時顯示；介面不判定（DD-APP-4） | 測試與程式閱讀 |
| SAPP-AC4 | 沒有支出與網路：`app/` 沒有 `SpendAuthorization`、`AnthropicTransport`、任何 client 的建立；測試沒有對外網路與 LLM 呼叫（E-4、E-8） | AST、測試 |
| SAPP-AC5 | 隔離與範圍：E-9；正式入口不匯入 `mtc_demo` 與 `ui0_*`；第 6.0 節不得修改的路徑沒有變更；FM-6 不受影響；既有的全部測試通過 | AST、diff、pytest |
| SAPP-AC6 | 隱私：正式入口 v1 不開任何檔案；示範入口只用合成資料、只寫 DM-2 的暫存目錄；行程描述與例外不寫入 log 或 session state 以外的地方；R-PLN-APP-2、R-PLN-APP-3 | 測試、AST、程式閱讀 |
| SAPP-AC7 | 文字與用語：E-7；(S)(C)(G3) 文字沒有被改寫 | 測試、diff |
| SAPP-AC8 | 交接事項：R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3、OBS-ALT38-2、OBS-ALT38-4、OBS-ALT-1～3 的 G-APP 部分、R-33-DOC-1 的介面部分、`decision-20261118-issue12-ui0.md` §2.4 的選項 A（經 CQ-5 呈現）、Q-1 的標籤、Q-1b、Skeleton 不進產品路徑，依第 9.2 節的處置有測試或程式閱讀的證據 | SIA |
| SAPP-AC9 | F3、F4 的基本要求（375 像素沒有整頁的水平溢出、可以只用鍵盤操作）有瀏覽器檢查的紀錄；沒有時是 BLOCKED，不得記為 PASS | APP-4 worklog |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

第 5 節的全部 work items；AB-1 的實際執行；以真實資料、真實 Planner、真實路線服務在介面上的表現；歷史 GPX 的上傳、合併、去重複、Profile 更新與 Profile 更新後的過期（CR-P1、CR-P2、CR-P6 的 Profile 部分；G-ING）；正式入口的任何設定與檔案讀取（W-APP-CONF），含目標路線 GPX 依路徑讀取；一般模式（`live`）的實際路線取得與 RS-5 (b) 的整合路徑（只有單元測試）；逐段天氣與 DELTA §10、CR-C5、CR-C6（W-CON-WX）；知識庫的出處（W-PLN-KB）；選填的折返位置欄位與目標 GPX 的介面上傳（Should）；`DESIGN.md`、`README.md` 的 How to Run 與文字同步（G-DOC）；TI-PLN-UX-1 的文字（Q-ACC-APP-1）；作業系統原生檔案對話框、其他瀏覽器與實際手機（UDR 的 NOT VERIFIED 維持）。以合成資料與腳本化 Planner 得到的畫面只證明程式與介面的行為。

### 8.3 Implementation readiness

**Implementation-ready（GitHub Issue 建立後）。** 原本需要 Executor 猜測的設計——模組位置、兩個入口與它們的差別、匯入的限制、後端接縫的介面、缺少元件時的行為、示範資料的規則與情境的涵蓋、腳本化 transport 的形狀、頁面順序、Profile 區在 v1 的內容、每一個欄位的元件與 `PlanForm` 的組成、出發油量的精度、期限的名稱、session state 的鍵、追問的必答規則與回覆的組成、`pending` 的保存、過期與追問取消、每一種 Outcome 與每一種 `result_kind` 的版面與文字、資料快照標籤的條件、補充說明的切分、來源證據的標籤、加油的去程／回程、例外的處理、介面文字的來源與新文字、How to Run 的指令——都已在第 4 節固定。四張 Ticket 只需要合成資料與腳本化的 transport，不需要 API 支出、憑證或 `data/`，也不觸及 FM-6。

**產品的實際規劃仍不可行**：它需要第 5 節的 W-PLN-LIVE、W-VAL-R3（acceptor）、G-SRC、G-KB／W-PLN-RREQ（A-4）、G-ING、W-APP-CONF；這些完成之前，AB-1、AB-5、AB-8、AB-9 不得記為 PASS。

## 9. 需要 acceptor 或其他 authority 的事項；tracked items

### 9.1 需要的 authority

| # | 事項 | Authority | 理由 |
| --- | --- | --- | --- |
| A-1 | 建立 APP-1～APP-4 的 GitHub Issues | OC-1 §4.1、D-3（Agents；Orchestrator） | 建立前檢查重複；每個 Issue 對應 SPEC-APP、第 7 節的 AB 與該 Ticket 的 AC |
| **Q-ACC-APP-1** | TI-PLN-UX-1 的文字（**不擋任何 Ticket**；回覆前照現行文字顯示） | **acceptor** | 改變 acceptor 已確認的 U-16 文字的適用方式（`decision-20261121-issue38-qda.md` §2.2：「改動需要提案」） |
| A-2 | Planner 的真實呼叫與支出（W-PLN-LIVE；Q-ACC-37-1）；氣象署授權碼（W-VAL-R3、W-CON-WX、G-SRC）；詞彙表的公路與地標（A-4：G-KB、W-PLN-RREQ）；G-ING 中保留行程與被排除行程的內容或雜湊（first-run A-4、RB-7）；以騎士真實檔案的任何核對（RB-7） | **acceptor** | RB-3、RB-4、RB-7；本 Spec 不需要它們就能執行 |
| A-3 | 本 record 第 3.3 節與第 4 節的 DA 決定，特別是：正式入口在缺少元件時不呼叫後端、而不是回傳 `PlannerUnavailable`（BD-APP-2）；示範入口與腳本化的 Planner（DM-\*）；v1 的 Profile 區沒有上傳元件（PF-4）；示範入口固定 Snapshot Mode（FI-7）；追問的必答規則（SS-3）；追問期間修改表單會取消追問（SS-7）；非 `plan` 結果不顯示候選與規則結果（RS-1） | acceptor（**只供知悉；不需要回覆即生效**） | 要改變屬 SPEC-APP 的修訂；改變 acceptor 的裁決屬 acceptor |
| A-4 | 第 4.10 節的 (DA) 文字 | acceptor（**只供知悉；不需要回覆即生效**） | 它們是 derived contract 的設計（與 SPEC-CON 的 TX-\* 同類），不是 acceptor 已確認的文字；acceptor 要改哪一則時以 acceptor 為準，屬 SPEC-APP 的修訂 |
| A-5 | BD-APP-1 對「正式 UI 須接入真實後端並完成自己的驗收」的讀法 | acceptor（**只供知悉**） | acceptor 若另有意思，以 acceptor 為準 |
| A-6 | 示範入口的畫面不是真實行程的執行，不得用作期末 Demo 或 Final Video 中「實際執行」的呈現（OC-1 §3.2；H-3） | acceptor（**只供知悉**；Demo 與發布屬 RB-2） | 示範入口與腳本化的結果只展示介面與程式的流程 |

**Q-ACC-APP-1 的原文**：

> `not_in_gazetteer` 而 `unresolved` 為空時（Planner 沒有給出目的地，也沒有指名清單以外的地點），畫面目前照 U-16 的文字顯示，引號內是空的：「行程描述中的「」不在目前支援的公路與地標清單內，系統沒有產生路線。」是否只在 `unresolved` 為空的情形改用下列提案文字（「可以怎麼做」不變）：「行程描述中沒有可以對到目前支援的公路與地標清單的目的地，系統沒有產生路線。」？不回覆時維持 U-16 的現行文字。

（acceptor 同意時，DA 另以 decision record 決定在 `planner` 的 AS-8 或介面的哪一處實作；修改 `planner/` 是新的 work item，見 SPEC-PLN phase acceptance §6「PLN 產物的變更控管」。）

### 9.2 Tracked items（繼承項目的歸屬）

| ID | 事項 | 處置 | Owner |
| --- | --- | --- | --- |
| R-37-APP-1 | 出發油量只接受整數或一位小數 | **納入**：FI-2（APP-2 AC(3)） | APP-2 |
| R-38-APP-1 | 以 `isinstance` 辨認追問；`pending` 留在同一行程的 session state、原樣交回；不自行建構 Outcome | **納入**：SS-3、SS-4（APP-2 AC(6)） | APP-2 |
| R-PLN-APP-2 | 不在處理例外的 `except` 區塊內建構前票的輸入型別；不擷取 traceback locals；不以 `del` 或物件層級操作改動 `run` 的物件；`PlanResultInvalid` 當程式錯誤、不顯示原因 | **納入**：ER-1～ER-4、SS-4（APP-2 AC(10)） | APP-2 |
| R-PLN-APP-3 | 不顯示、不記錄 `untraceable_values`；非 `plan` 結果不顯示計畫狀態 | **納入**：RS-1、RS-19（APP-3 AC(1)、(10)） | APP-3 |
| TI-PLN-UX-1 | `not_in_gazetteer` 而 `unresolved` 為空的文字 | **本 DA 提案，交 acceptor**（Q-ACC-APP-1）；回覆前照 U-16 顯示（RS-8） | acceptor；之後 DA |
| R-33-DOC-1（介面部分） | 介面的說明：輸入保護是樣式比對與它的限制，不寫成「一定不含私人位置」 | **納入，不改文字**：行程描述欄下方照 U-3 逐字顯示（它已寫明「無法保證擋下所有私人位置」）；擋下時照 U-2、`TX_GUARD_FILE` 顯示；介面沒有誤擋的例子（N-R2-33-01）。限制的詳細清單（誤擋與門牌同形的道路寫法、擋不住的寫法、CL-PLN-9 的檔名限制）屬 G-DOC 的 `DESIGN.md` §12 與 README。在介面上加寫這份清單會改動 acceptor 已確認的 U-3，本 Spec 不做 | APP-2；G-DOC |
| C-1 整合語義（`decision-20261118-issue12-ui0.md` §2.4） | 同一輪中由回覆才成為途經點的休息的方向題（選項 A） | **已由 SPEC-PLN 的 CQ-5（TX-Q-DIR-PLACE）與 CQ-8 實作**；介面照 ClarificationRequest 呈現，方向題可以不答（SS-3）；DM-4 第 (4) 項證明 | APP-1、APP-2 |
| C-2、C-3 整合條件 | 真實檔名不得出現在截圖、Demo、README、evidence 與紀錄；上傳資料的保存契約；不得宣稱「不寫入磁碟」「只留在記憶體」 | v1 沒有上傳元件，保存契約**轉給 G-ING**（TI-APP-ING-1）；「不得出現真實檔名」與用語在 v1 就適用（E-3、E-7） | G-ING 的 DA；APP-4 |
| Q-1 整合部分 | 一般模式重用快照時的標籤、快照時間的呈現 | **納入**：RS-5 | APP-3 |
| Q-1b | 示範路線在 Streamlit 中是否、如何出現 | **納入**：只有路線來源標籤的對應（RS-3）；沒有任何輸入能選示範路線（CR-B1），示範入口也不提供 | APP-3 |
| K9、逐元件鍵盤要求 | 日曆彈窗的鍵盤操作；是否加逐元件的要求 | 維持 P-11 的基本要求（SAPP-AC9），不加逐元件的要求；UDR 8b 在當時的環境 PASS，其他環境 NOT VERIFIED 維持 | APP-4；改變 P-11 的語義屬 acceptor |
| Skeleton 不進產品路徑 | Skeleton 的模擬資料與情境選單 | **納入**：DD-APP-7、E-9 | APP-2、APP-4 |
| C-5、C-6、C-7 | Skeleton 中 Issue 沒有寫定的文字；模擬結果不隨表單重算；`st.dataframe` 的下載 | C-5：正式介面的文字依第 4.10 節（Skeleton 的文字不沿用為 (C)）；C-6：不適用（結果由後端計算）；C-7：RS-16 依 DELTA 使用 `st.dataframe`，框架內建的下載功能維持 tracked（acceptor） | APP-3；C-7 acceptor |
| OBS-ALT38-1、2、4，TI-PLN-ERR-1 | `run` 物件的錯誤邊界與 constructor 硬化 | G-APP 依 SS-4、ER-2 不觸發它們；硬化本身維持 TI-PLN-ERR-1（acceptor 指示的 Lightweight work item） | DA；acceptor |
| **TI-APP-ING-1**（新） | G-ING 的 derivation 必須承接：`decision-20261118-issue12-ui0.md` §3.3、§4.4 的保存與檔名條件；DELTA §3 的 CR-P1、CR-P2、CR-P6；FR2 的「以內容去重複」與 `trip_id` 不變；把 Profile 區的 PF-4 換成上傳元件；`ProfileSummary`（BE-4）的資料改由更新後的配速表與衍生路段表提供 | 新 tracked | DA（G-ING）；acceptor（RB-7） |
| **TI-APP-CONF-1**（新） | W-APP-CONF 的 derivation 必須承接：BE-2 的固定值換成提供者；FI-6 的目標 GPX 讀取（內容雜湊作為 `target_gpx_ref`，位元組只在規劃期間保存，路徑與檔名不進結果、log 或畫面以外的地方）；Profile 檔與詞彙表檔的格式與位置；`readiness()` 的各項判定 | 新 tracked | DA |
| **TI-APP-DOC-1**（新） | G-DOC：`DESIGN.md` §10 與 `README.md` 的安裝與執行依 HT-1～HT-3 更新並實際跑過；README 現有的「P50／P90 區間」「和 Google Maps 兩輪車預估時間比較」「多個 Agent 分工」等說法與 root `CLAUDE.md` 的用語規則和已接受的 Scope Reduction 不一致，由 G-DOC 依實際狀態改寫（AB-12）；`DESIGN.md` §9.1、§9.2 的 `app` 列補上兩個入口與示範後端；§12 補上 R-33-DOC-1 的限制清單 | 新 tracked | DA（G-DOC） |
| TI-FRZ-1 | 之後的 derivation 寫明是否觸及 FM-6 | **本次回答：不觸及**（第 4.12 節） | DA |

## 10. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 本 Spec 只寫定既有來源沒有寫、實作必須的介面操作定義（第 4 節每一項的依據），屬治理 §5.3 第 2 類。G3 的版面、狀態標籤、UNKNOWN 的呈現、來源證據與 DELTA 的 CR-\* 原樣實作；acceptor 已確認的 U-1～U-22 與 SPEC-001 5.5 的文字一字不改。
- v1 沒有上傳元件、正式入口不能規劃，是分階段實作：CR-P1、CR-P2、FR2 的處理與 AB-1 的實際執行留在已列出的 work items，沒有刪除或弱化任何 Must。
- 示範入口不是新增的範圍：它不提供正式入口沒有的能力，不以任何方式取代或冒充實際執行，是 `DESIGN.md` §9.6 的 Snapshot Mode Demo 在 mock-only 條件下的形態（第 3.3、3.4 節）。
- 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction，沒有修改 OC-1 的 acceptance boundary；沒有修改 G3 或 DELTA；沒有修改任何已 phase-accepted 的模組；沒有豁免任何 audit。

**Boundary：在 OC-1 boundary 內**（第 3 節）。

**Escalation：沒有。**
- E-DA/D1 不成立。後果實質不同的設計問題有兩個，都能以現有證據裁決：(a) 正式入口缺少元件時「不呼叫後端並列出缺少的元件」或「以 `not_configured` 的 transport 得到 `PlannerUnavailable`」——後者在 v1 到不了 UNDERSTAND（TL-4 使 `PlanContext` 建不起來），而且它的文字會對設定缺口作出不實的陳述（H-3），所以由 TL-4 與 H-3 裁決；(b) 是否提供示範入口——OC-1 §3.1 AB-1 的證據要求、`DESIGN.md` §9.6 的 Snapshot Mode Demo、OC-1 §3.2 與 §9.1 C-1 對 scripted 結果的定位，以及課程對 Streamlit 端到端互動的要求，共同支持提供、並以 H-3 與 NFR5 限定它的標示。其他選擇都可由 G3、DELTA、SPEC-001 §8、既有裁決與 fail-closed 原則裁決。
- E-DA/D2 不成立：本 DA 對 G-APP 沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。
- 會改變 acceptor 已確認文字的唯一一點（TI-PLN-UX-1）沒有裁決，交 acceptor（Q-ACC-APP-1）。

## 11. 受影響的 work items 與 evidence

- **新 Tickets**：APP-1～APP-4；Issues 待建立（A-1）。
- **SPEC-PLN、SPEC-CON、SPEC-VAL、SPEC-RTE、SPEC-R1、SPEC-B1、SPEC-E1**：不修改其程式與測試，只呼叫既有的公開介面。SPEC-PLN phase acceptance §6 交給 G-APP 的六項依第 9.2 節處置。
- **SPEC-UI0**：`app/ui0_*.py` 與 `tests/test_ui0_skeleton.py` 不變；UI Delta Gate 的決定與其 NOT VERIFIED、Low 項目不變。
- **E1 Lite**：FM-20261120-01 不受影響（第 4.12 節）。
- **G-ING**：TI-APP-ING-1；**W-APP-CONF**（新）：TI-APP-CONF-1；**G-DOC**：TI-APP-DOC-1、TI-PLN-DOC-1、R-33-DOC-1；**W-PLN-LIVE**、**W-VAL-R3**、**W-CON-WX**、**G-SRC**、**G-KB**、**W-PLN-RREQ**：以 BE-1 的接縫接到正式入口。
- **OC-1 的分配核對**：本 Spec 加入後，AB-8 的正式整合部分有了分配；AB-1 的實際執行、AB-3 的上傳部分（G-ING）、AB-5、AB-9、AB-11、AB-12 仍有未分配或 BLOCKED 的部分。全部分配的核對仍由同一 OC-1 最後一份未結 Spec 的 SIA 進行；SPEC-APP 不是最後一份。

## 12. 執行紀錄

讀過：`.claude/agents/gov-design-authority.md` 的 frontmatter；Bindings m3 第 0～8 節（含 2.5、2.6、3.1～3.7、4、5、7）；治理本文 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§4.7、§5.3、§5.4；run record 全文；OC-1 全文；root `CLAUDE.md`；`docs/requirement/requirements_proposal.txt` 第一、四、六、七節；`DESIGN.md` §2.1～§2.4、§9.1、§9.2、§9.6、§10、§11、§12；`README.md` 全文；`docs/ui/UI_CR01_DELTA.md` 全文；`docs/ui/UI_DESIGN.md` 全文；`docs/ui/UI_FLOW.md` 全文；`prototype/index.html` 第 620～635 行（結果區的文字）與輸出驗證錯誤的位置；`docs/cr/CR-01-appendix/ui0_decision_table.md` 全文；`docs/spec/SPEC-001-plan-schema.md` 4.6 的 Q25 對應與 §8「介面讀取的欄位」；first-run derivation 的 G-\* 表、AB 分配與 A-\* 表；`derivation-spec-pln.md` 全文；`derivation-spec-ui0.md` 全文；`decision-20261118-spec-ui0-phase-acceptance.md` 第 7～9 節；`decision-20261118-issue12-ui0.md` 第 2～5 節；`decision-20261118-issue12-q1.md` 第 3.2、5、7 節的相關行；`decision-20261120-ui-delta-gate.md` 全文；`decision-20261121-spec-pln-phase-acceptance.md` 第 1、4～13 節；`decision-20261121-issue33-qda.md`、`-issue37-qda.md`、`-issue38-qda.md` 中 R-33-DOC-1、R-37-APP-1、R-38-APP-1、TI-PLN-UX-1、C-3 的列；`decision-20261117-high-risk-categories.md` 第 3 節；`src/moto_copilot/planner/run.py` 全文；`planner/__init__.py`、`planner/llm/__init__.py`、`planner/llm/steps.py` 的模組說明與函式清單、`planner/llm/transport.py` 的類別清單；`planner/form.py` 的 `FormError`、`PlanForm`；`planner/understand.py` 的 `apply_answers`；`planner/types.py` 的 `RefuelUnsupported`、`BreakBlocked`；`planner/evaluate.py` 的 `PreparationFailed`；`plan/__init__.py`、`plan/schema.py` 第 158～370 行、`plan/texts.py` 的常數清單、`plan/tables.py` 的 TB-1、TB-4、TB-6、`plan/display.py` 的函式清單；`ingest/__init__.py`、`ingest/__main__.py` 的模組說明與 `main`；`pace/__init__.py`、`pace/table.py` 的 `create_pace_table` 與函式清單；`contracts/schemas.py` 的配速表欄位；`routing/__init__.py`、`routes/__init__.py`、`sources/__init__.py`；`app/ui0_texts.py`、`app/ui0_guard.py` 全文、`app/ui0_mock_app.py` 的函式清單；`tests/test_ui0_skeleton.py` 開頭與測試清單；`tests/routing_synthetic.py` 開頭；`.streamlit/config.toml`；`pyproject.toml` 的相關行；`docs/review/ui-delta-review-20261120/README.md` 中執行方式與 NOT VERIFIED 的行。

執行：`git rev-parse --short HEAD`（`2a8b838`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；`git ls-files -- 'data/*' '.env' | wc -l`（0）；`git diff --quiet 873e37a..HEAD -- DESIGN.md docs/spec docs/cr docs/ui docs/requirement prototype`（exit 0）；上列四份 record 的 SHA-256；`.venv` 中 `streamlit` 1.67.0 與 `playwright`、`selenium` 不存在的查詢（`importlib.util.find_spec`）；限定在 `docs/`、`src/`、`tests/`、`app/`、`prototype/` 的搜尋。沒有執行 pytest（本 derivation 沒有修改程式）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/ui/`、`prototype/`、run record 或既有 records；沒有派工任何 subagent。只 stage 本 record 並在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-APP v1 derived — 在 OC-1 boundary 內；不改變 accepted 語義，不改動 acceptor 已確認的文字或 G3；正式入口 `app/main.py` 在缺少元件時不呼叫後端並列出缺少的元件，示範入口 `app/demo.py` 以合成資料與腳本化的 transport 經真實後端程式走完全部流程並全程標示模擬；APP-1～APP-4 implementation-ready（Issue 建立後），只用合成資料與 mock；W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB BLOCKED（acceptor），G-SRC、W-PLN-RREQ、G-ING、W-APP-CONF 未 ready；AB-1、AB-8 不因本 Spec 記為 PASS；Q-ACC-APP-1 交 acceptor（不擋執行）；不觸及 FM-6；沒有 escalation。

## 13. Clarifications（2026-11-21）

以下是 SPEC-APP v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 Issue #39 R1 audit 的 routing signals RS-39-01～RS-39-04 與 OBS-1、OBS-2 寫定；完整的裁決與 R-39-1、R-39-APP2-1～2、R-39-APP3-1～2、R-39-APP4-1、R-39-CONF-1 在 `docs/governance/records/decisions/decision-20261121-issue39-qda.md`。APP 各 Ticket 的派工 pack 必須附上對應的 R-\*（TI-CON-PLN-R29 的做法）。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-1 | DD-APP-3、BE-4、E-8；APP-1、APP-2 | BE-4 是 DD-APP-3 的例外：只有 `app/mtc_app/backend.py` 可以 `from moto_copilot.pace import timed_rows, classify`（`classify` 用來以表頭 `category_scheme` 的門檻重新分類，使逐類別的計數與 `n_segments` 核對）；`mtc_app` 的其他模組不匯入 `moto_copilot.pace`。`profile_summary_from` 只接受 `curv-tercile-<c1>-<c2>`（各 1～4 位數的 ASCII 整數），其他寫法以固定訊息的 `ValueError` 拒絕（fail closed）；接上真實配速表時由 W-APP-CONF／G-ING 核對（R-39-CONF-1） |
| CL-APP-2 | RS-6、ER-1；APP-3 | **取代 RS-6 的前兩句。** 說明區先顯示 `explanation.text`（固定模板）；`planner_text_status == "attached"` 時在它之後顯示 `explanation.planner_text`，下方 `st.caption("Planner 的補充說明")`；`rejected`、`not_generated` 時只顯示 `text`，沒有提示。「`attached` 而 `text` 不以 `planner_text` 結尾是程式錯誤（ER-1）」一句刪除，不另設一致性檢查（AS-7 已保證；DD-APP-4）。依據：SPEC-001 4.10、AS-4（`planner/assemble.py` 的 `rule5_gate`：`text` 只含模板）。`citations` 的顯示不變 |
| CL-APP-3 | BE-1、BE-2、DM-6、SS-1；APP-1、APP-2 | BE-1 的 `AppBackend` 加入 `now() -> datetime`（有時區）。SS-1 的 `now` ＝ `backend.now()`。`ProductBackend.now()` 回傳目前的 `+08:00` 時間；`DemoBackend.now()` 回傳 `clock()`。`ProductBackend.form_extras()` 回傳兩個欄位都是 `None` 的 `FormExtras`（BE-5） |
| CL-APP-4 | RS-13、§4.10 TX-APP-STATION；APP-3 | 加油安排依 G3 的原表格（DELTA §8）：表格說明「加油安排。安全保留油量 {reserve_pct}%，來自 Rider Profile。」（`fmt_pct`；`reserve_pct` 是 `None` 時不顯示）；欄「檢查點」（`checkpoint_label(None, kind, checkpoint_id)`：加油站是「加油站（{checkpoint_id}）」，v1 不顯示站名）、來回行程時「去程／回程」（RS-13 的規則）、「抵達時段」（`fmt_time(arrival_typ)`–`fmt_time(arrival_safe)`，任一是 `None` 時「—」）、「抵達時剩餘油量」（`fmt_pct(fuel_on_arrival_pct)`，有 `fuel_on_arrival_l` 時加「（{fmt_liters(fuel_on_arrival_l)} 公升）」；`None` 時「—」）、「補油安排」（「加油」／「不加油」）、「站點營業狀態」（TX-APP-STATION；`NOT_APPLICABLE` 改為「不適用」）。站名不從 PlanResult 以外的地方取得；要顯示站名屬新的 work item（TI-APP-FUELNAME-1，DA；需要修改已 phase-accepted 的 `plan/`、`sources/`、`planner/`） |
| CL-APP-5 | DD-APP-5、DM-2；APP-4、SIA | DD-APP-5、DM-2 的「唯一的寫檔」指 app 自己的寫入。標準函式庫 `tempfile` 第一次決定暫存目錄時在系統暫存目錄建立並立即刪除的探測檔是已知例外，不是 app 的寫入；要陳述「沒有其他寫檔」時，以 `sys.addaudithook` 觀測 `open` 與 `os.open`，並列出這個例外（R-39-APP4-1） |

TI-APP-CONF-1、TI-APP-ING-1 增列 R-39-CONF-1；新 tracked：**TI-APP-FUELNAME-1**（加油安排的站名；owner DA；不是完成 OC-1 所必需）。

**Clarifications（2026-11-21，續）。** 由 Design Authority 依 Issue #40（APP-2）的 BLOCKED C-0 與 concerns C-1～C-6 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-40-1～R-40-4、R-40-APP3-1～3、R-40-APP4-1 在 `docs/governance/records/decisions/decision-20261121-issue40-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-6 | §6.0 E-1、DD-APP-1；SPEC-UI0 CL-UI0-1；APP-2 | CL-UI0-1 的適用範圍是 `app/ui0_*.py`。`tests/test_ui0_skeleton.py` 第 20 行改為 `APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`，由 APP-2 修改，該檔其他部分不修改；E-1「既有測試不修改」只對這一行例外。APP-2 斷言這個範圍恰好是四個 Skeleton 檔，並以 SPEC-APP 的測試對 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 施加「不呼叫 `open`、`print`、`exec`、`eval`」「不使用 `st.success`」「沒有 E-7 的禁用說法」。不重開 SPEC-UI0；DD-APP-1 的入口位置不變 |
| CL-APP-7 | §6.3、RS-4、RS-7、RS-11、RS-12、RS-15～RS-18；APP-3 | APP-3 可以在 `app/mtc_app/texts.py` 只增加常數。RS-\* 與 CL-APP-4 中以引號寫出的字是準確的文字；其餘標籤、欄名、表格說明與值依 `decision-20261121-issue40-qda.md` 第 2.2 節的表（多數逐字取自 G3 原型與 UI_DESIGN、UI_FLOW；RS-15 的標題改用 G3 的「規則 1 日照與期限」等，RS-12 的「休息安排」「補給安排」、RS-17 的「結構化的變更」取代原本的寫法） |
| CL-APP-8 | §6.0 E-4；APP-2～APP-4 | Windows 上 asyncio 的 `socket.socketpair()` 模擬（行程內 127.0.0.1 的自我連線）不是網路請求：`tests/app_support.py` 以同一個模擬替換它，只連到自己剛建立的 listening socket 並核對對端，在 E-4 的範圍內；`connect` 與 `create_connection` 的拒絕不變，並有測試證明其他連線仍然失敗。APP-3、APP-4 沿用同一個 fixture |
| CL-APP-9 | FI-1、FI-7、§4.10；APP-2 | 示範入口的日期欄位 `disabled=True`，值是目前情境 `preset` 的日期（沒有載入情境時是第一個情境的日期），下方 `st.caption` 是 TX-APP-DEMO-DATE「示範模式的合成資料只對應這一天，日期固定。」（DA）。正式入口照 FI-1 |
| CL-APP-10 | DD-APP-1、DD-APP-2、PG-4；APP-2 | `mtc_app.page.render(backend, demo=None)`：正式入口不傳 `demo`；示範入口以 `DemoBackend.cases()` 組成示範控制傳入。頁面只依是否傳入示範控制顯示 PG-4、FI-6、FI-7、CL-APP-9 的元件，「模擬」標籤依 `backend.mode`（PG-3）；沒有依入口不同的判定 |

**Clarifications（2026-11-21，續二）。** 由 Design Authority 依 Issue #40 R1 的 RS-40-01、F-1 與 OBS-1～OBS-3 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、R-40-5、R-40-APP3-4～5、R-40-APP4-2～4 與 Q-ACC-APP-2 在 `decision-20261121-issue40-qda.md` 第 7 節。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-11 | SS-2、PG-4、DD-APP-3、E-9；APP-2～APP-4、SIA | SS-2、PG-4 以反引號寫的是 session state 各鍵的概念名稱；字串值屬 HOW（`session.py` 的 `mtc-` 前綴與 `demo_case` 都接受）。程式與測試只經 `mtc_app.session` 的常數讀寫。DD-APP-3 的「不匯入」規範 `app/` 程式自己的直接匯入；經由允許的模組（`moto_copilot.planner.run`）間接載入 `ingest`、`routing.valhalla` 不是違反，執行時的不變條件是 E-9 的清單與 E-4、E-8 |
| CL-APP-12 | DM-1、E-3；APP-3、APP-4 | DM-1 的 0°N、0°E 規則適用於表示位置的資料（幾何、地點、軌跡、快照、GPX、加油站位置）。偵測器測試的座標樣式哨兵只要求虛構、出處可追溯、不取自或接近私有資料；既有的 `24.1234, 120.5678`（SPEC-PLN GD-3 的範例）不修改，是否接近私人位置由 acceptor 在 push 前確認（Q-ACC-APP-2；TI-APP-SENTINEL-1）。之後的新哨兵用 0°N、0°E 附近的值（例如 `0.1234, 0.5678`），並在同一測試模組斷言 `plan.has_coordinate_pair` 對它成立 |
| CL-APP-13 | PG-5、ER-1；APP-4、G-ING、W-APP-CONF | `app/` 的 Streamlit callback 不處理使用者輸入（只讀合成資料與元件的 key，不建構 `PlanForm`、`PlanContext` 或前票的輸入型別，不呼叫後端）。之後需要處理使用者輸入的 callback，由該 work item 的 derivation 決定 fail-closed 的做法（callback 內的 `try/except Exception` 與下一次執行的 TX-APP-INTERNAL，或 `client.showErrorDetails` 的設定）。正式入口沒有結果時依 PG-3 顯示的資料模式標籤維持不變（OBS-3），W-APP-CONF 時重新檢視 |

**Clarifications（2026-11-21，續三）。** 由 Design Authority 依 Issue #41（APP-3）的 BLOCKED C-0、Q-2、Q-3 與 concerns C-1～C-5 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-41-1～R-41-4、R-41-APP4-1 在 `docs/governance/records/decisions/decision-20261121-issue41-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-14 | §6.0 E-1、§6.2、§6.3；APP-3 | APP-2 的結果區佔位依 §6.2 由 APP-3 取代。APP-3 可以在 `tests/test_app_page.py` 只改兩個斷言：第 1045 行改為規劃之後兩個分頁都不再含 TX-APP-IDLE；第 1160 行改為只斷言頁首最先出現的兩個 badge（`badges(at)[:2] == [":blue-badge[資料快照]", ":violet-badge[模擬]"]`，或意思相同的寫法）。該檔其他行不改；APP-3 的測試另證明頁首之後的 badge 只有 RS-2、RS-3、RS-5 的標籤。不重開 #40 |
| CL-APP-15 | RS-12、CL-APP-7；APP-3 | 休息安排的檢查點種類只由結果確定：折返點（`route.turnaround_checkpoint_id`）、加油站（`purpose = refuel`）、任一候選 `fuel_plan.checkpoints` 記錄的種類、騎士自己的休息（`origin` 是 `free_text`／`clarification`，不是折返點）→ 途經點；標籤以 `checkpoint_label(None, kind, checkpoint_id)` 組成。其他情形顯示 TX-APP-CP-UNKNOWN「檢查點（{checkpoint_id}）」（DA）。不修改後端；結果中提供種類或名稱併入 TI-APP-FUELNAME-1 |
| CL-APP-16 | RS-4、RS-12、RS-16、CL-APP-7、DF-2；APP-3 | 時間餘裕：`time_margin_s` ≥ 0 → 「{fmt_minutes(time_margin_s)} 分」；＜ 0 → 「-{fmt_minutes(−time_margin_s + 59)} 分」（超過期限的分鐘數無條件進位）；`None` → 「—」。休息安排的值是「{checkpoint_label}：{fmt_minutes(duration_s)} 分鐘（休息）」或「（加油停留）」。「分」「分鐘」取自 G3 原型；RS-4 AC(3) 的「等於 `fmt_*` 的結果」指數字部分。DF-2 不變 |

**Clarification（2026-11-21，續四）。** 由 Design Authority 依 Issue #41 R1 的 RS-41-01 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、R-41-5、R-41-APP4-2、TI-APP-TEST-1、TI-APP-PAGEDOC-1 在 `decision-20261121-issue41-qda.md` 第 7 節。上文沒有改動。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-17 | CL-APP-14 第 (ii) 點、R-41-APP4-1、RS-11；APP-3、APP-4、SIA | 「頁首之後的 badge 只有 RS-2、RS-3、RS-5 的標籤」只指 `st.badge` 元素（APP-2 `badges(at)` 的範圍）。`st.table`／`st.dataframe` 儲存格中的 badge 指令另由 RS-11 規範：只在來源證據的「來源類型」欄，值只有 RS-11 的類型標籤（示範入口一律「模擬」，結果中的類型寫成旁邊的文字） |

**Clarifications（2026-11-26）。** 由 Design Authority 依 Issue #42（APP-4）R1 的 RS-42-01、RS-42-02 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、R-42-1、R-42-CONF-1、R-42-DOC-1、R-42-SIA-1 在 `docs/governance/records/decisions/decision-20261126-issue42-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-18 | FI-2、PG-4、SS-5、§8.2；W-APP-CONF、G-DOC、SIA | 瀏覽器中 (a) 前端以範圍拒絕的出發油量（例如 `100.1`）仍顯示在欄位中，規劃沿用上一次套用的值，載入情境後亦然，SS-5 不提示；(b) 兩位小數顯示為一位、FI-2 的錯誤出現在顯示一位小數的欄位旁。FI-2 成立，「採用的條件」顯示實際使用的值。**SPEC-APP v1 接受為示範入口的已知限制**（列入 §8.2；正式入口 v1 不能規劃），本 run 不修改 `app/`。**正式入口能規劃之前，W-APP-CONF 必須消除 (a)、(b)**：規劃使用的出發油量等於按「規劃」時欄位顯示的值，否則不規劃；優先採用不偏離 G3 元件對照（`st.number_input`）的做法，需要換元件時交 acceptor；以瀏覽器的紀錄證明（R-42-CONF-1）。G-DOC 在 `DESIGN.md` §12 寫明這項限制 |
| CL-APP-19 | CL-APP-13、CL-APP-6；APP-4、SIA | CL-APP-13 的「`app/` 的 Streamlit callback」只指 SPEC-APP 的檔案（`app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/`）。`app/ui0_*.py` 的 callback 屬已結案的 SPEC-UI0（CL-APP-6），不受 CL-APP-13 約束，不需要處置 |

**Clarifications（2026-11-26，續）。** 由 Design Authority 依 SPEC-APP Spec Integration Audit 的 RS-SIA-01、OBS-2 與 F-1 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-SIA-1～R-SIA-3、TI-APP-ERR-2 在 `docs/governance/records/decisions/decision-20261126-spec-app-sia-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-20 | SAPP-AC3、ER-1、PG-5、§8.2；W-APP-CONF、G-ING | SAPP-AC3 的「例外」是 ER-1 範圍內的例外（`backend.new_context`、`run.start_plan`、`run.continue_plan` 與結果區的呈現），由 ER-1 fail closed。`page.render` 中結果區之後的輔助程式（過期提示、欄位錯誤、表單訊息、U-9、資料模式與「模擬」標籤）的例外只在 PG-5 的範圍內：只顯示 TX-APP-INTERNAL，不清除已畫出的有效結果；這是 §8.2 的已知限制（畫面可能同時有 TX-APP-INTERNAL 與有效的結果，並可能缺少過期提示或資料模式標籤；v1 只有注入例外才能到達）。任何 work item 在結果區之後加入程式，或加入處理使用者輸入、檔案或外部資料的程式（W-APP-CONF、G-ING），必須先把該段納入 ER-1 的範圍或使 PG-5 清除結果與已畫出的結果區，並以注入例外的測試證明（TI-APP-ERR-2） |
| CL-APP-21 | §8.2、TI-APP-SENTINEL-1、CL-APP-12 | (1) §8.2 經 §13 增列的已知、不涵蓋項目：CL-APP-18 第 1 點（示範入口的出發油量欄位顯示）、CL-APP-20（PG-5 範圍的例外）；`tests/test_app_results.py:552` 不是任何 AC 的證據（TI-APP-TEST-1）。(2) TI-APP-SENTINEL-1 的範圍是 push 時分支中含 Q-ACC-APP-2 所指字串的每一個追蹤中的檔案（測試檔、records、worklogs、`docs/handoff/` 與其他文件）；Orchestrator 在請求 push 之前以限定路徑的 `git grep -l -F` 重新產生出現位置清單，與 Q-ACC-APP-2 一起交 acceptor |

**Clarification（2026-11-26，續二）。** 由 Design Authority 依 Lightweight work item TI-APP-EOL-1（PA-APP-C2）的 routing signal Q-DA-EOL-1 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-EOL-1～R-EOL-5 在 `docs/governance/records/decisions/decision-20261126-app-eol-qda.md`。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-APP-22 | CL-APP-14 第 (i) 點、R-41-1、PA-APP-C2；TI-APP-EOL-1 | R-41-1 釘住的是 `tests/test_app_page.py` 的內容，不是換行：讀檔後先把 CRLF 換成 LF（孤立的 CR 保留），再做既有的還原與 SHA-256 核對（`APP2_PAGE_TEST_SHA256` 不變）。CL-APP-14 第 (i) 點增加第三處授權修改：只有 `test_e8_the_new_files_use_lf` 的本體，改為以函式內的 `from app_support import assert_committed_lf` 對同一份檔案清單逐一呼叫；R-41-1 的 `AUTHORIZED_LINES` 增加這一組，並以 `difflib` 核對恰好三個改動區塊、位置是 APP-2 的第 1045、1160 行與該本體的第一行（第 1448 行）。兩個測試檔的其他行不修改 |

## 14. SPEC-APP v1.1：CR-02 MVP+（Wide）的修訂（2026-12-12）

由 Design Authority 依 acceptor 的 D-70～D-73（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 10 節）寫定。產品介面的這些變更是 **acceptor 已接受的 contract change**（治理 §5.3 第 1 類）：內容是 `docs/cr/CR-02-mvp-plus.md` 第二版第 4 節（含 §4.7 Wide 與 D14 的兩個文字），本節把它寫成 SPEC-APP 的修訂；§14.8 的 clarifications 是第 2 類，不改變 accepted 語義。Lane、B4 Freeze 的限定例外、允許修改的檔案、verification、audit 與 release gate 在 `docs/governance/records/decisions/derivation-mvp-plus-impl.md`。UI 相對於 G3 與 DELTA 的差異在 `docs/ui/UI_CR01_DELTA.md` 第 15 節。**上文沒有改動；與本節衝突時以本節為準。**

本節描述的是要實作的介面；實作是否完成，以 W-MVP-IMPL 的 worklog 與 audit 為準。**有效的版本是 Wide**（§14.1）；Centered（§14.9）只是 commit B 的中間驗收基線與 rollback 的落點。

### 14.1 PG-1（取代第 4.4 節的 PG-1，以及 PG-2 中的 `layout="centered"`）

1. `st.set_page_config(page_title=TX-APP-TITLE, layout="wide")`。
2. **標題列**：`st.columns([1, 18, 5], vertical_alignment="center")`，依序是 `visual.render_brand_logo()`、原生的 `st.title(TX-APP-TITLE)`、PG-3 標籤的容器（標籤的規則不變）。其下是 `visual.render_brand_strip()`。
3. **兩區**：`st.columns([5, 7], gap="large")`。
   - **左區 Mission Input**（`st.container(border=True)`）：PG-4 示範橫幅與示範控制（只在示範入口）、(2) Profile 區、(3) Trip Planner 的標題與欄位、(4) 規劃進度、(5) 追問區塊、**(6) 路線確認區塊**。
   - **右區 Trip Result**：(7) 結果過期的提示、(8) 兩個分頁（Trip Result 在第一個）。沒有結果（session state 的 `outcome` 為空）時，Trip Result 分頁先畫 `visual.render_idle_art()`（裝飾，沒有文字），再接 TX-APP-IDLE（CL-MVP-1）。
4. 每個元素的呼叫、內容、文字，以及在各自區內的順序都不變；以「先左區、再右區」的閱讀順序，PG-1 的編號 (1)～(8) 的順序也不變。PG-3、PG-4、PG-5、PF-\*、FI-\*、SS-\* 的其他規定不變。
5. 視窗很窄時，Streamlit 原生會把兩區上下排列，順序與 Centered 相同（Streamlit 的原生行為；只要求 `derivation-mvp-plus-impl.md` 第 5.1 節 V-7 的基本 smoke test）。

### 14.2 PG-2（取代）

**只用 Streamlit 1.67.0 的標準元件**，元件依 UI_DESIGN §6、DELTA §12 與 DELTA 第 15 節的對照；綠色只用在 PASS 與 FEASIBLE（矩陣與燈號的綠色只表示 PASS，刻度的綠色只表示 FEASIBLE）；提示框不使用 `st.success`。**唯一的例外：`app/mtc_app/visual.py`（Presentation Module）可以呼叫 `st.html`**，條件如下：

- (a) 只輸出 §14.3、§14.4 的四個元件（Departure Clock、Daylight Window、Mission Validation、Validation Matrix）、brand 元件（Wide：`render_brand_logo`、`render_brand_strip`、`render_idle_art`；Centered：`render_brand_band`）與它們的 `<style>`；外層只用 `div`、`p`、`b`、`span`、`i`、`img`、`style`。
- (b) 不執行 JavaScript：不用 `unsafe_allow_javascript`，不寫 `<script>`、事件屬性或 `javascript:`。
- (c) 不載入外部資源：圖形一律是 `data:image/svg+xml;base64` 的 `<img>`；解碼後的 SVG 不含 `script`、`foreignObject`、`image`、`use`、`a`，沒有指向 `#` 以外的 `href`，沒有 `url()`（`url(#id)` 除外）；CSS 沒有 `url()`、`@import`。除了 SVG 命名空間，不出現任何 URL。
- (d) CSS 只選取本模組自己的 `rg-` class，不選取 Streamlit 的元素、`data-testid` 或內部 class。
- (e) 不放使用者輸入的原文（行程描述、地名輸入）。所有文字先跳脫。
- (f) 只讀傳入的 PlanResult，不呼叫後端、不寫 session state。
- (g) UI_DESIGN §7 列出的不使用的互動照舊不使用：不得有只在滑鼠停留時出現的資訊（CL-MVP-5）。

其他模組（`page.py`、`results.py`、`form.py`、`session.py`、`texts.py`、`backend.py`、兩個入口與 `mtc_demo`）仍然不得使用 `st.html`、`components`、`unsafe_allow_html` 或 `unsafe_allow_javascript`；它們只呼叫 `visual` 的函式。

### 14.3 RS-4（修訂）

計畫狀態標籤與 CONDITIONAL 待確認事項的部分不變。原本「四張 `st.metric` 一列」改為：

1. 左欄是 `visual.render_departure_clock(result)`。
2. 右欄是同樣的四張卡片，排成 2×2。標籤、值、順序與來回行程的 TX-APP-ROUND-ARRIVAL 都不變。
3. `TX_ETA_NOTE`（與 `margin_basis == "default"` 時的 `TX_DEFAULT_MARGIN`）之後是 `visual.render_daylight_window(result)`，再接原本的路線摘要。

RS-4 的其餘部分不變。

### 14.4 Validation & Replanning（RS-7 修訂；RS-15 之前）

- `plan`：Validation & Replanning 分頁在逐條規則（RS-15）之前加上 `visual.render_mission_validation(result)` 與 `visual.render_validation_matrix(result)`。
- `infeasible`：Validation & Replanning 的原因摘要之後，**以 `visual.render_validation_matrix(result)` 取代**「各規則的 FAIL 統計」的說明與兩欄表格（D12）。矩陣每列的 FAIL 數就是 `fail_counts`。代表性失敗候選的逐條規則結果之前加上 `visual.render_mission_validation(result)`。顯示條件同 RS-7：`representative` 是 `None` 時兩者都不畫（CL-MVP-3）。
- Trip Result（`infeasible`）：原因摘要（`st.error`）之後加上 `render_departure_clock` 與 `render_daylight_window`，再接 TX-APP-INF-POINTER。
- 沒有候選時，四個元件都不畫（回傳空字串），原生的文字照舊。規則結果缺漏、重複或為未知的值時不猜測，丟出錯誤，由既有的 ER-1 顯示 TX-APP-INTERNAL（AC-13；CL-MVP-2）。
- 只有 `plan` 與 `infeasible` 呼叫 `visual`（CL-MVP-4；RS-1 的顯示鏈）。

### 14.5 資料來源（D6、D9）

| 顯示 | 欄位 |
| --- | --- |
| 候選刻度、矩陣 | 最後一輪的 `candidates[].plan_id`、`departure_time`、`plan_status`、`rule_results[].result` |
| 推薦／代表候選 | `recommended_plan_id`；`infeasibility_report.representative.plan_id` |
| 出發、典型、保守抵達 | 該候選的 `departure_time`、`eta_typ_end`、`eta_safe_end`（`fmt_time`；缺值為「—」） |
| 時間限制 | 該候選的 `time_limit` |
| 時間限制的標示 | 與 `adopted_conditions.latest_arrival` 比較（SPEC-VAL R1-2：`time_limit` = min(民用暮光, 最晚抵達)）：**較早**時寫「早於最晚抵達時間：民用暮光終，EV-DUSK」；**相等**時只寫「等於最晚抵達時間」，不宣稱唯一來源；**較晚或缺值**時只寫時間，不寫來源 |
| 餘裕 | `time_margin_s`（`margin_text`，CL-APP-16） |
| 規則名稱、狀態字 | `T.RULE_NAMES`、`T.STATUS_LABELS` |
| 候選間隔 | `evaluation.step_min` |

**不顯示**民用暮光的時間：PlanResult 與 EV-DUSK 都沒有這個值。圖形位置用秒計算，標籤用產品的分鐘格式（TX-VIS-PRECISION）。

### 14.6 文字

**新增（TX-VIS-\*，放在 `app/mtc_app/texts.py`）**：

| 代號 | 文字 |
| --- | --- |
| TX-VIS-CLOCK | 「DEPARTURE CLOCK」；說明「候選 {first}–{last}・每 {step} 分鐘・共 {n} 個（{狀態} {k} 個、…）」 |
| TX-VIS-DAY | 「DAYLIGHT WINDOW・放大 {from}–{to}」 |
| TX-VIS-LIMIT | 三種：「時間限制 {t}（等於最晚抵達時間）」／「時間限制 {t}（早於最晚抵達時間：民用暮光終，EV-DUSK）」／「時間限制 {t}」 |
| TX-VIS-PRECISION | 「時間顯示到分鐘，秒數捨去；時間餘裕以秒計算後取整分鐘，所以可能和兩個顯示的時間相減差 1 分鐘。時間限制取最晚抵達時間與民用暮光終之中較早的一個。」 |
| TX-VIS-MISSION | 「MISSION VALIDATION・{推薦的候選／代表性失敗候選}（{t} 出發）」 |
| TX-VIS-MATRIX | 「VALIDATION MATRIX・」＋現有的 TX-FAIL-COUNTS-CAPTION；圖例「PASS（短格）」「FAIL（整格）」「UNKNOWN（斜線）」 |
| TX-VIS-ALT-\* | 圖片的替代文字，由同一組值組成（例：「出發時鐘：候選出發時間 06:00 到 16:45，每 15 分鐘，共 44 個；可行 44 個；推薦 16:45；時間限制 17:00。」） |

**修訂（D14；acceptor D-71）**：

| 代號 | v1 | v1.1 |
| --- | --- | --- |
| TX-APP-IDLE | 「尚未規劃。填好上方的條件後按「規劃」。」（G3 原型的文字，第 4.10 節） | 「尚未規劃。填好 Trip Planner 的條件後按「規劃」。」 |
| TX-APP-NO-PLAN | 「這次沒有產生計畫，原因見上方的訊息。」（DA，第 4.10 節） | 「這次沒有產生計畫，原因見 Trip Planner 的訊息。」 |

TX-APP-STALE 的「下方仍是上次規劃的結果」在 Wide 仍然正確（過期提示在分頁之上），不改。G3 原型 `prototype/index.html` 不修改；新的 TX-APP-IDLE 的出處是 DELTA 第 15 節。其他文字一字不改；`texts.py` 的既有常數不刪除。第 4.10 節的「用語」規定同樣適用於 TX-VIS-\* 與圖片的 `alt`。

### 14.7 Theme（CR §3 第 1 項）

根目錄 `.streamlit/config.toml` 的 `[theme]` 表是 Ridgeline theme（深色；主色 `#A24B0E`；內容同 `docs/cr/CR-02-art-direction/poc-streamlit/.streamlit/config.toml` 的 `[theme]` 表，只因 AC-9 在實際值上未通過才可調整）。只用 Streamlit 1.67.0 的 theme 設定，不寫選取 Streamlit 元素的 CSS；不設定 `fontFaces`，不出現任何 URL（字型只用本機字型名稱）。`[browser]`、`[client]`、`[server]` 不改，所以 HT-1「伺服器只聽 `localhost`、不送使用統計」照舊成立。

### 14.8 錯誤處理與 clarifications（治理 §5.3 第 2 類）

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-MVP-1 | ER-1、ER-2、PG-5、CL-APP-20；§14.1 | 結果區中的 `visual` 呼叫都在 RS 的呈現之內，例外由 ER-1 fail closed（清除結果、TX-APP-INTERNAL、不顯示例外內容）。頁面層級的 brand 元件與 idle art 不讀任何資料（沒有參數、不讀 session state 或結果），例外屬 PG-5：只顯示 TX-APP-INTERNAL，不顯示例外內容。它們不得放在 `render_outcome` 之後（不在 CL-APP-20 的「結果區之後的輔助程式」中新增任何呼叫），也不得放在任何 `except` 區塊內（ER-2）。idle art 只在沒有 Outcome 時、TX-APP-IDLE 之前畫；ER-1 的失敗路徑照舊只顯示 TX-APP-IDLE，不畫 idle art |
| CL-MVP-2 | AC-13、H-4；§14.4 | 每個元件各自 fail closed：Validation Matrix 與 Mission Validation 都要求所畫的每個候選的規則 1～4 各恰好一個結果，而且是 PASS、FAIL、UNKNOWN 之一，否則丟出錯誤；候選刻度遇到 FEASIBLE、CONDITIONAL、INFEASIBLE 以外的 `plan_status` 同樣丟出錯誤。抵達時間、餘裕、時間限制、規則 5 的缺值不是錯誤：顯示「—」或不畫該標記，不補出數值 |
| CL-MVP-3 | RS-7；§14.4 | `infeasible` 而 `representative` 是 `None` 時：Validation & Replanning 不畫矩陣與 Mission Validation（繼承 RS-7「不顯示統計與代表候選」）；Trip Result 的 Departure Clock 只畫最後一輪的候選刻度，沒有指針、沒有時間限制；Daylight Window 不畫 |
| CL-MVP-4 | RS-1、H-4 | `visual` 的函式只在 `plan` 與 `infeasible` 的路徑被呼叫；`route_error`、`evaluation_failed`、`output_validation_error` 的畫面沒有任何 visual 元件（不顯示任何計畫狀態、候選或規則結果的圖形） |
| CL-MVP-5 | PG-2 (g)、UI_DESIGN §7 | 不使用 SVG `<title>` 或 `title` 屬性作為任何資訊的唯一載體；每張資料圖的資訊都能由它的 `alt`（TX-VIS-ALT-\*）或原生元素（卡片、規則說明、候選表）取得。裝飾圖（brand 元件、idle art）`aria-hidden`、`alt` 為空 |
| CL-MVP-6 | §14.6；E-7 | TX-VIS-LIMIT 的三種文字、TX-VIS-PRECISION、TX-APP-IDLE 與 TX-APP-NO-PLAN 的 v1.1 文字以本節為逐字來源，測試逐字對照本檔（TX-APP-IDLE 另對照 DELTA 第 15 節）；TX-VIS-\* 中含 `{…}` 的樣板，測試對照其固定部分 |

### 14.9 Centered（commit B 的中間基線與 rollback 的落點）

只在 commit C（Wide）被撤回時成為有效版本：PG-1 依第 4.4 節（v1）由上到下一欄，`st.set_page_config(layout="centered")`，標題之前加上 `visual.render_brand_band()`（裝飾，沒有文字），標題與資料模式標籤的內容和順序不變；TX-APP-IDLE、TX-APP-NO-PLAN 是 v1 的文字；PG-2 (a) 的 brand 元件只有 `render_brand_band`。§14.2～§14.8 的其他內容相同。

### 14.10 Spec 層級的驗收；已知不涵蓋

- **驗收**：`docs/cr/CR-02-mvp-plus.md` 第 6 節的 AC-1～AC-13（逐字有效），加上 `derivation-mvp-plus-impl.md` 第 5.1 節的 V-1～V-7 與第 5.2 節的高風險類別判定。
- **已知不涵蓋、不得記為已涵蓋**：實際投影的可讀性（AC-9 只作近似評估；交件前的確認事項，D7、D11）；窄螢幕超出 V-7 基本 smoke test 的部分；正式入口以真實設定在 MVP+ 基線上的實際規劃（NOT RUN，`derivation-mvp-plus-impl.md` 第 2.3 節）；側欄變體（不採用）；Wide 按下「規劃」之後要往上捲才看得到結果（CR F-10，已接受的限制）。

### 14.11 Amendment 1（2026-12-12）：CL-MVP-7

Design Authority 依 W-MVP-IMPL 的 routing（commit B）追加，裁決與理由在 `derivation-mvp-plus-impl.md` 第 12 節。治理 §5.3 第 2 類，不改變 accepted 語義；§14.1～§14.10 不改。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-MVP-7 | NFR1；APP-3 AC(11)；§14.6 TX-VIS-DAY；CR AC-4 | APP-3 AC(11) 要求「畫面上每一個時間都可以追到 PlanResult 的欄位」。Daylight Window 標題（TX-VIS-DAY）中的兩個放大界線 `{from}`、`{to}` 以「依 CR AC-4 的規則由欄位決定性地計算」作為追溯：15 分鐘格、前後各留 15 分鐘，涵蓋圖中畫出的每個時間。驗證時測試要由欄位獨立重算兩個界線，不呼叫 `visual`，並只對該標題的確切字串適用；也要斷言該標題只在有推薦或代表候選時出現一次。畫面上任何其他位置的時間，包括同一元件的 `alt` 與說明，照舊必須等於欄位的格式化值。TX-VIS-DAY 的文字不改 |

### 14.12 Amendment 2（2026-12-13）：CL-MVP-8

Design Authority 依 W-MVP-IMPL 的第二次 routing（commit B）追加，裁決與理由在 `derivation-mvp-plus-impl.md` 第 13 節。治理 §5.3 第 2 類，不改變 accepted 語義；§14.1～§14.11 不改。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-MVP-8 | NFR1；APP-3 AC(11)；§14.2 PG-2 (a)、(d) | APP-3 AC(11) 的「畫面上每一個時間、距離、百分比」，對 `st.html` 的本體而言是讀者看得到的內容：文字、`alt`、標題、說明。它不包括 `visual.STYLE` 這段固定的樣式表：樣式表不顯示、不由 PlanResult 產生，而且每個頁面都相同。STYLE 的內容由 PG-2 (c)、(d) 與 AC-6 約束。驗證時，測試要先斷言每個 `Html` 本體以 `visual.STYLE` 開頭、本體沒有第二個外層 `<style>` 區塊、STYLE 的出現次數等於 `Html` 節點數，然後才只移除這段確切的常數，不以正則移除任何樣式區塊。其餘內容照舊受全部掃描。STYLE 與 TX-VIS-\* 的內容不改 |
