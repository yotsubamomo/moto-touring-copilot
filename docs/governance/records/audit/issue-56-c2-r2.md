# Independent Audit Record — Issue #56（SPEC-SRC v1 SRC-2，CWA 結構探測工具，R2 Closure Review）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v1（`docs/governance/records/decisions/derivation-spec-src.md` §1–§4、§4.3、§5.0、§5.2、§6、§11 CL-SRC-1～CL-SRC-10，commit `9dc4b77`）→ GitHub Issue #56（body UTF-8 SHA-256 `7727073e22d368a36896946cf1f08784ecc2a3203f58692313ed1091ca3ad5ea`，對照 Run 7 §4）；acceptor 決定 D-3、D-13、D-14（`docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md`）；依賴 SRC-1（`src/moto_copilot/sources/cwa.py`，#55 已結案） |
| 受審 Subject | Detached HEAD `361f526`（correction BASE `fa30069`）；受審修正 commit：**`e3be46e`**（僅修改 `experiments/cwa_probe/probe.py` 與 `tests/test_cwa_probe.py`）。Worklog commit `e019fac` 僅更新 `docs/governance/records/worklog/issue-56.md`（cycle 2 第 13 節）。先前 R1 受審 subject 為 `94693ef`（R1 record：`docs/governance/records/audit/issue-56-c1-r1.md`）。Run record commit `361f526` 不屬本次受審 subject |
| Audit 種類 | **R2 closure review，cycle 2**（依治理 §4；**非**重新全面審查，亦**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8） |
| 高風險類別 | **H-1**（讀取憑證、送出請求，判定 3.1 第 1、2 項；另涉及第 3 項寫出回應與摘要）、**H-3**（技術檢查的陳述，判定 3.3 第 3 項）；依 `decision-20261117-high-risk-categories.md` §5 確認無回歸 |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 30（Bindings m8 生效）、105、107、109、111、114、127、132、133、135、136（派工者 `tmp_path` 證據）、140（本次 R2 派工） |
| 日期 | 2026-11-28（+08:00） |

## 1. Assurance（Independence 與 Model Diversity）

- **(a) Context Independence（治理 §2.3 四項 properties）**
  1. **Independent context**：本次為全新 agy 對話（以 `--new-project` 啟動），未延續 R1 對話或 Executor context；派工 pack 僅提供契約、subject SHA、R1 record 與 worklog 路徑及核對項目，未夾帶結論。
  2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30 生效），agy 為 preferred `primary_reviewer`。本次 R2 派工之 session-level binding 證據由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 Run 7 事件 140；本 Reviewer 記為 **NOT VERIFIED（待派工者核對）**。
  3. **Autonomous access**：本 Reviewer 於專用 git worktree（`ag56r2`，無 `data/`、無 `.env`）中獨立重讀 R1 record、完整 `git diff fa30069..e3be46e`、修正後原始碼與測試、git 歷史，並自行執行目標測試與獨立突變驗證（所有突變複本與 pytest `--basetemp` 皆置於 agy 自身 scratch 目錄，未修改 worktree 任何追蹤檔）。
  4. **Self-written record**：本檔 `docs/governance/records/audit/issue-56-c2-r2.md` 由本 Reviewer 親自寫出，為本次於 worktree 中唯一新增的檔案。
- **(b) Model Diversity**
  - **Executor**：依 Run 7 事件 127、132、140 為 `gov-executor`（`claude-opus-5-5`／`high`，agentId `a54fbc6e0a1ce7cc2` 續接；派工者對 Executor 之正式 binding 核對紀錄不在本次受審範圍內）。
  - **Primary Reviewer**：agy `Gemini 4 Neon (Medium)`（session-level binding 證據待派工者於 Run 7 事件 140 補記）。
  - 因雙方本次派工之 binding 證據尚未由派工者完成最終核對紀錄，本 record **不宣稱 model diversity（no model diversity claim）**。

## 2. 審查範圍與執行之核對項目

本次 R2 依治理 §4 與派工範圍核對三項：(1) R1-56-01（CL-SRC-9）是否已完全解決；(2) Run 7 事件 136、140 新增之派工者證據（測試不依賴 `tmp_path` 位於 repo 之外，且保留未替換 `REPO_ROOT` 之真實 repo 拒絕檢查）是否成立；(3) 修正是否僅限範圍內檔案、未引入回歸且維持 R1 已接受之 H-1／H-3 防護，並判定 Executor 新增之 C-11。

### 2.1 指令與測試執行摘要

所有指令皆於本 worktree 內以 PATH 上之 `.venv\Scripts\python.exe` 於前景執行，無任何網路連線，未存取 `data/`、`.env` 或 worktree 以外之 repo 路徑，未執行 `experiments/` 下任何腳本。依派工 tool-use 指示，**不執行完整測試套件**（見第 5 節 NOT VERIFIED）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| Git 歷史與受審 commit 範圍 | `git log --oneline fa30069..361f526`、`git show --name-only --stat e3be46e`、`git show --name-only --stat e019fac`、`git status --short` | `e3be46e` 僅修改 `experiments/cwa_probe/probe.py` 與 `tests/test_cwa_probe.py`；`e019fac` 僅修改 `docs/governance/records/worklog/issue-56.md`；`361f526` 為 run record；工作區乾淨 |
| 完整 diff 檢視 | `git diff fa30069..e3be46e` | 僅涵蓋 CL-SRC-9（`_locations`、`_elements` 與 `periods`、`probe.py` 檔首說明）及 `tests/test_cwa_probe.py` 之 CL-SRC-9 測試／突變與 `REPO_ROOT` 替身／未替換核對 |
| 私有資料與金鑰閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| 目標測試（`-q`，scratch `--basetemp`） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pt1" tests/test_cwa_probe.py` | **`88 passed in 8.11s`**（exit 0） |
| 目標測試（`-rxX`，scratch `--basetemp`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pt2" tests/test_cwa_probe.py` | **`88 passed in 7.30s`**（exit 0；0 skipped、0 xfail、0 xpass） |
| xfail／skip 標記掃描 | `python -c "import re, pathlib; ... re.findall(r'\b(?:xfail\|skip\|skipif)\b', s)"` 掃描 `tests/test_cwa_probe.py` | **`[]`**（0 命中） |
| Worktree 內 `--basetemp` 實測（`.venv/tmp/basetemp-check`） | `New-Item -ItemType Directory -Force -Path ".venv\tmp"; python -m pytest -q -p no:cacheprovider --basetemp=".venv\tmp\basetemp-check" tests/test_cwa_probe.py`（另試 `.pytest_cache\basetemp-check`） | agy sandbox 拒絕在 worktree 內建立子目錄（`PermissionError: [WinError 5] 存取被拒`／`CreateDirectoryUnauthorizedAccessError`，`3 passed, 85 errors`，與 tool-use notes 所述已知 sandbox 限制一致；見下方逐字複本內建 `--basetemp` 驗證及第 5 節） |
| Repo 內 `--basetemp` 等價驗證（逐字複本） | 於 `<scratch>\r2_mut\work` 完整複製 `probe.py`、`test_cwa_probe.py` 與 `src/`（此時 `probe.REPO_ROOT == test.ROOT == <scratch>\r2_mut\work`），將 `--basetemp` 設於該 repo 內之 `<scratch>\r2_mut\work\.bt_inside_full` 執行全部 88 個測試 | **`88 passed in 7.37s`**（exit 0），直接證實測試在 `--basetemp` 位於 `REPO_ROOT` 之內時仍全數通過 |
| FM-6 凍結指紋核對 | `$env:PYTHONPATH="src"; python -c "... code_fingerprint(root) == fm['code']['files']; manifest_violations(fm); rule_t_file_sha256(fm_path)"` | 16 個檔完全相符（`True`）、`manifest_violations == []`、`FM-20261120-01.json` SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |

### 2.2 獨立突變驗證（於 agy scratch 暫存複本執行）

本 Reviewer 於 `<scratch>\r2_mut\work` 建立 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py` 與 `src/` 複本（worktree 檔案完全未動），先確認僅跑 AC 與防護測試（`-k "not test_mutation"`）之基線在 repo 外（`BASELINE_OUTSIDE`：`44 passed, 44 deselected in 2.60s`）與 repo 內（`BASELINE_INSIDE`：`44 passed, 44 deselected in 2.65s`）皆 `rc=0`，再逐一植入 7 項獨立突變：

| 突變 ID | 植入變更 | 結果 | 首次捕獲測試／說明 |
| --- | --- | --- | --- |
| M-R2-1 | `probe.py` `_locations` 找不到鍵名時改回傳 `{"count": 0, "first": []}` | **CAUGHT (`rc=1`)** | `2 failed`（首次：`test_ac[ac5 at most five locations]`；並由 `ac5 cl-src-9 not found is null` 捕獲） |
| M-R2-2 | `probe.py` `_elements` 找不到鍵名時改回傳 `[]` | **CAUGHT (`rc=1`)** | `2 failed`（首次：`test_ac[ac5 values]`；並由 `ac5 cl-src-9 not found is null` 捕獲） |
| M-R2-3 | `probe.py` `_elements` 元素找不到時段時 `periods` 改回傳 `listed`（`[]`） | **CAUGHT (`rc=1`)** | `4 failed`（首次：`test_ac[ac5 values]`；含 `ac5 cl-src-9 found keys counted`） |
| M-R2-4 | `probe.py` `_elements` 找到 `seconds == 0` 時改為 `None`（`... or None`） | **CAUGHT (`rc=1`)** | `1 failed`（`test_ac[ac5 cl-src-9 found keys counted]`） |
| M-R2-5 | `probe.py` 將 `REPO_ROOT` 改錯為 `parents[1]`（`experiments/cwa_probe`） | **CAUGHT (`rc=1`)** | `1 failed`（`test_ac[ac4 the true repository as raw dir]`） |
| M-R2-6 | `test_cwa_probe.py` 移除 `World._guard_reads` 的 `REPO_ROOT` 替身，並以 repo 內 `--basetemp` 執行 | **FAILS AS EXPECTED (`rc=1`)** | `33 failed, 11 passed`（首次：`test_ac[ac1 environment value used, .env not read]`），證明替身 `REPO_ROOT` 確實是讓測試不依賴 `tmp_path` 位置的必要修正 |
| M-R2-7 | `test_cwa_probe.py` 移除未替換檢查 `ac4 the true repository as raw dir` 並同時將 `probe.py` 的 `REPO_ROOT` 改錯為 `parents[1]` | **UNCAUGHT WHEN DROPPED (`rc=0`, 43 passed)** | 證明未替換檢查確實不可缺少：移除它會讓錯誤的 `REPO_ROOT` 逃過所有替身測試 |

## 3. R2 逐項核對結論

### 3.1 R1-56-01（CL-SRC-9）結案核對

- **實作核對**：
  - `experiments/cwa_probe/probe.py:414-421`：`_locations(data)` 在找不到 `_LOCATION_NAME_KEYS`（`locationname`、`countyname`）鍵名時回傳 `None`（JSON `null`），絕不回傳 `{"count": 0, "first": []}`。
  - `experiments/cwa_probe/probe.py:443-477`：`_elements(data)` 在找不到 `_ELEMENT_NAME_KEY`（`elementname`）鍵名時回傳 `None`（JSON `null`）；元素內找不到同時具 `StartTime` 與 `EndTime` 的項目時，`periods` 為 `None`（JSON `null`），絕不為 `[]`。找到 `StartTime == EndTime` 時 `seconds` 計算為 `0`（整數）並保留為 `{"seconds": 0, "count": 1}`。
  - `experiments/cwa_probe/probe.py:490-508`：`_sun(data)` 未更動，原本即於找不到對應鍵名時回傳 `None`。
  - `experiments/cwa_probe/probe.py:17-21`：模組說明已同步說明 `key_tree` 為權威輸出（CL-SRC-9），假設鍵名不存在時對應欄位（含 `periods`）為 `null`。
- **測試與突變核對**：
  - `tests/test_cwa_probe.py:795-816`（`check_cl_src_9_assumed_key_names_not_found_are_null`）以無假設鍵名之合成回應（僅含 `StationName`／`MetricName`）同時驗證直接呼叫 `summarize_reply` 與完整 `world.run`，斷言 `locations`、`elements`、`sun` 皆為 `None`、`key_tree` 完整保留、且摘要不含 `"count": 0`、`"elements": []`、`"periods": []`。
  - `tests/test_cwa_probe.py:819-833`（`check_cl_src_9_found_keys_give_their_counts`）驗證找到鍵名時正確計數、找到 0 秒時段時 `seconds == 0`（非 `None`）、找到元素但無 `StartTime`/`EndTime` 時 `periods is None`。
  - `tests/test_cwa_probe.py:704-707, 721, 727, 743-745, 790` 同步更新既有檢查；`tests/test_cwa_probe.py:1110-1120` 新增 4 項 CL-SRC-9 突變皆被捕獲；本 Reviewer 獨立突變 M-R2-1～M-R2-4 亦全部捕獲。
- **結論**：**R1-56-01 已完全解決（CLOSED）**。

### 3.2 Cycle 2 派工者證據（`tmp_path` 位置獨立性，Run 7 事件 136、140）

- `tests/test_cwa_probe.py:218-219, 238`：`World` 於 `tmp_path/real-repo/src` 建立 `REPO_ROOT` 替身，並在 `World._guard_reads` 的 `monkeypatch.context()` 中暫時將 `module.REPO_ROOT` 指向 `self.real`（執行後自動還原），使測試不再假設 `tmp_path` 位於 repo 之外；`check_raw_dir_is_outside_the_repository_existing_and_empty`（`test_cwa_probe.py:632, 640`）仍驗證 `world.real / "src"` 以 `"inside the repository"` 拒絕。
- `tests/test_cwa_probe.py:645-655`（`check_the_true_repository_is_refused_as_raw_dir`）：不替換 `REPO_ROOT`，直接斷言 `module.REPO_ROOT == ROOT`，並以真實 repo 的 `ROOT / "src"` 呼叫 `module.run`，確認回傳 exit 2、`opener.calls == []`、`environ.asked == []`、stderr 含 `"inside the repository"`。
- 由逐字複本之 repo 內 `--basetemp` 驗證（`88 passed in 7.37s`）與突變 M-R2-5、M-R2-6、M-R2-7 證實上述兩項保護皆有效且缺一不可。
- **結論**：**通過（PASS）**。

### 3.3 無回歸、範圍邊界、H-1／H-3 與 Executor C-11 判定

- **範圍邊界**：`git show --name-only e3be46e` 僅含 `experiments/cwa_probe/probe.py` 與 `tests/test_cwa_probe.py`；FM-6 16 檔指紋不變；私有資料閘門計數為 0。
- **H-1 與 H-3 無回歸**：`git diff fa30069..e3be46e` 未動及 `load_key`、`key_forms`、`_holds_key`、`check_requests`、`check_raw_dir`、`check_summary_out`、`check_key_env_name`、`_probe`、`run`、`TITLE`、`STATEMENT`、`STOP_NOTES`、匯入清單或 `CwaClient` 呼叫路徑；全部 88 個測試（含 43 項 H-1／H-3 突變與無網路封鎖）均通過，R1 接受之 H-1 與 H-3 性質完全維持，且 H-3 結構摘要之 CL-SRC-9 瑕疵已消除。
- **Executor Concern C-11 判定**（`worklog/issue-56.md` §13.4）：**Within contract**。依既已接受之 D-56-12 辨認規則，地點與時段項目皆以對應鍵名存在與否定義，鍵名存在時計數必然 ≥ 1，故 `locations.count` 本不會出現「找到但為 0」；測試以找到之 0 秒時段（`StartTime == EndTime` → `seconds: 0`）驗證找到零值維持 `0` 不變 `null`，並以最小值 `count == 1` 驗證地點計數，完全符合 CL-SRC-9 且未更動 D-56-12。

## 4. Findings

- **Blocking findings**：無（0 項）。R1-56-01 狀態：**CLOSED**。
- **Non-blocking findings**：無（0 項）。
- **Routing signals**：無（0 項）。

## 5. NOT VERIFIED 項目

| 項目 | 原因 | Required Authority |
| --- | --- | --- |
| 完整測試套件（`python -m pytest -q`） | 依派工 tool-use 指示，先前 agy session 在 sandbox 執行完整 pytest 曾停滯，故本次僅於前景執行目標測試檔（`tests/test_cwa_probe.py`，88 passed）；完整套件結果由派工者另行於 run record 提供 | Orchestrator／派工者 |
| 本次 agy R2 派工之 session-level binding 證據（Bindings §3.3 (3)） | 依 Bindings §3.3 (3) 與派工指示，須由派工者於本 session 結束後核對並記入 Run 7 事件 140 | Orchestrator／派工者 |
| 直接於 `ag56r2` worktree 內以 `--basetemp=.venv/tmp/basetemp-check` 執行 pytest | agy sandbox 禁止於 worktree 目錄內建立暫存子目錄（`PermissionError: [WinError 5]`，與 tool-use notes 所述已知 sandbox 限制一致）；本 Reviewer 已改於 agy scratch 之逐字複本內以 repo 內 `--basetemp` 完成等價驗證（`88 passed in 7.37s`），並確認 worktree 內實際執行結果仍待派工者完整套件環境佐證 | Orchestrator／派工者 |
| 氣象署正式伺服器之真實回應結構與行為（header 授權、嚴格 JSON、無 User-Agent、是否回顯授權碼、實際鍵名） | 本 Ticket 排除真實執行且禁止任何網路連線；留待 W-SRC-PROBE（SPEC-SRC §5.4、D-13、D-14）核對 | Design Authority（若探測不符時）／acceptor（D-3、D-13、D-14） |
| GitHub 上 Issue #56 的即時遠端內文 | 禁止網路與 GitHub 呼叫；本次係依派工所附逐字內文（UTF-8 SHA-256 `7727073e…d5ea`，與 Run 7 §4 相符）審查 | Orchestrator |

Verdict: PASS
