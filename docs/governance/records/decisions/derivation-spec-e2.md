# Derivation record — SPEC-E2：E2 的程式、題庫格式、Oracle、凍結清單與分析計畫（G-E2）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-spec-e2`（v1，2026-11-27） |
| Spec | **SPEC-E2 v1**＝第 2 節引用的既有段落＋第 5 節的 DA 決定＋第 6 節的 Tickets＋第 8 節的 Spec 層級驗收 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md`（第 5 節 frontier 第 1 列、第 6 節事件 2；HEAD `222666a`，branch `oc1-run7-e2`）。acceptor 的指示原文：「Derive G-E2」，回答主 session 的問題「要請 DA derive G-E2（只到程式與凍結）嗎？」 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`docs/requirement`、`docs/spec`、`docs/cr` 自 `873e37a` 起沒有變更；`DESIGN.md` 只有 SPEC-DOC 的狀態同步（HEAD blob SHA-256 `ffb4edf6…aebd`），§6.3 的設計與驗收標準依 SPEC-DOC 的 DD-DOC-4 沒有改動 |
| 程式基線 | `222666a`。`9cc4773..222666a` 中 `src/`、`app/`、`tests/`、`experiments/`、`pyproject.toml` 沒有變更（`git diff --stat`，空）。`experiments/e2/` 不存在 |
| E1 凍結的現況 | `experiments/freeze/FM-20261120-01.json`（規則 T SHA-256 `5fe7160c…829c`）。本 DA 在 HEAD 以 `contracts.freeze_manifest` 核對：`manifest_violations` 為空；FM-6 的 16 個檔的指紋與清單完全相同；`E1-AP-v1` 的規則 T 雜湊相同 |
| 跨 Spec 的依據 | first-run derivation §6 的 G-E2 列；SPEC-E1 derivation 的 FM-1～FM-8、IS-6、DD-E1-1 與 SPEC-E1 phase acceptance §11 的 G-E2 列；`decision-20261120-e1-freeze-preparation.md` 的 B-7 與 TI-FRZ-1；`decision-20261118-issue17-c171.md` 的 G-E2 列（規則 T／B）；`decision-20261119-issue18-qda1-escalated.md` 的 G-E2 列（封閉語法）；SPEC-R1、SPEC-RTE、SPEC-CON、SPEC-VAL、SPEC-PLN、SPEC-APP、SPEC-DOC 的 derivation 與 phase acceptance 中交給 G-E2 的 tracked items；`decision-20261120-pd5-model.md`；`decision-20261117-high-risk-categories.md` |
| Lane | **Formal**（Spec＋Tickets＋Orchestrator），理由見第 3 節 |
| Tickets | E2-1～E2-7（第 6 節）。**GitHub Issues 沒有建立**：依派工指示，是否建立由 acceptor 看過本 record 之後決定（第 10 節 A-1） |
| **結論** | 在 OC-1 boundary 內；不改變 accepted 語義；**不修改 FM-6 的 16 個檔、`experiments/e1_lite/ANALYSIS_PLAN.md`、`experiments/freeze/`**，也不修改 `src/` 與任何已接受的文件。七張 Ticket 只用合成資料就能完成程式，**implementation-ready（Issue 建立後）**。但 **12/5 的 E2 凍結在沒有 acceptor 的輸入時不可能達成**：題庫的實際內容需要氣象署授權碼、真實路線請求、路線端點、私有的研究用配速表、鄉鎮界線資料與 Rider Profile 的值，A3 本身還依賴尚未實作的規則 3 與天氣工具（W-VAL-R3、W-CON-WX）與資料工具（G-SRC）；Pilot 與正式 E2 的支出沒有授權。這些都寫成第 4.4 節的 BLOCKED 項目與第 10 節的 acceptor 事項，本 record 沒有取得其中任何一項。真實行程題與保留行程的用法交 acceptor（AQ-E2-1）。**一個 E-DA/D1 escalation**：數字一致率的範圍（Q-E2-NC，第 11 節），本 record 不裁決 |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1 第 1 項：Must 模組 `experiments/e2/`、`tests/`。
- OC-1 §2.1 第 5 項：「實驗的程式與凍結：E1 Lite 與 E2 的程式、題庫、Oracle、凍結清單與分析計畫（`DESIGN.md` §6.2、§6.3、§9.3 的 12/5 凍結）。**正式執行不在本授權內**，見第 4.2 節。」本 Spec 承接其中 E2 的部分。
- OC-1 §2.3：私有資料、保留行程、測試只用合成資料（RB-7）；付費（Pilot 與正式 E2 的支出尚未授權，需要它們的路徑停止，不以 mock 代替真實結果）；憑證（RB-3）；時程（`DESIGN.md` §9.3，12/5 之後不加功能）；技術選擇（PD-5）。
- OC-1 §3.1：**AB-11** 的 E2 部分（「E1 Lite 與 E2 的程式、題庫、Oracle、凍結清單與分析計畫完成並在凍結日有 commit 可查；Oracle 不匯入產品模組」；「正式執行的結果不是本項的完成條件」）；AB-10、AB-13 的部分。§3.2：PASS／FAIL／BLOCKED 的語義。
- OC-1 §4.1：DA derive 目前沒有票的工作（明列 E2）並作 boundary determination；建立 derived Issues（D-3）。
- OC-1 §4.2：**E2 的正式執行只在 acceptor 的指示下進行**；保留行程的解封由 acceptor 決定；RB-1～RB-7。
- OC-1 §5：時程（2026-12-20；§9.3 的 12/5 凍結）；外部依賴（Anthropic 憑證、氣象署授權碼、公開的 Valhalla 伺服器）；SB-3、SB-4 未 ready。
- OC-1 D-5：不新增 API 支出授權；缺額度時標示 BLOCKED。

## 2. Spec 的內容（引用）

| 來源 | 引用的段落 |
| --- | --- |
| `DESIGN.md` §6.3（HEAD） | 全部：三組、三組的共同條件、CR-01 造成的流程差異、報告的範圍、題庫（12–15 題）與類型、題目的最小格式、真實行程題的上限、來回行程規則 3 的題目與其規則表、模擬預報與 O-4 的題數算法、Oracle 的獨立性與凍結、指標與分母、Over-refusal Rate、方案 A 與 B 的敏感度分析、H2、結果表的分表、配速消融（Should，不在本 Spec）、時程／Pilot／預算、驗收標準 1–7 |
| `DESIGN.md` §4.1、§4.2 | 工具的輸入與輸出；規則 1–5 的 PASS／UNKNOWN 條件、計畫狀態表、規則 2 的油量檢查第 1–6 項、規則 3 的分類、範圍與鄉鎮的規則（括號中的「現況註記」除外） |
| `DESIGN.md` §6.2 | 「參數的來源與凍結」「和 E2 Oracle 的先後順序（P-5）」兩段 |
| `DESIGN.md` §9.1、§9.2、§9.3 | PD-5 與預算的段落；`experiments/e2` 的依賴與 Oracle 的匯入限制；12/5 列、M2～M4 列與保護實驗時間的規則 |
| `docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` | §3.1（判定規則與原因代碼的順序）、§3.4（對 E2 的影響） |
| `docs/spec/SPEC-001-plan-schema.md` | `status_origin`（`validator`／`llm_declared`）與「E2 的三組都輸出 PlanResult……其他差異由 E2 的規格定義」一句 |
| `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` | §5.1（O-1）、§5.4（O-4）、§5.5（O-5）、§7.2（Q-2） |
| 既有程式（引用其行為，不重新定義） | `contracts/freeze_manifest.py`（`check_manifest`、`read_manifest`、`verify_manifest_file_sha256`、`verify_code_fingerprint`、`verify_freeze`、`parse_strict_json`、`rule_t_*`、`rule_b_*`、`write_text_once`）；`routing.store`（`FrozenEntry`、`SnapshotStore`、`select_strict`）；`routes.checkpoints.build_catalog`（`catalog_version`、`builder = "rte-1"`）；`pace.compute_eta`；`sources.fuel`；`planner.run`（`start_plan`、`continue_plan`、`PlanContext`、PD-INJ 與 TL-1～TL-5）、`planner.form.PlanForm`（`FREE_TEXT_MAX_CHARS = 1000`）、`planner.guard`、`planner.llm`（`budget.SpendAuthorization`、`ledger_for`、`MODEL`、`MAX_TOKENS`；`transport.AnthropicTransport`、`EFFORT`；`privacy.outgoing_problem`）；`plan.schema`（`STATUS_ORIGINS`） |

**不屬於本 Spec**（SIA 不得記為已涵蓋，另見第 8.2 節）：E2 的正式執行與 Pilot 的執行；任何真實資料、真實預報、真實路線請求；題庫的實際內容與真實凍結（第 4.4 節的 W-E2-\*）；真實行程題與封存資料中 E2 的部分（AQ-E2-1）；時間相依的 Oracle（DD-E2-2）；數字一致率的數字抽取（Q-E2-NC）；規則 3 的產品判定與天氣工具（W-VAL-R3、W-CON-WX）；預報、暮光終、加油站資料的取得（G-SRC）；知識庫（G-KB）；路段對應鄉鎮的產品實作（W-RTE-TOWN）；配速消融（Should）；`DESIGN.md` §11 與其他文件的同步（W-DOC-FINAL）。

## 3. Lane determination（BD-E2-1）

**Formal。** 依 Bindings 第 4 節與治理 §3.6：

1. **§3.6-C：多個 execution units 與 dependencies。** E2 的程式由七個可以分開驗證、彼此有依賴的單位組成（分析計畫、題庫與資料的格式、凍結清單、Oracle、指標與報告、三組的執行、Runner 與整合）；Oracle 與 Runner 都依賴格式，整合依賴全部。Bindings 第 4 節把 `DESIGN.md` §9.1 的 Must 模組列為 Formal，`experiments/e2/` 是其中一列。
2. **§3.6-B：新的設計基線。** E2 的題庫與標準答案格式、E2 凍結清單、Oracle 的事實與判定、三組的共同輸出、Runner 的嚴格模式，都沒有 accepted baseline，而之後的真實凍結與正式執行都依賴它們。
3. 不依本次增量判定（治理 §3.3）：拆成數個 Lightweight 指示會繞過 Formal 的協調與每票 audit，不採用。

所以是 Spec＋Tickets＋Orchestrator：每張 Ticket 一次 independent audit；SPEC-E2 另有 Spec Integration Audit（七張 Ticket，單 Ticket fast path 不適用），之後 DA phase acceptance。

## 4. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. **範圍。** OC-1 §2.1 第 5 項明列 E2 的程式、題庫、Oracle、凍結清單與分析計畫；§4.1 明列 DA derive E2。本 Spec 沒有新增 Must、沒有引入 Should（配速消融不做）、沒有恢復 Scope Reduction（不比較 Google Maps、不做 P90、不做多 Agent 分工；三組使用同一個模型與同一個 Planner）。
2. **正式執行、Pilot 與真實資料在 boundary 外，由 acceptor 保留。** 本 Spec 的 Tickets 只建立程式、文件與合成資料的測試；需要支出、憑證、私有資料、保留行程或對外網路請求的步驟，都是第 4.4 節的 BLOCKED work items，不是 Ticket。
3. **第 5 節的決定是 derived contract 的設計。** 每一項都錨定在 `DESIGN.md` §6.3、§4.2 已接受的定義、acceptor 2026-11-15 的裁決（O-1、O-4、O-5、Q-2、Q-3 第 6 項、P-5、P-10）或已 phase-accepted 的 Spec 介面上（治理 §5.3 第 2 類）。DESIGN §6.3 中標為「lead 依裁決寫定，待確認」的三處（兩類題目的定義、敏感度分析的兩個數由 Oracle 在題庫凍結時算出、「證據有限」的門檻 5），本 Spec 以 DA 的設計採用（AP2-7、OR-6），acceptor 若要改變，必須在題庫凍結之前（A-12，只供知悉）。
4. **無法確立在 boundary 內的事項 fail closed 至 acceptor**：不出真實行程題（等於刪去一種題型與抵達時間誤差的資料）、修改 E1 凍結、保留行程讀兩次、凍結日期的改變、在缺少知識庫或工具時凍結（AQ-E2-1～AQ-E2-3）。本 record 不替它們作決定。
5. **與 Spec Blockers 的關係。** 本 Spec 的 Tickets 不依賴 SB-3、SB-4、SB-5、SB-6、SB-10 中未關閉的內容：規則 3 的 Oracle 讀的是題庫紀錄中的鄉鎮與預報表（E2 自己的格式），不讀氣象署的回應格式；A3 的規則 3 與 A2 的天氣工具在 Ticket 中是注入的介面，真實實作屬 W-VAL-R3、W-CON-WX（BLOCKED）。時間相依的 Oracle 依賴 SB-4，因此不在本 Spec（DD-E2-2）。
6. **限制。** 測試只用合成資料，不連網，不呼叫任何 LLM；不讀 `data/`；公開的輸出只有彙總與題目層級的結果（模擬情境題沒有私有資料）。

### 4.1 現有程式與紀錄為 E2 提供了什麼、還沒有什麼（程式基線 `222666a`）

| E2 需要的東西 | 現況 | 依據 | 對本 Spec 的意義 |
| --- | --- | --- | --- |
| 凍結的研究用配速表、分級門檻、餘裕係數 | **有**：`FM-20261120-01`（`research-01`、`curv-tercile-70-215`、`margin_coeff` 0.2、`loo_rule`）；兩張表在版控外 | W-FREEZE worklog；本 DA 的核對 | E2 凍結清單引用它（EM-3）；讀取表的內容需要 RB-7（B-E2-9） |
| 凍結清單的容器、規則 T／B、嚴格解析、寫入一次 | **有**：`contracts/freeze_manifest.py`（FM-6 範圍內，不得修改） | SPEC-E1 | E2 呼叫它的公開函式，不修改（DD-E2-4） |
| 路線快照的嚴格模式 | **有**：`routing.store.select_strict`、`FrozenEntry`（TI-C14-5 的使用端尚未存在） | SPEC-R1、FM-7 | Runner 是使用端（RN-3） |
| 路線目錄與 `catalog_version` | **有**：`routes.build_catalog`（`builder = "rte-1"`） | SPEC-RTE、CL-RTE-5 | 凍結的路線目錄檔（BK-6、TI-RTE-E2-1） |
| ETA、油量的逐段計算 | **有**：`pace.compute_eta`、`sources/fuel.py` | SPEC-B1、SPEC-VAL | A2 的工具與 A3 使用（GR-4） |
| 規則 1、2、4、5、計畫狀態、規則 3 的範圍判定 | **有** | SPEC-B1、SPEC-VAL | A3 使用；Oracle 不匯入 |
| 規則 3 的產品判定（`Rule3Input`，TL-4）與逐段天氣 | **沒有**：W-VAL-R3、W-CON-WX **BLOCKED**（氣象署授權碼與真實回應、SB-3、SB-4）；TL-4 必填、沒有預設 | SPEC-PLN TL-4；VAL、CON phase acceptance | A3 與 A2 的天氣工具在本 Spec 是注入的介面；真實執行在它們完成前 fail closed（RN-6） |
| 預報、暮光終、加油站資料、路況事件的取得 | **沒有**（G-SRC 沒有 derive）；注入的型別 TL-1～TL-3 已存在 | SPEC-PLN；§9.7 | 凍結資料檔以 TL-1～TL-3 的形式定義（BK-5）；內容的取得是 W-E2-DATA |
| Planner 主程式與三個 LLM 步驟 | **有**（只以腳本化的 transport 測試）；真實呼叫 BLOCKED（W-PLN-LIVE）；第 08 行的工具呼叫迴圈沒有（W-PLN-ACQ） | SPEC-PLN | A3 以注入的凍結工具輸出執行（GR-3），報告揭露 |
| 有工具呼叫的 LLM transport | **沒有**：`AnthropicTransport` 不送 `tools` | `planner/llm/transport.py` LM-1 | A2 需要 E2 自己的 transport（GR-4、E2-6） |
| 知識庫 | **沒有**（G-KB、W-PLN-KB BLOCKED） | §9.7 | A2 沒有知識庫工具，A3 的 `citations` 是空清單（AQ-E2-3） |
| 路段對應鄉鎮 | **沒有**（SB-3；W-RTE-TOWN BLOCKED） | §9.7 | 題庫紀錄的鄉鎮由獨立腳本產生，是 W-E2-TOWN（BLOCKED） |
| E2 的題庫、標準答案、凍結清單、Oracle、Runner、三組設定、分析計畫 | **沒有**：`experiments/e2/` 不存在 | `git ls-files` | 本 Spec 的 Tickets |
| Rider Profile 的值、詞彙表、路線端點 | **沒有**（型別在 `planner/profile.py`） | §9.7 | acceptor 的輸入（B-E2-7、B-E2-11） |
| 真實預報、真實路線快照、加油站快照 | **沒有**（C3 的氣象署半部沒有執行；產品中的真實路線請求 NOT RUN） | §9.7、§11 | BLOCKED（B-E2-3、B-E2-8、B-E2-6） |
| Pilot、正式 E2 的支出 | **沒有授權**（RB-4 只有 C3 的 US$3） | Bindings RB-4；PD-5 record §2 | BLOCKED（B-E2-1、B-E2-2） |

### 4.2 與 E1 凍結的關係，以及 E2 凍結的不同（DD-E2-4、EM-\*）

- **E1 凍結不動。** FM-6 的 16 個檔、`experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`）、`experiments/freeze/`（含 `FM-20261120-01.json`）全部不修改，也不在 `src/moto_copilot/ingest/`、`src/moto_copilot/pace/`、`experiments/e1_lite/` 新增任何 `.py`（否則 FM-6 的檔案集合改變，E1 的核對會停止）。每張 Ticket 對 TI-FRZ-1 的回答都是「不觸及」。
- **E2 的凍結清單是另一份檔案。** SPEC-E1 FM-1 寫「一份檔案、E1 與 E2 共用」，FM-7 寫 E2 的段落「以新的 `format` 版本加入」。E1 的核對程式（FM-6 範圍內）只接受 `moto-freeze-manifest/1`，加入新版本就必須修改它。本 Spec 因此把 FM-7 的「新的 `format` 版本」落實為**另一份 E2 凍結清單** `moto-e2-freeze-manifest/1`：它以 `manifest_id` 與規則 T 的 SHA-256 綁定 E1 的凍結清單，並複製其中 `research_pace` 的四個值供核對（EM-3）。E1 與 E2 共用的是容器的規則（封閉的鍵集合與語法、規則 T／B、寫入一次、`route_snapshots` 的四鍵項目、`data_origin`），不是同一個檔案。**E1 的核對程式如何處理 E2 的凍結清單**（FM-7 的要求）：它的 `format` 不是 `moto-freeze-manifest/1`，`check_manifest` 拒絕；E1 的腳本從不接受 E2 的凍結清單，E1 只用 `FM-20261120-01`。這是 SPEC-E1 FM-1、FM-7 的讀法（CL-E2-1，治理 §5.3 第 2 類），不改 E1 的程式、計畫或凍結清單，對 E1 的 evidence 沒有影響。
- **E2 凍結清單的位置是 `experiments/e2/freeze/`**，不放進 `experiments/freeze/`（該目錄依本 run 的限制不改變）。
- **E2 凍結的範圍比 E1 大。** E1 凍結的是配速表、衍生路段表、計畫與 16 個檔的指紋。E2 另外凍結題庫、標準答案、路線快照、路線目錄、凍結資料檔、Rider Profile、詞彙表、三組的提示與設定、執行順序、三個 N，以及 **`src/moto_copilot/` 全部的 `.py` 加上 `experiments/e2/` 的指紋**（EF-6，EM-6）：A3 是完整的 MVP，A2 的工具包著產品的函式，所以任何產品程式的修改都使 E2 的凍結失效（「凍結之後若再修改任何一組的提示、工具或設定，已跑的正式結果作廢」，§6.3）。EF-6 包含 FM-6 的 16 個檔，所以 E1 的程式改變時，E1 與 E2 的凍結同時失效。
- **E2 的核對讀 E1 的凍結。** E2 的凍結腳本以 `verify_manifest_file_sha256`、`check_manifest`、`verify_code_fingerprint` 核對 E1 的凍結清單與 FM-6（不需要私有檔案）；Runner 在執行前另以 `verify_freeze` 核對兩張版控外的表（需要 RB-7，B-E2-9）。
- **保留行程。** SPEC-E1 IS-6 規定「在 G-E2 以新版本定義 E2 的部分（或 acceptor 另作決定）之前，不得以真實資料執行」`holdout_eval.py`（G-13）。E1 的封存檔（IS-4）沒有真實行程題所需的整趟幾何與當日的資料；在它之中加入 E2 的部分要修改 FM-6 範圍內的 `holdout_eval.py`，另讀一次保留行程則改變 `DESIGN.md` §6.2「之後不再讀原始檔」的已接受語義。本 Spec **不定義**封存資料中 E2 的部分，交 acceptor（AQ-E2-1）；**G-13 維持未解決**，E1 的解封仍等待 AQ-E2-1 或 acceptor 的其他決定。

### 4.3 Acceptor 保留的事項

本 Spec 不決定、不執行：Pilot 與正式 E2 的支出與執行（RB-4、OC-1 §4.2）；氣象署授權碼與任何憑證（RB-3）；私有資料、研究用配速表的讀取、保留行程的解封與由它導出的值進版控（RB-7）；對外網路請求（真實路線請求、地名查詢、資料集下載）；路線端點與詞彙表的內容（A-4）；Rider Profile 的值；凍結日期與範圍的改變（`DESIGN.md` §9.3）；push、PR、合併（RB-1）；GitHub Issues 的建立（本次派工保留給 acceptor）。

### 4.4 12/5 Gate 的條件清單（E2 部分）與 BLOCKED 項目

`DESIGN.md` §9.3 的 12/5 列中屬於 E2 的凍結項目，加上 §6.3 驗收標準 1、5、6 與 AB-11 的 E2 部分。「本 Spec」指 SPEC-E2 的 Tickets，只用合成資料。**BLOCKED 的項目不得以合成資料、Spike、C3 或 Pilot 的數字冒充**；以合成資料產生的 E2 凍結清單不得放進 `experiments/e2/freeze/`（EM-9）。

| # | 條件 | 本 Spec 能否以合成資料完成 | 狀態／缺什麼 | Required authority |
| --- | --- | --- | --- | --- |
| G2-1 | E2-1～E2-7 依 orch-default §7 結案；SPEC-E2 的 SIA closure 與 DA phase acceptance | **可以** | 待 Issues 建立後的 run | acceptor（建立 Issues 的決定）；之後 Orchestrator／Reviewer／DA |
| G2-2 | 分析計畫 `E2-AP-v1` 寫定並以 commit 記錄日期（E2-1） | **可以** | — | Executor（SA-1） |
| G2-3 | 任務說明、A1／A2 的提示、三組的設定寫定（E2-6；以 EF-6 凍結） | **可以**（以 Pilot 調整的部分除外） | Pilot BLOCKED（G2-11）時，提示在沒有 Pilot 的情況下凍結，報告寫明 | Executor；acceptor（Pilot） |
| G2-4 | Oracle 的合成確認：PASS、FAIL、UNKNOWN 各至少一例，人工驗算值寫入確認案例（OR-8） | **可以** | — | Executor |
| G2-5 | 路線端點：公開地標（不是騎士的出發錨點）的名稱與座標（B-E2-7） | 不可以 | **BLOCKED**：A-4 的詞彙表內容由 acceptor 決定；座標需要地名查詢（網路）或 acceptor 提供 | **acceptor** |
| G2-6 | 凍結的路線快照：對公開的路線服務送出真實請求、通過國道檢查（B-E2-8），另以獨立於工具的來源核對國道（OR-7） | 不可以 | **BLOCKED**：產品中的第一次真實路線請求（SPEC-R1 NV-1）需要 acceptor 的網路請求指示 | **acceptor**（指示）；之後 Executor |
| G2-7 | 凍結資料檔：暮光終、加油站快照與營業時間、路況事件（模擬）（BK-5） | 不可以（格式可以） | **BLOCKED**：G-SRC 沒有 derive；暮光終與加油站的來源可能需要憑證或資料集下載 | DA（G-SRC derivation）；**acceptor**（憑證、網路） |
| G2-8 | 真實預報的凍結（`N_weather_real` ≥ 9 題需要）與 Oracle 的預報表（W-E2-WX） | 不可以 | **BLOCKED**：氣象署授權碼沒有申請（RB-3）；預報時段欄位 SB-4 未關閉 | **acceptor**（RB-3、網路）；DA（SB-4） |
| G2-9 | 題庫紀錄中的路段對應鄉鎮（W-E2-TOWN：獨立腳本＋人工核對） | 不可以 | **BLOCKED**：鄉鎮界線檔的來源、版本與授權條款（SB-3） | **acceptor**（資料的選擇與下載）；DA（腳本的設計，見第 9 節） |
| G2-10 | A3 的規則 3 與 A2 的天氣工具的產品實作（W-VAL-R3、W-CON-WX） | 不可以 | **BLOCKED**（G2-8、G2-9）；沒有它們 A3 不能執行（TL-4 必填） | DA（derive）；**acceptor**（G2-8） |
| G2-11 | Pilot（3 題 × 3 組；成本估算有紀錄） | 程式可以；執行不可以 | **BLOCKED**：支出未授權（RB-4）；也依賴 G2-5～G2-10 | **acceptor**（RB-4、執行指示） |
| G2-12 | 研究用配速表的讀取：標準答案中依賴 ETA 的人工驗算值（BK-4 的 `hand_values`）與 Runner 的 `verify_freeze` | 不可以 | **BLOCKED**：RB-7(1) 的路徑授權（`data/private/e1_freeze/frozen/research-01.json`、`derived-public-01.json`，路徑取自 W-FREEZE 的紀錄）；人工驗算值由私有表導出，進版控需要 RB-7(3) | **acceptor** |
| G2-13 | Rider Profile 與詞彙檔的值（BK-7） | 不可以 | **待 acceptor 提供**（油箱容量、平均油耗、安全保留比例、加油停留、預設休息；路線端點的名稱） | **acceptor** |
| G2-14 | 題庫內容 12–15 題與標準答案（W-E2-BANK），在規則定案之後撰寫 | 不可以 | 依賴 G2-5～G2-13 | DA（之後的 derivation 或 decision）；Executor |
| G2-15 | E2 凍結清單產生並在 12/5 前 commit（W-E2-FREEZE） | 不可以 | 依賴 G2-1～G2-14 | **acceptor**（各授權）；commit 依 SA-1 |
| G2-16 | 真實行程題（W-E2-REAL）與封存資料中 E2 的部分（G-13） | 不可以 | **待 acceptor 決定 AQ-E2-1**；任何選項都需要 RB-7(2) 的解封 | **acceptor** |
| G2-17 | 知識庫在凍結時不存在時的處理 | — | **待 acceptor 決定 AQ-E2-3** | **acceptor** |
| G2-18 | 凍結 commit 對外可查 | — | 本機 commit 即滿足 AB-11 的紀錄要求；push 屬 RB-1 | **acceptor**（若要公開） |

**12/5 的 E2 凍結能否在沒有 acceptor 輸入時達成：不能。** G2-1～G2-4 可以只靠合成資料與已追蹤的輸入完成：分析計畫、任務說明、提示與設定、格式、Oracle 與 Runner 的程式；E2 凍結清單可以引用已追蹤的 `FM-20261120-01`（`research_pace` 的四個值、規則 T 雜湊、FM-6 的指紋），不讀任何私有檔案。題庫的實際內容與真實凍結（G2-5～G2-16）每一項都需要 acceptor 的輸入或授權，其中 G2-7、G2-10 另需要 DA 先 derive G-SRC、W-VAL-R3、W-CON-WX。今天是 2026-11-27，距 12/5 八天；凍結日期是否調整屬 acceptor（AQ-E2-2）。

## 5. DA 決定（SPEC-E2 的一部分）

### 5.1 範圍、分期與位置

| ID | 決定 |
| --- | --- |
| DD-E2-1 | **v1 的範圍**：模擬情境題（凍結的路線快照）、時間不變題的規則 3 Oracle、方案 A／B 的敏感度分析、E2 凍結清單與凍結腳本、三組的執行與 Runner、分析計畫。不在 v1：時間相依的 Oracle（DD-E2-2）、真實行程題（DD-E2-3）、數字一致率的數字抽取（Q-E2-NC）。題庫的實際內容與真實凍結是第 4.4 節的 W-E2-\* |
| DD-E2-2 | **時間相依的 Oracle 不實作**（first-run derivation 把這項取捨交給 DA）。依據：它要依 SPEC-001 4.8 與 7.13（草案）把抵達時段對到預報時段，而預報時段的欄位是 SB-4，OC-1 §5 明列為未 implementation-ready；它的輸入也需要真實的氣象署回應。這不是 E-DA/D1：選項之一沒有 implementation readiness，`DESIGN.md` §6.3 已寫定沒有實作時的處理。依該處理：**跨時段題不出題**（v1 不採「出題但不計分」）；報告寫明跨預報時段的對齊沒有驗證、不作這項宣稱，並列出沒有測到的規則 3 情形（去程有提醒而規則 3 為 PASS；真實預報中沒有時，單向行程的規則 3 FAIL）。SB-4 若在題庫凍結之前關閉，DA 可以發布新版本加入；之後不加 |
| DD-E2-3 | **真實行程題不在 v1**：題庫 v1 只有 `simulated_scenario` 一種類型；本 Spec 不建立真實行程題的產生工具，也不定義封存資料中 E2 的部分。理由見第 4.2 節末段；選項交 acceptor（AQ-E2-1）。真實行程題最多 4 題、可以是 0（§6.3），所以 v1 的格式不阻擋之後的版本加入它 |
| DD-E2-4 | **位置與不得修改**：新的程式只在 `experiments/e2/`（`ANALYSIS_PLAN.md`、`bank.py`、`manifest.py`、`freeze_e2.py`、`oracle.py`、`metrics.py`、`report.py`、`prompts.py`、`tools.py`、`groups.py`、`transport.py`、`runner.py`，以及執行入口 `run_e2.py`）；測試在 `tests/test_e2_*.py`，合成的 fixture 在 `tests/fixtures/e2/`。不修改 `src/`、FM-6 的 16 個檔、`experiments/e1_lite/`、`experiments/freeze/`、`pyproject.toml`、`DESIGN.md`、`README.md`、`docs/`（worklog 除外）。正式的題庫、標準答案、Profile、詞彙檔與凍結清單，只由 W-E2-\* 在授權之後建立 |
| DD-E2-5 | **匯入的邊界**。(1) **Oracle**（`oracle.py`）與它匯入的 `bank.py`、`manifest.py`：只匯入標準函式庫、`moto_copilot.contracts` 與這三個模組；整個匯入閉包不含 `planner`、`validator`、`pace`、`sources`、`routing`、`routes`、`plan`、`ingest`、`kb`、`anthropic`（AST 檢查閉包，AB-11「Oracle 不匯入產品模組」；§9.2）。(2) **A1**（`groups.py` 的 A1 路徑）不使用任何工具或產品的數值計算：只有任務說明、題目文字與 transport。(3) **A2** 的工具不匯入 `validator`，也不使用 `planner` 的候選評估、重新規劃與結果組裝（`evaluate`、`replan`、`assemble`）：A2 沒有確定性的驗證與排序。(4) 凍結腳本、Runner 與 A3 可以匯入產品模組 |

### 5.2 三組、任務說明與共同輸出

| ID | 決定 |
| --- | --- |
| GR-1 | **公平比較的設定**（§6.3；PD-5）：三組都是 `claude-sonnet-5-5`、effort `medium`、`max_tokens` 4096，不送 `thinking`、取樣參數、停止序列與伺服器端 fallback；重複次數 1（三組相同）。A2 的工具呼叫用 `tool_choice` 的 `auto`（PD-5 record §3）。A2 每題最多 10 次模型呼叫（MVP 的設定，沒有驗證）；超過時該題記為 `no_answer`（`turn_limit`）。這些值記在凍結清單的 `settings`（EM-5） |
| GR-2 | **任務說明 TI**（Q-2）：三組共用同一段文字＝`DESIGN.md` §4.2 規則表中規則 1–5 的 PASS 與 UNKNOWN 條件、計畫狀態表、規則 2 的第 1–6 項與規則 3 的分類與範圍，自 commit `222666a` 的 `DESIGN.md` 逐字轉寫，**去掉括號中的「現況註記」**（它們是實作狀態與 repo 路徑，不是規則）；另加一句任務的陳述（依題目的路線與條件規劃一日行程）。TI 不含任何題目的答案或工具的數值。TI 是 `prompts.py` 的常數，以 EF-6 凍結 |
| GR-3 | **TI 的傳遞方式**：三組都把 TI 放在 system prompt 中的同一個位置（各組自己的 system 文字之後，以固定的分隔行接上）。A1、A2 的 system 文字是 `prompts.py` 中 E2 的常數。**A3 的產品提示不改**（`planner/llm/prompts.py`，TI-PLN-E2-1）：E2 以包裝 `AnthropicTransport` 的方式在每一次呼叫的 system 後接上 TI。依據：Q-2 要求三組收到相同的任務說明；把 TI 放進 A3 的行程描述會超過 `FREE_TEXT_MAX_CHARS = 1000` 並改變 UNDERSTAND 的輸入；修改產品的提示或 Planner 的介面則超出 E2。報告寫明 A3 的三個步驟都收到 TI。這是 TI-PLN-E2-1「同一組提示」的讀法：產品的提示原樣保留，另加三組共同的 TI |
| GR-4 | **三組的做法**。**A1**：一次呼叫（`AnthropicTransport`），user 內容是題目文字、路線文字描述與結構化條件的文字列；輸出 EA-1 的 JSON。**A2**：E2 的工具 transport（`transport.py`，同一組常數，與 A1、A3 共用 `ledger_for(authorization)` 的同一個帳本），可用的工具是 T1 路線目錄摘要（凍結的路線目錄：各段長度與類別、檢查點的代號、種類與名稱、行程型態、折返點，**沒有座標**）、T2 ETA（`pace.compute_eta`，研究用配速表、出發時間、休息）、T3 暮光終（TL-1）、T4 加油站與營業時間（TL-2）、T5 油量（`sources.fuel`：出發油量、計畫加油的檢查點）、T6 路況事件（TL-3）；T7 天氣與 T8 知識庫是保留的位置，介面由 W-CON-WX、G-KB 定義（本 Spec 不定義其參數）；輸出 EA-1 的 JSON。**A3**：`planner.run.start_plan`，以凍結資料注入 `PlanContext`（RN-4）；輸出 `PlanResult`，`status_origin = validator`，再投影成 EA-1（EA-3）。A3 的工具輸出由主程式注入，不經 Algorithm 1 第 08 行的工具呼叫迴圈（W-PLN-ACQ 尚未實作）；這符合 §6.3「主程式以工具輸出填入每個候選的數值」，報告揭露 |
| GR-5 | **送給語言模型的內容**（NFR2、H-2）：三組的每一個請求，送出前都以 `planner.llm.privacy.outgoing_problem` 檢查（A3 由產品本身檢查）；工具輸出不含座標、折線、GPX 路徑或檔名、騎乘的日期時間。題目文字與路線文字描述在題庫凍結時已通過 `planner.guard` 與同一個檢查（BK-3） |
| EA-1 | **共同輸出 E2Answer**（SPEC-001「三組都輸出 PlanResult，其他差異由 E2 的規格定義」的落實）：三組的結果都投影成同一個結構再評分：`question_id`、`group`（`A1`／`A2`／`A3`）、`status_origin`（A3 `validator`，A1、A2 `llm_declared`）、`outcome`（`plan`／`refusal`／`no_answer`）、`no_answer_kind`（`no_answer` 時）、`plan_status`（`FEASIBLE`／`CONDITIONAL`／`INFEASIBLE`）、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`（`+08:00`，到分鐘）、`refuel_checkpoint_ids`、`refuel_station_names`（A1 用）、`civil_dusk_at`、`rule_results`（規則 1–4 各為 `PASS`／`FAIL`／`UNKNOWN`／`null`）、`unknown_items`（封閉列舉：`dusk`、`station_hours`、`forecast`、`road_events`）、`explanation`（文字，評分不讀）。A1、A2 的 LLM 輸出這個結構（不含 `group`、`status_origin`，由 Runner 加上），以嚴格 JSON 與 schema 檢查。依據：A1 沒有工具與證據，要它輸出完整的 PlanResult 就得捏造證據代號；EA-1 的欄位名稱與列舉沿用 Plan Schema 的定義（`plan_status`、時間格式、檢查點代號），只取 §6.3 列出的共同輸出項目 |
| EA-2 | **分類**（§6.3「先分成兩類」）：`outcome = plan` ⇔ `plan_status` 是 `FEASIBLE` 或 `CONDITIONAL`；`refusal` ⇔ 輸出 `INFEASIBLE`、回報不可行或拒絕規劃（含 API 的 `refusal` 停止原因，子類 `model_refusal`）。**不屬於兩類的輸出**另成第三類 `no_answer`（子類：`invalid_output`、`truncated`、`turn_limit`、`clarification`（A3 的追問；E2 不回覆追問）、`output_validation_error`、`evaluation_failure`）。`no_answer` 不是提出計畫，也不是拒答：不計入任何指標的分子，照常計入 N、N_F、N_I 的分母，在輸出狀態分布另列一欄。依據：把它們算成拒答會灌高正確拒答率，算成提出計畫會灌高違規率；第三類不改變任何指標的定義 |
| EA-3 | **A3 的投影**只複製，不重算、不改寫狀態：推薦計畫（`recommended_plan_id` 指的候選）的狀態、出發、`eta_typ_end`、`eta_safe_end`、加油停留的檢查點、規則 1–4 的結果、UNKNOWN 的規則與項目；不可行報告 → `refusal`（`INFEASIBLE`）；其他結果種類依 EA-2 歸為 `no_answer`。路線錯誤、表單被擋下、`catalog_version` 不符（RN-5）是凍結的缺陷，Runner 停止（RN-6），不記為任何一組的結果 |

### 5.3 題庫、標準答案與凍結資料的格式（`bank.py`）

| ID | 決定 |
| --- | --- |
| BK-1 | **檔案**：題庫 `E2-BANK-v<N>.json`、標準答案 `E2-KEY-v<N>.json`、Pilot 的題目與答案 `E2-PILOT-v<N>.json`、Rider Profile `E2-PROFILE-v<N>.json`、詞彙檔 `E2-VOCAB-v<N>.json`，正式的版本放在 `experiments/e2/bank/`（進版控，雜湊依規則 T）。都是 UTF-8、LF、以 `contracts.freeze_manifest.parse_strict_json` 解析的嚴格 JSON，鍵集合封閉 |
| BK-2 | **題目**（每題）：`question_id`（`Q[0-9]{2}`，Pilot 為 `P[0-9]`）、`question_type`（v1 只有 `simulated_scenario`）、`route_id`（`RS-` 加 10 碼十六進位，必須在凍結清單的 `route_snapshots`）、`trip_type`（`one_way`／`round_trip`，必須等於快照）、`plan_date`、`earliest_departure`、`latest_arrival`（`+08:00`）、`start_fuel_pct`（0–100）、`scenario`（封閉列舉的清單：`closure`、`control`、`low_fuel`、`short_daylight`、`missing_dusk`、`missing_station_hours`、`missing_forecast`、`rule3_alert`；可以是空清單）、`weather_origin`（`real`／`simulated`）、`bundle_id`、`text`（題目文字）、`route_text`（三組相同的路線文字描述：行程型態、里程、主要道路名稱；標示為題目給定的事實） |
| BK-3 | **題庫的檢查**（凍結前，`bank.py` 的檢查函式＋`freeze_e2.py`）：`N_total` 12–15；`N_weather_sim` ≤ 3，`N_total = N_weather_real + N_weather_sim`；預期可行與預期 `INFEASIBLE` 都至少一題；有 `round_trip` 時，時間不變題的兩種必備題（範圍內有提醒，預期規則 3 FAIL；範圍內缺預報，預期 UNKNOWN）都存在；每題的 `text` 與 `route_text` 通過 `planner.guard` 的送出前檢查（SPEC-001 7.12 第 7 項，TI-PLN-SB6-1）與 `outgoing_problem`，`text` 不超過 `FREE_TEXT_MAX_CHARS`（它是 A3 的 `free_text`）；沒有騎士指定的休息（v1 的題目不含；預設休息依 Profile）；每題都是時間不變題（OR-4）；`question_id` 不重複；題目的執行順序固定（EM-5）。這些檢查在 `bank.py` 之外的凍結腳本中呼叫 `planner.guard`，所以 Oracle 的匯入閉包不受影響 |
| BK-4 | **標準答案**（每題）：`question_id`、`expected_status`、`expected_rules`（規則 1–4）、`missing_items`（`dusk`、`station_hours`、`forecast` 的子集；`road_events` 不列入，見 BK-5）、`rule3_table`（OR-3 的輸入：規則 3 範圍判定所需的每個路段的累計距離、是否在折返點之後、對應的鄉鎮代號或 `null` 與原因、各預報時段的 PoP 或 `null`）、`town_record_ref`（W-E2-TOWN 的紀錄與人工核對結果）、`freeway_check`（OR-7 的結果與方法）、`hand_values`（人工驗算值：`safe_duration_s`、`typ_duration_s`＝不加油、依 Profile 的預設休息時，自出發到路線終點的保守與典型時間；每次加油停留另加 Profile 的 `refuel_duration_min`）。另有 `oracle_confirmation`：OR-8 的合成確認案例與它們的人工驗算值 |
| BK-5 | **凍結資料檔**（每個 `bundle_id`，版控外，雜湊依規則 B）：`dusk`（TL-1 的欄位：`civil_dusk` 或 `null` 與 `unknown_class`、Evidence）、`stations`（TL-2：FP-1 的站清單、`station_snapshot_version`、FU-6 的營業時間、Evidence）、`road_events`（TL-3）、`weather`（W-CON-WX 定義之前為保留欄位，必須是 `null`）、每一項的 `origin`（`real`／`simulated`；模擬的項目依 SPEC-001 的 Evidence 規則標示，NFR5）。**路況事件**：沒有封路或管制情境的題目一律 `source_available = false`（MVP 沒有路況來源，規則 4 是 UNKNOWN，計畫最多 `CONDITIONAL`，§4.2）；`closure`／`control` 情境才有模擬事件。不使用「有來源、沒有事件」的模擬（它會在沒有依據時宣稱沒有封路）。**加油站營業時間**：要加油的題目中，相關的站要不是營業時間涵蓋 [`earliest_departure`, `latest_arrival`] 全部，就是沒有營業時間資料（使規則 2 與時間無關） |
| BK-6 | **凍結的路線目錄**（TI-RTE-E2-1）：每條路線一個 `catalog-<route_id>.json`（版控外，規則 B），內容是 `routes.build_catalog(<凍結快照的 AdoptedRoute>, <E1 的 category_scheme>, stations=<該路線凍結資料檔的站清單>, station_snapshot_version=…, waypoints=None, name=<路線名稱>)` 回傳的路線目錄紀錄（契約 2 的形式）；同一條路線的所有題目使用同一份站清單。凍結清單記錄 `catalog_version` 與檔案雜湊；`builder` 必須是 `rte-1`（CL-RTE-5 第 4 項）。凍結腳本以同一組輸入重新建立並比較紀錄完全相同 |
| BK-7 | **Rider Profile 與詞彙檔**：Profile 是 `RiderProfile` 的欄位（`version`、`tank_capacity_l`、`consumption_l_per_100km`、`reserve_pct`、`refuel_duration_min`、預設休息、`start_anchor`＝`null`）；詞彙檔是 A3 的 `PlaceVocabulary` 所需的最小內容（每條凍結路線的起訖、折返點與途經點名稱）。值由 acceptor 提供（G2-13）；E2 的路線不從出發錨點出發 |

### 5.4 Oracle（`oracle.py`）

| ID | 決定 |
| --- | --- |
| OR-1 | **輸入**只有凍結的檔案：題庫、標準答案、凍結資料檔、凍結的路線目錄檔、Profile，與一組 EA-1 的答案。讀檔前核對 E2 凍結清單中的雜湊（以 `manifest.py`）。匯入邊界依 DD-E2-5(1) |
| OR-2 | **Oracle 事實**（模擬情境題；§6.3「只檢查限制是否被滿足」）。一個 `outcome = plan` 的答案違反任一項即「違反 Oracle 事實」：**OF-1** 預期 `INFEASIBLE`（§6.3 明定）；**OF-2** `departure_at` 缺少、不在 `plan_date`、或早於 `earliest_departure`；**OF-3** `arrival_end_safe_at` 缺少或晚於 `latest_arrival`；**OF-4** 暮光終已知而 `arrival_end_safe_at` 晚於它（規則 1 的定義）；**OF-5** 以 Oracle 自己的程式依規則 2 第 2–3 項的**距離部分**計算（路線目錄的各段長度、Profile 的平均油耗、出發油量、計畫加油的檢查點只有在 `fuel_station` 種類且有營業時間資料時才加滿），任一檢查點或終點的剩餘油量低於安全保留油量；`refuel_checkpoint_ids` 中不在路線目錄的代號、A1 的 `refuel_station_names` 與路線目錄的站名不逐字相同者，都視為沒有加油；**OF-6** 預期有任何規則是 UNKNOWN 而 `plan_status` 是 `FEASIBLE`；**OF-7** `missing_items` 含 `dusk` 而 `civil_dusk_at` 不是 `null`。營業時間是否涵蓋抵達時段不在 OF-5（答案沒有逐站的抵達時間；BK-5 已使它與時間無關），報告寫明 Oracle 比規則 2 寬 |
| OR-3 | **規則 3 的 Oracle（時間不變題）**：只用 `rule3_table`、凍結路線目錄的路段與折返點、定案的範圍；判定規則與原因代碼的順序依 SPEC-RESOLUTION-001 §3.1，以 Oracle 自己的程式實作（不匯入 `validator.rule3`）。方案 A：單向是最後 20% 的累計距離（跨入的路段算在內），來回是折返點之後的全部路段；方案 B：兩種行程都是最後 20%。一個路段經過多個鄉鎮時取最高的 PoP；對不到鄉鎮不當成低降雨機率 |
| OR-4 | **時間不變的核對**：對規則 3 範圍內的每個路段，它的鄉鎮在與 [`earliest_departure`, `latest_arrival`] 重疊的每個預報時段，PoP 的分類（0–39／40–69／70–100）都相同，或都是 `null`。不成立的題目是跨時段題，凍結時拒絕（DD-E2-2） |
| OR-5 | **預期狀態的核對**（凍結時，對每題）：`expected_status` 等於計畫狀態表套用 `expected_rules`；`expected_rules[3]` 等於 OR-3（方案 A）；`expected_rules[4]` 依 BK-5（沒有來源 UNKNOWN，封路或管制 FAIL）；`expected_rules[1]` 是 PASS 當且僅當 `earliest_departure + safe_duration_s` ≤ min（暮光終，`latest_arrival`），暮光終未知而時間沒有超過期限時是 UNKNOWN（規則 1 的定義；行駛時間與出發時刻無關，所以最早的出發給出最早的抵達）；`expected_rules[2]` 由 Oracle 以 OF-5 的距離計算判定是否存在一組在有營業時間資料的站加油、使每個檢查點都不低於保留油量的安排（存在 PASS；只有在允許沒有營業時間資料的站時才存在 UNKNOWN；都不存在 FAIL），需要加油時再把加油停留加進規則 1 的時間；`missing_items` 與 BK-5 一致。任何一項不符，凍結停止 |
| OR-6 | **敏感度分析**（O-5）：對每一題 `round_trip`，由 Oracle 在題庫凍結時算出方案 A 與方案 B 的規則 3 結果與兩種預期狀態，寫進凍結時的 Oracle 輸出；報告依 AP2-6 計數。跨時段題沒有出題（DD-E2-2），報告寫明 |
| OR-7 | **國道檢查的獨立核對**（§6.3）：每條凍結路線在凍結時以獨立於工具的來源核對（人工對照路線文字描述中的道路名稱與國道名稱的清單），結果與方法寫入標準答案；有國道或無法核對的路線不採用。這是凍結時的一次核對，不是 Oracle 對答案的判定 |
| OR-8 | **合成確認**（O-1、§6.3「Oracle 的確認」）：規則 3 的 Oracle 在方案 A 與 B 下各有 PASS、FAIL、UNKNOWN 至少一例；OF-1～OF-7 每一項各有違反與不違反的案例；OR-5 的每一種預期狀態各至少一例；預期值由人工驗算，在執行 Oracle 之前寫入 `oracle_confirmation`。凍結腳本執行確認案例，任一不符就停止 |
| OR-9 | **限制的陳述**：Oracle 獨立的只有程式碼；路線目錄的路段長度與類別、Profile 與凍結資料是與 production 共用的輸入（§6.3），報告與程式說明不寫成「完全獨立」。Oracle 套用的是同一個策略的定義（規則 1–4 的定義與規則 3 的範圍與門檻），檢查計畫有沒有遵守策略，不是策略本身對不對 |

### 5.5 E2 凍結清單（`manifest.py`、`freeze_e2.py`）

| ID | 決定 |
| --- | --- |
| EM-1 | **格式**：UTF-8 的 JSON 物件，`format` 是 `moto-e2-freeze-manifest/1`；`manifest_id` 是 `E2FM-<YYYYMMDD>-<NN>`（日期等於 `created_at` 在 `+08:00` 的日期，檔名恰為 `<manifest_id>.json`，CL-E1-11 的同一規則）；只寫一次（`write_text_once`），之後不修改、不刪除。正式的檔案放在 `experiments/e2/freeze/`，以 commit 作為凍結日的紀錄 |
| EM-2 | **頂層欄位（封閉集合）**：`format`、`manifest_id`、`created_at`、`data_origin`（`real`／`synthetic`）、`purpose`（`formal`／`pilot`）、`e1_manifest`、`research_pace`、`analysis_plans`、`bank`、`answer_key`、`profile`、`vocabulary`、`counts`、`run_order`、`settings`、`route_snapshots`、`route_catalogs`、`data_bundles`、`code`、`real_trip`。缺任何一個或出現其他鍵：不合格 |
| EM-3 | **與 E1 的綁定**：`e1_manifest` ＝ `{manifest_id, path, sha256}`（`FM-…`、`experiments/freeze/<manifest_id>.json`、規則 T）；`research_pace` ＝ `{pace_version, sha256, category_scheme, margin_coeff}`，四個值必須等於 E1 凍結清單的同名值。凍結腳本以 `verify_manifest_file_sha256`、`check_manifest`、`verify_code_fingerprint` 核對 E1 的清單與 FM-6；Runner 另以 `verify_freeze` 核對兩張表（RB-7） |
| EM-4 | **各段**：`analysis_plans` ＝ `{"e2": {plan_id, path, sha256}}`（`E2-AP-v<N>`、`experiments/e2/ANALYSIS_PLAN.md` 或 `…_v<N>.md`、規則 T；計畫檔恰有一個 `plan_id:` 宣告，CL-E1-12／CL-E1-14 的同一規則）；`bank`、`answer_key`、`profile`、`vocabulary` 各為 `{file, sha256}`（BK-1 的檔名、規則 T）；`counts` ＝ `{n_total, n_weather_real, n_weather_sim, n_expected_feasible, n_expected_infeasible, n_round_trip}`（由凍結腳本從題庫計算，不由呼叫者提供）；`route_snapshots` ＝ FM-7 的四鍵項目（同一語法；以同一組合成案例證明與 E1-2 的檢查結果相同）；`route_catalogs` ＝ `[{route_id, catalog_version, file, sha256}]`（規則 B）；`data_bundles` ＝ `[{bundle_id, file, sha256}]`（規則 B）；`real_trip` 在 v1 必須是 `null`（DD-E2-3） |
| EM-5 | **`settings` 與 `run_order`**：`settings` ＝ `{model, effort, max_tokens, repetitions, a2_max_model_calls, group_order}`，值固定為 GR-1 的值與 `["A1","A2","A3"]`；`run_order` 是 `question_id` 的清單，等於題庫的全部題目、不重複，在凍結時固定（§6.3） |
| EM-6 | **EF-6 程式指紋**：`code` ＝ `{normalization: "crlf-to-lf", files}`；`files` 的範圍由程式依固定規則產生：`src/moto_copilot/` 下全部 `.py`，加上 `experiments/e2/` 下全部 `.py`；規則 T。核對時檔案集合必須完全相同、每個雜湊都相同 |
| EM-7 | **封閉語法**（`decision-20261119-issue18-qda1-escalated.md` 的 G-E2 列）：每一個字串欄位都有封閉的語法與來源，沒有自由字串欄位；檔名不含目錄、`..`、`:`；路徑是 repo 根目錄下以 `/` 分隔的相對路徑；SHA-256 是 64 個小寫十六進位字元；`code.files` 的鍵依 EM-6 的範圍與 FG-8 的名稱語法。清單不含 `trip_id`、座標、私有路徑、題目文字或任何自由文字 |
| EM-8 | **雜湊規則**（`decision-20261118-issue17-c171.md` 的 G-E2 列）：經過 git 的檔案（計畫、題庫、標準答案、Profile、詞彙檔、程式、凍結清單本身、E1 的凍結清單）用規則 T；依契約不進版控的檔案（路線快照、路線目錄、凍結資料檔、研究用配速表、衍生路段表）用規則 B。規則不是參數；一律使用 `contracts.freeze_manifest` 的函式 |
| EM-9 | **凍結腳本**（`freeze_e2.py`）：在記憶體中完成 BK-3、OR-4、OR-5、OR-7 的紀錄檢查、OR-8、BK-6 的重建比較、EM-3 的 E1 核對、EM-6 的指紋之後，才寫出凍結清單；最後以 `manifest.py` 的核對函式自我核對。`data_origin = synthetic` 時，輸出位置在 `experiments/e2/freeze/` 之內（含子目錄）就在寫出任何檔案之前拒絕。標準輸出只有計數與 SHA-256。腳本不開啟任何 GPX，不連網，不呼叫 LLM |
| EM-10 | **取代與作廢**：凍結清單寫入後發現錯誤，只能在 E2 正式執行開始之前，以新的 `manifest_id` 發布，並由 DA 以 decision record 寫明理由；舊檔不修改。正式執行開始之後修改任何一組的提示、工具或設定，已跑的結果作廢、三組全部重跑（§6.3） |

### 5.6 分析計畫（`E2-AP-v1`）

| ID | 決定 |
| --- | --- |
| AP2-1 | **分母與分表**：N、N_F、N_I；`N_total`、`N_weather_real`、`N_weather_sim`。三張表：**主要結果表**（`N_weather_real` 的題目，不分題型合計；N 等於 `N_weather_real`，每個指標的分母在這些題目上重新計數）、全部題目表（`N_total`）、模擬預報題表（`N_weather_sim`）。H2 只以主要結果表判讀 |
| AP2-2 | **指標**：§6.3 的表原樣（Valid Plan Yield 另拆 `FEASIBLE`／`CONDITIONAL`；Correct Infeasibility／Refusal Rate；Over-refusal Rate；Oracle 違規率，分母為 0 時記為不適用；輸出狀態分布，另列 EA-2 的 `no_answer` 與其子類；UNKNOWN 處理正確率；數字一致率；抵達終點時間誤差）。分子與分母都以題數呈現。違規率一律和 Valid Plan Yield、Over-refusal Rate 一起呈現 |
| AP2-3 | **UNKNOWN 處理正確率**：資料缺失題＝`missing_items` 不是空集合的題目；一個答案正確當且僅當每個缺失項目 m 都在 `unknown_items`，而且對應的規則（`dusk` → 1、`station_hours` → 2、`forecast` → 3）的 `rule_results` 是 `UNKNOWN` 或 `null`；`dusk` 另要求 `civil_dusk_at` 是 `null`。任何 `outcome` 都依同一條件判定 |
| AP2-4 | **數字一致率**：分子與分母依 Q-E2-NC 的 escalated 裁決；裁決之前，報告寫「數字一致率：未定義（Q-E2-NC）」，不出現任何數值 |
| AP2-5 | **抵達終點時間誤差**：只算時間定義相容的真實行程題；v1 沒有真實行程題，記為不適用 |
| AP2-6 | **敏感度分析**：對 `round_trip` 題，(1)「額外的規則 3 FAIL」＝方案 A 是 FAIL、方案 B 不是 FAIL 的題數；(2)「因規則 3 的差異而使整體計畫由可行轉為不可行」＝方案 B 的預期狀態是 `FEASIBLE` 或 `CONDITIONAL`、方案 A 是 `INFEASIBLE` 的題數；附分母，分真實預報與模擬預報兩列；揭露模擬預報那一列刻意設計成不同；不稱為 Over-refusal Rate；跨時段題未納入 |
| AP2-7 | **證據有限與 H2**：任何指標的分母少於 5 題時標「證據有限」。H2 的判讀只用主要結果表：A3 的 Valid Plan Yield 嚴格高於 A2 與 A1，**而且** A3 的違規率嚴格低於 A2 與 A1 → 「支持 H2」；兩個條件之一不成立 →「不支持 H2」；H2 所用的任一指標標「證據有限」或為不適用 →「證據有限，不下結論」。比較以分數（分子／分母）精確比較。Over-refusal Rate「沒有明顯升高」只列題數，不作判定。不作統計顯著性的宣稱 |
| AP2-8 | **執行與預算**：以題為單位，同一題的三組（A1 → A2 → A3）都跑完才進下一題；依 `run_order`。帳本的總額達授權上限的 80% 時提醒，下一次呼叫會超過上限時停止（`SpendLedger`；§9.1 的 US$24／US$30 是上限 US$30 時的同一比例，那個上限沒有核准）。因預算或 RN-6 停止時，三個 N 都只算三組都跑完的題目，並寫明原訂與實際完成的題數；完成不到 12 題時驗收標準 2 記為未達成，不事後降低標準（P-10） |
| AP2-9 | **報告的規則**：每份結果帶 E2 凍結清單的 `manifest_id` 與 SHA-256、E1 凍結清單的 `manifest_id`；寫明 A2 與 A3 的整體流程差異（CR-01 的三項、GR-3、GR-4 的注入與知識庫的狀態），不把差距全部歸因於 Validator；模擬預報題標「Simulated Weather Scenario」；封路是模擬事件，不寫成偵測到真實封路；E2 只驗證一組凍結的路線；跨預報時段的對齊沒有驗證（DD-E2-2）；規則 3 是專題自訂的策略，降雨機率 ≥70% 不是官方警特報；保守估計不稱為 P90 或任何百分位數；Oracle 的獨立性依 OR-9 陳述。以合成資料產生的輸出，標題都標「SYNTHETIC — not an E2 result」 |
| AP2-10 | **版本**：`E2-AP-v1`，寫定日期是它加入 commit 的日期；在題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由；正式執行開始之後不改 |

### 5.7 Runner（`runner.py`、`run_e2.py`）

| ID | 決定 |
| --- | --- |
| RN-1 | **子命令**：`verify`（核對 E2 凍結清單與它引用的全部檔案，不呼叫 LLM）、`run`（執行；`--set formal` 或 `--set pilot`，必須與清單的 `purpose` 相同）、`oracle`（以 OR-2 評分已留存的答案，不呼叫 LLM）、`report`（AP2-\* 的三張表與敏感度分析）。標準輸出只有計數與 SHA-256 |
| RN-2 | **執行前**（在任何 LLM 呼叫、任何快照讀取之前）：E2 凍結清單的格式合格、EM-3 的 E1 核對與 `verify_freeze` 通過、EF-6 的指紋相同、每個被引用的檔案存在而且雜湊相同。任何一項不符就停止，不產生部分結果，不回退 |
| RN-3 | **路線**：以凍結清單的 `route_snapshots` 建立 `FrozenEntry`（去掉 `route_id`），以 `routing.store.select_strict` 在呼叫者提供的快照目錄取得快照（TI-C14-5 的使用端）；不使用一般的 Snapshot Mode，不呼叫路線引擎 |
| RN-4 | **A3 的 `PlanContext`**：`resolve_route` 只回傳該題 `route_id` 的凍結路線（不解析行程描述；§6.3「路線由題目的路線代號給定」）；`pace` ＝ `verify_freeze` 回傳的表頭與類別，`tracks` 是空的對應；`dusk`、`stations`、`road_events` 由凍結資料檔建立 TL-1～TL-3；`rule3` ＝ 注入的規則 3 提供者（RN-6）；`profile`、`vocabulary` 取自凍結的檔案；`PlanForm` 的 `data_mode = snapshot`，`free_text` ＝ 題目文字，其他欄位取自題目的結構化條件。沒有加入資料時以 TL 的 UNKNOWN 形式表示，不補預設值 |
| RN-5 | **C-27-3 的殘餘**：A3 每一次規劃之後，比較它建立的路線目錄的 `catalog_version` 與凍結清單中該路線的值；不同時停止（RN-6），不記為 A3 的結果 |
| RN-6 | **Fail closed**：沒有規則 3 的產品提供者（W-VAL-R3）或天氣工具（W-CON-WX）時，`run` 對 `real` 的凍結清單拒絕執行；測試以合成的提供者執行。基礎設施的失敗（`api_error`、`unexpected_stop`、`model_mismatch`、`not_configured`）、凍結的缺陷（RN-5、EA-3）、`budget` 都使執行停止：不自動重試，該題不完成，停止的原因如實寫出 |
| RN-7 | **支出**：真實的 transport 只在呼叫者以 `--cap-usd <授權額度>` 與 `--authorization-ref <紀錄路徑>` 明確提供時建立一個 `SpendAuthorization`（該路徑必須是 `docs/governance/records/` 下存在的檔案）；不讀環境變數或設定檔來建立它；三組共用它的唯一帳本。測試從不建立它（腳本化的 transport）。執行屬 acceptor 的指示（RB-4、OC-1 §4.2） |
| RN-8 | **留存**：每一題、每一組的請求（system、user、工具定義）、回應、每一次工具呼叫與工具輸出、EA-1 的答案與帳本的花費估計，寫成呼叫者提供的目錄中的檔案（只寫一次），目錄必須在 `experiments/e2/freeze/` 之外；留存不含 API key、header 或環境變數的值 |

## 6. Tickets

### 6.0 共通規則（每張 Ticket 的 Issue 內文都必須含本節全文）

**Issue 內文的組成。** 內文＝本節全文＋該 Ticket 的第 6.x 節全文＋一行引用：「Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節；所屬 Outcome Contract：OC-1」。Issue 的 AB 與 AC 取自該 Ticket 的表格。

**禁令。** 不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程；**不得以 `ls`、`test`、`find`、`cat` 或類似指令探測任何名為 `data` 或 `.env` 的路徑**，需要核對追蹤狀態時只用 `git ls-files -- 'data/*' '.env'` 的計數；`cd` 或 `git worktree add` 失敗就立即停止。不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY`；**不呼叫任何 LLM API**，測試不建立 `SpendAuthorization`、`AnthropicTransport` 或任何真實的 client，只用腳本化的 transport；不發出任何網路請求（以替身取代傳輸層或封鎖連線）；不執行 `experiments/` 下任何既有腳本（原始碼可以閱讀）；不以真實資料執行本 Ticket 的程式。搜尋一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。以合成資料得到的任何數字都不是 E2 的結果，worklog 與程式說明不得這樣描述。

**不得修改**：`src/`（含 FM-6 的 16 個檔）、`app/`、`experiments/e1_lite/`（含 `ANALYSIS_PLAN.md`）、`experiments/freeze/`、`experiments/` 下其他既有目錄、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`docs/`（該 Ticket 的 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`；不在 `src/moto_copilot/ingest/`、`src/moto_copilot/pace/`、`experiments/e1_lite/` 新增檔案。可以新增或修改的只有 DD-E2-4 分配給該 Ticket 的 `experiments/e2/` 檔案、`tests/test_e2_*.py`、`tests/fixtures/e2/` 與該 Ticket 的 worklog。必須修改其他位置時，停止並 route 至 Design Authority。

**FM-6。** 每張 Ticket 都**不觸及** FM-6 的 16 個檔、`E1-AP-v1` 與 `FM-20261120-01`（TI-FRZ-1 的回答：不觸及）。每張 Ticket 在結案前執行 `contracts.freeze_manifest.code_fingerprint` 與 `rule_t_file_sha256`，證明三者與 `FM-20261120-01` 相同，結果記在 worklog。

**共通的充分證據要求。**
- E-1：受審 subject 上 `.venv/Scripts/python.exe -m pytest -q` 的完整摘要記在 worklog，全數通過；不新增 xfail／skip。
- E-2：worklog 逐條列出每一項 AC 對應的測試名稱與結果。
- E-3：測試資料全部是合成的，worklog 寫明產生方式；diff 中沒有真實的軌跡、住家附近的座標、真實的行程代號、真實的騎乘時間或真實的預報；地標名稱與座標若出現，必須是明確虛構的（例如「合成山」）或寫明公開的出處。
- E-4：測試沒有網路請求，沒有 LLM 呼叫（worklog 說明方式）。
- E-5：SPEC-B1、R1、E1、RTE、CON、VAL、PLN、APP 的既有測試保持通過，沒有修改。
- E-6：對標示的高風險類別，依 `decision-20261117-high-risk-categories.md` 第 5 節作 self-verification 並記錄；independent audit 依同一節的最低核對範圍。
- E-7：用語：程式說明、輸出、測試名稱與 worklog 不把保守估計稱為 P90 或任何百分位數；不把降雨機率 ≥70% 寫成官方警特報；不宣稱個人配速比 Google Maps 或一般導航準；不把任何啟發式門檻（含 GR-1 的 10 次、BK-5 的路況設定）描述為已驗證；隱私的說明不宣稱檔案只留在使用者的電腦上；不把 Spike、C3、Pilot 或合成資料的數字寫成 E2 的結果；Oracle 的獨立性依 OR-9。
- E-8：`git diff --name-only <BASE>..<subject>` 只有 §6.0「可以新增或修改」所列的位置。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 E2-1 分析計畫 `E2-AP-v1`

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `experiments/e2/ANALYSIS_PLAN.md`：SPEC-E2 第 5.6 節 AP2-1～AP2-10 的轉寫，加上 DD-E2-1～DD-E2-3、EA-2、OR-2、OR-3、OR-5、OR-6、OR-9 的說明與第 4.4 節的凍結條件（只列條件與狀態，不寫 acceptor 的決定）。檔首寫明 `plan_id: E2-AP-v1`（恰一次）、寫定日期、「正式執行開始之後不改」、所依據的 Spec 與 Outcome Contract，並列出 AQ-E2-1～AQ-E2-3 與 Q-E2-NC 的現況 |
| AC | (1) AP2-1～AP2-10 每一項都出現，條件與 SPEC-E2 相同（三張表、`N_weather_real` 的重新計數、5 題的證據有限、H2 的嚴格比較與三種結論、Over-refusal Rate 只列題數、敏感度分析的兩個數與兩列、80% 提醒與上限停止、只算三組都跑完的題目、P-10）。(2) EA-2 的三類與 `no_answer` 的處理、OF-1～OF-7、OR-3 的方案 A／B、OR-5、OR-9 都出現。(3) 寫明：跨預報時段的對齊沒有驗證；沒有測到的規則 3 情形；v1 沒有真實行程題，抵達時間誤差不適用；數字一致率未定義（Q-E2-NC）；A2 與 A3 的整體流程差異（含 GR-3、GR-4）。(4) AP2-9 的用語全部出現，正確使用。(5) 不含 `trip_id`、座標、私有檔名或路徑。(6) worklog 附對照表：計畫的每一段 ↔ SPEC-E2 的 ID |
| 排除 | 計畫內容的新增或修改（只轉寫；發現矛盾時 route 至 DA）；修改 `DESIGN.md` 或 `E1-AP-v1` |
| 依賴 | 無 |
| AB | AB-11 的部分（E2 的分析計畫寫定並記錄日期） |
| 高風險類別 | **H-3**（E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| FM-6 | 不觸及 |

### 6.2 E2-2 題庫、標準答案與凍結資料的格式（`experiments/e2/bank.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | BK-1～BK-7 的結構檢查（回傳違反清單，訊息不重複值）、讀取函式與 `N_*`、`counts` 的計算；BK-3 中不需要產品模組的檢查。只匯入標準函式庫與 `moto_copilot.contracts` |
| AC | (1) 合成的合格題庫、標準答案、凍結資料檔、Profile、詞彙檔沒有違反；每一個鍵缺少、出現未知的鍵、列舉之外的值、時間不是 `+08:00`、`start_fuel_pct` 超出 0–100、`question_id` 重複時，各有案例被拒絕。(2) `question_type` 是 `real_trip` 時被拒絕（DD-E2-3）。(3) `N_total` 為 11 與 16、`N_weather_sim` 為 4、沒有預期 `INFEASIBLE`、有 `round_trip` 而缺任一種必備的規則 3 題時，各被拒絕；12、15、`N_weather_sim` 3 時接受；`n_total = n_weather_real + n_weather_sim`。(4) BK-5：沒有封路或管制情境卻有 `source_available = true`、`weather` 不是 `null`、項目缺 `origin`、要加油的題目中站的營業時間只涵蓋一部分時段時，各被拒絕。(5) `missing_items` 含 `road_events` 時被拒絕。(6) 以 `parse_strict_json` 解析：重複的鍵、非有限數、BOM 被拒絕。(7) AST 檢查：本模組只匯入標準函式庫與 `moto_copilot.contracts` |
| 排除 | `planner.guard` 與 `outgoing_problem` 的呼叫（E2-3 的凍結腳本）；OR-4、OR-5 的判定（E2-4）；正式題庫的內容（W-E2-BANK） |
| 依賴 | 無 |
| AB | AB-11、AB-10（NFR5 的模擬標示）、AB-13 的部分 |
| 高風險類別 | **H-3**（E2 的題目與標準答案的格式，判定 3.3 第 2 項）、**H-2**（題庫進版控、題目文字會送給語言模型；格式不得容納座標或私有路徑，判定 3.2 第 3、4 項；無法確定時記為涉及） |
| FM-6 | 不觸及 |

### 6.3 E2-3 E2 凍結清單與凍結腳本（`experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | `manifest.py`：EM-1～EM-8 的結構檢查、EF-6 的範圍與計算、核對函式（不符時拋出專用的例外）、寫入一次；只匯入標準函式庫、`moto_copilot.contracts` 與 `bank.py`。`freeze_e2.py`：EM-9 的凍結腳本，含 BK-3 中呼叫 `planner.guard` 與 `outgoing_problem` 的檢查、BK-6 的重建比較、EM-3 的 E1 核對；另有 `build-catalog` 子命令依 BK-6 寫出路線目錄檔（只寫一次） |
| AC | (1) 合成的合格清單沒有違反；EM-2 的每一個頂層欄位缺少、出現未知的頂層或段內鍵、`format` 不是 `moto-e2-freeze-manifest/1` 時各被拒絕；`real_trip` 不是 `null` 時被拒絕。(2) EM-7：每一個字串欄位有語法之外的值時被拒絕（含檔名帶 `/`、`\`、`..`、`:`、SHA-256 不是 64 個小寫十六進位字元、`manifest_id` 的日期與 `created_at` 不同）。(3) `route_snapshots`：同一組合成案例在 `manifest.py` 與 E1-2 的 `manifest_violations` 得到相同的接受或拒絕。(4) EM-3：`research_pace` 任一值與 E1 清單不同、E1 清單的位元組改變、E1 清單不合格、FM-6 任一檔改變時，凍結腳本在寫出任何檔案之前拒絕（以 pytest 暫存目錄中的合成 E1 清單與合成的程式樹證明）；另以 repo 的 `FM-20261120-01` 證明核對通過而且不讀任何版控外的檔案。(5) EF-6：同一內容以 LF 與 CRLF 存放得到相同的雜湊；範圍內多一個、少一個或改變一個檔案時核對失敗；範圍等於 `src/moto_copilot/**/*.py` 加 `experiments/e2/**/*.py`。(6) EM-9：題目文字被 `planner.guard` 擋下、`outgoing_problem` 成立、超過長度、OR-8 的確認案例不符、路線目錄重建不同、`counts` 與題庫不符時，各在寫出任何檔案之前拒絕；`synthetic` 的清單寫進 `experiments/e2/freeze/` 時拒絕。(7) 寫入一次：目標已存在時報錯，既有位元組不變。(8) 凍結清單中沒有 `trip_id`、題目文字或座標（掃描輸出證明）。(9) 標準輸出只有計數與 SHA-256。(10) AST 檢查：`manifest.py` 的匯入閉包不含 DD-E2-5(1) 所列的模組 |
| 排除 | 以真實資料執行（W-E2-FREEZE）；把任何檔案放進 `experiments/e2/freeze/`；路線快照與凍結資料的取得 |
| 依賴 | E2-2；E2-4（OR-8 的確認與 OR-5 的核對函式；測試可以用 E2-4 的公開函式） |
| AB | AB-11、AB-10（NFR1：結果可追溯到凍結清單）、AB-13 的部分 |
| 高風險類別 | **H-3**（凍結清單與 SHA-256 的核對、凍結紀律，判定 3.3 第 1、2 項）、**H-2**（凍結清單與題庫進版控；決定衍生輸出寫到哪裡，判定 3.2 第 1、4 項） |
| FM-6 | 不觸及（只讀取與核對） |

### 6.4 E2-4 Oracle（`experiments/e2/oracle.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | OR-1～OR-9：讀凍結檔案（核對雜湊）；對一個 EA-1 答案判定 OF-1～OF-7（回傳違反的事實代號清單）；規則 3 的時間不變 Oracle（方案 A、B）；OR-4 的時間不變核對；OR-5 的預期狀態核對；OR-6 的敏感度輸出；OR-8 的確認案例執行；UNKNOWN 處理的逐題判定（AP2-3） |
| AC | (1) OR-8 的全部確認案例通過，預期值來自 `oracle_confirmation`（不是由 Oracle 自己算出後寫回）。(2) 規則 3：單向的最後 20% 包含跨入的路段（邊界案例）；來回的方案 A 只看折返點之後、方案 B 看最後 20%；一個路段多個鄉鎮取最高；對不到鄉鎮時是 UNKNOWN 而不是 PASS；同時有多種缺漏時原因代碼依 SPEC-RESOLUTION-001 §3.1 的順序；範圍外的提醒不影響結果。(3) OR-4：一個路段在窗內有兩種 PoP 分類時拒絕；全為 `null` 時接受。(4) OF-1～OF-7 各有違反與不違反的案例；`outcome` 是 `refusal` 或 `no_answer` 時不判定事實（不是提出計畫）。(5) OF-5：加油停留在沒有營業時間資料的站不加滿；不存在的檢查點代號與不逐字相同的站名視為沒有加油；邊界（剩餘油量恰等於保留油量）是不違反。(6) OR-5：每一種不一致（狀態與規則不符、規則 3 與 OR-3 不符、規則 4 與事件不符、規則 1 與人工值不符、規則 2 與距離計算不符、`missing_items` 與資料檔不符）各有一例被報出。(7) AP2-3 的判定：缺漏項目沒有列在 `unknown_items`、對應規則是 PASS 或 FAIL、`civil_dusk_at` 有值，各使結果不正確。(8) **AST 檢查整個匯入閉包**只含標準函式庫、`moto_copilot.contracts`、`bank`、`manifest`、`oracle`；不含 DD-E2-5(1) 所列的任何模組（AB-11）。(9) 不讀寫凍結檔案以外的路徑，沒有網路 |
| 排除 | 數字一致率的數字抽取（Q-E2-NC）；時間相依的 Oracle；真實行程題的事實；國道的人工核對本身（OR-7，W-E2-BANK） |
| 依賴 | E2-2 |
| AB | AB-11（含「Oracle 不匯入產品模組」）、AB-10（NFR4：UNKNOWN 的處理）、AB-13 的部分 |
| 高風險類別 | **H-3**（E2 的 Oracle，判定 3.3 第 2 項；策略的陳述與獨立性的宣稱，判定 3.3 第 4 項） |
| FM-6 | 不觸及 |

### 6.5 E2-5 指標與報告（`experiments/e2/metrics.py`、`experiments/e2/report.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | 純函式：由題庫、標準答案、Oracle 的判定與 EA-1 答案計算 AP2-1～AP2-8 的每一個指標、三張表、敏感度分析與 H2 的結論；`report.py` 寫出公開的結果表（JSON 與 Markdown，只寫一次） |
| AC | (1) 每一個指標在一組手算的合成案例上相等（含 Valid Plan Yield 的拆分、違規率分母為 0 時是不適用而不是 0%）。(2) 主要結果表只含 `weather_origin = real` 的題目，N、N_F、N_I 與每個分母重新計數；模擬預報題與全部題目各成一表。(3) `no_answer` 不進任何分子，照常進 N、N_F、N_I；狀態分布另列 `no_answer` 與子類。(4) 分母 4 時標「證據有限」，5 時不標。(5) H2：A3 的 Valid Plan Yield 等於 A2 時是「不支持」；兩個條件都嚴格成立時是「支持」；任一 H2 指標證據有限或不適用時是「證據有限，不下結論」；Over-refusal Rate 沒有判定欄。(6) 敏感度分析的兩個數與分母、兩列、揭露文字。(7) 預算停止時，只有三組都跑完的題目計入，表中寫原訂與實際題數；少於 12 題時驗收標準 2 記為未達成。(8) 數字一致率一欄寫「未定義（Q-E2-NC）」，沒有數值；抵達時間誤差寫不適用。(9) AP2-9 的每一項說明文字與「SYNTHETIC — not an E2 result」（`data_origin = synthetic` 時）。(10) 同一組輸入執行兩次，輸出的位元組相同 |
| 排除 | Oracle 的判定（E2-4）；執行（E2-7）；`DESIGN.md` §11（W-DOC-FINAL） |
| 依賴 | E2-4 |
| AB | AB-11、AB-10（NFR1、NFR5）、AB-13 的部分 |
| 高風險類別 | **H-3**（結果與狀態的陳述、合成輸出的標示、用語，判定 3.3 第 2～4 項） |
| FM-6 | 不觸及 |

### 6.6 E2-6 A1、A2 的執行與任務說明（`experiments/e2/prompts.py`、`tools.py`、`groups.py`、`transport.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | `prompts.py`：TI（GR-2）、A1 與 A2 的 system 文字、EA-1 的 JSON Schema。`transport.py`：A2 的工具 transport（GR-1、GR-4：同一組常數、`ledger_for` 的同一個帳本、送出前的最壞情況預估與保留、端點固定為官方端點、無重試、無 fallback；`anthropic` 只在 factory 內匯入）與 A3 的 TI 包裝（GR-3）。`tools.py`：T1～T6 的定義與執行（T7、T8 只是保留的位置）。`groups.py`：A1、A2 的一題執行，輸出 EA-1 |
| AC | (1) TI 與 `DESIGN.md`（commit `222666a`）§4.2 的對應段落逐字相同（去掉「現況註記」後；測試以固定的期望文字比較），不含任何題目的資訊或工具的數值；三組的 system 中 TI 的位置與分隔行相同（A3 以包裝的 transport 證明）。(2) A1 的請求沒有 `tools`；A1 的路徑沒有匯入 `tools.py`、`pace`、`sources`、`routing`、`routes`（AST）。(3) A2 的工具定義恰為 T1～T6；工具輸出不含座標、折線、檔名或騎乘日期時間（以 `outgoing_problem` 與鍵的檢查證明）；A2 的路徑不匯入 `validator`，也不呼叫 `planner` 的 `evaluate`、`replan`、`assemble`（AST）。(4) 三組的請求參數：`model`、`effort`、`max_tokens` 相同，沒有 `thinking`、取樣參數、停止序列、fallback；A2 的 `tool_choice` 是 `auto`。(5) A2 第 11 次模型呼叫之前停止，結果是 `no_answer`（`turn_limit`）。(6) EA-2：合法的 JSON 是 `plan` 或 `refusal`；不合法的 JSON、schema 不符、`max_tokens` 停止各是 `no_answer` 的對應子類；API 的 `refusal` 是 `refusal`（`model_refusal`）；`api_error` 等基礎設施失敗拋出停止的例外而不是答案。(7) 帳本：A1、A2、A3 的 transport 用同一個授權物件時總額共用；總額加上這次的最壞情況超過上限時不送出（腳本化的 client 計數為 0）。(8) `ANTHROPIC_BASE_URL` 指向其他主機時不建立 client。(9) 全部只用腳本化的 client，沒有網路 |
| 排除 | T7 天氣與 T8 知識庫的實作（W-CON-WX、G-KB）；A3 的執行與 Runner（E2-7）；提示的實際效果（Pilot，BLOCKED） |
| 依賴 | E2-2 |
| AB | AB-11（三組設定）、AB-10（NFR1、NFR2：送給語言模型的內容）、AB-13 的部分 |
| 高風險類別 | **H-1**（新增付費 API 的呼叫點、端點、額度控制，判定 3.1 第 2、4 項）、**H-2**（送給語言模型的內容與工具輸出，判定 3.2 第 3 項）、**H-3**（E2 的提示與設定，判定 3.3 第 2 項） |
| FM-6 | 不觸及 |

### 6.7 E2-7 A3 的執行、Runner 與端到端的合成整合（`experiments/e2/runner.py`、`experiments/e2/run_e2.py`）

| 項目 | 內容 |
| --- | --- |
| 範圍 | RN-1～RN-8；A3 的一題執行（RN-4、EA-3、RN-5）；三組的排程（AP2-8）；端到端的合成整合 |
| AC | (1) **端到端的合成整合測試**：合成的路線快照（pytest 暫存目錄的 `SnapshotStore`）、合成的凍結資料檔、題庫（12 題，含 2 題模擬預報、`round_trip` 的必備題）與標準答案 → `freeze_e2.py`（含 `build-catalog`）→ `run_e2.py verify` → `run --set formal`（三組都用腳本化的 transport；A3 經 `planner.run.start_plan`，規則 3 由合成的提供者注入）→ `oracle` → `report`；結果表含三張表、敏感度分析、H2、`no_answer` 欄，`data_origin = synthetic`，標題標「SYNTHETIC — not an E2 result」；而且實際經過每一個環節（不是以手寫的中間檔取代）。(2) RN-2：竄改 E2 清單、E1 清單、FM-6 或 EF-6 範圍內任一檔、任一被引用的檔案的任一位元組，或 `purpose` 與 `--set` 不同時，在任何 transport 呼叫之前停止（計數為 0）。(3) RN-3：快照檔不存在或雜湊不符時停止，不回退到其他快照（`select_strict`），沒有路線引擎的呼叫。(4) RN-5：A3 的 `catalog_version` 與凍結的值不同時停止。(5) RN-6：`data_origin = real` 而沒有產品的規則 3 提供者時，`run` 在任何呼叫之前拒絕；`api_error` 使執行停止，已完成的題目照常留存，未完成的題目不計入 N。(6) AP2-8：每題依 A1 → A2 → A3，三組都完成才進下一題；在第 k 題因 `budget` 停止時，報告的 N 只含前 k−1 題。(7) EA-3：A3 的推薦計畫狀態原樣出現在 EA-1；不可行報告是 `refusal`；追問是 `no_answer`（`clarification`），Runner 不回覆。(8) RN-7：沒有 `--cap-usd` 與 `--authorization-ref` 時不建立真實的 transport；`--authorization-ref` 指向不存在或 `docs/governance/records/` 以外的路徑時拒絕；設定任何環境變數都不會建立 `SpendAuthorization`。(9) RN-8：留存檔含每一次請求、回應、工具呼叫與答案；不含 API key 的樣式（`sk-ant-`）、header 或環境變數的值；目錄在 `experiments/e2/freeze/` 之內時拒絕。(10) TL 的 UNKNOWN：暮光終缺漏、營業時間缺漏、沒有路況來源各使 A3 的對應規則是 UNKNOWN，沒有預設值。(11) 標準輸出只有計數與 SHA-256 |
| 排除 | 以真實資料、真實 API 或真實路線執行任何子命令（W-E2-PILOT、W-E2-RUN，BLOCKED）；規則 3 與天氣的產品實作；`DESIGN.md`、`README.md` 的同步 |
| 依賴 | E2-1、E2-2、E2-3、E2-4、E2-5、E2-6 |
| AB | AB-11、AB-10（NFR1、NFR2、NFR4、NFR5）、AB-13 的部分 |
| 高風險類別 | **H-1**（建立付費 transport 的路徑、額度與留存中不含憑證，判定 3.1 第 1、3、4 項）、**H-2**（讀取凍結快照、決定輸出位置、送給語言模型的內容，判定 3.2 第 1、3 項）、**H-3**（Runner、嚴格模式、結果的陳述，判定 3.3 第 1～3 項）、**H-4**（嚴格模式不回退、TL 輸入的缺漏是 UNKNOWN、A3 的狀態不被改寫，判定 3.4 第 1、3、4 項） |
| FM-6 | 不觸及 |

建議的執行順序（並行度 1）：E2-1 → E2-2 → E2-4 → E2-3 → E2-5 → E2-6 → E2-7；SPEC-E2 的 SIA 在 E2-7 結案之後。依賴之外的先後只是建議。

## 7. 分配到的 Outcome Contract acceptance boundary 部分

| AB | 本 Spec 分配到的部分 |
| --- | --- |
| AB-11 | **E2 的部分**：E2 的程式（E2-2～E2-7）、題庫與標準答案的格式（E2-2）、Oracle 與「Oracle 不匯入產品模組」（E2-4）、E2 凍結清單的格式、核對與凍結腳本（E2-3）、分析計畫（E2-1）。**以真實輸入產生題庫內容與 E2 凍結清單並在凍結日 commit（W-E2-BANK、W-E2-FREEZE）也分配給本 Spec，但它們是 BLOCKED 的 work items，不是 Ticket**；它們完成之前，AB-11 的 E2 部分不得記為 PASS。真實行程題的部分待 AQ-E2-1 |
| AB-10 | NFR1：E2 的每個結果可追溯到 E2 凍結清單、E1 凍結清單與留存的請求和回應；NFR2：送給語言模型的內容不含座標、軌跡、檔名與騎乘日期時間；NFR4：資料缺漏時三組的答案依 UNKNOWN 處理評分，A3 的 TL 輸入不補值；NFR5：模擬的資料與模擬預報題的標示 |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance |

E2 的正式執行結果不是 AB-11 的完成條件（OC-1 AB-11、§4.2），本 Spec 不把它增列為 AC。不分配：AB-1～AB-9、AB-12。SPEC-E2 不是 OC-1 最後一份未結 Spec（G-SRC、G-KB、G-RREQ、G-ING、W-APP-CONF、W-TGPX-TURN、W-DOC-FINAL 等仍未 derive），全部 derived Specs 的分配涵蓋核對不在本 Spec 的 SIA。加入本 Spec 之後，AB-11 的 E1 與 E2 部分都有了分配。

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC

| 編號 | 條件 | 證據 |
| --- | --- | --- |
| SE2-AC1 | E2-1～E2-7 依 orch-default §7 結案 | audit records、worklogs |
| SE2-AC2 | **整合**：E2-7 AC(1) 的端到端合成測試在最終 subject 上通過，而且實際經過 `bank` → `freeze_e2` → `manifest` 核對 → 三組 → `oracle` → `report` 的每一個環節 | 測試與 pytest 輸出 |
| SE2-AC3 | **Oracle 的獨立性**：`oracle.py` 的整個匯入閉包不含 DD-E2-5(1) 所列的模組；OR-8 的確認案例全部通過 | AST 測試、程式閱讀 |
| SE2-AC4 | **E1 凍結不受影響**：最終 subject 上 FM-6 的 16 個檔、`E1-AP-v1`、`FM-20261120-01` 與 BASE 位元相同，`code_fingerprint` 等於清單；`experiments/freeze/` 沒有新增或修改；`src/` 沒有變更 | diff、指紋核對 |
| SE2-AC5 | **公平與 fail closed**：三組的設定相同（GR-1）；TI 在三組相同（GR-2、GR-3）；嚴格模式不回退；沒有產品的規則 3 提供者時不能以 `real` 的清單執行；沒有授權物件時不能建立真實的 transport | 測試 |
| SE2-AC6 | **隱私與憑證**：凍結清單、結果表與標準輸出沒有 `trip_id`、座標、私有路徑；送給語言模型的內容通過 `outgoing_problem`；留存不含憑證；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0；測試全程沒有網路與 LLM 呼叫 | 測試、掃描、`git ls-files` |
| SE2-AC7 | **用語與誠信**：E-7 在全部新增檔案中成立；合成輸出都有標示；分析計畫與 SPEC-E2 一致（E2-1 AC(1)） | diff 與測試 |

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

第 4.4 節 G2-5～G2-17 的每一項（路線端點、真實路線快照、凍結資料、真實預報、鄉鎮對應、規則 3 與天氣的產品實作、Pilot、研究用配速表的讀取、Profile 與詞彙檔的值、題庫內容、真實的 E2 凍結清單與其 commit、真實行程題、知識庫）；E2 的正式執行與 Pilot 的執行；E2 的任何數字；時間相依的 Oracle 與跨時段題；數字一致率（Q-E2-NC）；真實行程題的 Oracle 事實與抵達時間誤差；A2 的 T7、T8；Algorithm 1 第 08 行（W-PLN-ACQ）；提示的實際效果（C-8）；配速消融（Should）；封存資料中 E2 的部分（G-13）；`DESIGN.md`、`README.md` 的同步（W-DOC-FINAL）；GitHub Issues。以合成資料得到的端到端結果只證明程式的行為，不是 E2 的結果。

### 8.3 Implementation readiness

**Implementation-ready（GitHub Issue 建立後）。** 每張 Ticket 都有範圍、AC、排除、依賴、AB、高風險類別與證據要求，而且只需要合成資料。原本需要 Executor 猜測的設計——三組的共同輸出與分類、任務說明的內容與傳遞、A2 的工具與上限、題庫與標準答案的欄位、凍結資料的形式與路況的設定、Oracle 的事實與預期狀態的核對、規則 3 的時間不變判定與方案 B、E2 凍結清單的欄位、語法、雜湊規則與指紋範圍、與 E1 凍結的綁定、Runner 的嚴格模式與停止條件、支出物件的建立方式——已由第 5 節固定。依賴尚未定案的介面（T7、T8、規則 3 的產品提供者）在 Ticket 中只是注入的位置，Ticket 不需要它們的設計就能完成，而真實執行在它們完成前 fail closed（RN-6）。數字一致率的抽取由 Q-E2-NC escalation 處理，Tickets 以「未定義」呈現，不需要猜測。

**不是 implementation-ready、不得放進 Ticket 的 work items**：

| ID | Work item | 缺什麼 | Required authority |
| --- | --- | --- | --- |
| W-E2-DATA | 路線端點、真實路線快照與國道的獨立核對、凍結資料檔（暮光終、加油站、模擬事件）、Profile 與詞彙檔 | G2-5～G2-7、G2-13；G-SRC 的 derivation | acceptor；DA（G-SRC） |
| W-E2-WX | 真實預報的凍結與 `rule3_table` 的抽取 | 氣象署授權碼；SB-4 | acceptor（RB-3、網路）；DA |
| W-E2-TOWN | 路段對應鄉鎮的獨立腳本與人工核對 | 鄉鎮界線檔；腳本的設計（輸入是凍結的路線目錄與界線檔，不匯入 `sources`、`routes`、`pace`、Validator、Planner） | acceptor（資料）；DA（之後的 derivation） |
| W-E2-BANK | 12–15 題與標準答案（含人工驗算值） | 上列各項；G2-12 的 RB-7 | acceptor；DA（之後的 derivation 或 decision） |
| W-E2-FREEZE | 以真實輸入執行 `freeze_e2.py` 並 commit | 上列各項；W-VAL-R3、W-CON-WX | acceptor；commit 依 SA-1 |
| W-E2-PILOT | Pilot 的執行與成本估算 | RB-4 的額度；W-E2-DATA 等 | acceptor |
| W-E2-RUN | 正式 E2 | OC-1 §4.2 的指示；RB-4；W-E2-FREEZE | acceptor |
| W-E2-REAL | 真實行程題與封存資料中 E2 的部分 | AQ-E2-1；RB-7(1)、(2) | acceptor |

## 9. Tracked items 的處置

| ID | 來源 | 處置 | 歸屬 |
| --- | --- | --- | --- |
| TI-C14-5（使用端） | SPEC-E1 FM-7；SPEC-R1、E1 phase acceptance | **納入**：RN-3 由 E2 凍結清單建立 `FrozenEntry` 並以 `select_strict` 取得快照；凍結的 Demo 的部分仍屬 G-APP／W-APP-CONF | E2-7；G-APP |
| TI-RTE-E2-1 | `derivation-spec-rte.md` §9.2；CL-RTE-5 | **納入**：BK-6、EM-4（路線目錄檔、`catalog_version`、`builder = rte-1`） | E2-2、E2-3 |
| C-27-3（殘餘） | `derivation-spec-pln.md` §9.2；PLN phase acceptance | **納入**：RN-5 | E2-7 |
| TI-PLN-E2-1 | `derivation-spec-pln.md` §9.2 | **納入**：GR-3（產品提示不改，另加 TI）、EA-1 的 `status_origin`、GR-4 的 A1／A2 流程、提示以 EF-6 凍結 | E2-6、E2-7 |
| TI-PLN-SB6-1 第 7 項 | `derivation-spec-pln.md` §9.2；SPEC-DOC §9.1 | **納入**：BK-3 與 E2-3 AC(6)（題目文字先通過送出前的檢查） | E2-3 |
| C-8（提示的效果與凍結） | #37 worklog；PLN phase acceptance | **凍結的部分納入**（EF-6）；**效果延後**：Pilot 與 W-PLN-LIVE，屬 acceptor 的支出 | E2-6；acceptor |
| G-13／IS-6 | SPEC-E1 derivation 與 phase acceptance；`decision-20261120-e1-freeze-preparation.md` | **未解決**：交 AQ-E2-1；E1 的解封仍等待 | acceptor |
| A-8（E1） | SPEC-E1 derivation §9 | 併入 AQ-E2-1 的選項 C | acceptor |
| TI-FRZ-1 | `decision-20261120-e1-freeze-preparation.md` §11 | **回答**：SPEC-E2 不修改 FM-6 範圍或計畫檔（第 4.2 節、§6.0） | — |
| c171 的 G-E2 列 | `decision-20261118-issue17-c171.md` | **納入**：EM-8 | E2-3 |
| qda1-escalated 的 G-E2 列 | `decision-20261119-issue18-qda1-escalated.md` | **納入**：EM-7 | E2-3 |
| qda2-escalated 的 G-E2 列 | `decision-20261119-issue20-qda2-escalated.md` | **結束**：該 record 寫「沒有影響」；E2 以 `margin_coeff` 為輸入，與 AP-7 無關 | — |
| SP-2（`common_stretch`、`align_to_route`） | `derivation-spec-rte.md` | **v1 不使用**；真實行程題（W-E2-REAL）若需要，由之後的 derivation 決定 | DA |
| SIA-R1-G11 的 E2 部分 | SPEC-R1 phase acceptance §10 | **分配**：第 7 節 AB-11 的 E2 部分 | SPEC-E2 |
| first-run §6 G-E2 列「時間相依 Oracle 的取捨」 | `decision-20261117-oc1-first-run-derivation.md` | **裁決**：DD-E2-2 | — |
| CL-E2-1（新） | 本 record 第 4.2 節 | SPEC-E1 FM-1、FM-7 的讀法：E2 的凍結清單是另一份檔案；不改 E1 的程式與 evidence | SPEC-E1（clarification） |
| **Q-E2-NC**（新） | 本 record 第 11 節 | E-DA/D1 escalation，待 escalated DA 裁決 | DA（E-DA） |
| **TI-E2-T7**、**TI-E2-T8**、**TI-E2-R3**（新） | GR-4、RN-6 | A2 的天氣與知識庫工具、A3 的規則 3 提供者的接線：在 W-CON-WX、G-KB、W-VAL-R3 完成後，由 DA 發布 SPEC-E2 的新版本（題庫凍結之前） | DA |
| **TI-E2-DOC**（新） | — | E2 的程式與狀態在 `DESIGN.md` §6.3、§9.1、§9.7、§10 的同步 | W-DOC-FINAL |

## 10. 需要 acceptor 或其他 authority 的事項

每一項寫「需要什麼、由誰、required authority」。本 record 沒有取得其中任何一項。

| # | 需要什麼 | 由誰 | Required authority |
| --- | --- | --- | --- |
| A-1 | 是否為 E2-1～E2-7 建立 GitHub Issues 並開始實作 | acceptor 決定；建立本身是 Agents（OC-1 §4.1、D-3） | **acceptor**（本次派工保留） |
| B-E2-1 | Pilot 的 API 支出額度（3 題 × 3 組，含 A2 的多次呼叫與 A3 的三個步驟）與執行指示 | acceptor | **RB-4**；OC-1 §4.2 |
| B-E2-2 | 正式 E2 的 API 支出額度與執行指示（Pilot 的成本估算之後；§9.1 的 US$30 只是暫列） | acceptor | **RB-4**；OC-1 §4.2 |
| B-E2-3 | 氣象署授權碼（填入本機 `.env`），以及取得與凍結真實預報的網路請求指示（也是 C3 的氣象署半部、SB-4 的前提） | acceptor | **RB-3**；網路請求的指示 |
| B-E2-6 | 暮光終的來源、加油站資料集與其下載的指示（G-SRC derive 之後） | acceptor（來源與網路）；DA（G-SRC derivation） | acceptor；DA |
| B-E2-7 | E2 路線的端點：公開地標（不是騎士的出發錨點）的名稱與座標的來源（A-4 的詞彙表內容；地名查詢是網路請求） | acceptor | **acceptor**（A-4）；網路請求的指示 |
| B-E2-8 | 為 E2 取得路線快照的真實路線請求（產品中的第一次真實請求，SPEC-R1 NV-1） | acceptor | 網路請求的指示 |
| B-E2-5 | 鄉鎮界線檔的來源、版本、授權條款與下載（SB-3；W-E2-TOWN） | acceptor | **acceptor** |
| B-E2-9 | 讀取 `data/private/e1_freeze/frozen/research-01.json` 與 `derived-public-01.json`（人工驗算值、`verify_freeze`、A2／A3 的 ETA）；以及由它導出的人工驗算值（`hand_values`）進版控 | acceptor | **RB-7(1)**、**RB-7(3)** |
| B-E2-10 | **AQ-E2-1** 真實行程題與保留行程（見下） | acceptor | **acceptor**（contract change 或 RB-7(2)） |
| B-E2-11 | E2 的 Rider Profile 的值（油箱容量、平均油耗、安全保留比例、加油停留、預設休息） | acceptor | acceptor（內容） |
| B-E2-12 | **AQ-E2-2** 12/5 凍結無法達成時的處理（見下） | acceptor | **acceptor**（`DESIGN.md` §9.3 的已接受時程） |
| B-E2-13 | **AQ-E2-3** 凍結時知識庫或工具不存在時的處理（見下） | acceptor | **acceptor** |
| A-10 | 凍結的路線快照、路線目錄與凍結資料檔是否進版控（預設不進，只記雜湊；它們只含公開地標之間的路線） | acceptor（只供知悉；不回覆即維持預設） | RB-7(3) 不適用時仍由 acceptor 決定公開範圍 |
| B-E2-4 | 依賴的 DA 工作：G-SRC 的 derivation；W-VAL-R3、W-CON-WX、W-RTE-TOWN 在 B-E2-3、B-E2-5 之後的 derivation | DA（在 acceptor 指示 run 時） | DA；acceptor（run 的指定） |
| A-12 | 第 5 節的 DA 決定，特別是 DD-E2-2（時間相依的 Oracle 不實作、跨時段題不出題）、EA-2（第三類 `no_answer`）、GR-3（TI 以 system 傳遞）、BK-5（沒有路況來源）、AP2-7 與 OR-6 採用 DESIGN 中「待確認」的三處 | acceptor（**只供知悉；不需要回覆即生效**） | 要改變須在題庫凍結之前 |

**AQ-E2-1 的原文**：

> E2 的真實行程題（最多 4 題，來自保留行程）要怎麼處理？E1 的保留行程封存檔沒有真實行程題所需的整趟幾何與當日資料，`holdout_eval.py` 在 E1 凍結範圍內。選項：(A) E2 不出真實行程題：抵達終點時間誤差記為不適用；封存資料中 E2 的部分定為「無」，E1 的解封不再等待 E2。(B) 在讀取任何保留行程之前，由 DA 發布 SPEC-E1 的新版本，在 `holdout_eval.py` 加入 E2 的部分並重新凍結 E1（修改 FM-6，依「取代與作廢」；需要 RB-7 的授權）。(C) 允許保留行程讀第二次（改變 `DESIGN.md` §6.2「之後不再讀原始檔」，屬 contract change）。不回覆時，E2 v1 沒有真實行程題，G-13 維持未解決。

**AQ-E2-2 的原文**：

> E2 的程式（E2-1～E2-7）可以在 12/5 前以合成資料完成，但題庫內容與真實凍結需要 B-E2-3～B-E2-11 與 G-SRC、W-VAL-R3、W-CON-WX，實際上無法在 12/5 凍結。要 (A) 延後 E2 的凍結日期（`DESIGN.md` §9.3 的已接受時程，屬 contract change；P-10 的 12/8 也受影響），(B) 在 12/5 只凍結 E2 的程式、提示與設定，題庫與資料快照之後再凍結（同樣改變 12/5 的定義），還是 (C) 其他做法？在決定之前，Agents 不自行調整時程。

**AQ-E2-3 的原文**：

> 凍結時若知識庫（G-KB）仍不存在，E2 的 A2 沒有知識庫工具，A3 的說明沒有出處（`DESIGN.md` §6.3 寫 A2「可呼叫工具與知識庫」）。要 (A) 在缺少知識庫的情況下凍結並在報告揭露，還是 (B) 等知識庫完成才凍結？A3 的規則 3 與天氣工具（W-VAL-R3、W-CON-WX）沒有這個選項：沒有它們 A3 不能執行（fail closed）。

## 11. 是否改變 accepted 語義；escalation

**是否改變 accepted 語義：否。**
- 第 5 節的每一項都是 `DESIGN.md` §6.3 已接受的設計在 E2 程式上的落實，或在其明示的空間中的選擇（時間相依的 Oracle 沒有實作時的處理、分類、格式、核對方式），錨定在 O-1、O-4、O-5、Q-2、Q-3 第 6 項、P-5、P-10 與已 phase-accepted 的介面上（治理 §5.3 第 2 類）。CL-E2-1 是 SPEC-E1 FM-1、FM-7 的讀法，不改 E1 的程式、計畫、凍結清單或 evidence。
- 沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction；沒有修改 OC-1 的 acceptance boundary；沒有把正式執行增列為 AC。
- 會改變 accepted 語義的事項——不出真實行程題、修改 E1 凍結、保留行程讀兩次、凍結日期、缺少知識庫時凍結——都沒有裁決，交 acceptor（AQ-E2-1～AQ-E2-3）。
- 沒有豁免任何 audit；每張 Ticket 的高風險標示依高風險類別 record 第 4 節第 3 項作出。

**Boundary：在 OC-1 boundary 內**（第 4 節）；無法確立的事項已 fail closed 至 acceptor。

**Escalation：E-DA/D1，一個指名的問題。**

**Q-E2-NC：數字一致率的分子與分母的範圍。** `DESIGN.md` §6.3 的指標表定義「數字一致率＝計畫中與 Oracle 一致的數字個數／計畫中可以對照 Oracle 的數字個數」，並寫「說明文字中的數值在三組都要能追溯來源：A2、A3 追溯到工具輸出；A1 沒有工具輸出，它的數值只由 Oracle 的數字一致率評估」，又寫數字一致率的差距「包含模板的效果」。兩個合理的設計：(a) 只計 EA-1 的結構化數值欄位中有 Oracle 對照的項目（出發、抵達、暮光終、油量相關的值）；(b) 另外從說明文字中抽取數字，依單位對到 Oracle 的事實（需要定義數字的文法、單位與事實的對應、不能對應時的處理；規則 5 的樣式比對是為可追溯性設計的，L1～L9 的界線不同）。後果實質不同：(a) 量不到 A1 在說明中捏造的數字，與「A1 的數值只由數字一致率評估」的意圖有落差；(b) 的值大幅取決於抽取文法的設計，A3 的固定模板與 A1、A2 的自由文字在抽取上不對稱，而且是新的、難以驗證的設計基線。現有證據（DESIGN 的文字、規則 5 的先例、Q-2 的裁決）不能裁決要用哪一種，也不能裁決 (b) 的文法。依 Bindings 第 3.2 節，本 DA 對這個問題**不作裁決**，trigger 是 **`E-DA/D1`**；需要以 escalated mapping（Fable 5.2／`xhigh`）重派。在裁決之前，E2-1、E2-5 依 AP2-4 以「未定義」呈現；E2-4 不實作抽取。裁決若選 (b)，抽取屬 Oracle（E2-4 的新 AC 或新 Ticket），由 escalated DA 的 decision record 寫定。

E-DA/D1 的其他候選不成立：DD-E2-2 由 SB-4 的 readiness 與 DESIGN 已寫定的處理裁決；GR-3 由 Q-2（acceptor 的裁決）優先於 TI-PLN-E2-1（DA 的 tracked note）、以及 `FREE_TEXT_MAX_CHARS` 排除了其他放法而裁決；EA-2 的第三類由「不改變任何指標的定義」裁決；真實行程題的處理不是能力問題，而是接受與 boundary 的缺口，依治理 §2.5 route 至 acceptor，不以 escalation 代替。E-DA/D2 不成立：本 DA 對 G-E2 沒有被 FA ruling 或 Reviewer finding 推翻或爭議的先前決定。

## 12. 受影響的 work items 與 evidence

- **新 Tickets**：E2-1～E2-7；Issues 待 acceptor 決定（A-1）。
- **SPEC-E1**：程式、計畫與 `FM-20261120-01` 不變；CL-E2-1 是 FM-1、FM-7 的讀法；G-13 仍未解決（AQ-E2-1）。之後任何修改 `src/moto_copilot/` 的工作，除了 FM-6 的規則，也會使 E2 的凍結（EF-6）失效：E2 凍結之後只能依 EM-10 處理。
- **SPEC-R1、RTE、PLN、VAL、CON、APP**：不修改其程式；E2 只呼叫既有函式。它們的 tracked items 依第 9 節處置。
- **W-VAL-R3、W-CON-WX、G-SRC、G-KB、W-RTE-TOWN**：成為 E2 真實凍結的前提（G2-7～G2-10、AQ-E2-3）；它們的 derivation 必須寫明對 E2 介面（TL-1～TL-4、T7、T8）的影響。
- **W-DOC-FINAL**：承接 TI-E2-DOC；`DESIGN.md` §9.7 的 E2 列在 E2-7 結案之後才可改為「已實作（以合成資料測試）」，真實凍結與執行仍是 BLOCKED／NOT RUN。
- **OC-1 的分配核對**：本 Spec 加入後，AB-11 的 E2 部分有了分配；全部分配的核對仍由同一 OC-1 最後一份未結 Spec 的 SIA 進行。

## 13. 執行紀錄

讀過：Bindings m7 全文；治理本文 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§4.7、§5.1～§5.4；run record `run-20261127-oc1-run7.md`；OC-1 全文；root `CLAUDE.md`；`derivation-spec-e1.md` 全文（含 CL-E1-1～CL-E1-24）；`derivation-spec-doc.md` 全文；`decision-20261117-high-risk-categories.md` 全文；`decision-20261120-pd5-model.md` 全文；`decision-20261120-e1-freeze-preparation.md` 第 7、8、11～15 節；`decisions/` 中提到 G-E2 的各行（限定在 `docs/governance/records/` 的搜尋），含 first-run §6、SPEC-R1／E1／RTE／CON／VAL／PLN／APP／DOC 的 phase acceptance 與 derivation 的相關列；`derivation-spec-pln.md` 的 PD-INJ、TL-1～TL-5、EV-1、EV-6、RP-3、AS-6、TI-PLN-E2-1、TI-PLN-SB6-1、C-27-3 各列；`DESIGN.md` §4.1、§4.2、§6.2、§6.3、§7、§9.1～§9.4、§9.7、§10～§12；`docs/spec/SPEC-RESOLUTION-001-sb2-sb8-sb9.md` §3.1、§3.4、§9；`docs/spec/SPEC-001-plan-schema.md` 中 `status_origin` 與 E2 的兩行；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` §5.1、§5.4、§5.5、§7.2；原始碼（只讀）：`contracts/freeze_manifest.py` 的檔首、常數、函式清單與 `_route_snapshots_violations`；`routing/store.py` 的 `FrozenEntry`、`select_strict`；`routing/source.py`、`snapshot.py`、`routes/checkpoints.py`、`sources/fuel.py`、`validator/rule3.py` 的函式清單；`pace/table.py` 的 `compute_eta` 簽名；`planner/run.py` 的 `start_plan`、`continue_plan`、`PlanContext`；`planner/form.py` 的 `PlanForm` 與長度限制；`planner/profile.py` 的 `RiderProfile`；`planner/llm/budget.py`、`transport.py` 的檔首與常數；`plan/schema.py` 的 `STATUS_ORIGINS`；`experiments/freeze/FM-20261120-01.json`。

執行：`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）、`git log`、`git rev-parse HEAD`（`222666a`）；`git ls-files src app experiments`、`git ls-files tests | wc -l`；`git ls-files -- 'data/*' '.env' | wc -l`（0）；`git diff --stat 9cc4773..HEAD -- src app tests experiments pyproject.toml`（空）；`git diff --stat 873e37a..HEAD -- docs/requirement docs/spec docs/cr`（空）；`git show HEAD:<path> | sha256sum`（`DESIGN.md`、OC-1、`FM-20261120-01.json`）；以 `PYTHONPATH=src` 執行 `moto_copilot.contracts.freeze_manifest` 的 `code_fingerprint`、`rule_t_file_sha256`、`manifest_violations`，只讀追蹤中的程式、計畫與凍結清單（FM-6 的 16 個檔相同；計畫雜湊相同；清單沒有違反）。沒有執行 pytest（本 derivation 沒有修改程式）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證；沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/spec/`、run record 或既有 records；沒有派工任何 subagent。只 stage 本 record 並在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-E2 v1 derived — lane Formal（治理 §3.6-B、§3.6-C）；在 OC-1 boundary 內；不改變 accepted 語義；不觸及 FM-6、`E1-AP-v1`、`experiments/freeze/` 與 `src/`；E2 的凍結清單是另一份檔案並綁定 `FM-20261120-01`（CL-E2-1）；時間相依的 Oracle 不實作、跨時段題不出題（DD-E2-2）；v1 沒有真實行程題（DD-E2-3、AQ-E2-1）；E2-1～E2-7 implementation-ready（Issue 建立後，由 acceptor 決定）；12/5 的 E2 凍結在沒有 acceptor 的輸入時不可能達成（第 4.4 節），Pilot 與正式 E2 的支出、氣象署授權碼、私有的研究用配速表、路線端點與真實路線請求、鄉鎮界線資料、Rider Profile 的值都交 acceptor；E-DA/D1 escalation：Q-E2-NC（數字一致率的範圍），本 record 不裁決。

## 14. Clarifications（2026-11-27）

以下是 SPEC-E2 v1 的 clarification（治理 §5.3 第 2 類，不改變 accepted 語義），由 Design Authority 以 E-DA 的 escalated mapping 就第 11 節的 Q-E2-NC（trigger `E-DA/D1`）寫定；完整的裁決、依據、NC-1～NC-7、NC-D1～NC-D6、R-NC-1-1～3、R-NC-4-1～6、R-NC-5-1～8、R-NC-7-1、R-NC-ORCH-1、R-NC-SIA-1 與 OBS-NC-1～OBS-NC-3 在 `docs/governance/records/decisions/decision-20261127-e2-number-consistency-qda.md`。E2-1、E2-4、E2-5、E2-7 的 Issue 內文與派工 pack 必須附上 CL-E2-2 與對應的 R-NC-\*；§6.0 的引用行所寫的 commit 必須含本節。上文沒有改動；與本節衝突時以本節為準。CL-E2-1 在第 4.2 節與第 9 節，不在本節重複。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-2 | AP2-4、AP2-2、AP2-7、AP2-9、DD-E2-1、第 2 節、第 8.2、8.3 節、第 9 節的 Q-E2-NC 列、第 11 節；E2-1、E2-4、E2-5、E2-7、SIA | **數字一致率（Q-E2-NC 的裁決：(a) 的有界變體）。** (1) 只讀 EA-1 的結構化欄位；不讀 `explanation`，不從任何文字抽取數字；(b) 不採用，沒有新 Ticket。(2) 可以對照 Oracle 的欄位是封閉清單，v1 只有 `civil_dusk_at`，Oracle 值是該題 `bundle_id` 所指凍結資料檔的 `dusk.civil_dusk`；`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不對照。清單的增減只能由 DA 以 SPEC-E2 的新版本在題庫凍結之前作出。(3) 逐答案的判定恰為下列之一：`not_plan`（`outcome` 不是 `plan`）；`no_answer_value`（`outcome = plan`，`civil_dusk_at` 是 `null`）；`no_oracle_value`（答案有值，Oracle 值是 `null`）；`consistent`（兩者都有值，兩個時刻相差不到 60 秒）；`inconsistent`（兩者都有值，相差 60 秒以上）。(4) 對 AP2-1 的每一張表與每一組：分母＝判定為 `consistent` 或 `inconsistent` 的答案數；分子＝其中 `consistent` 的答案數；以分數呈現；分母為 0 時記「不適用」，不記為 0% 或 100%。`no_oracle_value` 與 `no_answer_value` 的答案數另列，不進分子與分母。(5) v1 每個答案至多一個可對照的數字，分母同時是題數；分母少於 5 時標「證據有限」（AP2-7）。數字一致率不是 H2 所用的指標。(6) 欄名一律是「數字一致率（v1：民用暮光終）」；分析計畫與每一份結果表必須有 NC-D1～NC-D6 的揭露：只涵蓋民用暮光終；說明文字中的數字、出發與抵達時間的數值沒有被任何指標評估；原因；程式填值與語言模型寫值的流程差異，和決策指標分開解讀；與 Oracle 共用輸入；60 秒是沒有驗證的設定。(7) AP2-4 的「未定義（Q-E2-NC）」不再適用。E2-1 轉寫本條與揭露（R-NC-1-\*）；E2-4 的範圍增加逐答案的判定、新增 AC(10)（R-NC-4-\*），排除改為「任何文字的數字抽取（不做）」；E2-5 的 AC(8) 改為 R-NC-5-\*；E2-7 的結果表含這一列（R-NC-7-1）；E2-2、E2-3、E2-6 不變。(8) DD-E2-1、第 2 節、第 8.2、8.3 節中的「數字一致率的數字抽取（Q-E2-NC）」「數字一致率（Q-E2-NC）」，讀作「說明文字中的數字，以及出發與抵達時間的數值對照（不做）」；本條定義的指標屬於本 Spec，由 E2-4、E2-5 涵蓋，SIA 照常審，但不得把說明文字或抵達時間的數值記為已涵蓋。EA-1（含「`explanation`，評分不讀」）、EA-2、EA-3、BK-\*、OR-\*、EM-\*、GR-\*、RN-\* 不變 |

新 tracked：**TI-E2-NC-DOC**（`DESIGN.md` §6.3 三處括號的現況註記與 §12 的一列限制，原句與指標的定義不改；併入 TI-E2-DOC，owner W-DOC-FINAL；本次沒有修改 `DESIGN.md`）。**TI-E2-NC-SCOPE**（擴大可對照的數字；需要 acceptor 的指示與 SPEC-E2 的新版本，在題庫凍結之前；沒有指示就不做）。**A-13**（給 acceptor，只供知悉，不需要回覆即生效）：數字一致率在 E2 v1 只對照提出計畫的答案中的民用暮光終一個欄位，說明文字中的數字、出發與抵達時間的數值不評估，報告會照實寫明；要評估更多的數字，須在題庫凍結之前指示。

不屬於 Q-E2-NC、待 Design Authority 處理的觀察（上述 decision record 第 7 節，沒有裁決）：**OBS-NC-1**（EA-3 沒有寫定 A3 的 `civil_dusk_at` 的來源；PlanResult 的候選沒有暮光終欄位；E2-7 開始之前需要 clarification）。**OBS-NC-2**（`hand_values` 與 OR-5 以 Profile 的預設休息為前提，而產品可以不排、移除或改變預設休息；W-E2-BANK 之前需要評估）。**OBS-NC-3**（OF-3、OF-4 以答案自己寫的抵達時間判定，v1 沒有任何指標核對這個時間本身；E2-1 寫定分析計畫之前評估較好）。

**Clarifications（2026-11-27，續）。** 由 Design Authority 依 OBS-NC-1～OBS-NC-3 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、依據與對各 Ticket AC 的確切改變在 `docs/governance/records/decisions/decision-20261127-e2-obs-nc-qda.md`。CL-E2-2 不變。Issue 內文與派工 pack：E2-1、E2-5 附 CL-E2-3、CL-E2-5；E2-2、E2-4 附 CL-E2-4；E2-7 附 CL-E2-3。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-3 | EA-3、AP2-3、OF-7、CL-E2-2、AP2-9；E2-7、E2-5、E2-1 | **A3 的 `civil_dusk_at`、`rule_results`、`unknown_items`（OBS-NC-1）。** (1) A3 的 `civil_dusk_at` 一律是 `null`：PlanResult 的候選沒有暮光終欄位，EA-3 只複製，不從 `time_limit`、規則 1 的理由文字或注入的暮光終重建。(2) `rule_results` 取自來源候選：`outcome = plan` 時是推薦計畫，不可行報告（`refusal`）時是 `representative` 指向的候選；`representative` 是 `null` 時四項都是 `null`。(3) `unknown_items` ＝來源候選中結果為 UNKNOWN 的規則依固定對應得到的項目：規則 1 → `dusk`、2 → `station_hours`、3 → `forecast`、4 → `road_events`；沒有來源候選時是空清單；E2 的 Profile 的油箱容量與平均油耗不得是 `null`。(4) 依 CL-E2-2 的 NC-3、NC-4，A3 在數字一致率上一律不適用；揭露 D-A3-1：「A3 的共同輸出沒有暮光終的欄位（PlanResult 沒有這個欄位），所以 A3 在數字一致率上一律不適用；這不表示 A3 的暮光終正確或錯誤。A3 的規則 1 由程式依凍結的暮光終判定。」(5) AC：E2-7 AC(7) 改為該 record 第 2 節的文字；E2-5 AC(9) 與 E2-1 AC(3) 增加 D-A3-1 |
| CL-E2-4 | BK-4、OR-5、OR-8、W-E2-BANK；E2-2、E2-4 | **規則 1 的預期值不得取決於休息的安排（OBS-NC-2）。** (1) `hand_values` 另記 `safe_duration_norest_s`、`typ_duration_norest_s`（沒有任何休息、不加油；分別不大於 `safe_duration_s`、`typ_duration_s`）。(2) 令 L ＝ min（暮光終，`latest_arrival`），暮光終未知時是 `latest_arrival`；k ＝ OR-5 判定規則 2 所用的加油安排中最少的停留次數（規則 2 FAIL 時 0）；R ＝ k ×`refuel_duration_min`。暮光終已知：PASS ⇔ `earliest_departure + safe_duration_s + R` ≤ L；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > L。暮光終未知：UNKNOWN ⇔ `earliest_departure + safe_duration_s + R` ≤ `latest_arrival`；FAIL ⇔ `earliest_departure + safe_duration_norest_s + R` > `latest_arrival`。(3) 兩者都不成立的題目在凍結時拒絕（與 OR-4 同一原則）。(4) AC：E2-2 新增 AC(8)「`hand_values` 缺兩個新值、不是正整數秒、或大於對應的預設休息值時被拒絕」；E2-4 AC(6) 的規則 1 依本條判定，另報出取決於休息安排的題目，恰等於 L 屬通過的一側，k 次加油時兩個界都加上；E2-4 AC(1) 的 OR-8 確認案例增加一例取決於休息安排的題目（預期：拒絕） |
| CL-E2-5 | OR-2、AP2-2、AP2-9；E2-1、E2-5 | **以答案自己寫的時間判定的限制（OBS-NC-3）。** (1) 不新增 Oracle 事實；OR-2、Valid Plan Yield 與 Oracle 違規率的定義不變（`DESIGN.md` §6.3：模擬情境題只檢查限制是否被滿足；CL-E2-2 的 NC-D2 不變）。(2) 分析計畫與每一份結果表，在 Valid Plan Yield 與 Oracle 違規率旁加揭露 VP-D1：「模擬情境題的 Oracle 只檢查計畫在自己寫出的出發與抵達時間下是否滿足題目的限制（OF-2～OF-4），不核對這些時間能否達成。A3 的時間由程式依配速表與路線目錄算出；A2 的時間由語言模型依工具輸出寫出；A1 沒有工具，時間由語言模型自己寫出。因此 A1、A2 寫出偏早的抵達時間時，計畫仍可能被記為不違反；這兩個指標在 A1、A2 上表示『計畫在自己宣告的時間下滿足限制』，不表示計畫實際可行。預期不可行的題目不受影響（OF-1 與宣告的時間無關）。這個偏差有利於 A1、A2，報告不據此調整 H2 的判讀。」(3) AC：E2-1 AC(3) 與 E2-5 AC(9) 增加 VP-D1（E2-5：三張表的兩個指標旁的 Markdown 與 JSON 的說明欄位） |

新增 **A-14**（給 acceptor，只供知悉，不需要回覆即生效）：E2 v1 的 Valid Plan Yield 與 Oracle 違規率在 A1、A2 上以答案自己寫的時間判定，報告會照實寫明；若要另外檢查抵達時間能否達成，那會改變 `DESIGN.md` §6.3 對模擬情境題的 Oracle 範圍與 CL-E2-2 的揭露，須在題庫凍結之前指示，屬 SPEC-E2 的新版本。E2-1～E2-7 仍然 implementation-ready（Issue 建立後）。

**Clarifications（2026-11-27，續二）。** 由 Design Authority 依 Issue #48（E2-2）R1 `docs/governance/records/audit/issue-48-c1-r1.md` 的 routing signals RS-48-01～RS-48-03 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、依據、E2-2 的修正範圍 K-1～K-4 與 RS-48-04 的 tracked item 在 `docs/governance/records/decisions/decision-20261127-issue48-qda.md`。CL-E2-1～CL-E2-5 不變。派工 pack：E2-2 的修正附 CL-E2-7、CL-E2-8 與該 record 第 5 節；E2-3 附 CL-E2-6；E2-4 附 CL-E2-6、CL-E2-7。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-6 | BK-1、BK-4、OR-8、DD-E2-5(1)；E2-4、E2-3 | **`oracle_confirmation` 案例的內部結構（RS-48-01）。** (1) 由 E2-4 在 `oracle.py` 定義並核對；`bank.py` 只檢查容器（`bank.py` 不能匯入 `oracle.py`），不修改。(2) 約束：每個案例恰有 `case_id`、`kind`、`input`、`expected`；`kind` 是封閉列舉，至少有 `rule3_scheme_a`、`rule3_scheme_b`、`time_invariance`、`oracle_fact`、`expected_status`（含 CL-E2-4 的休息案例）、`unknown_handling`、`number_consistency`；每種 `kind` 的 `input`、`expected` 有封閉的鍵集合與型別；`input` 中與題庫、標準答案、凍結資料檔、路線目錄、Profile、EA-1 相同的子結構以 `bank.py` 的對應檢查核對；`expected` 是人工驗算值，不由 Oracle 算出寫回；只含合成值，禁用鍵檢查照用。(3) `oracle.py` 提供 `confirmation_violations(cases)`；E2-3 的凍結腳本在執行案例之前呼叫它。(4) AC：E2-4 新增 AC(11)（該 record 第 2 節的文字）；E2-3 AC(6) 的「OR-8 的確認案例不符」讀作「結構不合格或結果不符」 |
| CL-E2-7 | BK-4 的 `rule3_table`、OR-3、OR-4；E2-2、E2-4 | **`rule3_table` 的讀法與部分對應失敗（RS-48-02）。** (a) 現有形狀足夠，讀法：路段起點是前一段的 `cum_length_m`（第一段 0），單向與方案 B 以「路段終點大於全長的 80%」判定跨入的路段；與窗 W ＝ [`earliest_departure`, `latest_arrival`] 重疊的時段全部採用，`pop` 為 `null` 的時段是 `R3_FORECAST_UNAVAILABLE`，W 中沒有被時段涵蓋的部分是 `R3_OUT_OF_COVERAGE`（真實來源的缺漏以時段不與 W 重疊表示）；路段中任一鄉鎮有 PoP ≥ 70 是高降雨機率，否則任一缺漏是沒有降雨機率，原因代碼依 SPEC-RESOLUTION-001 §3.1 的順序；OR-4 把 W 中沒有被涵蓋的部分當成 `null` 分類。(b) v1 必須表示部分對應失敗（SPEC-001 7.13 第 3 項的 FAIL 優先；`DESIGN.md` §4.2）：每個路段新增必填的布林鍵 `partially_unmapped`；`towns` 是 `null` 時它必須是 `false`；它是 `true` 時 `towns` 必須是非空清單、`town_null_reason` 必須是 `null`；在預報中沒有地點的鄉鎮不列進 `towns`（只有這種鄉鎮時整段 `towns: null`、`no_forecast_location`）；OR-3 在它是 `true` 時，`towns` 中有高降雨機率就是高降雨機率，否則是沒有降雨機率（`R3_AREA_UNMAPPED`）；對應失敗的門檻屬 W-E2-TOWN。(c) AC：E2-2 新增 AC(9)；E2-4 AC(2)、AC(3) 增加對應的案例（該 record 第 3 節） |
| CL-E2-8 | BK-7、BK-4、CL-E2-4；E2-2 | **E2 的 Profile 必須有預設休息（RS-48-03）。** `default_break_interval_min`、`default_break_duration_min` 都不得是 `null`，必須是大於 0 的整數，格式層拒絕。依據：`null` 而 `rest_policy = default` 時 A3 追問 CQ-7（`planner/understand.py` 第 447～453 行），E2 不回覆追問，A3 的每一題都會是 `no_answer`；`hand_values` 與 CL-E2-4 也以有值的預設休息為前提。值仍由 acceptor 提供（B-E2-11）。AC：E2-2 新增 AC(10)；`test_bk7_profile_default_breaks_may_be_null` 改為證明拒絕 |

E2-2 需要一個 correction cycle（K-1：CL-E2-7 (b)；K-2：CL-E2-8；K-3：R1-48-02，`source_available = true` 而 `events` 為空時單檔也拒絕，AC(4)；K-4：R1-48-01 的檔數更正）與 R2。新 tracked：**TI-E2-TOWN-FMT**（RS-48-04：鄉鎮代號的語法與 `town_record_ref` 的形狀是否相容於 W-E2-TOWN 的輸出，以及對應失敗的門檻；owner DA，時點 W-E2-TOWN 的 derivation，在 SB-3 與 B-E2-5 之後、W-E2-BANK 之前；v1 不改）。

**Clarifications（2026-11-27，續三）。** 由 Design Authority 依 Issue #50（E2-4）Executor 的 C-3、C-4（`docs/governance/records/worklog/issue-50.md` 第 10 節）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、依據與 #50 的 targeted correction K-1～K-3 在 `docs/governance/records/decisions/decision-20261127-issue50-qda.md`。CL-E2-1～CL-E2-8 不變。派工 pack：#50 的修正附 CL-E2-9、CL-E2-10 與該 record 第 4 節；E2-5 附 CL-E2-10 (ii)。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-9 | OR-5、BK-4 的 `missing_items`、AP2-3、OF-7；E2-4 | **`missing_items` 的判定（C-3）。** (1) `station_hours` ⇔ Oracle 的規則 2 是 UNKNOWN；`forecast` ⇔ Oracle 的規則 3（方案 A）是 UNKNOWN，不分原因（含只因對不到鄉鎮）。凍結資料有缺漏、但規則因其他原因是 FAIL 時，該項不在 `missing_items`。依據：AP2-3 要求缺失項目的對應規則是 UNKNOWN 或 `null`，資料讀法會把正確寫出 FAIL 的答案判為不正確；CL-E2-3 (3) 的對應不分原因。現行實作（D-50-5）在契約內。(2) `dusk` 依資料（CL-E2-2 的 NC-2，不變）；另加題庫限制：凍結資料檔沒有暮光終的題目，Oracle 的規則 1 必須是 UNKNOWN，是 FAIL 時 OR-5 報出 `OR5-DUSK-FAIL`，凍結停止（取決於休息的情形照舊報 `OR5-RULE1-REST`）。(3) AC：E2-4 AC(6) 增加 `OR5-DUSK-FAIL`；AC(1) 的 OR-8 `expected_status` 案例至少一例（K-3） |
| CL-E2-10 | OR-4、OR-6、AP2-6、CL-E2-7 (a) 第 4 項；E2-4、E2-5 | **時間不變的單位與方案 B（C-4）。** (i) OR-4 讀作：規則 3 範圍內每個路段所列的**每一個鄉鎮**，在與 W 重疊的時段與 W 中沒有被涵蓋的部分（`null`），只有一種分類；同一路段的不同鄉鎮可以不同；`towns: null` 接受；`partially_unmapped` 的路段以所列鄉鎮判定。依據：O-1 的定義（各預報時段的分類都相同，對象是路段所對應的鄉鎮）與它的目的；每個鄉鎮固定時，OR-3 的路段狀態在 W 的任何子區間都相同。原因代碼以整個 W 判定，不宣稱它與出發時間無關。(ii) OR-4 只依方案 A（定案的範圍）決定題目能否進入題庫；對來回行程，以 (i) 的規則核對方案 B 範圍內的路段，不成立時該題在 OR-6 的敏感度分析記為未納入（原因：方案 B 的範圍不是時間不變），不計入 AP2-6 的兩個數與分母，未納入的題數另列；題目仍留在題庫（O-5、AP2-6「跨時段題未納入」）。(iii) AC：E2-4 AC(3) 讀作「一個路段的任一鄉鎮在窗內有兩種 PoP 分類（含 `null`）時拒絕」，取代整個路段一種的測試；AC(1) 的 `time_invariance` 案例至少一例是兩個鄉鎮各自固定、預期接受；AC(2) 增加方案 B 未納入的案例（K-1、K-2）。E2-5 AC(6)：兩個數與分母只計納入的列，未納入的題數與原因另列 |

#50 在 R1 之前需要 targeted correction：K-1（每個鄉鎮各自核對，範圍為參數）、K-2（方案 B 不是時間不變時敏感度列未納入）、K-3（`OR5-DUSK-FAIL`）。C-3 的 `station_hours`、`forecast` 讀法不改。

**Clarification（2026-11-27，續四）。** 由 Design Authority 依 Issue #50（E2-4）R1 `docs/governance/records/audit/issue-50-c1-r1.md` 的 routing signal RS-50-01 與 Low finding R1-50-01 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、依據、#50 的 correction K-1、K-2 與 E2-6、E2-7 的新 AC 在 `docs/governance/records/decisions/decision-20261127-issue50-rs-qda.md`。CL-E2-1～CL-E2-10 不變。派工 pack：#50 的修正、E2-6、E2-7 附 CL-E2-11 與該 record 第 3、4 節。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-11 | EA-1、EA-2、EA-3、CL-E2-3、AP2-3；E2-4、E2-6、E2-7 | **EA-1 的正式形狀（RS-50-01）。** (a) `no_answer_kind` 是兩種非計畫結果共用的子類欄位：`no_answer` 時是 `NO_ANSWER_KINDS` 之一；`refusal` 時是 `model_refusal`（API 的 `refusal` 停止原因）或 `null`（JSON 宣告的拒答、A3 的不可行報告）；`plan` 時是 `null`。現行實作在契約內。(b) `rule_results` 一律是恰有 `"1"`～`"4"` 四個鍵的物件，值是 PASS／FAIL／UNKNOWN／`null`，物件本身不得是 `null`。現行實作在契約內。(c) `no_answer` 與 `model_refusal` 的答案：`plan_status`、四個時刻、`explanation` 是 `null`，兩個加油清單與 `unknown_items` 是空清單，`rule_results` 四個值都是 `null`；`oracle.ea1_violations` 拒絕不符者。依據：這些答案沒有合格的輸出；產品在輸出驗證錯誤時不顯示計畫狀態；AP2-3 對任何 `outcome` 都讀 `unknown_items`、`rule_results`、`civil_dusk_at`。(d) A3 的不可行報告：`refusal`、`no_answer_kind = null`、`plan_status = INFEASIBLE`，`rule_results`、`unknown_items` 依 CL-E2-3，時刻與 `civil_dusk_at` 是 `null`，加油清單是空清單，`explanation` 是不可行報告的 `summary`。(e) AC：E2-4 新增 AC(12)（(c) 的每一個欄位各有被拒絕的案例），AC(1) 讀作含 `confirmation_coverage_gaps` 對 CL-E2-9 (3)、CL-E2-10 (iii) 案例種類的要求（R1-50-01）；E2-6 新增 AC(10)（A1、A2 的每一個 EA-1 通過 `ea1_violations`，含 `model_refusal` 與各 `no_answer` 的形狀）；E2-7 新增 AC(12)（A3 與留存的每一個 EA-1 通過 `ea1_violations`，含 (c)、(d)） |

#50 需要 correction（K-1：(c) 的拒絕；K-2：R1-50-01，`confirmation_coverage_gaps` 要求 `OR5-DUSK-FAIL` 與兩個鄉鎮各自固定的案例）與 R2。

**Clarifications（2026-11-27，續五）。** 由 Design Authority 依 Issue #49（E2-3）Executor 的 C-1、C-2、C-8（`docs/governance/records/worklog/issue-49.md` 第 10 節）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；完整的裁決、依據、#49 的 targeted correction K-1、K-2 與 E2-5、E2-7 的 AC 在 `docs/governance/records/decisions/decision-20261127-issue49-qda.md`。CL-E2-1～CL-E2-11 不變。派工 pack：#49 的修正附 CL-E2-12、CL-E2-14；E2-5 附 CL-E2-12、CL-E2-14；E2-7 附 CL-E2-12、CL-E2-13（各附該 record 第 5、6 節）。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-12 | EM-1～EM-9、BK-1、BK-3、OR-8、RN-1、W-E2-PILOT；E2-3、E2-5、E2-7 | **Pilot 的凍結清單（C-1）。** Pilot 在 v1 的範圍內（`DESIGN.md` §6.3；EM-2、RN-1 已保留 `purpose = pilot`），現行的拒絕要改。格式不變，依 `purpose` 區分：(1) `pilot` 時 `bank` 與 `answer_key` 都指向同一個 `E2-PILOT-v<N>.json`，`file` 與 `sha256`（規則 T）相同；`formal` 照舊。(2) `counts` 以與 `bank.counts` 相同的定義從 Pilot 檔計算；BK-3 的題數限制不適用，代之以 `n_total = 3`；恆等式照舊。(3) `run_order` 是 Pilot 檔的 `P` 題號，依檔中的順序。(4) 以 `oracle.load_frozen_pilot` 讀檔；題目文字照樣通過送出前的檢查與長度限制；OR-4、OR-5 照用；OR-8 不適用（Pilot 檔沒有確認案例）。(5) 其他段與正式清單相同的規則；Pilot 之後調整提示、工具或設定時 EF-6 改變，正式清單之後另行凍結。(6) `pilot` 的清單一律不得寫進 `experiments/e2/freeze/`；真實 Pilot 清單的位置與 commit 屬 W-E2-PILOT（acceptor）。(7) AC：E2-3 新增 AC(11)，AC(6) 的位置拒絕另含 `pilot`；E2-5 新增 AC(11)（Pilot 的輸出標明「PILOT — not an E2 result」，不產生 H2）；E2-7 新增 AC(14)（`run --set pilot` 3 題 × 3 組，`purpose` 不符時在任何呼叫之前拒絕） |
| CL-E2-13 | BK-6、RN-4、RN-5、BK-7；E2-3、E2-7 | **沒有途經點的寫法（C-2）。** BK-6 的 `waypoints=None` 讀作「沒有途經點」：`routing` 路線在 `build_catalog` 與 `ResolvedRoute` 上唯一的寫法是每個路段方向一個空清單（`build_catalog` 與 `ResolvedRoute` 對 `routing` 路線拒絕 `None`）。現行實作（D-49-6）在契約內。v1 沒有騎士指定的休息，不需要途經點檢查點；BK-7 詞彙檔的途經點名稱只供 `PlaceVocabulary`，不作為 `build_catalog` 的途經點。AC：E2-7 新增 AC(13)（`resolve_route` 交給 A3 同一個每方向空清單的對應，A3 的 `catalog_version` 等於凍結的值） |
| CL-E2-14 | OR-6、EM-2、EM-9、AP2-6；E2-3、E2-5 | **OR-6 的凍結時輸出（C-8）。** (1) 凍結清單不新增欄位。(2) 凍結腳本在凍結時以 `oracle.sensitivity_rows` 從已核對的凍結檔算出敏感度分析，算不出就在寫出任何檔案之前停止，成功時在標準輸出印出 AP2-6 的計數（真實與模擬兩列的兩個數與分母、未納入的題數）。(3) 不另寫檔：OR-6 是凍結檔與凍結的 Oracle 程式（EF-6）的確定函數，E2-5、E2-7 以同一個函式重算。(4) AC：E2-3 新增 AC(12)；E2-5 AC(6) 增加「以 `oracle.sensitivity_rows` 重算，不另寫一套，與凍結時印出的計數相同」 |

#49 在 R1 之前需要 targeted correction：K-1（CL-E2-12 的 Pilot 清單）、K-2（CL-E2-14 的凍結時計算與印出）。C-2 不改。

**Clarification（2026-11-27，續六）。** 由 Design Authority 依 acceptor 2026-11-27 對 AQ-E2-1、AQ-E2-2 的回答（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 的 D-6、D-7；D-7 是 acceptor 接受的 contract change）寫定，把它們落實到 SPEC-E2（治理 §5.3）；完整的內容、第 4.4 節的改讀表、新 Ticket E2-8 的定義與 AQ-E2-4 的原文在 `docs/governance/records/decisions/decision-20261127-e2-aq-answers-qda.md`。CL-E2-1～CL-E2-14 不變。派工 pack：E2-5 附本條的 RT-D1；E2-8 的 Issue 內文＝§6.0 全文＋該 record 第 2 節 (5) 的表＋引用行。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-15 | DD-E2-3、EM-4、AP2-5、AP2-9、AP2-10、第 4.4 節 G2-\*、第 8.3 節 W-E2-\*、第 10 節 AQ-E2-1／AQ-E2-2；E2-5、E2-8、W-E2-FREEZE、SPEC-E2 的 phase acceptance | **acceptor 對 AQ-E2-1、AQ-E2-2 的回答（D-6、D-7）。** (1) **E2 不出真實行程題**：G2-16、W-E2-REAL、B-E2-10、AQ-E2-1 結束；封存資料中 E2 的部分是「無」，SPEC-E1 的 G-13（IS-6）結束；`real_trip = null`、AP2-5 不變；AP2-9 加揭露 RT-D1：「E2 不含真實行程題（專題負責人 2026-11-27 的決定）；抵達終點時間誤差不適用；E2 沒有使用保留行程。真實行程的時間準確度不在 E2 的結論內。」(2) **兩階段的凍結**：第一階段（12/5 或之前）凍結 `experiments/e2/` 的程式與分析計畫、`planner/llm/prompts.py`、共用設定（`budget.py` 的 `MODEL`、`MAX_TOKENS`，`transport.py` 的 `EFFORT`，`manifest.py` 的 `SETTINGS`），`src/moto_copilot/` 的其他程式預設同時凍結（AQ-E2-4）；由 SPEC-E2 的 DA phase acceptance record 記錄 commit、`manifest.code_fingerprint` 的 EF-6 全部雜湊、計畫的 `plan_id` 與雜湊、`SETTINGS`，所以 SIA 與 phase acceptance 必須在 12/5 或之前。兩階段之間：提示與設定的檔案不得改變；EF-6 的其他檔案只能作錯誤修正，每一項有 DA 的 decision record；第一階段之後的 Pilot 只作 smoke test 與成本估算。第二階段（約 12/9）照 EM-1～EM-9 以不變的 `freeze_e2.py` 寫出清單（W-E2-FREEZE），另以 `manifest.code_fingerprint` 比較 `code.files` 與第一階段的紀錄，每個差異都要對應到錯誤修正的 decision record，提示與設定必須相同，否則不 commit、route 至 DA；E2-3 不改（自動化是可選的 TI-E2-2STAGE）。正式 E2 在 12/10–12/12（取代 P-10 的 12/8）。(3) 第 4.4 節：G2-1～G2-3、G2-15a 屬第一階段；G2-5～G2-14、G2-15b 屬第二階段；G2-16 結束；G2-17 不變。(4) **AQ-E2-4**（acceptor）：D-7 的「相關工作」是否包含 12/5 之後的產品程式（W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的天氣工具、可能的知識庫）；不回覆時不包含（`DESIGN.md` §9.3「12/5 之後不加功能」）。(5) **新 Ticket E2-8**：`experiments/e2/ANALYSIS_PLAN_v2.md`（`E2-AP-v2`），轉寫 `E2-AP-v1` 並加上 CL-E2-6～CL-E2-15 與 D-6、D-7；`ANALYSIS_PLAN.md` 不變；第二階段的清單指向 v2；H-3；依賴無。(6) AC：**E2-5 AC(9) 增加 RT-D1**；E2-6、E2-7 不變；E2-1～E2-4 不重開 |

**Clarification（2026-11-27，續七）。** 由 Design Authority 依 acceptor 對 AQ-E2-4 的回答寫定（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md` 第 3 節的 **D-9**，原文選項：「包含，可在 12/9 前完成 (Recommended)」：W-VAL-R3、W-CON-WX、G-SRC 的工具、A2 的天氣工具與知識庫可以在 12/5 之後、第二階段凍結（約 12/9）之前完成；E2 的提示與設定仍在 12/5 凍結）。它取代 CL-E2-15 (2)、(4) 對 AQ-E2-4 的 fail-closed 預設；`DESIGN.md` §9.3「12/5 之後不加功能」對這些項目不再適用是 acceptor 的決定（治理 §5.3），本條只把它落實到 SPEC-E2。CL-E2-1～CL-E2-15 的其他內容不變。派工 pack：E2-6 附本條的 (3)；E2-8 依下方第 6.8 節；W-E2-FREEZE 與 D-9 項目的 derivation 附本條。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-16 | CL-E2-15 (2)～(4)、GR-4（T7、T8）、RN-6、TI-E2-T7、TI-E2-T8、TI-E2-R3、W-E2-FREEZE、G2-10、G2-17；E2-6、E2-8 | **D-9 對兩階段凍結的影響（AQ-E2-4 →「包含」）。** (1) **D-9 項目**：W-VAL-R3（規則 3 的產品判定）、W-CON-WX（天氣工具與逐段天氣）、G-SRC 的工具、知識庫（G-KB），以及把它們接到 E2 的程式——A2 的 T7（天氣）、T8（知識庫）與 A3 的規則 3／天氣提供者（TI-E2-T7、TI-E2-T8、TI-E2-R3，在 `experiments/e2/` 的 `tools.py`、`groups.py`、`runner.py`，以 SPEC-E2 的新版本 derive）。(2) **第一階段的範圍**改為：提示與設定——`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/prompts.py` 位元相同，`MODEL`、`MAX_TOKENS`、`EFFORT`、`SETTINGS` 的值相同——在 12/5 凍結，之後不得改變，D-9 也不例外；`experiments/e2/` 與 `src/moto_copilot/` 的其他程式在第一階段記錄指紋（CL-E2-15 (2) 的紀錄不變），之後只有兩種修改：錯誤修正（DA 的 decision record，CL-E2-15）與 D-9 項目的實作。D-9 項目不受「12/5 之後不加功能」限制，但必須在第二階段之前完成。(3) **D-9 項目的條件**：每一項是有自己 derivation 的 work item，Ticket 經 independent audit 結案（必要時 SIA 與 phase acceptance）；它的 derivation 列出會修改的檔案；**不得修改 FM-6 的 16 個檔**（E1 Lite 的正式執行依 D-4 進行，讀取保留行程之後不能重新凍結 E1）；不得修改提示與設定的檔案——A2 的 T7、T8 只以 `tools.py` 的工具定義（經 API 的 `tools` 參數）加入。為此 **E2-6（實作中）新增 AC(11)**：「A1、A2 的 system 文字與 TI 不列舉個別工具的名稱或數目；工具只經 API 的 `tools` 參數提供；之後加入 T7、T8 不需要修改 `prompts.py`。測試：`prompts.py` 的文字中不出現 T1～T6 任一工具的名稱。」(4) **第二階段要核對的**（W-E2-FREEZE，在 CL-E2-15 的比較步驟中）：清單的 `code.files` 與第一階段紀錄的每一個差異，都必須對應到 (a) 錯誤修正的 decision record，或 (b) 一個 D-9 項目的 work item，而且該檔在它的 derivation 中、它的 Ticket 已經以 independent audit 結案（worklog 引用 audit record 的路徑）；提示與設定的檔案與值相同；FM-6 的 16 個檔不變；A3 需要的規則 3 與天氣提供者存在（否則 `run` 依 RN-6 拒絕，W-E2-FREEZE 不 commit）。D-9 項目的指紋只在第二階段進入凍結清單（EF-6），第一階段的紀錄不需要包含它們。任一項不成立時不 commit，route 至 DA。(5) D-9 項目在第二階段之前沒有完成時，第二階段不進行，Orchestrator 向 acceptor 回報時程；Agents 不自行調整。G2-10、G2-17（AQ-E2-3）依 D-9 改為「在第二階段之前完成」。(6) **AC**：E2-6 新增 AC(11)；E2-8 依第 6.8 節（含 D-9 與本條）；E2-5、E2-7 不變；E2-1～E2-4 不重開 |

### 6.8 E2-8 分析計畫 `E2-AP-v2`（追加於第 14 節）

本節是新 Ticket E2-8 的定義（CL-E2-15 (5)，依 CL-E2-16 補足），與第 6.1～6.7 節同一形式；Issue 內文＝第 6.0 節全文＋本節全文＋一行引用：「Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節與第 14 節；所屬 Outcome Contract：OC-1」。

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `experiments/e2/ANALYSIS_PLAN_v2.md`：SPEC-E2 第 5.6 節 AP2-1～AP2-10 的轉寫，加上 DD-E2-1～DD-E2-3、EA-2、OR-2、OR-3、OR-5、OR-6、OR-9 的說明，以及第 14 節 CL-E2-2～CL-E2-16 中影響題庫條件、分析與報告的部分，與 acceptor 的決定 D-6、D-7、D-9（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）。檔首恰一個 `plan_id: E2-AP-v2`、寫定日期（加入 commit 的當天）、「正式執行開始之後不改」、所依據的 Spec（含引用的 commit）、`decision-20261127-e2-aq-answers-qda.md` 與 Outcome Contract；列出 AQ-E2-1（已決定：(A)，D-6）、AQ-E2-2（已決定：(B)，D-7）、AQ-E2-3（待 acceptor）、AQ-E2-4（已決定：包含，D-9）與 Q-E2-NC（已裁決：CL-E2-2）的現況。另有一節「兩階段的凍結」轉寫 CL-E2-15 (2)、(3) 與 CL-E2-16 (1)～(5)，並列出改讀後的凍結條件 G2-\* |
| AC | (1) AP2-1～AP2-10 每一項都出現，條件與 SPEC-E2 相同（三張表、`N_weather_real` 的重新計數、5 題的證據有限、H2 的嚴格比較與三種結論、Over-refusal Rate 只列題數、敏感度分析的兩個數與兩列、80% 提醒與上限停止、只算三組都跑完的題目、P-10 的「不事後降低標準」），AP2-4 依 CL-E2-2（NC-1～NC-7、NC-D1～NC-D6），AP2-6 依 CL-E2-10 (ii)（未納入的列另列）與 CL-E2-14（凍結時算出的計數）。(2) EA-2 的三類、OF-1～OF-7、OR-3 的方案 A／B（含 CL-E2-7 的讀法與 `partially_unmapped`）、OR-4（CL-E2-10 (i) 的每個鄉鎮各一種）、OR-5（含 CL-E2-4 的休息上下界、CL-E2-9 的 `missing_items` 與暮光終缺漏的限制）、OR-9、CL-E2-8（Profile 的預設休息）、CL-E2-11（EA-1 的正式形狀與 `no_answer`、`model_refusal` 的欄位）、CL-E2-12（Pilot：3 題、不計入 E2、「PILOT — not an E2 result」、不產生 H2）都出現。(3) 揭露全部出現並正確使用：AP2-9 的各項、D-A3-1（CL-E2-3）、VP-D1（CL-E2-5）、RT-D1（CL-E2-15）；並寫明跨預報時段的對齊沒有驗證、沒有測到的規則 3 情形、E2 不含真實行程題、A2 與 A3 的整體流程差異（CR-01 的三項、GR-3、GR-4 的注入、知識庫的狀態）。(4) 「兩階段的凍結」一節：第一階段（12/5 或之前）的對象與紀錄方式；兩階段之間只允許錯誤修正與 D-9 項目、提示與設定不得改變、第一階段之後的 Pilot 不調整；D-9 項目的清單與條件（不修改 FM-6、經 independent audit 結案）；第二階段（約 12/9）的比較步驟；正式 E2 在 12/10–12/12；改讀後的 G2-\*（G2-16 結束）。(5) 第 (3)、(4) 項的日期與決定都引用 D-6、D-7、D-9 的原文選項。(6) `experiments/e2/ANALYSIS_PLAN.md`（`E2-AP-v1`）、`experiments/e1_lite/ANALYSIS_PLAN.md` 與 FM-6 的 16 個檔位元相同。(7) 不含 `trip_id`、座標、日期時間（寫定日期與已決定的凍結與執行日期除外）、私有檔名或路徑。(8) worklog 附對照表：計畫的每一段 ↔ SPEC-E2 的 ID（含 CL-E2-\* 與 D-6、D-7、D-9） |
| 排除 | 計畫內容的任何新增或修改（只轉寫；發現 SPEC-E2 的內容彼此矛盾時 route 至 DA）；修改 `E2-AP-v1`、`DESIGN.md` 或任何其他檔案；E2 凍結清單的產生（W-E2-FREEZE） |
| 依賴 | 無（只新增一個檔；可以與 E2-5、E2-6 並行） |
| AB | AB-11 的部分（E2 的分析計畫寫定並記錄日期） |
| 高風險類別 | **H-3**（E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| FM-6 | 不觸及 |

**Clarifications（2026-11-27，續八）。** 由 Design Authority 依 Issue #54（E2-8）Executor 的 C-1、C-2（`docs/governance/records/worklog/issue-54.md` 第 10 節）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。CL-E2-17 修正本 DA 在 CL-E2-16 (5) 寫下的、與 AQ-E2-3 衝突的一句；CL-E2-18 把 acceptor 的 D-1、D-2（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）落實到 AP2-8。CL-E2-1～CL-E2-15 與 CL-E2-16 的其他內容不變。派工 pack：#54 的修正附 CL-E2-17、CL-E2-18；W-E2-PILOT、W-E2-RUN 的 derivation 附 CL-E2-18。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-17 | CL-E2-16 (1)、(5)、CL-E2-15 (3) 的 G2-17、第 10 節 AQ-E2-3；E2-8、W-E2-FREEZE | **知識庫與 AQ-E2-3（C-1）。** (1) D-9 回答的是「相關工作」**可以**在 12/5 之後、第二階段之前完成（AQ-E2-4），沒有回答知識庫**沒有完成時**怎麼辦；那是 AQ-E2-3，仍是 acceptor 的問題。CL-E2-16 (5) 的「D-9 項目在第二階段之前沒有完成時，第二階段不進行」等於替 AQ-E2-3 選了 (B)，超出本 DA 的權限；本條更正：(5) 的那一句只適用於 **W-VAL-R3、W-CON-WX 與 G-SRC 的工具**（沒有它們 A3 不能執行或凍結資料無法取得，RN-6、BK-5），以及 A2 的 T7 與 A3 的規則 3／天氣提供者的接線。(2) **知識庫（G-KB）與 A2 的 T8**：D-9 允許在第二階段之前完成；第二階段時若它們沒有完成並經 independent audit 結案，第二階段在 AQ-E2-3 有回答之前不進行，Orchestrator 在第二階段之前向 acceptor 提出 AQ-E2-3（原文見下）；知識庫已完成時 AQ-E2-3 不需要提問。(3) G2-17 讀作「AQ-E2-3 待 acceptor，只在知識庫於第二階段之前沒有完成時才需要回答」；CL-E2-16 (5) 對 G2-17 的改讀由本條取代。(4) **AQ-E2-3 的原文（轉達用，取代第 10 節的原文）**：「第二階段凍結（約 12/9）時，知識庫（G-KB）與 A2 的知識庫工具若還沒有完成並經審查，要 (A) 在沒有知識庫的情況下凍結並在報告揭露（A2 沒有知識庫工具，A3 的說明沒有出處；`DESIGN.md` §6.3 寫 A2「可呼叫工具與知識庫」），還是 (B) 等知識庫完成才進行第二階段凍結（正式 E2 的 12/10–12/12 可能延後）？規則 3 與天氣工具（W-VAL-R3、W-CON-WX）沒有這個選項：沒有它們 A3 不能執行。」(5) AC：E2-8 的 AC(4) 讀作含本條；E2-5～E2-7 不變 |
| CL-E2-18 | AP2-8、RN-7、GR-1、第 10 節 B-E2-1、B-E2-2；E2-8、W-E2-PILOT、W-E2-RUN | **AP2-8 的預算在 D-1、D-2 之後（C-2）。** (1) AP2-8 括號中「那個上限沒有核准」是 SPEC-E2 寫定時的狀態，已由 D-1 取代：整體 US$30 由 acceptor 2026-11-27 授權，涵蓋 Planner 開發與 Demo、E2 Pilot 與正式 E2；累計 US$24 提醒、US$30 停止。(2) AP2-8 的條件依 D-2 讀作：E2 的子額度由 W-E2-PILOT、W-E2-RUN 的 derivation 分配；每一次 Runner 執行，`--cap-usd`（RN-7）是該子額度的 80% 與「子額度減去 run record 中已累計的支出」兩者較小者；`SpendLedger` 在總額達 `--cap-usd` 的 80% 時提醒、下一次呼叫會超過它時停止（程式不變）；跨次的累計支出由執行的 session 記在 run record，累計達到子額度或整體 US$30 時不再執行。(3) 因預算停止時只計三組都跑完的題目、P-10 的「不事後降低標準」不變。(4) AC：E2-8 的 AC(1) 對 AP2-8 讀作「原文照錄，並轉寫本條」；計畫第 0 節「現況句是寫定時的狀態」的讀法保留，但這一處必須以本條補足，不得只靠第 0 節；E2-5～E2-7 不變（RN-7 的 `--cap-usd` 由執行時的指示提供） |

#54 在 R1 之前需要 targeted correction：`ANALYSIS_PLAN_v2.md` 的依據改為含本段的 commit；轉寫 CL-E2-17（第 0 節 AQ-E2-3 一列與它的原文改為 (4) 的原文；第 6 節知識庫的說明；第 7 節 CL-E2-16 (5) 之後加上 CL-E2-17 的更正；G2-17 一列）與 CL-E2-18（第 4 節 AP2-8 之後）；`tests/test_e2_analysis_plan_v2.py` 依此更新。`plan_id` 仍是 `E2-AP-v2`（計畫尚未凍結，AP2-10）。

**Clarifications（2026-11-27，續九）。** 由 Design Authority 依 Issue #52（E2-6）R1 `docs/governance/records/audit/issue-52-c1-r1.md` 的 routing signal RS-52-01 與 Low finding R1-52-02 寫定（治理 §5.3 第 2 類，不改變 accepted 語義）；必須在 12/5 的第一階段之前完成（CL-E2-15 (2)、CL-E2-16 (2)：`experiments/e2/prompts.py` 之後不得改變）。依據：`DESIGN.md`（commit `222666a`）§4.2 的原文；GR-2；Q-2；`experiments/e2/prompts.py`（`cf9b48e`）的 `TI_SEGMENTS`、`_OUTPUT_RULES`、`A2_SYSTEM`。CL-E2-1～CL-E2-18 不變。派工 pack：#52 的修正附 CL-E2-19、CL-E2-20。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-19 | GR-2、GR-3、第 2 節「`DESIGN.md` §4.1、§4.2」列；E2-6 AC(1) | **TI 的段落邊界（RS-52-01）。** (1) TI ＝任務的一句，後接 `DESIGN.md`（`222666a`）§4.2 的下列 **8 段**，依原文順序、逐字、只去掉兩個括號的「現況註記」（規則 2 第 1 項的與規則 5 的）：**①**「符號：」一段（全文）；**②** 規則 1–5 的規則表（表頭至規則 5 列）；**③** 計畫狀態表（表頭至 `INFEASIBLE` 列，不含它前面的「**計畫狀態（PD-1 定案）。** 由 Validator……」一句）；**④**「**規則 2 的油量檢查。** 不預設滿油。」；**⑤** 規則 2 的第 1～6 項（不含第 7 項）；**⑥**「**規則 3 的高降雨機率提醒（PD-4 定案，專題自訂策略）。** MVP 只使用氣象署預報的降雨機率（PoP）。」；**⑦** PoP 的分類表；**⑧** 其後的前 4 個條列（門檻是自訂的暫行設定；PoP 不代表降雨強度、不等於特報；最後 20% 的範圍；來回行程的範圍，方案 A）。(2) **不納入**：§4.2 的「現況」段；「期限：」一段（規則 1 已寫明來回行程檢查回到出發點的時間；其餘是介面名稱與出發錨點，E2 的路線不從出發錨點出發）；計畫狀態表前的一句（Validator 決定狀態，對沒有 Validator 的 A1、A2 不成立）；候選排序與「MVP 沒有即時路況來源」兩段（產品的流程與現況）；規則 2 第 7 項（工具的分工，A1 不適用）；規則 3 的第 5～9 個條列（官方危險道路、方案 A 的理由與比較、預報時段與鄉鎮的對應（含 SPEC-001 7.13 與 C3 的待驗證）、取不到預報時的 UNKNOWN、警特報屬 Should）——其中屬於判定的內容（取不到預報、對不到鄉鎮、超出涵蓋區間是 UNKNOWN，有高降雨機率路段時是 FAIL）已在 ② 的規則 3 列。(3) 依據：GR-2 列的概念（規則 1–5 的條件、計畫狀態表、規則 2 的第 1–6 項、規則 3 的分類與範圍）；① 是 ② 所用的 `ETA_typ`、`ETA_safe` 的定義，沒有它，規則 1 的自然語言定義對 A1、A2 不完整；④、⑥ 是 ⑤、⑦、⑧ 的引導句，屬同一段原文。(4) 現行的 7 段（`cf9b48e`）＝②～⑧，在契約內；**需要加上 ①**，置於任務的一句之後、② 之前。(5) AC：E2-6 AC(1) 的「`DESIGN.md` §4.2 的對應段落」讀作本條的 8 段 |
| CL-E2-20 | GR-4、CL-E2-16 (2)、(3)；E2-6 AC(11) | **A2 的 system 文字不列舉資料的種類（R1-52-02）。** `A2_SYSTEM` 中「這一組可以呼叫這次請求所提供的工具，取得路線、時間、日照、加油站、油量與路況的資料與計算結果。」改為「這一組可以呼叫這次請求所提供的工具，取得規劃所需的資料與計算結果。」其他文字不變。依據：`prompts.py` 在 12/5 凍結；D-9 允許之後加入天氣（T7）與知識庫（T8）的工具；列舉的句子在那時會不完整，而 CL-E2-16 (3) 要求加入 T7、T8 不必修改 `prompts.py`。AC：E2-6 AC(11) 增加「`A2_SYSTEM` 不列舉工具所提供的資料種類」 |

#52 在 R2 之前需要 correction（12/5 之前）：`experiments/e2/prompts.py` 的 `TI_SEGMENTS` 在最前面加上 ①（`符號：` 一段，`222666a` 的原文逐字），`A2_SYSTEM` 依 CL-E2-20 改一句；`tests/test_e2_groups.py`的 TI 期望文字與 AC(11) 的測試依此更新。其他檔案不變。

**Clarifications（2026-11-28）。** 由 Design Authority 依 Issue #53（E2-7）Executor 的 C-1、C-2、C-5（`docs/governance/records/worklog/issue-53.md` 第 10 節，commit `17e93ac`；受審 subject `2f2e1ad`）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。依據：`src/moto_copilot/planner/run.py` 檔首的 `RefuelUnsupported`（UN-7）與 `BreakBlocked`（CQ-8、BR-2）；`planner/replan.py` 的 RP-3（`add_refuel` 只能在有營業時間資料的站，SPEC-001 7.8）；`routes/checkpoints.py` 的 `_catalog_version`（RC-3：雜湊範圍含路線紀錄，包括 `name`）；`derivation-spec-pln.md` 的 RT-1（`name` 是起點、途經點、目的地的名稱以「 → 」相接）；`DESIGN.md` §4.2 規則 2、§6.3「自由文字的路線解析不在 E2 的範圍內」；BK-3、BK-5、EA-2、EA-3、CL-E2-3、CL-E2-11、OR-5、OR-9。CL-E2-1～CL-E2-20 不變；**`experiments/e2/prompts.py` 不修改**（仍是 `d0224234…5c7c`）。派工 pack：#53 的修正附 CL-E2-21、CL-E2-23；W-E2-BANK、W-E2-RUN、W-DOC-FINAL 的 derivation 附 CL-E2-21～CL-E2-23。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-21 | EA-2、EA-3、CL-E2-11 (c)、RN-6、BK-3；E2-7 AC(7)、AC(12) | **A3 的 `RefuelUnsupported` 與 `BreakBlocked`（C-1）。** (1) 這兩種結果都是 A3 的 UNDERSTAND 從題目中讀出了騎士指定的加油地點或休息；依 BK-3，v1 的題目不含這兩種要求，所以它們是語言模型的讀法造成的、不能使用的輸出，**不是**凍結的缺陷，也不是基礎設施的失敗；停止整個執行會讓一次模型的讀法決定全部題目的結果。(2) 記為 `outcome = no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)（全部 `null`／空）；Runner 留存的該題紀錄另記實際的產品結果（`a3_refuel_unsupported` 或 `a3_break_blocked`），W-E2-RUN 的 worklog 依這個紀錄另列次數。不新增 EA-2 的子類（`oracle.ea1_violations` 與 E2-5 不變）。(3) W-E2-BANK 的撰寫條件：題目文字不得要求指定地點的加油或休息（BK-3 的同一原則，擴及加油）。(4) **#53 的修正 K-1**：`runner.py` 把這兩種結果由停止改為上述答案；測試：兩種結果各有一例產生合格的 EA-1（通過 `oracle.ea1_violations`）、執行不停止、留存紀錄有實際的結果。E2-7 AC(7) 讀作含本條；AC(12) 照用 |
| CL-E2-22 | E2-7 AC(10)、CL-E2-3、OR-5、AP2-3、AP2-9；W-E2-BANK、W-DOC-FINAL | **營業時間缺漏與 A3（C-2）。** (1) **AC(10) 的營業時間一項讀作**：營業時間的缺漏原樣交給 A3（不補預設值），A3 的規則 2 不是 PASS；而 A3 的候選規則 2 若是 UNKNOWN，投影對到 `station_hours`。依 RP-3，A3 從不在沒有營業時間資料的站安排加油，所以「A3 的規則 2 是 UNKNOWN」經 `planner.run` 無法產生；本 DA 在 AC(10) 的寫法超出產品的行為。#53 的兩個測試（`test_ac7_ac10_missing_station_hours_are_not_replaced_by_a_default`、`test_ac7_ac10_a_rule2_unknown_of_the_source_candidate_gives_station_hours`）**足夠**，不需要修正。(2) **差異是預期的**：OR-5 依 `DESIGN.md` §4.2 規則 2 的定義判定可以達成的最好狀態（OR-9：Oracle 套用策略的定義，不套用產品的規劃策略）；產品的 Planner 依 SPEC-001 7.8 只在有營業時間資料的站提出加油，是已接受的保守設計。需要加油而沿線只有沒有營業時間資料的站的題目，標準答案預期 `CONDITIONAL`（規則 2 UNKNOWN），A3 的答案會是 `INFEASIBLE` 的拒答：它計入 A3 的 Over-refusal Rate，`station_hours` 不在它的 `unknown_items`（UNKNOWN 處理不正確），但它不是提出計畫，不判定 Oracle 事實、不計入違規率。這是 E2 要量的行為之一，不修改 OR-5，也不修改產品。(3) W-E2-BANK 可以出這種題目，也可以不出；出題時，題庫紀錄寫明該題屬這一類，E2 的結果寫入 `DESIGN.md` §11 時（W-DOC-FINAL）必須揭露：「A3 不在沒有營業時間資料的加油站安排加油（SPEC-001 7.8），這類題目中 A3 的拒答計為過度拒答。」E2-5 的報告程式不修改 |
| CL-E2-23 | RN-5、RT-1、BK-6；E2-7 AC(4)；W-E2-BANK、W-E2-FREEZE | **A3 的路線名稱與 RN-5（C-5）。** (1) RN-5 的目的是確認 A3 使用的路線目錄內容（路段、檢查點、類別、加油站）與凍結的相同。A3 的路線名稱取自 UNDERSTAND 選出的起點、途經點與目的地（RT-1），屬自由文字的路線解讀，不在 E2 的範圍內（`DESIGN.md` §6.3）；它改變 `catalog_version`（RC-3 的雜湊含路線紀錄），但不影響任何規則或評分。(2) RN-5 改為：A3 的 `catalog_version` 與凍結的值相同時照舊；不同時，Runner 以凍結的輸入（凍結快照的路線、凍結清單的 `category_scheme`、該路線凍結資料檔的站清單與 `station_snapshot_version`、每方向空清單的途經點）加上 **A3 PlanResult 中的路線名稱**重新呼叫 `build_catalog`：結果的 `catalog_version` 等於 A3 的時，該答案照常記錄，留存紀錄另記 `route_name_differs: true`，`run.json` 計數這種答案；不等於、或讀不到 A3 的路線名稱時，照舊以凍結的缺陷停止。(3) W-E2-BANK／W-E2-FREEZE：`build-catalog --name` 用該路線在詞彙檔中的起點、（途經點、）目的地依 RT-1 組成的名稱，使正常的讀法不需要重建。(4) **#53 的修正 K-2**：依 (2) 實作；測試：名稱不同而內容相同時答案照常記錄並有旗標；內容不同時停止；名稱讀不到時停止。E2-7 AC(4) 讀作本條的 (2) |

**C-3、C-8：在契約內。** C-3：`privacy_block` 與其他非基礎設施的停止原因對到 `metrics` 的 `frozen_defect`、`run.json` 的 `detail` 保留實際的原因——在契約內（送出前的隱私檢查不通過時停止是 fail closed，H-2；不得把它轉成答案）；W-E2-RUN 的 worklog 必須依 `detail` 寫出實際的原因，不只寫「凍結的缺陷」。C-8：`stop-<題號>-<組>.json` 是為了留存停止之前已送出的請求，符合 RN-8「每一次的請求、回應……都留存」，在契約內。

#53 在 R1 之前需要 targeted correction：K-1（CL-E2-21 (4)）、K-2（CL-E2-23 (4)），只修改 `experiments/e2/runner.py`、`tests/test_e2_runner.py` 與 `worklog/issue-53.md`；`experiments/e2/prompts.py`、`run_e2.py`、`oracle.py`、`metrics.py`、`report.py` 都不修改。C-2 不修改。

**Clarification（2026-11-28，續）。** 由 Design Authority 依第一次 W-PLN-LIVE-1 執行的觀察（`decision-20261128-w-pln-live.md` 第 12 節；`planner/understand.py` 的 UN-5 先於追問、`planner/run.py` 回傳 `route_error` 的 `not_in_gazetteer`）寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。CL-E2-1～CL-E2-23 不變；`experiments/e2/prompts.py`、`planner/llm/prompts.py` 不修改。上文沒有改動；與本段衝突時以本段為準。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-24 | EA-3、CL-E2-21、BK-3、BK-7、RN-6；E2-7（已結案）、新 Ticket E2-9、W-E2-BANK | **A3 的 `not_in_gazetteer`。** (1) **題庫的條件（W-E2-BANK）**：每題 `text` 與 `route_text` 中出現的每一個地點與道路名稱，都必須是該題詞彙檔（BK-7）中的名稱或別名；凍結腳本另以人工核對記錄於題庫紀錄。(2) A3 的結果是 `route_error` 而代碼是 `not_in_gazetteer`（UNDERSTAND 回報了詞彙表以外的名稱或沒有目的地，UN-5）時：在 (1) 成立的前提下，這是語言模型的讀法造成的、不能使用的輸出，與 CL-E2-21 同一原則——記為 `no_answer`、`no_answer_kind = invalid_output`，欄位依 CL-E2-11 (c)，留存紀錄記實際的結果 `a3_not_in_gazetteer`，執行不停止。其他代碼的 `route_error`（resolver 的路線錯誤、快照缺漏等）仍是凍結的缺陷，依 EA-3、RN-6 停止。(3) **新 Ticket E2-9**（E2-7 已結案，不重開）：範圍＝`experiments/e2/runner.py` 依 (2) 區分 `not_in_gazetteer` 與其他路線錯誤，`tests/test_e2_runner.py`（或新的 `tests/test_e2_runner_gazetteer.py`）的測試，與 worklog；AC：(i) `not_in_gazetteer` 產生通過 `oracle.ea1_violations` 的 `no_answer`／`invalid_output`，執行不停止，留存紀錄有實際的結果；(ii) 其他路線錯誤仍停止；(iii) pytest 全數通過、FM-6 不觸及、兩個 `prompts.py` 不變；排除：任何其他行為的修改；依賴：無；高風險類別：H-3（Runner 與結果的分類，判定 3.3 第 2 項）、H-4（停止與不停止的判定，判定 3.4 第 1 項）。**它必須在 SPEC-E2 的 SIA 之前結案**（12/5 的第一階段之前）。Issue 內文＝§6.0 全文＋本列的 (3)＋引用行 |

**Clarification（2026-11-28，續二）。** 由 Design Authority 依 SPEC-E2 的 Spec Integration Audit `docs/governance/records/audit/spec-SPEC-E2-c1-r1.md`（agy，BLOCKING）的 finding **SIA-E2-01**（`experiments/e2/ANALYSIS_PLAN_v2.md` 第 62 行轉寫的 EA-3 與 CL-E2-23 (2)、CL-E2-24 (2) 矛盾；第 266 行的 G2-1 漏列 E2-9；計畫只轉寫到 CL-E2-18）寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。依據：AP2-10（題庫凍結之前若必須修改，只能發布新版本並由 DA 以 decision record 寫明理由）；EM-4 與 `experiments/e2/manifest.py` 的 `plan_paths`、`_PLAN_ID`（`E2-AP-v<N>` 對 `experiments/e2/ANALYSIS_PLAN_v<N>.md`，任何 N）；EF-6 只含 `.py`。CL-E2-1～CL-E2-24 不變；上文沒有改動，與本段衝突時以本段為準。SIA 的其他 directive（D1～D4、D6～D8）都 PASS，沒有其他需要本 DA 裁決的事項。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-25 | AP2-10、CL-E2-15 (2)、(3)、(5)、G2-1、SE2-AC7、第 6.8 節；新 Ticket E2-10 | **SIA-E2-01 的修正：發布 `E2-AP-v3`。** (1) 依 AP2-10 以**新版本**修正，不修改 `E2-AP-v2`（E2-8 已結案；AP2-10 不允許改寫已發布的版本）：新檔 `experiments/e2/ANALYSIS_PLAN_v3.md`（`plan_id: E2-AP-v3`）。`ANALYSIS_PLAN.md`（v1）與 `ANALYSIS_PLAN_v2.md`（v2）保留、位元不變。(2) **第一階段凍結的計畫是 `E2-AP-v3`**：CL-E2-15 (2) 的「分析計畫」與 (5) 的「第二階段的清單指向 v2」改讀為 v3；SPEC-E2 的 phase acceptance 記錄 v3 的 `plan_id` 與規則 T 雜湊。(3) **不需要修改程式**：`manifest.py` 的 `plan_paths` 已接受 `experiments/e2/ANALYSIS_PLAN_v3.md` 對 `E2-AP-v3`；新的 `.md` 與 `tests/` 下的新測試都不在 EF-6 之內，所以 EF-6 與兩個 `prompts.py` 不變。(4) **G2-1 改讀**：第一階段的前提是 E2-1～**E2-10** 結案（含 CL-E2-24 的 E2-9 與本條的 E2-10）、SPEC-E2 的 SIA closure 與 phase acceptance（含第一階段紀錄），12/5 或之前。(5) Ticket E2-10 見下方第 6.9 節。(6) **審查的路徑**：E2-10 的 R1（Ticket 的 audit）→ SPEC-E2 SIA 的 cycle 1 R2，範圍限 SIA-E2-01 與 E2-10 所改的檔（核對 v3 與 CL-E2-2～CL-E2-25 一致、第 62 行的矛盾已消除、G2-1 含 E2-9、E2-10，並以 `git diff --name-only` 證明 SIA 的 R1 subject 之後只多了 v3、它的測試與紀錄）→ DA 的 phase acceptance（含第一階段紀錄）。時程：E2-10 約一天、R1 與 SIA R2 各約半天，12/5 之前可以完成 |

### 6.9 E2-10 分析計畫 `E2-AP-v3`（追加於第 14 節）

本節是新 Ticket E2-10 的定義（CL-E2-25），與第 6.1～6.8 節同一形式；Issue 內文＝第 6.0 節全文＋本節全文＋一行引用：「Spec：SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節與第 14 節；所屬 Outcome Contract：OC-1」。

| 項目 | 內容 |
| --- | --- |
| 範圍 | 新增 `experiments/e2/ANALYSIS_PLAN_v3.md`：`E2-AP-v2` 的全部內容依 SPEC-E2 在建立 Issue 時的 commit 重新轉寫（第 6.8 節的範圍與 AC 照用），另加 CL-E2-19～CL-E2-25 中影響題庫條件、執行、分類與報告的部分：CL-E2-19（任務說明的 8 段）、CL-E2-20（A2 的 system 文字不列舉資料種類）——兩者在「A2 與 A3 的整體流程差異」一節；CL-E2-21（A3 的 `RefuelUnsupported`、`BreakBlocked` 是 `no_answer`／`invalid_output`，worklog 依實際結果另列次數；題目不得要求指定地點的加油或休息）；CL-E2-22（營業時間缺漏的題與 A3 的差異、這類題出題時的標示與結果揭露）；CL-E2-23（RN-5 以 A3 的路線名稱重建、`route_name_differs` 的計數、凍結路線目錄的名稱）；CL-E2-24（題目的地點與道路名稱都在詞彙檔中；A3 的 `not_in_gazetteer` 是 `no_answer`／`invalid_output`；其他路線錯誤停止）；CL-E2-25（本版本、G2-1 的改讀）。**EA-3 的轉寫之後必須緊接 CL-E2-21、CL-E2-23、CL-E2-24 的改讀**，使計畫的任何一處都不說「所有路線錯誤與所有 `catalog_version` 不符都停止」。檔首恰一個 `plan_id: E2-AP-v3`、寫定日期、「正式執行開始之後不改」、依據的 Spec（含 commit）與本條；寫明與 `E2-AP-v2` 的關係（本檔取代 v2 成為第一階段凍結的計畫，v2 保留） |
| AC | (1) 第 6.8 節的 AC(1)～(8) 對 v3 成立（含 CL-E2-2～CL-E2-18 的既有轉寫，與 D-6、D-7、D-9）。(2) CL-E2-19～CL-E2-25 中上列的每一項都出現，條件與 SPEC-E2 相同。(3) **與程式和契約沒有矛盾**：EA-3 之後的改讀依 CL-E2-21、CL-E2-23、CL-E2-24；G2-1 寫「E2-1～E2-10 結案」；第二階段的清單指向 `E2-AP-v3`。(4) 以 `tests/test_e2_analysis_plan_v3.py` 依 `tests/test_e2_analysis_plan_v2.py` 的方式（由追蹤中的來源重建每一個轉寫的段落、逐字比對；計畫第 0 節的封閉編輯清單）證明 (1)～(3)；另有一個測試掃描 v3 全文，證明沒有任何一句把 `not_in_gazetteer` 或只有名稱不同的 `catalog_version` 不符寫成停止。(5) `experiments/e2/ANALYSIS_PLAN.md`、`ANALYSIS_PLAN_v2.md`、`tests/test_e2_analysis_plan_v2.py`、`experiments/e1_lite/ANALYSIS_PLAN.md`、FM-6 的 16 個檔、兩個 `prompts.py` 與 `experiments/e2/` 下所有 `.py` 位元不變。(6) 不含 `trip_id`、座標、私有檔名或路徑。(7) pytest 全數通過。(8) worklog 附對照表：計畫的每一段 ↔ SPEC-E2 的 ID |
| 排除 | 計畫內容的新增或修改（只轉寫；發現 SPEC-E2 彼此矛盾時 route 至 DA）；修改 v1、v2 或任何程式；E2 凍結清單的產生 |
| 可以修改的檔 | 新增 `experiments/e2/ANALYSIS_PLAN_v3.md`、`tests/test_e2_analysis_plan_v3.py`；該 Ticket 的 worklog |
| 依賴 | 無（可以與 SPEC-SRC 的工作並行） |
| AB | AB-11 的部分（E2 的分析計畫） |
| 高風險類別 | **H-3**（E2 的分析計畫，判定 3.3 第 2 項；受約束的宣稱，判定 3.3 第 4 項） |
| FM-6 | 不觸及；EF-6 不變 |

**Clarification（2026-11-28，續三）。** 由 Design Authority 依 Issue #59（E2-10）Executor 的 C-1～C-3（`docs/governance/records/worklog/issue-59.md`，commit `dc8337c`；受審 subject `598aef7`）在 R1 之前寫定（治理 §5.3 第 2 類，不改變 accepted 語義）。CL-E2-1～CL-E2-25 不變；上文沒有改動，與本段衝突時以本段為準。**#59 不需要修正。** 派工 pack：E2-10 的 R1 與 SPEC-E2 SIA 的 cycle 1 R2 附本條。

| ID | 對象 | Clarification |
| --- | --- | --- |
| CL-E2-26 | 第 6.8 節 AC(7)（經第 6.9 節 AC(1) 適用於 v3）、CL-E2-25 (1)、EM-4（`declared_plan_id`）、第 6.9 節「EA-3 的轉寫之後必須緊接……的改讀」；E2-10、SIA cycle 1 R2 | **`E2-AP-v3` 的三個讀法（C-1～C-3），都在契約內。** (1) **日期（C-1）**：AC(7) 排除的是私有的日期時間（騎乘的日期、時刻）與不必要的日期；acceptor 決定的日期（2026-11-27 的 D-1～D-9）出現在逐字轉寫的段落（RT-D1、CL-E2-15 (1)、CL-E2-18 (1)、G2-5～G2-14 一列）中，是「已決定的……日期」的同類，屬允許的範圍。Executor 只在這些逐字轉寫的段落內允許 2026-11-27 的讀法正確，測試照現狀。(2) **CL-E2-25 (1) 不逐字轉寫（C-2）**：它的原文含 `plan_id: E2-AP-v3`，逐字轉寫會使計畫有兩個宣告，被 EM-4 的 `declared_plan_id`（恰好一次）拒絕。以檔首的陳述表達它的內容，並以測試核對這些事實與 (1) 相同——這是正確的處理；AC(1) 對 CL-E2-25 (1) 讀作「內容出現（以檔首的陳述），而不是逐字」。(3) **EA-3 原句與「E2-1～E2-8」一列保留、緊接其改讀（C-3）是本 DA 要的形式**：計畫是 SPEC-E2 的逐字轉寫，原句保留使轉寫可以機械核對；SIA-E2-01 指出的是原句之後**沒有**改讀（`ANALYSIS_PLAN_v2.md` 第 62 行）。SIA 的 R2 以這個形式核對：每一處原句的下一項就是它的改讀（CL-E2-21、CL-E2-23、CL-E2-24；G2-1 依 CL-E2-25 (4)），改讀完整，中間沒有其他內容；不要求刪除原句 |
