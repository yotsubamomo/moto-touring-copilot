# Audit Record — Issue #61（SRC-4）：預報快照與查詢（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md` §5.0、§11 CL-SRC-2／9／12、§12.1–§12.3 SRC-4 表、DD-SRC-5／6／10）→ GitHub Issue #61（body UTF-8 SHA-256 `23eec8c97bfd5d79d8723606ce4a02232f326ea5218c4b944369c9ddcb8fcae2`，與 run record §4 第 228 行一致）；另引用 SPEC-001 §4.8、§5.2、§7.13（`docs/spec/SPEC-001-plan-schema.md`）與 SPEC-WX DD-WX-5（`docs/governance/records/decisions/derivation-spec-wx.md`） |
| Subject | Worktree `ag61r1`，detached HEAD `ad6a0d2141d1c461816803e308d6ffef601db215`，BASE `6420b13`；**受審實作 commit `626c407`**（新增 `src/moto_copilot/sources/forecast.py`、`tests/test_sources_forecast.py`）；worklog commit `3812290`（新增 `docs/governance/records/worklog/issue-61.md`）。穿插的 SRC-7、DA 紀錄與 run record commits 不屬本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m9／m8 O-7） |
| 高風險類別 | **H-4**（缺漏、失敗、超出涵蓋時是 UNKNOWN 的原因，不補值；`decision-20261117-high-risk-categories.md` §3.4 第 3 項）、**H-3**（縣市層級不是規則 3 的鄉鎮預報、降雨機率門檻不是官方警特報、合成資料標示；§3.3 第 4 項） |
| 派工參照 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 169 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查在以 `--new-project` 啟動的全新 agy conversation 中獨立執行；派工 pack 僅提供契約鏈、受審 commit SHA、worklog 路徑與檢查項目，不包含 Executor 的結論，所有判斷皆由本審查者直接檢視檔案、diff 與執行檢查而得。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 169）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record，因此由本審查者記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查者在獨立 git worktree（`ag61r1`）內自行讀取原始碼、測試、契約、git 歷史，並在前景執行目標測試與獨立突變測試。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、無外部路徑讀取（僅使用本 session 的 agy scratch 目錄作為 pytest `--basetemp` 與獨立突變複本位置）。
4. **Self-written record**：本審查紀錄由本審查者直接寫入 `docs/governance/records/audit/issue-61-c1-r1.md`，且未修改 worktree 中任何其他追蹤檔案。

### (b) Model Diversity

- **Executor 實際 model**：`claude-opus-5-5`／`high`（依 run record 事件 161 與 169；Executor 的全程 binding 核對由派工者記錄，屬本次審查範圍之外）。
- **Primary Independent Reviewer 實際 model**：agy（Gemini 4 Neon (Medium)，依 Bindings m8／m9 O-7 與本次派工；session 層級 binding 證據待派工者於回傳後核對）。
- **結論**：因本次審查之 binding 證據尚未由派工者完成最終核對，**no model diversity claim**（不作 model diversity 宣稱）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- |
| Git subject 與檔案範圍 | `git rev-parse HEAD; git show --name-only --stat 626c407; git show --name-only --stat 3812290; git diff --name-status 6420b13 626c407; git ls-files --eol src/moto_copilot/sources/forecast.py tests/test_sources_forecast.py` | HEAD `ad6a0d2`；`626c407` 僅新增 `src/moto_copilot/sources/forecast.py`（620 行，LF，SHA-256 `56f38684a400099513e9a693f70ede7c680aa50a03e0e014d4522fd5f4fc031d`）與 `tests/test_sources_forecast.py`（924 行，LF，SHA-256 `1a78e3bdc35e060ee9b09247083a2ab255121113dde975e1a7a88c12d5305c98`）；`3812290` 僅新增 `docs/governance/records/worklog/issue-61.md`。未修改 `sources/__init__.py`、`fuel.py`、FM-6 或任何不得修改路徑 |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| 目標測試（前景，兩輪） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pytest_run1" tests/test_sources_forecast.py`；`python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pytest_run2" tests/test_sources_forecast.py` | 兩輪皆 **`210 passed`**（0.65s／0.50s），exit 0，無 failed／error／skipped／xfail |
| xfail／skip 標記檢查 | 以 Python 檢查 `tests/test_sources_forecast.py` 是否含 `xfail`、`skip`、`skipif` | 皆為 `False`（0 處） |
| FM-6 指紋核對 | `$env:PYTHONPATH='src'; python -c "from moto_copilot.contracts import freeze_manifest as fm; ..."` | `FM-6 match: True count: 16`；`manifest_violations: []` |
| 獨立匯入閉包檢查（`-I`） | `python -I -c "import sys; sys.path.insert(0, 'src'); import moto_copilot.sources.forecast as fc; ..."` | 僅載入 `moto_copilot.contracts.*`、`moto_copilot.sources`（`fuel`／`plan.*`）與 `forecast`；無 `validator`、`planner`、`routes`、`routing`、`app`、`cwa` 或任何 HTTP／LLM 模組；`sources/__init__.py` 未匯入 `forecast`（DD-SRC-2），`tests/test_sources_fuel_val2.py` 第 1386–1387 行已由 SRC-7（DD-SRC-9）納入 `forecast.py` |
| 獨立突變測試（16 項，scratch 複本） | 於 agy scratch 目錄建立 `src/`、`pyproject.toml`、`tests/test_sources_forecast.py` 複本並逐一套用 16 項 H-3／H-4 突變（見下表），以 `pytest -x -q -p no:cacheprovider --basetemp=...` 執行 | Baseline `210 passed`；**`16/16 caught`**（詳見第 4 節） |
| 完整 pytest 套件 | **NOT RUN by Reviewer** | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23）；完整套件結果由派工者於獨立 worktree `pt6061` 另行提供（見第 7 節） |

## 3. AC(1)–(7)、範圍 (1)–(4) 與高風險類別（H-4、H-3）逐項核對

### 3.1 SRC-4 範圍與 AC 核對

| 項目 | 契約要求 | 程式碼與測試證據（file:line） | 判定 |
| --- | --- | --- | --- |
| AC(1) 解析 3h／12h、忽略時點元素、值域 0–100 外為 `null` | `parse_forecast(response_bytes, *, dataset_id, fetched_at)` 解析 `records.Locations[].Location[]`；只讀對應降雨機率元素（`3小時降雨機率`／`12小時降雨機率`，值鍵 `ProbabilityOfPrecipitation`）；非 0–100 整數（含空白、`-`）為 `None`；時點元素（`DataTime`）忽略 | `forecast.py:98-104` 封閉常數；`forecast.py:315-321` `_pop_value` 僅接受 0–100 `int`（排除 `bool`）與 `_POP_TEXT`（`0\|[1-9][0-9]?\|100`），其餘回傳 `None`；`forecast.py:329-331` 僅比對 `ElementName == element` 且要求恰一個，不讀取其他元素的 `Time`／`DataTime`。測試：`test_sources_forecast.py:170-248`（含 28 個值域參數化案例、破損 `DataTime` 元素忽略案例） | **符合** |
| AC(2) 失敗處理、不回傳部分資料 | `success != "true"`（CL-SRC-2）、缺鍵、結構錯誤、重複鍵、非 UTF-8 皆為明確失敗且不回傳部分快照 | `forecast.py:374-394` 依序檢查 `dataset_id in DATASETS`（`unknown_dataset`）、`parse_strict_json`（`not_json`，依 `freeze_manifest.py:658-678` 拒絕非 UTF-8、BOM、重複鍵、NaN／Infinity／`1e999`）、頂層 `dict`（`structure`）、`type(success) is str and success == "true"`（`unsuccessful`）、`_locations`（`structure`）；所有例外於 `except` 區塊外拋出 `ForecastError`（無 chained exception，訊息固定、不外洩輸入值，`.status == "FORECAST_UNAVAILABLE"`）。測試：`test_sources_forecast.py:252-396`（12+1 項 `success`、50+5 項結構、11 項嚴格 JSON、5 項未知資料集） | **符合** |
| AC(3) DD-SRC-6 合併邊界 | 3 小時涵蓋內只用 3 小時；12 小時只用於 3 小時涵蓋之外；保留各時段起訖與長度 | `forecast.py:246-247, 279-284, 401-430`：`merge` 驗證 `short`（單一 3h 來源）與 `long`（單一 12h 來源）同 `level` 且同 `geocode` 不同 `name` 拒絕；對每個地點取 3h 涵蓋 `_span(short)`，重疊之 12h 時段整段丟棄、不裁切；`ForecastSnapshot.__post_init__` 亦強制相同不變條件。測試：`test_sources_forecast.py:400-474`（含對齊、不對齊留空隙為 `OUT_OF_COVERAGE`、涵蓋前保留、單邊地點、空 3h、直接建構違規快照拒絕） | **符合** |
| AC(4) `pop_for` 狀態與規則 | SPEC-001 §7.13 第 2、4、5 項：`OK`、`FORECAST_UNAVAILABLE`、`OUT_OF_COVERAGE`、`AREA_UNMAPPED`；多地點與跨時段取最高；有 ≥70 照常回傳（FAIL 優先）；缺漏不補值 | `forecast.py:105-108, 435-515`：`_covers` 核對閉區間 `[window_start, window_end]` 每刻皆落於半開時段 `[start, end)`；重疊判斷 `period.start <= window_end and period.end > window_start`；若 `highest >= 70` 回傳 `PopResult(highest, "OK", tuple(used))`；否則依 `_MISSING_ORDER`（`FORECAST_UNAVAILABLE` → `OUT_OF_COVERAGE` → `AREA_UNMAPPED`）回傳 `PopResult(None, status, tuple(used))`；無缺漏時必有非空有效值回傳 `OK`。測試：`test_sources_forecast.py:478-590` 涵蓋全部狀態、跨時段、跨涵蓋終點、空隙、空白值、多地點、69／70 門檻、優先序與時區 instant 比較 | **符合** |
| AC(5) `level = county` 與 DD-SRC-5 | `county` 快照可讀取與查詢，但模組說明與型別清楚標示非規則 3 鄉鎮預報，`for_rule3` 為 `False` 且不可改標 | `forecast.py:4-10, 95-101, 119-120, 251-289, 556-586`：模組 docstring、`ForecastSnapshot` docstring、`for_rule3` property（`self.level == "township"`）與 `NOTE` 均明確標示 `county` 不是規則 3 的鄉鎮預報；`ForecastSnapshot.__post_init__` 與 `snapshot_from_json` 均強制 `level` 與 `DATASETS` 來源層級一致，無法將縣市快照改標為 `township`。測試：`test_sources_forecast.py:594-623` | **符合** |
| 範圍 (4) 快照序列化與讀寫 | 嚴格 JSON；含 `snapshot_at`、`dataset_id`、`level`、原始回應 SHA-256；確定性、不覆寫 | `forecast.py:519-620`：`snapshot_to_json` 排序鍵、縮排 2、UTF-8、LF 結尾、`allow_nan=False`；含 `format`、`note`、`level`、`sources`（`dataset_id`、`element`、`resolution_h`、`snapshot_at`、`sha256`）與 `locations`；`snapshot_from_json` 以 `parse_strict_json` 與封閉鍵集合完整重建驗證；`write_snapshot` 委派 `freeze_manifest.write_text_once`（`open("xb")`，永不覆寫）；`read_snapshot` 讀呼叫者路徑。測試：`test_sources_forecast.py:627-756`（含 33 項格式破壞案例與覆寫拋 `FileExistsError`） | **符合** |
| AC(6) 無環境變數、無網路、不寫多餘檔 | 不讀環境變數、不連網、除呼叫者指定快照輸出外不寫檔 | `forecast.py:64-72` 僅匯入標準庫（`json`、`re`、`dataclasses`、`datetime`、`pathlib`）與 `moto_copilot.contracts.freeze_manifest`；無 `os`、`socket`、`http`、`urllib`、`open`、`print`、`logging` 等。測試：`test_sources_forecast.py:71-79, 789-904`（autouse `no_network`、AST 匯入與禁用名檢查、執行期 `_Spy` 攔截環境與檔案存取） | **符合** |
| AC(7) 用語與合成資料 | 不把 ≥70% 規則寫成官方警特報；測試資料全部合成（虛構名稱、代碼、2031 年、無座標） | `forecast.py:47-50, 105, 119-120` 均明確寫明「不是官方警特報／not an official CWA warning」與「整個預報時段的數值，不是抵達那一刻的預報」；`test_sources_forecast.py:55-60, 125-150, 908-924` 使用 `測試縣甲`／`測試縣乙`、`99000001`–`99000003`、2031-03-08、`SYNTHETIC` 標記、無座標鍵 | **符合** |

### 3.2 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-4（決策關卡 fail-closed 語義）**：
  - 所有解析失敗路徑（`unknown_dataset`、`not_json`、`unsuccessful`、`structure`）皆拋出 `ForecastError`（`status = FORECAST_UNAVAILABLE`），無任何部分快照或預設值回傳（`forecast.py:374-396`）。
  - 所有缺漏或無效查詢路徑（空白／`-`／越界值 → `None` → `FORECAST_UNAVAILABLE`；超出涵蓋／空隙／涵蓋終點端點 → `OUT_OF_COVERAGE`；未知代碼 → `AREA_UNMAPPED`）皆回傳 `pop_max = None` 與對應狀態，絕不補 0 或預設 PASS（`forecast.py:315-321, 459-515`）。
  - 當已有時段 `>= 70` 時回傳最高值與 `OK`，配合 SPEC-001 SD-11 由下游 W-VAL-R3 執行 FAIL 優先；本模組不自行產生規則 3 的 PASS／FAIL。
- **H-3（實驗與宣稱的誠信，判定 §3.3 第 4 項）**：
  - `county` 快照之 `for_rule3` 恆為 `False`，且無法透過建構子或 JSON 改寫為 `township`（`forecast.py:266-267, 286-289, 566-571`）。
  - 模組文件、註解與快照 `NOTE` 均明確區分專案自訂 ≥70% 門檻與官方警特報，並明示降雨機率屬整個預報時段而非抵達時刻（`forecast.py:47-50, 119-120`）。
  - 測試與 worklog 均明確標示為合成資料測試，未宣稱真實預報、實驗結果或已驗證鄉鎮格式。

## 4. 獨立突變驗證（scratch 複本，16/16 皆被抓到）

於本 session 的 agy scratch 目錄（不觸及 worktree 任何檔案）建立複本，逐一對 `src/moto_copilot/sources/forecast.py` 植入 16 項 H-3／H-4 突變並以 `tests/test_sources_forecast.py` 驗證：

| 編號 | 類別 | 突變內容 | 結果 | 首批抓到的測試 |
| --- | --- | --- | --- | --- |
| M01 | H-3 | `for_rule3` 恆回傳 `True`（讓縣市快照可供規則 3） | CAUGHT | `test_ac1_the_synthetic_3_hour_reply_is_parsed` |
| M02 | H-3 | `DATASETS["F-D0047-089"]` 層級改為 `township` | CAUGHT | `test_ac1_the_synthetic_3_hour_reply_is_parsed` |
| M03 | H-3 | 移除 `ForecastSnapshot` 來源與快照 `level` 一致性檢查（允許改標） | CAUGHT | `test_ac5_every_known_dataset_is_county_and_township_cannot_be_claimed` |
| M04 | H-3 | `NOTE` 將「不是官方警特報」改為「是官方警特報」 | CAUGHT | `test_file_a_snapshot_text_that_breaks_the_format_is_refused[the note changed]` |
| M05 | H-4 | `_pop_value` 將不合格值改補 `0` 而非 `None` | CAUGHT | `test_ac1_the_synthetic_12_hour_reply_is_parsed_and_dash_and_blank_are_none` |
| M06 | H-4 | 移除 `success != "true"` 檢查（接受 `"false"`） | CAUGHT | `test_ac2_success_that_is_not_the_string_true_is_a_failure[false]` |
| M07 | H-4 | `merge` 改以 12 小時取代 3 小時 | CAUGHT | `test_ac3_the_12_hour_periods_are_used_only_after_the_3_hour_coverage_ends` |
| M08 | H-4 | `merge` 保留與 3 小時重疊的 12 小時時段 | CAUGHT | `test_ac3_the_12_hour_periods_are_used_only_after_the_3_hour_coverage_ends` |
| M09 | H-4 | `_covers` 將涵蓋終點改為包含（`reached >= window_end`） | CAUGHT | `test_ac4_across_the_end_of_coverage_without_a_high_value_is_out_of_coverage` |
| M10 | H-4 | `parse_forecast` 改用寬鬆 `json.loads`（接受重複鍵與非 UTF-8） | CAUGHT | `test_ac2_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures[...]` |
| M11 | H-4 | `pop_for` 忽略 `OUT_OF_COVERAGE` | CAUGHT | `test_ac1_a_location_without_periods_is_kept_and_covers_nothing` |
| M12 | H-4 | `pop_for` 忽略 `AREA_UNMAPPED` | CAUGHT | `test_ac4_a_location_not_in_the_snapshot_is_area_unmapped` |
| M13 | H-4 | `pop_for` 忽略空白值（`FORECAST_UNAVAILABLE`） | CAUGHT | `test_ac3_the_12_hour_periods_are_used_only_after_the_3_hour_coverage_ends` |
| M14 | H-4 | 移除 `highest >= HIGH_POP_PCT` 優先回傳 | CAUGHT | `test_ac4_across_the_end_of_coverage_with_a_high_value_returns_it` |
| M15 | H-4 | `HIGH_POP_PCT` 改為 `71` | CAUGHT | `test_ac4_a_gap_inside_the_coverage_is_out_of_coverage` |
| M16 | H-4 | `write_snapshot` 改為可覆寫既有檔案 | CAUGHT | `test_file_round_trip_of_one_and_of_two_sources` |

## 5. Executor Concerns 判定

- **C-1（`tests/fixtures/sources/` 與 SRC-3 測試衝突）**：已由派工者交由 Design Authority 處理，依派工指示本審查不作裁決。
- **C-2（重疊之 12 小時時段整段丟棄、不裁切）**：**Within contract**。DD-SRC-6 規定 3 小時涵蓋內以 3 小時為準、之外以 12 小時為準，且保留每個時段真實起訖與長度（SPEC-001 §7.13 第 4、6 項）；AC(3) 規定 3 小時涵蓋結束後才用 12 小時時段。整段丟棄重疊的 12 小時時段可避免裁切偽造時段邊界，也避免 12 小時數值滲入 3 小時涵蓋區間；在不對齊情形下留下的空隙以 `OUT_OF_COVERAGE` fail closed 處理，且於氣象署已觀測的對齊結構（E-1、E-2）不產生空隙。無須 DA routing signal。
- **C-3（閉區間窗 `[window_start, window_end]` 對半開區間時段 `[start, end)`）**：**Within contract**。SPEC-001 §4.8、§7.13 第 4 項與 SPEC-WX DD-WX-4 皆將抵達時段寫為閉區間 `[arrival_typ, arrival_safe]`，而氣象署相鄰預報時段共用端點，以半開區間 `[start, end)` 建模使每一刻恰屬單一時段。`_covers` 與重疊判斷在端點上完全一致且為 fail closed（窗恰好結束於涵蓋終點時該刻無時段，回報 `OUT_OF_COVERAGE`）；下游 WX-4 依 DD-WX-5 直接呼叫 `pop_for`，自然繼承此一致語義。無須 DA routing signal。
- **C-5（多重缺漏原因之優先序 `FORECAST_UNAVAILABLE` → `OUT_OF_COVERAGE` → `AREA_UNMAPPED`）**：**Within contract**。與 SPEC-001 §5.2 規則 3 固定順序（`R3_ETA_UNKNOWN` 之後依序為 `R3_FORECAST_UNAVAILABLE`、`R3_OUT_OF_COVERAGE`、`R3_AREA_UNMAPPED`）及 SPEC-WX DD-WX-5 完全一致。
- **C-6（含前導零字串如 `"05"` 記為 `None`）**：**Within contract**。`_POP_TEXT` 僅接受無前導零之正規十進位 0–100 整數文字，拒絕 `"05"` 並記為 `None`（`FORECAST_UNAVAILABLE`）屬 fail-closed 選擇，且與 DD-SRC-10 觀測到的值形狀一致（比照 CL-SRC-14 原則）；若日後 W-SRC-PROBE-2 在鄉鎮資料集觀測到前導零寫法，再由 DA 以 clarification 調整即可。

## 6. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（run record 事件 169）與 Executor 之 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件 | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），本審查者未執行完整套件；由派工者於獨立 worktree `pt6061` 提供補充證據 | Orchestrator（派工者） |
| Repo 之外的 DD-SRC-10 公開原始預報檔（`../cwa-probe-raw/run1/01-F-D0047-089.json`、`02-F-D0047-091.json`） | 位於本 worktree 之外且派工禁止存取；已核對 `derivation-spec-src.md` §12.1 E-1／E-2 與已通過獨立審查之 `20261128-src-probe.md`，但未直接重驗原始檔中 `ProbabilityOfPrecipitation` 鍵名與值形狀 | Design Authority（及後續 W-SRC-PROBE-2） |
| 鄉鎮層級預報資料集代號、`Geocode` 格式與值形狀（C-7） | 尚未執行 W-SRC-PROBE-2；依 SPEC-SRC v2 §12.3 將於探測後以 CL 加入 | Design Authority |
| 私有騎乘資料（`data/`） | 不在本 worktree 內且禁止存取；SRC-4 不需要私有資料 | acceptor（RB-7，若未來需要） |

Verdict: PASS
