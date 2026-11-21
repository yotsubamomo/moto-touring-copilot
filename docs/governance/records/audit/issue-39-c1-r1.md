# Audit record — Issue #39（SPEC-APP APP-1）R1，cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`，Issue 引用 commit `726c32e`；§6.0、§6.1）→ GitHub Issue #39（內文以派工 pack 的逐字副本為準，UTF-8 SHA-256 `95093986868e1b84cfe0a43a028ed67f724b8841f69153803c955cf75b1a7d9e`，與 run record 第 4 節相同）。呼叫的後端契約：`derivation-spec-pln.md`（RN-1～RN-3、TL-*、LM-6、AS-4、CL-PLN-10／23／24）、`derivation-spec-con.md`、`derivation-spec-val.md`；`decision-20261121-spec-pln-phase-acceptance.md` §6 |
| 受審 subject | branch `oc1-run5-app`；detached HEAD `6576b8e3707148c539c99f95b0ed93fcd5cbb6d7`（dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/cl39r1`）。BASE `78ed355`。實作 commit `7cb3701`；`6576b8e` 只有 worklog |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**。**不是** Spec Integration Audit |
| 角色 | `primary_reviewer`（`gov-primary-reviewer`；R-PR Claude-path substitution，run record 事件 7、8） |
| 高風險類別 | H-3、H-2、H-4（依 `decision-20261117-high-risk-categories.md` §5 的最低核對，第 4 節） |
| Verdict 格式 | 派工者的 Claude-path 覆寫指定最後一行為 `Verdict: PASS` 或 `Verdict: BLOCKING`（取代 role definition 的 `VERDICT: CLOSURE` 形式），本 record 依覆寫 |

## 0. Assurance（Bindings 第 5 節的兩欄）

### (a) Context independence 四項 properties

| Property | 滿足方式 |
| --- | --- |
| Independent context | 以 Agent tool 派工的 `gov-primary-reviewer`，非 fork，fresh context（run record 事件 8，agentId `a075e2a307dfb6df5`，由派工者記錄）。派工內容是 bounded pack：契約與 record 的路徑、subject SHA、Issue 內文、要執行的檢查。pack 把 Executor 的 concerns C-1～C-4 列為「待判定的項目」，沒有附 Executor 的結論；本 record 的每一項判定都由我自行讀檔、執行測試與 probe 得到，worklog 只當作待驗證的主張 |
| Verifiable binding | 由派工者依 Bindings 第 3.6 節核對並記在 run record（事件 8 之後的事件）；本 record 不自述 binding |
| Autonomous access | 我以 Read、Grep、Bash 自行讀取 worktree 的程式、測試、records 與 git 歷史，並自行執行 full pytest 與三支 probe（第 2 節） |
| Self-written record | 本檔由我以 Write 工具直接寫在主 checkout 的 audit 路徑；沒有 stage、沒有 commit |

### (b) Model diversity

無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）。依據：Executor 的 mapping 與 binding 見 run record 事件 4、5（`gov-executor`，`claude-opus-5-5`／`high`，agentId `a836d0138b120127e`，214 則符合）；本 review 是 `gov-primary-reviewer`（`claude-opus-5-5`／`high`），原 mapping Codex `gpt-6.1-sol` 因 usage limit 當次不可用（run record 事件 7，主 checkout commit `5a6ca8f` 的 run record；我以 `git show 5a6ca8f:<path>` 從共用的 object database 讀取，沒有讀主 checkout 的工作檔）。不主張 diversity。

## 1. 範圍

Issue #39 §6.1 的全部範圍：`app/mtc_app/__init__.py`、`app/mtc_app/backend.py`（BE-1～BE-5）、`app/mtc_demo/{__init__,fixtures,scripted,cases,backend}.py`（DM-1～DM-6）、`tests/app_support.py`、`tests/test_app_backend.py`；AC(1)～AC(8)；§6.0 的 E-1～E-9（APP-1 適用的部分）；DD-APP-3、DD-APP-5、DD-APP-7；FM-6；worklog 的 concerns C-1～C-8。排除（§6.1）：頁面與文字（APP-2）、結果的呈現（APP-3）、正式的元件提供者（W-APP-CONF）。

## 2. 我執行的檢查（指令與結果）

所有指令都以 `cd /c/Users/yotsu/AppData/Local/Temp/cl39r1 || exit 1` 開頭，使用 worktree 自己的 `.venv/Scripts/python.exe`，`PYTEST_DEBUG_TEMPROOT=C:/Users/yotsu/AppData/Local/Temp/cl39r1/.venv/tmp`。

| # | 指令 | 結果 |
| --- | --- | --- |
| K1 | `git status --short`；`git log --oneline -6` | 開始時乾淨；HEAD `6576b8e`，其下 `7cb3701`、`78ed355` |
| K2 | `git diff --stat 78ed355..6576b8e` | 10 個檔、2834 行新增、0 刪除：§6.1 的 7 個 `app/` 檔、`tests/app_support.py`、`tests/test_app_backend.py`、`docs/governance/records/worklog/issue-39.md` |
| K3 | `git diff --name-only 78ed355..6576b8e -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py DESIGN.md README.md prototype pyproject.toml .streamlit .gitignore tests/conftest.py tests/routing_synthetic.py \| wc -l` | `0` |
| K4 | `git diff --diff-filter=MDR --name-only 78ed355..6576b8e \| wc -l` | `0`（沒有修改或刪除任何既有檔） |
| K5 | `git diff --name-only 78ed355..6576b8e -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite \| wc -l` | `0`：FM-6 的 16 個檔（`decision-20261120-e1-freeze-preparation.md` §1.2）與 `ingest/`、`pace/`、`experiments/e1_lite/` 下沒有變更、沒有新增 `.py`；分析計畫檔沒有變更 |
| K6 | `git ls-files -- 'data/*' '.env' \| wc -l` | `0` |
| K7 | `python -m pytest -q`（full） | **`10261 passed in 397.39s`**，沒有 failed／error |
| K8 | `python -m pytest -q -rxX tests/test_app_backend.py` | `118 passed in 23.48s`；沒有 xfail／xpass |
| K9 | `grep -rnE "pytest\.(mark\.)?(skip\|xfail)\|importorskip" tests/` | 沒有任何命中（`grep -rnE "xfail\|skip" tests/` 的命中只是 docstring 與變數名） |
| K10 | 測試後 `git status --porcelain --untracked-files=all`（排除 `__pycache__`） | 空：測試沒有在 repo 留下新檔 |
| K11 | probe `.venv/tmp/probe39.py`（`python -I`，`sys.addaudithook` 記錄每一個 `open` 與 `socket.*` 事件） | 見第 3 節 P1～P3 |
| K12 | probe `.venv/tmp/probe39b.py`（audit hook，含 `os.open` 的 flags） | 見第 3 節 P4 |
| K13 | 兩個 `python -I -c` 子行程（`sys.path` 只加 `src`、`app`）：匯入 `mtc_app`、`mtc_app.backend`；匯入 `mtc_demo` 與其四個子模組 | 前者：`anthropic`、`experiments*`、`mtc_demo*`、`ui0_*`、`moto_copilot.planner.llm*`、`*http_transport*` 都不在 `sys.modules`。後者：`anthropic`、`experiments*`、`ui0_*`、`http_transport` 都不在；`moto_copilot.planner.llm*` 有載入（DD-APP-3 允許 `mtc_demo` 匯入它） |
| K14 | `grep -nE "\bopen\(\|write_text\|write_bytes\|logging\|print\(\|os\.environ\|getenv\|secrets\|dotenv\|\.exception\|unsafe_allow_html\|SpendAuthorization\|AnthropicTransport\|ValhallaClient\|import os\|subprocess\|socket\|urllib\|requests\|httpx" app/mtc_app/*.py app/mtc_demo/*.py` | 只有 `cases.py` 的 `break_requests`、`refuel_requests` 欄位名（`requests` 的子字串），沒有任何真實命中 |
| K15 | `grep -rnE "P90\|百分位\|percentile\|警特報\|Google\|已驗證\|validated\|只留在\|stays only\|real run\|actual" app/mtc_app app/mtc_demo` | 只有 `cases.py:11`、`scripted.py:12` 的否定句（"not a real run"） |
| K16 | 讀 `src/moto_copilot/pace/table.py`（`timed_rows`、`classify`、`build_pace_table`）、`planner/assemble.py` 第 685～708 行（AS-4 的 `rule5_gate`）、`routing/source.py` 的 `get_route`、`planner/llm/privacy.py` 與 `steps.py` 的 LM-6 使用、`planner/types.py` 的 `Rule3Input`、`plan/texts.py` 的 `checkpoint_label`、SPEC-001 4.7、4.10 | 用於第 3、5 節的判定 |

## 3. Probe 結果（我自己的觀測）

- **P1（BE-2，AC(1)）**：在 audit hook 與計數用的 `os.environ`／`os.getenv` 替身下建立 `ProductBackend()` 並呼叫全部方法：`readiness()` ＝ `('planner', 'vocabulary', 'profile', 'pace', 'resolver', 'sources', 'rule3')`（與 BE-3 的順序相同）；`profile_summary()`、`vocabulary_names()`、`margin_basis()` 都是 `None`；`form_extras()` 的 repr 是 `FormExtras(has_target_gpx_ref=False, has_target_gpx_label=False)`；**環境變數讀取 0 次、`open` 事件 0 個**。在另一個例外的 `except` 區塊內呼叫 `new_context`：`RuntimeError('new_context was called while components are missing (BE-1)')`，`__cause__`、`__context__` 都是 `None`。
- **P2（BE-4，AC(2)，H-2 的 fail closed）**：以我自己的合成資料（T001～T003，與測試不同的代號）：手算 9 段、各類別 2／3／2 趟、9.0 km，與 `profile_summary_from` 相同。三種畸形輸入（合格列的 `length_m` 是含座標樣式的字串；不可雜湊的 `trip_id`；`trip_ids` 中放秘密字串）都是固定訊息的 `ValueError`，`args` 不含秘密字串，沒有例外鏈。`MappingProxyType` 的表頭是固定訊息的 `TypeError`。
- **P3（DM-4，AC(3)～(5)；H-2、H-3、H-4）**：以 `PlanForm`（我自己依 FI-4 組成，沒有用 `tests/app_support.py`）對 17 個情境各跑 `run.start_plan`（三個追問情境再 `run.continue_plan`）：
  - Outcome 類別、`result_kind`、推薦候選的 `plan_status`、`planner_text_status`、各輪 `stop_reason` 與 DM-4 的 17 項逐一相符（例：`feasible-attached` → `plan`／FEASIBLE／`attached`／`['found']`；`conditional-rejected` → CONDITIONAL／`rejected`；`replan-infeasible` → `infeasible`／`[None, None, 'max_replans']`；`break-blocked` → `Clarification` → `BreakBlocked`；`form-blocked` → `FormBlocked`，transport 0 次）。
  - 每一個 PlanResult 與 ClarificationRequest 的 `plan.validate_plan_response` 都是 `[]`。
  - 每一次規劃的 transport 呼叫：最多 3 次（`round-trip-break-direction`、`replan-found`：1＋1＋1；`replan-infeasible`：1＋2＋0），`unknown` 都是 0（RN-3 ≤ 4）。
  - 情境 (3) 的推薦候選 `fuel_plan.checkpoints`：`CP01 start`、`CP04 fuel_station（計畫加油）`、`CP05 turnaround`、`CP06 fuel_station（計畫加油）`、`CP08 end`；`turnaround_checkpoint_id` 是 CP05：去程與回程各一個計畫加油的檢查點（S21）。
  - 結果中的注入證據（`EV-DUSK`、`EV-STATION`、`EV-ROAD`、`EV-FORECAST`）都是 `simulated`／`simulated = True`；`EV-ETA`、`EV-PROFILE`、`EV-ROUTE` 由後端依 AS-6 標為 `local_derived`、`local_config`、`snapshot`（RS-11 的示範標示屬 APP-3）。
  - 全程沒有 `socket.*` 事件；`anthropic` 沒有被載入（這個 probe 沒有假的 `anthropic` 模組）；以寫入模式開啟的檔案只有 3 個，都在 `mtc-demo-xy3fedl6` 之下。
- **P4（DM-2 的寫出位置，含 `os.open`）**：第一次呼叫 `snapshot_store` 時，除了 `mtc-demo-…` 下的三份 `SN-*.json`（模式 `x`），還有一個 `os.open` 寫入事件 `C:\Users\yotsu\AppData\Local\Temp\gfu48ola`：這是標準函式庫 `tempfile` 第一次決定暫存目錄時建立並立即刪除的探測檔（`tempfile._get_default_tempdir`），不在 repo 內，內容不是資料。見 OBS-1。

## 4. AC、E-*、DM-*、BE-* 與高風險類別的逐項結論

### 4.1 AC(1)～AC(8)

| AC | 結論 | 證據 |
| --- | --- | --- |
| (1) BE-2 | 符合 | `app/mtc_app/backend.py:47-56`（BE-3 的 `COMPONENTS` 與 record 的 BE-3 列逐字相同；測試 `test_ac1_be3_…` 讀 record 比對）、`:228-257`（`ProductBackend`）；P1；測試 `test_ac1_be2_…`（以 monkeypatch 計數 `os.environ`、`os.getenv`、`builtins.open`、`io.open`、`os.open`、`Path` 的讀寫方法） |
| (2) BE-4 | 符合 | `backend.py:134-203`；`profile_summary_from` 只以 `pace.timed_rows(rows, header["trip_ids"])` 取得計時路段（`:173-183`），以表頭 `category_scheme` 的門檻與 `pace.classify` 分類（`:195`；與 `build_pace_table` 的 `_category_pace` 相同的分類），逐類別核對路段數等於 `n_segments`（不符：固定訊息 `ValueError`）；`rows=None` 時 `total_km` 與各類別 `n_trips` 是 `None`；`repr` 只有數目。P2 與 12 個 BE-4 測試 |
| (3) DM-4 | 符合 | `app/mtc_demo/cases.py:129-199`；P3；`test_ac3_dm4_every_item_comes_from_the_real_backend`（17 項參數化）與 item 測試 |
| (4) DM-5 | 符合 | `app/mtc_demo/scripted.py`：以 `system` 等於 `prompts` 的三個常數判斷步驟、用完或不認得是 `TransportFailure("api_error")`、`__slots__` 只有回覆清單與計數。測試的 `CountingTransport` 在 transport 內以 `planner.llm.privacy.serialized_problem` 與 `outgoing_problem`（與 `planner/llm/steps.py:209-211` 送出前使用的同兩個函式）只計數；fixture 在每次規劃後核對 ≤ 4 次 |
| (5) DM-3 | 符合 | `fixtures.py:166-170`（`evidence_row` 一律 `simulated`）、`:202-238`（合成規則 3）；P3；`test_ac5_*` 的 PASS／FAIL／UNKNOWN 都通過 `validate_rule_result` |
| (6) DM-2 | 符合 | `fixtures.py:377-391`（每個行程一次的 `mkdtemp(prefix="mtc-demo-")`，空 store 是同一目錄的子目錄，`atexit` 刪除）；P3、P4、K10；`test_ac6_*` 含 `git status --porcelain -- app tests` 的前後比對 |
| (7) DM-1 | 符合 | `fixtures.py:88-101`（0°N、0°E 附近以公式產生）；`test_ac7_*` 掃描幾何、定義、加油站、三張配速表軌跡、快照形狀與請求位置、GPX 位元組（> 1000 點）、全部地名與全部字串常數 |
| (8) E-4、E-8、E-9 | 符合 | E-4：`tests/app_support.py:37-55` 的 guard（autouse）與兩個證明它生效的測試；`anthropic.Anthropic` 以假模組計數為 0。E-8：AST 測試與 K14。E-9：子行程測試與 K13。DD-APP-3 中 `mtc_app/backend.py` 匯入 `moto_copilot.pace` 見 C-1（routing signal，不是 finding） |

### 4.2 E-1～E-9

- E-1：K7、K8、K9（10261 passed；沒有 xfail／skip；`tests/test_ui0_skeleton.py`、`tests/test_streamlit_theme.py` 與其他既有測試沒有修改，K4）。worklog §10 附完整輸出。
- E-2：worklog §6 逐條對應 AC 與測試名稱；我以 K8 與程式閱讀核對過那些測試存在且斷言所述內容。
- E-3：K6；diff 中的座標全部是公式產生的 0°N、0°E 附近的值，地名都以「示範」開頭，沒有真實檔名（K15、AC(7)）。
- E-4、E-8、E-9：4.1 第 (8) 列。E-9 對 `mtc_app.page` 的部分屬 APP-2（C-8）。
- E-5：K2～K5（我以 pack 的 BASE `78ed355` 重算；worklog 以派工時的 `d264546` 為 BASE，差別只有 Orchestrator 的 record-only commit `78ed355`）。
- E-6：worklog §8 有 H-3／H-2／H-4 的 self-verification；本 record 第 4.3 節是 audit 的核對。
- E-7：APP-1 的 AC(8) 沒有列 E-7；新的介面文字只有 BE-3 的七個名稱，逐字相同（K15 也沒有禁用說法）。

### 4.3 高風險類別（§5 最低核對）

- **H-3**：示範的每一個模組說明都寫明資料是合成的、Planner 的回覆是腳本、不是語言模型的表現、不是實際執行、不是 AB-1／AB-9／E1 Lite／E2（`mtc_demo/__init__.py`、`scripted.py:1-13`、`cases.py:1-11`、`backend.py:1-15`、`fixtures.py:1-23`）；情境的 `label` 一律以「示範：」開頭（`cases.py:75-77` 在建構時檢查）；注入證據都是 `simulated`（P3）。K15 沒有 P90、百分位、警特報、Google Maps、已驗證、「只留在電腦上」的說法。worklog 的 PASS 都有實際執行的輸出；NOT RUN 的項目（真實 API、真實資料、AppTest）有標明。本 Ticket 沒有開啟保留行程的程式路徑（`fixtures.py` 沒有任何讀檔）。
- **H-2**：K6；`mtc_demo` 的唯一寫檔是 DM-2 的暫存目錄（P3、P4；OBS-1 是標準函式庫的探測檔）；送給 transport 的每一份文字都通過 LM-6（AC(4)；transport 不保存 `user_text`）；新的公開出口（`FormExtras`、`profile_summary_from`、`DemoBackend`、`DemoScript`、`Failure`、`DemoCase`）的錯誤訊息固定、不回顯輸入、在公開出口清除例外鏈（`backend.py:64-72` 的 `_raise`；P1、P2；`test_be5_*`、`test_dm6_an_unknown_case_is_refused_without_echoing_it`）；repr 不含輸入（`test_dm6_the_reprs_show_nothing_of_the_inputs`）。`DemoResolver` 在 `data_mode != "snapshot"` 時回傳 `routing_unavailable`（`fixtures.py:447`），`get_route` 只以 `snapshot_mode=True` 或 `TargetGpxRequest` 呼叫；`routing/source.py` 的 Snapshot Mode 分支不使用 client（不會建立 `ValhallaClient`）。沒有需要私有資料才能核對的項目。
- **H-4**：產生 RuleResult 的程式只有 `mtc_demo/fixtures.py` 的 `_DemoRule3`（`:214-228`），模組說明寫明 "NOT an implementation of rule 3"（`:20`）；`mtc_app` 不匯入 `mtc_demo`（K13；AST 測試），所以正式入口到不了合成規則 3。合成規則 3 拋出例外時結果是 `evaluation_failed`（P3），不是 PASS 或預設值；沒有路況來源時規則 4 是 UNKNOWN；計畫狀態與規則結果都由 `run.start_plan`／`continue_plan` 產生，示範後端沒有建構任何 Outcome；被規則 5 拒絕的 Planner 文字不在 `explanation`（`conditional-rejected`）。

## 5. Executor concerns 的判定

| Concern | 判定 | 說明 |
| --- | --- | --- |
| **C-1**（`mtc_app/backend.py` 匯入 `moto_copilot.pace` 的 `timed_rows`、`classify`） | **Routing signal → Design Authority**（契約內部不一致；不是 finding） | DD-APP-3 的 `mtc_app` 允許清單沒有 `moto_copilot.pace`（也沒有列為禁止）；BE-4 卻指定 `mtc_app/backend.py` 的 `profile_summary_from` 以 `pace.timed_rows` 計算，並要求逐類別核對計時路段數與 `n_segments`、計算各類別的趟數。`timed_rows` 只篩選、不分類（`pace/table.py:71-74` 的說明），所以逐類別的計數必須以表頭門檻重新分類；`classify` 是 `build_pace_table` 本身使用的分類函式，用它是讓計數與 `n_segments` 一致的唯一不重造邏輯的做法。執行期沒有新的暴露：`planner.run` 本來就會載入 `moto_copilot.pace`（K13 也看得到）。實作把例外限定在 `backend.py` 與這兩個名稱，E-8 的白名單同樣只限這一處 |
| **C-2**（RS-6 與 AS-4／SPEC-001 4.10） | **Routing signal → Design Authority**（Spec 衝突；不影響 APP-1，APP-3 實作 RS-6 之前必須裁決） | 已核對：`planner/assemble.py:702-706` 把 `final = template_text + attached` 只用於規則 5 的檢查，`explanation["text"]` 是 `template_text`，`planner_text` 另放一欄；SPEC-001 4.10 也寫 `planner_text`「顯示在 `text` 之後」。RS-6 卻寫「`attached` 時 `explanation.text` 必須以 `planner_text` 結尾」，否則是程式錯誤（ER-1）。照字面實作，每一個 `attached` 的結果都會顯示 TX-APP-INTERNAL。P3 的情境 (1)、(3)～(5)、(15)～(17) 都是 `attached`，證據是 `test_concern_rs6_…`（`tests/test_app_backend.py:574`） |
| **C-3a**（BE-1 加上 `now()`） | **Routing signal → Design Authority**（Spec 缺口；低風險） | SS-1 寫「`now` ＝ 後端的時間來源」、DM-6 給示範後端 `clock`，但 BE-1 的方法清單沒有對應的方法。`now()` 是唯一能讓 SS-1 透過接縫取得時間的形狀；不改變任何判定 |
| **C-3b**（`ProductBackend.form_extras()` 回傳 `FormExtras(None, None)`） | **在契約內** | BE-2 明列回傳 `None` 的是 `profile_summary()`、`vocabulary_names()`、`margin_basis()` 三項；BE-1 把 `form_extras()` 的型別定為 `FormExtras`；BE-5 的「正式入口 v1 一律 `None`」指的是兩個欄位。AC(1) 的「其他方法回傳 `None`」依 BE-2 讀，不另外 route |
| **C-4**（`fuel_plan.checkpoints` 沒有站名） | **Routing signal → Design Authority**（影響 APP-3 的 RS-13；不影響 APP-1） | 已核對：SPEC-001 4.7 的 FuelCheckpoint 沒有 `name` 或站的參照；FU-1 只列起點、計畫加油站、折返點與終點。RS-13 的「檢查點標籤」只能以 `plan.texts.checkpoint_label(None, "fuel_station", checkpoint_id)` 組成，結果是「加油站（RS-…-CP04）」，畫面會出現檢查點代號。同一座站在兩程各一列只在兩程都計畫加油時出現（情境 (3) 因此這樣設計，P3） |
| C-5（REPLAN 腳本中的檢查點代號是常數） | 在契約內；維護事項 | `cases.py:106`；快照或路線目錄規則改變時測試會失敗而不會默默通過。Owner：之後修改 `cases.py` 的 Executor |
| C-6（`planner.run` 間接載入 `ingest`、`routing.valhalla`、`urllib.parse`） | 在契約內；給 DA 知悉 | DD-APP-3 約束的是 `app/` 自己的匯入；E-9 的禁止清單不含這些模組；K13 確認沒有 `anthropic`、`planner.llm`（`mtc_app` 側）與 `http_transport` |
| C-7（示範日期固定為 2026-11-22） | 在契約內 | 結果仍由後端產生；示範說明屬 APP-2（TX-APP-DEMO-SCRIPT） |
| C-8（E-9 的 `mtc_app.page`） | 在契約內 | `page.py` 屬 APP-2，APP-2 以 `mtc_app.page` 與 `main` 重跑 E-9 |

## 6. Findings

**沒有 blocking finding。** 下列是 non-blocking 的觀察。

| ID | Severity | Blocking | 內容與證據 | 依據 | Disposition／Owner |
| --- | --- | --- | --- | --- | --- |
| OBS-1 | Low | 否 | DM-2 的寫出位置測試（`tests/test_app_backend.py:819-850`）只替換 `builtins.open` 與 `io.open`，看不到 `os.open` 層級的寫入。P4 以 audit hook 觀測到一個在 `mtc-demo-` 目錄之外的寫入：標準函式庫 `tempfile` 第一次決定暫存目錄時，在系統暫存目錄建立並立即刪除的探測檔。它是 DM-2 指定的 `tempfile.mkdtemp` 本身的行為，不在 repo 內、不含資料；`SnapshotStore` 本身的寫入都在 `mtc-demo-` 之下 | DM-2、DD-APP-5 的「這是 `app/` 唯一的寫檔」 | 不需要修改 APP-1。若之後要宣稱「沒有任何其他寫檔」，APP-4（或 SPEC-APP 的 SIA）改以 `sys.addaudithook` 觀測寫入，並把標準函式庫的探測檔寫明為已知例外。Owner：APP-4 Executor（可選）；DA 知悉 |
| OBS-2 | Low | 否 | `profile_summary_from` 只接受 `curv-tercile-<N>-<N>`（各 1～4 位數）的 `category_scheme`（`app/mtc_app/backend.py:60`、`:148-152`），其他寫法以固定訊息的 `ValueError` 拒絕。`build_pace_table` 只產生這個格式，所以 v1 沒有問題；`contracts/schemas.py` 對 `category_scheme` 只要求 `_NAME`。這是 fail closed，不是缺陷 | BE-4 | 併入 C-1 的 DA 確認；G-ING／W-APP-CONF 接上真實配速表時照這個限制核對（TI-APP-ING-1、TI-APP-CONF-1）。Owner：DA 知悉 |

## 7. 給 Design Authority 的 routing signals（required authority = Design Authority）

1. **RS-APP1-1（C-1）**：DD-APP-3 的 `mtc_app` 允許清單沒有 `moto_copilot.pace`，BE-4 卻指定 `mtc_app/backend.py` 的 `profile_summary_from` 以 `pace.timed_rows` 計算。BE-4 是否構成 `mtc_app/backend.py` 匯入 `moto_copilot.pace` 的例外？若是，範圍是否包含 `classify`（以表頭 `category_scheme` 的門檻重新分類，好讓逐類別的路段數能與 `n_segments` 核對、並計算各類別的趟數），並且只接受 `curv-tercile-<c1>-<c2>` 的寫法（OBS-2）？若不是，指定的替代做法是什麼（例如由呼叫者傳入分類後的計數，或把 `profile_summary_from` 移到 `mtc_demo`）？
2. **RS-APP1-2（C-2，APP-3 實作 RS-6 之前必須裁決）**：RS-6 寫「`attached` 時 `explanation.text` 必須以 `planner_text` 結尾；不以它結尾是程式錯誤（ER-1）」，但已 phase-accepted 的 AS-4（`planner/assemble.py:702-706`）與 SPEC-001 4.10 讓 `explanation.text` 只含固定模板，`planner_text` 另放一欄，顯示在 `text` 之後。RS-6 是否改為「模板是 `explanation.text`；`attached` 時另外顯示 `planner_text` 與 `st.caption("Planner 的補充說明")`」，並刪除「`text` 不以 `planner_text` 結尾是程式錯誤」這一句？或要求其他的一致性檢查？
3. **RS-APP1-3（C-3a）**：BE-1 的 `AppBackend` 是否加入 `now() -> datetime`（附時區），作為 SS-1「`now` ＝ 後端的時間來源」與 DM-6 `clock` 的介面？`ProductBackend.now()` 回傳目前的 `+08:00` 時間是否可以接受？（C-3b 在契約內，不需要裁決。）
4. **RS-APP1-4（C-4，APP-3 實作 RS-13 之前）**：FuelCheckpoint（SPEC-001 4.7）沒有站名或站的參照，RS-13 的「檢查點標籤」只能以 `checkpoint_label(None, "fuel_station", checkpoint_id)` 組成，畫面會出現「加油站（RS-…-CP04）」這種檢查點代號。RS-13 是否接受這個 TX-CPLABEL 的標籤？或要在不修改 `planner/` 的前提下另外指定站名的來源（例如 PlanResult 中的其他欄位）？如果需要後端提供站名，那是新的 work item 而不是 APP-3 的範圍，請一併確認。

## 8. NOT VERIFIED／NOT RUN

- **NOT RUN**：真實 API、真實 Planner、真實路線服務、真實資料（W-PLN-LIVE、G-SRC、W-VAL-R3、RB-7）；AB-1、AB-9、E1 Lite、E2。本 Ticket 不需要，也沒有執行。
- **NOT RUN**：Streamlit 的啟動與 AppTest（APP-2、APP-4 的範圍）。
- 沒有需要私有資料才能核對的項目。我沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有執行 `experiments/` 下任何檔；沒有網路、GitHub、API 或 LLM 呼叫；沒有建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`。
- 「座標 ≤ 1 度」「地名以示範開頭」的結論只涵蓋 AC(7) 測試與 P3 掃描到的範圍（第 4.1 節）。

## 9. 我建立的檔案

只有本 record，以及 worktree 內 git-ignored 的 `.venv/tmp/probe39.py`、`.venv/tmp/probe39b.py` 與 pytest／`__pycache__` 的快取。沒有修改、stage 或 commit 任何追蹤中的檔案。

Verdict: PASS
