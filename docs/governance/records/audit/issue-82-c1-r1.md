# Audit record — Issue #82（CONF-1）R1 獨立審查（cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md`：§5 DD-CONF-1～DD-CONF-6、§6.0、§6.1、§10、§16 CL-CONF-1～3、§17 CL-CONF-4～5，含 `decision-20261203-issue82-qda.md` commit `fdf85a0` 與 `decision-20261117-high-risk-categories.md` §3～§5）→ GitHub Issue #82（body UTF-8 SHA-256 `6c0cf114abbc3bfcb3b27b6adcb386ce3fb4aeaa31a74c51fc8dc67b49fe844e`） |
| Subject | Worktree `ag82r1` detached HEAD `9f79433261d4ee0ebf52df084d6b526ac407881c`；BASE `69ef8de`；受審實作 commit `19799be`（新增 `src/moto_copilot/product/files.py`、`config.py`、`components.py`、`tests/product_synthetic.py`、`tests/test_product_files.py`、`tests/test_product_components.py`）；worklog commit `763b8e9`（`docs/governance/records/worklog/issue-82.md`） |
| Audit 種類 | Ticket independent audit，**R1**，**cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 派工來源 | Run record `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 352 |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 5 節）

- **(a) Context independence 四項 properties**：
  1. **獨立對話上下文**：以 `--new-project` 啟動全新 agy 對話，沒有共用 Executor 或 Orchestrator 的對話歷史。
  2. **獨立工作樹**：於專用 git worktree（`ag82r1`）內唯讀審查，無 `data/`、無 `.env`、無網路存取。
  3. **獨立讀取原始證據**：直接讀取契約文件、DA 裁決、實作原始碼與測試檔，並自行執行測試與獨立突變，不採信 Executor worklog 的未驗證主張。
  4. **獨立角色與工具路徑**：依 Bindings m8（run record 事件 30）由 agy 擔任 preferred `primary_reviewer`；本派工之 binding 證據由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 run record（事件 352），由本審查者記為 NOT VERIFIED（pending dispatcher）。
- **(b) Model diversity**：
  - Executor：依 worklog `issue-82.md` §2 與 run record 事件 347、351 為 `claude-opus-5-5`（Executor 之 binding 核對由派工者於 run record 記錄，不在本審查範圍）。
  - Primary Reviewer：agy Gemini 4 Neon (Medium)（`gemini-4-neon-medium`）。
  - 因本派工與 Executor 之正式 binding 證據均待派工者核對完成，本 record 記為 **no model diversity claim**（待派工者於 run record 完成 binding 核對）。

## 2. 審查範圍與執行紀錄

- **範圍**：CONF-1（#82）之 6 個新增檔案與 `src/moto_copilot/product/__init__.py`（確認未改動且符合 DD-CONF-1）、`docs/governance/records/worklog/issue-82.md`、SPEC-CONF v1 §5 DD-CONF-1～6、§6.0、§6.1 AC(1)～(8)、§16 CL-CONF-1～3、§17 CL-CONF-4～5，以及高風險類別 H-1、H-2、H-4（`decision-20261117-high-risk-categories.md` §5）。
- **未觸及範圍**：不審查其他並行或前期 commit（如 ING-3、ING-4、`tests/test_ing_integration.py` 等）；不修改任何追蹤中檔案；不讀取 worktree 以外路徑、不讀取 `data/` 或 `.env`、不執行 `experiments/`、不使用網路。
- **DA 裁決與已揭露事項**：`decision-20261203-issue82-qda.md`（`fdf85a0`，CL-CONF-4、CL-CONF-5）為契約的一部分，不列為 finding；Executor 於 push 前僅修正 commit message 的 amend（`344a4ab` → `19799be`）已於 worklog §4 與 run record 事件 351 揭露，不列為 finding。

### 2.1 自行執行之指令與結果

| # | 項目 | 指令（worktree `ag82r1` 前景執行） | 結果 |
| --- | --- | --- | --- |
| 1 | 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>\pt1 tests/test_product_files.py tests/test_product_components.py` | `1 failed, 274 passed in 16.42s`。唯一失敗為 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package` 第 555 行呼叫 `git ls-files --error-unmatch` 時遭 worktree sandbox 阻擋（`returncode=128`, `fatal: not a git repository: .../worktrees/ag82r1`）；第 546～551 行之路徑與 SHA-256 核對皆通過 |
| 2 | 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy scratch>\pt2 tests/test_product_files.py tests/test_product_components.py` | `1 failed, 274 passed in 13.52s`（同上，無 xfail/xpass/skip） |
| 3 | xfail／skip 標記檢查 | `Select-String -Path tests/test_product_files.py,tests/test_product_components.py -Pattern 'xfail\|skip'` | 0 筆命中（exit 0） |
| 4 | 檔案 SHA-256 核對 | `python -c "..."` 計算 6 個 CONF-1 檔、`product/__init__.py` 與 `stations-cpc-20261128.json` 之 SHA-256 | 全部與 worklog §3 及 AC(6) 完全一致：`__init__.py` `e6700688…c51a`、`files.py` `4dd4c823…074`、`config.py` `459045c5…88a`、`components.py` `a6e77f07…0a9`、`product_synthetic.py` `38ab64fb…b36`、`test_product_files.py` `c99e1419…824`、`test_product_components.py` `91c4b9b3…17a`、`stations-cpc-20261128.json` `b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1` |
| 5 | Git 相關檢查 | `git log --oneline -n 15 69ef8de..HEAD`、`git show --stat 19799be`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 皆因 worktree sandbox 無法存取主 repo 的 `.git/worktrees/ag82r1` 而失敗（exit 1，`fatal: not a git repository`）；記為 NOT VERIFIED，交派工者核對 |
| 6 | 完整 pytest 套件 | NOT RUN | 依派工說明，完整套件在 agy shell 中會停住，故不執行；由派工者另於全新 worktree 執行並記入 run record |

## 3. AC(1)～AC(8) 與 CL-CONF-4／CL-CONF-5 核對

| 項目 | 核對證據（`file:line` 與測試） | 結論 |
| --- | --- | --- |
| **AC(1)** 三種檔格式規則、固定錯誤訊息與 `repr` | `src/moto_copilot/product/files.py:54-165, 169-277`（`strict_json` 檢查 UTF-8、重複鍵、`NaN`/`Infinity`、BOM；`finite_number` 排除 `bool` 與 `inf`/`1e400`；`load_rider_profile` 與 `load_anchors` 封閉鍵集合與固定訊息，於 `except` 外拋出無 chained exception；`Anchors` 唯讀且值原樣不轉型符合 CL-CONF-2、`repr` 僅顯示計數）；`src/moto_copilot/product/config.py:51-177`（封閉鍵集合、`cap_usd > 0` 有限數、`reference` 僅驗 `docs/governance/records/` 相對路徑樣式、`AppConfig` 凍結 dataclass 且 `repr` 僅顯示各鍵是否為非 None、`PlannerSetting.__repr__` 固定為 `PlannerSetting()`）。測試 `tests/test_product_files.py:66-418`（152 個拒絕案例 + 接受案例）全數通過 | PASS |
| **AC(2)** 相對路徑解析、不展開特殊符號、`load_config` 只開設定檔 | `src/moto_copilot/product/config.py:155-177`（`folder = Path(os.path.abspath(path)).parent`，相對路徑為 `folder / given`，不呼叫 `expanduser`/`expandvars`/`glob`/`resolve`，除 `_read(Path(path))` 外不開啟或查詢任何檔案）。測試 `tests/test_product_files.py:422-542`（含 cwd 誘餌檔、`~`/`$VAR`/`${VAR}`/`%VAR%`/`*`/`?`、`open_log` 攔截 `open`/`os.open`/`stat`/`lstat`/`listdir`/`scandir`）全數通過 | PASS |
| **AC(3)** `load_components` 就緒與 BE-3 順序、`knowledge=null` | `src/moto_copilot/product/components.py:80-81`（`COMPONENT_CODES` 依 BE-3 順序後接 `knowledge`）、`269-353`（各項獨立載入，失敗不外漏例外且不保留半份狀態；`vocabulary` 核對 `check_vocabulary_for_profile`；`rule3` 拒絕 `county` 預報；`knowledge is None` 時回傳 ready 且 `components.knowledge is None`；除 `pace` 外載入後快取）。測試 `tests/test_product_components.py:90-279`（含 29 種單項損壞案例、多項損壞排序、全壞與全好）全數通過 | PASS |
| **AC(4)** `pace` 重核對、`pace_inputs()`、以 `pace_version` 快取、fail closed | `src/moto_copilot/product/components.py:330-387`（`readiness()` 每次呼叫 `_check_pace()`；`pace_inputs()` 驗證版本與上次核對相同，cache miss 時讀 `tracks()` 後再次呼叫 `store.current()` 確認中途未變更，否則拋出無 chained exception 之固定訊息 `RuntimeError(PACE_CHANGED)`／`PACE_NOT_READY`；快取僅保留當前 `pace_version`）。測試 `tests/test_product_components.py:283-401` 全數通過 | PASS |
| **AC(5) & CL-CONF-4** R-39-CONF-1 摘要與 BE-4 對照測試 | `src/moto_copilot/product/components.py:90-212` 之 `pace_summary_from` 與 `app/mtc_app/backend.py:79-224` 之 `profile_summary_from` 逐行比對規則一致（含 `_SCHEME = re.compile(r"curv-tercile-([0-9]{1,4})-([0-9]{1,4})")`）；不匯入 `app/`。常設比對測試 `tests/test_product_components.py:405-488` 實際匯入 `mtc_app.backend`，比對 27 種接受與拒絕案例及每一個欄位；`test_ac5_a_table_with_another_category_scheme_is_not_ready` 涵蓋 8 種不合格 `category_scheme`（皆使 `pace` 不就緒）。另見非阻斷 finding **R1-82-01**（`scheme five digits` 案例之測試強度） | PASS（含 non-blocking R1-82-01） |
| **AC(6)** 加油站快照追蹤檔與 SHA-256 | `src/moto_copilot/product/components.py:85, 95-97, 293-299` 固定讀取 `Path(_stations.__file__).with_name("snapshots") / "stations-cpc-20261128.json"` 並計算同一份位元組之 SHA-256；獨立計算結果為 `b9282ad847502f85a1b19a68596f9e678aa85b7c1a996243df6bd12e515e65d1`；`test_ac6_the_station_snapshot_does_not_depend_on_the_working_folder` 通過。惟 `git ls-files --error-unmatch` 因 sandbox 限制未能驗證（見 §6 NOT VERIFIED） | 內容 PASS；git 追蹤狀態 NOT VERIFIED |
| **AC(7)** 匯入限制（DD-CONF-1）與環境變數限制 | 逐行檢視 `product/__init__.py`、`files.py`、`config.py`、`components.py`：無 `experiments`、`app`/`mtc_app`、`logging`、`anthropic`、`print`、`sources.cwa`、`routing.valhalla`/`http_transport`、`planner.llm`。環境變數僅於 `components.py:228-230`（`bool(os.environ.get(API_KEY_NAME))`）讀取且 `planner is None` 時短路不讀。測試 `tests/test_product_components.py:593-844`（AST 檢查、`python -I` 子行程、`_Probe` 物件與 `CountingEnviron`）全數通過 | PASS |
| **AC(8)** 突變涵蓋 | 見第 4 節獨立突變結果：AC(8) 明列之四項突變與 H-1／H-2／H-4／CL-CONF-4 相關突變皆被測試殺死 | PASS |
| **CL-CONF-5** 既有型別 `repr`/`str` 不外洩 | 逐行閱讀 `files.py`、`config.py`、`components.py`：無任何處對 `RiderProfile`、`PlaceOption`、`PlaceVocabulary`、`KnowledgeBase`、`ProfileStore`、`ForecastSnapshot` 等既有型別呼叫 `repr()`/`str()` 並放入錯誤訊息、標準輸出、log 或回傳值；所有例外均為固定訊息且無 chained exception | PASS |
| **CL-CONF-3 & §6.0** 合成資料 | `tests/product_synthetic.py:30-166` 座標位於 10°N, 20°E 附近、時刻為 2030 年、地名皆以「合成」開頭、金鑰為 `"sk-test-not-a-key"`、全部檔案寫入 `tmp_path`；沿用 `tests/history_synthetic.py`（亦為 10°N, 20°E, 2030 年）已於 worklog D-10 寫明 | PASS |

## 4. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-1（憑證、機密與付費呼叫）**：
  - 6 個受審檔中不含任何真實憑證值；測試僅以 `monkeypatch` 使用假字串 `"sk-test-not-a-key"`。
  - `components.py:228-230` 僅以 `bool(os.environ.get("ANTHROPIC_API_KEY"))` 檢查非空，不讀取其值、不保存、不輸出、不寫 log；`config.planner is None` 時因 `components.py:312` 短路完全不讀環境變數；無其他環境變數讀取。
  - 不建立任何 API client、無端點設定、無網路與付費呼叫（`python -I` 與 socket guard 確認）。
  - `git ls-files` 檢查因 worktree sandbox 限制記為 NOT VERIFIED（交派工者）。
- **H-2（私有騎乘資料與位置）**：
  - `files.py` 不開檔；`load_config` 只開設定檔本身；相對路徑以設定檔所在資料夾解析，不展開 `~`、`$VAR`、`%VAR%`、`*`。
  - CONF-1 新增型別之錯誤訊息與 `repr` 不含路徑、座標、名稱或設定值；既有型別 `repr`/`str` 未進入錯誤或輸出（CL-CONF-5）。
  - 測試與合成產生器全部使用 `tmp_path` 與可追溯的 10°N/20°E、2030 年合成資料；不寫檔至設定資料夾。
  - `git ls-files` 私有資料檢查與真實私有騎乘資料之行為記為 NOT VERIFIED（見 §6）。
- **H-4（決策關卡的 fail-closed 語義）**：
  - 任一元件缺漏、格式錯誤、預報為 `county`、詞彙表與 Profile 不符、保存區無表／忙碌／不一致／非 `user-`／`category_scheme` 不合格、知識庫損壞、`planner` 為 null 或金鑰為空／缺席，均標記為對應之不就緒代號（依 BE-3 順序後接 `knowledge`），不保留失敗項目的半份狀態，不以預設值取代。
  - `pace` 每次 `readiness()` 重核對；`pace_inputs()` 在中途變更、忙碌或不一致時一律拋出固定訊息 `RuntimeError`（fail closed）。

## 5. 獨立突變測試（於 agy scratch 目錄副本執行）

於 `<agy scratch>/mut_repo` 複製受審相關檔案（不含 `data/` 與 `.env`），排除因無 git 儲存庫而失敗的 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package`，對照組 `M0_baseline` 通過（`274 passed, 1 deselected in 12.59s`）。

第一批 11 項突變（`run_mutations.py`）：

| # | 突變內容 | 結果 | 殺死之測試（`-x` 第一個失敗） |
| --- | --- | --- | --- |
| M1 | 拿掉 `check_vocabulary_for_profile` | KILLED | `test_ac3_each_broken_item_gives_only_its_code[vocabulary does not fit the profile (name)]` |
| M2 | `readiness()` 不呼叫 `_check_pace()` | KILLED | `test_ac4_an_update_after_readiness_shows_at_the_next_readiness` |
| M3 | 知識庫載入失敗時仍回傳 ready | KILLED | `test_ac3_each_broken_item_gives_only_its_code[knowledge missing]` |
| M4 | 相對路徑改以目前工作目錄解析 | KILLED | `test_ac1_a_good_configuration_gives_absolute_paths_and_the_planner_setting` |
| M5 | `load_config` 展開 `~` 與環境變數 | KILLED | `test_ac2_home_and_environment_variables_are_not_expanded[braces]` |
| M6 | `load_config` 額外呼叫 `os.listdir(folder)` | KILLED | `test_ac2_load_config_opens_only_the_configuration_file` |
| M7a | `_key_present()` 呼叫 `str()` 讀取金鑰值 | KILLED | `test_ac7_only_the_key_is_read_only_as_a_truth_and_nothing_is_written` |
| M7b | `_key_present()` 額外讀取其他環境變數 | KILLED | `test_ac7_only_the_key_is_read_only_as_a_truth_and_nothing_is_written` |
| M8 | `ConfigError("unreadable")` 訊息含路徑 | KILLED | `test_ac1_an_unreadable_configuration_is_a_fixed_error` |
| M9 | 對調 `COMPONENT_CODES` 中 BE-3 順序 | KILLED | `test_dd_conf_4_the_codes_are_be3_then_knowledge` |

第二批針對 `pace_summary_from`（R-39-CONF-1／CL-CONF-4），以 LF 行尾位元組寫入執行 `-k test_ac5`：

| # | 突變內容 | 結果 | 備註 |
| --- | --- | --- | --- |
| M10a | `_SCHEME` 改為 `curv-tercile-([0-9]{1,5})-([0-9]{1,4})` | **SURVIVED**（`12 passed`） | 對應 **R1-82-01**（`scheme five digits` 帶入 `rows` 而非 `None`，使下游段數不符遮蔽了正則上界檢查） |
| M10b | `_SCHEME.fullmatch` 改為 `_SCHEME.match` | KILLED（`1 failed`） | 被 `test_ac5_the_rules_are_those_of_profile_summary_from` 殺死 |
| M10c | `min_segments < 1` 改為 `min_segments < 0` | KILLED（`1 failed`） | 被 `test_ac5_the_rules_are_those_of_profile_summary_from` 殺死 |

突變副本已於執行結束時刪除。

## 6. Findings

無 blocking finding。以下 2 項為 Low／non-blocking findings：

### R1-82-01（Low，non-blocking）

- **依據條款**：SPEC-CONF v1 §6.1 AC(5)、§17 CL-CONF-4 (2)。
- **證據**：`tests/test_product_components.py:439` 之 `"scheme five digits"` 變體為 `({**header, "category_scheme": "curv-tercile-10000-20"}, categories, rows)`。在獨立突變 M10a 中，將 `components.py:91` 之 `_SCHEME` 從 `{1,4}` 放寬為 `{1,5}`（LF 行尾），執行 `pytest -k test_ac5` 得到 `12 passed`（存活），原因是傳入非空 `rows` 後，`classify(..., 10000, 20)` 導致各類段數與 `counts` 不符而拋出 `_Refused`，遮蔽了 4 位數正則上界的直接比對。實作本身（`components.py:91`）與 `app/mtc_app/backend.py:80` 完全一致，且 M10b／M10c 皆被殺死。
- **建議修正**：於 `tests/test_product_components.py` 的 `_variants()` 加入 `rows=None` 的五位數 `category_scheme` 變體（例如 `"scheme five digits without rows"`），使正則 `{1,4}` 上界與 `mtc_app.backend.profile_summary_from` 直接受測。
- **Disposition 與 Owner**：本 cycle accept-as-is（不延長 cycle）；日後經授權修改 `tests/test_product_components.py` 時補上，owner = Executor。

### R1-82-02（Low，non-blocking）

- **依據條款**：SPEC-CONF v1 §6.0（worklog 正確記錄測試對應）。
- **證據**：`docs/governance/records/worklog/issue-82.md:95` 記錄 `test_ac5_a_table_with_another_category_scheme_is_not_ready[4]`（並僅列 4 種案例），惟實際 `tests/test_product_components.py:490-499` 之 `SCHEMES` 含 8 種案例（Executor 於 worklog §8.2 第二輪擴充測試後，未同步更新 §5 表格之參數計數）。
- **建議修正**：於 P8 worklog 結案更新時將 `[4]` 修正為 `[8]`（或於結案節註記）。
- **Disposition 與 Owner**：本 cycle accept-as-is；於 P8 record-only 更新更正，owner = Executor。

## 7. NOT VERIFIED 項目

| # | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| 1 | 本次 R1 派工之 binding 證據與 Executor binding 核對 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本 session 返回後核對並記入 run record（事件 352） | Orchestrator／dispatcher |
| 2 | Git diff 範圍與保護路徑核對（確認 `19799be` 僅新增 6 個 CONF-1 檔，且 `product/resolver.py`、`product/__init__.py`、`app/`、`routing/`、`routes/`、`planner/`、`validator/`、`plan/`、`history/`、`kb/`、`ingest/`、`pace/`、`contracts/`、`experiments/` 與凍結檔未變更）、私有資料追蹤計數（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0）、以及 `test_ac6_the_station_snapshot_is_the_tracked_file_of_the_package` 第 555 行 `git ls-files --error-unmatch` | Worktree sandbox 無法存取主 checkout 之 `.git/worktrees/ag82r1`（`fatal: not a git repository`） | Orchestrator／dispatcher |
| 3 | 完整 pytest 套件（含 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`） | 依派工說明，完整套件在 agy sandbox 中會停住，由派工者另於全新 worktree 執行並記入 run record | Orchestrator／dispatcher |
| 4 | 真實私有騎乘資料、真實 `.env` 與真實設定／錨點檔的讀取行為 | 本 worktree 無 `data/` 與 `.env`（RB-3、RB-7）；屬 W-LIVE-2 範圍 | acceptor |

Verdict: PASS
