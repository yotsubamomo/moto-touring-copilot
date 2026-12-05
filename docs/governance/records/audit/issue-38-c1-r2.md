# Issue #38（SPEC-PLN PLN-6）— R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.6、§7、§8，含 §4.10、§5、§9.2、§12 的 Run 4 boundary）→ Issue #38；包含 R1 record 標頭與 §5 所列全部 follow-ups／carried items，以及 `decision-20261121-issue38-qda.md` 全文的 CL-PLN-23、R-38-1～R-38-4 |
| Issue identity | 採用 dispatch pack 的 verbatim body；UTF-8 SHA-256 `1997a5c900774d07b116a5bd573d550223b945ba2160f52b5bb4ec0e13a12d13`，與 run record §4 一致；沒有查詢 GitHub |
| Subject | 專用 worktree `C:\Users\yotsu\AppData\Local\Temp\cx38r2`；detached HEAD `ae780cdf54342ddc8e763ccce63ddd2c2f499504` |
| BASE | `71a99183143aec442033eecbb4ec6d3a5c8d4bb5`（R1 subject） |
| Correction | `29464ea`；worklog commit `ae780cd`。其間 `c5e08dd`、`26b90e9`、`51a2f5c`、`c7abf11` 是 Orchestrator／DA records |
| Audit kind | **R2 closure review，cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex） |
| 日期／風險 | 2026-11-21；H-4、H-2、H-3 |

## 1. Independence 與 model evidence

| Property | 本次的滿足方式、證據與限制 |
| --- | --- |
| Independent context | Fresh Codex thread，沒有繼承 Executor 對話；最先從磁碟完整閱讀 R1 record 與整份 #38 DA record。初次 PowerShell 解碼不正確後，以 UTF-8 重新完整讀取。自行判斷 worklog 主張、讀 diff／原始程式並執行測試與 probes；沒有委派 subagent |
| Verifiable binding | 依 Bindings m3 §3.3 O-6，由 **dispatcher／Orchestrator** 核對本次全部 rollout `(model, effort, sandbox)`、存取紀錄及 record 原樣保存，證據引用點為 `docs/governance/records/run/run-20261120-oc1-run4.md` **§6「#38 R2 dispatch／return（fresh，cycle 1，subject ae780cd）」事件**。本 HEAD 的 §6 只到事件 **101**（第 210 行，DA 裁決），尚無這次 R2 事件，因此不能提供不存在的事件號或把 R1 事件 99／100 當成本次證據；見 NV-R2-38-BIND。Qualification 已通過不取代當次核對 |
| Autonomous access | 自行在此 worktree 查閱契約、原始檔、git diff／歷史並執行完整測試、AST、isolated imports 及自選 sentinel probes；不限於 Executor 選取的 evidence。沒有讀取 worktree 外路徑、私有資料或憑證，沒有網路／API／GitHub 呼叫 |
| Self-written record | 本 record 由 reviewer 自行新增；沒有修改任何其他 tracked 檔案、stage 或 commit。Dispatcher 須核對只有此檔新增並原樣複製、核對 SHA-256；本 record 不替 dispatcher 自我認證 |

| Assignment | 實際 model 的 evidence |
| --- | --- |
| Executor | Run record §6 **事件 97／98**：`gov-executor`，agentId `ac7d03189e61f4a52`；dispatcher 核對原實作全程為 `claude-opus-5-5`／`high`，239 則。Correction worklog §14 自述同一 agent，並列 454 筆 model、452 筆 effort；本 HEAD 尚無 correction return 的 dispatcher 全程核對，不能將自述提升為 binding 證據 |
| Primary | 本次為 **Codex**。Bindings qualification／前次事件的 `gpt-6.1-sol`／`high` 不是本次實測值；本次確切 model ID、effort、sandbox 與 turn 數由上述 R2 dispatch／return 事件的 rollout 核對證實，reviewer 沒有到 worktree 外取得 rollout |
| Diversity | **no model diversity claim**。Planner 的 `claude-sonnet-5-5` 設定不等於 Executor 或 reviewer model |

Binding 與作者／原樣轉錄的最終核對仍是 dispatcher 採用 gate；本次不虛構已完成的觀測。

## 2. 範圍、方法與實際檢查

這是 R1 blocking findings 的 closure、修正回歸與修正直接暴露缺陷的審查，沒有重開 PLN-1～PLN-5 的完整 audit。已讀 root `CLAUDE.md`、reviewer definition、Bindings 的授權與 assurance 條款、治理 §2.3、§3.8、§4.2～§4.7、impl-default v2 §6～§7、orch-default v2.2 §6～§7；以 OC-1、SPEC-PLN 適用條款、SPEC-CON DD-CON-2、SPEC-VAL 被引用的狀態／規則 5 條款、SPEC-001 S／D 條目及 resolution §2.6 核對。另查閱指定 decision records 中 PLN-6 follow-ups、Run 4 events 97～101、freeze-preparation §1.2、高風險類別 §5、#37 Alternate 的 OBS-ALT-1～3，以及修正後兩模組、#38 tests／worklog。R1／#38 DA 是完整重讀，其餘以本次適用條款查閱，不主張重做整份 Spec 的審查。

### 2.1 Commands 與結果

| ID | 實際指令／方法 | 結果 |
| --- | --- | --- |
| CK-1 | `git status --short`、`git rev-parse HEAD`、`git rev-parse 71a9918`、`git log --oneline -9` | 起始乾淨；BASE／HEAD 與 pack 一致；歷史符合上列 commits |
| CK-2 | `git diff --stat 71a9918..HEAD`、`git diff --name-status 71a9918..ae780cd`、`git diff --numstat 71a9918..HEAD -- src tests`、`git diff 71a9918..HEAD -- src tests`（另分模組閱讀 diff） | 全 delta 8 檔、1016 insertions／106 deletions，含治理 records。**src／tests 恰好三檔**，如下；沒有其他模組或既有測試變更 |
| CK-3 | `git diff --check 71a9918..HEAD`；`git diff --exit-code HEAD -- src tests` | 均 exit 0、無輸出；審查沒有改程式／測試 |
| CK-4 | **`python -m pytest -q`** | exit 0：**`10124 passed in 380.43s (0:06:20)`** |
| CK-5 | **`python -m pytest -q -rxX`** | exit 0：**`10124 passed in 368.74s (0:06:08)`**；沒有 xfail／xpass／skip 摘要 |
| CK-6 | `rg -n 'xfail\|skipif\|pytest\.skip\|mark\.skip\|expectedFailure\|skipUnless\|skipIf' tests/`；`python -` AST 掃描 tests 的 decorators／pytest、unittest calls | rg 無命中（exit 1 表示沒有匹配），AST `[]`。初次寬鬆 AST 把 #37 測試的普通變數 `skip` 算進來，查源碼確認只是 docstring 排除集合，收斂到 calls／decorators 後無 marker |
| CK-7 | `python -`：從 freeze-preparation §1.2 擷取 16 個 FM-6 `.py`，執行 `git diff --name-only 71a9918..HEAD -- <16 paths> experiments/e1_lite/ANALYSIS_PLAN.md`；另對 contracts／ingest／pace／e1_lite 路徑作 diff | 路徑數 16；兩種 diff 均空。沒有執行 experiments 腳本或重跑 freeze |
| CK-8 | `python -I -c <將本 worktree 的 src 放進 sys.path；import；檢查 sys.modules>`，分別匯入 `moto_copilot.planner`、`.assemble`、`.run` | 三次 exit 0，`isolated=1`、`bad=[]`；沒有 `anthropic` 或 `moto_copilot.planner.llm*`。套件既有 AST／I/O isolation tests 也在 full suite 通過 |
| CK-9 | `python -`：比較 BASE／HEAD 的 #38 test AST，並核對 `git diff 71a9918..HEAD -- tests` | 無刪除的函式或測例；新增 10 個 test functions（parameterization 後總 suite 增 14）。唯一改寫的既有函式為 `test_r34_pln6_1_run_is_the_entry_point_with_every_outcome_type`，詳 §4 |
| CK-10 | `python -`：`Path(sys.executable).is_relative_to(Path.cwd())`；兩模組 SHA-256 | interpreter 在此 worktree：`True`；只用 PATH 上的 `python`，沒有更換 interpreter 或覆寫 `PYTEST_DEBUG_TEMPROOT`。兩個 hash 與 worklog §14.5 相符，見下文 |
| CK-11 | `python -` 記憶體 probes，詳 §2.2／§3 | 自行執行 R1 PB-3、所有新公開 callable 的 unknown keywords、兩入口工具／外來例外／設定／program error／V-ID／CL-PLN-23／H-4／H-2 probes；發現 §3 的 blocking 殘餘缺口 |
| CK-12 | 寫入 record 後 `git status --short`、`git diff --check`，再核對 audit 的 UTF-8 內容與末行 | 唯一新增檔是本 record；無其他 tracked 修改；diff check exit 0。兩輪 full pytest 都已完成，不留待執行檢查 |

src／tests correction delta：

| 檔案 | 新增／刪除 |
| --- | --- |
| `src/moto_copilot/planner/assemble.py` | 150／54 |
| `src/moto_copilot/planner/run.py` | 93／51 |
| `tests/test_integration_pln.py` | 183／1 |

因此沒有修改 FM-6、分析計畫、`planner/__init__.py`、`planner/types.py`、`planner/llm/*`、其他 PLN-1～PLN-5 模組、其他既有 test 或 `tests/conftest.py`。治理檔案差異來自已識別的 Orchestrator／DA commits，不算成 Executor 的越界修改。

SHA-256：`assemble.py`＝`a165c621f7d84b81687fb92fe7c87e037101ddbf9fe478f9ca72e8c017a7fe4a`；`run.py`＝`ffbce7019e9d50875d82340e6ea03cd41235fdfc73648d6aa9f3a8d1aa4379f7`。

### 2.2 Independent probes

整合 probes 以 PowerShell here-string pipe 給 `python -`，先將 `socket.socket.connect`／`socket.create_connection` 改成拒絕函式，再 `sys.path[:0]=['src','tests']` 匯入純合成 helpers。GPX 僅為 `eng.gpx(rte.OUT + rte.GPX_BACK)` 產生的記憶體 bytes；自製 probes 使用 `GpxResolver` 或追問前即停下的 resolver，不建立路線快照檔案。沒有建立真實 client、授權或額外 probe 檔。

| Probe | 實際檢查與結果 |
| --- | --- |
| PB-3 replay | 從 R1 §3.1 擷取原 Python script，僅將預期缺陷的 `True` 改成修正應有的 `False`。六行全部是 **`echo=False chain=False`**：keyword TypeError、pace built_at ValueError、PlanContext binding TypeError、FormBlocked constructor TypeError、Outcome setter AttributeError、Template setter AttributeError |
| PB-R2-API | 依兩模組 `__all__` 與 callable 的 `__module__` 列舉：**22 個本票自行定義的公開 callable**（assemble 14、run 8），每個在 pending caller exception 內傳入 sentinel unknown keyword，檢查 `str`、`repr(args)`、cause／context、`traceback.format_exception`。21 個全部乾淨；**PlanResultInvalid 失敗**。另探測 run 轉匯出的類別，見 §6 |
| PB-R2-TIME | 新 sentinel `R2_SYNTH_24.9876, 120.4321 /synthetic/new.gpx` 放進 pace `built_at`，分別經真正 `start_plan` 與追問後 `continue_plan`：兩者 ValueError，五種觀測面均乾淨，各只有一次 UNDERSTAND |
| PB-R2-TOOLS | 兩入口（continue 的前置追問由 trip_type=None 產生）：resolver 拋 foreign RuntimeError／回 malformed dict → route_error；rule3 拋 RuntimeError／回 malformed dict → evaluation_failed；pace `n_trips` 放 sentinel → 固定 ValueError；建構後的 dusk evidence source 被改成 sentinel → AS-7 PlanResultInvalid。所有結果通過真正 `validate_plan_response`、結果無座標／sentinel；所有例外五種觀測面乾淨 |
| PB-R2-TRANSPORT | Foreign RuntimeError：UNDERSTAND → PlannerUnavailable，EXPLAIN → plan／not_generated，低出發油量的 REPLAN → infeasible／no_valid_change。均在 caller exception pending 時執行；沒有外來訊息進結果。已送出的每份 payload 通過真正 `serialized_problem`／`outgoing_problem`，並檢查 RN-3 |
| PB-R2-CONFIG | 真實 vocabulary／Profile 名稱衝突、CL-PLN-16 缺 EV-ROAD、TL-5 Snapshot Mode 混 live evidence：均為 ValueError、無回顯／無 chain／預設 traceback 無 sentinel，**各 0 transport calls**。另在記憶體以 mock.patch 令 check_vocabulary_for_profile／check_tool_evidence 拋 foreign ValueError，仍同類別、固定訊息及 0 calls |
| PB-R2-PROGRAM | 在建立追問後，mock.patch 令 apply_answers／plan_rounds 拋 sentinel ValueError：仍 ValueError，固定訊息分別含 CQ-8／CL-PLN-18，五種觀測面乾淨，沒有轉成 Outcome。原本合法 UNDERSTAND 是唯一 transport call |
| PB-R2-V | EXPLAIN 的 `/synthetic/new.gpx` 經兩入口觸發 AS-7：均保持 **type(error) is PlanResultInvalid**、`violation_ids == ('V-9',)`；無原文／chain／預設 traceback echo。不是把不合格結果部分回傳 |
| PB-R2-CL23 | start 的型別是 run.Clarification，非 types.Clarification；pending 為 PendingRun；request 改清單不影響下次讀取的新複本；同一 pending 經 continue 成功 plan、不重呼 UNDERSTAND。直接 interpret 得到 PLN-2 Clarification／PendingPlan；continue 對 PendingPlan、types.Clarification、None 均給相同固定 TypeError，五種觀測面乾淨；apply_answers 拒絕 PendingRun。readonly setters 安全，exports 完整。另以 `REVIEWQUESTIONTEXT` 實際出現在 question／free_text 的情境確認 repr 不含它 |
| PB-R2-H4 | 與 baseline 比較，EXPLAIN 依序寫 FEASIBLE、INFEASIBLE、CONDITIONAL、route_error、output_validation_error，全部 candidates／rule_results、result_kind、推薦、各輪、路線、evaluation、採用條件不變。`987653 minutes`、`23:58` 被 rejected，結構仍不變；每次 2 calls。直接給 gate 不合格模板：passed=False、explanation=None、一筆 log、0 EXPLAIN |
| PB-R2-H2 | 新座標對、路徑、GPX 檔名放 free_text：FormBlocked、0 calls。高精度出發油量 12.987653：PlannerUnavailable／privacy_block、0 calls。上述各整合結果均以 helpers 再檢查座標／禁止鍵；不以此宣稱涵蓋所有私有資料寫法 |
| PB-R2-C18／19 | default missing-attribute read 仍回顯名稱且有 caller context（既定 OBS-ALT-2）；PlanContext frozen `now` 賦值為 AttributeError、unknown field 賦值為 TypeError，兩者固定訊息、無 chain。詳 §5 |

Probe 開發有兩個配置錯誤後已修正重跑：不合格 dusk evidence 在 DuskInput 建構時就被拒絕，改測合法建構後 dict 被修改的出口；`gpx_form` helper 已固定 free_text，初次重複提供導致 helper TypeError，改用 `form` 直接建構。這兩次沒有當成產品 finding，也沒有把未執行到的後續斷言記為通過。

## 3. Blocking finding 與 R1 closure 狀態

### R2-38-01 — PlanResultInvalid constructor 遺漏固定訊息／無 chain 邊界

- **Severity：High；blocking。Owner：#38 Executor；Orchestrator 依治理 §4.4 派 Alternate Review。**
- **關聯：R1-38-01、R1-38-02 的殘餘同根因缺口。** 原始六個例子已修好，但不能將兩項 finding 整體標為 RESOLVED。
- **契約：** DD-CON-2；本次明定的每個公開 function／constructor 的 unknown-keyword、message／args／cause／context／預設 formatted traceback 檢查；R1 §3 要求新公開 class constructor（含參數綁定）納入邊界，保留錯誤分類及 PlanResultInvalid V-IDs。
- **程式證據：** `assemble.py:142`–`:150` 的 `PlanResultInvalid` 未受 `_guarded` 或等效 wrapper 保護。`:150` 的 fixed 標記僅在成功建構時設定；它不保護 constructor 自己的 argument binding 或 iterable 操作。新邊界在 `assemble.py:200`／`:212`，Template／Rule5Gate 已套用，但此 class 沒有。它在 `assemble.__all__` 與 `run.py:138` 的 `__all__` 都公開。
- **獨立結果：** 在 caller 正處理 sentinel RuntimeError 時，`PlanResultInvalid(**{S: None})` 拋出 TypeError，訊息是 `PlanResultInvalid.__init__() got an unexpected keyword argument '<S>'`。**str_echo=True、args_echo=True、cause_none=True、context_none=False、trace_echo=True**。另外，constructor 缺參數／多參數仍留 caller context；輸入 iterable 拋 sentinel ValueError 時原錯誤及 chain 原樣外出。
- **測試缺口：** `tests/test_integration_pln.py:1779` 的 19 個 constructor／setter cases 沒有這個 class；測 V-9 的案例只覆蓋它成功建構後經 start／continue 拋出的路徑，所以 full pytest 通過並不否定此重現。
- **Required fix：** 在本票允許的兩模組／本票測試內，讓 PlanResultInvalid constructor 的參數綁定及建構失敗同樣經固定訊息、無原 chain 的邊界；維持正常 AS-7 出口的 PlanResultInvalid 類別與 V-IDs，不把 program error 轉成 Outcome。加入 pending caller exception 中直接呼叫此公開 constructor 的 unknown-keyword／arity regression，核對五種觀測面；保留正常 V-ID 經兩入口的案例。不要求修改前票模組或擴大到 OBS-ALT-1～3。
- **影響界限：** 全部使用合成 sentinel；沒有聲稱真實私有資料已外洩。

可直接重跑的最小 script（PowerShell here-string pipe 給 `python -`）：

```python
import sys, traceback
sys.path.insert(0, 'src')
from moto_copilot.planner.assemble import PlanResultInvalid
S = 'R2_SYNTH_24.9876, 120.4321 /synthetic/new.gpx'
try:
    raise RuntimeError(S)
except RuntimeError:
    try:
        PlanResultInvalid(**{S: None})
    except TypeError as error:
        print('str_echo=', S in str(error),
              'args_echo=', S in repr(error.args),
              'cause_none=', error.__cause__ is None,
              'context_none=', error.__context__ is None,
              'trace_echo=', S in ''.join(traceback.format_exception(error)))
```

實際輸出（exit 0，這是缺陷重現，不是通過 invariant）：

```text
str_echo= True args_echo= True cause_none= True context_none= False trace_echo= True
```

| R1 finding | Closure 判定 |
| --- | --- |
| R1-38-01（High） | **PARTIALLY RESOLVED，NOT CLOSED**。start_plan unknown keyword、malformed built_at 與其他受包裝出口已修好；上述本票公開 exception constructor 仍回顯輸入 |
| R1-38-02（Medium） | **PARTIALLY RESOLVED，NOT CLOSED**。原 PlanContext／FormBlocked／Outcome／Template 案例均清 chain；上述新公開 class constructor 仍保留 caller context |

這不是 C-18 所述的 default missing-attribute read，也不是非 Exception 或 opt-in locals capture；constructor argument binding 正是 R1 指定的 callable 邊界。

## 4. DA deltas 與回歸核對

| 要求 | 結果／證據 |
| --- | --- |
| R-38-1 | **符合**。`run.py:247` 定義自己的唯讀 Clarification，request 建構時檢查、每次讀取 deepcopy；pending 嚴格只接受 PendingRun；repr 只有題數。Outcome／OUTCOME_TYPES／__all__ 及 start 的辨認／回傳改用它，模組說明完整寫明 CL-PLN-23。PB-R2-CL23 及新增 (i)～(vi) 測試通過 |
| R-38-2 | **符合**。`run.py:599` 起的 continue 拒絕非 PendingRun；固定 TypeError，pending caller exception 下仍無 chain，PB-R2-CL23 已實測 |
| R-38-3 | **符合**。新增 tests `test_r38_3_i_ii_*`、`test_r38_3_iii_*`、`test_r38_3_iv_*`、`test_r38_3_v_*` 與 export assertion，含直接從 interpret 取得的 pending、成功 round trip、copy／readonly／repr。唯一改寫的既有 assertion 在 `:1579`，由 `RUN.Clarification is planner_types.Clarification` 改為 `is not`，依據就是 CL-PLN-23／R-38-3；`:1580` 新增 exports 檢查。原測例沒有刪除或放寬其他期待 |
| R-38-4 | **符合**。worklog §14.3 明確將 C-1、C-2、C-3、C-14 記為 DA 已確認，C-7 引用 QDA-38-01／CL-PLN-23，TI-PLN-UX-1 tracked、owner DA（G-APP／G-DOC）。保留原紀錄但明寫追加節優先，沒有把舊主張當作目前裁決 |

以下為修正回歸核對，不宣告 Spec Integration Audit 或 AB 整體通過：

| 契約 | 修正後 evidence／判定 |
| --- | --- |
| AC(1) | 原 `test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan` 通過：真正 PLN-1～PLN-5／routes／Validator 接線、回程 waypoint 休息與 ETA、涵蓋度、CONDITIONAL、三筆 rule5_log 都保留。型別改為 run.Clarification 合乎 DA |
| AC(2) | 原成功 replan、兩次後 infeasible、evaluation_failed、六個 route_error／兩種 not-round-trip、S15、全部非 PlanResult Outcomes、output_validation_error tests 都保留且通過；沒有新增 Outcome 語義 |
| AC(3) | S2、S12、S20、D13、D14 原整合 tests 通過；gate／最後一輪安排／涵蓋與里程來源沒有因 wrapper 或 Clarification 改變 |
| AC(4)、H-4 | 原 `test_ac4_h4_*`、PB-R2-H4：文字不改狀態／規則／數值；壞模板停止且無 EXPLAIN；final-check failure 的原測例仍通過。不將 UNKNOWN、評估失敗或拒絕當 PASS |
| AC(5)、H-2 | 原 autouse fixture 對每份 ScriptedTransport input 執行真正 LM-6，結果 helpers 執行 E-8／no-coordinates；PB-R2-TOOLS／H2／V 再驗證。**正常結果與外送通過，公開 constructor 錯誤出口仍有 §3 缺口** |
| AC(6)、RN-3 | 原恰好四次 transport 的測例通過；fixture 對每個 transport 檢查 ≤4，UNDERSTAND≤1／REPLAN≤2／EXPLAIN≤1。自製案例最多兩次，continue 不重呼 UNDERSTAND |
| AC(7)、E-4／E-9 | Network refusal／fake Anthropic counter 證明測例、兩模組 AST／isolated imports 通過。沒有建立 SpendAuthorization／真實 Anthropic client，不觸及 live transport |
| R-29-PLN6-1／2 | PreparationFailed 與首候選失敗、producer invariants、代表性候選與 fail_counts／fuel endpoints tests 通過；沒有改寫來源邏輯 |
| R-30-PLN6-1 | DF-1 仍取 departure_time；representative_failure 與禁止 rank_key 的 tests 通過 |
| R-32-PLN6-1～5 | 固定 TX-EXPL＋DF、masks 來源、untraceable_values 隔離、站名標籤、數字道路／不可用道路、final_output gate tests 全部保留且通過；沒有放寬 checker |
| R-34-PLN6-1／2 | run exports 完整；vocabulary／Profile 設定錯誤仍 ValueError、0 calls，PB-R2-CONFIG／PROGRAM 獨立確認。planner/__init__.py 未動 |
| R-35-PLN6-1～4 | EV-4 優先、AR-2 guarded_eta／earliest_departure、EV-ROAD 前檢查、不得直接 import pace、兩種缺油量 Profile UNKNOWN tests 通過；configuration ValueError 不轉 Outcome |
| R-36-PLN6-1 | round0 仍只來自 arrange_round0；CL-PLN-18 拒絕仍為 program ValueError，原測例及 PB-R2-PROGRAM 均通過 |
| R-37-PLN6-1 | 注入 Planner、無授權建構；三種 privacy_block 對應、RN-3／LM-6、foreign transport failures 通過 |
| 其他 carried items | R1 §5 列的 #33 §13、#34 NC-34-3、#35 C-2／C-6／C-9、#36 C-8／C-9、#37 C-5／C-9／C-12／C-20／OBS-ALT-1～5 沿原接線與既有 tests，未見此 correction 的回歸；外來錯誤用 builtin 父類別的 HOW 沿 #37 C-20，不保證原自訂子類別。§3／§6 的出口觀察另行明列，不以 full suite 掩蓋 |
| H-3、E-7 | 固定產品文字／TX constants 未改；S14、模板與 simulated evidence 原測例通過。新文件將 scripted execution 限定為程式行為，不稱為真實 LLM／AB-1／AB-9／E2 結果；沒有新增 P90、官方警特報、Google Maps 準確度、已驗證折返或「檔案只留本機」宣稱 |

## 5. Executor 新 concerns

| Concern | 獨立判定、disposition／owner |
| --- | --- |
| C-17（原因不可見） | **在契約內**。R1 要求不回顯／不留 chain，沒有要求公開原始診斷；目前固定訊息仍指明 ISO 8601／CL-PLN-13／CQ-8／CL-PLN-18 等步驟，program／configuration 仍拋錯。保留此 HOW；G-APP／SIA 知悉。沒有要求建立可能保存原文的 log |
| C-18（OBS-ALT-1～3） | **在既定契約邊界內**。#37 Alternate 的 OBS-ALT-2 與 R1-38-02 明確排除 default object-level operation，PB-R2-C18 重現 missing-attribute name／context 屬此類；非 Exception 的 BaseException、opt-in capture_locals 也沿原界限。保留；G-APP 不開 locals capture，SIA 知悉。只有想擴大這些邊界時才交 DA，並不將它們當作本次新 blocking finding；它們不涵蓋 §3 的 constructor 漏包裝 |
| C-19（兩種 builtin 類別） | **在契約內**。PB-R2-C19 確認 frozen field 是 AttributeError、unknown name 是 TypeError，兩者均固定／無 chain；契約未要求這兩種錯誤必須同一類別，#37 C-20 已接受保留 builtin 父類別。保留；SIA 知悉 |

這三項不需要新的 DA 裁決才能判定其目前行為，沒有從 concerns 增加 Must 或新 gate。

## 6. 既有轉匯出 constructor 的 routing signal

**QDA-R2-38-01（routing signal，非本次新增 implementation blocking finding）。** 為完成「每個公開 constructor」的 probes，另測 run.__all__ 轉匯出的類別：`BreakBlocked`（`types.py:950`）、`RefuelUnsupported`（`:936`）、`PreparationFailed`（`evaluate.py:195`）直接以 sentinel unknown keyword 建構，在 caller exception pending 時也得到 `echo=True chain=True trace_echo=True`。這三個類別及其在 BASE 的轉匯出已存在；`git diff 71a9918..HEAD -- planner/types.py planner/evaluate.py`（實際指令使用完整 src 路徑）為空。它們不是這次新 Clarification 或新增 wrapper 造成的回歸，R1 required fix 指向的是「本票新公開 class」，因此本次不重開已結案前票、不把觀察擴成第二次全面 audit。

需要 DA 回答的精確問題：**「RN-1／R-34-PLN6-1 要求 run 轉匯出既有 Outcome 類別時，DD-CON-2 的 constructor 呼叫邊界是否也由 run 承擔？若是，在不得修改 types.py／evaluate.py 且目前 tests 保持 class identity 的條件下，應由哪個 work item 承接；若本票只負責自行定義的類別，請明確記錄轉匯出 constructor 的範圍。」** Required authority＝**Design Authority**；owner＝**Orchestrator** routing，SIA 知悉。這個問題不影響 §3 的判定：PlanResultInvalid 是 #38 自行定義、修改並公開的 class，不存在相同的前票 scope 疑義。

沒有其他新增 non-blocking implementation finding 需要延長 cycle；上述 routing signal 不是 finding verdict，也不自行決定替代設計。

## 7. NOT VERIFIED／NOT RUN

| ID | 限制、理由與 required authority |
| --- | --- |
| NV-R2-38-BIND | 本次完整 model／effort／sandbox／turns、存取紀錄、record hash 與原樣轉錄。Subject run record 尚無此次 R2 事件；**dispatcher／Orchestrator** 在 §1 指定的 dispatch／return 事件核對，採用前完成。沒有讀取外部 rollout |
| NV-R2-38-EXEC | Correction Executor 全程 binding：worklog 只有自我觀測，受審 run record 只含 correction 前的事件 98。**Orchestrator** 核對並補 record，不採 worklog 取代 dispatcher evidence |
| NV-R2-38-PRIVATE | 真實騎乘／住家／holdout／私人凍結產物、完整 release inventory 及真實分布下的隱私效果。**acceptor（RB-7）**；沒有讀、列或搜尋私人路徑，也沒有以 git inventory 探測它們 |
| NR-R2-38-LIVE | 真實 Planner 效果、拒答率、SDK／token 費用與實際帳單：**acceptor（RB-3、RB-4；W-PLN-LIVE）**。沒有真實 API／網路；mock probes 不是 AB-1／AB-9 的實際執行 |
| NR-R2-38-SRC | 正式 resolver、來源取得、天氣／規則 3／暮光終／加油站等真實整合：**DA／G-SRC／W-PLN-RREQ；需憑證／支出者 acceptor**。僅驗 synthetic injection |
| NR-R2-38-EXP | 正式 E1 Lite／E2／holdout：**acceptor**。NOT RUN；沒有執行 experiments 下任何腳本。FM-6 diff 為空不等於已重新驗證私人 freeze |
| NV-R2-38-APP | 實際 UI／session state／錯誤呈現與 TI-PLN-UX-1 新文字：**G-APP／DA**。本票排除；CL-PLN-23 僅驗程式介面 |
| NV-R2-38-REMOTE | 遠端 Issue 狀態／body hash 的網路再核對：**Orchestrator**。遵守 pack 的 no-network，以所提供原文／run record 作 identity evidence |
| NV-R2-38-MUT | Worklog 的 mutation 自驗未由 reviewer 重做：**Orchestrator** 保存 self-verification evidence；本次結論依親自執行的原始 suite 與獨立 probes，不以 mutation 自述為 audit PASS |

## 8. 結論與後續

兩輪 full pytest 均 **10124 passed**。R-38-1～R-38-4 符合；原始六個重現已修好，且本次檢查未見所列 AC／follow-up／H-4／H-3／正常結果與 transport H-2 的回歸。**但 DD-CON-2 仍不能在所有本票新公開 constructor 成立**：R2-38-01 證明 PlanResultInvalid 的 argument-binding／建構失敗會回顯並保留 caller context，因此 R1-38-01、R1-38-02 仍未完整 closure。

依治理 §4.4，下一步是由 Orchestrator 派 **exactly one Alternate Independent Review** 判斷殘餘 finding，不新增 R3／R4；§6 的範圍問題另 route DA。本 record 不修改實作、不結案 Issue、不宣告 Spec Integration Audit／phase acceptance 或 release；binding／原樣保存由 dispatcher 完成。

Verdict: BLOCKING
