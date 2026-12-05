# Audit record — W-ING-SEED-FIX（CL-ING-12）Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-ING v1（`docs/governance/records/decisions/derivation-spec-ing.md`：DD-ING-11、ING-2 AC(10)、§6.0、§7、§20 CL-ING-12／CL-ING-13）→ DA decision record `docs/governance/records/decisions/decision-20261204-ing-seed-qda.md`（`0e2b770`）§1–§3（W-ING-SEED-FIX 契約表） |
| 受審 Subject | Detached HEAD `0731ca9285a2c7d4eedf3230a5f6594670155016`，BASE `5a09dd9`；受審 commits：`4b81778`（`src/moto_copilot/history/ledger.py`、`src/moto_copilot/history/store.py`、`tests/test_history_ledger.py`、`tests/test_history_seed.py`）與 `2405ab4`（worklog `docs/governance/records/worklog/20261204-ing-seed-fix.md`）。`2405ab4` 之後只改 run record，不屬本受審範圍 |
| Audit 種類與輪次 | Lightweight work item independent audit，**R1，cycle 1**（Bindings §5 觸發條件：H-2、H-3；不是 Spec Integration Audit，也不重審已結案的 ING-1／ING-2） |
| 審查角色 | `primary_reviewer`（agy，Bindings m8／m9 O-7） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 376 |
| 日期 | 2026-12-04（`+08:00`） |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties（治理 §2.3、Bindings §3.3）

1. **Independent context**：本審查以新的 agy conversation（`--new-project`）啟動；bounded pack 只提供契約、受審 subject、worklog 與 run record 的路徑與識別，未提供任何結論。
2. **Verifiable binding**：agy 為 Bindings m8／m9 下的 preferred `primary_reviewer`（run record 事件 30、376）。本派工的 session 層級 binding 證據（stream-json `init`、`--log-file` 與存取紀錄）由派工者於本審查回報後依 Bindings §3.3 (3) 核對並記入 run record（事件 376 後續），**本審查者記為 NOT VERIFIED（待派工者核對）**。
3. **Autonomous access**：本審查者直接在專用 worktree 內自行讀取原始碼、測試、契約紀錄與 run record，並自行執行 targeted pytest 與獨立突變測試，未以 Executor 的敘述作為證據。
4. **Self-written record**：本 record 由本審查者直接寫入 `docs/governance/records/audit/20261204-ing-seed-fix-c1-r1.md`，未修改 worktree 內任何其他檔案。

### (b) Model diversity

- **Executor**（`gov-executor`，run record 事件 375、376）：worklog §2 自述 model 為 `claude-opus-5-5`；Executor 的 binding 核對由派工者另行記錄於 run record，不在本審查範圍內。
- **Primary Independent Reviewer**（`primary_reviewer`，agy，run record 事件 376）：agy `Gemini 4 Neon (Medium)`；binding 證據待派工者依 Bindings §3.3 (3) 核對。
- 因雙方之 binding 證據均非本審查者於本 session 核實，故 **no model diversity claim**（不主張 model diversity，待派工者於 run record 完成雙方 binding 核對）。

## 2. 審查範圍與執行之檢查

### 2.1 讀取的檔案（worktree 內追蹤檔，未接觸 `data/`、`.env` 或 worktree 外路徑）

- 契約與治理：`docs/governance/records/decisions/decision-20261204-ing-seed-qda.md`、`docs/governance/records/decisions/derivation-spec-ing.md`（§12–§20）、`docs/governance/records/decisions/decision-20261117-high-risk-categories.md`（全文）、`docs/governance/project-bindings.md`（m9 §0–§3.7）、`.claude/agents/gov-primary-reviewer.md`。
- 執行與派工紀錄：`docs/governance/records/worklog/20261204-ing-seed-fix.md`、`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 373–376 及相關段）。
- 受審程式與測試：`src/moto_copilot/history/ledger.py`（L300–L365）、`src/moto_copilot/history/store.py`（L1–L100、L540–L680）、`src/moto_copilot/history/__main__.py`（L1–L54）、`tests/test_history_ledger.py`（L440–L601）、`tests/test_history_seed.py`（L1–L561）。

### 2.2 自行執行的指令與結果

因 agy 沙箱內預設 `.venv/tmp` 曾發生 `PermissionError`，以下所有 pytest 均依工具說明在前景執行並加上 `-p no:cacheprovider --basetemp=<agy scratch 下的新目錄>`。未執行完整 pytest（因過往 agy 沙箱執行完整套件曾停滯，AC(10) 由派工者於乾淨 worktree 執行並記入 run record 事件 376）。

| 檢查 | 指令 | 結果 |
| --- | --- | --- |
| Targeted pytest（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\pt1 tests/test_history_ledger.py tests/test_history_seed.py tests/test_history_store.py tests/test_history_reading.py` | exit 0；**`318 passed in 13.61s`** |
| Targeted pytest（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>\pt2 tests/test_history_ledger.py tests/test_history_seed.py tests/test_history_store.py tests/test_history_reading.py` | exit 0；**`318 passed in 9.94s`**（0 skipped、0 xfailed、0 xpassed） |
| 檢查 `xfail`／`skip` 標記 | `Select-String -Path 'tests/test_history_ledger.py','tests/test_history_seed.py','tests/test_history_store.py','tests/test_history_reading.py' -Pattern 'xfail\|skip\|skipif'` | 僅命中領域欄位／註解（`skipped`、`skipped_reserved`、`skip = ("pace_version", "built_at")`），**無任何 `pytest.mark.xfail`、`skip` 或 `skipif` 標記** |
| 檢查 `role_status` 與 `SEED_REFUSALS` 出現位置 | `Select-String -Path 'src/moto_copilot/history/ledger.py','src/moto_copilot/history/store.py','src/moto_copilot/history/__main__.py','tests/test_history_ledger.py','tests/test_history_seed.py' -Pattern 'role_status\|SEED_REFUSALS'` | `SEED_REFUSALS` 維持 7 個常數不變（`store.py:75-76`）；`ledger.py` 與 `store.py` 各自僅於 `seed_state`／`seed_store` 判定 `role_status` |
| Git 歷史／diff／`git ls-files` | `git log -n 8 --oneline --stat`、`git diff --stat 5a09dd9..0731ca9` | exit 1：`fatal: not a git repository: D:/nchu/2026/AIoT/git_repository/moto-touring-copilot/.git/worktrees/agseedfix`（worktree `.git` 指向沙箱外主 repo）。列為 **NOT VERIFIED**（交派工者核對） |

### 2.3 獨立突變測試（於 agy scratch 目錄內的獨立副本，設定 `PYTHONPATH=<copy>\src` 並先核對 `moto_copilot.history.store.__file__` 指向副本；執行後已刪除副本）

執行指令：`python <scratch>\run_mutations.py`（內部對 `tests/test_history_ledger.py tests/test_history_seed.py` 執行 `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>\mut_tmp\<tag> --tb=no -rf`）。

| 編號 | 突變內容 | 結果 | 判定 |
| --- | --- | --- | --- |
| CONTROL | 無突變（受審程式碼本身） | `206 passed in 3.49s`（rc=0） | 對照組通過 |
| MU-1 | `seed_state` 與 `seed_store` 改回 `!= "confirmed"`（對應 M-a） | `8 failed, 198 passed`（rc=1） | KILLED |
| MU-2 | `seed_state` 與 `seed_store` 移除 `role_status` 判定（對應 M-b） | `57 failed, 149 passed`（rc=1） | KILLED |
| MU-3 | `seed_state` 與 `seed_store` 不做 `strip()`／`casefold()`，僅比較 `status == "provisional"`（對應 M-c） | `19 failed, 187 passed`（rc=1） | KILLED |
| MU-4 | `seed_state` 與 `seed_store` 接受非字串（`isinstance(status, str) and ...`）（對應 M-d） | `30 failed, 176 passed`（rc=1） | KILLED |
| MU-5 | `seed_state` 與 `seed_store` 只對 `pace` 項目判定（對應 M-e） | `38 failed, 168 passed`（rc=1） | KILLED |
| MU-6 | 只改 `seed_store`，`seed_state` 維持 `!= "confirmed"`（對應 M-f） | `8 failed, 198 passed`（rc=1，含 AC(3) 的 seed 測試） | KILLED |
| MU-7 | 將 `seed_store` 的 `role_status` 判定移至 `_load_reserved_hashes` 之後 | `27 failed, 179 passed`（rc=1，全部 27 個 AC(4) 測試失敗） | KILLED |
| MU-8 | 將 `seed_store` 的 `role_status` 判定移至 `check_pace_entries`（列出 GPX 資料夾）之後 | `29 failed, 177 passed`（rc=1，AC(4) 與既有 `test_ac10` 失敗） | KILLED |
| MU-9 | 將 `seed_store` 的 `_require_empty_folder` 移至 `role_status` 判定之後 | `1 failed, 205 passed`（rc=1，`test_cl_ing_12_the_order_of_the_checks_is_unchanged` 失敗） | KILLED |

9 項突變全數被殺，沒有倖存者。

## 3. 逐項 AC 與 H-2／H-3 核對（`decision-20261204-ing-seed-qda.md` §2、§3）

| 項目 | 核對結果 | 證據 |
| --- | --- | --- |
| CL-ING-12 判準與一致性 | **PASS** | `src/moto_copilot/history/ledger.py:354-357` 與 `src/moto_copilot/history/store.py:636-640` 均為 `if "role_status" in ...: status = ...; if not isinstance(status, str) or status.strip().casefold() == "provisional": raise ...("role_status")`。`SEED_REFUSALS`（`store.py:75-76`）與 `RULES`（`ledger.py:62`）維持不變 |
| AC(1) `seed_state` 接受 | **PASS** | `tests/test_history_ledger.py:485-524`：`test_seed_accepts_any_role_status_text_other_than_provisional`（7 參數：`no-key`、`confirmed`、`empty`、`proposed`、`Confirmed`、`synthetic-a`、`synthetic-b`，涵蓋 `pace` 與非 `pace` 項目，核對角色對應、排序、`pace_version is None`）與 `test_seed_accepts_two_different_free_texts_in_one_list` |
| AC(2) `seed_state` 拒絕 | **PASS** | `tests/test_history_ledger.py:490-492, 526-535`：`test_seed_refuses_a_provisional_or_non_text_role_status`（9 值：`provisional`、`Provisional`、`PROVISIONAL`、`" provisional\n"`、`None`、`0`、`True`、`[]`、`{}` × 3 角色 `pace`／`holdout`／`other-role`＝27 案例，`StoreFormatError` 且 `rule == "role_status"`） |
| AC(3) `seed_store` 接受真實形狀合成對照表 | **PASS** | `tests/test_history_seed.py:280, 312-351`：`test_cl_ing_12_a_real_shape_manifest_with_free_text_role_status_seeds`（每項皆有 `role_status`、兩種 `synthetic…` 字串、無 `confirmed`／`provisional`；核對 `user-01`、角色對應、`StoreStatus(pace=3, holdout=2, excluded=2, unknown_hash=0)`、`Touches` 確認非 `pace` 未開啟／stat／短檔名、正向對照確認 `pace` 已開啟且 GPX 資料夾已列出）與 `test_cl_ing_12_the_command_seeds_a_real_shape_manifest_and_prints_counts_only`（`main` exit 0、標準輸出只有計數、`_scan` 通過） |
| AC(4) `seed_store` 拒絕且未觸碰任何檔案或資料夾 | **PASS** | `tests/test_history_seed.py:281-310, 353-376`：`test_cl_ing_12_a_provisional_or_non_text_role_status_refuses_before_any_file_is_touched`（9 值 × 3 角色＝27 案例，`SeedRefused("role_status")`、`__cause__ is None`；`Touches` 確認無 GPX 被開啟／stat／短檔名、保留雜湊檔未開啟；`Listings` audit hook 監看 `os.listdir`／`os.scandir` 確認 GPX 資料夾未列出；保存區仍為空）與 `test_cl_ing_12_the_command_refuses_a_provisional_role_status_with_exit_code_2`（exit 2、`refused: role_status`、`_scan` 通過）。並由 MU-7、MU-8 獨立驗證監看有效 |
| AC(5) 判定順序不變 | **PASS** | `src/moto_copilot/history/store.py:628-647`（`_require_empty_folder` → `load_manifest` → `role_status` → `_load_reserved_hashes` → `select_pace_trips`／`check_pace_entries`）與 `tests/test_history_seed.py:378-390`（`test_cl_ing_12_the_order_of_the_checks_is_unchanged`），並由 MU-7、MU-8、MU-9 驗證 |
| AC(6) 既有測試與修改斷言紀錄 | **PASS（git diff 部分 NOT VERIFIED）** | Targeted 4 檔 `318 passed`（0 skip/xfail）；worklog §3.3 逐項列出唯一移除並取代的既有斷言（`tests/test_history_ledger.py::test_seed_refuses_a_role_status_other_than_confirmed`）與理由。`tests/test_history_seed.py:263-272` 的 `test_ac10_a_role_status_other_than_confirmed_refuses` 內容為 `provisional`，在 CL-ING-12 下仍正確且未改動（Executor C-2 屬語義過時名稱，不違反 AC(6)）。是否無其他既有測試被改動，因沙箱無法執行 `git diff` 記為 NOT VERIFIED（交派工者） |
| AC(7) 突變測試 | **PASS** | 見第 2.3 節：MU-1～MU-9（涵蓋契約 M-a～M-f 及 3 項順序突變）全數 KILLED |
| AC(8) git diff 範圍與私有資料 gate | **NOT VERIFIED（交派工者）** | 本 worktree 沙箱無法執行 `git`（見第 2.2 節與第 5 節）。Executor C-1 指出 `0e2b770` 與 `4b81778` 之間有派工者 run record commit `5a09dd9`，派工者應以 `5a09dd9..2405ab4` 核對受審變更只含 4 檔與 worklog、受保護路徑未修改，且 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0 |
| AC(9) Targeted pytest | **PASS（`test_ing_integration.py` 由派工者涵蓋）** | 本審查執行 4 檔 `318 passed`；`tests/test_ing_integration.py`（含 AppTest）未在 agy 沙箱執行，已涵蓋於派工者於乾淨 worktree `2405ab4` 執行的完整 pytest（run record 事件 376：`17146 passed`） |
| AC(10) 完整 pytest | **由派工者提供** | 本審查未執行完整 pytest（依工具限制，過往 agy 沙箱執行完整套件曾停滯）。run record 事件 376 記載派工者於乾淨 worktree（`2405ab4`，Python 3.11.2，無 `data/`／`.env`、不含 CONF-5 未提交變更）執行完整 pytest：exit 0，**`17146 passed`（975 秒）** |
| 用語要求（契約 §3） | **PASS** | `ledger.py:344-346` 與 `store.py:612-614` 之 docstring 均明寫 `role_status` 不是角色已確認的證據（由呼叫者以對照表雜湊綁定），未有「已驗證」等超出證據之宣稱 |
| H-2 最低核對（`decision-20261117-high-risk-categories.md` §5） | **PASS（git／真實資料部分 NOT VERIFIED）** | 判定 fail closed，拒絕時不開啟任何 GPX 或保留雜湊檔、不列出 GPX 資料夾、不寫入保存區（`store.py:628-647`、`tests/test_history_seed.py:353-376`、MU-7、MU-8）；測試全數使用 `tmp_path` 與 `history_synthetic.py` 合成資料，合成 `role_status` 均以 `synthetic` 開頭（`test_history_ledger.py:486-487`、`test_history_seed.py:280`）。`git ls-files` 檢查交派工者；真實私有對照表之執行結果記為 NOT VERIFIED |
| H-3 最低核對（`decision-20261117-high-risk-categories.md` §5） | **PASS** | 非 `pace`／`holdout` 項目在 `seed_store` 中從未被開啟、stat 或雜湊（`store.py:641-669`、`test_history_seed.py:190-200, 324-341, 353-367`）；worklog 之狀態陳述誠實（AC(10) 標記 NOT RUN，並由事件 376 補齊）；用語規則皆符合 |

## 4. Findings

**無 blocking findings，亦無 non-blocking findings。**

備註（對 Executor Concerns 的確認，非 finding）：
- **C-1**：run record commit `5a09dd9` 介於派工基線 `0e2b770` 與程式 commit `4b81778` 之間；此為派工紀錄提交所致，非程式缺陷，由派工者以 `5a09dd9..2405ab4` 核對 AC(8)。
- **C-2**：`tests/test_history_seed.py:263` 的既有測試名稱 `test_ac10_a_role_status_other_than_confirmed_refuses` 在 CL-ING-12 後字面語義過時，但測試本體測的是 `provisional`（仍符合契約），維持未修改符合 AC(6) 之最小變更要求。

## 5. NOT VERIFIED 項目

| # | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-1 | 本次 agy R1 派工（及 Executor）的 binding 證據核對 | Bindings §3.3 (3) 規定由派工者於本審查回報後核對 stream-json、`--log-file` 與存取紀錄並記入 run record | 派工者（Orchestrator） |
| NV-2 | AC(8) 之 git 檢查（`git diff --name-only 5a09dd9..2405ab4` 只含 4 檔與 worklog、受保護路徑未變更、既有測試除 worklog §3.3 所列外未修改、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0） | Worktree `.git` 指標位於 agy 沙箱外路徑（`D:/nchu/.../.git/worktrees/agseedfix`），沙箱內執行 `git` 回傳 `fatal: not a git repository` | 派工者（Orchestrator，run record 事件 376 已載明由派工者補核） |
| NV-3 | AC(10) 完整 pytest 與 `tests/test_ing_integration.py` 於本審查者端的直接執行 | 依過往 agy 沙箱限制（Run 6 事件 35、Run 7 事件 23）未在 agy 沙箱跑完整套件；已由派工者於乾淨 worktree `2405ab4` 執行並取得 `17146 passed`（run record 事件 376） | 派工者（Orchestrator，已完成並記入事件 376） |
| NV-4 | `seed_store` 在真實私有對照表（`data/private/e1_freeze/trip_manifest_e1.json`）與真實 GPX 上的行為 | 本 worktree 不含 `data/`，且本審查者無 RB-7 私有資料授權；屬後續 W-ING-SEED cycle 2（D-46、D-47）之範圍 | acceptor（RB-7；既有授權見 D-46、D-47） |

Verdict: PASS
