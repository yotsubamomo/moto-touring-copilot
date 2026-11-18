# Worklog — Issue #18（SPEC-E1 E1-2）凍結清單的格式與核對（`contracts/freeze_manifest.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #18（SPEC-E1 E1-2），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **cycle 1 R1 BLOCKING（`audit/issue-18-c1-r1.md`，R1-18-01～R1-18-04）→ Executor 的 targeted correction 完成，回報 `DONE`（第 10 節）**：四項 finding 都已修正並有 regression 測試，pytest `2722 passed`；等待 R2。C-18-1、C-18-2 已由 `decision-20261118-issue18-c181.md`（CL-E1-4、CL-E1-5）裁決，#18 不需要修改。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。以下為先前狀態：**Executor 工作完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(9) 與 R-18-1～R-18-4 都有測試證據（第 6 節），pytest `2648 passed`；concerns 不阻擋本 Ticket（第 7 節）。Independent audit 尚未進行 |
| Subject | branch `oc1-run3-e1-rte`；BASE `292150c`；cycle 1 實作 commit `ef73b0e4c0bef98bec5c4cd4ab24cfd4c85e7a15`（`ef73b0e`）；**R1 修正的實作 commit `626e0c0b195ed4f1c528fa909fe2d7ca0ae010e4`（`626e0c0`）**（第 10 節）。本 worklog 在另外的 record-only commit |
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
