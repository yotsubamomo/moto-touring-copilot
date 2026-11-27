# Audit record — Issue #58（E2-9）R1 Independent Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md` §6.0 共通規則、§14 CL-E2-24 (1)–(3)（commit `047068b`）、CL-E2-11 (c)、CL-E2-21；EA-3、RN-6）→ GitHub Issue #58（body UTF-8 SHA-256 `79fd3f8a1f032c46f9ba947b1a0eaf52b2fad610c5b0c527926c25bf184cf51d`，與 run record §4 一致）；背景：`decision-20261128-w-pln-live.md` §12；前例：E2-7（#53）K-1（`worklog/issue-53.md`、`audit/issue-53-c1-r1.md`）；高風險判定：`decision-20261117-high-risk-categories.md` §3–§5 |
| 受審 subject | detached HEAD `544b148f1f18a51ff5b0fa67324609b37719eacf`（worktree `ag58r1`）；BASE `905bd75`。本票受審實作 commit：`ee0e70cdf28347c3645e84939e70e788bc5fd743`（僅觸及 `experiments/e2/runner.py` 與 `tests/test_e2_runner.py`）；worklog commit：`3bcc7b6355c26c5221f12afbeab5b168525f8471`（僅新增 `docs/governance/records/worklog/issue-58.md`）。同區間其餘並行 commits（SRC-3 #57 `4f9a82f`/`8bfb41b`、DA `384a7ee`、W-PLN-LIVE-RUN `20b8570`、run record commits 等）不在本審查範圍 |
| Audit 種類與輪次 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 審查角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 派工來源 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 130 |
| 日期 | 2026-11-28 |
| 高風險類別 | **H-3**（Runner 與結果的分類，判定 3.3 第 2 項）、**H-4**（停止與不停止的判定，判定 3.4 第 1 項） |

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項性質

1. **全新對話（Fresh context）**：本審查為以 `--new-project` 啟動的全新 agy 對話，無前序 session 對話歷史。
2. **獨立工作目錄（Isolated workspace）**：於專用 git worktree `ag58r1`（detached HEAD `544b148`）內執行，worktree 內無 `data/` 與 `.env`，未讀取或搜尋 worktree 外任何專案路徑（僅使用 agy 自身 conversation scratch 目錄存放 pytest `--basetemp` 與獨立突變腳本之暫存複本）。
3. **獨立查證（Independent verification）**：直接閱讀受審 diff、原始碼、產品 `planner/run.py` 與 `planner/understand.py`、新增測試與契約文件，自行執行目標測試、雜湊與 FM-6 核對、`-I` 全新匯入檢查、私有資料閘門及 7 項獨立突變測試，未將 Executor 的 worklog 結論當作證據。
4. **角色分離與 binding 證據**：本審查以 `primary_reviewer` 執行；依 Bindings m8（run record 事件 30），agy 為偏好之 `primary_reviewer`。本次派工（run record 事件 130）的 session-level binding 證據由派工者於審查返回後依 Bindings §3.3 (3) 核對並記入 run record（本審查者記為 **NOT VERIFIED**，待派工者核對）。

### (b) Model diversity

- **Executor**：`claude-opus-5-5`（`high`），依 `run-20261127-oc1-run7.md` 事件 125、130（agentId `a34be6df5654aa7d1`；Executor 之正式 binding 核對由派工者於本次派工後記入 run record，屬本審查範圍外）。
- **Primary Independent Reviewer**：agy（Gemini 4 Neon (Medium)）。
- **判定**：跨模型多樣性成立（Claude Opus 5.5 vs. Gemini 4 Neon (Medium)；本審查者自身之 binding 證據待派工者於 run record 確認）。

---

## 2. 審查範圍與實際執行的檢查

本審查檢視受審 commit `ee0e70c` 修改的兩個檔案（`experiments/e2/runner.py` 與 `tests/test_e2_runner.py`）及其與產品 `src/moto_copilot/planner/run.py`、`src/moto_copilot/planner/understand.py` 之介面。未存取網路、GitHub、`data/` 或 `.env`，未執行 `experiments/` 下任何腳本；所有測試皆以合成資料與腳本化回覆執行，**不代表 E2 實驗結果**。

### 2.1 靜態、範圍、雜湊、匯入與私有資料檢查

| 檢查項目 | 指令摘要 | 結果 |
| --- | --- | --- |
| HEAD 與受審 commits 隔離 | `git rev-parse HEAD`、`git show --name-only --stat ee0e70c`、`git show --name-only --stat 3bcc7b6`、`git rev-parse ee0e70c^` | HEAD `544b148`；`ee0e70c`（parent `20b8570`）僅含 `experiments/e2/runner.py`、`tests/test_e2_runner.py`；`3bcc7b6` 僅含 `docs/governance/records/worklog/issue-58.md`（符合 §6.0 E-8） |
| 排除檔案未變更 | `git diff 905bd75..544b148 -- experiments/e2/run_e2.py experiments/e2/oracle.py experiments/e2/metrics.py experiments/e2/report.py` | 空 diff（0 變更） |
| `runner.py` 完整 diff | `git diff 905bd75..ee0e70c -- experiments/e2/runner.py` | 僅模組說明投影表、`GroupOutcome` 與 `project_a3` 說明、新增私有函式 `_un5_not_in_gazetteer`（L658–672）與 `project_a3` 的 `if kind == "route_error":` 分支（L705–709）；無其他行為修改 |
| 兩個 `prompts.py` 位元不變 | `Get-FileHash -Algorithm SHA256 experiments/e2/prompts.py, src/moto_copilot/planner/llm/prompts.py` | `experiments/e2/prompts.py`: `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`；`src/moto_copilot/planner/llm/prompts.py`: `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`（完全相符） |
| FM-6 與 E1 凍結不變 | `contracts.freeze_manifest.code_fingerprint`、`rule_t_file_sha256`、`manifest_violations` 比對 `experiments/freeze/FM-20261120-01.json` | `code_fp_match: True`（16 檔完全相符）；`e1_plan_match: True`；`fm_sha256: 5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`；`violations: []` |
| `-I` 全新匯入閉包 | `python -I -c "import sys; sys.path.insert(0, 'src'); sys.path.insert(0, 'experiments/e2'); import runner; ..."` | `bad_modules: []`（未載入 `anthropic`、`httpx`、`urllib3`、`requests`、`aiohttp`、`http`） |
| Private-data gate | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 0 筆（空輸出） |
| xfail／skip 標記檢查 | `(Select-String -Path tests/test_e2_runner.py -Pattern "xfail\|skip" \| Measure-Object).Count` | `0` |

### 2.2 目標測試

依派工 tool-use notes，pytest 一律於前景執行並傳入 `-p no:cacheprovider --basetemp=<agy scratch 目錄>`，且不在 agy sandbox 執行完整測試套件（見第 6 節 NV-2）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=.../scratch/pt_q tests/test_e2_runner.py` | **`159 passed in 38.85s`**（exit 0） |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=.../scratch/pt_rxx tests/test_e2_runner.py` | **`159 passed in 38.33s`**（exit 0，無 xfail／xpass／skip） |

### 2.3 獨立突變測試（7 項）

於 agy 自身 scratch 目錄建立 `experiments/e2/` 隔離複本（不修改 worktree 任何檔案），以 `PYTHONPATH=<worktree>/src` 對 `runner.py` 逐一植入突變並執行 `python -m pytest -x -q -p no:cacheprovider -k e2_9 test_e2_runner.py`（事後清除暫存複本）：

| ID | 類別 | 突變目標與內容 | 結果（第一個失敗的測試） |
| --- | --- | --- | --- |
| M0 | 對照 | 未突變之 `runner.py` | **PASS**（`33 passed, 126 deselected in 6.16s`） |
| M1 | H-4 | `project_a3` 讓 `not_in_gazetteer` 仍停止（`if _un5_not_in_gazetteer(result):` → `if False:`） | **KILLED**（rc=1，`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[unresolved_name]`） |
| M2 | H-4 | `project_a3` 讓所有 `route_error` 都成為 `no_answer`（`if _un5_not_in_gazetteer(result):` → `if True:`） | **KILLED**（rc=1，`test_e2_9_ac2_every_other_route_error_code_stops[routing_unavailable-None-unresolved_name]`） |
| M3 | H-3 | 拿掉 `notes["product_outcome"] = "a3_not_in_gazetteer"` | **KILLED**（rc=1，`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[unresolved_name]`） |
| M4 | H-3 | `no_answer_kind` 改為 `"evaluation_failure"` | **KILLED**（rc=1，`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[unresolved_name]`） |
| M5 | H-4 | 忽略 UN-5 條件（`_un5_not_in_gazetteer` 只看 `code == "not_in_gazetteer"`，恆回 `True`） | **KILLED**（rc=1，`test_e2_9_ac2_a_not_in_gazetteer_that_is_not_un5_stops`） |
| M6 | H-4 | 忽略 `destination is None`（僅檢查 `len(unresolved) > 0`） | **KILLED**（rc=1，`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[no_destination]`） |
| M7 | H-4 | 讀不到紀錄時 fail open（`except (KeyError, TypeError): return True`） | **KILLED**（rc=1，`test_e2_9_ac2_a_route_error_that_cannot_be_read_stops[no_record]`） |

**摘要：7/7 KILLED。**

---

## 3. AC (i)–(iii) 與排除項逐條核對

| 項目 | 契約要求（CL-E2-24 (2)–(3)、CL-E2-11 (c)、EA-3、RN-6） | 程式碼與測試證據 | 判定 |
| --- | --- | --- | --- |
| **AC (i)** | A3 來自 UN-5 的 `route_error`（代碼 `not_in_gazetteer`）產生 `outcome = no_answer`、`no_answer_kind = invalid_output`、欄位依 CL-E2-11 (c) 全空且通過 `oracle.ea1_violations`；留存紀錄保留 `product_outcome = a3_not_in_gazetteer`；執行不停止 | `runner.py` L658–672（`_un5_not_in_gazetteer` 精確對應 `src/moto_copilot/planner/understand.py` L401 的 UN-5 條件：`output.unresolved_names or destination is None`，並由 `planner/run.py` L594–597 產出 `code="not_in_gazetteer"`）、L705–708（設定 `notes["product_outcome"] = "a3_not_in_gazetteer"` 並回傳 `_a3_answer(question_id, "no_answer", "invalid_output")`）、L606–613（15 鍵空欄位）、L815–816（`GroupOutcome.product_outcome`）、L898–899（留存前呼叫 `oracle.ea1_violations`）、L912–919（寫入 `product_outcome` 與 `trace.outcome`）。測試：`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[2]`（涵蓋 `unresolved_name` 與 `no_destination`，以 `assert_empty` L1052–1061 呼叫 `oracle.ea1_violations`）、`test_e2_9_ac1_the_projection_of_not_in_gazetteer_keeps_the_real_outcome`、`test_e2_9_ac1_a_not_in_gazetteer_reading_does_not_stop_the_run`（完整 12 題合成流程通過 `oracle` 與 `report`，無 `stop-*` 檔）；突變 M1、M3、M4、M6 KILLED | **PASS** |
| **AC (ii)** | 其他所有路線錯誤代碼、無法讀取的紀錄、以及非來自 UN-5 的 `not_in_gazetteer` 仍以凍結缺陷停止（EA-3、RN-6） | `runner.py` L664–672（缺鍵、型別錯誤、`code != "not_in_gazetteer"`、`unresolved` 非 `list`、或 `len(unresolved) == 0 and destination is not None` 一律回傳 `False`）、L709（`raise _Stop("a3_route_error")`）、L900–910（映至 `metrics_stop_reason` `"frozen_defect"`、寫出 `stop-<qid>-A3.json` 並中斷迴圈）。測試：`test_e2_9_the_other_route_error_codes_are_the_five_of_spec_001`、`test_e2_9_ac2_every_other_route_error_code_stops[12]`、`test_e2_9_ac2_a_route_error_that_cannot_be_read_stops[6]`、`test_e2_9_ac2_a_not_in_gazetteer_that_is_not_un5_stops`、`test_e2_9_ac2_another_route_error_of_the_product_stops_the_run[7]`（經 `planner/run.py` `_resolve` L430–449 涵蓋其他五碼含兩種 `target_gpx_not_round_trip` 及 resolver 的 `not_in_gazetteer`）、`test_e2_9_ac2_the_product_route_error_of_a_resolver_exception_still_stops`；突變 M2、M5、M7 KILLED | **PASS** |
| **AC (iii)** | pytest 通過、FM-6 不觸及、兩個 `prompts.py` 位元不變 | 目標測試 `tests/test_e2_runner.py` 兩輪各 `159 passed`（0 xfail/skip；完整套件見 NV-2）；FM-6 16 檔指紋與 E1 計畫雜湊完全相符、`manifest_violations == []`；兩個 `prompts.py` SHA-256 與派工值位元一致，並有 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 驗證 | **PASS** |
| **排除項** | `runner.py` 無其他行為修改；`run_e2.py`、`oracle.py`、`metrics.py`、`report.py` 不變 | 完整檢閱 `git diff 905bd75..ee0e70c -- experiments/e2/runner.py` 確認僅有 CL-E2-24 (2) 之區分與對應說明更新；其餘四檔 `git diff 905bd75..544b148` 為空 | **PASS** |

---

## 4. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-3（Runner 與結果的分類；實驗與宣稱的誠信）**：
  - 分類準確：僅 UN-5 的 `not_in_gazetteer` 記為 `no_answer`／`invalid_output`（欄位全空，通過 `oracle.ea1_violations`），真實產品結果以 `product_outcome = "a3_not_in_gazetteer"` 與 `trace.outcome` 完整留存（M3、M4 KILLED），可供未來 W-E2-RUN 另列計數且不掩蓋為其他失敗類型。
  - 誠信與用語（E-7）：diff 與測試均僅使用合成資料與腳本化回覆（`NOT_IN_VOCABULARY = "這段路線"` 取自合成題目文字，無真實地點、座標或私有資料）；未將任何合成或腳本化結果稱為 E2 結果；未把 `ETA_safe` 稱為 P90 或百分位數；`test_e7_the_module_texts_follow_the_wording_rules` 維持通過。
  - FM-6 與 E1 凍結未觸及，無凍結前開啟保留行程的路徑。
- **H-4（停止與不停止的判定；決策關卡的 fail-closed 語義）**：
  - 放寬停止條件僅限於明確可驗證之 UN-5 `not_in_gazetteer`（`code == "not_in_gazetteer"` 且 `unresolved` 非空或 `destination is None`）。
  - 任何其他 `route_error` 代碼、缺鍵／空值／型別異常之不可讀紀錄、或非 UN-5 來源（resolver 產生）之 `not_in_gazetteer`，皆維持 fail-closed 並以 `a3_route_error`（`frozen_defect`）停止執行（M2、M5、M7 KILLED）。
  - 既有停止條件（`privacy_block`、基礎設施失敗、`FormBlocked`、RN-5 目錄不符等）均未改動，既有 126 個測試維持全數通過。

---

## 5. Executor Concerns（worklog `issue-58.md` §10）判定

| Concern | 判定 | 依據與說明 |
| --- | --- | --- |
| **C-1**（D-58-2：除了代碼 `not_in_gazetteer` 外，另檢查 UN-5 條件） | **Within contract**（非缺陷，無須 route 至 DA） | CL-E2-24 (2) 明確界定不停止的對象為「`route_error` 而代碼是 `not_in_gazetteer`（UNDERSTAND 回報了詞彙表以外的名稱或沒有目的地，UN-5）」，並將 resolver 造成的路線錯誤保留為凍結缺陷。`_un5_not_in_gazetteer` 檢查 `len(unresolved) > 0 or destination is None`，與 `src/moto_copilot/planner/understand.py` L401 的 UN-5 條件完全一致。在 E2 可到達的輸入中，`_FrozenResolver`（`runner.py` L582–593）永不回傳 `RouteFailure`，因此與「只看代碼」對可到達輸入結果完全相同；對不可到達之 resolver 錯誤或結構損毀紀錄則採 fail-closed（H-4），符合契約精神。 |
| **C-2**（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 固定兩個 `prompts.py` 之 SHA-256） | **Within contract**（資訊項，非缺陷，無須 route 至 DA） | E2-9 AC (iii) 明確要求兩個 `prompts.py` 不變，且 CL-E2-16 (2) 規定兩檔自 12/5 第一階段凍結後不得變更。於測試中以 `rule_t_file_sha256` 鎖定雜湊為 AC (iii) 提供可執行證據；若未來 DA 於 12/5 前核准修改提示，該未來 work item 連同更新此測試即可。 |
| **C-3**（離線未由 GitHub 讀回 Issue #58 內文） | **Within contract**（資訊項） | 符合派工禁止網路與 GitHub 之限制；本次派工所附 Issue #58 原文 UTF-8 SHA-256 `79fd3f8a…f51d` 已與 `run-20261127-oc1-run7.md` §4 L186 核對一致。 |

---

## 6. Findings

- **Blocking findings**：**0**。
- **Non-blocking findings**：**0**。

---

## 7. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required authority |
| --- | --- | --- | --- |
| NV-1 | 本次 agy R1 派工（事件 130）之 session-level binding 證據 | 依 Bindings §3.3 (3) 與派工指示，由派工者於審查返回後核對 log 並記入 run record | Orchestrator（派工者） |
| NV-2 | 完整測試套件（`python -m pytest -q`） | 依派工 tool-use notes，完整套件於 agy sandbox 會停滯，故本審查僅執行目標測試 `tests/test_e2_runner.py`（159 passed），完整套件證據由派工者另行提供於 run record | Orchestrator（派工者） |
| NV-3 | 真實私有騎乘資料、真實路線快照、真實預報與真實 Anthropic API 執行之行為 | 本 worktree 無 `data/` 與 `.env`，禁止網路與真實 API 呼叫；W-E2-PILOT 與 W-E2-RUN 屬後續工作 | acceptor（RB-3、RB-4、RB-7、OC-1 §4.2） |

Verdict: PASS
