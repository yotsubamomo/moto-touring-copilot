# Derivation record — SPEC-DOC：`README.md` 與 `DESIGN.md` 依實際狀態更新（G-DOC）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-doc`（v1，2026-11-26） |
| Spec | **SPEC-DOC v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 5 節 frontier 第 1 列、第 6 節事件 2；HEAD `f052f79`，branch `oc1-run6-doc`）。acceptor 的 designation 原文：「開 G-DOC run」 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`README.md`、`docs/spec`、`docs/requirement`、`docs/proposal`、`docs/grill`、`docs/ui`、`prototype` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD -- …`，exit 0） |
| 受影響文件的現況 | `DESIGN.md` 1589 行（HEAD blob SHA-256 `784121b1…29be`）；`README.md` 38 行（HEAD blob SHA-256 `e35d25c0…e256`）。兩份自 `5a66287`（2026-11-15）起沒有修改 |
| 程式基線 | **`9cc4773`**（run BASE）。`9cc4773..HEAD` 只新增 run record，`src/`、`app/`、`tests/`、`experiments/` 沒有變更。本 Spec 的四張 Ticket 都不修改程式，所以文件描述的「現況」一律以這個基線的程式與截至本 record 的紀錄為準 |
| 跨 Spec 的依據 | first-run derivation（`decision-20261117-oc1-first-run-derivation.md`）§4 的 AB-12 列、§6 的 G-DOC 列、§7 的 RV-1～RV-5；九份 derivation record 與九份 phase acceptance（SPEC-B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP）的 tracked items；`decision-20261120-pd5-model.md`；`decision-20261120-e1-freeze-preparation.md`；`decision-20261117-high-risk-categories.md` |
| Lane | **Formal**（Spec＋Tickets＋Orchestrator），理由見第 3 節 |
| Tickets | DOC-1～DOC-4（第 6 節）。Issues 待 Orchestrator 建立（OC-1 §4.1、D-3） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；不改動 acceptor 已確認的文字、G3、FM-6 或任何程式與測試。SPEC-DOC v1 只把兩份文件改成**依 code baseline `9cc4773` 與既有紀錄的實際狀態**：目前能執行的只有測試、契約 CLI、示範入口（合成資料、腳本化 Planner、全頁標「模擬」）與不能規劃的正式入口；真實 API、真實資料、E1 Lite／E2 的正式執行都是 NOT RUN 或 BLOCKED，文件如實這樣寫。四張 Ticket implementation-ready（Issue 建立後）；DOC-4 的安裝步驟需要連到 PyPI（第 4.3 節）。**AB-12 不因本 Spec 記為 PASS**（之後的工作完成後還要再同步，第 7 節）。一個 acceptor 問題（Q-ACC-DOC-1，不擋執行）。沒有 escalation |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 6 項：`README.md`（專題介紹、Installation、How to Run、Demo）、`DESIGN.md` 各章（含 Results、Limitations、Conclusion）依實際狀態維護（D-4）。
- OC-1 §3.1 **AB-12**：「`README.md` 與 `DESIGN.md` 依實際狀態更新：Installation、How to Run 實際跑過；Architecture、Flowchart、行號 Pseudocode 與實作一致；Results 只寫真實執行所得，未執行者標 NOT RUN」；證據要求「實際執行的紀錄；文件與程式的對照」。
- OC-1 §3.2：AB-12 另須實際執行的證據；憑證、付費或私有資料授權未到位的部分記為 BLOCKED，不記為 PASS。
- OC-1 §2.2：不修改 `docs/requirement/`、`docs/proposal/`、G1、G3；Final PPT、Final Video 與任何繳交、發布不在範圍內（RB-2）。不恢復已接受的 Scope Reduction。
- OC-1 §2.3：root `CLAUDE.md` 的私有資料、憑證與付費、誠信與用語規則；RB-1～RB-7。
- OC-1 §7：`DESIGN.md` 的修改若改變 Must 範圍或第 3 節的 acceptance boundary，是 OC-1 的變更。本 Spec 因此只改狀態陳述、對照與限制，不改需求與範圍（第 5.4 節）。
- OC-1 §4.1：DA derive 目前沒有票的工作（含 G-DOC）並建立 derived Issues（D-3）。
- 上位契約 `docs/requirement/requirements_proposal.txt`：第四節的三種技術表示（System Architecture 以 ①②③… 編號、Flowchart 呈現 Input → Processing → AI/Analytics → Decision → Output 並視需要含 Decision、Loop、Exception、Human Interaction、行號 Pseudocode）；第六節 B 的 Final Handover（README 的專題介紹、Installation、How to Run、Demo；DESIGN 的 Problem → … → How to Run → Results；「下一位開發者仍能透過 GitHub + README.md + DESIGN.md 理解、執行、驗證並繼續開發」）。
- run record 第 1 節的限制（不讀 `data/`、不新增 API 支出、不改 FM-6、G3 與上位文件、不 push，README 的安裝與執行要實際跑過）。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| OC-1 | §2.1 第 6 項、§3.1 AB-12（全文）、§3.2、§7 |
| `docs/requirement/requirements_proposal.txt` | 第四節「Proposal 必須提供以下三種技術表示」；第六節 B（唯讀） |
| root `CLAUDE.md` | 「上位契約與判準」「私有資料」「憑證與付費」「實驗與陳述的誠信」（含五條用語規則）各節 |
| Bindings m7 | 第 2.6 節 RB-1～RB-7；第 5 節的 release gate（README 的安裝與執行要實際跑過；`git ls-files` 的私有資料檢查） |
| `decision-20261117-high-risk-categories.md` | §3.1（H-1）、§3.2（H-2）、§3.3（H-3，特別是判定第 3、4 項）、§5 |
| `derivation-spec-app.md` | §4.11 HT-1～HT-4（How to Run 的指令）；§9.1 A-6；§9.2 TI-APP-DOC-1；§13 CL-APP-18 |
| 九份 phase acceptance | 各自的「分配到的 AB 部分」「tracked items」「BLOCKED、NOT VERIFIED、NOT RUN」「狀態」各節：現況陳述的依據 |
| `decision-20261120-pd5-model.md` | 全文（PD-5 的決定與它不涵蓋的事項） |
| `docs/governance/records/worklog/20261120-c3-smoke.md` | 檔首狀態列、第 8 節 R-4、第 9 節（C3 的 LLM 半部第二次執行）、第 11 節 |
| `docs/governance/records/worklog/20261120-e1-freeze.md` | 第 9 節（重跑：G-REG、AQ-1、`FM-20261120-01`）、第 11 節 |
| 第 9 節列出的各 tracked item 的來源 record | 各列的原文 |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：`docs/spec/` 的任何修改（SPEC-001 的文字同步，TI-DOC-SPEC-1）；程式中的模組說明與註解（TI-APP-PAGEDOC-1、F-SIA-RTE-02、TI-RTE-26-1、R-32-DOC-3 的 `rule5.py` 部分）；`docs/cr/`、`docs/ticket/`、`docs/ui/`、`docs/handoff/` 與 root `CLAUDE.md`、`AGENTS.md`；Conclusion 的 Contributions；E1 Lite、E2 的結果；之後的工作完成時的再同步（W-DOC-FINAL）；Final PPT、Final Video；新增圖片或任何 tooling。

## 3. Lane determination（BD-DOC-1）

**Formal。** 依 Bindings 第 4 節與治理 §3.6-C：

1. **整體結果需要多個 execution units 與 dependencies。** G-DOC 的整體結果是兩份課程必繳文件依實際狀態改寫：`DESIGN.md` 1589 行中有 28 行含「尚未實作／尚未選定／尚未完成／尚未寫定」，另有許多「已建立」「Spike」「仍依 v0.2」之類的狀態陳述，以及 §9.1 模組表、§10、§11、§12 都已過時；`README.md` 全文過時（「Proposal 階段，尚未實作」、P50／P90、Google Maps 比較、多個 Agent 分工）；另有第 9 節約四十項分散在九份 Spec 的 tracked items。這些工作需要四種彼此不同的驗證：(a) 狀態陳述逐條對照紀錄與程式；(b) Architecture、Flowchart、Pseudocode 逐行對照程式；(c) 限制逐條對照來源 record；(d) 在全新的 clone 與虛擬環境中實際執行安裝與執行步驟。四者有先後依賴（README 摘要其他三者的結果，§10 與 README 共用指令），而且都改同一份 `DESIGN.md`，需要區段的分配與順序管理。這是「分解成多個 execution units、管理其 dependencies、跨多個 Executor／Reviewer session 協調完成」（Bindings 第 4 節第 2 列；治理 §3.6-C）。
2. **不是行政作業慣例。** Bindings 第 4 節「文件維護等行政作業慣例」一列指的是不改變驗收標準的例行維護（治理 §3.6-B 的除外條件）。G-DOC 是 OC-1 acceptance boundary 的一項（AB-12），有自己的證據要求，而且幾乎每一處修改都涉及 H-3（判定第 3、4 項）；它不屬於那一列。
3. **不依本次增量判定**（治理 §3.3）：把它拆成數個 Lightweight 指示會繞過整體的 Formal 協調，不採用。
4. **不是 §3.6-B。** 本 Spec 不建立產品行為、介面、invariant 或 gate 的新設計基線；它的設計內容只有文件的狀態用語、區段分配與驗收方式（第 5 節），屬治理 §5.3 第 2 類的 derived contract 設計。

Formal 因此是 Spec＋Tickets＋Orchestrator：每張 Ticket 一次 independent audit，SPEC-DOC 另有 Spec Integration Audit（四張 Ticket，單 Ticket fast path 不適用），之後 DA phase acceptance。

## 4. Boundary determination

**在 OC-1 boundary 內。** 依據：G-DOC 是 OC-1 §2.1 第 6 項與 AB-12 明列的範圍，first-run derivation §6 把它的 derivation 交給 DA「在功能接近完成時」。acceptor 以「開 G-DOC run」指定了時機；此時已 phase-accepted 的 Spec 有九份，SPEC-APP phase acceptance §6 第二表的其餘項目都是 BLOCKED 或未 ready（其中 G-SRC、G-ING、G-E2 等仍可由 DA 之後 derive）。所以本 Spec 寫的是「此刻」的實際狀態；之後任何工作改變了狀態，文件都要再同步（W-DOC-FINAL，第 7 節）。本 Spec 不新增 Must、不引入 Should、不恢復 Scope Reduction，不修改任何程式、測試、上位文件、凍結基線或治理檔案。

### 4.1 現況（DA 依紀錄核對的讀法；Executor 必須自己重新核對，不得照抄）

| 項目 | 現況（code baseline `9cc4773`） | 依據 |
| --- | --- | --- |
| `contracts`（資料契約 v0.3、凍結清單） | 已實作，以合成資料測試 | SPEC-B1、SPEC-R1、SPEC-E1 phase acceptance |
| `ingest`（停等事件、v0.3 欄位） | 已實作；多檔上傳、合併、以內容去重複、Profile 更新**尚未實作**（G-ING） | SPEC-B1；SPEC-APP §5 |
| `pace`（配速表、ETA、停等寬放、餘裕係數） | 已實作 | SPEC-B1、SPEC-E1 |
| `routing`（路線快照、國道檢查、目標 GPX、路線引擎 client） | 已實作，以合成資料測試；產品中的真實路線請求 **NOT RUN**，真實道路名稱 NOT VERIFIED（SPEC-R1 NV-1） | SPEC-R1 |
| `routes`（路線目錄、檢查點、`ridden_share_pct`、重新分類） | 已實作；路段對應鄉鎮 **BLOCKED**（SB-3） | SPEC-RTE |
| `sources` | 只有油量與加油站的計算（`sources/fuel.py`）；預報、暮光終、加油站資料、路況事件的取得**尚未實作**（G-SRC） | SPEC-VAL；SPEC-APP §5 |
| `validator` | 規則 1、2、4、5、計畫狀態、規則 3 的範圍判定已實作；規則 3 的產品判定 **BLOCKED**（W-VAL-R3） | SPEC-B1（B1-5）、SPEC-VAL |
| `plan`（結果的 Schema、固定文字、顯示格式） | 已實作 | SPEC-CON |
| `planner`（主程式、候選評估、重新規劃、LLM 三步驟） | 已實作，只以合成資料與腳本化的 transport 測試；產品中的真實 LLM 呼叫 **BLOCKED**（W-PLN-LIVE，沒有支出授權）；Algorithm 1 第 08 行的工具呼叫迴圈**尚未實作**（W-PLN-ACQ） | SPEC-PLN |
| `kb`（知識庫、詞彙表） | **尚未實作**（G-KB、W-PLN-KB BLOCKED） | first-run §6；SPEC-APP §5 |
| `app/` | 示範入口 `app/demo.py`（合成資料、腳本化 Planner、全頁標「模擬」）；正式入口 `app/main.py`（v1 列出缺少的元件，**不能規劃**）；UI-0 Skeleton `app/ui0_*.py`（UI Delta Gate PASS／ACCEPTED 的檢視對象） | SPEC-APP、SPEC-UI0；`decision-20261120-ui-delta-gate.md` |
| E1 Lite | 程式與分析計畫已凍結（`experiments/freeze/FM-20261120-01.json`）；正式執行 **NOT RUN**（保留給 acceptor） | SPEC-E1；W-FREEZE worklog 第 9、11 節 |
| E2 | **尚未實作**（G-E2 沒有 derive）；**NOT RUN** | first-run §6 |
| C3 | LLM 半部在 2026-11-20 以真實 API、模擬工具執行過（`claude-sonnet-5-5` 達門檻，估計花費約 US$0.257，不是帳單）；氣象署授權碼沒有申請，**C3 整體不是 PASS** | C3 worklog 第 9、11 節；PD-5 record |
| PD-5 | `claude-sonnet-5-5`（acceptor 2026-11-20） | `decision-20261120-pd5-model.md` |
| OC-1 的 AB | 沒有任何一項是 PASS；AB-5、AB-9 BLOCKED | 各 phase acceptance |

### 4.2 可以寫成現況與不可以寫成現況的

- **可以**：上表的內容；每一份 phase-accepted Spec 涵蓋的程式行為，限定為「以合成資料測試」；示範入口能操作的流程，標明是模擬；技術檢查（C1～C4、C4b、C3 的 LLM 半部、凍結前的 G-REG 與 AQ-1）已記錄的結果，標明「技術檢查，不是 E1 Lite／E2 的結果」並引用紀錄；E1 的凍結。
- **不可以**：正式入口能規劃；任何真實 API、真實資料或真實路線請求的產品執行；E1 Lite、E2 的任何結果；任何 AB、OC-1、C3 整體或產品的 PASS、「完成」或「已驗證」；個人配速比 Google Maps 或一般導航準；`ETA_safe` 是 P90 或任何百分位數；降雨機率 ≥70% 的規則是官方警特報；折返判斷的啟發式門檻已驗證；檔案只留在使用者的電腦上；把示範入口的畫面寫成實際執行（A-6）。

### 4.3 How to Run 的邊界

- 寫進 `README.md` 的安裝與執行步驟，**每一個指令都要在全新的 clone 與全新的虛擬環境中照文字實際執行過**（Bindings 第 5 節；AB-12）。沒有跑過的指令不出現在 README 的步驟中。
- 全新虛擬環境的安裝需要從 PyPI 下載套件。這是 OC-1 的授權內、AB-12 要求的動作，不屬於 RB-1～RB-7（不是付費、發布或私有資料）；本 DA 把它限定為 DOC-4 以 `pip` 連到 PyPI 安裝文件所寫的套件，以及 `localhost` 的啟動檢查，**沒有其他對外連線**（A-2，知悉）。連不上 PyPI 時，安裝步驟記為 BLOCKED，不以既有的 `.venv` 代替「全新環境」的宣稱。
- 需要私有資料、`.env` 中的憑證或付費 API 的指令（`ingest` 的真實 GPX、E1 Lite 的正式執行、C3 的真實 API 測試），只寫在 `DESIGN.md` §10 的「需要授權、本次沒有執行」小節，標 NOT RUN，指令的形式由閱讀原始碼取得，不執行。

### 4.4 BLOCKED 的呈現

`DESIGN.md` 新增 §9.7「實作現況與未完成項目」（DD-DOC-5），README 以幾行摘要並連到它。BLOCKED 的每一列寫明缺什麼、由誰才能解決（以白話寫「專題負責人的付費授權」「氣象署授權碼」「私有騎乘資料的使用授權」等），不寫成延後完成的預告。

### 4.5 Acceptor 保留的事項

本 Spec 不決定、不執行：push、PR、合併與 README 公開的時機（RB-1）；任何繳交與發布（RB-2）；憑證（RB-3）；支出（RB-4）；修改 root `CLAUDE.md`、`AGENTS.md` 與凍結基線（RB-5）；私有資料（RB-7）；E1 Lite、E2 的正式執行（OC-1 §4.2）；`DESIGN.md` 中標為「待專題負責人確認」的事項。需要 acceptor 的只有 Q-ACC-DOC-1（第 10 節）。

## 5. DA 決定（SPEC-DOC 的一部分）

### 5.1 位置與區段的分配

| ID | 決定 |
| --- | --- |
| DD-DOC-1 | **只修改 `DESIGN.md` 與 `README.md`**，以及各 Ticket 自己的 worklog。區段分配（每一處只屬於一張 Ticket，避免重疊）：**DOC-1**：檔首的狀態區塊、§2、§4.1、§4.2、§5、§6、§7 的狀態陳述，§9.1、§9.2、§9.5、§9.6，新增的 §9.7。**DOC-2**：§3 全部、§4.3、§8 全部。**DOC-3**：§11、§12。**DOC-4**：`README.md` 全文、§10。§1、§9.3、§9.4、§13.1～§13.5 不修改（§9.3、§9.4 可在節首加一行指向 §9.7 的說明，由 DOC-1 做）。§13 的 Change Log 表每張 Ticket 各在表尾加一列，只寫該 Ticket 的變更 |
| DD-DOC-2 | **現況的依據與優先順序**：(1) code baseline `9cc4773` 的追蹤中檔案（`git ls-files`、`git show 9cc4773:<path>`）；(2) phase acceptance 與 run record 的完成報告；(3) Lightweight work item 的 worklog 與 audit record。文件與上列不一致時，以上列為準。上列彼此不一致或無法判定時，寫 NOT VERIFIED 並停止該項、route 至 Design Authority，不猜測 |
| DD-DOC-3 | **引用**：每一句現況陳述都要能追到 DD-DOC-2 的來源；文件中以章節或檔案路徑引用即可（例如「見 §9.7」或「`docs/governance/records/decisions/decision-20261120-pd5-model.md`」），逐句的來源寫在 worklog 的變更表（E-3） |

### 5.2 狀態用語（ST-\*）

| ID | 用語 | 只能用在 |
| --- | --- | --- |
| ST-1 | 「已實作（以合成資料測試）」 | code baseline 有程式、所屬 Spec 已 phase-accept 的能力。不得省略括號內的範圍 |
| ST-2 | 「示範（模擬）」 | 示範入口的流程與畫面；一律同時寫明「合成資料、腳本化的 Planner，不是實際執行」 |
| ST-3 | 「尚未實作」 | code baseline 沒有程式的能力，附 work item 的白話說明 |
| ST-4 | 「BLOCKED」 | 缺憑證、付費授權、私有資料授權或外部條件而無法推進者，附缺少的項目 |
| ST-5 | 「NOT RUN」 | 實驗、真實 API、真實資料、真實路線請求等沒有執行過的執行 |
| ST-6 | 「NOT VERIFIED」 | 沒有證據證明的性質（例如其他作業系統與 Python 版本、真實道路名稱、Mermaid 的實際顯示） |
| ST-7 | 「PASS」「通過」 | 只能引用紀錄中技術檢查或 gate 的結果，並寫明是哪一項檢查、不是 E1 Lite／E2 的結果。**不得**用在 AB、OC-1、C3 整體、E1 Lite、E2 或產品 |
| ST-8 | 「完成」「已驗證」 | 不用來描述產品、實驗或任何啟發式門檻。「凍結」只用在 E1 的凍結清單與 G1、G3 |

### 5.3 保留的文字（DD-DOC-4）

- §1、§2.1 的 FR 表、§2.2、§2.3 的 Scope Matrix 與 Should 順序、§2.4：需求文字與 Must／Should／Won't 的分類**不改**；只能更新括號中的實作狀態（例如「尚未實作」）。
- §4.2 的規則定義、§6.1 的定義與算式、§6.2、§6.3 的設計與驗收標準：**不改**；只更新節首或句中的狀態陳述。
- 例外：第 9 節判為「納入」、要把**已實作的 derived contract 細節**寫進 `DESIGN.md` 的項目（RV-3、RV-4、RV-6～RV-14 的 `DESIGN.md` 部分、TI-RTE-DOC-1 的 §5 部分），以**新增句子並引用來源 record** 的方式寫入，不刪改既有的定義句；新增的內容與既有定義衝突時，停止並 route 至 Design Authority。
- §8 的 Algorithm 1 程式碼區塊（第 01～26 行）**位元相同**；§3 的 Mermaid 架構圖區塊**位元相同**。
- §9.1 表的「範圍」欄不改。§9.3、§9.4 的計畫內容與已接受的規則（12/5 凍結、捨棄順序）不改。
- §13.1～§13.5 不改；Change Log 表只在表尾新增列。
- 引用 acceptor 已確認的文字（U-1～U-22、SPEC-001 5.5 的固定文字、各項裁決原文）逐字保留。
- 檔首現有的三段狀態說明逐字保留，前面加一行「以下是 2026-11-15 的狀態紀錄（歷史，不是現況）」；新的現況區塊放在它之前（DOC-1）。
- 文中「待專題負責人確認」「待確認」的事項：只有在紀錄中找得到 acceptor 的確認時才改寫，並引用該紀錄；找不到時維持原文，不代為確認（A-7）。

### 5.4 BLOCKED 的呈現（DD-DOC-5）

`DESIGN.md` §9.7「實作現況與未完成項目（截至 2026-11-26，程式基線 `9cc4773`）」含兩張表：

1. **模組與能力的現況**：欄位是「模組或能力」「位置」「狀態（ST-\*）」「說明」。涵蓋第 4.1 節的全部列，以及 Rider Profile 檔、詞彙表檔、正式入口的設定。
2. **未完成、BLOCKED 與 NOT RUN 的項目**：欄位是「項目」「狀態」「缺什麼」「由誰解決」「影響的需求（FR、NFR 編號）」。至少涵蓋：真實 Planner 的呼叫與支出；規則 3 與逐段天氣（氣象署授權碼）；暮光終、加油站資料、路況事件的來源；知識庫與詞彙表；正式的路線解析；歷史 GPX 上傳與 Profile 更新；正式入口的設定；E1 Lite 的正式執行；E2；C3 的氣象署半部；以真實資料在介面上的表現。「由誰解決」寫「專題負責人」或「設計（之後的 Spec）」，不寫治理代號以外的推測時程。

README 的「目前狀態」一節以 3～6 行摘要：示範入口能做什麼、正式入口不能規劃、真實 API／真實資料／E1 Lite／E2 是 NOT RUN 或 BLOCKED，並連到 §9.7。

### 5.5 How to Run（HR-\*）

| ID | 決定 |
| --- | --- |
| HR-1 | **已驗證的環境**：Windows、Git Bash、Python 3.11.2（NV-PY 的文件寫法）。其他作業系統與 Python 版本寫 NOT VERIFIED；`pyproject.toml` 的 `requires-python = ">=3.11"` 不得被寫成 3.13 以後已驗證 |
| HR-2 | **安裝**：在 repo 根目錄建立 `.venv`，以 `.venv/Scripts/python.exe -m pip install …` 安裝。套件的確切寫法由 DOC-4 決定（HOW），條件是：(a) 與 `pyproject.toml` 宣告的依賴與 extras 一致，Streamlit 固定為 1.67.0；(b) 在全新的虛擬環境中照它安裝之後，HR-3～HR-6 全部成功；(c) 不需要的套件不列入（例如測試不需要 `anthropic` 時，它只寫在 §10 的 C3 小節）。沒有修改 `pyproject.toml` |
| HR-3 | **測試**：`.venv/Scripts/python.exe -m pytest -q`，寫明不需要金鑰、不讀任何 GPX、不連網 |
| HR-4 | **契約 CLI**：`PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`（合成的 fixture） |
| HR-5 | **示範入口**：HT-1 的 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py`；寫明它只用合成資料與腳本化的 Planner、全頁標「模擬」、不呼叫任何 API、結果不是實際執行，以及 `.streamlit/config.toml` 使伺服器只聽 `localhost`、不送使用統計 |
| HR-6 | **正式入口**：HT-1 的 `… streamlit run app/main.py`；寫明 v1 按「規劃」只會列出缺少的元件，不能規劃 |
| HR-7 | **UI 原型**：沿用 §10 現有的靜態伺服器指令（只聽 `127.0.0.1`） |
| HR-8 | **可選**：UI-0 Skeleton（`app/ui0_mock_app.py`）與 `experiments/llm_smoke_test/smoke_test.py --self-test`，只有實際跑過才列入 README。Smoke 的 `--self-test` 只在 DOC-4 先讀原始碼確認該模式不連網、不讀 `data/` 與 `.env`，並在移除 `ANTHROPIC_API_KEY` 的環境中執行；任何一項不成立就不執行，移到 HR-9 的小節 |
| HR-9 | **`DESIGN.md` §10「需要授權、本次沒有執行」小節**：`ingest` 讀真實 GPX、E1 Lite 的子命令（C-19-5：`PYTHONPATH=src` 的前提）、C3 的真實 API 測試（會計費，RB-4；金鑰只放在未追蹤的 `.env`，由專題負責人填入，RB-3）。每一項標 NOT RUN 與所需的授權；指令形式由閱讀原始碼（`argparse` 的定義）取得，不執行 `experiments/` 的腳本 |
| HR-10 | **實際執行的證據**（DOC-4 的 worklog）：以 `git clone`（本機路徑，不連網）或 `git worktree add` 在 repo 外的短路徑建立受審 subject 的 checkout，記錄 `core.autocrlf`；在其中建立全新的 `.venv`，照 README 的文字逐一執行；記錄每個指令、exit code、輸出的關鍵行（pytest 的摘要行、契約 CLI 的四行 OK）、`pip` 安裝的套件版本；兩個 Streamlit 入口各啟動一次，以 `http://localhost:<port>/_stcore/health` 確認回應後停止；原型伺服器取得 `index.html` 後停止；結束後移除暫存的 checkout。文件中不寫入暫存路徑或使用者名稱 |

### 5.6 用語與隱私的文字（WD-\*）

| ID | 決定 |
| --- | --- |
| WD-1 | root `CLAUDE.md` 的五條用語規則適用於兩份文件的全文（不只修改的部分）。否定句（例如「不是 P90」「不是官方警特報」「不宣稱比 Google Maps 準」）與 Won't／Scope Reduction 的紀錄可以保留 |
| WD-2 | **隱私**：不寫「只留在本機」「不離開本機」「只在記憶體」「不寫入磁碟」或同義的說法（`decision-20261118-issue12-ui0.md` C-2、C-3 的條件）。描述做法時用 NFR2 的形式：「不進版控」「不送到第三方」「送給語言模型的只有……」。`DESIGN.md` §5 的「私有 GPX 不離開本機」依此改寫（DOC-1），不改變 NFR2 的語義 |
| WD-3 | **輸入保護**：寫成「送出前以樣式比對擋下門牌與座標的常見寫法」，並連到 §12 的限制；不寫「行程描述一定不含私人位置」（R-33-DOC-1） |
| WD-4 | **示範入口**：README 的 Demo 一節與任何畫面說明都寫明示範是合成資料與腳本化的 Planner，不是實際執行，也不是 LLM 的實際表現（A-6）；不新增截圖或其他圖片 |
| WD-5 | **架構圖**：`docs/figures/architecture.png` 是 Proposal 階段的五個 Agent 架構。README 若保留它，必須標明是 Proposal 階段、不代表 MVP，MVP 的架構連到 `DESIGN.md` §3；不得把它寫成目前的系統架構 |
| WD-6 | 兩份文件不出現私有資料、由它導出的位置、真實檔名、住家附近的座標、金鑰的值、使用者名稱或本機的絕對路徑。由私有資料得到的彙總數字，只能逐字引用已在追蹤中的紀錄（例如 W-FREEZE worklog 的 G-REG −3.7%），並寫明它不是 E1 Lite 的結果；不另作新的計算 |

### 5.7 Architecture、Flowchart、Pseudocode 的對照（AF-\*）

| ID | 決定 |
| --- | --- |
| AF-1 | §3 的 Mermaid 架構圖與 §8 的 Algorithm 1 是已接受的設計，**不改**。「與實作一致」以對照表滿足：每一個 ①～⑧ 模組與架構圖的每一個元件、Algorithm 1 的每一行，都對到 code baseline 中實作它的模組與函式（檔案路徑與函式名稱），或標 ST-3／ST-4 與對應的 work item。SPEC-PLN 已裁決第 08 行是分階段實作、「不改變 Algorithm 1 的語義」（`derivation-spec-pln.md` §4 第 1 點）；同類的分階段差異照這個方式標示 |
| AF-2 | 對照中若發現實作與 Algorithm 1 或架構圖的**語義**不同，而且沒有任何紀錄把它定為分階段實作，DOC-2 停止該項並 route 至 Design Authority；不修改 Algorithm 1、架構圖或程式 |
| AF-3 | **Flowchart**：在 §3 新增一個 Mermaid flowchart 小節，內容由 Algorithm 1 直接推得（Input → 表單檢查與送出前的輸入保護 → UNDERSTAND → 追問（Human Interaction）→ 路線解析與路線錯誤（Exception）→ 候選評估 → 規則與狀態 → 評估失敗（Exception）→ 重新規劃（Loop，最多 2 次）→ 不可行報告 → 固定模板、說明與規則 5 → 輸出驗證錯誤（Exception）→ 呈現）。每一個節點標出 Algorithm 1 的行號；Algorithm 1 以外的節點只能是 `DESIGN.md` 已寫定、程式已實作的檢查（例如 §4.1 的送出前檢查），並寫明出處。只用 §3 現有區塊已使用的 Mermaid 語法；實際顯示記為 NOT VERIFIED，除非 DOC-2 能以既有工具檢查 |
| AF-4 | 課程架構圖的 ①～⑩ 與本文件 ①～⑧ 的對照（§3「尚未完成」那一句）：DOC-2 以唯讀方式檢視 `docs/requirement/期未計劃-架構圖建議.png`（本機、未追蹤）寫出對照表；圖不在本機或讀不出編號時，該句維持原文並在 worklog 記 NOT VERIFIED（Bindings 第 2.2 節）。不把圖複製進 repo |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節；所屬 Outcome Contract：OC-1」。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程；**不得以 `ls`、`test`、`find`、`cat` 或類似指令探測任何名為 `data` 或 `.env` 的路徑**，需要核對追蹤狀態時只用 `git ls-files -- 'data/*' '.env'` 的計數；`cd` 或 `git worktree add`／`git clone` 失敗就立即停止。不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY`；**不呼叫任何 LLM API**，不建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client；不執行 `experiments/` 下任何腳本（DOC-4 的 HR-8 例外，條件如該列）。DOC-1～DOC-3 不發出任何對外的網路請求；DOC-4 只允許 HR-10 的 `pip` 連到 PyPI 與 `localhost` 的啟動檢查。搜尋一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。

**不得修改**：`src/`、`app/`、`tests/`、`experiments/`（含 FM-6 的 16 個檔、`experiments/e1_lite/ANALYSIS_PLAN.md`、`experiments/freeze/`）、`pyproject.toml`、`.streamlit/`、`.gitignore`、`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`docs/ui/`、`prototype/`、`docs/spec/`、`docs/cr/`、`docs/ticket/`、`docs/figures/`、`docs/review/`、`docs/handoff/`、`docs/governance/`（該 Ticket 的 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`。不新增圖片、腳本或任何 tooling。可以修改的只有 DD-DOC-1 分配給該 Ticket 的區段與該 Ticket 的 worklog。必須修改其他位置時，停止並 route 至 Design Authority。

**FM-6。** 每張 Ticket 都**不觸及** FM-6 的 16 個檔與分析計畫檔（TI-FRZ-1 的回答：不觸及）。

**共通的充分證據要求。**
- E-1：受審 subject 上 `.venv/Scripts/python.exe -m pytest -q` 的摘要行記在 worklog，全數通過；不新增 xfail／skip。另以限定路徑的 `git grep -n -E "DESIGN\.md|README\.md" -- tests src app` 確認沒有測試讀取這兩份文件的內容，並記錄結果。
- E-2：worklog 逐條列出每一項 AC 的證據與判定。
- E-3：**變更表**：每一處修改的位置（章節與行）、舊內容（摘要）、新內容、依據（DD-DOC-2 的來源：檔案路徑與章節，或 `9cc4773` 的檔案與行）。狀態陳述一律要有依據。
- E-4：**用語掃描**：修改後以限定路徑的 `git grep -n -E` 掃描 `DESIGN.md` 與 `README.md` 全文，詞表至少包含 `P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`；每一筆命中分類為「否定句或 Won't／歷史紀錄（保留）」或「已修正」，列在 worklog。不得有未分類的命中。
- E-5：**範圍**：`git diff --name-only <BASE>..<subject>` 只有 `DESIGN.md`、`README.md`（DOC-4）與該 Ticket 的 worklog；`git diff <BASE>..<subject> -- DESIGN.md` 的每一個 hunk 都落在該 Ticket 的區段；DD-DOC-4 保留的區塊以擷取前後的 SHA-256 比對證明位元相同（至少 Algorithm 1 區塊、§3 Mermaid 架構圖區塊、§13.1～§13.5）。
- E-6：**私有資料與憑證**（H-2、H-1）：新增的文字中沒有 WD-6 所列的任何內容；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0；以 `git diff -U0` 的新增行掃描座標樣式（兩個帶四位以上小數的數字並列）、`C:/Users`、`data/private` 與金鑰樣式（`sk-ant-`），結果記在 worklog。
- E-7：對標示的高風險類別，依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄。
- E-8：沒有 LLM 呼叫、沒有支出；網路只限 §6.0 禁令允許的範圍。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 DOC-1 `DESIGN.md` 的現況同步與實作對應

| 項目 | 內容 |
| --- | --- |
| 範圍 | DD-DOC-1 分配給 DOC-1 的區段：檔首的狀態區塊；§2、§4.1、§4.2、§5、§6、§7 的狀態陳述；§9.1、§9.2、§9.5、§9.6；新增 §9.7（DD-DOC-5）；§9.3、§9.4 節首的指向說明；Change Log 一列 |
| AC | (1) **狀態清單**：worklog 列出 DOC-1 區段中每一處描述實作或執行狀態的句子（至少含「尚未實作」「尚未建立」「尚未選定」「尚未完成」「尚未寫定」「已建立」「Spike」「NOT RUN」「BLOCKED」「仍依 v0.2」「待…確認」的每一次出現），逐一判定保留、更新或刪除並附依據；更新後的每一句符合 ST-\*。(2) **檔首**：新的現況區塊在最前面，寫日期與程式基線 `9cc4773`、已實作的範圍（ST-1）、示範入口與正式入口的差別、BLOCKED／NOT RUN 的摘要並連到 §9.7，沒有任何 AB 或 OC-1 的 PASS；舊的三段依 DD-DOC-4 逐字保留並標為歷史。(3) **§9.1**：表中每一列的位置與 `git ls-files src app experiments tests` 在 `9cc4773` 的結果一致；不存在的目錄（`src/moto_copilot/kb/`、`experiments/e2/`）寫「尚未建立」；包含 `plan/`、`planner/` 的主程式、`app/` 的兩個入口與示範後端、`app/ui0_*`、`contracts/freeze_manifest.py`、`experiments/freeze/`、`experiments/e1_prep/`；「範圍」欄不變；技術選擇與 PD-5 依 `decision-20261120-pd5-model.md` 更新（`claude-sonnet-5-5`），預算的條文不變，只補 C3 的估計花費並寫明是估計、不是帳單。(4) **§9.2**：`app` 列依 DD-APP-3 寫出兩個入口與示範後端的依賴；其他列只在與程式不一致時更新並附依據。(5) **§9.7** 依 DD-DOC-5，涵蓋第 4.1 節的全部列。(6) 第 9 節分配給 DOC-1 的 tracked items 各自有對應的修改與位置（worklog 逐項列出）。(7) WD-2 的 §5 改寫。(8) DD-DOC-4 的保留文字不變（E-5）。(9) E-1～E-8 |
| 排除 | §3、§4.3、§8（DOC-2）；§10、`README.md`（DOC-4）；§11、§12（DOC-3）；`docs/spec/` 的同步（TI-DOC-SPEC-1） |
| 依賴 | 無 |
| AB | AB-12、AB-4、AB-10、AB-13 的部分（第 7 節） |
| 高風險類別 | **H-3**（狀態、執行與檢查結果的陳述；用語：判定 3.3 第 3、4 項）、**H-2**（§5 的隱私說明改寫、私有資料的彙總數字只可引用：判定 3.2） |
| FM-6 | 不觸及 |

### 6.2 DOC-2 Architecture、Flowchart、Pseudocode 與實作的對照

| 項目 | 內容 |
| --- | --- |
| 範圍 | `DESIGN.md` §3 全部（新增「①～⑧ 與實作的對照」表、Flowchart 小節、①～⑩ 的對照，更新 §3 文字中的狀態）、§4.3、§8（新增「Algorithm 1 行號與實作的對照」表，更新排序與候選搜尋測試規格前的狀態句）；Change Log 一列 |
| AC | (1) §3 的 Mermaid 架構圖區塊與 §8 的 Algorithm 1 區塊位元相同（E-5）。(2) **①～⑧ 與元件對照表**：①～⑧ 的每一項與架構圖的每一個元件（PL、VA、T0～T4、PM、D、K、R、OUT）各一列，寫出 `9cc4773` 中實作它的檔案與函式，或 ST-3／ST-4 與 work item；worklog 為每一列附 `檔案:行` 的依據。(3) **Algorithm 1 對照表**：第 01～26 行逐行一列（第 02 行的追問、第 09～15 行可合併成有明確行號範圍的列），寫出實作它的模組與函式、狀態（ST-1、ST-2、ST-3、ST-4），以及分階段實作的說明（至少：第 08 行 W-PLN-ACQ——工具輸出由呼叫者注入；第 01、18、23 行的 LLM 步驟只以腳本化的 transport 測試、產品中真實呼叫 BLOCKED；第 23 行的出處依賴知識庫，尚未實作；第 03 行的正式路線解析 W-PLN-RREQ 未 ready）；worklog 為每一列附 `檔案:行`。(4) **Flowchart** 符合 AF-3：每一個 Algorithm 1 的分支（追問、路線錯誤、評估失敗、重新規劃迴圈、不可行報告、規則 5 的附加與最終檢查、輸出驗證錯誤）都出現，節點標行號；worklog 附「節點 → 行號」的核對表。(5) §8 的測試規格 16 項：狀態句改為現況，worklog 逐項列出涵蓋它的測試（檔案與測試名稱），找不到的記 NOT VERIFIED，不寫成已涵蓋。(6) AF-4 的 ①～⑩ 對照或 NOT VERIFIED。(7) AF-2：發現語義差異時已停止並 route，沒有自行改寫。(8) E-1～E-8 |
| 排除 | 修改 Algorithm 1、架構圖或程式；新增圖片；DOC-1、DOC-3、DOC-4 的區段 |
| 依賴 | DOC-1（§9.1 與 §9.7 的模組狀態） |
| AB | AB-12 的部分（Architecture、Flowchart、行號 Pseudocode 與實作一致） |
| 高風險類別 | **H-3**（每一行、每一個元件的實作狀態陳述；不得把分階段實作或示範寫成已在產品中執行：判定 3.3 第 3、4 項） |
| FM-6 | 不觸及 |

### 6.3 DOC-3 Results 與 Limitations

| 項目 | 內容 |
| --- | --- |
| 範圍 | `DESIGN.md` §11、§12；Change Log 一列 |
| AC | (1) **§11**：E1 Lite 列寫「程式與分析計畫已凍結（`FM-20261120-01`），正式執行 NOT RUN」；E2 列寫「尚未實作，NOT RUN」；E3、E4 列不變；另設「技術檢查（不是 E1 Lite／E2 的結果）」小表：C1、C2、C3（LLM 半部已執行、整體不是 PASS）、C4、C4b、凍結前的 G-REG 與 AQ-1，每列寫結果、日期與紀錄的路徑，數字只能逐字取自紀錄；§11 沒有任何由合成資料、示範入口或測試得到的數字被寫成結果。(2) **§12**：第 9 節分配給 DOC-3 的每一個 tracked item 都有一列（新增或併入既有列），內容與來源 record 一致，worklog 逐項列出「tracked item → §12 的列 → 來源 record 的段落」。(3) 既有列中狀態已改變者依紀錄更新（例如「抵達時間偏樂觀」列的停等寬放現已實作；回歸檢查 G-REG 已在凍結前執行，結果見紀錄）；限制只有在紀錄證明它已不成立時才刪除，並附依據。(4) R-33-DOC-1 的清單不使用「合成路十字口三號」作為誤擋的例子（N-R2-33-01）。(5) R-42-DOC-1 寫明 CL-APP-18 第 1 點只在示範入口、正式入口能規劃之前由 W-APP-CONF 消除，以及回覆追問後鍵盤焦點回到頁首是 Streamlit 的行為。(6) Future Work 一行不改。(7) WD-6：彙總數字只逐字引用。(8) E-1～E-8 |
| 排除 | Conclusion 的 Contributions（W-DOC-FINAL）；E1 Lite、E2 的任何結果；AR-22-5、CL-E1-9 的報告寫法（E1 的結果出現時才適用）；`rule5.py` 的模組說明（R-32-DOC-3 的程式部分） |
| 依賴 | DOC-1（ST-\* 與 §9.7 的位置） |
| AB | AB-12 的部分（Results 只寫真實執行所得、未執行標 NOT RUN；Limitations）、AB-4、AB-10 的部分 |
| 高風險類別 | **H-3**（執行與檢查結果的陳述；規則 5、輸入保護、折返門檻、國道檢查、`ridden_share_pct` 等限制的寫法：判定 3.3 第 3、4 項）、**H-2**（由私有資料得到的數字只能引用；隱私限制的寫法：判定 3.2） |
| FM-6 | 不觸及 |

### 6.4 DOC-4 `README.md` 與 How to Run（實際執行）

| 項目 | 內容 |
| --- | --- |
| 範圍 | `README.md` 全文；`DESIGN.md` §10；Change Log 一列 |
| AC | (1) **README 的組成**：專題介紹（單一 Planner LLM＋確定性工具＋獨立 Validator；個人配速的典型與保守估計，保守估計不是百分位數；降雨機率 ≥70% 是自訂的提醒，不是官方警特報）、目前狀態（第 5.4 節的摘要與 §9.7 的連結）、文件（保留 Proposal 的 PDF、PPTX、影片連結）、Installation、How to Run、Demo（WD-4）、資料與隱私（WD-2、WD-3）、AI 使用。刪除「Proposal 階段，尚未實作」「P50／P90 區間」「和 Google Maps 兩輪車預估時間比較」「多個 Agent 分工」等與現況及已接受的 Scope Reduction 不一致的說法（TI-APP-DOC-1）；架構圖依 WD-5。(2) **§10** 依 HR-1～HR-9：「已驗證的步驟」與「需要授權、本次沒有執行」兩個小節；README 的步驟是 §10 已驗證步驟的子集。(3) **實際執行**（HR-10）：README 中的每一個指令都在全新的 checkout 與全新的 `.venv` 中照文字執行過，worklog 有 HR-10 的全部紀錄；pytest 全數通過；契約 CLI 四項 OK；兩個 Streamlit 入口的 health 回應正常；原型伺服器回應正常。PyPI 連不上時安裝記 BLOCKED，README 不宣稱該步驟已在全新環境驗證，並 route 至 Orchestrator。(4) HR-1 的環境陳述。(5) README 與 §10 的每一個連結與錨點都指向追蹤中的檔案或存在的標題（worklog 逐項列出）。(6) HR-8：可選項目只有在實際跑過時才列入 README。(7) E-1～E-8 |
| 排除 | 修改 `pyproject.toml`、`.streamlit/`、程式或測試；執行需要私有資料、`.env` 或付費 API 的指令；截圖與圖片；root `CLAUDE.md` 的 Commands（Q-ACC-DOC-1） |
| 依賴 | DOC-1、DOC-2、DOC-3（README 摘要它們的結果） |
| AB | AB-12 的部分（Installation、How to Run 實際跑過）、AB-1 的部分（依 README 的指令重現示範流程的步驟）、AB-4、AB-10、AB-13 的部分 |
| 高風險類別 | **H-3**（現況、示範、用語：判定 3.3 第 3、4 項）、**H-2**（隱私說明；文件與 worklog 中沒有真實檔名、本機路徑：判定 3.2 第 4 項）、**H-1**（安裝與執行說明中金鑰的處理只寫「未追蹤的 `.env`、由專題負責人填入」，不寫任何值、不教人印出金鑰；C3 的付費呼叫不執行：判定 3.1） |
| FM-6 | 不觸及 |

建議的執行順序（並行度 1，依賴在前）：DOC-1 → DOC-2 → DOC-3 → DOC-4；SPEC-DOC 的 SIA 在 DOC-4 結案之後。

## 7. 分配到的 acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-12 | **主要部分**：兩份文件依 code baseline `9cc4773` 與既有紀錄的實際狀態更新；Installation、How to Run 在全新環境實際跑過（DOC-4）；Architecture、Flowchart、行號 Pseudocode 與實作的對照（DOC-2）；Results 只寫真實執行所得、未執行者標 NOT RUN（DOC-3）。**不含**：之後的工作（W-PLN-LIVE、W-VAL-R3、G-SRC、G-KB、W-PLN-RREQ、G-ING、W-APP-CONF、G-E2、E1 Lite 與 E2 的正式執行）完成後的再同步、Conclusion 的 Contributions（W-DOC-FINAL）、SPEC-001 的同步（TI-DOC-SPEC-1）。**AB-12 不因本 Spec 記為 PASS**：文件描述的是一個仍有 BLOCKED 項目的狀態，之後的工作會再改變它 |
| AB-4 | 文件部分：兩份文件中典型與保守估計的用語，保守估計不稱為 P90 或百分位數 |
| AB-10 | 文件部分：NFR2 的隱私說明、NFR4 的 UNKNOWN、NFR5 的模擬標示在兩份文件中的陳述 |
| AB-1 | README 中依指令重現示範流程的步驟（AB-1 證據要求的「依 README 的指令」部分）。實際執行 BLOCKED；**不因本 Spec 記為 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance；本 Spec 的 `git ls-files` 私有資料檢查（E-6） |

不分配：AB-2、AB-3、AB-5、AB-6、AB-7、AB-8、AB-9、AB-11（本 Spec 只描述它們的現況，不改變其分配或狀態）。SPEC-DOC 不是 OC-1 最後一份未結 Spec（G-SRC、G-KB、G-ING、W-APP-CONF、G-E2 等仍未 derive），全部 derived Specs 的分配涵蓋核對不在本 Spec 的 SIA。

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SDOC-AC1 | DOC-1～DOC-4 依 orch-default §7 結案 | audit records、worklogs |
| SDOC-AC2 | **現況的真實性**：最終 subject 的兩份文件中，每一句現況陳述都能追到 DD-DOC-2 的來源，用語符合 ST-\*；§9.7 涵蓋第 4.1 節的全部列；沒有任何 AB、OC-1、C3 整體、E1 Lite、E2 或產品的 PASS、完成或已驗證；正式入口不被寫成能規劃 | 四份 worklog 的變更表；SIA 的抽查 |
| SDOC-AC3 | **How to Run 實際跑過**：README 的每一個指令在全新的 checkout 與 `.venv` 中照文字執行成功，紀錄完整（HR-10）；沒有跑過的指令不在 README 的步驟中 | DOC-4 worklog |
| SDOC-AC4 | **對照的完整與正確**：①～⑧、架構圖元件、Algorithm 1 的每一行都有對照；Flowchart 與 Algorithm 1 一致；Algorithm 1 與架構圖區塊位元相同 | DOC-2 worklog；SIA 對程式的抽查 |
| SDOC-AC5 | **用語與隱私**：最終 subject 的兩份文件全文的 E-4 掃描沒有未分類的命中；WD-1～WD-6 成立 | 掃描輸出 |
| SDOC-AC6 | **私有資料與憑證**：E-6 在最終 subject 上成立 | 掃描與 `git ls-files` 的輸出 |
| SDOC-AC7 | **範圍與保留文字**：`9cc4773..<最終 subject>` 只改 `DESIGN.md`、`README.md` 與 records；DD-DOC-4 的保留文字不變；跨 Ticket 的區段沒有互相覆寫；pytest 全數通過 | diff、SHA-256 比對、pytest |
| SDOC-AC8 | **Tracked items**：第 9 節判為「納入」的每一項，在最終 subject 中有對應的位置；「延後」「結束」的項目沒有被寫成已處理 | 四份 worklog；SIA |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

`docs/spec/SPEC-001-plan-schema.md` 與 `SPEC-RESOLUTION-001` 的文字同步（TI-DOC-SPEC-1）；程式中的模組說明（TI-APP-PAGEDOC-1、F-SIA-RTE-02、TI-RTE-26-1、R-32-DOC-3 的 `rule5.py` 部分）；`docs/cr/`、`docs/ticket/` 的狀態；root `CLAUDE.md` 的 Commands（Q-ACC-DOC-1）；Conclusion 的 Contributions 與之後的再同步（W-DOC-FINAL）；E1 Lite、E2 的結果與報告寫法（AR-22-5、CL-E1-9）；E2 題目的輸入保護檢查（TI-PLN-SB6-1 第 7 項，G-E2）；其他作業系統、Python 版本與瀏覽器（NOT VERIFIED）；Mermaid 在 GitHub 上的實際顯示（除非 DOC-2 能驗證）；Final PPT、Final Video、截圖；真實資料、真實 API 與真實路線請求在產品中的表現；GitHub Issues 的狀態。

### 8.3 Implementation readiness

**Implementation-ready（GitHub Issue 建立後）。** 需要 Executor 猜測的事——改哪些區段、現況以什麼為準、狀態用語、哪些文字不能動、BLOCKED 怎麼呈現、How to Run 寫哪些指令與怎麼證明跑過、對照的形式、每一個 tracked item 歸哪一張 Ticket——都已在第 5、6、9 節固定。四張 Ticket 都不需要 API 支出、憑證或 `data/`，也不觸及 FM-6。DOC-4 的安裝驗證需要連到 PyPI；連不上時只有該步驟 BLOCKED（第 4.3 節）。

## 9. Tracked items 的歸屬

「納入」＝本 Spec 的 Ticket 必須處理；「延後」＝不在本 Spec，仍是 tracked item；「結束」＝不需要 G-DOC 再處理。

### 9.1 派工點名的項目

| ID | 來源 | 處置 | 歸屬 |
| --- | --- | --- | --- |
| TI-APP-DOC-1 | `derivation-spec-app.md` §9.2；SPEC-APP phase acceptance §6 | **納入**：README 的改寫與 HT-1～HT-3（DOC-4）；§9.1、§9.2 的 `app` 列（DOC-1）；§12 的 R-33-DOC-1 清單與 R-42-DOC-1（DOC-3） | DOC-4、DOC-1、DOC-3 |
| R-42-DOC-1 | `decision-20261126-issue42-qda.md` §2.1 第 3 點、§2.3 C-3 | **納入**：§12 寫明 CL-APP-18 第 1 點只在示範入口，以及回覆追問後焦點回到頁首 | DOC-3 |
| TI-PLN-DOC-1 | `derivation-spec-pln.md` §9.2；PLN phase acceptance §6 | **`DESIGN.md` 部分納入**：§9.1 的 `planner`（主程式）、`sources`、`plan` 列與 PD-5 的「尚未選定」（DOC-1）；§12 的已知行為——起點加油站、油耗用折線長度、輸入保護的限制、提示沒有以真實 API 驗證（DOC-3）。**SPEC-001 部分延後**（§11.1 的 SB-6 狀態、SB-10、OQ-8、5.4 的道路寫法清單）→ TI-DOC-SPEC-1 | DOC-1、DOC-3；DA |
| TI-PLN-SB6-1 | `derivation-spec-pln.md` §9.2 | **文件部分納入**：7.12 第 5 項的期末報告限制，與 R-33-DOC-1 合併寫在 §12（DOC-3）。介面說明 U-3 的部分已由 SPEC-APP 處理（R-33-DOC-1 介面部分），**結束**。第 7 項 E2 題目的檢查**延後**至 G-E2 | DOC-3；G-E2 |
| R-32-DOC-1 | `decision-20261121-issue32-qda.md` §4.2 | **納入**：§12 與規則 5 的說明寫明規則 5 是樣式比對、涵蓋與不涵蓋的寫法；不寫成「說明中的所有數字都已驗證」 | DOC-3 |
| R-32-DOC-2 | 同上，R-32-DOC-2 列 | **納入**：L1～L7、道路名稱不能安全顯示時不列主要道路、沒有合格名稱的加油站以檢查點代號指名 | DOC-3 |
| R-32-DOC-3 | 同上，R-32-DOC-3 列 | **文件部分納入**（L8、L9，DOC-3）；`rule5.py` 的模組說明**延後**至下一個修改 `rule5.py` 的 Ticket（程式，不屬 G-DOC） | DOC-3；之後的 Ticket |
| R-33-DOC-1 | `decision-20261121-issue33-qda.md`（R-33-DOC-1 列與補充）；CL-PLN-9；N-R2-33-01 | **文件部分納入**：§12 的輸入保護限制完整清單（誤擋與門牌同形的道路寫法；擋不住不寫「號」的門牌、括號或標點插在街道用語與數字之間的門牌、與文字黏連或在括號中的路徑、以地名或敘述透露的位置；檔名與路徑只以 ASCII 的寫法辨識）；不用「合成路十字口三號」當誤擋的例子。介面部分已由 SPEC-APP 處理，**結束** | DOC-3 |
| TI-RTE-DOC-1 | `derivation-spec-rte.md` §9.2；RTE phase acceptance §6 | **`DESIGN.md` 部分納入**：§5「目標路線」第 3 項寫入 FP-2～FP-5、§9.1 的 `routes` 列（DOC-1）；§12 的 FP-5、FP-7 與「曲率分類在路線引擎折線上沒有驗證」（DOC-3）。SPEC-001 部分（7.11 第 10 項、4.12、5.4）**延後** → TI-DOC-SPEC-1。併入的 F-SIA-RTE-02（`routes/__init__.py` 的模組說明）是程式，**延後**至下一個修改 `routes/` 的 work item 或 acceptor 指示的單點修正 | DOC-1、DOC-3；DA |
| TI-RTE-DOC-2 | `decision-20261119-issue26-qda-escalated.md`；RTE phase acceptance §6 | **`DESIGN.md` 部分納入**：§12 的 `ridden_share_pct` 列寫入 CL-RTE-2 的限制（DOC-3）。SPEC-001 7.11 第 10 項與 S42 的加註**延後** → TI-DOC-SPEC-1 | DOC-3；DA |
| TI-APP-PAGEDOC-1 | `decision-20261121-issue41-qda.md` §7；SPEC-APP phase acceptance §6 | **沒有文件部分**：它是 `app/mtc_app/page.py` 的模組說明與追問元件 key 的常數，屬程式。G-DOC 不修改 `app/`，**延後**至下一個獲准修改 `page.py`／`session.py` 的 work item（G-ING、W-APP-CONF） | 之後的 work item；DA |
| TI-PLN-UX-1 | `decision-20261121-issue38-qda.md` §2.2 | **結束**：acceptor 2026-11-26 回覆「Q-ACC-APP-1 維持 U-16」（run 5 record 事件 53）；文件沒有需要改的文字 | — |

### 9.2 其他交給 G-DOC 或 AB-12 的項目

| ID | 來源 | 處置 | 歸屬 |
| --- | --- | --- | --- |
| RV-1、RV-2、RV-5 | first-run derivation §7 | **延後**：改的是 SPEC-001 與 `docs/ticket/` → TI-DOC-SPEC-1 | DA |
| RV-3、RV-4 | first-run §7 | **納入**：§5 契約 2 的 `target_gpx` 雜湊（DD-R1-1：不新增欄位）、契約 3 與 §6.1 的 `category_scheme` 格式（CL-B1-4） | DOC-1 |
| RV-6～RV-14、TI-C14-5、TI-C15-1、TI-C16-2 | c131 §4、c141、qalt1、c151、c161 第 7 節；R1 phase acceptance §7 | **`DESIGN.md` 部分納入**（v0.3 的實作狀態、ID 文字、快照與傳輸層的文字、GPX 分界、「圖磚最後修改日期」不稱為 OSM 擷取日期）；SPEC-001 部分**延後** → TI-DOC-SPEC-1；`FrozenEntry` 的對應屬 G-E2 | DOC-1 |
| C-8-2、C-8-4、C-9-4、C-10-6、C-11-4 | SPEC-B1 各 worklog；B1 phase acceptance | **納入**：§5、§6.1、§9.1 的實作狀態 | DOC-1 |
| `decision-20261118-issue9-qda1.md` 第 4 項 | 同 record 的 AB-12 列 | **納入**：§12 寫出內容去重複尚未實作的殘餘與它的歸屬，不寫成重建流程已能辨識內容重複 | DOC-3 |
| TI-C2R1F3-1 | R1 phase acceptance §7 | **納入**：§12 不宣稱傳輸層完全不受 `SSL_CERT_FILE`／`SSL_CERT_DIR` 影響，`OPENSSL_CONF` 的影響 NOT VERIFIED | DOC-3 |
| NV-PY（R1、E1、RTE、CON、VAL、PLN、APP） | 各 phase acceptance | **納入**，文件寫法由本 Spec 決定（HR-1）：§10 與 README 寫明只在 Windows、Python 3.11.2 驗證；§12 一列 | DOC-4、DOC-3 |
| RV-E1-1～RV-E1-3 | `derivation-spec-e1.md` §11；E1 phase acceptance | **納入**：§6.2「其餘項目尚未寫定」改為分析計畫已寫定並凍結、§9.1 的凍結相關列（DOC-1）；§10 的 E1 指令放在 HR-9 小節（DOC-4） | DOC-1、DOC-4 |
| C-19-5 | `issue-19.md` | **納入**：HR-9 的 E1 指令寫明 `PYTHONPATH=src` | DOC-4 |
| C-R2-22-01 | E1 phase acceptance §9 | **納入**：§12 不宣稱 crash durability（只 fsync 暫存檔，不 fsync 目錄） | DOC-3 |
| E1 凍結準備交給 G-DOC 的三項 | `decision-20261120-e1-freeze-preparation.md`（`landmarks: null`、公開版衍生路段表不進 git、G-REG 與 AQ-1 寫入限制） | **納入**：§6.2「可以由公開資料重現」改為如實的範圍（DOC-1）；§12 寫入 `landmarks: null` 使路線引擎欄位全部未比較，以及 G-REG、AQ-1 的結果，逐字引用 W-FREEZE worklog（DOC-3） | DOC-1、DOC-3 |
| AR-22-5、CL-E1-9（AP-7 的標示） | `decision-20261119-issue22-qda.md`；`-issue20-qda2-escalated.md` | **延後**：只在寫入 E1 的結果時適用；E1 Lite NOT RUN（W-DOC-FINAL） | DA |
| INV-T | VAL phase acceptance §6 | **納入**：§12 不寫成窮舉驗證或「固定模板一律 PASS 已證明」 | DOC-3 |
| SPEC-VAL 的已知行為 | `derivation-spec-val.md` §4.5；VAL phase acceptance §6 | **納入**：起點的加油站、單一平均油耗、折線距離、R2-31-01 在產品路徑上是評估失敗 | DOC-3 |
| #28 C-4、#30 C-4、#31 C-4 | CON、VAL phase acceptance | **結束**：「G-APP、G-DOC 知悉」，文件沒有需要寫的內容 | — |
| #28 C-5、#29 C-7 | CON phase acceptance §6 | **延後**：只在修改 SPEC-001 §4、§5 的表格時適用 → TI-DOC-SPEC-1 | DA |
| TI-RTE-26-1 | `decision-20261120-issue26-qda4.md` | **延後**：`coverage.py` 的模組說明是程式 | 之後的 work item |
| NV-PLN-DOC | PLN phase acceptance §9 | **納入**：由 SDOC-AC2、AC3 處理 | SPEC-DOC |
| C3 的狀態 | C3 worklog 第 8 節 R-4、第 9 節 | **納入**：§9.1、§9.7、§11 如實寫 LLM 半部已執行與整體不是 PASS（A-3） | DOC-1、DOC-3 |
| PD-5 的文件同步 | `decision-20261120-pd5-model.md` §2 | **納入** | DOC-1 |
| §3「①～⑩ 的對照尚未完成」 | `DESIGN.md` §3 | **納入**（AF-4） | DOC-2 |
| A-6（示範不是實際執行） | `derivation-spec-app.md` §9.1 | **納入**（WD-4） | DOC-4 |
| C-2、C-3 的文字條件 | `decision-20261118-issue12-ui0.md` | **納入**（WD-2、WD-6） | 全部 |

## 10. 需要 acceptor 或其他 authority 的事項

| # | 事項 | Authority | 理由 |
| --- | --- | --- | --- |
| A-1 | 建立 DOC-1～DOC-4 的 GitHub Issues | OC-1 §4.1、D-3（Agents；Orchestrator） | 建立前檢查重複；每個 Issue 對應 SPEC-DOC、第 7 節的 AB 與該 Ticket 的 AC |
| **Q-ACC-DOC-1** | root `CLAUDE.md` 的 Commands 一節（**不擋任何 Ticket**） | **acceptor**（RB-5） | `CLAUDE.md` 寫「產品功能實作後，啟動 Streamlit……的指令補在 `DESIGN.md` §10 與 `README.md`，確認長期有效後再補到這裡」；修改它屬 RB-5 |
| A-2 | DOC-4 以 `pip` 連到 PyPI 安裝套件、在 `localhost` 啟動兩個入口（第 4.3 節） | acceptor（**只供知悉**） | AB-12 與 Bindings 第 5 節要求實際跑過；不屬 RB-1～RB-7。acceptor 若不允許連網，DOC-4 的安裝步驟記 BLOCKED |
| A-3 | C3 的狀態轉錄 | acceptor（**只供知悉**） | C3 worklog R-4 寫「狀態轉錄到 CR-01 或 DESIGN 時依 acceptor 指示」；PD-5 record 把文件同步交給 G-DOC，acceptor 以「開 G-DOC run」開始本 run。文件只轉錄已記錄的事實（LLM 半部已執行、整體不是 PASS），不作新的狀態判定；`docs/cr/` 不修改。acceptor 要不同的寫法時以 acceptor 為準 |
| A-4 | README 公開的時機 | acceptor（RB-1，既有） | push 即公開 |
| A-5 | AB-12 在本 Spec 之後仍不是 PASS（W-DOC-FINAL） | acceptor（**只供知悉**） | 之後的工作完成後文件要再同步；Conclusion 的 Contributions 在那時寫 |
| A-6 | 本 record 第 5 節的 DA 決定，特別是 §3 架構圖與 Algorithm 1 不改、以對照表表示實作狀態（AF-1）；README 不放截圖（WD-4） | acceptor（**只供知悉；不需要回覆即生效**） | 要改變屬 SPEC-DOC 的修訂 |
| A-7 | `DESIGN.md` 中標為「待專題負責人確認」而紀錄中找不到確認的事項 | acceptor（既有） | 本 Spec 維持原文，不代為確認（DD-DOC-4） |

**Q-ACC-DOC-1 的原文**：

> G-DOC 完成之後，root `CLAUDE.md` 的 Commands 一節是否要加入示範入口與正式入口的啟動指令（`PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/demo.py` 與 `… app/main.py`）？`CLAUDE.md` 屬 RB-5，SPEC-DOC 不修改它。不回覆時維持現狀。

## 11. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 本 Spec 只把文件的狀態陳述、對照、限制與執行步驟改成依紀錄與程式的實際狀態，屬治理 §5.3 第 2 類。需求文字、Must／Should／Won't、規則定義、算式、Algorithm 1、架構圖、計畫與已接受的規則都不改（DD-DOC-4），所以 OC-1 §7 所說的 Must 範圍與 acceptance boundary 不受影響。
- 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction；README 刪除 P50／P90、Google Maps 比較與多 Agent 的說法，是使文件符合已接受的 Scope Reduction，不是範圍變更。
- acceptor 已確認的文字一字不改；G3、FM-6、程式與測試不改；沒有豁免任何 audit。
- 第 4.3 節允許 DOC-4 連到 PyPI，是 AB-12「實際跑過」的執行方式，不是新的授權類別（A-2 供知悉）。

**Boundary：在 OC-1 boundary 內**（第 4 節）。

**Escalation：沒有。**
- E-DA/D1 不成立。後果實質不同的設計問題有兩個，都能以現有證據裁決：(a) lane——Formal 或 Lightweight：由 Bindings 第 4 節的分類、治理 §3.3 的整體判定與 §3.6-C 裁決（第 3 節）；(b) 文件與實作不同之處應改寫設計還是標示實作狀態：SPEC-PLN 已裁決 Algorithm 1 第 08 行是「分階段實作，不改變 Algorithm 1 的語義」，OC-1 §7 把 `DESIGN.md` 的 Must 範圍與 acceptance boundary 定為契約內容，所以由這兩者裁決為不改設計、以對照表標示（AF-1），真正的語義差異 route 回 DA（AF-2）。
- E-DA/D2 不成立：本 DA 對 G-DOC 沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。
- 會改變 acceptor 保留事項的唯一一點（`CLAUDE.md`）沒有裁決，交 acceptor（Q-ACC-DOC-1）。

## 12. 受影響的 work items 與 evidence

- **新 Tickets**：DOC-1～DOC-4；Issues 待建立（A-1）。
- **已 phase-accepted 的九份 Spec**：程式與測試不變；它們的 tracked items 依第 9 節處置。
- **新的 tracked items**：**TI-DOC-SPEC-1**（SPEC-001 與 `docs/ticket/` 的文字同步：RV-1、RV-2、RV-5、RV-6～RV-14 的 SPEC-001 部分、TI-PLN-DOC-1、TI-RTE-DOC-1、TI-RTE-DOC-2 的 SPEC-001 部分；修改時依 CON phase acceptance 的 #28 C-5、#29 C-7——`tests/test_plan_con1.py` 逐字讀取 SPEC-001，改到已接受的文字時先由 DA 修訂 Spec，並重跑完整 pytest；owner DA，需要時 derive）；**W-DOC-FINAL**（之後的工作完成時的再同步、Conclusion 的 Contributions、E1 Lite 與 E2 的結果與 AR-22-5、CL-E1-9；owner DA，在那些工作之後 derive）。
- **E1 Lite**：`FM-20261120-01` 不受影響（不觸及 FM-6）。
- **OC-1 的分配核對**：本 Spec 加入後，AB-12 有了主要部分的分配；AB-12 的再同步、AB-1 的實際執行、AB-3 的上傳、AB-5、AB-9、AB-11 的 E2 部分仍未分配或 BLOCKED。全部分配的核對仍由同一 OC-1 最後一份未結 Spec 的 SIA 進行；SPEC-DOC 不是最後一份。

## 13. 執行紀錄

讀過：`.claude/agents/gov-design-authority.md` 的 frontmatter；Bindings m7 全文（含第 2.4～2.6、3、4、5、7、8 節）；治理本文 §1.2、§2.1、§2.4、§2.5、§3.1、§3.3～§3.6、§4.1、§4.7、§5.1～§5.4；run record 全文；OC-1 全文；root `CLAUDE.md`；`docs/requirement/requirements_proposal.txt` 第四節後段至第七節；`DESIGN.md` 第 1～560、640～1200 行與全文的狀態詞搜尋；`README.md` 全文；`docs/handoff/HANDOFF-2026-11-26.md` 全文；first-run derivation 第 3～10 節；`derivation-spec-app.md` 第 1～4.4、4.11～13 節；SPEC-APP phase acceptance 第 1～3.1、6、9～12 節；`decision-20261120-pd5-model.md` 全文；`decision-20261120-ui-delta-gate.md` 第 1～2 節；`decision-20261117-high-risk-categories.md` §3.3；`decision-20261121-issue32-qda.md` 的 L1～L9 與 R-32-DOC 列；`decision-20261126-issue42-qda.md` 第 2.1、2.3 節與 R-42 列；`decision-20261121-issue41-qda.md` 的 TI-APP-TEST-1、TI-APP-PAGEDOC-1 列；`derivation-spec-pln.md` 中 W-PLN-ACQ、TI-PLN-DOC-1、TI-PLN-SB6-1 的列；各 decision record 中 G-DOC 與 AB-12 的列（限定在 `docs/governance/records/decisions/` 的搜尋）；C3 worklog 與 W-FREEZE worklog 的狀態列與步驟表；`docs/governance/records/worklog/issue-19.md` 的 C-19-5 列；run 5 record 的事件 52、53；`pyproject.toml`；`.streamlit/config.toml`；`tests/` 中讀取文件的位置（`tests/test_plan_con1.py` 讀 SPEC-001；沒有測試讀 `DESIGN.md`、`README.md` 的內容）。

執行：`git rev-parse HEAD`（`f052f79`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；`git ls-files -- 'data/*' '.env' | wc -l`（0）；`git diff --quiet 873e37a..HEAD -- DESIGN.md README.md docs/spec docs/requirement docs/proposal docs/grill docs/ui prototype`（exit 0）；`git diff --stat 9cc4773..HEAD`（只有 run record）；`git ls-files src app tests experiments`；`git show HEAD:<path> | sha256sum`（OC-1、`DESIGN.md`、`README.md`）；`.venv` 中 `streamlit`、`jsonschema`、`pytest`、`anthropic` 的 `importlib.util.find_spec` 與 Python 版本（3.11.2）；`PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json`（合成 fixture，四項 OK，exit 0）；`ls docs/requirement/ docs/figures/`；限定在 `DESIGN.md`、`README.md`、`docs/`、`tests/` 的搜尋。沒有執行 pytest（本 derivation 沒有修改程式）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改 `README.md`、`DESIGN.md`、程式、測試、`docs/spec/`、run record 或既有 records；沒有派工任何 subagent。只 stage 本 record 並在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-DOC v1 derived — lane Formal（治理 §3.6-C：四個 execution units 與依賴）；在 OC-1 boundary 內；不改變 accepted 語義，不改動需求、設計、acceptor 已確認的文字、G3、FM-6、程式或測試；DOC-1～DOC-4 implementation-ready（Issue 建立後），文件只寫依 code baseline `9cc4773` 與紀錄的實際狀態，示範入口標示模擬、正式入口不能規劃、真實 API／真實資料／E1 Lite／E2 為 NOT RUN 或 BLOCKED；How to Run 在全新環境實際跑過；AB-12 不因本 Spec 記為 PASS；Q-ACC-DOC-1 交 acceptor（不擋執行）；SPEC-001 的同步與程式中的說明延後；沒有 escalation。

## 14. Clarifications（2026-11-26）

以下是 SPEC-DOC v1 的 clarifications（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 依 Issue #43（DOC-1）R1 的 routing signals RS43-01、RS43-02 與 Executor 的 C-6 寫定；完整的裁決與 R-43-1、R-43-ORCH-1、R-43-DOC2-1～2、R-43-DOC3-1～2、R-43-DOC4-1～3、R-43-SIA-1、TI-DOC-CODE-1 在 `docs/governance/records/decisions/decision-20261126-issue43-qda.md`。DOC-2～DOC-4 的派工 pack 必須附上對應的 R-43-\*。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-DOC-1 | DD-DOC-1、DD-DOC-4、§9.2 的 RV-6；DOC-1、DOC-2、DOC-3、SIA | DD-DOC-1 分配給 DOC-1 的「§9.3、§9.4 節首的指向說明」，連同該說明把整節標為某一日期的計畫與狀態，即滿足 §9.2 歸給 DOC-1 的 tracked items 中點名 §9.3、§9.4 的部分（RV-6 的 §9.3 部分）。§9.3、§9.4 內的日期性狀態句（例如「驗證程式仍依 v0.2 檢查」）不改；節首的標示存在且未被刪改時，SIA 與之後的 audit 不得把它們當作現況陳述。現況以 §9.7 為準 |
| CL-DOC-2 | §6.0 E-4、SDOC-AC5；DOC-1～DOC-4、SIA | E-4 的分類增加第三類「其他 Ticket 的區段（交 DOC-n）」：命中位在執行中的 Ticket 沒有被分配的區段時，該 Ticket 不得修改它，只記錄位置、詞與負責的 Ticket，並寫明「未修正」；它是已分類的命中，不是「已修正」。「不得有未分類的命中」對每一張 Ticket 都適用；兩份文件全文沒有正面的違規說法，只在最終 subject 上要求（DOC-4 的 E-4 與 SDOC-AC5）。DOC-4 的 E-4 不得有第三類的命中 |
| CL-DOC-3 | §5.2 ST-1；DOC-1～DOC-4 | 同一句中一個「（以合成資料測試）」緊接在明確列舉的能力清單之後，範圍適用於清單中的每一項，符合 ST-1。條件：清單中的每一項都屬 ST-1 的適用範圍，同一句或緊接的句子沒有使括號的範圍變得模糊的插入語 |

新 tracked：**TI-DOC-CODE-1**（程式中過時的模組說明與註解的彙整，含 `src/moto_copilot/__init__.py` 第 3 行；owner DA；不屬 SPEC-DOC，見 `decision-20261126-issue43-qda.md` 第 3 節）。

**Clarifications（2026-11-26，續）。** 由 Design Authority 依 Issue #44（DOC-2）R1 的 routing signals RS44-01、RS44-02 與 C-4 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-44-1、R-44-ORCH-1、R-44-DOC3-1～4、R-44-DOC4-1、R-44-SIA-1 在 `docs/governance/records/decisions/decision-20261126-issue44-qda.md`。DOC-3、DOC-4 的派工 pack 必須附上對應的 R-44-\*。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-DOC-4 | DD-DOC-1、DD-DOC-4、§6.3；DOC-3、SIA | **DOC-3 的範圍增加兩處**（DD-DOC-1 對這兩處改為分配給 DOC-3）：(1) §4.2「規則 2 的油量檢查」第 1 項：在「沒有提供時 Planner 追問」之後緊接插入括號的現況註記——依 SPEC-001 4.2 與 SPEC-PLN 的 FM-2，缺出發油量時由表單的檢查擋下，不經 Planner 追問；必填、不進入規劃、不以滿油代替的前提不變——並引用來源。原句逐字保留，第 2～7 項與 PASS／FAIL／UNKNOWN 的條件不改；這是 DD-DOC-4 對第 1 項唯一允許的修改。(2) §4.3 表的 Plan 列「本專題（MVP）」欄改寫為與 Algorithm 1 一致：Planner 規劃工具呼叫（第 08 行）；候選出發時間由主程式依第 05 行以固定規則產生。§4.3 的其他列與現況說明不改。DOC-3 的 AC 增加 R-44-DOC3-1～4。其他同類的不一致不在此例外內，發現時停止並 route 至 Design Authority |
| CL-DOC-5 | §6.2 DOC-2 AC(2)；SIA | 架構圖中與 ①～⑧ 某一模組是同一個節點的元件（`D`＝④、`K`＝⑥、`R`＝⑦、`OUT`＝⑧），可以與該模組共用一列，條件是兩個識別都出現在該列、該列寫出實作狀態與依據。這滿足 AC(2) 的「各一列」 |

**Clarification（2026-11-27）。** 由 Design Authority 依 Issue #45（DOC-3）R1 的 routing signals RS45-01、RS45-02 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-45-1、R-45-ORCH-1、R-45-DOC4-1～5、R-45-SIA-1、W-TGPX-TURN 在 `docs/governance/records/decisions/decision-20261127-issue45-qda.md`。DOC-4 的派工 pack 必須附上 R-45-DOC4-\*。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-DOC-6 | DD-DOC-1、DD-DOC-4、§6.4、§9.1 的 R-32-DOC-1／R-32-DOC-2；DOC-4、SIA | **DOC-4 的範圍增加四處**（DD-DOC-1 對這四處改為分配給 DOC-4）：(1) §4.2 規則 5 列 PASS 條件的原句之後、同一個儲存格內的括號現況註記——程式以樣式比對實作這條定義，涵蓋 ASCII 數字、列出的單位與道路寫法，不檢查不加單位的中文數字與以文字寫出的數；PASS 不表示說明中的所有數字都已驗證；其他界線見 §12。(2) §4.1「折返位置以距起點的公里數輸入，先由 CLI 支援」與 (3) §5「折返位置先由 CLI 指定」之後的括號現況註記——尚未實作，沒有規劃用的 CLI，`PlanForm` 有欄位而介面 v1 傳入 `None`。(4) §9.7 第二表新增一列（目標 GPX 的折返位置輸入，尚未實作，W-TGPX-TURN）。三處原句逐字保留，§9.7 既有各列不改；DD-DOC-4 對它們只允許這些修改。DOC-4 的 AC 增加 R-45-DOC4-1～5。§9.1 中 R-32-DOC-1、R-32-DOC-2 的歸屬改為「§12：DOC-3；§4.2 的規則 5 說明：DOC-4」。其他同類的不一致不在此例外內，發現時停止並 route 至 Design Authority |

新 tracked：**W-TGPX-TURN**（B2「折返位置先由 CLI 支援」的規劃入口，尚未實作；owner DA；不屬 SPEC-DOC，見 `decision-20261127-issue45-qda.md` 第 3 節）。

**Clarification（2026-11-27，續）。** 由 Design Authority 依 Issue #46（DOC-4）R1 的 routing signal RS46-01 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決與 R-46-1、R-46-SIA-1、NV-DOC-EXT 在 `docs/governance/records/decisions/decision-20261127-issue46-qda.md`（該 record 第 3 節的 CL-DOC-7 原文；本列是轉錄，內容不變）。上文沒有改動；與本節衝突時以本節為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-DOC-7 | §6.4 DOC-4 AC(5)、AC(1)、§4.3、§6.0；DOC-4、SIA | AC(5) 的「每一個連結與錨點都指向追蹤中的檔案或存在的標題」只適用於 repo 內的相對連結與錨點。外部 URL（`http://`、`https://`，不含 How to Run 指令中的 `localhost`／`127.0.0.1`，後者由 HR-10 核對）以下列方式滿足 AC(5)：與 BASE 逐字相同或為 AC(1) 所要求保留者；沒有新增外部 URL；可用性記為 NOT VERIFIED。SPEC-DOC 的任何 Ticket 與 SIA 都不得為核對外部 URL 發出網路請求。之後的 work item 若要新增外部連結，須在它自己的 derivation 中定出證據要求 |

新 tracked：**NV-DOC-EXT**（`README.md` 兩個外部連結的可用性與內容 NOT VERIFIED；acceptor 只供知悉，不擋任何工作；見 `decision-20261127-issue46-qda.md` 第 5 節）。

## 15. SPEC-DOC v2：W-DOC-FINAL 第一部分（2026-11-28）

由 Design Authority 依 Run 7 的派工（HEAD `d040f5c`；PR #71 open，合併保留給 acceptor）derive。**SPEC-DOC v2＝v1＋本節**；v1 的條文（特別是 DD-DOC-1～DD-DOC-5、HR-\*、§5.3 的保留文字、§6.0 的共通規則）與 §14 的 CL-DOC-1～7 照用，與本節衝突時以本節為準。v1 已 phase-accepted（`decision-20261127-spec-doc-phase-acceptance.md`）；`DESIGN.md`、`README.md` 從那時起是基線，只經本節的 Tickets 與 audit 修改。

### 15.1 範圍、lane 與分期

- **目的**：把 SPEC-DOC v1 之後（程式基線 `9cc4773` 之後）已經存在、而且**不依賴 E2 結果**的內容寫進兩份必繳文件：E1 Lite 的正式結果、SPEC-SRC、SPEC-WX、SPEC-E2 的程式與它們的現況、新的限制、acceptor 的決定。
- **Lane：Formal**（三張 Tickets，`DESIGN.md` 的區段分配給不同的 Ticket 才能並行；與 v1 相同的做法）。
- **分期**：第一部分（本節，DOC-5～DOC-7）現在；**第二部分**（DOC-8，第二階段與正式 E2 之後）加入 E2 的結果與與它相關的限制、README 的結果摘要，然後才做 SPEC-DOC v2 的 SIA 與 phase acceptance（AB-12 在那之後才可能判定）。第一部分的 Tickets 各自經 independent audit 結案，SIA 只做一次（第二部分之後），範圍包含 DOC-5～DOC-8。
- **現況的依據**（DD-DOC-2 的改讀）：程式基線改為**DOC-5～DOC-7 派工時的 HEAD**（派工內容寫明 commit）；依據的紀錄加上 Run 7 的 run record §8.1、SPEC-E2、SPEC-SRC、SPEC-WX 的 phase acceptance、`decision-20261127-acceptor-authorizations.md`（D-1～D-26）、W-E1-RUN 的 worklog 與 audit（`20261128-e1-run-c1-r1.md`）。
- **不在本節**：任何 E2 的數字或結論（只寫「NOT RUN」或「尚未執行」，不寫合成的結果）；任何需要私有資料的內容（E1 的公開結果表除外，D-11 已授權它們進 git）；`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`docs/ui/`、`prototype/`（G3 Frozen Baseline）、`docs/spec/`、`docs/cr/` 都不修改。

### 15.2 共通規則（DOC-5～DOC-7 的 Issue 內文都必須含本節與 §6.0 的全文）

- 只修改 `DESIGN.md`、`README.md` 中該 Ticket 分配到的區段（§15.3），以及該 Ticket 的 worklog。
- **保留的文字照 §5.3（DD-DOC-4）**：Algorithm 1 的程式碼區塊與 §3 的 Mermaid 區塊位元相同；§1、§2 的需求文字、§4.2 的規則定義、§6.1 的定義與算式、§6.2、§6.3 的設計與驗收標準、§9.3、§9.4 的計畫內容、§13.1～§13.5 都不改；只更新狀態陳述或在句後**新增**引用紀錄的句子。acceptor 的決定改變了這些段落所描述的計畫（例如 D-6：E2 不出真實行程題；D-7：兩階段的凍結；D-9）時，不改寫原句，而在該處加一句「依 <決定>（<紀錄路徑>），……」。
- **用語**（違反任一條就是 audit 的 blocking finding）：`ETA_safe`（保守估計）不稱為 P90 或任何百分位數，也沒有涵蓋保證；不宣稱個人配速比 Google Maps 或一般導航準確，路線引擎的時間不代表 Google Maps；降雨機率 ≥70% 的規則不稱為官方警特報；折返判斷、對應鄉鎮的參數、熟悉度的門檻等啟發式規則不描述為已驗證；隱私說明不宣稱檔案只留在使用者的電腦上；技術檢查、Spike、合成資料的結果不寫成 E1 Lite 或 E2 的結果；設計寫定的功能不等於已完成，現況與預期分開寫。
- **E1 Lite 的數字**：只取自 `experiments/e1_lite/results/{pace_only,final}/e1-results.{json,md}`（已追蹤的檔），逐字或逐數引用並寫出檔案路徑；不另外計算、不四捨五入成不同的位數、不合併表格成新的指標；小於 3 趟的格只列趟數（AP-9）；配速行程的數字是開發的數字、保留行程的結果是描述性的（結果檔的 Notes），兩者分開寫；H1 的判定只照結果檔與 `E1-AP-v1` 的寫法，不加入結果檔沒有的結論。
- **How to Run**：列為「已驗證的步驟」的每一個指令，Ticket 都要在派工時的 HEAD 上實際執行並在 worklog 記錄輸出摘要與 exit code（HR-\*）；需要金鑰、私有資料、付費或網路的指令放在「需要授權、本次沒有執行」，不寫成已驗證。
- **隱私**：文件不含任何座標、行程代號、私有路徑以外的私有內容（私有路徑也只在已有的紀錄中出現時引用，不新增）、騎乘日期時間；E2 的路線只寫公開地標的名稱（D-23）。
- 不新增圖片、腳本或 tooling；不修改程式、測試或 `docs/governance/`（該 Ticket 的 worklog 除外）。
- 完整 pytest 不需要（只改文件），但 worklog 記錄 `git diff --name-only` 只含分配到的檔。

### 15.3 Tickets

**DOC-5 Results 與 Limitations（E1 Lite 的結果、新的限制）**

| 項目 | 內容 |
| --- | --- |
| 區段 | `DESIGN.md` §11、§12；§13 Change Log 表尾一列 |
| 範圍 | (1) **§11**：E1 Lite 列改為「已正式執行」並加入結果的摘要（§15.2 的規則）：配速行程的 leave-one-trip-out（開發的數字）與保留行程（描述性）的主要表格（各層的 MAE、MAPE、平均帶符號誤差、樂觀的趟數、比較與不比較的趟數與原因），H1 的判定（照結果檔），路線引擎欄只涵蓋公開地標之間的路段、不是整趟的比較；引用兩個結果檔與 W-E1-RUN 的 worklog 與 audit。E2 列維持「NOT RUN」，加一句「E2 的程式已凍結（第一階段，`decision-20261128-spec-e2-phase-acceptance.md`），題庫與資料在第二階段凍結之後才執行」；不寫任何 E2 的數字。技術檢查的表不改。(2) **§12** 新增的列：TI-SRC-HORIZON（規則 3 只能在預報有值的期間內判定，一次觀測約為取得之後 4 天，之後是 UNKNOWN；不寫成一週）；TI-S2-ROUTE-WORDING（路線長度是路線目錄的累計長度，與路線服務的距離不同；`map_data_date` 是路線服務回報的圖資檔日期，不是 OpenStreetMap 資料的日期）；SPEC-WX 的對應參數（補點 100 m、最近鄉鎮 200 m、邊界 1 m）是本專題自訂、沒有驗證的值；鄉鎮代號與氣象署的對應只在南投縣核對；模擬天氣情境的一般說明（CL-S2-10 的揭露原則：模擬的資料以氣象署的格式產生、標示為模擬、不是氣象署的預報；E2 的實際題數在第二部分寫）；E1 Lite 結果檔 Notes 中的限制（小格、啟發式的熟悉度門檻、開發的數字不是事前的預測）。既有的列不刪改，只更新狀態 |
| AC | (1) §11 的每個數字都能在兩個結果檔中逐字找到（worklog 列出對照表：文件的位置 → 結果檔的行）。(2) §15.2 的用語全部成立（worklog 列出每一條的核對）。(3) §11 沒有任何 E2 的數字。(4) §12 的新列各有依據（紀錄路徑）。(5) `git diff` 只含 §11、§12 與 Change Log 的一列 |
| 依賴 | 無 |
| 高風險類別 | H-3（實驗與宣稱的誠信）、H-2（私有資料：只用公開的結果表） |

**DOC-6 現況、實作對應、How to Run 與 README**

| 項目 | 內容 |
| --- | --- |
| 區段 | `DESIGN.md`：檔首的現況區塊（新的現況放在既有現況區塊之前，既有的區塊依 §5.3 的做法標為歷史）、§2、§4.1、§4.2、§5、§6、§7 的狀態陳述、§9.1、§9.2、§9.5、§9.6、§9.7、§10；`README.md` 全文；§13 Change Log 表尾一列 |
| 範圍 | (1) **§9.7** 以派工時的 HEAD 重寫兩張表（DD-DOC-5 的格式）：新增的模組（`sources` 的 `cwa`、`forecast`、`dusk`、`stations`、`road_events`；`routes.towns`、`routes.boundary_import`；`planner.weather`、`planner.rule3_provider`；`experiments/e2/` 的程式；`experiments/e2_data/` 的資料工具；`experiments/cwa_probe/`）與它們的狀態（以合成資料測試；真實資料只在哪些 work item 用過）；未完成、BLOCKED 與 NOT RUN 的項目（E2 的第二階段與正式執行、Pilot、產品中預報與暮光終的即時取得、介面的天氣顯示、知識庫、正式入口的規劃等），每列寫缺什麼與由誰解決。(2) **§9.1、§9.2**：新模組的對應與依賴（不改「範圍」欄）。(3) **檔首與各節的狀態陳述**：規則 3 的產品判定與逐段天氣由「BLOCKED」改為「已實作（以合成資料測試）；真實預報只在探測與 E2 的資料工作中使用」；氣象署的探測已執行（W-SRC-PROBE、W-SRC-PROBE-2）；加油站快照已轉換並進 git；E1 Lite 已正式執行（結果見 §11）；E2 的程式已凍結、資料進行中；acceptor 的決定（D-6、D-7、D-9、D-23～D-25 等）依 §15.2 的做法加句。(4) **§10 How to Run**：已驗證的步驟（至少：建立環境、`pytest`、示範入口；其他依 HR-\*）與需要授權的步驟（氣象署的探測需要授權碼；E1 Lite 需要私有資料；E2 需要凍結的資料與 API 額度）；每一個「已驗證」的指令都實際執行。(5) **`README.md`**：「目前狀態」的摘要、How to Run 的同步、資料來源與出處（加油站資料、鄉鎮界線、氣象署開放資料的授權與 attribution，取自快照的 `source` 與 CL-WX-3）；不寫任何 E2 的結果 |
| AC | (1) §9.7 的每一列都有依據（worklog 的變更表，DD-DOC-3）；沒有任何未實作或沒有驗收證據的項目被寫成完成。(2) §15.2 的用語全部成立。(3) How to Run 的每一個「已驗證」指令都有執行紀錄（指令、exit code、輸出摘要）。(4) 出處與授權的文字與快照的 `source` 一致。(5) §5.3 的保留文字位元相同（以 `git diff` 與區塊的雜湊核對）。(6) `git diff` 只含分配到的區段 |
| 依賴 | 無（與 DOC-5、DOC-7 的區段不重疊） |
| 高風險類別 | H-3、H-2 |

**DOC-7 Architecture、Flowchart、Pseudocode 與實作的對照**

| 項目 | 內容 |
| --- | --- |
| 區段 | `DESIGN.md` §3（Mermaid 區塊以外的文字）、§4.3、§8（Algorithm 1 程式碼區塊以外：逐行對照的表與說明）；§13 Change Log 表尾一列 |
| 範圍 | 依派工時的 HEAD 更新 Algorithm 1 逐行對照表的「實作」與「狀態」欄（例如第 08 行 PLANNER_ACQUIRE 的工具已存在、由呼叫者注入、即時取得仍未實作；規則 3 已由 `planner.rule3_provider` 實作）；§3 的文字說明新模組在架構中的位置；§4.3 對應課程框架的狀態。Mermaid 區塊與 Algorithm 1 區塊位元相同；兩者與實作不一致的地方寫在說明中（「圖中的 X 目前由 Y 實作」），不修改圖 |
| AC | (1) 逐行對照表的每一列都有依據（程式的位置或紀錄）。(2) 兩個保留區塊位元相同。(3) §15.2 的用語成立。(4) `git diff` 只含分配到的區段 |
| 依賴 | 無 |
| 高風險類別 | H-3 |

**Change Log**：每張 Ticket 在表尾加**一列**，只寫該 Ticket 的變更（DD-DOC-1）。不為 Run 2～7 補寫逐 run 的歷史列：Change Log 記錄的是本文件的變更，各 run 的實作現況由 §9.7 呈現；acceptor 改變設計的決定由 DOC-6 在相關段落加句並在它的那一列列出（D-編號與紀錄路徑）。

### 15.4 第二部分（之後 derive；第二階段與正式 E2 之後）

**DOC-8**：§11 的 E2 結果（只取自正式 E2 的結果檔與 W-E2-RUN 的 worklog 與 audit）、§12 的 E2 限制（模擬題的實際題數與揭露、Oracle 的限制 OR-9、AP2-\* 的揭露、RT-D1、知識庫是否存在）、`README.md` 的結果摘要與 Demo、§9.7 的最後同步；然後 SPEC-DOC v2 的 SIA（DOC-5～DOC-8）與 phase acceptance；AB-12 的判定在那之後。

### 15.5 時程（相對於第二階段，約 12/9～12/11）

| 日期 | Slot A | Slot B |
| --- | --- | --- |
| 11/29 | DOC-5 | DOC-6 |
| 11/30 | DOC-5（R1） | DOC-6（R1）；W-E2-WX 依 CL-SRC-30 的時刻開始 |
| 12/1～12/2 | DOC-7 與它的 R1（E2 的資料工作空出的 slot） | — |
| 12/9～12/11 | 第二階段 | — |
| 12/12～12/15 | DOC-8（正式 E2 之後）、SPEC-DOC v2 的 SIA 與 phase acceptance | — |

M5（12/13～12/20）的報告、簡報與影片依賴第二部分；第一部分不阻擋第二階段。

### 15.6 給 acceptor 的問題

**沒有。** E1 Lite 的公開結果表進 git 已由 D-11、D-16 授權，`DESIGN.md` 引用的是同一份公開內容；PR #71 的合併與任何 push 屬 RB-1，照常由 acceptor 自己決定，不在本節提問。

### 15.7 是否改變 accepted 語義；escalation

不改變：SPEC-DOC v1 的規則照用，§15.2 只是把它們延伸到新的內容；保留的文字不改，acceptor 的決定以加句呈現。**Escalation：沒有。**

Decision: SPEC-DOC v2 第一部分 derived——Formal，DOC-5（§11 E1 Lite 結果與 §12 新的限制）、DOC-6（現況、§9.1／§9.2／§9.7、§10、README、狀態陳述）、DOC-7（§3、§4.3、§8 的對照，保留區塊不變）；區段不重疊可以並行；E2 的結果與 SIA、phase acceptance 在第二部分（DOC-8）；沒有給 acceptor 的問題；不改變 accepted 語義；沒有 escalation。

## 16. SPEC-DOC v2 第二部分：DOC-8（2026-12-03）

由 Design Authority 依 §15.4 derive（Run 7 事件 307；W-E2-RUN 完成：`experiments/e2/results/report-E2FM-20261129-01.json` 與 `.md`，`9505224`；worklog `20261203-e2-run.md`，`3dc5573`；Pilot 通過，`c969d05`）。§15.2 的共通規則照用。

### 16.1 W-E2-RUN 的 C-1：報告程式沒有輸出的項目

凍結的報告程式（EM-10）不輸出 `derivation-e2-run.md` 第 3 節要求的三個分開的計數與三項揭露；**已 commit 的報告照原樣有效**（它是凍結程式的輸出，不修改）。補充的方式：

- **W-E2-RUN 加一個補充說明檔** `experiments/e2/results/notes-E2FM-20261129-01.md`（由 W-E2-RUN 的 Executor 寫，本機 commit）：檔首寫明「本檔是報告程式之外的補充，數字取自 worklog `20261203-e2-run.md` 第 4.5 節的唯讀計數」；內容：(1) `product_outcome`、`route_name_differs_answers`、`a3_not_in_gazetteer` 的計數（都是 0）與計算的方法；(2) 三項揭露，文字取自各自的紀錄：路線長度與圖資日期的說法（`derivation-e2-stage2-data.md` CL-S2-6）、沒有暮光終不可用與營業時間不明的題（`decision-20261129-e2d3-sim-dusk-qda.md` 第 2 節）、E2 只用單一縣市的路線與跨縣市路線的規則 3 是 UNKNOWN（`decision-20261129-e2d4-qda.md` 第 3 節，TI-SRC-MULTICOUNTY）；(3) 取得路線時請求頻率超過公開伺服器條件的事實（`decision-20261128-doc-lic-qda.md` C-1）。不加入報告沒有的數字或結論。
- 進行中的 W-E2-RUN 的 audit 把這個檔納入範圍（文字與來源紀錄、worklog 的計數一致）；audit 已結案時，由 DOC-8 的 R1 核對。
- DOC-8 引用報告與這個補充檔，不另外計算。

### 16.2 DOC-8

| 項目 | 內容 |
| --- | --- |
| 前提 | W-E2-RUN 的 audit 結案為 PASS（含 §16.1 的補充檔）；W-DOC-LIC 與 W-DOC-LIC-2 的 audit 結案 |
| 區段 | `DESIGN.md`：檔首的現況區塊、§6.3 的狀態陳述、§9.7、§11、§12、§13 Change Log 表尾一列；`README.md` 全文（DOC-8 是第二部分唯一的 Ticket，所以區段不需要再分配） |
| 範圍 | (1) **§11 的 E2**：數字只取自報告與 §16.1 的補充檔，逐字或逐數引用並寫出檔案路徑：三組在真實預報題（N＝13）與全部題（N＝15）的分類，H2 的判讀照報告的原句（「不支持 H2」），完成的題數（15／15，驗收標準 2 的「至少 12 題」照實寫成達成），支出的估計（估計，不是帳單）。模擬題（Q11、Q12）分開寫（CL-S2-10 (6)）；Pilot 是「不是 E2 的結果」，只寫它通過了執行前的條件。不寫報告沒有的推論。(2) **§12 的 E2 限制**：OR-9（Oracle 獨立的只有程式碼，共用的輸入）；AP2-\* 的揭露（報告中的）；RT-D1；知識庫不存在時的揭露（CL-E2-17 的條件）；模擬題的實際題數與它們的揭露；沒有暮光終不可用與營業時間不明的題；TI-SRC-MULTICOUNTY；所有真實預報題在同一天（2026-12-01）而且那一天的預報都是 0–39，所以規則 3 的 FAIL 與 UNKNOWN 只出現在模擬題；Valhalla 的請求頻率與通用 User-Agent 的揭露（`decision-20261128-doc-lic-qda.md` C-1、C-3）；氣象署每個金鑰的請求上限 NOT VERIFIED（`decision-20261128-doc-lic2-qda.md` 第 3 項）。(3) **出處**：`README.md` 與 `DESIGN.md` 的資料來源依 W-DOC-LIC、W-DOC-LIC-2 的寫法（OpenStreetMap 與其貢獻者、ODbL 與 copyright 頁、FOSSGIS 的 fixthemap；氣象署附件的三項聲明；加油站與鄉鎮界線的 `source`），並寫明 OSMF 的 Attribution Guidelines 頁沒有取得；指向 `experiments/cwa_probe/results/ATTRIBUTION.md` 與 `experiments/e2/bank/ATTRIBUTION.md`。(4) **介面的說明**（`decision-20261128-ti-src-horizon-ui-owner.md` 第 2 節第 3 項）：寫明介面目前不顯示逐段的降雨機率，規則 3 可判定期間的限制見 §12。(5) **§9.7 的最後同步**：E2 的第二階段凍結、Pilot、正式執行的現況；修正 R1-73-01（§9.7 前言提到的欄名與表的欄不一致）與 R1-73-02（§9.2 的依賴表漏列 `experiments/e2_data/build_data.py` 匯入 `runner`、`experiments/pln_live/live_check.py` 匯入 `mtc_demo`）——後者在 §9.2，DOC-8 為此可以修改 §9.2 的這兩列。(6) **README**：結果的摘要（E1 Lite 與 E2，各指向 §11）、目前狀態、How to Run 中 E2 的執行（需要金鑰與支出授權，列在「需要授權」）、出處 |
| AC | (1) §11 的每個 E2 數字都能在報告或補充檔中逐字找到（worklog 列對照表）。(2) §15.2 的用語全部成立；另加：H2 的判讀只照報告的原句，不寫成「證明」或「否定」以外的推論；Pilot 不寫成結果。(3) §12 的每一列都有依據。(4) 出處的文字與 W-DOC-LIC 的紀錄一致。(5) 保留的文字位元相同。(6) `git diff` 只含分配到的區段 |
| 高風險類別 | H-3、H-2 |
| 之後 | SPEC-DOC v2 的 SIA（DOC-5～DOC-8；agy 或 Claude 的 Reviewer path）與 DA 的 phase acceptance；AB-12 在那之後判定 |

**Issue**：DOC-8 照第一部分的做法建立 GitHub Issue（D-3：在已接受的契約內），內文＝§6.0、§15.2 的全文＋本節的表＋引用行。**給 acceptor 的問題：沒有**（E2 的結果表沒有私有資料；push 與 PR 的合併屬 RB-1）。

Decision: W-E2-RUN 的 C-1——報告照原樣有效，三個計數與揭露以補充說明檔 `experiments/e2/results/notes-E2FM-20261129-01.md` 補上（納入 W-E2-RUN 的 audit）；DOC-8 derived（§11 的 E2 結果、§12 的 E2 限制、出處、介面的說明、§9.7 的最後同步含 R1-73-01／02、README），在 W-E2-RUN 與 W-DOC-LIC 的 audits 結案之後；Issue 依 D-3；沒有問題；沒有 escalation。

**Clarification（2026-12-03）。** 由 Design Authority 依 W-E2-RUN 的 audit（`docs/governance/records/audit/20261203-e2-run-c1-r1.md`，PASS）的 F-1（Low）寫定。事實：凍結的報告程式的固定句 S-2（AP2-6）說模擬題是「刻意設計成方案 A 與方案 B 結果不同」，但 Q11 在兩個方案下都是 FAIL，模擬預報那一列的敏感度是 0／0；`DESIGN.md` §6.3（第 899 行的段落）寫「模擬預報那一列的『額外的規則 3 FAIL』必然至少是 1」。數字正確，H2 不受影響。Clarification（治理 §5.3 type 2），不改變 accepted 語義。

| ID | 內容 |
| --- | --- |
| CL-DOC-8 | **(1) `DESIGN.md` §6.3 的那一句是 DD-DOC-4 保留的設計文字**（§6.3 的設計與驗收標準不改），所以 **不改寫**；DOC-8 在該段落的句尾之後**加一句**：「依正式 E2 的結果（`experiments/e2/results/report-E2FM-20261129-01.md`；`docs/governance/records/audit/20261203-e2-run-c1-r1.md` F-1），模擬預報題中沒有一題的方案 A 與方案 B 結果不同（Q11 在兩個方案下都是 FAIL），模擬預報那一列是 0／0；上一句『必然至少是 1』是設計時的預期，與凍結的題目不符。」原句位元相同。(2) **§11 引用報告時**：S-2 若被引用或摘要，**緊接在後**寫明它是凍結的報告程式的固定文字（EM-10，不能修改），實際的敏感度是：真實預報題那一列與模擬預報題那一列都是 0（真實預報在 12/1 都是 0–39，沒有規則 3 的 FAIL；模擬的 Q11 在兩個方案下都是 FAIL），所以本次的敏感度分析**沒有提供**方案 A 比方案 B 嚴格多少的資訊；不單獨引用 S-2。(3) **§12 加一列**：「方案 A／B 的敏感度分析在本次的題目上沒有資訊：真實預報題沒有規則 3 的 FAIL，模擬題的設計沒有使兩個方案的結果不同（audit F-1）。」(4) **DOC-8 的 AC 增加**：(7) §6.3 的原句位元相同，只在句尾之後加 (1) 的一句；(8) §11 沒有不帶 (2) 的說明而引用或摘要 S-2；(9) §12 有 (3) 的一列；(10) 主要結果表的數字照 audit 重現的報告（Valid Plan Yield：A1 0／8、A2 8／8、A3 8／8；Oracle 違規：A1 8／8、A2 0／8、A3 0／8；H2「不支持 H2」），不另外計算、不加入報告沒有的推論 |

**Clarification（2026-12-03，續）。** 由 Design Authority 依 DOC-8（#75；`3da7fd7`、worklog `9094530`）的 C-1、C-2、C-3、C-9 寫定（P6，R1 之前）。本 DA 核對了 audit `docs/governance/records/audit/20261203-e2-run-c1-r1.md` 第 3.3 節與 F-1，以及報告 `experiments/e2/results/report-E2FM-20261129-01.md` 的敏感度段（兩個數是「額外的規則 3 FAIL」與「因規則 3 的差異由可行轉為不可行」）。CL-DOC-9 (1) 更正本 DA 在 CL-DOC-8 寫錯的事實。**DOC-8 在 R1 之前需要 targeted correction**（只動下列各處與 worklog）。

| ID | 內容 |
| --- | --- |
| CL-DOC-9 | **(1) C-9：CL-DOC-8 的事實是錯的，更正。** audit 第 3.3 節：Q11 在方案 A、B 都是 FAIL（預期都是 INFEASIBLE）；**Q12 的規則 3 是方案 A UNKNOWN、方案 B PASS**（預期都是 CONDITIONAL）。敏感度的兩個數只計「額外的 FAIL」與「由可行轉為不可行」，所以模擬那一列是 0／0，但「沒有一題的結果不同」不成立。替換的文字：**`DESIGN.md` §6.3 加的那一句**改為：「依正式 E2 的結果（`experiments/e2/results/report-E2FM-20261129-01.md`；`docs/governance/records/audit/20261203-e2-run-c1-r1.md` F-1），模擬預報那一列的兩個數都是 0：Q11 在兩個方案下都是 FAIL；Q12 的規則 3 在方案 A 是 UNKNOWN、在方案 B 是 PASS，但它不是額外的規則 3 FAIL，兩個方案的預期狀態也都是 CONDITIONAL。上一句『必然至少是 1』是設計時的預期，與凍結的題目不符。」**§12 的那一列**改為：「方案 A／B 的敏感度分析在本次的題目上沒有資訊：真實預報題在兩個方案下的規則 3 都是 PASS；模擬題中 Q11 在兩個方案下都是 FAIL，Q12 的規則 3 雖然不同（方案 A UNKNOWN、方案 B PASS），但不是額外的 FAIL、預期狀態也相同，所以兩列的『額外的規則 3 FAIL』與『由可行轉為不可行』都是 0（audit F-1）。」**§11 中 S-2 之後的說明**若寫了「模擬的 Q11 在兩個方案下都是 FAIL」而沒有提 Q12，補上「Q12 的規則 3 在兩個方案下不同（UNKNOWN 與 PASS），但不計入這兩個數」。CL-DOC-8 的 AC (7)～(9) 以這些文字為準。(2) **C-1：允許**。DOC-8 的區段加入 `DESIGN.md` §10 中 E2 的**那一列**（只改那一列的狀態，改為已正式執行並指向 §11；其他列與 HR-\* 的規則不變）。(3) **C-2：可以接受**。§5 是資料契約的段落，不分配給 DOC-8；E2 的出處寫在 §11、§9.7 與 §12，加上 `README.md` 與兩個 `ATTRIBUTION.md`，讀者都找得到。(4) **C-3：措辭正確，另需記錄**。CL-E2-17 (2) 的條件（知識庫在第二階段之前沒有完成並經審查）成立，但 AQ-E2-3 沒有在第二階段之前提出——這是程序上的缺漏，照實記錄。AQ-E2-3 的建議選項是 (A)（在缺少知識庫的情況下凍結並在報告揭露），依 D-19 由 Orchestrator **現在**採用並記錄，記錄中寫明「在 E2 執行之後才記錄」；不需要重新執行 E2。DOC-8 的措辭「E2 在沒有知識庫的情況下執行（A2 沒有知識庫工具，A3 的說明沒有知識庫的出處）」正確，加上引用該紀錄的 D-編號 |

Decision: CL-DOC-9——CL-DOC-8 的「沒有一題的結果不同」是錯的（Q12 的規則 3 是 UNKNOWN 對 PASS，只是不計入兩個數），§6.3 加的句子、§12 的列與 §11 的說明改為上列文字；C-1 允許更新 §10 的 E2 那一列；C-2 可以接受；C-3 的措辭正確，AQ-E2-3 依 D-19 現在採 (A) 並揭露它是事後記錄；DOC-8 需要 targeted correction；沒有 escalation。

**Clarification（2026-12-03，續二）。** 由 Design Authority 依 SPEC-DOC v2 的 SIA（`docs/governance/records/audit/spec-SPEC-DOC-v2-c1-r1.md`，BLOCKING：SIA-SDOC2-01 High、SIA-SDOC2-02 Low；Run 7 事件 316）寫定。原因是分期的派工：DOC-5～DOC-7 在 2026-11-28 寫的區段中，現況陳述停在當時，與 DOC-8 在 2026-12-03 寫的內容矛盾。Clarification（治理 §5.3 type 2），不改變 accepted 語義。

| ID | 內容 |
| --- | --- |
| CL-DOC-10 | **(1) 載具：新的 Ticket DOC-9**（SPEC-DOC v2；GitHub Issue 依 D-3），不是 #75 的 correction cycle——要改的區段屬已結案的 DOC-5～DOC-7，不在 DOC-8 的範圍內。Executor 可以是 DOC-8 的 Executor（`a526fbb3cb3970bfb`，續派，有上下文）或新的 Executor。之後 DOC-9 的 R1（agy）→ SPEC-DOC v2 SIA 的 cycle 1 R2（scoped：SIA-SDOC2-01、-02 與 DOC-9 改的檔）→ phase acceptance。**(2) 區段**：`DESIGN.md` 的 §3 與 §3.1（Mermaid 區塊以外）、§4.1、§4.2 的狀態陳述（規則定義不改）、§4.3、§5 的狀態陳述（契約的定義不改）、§7、§8（Algorithm 1 區塊以外）、§9.1（「範圍」欄不改）、§9.5、§9.6、§10 的「已驗證的步驟」中 E2 與重跑日期的部分、§12 中鄉鎮代號核對的那一列（L1685）、§13 Change Log 表尾**一列新的**（DOC-9 的列；同時補上 DOC-8 那一列漏列的 CL-DOC-9 與 D-36，不修改 DOC-8 的列，表照「只在表尾新增」的規則）；`README.md` 若有同類的過時陳述也包括在內。DD-DOC-4 的保留區塊（Mermaid、Algorithm 1、§1、§2 的需求文字、§4.2 的規則定義、§6.1～§6.3 的設計與驗收標準、§9.3、§9.4、§13.1～§13.5）位元相同。**(3) 每一種過時陳述的處理**：(a) **狀態陳述**（「現況（2026-11-28）……」、「NOT RUN」、「尚未……」、支出的數字、「只有 W-PLN-LIVE-1 使用真實 API」等）不屬保留的文字，**直接改寫為派工時 HEAD 的現況**，日期標記改為 `現況（2026-12-03）`（與 DOC-1 的做法相同：現況以最新的依據為準，舊的陳述留在 git 的歷史中）；檔首的現況區塊照 DOC-1 的做法（新的放前面、舊的標為歷史），已由 DOC-8 處理的不重做。(b) **保留的文字中**若有過時的狀態（例如計畫的句子），**不改寫**，在句後加一句引用依據（§15.2 的做法）。(c) **真實 API 與網路的陳述**改為逐項列出實際使用的 work item：Anthropic API——W-PLN-LIVE-1、E2 的 Pilot 與正式執行；氣象署——W-SRC-PROBE、W-SRC-PROBE-2、W-E2-WX；路線服務——W-E2-ROUTE；地名查詢——W-E2-GEO；資料下載——W-SRC-STATIONS、W-RTE-TOWN-FETCH；並寫明這些都是 work item 的執行，不是產品介面中的請求。支出寫 run record 的累計（估計，不是帳單）。(d) D-31（E2 只用 R1～R3）與 D-36 在 §3 ⑥、§7 等描述 E2 範圍的地方以加句的方式提及 |
| DOC-9 的 AC | (1) SIA-SDOC2-01 列出的每一處都已更新或依 (b) 加句，worklog 逐處列出（位置、舊、新、依據）。(2) **掃描**：在 `DESIGN.md` 與 `README.md` 中搜尋過時的標記（「NOT RUN」、「尚未」、「現況（2026-11-」、「W-E2-WX 沒有」、「只有 W-PLN-LIVE-1」、「US$0.205356」、「第一部分」、「第二階段的凍結沒有」等），每一個命中都在 worklog 中判定為「已更新」「仍然正確」或「歷史紀錄（已標明）」；不得留下與 §11、§9.7 矛盾的現況。(3) 保留區塊位元相同（以雜湊核對）。(4) §15.2 的用語。(5) `git diff` 只含 (2) 的區段。(6) SIA-SDOC2-02 的三項都已處理 |

Decision: CL-DOC-10——SIA-SDOC2-01／02 以新的 Ticket DOC-9（Issue 依 D-3）修正，範圍是 §3、§3.1、§4.1～§4.3、§5、§7、§8、§9.1、§9.5、§9.6、§10 的 E2 部分、§12 的鄉鎮代號列與 Change Log 的一列新列（補 CL-DOC-9、D-36）；狀態陳述直接改寫為 2026-12-03 的現況，保留的文字以加句處理；真實 API 的陳述逐項列出 work item；DOC-9 的 R1 之後做 SIA 的 R2；沒有 escalation。
