# Audit record — Issue #66（SPEC-WX v1 WX-3）：Cycle 1 R1 Independent Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md` §5 DD-WX-\* 含 DD-WX-13、§6.0、§6.3 WX-3、§15 CL-WX-1～CL-WX-10）→ GitHub Issue #66（body UTF-8 SHA-256 `fb6b16f33a330b78a26f728775f20f6a490f6575a54bbe6103750b9d9e12b995`，對應 run record §4）；並適用 `decision-20261128-spec-e2-phase-acceptance.md`（EF-6、R-S1、R-S2、R-S7、R-S9）、`decision-20261117-high-risk-categories.md`（§3～§5：H-4、H-3）與 `docs/spec/SPEC-001-plan-schema.md` 4.8、5.2、5.3、6 |
| 受審 Subject | Worktree `ag66r1b`（detached HEAD `9d40811`）；BASE `fc4d5d9`；受審實作 commit **`fe940a4`**（14 個檔：8 個產品檔、4 個既有測試檔、2 個新測試檔）；`8dcf0b9` 僅新增 worklog `docs/governance/records/worklog/issue-66.md`（不為實作受審範圍，僅作比對與核實）。其餘 commit（SRC-6 correction `2d0fead`、DA records、run-record commits 等）不在本審範圍 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 212（重派；原事件 198 派工因 `tests/test_app_*.py` 啟動 Streamlit 卡住而終止，未採用任何部分輸出） |
| 高風險類別 | **H-4**（決策關卡的 fail-closed 語義：交叉核對不一致時不輸出候選、缺值不補成 LOW）、**H-3**（實驗與宣稱的誠信：固定文字、高降雨機率提醒不稱為官方警特報、第一階段凍結不變） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties
1. **Fresh conversation / execution context**：本審查以全新 agy 對話（`--new-project`）啟動，未繼承 Executor 對話歷史或隱藏草稿。
2. **Independent role & path**：本角色為 Bindings m8（run record 事件 30）下首選的 `primary_reviewer`（agy），僅依契約、原始碼、git diff 與親自執行的檢查獨立形成判斷，未將 Executor worklog 的結論視為證據。
3. **Isolated workspace**：在專用 git worktree（`ag66r1b`）中進行，只寫入本 audit record 單一檔案，未修改任何受控實作、測試、契約或紀錄檔；突變檢查與 `git archive` 比對均在 agy 專用 scratch 目錄內完成。
4. **Session binding evidence**：本派工（run record 事件 212）之 session binding 由派工者於本審查結束後依 Bindings §3.3 (3) 與 §3.6 核對並記錄於 run record；本審查者對此記為 **NOT VERIFIED**（pending dispatcher）。

### (b) Model diversity
- **Executor**：`claude-opus-5-5`／`high`（見 run record 事件 188、197；Executor 之最終 binding 核對屬派工者紀錄，不在本審範圍）。
- **Primary Independent Reviewer**：agy `Gemini 4 Neon (Medium)`（`gemini-4-neon-medium`）。
- 由於本次派工之 session binding 尚未由派工者於事後寫入 run record，本 record 記為 **no model diversity claim**（無 model diversity 主張）。

## 2. 審查範圍與變更清單核對

以 `git diff --stat fc4d5d9..fe940a4` 核對受審 commit `fe940a4` 共異動 **14 個檔**（`+1485 / -66`），全數位於 SPEC-WX §6.3 與 CL-WX-8 允許範圍內：

- **產品檔（8 個）**：
  - `src/moto_copilot/plan/schema.py`（+22/-2）：新增封閉的 `WEATHER_SEGMENT`（SPEC-001 4.8 的 10 個欄位），`CANDIDATE["properties"]["weather"]` 改為 `_list(WEATHER_SEGMENT)`（取代 SC-3 `maxItems: 0`）。
  - `src/moto_copilot/plan/tables.py`（+31/-3）：`REASON_CODES`（TB-2）於 `R3_FORECAST_UNAVAILABLE` 後、`R3_ETA_UNKNOWN` 前加入 `R3_AREA_UNMAPPED`（規則 3、UNKNOWN、`NO_SOURCE`，與 SPEC-001 5.2 位置一致）；`EVIDENCE_IDS`（TB-5）於 `EV-FORECAST` 後加入 `EV-AREA`；新增 `POP_CLASS_BANDS`、`POP_CLASSES`、`pop_class_of`（僅接受 0–100 的 `int`，拒絕 `None`／`bool`／`float`）；更新 `reason_code_entry` docstring。
  - `src/moto_copilot/plan/texts.py`（+25/-4）：`TX_REASON` 加入 6 個 `R3_*` 模板（與 DD-WX-13 逐字相同，`R3_ETA_UNKNOWN` 與 `R1_ETA_UNKNOWN` 共用模板）；新增 `TX_EV_AREA_COVERAGE`、`TX_EV_FORECAST_COVERAGE`、`TX_EV_FORECAST_HOURS_SEPARATOR`；更新 `TX_FORECAST_PERIOD_NOTE` 說明為「天氣表有降雨機率時使用」（本文不變）。
  - `src/moto_copilot/plan/validate.py`（+105/-7）：新增 V-17～V-20（`_weather_violations`、`_v17_v20`）、公開函式 `validate_weather_segments(weather, n_segments)`（不拋例外，失敗回傳固定 V-1／V-17），並於 `_v5` 追蹤 WeatherSegment 非 `null` 的 `evidence_id`。
  - `src/moto_copilot/planner/types.py`（+27/-5）：`Rule3Input` 新增兩個帶預設值的欄位 `weather: Callable[[Rule3Context], list[dict]] | None = None`、`area_evidence: dict | None = None`（原有雙引數建構方式不變；`weather` 須可呼叫，`area_evidence` 經 `_evidence(..., "EV-AREA", ...)` 檢查並深拷貝）；`check_tool_evidence` 於 Snapshot Mode 一併檢查 `rule3.area_evidence` 不得為 `live_api`。
  - `src/moto_copilot/planner/evaluate.py`（+56/-5）：`_rule3` 於 `rule3.weather` 非 `None` 時以同一個 `Rule3Context` 呼叫並經 `_checked_weather` 交叉核對（型別須為純 `list` 與純 `dict`、深拷貝、通過 `validate_weather_segments`、以新取的 `prepared.records()` 呼叫 `validator.judge_rule3` 核對每段 `in_rule3_range` 與 RuleResult `result`、以評估自身的 `eta_rows` 核對每段 `arrival_typ`／`arrival_safe` 字串相等），任一不符皆拋出固定訊息 `ValueError`，由 EV-8 攔截而不輸出該候選。
  - `src/moto_copilot/planner/run.py`（+9/-3）：`_plan` 將 `ctx.rule3.area_evidence` 接於 `ctx.rule3.evidence` 之後傳入 `assemble.evidence(..., injected=...)`；Snapshot Mode 檢查已於 UNDERSTAND 之前經 `_check_configuration` → `check_tool_evidence` 執行。
  - `src/moto_copilot/validator/results.py`（+1/-1）：僅移除 `make_rule_result` docstring 中的 `(including R3_AREA_UNMAPPED)` 一句。
- **新測試檔（2 個）**：`tests/test_plan_wx.py`（510 行，95 測試）、`tests/test_planner_wx.py`（656 行，63 測試）。
- **既有測試更新（4 個）**：`tests/test_plan_con1.py`、`tests/test_plan_con2.py`、`tests/test_planner_pln2.py`、`tests/test_validator_val1.py`。已逐行比對 `git diff fc4d5d9..fe940a4` 與 worklog §8.1，確認均屬於 §6.3 允許更新之三類或 CL-WX-8 核准之四處盤點型／E-7 延伸，無其他既有斷言被刪除或放寬，且 `WORDING_ALLOWED` 新增含「警特報」之句僅為 DD-WX-13 的否定句（`R3_ALERT_IN_RANGE`）。
- **禁止修改項目確認**：`FM-6` 16 檔、`src/moto_copilot/planner/llm/prompts.py`、`experiments/e2/prompts.py`、`planner/llm/budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py`、`validator/rule3.py`、`app/`、`contracts/`、`docs/spec/`、`DESIGN.md`、`README.md` 均位元不變。

## 3. 親自執行的檢查與結果

### 3.1 目標測試與 xfail／skip 檢查
未執行完整 pytest 套件與 `tests/test_app_*.py`（依派工限制：`tests/test_app_*.py` 會啟動 Streamlit 並導致 agy shell 卡住，見 Run 7 事件 212；改於前景執行目標測試並使用 `-p no:cacheprovider --basetemp=<agy scratch>`）。

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_tmp1 tests/test_plan_wx.py tests/test_planner_wx.py tests/test_plan_con1.py tests/test_plan_con2.py tests/test_planner_pln2.py tests/test_validator_val1.py` | **1611 passed in 17.99s**（exit 0） |
| 目標測試（`-q -rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_tmp2 tests/test_plan_wx.py tests/test_planner_wx.py tests/test_plan_con1.py tests/test_plan_con2.py tests/test_planner_pln2.py tests/test_validator_val1.py` | **1611 passed in 15.04s**（exit 0；0 skipped / 0 xfailed / 0 xpassed） |
| xfail／skip 標記掃描 | `Select-String -Path tests/test_plan_wx.py,tests/test_planner_wx.py,tests/test_plan_con1.py,tests/test_plan_con2.py,tests/test_planner_pln2.py,tests/test_validator_val1.py -Pattern 'xfail\|skip'` | **0 個標記**（僅命中 `test_planner_pln2.py:1669` docstring 說明句 `"it is never skipped"`） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **0** |

### 3.2 CL-WX-9 與 R-S9 產品提示與 Schema 雜湊核對
以 scratch 腳本 `check_rs9.py` 執行 `git -c core.autocrlf=false archive` 將 `fc4d5d9` 與 `fe940a4` 之 `src/` 分別匯出至兩個獨立目錄，在全新 `python -I`（`sys.path` 僅含該匯出 `src/` 與 `.venv/Lib/site-packages`）匯入 `moto_copilot.planner.llm.prompts` 並比對 SHA-256：

| 項目 | 比對結果 | SHA-256（`fc4d5d9` ＝ `fe940a4`） |
| --- | --- | --- |
| `UNDERSTAND_SYSTEM` | **IDENTICAL** | `6d37f33a1bacd25a6dc5a43ca63e1415989eb34cc612d1225c63e78153089753` |
| `REPLAN_SYSTEM` | **IDENTICAL** | `ff16e880e609e07c8987528dd31b3a3c2154431924fb4ad82f5e1530e943cda5` |
| `EXPLAIN_SYSTEM` | **IDENTICAL** | `627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3` |
| `UNDERSTAND_OUTPUT_SCHEMA`（canonical JSON） | **IDENTICAL** | `57d476123495a0a0e586ac4896685b04a8d0c694330c531141a85f2c389be250` |
| `REPLAN_OUTPUT_SCHEMA`（canonical JSON） | **IDENTICAL** | `3b353404257bc4a8b847f425f0019168f4840e16edc00b6daf91999b7a474bb1` |
| `EXPLAIN_OUTPUT_SCHEMA`（canonical JSON） | **IDENTICAL** | `74e6f058401ad18c15d7d137e181872824c610aa807b7830a241b2a3c1ec847d` |
| `UNDERSTAND_INPUT_SCHEMA` | 無差異（`[]`） | — |
| `REPLAN_INPUT_SCHEMA` | 僅 `fail_rules` 與 `unknown_rules` 之 `reason_code/enum` 新增 `R3_AREA_UNMAPPED` | 符合 CL-WX-9／R-S9 |
| `EXPLAIN_INPUT_SCHEMA` | 僅 `unknown_rules` 之 `reason_code/enum` 新增 `R3_AREA_UNMAPPED` | 符合 CL-WX-9／R-S9 |

同腳本亦核對下列檔案於 `fc4d5d9`、`fe940a4`、`9d40811` 三者間皆**位元相同**：
- `src/moto_copilot/planner/llm/prompts.py`：`de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`
- `experiments/e2/prompts.py`：`d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`
- `src/moto_copilot/validator/rule3.py`：`cb1b3482ac6be7befb7b7be6b1ac0b78da5776cfdd14c656b6d818ec58cb1bc9`
- `src/moto_copilot/planner/llm/budget.py`：`c147f4221f8fb2484322f738559937ddb055d93424c403bac6e77e6299200441`
- `src/moto_copilot/planner/llm/transport.py`：`923fbbe87b5eac64c5b5a4cc80b9b9fb2b99b30d7693da9b079b21741f99d99f`
- `experiments/e2/manifest.py`：`3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8`
- FM-6（`contracts.freeze_manifest.code_fingerprint`）：16 檔與 `FM-20261120-01.json` 完全吻合，`manifest_violations` 為 `[]`。

### 3.3 定向突變檢查（Reviewer 自寫，於 scratch 複本執行）
以 `git -c core.autocrlf=false archive 9d40811` 將追蹤檔匯出至 scratch 複本目錄（不修改 worktree），基線 `158 passed in 6.85s`；執行 **14 項定向突變**，**14/14 全部被測試攔截（KILLED）**：

| ID | 目標檔與突變內容 | 測試套件 | 結果 |
| --- | --- | --- | --- |
| M01 | `planner/evaluate.py`：跳過 `_checked_weather` 交叉核對直接回傳 `weather` | `test_planner_wx.py` | **KILLED**（rc=1） |
| M02 | `planner/evaluate.py`：跳過 `in_rule3_range` 比對 | `test_planner_wx.py` | **KILLED**（rc=1） |
| M03 | `planner/evaluate.py`：跳過 `rule3_result["result"]` 比對 | `test_planner_wx.py` | **KILLED**（rc=1） |
| M04 | `planner/evaluate.py`：跳過 `arrival_typ`／`arrival_safe` 比對 | `test_planner_wx.py` | **KILLED**（rc=1） |
| M05 | `plan/validate.py`：V-18 放過 `pop_pct` 與 `pop_class` 分級不符 | `test_plan_wx.py` | **KILLED**（rc=1） |
| M06 | `plan/validate.py`：V-18 放過 `pop_pct=None` 搭配非空 `pop_class` | `test_plan_wx.py` | **KILLED**（rc=1） |
| M07 | `plan/validate.py`：V-20 允許 `arrival_typ > arrival_safe` | `test_plan_wx.py` | **KILLED**（rc=1） |
| M08 | `plan/validate.py`：V-19 允許 `forecast_period_start == forecast_period_end` | `test_plan_wx.py` | **KILLED**（rc=1） |
| M09 | `planner/run.py`：自 `injected` 移除 `ctx.rule3.area_evidence`（不加入 `EV-AREA`） | `test_planner_wx.py` | **KILLED**（rc=1） |
| M10 | `planner/types.py`：Snapshot Mode `check_tool_evidence` 跳過 `area_evidence` | `test_planner_wx.py` | **KILLED**（rc=1） |
| M11 | `plan/tables.py`：將 `R3_AREA_UNMAPPED` 移至 `R3_ETA_UNKNOWN` 之後（錯位） | `test_plan_wx.py` | **KILLED**（rc=1） |
| M12 | `plan/texts.py`：將 `R3_ALERT_IN_RANGE` 改寫為「氣象署的官方警特報」 | `test_plan_wx.py` | **KILLED**（rc=1） |
| M13 | `plan/validate.py`：移除 V-5 對 `cand["weather"]` `evidence_id` 的追蹤 | `test_plan_wx.py` | **KILLED**（rc=1） |
| M14 | `plan/validate.py`：V-17 跳過 `validate_weather_segments` 的 `n_segments` 筆數核對 | `test_plan_wx.py` | **KILLED**（rc=1） |

## 4. AC(1)–(7) 與高風險類別（H-4、H-3）核對

| 項目 | 契約要求 | 證據（file:line／測試／突變） | 判定 |
| --- | --- | --- | --- |
| **AC(1)** | 範圍 (1) Schema 10 欄封閉；範圍 (2) 每一條檢查（V-17～V-20）各有合格與違反案例 | `plan/schema.py:245-272`、`plan/validate.py:772-836,905-919`；`tests/test_plan_wx.py:124-356`；M05–M08、M13、M14 均 KILLED | **PASS** |
| **AC(2)** | 既有合成 PlanResult（`weather = []`）全數仍通過 | `tests/test_plan_wx.py:360-372`、`tests/test_plan_con2.py`、`tests/test_planner_wx.py:246-249,579-585`（目標測試 1611 passed） | **PASS** |
| **AC(3)** | 有 `weather` 的 `Rule3Input` 使候選具逐段天氣；交叉核對之範圍、狀態、抵達時間不一致各有拒絕案例 | `planner/types.py:856-887`、`planner/evaluate.py:630-675`；`tests/test_planner_wx.py:252-543`；M01–M04 均 KILLED | **PASS** |
| **AC(4)** | `R3_AREA_UNMAPPED` 位於 TB-2 SPEC-001 5.2 位置，RuleResult 通過 Schema，指引為 `(3, NO_SOURCE)` 既有文字 | `plan/tables.py:101,135`、`validator/results.py:75`；`tests/test_plan_wx.py:376-416`、`tests/test_validator_val1.py:362,383-406`、`tests/test_planner_wx.py:405-415`；M11 KILLED | **PASS** |
| **AC(5)** | `app/` 測試全部通過、`render_weather` 不變 | `git diff fc4d5d9..fe940a4 -- app/` 為空（未修改）；`tests/test_app_*.py` 由本審查者記為 **NOT RUN**（派工禁止執行以免 Streamlit 導致 agy shell 卡住），以派工者完整測試套件為證據（run record 事件 204 `pt63` 於包含 `fe940a4` 之樹 `15220 passed`） | **NOT RUN（由派工者完整套件佐證）** |
| **AC(6)** | `validator/rule3.py` 不變、`validator` 不匯入 `planner` | `check_rs9.py` 確認 `validator/rule3.py` SHA-256 不變（`cb1b3482…bc9`）；`tests/test_planner_wx.py:620-642`（AST 與 `python -I` 驗證通過） | **PASS** |
| **AC(7)** | 無任何文字將高降雨機率提醒稱為官方警特報；`R3_ALERT_IN_RANGE` 明示其非警特報 | `plan/texts.py:312-317,341-348`（DD-WX-13 逐字）；`tests/test_plan_wx.py:433-492`、`tests/test_planner_wx.py:652-656`；M12 KILLED | **PASS** |
| **H-4** | 交叉核對不一致不輸出（絕非預設 PASS）；缺值不補成 LOW；Snapshot Mode 拒絕 `live_api` 之 `EV-AREA` | `planner/evaluate.py:648-674`（EV-8 失敗、`recommended=None`）、`plan/tables.py:189-198`、`plan/validate.py:788-794`、`planner/types.py:889-905`；M01–M06、M10 均 KILLED | **PASS** |
| **H-3** | DD-WX-13 固定文字逐字一致、高降雨機率提醒用語合規、第一階段凍結（提示／設定／FM-6）不變 | `plan/texts.py:97-100,296-348`、`check_rs9.py`（R-S9 3 system prompts + 3 output schemas 雜湊一致、雙 `prompts.py` 與 FM-6 位元不變）；M12 KILLED | **PASS** |

## 5. 對 Executor Concerns（C-3、C-5、C-6、C-7）之判定

- **C-3（V-5 擴充追蹤 `WeatherSegment.evidence_id`）**：**Within contract，接受。** SPEC-001 S6 要求每一個證據參照皆指向結果中的 Evidence；此檢查防止提供者填入 `EV-FORECAST` 而 `result["evidence"]` 缺漏該筆來源，符合 H-3 與 H-4 fail-closed 原則。
- **C-5（交給 WX-4 的介面條件）**：**Within contract（資訊交接）。** `weather(context)` 回傳純 `list[dict]`、抵達時間字串與 ETA 列一致、`in_rule3_range` 與規則 3 結果須符合 `judge_rule3`、`pop_pct=None` 時四個時段欄位為 `None`、以及 `TX_EV_FORECAST_COVERAGE` 的組裝方式，皆直接由 §6.3 (6)、DD-WX-4、DD-WX-6、DD-WX-13 推得，適合作為 WX-4 的前置介面約定。
- **C-6（Executor 未讀回 GitHub Issue #66，改依 SPEC-WX 原文實作）**：**可接受，無契約落差。** 本審查已核對派工 pack 所附 Issue #66 內文（SHA-256 `fb6b16f3…995`），其內容即為 SPEC-WX §6.0＋§6.3＋引用行。
- **C-7（`validate_plan_response` 的 V-17 核對同一結果內非空 `weather` 筆數一致，實際段數由 `validate_weather_segments` 與評估核對）**：**Within contract，接受。** PlanResult 本身不含路線段數 `n_segments`（SPEC-001 4.3、4.12），於 `validate_plan_response` 檢核同一結果候選筆數一致（單一路線，V-16）並由 `validate_weather_segments(weather, n_segments)` 與 `planner/evaluate.py` 核對精確段數，完整落實 §6.3 (2) 且維持 fail closed。

## 6. Findings

無 blocking finding，無 non-blocking finding。

## 7. NOT VERIFIED／NOT RUN 項目

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次派工（Run 7 事件 212）之 session binding 核對 | **NOT VERIFIED** | 依 Bindings §3.3 (3)，本派工之 binding 由派工者於本審查結束後查核並記入 run record | Orchestrator（dispatcher） |
| 完整 pytest 套件與 `tests/test_app_*.py`（含 AC(5)） | **NOT RUN**（by Reviewer） | 派工明確禁止執行完整套件與 `tests/test_app_*.py`（啟動 Streamlit 會使 agy shell 停住，見事件 212）；已由派工者於事件 204 `pt63`（涵蓋 `fe940a4`）跑完完整套件 `15220 passed` 佐證 | Orchestrator（dispatcher） |
| 真實界線檔、真實氣象署預報與私有騎乘資料的端到端行為 | **NOT VERIFIED** | WX-3 僅涵蓋 Schema 與評估接收，測試全採合成資料；無權存取 `data/`、`.env` 或網路 | acceptor（私有資料）／後續 WX-4、WX-5、W-RTE-TOWN-CONVERT |

Verdict: PASS
