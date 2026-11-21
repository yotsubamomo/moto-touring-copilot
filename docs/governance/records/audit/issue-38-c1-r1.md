# Issue #38（SPEC-PLN PLN-6）— R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.6、§7、§8、§9.2、§12、§13）→ Issue #38；另含本次 dispatch 指定的 R-29／30／32／34／35／36／37-PLN6 follow-ups、前票 carried items、SPEC-CON／SPEC-VAL／SPEC-001 的被引用條款 |
| Issue identity | 以派工 pack 的 verbatim body 為準；pack 提供的 UTF-8 SHA-256：`1997a5c900774d07b116a5bd573d550223b945ba2160f52b5bb4ec0e13a12d13`。沒有查詢 GitHub |
| Subject | 專用 worktree `C:\Users\yotsu\AppData\Local\Temp\cx38r1`，detached HEAD `71a99183143aec442033eecbb4ec6d3a5c8d4bb5` |
| BASE | `2114d88526b9fce8af414b5229350c7b37abfb01`（`2114d88`） |
| Implementation | `1f938f2`；`71a9918` 僅新增 worklog；BASE 以前的 Orchestrator records 不算本次 implementation delta |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex） |
| 日期 | 2026-11-21 |
| 風險 | H-4、H-2、H-3；依 `decision-20261117-high-risk-categories.md` §5 核對 |

## 1. Independence 與 model evidence

| Assurance | 本次的滿足方式與限制 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread；未繼承 Executor 對話。自行讀 contract、完整新模組、測試、git 歷史及 worklog；worklog 的 PASS、concerns 與 mutation 敘述都當成待驗證主張。本次沒有委派 subagent |
| Verifiable binding | 依 Bindings m3 §3.3 O-6，由 **dispatcher** 核對本次 rollout 的全部 `(model, effort, sandbox)` 與存取紀錄，寫入 `docs/governance/records/run/run-20261120-oc1-run4.md` 的 **#38 R1 dispatch／return 事件**。這是本 record 的 binding evidence 引用位置。受審 HEAD 的 run record §6 目前只到事件 **97**（第 206 行，#38 Executor dispatch），**尚無本次 R1 事件及其編號**，所以不虛構事件號或宣稱已核對；見 NV-38-R1-BIND。Qualification 已由 Bindings §8.2 #7 記錄通過，但不取代當次 binding 核對 |
| Autonomous access | 自行在本 worktree 讀原始檔、diff、歷史，執行完整測試、AST、isolated import 與自製合成 probes；不限於 Executor 選取的 evidence。沒有讀取 worktree 外路徑、私人資料、憑證，沒有網路、API 或 GitHub 呼叫 |
| Self-written record | 本檔由本 reviewer 自行新增；沒有修改實作、測試、contract 或其他 record，沒有 stage／commit。Dispatcher 仍須核對只有本檔新增、原樣保存及 SHA-256，依 Bindings §3.3 完成作者與轉錄證據 |
| Models／diversity | Executor：run record §6 **事件 97** 宣告 `gov-executor`、`claude-opus-5-5`／`high`，agentId `ac7d03189e61f4a52`；該 subject 尚未收錄其完成後的全程觀測核對。Primary：本次為 **Codex**；實際 model ID／effort／turn 數須由上述本次 R1 事件的 rollout evidence 證實，不能把 qualification 的 `gpt-6.1-sol` 當成當次觀測。**no model diversity claim**。不以 Planner 的 `claude-sonnet-5-5` 設定當作 Executor 或 reviewer model |

本次沒有存取外部 rollout 路徑來補證據。當次 binding／原樣轉錄的有效性仍是 dispatcher 的採用 gate；本 record 不替 dispatcher 自我認證。

## 2. Review scope 與實際執行的檢查

讀取 `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3；治理本文 §2.3、§2.4、§3.8、§4.1–§4.7，impl-default v2 §6–§7 與 orch-default v2.2 的 binding／completion／subject 規則。另查閱 OC-1、SPEC-PLN 及所引用的 SPEC-CON、SPEC-VAL、SPEC-001／resolution 條目、指定 decision records 的適用決定、#33–#37 的交接項目、#38 worklog、現有 planner／routing／plan 的相關程式。搜尋均指定明確檔案或 `docs/`、`src/`、`tests/`、`app/` 路徑。

### 2.1 Commands 與結果

| ID | 指令／方法 | 實際結果 |
| --- | --- | --- |
| CK-1 | `git status --short`、`git rev-parse HEAD`、`git rev-parse 2114d88`、`git log --oneline -8` | 審查開始乾淨；SHA 與 pack 相符。沒有切換分支或改 git 狀態 |
| CK-2 | `git diff --stat 2114d88..71a9918`、`git diff --name-only 2114d88..71a9918`、`git diff --numstat 2114d88..71a9918`、`git log --format='%h %s' 2114d88..71a9918`；對照完整新檔 | 恰好 4 個新增檔、3502 insertions、0 deletions，見下表。只有 implementation 與 worklog 兩個 commits |
| CK-3 | `git diff --check 2114d88..71a9918` | exit 0，無輸出 |
| CK-4 | `python -m pytest -q` | exit 0：**`10110 passed in 373.59s (0:06:13)`** |
| CK-5 | `python -m pytest -q -rxX` | exit 0：**`10110 passed in 376.70s (0:06:16)`**；沒有 xfail／xpass／skip 摘要 |
| CK-6 | `rg -n 'xfail\|skipif\|pytest\.skip\|mark\.skip\|expectedFailure\|skipUnless\|skipIf' tests/`；另以 Python AST 掃描 `tests/**/*.py` 的 skip／skipif／xfail 及 unittest skip／expectedFailure | 無命中，AST 清單 `[]`。沒有以 xfail／skip 掩蓋失敗 |
| CK-7 | `python -`：由 freeze-preparation §1.2 擷取 16 個 FM-6 `.py` 路徑，再執行 `git diff --name-only 2114d88..71a9918 -- <16 paths> experiments/e1_lite/ANALYSIS_PLAN.md` | 擷取數 **16**；diff 為空。沒有執行該處任何腳本；沒有重跑真實凍結 |
| CK-8 | `python -`：AST 掃描 `src/`、`app/` 全部 65 個 `.py`，找 `anthropic` imports 與 `SpendAuthorization(...)` calls | `anthropic imports outside planner/llm: []`；`SpendAuthorization calls src/app: []`。類別定義與型別引用不當成建立授權 |
| CK-9 | `python -I -c <將本 worktree/src 加入 sys.path；import module；核對 sys.modules>`，module 分別為 `moto_copilot.planner`、`.assemble`、`.run` | 三次 exit 0、`isolated=1`、`bad=[]`：無 anthropic、openai、planner.llm、HTTP 請求端模組或 experiments。新模組 AST／I/O 隔離測試也由兩次 full suite 實跑通過 |
| CK-10 | `python -` 合成 probes（PB-1～PB-4，下節）；每份 script 在 import helper 前將 `socket.socket.connect`、`socket.create_connection` 換成拒絕函式 | 使用 PATH 的 python；沒有 API client、網路或新增 probe 檔案。自製錯誤 probe 重現兩項 blocking findings |
| CK-11 | `python -` 的 `Path(sys.executable).is_relative_to(Path.cwd())` 與新模組 SHA-256 | interpreter 在本 worktree：`True`。未更換 interpreter、未覆寫 `PYTEST_DEBUG_TEMPROOT`。`assemble.py`：`2130af70075e1243c236cd8659c35a3a0ffd86101a96a228c66e84ce1eca15ea`；`run.py`：`a1c6d78630bb7bb5af5786ec38b1d10ff0f992031549b5cfcbdf45d9da62c590` |

CK-2 的完整變更集合：

| 路徑 | 新增／刪除行數 |
| --- | --- |
| `docs/governance/records/worklog/issue-38.md` | 466／0 |
| `src/moto_copilot/planner/assemble.py` | 688／0 |
| `src/moto_copilot/planner/run.py` | 577／0 |
| `tests/test_integration_pln.py` | 1771／0 |

因此 `planner/__init__.py`、`planner/llm/*`、PLN-1～PLN-5、其他 package、既有測試與 FM-6／分析計畫都未變更。對 freeze 的結論限於本次 delta；沒有對私人凍結產物作真實資料驗證。

### 2.2 自製 probes 與解讀

以 `python -` 執行記憶體 script；`sys.path[:0] = ['src', 'tests']`，借用測試的純合成幾何、配速表與 `LlmPlanner(ScriptedTransport)`。GPX bytes 由 `eng.gpx(rte.OUT + rte.GPX_BACK)` 在記憶體產生，沒有開啟任何 GPX 檔案。各組的新輸出與 sentinel 由 reviewer 選定。

| ID | 實際 probe | 結果 |
| --- | --- | --- |
| PB-1 H-4 | 與 baseline 相比，EXPLAIN 依序聲稱 `FEASIBLE`、`INFEASIBLE`、`CONDITIONAL`、`route_error`、`output_validation_error`，另加 `23:58`、`999876 minutes`、`台 987654 線` | 狀態字眼可以 attached，但 `result_kind`、全部 `candidates`（含 rule_results）、`replan_rounds`、推薦、route、evaluation 完全相同；無來源數值／道路文字 rejected。每次 2 transport calls，所送 JSON 通過真正的 `outgoing_problem`、`serialized_problem` |
| PB-1a 規則 5 | 模板附加 `987654 minutes`；另在記憶體暫時替換 checker，使第三次檢查回 FAIL，之後還原 | 不合格模板：`passed=False`、explanation None、0 EXPLAIN、1 log。第三次 FAIL：`passed=False`、explanation None、恰好三次檢查。沒有落盤修改 checker |
| PB-1b CL-PLN-4 | road_names 為 `330/1/00/84.0`、`2/6.1/16/57`，以及 `bad 123 km` | 前兩組按原名列出、模板 PASS；最後一組 S3、EXPLAIN road_names 空，模板仍 PASS |
| PB-2 H-2 表單／詞彙 | free_text 的 `.gpx`、路徑、座標對；`start_fuel_pct=12.987654`；詞彙名稱的座標對、`.gpx`、路徑、`1.987654` | 前三種表單文字 FormBlocked、0 calls；高精度油量與四種詞彙名稱 PlannerUnavailable、0 calls |
| PB-2a 工具輸出 | 在已建構的合成 dusk evidence 中注入座標對、`tool.gpx`、`/synthetic/tool`；另測單個高精度數值 | 前三者 AS-7 的 V-9 擋下整個結果，例外只有 V-ID，sentinel 不在任何 transport input。單個高精度數值沒有觸發 V-9（V-9 只掃座標對、GPX、路徑），也沒有送給 transport；不把 LM-6 的數值限制擴寫成 V-9 |
| PB-2b C-14 | EXPLAIN `audit.gpx`、`/synthetic/private`、`24.123, 120.456` | 前兩者通過規則 5 後被 V-9 拒絕，PlanResultInvalid 無 chain、無回顯；座標文字先被規則 5 rejected，合格模板照常回傳 |
| PB-3 DD-CON-2 | 不合格 pace built_at、未知 keyword、在處理 sentinel 例外時呼叫新公開 constructor／setter | 六個重現全部成立，詳 findings；既有測試沒有涵蓋這些出口 |
| PB-4 靜態與隔離 | CK-7～CK-9；檢查 `run.py`／`assemble.py` 不匯入 pace、llm，沒有直接 `compute_eta` | 通過；AR-2 只呼叫 `guarded_eta`，候選經 `plan_rounds`／`evaluate_round` |

Probe 開發過程有三次 script exit 1：一開始錯把「規則 5 已 rejected 的座標文字」預期為 V-9 exception；一次在 evidence constructor 就被現有驗證擋下；一次把不在字串開頭的路徑也當成 V-9 的 starts_like_path。這些是 probe 預期／配置錯誤，已按契約修正並重跑上述實際案例；不列為 implementation findings，也不以未執行到的斷言作證。

## 3. Blocking findings

### R1-38-01 — 公開錯誤訊息仍會回顯輸入

- **Severity：High；blocking。Owner：#38 Executor。**
- **依據：** DD-CON-2（`derivation-spec-con.md:91`）、DD-PLN-5、H-2，以及本次 dispatch 指定的「messages／exception args 不回顯值」最低檢查。這是新 PLN-6 錯誤邊界的缺陷，不重開前票。
- **證據：** `assemble.py:162`–`166` 把工具的 `built_at` 原值交給 `datetime.fromisoformat`；`assemble.py:129`–`141` 與 `run.py:132`–`144` 的 `_no_chain` 都只清除 chain，原樣再拋出 error，沒有固定錯誤訊息。`run.py:434` 在 ETA guard 前呼叫 evidence，因此不合格的 pace header 可從 `start_plan` 直接抵達這個出口。
- **獨立重現：** 以正常合成 pace table 複製 header，只將 `built_at` 換成合成 sentinel `AUDIT_SYNTH_24.1234, 120.5678 /synthetic/ride.gpx`，仍可建立 `PaceInputs`／`PlanContext`。呼叫 target-GPX 的 `start_plan` 後，1 次 UNDERSTAND，沒有 PlanResult，卻拋出 `ValueError`，`str(error)`／`error.args` 含整個 sentinel：`Invalid isoformat string: 'AUDIT_SYNTH_24.1234, 120.5678 /synthetic/ride.gpx'`。chain 已清空並不能避免這個回顯。
- **另一個同根因出口：** `start_plan(**{sentinel: None})` 在 `_no_chain` 內得到 Python 的 argument-binding TypeError，仍原樣回顯 unknown keyword。PB-3 輸出 `R1-38-01 keyword TypeError echo=True chain=False`、`R1-38-01 builtin ValueError echo=True chain=False`。
- **Required fix：** 在本票的新模組補齊固定訊息的公開錯誤邊界，處理外來／builtin 與參數綁定錯誤，保留契約要求的 configuration／program error 分類及 PlanResultInvalid 的 V-IDs，不回顯輸入、不保留原例外鏈。加入從真正 `start_plan` 出口重現不合格工具 timestamp 及 unknown keyword 的 regression checks，檢查 `str`、`repr(args)`、cause／context；不得只驗證 Outcome 或一條 explicit raise。不要以此為由改前票模組或新增 Outcome 語義。
- **影響界限：** 本次只用合成 sentinel，沒有證據顯示真實私人資料已寫入 git 或送往第三方；不主張已發生真實外洩。

### R1-38-02 — 新公開 class callable 的例外鏈未受保護

- **Severity：Medium；blocking。Owner：#38 Executor。**
- **依據：** 本次 dispatch 的 DD-CON-2 public exits 無 chain 要求；#37 carried error-boundary lessons。不是 OBS-ALT-1 的非 Exception／BaseException，也不是 OBS-ALT-2 的不存在屬性讀取或 OBS-ALT-3 的 capture_locals。
- **證據：** `_no_chain` 只裝飾新模組的頂層函式。`run.py:156` 的 `FormBlocked.__init__`、`:162`／`:184` 的 Outcome setter、`:286` 的 dataclass 生成 `PlanContext.__init__`；`assemble.py:363` 的 `Template.__setattr__` 都未清除呼叫端的 `__context__`。
- **獨立重現：** 在 `except RuntimeError(sentinel)` 內分別呼叫 `PlanContext()`、`FormBlocked(sentinel)`、對合法 `PlannerUnavailable` 的 message 賦值、對合法 `Template` 的 text 賦值。四者各拋出 TypeError／AttributeError；訊息本身固定，但 **`error.__context__` 保留完整 sentinel RuntimeError**。PB-3 四筆輸出皆為 `echo=False chain=True`。
- **Required fix：** 在不改 PLN-1～PLN-5 的前提下，把本票新公開 class 的 constructor（含 dataclass 產生的參數綁定）及顯式拒絕 mutation 的 callable 納入同一無回顯、無 chain 的錯誤邊界。測試實際 class 建構與 setter 出口，在呼叫端已有例外時檢查 `__cause__ is None`、`__context__ is None`。維持唯讀與型別錯誤行為；不要求處理非 Exception 的 BaseException、物件層級的任意操作或 traceback locals。
- **Blocking 理由：** 這是明定的隱私 invariant，可直接在新公開介面重現；目前 full suite 通過不足以證明該 invariant，不能留給 G-APP 以顯示層遮掩。

### 3.1 PB-3 的可重跑最小 script

以下就是本次六個重現最後一次執行的內容（以 PowerShell here-string pipe 給 `python -`）。只有合成資料，不建立檔案或 network client：

```python
import sys, socket
sys.path[:0] = ['src', 'tests']
def refuse(*a, **k):
    raise AssertionError('network prohibited')
socket.socket.connect = refuse
socket.create_connection = refuse
import test_integration_pln as T
from moto_copilot.planner import assemble as A, run as R
S = 'AUDIT_SYNTH_24.1234, 120.5678 /synthetic/ride.gpx'
def inspect(label, call, echo_expected, chain_expected):
    try:
        raise RuntimeError(S)
    except RuntimeError:
        try:
            call()
        except Exception as err:
            echo = S in str(err) or S in repr(err.args)
            chain = err.__context__ is not None or err.__cause__ is not None
            assert echo == echo_expected and chain == chain_expected
            if chain:
                assert S in str(err.__context__)
            print(label, type(err).__name__, 'echo='+str(echo), 'chain='+str(chain))
        else:
            raise AssertionError('expected error')
inspect('R1-38-01 keyword', lambda: R.start_plan(**{S: None}), True, False)
D = T.eng.gpx(T.rte.OUT + T.rte.GPX_BACK)
p = T.the_pace()
h = dict(p.header)
h['built_at'] = S
transport = T.ScriptedTransport(T.gpx_reply())
c = T.context(transport, resolver=T.GpxResolver(D),
              pace=T.PaceInputs(h, p.categories, p.tracks))
inspect('R1-38-01 builtin', lambda: R.start_plan(T.gpx_form(D), c), True, False)
assert len(transport.sent) == 1
inspect('R1-38-02 context-binding', lambda: R.PlanContext(), False, True)
inspect('R1-38-02 outcome-constructor', lambda: R.FormBlocked(S), False, True)
inspect('R1-38-02 outcome-assignment',
        lambda: setattr(R.PlannerUnavailable(T.texts.TX_PLANNER_UNAVAILABLE), 'message', S),
        False, True)
inspect('R1-38-02 template-assignment',
        lambda: setattr(A.Template('x', (), (), ()), 'text', S), False, True)
```

exit 0，六個預期缺陷全部重現。這是缺陷重現，不是驗收 PASS。

## 4. Issue #38／§6.6 AC(1)–(7) 核對

下表的「符合」限於列出的契約行為與實際測例；不覆蓋第 3 節的公開錯誤邊界違反，也不構成整票 PASS。

| AC | Code／tests evidence 與結果 |
| --- | --- |
| (1) SPLN-AC2 | `test_integration_pln.py:457` 的 `test_ac1_spln_ac2_clarification_then_answer_then_a_conditional_plan` 實際 start → Clarification → 回覆「回程」→ CONDITIONAL；spy 核對 PLN-1～PLN-5、routes、validator 的接線。合成配速由 `build_pace_table` 建立（`:257`），resolver 走 synthetic snapshot（`:284`）。回程 waypoint 的 1200 秒休息加入每個 candidate ETA，與無休息基準差 1200 秒；涵蓋比例獨立用 `compute_ridden_share` 比對。EXPLAIN `23:59` rejected，template／planner／final_output 三筆 log。兩次 full suite 均通過 |
| (2) 重規劃 | `:578` infeasible → 合法 add_refuel → found；`:598` 兩次後 infeasible、最後輪 representative、fail_counts、TX-ALT，verified／auto_executed 均 false。符合 |
| (2) 失敗路徑 | `:628` 評估首筆／途中失敗；`:646` AR-2 ETA 失敗；`:665` EV-4 優先；`:678` BR-1 mismatch；`:689` catalog 失敗為 PreparationFailed。沒有把 UNKNOWN 或例外當成 PASS。符合 |
| (2) route_error、S14／S15 | `:744` UN-5 not_in_gazetteer；`:757` snapshot_missing；`:770` highway_in_route／routing_unavailable；`:786` target_gpx_invalid 及 not_round_trip 的兩種 case。`:718` helper 核對 5.5 原文、無 route／evaluation／里程／道路名、空候選，不拿 Planner 文字當路線。`:1525` 另測所有固定 code。符合 |
| (2) 非 PlanResult Outcomes | `:850` FormBlocked 且 0 calls；`:875` UNDERSTAND refusal／failure；`:953` RefuelUnsupported；`:964` BreakBlocked，原文與 U-*/TX-* 一致。符合 |
| (2) output_validation_error | `:1009` 直接向 gate 給不合格模板；`:1030` 強制 final FAIL；`:1051` 強制模板失敗的整合案例。保留推薦 ID、不回傳 explanation、不重評估、不顯示狀態，這是程式錯誤結果，沒有當成正常模型拒答。符合 |
| (3) S2／S12／S20、D13／D14 | `:1137` 全部 result_kind 的 4.3 組合；`:1154` 最後安排、路線／日期／期限不變；`:1170` 涵蓋與去回差來自摘要，engine 時間與道路次序正確；`:1051` 及 rule-5 tests 驗證 D13／D14。固定告知句的選用／實際 UI 顯示不在 PLN-6。符合 |
| (4) H-4 | `:1197` 與 PB-1；程式 `run.py:491`–`515` 依 validator／rounds 的結構化結果組裝，`assemble.py:595`–`608` 只把文字交給 gate，不解析為 status。符合 |
| (5) E-8／LM-6、S22 | `assemble.py:685`、`run.py:523`；測試 `assert_valid`／`outcome_result`（`:382`／`:402`）與 autouse fixture（`:124`）在每個結果、每份 transport JSON 再檢查。PB-2／PB-2a／PB-2b 確認沒有座標／GPX／路徑被送出或作為合格結果回傳。**不代表例外出口也安全：第 3 節 blocking** |
| (6) RN-3 | fixture `:223` 檢查每個 transport ≤4、UNDERSTAND ≤1、REPLAN ≤2、EXPLAIN ≤1；`:618` 恰好四次。continue_plan 不重呼 UNDERSTAND（`run.py:558`–`577`）。符合 |
| (7) E-4／E-9 | `:124` autouse network refusal／fake Anthropic 計數；`:152`／`:163` 證明 guard 生效，`:230` 證明 LM-6／RN-3 assertions 會失敗。沒有使用真實 transport 或授權。`:1716`／`:1726`／`:1744` 的 AST 與子行程測試加 CK-8／CK-9 通過。此票沒有使用 client_factory，以假的 Anthropic module 計數取代；mock-only 範圍下足以證明沒有真實建構，不等同真實 client 驗證 |

## 5. Follow-ups、共通規則與風險最低檢查

| Contract item | 核對與結論 |
| --- | --- |
| R-29-PLN6-1 | Outcome／`__all__` 含 PreparationFailed；`run.py:430`–`432` 直接回傳；`:689` 合成不合格 station 使 catalog 失敗，沒有 PlanResultInvalid。首個候選即失敗的 evaluation_failed 通過 V-2／V-13（`:628`）。符合 |
| R-29-PLN6-2（C-6） | `test_r29_pln6_2_the_producer_invariants_of_c6`（`:1216`）核對 representative／fail_counts、每輪 evaluated／best_status、trip_type、RS／SN hex、fuel start／end；AS-8 原文另由 S14 tests 核對。符合 |
| R-30-PLN6-1 | `assemble.py:623` 僅用 representative_failure；`:431` 從 departure_time 取 DF-1，沒有用 rank_key。`:1235` 測秒數保留、`:1245` AST 不自行排序。符合 |
| R-32-PLN6-1 | template 僅 TX-EXPL＋DF，mask_names 只取 gazetteer names／aliases、anchor、catalog checkpoints（`assemble.py:488`）；`:1270` 的 CL-VAL-5(v) rejected／不外送測例與 PB-1。untraceable_values 只在 rule5_log，不作 explanation／Planner input。符合 |
| R-32-PLN6-2／3 | `assemble.py:386` 用 is_mask_eligible 與 checkpoint_label；`:1307` 五種 station 組合（含 null／101／合成站12／數字單位）固定模板全 PASS。模板 FAIL 依程式錯誤路徑 output_validation_error，不降級成模型錯誤。符合 |
| R-32-PLN6-4／5、CL-PLN-4 | `_road_list` 的 trim／去空／依序去重／all-or-none S3r；S4 只來自推薦候選的 planned station；EXPLAIN 同一份 roads／labels，沒有用試跑 checker 選形狀。`:1339`／`:1356` 及 PB-1b 驗證純數字碰撞、不可用名稱、附單位被拒、INV-J。符合；不宣稱窮舉全部 Unicode |
| R-34-PLN6-1 | `run.__all__` 含兩入口及每種 Outcome，`:1572`／`:1588` 驗證從 run 匯入。planner/__init__.py 未動。符合 |
| R-34-PLN6-2 | `run.py:535`–`539` 表單通過後、UNDERSTAND 前做 check_vocabulary_for_profile；`:1371` 0 transport calls 且 configuration ValueError。符合 |
| R-35-PLN6-1 | `run.py:459` EV-4 優先；`:473` AR-2 guarded_eta、earliest_departure、空 breaks；`:478` TX-STEP-ETA 的 DF-1。`:646`／`:665` 各一整合例。符合 |
| R-35-PLN6-2 | `run.py:311`–`320` 的 configuration check 驗 EV-ROAD，UNDERSTAND 前；`:1382` 固定 ValueError、0 calls。符合 |
| R-35-PLN6-3／4 | CK-8、PB-4 與 `:1422` AST 無直接 pace import／compute_eta；`:1399` 缺 tank／consumption 兩例為 R2_PROFILE_INCOMPLETE、沒有 FEASIBLE。符合 |
| R-36-PLN6-1 | `run.py:479` 只以 arrange_round0 組第 0 輪；`:485` 交 plan_rounds，沒有攔成 Outcome；`:1436` forced invalid arrangement 的 ValueError 有回歸案例。BR-5 的 refuel break 由既有 replan 接線。符合 |
| R-37-PLN6-1 | 注入 ctx.planner，沒有 SpendAuthorization；三種 privacy_block 依 LM-8 分別 PlannerUnavailable／no_valid_change／not_generated（`:891`／`:918`／`:928`）。mock-only；符合 |
| CL-PLN-1、5～9；#33 §13 | 沿用 frozen guard、UN-2a 與 PLN-5 真正 LM-6 的兩種看法，沒有複製新規則。合成地址／座標／GPX 防護案例實跑；ASCII／合成字母／敘述位置等既有限制保留，不宣稱完全匿名化。符合本票接線範圍 |
| CL-PLN-2、3、4、10、11、15、16 | 如上列 Outcome、失敗優先序、模板、入口及 isolation evidence。符合 |
| CL-PLN-12／13、NC-34-3 | BreakRequest 沿 PLN-2 的 place_kind 產生；run 只傳 understood.break_requests 給 map_rider_breaks，沒有以字串猜類別；表單／Profile／vocabulary 前置檢查存在。符合 |
| CL-PLN-14、DD-CON-2 | 正常結果與中間 repr 不含原文的測例通過（`:1625`），但公開錯誤 message／args／chain 不完整；**R1-38-01、02 blocking** |
| CL-PLN-17／18 | checkpoint leg 與整分鐘安排由既有 PLN-2／4 接線；round0 不自行生成另一套格式，plan_rounds 的拒絕不轉計畫。符合 |
| CL-PLN-19～22 | 不建立 live transport／授權；送出經 PLN-5 的真正雙層 privacy check，不自行取整高精度 form 值。PB-2 證明 0 calls。費用上界與帳單不在本次驗證範圍 |
| #35 C-2／C-6／C-9 | ETA 只經 evaluate；安排／缺油量不轉成建議；evaluate 前已 check_form 且 continue_plan 重新檢查，24 小時限制不繞過。符合 |
| #36 C-8／C-9 | stop_reason 映射及最後安排來自 ReplanResult；infeasible 用 last.candidates；送出 REPLAN 的輸入有真正 LM-6 再驗。符合 |
| #37 C-5／C-9／C-12／C-20 | 使用既有 input 型別；無描述 GPX 的空 free_text 見 C-1；EXPLAIN／RN-3／LM-6 已整合；只 catch Exception 或明定 EvaluationError，不依賴 llm 的自訂例外子類別。符合；新模組自身的邊界仍須修正 |
| #37 OBS-ALT-1～5 | 不擴張 BaseException、物件層操作或 locals capture；沒有本票 live ledger／SDK 接線，不重開既有 budget 的已接受殘餘項。G-APP 不應 capture locals；live 費用與極大 token 等保留原 owner／authority |
| E-1～E-3、E-5 | 兩次 full pytest；worklog 有逐項對應、完整 E-1 輸出；新測試使用可追溯的合成 helper，無真實軌跡資料。diff 四路徑及 freeze 檢查相符 |
| H-4 §5 | 缺漏／拒答／resolver 異常／守門／UNKNOWN／評估失敗均有明確結果；不預設滿油、不預設 rule4 PASS、不補未知 ETA；騎士休息保留。PB-1 與三段 gate 證明文字不改狀態。沒有以 Planner 文字代替路線、數值或 validator 結果 |
| H-2 §5 | LM-6／no coordinates／無外送 untraceable_values、AST、合成來源已核對；**例外出口仍違反 DD-CON-2**。沒有讀取或列出私人路徑來作 release inventory，該部分 NOT VERIFIED（acceptor） |
| H-3 §5、E-7 | AS-3 TX-EXPL、TX-INF／TX-ALT、AS-8、U-11／U-12／U-17、PlannerUnavailable／RefuelUnsupported 原文有獨立 literal assertions；simulated evidence 原樣保留（`:1399`）。沒有把 scripted execution 稱為實際 LLM／AB-1／AB-9／E2；沒有改用 P90／官方警特報／Google Maps 準確度／已驗證折返等宣稱，沒有宣稱檔案只留在本機。固定告知句與 UI 顯示仍屬 G-APP |

## 6. Executor concerns C-1～C-16 的獨立判定

這些判定不採用 worklog「都不阻擋」的標題作依據。除下列 QDA-38-01 外，沒有從 concern 推導新的必要功能。

| Concern | 判定、理由及 disposition／owner |
| --- | --- |
| C-1 | **在契約內。** RN-2 明定 UNDERSTAND，UN-3／UN-8 決定型態與 rest_policy；LM-9 free_text 是 str，GPX-only 的空字串沒有供 UN-2 引用的原文，任何引文都不合格。`:1458` 合成整合例與 PB 測得成功、只 1 次 UNDERSTAND。不必另外猜 rest_policy 或取消步驟。G-APP 知悉此入口行為 |
| C-2 | **在契約內。** DD-PLN-5 要求注入工具異常變固定 route_error 等結果，未指定異常必須拆為其他碼；選 routing_unavailable 是 fail closed 的 HOW。已測七種失敗、沒有假路線或 echo。正式 resolver 的錯誤映射仍由 W-PLN-RREQ 負責；不把此判定視為其新契約 |
| C-3 | **在契約內。** UN-5 明確容許 destination 缺而 unresolved 為空；AS-8 又明定 join 後代入現有文字。空引號不理想，但不存在另一則被要求的模板。保留；若要新文字，由 DA／G-APP 後續提案，不作本票缺陷 |
| C-4 | **在契約內。** 模板 FAIL 已是 CL-PLN-4(5) 的程式錯誤，AS-4 的 output_validation_error 已決定；停止後不再花一次 EXPLAIN 是 fail closed 的實作選擇。沒有要求錯誤模板必須仍呼叫 EXPLAIN。保留 |
| C-5 | **在契約內。** CL-PLN-2 的前輪失敗沒有已形成的安排可採用；空 breaks／refuel 不代表取消騎士休息，結果也不是 plan。G-APP 須依 result_kind 處理 |
| C-6 | **在契約內。** arrange_round0 所需 break-free ETA 與 CL-PLN-15 的失敗／優先序明定；即使 rest_policy none 也不繞過這個已定接線。保留 |
| C-7 | **Design Authority routing signal：QDA-38-01，非 implementation blocking finding。** `types.py:964`–`970` 的 Clarification 說明／annotation 是給 apply_answers 的 PendingPlan；`run.py:521`–`526` 卻將 PendingRun 放進同一型別，而 RN-1 沒有寫兩層 pending 的型別邊界。具體問題：**「RN-1 的 Clarification.pending 在 run 入口是否可為包含表單／Profile／詞彙的 opaque PendingRun、只交給 continue_plan，而 PLN-2 interpret 的 Clarification.pending 仍為 PendingPlan、只交給 apply_answers？若可，這個對外型別／使用邊界如何成為 G-APP 可依賴的契約？」** Required authority＝**DA**；Orchestrator 派工。沒有自行要求改 types.py 或決定替代設計；此 ambiguity 應在 ticket completion 前有 DA disposition |
| C-8 | **在契約內。** opaque pending 保存已檢查的原表單與解讀上下文，續接時核對 vocabulary／Profile 並重檢 configuration 是一致性保護；其他 ctx 欄位用續接值，RN-1 沒有規定凍結整個 ctx。pending 的外部型別界線仍隨 QDA-38-01；G-APP owner |
| C-9 | **在契約內。** EV-PROFILE 的 source 取 SPEC-001 §6 建議表的 Rider Profile，未捏造來源；AS-6 規定的 source_type／version／coverage 一致。保留 |
| C-10 | **在契約內。** AS-4 的 names／aliases 按 gazetteer rows、anchor、catalog checkpoints 使用；不額外把 entry options 放進 masks 沒有擴張可遮蔽範圍，S4 所用 station name 均包含。保留；G-KB 知悉，不要求更多 masking |
| C-11 | **在契約內。** target_gpx 的 sum 取整數用 half up，AS-2 沒有另定 tie-breaking；正數情形與 DF 的方式一致，已有實作／測例。不是需要新增驗收規則的 ambiguity |
| C-12 | **在契約內。** SPEC-001 4.13 的 route_error 允許 evidence 空；沒有採用路線與 ETA，沒有偽造證據。保留 |
| C-13 | **在契約內。** AS-3／CL-PLN-4 只對 S3r 要求去重，S4 是每個 planned station 的順序清單。同名不合併不違反契約。保留 |
| C-14 | **在契約內。** AS-7 明確要求任何 V-* 不合格都拋 PlanResultInvalid、不得部分回傳；AS-4 的規則 5 不是 V-9。PB-2b 證明兩道 gate 的先後及 fail closed。要在附加前額外過濾並保留模板會改變明定的結果行為，屬未來 DA 設計選項，不能當成本票必修 requirement；G-APP 處理 program error |
| C-15 | **在契約內。** R-32-PLN6-5 要求的至少案例已涵蓋且額外有實際數值碰撞；測試不是 Unicode 或數值的窮舉。不因有限案例另加必須窮舉的 gate；SIA owner 知悉限制 |
| C-16 | **在契約內。** DD-PLN-5 是 Exception，KeyboardInterrupt 等 BaseException 沿用 OBS-ALT-1 的邊界；不擴張。需要擴大時 authority＝DA。第 3 節 findings 都是一般 Exception，不屬此例外 |

無其他 non-blocking implementation findings 需要 defer。QDA-38-01 是契約問題，不列為 blocking finding，也不以本 reviewer 的偏好取代 DA。

## 7. NOT VERIFIED／NOT RUN 與必要 authority

| ID | 項目、原因及 required authority／owner |
| --- | --- |
| NV-38-R1-BIND | 本次 Codex 實際 model／effort／sandbox、完整存取紀錄、record hash／原樣轉錄；受審 run record 沒有本次 R1 dispatch 事件。**dispatcher／Orchestrator** 依 Bindings §3.3 補記本次事件並核對，採用前必須完成。Reviewer 沒有讀 worktree 外 rollout |
| NV-38-EXEC-BIND | 事件 97 只有 Executor dispatch 宣告，subject 中沒有本票 Executor return 的全程核對。**Orchestrator** 保管並核對全程實際 binding，不以 worklog 自述取代 |
| NV-38-PRIVATE | 真實 GPX、住家位置、保留行程、私人凍結產物與真實分布的隱私效果；**acceptor（RB-7）**。沒有讀取、列出或搜尋私人路徑；沒有藉 git inventory 探測 data 或憑證 |
| NR-38-LIVE | 真實 Planner 的理解／重規劃／說明品質、拒答率、提示效果、SDK／token 上界／實際費用；**acceptor（RB-3、RB-4，W-PLN-LIVE）**。mock-only，NOT RUN；不是 AB-1／AB-9 的真實執行 |
| NR-38-SRC | 真實 resolver、路線服務、暮光終、加油站、路況與規則 3；**DA／G-SRC／W-PLN-RREQ；acceptor（W-VAL-R3 的授權）**。只驗 synthetic injection，不宣稱正式服務驗證 |
| NR-38-EXP | 正式 E1 Lite、E2 與 holdout；**acceptor**。NOT RUN。沒有執行 experiments 下任何腳本；FM-6 的 delta 核對不等於重跑 freeze |
| NV-38-APP | 實際介面顯示、pending 的 UI 使用與錯誤呈現；**G-APP Executor／DA**。本票排除；QDA-38-01 在此之前需定義契約 |
| NV-38-REMOTE | Issue 遠端現況及原文 hash 的外部再核對；**Orchestrator**。遵守 no-network，以 pack／run record 的 identity 作引用 |
| NV-38-MUT | Executor worklog 的 56 個 mutations 未由 reviewer 重做；**Orchestrator** 保存其 self-verification evidence。不是本次獨立 PASS 依據；兩次原始 full suite 與新 probes 已自行執行 |
| NV-38-UNIVERSAL | 不宣稱窮舉所有 Unicode、名稱、非 Exception、並行情境或真實騎乘分布。**DA／SIA reviewer** 依原 contract 評估，不擅自擴張 gate |

## 8. Review 結論與後續

AC(1)–(7) 的合成正常／明定失敗路徑有實作與通過的測試；FM-6／範圍／匯入隔離／mock-only 邊界符合。兩次 full pytest 都是 10110 passed，卻不能涵蓋本次重現的公開錯誤出口缺口。

**R1-38-01、R1-38-02 未解，需 #38 Executor targeted correction 後派 R2 closure review。** QDA-38-01 另由 Orchestrator route 至 Design Authority；不必先耗盡 review cycle。本 record 不關閉 Issue、不作 Spec Integration Audit、不作 phase acceptance，也不授權 live execution 或發布。當次 binding／原樣保存仍由 dispatcher 完成。

Verdict: BLOCKING
