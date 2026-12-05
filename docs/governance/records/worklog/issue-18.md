# Worklog — Issue #18（SPEC-E1 E1-2）凍結清單的格式與核對（`contracts/freeze_manifest.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #18（SPEC-E1 E1-2），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **cycle 2 R1 PASS（`audit/issue-18-c2-r1.md`，最終受審 subject `534d267`）；audit 歷程與 tracked items 見第 12 節。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。** 以下為先前狀態：**cycle 1：R1 → R2 → Alternate（UNRESOLVED R1-18-01）→ FA `ruling-20261119-issue18-c1`（分支 (a)）；DA：CL-E1-6、CL-E1-7。cycle 2 的 rework 完成，Executor 回報 `DONE`（第 11 節）**：R-18-5～R-18-13 已實作並有測試，pytest `3113 passed`；等待 cycle 2 R1。以下為先前狀態：**cycle 1 R1 BLOCKING（`audit/issue-18-c1-r1.md`，R1-18-01～R1-18-04）→ Executor 的 targeted correction 完成，回報 `DONE`（第 10 節）**：四項 finding 都已修正並有 regression 測試，pytest `2722 passed`；等待 R2。C-18-1、C-18-2 已由 `decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5）裁決，#18 不需要修改。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。以下為先前狀態：**Executor 工作完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(9) 與 R-18-1～R-18-4 都有測試證據（第 6 節），pytest `2648 passed`；concerns 不阻擋本 Ticket（第 7 節）。Independent audit 尚未進行 |
| Subject | **cycle 2 實作 commit `ade2d940dae1c308bd89f2853461c477cc02a6f3`（`ade2d94`）**（第 11 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `292150c`；cycle 1 實作 commit `ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15`（`ef73b0e`）；**R1 修正的實作 commit `626e0c0b195ed4f1c528fa909fe2d7ca0ae010e4`（`626e0c0`）**（第 10 節）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-18 |

## 1. Contract reference

- **Ticket**：Issue #18 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-18-body.md`）以 `sha256sum` 重算為 `b018ec524785a498640c7933b7dd91f260fa2505e20c43c83e8c4d985d52ae5a`，等於派工內容所述 run record 第 4 節的值。內文是 SPEC-E1 第 6.0 節全文＋第 6.2 節全文＋引用行（SPEC-E1 v1，commit `f61768d`，第 4 節；OC-1）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）：第 4.3 節 FM-1～FM-8、第 4.4 節 DD-E1-1、DD-E1-6、第 5 節、第 6.0 節（禁令、E-1～E-7）、第 6.2 節（E1-2 的範圍、AC、排除、依賴、AB、高風險類別 H-2、H-3）、第 13 節 CL-E1-1～CL-E1-3。
- **Clarification**：`docs/governance/records/decisions/decision-20261118-issue17-c171.md`（CL-E1-1 的規則 T／B；第 2.3 節 R-18-1～R-18-4，MUST）。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.2（H-2）、§3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a79072292b8a2a1ee.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #18 E1-2」。
- Executor 自行觀測（`ef73b0e` 之後、寫本 worklog 之前，以第 3.6 節的掃描方式）：agentId `a79072292b8a2a1ee`，(`claude-opus-5-5`, `high`) 67 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3、Implementation Profile §3–§5、§9、治理 §3.5、§3.7、§3.8、SPEC-E1 全文、decision `issue17-c171` 全文、Issue #18 原文（核對雜湊）、高風險類別 record §5、worklog `issue-17.md`（格式參考）、`docs/conventions/git-commit-rules.md`；程式：`contracts/`（`__init__.py`、`schemas.py`、`validate.py`、`__main__.py`）、`pace/table.py`（`build_pace_table`、`create_pace_table` 的寫檔方式）、`ingest/segments.py`（`IngestParams`、`category_of`）、`ingest/__main__.py` 的輸出格式、`routing/store.py`（`FrozenEntry`）、`routing/snapshot.py`（`is_request_key`、`is_snapshot_id`）；`experiments/cr01_checks/designate_holdout.py` 只讀原始碼（雜湊算法，第 39–44 行），沒有執行。
2. 新增 `src/moto_copilot/contracts/freeze_manifest.py`（範圍 (a)～(e)，第 5 節）。
3. 新增 `tests/test_freeze_manifest.py`（341 個案例），在 pytest 的暫存目錄建立合成的 repository、凍結檔與凍結清單。
4. 突變檢查（第 6 節 E-6）：44 種突變全部被測試抓到（第一次 43 種中 1 種漏網，補測試後抓到）。
5. 全套 pytest：`2648 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `ef73b0e`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本；沒有發出網路請求；沒有產生真實凍結清單，沒有寫入 `experiments/freeze/`；沒有修改 `contracts/__init__.py`、`schemas.py`、`validate.py` 或任何既有檔案、`DESIGN.md`、`docs/spec/`、任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-18-1 | **公開版衍生路段表的檔案格式**讀作 UTF-8 JSON 物件 `{"derived_segments": [rows]}`，恰有這一個鍵；研究用配速表讀作 `{"pace_header", "pace_categories"}`，恰有這兩個鍵（`create_pace_table` 的輸出）。SPEC-E1 沒有寫明公開版衍生路段表的容器（它由 E1-3 寫出） | 既有慣例：`ingest/__main__.py` 寫出 `{"derived_segments": all_rows}`；`contracts` 的 dataset 格式用同一個鍵。見 C-18-1 |
| D-18-2 | FM-8 (3) 的「契約 3 的驗證（含衍生路段表）」同時執行 `validate_pace_table(header, categories, rows)` 與 `validate_derived_segments(rows, "public")` | 兩種讀法（以衍生列做契約 3 的驗證；另外驗證衍生路段表本身）都滿足；`derived_segments.version` 固定為 `public`，不符契約 1 的檔案不是公開版衍生路段表。見 C-18-2 |
| D-18-3 | FM-8 (4) 另核對 `derived_segments.n_rows` 等於檔案的列數 | FM-3 記錄的值與凍結檔不一致即是「不符」；fail closed |
| D-18-4 | FM-4 的「不含 `trip_id`、座標、日期時間（`created_at` 除外）、私有路徑」以兩層實作：(1) 封閉的鍵集合與各欄位的型別／格式；(2) 對生產者可自由填寫的字串（`file`、`category_scheme`、`ingest_version`、`path`、`code.files` 的鍵等）掃描形如 `trip_id`（`T` 加 3 位數字）、日期、時刻、座標（小數點後 ≥ 4 位）、`.gpx` 檔名，以及第一層是 `data/` 的路徑。固定值（`format`、`holdout.rule`）以相等核對，`created_at` 以格式核對 | FM-4、H-2（高風險 record §3.2 第 4 項）。違反訊息只寫欄位與規則，不重複值 |
| D-18-5 | 未寫定格式的欄位的最低型別：`category_scheme`、`ingest_version` 是非空字串；`margin_coeff` 是有限數值（非 bool）；`min_segments` ≥ 1、`n_trips`／`n_rows`／`count` ≥ 0 的整數（非 bool）；`margin_basis`、`method` 取契約 3 的列舉（`schemas.MARGIN_BASES`、`PACE_HEADER.method`）；`plan_id` 依 AP-13 為 `E1-AP-v<N>`；`manifest_id` 的 `YYYYMMDD` 必須是有效日期；`created_at` 為 `+08:00` 的 ISO 8601 且可解析 | FM-1～FM-3、AP-13、契約 3；值與表頭的相等仍由 FM-8 (3) 核對 |
| D-18-6 | 值的相等（FM-8 (3)）：bool 不等於數值；整數與等值的浮點數相等（例如 30 與 30.0） | 避免 `True == 1`；與 CL-B1-15 對整數的讀法一致 |
| D-18-7 | `holdout_list_sha256` 拒絕非字串、含 `,` 或重複的代號（`ValueError`） | 這些情形下相接的文字不能唯一識別一份清單；合法輸入的算法與 `designate_holdout.py` 相同 |
| D-18-8 | FM-6 的「下全部 `.py`」讀作含子目錄（`os.walk`），以大小寫相符的 `.py` 副檔名、一般檔案為準；三個目錄或四個 `contracts` 檔案任一不存在時報錯（不默默縮小範圍） | FM-6；fail closed |
| D-18-9 | `verify_freeze` 每個凍結檔只讀一次位元組，雜湊與解析用同一份位元組，通過後回傳 `VerifiedFreeze`（清單、表頭、類別、衍生列）；任何一項不符拋出 `FreezeVerificationError`（`reason` 屬封閉集合），清單不合格時拋出其子類 `FreezeManifestFormatError` 且不讀任何檔案。例外訊息不含路徑、`trip_id` 或檔案內容；契約驗證的訊息（可能含 `trip_id`）只放在 `details` 屬性 | FM-8「不產生部分結果、不回退」；H-2 |
| D-18-10 | 地標檔的核對另外提供 `verify_landmarks_file(manifest, path_or_None)`（規則 B；`landmarks: null` 時只接受 `None`），不併入 `verify_freeze` | R-18-2；FM-8 的五項不含地標檔，R-22-2 由 E1-6／E1-7 呼叫 |
| D-18-11 | 寫入一次：`write_text_once` 以 `open("xb")` 寫 UTF-8 位元組，含 `CR` 的文字拒絕；目錄必須已存在（不建立）。`write_manifest_once` 先做結構檢查（不合格不寫），以 `sort_keys=True`、`indent=2`、`ensure_ascii=False`、`allow_nan=False` 加檔尾 LF 序列化，回傳規則 T 的雜湊 | 範圍 (e)、R-18-4；不建立目錄，避免寫進未預期的位置 |
| D-18-12 | 不修改 `contracts/__init__.py`（不匯出新模組）；使用者以 `moto_copilot.contracts.freeze_manifest` 匯入 | 範圍只列出新增 `freeze_manifest.py`；`CONTRACT_VERSION` 不變 |

## 5. Artifacts

| 檔案 | 變更（`292150c` → `ef73b0e`） | 已提交內容的 SHA-256（`git show ef73b0e:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `src/moto_copilot/contracts/freeze_manifest.py` | 新檔 | `c8c85da9ffcf63ac78fbde486fd8fa945d244bc4e79d04905589aaf018608033` |
| `tests/test_freeze_manifest.py` | 新檔（341 個案例） | `49883642c5ea0a98fd6e5138a67fcd3637a262e2184476c48cf08254e693ba6c` |

`git ls-files --eol`：兩檔都是 `i/lf w/lf`。沒有修改任何既有檔案。

公開介面（名稱屬 HOW）：`manifest_violations`、`check_manifest`（(a)）；`holdout_list_sha256`（(b)）；`code_fingerprint_paths`、`code_fingerprint`（(c)）；`rule_t_sha256`、`rule_b_sha256`、`rule_t_file_sha256`、`rule_b_file_sha256`（R-18-1）；`verify_freeze`、`verify_code_fingerprint`、`read_manifest`、`verify_manifest_file_sha256`、`verify_landmarks_file`，例外 `FreezeVerificationError`、`FreezeManifestFormatError`（(d)、R-18-2）；`write_text_once`、`manifest_text`、`write_manifest_once`（(e)、R-18-4）。

## 6. Verification

### E-1 pytest（subject `ef73b0e`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  5%]
........................................................................ [  8%]
........................................................................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 16%]
........................................................................ [ 19%]
........................................................................ [ 21%]
........................................................................ [ 24%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 32%]
........................................................................ [ 35%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 51%]
........................................................................ [ 54%]
........................................................................ [ 57%]
........................................................................ [ 59%]
........................................................................ [ 62%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 70%]
........................................................................ [ 73%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 81%]
........................................................................ [ 84%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 92%]
........................................................................ [ 95%]
........................................................................ [ 97%]
........................................................                 [100%]
2648 passed in 56.28s
```

`2307`（BASE 的數字，worklog `issue-17.md` 第 10.3 節）＋ `341`（新測試）＝ `2648`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_freeze_manifest.py` 單獨執行：`341 passed`。測試後 `git status --short` 為空。

### E-2 AC 對測試

測試檔：`tests/test_freeze_manifest.py`（以下省略檔名）。E-1 中全部 PASS。

| AC | 測試 | 結果 |
| --- | --- | --- |
| (1) 合格清單沒有違反；每一個頂層欄位缺少、未知的頂層或段內鍵、`format` 不對時各被拒絕 | `test_ac1_synthetic_valid_manifest_has_no_violation`；`test_ac1_each_missing_top_level_key_is_rejected[...]`（11）；`test_ac1_unknown_top_level_key_is_rejected`；`test_ac1_unknown_key_inside_a_section_is_rejected[...]`（8：五段、`analysis_plans.e1`、`landmarks`、`route_snapshots` 的一項）；`test_ac1_each_missing_section_key_is_rejected[...]`（20）；`test_ac1_wrong_format_is_rejected[...]`（5）；`test_ac1_manifest_that_is_not_an_object_is_rejected`；另有 FM-1～FM-3 的欄位格式：`test_fm1_fm2_identity_fields_are_checked`、`test_fm3_section_values_are_checked`、`test_fm3_plan_id_follows_ap13`、`test_fm3_analysis_plans_has_only_e1_in_format_1`、`test_fm3_landmarks_is_null_or_the_three_keys` | PASS |
| (2) `pace_version` 是 `user-01` 或不符合 `^research-[0-9]{2,}$` 時拒絕（S34、SB2-T10 的 E1 部分） | `test_ac2_pace_version_other_than_research_nn_is_rejected[...]`（11，含 `user-01`、`research-1`、全形數字、結尾換行）；`test_ac2_research_nn_is_accepted[...]`（3）；`test_ac2_a_user_pace_table_behind_a_research_manifest_is_refused`（核對時表頭是 `user-01` → `not_research`，S34） | PASS |
| (3) `file` 含 `/`、`\`、`..`、`:` 或絕對路徑；`path` 不是 `/` 分隔的相對路徑；SHA-256 不是 64 個小寫十六進位 | `test_ac3_file_with_a_directory_drive_dotdot_or_colon_is_rejected[...]`（36：三段 × 12 值）；`test_ac3_plan_path_that_is_not_a_slash_relative_path_is_rejected[...]`（10）；`test_ac3_code_path_that_is_not_a_slash_relative_path_is_rejected[...]`（9）；`test_ac3_sha256_that_is_not_64_lowercase_hex_is_rejected[...]`（64：八個雜湊欄位 × 8 值）；`test_ac3_valid_names_and_paths_are_accepted` | PASS |
| (4) `["T003","T001"]` 的保留清單雜湊等於 SHA-256(`"T001,T003"`)，與 `designate_holdout.py` 相同（閱讀確認，不執行） | `test_ac4_holdout_hash_of_t003_t001_is_sha256_of_t001_comma_t003`；`test_ac4_algorithm_matches_designate_holdout_source_read_not_run`（以文字讀該檔第 41、44 行，不匯入、不執行）；`test_ac4_holdout_list_that_does_not_identify_one_list_is_refused[...]`（3）；`test_ac4_empty_holdout_list_hashes_the_empty_text` | PASS。閱讀確認：該檔以 `sorted(...)` 排序代號、`hashlib.sha256(",".join(holdout_ids).encode()).hexdigest()`（`encode()` 預設 UTF-8），與 FM-5 相同 |
| (5) `route_snapshots` 恰有四個鍵；`route_id` 的十六進位不同、`snapshot_id` 或 `request_key` 重複時拒絕；`FrozenEntry.from_mapping` 由一項（去掉 `route_id`）建立的物件 `is_well_formed()`，三個欄位相同（FM-7） | `test_ac5_route_snapshot_item_with_the_four_keys_is_accepted`；`test_ac5_route_snapshot_item_without_a_key_is_rejected[...]`（4）；`test_ac5_route_snapshot_item_with_a_fifth_key_is_rejected`；`test_ac5_route_id_without_the_snapshot_hex_is_rejected[...]`（5）；`test_ac5_duplicate_snapshot_id_is_rejected`；`test_ac5_duplicate_request_key_is_rejected`；`test_ac5_route_snapshots_must_be_a_list_of_objects[...]`（3）；`test_ac5_frozen_entry_from_an_item_without_route_id_has_the_same_values` | PASS |
| (6) 核對（S45、SB2-T12）：配速表或衍生路段表任一位元組改變、檔案不存在、表頭任一 FM-3 值不同、衍生列含非 `pace` 列或兩個 `ingest_version`、行程集合與表頭 `trip_ids` 不同、計畫檔改變 → 拋出例外且沒有回傳任何部分結果 | `test_ac6_any_changed_byte_of_a_frozen_table_stops[pace/derived]`；`test_ac6_missing_frozen_table_stops[pace/derived]`；`test_ac6_header_value_that_differs_from_the_manifest_stops[...]`（8，FM-3 的八個表頭值各一）；`test_ac6_manifest_value_that_differs_from_the_header_stops[...]`（3）；`test_ac6_bool_does_not_equal_a_number`；`test_ac6_pace_table_that_breaks_contract_3_stops`；`test_ac6_derived_rows_with_a_holdout_trip_stop`；`test_ac6_non_pace_row_check_itself`；`test_ac6_derived_rows_with_two_ingest_versions_stop`；`test_ac6_derived_rows_whose_ingest_version_differs_from_the_manifest_stop`；`test_ac6_derived_trips_that_differ_from_header_trip_ids_stop`；`test_ac6_derived_trip_set_check_itself`；`test_ac6_n_rows_that_differs_stops`；`test_ac6_derived_table_that_breaks_contract_1_stops`；`test_ac6_changed_plan_stops`；`test_ac6_missing_plan_stops`；`test_ac6_pace_file_that_is_not_the_expected_json_stops[...]`（4）；`test_ac6_invalid_manifest_stops_before_any_file_is_read`。每一個都經 `assert_raises_without_result`：呼叫拋出 `FreezeVerificationError`，承接結果的變數仍是 `None` | PASS |
| (7) 程式指紋：LF 與 CRLF 同雜湊；範圍內多一個、少一個、任一檔案改變時核對失敗 | `test_ac7_scope_is_the_fm6_rule`；`test_ac7_same_content_in_lf_and_crlf_has_the_same_hash`；`test_ac7_checkout_with_crlf_still_verifies`；`test_ac7_one_more_file_in_scope_fails[...]`（3）；`test_ac7_one_file_less_in_scope_fails[...]`（3）；`test_ac7_one_changed_file_fails[...]`（3）；`test_ac7_lone_cr_in_code_is_a_change`；`test_ac7_files_outside_the_scope_do_not_matter`；`test_ac7_manifest_with_an_extra_recorded_path_fails`；`test_ac7_missing_scope_directory_is_an_error`；`test_ac7_fingerprint_of_this_repository_lists_the_fm6_files`（只讀本 repo 的 `src/` 與 `experiments/e1_lite/`） | PASS |
| (8) 寫入一次：目標已存在時報錯，既有檔案的位元組不變 | `test_ac8_existing_target_is_an_error_and_keeps_its_bytes`；`test_ac8_existing_manifest_is_not_overwritten`；`test_ac8_invalid_manifest_is_never_written`；`test_ac8_directory_is_not_created` | PASS |
| (9) 只匯入標準函式庫與 `moto_copilot.contracts` 自己的模組（AST） | `test_ac9_module_imports_only_the_standard_library_and_contracts`（絕對匯入必須在 `sys.stdlib_module_names`；相對匯入只到同一 package 的模組；不含 `ingest`、`pace`、`routing` 等；沒有 `__import__`／`importlib`）；`test_ac9_module_has_no_network_or_gpx_reading` | PASS。實際匯入：`__future__`、`datetime`、`hashlib`、`json`、`math`、`os`、`re`、`collections.abc`、`dataclasses`、`pathlib`、`typing`、`.schemas`、`.validate` |
| 範圍：`CONTRACT_VERSION` 不變 | `test_contract_version_is_unchanged`（`0.3`） | PASS |

**R-18-1～R-18-4（decision `issue17-c171` 第 2.3 節）**

| 要求 | 測試 | 結果 |
| --- | --- | --- |
| R-18-1 兩個公開的雜湊函式（規則 T、規則 B）；FM-6 使用規則 T | `test_r18_1_rule_t_keeps_everything_but_crlf`（單獨的 CR、BOM、檔尾換行不變）；`test_r18_1_rule_b_is_the_raw_bytes`；`test_r18_1_fingerprint_uses_rule_t`；`test_ac7_same_content_in_lf_and_crlf_has_the_same_hash` | PASS |
| R-18-2 規則固定：計畫檔與凍結清單檔用 T；配速表、衍生路段表、地標檔用 B；規則不是參數；凍結清單自身雜湊的核對函式 | 程式：`_check_plan`（T）、`_frozen_file`（B）、`verify_landmarks_file`（B）、`verify_manifest_file_sha256`（T），都沒有規則參數。測試：`test_r18_3a_*`、`test_r18_3b_*`、`test_r18_3d_*`；`test_r18_2_manifest_file_with_a_changed_byte_fails_its_own_hash_check`；`test_r18_2_manifest_file_that_is_not_format_1_is_refused`；`test_r18_2_manifest_file_that_is_not_strict_json_is_refused[...]`（4）；`test_r18_2_missing_manifest_file_is_refused`；`test_r18_2_landmarks_null_accepts_only_no_file`；`test_r18_2_recorded_landmark_file_verifies`；`test_r18_2_landmark_file_with_a_changed_byte_or_newline_stops` | PASS |
| R-18-3 (a) 計畫以 LF 與 CRLF 都通過、雜湊等於 LF 內容的 SHA-256；非換行位元組改變、插入單獨的 CR 時拋出 | `test_r18_3a_plan_in_lf_or_crlf_verifies_and_hashes_like_lf[LF/CRLF]`；`test_r18_3a_plan_with_a_changed_non_newline_byte_stops[LF/CRLF]`；`test_r18_3a_plan_with_a_lone_cr_inserted_stops` | PASS |
| R-18-3 (b) 配速表或衍生路段表只把換行改變時拋出 | `test_r18_3b_frozen_table_with_only_its_newlines_changed_stops[pace/derived]`（先確認改變前後規則 T 相同，只有換行不同；配速表由 `create_pace_table` 在 Windows 以 CRLF 寫出，測試改為 LF，衍生表由 LF 改為 CRLF） | PASS |
| R-18-3 (c) 規則 T 對 `b"a\r\r\nb"` 等於 SHA-256(`b"a\r\nb"`) | `test_r18_3c_rule_t_replaces_crlf_once_not_to_a_fixed_point` | PASS |
| R-18-3 (d) 凍結清單以 LF 與 CRLF 存放時自身雜湊的核對都通過 | `test_r18_3d_manifest_file_in_lf_or_crlf_passes_its_own_hash_check[LF/CRLF]` | PASS |
| R-18-4 寫入一次的函式以 UTF-8、只用 LF 寫出；寫出的位元組不含 CR | `test_r18_4_written_bytes_are_utf8_with_lf_only`；`test_r18_4_text_with_a_cr_is_refused_and_nothing_is_written[...]`（2）；`test_r18_4_manifest_round_trips` | PASS |

### E-3 合成資料

測試資料全部在測試中產生：衍生列以 `seg()` 組成（行程代號 `T101`～`T104`、`T190`、`T201`、`T202` 是虛構的；每段 1000 m、60 s、曲率 10／100／300 等整數），經 `pace.create_pace_table`（`min_segments=1`）在暫存目錄寫出 `research-01.json`；合成的「repository」只含 FM-6 範圍與計畫檔的短字串；凍結清單的雜湊都由這些合成檔案算出；路線快照項目的十六進位與 `"a" * 64` 等是虛構值。保留清單雜湊只用 `T201`、`T202` 與 AC(4) 指定的 `T001`、`T003`，沒有嘗試產生與真實保留清單雜湊相符的代號。為證明拒絕而虛構的字串（`T101.json`、`ingest-2026-11-15`、`ingest-09:30`、`near-12.3456-45.6789`、`ride.gpx`、`data/private/x.py` 等）不是位置資訊；diff 中沒有真實軌跡、座標、行程代號的對應或騎乘時間，也沒有公開地標的座標。所有檔案只寫到 pytest 的 `tmp_path`，沒有寫入 `experiments/freeze/`。

### E-4 沒有網路請求

`tests/test_freeze_manifest.py` 有 autouse fixture `no_network`，把 `socket.socket` 換成一律拋出 `AssertionError` 的替身；341 個案例全部在它之下通過。被測模組不匯入任何網路模組（`test_ac9_module_has_no_network_or_gpx_reading`）。

### E-5 修改的既有測試

沒有修改任何既有測試。`tests/test_integration_b1.py`、`tests/test_integration_r1.py` 等既有測試在 E-1 中照常通過。

### E-6 高風險類別 H-2、H-3 的 self-verification（高風險 record §5 的清單）

這是 Executor 的 self-verification，不是 independent audit。

**H-2**
- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。Commit 只含 2 個新檔。
- 凍結清單的格式以封閉的鍵集合排除 `trip_id`、座標、騎乘時間等欄位（凍結清單只有 FM-2、FM-3 的鍵；`trip_ids` 只在版控外的配速表內）；自由字串的掃描另拒絕形如 `trip_id`、日期、時刻、座標、`.gpx` 的值與 `data/` 下的路徑（D-18-4；`test_h2_private_content_in_a_free_string_is_rejected[...]`（7）、`test_h2_paths_under_data_are_rejected`）。
- 寫出的合成凍結清單掃描（`test_h2_written_manifest_has_no_trip_id_coordinate_or_other_date`）：沒有 `T\d{3}`、沒有座標形的小數，日期只有 `created_at` 與 FM-3 固定的 `holdout.rule`，沒有 `data/` 或 `.gpx`。
- 違反訊息與例外訊息不重複值（`test_h2_violation_messages_do_not_echo_values`；`test_ac6_pace_table_that_breaks_contract_3_stops` 確認 `str(error)` 不含 `trip_id`，契約訊息只在 `details`）。
- 模組不開啟 GPX、不連網；只讀呼叫者指定的凍結檔、計畫檔、FM-6 範圍的程式與地標檔。
- 送往第三方的內容：無（本 Ticket 沒有任何外部呼叫）。

**H-3**
- 結果與狀態陳述都對應實際執行的 evidence（E-1、E-2、下方突變表）。沒有執行 E1 Lite、技術檢查或 `experiments/` 的腳本，沒有產生真實凍結清單；G-4～G-11 仍是 BLOCKED（acceptor）。
- 凍結前沒有開啟保留行程的程式路徑：本模組不讀 GPX 或行程對照表。
- SHA-256 核對 fail closed：每一種不符都拋出例外、沒有回傳值、不回退（AC(6)、R-18-3）；清單不合格時不讀任何檔案（`test_ac6_invalid_manifest_stops_before_any_file_is_read`）；不合格的清單不會被寫出（`test_ac8_invalid_manifest_is_never_written`）。
- 用語（E-7）：模組與測試的說明沒有保守估計、P90、百分位數、覆蓋率、Google Maps 或「已驗證」的宣稱；測試檔首寫明「Any number seen here is not an E1 Lite result」。
- **突變檢查**（session scratchpad 的 `mutate_fm.py`：每次替換模組中一段確切文字、跑 `tests/test_freeze_manifest.py`、在 `finally` 寫回原始位元組；結束後模組的 SHA-256 仍是 `c8c85da9…8033`）：

| 突變 | 結果 |
| --- | --- |
| 規則 T 重複替換到不動點 | 抓到 |
| 規則 T 另刪掉單獨的 CR | 抓到 |
| 凍結的兩張表改用規則 T | 抓到 |
| 計畫檔改用規則 B | 抓到 |
| 地標檔改用規則 T | 抓到 |
| 凍結清單自身雜湊改用規則 B | 抓到 |
| 保留清單不排序 | 抓到 |
| 保留清單以 `;` 相接 | 抓到 |
| 忽略未知的鍵 | 抓到 |
| 忽略缺少的鍵 | 抓到 |
| 不檢查 `format` | 抓到 |
| 接受 `user-` | 抓到 |
| 接受一位數的 `research-` | 抓到 |
| `file` 可以含 `..` | 抓到 |
| `path` 可以含 `..` | 抓到 |
| SHA-256 可以是大寫 | 抓到 |
| 不比較 `route_id` 與 `snapshot_id` 的十六進位 | 抓到 |
| 允許重複的 `snapshot_id` | 抓到 |
| 允許重複的 `request_key` | 抓到 |
| 拿掉 FM-4 的掃描 | 抓到 |
| 不比較表頭的 FM-3 值 | 抓到 |
| 拿掉表頭的 `research-` 檢查 | 抓到 |
| bool 等於數值 | 抓到 |
| 不執行契約 3 的驗證 | 抓到 |
| 不執行契約 1 的驗證 | 抓到 |
| 不檢查 `n_rows` | 抓到 |
| 允許非 `pace` 的列 | 第一次**漏網**（完整流程中被行程集合的檢查先擋下，原因碼相同）；補 `test_ac6_non_pace_row_check_itself` 後抓到 |
| 不比較衍生列與清單的 `ingest_version` | 抓到 |
| 不檢查行程集合 | 抓到 |
| 忽略多出的程式檔 | 抓到 |
| 忽略少掉的程式檔 | 抓到 |
| 忽略改變的程式檔 | 抓到 |
| 不走子目錄 | 抓到 |
| 範圍的目錄不存在時不報錯 | 抓到 |
| 寫入時覆寫 | 抓到 |
| 允許含 CR 的文字 | 抓到 |
| 寫出 CRLF | 抓到 |
| 寫出不合格的清單 | 抓到 |
| `landmarks: null` 時接受地標檔 | 抓到 |
| 不核對計畫檔 | 抓到 |
| JSON 允許重複的鍵 | 抓到 |
| 不檢查 `holdout.rule` | 抓到 |
| `created_at` 接受其他時區 | 抓到 |

最終 44 種全部抓到。

- **需要私有資料才能核對的項目**：真實的研究用配速表、公開版衍生路段表、保留清單雜湊等於 `17c33336…8c02`、真實凍結清單通過核對 — **NOT VERIFIED**（required authority = acceptor，RB-7；SPEC-E1 第 5 節 G-4、G-8～G-11）。

### 其他核對

- `git status --short`（commit `ef73b0e` 之後、跑完測試之後）：空。
- `core.autocrlf` 是 `true`，git 提示兩個新檔之後 checkout 時會換成 CRLF；`freeze_manifest.py` 在 FM-6 範圍內，指紋依規則 T 不受影響（`test_ac7_checkout_with_crlf_still_verifies`）。

## 7. Concerns

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-18-1 | **狀態：已裁決——CL-E1-4（`decision-20261118-issue18-c181.md` 第 2 節）確認 D-18-1，#18 不需要修改。** 原內容：**公開版衍生路段表的檔案容器**（D-18-1）：SPEC-E1 沒有寫明，本 Ticket 依既有慣例讀作 `{"derived_segments": [rows]}`。E1-3（#19）寫出時必須用同一容器，否則 E1-2 的核對會以 `unreadable` 停止 | Design Authority（知悉或確認）；Orchestrator 派工 #19 時引用本 worklog D-18-1 | 否（E1-2） |
| C-18-2 | **狀態：已裁決——CL-E1-5（同一 record 第 3 節）接受三項核對，不得由 Executor 放寬或刪除；R1-18-01 的修正只收緊掃描（第 10 節）。** 原內容：**FM-8 (3) 另執行契約 1 的驗證、FM-8 (4) 另核對 `n_rows`、FM-4 的內容掃描**（D-18-2～D-18-4）：都只會拒絕 SPEC-E1 與契約 1 本來就不允許的內容，可能比最窄的讀法嚴格。DA 若認為不應加入，只需刪除對應的檢查與測試 | Design Authority（知悉）；R1 可核對 | 否 |
| C-18-3 | 真實資料的核對（G-4、G-8～G-11）NOT VERIFIED；正式凍結 BLOCKED | acceptor（RB-7、OC-1 §4.2） | 否（不屬本 Ticket） |

## 8. Audit status

- **Required**：Formal lane，每張 Ticket 的 independent audit 必須執行（Bindings 第 5 節；治理 §4.1）；E1-2 標示 H-2、H-3，R1 record 須依高風險 record §5 寫明對兩類的核對。
- **進度**：尚未進行。由 Orchestrator 依 Bindings 第 3.3、3.7 節派工；受審 subject 的實作 commit 是 `ef73b0e`（本 worklog 的 commit 是 record-only path）。
- 本 worklog 第 6 節是 self-verification，不是 audit。

## 9. Remaining work

- Independent audit（R1）與之後的流程：Orchestrator。
- C-18-1、C-18-2：Design Authority 知悉或確認（不阻擋本 Ticket）。
- 不屬本 Ticket：由凍結清單建立 `FrozenEntry` 並交給 `routing`（G-E2／G-APP）；E2 的段落；產生凍結清單的內容與「`synthetic` 不得寫進 `experiments/freeze/`」的檢查（E1-3，#19）；地標檔在 E1-6／E1-7 的使用（R-22-2、R-23-1，呼叫本模組的 `verify_landmarks_file`）；真實資料的凍結（acceptor，BLOCKED）。

本 Ticket 沒有 Executor 的剩餘工作。

## 10. Cycle 1 R1 的 targeted correction（2026-11-19）

本節依 Orchestrator 的派工（targeted correction，HEAD `d4d7a77`，即 `4bd4029` 的下一個 commit）追加。第 1～9 節保留 cycle 1 的原文，只在檔首的狀態與 Subject 兩列、第 7 節兩列前加註；與本節衝突時以本節為準。

### 10.1 輸入與契約引用

- R1 record：`docs/governance/records/audit/issue-18-c1-r1.md`（cycle 1 R1，Ticket independent audit，角色 `primary_reviewer`／Codex），最後一行 `Verdict: BLOCKING`；四項 blocking findings R1-18-01～R1-18-04，修正 owner 都是 Executor。全文已讀，包括「反例探測的可重現方式」一節。
- DA 裁決：`docs/governance/records/decisions/decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5；`derivation-spec-e1.md` 第 13 節「Clarifications（2026-11-18，續）」）。CL-E1-4 確認 D-18-1 的檔案外形；CL-E1-5 接受 D-18-2～D-18-4 三項較嚴的核對，並規定**不得由 Executor 自行放寬或刪除掃描**。本次修正只**收緊**掃描，沒有放寬或刪除任何核對。
- 契約鏈不變：OC-1 → SPEC-E1 v1（含第 13 節 CL-E1-1～CL-E1-5）＋ `decision-20261118-issue17-c171.md`（R-18-1～R-18-4）→ Issue #18。

### 10.2 Binding

- 同一個 `gov-executor` assignment（agentId `a79072292b8a2a1ee`，`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-a79072292b8a2a1ee.jsonl`）以 SendMessage 續派。有效 mapping `claude-opus-5-5`／`high`；沒有 escalation、沒有替代。
- Executor 自行觀測（`626e0c0` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 123 則，集合只有一個元素（含 cycle 1 的訊息）。**這是自我觀測，不是派工者的核對**。
- 沒有使用 bounded assignment，沒有派工任何 subagent。

### 10.3 各 finding 的修正

| Finding | 修正（`src/moto_copilot/contracts/freeze_manifest.py`） | Closure 證據（`tests/test_freeze_manifest.py`） |
| --- | --- | --- |
| **R1-18-01**（High，H-2）FM-4 的禁止內容可以通過結構檢查與序列化 | 掃描的樣式放寬到「形狀」而不是特定寫法：`trip_id` 形（`[Tt][0-9]{3}`，前後可接任何字元）；任何小數（`[0-9]+\.[0-9]+`）或度數符號（座標不必有 4 位小數）；任何分隔符或沒有分隔符的日期（`YYYY[-/._]M[-/._]D`、`(19\|20)YYMMDD`）；時刻（`H:MM`）；`.gpx`／`.fit`（不分大小寫，出現在任何位置）。不是路徑的自由字串不得含 `/`、`\`、`:`（Windows 路徑、磁碟代號、ADS）。兩個路徑欄位（`analysis_plans.e1.path`、`code.files` 的鍵）以 Windows 的路徑語義比較第一層：不分大小寫、去掉結尾的點與空白後等於 `data` 即拒絕；任一層以點或空白結尾也拒絕。掃描的欄位補上 `data_origin` 與 `plan_id`；固定值、列舉以外的每一個字串欄位都在 `_free_strings` 內，其餘（`format`、`manifest_id`、`created_at`、`holdout.rule`、`code.normalization`、各雜湊與代號）以相等或嚴格格式核對。`manifest_text`／`write_manifest_once` 先呼叫同一個檢查，所以不合格就不序列化、不寫檔 | `test_r1_18_01_fm4_content_is_refused_in_check_and_write[...]`（21：Reviewer 的四個反例原樣＋17 個其他形狀；每個都證明 `manifest_violations` 有 FM-4 違反、訊息不含原值、`manifest_text` 與 `write_manifest_once` 拒絕且沒有建立檔案、`verify_freeze` 以 `invalid_manifest` 停止）；`test_r1_18_01_every_string_field_refuses_an_embedded_trip_id[...]`（15 個欄位）；`test_r1_18_01_free_string_fields_are_all_the_string_fields`（掃描欄位＋固定／格式欄位＝format 1 的全部字串欄位）；`test_r1_18_01_the_date_and_time_rule_itself_fires[...]`（8）；`test_r1_18_01_real_shapes_still_pass`（CL-E1-5 表中的真實值形狀與本 repo 的 FM-6 路徑不被誤拒） |
| **R1-18-02**（High，H-2）code mismatch 例外回顯未驗證的路徑與 trip token | `verify_code_fingerprint` 的例外只寫計數（「N file(s) not recorded, M recorded file(s) missing」）或固定句（「a file of the FM-6 scope differs from the manifest (rule T)」「... cannot be listed／read」），`details` 為空；不寫任何路徑 | `test_ac7_one_more_file_in_scope_fails[...]`（改為要求訊息**不含**路徑與檔名，只有計數；見 10.4）；`test_r1_18_02_reviewer_counter_example_echoes_no_path`（Reviewer 的 `T101.py`／`table.py` 反例）；`test_r1_18_02_added_missing_and_changed_files_echo_no_path`（新增、消失、改變三種，路徑含合成的 `T101`、`T202`、日期、`T303`）；`test_r1_18_02_no_verification_message_names_a_path` |
| **R1-18-03**（Medium，H-3）指紋核對先讀完全部檔案才比較 | `verify_code_fingerprint` 先以 `code_fingerprint_paths` 列舉（只 stat，不讀內容），與記錄的集合比較，不同就停止；相同時依排序逐檔以規則 T 計算，第一個不符就停止。`code_fingerprint`（產生指紋）的用途與規則 T 不變。`verify_freeze` 也改成「每項輸入到齊就核對」：配速表讀入、雜湊、解析、表頭比對之後才讀衍生路段表；兩張表都通過之後才讀計畫與程式 | 讀取計數器（替換 `fm.rule_t_file_sha256`／`fm._read_bytes`，記錄呼叫）：`test_r1_18_03_set_mismatch_reads_no_code_file`（0 次）；`test_r1_18_03_recorded_file_missing_reads_no_code_file`（0 次）；`test_r1_18_03_first_hash_mismatch_stops_after_that_file`（只讀第一個檔）；`test_r1_18_03_matching_scope_reads_each_file_once_in_order`；`test_r1_18_03_real_scope_counter_examples`（Reviewer 的兩個真實範圍探測：本 repo 的真實 FM-6 列舉、首檔不符 → 只讀 1 次；加上合成的 `T101.py` → 讀 0 次且訊息不含 `T101`）；`test_r1_18_03_pace_hash_mismatch_reads_nothing_after_it`；`test_r1_18_03_header_mismatch_reads_nothing_after_the_pace_table`；`test_r1_18_03_contract_violation_reads_no_plan_or_code`；`test_r1_18_03_plan_mismatch_reads_no_code` |
| **R1-18-04**（Medium，H-3）不合格的 JSON 值越過專用例外與違反清單 | (1) `_is_finite_number` 先轉成 float，超出範圍的整數（`10**400`）回報為違反，不拋 `OverflowError`。(2) 嚴格 JSON 把巢狀過深的 `RecursionError` 轉成 `ValueError`，經既有路徑成為 `FreezeManifestFormatError`／`unreadable`。(3) 在呼叫既有 validator 之前檢查兩張表的外形：表頭、類別與每一列的值都必須是 validator 能處理的 JSON 純量（字串、bool、null、可轉為 float 的數值），`trip_ids` 是這種純量的陣列；不符以 `contract_violation` 拒絕。(4) 外形通過後，既有 validator 若仍拋出 `TypeError`、`ValueError`、`KeyError`、`AttributeError`、`OverflowError`、`RecursionError`，轉成 `FreezeVerificationError("contract_violation")`（`from None`，訊息不帶內容）。既有 `contracts` 模組與 `CONTRACT_VERSION` 沒有修改 | `test_r1_18_04_huge_integer_is_a_violation_not_an_overflow`（違反清單恰為一則）；`test_r1_18_04_huge_integer_in_a_manifest_file_is_refused`；`test_r1_18_04_deeply_nested_manifest_file_is_refused`；`test_r1_18_04_malformed_derived_value_raises_the_dedicated_exception[...]`（6，含 Reviewer 的 `trip_id: ["T101"]`；每個都證明專用例外、訊息不含值、之後沒有讀計畫或程式）；`test_r1_18_04_malformed_pace_value_raises_the_dedicated_exception[...]`（5，停在配速表、沒有讀衍生路段表）；`test_r1_18_04_huge_integer_in_the_pace_header_is_refused`；`test_r1_18_04_validator_failure_becomes_the_dedicated_exception` |

**Reviewer 的反例逐一對照**：`r"C:\synthetic-private\ride.json"`（路徑字元）、`"24.1,121.1"`（小數）、`"rideT101.json"`（`trip_id` 形）、`"Data/private/plan.md"`（Windows 的 `data`）都在 `R1_COUNTER_EXAMPLES` 中原樣使用；`code_mismatch` 訊息反例、讀取次數反例、`trip_id: ["T101"]` 與 `margin_coeff = 10**400` 都有對應測試（上表）。

**修正前的失敗證據**：把 `ef73b0e` 的模組暫時放回工作目錄（Python 腳本，`finally` 寫回，寫回後雜湊相同），只跑 `-k r1_18`：`51 failed, 15 passed`，四項 finding 都有失敗的測試（R1-18-01：29；R1-18-02：2；R1-18-03：5；R1-18-04：15，以測試函式分組）。15 個通過的是舊碼本來就能擋下的形狀（例如小寫 `data/`）與「不讀檔」的正常路徑，作為回歸保護保留。

### 10.4 修改的既有測試（E-5）

| 測試 | 修改 | 理由 |
| --- | --- | --- |
| `test_ac7_one_more_file_in_scope_fails[...]`（3） | 原本要求新增的路徑**出現在**例外文字中；改為要求路徑與檔名**都不出現**、訊息是「1 file(s) not recorded, 0 recorded file(s) missing」、`details` 為空 | R1-18-02 的 required fix 明列「修正現有相反的測試期待」；AC(7)「多出一個檔案時核對失敗」仍由同一個測試證明 |

其他既有測試沒有修改，全部照常通過（含 R-18-1～R-18-4、CL-E1-1、CL-E1-4 的外形、CL-E1-5 的三項核對）。SPEC-B1、SPEC-R1 的既有測試（`tests/test_integration_b1.py`、`tests/test_integration_r1.py` 等）照常通過。

### 10.5 先前陳述的更正

- 第 4 節 D-18-9 與第 6 節 E-6 H-2 的「例外訊息不含路徑」「違反訊息與例外訊息不重複值」在 cycle 1 **不成立**：`code_mismatch` 會列出路徑（R1-18-02）。修正後成立，證據見 10.3。
- 第 4 節 D-18-4 的掃描在 cycle 1 只涵蓋特定寫法（R1-18-01）；修正後的範圍見 10.3。
- 第 6 節 E-6 H-3「每一種不符都拋出例外」在 cycle 1 對不合格的 JSON 值不成立（R1-18-04）；「不符就停止」沒有涵蓋讀取時點（R1-18-03）。修正後見 10.3。

### 10.6 Artifacts

| 檔案 | 變更（`d4d7a77` → `626e0c0`） | 已提交內容的 SHA-256（`git show 626e0c0:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `src/moto_copilot/contracts/freeze_manifest.py` | 修改（R1-18-01～04） | `c9039027e7286bbcfe0553d6193bd24393dabd64b8cd500a2a880706f8056e75` |
| `tests/test_freeze_manifest.py` | 修改 3 個參數化案例的期待（10.4）；新增 74 個案例（共 415） | `bcad276f4060b3123c71c62908f2dd2d57b443655a94f928be3369c3beb042c1` |

`git diff --stat d4d7a77 626e0c0`：2 files changed, 483 insertions(+), 62 deletions(-)。模組仍只匯入標準函式庫與 `.schemas`、`.validate`（`test_ac9_*` 通過）；`CONTRACT_VERSION` 仍是 `0.3`。

### 10.7 Verification

**E-1**：`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（`626e0c0` 的內容，commit 前的工作目錄與 commit 後相同）：

```text
........................................................................ [  2%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 18%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 26%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 47%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 55%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 63%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 84%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 92%]
........................................................................ [ 95%]
........................................................................ [ 97%]
..........................................................               [100%]
2722 passed in 65.20s (0:01:05)
```

`.venv/Scripts/python.exe -m pytest -q -rxX`，exit 0，完整輸出：

```text
........................................................................ [  2%]
........................................................................ [  5%]
........................................................................ [  7%]
........................................................................ [ 10%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 18%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 26%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 47%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 55%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 63%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 79%]
........................................................................ [ 81%]
........................................................................ [ 84%]
........................................................................ [ 87%]
........................................................................ [ 89%]
........................................................................ [ 92%]
........................................................................ [ 95%]
........................................................................ [ 97%]
..........................................................               [100%]
2722 passed in 61.02s (0:01:01)
```

兩次都沒有 xfail、xpass 或 skip 的摘要。`2648`（cycle 1）＋ `74`（新增案例）＝ `2722`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_freeze_manifest.py` 單獨執行：`415 passed`。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。commit 之後 `git status --short` 為空。

**E-3**：新增測試的值全部是在測試中捏造的：行程代號形的字串（`T101`、`T202`、`T303`、`t101`、`T1012`）、路徑（`C:\synthetic-private\ride.json`、`Data/private/plan.md`、`data./plan.md` 等）、日期（`2026-11-15` 等）、數字（`24.1,121.1`、`12.5`、`10**400`）。它們只作為應被拒絕的輸入，沒有指向任何真實檔案、行程或位置；沒有讀取這些路徑（`Data/private/...` 只出現在字串比較中）。真實範圍的探測只列舉本 repo 已追蹤的 `src/` 與 `experiments/e1_lite/` 程式。

**E-4**：新增測試同樣在 `no_network` autouse fixture 之下執行。

**E-6 突變檢查**（session scratchpad 的 `mutate_fm_r1.py`，方式與第 6 節相同：替換模組中一段確切文字、跑 `tests/test_freeze_manifest.py -x`、在 `finally` 寫回；結束後模組的 SHA-256 仍是 `c9039027…6e75`；輸出在同一目錄的 `mutate_fm_r1.out`）：

| 突變 | 結果 |
| --- | --- |
| R1-18-01 `trip_id` 形恢復邊界限制 | 抓到 |
| R1-18-01 `trip_id` 形只認大寫 | 抓到 |
| R1-18-01 座標恢復「小數 4 位以上」 | 抓到 |
| R1-18-01 允許度數符號 | 抓到 |
| R1-18-01 只認 `YYYY-MM-DD` | 第一次**漏網**（測試值同時觸發路徑字元或小數規則）；補 `test_r1_18_01_the_date_and_time_rule_itself_fires` 後抓到 |
| R1-18-01 允許無分隔的日期 | 抓到 |
| R1-18-01 允許 `.fit` | 抓到 |
| R1-18-01 `.gpx` 只看結尾 | 抓到 |
| R1-18-01 非路徑字串允許路徑字元 | 抓到 |
| R1-18-01 `data` 大小寫敏感 | 抓到 |
| R1-18-01 允許結尾的點或空白 | 抓到 |
| R1-18-01 不掃描 `data_origin` | 抓到 |
| R1-18-01 不掃描 `plan_id` | 抓到 |
| R1-18-02 訊息帶路徑 | 抓到 |
| R1-18-03 先雜湊全部再比集合 | 抓到 |
| R1-18-03 首檔不符不停止 | 抓到 |
| R1-18-03 表頭比對前先讀衍生路段表 | 抓到 |
| R1-18-04 `isfinite` 沒有溢位保護 | 抓到 |
| R1-18-04 不檢查衍生列的外形 | 抓到 |
| R1-18-04 不檢查配速表的外形 | 抓到 |
| R1-18-04 超大整數算作合格純量 | 抓到 |
| R1-18-04 validator 的例外外漏 | 抓到 |
| R1-18-04 巢狀過深的 JSON 外漏 | 抓到 |

最終 23 種全部抓到。cycle 1 的 44 種突變的腳本與輸出同樣在 session scratchpad（`mutate_fm.py`），不在受審 subject 內（R1 的 NV-3）；本節的 23 種同樣如此。這是附加的 self-verification 證據，不是 gate；AC 與 finding 的 closure 證據是上列已提交的測試。

**H-2／H-3 摘要**：H-2——FM-4 的掃描涵蓋每一個自由字串欄位，以形狀而不是特定寫法判定，並套用 Windows 的路徑語義；所有錯誤訊息只寫欄位、規則或計數（10.3）。H-3——集合不符時不讀任何程式內容，第一個不符就停止；配速表的任何不符在讀衍生路段表之前停止；兩張表的任何不符在讀計畫與程式之前停止；不合格的 JSON 值一律經違反清單或 `FreezeVerificationError` 回報（10.3）。真實資料的核對仍是 NOT VERIFIED（required authority = acceptor，RB-7）。

### 10.8 Concerns 與剩餘工作

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-18-4 | 收緊後的 FM-4 掃描會拒絕自由字串中的任何小數（例如 `ingest-0.3`）與 `/`、`:`。目前真實值的形狀（`ingest-b1-1`、`curv-tercile-<整數>-<整數>`、`research-NN`）都通過（`test_r1_18_01_real_shapes_still_pass`）。這是 CL-E1-5「改用不含該形狀的名稱或值，或 route 至 DA」的情形，不是放寬；若之後的 `ingest_version` 需要點號，依 CL-E1-5 route 至 DA | Design Authority（知悉）；R2 可核對 | 否 |
| C-18-3 | 真實資料的核對（G-4、G-8～G-11）NOT VERIFIED；正式凍結 BLOCKED（不變） | acceptor（RB-7、OC-1 §4.2） | 否（不屬本 Ticket） |

- **Audit status**：cycle 1 R1 BLOCKING；本次 targeted correction 之後需要 R2（Orchestrator 依 Bindings 第 3.3、3.7 節派工）。R2 的實作 subject 是 `626e0c0`；本 worklog 的 commit 是 record-only path。本節是 self-verification，不是 audit。
- **R1 的 NV-1、NV-2**：屬 acceptor 與 dispatcher，本修正不涉及。
- 本 Ticket 除了回應 R2 之外，沒有 Executor 的剩餘工作。

## 11. Cycle 2 rework（2026-11-19）

本節依 Orchestrator 的派工（cycle 2，HEAD `cdb511d`，即 `b3eed05` 的下一個 commit）追加。第 1～10 節保留原文，只在檔首的狀態與 Subject 兩列加註；與本節衝突時以本節為準。

### 11.1 輸入、契約引用與授權

- cycle 1 的流程：R1（BLOCKING）→ R2（BLOCKING，R1-18-01 殘餘）→ Alternate（`VERDICT: UNRESOLVED (R1-18-01)`）→ Final Adjudication `docs/governance/records/decisions/ruling-20261119-issue18-c1.md`。已全文讀過，特別是 §3.3（分支）、§3.4（cycle 2 的授權、實質改變、要達成的結果、可修改檔案的封閉清單、closure 證據 1～7、進展限制）與 §3.7（陳述超出證據）。
- DA 裁決（全文讀過）：
  - `decision-20261119-issue18-qda.md`：Q-DA-18-2 → **CL-E1-6**（嚴格 JSON 拒絕解析後不是有限數的任何數字，含 `1e999` 等溢位字面），要求 **R-18-5～R-18-8**；Q-DA-18-1 依 E-DA/D2 交 escalated DA。
  - `decision-20261119-issue18-qda1-escalated.md`（E-DA，Fable 5.2／`xhigh`）：Q-DA-18-1 → **CL-E1-7**（每個字串欄位有封閉語法 FG-1～FG-9；CL-E1-5 的形狀掃描保留為有界補充；「形如座標」不是 FM-4 對座標的定義），要求 **R-18-9～R-18-13**。
  - 兩者都已追加到 `derivation-spec-e1.md` 第 13 節。
- 分支：兩份 record 都要求 #18 修改 → FA ruling 第 3.3 節 **(a)**，cycle 2 依第 3.4 節授權。
- 修改的檔案只限 FA ruling 第 3.4 節的封閉清單：`src/moto_copilot/contracts/freeze_manifest.py`、`tests/test_freeze_manifest.py`、本 worklog。沒有需要改動其他檔案的地方，因此沒有回報 `NEEDS_DA`。`contracts/__init__.py`、`schemas.py`、`validate.py`、`CONTRACT_VERSION`（`0.3`）、`pace`、`ingest` 都沒有修改。

### 11.2 Binding

- 同一個 `gov-executor` assignment（agentId `a79072292b8a2a1ee`）以 SendMessage 續派；有效 mapping `claude-opus-5-5`／`high`（Bindings O-1；E-EX 不適用）。沒有 escalation、沒有替代。
- Executor 自行觀測（`ade2d94` 之後、寫本節之前）：(`claude-opus-5-5`, `high`) 198 則，集合只有一個元素（含 cycle 1 的訊息）。**這是自我觀測，不是派工者的核對**。
- 沒有使用 bounded assignment，沒有派工任何 subagent。

### 11.3 實作（commit `ade2d94`）

| 要求 | 實作（`freeze_manifest.py`） |
| --- | --- |
| R-18-5 | `parse_strict_json` 以 `parse_float` 把每一個帶小數或指數的數字轉成 float 後檢查 `math.isfinite`，不是有限數就拋 `ValueError`；`NaN`／`Infinity`／`-Infinity` 字面照舊由 `parse_constant` 拒絕。時點是解析當下。凍結清單檔經 `read_manifest`／`verify_manifest_file_sha256` 轉成 `FreezeManifestFormatError`；兩張凍結表經 `_parse_object` 轉成 `FreezeVerificationError("unreadable")`；訊息不帶值。超過 float 範圍的整數維持 R1-18-04 的處理 |
| R-18-6 | 公開函式 `parse_strict_json(data: bytes)`：重複鍵、非有限數值、過深的巢狀、不是 UTF-8 或不是 JSON 都拋 `ValueError`，訊息不含輸入（`UnicodeDecodeError` 與 `JSONDecodeError` 轉成新的 `ValueError`，`from None`，因為後者的 `.doc` 保留整份輸入）。模組內三個解析點（`read_manifest`、`verify_manifest_file_sha256`、`_parse_object`）都呼叫它，`json.loads` 只出現在它裡面 |
| R-18-8 | 模組說明與 `parse_strict_json` 的 docstring 寫明「任何解析後不是有限數的數字，含 `1e999` 這類溢位字面」 |
| R-18-9 | `_field_grammar_violations`（由 `manifest_violations` 呼叫，與既有檢查並列）：FG-2 `research-[0-9]{2,}\.json` 且等於 `pace_version`＋`.json`；FG-3 `derived-public-[0-9]{2,}\.json` 且數字串等於 `<NN>`；FG-4 恰為 `landmarks.json`；FG-5 `curv-tercile-<a>-<b>`，`<a>`、`<b>` 為 `0` 或 `[1-9][0-9]{0,3}`、都是 5 的倍數、`<a>` ≤ `<b>`；FG-6 `ingest-[a-z][1-9]-[1-9][0-9]?`（兩個 `ingest_version`）；FG-7 路徑在 `plan_paths(plan_id)` 之內；FG-8 四個 `contracts` 檔之一，或三個前綴下每一段都是 `[a-z_]+([0-9][a-z_]*)?` 的 `.py`。全部以 `fullmatch` 與 ASCII 類別比對。補充 1（`pace_version` 不合格時只檢查樣式、不比較）與補充 2（`plan_id` 不合格時只接受第一種路徑）照原文實作。訊息只寫欄位與規則（FG-8 只寫個數），不重複值或比較的另一欄位的值。FG-1、FG-9、數值與雜湊欄位不變；既有的 `is_valid_file_name`、`is_valid_relative_path` 檢查保留。`manifest_text`／`write_manifest_once` 經同一個 `check_manifest` 拒絕且不建立檔案；`verify_freeze`、`read_manifest`、`verify_manifest_file_sha256`、`verify_landmarks_file` 以 `invalid_manifest` 停止 |
| R-18-10 | 公開：`research_pace_file_name(pace_version)`、`derived_segments_file_name(pace_version)`（`pace_version` 不合格時 `ValueError`）、`LANDMARKS_FILE`、`PLAN_PATH`、`plan_paths(plan_id)`。結構檢查使用同一組定義 |
| R-18-12 | 模組說明改為如實描述三件事：封閉的鍵集合與型別、各欄位的語法、有界的形狀掃描（列出它擋的形狀，寫明「not complete」），並寫明檢查不辨識座標、不宣稱清單不含位置，值是否如實由來源（E1-3、FM-8、G-11）承擔。更正第 85～90 行的註解（現在寫明是固定清單、不是座標的定義）與 `_private_content_violations` 的 docstring（原文「no trip id, coordinate, … in any free string」已刪除），`_free_strings` 的 docstring 同步 |
| DD-E1-1 | 模組仍只匯入標準函式庫與 `.schemas`、`.validate`；語法以樣式與比較實作，不匯入 `pace` 或 `ingest`（`test_ac9_*` 通過） |

### 11.4 Closure 證據對照（E-2；FA ruling 第 3.4 節 closure 證據 1～7）

測試檔：`tests/test_freeze_manifest.py`。全部在 11.7 的 E-1 中 PASS。

| 要求／證據 | 測試 | 結果 |
| --- | --- | --- |
| R-18-11 (a)；closure 1 | `test_r18_11a_out_of_grammar_content_is_refused_everywhere[...]`（**221** 個：CL-E1-7 列出的 17 個字串 × 8 個欄位，含三個檔名欄位加 `.json`、計畫路徑加 `experiments/e1_lite/<字串>.md`、程式路徑加 `src/moto_copilot/pace/<字串>.py` 的放法；`landmarks` 設為非 `null`）。每個案例證明：違反清單有該欄位的 FG 違反；違反訊息與例外訊息不含原字串；`manifest_text` 與 `write_manifest_once` 拒絕且沒有建立檔案；`verify_freeze` 以 `invalid_manifest` 停止，`_read_bytes` 與程式讀取次數都是 0。`test_cycle2_case_count`（17、8、221）。R2 的三個字串（`lat=24,lon=121`、`24,121`、`24N 121E`）都在其中，依 CL-E1-7 §3.3 的語法被拒 | PASS |
| R-18-11 (b)；FG 的邊界 | FG-2 `test_r18_11b_fg2_research_pace_file[...]`（6）；FG-3 `test_r18_11b_fg3_derived_segments_file[...]`（6）、`test_r18_11b_fg2_fg3_follow_pace_version_digits_as_written`（`research-123` ↔ `derived-public-123.json` 合格；`0123` 不合格）；補充 1 `test_r18_11b_fg2_fg3_without_a_valid_pace_version_check_only_their_patterns`、`test_r18_11b_fg2_fg3_patterns_hold_without_the_comparison[...]`（3）；FG-4 `test_r18_11b_fg4_landmarks_file[...]`（4）；FG-5 `test_r18_11b_fg5_category_scheme_accepted[...]`（7，含 `0-0`、`5-5`、`25-120`、`20-120`、`120-450`、`9995-9995`）、`..._refused[...]`（18，含 `24-121`、`120-25`、`10000-10000`、`025-120`、多一段、少一段、`curv-spike0-80-250`、大寫開頭、結尾換行、內含空白、全形數字、正負號、小數）；FG-6 `test_r18_11b_fg6_ingest_version_accepted[...]`（10）、`..._refused[...]`（32：16 個值 × 兩個欄位，含 `ingest-test`、`ingest-b1`、`ingest-b1-0`、`ingest-b0-1`、`ingest-b1-01`、`ingest-b1-100`、`ingest-b12-345`、`ingest-b12-3`、`ingest-n24-1`、`ingest-n24-121`、`ingest-B1-1`、`ingest-0.3`、前後空白、結尾換行、全形數字）；FG-7 `test_r18_11b_fg7_plan_path[...]`（12，含補充 2）；FG-8 `test_r18_11b_fg8_code_files_key[...]`（20，含 CL-E1-7 列出的全部合格與不合格例） | PASS |
| R-18-11 (c)；closure 2（不誤拒） | `test_r18_11c_this_repository_fm6_paths_and_plan_path_pass`（`code_fingerprint(REPO_ROOT)` 的全部鍵、`PLAN_PATH`）；`test_r18_11c_ingest_default_and_built_header_pass`（`IngestParams().ingest_version`，與以 `build_pace_table` 由合成列建立的表頭的 `category_scheme`、`ingest_version`）；`test_r18_11c_tercile_thresholds_always_give_an_fg5_scheme`（2000 組合成曲率，0～9000 度／km，經 `tercile_thresholds` 再 `category_scheme`，全部符合 FG-5）；`test_r18_10_names_from_the_functions_pass_the_check`；既有的 `test_synthetic_freeze_verifies_and_returns_the_frozen_tables`（完整的合成凍結照常通過 `verify_freeze`）；`test_r1_18_01_real_shapes_still_pass` | PASS |
| R-18-11 (d)；語法內的值 | `test_r18_11d_in_grammar_values_pass[...]`（`curv-tercile-25-120`、兩個欄位的 `ingest-n2-41`）。依據：CL-E1-7 §3.4「語法內的值不是結構檢查的違反」 | PASS |
| R-18-11 (e)；保留的掃描 | cycle 1 的 `test_r1_18_01_*`、`test_h2_*` 全部保留並通過；斷言沒有修改（11.5） | PASS |
| R-18-9 的其他讀取點 | `test_r18_9_verify_landmarks_file_stops_before_reading`（讀取 0 次）；`test_r18_9_manifest_file_readers_refuse_out_of_grammar_values[read_manifest/verify_manifest_file_sha256]`（只讀清單檔本身，訊息不含值）；`test_r18_9_fg8_message_counts_keys_and_names_none`；`test_r18_9_messages_do_not_echo_the_compared_value` | PASS |
| R-18-10 | `test_r18_10_canonical_names`；`test_r18_10_names_from_the_functions_pass_the_check` | PASS |
| R-18-7 (a)；closure 3 | `test_r18_7a_non_finite_literal_in_a_frozen_table_is_refused[...]`（12：`1e999`、`-1e999`、`1E400`、`1.8e308` × 衍生列的 `length_m`、表頭的 `margin_coeff`、類別紀錄的 `speed_kmh`；以 `unreadable` 停止、訊息不含字面）；`test_r18_7a_non_finite_literal_in_the_manifest_file_is_refused[...]`（2：`read_manifest` 與 `verify_manifest_file_sha256` 都拋 `FreezeManifestFormatError`，訊息不含字面）；對照 `test_r18_7a_the_same_value_written_finitely_verifies` | PASS |
| R-18-7 (b) | 同上 12 個案例以讀取計數器證明：配速表中的字面 → 只讀了配速表；衍生路段表中的字面 → 只讀了兩張表；兩者都沒有讀計畫檔或程式 | PASS |
| R-18-7 (c) | `test_r18_7c_public_parser_accepts_finite_values[...]`（6，含 `1e308`、`1e-999`、30 位整數）；`test_r18_7c_public_parser_refuses[...]`（11，含 `NaN`、`Infinity`、`-Infinity`、重複鍵、BOM、過深巢狀）；`test_r18_7c_public_parser_refuses_non_utf8_without_echoing_bytes`；`test_r18_6_the_module_parses_every_file_with_the_public_parser`（AST：`json.loads` 只在 `parse_strict_json` 內） | PASS |
| R-18-12；closure 6 | `test_r18_12_module_does_not_claim_to_exclude_coordinates`；陳述更正見 11.6 | PASS |
| R-18-11 (f)、R-18-7 (d)；closure 4 | 突變，11.7 | 全部抓到 |
| closure 7 | 實作 commit `ade2d94` 只含兩個程式與測試檔；worklog 另以 record-only commit | 完成 |

**修正前的失敗證據**：把 `626e0c0`（cycle 1 的程式）的模組暫時放回工作目錄（Python 腳本，`finally` 寫回，寫回後 SHA-256 仍是 `914ede1f…6014`），只跑 cycle 2 的新測試：`351 failed, 40 passed`；R-18-11 (a) 的 221 個案例全部失敗。40 個通過的是舊碼本來就成立的情形（例如合格值、清單檔中的非有限數值已由 `_is_finite_number` 擋下）。

### 11.5 修改的既有測試（E-5；R-18-13）

只把語法外的合成值換成語法內的值，或改用仍能到達原斷言的做法；沒有刪除或弱化任何斷言。

| 測試／常數 | 修改 | 理由 |
| --- | --- | --- |
| `INGEST_VERSION` | `"ingest-test"` → `"ingest-x1-1"` | FG-6。它同時是合成列與表頭的值，清單的兩個 `ingest_version` 取自它 |
| `DERIVED_FILE` | `"derived_public.json"` → `"derived-public-01.json"` | FG-3（`research-01` 對應的名稱） |
| `test_ac2_research_nn_is_accepted[...]` | 改 `pace_version` 時，兩個 `file` 同步改為該版本的名稱 | FG-2、FG-3 把檔名綁到 `pace_version`；斷言（違反清單為空）不變 |
| `test_ac2_a_user_pace_table_behind_a_research_manifest_is_refused` | `user-` 表建在另一個暫存目錄，再把它的位元組放在 `research-01.json`（FG-2 的檔名）下並記錄雜湊；另加一個斷言確認清單仍指向 `research-01.json` | `file` 不能再指向 `user-01.json`；仍驗證 `not_research`（S34） |
| `test_ac6_derived_rows_whose_ingest_version_differs_from_the_manifest_stop` | 清單的 `derived_segments.ingest_version` `"ingest-other"` → `"ingest-x1-2"` | FG-6 內、與列不同的值；斷言（`derived_rows_mismatch`）不變 |
| `test_r1_18_01_real_shapes_still_pass` | `derived_segments.file` `"derived_public.json"` → `"derived-public-01.json"` | FG-3；斷言不變 |
| `test_r1_18_02_no_verification_message_names_a_path` | 不再把檔名改成 `missing.json`，改為刪除 FG-3 名稱下的衍生路段表；斷言改為訊息不含該檔名（`DERIVED_FILE`）與凍結目錄路徑 | `missing.json` 不是合格檔名；仍驗證 `file_missing` 與「訊息不含路徑」 |
| `test_r1_18_04_malformed_derived_value_raises_the_dedicated_exception[...]` | 參數 `["ingest-test"]` → `[INGEST_VERSION]`；「訊息不含 `ingest-test`」→「訊息不含 `INGEST_VERSION`」 | 跟隨常數的值；斷言對象與嚴格程度不變 |

沒有改動：`test_ac6_header_value_that_differs_from_the_manifest_stops` 與 `test_ac6_derived_rows_with_two_ingest_versions_stop` 中的 `"ingest-other"`（它們是表頭與衍生列的值，不是清單欄位，不受語法限制，CL-E1-7 R-18-13 第一點）；`test_ac3_valid_names_and_paths_are_accepted` 對一般函式 `is_valid_file_name("derived_public.json")` 的測試（R-18-13 允許維持）。SPEC-B1、SPEC-R1 的既有測試沒有修改，照常通過。

### 11.6 陳述的更正（R-18-8、R-18-12；FA ruling 第 3.7 節）

- 第 10.3 節 R1-18-01 列「掃描的樣式放寬到『形狀』而不是特定寫法」與第 10.7 節末「以形狀而不是特定寫法判定」**超出證據**：cycle 1 的掃描只以十進位小數與度數符號辨識座標，是一份固定的形狀清單，沒有涵蓋其他寫法（R2、Alternate、FA ruling 第 2.3 節 A 列）。依 CL-E1-7 §3.4，這份掃描描述的是它會擋下什麼，**不是 FM-4 對座標的定義**。cycle 2 之後，結構檢查保證的是「每個字串值都在所屬欄位的封閉語法內」，而**不**保證清單不含任何可被解讀為座標的內容（CL-E1-7 §3.2 末段、F-8）。
- 第 10.7 節 H-2 摘要「FM-4 的掃描涵蓋每一個自由字串欄位」：欄位的範圍成立，但「以形狀判定」的意義依上一點更正。
- 第 10.5 節第 2 點「修正後的範圍見 10.3」：依上一點，10.3 的範圍是一份固定的形狀清單，不是座標的完整範圍。
- 第 4 節 D-18-9、第 10.3 節 R1-18-04 列描述的嚴格 JSON 沒有寫明非有限數值的範圍：cycle 1 只拒絕 `NaN`／`Infinity`／`-Infinity` 三個字面，`1e999` 會被解析成無限大並通過（OBS-ALT-1）。cycle 2 依 CL-E1-6 修正（R-18-5、R-18-8）。
- 第 10.8 節 C-18-4 依 CL-E1-7 §3.3 補充 4 處置：`ingest-0.3` 不在 FG-6 內，之後若需要依該條改名或 route 至 DA。

既有文字保留，以本節為準（做法同第 10.5 節）。

### 11.7 Verification

**E-1**：`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（`ade2d94` 的內容；commit 前的工作目錄與 commit 後相同）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 97%]
........................................................................ [ 99%]
.................                                                        [100%]
3113 passed in 76.01s (0:01:16)
```

`.venv/Scripts/python.exe -m pytest -q -rxX`，exit 0，完整輸出：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 97%]
........................................................................ [ 99%]
.................                                                        [100%]
3113 passed in 80.54s (0:01:20)
```

兩次都沒有 xfail、xpass 或 skip 的摘要。`2722`（cycle 1）＋ `391`（新增案例）＝ `3113`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_freeze_manifest.py` 單獨執行：`806 passed`。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。commit 之後 `git status --short` 為空。

**E-3**：新增測試的字串全部在測試中捏造，不指向任何真實位置、行程或檔案：CL-E1-7 列出的 17 個字串（R2、Alternate 探測 B、C 的寫法，原樣）、各 FG 的邊界值、合成的非有限字面（`1e999` 等）與替換用的哨兵值 `271828.5`、2000 組以固定種子（18）產生的 0～9000 合成曲率。`IngestParams().ingest_version` 與本 repo 的 FM-6 路徑來自已追蹤的程式，不是私有資料。

**E-4**：新增測試同樣在 `no_network` autouse fixture 之下執行。

**E-6 突變檢查**（session scratchpad 的 `mutate_fm_c2.py`，方式與第 10.7 節相同：替換模組中一段確切文字、跑 `tests/test_freeze_manifest.py -x`（兩個「cycle 1 行為」的突變跑整個檔案，其餘以 `-k` 選取相關測試）、在 `finally` 寫回；結束後模組的 SHA-256 仍是 `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014`；輸出在同一目錄的 `mutate_fm_c2.out`）：

| 突變 | 結果 |
| --- | --- |
| **cycle 1 行為：拿掉欄位語法（只有掃描）**（R-18-11 (f)；closure 4） | 抓到 |
| **cycle 1 行為：解析只以 `parse_constant` 拒絕**（R-18-7 (d)） | 抓到 |
| FG-2 樣式接受任何 `.json` | 抓到 |
| FG-2 樣式接受一位數字 | 抓到（補測試後，見下） |
| FG-2 不與 `pace_version` 比較 | 抓到 |
| FG-3 樣式接受一位數字 | 第一次**漏網**（測試值同時被 `<NN>` 的比較擋下）；補 `test_r18_11b_fg2_fg3_patterns_hold_without_the_comparison` 後抓到 |
| FG-3 不比較 `<NN>` | 抓到 |
| FG-4 不檢查 | 抓到 |
| FG-5 不檢查 5 的倍數 | 抓到 |
| FG-5 不檢查 `<a>` ≤ `<b>` | 抓到 |
| FG-5 不限位數 | 抓到 |
| FG-5 允許前導零 | 抓到 |
| FG-6 第二段不限位數 | 抓到 |
| FG-6 字母後不限位數 | 第一次**漏網**（`ingest-b12-345` 同時被第二段的位數擋下）；把 `ingest-b12-3`、`ingest-n24-1` 加入 FG-6 的不合格例後抓到 |
| FG-6 不分大小寫 | 抓到 |
| FG-7 接受 `experiments/e1_lite/` 下任何路徑 | 抓到 |
| FG-7 `plan_id` 不合格時也接受帶版本號的路徑 | 抓到 |
| FG-8 名稱容許多個數字字元 | 抓到 |
| FG-8 接受任何 `src/moto_copilot/` 前綴 | 抓到 |
| FG-8 接受任何 `contracts/` 檔 | 抓到 |
| FG-8 訊息重複鍵 | 抓到 |
| 非有限的浮點數被接受（`_finite_float` 不檢查） | 抓到 |
| 解析錯誤的訊息保留輸入 | 抓到 |

最終 23 種全部抓到（第一次跑 22 種、20 種抓到；兩個漏網的補測試後重跑抓到，另加「FG-2 樣式接受一位數字」一種）。cycle 1 的 R1-18-01～04 修正與它們的回歸測試全部保留並通過（FA ruling 第 3.4 節結果 4）。突變腳本與輸出在 session scratchpad，不在受審 subject 內（同 R1 NV-3、FA ruling NV-4）；它們是附加的 self-verification，closure 證據是上列已提交的測試。

**E-6 H-2／H-3 的 self-verification**（高風險 decision 第 5 節；這不是 audit）：

- **H-2**：`git ls-files` 沒有 release gate 所列的路徑；diff 中的字串全部是合成的（E-3）。結構檢查的範圍依 CL-E1-7 §3.2 如實記錄：它保證每個字串值都在所屬欄位的封閉語法內（L2），加上封閉的鍵集合（L1）與有界的形狀掃描；它**不**辨識語法內的值是否由位置導出，也**不**宣稱清單不含任何可被解讀為座標的數字（數值欄位、雜湊、`curv-tercile-25-120`、`ingest-n2-41`、`research-24121` 都是語法內的值，CL-E1-7 §3.4）。那屬 FM-4 的實質義務，由來源承擔（L3：E1-3 的 R-19-9～R-19-11、FM-8 的綁定、G-11 的 acceptor 授權），不在 #18。所有違反與例外訊息只寫欄位、規則或計數。
- **H-3**：語法外的清單在讀取任何凍結檔、計畫或程式之前以 `invalid_manifest` 停止；非有限數值在解析當下停止，之後不讀計畫或程式（R-18-7 (b)）；陳述依 11.6 更正。真實資料的核對仍是 NOT VERIFIED（required authority = acceptor，RB-7）；正式 E1 Lite NOT RUN。
- **E-7**：新增的程式說明、測試與本節沒有把保守估計稱為 P90、百分位數或覆蓋率，沒有個人配速與 Google Maps 或導航的比較，沒有把啟發式門檻描述為已驗證，沒有把 C2 或 Spike 的數字寫成 E1 Lite 的結果。

### 11.8 Artifacts

| 檔案 | 變更（`cdb511d` → `ade2d94`） | 已提交內容的 SHA-256（`git show ade2d94:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `src/moto_copilot/contracts/freeze_manifest.py` | 修改（R-18-5、6、8、9、10、12） | `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014` |
| `tests/test_freeze_manifest.py` | 修改既有測試的合成值（11.5）；新增 391 個案例（共 806） | `7cde4c8ab407d7969e2a40e36d972d7c4d71da687eec48755681a13aee819925` |

`git diff --stat cdb511d ade2d94`：2 files changed, 621 insertions(+), 32 deletions(-)。

### 11.9 Concerns 與剩餘工作

| # | 內容 | 建議的 owner／authority | 是否阻擋 |
| --- | --- | --- | --- |
| C-18-5 | FG-6 與 FG-8 之後會限制 `ingest` 的版本字串與 FM-6 範圍內的新檔名（例如 E1-3～E1-7 新增的 `.py`）。目前的值與 SPEC-E1 指定的模組名都在語法內；之後落在語法外時依 CL-E1-7 §3.3 補充 4 改名或 route 至 DA，不由 Executor 放寬 | Design Authority（知悉）；#19、#22、#23 的 Executor | 否 |
| C-18-3 | 真實資料的核對（G-4、G-8～G-11）NOT VERIFIED；正式凍結 BLOCKED（不變） | acceptor（RB-7、OC-1 §4.2） | 否（不屬本 Ticket） |

- **Audit status**：cycle 2 自 R1 開始（完整的 independent audit，FA ruling 第 3.4 節「起點與流程」），由 Orchestrator 派工。cycle 2 的實作 subject 是 `ade2d94`；本 worklog 的 commit 是 record-only path。本節是 self-verification，不是 audit。
- 不屬 #18：R-19-8～R-19-11（#19）、R-22-5／R-22-6、R-23-5／R-23-6（#22、#23）；W-E1-FREEZE（acceptor）。
- 本 Ticket 除了回應 cycle 2 的 audit 之外，沒有 Executor 的剩餘工作。

## 12. Closure 前的紀錄更新（record-only，2026-11-19）

本節依 Orchestrator 的派工（HEAD `70dcb70`，即 `534d267` 的下一個 commit）追加，只修改本 worklog。實作、測試與其他檔案沒有修改；`git diff --stat 534d267 70dcb70 -- src tests` 為空。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 12.1 Audit 歷程

各 record 的 SHA-256 由本 Executor 以 `sha256sum` 重算，與 run record 第 6 節所記相同（事件 11、13～17、19）。

| 階段 | Record | 角色 | 結果（record 的最後一行或結論） | SHA-256 |
| --- | --- | --- | --- | --- |
| cycle 1 R1 | `docs/governance/records/audit/issue-18-c1-r1.md` | `primary_reviewer`（Codex） | `Verdict: BLOCKING`：R1-18-01～R1-18-04 | `f51be95514c8f2a2a9853726dd2398792bbd098618bec453adb71b7990aec2ed` |
| cycle 1 R2 | `docs/governance/records/audit/issue-18-c1-r2.md` | `primary_reviewer`（Codex） | `Verdict: BLOCKING`：R1-18-02～04 RESOLVED；R1-18-01 殘餘（沒有小數點或度數符號的座標寫法）NOT RESOLVED | `17643b0727242791d6383b71b44020b3518727dc447aadbd2180dbc80b10e3bf` |
| cycle 1 Alternate | `docs/governance/records/audit/issue-18-c1-alt.md` | `alternate_reviewer` | `VERDICT: UNRESOLVED (R1-18-01)`；AQ-ALT-1 交 DA；OBS-ALT-1（`1e999`） | `8be2c8b256a2849d601d8b1656c7e9ee2ce3c98f928409c9371fca3357bc32e6` |
| Final Adjudication | `docs/governance/records/decisions/ruling-20261119-issue18-c1.md` | `final_adjudicator` | R1-18-01 不 dismiss、不 defer，route DA（Q-DA-18-1、Q-DA-18-2）；分支 (a) 時授權 cycle 2（§3.4） | `43411f8b3711b04e2ae74f62b0a52fc457d05c74a5dc06105a48eecdcf278966` |
| DA（Q-DA-18-2；Q-DA-18-1 依 E-DA/D2 升級） | `docs/governance/records/decisions/decision-20261119-issue18-qda.md` | `design_authority` | **CL-E1-6**：嚴格 JSON 拒絕解析後不是有限數的任何數字（含 `1e999`）；R-18-5～R-18-8 | `35358dfcb6619c542e5ad77fb76d9699fe1bc5ab1998770ae913405777b5d927` |
| DA（Q-DA-18-1，escalated，Fable 5.2／`xhigh`） | `docs/governance/records/decisions/decision-20261119-issue18-qda1-escalated.md` | `design_authority`（E-DA） | **CL-E1-7**：各字串欄位的封閉語法 FG-1～FG-9，掃描保留為有界補充；R-18-9～R-18-13；FA ruling 分支 (a) 成立 | `b84fee6ccdfedbadf487f90bbe437b181f7cd93b315bedd0390c8fc5cc9f11e3` |
| cycle 2 R1（完整 audit） | `docs/governance/records/audit/issue-18-c2-r1.md` | `primary_reviewer`（Codex） | `Verdict: PASS`：沒有新的 blocking 或 non-blocking finding；R1-18-01～04 與 OBS-ALT-1 都判為已處理 | `918f0d27597a252893b7588bb9434235762868e0318a9a23558ad4308fa2e2e0` |

同一階段的 DA 先前紀錄：`decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5，C-18-1、C-18-2）。Reviewer 與 DA 的 binding 核對由派工者記在 run record 第 6 節（cycle 2 R1 是事件 19）；本 worklog 不核對他人的 binding。

### 12.2 最終受審 subject 與實作 commits

- **最終受審 subject**：`534d2671a81af4cb6cb3dd1a81066c1c19cee2e2`（`534d267`，cycle 2 R1 的 detached HEAD），BASE `292150c`。
- **實作 commits**：`ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15`（`ef73b0e`，cycle 1）、`626e0c0b195ed4f1c528fa909fe2d7ca0ae010e4`（`626e0c0`，cycle 1 R1 的 targeted correction）、`ade2d940dae1c308bd89f2853461c477cc02a6f3`（`ade2d94`，cycle 2 rework）。`ade2d94` 之後到 `534d267` 只有 record-only paths（`3722676` 的本 worklog、`534d267` 的 run record）；`534d267` 到 `70dcb70` 只有 cycle 2 R1 record 與 run record。
- 受審程式的 SHA-256（`git show 534d267:<path> | sha256sum`）：`src/moto_copilot/contracts/freeze_manifest.py` `914ede1f0ccb98cdc3b3b8c76f6e41822687cc6dc32b062f9f5a75ee41ea6014`；`tests/test_freeze_manifest.py` `7cde4c8ab407d7969e2a40e36d972d7c4d71da687eec48755681a13aee819925`（與第 11.8 節相同）。

### 12.3 Tracked items 與 owner

| # | 內容 | Owner／authority | 是否阻擋 #18 |
| --- | --- | --- | --- |
| C-18-3 | 真實資料的核對（真實研究用配速表、公開版衍生路段表、保留清單雜湊、真實值的來源、真實凍結清單與其 commit；SPEC-E1 第 5 節 G-4、G-7～G-11）**NOT VERIFIED**；真實凍結（W-E1-FREEZE）**BLOCKED**；正式 E1 Lite／E2 **NOT RUN**。同 cycle 2 R1 的 NV-1 | **acceptor**（RB-7、OC-1 §4.2） | 否 |
| C-18-4 | 掃描與 FG-6 會拒絕含小數點的版本字串（例如 `ingest-0.3`）；依 CL-E1-7 §3.3 補充 4，之後若需要，改用語法內的值或 route 至 DA，不由 Executor 放寬 | **Design Authority**（知悉） | 否 |
| C-18-5 | FG-6、FG-8 約束之後的 `ingest` 版本字串與 FM-6 三個目錄下新增的 `.py` 名稱；目前的值與 SPEC-E1 指定的模組名都在語法內。cycle 2 R1 確認維持此處置（owner 另含 #19、#22、#23 的 Executor） | **Design Authority**（知悉）；#19／#22／#23 的 Executor | 否 |
| R1 c2 NV-2 | cycle 2 R1 的 Codex binding 由 Reviewer 自己 NOT VERIFIED；派工者已在 run record 第 6 節事件 19 記錄核對（`turn_context` 集合 {(`gpt-6.1-sol`, `high`, `workspace-write`)}，符合；record SHA-256 相同） | **Orchestrator**（dispatcher） | 否（事件 19 已記錄） |
| R1 c2 NV-3 | Executor 的突變（44＋23＋23）與以舊模組重跑的失敗數（51、351）：腳本與輸出在 session scratchpad，不在受審 subject 內，Reviewer 沒有重跑 | **Executor**（原始證據的提供者）；Orchestrator（引用） | 否（closure 不依賴它們） |
| R1 c2 NV-4 | #19 的取值來源（R-19-8～R-19-11）、#22／#23 的 parser 重用與語法適用（R-22-5／R-22-6、R-23-5／R-23-6）、E2／routing 的使用端、SPEC-E1 跨 Ticket 的整合、其他平台的 Python 行為 | 各後續 Ticket 的 Executor／Reviewer；SPEC-E1 的 SIA 與 DA phase acceptance | 否（不屬 #18） |

cycle 2 R1 沒有 non-blocking finding，沒有需要 deferral 的 finding。

### 12.4 pytest（HEAD `70dcb70`，寫本節之前）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 16%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 23%]
........................................................................ [ 25%]
........................................................................ [ 27%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 34%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 41%]
........................................................................ [ 43%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 50%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 97%]
........................................................................ [ 99%]
.................                                                        [100%]
3113 passed in 132.67s (0:02:12)
```

與第 11.7 節相同的 3113 個案例；測試前後 `git status --short` 為空。

### 12.5 其他核對

- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。
- 沒有讀取、列出或搜尋 `data/`；沒有讀 `.env`；沒有執行 `experiments/` 下的腳本；沒有使用 `git status --ignored`；沒有網路請求；沒有派工任何 subagent；沒有 push、沒有開 PR、沒有碰 GitHub。
- Binding（Executor 自我觀測，不是派工者的核對）：同一個 assignment agentId `a79072292b8a2a1ee`，有效 mapping `claude-opus-5-5`／`high`；寫本節之前觀測 (`claude-opus-5-5`, `high`) 214 則，集合只有一個元素。

本 Ticket 沒有 Executor 的剩餘工作。
