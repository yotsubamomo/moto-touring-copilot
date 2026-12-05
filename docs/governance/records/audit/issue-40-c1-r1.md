# Audit record — Issue #40（SPEC-APP APP-2）R1，cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-APP v1（`derivation-spec-app.md` §3、§4、§6.0、§6.2、§7～§9、§13 CL-APP-1～10）→ GitHub Issue #40（內文 UTF-8 SHA-256 `e9b82c4f…7d02`，派工 pack 逐字附上，與 run record §4 相同）；另含 R-39-APP2-1、R-39-APP2-2、APP-1 worklog §14 C-7／C-8、R-40-1～R-40-4、R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3、TI-PLN-UX-1 |
| 受審 subject | branch `oc1-run5-app`；detached HEAD `6a82c0bfddc3ed7c1e114881b9b5cdecb40f688f`；Ticket BASE `5f57466`。實作 `f38aaae`、修正 `d3a2ad1`；worklog `7eb5137`、`6a82c0b`；其間 record-only 的 `bd4e7c3`、`64612ff`、`1e1ef3c`、`29556ff`、`993060c` |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**。**不是** Spec Integration Audit |
| 角色 | `primary_reviewer`（Claude path：`gov-primary-reviewer`，R-PR substitution） |
| 高風險類別 | H-2、H-3、H-4、H-1（`decision-20261117-high-risk-categories.md` §5 的最低核對見第 4 節） |
| 工作目錄 | 專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cl40r1`（detached `6a82c0b`）；probe 只寫在 worktree 的 `.venv/tmp`（git 忽略）；本 record 是唯一寫在 worktree 以外的檔案 |

## 1. Assurance

### (a) Context independence（治理 §2.3；Bindings §3.7）

1. **Independent context**：以 Agent tool 派工的非 fork subagent（`gov-primary-reviewer`），從空白 context 開始，不繼承 Executor 或 Orchestrator 的對話。派工內容只有 bounded pack 的路徑、識別與要求；Executor 的 worklog 只當作待驗證的主張，本 record 的每一項結論都來自我自己讀的檔案、diff 與自己執行的測試、probe。
2. **Verifiable binding**：本次是 R-PR 的 Claude path substitution。依據是 run record 事件 7：Codex 回報 usage limit，解除時間是 2026-11-26 17:38，所以這段時間內的每一次 `primary_reviewer` 派工都受影響。本次派工的 binding（agentId 與觀測到的 (model, effort)）由派工者依 Bindings §3.6 核對，記在 run record 中本次派工的事件；本 record 不自述 binding。
3. **Autonomous access**：我在 worktree 內自己讀取原始碼、測試、records 與 git 歷史，並執行 pytest 與 AppTest probe。沒有讀取、列出或搜尋 `data/`、`.env` 或任何 GPX。追蹤狀態只用 `git ls-files -- 'data/*' '.env' | wc -l` 核對，結果是 0。
4. **Self-written record**：本 record 由我以 Write 工具寫到主 checkout 的 `docs/governance/records/audit/issue-40-c1-r1.md`。沒有 stage，也沒有 commit。

### (b) Model diversity

無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）。
- Executor：`gov-executor`，agentId `aee696293a276707e`，有效 mapping `claude-opus-5-5`／`high`（run record 事件 12、14）。
- Primary：本 review，`gov-primary-reviewer`，`claude-opus-5-5`。

依 Bindings §5，不宣告 diversity 關係，也不記 `diversity_lost`。

## 2. 範圍與讀過的材料

- **契約**：`derivation-spec-app.md`，讀了全文，含 §13 CL-APP-1～10；`decision-20261121-issue40-qda.md` 全文；`decision-20261121-issue39-qda.md` 全文；`decision-20261117-high-risk-categories.md` §5；`decision-20261120-e1-freeze-preparation.md` §1.2（FM-6 範圍）；Bindings m3 第 0～5 節；治理 §2.3、§4.2、§4.3。
- **G3 與 DELTA 文字的出處**：`docs/ui/UI_CR01_DELTA.md` §3.3、§3.4、§4、§5；`docs/cr/CR-01-appendix/ui0_decision_table.md` U-3、U-6、U-7、U-9。
- **受審程式**（全文）：`app/main.py`、`app/demo.py`、`app/mtc_app/{texts,form,session,page}.py`。
- **測試**：`tests/test_app_page.py`，讀了 helpers、AC(1)～(11)、E-7、E-8、R-40-2 與 E-9 的段落；`tests/app_support.py` 的 diff；`tests/test_ui0_skeleton.py` 第 1～186 行與它的 diff。
- **相關後端**（唯讀）：`src/moto_copilot/planner/run.py` 的 Outcome 類別與 `continue_plan`；`planner/form.py` 的模組說明與 `FORM_ERROR_CODES`；`plan/tables.py`、`plan/texts.py` 的相關常數；`routing/valhalla.py` 與 `planner/llm/transport.py` 的類別清單。
- **紀錄**：worklog `issue-40.md` 第 1～15 節；run record 全文。

## 3. 我自己執行的檢查

所有指令都在 worktree 內執行，Python 用 worktree 的 `.venv`，並設 `PYTEST_DEBUG_TEMPROOT=<worktree>/.venv/tmp`。

| # | 指令／方法 | 結果 |
| --- | --- | --- |
| K1 | `python -m pytest -q -rxX -p no:cacheprovider`（全套） | **`10373 passed in 438.72s`**，exit 0。輸出中沒有 xfail、xpass、skipped、failed 或 error（`grep -ciE` 計數為 0） |
| K2 | `grep -rn "xfail\|pytest.mark.skip\|pytest.skip\|importorskip" tests/` | 沒有任何命中 |
| K3 | `git diff --stat 5f57466..HEAD`；逐一 `git show --stat` 九個 commit | 只變更 13 個檔：§6.2 範圍內的 6 個 `app/` 檔；`tests/test_app_page.py`（新檔）；`tests/app_support.py`（`119 0`，只有新增）；`tests/test_ui0_skeleton.py`（1 行）；worklog；DA 的 `decision-20261121-issue40-qda.md`；`derivation-spec-app.md`（`10 0`，只有新增）；run record（record-only，Orchestrator 的 commit）。實作 commit 只含程式與測試，record-only commit 只含 records |
| K4 | `git diff --name-only 5f57466..HEAD -- src experiments app/ui0_*.py app/mtc_app/__init__.py app/mtc_app/backend.py app/mtc_demo DESIGN.md README.md prototype pyproject.toml .streamlit .gitignore tests/conftest.py tests/routing_synthetic.py docs/ui docs/spec docs/requirement \| wc -l` | **0**。FM-6 的 16 個檔都在 `src/moto_copilot/{contracts,ingest,pace}` 與 `experiments/e1_lite` 下，分析計畫是 `experiments/e1_lite/ANALYSIS_PLAN.md`，都沒有變更 |
| K5 | `git diff 5f57466..HEAD -- tests/test_ui0_skeleton.py` | 只有一行：第 20 行 `-APP_SOURCES = sorted(APP_DIR.glob("*.py"))`／`+APP_SOURCES = sorted(APP_DIR.glob("ui0_*.py"))`，與 CL-APP-6 第 2 點逐字相同 |
| K6 | `git ls-files -- 'data/*' '.env' \| wc -l` | 0 |
| K7 | 在 diff 中搜尋憑證樣式（`sk-ant`、`api_key`、`ANTHROPIC_API`、`token=`） | 沒有命中 |
| K8 | 在 `app`、`tests` 的 diff 中搜尋座標樣式 `\d{1,3}\.\d{3,}` 與 `.gpx` | 只有測試哨兵字串 `SECRET`（`tests/test_app_page.py:64`）與幾個虛構路徑、檔名（`C:\some\where.gpx`、`C:\other\path.gpx`、`ride_0001.gpx`），見 F-1 |
| K9 | 自寫 probe `.venv/tmp/probe_r1.py`（30 項，在 `tests/app_support.py` 的 `apptest_socketpair` guard 下執行 AppTest，另加 `sys.addaudithook`） | **30 passed**。逐項見第 4 節 |
| K10 | 自寫 probe `.venv/tmp/probe_r1b.py`：把 `ValhallaClient`、`AnthropicTransport`、`SpendAuthorization` 的 `__init__` 換成計數後拋出的函式，執行正式入口按「規劃」，再對示範入口的 17 個情境逐一載入並按「規劃」 | **passed**：建構次數 0；17 個情境都沒有 TX-APP-INTERNAL |
| K11 | `streamlit` 1.67.0 原始碼的例外類別；`client.showErrorDetails` 的預設值 | `RerunException`、`StopException`、`ScriptControlException` 都不是 `Exception` 的子類別（是 `BaseException` 的子類別）。`showErrorDetails` 的預設值是 `full`，見 OBS-2 |
| K12 | 子行程 `python -I`，只匯入 `moto_copilot.planner.run`、`moto_copilot.plan` 或 `mtc_app.backend` | `planner.run` 本身就會載入 `moto_copilot.ingest.*` 與 `moto_copilot.routing.valhalla`；`plan` 不會。見 OBS-1 |
| K13 | 結束時 `git status --short` | 空的，只有 git 忽略的 `__pycache__` 與 `.venv` |

## 4. 逐項核對

### 4.1 AC(1)～(12)（Issue #40／SPEC-APP §6.2）

| AC | 核對（程式閱讀＋我自己的 probe／測試） | 結果 |
| --- | --- | --- |
| (1) `app/main.py` | `page.render` 依 PG-1 的順序排列（`page.py:199-246`）。`render_demo_panel` 只在傳入 `demo` 時呼叫，CL-APP-10。PF-3／PF-4／PF-5 的實作在 `page.py:126-152`。SS-1 (1) 在 `session.py:108-111`：`readiness()` 非空時存入 `NotReady` 後結束，不建立表單、不呼叫後端。Probe `test_p1`：填好描述（含哨兵）、時間、油量與路徑 `Q:\probe\nothere.gpx` 之後按「規劃」，結果如下：`start_plan` 0 次、`ProductBackend.new_context` 0 次；`OUTCOME` 是 `NotReady`，`items` 等於 BE-3 的七個代號；兩個分頁都顯示 TX-APP-NOT-READY 與七個名稱；畫面上沒有「模擬」、示範橫幅或「請稍後再試」；哨兵與路徑不出現在輸入元件以外的任何元素。在 audit hook 下，這次執行只有兩個事件：Streamlit 的 script runner 讀取 `app/main.py`（框架行為，不是 app 開檔），以及事件迴圈 `socketpair` 對 127.0.0.1 的自我連線。沒有開啟那個路徑；`os.environ` 只被 asyncio 讀了 `PYTHONASYNCIODEBUG`。既有測試 `test_ac1_*` 也通過 | 符合 |
| (2) `app/demo.py` | Probe `test_p2` 核對了三件事：頁首有 `:violet-badge[模擬]` 與 TX-APP-DEMO-BANNER；17 個情境逐一載入後都還有「模擬」標籤；日期等於該情境的 `preset.plan_date` 而且是 `disabled`。欄位等於 `preset`、三張 metric、類別表，以及 U-6 的「足夠」、「不足」與 `n_trips = 0` 三種文字，由 `test_ac2_*` 斷言（我讀過這些斷言，它們在 K1 中通過）。`u6_category_short` 只替換三個位置（`texts.py:214-219`） | 符合 |
| (3) FI-2（R-37-APP-1） | `fuel_is_valid` 的實作在 `form.py:175-187`：只接受 `int` 或 `float`；必須是有限的數；範圍 0～100；以 `Decimal(str(v))` 表示時，exponent ≥ −1。Probe `test_p4`（AppTest、1.67.0）的結果：12.3、12.0、0.0、100.0 原值到達 `PlanForm`，`start_plan` 1 次；12.34、99.95、0.01 被元件保留原值，但被 FI-2 擋下，沒有建立 `PlanForm`，`start_plan` 0 次，TX-APP-FE-FUEL-PRECISION 出現兩次（摘要一次、欄位旁一次）。100.1 與 −0.1 會被 1.67.0 的元件重設為 `None`，之後以 `start_fuel_missing` 回報，由 `test_ac3_*` 證明 | 符合 |
| (4) FI-3 | Probe `test_p4b`：已填 15:10，行程型態依序切換為「來回」、「單向」、未選，標籤依序是 `DEADLINE_LABELS["round_trip"]`、`["one_way"]`、「期限」，值都保留。所以不需要 U-9 的退路。結果的起點是出發錨點時，期限欄下有 U-9，實作在 `page.py:238-242`，由 `test_ac4_*` 證明 | 符合 |
| (5) FI-5 | Probe `test_p5`：行程描述含「示範路 88 號 QQSENT」、座標樣式與 `Z:\probe\qq_sent.gpx`。按「規劃」後，畫面上的錯誤只有固定文字：摘要與兩則輸入保護的 `FormError.message`。輸入元件以外的任何元素（含 protobuf 文字）都沒有哨兵、門牌、座標或路徑。S26（transport 0 次）與「摘要在最上方、U-2 在描述欄下方」由 `test_ac5_*` 證明。`form_errors` 只用 `FormError.message`（固定文字）或 TX-APP-FE（`form.py:218-233`） | 符合 |
| (6) SS-3（R-38-APP-1） | Probe `test_p3` 的設定：`pickle` 的六個入口都換成拋出例外的函式；`json.dumps` 遇到含 `PendingRun`、`PlanContext` 或 `Clarification` 的物件時拋出例外。在這個設定下走完 DM-4 (4) 的流程，結果如下：<br>- 追問題目的文字與選項等於 ClarificationRequest；<br>- 必答題沒答時是 TX-APP-CLARIFY-INCOMPLETE，`continue_plan` 0 次；<br>- 回覆後 `continue_plan` 只呼叫 1 次，收到的 `pending`、`ctx` 與存入時是同一個物件（`is`），答案是 `{int: str}`；<br>- 結果是 `plan`，`PENDING` 與 `PENDING_CTX` 都已清除；<br>- `json` 攔截 0 次。<br>重新執行一次（`at.run()`）之後，`PENDING` 仍是同一個物件。程式中 `pending` 只被存入、取出，再交給 `continue_plan`（`session.py:96`、`186-198`），沒有讀取它的屬性。DM-4 (3) 由 `test_ac6_item3_*` 證明 | 符合 |
| (7) SS-7 | Probe `test_p3b`：追問期間修改出發油量，結果是 TX-APP-CLARIFY-CANCELLED，`ChatMessage` 消失，`PENDING` 清除，`continue_plan` 0 次 | 符合 |
| (8) SS-5 | `stale_reason` 的實作在 `session.py:215-222`，欄位名稱依表單順序列出（`form.py:159-170`）。由 `test_ac8_*`、`test_ss5_*` 證明 | 符合 |
| (9) SS-8 | `form_messages` 在 `session.py:227-233`；`render_outcome` 在 `page.py:169-194`。Probe `test_p6`：PlannerUnavailable、RefuelUnsupported、PreparationFailed 三個情境與 BreakBlocked 前的 Clarification 都可以實際得到。文字與位置由 `test_ac9_*` 證明 | 符合 |
| (10) ER-1 | Probe `test_p5b`：分別讓 `start_plan`、`continue_plan`、`DemoBackend.new_context` 拋出 `Boom(secret) from KeyError(secret)`，`secret` 含座標樣式與路徑。三種情形的結果相同：<br>- 畫面上的錯誤只有 `[TX-APP-INTERNAL]`；<br>- 全部元素的 protobuf 文字中沒有哨兵、`Boom` 或 `KeyError`；<br>- 五個結果鍵都已清除；<br>- session state 中沒有例外物件。<br>六個 `except` 都是 `except Exception:`，不綁定例外，只設旗標：`main.py:20`、`demo.py:23`、`page.py:177`、`session.py:125`、`session.py:194`（APP-1 的 `backend.py` 不在本票範圍）。`except` 區塊內沒有建構任何輸入型別（ER-2），也沒有 `st.exception`、traceback 或 locals（ER-3） | 符合 |
| (11) PG-3、PG-5 | PG-3 的 `data_mode_label` 在 `page.py:79-89`，遇到未知的 `data_mode` 時拋出例外（fail closed）。「模擬」標籤只依 `backend.mode`（`page.py:245-246`）。PG-5 的 probe `test_p5c`：`page.render` 拋出含哨兵的 `RuntimeError` 時，兩個入口都只顯示 TX-APP-INTERNAL，沒有類別名稱或哨兵。控制例外不被 `except Exception` 捕捉（K11） | 符合 |
| (12) E-4 | `guard` 是每個測試都套用的 autouse fixture，建立在 `apptest_socketpair` 與 `no_network_no_llm` 之上。`anthropic.Anthropic` 的建構計數在每個測試結束時核對為 0 | 符合 |
| (12) E-7 | `test_e7_*` 在 K1 中通過。我另外逐字比對 U-3、U-6 三則、U-7、U-9 與期限未選時的說明，它們等於 DELTA 與 U-表的原文；TX-APP-DEMO-DATE 等於 CL-APP-9 引號內的文字；TX-APP-SELF-CHECK 與「期限」等字以 `import` 取自 (S) 常數，沒有複製 | 符合 |
| (12) E-8 | AST 測試涵蓋 DD-APP-3 白名單、CL-APP-1（只有 `backend.py` 可以匯入 `pace`，而且只限兩個名稱）、DD-APP-5 的禁止名稱、R-39-APP2-1（時鐘只來自 `backend.now()`）、ER-2 與 SS-4。我再以 grep 核對：`app/mtc_app/{form,page,session,texts}.py` 與兩個入口中，`.now()` 只出現在 `backend.now()`（`form.py:144`、`session.py:123`） | 符合 |
| (12) E-9 | Probe `test_p9` 以子行程 `python -I` 匯入。匯入 `mtc_app.page` 及正式入口的全部匯入之後，`sys.modules` 沒有 `anthropic`、`moto_copilot.planner.llm`、`mtc_demo`、`ui0_*` 或 `experiments`（`BAD1 []`）。匯入 `mtc_demo.backend` 之後，沒有 `anthropic`、`ui0_*` 或 `experiments`（`BAD2 []`） | 符合 |

### 4.2 CL-APP-1～10 與 follow-ups

- **CL-APP-1、R-39-APP2-2**：APP-2 的四個模組與兩個入口都不匯入 `moto_copilot.pace`。`texts.py` 經由 `from .backend import COMPONENTS` 間接載入 `pace`，但直接匯入它的只有 `backend.py`。符合。
- **CL-APP-3、R-39-APP2-1**：`now` 由 `backend.now()` 傳入 `new_context`（`session.py:123`）。符合。
- **CL-APP-6、R-40-1、R-40-2**：見 K5，diff 只有那一行。Probe `test_p8` 核對了兩件事。其一，UI-0 的 `APP_SOURCES` 恰好是四個 Skeleton 檔。其二，`SPEC_APP_FILES` 是 `app/` 下所有不以 `ui0_` 開頭的 13 個 `.py`，而三項延伸檢查確實會抓到違規：我把含 `open()`、`print()`、`exec()`、`eval()`、`st.success`、「P90」、「Google Maps」、「只留在本機」的暫存檔加入掃描範圍，對應的三個測試都失敗；移除這些檔之後，真實檔案全部通過。三項延伸檢查與 UI-0 原本的寫法相同或更嚴格，例如 UI-0 只禁止 `open`、`print`、`exec`、`eval` 的 `ast.Name` 呼叫，這裡也一樣。
- **CL-APP-7**：屬 APP-3，本票不適用。
- **CL-APP-8**：`loopback_socketpair` 只接受 AF_INET 的 stream socket，使用載入時保存的原始 `connect`，對象是它自己剛在 127.0.0.1 建立的 listener，並核對接受的對端就是自己的 client，否則拋出 `NetworkUsed`（`tests/app_support.py:150-188`）。Probe `test_p7` 核對：連到我自己在 127.0.0.1 建立的 listener 時，`socket.connect` 與 `create_connection` 都拋出 `NetworkUsed`；連到 192.0.2.1 同樣失敗；SOCK_DGRAM 被拒絕；`socketpair()` 的兩端互為對端，位址是 127.0.0.1。在 E-4 的範圍內。
- **CL-APP-9、R-40-3**：示範入口的日期 `disabled`，值等於目前情境的日期，下方 st.caption 是 TX-APP-DEMO-DATE（`form.py:143-148`、`258-260`；`page.py:202-205`）。正式入口的日期可以編輯，預設是 `backend.now()` 的日期。由 probe `test_p2` 與 `test_r40_3_*` 證明。符合。
- **CL-APP-10**：`render(backend, demo=None)`。頁面只依「是否傳入 `demo`」顯示 PG-4、FI-6、FI-7 與 CL-APP-9 的元件，「模擬」標籤只依 `backend.mode`，沒有依入口不同的判定。符合。
- **R-38-APP-1**：見 AC(6)。另外，Outcome 只以 `isinstance` 分派（`session.py:91-101`）；第二次 Clarification 與未知的 Outcome 都走 `_internal`（fail closed）。由 `test_ss3_a_second_*`、`test_er1_an_unknown_*` 證明。符合。
- **R-PLN-APP-2**：見 AC(10)。符合。
- **R-PLN-APP-3**：APP-2 的頁面只讀 PlanResult 的 `adopted_conditions.data_mode` 與 `route_request.origin.kind`（`page.py:83`、`240`）。結果區只顯示 TX-APP-IDLE。符合本票的部分。
- **TI-PLN-UX-1**：本票沒有路線錯誤的顯示，U-16 的文字沒有改動。不適用。

### 4.3 高風險類別（`decision-20261117-high-risk-categories.md` §5 的最低核對）

- **H-1**：
  - diff 中沒有憑證值（K7），也沒有讀取環境變數、`.env` 或 `st.secrets` 的程式（E-8 的 AST，以及 probe `test_p1` 的 `os.environ` 計數：app 讀了 0 次）。
  - 正式入口的設定狀態區塊只列 BE-3 的固定名稱，不顯示任何設定值。
  - 沒有付費呼叫的路徑：K10 中 `AnthropicTransport`、`SpendAuthorization`、`ValhallaClient` 的建構都是 0 次，測試中 `anthropic.Anthropic` 的建構計數也是 0；E-9 的子行程沒有載入 `anthropic`。
  - `git ls-files` 不含 `.env`（K6）。
- **H-2**：
  - `git ls-files` 不含 Bindings §5 列出的私有路徑（K6）。
  - 行程描述與目標 GPX 路徑不會在錯誤、提示、分頁或例外中回顯（AC(5)、AC(10)、`test_p1`）；`FieldValues`、`DemoChoice`、`DemoPanel`、`NotReady` 的 `repr` 不含使用者輸入。
  - 正式入口不開啟目標 GPX 的路徑（AC(1) 的 audit hook）；示範入口的路徑欄位是 `disabled`，值是情境的合成標籤。
  - diff 中的座標與檔名都是虛構的，但有一個哨兵不符合 DM-1 的位置慣例，見 F-1。
  - 是否與私人位置或真實檔名重合，需要私有資料才能核對，記為 NOT VERIFIED（第 7 節）。
- **H-3**：
  - 隱私說明照 U-7 裁決後的文字，沒有宣稱檔案只留在使用者的電腦上；U-3 照原文，含「無法保證擋下所有私人位置」。
  - 示範入口全程標示：頁首有「模擬」與 TX-APP-DEMO-BANNER，另有「示範情境（模擬）」與各欄位的示範說明。
  - 缺少元件的陳述是 TX-APP-NOT-READY 加 BE-3 的名稱，沒有「請稍後再試」。
  - 用語掃描沒有 P90、百分位、警特報、Google Maps、已驗證、只留在、本機等說法；「不是實驗結果」只以否定句出現。
  - worklog 把沒有執行的項目寫成 NOT RUN 或 NOT VERIFIED（worklog 第 14 節）；本 record 的結論都來自第 3 節實際執行的檢查。
- **H-4**：
  - APP-2 不顯示任何計畫狀態、規則結果或出發時間。Probe `test_p6` 涵蓋 `plan`（FEASIBLE、CONDITIONAL）、`infeasible`、`route_error`（兩種）、`evaluation_failed`、PlannerUnavailable、RefuelUnsupported、PreparationFailed 與 Clarification，畫面上都沒有任何狀態文字或「最晚的可行出發時間」。
  - Planner 的文字不改變任何狀態：頁面不讀 Planner 的文字，也不判定（DD-APP-4）。
  - 失敗、例外與未知的 Outcome 一律是 TX-APP-INTERNAL（明確錯誤），不會顯示成預設的計畫。
  - 追問回覆只放已答的題目，題號是 `int`；休息方向由後端決定，DM-4 (3)、(4) 的方向由 `test_ac6_item*` 核對。

### 4.4 Executor concerns 的判定

| ID | 我的判定 |
| --- | --- |
| C-0 | DA 已裁決（CL-APP-6）。實作只改了那一行（K5），修改後 `tests/test_ui0_skeleton.py` 全數通過（K1），三項延伸檢查確實生效（4.2）。**在契約內，結案** |
| C-1 | 屬 APP-3（CL-APP-7）。本票不適用 |
| C-2 | CL-APP-8 的條件 (1)～(3) 都由我獨立核對成立（4.2）。**在契約內** |
| C-3 | CL-APP-9 已實作並核對（4.2）。**在契約內** |
| C-4 | 瀏覽器中 FI-2 的行為交 APP-4（R-40-APP4-1）。不論哪一層擋下，任何到達 app 的兩位小數都由 FI-2 擋下（probe `test_p4`）。**在契約內，tracked（APP-4）** |
| C-5、C-6 | DA 已判在契約內。我的觀測一致：這些訊息只在當次執行顯示，SS-2 沒有增加鍵；PG-5 的部分畫面不含例外內容 |
| C-7 | Q-ACC-APP-1 尚未回覆，屬 acceptor。本票不適用 |

## 5. Findings

| ID | Severity | Blocking | 證據 | 依據 | 處置／owner |
| --- | --- | --- | --- | --- | --- |
| **F-1** | Low | 否 | `tests/test_app_page.py:64`：`SECRET = "ZQX-APP2-SECRET 24.1234, 120.5678 C:\\rider\\ride.gpx"`。這是用來證明「不回顯」的哨兵字串，但其中的座標落在台灣本島（約北緯 24°、東經 120.6°），已在本機 commit `f38aaae` 中（尚未 push）。數字是 1234／5678 的順序，看得出是虛構的；同一檔另有虛構檔名 `ride_0001.gpx`（第 707 行）。這些字串不是私有資料，我也沒有主張已外洩 | E-3「測試與示範資料全部是合成的（DM-1）」；DM-1「座標是 0°N、0°E 附近的虛構值」。依 H-2，diff 中的座標要能追溯到合成來源。這個哨兵可以追溯（worklog E-3 寫明是虛構的），但它不符合 DM-1 的位置慣例 | 非 blocking：風險很低，只是不符合字面慣例。建議之後需要座標樣式的哨兵時，改用 0°N、0°E 附近的值，例如 `0.1234, 0.5678`。是否在 push 之前（RB-1）要求替換，由 **acceptor／Orchestrator** 決定。是否與任何私人位置重合是 NOT VERIFIED（第 7 節） |

沒有 Critical、High 或 Medium 的 finding，也沒有任何 blocking finding。

## 6. Routing signals 與 non-blocking observations

**Routing signal（給 Design Authority；不是 blocking finding，不影響本 verdict）**

- **RS-40-01（SS-2 的鍵名）**：SS-2 寫的鍵是 `outcome`、`pending`、`pending_ctx`、`submitted`、`result_meta`、`demo_case`，並說「全部在 `session.py` 定義為常數」。實作的常數值是 `mtc-outcome`、`mtc-pending`、`mtc-pending-ctx`、`mtc-submitted`、`mtc-result-meta`，只有 `demo_case` 是字面值（`session.py:35-40`）。目前功能不受影響，因為所有程式都經由這些常數存取。**問題**：SS-2 與 PG-4 以反引號寫出的鍵名，是 session state 鍵的字面值，還是常數的概念名稱？若是字面值，APP-2 要在之後的 rework 改名嗎？還是 DA 以 clarification 接受目前的前綴？APP-3、APP-4 的測試若以字面值讀取 session state，會受這個答案影響。

**Non-blocking observations**

- **OBS-1（transitive import，owner：SPEC-APP 的 SIA／DA 知悉）**：DD-APP-3 允許匯入 `moto_copilot.planner.run`，而它本身就會載入 `moto_copilot.ingest.*` 與 `moto_copilot.routing.valhalla`（K12；APP-1 的 `backend.py` 同樣如此）。E-9 的清單不含這兩者，所以我把 DD-APP-3 的「不匯入 `ingest`、`routing` 的 `valhalla`」讀成「`app/` 的程式不直接 import 它們」；這也是與「允許 `planner.run`」同時成立的唯一讀法。K10 證明沒有建立任何 `ValhallaClient`。SIA 核對 SAPP-AC5 時應採同一讀法，或由 DA 另行寫明。
- **OBS-2（callback 不在 PG-5 的 try 內，owner：APP-4 Executor 知悉，DA 知悉）**：載入情境按鈕的 `on_click=_load_case`（`page.py:92-108`、`117`）由 Streamlit 在 script 執行之前呼叫，不在入口的 `try/except Exception` 之內；1.67.0 的 `client.showErrorDetails` 預設是 `full`（K11），`.streamlit/config.toml` 沒有設定它。所以這個 callback 若拋出例外，畫面會顯示 traceback。目前這個 callback 只讀合成的 `preset` 與選單的情境代號，沒有使用者輸入，也沒有實際會拋出例外的路徑，所以沒有 H-2 風險。之後若有任何 callback 處理使用者輸入，需要同樣的 fail-closed 處理。
- **OBS-3（正式入口的資料模式標籤，owner：DA 知悉）**：正式入口沒有結果時，依 PG-3 以 Snapshot Mode 開關（預設關閉，worklog D-8）顯示「真實 API」（gray）。這符合 PG-3 的字面；它描述的是下一次規劃的資料模式，不表示 API 已設定。若 DA 認為 v1 不能規劃時這個標籤可能被誤讀，屬 SPEC-APP 的修訂。

## 7. NOT VERIFIED

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 測試哨兵中的座標 `24.1234, 120.5678` 與檔名 `ride_0001.gpx`、`C:\rider\ride.gpx` 是否與騎士的任何私人位置或真實檔名重合 | 需要私有資料才能核對；依 RB-7，我沒有取得 | acceptor |
| 真實 GPX、真實 Profile 與真實檔名在介面上的表現（NV-APP-REAL） | 不在本票範圍；需要私有資料 | acceptor（RB-7） |
| 瀏覽器中 FI-2 的前端行為；實際啟動 Streamlit 伺服器；375 像素寬度與鍵盤操作 | 只用 AppTest，依派工沒有啟動伺服器或瀏覽器 | 不需要額外 authority；APP-4（R-40-APP4-1） |
| 真實 Planner 與 LLM API；AB-1、AB-9 的實際執行 | NOT RUN（W-PLN-LIVE BLOCKED；本 review 沒有任何 API 呼叫） | acceptor（RB-4、RB-3） |

本 review 沒有網路、GitHub、Codex、API 或 LLM 呼叫；沒有建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`（K10 只把它們的建構子換成會拋出例外的計數函式，計數為 0）；沒有執行 `experiments/` 下任何腳本（K1 的全套 pytest 依派工執行，其中既有測試會匯入 `experiments` 的模組）；沒有修改、stage 或 commit 任何追蹤中的檔案。

Verdict: PASS
