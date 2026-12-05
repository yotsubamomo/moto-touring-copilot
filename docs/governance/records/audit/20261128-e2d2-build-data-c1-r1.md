# Audit record — E2D-2：E2 凍結資料的組裝程式（`experiments/e2_data/build_data.py`），R1，cycle 1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ Lightweight 契約 `docs/governance/records/decisions/derivation-e2-stage2-data.md`（§2、§3.6 E2D-2、§3.7、§8、§11 CL-S2-1～CL-S2-11，特別是 **CL-S2-8**、**CL-S2-10**、**CL-S2-11**）→ SPEC-E2（`derivation-spec-e2.md` BK-3、BK-5、BK-6、CL-E2-16；第一階段接受紀錄 `decision-20261128-spec-e2-phase-acceptance.md` EF-6）、SPEC-WX（`derivation-spec-wx.md` §6.5、CL-WX-3、CL-WX-16；phase acceptance `decision-20261128-spec-wx-phase-acceptance.md`）、SPEC-SRC（phase acceptance `decision-20261128-spec-src-phase-acceptance.md`）；tracked items TI-61-2、TI-67-2、TI-68-2 |
| 受審 Subject | Detached HEAD `8333ca29699c7d120cb79fa2d54b513a13c79548`（專用 git worktree）；BASE `7d1f1cc`；實作與測試受審 commit **`870d04c1338ccd51d8ea410fc4f0b6144984bebd`**（新增 `experiments/e2_data/build_data.py` 與 `tests/test_e2_data_build.py`）；worklog commit `1ae49c343d14dd6a1c6d5493acf5f07acb90b3d2`（僅新增 `docs/governance/records/worklog/20261128-e2d2-build-data.md`） |
| Audit 種類 | **E2D-2 Lightweight independent audit，R1，cycle 1**（Bindings 第 5 節；**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 高風險類別 | **H-2**（位置資料與外送內容）、**H-3**（資料出處、模擬資料標示與 E2 公平性）、**H-4**（fail-closed：拒絕而非寫出錯誤的 bundle）；H-1 不涉及 |
| Run record 與派工 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 247 派工 Executor、事件 251 回報與交 DA、**事件 252** DA 裁決 CL-S2-10／CL-S2-11 並派工本次 audit） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties（治理 §2.3）

1. **Independent context**：本審查以全新的 agy conversation（`--new-project`）啟動，不繼承 Executor、Design Authority 或 Orchestrator 的對話記憶；自行讀取契約、原始碼、測試、git diff 與執行測試形成獨立判斷，不以 Executor worklog 的敘述作為證據。
2. **Verifiable binding**：agy 為 Bindings m8（`run-20261127-oc1-run7.md` 事件 30）生效後的 preferred `primary_reviewer`。本次派工的 session 層級 binding 證據依 Bindings 第 3.3 節 (3) 由派工者於審查返回後核對並記錄於 `run-20261127-oc1-run7.md` 事件 252；本 reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查於專用 git worktree 內自主讀取檔案、檢查 git 歷史、執行目標測試與獨立突變測試；未讀取 worktree 以外之 repo 檔案（僅使用本 agy conversation 專屬 scratch 目錄存放突變複本與 pytest `--basetemp`）、未存取 `data/` 或 `.env`、未使用網路或瀏覽器工具。
4. **Self-written record**：本 audit record 由本 reviewer 直接寫入 `docs/governance/records/audit/20261128-e2d2-build-data-c1-r1.md`，且 worktree 內未修改任何其他追蹤檔案。

### (b) Model 與 model diversity

- **Executor**：`claude-opus-5-5`／`high`（依 `run-20261127-oc1-run7.md` 事件 247、251；Executor 的 binding 核對由派工者於本審查後記錄於 run record，不在本審查範圍內）。
- **Primary Independent Reviewer（本次）**：agy，Gemini 4 Neon (Medium)（Bindings m8／O-7 指定之 preferred mapping；本次派工之 binding 證據由派工者事後核對，本 reviewer 記為 NOT VERIFIED）。
- **Model diversity**：**no model diversity claim**（Bindings 第 5 節未宣告 D1–D4 diversity 關係，且本次派工 binding 尚待派工者核對）。

## 2. 審查範圍與執行之檢查

### 2.1 Git 範圍、檔案雜湊、凍結範圍與私有資料閘門

- `git diff --name-only 7d1f1cc..870d04c`：僅新增 2 個檔案——`experiments/e2_data/build_data.py`（698 行）與 `tests/test_e2_data_build.py`（1086 行）。
- `git show --stat 1ae49c3`：僅新增 `docs/governance/records/worklog/20261128-e2d2-build-data.md`（258 行）。
- 獨立計算之檔案 SHA-256（與 worklog §11 一致）：
  - `experiments/e2_data/build_data.py`：`f20e919fed6734c4f2d3b64688ed6f706d91273dc37c3285f084c3fd8045b6dc`
  - `tests/test_e2_data_build.py`：`83c185d70bd23af793500bc2e147f39be48835c2bdbd5a5212abd1c1ecdc8c78`
- 凍結基線與模組邊界：
  - `git diff --name-only 7519dff..8333ca2 -- experiments/e2/prompts.py src/moto_copilot/planner/llm/prompts.py experiments/freeze/FM-20261120-01.json` 輸出為空（0 個檔）。
  - `moto_copilot.contracts.freeze_manifest.code_fingerprint(Path('.'))` 與 `experiments/freeze/FM-20261120-01.json` 之 `code.files` 完全相同（16 檔），`rule_t_sha256` 為 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。
  - `experiments/e2/manifest.py` 之 `code_fingerprint` 共 82 檔，含 `e2_data` 者為 **0 檔**（確認 `experiments/e2_data/` 位於 EF-6 之外）。
  - `7d1f1cc..8333ca2` 無任何 `experiments/e2/` 或 `src/` 變更。
- 私有資料閘門：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 輸出為空（計數 **0**）。

### 2.2 目標測試執行（前景）

因先前 agy session 觀測到完整 pytest 套件在 agy shell 中會停滯且 `.venv/tmp` 的 `os.mkdir` 會出現 `PermissionError`（Run 6 事件 35、Run 7 事件 23、41），依派工指示**未執行完整測試套件**，僅於前景執行目標測試並自始傳入 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=".../scratch/pt1" tests/test_e2_data_build.py tests/test_e2_bank.py tests/test_e2_runner.py` → **`909 passed in 62.16s (0:01:02)`**（exit 0）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=".../scratch/pt2" tests/test_e2_data_build.py tests/test_e2_bank.py tests/test_e2_runner.py` → **`909 passed in 61.24s (0:01:01)`**（exit 0；無任何 xfail、xpass 或 skip）。
3. 獨立掃描 `tests/test_e2_data_build.py`、`tests/test_e2_bank.py`、`tests/test_e2_runner.py` 之 `pytest.mark.xfail`／`skip`／`skipif` 與 `pytest.xfail`／`skip`：三檔皆為 **0 筆**。

### 2.3 逐項契約與風險核對（檢查項目 (1)–(8)）

| 檢查項目 | 核對結果 | 證據（`file:line` 或指令輸出） |
| --- | --- | --- |
| **(1) §3.6 AC(1)–(5) 與 CL-S2-8 AC(6)** | **PASS**（除了 (3) 的固定字串差異外） | **AC(1)**：`make_catalog`（`build_data.py:348-355`）與 `write_catalog`（`L547-563`）以 `freeze_e2.strict_route`、`routes.build_catalog`、`CATEGORY_SCHEME = "curv-tercile-70-215"`、`freeze_e2.no_waypoints`、`bank.catalog_violations` 組出目錄並以 `write_text_once` 寫出後用 `bank.read_catalog` 讀回比對；`check_bundle`（`L485-504`）於 `write_bundle`（`L608`）寫出**之前**依序執行 `bank.bundle_violations`（`L490`）、BK-6 重建比對（`L492-496`）與 `runner.check_weather`（`L499`）；寫出使用 `write_text_once`（`L533`）且 `_target` 拒絕 `experiments/e2/freeze/`、`experiments/freeze/` 與既有檔（`L517-527`），寫出後以 `bank.read_bundle` 讀回比對 `sha256` 與 `content`（`L610-616`）。**AC(2)**：`test_e2_data_build.py` 以手寫合成世界（海面 `22.013579°N, 118.246802°E`）涵蓋 7 個 bundle（`DB-01`～`DB-07`）：真實與模擬預報、無來源／封路／管制路況、known／`SOURCE_ERROR`／`NO_SOURCE` 暮光終、無營業時間為 `null`。**AC(3)**：AST 無任何規則判定函式（`test_ac3_the_program_has_no_judging_function_and_writes_no_judgement`），各欄位逐項等於產品函式輸出，輸入不被修改。**AC(4)**：`main`（`L681-694`）標準輸出僅含檔名、SHA-256 與計數；拒絕與例外不帶入任何座標、路徑或輸入值。**AC(5)**：見 (6)。**AC(6)**：`check_bundle` 呼叫 `runner.check_weather` 且拒絕時不寫檔（`test_ac6_*`）。 |
| **(2) 匯入與凍結檔案** | **PASS** | `build_data.py:164-165` 自 `experiments/e2/runner.py` 僅取用 `check_weather = _runner.check_weather`（未使用 `product_rule3_input` 或其他名稱，亦未修改任何 E2 模組屬性；`test_ac6_runner_is_used_for_check_weather_only_and_is_not_changed`）。`experiments/e2/`、`src/`、FM-6、兩個 `prompts.py` 皆未更動（§2.1）。 |
| **(3) CL-S2-10 模擬預報標示與固定來源文字** | **FAIL（R1-E2D2-01，Blocking）** | `weather.origin = "simulated"`（`L440`）、`EV-FORECAST` 之 `source_type = "simulated"`（`L196, L435`）、`simulated = True` 且無時間欄位（由 `make_forecast_evidence` 產出，測試 `L514-517` 核對），並與題目 `weather_origin` 交叉核對（`L455-457`），未將模擬資料稱為真實。**但 `EV-FORECAST.source` 的固定文字不符 CL-S2-10 (3)**：`CL-S2-10 (3)`（`derivation-e2-stage2-data.md:237`，commit `dd2d19e`）規定固定為「`E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）`」，而 `build_data.py:193` 為「`模擬的鄉鎮降雨機率（人工編寫的測試情境，不是中央氣象署的預報）`」（測試 `L519` 斷言「`不是中央氣象署的預報`」）。詳見第 3 節 `R1-E2D2-01`。 |
| **(4) CL-S2-11 整份站點快照交給 `build_catalog`** | **PASS** | `station_list(snapshot)`（`L328-332`）回傳整份快照的 FP-1 清單，不預先篩選；`make_catalog`（`L352`）與 `make_bundle`（`L463, L473` 經 `src_stations.station_inputs`）使用同一份完整清單，符合 CL-S2-11 與 BK-6。 |
| **(5) `dusk`、`forecast_evidence`、`area_evidence`（TI-67-2、CL-WX-3）** | **PASS** | `dusk` 呼叫 `dusk_county_names(areas, list(catalog["route_segments"]))` 與 `dusk_for_route(dusk_table, counties, plan_date, data_mode="snapshot")`（`L461-462`）；`forecast_evidence` 呼叫 `make_forecast_evidence`（`L435`）；`area_evidence`（`L417-426`）依 CL-WX-3／CL-WX-10 組裝 `EV-AREA`（`source_type="snapshot"`、`snapshot_at=f"{retrieved}T00:00:00+08:00"`、`version=areas.version`、`coverage=TX_EV_AREA_COVERAGE`、`simulated=False`、非空 `area_source`）。 |
| **(6) 無網路、無環境變數讀取** | **PASS** | 手寫 `parse_options`（`L634-658`）避免 `argparse` 讀取 `COLUMNS`；AST 無 `environ`/`getenv`/`socket`/`urllib`/`http`/`requests`/`logging`/`subprocess`/`anthropic`。獨立執行 `python -I` 匯入 `build_data`：`sys.modules` 不含 `anthropic`、`httpx`、`requests`、`urllib3`、`aiohttp`、`logging`、`socket`、`http`、`urllib.request`（僅 `freeze_e2` 匯入之 `argparse` 與標準庫 `urllib.parse`）。執行時以 `_NoEnvironment`、`recording_open` 與 `no_network` fixture 驗證通過。 |
| **(7) Worklog H-1～H-4 紀錄** | **PASS** | Worklog §0（`20261128-e2d2-build-data.md:14-25`）依 `decision-20261117-high-risk-categories.md` §3–§4 逐項記錄 H-1（不涉及）、H-2（涉及）、H-3（涉及）、H-4（涉及）與依據，並於最終 diff 重新判定；與 `derivation-e2-stage2-data.md` §8 一致。 |
| **(8) Executor 的 C-5、C-6、C-7 與等價突變 H4-04** | **PASS** | **C-5（只擋兩個 freeze 目錄）**：within contract，與 `freeze_e2.py:119` 一致且符合派工對 repo 內 `tmp_path` 須通過之要求；W-E2-DATA-RUN 寫至 `../e2-freeze-data/` 屬 §2／派工責任。**C-6（留給 W-E2-BANK／`freeze_e2.py` 的核對）**：within contract，符合 §3.6「只組裝，不判定」與 §3.8／CL-S2-1／CL-S2-9 分工。**C-7（真實資料未執行）**：如實記為 NOT VERIFIED（屬 W-E2-DATA-RUN）。**H4-04（等價突變）**：已於原始碼（`L405-411`）與獨立突變 `M09` 雙重驗證——移除 `if scenario is None` 的早期拒絕後，`src_road.events_for(None, route_id, plan_date)` 回傳 `no_source()`（`source_available=False`），隨即於 `L409` 以相同原因 `reason="road_events"`、`written=False` 拒絕且不寫檔，確為等價突變。 |

### 2.4 獨立突變測試（於 agy scratch 目錄複本執行）

於本審查者專屬 scratch 目錄建立暫存複本（未觸動 worktree 任何檔案），先確認未突變基線 `56 passed in 7.66s`，再逐一植入 9 項針對性突變（含 8 項非等價突變與 1 項 H4-04 等價突變驗證），結果 **8/8 非等價突變全數被攔截（KILLED）**，H4-04 確認為等價（SURVIVED）：

| # | 突變內容 | 結果 |
| --- | --- | --- |
| M01 | 跳過 `runner.check_weather` 呼叫（`L499`） | **KILLED**（`test_ac4_refusals_print_a_fixed_reason_without_values`） |
| M02 | 清空 `NO_WRITE_DIRECTORIES` 允許寫入 freeze 目錄（`L202`） | **KILLED**（`test_writing_is_once_and_never_into_the_freeze_folders`） |
| M03 | 模擬預報強制標為 `origin: "real"`（`L440`） | **KILLED**（`test_ac1_catalogs_pass_bank_and_the_freeze_scripts_rebuild_comparison` setup） |
| M04 | 預先篩選站點清單只取前 2 站（`L332`） | **KILLED**（`test_ac1_catalogs_pass_bank_and_the_freeze_scripts_rebuild_comparison` setup） |
| M05 | 跳過 BK-6 重建比對（`L494`） | **KILLED**（`test_bk6_a_catalog_that_is_not_the_rebuild_of_its_inputs_is_refused`） |
| M06 | 寫出前跳過 `bank.bundle_violations`（`L490`） | **KILLED**（`test_a_bundle_that_does_not_conform_is_refused_before_writing`） |
| M07 | 模擬預報改用氣象署來源文字 `REAL_FORECAST_SOURCE`（`L432`） | **KILLED**（`test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real`） |
| M08 | 寫出後跳過 `bank.read_bundle` 讀回比對（`L615`） | **KILLED**（`test_the_written_file_is_read_back_by_bank`） |
| M09 | H4-04 等價突變驗證：移除 `if scenario is None` 早期拒絕（`L405-407`） | **SURVIVED（確認為等價突變）**（`56 passed`；仍由 `L409` 以 `road_events` 拒絕且不寫檔） |

## 3. Findings

### Blocking findings（1 項）

#### `R1-E2D2-01`（Severity：Medium — **blocking**；H-3）
- **契約條款**：`docs/governance/records/decisions/derivation-e2-stage2-data.md` §11 `CL-S2-10 (3)`（commit `dd2d19e`，Run 7 事件 252）：
  > **必須標成模擬的地方**：凍結資料檔的 `weather.origin = simulated`；`EV-FORECAST` 的 `source_type = simulated`、`simulated = true`；**`source` 的文字固定為「E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）」**；題目的 `weather_origin = simulated`。
- **證據**：
  - `experiments/e2_data/build_data.py:193`：
    ```python
    SIMULATED_FORECAST_SOURCE = "模擬的鄉鎮降雨機率（人工編寫的測試情境，不是中央氣象署的預報）"
    ```
  - `tests/test_e2_data_build.py:518-519`：
    ```python
    assert ev["source"] == B.SIMULATED_FORECAST_SOURCE != FORECAST_SOURCE
    assert "模擬" in ev["source"] and "不是中央氣象署的預報" in ev["source"]
    ```
- **風險與判定理由**：`build_data.py` 在 `870d04c` 提交時 `CL-S2-10` 尚未寫定；雖然 `dd2d19e` 在同段亦記「E2D-2 不需要 correction」，但 `CL-S2-10 (3)` 已明確將 `EV-FORECAST.source` 的文字**固定為**「`E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）`」，且該固定文字包含 `CL-S2-10 (2)` 解釋 `EV-FORECAST.version` 帶有氣象署資料集代號之關鍵出處說明（「依氣象署鄉鎮預報的格式產生」，H-3）。若直接以現行 `build_data.py` 執行 W-E2-DATA-RUN，寫出的模擬預報凍結資料檔將與 `CL-S2-10 (3)` 的固定文字不符。
- **Required fix**：
  - （首選）以 targeted correction 將 `experiments/e2_data/build_data.py:193` 的 `SIMULATED_FORECAST_SOURCE` 更新為 `CL-S2-10 (3)` 指定的固定字串 `"E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）"`，並同步更新 `tests/test_e2_data_build.py:519` 的斷言（檢查完整固定字串或「`不是氣象署的預報`」）；
  - 或由 Design Authority 明確修訂 `CL-S2-10 (3)` 採用 `build_data.py:193` 現行文字（required authority = Design Authority）。

### Non-blocking findings（0 項）

- 無。

## 4. NOT VERIFIED 與 NOT RUN 項目

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次 audit 派工之 agy session binding 證據 | **NOT VERIFIED** | 依 Bindings 第 3.3 節 (3)，由派工者於本審查返回後核對並記入 run record 事件 252 | Orchestrator／派工者 |
| 完整 pytest 測試套件 | **NOT RUN**（by reviewer） | 依派工工具限制：完整套件曾於 agy shell 停滯（Run 6 事件 35、Run 7 事件 23）；本審查僅於前景執行目標測試（`909 passed` × 2，搭配 `-p no:cacheprovider --basetemp=<agy scratch>`），完整套件結果由派工者另於 run record 提供 | Orchestrator／派工者 |
| 真實路線快照、真實預報快照、真實暮光終表與站點快照之組裝結果、耗時與 bundle 大小（Executor C-7） | **NOT VERIFIED** | Worktree 不含真實資料，且 E2D-2 僅限合成資料建立與測試；真實資料組裝與逐 bundle `check_weather` 核對屬 W-E2-DATA-RUN（§3.7、CL-S2-8 (2)） | W-E2-DATA-RUN Executor／Orchestrator |

Verdict: BLOCKING
