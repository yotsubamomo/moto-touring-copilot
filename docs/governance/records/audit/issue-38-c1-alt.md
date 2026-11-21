# Issue #38（SPEC-PLN PLN-6）— Alternate Independent Review（cycle 1，唯一一次）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-PLN v1（`derivation-spec-pln.md` §4.1 DD-PLN-1～5、§4.9、§4.10、§6.0、§6.6、§13 CL-PLN-1～24）→ Issue #38；`decision-20261121-issue38-qda.md` 全文（CL-PLN-23、R-38-1～4；第 7 節 CL-PLN-24、R-38-5～7、TI-PLN-ERR-1）；SPEC-CON DD-CON-2（`derivation-spec-con.md:91`）；R1 record 標頭所列的 follow-ups |
| Subject | branch `oc1-run4-pln`，commit `d253a75d1f8906ee58084499e6ec87ee37644f13`。審查時 HEAD 是 `f8cc45b`；`git diff --exit-code d253a75 HEAD -- src tests` 與 `git diff --exit-code HEAD -- src tests` 都是 exit 0，所以工作目錄的 `src/`、`tests/` 就是受審 subject。`d253a75..HEAD` 只改 run record |
| 受審檔案 SHA-256 | `assemble.py` `b57c504d67e922a7dd37e3a5e2daf4e51ebeeac0ae8b99bcf19f1c8839633a7e`；`run.py` `097231ab0e1b6e3e17e8bfd366ee73708d2d9a4b05e62c85c7023f89c2f37509`；`tests/test_integration_pln.py` `a917de0d606b00c5de24724c9aa82af9f41d3665f5a9f90fdf97361be5541f6a`（`git show d253a75:<path>` 與工作目錄的檔案各算一次，相同；前兩個與 worklog 15.5 所記相同） |
| 修正歷程 | R1 subject `71a9918` → correction 1 `29464ea`（worklog `ae780cd`，R2 subject）→ correction 2 `99ed2d4`（worklog `d253a75`，本次 subject）。Correction 2 在 R2 之後、本 review 之前進行（run record 事件 105～107），所以本 review 的 subject 不是 R2 的 subject；我另外在 `ae780cd` 重現了 R2-38-01（第 3 節），並自己審了 correction 2 的 diff 與回歸 |
| Audit kind | **Alternate Independent Review，cycle 1；治理 §4.4 的唯一一次，沒有 R3。不是 Spec Integration Audit，不是 Final Adjudication** |
| Role | `alternate_reviewer`（`gov-alternate-reviewer`） |
| 日期／風險 | 2026-11-21；H-4、H-2、H-3 |
| 讀過的前序紀錄 | R1 `issue-38-c1-r1.md`（SHA-256 `3f9242b9…808d`）、R2 `issue-38-c1-r2.md`（`6584bc19…c87f`）全文；DA record 全文；worklog §14、§15；run record 事件 97～108；`issue-37-c1-alt.md` 的 OBS-ALT-1～3。它們的結論都當成待驗證主張 |

## 1. Assurance

### (a) Context independence（治理 §2.3 四項 properties）

| Property | 本次的滿足方式與限制 |
| --- | --- |
| Independent context | Fresh context 的 subagent，沒有繼承 Executor、Primary Reviewer 或派工者的對話。派工內容只給路徑、commit 與檢查範圍，沒有結論。Harness 另外載入了 root `CLAUDE.md` 與一份自動記憶的索引（五行流程備註的標題，與 #38 的結論無關）；我沒有開啟任何記憶檔，也沒有用它代替 re-ground。沒有委派任何 subagent |
| Verifiable binding | 由**派工者**依 Bindings 第 3.6 節，以本 assignment 的 transcript（run record 事件 108 記載的 agentId `a60807ed3c42f043b`）核對全部 assistant 訊息的 `(model, effort)`。本 record 不自我認證；見 NV-ALT-38-BIND |
| Autonomous access | 自行讀原始檔、三段 diff 與 git 歷史，自行執行 full pytest、R1／R2 的重現 script 與四組自製 probes（共超過 1,400 次有紀錄的呼叫）。不限於 Executor 或 Primary 選取的證據。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 檔或保留行程；沒有網路、API、LLM 或 GitHub 呼叫；沒有執行 `experiments/` 的腳本 |
| Self-written record | 本檔由我以 Write 寫入。沒有修改程式、測試、契約、其他 record 或 git 狀態；沒有 stage、沒有 commit。Probe script 與輸出只放在 repo 之外的 session 暫存目錄 |

### (b) 各 assignment 的實際 model

| Assignment | Model／effort 與證據位置 |
| --- | --- |
| Executor | `claude-opus-5-5`／`high`。Run record 事件 98（239 則）、102（297 則）、107（326 則），都由派工者核對為單一元素 |
| Primary Reviewer（R1、R2） | Codex `gpt-6.1-sol`／`high`／`workspace-write`。Run record 事件 100、104 |
| Alternate Reviewer（本 review） | Definition 綁定 `claude-fable-5-2`／`high`（Bindings m3 O-5；本專案不採用 E-AR）。本 session 的系統資訊自述為 `claude-fable-5-2`；這不是 binding 證據，實際值以派工者對 transcript 的核對為準 |

三個 assignment 的 model 不相同。Bindings 第 5 節沒有宣告任何 diversity 關係（D1～D4 未宣告），本 record 只列出事實，**不主張 model diversity 作為 assurance**。

## 2. 方法與實際執行的檢查

本 review 判斷 R2 之後剩餘的 blocking finding，並核對派工列出的範圍；沒有重跑完整的 R1。AC 與 follow-ups 的回歸以 full suite、diff 逐行閱讀與針對性的 probes 判定，不是第二次全面 audit。

| ID | 指令／方法 | 結果 |
| --- | --- | --- |
| AK-1 | `git status --short`、`git rev-parse HEAD`、`git log --oneline -16`；審查前後各一次 | 只有既存的未追蹤檔 `docs/review/ui-delta-review-20261120.zip`；審查沒有留下其他檔案 |
| AK-2 | `git diff --name-status 71a9918..d253a75`、`--numstat … -- src tests`、`git diff --numstat ae780cd..d253a75 -- src tests`、`git log --format='%h %s' 71a9918..d253a75 -- src tests` | 見第 6 節 |
| AK-3 | `PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`-p no:cacheprovider` 與環境變數只是為了不在 repo 留下快取檔，測試的選取相同） | exit 0：**`10143 passed in 364.44s (0:06:04)`**；輸出沒有 xfail、xpass、skip 的摘要。`--collect-only` 顯示 `tests/test_integration_pln.py` 155 個 |
| AK-4 | Probe A：R1 §3.1 PB-3 的 script 與 R2 §3 的 script，原樣重跑（只把斷言改成印出觀測值） | 第 3 節 |
| AK-5 | R2 §3 的 script 對 `git archive ae780cd src/moto_copilot` 解到 repo 之外的樹執行 | 第 3 節：R2-38-01 在 R2 的 subject 可重現 |
| AK-6 | Probe B：執行期列舉兩個模組定義的 class 與函式，對 constructor、setter、類別字典的每一個函式與每一個公開函式作 622 次呼叫 | 第 3.2 節 |
| AK-7 | Probe C：經真正的 `start_plan`／`continue_plan` 的 742 個情境（不合格的工具輸出與時間、resolver／transport／Planner／規則 3 的外來例外、不合格的回答、程式錯誤、`PlanResultInvalid`） | 第 3.3 節 |
| AK-8 | Probe D：真實的設定錯誤、入口的參數數目、R-38-1～7 的行為、H-4、規則 5 關卡、RN-3、H-2 的 AST 掃描、E-9 子行程 | 第 4、5 節 |
| AK-9 | `git diff -U0 71a9918..d253a75 -- <兩個模組>` 的 `raise` 行逐一比對 | 63 個被改寫的 `raise K("…")` 都成為 `raise _fixed(K, "…")`，類別與訊息不變；唯一改字的是 `continue_plan` 的訊息（CL-PLN-23）；新增的只有邊界本身與 `run.Clarification` 的三個 `raise` |
| AK-10 | 兩個模組的靜態檢查：含 `_fixed(` 的 79 行（`_fixed` 與 `_call_fixed` 的呼叫與定義）中，訊息帶格式化的只有 2 處（`_replacement` 的函式 `__qualname__` 與 builtin 類別名、`_check_context` 的固定欄位名與型別名）；不經 `_fixed` 的 `raise` 只有 `PlanResultInvalid`（2 處）與 `_raise_without_chain` | 自己的錯誤訊息沒有任何來自輸入的片段 |

Probes 都以 `.venv/Scripts/python.exe`（Python 3.11.2）執行，先把 `socket.socket.connect`、`socket.create_connection` 換成拒絕函式，只用 `tests/test_integration_pln.py` 的合成 helpers；GPX 只是 `eng.gpx(...)` 在記憶體產生的 bytes；路線快照寫在 repo 之外的暫存目錄，結束時刪除。Sentinel 是合成字串（以字串相接組成，所以不會以字面出現在任何呼叫行）：`ALTSYN_24.3131, 120.4242 /synthetic/alt/alt.gpx`，檢查時也分別找它的五個片段。每一次呼叫都在呼叫端正在處理 `RuntimeError(sentinel)` 時進行。

每個錯誤檢查的觀測面：`str`、`repr(args)`、`repr(error)`、`__cause__`、`__context__`、`traceback.format_exception` 的文字、`__notes__`、錯誤物件的屬性（`vars`、`name`、`obj`）。

Probe 開發過程中的配置問題（不是產品 finding）：Probe C 第 6 組的三個設定錯誤情境，我最初的寫法在 PLN-2 型別的 constructor 就被拒絕，沒有到達 #38 的檢查；改用與既有測試相同的建構方式在 Probe D 重做（D1）。Probe C 的「`answers = None`」情境因為我的 helper 把 `None` 當成預設值而沒有測到，在 Probe D 以 `continue_plan(pending, None, ctx)` 直接重測。

## 3. 剩餘 blocking findings 的判斷

| Finding | 判斷 |
| --- | --- |
| **R2-38-01**（High） | **有效（在 R2 的 subject `ae780cd`）；在 `d253a75` 已解決** |
| **R1-38-01**（High）的剩餘部分 | **已解決** |
| **R1-38-02**（Medium）的剩餘部分 | **已解決** |

分類沒有錯誤；三項都是 implementation defect，不是 design／requirement 問題。Required authority 沒有需要另外指明的。

### 3.1 R2-38-01

- **有效性。** R2 §3 的 script 對 `ae780cd` 的程式執行，輸出與 R2 記載的相同：`str_echo= True args_echo= True cause_none= True context_none= False trace_echo= True`。當時 `PlanResultInvalid` 是 #38 自己定義、列在兩個 `__all__` 的 class，constructor 不在邊界內；R2 的分類（R1-38-01／02 同根因的殘餘，High，blocking）成立。
- **修正。** `assemble.py:224` 的 `_guarded(PlanResultInvalid)`，使它的 `__init__`（類別字典中唯一的函式）經 `_no_chain`。`ae780cd..d253a75` 在 `src/` 的其餘變更都是模組說明。
- **重跑 R2 的 script（`d253a75`）：** `type= TypeError str_echo= False args_echo= False cause_none= True context_none= True trace_echo= False`，訊息 `PlanResultInvalid.__init__ failed (TypeError); the details are not shown`。
- **R2 另外指出的三種情形**（缺參數、參數過多、疊代時拋出 sentinel 的 iterable）與我加的情形（位置參數是 sentinel、每一種運算都拋出 `ValueError(sentinel)` 的物件、關鍵字與位置重複、未綁定呼叫 `__init__`）：全部是固定訊息的 `TypeError` 或 `ValueError`，所有觀測面乾淨。`PlanResultInvalid(sentinel)` 與 `PlanResultInvalid([sentinel, 7])` 成功建構，`violation_ids == ()`，訊息只有固定前綴（只保留符合 `V-[0-9]{1,2}` 的字串）。
- **正常的 AS-7 出口不變。** 經 `start_plan`（目標 GPX 的行程）與 `continue_plan`（追問之後）各一次，EXPLAIN 的文字含路徑與檔名：`type(error) is PlanResultInvalid`、`violation_ids == ('V-9',)`、所有觀測面乾淨、沒有回傳部分結果。

### 3.2 R1-38-01／R1-38-02 的剩餘部分：#38 定義的每一個 class 與公開函式

**R1 §3.1 PB-3 的六個重現（`d253a75`）：** 六行都是 `echo=False chain=False trace_echo=False`：`start_plan` 的未知 keyword（TypeError）、不合格的 pace `built_at`（ValueError，訊息 `a tool time is not an ISO 8601 text with an offset`，transport 只有 1 次 UNDERSTAND）、`PlanContext()`、`FormBlocked(sentinel)`、Outcome 的賦值、`Template` 的賦值。

**執行期列舉（不採用 Executor 的清單）。** 以 `vars(module)` 找出 `__module__` 等於該模組的 class 與函式：

- 9 個 class：`assemble` 的 `PlanResultInvalid`、`Template`、`Rule5Gate`；`run` 的 `FormBlocked`、`PlannerUnavailable`、`PlanOutcome`、`PendingRun`、`Clarification`、`PlanContext`。與 worklog 15.1 的清單相同；沒有不在 `__all__` 的 class。
- 13 個公開函式（`assemble` 11 個、`run` 的 `start_plan`、`continue_plan`），全部帶邊界的標記。
- 9 個 class 的類別字典中，公開或 dunder 的函式共 31 個（含 `dataclasses` 為 `PlanContext` 產生的 `__init__`、`__eq__`、`__setattr__`、`__delattr__`、`__hash__`、`__getstate__`、`__setstate__`），全部帶標記。不是函式的有 6 個 property（見 OBS-ALT38-2）。

**622 次呼叫的結果。** 邊界內的 571 次：`TypeError` 454、`AttributeError` 65、`ValueError` 33、`LookupError` 1，沒有錯誤而回傳的 18 次。**所有錯誤的觀測面都乾淨（0 個例外）**；出現過的訊息共 90 種，都是固定文字（函式名、欄位名、builtin 類別名）。涵蓋：

- constructor：未知 keyword、沒有參數、25 個位置參數、1～n 個 sentinel、1～n 個「每種運算都拋出 `ValueError(sentinel)`」的物件、以正確的參數名傳 sentinel、正確的參數名加一個未知 keyword、位置與關鍵字重複；
- setter：對未初始化的實例的每一個 slot 名稱、一般名稱、sentinel 名稱賦值；
- 類別字典的每一個函式：未綁定呼叫（無參數、sentinel）、綁定後多餘的參數、未知 keyword、會拋錯的物件；
- 每一個公開函式：未知 keyword、沒有參數、25 個位置參數、1～n 個 sentinel 或會拋錯的物件、以正確的參數名傳 sentinel／會拋錯的物件／含 sentinel 的 dict。

回傳而沒有錯誤的 18 次中，16 次的結果不含 sentinel（例如 `Template(sentinel × 4)` 的 `repr` 只有個數；`PlanResultInvalid(sentinel)` 的訊息只有固定前綴）。另外 2 次是 `Rule5Gate(sentinel × 4)`：建構成功，`repr` 顯示了 `passed` 與 `explain_calls` 的值。這不是錯誤出口，也不是 R1／R2 findings 的範圍，記為 OBS-ALT38-1。

可重跑的最小 script（列舉加三種參數綁定錯誤；exit 0，輸出 `9 classes; 13 public functions; unguarded: [] []`，66 行結果的旗標都是 `[]`，末行 `errors with any dirty surface: 0`）：

```python
import sys, socket, traceback, types
sys.path[:0] = ['src', 'tests']
def refuse(*a, **k):
    raise AssertionError('network prohibited')
socket.socket.connect = refuse
socket.create_connection = refuse
from moto_copilot.planner import assemble as A, run as R
S = 'ALT' + 'SYN_' + '24.3131, 120.4242 /synthetic/alt/' + 'alt.gpx'
def flags(err):
    text = ''.join(traceback.format_exception(err))
    return [n for n, bad in (('str', S in str(err)), ('args', S in repr(err.args)),
                             ('cause', err.__cause__ is not None),
                             ('context', err.__context__ is not None), ('trace', S in text)) if bad]
def caught(call):
    try:
        raise RuntimeError(S)
    except RuntimeError:
        try:
            call()
        except Exception as err:
            return err
    raise AssertionError('expected error')
classes = [v for m in (A, R) for v in vars(m).values()
           if isinstance(v, type) and v.__module__ == m.__name__]
functions = [v for m in (A, R) for k, v in vars(m).items()
             if isinstance(v, types.FunctionType) and v.__module__ == m.__name__ and not k.startswith('_')]
unguarded = [c.__qualname__ + '.' + k for c in classes for k, v in vars(c).items()
             if isinstance(v, types.FunctionType) and not (k.startswith('_') and not k.endswith('__'))
             and not getattr(v, '_planner_run_boundary', False)]
unwrapped = [f.__qualname__ for f in functions if not getattr(f, '_planner_run_boundary', False)]
print(len(classes), 'classes;', len(functions), 'public functions; unguarded:', unguarded, unwrapped)
dirty = 0
for target in classes + functions:
    for label, call in (('unknown keyword', lambda: target(**{S: None})),
                        ('no argument', lambda: target()),
                        ('25 positional', lambda: target(*[S] * 25))):
        err = caught(call)
        dirty += bool(flags(err))
        print(target.__qualname__, '|', label, '|', type(err).__name__, '|', flags(err), '|', str(err))
print('errors with any dirty surface:', dirty)
```

### 3.3 經真正的 `start_plan`／`continue_plan`：742 個情境

每個情境記錄結果（Outcome 的型別與 `result_kind`，或例外的類別）、錯誤的觀測面、回傳結果是否通過 `plan.validate_plan_response`、結果的 JSON 與 `repr` 是否含 sentinel、每一份 transport 輸入是否通過真正的 `serialized_problem`／`outgoing_problem`（`assert_lm6`）與 RN-3、送出的文字是否含 sentinel。

| 組 | 內容 | 結果 |
| --- | --- | --- |
| 1（142） | Pace header 的 `built_at`（sentinel、沒有時區的 ISO、整數、`None`、空字串、5,000 字加 sentinel、只有日期、會拋錯的物件）、`n_trips`、`pace_version`、tracks、categories；建構後改寫的 dusk／stations／規則 3 evidence 的九個欄位（含三個時間欄位）；建構後改寫的 `ctx.now`（sentinel、沒有時區、`utcoffset` 會拋出 sentinel 的 tzinfo）、`request_id`、`pace`、`planner`、`resolve_route`；建構後改寫的表單時間、油量、`data_mode`；兩次呼叫之間改寫 `pending` 內的表單與 `_plan` | 例外 116 個：`PlanResultInvalid` 57（只有 `V-1` 或 `V-9`）、`TypeError` 30、`ValueError` 29，**觀測面全部乾淨**。Outcome 16 個（`FormBlocked` 4、`plan` 6、`evaluation_failed` 2、`PreparationFailed` 4），都不含 sentinel。其餘 10 個在 PLN-2 型別的 constructor 就被拒絕（見 OBS-ALT38-4） |
| 2（47） | Resolver 拋出 11 種例外（含 `__str__` 就是 sentinel 的自訂類別、`ExceptionGroup`、一個 `PlanResultInvalid`）；回傳 sentinel、`None`、dict、會拋錯的物件、代碼是 sentinel 的 `RouteFailure`；回傳合法路線但快照被改寫（各 leg 的 `fetched_at`、`engine_time_s`、`freeway_check`，`engine_name`、`engine_version`、`map_data_date`，`legs` 本身，清空）；waypoints 被改寫 | Resolver 的例外與不合格回傳 32 個都是 `route_error`（另以 14 個情形逐一核對代碼，都是 `routing_unavailable`），結果不含 sentinel。快照不合格：固定訊息的 `ValueError` 9 個、`PlanResultInvalid(V-9)` 3 個（sentinel 進入 `EV-ROUTE` 的文字欄位時由 AS-7 擋下）。waypoints 不合格：`PreparationFailed` 3 個。觀測面全部乾淨 |
| 3（82） | Transport 在 UNDERSTAND、EXPLAIN（兩個入口）、第一次與第二次 REPLAN 拋出 6 種例外；回傳 sentinel 文字、含 sentinel 的 JSON、JSON 清單、空字串；不是 `LlmPlanner` 的 Planner 物件，其 `understand`／`explain`／`replan` 拋出例外或回傳 sentinel、會拋錯的物件、`None`、`StepFailure`；`explain` 直接回傳含路徑與檔名、座標樣式、狀態字眼、無法追溯數值的 `ExplainOutput` | UNDERSTAND 失敗 → `PlannerUnavailable` 22；EXPLAIN 失敗 → `plan`（`not_generated`）；REPLAN 失敗 → `infeasible` 20；含路徑與檔名的文字 → `PlanResultInvalid(V-9)` 2。沒有任何例外的文字進入結果或送出的內容。4 個 `plan` 的結果被我的片段掃描標出：來源是被規則 5 拒絕的 Planner 文字留在 `rule5_log[*].untraceable_values` 的數字片段（S13 與 R-32-PLN6-1 的既定行為；見 OBS-ALT38-5） |
| 4（20） | 注入的規則 3 拋出 6 種例外，或回傳 sentinel、`None`、含 sentinel 的 dict、會拋錯的物件；兩個入口 | 全部是 `evaluation_failed`；結果不含 sentinel |
| 5（11） | `answers` 是 `{sentinel: sentinel}`、`{0: sentinel}`、sentinel、會拋錯的物件、每個方法都拋出 `ValueError(sentinel)` 的 `Mapping`、清單、多一題；續接時換了詞彙表 | 固定訊息的 `ValueError` 6、`TypeError` 3（CQ-8 或「needs the vocabulary and the Profile of start_plan」），觀測面乾淨。`{}` 是 `BreakBlocked`（CQ-8 的既定行為）。D2 另測 `continue_plan(pending, None, ctx)`：固定訊息的 `TypeError` |
| 7（432） | 以 `mock.patch.object(run, 名稱)` 讓 24 個步驟各拋出 9 種例外（`ValueError`、`TypeError`、`KeyError`、`IndexError`、`ZeroDivisionError`、`AttributeError`、`RuntimeError`、自訂類別、`OSError`），兩個入口 | 步驟有被執行到的 405 個：**全部以預期的 builtin 類別離開**（`ValueError`、`TypeError`、`AttributeError` 各自保留；`KeyError`／`IndexError` → `LookupError`；`ZeroDivisionError` → `ArithmeticError`；其餘 → `RuntimeError`），觀測面乾淨，**沒有任何一個變成 Outcome**。其餘 27 個回傳正常的 `plan`，原因是該步驟不在那條路徑上（`apply_answers` 只在 `continue_plan`；`route_name` 只用於 `routing` 路線；`run.validate_plan_response` 只用於追問），不是程式錯誤被吞掉 |
| 8（2） | 第 3.1 節末項 | `PlanResultInvalid(V-9)`，兩個入口 |

742 個情境的所有 transport：`assert_lm6` 沒有失敗、沒有超過 RN-3、送出的文字沒有 sentinel 片段。回傳的每一個 PlanResult 都通過 `plan.validate_plan_response` 與測試的 `assert_no_coordinates`。

**設定錯誤（Probe D1，真實的輸入，不用 mock）。** 詞彙表與 Profile 的名稱衝突（CL-PLN-13 (3)）、有來源而沒有 `EV-ROAD`（CL-PLN-16）、Snapshot Mode 混入 `live_api` 證據（TL-5／S8）：經 `start_plan` 都是 `type(error) is ValueError`、固定訊息寫出條款、觀測面乾淨、**transport 0 次呼叫**；在兩次呼叫之間把 context 改成不合格再 `continue_plan`，同樣是固定訊息的 `ValueError`，transport 只有原本那一次 UNDERSTAND。

**入口的參數（D2）。** `start_plan(form, ctx, sentinel)`、`start_plan(form, ctx, **{sentinel: 1})`、`start_plan(form)`、`start_plan(sentinel, ctx)`、`start_plan(form, sentinel)`，與 `continue_plan` 的對應五種：都是固定訊息的 `TypeError`，觀測面乾淨。

**三項確認。** (1) 設定與程式錯誤保留類別：D1 與第 7 組。(2) `PlanResultInvalid` 經兩個入口保留類別與 V-ID：第 1、2、3、8 組共 64 個（`V-1` 36 個、`V-9` 28 個）。(3) 沒有程式錯誤變成 Outcome：第 7 組；`run.py` 中會把例外轉成結果的只有契約指定的地方（`_ask_understand`、`_resolve`、`_fits`、`_ask_explain` 對注入的工具，DD-PLN-5；`BreakArrangementError` 與 `EvaluationError` 兩個指名的類別，BR-1 與 CL-PLN-15），這些在 `71a9918..d253a75` 沒有變更。

## 4. R-38-1～R-38-7

| 要求 | 判定與證據 |
| --- | --- |
| R-38-1 | **符合。** `run.py:255`～`281`：`run` 自己的 `Clarification`，`__slots__`、`__setattr__` 拒絕（固定訊息的 `AttributeError`）；`request` 是 property，每次 `copy.deepcopy`；constructor 以 `type(pending) is not PendingRun` 拒絕（D3：sentinel、PLN-2 的 `PendingPlan` 都是固定訊息的 `TypeError`），`request` 必須是通過 `validate_plan_response`、有 `questions`、沒有 `result_kind` 的 dict（否則固定訊息的 `ValueError`）；`repr` 只有 `Clarification(n_questions=1)`；`@_guarded` 使 constructor 與 setter 在邊界內。`start_plan` 經 `_clarification` 回傳它；`Outcome`、`OUTCOME_TYPES`、`__all__` 用它，`planner.types.Clarification` 不在 `OUTCOME_TYPES`。模組說明第 21～32 行寫明 CL-PLN-23 的使用邊界。D3 實測：型別、新複本、改動複本不影響下一次讀取 |
| R-38-2 | **符合。** `run.py:613`。D3：由 `interpret` 直接取得的 PLN-2 `PendingPlan`、`planner.types.Clarification`、`None`、`run.Clarification` 本身、sentinel、dict、`PendingRun` 子類別的實例，七種都是同一則固定訊息的 `TypeError`，觀測面乾淨 |
| R-38-3 | **符合。** (i)(ii) `test_r38_3_i_ii_…`；(iii) `test_r38_3_iii_…`（`PendingPlan` 取自 `interpret` 的回傳值，`assert_fixed` 檢查 `__cause__`、`__context__`）；(iv) `test_r38_3_iv_…`（D3 實測 `apply_answers takes a PendingPlan`）；(v) `test_r38_3_v_…`；(vi) `test_r34_pln6_1_…`。既有斷言只改一處（`RUN.Clarification is planner_types.Clarification` → `is not`），worklog 14.1 列出。全部在 AK-3 通過 |
| R-38-4 | **符合。** Worklog 14.3：C-1、C-2、C-3、C-14 記為 DA 已確認並引用 DA record；C-7 引用 QDA-38-01／CL-PLN-23；TI-PLN-UX-1 tracked（owner DA） |
| R-38-5 | **符合。** `run.py` 模組說明第 11～20 行：三個轉匯出的類別是 PLN-2、PLN-3 的同一個類別物件；constructor 的 DD-CON-2 邊界屬定義它的模組；本模組只對自己定義的類別與函式負責；直接以未知 keyword 或錯誤參數數目建構是記錄在案的限制（TI-PLN-ERR-1）；呼叫者不自行建構 Outcome |
| R-38-6 | **符合。** `test_r38_6_the_re_exported_outcome_classes_are_…`（三個 `is`，而且不在 #38 的類別列舉內）；`test_r38_6_the_re_exported_outcomes_built_by_the_product_show_no_sentinel`（三種 Outcome 都經 `start_plan`／`continue_plan` 產生）。D4：三個類別的 `__module__` 是 `planner.types`／`planner.evaluate`，類別字典中沒有任何函式帶 #38 的邊界標記（沒有加包裝）；測試檔沒有對這三個類別的直接參數綁定錯誤作測試。`types.py`、`evaluate.py` 在 `71a9918..d253a75` 沒有變更 |
| R-38-7 | **符合。** Worklog 15.3：QDA-R2-38-01 的處置引用 DA record 第 7 節；TI-PLN-ERR-1 tracked（owner DA） |

## 5. R1、R2 已接受項目的回歸

`71a9918..d253a75` 在兩個模組的變更，逐行讀過：錯誤邊界的函式、63 個 `raise` 的改寫（AK-9）、七處 `_call_fixed`（`fromisoformat`、`acquired_at`、`check_ref_id`、`check_vocabulary_for_profile`、`check_tool_evidence`、`apply_answers`、`plan_rounds`）、`run.Clarification` 與相關的型別辨認、模組說明。**AS-1～AS-8、RT-1、RN-2 的流程、規則 5 關卡、模板、evidence、不可行報告的計算都沒有被改動。**

| 項目 | 結果 |
| --- | --- |
| AC(1)～(7) 與 follow-ups（R-29／30／32／34／35／36／37-PLN6） | 既有測試沒有被刪除或放寬（測試檔 300 行新增、1 行改寫）；AK-3 全數通過。依上段，修正沒有觸及這些行為的程式 |
| **H-4** | D5：EXPLAIN 寫「計畫狀態：FEASIBLE。」、「INFEASIBLE」、「計畫狀態：FEASIBLE。規則 1 到 4 都是 PASS。」、「route_error」、「output_validation_error」、無法追溯的分鐘數與時間，共 7 種，與基準相比 `result_kind`、`candidates`（含 `rule_results`）、`recommended_plan_id`、`replan_rounds`、`route`、`evaluation`、`adopted_conditions`、`evidence`、`status_origin` 完全相同，模板文字相同；不合格的文字是 `rejected`。直接給關卡一個不合格的模板：`passed=False`、`explanation=None`、EXPLAIN 0 次、log 只有一筆 `template`／`FAIL`。第 7 組確認程式錯誤不會變成任何計畫 |
| **H-2：LM-6** | 742 個情境加上 full suite 的 autouse fixture：每一份 transport 輸入通過真正的 LM-6 檢查；沒有 sentinel 被送出 |
| **H-2：結果中沒有座標** | 742 個情境回傳的每一個 PlanResult 通過 `assert_no_coordinates`；工具輸入帶座標樣式、檔名或路徑的文字進入結果欄位時，AS-7 以 `V-9` 擋下整個結果。另見 OBS-ALT38-5 |
| **H-2：`SpendAuthorization` 與 `anthropic`** | D7：AST 掃描 `src/`、`app/` 的 65 個 `.py`：`planner/llm` 以外沒有 `anthropic` 的 import；沒有任何 `SpendAuthorization(...)` 呼叫。兩個模組的 import 清單沒有 `pace`、`llm`、HTTP client |
| **H-3** | `plan/texts.py` 沒有變更；D5 的模板文字與基準相同；S14、TX-EXPL、TX-ALT 的逐字斷言在 AK-3 通過。兩個模組以 `P90`、`percentile`、`百分位`、`警特報`、`google`、`已驗證`、`validated`、`只留在` 搜尋沒有命中；`test_e7_wording` 通過。`run.py` 的說明仍寫明 scripted Planner 的結果不是語言模型的表現 |
| **RN-3** | D6：兩次 REPLAN 加說明恰好 4 次（`understand, replan, replan, explain`）；兩次之後仍不可行是 3 次，腳本中多放的回覆沒有被取用（沒有第三次 REPLAN、沒有 EXPLAIN）。`continue_plan` 不再呼叫 UNDERSTAND（D3） |
| **E-9** | D8：子行程 `python -I` 匯入 `moto_copilot.planner`、`.assemble`、`.run`，`sys.modules` 沒有 `anthropic`、`openai`、`moto_copilot.planner.llm*`、HTTP 請求端模組、`experiments`；`import moto_copilot.planner` 只載入 `form`、`guard`。AST 與子行程的既有測試通過 |

## 6. 修正的範圍

`git diff --numstat 71a9918..d253a75 -- src tests`：

| 檔案 | 新增／刪除 |
| --- | --- |
| `src/moto_copilot/planner/assemble.py` | 154／54 |
| `src/moto_copilot/planner/run.py` | 103／52 |
| `tests/test_integration_pln.py` | 300／1 |

**恰好這三個檔**（commits `29464ea`、`99ed2d4`）。對下列路徑的 `git diff --name-only 71a9918..d253a75` 是空的：`src/moto_copilot/contracts`、`ingest`、`pace`、`routing`、`routes`、`plan`、`sources`、`validator`、`planner/__init__.py`、`planner/types.py`、`planner/evaluate.py`、`planner/llm`、`tests/conftest.py`、`experiments`、`app`、`DESIGN.md`、`README.md`、`pyproject.toml`、`docs/spec`、`docs/ui`、`prototype`、`.streamlit`。FM-6 的檔案都在 `contracts/`、`ingest/`、`pace/`、`experiments/e1_lite/` 之內（§4.10），所以沒有被觸及；我沒有另外從 freeze-preparation 擷取 16 個檔名逐一比對。唯一被修改的測試檔是 #38 自己建立的 `tests/test_integration_pln.py`；#38 之前的測試檔沒有變更。其餘的差異都在 `docs/governance/records/`（R1、R2、DA record、run record、worklog）。`git ls-files -- 'data/*' '.env'` 的行數是 0。

## 7. Executor 的 concerns C-17～C-21

| Concern | 判定 |
| --- | --- |
| C-17（替換後的錯誤不再顯示原因） | **在契約內。** DD-CON-2 與 R1-38-01 要求的就是固定訊息；類別保留，`_call_fixed` 的訊息寫出步驟與條款。沒有契約要求保留原始診斷。Owner：G-APP Executor 知悉（除錯要在本機以合成資料重現） |
| C-18（OBS-ALT-1～3 不在邊界內） | **在契約內。** R1-38-02 的 required fix 明文排除非 `Exception` 的 BaseException、物件層級的操作與 traceback 的 locals；與 #37 的 Alternate Review 相同的邊界。Probe B 的 51 個物件層級操作重現了這個邊界：讀取或刪除不存在的屬性時，Python 的訊息含呼叫者自己寫的屬性名稱並保留呼叫端的 `__context__`；不支援的比較只保留 `__context__`。擴大屬 Design Authority |
| C-19（凍結欄位的賦值是 AttributeError、未知名稱是 TypeError） | **在契約內。** 兩者都是固定訊息、無鏈（Probe B）；契約沒有要求同一類別 |
| C-20（繼承的方法與 property getter 不包裝） | **在契約內；不需要 DA 裁決才能結案。** 繼承自 `ValueError` 的方法沒有 #38 的程式，屬 OBS-ALT-2。Property getter 則**有** #38 的程式（各一行），worklog「它們沒有 #38 的程式」對 getter 不精確；但 R1-38-02、R2-38-01 的 required fix 與 R-38-1 指名的是 constructor、參數綁定與拒絕修改的 setter，getter 不接受呼叫者的參數，讀取屬性是 OBS-ALT-2 所稱的物件層級操作。實測：由產品建立的物件，getter 不會失敗；能使它拋錯的只有繞過 constructor 的實例，或呼叫者直接建構 `Rule5Gate` 並放入自己會拋錯的物件。細節與 owner 見 OBS-ALT38-2 |
| C-21（列舉只涵蓋兩個模組自己的 class） | **在契約內。** 這正是 CL-PLN-24 與 R-38-6（「不要求、也不得為這三個類別…加測試或包裝」）。我的列舉用同一個判準（`__module__`）得到同樣的 9 個 class |

五項都沒有產生 DA routing signal。

## 8. Non-blocking observations

都不是 blocking finding，不延長本 cycle。除了標明的以外，都在 R1 的 subject 就存在，不是修正造成的。

| ID | 觀察 | 判斷 | Owner |
| --- | --- | --- | --- |
| OBS-ALT38-1（Low） | 呼叫者**直接建構**而且傳入型別不對的值時，兩個 class 的 `repr` 會顯示那個值：`repr(Rule5Gate(文字, None, [], 文字))` 以 `!r` 顯示 `passed` 與 `explain_calls`（constructor 不檢查型別）；`repr(FormBlocked([FormError(文字, 文字)]))` 顯示 `codes`（PLN-1 的 `FormError` 不檢查 `code`） | 依 CL-PLN-14 的字面（`repr` 不含未經驗證的字串）是一個缺口。風險低：產品路徑只以 `True`／`False`、`0`／`1` 建構 `Rule5Gate`，而且它不回傳給呼叫者；`FormBlocked` 只以 `check_form` 的固定代碼建構；顯示的是呼叫者自己剛傳入的引數，沒有任何資料路徑。R1 的 subject 已是如此（`git show 71a9918`），不屬 R1／R2 findings 的錯誤出口 | Design Authority：決定是否併入 TI-PLN-ERR-1 或記為已知限制；Orchestrator 轉達 SIA reviewer |
| OBS-ALT38-2（Low） | (a) 6 個 property getter（`FormBlocked.codes`、`PlanOutcome.result`／`result_kind`、`Clarification.request`、`Rule5Gate.explanation`／`rule5_log`）不在邊界內。未初始化的實例上讀取時是 `AttributeError`，訊息只有 slot 名稱，保留呼叫端的 `__context__`；`Rule5Gate(True, {鍵: 第二次深拷貝才拋錯的物件}, [], 0).explanation` 會讓呼叫者物件自己的例外原樣離開。(b) 手寫的唯讀 class 沒有定義 `__delattr__`：`del outcome.errors`、`del template.text` 會成功，之後的讀取才失敗（`PlanContext` 是凍結的 dataclass，`del` 被拒絕而且在邊界內）。(c) `assemble.py` 模組說明「every public or dunder function of every class」沒有寫出 getter 不在內 | 見第 7 節 C-20：在契約內。(b) 是物件層級的操作；「唯讀」的既有測試只涵蓋賦值 | Orchestrator 轉達 SIA reviewer 與 G-APP Executor 知悉；若要擴大邊界或補上 `__delattr__`，是 Design Authority 的決定（可與 TI-PLN-ERR-1 一起考慮） |
| OBS-ALT38-3（Low） | 邊界以錯誤物件上的標記辨認自己的錯誤，而 `PlanResultInvalid` 是一般的可變例外物件。呼叫者若自己建構一個 `PlanResultInvalid`、改寫它的 `args`，再讓它在 run 內被拋出，它會被當成自己的錯誤原樣放行（D10 以 mock 重現） | 需要呼叫者刻意這樣做；沒有任何資料路徑，注入的工具的例外也都在到達邊界之前被轉成固定結果。不是 DD-CON-2 的違反 | Orchestrator 轉達 SIA reviewer 知悉；不需要動作 |
| OBS-ALT38-4（資訊） | G-APP 建立 `PlanContext` 時必須自己建構的輸入型別屬已結案的前票（`DuskInput`、`StationInputs`、`RoadEventsInput`、`RiderProfile` 等）。Probe C 中它們拒絕不合格的輸入時，訊息是固定的（16 個觀測都沒有回顯值），但保留呼叫端正在處理的例外（`__context__`） | 不是 #38 定義的類別；依 CL-PLN-24 的原則，邊界屬定義它的模組。TI-PLN-ERR-1 目前只指名三個轉匯出的 Outcome 類別，不含這些輸入型別 | Design Authority（TI-PLN-ERR-1 的範圍是否要包含它們）；G-APP Executor（不要在處理含私有資料的例外的 `except` 區塊內建構這些輸入；最上層如何顯示未預期的例外屬 G-APP） |
| OBS-ALT38-5（資訊，H-2 相關） | 被規則 5 拒絕的 Planner 文字若含座標樣式（例如 `24.123456, 120.654321`），結果的 `rule5_log[*].untraceable_values` 會留下兩個分開的字串（`'24.123456'`、`'120.654321'`）。每個字串單獨都不是 `plan.has_coordinate_pair`，所以 `V-9` 通過；文字本身不顯示（`planner_text` 是 `null`） | S13 與 R-32-PLN6-1 的既定設計（無法追溯的片段只留在 `rule5_log`），R1 的 subject 相同，相關程式在修正中沒有變更。Planner 的輸入經 LM-6 檢查，不含座標，所以這些片段不是由私有資料導出的 | G-APP Executor：不顯示、不記錄 `untraceable_values`；Orchestrator 轉達 SIA reviewer。若要改變留存的內容，是 SPEC-VAL／SPEC-CON 的設計，required authority = Design Authority |

## 9. NOT VERIFIED／NOT RUN

| ID | 項目與 required authority／owner |
| --- | --- |
| NV-ALT-38-BIND | 本 assignment 的實際 `(model, effort)` 與則數：**派工者**依 Bindings 第 3.6 節核對 transcript；採用本 record 之前完成 |
| NV-ALT-38-MUT | Worklog 14.5、15.5 的 mutation checks 沒有重做；是 Executor 的 self-verification，不是本 review 的依據 |
| NV-ALT-38-FULL | 沒有重做完整的 R1。AC(1)～(7) 與 follow-ups 的「沒有回歸」依第 5 節的方法判定 |
| NV-ALT-38-PRIVATE | 真實 GPX、住家附近的位置、保留行程、私有的凍結產物與真實資料下的效果：**acceptor（RB-7）**。沒有讀取、列出或搜尋任何私有路徑 |
| NR-ALT-38-LIVE | 真實 Planner 的行為、SDK、token 與費用：NOT RUN。**acceptor（RB-3、RB-4；W-PLN-LIVE）**。本 review 的結果只說明程式對合成輸入與腳本化回覆的處理，不是語言模型的表現，不是 AB-1、AB-9 或 E2 的結果 |
| NR-ALT-38-SRC | 正式的 resolver 與真實的資料來源：NOT RUN。**DA／G-SRC／W-PLN-RREQ** |
| NR-ALT-38-EXP | 正式 E1 Lite、E2：NOT RUN。**acceptor**。沒有執行 `experiments/` 的任何腳本 |
| NV-ALT-38-REMOTE | GitHub 上 Issue #38 的現況：沒有查詢（沒有網路）。**Orchestrator** |
| NV-ALT-38-SCOPE | 非 `Exception` 的 BaseException、`capture_locals=True` 的 traceback、並行的呼叫：不在邊界內（OBS-ALT-1、OBS-ALT-3），沒有測 |

## 10. 結論

- **R2-38-01：有效，已解決。** `PlanResultInvalid` 的 constructor 與參數綁定在同一個固定訊息、無例外鏈的邊界內；正常的 AS-7 出口的類別與 V-ID 經兩個入口不變。
- **R1-38-01、R1-38-02 的剩餘部分：已解決。** 執行期列舉的 9 個 class（31 個公開或 dunder 函式）與 13 個公開函式全部在邊界內；622 次直接呼叫與 742 個入口情境中，邊界內的每一個錯誤在 `str`、`repr(args)`、`__cause__`、`__context__` 與 `traceback.format_exception` 都沒有 sentinel。
- R-38-1～R-38-7 都依 DA record 實作；AC、follow-ups、H-4、H-2、H-3、RN-3、E-9 沒有回歸；修正只觸及三個獲准的檔；full pytest `10143 passed`。
- C-17～C-21 都在契約內，沒有新的 DA routing signal。五項 non-blocking observations 已各有 owner。
- 沒有新的 blocking finding；沒有需要 Final Adjudication 的未解事項。

本 record 不宣告 Ticket completion（治理 §3.8 的其他完成條件由 Orchestrator 核對）、不是 Spec Integration Audit、不作 phase acceptance，也不授權任何真實 API 執行、push 或發布。

VERDICT: CLOSURE
