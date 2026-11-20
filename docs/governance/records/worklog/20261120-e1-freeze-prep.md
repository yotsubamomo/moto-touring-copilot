# Worklog — W-PREP：E1 Lite 真實凍結前的檢查工具（R0、G-REG、AQ-1 選項 A、align-roles）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-PREP（`decision-20261120-e1-freeze-preparation.md` 第 5.6 節） |
| Lane | Lightweight（同一 record 第 5.0、8 節；Bindings 第 4 節第 1 列） |
| 高風險類別 | H-2、H-3（record 第 5.6、8 節）→ **independent audit 必要，一次**（Bindings 第 5 節觸發條件；`decision-20261117-high-risk-categories.md` §5） |
| 狀態 | **實作、測試與 self-verification 完成，回報 `DONE_WITH_CONCERNS`**（concerns 見第 11 節，都不阻擋）。**Independent audit 尚未進行**（第 10 節，由派工者依 Bindings 第 3.7 節派工）。工具**沒有**在任何真實資料上執行：R0、G-REG、AQ-1 都是 **NOT RUN**；E1 Lite **NOT RUN** |
| Subject | branch `ui0-primary-color-theme`；起點 HEAD `5138f5b`（含 record）；變更 commit `e13513f6cbffb1691ee8ab5e4e0bb0ff99b99d89`（`e13513f`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **契約**：Design Authority record `docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md`（v1；SHA-256 `86a1fc02e1c054a1aecd4b7cbfe1a90f94d7a33a14a6ed07b49d1bdc53791cd4`，開始時以 `sha256sum` 核對相符；commit `5138f5b`）。實作的段落：第 5.1 節 `roles`、第 5.2 節 `greg`、第 5.3 節 `scope`、第 5.5 節 `align-roles`、第 5.6 節 W-PREP 完整契約（AC(1)～(11)、排除、證據、高風險類別）；AC(10) 預演的順序與程序取自第 4、9 節。
- **上層依據**（record 第 5.6 節的 Contract reference 列）：acceptor 2026-11-20 的指示（record 第 0 節）第 5 項「所有不依賴私有資料的準備工作直接完成」。
- **共通證據規則**：SPEC-E1 第 6.0 節 E-1～E-7（`derivation-spec-e1.md`），依 record 第 5.6 節「證據」列適用。
- 派工：主 session 以 `gov-executor` 派工（fresh context），派工內容另加：不得建立其他 branch、不得修改的檔案清單、commit 規則、LF、完整 pytest、AC(11) 的 `git diff` 核對。

### 1.1 範圍與排除

- **範圍**：新增 `experiments/e1_prep/prefreeze_checks.py`（四個子命令）、`tests/test_e1_prefreeze_checks.py`、本 worklog。
- **排除**（record 第 5.6 節與派工內容）：以真實資料執行任何子命令；修改 FM-6 範圍（record 第 1.2 節的 16 個檔）、`experiments/e1_lite/ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md`、既有測試、G3 檔案、治理檔案；Q-1 選 B 的排除邏輯；任何網路請求；push、PR、merge。`docs/review/ui-delta-review-20261120.zip` 與 `docs/handoff/HANDOFF-2026-11-20.md`（工作期間出現的未追蹤檔，不是本 work item 產生）都沒有 stage。

## 2. Executing role and binding reference

- 角色：`executor`，以 `gov-executor` subagent 派工，fresh context。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ad48ed21301386064.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: W-PREP pre-freeze tool」，`pickedEffortModel` 是 `claude-opus-5-5`。
- Executor 自行觀測：agentId `ad48ed21301386064`，在變更 commit `e13513f` 之後、寫本 worklog 之前：assistant 訊息 (`claude-opus-5-5`, `high`) 70 則，集合只有 1 個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個計數內，派工者在採用 return 前依第 3.6 節全程核對。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 record 全文（第 0～13 節）、`.claude/agents/gov-executor.md`、Bindings 第 3.4～3.7、4、5、7 節、SPEC-E1 第 6.0 節、`decision-20261117-high-risk-categories.md` 第 5 節、治理 §3.7、`git-commit-rules.md`、`ANALYSIS_PLAN.md` 的 AP-9，以及（只讀原始碼）`experiments/e1_lite/freeze.py` 全文、`src/moto_copilot/ingest/__main__.py` 全文、`pace/table.py` 全文、`contracts/freeze_manifest.py`（常數、雜湊、`parse_strict_json`、`read_manifest`、`verify_freeze`、`write_*_once`）、`contracts/validate.py` 的契約 1 部分、`contracts/__init__.py`、`ingest/__init__.py`、`pace/__init__.py`、`experiments/cr01_checks/designate_holdout.py`（指定檔的形狀）、`tests/test_e1_freeze.py` 與 `tests/test_ingest_cli.py`（合成 GPX 與開檔紀錄的既有作法）。
2. 實作 `experiments/e1_prep/prefreeze_checks.py`（第 4 節的決定）。
3. 實作 `tests/test_e1_prefreeze_checks.py`（101 個測試，第 5 節 AC 對照表）。
4. 執行第 7 節的檢查：新測試、mutation 檢查、全套 pytest、用語與路徑的 grep、換行、追蹤中的私有路徑。
5. 本機 commit `e13513f`（只有兩個新檔）；本 worklog 另以 record-only commit 提交。
6. 沒有讀取、列出或搜尋 `data/`（含 `data/private/`、`data/bmw/`）；沒有讀 `.env`、任何真實 GPX 或保留行程；沒有執行 `experiments/` 下任何既有腳本（`freeze.py` 只在測試中以合成資料匯入並呼叫 `freeze()`，即 AC(10) 的要求）；沒有網路或 API 呼叫；沒有 push、PR、merge；搜尋只指定 `experiments/`、`tests/`、`src/`、`docs/` 下的明確路徑。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | **AC(1) 的「各至少一例 FAIL，且只有該代碼 FAIL」讀作：每個代碼至少有一例只有它 FAIL**；括號中列出的各變體都必須使該代碼 FAIL。測試對每個變體斷言**確切的** FAIL 集合。下列變體依第 5.1 節的定義**必然**同時使其他代碼 FAIL，測試照實斷言：M2「被排除那一趟是 holdout」「一趟 pace 標為 holdout」「一趟 holdout 標為 pace」→ {M2, M4}（M4 以對照表的 holdout 項目重算，與 D3 對同一個預期值）；D3「與預期值不符」→ {D3, M4}；D2「清單交集」→ {D2, M1, M2, M4}；M1「缺一趟 pace」→ {M1, M2, M3}。只有單一代碼 FAIL 的例子：D1（`rule`）、D2（`k`；15 趟 pace；清單重複）、D3（指定檔自己的雜湊）、M1（缺被排除那一趟；多一趟；重複）、M2（被排除那一趟是 pace）、M3（兩例）。M4 依 record 是「冗餘」的檢查，沒有、也不可能有單獨 FAIL 的例子 | record 第 5.1 節 D3、M2、M4 的定義；AC(1) 的量詞。測試 `test_ac1_every_code_has_a_case_where_only_it_fails` 明列。另見 C-1 |
| D-2 | **AC(10) 預演的順序依第 9 節（R0 在 ingest 之前）**：`roles` → `ingest` main（帶 `--manifest`）→ `greg` → `scope` → `freeze.freeze` → `read_manifest`／`verify_freeze`。AC(10) 的箭頭清單把 `ingest` 寫在 `roles` 之前，但同一句寫「依第 9 節的順序」，而 record 第 4 節 D-2 的更正理由正是「角色核對必須是第一步，在任何 GPX 被開啟之前」。測試另斷言 R0 之前沒有任何 `.gpx` 被開啟 | record 第 4 節 D-2、第 9 節第 2、3 步。另見 C-2 |
| D-3 | `greg` 在計入的折少於 3 時（INCONCLUSIVE）**不印平均帶符號誤差**，該行寫 `mean signed ride-time error: not reported (fewer than 3 counted folds)` | record 第 5.2 節第 5 項引用 AP-9；`ANALYSIS_PLAN.md` AP-9「少於 3 趟時只列趟數，不列……平均帶符號誤差，也不下結論」 |
| D-4 | 標籤逐字取自 record（第 5.1、5.2、5.3 節的反引號內文）；其他輸出行的措辭由本 Executor 寫定，內容只含 record 列出的項目（計數、`k`、雜湊、代碼、判定、彙總）。各行格式見測試的白名單（`ROLES_WHITELIST`、`GREG_WHITELIST`、`SCOPE_WHITELIST`、`ALIGN_WHITELIST`） | record 只列內容，沒有逐字寫出非標籤行 |
| D-5 | `align-roles` **不印標籤**，只印計數（`entries`、`pace`、`holdout`、`excluded`、`trip_role changed`）與新檔的規則 B SHA-256 | record 第 5.5 節「只印計數與新檔的規則 B SHA-256」；AC(6) 的「含標籤中的 not an E1 Lite result」只適用於有標籤的三個子命令。另見 C-3 |
| D-6 | `greg` 印出兩個輸入檔（衍生路段表、行程對照表）的規則 B SHA-256 | record 第 5.2 節第 6 項「輸入檔的規則 B SHA-256」，第 1 項的輸入是這兩個檔 |
| D-7 | M1 ＝ `trip_id` 沒有重複且集合等於三個清單的聯集；「21 趟」由 D2 的各清單趟數保證，M1 不再重複計數 | record 第 5.1 節 M1、D2；避免同一缺陷在兩個代碼重複報告 |
| D-8 | 對照表中缺少的趟：pace／holdout 清單中的趟缺席時 M3 FAIL（「＝ included」不成立）；被排除那一趟缺席時，M2、M3 對它的條件（「既不是 pace 也不是 holdout」「不是 included」）沒有可違反的項目，不 FAIL；缺席本身由 M1 報告 | record 第 5.1 節 M2、M3 的文字是對「項目」的條件 |
| D-9 | `roles` 讀檔只用 `open(path, "rb")` 一次，不呼叫 `is_file`、`exists` 或任何 stat；開不了即 `refused (input_unreadable)` | record 第 5.1 節「除了這兩個檔，不開啟、不列出、不 stat 任何路徑」；AC(2) |
| D-10 | 拒絕訊息寫到標準錯誤，標準輸出為空；不在預期內的例外也以 exit 2 拒絕，只印例外的型別（`refused (unexpected_error): <Type>`），不印 traceback | record 第 5.6 節的 exit code 只有 0／2／3／4；AC(6) 的標準輸出白名單；例外訊息與 traceback 可能含路徑或值（同 `freeze.py` 的作法） |
| D-11 | `greg`／`scope` 讀行程對照表時沿用 `freeze.py` `_trip_roles` 的形狀規則（只讀 `trip_id`、`trip_role`；同一趟列出兩次即拒絕，含同時是 pace 與 holdout） | record 第 5.2 節第 2 項「這些條件與 `freeze.py` 的 `_check_rows` 相同」 |
| D-12 | `roles` 的「對照表算出的保留清單雜湊」在 holdout 項目有重複或含 `,` 而無法定義一個清單時印 `not computable`，M4 FAIL | `holdout_list_sha256` 在這兩種情形拋出 ValueError（FM-5）；fail closed |
| D-13 | `greg` 對計入折的 `r` 再檢查一次有限且 `> −1`，否則拒絕 | 契約 1 的列使實際騎乘時間 > 0，`r > −1` 恆成立；這只是 fail closed 的防護，不改變任何計算 |
| D-14 | 模組以 `from moto_copilot.contracts.freeze_manifest import …` 匯入 record 列出的四個名稱 | record 第 5.6 節：`moto_copilot.contracts`（`freeze_manifest` 的 `parse_strict_json`、`holdout_list_sha256`、`rule_b_sha256`、`HOLDOUT_RULE`） |
| D-15 | 兩個 commit：程式與測試 `e13513f`；本 worklog 為 record-only commit | 沿用 `20261120-ui0-primary-color.md` 的作法；Bindings 第 7 節 record-only paths |

## 5. AC 對照表（E-2）

| AC | 內容（record 第 5.6 節） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | `roles`：一致的合成輸入 PASS；D1、D2（`k`、趟數、重複、交集）、D3（指定檔雜湊不符；與預期值不符）、M1（缺一趟、多一趟、重複）、M2（四種）、M3 各至少一例 FAIL，且只有該代碼 FAIL | `test_ac1_roles_consistent_synthetic_inputs_pass`；`test_ac1_roles_each_failure_gives_exactly_its_codes`（17 例，確切集合見 D-1）；`test_ac1_every_code_has_a_case_where_only_it_fails`；`test_ac1_roles_provisional_is_counted_on_pace_and_holdout_only`；形狀拒絕 `test_ac1_roles_refuses_a_trip_manifest_of_another_shape`（6 例）、`…_a_designation_of_another_shape`（6 例）、`…_input_that_is_not_strict_json`（4 例）、`test_ac1_roles_cli_refusal_exits_2_with_nothing_on_standard_output` | PASS（合成） |
| (2) | `roles` 只開啟兩個給定路徑（替換 `open`／`io.open`、`os.listdir`、`os.scandir`、`os.stat`／`os.lstat`、`Path.iterdir` 的計數器） | `test_ac2_roles_opens_lists_and_stats_nothing_but_the_two_inputs`：開啟紀錄恰為 `[(對照表, "rb"), (指定檔, "rb")]`，列出與 stat 紀錄皆為空 | PASS（合成） |
| (3) | CLI 常數等於 record 記載的值（字串比較）；以合成資料執行 CLI 時因 D3 FAIL；不嘗試產生與真實雜湊相符的代號 | `test_ac3_module_constants_equal_the_decision_record_values`（並在 record 原文中找到同一雜湊字串）；`test_ac3_cli_has_no_option_that_changes_an_expected_value`；`test_ac3_cli_on_synthetic_inputs_fails_on_d3`（FAIL 行恰為 D3、M4、verdict） | PASS（合成） |
| (4) | `greg`：`m` 等於獨立寫法的平均（1e-9）；替身 `loo_folds` 下 ±10 恰為 PASS、略超過為 FAIL、2 折 INCONCLUSIVE、3 折有判定；非 pace 列、趟集合不符、兩個 `ingest_version`、與 `IngestParams()` 不同、契約 1 違反、重複鍵或非有限數時 exit 2 且沒有結果行 | `test_ac4_greg_mean_equals_an_independent_computation`；`test_ac4_greg_limit_includes_its_end_points`（+10、−10、略大於 +10、略小於 −10、3 折）；`test_ac4_greg_cli_exit_codes`；`test_ac4_greg_two_counted_folds_is_inconclusive_without_a_mean`；`test_ac4_greg_and_scope_refuse_bad_rows_with_no_result_line`（5 種 × 2 子命令）；`test_ac4_two_ingest_versions_is_refused_even_if_contract_1_allowed_it`；`test_ac4_greg_and_scope_refuse_a_derived_table_that_is_not_strict`（6 種 × 2）；`test_ac4_greg_and_scope_refuse_a_trip_listed_twice_or_another_trip_count` | PASS（合成） |
| (5) | `greg`、`scope`、`roles` 不寫出任何檔（目錄內容不變、寫入模式的 `open` 為 0）；封鎖 socket | `test_ac5_roles_greg_and_scope_write_nothing`（3 例）；`test_ac5_sockets_are_blocked`；autouse fixture `no_network` | PASS（合成） |
| (6) | 標準輸出白名單；不含 `[Tt][0-9]{3}`、檔名、路徑、日期或時刻；含「not an E1 Lite result」 | `test_ac6_roles_output_is_the_whitelist`；`…_holdout_hash_cannot_be_computed`；`test_ac6_greg_output_is_the_whitelist`；`test_ac6_greg_inconclusive_output_is_the_whitelist`；`test_ac6_scope_output_is_the_whitelist`；`test_ac6_align_output_is_the_whitelist`；`test_ac6_argument_errors_never_echo_what_was_typed`；`test_ac6_an_unexpected_error_prints_its_type_only`。標籤本身含 record 寫定的日期與 record ID，檢查時先移除標籤（D-4） | PASS（合成） |
| (7) | `scope`：`category_scheme` 等於 `build_pace_table` 的值；計數、長度比例、中位數、四分位數等於獨立計算；趟數少於 3 的類別只有計數 | `test_ac7_scope_category_scheme_equals_the_pace_table_header`；`test_ac7_scope_aggregates_equal_an_independent_computation`；`test_ac7_scope_a_category_with_fewer_than_3_trips_has_counts_only` | PASS（合成） |
| (8) | `align-roles`：新檔與輸入只差 `trip_role`；以新檔執行 `roles` PASS；拒絕時不寫；`--out` 已存在時位元組不變 | `test_ac8_align_changes_only_trip_role_and_then_roles_passes`；`test_ac8_align_keeps_non_ascii_text_and_every_other_value`；`test_ac8_align_refuses_unless_d1_to_d3_and_m1_hold_and_writes_nothing`（D1、D2、D3、M1）；`test_ac8_align_does_not_touch_an_existing_output`；`test_ac8_align_refuses_when_the_output_folder_does_not_exist` | PASS（合成） |
| (9) | AST：不匯入 `read_gpx`、`moto_copilot.ingest.gpx`、`moto_copilot.routing`、`experiments.e1_lite`、`experiments.cr01_checks`、`socket`、`urllib`、`http`；不呼叫 `os.listdir`、`glob` | `test_ac9_the_module_imports_no_gpx_reader_network_or_other_experiment`（另限定匯入集合，且不匯入 `os`、`glob`）；`test_ac9_no_constant_names_a_private_path_or_a_gpx_file`（沒有 `data/` 常數、沒有 `.gpx` 字串、argparse 沒有預設路徑） | PASS |
| (10) | 合成的程序預演（第 9 節順序）；保留與排除的合成 GPX 從未被開啟 | `test_ac10_synthetic_rehearsal_of_the_freeze_procedure`：R0 PASS 前沒有開啟 `.gpx`；`ingest` exit 0、`pace trips: 16`、`non-pace entries not opened: 5`、三行 contract check OK、沒有 `refused:`；`greg` 16 趟、PASS；`scope` 完成；`freeze.freeze(data_origin="synthetic", landmarks_path=None, landmarks_basis=None, repo_root=REPO_ROOT)`；`read_manifest`、`verify_freeze`、`verify_landmarks_file(None)` 通過；`holdout` 4 趟且雜湊等於合成清單、`landmarks: null`、計畫 `E1-AP-v1` 與 `1465dbee…a79cf`、`code.files` 恰為 record 第 1.2 節的 16 個鍵、`min_segments 30`、`median_unweighted`；5 個保留／排除的合成 GPX 沒有被開啟（audit hook 的 `open` 事件），也沒有被 `os.stat`／`os.lstat`；`experiments/freeze/` 不存在 | PASS（合成） |
| (11) | `git diff --name-only c92cfac..HEAD` 不含 FM-6 檔、`ANALYSIS_PLAN.md`、`DESIGN.md`、既有測試 | 第 7.4 節的指令輸出 | PASS |

所有「PASS（合成）」都只表示合成資料上的測試通過，**不是**真實資料上 R0、G-REG 或 AQ-1 的結果，也不是 E1 Lite 的結果。

## 6. 合成資料的產生方式（E-3）

- **GPX**：`_track(n)` 產生約 24 km 的鋸齒軌跡，起點 0° N 0° E（海上，不對應任何真實位置），每秒一點，時間是 2000 年的佔位值；速度依 `n` 在 14～18 m/s 間變化，每 1 km 改變轉角（使曲率有變化），10 km 處停 20＋`n` 秒。寫入 pytest 的暫存目錄，以 `read_gpx`／`build_rows`（或預演中由 `ingest` 的 `main`）轉成契約 1 的列。保留與排除的合成 GPX 內容是 `not a GPX file`，讀取它們也會失敗。
- **行程代號**：`T101`～`T116`（pace）、`T201`～`T204`（holdout）、`T301`（excluded）、`T999`（多一趟的例子），全部虛構。合成保留清單雜湊是這 4 個虛構代號的 FM-5 雜湊；**沒有任何測試嘗試產生與真實保留清單雜湊相符的代號**。
- **對照表與指定檔**：依 `designate_holdout.py` 的六個鍵與 `ingest` 對照表的欄位（`trip_id`、`source_file`、`trip_role`、`route_id`、`inventory_status`、`role_status`）在測試中以程式產生。
- **小類別的例子**（AC(7)）：取 4 趟合成列，把可計時列的曲率改為 100、其中 2 列改為 0，使門檻為 100／100。
- **預演的計畫與程式**：讀取版控內的 `experiments/e1_lite/ANALYSIS_PLAN.md` 與 FM-6 的 16 個檔（只讀）；所有輸出都在暫存目錄。
- diff 中沒有真實軌跡、住家附近座標、真實行程代號的對應或真實騎乘時間。

合成資料上的參考輸出（只用來說明輸出格式；**not an E1 Lite result**，不是真實資料的 R0、G-REG 或 AQ-1）：CLI `roles` 以真實常數執行合成輸入 → exit 3，D3、M4 FAIL（AC(3) 的預期）；核心函式以合成預期值 → PASS。`greg` → 16 趟、16 折、`+1.5%`、PASS。`scope` → `curv-tercile-25-85`，三個類別各 105／108／107 段、16 趟。

## 7. Verification（self-verification）

### 7.1 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_e1_prefreeze_checks.py` → `101 passed`。

### 7.2 Mutation 檢查（測試是否抓得到錯誤）

把模組複製到 scratch 目錄，各施一種變異，以指向該副本的測試副本執行（暫時測試檔在執行後刪除，`git status` 確認沒有殘留）：

| 變異 | 結果 |
| --- | --- |
| ±10 不含端點（`<` 取代 `<=`） | 2 failed |
| `roles` 讀檔前多呼叫一次 `Path.exists()`（多一次 stat） | 1 failed（AC(2)） |
| 計入折數下限改為 2 | 3 failed |
| 誤差改用 `r` 而不是 `1/(1+r)−1` | 4 failed |
| `align-roles` 以 `"wb"` 覆寫 | 1 failed |
| 拿掉 `ingest_version` 檢查 | 3 failed |
| `roles` 多印一行虛構代號 | 2 failed |
| 拿掉 M2 中「被排除那一趟既不是 pace 也不是 holdout」子句 | 101 passed：**等價變異**。M2 另以集合相等比較 pace 與 holdout，被排除那一趟若被標為 pace 或 holdout 必然破壞其中之一；只有在它也出現在 pace／holdout 清單時子句才有獨立作用，而那時 D2 已 FAIL。子句保留，因為它是 record 的字面條件 |

### 7.3 全套 pytest（E-1）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（HEAD `e13513f` 的工作目錄）：**`4892 passed in 106.52s (0:01:46)`**。基準 4791（record 第 13 節，HEAD `c92cfac`）＋本 work item 的 101 個新測試；沒有 xfail、skip。完整輸出：

```text
........................................................................ [  1%]
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 14%]
........................................................................ [ 16%]
........................................................................ [ 17%]
........................................................................ [ 19%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 51%]
........................................................................ [ 52%]
........................................................................ [ 54%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 61%]
........................................................................ [ 63%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 70%]
........................................................................ [ 72%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 79%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 89%]
........................................................................ [ 91%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................................ [ 98%]
....................................................................     [100%]
4892 passed in 106.52s (0:01:46)
```

### 7.4 AC(11) 與 git 狀態

```text
$ git diff --name-only c92cfac..HEAD      # 在 e13513f
docs/governance/records/decisions/decision-20261120-e1-freeze-preparation.md
experiments/e1_prep/prefreeze_checks.py
tests/test_e1_prefreeze_checks.py
```

本 worklog 的 record-only commit 之後再加一個 `docs/governance/records/worklog/20261120-e1-freeze-prep.md`。沒有 FM-6 檔、`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md`、既有測試、G3 檔案或治理檔案。

- 暫存清單（`e13513f`）：只有兩個新檔；`grep -E '(^|/)\.env|\.gpx$|\.fit$|^data/'` 沒有命中。
- `git ls-files` 同一 grep：沒有命中（追蹤中 0 個私有或機密路徑）。
- 換行：`git ls-files --eol` 兩個新檔都是 `i/lf w/lf`；檔中沒有 CR（`grep -c $'\r'` 為 0）。本 worklog 於其 commit 前同樣核對。
- 檔案 SHA-256（`e13513f` 的工作目錄，LF）：`prefreeze_checks.py` `6e730e968a3674ac1c072b0f0c56a30d83527ff89227f327d23b19959a3140fc`；`test_e1_prefreeze_checks.py` `a204f8da9ec53574bb568c03062cd7871c5872d185179765f5e33fd6c8319632`。

### 7.5 E-1～E-7

| # | 要求 | 結果 |
| --- | --- | --- |
| E-1 | 完整 pytest 記入 worklog、全數通過、不新增 xfail／skip | 第 7.3 節：4892 passed；沒有 xfail／skip |
| E-2 | 每項 AC 對應的測試名稱與結果 | 第 5 節 |
| E-3 | 測試資料全部合成，寫明產生方式；不嘗試產生與真實保留清單雜湊相符的代號 | 第 6 節 |
| E-4 | 測試沒有網路請求 | autouse fixture 以會使測試失敗的函式取代 `socket.socket` 與 `socket.create_connection`；模組不匯入 `socket`、`urllib`、`http`（AC(9)） |
| E-5 | 不修改既有測試 | 沒有修改任何既有測試；`tests/test_integration_b1.py`、`tests/test_integration_r1.py` 等全部通過（第 7.3 節） |
| E-6 | 高風險類別的 self-verification | 第 8 節 |
| E-7 | 用語 | `grep -niE 'percentile\|p90\|百分位\|google\|verified\|validated\|coverage'` 在兩個新檔中沒有命中；標籤都寫明「not an E1 Lite result」；G-REG 標籤寫明 ±10% 是試算之後訂的、不是獨立的檢查；合成數字只在第 6 節以「not an E1 Lite result」標示出現。模組說明中的 Q1／Q3 是合成或真實列的移動速度描述統計，不是任何 ETA 或保守估計 |

## 8. 高風險類別的 self-verification（H-2、H-3；`decision-20261117-high-risk-categories.md` 第 5 節的清單）

這是 Executor 的 self-verification，**不是** audit。

**H-2 私有騎乘資料與位置**

- `git ls-files` 不含 Bindings 第 5 節 release gate 所列路徑（第 7.4 節）。
- diff 中的座標與時間全部來自第 6 節的合成產生器（0° N 0° E、2000 年）；沒有 fixture 檔，合成檔只在 pytest 暫存目錄。
- 模組沒有指向 `data/` 的常數或預設路徑（AC(9) 第二個測試；argparse 每個選項的預設值都是 `None`），所有路徑都由命令列給定（record 第 5.0 節）。
- 標準輸出只有白名單中的行（AC(6)）；不印 `trip_id`、檔名、路徑、日期或逐趟／逐折的值。拒絕訊息與參數錯誤不重複輸入的值或路徑（`_SafeArgumentParser`；`test_ac6_argument_errors_never_echo_what_was_typed`、`test_ac6_an_unexpected_error_prints_its_type_only`、各拒絕測試的 `_assert_no_private_shapes`）。
- 不送往第三方：模組不匯入任何網路模組，測試封鎖 socket。
- `align-roles` 是唯一會寫檔的子命令：只以 `"xb"` 建立 `--out` 指定的新檔，不覆寫、不建立目錄（AC(8)）。
- **NOT VERIFIED**（需要私有資料）：工具在真實對照表、指定檔與真實衍生路段表上的行為與輸出；真實檔案系統上的路徑行為。這些屬 W-FREEZE，需 acceptor 的授權 (a)、(a′)、(b)。

**H-3 實驗與宣稱的誠信**

- 凍結前沒有開啟保留行程的程式路徑：`roles` 只開啟兩個 JSON（AC(2) 的計數器證明，沒有列出、沒有 stat）；`greg`／`scope` 只開啟兩個 JSON，模組不匯入任何 GPX 讀取器（AC(9)）；預演中 4 個 holdout 與 1 個 excluded 的合成 GPX 沒有被開啟、也沒有被 stat，而且 R0 PASS 之前沒有任何 `.gpx` 被開啟（AC(10)）。
- PASS／FAIL 陳述：`roles` 全部七個代碼都計算並回報；任一 FAIL 即 `verdict: FAIL`（exit 3）；形狀不合格不下判定（exit 2）。`greg` 少於 3 折不下結論、不印平均（AP-9）；±10 含端點，以未捨入的值判定。
- 真實常數無法由 CLI 改變（AC(3)），合成預期值只能經核心函式的關鍵字參數傳入；以合成資料執行 CLI 必然 FAIL（D3），所以合成資料不會在 CLI 上產生 R0 PASS。
- 狀態陳述：本 worklog 的所有 PASS 都標「合成」；R0、G-REG、AQ-1、真實凍結、E1 Lite 都是 **NOT RUN**。
- 技術檢查的結果沒有寫成 E1 Lite 的結果（E-7）。

## 9. Artifacts

| 產物 | 變更 | 識別 |
| --- | --- | --- |
| `experiments/e1_prep/prefreeze_checks.py` | 新增：`roles`、`greg`、`scope`、`align-roles` | commit `e13513f`；SHA-256 `6e730e96…a3140fc` |
| `tests/test_e1_prefreeze_checks.py` | 新增：101 個測試 | commit `e13513f`；SHA-256 `a204f8da…8319632` |
| `docs/governance/records/worklog/20261120-e1-freeze-prep.md` | 新增：本 worklog | record-only commit（`e13513f` 之後） |

## 10. Audit status

**Required**（H-2、H-3；Bindings 第 5 節觸發條件；record 第 8 節）。**尚未進行**；由派工者（主 session 或 Orchestrator）依 Bindings 第 3.7 節派 `primary_reviewer`。R1 的最低核對範圍依 `decision-20261117-high-risk-categories.md` 第 5 節的 H-2、H-3 列。W-PREP 的 audit closure 必須在工具第一次接觸真實資料（W-FREEZE S1）之前完成（record 第 8 節）。本 worklog 不宣告 audit PASS。

### Independent audit

下列 binding 證據由派工者（無角色主 session）記錄，本 Executor 依派工者 2026-11-20 的指示轉錄（N-PREP-01）；audit 的內容與 verdict 以 audit record 原文為準，本節不改寫、不篩選。

- **Audit record**：`docs/governance/records/audit/20261120-e1-freeze-prep-c1-r1.md`（commit `54a379f`；SHA-256 `ebfe61a97fee5bd5cbaf6a276af7e450d3cc100fbbbad2a0ca873c90f6f1d5bd`，本 Executor 以 `sha256sum` 重算相符）。Reviewer 自寫；由派工者自 worktree 原樣複製，兩邊 SHA-256 相同。
- **Round**：R1（cycle 1）。**Subject**：`661b3048a0636690112e68142eb002bd9cfcc1fe`（`e13513f` 的程式與測試＋本 worklog 的第一版）。
- **角色與 mapping**：`primary_reviewer`；有效 mapping 是 Codex（Bindings m3 O-6：`gpt-6.1-sol`／`high`）。`codex login status` → Logged in using ChatGPT。
- **Independent context**：fresh（`--fresh`）thread，專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cxprepr1`：
  - 建立時 detached 於 `661b3048a0636690112e68142eb002bd9cfcc1fe`；
  - 建立時沒有 `data/`，也沒有 `.env`；
  - PATH 第一順位是該 worktree 自己的 `.venv`；
  - `PYTEST_DEBUG_TEMPROOT` 設在該 worktree 之內。
- **Binding 證據**：thread `01a1f6c0-3428-7d40-8cfa-be5cefbccc47`；rollout `~/.codex/sessions/2026/11/20/rollout-2026-11-20T10-19-13-01a1f6c0-3428-7d40-8cfa-be5cefbccc47.jsonl`。`turn_context` 的集合 ＝ {(`gpt-6.1-sol`, `high`, `workspace-write`)}，只有一個元素，等於有效 mapping。Companion exit 0；沒有 usage-limit 訊息；沒有替代或 escalation。
- **存取核對**（派工者）：23 次 tool call、10 次路徑樣式命中，全部逐一核對：
  - call 0：`git ls-files 'data/*' '*.gpx' '.env'`，只列追蹤中的檔；
  - call 15：對 `git ls-files` 輸出的記憶體內檢查，只印計數；
  - call 21：record 的文字。
  沒有任何 call 讀取、列出或搜尋 `data/` 或 `.env`。結束時 worktree 的 `git status` 只有 `?? docs/governance/records/audit/20261120-e1-freeze-prep-c1-r1.md`。
- **Verdict：PASS**。沒有 blocking implementation finding。Routing signals：Q-DA-PREP-01（本 worklog C-1：AC(1) 的單碼 FAIL 與 §5.1 的耦合定義）、Q-DA-PREP-02（`align-roles`／(a′) 的操作前提與工具明列的拒絕條件）。
- **Routing signals 的處置**（Design Authority）：`docs/governance/records/decisions/decision-20261120-e1-freeze-prep-qda.md`（commit `9d193db`；SHA-256 `38debe2bf82ea846a6a8522b204e6fd2aa929f69f59aa124e2ca123aa6db42d6`，本 Executor 重算相符）：
  - **Q-DA-PREP-01**：AC(1) 由 exact FAIL-set 的斷言滿足；M4 依設計是冗餘檢查，不可能單獨 FAIL；實作符合。
  - **Q-DA-PREP-02**：(a′) 的前提更正為「D1、D2、D3、M1、M3 都 OK，而 FAIL 集合恰為 {M2} 或 {M2, M4}」；工具的拒絕集合（D1～D3、M1）不變。(a′) 仍待 acceptor 授權。
  - **C-2**：DA 的筆誤，依第 9 節的順序（本 worklog D-2 的作法）。**C-3**：不加標籤（D-5 不變）。
  - 不需要任何程式或測試變更；不需要 R2；W-PREP 可以結案。
- **Model diversity**：無 model diversity 的主張。Executor 是 `claude-opus-5-5`，Primary Reviewer 是 Codex；Bindings m3 第 5 節沒有宣告任何 diversity 關係，不記 `diversity_lost`。
- **Executor binding 的派工者核對**（Bindings 第 3.6 節，全程）：agentId `ad48ed21301386064`，(`claude-opus-5-5`, `high`) 84 則，集合只有 1 個元素。這取代第 2 節的自我觀測（70 則，只到寫 worklog 之前）。
- **N-PREP-01**：由本節滿足。

## 11. Concerns（都不阻擋本 work item；owner 寫在各列）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | AC(1) 的「且只有該代碼 FAIL」若讀作「括號中的每個變體都只有該代碼 FAIL」，則 M2 的三個變體、D3 的「與預期值不符」、D2 的「交集」依第 5.1 節的定義不可能滿足（M4 與 D3 對同一個預期值、M4 以對照表的 holdout 項目重算）。本 Executor 依量詞「各至少一例」實作並以確切集合斷言（D-1）。若 DA 的意思不同，需要改的是 AC 文字或 M4 的定義，不是程式 | Design Authority（文字確認；不需要新 record，除非要改 M4） |
| C-2 | AC(10) 的箭頭清單（`ingest` → `roles`）與「依第 9 節的順序」（`roles` 在前）不一致；依第 9 節與第 4 節 D-2 實作（D-2） | Design Authority（文字確認） |
| C-3 | `align-roles` 依第 5.5 節不印標籤，所以它的輸出沒有「not an E1 Lite result」字樣（D-5）。它的輸出只有計數與雜湊，沒有任何結果數字；若希望加上標籤，是 DA 對第 5.5 節輸出的補充 | Design Authority |
| C-4 | 真實資料上的行為（輸入檔是否存在、形狀是否與 `designate_holdout.py` 一致、`role_status` 的實際值、R0／G-REG／AQ-1 的結果）全部 **NOT VERIFIED／NOT RUN**；record NV-FRZ-1～4 不變 | acceptor（授權 (a)、(a′)、(b)）；W-FREEZE 的 Executor |
| C-5 | `scope` 只在 acceptor 對 Q-1 選 A 時執行；本 work item 實作它不代表 Q-1 已有答覆 | acceptor（Q-1） |
| C-6 | 輸出行含 `§`、`±`；CLI 以 `sys.stdout.reconfigure(encoding="utf-8")` 輸出 UTF-8（同 `freeze.py`），在 cp950 主控台上這兩個字元可能顯示為亂碼，不影響內容或判定。W-FREEZE 以 `grep` 擷取時以 UTF-8 讀取即可 | W-FREEZE 的 Executor（知悉） |

## 12. Remaining work

- **派工者**：依 Bindings 第 3.6 節全程核對本 Executor 的 binding；依第 3.7 節派 W-PREP 的 independent audit，並在第 10 節填入結果。
- **Reviewer**：R1（H-2、H-3 的最低核對範圍）。Blocking finding 依治理 §4.4，由本 work item 作 targeted correction。
- **Design Authority**：C-1～C-3 的文字確認（不阻擋）。
- **acceptor**：Q-1；授權 (a)、(a′)、(b)、(c)、(d)（record 第 6 節）。W-FREEZE 在 audit closure 與授權之後才開始。
- push、PR、merge：保留給 acceptor（RB-1），本次不進行。

## 13. 結案（2026-11-20）

- **W-PREP 完成**：self-verification（第 7、8 節）加上一次 independent audit closure：R1 `Verdict: PASS`，沒有 blocking finding（`20261120-e1-freeze-prep-c1-r1.md`，`54a379f`）。兩個 routing signal Q-DA-PREP-01、Q-DA-PREP-02 由 Design Authority 裁決關閉（`decision-20261120-e1-freeze-prep-qda.md`，`9d193db`），C-1～C-3 一併處置。沒有程式或測試變更，沒有 R2。第 10 節「尚未進行」與第 12 節的派工者、Reviewer、DA 項目都以本節與第 10 節「Independent audit」為準，已完成。
- **受審的實作**：`e13513f`（`experiments/e1_prep/prefreeze_checks.py`、`tests/test_e1_prefreeze_checks.py`），結案時未變。
- **仍是 NOT RUN**：以真實資料執行的 R0、G-REG、AQ-1 與真實凍結（W-FREEZE），以及 E1 Lite。它們需要 acceptor 對 Q-1 的答覆與授權 (a)、(a′)（依 `decision-20261120-e1-freeze-prep-qda.md` 第 2 節的最終文字）、(b)、(c)、(d)。C-4～C-6 留給 acceptor 與 W-FREEZE。
- **Git**：沒有 push、沒有開 PR、沒有合併（RB-1）。
