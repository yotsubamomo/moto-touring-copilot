# Independent Audit Record — Issue #63（SRC-6：加油站快照 `sources/stations.py`）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md` §5.0、§11 CL-SRC-1～12、§12.3 SRC-6（`cc88e6f`）含 DD-SRC-5～10、§13 CL-SRC-13、CL-SRC-15、CL-SRC-22～24）→ GitHub Issue #63（UTF-8 SHA-256 `507634c5810a3a014764c82c803c5f1c4c5338378daa722524ba0dbcefc029c4`） |
| Subject | Detached HEAD `ddf76b8`（BASE `05e04e9`）；受審實作 commits：`c7d29f9`（初始實作）＋`2d0fead`（R1 前依 CL-SRC-22～24 之 targeted correction K-1～K-4）。`ca79463` 與 `7cabaac` 僅新增 worklog `docs/governance/records/worklog/issue-63.md`；其餘 commits（SRC-8、WX-1、WX-3、probe、DA records、run record）不在受審範圍 |
| Audit kind | Ticket independent audit，**R1**，**cycle 1**（非 Spec Integration Audit） |
| Role | `primary_reviewer`（agy，Minimal Operational Governance v2.2；Project Bindings m8／m9） |
| Dispatch reference | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 199（前置事件：181、192、193、194） |
| High-risk categories | **H-4**（營業時間不明為 UNKNOWN、不預設營業；`decision-20261117-high-risk-categories.md` §3.4 第 3 項）、**H-3**（資料來源與限制之陳述；§3.3 第 4 項） |
| Date | 2026-11-28（`+08:00`） |

## 1. Assurance（Bindings §3.3、§5）

### (a) Four Independence Properties（治理 §2.3）

1. **Independent context**：本審查於全新 agy conversation（以 `--new-project` 啟動）中進行，未繼承 Executor 或派工者對話；僅接收 bounded pack 路徑與受審 commit 識別，自行讀取原始程式碼、測試、diff 與契約文件，不以 Executor worklog 的結論代替證據。
2. **Verifiable binding**：agy 為 Bindings m8 生效起（Run 7 事件 30）之 preferred `primary_reviewer`（O-7）。本次派工（Run 7 事件 199）之 session-level binding 證據由派工者於本 session 返回後依 Bindings §3.3 (3) 核對並記入 run record；本 record 記為 NOT VERIFIED by Reviewer（待派工者記錄）。
3. **Autonomous access**：本審查於專用 detached git worktree（`ag63r1`，無 `data/`、無 `.env`）內自主讀取追蹤檔案、檢視 git 歷史與 diff，並執行目標測試與獨立突變測試；未接觸任何 worktree 以外之 repo 檔案、原始站點檔或網路。
4. **Self-written record**：本 record 由 `primary_reviewer` 親自寫入 `docs/governance/records/audit/issue-63-c1-r1.md`；worktree 中未修改任何其他追蹤檔案。

### (b) Model Diversity

- **Executor**（依 Run 7 事件 181、192、199）：`gov-executor`（agentId `af41785f76f2df7da`），model `claude-opus-5-5`／`high`（派工者對本次 cycle 之正式 binding 核對紀錄於本次派工後補記於 run record）。
- **Primary Reviewer**：agy `gemini-4-neon-medium`（Gemini 4 Neon (Medium)；本次派工之 binding 證據待派工者於返回後記入 Run 7 事件 199 之後續紀錄）。
- **Model diversity 聲明**：因雙方本次派工之正式 binding 核對皆待派工者事後記錄，本 record **不主張 model diversity（no model diversity claim）**。

## 2. 審查範圍與執行之檢查

### 2.1 受審檔案與邊界核對

| 檢查項目 | 指令／方法 | 結果 |
| --- | --- | --- |
| 受審 HEAD 與 commits | `git rev-parse HEAD`；`git log --oneline 05e04e9..ddf76b8`；`git show --stat c7d29f9 2d0fead ca79463 7cabaac` | HEAD `ddf76b8afe3ae5d152722f317a641b72f948f51d`；`c7d29f9` 與 `2d0fead` 僅觸及 `src/moto_copilot/sources/stations.py` 與 `tests/test_sources_stations.py`；`ca79463` 與 `7cabaac` 僅觸及 `docs/governance/records/worklog/issue-63.md`；`2d0fead..HEAD` 對上述兩實作／測試檔無任何差異（0 行） |
| 檔案雜湊核對 | `git show HEAD:<path>` 計算 SHA-256 | `src/moto_copilot/sources/stations.py`：`030c06e15c62a09d797e14248205e9665e669b1ec3651b8d4b83cfbd4a7eaecd`；`tests/test_sources_stations.py`：`c59a0ac3acab71fdf03e4ef116b2611be192e417193c241c718bfd99529d138c`（均與 worklog §13.8 一致） |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object -Line` | **0** |
| FM-6 指紋核對 | `PYTHONPATH=src python -c "..."` 呼叫 `code_fingerprint`、`manifest_violations`、`rule_t_file_sha256` | `manifest_violations == []`；16 個檔與 `FM-20261120-01.json` `code.files` 完全相符（`True`）；E1 `ANALYSIS_PLAN.md` 雜湊相符（`True`）；manifest rule T SHA-256 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| CL-SRC-15／DD-SRC-2／DD-SRC-9 | 檢查 `git show --stat` 與 `tests/test_sources_fuel_val2.py` | 未新增任何檔於 `tests/fixtures/sources/`（合成資料建於 `tests/test_sources_stations.py` 內）；`sources/__init__.py` 未修改且未匯入 `stations` |

### 2.2 測試執行（僅目標測試；前景執行）

依派工指示（先前 agy session 執行完整套件曾於 sandbox 停住），僅執行指定目標測試，並全程加 `-p no:cacheprovider --basetemp=<agy scratch>` 於前景執行；**未執行完整 pytest 套件**（詳見第 6 節 NOT VERIFIED）。

| 指令 | 結果 |
| --- | --- |
| `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pytest_tmp1 tests/test_sources_stations.py tests/test_sources_fuel_val2.py` | **766 passed in 4.90s**（exit 0；`test_sources_stations.py` 484 + `test_sources_fuel_val2.py` 282） |
| `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pytest_tmp2 tests/test_sources_stations.py tests/test_sources_fuel_val2.py` | **766 passed in 3.96s**（exit 0；0 skipped、0 xfail、0 xpass） |
| `Select-String -Path tests/test_sources_stations.py,tests/test_sources_fuel_val2.py -Pattern "xfail\|skipif\|pytest\.mark\.skip\|pytest\.skip"` | 0 筆命中（確認無 xfail／skip 標記） |

### 2.3 獨立突變測試（Reviewer 自寫腳本，於 agy scratch 隔離複本執行）

於 agy scratch 目錄建立隔離複本（`mut_work`，複製 `src/`、`pyproject.toml`、`tests/conftest.py`、`tests/fixtures/contract_v02/`、`tests/test_sources_stations.py`，先驗證 `moto_copilot.sources.stations.__file__` 解析至複本路徑），逐一套用 14 項針對性突變（涵蓋 CL-SRC-22～24、H-4、H-3、FP-1／FP-2、C-5、C-6、C-13），執行 `pytest -x -q -p no:cacheprovider --basetemp=<scratch>\mut_basetemp tests/test_sources_stations.py`：**14/14 全部被抓到（0 survived）**，worktree 檔案全程未修改。

| 突變 ID | 植入行為 | 抓到它的測試（第一個） |
| --- | --- | --- |
| M01 | `00:00-24:00` 視為 `None`（CL-SRC-22） | `test_k1_00_00_to_24_00_is_all_day[00:00{}24:00--]` |
| M02 | `24:00` 接受為開的時刻（CL-SRC-22） | `test_h4_every_other_hours_value_has_no_hours_data['24:00-06:00']` |
| M03 | `24:xx`（分非 `00`）接受為關的時刻（CL-SRC-22） | `test_k1_every_other_24_form_is_still_null[24:01 as the close]` |
| M04 | `營業中` `3` 視為營業（保留 `營業時間`，CL-SRC-23／H-4） | `test_k2_a_station_with_3_is_listed_without_hours_data_whatever_its_hours_say[24小時]` |
| M05 | `營業中` `3` 視為 `not_operating`（CL-SRC-23） | `test_k2_a_station_with_3_is_listed_without_hours_data_whatever_its_hours_say[24小時]` |
| M06 | `營業中` `3` 單獨滿足「至少一營業值」要求（CL-SRC-23） | `test_ac1_other_operating_values_refuse_the_whole_file[('3',)]` |
| M07 | 未標示服務區（旗標 0）照常列入站清單（CL-SRC-24） | `test_ac1_an_unflagged_service_area_station_is_left_out_and_counted` |
| M08 | 未標示服務區改標為 `on_freeway = True`（CL-SRC-24） | `test_ac1_an_unflagged_service_area_station_is_left_out_and_counted` |
| M09 | `hours_rule is None` 給出全天時段（OPEN，H-4） | `test_h4_every_other_hours_value_has_no_hours_data['24:00-06:00']` |
| M10 | 國道站強制設 `on_freeway = False` 使 `build_catalog` 投影（FP-1／FP-2） | `test_ac1_the_synthetic_file_is_converted` |
| M11 | 跨午夜不拆成兩段（只留晚上段，C-5） | `test_ac1_the_hours_of_the_plan_date` |
| M12 | 座標範圍檢查先於未標示服務區（C-13／D-63-14） | `test_ac1_an_unflagged_service_area_out_of_the_bounds_is_counted_once_as_a_service_area` |
| M13 | `snapshot_at` 使用 `plan_date` 而非 `retrieved`（C-6） | `test_ac2_the_evidence` |
| M14 | `EV-STATION` 標成 `simulated = True`（H-3） | `test_ac1_a_not_operating_station_is_closed_whatever_its_hours_say` |

## 3. AC 與 CL-SRC-22～24 逐項核對

| 條款 | 實作證據（`src/moto_copilot/sources/stations.py`） | 測試證據（`tests/test_sources_stations.py`） | 結論 |
| --- | --- | --- | --- |
| §12.3 (1) 嚴格 JSON 與 29 鍵 | `FIELDS`（L108–111）；`parse_strict_json`（L334–338，`not_json`）；`set(record) != _FIELD_SET`（L287–288，`structure`） | `test_ac1_one_record_without_one_key_refuses_the_whole_file[29]`（L222–226）、`…_with_another_key_set…[4]`（L229–240）、`…_not_strict_utf8_json…[10]`（L253–260） | PASS |
| §12.3 (1) FP-1 對應與型別 | `_records`（L289–309）：`station_ref`、`name`、`lat`/`lon`（int→float）、`on_freeway`（int 0/1，拒 bool）、重複 `station_ref` 拒絕 | `test_ac1_the_synthetic_file_is_converted`（L187–204）、`test_ac1_only_the_fp1_keys_and_the_rule_are_kept`（L207–212）、L268–304 | PASS |
| §12.3 (1)＋CL-SRC-24（K-3）服務區 | `SERVICE_AREA in name and freeway != 1` 排除並計入 `excluded_service_area_unflagged`（L301–303），不標 `on_freeway`；`_check_snapshot` 亦拒絕未標示服務區進 `stations`（L401–402） | `test_ac1_an_unflagged_service_area_station_is_left_out_and_counted`（L315–320）、`test_ac1_every_name_that_contains_the_word_is_checked[4]`（L323–329）、`test_k3_*`（L571–609） | PASS |
| §12.3 (1) 座標範圍排除 | `_in_bounds` `[21.8, 26.5] × [118.0, 122.2]`（L119–120、L194–196、L304–306）；排除計入 `excluded_out_of_bounds`；`record_count` 總和核對（L386–387） | `test_ac1_coordinates_inside_the_bounds_are_kept_bounds_included[6]`（L346–351）、`…_outside_the_bounds…[13]`（L354–361）、`test_ac1_the_counts_add_up`（L364–369） | PASS |
| §12.3 (1)＋CL-SRC-23（K-2）`營業中` | `OPERATING_VALUES`、`NOT_OPERATING_VALUES`、`UNKNOWN_OPERATING_VALUES = ("3",)`（L113–115）；所有值須屬封閉集合且至少一營業值，否則 `operating_values`（L310–312）；不營業→`not_operating`（FU-6 `[]`）；`3`→保留於站清單、`hours_rule = None`（L313–318） | `test_ac1_one_operating_and_one_not_operating_value_are_accepted[20]`（L374–382）、`test_ac1_other_operating_values_refuse_the_whole_file[20]`（L390–397）、`test_k2_*`（L516–566；含 `judge_rule2` 證明 `3` 得 `UNKNOWN`／`R2_STATION_HOURS_UNKNOWN`／`NO_SOURCE`，對照 `1` 得 `PASS`／`R2_FUEL_OK`） | PASS |
| §12.3 (2)＋CL-SRC-22（K-1）營業時間與 `24:00` | `_clock(..., closing)` 與 `hours_rule`（L201–231）：`24小時`/`24H`/`全天` 與 `00:00-24:00`/`0000-2400`→`all_day`；`HH:MM-24:00`/`HHMM-2400`→`daily` 關 `00:00`；其餘（`24:00` 作開、`24:00-24:00`、`24:01` 以上、混用格式、空白等）一律 `None` | `test_ac1_the_all_day_forms[3]`（L414–416）、`test_ac1_one_interval_a_day…[40]`（L419–428）、`test_h4_every_other_hours_value…[66]`（L431–451）、`test_k1_*`（L461–511；`K1_NULL` 26 項涵蓋 CL-SRC-22 (2) 每一仍為 `null` 形式） | PASS |
| §12.3 (3) 版本字串 | `_version`（L270–277）：`cpc-6065-<YYYYMMDD>-<SHA-256[:10]>`，對移除 `station_snapshot_version` 後之 canonical JSON 雜湊（含 `raw_sha256` 與兩排除計數） | `test_ac1_the_version_string`（L665–668）、`test_ac1_a_different_content_gives_a_different_version[10]`（L671–701）、`test_k3_the_count_is_part_of_the_version…`（L602–609） | PASS |
| §12.3 (4) `source`、`attribution`、`note`（H-3） | `_source`（L264–267）、`attribution`（L256–261）、`NOTE`（L131–134）與模組說明（L1–73） | `test_h3_the_source_block`（L712–717）、`test_h3_the_attribution_sentence`（L720–727）、`test_h3_the_note_states_the_limits_and_no_claim_of_verification`（L730–739）、`test_k_the_note_and_the_module_state_the_corrected_rules`（L594–599） | PASS |
| §12.3 (5)＋AC(2) `station_inputs`、FP-1／FP-2、FU-6、Evidence | `station_inputs`（L489–501）、`_intervals`（L462–476）、`_evidence`（L479–486）；回傳 `StationInputs`、FP-1 5 鍵（含國道站，由 `routes.build_catalog` 依 FP-2 排除）、FU-6 跨午夜拆兩段、`EV-STATION`（`snapshot`、`snapshot_at` 00:00+08:00） | `test_ac2_*`（L744–856）：實測 `build_catalog`（FP-1 通過、國道站 `SYN0007` 依 FP-2 不投影）、`compute_fuel_plan`（日夜 OPEN／CLOSED／UNKNOWN）、`validate_evidence == []`、`check_tool_evidence`（`live` 與 `snapshot` 兩模式） | PASS |
| AC(3) 確定性 | 站清單依 `station_ref` 排序（L319）、canonical JSON 排序鍵（L271、L426）、無時間／亂數相依 | `test_ac3_*`（L872–897；含 `PYTHONHASHSEED` 0/1/12345 子程序位元相同核對） | PASS |
| AC(4) 不連網、不讀環境變數 | 只匯入標準函式庫、`contracts.freeze_manifest`、`planner.types`（L76–83）；無 `os`/網路/env 存取 | `test_ac4_*`（L1107–1206；AST 檢查、執行期 `_Spy`、autouse `no_network`） | PASS |

### 3.1 CL-SRC-13 核對（`2d0fead` 改寫之既有斷言）

以 `git diff -U0 2d0fead^ 2d0fead -- tests/test_sources_stations.py` 逐行比對所有被刪除行，確認**僅有 worklog §13.4 所列之 E-1～E-9（及一處註解標題）**被修改或改名，全部對應 CL-SRC-22～24 之明確裁決；原有其餘斷言無一被刪除或超出裁決放寬。

### 3.2 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-4**：所有未知或格式不合之營業時間（92 合成案例）、`營業中 = "3"`、不合法 JSON／結構／`營業中` 值與 31 種竄改快照皆 fail closed（回報 `None`／`UNKNOWN`／`StationsError`，不回傳部分快照、不預設營業或 PASS）；`營業中 = "3"` 已以 `compute_fuel_plan`＋`judge_rule2` 證明為 `UNKNOWN`（`R2_STATION_HOURS_UNKNOWN`）；14/14 獨立突變全數抓到。
- **H-3**：`source`、`attribution`、`NOTE` 與模組說明完整揭露更新日期（`2024-05-24`）、可能已過時、不含台塑石化、不明營業時間與 `3` 為 `null`／UNKNOWN、`3` 語義未驗證、未標示服務區排除且僅計數、國道欄位未經外部來源核對；無任何違反 root `CLAUDE.md` 用語規則之宣稱（不含 P90、百分位、警特報、已驗證、Google）；測試資料全數合成並明確標示。

## 4. 對 Executor Concerns（C-4、C-5、C-6、C-11、C-13）之判定

| ID | 議題 | 判定與理由 |
| --- | --- | --- |
| **C-4** | `station_inputs(*, evidence: bool)` 採 `bool` 開關 | **Within contract。** §12.3 (5) 既已寫定 `EV-STATION` 內容，將 keyword-only 的 `evidence` 設為必傳 `bool` 開關（`True` 產生 `EV-STATION`、`False` 回傳 `None`）與 `StationInputs.evidence: dict \| None` 相容，且缺證據時下游 `compute_fuel_plan` 維持 fail closed。 |
| **C-5** | 跨午夜時段於 `plan_date` 拆成 `[00:00, 關)` 與 `[開, 次日 00:00)` 兩段 | **Within contract。** 符合 §12.3 (5)「跨午夜拆成兩段」與 FU-6 單日區間語義（前段表示前一日夜間營業延續至當日凌晨，後段表示當日晚間至午夜）。 |
| **C-6** | `snapshot_at` 為取得日期之 `00:00:00+08:00` | **Within contract。** §12.3 (5) 規定「`snapshot_at` ＝ 取得日期」，且 `convert_cpc` 僅收 `retrieved: date`；以 `+08:00` 午夜表示符合 SPEC-001 SC-1 格式、通過 `validate_evidence` 與 `check_tool_evidence`，且不憑空虛構時刻。 |
| **C-11** | CL-SRC-23 (2) 允許同一檔混用不同營業寫法（如 `("1", "營業中")`） | **Within contract。** CL-SRC-23 (2) 明文取代「兩個值必須正好是一組」，只要求檔中值全屬封閉集合且至少有一個營業值；現行實作忠實遵循條文，不另創未宣告之限制，且封閉集合外之值仍整份拒絕。 |
| **C-13** | 同時為未標示服務區且座標超界者只計一次，計為 `excluded_service_area_unflagged`（D-63-14） | **Within contract。** 維持 `record_count == len(stations) + excluded_out_of_bounds + excluded_service_area_unflagged` 之不變式，且優先計入 `excluded_service_area_unflagged` 可避免低估 CL-SRC-24 (4) 交給 W-SRC-STATIONS-CONVERT 的 10 筆停止門檻。 |

## 5. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 6. NOT VERIFIED Items

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 R1 派工（Run 7 事件 199）與 Executor 本 cycle 之 binding 證據 | 依 Bindings §3.3 (3) 與派工說明，由派工者於本 session 返回後核對並記入 run record | Dispatcher／Orchestrator |
| 本 worktree 之完整 pytest 套件 | 依派工指示（agy sandbox 執行完整套件曾停住），本 Reviewer 僅執行指定目標測試（`766 passed`）；完整套件結果由派工者另於乾淨 worktree 執行並記入 run record | Dispatcher／Orchestrator |
| 真實 dataset 6065 原始檔（`../src-stations-raw/stations-6065.json`）之轉換結果 | 超出 SRC-6 範圍且受派工禁令限制（屬 SRC-6 結案後之 W-SRC-STATIONS-CONVERT） | W-SRC-STATIONS-CONVERT Executor／Orchestrator |
| 資料集 `license` 代碼 `1` 與 `營業中` 值 `3` 於外部官方文件之語義 | 本審查禁止連網；`stations.py` 之 `NOTE` 與說明已如實標示未驗證 | Design Authority（若日後需進一步查證） |

Verdict: PASS
