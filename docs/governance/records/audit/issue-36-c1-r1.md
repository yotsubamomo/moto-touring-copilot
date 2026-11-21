# Issue #36 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.4、§7、§8，及共用 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #36（派工附錄原文，body SHA-256 `e4d7e4550f34d66785afd5a454cb26cde85e39da16d54ef68ece928b192a3fbc`）；包含派工列出的全部 follow-up requirements |
| Subject | dedicated worktree、detached HEAD `36a57557de36a1063d2e1bd3197556a743ff5c2b`；BASE `f1496860acb3b6feab1317cb62f9c3fa134d7209`；implementation `9a8a6378128eb3dd1e837ba58d5be05de476950d` |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期／風險 | 2026-11-21；H-4 |

## 1. Independence 與 model assurance

| Property | 滿足方式與證據 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，未繼承 Executor 對話。派工 pack 是契約與檔案入口；worklog 中的結果視為待查證主張。由磁碟獨立讀取實作、測試、decision records 與 git 歷史，並自行執行測試與額外探測。 |
| Verifiable binding | 依 Bindings §3.3，實際 model／effort／sandbox 與整個 assignment 的 rollout 核對由 dispatcher 記入 Run 4 record。本 subject 的 run record 事件 **78** 是 #36 Executor dispatch（承接事件 **48** 的 follow-up 傳遞）；事件 78 仍記「進行中」，**尚無本次 #36 R1 dispatch 的事件編號或完成後的 binding 核對**。本 record 不冒稱事件 78 是 R1 dispatch。dispatcher 須在後續的本次 R1 dispatch event 補上核對與本 record 引用；見 NV-36-R1-01。 |
| Autonomous access | 本 reviewer 自行在此 worktree 讀檔、取得完整 BASE..HEAD diff、讀 git log、執行 PATH 上的 `python`。未呼叫網路服務、未讀 worktree 外路徑，未讀／列出／搜尋私有資料或憑證，未執行 experiments 腳本。 |
| Self-written record | 本檔由本 reviewer 自己建立；未請 Executor 代寫，未修改實作、測試、契約或其他紀錄，未 stage／commit。dispatcher 依 Bindings §3.3 核對只有本檔新增，原樣轉錄並核對 SHA-256。 |

**實際 model 的證據界線。** Executor 在 Run 4 事件 78 的宣告 mapping 為 `claude-opus-5-5`／`high`，agentId `ad09255e589971006`；該事件尚未附全程觀測結果，worklog 的自我觀測不取代 dispatcher binding。Primary 是本次 Codex；本 worktree 內沒有本次 rollout 的精確 model ID／effort 核對證據。O-6 的既有 qualification 與 mapping 不等於本次 assignment 的實際核對。**no model diversity claim**；兩個 assignment 的全程 binding 由 dispatcher 在後續 Run 4 event 補證，不存取 worktree 外的 session 檔案。

## 2. 範圍、契約與來源

依 `.claude/agents/gov-primary-reviewer.md`、Bindings m3、治理 v2.2 §2.3、§3.8、§4.1–§4.7、impl-default v2 §6–§7、orch-default v2.2 的 subject／record-only／completion 規則執行。最末 verdict 用派工明定的 `Verdict: ...` 格式。

核對 SPEC-PLN RP-1～RP-7、DD-PLN-2～5、LM-6／8、CL-PLN-2／10／11／14，以及 SPEC-CON DD-CON-2、CL-CON-1、TX-CHG、SPEC-VAL ST-2／5、FU-6 與 CL-VAL-1。讀取所引用的 #29、#30、#33、#34、#34 R1、#35 QDA records、CON／VAL phase acceptance、PD-5、SPEC-RTE 及 E1 freeze preparation 的相關段落，連同 OC-1、DESIGN、SPEC-001 與 SPEC-RESOLUTION-001 的相關條文。沒有重開已結案 package 或擴充 Must。

本 Ticket 排除 PLN-5 的 LLM、PLN-6 的結果組裝、真實服務與資料；AB-7／AB-13 只查本 Ticket 分配部分。規則 5 的顯示關卡、route adoption 與 Spec 整合仍由所屬模組／後續 SIA 承接，這份 R1 不宣告它們整體 PASS。

## 3. 實際執行的檢查

全部指令在本 worktree，使用 PATH 的 `python`；未覆寫 `PYTEST_DEBUG_TEMPROOT`，未直接指定虛擬環境執行檔。以 Python 路徑包含關係檢查確認 `sys.executable` 位於本 worktree（輸出 `python-is-worktree-local True`），未開啟其環境檔案。

| 指令／檢查 | 結果 |
| --- | --- |
| `git status --short`（開始時） | 空 |
| `git rev-parse HEAD f149686`、`git log -8 --oneline`、`git log --format=oneline f149686..36a5755` | HEAD／BASE 如檔首；範圍內只有 implementation 與 worklog 兩個 commits |
| `git diff f149686..36a5755`（亦以 Python subprocess 取得完整文字） | 完整 diff 2,075 行；實際程式與測試閱讀另以原始檔為準 |
| `git diff --stat f149686..36a5755`、`git diff --name-only f149686..36a5755` | 只有下列三個新檔；2,057 insertions |
| `git show --format=%h --name-status`（分別對 `9a8a637`、`36a5755`、`f149686`） | `9a8a637` 只新增 replan 與新測試；`36a5755` 只新增 worklog；`f149686` 只修改 Run 4 record |
| `git diff --check f149686..36a5755` | 空，exit 0 |
| `git diff --name-status f149686..36a5755 -- <受保護的明確路徑>` | 空：contracts、ingest、pace、plan、validator、sources、routes、routing、planner 的既有九個模組／`__init__.py`、planner/llm、experiments、DESIGN、README、docs/spec、pyproject.toml |
| `python -m pytest -q` | **9440 passed in 158.15s (0:02:38)**，exit 0 |
| `python -m pytest -q -rxX` | **9440 passed in 147.90s (0:02:27)**，exit 0；沒有 skip／xfail／xpass 摘要 |
| `rg -n 'xfail\|skip\|importorskip\|SkipTest\|pytest_collection_modifyitems' tests`（實際用 regex alternation） | 只命中測試名稱／說明中的 skipped 字樣；無執行標記 |
| 精確 `rg`：pytest／unittest skip、skipif、xfail、importorskip 呼叫與 decorators | 無命中，exit 1；另以 `python -B -` AST 掃描 tests 全部 `.py`，**0 markers** |
| `python -B -`：LM-6 清單獨立核對 | 測試清單恰等於 LM-6 的 14 個禁止鍵，`LM6-forbidden-key-copy 14 exact set PASS` |
| `python -B -`：獨立 rider／sentinel probes（詳 §5） | 19 項通過；兩種 rider origin 各跨三輪保留通過；四項缺欄位探測暴露 R1-36-01 |

diff stat：

```text
 docs/governance/records/worklog/issue-36.md |  403 +++++++++
 src/moto_copilot/planner/replan.py          |  476 +++++++++++
 tests/test_planner_pln4.py                  | 1178 +++++++++++++++++++++++++++
 3 files changed, 2057 insertions(+)
```

依 freeze preparation §1.2，FM-6 是 ingest／pace／experiments/e1_lite 的 `.py` 加 contracts 的四個指定檔。完整 diff 的三個新增路徑與該集合不相交，分析計畫與 freeze records 亦未變；**E1 freeze 未被本 Ticket 觸及**。未修改任何既有測試、PLN-1～3、planner/__init__.py 或 planner/llm。worklog 對較早 BASE `d35e412` 的 stat 混有 Orchestrator `f149686`；以本次指定 BASE 核對後已清楚區分，不是 Executor 越界。

先前只用 tuple 座標建立額外合成 route 的探測因 helper 需要 GeoPoint，於 `prepared_of` assertion 結束，未到受測入口；改用相同合成公式的 GeoPoint 後重跑成功。一次 `rg` 使用不存在的檔名與 Windows 不展開的 glob，回傳錯誤，未作為證據。沒有把這兩次失敗檢查記為 PASS。

## 4. Findings

### R1-36-01 — 缺欄位的 injected REPLAN 物件使入口拋出未清鏈的 AttributeError

- **Severity：Medium；blocking。** Owner：#36 Executor。依據：RP-1／RP-2、#35 C-11（changes 內容驗證由 PLN-4 負責）、DD-CON-2／DD-PLN-5 與 CL-PLN-14 的不回顯及例外鏈保護。這是現有 malformed-output 邊界的缺口，不要求支援另一種 Planner 型別。
- **證據：** `src/moto_copilot/planner/replan.py:235` 直接讀 `output.changes`；`:242` 直接讀三個 change 欄位。缺少 slot 時會拋 `AttributeError`；`:108` 的 `_no_chain` 只清除 TypeError／ValueError，因此公開 `plan_rounds` 也讓該例外原樣逸出，並保留呼叫端正在處理的例外。
- 現有測試已用 `object.__setattr__` 修改 frozen 物件（`tests/test_planner_pln4.py:480`、`:490` 起）；缺欄位是同一個重驗證邊界的鄰近案例。正常建構函式確實不會產生缺欄位物件，這限制了觸發面；但 injected output 的這種損壞目前既不回傳 `no_valid_change`，又破壞明定的例外鏈保護，所以分類為 Medium blocking。沒有宣稱真實資料已外洩或外部服務可利用此路徑。
- **獨立重現：** 在記憶體以 `tests/test_routes_segmenting.round_trip`、`GeoPoint`、`test_planner_pln3.prepared_of` 建立合成的 PreparedRoute；以 all-infeasible 的規則 3 確保需要 REPLAN。建立正常的 `ReplanOutput`／`ReplanChange`，逐一 `object.__delattr__` 刪除下列欄位；在處理 `RuntimeError(sentinel)` 的 except 內呼叫公開入口。sentinel 含自訂引文、合成座標與合成檔案路徑；socket connect／create_connection 均以拒絕函式封鎖。

```python
ch = ReplanChange(kind="add_break", checkpoint_id=turn_id, to_duration_min=8)
out = ReplanOutput((ch,))
object.__delattr__(out if field == "changes" else ch, field)
planner = ScriptedPlanner(out)
try:
    try:
        raise RuntimeError(sentinel)
    except RuntimeError:
        go(prepared, planner, rule3=all_infeasible())  # go 呼叫公開 plan_rounds
except Exception as error:
    assert sentinel in str(error.__context__)
```

實際 `python -B -` 輸出（四種欄位獨立測試）：

```text
changes AttributeError requests 1 sentinel_in_chain True
kind AttributeError requests 1 sentinel_in_chain True
checkpoint_id AttributeError requests 1 sentinel_in_chain True
to_duration_min AttributeError requests 1 sentinel_in_chain True
```

- **Required fix：** 在本 Ticket 的 `replan.py` 完整拒絕缺必要欄位的 output／change，走 RP-1 `no_valid_change`，不評估下一輪、不套用部分變更、不保存輸入或例外鏈；補新測試檔中的四種回歸案例，含處理敏感 sentinel 例外時呼叫公開入口。不得修改已結案的 types／evaluate／CON／VAL 模組。修正後重跑適用測試並供 R2 查證。

沒有其他 implementation finding；沒有需要 disposition 的 non-blocking implementation finding。下列 DA routing signals 與契約內 concerns 分開列出，不把語義不足計為 blocking defect。

## 5. AC 與 follow-up 核對

| 要求 | 獨立核對與結果 |
| --- | --- |
| AC(1)，D11，RP-2／3／5 | `replan.py:230`、`:264`、`:455` 起；`test_ac1_d11_each_illegal_proposal_ends_with_no_valid_change_and_is_not_evaluated` 覆蓋每種 RP-3：他路線／未知 checkpoint、站別／既有停留／既有休息／無 hours、rider ownership、休息用途／位置、duplicate 與合法後接非法。整份提案拒絕且不多評估；無變更與同長度走 not_materially_different，第二輪亦有案例。**已列舉案例通過；額外缺欄位案例未符合 no_valid_change，見 R1-36-01，不能宣告 malformed output 完整通過。** |
| AC(2)，D12 | `:440`–`:448` 先判失敗、found，再判 MAX_REPLANS；`test_ac2_d12_after_two_replans_there_is_no_third_and_the_stop_is_max_replans` 驗證三輪／兩次呼叫及第三份腳本未用。通過。 |
| AC(3)，S51／S84 | `:279`–`:306`、`:312`–`:320`、`:467`；rider rest／refuel 不可改，system refuel 可 remove／replace。`test_ac3_s51_s84_rider_breaks_and_refuel_stops_survive_every_round_and_system_refuel_can_be_replaced` 逐輪核對 checkpoint、duration、origin；`test_ac3_a_planner_refuel_stop_may_be_removed` 與強制 drop 的防線測試通過。另自行以兩種 rider origin，各測三輪的原樣保留及兩次 REPLAN 上限，通過。 |
| AC(4) | `test_ac4_a_valid_add_refuel_turns_rule2_from_fail_to_pass_and_is_found`（`:257`）使用真實 compute_fuel_plan／judge_rule2、合成 start fuel 21%；round 0 R2_BELOW_RESERVE → round 1 PASS，狀態 CONDITIONAL 並 found。spy 比較每輪 producer 輸出物件就是 consumer 輸入，新輪重新計算。通過；不稱為真實騎乘效果。 |
| AC(5)，RP-6／TX-CHG | `:307`、`:323`、`:435`、`:473`；每一已評估輪一筆，round 0 空 changes／null summary，from／to 秒數按 RP-2。`test_ac5_replan_rounds_by_rp6_and_the_change_summary_word_for_word`（`:696`）以寫出的五種中文片段核對逐字結果、順序、欄位、best_status；單片段另測。通過。 |
| AC(6)，RP-7／LM-6 | `:192`–`:212` 只投影指定欄位，不帶 route geometry。`:758` 起的 test-side 清單恰為契約的 14 個禁止鍵；遞迴檢查字串／鍵、座標、精度、檔名／路徑、兩種 Unicode view，並有檢查器正反例、逐欄位核對與合成幾何不出現的案例。**本 Ticket 的清單替代證據足夠**，AC 明文允許；不當作 PLN-5 真正 LM-6 的驗證。折返點 leg 見 RS-36-01。 |
| AC(7)，LM-8 | `StepFailure` 不是 ReplanOutput，走 no_valid_change。`test_ac7_a_step_failure_ends_with_no_valid_change` 覆蓋九種 reason（含 timeout），另測第二次 REPLAN。通過。 |
| AC(8)，E-4 | `tests/test_planner_pln4.py:72` autouse fixture 封鎖兩種 socket 呼叫、以假的 anthropic 模組計數，`:94`、`:105` 證明 guard／counter 生效；REPLAN 是 ScriptedPlanner。無真 client_factory 的替代在此足夠：本模組沒有 client 路徑；不能據此驗證未實作的 PLN-5 transport。 |
| AC(8)，E-9、CL-PLN-10／11 | `:1073` 起的 AST、檢查器敏感度測試及 `python -I -c ...` 子行程，逐模組檢查完整禁止清單；package import 仍只載 form／guard／plan。子行程明確加本 worktree 的 src，保持 isolated flag。通過。 |
| R-29-PLN4-1／CL-CON-1 | `test_r29_pln4_1_each_end_reason_and_evaluation_failed_pass_v13`（`:880`）四種終止原因與 evaluation_failed 各通過 validate_plan_response，錯配 result_kind 被 V-13 拒絕；evaluation_failed 全部 stop_reason null。通過。 |
| R-30-PLN4-1／#30 C-7 | found 用 `validator.recommend`；round_record 的 best_status 經已結案 RoundEvaluation 使用 `validator.best_status`。`:958`、`:979`、`:989` 測試完整 11 欄候選／四筆 rules、替換 validator 對判定的影響及沒有自行排序。通過。 |
| R-35-PLN4-1 | `:440` 在 recommend 之前檢查 failure。`:907` 的 round 1 已有四個 CONDITIONAL 候選後才失敗，仍非 found／不再 REPLAN／所有 stop null；round 0 與 EV-4 前置失敗亦測。通過。 |
| R-34-PLN4-1 | `:280` 檢查 0 < position < n；`:442` 的有資料 fuel_station 人工位於 0／n，兩端均 no_valid_change；內部站對照可加入。通過。 |
| R-34-PLN45-1／NC-34-3 | `:68` 起匯入 planner.types；`:1155` 證明相同型別、未另定一份。AC(3) 經 map_rider_breaks 建立的 BreakRequest 明確帶 place_kind。通過。 |
| #31 C-12／#35 C-2 | 每輪只呼叫 evaluate_round（`:435`），未自行計 ETA／手改 FuelComputation；AC(4) 的物件身份 spy 與 `test_c2_c12_every_eta_and_fuel_computation_comes_from_evaluate_round`（`:1000`）通過。 |
| #35 C-6／C-11 | malformed arrangement／缺 start fuel 由 evaluate_round 拒絕並 raise，不變成 plan；`:1016` 的 12 項固定訊息／無鏈案例通過。changes 的 shape／合法性由本模組負責；其缺欄位分支仍有 R1-36-01。 |
| TI-VAL-RSV-1 | `:948` 的 reserve_pct = 5e-324 產生 evaluation_failed，沒有 REPLAN、沒有 PASS。保留既有 consumer／producer，不在本票修已 phase-accepted 模組。 |
| E-1／2／3／5／6／7／8 | worklog §6 有 AC／follow-up 測試對照，§10 有完整 pytest；本次亦自行重跑。資料可追到 test_integration_rte 的公式、SYN 站／Profile／stub，不含真實位置。範圍如 §3。H-4 如下。用語測試與紀錄沒有把 scripted／技術檢查寫成真 LLM、E1 Lite 或 E2。模組不產生 PlanResult／ClarificationRequest；測試的有效 PlanResult 外殼經 validate_plan_response，負例預期被拒；這不證明 PLN-6 的 AS-1～8。 |

**H-4 最低檢查（high-risk decision §5）。** 本 Ticket 所涉的 missing／failed／timeout／out-of-coverage 路徑，以既有全套的 ETA／來源 UNKNOWN 傳遞，加上本 Ticket 的 StepFailure、缺 hours、已知不營業、EV-4、部分候選後失敗、reserve underflow 測試核對；沒有用預設值替代工具失敗。Planner 只提供 changes，不能改寫 rule results 或候選狀態。未知 hours 提案不評估；空 hours 是已知不營業，仍保留新增站、交規則 2 判 FAIL，沒有靜默刪站。規則 5 與 route adoption 不是本票新增路徑，未修改且全套回歸通過，不宣告本票取得其整體驗收。缺欄位 REPLAN 的例外清鏈缺口另列 blocking，未被全套綠燈掩蓋。

**額外 rider／DD-CON-2 探測。** `python -B -` 的記憶體合成 PreparedRoute 不需開檔或真實 GPX：兩種 origin 各測 rider break 的 remove、縮短、延長、改加油；每個合成 fuel_station 上的 rider refuel remove；均原樣保留、不再評估。另測 injected step 拋含私密引文／合成座標／合成路徑的 RuntimeError，以及錯誤 start fuel、未知 break／refuel checkpoint 在處理同一 sentinel 例外時呼叫；後三者訊息／args 無 sentinel，cause／context 為 None。合計 19 項檢查通過（step exception 另驗）。對 ReplanResult repr 與既有測試的中間型別 repr 核對未見回顯。**四種缺欄位情形的 exception context 則失敗，見 §4；不作全稱隱私保證。**

## 6. Executor concerns C-1～C-12

| Concern | 判斷、disposition 與 owner |
| --- | --- |
| C-1 折返點 leg=outbound | **RS-36-01，required authority = Design Authority。** RP-7 要所有 checkpoint 有去／回程標記，BR-1 只定義折返點之前與之後；型別只容許 outbound／return。精確問題：折返點本身是否明定屬 outbound（本實作 `:135`），並由 PLN-5 提示說明？若非如此，應採哪個既有值？本標記不控制保留／套用或 ETA，未觀察到安全失效；不自行新增第三個 leg，也不記為 implementation blocker。owner DA，經 Orchestrator route，於 PLN-5 接線前釐清。 |
| C-2 remove_refuel from/to duration | **在契約內。** RP-2 要 from 從原安排取值，其他 kinds 的 to_duration_min 為 null；所以 from=加油休息秒數、to=null，新／移除 refuel 的真正安排在 breaks。五種變更與 schema 測試通過。disposition：保留，PLN-6 沿用，不把 add_refuel 的 to_duration_s 當實際休息長度。owner PLN-6。 |
| C-3 change_break_duration 保留 origin | **在契約內。** RP-4 沒要求把被調整的同一筆 rest 改來源；rider_profile／replan 都屬可調整來源，rider 兩來源不可能走到此分支。disposition：保留；owner PLN-6／SIA。 |
| C-4 step raising／畸形輸出 | **步驟拋 Exception 在契約內**，`:217` 丟棄該例外並結束，符合 LM-8／DD-PLN-5；錯型別與現有畸形值均已測。**不能把這個 concern 的一般性主張視為完全成立**：缺欄位沒有 no_valid_change 且留下 chain，R1-36-01 要修。owner #36 Executor；PLN-5 仍回傳既有 types。 |
| C-5 空提案 | **在契約內。** 空 changes 套用後的 RP-5 集合相同，故 not_materially_different；沒有明文 minItems 禁令。PLN-5 的 JSON Schema 若另行拒絕，屬其契約核對，不回溯改本票結果。disposition：保留；owner PLN-5／SIA。 |
| C-6 以前一輪安排判合法、轉換要兩輪 | **在契約內。** RP-3 同一 checkpoint 不得兩筆，禁止一輪 remove_break＋add_refuel；先在前一輪移除才能下一輪新增，RP-1 上限仍為兩次。程式沒有偷放寬合法性，亦沒有暗加第三次。disposition：保留；owner PLN-5（提案時遵守）。 |
| C-7 非整分鐘休息 raise | **RS-36-02，required authority = Design Authority。** `:172`／`:200` 將合法的正整數秒 arrangement（如 90 秒）在需要 REPLAN 時拒絕；不需 REPLAN 的 round 0 則可完成。RP-7 分鐘欄位、PLN-2 只產生整分鐘，以及 contract 4／evaluate 接受任意正整數秒之間，尚缺入口語義。精確問題：PLN-4 是否只承諾接收 PLN-2 產生的整分鐘安排，或也須接受 contract 4 的其他秒數？若限整分鐘，應在哪一層一致拒絕？未授權自行取整或更改 rider 長度；現行明確錯誤符合 H-4，不記為 blocker。owner DA，Orchestrator 傳至 PLN-6 接線前釐清。 |
| C-8 PLN-6 介面 | **在契約內。** result 的最後已評估安排、完整跨輪 candidates、evaluation_failed 與 stop_reason 對應符合 S12／V-13；AR-2 failure 在前層依 CL-PLN-15 處理。disposition：交接，未驗證未實作的 PLN-6 組裝；owner PLN-6。 |
| C-9 test-side LM-6 | **在契約內，證據足夠於本 Ticket。** 清單與正反例已獨立核對；不取代 PLN-5 真正 privacy checker 與 PLN-6 對每筆 transport input 的整合驗證。disposition：保留後續接線義務；owner PLN-5／6、SIA。 |
| C-10 E-8 shell | **在契約內。** 已產生的有效測試 shell 通過 schema／V 檢查，模組本身不組 PlanResult。disposition：不得宣稱已證明 AS-*；owner PLN-6／SIA。 |
| C-11 傳遞匯入 | **在契約內。** 直接匯入符合 DD-PLN-3，evaluate 的允許依賴沿用已結案模組；隔離禁止清單未載入，不修改既有 package init。disposition：保留；owner SIA。 |
| C-12 fake client counter | **在本票可接受的證據。** client_factory 尚不存在，fake module counter 有生效測試且沒有真的 SDK/client 載入路徑。disposition：PLN-5 仍須按自身契約測 client_factory／transport；owner PLN-5／SIA。 |

RS-36-01／02 是契約語義的 routing signals，沒有代替 DA 裁決，也不作新的 requirement；依治理 §4.2 分開於 implementation finding。Orchestrator 應傳遞上述精確問題與 owner。

## 7. NOT VERIFIED／NOT RUN

| ID | 項目、原因與 required authority |
| --- | --- |
| NV-36-R1-01 | 本次 Executor／Primary 全程 binding、精確 Codex model、存取 rollout、self-written record 原樣轉錄雜湊：subject 只到事件 78，沒有本次 R1 dispatch event。**NOT VERIFIED；required authority = dispatcher／Orchestrator**，依 Bindings §3.3、§3.6 完成，不由 reviewer 越出 worktree 查驗。亦不得把本 record 自述視為 binding 證據。 |
| NV-36-R1-02 | 真實騎乘／保留行程、真實 fuel station／hours、預報／路況／暮光終、真實 routing 品質：無私有資料授權、mock-only boundary。**NOT VERIFIED；required authority = acceptor**（RB-3／RB-7）及所屬 G-SRC／W-PLN-RREQ 的 DA derivation。未嘗試取得資料。 |
| NV-36-R1-03 | 真實 LLM／拒答率／提案品質、AB-1／AB-9 實際執行、任何 API 支出：**NOT RUN；required authority = acceptor**（W-PLN-LIVE／RB-4）。規則 3 的真實判定同為 NOT RUN（W-VAL-R3，acceptor）。 |
| NV-36-R1-04 | PLN-5 真正 LM-6／transport、PLN-6 AS-*／Outcome、SPEC-PLN 最終整合與 phase acceptance：尚未實作／非本次 audit 類型。**NOT VERIFIED；owner = 後續各 Ticket Executor、SIA reviewer、Design Authority**。 |
| NV-36-R1-05 | E1 Lite／E2：**NOT RUN**，本票排除；未執行 experiments。凍結範圍不變僅以 git diff 證明，未開私有 manifest 或重跑真實凍結。其執行 authority 仍為 acceptor。 |
| NV-36-R1-06 | GitHub 遠端 Issue 現況／原文的遠端再查證：**NOT VERIFIED**，禁止網路；只採本次 pack 的原文與識別雜湊。owner = dispatcher／Orchestrator。 |

本次兩次 full suite 都通過，但獨立探測仍有一項 Medium blocking finding R1-36-01。應由 Executor targeted correction，再依既有 cycle 作 R2；本 reviewer 未修改受審物。RS-36-01／02 由 DA 釐清，binding／轉錄證據由 dispatcher 補入 Run 4 record。

Verdict: BLOCKING
