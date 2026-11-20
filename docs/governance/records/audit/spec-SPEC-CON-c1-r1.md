# SPEC-CON — Spec Integration Audit，cycle 1，R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-CON v1（`decisions/derivation-spec-con.md` §1–§9、§13 CL-CON-1／2，含全部引用與 §7、§8）→ #28 CON-1、#29 CON-2；共用 boundary 為 SPEC-PLN §3、§4.10、§5、§9.2、§12、CL-PLN-1～4，並適用派工列出的 DA records |
| Subject BASE | `5edf511be9a299fa665b78e2ac33db3da393e7ae` |
| Subject HEAD | detached HEAD `e11b57430b520176645231cc5c9ff51590111ca5` |
| Audit kind | **Spec Integration Audit of SPEC-CON, R1, cycle 1（not a Ticket audit）**；治理 §4.7 的獨立 audit instance |
| Role | `primary_reviewer`，Codex，Bindings m3 O-6 |
| 工作位置／日期 | 本次專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cxsiacon`；2026-11-21 |
| 派工事件 | `docs/governance/records/run/run-20261120-oc1-run4.md` §6 **事件 46**；快照目前寫「進行中」 |

## 1. Assurance

| Independence property（治理 §2.3） | 本次滿足方式與證據界線 |
| --- | --- |
| Independent context | fresh Codex thread，沒有繼承 Executor 的對話或推理；pack 沒有指定結論。自行由契約、原始程式、測試、git 歷史及獨立 probes 形成判斷。歷次 audit 與 worklog 作為待核對 evidence，不以其 PASS 代替本次整合審查。 |
| Verifiable binding | 依 Bindings §3.3，由 **dispatcher／Orchestrator** 在 Run 4 **事件 46** 回收本 record 時，核對全部 rollout 的 model／effort／sandbox、session／turn 數、存取紀錄、唯一新增檔與 SHA-256。受審快照尚未記載這些 return evidence，**本 reviewer 不自述為已核對**；見 NV-SCON-01。未讀取 worktree 外 transcript。 |
| Autonomous access | 自主在本 worktree 讀契約、原始材料、git 歷史與 diff，執行 PATH 上的 `python`、指定全套測試及自己的記憶體 probes。未取得私有資料、憑證或其他 checkout；未呼叫網路、GitHub、API；未執行 `experiments/` 腳本。 |
| Self-written record | 本 record 由本次 Codex 親自新增；沒有委派 subagent。未修改實作、測試、契約、worklog、run record 或 gates，未 stage／commit。Dispatcher 依 O-6 原樣回收，不改寫 findings／verdict。 |

Model evidence 與 independence 分開陳述：

- **CON-1 Executor**：Run 4 事件 7 記錄 agent `a5055afc15f0c91a7` 全程觀測 `claude-opus-5-5`／`high`，135 則；與 #28 worklog §12 的引用一致。
- **CON-2 Executor**：Run 4 事件 14 記錄 agent `a61fe625e5a03b45b` 全程觀測 `claude-opus-5-5`／`high`，214 則；與 #29 worklog §12 一致。
- **Primary**：本次是 **Codex**。事件 46 宣告 mapping 為 `gpt-6.1-sol`／`high`；這是 dispatcher 宣告，**本次實際 runtime 組合仍待 dispatcher 依 O-6 核對並填入該事件**，不能拿歷次 qualification 或 Ticket reviewer 的 runtime 代替。
- **no model diversity claim**。Bindings §5 沒有建立本次 assignment 的 diversity 關係，不以模型產品名稱不同推論。

正式採用本 record 前，NV-SCON-01 的 binding evidence 必須由 dispatcher 補齊；產品審查結論不能代替該核對。

## 2. Findings

**新的 blocking findings：無。新的 non-blocking findings：無。未決的 DA routing signals：無。** 因此沒有新增 required fix 或 non-blocking finding 的 disposition。既有 tracked items、已處置 concerns 與未驗證事項分列於 §8、§9，不冒充本次新 finding。

沒有重開 R1-28-01 或 R1-29-01～03。以下整合檢查未出現推翻其 closure 的新 evidence；原結論與後續處置仍由原始 Ticket records 分別承載。

## 3. 審查依據與 subject 分解

閱讀 root `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3（含 O-6、§3.6、§3.7、§5、§7），生效的治理本文 §2.3、§3.8、§4.1–§4.7，impl-default v2 §6／§7、orch-default v2.2 §6／§7；OC-1、SPEC-CON 全部適用條款及 RV／TB／TX／DF／SC／V／DD、SPEC-PLN 的共用邊界與 clarifications、SPEC-VAL 的 consumer 契約及 §13。另核對 first-run derivation 的 BD／AB allocation／gaps、高風險 §3–§5、E1 freeze preparation §1.2、PD-5、issue29 QDA 全部裁決、issue30 QDA、issue32 QDA 中 CON 邊界及最終取代關係、SPEC-VAL phase acceptance、SPEC-RTE phase acceptance 的 TI-RTE-CON-1。

原始來源包括 `DESIGN.md` 的 NFR、plan 輸出及保守估計／規則限制，SPEC-001 §4.1–§4.13、固定表／文字、§7 與 S-cases，SPEC-RESOLUTION-001 的休息／涵蓋比例邊界。逐讀六個 `plan` 模組，檢視兩份 CON 測試的來源比對、欄位比對、V-cases、型別／精度／隱私／static checks；另讀 SPEC-VAL 實際呼叫與 producer 函式，使用其輸出作獨立腐化探測。核對兩份 worklog、四份 Ticket audit records、Run 4 §5、§6、§8.1。

| 檢查／命令 | 結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 5edf511`、`git status --short` | HEAD／BASE 與檔首一致；開始時 status 空。 |
| `git log --oneline 5edf511..HEAD`、`git diff --stat 5edf511..e11b574` | 43 檔，17328 insertions、11 deletions；CON 之後是 SPEC-VAL 產物與 record-only commits，沒有隱藏的 CON 產品 delta。 |
| `git diff 5edf511..e11b574`（由 subprocess 讀入記憶體，再按責任及實際檔案核對） | 17631 行／1470921 bytes；SHA-256 `465a35a4d29dc716a5daa80ede42ae6e79193bc2a967211ce89bedeea188d6ca`。沒有把整個範圍錯認為只有 CON。 |
| `git diff 5edf511..HEAD -- src/moto_copilot/plan tests/test_plan_con1.py tests/test_plan_con2.py` | 4840 行／228053 bytes；SHA-256 `b47d7d0b96d4a924b327449567ea572744612b7063c0d50c9132fdf5077ec3ae`。與新增程式、測試及四個 CON commits 對應。 |
| `git log --format='%h %s' 5edf511..HEAD -- src/moto_copilot/plan` | **只有** `9061fc0`、`4038063`、`fe7cddd`、`5341fad`。逐一 `git diff-tree --no-commit-id --name-only -r <sha>` 核對其檔案範圍。 |
| `git diff 5341fad..HEAD -- src/moto_copilot/plan tests/test_plan_con1.py tests/test_plan_con2.py` | **0 bytes**。SPEC-VAL 沒有修改 CON 產物。 |
| `git diff 9370ce0..HEAD -- tests/test_plan_con1.py` | 只新增 `TEXT_CONSTANT_NAMES` 中的 `TX_GUARD_FILE` 一行；其他名稱、斷言與邏輯不變，符合 QDA-29-03 §7 第 4 點。 |
| `git ls-tree -r --name-only 5edf511 -- tests`，逐檔 `git diff 5edf511..HEAD -- <path>` | BASE 已存在的測試檔修改清單 **空**；CON-1 是本範圍新檔，CON-2 對它的唯一延伸已如上核對。 |
| `git diff --name-only 5edf511..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes experiments app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py` | **空**。涵蓋 FM-6、分析計畫及 freeze 路徑，沒有在指紋目錄新增 `.py`。 |
| `git diff --check 5edf511..HEAD` | exit 0。 |

**範圍判讀。** Aggregate diff 的 `validator/`、`sources/` 及三份新 VAL 測試確實有變更，不能宣稱整個 `5edf511..HEAD` 的所有 CON 禁改路徑均為空。它們由 SPEC-VAL DD-VAL-1／§6.0 授權，Run 4 事件 45 的 phase acceptance 已接受；不是 CON Executor 觸及禁改範圍。逐一 CON commit 只改 `plan/` 與該票測試；records 由其各自角色承載。SCON-AC4 的 Spec 範圍判定以這個可驗證的歸屬分解為據，沒有豁免 FM-6 或把 VAL 變更歸給 CON。

## 4. 治理 §4.7 的五個範圍

### 4.1 跨 Ticket invariants

**PASS（SPEC-CON 分配範圍）。** CON-2 的 Schema enum 與驗證實際使用 CON-1 的 `REASON_CODES`、`REASON_CLASSES`、`SOURCE_TYPES`、`guidance`；沒有重寫代碼或指引。`validate.py:36` 的表匯入、`:200` 起 `_rule_result_violations` 與 Evidence 檢查、`schema.py` 的表驅動 enum 可互相對應。TB-2 是 21 碼，排除 `R3_AREA_UNMAPPED`；每個 UNKNOWN 的允許分類能取得 TB-3 固定指引。缺分類、錯指引、PASS／FAIL 帶 UNKNOWN 欄位均拒絕。

以 `git show 4038063:src/moto_copilot/plan/texts.py` 的 AST 比較最終檔：只移除新 `TX_GUARD_FILE` assignment 與其說明後完全一致；`tables.py`、`display.py` 的 `4038063..HEAD` diff 為空。**TX-EXPL、TX-CPLABEL、既有 TX-REASON、DF 全部未變。** 這符合 issue32 QDA §8、§10.9 的「CON-1 不重開」，也符合後續 CL-PLN-4 由 producer 選擇 S3／S3r、S4 的責任分工。

CON-1 的 AST／I-O／logging 限制在最終六模組全部受測；本次另作獨立 AST 掃描，六模組通過。只見標準庫、jsonschema、同 package、`contracts.schemas` 常數，沒有反向匯入 VAL／sources／PLN、HTTP／LLM client 或開檔、寫檔、logging 呼叫。

### 4.2 Spec-level AC coverage 與所分配 AB

| AC | 判定與整合 evidence |
| --- | --- |
| **SCON-AC1** | **PASS**。兩票 closure 的 P1～P8 與原始 records 對應，詳 §5；P9 的跨票驗證在本次 phase 層完成。沒有用本次 SIA 取代 Ticket audit。 |
| **SCON-AC2** | **PASS**。表只定義一次；自行由 SPEC-001 原表行範圍抽欄位，與實際 Schema 的 properties、required、closed object 比對，完整清單在 §6。WeatherSegment、BreakRequest 與 SC-5 的排除各自明列，沒有漏欄位而默認覆蓋。 |
| **SCON-AC3** | **PASS（有限測試及程式閱讀）**。三個 public validators 先 Schema、後交叉檢查；V-1 不合格時回傳非空訊息，無 default 補缺。獨立 617 個 validator cases、逐欄刪除／額外欄位、實際 VAL producer 輸出腐化、極大整數與循環輸入詳 §7。DD-CON-2 的輸入 sentinel 不回顯，固定表缺鍵的 message／args／cause／context 都乾淨。這不是任意 Python 物件的窮舉證明。 |
| **SCON-AC4** | **PASS**。§3 的 CON commit 歸屬、禁改路徑、既有測試與 FM-6 核對成立；SPEC-B1／R1／E1／RTE／VAL 測試都包含於兩輪 **8403 passed**。未把 aggregate VAL 的合法變更隱瞞為空。 |
| **SCON-AC5** | **PASS**。全部六個 plan 新模組的字串／docstring／註解 E-7 掃描通過；兩份 CON 測試及 worklog 的相關文字均核對。測試中的禁詞是 scanner 的負例，worklog／audit 是規則引述與否定說明，沒有把它們當產品宣稱。固定文字沒有百分位估計、官方雨量警報、導航優越性、已驗證折返啟發式或「檔案只留使用者電腦」的宣稱；國道文字保留非主管機關驗證的限制。 |

五條 AC 合起來涵蓋 SPEC-CON §7 **分配的部分**：AB-2 的結構、AB-6 的 FuelPlan 結構／null 傳遞、AB-7 的表／RuleResult／狀態推薦一致性與報告結構、AB-10 的 Evidence／結果隱私／不補值／simulated 結構、AB-13 的本 Spec 測試與本次 SIA evidence。**DA phase acceptance 尚待另派**，本次不把 AB-13 全部完成或任何整項 AB 記為 PASS。

### 4.3 整合行為

**PASS（離線、合成輸入）。** 直接使用目前的 `sources.compute_fuel_plan`、`validator.judge_rule1`、`judge_rule2`、`judge_rule4`、`make_rule_result`、`plan_status`、`recommend`、`evaluation_record`、`check_traceability`、`rule5_result`、`rule5_attempt`，將實際產生的 FuelPlan、RuleResult、Evaluation、Rule5Attempt 嵌入合成 PlanResult，通過 CON validators；不是只用手填 RuleResult 假裝 consumer 整合。

缺站營業時間、缺 tank、缺 consumption 的三組實際 producer 結果為 UNKNOWN，經推薦／狀態重算後 PlanResult 仍合格；UNKNOWN 站之後偷偷補回油量得到 V-8。另腐化為 waypoint、錯 plan_status、缺 stop_reason、錯 simulated、懸空 Evidence reference、非空 weather、小數 ridden_share_pct、GPX 字串，分別被 V-8／11／13／6／5／1／1／9 拒絕。沒有修改輸入、沒有 stdout／stderr 或例外值外流。

CL-CON-1 的 public API matrix 共 60 組（四種非 route_error kind × 1／2／3 輪 × 五種 stop 值）與契約一致；evaluation_failed 保留第 0 輪且全部 stop 為 null。既有測試另含 found 的最後輪可用候選與較早輪 stop 為 null 的案例。CL-CON-2 三個 helper 各自先 NFKC，V-9 經同一實作；與修改前 CON-2 的 2009 組獨立比較相同。TI-RTE-CON-1 的 `73`／`null` 接受，`73.0`／`73.5`／`101`／`-1`／bool 拒絕，計數 n、N 不塞進 Schema。

100 組 30 位小數秒以 Fraction 獨立核對 floor，並以實際 VAL `recommend` 選推薦，再交 CON V-12，全數一致。符合 issue30 QDA／CL-VAL-1 的精確時刻語義，沒有依賴 rank_key 的內部形狀。

**不記為已涵蓋**：GD-5／LM-6／UN-2a 的正式接線、CL-PLN-4 的正式模板組裝、真實來源／API、UI 狀態顯示鏈。這些仍由 PLN／G-SRC／G-APP 與相應 authority 承接。

### 4.4 最終 subject coverage

**PASS（本次受審產物）。** #28 的 final audit subject `cbadc81`，#29 的 `a7f68f6`，與本次 HEAD 的 CON 產物差異已明確分解：#29 經 DA 授權為 #28 的 texts 增加一個常數及 exact-set 一行；之後 CON 的六模組與兩份測試沒有 delta。全部現在的 consumers 在 HEAD 上接受兩輪完整 regression 與獨立 probes。本次 record 覆蓋的是 `e11b574` 整合狀態，不假設 literal Ticket SHA 相同。

SPEC-VAL 的 SIA／phase acceptance 僅用來確認 consumer 的已接受邊界及殘餘 tracked items；它們沒有代替本次 SCON-AC 核對。TI-VAL-RSV-1 是 producer 端另行處理的已接受 fail-closed 限制，不是本次發現的 CON 回歸，未重開 VAL Ticket。

### 4.5 Traceability 與 boundary 符合性

**PASS（SPEC-CON 的 allocation consistency）。** OC-1 §2.1、§3.1 → SPEC-CON §1、§3、§7 → §6.1／§6.2 → #28／#29，引用鏈完整。重建兩份 Issue body 的 UTF-8 SHA-256 都與 pack 及 Run 4 §4 相同（§7），未呼叫 GitHub。

CON 定義結構與一致性；VAL 計算／判定並消費它；PLN 產生、組裝及送出前驗證；RTE 計算涵蓋比例，CON 只承接序列化；R1 的 RouteSnapshot／contracts 不由 CON 再定義。這些分工沒有造成分配的歧義重疊或矛盾。CON 同時接收規則 3 的表中既有結果，不等於已完成預報到結果的判定。

SPEC-CON **不是 OC-1 最後一份未結 Spec**，因此本次沒有聲稱完成全部 derived Specs 的整體 AB coverage。first-run §4／§6 的後續缺口與 SPEC-PLN §5 仍有歸屬：SPEC-PLN、G-APP、G-SRC、G-KB、G-ING、G-E2、G-DOC 等未完成；AB-5／WeatherSegment 的 W-CON-WX 仍 BLOCKED。這些事實不是擅自為 CON 增加 Must，也不妨礙其已分配結構部分的審查。

## 5. SCON-AC1：Ticket completion records 的核對

| Predicate | #28 CON-1 | #29 CON-2 |
| --- | --- | --- |
| P1 | 無依賴。 | 依賴 #28 已 closure。 |
| P2 | OC-1 → SPEC-CON §6.0／§6.1 → Issue #28；body hash 相同。 | 同鏈 §6.2，另含 CL-CON-1／2、R-29-1～3；body hash 相同。 |
| P3 | worklog §7、§11 的 gates／逐 AC evidence；本次在最終 HEAD 重跑回歸。 | worklog §7、§11 的 gates／AC／correction evidence；本次重跑最終回歸。Mutation 主張另列未獨立重作。 |
| P4／P5 | R1 BLOCKING → `4038063` correction → R2 PASS；R1-28-01 RESOLVED，無剩餘 finding。 | R1 BLOCKING → `5341fad` correction → R2 PASS；R1-29-01～03 RESOLVED。 |
| P6 | 原 concerns 在契約內；C-3／4 是條件式 DA 問題。 | QDA-29-01／02（`9370ce0`）及 QDA-29-03（`eb84f4b`）已有 DA decision；不再未決。 |
| P7 | audit subject `cbadc81`；之後 CON-2 的明確 delta 由 R2／DA 及本次整合核對。 | audit subject `a7f68f6`；此後 CON 產品與測試沒有 delta。 |
| P8 | `d89e822` 的 worklog §12 反映結案及 tracked items。 | `480bf45` 的 worklog §12 反映結案、NV 與 PLN 接續要求。 |
| P9 | 兩票的跨 Ticket 整合由本次 §4.1／§4.3／§7 提供 phase 層 evidence。 | 同左；不以單票 PASS 直接推論。 |

以 `git show HEAD:docs/governance/records/audit/<file>` 的原始 git bytes 計算，四份 records 的 SHA-256 為：

- #28 R1：`0d1dd5070088b9f86fe2de53a75e314221e5081cdf0d27aee5a35e44910f4289`；R2：`218858fb306e7daa7a14eb15c2f71507931ee0a43435b41d157df085a1797018`。
- #29 R1：`883f243a68de8be8a51f04e5a280d39c8ae8baa2a7824d3df8092c39e2962293`；R2：`01d3a6604ae4cbb21a4e79c396c0379a3018e760f5f90264f1c7c5db5182f9b1`。

與 Run 4 事件 5／7／11／14 及 worklog 引用相符。Dispatcher 已在這些事件補記當時 binding；早期 record 的待補 binding 不當作仍然未解，也沒有去 worktree 外讀 transcript。P10 的本 Spec DA phase acceptance 不由此表宣告完成。

## 6. SCON-AC2：自行枚舉 SPEC-001 §4.1–§4.13 的欄位

以下由原表逐欄核對 `plan/schema.py`，不是轉錄 Executor 的 coverage 摘要。輸出物件皆 `required == properties`、`additionalProperties: false`；nullable 依原表及 SC 規則。巢狀欄位另列。

| 原表／Schema | 實際輸出欄位；排除另註 |
| --- | --- |
| §4.1 PlanRequest，:98–111／`PLAN_REQUEST` | `request_id, route_id, route_request, plan_date, earliest_departure, latest_arrival, start_fuel_pct, free_text, breaks, rest_policy, refuel_stops, conflicts, data_mode, requested_at` |
| RouteRequest，:119–124 | `trip_type, origin, destination, via, target_gpx_ref, target_gpx_turnaround_km` |
| PlaceRef，:130–133 | `kind, ref_id, name, entry_ref_id` |
| BreakArrangement，:141–144 | `after_checkpoint_id, duration_s, purpose, origin` |
| RefuelStop，:191–192 | `checkpoint_id, origin` |
| ConflictNotice，:200–203 | `field, free_text_value, adopted, message`；adopted 為 form。 |
| §4.2 ClarificationRequest，:211–215 | `request_id, questions`；每題 `topic, text, options`。 |
| §4.3 PlanResult，:225–239 | `plan_schema_version, result_kind, adopted_conditions, route, route_error, evaluation, candidates, recommended_plan_id, replan_rounds, explanation, rule5_log, infeasibility_report, evidence, status_origin, created_at` |
| §4.4 Evaluation，:259–263 | `candidates_total, candidates_evaluated, completed, failure, step_min`；step_min 嚴格 int 15。 |
| §4.5 Candidate，:275–286 | `plan_id, round_index, departure_time, eta_typ_end, eta_safe_end, time_limit, time_margin_s, plan_status, rule_results, fuel_plan, weather`；`time_limit_basis` 依 SC-5 不輸出。 |
| §4.6 RuleResult，:292–299 | `rule_id, result, reason_class, reason_code, reason, evidence_ids, manual_check_guidance`；`overrun_s` 依 SC-5 不輸出。 |
| §4.7 FuelPlan，:320–325 | `reserve_pct, reserve_l, tank_capacity_l, consumption_l_per_100km, profile_evidence_id, checkpoints` |
| FuelCheckpoint，:331–339 | `checkpoint_id, kind, arrival_typ, arrival_safe, fuel_on_arrival_pct, fuel_on_arrival_l, refuel_planned, station_status, station_evidence_id` |
| §4.8 WeatherSegment，:349–358 | **SC-3 全部不定義**：`seg_index, arrival_typ, arrival_safe, pop_pct, pop_class, forecast_period_start, forecast_period_end, forecast_resolution_h, in_rule3_range, evidence_id`。Candidate.weather 僅允許空清單，非涵蓋 WeatherSegment。 |
| §4.9 ReplanRound，:370–375 | `round_index, changes, change_summary, candidates_evaluated, best_status, stop_reason`；CL-CON-1 為 stop 規則的有效 clarification。 |
| ArrangementChange，:381–384 | `kind, checkpoint_id, from_duration_s, to_duration_s` |
| §4.10 Explanation，:396–401 | `text, planner_text, planner_text_status, rule5, citations`；`origin` 依 SC-5 不輸出。 |
| Citation，:403 | `doc_id, title, locator` |
| Rule5Attempt，:409–413 | `attempt, text_origin, result, untraceable_values, checked_at` |
| InfeasibilityReport，:421–427 | `summary, fail_counts, representative, alternatives`；fail_counts 為 `rule_1, rule_2, rule_3, rule_4`，representative 僅 `plan_id`，alternatives 每筆 `text, verified, auto_executed`，後兩者 const false。`representative.label, representative.basis` 依 SC-5 不輸出。 |
| §4.11 Evidence，:433–441 | `evidence_id, source, source_type, fetched_at, snapshot_at, built_at, version, coverage, simulated` |
| §4.12 RouteSummary，:449–461 | `route_id, route_source, snapshot_id, trip_type, distance_m, engine_time_s, road_names, freeway_check, leg_length_diff_pct, leg_length_diff_flag, turnaround_checkpoint_id, ridden_share_pct, route_evidence_id`；ridden_share_pct 依 SC-4 為 int 0–100 或 null。 |
| §4.13 RouteError，:490–493 | `code, message, actions, unresolved` |

§4.1 的 **BreakRequest** `place, direction, duration_s, source_text, origin` 是 SPEC-PLN 的中間資料，SPEC-CON §2 已明文排除，**不是漏掉的 PlanResult 欄位，也不記為已實作**。已撤回的 `unplaced_breaks` 依 SC-5 不輸出；SC-5 六項全部由 closed Schema 拒絕。§4.14 RouteSnapshot 在本檢查之外。不能把「結構有欄位」延伸成「producer 已正確填值」。

## 7. 本 reviewer 實際執行的 checks

所有執行均在本 worktree，以 PATH 上的 **`python`**；沒有用虛擬環境 executable 路徑啟動，沒有覆寫 `PYTEST_DEBUG_TEMPROOT`。環境 probe 斷言 `sys.executable` 與既有暫存目錄都位於本 worktree，結果皆 True。下面的 `python -` 是工具呼叫內的 stdin 記憶體程式，沒有建立 probe 檔。

| 指令／檢查 | 實際結果 |
| --- | --- |
| `python -m pytest -q` | exit 0；**8403 passed in 136.64s (0:02:16)**。 |
| `python -m pytest -q -rxX` | exit 0；**8403 passed in 129.41s (0:02:09)**；無 xfail／xpass／skip 摘要。 |
| `rg -n 'xfail\|pytest\.skip\|mark\.skip\|importorskip\|skipif\|unittest\.skip' tests/`（regex alternatives） | 無命中。較寬的 `rg -n 'xfail\|skip' tests/` 只命中一般 docstring／測試名稱的 skipped 字樣；不是 marker。另 AST 掃描全部 tests Python 檔的 skip／skipif／skipIf／skipUnless／xfail／importorskip 名稱，**0 markers**。 |
| PowerShell `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`，derived_segments、route_catalog、pace_table、eta_output **全部 OK**。 |
| `git ls-files -- 'data/*' '*.gpx' '*.GPX' '*.fit' '.env' '*/.env'` | **空**。只檢查追蹤檔名，沒有列出或開啟私有目錄／憑證。 |
| `python -`：FM-6 的 `git show HEAD:<path>` bytes，CRLF→LF 後 SHA-256，對照 freeze preparation §1.2 | **16／16 相同**；只讀追蹤中的程式 git blobs，沒有執行 experiments、沒有讀私人 freeze manifest。分析計畫／freeze 路徑的整個 BASE..HEAD diff 亦為空。 |
| `python -`：表／文字／測試 AST 與舊 snapshot 比較、六模組 import／I-O 掃描 | §3／§4.1 所述比較成立；既有 tables／DF／TX 不變，只多 TX_GUARD_FILE；六模組 static checks 通過。 |
| `python -`：SPEC-001 原表行範圍獨立抽欄位 | §6 的 19 組一般物件、Clarification／Citation／巢狀報告與 SC-3／SC-5 全部對上。 |
| `python -`：三個 validators、actual VAL producer／腐化探測 | **617 個 validator cases** 通過本 reviewer 的預期；其中 **350 個逐欄刪除**、**46 個物件位置額外鍵**、8 個具名整合腐化。正例含五種 result_kind、Clarification、TB-2 全部分類組合及 VAL 實際輸出。另有 **3 個循環輸入**均安全拒絕。 |
| 同上：fail closed／DD-CON-2 | 三個 validators 的 None／bool／數值／字串／list／dict／10**5000 等 malformed 輸入均非空訊息、不拋例外；刪缺／額外欄位不補預設、不改輸入；sentinel 不在回傳訊息、stdout／stderr。循環結構另以不需 deepcopy equality 的方式測試。 |
| `python -`：固定表缺鍵 | **15 個公開 mapping × 2 種缺鍵＝30 例**；訊息、args 及遞迴 cause／context 均不含合成 sentinel，仍明確拋錯。`FixedTable` 的 get 實作沒有先建立含鍵的 KeyError（`tables.py:37`）。 |
| `python -`：V-13 matrix、V-9 版本比較及時刻 oracle | **60** 組 stop matrix、**2009** 組舊版 `_privacy_problems` 等價與 helper NFKC 檢查、**100** 組 30 位小數 Fraction floor＋VAL recommend／CON V-12，全部一致。 |
| `python -`：三組額外 producer UNKNOWN | 缺 hours／tank／consumption 都如 §4.3；UNKNOWN 後非法補值被 V-8 拒絕。 |
| `python -`：E-7 六模組 scanner、固定文本人工核對 | 六模組均通過；原始固定文案逐字測試與完整 suite 同時通過；wording 的判斷不限於關鍵字清單，見 SCON-AC5。 |
| `python -`：重建 Issue bodies（Spec §6.0＋§6.1／§6.2＋commit 284e33b 引用行，UTF-8、無尾端換行） | #28：`abe8a999098fa9a5aadc1aa72dfb513a4b8ee5e6e626206e8595c9d9d32189ba`；#29：`cc7c08a634d04160e48f0902ee55b7f84a2fceb9fcffab4b971359911c09d9df`。兩者與 pack／Run 4 相同。 |

工具層修正如實記錄：最初 PowerShell `Get-Content` 未指定 UTF-8 的輸出為亂碼，改用 UTF-8 重讀後判斷；一次額外 wording probe 漏傳既有 checker 的 `allowed_text` 參數，得到 TypeError，在補上 SPEC_5_5 後重跑通過。這些不是產品測試失敗，也沒有把失敗呼叫記作 PASS evidence。

## 8. 高風險與既有 tracked items 的責任

| 類別 | integration-level 核對及限制 |
| --- | --- |
| **H-2** | 追蹤檔名 gate 為空；CON diff／fixtures 的座標字串來自 Issue／GD-3 的合成例子，route／checkpoint／日期／來源為測試構造。V-9 遞迴值掃描與 no-echo 經獨立探測；plan 沒有第三方請求、私有檔案 I/O、裁切或錨點代換的新路徑。未宣稱正則能偵測全部私人地址或任意位置的路徑；真實位置與傳輸隱私仍 NOT VERIFIED。 |
| **H-3** | Evidence source_type／simulated／時間、snapshot mode 的相容性有正反例及 consumer 輸出測試。當次兩輪 pytest 有 subject 與實際輸出；E-7 成立；worklog 的過時時間精度主張已在 correction 明確更正。沒有開啟 holdout，沒有把合成 probes、mutation 自述、C3／Spike 或此次 audit 寫成 E1 Lite／E2 或產品表現。 |
| **H-4** | 缺欄位明確拒絕；UNKNOWN guidance、Evidence reference、狀態與排序、UNKNOWN 後 null、ETA null margin、rule5 explanation、route fail／無法驗證的結構均有測試。實際 VAL 缺來源／缺 Profile 輸出保持 UNKNOWN。API 逾時的真實處理、Planner 不可改寫與 rule5 失敗的 UI 隱藏鏈、來源訊號取得仍由後續 Spec 驗證，不能由 CON 的結構拒絕冒充產品完成。 |

下表是 **既有項目的承接**；owner 與 required authority 明列，不另創當前 work item 或放寬 AC。

| 項目 | Disposition／現況 | Owner | Required authority |
| --- | --- | --- | --- |
| #28 C-1／C-2 | TB-3 可有目前 TB-2 尚不可達的 (3,NO_SOURCE) 指引；5.5 全部文字按原表收錄。既有契約內，無本次修正。 | 後續 W-CON-WX／文字契約由 DA | DA（若改版） |
| #28 C-3 | DF-7 拒絕 datetime，VAL 的 plan_date 先處理為 date；目前沒有承諾接受 datetime 的缺口。若以後需要，須決定取原日或 +08:00 的日。 | DA；下游提出需求 | DA |
| #28 C-4 | DF-3～6 的負數／負零遵循 half-up；只有 DF-2 明文拒負數。VAL 消費者有其判定／顯示責任；不自行新增數值域。 | DA；G-APP／G-DOC 知悉 | DA（若改政策） |
| #28 C-5、#29 C-7、TI-PLN-DOC-1 | G-DOC 改已接受文字／欄位前先處理 Spec 版本與常數／Schema／測試同步，不能為了通過而放寬來源比對。 | Orchestrator 轉交；DA（G-DOC） | DA derivation；若變更 OC-1 語義則 acceptor |
| #29 C-1／C-8、R1-29-01～03 | CL-CON-1 及精度／型別／malformed correction 已有 R2 closure；本次未見整合回歸。 | Orchestrator 保存原始 closure | 既有 Reviewer／DA records；無新授權需求 |
| #29 C-2／C-4、CL-CON-2／CL-PLN-1 | 共用 helpers 已完成；GD-5、UN-2a、LM-6 的 producer 接線尚未完成。 | Orchestrator；PLN-1／2／5 Executor | 既有 SPEC-PLN derivation；介面變更 DA |
| #29 C-3、CL-PLN-2 | PreparationFailed 與 evaluation_failed 第 0 輪由 PLN producer 實作。 | PLN-3／6 Executor；Orchestrator 轉交 | 既有 DA clarification |
| #29 C-5 | 附加一致性檢查已由 issue29 QDA §2.3 確認在契約內；無修正。 | DA | 既有 DA decision |
| #29 C-6／R-29-PLN6-2 | representative、fail_counts、每輪統計、route-error 文案、route.trip_type、RS／SN hex、FuelPlan 首尾等 **producer invariants 未被 CON V-* 驗證**；不能記為本次已涵蓋。 | PLN-6 Executor；SPEC-PLN SIA；Orchestrator 轉交 | 既有 DA requirement；變更須 DA |
| #29 C-9、QDA-29-03 第 4 點 | 一行 exact-set 同步已由 DA 接受；目前沒有後續 texts delta。將來只可加新名稱，並在該票逐字驗新常數。 | 後續 Ticket Executor；Orchestrator 轉交 | DA 授權新增常數；既有 clarification |
| R-29-PLN1-1／PLN2-1 | GD-5 輸入擋檔名／路徑；UN-2a 引文本身三個 helpers 均不得成立。NOT VERIFIED。 | PLN-1／2 Executor；Orchestrator | 既有 SPEC-PLN／DA decision；真實 API acceptor |
| R-29-PLN3-1／PLN4-1 | PreparationFailed／評估失敗、候選計數及 stop_reason 的正式 producer 接線。NOT VERIFIED。 | PLN-3／4 Executor；Orchestrator | 既有 SPEC-PLN／DA decision |
| R-29-PLN5-1／PLN6-1／PLN6-2 | LM-6 共用檢查、Outcome、PreparationFailed 整合及上述 C-6 invariants。NOT VERIFIED。 | PLN-5／6 Executor；SPEC-PLN SIA；Orchestrator | DA；真實 API／資料 acceptor |
| TI-RTE-CON-1／C-26-3 | SC-4 已承接；整數或 null、無 n／N；本次型別 probe 與既有 suite 通過。 | CON-2 已實作；DA 後續維護 | 既有 DA derivation |
| TI-C13-2／C-13-7、TI-FRZ-1 | contracts 樣式收緊 **未處理**；三份 Spec 本次均不觸及 FM-6。不得把 package 新 Schema 等同修改 frozen contracts。 | DA（後續 G-CON） | DA；若需動 FM-6／凍結則 acceptor |
| issue32 QDA 的 TX-EXPL／TX-CPLABEL、CL-PLN-3／4 | CON 文本不改、不重開 CON-1；正式選文／標籤由 PLN-6 接線。INV-T 只有 DA 論證及有限測試，非窮舉。 | PLN-6 Executor／SPEC-PLN SIA；DA | 既有 escalated DA decision |
| TI-VAL-RSV-1／TI-VAL-U4、L1～L9 | 尊重 SPEC-VAL phase acceptance §4／§6 的 tracked 處置及 trigger；不是 CON 的新 finding，未自行修 producer 或收緊名稱。 | DA；Orchestrator 在 PLN 派工轉交 | DA derivation；相關真實資料／單獨提前執行依 acceptor boundary |

## 9. NOT VERIFIED／NOT RUN 與不覆蓋聲明

| ID／繼承來源 | 原因、當前狀態 | Owner／required authority |
| --- | --- | --- |
| **NV-SCON-01**（本次） | 事件 46 尚未包含本次完整 runtime／存取／hash 核對。正式採用本 record 前須補齊；不得用 reviewer 自述或舊 thread 證據代替。 | **dispatcher／Orchestrator**（Bindings §3.3／§3.6）；若不符合 mapping 按既有 repair／replacement，不自行採用。 |
| NV-28-BIND、NV-R2-28-BIND、NV-29-01、NV-R2-29-01 | 原來缺少的 Ticket binding 採用 evidence 已分別在 Run 4 事件 5／7／11／14 補記；本次只核對追蹤中的紀錄一致，**未親自取閱外部 rollout**。不能因此宣稱 NV-SCON-01 已完成。 | 歷次核對 **dispatcher／Orchestrator**；採用權限依 Bindings。 |
| NV-28-MUT、NV-R2-28-MUT、NV-29-04、NV-R2-29-03 | #28 的 28＋10、#29 的 44＋67 mutation 原始暫時腳本／logs 不在本 worktree；**未重作、不採用為本次獨立執行結果**。當前 evidence 由自己的 suite／probes 建立；非新增 gate。 | **Executor** 提供 self-verification 原始 evidence；如需採用由 **Orchestrator** 回收，不能要求 reviewer 越界。 |
| NV-29-03、NV-R2-29-04 | 本次由完整契約重建的 body hashes 已吻合 pack 與 Run 4；**GitHub 目前遠端內容／原始 remote bytes 未獨立取得**，沒有因 hash 重建就宣稱查過遠端。 | **dispatcher／Orchestrator**；如需 remote byte artifact 須合法提供；本次禁止網路。 |
| NV-28-REAL、NV-R2-28-REAL、NV-29-02、NV-R2-29-02 | 私有 GPX、holdout、真實騎乘／位置、個人配速效果、私人凍結內容 **NOT VERIFIED**。沒有逐路徑授權，不取得；正式 E1 Lite／E2 **NOT RUN**。只核對程式 fingerprint，不冒充資料凍結事實或實驗結果。 | **acceptor**（RB-7、正式實驗指示）。 |
| NR-28-LIVE、NR-R2-28-LIVE、NV-29-05、NV-R2-29-05 | 真實來源、LLM transport、PLN producer、UI、產品整合 **NOT VERIFIED／NOT RUN**。本次增加的 CON↔VAL 合成探測只覆蓋 §4.3，不解除這些項目。 | **DA／後續 Ticket Executor**；真實資料／API／費用仍為 **acceptor**（RB-3／4／7）。 |
| **W-CON-WX／W-VAL-R3** | WeatherSegment、預報時段、鄉鎮、R3_AREA_UNMAPPED、EV-AREA 仍 **BLOCKED／NOT VERIFIED**；沒有真實氣象署回應與界線資料，SC-3 暫時空清單不是已實作天氣。 | **acceptor**（授權碼、C3 指示）；之後 **DA** 關閉 SB-3／4 並 derive 改版。 |
| SPEC-CON §8.2 的其餘項目 | 規則實際判定由 VAL 等 Spec；結果產生／組裝屬 PLN；E2 llm_declared 產品流程、正式介面、contracts 收緊與 DESIGN／SPEC-001 文字同步不由本 SIA 宣告涵蓋。已 phase-accepted 的 VAL 也不等於完成這些後續整合。 | **DA**（對應 derivation）；**acceptor** 保留資料、API、正式執行、UI Review 等權限。 |

本 record 結論限於 SPEC-CON 分配的結構／固定內容與現在 consumers 的合成整合，沒有宣告 SPEC-CON 的 DA phase acceptance、run completion、OC-1 completion、release authorization 或任何真實騎乘成效。後續步驟是 dispatcher 完成事件 46 的採用核對，再依治理派 DA phase acceptance。

交付前核對受審 HEAD、tracked files 與 index 不變；唯一新增交付檔為本 record。沒有 stage、commit、push、API 或其他對外動作。

Verdict: PASS
