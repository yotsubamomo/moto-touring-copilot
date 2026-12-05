# Audit Record — Issue #69（SRC-8）：CWA 查詢參數名稱修正、`A-B0062-001` 時間參數拒絕與鄉鎮層級預報資料集（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md`：§5.0 共通規則、§11 CL-SRC-1～12、§12 SPEC-SRC v2 含 DD-SRC-5～10、§13 CL-SRC-13～21 含 SRC-8 表、CL-SRC-17、CL-SRC-18、CL-SRC-19、CL-SRC-20、CL-SRC-21）→ GitHub Issue #69（body UTF-8 SHA-256 `150329624da83bb9507069dbd0d400ed780ebfa3ca161ec7943beb0726516af7`，與 run record §4 一致）；另引用高風險類別決議（`decision-20261117-high-risk-categories.md` §3–§5）與 W-SRC-APIDOC worklog（`docs/governance/records/worklog/20261128-src-apidoc.md` §3.3） |
| Subject | Worktree `ag69r1`，detached HEAD `05e04e9`，BASE `e52d2ac`；**受審實作 commit `8fba2949a0ba6b2bec682d24743d6c1431a18f8c`（`8fba294`）**（修改 `src/moto_copilot/sources/cwa.py`、`src/moto_copilot/sources/forecast.py`、`experiments/cwa_probe/probe.py`、`tests/test_sources_cwa.py`、`tests/test_cwa_probe.py`、`tests/test_sources_forecast.py` 共 6 檔）；worklog commit `20b73c1` 僅新增 `docs/governance/records/worklog/issue-69.md`。其他 commits（DA 裁決 `1721588`、run record 紀錄 `a9dadf6`、`05e04e9`）與主 checkout 中未提交之 SRC-6／WX-3 檔案均不屬本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9 O-7） |
| 高風險類別 | **H-1**（判定 3.1 第 2 項：請求 URL 與查詢參數名稱決定方式；授權碼僅留在 `Authorization` header，不進 URL、錯誤訊息、log 或摘要）、**H-4**（判定 3.4：拒絕而不猜測——`A-B0062-001` 拒絕時間參數；`DATASETS` 封閉對照決定 `level` 與 `for_rule3`，不符結構的回應整份拒絕） |
| 派工參照 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 189（前置事件 179、182、183、188） |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查在以 `--new-project` 啟動的全新 agy conversation 中獨立執行；派工 pack 僅提供契約鏈、受審 commit SHA、worklog 路徑與檢查項目，未預設任何結論，所有判斷皆由本審查者直接檢視原始碼、diff、測試與獨立突變驗證而得。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 189）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record，因此由本審查者記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查者在獨立 git worktree（`ag69r1`）內自行讀取原始碼、測試、契約、worklog 與 git 歷史，並在前景執行目標測試與獨立突變測試。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、未執行 `experiments/` 下任何腳本、未讀取 worktree 以外之專案路徑（僅使用本 session 的 agy scratch 目錄存放 pytest `--basetemp`、驗證腳本與獨立突變複本）。
4. **Self-written record**：本審查紀錄由本審查者直接寫入 `docs/governance/records/audit/issue-69-c1-r1.md`，未修改、未 stage 或 commit worktree 中任何其他檔案。

### (b) Model Diversity

- **Executor 實際 model**：`claude-opus-5-5`／`high`（依 run record 事件 183、188 與 `worklog/issue-69.md` §2；Executor 的全程 binding 核對由派工者記錄，屬本次審查範圍之外）。
- **Primary Independent Reviewer 實際 model**：agy（Gemini 4 Neon (Medium)，派工 pack 標示 `gemini-4-neon-medium`，依 Bindings m8／m9 O-7；session 層級 binding 證據待派工者於回傳後核對）。
- **結論**：因本次審查之 binding 證據尚未由派工者完成最終核對，**no model diversity claim**（不作 model diversity 宣稱）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- |
| Git subject、檔案範圍、SHA-256 與換行 | `git log -n 10 --oneline`；`git diff --stat e52d2ac..05e04e9`；`git diff --stat e52d2ac..8fba294`；`git show --name-status 8fba294`；`git show --stat 20b73c1`；`git ls-files --eol <6 檔>`；Python 計算 6 檔 SHA-256 | HEAD `05e04e9`；`8fba294` 僅修改 SRC-8 表列 6 檔（全為 LF）：`src/moto_copilot/sources/cwa.py`（`cb98e277…1bf0`）、`experiments/cwa_probe/probe.py`（`98928430…02d5`）、`src/moto_copilot/sources/forecast.py`（`4c635eab…8fa1`）、`tests/test_sources_cwa.py`（`3cae5767…13c2`）、`tests/test_cwa_probe.py`（`3a456414…94c1`）、`tests/test_sources_forecast.py`（`a2f52276…07d8`），與 worklog §11 雜湊逐一相符；`20b73c1` 僅新增 `docs/governance/records/worklog/issue-69.md`。未觸及 `sources/__init__.py`、`fuel.py`、`dusk.py`、`stations.py`、`experiments/e2/`、FM-6 或兩個 `prompts.py` |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| 目標測試（前景，兩輪） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pt1 tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_forecast.py`；`python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pt2 tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_forecast.py` | 兩輪皆 **`779 passed`**（16.78s／16.06s），exit 0，無 failed／error／skipped／xfail（依派工 tool-use notes 一律於前景加上 `-p no:cacheprovider --basetemp=<scratch>` 執行） |
| xfail／skip 標記檢查 | Python 掃描三個測試檔中 `xfail`、`skipif`、`mark.skip`、`pytest.skip` | 三檔皆為 **`0`** 處 |
| FM-6 與兩個 `prompts.py` 指紋核對 | `PYTHONPATH=src python -c "..."` 呼叫 `moto_copilot.contracts.freeze_manifest.code_fingerprint('.')` 與 `manifest_violations(m)` 並計算兩個 `prompts.py` SHA-256 | `FM-6 match: True count: 16`；`manifest_violations: []`；`src/moto_copilot/planner/llm/prompts.py` 為 `de316c50…c1b3`、`experiments/e2/prompts.py` 為 `d0224234…5c7c`（均未變動） |
| `DATASETS` 與 W-SRC-APIDOC §3.3 獨立交叉核對 | 獨立腳本 `scratch/verify_diff_and_table.py` 解析 `docs/governance/records/worklog/20261128-src-apidoc.md` §3.3 Markdown 表 22 列並與 `forecast.DATASETS` 及註解比對 | 解析得 **22 列**、組成 **46 項**（2 `county`＋44 `township`），`DATASETS == expected: True`、`F-D0047-093 in DATASETS: False`、22 縣市註解零不符（`[]`） |
| 既有測試 diff 全量核對（CL-SRC-20） | `git diff -U0 e52d2ac..8fba294 -- tests/test_sources_cwa.py tests/test_cwa_probe.py tests/test_sources_forecast.py` 逐一對照 `worklog/issue-69.md` §8.1 | 所有被修改或刪除的既有行均與 worklog §8.1 逐一吻合：僅含小寫參數名稱改為新名稱（CL-SRC-17）與 CL-SRC-20 核准之三處既有斷言延伸；無其他既有斷言被刪除或放寬 |
| 獨立突變測試（16 項，scratch 複本） | `python <scratch>/mutate_src8.py` 於 agy scratch 複本先驗證 unmutated baseline（`779 passed in 17.03s`），再逐一套用 16 項 H-1／H-4 突變並以 `pytest -x -q -rf --tb=no -p no:cacheprovider --basetemp=...` 執行 | **`16/16 caught`**（詳見第 4 節）；worktree 檔案全程未被修改 |
| 完整 pytest 套件 | **NOT RUN by Reviewer** | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），故本審查者未執行完整套件；完整套件結果由派工者另行於 run record 提供（見第 7 節） |

## 3. SRC-8 AC(1)–(6)、CL-SRC-17～21 與高風險類別（H-1、H-4）逐項核對

### 3.1 SRC-8 範圍與 AC(1)–(6) 核對

| 項目 | 契約要求 | 程式碼與測試證據（file:line） | 判定 |
| --- | --- | --- | --- |
| AC(1) 查詢參數名稱、編碼與 header | `location_names`、`element_names` 寫進 URL 為 `LocationName=`、`ElementName=`，不含小寫；Python 參數名稱、值編碼與檢查照舊；授權碼仍只在 `Authorization` header | `cwa.py:110`（`QUERY_NAMES` 首二項為 `"LocationName"`, `"ElementName"`）、`cwa.py:237-240`（`LocationName=`／`ElementName=` 搭配原有 `quote(",".join(...), safe=_QUERY_SAFE)` 與 `_check_names`）、`cwa.py:322-328`（Python 參數名維持 `location_names`/`element_names`，授權碼僅置於 `headers = {"Authorization": self.__api_key}`）。測試：`test_sources_cwa.py:1208-1276`（5 個資料集逐字 URL 與 `parse_qsl`、256 種組合、`http.client` 實際線上位元組、AST 字面值無小寫名稱、15 案 `BAD_VALUES`） | **符合** |
| AC(2) `A-B0062-001` 時間參數拒絕（CL-SRC-18、CL-SRC-21） | `A-B0062-001` 給任何非 `None` 之 `time_from`／`time_to` 在送出前拒絕（固定訊息）；`dates` 照常接受；其他資料集（含預報資料集）之 `time_from`／`time_to` 照常接受 | `cwa.py:112`（`SUN_DATASET_ID = "A-B0062-001"`）、`cwa.py:224-225`（於 `_request_url` 緊接 `_check_dataset_id` 後檢查 `dataset_id == SUN_DATASET_ID and (time_from is not None or time_to is not None)`，拋固定訊息 `ValueError`，不重複輸入值與代號，且 `probe.py:279` 共用此檢查）。測試：`test_sources_cwa.py:1278-1343`（18 案單邊／雙邊／非時間／空字串／int 皆在送出前拒絕且 opener 呼叫 0 次、`dates` 62 天與 `None` 接受、7 個其他資料集含 `F-D0047-*` 與 `A-B0062-002` 接受時間區間、優先於其他錯誤檢查） | **符合** |
| AC(3) 探測工具 `--request` 與摘要 | 接受 `LocationName`、`ElementName`，拒絕舊小寫名稱；順序與「各一次」規則照舊；摘要 `request` 依新名稱 | `probe.py:131, 134, 197-198, 221, 263-281`：`REQUEST_PARTS` 與 `_LIST_PARTS` 改為 `LocationName`、`ElementName`；`check_requests` 以 `name not in REQUEST_PARTS or REQUEST_PARTS.index(name) <= last` 拒絕小寫與亂序／重複，並呼叫 `_request_url(request.dataset_id, **request.query)` 擋下 `A-B0062-001` 時間區間；`Request.as_summary` 使用新鍵名。測試：`test_cwa_probe.py:1350-1479`（新名稱發送與摘要、27 種壞請求含小寫／異大小寫／亂序／重複／空值／控制字元／`A-B0062-001` 時間區間置於第 1 與第 3 位置皆 exit 2 且送出 0 次、W-SRC-PROBE-2 三請求核對、`REQUEST_PARTS == cwa.QUERY_NAMES`、7 項 `SRC8_MUTANTS`） | **符合** |
| AC(4) `DATASETS` 46 代號與 `township` 解析（CL-SRC-19） | `DATASETS` 恰為 46 代號（2 `county`＋44 `township`），與 `20261128-src-apidoc.md` §3.3 表逐一相同（測試中寫出整張表）；`F-D0047-093` 不加入；新代號合成回應解析為 `level == "township"`；模組說明改引用 CL-SRC-19 (2)；解析／合併／查詢程式不變 | `forecast.py:10-17, 104-153`（46 項逐列寫出，2 `county`＋44 `township`，`F-D0047-093` 不在表中；說明改引用 CL-SRC-19 (2)；`parse_forecast`／`merge`／`pop_for`／序列化程式碼在 diff 中零改動）。本審查獨立解析 `20261128-src-apidoc.md` §3.3 驗證 46 項完全相符。測試：`test_sources_forecast.py:935-1063`（完整 22 列 `APIDOC_TOWNSHIP_TABLE`、9 案表外代號含 `F-D0047-093` 拒絕、全部 44 個新代號合成回應皆為 `level == "township"` 且 `for_rule3 is True`、南投縣配對合併／查詢／快照 round-trip、縣市與鄉鎮不得混用／合併、5 案不符結構／`success=false` 整份拒絕、docstring 引用檢查） | **符合** |
| AC(5) 既有測試改動（CL-SRC-17、CL-SRC-20） | 斷言小寫名稱處改為新名稱並於 worklog 逐一列出；其餘僅允許 CL-SRC-20 核准的三處既有斷言延伸，不刪除或放寬其他既有測試 | 經 `git diff -U0 e52d2ac..8fba294` 逐行比對 `worklog/issue-69.md` §8.1：(1) 所有小寫名稱改動均已逐一列出；(2) 三處 CL-SRC-20 延伸完全符合裁決——`test_sources_forecast.py:370`（`F-D0047-001` → `F-D0047-093`）、`test_sources_forecast.py:605-606`（`{d for d, (level, _, _) in FC.DATASETS.items() if level == "county"} == {SHORT, LONG}`，保留 `==` 與後續 5 行）、`test_sources_cwa.py:819-820`（先斷言 `code.count("LocationName") == 2`，僅移除 `'LocationName='` 與 `'LocationName'` 兩字面值再掃描 `Location` 等禁詞）；(3) 無任何其他既有斷言被刪除或放寬，0 處 skip／xfail | **符合** |
| AC(6) 凍結範圍與無網路 | 兩個 `prompts.py`、FM-6、`experiments/e2/` 不變；不連網 | `git diff --stat e52d2ac..8fba294` 僅含 6 檔；FM-6 16 檔指紋與兩個 `prompts.py` SHA-256 皆未變動；三測試檔均有 autouse `no_network` guard 與替身 opener；`test_sources_cwa.py:1345-1356` 確認無環境變數／檔案存取與輸出 | **符合** |

### 3.2 高風險類別 H-1、H-4 最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-1（憑證、機密與付費呼叫）**：
  - Diff 與三個測試檔中無任何真實憑證值，僅使用合成 `FAKE_KEY`；無付費 API 呼叫。
  - 授權碼僅置於 `Authorization` header（`cwa.py:328`），不出現在 URL、拒絕訊息（固定文字，不回顯輸入與代號）、log 或探測摘要中；端點 `ENDPOINT`（`cwa.py:88`）維持常數、不可被環境變數或參數覆寫。
  - `probe.py` 在讀取授權碼之前即執行 `check_requests`（`probe.py:644-648`），舊小寫名稱與 `A-B0062-001` 時間參數皆於讀取環境／`.env` 前拒絕。
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 **`0`**。
- **H-4（決策關卡的 fail-closed 語義）**：
  - `A-B0062-001` 搭配任何非 `None` 之 `time_from`／`time_to`（含空字串 `""`、日期形式或非字串型別）均在送出前拒絕，不以錯誤格式送出；僅限 `A-B0062-001` 符合 CL-SRC-21。
  - `forecast.DATASETS` 嚴格區分 2 個 `county` 與 44 個 `township` 代號；`for_rule3` 僅對 `township` 為 `True`；縣市與鄉鎮快照不可合併或混用；元素或時段長度不符代號定義之回應整份拒絕（`ForecastError("structure")`），不回傳部分資料或不補預設值。
  - 用語檢查：未引入「官方警特報」、`ETA_safe`、百分位數等違規宣稱；既有 `forecast.NOTE` 與 `probe.STATEMENT` 皆未改動。

## 4. 獨立突變驗證（scratch 複本，16/16 皆被抓到）

於本 session 的 agy scratch 目錄建立複本（不觸及 worktree 任何檔案），先確認未突變 baseline 全數通過（`779 passed in 17.03s`），再逐一對 `cwa.py`、`probe.py`、`forecast.py` 植入 16 項 H-1／H-4 突變並以對應測試檔驗證：

| 編號 | 類別與檔案 | 突變內容 | 結果 | 首批抓到的測試 |
| --- | --- | --- | --- | --- |
| M01 | H-1 `cwa.py` | `LocationName=` 改回小寫 `locationName=` | CAUGHT | `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query[locations1-...]` |
| M02 | H-1 `cwa.py` | `ElementName=` 改回小寫 `elementName=` | CAUGHT | `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query[locations2-...]` |
| M03 | H-1 `cwa.py` | 將授權碼同時放入請求 URL | CAUGHT | `test_ac1_the_url_is_exactly_the_endpoint_the_dataset_id_and_the_query[locations0-...]` |
| M04 | H-1 `cwa.py` | `A-B0062-001` 拒絕訊息回顯 `time_from` 與 `dataset_id` | CAUGHT | `test_src8_ac2_a_time_range_for_a_b0062_001_is_refused_before_sending[2031-01-01T00:00:00-time_from]` |
| M05 | H-4 `cwa.py` | 移除 `A-B0062-001` 時間參數拒絕（接受 `time_from`/`time_to`） | CAUGHT | `test_src8_ac2_a_time_range_for_a_b0062_001_is_refused_before_sending[2031-01-01T00:00:00-time_from]` |
| M06 | H-4 `cwa.py` | 以 truthiness 取代 `is not None`（使 `""` 通過） | CAUGHT | `test_ac5_ast_no_environment_file_log_or_print_access` |
| M07 | H-4 `cwa.py` | 僅兩者皆給才拒絕（單給 `time_from` 通過） | CAUGHT | `test_src8_ac2_a_time_range_for_a_b0062_001_is_refused_before_sending[2031-01-01T00:00:00-time_from]` |
| M08 | H-4 `cwa.py` | 改以前綴 `A-B0062` 比對（誤拒 `A-B0062-002`） | CAUGHT | `test_ac5_ast_no_environment_file_log_or_print_access` |
| M09 | H-1 `probe.py` | 接受小寫 `locationName` | CAUGHT | `test_ac[ac2 bad requests refused]` |
| M10 | H-4 `probe.py` | 略過送出前 `_request_url` 檢查（送出 `A-B0062-001;timeFrom`） | CAUGHT | `test_mutation_an_unchanged_copy_passes_every_check` |
| M11 | H-1 `probe.py` | 摘要 `request` 寫出小寫 `locationName` | CAUGHT | `test_ac[ac2 good requests sent as given]` |
| M12 | H-4 `forecast.py` | 刪除鄉鎮代號 `F-D0047-087` | CAUGHT | `test_src8_ac4_datasets_is_exactly_the_46_ids_of_the_apidoc_table` |
| M13 | H-4 `forecast.py` | 加入表外代號 `F-D0047-093` | CAUGHT | `test_ac2_a_dataset_outside_the_closed_table_is_a_failure[F-D0047-093]` |
| M14 | H-4 `forecast.py` | 將鄉鎮代號 `F-D0047-021` 標為 `county` | CAUGHT | `test_ac5_the_two_county_datasets_are_county_and_township_cannot_be_claimed_from_them` |
| M15 | H-4 `forecast.py` | 將縣市代號 `F-D0047-089` 標為 `township` | CAUGHT | `test_ac1_the_synthetic_3_hour_reply_is_parsed` |
| M16 | H-4 `forecast.py` | 將 1 週鄉鎮代號 `F-D0047-023` 改配 3 小時元素與長度 | CAUGHT | `test_src8_ac4_datasets_is_exactly_the_46_ids_of_the_apidoc_table` |

## 5. Executor Concerns（C-3～C-6）判定

C-1 與 C-2 已由 Design Authority 裁決為 CL-SRC-20 與 CL-SRC-21（`derivation-spec-src.md` §13，commit `1721588`，run record 事件 189）；以下就 C-3～C-6 判定：

- **C-3（氣象署是否實際依 `LocationName`、`ElementName` 篩選）**：**Within contract（NOT VERIFIED）**。符合 CL-SRC-17 (1) 誠實標示限制，留待 W-SRC-PROBE-2 離線核對（CL-SRC-19 (4)(a)）。
- **C-4（南投縣以外 42 個鄉鎮代號的回應結構屬假設）**：**Within contract（NOT VERIFIED）**。與 CL-SRC-19 (2) 明示之假設一致，且 `parse_forecast` 具 fail-closed 把關（不符結構即整份拒絕）。
- **C-5（`test_cwa_probe.py::check_src8_the_plan_requests_pass_the_checks` 使用 W-SRC-PROBE-2 計畫之真實請求字串，含 `2026-12-01`～`2027-01-31` 共 62 個日期與 `F-D0047-021`／`-023`）**：**Acceptable（Within contract）**。理由：(1) 內容僅為 CL-SRC-19 (3) 計畫之公開資料集代號、公開氣象元素名稱與日曆日期文字，不含任何私有騎乘資料（H-2）、憑證（H-1）或氣象署真實回應資料（DD-SRC-10）；(2) 測試僅經 `check_requests` 與替身 opener（搭配合成 `OK3` 回應），全程無網路；(3) 直接驗證關鍵路徑下一步（W-SRC-PROBE-2）的實際 `--request` 輸入可通過送出前檢查，具實質價值。
- **C-6（並行：Executor 執行完整 pytest 時主 checkout 含有未 commit 之 SRC-6 檔案）**：**Within contract（交派工者確認）**。已核對受審 commit `8fba294` 僅含 SRC-8 的 6 檔，不含 SRC-6 任何檔案；乾淨狀態下的完整套件驗證由派工者於 run record 另行確認。

## 6. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（run record 事件 189）與 Executor 之 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件 | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），本審查者未執行完整套件；由派工者另行於 run record 提供補充證據 | Orchestrator（派工者） |
| 氣象署伺服器是否實際以 `LocationName`、`ElementName` 篩選（C-3） | 本審查禁止連網；屬 W-SRC-PROBE-2 離線核對範圍（CL-SRC-19 (4)(a)） | Design Authority（若 W-SRC-PROBE-2 發現未篩選時依 CL-SRC-19 (4)(a) route） |
| 南投縣以外 42 個鄉鎮資料集之實際回應結構（C-4） | 本審查禁止連網且無真實回應檔；屬 W-SRC-PROBE-2／W-E2-WX 核對範圍（CL-SRC-19 (2)） | Design Authority（若日後遭 `parse_forecast` 拒絕時 route） |
| 私有騎乘資料（`data/`） | 不在本 worktree 內且禁止存取；SRC-8 不需要私有資料 | acceptor（RB-7，若未來需要） |

Verdict: PASS
