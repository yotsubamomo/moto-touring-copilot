# Worklog — Issue #20（SPEC-E1 E1-4）比較與指標（`experiments/e1_lite/metrics.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | GitHub Issue #20（SPEC-E1 E1-4），OC-1 第三個 Formal run `run-20261118-oc1-run3` |
| Lane | Formal（Spec＋Tickets＋Orchestrator） |
| 狀態 | **cycle 1 R1 BLOCKING（`audit/issue-20-c1-r1.md`，R1-20-01、R1-20-02）→ DA `decision-20261119-issue20-qda`（CL-E1-8）、escalated DA `decision-20261119-issue20-qda2-escalated`（CL-E1-9、CL-E1-10）→ Executor 的 targeted correction 完成，回報 `DONE_WITH_CONCERNS`（第 10 節）**：pytest `3237 passed`；等待 R2。以下為先前狀態：**Executor 工作完成，回報 `DONE_WITH_CONCERNS`**：AC(1)～AC(8) 都有測試證據（第 6 節），pytest `3200 passed`；concerns 不阻擋本 Ticket（第 7 節）。Independent audit 尚未進行。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure |
| Subject | **R1 修正的實作 commit `86cac157a609fd1310b4f266d97ee703854f63d6`（`86cac15`），correction 的 BASE `f33dcdb`**（第 10 節）。以下為先前內容：branch `oc1-run3-e1-rte`；BASE `4cc9a41`；實作 commit `9512c283ae9a17c8de7a97f4990a8bdde6aa76aa`（`9512c28`）。本 worklog 在另外的 record-only commit |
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
| D-20-2 | **可計時的路段（AP-3）**：配速行程直接用 `pace.timed_rows`；保留行程以「`trip_role` 改為 `pace` 的複本」呼叫同一個 `pace.timed_rows`，使條件與錯誤完全相同（輸入列不被修改）。因此 `quality = ok`、`seg_category` 有值而 `curvature_deg_per_km` 是 `null` 的列是**錯誤**（CL-B1-12），不是略過；`ingest` 產生的列中，曲率為 `null` 時類別也是 `null`，這些列不可計時、同時不進預測與實際 | AP-3「配速行程即 `pace.timed_rows`；保留行程用同一條件」；CL-B1-12 §3.3。CL-E1-8（`decision-20261119-issue20-qda.md` 第 1.3 節：資格列的值條件不符是 domain 外的錯誤）。見 C-20-1 |
| D-20-3 | **未比較的原因**（封閉集合）：`no_timed_segments`（該趟沒有可計時路段）、`no_training_segments`（其餘行程沒有可計時路段）、`category_without_pace:<類別,…>`（用到沒有配速的類別）。一趟未比較時，所有模型都不比較它（AP-6「同一組行程」） | AP-4、AP-6 |
| D-20-4 | **被排除的路段**：該趟中不是可計時路段的列數；**被排除長度的比例**＝（該趟全部列的 Σ `length_m` − 可計時列的 Σ `length_m`）÷ 該趟全部列的 Σ `length_m`。衍生路段表的列就是裁切後的記錄範圍，所以全部列的長度和是裁切後長度。任一列的 `length_m` 不是大於 0 的有限數時報錯 | AP-3；契約 1 `length_m` 大於 0 |
| D-20-5 | **被排除路段的彙總放在「層」**（資料集 × 熟悉度：`all`／`familiar`／`unfamiliar`），以該層中比較的行程計算（路段數合計、比例的中位數），不分組（被排除的列多半沒有曲率，不能分到 C1～C3） | AP-3「每一層另報告」；範圍 (c)「同一組行程上的……被排除路段的計數與比例中位數」。見 C-20-2 |
| D-20-6 | **AP-9 的適用**：任一格少於 3 趟時只有 `n_trips`，包括 MAE、MAPE、平均帶符號誤差、偏樂觀趟數、被排除路段的彙總，以及 AP-7 的 `n_within` | AP-9「只列趟數……也不下結論」；AC(6)「只有趟數、沒有誤差的鍵」。見 C-20-2 |
| D-20-7 | **AP-7** 以每一趟「全部」組的騎乘時間計算（實際 ≤ M1 騎乘預測 ×（1＋`margin_coeff`）），`margin_coeff` 由呼叫者自凍結的研究用配速表表頭傳入。配速行程的結果帶 `by_construction: true` 與說明文字「係數由同一批配速行程的留一趟殘差導出，這個計數不是獨立的檢查」；保留行程為描述性。說明文字不寫「最多兩趟」：`margin_basis = default`（計入折少於 8）時 0.20 不是由殘差導出，那句話不一定成立 | AP-7；DESIGN §6.1。**已由第 10.4 節依 CL-E1-9 更正（標記與說明依 `margin_basis`）** |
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
| (1) 每一折的 M1 配速、停等比例與 `category_scheme` 等於以同一折的行程與同一個 `min_segments` 呼叫 `pace.build_pace_table` 的結果；`min_segments` 是參數 | `test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold[1/10/30/34/36/38/40/200]`（每一折、三個類別的 `speed_kmh` 與 `stop_ratio` 完全相等，`category_scheme` 相等）；`loo_comparison` 以 `min_segments` 為必要的 keyword 參數，輸出帶回這個值 。**cycle 1 R1：FAIL（R1-20-01）；修正後的證據見第 10.5 節** | PASS（修正後） |
| (2) 計入的折與 `pace.loo_folds` 相同；每個計入折的 M1 騎乘殘差（實際 ÷ 預測 − 1，全部可計時路段）等於 `loo_folds` 的 `r`（容許 1e-9） | `test_ac2_counted_folds_and_ride_residuals_equal_loo_folds[…]`（8 個 `min_segments`；同時核對門檻）；`test_ac2_the_parameters_cover_counted_and_not_counted_folds`（證明參數涵蓋全部計入、部分計入與全部不計入）；`test_ac2_not_counted_folds_carry_the_reason` | PASS |
| (3) B0、B1、R、MAE、MAPE、平均帶符號誤差在一組手算的合成案例上相等；B0 不受 `min_segments` 影響 | `test_ac3_b0_b1_r_on_a_hand_computed_case`（v0＝15 m/s、v1＝5000/350 m/s、ρ＝1/6；B0＝200 s、B1＝210 s、R＝233.33 s；C1 組的三個值；M1 的兩種時間；門檻 `curv-tercile-100-300`）；`test_ac3_mae_mape_and_mean_signed_error_on_a_hand_computed_case`（M1：MAE 10 s、MAPE 6.667 %、平均帶符號 0 %、偏樂觀 1；B0：MAE 46.667 s、MAPE 18.333 %、平均帶符號 1.667 %、偏樂觀 1）；`test_ac3_b0_does_not_depend_on_min_segments`（手算案例 `min_segments` 1 與 2 的 v0 相同；合成資料 1 與 30 每一趟的 baselines 相同、組成相同的組 B0 相同）；`test_ac3_metrics_are_computed_on_the_loo_output_too`；另 `test_ac5_holdout_baselines_come_from_the_pace_trips`（保留行程的手算 B0、B1、R） | PASS |
| (4) `suspect`、`invalid` 與 `curvature_deg_per_km` 為 `null` 的列同時不進預測與實際；只有這些列的行程記為未比較 | **domain 內**（CL-E1-8 第 5 項 (a)；`decision-20261119-issue20-qda.md`）：`test_ac4_untimed_rows_leave_prediction_and_actual_alike_loo`（每趟加入三種列，帶有自己的時間；所有組的預測與實際、配速、baselines 不變；被排除的路段數與長度比例正確）；`test_ac4_a_trip_with_only_untimed_rows_is_not_compared_loo`（原因 `no_timed_segments`，比例 1.0，也不進其他折的訓練集）；`test_ac4_untimed_rows_leave_prediction_and_actual_alike_holdout`；`test_ac4_a_holdout_trip_with_only_untimed_rows_is_not_compared`。**domain 外**（CL-E1-8 第 3、5 項 (b)）：`test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace`（D-20-2；cycle 1 修正加入整份輸入通過 `validate_derived_segments` 的斷言，R-20-2，第 10.5 節） | PASS |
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
| C-20-1 | AP-3 把「`curvature_deg_per_km` 不是 `null`」列為可計時的條件之一，同時寫「配速行程即 `pace.timed_rows`」；`pace.timed_rows` 對 `ok`、有類別而沒有曲率的列報錯（CL-B1-12），不是略過。本實作依後者（D-20-2），AC(4) 以 `ingest` 會產生的形狀（曲率與類別同為 `null`）驗證。真實的 `ingest` 輸出不會出現這種列，所以兩種讀法對真實資料的結果相同；若 DA 的意思是略過，需要修改 | **已裁決（CL-E1-8，`decision-20261119-issue20-qda.md`）**：拒絕是正確行為，#20 行為不改 |
| C-20-2 | 被排除路段的彙總放在哪一層（D-20-5），以及 AP-9 是否也適用於偏樂觀趟數、被排除路段的彙總與 AP-7 的計數（D-20-6）：SPEC-E1 沒有逐項寫明，本實作採較保守的讀法（只列趟數）。報告的呈現屬 E1-7 | Design Authority（只在 Reviewer 或 E1-7 認為需要其他讀法時） |
| C-20-3 | 保留行程另有五項 fail-closed 檢查（D-20-8），不在 AC(5) 的清單中；對合法輸入不觸發。E1-6／E1-7 呼叫時，訓練集必須是 `verify_freeze` 回傳的衍生列（CL-E1-4），保留列的 `ingest_version` 必須等於凍結值（IS-2 已要求） | Reviewer 知悉；E1-7 Executor |
| C-20-4 | 熟悉度標籤缺漏或為 `null` 時報錯（D-20-9）。E1-5 AC(1) 在沒有參考軌跡時回傳 `null`；正式資料中每一趟都有參考行程，不會發生，但 E1-7 的端到端合成測試若出現 `null`，需要決定如何呈現 | E1-5／E1-7 Executor；需要語義決定時 Design Authority |
| C-20-5 | 本 Ticket 沒有定義 `experiments/e1_lite/` 的匯入方式（沒有 `__init__.py`，測試以檔案路徑載入，D-20-12）。E1-5 要呼叫本模組的預測函式、E1-7 是 CLI，兩者需要自行決定載入方式（例如腳本同目錄匯入或加 `__init__.py`） | E1-5／E1-7 Executor（HOW） |

## 8. Audit status

Independent audit 尚未進行。依 Formal lane，本 Ticket 需要 R1（`primary_reviewer`），audit record 須依高風險 record §5 寫明對 H-3 的核對。本 worklog 中的突變檢查與 E-6 是 self-verification，不是 audit。

## 9. Remaining work

- 本 Ticket：等待 Orchestrator 派 R1；依 finding 作 targeted correction。
- 不屬本 Ticket：熟悉度與路線引擎路段的幾何（E1-5，#21）；報告格式與 I/O（E1-7）；以真實資料執行的全部步驟（SPEC-E1 第 5 節 G-4～G-13、W-E1-RUN，required authority = acceptor）。

## 10. Cycle 1 R1 後的 targeted correction（2026-11-19）

### 10.1 輸入、契約引用與授權

- 派工：Orchestrator（run `run-20261118-oc1-run3`）依治理 §4.2 以同一 Executor 續派（SendMessage），cycle 1、R1 後的 correction；BASE `f33dcdb`（branch `oc1-run3-e1-rte`）。
- R1 record `docs/governance/records/audit/issue-20-c1-r1.md`（Codex，Verdict BLOCKING）全文：R1-20-01、R1-20-02；Q-DA-20-1、Q-DA-20-2 的 routing signals。
- `docs/governance/records/decisions/decision-20261119-issue20-qda.md` 全文：CL-E1-8；R-20-1～R-20-3。
- `docs/governance/records/decisions/decision-20261119-issue20-qda2-escalated.md` 全文：CL-E1-9、CL-E1-10；R-20-4～R-20-9。
- `derivation-spec-e1.md` 第 13 節新增的 CL-E1-8～CL-E1-10。
- 可修改的檔案：`experiments/e1_lite/metrics.py`、`tests/test_e1_metrics.py`、本 worklog（兩份 decision record 第 1.4 節、第 4 節）。沒有修改 `pace`、`contracts`、`ANALYSIS_PLAN.md`、`tests/test_e1_analysis_plan.py`、其他既有測試或任何 decision／audit／run record。
- 沒有需要 DA 的新疑義：兩份 record 寫定了全部語義，參考文字（R-20-7）逐字採用。

### 10.2 Binding

- 同一 agentId `ae38be2b6270cb6aa`（`gov-executor`，`description`「Executor: implement Issue #20 E1-4」）。Executor 自行觀測（`86cac15` 之後、寫本節之前，同第 2 節的掃描方式）：(`claude-opus-5-5`, `high`) 113 則，集合只有一個元素。**這是自我觀測**；Orchestrator 採用本 return 前須自行核對全部 assistant 訊息。
- 沒有使用 bounded assignments，沒有派工任何 subagent。

### 10.3 各項的修改（實作 commit `86cac15`）

| 項目 | 修改 | 測試 |
| --- | --- | --- |
| **R1-20-01** | `loo_comparison`：其餘行程有可計時路段時，一律以 `pace.build_pace_table` 建立該折的表，保留 `category_scheme`、各類別的 `speed_kmh` 與 `stop_ratio`（以及 baselines），包括留出行程沒有可計時路段的折；留出行程仍是未比較、原因 `no_timed_segments`。其餘行程沒有可計時路段時不建表（`no_training_segments`，不憑空建立配速）。計入折的判定、殘差、與 `loo_folds` 的一致性檢查、summary 都不變 | `test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold[*-one_trip_untimed]`（8 個 `min_segments`，逐折比較完整 M1）；`test_ac2_counted_folds_and_ride_residuals_equal_loo_folds[*-one_trip_untimed]`（8）；`test_r1_20_01_the_fold_of_a_trip_without_timed_segments_keeps_its_m1`（R1 的 P2：T105 換成 suspect、invalid、`ingest` 形狀的列，`min_segments = 10`；配速與門檻等於 `build_pace_table`，`loo_folds` 的 counted 為 False）；`test_r1_20_01_the_fold_metadata_does_not_change_counted_folds_or_the_summary`；`test_a_fold_without_training_segments_has_no_m1` |
| **R-20-1** | 行為不變：兩種資料集都經 `pace.timed_rows` 取列，domain 外的形狀以 `ValueError` 拒絕；沒有預先過濾、沒有攔截後改為未比較。R1-20-01 的修正在建表之前就會經 `loo_folds`／`timed_rows` 報錯，所以不改變這一點 | `test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace`（另加一例：該形狀放在沒有其他可計時路段的 T105，仍被拒絕） |
| **R-20-2** | 同一測試對配速、保留兩份含該形狀的輸入各斷言 `validate_derived_segments(<整份輸入>) == []`（保留另斷言配速列＋保留列合併也是 `[]`），保留 `pytest.raises(ValueError, match="curvature")` | 同上 |
| **R-20-3** | worklog：E-2 的 AC(4) 一列分成 domain 內與 domain 外並引用 CL-E1-8 與 decision record；D-20-2 的依據欄加入 CL-E1-8；C-20-1 標為已裁決（CL-E1-8） | — |
| **R1-20-02**、**R-20-4** | `conservative_count(comparison, *, margin_coeff, margin_basis)`：兩個 keyword-only 參數，都沒有預設值，取自同一份研究用配速表表頭。`margin_basis` 不是字串 `loo_rule` 或 `default`（`None`、空字串、大小寫不同、前後空白、其他字串、非字串）時 `ValueError`；不由係數、趟數或資料集推斷。`margin_coeff` 的既有檢查不變 | `test_r20_8e_a_bad_margin_basis_is_refused[…]`（9，配速與保留兩種資料集）；`test_r20_8e_margin_basis_and_margin_coeff_have_no_default`（缺任一參數時 `TypeError`）；`test_ap7_refuses_a_bad_margin[…]`（6，不變） |
| **R-20-5** | 輸出一律帶 `margin_basis`；`by_construction` 為真若且唯若 `pace_loo` 且 `loo_rule`。計數式、只算 compared、「全部」組、AP-9 不變；沒有容許誤差；不成立超過 2 趟不是錯誤 | `test_r20_8a_*`、`test_r20_8b_*`、`test_r20_8c_*`、`test_r20_8f_*`、`test_r20_8g_*`、`test_ap7_actual_equal_to_the_margin_limit_counts_as_within`、`test_ap7_fewer_than_three_trips_has_only_the_count`、`test_ap7_uses_only_compared_trips` |
| **R-20-6** | `pace_loo` 時，以 compared 行程的騎乘殘差（實際 ÷ M1 騎乘預測 − 1，「全部」組）呼叫 `pace.margin_from_residuals`，比對它回傳的 `margin_basis`；不一致時 `ValueError`，沒有部分結果，不改標。門檻因此與 `pace` 相同，E1-4 沒有自己的常數。保留行程不做這項核對。docstring 寫明前提 B（`pace_loo` 的 comparison 必須是該研究用配速表自己的留一趟，純函式無法完全核對） | `test_r20_8d_margin_basis_must_match_the_compared_pace_trips`（`loo_rule`＋7 趟拒絕、＋8 趟接受；`default`＋8 趟拒絕、＋7 趟與 0 趟接受；`margin_from_residuals` 在 7、8 個殘差時的 basis；保留 3 趟配 `loo_rule`、9 趟配 `default` 都接受） |
| **R-20-7** | 三段說明：`AP7_NOTE_PACE_LOO_RULE`、`AP7_NOTE_PACE_DEFAULT` 逐字採用 escalated DA record R-20-7 的參考文字（見 10.4）；`AP7_NOTE_HOLDOUT` 不變。原 `AP7_NOTE_PACE` 移除。說明不含係數的數值、檔名、路徑或日期 | `test_r20_8h_the_two_pace_notes_differ_and_bound_nothing`；`test_ap7_and_h1_wording_follow_the_term_rules`（涵蓋三段 AP-7 說明與 H1） |
| **R-20-8** | (a)～(h) 新增測試；(i) 既有測試改用新介面（10.6）；(j) 突變（10.8） | 見上列與 10.5 |
| **R-20-9** | 模組說明的 AP-7 一項改為依 `margin_basis` 區分並寫明前提 B；`conservative_count` 的 docstring 改寫；模組說明的 AP-3 一項加入 CL-E1-8（資格列沒有曲率是錯誤）；`loo_comparison` 的 docstring 寫明 R1-20-01 的行為。worklog：D-20-7 的更正（10.4）、E-2（10.5）、E-6（10.7） | — |

### 10.4 D-20-7 的更正（CL-E1-9；既有文字保留）

D-20-7 寫「配速行程的結果帶 `by_construction: true`」，以及一段只依資料集決定的說明文字；這兩點在 `margin_basis = default` 時不正確（R1-20-02；escalated DA record 第 3.3 節）。自 `86cac15` 起：

- 標記與說明依研究用配速表表頭的 `margin_basis` 區分（CL-E1-9 第 3.4 節的表；escalated DA record 第 4 節）。`by_construction` 只在「配速行程 × `loo_rule`」為真；配速行程 × `default` 與保留行程都沒有。
- 「最多兩趟」不是對計數的保證：`loo_rule` 的說明只把它寫成規則的選取條件，並寫明殘差落在係數上的行程可以落在任一邊；`default` 的說明寫明係數是預設值、不是由資料得出、沒有趟數上限。
- 最後的簽名（供 #23 使用）：`conservative_count(comparison: dict, *, margin_coeff: float, margin_basis: str) -> dict`。輸出的鍵：`dataset`、`margin_coeff`、`margin_basis`、`n_trips`、`by_construction`、`note`，以及 `n_trips` ≥ 3 時的 `n_within`。
- 最後的說明文字：
  - 配速行程 × `loo_rule`（`AP7_NOTE_PACE_LOO_RULE`）：

    > The research pace table's margin_basis is loo_rule: its margin coefficient was computed by the margin rule from the leave-one-trip-out ride-time residuals of these same pace trips, so this count follows from how the coefficient was built (AP-7, CL-E1-9) and is not an independent check. The rule takes the smallest multiple of 0.05, at least 0.05, for which all but at most two of those trips are within; a trip whose residual sits on the coefficient, within the rule's rounding guard or floating-point error, can fall on either side, so the count is not guaranteed to leave at most two trips outside. Descriptive only; not a percentile, no coverage guarantee.
  - 配速行程 × `default`（`AP7_NOTE_PACE_DEFAULT`）：

    > The research pace table's margin_basis is default: fewer than eight leave-one-trip-out folds were counted, so the margin coefficient is the preset default value and was not computed from these trips' residuals or from any data. This count does not follow from how the coefficient was built, and nothing bounds the number of trips outside (AP-7, CL-E1-9). It is not an independent check either: the pace trips' numbers are development numbers. Descriptive only; not a percentile, no coverage guarantee.
  - 保留行程（`AP7_NOTE_HOLDOUT`，不變）：

    > Descriptive only (AP-7); not a percentile, no coverage guarantee.

### 10.5 E-2 的更正與追加

| AC／要求 | 測試 | 結果 |
| --- | --- | --- |
| AC(1)（每一折，含留出行程沒有可計時路段的折） | `test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold[<min_segments>-all_trips_timed／one_trip_untimed]`（16）：每一折的 `category_scheme` 與三個類別的 `speed_kmh`、`stop_ratio` 完全等於同一折、同一個 `min_segments` 的 `build_pace_table`；`test_r1_20_01_the_fold_of_a_trip_without_timed_segments_keeps_its_m1`；`test_a_fold_without_training_segments_has_no_m1`（無法建表的折不憑空建立） | PASS |
| AC(2)（不變） | `test_ac2_counted_folds_and_ride_residuals_equal_loo_folds[…]`（16，含 `one_trip_untimed`）；`test_r1_20_01_the_fold_metadata_does_not_change_counted_folds_or_the_summary` | PASS |
| AC(4) domain 內（CL-E1-8 第 5 項 (a)） | `test_ac4_untimed_rows_leave_prediction_and_actual_alike_loo`、`test_ac4_a_trip_with_only_untimed_rows_is_not_compared_loo`、`test_ac4_untimed_rows_leave_prediction_and_actual_alike_holdout`、`test_ac4_a_holdout_trip_with_only_untimed_rows_is_not_compared`（不變） | PASS |
| AC(4) domain 外（CL-E1-8 第 3 項、第 5 項 (b)；R-20-2） | `test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace`：配速、保留各一例，整份輸入 `validate_derived_segments(...) == []`，呼叫以 `ValueError`（`curvature`）失敗；另一例在沒有其他可計時路段的行程上 | PASS |
| AP-7 (d)，CL-E1-9 | R-20-8 (a) `test_r20_8a_default_basis_on_a_built_research_table`（R1 的 P6：16 趟、`min_segments = 30`，5 折計入；表頭 `(0.2, "default")`，契約 1、3 都通過；`by_construction` False、`default` 的說明、`n_within` 等於另行計算的值；不成立超過 2 趟，呼叫照常完成）；(b) `test_r20_8b_loo_rule_basis_on_a_built_research_table`（10 趟 × 40 段、`min_segments = 30`；表頭 `loo_rule`；`by_construction` True、`loo_rule` 的說明、`n_within` 等於另行計算的值；以 E1-4 的殘差呼叫 `margin_from_residuals` 得到表頭的 `(margin_coeff, margin_basis)`）；(c) `test_r20_8c_loo_rule_boundary_can_leave_three_trips_outside`（八趟手寫 comparison，`(0.1, "loo_rule")`，3 趟不成立，沒有例外）；(d) `test_r20_8d_margin_basis_must_match_the_compared_pace_trips`；(e) `test_r20_8e_a_bad_margin_basis_is_refused[…]`（9）、`test_r20_8e_margin_basis_and_margin_coeff_have_no_default`；(f) `test_r20_8f_the_basis_is_not_inferred_from_the_coefficient`；(g) `test_r20_8g_holdout_counts_are_descriptive_under_both_bases[loo_rule/default]`；(h) `test_r20_8h_the_two_pace_notes_differ_and_bound_nothing`、`test_ap7_and_h1_wording_follow_the_term_rules`；(i) 10.6 的既有測試 | PASS |

這些測試全部是合成資料；其中的趟數（例如 (a) 的 5 趟中 0 趟成立、(c) 的 3 趟不成立）只證明程式的行為，不是 E1 Lite 的結果。

### 10.6 修改的既有測試（E-5；R-20-8 (i)）

都在本 Ticket 自己的 `tests/test_e1_metrics.py`；SPEC-B1、SPEC-R1 與其他既有測試沒有修改。

| 測試 | 修改 | 理由 |
| --- | --- | --- |
| `test_ac1_fold_pace_equals_build_pace_table_of_the_same_fold`、`test_ac2_counted_folds_and_ride_residuals_equal_loo_folds` | 另加 `dataset` 參數（`all_trips_timed`、`one_trip_untimed`）；斷言不變 | R1-20-01：AC(1) 的「每一折」要涵蓋留出行程沒有可計時路段的折 |
| `test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace` | 加入 `validate_derived_segments == []` 的斷言與一個新例；`pytest.raises` 不變 | R-20-2、R-20-1 |
| `test_ap7_counts_trips_within_the_margin_on_pace_trips_with_the_by_construction_mark` | 改為 8 趟（原 3 趟加 5 趟 100／100）配 `loo_rule`：`n_within` 7、`by_construction` True、輸出帶 `margin_basis`；原 3 趟改配 `default`：`n_within` 2、`by_construction` False | R-20-6：3 趟 compared 的配速行程只能是 `default`；要保留「有標記」的斷言，須以 ≥ 8 趟配 `loo_rule`。計數的嚴格程度不變 |
| `test_ap7_actual_equal_to_the_margin_limit_counts_as_within`、`test_ap7_fewer_than_three_trips_has_only_the_count`、`test_ap7_refuses_a_bad_margin`、`test_ap7_uses_only_compared_trips` | 加入 `margin_basis="default"`（compared 少於 8 的配速行程） | 新介面；與 R-20-6 一致的輸入。「≤」的邊界、少於 3 趟只有趟數、不合格的 `margin_coeff`、只算 compared 的斷言不變 |
| `test_ap7_on_holdout_trips_is_descriptive` | 加入 `margin_basis="loo_rule"` | 新介面；保留行程兩種 basis 都只作描述（另見 (g)） |
| `test_ap7_and_h1_wording_follow_the_term_rules` | 檢查的說明改為 `AP7_NOTE_PACE_LOO_RULE`、`AP7_NOTE_PACE_DEFAULT`、`AP7_NOTE_HOLDOUT`、`H1_NOTE` | 原 `AP7_NOTE_PACE` 移除（R-20-7） |
| `test_summary_has_no_trip_id`、`test_ac8_functions_run_without_opening_any_file` | `conservative_count` 以同一份合成研究表表頭的 `margin_coeff` 與 `margin_basis` 呼叫 | 新介面；輸入一致（前者 `min_segments = 36`，表頭是 `default`；後者 `min_segments = 10`，表頭是 `loo_rule`）。斷言不變 |

### 10.7 E-6（H-3）的追加

這是 Executor 的 self-verification，不是 independent audit。

- **來源陳述與分支的對應**：`loo_rule` 的「由同一批留一趟殘差依規則算出」有 R-20-8 (b) 的證據（同一批殘差呼叫 `margin_from_residuals` 得到表頭的值）；`default` 的「預設值、不是由資料得出」有 R-20-8 (a) 的證據（實際建表的表頭是 `default`，輸出沒有標記、用 `default` 的說明）。兩段說明都沒有把「最多兩趟」寫成保證（(h)）；(c) 證明 `loo_rule` 分支不成立 3 趟時函式照實回傳。
- **沒有改變的事**：`pace` 的餘裕算法、門檻 8、捨入保護；計數式；AP-9；用語規則。沒有加入任何容許誤差。
- **R1-20-01** 只增加折的記錄內容；compared 的集合、殘差、summary、H1 不變（`test_r1_20_01_the_fold_metadata_does_not_change_counted_folds_or_the_summary`）。
- **用語（E-7）**：`grep -niE "p90|google|validated"` 對 `metrics.py`：沒有輸出。新說明中「percentile」「coverage」只出現在否定句。本節與 10.4 的說明文字不把合成資料的趟數寫成 E1 Lite 的結果。
- E1 Lite 的任何數字仍是 **NOT RUN**；真實資料落在哪一個分支 **NOT VERIFIED**（RB-7，required authority = acceptor）。

### 10.8 突變核對（R-20-8 (j)）

session scratchpad 的 `mutate_e1_metrics_c2.py`（cycle 1 腳本的擴充；方式同 E-6：替換確切文字、跑 `tests/test_e1_metrics.py`、`finally` 寫回）。**44 種突變全部被抓到**；結束後 `metrics.py` 的 SHA-256 仍是 `358d29f5cdbf8e230113ee1896ca9f2000f359e6cab757ebf2246903ae227bed`。cycle 1 的 32 種中，AP-7 的兩種改寫成新介面的版本；新增的突變：

| 突變 | 結果 |
| --- | --- |
| 配速行程一律有標記 | 抓到 |
| 不看 `margin_basis`、一律用 `loo_rule` 的說明 | 抓到 |
| 兩段配速說明對調 | 抓到 |
| 拿掉 R-20-6 的核對 | 抓到 |
| 門檻改成 7 | 抓到 |
| 門檻改成 9 | 抓到 |
| 由係數等於 0.2 推斷 `default`（說明） | 抓到 |
| 由係數等於 0.2 推斷 `default`（標記） | 抓到 |
| 接受未知的 `margin_basis` | 抓到 |
| `margin_basis` 不分大小寫、去空白後接受 | 抓到 |
| 輸出缺 `margin_basis` | 抓到 |
| 保留行程用配速的說明 | 抓到 |
| R1-20-01 回復（留出行程沒有可計時路段時不建表） | 抓到 |
| AP-7 計入未比較的行程（改寫） | 抓到 |

第一次執行時「輸出缺 `margin_basis`」的替換文字與原始碼不符而被跳過，修正替換文字後重跑，44 種全部抓到。

### 10.9 Artifacts

| 檔案 | 變更（`f33dcdb` → `86cac15`） | 已提交內容的 SHA-256（`git show 86cac15:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| `experiments/e1_lite/metrics.py` | 修改 | `358d29f5cdbf8e230113ee1896ca9f2000f359e6cab757ebf2246903ae227bed` |
| `tests/test_e1_metrics.py` | 修改（124 個案例） | `a020e3ccc76e9dc4967e23d1fe5433121d71e0b3f48d21f88aa5da8824589e01` |

`git ls-files --eol`：兩檔都是 `i/lf w/lf`。實作 commit 只含這 2 個檔案（`git diff --cached --name-only`）；本節在另外的 record-only commit。

### 10.10 Verification（E-1，subject `86cac15`）

`.venv/Scripts/python.exe -m pytest -q`，exit 0，完整輸出（commit 之後執行）：

```text
........................................................................ [  2%]
........................................................................ [  4%]
........................................................................ [  6%]
........................................................................ [  8%]
........................................................................ [ 11%]
........................................................................ [ 13%]
........................................................................ [ 15%]
........................................................................ [ 17%]
........................................................................ [ 20%]
........................................................................ [ 22%]
........................................................................ [ 24%]
........................................................................ [ 26%]
........................................................................ [ 28%]
........................................................................ [ 31%]
........................................................................ [ 33%]
........................................................................ [ 35%]
........................................................................ [ 37%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 44%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 51%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 57%]
........................................................................ [ 60%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 71%]
........................................................................ [ 73%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 80%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 86%]
........................................................................ [ 88%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 95%]
........................................................................ [ 97%]
.....................................................................    [100%]
3237 passed in 82.04s (0:01:22)
```

`3200`（BASE `f33dcdb`，與 `9512c28` 的程式相同）＋ `37`（新增的案例：AC(1)／AC(2) 的 `one_trip_untimed` 參數 16、R1-20-01 的 3、R-20-8 (a)～(h) 的 18）＝ `3237`；`tests/test_e1_metrics.py` 單獨收集 124 個。`grep -rnE "xfail|pytest\.mark\.skip" tests/`：0 筆。`git ls-files | grep -E '(^data/|\.gpx$|\.env$|\.fit$)'`：沒有輸出（exit 1）。測試後 `git status --short` 為空。

### 10.11 Concerns 與剩餘工作

- C-20-1：已裁決（CL-E1-8）。C-20-2～C-20-5 不變（R1 判定 C-20-2、C-20-3、C-20-5 在契約內；C-20-4 由 #21／#23 承接）。
- **C-20-6（新）**：`conservative_count` 對 `pace_loo` 的一致性核對（R-20-6）以 `pace.margin_from_residuals` 判定 basis，因此 compared 的配速行程騎乘殘差必須是有限數；以 `loo_comparison` 產生的 comparison 一定如此（`timed_rows` 保證 `moving_time_s` > 0）。手寫的 comparison 若含 `m1_ride_s` 為 0 的值會在除法時報錯，不是靜默通過。只供 Reviewer 知悉。Owner：無需處置（Reviewer 知悉）。
- **前提 B**（R-20-6 末項、R-23-9）：`pace_loo` 的 comparison 必須是該研究用配速表自己的留一趟；E1-4 只核對 compared 趟數與 basis 一致。Owner：#23 Executor。
- 剩餘：等待 R2（Orchestrator 派工）；R2 依 CL-E1-8、CL-E1-9 判定。

## 11. Closure 紀錄（P8，2026-11-19）

本節只記錄 audit 歷程與最終狀態；既有各節不改。Ticket closure 由 Orchestrator 依 orch-default §7 判定，本 worklog 不宣告 closure。

### 11.1 Audit 歷程與最終結果

| 階段 | Record | 結果 |
| --- | --- | --- |
| cycle 1 R1（Codex，subject `36adce4`） | `docs/governance/records/audit/issue-20-c1-r1.md` | **BLOCKING**：R1-20-01（AC(1) 留出行程沒有可計時路段的折缺 M1）、R1-20-02（`default` 餘裕被描述成由留一趟殘差導出，H-3）；routing signals Q-DA-20-1、Q-DA-20-2 |
| DA（Q-DA-20-1） | `docs/governance/records/decisions/decision-20261119-issue20-qda.md` | **CL-E1-8**：可計時路段的輸入 domain；行為不改，R-20-1～R-20-3。Q-DA-20-2 依 E-DA/D2 escalate |
| Escalated DA（Q-DA-20-2） | `docs/governance/records/decisions/decision-20261119-issue20-qda2-escalated.md` | **CL-E1-9**（AP-7 的標記與說明依 `margin_basis`）、**CL-E1-10**（`E1-AP-v1` 不改版）；R-20-4～R-20-9 |
| Targeted correction | 本 worklog 第 10 節 | 實作 commit `86cac15`，pytest `3237 passed`，44 種突變全部抓到 |
| cycle 1 R2 closure review（Codex，subject `9e1ec85`） | `docs/governance/records/audit/issue-20-c1-r2.md`（run record 第 6 節事件 27） | **PASS**：R1-20-01、R1-20-02 **RESOLVED**；沒有新的 blocking 或 non-blocking finding；C-20-6 不需修正 |

- 最終的實作 commits：`9512c283ae9a17c8de7a97f4990a8bdde6aa76aa`（`9512c28`，cycle 1 實作）、`86cac157a609fd1310b4f266d97ee703854f63d6`（`86cac15`，R1 後的 correction）。
- 最終 audit subject：`9e1ec85584ab7775710728de6b20aa25743a9c59`（`9e1ec85`）。

### 11.2 Concerns 的最終狀態

| # | 最終狀態 |
| --- | --- |
| C-20-1 | **已裁決（CL-E1-8）**：domain 外的形狀以錯誤拒絕是正確行為，#20 行為不改 |
| C-20-2 | R1 判定**在契約內**（被排除路段的彙總層級與 AP-9 的適用範圍） |
| C-20-3 | R1 判定**在契約內**（保留行程的五項 fail-closed 檢查） |
| C-20-4 | 交 **#21／#23**（熟悉度標籤為 `null` 時的呈現） |
| C-20-5 | R1 判定**在契約內**（HOW；匯入方式由 #21／#23 決定） |
| C-20-6 | R2 判定**不構成 finding、不需要修正**（手寫 comparison 的 `m1_ride_s = 0` 會拋出例外，不會靜默算入結果） |
| 前提 B | 交 **#23（R-23-9）**：`pace_loo` 的 comparison 必須是該研究用配速表自己的留一趟 |

### 11.3 留下的 tracked items

| ID | 內容 | Owner／required authority |
| --- | --- | --- |
| NV-R2-2 | 真實資料落在哪一個 margin 分支、真實 16／4 趟的來源與角色、研究用配速表與凍結雜湊、保留行程隔離的事實與正式成效：**NOT VERIFIED**；E1 Lite **NOT RUN** | **acceptor**（RB-7、OC-1 §4.2；W-E1-FREEZE／W-E1-RUN） |
| NV-R2-3 | Executor 的 44 種突變的原始腳本與輸出在 session scratchpad（`mutate_e1_metrics_c2.py`），不在 repository；R2 以 11 種突變獨立核對了 R-20-8 (j) 要求的最低類型 | 原 evidence owner＝Executor；需要引用完整 44 種時由 **Orchestrator** 取得 |
| NV-R2-5 | 前提 B 的正式接線、#23 的 JSON／Markdown 報告（R-23-8～R-23-11）與跨 Ticket 的 invariants 不是本 Ticket 的產物 | **#23 Executor**；之後 **SPEC-E1 SIA Reviewer／Design Authority** |

以合成資料得到的任何數字都不是 E1 Lite 的結果。
