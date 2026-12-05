# Issue #34（SPEC-PLN PLN-2）— cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.2、§7、§8，以及共享 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #34 |
| 補充契約 | R-29-PLN2-1／UN-2a、R-33-PLN2-1、CL-PLN-2、`decision-20261121-issue34-qda.md` 的 CL-PLN-10／11 與 R-34-PLN45-1；Issue 原文使用本次 dispatch pack 的逐字版本，沒有連線查詢 |
| Subject | 專用 worktree 的 detached HEAD；BASE `7e68f73f2adab48cbe846f11c9a8c53fc462cfdb`；HEAD `050f1e0bc22569058c7e100666988779d0847d8c` |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-21 |
| 結論範圍 | 三項 blocking findings：休息地點被默默搬移、未驗證 Planner 字串的 diagnostic repr 回顯、required full-suite gate 在此 worktree 未通過。另有一項 non-blocking robustness finding，以及 DA routing signals。沒有作 phase acceptance、Ticket completion 或產品實際表現的判定 |

## 1. Independence、binding 與 model evidence

| Property | 本次滿足方式與證據限制 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，沒有繼承 Executor 的對話或推理、沒有 fork 或派 subagent。以 dispatch pack 為入口，自己重讀契約、原始碼、測試與 git 歷史；Executor 的 worklog、concerns、測試及突變宣稱都視為待驗證主張 |
| Verifiable binding | Bindings §3.3 與 `binding-verification.md` 第 17–18 列記錄 Codex qualification 已通過；有效 mapping 的既有紀錄是 `gpt-6.1-sol`／`high`／`workspace-write`。**本次 assignment 的實際 binding 必須由 dispatcher 核對並記在 run record；不能以 qualification 或本 record 自述代替。** 此 subject 的 run record §6 最後只有事件 63（仍標「進行中」），沒有本次 #34 R1 dispatch 的事件、thread ID 或全程核對結果，故無法誠實引用一個現存的當次事件號。見 NV-34-01 |
| Autonomous access | 在本 worktree 自主讀取所需 tracked files、執行 git、PATH 上的 `python`、pytest 與自行撰寫的記憶體中探測。沒有由 Executor 挑選或代跑證據；未離開 worktree、未直接讀取環境或憑證檔 |
| Self-written record | 本檔由 reviewer 自己透過 `apply_patch` 建立；沒有修改其他 tracked file、沒有 stage／commit。Dispatcher 必須依 Bindings §3.3 原樣保存並核對 SHA-256；這項後續動作不由本 reviewer 代為證實 |

實際 model evidence：run record **事件 59** 記錄 Executor `a9294f0e14b36be5f`，觀測 `claude-opus-5-5`／`high` 132 則；事件 61–63 是同一 Executor 的後續工作，但事件 63 尚無完成後的全程 binding 核對。Primary 的可確認身分是 **Codex**（本 runtime 說明為 GPT-6）；此 worktree 沒有當次 rollout 的精確 model ID／effort 核對證據，不能把既有 qualification model 當成本次實際 model。**no model diversity claim**。Dispatcher 應將本次 dispatch 與全程 binding／存取檢查記入 `docs/governance/records/run/run-20261120-oc1-run4.md` 的新事件；此時不預填事件號，也不讀 worktree 外的 rollout。

## 2. 審查範圍與 subject identity

讀取了 root `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`；採用 package 的治理 §2.3、§3.8、§4.1–§4.7、Implementation Profile §6–§7、orch-default 的 audit dispatch／completion 條款。契約核對包括 OC-1、SPEC-PLN 的適用段落與 clarifications、Issue pack、SPEC-CON DD-CON-2／TB-5、相關 CON／VAL phase acceptance、R-29／R-33／R-34 decision records、PD-5、H-4 最低檢查、E1 freeze §1.2；另核對 DESIGN 的範圍／休息原則、SPEC-001 §4.1、§4.2 與 S 編號、SPEC-RESOLUTION-001 §2.6。

產品審查是 PLN-2 的四個新模組與新測試；讀取相關既有 `plan`、PLN-1 及測試 helper 作介面對照。沒有重開 CON、VAL 或 PLN-1 已結案的內容。PLN-3 的候選／ETA 納入休息、PLN-4 的 replanning、PLN-5 的 LLM、PLN-6 的入口／組裝不是本票的已完成成果；相關型別則在本票核對。

`git log --oneline 7e68f73..050f1e0` 與逐 commit stat 顯示：

- `694b2d1`：新增四個模組及 `tests/test_planner_pln2.py`，五檔 3,542 行。
- `70f22ef`：只在該新測試增加 29 行 per-module isolation evidence。
- `5cf5c91`、`050f1e0`：worklog；`6c90f67`、`596474e`、`8eda5c4`：Orchestrator／DA 的 record-only delta。它們不是 Executor 越界修改產品的證據。

`git diff --stat 7e68f73..050f1e0`：**9 files changed, 4269 insertions(+), 2 deletions(-)**。

```text
decision-20261121-issue34-qda.md       84 +
derivation-spec-pln.md                 7 +
run-20261120-oc1-run4.md                6 + / 2 -
worklog/issue-34.md                  601 +
planner/breaks.py                    341 +
planner/profile.py                   223 +
planner/types.py                     884 +
planner/understand.py                560 +
tests/test_planner_pln2.py           1563 +
```

FM-6：以 freeze decision §1.2 的四個範圍及分析計畫對照 name-only diff；**16 檔與分析計畫均未變動，也未在受凍結目錄新增 `.py`**。`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`planner/guard.py`、`form.py`、`__init__.py`、既有測試（含 PLN-1、`tests/conftest.py`）未改動。CL-PLN-10 的子模組 `__all__` 及 package 輕量匯入成立。E1 freeze 未被本票 diff 觸及；這不等於重新驗證真實 freeze 產物。

## 3. Reviewer 實際執行的檢查

全部命令在此 worktree 執行，使用 **PATH 上的 `python`**；沒有指定另一個 Python 路徑、沒有變更 `PYTEST_DEBUG_TEMPROOT`、沒有執行任何 `experiments/` 檔案。以下 inline probes 均以 PowerShell here-string 傳給 `python -`，只在記憶體中執行，沒有另存 script。

| ID | 命令／檢查 | 實際結果 |
| --- | --- | --- |
| G-1 | `git rev-parse HEAD`；`git rev-parse 7e68f73`；`git status --short`／`--porcelain`；`git log --oneline 7e68f73..050f1e0`；`git log --format='%h %s' -12` | SHA 如檔首；審查開始及寫檔前 tracked worktree 乾淨；歷史如 §2 |
| G-2 | `git diff --stat`、`--name-only`、`--numstat 7e68f73..050f1e0`；讀取此 diff 的 record deltas、產品 diff 與完整新增模組；`git show --stat --oneline 694b2d1`、`70f22ef` | 範圍如 §2；沒有把 worklog 摘要當作產品 evidence |
| G-3 | `git diff --exit-code 7e68f73..050f1e0 -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routes src/moto_copilot/routing src/moto_copilot/planner/guard.py src/moto_copilot/planner/form.py src/moto_copilot/planner/__init__.py experiments tests/test_planner_pln1.py tests/conftest.py` | 空輸出、exit 0；完整 name-only 清單另確認所有其他既有測試未改 |
| G-4 | `python -m pytest -q` | **exit 1；5 failed, 9181 passed in 147.23s (0:02:27)**。五個失敗全部是新增的 `test_lf_line_endings`，見 R1-34-03 |
| G-5 | `python -m pytest -q -rxX` | **exit 1；5 failed, 9181 passed in 136.71s (0:02:16)**。同一組五個 LF 檢查失敗；沒有 skip／xfail／xpass。兩次全套執行曾有重疊；失敗均為直接讀取原始碼位元組的 LF 斷言，沒有 tmp fixture 或並行碰撞失敗 |
| G-6 | `python -m pytest -q tests/test_planner_pln2.py -k 'not lf_line_endings'` | **175 passed, 5 deselected in 1.98s**；只用來區分功能 evidence 與 checkout 換行失敗，不能取代 G-4／G-5 required gate |
| G-7 | `rg -n 'pytest\.mark\.(skip\|skipif\|xfail)\|pytest\.(skip\|xfail)\|unittest\.skip\|@skip\|importorskip' tests/`；`rg -n -i 'xfail\|skip' tests/`；inline AST 走訪 `tests/**/*.py` 的 `skip`／`skipif`／`xfail`／`importorskip` 呼叫 | marker 搜尋無命中；廣搜只有測試名稱／說明中的英文 skipped；AST 呼叫數 **0**。沒有測試以 skip／xfail 蓋住失敗 |
| G-8 | `git ls-files --eol --` 四個 PLN-2 模組與新測試；`git check-attr text eol -- src/moto_copilot/planner/types.py tests/test_planner_pln2.py`；`git config --get core.autocrlf` | 五檔全部 **`i/lf w/crlf`**；text／eol unspecified；`core.autocrlf=true`。沒有修改設定或檔案來使 gate 綠燈 |
| G-9 | `git diff --check 7e68f73..050f1e0` | 兩個新 blank line at EOF：`breaks.py:341`、`types.py:884`。屬格式訊號，未把它當作額外產品需求或另一項 blocking finding |
| P-1 | inline：三種 trip type × 六種 break place × 三種 direction × 三種長度（None／1／600）× 兩種 rest policy；遍歷每題全部選項／未答及兩個分鐘邊界 | **324 組輸入**；**2,548 組可套用回答**：828 placed、720 `BreakBlocked`、1,000 明確取消；另 768 組缺必答題 `ValueError`、44 組直接 `Understood`。每一個 ClarificationRequest 通過 CON-2；沒有一般代號的休息被無故丟掉。此矩陣不包含 R1-34-01 的特殊合法代號 |
| P-2 | inline：合併 1～5 筆休息、兩種 trip type；另雙途經點去／回程合併與 unknown ETA 保留；起／終端 waypoint | **10 組**合併秒數守恆；**3 組**合併後 unknown ETA 完整保留；**2 組**端點皆 `BreakBlocked` 且 TX-BREAK-ENDPOINT 逐字相同 |
| P-3 | inline：獨立 prefix-sum／last-reset oracle；固定 seed 3401，one_way／round_trip 各 100 組不同騎乘時間、間隔、長度及有／無加油 | **200 組**與 AR-2 輸出逐欄相同，重算結果相同；涵蓋預設休息、加油停留、既有折返點休息三種 reset。另驗證 unknown ETA：一般累計不排、騎士休息保留、來回仍有一筆折返點預設休息（後者交 QDA-34-05） |
| P-4 | inline：檢查 `understand` 匯入的三個 predicate 與 `plan` 函式物件 identity；五個引文欄位各引用 `a/b` 中的 `/b` | 三個 identity 均相同；**五欄全為 `invalid_output`**。原始碼沒有 local predicate 複本；R-33 零寬案例由本票測試與原始碼核對成立，沒有新增 stripped view |
| P-5 | inline：對 `UnderstandOutput` 每欄注入七種 scalar／container（70 組），刪除十個 slots；正常輸出與 corrupted `StepFailure`；自有 sentinel `AUDIT34_SECRET_ALPHA` | 70 組中仍合法者依正常語義回傳，其餘 fail closed；十個缺 slot 的 UnderstandOutput 均 `invalid_output`。缺 `step`／`reason` 的 StepFailure 為 `AttributeError`，見 N-34-01。四種無效參數錯誤皆不含 sentinel，args／cause／context 不回顯；未驗證代號／place 的 repr 則回顯，見 R1-34-02 |
| P-6 | inline：一般 duplicate via 的直接指向及未指定 place；正常 constructor 建立的 `ref_id='turnaround'` 詞彙與追問回覆；加油 origin／端點 | duplicate 直接指向 → `invalid_output`；要建重複選項 → `ValueError`（QDA-34-02／03）；合法 `turnaround` 途經地標被排到折返點（R1-34-01）。origin planner 明確拋錯；位置 0／n 的 refuel 均明確拋錯；沒有默默省略加油休息 |
| P-7 | inline：四次各自 `subprocess.run([sys.executable, '-I', '-c', code])`，只顯式加入本 worktree `src`；各匯入 types／profile／understand／breaks；檢查目標 `__file__` 與全體 `sys.modules` | 每個模組 **isolated=1、source_in_worktree=True、forbidden_count=0**。禁止清單含 anthropic、openai、httpx、requests、urllib3、aiohttp、urllib.request、http.client、socket、ssl、experiments、planner.llm 及子模組 |

P-1～P-6 在載入測試 helper 前即將 `socket.socket.connect`、`socket.create_connection` 改為拋出 `AUDIT_NETWORK_FORBIDDEN` 的函式，未建立任何真實 client。P-7 用全新 isolation 子行程；AST 與實際 loaded modules 均沒有請求端模組。pytest 的 E-4 fixture 同樣封鎖兩個 socket 入口，並以假的 `anthropic` module／計數器驗證 client 建立；計數器自我測試建立的是 fake，非真的 SDK client。沒有網路、API 或 LLM 呼叫。

## 4. Findings

### R1-34-01 — High／blocking：合法途經地標代號 `turnaround` 使休息被默默搬到折返點

**契約依據：** PD-VOC 只要求 ref_id 樣式與唯一性，沒有保留 `turnaround` 字串；CQ-4／CQ-8 的選項必須對回騎士選的地點；BR-1 與 SPEC-001 §4.1 規則 5／9 要求途經點休息對到其 waypoint，不能移往別處；H-4 §3.4(5)。

**證據：** `understand.py:318` 的選項值原本保留 `('via', ref_id)` 與 `('turnaround', TURNAROUND)`，但 `understand.py:539` 僅取 `answer[1]`，丟掉類別。`breaks.py:159` 隨後把任何 `br.place == 'turnaround'` 都排到 turnaround checkpoint。`profile.py:52`、`:117` 的正常建構／唯一性檢查接受此地標代號。

P-6 以正常 public constructors 建立下列資料，未使用 object mutation：

```python
v = PlaceVocabulary((
    PlaceOption('turnaround', 'landmark', 'Synthetic waypoint'),
    PlaceOption('DEST', 'landmark', 'Synthetic destination'),
))
# UnderstandOutput：origin 為既有 Profile anchor；destination = DEST；
# via = (PlaceChoice('turnaround'),)；round_trip；
# 一筆 place=None、duration_min=20、source_text='AUDIT34_REQUEST' 的需求。
# 表單 free_text='AUDIT34_REQUEST'，所有 constructor 與 check_form 均通過。
c = interpret(output, form=form, vocabulary=v, profile=profile, request_id='REQ-1')
assert plan.validate_plan_response(c.request) == []
u = apply_answers(c.pending, {0: 'Synthetic waypoint', 1: texts.TX_OPT_OUTBOUND})
# 使用新測試中 ROUND 的合成目錄：waypoint 在 3／5，turnaround 在 4。
placed = map_rider_breaks(u.break_requests, u.route_request, route, checkpoints)
```

實際輸出：

```text
SELECTED_VIA turnaround
REQUEST [('turnaround', 'outbound', 1200)]
PLACED_KIND ['turnaround']
EXPECTED_KIND waypoint
```

這不是 Planner 對自然語言理解錯誤：騎士已在確定性的追問選了途經地標，程式仍改成另一個檢查點，也沒有 BreakBlocked／invalid_output。一般代號的現有測試及矩陣不會抓到這條路徑。

**Required fix：** 保留並驗證所選 via 與 symbolic turnaround 的區別，讓此合法輸入排到所選 waypoint；若現有型別無法無歧義表達，先明確 fail closed 並 route DA，不能在不知會騎士的情況下選折返點。補一個正常 constructor → clarification → answers → checkpoint mapping 的 regression。若修正方案需要新增保留代號或收窄 PD-VOC，必須由 DA 裁決，reviewer 不自行加入該限制。Owner：PLN-2 Executor；涉及型別契約時 required authority = Design Authority。H-4 blocking 的任何 deferral 另須 DA 明確確認。

### R1-34-02 — Medium／blocking：未驗證 Planner 欄位可把原文帶進 diagnostic repr

**契約依據：** 本次 dispatch 指定 DD-CON-2 的 sentinel 檢查含 repr、exception args／chain；原文與引文應只在契約指定的資料／固定 UI 模板中出現，不能藉 diagnostic representation 回顯。這項 finding 不要求移除 CQ／TX 規定的引文，也不主張已發生真實私有資料外洩。

**證據：** `types.py:229`／`:240`／`:253`／`:284` 使用 dataclass 自動 repr。`source_text`、`route_text` 等雖有 `repr=False`，但 `PlannerBreakRequest.place`、PlaceChoice／DestinationChoice 的原始 ref_id 仍可包含 Planner 複製的行程描述；UN-1／UN-6 驗證前就能被 repr 輸出。UNDERSTAND 的 `place` 明確允許任意字串，不限已驗證代號。

```python
s = 'AUDIT34_SECRET_ALPHA'  # reviewer 自建合成 sentinel
b = PlannerBreakRequest(place=s, direction=None, duration_min=20, source_text=s)
assert s in repr(b)  # 實際 True
assert s in repr(PlaceChoice(s))  # True
# 把該 PlaceChoice 放入 origin／via 後，UnderstandOutput 的巢狀 repr 仍含 s。
```

P-5 輸出 `REPR_ECHO place True`、`origin True`、`via True`，而 `source False`、`quote False`。現有 `test_errors_and_reprs_do_not_echo_the_trip_description_or_values`（`:1328`）只將 sentinel 放入已隱藏的 quote 欄位，沒有覆蓋這些未驗證欄位。

**Required fix：** 使 Planner 輸入／輸出與中間需求的 diagnostic repr 不呈現未驗證的 payload 字串（可用 `repr=False` 或固定摘要），保留真正業務資料與必要模板引文。新增 place、origin／via／destination 的 sentinel regression，連同現有 args／chain 檢查。Owner：PLN-2 Executor。此為合成探測的回顯風險，沒有實際外洩主張，沒有新增 H-2 事實判定。

### R1-34-03 — Medium／blocking：required E-1 full-suite gate 在本次 subject／worktree 未通過

**契約依據：** §6.0 E-1 與 OC-1 AB-13 要求 full pytest 全數通過；治理 §3.8／orch-default P3 不允許以部分測試或 disposition 把 failed gate 記為 PASS。

**證據：** G-4／G-5 均為 **5 failed, 9181 passed**。失敗是 `tests/test_planner_pln2.py:1474`，五個參數為 types.py、profile.py、understand.py、breaks.py 與測試檔本身。G-8 證明 Git index/blob 為 LF、此 checkout 為 CRLF，且 `core.autocrlf=true`；因此不能說提交內容含 CRLF，也不能把 Executor 在另一個工作目錄的 `9186 passed` 當作本次 gate 結果。175 個功能案例通過亦不消除此失敗。

**Required fix／closure evidence：** 由 dispatcher／Executor 在合格、受控的 subject checkout 解決 LF 測試與 checkout 的不相容並重跑兩個指定 full-suite commands，提供 subject／環境識別與全通過輸出。可以先修正 dedicated-worktree 的準備方式而不改產品；若要改測試以檢查 canonical Git bytes，須在本票合法修正範圍內做並保留原驗證目的。不要跳過／刪掉檢查或把此 run 改報 PASS；需要改範圍外設定時依契約 route DA。本 reviewer 因唯讀限制未正規化任何既有檔案。Owner：dispatcher／PLN-2 Executor。這是可重現的 gate／環境相容性阻擋，不是已證實的產品邏輯缺陷。

### N-34-01 — Low／non-blocking：缺 slot 的 injected StepFailure 會逸出 AttributeError

**證據：** `understand.py:360`–`:366` 重建 StepFailure，但只捕捉 TypeError／ValueError。`object.__delattr__(StepFailure('understand', 'refusal'), 'reason')` 或刪 `step`，再交給 interpret，得到 `AttributeError`，而非 invalid_output；相較之下，缺十個任一 slot 的 UnderstandOutput 都回到 invalid_output（P-5）。

**影響判定：** 需要繞過正常 frozen constructor 才會產生；此錯誤沒有回傳可用計畫、沒有忽略已排的需求、沒有 sentinel 回顯，仍為 fail closed 的明確錯誤。因此不把它升格為 H-4 fail-open 或阻擋本 cycle；正常 raw dict／錯型別／被改壞 enum／長度均已正確拒絕。

**Required fix／disposition：** tracked robustness follow-up；Owner：PLN-2 Executor，Orchestrator 傳遞。若要宣稱所有 malformed injected output 都一律 invalid_output，應包含缺欄位的 StepFailure，補受控捕捉與 regression；不要求為此新增 audit round。不能把未修正現況描述成已達成該強保證。

## 5. Issue #34／§6.2 的逐條 AC 核對

下列「通過」僅指列出的本票行為／合成 evidence，不代表 required full-suite gate 或整票 PASS。

| AC | 程式與測試 evidence | Reviewer 判斷 |
| --- | --- | --- |
| (1) UN-1／UN-2 每種不合格 | `understand.py:217`–`:271`、`:360`–`:374`；`test_ac1_un1_every_kind_of_code_error_is_invalid_output`、anchor 缺失／GPX cases、`test_ac1_un2_every_quote_field_that_is_not_a_substring_is_invalid_output`、before-NFKC／no-description cases、malformed-output tests | 各種未知代號、錯 kind、錯 road entry、非逐字／空引文都為 invalid_output；P-4／P-5 補查。正常與不合格 UnderstandOutput 路徑通過；StepFailure 缺 slot 的例外另列 N-34-01 |
| (2) S19、UN-3、TX-CONFLICT | `_places` 從 vocabulary／anchor 填 kind／name；`interpret` 採 form trip_type；`_conflicts` 用 plan.texts。測試 `test_ac2_s19_*`、`test_ac2_un3_*`、`test_ac2_other_conflicts_use_tx_conflict_with_the_field_label` | route refs 來源與表單優先通過；有 Planner quote 的真實差異產生逐字 TX-CONFLICT，沒有自猜 quote。turnaround 代號與 break mapping 的整合缺陷見 R1-34-01，不是未知 ref_id 放行 |
| (3) UN-4／5／7 | GPX 清掉地點／via、route_text 產生 GPX conflict；UN-5 route error；UN-7 每筆 TX-REFUEL-UNSUPPORTED。`test_ac3_un4_*`、`test_ac3_un5_*`、`test_ac3_un7_*` | 各獨立情形通過；GPX 休息只可對 turnaround。UN-5＋UN-7 同時成立的結果選擇未由契約明定，交 QDA-34-01 |
| (4) S18、CQ-1～3 | `_start_question`、`_entry_question`、`_trip_question`；`test_ac4_s18_topics_are_the_five_values_and_options_come_from_the_vocabulary_or_profile`、without-anchor case；所有 clar helper 與 P-1 呼叫 CON-2 | 五 topic、anchor／landmark 起點、road entries 來源均通過；同名字串不可作答的配置交 QDA-34-03 |
| (5) S46～52、S65～67、S82／83／85 的本票部分 | `test_ac5_s46_*`、`s47_*`、`s48_*`、`s49_*`、`s50_*`、`s52_*`、`s65_*`、`s66_s67_*`、`s82_*`、`s83_*`、`s85_*`；P-1／P-2 | 一般代號的方向對應／一次追問／取消／無 keyword 推斷通過。S50 沒有折返點選項；S52 沒 break requests 不加休息追問（CQ-7 缺設定題依契約獨立成立）。**完整地點對應保證 FAIL：R1-34-01**。S51／S84 的 replanning 保留及 eta_typ 納入長度按分工留 PLN-4／PLN-3，未冒稱已驗證 |
| (6) CQ-8 | `apply_answers`；`test_ac6_cq8_*`、pending 不變測試；P-1 | 取消只作用於該筆、rest_policy 保持；缺必答起點／entry／trip／duration／defaults 為固定 ValueError；缺必要 place／round-trip direction 為逐筆 U-12 BreakBlocked，逐字比對通過。單向 direction 的條件及取消仍需答 duration，見 §7 C-10／11 |
| (7) BR-1～5、TI-RTE-PLN-2 | `map_rider_breaks`、`refuel_breaks`；`test_ac7_br1_*`、`br2_*`、`br3_*`、`br5_*`；P-2／P-6 | position 0／n 皆 BreakBlocked、沒有搬到鄰點；合併秒數相加、free_text 優先、purpose rest 正確；去／回 via 序列通過。**合法代號 collision 造成默默搬移，R1-34-01 blocking**。planner-origin refuel／端點 refuel 的契約交界見 §7 |
| (8) AR-1／2／3、S25／41／82 | `arrange_round0`；`test_ac8_s25_*`、`s41_*`、三個 reset tests、unknown／bad ETA／compute_eta integration／no-checkpoint／copy tests；P-3 | 200 組 oracle、確定性、origin rider_profile、位置條件、三種 reset、沒有任何 rider break 才排 defaults、none 不排、缺設定走 CQ-7 均有 evidence；只有 round0 函式組成 defaults。**「ETA 未知時不排」與獨立折返點預設休息的適用範圍尚待 DA：QDA-34-05，不能整項無條件標 PASS** |
| (9) E-4／E-8／E-9 | E-4 guard 及 counter 自我測試；每個 ClarificationRequest 由 CON-2 驗證、`test_e8_understood_and_arranged_breaks_fit_a_plan_result`；四個 AST、既有 package／runtime isolation、CL-PLN-11 per-module isolation；P-7 | 隔離與新測試 fixture 通過；新測試載入的是 fake client，沒有 SDK construction。PLN-2 不組裝 PlanResult，合成 CON-2 result 是介面相容證據，非 PLN-6 完成證據。E-1 gate 失敗另列 R1-34-03 |
| R-29-PLN2-1 | `_quote_ok` 呼叫三個 plan predicates；五欄 `/b` 測試與 P-4；座標／GPX 子引文測試 | 通過，沒有 local reimplementation；不能只驗證整段描述而忽略子引文 |
| R-33-PLN2-1 | `test_r33_pln2_1_a_zero_width_quote_is_judged_by_the_original_un2a`；`_quote_ok` | 通過：原始定義判斷引文本身；零寬字元拿掉才變路徑的 quote 未另加 stripped view。這不是要求重開 PLN-1 GD-7 |
| PD-PRO／VOC／IO／INJ、TL-1～5 | `test_pd_pro_*`、`test_pd_voc_*`、`test_pd_io_*`、`test_pd_inj_*`、`test_tl1_*`～`tl5_*`；types／profile 原始碼 | frozen dataclass、必要欄位無自行預設、有限正數／整數、唯一 ref、protocol、RP-7／LM-9 欄位、Evidence ID 與 snapshot 禁 live_api 均有相應檢查。Rule3 evaluate 必填，沒有預設假判定。不是來源 API 或真實資料驗證 |

CL-PLN-11 的顯式 `src` 注入仍證明所需 claim：`-I` 確實關閉環境 PYTHONPATH／user-site 等自動路徑來源，唯一額外路徑由子行程明確加入這個 subject 的 src，P-7 又驗證 `__file__` 在此 worktree。它證明的是**指定原始碼的 dependency/import isolation**，不證明已安裝 distribution、wheel packaging 或裸 `python -I` 能在完全不指定 source 的情況找到未安裝套件；契約沒有把後三者列為本票 AC。

## 6. H-4 minimum audit 與共同規則

本票的 H-4 是休息需求對應／排入。已查缺 place、缺 direction、缺 duration、未知 trip type、無 route destination、unresolved name、無法對應、起終端、重複地標、合併、取消、unknown／損壞 ETA、malformed Planner output；一般代號的每條路徑為保留／放置、明確取消、追問、BreakBlocked、invalid_output 或明確錯誤。**R1-34-01 是這個保證的反例，不能以一般案例全部通過將 H-4 標 PASS。**

規則 1–5 判定、candidate status／排序、規則 5 顯示關卡、路線採用／外部來源逾時的實作不在 PLN-2：本票只定義輸入型別與 protocol，沒有讓 Planner 改寫狀態的執行路徑；不把這些未實作的流程記為已通過 minimum audit。適用部分的缺漏／失敗確實沒有補出路線或數字。N-34-01 是明確錯誤，沒有轉成 PASS。

E-2：逐項 mapping 已在 §5 以原始碼與測試重核。E-3：新增 fixture 是正常 constructor 建立的合成地名、代號、時間、座標、路線與 pace rows；沒有真實騎乘軌跡／住址。E-5：範圍如 G-2／G-3。E-6：本節即 H-4 independent checks。E-7：讀碼及 `test_e7_wording` 通過；mock／scripted 結果沒有被此 record 當成實際 LLM、AB-1／AB-9、E1 Lite 或 E2 表現。E-8／E-9 如 §5。DD-CON-2 的正常 exception args／chain 檢查通過，但 diagnostic repr 仍有 R1-34-02。

契約要求逐字的 U-12、TX-BREAK-ENDPOINT、TX-CONFLICT／GPX、TX-REFUEL-UNSUPPORTED 本來就含指定引文；這些業務訊息的逐字生成是 AC，不把它們錯當成 exception diagnostic，也不提出「移除所有合法模板引文」的要求。

## 7. Executor concerns C-1～C-15 的獨立處置與 DA routing

契約語義不足依治理 §2.4／reviewer definition 列 **routing signal，並非 implementation blocking finding**。它們不能由 reviewer 選定產品語義。Owner 均列出，Orchestrator 負責把問題連同本 record 交適當 authority。

| Concern | 判定／precise question／disposition |
| --- | --- |
| C-1 | **QDA-34-01，required authority = DA。** UN-5 只明定優先於追問，未明定優先於 UN-7。當無 GPX、unresolved／缺 destination 且有 refuel_requests 時，應先回 route_error、RefuelUnsupported，或要呈現兩類限制？現況依 UN 編號選前者，均沒有計畫，沒有 fail-open；`test_un5_comes_before_un7_in_the_un_order` 只能證明實作，不能建立優先序契約。Owner DA |
| C-2 | **QDA-34-02，required authority = DA。** via 重複同一 ref_id 時，現有 BreakRequest 無 occurrence index：可否把直接指向該地標的休息判 invalid_output？未指地點而要問選項時又為 ValueError，兩者應如何統一呈現？不要要求 Executor 猜第幾次或自創欄位。P-6 證實目前沒有 silent omission。Owner DA；若改規格需相應 derivation |
| C-3 | **QDA-34-03，required authority = DA。** PD-VOC 只規定 ref_id 唯一，CQ-8 卻以選項字串作 key。可否在 G-KB／Profile 增加選項名稱不重複且不碰固定選項的條件，或應在 PLN 端消歧？同名／固定選項碰撞的 ValueError 應由 PLN-6 以何種固定結果呈現？現況拒絕無法作答題目是 fail closed，但不能宣稱所有合法 vocabulary 都可完成追問。Owner DA，G-KB／G-APP／PLN-6 知悉 |
| C-4 | **在當前 v1 邊界內；條件式 DA 問題。** UN-7／W-PLN-ACQ 使第一次規劃沒有 planner-origin refuel。拒絕不能表達為 BreakArrangement origin 的 planner，不會默默丟掉休息；本票不必擴充 enum。未來 W-PLN-ACQ 啟用前，DA 必須回答「BR-5 的 same origin 與 BreakArrangement 不含 planner 如何相容？」Owner DA（W-PLN-ACQ）；不得由 PLN-4／5 偷改 CON |
| C-5 | **現況明確拒絕符合位置限制；QDA-34-04 交 DA 處理跨票接線。** RP-3 add_refuel 沒有排除 0／n，而契約 4 的加油休息不允許；PLN-4 應在提案合法性階段拒絕端點加油，還是由哪個固定失敗結果承接 BR-5 ValueError？本票沒有移位或無休息的 refuel 產出；不能將此 gap 默默留到執行時才猜。Owner DA，PLN-4 Executor 知悉 |
| C-6 | **在契約內。** UN-5 明文允許 destination null、unresolved 空；保留空 tuple 沒有自創地名。AS-8 以空清單組模板可能不好讀，但文字變更屬 DA／G-DOC，非 PLN-2 的補字權限。Owner PLN-6／DA，作已知 UI 限制傳遞，不是本票修正要求 |
| C-7 | **在契約內，HOW。** ReplanInput／Candidate／Checkpoint／Break／RefuelStop／Change、ExplainInput 的名稱對應 RP-7／LM-9 內容；沒有多一份 rival 定義，沒有把 raw route geometry 塞入 Planner schema。R-34-PLN45-1 已使這些欄位對 PLN-4／5 binding；不需 reviewer 再作設計決定。Owner Orchestrator 傳遞；未來需要改欄位才 route DA |
| C-8 | **在契約內。** UN-3 明定 form 與 Planner 不同才依 Planner 提供的 quote 產生 trip_type notice；同值或 form 無值不冒稱表單勝出。`test_ac2_un3_no_notice_without_the_planners_quote_or_without_a_difference` 與採值路徑一致，不需再要求 DA 確認同一文字 |
| C-9 | **QDA-34-05，required authority = DA。** AR-1 把不需時間累計的折返點一次與 AR-2 walk 分開，AR-2 unknown 不排；但 §6.2 AC(8) 寫「ETA 未知時不排」沒有明列例外。這一句是只限制 AR-2 累計安排，還是也禁止 AR-1 折返點 default？目前 unknown round-trip 有一筆 rider_profile turnaround break，測試 `test_ac8_eta_unknown_places_no_accumulated_default_break` 明確固定這點。兩處文字有可辨識的語義張力，不能由 reviewer 選一處忽略另一處。Owner DA |
| C-10 | **在契約內。** SPEC-001 規則 3、S85 與題目文字明定 direction 只在選來回時需要回答；回覆單向不使用方向，不答方向也不應變成新的阻擋。CQ-8 對「未答」的讀法依這個明文條件，不是 Executor 新增例外。取消按鈕仍取消該筆，與 S49 相容。Owner G-APP 知悉 |
| C-11 | **在契約內，UX 已知限制。** CQ-8 明文列 CQ-6 無回答為 ValueError，沒有取消後可免答的例外；現況先驗證必答題，符合字面。若要取消後免答 duration，是 DA 的變更，不是 reviewer 可要求的修正。Owner G-APP；需要改善時 DA |
| C-12 | **在契約內。** SPEC-CON TB-5 與 SPEC-PLN AS-6 的規則 3 來源是 EV-FORECAST；本票檢查該 ID、並讓 evaluate 必填，沒有實作或假稱 W-VAL-R3。Owner W-VAL-R3／DA，僅傳遞 |
| C-13 | **已由 CL-PLN-10／11 裁決。** package 不加重匯入；新子模組個別證明隔離，既有 PLN-1 測試未改、仍通過。worklog §15.2 的更新已解決原 §12 的歷史 BLOCKED 描述，不把舊狀態當作未解 finding。Owner Orchestrator 傳遞 R-34-PLN-1／PLN6-1 |
| C-14 | **在契約內。** PD-INJ 明定 snapshot 是依 route.snapshot_id 載入的內容；建構時核對 ID 不改 routing 接口，也沒有要求讀取其他檔案。正常情形與 mismatch regression 均通過 |
| C-15 | **在契約內，HOW。** 題號採 ClarificationRequest.questions 的 0-based 位置，符合以序號對答案的介面；docstring 已明寫，型別／範圍有檢查。Owner G-APP，照此傳值即可 |

R1-34-01 與 C-2／C-3 不同：前者在一個正常、名稱不重複的 vocabulary 中已發生**騎士選定後仍被移位**，有明確 invariant 反例；後兩者是現有表示法不足而明確拒絕，故以 routing signal 處理。

## 8. NOT VERIFIED／NOT RUN 與 required authority

| ID | 項目／理由 | Required authority／後續 |
| --- | --- | --- |
| NV-34-01 | 當次 Primary thread 的精確 model／effort、全程 binding、存取紀錄、self-written artifact 原樣轉錄尚未在此 subject 的 run record 有事件；不能引用其他 R1／R2 的事件冒充 | **dispatcher／Orchestrator** 依 Bindings §3.3 核對並新增本次 dispatch 事件；若 mapping 不合格，依 Bindings 修復／替代。本 record 不能自行豁免該條件 |
| NV-34-02 | Executor 後續測試補證 assignment（事件 61–63）的完整 binding 及 52 個突變／後續敏感度試驗未由 reviewer 重新執行；本次使用自己的原始碼檢查與 probes，不採信為 formal audit evidence | **Orchestrator** 核對完整 assignment；突變宣稱由 Executor 提供原 evidence。未把 mutation 重跑新增為 AC |
| NV-34-03 | 真實騎乘／holdout、真實詞彙表／Profile、凍結產物內容、實際外部來源與實際 LLM 行為未驗證；本票不需這些資料，且未授權取得 | **acceptor**（私有資料明確路徑授權、API 額度／憑證與用途），再依既定 work item 執行。本次沒有嘗試取得 |
| NV-34-04 | PLN-3 的 ETA 含休息、PLN-4 每輪保留、PLN-5 prompt／client、PLN-6 結果／入口／錯誤收斂是本票 exclusions；只驗證本票型別與介面相容 | 對應 Ticket Executor 與後續 SPEC-PLN SIA；不能把本 record 改標為 SIA 或整個 AB-2／AB-13 completion |
| NV-34-05 | QDA-34-01～05 尚無本次問題的 DA ruling，尤其 AC(8) unknown ETA 的適用範圍 | **Design Authority**；Orchestrator 依 §7 傳遞問題，不由 reviewer 裁決或擴張 Must |

Required E-1 gate 是**已執行而 FAIL**（R1-34-03），不是 NOT RUN。真實 LLM、E1 Lite／E2 與 private-data checks 沒有執行，亦沒有以本票合成測試代替。整票結案須待 blocking fixes／適用 verification、routing dispositions，以及 dispatcher 的 binding 證據到位；本 reviewer 未修改任何受審產物來完成這些後續工作。

Verdict: BLOCKING
