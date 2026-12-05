# Worklog — Issue #43（DOC-1）：`DESIGN.md` 的現況同步與實作對應

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-1（GitHub Issue #43），SPEC-DOC v1 的第一張 Ticket |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-doc.md` 第 3 節；OC-1 第六個 Formal run） |
| Run | `docs/governance/records/run/run-20261126-oc1-run6.md`（本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**、**H-2**（SPEC-DOC §6.1） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 10 節）。Independent audit 尚未進行（第 9 節） |
| 起點 | branch `oc1-run6-doc`。派工指定的起點是 `0ccae48`；開始時 HEAD 已是 `01194a3`（Orchestrator 的 record-only commit，`git diff --stat 0ccae48 01194a3` 只有 run record 的 3 行）。`git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage） |
| 日期 | 2026-11-26 |

## 1. Contract reference

- **Ticket**：Issue #43 的內文，派工交付的副本 `issue6-doc-1-body.md`（在派工者的暫存目錄，不在 repo 內）。本 Executor 重算 UTF-8 SHA-256 為 `d03eaa13b6f39e6e718a01443f3612e0c5d5775e2c93d85be13a38b521f0f45c`，與 run record 第 4 節 DOC-1 列相同。內文＝SPEC-DOC §6.0 全文＋§6.1 全文＋引用行。沒有呼叫 GitHub。
  - 觀察：Issue 內文末行寫「…（commit 055246d）第 4 節」，§6.0 的組成規則寫「第 5 節」。DA 的決定都在 derivation 第 5 節；本工作以第 5 節為準讀取，不影響任何 AC（第 10 節 C-7）。
- **Spec**：SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`（全文讀過，含第 4 節 boundary、第 5 節 DD-DOC-1～5、ST-1～8、DD-DOC-4、WD-1～6、第 7、8 節與第 9 節 tracked items 的歸屬）。
- **上位**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 6 項、AB-12；root `CLAUDE.md` 的用語規則；Bindings m7。
- **派工的追加限制**（Orchestrator 的派工訊息）：只改 §6.1 列出的區段與本 worklog；不改 `README.md`、上位文件、G3、FM-6、`ANALYSIS_PLAN.md`、`experiments/`、程式與測試、root `CLAUDE.md`、`AGENTS.md` 與任何其他 record；Algorithm 1 與架構圖位元相同；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a27a070d484b5b6e5`（session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的指令讀 `subagents/agent-a27a070d484b5b6e5.jsonl`，在撰寫本節時 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，244 則；`meta.json` 的 `agentType` 是 `gov-executor`。全程核對由派工者在採用 return 之前進行（Bindings 第 3.6 節）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。所有讀取、核對與修改由本 Executor 自己完成。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改的區段**（DD-DOC-1 分配給 DOC-1）：檔首的狀態區塊；§2.3（括號中的實作狀態）；§4.1、§4.2 的狀態陳述；§5（含「資料處理流程」「最小資料契約 v0.3」兩個小節）；§6.1、§6.2、§6.3 的狀態陳述；§7；§9.1、§9.2、§9.5、§9.6；新增 §9.7；§9.3、§9.4 的節首各加一行指向 §9.7；§13 Change Log 表尾一列。

**沒有修改**：§1、§2.1、§2.2、§2.4、§3（DOC-2）、§4.3（DOC-2）、§8（DOC-2）、§9.3／§9.4 的內容（只加節首一行）、§10（DOC-4）、§11、§12（DOC-3）、§13.1～§13.5、Change Log 的既有列；`README.md`（DOC-4）；`docs/spec/`（TI-DOC-SPEC-1）；程式、測試、`experiments/`、FM-6 的 16 個檔與 `ANALYSIS_PLAN.md`；G3、上位文件、治理檔案與其他 records。

**區段核對（E-5 的一部分）**：以 `scratchpad/sections.py`（只讀兩份 `DESIGN.md`）逐一雜湊 `##`／`###` 區段：只有上列 DOC-1 區段與檔首、Change Log 表的雜湊改變；§1、§2.1、§2.2、§2.4、§3、§4.3、§8、§10、§11、§12、§13.1～§13.5 都 `same`；§9.7 是 `NEW`。`git diff -U0 0ccae48 -- DESIGN.md` 的 60 個 hunk 全部落在上列區段（逐 hunk 的位置見第 6 節變更表；Change Log 的 hunk 是表尾新增一列）。

## 4. Work performed

1. 讀 Bindings m7、impl-default v2 §3–§5、§9、治理 §3.5、§3.7、§3.8；Issue 內文（重算雜湊）；SPEC-DOC 全文；`DESIGN.md` 全文。
2. 核對現況的來源（DD-DOC-2 的順序）：
   - 程式基線：`git ls-tree -r --name-only 9cc4773 -- src app experiments tests`；`git diff --stat 9cc4773 HEAD -- src app tests experiments` 為空；各套件的匯入（`git grep` 限定 `src/moto_copilot/<pkg>/`、`app/`、`experiments/e1_lite`、`experiments/e1_prep`，相對與絕對匯入都看）；`pyproject.toml`；各模組的 docstring（`git show 9cc4773:<path>`）；`tests/fixtures/contract_v02/mock_dataset.json` 的 `pace_version`；凍結清單 `experiments/freeze/FM-20261120-01.json` 的欄位名稱與 `pace_version`、`landmarks`（只讀這個追蹤中的 JSON，沒有執行任何 `experiments/` 腳本）。
   - Phase acceptance：SPEC-B1、R1、UI0、E1、RTE、CON、VAL、PLN、APP 九份的結論列；APP 的第 5、6、9、11 節全文；R1 的第 7 節 tracked items。
   - Derivation：SPEC-B1 §5 與 CL-B1-4；SPEC-R1 DD-R1-1；SPEC-RTE FP-1～FP-7 與 W-RTE-TOWN；SPEC-PLN 第 5 節的 W-PLN-\*；SPEC-APP DD-APP-1～5、HT-1、CL-APP-1、CL-APP-11；SPEC-E1 第 11 節的 RV-E1。
   - Decision records：`decision-20261120-pd5-model.md`（全文）、`decision-20261120-e1-freeze-preparation.md`（AQ-1～AQ-3、G-10、G-11、第 15 節的 G-DOC 列）、`decision-20261120-ui-delta-gate.md`、`decision-20261118-issue10-pace-contract.md`（第 3 節）、c131／c141／qalt1／c151／c161 的 RV-6～RV-14 與 CL-R1-13～27、`decision-20261118-issue12-ui0.md` 的 C-2、C-3。
   - Worklogs：`20261120-c3-smoke.md`（檔首、第 8、9、11 節）、`20261120-e1-freeze.md`（第 9 節）、`issue-8.md`～`issue-11.md` 的 C-8-2、C-8-4、C-9-4、C-10-6、C-11-4。
   - Run record：`run-20261126-oc1-run6.md` 的檔首與第 1、4 節。
3. 修改 `DESIGN.md`（第 6 節的變更表），新增本 worklog。
4. 驗證（第 8 節）：pytest（修改前後各一次）、E-1 的 `git grep`、保留區塊與區段的 SHA-256、E-4 用語掃描、E-6 掃描、狀態詞的盤點。

## 5. AC 表（E-2）

| AC | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| (1) 狀態清單 | DOC-1 區段中每一處狀態陳述逐一判定，更新後符合 ST-\* | 第 7 節（以 `scratchpad/inventory.py` 對修改前的 `DESIGN.md` 盤點關鍵字，逐列判定；另含沒有關鍵字、但描述狀態而被更新的句子） | 符合 |
| (2) 檔首 | 新的現況區塊在最前面：日期與 `9cc4773`、ST-1 的範圍、兩個入口的差別、BLOCKED／NOT RUN 摘要並指向 §9.7、沒有 AB 或 OC-1 的 PASS；舊的三段逐字保留並標為歷史 | 檔首第 3～10 行；舊段落在其後逐字不變（`git diff` 的第一個 hunk 只有 `+`，`-2,0 +3,8`）；標示句「以下是 2026-11-15 的狀態紀錄（歷史，不是現況）。」 | 符合。另見 C-5：§9.7 以文字「§9.7」指向，沒有用 Markdown 錨點 |
| (3) §9.1 | 每列的位置與 `9cc4773` 的檔案一致；`kb/`、`e2/` 寫「尚未建立」；含 `plan/`、`planner/` 主程式、`app/` 兩入口與示範後端、`app/ui0_*`、`freeze_manifest.py`、`experiments/freeze/`、`experiments/e1_prep/`；「範圍」欄不變；技術選擇與 PD-5 依 PD-5 record；預算只補 C3 的估計花費並寫明是估計 | 第 6 節 #50～#54；檔案清單逐一對照 `git ls-tree`（第 8.3 節）；既有 15 列的「範圍」欄逐字相同（新增 3 列的範圍寫「—」並在表下說明不新增 Must／Should） | 符合 |
| (4) §9.2 | `app` 列依 DD-APP-3；其他列只在與程式不一致時更新並附依據 | 第 6 節 #55～#60；匯入的核對在第 8.3 節 | 符合 |
| (5) §9.7 | 依 DD-DOC-5 的兩張表；涵蓋 SPEC-DOC 第 4.1 節全部列，加 Rider Profile 檔、詞彙表檔、正式入口的設定；第二張表至少涵蓋 DD-DOC-5 的 11 項 | 第 8.4 節的涵蓋對照 | 符合 |
| (6) Tracked items | 第 9 節分配給 DOC-1 的每一項有修改與位置 | 第 6.2 節 | 符合（RV-6 的 §9.3 部分、C-8-2 的程式部分不在 DOC-1 能改的範圍，見 C-1、C-2） |
| (7) WD-2 的 §5 改寫 | 「私有 GPX 不離開本機」改為 NFR2 的形式 | 第 6 節 #9 | 符合 |
| (8) DD-DOC-4 保留 | Algorithm 1 區塊、§3 Mermaid 區塊、§13.1～§13.5 位元相同；§1、§2.1 FR 表、§6.1 算式區塊、Change Log 既有列也相同 | 第 8.2 節 | 符合 |
| (9) E-1～E-8 | 見第 8 節 | 第 8 節 | 符合（E-4 有 README 的 4 筆命中屬 DOC-4，見 C-3） |

## 6. 變更表與 claim-to-source（E-3）

位置欄的行號是修改後 `DESIGN.md` 的行號；「舊」是摘要。依據欄的路徑都相對於 repo 根目錄；`records/` 指 `docs/governance/records/`。

### 6.1 逐處變更

| # | 位置 | 舊（摘要） | 新（摘要） | 依據 |
| --- | --- | --- | --- | --- |
| 1 | 檔首 3–10 | 無 | 現況區塊：已實作的模組清單（ST-1）、兩個入口、BLOCKED／NOT RUN／尚未實作的摘要、E1 凍結、C3、OC-1 的 AB 沒有 PASS；歷史標示句 | 模組清單：`git ls-tree 9cc4773` 與九份 phase acceptance 的結論列；兩個入口：`records/decisions/decision-20261126-spec-app-phase-acceptance.md` §5 AB-1 列、§8；`derivation-spec-app.md` DD-APP-1、DD-APP-2；BLOCKED 項：同一 record §6 第二表；E1：`experiments/freeze/FM-20261120-01.json`、`records/worklog/20261120-e1-freeze.md` §9；C3：`records/worklog/20261120-c3-smoke.md` §11.2；AB：各 phase acceptance 的狀態節（例：APP §11） |
| 2 | §2.3 配速列（93） | 停等寬放「尚未實作」 | 「已實作（以合成資料測試）」 | `records/decisions/decision-20261118-spec-b1-phase-acceptance.md`（ACCEPT，#10、#11）；`src/moto_copilot/pace/table.py`；`derivation-spec-b1.md` §5 |
| 3 | §4.1 表後（201） | 無 | 現況：LLM 三步驟只以腳本化 transport 測試、真實呼叫 BLOCKED；路線、配速、油量、Validator 已實作；天氣、日照、加油站、路況、知識庫尚未實作 | PLN phase acceptance 結論列；`derivation-spec-pln.md` W-PLN-LIVE；R1、B1、VAL phase acceptance；`src/moto_copilot/sources/__init__.py` 的說明（只有 `fuel`）；`src/moto_copilot/kb/` 不在 `ls-tree` |
| 4 | §4.1 路線工具標題（203） | 「CR-01，尚未實作」 | 已實作（以合成資料測試），真實路線請求 NOT RUN | R1 phase acceptance（ACCEPT）；`src/moto_copilot/routing/`；APP phase acceptance §9 NR-APP-LIVE |
| 5 | §4.1 路線工具段內（203） | 輸入保護只寫設計 | 新增一句：已實作（`planner/guard.py`，PLN-1），以樣式比對擋下門牌與座標的常見寫法，限制見 §12（WD-3） | `derivation-spec-pln.md` §6.1（PLN-1 `guard.py`）；PLN phase acceptance；APP phase acceptance §5 AB-10 列（「輸入保護是樣式比對」） |
| 6 | §4.1 Rider Profile 段末（205） | 無 | 現況：`RiderProfile`、休息的對應與排入、出發油量的表單檢查已實作；設定檔的格式與位置尚未實作 | `src/moto_copilot/planner/profile.py`（`class RiderProfile`）、`breaks.py` 的 docstring、`form.py`（`start_fuel_missing`）；APP phase acceptance §6 TI-APP-CONF-1（「Profile 與詞彙表檔的格式與位置」） |
| 7 | §4.2 節首（209） | 無 | 現況：規則 1、2、4、5、狀態與排序、規則 3 的範圍判定已實作；規則 3 的產品判定 BLOCKED；定義不變 | B1 phase acceptance（#8）；VAL phase acceptance 結論列（「規則 3 的判定 W-VAL-R3 BLOCKED」）；`derivation-spec-val.md` W-VAL-R3；`src/moto_copilot/validator/`（`rules.py`、`rule2.py`、`rule3.py`、`rule5.py`、`status.py`） |
| 8 | §5 公路與地標詞彙表列（283） | 無狀態 | 「尚未實作（§9.7）」 | `kb/` 不在 `ls-tree`；APP phase acceptance §6 第二表 W-PLN-KB、G-KB |
| 9 | §5 目標路線 GPX 列（282） | 「私有 GPX 不離開本機，幾何不進版控」 | 「私有 GPX 與它的幾何不進版控，也不送到第三方（NFR2）」 | WD-2（`derivation-spec-doc.md` §5.6）；NFR2（§2.2，語義不變：不進版控、不送第三方） |
| 10 | §5 鄉鎮界線列（285） | 「尚未查證（SB-3）」 | 保留；加「路段對應鄉鎮 BLOCKED（§9.7）」 | `derivation-spec-rte.md` W-RTE-TOWN（「界線資料…的版本與授權條款尚未查證」）；RTE phase acceptance 結論列 |
| 11 | §5 表後（297） | 無 | 現況：有程式的來源與尚未實作／BLOCKED 的來源 | `ls-tree 9cc4773`；R1、RTE phase acceptance；APP phase acceptance §6 第二表 |
| 12 | 資料處理流程第 3 項（307） | 「2026-11-15 定案，尚未實作」 | 「已實作（以合成資料測試，SPEC-B1 的 #9）」 | `derivation-spec-b1.md` §5 #9（停等事件與三種分類）；B1 phase acceptance；`src/moto_copilot/ingest/segments.py` docstring |
| 13 | 第 5 項（309） | 「CR-01，尚未實作」 | 「新檔案的上傳、合併與以內容去重複尚未實作，§9.7」 | APP phase acceptance §5 AB-3 列（「上傳、合併、去重複、Profile 更新（G-ING）不在本分配」）、§6 第二表 G-ING |
| 14 | 第 6 項（310） | 「CR-01，尚未實作」 | 配速表的重建已實作；涵蓋度摘要只以合成資料示範；由上傳觸發的 Profile 更新尚未實作 | B1 phase acceptance（#10）；APP phase acceptance §5 AB-3 列 |
| 15 | 目標路線的標題（312） | 「CR-01，尚未實作」 | 第 1、2、3、5 項已實作（SPEC-R1、SPEC-RTE）；第 4 項 BLOCKED | `derivation-spec-rte.md` §2 第 30 行（第 1、2、3、5 項屬 SPEC-RTE，第 4 項屬 SB-3）；RTE、R1 phase acceptance |
| 16 | 第 3 項（316） | 只寫投影的設計 | 新增 FP-2～FP-5 的摘要與「200 m 與投影的方式…沒有以真實資料驗證（FP-7）」 | `derivation-spec-rte.md` §4 FP-2～FP-5、FP-7（TI-RTE-DOC-1 的 §5 部分，DD-DOC-4 例外：新增句子並引用） |
| 17 | 行程挑選原則（320） | 「1 趟維持排除，等專題負責人重新裁決」 | 「1 趟維持排除（專題負責人 2026-11-20 的 AQ-2…）」 | `records/decisions/decision-20261120-e1-freeze-preparation.md` 第 18 行（acceptor 指示原文「AQ-2：維持原本排除的 1 趟」）、第 419 行（「既定排除的 1 趟維持不變」） |
| 18 | v0.3 前言 (2)、(3)（326） | `turnaround`「草稿，待 Ticket 實作」；停等寬放欄位「尚未實作」 | 都改為已實作（以合成資料測試） | R1-1、RTE-2（`routes/checkpoints.py` docstring 列出 `turnaround`）；B1 phase acceptance（#7） |
| 19 | v0.3 前言（326） | 「驗證程式與契約測試仍然依 v0.2 檢查…程式與本節不一致」；fixture 待改名 | 已依 v0.3 檢查（#7、R1-1）；CL-R1-13 的 ID 樣式語義；fixture 已是 `user-01` | `src/moto_copilot/contracts/__init__.py`（「Data contracts v0.3」）、`__main__.py`；B1、R1 phase acceptance；`records/decisions/decision-20261118-issue13-c131.md` CL-R1-13、RV-6、RV-7；`tests/fixtures/contract_v02/mock_dataset.json`（`"pace_version": "user-01"`） |
| 20 | 契約 1 公開版（361） | 「E1 Lite 只使用公開版的欄位，所以結果可以由公開資料重現」 | 保留定義句；加現況：凍結時公開版沒有進 git（A-6），只能以版控外的檔案重現 | `decision-20261120-e1-freeze-preparation.md` G-11（「公開版衍生路段表維持 A-6 的預設（不進 git）」）、第 369 行的 G-DOC 列；`FM-20261120-01.json` 的 `derived_segments`（只有檔名與 `sha256`） |
| 21 | 契約 2 檢查點 `kind`（426） | 「草稿，待 Ticket 實作」 | 驗證程式（R1-1）與 `routes` 的產生（RTE-2）已實作 | 同 #18 |
| 22 | 契約 2 不變條件 4、5（436–437） | 「v0.3 新增（草稿）」 | 「驗證程式已實作（R1-1）」 | R1 phase acceptance；c131 RV-6（「`turnaround` 與不變條件 4、5 已在驗證程式實作」） |
| 23 | 來回行程與 `waypoint` 段末（439） | 「尚未實作」 | 檢查點的產生（RTE-2）與騎士指定休息的對應（PLN-2）已實作 | `routes/checkpoints.py` docstring（`waypoint`、`turnaround`）；`planner/breaks.py` docstring（`map_rider_breaks`）；RTE、PLN phase acceptance |
| 24 | `target_gpx` 的雜湊（441） | 「路線目錄要不要另記這個雜湊尚未定」 | 不另記、不新增欄位（DD-R1-1），附理由 | `derivation-spec-r1.md` DD-R1-1（RV-3） |
| 25 | Profile 更新後的路線段末（443） | 「尚未實作」 | RI-1～RI-3 已實作（`routes/rebuild.py`，RTE-4） | `derivation-spec-rte.md` §6.4（RTE-4 是 RI-1～RI-3 與 `rebuild.py`）；RTE phase acceptance |
| 26 | 路線快照標題（445） | 「CR-01，尚未實作」 | 已實作（`snapshot.py`、`store.py`，R1-2） | `derivation-spec-r1.md` R1-2；`src/moto_copilot/routing/__init__.py` docstring；R1 phase acceptance |
| 27 | 快照 bullets 新增一項（458） | 無 | 圖資日期取自 `tileset_last_modified`（CL-R1-26）；不稱為 OSM 擷取日期、不表示已確認最新（TI-C16-2） | `decision-20261118-issue16-c161.md` CL-R1-26、RV-13；R1 phase acceptance §7 TI-C16-2 列 |
| 28 | 路線模組的確定性規則（461） | 「**都尚未實作**」 | 逐項的實作狀態（routing、coverage、breaks）；真實路線請求 NOT RUN；CL-R1-\* 的引用位置 | R1、RTE（RTE-3 `coverage.py`）、PLN（PLN-2 `breaks.py`）phase acceptance；APP phase acceptance §9 NR-APP-LIVE |
| 29 | 規則表：快照與 ID 列（465） | 無 | 實作的取位（CL-R1-14）與 `RG-` 的 half-up（CL-R1-18） | `decision-20261118-issue14-c141.md` RV-8、RV-9 的文字 |
| 30 | 規則表：Snapshot Mode 列（467） | 無 | 遇到無法讀成合格快照的項目時停止（CL-R1-17、20） | `decision-20261118-issue14-qalt1.md` CL-R1-20、`decision-20261118-issue14-c141.md` CL-R1-17、RV-10 |
| 31 | 規則表：國道檢查列（468） | 無 | 道路屬性查詢回應有警告時視為無法驗證（CL-R1-27） | `decision-20261118-issue16-c161.md` RV-12 的文字 |
| 32 | 規則表：目標 GPX 列（473） | 無 | 騎士指定的折返位置以最接近的可用軌跡點實現、不內插、共用分界點（CL-R1-22） | `decision-20261118-issue15-c151.md` RV-11 的文字（TI-C15-1 的 GPX 分界部分） |
| 33 | 契約 3 `category_scheme` 列（483） | 無 | `curv-tercile-<c1_max>-<c2_max>`（CL-B1-4 第 4 項）；`ingest` 是 `curv-spike0-80-250`；驗證程式不依它還原門檻 | `derivation-spec-b1.md` CL-B1-4 第 4 項（RV-4）；`decision-20261118-issue10-pace-contract.md` §2（第 33 行）、§3.2 第 2 項（「驗證程式不解析 `category_scheme`、不還原門檻」） |
| 34 | §6.1 第一段（571） | 「**都尚未實作**：`src/` 的 Spike 版仍是舊的算法…」 | 已實作（#9、#10、#11），B1 phase-accepted 2026-11-18；真實行程只在凍結前執行；ETA 誤差的評估 NOT RUN | B1 phase acceptance（檔名日期 2026-11-18）；`derivation-spec-b1.md` §5；`records/worklog/20261120-e1-freeze.md` §9.2（S2 重建、S5 `freeze.py`） |
| 35 | 分級門檻的規則（609） | 無 | 實作的 `category_scheme` 格式（RV-4） | 同 #33 |
| 36 | 對規則 1 的影響（629） | 「也是 Spike 版現行的算法」；「還沒有實作」 | 「也是當時 Spike 版的算法」；已實作（#10、#11），真實行程上的評估 NOT RUN，規則 1 的可信度仍是限制 | B1 phase acceptance；E1 phase acceptance 結論列（「E1 Lite 的任何結果 NOT RUN」） |
| 37 | 停等寬放是 Must（630） | 「已核准、尚未實作的契約變更」「同樣尚未實作」 | 「已核准的契約變更」＋「這些都已實作」；新增 G-REG 的現況（−3.7%、16 折、±10%、PASS，不是 E1 Lite 的結果） | B1 phase acceptance；`records/worklog/20261120-e1-freeze.md` §9.2 S3 列與 §9.3 的 G-REG 輸出（`counted folds: 16`、`mean signed ride-time error: -3.7%`、`limit: ±10%`、`verdict: PASS`，標籤「not an E1 Lite result」）。數字逐字引用（WD-6） |
| 38 | `ingest` 的已知問題（631） | 只有發現 | 新增：已由 #9 修正，不到 3 秒的停等事件算進移動時間 | `derivation-spec-b1.md` §5 #9；§6.1 的定義表（疑似 GPS 假停留算進移動時間） |
| 39 | 停等寬放的試算（633） | 「試算在現行 `ingest` 之上…」 | 「當時的 `ingest`」；新增現況：實作後的程式建立了 `research-01`，檔案不進 git，凍結清單記錄 SHA-256 | `FM-20261120-01.json`（`research_pace.pace_version = research-01`、`file`、`sha256`）；`records/worklog/20261120-e1-freeze.md` §9.2 S5；`decision-20261120-e1-freeze-preparation.md` 第 18 行（「研究用配速表不進 Git」） |
| 40 | §6.2 節首（665） | 無 | 現況：程式與分析計畫已凍結、正式執行 NOT RUN、`landmarks: null` 使路線引擎時間未比較、沒有任何結果 | E1 phase acceptance；`FM-20261120-01.json`（`landmarks` 是 `null`）；`decision-20261120-e1-freeze-preparation.md` G-10、AQ-3 |
| 41 | 分析計畫列（676） | 「其餘項目**尚未寫定**」 | 「其餘項目當時尚未寫定；現況：`E1-AP-v1` 已寫定（2026-11-18）並由 `FM-20261120-01` 凍結」 | `experiments/e1_lite/ANALYSIS_PLAN.md` 檔首（`plan_id: E1-AP-v1`、寫定日期 2026-11-18）；E1 phase acceptance §RV-E1-1～3 列；`FM-20261120-01.json` 的 `analysis_plans`；W-FREEZE §9.2 S5、S6 |
| 42 | 保留行程套用結果段末（695） | 無 | 第 1 條的「等專題負責人重新裁決」由 AQ-2 回答；凍結前的角色核對以 16／4／1 通過 | 同 #17；`records/worklog/20261120-e1-freeze.md` §9.2 S1 R0（對齊檔）列與 §9.3 的輸出（`pace: 16`、`holdout: 4`、`other role: 1`、`verdict: PASS`） |
| 43 | 配速的計算方法段（701） | 「所以這部分的結果可以由公開資料重現」 | 「但…公開版沒有進 git，所以這部分目前只能以版控外的檔案重現」 | 同 #20（E1 凍結準備交給 G-DOC 的第二項） |
| 44 | 資料範圍檢查（703） | 「**尚未執行**」 | 已在 2026-11-20 凍結前執行一次（AQ-1 選項 A：只描述、只報告、不產生排除規則，不是 E1 Lite 的結果） | `records/worklog/20261120-e1-freeze.md` §9.2 S4 列與 §9.3 的 AQ-1 輸出標籤；`decision-20261120-e1-freeze-preparation.md` 第 18 行（AQ-1：執行 2026/11/14 資料範圍檢查）、第 431 行 |
| 45 | §6.3 節首（716） | 無 | 現況：E2 尚未實作、`experiments/e2/` 尚未建立、NOT RUN；E2 的 API 支出沒有授權 | `ls-tree 9cc4773`；APP phase acceptance §8（「G-E2…都還沒有 derive」）；`decision-20261120-pd5-model.md` §2 |
| 46 | §7 段末（835） | 無 | 現況：知識庫與詞彙表尚未實作且 BLOCKED；`PlaceVocabulary` 只是型別；`citations` 還沒有來源 | `ls-tree`（沒有 `kb/`）；APP phase acceptance §6 第二表 W-PLN-KB、G-KB；`derivation-spec-pln.md` W-PLN-KB；`planner/profile.py`（`PlaceVocabulary`）；APP phase acceptance §5（「AB-9（W-PLN-KB，BLOCKED；RS-6 只提供 `citations` 的顯示）」） |
| 47–49 | §9.1 前言（915） | 「規劃中的程式結構。已建立的只有…其餘**尚未建立**」 | 依 `9cc4773` 的位置；「尚未建立」的意思；指向 §9.7 | `git ls-tree -r --name-only 9cc4773 -- src app experiments tests` |
| 50 | §9.1 表（917–936） | 15 列，位置多為「尚未建立」「Spike 版已建立」「仍依 v0.2」 | 位置欄改為實際的檔案與狀態；新增 `plan/`、UI-0、M1-B 三列（範圍「—」）；`cr01_checks` 改為已進版控 | 逐列對照 `ls-tree`（第 8.3 節）；ingest 重建需要清單：`issue-9.md` C-9-4；routing 的 `http_transport.py`：c161 RV-14、CL-R1-25；`routes/catalog.py` 是 M1-B Spike：該檔 docstring；各 Spec 的 Ticket 對應：各 derivation §5／§6；UI-0：UI0 phase acceptance、UI Delta Gate record |
| 51 | §9.1 表下說明（938） | 無 | 範圍寫「—」的三列不新增 Must／Should | §9.1「範圍」欄不改（DD-DOC-4）；§2.3 |
| 52 | 技術選擇（942） | 「Python、pandas、Streamlit 1.67.0…具體模型在 Smoke Test 之後選定」 | 依 `pyproject.toml`：`>=3.11`、只在 3.11.2 執行過、jsonschema、Streamlit 1.67.0、pandas 沒有使用、`anthropic>=2.8`；模型 `claude-sonnet-5-5` | `git show 9cc4773:pyproject.toml`；`git grep "import pandas"` 在 `src`、`app`、`experiments` 為 0；APP phase acceptance §9 NV-PY、R1 phase acceptance §7 NV-PY；PD-5 record |
| 53 | PD-5 段（944） | 「目前**尚未選定**，真實 API 測試…NOT RUN…C3 目前 BLOCKED／NOT RUN」 | 已選定 `claude-sonnet-5-5`；依據 C3 的 LLM 半部第二次執行的結果；技術檢查的界線；C3 整體不是 PASS；§13 的舊狀態是當時的紀錄 | `decision-20261120-pd5-model.md`（結論、§1 表、§2）；`records/worklog/20261120-c3-smoke.md` §9.3（haiku dev P1 8/9、`meets_bar` false；sonnet 全部通過；opus 未測）、§11.2（C3 整體不是 PASS） |
| 54 | 預算 bullets 新增一項（980） | 無 | C3 兩次合計估計 US$0.257251，在 US$3 之內；是估計，不是帳單 | `records/worklog/20261120-c3-smoke.md` §9.3（「兩次 run 合計估計花費…US$0.257251」「不是 Anthropic 的帳單」）、§11.2。預算的既有條文沒有改 |
| 55 | §9.2 `routing` 列（988） | 依賴含 `kb` | 保留原文；加：基線匯入 `contracts.schemas`、`ingest.geometry`、`ingest.segments`；`kb` 尚未實作，位置由呼叫者提供 | `git grep "from \.\." 9cc4773 -- src/moto_copilot/routing/`；`planner/run.py` docstring（`ctx.resolve_route`）；`derivation-spec-pln.md` W-PLN-RREQ |
| 56 | §9.2 `planner` 列（993） | 依賴含 `kb`，沒有 `routes`、`plan` | 加：基線另外匯入 `routes`、`plan`、`contracts.validate`；`kb` 尚未實作 | `git grep "from \.\." 9cc4773 -- src/moto_copilot/planner/` |
| 57 | §9.2 `kb` 列（994） | 限制「—」 | 「尚未實作（§9.7）」 | `ls-tree` |
| 58 | §9.2 新增 `plan` 列（995） | 無 | 依賴 `contracts.schemas`；被 `validator`、`planner`、`sources`、`app` 依賴 | `git grep "from \.\." 9cc4773 -- src/moto_copilot/{plan,validator,planner,sources}/`；`app/mtc_app` 的 `from moto_copilot.plan …` |
| 59 | §9.2 `app` 列（996） | 依賴「`planner`；`ingest` 與 `pace`…」；限制只有版面 | 保留原文；依 DD-APP-3 寫出兩入口、頁面、示範後端、UI-0 的可匯入與不匯入；CL-APP-1、CL-APP-11；`ingest`（上傳）還沒有接上 | `derivation-spec-app.md` DD-APP-3、CL-APP-1、CL-APP-11（TI-APP-DOC-1 的 §9.2 部分）；以 `git grep` 核對 `app/` 的實際匯入一致（第 8.3 節） |
| 60 | §9.2 `experiments/e1_lite` 列與新增 `e1_prep` 列（997–998） | 依賴「`ingest`、`pace`」 | 加：另外匯入 `contracts`、`routing`；新增 `e1_prep` 列 | `git grep "^from moto_copilot" 9cc4773 -- experiments/e1_lite experiments/e1_prep`（`run_e1.py:103` 匯入 `moto_copilot.routing`） |
| 61 | §9.3 節首（1005） | 無 | 一行：本節是 2026-11-15 的計畫與狀態，不修改；現況以 §9.7 為準 | DD-DOC-1（「§9.3、§9.4 可在節首加一行指向 §9.7 的說明，由 DOC-1 做」） |
| 62 | §9.4 節首（1064） | 無 | 同上 | 同上 |
| 63 | §9.5（1092） | 「目前**全部尚未完成**」 | 保留；補充：README 與本文件依 G-DOC 更新中、Contributions 還沒寫、PPT／Video 與繳交不在 OC-1 範圍 | `derivation-spec-doc.md` §1（OC-1 §2.2：Final PPT、Final Video 與任何繳交、發布不在範圍內）、§7（W-DOC-FINAL：Contributions 之後寫）；run record 檔首（Run scope） |
| 64 | §9.6 開發流程段（1112） | 「目前在 Spec 階段：SPEC-001 是…Draft v0.1，尚未凍結；Tickets 尚未建立」 | SPEC-001 仍是 Draft v0.2、凍結沒有批准；實作依 OC-1 與 DA derive 的 Specs；Tickets 是 Issues #7～#46 | `docs/spec/SPEC-001-plan-schema.md` 檔首狀態列（「Draft v0.2…凍結尚未批准」）；各 phase acceptance 的 Tickets 列（#7–#11、#12、#13～#16、#17～#23、#24～#27、#28–#29、#30–#32、#33–#38、#39–#42）；run 6 record §4（#43～#46） |
| 65 | §9.6 UI Gate 段末（1116） | 無 | 現況：UI-0 已實作，UI Delta Gate PASS／ACCEPTED（專題負責人 2026-11-20）；正式整合是 SPEC-APP | `decision-20261120-ui-delta-gate.md`（結論列、§2 原文）；UI0 phase acceptance；APP phase acceptance Tickets 列 |
| 66 | §9.6 預計交付段末（1154） | 「正式的 Streamlit 介面尚未實作」 | 之後由 SPEC-APP 實作；示範（模擬）／正式入口不能規劃；原型不修改 | APP phase acceptance §2、§5；DD-APP-1 |
| 67 | 新增 §9.7（1160–1214） | 無 | DD-DOC-5 的兩張表 | 逐列的依據寫在表內（第 8.4 節） |
| 68 | Change Log 表尾（1328） | 無 | 2026-11-26 一列，只寫 DOC-1 的變更 | DD-DOC-1（Change Log 每張 Ticket 一列）；本表 |

### 6.2 Tracked items（AC (6)）

| Tracked item | DOC-1 的部分（SPEC-DOC 第 9 節） | 修改與位置 |
| --- | --- | --- |
| TI-APP-DOC-1 | §9.1、§9.2 的 `app` 列 | #50（`app/` 列與 UI-0 列）、#59 |
| TI-PLN-DOC-1 | §9.1 的 `planner`（主程式）、`sources`、`plan` 列與 PD-5 的「尚未選定」 | #50（planner、sources 列）、#50／#58（`plan` 列）、#53 |
| TI-RTE-DOC-1 | §5「目標路線」第 3 項的 FP-2～FP-5、§9.1 的 `routes` 列 | #16、#50。F-SIA-RTE-02（`routes/__init__.py` 的說明）是程式，延後（SPEC-DOC 第 9 節），本 Ticket 沒有動 |
| RV-3 | §5 契約 2 的 `target_gpx` 雜湊 | #24 |
| RV-4 | 契約 3 與 §6.1 的 `category_scheme` 格式 | #33、#35 |
| RV-6 | §5 v0.3 前言、契約 2 的 `kind` 與不變條件 4、5、§9.1 `contracts` 列、§9.3 最小資料契約段 | #18、#19、#21、#22、#50；**§9.3 的部分沒有改**（DD-DOC-1 不允許），以 #61 的節首說明代替（C-1） |
| RV-7 | ID 樣式（DESIGN 部分） | #19（CL-R1-13）；SPEC-001 部分延後（TI-DOC-SPEC-1） |
| RV-8、RV-9 | 取位、`RG-` 的取整 | #29 |
| RV-10 | 快照選取遇到壞項目時停止 | #30（CL-R1-17、20）。CL-R1-21（R1-4 不攔下存放錯誤）是 SPEC-001 7.11 的狀態欄文字，沒有寫入 DESIGN |
| RV-11、TI-C15-1 | GPX 分界的文字 | #32；TI-C15-1 的顯示部分屬 G-APP，不在 DOC-1 |
| RV-12 | 道路屬性查詢的警告 | #31 |
| RV-13、TI-C16-2 | 圖資日期的用語 | #27 |
| RV-14 | §9.1 `routing` 列、`http_transport.py` | #50 |
| TI-C14-5 | `FrozenEntry` 的對應 | 屬 G-E2（SPEC-DOC 第 9 節），沒有 DESIGN 的修改 |
| C-8-2 | 實作狀態 | `src/moto_copilot/__init__.py` 的過時說明是程式，DOC-1 不得修改（C-2）；DESIGN 的狀態由 #1、#50、§9.7 處理 |
| C-8-4 | `validator` 的狀態 | #7、#50、§9.7 |
| C-9-4 | 重建需要清單 | #50（ingest 列）；§10／README 屬 DOC-4，§12 的殘餘屬 DOC-3 |
| C-10-6 | §6.1「都尚未實作」 | #34、#36、#37 |
| C-11-4 | 契約 4 的 `stop_allow_s` 等 | #18（v0.3 前言 (3)）、#37 |
| RV-E1-1、RV-E1-2 | §6.2「其餘項目尚未寫定」、§9.1 的凍結相關列 | #41、#50（contracts 列的 `freeze_manifest.py`、E1 Lite 列的 `experiments/freeze/`、`e1_prep/`）。RV-E1-3（§10）屬 DOC-4 |
| E1 凍結準備交給 G-DOC 的第二項 | §6.2「可以由公開資料重現」 | #20、#43（`landmarks: null` 與 G-REG、AQ-1 寫入限制屬 DOC-3；#37、#40、#44 只寫狀態，不寫限制） |
| C3 的狀態 | §9.1、§9.7 | #53、#54、#67 |
| PD-5 的文件同步 | §9.1 | #52、#53 |
| C-2、C-3 的文字條件（WD-2、WD-6） | 全部 | #9；第 8.5 節的掃描 |

## 7. 狀態清單（AC (1)）

以修改前的 `DESIGN.md`（`git show 0ccae48:DESIGN.md`）盤點 DOC-1 區段（檔首、§2、§4.1、§4.2、§5、§6、§7、§9）中出現 AC (1) 關鍵字（「尚未實作」「尚未建立」「尚未選定」「尚未完成」「尚未寫定」「已建立」「Spike」「NOT RUN」「BLOCKED」「仍依 v0.2」「待…確認」，另加「尚未執行」「尚未決定」「草案」「草稿」「Draft」「尚未查證」「尚未定」「尚未核准」「尚未批准」「等專題負責人」）的每一行。行號是修改前的行號。

| 舊行 | 區段 | 出現的關鍵字 | 判定 | 依據／理由 |
| --- | --- | --- | --- | --- |
| 3 | 檔首第 1 段 | 尚未實作、已建立×2、Spike×2、NOT RUN | 保留（逐字），標為歷史 | DD-DOC-4（檔首三段逐字保留）；新的現況在變更 #1 |
| 4 | 檔首第 2 段 | 尚未實作×5、BLOCKED×3、NOT RUN×3、Draft、尚未批准 | 保留（逐字），標為歷史 | 同上 |
| 85 | §2.3 配速 | 尚未實作 | 更新 | 變更 #2 |
| 96 | §2.3 Should 順序 | 待專題負責人確認 | 保留 | A-7：在 `docs/governance/records/` 以限定路徑搜尋「可下載的計畫檔」沒有命中，找不到確認紀錄 |
| 193 | §4.1 路線工具 | 尚未實作；草案（SPEC-001 7.12） | 更新（標題）；「草案」保留 | 變更 #4；SPEC-001 檔首仍是 Draft v0.2 |
| 219 | §4.2 代表候選 | 待專題負責人確認 | 保留 | A-7：搜尋「簡化代表候選」沒有確認紀錄 |
| 247 | §4.2 預報時段 | 草案（SPEC-001 7.13）；「要等 C3 的真實 API 驗證」 | 保留 | SPEC-001 仍是草稿；C3 的氣象署半部 BLOCKED（C3 worklog §11.2） |
| 273 | §5 鄉鎮界線 | 尚未查證 | 保留，另加 BLOCKED | 變更 #10 |
| 293 | 處理流程第 3 項 | 尚未實作 | 更新 | 變更 #12 |
| 295 | 第 5 項 | 尚未實作 | 更新（仍是尚未實作，附白話的 work item，ST-3） | 變更 #13 |
| 296 | 第 6 項 | 尚未實作 | 更新 | 變更 #14 |
| 298 | 目標路線標題 | 尚未實作 | 更新 | 變更 #15 |
| 306 | 行程挑選原則 | 等專題負責人（重新裁決） | 更新 | 變更 #17 |
| 308 | v0.3 小節標題 | Draft | 保留 | 標題是文件的版本標示；沒有紀錄改變 v0.3 的文件狀態；改標題會改錨點。實作狀態寫在 #19 |
| 310 | v0.3 狀態段 | Draft、Spike×2 | 保留 | 同上；Spike 是 v0.2 的歷史（「Frozen for M1 Spike」） |
| 312 | v0.3 前言 | 草稿、尚未實作、（依 v0.2） | 更新 | 變更 #18、#19 |
| 316 | 契約範圍 | Spike | 保留 | 歷史描述（契約當初涵蓋 Spike 需要的資料），不是現況陳述 |
| 329 | 共通規則・實體格式 | Spike | 保留 | 同上（「在 Spike 決定」） |
| 412 | 契約 2 `kind` | 草稿 | 更新 | 變更 #21 |
| 422 | 不變條件 4 | 草稿 | 更新 | 變更 #22 |
| 423 | 不變條件 5 | 草稿 | 更新 | 變更 #22 |
| 425 | 來回行程與 `waypoint` | 尚未實作 | 更新 | 變更 #23 |
| 427 | `target_gpx` 的雜湊 | 尚未定 | 更新 | 變更 #24 |
| 429 | Profile 更新後的路線 | 尚未實作 | 更新 | 變更 #25 |
| 431 | 路線快照 | 尚未實作 | 更新 | 變更 #26 |
| 446 | 路線模組的確定性規則 | 尚未實作 | 更新 | 變更 #28 |
| 556 | §6.1 第一段 | 尚未實作、Spike | 更新 | 變更 #34 |
| 594 | 分級門檻的規則 | Spike（「沿用 M1 Spike 與檢查 C2 的規則」） | 保留 | 規則的來源說明；另加 #35 |
| 614 | 對規則 1 的影響 | Spike（「Spike 版現行的算法」）；「還沒有實作」 | 更新 | 變更 #36 |
| 615 | 停等寬放是 Must | 尚未實作×2 | 更新 | 變更 #37 |
| 616 | `ingest` 的已知問題 | Spike | 保留，另加現況 | 變更 #38 |
| 618 | 試算（沒有關鍵字） | 「現行 `ingest`」 | 更新 | 變更 #39 |
| 659 | E1 分析計畫列 | 尚未寫定 | 更新 | 變更 #41 |
| 671 | 保留行程選取規則第 1 條 | 等專題負責人（重新裁決） | 規則文字保留；現況寫在同節的套用結果段 | 第 1 條是 2026-11-15 凍結的規則文字，不改寫；變更 #42 |
| 682 | 已知的污染 | Spike×3 | 保留 | 歷史事實（新的保留行程在 M1 Spike 中當過配速行程）；限制屬 DOC-3 |
| 684 | 配速的計算方法 | Spike；「可以由公開資料重現」 | Spike 保留；重現的句子更新 | 變更 #43 |
| 686 | 資料範圍檢查 | 尚未執行 | 更新 | 變更 #44 |
| 730 | 來回行程規則 3 的題目 | 待確認 | 保留 | A-7（lead 寫定、待確認的部分；找不到確認紀錄） |
| 737 | 跨時段題的判定 | 草案（SPEC-001 7.13） | 保留 | SPEC-001 仍是草稿 |
| 743 | 時間相依的 Oracle | 尚未決定 | 保留 | G-E2 沒有 derive，沒有決定的紀錄；節首另加 #45 |
| 776 | 敏感度分析 | 待確認 | 保留 | A-7 |
| 786 | E2 的時程 | 草稿（題庫草稿）、尚未決定 | 保留 | 計畫文字；同 743 |
| 896 | §9.1 前言 | 已建立、Spike、尚未建立 | 更新 | 變更 #47–49 |
| 900–914 | §9.1 表 | 尚未建立、已建立、Spike、尚未實作、仍依 v0.2 | 更新 | 變更 #50 |
| 920 | PD-5 | 尚未選定、NOT RUN×2、BLOCKED | 更新 | 變更 #53 |
| 947 | 測試設定「沒有憑證時」 | NOT RUN | 保留 | 是 Smoke Test 的規則（沒有憑證時維持 NOT RUN），不是現況陳述 |
| 952 | 預算 | 尚未核准（E2 的支出） | 保留 | `decision-20261120-pd5-model.md` §2（開發、Demo 與 E2 的 API 支出都沒有授權）仍成立 |
| 970 | §9.2 `app` | 待專題負責人確認（UI_CR01_DELTA） | 保留 | `docs/ui/UI_CR01_DELTA.md` 檔首仍是「提案，等專題負責人確認」；UI Delta Gate 的裁決對象是 UI-0 Skeleton，不是 DELTA 文件本身（A-7） |
| 984–1026 | §9.3 | Spike、尚未批准、草稿、待專題負責人確認、已建立、仍依 v0.2 | 保留（不修改） | DD-DOC-1：§9.3 不修改，只加節首一行（#61）。其中第 1007 行「驗證程式仍依 v0.2 檢查」已過時，見 C-1 |
| 1061 | §9.5 | 尚未完成 | 保留，補充 | 變更 #63（仍無任何一項必繳項目完成） |
| 1081 | §9.6 開發流程 | Spike、草稿、Draft、尚未凍結、尚未建立 | 更新 | 變更 #64（「Pre-Spec Technical Spike」的例外說明保留） |
| 1083 | CR-01 重開的 UI 項目 | 待專題負責人確認 | 保留 | 同 970 |
| 1091 | Trip Planner 列 | 待確認（三項提案） | 保留 | A-7：找不到確認三項的紀錄 |
| 1107 | 設計要求 | 待確認（UNKNOWN 的待確認事項） | 保留 | 不是狀態陳述，是介面規則 |
| 1123 | §9.6 預計交付 | 尚未實作 | 更新 | 變更 #66 |

更新後的句子使用的用語：「已實作（以合成資料測試）」只用在基線有程式、所屬 Spec 已 phase-accept 的能力，括號沒有省略（ST-1）；示範入口與 UI-0 一律「示範（模擬）」並寫明合成資料、腳本化的 Planner、不是實際執行（ST-2）；「尚未實作」都附白話的 work item（ST-3）；「BLOCKED」都附缺少的項目（ST-4）；「NOT RUN」只用在沒有執行過的實驗、真實 API、真實資料與真實路線請求（ST-5）；「NOT VERIFIED」只用在真實道路名稱、其他 Python 版本與平台、真實資料在介面上的表現（ST-6）；「PASS」只用在 G-REG（凍結前的技術檢查）、UI Delta Gate、C1、C4b（既有文字），每一處都寫明是哪一項檢查或 gate，且 G-REG 寫明不是 E1 Lite 的結果（ST-7）；「完成」「已驗證」沒有用來描述產品、實驗或門檻，「凍結」只用在 E1 的凍結清單與 G3（ST-8）。

## 8. Verification（self-verification；不是 independent audit）

### 8.1 E-1：pytest 與文件讀取

- 修改前（HEAD `01194a3`，`DESIGN.md` 與 `0ccae48` 相同）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`10542 passed in 322.14s (0:05:22)`**。
- 修改後（工作目錄只有 `DESIGN.md` 的修改）：同一指令 → **`10542 passed in 311.82s (0:05:11)`**。
- 沒有新增 xfail／skip（沒有修改任何測試）。`-p no:cacheprovider` 只是不寫 `.pytest_cache`，不改變收集與結果。
- `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`：命中都是程式的 docstring 或註解中的章節引用（`src/moto_copilot/__init__.py:3`、`contracts/`、`pace/table.py`、`sources/`、`validator/`），以及 `tests/test_contracts.py:1`、`tests/test_pace_table.py:246`、`tests/test_e1_analysis_plan.py:223` 的說明文字與字串；`tests/test_e1_freeze.py:464` 的 `setup.repo / "README.md"` 是測試在暫存 repo 中建立的路徑；`tests/test_app_page.py:73`、`tests/test_streamlit_theme.py:5` 指的是 `docs/ui/UI_DESIGN.md`。**沒有測試讀取根目錄 `DESIGN.md` 或 `README.md` 的內容。** 程式說明引用的章節號（§5、§6.1、§8、§9.1、§9.2、§12）在修改後都沒有變動（新增的是 §9.7）。

### 8.2 E-5：範圍與保留區塊

- `git diff --name-only 0ccae48`（commit 之後以 `0ccae48..<subject>` 再核對一次，見第 11 節）：只有 `DESIGN.md` 與本 worklog（run record 的 record-only 變更是 Orchestrator 的 commit，不在本 Executor 的 commit 內）。
- 保留區塊的 SHA-256（`scratchpad/blocks.py`，以標記定位、比對修改前後；只讀兩份 `DESIGN.md`）：

| 區塊 | 修改前 | 修改後 | 行數 |
| --- | --- | --- | --- |
| §8 Algorithm 1 程式碼區塊（` ```text ` 到 ` ``` `） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 相同 | 34 |
| §3 Mermaid 架構圖區塊 | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 相同 | 31 |
| §13.1 到檔尾（§13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 相同 | 348 |
| §1 Problem | `8150817903f071937f76e87c4f8f684135cd54f853a3ed0587b7931484dee21b` | 相同 | 21 |
| §6.1 算式區塊 | `445974e6e00e113b11308db3c1d0fec8f679cc6f4f862693f2715d3d3728f731` | 相同 | 16 |
| §2.1 FR 表（FR1～FR8） | `1f2989b67b1fd36447cdf02feb871a9ba82264a1070d53427790f8bec33ed821` | 相同 | 8 |
| Change Log 標題到最後一列既有列 | `e7513a5f62b19f383b8128bcb4a805f2a3da132c22e98b3f79cdc3890c7ce790` | 相同 | 42 |

- 區段雜湊（第 3 節）：§2.2、§2.4、§3、§4.3、§8、§10、§11、§12 都相同。§2.3 的差異只有配速列括號中的狀態（DD-DOC-4 允許）。§4.2 的差異只有節首新增的現況段，規則定義、表格與條列沒有改。§6.1 的差異都在狀態句與新增的實作細節句，定義表、算式、四條規則、試算表沒有改。§6.2、§6.3 的設計表與驗收標準沒有改。
- 換行：修改後 `DESIGN.md` 沒有 CR（`grep -c $'\r'` 為 0），與 HEAD 的 LF 一致。本 worklog 也只有 LF。

### 8.3 §9.1、§9.2 對程式基線的核對

- §9.1 的每一個路徑都在 `git ls-tree -r --name-only 9cc4773 -- src app experiments tests` 的結果中：`ingest/{gpx,segments,geometry,__main__}.py`；`routing/{snapshot,canonical,request_key,store,target_gpx,valhalla,adoption,source,http_transport}.py`；`routes/{segmenting,checkpoints,coverage,rebuild,catalog}.py`；`pace/table.py`；`sources/fuel.py`；`planner/{run,guard,form,types,profile,understand,breaks,evaluate,replan,assemble}.py`、`planner/llm/{steps,prompts,transport,budget,privacy}.py`；`validator/{rules,rule2,rule3,rule5,status,results}.py`；`plan/{schema,validate,tables,texts,display}.py`；`contracts/{schemas,validate,__main__,freeze_manifest}.py`；`app/main.py`、`app/demo.py`、`app/mtc_app/{backend,page,form,session,results,texts}.py`、`app/mtc_demo/{backend,cases,fixtures,scripted}.py`、`app/ui0_{mock_app,scenarios,texts,guard}.py`；`experiments/e1_lite/{freeze,metrics,geometry,holdout_eval,run_e1}.py`、`ANALYSIS_PLAN.md`；`experiments/freeze/FM-20261120-01.json`；`experiments/e1_prep/prefreeze_checks.py`；`experiments/llm_smoke_test/smoke_test.py` 與 `results/` 的三個 JSON；`experiments/cr01_checks/`（11 個檔）；`experiments/m1b_spike/run_m1b.py`。`src/moto_copilot/kb/` 與 `experiments/e2/` 不在結果中（寫「尚未建立」）。
- §9.2 的匯入（`git grep` 限定路徑）：`ingest`→`contracts`；`routing`→`contracts.schemas`、`ingest.geometry`、`ingest.segments`；`routes`→`contracts`、`ingest`、`routing`；`pace`→`contracts`；`sources`→`contracts.validate`、`plan`；`validator`→`plan`；`plan`→`contracts.schemas`；`planner`→`contracts.validate`、`pace`、`plan`、`routes`、`routing`、`sources`、`validator`；`app/mtc_app`、`app/mtc_demo` 的 `moto_copilot` 匯入只有 `plan`、`planner.{form,profile,run,types}`、`planner.llm.{prompts,steps,transport}`、`pace`（`build_pace_table`；`classify`、`timed_rows`）、`routing`，與 DD-APP-3 的允許清單一致；`app/ui0_*.py` 只匯入 `streamlit`、標準函式庫與自己的 `ui0_*` 模組；`experiments/e1_lite` 匯入 `contracts`、`ingest`、`pace`、`routing`；`experiments/e1_prep` 匯入 `contracts`、`ingest`、`pace`。只在「與程式不一致」的列（`routing`、`planner`、`kb`、`e1_lite`）補了句子，原文都保留；`ingest`、`routes`、`pace`、`sources`、`validator` 的「依賴」欄描述的是資料的輸入，和程式不矛盾，沒有改。

### 8.4 §9.7 的涵蓋（AC (5)）

- 第一張表涵蓋 SPEC-DOC 第 4.1 節的每一列：`contracts`、`ingest`（含 G-ING 的未實作部分，另列一列）、`pace`、`routing`、`routes`（含路段對應鄉鎮，另列一列）、`sources`（兩列）、`validator`（兩列）、`plan`、`planner`（主列＋真實呼叫、第 08 行、`resolve_route` 三列）、`kb`、`app/`（示範入口、正式入口、UI-0 三列）、E1 Lite、E2、C3、PD-5、OC-1 的 AB；另加 DD-DOC-5 要求的 Rider Profile 檔、詞彙表檔、正式入口的設定。
- 第二張表涵蓋 DD-DOC-5 的 11 項：真實 Planner 的呼叫與支出；規則 3 與逐段天氣；暮光終、加油站資料、路況事件的來源；知識庫與詞彙表；正式的路線解析；歷史 GPX 上傳與 Profile 更新；正式入口的設定；E1 Lite 的正式執行；E2；C3 的氣象署半部；以真實資料在介面上的表現。另加第 08 行的工具呼叫迴圈與產品中的真實路線請求。「由誰解決」只寫「專題負責人」「設計（之後的 Spec）」，沒有推測的時程。
- §9.7 每一列的依據：APP phase acceptance §6 第二表（W-PLN-LIVE、W-VAL-R3／W-CON-WX、G-SRC、W-PLN-KB／G-KB、W-PLN-RREQ、G-ING、W-APP-CONF、NV-APP-REAL、AB-1 的實際執行）、§9（NR-APP-LIVE、NR-APP-EXP、NV-PY）；`derivation-spec-pln.md` 第 5 節（W-PLN-ACQ）；`derivation-spec-rte.md` W-RTE-TOWN；E1 phase acceptance 與 W-FREEZE worklog；C3 worklog §9、§11；PD-5 record；UI Delta Gate record；各 phase acceptance 的接受日期（檔名的日期）。「條件 PA-APP-C1、C2 已在 run 6 開始前解決」的依據是 run 6 record 檔首「前一 run」列（Orchestrator 的紀錄）。

### 8.5 E-4：用語掃描（WD-1）

- 指令：`scratchpad/scan.py`（等同以限定路徑的 `git grep -n -F` 逐詞掃描 `DESIGN.md` 與 `README.md` 全文；詞表：`P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`）。每一次出現算一筆（同一行出現兩次算兩筆）：共 **194 筆**（`git grep -c` 的行數：DESIGN.md 中 P90 12 行、P50 6、分位數 14、警特報 16、Google 13、已驗證 8、驗證過 8、只留在 1、PASS 35、完成 45；README.md 中 P90、P50、Google、多個 Agent 各 1 行；百分位、不離開本機、只在記憶體、不寫入磁碟 0）。
- 分類（每一筆都歸入下列一類）：

| 類別 | 筆數 | 內容 |
| --- | --- | --- |
| A. §13.1～§13.5 與 Change Log 既有列（歷史紀錄，保留） | 57 | §13.1 的 P90、P50、分位數、警特報、Google、PASS、完成；§13.2～§13.5 的警特報、完成、PASS、Google、驗證過、已驗證、分位數、只留在（§13.4 DC-9：「那份資料可以只留在版控外」，說的是版控，不是隱私宣稱）；Change Log 2026-10-31 至 2026-11-15 各列的 P90、P50、分位數、PASS、完成、驗證過、已驗證。都是當時的紀錄，DD-DOC-4 不得修改 |
| B. 否定句、Won't／Should、Scope Reduction 的紀錄，或不構成宣稱的中性提及（保留） | 59 | P90／P50／分位數：FR3（「原為 P50／P90 分位數；MVP 的保守估計**不是**經過校正的 P90」）、FR2（「不訓練分位數模型」）、§2.3（Won't「完整 P50／P90 分位數模型」）、§4.2（「它是保守估計，不是分位數」）、契約 4 `eta_safe`（「不是 P90」）、§6.1（「不是迴歸或分位數模型」「不是 P90…不得稱它為 P90、分位數」「Won't：分位數損失的 P50／P90 模型」）、§8（「not a P90」「P50／P90 改為典型與保守估計」「不訓練分位數模型」）、§9.6（「不稱為 P90」）、§12（「不是校正過的分位數」「分位數模型與 conformal 校正」）。警特報：FR4、§2.3、§4.2（「不得寫成警特報」「警特報屬 Should」）、§5 警特報列（Should）、§7（知識庫內容「氣象署預報與警特報說明」，中性提及，不是把自訂提醒稱為警特報）、§9.4（Should 的工作量估計）、§9.6（「不稱為警特報」「警特報等 Should 項目」）、§12（「也不等於氣象署的警特報」）。Google：§1（「不宣稱個人配速比 Google Maps…準」）、FR7（「不依賴 Google Maps」）、§2.3（Won't 的 Google Routes／Google Maps 與「宣稱比 Google Maps 準；Google 人工查詢」）、§5 Google 列（非必要依賴；「不做 Google 人工查詢，E1 Lite 不和 Google Maps 比較」）、§6.2（「不宣稱…比 Google Maps…準」「不代表 Google Maps」）。已驗證：§6.3（「不納入 E2 已驗證的主張」「不宣稱已驗證跨預報時段」×3）、§8 與 §9.6（「不宣稱已驗證可行」）、§12（「不宣稱已驗證跨預報時段」）。驗證過：§4.1（「沒有以真實資料驗證過」）、§5 規則表（同）、§12（同） |
| C. 規則值、門檻或資料型別的字面（保留；不是對產品或實驗的宣稱） | 23 | PASS 作為規則與 Validator 的結果值：FR6、§3 架構圖（「PASS / FAIL / UNKNOWN」）、§4.1 Validator 列、§4.2 規則表與條列（「PASS 條件」「不得預設為 PASS」「只有 PASS／FAIL」「所有規則 PASS」「不會把 UNKNOWN 改為 PASS」「4. PASS：…」「…時是 PASS」「規則 3 的 PASS **不代表**去程不會下雨」）、§6.3（「預期 PASS」「規則 3 為 PASS」×2、「PASS、FAIL、UNKNOWN」）、§8（「PASS / FAIL / UNKNOWN」「all PASS」）、§9.6（「逐條規則的 PASS／FAIL」「不會讓規則變成 PASS」）、§12（「PASS 不代表去程不會下雨」）。驗證過的快照：§3、§4.1（「只讀已保存、驗證過的快照」「驗證過的路線快照（`snapshot_id`）」×2，指通過採用條件的快照，是既有的設計用語） |
| D. 技術檢查或 gate 的結果（ST-7，寫明是哪一項檢查，不是 E1 Lite／E2 的結果；保留或本次新增） | 5 | §5 路線引擎列「C1 PASS」「C4b…PASS」（既有，技術檢查）；§6.1 G-REG「判定 PASS」（本次新增，同句寫明「凍結前的技術檢查，不是 E1 Lite 的結果」）；§9.6 與 §9.7「UI Delta Gate…PASS／ACCEPTED」×2（本次新增，引用 acceptor 的 gate 裁決紀錄） |
| E. 否定的 PASS（本次新增：「不是 PASS」「沒有任何一項是 PASS」「不…記為 PASS」） | 6 | 檔首×2、§9.1 PD-5 段、§9.7 前言、§9.7 C3 列、§9.7 OC-1 列 |
| F. 「完成」的其他用法（保留或本次新增；不描述產品或實驗已完成） | 40 | 計畫與條件的用語：§2.3（「承諾完成的範圍」）、§2.4（「承諾完成」）、§3（「（尚未完成）」，§3 屬 DOC-2）、契約 2（「已經完成的路段數」）、§6.2 驗收標準（「完成清理與切段」）、§6.3（「在 M2 完成初版」「在 M3 完成」「12/4 之前完成」「實際完成的題數」「完成不到 12 題」「規格的初版在 M2 完成」「Pilot 在正式執行前完成」）、§9.1（L3「能完成…工具呼叫」、「完成選型」）、§9.3（計畫與 2026-11-15 的狀態：「完成全部交付物」「完成條件」「已完成」×2、「已提前完成三輪」「三份 UI 文件完成」「2026-11-15 完成」「C3 完成（取得…）」「規格初版完成」「Pilot 完成」「Pilot 已在 M3 完成」，§9.3 不修改）、§9.6（「主要需求釐清完成」「只依…完成」「Skeleton 完成後」×2、「已在 2026-11-15 完成（G2）」）；檔首舊段「完成 Scope Reduction」「M1 Review 已完成」「只完成本地驗證」（歷史，逐字保留）。本次新增：檔首、§9.1 前言、§9.7 標題與第二張表標題的「未完成項目」，§9.5「全部尚未完成」，Change Log 新列的「未完成項目」 |
| G. `README.md`（DOC-4 的範圍，本 Ticket 不得修改） | 4 | 第 3 行「多個 Agent 分工」、第 20 行「P50 / P90 區間」「P90」「和 Google Maps 兩輪車預估時間比較」。**未修正**：不是否定句，與現況及已接受的 Scope Reduction 不一致；由 DOC-4 依 TI-APP-DOC-1 刪除（SPEC-DOC §6.4 AC (1)）。見 C-3 |

- 合計 57 + 59 + 23 + 5 + 6 + 40 + 4 = 194。逐筆的分類在附錄 A（每一筆的檔案、行號與詞）。分類先以規則初分（`README.md`→G；§13 與既有的 Change Log 列→A；PASS 依「不是 PASS／沒有任何一項是 PASS／記為 PASS」→E、依 C1／C4b／G-REG／Gate→D、其餘→C；「驗證過」依「沒有以真實資料驗證過」→B、其餘→C；「完成」→F；其他詞→B），再由本 Executor 逐筆讀前後文確認每一筆的歸類成立。沒有未分類的命中。
- 本次修改的文字中，用語規則相關的命中只有：類別 D 的 G-REG 與 UI Delta Gate（ST-7 允許的寫法）、類別 E 的否定句、類別 F 的「未完成」「尚未完成」，以及 §5 新增的「沒有以真實資料驗證（FP-7）」（不含詞表的「已驗證」「驗證過」）。沒有寫「只留在本機」「不離開本機」「只在記憶體」「不寫入磁碟」或同義的說法；§5 的隱私句改為「不進版控，也不送到第三方」（WD-2）。

### 8.6 E-6：私有資料與憑證（H-2、H-1）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 新增行（`git diff -U0 -- DESIGN.md` 的 `+` 行，153 行）的掃描：座標樣式（兩個帶四位以上小數的數字並列）0；`C:/Users` 0；`data/private` 0；`sk-ant-` 0；`data/` 0；`.gpx`／`.fit` 0；使用者名稱、本機絕對路徑、暫存目錄 0。新增行中唯一的長雜湊是既有的保留清單 SHA-256（`17c33336…`，同一行原本就有，本次只在行尾加句子）。
- 由私有資料得到的數字只有逐字引用：G-REG 的 −3.7%、16 折（W-FREEZE worklog §9.3），16／4／1（同 §9.2、§9.3），都寫明不是 E1 Lite 的結果。沒有新的計算。凍結清單中的 `margin_coeff`、`category_scheme` 門檻、`n_rows` 等值沒有寫入 `DESIGN.md`。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；所有搜尋都限定在 `DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`（或以 `git ls-tree`／`git show` 讀基線）。

### 8.7 E-7：高風險類別的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **H-3（宣稱的誠信）**：(1) 每一句改動的狀態陳述都追到 DD-DOC-2 的來源（第 6 節）；上列來源彼此一致，沒有需要寫 NOT VERIFIED 或 route 的衝突（RV-6 與 DD-DOC-1 的關係見 C-1，不是來源的衝突）。(2) 沒有任何 AB、OC-1、C3 整體、E1 Lite、E2 或產品的 PASS、「完成」或「已驗證」；PASS 只用在 ST-7 的檢查與 gate（第 8.5 節 D）。(3) 正式入口一律寫「不能規劃」；示範入口一律寫「示範（模擬）：合成資料、腳本化的 Planner，不是實際執行」（A-6）。(4) E1 Lite、E2 都是 NOT RUN；E1 只寫凍結；G-REG、AQ-1 寫明是凍結前的技術檢查。(5) 五條用語規則：`ETA_safe` 沒有被稱為百分位數；≥70% 的提醒沒有被稱為官方警特報；沒有宣稱個人配速比 Google Maps 準；折返判斷與 FP 的門檻都寫「沒有以真實資料驗證」；隱私說明沒有宣稱檔案只留在使用者的電腦上。(6) C3 的花費寫明「估計，不是帳單」。(7) 以失敗面檢查：刻意搜尋自己新增的文字中「已實作」是否都帶「（以合成資料測試）」——§4.1 #3 與檔首的清單以一個括號涵蓋整串模組；§9.1 的位置欄每列都寫了括號或指向 §9.7；§9.7 的狀態欄每列都完整。
- **H-2（私有資料）**：§5 的隱私說明改寫只換成 NFR2 的形式，沒有改變 NFR2 的語義；第 8.6 節的掃描；沒有加入任何真實檔名、位置、座標或由私有資料新算的數字。
- **H-1**（不是本 Ticket 標示的類別，順帶核對）：新增文字沒有金鑰的值或印出金鑰的方法；只寫「C3 的真實 API 執行」與 PD-5，不描述憑證的位置。

### 8.8 E-8：外部活動

- **沒有任何 LLM 或 API 呼叫，沒有支出。** 沒有建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client；沒有設定或印出 `ANTHROPIC_API_KEY`。
- 沒有任何網路請求；沒有呼叫 GitHub；沒有執行 `experiments/` 下的任何腳本（只以 `git show`／Read 讀原始碼與追蹤中的 JSON）。
- 本機執行的只有：`git`（唯讀查詢、diff、stage、本機 commit）、`.venv/Scripts/python.exe -m pytest`、`sha256sum`，以及在暫存目錄寫的四個只讀 `DESIGN.md`／`README.md` 的小腳本（`blocks.py`、`sections.py`、`inventory.py`、`scan.py`；以 `python -I` 執行；它們不在 repo 內、不進 git）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。**
- 本 worklog 的第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns 與 remaining work

| # | 事項 | Owner／required authority |
| --- | --- | --- |
| C-1 | **RV-6 的 §9.3 部分沒有處理。** c131 的 RV-6 列出「§9.3 最小資料契約段」要改寫（第 1036 行「驗證程式仍依 v0.2 檢查」已過時），但 DD-DOC-1 規定 §9.3 只能加節首一行。本 Ticket 依 DD-DOC-1 只加了指向 §9.7 的說明（#61），§9.3 內的過時句子仍在。是否允許改那一句，屬 Design Authority | Design Authority（SPEC-DOC 的修訂或維持現狀） |
| C-2 | **C-8-2 的程式部分**：`src/moto_copilot/__init__.py` 的說明「Only the data-contract package exists so far」已過時；屬程式，DOC-1 不得修改（§6.0）。SPEC-DOC 第 9 節把 C-8-2 歸為「§5、§6.1、§9.1 的實作狀態」，DESIGN 的部分已處理 | Design Authority（是否另開單點修正；同 F-SIA-RTE-02 的處理方式） |
| C-3 | **E-4 的 README 命中 4 筆**（類別 G）沒有修正，因為 `README.md` 是 DOC-4 的範圍。E-4 要求「不得有未分類的命中」：本 worklog 把它們單列為「DOC-4 範圍、未修正」，不是「已修正」，也不是否定句 | Orchestrator（傳給 DOC-4）；DOC-4 Executor |
| C-4 | §9.1 新增三列（`plan/`、UI-0、M1-B Spike）的「範圍」欄寫「—」，表下說明不新增 Must／Should。若 Reviewer 或 DA 認為新增列需要另一種寫法，屬 DA | Design Authority |
| C-5 | 檔首與各處以文字「§9.7」指向新節，沒有使用 Markdown 錨點：標題含全形標點與反引號，GitHub 產生的錨點寫法 NOT VERIFIED，所以沒有冒險寫可能失效的連結 | 資訊；DOC-4 若要加連結，需在 GitHub 上核對 |
| C-6 | 「已實作（以合成資料測試）」在檔首與 §4.1 #3 以一個括號涵蓋一串模組，沒有每個模組各寫一次。ST-1 的「不得省略括號內的範圍」以這種寫法滿足，是否接受屬 Reviewer 的判斷 | Reviewer（audit 時判斷） |
| C-7 | Issue #43 內文末行寫「第 4 節」，§6.0 的組成規則寫「第 5 節」。DA 決定在 derivation 第 5 節，本工作以第 5 節讀取；文字差異本身不影響 AC | Orchestrator（資訊；需要時通知 DA） |
| C-8 | `DESIGN.md` 中 §9.3、§13.4、§13.5 仍有當時的 BLOCKED／NOT RUN 與「尚未選定」等文字（§13 不得修改，§9.3 見 C-1）；讀者以檔首、§9.1 PD-5 段的說明與 §9.7 為現況 | 資訊 |
| R-1 | Independent audit（第 9 節） | Orchestrator |
| R-2 | DOC-2、DOC-3、DOC-4 依 SPEC-DOC 的順序接續；AB-12 不因本 Ticket 記為 PASS | Orchestrator；之後 DA |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 11. Artifacts 與 commit

- 修改：`DESIGN.md`（153 行新增、66 行刪除，`git diff --stat`）。
- 新增：本 worklog `docs/governance/records/worklog/issue-43.md`。
- Commit：在 topic branch `oc1-run6-doc` 作本機 commit（SA-1），只 stage `DESIGN.md` 與本 worklog；不 stage run record 與 `docs/review/ui-delta-review-20261120.zip`；不 push。Commit 的 hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。

## 附錄 A：E-4 的逐筆分類

`D:n` 是修改後 `DESIGN.md` 的第 n 行，`R:n` 是 `README.md` 的第 n 行；同一行出現兩次的詞列兩次。類別的意思見第 8.5 節。

| 類別 | 筆數 | 命中 |
| --- | --- | --- |
| A | 57 | `D:1291` P90、`D:1291` P50、`D:1296` 完成、`D:1301` 分位數、`D:1308` 完成、`D:1308` 完成、`D:1315` PASS、`D:1315` PASS、`D:1321` 已驗證、`D:1326` 驗證過、`D:1353` P90、`D:1353` P90、`D:1353` P50、`D:1353` 分位數、`D:1353` 分位數、`D:1353` 分位數、`D:1356` Google、`D:1356` Google、`D:1360` 警特報、`D:1360` 警特報、`D:1361` P90、`D:1361` Google、`D:1366` Google、`D:1373` 分位數、`D:1382` PASS、`D:1385` 警特報、`D:1385` 警特報、`D:1385` 警特報、`D:1386` 完成、`D:1387` 完成、`D:1423` 警特報、`D:1444` 警特報、`D:1447` 完成、`D:1458` 完成、`D:1480` 完成、`D:1482` 完成、`D:1490` 完成、`D:1498` 只留在、`D:1532` 完成、`D:1535` 完成、`D:1543` 分位數、`D:1550` 驗證過、`D:1551` PASS、`D:1552` Google、`D:1555` 完成、`D:1556` PASS、`D:1562` PASS、`D:1565` PASS、`D:1567` 完成、`D:1591` 已驗證、`D:1612` 警特報、`D:1651` Google、`D:1651` Google、`D:1655` Google、`D:1670` 驗證過、`D:1670` PASS、`D:1670` PASS |
| B | 59 | `D:51` Google、`D:62` 分位數、`D:63` P90、`D:63` P90、`D:63` P50、`D:63` 分位數、`D:64` 警特報、`D:67` Google、`D:91` Google、`D:93` P90、`D:93` P50、`D:93` 分位數、`D:96` 警特報、`D:100` Google、`D:100` Google、`D:101` Google、`D:101` Google、`D:104` 警特報、`D:203` 驗證過、`D:211` P90、`D:211` 分位數、`D:254` 警特報、`D:261` 警特報、`D:289` 警特報、`D:289` 警特報、`D:293` Google、`D:293` Google、`D:293` Google、`D:473` 驗證過、`D:539` P90、`D:586` 分位數、`D:616` P90、`D:616` P90、`D:616` 分位數、`D:659` P90、`D:659` P50、`D:659` 分位數、`D:684` Google、`D:684` Google、`D:734` 已驗證、`D:734` 已驗證、`D:758` 已驗證、`D:774` 已驗證、`D:835` 警特報、`D:855` P90、`D:880` 已驗證、`D:907` P90、`D:907` P50、`D:909` 分位數、`D:1086` 警特報、`D:1126` 警特報、`D:1139` 已驗證、`D:1143` P90、`D:1143` 警特報、`D:1254` 分位數、`D:1264` 驗證過、`D:1270` 已驗證、`D:1279` 警特報、`D:1284` 分位數 |
| C | 23 | `D:66` PASS、`D:129` PASS、`D:181` 驗證過、`D:192` 驗證過、`D:199` PASS、`D:203` 驗證過、`D:215` PASS、`D:220` PASS、`D:221` PASS、`D:227` PASS、`D:233` PASS、`D:240` PASS、`D:256` PASS、`D:257` PASS、`D:749` PASS、`D:749` PASS、`D:759` PASS、`D:821` PASS、`D:857` PASS、`D:858` PASS、`D:1124` PASS、`D:1138` PASS、`D:1268` PASS |
| D | 5 | `D:281` PASS、`D:281` PASS、`D:630` PASS、`D:1116` PASS、`D:1190` PASS |
| E | 6 | `D:7` PASS、`D:7` PASS、`D:944` PASS、`D:1162` PASS、`D:1193` PASS、`D:1195` PASS |
| F | 40 | `D:3` 完成、`D:11` 完成、`D:11` 完成、`D:11` 完成、`D:84` 完成、`D:113` 完成、`D:172` 完成、`D:427` 完成、`D:707` 完成、`D:805` 完成、`D:805` 完成、`D:807` 完成、`D:810` 完成、`D:816` 完成、`D:819` 完成、`D:820` 完成、`D:915` 完成、`D:950` 完成、`D:957` 完成、`D:1007` 完成、`D:1009` 完成、`D:1011` 完成、`D:1011` 完成、`D:1012` 完成、`D:1012` 完成、`D:1014` 完成、`D:1014` 完成、`D:1016` 完成、`D:1017` 完成、`D:1018` 完成、`D:1022` 完成、`D:1092` 完成、`D:1112` 完成、`D:1116` 完成、`D:1116` 完成、`D:1116` 完成、`D:1154` 完成、`D:1160` 完成、`D:1197` 完成、`D:1328` 完成 |
| G | 4 | `R:3` 多個 Agent、`R:20` P90、`R:20` P50、`R:20` Google |

## 12. 結案（orch-default §7 P8；record-only 的附加，2026-11-26）

本節依 Orchestrator 的 P8 派工與 `docs/governance/records/decisions/decision-20261126-issue43-qda.md` 的 R-43-1 附加。上文（第 1～11 節與附錄 A）不改寫；本節只附加。`DESIGN.md` 沒有再修改。

### 12.1 R-43-1

- **(a) F43-R1-01 的更正。** 第 3 節（第 34 行）寫「`git diff -U0 0ccae48 -- DESIGN.md` 的 60 個 hunk」，**數字錯誤**。正確的計數：`git diff -U0 0ccae48..b1249e9 -- DESIGN.md` 以 `^@@` 計數是 **54**（本 Executor 在結案時重跑確認；R1 `audit/issue-43-c1-r1.md` §2、§3 同為 54）。第 6.1 節變更表的 68 項是另一種單位（逐處的修改），不是 diff hunks。第 34 行保留原文，以本節為準。這個更正不影響範圍的判定：54 個 hunk 都在 DOC-1 的區段內（R1 §3）。
- **(b) Concerns 的處置**（都引用 `decision-20261126-issue43-qda.md`）：

| Concern | 處置 | 依據 |
| --- | --- | --- |
| C-1（RV-6 的 §9.3 部分） | **已滿足。** §9.3 節首把整節標為 2026-11-15 的計畫與狀態並指向 §9.7（第 1005 行），即滿足 RV-6 的 §9.3 部分；第 1036 行不改，DOC-1 的區段分配不變 | CL-DOC-1（該 record §2.1；`derivation-spec-doc.md` §14） |
| C-2（`src/moto_copilot/__init__.py` 的過時說明） | 在契約內，不是 DOC-1 的缺陷；程式部分併入新的 tracked item **TI-DOC-CODE-1**（owner DA） | 該 record §2.3、§3 |
| C-3（`README.md` 的 4 筆命中） | E-4 的第三類「其他 Ticket 的區段（交 DOC-n）」：如實分類、寫明未修正、交 DOC-4；不是 DOC-1 結案的條件。附錄 A 的類別 G 符合 | CL-DOC-2（該 record §2.2）；R-43-DOC4-1 |
| C-4（§9.1 新增三列的範圍「—」） | 在契約內，**接受** | 該 record §2.3 |
| C-5（以文字指向 §9.7） | 資訊；DOC-4 知悉 | 該 record §2.3 末段；R-43-DOC4-3 |
| C-6（一個括號涵蓋一串模組） | 符合 ST-1，**接受** | CL-DOC-3（該 record §2.3） |
| C-7（Issue 末行「第 4 節」） | 轉錄錯誤，不影響任何 AC。Orchestrator 依 R-43-ORCH-1 在 run record 第 6 節事件 10 記錄這項差異（#43～#46 的末行都是「第 4 節」，DA 決定在第 5 節）；已建立的 Issues 不修改 | 該 record §2.3；run record 事件 10 |
| C-8（§9.3、§13 的歷史狀態句） | 資訊；依 CL-DOC-1 處理 | 該 record §2.3 末段 |

- **(c)** RV-6 的 §9.3 部分依 CL-DOC-1 **已滿足**；第 6.2 節 RV-6 列「§9.3 的部分沒有改…（C-1）」以本節為準。

### 12.2 Audit 鏈

| 步驟 | 內容 | 紀錄 |
| --- | --- | --- |
| R1（cycle 1） | `primary_reviewer`：Codex `gpt-6.1-sol`／`high`（派工者核對 `turn_context` 符合）。**`Verdict: PASS`**，blocking finding 0；F43-R1-01（Low，non-blocking）；routing signals RS43-01、RS43-02 交 DA | `docs/governance/records/audit/issue-43-c1-r1.md`（SHA-256 `3ab562c9520eb6dee222449f5da8e606b64d853a31eff4d522c2ddfdc830aacc`，本 Executor 重算相同）；run record 第 6 節事件 9 |
| DA determination | RS43-01、RS43-02 裁決（CL-DOC-1、CL-DOC-2）；C-2、C-4、C-6、C-7、F43-R1-01 的處置；新增 TI-DOC-CODE-1；`derivation-spec-doc.md` 附加 §14 的 CL-DOC-1～3。**DOC-1 不需要 correction，也不需要 R2** | `docs/governance/records/decisions/decision-20261126-issue43-qda.md`（commit `e47668a`）；run record 第 6 節事件 10 |
| R-43-1 | 本節（record-only，不改變受審 subject 的 identity；orch-default §7 P7） | 本 worklog |

Model diversity：不主張（Bindings 第 5 節）。Executor 是 `claude-opus-5-5`／`high`，Primary 是 Codex `gpt-6.1-sol`／`high`。

### 12.3 交給之後工作的 requirements（`decision-20261126-issue43-qda.md` §4）

| ID | 對象 | 要點 |
| --- | --- | --- |
| R-43-DOC2-1 | DOC-2（#44） | E-4 依 CL-DOC-2：§3、§4.3、§8 以外的命中歸第三類，不修改；DOC-1 區段的命中沿用 DOC-1 的分類 |
| R-43-DOC2-2 | DOC-2（#44） | Algorithm 1 與 §3 的歷史性段落不因 CL-DOC-1 而改寫；引用 §9.3、§9.4 時以 §9.7 為現況 |
| R-43-DOC3-1 | DOC-3（#45） | E-4 依 CL-DOC-2：§11、§12 以外的命中歸第三類，不修改 |
| R-43-DOC3-2 | DOC-3（#45） | §12 引用 §9.3 時以 §9.7 為現況，不把日期性陳述寫成現況 |
| R-43-DOC4-1 | DOC-4（#46） | 修正 `README.md` 第 3、20 行（附錄 A 類別 G 的四筆） |
| R-43-DOC4-2 | DOC-4（#46） | DOC-4 的 E-4 不得有第三類的命中；仍是正面違規說法的命中停止並 route 至 Orchestrator |
| R-43-DOC4-3 | DOC-4（#46） | 連到 `DESIGN.md` 章節的錨點只有在可核對時才用；不能核對時以章節編號的文字指向並記 NOT VERIFIED |
| R-43-SIA-1 | SPEC-DOC 的 SIA | 依 CL-DOC-1 讀 §9.3、§9.4；依 CL-DOC-2 判 SDOC-AC5；TI-DOC-CODE-1 不記為已涵蓋 |

### 12.4 最終狀態

- **受審 subject**：`b1249e906872b32f145c53662b48c06dcbd8d9fd`（branch `oc1-run6-doc`；BASE `0ccae48`）。之後的 commits 都是 record-only（run record、audit record、DA record、本 worklog）。
- **pytest**：Executor 在 subject 的工作目錄 `10542 passed`（第 8.1 節）；R1 兩輪都是 `10542 passed`（audit record §3）。本次附加沒有修改程式、測試或 `DESIGN.md`，沒有重跑 pytest。
- **沒有任何 API 或 LLM 呼叫，沒有支出，沒有網路請求**（DOC-1 的執行與本次附加都是如此）。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程。
- **狀態**：DOC-1 的 Executor 工作完成；R1 PASS；routing signals 已由 DA 裁決；不需要 correction 與 R2。DOC-1 的結案由 Orchestrator 依 orch-default §7 P1～P8 判定。這不是 SPEC-DOC 的 phase acceptance，**AB-12 不因此記為 PASS**，也不是 release authorization（push、PR、合併屬 acceptor，RB-1）。

### 12.5 NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| 產品中的真實 Planner 呼叫（W-PLN-LIVE） | BLOCKED／NOT RUN | acceptor（RB-4 支出、RB-3 憑證）；之後 DA |
| 規則 3 的產品判定、逐段天氣、路段對應鄉鎮、C3 的氣象署半部 | BLOCKED／NOT RUN | acceptor（RB-3 氣象署授權碼、界線資料的取得指示）；之後 DA |
| 產品中的真實路線請求；真實道路名稱 | NOT RUN；NOT VERIFIED | acceptor（對外網路請求的指示）；DA |
| 暮光終、加油站資料、路況事件的取得（G-SRC）；第 08 行的工具呼叫迴圈（W-PLN-ACQ） | 尚未實作；NOT RUN | DA（derivation）；acceptor（憑證、支出） |
| 真實 GPX、檔名、住家附近位置、真實 Profile 在介面上的表現；版控外衍生資料的實際可重現性 | NOT VERIFIED | acceptor（RB-7 的逐路徑授權） |
| E1 Lite 的正式執行；E2 | NOT RUN | acceptor（OC-1 §4.2）；E2 另需 DA 的 derivation 與 acceptor 的支出授權 |
| 其他作業系統與 Python 版本；`DESIGN.md` 的 Mermaid 與章節錨點在 GitHub 上的顯示 | NOT VERIFIED | DA（平台驗證的 work item）；DOC-2、DOC-4 |
| C3 的實際帳單 | NOT VERIFIED（文件只寫估計） | acceptor |
| 本 Executor assignment 的全程 binding | 自我觀測 {(`claude-opus-5-5`, `high`)}；正式核對由派工者記錄（run record 第 6 節事件 6） | Orchestrator |
