# Independent Audit Record — Issue #84（SPEC-CONF v1 CONF-3）R1（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md`：DD-CONF-10、DD-CONF-11、DD-CONF-13 (1)、§6.0、§6.3、§10、§16 CL-CONF-1～3、§17 CL-CONF-4～5、§18 CL-CONF-6～7）→ `docs/governance/records/decisions/decision-20261203-issue84-qda.md`（`2ff0770`）→ GitHub Issue #84（UTF-8 SHA-256 `6475fd46b0510a213e86def638f9da4e6c4ade5d4d2014d5f7cc290087bea4b8`） |
| 受審 Subject | detached HEAD `48253bc096be014fb9d6ae01a62028f9bdbb197c`，BASE `a0aa6c3`；受審實作 commit `a69a786`（`planner/types.py`、`planner/run.py`、`planner/assemble.py`、`product/route_tools.py`、`tests/test_planner_route_tools.py`、`tests/test_product_route_tools.py`、`tests/test_integration_pln.py` 一處斷言）＋ targeted correction `87a4d3f`（`tests/test_planner_kb.py` 單一函式本體） |
| Audit 種類 | Ticket independent audit，**R1**，**cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9，Run 7 事件 30） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 365 |
| 日期 | 2026-12-03 |

## 1. Assurance

### (a) Context independence（治理 §2.3 四項 properties）

1. **Independent context**：本次為以 `--new-project` 啟動的全新 agy 對話；bounded pack 只提供契約、subject 識別與相關紀錄路徑，不含 Executor 結論。所有判斷均由本 Reviewer 直接閱讀受審檔案、執行測試與獨立突變後自行形成。
2. **Verifiable binding**：本角色為 Bindings m8／m9（Run 7 事件 30）指定之 preferred `primary_reviewer`（agy）。本次派工（Run 7 事件 365）的 session 層級 binding 證據（stream-json `init`、`--log-file` model override、LLM Monitor 例外與存取紀錄）由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 run record；本 Reviewer 記為 **NOT VERIFIED（NV-3）**，待派工者補錄。
3. **Autonomous access**：本 Reviewer 於專用 git worktree 內自行閱讀契約、裁決、原始碼與測試，自行執行目標 pytest、契約 CLI 與 9 項獨立突變；未以 Executor worklog（`docs/governance/records/worklog/issue-84.md`）的宣稱作為證據。未存取 worktree 以外之 repo 路徑、未存取 `data/` 或 `.env`、未執行 `experiments/` 腳本、未連網。
4. **Self-written record**：本 record 由本 Reviewer 直接寫入 `docs/governance/records/audit/issue-84-c1-r1.md`，為 worktree 中唯一新增的檔案；未修改、stage 或 commit 任何其他檔案。

### (b) Model diversity

- **Executor**：依 Run 7 事件 354 與 worklog §2，為 `gov-executor`（`claude-opus-5-5`／`high`；正式 binding 核對由派工者記入 run record）。
- **Primary Independent Reviewer**：agy，**Gemini 4 Neon (Medium)**（`gemini-4-neon-medium`；正式 binding 核對由派工者於 Run 7 事件 365 返回後記錄）。
- 兩者分屬不同模型家族（Claude Opus 5.5 與 Gemini 4 Neon Medium）；因本次派工的正式 binding 證據尚待派工者核對（NV-3），本 record 不自行宣告已完成驗證的 model diversity（no verified model diversity claim pending dispatcher binding check）。

## 2. 審查範圍與執行之檢查

受審範圍為 SPEC-CONF v1 §6.3（CONF-3）連同 §6.0、DD-CONF-10、DD-CONF-11、DD-CONF-13 (1)、§18 CL-CONF-6 與 CL-CONF-7（`decision-20261203-issue84-qda.md`），以及高風險類別 `decision-20261117-high-risk-categories.md` §5 針對 H-4、H-3 與 H-2 的最低核對要求。同分支上屬於 CONF-4（`app/mtc_app/`、`tests/test_app_*`）或其他紀錄的 commits 不在本次受審範圍。

### 2.1 目標測試、凍結位元組測試、契約 CLI 與靜態檢查

所有 pytest 皆於前景執行，並依沙箱限制使用 `-p no:cacheprovider --basetemp=<agy scratch directory>`。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_r1_a tests/test_planner_route_tools.py tests/test_product_route_tools.py tests/test_planner_kb.py tests/test_integration_pln.py` | **328 passed, 6 failed**（89.79s）。6 個失敗全為 `test_lf_line_endings[...]`（`test_planner_kb.py` 3 個、`test_integration_pln.py` 3 個），原因皆為 worktree 沙箱內無法存取主 repo 的 `.git/worktrees/ag84r1`（`git ls-files` 回傳 exit 128）；其餘 328 個功能測試（含 `test_planner_route_tools.py` 38 個、`test_product_route_tools.py` 52 個、`test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 與 `test_as6_the_evidence_of_a_routing_plan`）全數 PASS |
| 目標測試（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pytest_r1_b tests/test_planner_route_tools.py tests/test_product_route_tools.py tests/test_planner_kb.py tests/test_integration_pln.py` | **328 passed, 6 failed**（86.73s），失敗原因同上；**0 skipped, 0 xfailed, 0 xpassed** |
| `xfail`／`skip` 標記掃描 | `Select-String -Path tests/test_planner_route_tools.py,tests/test_product_route_tools.py,tests/test_planner_kb.py,tests/test_integration_pln.py -Pattern 'xfail\|skip'` | **0 筆命中**（無任何 xfail 或 skip 標記） |
| 凍結提示位元組測試（CL-CONF-7 (1)） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_e2_frozen tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **1 passed, 177 deselected**（1.25s） |
| 資料契約 CLI | `PYTHONPATH=src python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | `derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`（exit 0） |
| 工作樹換行符檢查 | Python 檢查 CONF-3 相關 8 個程式／測試檔與 `worklog/issue-84.md` 位元組是否含 `\r` | **9／9 全部為純 LF** |
| Git 狀態、diff 範圍與私有資料 gate | `git status --short; git rev-parse HEAD; git show --stat --oneline a69a786; git show --stat --oneline 87a4d3f; git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **NOT VERIFIED（NV-1）**：沙箱內 `.git` 指向主 repo 的 worktree metadata，git 回傳 `fatal: not a git repository`（exit 128），由派工者補驗 |
| 完整 pytest 與 AppTest 測試 | 依派工指示不執行（`tests/test_app_*.py`、`tests/test_ing_integration.py` 與全套） | **NOT RUN（NV-2）**；由派工者乾淨 worktree 完整套件 `fs84`（`423fa43`，Run 7 事件 365：`17082 passed`，exit 0）作為補充證據 |

### 2.2 獨立突變測試（於 agy scratch 暫存副本執行）

於 `<agy scratch directory>/mut84` 建立獨立副本（複製 `src/`、`tests/`、`pyproject.toml`、`docs/spec`、`docs/cr`、`docs/governance/records/decisions`），確認子行程載入副本內的 `planner/run.py` 與 `product/route_tools.py`；對照組（無突變）執行 `tests/test_planner_route_tools.py`、`tests/test_product_route_tools.py` 與 `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 得到 **91 passed**（39.85s）。以下 9 項獨立突變逐一套用、以 `-x` 測試後還原，最後刪除副本（`CLEANED: True`）：

| ID | 突變內容 | 目標檔 | 結果 | 第一個捕獲的測試 |
| --- | --- | --- | --- | --- |
| MU-1 | 將 `route_tools` 綁定移到 `prepare_route` 之後 | `planner/run.py` | **KILLED** | `tests/test_planner_route_tools.py::test_ac2_route_tools_is_called_once_after_resolve_and_before_prepare_route` |
| MU-2 | 綁定後移除 `_check_configuration(bound, form)`（跳過 TL-5／CL-PLN-16 重新核對） | `planner/run.py` | **KILLED** | `tests/test_planner_route_tools.py::test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome[start_plan-live_api dusk in Snapshot Mode]` |
| MU-3 | 將 `_bind_route_tools` 的例外改成 `routing_unavailable` 路線錯誤 Outcome | `planner/run.py` | **KILLED** | `tests/test_planner_route_tools.py::test_ac3_a_route_tools_error_is_a_fixed_error_not_an_outcome[start_plan-a dict]` |
| MU-4 | 暮光終改用 `form.data_mode` 標示而非固定 `"snapshot"` | `product/route_tools.py` | **KILLED** | `tests/test_product_route_tools.py::test_ac4_the_tools_are_the_sources_computed_for_this_route[live]` |
| MU-5 | 路段對不到鄉鎮（`fully_unmapped`）時回傳預設 `PASS` 而非 `UNKNOWN` | `product/route_tools.py` | **KILLED** | `tests/test_product_route_tools.py::test_ac4_a_route_end_in_no_township_is_r3_area_unmapped` |
| MU-6 | `routing` 路線的 `EV-ROUTE` `source` 移除 OpenStreetMap／ODbL 出處文字 | `planner/assemble.py` | **KILLED** | `tests/test_planner_route_tools.py::test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3[clarify_plan]` |
| MU-7 | `target_gpx` 路線的 `EV-ROUTE` `source` 誤套用 OSM 出處文字 | `planner/assemble.py` | **KILLED** | `tests/test_planner_route_tools.py::test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3[target_gpx]` |
| MU-8 | `PlanContext` 中將 `route_tools` 移到 `knowledge` 之前 | `planner/run.py` | **KILLED** | `tests/test_planner_kb.py::test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` |
| MU-9 | 元件不就緒時回傳 `placeholder_tools()` 而非 fail closed 拋出例外 | `product/route_tools.py` | **KILLED** | `tests/test_product_route_tools.py::test_a_component_that_is_not_ready_fails_closed[forecast]` |

9／9 突變全部 KILLED，無倖存突變。

## 3. 逐條 AC 與契約核對

| 條款 | 核對結果 | 證據（`file:line` 與測試） |
| --- | --- | --- |
| DD-CONF-10 (1) `RouteTools` | **符合** | `src/moto_copilot/planner/types.py:80,932-952`：`@dataclass(frozen=True, slots=True, repr=False)`，四欄嚴格檢查 `type(...) is not kind`，`__repr__` 只含四欄各自的摘要。測試 `test_route_tools_takes_exactly_the_four_tl_types`、`test_route_tools_repr_shows_only_the_fields_summaries` 通過 |
| DD-CONF-10 (2) `PlanContext.route_tools` 與 CL-CONF-6 | **符合** | `src/moto_copilot/planner/run.py:360-361,387-388`：`route_tools` 為 `knowledge` 之後最後一欄，預設 `None`，非 `None` 時須 `callable`（否則固定訊息 `TypeError`）。`tests/test_planner_kb.py:243-249`：函式名稱 `test_ac1_plan_context_knowledge_is_the_last_field_and_defaults_to_none` 不變，含引用 `SPEC-CONF CL-CONF-6`（DD-CONF-10 (2)）之註解，三項斷言（`fields[-1]` 為 `route_tools` 且預設 `None`、`fields[-2]` 為 `knowledge` 且預設 `None`、`fields[:-2]` 等於原本 11 欄順序）完全符合 `decision-20261203-issue84-qda.md` §2 與 CL-CONF-6；MU-8 KILLED |
| §6.3 AC(1)（依 CL-CONF-6） | **符合** | `src/moto_copilot/planner/run.py:535-536`（`ctx.route_tools is None` 時不進入綁定）。`tests/test_planner_route_tools.py:186-241`：`test_ac1_without_route_tools_the_plan_result_is_the_one_before_conf3[5]` 以 5 個情境比對正規化 SHA-256 與修改前一致，`test_ac1_binding_the_same_four_values_gives_the_same_bytes` 通過。既有測試全數通過見派工者 `fs84`（Run 7 事件 365：`17082 passed`）；`tests/test_integration_pln.py:1498` 僅更新一處 `EV-ROUTE` `source` 斷言；`tests/test_planner_kb.py:243-249` 僅依 CL-CONF-6 修改單一函式本體（git diff 範圍由派工者於 NV-1 補驗） |
| §6.3 AC(2) 綁定時機與取代 | **符合** | `src/moto_copilot/planner/run.py:508-546,593-598`：`_resolve` 成功後、`prepare_route` 之前呼叫 `_bind_route_tools` 一次，以 `dataclasses.replace` 建立新 `PlanContext` 供 `prepare_route`、`evidence`、`plan_rounds` 使用。`tests/test_planner_route_tools.py:286-367` 驗證順序 `["resolve", "route_tools", "prepare_route"]`、`continue_plan` 只在回答後呼叫一次、可辨識的 `CONF3-MARK-*` Evidence 進入 PlanResult、佔位 `Rule3Input.evaluate` 呼叫次數為 0（對照測試確認未綁定時會被呼叫）；MU-1 KILLED |
| §6.3 AC(3) 錯誤邊界與 `RouteFailure` | **符合** | `src/moto_copilot/planner/run.py:508-522,529-536,643,671`：`_call_fixed`＋`@_no_chain` 確保 `route_tools` 丟例外、回傳非 `RouteTools`、Snapshot Mode 給 `live_api` Evidence（含 `EV-AREA`）、`road_events.source_available=True` 缺 `EV-ROAD` 一律以固定訊息例外向上傳，無 Outcome、無 `__cause__`／`__context__`、不含值；`RouteFailure` 在第 530–534 行直接回傳，不呼叫 `route_tools`。`tests/test_planner_route_tools.py:345-451`（20 個 parametrize 錯誤案例＋live 模式對照）全數通過；MU-2、MU-3 KILLED |
| §6.3 AC(4) 與 DD-CONF-11 `ProductRouteTools` | **符合** | `src/moto_copilot/product/route_tools.py:61-160`：(1) 以 `c.pace_inputs().header["category_scheme"]` 切段並 `map_segments`（配速表於 readiness 後改變時 fail closed）；(2) `dusk_for_route(..., data_mode="snapshot")` 恆為 `snapshot`（MU-4 KILLED）；(3) `station_inputs(..., evidence=True)`；(4) 有情境檔用 `events_for`（保留 `simulated`），無情境檔用 `no_source()`（規則 4 UNKNOWN、計畫狀態非 `FEASIBLE`）；(5) 規則 3 涵蓋時依 `pop_class` 判定 PASS／FAIL 且 `weather` 非空並通過 `validate_plan_response`（含 V-17～V-20）；對不到鄉鎮 → `R3_AREA_UNMAPPED`（MU-5 KILLED）；超出預報 → `R3_OUT_OF_COVERAGE`；兩縣市 → `R3_AREA_UNMAPPED`（UNKNOWN，D-31，CL-CONF-7 (3) 接受）；`EV-AREA` `source` 等於 `AREA_SOURCE = "內政部國土測繪中心 鄉鎮市區界線（1140318 版）"`（CL-CONF-7 (2) 附條件接受）、`version` 為鄉鎮檔 SHA-256；(6) `placeholder_tools()` 之規則 3 一呼叫即拋出固定 `RuntimeError`；(7) 元件不就緒時 fail closed（MU-9 KILLED）。`tests/test_product_route_tools.py` 52 個測試全數通過 |
| §6.3 AC(5) 與 DD-CONF-13 (1) `EV-ROUTE` | **符合** | `src/moto_copilot/planner/assemble.py:147-149,439-446`：`_SOURCE_ROUTING = "路線引擎 {engine_name}（地圖資料 © OpenStreetMap 貢獻者，ODbL）"`、`_SOURCE_GPX = "目標路線 GPX"`（不變）。`tests/test_planner_route_tools.py:456-471`、`tests/test_integration_pln.py:1498` 通過；MU-6、MU-7 KILLED |
| §6.3 AC(6) 匯入與無副作用 | **符合** | `tests/test_planner_route_tools.py:496-504`（AST 檢查 `planner/` 下所有 `.py` 不匯入 `product`）；`tests/test_product_route_tools.py:534-597`（AST 匯入清單與禁用名稱、`python -I` 子行程載入檢查、monkeypatch 封鎖寫檔／環境變數／網路守衛）全數通過 |
| §6.3 AC(7) 突變覆蓋 | **符合** | 本 Reviewer 獨立執行 9 項突變（MU-1～MU-9，完整涵蓋 AC(7) 四項與 CL-CONF-6／H-4／DD-CONF-13 (1)），全數 KILLED |

## 4. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-4（決策關卡的 fail-closed 語義；§6.3 標示）**：**通過**。所有缺漏、未就緒、超出涵蓋、對不到鄉鎮、跨縣市、無路況情境檔、配速表變更與 `route_tools` 失敗路徑均經原始碼檢查、測試與獨立突變（MU-1～MU-5、MU-9）確認結果為 `UNKNOWN` 或固定訊息例外，絕不預設 `PASS`、不補值、不將程式錯誤偽裝成 `routing_unavailable` 或 `UNKNOWN`；綁定後重新執行 CL-PLN-16 與 TL-5 核對；佔位規則 3 永不被評估。
- **H-3（實驗與宣稱的誠信；§6.3 標示）**：**通過**。`routing` 路線的 `EV-ROUTE` `source` 逐字符合 DD-CONF-13 (1)，目標 GPX 不變；`EV-AREA` `source` 依 CL-CONF-7 (2) 附條件接受（僅適用於 1140318 版鄉鎮檔）；`EV-DUSK` 固定標為 `snapshot`，不隨 `form.data_mode` 改變；`EV-ROAD` 模擬情境維持 `simulated` 標記；`tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過；未將合成或技術檢查結果宣稱為 E1 Lite／E2 結果。
- **H-2（私有騎乘資料與位置；派工最低核對）**：**程式與測試部分通過；git gate 待補驗（NV-1）**。`RouteTools.__repr__`、`ProductRouteTools.__repr__`、`PlanContext.__repr__` 與所有固定訊息例外均不含路線幾何、座標、錨點、鄉鎮名稱／代號或路徑（`test_route_tools_repr_shows_only_the_fields_summaries`、`test_ac6_no_rule_input_holds_a_coordinate_in_its_repr`、`test_a_failure_inside_is_a_fixed_error_of_the_same_builtin_kind[28]`、`test_a_towns_error_with_the_route_id_is_not_passed_on`）；`test_product_route_tools.py` 使用 10°N／20°E、2030 年與「合成…」地名，`test_planner_route_tools.py` 依 CL-CONF-3 沿用已審查之 PLN-6 合成世界並記於 worklog D-6。`git ls-files` 私有資料計數由派工者於 NV-1 補驗。

## 5. Findings

無 blocking findings，無 non-blocking findings。

（已知且依派工／DA 裁決不列為 finding 之項目：worklog §12.7 將 `87a4d3f` 之 parent 誤記為 `b3f156a`（實為 `7852e3b`，將於 P8 更正）；Executor 共用工作樹全套測試中 `tests/test_app_results.py` 之失敗歸因於 CONF-4 未提交變更，已由派工者乾淨 worktree `fs84` 全套通過取代；`decision-20261203-issue84-qda.md` 的 CL-CONF-6 與 CL-CONF-7 (1)～(3) 為已接受契約。）

## 6. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required Authority |
| --- | --- | --- | --- |
| NV-1 | `git diff a0aa6c3..48253bc`、`git show a69a786`／`87a4d3f` 確認只改動 CONF-3 允許檔案與單一 CL-CONF-6 函式、凍結檔／`app/`／`planner/llm/`／`experiments/` 未改動、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0，以及 6 個呼叫 `git ls-files` 的 `test_lf_line_endings` 測試 | agy worktree 沙箱無法讀取主 repo 的 `.git/worktrees/ag84r1`（`fatal: not a git repository`，exit 128） | **Orchestrator／派工者**（註：6 個 `test_lf_line_endings` 已於 Run 7 事件 365 派工者乾淨 worktree `fs84` 全套 `17082 passed` 通過；git diff 範圍與 `git ls-files` 計數請派工者補驗） |
| NV-2 | 完整 pytest 套件與 AppTest 類測試（`tests/test_app_*.py`、`tests/test_ing_integration.py`） | 依派工指示於 agy 沙箱內不執行（沙箱會停住或阻擋 loopback），記為 NOT RUN | **Orchestrator／派工者**（已由 Run 7 事件 365 乾淨 worktree `fs84` 於 `423fa43` 執行 `17082 passed`，exit 0 提供補充證據） |
| NV-3 | 本次 R1 派工（Run 7 事件 365）之 agy session binding 與存取紀錄核對 | 依 Bindings §3.3 (3)，由派工者於本 session 返回後核對並記入 run record | **Orchestrator／派工者** |
| NV-4 | 使用真實騎乘資料、真實 1140318 版鄉鎮界線檔、真實氣象預報快照與暮光終表的端到端執行 | 本次審查限合成資料，worktree 無 `data/` 與 `.env`（RB-7；屬 W-LIVE-2 範圍） | **acceptor**（RB-7／W-LIVE-2） |

Verdict: PASS
