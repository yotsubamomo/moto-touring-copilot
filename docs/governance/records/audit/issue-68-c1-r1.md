# Audit Record — Issue #68（SPEC-WX v1 WX-5，cycle 1 R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md`：§6.0、§6.5 範圍 (1)～(4) 與 AC(1)～(6)、§15 CL-WX-1～CL-WX-16，尤為 CL-WX-6、CL-WX-10、CL-WX-14、CL-WX-16）→ GitHub Issue #68（內文 UTF-8 SHA-256 `6ea5ec5fdd30e91f558069bdfaeec8c6c84efc46f52e34441016a8a44b2f8388`）；SPEC-E2（`derivation-spec-e2.md`：BK-3、BK-5、RN-6、DD-E2-5(3)、CL-E2-16、TI-E2-T7、TI-E2-R3）；Stage-1 凍結紀錄 `decision-20261128-spec-e2-phase-acceptance.md`（EF-6、R-S2 (b)、R-S9、R1-53-01、#50 C-6）；`derivation-e2-stage2-data.md` CL-S2-8／CL-S2-9（後續項目脈絡，非本 Ticket 範圍）；TI-67-2；高風險類別 `decision-20261117-high-risk-categories.md`（§3～§5：H-3、H-2、H-4） |
| Subject | detached HEAD `5287a917a0a67990a378d119554f489a33f3bab5`（專用 worktree `ag68r1`）；BASE `88286d5`；受審實作與測試 commit：`cb07ce9`（`experiments/e2/bank.py`、`experiments/e2/runner.py`、`experiments/e2/run_e2.py`、`experiments/e2/tools.py`、`tests/test_e2_bank.py`、`tests/test_e2_groups.py`、`tests/test_e2_runner.py`）。`c0d53f8` 僅新增 worklog `docs/governance/records/worklog/issue-68.md`；其餘 commits（`57b1b15`、`5243a08`、`5287a91` 為 DA 裁決與 run record）不在受審範圍 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 244 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項性質

1. **獨立對話與隔離工作目錄**：於全新的 agy 對話（以 `--new-project` 啟動）與專用 git worktree `ag68r1` 內執行，不共用 Executor 的對話歷史、記憶或工作目錄；本 worktree 不含 `data/` 與 `.env`。
2. **獨立取得與驗證證據**：直接讀取受審檔案、`git diff 88286d5..cb07ce9`、契約文件與測試原始碼，並自行於本 worktree 與 agy scratch 目錄執行 targeted pytest（含 `-rxX`）、R-S9 `git archive` 匯出比對、FM-6 與凍結檔案雜湊核對、`bank`/`oracle`/`tools` 匯入閉包檢查、私有資料閘門與 10 項獨立突變測試，不以 Executor worklog（`docs/governance/records/worklog/issue-68.md`）的敘述作為證據。
3. **無實作參與與角色符合 Bindings**：agy 為 Bindings m8（Run 7 事件 30）之首選 `primary_reviewer`；本 Reviewer 未參與 #68 實作或任何追蹤檔案修改（除寫出本 audit record 外）。
4. **Session binding 證據**：依 Bindings §3.3 (3) 與派工說明，本次派工（Run 7 事件 244）之 session binding 由派工者於本審查回傳後核對並記錄於 run record；本 Reviewer 記為 **NOT VERIFIED（待派工者核對並記入 run record）**。

### (b) Model Diversity

- **Executor 實際 model**：依 Run 7 事件 241、243 記載為 `claude-opus-5-5`（`high`）（其 binding 核對屬派工者，不在本審範圍）。
- **Primary Independent Reviewer 實際 model**：agy `Gemini 4 Neon (Medium)`（實際 binding 證據待派工者於 run record 核對）。
- **判定**：**no model diversity claim**（因雙方 binding 證據尚未由本 Reviewer 核對；不影響上述 context independence 之成立）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| 受審 commit、檔案範圍與換行 | `git log --oneline -n 10`、`git show --stat cb07ce9`、`git diff --stat 88286d5..cb07ce9`、`git ls-files --eol -- <7 files>`、計算 7 檔 `git show cb07ce9:<path>` SHA-256 | HEAD `5287a917a0a67990a378d119554f489a33f3bab5`。`cb07ce9` 僅變更 §6.5 列出的 7 個檔（+1224/-84），全部為 `i/lf w/lf`，7 檔 blob SHA-256 皆與 worklog §11.1 一致；commit message 符合英文 `[Modify] – ...` 規範且無任何工具／AI 標記 |
| 凍結檔案與不得修改清單（§6.0、R-S1、R-S3、AC(1)/(5)） | `git diff --quiet 88286d5 cb07ce9 -- experiments/e2/prompts.py src/ experiments/e2/manifest.py experiments/e2/oracle.py experiments/e2/groups.py experiments/e2/freeze_e2.py experiments/freeze/ experiments/e1_lite/ANALYSIS_PLAN.md docs/requirement/ docs/spec/ DESIGN.md README.md`；Python 呼叫 `contracts.freeze_manifest` 與 AST 比對保護測試 | `frozen_diff_exit=0`；`FM-6 violations: []`、`FM-6 match: True count: 16`。規則 T SHA-256：`experiments/e2/prompts.py` `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`、`src/moto_copilot/planner/llm/prompts.py` `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`、`experiments/e2/manifest.py` `3b652f261dd0b4331ae2fb1e8bd83f8dbf0631417932f365da591e207aec58d8`，全部與 Stage-1 凍結紀錄 §4.4／§4.5 相同。`tests/test_e2_runner.py` 中 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 原文與 `88286d5` **完全相同（`True`）** |
| **R-S9 送給模型的內容比對（自行執行）** | 以 `git -c core.autocrlf=false archive` 匯出 `88286d5` 與 `cb07ce9` 之 `src` 與 `experiments/e2` 至 agy scratch 兩獨立資料夾，各以獨立 `python -I`（`sys.path` 僅含該匯出 `src`、`experiments/e2` 與 `.venv/Lib/site-packages`）匯入並比對 SHA-256（`check_rs9_and_closures.py`） | **全部相同，僅新增 T7 `get_weather`**：`UNDERSTAND_SYSTEM` (`6d37f33a…753`)、`REPLAN_SYSTEM` (`ff16e880…da5`)、`EXPLAIN_SYSTEM` (`627c32d0…bc3`)、`UNDERSTAND_OUTPUT_SCHEMA` (`57d47612…250`)、`REPLAN_OUTPUT_SCHEMA` (`3b353404…bb1`)、`EXPLAIN_OUTPUT_SCHEMA` (`74e6f058…47d`)、`A1_SYSTEM` (`13d44ef6…56c`)、`A2_SYSTEM` (`e87a87e4…4f1`)、`TI` (`4f89e64d…92c`)、`SYSTEM_SEPARATOR` (`047cc98a…53fd`)、`compose_system(A1)` (`e1892744…3db`)、`compose_system(A2)` (`28691da9…a2e`)，以及 T1–T6 定義（`get_route_catalog` `b05f64c8…5f62`、`compute_eta` `c35844f9…bfa3`、`get_civil_dusk` `48d1e326…d025`、`get_fuel_stations` `63145874…5715`、`compute_fuel` `da22cfc0…bee0`、`get_road_events` `e52f0265…58c5`）均 `match=True`。`TOOL_NAMES` 僅於末尾新增 `get_weather`（`0ad03c55…4b20`），`RESERVED_TOOLS` 由 `['T7', 'T8']` 變為 `['T8']`。匯入 `planner.llm.prompts` 後未載入 `planner.weather` 或 `planner.rule3_provider` |
| 匯入閉包核對（`python -I`） | 同上 `cb07ce9` 匯出分別匯入 `bank`、`oracle`、`tools` | `bank` 與 `oracle` 之 `moto_copilot` 模組皆僅含 `contracts`（`contracts`、`freeze_manifest`、`schemas`、`validate`），不含 `routes.towns`、`sources.forecast`、`planner`；`tools` 含 `planner.weather` 及其允許閉包（CL-WX-6 (4)），對 13 項禁止清單（`validator`、`planner.llm`、`planner.evaluate/replan/assemble/run`、`sources.cwa`、`routing.http_transport`、`anthropic`、`http.client`、`urllib.request`、`socket`、`ssl`）命中數均為 **0** |
| Targeted pytest（前景、`-p no:cacheprovider --basetemp=<scratch>`） | `python -m pytest -q -p no:cacheprovider --basetemp=.../scratch/pt1 tests/test_e2_bank.py tests/test_e2_runner.py tests/test_e2_groups.py tests/test_e2_oracle.py` | **`1309 passed in 138.76s (0:02:18)`**，exit 0（使用 scratch `--basetemp` 與 `-p no:cacheprovider` 避開 agy sandbox 之 `.venv/tmp` PermissionError） |
| Targeted pytest（`-rxX`） | 同上四檔加 `-rxX`，`--basetemp=.../scratch/pt2` | **`1309 passed in 129.19s (0:02:09)`**，exit 0；0 skipped、0 xfailed、0 xpassed |
| xfail／skip 標記掃描 | Python 正則掃描上列四測試檔之 `xfail\|skipif\|pytest\.skip\|pytest\.mark\.skip` | 四檔皆 `[]`（0 筆） |
| 既有測試刪除行審查 | Python 列出 `88286d5..cb07ce9` 三測試檔全部刪除行 | `test_e2_bank.py` 5 行、`test_e2_groups.py` 11 行、`test_e2_runner.py` 13 行，全為 v1 保留狀態（`weather is not null`、T1–T6、`RULE3_PROVIDER is None`）及合成資料檔拆分（BK-3），無放寬或靜默刪除斷言 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **0** |
| 獨立突變測試（10 項，於 agy scratch 複本執行，未改動 worktree） | `run_mutations.py` 以 `git -c core.autocrlf=false archive cb07ce9` 匯出至 scratch，逐項先驗未突變 `BASE=PASS` 再套用突變執行 `pytest -x -q` | **10 項全數 `KILLED (rc=1)`**：`M1`（T7 輸出回傳 `town_code`）、`M2`（`bank.py` 略過 BK-3 `weather_origin` 核對）、`M3`（`bank.py` 接受 `county` 快照）、`M4`（`tools.py` `weather_inputs` 接受 `county` 快照）、`M5`（`runner.py` `run` 略過 transport 前之 `check_weather`）、`M6`（`oracle.py` 匯入 `planner.weather`）、`M7`（修改 T2 `compute_eta` 工具定義）、`M8`（T7 將缺漏降雨機率預設為 `0`/`LOW`）、`M9`（`run_e2.py` 設 `RULE3_PROVIDER = None`）、`M10`（`Toolbox` 略過 `SegmentTowns` `matches` 核對） |

> 說明：本 Reviewer 未自行執行完整 pytest suite 及 `tests/test_app_*.py`（因 agy shell 執行完整 suite 會停滯，且 `test_app_*.py` 啟動 Streamlit 會造成停滯；見 Run 6 事件 35、Run 7 事件 23 與 212）。完整 suite 結果由派工者另行於 run record 提供。

## 3. 契約與 AC 逐項核對

| 項目 | 實作／測試證據（file:line） | 核對結果 |
| --- | --- | --- |
| §6.5 AC(1) 兩 `prompts.py` 位元不變；E2-6 AC(11) 仍成立 | `git diff --quiet` exit 0；R-S9 12 項提示／Schema 與 T1–T6 雜湊全部相同；`tests/test_e2_runner.py:2169`（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 未改）；`tests/test_e2_groups.py:635`（`test_ac3_the_tool_definitions_are_exactly_t1_to_t7`）與既有一組 `test_ac11_*` 迭代 `TOOL_NAMES`（含 `get_weather`）均通過；突變 `M7` KILLED | 符合 |
| §6.5 AC(2) 合成凍結資料 freeze→verify→run→oracle→report；A3 用產品提供者；A2 T7 等於 `segment_weather` | `experiments/e2/run_e2.py:56`（`RULE3_PROVIDER = runner.product_rule3_input`）；`experiments/e2/runner.py:795-806, 940-956`；`experiments/e2/tools.py:517-534`；`tests/test_e2_runner.py:2225-2288, 2297-2320`（12 題端到端，驗證 `build_rule3_input` 呼叫 24 次、T7 輸出逐段等於 `segment_weather`、A3 規則 3 符合標準答案含 Q09 `R3_ALERT_IN_RANGE` 與 Q10 `R3_FORECAST_UNAVAILABLE`、A2/A3 同 ETA 值相同）；`tests/test_e2_groups.py:1365-1400, 1508-1524`；突變 `M9` KILLED | 符合 |
| §6.5 AC(3) `weather` 缺、`level != township`、`segment_towns` 與路線目錄不符時 `run` 停止（RN-6、CL-WX-16） | `experiments/e2/runner.py:809-834, 917-925`（`check_weather` 於 `load_routes` 與任何 transport 呼叫前執行；缺 `weather` → `RunnerRefused("no_weather")`；不可用／`county`／路線不符／來源不符／產品拒絕 → `RunnerRefused("weather")`；`real` 清單僅接受 `product_rule3_input`）；`tests/test_e2_runner.py:2342-2439`；突變 `M3`/`M4`/`M5`/`M10` KILLED | 符合 |
| §6.5 AC(4) Oracle 匯入閉包不變；讀 `rule3_table` 不讀 `weather` | `experiments/e2/oracle.py:51-59`（僅標準函式庫與 `bank`），全文未讀取 `"weather"` 鍵（`oracle.py:932` 僅為題目欄位 `weather_origin`）；`python -I` 核對 `oracle` 與 `bank` 僅載入 `moto_copilot.contracts`；`tests/test_e2_runner.py:2440-2469`；突變 `M6` KILLED | 符合 |
| §6.5 AC(5) `manifest.py` 不變；凍結資料檔以 `data_bundles` 與規則 B 記錄 | `git diff --quiet` exit 0；`experiments/e2/manifest.py` 規則 T SHA-256 `3b652f26…58d8` 等於 Stage-1 凍結紀錄；`tests/test_e2_runner.py:2470-2481` | 符合 |
| §6.5 AC(6) 沒有 API 呼叫 | `tests/test_e2_runner.py:2488`（`test_wx5_ac6_the_runner_and_the_command_line_load_no_anthropic_or_http_client`）；三測試檔 socket／`anthropic` autouse 守衛；本審查未建立任何 client 或連線 | 符合 |
| 範圍 (1) `bank.py` 結構核對與 BK-3（標準函式庫，不匯入 `routes.towns`/`sources.forecast`/`planner`） | `experiments/e2/bank.py:63-79`（匯入不變）、`136-142`（常數）、`1041-1097`（`_weather_violations`：null 合法、鍵／型別／`format`/`level`/`sources`/`locations`/`SegmentTowns`/`EV-FORECAST`/`EV-AREA`、`area_evidence.source_type == "snapshot"` CL-WX-10、`origin` 與 `EV-FORECAST` 一致 NFR5）、`1226-1228`（`_data_violations` BK-3 `weather.origin == q["weather_origin"]`）；`tests/test_e2_bank.py:514-615`；突變 `M2`/`M3` KILLED | 符合 |
| 範圍 (2) `runner.py` A3 提供者與 `frozen_rebuild` 進 `__all__`（R1-53-01） | `experiments/e2/runner.py:157-158`（`__all__` 含 `check_weather`、`frozen_rebuild`、`product_rule3_input`）、`795-806`（`product_rule3_input` 呼叫 `build_rule3_input`）；`tests/test_e2_runner.py:2483` | 符合 |
| 範圍 (3) `run_e2.py` `RULE3_PROVIDER` 與 RN-6 | `experiments/e2/run_e2.py:56`；`experiments/e2/runner.py:917-925`；`tests/test_e2_runner.py:1456, 2342-2439` | 符合 |
| 範圍 (4) `tools.py` T7、`TOOL_NAMES`、`RESERVED_TOOLS`、CL-WX-6 (4)、H-2 | `experiments/e2/tools.py:89-94, 110-122, 193-198, 243-290, 305-320, 517-534`（輸入同 T2、同 ETA、輸出 7 欄位、時段起點捨去終點進位、`outgoing_problem` 由 `groups.py:223` 持續把關）；`tests/test_e2_groups.py:1365-1555`；突變 `M1`/`M4`/`M7`/`M8`/`M10` KILLED | 符合 |
| TI-67-2 `forecast_evidence` 以 `make_forecast_evidence` 建立 | `tests/test_e2_bank.py:477, 490`、`tests/test_e2_groups.py:44, 160`、`tests/test_e2_runner.py:62, 338` 均呼叫 `make_forecast_evidence` 建立 `EV-FORECAST` | 符合 |

## 4. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-3（E2 的公平與誠信、用語）**：核對通過。三組讀取同一份凍結資料檔（A2 與 A3 共用 `tools.weather_inputs(bundle)`）；兩份 `prompts.py`、設定檔與 `manifest.py` 不變，R-S9 比對全部系統提示、輸出 Schema、A1/A2 文字與 T1–T6 工具定義皆相同，僅於 API `tools` 參數新增 T7；`real` 清單僅允許 `product_rule3_input`；模擬預報須配對模擬 `EV-FORECAST`（NFR5）；合成資料報告標記 `SYNTHETIC — not an E2 result`，無任何合成輸出被寫為 E2 結果；無任何文字將降雨機率 ≥70% 稱為官方警特報（`tools.py:46-47` 明確採否定表述，T7 工具說明未寫「警特報」）。
- **H-2（送給模型的內容與私有資料）**：核對通過。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0；T7 輸出僅含 7 個每段欄位與 `eta_status`/`departure_at`/`breaks`，不含鄉鎮／縣市代號或名稱、座標或檔名（`groups.py:223` 對所有工具輸出執行 `outgoing_problem`，`tests/test_e2_groups.py:698, 1448-1458` 驗證，突變 `M1` KILLED）；`WeatherInputs.__repr__` 僅輸出 `origin` 與段數；`weather_inputs` 與 `_weather_violations` 錯誤訊息均為固定文字且不連鎖例外；端點僅用於 `routes.towns.matches`（CL-WX-7）；測試座標均為 0°N/0°E 附近之合成值。
- **H-4（決策關卡的 fail-closed 語義）**：核對通過。缺 `weather`、非 `township`（`county`）快照、`SegmentTowns` 與路線目錄不符、`weather_origin` 不符（BK-3）、非 `snapshot` 之 `EV-AREA`（CL-WX-10）或產品讀取失敗，均於任何 transport 呼叫之前停止並拋出固定訊息之 `RunnerRefused`（突變 `M2`–`M5`、`M10` KILLED）；T7 於資料缺漏、超出涵蓋或 ETA 未知時均回傳 `null` 與明確 `null_reason`，不預設 `0`／`LOW`（突變 `M8` KILLED）；A3 規則 3 完全交由產品 `build_rule3_input` 計算。

## 5. 對 Executor Concerns（C-4、C-5、C-6）之判斷

（註：C-1、C-2、C-3 已於本審查前由 Design Authority 裁決為 `CL-WX-16`、`CL-S2-8`、`CL-S2-9`，見 Run 7 事件 244。）

| Concern | 判斷 |
| --- | --- |
| C-4（派工曾將 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 寫在 `test_e2_groups.py`，實際位於 `tests/test_e2_runner.py`） | **已核對相符，無缺陷**。該測試確實位於 `tests/test_e2_runner.py:2169`，AST 原文與 `88286d5` 完全相同。 |
| C-5（T7 輸出除每段 7 欄位外，頂層另含 `eta_status`、`departure_at`、`breaks`） | **在契約內（within contract）**。SPEC-WX §6.5 (4) 規範的是「每段的」7 個欄位；頂層 `eta_status`、`departure_at`、`breaks` 與 T2／T5 寫法一致，不含任何私有資料或驗證器判定（未輸出 `in_rule3_range`），不構成缺陷。 |
| C-6（`pop_class` 原樣輸出產品枚舉 `HIGH_ALERT`，T7 說明列出名稱但不寫門檻與「警特報」） | **在契約內（within contract）**。符合 SPEC-WX §6.5 (4) 與 H-3 用語規則，未宣稱官方警特報，不構成缺陷。 |

## 6. Findings

### `R1-68-01`（Low / non-blocking）

- **位置與證據**：`experiments/e2/runner.py:130`：`import tools  # experiments/e2/tools.py (E2-6): T1 to T6 and the TL inputs`。
- **說明**：WX-5 已於 `tools.py` 加入 T7 `get_weather`，此處匯入行之行內註解仍寫 `T1 to T6`，未同步為 `T1 to T7`。純註解文字，不影響任何程式行為、測試或契約條款。
- **依據**：SPEC-WX §6.5 範圍 (4)（僅為文件／註解一致性提醒）。
- **建議修正**：可選；日後因其他授權變更修改 `runner.py` 時順帶更新為 `T1 to T7`。
- **Disposition 與 Owner**：Accept-as-is（`runner.py` 屬 EF-6，不為註解單獨修改）；Owner：Orchestrator／Executor（未來經授權維護時）。

**Blocking findings 數量：0。**

## 7. NOT VERIFIED / NOT RUN

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次派工（Run 7 事件 244）之 session binding | NOT VERIFIED | 依 Bindings §3.3 (3)，由派工者於本審查回傳後核對並記入 run record | Orchestrator（dispatcher） |
| 完整 pytest suite（含 `tests/test_app_*.py`） | NOT RUN | agy shell 執行完整 suite 會停滯，且 `test_app_*.py` 啟動 Streamlit 會造成停滯（Run 6 事件 35；Run 7 事件 23、212）；由派工者另行於 run record 提供 | Orchestrator（dispatcher） |
| 真實題庫、真實預報快照與真實 API 之 E2 執行 | NOT VERIFIED | 本 Ticket 限使用合成資料、禁止網路與 API 呼叫；屬 W-E2-DATA／W-E2-BANK／W-E2-FREEZE／W-E2-RUN | Design Authority／acceptor（RB-4、OC-1 §4.2） |
| 私有騎乘資料（`data/`、GPX、保留行程）之端到端行為 | NOT VERIFIED | 本 worktree 不含 `data/`，未獲 RB-7 授權存取 | acceptor（RB-7） |

Verdict: PASS
