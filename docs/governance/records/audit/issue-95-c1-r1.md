# Independent Audit Record — Issue #95（SPEC-CONF v1 CONF-8）— Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md` §6.0、§9 SCONF-AC2、§16–§23 適用項、§24 CL-CONF-21／§24.1 與 CL-CONF-22）→ DA 裁決 `docs/governance/records/decisions/decision-20261204-spec-conf-sconf-ac2.md`（§2–§4、§8）→ GitHub Issue #95（body UTF-8 SHA-256 `28f97db5bdaf1568a96b9a43221caec447a53e1d0c6f1ab4c6b46cb53b6769a1`） |
| Subject | BASE `73282f9`；受審 commits `725ff4e`（新增 `tests/test_conf_integration.py`）與 `2035bde`（新增 `docs/governance/records/worklog/issue-95.md`）；工作樹 detached HEAD `46efa5b`（run record commit，非受審標的） |
| Audit 種類與輪次 | Ticket independent audit，**R1**，**cycle 1**（**非** Spec Integration Audit；SPEC-CONF SIA cycle 1 R2 於 CONF-8 結案後另行派工，不互相取代） |
| Role | `primary_reviewer`（agy，Bindings m8／m9 O-7 preferred；run record 事件 30、421） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |
| Run record 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 421 |

---

## 1. Assurance（Bindings 第 5 節）

### (a) Context Independence 四項 Properties

1. **Independent context**：本審查以全新 agy 對話（`--new-project`）啟動，未延續任何前次對話或 Executor context；只依 bounded pack 指示的路徑自行讀取工作樹內的原始檔案與測試，不以 Executor worklog 的敘述作為證據。
2. **Verifiable binding**：本次 agy 派工的 session 層級 binding 證據（stream-json `init` 事件與 `--log-file`）由派工者於本 session 返回後依 Bindings 第 3.3 節 (3) 核對並記入 `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 421 之後的結案事件）；本 Reviewer 自身記為 **NOT VERIFIED**（見第 8 節 NV-3）。
3. **Autonomous access**：本 Reviewer 在專用 git worktree 內自行讀檔並執行目標測試與獨立突變測試；工作樹無 `data/`、無 `.env`；未讀取工作樹以外之任何 repo 或私有路徑（僅於自身 agy scratch 目錄存放 pytest `--basetemp` 與突變副本）；未呼叫網路、GitHub 或任何 API。
4. **Self-written record**：本 record 由本 `primary_reviewer` 直接寫入 `docs/governance/records/audit/issue-95-c1-r1.md`，未修改、暫存或提交任何其他追蹤檔案。

### (b) Model Diversity

- **Executor**：依 run record 事件 421 與 `docs/governance/records/worklog/issue-95.md` §2，由 `gov-executor`（宣告 `claude-opus-5-5`／`high`）執行；其 transcript binding 核對由派工者記入 run record，不在本審查範圍。
- **Primary Independent Reviewer**：本 session 為 agy（Gemini 4 Neon (Medium)，Bindings m8／m9 O-7）；本次 session 層級 binding 證據由派工者於返回後核對並記入 run record（事件 421 後續事件）。
- **Model diversity 說明**：Executor（Claude Opus 5.5）與 Primary Reviewer（Gemini 4 Neon (Medium)）分屬不同模型家族；惟因本次 agy binding 證據尚待派工者核對，目前**不自行宣稱（no model diversity claim）**，待派工者完成 binding 核對後於 run record 確立。

---

## 2. 審查範圍與實際執行的檢查

本審查完整核對受審檔案 `tests/test_conf_integration.py`（720 行）與 `docs/governance/records/worklog/issue-95.md`（207 行），並對照 `derivation-spec-conf.md` §24、`decision-20261204-spec-conf-sconf-ac2.md`、`decision-20261117-high-risk-categories.md` §3–§5、`derivation-spec-kb.md` §18（CL-KB-8），以及既有測試與產品程式（`tests/test_app_product_entry.py`、`tests/test_app_results.py`、`tests/app_support.py`、`tests/product_synthetic.py`、`src/moto_copilot/planner/assemble.py`、`src/moto_copilot/planner/rule3_provider.py`、`src/moto_copilot/validator/rule3.py`、`src/moto_copilot/product/components.py`、`app/main.py`、`app/mtc_app/page.py`、`app/mtc_app/results.py`）。

### 2.1 本 Reviewer 執行的指令與結果

| # | 檢查項目 | 指令 | 結果 |
| --- | --- | --- | --- |
| C1 | pytest 收集核對（重複收集檢查） | `python -m pytest --collect-only -q -p no:cacheprovider --basetemp=<scratch>/pt_col tests/test_conf_integration.py` | `6 tests collected in 1.79s`（僅收集本檔定義之 6 個測試，0 重複收集） |
| C2 | 非 AppTest 測試執行（含 `-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pt_non_apptest tests/test_conf_integration.py -k "not sconf_ac2"` | `5 passed, 1 deselected in 3.33s`（包含 AC(8) 對照、AC(10) guard 與 open 紀錄、AC(13) H-3 文字、UTF-8／無 BOM／LF 檢查；無 xfail／skip） |
| C3 | AppTest 測試執行 | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pt1 tests/test_conf_integration.py`（與 `-rxX`） | 前 2 個非 AppTest 測試通過後，於 AppTest 測試因沙箱封鎖 loopback 而停滯（已中止）。記為 **NOT RUN**（非 finding；見 NV-2） |
| C4 | 凍結 prompt 位元組測試 | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pt_e2 tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | `1 passed in 1.31s` |
| C5 | 檔案雜湊、標記與使用者路徑掃描 | PowerShell `Get-FileHash` 與 `Select-String` | `tests/test_conf_integration.py` SHA-256 `2e4547c5e6845d8c80a8d7a8480ca3ea776c56b37cc7be3838293c428fdcfabb`（與 worklog §11 及事件 421 一致）；`docs/governance/records/worklog/issue-95.md` SHA-256 `00a59b7caf01c3f4c9c6bc3ba5aec3f1346436713a22a1c51dfc2e5550ba966d`（與事件 421 一致）；`xfail`/`skip`/`pytest.mark` 計數 `0`；使用者路徑與帳號名稱計數 `0` |
| C6 | 獨立突變測試（對 AC(8) 對照，於 agy scratch 副本） | `python <scratch>/run_mutations.py`（針對副本 `tests/test_conf_integration.py -k test_ac8`） | BASELINE `1 passed`；**6/6 突變全數 KILLED**（詳見 §2.2）；還原後 AFTER_RESTORE `1 passed` |
| C7 | Git diff／commit 檔清單與私有資料 gate | `git show --name-status 725ff4e`、`2035bde`、`git diff --name-status 73282f9..2035bde`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 沙箱中回報 `fatal: not a git repository`（無法存取父 repo `.git/worktrees/ag95r1`）。記為 **NOT VERIFIED**（見 NV-1；派工者於事件 421 已記錄核對結果） |
| C8 | 完整 pytest 套件 | 依派工指示不於沙箱執行 | **NOT RUN**（沙箱中會停住且封鎖 loopback；由派工者於乾淨 worktree `fs95` 執行提供正式證據，見 NV-2） |

### 2.2 獨立突變測試結果（AC(8) 對照測試 `test_ac8_the_control_without_apptest_has_the_same_data`）

於本 Reviewer 的 agy scratch 目錄複製 `src/`、`app/`、`tests/`、`docs/spec/`、`docs/governance/records/decisions/` 與 `pyproject.toml`（不修改工作樹），逐一植入突變並執行 `pytest -q --tb=short -p no:cacheprovider tests/test_conf_integration.py -k test_ac8`：

| 突變 | 改動位置與內容 | 結果 | 失敗斷言（`tests/test_conf_integration.py`） |
| --- | --- | --- | --- |
| BASELINE | 無突變 | `1 passed`（exit 0） | — |
| **M1** | `src/moto_copilot/planner/assemble.py` `rule5_gate`：`citations` 恆設 `[]` | **KILLED**（exit 1） | L382 `check_ac7_the_knowledge_source`：`assert [] == [{'doc_id': 'KB-SYN-RAIN', ...}]` |
| **M2** | `src/moto_copilot/planner/assemble.py` `evidence`：對調 `EV-FORECAST` 與 `EV-AREA` 使 `EV-AREA` 在前 | **KILLED**（exit 1） | L329 `check_ac4_the_evidence`：`At index 2 diff: 'EV-AREA' != 'EV-FORECAST'` |
| **M3** | `src/moto_copilot/planner/rule3_provider.py` `weather`：`in_rule3_range` 改為 `not inside` | **KILLED**（exit 1） | L313 `check_ac2_the_plan`：`assert 'evaluation_failed' == 'plan'`（由 `planner/evaluate.py` 交叉檢查攔截） |
| **M3b** | `src/moto_copilot/validator/rule3.py` `_round_trip_range`：`seg_index >= k` 改為 `seg_index < k` | **KILLED**（exit 1） | L362 `check_ac5a_the_return_is_rule3s_range`：`AssertionError: 0; assert True is (0 in [3, 4, 5])` |
| **M-extra-1**（自增） | `src/moto_copilot/planner/assemble.py` `_citations`：竄改 `locator` 為 `'錯誤章節'` | **KILLED**（exit 1） | L382 `check_ac7_the_knowledge_source`：`locator: '錯誤章節' != '合成章節'` |
| **M-extra-2**（自增） | `tests/product_synthetic.py` `kb_doc()`：`road_names` 改為 `['合成其他道路']` 使 `kb_excerpts` 不命中 | **KILLED**（exit 1） | L374 `check_ac7_the_knowledge_source`：`assert 0 >= 1`（`EXPLAIN_KB_SYSTEM` 未被觸發） |
| AFTER_RESTORE | 還原全部檔案 | `1 passed`（exit 0） | — |

---

## 3. CL-CONF-21「檔」規則與 AC(1)–(13) 逐項核對

### 3.1 「檔」規則與匯入方式判定

CL-CONF-21 規定：「可以匯入（不修改）`tests/test_app_product_entry.py`、`tests/test_app_results.py`、`tests/app_support.py`、`tests/product_synthetic.py`、`tests/test_product_route_tools.py`、`tests/test_routing_engine.py`、`tests/test_integration_pln.py` 與它們匯入的測試輔助（含 fixture，例如 `via_main`）；不得匯入名稱以 `test_` 開頭的物件，不得 `from … import *`（避免重複收集）。」

- `tests/test_conf_integration.py:45-60` 僅以模組別名匯入 `import test_app_product_entry as APE`、`import test_app_results as TAR`、`import test_product_route_tools as RTT`，並具名匯入契約明文舉例之 fixture `from test_app_product_entry import via_main`；未使用 `from … import *`，模組全域命名空間中無任何匯入物件名稱以 `test_` 開頭。
- 經 C1（`pytest --collect-only`）實測：`tests/test_conf_integration.py` 恰好收集 **6 個**測試，無任何重複收集；且 `test_app_product_entry.py` 的 autouse fixture `snapshot_fixed_formal_entry` 未被匯入，不影響 `ConfiguredBackend.live_routing`（維持 `True`）。
- **判定：符合 CL-CONF-21「檔」規則。**

### 3.2 AC(1)–(13) 逐項核對表

| AC | 核對結果 | 證據（`tests/test_conf_integration.py` 行號／指令） |
| --- | --- | --- |
| **(1) 世界與入口** | **PASS**（AppTest 執行見 NV-2） | `World.__init__`（L241–253）於 `tmp_path` 以 `RTT.World`、`P.store_template`、`APE.store_round_trip` 建立 CONF-5 世界，`scenario=None` 並斷言 `config["road_events"] is None`（L247），設定合成 `planner`（L246），寫入僅含假金鑰之 `tmp_path / "synthetic.env"`（L248–249）。`test_sconf_ac2_...`（L636–655）斷言 `B.ConfiguredBackend.live_routing is True`（未修補，L640）；經 `via_main` 以 `["main.py", "--config", str(world.config_path)]` 執行 `app/main.py`（`ENTRY_ENV_FILE` 換為 `world.env`、前後清 `st.cache_resource`、`load_backend` 僅注入 `client_factory` 與時鐘，`test_app_product_entry.py:208–239`）；斷言 `load_backend` 呼叫 1 次、`ConfiguredBackend`、`readiness() == ()`、`env_file == world.env`（L644–647、L655）；開關 `F.K_SNAPSHOT` 原為未禁用且為 False，切為 True 後保持 True 且畫面無 `TX_CONF_SNAPSHOT_ONLY`（L649–653）。 |
| **(2) 規劃** | **PASS**（AppTest 執行見 NV-2） | 自由文字 `APE.TEXT_ROUND` 與 `APE.fill`（L648）；`ScriptedClient`（L208–233）依 system 回覆 UNDERSTAND／`EXPLAIN_KB_SYSTEM`／REPLAN，其他（含 `EXPLAIN_SYSTEM`）記入 `unexpected` 並拋出，每筆請求記入 `log`；`check_the_requests`（L391–397）核對無未腳本化請求、UNDERSTAND 1 次、無 `EXPLAIN_SYSTEM`、`factory_calls` 僅 1 次且端點固定；`start_plans` 僅 1 次且 `form == plan_form()`（L657–658）；`S.OUTCOME` 為 `RUN.PlanOutcome`（L659–660）；`check_ac2_the_plan`（L312–318）斷言 `plan`、`round_trip`、`routing`、`snapshot`、推薦候選 `CONDITIONAL`；guard 核對無 socket 且 `apptest_socketpair == []`（L109、L669）。 |
| **(3) Schema** | **PASS** | `check_ac3_the_schema`（L321–322）直接斷言 `validate_plan_response(result) == []`（於 AppTest 與 AC(8) 對照皆執行，C2 通過）。 |
| **(4) Evidence** | **PASS** | `check_ac4_the_evidence`（L325–335）斷言 `ids` 無重複、`"EV-ROAD" not in ids`、五個代號篩選順序恰好為 `["EV-DUSK", "EV-STATION", "EV-FORECAST", "EV-AREA"]`、全體候選每條規則 `evidence_ids` 皆在 `ids` 中、推薦候選規則 1 含 `"EV-DUSK"`、規則 4 為 `UNKNOWN` 且 `evidence_ids == []`。C2 通過，M2 被殺死。 |
| **(5)(a) 資料：回程是規則 3 範圍** | **PASS** | `legs_of`（L338–352）先驗證 `route_id`、`snapshot_id` 與 `world.route` 一致，再以公開函式 `moto_copilot.routes.segmenting.segment_route(route, SCHEME)` 依 SG-1／SG-6 獨立切出 `outbound` 與 `return`（不依賴 `in_rule3_range` 與 `mtc_app.results`）；`check_ac5a_the_return_is_rule3s_range`（L355–365）斷言 `weather` 非空、`seg_index` 為 `0..n-1`、`in_rule3_range` 在回程恰好為 True、去程恰好為 False 且兩者非空。C2 通過，M3b 證實判定非循環。 |
| **(5)(b) 畫面：天氣表** | **PASS**（靜態核對；AppTest 執行見 NV-2） | `weather_section`（L467–477）與 `check_ac5b_the_weather_tables`（L480–504）斷言天氣區組名依序恰好為 `**{TX_OPT_OUTBOUND}**` 與 `**{T.TX_WX_GROUP_RETURN}**`、各緊接 1 個 Dataframe、全天氣區恰好 2 個 Dataframe、欄名等於 `WX_COLUMNS`、「區段」欄涵蓋 `seg_index + 1` 集合分別等於 (a) 的去程與回程；逐列逐格與本檔自寫的 `runs_of`（L425–437）與 `expected_cells`（L440–456）比對，未使用 `mtc_app.results` 的 `weather_row`、`weather_runs`、`weather_groups`。 |
| **(6) 畫面數值的追溯** | **PASS**（靜態核對；AppTest 執行見 NV-2） | `result_area`（L507–521）以 `walk(at._tree)` 取 `F.K_PLAN` 按鈕後全部節點加按鈕前 PG-3 badge（斷言為 `LABEL_SNAPSHOT`）與 U-9 Caption（斷言為空）。`check_ac6_every_number_traces_to_the_result`（L543–607）斷言結果區含距離與四張卡片 Metric、`T.TX_CONF_OSM`、2 個 Tab 及兩 tab 全部 Table／Dataframe，且結果區外無 Tab、Dataframe 或此五項 Metric；沿用 `TAR.allowed(result)` 掃描 `HH:MM`、`N%`、`N 公里`；`FIXED_TOKEN_CONSTANTS = {}`（L94，0 例外）；Metric 依標籤比對並加強四張卡片對推薦候選欄位等值（L571–586）；候選表逐列比對、天氣表對照 (5)(b)；`assert found > 0`（L606）。 |
| **(7) 知識庫出處（KB-2）** | **PASS**（資料 C2 通過；畫面靜態核對，執行見 NV-2） | `check_ac7_the_knowledge_source`（L372–388）斷言 EXPLAIN_KB 請求 ≥ 1 次、每次 `kb_excerpts` 的 `doc_id` 字面為 `["KB-SYN-RAIN"]` 且鍵僅 `["doc_id", "excerpt"]`、`planner_text_status == "attached"`、`citations` 同時等於字面值與 `expected_citation()`（取自 `P.kb_doc()["entries"][0]`，非取自 result）、每筆 `doc_id` 在送出 excerpt 中、每份 `user_text` 通過 LM-6 且不含 `source.url`。`check_ac7_the_sources_on_the_screen`（L610–619）斷言 `at.tabs[0]` 恰有 1 個 `**{T.LABEL_CITATIONS}**`、其後 Markdown（經 `TAR.leaves` 去跳脫）含 `"- " + 標題 + T.TX_LIST_SEPARATOR + 位置`，且顯示 `PLANNER_TEXT` 與 `T.TX_PLANNER_SUPPLEMENT`。M1 與兩項自增突變皆被殺死。 |
| **(8) 對照測試** | **PASS** | `test_ac8_the_control_without_apptest_has_the_same_data`（L692–703）以同一 `world`、`load_backend` → `new_context` → `RUN.start_plan(plan_form(), ctx)` 執行共用 `check_data` 與 `check_opens == []`；`plan_form()` 寫於 worklog §6 且於 AppTest 測試 L658 斷言等值。C2 與 C6 皆通過。 |
| **(9) 用語與金鑰** | **PASS**（靜態核對；AppTest 執行見 NV-2） | `check_ac9_wording_and_key`（L622–631）對 `page_strings(at)` 逐行呼叫 `APE.check_wording(line)`（含 E-7 詞表與 CL-CONF-8 警特報規則，`test_app_product_entry.py:351–355`）並加檢 `assert "一週" not in line`；斷言 `P.FAKE_KEY` 不出現於畫面、`APE.session_values(at)`（含 `_old_state`、`_new_session_state` 元件狀態）與 `capsys` stdout＋stderr。 |
| **(10) 隔離** | **PASS** | Autouse `guard`（L99–109）啟用 `apptest_socketpair`（含 `no_network_no_llm`）、刪環境金鑰與端點變數、前後清空 `STUB` 並斷言 client 計數 0；`test_ac10_...` 兩測試（L174–203）於 C2 通過；`Opens`／`check_opens`（L112–171）全程禁止 repo `.env` 與 `data/`，`start_plan` 內僅開 `tmp_path` 與模組檔（L670、L703），情境全程 repo 檔限定為 `{".streamlit/config.toml", stations_snapshot_path}`（L671、L682–687；CL-KB-8 讀法確認見 §6）。 |
| **(11) 突變** | **PASS**（M1–M3、M3b 由本 Reviewer 重現；M4–M6 AppTest 見 NV-2） | Worklog §9 記錄 M1–M5 及補充 M3b、M6 共 7 項突變。本 Reviewer 獨立於 scratch 副本重跑 M1、M2、M3、M3b 與 2 項自增突變對 AC(8) 對照，6/6 全數 KILLED（§2.2）。無弱化突變情形。 |
| **(12) 不修改與完整測試** | **PASS（部分 NOT VERIFIED，見 NV-1、NV-2）** | C4 確認凍結 prompt 測試通過；worklog §4 完整列出 AC(1)–(13) → 測試名稱與 CL-CONF-22 (a)–(g) → 測試名稱。`git diff`、私有檔計數由派工者於事件 421 核對；乾淨 worktree 完整 pytest（`fs95`）由派工者提供正式證據。 |
| **(13) 用語（H-3）** | **PASS** | 模組 docstring（L15–26）與 worklog §0（L21–27）完整包含五項 H-3 聲明；`test_ac13_the_module_text_says_what_the_results_are_not`（L708–713）於 C2 通過。 |

### 3.3 停止條件核對

經核對程式碼與實測輸出：AC(4) Evidence 順序與 AC(7) `kb_excerpts`／`citations` 字面結果與實際執行完全一致；AC(5)(a) 採 `routes.segment_route` 達成獨立判定；AC(6) `FIXED_TOKEN_CONSTANTS` 為空、無不能追溯 token；Snapshot Mode 開關未修補 `live_routing` 且可開啟；未修改任何產品程式、既有測試或允許清單。**沒有任何停止條件被觸發或靜默繞過。**

---

## 4. SCONF-AC2（CL-CONF-22 (a)–(g)）覆蓋核對

| CL-CONF-22 | 對應測試與證據（`tests/test_conf_integration.py`） | 核對結果 |
| --- | --- | --- |
| **(a)** CONF-5 合成世界，無情境檔 | `World`（L241–253，`road_events` 為 `None`）＋`check_ac4_the_evidence`（無 `EV-ROAD`、規則 4 `UNKNOWN`） | Covered |
| **(b)** `app/main.py --config` AppTest、Snapshot Mode、按一次「規劃」、`plan`、`round_trip` | `test_sconf_ac2_...`（L636–662：`via_main`、`--config`、`live_routing is True` 未修補、`F.K_SNAPSHOT` 切換、`start_plans` 1 次、`check_ac2_the_plan`） | Covered（AppTest 執行見 NV-2） |
| **(c)** 直接斷言 `validate_plan_response(result) == []` | `check_ac3_the_schema`（L321–322） | Covered |
| **(d)** 規則 1–4 Evidence 順序 | `check_ac4_the_evidence`（L325–335） | Covered |
| **(e)** 天氣表回程是規則 3 範圍 | `legs_of`＋`check_ac5a_the_return_is_rule3s_range`（L338–365）＋`check_ac5b_the_weather_tables`（L480–504） | Covered（畫面執行見 NV-2） |
| **(f)** 說明有知識庫出處（KB-2） | `check_ac7_the_knowledge_source`（L372–388）＋`check_ac7_the_sources_on_the_screen`（L610–619） | Covered（畫面執行見 NV-2） |
| **(g)** 結果區時間、距離、百分比追溯到 PlanResult | `result_area`（L507–521）＋`check_ac6_every_number_traces_to_the_result`（L543–607）＋天氣表逐格（L480–504） | Covered（畫面執行見 NV-2） |

---

## 5. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-3（實驗與宣稱的誠信）— 通過**：
  - `tests/test_conf_integration.py:15–26` 與 `docs/governance/records/worklog/issue-95.md:21–27` 明確記載五項 H-3 聲明：腳本化回覆不代表語言模型行為；非 AB-1、W-LIVE-2 或 E2 結果且 AB-1 不因此記為 PASS；合成路線幾何非真實道路；合成 KB 條目非公開出處摘要；Snapshot Mode 為固定資料快照，不稱為即時或真實執行。
  - 全文無 `ETA_safe` 稱百分位數、無 ≥70% 稱官方警特報、無比 Google Maps 準確、無啟發式已驗證、無檔案只留本機等違規宣稱。
- **H-1（憑證、機密與付費呼叫，保守標示，測試面）— 通過（git gate 見 NV-1）**：
  - `ENTRY_ENV_FILE` 經 `via_main`（`test_app_product_entry.py:223`）與 AC(8)（`test_conf_integration.py:695`）一律指向 `tmp_path / "synthetic.env"`，內容僅含假金鑰 `sk-test-not-a-key`（L248–249）。
  - `check_ac9_wording_and_key`（L627–631）核對假金鑰不存在於畫面、session state（含元件狀態 `_old_state`、`_new_session_state`）、stdout 與 stderr。
  - `Opens`／`check_opens`（L157–171）全程禁止開啟 repo 根目錄 `.env` 與任何 `tmp_path` 外的 `.env`。
  - `client_factory` 一律注入（L258–260、L397、L695），`guard` 斷言 `anthropic.Anthropic` 建構計數為 0（L109、L669），無網路與付費呼叫。
  - 受審兩檔中均無真實憑證值、無使用者路徑（C5）。

---

## 6. Executor Concerns 判定（worklog §13 CC-1～CC-5）

五項均為觀察／設計說明，**均在契約範圍內（within contract），不構成 finding**：

1. **CC-1（M3 由 `planner/evaluate.py` 交叉檢查抓到；M3b 證實 AC(5)(a) 本身）**：經本 Reviewer 獨立重跑確認（§2.2），M3 使結果變為 `evaluation_failed`（由 `check_ac2_the_plan` 抓到），而 M3b 使規則 3 與天氣表一致反轉並由 `check_ac5a_the_return_is_rule3s_range`（L362）直接抓到，證明 AC(5)(a) 判定獨立且有效。
2. **CC-2（M5 由加強的卡片等值斷言抓到）**：`check_ac6_every_number_traces_to_the_result`（L571–586）在保留 `TAR.allowed(result)` 規則之外增加卡片對推薦候選欄位的精確等值斷言，屬更嚴格的檢查，符合 AC(11)「某個突變沒有使測試失敗時，加強測試使它失敗」之要求。
3. **CC-3（AC(10) 的 CL-KB-8 讀法）**：**確認成立。** CL-CONF-21 AC(10) 明文引用「CL-KB-8 的同一讀法」；依 `derivation-spec-kb.md:207`，CL-KB-8 將「情境執行期間」定義為 `start_plan` 之中。`test_conf_integration.py` 對 `start_plan` 內嚴格斷言 `check_opens(...) == []`（L670、L703），並對整個 AppTest 情境（`start_plan` 之前包含 Streamlit 載入 `.streamlit/config.toml` 與 `load_backend` 依 DD-CONF-4 讀取追蹤中加油站快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`）額外以 `repo_files_opened(...) <= scenario_repo_files()` 封閉允許集合（L671、L682–687），同時全程無例外禁止 `data/` 與 `tmp_path` 外之 `.env`。此讀法與實作完全符合 AC(10) 與 CL-KB-8。
4. **CC-4（天氣表每組 1 列、無 REPLAN）**：合成世界資料特性使然，多列合併已由 CONF-4 的 `tests/test_app_weather.py` 涵蓋，不影響 SCONF-AC2 條件。
5. **CC-5（`sys.addaudithook` 留存於行程）**：Python 直譯器特性使 audit hook 無法移除，但 `_audit`（L115–118）在 `Opens` 區塊外僅檢查空清單 `_RECORDERS`，無實際副作用風險。

---

## 7. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

---

## 8. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required Authority |
| --- | --- | --- | --- |
| **NV-1** | `git show` 核對 `725ff4e`／`2035bde` 檔清單、`git diff --name-status 73282f9..2035bde` 僅含兩新檔，以及 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 私有資料 gate | agy 沙箱無法存取父 repo 的 `.git/worktrees/ag95r1`（回報 `fatal: not a git repository`） | Dispatcher / Orchestrator（事件 421 已於主 checkout 核對並記錄） |
| **NV-2** | AppTest 測試 `test_sconf_ac2_a_round_trip_through_main_config_in_snapshot_mode`（含畫面突變 M4、M5、M6）與完整 pytest 套件 | agy 沙箱封鎖 loopback 致 AppTest 停滯，且完整套件依派工指示不於沙箱執行 | Dispatcher / Orchestrator（乾淨 worktree `fs95` 於 `2035bde` 之完整 pytest 正式證據） |
| **NV-3** | 本次 R1 派工之 agy session 層級 binding 證據（與 model diversity 最終確認） | 依 Bindings 第 3.3 節 (3)，由派工者於本 session 返回後核對 stream-json 與 `--log-file` | Dispatcher / Orchestrator（記入 run record 事件 421 後續事件） |
| **NV-4** | 真實 API、LLM、`.env`、私有騎乘資料及 AB-1／W-LIVE-2／E2 實際執行 | 超出 CONF-8 合成測試範圍（RB-3、RB-4、RB-7） | Acceptor（後續 W-LIVE-2／E2 階段） |

---

Verdict: PASS
