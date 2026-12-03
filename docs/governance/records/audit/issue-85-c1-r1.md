# Independent Audit Record — Issue #85（SPEC-CONF v1 CONF-4），Cycle 1，R1

## 1. 審查基本資訊與 Assurance

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md` §5 DD-CONF-12、DD-CONF-13 (2)、DD-CONF-18、DD-CONF-19；§6.0、§6.4；§10；§16–§18；§19 CL-CONF-8（`decision-20261203-issue85-qda.md`，`ced08f1`）；§20 CL-CONF-9（`decision-20261203-issue85-qda-2.md`，`a3fbcae`））＋ Q-CONF-3 = (A)（`decision-20261127-acceptor-authorizations.md` §10 D-42）→ GitHub Issue #85（body UTF-8 SHA-256 `0c8bb531e3163204d81f8082533643812fdba0bb6e4f9db96e6db93a8505d5bf`） |
| 受審 Subject | detached HEAD `4ee49264f0f4ab1cb3c5e779753acc3fd4022672`（dedicated worktree）；BASE `c2307b8`；受審 commits：`54d904e`（CONF-4 實作與測試）＋ `ccae591`（CL-CONF-8／CL-CONF-9 targeted correction）；`7571f72` 僅追加 worklog |
| Audit 種類 | **Ticket independent audit，R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8） |
| Run Record | `docs/governance/records/run/run-20261127-oc1-run7.md`（本派工＝事件 366；前置相關事件 30、358、361–365） |
| 參考 Worklog | `docs/governance/records/worklog/issue-85.md`（僅作為 Executor 宣稱之輸入，已逐項獨立查證） |
| (a) Context Independence | (1) Fresh context：本次以全新 agy 對話啟動（`--new-project`），未承接 Executor 或 DA 的對話脈絡；(2) Dedicated worktree：於獨立 worktree 進行唯讀審查，不修改追蹤檔案，僅自寫本 audit record；(3) Role separation：依 Bindings m8（Run 7 事件 30），agy 為優先 `primary_reviewer`；(4) Binding evidence：本派工之 binding 證據由派工者於本審查結束後依 Bindings §3.3 (3) 與 §3.6 核對並記入 run record（事件 366 之後），本審查者不自述 binding（記為 NV-3） |
| (b) Model Diversity | Executor（依 Run 7 紀錄與 worklog §2）：`claude-opus-5-5`（`high`）；Primary Reviewer（本審查）：agy **Gemini 4 Neon (Medium)**。依 Bindings 第 5 節，本專案未宣告 model diversity 關係，本 record **不主張 model diversity**（no model diversity claim） |

## 2. 審查範圍與執行之檢查

本審查於沙箱內採純離線、合成資料方式進行（無網路、無 GitHub 呼叫、未讀取 `data/` 或 `.env`、未執行 `experiments/` 下任何腳本、未修改任何既有檔案）。

### 2.1 程式碼與規格逐項閱讀

已直接讀取並核對以下工作樹檔案：
- 契約與裁決：`derivation-spec-conf.md`、`decision-20261203-issue85-qda.md`、`decision-20261203-issue85-qda-2.md`、`decision-20261127-acceptor-authorizations.md` §10 D-42、`decision-20261117-high-risk-categories.md` §3–§5、`derivation-spec-app.md`（RS-3、RS-14、E-7、E-9、§4.10）、`decision-20261126-spec-app-phase-acceptance.md` §6、`run-20261127-oc1-run7.md`（事件 30、358、361–366）。
- 實作與參考文字：`app/mtc_app/results.py`、`app/mtc_app/texts.py`、`app/mtc_app/page.py`、`app/ui0_texts.py`。
- 測試與 worklog：`tests/test_app_weather.py`、`tests/test_app_results.py`（第 535–570、740–815、1090–1185、1310–1370 行）、`tests/test_app_page.py`（第 1295–1330、1495–1530 行）、`tests/test_app_e2e.py`（第 425–450 行）、`docs/governance/records/worklog/issue-85.md`。

### 2.2 親自執行的指令與測試結果

所有 pytest 皆於前景執行，並加上 `-p no:cacheprovider --basetemp=<agy-scratch>`（避免 agy 沙箱對 `.venv/tmp` 的 `PermissionError`）。因 agy 沙箱封鎖 loopback 且完整套件在沙箱內曾停住，本審查依派工指示**不執行**完整 pytest 或 AppTest 測試，該部分由派工者於乾淨 worktree `fs85`（`ccae591`）執行之完整套件結果（Run 7 事件 366：`17084 passed`，exit 0）提供證據（見 §6 NV-2）。

| # | 檢查指令 / 項目 | 結果 |
| --- | --- | --- |
| C-1 | `python -m pytest -q -p no:cacheprovider --basetemp=<agy-scratch>/pt1 tests/test_app_weather.py -k "unit or word_for_word or check_catches or cl_conf_8 or cl_conf_9"` | **5 passed, 37 deselected in 2.25s**（exit 0） |
| C-2 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt2 tests/test_app_weather.py -k "unit or word_for_word or check_catches or cl_conf_8 or cl_conf_9"` | **5 passed, 37 deselected in 1.40s**（exit 0；無 xfail/xpass/skip 摘要） |
| C-3 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt3 tests/test_app_page.py::test_e7_no_forbidden_wording_in_the_page_texts tests/test_app_page.py::test_r40_2_no_forbidden_wording tests/test_app_results.py::test_e7_no_forbidden_wording_in_results_or_texts tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` | **4 passed in 1.64s**（exit 0） |
| C-4 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt5 tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes tests/test_app_results.py -k "test_e2_9_ac3 or test_e7_no_plan_text or test_e8_"` | **7 passed, 101 deselected in 1.98s**（exit 0；含 CL-CONF-7 (1) 凍結提示位元檢查、E-7 不複製 `plan` 文字、E-8 匯入與禁用名稱） |
| C-5 | `xfail`／`skip` 標記與 LF 換行檢查（`<agy-scratch>/verify_r1.py`） | `tests/test_app_weather.py`、`tests/test_app_results.py`、`tests/test_app_page.py` 皆 0 筆 `xfail`/`skip`/`skipif`；5 個受審相關檔（含 `results.py`、`texts.py`）皆 `crlf=0`（純 LF） |
| C-6 | AST 與無拆字串檢查（`<agy-scratch>/verify_r1.py`） | `app/mtc_app/texts.py`、`results.py` 無 `ui0_texts`、`logging`、`anthropic`、`os`、`dotenv` 匯入，無 `print`/`open`，`results.py` 無 `try/except`；`TX_WX_HIGH_NOTE` 為單一 `ast.Constant` 字串常數，UTF-8 位元組等於 `ui0_texts.HIGH_RAIN_CLASSIFICATION_NOTE`；兩檔皆無「警特」「特報」拆分片段；兩處 `FORBIDDEN_WORDING` 仍含「警特報」 |
| C-7 | 獨立 `FakeSt` 行為核對與 12 項獨立突變（於 `<agy-scratch>` 暫存複本執行） | 基準（baseline）通過 AC(1)–(5) 全部核對；12 項突變 M1–M12 結果見 §2.3 |
| C-8 | Git 紀錄與私有資料 gate（`git log`、`git show --stat`、`git ls-files`） | **NOT VERIFIED**（沙箱內 `git` 回報 `fatal: not a git repository: …/.git/worktrees/ag85r1`，因父 `.git` 在沙箱外；詳見 §6 NV-1） |

### 2.3 獨立突變測試結果（於 `<agy-scratch>` 暫存複本執行）

| 編號 | 植入之突變 | 結果 |
| --- | --- | --- |
| M1 | `results.py`：`pop_class is None` 改顯示「低降雨機率」 | **KILLED**（AC(1)／H-4 表格斷言失敗） |
| M2 | `results.py`：`pop_pct is None` 改顯示 `"0%"` | **KILLED**（AC(1)／H-4 表格斷言失敗） |
| M3 | `results.py`：`_WX_SAME` 移除 `forecast_period_start/end`（合併不同預報時段） | **KILLED**（AC(2) 表格斷言失敗） |
| M4 | `results.py`：`weather_runs` 移除 `in_rule3_range` 比對 | **KILLED**（AC(2) 表格斷言失敗） |
| M5 | `results.py`：`_WX_SAME` 移除 `forecast_resolution_h`（合併不同時段長度） | **KILLED**（AC(2) 表格斷言失敗） |
| M6 | `results.py`：合併不同 `pop_pct` 並取平均值 | **KILLED**（D-42 原始值斷言失敗） |
| M7 | `results.py`：移除 `st.caption(T.TX_CONF_HORIZON)` | **KILLED**（AC(4) 斷言失敗） |
| M8 | `results.py`：`target_gpx` 路線亦顯示 `TX_CONF_OSM` | **KILLED**（AC(5) 斷言失敗） |
| M9 | `results.py`：高降雨機率 caption 去掉 `TX_WX_HIGH_NOTE` 第二句 | **KILLED**（AC(3) 斷言失敗） |
| M10 | 純「警特報」字串與「它不是預報。它是警特報。」對照 CL-CONF-8 正則 | **KILLED**（三處掃描皆判定失敗） |
| M11 | 將「警特報」拆分為 `"警" + "特報"` 驗證靜態 AST 與執行期差異 | 已確認純靜態常數掃描看不到拆分，執行期評估可抓到；實際 `texts.py` 經 AST 確認為單一完整常數 |
| M12 | 將 CL-CONF-9 第 7 對的 `old` 與 `new` 同時加上 `def test_r40_2_no_forbidden_wording():\n` | 確認 R-41-1 守衛本身不攔截（還原 SHA-256 仍相符），但 `test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` **KILLED** |

## 3. §6.4 AC (1)–(10) 與 D-42 逐項核對

| AC | 核對結果 | 證據（檔案：行號／檢查） |
| --- | --- | --- |
| AC(1) | **PASS** | `app/mtc_app/results.py:429-525`、`texts.py:424-447`：`WEATHER_GROUPS` 依 `in_rule3_range` 分兩組（來回「去程」／「回程（規則 3 的範圍：折返點之後的全部回程）」；單向「規則 3 的範圍以外」／「最後 20%（規則 3 的範圍）」）；`weather_row` 逐格格式化，`null` 顯示 `UNKNOWN`（時段長度、抵達時段為「—」），從不顯示「低降雨機率」。`tests/test_app_weather.py:97-143, 165-174, 265-346, 628-640` 以通過 `validate_plan_response` 的單向與來回合成 PlanResult 逐格驗證；C-7 基準與 M1、M2 確認；AppTest 執行由事件 366 派工者完整套件 `17084 passed` 佐證 |
| AC(2) | **PASS** | `results.py:435-452`：`weather_runs` 僅在 `seg_index` 相鄰、`in_rule3_range` 相同且 `_WX_SAME`（`forecast_period_start`、`forecast_period_end`、`forecast_resolution_h`、`pop_pct`、`pop_class`）原始值全部相等時合併，符合 D-42 原始值規則（不取平均或最大值）。`test_app_weather.py:349-370`（C-1 通過）與 M3–M6 確認 |
| AC(3) | **PASS** | `results.py:514-522`、`texts.py:443-447`：去程（`trip_type == "round_trip"` 且 `in_rule3_range is False`）有 `HIGH_ALERT` 才顯示 `st.warning(md(TX_OUTBOUND_HIGH_RAIN))`；有任一 `HIGH_ALERT` 列則於表格下方顯示黃色 badge「高降雨機率提醒」與區段，並顯示兩句 caption（`TX_WX_HIGH_CAPTION + TX_WX_HIGH_NOTE`），其中第二句與 `app/ui0_texts.py:178` 逐字相同（含「不是氣象署的警特報」）。`test_app_weather.py:380-421, 457-461`、C-1、C-6、C-7 與 M9 確認 |
| AC(4) | **PASS** | `results.py:505-507, 523-525`、`texts.py:451-452`：`weather` 空時僅顯示 `TX_APP_WEATHER_NONE` 並提前返回（無表、無 `TX_CONF_HORIZON`）；非空時，有任一非 null `pop_pct` 顯示 `TX_FORECAST_PERIOD_NOTE`，且不論是否有降雨機率一律顯示 `TX_CONF_HORIZON`（逐字等於 DD-CONF-18）。`test_app_weather.py:426-461`、C-1、C-7 與 M7 確認 |
| AC(5) | **PASS** | `results.py:252-256`、`texts.py:453-455`：`render_route_block` 僅在 `route["route_source"] == "routing"` 時於區塊最後顯示 `st.caption(T.TX_CONF_OSM)`，兩個連結 `https://www.openstreetmap.org/copyright` 與 `https://www.openstreetmap.org/fixthemap` 與 DD-CONF-18 逐字相同；`target_gpx` 與 `trip` 路線不顯示。`test_app_weather.py:466-483`、C-1、C-7 與 M8 確認 |
| AC(6) | **PASS**（AppTest 由事件 366 佐證） | `results.py:505-507` 維持示範空天氣行為；`test_app_weather.py:511-537` 涵蓋全部 17 個示範情境與正式入口不可規劃之斷言；AppTest 在本沙箱 NOT RUN，由派工者於 `ccae591` 的完整套件 `17084 passed`（Run 7 事件 366）佐證 |
| AC(7) | **PASS** | `test_app_weather.py:542-625`、`test_app_page.py:1306-1315, 1502-1512`、`test_app_results.py:1339-1347`：涵蓋 `P90`、「百分位」、「警特報」僅限否定句、「Google Maps」、「已驗證」、「一週」；C-1、C-3、C-6、M10 確認 |
| AC(8) | **PASS** | `tests/test_app_results.py:552-553`：將原幾近恆真斷言改為 `assert explanation["planner_text"] and explanation["planner_text"] != explanation["text"]` 並附註解引用 TI-APP-TEST-1／CONF-4 AC(8)；已逐項列於 `worklog/issue-85.md` §6 |
| AC(9) | **PASS**（AppTest 由事件 366 佐證） | `app/mtc_app/page.py:322-334` 將 `render_plan_result`（含 `render_trip_plan` → `render_weather`）包於 ER-1 `try/except Exception`，例外時清空 `route_area`、呼叫 `S.clear_result()`、只顯示 `TX_APP_INTERNAL` 與兩個 `TX_APP_IDLE`；`results.py` 無任何 `try/except`（C-6 確認）；`test_app_weather.py:645-695` 注入 `weather_row`/`weather_runs`/`weather_groups` 例外並測非法 segment。AppTest 執行由事件 366 完整套件佐證 |
| AC(10) | **PASS** | Worklog §7.2（M1–M15）與 §12.3（A、B1–B5、C）涵蓋契約要求之三類突變；本審查獨立執行 M1–M12（§2.3）全部確認有效 |

## 4. CL-CONF-8 與 CL-CONF-9 §3 五項核對

1. **新掃描規則與 record、`check_wording` 一致**：`tests/test_app_page.py:1306-1315`、`tests/test_app_page.py:1502-1512`、`tests/test_app_results.py:1339-1347` 三個函式本體皆採用 `assert "警特報" not in re.sub(r"不是[^。]*警特報", "", text)`，其餘禁用詞維持子字串禁止，`test_r40_2_no_forbidden_wording` 保留 `UI0_WORDING` 與原有第 1510–1511 行之 `"不是氣象署的警特報"` 檢查；與 `decision-20261203-issue85-qda.md` §3 及 `test_app_e2e.py:430-439` 一致。自我檢查測試位於 `tests/test_app_weather.py:564-585`（C-1 通過）。
2. **共用 `FORBIDDEN_WORDING` 未改**：`tests/test_app_page.py:1302-1303` 與 `tests/test_app_results.py:1335-1336` 皆仍含 `"警特報"`，未放寬；`test_e7_the_screens_have_no_forbidden_wording`（`tests/test_app_results.py:1349-1353`）未改。
3. **無拆分字串或執行期組合規避掃描**：C-6 以 AST 確認 `app/mtc_app/texts.py:447` 的 `TX_WX_HIGH_NOTE` 為單一完整字串常數，位元組等於 `ui0_texts.HIGH_RAIN_CLASSIFICATION_NOTE`，且 `texts.py` 與 `results.py` 無任何拆分片段。
4. **CL-CONF-9 追加之 2 對與新起始行嚴格位於函式本體內，原 5 對／5 起始行位元不變**：`tests/test_app_results.py:1102-1141` 共 7 對，前 5 對與既有 APP-2／CL-APP-14／CL-APP-22／CL-ING-7 相符，後 2 對對應 `test_e7_no_forbidden_wording_in_the_page_texts` 與 `test_r40_2_no_forbidden_wording`；第 1155 行期望起始行為 `[321, 511, 1045, 1160, 1307, 1310, 1448, 1496, 1499]`。C-3 與 C-6 實測還原後 SHA-256 等於 `APP2_PAGE_TEST_SHA256`，且 4 個新起始行嚴格落在 APP-2 原函式本體（`1306–1311`、`1495–1501`，不含 `def` 行）內；`test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` 通過並可攔截 M12。
5. **`APP2_PAGE_TEST_SHA256` 與守衛函式本體、名稱未改**：`tests/test_app_results.py:1101` 仍為 `"7ffad655527add0f7e905c7e44e9056f58f1c7b1a124f52909cd87670515ba98"`；`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（第 1144–1155 行，僅更新第 1155 行起始行清單）與 `test_r41_1_the_page_test_still_passes_in_full`（第 1158–1162 行）本體與名稱未改；第 1100 行依 CL-CONF-9 追加一句註解。Worklog §6、§11.2、§12.2 已逐一列出 `tests/test_app_results.py` 的全部既有修改位置（第 552 行、兩處 RS-14 註解、CL-CONF-8 掃描、CL-CONF-9 兩常數與註解）。（註：精確 commit-level `git diff` 範圍確認列於 §6 NV-1，由派工者補驗。）

## 5. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-3（實驗與宣稱的誠信）**：已核對。≥70% 規則僅以否定句（「不是氣象署的警特報」）說明，從未稱為官方警特報；`TX_CONF_HORIZON` 明確陳述預報涵蓋時段限制及超出時段為 UNKNOWN 不表示不會下雨；新文字與測試均不含 `P90`、百分位、Google Maps、已驗證、一週等禁用宣稱；示範資料維持模擬標示；worklog 未虛構完整套件結果（明記 NOT RUN by Executor）。
- **H-4（決策關卡的 fail-closed 語義）**：已核對。`pop_pct`／`pop_class`／`forecast_period_*` 為 `null` 時顯示 `UNKNOWN`（從不顯示「低降雨機率」或 `0%`）；非法 `pop_class`、不一致的 `pop_pct`/`pop_class`、非 bool `in_rule3_range`、非正整數 `forecast_resolution_h`、錯序 `seg_index`、未知 `trip_type` 皆 raise，並由 `page.py` ER-1 清除部分結果、僅顯示 `TX_APP_INTERNAL`。
- 未發現涉及未標示之 H-1 或 H-2 路徑（無憑證、無網路、無私有資料讀取；測試全用合成資料）。

## 6. Findings 與 NOT VERIFIED 項目

### 6.1 Findings

**無**（Blocking: 0；Non-blocking: 0；Routing signals: 0）。

### 6.2 NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態與原因 | Required Authority / 補充證據 |
| --- | --- | --- | --- |
| NV-1 | `54d904e` 與 `ccae591` 之 `git diff` 檔案清單範圍（確認未觸及 `src/`、`app/mtc_app/backend.py`、`page.py`、`session.py`、`app/mtc_demo/`、`docs/ui/`、`prototype/` 與 D-39 凍結檔，以及 `tests/test_app_results.py` 無授權外修改）與私有資料 gate（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0） | **NOT VERIFIED by Reviewer**：agy 沙箱無法存取工作樹外之父 `.git` 目錄（`fatal: not a git repository: …/.git/worktrees/ag85r1`） | **Orchestrator / 派工者**於主環境補驗並記入 run record |
| NV-2 | AppTest 測試（`tests/test_app_weather.py` 之 AppTest 案例、`tests/test_app_page.py`、`tests/test_app_results.py`、`tests/test_ing_integration.py`）與完整 pytest 套件 | **NOT RUN by Reviewer**：agy 沙箱封鎖 loopback（AppTest 無法執行）且完整套件在沙箱內曾停住 | 已由派工者於乾淨 worktree `fs85`（`ccae591`）執行完整套件 **`17084 passed`**（Run 7 事件 366，exit 0）提供證據 |
| NV-3 | 本次 R1 派工之 binding 證據 | **NOT VERIFIED by Reviewer**：依 Bindings §3.3 (3) 與 §3.6 由派工者於本審查結束後核對並記入 run record | **Orchestrator / 派工者** |
| NV-4 | 真實私有騎乘資料、真實預報快照在介面上的實際呈現 | **NOT VERIFIED**：CONF-4 僅涵蓋合成資料；私有資料屬 RB-7 | **acceptor**（RB-7，W-LIVE-2） |

Verdict: PASS
