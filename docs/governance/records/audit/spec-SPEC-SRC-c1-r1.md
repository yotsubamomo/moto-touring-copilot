# Spec Integration Audit Record — SPEC-SRC (v1 + v2), Cycle 1, R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-SRC（v1 + v2 整體，`docs/governance/records/decisions/derivation-spec-src.md` §1–§14，含 CL-SRC-1～CL-SRC-30 與 §14 SSRC-AC5～AC14、D1～D8）→ Issues #55（SRC-1）、#56（SRC-2）、#57（SRC-3）、#60（SRC-7）、#61（SRC-4）、#62（SRC-5）、#63（SRC-6）、#69（SRC-8）、#70（SRC-9），以及 Lightweight 項目 W-SRC-PROBE、W-SRC-STATIONS、W-SRC-APIDOC、W-SRC-PROBE-2（含 TI-P2-1）、W-SRC-STATIONS-CONVERT |
| 受審 Subject | detached HEAD `784c792dcc168cb63b14e2acaa97f46930a6858b`（專用 git worktree）；BASE `7519dff`（SPEC-E2 第一階段凍結 commit） |
| Audit 種類 | **Spec Integration Audit of SPEC-SRC (v1 + v2), R1, cycle 1**（非 Ticket audit；不重開已閉合之 Ticket finding） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Bindings m9） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 236 |
| 涉及高風險類別 | **H-1**（憑證與網路）、**H-3**（實驗／技術檢查陳述與來源標記）、**H-4**（fail closed 語義） |
| 日期 | 2026-11-28 |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查於全新 agy conversation（以 `--new-project` 啟動、未帶 `--continue`／`--resume`）中進行，未繼承 Executor 或 Orchestrator 對話脈絡，亦未以 Executor 摘要取代原始檔案、diff 與測試核對。
2. **Verifiable binding**：agy 為 Bindings m8／m9 生效後（Run 7 事件 30）之 preferred `primary_reviewer`（O-7）。本次派工（Run 7 事件 236）之 session-level binding 證據由派工者於本審查結束後核對並記入 run record（Bindings §3.3 (3)）；**本審查者記為 NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：於專用 git worktree 內自行讀取追蹤檔案、執行 `git diff`／`git log`、AST／匯入核對、目標 pytest 與獨立突變驗證。本 worktree 不含 `data/` 與 `.env`，未存取 worktree 以外之 repo 路徑（僅使用 agy 自身 scratch 目錄作為 `--basetemp` 與突變複本位置），未執行任何網路請求或 `experiments/` 腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/spec-SPEC-SRC-c1-r1.md` 由本 `primary_reviewer` 直接撰寫，為本 worktree 內唯一新增檔案，未修改任何其他追蹤檔案。

### (b) 實際 Model 與 Model Diversity（治理 §2.2、§4.6）

- **Executor**：依 `docs/governance/records/run/run-20261127-oc1-run7.md` §6 與 §8.1，SPEC-SRC 全部 9 張 Ticket 與 5 項 Lightweight 項目之 Executor 均為 `claude-opus-5-5`／`high`（binding 由派工者核對並記於 run record）。
- **Primary Independent Reviewer（本次）**：agy **Gemini 4 Neon (Medium)**（session-level binding 證據待派工者核對並記入 run record 事件 236 後續紀錄）。
- **Model Diversity 聲明**：**no model diversity claim**（本次派工之 binding 證據尚未由派工者完成最終核對，本 record 不主張 model diversity）。

---

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| Subject 與 Private-data gate | `git rev-parse HEAD`；`git ls-files -- "data/*" ".env" "*.gpx" "*.fit"` | HEAD `784c792dcc168cb63b14e2acaa97f46930a6858b`；私有資料追蹤數 **0** |
| 目標測試（第 1 輪，前景） | `python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>\pt_run1 tests/test_sources_cwa.py tests/test_sources_forecast.py tests/test_sources_dusk.py tests/test_sources_stations.py tests/test_sources_fuel_val2.py tests/test_cwa_probe.py tests/test_sources_road_events.py` | **2104 passed in 29.74s**（exit 0；依工具限制使用 `-p no:cacheprovider --basetemp=<agy scratch>`） |
| 目標測試（第 2 輪 `-rxX`，前景） | 同上加 `-rxX`（`--basetemp=<agy scratch>\pt_run2`） | **2104 passed in 27.36s**（exit 0） |
| 跳過／xfail 標記掃描 | 以正則掃描上述 7 個測試檔之 `pytest.mark.(skip\|skipif\|xfail)` 與 `pytest.(skip\|xfail)(` | **0 筆**（`skip/xfail marker hits: []`） |
| 完整測試套件（D7） | 未由本審查者執行（agy shell 執行完整套件會停住，見 Run 6 事件 35、Run 7 事件 23） | **NOT RUN by Reviewer**；由派工者於 LF worktree 執行並記錄於 run record（事件 215 `pt6570`，HEAD `9d40811`：`15390 passed`；`9d40811..784c792` 無任何 `sources/` 或 `experiments/cwa_probe/` 變更） |
| FM-6 與 R-S1 凍結核對（SSRC-AC14） | `contracts.freeze_manifest.read_manifest`、`manifest_violations`、`verify_code_fingerprint`；`git show HEAD:<path>` 規則 T SHA-256 | `manifest_violations: []`、`verify_code_fingerprint: None`（通過）；`experiments/e2/prompts.py`（`d0224234…5c7c`）、`planner/llm/prompts.py`（`de316c50…c1b3`）、`budget.py`（`c147f422…0441`）、`planner/llm/transport.py`（`923fbbe8…d99f`）、`manifest.py`（`3b652f26…58d8`）、`ANALYSIS_PLAN_v3.md`（`c5d7e396…e608`）全部與第一階段凍結紀錄一致 |
| `planner/llm` 匯入閉包（SSRC-AC14） | `python -I` 匯入 `planner.llm.{prompts,steps,budget,transport}` 後檢查 `sys.modules` | 載入之 `moto_copilot.sources*` 模組為 **`[]`** |
| `sources/` AST 匯入與邊界（D3、SSRC-AC9、AC14） | AST 掃描 `src/moto_copilot/sources/*.py` | `__init__.py` 只匯入 `.fuel`（`FuelComputation`, `compute_fuel_plan`）；無任何模組匯入 `os`、`logging`、`dotenv`、`planner.llm`、`validator`、`routes`；僅 `cwa.py` 匯入 `http.client`/`ssl`/`urllib.parse`；`dusk.py`/`road_events.py`/`stations.py` 僅匯入 `moto_copilot.planner.types` |
| `DATASETS` 46 筆逐一比對（SSRC-AC8） | 以腳本解析 `docs/governance/records/worklog/20261128-src-apidoc.md` §3.3 22 縣市表，與 `forecast.DATASETS` 精確比對 | **完全一致**（2 `county` + 44 `township` = 46） |
| 合成整合驗證（D3、SSRC-AC6） | 於 scratch 腳本對 `dusk_for`→`judge_rule1`、`convert_cpc`→`station_inputs`、`events_for`→`judge_rule4`、`forecast.STATUSES`↔`planner/weather.py` 實跑 | 全部通過（詳見 §4 D3） |
| 憑證掃描（D4） | 正則掃描 `src/moto_copilot/sources/`、`experiments/cwa_probe/`、`tests/`、`docs/governance/records/{worklog,audit}/` 及檢查三份 probe 摘要 JSON | CWA 金鑰樣式命中 **0 筆**；三份 probe 摘要 `has_url=False`、`has_auth=False` |
| 快照與摘要雜湊核對（D5、SSRC-AC12、AC13） | `git show HEAD:<path>` 計算 SHA-256，並以 `stations.read_snapshot` 載入核對計數、`source`、`attribution` | `stations-cpc-20261128.json` 464,752 bytes、SHA-256 `b9282ad8…65d1`、version `cpc-6065-20261128-2564aa6a46`、1,967→1,965 站（`excl_oob=0`, `excl_sa=2`, `freeway=18`, `null=8` = 0.4071%）；三份 probe 摘要雜湊均與 run record 一致 |
| 整合層級獨立突變（於 scratch 複本） | 在 `<agy scratch>\mut_repo` 植入 6 項跨模組／契約突變並以 `pytest -q -x` 驗證 | **6 / 6 全部擊殺**（均為 `rc=1` 斷言失敗，詳見 §5） |

---

## 3. 治理 §4.7 五項審查範圍逐項結論

### 範圍 1：跨 Ticket Invariants
- **結論：PASS**。
- **證據**：
  - **憑證與網路（H-1）**：`src/moto_copilot/sources/cwa.py:87-120,219-255` 固定端點常數 `ENDPOINT = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/"`，封閉查詢名稱 `QUERY_NAMES = ("LocationName", "ElementName", "timeFrom", "timeTo", "Date", "CountyName", "limit", "offset")`，授權碼僅放於 `Authorization` header，不出現在 URL、失敗訊息或 `repr`；所有 `sources/*.py` AST 均不含 `os`／`logging`／`.env` 讀取。
  - **Fail closed（H-4）**：`forecast.py`（`-`／空白→`None`，非 `"true"`／結構錯誤→`ForecastError`，未知地點→`AREA_UNMAPPED`，空檔→`OUT_OF_COVERAGE`）、`dusk.py`（日期／縣市缺→`NO_SOURCE`，值不合格→`SOURCE_ERROR`）、`stations.py`（`營業中 = 3` 與未認得營業時間→`hours_rule = None`；服務區旗標 0 排除並計數）、`road_events.py`（無情境檔或無該日事件→`source_available=False`）全部維持 fail closed，無任何處以預設值產生 PASS。
  - **模組與測試邊界**：`sources/__init__.py` 只匯入 `.fuel`（DD-SRC-2）；`tests/test_sources_fuel_val2.py:1385-1387` 允許集合恰為 DD-SRC-9 的 7 個 `.py` 檔；`tests/fixtures/sources/` 維持 SRC-3 的 3 個手寫情境檔（CL-SRC-15）；FM-6 16 檔指紋與 R-S1 凍結雜湊完全不變。

### 範圍 2：Spec-level AC Coverage（SSRC-AC1～SSRC-AC14）

| AC | 判定 | 證據 |
| --- | --- | --- |
| **SSRC-AC1** | **Covered** | SRC-1（#55，`issue-55-c1-r1.md` PASS）、SRC-2（#56，`issue-56-c1-r1.md` BLOCKING → correction `e3be46e` → `issue-56-c2-r2.md` PASS）、SRC-3（#57，`issue-57-c1-r1.md` PASS）均依 orch-default §7 P1–P8 結案（`run-20261127-oc1-run7.md` §8.1）。 |
| **SSRC-AC2** | **Covered** | D4 掃描 0 筆外洩；三份 probe 摘要 `has_url=False, has_auth=False`；`cwa.py` 授權碼只進 `Authorization` header；AST 確認 `sources/` 產品模組不讀環境變數或 `.env`；`tests/test_sources_cwa.py` 與 `tests/test_cwa_probe.py` 全數通過。 |
| **SSRC-AC3** | **Covered** | `road_events.events_for(None, ...)` 回傳 `source_available=False, evidence=None`，接 `validator.judge_rule4` 得 `UNKNOWN`；命中 `RE-001` 模擬事件時 `source_available=True`、`evidence["evidence_id"] == "EV-ROAD"` 且標示模擬、接 `judge_rule4` 得 `FAIL`；`tests/test_sources_road_events.py` 全數通過。 |
| **SSRC-AC4** | **Covered** | FM-6 `manifest_violations == []`、`verify_code_fingerprint` 通過；目標測試 2104 passed 無網路（且 `test_cwa_probe.py`／`test_sources_cwa.py` 以替身取代傳輸層）。 |
| **SSRC-AC5** | **Covered** | SRC-4（#61，`issue-61-c1-r1.md` PASS）、SRC-5（#62，`issue-62-c1-r1.md` PASS）、SRC-6（#63，R1 前 K-1～K-4 `2d0fead` → `issue-63-c1-r1.md` PASS）、SRC-7（#60，`issue-60-c1-r1.md` PASS）、SRC-8（#69，`issue-69-c1-r1.md` PASS）、SRC-9（#70，R1 前 K-1/K-2 `b188dff` → `issue-70-c1-r1.md` PASS）均依 §7 結案；每個 routing signal 皆有對應 CL（CL-SRC-13～CL-SRC-29，見 `derivation-spec-src.md` §13 與 run record §8.1）。 |
| **SSRC-AC6** | **Covered** | 合成整合實跑通過：`dusk_for`→`DuskInput`／`EV-DUSK`、`NO_SOURCE`→`judge_rule1` 得 `UNKNOWN (R1_DUSK_UNAVAILABLE)`；`station_inputs`→`StationInputs`／`EV-STATION`，`營業中=3`→`hours=None`（FP-1／FU-6 由 `test_sources_stations.py` 484 passed 與 `test_sources_fuel_val2.py` 驗證）；`forecast.STATUSES == ('OK', 'FORECAST_UNAVAILABLE', 'OUT_OF_COVERAGE', 'AREA_UNMAPPED')` 且 `planner/weather.py` 全數消費；路況事件同 SSRC-AC3。 |
| **SSRC-AC7** | **Covered** | 未知資料集、`success != "true"`、結構錯誤、非 UTF-8 均明確失敗無部分結果；`-` 與空白→`None`（M1 突變擊殺）；暮光終缺日→`NO_SOURCE`、不合格→`SOURCE_ERROR`；加油站 `營業中=3`→`hours_rule=None`（M5 突變擊殺）；規則 2／1／4 缺漏均為 `UNKNOWN`。 |
| **SSRC-AC8** | **Covered** | `forecast.DATASETS` 恰為 46 個代號（2 `county`: `F-D0047-089`/`-091` + 44 `township`），與 `20261128-src-apidoc.md` §3.3 表逐一完全一致；`forecast.py:5-17` 模組說明與 `ForecastSnapshot.for_rule3` 清楚標示 `county` 非規則 3 鄉鎮預報。 |
| **SSRC-AC9** | **Covered** | `cwa.py:110` `QUERY_NAMES` 封閉且採 `LocationName`/`ElementName`（CL-SRC-17）；`cwa.py:224-225` 對 `A-B0062-001` 拒絕 `time_from`/`time_to`（CL-SRC-18，M4 突變擊殺）；授權碼只放 header；端點為常數；AST 確認 `sources/` 不讀環境變數不寫 log；測試無網路。 |
| **SSRC-AC10** | **Covered** | `forecast.py:37-60` 與 `tests/test_sources_forecast.py`（362 passed）涵蓋 CL-SRC-25/28/29：較短第一時段只於每資料集最早位置接受、不換算值、合併後與另一資料集下一個時段僅要求不重疊、其餘位置拒絕。 |
| **SSRC-AC11** | **Covered** | `stations.py` 與 `tests/test_sources_stations.py`（484 passed）涵蓋 CL-SRC-22～24：`24:00` 僅為關的時刻、`營業中=3` 為不明（M5 突變擊殺）、服務區旗標 0 排除並計數、轉換具確定性。 |
| **SSRC-AC12** | **Covered（限追蹤紀錄範圍；原始檔重算 NOT VERIFIED）** | 追蹤中之 worklogs、三份 probe 摘要（`probe-20261128.json`、`probe-20261128-2.json`、`probe-20261128-3.json`）、快照 `src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（SHA-256 `b9282ad8…65d1`、null 0.4071% ≤ 20%、`excluded_service_area_unflagged = 2` ≤ 10）與四份 Lightweight audit records（皆 PASS）彼此完全一致，無授權碼／URL／私有內容外洩。worktree 外原始檔（`../cwa-probe-raw/`、`../src-stations-raw/`）重算記為 **NOT VERIFIED（dispatcher）**（見 §6）。 |
| **SSRC-AC13** | **Covered** | `stations-cpc-20261128.json` 之 `source`（8 鍵，含 `raw_sha256`、`dataset_updated: 2024-05-24`、`retrieved: 2026-11-28`）與 `attribution` 完整正確；`forecast.py:72-75` 明示 70% 為本專案規則 3 政策而非氣象署官方警特報，且降雨機率屬預報時段；`stations.py:115,134` 明示 `hours_rule = null`／`營業中 = 3` 為狀態不明而非不營業。 |
| **SSRC-AC14** | **Covered** | FM-6 通過；兩個 `prompts.py` 與設定檔雜湊不變（R-S1）；`7519dff..784c792` 內 `sources/` 每項差異皆對應已結案 SRC Ticket 或 W-SRC-STATIONS-CONVERT（D6）；`planner/llm` 匯入閉包不含 `sources`（R-S9 不受影響）；`sources/__init__.py` 不匯入 v2 模組（M3 突變擊殺）；`test_sources_fuel_val2.py:1385-1387` 允許集合恰為 DD-SRC-9。 |

- **OC-1 Acceptance Boundary 分配核對**：SPEC-SRC §1 與 §7／§14 所涵蓋為 OC-1 AB-5（真實授權碼預報回應結構紀錄部分）、AB-6（封路情境來源標記部分）、AB-10（NFR4／NFR5 模組部分）。AB-5 完整 PASS 仍待 SPEC-WX 與真實預報執行，未於本 SIA 記為 PASS（符合 D8）。

### 範圍 3：整合行為
- **結論：PASS**。
- **證據**：合成整合腳本與 7 個目標測試檔（2104 passed）驗證 `sources/{cwa,forecast,dusk,stations,road_events}` 與 `planner.types`、`validator`、`routes`、`sources.fuel`、`planner.weather` 之介面契約完全相容；`sources/` 內部與對外匯入方向均符合 D3，無循環或越權依賴。

### 範圍 4：最終 Subject 的 Verification / Audit Coverage（治理 §3.8）
- **結論：PASS（搭配派工者補充證據）**。
- **證據**：
  - 全部 9 張 Ticket（#55, #56, #57, #60, #61, #62, #63, #69, #70）與 4 項有獨立審查之 Lightweight 項目（W-SRC-PROBE、W-SRC-PROBE-2、TI-P2-1、W-SRC-STATIONS-CONVERT）之 audit record 皆為 `Verdict: PASS`（#56 於 c1-r1 BLOCKING 後經 correction 與 c2-r2 PASS 閉合）。W-SRC-STATIONS 與 W-SRC-APIDOC 依 §5.5／§12.4 policy 未要求獨立 audit，均已有完整 worklog。
  - 目標測試 2104 passed（兩輪 `-q` 與 `-rxX`），6/6 獨立突變擊殺；完整套件由派工者於 LF worktree 驗證 `15390 passed`（事件 215）。

### 範圍 5：Traceability 與 Outcome Contract Boundary 符合性
- **結論：PASS（1 項 Low non-blocking 行政紀錄偏差 `SIA-SRC-01`）**。
- **證據**：OC-1 → `derivation-spec-src.md`（v1 + v2 + CL-SRC-1～30）→ Issues #55～#57、#60～#63、#69～#70（run record §4 建立雜湊）→ commits → worklogs → audit records 追溯鏈完整；全案落在 OC-1 boundary 內（僅實作 `DESIGN.md` §5 Must 來源，未新增 Should 如 TDX 或官方警特報，未修改 accepted 語義）。
- **最後一份未結 Spec 核對（治理 §4.7）**：OC-1 尚有未結 Spec（如 SPEC-WX），故 SPEC-SRC **不是** OC-1 最後一份未結 Spec，無須於本次 SIA 進行 OC-1 整體 acceptance boundary 總涵蓋核對。

---

## 4. Design Authority SIA 指示 D1～D8 逐項結果（§14.4）

| 指示 | 結果 | 證據 |
| --- | --- | --- |
| **D1** | **PASS** | 核對 `run-20261127-oc1-run7.md` §8.1 與全部 14 份 SPEC-SRC audit records：9 張 Ticket（含 #56 c2-r2、#63 K-1～K-4、#70 K-1/K-2）均以 PASS 結案，未重開既有 Ticket finding。 |
| **D2** | **PASS** | 逐條核對 CL-SRC-13～CL-SRC-30：CL-SRC-13/14（`cwa.py`/`probe.py` 封閉參數與測試）、CL-SRC-15（`tests/fixtures/sources/` 維持 3 檔）、CL-SRC-16（離線解析紀錄於 `20261128-src-probe-2.md` §5）、CL-SRC-17（`cwa.py:110` `LocationName`/`ElementName`）、CL-SRC-18（`cwa.py:224-225` 拒絕 `A-B0062-001` 時間參數）、CL-SRC-19（`forecast.DATASETS` 46 筆）、CL-SRC-20/21（SRC-8 規則）、CL-SRC-22～24（`stations.py` `24:00`、`營業中=3`、服務區排除計數）、CL-SRC-25/28/29（`forecast.py` 較短第一時段與合併規則）、CL-SRC-26/27/30（紀錄存在於 `20261128-src-probe-2.md` §5, §11 與 `derivation-spec-src.md` §13）。 |
| **D3** | **PASS** | 合成整合實跑通過（`dusk_for`→`judge_rule1` `UNKNOWN`；`convert_cpc`→`station_inputs` `StationInputs`；`events_for`→`judge_rule4` `UNKNOWN`/`FAIL`；`forecast.STATUSES` 與 `planner/weather.py` 一致）；AST 確認匯入方向合規（`sources` 不匯入 `planner.llm`/`validator`/`routes`）。 |
| **D4** | **PASS** | 憑證正則掃描 0 筆命中；三份 probe 摘要不含 URL 或 `Authorization`；`cwa.py:219-255` URL 組成絕不含授權碼。 |
| **D5** | **PASS（追蹤紀錄）；原始檔重算 NOT VERIFIED（dispatcher）** | 依 worklogs、三份 probe 摘要、快照 `stations-cpc-20261128.json` 與 audit records 核對 SSRC-AC12 全部一致。worktree 以外之 `../cwa-probe-raw/` 與 `../src-stations-raw/` 本審查者無法存取，原始檔雜湊／計數重算記為 **NOT VERIFIED（required authority: dispatcher）**。 |
| **D6** | **PASS** | `git diff --name-only 7519dff 784c792 -- src/moto_copilot experiments/e2` 共 18 檔：<br>**SPEC-SRC 檔案（5 檔，全數對應已結案項目）**：`src/moto_copilot/sources/cwa.py`（SRC-8 `8fba294`）、`src/moto_copilot/sources/dusk.py`（SRC-5 `19e5117`）、`src/moto_copilot/sources/forecast.py`（SRC-8 `8fba294`、SRC-9 `ac1500e`+`b188dff`）、`src/moto_copilot/sources/stations.py`（SRC-6 `c7d29f9`+`2d0fead`）、`src/moto_copilot/sources/snapshots/stations-cpc-20261128.json`（W-SRC-STATIONS-CONVERT `8d9cca1`）。<br>**其他 Spec 檔案（13 檔，僅列出、不於本 SIA 判定）**：`experiments/e2/bank/E2-VOCAB-v1.json`（W-E2-VOCAB）、`src/moto_copilot/plan/{schema,tables,texts,validate}.py`、`src/moto_copilot/planner/{evaluate,rule3_provider,run,types,weather}.py`、`src/moto_copilot/routes/{boundary_import,towns}.py`、`src/moto_copilot/validator/results.py`（屬 SPEC-WX）。 |
| **D7** | **NOT RUN by Reviewer（由派工者證據補足）** | 因 agy shell 執行完整套件會停住，未由本審查者執行；派工者於 LF worktree 執行 `15390 passed`（事件 215，`9d40811`），其後無 `sources/` 或 `experiments/cwa_probe/` 程式變更。本審查者執行目標 7 檔測試兩輪均 `2104 passed`。 |
| **D8** | **PASS** | §7 與 §14.3 所列已知不涵蓋項目（E2 真實預報與凍結資料、可判定規則 3 的預報期間之其他時刻、非南投 42 組鄉鎮代號結構、CL-SRC-28 真實資料情形、`LocationName` 篩選效果、`:` 不編碼、`營業中=3` 語義、服務區旗標 0 原因、授權代碼 1 推定、AB-5 PASS、規則 3 產品判定與逐段天氣、Live Mode／UI 接線、TDX、警特報）**全部未記為已涵蓋**；NOT VERIFIED 項目維持原樣，未以合成結果替代真實資料主張。 |

---

## 5. 獨立整合層級突變測試（`<agy scratch>\mut_repo`）

| ID | 突變內容 | 測試檔 | 結果 |
| --- | --- | --- | --- |
| M1 | `forecast.py`：`_pop_value` 將 `"-"` 回傳 `0` 而非 `None` | `tests/test_sources_forecast.py` | **Killed**（`rc=1`, `1 failed, 1 passed in 0.61s`） |
| M2 | `forecast.py`：`STATUSES` 改為含 DD-WX-5 未消費的 `"FORECAST_UNAVAILABLE_BROKEN"` | `tests/test_sources_forecast.py` | **Killed**（`rc=1`, `1 failed, 126 passed in 0.53s`） |
| M3 | `sources/__init__.py`：匯入 v2 模組 `forecast` | `tests/test_sources_fuel_val2.py` | **Killed**（`rc=1`, `1 failed, 281 deselected in 1.03s`） |
| M4 | `cwa.py`：移除 `A-B0062-001` 拒絕 `time_from`/`time_to` 檢查（CL-SRC-18） | `tests/test_sources_cwa.py` | **Killed**（`rc=1`, `1 failed, 366 passed in 1.23s`） |
| M5 | `stations.py`：將 `營業中 = "3"` 歸入 `OPERATING_VALUES`（CL-SRC-23） | `tests/test_sources_stations.py` | **Killed**（`rc=1`, `1 failed, 167 passed in 0.96s`） |
| M6 | `road_events.py`：略過 `event_id` 前綴須等於 `scenario_id` 檢查（CL-SRC-6） | `tests/test_sources_road_events.py` | **Killed**（`rc=1`, `1 failed, 120 passed in 1.66s`） |

---

## 6. Findings

### Blocking Findings
無（0 項）。

### Non-Blocking Findings

- **SIA-SRC-01**（Severity: **Low**；**non-blocking**）
  - **說明**：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 5 節「Work items 與 frontier」彙總表中有三處狀態與第 6 節事件紀錄及第 8.1 節實際結案狀態不同步：(1) 第 326 行 W-SRC-PROBE 仍寫「兩次執行完成；audit 中」（實際已於事件 159 以 `20261128-src-probe-c1-r1.md` PASS 結案）；(2) 第 330–332 行 SRC-7（#60）、SRC-4（#61）、SRC-5（#62）之 Worklog 與 Audit records 欄為 `—`（實際已於事件 174–184 與 §8.1 完整結案）；(3) 第 336 行 W-SRC-PROBE-2 仍寫「`F-D0047-023` 的離線重新解析待 SRC-9（TI-P2-1）」（實際已於事件 221 以 `20261128-src-probe-2-tip21-c1-r1.md` PASS 結案）。
  - **依據**：治理 §4.6（Audit traceability）。屬 run record 彙總表之行政同步落差，不影響受審程式碼、測試或實際 audit closure 證據。
  - **建議修正／Disposition**：本 cycle 保留（不阻擋 SPEC-SRC SIA 或 phase acceptance）；於下次更新 run record 或 run 結案整理時補齊 §5 表格欄位。
  - **Owner**：Orchestrator。

---

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required Authority |
| --- | --- | --- |
| 本次 SIA 派工（Run 7 事件 236）之 session-level binding 證據 | 依 Bindings §3.3 (3)，由派工者於本審查回傳後核對 log 與 stream-json 並記入 run record | Dispatcher / Orchestrator |
| D5 原始公開資料檔重算（`../cwa-probe-raw/`、`../src-stations-raw/` 之檔案雜湊與筆數） | 檔案位於本 git worktree 之外，依派工禁令與 sandbox 限制不可存取 | Dispatcher / Orchestrator |
| D7 完整 pytest 套件由本審查者親自執行 | agy shell 執行完整套件會停住（Run 6 事件 35、Run 7 事件 23）；已由派工者於 LF worktree 執行 `15390 passed`（事件 215）補足 | Dispatcher / Orchestrator |
| §14.3 已知不涵蓋之真實資料／外部行為（非南投 42 組鄉鎮結構、CL-SRC-28 真實情形、`LocationName` 篩選、`:` 不編碼、一週預報其他取得時刻、`營業中=3` 語義、服務區旗標 0 原因、授權代碼 1 條款對應、E2 真實預報與凍結資料） | 依 §14.3 與 D8 屬 SPEC-SRC 已知不涵蓋或無網路／真實資料驗證範圍，本 SIA 照實維持 NOT VERIFIED | Design Authority / 後續 work items（W-E2-WX、W-E2-DATA、W-DOC-FINAL） |

---

Verdict: PASS
