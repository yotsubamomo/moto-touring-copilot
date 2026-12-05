# Audit record — Spec Integration Audit：SPEC-APP（R1，cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-APP v1（`docs/governance/records/decisions/derivation-spec-app.md`，subject 上 SHA-256 `a8ceef1a2b588a318d333970b6031a54a9bd41a6b6c89d264cc3371f72a471c6`；§3、§4、§5、§6.0～§6.4、§7、§8.1、§8.2、§9、§13 CL-APP-1～19）→ GitHub Issues #39～#42（內文由派工 pack 逐字提供，UTF-8 SHA-256 分別為 `95093986…7d9e`、`e9b82c4f…7d02`、`eee735b0…0341`、`541152f9…08f5`，與 run record 第 4 節相同；未呼叫 GitHub）。另依 `decision-20261121-issue39-qda.md`、`-issue40-qda.md`、`-issue41-qda.md`、`decision-20261126-issue42-qda.md`（SHA-256 `1c727b6c…dc25`）與 pack 所列的跨 Spec 契約 |
| 受審 subject | branch `oc1-run5-app`；detached HEAD `f3a6f15e0d955982f846974df406fc4f11253c8b`（dedicated worktree `C:/Users/yotsu/AppData/Local/Temp/clsiaapp`，`git status` 開始與結束都為空）；BASE `726c32e`（SPEC-APP derivation commit）。SPEC-APP 的實作 commits：`7cb3701`（#39）、`f38aaae`、`d3a2ad1`（#40）、`14858e8`、`10d12da`（#41）、`20f2e97`（#42） |
| Audit 種類 | **Spec Integration Audit of SPEC-APP（治理 §4.7），R1，cycle 1（不是 Ticket audit，也不是任何 Ticket audit 的 R3）**。SPEC-APP 不是 OC-1 最後一份未結 Spec，所以第五範圍的「全部 derived Specs 合起來涵蓋整個 boundary」核對不在本次；只核對 §7 的分配與 OC-1 一致、不與先前的 Spec 重疊或矛盾 |
| 角色 | `primary_reviewer`（Claude path：`gov-primary-reviewer`；R-PR：本次派工 Codex 回報 usage limit、agy 無法以 stdin 接受 pack，見派工者的 run record 事件 44） |

## Assurance

**(a) Context independence（治理 §2.3 四項 properties）**
1. **Independent context**：以 Agent tool 的非 fork subagent 派工，從空白 context 開始；沒有繼承 Executor、Orchestrator 或先前 reviewer 的對話。派工內容只有 pack（契約、subject、紀錄的路徑與 Issue 內文）與 Claude path 的覆寫；worklog 與先前 audit records 只當作待驗證的主張。
2. **Verifiable binding**：本 definition 的 frontmatter 是 `claude-opus-5-5`／`high`。實際 binding 的觀測由派工者依 Bindings 第 3.6 節記在 run record（事件 44 之後）；事件 44 不在受審 subject `f3a6f15` 內，本 record 不自述 binding。
3. **Autonomous access**：自行以 Read／Grep／Bash 讀取 worktree 內的原始檔、git 歷史與 diff，重跑全套 pytest，自寫 53 個 AppTest probe 與一個 audit-hook 子行程 probe，並實際啟動兩個 HT-1 指令（第 2 節）。
4. **Self-written record**：本 record 由本 reviewer 以 Write 寫到主 checkout 的 Bindings 第 7 節路徑；沒有 stage、沒有 commit。

**(b) Model diversity**：Executor（#39～#42 全部）是 `claude-opus-5-5`／`high`（run record 事件 4、5、12、14、16、22、23、25、34、35 的 binding 觀測）；本 review 是 `claude-opus-5-5`／`high`。**無 model diversity（Executor 與 Primary 同為 `claude-opus-5-5`）**。依 Bindings 第 5 節不主張 diversity；independence 的判定不受影響。

## 1. 範圍與讀過的材料

讀過：`docs/governance/project-bindings.md`（m6，第 3.1、3.7、5、7 節與檔首）；治理本文 §2.3、§4.1～§4.7；orch-default v2.2 §6、§7；Implementation Profile default-v2 §6、§7；`.claude/agents/gov-primary-reviewer.md`；`derivation-spec-app.md` 全文（含 §13 CL-APP-1～19）；`decision-20261126-issue42-qda.md` 全文；`decision-20261121-issue40-qda.md` §7.3；`decision-20261121-issue41-qda.md` §7；`decision-20261117-oc1-first-run-derivation.md` 的 AB 分配表與 G-APP 列；`outcome-contract.md` 的 AB-1～AB-13；run record `run-20261121-oc1-run5.md` 全文；`worklog/issue-42.md` 第 8、14、16 節；四份 Ticket audit records 的檔首與 verdict；`app/main.py`、`app/demo.py`、`app/mtc_app/{__init__,backend,page,session,results}.py` 全文，`form.py`、`texts.py`、`app/mtc_demo/{backend,cases,fixtures}.py` 的相關部分；`tests/app_support.py` 全文、`tests/test_app_e2e.py` 的輔助函式與 `EXPECTED`；`src/moto_copilot/routing/source.py` 的 `get_route`；`.streamlit/config.toml`。

沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；追蹤狀態只用 `git ls-files` 的計數。沒有執行 `experiments/` 下任何檔案；沒有對外網路、GitHub、Codex、agy、API 或 LLM 呼叫；沒有建立 `anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization` 或 `ValhallaClient`。Probe 只寫在 worktree 的 `.venv/tmp/`（git 忽略）。沒有開啟瀏覽器。

## 2. 執行的檢查（指令與結果）

以下 `PY` ＝ `/c/Users/yotsu/AppData/Local/Temp/clsiaapp/.venv/Scripts/python.exe`，`PYTEST_DEBUG_TEMPROOT=C:/Users/yotsu/AppData/Local/Temp/clsiaapp/.venv/tmp`，每個指令都在 worktree 內執行。

| # | 檢查 | 指令 | 結果 |
| --- | --- | --- | --- |
| K-1 | Subject | `git rev-parse HEAD`；`git status --porcelain` | `f3a6f15e0d955982f846974df406fc4f11253c8b`；開始與結束都是 0 行 |
| K-2 | 全套 pytest（含 `-rxX`） | `PY -m pytest -q -rxX -p no:cacheprovider` | **`10542 passed in 301.06s`**，exit 0；沒有 xfail、xpass、skip |
| K-3 | xfail／skip 標記 | Grep `xfail\|pytest\.skip\|mark\.skip\|skipif\|importorskip` 於 `tests/` | 沒有任何結果 |
| K-4 | Contracts CLI | `PYTHONPATH=src PY -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | 四項 OK，exit 0 |
| K-5 | 不得修改的路徑 | `git diff --name-only 726c32e..HEAD -- src experiments app/ui0_guard.py app/ui0_mock_app.py app/ui0_scenarios.py app/ui0_texts.py DESIGN.md README.md prototype pyproject.toml .streamlit .gitignore tests/conftest.py tests/routing_synthetic.py` | 空 |
| K-6 | 每個 commit 動到 `docs/governance/` 以外的檔 | `git rev-list 726c32e..HEAD` 逐一 `git show --name-only` | 只有六個實作 commits（檔案都在各 Ticket 的範圍內）、`e3ef178`（`AGENTS.md`）與 `ace7ae2`（`docs/handoff/HANDOFF-2026-11-21.md`，見 OBS-1） |
| K-7 | 既有測試只改三行 | `git diff 726c32e..HEAD -- tests/test_ui0_skeleton.py`；`git diff d3a2ad1..HEAD -- tests/test_app_page.py` | 前者只有第 20 行 `glob("*.py")`→`glob("ui0_*.py")`（CL-APP-6）；後者只有第 1045、1160 行的兩個斷言，與 CL-APP-14 逐字相同。`tests/app_support.py` 在整個範圍沒有刪除的行；APP-3 對 `texts.py` 沒有刪除的行；APP-3 對 `page.py` 只換掉 placeholder 那一處 |
| K-8 | FM-6 | `git diff --name-only 726c32e..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace experiments` | 0 行；沒有新增 `.py` 在 `ingest/`、`pace/`、`experiments/e1_lite/` |
| K-9 | 私有資料 gate | `git ls-files -- 'data/*' '.env' \| wc -l`；`git ls-files \| grep -iE '\.gpx$\|\.fit$\|(^\|/)\.env$\|^data/' \| wc -l` | 0；0 |
| K-10 | E-9 隔離匯入 | `PY -I -c` 加入 `src`、`app` 後分別 `import mtc_app.page`、與 `main` 同等的匯入、`import mtc_demo`、`import mtc_demo.backend`；另以 bare mode `import main`、`import demo` | 產品側沒有 `anthropic`、`moto_copilot.planner.llm*`、`mtc_demo*`、`ui0_*`、`experiments*`；示範側沒有 `anthropic`、`ui0_*`、`experiments*`。`moto_copilot.ingest`、`routing.valhalla` 經 `planner.run` 間接載入（CL-APP-11 允許） |
| K-11 | E-8／DD-APP-3 AST | 對 `app/main.py`、`app/demo.py`、`app/mtc_app/*.py`、`app/mtc_demo/*.py` 以 `ast` 列出匯入與禁止名稱 | 沒有 `open`、`print`、`exec`、`eval`、`environ`、`getenv`、`secrets`、`exception`、`success`、`write_text`、`unsafe_allow_html`、`SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`anthropic`、`logging`、HTTP client、`socket`、`subprocess`、`pickle`。匯入都在 DD-APP-3 的允許清單內，唯一的例外是 CL-APP-1 的 `backend.py`→`moto_copilot.pace`。`mtc_demo/fixtures.py` 的兩處 `get_route` 都是 `TargetGpxRequest` 或 `snapshot_mode=True`；`routing/source.py` 第 127～175 行確認 Snapshot Mode 與目標 GPX 都不建立 client |
| K-12 | `src/`、`app/` 建立付費或路線 client | Grep `SpendAuthorization\(\|AnthropicTransport\(\|ValhallaClient\(` 於 `src/`；Grep 同名於 `app/` | `src/` 只有 docstring／`repr` 與 phase-accepted 的 `routing/http_transport.py:114` factory（`app/` 不呼叫它）；`app/` 沒有結果 |
| K-13 | 執行期沒有建立 client（probe k4） | 在三個類別的 `__init__` 上計數，跑 17 個示範情境與產品入口 | 0 次 |
| K-14 | 17 個示範情境的整合顯示鏈（probe k1，reviewer 自己的回答：每題選第一個選項） | AppTest `app/demo.py`，網路 guard、`anthropic` 計數；包裝 `start_plan`、`continue_plan`、`DemoTransport.send`、三個 `LlmPlanner` 步驟 | 17/17 通過：存下的 Outcome 是包裝函式實際回傳的同一個物件；每次 `start_plan` 1 次；`send` ≤ 3（RN-3 的上限是 4）；非 `plan`／`infeasible` 的畫面沒有任何計畫狀態或規則狀態的標籤文字、沒有 TX-APP-CARD-DEPART、沒有「最晚的可行出發時間」、沒有「全部候選」；`rule5_log[*].untraceable_values` 與 `reason_code` 都不在畫面；`attached` 才有「Planner 的補充說明」caption，`rejected` 時沒有，被拒絕的腳本文字（含「23:59」）不在畫面；禁用說法都不出現。以第一個選項回答時 `one-round-several-questions` 得到 `route_error`，它的畫面同樣 fail closed |
| K-15 | DM-4 的 17 項（probe k5、k6，以 DM-4 的回答） | 同上，回答依 DM-4 (3)、(4) | (1) `attached`／FEASIBLE；(2) 推薦候選的規則 4 是 UNKNOWN、`rejected`；(3) 兩個加油站檢查點一個在去程、一個在回程；(4) 回覆後 `plan`；(5) 第 1 輪 `found`；(6) 第 2 輪 `max_replans`、`infeasible`；(7) `not_in_gazetteer`；(8) `snapshot_missing`；(9) `evaluation_failed`；(10)～(14) 對應的 Outcome 類別（FormBlocked 不取代結果，所以存下的是 `None`）；(15) `target_gpx`、`round_trip`；(16) `ridden_share_pct = 0`；(17) `result_meta == "default"` 且畫面有 `TX_DEFAULT_MARGIN`（`feasible-attached` 沒有） |
| K-16 | CL-APP-17 與 OBS-4（probe k5） | 17 個情境的全部 `st.badge` | 前兩個是頁首的「資料快照」「模擬」；之後只有 RS-2、RS-3（gray 的路線來源）與 RS-5 的標籤；每個有路線的結果都有自己的路線來源標籤；「資料快照」在 `routing`＋`snapshot` 的結果出現、在 `target-gpx` 不出現；`route_error`、`evaluation_failed` 與非 `PlanOutcome` 沒有任何狀態 badge |
| K-17 | 顯示鏈 fail closed：注入例外（probe k2） | 讓 `results.render_explanation`、`render_sources`、`render_replan`、`render_final_check`、`render_route_block` 各自拋出含標記 `SIA-EXC-0.1234, 0.5678-QZX` 的例外；`replan-infeasible` 的 `render_replan`；`start_plan`、`continue_plan`、`DemoBackend.new_context` 拋出；`continue_plan` 再回傳 `Clarification`；推薦候選的狀態被改成 INFEASIBLE | 全部只有 TX-APP-INTERNAL，標記不出現，沒有任何計畫狀態、TX-APP-CARD-DEPART 或「最晚的可行出發時間」；`outcome`、`pending`、`pending_ctx` 都清除（已畫出一半的結果也被清掉） |
| K-18 | ER-1 範圍之外的例外（probe k7） | 在結果區畫完之後，讓 `session.stale_reason` 或 `session.form_messages` 拋出 | 畫面同時有 TX-APP-INTERNAL（PG-5）**與** FEASIBLE 標籤、TX-APP-CARD-DEPART，`outcome` 仍在 session state。見 RS-SIA-01 |
| K-19 | 產品入口（probe k2） | AppTest `app/main.py`，輸入行程描述與油量後按「規劃」 | TX-APP-NOT-READY；`start_plan`、`send` 都是 0；沒有計畫狀態 |
| K-20 | RS-10（probe k3） | 由示範 `plan` 結果改成 `output_validation_error`、`explanation = None` 的 dict，經 `validate_plan_response` 後交給結果區 | 通過驗證；畫面有 TX-APP-OUTPUT-ERROR，沒有計畫或規則狀態 |
| K-21 | R-38-APP-1（probe k8） | `pickle.dump(s)` 被換成拋出例外；包裝 `continue_plan` | 收到的 `pending` `is` Clarification 的 `pending`，`ctx` `is` 原本的 `PlanContext`；回答只有 `{0: "回程"}`；結果是 `PlanOutcome` |
| K-22 | Audit hook 子行程（R-39-APP4-1、SAPP-AC6） | `PY -I .venv/tmp/sia_audit_probe.py <worktree> <answers>`：第一個敘述是 `sys.addaudithook`，在任何 import 之前；之後網路 guard、假 `anthropic`、攔截全部 `logging` 紀錄與 stdout／stderr；跑產品入口（行程描述含標記 `示範哨兵QZXTRIP`）、17 個示範情境、行程描述含同一標記的示範規劃、`start_plan` 拋出含 `SIAEXCQZX 0.1234, 0.5678` 的例外 | 5042 個事件。寫入：DM-2 目錄 5 次、`tempfile` 的探測檔 2 次（CL-APP-5 的已知例外）、其他 2 次——`\\.\nul`（`platform`→`subprocess`，streamlit `env_util` 匯入時）與 `tempfile.mkdtemp`（`streamlit/testing/v1/app_test.py` 匯入時），兩者呼叫堆疊中都沒有 `app/` 的 frame。呼叫堆疊含 `app/` frame 而寫在 DM-2 以外的：0。最內層 frame 在 `app/` 的開檔：0（DM-2 的寫入經由 `routing.SnapshotStore`）。產品入口的觀測區間（207 個事件）寫入 0；有 `app/` frame 的開檔都是 Python／Streamlit 原始碼與 `.pyc` 的讀取。路徑含 repo 的 `data` 目錄、`.env` 或 `.gpx` 的事件：0。兩個標記在 DM-2 的檔案、20 筆 log、stdout、stderr 中都是 0 次；例外的畫面只有 TX-APP-INTERNAL。`anthropic.Anthropic` 建立 0 次 |
| K-23 | HT-1 實際啟動 | `PYTHONPATH=src PY -m streamlit run app/<demo\|main>.py --server.headless true --server.address localhost --server.port <random> --browser.gatherUsageStats false`，`curl http://localhost:<port>/_stcore/health`，停止後以 `netstat` 與 `Get-CimInstance Win32_Process` 核對 | demo：port 8857，`ok`／HTTP 200，listener 只有 `127.0.0.1:8857`；main：port 8694，`ok`／HTTP 200，listener 只有 `127.0.0.1:8694`；停止後 listener 0、沒有殘留的 streamlit 行程；log 中沒有 error 或 traceback |
| K-24 | 文字（E-7、CL-APP-7、CL-APP-9、CL-APP-15、CL-APP-16） | 解析 §4.10 的 (DA) 表，與 `mtc_app.texts` 的字串值比對；TX-APP-STOP、TX-APP-FE 逐項比對；U-3、U-6 兩則、U-7、U-9 與 `UI_CR01_DELTA.md` 比對；AST 檢查 `texts.py` 沒有和 `plan.texts` 相同的字串常數；Grep 禁用說法於 `app/`（排除 `ui0_*`） | 37 列 (DA) 文字全部逐字存在；TX-APP-STOP 4 項、TX-APP-FE 11 項逐字；(C) 文字都在 DELTA 中；TX-APP-DEMO-DATE、TX-APP-CP-UNKNOWN、CL-APP-4 的表格說明、「{} 分」「-{} 分」「分鐘（休息）」「（加油停留）」都存在；(S) 沒有重複；禁用說法 0 筆 |
| K-25 | 相關測試檔單獨重跑 | `PY -m pytest -q tests/test_app_e2e.py tests/test_app_page.py tests/test_app_results.py tests/test_app_backend.py tests/test_ui0_skeleton.py tests/test_streamlit_theme.py` | `458 passed` |
| K-26 | 紀錄一致性 | 四份 Ticket audit record 的 SHA-256 前綴與最後一行；`derivation-spec-app.md` 在範圍內的 diff；`c0717c9..HEAD` 的變更 | `464d4994…`、`52153c84…`、`11e985b9…`、`7e1eb594…`，與 run record 事件 8、18、27、39 相同，四份都是 `Verdict: PASS`；`derivation-spec-app.md` 只有新增（53 行、0 行刪除）；`c0717c9..HEAD` 只動到 `AGENTS.md`、`docs/governance/binding-verification.md`、`docs/governance/project-bindings.md` 與 `docs/governance/records/**`，`app`、`tests`、`src` 的 diff 為空 |

## 3. 五個範圍的結論（治理 §4.7）

### 3.1 跨 Ticket invariants — 成立

- **APP-1 接縫 → APP-2 頁面／session → APP-3 結果 → APP-4 e2e**：`page.render` 只透過 `AppBackend` 取得資料（`page.py`、`session.py` 讀過）；`ProductBackend` 與 `DemoBackend` 都滿足 BE-1＋CL-APP-3 的 `now()`；APP-3 的 `render_plan_result` 是 APP-2 預留的唯一呼叫點（K-7）；APP-4 只新增測試，`app/` 自 `c0717c9` 之後不變（K-26）。
- **CL-APP-11**：`app/` 沒有任何以字面字串讀寫 session state 的地方，都經 `mtc_app.session` 的常數；測試也沒有寫出字面的 key（Grep 於 `app/`、`tests/test_app_*.py`）。
- **CL-APP-13／CL-APP-19**：SPEC-APP 檔案中唯一的 callback 是 `page.py:117` 的 `_load_case`：只讀合成的選項與 preset、在選項中精確比對 `case_id`、清除結果；不建構 `PlanForm`、`PlanContext`，不呼叫後端。`app/ui0_*.py` 的 callback 依 CL-APP-19 不在範圍內。
- **CL-APP-17**：K-16。
- **CL-APP-18**：見 3.2 的 §8.2 列。
- **H-1**：沒有讀環境變數、沒有付費 client（K-11～K-13）；產品入口不顯示任何設定值。**H-2**：只有合成資料，寫入只在 DM-2，行程描述與例外不出現在 log、stdout、stderr 或檔案（K-22）。**H-3**：示範全程標「模擬」，禁用說法 0（K-14、K-24）。**H-4**：顯示鏈 fail closed（K-14、K-17），唯一的疑義是 RS-SIA-01。
- **R-39-APP4-1 的重述（含觀測窗，R-42-SIA-1）**：「`app/` 只寫 DM-2 目錄，除了 `tempfile` 的探測檔沒有其他寫入」在兩個觀測窗成立：(i) APP-4 的 `test_r39_app4_1_*`（hook 在 import 之後才安裝；觀測窗是 AppTest 的載入與兩個入口的執行，#42 R1 OBS-2）；(ii) 本 review 的 K-22，hook 是子行程的第一個敘述，**觀測窗從任何 import 之前，到最後彙整之前**，不含直譯器啟動時 `site` 的載入與結束時的 `atexit`（DM-2 目錄的刪除）。在 (ii) 中，觀測窗內但不屬 `app/` 的兩次寫入，屬 Streamlit 程式庫與測試工具的匯入（K-22）；這與 #42 R1 的 K-10 一致。

### 3.2 Spec-level AC coverage — SAPP-AC1～AC9 全部 PASS；§7 的分配有對應證據

| AC | 判定 | 證據 |
| --- | --- | --- |
| SAPP-AC1 | **PASS** | run record §8.1 的 P1～P9 對四張 Ticket 都有紀錄；四份 R1 record 存在、自寫、`Verdict: PASS`，SHA-256 與事件相符（K-26）；P6 的 DA records 存在（`issue39-qda`～`issue42-qda`）；P7 的最終 subjects（`6576b8e`、`6a82c0b`、`3a0ce12`、`c0717c9`）之後，`app/`、`tests/` 只有後續 Ticket 自己範圍內的變更（K-6、K-7）；P8 worklog 更新（`8f3ec22`、`bcdf57c`、`0c2d87d`、`76865a2`） |
| SAPP-AC2 | **PASS** | `tests/test_app_e2e.py` 在最終 subject 通過（K-2、K-25）；reviewer 自己的 K-14、K-15：17 項都由 `app/demo.py` 經 `run.start_plan`／`continue_plan`、`LlmPlanner`、`DemoTransport.send` 得到，Outcome 是後端回傳的同一個物件 |
| SAPP-AC3 | **PASS**（附 RS-SIA-01） | K-14、K-17、K-19、K-20：非 `plan`／`infeasible`、非 `PlanOutcome`、例外、缺少元件時都不顯示計畫狀態、出發時間或「最晚的可行出發時間」；Planner 的文字只在 `attached` 時出現；被拒絕的文字與 `untraceable_values` 不出現。介面不判定：`results.py`、`page.py` 只讀結果欄位、以 `fmt_*` 格式化，遇到未知值就拋出（DD-APP-4）。ER-1 範圍之外的例外見 RS-SIA-01 |
| SAPP-AC4 | **PASS** | K-11～K-13；測試期間的網路 guard 與 `anthropic` 計數（`tests/app_support.py`；K-2、K-22） |
| SAPP-AC5 | **PASS** | E-9（K-10）；產品入口只匯入 `mtc_app`（K-11）；§6.0 不得修改的路徑沒有變更（K-5）；既有測試只改三行（K-7）；FM-6 沒有變更（K-8）；全部既有測試通過（K-2） |
| SAPP-AC6 | **PASS** | 產品入口不寫檔、沒有 `app/` 的開檔（K-22 的產品觀測區間）；示範只寫 DM-2（3.1 的觀測窗）；行程描述與例外不在 log、stdout、stderr 或檔案（K-22），只在 session state 的 `FieldValues`；R-PLN-APP-2：`except` 區塊只設旗標或把同一個例外物件重新拋出，沒有建構任何輸入型別（Grep `except` 於 `app/`）；R-PLN-APP-3：K-14 |
| SAPP-AC7 | **PASS** | K-24；`texts.py` 在 APP-3 只有新增（K-7） |
| SAPP-AC8 | **PASS** | R-37-APP-1：FI-2 由 `tests/test_app_page.py` 的 AC(3) 涵蓋，瀏覽器中的行為是 CL-APP-18 的已知限制（不涵蓋）。R-38-APP-1：K-21，SS-4 只用 `isinstance`（`session.py:91-101`）。R-PLN-APP-2、OBS-ALT38-4、OBS-ALT-1～3 的 G-APP 部分：見 SAPP-AC6；沒有 `capture_locals`、`sys.excepthook`、`logging.exception`、`st.exception`、`except BaseException`（Grep）。OBS-ALT38-2：`app/` 只對自己的物件用 `object.__setattr__`（`mtc_demo/backend.py:64-65`、`scripted.py:55`），沒有改動 `run` 的物件、沒有 `del`。R-PLN-APP-3：K-14。R-33-DOC-1 的介面部分：U-3 逐字（K-24）。§2.4 選項 A（CQ-5）：`one-round-several-questions` 的方向題，以 DM-4 的回答得到 `plan`（K-15），`break-blocked` 不回答方向題也能送出（K-14）。Q-1 的標籤：K-16。Q-1b：`ROUTE_SOURCE_LABELS` 有「示範路線」，沒有任何輸入能選示範路線。Skeleton 不進產品路徑：K-10 |
| SAPP-AC9 | **PASS（以 APP-4 worklog 的紀錄；本 reviewer 無法重做，NOT VERIFIED）** | `worklog/issue-42.md` §8.1～§8.3：工具、URL、viewport 375×812、四個畫面的 `scrollWidth`／`clientWidth` 都是 375/375、逐步的按鍵與觀察、焦點順序、被跳過的 `disabled` 元件、F3／F4 與 FI-2 的實際行為；紀錄具體，與 K-14～K-16 看到的頁面結構一致。其他瀏覽器、實際手機、日曆彈窗維持 NOT VERIFIED |

**§7 的 AB 分配**：AB-1（接線，以示範入口證明；不記為 PASS）→ K-14、K-15；AB-2 的介面部分 → `tests/test_app_page.py`、K-21；AB-3 的介面部分（涵蓋度摘要、隱私說明、涵蓋比例句）→ APP-2、APP-3 的測試與 K-15 (16)；AB-4 → K-15 (17)、K-24；AB-6 → K-15 (3)、(7)、(8)；AB-7 → K-14、K-16、K-17；AB-8 的正式整合部分 → 全部 SAPP-AC（不單獨記為 PASS）；AB-10 → K-14、K-22、SAPP-AC6；AB-13 → K-2 與本 SIA（之後是 DA phase acceptance）。

**§8.2 的核對（含 CL-APP-18，R-42-SIA-1）——以下都記為「已知、不涵蓋」，本 record 不記為已涵蓋**：第 5 節的全部 work items（W-PLN-LIVE、W-VAL-R3、W-CON-WX、G-SRC、W-PLN-KB／G-KB、W-PLN-RREQ、G-ING、W-APP-CONF、NV-APP-REAL、AB-1 的實際執行）；真實資料、真實 Planner、真實路線服務在介面上的表現；歷史 GPX 的上傳、合併、去重複、Profile 更新與其後的過期（G-ING）；正式入口的任何設定與檔案讀取，含目標 GPX 依路徑讀取（W-APP-CONF）；一般模式（`live`）的實際路線取得，RS-5 (b) 只有單元測試；逐段天氣與 DELTA §10、CR-C5、CR-C6；知識庫的出處；選填的折返位置欄位與目標 GPX 的上傳（Should）；`DESIGN.md`、`README.md` 的 How to Run 與文字同步（G-DOC）；TI-PLN-UX-1 的文字（Q-ACC-APP-1）；作業系統原生對話框、其他瀏覽器與實際手機；**CL-APP-18 第 1 點：示範入口中前端拒絕的出發油量仍顯示在欄位、規劃沿用上一次套用的值，兩位小數顯示為一位**——示範入口的已知限制，正式入口能規劃之前由 W-APP-CONF 消除（R-42-CONF-1）。§8.2 的本文沒有改寫，CL-APP-18 依 §13 開頭的優先規則把這一項「列入 §8.2」（OBS-2）。

### 3.3 整合行為 — 成立

兩個入口共用同一份頁面程式；示範入口經真實的後端程式走完全部 17 種情境（K-14、K-15）；產品入口在 readiness 就停止（K-19）；同一 session 連續兩個情境的過期、取消與取代由 APP-4 AC(3) 證明（K-2）；結果區與頁面其他部分之間的錯誤處理在 ER-1 的範圍內 fail closed（K-17）；HT-1 的兩個指令在本機實際啟動並回應 health（K-23）。#42 R1 的 OBS-4（AC(1) 沒有逐情境核對路線來源標籤與 RS-5）已知悉；K-16 在整合後的畫面上逐情境核對，全部符合。

### 3.4 最終 subject 的 verification／audit coverage — 成立

最終 subject `f3a6f15` 與 APP-4 的受審 subject `c0717c9` 在 `app/`、`tests/`、`src/` 完全相同（K-26）；`c0717c9` 之後只有 record-only 路徑、Bindings 檔與 `AGENTS.md` 的變更，不影響實作或測試。四張 Ticket 的 R1 records 都是 `Verdict: PASS`，沒有未處置的 blocking finding；最終 subject 上的 verification 是 K-2（`10542 passed`）與本 SIA 的 probes。

### 3.5 Traceability 與 boundary 符合性 — 成立

OC-1 → `derivation-spec-app.md`（§1 引用 OC-1 條款；§3 boundary determination）→ Issues #39～#42（每份內文含 §6.0 全文、各自的 §6.x 與引用行 commit `726c32e`，雜湊與 run record 第 4 節相同）→ 實作 commits → audit records → run record §8.1。§7 的分配與 first-run derivation 的 AB 表「剩下的部分」欄一致：AB-1 的端到端整合依賴 `app/`；AB-3 的上傳、合併、去重複與涵蓋度的實際計算仍屬 G-ING（§7 明寫「不含」）；AB-4 的介面用語「隨 `app/`」；AB-8 的「正式整合」；AB-10、AB-13 的部分。和 SPEC-UI0 的 AB-8、AB-10（Skeleton 的模擬標示、隱私說明）是不同的 subject，沒有矛盾或造成歧義的重疊。AB-5、AB-9、AB-11、AB-12 不分配，與 §7 末段一致。SPEC-APP 不是 OC-1 最後一份未結 Spec，全部 Specs 合起來的涵蓋核對不在本次。本 Spec 沒有修改 G3、DELTA、FM-6 或已 phase-accepted 的模組（K-5、K-8）。

## 4. Findings

| ID | Severity | Blocking | 證據 | 依據 | 處置與 owner |
| --- | --- | --- | --- | --- | --- |
| **F-1** | Low | non-blocking | `git grep -l -F` 舊哨兵（Q-ACC-APP-2 的座標樣式字串，本 record 不再寫出）列出 `docs/handoff/HANDOFF-2026-11-21.md`（`ace7ae2` 新增第 7 節的 Q-ACC-APP-2 說明）。TI-APP-SENTINEL-1 的範圍寫的是測試檔與 records（`decision-20261121-issue40-qda.md` §7.3 第 4 點；`decision-20261126-issue42-qda.md` OBS-3），`docs/handoff/` 不是 records，目前不在出現位置清單中 | Bindings RB-7、RB-1；CL-APP-12；TI-APP-SENTINEL-1 | Orchestrator 把 `docs/handoff/HANDOFF-2026-11-21.md` 加入 Q-ACC-APP-2 的出現位置清單；acceptor 判定需要替換時，DA 決定 TI-APP-SENTINEL-1 的範圍是否包含 handoff 文件。只影響 push |

沒有 blocking finding。

## 5. Routing signal（required authority = Design Authority）

**RS-SIA-01：PG-5 與 SAPP-AC3 對「ER-1 範圍之外的例外」的要求。**
- 事實（K-18）：`page.render` 在結果區畫完之後還會執行 `S.stale_reason`、`F.show_errors`、`S.form_messages`、U-9 的起點判定與 PG-3 的 `data_mode_label`（`page.py` 第 219～236 行）。這些呼叫不在 ER-1 的 `try` 內；它們拋出例外時，由入口的 PG-5（`main.py:18-23`、`demo.py:20-26`）捕捉並只加上 TX-APP-INTERNAL：已畫出的計畫狀態標籤與 TX-APP-CARD-DEPART 仍在畫面上，`outcome` 也仍在 session state，下一次重新執行時同樣畫出。
- 目前能否發生：這些程式只讀已通過 `validate_plan_response` 的欄位與表單的值（`data_mode` 是 enum，`route_request.origin` 是必填）。本 reviewer 只有以 monkeypatch 注入例外才觀察到；沒有找到合法輸入能到達的路徑。所以目前沒有可觀察的 H-4 失效，不列為 finding。
- 精確的問題：SAPP-AC3 的「沒有任何路徑在……例外……時顯示計畫狀態、出發時間或『最晚的可行出發時間』」，是否涵蓋只由 PG-5 捕捉、發生在結果區之後的例外？(a) 若涵蓋，PG-5 是否也必須清除結果（`session.clear_result()`）並使已畫出的結果區不再顯示——這是 APP-2 檔案（`page.py` 或兩個入口）在契約內的 rework，由哪一個 work item 承接？(b) 若不涵蓋（ER-1 列舉的四個呼叫就是完整範圍），是否在 §13 寫明，並由 W-APP-CONF 或 G-ING 在加入會處理使用者輸入的程式之前重新檢視（與 CL-APP-13 同類）？

## 6. Non-blocking observations

| ID | 內容 | Owner |
| --- | --- | --- |
| OBS-1 | 派工 pack 寫「範圍內其他 commits 只動到 `docs/governance/**` 與 `AGENTS.md`」；實際上 `ace7ae2`（CP-1 的暫停）也修改了 `docs/handoff/HANDOFF-2026-11-21.md`（K-6）。它不是 Ticket 的 commit，§6.0 的禁止對象是 Executor；不影響受審實作 | Orchestrator（之後的 pack 寫明） |
| OBS-2 | §8.2 本文沒有改寫，CL-APP-18 的「列入 §8.2」只寫在 §13（§13 開頭的優先規則使它生效）。只讀 §8.2 的人看不到這一項；本 record 已把它記為已知、不涵蓋（R-42-SIA-1） | DA（phase acceptance 時可一併重述；不需要修改） |
| OBS-3 | 本 SIA 的派工紀錄（run record 事件 44）不在受審 subject 內；本 review 的 binding 觀測由派工者在 run record 補記 | Orchestrator（派工者） |
| OBS-4 | TI-APP-TEST-1：本 record 沒有引用 `tests/test_app_results.py:552` 作為任何 AC 的證據（`decision-20261121-issue41-qda.md` 第 7 節） | DA（tracked，既有） |

## 7. Tracked items 與 owner／required authority（四張 Ticket 帶出的項目都有 owner）

| ID | 事項 | Owner／required authority |
| --- | --- | --- |
| TI-APP-ING-1 | G-ING 承接 §3.3、§4.4 的保存與檔名條件、CR-P1／P2／P6、PF-4 換成上傳元件、BE-4 的資料來源；R-39-CONF-1 | DA（G-ING 的 derivation）；acceptor（RB-7） |
| TI-APP-CONF-1 | W-APP-CONF：BE-2 的提供者、FI-6 的目標 GPX 讀取、Profile 與詞彙表檔、readiness 判定；道路入口的顯示（#41 C-3）；R-39-CONF-1；**R-42-CONF-1**（消除 CL-APP-18 的 (a)、(b)） | DA；換元件時 acceptor |
| TI-APP-DOC-1 | G-DOC：HT-1～HT-3、README 的 P50／P90 與 Google Maps 比較文字、DESIGN §9.1／§9.2／§12；**R-42-DOC-1**（CL-APP-18 與鍵盤焦點） | DA（G-DOC） |
| TI-APP-FUELNAME-1 | 加油站名稱與檢查點種類（需要修改 phase-accepted 的後端） | DA（OC-1 不需要） |
| TI-APP-SENTINEL-1／Q-ACC-APP-2 | 舊哨兵是否接近私人位置；出現位置清單（含 F-1 的 handoff 文件） | acceptor（push 前）；DA（範圍）；Orchestrator（彙整） |
| TI-APP-TEST-1 | `tests/test_app_results.py:552` 幾乎恆真的斷言 | DA（tracked）；下一個獲准修改該檔的 Ticket |
| TI-APP-PAGEDOC-1 | `page.py` 第 14～15 行過時的模組說明；#42 OBS-1 的 widget key 常數 | 下一個獲准修改 `page.py`／`session.py` 的 work item |
| R-39-CONF-1 | 以真實配速表 header 核對 `category_scheme` | W-APP-CONF／G-ING；acceptor（RB-7） |
| Q-ACC-APP-1 | TI-PLN-UX-1 的空引號文字；不回覆時維持 U-16 | acceptor |
| C-7（#42 C-4） | `st.dataframe` 的下載工具列 | acceptor（既有） |
| W-CON-WX 的 fail closed | 非空 `weather` 目前拋出（#41 C-4） | W-CON-WX 的 derivation（DA；acceptor RB-3） |
| RS-SIA-01 | 第 5 節 | DA |

## 8. NOT VERIFIED／NOT RUN

| 項目 | 狀態與原因 | Required authority |
| --- | --- | --- |
| 真實 Planner／LLM 呼叫、AB-1、AB-9 的實際執行 | NOT RUN：沒有支出授權（W-PLN-LIVE）；本 review 沒有任何 API 呼叫 | acceptor（RB-4、RB-3）；之後 DA |
| 真實資料來源、規則 3、詞彙表與 Profile 檔、正式入口實際規劃（W-APP-CONF） | NOT RUN（BLOCKED 或未 ready） | DA；acceptor（RB-3、A-4） |
| GPX 上傳與 Profile 更新（G-ING） | NOT RUN（不在 v1） | DA；acceptor（RB-7） |
| 真實 GPX、真實檔名、住家附近的位置在介面上的表現（NV-APP-REAL）；舊哨兵是否接近私人位置 | NOT VERIFIED：需要私有資料，本 review 沒有讀取 | acceptor（RB-7） |
| 瀏覽器中的 375 px、鍵盤操作與 FI-2 的行為（SAPP-AC9） | NOT VERIFIED：本 reviewer 沒有瀏覽器（依指示不開啟）；以 APP-4 worklog §8 的紀錄判定 | acceptor（其他瀏覽器、實際手機維持 UDR 的 NOT VERIFIED） |
| E2、E1 Lite、DESIGN／README 的同步（G-DOC） | NOT RUN（不屬本 Spec） | acceptor；DA（G-DOC） |
| 本 review 的 binding 觀測 | 由派工者記錄（OBS-3） | Orchestrator |

「畫面上不出現某字串」「沒有其他寫入」的結論只限第 2 節列出的情境、合成輸入與觀測窗。

Verdict: PASS
