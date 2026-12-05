# Audit Record — Issue #67（SPEC-WX v1 WX-4，cycle 1 R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md`：§6.0、§6.4、§5 DD-WX-4～DD-WX-9、DD-WX-13、§15 CL-WX-1～CL-WX-15，尤為 CL-WX-5、CL-WX-6、CL-WX-7、CL-WX-10、CL-WX-14、CL-WX-15）→ GitHub Issue #67（內文 UTF-8 SHA-256 `bfb90785f330b3e8c5e642b3742a54135af166e03a68e7faf3259fd9c320b123`）；tracked items TI-66-1、TI-70-3（CL-SRC-25 (3) / CL-SRC-29 (3)）；Stage-1 凍結紀錄 `decision-20261128-spec-e2-phase-acceptance.md`（EF-6、R-S2 (b)、R-S9）；高風險類別 `decision-20261117-high-risk-categories.md`（§3～§5：H-2、H-3、H-4） |
| Subject | detached HEAD `568ce4b25cc0b1a957c1a31cd27b9d141873f777`（專用 worktree `ag67r1`）；BASE `8242198`；受審實作與測試 commits：`4a70acd`（新增 `src/moto_copilot/planner/weather.py`、`src/moto_copilot/planner/rule3_provider.py`、`tests/test_planner_weather.py`、`tests/test_planner_rule3_provider.py`）與 `ad040dc`（R1 前依 DA 裁決 CL-WX-14 所做之 targeted correction：`src/moto_copilot/planner/types.py`、`src/moto_copilot/planner/evaluate.py`、`src/moto_copilot/planner/rule3_provider.py`、`tests/test_planner_rule3_provider.py`）。`01a4649` 與 `18efecb` 僅為 worklog `docs/governance/records/worklog/issue-67.md`。其餘 commits 不在受審範圍 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（`ad040dc` 為 R1 前依 CL-WX-14 所做之 targeted correction，屬同一個 cycle 1；**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 237 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項性質

1. **獨立對話與隔離工作目錄**：於全新的 agy 對話（以 `--new-project` 啟動）與專用 git worktree `ag67r1` 內執行，不共用 Executor 的對話歷史、記憶或工作目錄；本 worktree 不含 `data/` 與 `.env`。
2. **獨立取得與驗證證據**：直接讀取受審檔案、`git diff 8242198..ad040dc`、契約文件與測試原始碼，並自行於本 worktree 與 agy scratch 目錄執行 targeted pytest、R-S9 匯出比對、FM-6 與提示雜湊核對、私有資料閘門及 10 項獨立突變測試，不以 Executor worklog（`docs/governance/records/worklog/issue-67.md`）的敘述作為證據。
3. **無實作參與與角色符合 Bindings**：agy 為 Bindings m8（Run 7 事件 30）之首選 `primary_reviewer`；本 Reviewer 未參與 #67 實作、correction 或任何檔案修改（除本 audit record 外）。
4. **Session binding 證據**：依 Bindings §3.3 (3) 與派工說明，本次派工（Run 7 事件 237）之 session binding 由派工者於本審查回傳後核對並記錄於 run record；本 Reviewer 記為 **NOT VERIFIED（待派工者核對並記入 run record）**。

### (b) Model Diversity

- **Executor 實際 model**：依 Run 7 事件 216、225、228、237 記載為 `claude-opus-5-5`（`high`）（其 binding 核對屬派工者，不在本審範圍）。
- **Primary Independent Reviewer 實際 model**：agy `Gemini 4 Neon (Medium)`（派工指定 `gemini-4-neon-medium`，實際 binding 證據待派工者於 run record 核對）。
- **判定**：**no model diversity claim**（因雙方 binding 證據尚未由本 Reviewer 核對；不影響上述 context independence 之成立）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| 受審 commits 與檔案範圍 | `git rev-parse HEAD`、`git log --oneline 8242198..HEAD`、`git show --stat 4a70acd`、`git show --stat ad040dc` | HEAD `568ce4b25cc0b1a957c1a31cd27b9d141873f777`。`4a70acd` 僅新增 §6.4 四檔；`ad040dc` 僅改動 `planner/types.py`（+15/-1）、`planner/evaluate.py`（+6/-4）、`planner/rule3_provider.py`（+11/-15）、`tests/test_planner_rule3_provider.py`（+96/-6）。6 個受審檔案於對應 commit 之 LF blob SHA-256 均與 worklog §11、§13.2 一致 |
| 擴充檔案隔離核對（CL-WX-14） | `git diff 8242198..ad040dc -- src/moto_copilot/planner/types.py src/moto_copilot/planner/evaluate.py` | 確認 `types.py` 僅於 `Rule3Context` 末尾新增 `eta_unknown_detail: str \| None = None` 與 `__post_init__` 三項驗證及 docstring（K-1）；`evaluate.py` 僅於 `_rule3` 增加 `eta_unknown_detail` 參數並於 `_candidate` 傳入 `detail`（K-2），無任何其他變更 |
| 凍結檔案與不得修改清單（§6.0、R-S1、R-S3） | `git diff --quiet 8242198 ad040dc -- experiments/e2/prompts.py src/moto_copilot/planner/llm/ src/moto_copilot/validator/ src/moto_copilot/contracts/ experiments/e2/manifest.py experiments/freeze/ experiments/e1_lite/ANALYSIS_PLAN.md`；Python 呼叫 `contracts.freeze_manifest.code_fingerprint` 與 `manifest_violations` | `frozen_diff_exit=0`；`manifest_violations: []`；FM-6 16 個檔與 `FM-20261120-01.json` 完全相符（`True`）。`experiments/e2/prompts.py` 規則 T SHA-256 `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`、`src/moto_copilot/planner/llm/prompts.py` `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`，與 Stage-1 凍結紀錄 §4.4 完全相同 |
| **R-S9 產品提示與輸出 Schema 核對** | 以 `git -c core.autocrlf=false archive` 匯出 `8242198` 與 `ad040dc`（僅 `src`）至 agy scratch 目錄兩個獨立資料夾，各以獨立 `python -I`（`sys.path` 僅含該匯出 `src` 與 `.venv/Lib/site-packages`）匯入 `moto_copilot.planner.llm.prompts` 與 `moto_copilot.planner.types` | 6 項 SHA-256 **完全相同**：`UNDERSTAND_SYSTEM` `6d37f33a1bacd25a6dc5a43ca63e1415989eb34cc612d1225c63e78153089753`、`REPLAN_SYSTEM` `ff16e880e609e07c8987528dd31b3a3c2154431924fb4ad82f5e1530e943cda5`、`EXPLAIN_SYSTEM` `627c32d0d14912daf8c3b23a8882710e6f17d2ccb63f505476c3497231a02bc3`、`UNDERSTAND_OUTPUT_SCHEMA` `57d476123495a0a0e586ac4896685b04a8d0c694330c531141a85f2c389be250`、`REPLAN_OUTPUT_SCHEMA` `3b353404257bc4a8b847f425f0019168f4840e16edc00b6daf91999b7a474bb1`、`EXPLAIN_OUTPUT_SCHEMA` `74e6f058401ad18c15d7d137e181872824c610aa807b7830a241b2a3c1ec847d`。確認 `8242198` 無 `eta_unknown_detail`、`ad040dc` 有 `eta_unknown_detail`，兩者均未載入 `planner.weather` 或 `planner.rule3_provider` |
| Targeted pytest（前景、`-p no:cacheprovider --basetemp=<scratch>`） | `python -m pytest -q -p no:cacheprovider --basetemp=.../scratch/pt1 tests/test_planner_weather.py tests/test_planner_rule3_provider.py tests/test_planner_wx.py tests/test_plan_wx.py` | **`363 passed in 17.93s`**，exit 0（使用 scratch `--basetemp` 與 `-p no:cacheprovider` 以避開 agy sandbox 之 `.venv/tmp` PermissionError） |
| Targeted pytest（`-rxX`） | 同上四檔加 `-rxX`，`--basetemp=.../scratch/pt2` | **`363 passed in 15.38s`**，exit 0；0 skipped、0 xfailed、0 xpassed |
| xfail／skip 標記掃描 | Python 正則掃描上列四測試檔之 `xfail\|skipif\|pytest\.skip\|pytest\.mark\.skip` | 四檔皆 `[]`（0 筆） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **0** |
| 獨立突變測試（10 項，於 agy scratch 複本執行，未改動 worktree） | `run_mutations.py` 以 `git archive HEAD` 匯出至 scratch 目錄，先驗證未突變 `BASE`，再逐一套用 `M1`～`M10` 並執行 `pytest -x -q` | `BASE: exit=0 (205 passed in 7.96s)`。**10 項突變全數 `KILLED (exit=1)`**：`M1`（`evaluate.py` 漏傳 `detail`）、`M2`（`rule3_provider.py` 接受 `None` detail 並改寫文字）、`M3`（`types.py` 於 ETA `ok` 時接受非 `None` detail）、`M4`（`weather.py` 接受 `county` 快照）、`M5`（`rule3_provider.py` 顛倒 `OUT_OF_COVERAGE` 與 `FORECAST_UNAVAILABLE` 順序）、`M6`（`weather.py` 取消 FAIL 優先使 `partially_unmapped` 蓋過 `HIGH_ALERT`）、`M7`（`_Provider.__repr__` 外洩 `route_id`）、`M8`（`rule3_provider.py` 接受 `live_api` 之 `area_evidence`）、`M9`（`weather.py` 以資料集長度而非採用時段最大長度算 `forecast_resolution_h`）、`M10`（`dusk_for_route` 取最晚而非最早暮光終） |

> 說明：本 Reviewer 未自行執行完整 pytest suite 及 `tests/test_app_*.py`（因 agy shell 執行完整 suite 會停滯，且 `test_app_*.py` 啟動 Streamlit 會造成停滯；見 Run 6 事件 35、Run 7 事件 23 與 212）。完整 suite 結果由派工者另行於 run record 提供。

## 3. 契約與 AC 逐項核對

| 項目 | 實作／測試證據（file:line） | 核對結果 |
| --- | --- | --- |
| §6.4 AC(1) DD-WX-5 全部分支 | `src/moto_copilot/planner/weather.py:239-259`（依序 (1) `ETA_UNKNOWN`、(2) `fully_unmapped`→`AREA_UNMAPPED`、(3) `pop_for`、(4) `pop_max >= HIGH_POP_PCT` FAIL 優先、(5) `result.status != "OK"`、(6) `partially_unmapped`→`AREA_UNMAPPED`、(7) `pop_class_of`）；`tests/test_planner_weather.py:153-255`；`tests/test_planner_rule3_provider.py:129-154` | 符合（`pop_for` 於 `sources/forecast.py:621-622` 亦在 `highest >= HIGH_POP_PCT` 時回傳 `OK`，故部分鄉鎮缺漏或跨涵蓋終點但已有 ≥70 時皆維持 FAIL 優先） |
| §6.4 AC(2) 規則 3 範圍與來回 `k` | `src/moto_copilot/planner/rule3_provider.py:170-177`（`one_way` 傳 `None`；`round_trip` 取唯一 `kind == "turnaround"` 之 `int` `after_seg_count`，缺漏／重複／`bool`／越界皆以無 chained exception 之 `ValueError` 拒絕）；`tests/test_planner_rule3_provider.py:167-211` | 符合 |
| §6.4 AC(3) UNKNOWN 固定順序 | `src/moto_copilot/planner/rule3_provider.py:90-91, 209-211`（`_UNKNOWN_CODES` 依 `ETA_UNKNOWN`、`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED` 取首個）；`tests/test_planner_rule3_provider.py:215-228`；突變 `M5` KILLED | 符合 |
| §6.4 AC(4) 拒絕 `county` 快照（DD-WX-9） | `weather.py:177-182`、`rule3_provider.py:97-102`；`test_planner_weather.py:317-322`、`test_planner_rule3_provider.py:337-345`；突變 `M4` KILLED | 符合 |
| §6.4 AC(5) `SegmentTowns` 路線不符拒絕（DD-WX-7） | `rule3_provider.py:194-195` 呼叫 `routes.towns.matches`；`test_planner_rule3_provider.py:350-373, 566-573` 覆蓋 `route_id`、段數、`cum_length_m`、`end_lat`、`end_lon` 及型別錯誤 | 符合 |
| §6.4 AC(6) 經 `evaluate_round` 端到端 | `test_planner_rule3_provider.py:543-597`（`evaluate_round` 單向／來回 × PASS／FAIL／UNKNOWN 均通過 `validate_weather_segments`、`validate_rule_result` 與 WX-3 交叉核對；`start_plan` 通過 `validate_plan_response`） | 符合 |
| §6.4 AC(7) `weather.py` 匯入閉包（CL-WX-6 (3)） | `weather.py:60-70` 僅 11 項匯入；`test_planner_weather.py:650-679` 以 AST 與 `python -I` 核對 12 項禁止清單與 `rule3_provider` 均不在閉包中，且無檔案／環境變數／print／log | 符合 |
| §6.4 AC(8) 輸出無座標、鄉鎮名稱或代號（DD-WX-8） | `weather.py:162-172`（10 欄位不含鄉鎮／座標）、`rule3_provider.py:233-234`（`repr` 僅段數）、固定錯誤訊息；`test_planner_weather.py:683-698`、`test_planner_rule3_provider.py:601-626`；突變 `M7` KILLED | 符合 |
| §6.4 AC(12) `area_evidence` 僅限 `snapshot`（CL-WX-10） | `rule3_provider.py:154-165`（核對 `evidence_id == "EV-AREA"`、`source_type == "snapshot"`、`version == segment_towns.areas_version`、`coverage == TX_EV_AREA_COVERAGE`）；`test_planner_rule3_provider.py:450-486`；突變 `M8` KILLED | 符合 |
| CL-WX-5 `dusk_county_names`、`dusk_for_route`（AC(9)–(11)） | `weather.py:269-318`（最後段 `end_lat`/`end_lon` 經 `locate` 取 `county_name` 去重排序；空→`no_source()`；多縣市全有值取最早、任一無值時 `SOURCE_ERROR` 優先於 `NO_SOURCE`）；`test_planner_weather.py:476-635`；突變 `M10` KILLED | 符合 |
| TI-66-1 純 dict、抵達時間原樣、同一內部計算 | `weather.py:162-172, 209, 257`（原樣保留 ETA 字串，僅解析為查詢用 aware datetime）；`rule3_provider.py:189-231`（`evaluate` 與 `weather` 共用 `_compute`，回傳新 `list[dict]`）；`test_planner_weather.py:288-312`、`test_planner_rule3_provider.py:490-504` | 符合 |
| TI-70-3 `forecast_resolution_h`（CL-SRC-25 (3)） | `weather.py:258`（`max(p.hours for p in periods)`）；`test_planner_weather.py:259-276`；突變 `M9` KILLED | 符合 |
| CL-WX-14 K-1～K-4 | `types.py:844, 857-864`（K-1：欄位在最後且預設 `None`，驗證 `str`/非空/無控制字元/`ok` 時須 `None`）；`evaluate.py:631-639, 728`（K-2：傳入已算 `detail`）；`rule3_provider.py:221-224`（K-3：`R3_ETA_UNKNOWN` 填入 `context.eta_unknown_detail`，`None` 時固定訊息 `ValueError`）；`test_planner_rule3_provider.py:233-333`（K-4）；突變 `M1`～`M3` KILLED | 符合 |
| CL-WX-15 (1) `EV-FORECAST` `coverage` | `rule3_provider.py:105-107, 126-138`（最早 `snapshot_at`、`{h}` 取 `ForecastSource.hours` 以「、」連接、`YYYY-MM-DD HH:MM` 當地時間）；`test_planner_rule3_provider.py:378-446` | 符合 |

## 4. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-4（決策關卡的 fail-closed 語義）**：核對通過。ETA 未知、無鄉鎮、鄉鎮不在預報中、空白值、超出涵蓋、部分對應失敗均回傳 `null` 與對應原因或規則 3 `UNKNOWN`／固定錯誤，絕不補值或預設 `LOW`/`PASS`；範圍內 `HIGH_ALERT` 優先於所有缺漏；UNKNOWN 原因依固定順序 `R3_ETA_UNKNOWN` → `R3_FORECAST_UNAVAILABLE` → `R3_OUT_OF_COVERAGE` → `R3_AREA_UNMAPPED`；`county` 快照、不符路線之 `SegmentTowns`、缺少 `eta_unknown_detail`、非 `snapshot` 之 `area_evidence` 皆明確拒絕；突變 `M1`～`M6`、`M8`～`M10` 全部被測試攔截。
- **H-3（實驗與宣稱的誠信）**：核對通過。規則 3 `reason` 皆取自 `plan.texts.TX_REASON`（DD-WX-13 固定文字，`R3_ALERT_IN_RANGE` 明示為本專題自訂分類、非氣象署警特報；`R3_ETA_UNKNOWN` 與規則 1/2 共用同一個 EV-7 細節）；`EV-FORECAST` 與 `EV-AREA` 之 `coverage` 使用 `TX_EV_FORECAST_COVERAGE`、`TX_EV_FORECAST_HOURS_SEPARATOR` 與 `TX_EV_AREA_COVERAGE`；`simulated` 正確標示 `simulated: True`；兩模組 docstring 通過 `test_plan_con1._wording_violations` 檢查（無違規用語）；FM-6 與兩個 `prompts.py` 及 R-S9 均未變動。
- **H-2（私有騎乘資料與位置，CL-WX-15 (2) 加入）**：核對通過。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0；測試座標與鄉鎮多邊形皆為 0°N/0°E 附近海域之可證明合成資料；`WeatherSegment`、`RuleResult`、`Evidence`、`PlanResult`、錯誤訊息與 `repr` 均不含座標、鄉鎮名稱或代號（`test_planner_weather.py:683-698`、`test_planner_rule3_provider.py:506-511, 601-626`，突變 `M7` KILLED）；模組無檔案讀寫、無 log／print、無網路呼叫。

## 5. 對 Executor Concerns（C-2、C-3、C-5、C-8、C-9、C-10）之判斷

| Concern | 判斷 |
| --- | --- |
| C-2（`forecast_evidence` 須恰等於 `make_forecast_evidence`） | **合理且符合契約**。防止呼叫者傳入與 `snapshot` 不一致之 `EV-FORECAST`（fail closed）；不構成缺陷。WX-5 接線時應直接使用 `make_forecast_evidence` 產生。 |
| C-3（`area_evidence` 額外核對 `version` 與 `coverage`） | **合理且符合契約**。對應 CL-WX-3（`version`＝快照 SHA-256）、CL-WX-10（`snapshot`）與 DD-WX-13（`TX_EV_AREA_COVERAGE`）；不構成缺陷。 |
| C-5（`segment_weather` 額外核對 `eta_header["route_id"]` 與 ETA 時間一致性） | **合理且符合 H-4**。確保 `segment_weather` 單獨被 WX-5 T7 呼叫時亦 fail closed；不構成缺陷。 |
| C-8（未連網讀取 GitHub Issue #67） | **符合派工限制**。派工包提供之 Issue #67 內文 SHA-256 `bfb90785…b123` 與 run record §4 一致，內容與 SPEC-WX §6.0、§6.4 相符；無影響。 |
| C-9（真實資料 NOT VERIFIED） | **誠實且正確**。列於下方第 7 節。 |
| C-10（subject 含 `4a70acd`＋`ad040dc`，BASE `8242198`） | **已核對相符**。`types.py` 與 `evaluate.py` 差異嚴格限於 CL-WX-14 K-1、K-2。 |

## 6. Findings

### `R1-67-01`（Low / non-blocking）

- **位置與證據**：`src/moto_copilot/planner/weather.py:134-136`（`SegmentWeather.__post_init__`）。
- **說明**：`SegmentWeather.__post_init__` 核對 `arrival_typ` 與 `arrival_safe` 同為 `None` 或同為 SC-1 字串，但未核對 `_instant(self.arrival_typ) <= _instant(self.arrival_safe)`（與 `plan/validate.py` V-20 之一致性）。不過實際產品路徑 `segment_weather` 已於 `_rows`（`weather.py:216-217`）拒絕 `eta_safe < eta_typ`，且 `validate_weather_segments` 亦會檢查輸出，故不構成產品行為或 H-4 風險。
- **依據**：SPEC-WX §6.4 範圍 (1)（未強制要求 `SegmentWeather.__post_init__` 重複檢查此項，屬 defense-in-depth 建議）。
- **建議修正**：可選；於 `SegmentWeather.__post_init__` 補上 `if _instant(self.arrival_safe) < _instant(self.arrival_typ): raise ValueError(...)`。
- **Disposition 與 Owner**：Accept-as-is（不需於本 Ticket 修正；若日後因其他授權變更修改 `weather.py` 可順帶補上）；Owner：Orchestrator / Executor（未來維護）。

**Blocking findings 數量：0。**

## 7. NOT VERIFIED / NOT RUN

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次派工（Run 7 事件 237）之 session binding | NOT VERIFIED | 依 Bindings §3.3 (3)，由派工者於本審查回傳後核對並記入 run record | Orchestrator（dispatcher） |
| 完整 pytest suite（含 `tests/test_app_*.py`） | NOT RUN | agy shell 執行完整 suite 會停滯，且 `test_app_*.py` 啟動 Streamlit 會造成停滯（Run 6 事件 35；Run 7 事件 23、212）；由派工者另行於 run record 提供 | Orchestrator（dispatcher） |
| 真實鄉鎮快照、真實氣象署預報／暮光終之端到端行為 | NOT VERIFIED | 本 Ticket 限使用合成資料、禁止網路；屬 W-E2-DATA、W-E2-WX、WX-5 | Executor / Design Authority |
| 私有騎乘資料（`data/`、GPX、保留行程）之端到端行為 | NOT VERIFIED | 本 worktree 不含 `data/`，未獲 RB-7 授權存取 | acceptor（RB-7） |

Verdict: PASS
