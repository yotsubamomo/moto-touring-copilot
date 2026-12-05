# Worklog — Issue #44（DOC-2）：Architecture、Flowchart、Pseudocode 與實作的對照

| 欄位 | 內容 |
| --- | --- |
| Work item | DOC-2（GitHub Issue #44），SPEC-DOC v1 的第二張 Ticket |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-doc.md` 第 3 節；OC-1 第六個 Formal run） |
| Run | `docs/governance/records/run/run-20261126-oc1-run6.md`（本 Executor 沒有修改、沒有 stage 這份 run record） |
| 高風險類別 | **H-3**（SPEC-DOC §6.2） |
| 狀態 | **DONE_WITH_CONCERNS**（Executor 的工作與 self-verification 完成；concerns 見第 11 節）。Independent audit 尚未進行（第 10 節） |
| 起點 | branch `oc1-run6-doc`，HEAD `1e2f2ca321cbf07deffbee18a8d9e10e32346081`。`git status --short` 只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`（不 stage）。`DESIGN.md` 在 HEAD 與 DOC-1 的受審 subject `b1249e9` 相同（之後只有 record-only commits） |
| 程式基線 | `9cc4773`。`git diff --stat 9cc4773 HEAD -- src app tests` 為空，所以程式在 HEAD 讀取，行號與 `9cc4773` 相同 |
| 日期 | 2026-11-26 |

## 1. Contract reference

- **Ticket**：Issue #44 的內文，派工交付的副本 `issue6-doc-2-body.md`（在派工者的暫存目錄，不在 repo 內）。本 Executor 重算 UTF-8 SHA-256 為 `475241be6d71f677e172aba21f8b50bb33caf5a413384cd29f0fc5e54c0e79ee`，與派工所記（Issue #44 建立時）相同。內文＝SPEC-DOC §6.0 全文＋§6.2 全文＋引用行。沒有呼叫 GitHub。
  - 內文末行寫「第 4 節」；DA 決定在 derivation **第 5 節**（已知的轉錄錯誤，run record 事件 10，`decision-20261126-issue43-qda.md` 的 C-7、R-43-ORCH-1）。本工作以第 5 節讀取。
- **Spec**：SPEC-DOC v1，`docs/governance/records/decisions/derivation-spec-doc.md`，全文讀過，含第 4 節（boundary 與現況）、第 5 節（DD-DOC-1～5、ST-1～8、DD-DOC-4、WD-1～6、**AF-1～AF-4**）、第 6.0、6.2 節、第 7～9 節，以及 Issue 建立之後附加的 **§14 CL-DOC-1～3**。
- **Follow-up requirements**（`docs/governance/records/decisions/decision-20261126-issue43-qda.md` 第 4 節，派工 pack 附上）：
  - **R-43-DOC2-1**：E-4 依 CL-DOC-2：§3、§4.3、§8 以外的命中歸第三類「其他 Ticket 的區段（交 DOC-n）」，不修改，記為「未修正」；DOC-1 區段中的命中沿用 DOC-1 的分類，有改變時寫明。→ 第 8.5 節與附錄 A。
  - **R-43-DOC2-2**：§8 的 Algorithm 1 與 §3 的歷史性段落不因 CL-DOC-1 而改寫；對照表中引用 §9.3、§9.4 時以 §9.7 為現況。→ 本 Ticket 新增的文字只引用 §9.7 作為現況，沒有引用 §9.3、§9.4 的任何狀態句；Algorithm 1 與架構圖位元相同（第 8.2 節）。
- **依賴**：DOC-1 已結案（`docs/governance/records/worklog/issue-43.md` 第 12 節）；§9.1、§9.7 的模組狀態以它為準，本 Ticket 的狀態用語與 §9.7 一致。
- **上位**：OC-1 §2.1 第 6 項、AB-12（「Architecture、Flowchart、行號 Pseudocode 與實作一致」）；`docs/requirement/requirements_proposal.txt` 第四節（三種技術表示：System Architecture 以 ①②③… 編號、Flowchart 呈現 Input → Processing → AI/Analytics → Decision → Output 並視需要含 Decision、Loop、Exception、Human Interaction、行號 Pseudocode）；root `CLAUDE.md` 的用語規則；Bindings m7。
- **派工的追加限制**：只改 §6.2 列出的區段與本 worklog；不改 `README.md`、其他 `DESIGN.md` 區段、上位文件、G3、FM-6、程式、測試、`CLAUDE.md`、`AGENTS.md` 與任何其他 record；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `aaedf604f86f62465`（session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`；`meta.json` 的 `agentType` 是 `gov-executor`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀 `subagents/agent-aaedf604f86f62465.jsonl`，撰寫本節時 assistant 訊息的 (model, effort) 集合是 {(`claude-opus-5-5`, `high`)}，176 則。全程核對由派工者在採用 return 之前進行。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。所有讀取、核對與修改由本 Executor 自己完成。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改的區段**（DD-DOC-1 分配給 DOC-2）：§3（「路線解析與 Profile 管理」的狀態、新增 ①～⑧ 與架構圖元件的對照表、以 ①～⑩ 的對照表取代「尚未完成」一句、新增 §3.1 Flowchart）；§4.3（新增課程 Workflow 的現況）；§8（新增 Algorithm 1 行號與實作的對照表、測試規格前的狀態句、Proposal 流程圖一句的指向）；§13 Change Log 表尾一列。

**沒有修改**：§3 的 Mermaid 架構圖區塊、§3 的 ①–⑧ 設計表與設計原則、§8 的 Algorithm 1 程式碼區塊與其說明條列、§8 的 16 項測試規格本身；§1、§2、§4.1、§4.2、§5、§6、§7、§9（DOC-1）；§10、`README.md`（DOC-4）；§11、§12（DOC-3）；§13.1～§13.5 與 Change Log 既有列；程式、測試、`experiments/`、FM-6 的 16 個檔與 `ANALYSIS_PLAN.md`；`docs/spec/`；G3、上位文件、治理檔案與其他 records。沒有新增圖片、腳本或 tooling（第 8 節的檢查腳本在暫存目錄，不在 repo 內）。

**排除（§6.2）**：修改 Algorithm 1、架構圖或程式；新增圖片；DOC-1、DOC-3、DOC-4 的區段。

## 4. Work performed

1. 讀 Bindings m7（第 2、3、5、7 節）、impl-default v2 §3–§5、§9、治理 §3.5、§3.7、§3.8；Issue 內文（重算雜湊）；SPEC-DOC 全文含 §14；`decision-20261126-issue43-qda.md` 全文；DOC-1 worklog 全文；`DESIGN.md` 的檔首、§3、§4、§8、§9.1、§9.2、§9.7、§13 表；`docs/requirement/requirements_proposal.txt` 第四節。
2. 讀 `derivation-spec-pln.md` 第 3.2、4、5 節（分階段實作與 W-PLN-\* 的依據；UN-\*、CQ-\*、BR-\*、AR-\*、EV-\*、RP-\*、LM-\*、AS-\*、RN-\*）。
3. 讀程式（HEAD，等於 `9cc4773`）：`planner/run.py` 全文；`planner/replan.py` 第 1～106、361～511 行；`planner/evaluate.py` 第 1～136、361～787 行；`planner/assemble.py` 第 1～142、520～789 行；`validator/status.py` 第 1～170 行；`validator/rules.py` 的 `judge_rule4`；`routing/source.py` 的 `get_route`；`app/main.py`、`app/demo.py`、`app/mtc_app/backend.py`（第 1～62、205～257 行）、`app/mtc_app/session.py`（`plan`）、`app/mtc_app/page.py`（`render_outcome`）、`app/mtc_demo/fixtures.py`（`DemoResolver`）、`app/mtc_demo/backend.py`（`new_context`）、`ingest/__main__.py` 的模組說明；其餘以 `git grep -n` 在 `9cc4773` 定位定義的行號（第 6 節）。
4. 以 Read 工具唯讀檢視 `docs/requirement/期未計劃-架構圖建議.png`（本機、未追蹤；AF-4），讀出 ①～⑩ 的編號與標題。沒有複製、沒有 stage 這張圖。
5. 修改 `DESIGN.md`（第 7 節的變更表），新增本 worklog。
6. 驗證（第 8 節）：pytest（修改前後各一次）、16 項測試規格對應的測試、E-1 的 `git grep`、保留區塊與區段的 SHA-256、hunk 位置、Markdown 表格的欄數、Mermaid 的語法、E-4 用語掃描、E-6 掃描。

## 5. AC 表（E-2）

| AC | 內容 | 證據 | 判定 |
| --- | --- | --- | --- |
| (1) | §3 的 Mermaid 架構圖區塊與 §8 的 Algorithm 1 區塊位元相同 | 第 8.2 節：前後 SHA-256 相同（`56181664…dc951`、`698acdde…6f8c`），另 §13.1 到檔尾相同 | 符合 |
| (2) | ①～⑧ 與架構圖每一個元件（PL、VA、T0～T4、PM、D、K、R、OUT）各一列：實作的檔案與函式，或 ST-3／ST-4 與 work item；worklog 每列附 `檔案:行` | `DESIGN.md` 第 174～193 行的表（16 列）；第 6.1 節逐列的 `檔案:行`。架構圖的 `D`、`K`、`R`、`OUT` 本身就標著 ④、⑥、⑦、⑧（`DESIGN.md` 第 141、142、146、147 行），所以與該編號同列；③、⑤ 是子圖 `P`、`T`，另有 `PL`、`VA`、`T0`～`T4`、`PM` 各自一列；①、② 與節點 `U`、`Q` 同列 | 符合 |
| (3) | Algorithm 1 第 01～26 行逐行一列（09～15 合併）：模組與函式、ST-\*、分階段實作的說明（第 08 行 W-PLN-ACQ；第 01、18、23 行 LLM 只以腳本化 transport 測試、真實呼叫 BLOCKED；第 23 行出處依賴知識庫、尚未實作；第 03 行 W-PLN-RREQ 未 ready）；worklog 每列附 `檔案:行` | `DESIGN.md` 第 974～998 行的表（Input／Output、01～08、09–15、16～26，共 21 列）；第 6.2 節逐列的 `檔案:行`；四項必寫的分階段說明分別在第 08、01、18、23、03 列 | 符合 |
| (4) | Flowchart 符合 AF-3：每一個分支（追問、路線錯誤、評估失敗、重新規劃迴圈、不可行報告、規則 5 的附加與最終檢查、輸出驗證錯誤）都出現，節點標行號；worklog 附「節點 → 行號」核對表 | `DESIGN.md` §3.1（第 219～258 行）；第 6.3 節的核對表；語法檢查在第 8.4 節 | 符合（GitHub 上的實際顯示 NOT VERIFIED，見 C-1） |
| (5) | §8 測試規格 16 項：狀態句改為現況；worklog 逐項列出涵蓋它的測試，找不到記 NOT VERIFIED | `DESIGN.md` 第 1000 行；第 6.4 節逐項的測試；第 8.3 節以 node id 執行這 35 個測試函式（215 個參數化案例）全部通過 | 符合（16 項都找到，沒有 NOT VERIFIED） |
| (6) | AF-4 的 ①～⑩ 對照或 NOT VERIFIED | `DESIGN.md` 第 195～208 行；第 6.5 節（圖的讀取方式與逐列依據） | 符合 |
| (7) | AF-2：發現語義差異時停止並 route，沒有自行改寫 | 第 9 節：逐項判定，沒有找到「與 Algorithm 1 或架構圖語義不同、而且沒有紀錄定為分階段或操作定義」的項目；沒有改寫 Algorithm 1、架構圖或程式。與 Algorithm 1 以外的 `DESIGN.md` 文字（§4.2、§4.3）之間的兩處差異記為 C-2、C-3 交 DA | 符合 |
| (8) | E-1～E-8 | 第 8 節 | 符合 |

## 6. 對照的依據（`檔案:行`，程式基線 `9cc4773`）

行號都是 `git show 9cc4773:<path>` 的行號（與 HEAD 相同）。`src/` 指 `src/moto_copilot/`。

### 6.1 ①～⑧ 與架構圖元件（AC (2)）

| `DESIGN.md` 的列 | 依據（`檔案:行`） |
| --- | --- |
| ①（`U`） | 不是程式元件；`DESIGN.md` §1 |
| ②（`Q`） | `app/mtc_app/form.py:205`（`compose`）、`:190`（`app_errors`）；`src/planner/form.py:156`（`PlanForm`）、`:231`（`check_form`）、`:55`（`start_fuel_missing`）；`src/planner/guard.py:180`（`check_free_text`）；上傳沒有程式：`app/mtc_app/backend.py:47`（`COMPONENTS`，正式入口缺少的元件）、`DESIGN.md` §9.7 G-ING 列；`app/main.py:19`（`page.render(ProductBackend())`）、`app/mtc_app/backend.py:228`（`ProductBackend`）、`app/mtc_app/session.py:106`（`plan`：缺少元件時不呼叫後端）；`app/demo.py:21-22`（`DemoBackend`） |
| ③（子圖 `P`） | `src/planner/run.py:580`（`start_plan`）、`:608`（`continue_plan`）、`:469`（`_plan`） |
| `PL` | `src/planner/types.py:631`（`PlannerSteps`）；`src/planner/llm/steps.py:355`（`LlmPlanner`）、`:372`、`:378`、`:384`（三個步驟）；`src/planner/llm/transport.py:158`（`AnthropicTransport`）；`src/planner/llm/budget.py:109`（`SpendAuthorization`；`git grep "SpendAuthorization("` 在 `src`、`app` 只有 docstring 與 `repr`，沒有建立它的程式）；注入的工具輸出 `src/planner/run.py:333-349`（`PlanContext` 的 `dusk`、`stations`、`road_events`、`rule3`）；分階段的依據 `derivation-spec-pln.md` 第 3.2 節第 1 點、第 5 節 W-PLN-ACQ、W-PLN-LIVE；示範的腳本 `app/mtc_demo/scripted.py:75`（`DemoTransport`）、`app/mtc_demo/backend.py:110-125`（`new_context` 以 `LlmPlanner(DemoTransport(...))` 建立） |
| `VA` | `src/validator/rules.py:88`（`judge_rule1`）、`:153`（`judge_rule4`）；`src/validator/rule2.py:249`（`judge_rule2`）；`src/validator/rule3.py:54`（`judge_rule3`）；`src/validator/rule5.py:633`（`check_traceability`）；`src/validator/status.py:72`（`plan_status`）、`:133`（`rank_key`）、`:146`（`recommend`）；呼叫端 `src/planner/evaluate.py:706`（`evaluate_round`）、`:669-683`（規則 1～4）、`src/planner/assemble.py:674`（`rule5_gate`）；不匯入 `planner`：`git grep` `src/moto_copilot/validator/*.py` 的匯入只有標準函式庫與 `..plan`；規則 3 注入 `src/planner/types.py:857`（`Rule3Input`）、`src/planner/evaluate.py:618-627`；W-VAL-R3：`DESIGN.md` §9.7；重新規劃 `src/planner/replan.py:434`（`plan_rounds`）；不可行報告 `src/planner/assemble.py:714` |
| ④（`D`） | 架構圖 `DESIGN.md:141`；`src/ingest/gpx.py:13`（`read_gpx`）；`src/ingest/segments.py:216`（`allocate_stop_events`）；`src/routing/store.py:154`（`SnapshotStore`）；`src/routes/checkpoints.py:524`（`build_catalog`）；`src/pace/table.py:194`；`src/planner/profile.py:189`（`PlaceVocabulary`）；`kb/`：`git ls-tree -r --name-only 9cc4773 -- src/moto_copilot/kb` 為空；`sources/` 只有 `fuel.py`（`DESIGN.md` §9.1、§9.7）；NOT RUN：`DESIGN.md` §9.7 |
| ⑤（子圖 `T`） | 架構圖 `DESIGN.md:133-143`（`PL <--> T`）；同 `PL` 列的注入依據 |
| `T0` | `src/routing/source.py:127`（`get_route`）；`src/routing/valhalla.py:166`（`ValhallaClient`）；`src/routing/adoption.py:389`（`evaluate_direction`）、`:465`（`decide_code`）；`src/routing/snapshot.py:291`（`build_snapshot`）；`src/routing/store.py:154`；`src/routing/target_gpx.py:116`（`target_gpx_route`）；`src/routes/checkpoints.py:524`；接線 `src/planner/run.py:430-449`（`_resolve`，例外與不符的路線是 `routing_unavailable`）、`:412-427`（`_fits`）；W-PLN-RREQ：`derivation-spec-pln.md` 第 5 節；示範 `app/mtc_demo/fixtures.py:435-470`（`DemoResolver`：`data_mode` 不是 `snapshot` 時回傳 `routing_unavailable`，只以 `snapshot_mode=True` 或目標 GPX 的位元組呼叫 `get_route`） |
| `T1` | `src/pace/table.py:194`（`build_pace_table`）、`:351`（`compute_eta`）；`src/planner/evaluate.py:390-403`（`_eta`：`check_category_scheme` 在 `:396`、`compute_eta` 在 `:398`）、`:423`（`guarded_eta`）；`src/routes/rebuild.py:240`（`check_category_scheme`）；E1 Lite NOT RUN：`DESIGN.md` §9.7 |
| `T2` | `sources/` 只有 `fuel.py`（`git ls-tree 9cc4773 -- src/moto_copilot/sources`：`__init__.py`、`fuel.py`）；`src/planner/types.py:716`（`DuskInput`）、`:857`（`Rule3Input`）；規則 1 `src/validator/rules.py:88`；範圍判定 `src/validator/rule3.py:54`；示範的合成值 `app/mtc_demo/backend.py:120-123` |
| `T3` | `src/sources/fuel.py:412`（`compute_fuel_plan`）；`src/routes/checkpoints.py:524`（加油站投影是 `build_catalog` 的一部分）；`src/planner/types.py:767`（`StationInputs`）；`src/planner/evaluate.py:653-659`；RP-3 的營業時間條件 `src/planner/replan.py:278`（`_has_hours`） |
| `T4` | `src/planner/types.py:795`（`RoadEventsInput`）；`src/validator/rules.py:153-160`（沒有來源時是 UNKNOWN `R4_NO_SOURCE`，沒有來源不會是 PASS）；`src/planner/evaluate.py:680-682` |
| `PM` | `src/ingest/__main__.py:1-36`（模組說明：重建衍生路段表、需要行程清單）、`:209`（`main`）；`src/pace/table.py:194`、`:240`（`create_pace_table`）；`src/routes/rebuild.py:240`、`:259`（`rebuild_catalog`）；`app/mtc_app/backend.py:186`（`profile_summary_from`）、`:238`（`ProductBackend.profile_summary` 回傳 `None`）；示範 `app/mtc_demo/backend.py:90-93`；G-ING：`DESIGN.md` §9.7 |
| ⑥（`K`） | 架構圖 `DESIGN.md:142`；`kb/` 不存在（同 ④ 列）；`src/planner/assemble.py:707`（`"citations": []`）；W-PLN-KB、G-KB：`derivation-spec-pln.md` 第 5 節、`DESIGN.md` §9.7 |
| ⑦（`R`） | 架構圖 `DESIGN.md:146`；`src/planner/assemble.py:522`（`compose_template`）、`:714`（`infeasibility_report`）、`:727`（`verified`、`auto_executed` 都是 `False`）、`:761`（`plan_result`）、`:782`（`status_origin`）；`src/plan/schema.py:47`（`RESULT_KINDS`）；`src/plan/validate.py:782`（`validate_plan_response`）；`src/validator/status.py:146` |
| ⑧（`OUT`） | 架構圖 `DESIGN.md:147-149`；`app/mtc_app/page.py:195`（`render`）、`:165`（`render_outcome`）；`app/mtc_app/results.py:612`（`render_plan_result`）、`:250`（`render_route_error`）、`:565`（`render_infeasible`）、`:600`（`render_failed`）；`app/mtc_app/session.py:146`（`render_clarification`）；路線錯誤由主程式產生 `src/planner/run.py:454-466`、`:473-477`、`:594-597`；NOT VERIFIED：`DESIGN.md` §9.7 |

### 6.2 Algorithm 1 行號（AC (3)）

| 行 | 依據（`檔案:行`） |
| --- | --- |
| Input、Output | `src/planner/form.py:156`；`src/planner/profile.py:241`（`RiderProfile`）、`:189`；`src/planner/types.py:690`（`PaceInputs`）；`src/plan/schema.py:47`；`src/planner/run.py:333-349`（`PlanContext`）；正式入口：`app/mtc_app/backend.py:228-254`（`new_context` 拒絕、`readiness` 列出全部七個元件）；Rider Profile 檔：`DESIGN.md` §9.7 |
| 01 | `src/planner/run.py:580-604`（`start_plan`）、`:375-388`（`_understand_input`：`free_text`、`form`、`vocabulary`、`start_anchor`，沒有 KB）、`:391-400`（`_ask_understand`）、`:592-593`（`PlannerUnavailable`）；`src/planner/llm/steps.py:372`；`src/planner/understand.py:366`（`interpret`）、`:404`（UN-7 `refuel_requests`）；`derivation-spec-pln.md` §4.4 UN-7、§4.8 LM-8 |
| 02 | `src/planner/understand.py:366`（`interpret` 組成 CQ-1～CQ-7）、`:491`（`apply_answers`）；`src/planner/run.py:256`（`Clarification`）、`:571-576`（`_clarification`）、`:608-628`（`continue_plan`：不再呼叫 UNDERSTAND）、`:624-625`（`BreakBlocked`）；`app/mtc_app/session.py:146`；出發油量：`src/planner/form.py:55`、`:231`；`src/planner/run.py:585-587`（`FormBlocked`，不呼叫 Planner） |
| 03 | `src/planner/run.py:472`（`_resolve` 呼叫）、`:430-449`、`:412-427`；`src/routing/source.py:127`；`derivation-spec-pln.md` §4.3 PD-INJ、第 5 節 W-PLN-RREQ；`app/mtc_demo/fixtures.py:435-470` |
| 04 | `src/planner/run.py:473-477`、`:454-466`（`_route_error_outcome`）、`:594-597`（UN-5 `not_in_gazetteer`）；`src/planner/understand.py:92`（`RouteNotResolved`）；`src/planner/assemble.py:737`（`route_error`）；路線採用之後、第 05 行之前：`src/planner/run.py:479-481`（`prepare_route`、`PreparationFailed`）、`:513`（`map_rider_breaks`）、`:528-533`（`arrange_round0`） |
| 05 | `src/planner/evaluate.py:361-374`（`candidate_departures`：`departure < latest_arrival`）、`:726`；`src/plan/tables.py:203`（`CANDIDATE_STEP_MIN = 15`）；`derivation-spec-pln.md` §4.6 EV-5 |
| 06 | `src/planner/replan.py:462-468` |
| 07 | `src/planner/replan.py:469`（`while True`） |
| 08 | 沒有程式；`src/planner/run.py:333-349`（注入的 `dusk`、`stations`、`road_events`、`rule3`）、`:534-539`（同一組輸入交給每一輪的 `plan_rounds`）；`derivation-spec-pln.md` 第 3.2 節第 1 點、第 5 節 W-PLN-ACQ |
| 09–15 | `src/planner/evaluate.py:706`（`evaluate_round`）、`:751-761`（迴圈）、`:642-696`（`_candidate`：ETA `:647-648`、油量 `:650-659`、規則 1 `:669-674`、規則 2 `:677-678`、規則 3 `:679`、規則 4 `:680-682`、`plan_status` `:692`）、`:396`、`:398`；`src/sources/fuel.py:412`；`src/validator/status.py:72`、`:133`、`:146-160`（INFEASIBLE 不參與、相同 `rank_key` 是錯誤）；`src/planner/evaluate.py:522-528`（`RoundEvaluation.recommended`）；V_all：`src/planner/replan.py:400-402`（`ReplanResult.candidates`）、`src/planner/run.py:542-545`（`candidates` 寫入結果） |
| 16 | `src/planner/evaluate.py:751-760`（例外即停止，`failure`）、`src/planner/replan.py:475-477`（`stop = None`）、`src/planner/run.py:547-549`（`evaluation_failed`）；第 0 輪之前：`src/planner/run.py:496-509`、`:514-517`、`:520-527`（CL-PLN-2、CL-PLN-15） |
| 17 | `src/planner/replan.py:478-483`；`src/plan/tables.py:204`（`MAX_REPLANS = 2`） |
| 18 | `src/planner/replan.py:484-490`（`_replan_input`、`_ask`）、`:225`（`_ask`）；`src/planner/llm/steps.py:378`；`derivation-spec-pln.md` §4.7 RP-7、§4.8 LM-8 |
| 19 | `src/planner/replan.py:491-501`（`_proposal` `:250`、`_apply` `:288`、`signature` `:171`）、`:502-503`（騎士的部分被改動是內部錯誤） |
| 20 | `src/planner/replan.py:504-507` |
| 21 | `src/planner/run.py:562-565`；`src/planner/assemble.py:714-731`（`infeasibility_report(last.candidates)`，替代方案 `:724-728`）；`src/validator/status.py:170`、`:192`；`derivation-spec-pln.md` §4.9 AS-5 |
| 22 | `src/planner/run.py:552`；`src/planner/assemble.py:522` |
| 23 | `src/planner/run.py:553-557`；`src/planner/assemble.py:674`、`:695`（只呼叫一次）、`:661-670`（`_ask_explain`）、`:707`（`citations` 空清單）；`src/planner/llm/steps.py:384` |
| 24 | `src/planner/assemble.py:697-701`；`src/validator/rule5.py:633` |
| 25 | `src/planner/assemble.py:693-694`（先檢查模板，沒通過不呼叫 EXPLAIN）、`:702-705`（最終檢查）；`src/planner/run.py:558`（`output_validation_error`）；`derivation-spec-pln.md` §4.9 AS-4 |
| 26 | `src/planner/run.py:558-561`、`:566`（`PlanOutcome`）；`src/planner/assemble.py:785-787`（`validate_plan_response`）；`app/mtc_app/results.py:612`；`src/planner/assemble.py:551-555`（CONDITIONAL 的 S5）；能走到這一行的入口：`app/demo.py:21-22`；正式入口不能規劃：`app/mtc_app/session.py:108-111`、`app/mtc_app/backend.py:228-254` |

### 6.3 Flowchart 的節點 → 行號（AC (4)）

| 節點 | 標示 | 對應 Algorithm 1 | 必要分支（§6.2 AC (4)） |
| --- | --- | --- | --- |
| `IN` | Input | Input 區塊（`DESIGN.md` 第 927～928 行） | — |
| `FC`、`FE` | 送出前的檢查 | 不屬 Algorithm 1；出處 §4.1（送出前的輸入保護）與 §8 說明「出發油量是必填：沒有提供時不進入規劃」；實作 `planner/guard.py:180`、`planner/form.py:231`、`planner/run.py:585-587` | — |
| `L01` | L01 | 01 | — |
| `L02`、`ASK` | L02 | 02（`AMBIGUOUS`、`ASK_RIDER`） | 追問（Human Interaction） |
| `ASK -- 騎士回覆後 --> L03` | — | §8 說明「追問之後」、同一輪；實作 `continue_plan` | — |
| `L03` | L03 | 03 | — |
| `L04`、`RERR` | L04 | 04 | 路線錯誤（Exception） |
| `L05` | L05–L06 | 05、06 | — |
| `L08` | L07–L08 | 07、08 | 重新規劃迴圈的回到點 |
| `L09` | L09–L15 | 09～15 | — |
| `L16`、`EFAIL` | L16 | 16 | 評估失敗（Exception） |
| `L17` | L17 | 17 | 重新規劃迴圈的結束條件 |
| `L18` | L18 | 18 | 重新規劃迴圈 |
| `L19` | L19 | 19 | 重新規劃迴圈的提前結束 |
| `L20 --> L08` | L20 | 20（回到第 08 行） | 重新規劃迴圈（Loop，最多 2 次） |
| `L21`、`INF` | L21 | 21 | 不可行報告 |
| `L22` | L22 | 22 | — |
| `L23` | L23 | 23 | — |
| `L24`、`ATT`、`DROP` | L24 | 24 | 規則 5 的附加（通過時附加；沒通過時不附加、不重新產生） |
| `L25`、`OVE` | L25 | 25 | 規則 5 的最終檢查；輸出驗證錯誤（Exception） |
| `L26` | L26 | 26 | — |

邊與 Algorithm 1 的控制流程逐一核對：`L17 -- 是 --> L21` 與 `L19 -- 是 --> L21` 對應第 17、19 行的 `exit loop` 之後到第 21 行；`L20 --> L08` 對應 `loop` 回到第 08 行；`L16 -- 是` 的 `return` 不再進入其他節點；`L21 -- 否 --> L22` 對應第 21 行之後的第 22 行；`L24` 兩條路徑都進入 `L25`；`L25 -- 是 --> L26`。圖中沒有 Algorithm 1 沒有的分支；不屬 Algorithm 1 的只有 `FC`、`FE`。

### 6.4 §8 測試規格 16 項 → 測試（AC (5)）

全部在 `tests/` 之下；第 8.3 節以 node id 執行。

| 項 | 測試（檔案::函式） |
| --- | --- |
| 1 | `test_validator_val1.py::test_d1_two_feasible_take_the_later` |
| 2 | `test_validator_val1.py::test_d2_a_later_conditional_loses_to_an_earlier_feasible` |
| 3 | `test_validator_val1.py::test_d3_only_conditional_take_the_latest_and_keep_its_unknown_rules` |
| 4 | `test_validator_val1.py::test_d4_the_latest_candidate_over_the_limit_is_not_chosen` |
| 5 | `test_validator_val1.py::test_d5_all_infeasible_recommends_none`；進入重新規劃或不可行報告：`test_integration_pln.py::test_ac2_infeasible_then_one_legal_replan_then_found`、`test_integration_pln.py::test_ac2_two_replans_still_infeasible_with_the_representative_and_tx_alt` |
| 6 | `test_validator_val1.py::test_d6_the_order_does_not_change_the_choice` |
| 7 | `test_validator_val1.py::test_d7_rule3_unknown_and_another_fail_is_infeasible`、`test_validator_val1.py::test_d7_with_the_rule_1_judgement` |
| 8 | `test_validator_val1.py::test_d8_unknown_dusk_and_over_latest_arrival_is_fail` |
| 9 | `test_planner_pln3.py::test_ac4_d9_more_than_40_candidates_are_all_evaluated` |
| 10 | `test_planner_pln3.py::test_ac6_rule3_raising_at_the_kth_candidate_is_an_evaluation_failure`（`completed` 是 False、沒有推薦）、`test_planner_pln3.py::test_ac6_a_failing_step_is_named_with_the_departure`（文字不含「最晚的可行出發時間」）、`test_integration_pln.py::test_ac2_r29_pln6_1_evaluation_failed_by_rule3_raising`（結果的字串不含該說法） |
| 11 | `test_planner_pln4.py::test_ac1_d11_each_illegal_proposal_ends_with_no_valid_change_and_is_not_evaluated`、`test_planner_pln4.py::test_ac1_d11_a_proposal_with_no_material_difference_ends_and_is_not_evaluated`、`test_planner_pln4.py::test_ac1_d11_not_materially_different_in_the_second_replan` |
| 12 | `test_planner_pln4.py::test_ac2_d12_after_two_replans_there_is_no_third_and_the_stop_is_max_replans`、`test_integration_pln.py::test_ac2_two_replans_still_infeasible_with_the_representative_and_tx_alt` |
| 13 | 附加：`test_integration_pln.py::test_ac2_infeasible_then_one_legal_replan_then_found`（`attached`）；沒通過只有模板：`test_integration_pln.py::test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan`（`rejected`、`planner_text` 是 `None`）；不重新產生：`test_integration_pln.py::test_ac6_rn3_a_plan_with_two_replans_and_an_explanation_makes_four_calls`（EXPLAIN 一次）；輸出驗證錯誤、不顯示狀態、不重新搜尋：`test_integration_pln.py::test_ac2_d13_the_gate_given_a_failing_template_is_output_validation_error`、`test_integration_pln.py::test_ac2_d13_a_failing_final_check_is_output_validation_error`、`test_integration_pln.py::test_ac3_d13_d14_end_to_end_a_template_that_fails_is_output_validation_error` |
| 14 | `test_integration_pln.py::test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan`（沒通過的文字不在 `explanation` 中；`rule5_log` 有 `template`、`planner`（FAIL）、`final_output` 三筆）、`test_integration_pln.py::test_ac3_d13_d14_end_to_end_a_template_that_fails_is_output_validation_error`（沒通過的文字只在 `rule5_log`） |
| 15 | 警告：`test_routing_engine.py::test_s30_a_reply_with_any_warning_is_routing_unavailable`；國道訊號互相矛盾：`test_routing_engine.py::test_s39_has_highway_true_with_no_freeway_in_the_road_attributes_is_fail`；無法驗證、不存快照：`test_routing_engine.py::test_s39_a_failed_road_attribute_query_is_routing_unavailable_with_no_snapshot`；起點、終點、途經點、公路進入端的偏移：`test_routing_engine.py::test_s40_an_end_offset_of_several_kilometres_is_rejected`、`test_routing_engine.py::test_s40_s68_a_via_more_than_200_m_from_the_shape_is_rejected`、`test_routing_engine.py::test_s70_the_road_entry_position_also_has_a_via_offset`；一般模式不改用已失效的快照：`test_routing_engine.py::test_s35_s15_engine_failure_with_only_an_expired_snapshot_is_routing_unavailable`；不進入候選評估、不存快照、LLM 的輸出不當成路線：`test_integration_pln.py::test_ac2_route_errors_of_the_engine_in_the_normal_mode`（`highway_in_route`、`routing_unavailable`；`assert_route_error` 檢查 `route`、`evaluation` 是 `None`、`candidates` 是空的；暫存目錄沒有檔案）、`test_integration_pln.py::test_ac2_a_resolver_that_fails_or_misbehaves_is_routing_unavailable` |
| 16 | `test_validator_val1.py::test_d16_round_trip_is_judged_on_the_return_to_the_start`、`test_planner_pln3.py::test_c6_a_round_trip_is_judged_on_its_return_to_the_start` |

說明：第 13 項的「最終輸出沒通過規則 5」在真實的檢查程式中不可能發生（INV-J），測試以 monkeypatch 強制失敗（`test_ac2_d13_a_failing_final_check…`、`test_ac3_d13_d14…`）；這證明的是關卡的處理方式。測試編號 D1～D16 就是本 §8 的 16 項（`docs/spec/SPEC-001-plan-schema.md` 第 1010 行）。這些測試只用合成資料與腳本化的 Planner；`DESIGN.md` 的狀態句寫成「都有對應的測試」，沒有寫成真實資料或實驗的驗證。

### 6.5 課程架構圖 ①～⑩（AC (6)、AF-4）

- 來源：`docs/requirement/期未計劃-架構圖建議.png`（`ls docs/requirement/` 顯示存在，2,285,982 bytes；`git ls-files docs/requirement` 只有 `requirements_proposal.txt`，所以這張圖未追蹤，Bindings 第 2.2 節）。以 Read 工具唯讀檢視，編號 1～10 的標題清楚可讀：1 使用者與應用情境、2 問題輸入與互動介面、3 領域資料分析代理人（3-1 理解需求 Understand、3-2 規劃推理 Plan & Reason、3-3 取得資料 Data Acquisition、3-4 資料分析 Analyze、3-5 生成建議 Generate、3-6 互動呈現 Interact）、4 代理人六大能力（TALK、KNOW、SENSE、ANALYZE、THINK、SHOW）、5 資料來源與工具層（5-1 物聯網資料、5-2 內部資料、5-3 外部資料、5-4 知識庫、5-5 分析工具）、6 分析引擎、7 輸出與互動呈現、8 領域應用範例、9 實作難度與學習路徑（Level 1～3）、10 課程成果與評量。沒有複製或轉存這張圖；`DESIGN.md` 只寫各編號的標題與對照。
- 本文件的 ①～⑧：`docs/requirement/requirements_proposal.txt` 第 115～122 行。
- 對照的依據：課程圖的 3-1～3-6 與 `DESIGN.md` §4.3 的六個 Workflow 名稱相同；④ 的六大能力與 §4.3 末段的 TALK…SHOW 相同；⑨ 的 Level 與 §2.4「範圍（對應課程 Level）」；⑤ 的 5-4 知識庫對 §7；其餘依名稱對應。`DESIGN.md` 的表明寫「只對照兩套編號，不表示課程圖中的每一項都在 MVP 內；範圍以 §2.3 為準」，沒有宣稱涵蓋課程圖的每一項（例如語音、AR／VR、IoT 感測器串流不在 MVP）。

## 7. 變更表（E-3）

位置欄的行號是修改後 `DESIGN.md` 的行號。

| # | 位置 | 舊（摘要） | 新（摘要） | 依據 |
| --- | --- | --- | --- | --- |
| 1 | §3 第 152 行 | 「路線解析與 Profile 管理（CR-01，尚未實作）」 | 「（CR-01；現況見本段末）」；設計文字不變 | 第 2 項的依據 |
| 2 | §3 第 157 行 | 無 | 現況：路線工具與切段已實作（以合成資料測試），真實路線請求 NOT RUN；正式的路線解析尚未實作（W-PLN-RREQ），主程式經注入的 `resolve_route`；Profile 管理的重建與涵蓋度摘要已實作（以合成資料測試），上傳、合併、去重複、Profile 更新尚未實作（G-ING） | 第 6.1 節 `T0`、`PM` 列；`DESIGN.md` §9.7 的 `routing`、`routes`、G-ING、W-PLN-RREQ 列；R1、RTE phase acceptance |
| 3 | §3 第 174～193 行 | 無 | ①～⑧ 與架構圖元件的實作對照表（16 列） | 第 6.1 節；§9.7；`derivation-spec-pln.md` 第 3.2 節第 1 點、第 5 節 |
| 4 | §3 第 195～208 行 | 「課程圖的 ①–⑩ 與這裡的 ①–⑧ 兩套編號的對照，在期末文件補上（尚未完成）。」 | 課程架構圖 ①～⑩ 與本文件 ①～⑧ 的對照表與前言 | 第 6.5 節；AF-4；SPEC-DOC §9.2「§3『①～⑩ 的對照尚未完成』→ 納入（AF-4），DOC-2」 |
| 5 | 新增 §3.1（第 219～258 行） | 無 | Flowchart 小節：說明兩段與 Mermaid flowchart | AF-3；第 6.3 節；`requirements_proposal.txt` 第 130～131 行 |
| 6 | §4.3 第 351～358 行 | 無 | 課程 Workflow 六步的現況 | 第 6.2 節（01、02、05、08、09–15、21～26 列）；§9.7 |
| 7 | §8 第 974～998 行 | 無 | Algorithm 1 行號與實作的對照表（21 列） | 第 6.2 節；`derivation-spec-pln.md` 第 3.2、4、5 節；§9.7 |
| 8 | §8 第 1000 行 | 「排序與候選搜尋的測試規格（實作時必須有的測試，目前**尚未實作**）：」 | 「（實作時必須有的測試）。現況…16 項都有對應的測試…只用合成資料與腳本化的 Planner，證明的是程式的行為，不是真實資料、真實 API 或實驗的結果：」 | 第 6.4 節；第 8.3 節的執行 |
| 9 | §8 第 1019 行 | 「Proposal 的流程圖…是縮減前的版本。」 | 句末加「；MVP 的 Flowchart 見 §3.1」 | #5 |
| 10 | Change Log 表尾（第 1441 行） | 無 | 2026-11-26 一列，只寫 DOC-2 的變更 | DD-DOC-1（每張 Ticket 一列） |

`git diff -U0 HEAD -- DESIGN.md` 有 8 個 hunk（以 `^@@` 計數）：`-152`（#1）、`-156,0 +157,2`（#2）、`-172 +174,35`（#3、#4）、`-182,0 +219,41`（#5）、`-273,0 +351,9`（#6）、`-888 +974,27`（#7、#8）、`-907 +1019`（#9）、`-1328,0 +1441`（#10）。前五個在 §3（舊第 116～182 行），第六個在 §4.3（舊第 263～275 行），第七、八個在 §8（舊第 837～910 行），最後一個是 Change Log 表尾新增一列。`git diff --stat`：117 行新增、4 行刪除。

## 8. Verification（self-verification；不是 independent audit）

### 8.1 E-1：pytest 與文件讀取

- 修改前（HEAD `1e2f2ca`，工作目錄的 `DESIGN.md` 與 HEAD 相同時啟動）：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → **`10542 passed in 588.00s (0:09:47)`**。（執行期間同時在編輯 `DESIGN.md`；沒有測試讀它，見下。）
- 修改後（工作目錄只有 `DESIGN.md` 的修改與本 worklog）：同一指令 → **`10542 passed in 550.23s (0:09:10)`**。
- 沒有新增 xfail／skip（沒有修改任何測試）。`-p no:cacheprovider` 只是不寫 `.pytest_cache`。
- `git grep -n -E "DESIGN\.md|README\.md" -- tests src app`：23 行命中，都是程式的 docstring 或註解中的章節引用（`src/moto_copilot/__init__.py:3`、`contracts/`、`pace/table.py`、`sources/`、`validator/`），以及 `tests/test_contracts.py:1`、`tests/test_pace_table.py:246`、`tests/test_e1_analysis_plan.py:223` 的說明文字與字串；`tests/test_e1_freeze.py:464` 是測試在暫存 repo 中建立的路徑；`tests/test_app_page.py:73`、`tests/test_streamlit_theme.py:5` 指的是 `docs/ui/UI_DESIGN.md`。**沒有測試讀取根目錄 `DESIGN.md` 或 `README.md` 的內容。** 程式引用的章節（§4.2、§5、§6.1、§8 `RANK`、§9.1、§9.2、§12）的編號都沒有改變；本 Ticket 只新增 §3.1。

### 8.2 E-5：範圍與保留區塊

- 保留區塊的 SHA-256（暫存目錄的 `blocks.py`，以內容定位、比對 `git show HEAD:DESIGN.md` 與修改後的檔案；只讀這兩份）：

| 區塊 | 修改前 | 修改後 | 行數 |
| --- | --- | --- | --- |
| §8 Algorithm 1 程式碼區塊（` ```text ` 到 ` ``` `） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` | 相同 | 34 |
| §3 Mermaid 架構圖區塊（含 `U["①` 的 ` ```mermaid ` 區塊） | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` | 相同 | 31 |
| §13.1 到檔尾（§13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` | 相同 | 348 |

  三個值都與 DOC-1 worklog 第 8.2 節記錄的值相同。

- 區段雜湊（同一個腳本，以 `##`／`###` 標題切段）：只有 `## 3. Architecture`、`### 4.3 對應課程框架`、`## 8. Algorithm`、`## 13. Change Log` 改變，`### 3.1 Flowchart（由 Algorithm 1 推得）` 是新增；其他每一個區段（含 §1、§2.x、§4.1、§4.2、§5 與其小節、§6.x、§7、§9.1～§9.7、§10、§11、§12、§13.1～§13.5）都相同。§3 內的 ①–⑧ 設計表、設計原則與 §8 的說明條列、16 項規格本身逐字不變（第 7 節的 hunk 只有新增，與兩處單行替換 #1、#8、#9）。`## 13. Change Log` 的差異只有表尾新增的一列。
- `git diff --name-only`（commit 前）：只有 `DESIGN.md`；commit 之後以 `1e2f2ca..<subject>` 再核對一次（第 13 節）。
- Markdown 表格：以腳本逐一檢查 `DESIGN.md` 每一張表的每一列 `|` 數與表頭相同，沒有不一致（新增的三張表的儲存格中沒有 `|`）。
- 換行：修改後 `DESIGN.md` 沒有 CR（`grep -c $'\r'` 為 0）。本 worklog 也只有 LF。

### 8.3 §8 測試規格對應的測試（AC (5)）

- 以 node id 執行第 6.4 節列出的 35 個測試函式：`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider <35 個 node id>` → **`215 passed in 50.88s`**（參數化展開成 215 個案例）。每一個 node id 都存在（pytest 對不存在的 node id 會報錯）。

### 8.4 Mermaid 的語法（AF-3）

沒有可用的 renderer（不連網，不新增 tooling），以閱讀逐行檢查：

- 只用 §3 既有區塊已用的語法：`flowchart TB`；`ID["…"]` 矩形與 `ID{"…"}` 菱形（標籤一律在雙引號內）；`-->`；`A -- 文字 --> B` 的邊標籤；標籤中的 `<br/>`。沒有用 `subgraph`（既有語法，這裡不需要）、`classDef`、`-.->`、`([…])` 或其他形狀。
- 標籤中沒有雙引號；邊標籤只有中文字（「有錯誤」「通過」「是」「否」「騎士回覆後」），沒有括號、冒號或 `-->`。
- 節點 ID 是英數字（`IN`、`FC`、`FE`、`L01`…`L26`、`ASK`、`RERR`、`EFAIL`、`INF`、`ATT`、`DROP`、`OVE`），沒有 Mermaid 的保留字 `end`。`L03` 在 `ASK -- 騎士回覆後 --> L03` 先以 ID 引用、下一行再定義標籤，這是 Mermaid 允許的寫法。
- 每一個節點都有定義；每一個被引用的 ID 都有標籤（`L03` 在第 2 次出現時定義）。
- 實際顯示 **NOT VERIFIED**（C-1）。

### 8.5 E-4：用語掃描（WD-1；CL-DOC-2；R-43-DOC2-1）

- 指令：暫存目錄的 `scan.py`（等同以限定路徑的 `git grep -n -F` 逐詞掃描 `DESIGN.md` 與 `README.md` 全文；詞表：`P90`、`P50`、`百分位`、`分位數`、`警特報`、`Google`、`已驗證`、`驗證過`、`只留在`、`不離開本機`、`只在記憶體`、`不寫入磁碟`、`多個 Agent`、`PASS`、`完成`）。每一次出現算一筆。另以 `difflib` 把每一筆對到修改前的行，帶出 DOC-1 worklog 附錄 A 對同一行同一詞的分類。
- **共 196 筆**：本 Ticket 的區段（§3、§3.1、§4.3、§8、本 Ticket 的 Change Log 列）12 筆；其他 184 筆。

**本 Ticket 區段的 12 筆（第一類：否定句或 Won't／歷史紀錄／字面，保留）**

| 命中 | 詞 | 內容 | 分類 | 是否本次新增 |
| --- | --- | --- | --- | --- |
| `D:129` | PASS | 架構圖 Validator 節點「PASS / FAIL / UNKNOWN」 | 規則值的字面（保留；DOC-1 的 C） | 否（架構圖區塊，位元相同） |
| `D:186` | 百分位 | `T1` 列「保守估計 `ETA_safe` 不是百分位數」 | 否定句（保留） | 是 |
| `D:186` | 分位數 | 同上（「百分位數」同時含兩個詞） | 否定句（保留） | 是 |
| `D:189` | PASS | `T4` 列「沒有事件來源時規則 4 是 UNKNOWN，不預設為 PASS」 | 否定句（保留） | 是 |
| `D:217` | 驗證過 | 設計原則 6「只讀已保存、驗證過的快照」 | 既有的設計用語（保留；DOC-1 的 C） | 否 |
| `D:941` | P90 | Algorithm 1 第 10 行「not a P90」 | 否定句（保留；DOC-1 的 B） | 否（區塊位元相同） |
| `D:943` | PASS | Algorithm 1 第 12 行「PASS / FAIL / UNKNOWN」 | 規則值的字面（保留；DOC-1 的 C） | 否 |
| `D:944` | PASS | Algorithm 1 第 13 行「FEASIBLE: all PASS」 | 規則值的字面（保留；DOC-1 的 C） | 否 |
| `D:966` | 已驗證 | §8 說明「也不宣稱已驗證可行」 | 否定句（保留；DOC-1 的 B） | 否 |
| `D:1019` | P90 | §8「P50／P90 改為典型與保守估計」 | Scope Reduction 的紀錄（保留；DOC-1 的 B） | 否（同一行句末加了指向 §3.1 的子句，這兩個詞沒有動） |
| `D:1019` | P50 | 同上 | 同上 | 同上 |
| `D:1021` | 分位數 | §8「不訓練分位數模型」 | 否定句／Won't（保留；DOC-1 的 B） | 否 |

**已修正**：修改前 §3 舊第 172 行的「（尚未完成）」（DOC-1 附錄 A 的 `D:172` 完成，F 類）——該句由 ①～⑩ 的對照表取代（變更 #4），修改後不再出現。另外，本 Ticket 新增文字的兩處在掃描中被發現而改寫，以免與詞表混淆：表中「沒通過的文字…只留在內部的 `rule5_log`」改為「只記錄在」（`只留在` 是 WD-2 的隱私用語，這裡說的不是隱私）；Change Log 列「取代『尚未完成』一句」改為「取代原本『在期末文件補上』的一句」。

**其他 184 筆：第三類「其他 Ticket 的區段（交 DOC-n）」，未修正**（CL-DOC-2、R-43-DOC2-1）。本 Ticket 沒有修改這些區段。每一筆的位置與詞在附錄 A，並帶出 DOC-1 的分類（R-43-DOC2-1：沿用 DOC-1 的分類，沒有改變）：

| 負責 | 筆數 | DOC-1 的分類（沿用） |
| --- | --- | --- |
| DOC-1 的區段（檔首、§2、§4.1、§4.2、§5、§6、§7、§9，含 §9.3、§9.4 由 DD-DOC-4 保留的內容與 DOC-1 的 Change Log 列） | 116 | B 47、B／C 2（同一行兩次）、C 17、D 5、E 6、F 39 |
| DOC-3 的區段（§11、§12） | 6 | B 5、C 1 |
| DOC-4 的區段（`README.md`） | 4 | G 4（`R:3` 多個 Agent、`R:20` P90、P50、Google：**正面的過時說法**，由 DOC-4 依 R-43-DOC4-1 修正） |
| 沒有 Ticket（DD-DOC-4：§1、§13.1～§13.5，任何 Ticket 都不修改） | 48 | A 47、B 1（§1 的「不宣稱個人配速比 Google Maps…準」） |
| 沒有 Ticket（DD-DOC-4：Change Log 既有列） | 10 | A 10 |

- 合計 12 + 116 + 6 + 4 + 48 + 10 = 196。沒有未分類的命中。184 筆每一筆都對到 DOC-1 附錄 A 的同一行同一詞（以修改前的行號），也就是說本 Ticket 區段以外的命中與 DOC-1 結案時相同，沒有新增或消失（DOC-1 的 194 筆 − 本 Ticket 區段的舊 10 筆 = 184）。
- 第三類中仍是正面違規說法的只有 `README.md` 的 4 筆（DOC-4 負責，R-43-DOC4-1、R-43-DOC4-2）。全文沒有正面違規說法的要求只在最終 subject 上成立（CL-DOC-2）。

### 8.6 E-6：私有資料與憑證（H-2、H-1）

- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。
- 新增行（`git diff -U0 -- DESIGN.md` 的 `+` 行，117 行）的掃描：座標樣式（兩個帶四位以上小數的數字並列）0；`C:/Users` 0；`data/private` 0；`data/` 0；`sk-ant-` 0；`.gpx`／`.fit` 0；磁碟代號的反斜線路徑 0；使用者名稱、`AppData` 0（`Temp` 的 3 筆都是 `TEMPLATE` 的一部分）。`DESIGN.md` 新增的路徑只有 repo 內的相對路徑與 `docs/requirement/` 的檔名。
- 沒有寫入任何由私有資料得到的數字、真實檔名、位置或座標；WD-6 的項目都沒有出現。

### 8.7 E-7：高風險類別 H-3 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

- **每一列都追到程式**：①～⑧ 表 16 列、Algorithm 1 表 21 列的每一個檔案與函式名稱都以 `git grep -n` 在 `9cc4773` 找到定義（第 6.1、6.2 節）；`kb/`、`experiments/e2/`、取得預報、暮光終、加油站資料與路況事件的程式都不存在，所以寫「尚未實作」或「沒有實作」。
- **沒有超出程式的宣稱**：
  - 「已實作」一律帶「（以合成資料測試）」（ST-1；以 `grep` 檢查新增行，§3.1 的一處原本沒有括號，已補上）；LLM 的三個步驟一律加「LLM 只以腳本化的 transport 測試」，真實呼叫一律 BLOCKED（W-PLN-LIVE）。
  - 「示範（模擬）」的五處都同時寫「合成資料、腳本化的 Planner，不是實際執行」（ST-2；`PM` 列原本只寫「由合成資料算出」，已改為完整的寫法）。
  - 正式入口一律寫「不能規劃」；能走到第 26 行的只有示範入口。
  - 第 08 行寫「沒有實作」「尚未實作」，並寫明 DA 已定為分階段實作；沒有寫成 Planner 會呼叫工具。
  - 第 23 行的出處寫「尚未實作」，`citations` 一律是空清單。
  - 第 03 行的正式路線解析寫「尚未實作（W-PLN-RREQ，未 ready）」，產品中的真實路線請求寫 NOT RUN。
  - 測試規格的狀態句只寫「都有對應的測試」，並寫明只用合成資料、不是真實資料或實驗的結果；沒有寫「通過」「已驗證」。
  - Flowchart 寫明「這張圖是設計」，實作狀態指向 §8 的對照表；Mermaid 的實際顯示寫 NOT VERIFIED。
  - ①～⑩ 的對照寫明「只對照兩套編號，不表示課程圖中的每一項都在 MVP 內」。
- **以失敗面檢查**：刻意找可能被讀成「已在產品中執行」的句子——`PL` 列「v1 的 Planner 不呼叫工具」、`T0` 列「示範入口的解析函式只讀合成的快照與合成的目標 GPX，不連路線服務」（依 `app/mtc_demo/fixtures.py:447-448`）、第 26 列「能走到這一行的只有示範入口」；沒有任何一句說真實 API、真實資料、真實路線請求、E1 Lite 或 E2 已執行。
- **五條用語規則**：`ETA_safe` 只以「不是百分位數」出現；≥70% 的規則沒有出現在新增文字；沒有與 Google Maps 比較；折返判斷沒有出現在新增文字；隱私說明沒有出現在新增文字（「只留在」已改寫，第 8.5 節）。
- **H-2、H-1**（不是本 Ticket 標示的類別，順帶核對）：第 8.6 節；新增文字沒有金鑰的值或處理金鑰的方法，只寫 `SpendAuthorization` 的存在與沒有產品入口建立它。

### 8.8 E-8：外部活動

- **沒有任何 LLM 或 API 呼叫，沒有支出。** 沒有建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client；沒有設定或印出 `ANTHROPIC_API_KEY`。
- 沒有任何網路請求；沒有呼叫 GitHub；沒有執行 `experiments/` 下的任何腳本。
- 本機執行的只有：`git`（唯讀查詢、diff、stage、本機 commit）、`.venv/Scripts/python.exe -m pytest`、`sha256sum`、`ls docs/requirement/`，以及暫存目錄中只讀 `DESIGN.md`、`README.md` 與 DOC-1 worklog 的三個小腳本（`blocks.py`、`scan.py`、`appendix.py`，以 `python -I` 執行，不在 repo 內、不進 git）。
- 沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；所有搜尋都限定在 `DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`app/`（或以 `git grep`／`git show` 讀基線）。

## 9. AF-2：語義差異的判定

逐項比對實作與 Algorithm 1、架構圖之後，下列差異都**有紀錄定為分階段實作或操作定義**，不是 AF-2 所指的未定語義差異，所以沒有停止，只在對照表寫明：

| 項目 | 差異 | 紀錄 |
| --- | --- | --- |
| 第 08 行、`PL <--> T` | Planner 不呼叫工具，工具輸出由呼叫者注入 | `derivation-spec-pln.md` 第 3.2 節第 1 點（「分階段實作，不改變 Algorithm 1 的語義」）、第 5 節 W-PLN-ACQ |
| 第 01、23 行的 KB、`PL <--> K` | 沒有知識庫，`citations` 空清單 | 同上第 5 節 W-PLN-KB；AS-6 |
| 第 03 行 | 解析函式由呼叫者注入 | PD-INJ；W-PLN-RREQ |
| 第 05 行「last that can meet the deadline」 | 早於期限的出發都是候選，超過期限的由規則 1 判 FAIL | EV-5（「仍有可能在期限前抵達的最弱條件」）；結果相同：不能如期抵達的候選不會被選中 |
| 第 15 行 | best 在一輪的候選全部評估之後一次選出 | R-30-PLN3-1（`evaluate.py` 模組說明）；`recommend` 取 `rank_key` 最大者，INFEASIBLE 不參與，與逐一以 RANK 比較的結果相同 |
| 第 21 行 `INFEASIBILITY_REPORT(V_all, …)` | 統計與代表性失敗候選取最後一輪 | AS-5（「最後一輪沒有可用候選」）；全部輪次的候選仍保留在結果的 `candidates`。§4.2 的不可行報告定義沒有指定輪次 |
| 第 25 行 | 先檢查模板，模板沒通過就不呼叫 EXPLAIN | AS-4、CL-PLN-4 第 5 點；模板沒通過時最終輸出也不可能通過，結果相同 |
| 第 04 行與 UN-5 | 詞彙表以外的地名在追問之前就回報 `not_in_gazetteer` | UN-5（「優先於所有追問」） |
| 第 01、02 行之外的結果 | `FormBlocked`、`PlannerUnavailable`、`RefuelUnsupported`、`BreakBlocked`、`PreparationFailed` | RN-1、LM-8、UN-7、CQ-8、BR-2、CL-PLN-2；它們都只是「不產生計畫」，沒有改變 Algorithm 1 已有分支的語義 |

與 Algorithm 1 以外的 `DESIGN.md` 文字之間另有兩處不一致（不是 AF-2 的範圍，因為實作與 Algorithm 1 一致），記為 C-2、C-3，沒有修改那些文字。

## 10. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。**
- 本 worklog 的第 8、9 節是 Executor 的 self-verification，不是 audit。

## 11. Concerns 與 remaining work

| # | 事項 | Owner／required authority |
| --- | --- | --- |
| C-1 | **§3.1 的 Mermaid 在 GitHub 上的實際顯示 NOT VERIFIED。** 只以閱讀檢查語法（第 8.4 節），只用既有架構圖已用的語法。SPEC-DOC §8.2 已把它列為不在本 Spec 涵蓋內（除非 DOC-2 能驗證） | Reviewer（audit 時判斷）；acceptor 若在 GitHub 上看到顯示問題，route 至 Orchestrator |
| C-2 | **§4.2 規則 2 第 1 項寫「沒有提供〔出發油量〕時 Planner 追問」，實作是表單檢查擋下**（`start_fuel_missing`，`FormBlocked`，不呼叫 Planner）。結果相同（沒有出發油量不進入規劃、不以滿油代替），而且 FM-2（`derivation-spec-pln.md` §4.2）已定下這個做法；Algorithm 1 第 02 行的註解只寫「start fuel is mandatory」。§4.2 屬 DOC-1 的區段，本 Ticket 不修改；對照表與 Flowchart 照實作與 §8 說明寫。是否要同步 §4.2 的那一句 | Design Authority（文字是否同步；若要改，屬 DOC-1 的區段或之後的 W-DOC-FINAL） |
| C-3 | **§4.3 Plan 列寫「Planner 決定工具呼叫順序與候選出發時間」，而 Algorithm 1 第 05 行是確定性的**（§8 說明：LLM 只在第 01、08、18、23 行），實作也依第 05 行。§4.3 的表列是設計文字，本 Ticket 只在表後新增現況、沒有改寫該列。是否要改寫該列 | Design Authority |
| C-4 | 架構圖的 `D`、`K`、`R`、`OUT` 與 ④、⑥、⑦、⑧ 同列（它們在圖上就是同一個節點），③、⑤ 以子圖列加各元件列表示。若 Reviewer 認為 AC (2) 的「各一列」要求分開，屬 Reviewer 的判斷 | Reviewer |
| C-5 | 第 13 項測試規格的「最終輸出沒通過規則 5」只能以 monkeypatch 強制（真實的檢查程式不會發生，INV-J）；worklog 第 6.4 節已寫明，`DESIGN.md` 沒有寫成已在產品中發生 | 資訊 |
| C-6 | 新增的連結都是文字的章節指向（「§9.7」「§3.1」），沒有使用 Markdown 錨點；GitHub 產生的錨點寫法 NOT VERIFIED（同 DOC-1 的 C-5） | 資訊；DOC-4（R-43-DOC4-3） |
| R-1 | Independent audit（第 10 節） | Orchestrator |
| R-2 | DOC-3、DOC-4 依 SPEC-DOC 的順序接續；`README.md` 的 4 筆第三類命中由 DOC-4 修正（R-43-DOC4-1）。AB-12 不因本 Ticket 記為 PASS | Orchestrator；之後 DA |
| R-3 | Push、PR、合併 | acceptor（RB-1） |

## 12. Artifacts

- 修改：`DESIGN.md`（117 行新增、4 行刪除）。
- 新增：本 worklog `docs/governance/records/worklog/issue-44.md`。
- 沒有修改其他檔案。

## 13. Commit 與最終驗證

- Commit：在 topic branch `oc1-run6-doc` 作本機 commit（SA-1），只 stage `DESIGN.md` 與本 worklog；不 stage run record 與 `docs/review/ui-delta-review-20261120.zip`；不 push。Commit 的 hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
- 修改後的 pytest（commit 前，工作目錄只有 `DESIGN.md` 與本 worklog 的變更）：**`10542 passed in 550.23s (0:09:10)`**（第 8.1 節）。

## 附錄 A：E-4 第三類命中的逐筆位置（CL-DOC-2）

`D:n` 是修改後 `DESIGN.md` 的第 n 行，`R:n` 是 `README.md` 的第 n 行；同一行出現兩次的詞列兩次。全部「未修正」：本 Ticket 不得修改這些區段。最後一欄是 DOC-1 worklog 附錄 A 對同一行同一詞的分類（以修改前的行號對應），本 Ticket 沿用。

| 負責 | DOC-1 的分類 | 筆數 | 命中 |
| --- | --- | --- | --- |
| DOC-1 | F | 39 | `D:3` 完成、`D:11` 完成、`D:11` 完成、`D:11` 完成、`D:84` 完成、`D:113` 完成、`D:513` 完成、`D:793` 完成、`D:891` 完成、`D:891` 完成、`D:893` 完成、`D:896` 完成、`D:902` 完成、`D:905` 完成、`D:906` 完成、`D:1027` 完成、`D:1062` 完成、`D:1069` 完成、`D:1119` 完成、`D:1121` 完成、`D:1123` 完成、`D:1123` 完成、`D:1124` 完成、`D:1124` 完成、`D:1126` 完成、`D:1126` 完成、`D:1128` 完成、`D:1129` 完成、`D:1130` 完成、`D:1134` 完成、`D:1204` 完成、`D:1224` 完成、`D:1228` 完成、`D:1228` 完成、`D:1228` 完成、`D:1266` 完成、`D:1272` 完成、`D:1309` 完成、`D:1440` 完成 |
| DOC-1 | E | 6 | `D:7` PASS、`D:7` PASS、`D:1056` PASS、`D:1274` PASS、`D:1305` PASS、`D:1307` PASS |
| DOC-1 | B | 47 | `D:62` 分位數、`D:63` P90、`D:63` P90、`D:63` P50、`D:63` 分位數、`D:64` 警特報、`D:67` Google、`D:91` Google、`D:93` P90、`D:93` P50、`D:93` 分位數、`D:96` 警特報、`D:100` Google、`D:100` Google、`D:101` Google、`D:101` Google、`D:104` 警特報、`D:288` P90、`D:288` 分位數、`D:331` 警特報、`D:338` 警特報、`D:375` 警特報、`D:375` 警特報、`D:379` Google、`D:379` Google、`D:379` Google、`D:559` 驗證過、`D:625` P90、`D:672` 分位數、`D:702` P90、`D:702` P90、`D:702` 分位數、`D:745` P90、`D:745` P50、`D:745` 分位數、`D:770` Google、`D:770` Google、`D:820` 已驗證、`D:820` 已驗證、`D:844` 已驗證、`D:860` 已驗證、`D:921` 警特報、`D:1198` 警特報、`D:1238` 警特報、`D:1251` 已驗證、`D:1255` P90、`D:1255` 警特報 |
| DOC-1 | C | 17 | `D:66` PASS、`D:269` 驗證過、`D:276` PASS、`D:292` PASS、`D:297` PASS、`D:298` PASS、`D:304` PASS、`D:310` PASS、`D:317` PASS、`D:333` PASS、`D:334` PASS、`D:835` PASS、`D:835` PASS、`D:845` PASS、`D:907` PASS、`D:1236` PASS、`D:1250` PASS |
| DOC-1 | B,C | 2 | `D:280` 驗證過、`D:280` 驗證過 |
| DOC-1 | D | 5 | `D:367` PASS、`D:367` PASS、`D:716` PASS、`D:1228` PASS、`D:1302` PASS |
| DOC-3 | B | 5 | `D:1366` 分位數、`D:1376` 驗證過、`D:1382` 已驗證、`D:1391` 警特報、`D:1396` 分位數 |
| DOC-3 | C | 1 | `D:1380` PASS |
| DOC-4 | G | 4 | `R:3` 多個 Agent、`R:20` P90、`R:20` P50、`R:20` Google |
| 無 Ticket（DD-DOC-4：§1、§13.1～§13.5） | B | 1 | `D:51` Google |
| 無 Ticket（DD-DOC-4：§1、§13.1～§13.5） | A | 47 | `D:1466` P90、`D:1466` P90、`D:1466` P50、`D:1466` 分位數、`D:1466` 分位數、`D:1466` 分位數、`D:1469` Google、`D:1469` Google、`D:1473` 警特報、`D:1473` 警特報、`D:1474` P90、`D:1474` Google、`D:1479` Google、`D:1486` 分位數、`D:1495` PASS、`D:1498` 警特報、`D:1498` 警特報、`D:1498` 警特報、`D:1499` 完成、`D:1500` 完成、`D:1536` 警特報、`D:1557` 警特報、`D:1560` 完成、`D:1571` 完成、`D:1593` 完成、`D:1595` 完成、`D:1603` 完成、`D:1611` 只留在、`D:1645` 完成、`D:1648` 完成、`D:1656` 分位數、`D:1663` 驗證過、`D:1664` PASS、`D:1665` Google、`D:1668` 完成、`D:1669` PASS、`D:1675` PASS、`D:1678` PASS、`D:1680` 完成、`D:1704` 已驗證、`D:1725` 警特報、`D:1764` Google、`D:1764` Google、`D:1768` Google、`D:1783` 驗證過、`D:1783` PASS、`D:1783` PASS |
| 無 Ticket（DD-DOC-4：Change Log 既有列） | A | 10 | `D:1403` P90、`D:1403` P50、`D:1408` 完成、`D:1413` 分位數、`D:1420` 完成、`D:1420` 完成、`D:1427` PASS、`D:1427` PASS、`D:1433` 已驗證、`D:1438` 驗證過 |

## 14. 結案（orch-default §7 P8；record-only 的附加，2026-11-26）

本節依 Orchestrator 的 P8 派工與 `docs/governance/records/decisions/decision-20261126-issue44-qda.md` 的 R-44-1 附加。上文（第 1～13 節與附錄 A）不改寫，本節只附加。`DESIGN.md` 沒有再修改。

讀過：`docs/governance/records/audit/issue-44-c1-r1.md` 全文（SHA-256 `ed3599658fd8f8d79ffa01a5f69705af92fb7f524a0d3b8dea6bc3f14737c009`，本 Executor 以 `sha256sum` 重算相同）；`decision-20261126-issue44-qda.md` 全文（commit `3617990`）；`derivation-spec-doc.md` §14 的 CL-DOC-4、CL-DOC-5；run record 第 6 節事件 14～18。

### 14.1 R-44-1

**(a) F44-R1-01 的更正。** 第 7 節末段（第 190 行）列出的 8 個 hunk 位置本身正確，但其後的序數敘述錯誤：「前五個在 §3」「第六個在 §4.3」「第七、八個在 §8」，再另列最後一個 Change Log。這樣數下來是 9 個，與上一句的 8 個不符。以 `git diff -U0 1e2f2ca..b52525c -- DESIGN.md` 的 `^@@` 順序，正確的歸屬是：

| 序數 | hunk | 區段 | 變更表 |
| --- | --- | --- | --- |
| 1 | `-152 +152` | §3 | #1 |
| 2 | `-156,0 +157,2` | §3 | #2 |
| 3 | `-172 +174,35` | §3 | #3、#4 |
| 4 | `-182,0 +219,41` | §3.1（新增） | #5 |
| 5 | `-273,0 +351,9` | §4.3 | #6 |
| 6 | `-888 +974,27` | §8 | #7、#8 |
| 7 | `-907 +1019` | §8 | #9 |
| 8 | `-1328,0 +1441` | §13 Change Log 表尾 | #10 |

也就是第 1～4 個在 §3／§3.1、第 5 個在 §4.3、第 6～7 個在 §8、第 8 個在 Change Log（與 R1 第 3 節、第 7 節 E-5 列，以及 DA record 第 2.4 節相同）。第 190 行保留原文，以本節為準。這個更正不影響範圍的判定：8 個 hunk 都在 DOC-2 的區段內（R1 第 7 節）。

**(b) Concerns 的處置**（都引用 `decision-20261126-issue44-qda.md`）：

| Concern | 處置 | 依據 |
| --- | --- | --- |
| C-2（§4.2 規則 2 第 1 項「沒有提供時 Planner 追問」，`DESIGN.md:314`） | **要同步，由 DOC-3 做**：在該子句之後緊接加現況註記（缺出發油量由表單的檢查擋下，依 SPEC-001 4.2 與 SPEC-PLN FM-2），原句逐字保留。DOC-2 不修改；DOC-1 不需要 rework | RS44-01 的裁決（該 record 第 2.1 節）；CL-DOC-4；R-44-DOC3-1 |
| C-3（§4.3 Plan 列「Planner 決定工具呼叫順序與候選出發時間」，`DESIGN.md:345`） | **要改寫該儲存格，由 DOC-3 做**：改為與 Algorithm 1 第 05、08 行一致（Planner 規劃工具呼叫；候選出發時間由主程式依固定規則產生）。DOC-2 新增的 §4.3 現況說明不改 | RS44-02 的裁決（該 record 第 2.2 節）；CL-DOC-4；R-44-DOC3-2 |
| C-4（D／K／R／OUT 與 ④／⑥／⑦／⑧ 共用一列） | **在契約內，接受** | 該 record 第 2.3 節；CL-DOC-5 |

### 14.2 C-1、C-5、C-6 的最終處置

| Concern | 最終處置 | Owner |
| --- | --- | --- |
| C-1（§3.1 Mermaid 在 GitHub 上的實際顯示） | 在契約內（AF-3、SPEC-DOC §8.2 允許 NOT VERIFIED；R1 第 8 節）；R1 逐邊閱讀沒有發現語法問題。維持 **NOT VERIFIED** | Orchestrator 追蹤；acceptor 若在 GitHub 上看到顯示問題或提供顯示證據，route 至 Orchestrator |
| C-5（第 13 項「最終輸出沒通過規則 5」只能以 monkeypatch 強制） | 在契約內，資訊（R1 第 8 節；DA record 第 2.4 節末段）。不擴張為自然發生或窮舉驗證的主張 | 無需動作；SIA 知悉 |
| C-6（文字的章節指向，GitHub 錨點寫法 NOT VERIFIED） | 在契約內（DD-DOC-3；R1 第 8 節）；由 DOC-4 依 R-43-DOC4-3 承接 | DOC-4（#46） |

### 14.3 Audit 鏈

| 步驟 | 內容 | 紀錄 |
| --- | --- | --- |
| R1（cycle 1） | `primary_reviewer`：Codex `gpt-6.1-sol`／`high`（派工者核對 `turn_context` 符合）。**`Verdict: PASS`**，blocking finding 0；F44-R1-01（Low，non-blocking）；routing signals RS44-01、RS44-02 交 DA | `docs/governance/records/audit/issue-44-c1-r1.md`（SHA-256 `ed3599658fd8f8d79ffa01a5f69705af92fb7f524a0d3b8dea6bc3f14737c009`）；run record 第 6 節事件 17 |
| DA determination | RS44-01、RS44-02 分配給 DOC-3（CL-DOC-4，R-44-DOC3-1～4）；C-4 接受（CL-DOC-5）；F44-R1-01 以本節處理。**DOC-2 不需要 correction，也不需要 R2** | `docs/governance/records/decisions/decision-20261126-issue44-qda.md`（commit `3617990`）；run record 第 6 節事件 18 |
| R-44-1 | 本節（record-only，不改變受審 subject 的 identity；orch-default §7 P7） | 本 worklog |

Model diversity：不主張（Bindings 第 5 節）。Executor 是 `claude-opus-5-5`／`high`，Primary 是 Codex `gpt-6.1-sol`／`high`。

### 14.4 最終狀態

- **受審 subject**：`b52525c4b13fed9c7a5b80f8c8a94b9acbd086fb`（branch `oc1-run6-doc`；BASE `1e2f2ca`）。之後的 commits 都是 record-only（run record、audit record、DA record 與 `derivation-spec-doc.md` §14、本 worklog）。
- **pytest**：Executor 在 subject 的工作目錄 `10542 passed`（第 8.1 節，`10542 passed in 550.23s (0:09:10)`）；R1 兩輪也都是 `10542 passed`（audit record 第 7 節）。本次附加沒有修改程式、測試或 `DESIGN.md`，沒有重跑 pytest。
- **沒有任何 API 或 LLM 呼叫，沒有支出，沒有網路請求**（DOC-2 的執行與本次附加都是如此）。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程。
- **狀態**：DOC-2 的 Executor 工作完成；R1 PASS；routing signals 已由 DA 裁決；不需要 correction 與 R2。DOC-2 的結案由 Orchestrator 依 orch-default §7 P1～P8 判定。這不是 SPEC-DOC 的 phase acceptance，**AB-12 不因此記為 PASS**，也不是 release authorization（push、PR、合併屬 acceptor，RB-1）。

### 14.5 NOT VERIFIED／NOT RUN

| 項目 | 狀態 | Required authority |
| --- | --- | --- |
| §3.1 Mermaid 與章節錨點在 GitHub 上的實際顯示 | NOT VERIFIED | Orchestrator 追蹤；acceptor（顯示證據）；錨點由 DOC-4 承接 |
| 課程架構圖 ①～⑩ 的獨立視覺核對（R1 的 worktree 沒有這張未追蹤的圖） | Reviewer：NOT VERIFIED（Executor 在本機以 Read 唯讀檢視過，第 6.5 節） | acceptor（若要提供原件或授權）；DA（是否需要進一步的原件證據） |
| 產品中的真實 Planner 呼叫（第 01、18、23 行，W-PLN-LIVE） | BLOCKED／NOT RUN | acceptor（RB-4 支出、RB-3 憑證）；之後 DA |
| 第 08 行的工具呼叫迴圈（W-PLN-ACQ）；暮光終、加油站資料、路況事件的取得（G-SRC） | 尚未實作；NOT RUN | DA（derivation）；acceptor（憑證、支出） |
| 規則 3 的產品判定、逐段天氣（W-VAL-R3） | BLOCKED／NOT RUN | acceptor（RB-3 氣象署授權碼、界線資料的取得指示）；之後 DA |
| 正式的路線解析（W-PLN-RREQ）；產品中的真實路線請求；真實道路名稱 | 尚未實作；NOT RUN；NOT VERIFIED | acceptor（詞彙表內容、對外網路請求的指示）；DA |
| 知識庫與出處（W-PLN-KB、G-KB） | 尚未實作；BLOCKED | acceptor（詞彙表內容）；DA（Spec） |
| 真實 GPX、真實 Profile、保留行程與介面上的表現 | NOT VERIFIED／NOT RUN | acceptor（RB-7 的逐路徑授權） |
| E1 Lite 的正式執行；E2 | NOT RUN | acceptor（OC-1 §4.2）；E2 另需 DA 的 derivation 與 acceptor 的支出授權 |
| 本 Executor assignment 的全程 binding | 自我觀測 {(`claude-opus-5-5`, `high`)}；正式核對由派工者記錄 | Orchestrator |
