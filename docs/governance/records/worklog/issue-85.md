# Worklog — Issue #85（CONF-4）：逐段天氣與出處的顯示（`app/mtc_app/results.py`、`texts.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-4（GitHub Issue #85），SPEC-CONF v1 的第四張 Ticket（§6.4），cycle 1 |
| Lane | Formal（`derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（派工＝事件 358；並行度 2，同一 checkout 中有 CONF-3（#84）的 Executor。本 Executor 沒有修改、stage 或 revert CONF-3 的任何檔，也沒有碰 run record） |
| 高風險類別 | **H-3**、**H-4**（§6.4 的標示；第 0 節） |
| 狀態 | **BLOCKED（部分）**：AC(3) 中 caption 的否定句「不是氣象署的警特報」無法在本 Ticket 的檔案範圍內完成（C-1，第 9 節，required authority＝Design Authority）。其餘 AC(1)、(2)、(3) 的其他部分、(4)～(10) 已實作並自我驗證 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `a0aa6c3`（事件 358）；工作期間 CONF-3 的 Executor 與派工者加了 `a69a786`、`509a28c`、`ee0022c`、`2ff0770`、`c2307b8`（都不碰本 Ticket 的檔）。實作 commit 的 parent 是 `c2307b8` |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | 不涉及 | 沒有新的 client、端點、環境變數或 log；所有 AppTest 在 `no_network_no_llm` 與 Anthropic 建構計數之下 |
| H-2 私有騎乘資料與位置 | 不涉及 | 只用合成的 WeatherSegment（2030-06-01 的時刻）與示範後端的合成結果；畫面沒有座標（AC(9) 的掃描） |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 降雨機率門檻與官方警特報、預報期間的宣稱：TX_FORECAST_PERIOD_NOTE、TX-CONF-HORIZON 逐字；禁用說法掃描（AC(7)）。「不是氣象署的警特報」的否定句見 C-1 |
| H-4 決策關卡的 fail-closed 語義 | **涉及**（DA 標示） | null 的降雨機率與分類顯示 UNKNOWN，從不顯示「低降雨機率」（AC(1)，M1、M14）；不認得的分類、行程型態、順序錯的路段、不一致的 `pop_pct`／`pop_class` 都 raise，頁面只顯示 TX-APP-INTERNAL（AC(9)） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1 → Issue #85（含 Q-CONF-3 的 comment）→ D-42。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`derivation-spec-conf.md`（§6.0、§6.4、DD-CONF-12、DD-CONF-13 (2)、DD-CONF-18、DD-CONF-19、§10、§17 CL-CONF-5；工作期間 `2ff0770` 只新增 §18，不涉及 §6.4） | `5f83b761ce4c54eb9dfcb244fbc2ff91f836139b3b5851f27e098b76c2302026`（`2ff0770`） |
| Q-CONF-3 | `decision-20261127-acceptor-authorizations.md` §10，D-42＝(A) | `14f5e21f8343b5395d6ff5bd53fea323c4eace7a614ff00ee297bcb5981c5300`（`2efa216`） |
| SPEC-APP | `derivation-spec-app.md`（RS-3、RS-14、§4.10）；`decision-20261126-spec-app-phase-acceptance.md` §6（TI-APP-TEST-1、TI-APP-ERR-2） | `9c4de6c2…d144`（`8712690`）；`29f02e57…1567`（`70356dd`） |
| UI | `docs/ui/UI_CR01_DELTA.md` §10（唯讀，G3 凍結） | `97efe47b…1894`（`5a66287`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b642…36d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md` | `301617da…a71a8`（`169cf9c`） |
| Ticket | GitHub Issue #85 | Body SHA-256 `0c8bb531e3163204d81f8082533643812fdba0bb6e4f9db96e6db93a8505d5bf`（以 `gh issue view` 取得後計算，與 run record §4 相同）；1 則 comment（Q-CONF-3 的答案） |

**派工的追加限制**：只修改 `app/mtc_app/results.py`、`texts.py`；新增 `tests/test_app_weather.py`；`tests/test_app_results.py` 只限 RS-14 的斷言與 `line 552`（TI-APP-TEST-1）；加上本 worklog。CONF-3 的檔不碰；凍結檔（D-39）、`experiments/`、`history/`、`docs/requirement/` 不碰；不讀 `data/`、`.env`；不連網、不呼叫 API／LLM；不執行完整 pytest（派工者在新 worktree 執行）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context。agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對：本 Executor 的環境宣告的模型是 `claude-opus-5-5`；agent 的 transcript 在 repo 之外，派工禁止讀 repo 外的資料夾，所以本 worklog 不自行觀測。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具在本機無法啟動（環境的 set-up 過長），全部指令改以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾。

## 3. 範圍與排除

**修改**：

- `app/mtc_app/texts.py`：新增 DD-CONF-12 的組名、欄名、分類名與格式（`TX_WX_*`、`LABEL_WX_*`）、`TX_WX_HIGH_CAPTION`、DD-CONF-18 的 `TX_CONF_HORIZON`、`TX_CONF_OSM`。「去程」是 `plan.texts.TX_OPT_OUTBOUND`（(S) 文字，在 `results.py` 匯入，不複製，E-7）。
- `app/mtc_app/results.py`：`render_weather(candidate, trip_type)`（DD-CONF-12，取代 RS-14）與 `WEATHER_GROUPS`、`weather_runs`、`weather_row`、`weather_groups`；`render_trip_plan` 改為傳入 `route.trip_type`；`render_route_block` 在 `routing` 路線的區塊最後加上 `st.caption(TX_CONF_OSM)`（DD-CONF-13 (2)）。
- `tests/test_app_weather.py`（新）：40 個測試（第 7.1 節）。
- `tests/test_app_results.py`：第 6 節列出的三處。

**排除**：DD-CONF-13 (1)（`EV-ROUTE` 的 `source`）屬 CONF-3；正式入口的組裝屬 CONF-5；`docs/ui/`、`prototype/` 不修改（DELTA 是否記錄天氣表屬 TI-CONF-DOC）。

## 4. Work performed

1. 讀契約（第 1 節）、`results.py`、`texts.py`、`tests/test_app_results.py`、`tests/app_support.py`、`plan/schema.py` 的 WeatherSegment、`plan/validate.py` V-17～V-20、`plan/texts.py` 的天氣文字、UI-0 Skeleton 的 `weather_tables` 與合成天氣表（`app/ui0_mock_app.py`、`ui0_scenarios.py`、`ui0_texts.py`，只讀）、`tests/test_app_page.py` 的 E-7／E-9 掃描。
2. 文字先寫入 `texts.py`，並以腳本核對每一個新文字逐字出現在 `derivation-spec-conf.md`（之後成為測試 `test_ac4_the_new_texts_are_word_for_word_dd_conf_18_and_dd_conf_12`）。
3. 實作 `results.py`，先跑既有的 `tests/test_app_results.py`（107 passed），再寫 `tests/test_app_weather.py`；兩個測試的寫法第一次失敗是測試本身的錯（ER-1 的掃描包含了 Profile 區的 metric；`break-blocked` 是追問而沒有答案表），修正測試的範圍後全部通過。
4. TI-APP-TEST-1：先試「`planner_text` 不在 `text` 之中」，但示範的 `planner_text`（「計畫狀態：FEASIBLE。」）是模板的前綴，斷言不成立；改為順序檢查真正需要的性質「兩段文字不同」（第 6 節）。
5. 發現 C-1（第 9 節），以就地實驗證明（第 7.4 節），停止該部分。
6. 突變（第 7.2 節）、自我驗證（第 7.3 節）、邊界檢查（第 7.4 節）。

## 5. AC 表

測試都在 `tests/test_app_weather.py`（除非另寫）。指令：`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q tests/test_app_weather.py tests/test_app_results.py`（PowerShell 以 `$env:PYTHONUTF8="1"` 設定）。

| AC | 結果 | 證據（測試名稱） |
| --- | --- | --- |
| (1) 合成 PlanResult（單向、來回各一；含 LOW、MEDIUM、HIGH_ALERT、null，通過 `validate_plan_response`）：分組與組名；逐格比對；null 是 UNKNOWN、從不是「低降雨機率」 | PASS | `test_ac1_ac2_the_groups_and_every_cell_of_both_trip_types[round_trip…]`、`[one_way…]`（整張表逐字寫出，另以 `check_every_cell` 由欄位重新計算每一格）、`test_ac1_a_null_rain_probability_is_unknown_and_never_low`、`test_ac1_nfr1_every_time_and_percentage_of_the_weather_area_traces_to_a_segment` |
| (2) 合併只在顯示值完全相同的相鄰路段；`in_rule3_range` 不同不同列 | PASS | `test_ac2_merging_is_only_of_adjacent_equal_segments_unit`（時段、長度、機率、分類、範圍、`seg_index` 不相鄰各自分列）、`test_ac2_one_range_per_row_even_with_equal_values`、`check_every_cell`（相鄰兩列至少一個值不同＝D-42 的合併是最大的） |
| (3) 去程有 HIGH_ALERT → TX_OUTBOUND_HIGH_RAIN；單向或只有回程 → 沒有；有 HIGH_ALERT → badge 與 caption（含否定句） | **部分**：outbound 句、badge、caption 的第一句 PASS；**caption 的否定句 BLOCKED（C-1）** | `test_ac3_round_trip_with_an_outbound_alert_has_the_outbound_sentence_badge_and_caption`、`test_ac3_only_the_return_or_a_one_way_trip_has_no_outbound_sentence`、`test_ac3_without_an_alert_no_badge_and_no_alert_caption` |
| (4) 有降雨機率 → TX_FORECAST_PERIOD_NOTE；一律 TX-CONF-HORIZON；`weather` 空 → TX_APP_WEATHER_NONE、沒有表 | PASS | `test_ac4_the_period_note_with_a_probability_and_the_horizon_note_always`、`test_ac4_an_empty_weather_shows_the_none_text_and_no_table`、`test_ac4_the_new_texts_are_word_for_word_dd_conf_18_and_dd_conf_12` |
| (5) `routing` 路線有 TX-CONF-OSM（兩個連結的文字完全相同）；目標 GPX 沒有 | PASS | `test_ac5_a_routing_route_ends_its_block_with_the_osm_attribution`（區塊最後一個元素；連結各出現一次且與 DD-CONF-18 相同）、`test_ac5_a_target_gpx_route_has_no_osm_attribution` |
| (6) 示範入口全部情境照舊；正式入口照舊不能規劃 | PASS | `test_ac6_every_demo_case_plans_as_before_with_no_weather_table[17 個情境]`（`app/demo.py`；`routing` 情境有 OSM、`target-gpx` 沒有）、`test_ac6_the_formal_entry_still_cannot_plan`；既有的 `tests/test_app_page.py`、`test_app_e2e.py`、`test_app_results.py`、`test_app_profile_upload.py`、`test_app_backend.py` 不修改（第 6 節的三處除外）而通過 |
| (7) 禁用說法掃描（`P90`、「百分位」、「警特報」只在否定句、「Google Maps」、「已驗證」、「一週」） | PASS（目前畫面上沒有「警特報」，見 C-1） | `test_ac7_the_weather_screens_and_the_new_texts_have_no_forbidden_wording`、`test_ac7_the_check_catches_what_it_must` |
| (8) TI-APP-TEST-1：`test_app_results.py:552` | PASS | 第 6 節；就地檢查：兩段文字相同時舊斷言成立、新斷言不成立（第 7.2 節） |
| (9) ER-1：天氣表格式化中注入例外 → 只有 TX-APP-INTERNAL，沒有部分結果 | PASS | `test_ac9_an_exception_in_the_weather_formatting_shows_only_the_internal_text[weather_row/weather_runs/weather_groups]`（經 `app/demo.py`；對照組 `test_ac9_control_the_injected_segments_reach_the_weather_table_through_the_page` 證明注入的路段確實到達天氣表）、`test_ac9_bad_segments_fail_closed_in_the_result_area` |
| (10) 突變至少涵蓋：null 顯示為低、合併不同的時段、不顯示 TX-CONF-HORIZON | PASS | 第 7.2 節 M1、M2、M3（另 M4～M15） |

### D-42（Q-CONF-3 = (A)）的套用

- 分組：`in_rule3_range` false／true；來回「去程」／「回程（規則 3 的範圍：折返點之後的全部回程）」，單向「規則 3 的範圍以外」／「最後 20%（規則 3 的範圍）」；沒有路段的組不顯示。
- 合併：`seg_index` 相鄰、`in_rule3_range` 相同，而且 `forecast_period_start`、`forecast_period_end`、`forecast_resolution_h`、`pop_pct`、`pop_class` 的**原始值**都相同。D-42 寫「預報時段、降雨機率、分類」，DD-CONF-12 (2) 另列「時段長度」；採兩者的聯集，使每一格都只有一個原始值（D-42「每一格都是原始的值」）。比原始值而不比格式化後的文字：原始值相同必然顯示相同，因此符合 AC(2)「只在顯示值完全相同」。
- 每一格：區段「第 {a} 段」／「第 {a}–{b} 段」；抵達時段＝第一段的 `arrival_typ`–最後一段的 `arrival_safe`（任一為 null →「—」）；其他格是該列路段共同的值，不取平均或最大值。

## 6. 修改的既有斷言（`tests/test_app_results.py`）

| 位置 | 修改前 | 修改後 | 理由 |
| --- | --- | --- | --- |
| `test_ac4_rs6_attached_shows_the_template_then_the_planner_text_and_its_caption`（原 552 行） | `assert not explanation["text"].endswith(explanation["planner_text"] + "X")`（幾乎恆真） | `assert explanation["planner_text"] and explanation["planner_text"] != explanation["text"]`，加一行註解 | TI-APP-TEST-1／AC(8)：下一行的順序比對要能分辨模板與 Planner 文字；兩者相同時（例如頁面把模板畫兩次）順序比對無法抓到。舊斷言在兩者相同時仍成立，新斷言不成立（第 7.2 節） |
| `test_ac9_rs14_no_rain_probability_and_no_high_rain_alert` 上方的區段標題 | `# … AC(9): RS-14` | 標明 RS-14 由 DD-CONF-12 取代、天氣表在 `tests/test_app_weather.py` 測試（註解） | 斷言本身不變：示範沒有 `weather`，畫面照 RS-14 |
| 同一測試的最後一行 | `show(result, meta, fails=True)  # W-CON-WX: fail closed` | 斷言不變，註解改為 `# DD-CONF-12: a segment without its fields fails closed` | 非空的 `weather` 不再一律拒絕；缺欄位的路段仍 fail closed（`KeyError` → raise） |

沒有修改其他既有測試。

## 7. Evidence

### 7.1 新測試

`tests/test_app_weather.py`：40 passed（`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q tests/test_app_weather.py`，16 秒）。合成資料：示範後端的 `feasible-attached`（來回）與 `conditional-rejected`（單向）結果，推薦候選的 `weather` 換成 9 段／6 段合成路段（2030-06-01 的時刻，`EV-FORECAST` 是結果中既有的模擬 Evidence），每次都先通過 `validate_plan_response`。

### 7.2 突變（AC(10) 與每個 AC 的關鍵斷言）

做法：腳本把 `app/mtc_app/results.py` 就地改一處，跑 `tests/test_app_weather.py`（M11 只跑 AC(9) 的測試），再寫回原位元組並核對 SHA-256（`86c21bb3…ed92f`，與突變前相同）。

| # | 突變 | 結果 |
| --- | --- | --- |
| M1 | null 的分類顯示「低降雨機率」（AC(10)） | killed：5 failed |
| M2 | 合併不比較預報時段（AC(10)） | killed：5 failed |
| M3 | 不顯示 TX-CONF-HORIZON（AC(10)） | killed：1 failed |
| M4 | 合併不比較 `in_rule3_range`（AC(2)） | killed：7 failed |
| M5 | 單向行程也顯示 TX_OUTBOUND_HIGH_RAIN（AC(3)） | killed：1 failed |
| M6 | 沒有黃色 badge（AC(3)） | killed：2 failed |
| M7 | 沒有降雨機率時也顯示 TX_FORECAST_PERIOD_NOTE（AC(4)） | killed：1 failed |
| M8 | `weather` 空時也顯示 TX-CONF-HORIZON（AC(4)、AC(6)） | killed：9 failed |
| M9 | 目標 GPX 也顯示 TX-CONF-OSM（AC(5)） | killed：2 failed |
| M10 | 不顯示 TX-CONF-OSM（AC(5)、AC(6)） | killed：10 failed |
| M11 | `weather_groups` 的例外被吞掉、改顯示 TX_APP_WEATHER_NONE（部分結果；AC(9)） | killed：2 failed（`weather_runs`、`weather_groups` 的注入；`weather_row` 的注入不在被吞的範圍，照舊通過，符合預期） |
| M12 | 抵達時段取最後一段的典型時間（AC(1)） | killed：3 failed |
| M13 | 兩組的組名對調（AC(1)） | killed：6 failed |
| M14 | null 的降雨機率顯示「0%」（AC(1)、H-4） | killed：6 failed |
| M15 | 合併不比較時段長度（AC(2)） | killed：3 failed |

AC(8)：以 `{"text": "計畫狀態：FEASIBLE。", "planner_text": "計畫狀態：FEASIBLE。"}` 評估：舊斷言 True、新斷言 False。

### 7.3 自我驗證的 pytest

- `tests/test_app_results.py`：107 passed（修改後）。
- `tests/test_app_backend.py tests/test_app_e2e.py tests/test_app_page.py tests/test_app_profile_upload.py tests/test_app_results.py tests/test_app_weather.py tests/test_ing_integration.py`：489 passed（第 7.5 節）。
- 完整 pytest：**NOT RUN**（派工者在新 worktree 執行）。工作中的 checkout 含 CONF-3 尚未 commit 的修改（`tests/test_planner_kb.py` 等），所以這裡的結果是「本 Ticket 的檔＋當時的工作樹」。

### 7.4 §6.0 與邊界檢查

- `git diff --stat HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm src/moto_copilot/history docs/requirement docs/ui prototype`：空。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- 修改的 `app/` 檔沒有 `print`、`logging`；`results.py` 沒有 `try`／`except`（既有 E-8 測試）；新文字沒有路徑、檔名、座標或設定值。
- `tests/test_app_results.py` 的 `test_e7_no_plan_text_is_copied_into_results_or_texts`、`test_e8_*`、`test_e9_*` 照舊通過（「去程」匯入、不複製；`results.py` 只匯入 `moto_copilot.plan`）。
- C-1 的就地實驗：在 `texts.py` 暫時加上一個含 DD-CONF-12 (3) 註記（UI-0 的 `HIGH_RAIN_CLASSIFICATION_NOTE` 原文）的常數，執行 `tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`、`tests/test_app_page.py::test_r40_2_no_forbidden_wording`、`tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts` → **3 failed**；之後寫回原位元組並核對 SHA-256 相同。

### 7.5 結案前的重新檢查

最後一次（所有修改完成之後、突變腳本已還原 `results.py`）：`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q tests/test_app_backend.py tests/test_app_e2e.py tests/test_app_page.py tests/test_app_profile_upload.py tests/test_app_results.py tests/test_app_weather.py tests/test_ing_integration.py` → **489 passed**（174 秒）。結案前以最終 diff 重新判定第 0 節，結論不變。

## 8. Implementation decisions（契約內的 HOW）

1. **null 的「採用的預報時段」顯示 UNKNOWN、「時段長度」顯示「—」**：DD-CONF-12 只寫定抵達時段、降雨機率與分類的 null；這兩格依 UI-0 Skeleton 已審查的合成天氣表（`ui0_scenarios.py` 的「UNKNOWN」「—」）與 DELTA §10「路段對不到鄉鎮時顯示 UNKNOWN」。V-19 使這兩格與降雨機率同時為 null。
2. **caption 的引號**：DD-CONF-12 在「」中寫『高降雨機率提醒』（巢狀引號）；畫面用「高降雨機率提醒」，與 UI-0 Skeleton 的 caption 相同。
3. **沒有路段的組不顯示**（例如所有路段都在規則 3 的範圍內）。
4. **badge** 在所有組的表格之後一次列出全部 HIGH_ALERT 列的區段（UI-0 的做法），沒有 icon。
5. **合併的抵達時段**：組內路段的抵達時間有 null 也有值時（例如一列中第一段有、最後一段沒有），依 DD-CONF-12「第一段的 `arrival_typ` 到最後一段的 `arrival_safe`；null →『—』」顯示「—」。合併的條件不含抵達時間（D-42 沒有列）；ETA 無法估計時通常所有路段都是 null，混合的情形是邊緣情況，照實記錄。
6. **fail closed**：不認得的 `pop_class`、`trip_type`，`seg_index` 不是 0～n−1，`in_rule3_range` 不是 bool，`pop_pct`／`pop_class` 不同時為 null，`forecast_resolution_h` 不是正整數 → raise；頁面的 ER-1 只顯示 TX-APP-INTERNAL。
7. **TX-CONF-OSM、TX-CONF-HORIZON 不經 `md()`**：它們是固定的 DA 文字（與既有 `T.TX_APP_SELF_CHECK` 等相同），連結由 Streamlit 自動連結；畫面上的文字與 DD-CONF-18 逐字相同。

## 9. Concerns（交 Design Authority）

**C-1（BLOCKED，AC(3) 的一部分；required authority＝Design Authority，boundary determination）。**
DD-CONF-12 (3) 要求 HIGH_ALERT 時的 caption 是「『高降雨機率提醒』是降雨機率 70% 以上的路段。」＋UI-0 的 `HIGH_RAIN_CLASSIFICATION_NOTE`（「它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。」），AC(3) 要求 caption 含「不是氣象署的警特報」的否定句。可是：

- E-9（`tests/test_app_results.py::test_e9_*`、`tests/test_app_page.py` 的 E-9）禁止 `app/mtc_app` 載入 `ui0_texts`，所以文字必須放在 `app/mtc_app/` 中（或由 `moto_copilot.plan` 匯入；`plan` 沒有這句）；
- 三個既有的 E-7 掃描對 `app/mtc_app/` 的字串常數**完全**禁止「警特報」（沒有否定句的例外）：`tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts`（`texts.py`）、`tests/test_app_page.py::test_r40_2_no_forbidden_wording`（`app/mtc_app/*.py`；其中「不是氣象署的警特報」的例外分支因前一個斷言而永遠到不了）、`tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts`（`results.py`、`texts.py`）。第 7.4 節的實驗證明加上這句就使三者失敗；
- 本 Ticket 的檔表不含 `tests/test_app_page.py`，`tests/test_app_results.py` 只限 RS-14 與 552 行。

以字串拼接等方式躲過掃描是弱化驗證，不做。因此本 commit **不含**這句註記；caption 目前只有第一句（不構成「是官方警特報」的宣稱，DD-CONF-19 不受影響）。
建議（供 DA 判斷，不是本 Executor 的決定）：與 CL-CONF-6 同類的檔表增列——允許 CONF-4 把上述三個 E-7 掃描的「警特報」改為 AC(7) 與 `tests/test_app_e2e.py` 的 `check_wording` 已採用的規則（「警特報」只在「不是…警特報」的句子中），之後以 targeted correction 在 `texts.py` 加上註記、在 caption 中接上，並補測試與突變。

## 10. 剩餘工作

- C-1 的 DA 裁決與之後的 targeted correction（AC(3) 的否定句、三個 E-7 掃描）。
- 完整 pytest：派工者在新 worktree 執行（NOT RUN by Executor）。
- R1（派工者依 Bindings 第 3.7 節派工）。

## 11. Targeted correction（cycle 1，Run 7 事件 362；CL-CONF-8）

### 11.1 依據

- `docs/governance/records/decisions/decision-20261203-issue85-qda.md`（`ced08f1`；SHA-256 `29571b703eae40a67d54c047619c41ba32a443fc620676865ee712c3312d60f4`，與派工所記相同）與 `derivation-spec-conf.md` §19 CL-CONF-8。
- 派工的範圍：三個掃描函式的本體；`texts.py` 加入第二句（一個完整、逐字的字串常數）；`results.py` 的 caption；`tests/test_app_weather.py` 的自我檢查；本 worklog 的追加。共用常數 `FORBIDDEN_WORDING` 與其他既有測試不改；不跑完整 pytest（CONF-3 的 Executor 在同一 checkout 中執行它的完整 pytest）。

### 11.2 做了什麼（工作樹中，**沒有 commit**，見 11.5）

| 項目 | 修改前 | 修改後 |
| --- | --- | --- |
| `tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts` | `APP2_FILES` 的每一個字串常數不含 `FORBIDDEN_WORDING` 的任何詞（含「警特報」，否定句也不行） | 「警特報」以外的詞照舊；「警特報」：`assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text)` |
| `tests/test_app_page.py::test_r40_2_no_forbidden_wording` | `UI0_WORDING + FORBIDDEN_WORDING` 全部禁止；之後的「有『警特報』時必須含『不是氣象署的警特報』」兩行永遠到不了 | 同上的規則；原有的兩行保留，現在會執行 |
| `tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts` | `results.py`、`texts.py` 的每一個字串常數不含 `FORBIDDEN_WORDING` 的任何詞 | 同上的規則 |
| `app/mtc_app/texts.py` | — | `TX_WX_HIGH_NOTE = "它是本專題自訂的分類，不是氣象署的警特報，也不表示降雨強度。"`（一個完整的常數；不匯入 `ui0_texts`） |
| `app/mtc_app/results.py` | `st.caption(T.TX_WX_HIGH_CAPTION)` | `st.caption(T.TX_WX_HIGH_CAPTION + T.TX_WX_HIGH_NOTE)`（DD-CONF-12 (3) 的兩句） |
| `tests/test_app_weather.py` | — | `test_ac7_cl_conf_8_the_scan_judgement_rejects_and_accepts_what_it_must`（三個函式的原始碼都含同一個判定式；「這是官方的警特報」「高降雨機率提醒是警特報。」「它不是預報。它是警特報。」被拒絕，UI-0 的句子被接受）；AC(3) 的 caption 斷言改為兩句的全文；`TX_WX_HIGH_NOTE` 與 `ui0_texts.HIGH_RAIN_CLASSIFICATION_NOTE` 的位元組相同（只在測試中匯入） |

### 11.3 驗證

- `tests/test_app_weather.py` 與三個掃描、`test_app_results.py::test_e7_the_screens_have_no_forbidden_wording`（畫面掃描，沒有修改）：**45 passed**。
- 突變（`texts.py` 就地加一個常數，之後寫回原位元組並核對 SHA-256 `81012b9f…1d45` 相同）：`"高降雨機率提醒是警特報。"` → 三個掃描 **3 failed**；`"它不是預報。它是警特報。"` → **3 failed**。
- 突變（`results.py` 的 caption 去掉第二句，之後還原、雜湊相同）：`test_ac3_round_trip_with_an_outbound_alert_has_the_outbound_sentence_badge_and_caption` **failed**（1 failed, 40 passed）。
- `PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_app_backend.py tests/test_app_e2e.py tests/test_app_page.py tests/test_app_profile_upload.py tests/test_app_results.py tests/test_app_weather.py tests/test_ing_integration.py` → **`1 failed, 489 passed in 168.76s`**：
  `FAILED tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`。

### 11.4 Concern C-2（BLOCKED；required authority＝Design Authority，boundary determination）

`tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（R-41-1；CL-APP-14 (i)、CL-APP-22）把 `tests/test_app_page.py` 固定為 APP-2 版本（`APP2_PAGE_TEST_SHA256 = 7ffad655…5ba98`）加上 `AUTHORIZED_LINES` 列出的逐行替換，並要求變更的起始行恰好是 `[321, 511, 1045, 1160, 1448]`。CL-CONF-8 授權修改 `test_app_page.py` 的兩個函式本體，任何這樣的修改都使這個守門測試失敗（實際輸出：還原後的 SHA-256 是 `447bfa4e…75663`，不等於 `7ffad655…5ba98`）。這是失敗的唯一原因（其餘 489 個通過）。

decision-20261203-issue85-qda §3 寫「不得修改……這三個函式以外的任何既有測試」，所以本 Executor 不修改這個守門測試，也不以其他方式繞過它。可能的處理（供 DA 判斷）：與 ING-3 的前例相同（`AUTHORIZED_LINES` 已含 ING-3 的兩行），在 `AUTHORIZED_LINES` 增列 CL-CONF-8 的兩個函式本體的替換，並更新變更起始行的清單；這需要 DA 把該測試的這兩個常數列入 CONF-4 的檔表。

### 11.5 處置

- 因為 C-2，修正**沒有 commit**：commit 會使完整 pytest 失敗。為了不讓同一 checkout 中 CONF-3 正在執行的完整 pytest 看到這個失敗，本 Executor 把自己的五個檔（`app/mtc_app/texts.py`、`results.py`、`tests/test_app_page.py`、`tests/test_app_results.py`、`tests/test_app_weather.py`）以 `git checkout HEAD -- <這五個路徑>` 回到 HEAD；沒有碰 CONF-3 的 `tests/test_planner_kb.py` 或 `docs/review/ui-delta-review-20261120.zip`。
- 修正的內容保存為 patch（Executor 的 scratchpad，`conf4-cl-conf-8.patch`，7719 bytes，SHA-256 `3e4c94990bfb2ce139f70c37fac326d6ccfa79f0dd6b183ee1991a164e0fa871`；`git apply --check` 在目前的 HEAD 上通過）。scratchpad 可能被清除；DA 裁決之後以 11.2 的表即可重做（改動共 48 行增、5 行刪）。
- 只 commit 本 worklog 的追加。
- **AC(3)：仍是 BLOCKED**（第二句沒有在 HEAD 中顯示）。AC(7) 依 CL-CONF-8 的三個掃描也待 C-2。完整 pytest：NOT RUN（派工者在乾淨的 worktree 執行，代替 DA 所寫「在位元等於 HEAD 的 checkout 上的完整 pytest」；在 C-2 解決之前沒有可受審的 correction subject）。

## 12. Targeted correction（cycle 1，Run 7 事件 364；CL-CONF-8＋CL-CONF-9）

### 12.1 依據

`docs/governance/records/decisions/decision-20261203-issue85-qda-2.md`（`a3fbcae`；SHA-256 `d6a81a93ce68f059535738be5365162e47b6ae1e063948e6a151352924c61afc`，與派工所記相同）與 `derivation-spec-conf.md` §20 CL-CONF-9；CL-CONF-8 照第 11.1 節。派工時 HEAD `a3fbcae`，工作樹中沒有其他 Executor 的修改（CONF-3 已結束）。

### 12.2 做了什麼

1. 第 11.5 節保存的 patch（SHA-256 `3e4c9499…0fa871`）先 `git apply --check`（通過）再套用；內容與第 11.2 節的表相同（三個掃描函式本體、`TX_WX_HIGH_NOTE`、caption、`tests/test_app_weather.py` 的自我檢查）。
2. CL-CONF-9：`tests/test_app_results.py` 的 `AUTHORIZED_LINES` 在既有 5 對之後追加 2 對；期望的起始行清單更新；模組註解追加一句引用 CL-CONF-9。`APP2_PAGE_TEST_SHA256` 與兩個守衛函式的本體、名稱沒有改。
3. 兩對以腳本由 APP-2 版本（`git show 635b077:tests/test_app_page.py`）與修改後的檔計算：各取函式本體（`def` 行之後到函式結束）中第一個到最後一個不同的行；以守衛同樣的程式（逐對還原、SHA-256、`difflib.SequenceMatcher(..., autojunk=False)`）模擬，再寫入。

| 對 | 函式 | 原文（APP-2 的行） | 新文（修改後 `tests/test_app_page.py` 的行） | 函式本體（APP-2） |
| --- | --- | --- | --- | --- |
| 第 6 對 | `test_e7_no_forbidden_wording_in_the_page_texts` | 1307–1310（4 行） | 1307–1313（7 行） | 1307–1311 |
| 第 7 對 | `test_r40_2_no_forbidden_wording` | 1496–1499（4 行） | 1503–1509（7 行） | 1496–1501 |

- 算出的起始行：`[321, 511, 1045, 1160, 1307, 1310, 1448, 1496, 1499]`＝原 5 個不變，加上 1307、1310（第一個函式：開頭的註解行插入、迴圈內的取代）與 1496、1499（第二個函式，同樣兩處）；四個新起始行都在上表 APP-2 的函式本體範圍內。還原後的 SHA-256 等於 `APP2_PAGE_TEST_SHA256`。
- `git diff -U0` 的位置：`tests/test_app_page.py` 只有這兩個函式中的 4 個 hunk；`tests/test_app_results.py` 只有模組註解（1 行）、`AUTHORIZED_LINES`（+22 行）、起始行清單（1 行）與 CL-CONF-8 的 `test_e7_no_forbidden_wording_in_results_or_texts`（2 個 hunk）。
4. 新增 `tests/test_app_weather.py::test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies`：`AUTHORIZED_LINES` 有 7 對；最後兩對的新文在 `tests/test_app_page.py` 中恰好一次、在對應函式的本體內；原文與新文的每一行都縮排在函式內、不是 `def` 行。理由：突變 B4（12.3）顯示守衛看不到「原文與新文同時加上同一個 `def` 行」的對。

### 12.3 突變（每次之後寫回原位元組並核對 SHA-256 相同）

| # | 突變 | 結果 |
| --- | --- | --- |
| A | `texts.py` 加一個不含「不是」的常數 `"高降雨機率提醒是警特報。"` | 三個掃描 **3 failed** |
| B1 | 第 7 對的新文多涵蓋本體中的下一行（原文不變） | 守衛 **failed** |
| B2 | `tests/test_app_page.py` 的另一個函式加一行註解（沒有列入） | 守衛 **failed** |
| B3 | CL-CONF-8 函式本體中、對以外的一行加註解（沒有列入） | 守衛 **failed** |
| B4 | 第 7 對的原文與新文都在前面加上 `def test_r40_2_no_forbidden_wording():` 行（涵蓋本體外的行） | 守衛**通過**（內容還原相同，守衛無法分辨）；新的 `test_ac7_cl_conf_9_…` **failed** |
| B5 | 只有第 7 對的新文加上 `def` 行 | 守衛與 `test_ac7_cl_conf_9_…` 都 **failed** |
| C（第 11.3 節，重做前） | caption 去掉第二句 | AC(3) 的測試 failed |

### 12.4 驗證

- `PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_app_backend.py tests/test_app_e2e.py tests/test_app_page.py tests/test_app_profile_upload.py tests/test_app_results.py tests/test_app_weather.py tests/test_ing_integration.py` → **`491 passed in 165.79s (0:02:45)`**。
- 凍結檔與 `planner/`、`history/`、`docs/requirement/`、`docs/ui/`、`prototype/`、`app/ui0_texts.py` 的 `git diff --stat HEAD`：空；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0；`app/mtc_app/` 沒有匯入 `ui0_texts`（只有註解提到）；`FORBIDDEN_WORDING` 兩處都沒有改。
- 完整 pytest：**NOT RUN by Executor**（派工指示）。派工者在本 commit 的新 worktree 執行權威的完整 pytest，代替 DA 所寫「在位元等於 HEAD 的 checkout 上重跑完整 pytest」（PA-APP-C1），在 R1 之前。

### 12.5 AC 狀態

- **AC(3)**：caption 顯示兩句（`test_ac3_round_trip_with_an_outbound_alert_has_the_outbound_sentence_badge_and_caption` 比對全文；`TX_WX_HIGH_NOTE` 與 UI-0 的 `HIGH_RAIN_CLASSIFICATION_NOTE` 位元相同），三個掃描通過 → **PASS（以上述 491 個測試；待派工者的完整 pytest）**。
- **AC(7)**：CL-CONF-8 的三個掃描與自我檢查、畫面的掃描（`test_e7_the_screens_have_no_forbidden_wording`，沒有修改）都通過 → **PASS（待派工者的完整 pytest）**。
- C-1、C-2 依 CL-CONF-8、CL-CONF-9 處理；沒有新的 concern。

## 13. 結案（cycle 1，Run 7 事件 368）

### 13.1 R1 與完整 pytest

- **R1：PASS**，沒有 finding（Blocking 0、Non-blocking 0、Routing signals 0）：`docs/governance/records/audit/issue-85-c1-r1.md`（commit `f633075`；HEAD 上的 SHA-256 `6fdad29e5aee7dbfde3040ec7290a6c202b6ccb68bfe38770386e43507b84270`，Executor 以 `git show` 重算，與派工所記相同）。Primary Reviewer 是 agy（fresh，worktree `ag85r1`）；binding 由派工者記入 run record（R1 的 NV-3）。
- **完整 pytest（派工者）**：在 `ccae591` 的全新 worktree `fs85` 上 **`17084 passed`**，exit 0（run record 事件 366）。這是 CL-CONF-8／CL-CONF-9 要求的「在位元等於 HEAD 的 checkout 上重跑完整 pytest」，取代第 7.3、12.4 節的「NOT RUN by Executor」。
- R1 的 NV-1（`54d904e`、`ccae591` 的 `git diff` 檔案範圍與私有資料 gate）由派工者在主環境補驗（事件 368 的派工所記）：兩個 commit 只改 CONF-4 的檔與 CL-CONF-8／CL-CONF-9 允許的位置；`src/`、`app/mtc_app/backend.py`、`page.py`、`session.py`、`app/mtc_demo/`、`docs/ui/`、`prototype/`、`experiments/` 沒有修改；`APP2_PAGE_TEST_SHA256` 與 `FORBIDDEN_WORDING` 的定義沒有修改；私有資料 gate 為 0。
- **最終受審 subject**：`54d904e`（實作與測試）＋ `ccae591`（CL-CONF-8／CL-CONF-9 的 targeted correction）；`7571f72` 與本節的 commit 只追加 worklog。

### 13.2 AC(1)～(10) 的最終狀態

| AC | 狀態 | 依據 |
| --- | --- | --- |
| (1) 分組、逐格、null 是 UNKNOWN | **PASS** | 第 5 節；R1 §3；完整 pytest |
| (2) 只合併原始值完全相同的相鄰路段 | **PASS** | 第 5 節；R1 §3（M3～M6） |
| (3) 去程的句子、badge、兩句 caption | **PASS**（第 5 節的「部分／BLOCKED」與第 12.5 節的「待派工者的完整 pytest」由此取代） | 第 12 節；R1 §3（M9）；完整 pytest `17084 passed` |
| (4) 時段註記、TX-CONF-HORIZON、空天氣 | **PASS** | 第 5 節；R1 §3（M7） |
| (5) `routing` 路線的 TX-CONF-OSM | **PASS** | 第 5 節；R1 §3（M8） |
| (6) 示範與正式入口照舊 | **PASS** | 第 5 節；R1 §3；完整 pytest |
| (7) 禁用說法掃描（「警特報」只在否定句） | **PASS**（第 12.5 節的「待派工者的完整 pytest」由此取代） | 第 12 節；R1 §3、§4（M10～M12）；完整 pytest |
| (8) TI-APP-TEST-1（第 552 行） | **PASS** | 第 6 節；R1 §3 |
| (9) ER-1 | **PASS** | 第 5 節；R1 §3；完整 pytest |
| (10) 突變 | **PASS** | 第 7.2、12.3 節；R1 §2.3 的獨立突變 M1～M12 |

### 13.3 Concerns 的處置

- **C-1**（第 9 節；AC(3) 的否定句與三個 E-7 掃描）：Design Authority 以 **CL-CONF-8** 裁決（`decision-20261203-issue85-qda.md`，`derivation-spec-conf.md` §19），第 11、12 節實作，`ccae591`。
- **C-2**（第 11.4 節；R-41-1 守衛固定 `tests/test_app_page.py`）：Design Authority 以 **CL-CONF-9** 裁決（`decision-20261203-issue85-qda-2.md`，§20），第 12 節實作，`ccae591`。
- 兩者都已關閉；沒有未解的 concern。

### 13.4 D-42（Q-CONF-3 = (A)）的套用

照第 5 節「D-42 的套用」實作，R1 §3 的 AC(1)、AC(2) 核對：依 `in_rule3_range` 分兩組（來回：去程／回程；單向：範圍以外／最後 20%）；只在 `seg_index` 相鄰、範圍相同，而且預報時段、時段長度、降雨機率、分類的原始值都相同時合併；每一格是原始值，不取平均或最大值（R1 的 M6 確認）。

### 13.5 轉交的 tracked items（本 Ticket 不處理）

- **TI-CONF-DOC**（`derivation-spec-conf.md` §12 的 tracked items 表；SPEC-DOC v3，DA）：`docs/ui/UI_CR01_DELTA.md` 是否記錄 CONF-4 的天氣表（兩組、合併規則、兩句 caption、TX-CONF-HORIZON、TX-CONF-OSM）與 Snapshot Mode 的差異；`DESIGN.md`、README 的同步。本 Ticket 依第 3 節沒有修改 `docs/ui/` 或文件。
- **CONF-5 AC(11) 的全頁禁用說法掃描**：依 `decision-20261203-issue85-qda.md` 第 6 節，使用 CL-CONF-8 的同一規則（「警特報」只在「不是…警特報」的句子中）。CONF-5 若再修改 `tests/test_app_page.py`，R-41-1 守衛的 `AUTHORIZED_LINES` 與起始行需要同類的授權（CL-CONF-9 的前例）。
- **R1 的 NV-4**：真實私有資料與真實預報快照在介面上的呈現沒有驗證，屬 W-LIVE-2（acceptor，RB-7）。
- 守衛的限制（第 12.3 節 B4）：R-41-1 守衛本身分辨不出原文與新文同時加上同一個 `def` 行的對；目前由 `test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` 擋下（R1 的 M12 確認）。只是記錄，沒有要求的動作。

### 13.6 結論

CONF-4（#85）cycle 1：實作與 targeted correction 完成；R1 PASS；派工者的完整 pytest 通過；**沒有剩下的 blocking 或 non-blocking finding**，也沒有未解的 concern。本 worklog 結案；之後的變更另開新的節。
