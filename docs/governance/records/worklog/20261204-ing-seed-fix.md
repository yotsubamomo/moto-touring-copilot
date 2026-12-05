# Worklog — W-ING-SEED-FIX：`seed` 的 `role_status` 判準更正（CL-ING-12）

| 欄位 | 內容 |
| --- | --- |
| Work item | W-ING-SEED-FIX（`docs/governance/records/decisions/decision-20261204-ing-seed-qda.md` 第 2 節 CL-ING-12、第 3 節契約表） |
| Lane | Lightweight（record 第 3 節）；不是 ING-1 #79、ING-2 #80 的 targeted correction，不重開它們 |
| 高風險類別 | **H-2**、**H-3**（record 第 3 節）→ independent audit **必要，一次 R1**；由派工者依 Bindings 第 3.7 節派工，不是本 Executor 的步驟。**R1 closure 之前，W-ING-SEED 不得重跑** |
| 狀態 | **AC(1)～(9) 完成；AC(10)（完整 pytest）待 Orchestrator 安排；R1 未開始** |
| 起點（基線） | branch `oc1-run7-e2`，派工時 HEAD `0e2b770`（run record `run-20261127-oc1-run7.md` 事件 375）。開始時 `git diff --quiet -- src/moto_copilot/history` exit 0。工作樹另有 CONF-5 Executor 未提交的 `app/`、`src/moto_copilot/product/`、`tests/test_app_product_entry.py`、`tests/test_product_backend.py`，以及未追蹤的 `docs/review/ui-delta-review-20261120.zip`；都不是本 work item 的檔，沒有觸及、沒有 stage、沒有還原 |
| Subject | 程式與測試：commit `4b8177865c97ef4f66da527e282bcaf0fa86e193`；本 worklog：其後的一個本機 commit（hash 見回報） |
| 日期 | 2026-12-04（`+08:00`） |

## 1. Contract reference

- **契約**：`decision-20261204-ing-seed-qda.md` 第 2 節（CL-ING-12：`role_status` 存在時，不是字串、或 `strip()`＋`casefold()` 後等於 `provisional` → 拒絕；其他一律不因此拒絕；判定位置與順序不變；`SEED_REFUSALS` 不變）與第 3 節（可以修改的檔、不得修改、私有資料、AC(1)～(10)、用語、Commit）。
- **背景**：`derivation-spec-ing.md` 第 6.0 節（禁止項）、DD-ING-11、第 20 節；`docs/conventions/git-commit-rules.md`。
- **派工**：run record 事件 375（Orchestrator 以 `gov-executor` 派工，fresh context，cycle 1）。

## 2. Executing role and binding reference

- 角色：`executor`，以 `gov-executor` subagent 派工，fresh context。本 session 的 system prompt 標示 model 為 `claude-opus-5-5`；effort 不能由本 Executor 自行觀測。binding 由派工者依 Bindings 第 3.6 節核對，本節不是派工者的核對。
- Bounded assignments：沒有使用。

## 3. Work performed

### 3.1 程式（commit `4b81778`）

- `src/moto_copilot/history/ledger.py`，只改 `seed_state`：判定由 `item["role_status"] != "confirmed"` 改為「有 `role_status` 鍵，而且值不是 `str`，或 `value.strip().casefold() == "provisional"` → `StoreFormatError("role_status")`」。位置不變（`type` 檢查之後、`trip_role` 檢查之前，對每一項套用）。docstring 改寫：寫明拒絕的條件、其他文字或沒有鍵不因此拒絕、`role_status` 是不再解讀的自由文字，**不是角色已確認的證據**（呼叫者以對照表的雜湊綁定）。
- `src/moto_copilot/history/store.py`，只改 `seed_store`：同一條判準，`SeedRefused("role_status")`；位置不變（`load_manifest` 之後、`_load_reserved_hashes`、`select_pace_trips`、`check_pace_entries` 與任何開檔之前）。docstring 改寫：同上，並寫明呼叫者必須先核對對照表的雜湊等於角色已確認的那一個檔，不符就不執行（CL-ING-12 第 3 項）。
- 沒有新增模組層級的函式（兩處各自 inline，以遵守「只限該函式的判定與其 docstring」）；`SEED_REFUSALS`、`history/__main__.py` 與其他函式沒有修改。

### 3.2 測試（commit `4b81778`）

`tests/test_history_ledger.py`：

| 測試 | 對應 AC | 內容 |
| --- | --- | --- |
| `test_seed_accepts_any_role_status_text_other_than_provisional`（7 個參數：`no-key`、`confirmed`、`empty`、`proposed`、`Confirmed`、`synthetic-a`、`synthetic-b`） | AC(1) | 同一個值放在全部 5 項（2 個 `pace`、1 個 `holdout`、2 個其他角色）上；角色對應與排序與既有 `test_seed_maps_the_roles_keeps_the_trip_ids_and_ignores_other_keys` 相同；`pace_version` 是 `None` |
| `test_seed_accepts_two_different_free_texts_in_one_list` | AC(1) | 兩種不同的 `synthetic…` 文字混在同一個清單 |
| `test_seed_refuses_a_provisional_or_non_text_role_status`（9 個值 × 3 個位置＝27） | AC(2) | 值：`provisional`、`Provisional`、`PROVISIONAL`、`" provisional\n"`、`None`、`0`、`True`、`[]`、`{}`；位置：`pace`、`holdout`、其他角色各一次，其他項目帶合成文字；`rule == "role_status"` |

`tests/test_history_seed.py`（新增；既有測試沒有修改）：

| 測試 | 對應 AC | 內容 |
| --- | --- | --- |
| `test_cl_ing_12_a_real_shape_manifest_with_free_text_role_status_seeds` | AC(3) | 每一項都有 `role_status`，兩種不同的 `synthetic…` 值，沒有 `confirmed`／`provisional`；成功、`pace_version` `user-01`、角色對應、`status()` 為 `StoreStatus(pace=3, holdout=2, excluded=2, unknown_hash=0)`；以既有的 `Touches` 核對非 `pace` 的合成 GPX 沒有被開啟、stat 或查詢短檔名；正向對照：`pace` 檔有被開啟、GPX 資料夾有被列出（證明監看有效） |
| `test_cl_ing_12_the_command_seeds_a_real_shape_manifest_and_prints_counts_only` | AC(3) | `main(...)` exit 0；標準輸出等於只有計數的一行；沿用既有的 `_scan`（暫存路徑、`synthetic-`、雜湊、代號都不出現）；標準錯誤為空 |
| `test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched`（9 個值 × 3 個位置＝27） | AC(4) | 對照表的形狀同上，目標項目（`pace` T004、`holdout` T002、其他角色 T010）改為該值 → `SeedRefused("role_status")`、`__cause__ is None`；任何 GPX 沒有被開啟、stat 或查詢短檔名（`Touches`）；保留雜湊檔沒有被開啟（`Touches` 的 audit hook 檔名）；GPX 資料夾沒有被列出（新增的 `Listings`：audit 事件 `os.listdir`、`os.scandir`）；保存區資料夾仍是空的 |
| `test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2` | AC(4) | `main(...)` exit 2，標準輸出 `refused: role_status`，`_scan` 通過，保存區是空的 |
| `test_cl_ing_12_the_order_of_the_checks_is_unchanged` | AC(5) | 保存區不是空的而且有 `provisional` → `store_folder`；對照表重複 `trip_id`（不合格）而且有 `provisional` → `manifest`；保存區仍是空的 |

新增的測試輔助（只供新測試使用）：`test_history_ledger.py` 的 `_NO_STATUS`、`SYNTHETIC_STATUS_A/B`、`ACCEPTED_STATUS`、`REFUSED_STATUS`、`_seed_entries`；`test_history_seed.py` 的 `SYNTHETIC_STATUS`、`REFUSED_STATUS`、`WHERE`、`_LISTED`／`_audit_listing`（模組層級的 audit hook，只在 `Listings` 作用期間記錄）、`Listings`、`real_shape_trips`。所有合成的 `role_status` 文字都以 `synthetic` 開頭；沒有試圖重現真實對照表的值。

### 3.3 修改的既有斷言（逐項）

| 既有測試 | 修改 | 理由 |
| --- | --- | --- |
| `tests/test_history_ledger.py::test_seed_refuses_a_role_status_other_than_confirmed`（參數 `proposed`、`""`、`None`、`Confirmed`，皆斷言拒絕） | **移除**，由第 3.2 節的三個測試取代 | CL-ING-12 第 2 項：`proposed`、`""`、`Confirmed` 改為**不拒絕**（移到 AC(1) 的接受測試）；`None` 仍拒絕（移到 AC(2) 的拒絕測試，並擴充到 9 個值 × 3 個位置）。原測試名稱表達的「不是 `confirmed` 就拒絕」已被 CL-ING-12 更正，保留原名會誤導 |

其他既有測試**沒有修改**，包括 `tests/test_history_seed.py::test_ac10_a_role_status_other_than_confirmed_refuses`（它以 `provisional` 在 `pace`、`holdout` 項目上斷言拒絕，在 CL-ING-12 下仍成立、仍通過）。它的名稱仍寫著 `other_than_confirmed`，是語義上過時的名稱，但契約允許而不要求修改；為了 AC(6) 的「不修改而通過」與最小 diff，保留原樣（第 6 節 C-2）。

## 4. Decisions and assumptions

| # | 決定 | 理由 |
| --- | --- | --- |
| D-1 | 兩個函式各自 inline 同一條判準，不抽出共用的輔助函式 | 契約只允許修改 `seed_state`／`seed_store` 的判定與 docstring，`history/` 的其他函式不得修改或新增 |
| D-2 | AC(2)、AC(4) 對 9 個值都在 3 個位置（`pace`、`holdout`、其他角色）測試 | AC(2) 要求 `pace` 與非 `pace` 各一次；AC(4) 要求三個位置與一個非字串值。全組合多出的測試很快（拒絕發生在開檔之前），而且讓 M-d、M-e 的突變都有多個測試捕捉 |
| D-3 | 以新增的 audit hook（`os.listdir`、`os.scandir`）核對 GPX 資料夾沒有被列出 | 既有的 `Touches` 只記錄開啟、stat 與短檔名，不記錄列出；AC(4) 要求核對資料夾沒有被列出。`check_pace_entries` 以 `os.listdir` 列出；同時監看 `os.scandir` 以涵蓋 `Path.iterdir` 的不同實作。AC(3) 的測試有正向對照（成功時 GPX 資料夾被列出），證明監看有效 |
| D-4 | 參數的 id 用固定的文字（`no-key`、`spaced-provisional`、`other-role` 等），不用 `repr` | `repr` 會把 sentinel 物件的位址與含空白、換行的值放進 node id，id 不穩定且難以在紀錄中引用 |
| D-5 | AC(7) 的突變在 repo 外的副本進行：`git archive HEAD src tests pyproject.toml` 解開到 `<tmp>`，再複製本項的 4 個工作樹檔覆蓋 | 不需要 `git worktree add`（不改 `.git` 的 worktree 中繼資料）；副本只含追蹤檔，不含 `data/` 或 CONF-5 的未提交檔。以 `PYTHONPATH=src` 確認被測模組是副本的 `<tmp>\src\moto_copilot\history\store.py`；完成後刪除副本（`Test-Path` 為 `False`） |
| D-6 | AC(8) 同時記錄以派工基線 `0e2b770` 與以 Orchestrator 事件 375 的 commit `5a09dd9` 為基準的結果 | 本項開始後，Orchestrator 在 `0e2b770` 之上 commit 了 `5a09dd9`（只改 run record，1 行）；以 `0e2b770` 為基準時該檔會出現在 `--name-only` 中，但不是本項的修改（第 5 節） |

## 5. Verification

### 5.1 AC(9) targeted pytest（工作樹，commit `4b81778` 之前與之後的內容相同）

```
.venv/Scripts/python.exe -m pytest -q tests/test_history_ledger.py tests/test_history_seed.py tests/test_history_store.py tests/test_history_reading.py tests/test_ing_integration.py
........................................................................ [ 22%]
........................................................................ [ 45%]
........................................................................ [ 67%]
........................................................................ [ 90%]
...............................                                          [100%]
319 passed in 12.27s
```

修改的兩個測試檔共收集 206 個測試（`--co`）。

### 5.2 AC(6) 既有測試

AC(9) 的 5 個檔全部通過；除第 3.3 節列出的一個測試外，`test_history_ledger.py`、`test_history_seed.py`、`test_history_store.py`、`test_history_reading.py`、`tests/test_ing_integration.py` 的既有測試沒有修改（既有的 `confirmed` 測試值仍被接受）。

### 5.3 AC(7) 突變（repo 外的副本，只執行修改的兩個測試檔）

命令：`python -m pytest -q -p no:cacheprovider --tb=no -rf tests/test_history_ledger.py tests/test_history_seed.py`（cwd 為副本）。M-a～M-e 對兩個函式同時套用；M-f 只把 `seed_state` 改回原判準、`seed_store` 維持修正。

| 突變 | 結果 | 失敗的測試 |
| --- | --- | --- |
| 無（修正本身） | 206 passed | — |
| M-a 判準改回 `!= "confirmed"` | 8 failed, 198 passed | ledger `test_seed_accepts_any_role_status_text_other_than_provisional[Confirmed]`、`[empty]`、`[proposed]`、`[synthetic-a]`、`[synthetic-b]`、`test_seed_accepts_two_different_free_texts_in_one_list`；seed `test_cl_ing_12_a_real_shape_manifest_with_free_text_role_status_seeds`、`test_cl_ing_12_the_command_seeds_a_real_shape_manifest_and_prints_counts_only` |
| M-b 拿掉判定 | 57 failed, 149 passed | ledger `test_seed_refuses_a_provisional_or_non_text_role_status` 全部 27 個參數；seed `test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched` 全部 27 個、`test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2`、既有 `test_ac10_a_role_status_other_than_confirmed_refuses[0]`、`[1]` |
| M-c 只比較原值（沒有 `strip`、`casefold`） | 19 failed, 187 passed | ledger `test_seed_refuses_a_provisional_or_non_text_role_status[Provisional／PROVISIONAL／spaced-provisional × pace／holdout／other-role]`（9）；seed `test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched` 同樣 9 個、`test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2` |
| M-d 接受非字串 | 30 failed, 176 passed | ledger `test_seed_refuses_a_provisional_or_non_text_role_status[null／zero／true／list／object × 3 個位置]`（15）；seed `test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched` 同樣 15 個 |
| M-e 只對 `pace` 項目判定 | 38 failed, 168 passed | ledger `test_seed_refuses_a_provisional_or_non_text_role_status[9 個值 × holdout／other-role]`（18）；seed `test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched` 同樣 18 個、`test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2`、既有 `test_ac10_a_role_status_other_than_confirmed_refuses[1]` |
| M-f 只改 `seed_store`，`seed_state` 維持原判準 | 8 failed, 198 passed | 與 M-a 相同的 8 個。另以 `--tb=short -k real_shape` 確認 AC(3) 的兩個 seed 測試是因為 `SeedRefused`（`reason: manifest`）而失敗（直接呼叫）以及 `main(...)` 回傳 2 而不是 0（命令） |

每一個突變都使至少一個新測試失敗。副本在完成後刪除。

### 5.4 AC(8) git 檢查（本項的程式 commit `4b81778` 之後；worklog commit 之後的結果見回報）

```
git diff --name-only 0e2b770..HEAD
docs/governance/records/run/run-20261127-oc1-run7.md      <- Orchestrator 的 5a09dd9（事件 375），不是本項
src/moto_copilot/history/ledger.py
src/moto_copilot/history/store.py
tests/test_history_ledger.py
tests/test_history_seed.py

git diff --name-only 5a09dd9..HEAD
src/moto_copilot/history/ledger.py
src/moto_copilot/history/store.py
tests/test_history_ledger.py
tests/test_history_seed.py

git diff --stat 0e2b770..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner
（空）

git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | 計數
0

git diff --quiet 0e2b770..HEAD -- src/moto_copilot/history/__main__.py
exit 0
```

### 5.5 AC(10) 完整 pytest

**NOT RUN（待 Orchestrator 安排）。** 工作樹仍有 CONF-5 未提交的追蹤檔修改；依契約不得以含他人未提交修改的結果作為本項的證據，派工也要求不跑完整 pytest。

### 5.6 實質風險的核對

- 修改沒有新增任何開檔、stat 或列出的路徑：判定仍在 `load_manifest` 之後、`_load_reserved_hashes` 與 `check_pace_entries` 之前（AC(4)、AC(5) 的測試核對）；開檔仍只依 `trip_role`（AC(3) 的測試核對非 `pace` 檔沒有被觸及）。
- `seed_store` 與 `seed_state` 的判準一致：M-f 證明兩者不一致時 AC(3) 會以 `manifest` 拒絕而失敗。
- 判準是 fail closed：非字串、`provisional` 的大小寫與空白變體都拒絕；其他文字不被解讀為角色已確認。

## 6. Concerns

| # | Concern | Owner |
| --- | --- | --- |
| C-1 | AC(8) 的 `git diff --name-only 0e2b770..HEAD` 包含 `docs/governance/records/run/run-20261127-oc1-run7.md`，來自 Orchestrator 在本項開始後的 commit `5a09dd9`（事件 375），不是本項的修改；以 `5a09dd9` 為基準時只有本項的檔。是否以 `5a09dd9` 作為本項 AC(8) 的基準，由 Orchestrator／R1 判斷 | Orchestrator（知悉） |
| C-2 | 既有測試 `test_ac10_a_role_status_other_than_confirmed_refuses` 的名稱在 CL-ING-12 之後語義過時（它實際測的是 `provisional`），內容仍正確；本項未改名（第 3.3 節）。若要改名，屬之後的文件性整理 | Reviewer 知悉 |

## 7. Remaining work

- AC(10)：完整 pytest，在沒有其他 work item 未提交追蹤檔修改的工作樹（或乾淨的 worktree）執行，由 Orchestrator 安排。
- Independent audit R1（H-2、H-3；派工者依 Bindings 第 3.7 節）；R1 closure 與派工者的 binding 核對記入本 worklog。
- 之後才能進行 W-ING-SEED cycle 2（record 第 4 節）。

## 8. 存取

沒有讀取、列出或搜尋 `data/`（含 `data/private/`）或 `.env`，沒有對任何名為 `data` 或 `.env` 的路徑使用任何指令；沒有讀 GPX 或憑證；搜尋都指定 `src/`、`tests/` 的明確路徑。沒有執行 `experiments/` 下的任何腳本；沒有執行完整 pytest。測試只用 `tmp_path` 與合成資料。突變的副本與一次性腳本放在 repo 外的 `<tmp>`，完成後副本已刪除。沒有網路、API 或 LLM 請求，沒有支出；沒有 GitHub 寫入、沒有 push。沒有觸及 CONF-5 的檔與 `docs/review/ui-delta-review-20261120.zip`。

**Status**：AC(1)～(9) 完成；AC(10) 待 Orchestrator 安排；R1 未開始。

## 9. Closure（run record 事件 380）

本節依派工者（Orchestrator）事件 380 的訊息轉錄，是派工者提供的事實；本 Executor 沒有重新執行 R1、完整 pytest 或派工者的核對。上文第 1～8 節維持原文。

### 9.1 R1

- 紀錄：`docs/governance/records/audit/20261204-ing-seed-fix-c1-r1.md`（commit `0386621`，SHA-256 `4c6e20db…5e59`，依派工者訊息的縮寫）。
- Reviewer：agy，`gemini-4-neon-medium`；worktree HEAD `0731ca9`。
- **`Verdict: PASS`**：沒有 blocking finding，也沒有 non-blocking finding。
- R1 自己的 9 個突變全部被測試捕捉；4 個測試檔 318 passed。
- R1 確認本 worklog 第 6 節的 C-1（AC(8) 的基準含 Orchestrator 的 `5a09dd9`）與 C-2（既有測試名稱過時）都不是缺陷。

### 9.2 派工者的 binding 與 git 核對（run record 事件 378）

- agy 的 init model 是 `gemini-4-neon-medium`；1 個 conversation；沒有 web 工具；沒有 `data/`、`.env` 或 worktree 外的路徑。
- `git diff --name-only 5a09dd9..2405ab4` 只有契約的 4 個檔與本 worklog；受保護的路徑沒有變動。
- `tests/test_history_seed.py` 是 +118／−0；唯一被移除的測試定義是 `test_seed_refuses_a_role_status_other_than_confirmed`（在 `tests/test_history_ledger.py`，第 3.3 節）。
- 私有檔的計數是 0。

### 9.3 AC(10)

派工者在乾淨的 worktree、`2405ab4` 執行完整 pytest：exit 0，**17146 passed**（事件 376）。

### 9.4 狀態

**完成。** Self-verification（第 5 節）、R1 closure（第 9.1 節）與派工者的 binding 核對（第 9.2 節）都已記入本 worklog；AC(1)～(10) 都有證據。依 `decision-20261204-ing-seed-qda.md` 第 3 節「完成」，W-ING-SEED cycle 2 可以開始。

**Status**：完成（R1 PASS；AC(10) 17146 passed）。
