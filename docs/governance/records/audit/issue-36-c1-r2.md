# Issue #36 — cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4 DA decisions、§6.0、§6.4、§7、§8；共用 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #36（派工附錄原文；body SHA-256 `e4d7e4550f34d66785afd5a454cb26cde85e39da16d54ef68ece928b192a3fbc`）；另含 `decision-20261121-issue36-qda.md` R-36-1～3、CL-PLN-17／18 |
| Subject | 專用 worktree，detached HEAD `af455a1fe1aa792541079d02437382b9d1f519d1`；BASE／R1 subject `36a57557de36a1063d2e1bd3197556a743ff5c2b`；correction `17c126c0108edfa38e4a7213acff3837a3e19683`；原實作 `9a8a637` |
| Audit kind | Ticket independent audit，**R2 closure review of R1，cycle 1**；不是 Spec Integration Audit |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期／風險 | 2026-11-21；H-4 |

派工 Output 段括號中的「R1」與主指令、檔名及待審事項不一致；本 record 依主指令記為 R2，不另作一次全面 R1。

## 1. Independence 與 model assurance

| Property | 滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，未繼承 Executor 或前次 reviewer 的對話。先從磁碟重讀 R1 record 與 #36 DA ruling，再讀修正後實作與 diff；worklog 僅作待查證主張。獨立設計並執行記憶體 probes，未委派 subagent。 |
| Verifiable binding | Bindings §3.3 的 qualification 已通過（Bindings §8.2 #7；`binding-verification.md` 第 17～18 列）。當次全程 model／effort／sandbox 與存取路徑核對由 dispatcher 記入 Run 4 record。本 HEAD 的事件 **78** 有原 Executor 的全程觀測，**79** 是前次 R1，**80** 是 DA ruling，**81** 是 correction dispatch。**尚無本次 R2 dispatch event**，事件 81 仍為「進行中」；不能把 79 或 81 冒充本次 dispatch。當次 binding 的補證與原樣轉錄義務列於 NV-36-R2-01。 |
| Autonomous access | 自行在本 worktree 讀取原始檔、完整 Git delta 與歷史，執行 PATH 上的 `python`、完整測試及額外 probes；未以 Executor 摘要限制查證範圍。沒有網路／API／GitHub 呼叫，沒有主動存取 worktree 外的檔案、私有資料或憑證，沒有執行 experiments 腳本。 |
| Self-written record | 本檔由本 reviewer 自己寫入。未修改、stage 或 commit 實作、測試、契約或其他 records。dispatcher 須核對 worktree 只有本檔新增，原樣轉錄並核對 SHA-256；本 reviewer 不存取外部 rollout 或主 checkout。 |

**實際 model。** Run 4 事件 78／79 記原 Executor agent `ad09255e589971006` 的觀測集合為 (`claude-opus-5-5`, `high`)，148 則、符合。事件 81 是同一 agent 的 correction 續派，但尚無 correction 全程核對；worklog §14.9 的自我觀測不能取代 dispatcher 證據。Primary 是本次 Codex；既有 qualification 與事件 79 記載 `gpt-6.1-sol`／`high`，但它們不證明本次 assignment 的實際精確 model／effort。**no model diversity claim**。本次與 correction 的完整 binding 仍須由 dispatcher 依 Bindings §3.3／§3.6 補證。

## 2. 範圍與契約依據

依 `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`、治理 v2.2 §2.3、§3.8、§4.1～4.7、impl-default v2 §6～7 與 orch-default v2.2 的適用規則，限於 R1-36-01 closure、DA 指定 correction 及其回歸。末行採用本次派工明定的 `Verdict: ...` 格式。

主要核對 RP-1～7、DD-PLN-2～5、CL-PLN-14／17／18、DD-CON-2、SPEC-001 的 4.1／4.9、S51／S84、D11／D12，以及 R-35-PLN4-1。另查閱 SPEC-RTE CN-2、E1 freeze preparation §1.2、高風險類別 decision §5、相關既有 QDA requirements 與 SPEC-RESOLUTION-001 §2.6。既有 PLN-1～3、CON／VAL 等已接受的設計不重開。

**Scope 結果：符合。** `git diff 36a5755..HEAD -- src tests` 精確只有 `replan.py` 與 `test_planner_pln4.py`。`17c126c` 只改這兩檔；`af455a1` 只追加 worklog §14。其餘 `473ec93`、`b302620`、`bc3b48a` 是派工所識別的 Orchestrator／DA 紀錄變更：R1 record、DA ruling、SPEC-PLN 的兩項 clarification 與 Run 4 record；不是 Executor 的 scope expansion。全 delta 共七檔、657 insertions、13 deletions。

沒有 FM-6 檔案或分析計畫變更，沒有 `plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`pace/`、`ingest/` 變更；`planner/__init__.py`、PLN-1～3、其他既有測試均未變。

## 3. 實際執行的檢查與結果

所有命令均在本 worktree 執行；未覆寫 `PYTEST_DEBUG_TEMPROOT`，未直接指定虛擬環境執行檔。`python` 的 `sys.executable` 與 cwd 路徑包含關係檢查輸出 `python-is-worktree-local True`，沒有開啟環境或 credential 檔案。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git status --short`（審查開始、寫 record 前） | 空 |
| `git rev-parse HEAD 36a5755`；`git log -9 --oneline`；`git log --format=oneline --name-status 36a5755..HEAD` | subject 如檔首；五個 commits 的檔案歸屬如 §2 |
| `git diff 36a5755..HEAD -- src tests` | 完整讀取兩檔 delta；43／8 行新增／刪除（實作），145／3（測試） |
| `git diff 36a5755..af455a1`（經 `python -B -` 的 subprocess 取得全文，再按檔核對）；`git diff --stat 36a5755..af455a1` | 完整 diff 807 行、七檔；各 constituent record 另由磁碟讀取。worklog、DA ruling、R1 record、clarifications 都只有新增；Run record 兩處更新與事件 78～81 相符 |
| `git diff 36a5755..af455a1 -- docs/governance/records/run/run-20261120-oc1-run4.md docs/governance/records/decisions/derivation-spec-pln.md` | 逐 hunk 核對 Orchestrator／DA delta；沒有修改既有 clarification |
| `git show --format=oneline --stat 17c126c`；同命令對 `af455a1` | 前者兩個 authorized 程式／測試檔；後者 worklog 一檔、231 行追加 |
| `git diff --check 36a5755..HEAD` | 空，exit 0 |
| `git diff --name-only 36a5755..HEAD -- src tests`；另以 Python 斷言 exact set | 精確兩檔，PASS |
| `git diff --name-only 36a5755..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routes src/moto_copilot/routing experiments DESIGN.md README.md docs/spec pyproject.toml src/moto_copilot/planner/__init__.py src/moto_copilot/planner/evaluate.py src/moto_copilot/planner/types.py` | 空；exact-set 檢查亦排除所有其他 src／tests 路徑 |
| `python -m pytest -q` | **9471 passed in 162.30s (0:02:42)**，exit 0 |
| `python -m pytest -q -rxX` | **9471 passed in 157.19s (0:02:37)**，exit 0；沒有 skipped／xfail／xpass 摘要 |
| `rg -n '(pytest\.(mark\.(skip\|skipif\|xfail)\|skip\|xfail\|importorskip)\|unittest\.(skip\|skipIf\|skipUnless\|expectedFailure)\|raise\s+(unittest\.)?SkipTest\|pytest_collection_modifyitems)' tests`（實際正規表示式以 alternation 執行，非字面 `\|`） | 無命中，exit 1；不是測試失敗 |
| `python -B -`：AST 掃描 tests 下所有 `.py` 的 skip／skipif／xfail／importorskip／SkipTest／expectedFailure 呼叫與 raise | `tests AST skip/xfail markers 0` |
| `python -B -`：`git show 36a5755:tests/test_planner_pln4.py` 與現檔 AST 比較 | 原有 48 個 test functions，刪除 0、修改 1、新增 5；唯一修改是 §5 所列 test；參數化後本檔 115 → 146 cases，總數增加 31 |
| `python -B -`：記憶體合成 route 的 deleted-field／duration／exception／rider probes | 四種缺欄位、120 個非法長度組合、12 個整分鐘對照、六種程式例外、兩種 rider origin 跨三輪，全部 PASS（§4） |
| `python -B -`：同位置 leg 及部分候選後失敗 probes | outbound／outbound／return；evaluation_failed、never found，PASS（§4） |

獨立 probes 先將 `socket.socket.connect` 與 `socket.create_connection` 換成拋錯函式，再匯入本 worktree 的測試 helpers。以 `test_routes_segmenting.round_trip`、`GeoPoint`、`test_integration_rte` 的公式幾何及 `test_planner_pln3.prepared_of` 在記憶體建立八個檢查點的 PreparedRoute；未開啟任何 GPX 或 snapshot 檔案。最小合成 snapshot mapping 只供 ResolvedRoute 的身份檢查；不宣稱它是實際 Snapshot Mode evidence。Planner 僅用 ScriptedPlanner，沒有 client 或 transport 建立路徑。

**未成功的探索命令。** 初次 PowerShell 讀檔解碼不正確，改以 `Get-Content -Encoding UTF8` 重讀。兩次獨立 helper 嘗試未成功：第一次 spy 對全部 kwargs 作 deepcopy，遇到 mappingproxy 的 TypeError，尚未到 evaluate；改為只複製 round_index／breaks／refuel_stops 後整組重跑通過。另一次直接呼叫既有 H-4 test 的尾端 PlanResult helper，因記憶體 route helper 的 leg metadata 為零距離而 ZeroDivisionError；改為獨立檢查實際 ReplanResult 的失敗語義後通過，PlanResult 包裝驗證以兩次完整 pytest 的正式 fixture 案例為準。曾嘗試不存在的 routing types／models／result 檔名，讀取／搜尋報錯；後由明確的 routing 路徑搜尋定位 `source.py`。這些嘗試不算 PASS evidence，也未修改任何檔案。

## 4. Closure 與 correction 回歸

### R1-36-01 — RESOLVED

- **原 severity：Medium，blocking；本次狀態：已解決。** Owner：#36 Executor。契約：RP-1／RP-2、DD-CON-2／DD-PLN-5、CL-PLN-14。Required fix 已完成，沒有剩餘修正要求。
- `src/moto_copilot/planner/replan.py:241` 的 `_field` 只在 exact dataclass 型別檢查之後讀 slot，捕捉 AttributeError 並回傳私有 `_MISSING`；`:250` 的 `_proposal` 對四個欄位完整重驗證。missing changes 不是 tuple，missing kind／checkpoint 不是 str，missing duration 不是合法 int／None，皆拒絕整份提案。
- `replan.py:490`～`:494` 先完成整份 shape 驗證，拒絕後不進 `_apply`。沒有合法前綴部分套用。`tests/test_planner_pln4.py:629` 四個參數化案例通過；完整 pytest 另保留所有既有 malformed-output cases（`:615`）。
- 獨立重現：每次在處理 `RuntimeError(SECRET)` 的 except 內呼叫公開 `plan_rounds`；提案先放一筆合法 add_break，再放損壞 change，依序刪除 changes／kind／checkpoint_id／to_duration_min。四次均正常回傳 `no_valid_change`、一輪 evaluate、一個 REPLAN call、breaks／refuel_stops 仍空，沒有例外逸出，也沒有 SECRET 出現在結果 repr／round records。正常回傳沒有 exception str／args／cause／context 可外洩；逸出例外的清鏈另如下驗證。

### DD-CON-2 與程式錯誤

`replan.py:107` 的 `_no_chain` 擴為捕捉 `Exception`，隨即以**同一個例外物件**再拋出；不把程式錯誤改成 no_valid_change、found 或 Outcome。這與 DA §2.2／R-36-PLN6-1 的「入口 ValueError 是程式錯誤，不轉 Outcome」一致。`_ask` 對注入 Planner step 的失敗原有處置仍相同，沒有擴大吞掉主程式錯誤的範圍。

獨立強制 evaluate 拋出 KeyError、RuntimeError、AssertionError、AttributeError、TypeError、ValueError，各帶固定訊息且以含 SECRET 的前置例外作 explicit cause，外層同時正在處理另一個 SECRET 例外。六次均確認：逸出物件 identity、型別、str／args 不變，cause／context 均為 None，SECRET 不在四種可見處。`tests/test_planner_pln4.py:660` 的內部 KeyError 案例及 `:1158` 的非法參數固定訊息案例亦通過。

新增的 CL-PLN-18 錯誤訊息是常數，`_field` 不保存或格式化輸入值；本次受測錯誤／結果未回顯值。清鏈不是任意錯誤訊息的 sanitizer；本結論限於契約輸入、測過的 malformed output／argument 與上述 program-error probes，不作全稱隱私保證。契約寫的是 Exception；沒有新增將 KeyboardInterrupt／SystemExit 轉成業務結果的要求。

### R-36-1／R-36-2（CL-PLN-18）

`replan.py:423` 使用 `type(duration) is int`、正值、60 的倍數三個條件；`:456` 在第一次 evaluate（`:470`）之前呼叫。所有 origin／purpose 使用同一條入口規則，不取整、不改值；`_whole_minutes` 保留為內部斷言。新增測試位於 `test_planner_pln4.py:409`／`:446`，原 90 秒案例亦補上 evaluate 次數為零的斷言。

獨立 matrix：duration_s 取 **90、61、3601、0、−60、True、120.0、字串 "120"、None、一般非 int 物件**；各測騎士 free_text／clarification rest、default rider_profile rest、騎士 free_text refuel、system planner／replan refuel；再分「第 0 輪原可用／原需 REPLAN」，共 **120** 例。每例均得到同一個 ValueError：

```text
every break must last a whole number of minutes (CL-PLN-18)
```

str／args 精確固定、cause／context 均 None，evaluate_round／compute_eta／REPLAN 次數全部零，原 break dict 不變。system planner refuel 的伴隨 break 使用合法 origin replan。另以相同六類安排各配兩種候選情況、duration_s=120 作 **12** 個對照：安排原樣保留並確實評估，原可用時 found／REPLAN 0 次，原不可用時依腳本 no_valid_change／REPLAN 1 次。正式新增測試的 missing_key、1／2／60 分鐘對照也通過。

### CL-PLN-17

`replan.py:142` 保留 `i <= turnaround`，沒有改成依位置數值分邊。`test_planner_pln4.py:462` 的同位置案例通過。獨立包裝 build_catalog，把 turnaround 前後兩個 fuel_station 的 after_seg_count 設為 turnaround 的位置，再經 prepare_route 凍結並呼叫公開入口；確認所有之前的檢查點與 turnaround 都為 outbound，之後都為 return。同位置三點依序是 **outbound station → turnaround → return station**，leg 為 **outbound／outbound／return**。單向既有測試亦在完整 suite 通過。

### H-4 與 R1 已接受行為

| 風險／契約 | 獨立核對結果 |
| --- | --- |
| S51／S84，騎士 rest／refuel 不變 | 自行分別用 free_text、clarification：去／回程各一筆 rest 及一筆 rider refuel，經兩次合法 REPLAN、三輪 evaluate，逐輪比對完整 dict；檢查點、秒數、用途、來源及 stop 均不變。既有 AC(3) 的 system refuel remove／replace 及強制破壞防線測試（`:737`、`:804`、`:816`）通過。 |
| 評估失敗不得 found（R-35-PLN4-1） | `replan.py:475` 在 recommend 前檢查 failure。獨立讓第二輪已產生四個 CONDITIONAL 候選後失敗；結果 evaluation_failed、found=False、stop_reason=None、各輪 stop null、僅一次 REPLAN。正式 `:1049`、`:1070`、`:1079` 的部分候選／第 0 輪／EV-4 案例通過。 |
| malformed／StepFailure fail closed | 四項缺欄位及既有 RP-3、畸形值、timeout／StepFailure 全數通過；沒有補預設變更、沒有多評估。合法前綴也不套用。 |
| UNKNOWN／缺 hours／既有工具邊界 | 實作 delta 未動 evaluate、validator、sources、routes 等；完整 suite 的缺漏、失敗、超涵蓋範圍與 UNKNOWN 回歸通過。PLN-4 不讓 Planner 寫候選或規則結果。 |
| E-4／E-9 | 新測試沿用 autouse socket guard 與假 anthropic 計數；guard 自證測試、AST 隔離、isolated subprocess import 檢查均在兩次 suite 通過。沒有建立真實 client。 |

規則 5 顯示關卡與 route adoption 的端到端驗收仍屬所屬模組與後續 Spec 整合；本次 scoped R2 沒有將其整體宣告 PASS，也沒有改變相關基線。

## 5. R-36-3、worklog 與既有 assertions

worklog §14.2 記缺欄位原因、四種修正及清鏈證據；§14.3～14.4 記 R-36-1／2；§14.6 將 C-1、C-7 連到 DA record、CL-PLN-17／18 與後續 PLN-5／6 owner；§14.8 有測試及 scope evidence；§14.9 沒有冒稱 R2 已完成。**R-36-3 已符合。** Mutation 數字只當 Executor self-verification 主張，不冒充本次 independent rerun。

AST 比較與完整 test diff 確認 worklog §14.5 的逐項說明正確：

| 既有案例 | 實際改動與判斷 |
| --- | --- |
| `test_rp7_a_break_that_is_not_whole_minutes_is_an_error_not_a_rounded_value`（`:387`） | 新增 evals fixture、`assert evals == []`；docstring 改引用 CL-PLN-18。原 ValueError、Planner requests 為空、訊息不含 90 的斷言都保留；拒絕提前到入口正是 DA 要求，合理。 |
| `test_c6_malformed_arguments_...` 的缺 duration_s 案例 | test AST 未改；原接受 TypeError／ValueError，且 len(evals) <= 1，仍成立。現在由入口 ValueError、evaluate 0 次拒絕，符合 CL-PLN-18。 |
| AC(6) leg assertions | test AST 未改，原本就以 turnaround 含在 outbound 內，符合 CL-PLN-17。 |

沒有刪除既有 case 或放寬任何 assertion；只有一個既有 test function 改動。沒有新增 implementation findings，亦無需 disposition 的新 non-blocking finding。RS-36-01／02 已由 DA ruling 處理；後續 R-36-PLN5-1、R-36-PLN6-1 分別由 PLN-5、PLN-6 承接，不阻擋本 correction closure。

## 6. NOT VERIFIED 與 authority

| ID | 未驗證事項／原因 | Required authority／處理 |
| --- | --- | --- |
| NV-36-R2-01 | 本次 R2 與 correction 全程 binding、rollout 存取紀錄及 record 原樣轉錄 hash。本 subject 的 Run 4 record 尚無本次 R2 event，事件 81 也尚未完成；本 reviewer 禁止讀 worktree 外 rollout，不能自行補證或編造事件號。 | **dispatcher／Orchestrator**：依 Bindings §3.3／§3.6 補登本次 dispatch event、實際 model／effort／sandbox／turn count、correction 全程觀測、只新增本檔的 status 及轉錄 SHA-256。這是正式採用本 audit record 的核對義務；本 PASS 不取代該 gate。 |
| NV-36-R2-02 | 私有騎乘資料、保留行程上的效果及真實位置隱私；本次無明確路徑授權，未讀取、列出或搜尋。 | **acceptor**（RB-7）；不取得資料，不以合成 probes 宣稱已驗證。 |
| NV-36-R2-03 | 真實 Planner LLM／外部 API 表現、AB-1／AB-9 實際執行、E1 Lite／E2 結果；本次 mock-only 且禁止網路／API／experiments。 | **acceptor**：相關真實執行與費用授權；既有 BLOCKED／NOT RUN 不變。 |
| NV-36-R2-04 | Executor §14.7 的 mutation 執行過程與數字未獨立重跑；暫存工具不在本 subject 的 tracked evidence 內。 | **Executor** 保存原 evidence；本 reviewer 以已執行的完整測試、原始碼與獨立 probes 判定 closure，不依賴這些數字。 |

本 verdict 涵蓋指定 subject 上 R1-36-01 的解決、R-36-1～3 及 correction 的實質回歸；不代替 work item completion、Spec Integration Audit、DA phase acceptance 或 release authorization。

Verdict: PASS
