# Audit record — Issue #57（SRC-3）R1 Independent Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v1（`docs/governance/records/decisions/derivation-spec-src.md`：§5.0 共通規則、§5.3 SRC-3 Ticket、§4.4 介面設計、§1–§4、§6、§11 CL-SRC-1（允許 `road_events.py` 列於 `sources/` 檔案集合）、CL-SRC-5 與 CL-SRC-6（commit `384a7ee`：空 `events` 在契約內、`event_id` 前綴須等於所屬檔案之 `scenario_id`））→ GitHub Issue #57（body UTF-8 SHA-256 `c6873903b53cbff00507233257028980ff97c1e39596eb3bee7f94a9d69a4001`，與 `run-20261127-oc1-run7.md` §4 L189 完全一致）；TL-3 與送出前檢查契約（CL-PLN-16、R-35-SRC-1、BK-5、TI-PLN-TL3-1：`derivation-spec-pln.md`、`decision-20261121-spec-pln-phase-acceptance.md`）；高風險判定：`decision-20261117-high-risk-categories.md` §3–§5 |
| 受審 subject | detached HEAD `d82b7fac3424fba69d484e8978dad5640d6f1bb8`（專用 worktree `ag57r1`）；BASE `f3d14f9`。本票受審 commits：`4f9a82f802919d621b41976ea2ecdbef671558cd`（新增 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py` 與 `tests/fixtures/sources/` 下 3 個合成情境檔）與 R1 前 targeted correction `92c3719f8f56ec8e670b0d368742822bbf5fb250`（K-1：CL-SRC-6 `event_id` 前綴檢查）。`8bfb41b` 與 `ba598c6` 僅觸及 worklog `docs/governance/records/worklog/issue-57.md`。同區間其餘並行 commits（E2-9 #58、SRC-2 #56 `94693ef`、W-PLN-LIVE-RUN、DA records、run record commits 等）不在本審查範圍 |
| Audit 種類與輪次 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 審查角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 134 |
| 日期 | 2026-11-28 |
| 高風險類別 | **H-4**（沒有來源時是 UNKNOWN，不得預設 PASS，判定 3.4 第 3 項）、**H-3**（模擬事件的標示，判定 3.3 第 4 項）；FM-6 不觸及 |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項性質

1. **全新對話（Fresh context）**：本審查為以 `--new-project` 啟動的全新 agy 對話，未繼承任何前序執行對話歷史。
2. **獨立工作目錄（Isolated workspace）**：於專用 git worktree `ag57r1`（detached HEAD `d82b7fa`）內執行；worktree 內無 `data/` 與 `.env`，未讀取、列出或搜尋 worktree 以外任何專案路徑（僅使用 agy 自身 conversation scratch 目錄存放 pytest `--basetemp` 與獨立突變腳本之暫存複本，事後已移除暫存複本）。
3. **獨立查證（Independent verification）**：直接閱讀受審原始碼 `src/moto_copilot/sources/road_events.py`、測試 `tests/test_sources_road_events.py`、3 個情境 fixture、契約文件、`planner/types.py`、`planner/run.py`、`validator/rules.py`、`contracts/schemas.py`、`test_sources_fuel_val2.py` 及 git 歷史，並自行執行目標 pytest、FM-6 指紋核對、私有資料閘門與 10 項獨立突變測試；未將 Executor 的 worklog（`issue-57.md`）結論當作證據。
4. **角色分離與 binding 證據**：本審查以 `primary_reviewer` 執行；依 Bindings m8（`run-20261127-oc1-run7.md` 事件 30），agy 為偏好之 `primary_reviewer`。本次派工（run record 事件 134）的 session-level binding 證據由派工者於本審查返回後依 Bindings §3.3 (3) 核對並記入 run record（本審查者記為 **NOT VERIFIED**，待派工者核對）。

### (b) Model diversity

- **Executor**：`claude-opus-5-5`（`high`），依 `run-20261127-oc1-run7.md` 事件 134（agentId `a4fcc78df190bfd4a`；Executor 之正式 binding 核對由派工者記錄於 run record，屬本審查範圍外）。
- **Primary Independent Reviewer**：agy（Gemini 4 Neon (Medium)）。
- **判定**：跨模型多樣性成立（Claude Opus 5.5 vs. Gemini 4 Neon (Medium)；本審查者自身之 binding 證據待派工者於 run record 確認）。

---

## 2. 審查範圍與實際執行的檢查

本審查檢視受審 commits `4f9a82f` 與 `92c3719` 引入的 5 個檔案（`src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py`、`tests/fixtures/sources/road-events-RE-001.json`、`road-events-RE-901-real.json`、`road-events-RE-902-duplicate-event-id.json`）及其與 `planner/types.py`、`planner/run.py`、`validator/rules.py`、`contracts/schemas.py`、`sources/__init__.py`、`test_sources_fuel_val2.py` 之介面與邊界。全程無網路、無 GitHub 呼叫、未讀取 `data/` 或 `.env`、未執行 `experiments/` 下任何腳本。

### 2.1 靜態、範圍、FM-6、匯入與私有資料檢查

| 檢查項目 | 指令摘要 | 結果 |
| --- | --- | --- |
| HEAD 與受審 commits 隔離 | `git rev-parse HEAD`、`git log --oneline f3d14f9..d82b7fa`、`git show --stat 4f9a82f 92c3719 8bfb41b ba598c6` | HEAD `d82b7fac3424fba69d484e8978dad5640d6f1bb8`；`4f9a82f` 僅新增 `road_events.py`、`test_sources_road_events.py` 與 3 個 fixture；`92c3719` 僅修改 `road_events.py`（+18/−3）與 `test_sources_road_events.py`（+38）；`8bfb41b` 與 `ba598c6` 僅觸及 `docs/governance/records/worklog/issue-57.md` |
| 禁止修改路徑核對 | `git diff --name-only f3d14f9..d82b7fa -- src/moto_copilot/sources/__init__.py src/moto_copilot/sources/fuel.py src/moto_copilot/sources/cwa.py src/moto_copilot/planner src/moto_copilot/validator src/moto_copilot/routes src/moto_copilot/routing src/moto_copilot/app tests/test_sources_fuel_val2.py experiments/freeze experiments/e1_lite` | 空輸出（0 變更）；`test_sources_fuel_val2.py` L1385–1386 早已由 #55（CL-SRC-1）允許 `road_events.py`，本票未改動既有測試 |
| FM-6 與 E1 凍結不變 | `python -c "... freeze_manifest.code_fingerprint(Path('.')) ..."` 比對 `experiments/freeze/FM-20261120-01.json` | `code_fp_match: True`（`n_files: 16`）；`e1_plan_match: True`；`fm_sha256: 5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`violations: []` |
| Private-data gate | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| xfail／skip 標記檢查 | `(Select-String -Path tests/test_sources_road_events.py -Pattern "xfail\|skip" \| Measure-Object).Count` | **`0`** |
| 模組匯入與 I/O 檢查 | 人工檢視 `road_events.py` L45–52 並執行 `python -I -c "import sys; sys.path.insert(0, 'src'); import moto_copilot.sources.road_events as re_mod; ..."` | 僅匯入 `__future__`、`re`、`dataclasses`、`datetime`、`moto_copilot.contracts.freeze_manifest.parse_strict_json`、`moto_copilot.planner.types.RoadEventsInput`；無檔 I/O、無環境變數、無 log/print、無網路模組（`-I` 輸出之 `urllib` 係 `planner.types` 間接透過 `plan`/`jsonschema` 載入，非 `road_events.py` 所用）；`__all__` 匯出 8 項公開介面 |

### 2.2 目標測試

依派工 tool-use notes，pytest 一律於前景執行並傳入 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，且不在 agy sandbox 執行完整測試套件（見第 7 節 NV-2）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=.../scratch/pytest_tmp1 tests/test_sources_road_events.py` | **`239 passed in 3.98s`**（exit 0） |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=.../scratch/pytest_tmp2 tests/test_sources_road_events.py` | **`239 passed in 3.10s`**（exit 0，無 xfail／xpass／skip） |

### 2.3 獨立突變測試（10 項＋對照與哨兵）

於 agy 自身 scratch 目錄建立 `src/moto_copilot/` 隔離複本（不修改 worktree 任何檔案），以 `sys.path.insert(0, <scratch>/src)`、`-o pythonpath=` 並斷言 `_m.__file__` 指向 scratch 複本後，逐一植入突變執行 `pytest -x -q -p no:cacheprovider --basetemp=... tests/test_sources_road_events.py`（事後清除暫存複本）：

| ID | 類別 | 突變目標與內容 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- |
| M0 | 對照 | 未突變之 `road_events.py` | **PASS**（rc=0，`239 passed in 3.47s`） |
| M_sentinel | 哨兵 | 模組頂層 `raise RuntimeError("sentinel")`（驗證測試確實匯入 scratch 複本） | **KILLED**（rc=1，`RuntimeError: sentinel`） |
| M1 | H-4 / AC(1) | `scenario is None` 時改回傳 `RoadEventsInput(True, (), _evidence(...))`（無來源預設 PASS） | **KILLED**（rc=1，`test_ac1_without_a_scenario_file_there_is_no_source[plan_date0-RS-00000000a1]`） |
| M2 | H-4 / AC(4) / BK-5 | `not events` 時改回傳 `RoadEventsInput(True, (), _evidence(...))`（回報「有來源、沒有事件」） | **KILLED**（rc=1，`test_ac4_no_event_on_the_route_that_day_is_no_source[RS-00000000b2-plan_date0]`） |
| M3 | H-3 / AC(2) | 接受 `source = "real"`（移除 `real` 拒絕與 `citation` 非 null 檢查） | **KILLED**（rc=1，`test_ac2_an_event_value_outside_its_syntax_is_refused[citation-]`） |
| M4 | H-3 / AC(3) / NFR5 | `_evidence` 改標為 `source_type = "snapshot"`、`simulated = False`（移除模擬標記） | **KILLED**（rc=1，`test_ac3_the_events_of_this_route_on_this_date_with_their_simulated_evidence[RS-00000000a1-plan_date0-expected0]`） |
| M5 | H-3 / AC(3) / NFR5 | `EVIDENCE_SOURCE` 移除「模擬」字樣 | **KILLED**（rc=1，`test_ac3_the_events_of_this_route_on_this_date_with_their_simulated_evidence[RS-00000000a1-plan_date0-expected0]`） |
| M6 | AC(2) / CL-SRC-6 | 移除 `_scenario_problem` 的 `_own_event_id` 前綴檢查 | **KILLED**（rc=1，`test_ac2_cl_src_6_an_event_id_of_another_scenario_is_refused[RE-002-01-0]`） |
| M7 | AC(2) / CL-SRC-6 | 移除 `RoadEventScenario.__post_init__` 的 `_own_event_id` 前綴檢查 | **KILLED**（rc=1，`test_ac2_cl_src_6_a_scenario_built_directly_checks_the_prefix_too`） |
| M8 | AC(2) | 錯誤訊息重複錯誤值（`_scenario_problem` 前綴錯誤訊息納入 `event['event_id']`） | **KILLED**（rc=1，`test_ac2_cl_src_6_an_event_id_of_another_scenario_is_refused[RE-002-01-0]`） |
| M9 | AC(2) | 移除 `_scenario_problem` 的重複 `event_id` 檢查 | **KILLED**（rc=1，`test_ac2_a_repeated_event_id_is_refused[0-1]`） |
| M10 | H-4 / AC(5) / CL-PLN-16 | 有事件時不附 `EV-ROAD`（`RoadEventsInput(True, events, None)`） | **KILLED**（rc=1，`test_ac3_the_events_of_this_route_on_this_date_with_their_simulated_evidence[RS-00000000a1-plan_date0-expected0]`） |

**摘要：10/10 獨立突變全數 KILLED（M0 對照通過、M_sentinel 確認隔離有效）。**

---

## 3. AC(1)–(5)、CL-SRC-1／5／6 與排除項逐條核對

| 項目 | 契約要求（SPEC-SRC v1 §4.4、§5.0、§5.3、§11） | 程式碼與測試證據 | 判定 |
| --- | --- | --- | --- |
| **AC(1)** | 真實日期（沒有情境檔）一律 `source_available=False`、沒有事件與 Evidence | `road_events.py` L240–242（`no_source()` 回傳 `RoadEventsInput(False, (), None)`）、L269–270（`scenario is None` 回傳 `no_source()`）。測試：`test_ac1_without_a_scenario_file_there_is_no_source`（15 組合：5 路線代號 × 3 日期，含 `2026-11-28`；同時驗證 `judge_rule4` 為 `UNKNOWN`／`R4_NO_SOURCE`、`evidence_ids == []`）、`test_ac1_no_source_is_the_tl3_form_without_a_source`；突變 M1 KILLED | **PASS** |
| **AC(2)** | 情境檔的每一個鍵缺少、多出、語法不合、`source = real`、重複的 `event_id`，以及 **CL-SRC-6**（`event_id` 前綴須等於所屬檔案 `scenario_id`）各被拒絕，且訊息不重複錯誤值、無例外鏈結 | `road_events.py` L85–88（固定前綴訊息、於 `except` 區塊外拋出無 `__cause__`/`__context__`）、L91–112（ASCII regex `fullmatch`、`_own_event_id` 檢查前 6 字元等於 `scenario_id` 且第 7 字元為 `-`、真實日曆日期檢查）、L136–153（`source == "real"` 優先於 `citation` 拒絕、`simulated` 須 `citation is None`）、L163–172（直接建構 `RoadEventScenario` 亦檢查前綴與重複 `event_id`）、L175–235（`parse_strict_json` 拒絕 BOM／重複鍵／NaN／非 UTF-8、精確鍵集合、欄位語法、前綴、重複 `event_id`）。測試：L167–380 涵蓋頂層與事件缺鍵／多鍵、16 種 `scenario_id` 與 69 種事件欄位不良值、10 組 CL-SRC-6 前綴不符＋3 組相符＋直接建構檢查、`real`（含 `road-events-RE-901-real.json`）、重複 `event_id`（含 `road-events-RE-902-duplicate-event-id.json`）、9 種非嚴格 JSON 與對照案例、`assert_clean_error` 驗證 `MARK`／錯誤值不出現且無 `__cause__`/`__context__`；突變 M3、M6、M7、M8、M9 KILLED | **PASS** |
| **AC(3)** | 有該路線該日的事件時 `source_available=True`，`evidence` 是 `EV-ROAD` 並標示模擬（NFR5、SPEC-001 §6）；其他路線或其他日期的事件不出現 | `road_events.py` L78（`EVIDENCE_SOURCE = "路況事件情境檔（模擬，人工編寫）"`）、L245–250（`_evidence` 回傳全新 dict：`evidence_id="EV-ROAD"`、`source_type="simulated"`、三個時間欄位皆 `None`、`version=scenario.scenario_id`、`coverage` 含路線與日期、`simulated=True`）、L271–275（依 `e.route_id == route_id and e.date == plan_date` 依檔序篩選）。測試：L384–441 驗證 3 組命中案例、`validate_evidence(ev) == []`、9 鍵集合、25 組跨路線／跨日期不洩漏、每筆事件恰出現一次、每次回傳新複本、`judge_rule4` 對 `closure` 與 `control` 皆回 `FAIL`／`R4_ROAD_EVENT`；突變 M4、M5、M10 KILLED | **PASS** |
| **AC(4)** | 沒有事件時不回報「有來源、沒有事件」（BK-5）；空 `events` 清單在契約內且 fail closed（CL-SRC-5） | `road_events.py` L216–235（接受空 `events` 清單，CL-SRC-5）、L273–274（`if not events: return no_source()`）。測試：`test_ac4_no_event_on_the_route_that_day_is_no_source`（8 組他日／他路線／`RG-`／`R01`）、`test_ac4_an_empty_scenario_never_gives_a_source`（`RE-003` 空清單 × 25 組合皆 `no_source`）、`test_ac4_h4_no_output_of_events_for_can_make_rule4_pass`（50 組合確認 `source_available is bool(events)` 且規則 4 僅 `FAIL` 或 `UNKNOWN`）、`test_ac4_wrong_arguments_raise_instead_of_giving_a_result`（13 組非法參數含 `datetime` 拒絕）；突變 M2 KILLED | **PASS** |
| **AC(5)** | 輸出通過 `planner` 對 TL-3 的送出前檢查（CL-PLN-16），以 `planner.run` 的既有函式在合成 `PlanContext` 上證明；規則 4 對 `source_available=False` 是 UNKNOWN、對 `closure` 是 FAIL | `planner/run.py` L358–370（`_check_configuration` 檢查 CL-PLN-16 與 `check_tool_evidence`）。測試：L526–601（`test_ac5_the_pre_send_check_takes_every_output_and_refuses_a_source_without_ev_road` 對全部 50 種輸出呼叫 `RUN._check_configuration` 與 `check_tool_evidence("snapshot", ...)` 皆回 `None`，對照案 `RoadEventsInput(True, ..., None)` 於 `start_plan` 遭 `CL-PLN-16` 拒絕且 `transport.sent == []`；另經 `start_plan` 完整合成流程證明無來源與他路線情境為 `UNKNOWN`／`R4_NO_SOURCE`、`CONDITIONAL`、無 `EV-ROAD`；同路線同日 `closure` 與 `control` 為 `FAIL`／`R4_ROAD_EVENT`、`INFEASIBLE` 且結果含標示模擬之 `EV-ROAD`） | **PASS** |
| **合成資料與排除項** | Fixtures 全為手寫合成 `simulated`（虛構路線與日期）；不實作真實公告、TDX、TI-PLN-TL3-1；僅改動允許檔案；FM-6 不變；無網路 | 檢閱 3 個 fixture 檔：路線僅虛構 `RS-00000000a1`／`RS-00000000b2`、日期皆為 `2031-03-08`／`2031-03-09`；`RE-001` 與 `RE-902` 均 `source="simulated"`、`citation=null`；`RE-901` 僅作拒絕測試且出處註明「測試用，不是真實的公告」。`tests/test_sources_road_events.py` L54–70 以 autouse `no_network` 封鎖 socket。排除路徑 diff 為空、`planner/types.py` 未改動（TI-PLN-TL3-1 未觸及）、FM-6 指紋 16 檔完全相符 | **PASS** |

---

## 4. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-4（沒有來源時是 UNKNOWN，不得預設 PASS；決策關卡的 fail-closed 語義）**：
  - 無情境檔（真實日期）、空 `events` 清單（CL-SRC-5）、或情境檔中無該路線該日事件時，`events_for` 一律回傳 `RoadEventsInput(False, (), None)`，永不回報「有來源、沒有事件」（BK-5），經 `judge_rule4` 與 `planner.run.start_plan` 均得 `UNKNOWN`（`R4_NO_SOURCE`），且不會產出 `FEASIBLE` 候選（M1、M2 KILLED）。
  - 凡有來源必附合法之 `EV-ROAD` Evidence（R-35-SRC-1、CL-PLN-16），並通過 `planner.run._check_configuration` 與 `check_tool_evidence`（M10 KILLED）。
  - 情境檔任何缺鍵、多鍵、非嚴格 JSON、語法錯誤、前綴不符（CL-SRC-6）、重複 `event_id` 或非法參數（含以 `datetime` 傳入 `plan_date`）均明確拋出固定訊息例外，不靜默回退為無來源或部分事件（M6–M9 KILLED）。
  - `validator/rules.py` 與 `planner/` 未被修改。
- **H-3（模擬事件的標示；實驗與宣稱的誠信）**：
  - 每個 `EV-ROAD` 皆具 `source_type = "simulated"`、`simulated = True`、三個時間欄位皆為 `None`，`source` 固定為 `"路況事件情境檔（模擬，人工編寫）"`（M4、M5 KILLED）。
  - `source = "real"` 於 v1 一律拒絕（不論 `citation` 是否為 `null`；M3 KILLED），系統不會產出標示為真實的公告事件。
  - 用語核對：`road_events.py` 與 `test_sources_road_events.py` 皆明確註記資料為手寫合成與模擬，從未稱為真實路況公告，且未含受禁宣稱（`P90`、百分位、警特報、Google、已驗證等，`test_wording_no_claim_of_real_data_or_validation` 通過）。
  - FM-6 與 E1 凍結未觸及，無凍結前開啟保留行程的路徑。

---

## 5. Executor Concerns（worklog `issue-57.md` §10、§13.4）判定

註：原 C-2 與 C-3 已由 DA 於 R1 前以 CL-SRC-5、CL-SRC-6（`384a7ee`）裁決，其中 CL-SRC-6 已於 K-1（`92c3719`）實作並驗證通過。以下僅就交由 Reviewer 判定之 C-1、C-4 作成結論：

| Concern | 判定 | 依據與說明 |
| --- | --- | --- |
| **C-1**（D-57-2：情境檔 `route_id` 僅接受 10 碼小寫十六進位 `RS-[0-9a-f]{10}`） | **Within contract**（非缺陷，無須 route 至 DA） | 本專案 SPEC-001 §2 與 `src/moto_copilot/contracts/schemas.py` L25 均明定 `ROUTE_ID_BODY = r"(R[0-9]{2}|R[SG]-[0-9a-f]{10})"` 為小寫十六進位；所有既有採用路線之 `route_id` 皆為小寫。拒絕大寫可避免手寫情境檔因大小寫拼寫差異而靜默無法比對（fail-closed），符合 H-4 與 SPEC-SRC §4.4。 |
| **C-4**（D-57-15：AC(5) 測試直接呼叫 `planner.run._check_configuration` 並唯讀匯入 `tests/test_integration_pln.py` 之合成世界） | **Within contract**（資訊項，非缺陷，無須 route 至 DA） | AC(5) 明確要求以 `planner.run` 的既有函式在合成 `PlanContext` 上證明送出前檢查（CL-PLN-16）與規則 4 行為。測試同時涵蓋公開入口 `start_plan` 的 4 組端到端執行與 `_check_configuration` 對全部 50 種輸出的直接檢查，未修改 `planner/` 或 `test_integration_pln.py`。未來若 `planner.run` 或 `test_integration_pln.py` 內部重構時同步維護此測試即可。 |

---

## 6. Findings

- **Blocking findings**：**0**。
- **Non-blocking findings**：**0**。

---

## 7. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-1 | 本次 agy R1 派工（run record 事件 134）之 session-level binding 證據 | 依 Bindings §3.3 (3) 與派工指示，由派工者於本審查返回後核對 log 並記入 run record | Orchestrator（派工者） |
| NV-2 | 完整測試套件（`python -m pytest -q`） | 依派工 tool-use notes，完整套件於 agy sandbox 曾發生停滯，故本審查僅於前景執行目標測試 `tests/test_sources_road_events.py`（兩輪各 `239 passed`）；完整套件證據由派工者另行提供於 run record | Orchestrator（派工者） |
| NV-3 | 私有騎乘資料、真實路況公告來源與下游 W-E2-DATA 跨檔整合 | 本 worktree 無 `data/` 與 `.env`、禁止網路；真實公告來源屬 §5.3 排除項，W-E2-DATA 屬後續工作 | acceptor（RB-7、OC-1）／下游 work item |

Verdict: PASS
