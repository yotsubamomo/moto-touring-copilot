# Audit Record — Issue #62（SRC-5）：暮光終（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-SRC v2（`docs/governance/records/decisions/derivation-spec-src.md` §5.0、§11 CL-SRC-2／9／12、§12.1–§12.3 SRC-5 表、DD-SRC-7／9／10、§13 CL-SRC-13／14／15）→ GitHub Issue #62（body UTF-8 SHA-256 `29ec08845728174249556484100c4aa1ed4a15df2bfdddc0d45a2d604e56ab55`，與 run record §4 第 237 行一致）；另引用 SPEC-001 §4.6、§4.11、§5.2、§6（`docs/spec/SPEC-001-plan-schema.md`）與 SPEC-PLN TL-1／TL-5（`docs/governance/records/decisions/derivation-spec-pln.md`） |
| Subject | Worktree `ag62r1`，detached HEAD `f0b989a5b84dadbffcf1d75ff8ac6885c7e26b5e`，BASE `4659791`；**受審實作 commit `19e5117631dd2ba591e72a992750bdb652851ae6`**（新增 `src/moto_copilot/sources/dusk.py`、`tests/test_sources_dusk.py`）；worklog commit `c140ca8b721458b513312d590a1ebb271b66b883`（新增 `docs/governance/records/worklog/issue-62.md`）。其他 commits（run record 紀錄等）不屬本次受審標的 |
| Audit 種類 | Ticket independent audit，**R1，cycle 1**（**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m9／m8 O-7） |
| 高風險類別 | **H-4**（決策關卡的 fail-closed 語義：缺漏日期、縣市或不合格值為 `NO_SOURCE` 或 `SOURCE_ERROR`，屬 UNKNOWN 原因，絕不補預設值或預設 PASS；`decision-20261117-high-risk-categories.md` §3.4 第 3 項） |
| 派工參照 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 177 |
| 日期 | 2026-11-28（`+08:00`） |

## 1. Assurance

### (a) Context Independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查在以 `--new-project` 啟動的全新 agy conversation 中獨立執行；派工 pack 僅提供契約鏈、受審 commit SHA、worklog 路徑與檢查項目，不包含結論，所有判斷皆由本審查者直接檢視原始檔、diff、測試與獨立突變驗證而得。
2. **Verifiable binding**：依 Bindings m8（run record 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（run record 事件 177）之 session 層級 binding 證據依 Bindings §3.3 (3) 由派工者於本審查回傳後核對並記入 run record，因此由本審查者記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本審查者在獨立 git worktree（`ag62r1`）內自行讀取原始碼、測試、契約、git 歷史，並在前景執行目標測試與獨立突變測試。本 worktree 不含 `data/` 與 `.env`；全程無網路存取、無 worktree 以外之專案路徑讀取（僅使用本 session 的 agy scratch 目錄作為 pytest `--basetemp` 與獨立突變複本位置）。
4. **Self-written record**：本審查紀錄由本審查者直接寫入 `docs/governance/records/audit/issue-62-c1-r1.md`，且未修改 worktree 中任何其他追蹤檔案。

### (b) Model Diversity

- **Executor 實際 model**：`claude-opus-5-5`／`high`（依 run record 事件 170、177 與 `worklog/issue-62.md` §2；Executor 的全程 binding 核對由派工者記錄，屬本次審查範圍之外）。
- **Primary Independent Reviewer 實際 model**：agy（Gemini 4 Neon (Medium)，依 Bindings m8／m9 O-7 與本次派工；session 層級 binding 證據待派工者於回傳後核對）。
- **結論**：因本次審查之 binding 證據尚未由派工者完成最終核對，**no model diversity claim**（不作 model diversity 宣稱）。

## 2. 審查範圍與執行之檢查

| 檢查項目 | 指令／方式 | 結果 |
| --- | --- | --- |
| Git subject 與檔案範圍 | `git rev-parse HEAD; git show --name-only --stat 19e5117; git show --name-only --stat c140ca8; git diff --stat 4659791..f0b989a; git ls-files --eol src/moto_copilot/sources/dusk.py tests/test_sources_dusk.py` | HEAD `f0b989a`；`19e5117` 僅新增 `src/moto_copilot/sources/dusk.py`（446 行，LF，SHA-256 `98b40eb47483d22a63850fc99741c03f658db83ace410813d89ad7084c9140b3`）與 `tests/test_sources_dusk.py`（869 行，LF，SHA-256 `3b84f859a0c94ac6be8ab764d483980c59494a7032fe8178353ebf80d0139656`）；`c140ca8` 僅新增 `docs/governance/records/worklog/issue-62.md`。未修改 `sources/__init__.py`、`fuel.py`、`tests/fixtures/sources/`、FM-6 或任何不得修改路徑 |
| 私有資料閘門 | `(git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| Measure-Object).Count` | **`0`** |
| 目標測試（前景，兩輪） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pytest_r1" tests/test_sources_dusk.py`；`python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pytest_r2" tests/test_sources_dusk.py` | 兩輪皆 **`230 passed`**（0.86s／0.55s），exit 0，無 failed／error／skipped／xfail |
| xfail／skip 標記檢查 | 以 Python 檢查 `tests/test_sources_dusk.py` 是否含 `xfail`、`skipif`、`pytest.mark.skip` | 皆為 `0` 處 |
| FM-6 指紋核對 | `$env:PYTHONPATH='src'; python -c "from pathlib import Path; from moto_copilot.contracts import freeze_manifest as fm; ..."` | `FM-6 match: True count: 16`；`manifest_violations: []` |
| 獨立匯入閉包檢查（`-I`） | `python -I -c "import sys; sys.path.insert(0, 'src'); import moto_copilot.sources.dusk as dk; ..."` | 僅載入 `moto_copilot.contracts.*`、`moto_copilot.plan.*`、`moto_copilot.planner.*`（供 `DuskInput`）、`moto_copilot.sources`（`fuel`）與 `dusk`；無 `validator`、`routes`、`routing`、`app`、`cwa` 或任何 HTTP／LLM 模組；`sources/__init__.py` 未匯入 `dusk`（DD-SRC-2），`tests/test_sources_fuel_val2.py:1386-1387` 已由 SRC-7（DD-SRC-9）納入 `dusk.py` |
| 獨立突變測試（16 項，scratch 複本） | 於 agy scratch 目錄建立 `src/`、`pyproject.toml`、`tests/test_sources_dusk.py`、`tests/conftest.py` 與 `mock_dataset.json` 複本，逐一套用 16 項 H-4 突變（見第 4 節），以 `pytest -x -q -p no:cacheprovider --basetemp=...` 執行 | Baseline `230 passed`；**`16/16 caught`**（詳見第 4 節） |
| 完整 pytest 套件 | **NOT RUN by Reviewer** | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），故本審查者未執行完整套件；完整套件結果由派工者另行於 run record 提供（見第 7 節） |

## 3. AC(1)–(4)、範圍 (1)–(3) 與高風險類別（H-4）逐項核對

### 3.1 SRC-5 範圍與 AC 核對

| 項目 | 契約要求 | 程式碼與測試證據（file:line） | 判定 |
| --- | --- | --- | --- |
| AC(1) 各種情形（有值 `HH:MM` 與 `HH:MM:SS`、日期缺、縣市缺、值不合格、`success` 不是 `"true"`） | `parse_dusk_table(response_bytes, *, fetched_at)` 解析 E-4 結構（`records.locations.location[]`、`CountyName`、`time[]`、`Date`、`EndCivilTwilightTime`）；`HH:MM` 與 `HH:MM:SS` 皆接受；不合格值記該日不可用；`success != "true"`（CL-SRC-2）與結構錯誤皆拒絕整份回應。`dusk_for` 縣市名稱逐字比對，缺日期／缺縣市為 `NO_SOURCE`，值不合格為 `SOURCE_ERROR`，皆不補值 | `dusk.py:216-291`：嚴格 JSON（`parse_strict_json`）、`type(success) is not str or success != "true"` → `DuskError("unsuccessful")`、E-4 結構檢查與日期／縣市去重、`_reply_time` 僅接受兩位數 `HH:MM`／`HH:MM:SS` 真實時刻，其餘回傳 `None`（保留該日為不可用）。`dusk.py:320-342`：`table.county(county_name)` 逐字比對（無空白修剪、無臺／台正規化），`day is None` → `no_source()`（`NO_SOURCE`），`day.end_civil is None` → `source_error()`（`SOURCE_ERROR`），有值則 `datetime.combine(plan_date, day.end_civil, tzinfo=TAIPEI)`。測試：`test_sources_dusk.py:161-448`（含 6 個合法時刻、32 個不合格值、14+2 個 `success`、31+6 個結構錯誤、11 個嚴格 JSON、18+1 個縣市逐字比對、10+2 個日期缺漏） | **符合** |
| AC(2) `DuskInput` 與 Evidence 驗證 | 輸出通過 `planner.types.DuskInput` 檢查與 `plan` 的 Evidence 驗證；`snapshot` 時 `snapshot_at = fetched_at`，`live` 時 `source_type = live_api`、`fetched_at = fetched_at` | `dusk.py:309-317, 341-342`：有值時建構 `EV-DUSK` Evidence（`source_type` 為 `live_api` 或 `snapshot`，僅填對應時間欄，其餘為 `None`，`simulated = False`）並回傳 `DuskInput`；無值時 `evidence = None`。測試：`test_sources_dusk.py:452-515` 遍歷 56 組輸出（4 縣市 × 7 日 × 2 模式），逐一重建 `DuskInput`、執行 `plan.validate_evidence`（皆 `[]`）與 `planner.types.check_tool_evidence`（含驗證 Snapshot Mode 拒絕 `live_api` 證據、S8） | **符合** |
| AC(3) 規則 1 對 `NO_SOURCE` 且 ETA 未超限為 UNKNOWN | 以 `validator` 既有函式在合成輸入上證明 `NO_SOURCE` 且 ETA 未超過期限時規則 1 為 `UNKNOWN`（`R1_DUSK_UNAVAILABLE`），絕不預設 PASS | `test_sources_dusk.py:519-574` 直接呼叫 `moto_copilot.validator.judge_rule1`：缺日期（含 ETA 等於 `latest_arrival`）、缺縣市、值不合格、`no_source()`、`source_error()` 皆回傳 `UNKNOWN`／`R1_DUSK_UNAVAILABLE` 與對應 `reason_class`（`NO_SOURCE`／`SOURCE_ERROR`）且 `evidence_ids == ["EV-ETA"]`；ETA 超過 `latest_arrival` 時仍為 `FAIL`（`R1_OVER_LATEST_ARRIVAL`）；有值時正確以民用暮光終判定 `PASS`／`FAIL` 並引用 `EV-DUSK`；並遍歷全部無值輸出確認三種 ETA 下絕不為 `PASS` | **符合** |
| AC(4) 無網路、無環境變數、寫檔限呼叫者路徑且不覆寫、合成資料置於測試檔內（CL-SRC-15） | 不連網、不讀環境變數；除呼叫者指定路徑外不寫檔且不覆寫；不以鄰近日期或其他縣市替代；合成資料置於測試檔內 | `dusk.py:49-58, 438-446`：僅匯入標準庫（`json`、`re`、`dataclasses`、`datetime`、`pathlib`）、`freeze_manifest` 與 `DuskInput`；`write_table` 委派 `freeze_manifest.write_text_once`（`xb` 模式，永不覆寫）。測試：`test_sources_dusk.py:72-81, 679-693, 735-869`（autouse `no_network`、AST 匯入與禁用名檢查、執行期 `_Spy` 攔截環境與檔案 I/O、`FileExistsError` 覆寫保護、`SYNTHETIC` 標記與虛構名稱／2031 年／無座標檢查）。`tests/fixtures/sources/` 未改動 | **符合** |
| 範圍 (3) 表的序列化與讀取 | 確定性嚴格 JSON 序列化與讀取，保留不可用日（`null`），損壞格式拒絕 | `dusk.py:347-446`：`table_to_json` 排序鍵、縮排 2、UTF-8、LF 結尾、`allow_nan=False`；`table_from_json` 嚴格 JSON + 封閉鍵集合 + 完整型別與順序／唯一性驗證。測試：`test_sources_dusk.py:578-731`（round-trip 查詢等價性、31 項格式破壞、5 項非嚴格 JSON、4 項非物件頂層、dataclass 欄位與 frozen 檢查） | **符合** |

### 3.2 高風險類別 H-4 最低核對（`decision-20261117-high-risk-categories.md` §5）

- **缺漏日期／縣市不補值**：`dusk_for` 找不到縣市或日期時一律回傳 `DuskInput(None, "NO_SOURCE", None)`，絕不取鄰近日期、最後一天或其他縣市替代，也不對縣市名稱做模糊比對或臺／台轉換（`dusk.py:170-174, 201-205, 335-338`）。
- **不合格值不補值**：`_reply_time` 對任何非兩位數 `HH:MM`／`HH:MM:SS` 或無效時刻回傳 `None`，查詢時回傳 `DuskInput(None, "SOURCE_ERROR", None)`，且不影響同一回應的其他日期或縣市（`dusk.py:225-235, 339-340`）。
- **整份回應不可用時 fail closed**：非嚴格 JSON、`success != "true"`、缺必要鍵、型別錯誤、無效日期、重複日期／縣市、空縣市清單皆拋出 `DuskError`（`unknown_class = "SOURCE_ERROR"`），不回傳部分表，訊息為固定文字且無 chained exception（`dusk.py:109-125, 261-291`）。
- **規則 1 不預設 PASS**：透過 `validator.judge_rule1` 實證 `NO_SOURCE` 與 `SOURCE_ERROR` 在 ETA 未超過 `latest_arrival` 時為 `UNKNOWN`（`R1_DUSK_UNAVAILABLE`），超過時為 `FAIL`，絕不為 `PASS`（`test_sources_dusk.py:526-574`）。
- **表檔讀寫 fail closed**：`table_from_json` 拒絕任何鍵集合、格式、時區、排序或時刻異常，將 `null` 讀回為 `None`（不可用）；`write_table` 永不覆寫既有檔案（`dusk.py:376-441`）。

## 4. 獨立突變驗證（scratch 複本，16/16 皆被抓到）

於本 session 的 agy scratch 目錄（不觸及 worktree 任何檔案）建立複本，逐一對 `src/moto_copilot/sources/dusk.py` 植入 16 項 H-4 突變並以 `tests/test_sources_dusk.py` 驗證：

| 編號 | 突變內容 | 結果 | 首批抓到的測試 |
| --- | --- | --- | --- |
| M01 | `_reply_time` 將不合格時刻字串預設為 `18:00` | CAUGHT | `test_ac1_the_synthetic_reply_is_parsed` |
| M02 | `_reply_time` 將非字串值（如 `None`）預設為 `18:00` | CAUGHT | `test_ac1_a_value_that_is_not_hh_mm_or_hh_mm_ss_makes_that_day_source_error[None]` |
| M03 | `dusk_for` 日期缺失時改用該縣市最後一天替代 | CAUGHT | `test_ac1_a_date_not_in_the_table_is_no_source[plan_date0-live]` |
| M04 | `dusk_for` 縣市缺失時改用第一個縣市替代 | CAUGHT | `test_ac1_a_county_not_in_the_table_is_no_source[測試縣丙-live]` |
| M05 | `DuskTable.county` 將「臺」與「台」正規化視為相同 | CAUGHT | `test_ac1_the_county_name_is_compared_exactly_tai_and_tai_are_different` |
| M06 | `dusk_for` 在 `NO_SOURCE` 時補 `18:00`（導致規則 1 變 PASS） | CAUGHT | `test_ac1_a_date_not_in_the_table_is_no_source[plan_date0-live]` |
| M07 | 值不合格時改回傳 `NO_SOURCE` 而非 `SOURCE_ERROR` | CAUGHT | `test_ac1_a_value_that_is_not_hh_mm_or_hh_mm_ss_makes_that_day_source_error['']` |
| M08 | 日期／縣市缺失時改回傳 `SOURCE_ERROR` 而非 `NO_SOURCE` | CAUGHT | `test_ac1_a_date_not_in_the_table_is_no_source[plan_date0-live]` |
| M09 | `parse_dusk_table` 接受 `"false"` 或布林 `True` 的 `success` | CAUGHT | `test_ac1_success_that_is_not_the_string_true_is_a_failure['false']` |
| M10 | `parse_dusk_table` 改用寬鬆 `json.loads`（接受 BOM 與重複鍵） | CAUGHT | `test_ac1_duplicate_keys_and_bytes_that_are_not_strict_utf8_json_are_failures[duplicate top key]` |
| M11 | `_reply_time` 丟棄 `HH:MM:SS` 的秒數 | CAUGHT | `test_ac1_the_synthetic_reply_is_parsed` |
| M12 | 缺少 `EndCivilTwilightTime` 鍵改視為 `None` 而非 `structure` | CAUGHT | `test_ac1_a_missing_key_or_a_wrong_structure_is_a_failure_without_partial_data[no EndCivilTwilightTime]` |
| M13 | `SOURCE_ERROR` 時仍附帶 `EV-DUSK` Evidence | CAUGHT | `test_ac1_a_value_that_is_not_hh_mm_or_hh_mm_ss_makes_that_day_source_error['']` |
| M14 | `snapshot` 模式輸出 `source_type = "live_api"` | CAUGHT | `test_ac2_every_output_passes_the_dusk_input_and_the_evidence_checks` |
| M15 | `write_table` 改為覆寫既有檔案 | CAUGHT | `test_file_write_creates_only_the_given_file_and_never_overwrites` |
| M16 | `table_from_json` 將 `null` 的 `end_civil_twilight` 預設為 `18:00` | CAUGHT | `test_file_round_trip` |

## 5. Executor Concerns 判定

依派工指示，C-1、C-5、C-6 已交由 Design Authority，本審查不作裁決；以下僅就 C-2、C-3、C-4、C-7 判定：

- **C-2（`data_mode` 接受 `live`／`snapshot`，拒絕 `live_api`）**：**Within contract**。`planner.types.check_tool_evidence`（`planner/types.py:878-879`）與 `PlanForm.data_mode` 的模式名稱為 `("live", "snapshot")`，而 SPEC-001 §4.11、§6 定義 Evidence 的 `source_type` 為 `live_api`／`snapshot`。SRC-5 §12.3 (2) 簽章參數名為 `data_mode`，括號說明「`snapshot` 時 `snapshot_at` ＝ `fetched_at`；`live_api` 時 `fetched_at`」對應的是輸出 Evidence 的 `source_type` 與時間欄。接受 planner 既有之 `live`／`snapshot` 並對應為 `live_api`／`snapshot`，同時對 `live_api` 等非預期字串 fail closed 拋出 `ValueError`，可避免兩套不相容的 `data_mode` 名稱並與 `check_tool_evidence` 直接銜接。無須 DA routing signal。
- **C-3（缺 `EndCivilTwilightTime` 鍵為整份 `structure`，鍵存在但值不合格含 `null` 為該日不可用 `SOURCE_ERROR`）**：**Within contract**。SRC-5 §12.3 (1) 明確區分 E-4 回應結構與「不合格的值記為該日不可用」；鍵不存在屬結構改變（整份拒絕、不回傳部分表，與 SRC-4 D-61-4 一致），鍵存在而值非 `HH:MM`／`HH:MM:SS`（含 `null`）則僅使該日不可用並回傳 `SOURCE_ERROR`，符合 H-4 fail closed。
- **C-4（無可用值時不附 `EV-DUSK`，`NO_SOURCE` 與 `SOURCE_ERROR` 皆為 `evidence = None`）**：**Within contract**。SRC-5 §12.3 (2) 僅在「有值時」規定 `evidence` 為 `EV-DUSK`；SPEC-001 §4.6 規定「沒有可用的來源時 `evidence_ids` 是空清單」；且 `planner/evaluate.py:668` 以 `inp.dusk.evidence is not None` 決定是否將 `EV-DUSK` 加入規則 1 的 `evidence_ids`。不合格的值並非可用來源，不附 `EV-DUSK` 與契約及下游評估器完全一致。
- **C-7（不對語法合法之時刻額外檢查是否為傍晚合理範圍）**：**Within contract**。SRC-5 §12.3 (1) 僅規定時刻格式（`HH:MM` 與 `HH:MM:SS`），未設傍晚時段範圍限制；不額外加入猜測性門檻符合「不自行發明需求」之原則。

## 6. Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

## 7. NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| 本次 agy 派工（run record 事件 177）與 Executor 之 binding 證據 | 依 Bindings §3.3 (3) 與 §3.6，由派工者於本審查回傳後核對並記入 run record | Orchestrator（派工者） |
| 完整 pytest 套件 | 依派工 tool-use notes，完整套件在 agy sandbox 會停住（Run 6 事件 35、Run 7 事件 23），本審查者未執行完整套件；由派工者另行於 run record 提供補充證據 | Orchestrator（派工者） |
| Repo 之外的 DD-SRC-10 公開原始日出日沒檔（`../cwa-probe-raw/run2/01-A-B0062-001.json`） | 位於本 worktree 之外且派工禁止存取；已核對 `derivation-spec-src.md` §12.1 E-4 與已進 git 之結構摘要 `experiments/cwa_probe/results/probe-20261128-2.json`（`key_tree` 結構與欄位名完全相符），但未直接重驗原始檔內各筆值形狀 | Design Authority（及後續 W-SRC-PROBE-2） |
| 帶日期查詢參數之 `A-B0062-001` 回應結構（C-1） | 尚未執行 W-SRC-PROBE-2；若實際帶日期參數之回應結構不同，本模組將 fail closed 拒絕，由 DA 於探測後核對 | Design Authority |
| 私有騎乘資料（`data/`） | 不在本 worktree 內且禁止存取；SRC-5 不需要私有資料 | acceptor（RB-7，若未來需要） |

Verdict: PASS
