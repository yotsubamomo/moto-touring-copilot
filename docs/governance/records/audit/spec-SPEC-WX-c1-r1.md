# Spec Integration Audit Record — SPEC-WX v1, Cycle 1, R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-WX v1（`docs/governance/records/decisions/derivation-spec-wx.md` §1–§16，含 DD-WX-1～DD-WX-13、§6.0、WX-1～WX-5、§7 Lightweight 項目、§9 SWX-AC1～AC6、§15 CL-WX-1～CL-WX-16、§16 SWX-AC7～AC14 與 SIA 指示 D1～D9）→ GitHub Issues #64（WX-1）、#65（WX-2）、#66（WX-3）、#67（WX-4）、#68（WX-5），以及 Lightweight 項目 W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT |
| 受審 Subject | detached HEAD `157e4346dfe685a863c657d24ae12af795587268`（專用 git worktree）；BASE `7519dff`（SPEC-E2 第一階段凍結 commit） |
| Audit 種類 | **Spec Integration Audit of SPEC-WX v1, R1, cycle 1**（非 Ticket audit；不重開已結案之 Ticket finding） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Bindings m8／m9） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 248 |
| 涉及高風險類別 | **H-2**（位置與私有資料保護）、**H-3**（陳述誠信與 E2 公平性）、**H-4**（fail-closed 語義） |
| 日期 | 2026-11-28 |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查於全新 agy conversation（以 `--new-project` 啟動）中獨立執行，未繼承 Executor 或 Orchestrator 對話脈絡，亦未將 Executor worklog 敘述視為證據；所有結論皆由本審查者直接檢視追蹤檔案、`git diff`、`git log`、目標測試、整合實跑與獨立突變驗證而得。
2. **Verifiable binding**：依 Bindings m8（`run-20261127-oc1-run7.md` 事件 30 生效；m9 事件 62 生效），agy 為 preferred `primary_reviewer`（O-7）。本次派工（Run 7 事件 248）之 session-level binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record；**本審查者記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查於專用 git worktree 內自行讀取原始碼、測試、契約與紀錄，執行 `git diff`／`git archive`、AST 與 `python -I` 匯入邊界核對、前景目標測試、合成端到端鏈與獨立突變測試。本 worktree 不含 `data/` 與 `.env`；未存取任何 worktree 以外之專案路徑（僅使用 agy 自身 scratch 目錄作為 pytest `--basetemp`、驗證腳本與突變複本位置），未連網、未呼叫任何 API／GitHub，亦未直接執行 `experiments/` 腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/spec-SPEC-WX-c1-r1.md` 由本 `primary_reviewer` 親自寫入，為本 worktree 中唯一新增之檔案，未修改、暫存或提交任何其他檔案。

### (b) 實際 Model 與 Model Diversity（治理 §2.2、§4.6）

- **Executor**：依 `docs/governance/records/run/run-20261127-oc1-run7.md` §6 與 §8.1，SPEC-WX 全部 5 張 Ticket（#64–#68）與 2 項 Lightweight 項目（W-RTE-TOWN-FETCH、W-RTE-TOWN-CONVERT）之 Executor 均為 `claude-opus-5-5`／`high`（binding 核對屬派工者紀錄，不在本審範圍）。
- **Primary Independent Reviewer（本次）**：agy **Gemini 4 Neon (Medium)**（session-level binding 證據待派工者於 Run 7 事件 248 後續紀錄核對）。
- **Model Diversity 聲明**：**no model diversity claim**（本次派工之 binding 證據尚未由派工者完成事後核對，本 record 不主張 model diversity）。

---

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| Subject 與 Private-data gate | `git rev-parse HEAD`；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | HEAD `157e4346dfe685a863c657d24ae12af795587268`；私有資料追蹤數 **0** |
| 目標測試（第 1 輪，前景） | `python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>\pytest_1 tests/test_routes_towns.py tests/test_routes_boundary_import.py tests/test_plan_wx.py tests/test_planner_wx.py tests/test_planner_weather.py tests/test_planner_rule3_provider.py tests/test_e2_bank.py tests/test_e2_runner.py` | **1588 passed in 71.29s (0:01:11)**（exit 0；依工具限制使用 `-p no:cacheprovider --basetemp=<agy scratch>`） |
| 目標測試（第 2 輪 `-rxX`，前景） | 同上 8 檔加 `-rxX`（`--basetemp=<agy scratch>\pytest_2`） | **1588 passed in 71.42s (0:01:11)**（exit 0；0 skipped / 0 xfailed / 0 xpassed） |
| 額外 E2 工具測試（SWX-AC5） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy scratch>\pytest_groups tests/test_e2_groups.py` | **146 passed in 3.90s**（exit 0） |
| `xfail`／`skip` 標記掃描 | 以正則掃描上述 8 個目標測試檔之 `pytest.mark.(skip\|skipif\|xfail)` 與 `pytest.(skip\|xfail)(` | **0 筆**（全部為 `[]`） |
| 完整測試套件（D8） | 未由本審查者執行（agy shell 執行完整套件或 `tests/test_app_*.py` 會停滯，見 Run 6 事件 35、Run 7 事件 23、212） | **NOT RUN by Reviewer**；由派工者於 LF worktree 執行並記於 run record 事件 246（`pt68`，HEAD `1ba749b`：`15785 passed`，478 s）；`1ba749b..157e434` 無任何程式或測試變更（僅紀錄） |
| EF-6 差異與 R-S1／FM-6 凍結核對（D5） | `git diff --name-only 7519dff 157e434 -- src/moto_copilot experiments/e2`；規則 T SHA-256；`contracts.freeze_manifest.manifest_violations` 與 `verify_code_fingerprint` | 共 22 檔（16 檔屬 SPEC-WX、5 檔屬已接受 SPEC-SRC、1 檔屬 W-E2-VOCAB）；R-S1 7 檔雜湊全數相符；`contracts/`、`experiments/freeze/`、`E1-AP-v1`、`docs/requirement/`、`docs/spec/`、`DESIGN.md`、`README.md` 零差異；FM-6 `manifest_violations: []`、`verify_code_fingerprint: None`（通過） |
| R-S9 送給模型內容比對（D5、SWX-AC13） | 以 `git -c core.autocrlf=false archive` 匯出 `7519dff` 與 `157e434` 之 `src` 與 `experiments/e2` 至 scratch 獨立目錄，於 `python -I` 匯入 `moto_copilot.planner.llm.prompts`、`prompts`、`tools` 比對 SHA-256 | 3 個產品 system prompt、3 個 `*_OUTPUT_SCHEMA`、A1／A2 system 文字與 `TI`、`compose_system(A1/A2)`、T1–T6 工具定義 **100% 相同**；`TOOL_NAMES` 僅於末尾新增 `get_weather`（T7），`RESERVED_TOOLS` 由 `['T7', 'T8']` 改為 `['T8']` |
| 匯入邊界核對（D4） | AST 掃描 `validator/rule3.py` 與 `validator/*.py`；`python -I` 核對 `planner.weather`、`bank`、`oracle`、`tools` 之 `sys.modules` 閉包 | `validator/rule3.py` 僅標準庫（`__future__`, `fractions`, `math`, `typing`）；`validator`→`planner` 為 `[]`；`planner.weather` 與 `tools` 對 CL-WX-6 (3) 12 項禁止清單命中 **0**；`bank` 與 `oracle` 僅載入 `moto_copilot.contracts*`（5 模組） |
| 合成整合鏈與 `county` 拒絕實跑（D3、SWX-AC2/AC3/AC7/AC8） | 於 scratch 執行 `verify_d3_d7.py` | 合成路線→`segment_route`→`map_segments`→`build_rule3_input`→`evaluate_round`（PASS／FAIL／AREA_UNMAPPED／ETA_UNKNOWN，其中 R3==R1==R2 逐字相同）→`validate_plan_response` 通過；A3 `product_rule3_input` 與 A2 T7 `get_weather` 4 段完全相同；`dusk_county_names`+`dusk_for_route`→Rule 1 通過；`county` 快照在 5 條路徑全數拒絕 |
| 隱私掃描（D7、SWX-AC14） | 搜尋 PlanResult、T7 輸出、`repr` 之合成座標／鄉鎮代號／名稱；正則掃描 13 份 worklog 與 audit records 之台灣經緯度樣式（`≥3` 位小數） | 輸出與 `repr` 洩漏 **0 筆**；13 份紀錄之台灣座標命中 **0 筆** |
| 獨立整合層級突變測試（scratch 複本） | 以 `git -c core.autocrlf=false archive HEAD` 匯出至 `<agy scratch>\mut_wx_repo`，植入 6 項跨 Ticket 突變（先驗 BASE=PASS，再驗 MUT） | **6 / 6 全部 KILLED**（詳見 §5） |

---

## 3. 治理 §4.7 五項審查範圍逐項結論

### 範圍 1：跨 Ticket Invariants
- **結論：PASS**。
- **證據**：
  - **H-2（隱私與位置保護）**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 **0**；`SegmentTowns` 依 CL-WX-7 僅保留契約 2 路段端點供 `matches` 核對，不出現在 `repr`、錯誤訊息、WeatherSegment、RuleResult、Evidence、PlanResult 或 A2 T7 輸出；T7 輸出經 `groups.py:223` `outgoing_problem` 檢查且不含鄉鎮／縣市／座標／檔名；`EV-DUSK` 縣市名稱依 CL-WX-5 (6) 允許。
  - **H-3（陳述誠信與 E2 公平性）**：`plan/texts.py` DD-WX-13 固定文字逐字一致（`R3_ALERT_IN_RANGE` 明示為本專題自訂分類、非氣象署警特報）；R-S1 凍結檔、FM-6 16 檔與 R-S9 送給模型內容（除 T7 外）皆不變；A2 與 A3 共用凍結資料檔 `weather`；模擬預報須標示 `simulated: True`（NFR5）。
  - **H-4（Fail-closed 語義）**：`county` 快照在產品與 E2 全路徑拒絕（DD-SRC-5／DD-WX-9）；`SegmentTowns` 與路線不符拒絕（DD-WX-7）；缺值／對應失敗／超出涵蓋／ETA 未知一律回傳 `null` 與 `UNKNOWN`，不補 `LOW` 或 `PASS`；交叉核對（範圍、狀態、抵達時間）不一致即拒絕候選；`check_weather` 在任何 transport 呼叫前擋下缺漏或無效 `weather`（CL-WX-16）。
  - **模組邊界**：`validator/rule3.py` 僅標準庫且未改動；`validator` 不匯入 `planner`；`bank.py` 與 `oracle.py` 僅匯入 `moto_copilot.contracts*`；`planner/weather.py` 與 `tools.py` 閉包不含 `validator`、`planner.llm` 或網路模組。

### 範圍 2：Spec-level AC Coverage（SWX-AC1～SWX-AC14）

| AC | 判定 | 證據 |
| --- | --- | --- |
| **SWX-AC1** | **Covered** | WX-1（#64，`362e6eb`，`issue-64-c1-r1.md` PASS）、WX-2（#65，`8f7c3ef`，`issue-65-c1-r1.md` PASS）、WX-3（#66，`fe940a4`，`issue-66-c1-r1.md` PASS）、WX-4（#67，`4a70acd`+`ad040dc` CL-WX-14 correction，`issue-67-c1-r1.md` PASS，R1-67-01 Low accept-as-is）、WX-5（#68，`cb07ce9`，`issue-68-c1-r1.md` PASS，R1-68-01 Low accept-as-is）全數依 orch-default §7 P1–P8 結案（`run-20261127-oc1-run7.md` §8.1）。 |
| **SWX-AC2** | **Covered** | D3 合成鏈實跑通過：合成路線 → `segment_route` → `map_segments` → `build_rule3_input` → `evaluate_round`／`start_plan` 通過 `validate_weather_segments`、`validate_plan_response` 與 WX-3 交叉核對；同一凍結輸入經 WX-5 `product_rule3_input` 與 A2 T7 `Toolbox.run("get_weather", ...)` 4 段逐段值完全一致；`tests/test_e2_runner.py`（WX-5 AC(2) 合成端到端）全數通過（§16.1 讀法：僅限合成資料）。 |
| **SWX-AC3** | **Covered** | DD-SRC-5／DD-WX-9 實測驗證：`county` 快照於 `planner/weather.py:180-181`（`segment_weather`）、`planner/rule3_provider.py:97-102`（`build_rule3_input`）、`experiments/e2/bank.py`（`_weather_violations` 回傳 `'weather.snapshot.level is not township (DD-WX-9, DD-SRC-5)'`）、`experiments/e2/tools.py`（`weather_inputs`）與 `experiments/e2/runner.py`（`check_weather` 拋 `RunnerRefused("weather")`）全數拒絕；突變 `M4` KILLED。 |
| **SWX-AC4** | **Covered** | 依 §16.1 讀法（§4 第 4 項清單加 CL-WX-14 之 `planner/types.py`、`planner/evaluate.py` 與 CL-WX-6 模組邊界）：兩個 `prompts.py`、三個設定檔（`budget.py`、`planner/llm/transport.py`、`manifest.py`）、FM-6 16 檔、`contracts/`、`validator/rule3.py` 自 `7519dff` 起位元不變；`7519dff..157e434` 之 SPEC-WX EF-6 16 檔差異全數落在清單內（詳見 §4 D5）。 |
| **SWX-AC5** | **Covered** | `tests/test_e2_bank.py`、`tests/test_e2_runner.py`、`tests/test_e2_groups.py` 全部通過（且派工者完整套件 `15785 passed` 含所有既有 E2 測試）；`python -I` 核對 `oracle.py` 匯入閉包僅含 `moto_copilot.contracts*`（不變）；`runner.check_weather` 與 `real` 清單僅接受 `product_rule3_input`（RN-6 fail closed，突變 `M5` KILLED）。 |
| **SWX-AC6** | **Covered** | DD-WX-8 隱私掃描 0 洩漏（PlanResult、T7、`repr`、錯誤訊息、13 份紀錄）；E-7 用語通過 `test_plan_wx.py`／`test_planner_wx.py`／`test_e2_groups.py`（`R3_ALERT_IN_RANGE` 明示非警特報）；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 **0**。 |
| **SWX-AC7** | **Covered** | `planner/weather.py:269-318`（`dusk_county_names`、`dusk_for_route`）經 `tests/test_planner_weather.py`（AC(9)–(11)）與 D3 實跑驗證：邊界兩縣市取最早（`17:21:05`）、任一缺值為 UNKNOWN、對應失敗回傳 `()` → `NO_SOURCE` → `evaluate_round` 規則 1 判 `UNKNOWN (R1_DUSK_UNAVAILABLE)` 而非 PASS。 |
| **SWX-AC8** | **Covered** | `planner/types.py:844,857-864`、`planner/evaluate.py:631-639,728`、`planner/rule3_provider.py:221-224` 經 D3 實跑、`tests/test_planner_rule3_provider.py`（K-4）與突變 `M1` KILLED 驗證：ETA 未知時規則 3 文字與規則 1、2 逐字相同；細節為 `None` 時拒絕；既有 `Rule3Context` 7 參數建構不變。 |
| **SWX-AC9** | **Covered** | `plan/schema.py:245-272`、`plan/tables.py:101,135`、`plan/validate.py:772-836`、`planner/evaluate.py:647-675`、`planner/rule3_provider.py:154-165` 經 `tests/test_plan_wx.py`、`tests/test_planner_wx.py`、`tests/test_planner_rule3_provider.py` 與突變 `M2` KILLED 驗證：WeatherSegment 10 欄與 V-17～V-20、`R3_AREA_UNMAPPED` 與 `EV-AREA`、交叉核對不一致不輸出候選、`EV-AREA` 僅接受 `snapshot`。 |
| **SWX-AC10** | **Covered** | `routes/boundary_import.py`（574 行）與 `tests/test_routes_boundary_import.py`（166 passed）驗證 CL-WX-1～4、CL-WX-11～13：僅讀一組 `TOWN_MOI_[0-9]{7}` 並記其他組於 `source.ignored_layers`、`TOWNCODE`/`COUNTYCODE` 8／5 碼語法與前綴、`.cpg` 僅接受 UTF-8（無預設）、`.prj` 地理座標 TWD97、座標僅限經緯度範圍（`-180..180`/`-90..90`）、`raw_sha256` 由輸入位元組計算、`source` 字串原樣寫出。 |
| **SWX-AC11** | **Covered（限追蹤紀錄範圍；repo 外原檔重算 NOT VERIFIED）** | 核對 `worklog/20261128-rte-town-fetch.md`、`worklog/20261128-rte-town-convert.md` 與 `audit/20261128-rte-town-convert-c1-r1.md`（PASS）：下載檔 SHA-256 `c5dc6c0f…d9dd`（12,801,023 bytes）與快照 `town-areas-20261128.json` SHA-256 `4cb2270d…fb77`（45,376,997 bytes，repo 外）前後一致；CL-WX-1 (4)（2,892 頂點皆在鄉鎮內，失敗 0）、CL-WX-2 (4)(a)–(c)（語法 368/368、縣市 22/22、南投縣鄉鎮 13/13 含仁愛鄉）、CL-WX-4 (4)（外框 114.3～124.6 / 10.3～26.4）、CL-WX-5 (4)（22/22 相同）、CL-WX-12 (3)（一對一違反 0）均有完整計數與成立紀錄；無禁止座標／代號／名稱。repo 外 `../src-boundary-raw/` 雜湊重算記為 **NOT VERIFIED（dispatcher）**。 |
| **SWX-AC12** | **Covered** | `experiments/e2/tools.py:110-122,193-198`、`bank.py:63-79,1041-1097`、`runner.py:809-834,917-925`、`run_e2.py:56` 經測試、AST、`python -I` 與突變 `M5`/`M6` 驗證：T7 僅由 `tools.py` 加入、`RESERVED_TOOLS == ("T8",)`、`bank.py` 僅標準庫與 `contracts`、`check_weather` 於任何 transport 呼叫前、`real` 清單僅接受 `product_rule3_input`、Oracle 匯入閉包不變。 |
| **SWX-AC13** | **Covered** | D5 核對通過：兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/manifest.py` 自 `7519dff` 起位元不變；`7519dff..157e434` 之 SPEC-WX EF-6 16 檔差異全數對應 WX-1～WX-5；`git archive` + `python -I` 執行 R-S9 比對確認 3 個產品 system prompt、3 個 `*_OUTPUT_SCHEMA`、A1／A2 system 文字與 `TI`、T1–T6 工具定義全數相同，僅新增 T7。 |
| **SWX-AC14** | **Covered** | D7 與 `tests/test_routes_towns.py`、`test_planner_weather.py`、`test_planner_rule3_provider.py`、`test_e2_groups.py` 及突變 `M6` KILLED 驗證：WeatherSegment、RuleResult、Evidence、T7 輸出、錯誤訊息、`repr` 與 log 均無座標、鄉鎮或縣市（`EV-DUSK` 縣市名稱依 CL-WX-5 (6) 允許）；`SegmentTowns` 僅保留契約 2 端點供 `matches` 核對（CL-WX-7）。 |

- **OC-1 Acceptance Boundary 分配核對（§8）**：SPEC-WX 分配部分為 AB-5（依抵達時段查鄉鎮預報之產品判定與逐段天氣）、AB-7（規則 3 產品判定與原因代碼；`validator` 不匯入 `planner`）、AB-10（NFR2／NFR4／NFR5 模組部分）、AB-11（A3 規則 3 提供者與 A2 T7 接線）、AB-13（本 Spec pytest、SIA closure、DA phase acceptance）。上述 OC-1 AB 均**不於本 SIA 記為 PASS**（尚缺真實預報端到端、UI 接線 W-APP-WX、知識庫與第二階段凍結等）。

### 範圍 3：整合行為
- **結論：PASS**。
- **證據**：D3 合成整合實跑、1588 個目標測試 + 146 個 `test_e2_groups.py` 測試及 6/6 跨模組突變擊殺，證實 `routes.boundary_import` → `routes.towns` → `planner.weather`／`planner.rule3_provider` → `plan`／`planner.evaluate`／`planner.run` → `experiments/e2/{bank,tools,runner,run_e2}` 整合介面一致、資料型別與 fail-closed 傳遞正確、無循環或越權匯入。

### 範圍 4：最終 Subject 的 Verification / Audit Coverage（治理 §3.8）
- **結論：PASS（搭配派工者補充證據）**。
- **證據**：全部 5 張 Ticket（#64–#68）與有高風險類別之 Lightweight 項目（W-RTE-TOWN-CONVERT）之 audit records 均為 `Verdict: PASS`；W-RTE-TOWN-FETCH 依 policy 未要求 independent audit 且具完整 worklog（`20261128-rte-town-fetch.md`）。本審查者執行目標 8 檔兩輪皆 `1588 passed` + `test_e2_groups.py` `146 passed` 與 6/6 獨立突變擊殺；派工者於 LF worktree 執行完整套件 `15785 passed`（事件 246，`1ba749b`，其後無程式變更）。

### 範圍 5：Traceability 與 Outcome Contract Boundary 符合性
- **結論：PASS（1 項 Low non-blocking 行政同步落差 `SIA-WX-01`）**。
- **證據**：OC-1 → `derivation-spec-wx.md`（§1–§16，CL-WX-1～16）→ Issues #64–#68（run record §4 建立雜湊）→ commits → worklogs → audit records 追溯鏈完整；全案落在 OC-1 boundary 內（屬 D-9 項目，未新增 Must、未恢復 Scope Reduction、未修改契約 2 或 accepted 語義）。
- **最後一份未結 Spec 核對（治理 §4.7）**：OC-1 尚有未結工作（如 W-APP-WX、G-KB、第二階段 E2 凍結與執行、W-DOC-FINAL），故 SPEC-WX **不是** OC-1 最後一份未結 Spec，無須於本次 SIA 進行 OC-1 整體 acceptance boundary 總涵蓋核對。

---

## 4. Design Authority SIA 指示 D1～D9 逐項結果（§16.4）

| 指示 | 結果 | 證據 |
| --- | --- | --- |
| **D1** | **PASS** | 核對 `run-20261127-oc1-run7.md` §8.1 與 5 份 Ticket audit records（`issue-64-c1-r1.md`～`issue-68-c1-r1.md`）：#64～#68（含 #67 CL-WX-14 correction `ad040dc` 與範圍擴大）均以 PASS 結案；R1-67-01、R1-68-01 均已 accept-as-is 記為 tracked item；未重開既有 Ticket finding。 |
| **D2** | **PASS** | 逐條核對 CL-WX-1～CL-WX-16：程式行為類（CL-WX-1 (1)-(2)、CL-WX-2 (1)-(2)、CL-WX-3 `source` 參數、CL-WX-4 (1)-(4)、CL-WX-5 (1)-(3)、CL-WX-6、CL-WX-7、CL-WX-8～10、CL-WX-11、CL-WX-13、CL-WX-14 K-1～K-4、CL-WX-15、CL-WX-16）均在最終 subject `157e434` 上成立並經測試／突變驗證；紀錄類（CL-WX-1 (4)、CL-WX-2 (4)(a)-(d)、CL-WX-4 (4)、CL-WX-5 (4)、CL-WX-12 (1)-(4)）均於 `20261128-rte-town-convert.md` 與 `20261128-rte-town-convert-c1-r1.md` 存在且一致。 |
| **D3** | **PASS** | 於 scratch 實跑完整合成鏈：`segment_route` → `map_segments` → `build_rule3_input` → `evaluate_round`（PASS、FAIL、`AREA_UNMAPPED`、`ETA_UNKNOWN` 且 R3==R1==R2 逐字相同）→ `validate_plan_response`（44 candidates 通過）；同輸入經 `product_rule3_input` 與 A2 T7 `get_weather` 4 段完全相同；`dusk_county_names` + `dusk_for_route` → `evaluate_round` 規則 1 通過（邊界取最早、未對應回 `NO_SOURCE` → `R1_DUSK_UNAVAILABLE`）。 |
| **D4** | **PASS** | `validator/rule3.py` 僅標準庫；`validator` 不匯入 `planner`；`planner/weather.py` 與 `tools.py` 閉包不含 CL-WX-6 (3) 12 項禁止模組；`bank.py` 與 `oracle.py` 閉包僅含 `moto_copilot.contracts*`（不變）；`experiments/e2_data/town_oracle.py` 不在判定內。 |
| **D5** | **PASS** | `git diff --name-only 7519dff 157e434 -- src/moto_copilot experiments/e2` 共 22 檔：<br>**SPEC-WX（16 檔，全數對應已結案 Ticket）**：`routes/towns.py`（#64）、`routes/boundary_import.py`（#65）、`plan/{schema,tables,texts,validate}.py`、`planner/run.py`、`validator/results.py`（#66）、`planner/{types,evaluate}.py`（#66、#67 CL-WX-14）、`planner/{weather,rule3_provider}.py`（#67）、`experiments/e2/{bank,runner,run_e2,tools}.py`（#68）。<br>**SPEC-SRC（5 檔，已接受，僅列出不判定）**：`sources/{cwa,dusk,forecast,stations}.py`、`sources/snapshots/stations-cpc-20261128.json`。<br>**Stage-2 資料（1 檔，範圍外，僅列出不判定）**：`experiments/e2/bank/E2-VOCAB-v1.json`（W-E2-VOCAB）。<br>`git archive` + `python -I` R-S9 比對全部 12 項提示／輸出 Schema 與 T1–T6 雜湊 100% 相同，僅新增 T7。 |
| **D6** | **PASS（追蹤紀錄）；repo 外原檔重算 NOT VERIFIED（dispatcher）** | 依 `20261128-rte-town-fetch.md`、`20261128-rte-town-convert.md` 與 `20261128-rte-town-convert-c1-r1.md` 核對 SWX-AC11 一致。因 `../src-boundary-raw/` 位於 worktree 之外且環境禁止存取，原始 ZIP 與輸出快照雜湊重算記為 **NOT VERIFIED（required authority: dispatcher）**。 |
| **D7** | **PASS** | PlanResult、T7 輸出與 `repr` 搜尋合成座標／鄉鎮代號／名稱命中 0 筆；正則掃描 13 份 worklogs 與 audit records 台灣經緯度樣式命中 0 筆（僅 `20261128-rte-town-convert.md` 含 CL-WX-4 (4) 要求之 0.1 度國土外框）。 |
| **D8** | **NOT RUN by Reviewer（由派工者證據補足）** | 因 agy shell 執行完整套件或 `tests/test_app_*.py` 會停滯（Run 6 事件 35、Run 7 事件 23、212），本審查者未執行完整套件；派工者於 LF worktree 執行 `15785 passed`（事件 246，`pt68`，`1ba749b`），其後無程式或測試變更。本審查者前景執行目標 8 檔兩輪均 `1588 passed` + `test_e2_groups.py` `146 passed`。 |
| **D9** | **PASS** | §16.3 所列全數已知不涵蓋項目（E2 真實資料結果、W-E2-WX/DATA/TOWN/BANK/FREEZE、CL-S2-8／CL-S2-9、產品真實預報／真實路線端到端、Live Mode、W-APP-WX／AB-1／AB-5 PASS、100 m／200 m／1 m 參數驗證、南投縣以外 21 縣市鄉鎮代號核對、`Town_Majia_Sanhe` 合併與否 TI-WX-LAYER、快照進 git 與否 TI-WX-GIT、真實界線檔耗時、預報可判定期間 TI-SRC-HORIZON、降雨機率準確度與門檻合適性）**均未記為已涵蓋**，維持 NOT VERIFIED，未以合成結果代替真實資料主張。 |

---

## 5. 獨立整合層級突變測試（`<agy scratch>\mut_wx_repo`）

以 `git -c core.autocrlf=false archive HEAD` 匯出至 agy scratch 目錄（不觸及 worktree），每項突變皆先確認未突變基線 `BASE=PASS`，再植入突變並以 `PYTHONPATH=<mut>/src` 執行前景 `pytest -q -x`：

| ID | 跨 Ticket 邊界與突變內容 | 測試檔與篩選 | 結果 |
| --- | --- | --- | --- |
| **M1** | WX-3↔WX-4（CL-WX-14）：`planner/evaluate.py:639` 傳入 `eta_unknown_detail=None` | `tests/test_planner_rule3_provider.py -k test_k4_through_evaluate_round_rule_3_has_rule_1s_detail` | **KILLED**（`BASE=1 passed`, `MUT=1 failed`） |
| **M2** | WX-3↔WX-4（H-4）：`planner/evaluate.py:647` 跳過 `_checked_weather` 交叉核對 | `tests/test_planner_wx.py -k test_ac3_` | **KILLED**（`BASE=48 passed`, `MUT=1 failed`） |
| **M3** | WX-1↔WX-4（DD-WX-7）：`planner/rule3_provider.py:194` 跳過 `matches(...)` 路線核對 | `tests/test_planner_rule3_provider.py -k test_ac5_` | **KILLED**（`BASE=6 passed`, `MUT=1 failed`） |
| **M4** | WX-4↔WX-5（DD-SRC-5／SWX-AC3）：`planner/weather.py:180` 接受 `county` 快照 | `tests/test_planner_weather.py -k county` | **KILLED**（`BASE=14 passed`, `MUT=1 failed`） |
| **M5** | WX-4↔WX-5（CL-WX-16／RN-6）：`experiments/e2/runner.py:925` 略過 transport 前之 `check_weather` | `tests/test_e2_runner.py -k test_wx5_ac3_` | **KILLED**（`BASE=9 passed`, `MUT=1 failed`） |
| **M6** | WX-4↔WX-5（H-2／DD-WX-8）：`experiments/e2/tools.py:531` 於 T7 輸出洩漏 `"town_code": "99900001"` | `tests/test_e2_groups.py -k t7` | **KILLED**（`BASE=7 passed`, `MUT=1 failed`） |

---

## 6. Findings

### Blocking Findings
無（0 項）。

### Non-Blocking Findings

- **SIA-WX-01**（Severity: **Low**；**non-blocking**）
  - **位置與證據**：`docs/governance/records/run/run-20261127-oc1-run7.md:349`（第 5 節「Work items 與 frontier」彙總表第 22 列）。
  - **說明**：第 22 列狀態欄寫「**WX-1～WX-5（#64～#68）全部結案**（8.1）；SIA 待派」，但同列 Worklog 欄僅列 `worklog/issue-64.md`～`issue-66.md`、Audit records 欄僅列 `audit/issue-64-c1-r1.md`～`issue-66-c1-r1.md`（漏列 `issue-67`、`issue-68`），且 SIA 已於事件 248 派工。第 6 節事件紀錄與第 8.1 節已完整記載 #64–#68 的 worklog 與 audit 結案證據，本項僅為彙總表行政同步落差，不影響程式、測試或實際 audit closure。
  - **依據**：治理 §4.6（Audit traceability）。
  - **建議修正／Disposition**：本 cycle 保留（不阻擋 SPEC-WX SIA 或 phase acceptance）；於下次更新 run record（例如記錄本次 SIA 結果時）將第 5 節第 22 列同步補齊為 `issue-64`～`issue-68` 與本次 SIA record。
  - **Owner**：Orchestrator。

---

## 7. NOT VERIFIED / NOT RUN 項目

| 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- |
| 本次 SIA 派工（Run 7 事件 248）之 session-level binding 證據 | **NOT VERIFIED** | 依 Bindings §3.3 (3)，由派工者於本審查回傳後核對 log 並記入 run record | Dispatcher / Orchestrator |
| D6 repo 外公開原檔與快照重算（`../src-boundary-raw/town-boundary-7441.zip`、`town-areas-20261128.json` 與 `../cwa-probe-raw/` 回應之雜湊／計數） | **NOT VERIFIED** | 檔案位於本 git worktree 之外，依派工禁令與環境限制不可存取 | Dispatcher / Orchestrator |
| D8 完整 pytest 套件（含 `tests/test_app_*.py`）由本審查者親自執行 | **NOT RUN**（by Reviewer） | agy shell 執行完整套件或 `tests/test_app_*.py` 會停滯（Run 6 事件 35、Run 7 事件 23、212）；已由派工者於 LF worktree 執行 `15785 passed`（事件 246）補足 | Dispatcher / Orchestrator |
| §16.3 已知不涵蓋項目（E2 真實資料結果與 CL-S2-8／CL-S2-9、產品真實預報／路線端到端、Live Mode、W-APP-WX／AB-1／AB-5 PASS、100 m／200 m／1 m 參數未驗證、南投縣以外 21 縣市鄉鎮 `Geocode`、`Town_Majia_Sanhe` 語義與 TI-WX-LAYER、TI-WX-GIT、真實界線檔耗時、TI-SRC-HORIZON、降雨機率準確度與門檻合適性） | **NOT VERIFIED / NOT COVERED** | 依 §16.3 與 D9 屬 SPEC-WX 已知不涵蓋項目，本 SIA 照原樣保留，不以合成資料結果代替 | Design Authority / 後續 work items（W-E2-WX、W-E2-DATA、W-E2-BANK、W-E2-FREEZE、W-APP-WX、W-DOC-FINAL） |
| 私有騎乘資料（`data/`） | **NOT VERIFIED** | 本 worktree 不含 `data/` 且受 RB-7 禁令保護，SPEC-WX 不需要私有騎乘資料 | acceptor（RB-7） |

---

Verdict: PASS
