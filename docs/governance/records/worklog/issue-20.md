# Worklog — Issue #20（SPEC-E1 E1-4）比較與指標（`experiments/e1_lite/metrics.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #20（SPEC-E1 E1-4），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **Executor 工作完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 6 節），pytest `3200 passed`；concerns 不阻擋本 Ticket（第 7 節）。Independent audit 尚未進行。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | branch `oc1-run3-e1-rte`；BASE `4cc9a41`；實作 commit `9512c283ae9a17c8de7a97f4990a8bdde6aa76aa`（`9512c28`）。本 worklog 在另外的 record-only commit |
| 日期 | 2026-11-19 |

## 1. Contract reference

- **Ticket**：Issue #20 的內文。Orchestrator 提供的 scratchpad 原文檔（`issue-20-body.md`）以 `sha256sum` 重算為 `2185ea4e0ffb454ed6742e52dadf32fa4d6bd4dd614a71fac5f23abdc530194e`，等於派工內容所述 run record 第 4 節的值。內文是 SPEC-E1 第 6.0 節全文＋第 6.4 節全文＋引用行（SPEC-E1 v1，commit `f61768d`，第 4 節；OC-1）。沒有呼叫 GitHub，沒有修改 Issue。
- **Spec**：SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md`）全文，特別是第 4.1 節 AP-1～AP-13（本 Ticket：AP-3～AP-7、AP-9、AP-10）、第 4.2 節 RE-*（E1-5 的範圍，本 Ticket 不實作）、第 4.4 節 DD-E1-2、DD-E1-4、DD-E1-6、第 5 節、第 6.0 節（禁令、E-1～E-7）、第 6.4 節（E1-4 的範圍、AC、排除、依賴、AB、高風險類別 H-3）、第 13 節 CL-E1-1～CL-E1-7。
- **Clarifications 與 #20 的關係**：`decision-20261118-issue17-c171.md`、`decision-20261118-issue18-c181.md`、`decision-20261119-issue18-qda.md`、`decision-20261119-issue18-qda1-escalated.md` 都寫明 #20 沒有影響（純函式，不讀寫檔案、不解析清單）。核對第 13 節後沒有衝突：本模組不計算雜湊、不解析 JSON、不讀寫凍結清單。
- **既有行為（引用，不修改）**：`src/moto_copilot/pace/table.py` 的 `timed_rows`、`tercile_thresholds`、`classify`、`category_scheme`、`loo_folds`、`build_pace_table`（SPEC-B1 CL-B1-4、CL-B1-12～15）；`contracts.validate_pace_table`。
- **分析計畫**：`experiments/e1_lite/ANALYSIS_PLAN.md`（`E1-AP-v1`）是 SPEC-E1 的轉寫，以 SPEC-E1 為準。
- **Outcome Contract**：OC-1（`docs/governance/records/outcome-contract.md`）§2.1 第 5 項、§2.3、§4.2。
- **高風險類別**：`decision-20261117-high-risk-categories.md` §3.3（H-3）、§5（self-verification 的清單）。

## 2. Executing role and binding reference

- 角色：`executor`，由 Orchestrator（run `run-20261118-oc1-run3`，root session `4aa33b53-7e44-4d34-b9b8-e631fb6f55c2`）以 `gov-executor` 派工。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據（Bindings 第 3.6 節）：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ae38be2b6270cb6aa.{meta.json,jsonl}`；`meta.json` 的 `agentType` 是 `gov-executor`，`description` 是「Executor: implement Issue #20 E1-4」。
- Executor 自行觀測（`9512c28` 之後、寫本 worklog 之前，掃描該 `jsonl` 中 `type = assistant` 的訊息）：agentId `ae38be2b6270cb6aa`，(`claude-opus-5-5`, `high`) 67 則，集合只有一個元素。**這是自我觀測，不是派工者的核對**；之後的訊息不在這個數字內，Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- Bounded assignments：沒有使用 `gov-investigator` 或 `gov-bounded-worker`，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 Bindings m3（相關節）、SPEC-E1 全文、Issue #20 原文（核對雜湊）、高風險類別 record §3.3、§5、worklog `issue-18.md`（格式參考）、`decision-20261118-issue10-pace-contract.md` 的 CL-B1-12；DA records 中提到 #20 的段落；程式：`pace/table.py` 全文、`pace/__init__.py`、`contracts/schemas.py`（契約 1 欄位）、`contracts/validate.py`（`pace_eligible`、`validate_derived_segments`、`validate_pace_table` 的位置）、`ingest/segments.py` 的 `_category`（曲率為 `null` 時類別才是 `null`）；`DESIGN.md` §5 契約 1 欄位表與不變條件、§6.1 餘裕係數與門檻的規則；`pyproject.toml`、`tests/conftest.py`、`tests/test_e1_analysis_plan.py` 檔首。
2. 新增 `experiments/e1_lite/metrics.py`（範圍 (a)～(e)，第 5 節）。
3. 新增 `tests/test_e1_metrics.py`（87 個案例），全部以合成資料執行。
4. 突變檢查（第 6 節 E-6）：32 種突變全部被測試抓到（第一次 32 種中 3 種漏網，補測試後抓到）。
5. 全套 pytest：`3200 passed`（E-1）。
6. 依 SA-1 在 topic branch 作本機 commit `9512c28`；commit 前以 `git diff --cached --name-only` 確認暫存的只有上列 2 個檔案，不含 `.env`、GPX、FIT、`data/` 或測試的暫存檔。
7. 沒有 push、沒有開 PR、沒有碰 GitHub；沒有讀取、列出或搜尋 `data/`；沒有使用 `git status --ignored`；沒有讀 `.env`；沒有執行 `experiments/` 下任何既有腳本；沒有發出網路請求；沒有執行 E1 Lite；沒有修改 `pace`、`contracts` 或任何既有檔案、`DESIGN.md`、`docs/spec/`、任何 decision／audit／run record。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-20-1 | **M1 的每一折就是 `pace.build_pace_table(rows, 其餘行程, min_segments=…)` 的結果**（只在記憶體中，版本標籤 `e1-loo-fold` 與固定的 `built_at` 不輸出）；一折是否計入取自 `pace.loo_folds`。模組內另核對兩者的門檻與計入結果一致，不一致時拋出 `RuntimeError`（不輸出部分結果） | AC(1)、AC(2)；DD-E1-2「M1 直接使用 `pace` 的函式，不另寫一份」 |
| D-20-2 | **可計時的路段（AP-3）**：配速行程直接用 `pace.timed_rows`；保留行程以「`trip_role` 改為 `pace` 的複本」呼叫同一個 `pace.timed_rows`，使條件與錯誤完全相同（輸入列不被修改）。因此 `quality = ok`、`seg_category` 有值而 `curvature_deg_per_km` 是 `null` 的列是**錯誤**（CL-B1-12），不是略過；`ingest` 產生的列中，曲率為 `null` 時類別也是 `null`，這些列不可計時、同時不進預測與實際 | AP-3「配速行程即 `pace.timed_rows`；保留行程用同一條件」；CL-B1-12 §3.3。見 C-20-1 |
| D-20-3 | **未比較的原因**（封閉集合）：`no_timed_segments`（該趟沒有可計時路段）、`no_training_segments`（其餘行程沒有可計時路段）、`category_without_pace:<類別,…>`（用到沒有配速的類別）。一趟未比較時，所有模型都不比較它（AP-6「同一組行程」） | AP-4、AP-6 |
| D-20-4 | **被排除的路段**：該趟中不是可計時路段的列數；**被排除長度的比例**＝（該趟全部列的 Σ `length_m` − 可計時列的 Σ `length_m`）÷ 該趟全部列的 Σ `length_m`。衍生路段表的列就是裁切後的記錄範圍，所以全部列的長度和是裁切後長度。任一列的 `length_m` 不是大於 0 的有限數時報錯 | AP-3；契約 1 `length_m` 大於 0 |
| D-20-5 | **被排除路段的彙總放在「層」**（資料集 × 熟悉度：`all`／`familiar`／`unfamiliar`），以該層中比較的行程計算（路段數合計、比例的中位數），不分組（被排除的列多半沒有曲率，不能分到 C1～C3） | AP-3「每一層另報告」；範圍 (c)「同一組行程上的……被排除路段的計數與比例中位數」。見 C-20-2 |
| D-20-6 | **AP-9 的適用**：任一格少於 3 趟時只有 `n_trips`，包括 MAE、MAPE、平均帶符號誤差、偏樂觀趟數、被排除路段的彙總，以及 AP-7 的 `n_within` | AP-9「只列趟數……也不下結論」；AC(6)「只有趟數、沒有誤差的鍵」。見 C-20-2 |
| D-20-7 | **AP-7** 以每一趟「全部」組的騎乘時間計算（實際 ≤ M1 騎乘預測 ×（1＋`margin_coeff`）），`margin_coeff` 由呼叫者自凍結的研究用配速表表頭傳入。配速行程的結果帶 `by_construction: true` 與說明文字「係數由同一批配速行程的留一趟殘差導出，這個計數不是獨立的檢查」；保留行程為描述性。說明文字不寫「最多兩趟」：`margin_basis = default`（計入折少於 8）時 0.20 不是由殘差導出，那句話不一定成立 | AP-7；DESIGN §6.1 |
| D-20-8 | **保留行程的額外 fail-closed 檢查**（AC(5) 之外）：配速表必須是 `research-` 版本且通過契約 3 的驗證（`validate_pace_table`，不帶衍生列）；訓練集的行程集合必須等於表頭 `trip_ids`；同一行程不得同時出現在保留輸入與訓練集；所有列的 `ingest_version` 必須等於表頭的值 | 範圍 (b)「以研究用配速表……與 16 趟配速行程的列」；S34、SB2-T10；AP-2 的時間定義由 `ingest_version` 追溯。對合法的輸入不會觸發。見 C-20-3 |
| D-20-9 | **熟悉度**：呼叫者提供 `trip_id → "familiar"／"unfamiliar"`；提供時每一趟（含未比較的）都必須有兩者之一的標籤，否則報錯；不提供時只有 `all` 層 | 範圍 (c)；不補值。見 C-20-4 |
| D-20-10 | **單位與數值**：速度以 m/s 計（`speed_kmh ÷ 3.6`，與 `pace` 相同的運算順序）；時間以秒；MAE 以秒輸出，不在本模組換算分鐘、不四捨五入（報告格式屬 E1-7）。H1 的判定以代碼 `supported`／`not_supported`／`insufficient_trips` 輸出，分別對應「支持 H1」「不支持 H1」「趟數不足，不下結論」 | 範圍排除「任何 I/O 與報告的格式（E1-7）」 |
| D-20-11 | **H1** 只接受 `dataset = pace_loo`；保留行程的比較交給 `h1_verdict` 時報錯。比較的是「全部」熟悉度層、移動時間、C2＋C3 組、M1 對 B0；MAPE 以同一個函式計算，判定用 `<`（嚴格小於） | AP-10 |
| D-20-12 | **模組位置與匯入**：沒有新增 `experiments/e1_lite/__init__.py`；測試以 `importlib.util.spec_from_file_location` 從檔案路徑載入模組。模組只匯入 `__future__`、`datetime`、`math`、`re`、`statistics`、`moto_copilot.contracts`、`moto_copilot.pace`；沒有相對匯入，所以之後的程式可以用任一種方式載入它 | 範圍只要求 `metrics.py`；不為整理新增 package layout（root `CLAUDE.md`）。見 C-20-5 |

公開介面（名稱屬 HOW）：`loo_comparison(rows, trip_ids, *, min_segments)`（(a)）；`holdout_comparison(holdout_rows, pace_header, pace_categories, training_rows)`、`thresholds_from_scheme(scheme)`（(b)）；`summarize(comparison, *, familiarity=None)`（(c)）；`conservative_count(comparison, *, margin_coeff)`（(d)）；`h1_verdict(comparison)`（(e)）；常數 `GROUPS`、`COMPARISONS`、`MIN_TRIPS`、`H1_*`、`AP7_NOTE_*`、`H1_NOTE`。`summarize`、`conservative_count`、`h1_verdict` 的輸出不含 `trip_id`；`loo_comparison`、`holdout_comparison` 的逐趟輸出含 `trip_id`，只供記憶體中使用（寫到哪裡屬 E1-7，AP-12 規定逐趟明細留在版控外）。

## 5. Artifacts

| 檔案 | 變更（`4cc9a41` → `9512c28`） | 已提交內容的 SHA-256（`git show 9512c28:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `experiments/e1_lite/metrics.py` | 新檔 | `2a8414778fcbf48225436f57e8ed1dd3c42b4cbad0805533a338504de9e98ec9` |
| `tests/test_e1_metrics.py` | 新檔（87 個案例） | `7350899dfb42abd1f10547f64178b9610ecfafc91fe9fb2f085d72001c4709de` |

`git ls-files --eol`：兩檔都是 `i/lf w/lf`。沒有修改任何既有檔案。`metrics.py` 會成為凍結清單程式指紋（FM-6）的範圍，凍結之前沒有影響。

## 6. Verification

### E-1 pytest（subject `9512c28`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  9%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 36%]
........................................................................ [ 38%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 45%]
........................................................................ [ 47%]
........................................................................ [ 49%]
........................................................................ [ 51%]
........................................................................ [ 54%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 60%]
........................................................................ [ 63%]
........................................................................ [ 65%]
........................................................................ [ 67%]
........................................................................ [ 69%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 76%]
........................................................................ [ 78%]
........................................................................ [ 81%]
........................................................................ [ 83%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 90%]
........................................................................ [ 92%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 99%]
................................                                         [100%]
3200 passed in 85.22s (0:01:25)
```

`3113`（BASE 的數字，worklog `issue-18.md` 第 11 節）＋ `87`（新測試，`--collect-only` 計數）＝ `3200`。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`tests/test_e1_metrics.py` 單獨執行：`87 passed`。測試後 `git status --short` 為空。

### E-2 AC 對測試

測試檔：`tests/test_e1_metrics.py`（以下省略檔名）。E-1 中全部 PASS。

| AC | 測試 | 結果 |
| --- | --- | --- |
| (1) 每一折的 M1 配速、停等比例與 `category_scheme` 等於以同一折的行程與同一個 `min_segments` 呼叫 `pace.build_pace_table` 的結果；`min_segments` 是參數 | `test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold[1/10/30/34/36/38/40/200]`（每一折、三個類別的 `speed_kmh` 與 `stop_ratio` 完全相等，`category_scheme` 相等）；`loo_comparison` 以 `min_segments` 為必要的 keyword 參數，輸出帶回這個值 | PASS |
| (2) 計入的折與 `pace.loo_folds` 相同；每個計入折的 M1 騎乘殘差（實際 ÷ 預測 − 1，全部可計時路段）等於 `loo_folds` 的 `r`（容許 1e-9） | `test_ac2_counted_folds_and_ride_residuals_equal_loo_folds[…]`（8 個 `min_segments`；同時核對門檻）；`test_ac2_the_parameters_cover_counted_and_not_counted_folds`（證明參數涵蓋全部計入、部分計入與全部不計入）；`test_ac2_not_counted_folds_carry_the_reason` | PASS |
| (3) B0、B1、R、MAE、MAPE、平均帶符號誤差在一組手算的合成案例上相等；B0 不受 `min_segments` 影響 | `test_ac3_b0_b1_r_on_a_hand_computed_case`（v0＝15 m/s、v1＝5000/350 m/s、ρ＝1/6；B0＝200 s、B1＝210 s、R＝233.33 s；C1 組的三個值；M1 的兩種時間；門檻 `curv-tercile-100-300`）；`test_ac3_mae_mape_and_mean_signed_error_on_a_hand_computed_case`（M1：MAE 10 s、MAPE 6.667 %、平均帶符號 0 %、偏樂觀 1；B0：MAE 46.667 s、MAPE 18.333 %、平均帶符號 1.667 %、偏樂觀 1）；`test_ac3_b0_does_not_depend_on_min_segments`（手算案例 `min_segments` 1 與 2 的 v0 相同；合成資料 1 與 30 每一趟的 baselines 相同、組成相同的組 B0 相同）；`test_ac3_metrics_are_computed_on_the_loo_output_too`；另 `test_ac5_holdout_baselines_come_from_the_pace_trips`（保留行程的手算 B0、B1、R） | PASS |
| (4) `suspect`、`invalid` 與 `curvature_deg_per_km` 為 `null` 的列同時不進預測與實際；只有這些列的行程記為未比較 | `test_ac4_untimed_rows_leave_prediction_and_actual_alike_loo`（每趟加入三種列，帶有自己的時間；所有組的預測與實際、配速、baselines 不變；被排除的路段數與長度比例正確）；`test_ac4_a_trip_with_only_untimed_rows_is_not_compared_loo`（原因 `no_timed_segments`，比例 1.0，也不進其他折的訓練集）；`test_ac4_untimed_rows_leave_prediction_and_actual_alike_holdout`；`test_ac4_a_holdout_trip_with_only_untimed_rows_is_not_compared`；`test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace`（D-20-2） | PASS |
| (5) 保留行程：`category_scheme` 不是 `curv-tercile-<整數>-<整數>` 時報錯；用到沒有配速的類別時該趟未比較；保留輸入含 `pace` 列、或訓練集含非 `pace` 列時報錯 | `test_ac5_a_category_scheme_that_is_not_curv_tercile_integers_is_an_error[…]`（11：`curv-spike0-80-250`、缺一個數、非數字、多一段、小數、負號、結尾換行、前置空白、空字串、`None`、整數）；`test_ac5_thresholds_are_restored_from_the_scheme`；`test_ac5_holdout_uses_the_research_table_and_its_scheme_thresholds`（衍生列的 `seg_category` 全部改成錯的仍依門檻分類；M1 兩種時間與每組的路段數）；`test_ac5_a_holdout_trip_with_a_category_without_pace_is_not_compared`（`category_without_pace:C3`、`:C1`，彙總的原因計數）；`test_ac5_a_pace_row_in_the_holdout_input_is_an_error`；`test_ac5_a_non_pace_row_in_the_training_set_is_an_error`（含行程集合相同、只有一列角色不同的情形）；另 D-20-8：`test_holdout_refuses_a_user_pace_table`、`test_holdout_refuses_a_table_that_breaks_contract_3`、`test_holdout_refuses_a_training_set_that_is_not_the_tables_trips`、`test_holdout_refuses_a_trip_in_both_inputs`、`test_holdout_refuses_another_ingest_version` | PASS |
| (6) 某格 2 趟時只有趟數、沒有誤差的鍵；3 趟時有 | `test_ac6_a_cell_with_two_trips_has_only_the_trip_count`（鍵集合恰為 `{"n_trips"}`，兩種比較與被排除路段的格）；`test_ac6_a_cell_with_three_trips_has_the_errors`（鍵集合 `{"n_trips", "models"}`，每個模型恰有四個指標）；`test_ac6_every_group_is_reported_for_both_comparisons`；`test_all_models_are_compared_on_the_same_trips`；`test_familiarity_splits_the_layers`（熟悉度層中 2 趟、1 趟的格） | PASS |
| (7) H1：3 趟而 M1 的 MAPE 等於 B0 時「不支持」；小於時「支持」；2 趟時「趟數不足」 | `test_ac7_three_trips_with_equal_mape_is_not_supported`（先斷言兩個 MAPE 完全相等）；`test_ac7_three_trips_with_a_smaller_m1_mape_is_supported`；`test_ac7_three_trips_with_a_larger_m1_mape_is_not_supported`；`test_ac7_two_trips_is_insufficient`（沒有 MAPE 的鍵）；`test_ac7_h1_uses_only_the_c2_c3_group_of_moving_time`；`test_ac7_h1_is_not_judged_on_holdout_trips`；`test_ac7_h1_on_the_loo_output_agrees_with_the_summary` | PASS |
| (8) 模組不匯入 `read_gpx`、`routing` 或任何開檔的函式 | `test_ac8_module_imports_only_pace_contracts_and_pure_standard_modules`（AST：匯入集合恰為 `__future__`、`datetime`、`math`、`re`、`statistics`、`moto_copilot.contracts`、`moto_copilot.pace`，沒有相對匯入）；`test_ac8_module_names_no_gpx_reader_routing_or_file_function`（AST 中沒有 `open`、`read_gpx`、`read_gpx_geometry`、`read_text`、`write_text`、`create_pace_table`、`load_pace_table`、`Path`、`os`、`io`、`socket`、`urllib`、`http`、`routing`、`ingest`、`get_route`、`__import__`、`importlib`、`exec`、`eval` 等名稱）；`test_ac8_functions_run_without_opening_any_file`（`builtins.open` 與 `Path.open` 換成一律失敗的替身，五個公開函式在配速與保留兩種資料上都執行成功） | PASS |

其他：`test_the_five_groups_of_ap6`、`test_the_c2_c3_group_adds_up_c2_and_c3`（AP-6 的分組）；`test_familiarity_must_label_every_trip[…]`（3）；`test_summary_has_no_trip_id`；`test_summarize_refuses_an_unknown_dataset`；AP-7：`test_ap7_counts_trips_within_the_margin_on_pace_trips_with_the_by_construction_mark`、`test_ap7_actual_equal_to_the_margin_limit_counts_as_within`、`test_ap7_on_holdout_trips_is_descriptive`、`test_ap7_fewer_than_three_trips_has_only_the_count`、`test_ap7_refuses_a_bad_margin[…]`（6）、`test_ap7_uses_only_compared_trips`；`test_ap7_and_h1_wording_follow_the_term_rules`；`test_loo_refuses_a_holdout_trip`、`test_loo_refuses_a_bad_min_segments`、`test_loo_and_holdout_do_not_change_their_inputs`、`test_synthetic_rows_conform_to_contract_1`。全部 PASS。

### E-3 合成資料

測試資料全部在測試中產生，沒有座標、軌跡或日期時間欄位（契約 1 公開版的列不含這些）：
- `seg()` 組成單一列：行程代號 `T101`～`T110`（配速）、`T201`～`T203`（保留）是虛構的；類別依測試內固定的 `curv-spike0-80-250` 規則，曲率為 `null` 時類別為 `null`（與 `ingest` 的 `_category` 相同）；`ingest_version` 是虛構的 `ingest-test`。
- `pace_dataset()`、`holdout_rows_for()` 以 `random.Random(20)`、`random.Random(7)` 產生曲率（一組固定值加 0～4 的雜訊）、長度（400～2500 m）、移動時間（由虛構的速度式算出）與停等；其中一趟只取高曲率，用來產生不計入的折。
- 手算案例 `hand_rows()` 與 `hand_comparison()`、`h1_comparison()`、`ride_comparison()` 的數值是為了能手算而選的整數。
- 研究用配速表只在記憶體中由 `pace.build_pace_table`（`research-01`）建立，沒有寫出任何檔案。
- `test_synthetic_rows_conform_to_contract_1`：合成的列通過契約 1（公開版）的驗證。

diff 中沒有真實的軌跡、座標、行程代號的對應、騎乘時間，也沒有公開地標的座標；沒有嘗試產生與真實保留清單雜湊相符的代號（本模組不計算雜湊）。以合成資料得到的任何數字（例如合成資料上 H1 的判定）都不是 E1 Lite 的結果。

### E-4 沒有網路請求

`tests/test_e1_metrics.py` 有 autouse fixture `no_network`，把 `socket.socket` 與 `socket.create_connection` 換成一律拋出 `AssertionError` 的替身；87 個案例全部在它之下通過。被測模組不匯入任何網路模組（AC(8) 的兩個 AST 測試）。

### E-5 修改的既有測試

沒有修改任何既有測試。`tests/test_integration_b1.py`、`tests/test_integration_r1.py`、`tests/test_pace_table.py` 等既有測試在 E-1 中照常通過。

### E-6 高風險類別 H-3 的 self-verification（高風險 record §5 的清單）

這是 Executor 的 self-verification，不是 independent audit。

- **結果與狀態陳述對應實際執行的 evidence**：本 worklog 的每一項 PASS 都對應 E-1 的執行與 E-2 的測試名稱。沒有執行 E1 Lite、技術檢查或 `experiments/` 的既有腳本；E1 Lite 的任何數字都是 **NOT RUN**（W-E1-RUN，required authority = acceptor，OC-1 §4.2）。本模組在真實資料上的行為 **NOT VERIFIED**（需要 RB-7 的授權，required authority = acceptor）。
- **凍結前沒有開啟保留行程的程式路徑**：模組不開啟任何檔案（AC(8) 的三個測試），只處理呼叫者已在記憶體中的列；它也不建立或寫出任何配速表（`build_pace_table` 只在記憶體中建表，`create_pace_table` 不被引用）。保留行程的列不會進入配速表：`loo_comparison` 經 `pace.loo_folds`／`build_pace_table` 拒絕非 `pace` 的行程（`test_loo_refuses_a_holdout_trip`）；`holdout_comparison` 拒絕含 `pace` 列的保留輸入與含非 `pace` 列的訓練集（AC(5)），不建表。
- **H1 的判定規則依 AP-10 寫定**：只用配速行程的留一趟、移動時間、C2＋C3、同一組行程；嚴格小於；少於 3 趟不下結論；保留行程被拒絕（AC(7) 的測試）。輸出帶 AP-10 的說明（開發數字、不是事前預測、保留行程的污染）。
- **技術檢查、預覽或 Spike 的結果沒有寫成 E1 Lite 的結果**：模組、測試與本 worklog 沒有引用 C2、試算或 Spike 的任何數字；`margin_coeff` 一律由呼叫者自凍結的表頭傳入，沒有預設值（`DESIGN.md` §6.1 的 0.20 試算值沒有出現在模組中）。
- **第 3.3 節第 4 項的宣稱（E-7）**：`grep -niE "p90|google|percentil|coverage|validated|驗證過"` 對兩個新檔：模組只有「not a percentile」「no coverage guarantee」兩種否定句（AP-12 要求的說明）；測試只有檢查用語的斷言。沒有宣稱個人配速比 Google Maps 或一般導航準；沒有把 50 m／100 m／50% 或任何門檻描述為已驗證（本模組不使用這些門檻）。`test_ap7_and_h1_wording_follow_the_term_rules` 檢查三段輸出的說明文字。
- **突變檢查**（session scratchpad 的 `mutate_e1_metrics.py`：每次替換模組中一段確切文字、跑 `tests/test_e1_metrics.py`、在 `finally` 寫回原始位元組；結束後模組的 SHA-256 仍是 `2a841477…8ec9`）：

| 突變 | 結果 |
| --- | --- |
| B0 用平均而不是中位數 | 抓到 |
| B1 不含短停留 | 抓到 |
| R 少了（1＋ρ） | 抓到 |
| ρ 的分母用騎乘時間 | 抓到 |
| M1 騎乘時間少了停等比例 | 抓到 |
| 實際騎乘時間不含短停留 | 抓到 |
| C2＋C3 組只含 C2 | 抓到（第一次漏網，補 `test_the_five_groups_of_ap6`、`test_the_c2_c3_group_adds_up_c2_and_c3`） |
| B0 的訓練集含被拿掉的那一趟 | 抓到 |
| 保留行程依衍生列的 `seg_category` 分類 | 抓到 |
| 被排除長度比例算成可計時長度比例 | 抓到 |
| `MIN_TRIPS` 改為 2 | 抓到 |
| MAPE 不取絕對值 | 抓到 |
| 平均帶符號誤差取絕對值 | 抓到 |
| 偏樂觀改成預測 > 實際 | 抓到 |
| MAE 用相對誤差 | 抓到 |
| H1 在 MAPE 相等時判為支持 | 抓到 |
| H1 用騎乘時間 | 抓到 |
| H1 用全部組 | 抓到 |
| H1 接受保留行程 | 抓到 |
| 保留輸入接受 `pace` 列 | 抓到 |
| 訓練集接受非 `pace` 列 | 抓到（第一次漏網：被行程集合的檢查遮蔽；補行程集合相同、只有一列角色不同的案例） |
| `category_scheme` 的樣式放寬 | 抓到 |
| 拿掉 `research-` 的檢查 | 抓到 |
| 不核對訓練集的行程集合 | 抓到 |
| 不核對 `ingest_version` | 抓到 |
| AP-7 改為嚴格小於 | 抓到（第一次漏網，補邊界案例 `test_ap7_actual_equal_to_the_margin_limit_counts_as_within`） |
| AP-7 一律標為 `by_construction` | 抓到 |
| AP-7 計入未比較的行程 | 抓到 |
| 熟悉度缺標籤時預設為 `familiar` | 抓到 |
| 被排除路段的彙總含未比較的行程 | 抓到 |
| 不記錄「沒有可計時路段」的原因 | 抓到 |
| 缺配速的類別被忽略（C3） | 抓到 |

### E-7 用語

見 E-6 最後一項。本 worklog 的用語：保守估計的計數寫作「描述性的計數」，不稱為 P90、百分位數或覆蓋率。

### 其他核對

- `git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。
- 實作 commit 只含 2 個新檔（`git diff --cached --name-only`）；commit message 依 `docs/conventions/git-commit-rules.md`，沒有 Claude 標記。
- 測試後 `git status --short` 為空；測試沒有寫出任何檔案。

## 7. Concerns

都不阻擋本 Ticket；列出供 Reviewer 與 Orchestrator 判斷是否需要 route。

| # | Concern | 建議的 owner／authority |
| --- | --- | --- |
| C-20-1 | AP-3 把「`curvature_deg_per_km` 不是 `null`」列為可計時的條件之一，同時寫「配速行程即 `pace.timed_rows`」；`pace.timed_rows` 對 `ok`、有類別而沒有曲率的列報錯（CL-B1-12），不是略過。本實作依後者（D-20-2），AC(4) 以 `ingest` 會產生的形狀（曲率與類別同為 `null`）驗證。真實的 `ingest` 輸出不會出現這種列，所以兩種讀法對真實資料的結果相同；若 DA 的意思是略過，需要修改 | Design Authority（只在 Reviewer 認為讀法有疑義時） |
| C-20-2 | 被排除路段的彙總放在哪一層（D-20-5），以及 AP-9 是否也適用於偏樂觀趟數、被排除路段的彙總與 AP-7 的計數（D-20-6）：SPEC-E1 沒有逐項寫明，本實作採較保守的讀法（只列趟數）。報告的呈現屬 E1-7 | Design Authority（只在 Reviewer 或 E1-7 認為需要其他讀法時） |
| C-20-3 | 保留行程另有五項 fail-closed 檢查（D-20-8），不在 AC(5) 的清單中；對合法輸入不觸發。E1-6／E1-7 呼叫時，訓練集必須是 `verify_freeze` 回傳的衍生列（CL-E1-4），保留列的 `ingest_version` 必須等於凍結值（IS-2 已要求） | Reviewer 知悉；E1-7 Executor |
| C-20-4 | 熟悉度標籤缺漏或為 `null` 時報錯（D-20-9）。E1-5 AC(1) 在沒有參考軌跡時回傳 `null`；正式資料中每一趟都有參考行程，不會發生，但 E1-7 的端到端合成測試若出現 `null`，需要決定如何呈現 | E1-5／E1-7 Executor；需要語義決定時 Design Authority |
| C-20-5 | 本 Ticket 沒有定義 `experiments/e1_lite/` 的匯入方式（沒有 `__init__.py`，測試以檔案路徑載入，D-20-12）。E1-5 要呼叫本模組的預測函式、E1-7 是 CLI，兩者需要自行決定載入方式（例如腳本同目錄匯入或加 `__init__.py`） | E1-5／E1-7 Executor（HOW） |

## 8. Audit status

Independent audit 尚未進行。依 Formal lane，本 Ticket 需要 R1（`primary_reviewer`），audit record 須依高風險 record §5 寫明對 H-3 的核對。本 worklog 中的突變檢查與 E-6 是 self-verification，不是 audit。

## 9. Remaining work

- 本 Ticket：等待 Orchestrator 派 R1；依 finding 作 targeted correction。
- 不屬本 Ticket：熟悉度與路線引擎路段的幾何（E1-5，#21）；報告格式與 I/O（E1-7）；以真實資料執行的全部步驟（SPEC-E1 第 5 節 G-4～G-13、W-E1-RUN，required authority = acceptor）。
