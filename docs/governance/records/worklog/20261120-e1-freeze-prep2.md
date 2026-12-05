# Worklog — W-PREP-2：R0 接受 `trip_role` 為 `null` 或缺少、新增 M5 與無代號診斷

| 欄位 | 內容 |
| --- | --- |
| Work item | W-PREP-2（`decision-20261120-e1-freeze-r0-shape.md` 第 3 節） |
| Lane | Lightweight，新的 work item（同一 record 第 3 節；Bindings 第 4 節「已結案工作之後的單點修正」）。W-PREP（`de3c42a`）維持結案，不重開 |
| 高風險類別 | H-2、H-3（record 第 3 節）→ **independent audit 必要，一次**（`primary_reviewer` R1；審查範圍限於本 work item 的 diff 與 record 第 1～3 節） |
| 狀態 | **實作、測試與 self-verification 完成，回報 `DONE_WITH_CONCERNS`**（第 11 節，都不阻擋）。**Independent audit 尚未進行**（第 10 節）。工具**沒有**在任何真實資料上執行；R0、G-REG、AQ-1、真實凍結都 **NOT RUN**；E1 Lite **NOT RUN**；W-FREEZE 仍 BLOCKED 於 S1 |
| Subject | branch `e1-freeze-20261120`；起點 HEAD `997799d`（DA record）；變更 commit `89b23d0d178112fd5a9aea126d078192a69e3fd8`（`89b23d0`）。本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-20 |

## 1. Contract reference

- **契約**：Design Authority record `docs/governance/records/decisions/decision-20261120-e1-freeze-r0-shape.md`（v1；commit `997799d`；SHA-256 `10b45032c5ca3fe618ca6085b3b89d01cfaae2c5688ac42accdfc46de62e55d0`，開始時以 `sha256sum` 核對相符）。實作的段落：第 1 節 CL-R0-1（更正的形狀規則、M2 的讀法、M5）與 CL-R0-2（`align-roles`）、第 2 節 CL-R0-3（診斷行）、第 3 節 W-PREP-2 的契約（AC(1)～(9)、排除、證據、高風險類別）、第 7 節（對 freeze preparation record 的讀法）。
- **上層依據**（record 第 3 節 Contract reference）：acceptor 2026-11-20 的指示第 5 項（`decision-20261120-e1-freeze-preparation.md` 第 0 節）＋record 第 1～2 節。
- **背景**：W-FREEZE 在 S1 以 `refused (trip_manifest_shape)` 停止（未追蹤的 `docs/governance/records/worklog/20261120-e1-freeze.md`，本 Executor 只讀，沒有修改或 stage）。
- **共通證據規則**：SPEC-E1 第 6.0 節 E-1～E-7。
- **派工**：主 session（coordinator）以 `gov-executor` 派工，作為 W-PREP 同一個 Executor context 的續接（agentId 見第 2 節）。

### 1.1 範圍與排除

- **範圍**：修改 `experiments/e1_prep/prefreeze_checks.py`、`tests/test_e1_prefreeze_checks.py`；本 worklog。
- **排除**（record 第 3 節與派工內容）：修改 `ingest`、`freeze.py`、`holdout_eval.py`、`run_e1.py` 或任何 FM-6 檔；`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md`、其他既有測試；改變 D1～D3、M1、M3、M4 的定義或 `align-roles` 的拒絕集合；以真實資料執行；網路；push、PR、merge。`greg`／`scope` 讀對照表的規則（沿用 `freeze.py` 的 `_trip_roles`，要求字串角色）不變：record 只把更正的形狀規則套用於 `roles` 與 `align-roles`，而 S3、S4 使用的是 M5 OK 的對齊檔。

## 2. Executing role and binding reference

- 角色：`executor`，`gov-executor` subagent。有效 mapping：`claude-opus-5-5`／`high`（Bindings O-1）。沒有 escalation、沒有替代。
- Binding 證據：`~/.claude/projects/D--nchu-2026-AIoT-git-repository-moto-touring-copilot/4aa33b53-7e44-4d34-b9b8-e631fb6f55c2/subagents/agent-ad48ed21301386064.{meta.json,jsonl}`；`agentType` `gov-executor`，`description`「Executor: W-PREP pre-freeze tool」，`pickedEffortModel` `claude-opus-5-5`。本 work item 由派工者以同一個 agent 續接派工（同一 context 依序執行 W-PREP、W-PREP 結案紀錄、W-PREP-2）。
- Executor 自行觀測：agentId `ad48ed21301386064`，在變更 commit `89b23d0` 之後、寫本 worklog 之前，整個 transcript 的 assistant 訊息 (`claude-opus-5-5`, `high`) 115 則，集合只有 1 個元素。**這是自我觀測，不是派工者的核對**。
- Bounded assignments：沒有使用，沒有派工任何 subagent。

## 3. Work performed

1. 讀取 record `decision-20261120-e1-freeze-r0-shape.md` 全文、W-FREEZE worklog 全文（只讀）、`experiments/m1b_spike/run_m1b.py` 的檔首與第 40～131 行（只讀原始碼，沒有執行），並以 `git diff --stat de3c42a 997799d -- experiments tests src` 確認 `prefreeze_checks.py` 與測試自 W-PREP 結案後未變。
2. 修改 `prefreeze_checks.py`（第 4 節的決定）。
3. 更新兩個既有斷言（第 5 節 AC(8) 的說明），新增 56 個測試（`test_prep2_*`）。
4. 執行第 7 節的檢查：新測試、mutation 檢查、全套 pytest、用語 grep、換行、私有路徑。
5. 本機 commit `89b23d0`（兩個檔）；本 worklog 另以 record-only commit 提交。
6. 沒有讀取、列出或搜尋 `data/`、`.env` 或任何真實 GPX；沒有執行 `experiments/` 下任何既有腳本（`freeze.py` 只在測試中以合成資料呼叫 `freeze()`）；沒有網路；沒有 push、PR、merge；W-FREEZE worklog 與 zip 沒有 stage。

## 4. Decisions and assumptions

| # | 決定 | 依據 |
| --- | --- | --- |
| D-1 | 形狀規則：`trip_id`、`inventory_status` 非空字串（不變）；`trip_role` 是非空字串、`null` 或不存在；空字串與其他型別（數字、布林、陣列、物件）以 `trip_manifest_shape` 拒絕。`roles` 與 `align-roles` 共用 `_roles_manifest_entries` | CL-R0-1 第 2 項；CL-R0-2 |
| D-2 | M2 以 `entry.get("trip_role")` 判斷，`null`／缺少既不是 `pace` 也不是 `holdout`；D1～D3、M1、M3、M4 的程式文字沒有改，只把 M2、M4 取角色的方式改為 `.get`（缺少的鍵不再拋出 KeyError），定義不變 | CL-R0-1 第 3 項；record 第 3 節排除 |
| D-3 | M5 ＝ 每一項的 `trip_role` 是非空字串；列在 M4 之後；PASS 包含 M5 | CL-R0-1 第 4 項 |
| D-4 | 診斷六行依序放在 `other role` 之後、`provisional role_status` 之前，文字逐字取自 CL-R0-3 第 1 項；`other role` 只計非空字串且不是 `pace`／`holdout` 的角色。「no-role」＝`trip_role` 為 `null` 或缺少。四個「no-role entries …」計數以 `trip_id` 是否在指定檔的 `excluded_pending_ruling`／`pace` 或 `holdout`／都不在，以及 `inventory_status == "included"` 計算 | CL-R0-3 第 1 項 |
| D-5 | `trip_manifest_shape` 拒絕時，標準錯誤第二行 `shape problems (entries): trip_id <n>, trip_role <n>, inventory_status <n>`，每欄計不符合更正規則的項目數（一項可計入多欄）。CL-R0-3 第 3 項沒有寫的兩種結構性情形，本 Executor 依字面讀：(a) `trips` 不是陣列或頂層不是物件時沒有「項目」，三欄都是 0（第一行的訊息已指出是結構問題）；(b) 陣列中不是物件的項目沒有 `trip_id` 與 `inventory_status`（計入這兩欄），也沒有 `trip_role`（「不存在」是合法的，不計入） | CL-R0-3 第 3 項的「該欄位不符合更正後規則的項目數」。另見 C-2 |
| D-6 | `Refused` 增加可選的 `detail`（只有計數的第二行）；`main` 在拒絕訊息之後印它。其他拒絕不變（單行） | CL-R0-3 第 3 項 |
| D-7 | `align-roles`：`entry["trip_role"] = new_role` 對既有的鍵就地改值（含 `null`），對缺少的鍵依 dict 的插入順序加在該項最後；`changed` 以 `entry.get("trip_role") != new_role` 計，所以原本沒有角色的項目都計入。拒絕集合（D1～D3、M1）不變 | CL-R0-2；record 第 3 節 AC(4) |
| D-8 | 合成的 `run_m1b.py` 格式：頂層 `note`＋`trips`；欄位順序與 `run_m1b.py` 第 63～70 行相同（被排除項：`trip_id`、`source_file`、`inventory_status: "excluded"`、`trip_role: null`、`route_id: null`、`exclusion_reason`；其他項：`trip_id`、`source_file`、`inventory_status: "included"`、`trip_role`、`route_id`、`role_status`）。`note`、`exclusion_reason`、`role_status` 的文字是合成的說明字串 | record 第 3 節 AC(2)；`run_m1b.py` 原始碼 |
| D-9 | AC(2) 的「Spike 式的舊角色」讀作：指定檔中屬於 `pace` 的兩趟標為 `holdout`（舊保留行程），指定檔的四趟 `holdout` 標為 `pace`（新保留行程），被排除那一趟 `null` | record 第 3 節 AC(2) 的文字；FAIL 集合 {M2, M4, M5} 與 record 第 1 節第 7 項一致 |
| D-10 | worklog 檔名依 record 第 3 節「範圍」列：`20261120-e1-freeze-prep2.md`。派工內容寫的是 `20261120-e1-prep-2.md`；以契約為準 | record 第 3 節。另見 C-1 |
| D-11 | 新測試放在既有測試檔的末尾（`test_prep2_*`），沿用既有的 helper 與合成 GPX；既有測試函式只改兩個斷言（第 5 節 AC(8)） | record 第 3 節範圍只列這個測試檔 |

## 5. AC 對照表（E-2）

| AC | 內容（record 第 3 節） | 測試 | 結果 |
| --- | --- | --- | --- |
| (1) | `null` 或缺少的 `trip_role` 不被拒絕；空字串、數字、布林、陣列、物件以 `trip_manifest_shape` 拒絕（exit 2）；`trip_id`、`inventory_status` 規則不變；`roles` 與 `align-roles` 都適用 | `test_prep2_ac1_a_null_or_absent_trip_role_is_not_refused`（4 例）；`test_prep2_ac1_a_trip_role_of_another_type_or_empty_is_refused`（9 種值 × 2 子命令，含 CLI exit 2、標準輸出空、第二行計數、不寫出檔）；`test_prep2_ac1_trip_id_and_inventory_status_rules_are_unchanged`；既有的 `test_ac1_roles_refuses_a_trip_manifest_of_another_shape`（含 `empty trip_role`）仍通過 | PASS（合成） |
| (2) | `run_m1b.py` 格式下的確切 FAIL 集合：被排除那一趟 `null` → {M5}；鍵不存在 → {M5}；Spike 舊角色＋`null` → {M2, M4, M5}；一趟 pace `null` → {M2, M5}；一趟 holdout `null` → {M2, M4, M5}；全部字串且正確 → PASS；既有 W-PREP 案例不變 | `test_prep2_ac2_exact_fail_sets_on_run_m1b_format_manifests`（7 例：上列 6 種＋「一趟 pace 鍵不存在」→ {M2, M5}；每例 D1～D3、M1、M3 都 OK）；`test_prep2_ac2_m5_alone_and_the_w_prep_cases_keep_their_sets`；既有的 17 個 W-PREP 案例 `test_ac1_roles_each_failure_gives_exactly_its_codes` 的 FAIL 集合沒有改動並通過（M5 在那些字串角色的輸入上都 OK） | PASS（合成） |
| (3) | 第 2 節第 1～3 項的每一行等於獨立計算；順序與文字逐字；白名單更新 | `test_prep2_ac3_diagnostic_lines_equal_an_independent_count`（7 例；以測試內獨立的 `independent_diagnostics` 比對 `other role` 與六行，並核對六行緊接在 `other role` 之後、`provisional role_status` 之前、`M5` 行的值）；`test_prep2_ac3_the_hypothesis_criterion_of_cl_r0_3`（CL-R0-3 第 4 項的判準在預期情形下成立）；`test_prep2_ac3_other_role_counts_role_strings_only`；`test_prep2_ac3_a_no_role_entry_outside_the_designation_is_counted`；`test_prep2_ac3_shape_problem_counts_equal_an_independent_count`（4 例）；更新後的 `ROLES_WHITELIST`（`test_ac6_*`）仍檢查沒有代號形字串、檔名、路徑、日期或時刻 | PASS（合成） |
| (4) | `align-roles`：只差 `trip_role`（`null` 改值；缺少的鍵加在最後），被排除那一趟 `"excluded"`；新檔 `roles` PASS（含 M5）；`changed` 包含原本沒有角色的項目 | `test_prep2_ac4_align_fills_every_role_and_then_roles_passes`（7 例，每例 D1～D3、M1 都 OK；逐項核對值、鍵順序、其他欄位不變、`changed` 等於獨立計數、重跑 PASS 且 `trip_role null`／`absent` 都是 0）；`test_prep2_ac4_align_rejection_set_is_unchanged` | PASS（合成） |
| (5) | `null` 角色的合成對照表交給 `ingest` 的 `load_manifest` 時 `ManifestError`，沒有 `.gpx` 被開啟；`align-roles` 的輸出通過 | `test_prep2_ac5_ingest_refuses_a_null_role_manifest_and_accepts_the_aligned_one`（另以 `ingest` 的 `main` 確認 exit 2、`refused:`、沒有建立輸出目錄；audit hook 顯示沒有任何 `.gpx` 被開啟） | PASS（合成；記錄既有行為，`ingest` 未修改） |
| (6) | 延伸的合成預演：`run_m1b.py` 格式、舊角色＋`null` → `roles` FAIL {M2, M4, M5} → `align-roles` → `roles` PASS → `ingest` main（新檔）→ `greg` → `scope` → `freeze.freeze(..., data_origin="synthetic", landmarks_path=None, landmarks_basis=None)` → `read_manifest`／`verify_freeze`；保留與排除的合成 GPX 從未被開啟或 stat | `test_prep2_ac6_rehearsal_r0_align_r0_ingest_greg_scope_freeze_verify`（另核對：R0 PASS 前沒有 `.gpx` 被開啟；`ingest` 的 16／5 摘要與三行 contract check OK；G-REG PASS；holdout 4 趟與合成雜湊；`landmarks: null`；`code.files` 為 16 個 FM-6 鍵；原對照表位元組不變；`experiments/freeze/` 不存在） | PASS（合成） |
| (7) | W-PREP 的其他 AC（(2) 最小讀取、(3) 固定常數、(5) 零寫入與無網路、(9) AST）仍成立 | 既有的 `test_ac2_*`、`test_ac3_*`、`test_ac5_*`、`test_ac9_*` 全部通過；新增 `test_prep2_ac7_roles_still_opens_only_the_two_inputs`（`run_m1b.py` 格式下，開啟紀錄恰為兩個 `rb`，`os.listdir`／`scandir`／`stat`／`lstat`／`Path.iterdir` 被呼叫即失敗）；既有的 AC(10) 預演仍通過 | PASS |
| (8) | `git diff --name-only 017fbc3..HEAD` 不含 FM-6、`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md` 或其他既有測試；修改的既有斷言逐項說明 | 第 7.4 節。修改的既有斷言只有兩處：(i) `test_ac1_roles_each_failure_gives_exactly_its_codes` 的 `len(result.codes) == 7` → `8`：M5 是新增的第八個代碼（CL-R0-1 第 4 項），該測試的用意「每個代碼都計算並回報」不變；(ii) `ROLES_WHITELIST` 在 `other role` 之後加入 CL-R0-3 第 1 項的六行：輸出的固定行集合依 record 改變，白名單須與之相同（AC(3)）。其他既有斷言（含 17 個 FAIL 集合）都沒有改 | PASS |
| (9) | 全套 pytest 通過 | 第 7.3 節 | PASS |

所有「PASS（合成）」都只表示合成資料上的測試通過，**不是**真實資料上的 R0、G-REG 或 AQ-1 結果，也不是 E1 Lite 的結果。

## 6. 合成資料的產生方式（E-3）

- 沿用 W-PREP 的產生器（`20261120-e1-freeze-prep.md` 第 6 節）：0° N 0° E 附近的鋸齒軌跡、2000 年的佔位時間；虛構代號 `T101`～`T116`、`T201`～`T204`、`T301`、`T999`；合成保留清單雜湊是虛構代號的 FM-5 雜湊，沒有任何測試嘗試產生與真實雜湊相符的代號。
- 新增 `m1b_manifest(roles)`：依 `run_m1b.py` 的寫出結構（D-8）產生合成對照表；`roles` 以 `None`（JSON `null`）或 `ABSENT`（刪除鍵）覆寫個別項目的角色。`_spike_roles()` 產生 D-9 的舊角色。
- 合成 GPX 與所有輸入、輸出都在 pytest 的暫存目錄；保留與排除的合成 GPX 內容是 `not a GPX file`。diff 中沒有真實軌跡、座標、行程代號對應或騎乘時間。

## 7. Verification（self-verification）

### 7.1 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_e1_prefreeze_checks.py` → `157 passed`（W-PREP 的 101＋56）。

### 7.2 Mutation 檢查

方法同 W-PREP（模組副本加變異，以指向副本的暫時測試檔執行，執行後刪除；`git status` 確認沒有殘留）：

| 變異 | 結果 |
| --- | --- |
| 形狀規則改回要求字串角色 | 31 failed |
| M5 恆為 OK | 19 failed |
| `other role` 也計入沒有角色的項目 | 8 failed |
| 不印 `shape problems` 第二行 | 22 failed |
| `align-roles` 的 `changed` 不計原本沒有角色的項目 | 6 failed |
| 交換 `trip_role null` 與 `trip_role absent` 兩行的順序 | 9 failed |
| 把缺少的鍵也計為 `null` | 2 failed |
| 形狀計數略過不是物件的項目 | 1 failed |
| `no-role entries with inventory_status included` 恆為 0 | 4 failed |

九個變異都被測試抓到。

### 7.3 全套 pytest（E-1）

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（`89b23d0` 的工作目錄）：**`4948 passed in 111.18s (0:01:51)`**。W-PREP 結案時的 4892＋本 work item 新增的 56 個測試；沒有 xfail、skip。完整輸出：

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
........................................................................ [ 18%]
........................................................................ [ 20%]
........................................................................ [ 21%]
........................................................................ [ 23%]
........................................................................ [ 24%]
........................................................................ [ 26%]
........................................................................ [ 27%]
........................................................................ [ 29%]
........................................................................ [ 30%]
........................................................................ [ 32%]
........................................................................ [ 33%]
........................................................................ [ 34%]
........................................................................ [ 36%]
........................................................................ [ 37%]
........................................................................ [ 39%]
........................................................................ [ 40%]
........................................................................ [ 42%]
........................................................................ [ 43%]
........................................................................ [ 45%]
........................................................................ [ 46%]
........................................................................ [ 48%]
........................................................................ [ 49%]
........................................................................ [ 50%]
........................................................................ [ 52%]
........................................................................ [ 53%]
........................................................................ [ 55%]
........................................................................ [ 56%]
........................................................................ [ 58%]
........................................................................ [ 59%]
........................................................................ [ 61%]
........................................................................ [ 62%]
........................................................................ [ 64%]
........................................................................ [ 65%]
........................................................................ [ 66%]
........................................................................ [ 68%]
........................................................................ [ 69%]
........................................................................ [ 71%]
........................................................................ [ 72%]
........................................................................ [ 74%]
........................................................................ [ 75%]
........................................................................ [ 77%]
........................................................................ [ 78%]
........................................................................ [ 80%]
........................................................................ [ 81%]
........................................................................ [ 82%]
........................................................................ [ 84%]
........................................................................ [ 85%]
........................................................................ [ 87%]
........................................................................ [ 88%]
........................................................................ [ 90%]
........................................................................ [ 91%]
........................................................................ [ 93%]
........................................................................ [ 94%]
........................................................................ [ 96%]
........................................................................ [ 97%]
........................................................................ [ 98%]
....................................................                     [100%]
4948 passed in 111.18s (0:01:51)
```

### 7.4 AC(8)、派工的 diff 核對與 git 狀態

```text
$ git diff --name-only 997799d..HEAD      # 在 89b23d0
experiments/e1_prep/prefreeze_checks.py
tests/test_e1_prefreeze_checks.py
$ git diff --name-only 017fbc3..HEAD      # record 第 3 節 AC(8)
docs/governance/records/decisions/decision-20261120-e1-freeze-r0-shape.md
experiments/e1_prep/prefreeze_checks.py
tests/test_e1_prefreeze_checks.py
```

本 worklog 的 record-only commit 之後，`997799d..HEAD` 再加上 `docs/governance/records/worklog/20261120-e1-freeze-prep2.md`，共三個檔。沒有 FM-6 檔、`ANALYSIS_PLAN.md`、`DESIGN.md`、`README.md`、`ingest`、`freeze.py`、`holdout_eval.py`、`run_e1.py` 或其他既有測試。

- 暫存清單（`89b23d0`）：只有兩個檔；`grep -E '(^|/)\.env|\.gpx$|\.fit$|^data/'` 沒有命中。
- 換行：`git ls-files --eol` 兩個檔都是 `i/lf w/lf`；沒有 CR。本 worklog 於其 commit 前同樣核對。
- 檔案 SHA-256（`89b23d0` 的工作目錄，LF）：`prefreeze_checks.py` `b18814587bd255b08d57bc7c8571d5e7ed9fbe1385e26044bf11c0d3ea56b01d`；`test_e1_prefreeze_checks.py` `952918166447f3a3d15a6d21d03db5151a0c95541d7dd45bae14f8370b415798`。
- W-FREEZE worklog（未追蹤）與 `docs/review/ui-delta-review-20261120.zip` 沒有 stage、沒有修改。

### 7.5 E-1～E-7

| # | 結果 |
| --- | --- |
| E-1 | 第 7.3 節：4948 passed；沒有 xfail／skip |
| E-2 | 第 5 節 |
| E-3 | 第 6 節 |
| E-4 | 既有 autouse fixture `no_network` 同樣套用於新測試；模組的匯入沒有改變（AC(9) 測試通過） |
| E-5 | 修改的既有斷言只有兩處，理由在第 5 節 AC(8)；其他既有測試不變並全部通過 |
| E-6 | 第 8 節 |
| E-7 | `grep -niE 'percentile\|p90\|百分位\|google\|verified\|validated\|coverage'` 在兩個檔中沒有命中；新增的輸出行都是計數 |

## 8. 高風險類別的 self-verification（H-2、H-3）

這是 Executor 的 self-verification，**不是** audit。

**H-2**
- 新增的輸出只有整數計數（六行診斷、`M5` 行、拒絕時的 `shape problems` 行），不含 `trip_id`、檔名、路徑或任何欄位值（`_assert_whitelist`、`_assert_no_private_shapes` 套用於新案例）。計數的揭露依 record 第 2 節第 5 項：最多是個位數，對應已公開的「1 趟被排除」。
- 讀取範圍不變：`roles` 仍只以 `rb` 各讀一次兩個給定檔，不列出、不 stat（`test_prep2_ac7_*`、既有 `test_ac2_*`）；沒有新增常數路徑或預設路徑（AC(9) 測試通過）。
- `align-roles` 仍只以 `"xb"` 建立 `--out` 指定的新檔；形狀拒絕時不寫出任何東西（AC(1) 測試）。
- **NOT VERIFIED**：工具在真實對照表上的輸出與 CL-R0-3 第 4 項的假設是否成立（需要 acceptor 對 record 第 5 節的核准與授權 (a)）。

**H-3**
- 凍結前沒有開啟保留行程的路徑：`roles` 不開啟 GPX；`null` 角色的對照表被 `ingest` 在開啟任何 GPX 之前拒絕（AC(5)）；延伸預演中 4 個 holdout 與 1 個 excluded 的合成 GPX 沒有被開啟或 stat，R0 PASS 之前沒有任何 `.gpx` 被開啟（AC(6)）。
- PASS／FAIL 陳述：M5 使含 `null` 的對照表在 R0 就是 FAIL（不會在 S1 PASS 後才被 `ingest` 拒絕）；FAIL 集合依 CL-PREP-1 以確切集合斷言；形狀不合格仍不下判定（exit 2）。
- 狀態陳述：本 worklog 的 PASS 都標「合成」；真實 R0、G-REG、AQ-1、凍結與 E1 Lite 都 **NOT RUN**。

## 9. Artifacts

| 產物 | 變更 | 識別 |
| --- | --- | --- |
| `experiments/e1_prep/prefreeze_checks.py` | 修改：形狀規則、M2 的讀法、M5、六行診斷、`shape problems` 行、`align-roles` 的 `changed` 與補鍵 | commit `89b23d0`；SHA-256 `b1881458…ea56b01d` |
| `tests/test_e1_prefreeze_checks.py` | 修改：兩個既有斷言；新增 56 個測試 | commit `89b23d0`；SHA-256 `95291816…0b415798` |
| `docs/governance/records/worklog/20261120-e1-freeze-prep2.md` | 新增：本 worklog | record-only commit（`89b23d0` 之後） |

## 10. Audit status

**Required**（H-2、H-3；record 第 3 節；Bindings 第 5 節）。**尚未進行**；由派工者依 Bindings 第 3.7 節派 `primary_reviewer` R1，範圍限於本 work item 的 diff（`997799d..89b23d0`）與 record 第 1～3 節。W-FREEZE 的重跑必須在本 audit closure 與 acceptor 對 record 第 5 節的核准之後。本 worklog 不宣告 audit PASS。

### Independent audit

下列 binding 證據由派工者（無角色主 session）記錄，本 Executor 依派工者 2026-11-20 的指示轉錄（N-PREP2-01）；audit 的內容與 verdict 以 audit record 原文為準，本節不改寫、不篩選。

- **Audit record**：`docs/governance/records/audit/20261120-e1-freeze-prep2-c1-r1.md`（commit `a0b0112`；SHA-256 `f7ffe2c6ff5849f4c3b084967a98de1cf5f9e55c3a5f62f2793094c5771f00b7`，本 Executor 以 `sha256sum` 重算相符）。Reviewer 自寫；由派工者自 worktree 原樣複製，兩邊 SHA-256 相同。
- **Round**：R1（cycle 1）。**Subject**：`c0c2065e28ef39e0385c2842a89f1367f85eba93`（`89b23d0` 的程式與測試＋本 worklog 的第一版）。
- **角色與 mapping**：`primary_reviewer`；有效 mapping 是 Codex（Bindings m3 O-6：`gpt-6.1-sol`／`high`）。`codex login status` → Logged in using ChatGPT。
- **Independent context**：fresh（`--fresh`）thread，專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cxprep2r1`：
  - 建立時 detached 於 `c0c2065e28ef39e0385c2842a89f1367f85eba93`；
  - 建立時沒有 `data/`，也沒有 `.env`；
  - PATH 第一順位是該 worktree 自己的 `.venv`；
  - `PYTEST_DEBUG_TEMPROOT` 設在該 worktree 之內。
- **Binding 證據**：thread `01a1f705-64f9-7e11-a963-9530fb0fc7e7`；rollout `~/.codex/sessions/2026/11/20/rollout-2026-11-20T11-34-48-01a1f705-64f9-7e11-a963-9530fb0fc7e7.jsonl`。`turn_context` 的集合 ＝ {(`gpt-6.1-sol`, `high`, `workspace-write`)}，只有一個元素，等於有效 mapping。Companion exit 0；沒有 usage-limit 訊息；沒有替代或 escalation。
- **存取核對**（派工者）：29 次 tool call、6 次路徑樣式命中，全部核對：
  - call 18、20：對 `git ls-files -z` 輸出的記憶體內 regex 檢查；
  - call 26：record 的文字。
  沒有任何 call 讀取、列出或搜尋 `data/` 或 `.env`。結束時 worktree 的 `git status` 只有 `?? docs/governance/records/audit/20261120-e1-freeze-prep2-c1-r1.md`。
- **Verdict：PASS**。沒有 blocking implementation finding。Routing signal：Q-DA-PREP2-01（本 worklog C-2：結構錯誤時 `shape problems` 三個計數的讀法）。
- **Routing signal 的處置**（Design Authority）：`decision-20261120-e1-freeze-r0-shape.md` 第 10 節 CL-R0-5（commit `98bb188`；該檔新的 SHA-256 `8a4a1f8d39867854da9ae6128fb85ba080bb795122cc96bcad600247ffcd351d`，本 Executor 重算相符）：確認現行實作（D-5），不需要程式變更，不需要 R2。C-1（worklog 檔名）在契約之內，不需要處置。
- **Model diversity**：無 model diversity 的主張（Bindings m3 第 5 節沒有宣告任何 diversity 關係）。Executor 是 `claude-opus-5-5`，Primary Reviewer 是 Codex。
- **Executor binding 的派工者核對**（Bindings 第 3.6 節，全程）：agentId `ad48ed21301386064`，(`claude-opus-5-5`, `high`) 120 則，集合只有 1 個元素。這取代第 2 節的自我觀測（115 則）。
- **N-PREP2-01**：由本節滿足。

## 11. Concerns（都不阻擋本 work item）

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | worklog 檔名：record 第 3 節寫 `20261120-e1-freeze-prep2.md`，派工內容寫 `20261120-e1-prep-2.md`。依契約使用前者（D-10）。若派工者要另一個名稱，只是 record-only 的改名 | 派工者（coordinator） |
| C-2 | `shape problems` 行在兩種結構性情形下的值（D-5）是本 Executor 依 CL-R0-3 第 3 項字面讀出：`trips` 不是陣列時三欄為 0；不是物件的項目計入 `trip_id` 與 `inventory_status`、不計入 `trip_role`。它只是診斷，不影響判定或拒絕；若 DA 的意思不同，是文字確認 | Design Authority（文字確認） |
| C-3 | 真實對照表上的行為、CL-R0-3 第 4 項的假設、W-FREEZE 重跑都 **NOT RUN／NOT VERIFIED**；重跑需要 acceptor 核准 record 第 5 節的請求（含 `rmdir` 四個空目錄與 (a′) 擴充的 FAIL 集合） | acceptor；W-FREEZE 的 Executor |
| C-4 | 12/5 期限：W-PREP-2 的 audit closure 與重跑都須在 2026-12-05 或之前 | acceptor（時點）；派工者（audit 派工） |

## 12. Remaining work

- **派工者**：依 Bindings 第 3.6 節全程核對本 Executor 的 binding；派 W-PREP-2 的 R1，並在第 10 節填入結果。
- **Reviewer**：R1（H-2、H-3；範圍見第 10 節）。
- **Design Authority**：C-2 的文字確認（不阻擋）。
- **acceptor**：record 第 5 節「W-FREEZE 重跑」的核准。
- push、PR、merge：保留給 acceptor（RB-1），本次不進行。

## 13. 結案（2026-11-20）

- **W-PREP-2 完成**：self-verification（第 7、8 節）、一次 independent audit closure（R1 `Verdict: PASS`，沒有 blocking finding；`20261120-e1-freeze-prep2-c1-r1.md`，`a0b0112`），以及 Design Authority 對 routing signal Q-DA-PREP2-01 的裁決（`decision-20261120-e1-freeze-r0-shape.md` 第 10 節 CL-R0-5，`98bb188`）。沒有程式或測試變更，沒有 R2。C-1、C-2 已處置；第 10 節「尚未進行」與第 12 節的派工者、Reviewer、DA 項目都以本節與第 10 節「Independent audit」為準，已完成。
- **受審的實作**：`89b23d0`（`experiments/e1_prep/prefreeze_checks.py`、`tests/test_e1_prefreeze_checks.py`），結案時未變。
- **W-FREEZE 仍 BLOCKED**（S1）：重跑需要 acceptor 核准 `decision-20261120-e1-freeze-r0-shape.md` 第 5 節的請求。C-3、C-4 留給 acceptor 與 W-FREEZE。
- **真實資料**：工具在真實對照表上的行為與 CL-R0-3 第 4 項的假設 **NOT RUN／NOT VERIFIED**；R0、G-REG、AQ-1、真實凍結與 E1 Lite 都 **NOT RUN**。
- **Git**：沒有 push、沒有開 PR、沒有合併（RB-1）。
