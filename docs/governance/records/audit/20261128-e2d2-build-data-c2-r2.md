# Audit record — E2D-2：E2 凍結資料的組裝程式（`experiments/e2_data/build_data.py`），R2 closure review，cycle 2

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ Lightweight 契約 `docs/governance/records/decisions/derivation-e2-stage2-data.md`（§2、§3.6 E2D-2、§3.7、§8、§11 CL-S2-1～CL-S2-11，特別是 **CL-S2-8**、**CL-S2-10**、**CL-S2-11**）→ SPEC-E2（`derivation-spec-e2.md` BK-3、BK-5、BK-6、CL-E2-16；第一階段接受紀錄 `decision-20261128-spec-e2-phase-acceptance.md` EF-6）、SPEC-WX（`derivation-spec-wx.md` §6.5、CL-WX-3、CL-WX-16；phase acceptance `decision-20261128-spec-wx-phase-acceptance.md`）、SPEC-SRC（phase acceptance `decision-20261128-spec-src-phase-acceptance.md`）；tracked items TI-61-2、TI-67-2、TI-68-2 |
| 受審 Subject | Detached HEAD `e9b42b97f86c74ba9b9b6060f51cb8f2d70a453e`（專用 git worktree）；BASE `870d04c1338ccd51d8ea410fc4f0b6144984bebd`（cycle 1 subject）；本次受審 correction commit **`589cc9c6cf9a1791d93c53827f6d8413e952de6c`**（僅修改 `experiments/e2_data/build_data.py` 與 `tests/test_e2_data_build.py`）；worklog commit `75a4349753dfc76e660e22206341d2ba7e11620f`（僅新增 worklog §13） |
| Audit 種類 | **E2D-2 R2 closure review，cycle 2**（治理 §4.5；fresh context） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8） |
| 高風險類別 | **H-3**（資料出處、模擬資料標示與 E2 公平性） |
| Run record 與派工 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 247、251、252、253、**事件 254** 派工本次 R2 closure review） |
| 前次 R1 紀錄 | `docs/governance/records/audit/20261128-e2d2-build-data-c1-r1.md`（commit `57b2065`，Verdict: BLOCKING，blocking finding `R1-E2D2-01`） |
| 日期 | 2026-11-28 |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties（治理 §2.3）

1. **Independent context**：本審查以全新的 agy conversation（`--new-project`）啟動，不繼承 Executor、Design Authority、Orchestrator 或 cycle 1 R1 reviewer 的對話記憶；直接從本 worktree 磁碟讀取契約、R1 紀錄、修正後原始碼、測試與 git diff，並自行執行測試與獨立突變測試以形成判斷，不以 Executor worklog 的敘述作為證據。
2. **Verifiable binding**：agy 為 Bindings m8（`run-20261127-oc1-run7.md` 事件 30）生效後的 preferred `primary_reviewer`。本次派工（`run-20261127-oc1-run7.md` **事件 254**）的 session 層級 binding 證據依 Bindings 第 3.3 節 (3) 由派工者於本審查返回後核對並記錄於 run record；本 reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查於專用 git worktree 內自主讀取檔案、檢查 git 歷史與 diff、前景執行目標 pytest 並於本 agy conversation 專屬 scratch 目錄執行獨立突變測試；未讀取 worktree 以外之 repo 檔案、未存取 `data/` 或 `.env`、未使用任何網路、瀏覽器或 GitHub 工具。
4. **Self-written record**：本 audit record 由本 reviewer 直接寫入 `docs/governance/records/audit/20261128-e2d2-build-data-c2-r2.md`，且未修改、stage 或 commit worktree 內任何其他檔案。

### (b) Model 與 model diversity

- **Executor**：`claude-opus-5-5`／`high`（依 `run-20261127-oc1-run7.md` 事件 247、251、253、254；Executor 之 binding 核對由派工者於本次派工後記錄於 run record，不在本次審查範圍內）。
- **Primary Independent Reviewer（本次）**：agy，Gemini 4 Neon (Medium)（Bindings m8 指定之 preferred mapping；本次派工之 binding 證據由派工者事後核對，本 reviewer 記為 NOT VERIFIED）。
- **Model diversity**：**no model diversity claim**（未建立或宣告 model diversity 關係，且本次派工 binding 證據尚待派工者核對）。

## 2. 審查範圍與執行之檢查

本次 R2 closure review 依治理 §4.5 僅核對：(1) R1 blocking finding **`R1-E2D2-01`** 是否確實解決；(2) correction commit `589cc9c` 是否引入任何新缺陷或超出宣告範圍；(3) `build_data.py` 所控制之其餘 CL-S2-10 模擬標示條件是否依然成立。無新證據不重開其他 R1 結論。

### 2.1 Git 狀態、Diff 範圍、檔案雜湊與私有資料閘門

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| Worktree 狀態與 HEAD | `git status; git rev-parse HEAD; git log -n 6 --oneline` | 工作樹乾淨（detached HEAD `e9b42b97f86c74ba9b9b6060f51cb8f2d70a453e`）；commit 鏈為 `8333ca2` → `57b2065`（R1）→ `194683f`（Run 7 事件 253）→ `589cc9c`（correction）→ `75a4349`（worklog §13）→ `e9b42b9`（Run 7 事件 254） |
| Correction commit 範圍 | `git show --stat 589cc9c` 與 `git diff 194683f..589cc9c` | **僅異動 2 個檔案**（10 insertions, 7 deletions）：`experiments/e2_data/build_data.py`（+5/-4 行：模組說明 L53-55 與 `SIMULATED_FORECAST_SOURCE` 常數及說明 L194-195）與 `tests/test_e2_data_build.py`（+5/-3 行：`test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real` L511-521）。無任何超出宣告範圍的變更 |
| 後續紀錄 commit | `git show --stat 75a4349; git show --stat e9b42b9` | `75a4349` 僅新增 `docs/governance/records/worklog/20261128-e2d2-build-data.md` §13（+39 行）；`e9b42b9` 僅於 `docs/governance/records/run/run-20261127-oc1-run7.md` 新增事件 254（+1 行） |
| 檔案 SHA-256 核對 | Python `hashlib.sha256` | `experiments/e2_data/build_data.py`：`737c2159b39a9e857f5be8b621bdd1f57a52b8cca00aa0c021aa3e35b71d7bc6`；`tests/test_e2_data_build.py`：`2cd1c7d42feaddc466b3069ccde2a3c3485210475716b85e41f2de5d128956f2` |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 輸出為空，計數 **0**（exit 0） |

### 2.2 逐項 R2 範圍核對（(1)–(3)）

| 核對項目 | 結果 | 證據（`file:line` 或指令輸出） |
| --- | --- | --- |
| **(1) `R1-E2D2-01` 解消**：`SIMULATED_FORECAST_SOURCE` 須逐字等於 CL-S2-10 (3) 固定文字，且測試須斷言完整字串 | **RESOLVED（PASS）** | 契約 `docs/governance/records/decisions/derivation-e2-stage2-data.md:237`（CL-S2-10 (3)）指定：`source` 的文字固定為「`E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）`」。`experiments/e2_data/build_data.py:194` 已更新為 `SIMULATED_FORECAST_SOURCE = "E2 模擬天氣情境（依氣象署鄉鎮預報的格式產生，不是氣象署的預報）"`。以 Python 程式化比對契約擷取字串與 `B.SIMULATED_FORECAST_SOURCE`：`EXACT_MATCH: True`、`NE_REAL: True`。`tests/test_e2_data_build.py:519-521` 已移除原本的部分比對，改為對 `ev["source"]` 與 `B.SIMULATED_FORECAST_SOURCE` 各做一次完整固定字串相等斷言（`TEST_EXACT_LITERAL_COUNT: 2`），並保留 `assert ev["source"] != FORECAST_SOURCE` |
| **(2) Correction commit `589cc9c` 無新缺陷、無範圍外變更** | **PASS** | `git diff 194683f..589cc9c` 僅改動上述常數、其 docstring、模組開頭說明與單一測試函式，未觸及任何其他常數、函式邏輯、匯入、EF-6、FM-6、`prompts.py`、`runner.py` 或其他檔案。目標測試全數通過且獨立突變測試全數攔截 |
| **(3) 其餘 CL-S2-10 (3) 模擬標示條件仍成立** | **PASS** | `experiments/e2_data/build_data.py:197`（`_FORECAST_SOURCE_TYPE = {REAL: "snapshot", SIMULATED: "simulated"}`）、`L430-443`（`_weather_record` 寫入 `origin: forecast_origin`，以 `_FORECAST_SOURCE_TYPE[forecast_origin]` 與 `SIMULATED_FORECAST_SOURCE` 呼叫 `make_forecast_evidence` 產出 `source_type="simulated"`、`simulated=True` 且無時間欄位）、`L456-458`（`make_bundle` 核對 `first["weather_origin"] != forecast_origin` 否則以 `weather_origin` 拒絕）。`tests/test_e2_data_build.py:510-525` 逐項斷言 `weather["origin"] == "simulated"`、`ev["source_type"] == "simulated"`、`ev["simulated"] is True`、`fetched_at`/`snapshot_at`/`built_at` 皆為 `None`、以及題目 `weather_origin == ["simulated"]` |

### 2.3 目標測試執行（前景）

因先前 agy session 觀測到完整 pytest 套件在 agy shell 中會停滯且 `.venv/tmp` 的 `os.mkdir` 會出現 `PermissionError`（Run 6 事件 35、Run 7 事件 23、41），依派工工具限制**未執行完整測試套件**，僅於前景執行目標測試並自始傳入 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`：

1. `python -m pytest -q -p no:cacheprovider --basetemp=".../scratch/pt1" tests/test_e2_data_build.py` → **`56 passed in 7.95s`**（exit 0）。
2. `python -m pytest -q -rxX -p no:cacheprovider --basetemp=".../scratch/pt2" tests/test_e2_data_build.py` → **`56 passed in 6.19s`**（exit 0；無任何 xfail、xpass 或 skip）。
3. 獨立掃描 `tests/test_e2_data_build.py` 之 `pytest.mark.xfail`／`skip`／`skipif` 與 `pytest.xfail`／`skip`：`XFAIL_SKIP_MARKERS: []`（計數 **0**）。

### 2.4 獨立針對性突變測試（於 agy scratch 目錄複本執行）

於本審查者專屬 scratch 目錄建立 `experiments/e2_data/build_data.py` 之暫存複本（未觸動 worktree 任何檔案），透過 `sys.modules["build_data"]` 載入並於前景執行 `test_ac2_simulated_forecast_is_marked_simulated_and_never_called_real`（搭配 `-p no:cacheprovider --basetemp=<agy scratch>`）。未突變複本基線通過（`1 passed, 55 deselected in 0.33s`，rc=0），4 項針對性突變結果 **4/4 全數被攔截（KILLED）**：

| # | 突變內容 | 結果 |
| --- | --- | --- |
| M1 (`M1_revert_c1_text`) | 將 `SIMULATED_FORECAST_SOURCE` 還原為 cycle 1 文字（「模擬的鄉鎮降雨機率（人工編寫的測試情境，不是中央氣象署的預報）」） | **KILLED**（rc=1，`1 failed, 55 deselected in 0.45s`） |
| M2 (`M2_drop_E2_prefix`) | 移除 `SIMULATED_FORECAST_SOURCE` 開頭的 `"E2 "` 字首 | **KILLED**（rc=1，`1 failed, 55 deselected in 0.44s`） |
| M3 (`M3_origin_real`) | `_weather_record` 強制回傳 `"origin": "real"` | **KILLED**（rc=1，`55 deselected, 1 error in 0.37s`） |
| M4 (`M4_source_type_snapshot`) | `_FORECAST_SOURCE_TYPE[SIMULATED]` 改為 `"snapshot"` | **KILLED**（rc=1，`55 deselected, 1 error in 0.34s`） |

## 3. Findings

### R1 Blocking Finding 結案狀態

- **`R1-E2D2-01`**：**CLOSED**（已於 commit `589cc9c` 修正 `experiments/e2_data/build_data.py:194` 與 `tests/test_e2_data_build.py:519-521`，並經完整字串比對、目標測試與 M1／M2 突變驗證確認解消）。

### 新增 Blocking findings（0 項）

- 無。

### 新增 Non-blocking findings（0 項）

- 無。

## 4. NOT VERIFIED 與 NOT RUN 項目

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次 R2 audit 派工之 agy session binding 證據 | **NOT VERIFIED** | 依 Bindings 第 3.3 節 (3)，由派工者於本審查返回後核對並記入 `run-20261127-oc1-run7.md` 事件 254 | Orchestrator／派工者 |
| 完整 pytest 測試套件 | **NOT RUN**（by reviewer） | 依派工工具限制：完整套件曾於 agy shell 停滯（Run 6 事件 35、Run 7 事件 23）；本審查僅於前景執行目標測試 `tests/test_e2_data_build.py`（`56 passed` × 2，搭配 `-p no:cacheprovider --basetemp=<agy scratch>`），完整套件結果由派工者另於 run record 提供 | Orchestrator／派工者 |
| 真實路線快照、真實預報快照、真實暮光終表與站點快照之組裝結果與逐 bundle `check_weather` 核對（Executor C-7） | **NOT VERIFIED** | 本 worktree 不含私有／真實資料，且 E2D-2 僅限合成資料建立與測試；真實資料組裝屬 W-E2-DATA-RUN（§3.7、CL-S2-8 (2)） | acceptor／W-E2-DATA-RUN |

Verdict: PASS
