# Worklog — Issue #58（E2-9）：A3 的 `not_in_gazetteer` 記為 `no_answer`（`experiments/e2/runner.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | E2-9（GitHub Issue #58），SPEC-E2 v1 第 14 節 CL-E2-24 (3) 新增的 Ticket，cycle 1 |
| Lane | Formal（SPEC-E2 v1；OC-1 第七個 Formal run） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 125 是本次派工；Bindings m9 的並行度 2，SRC-3（#57）的 Executor 同時在同一 checkout 工作。本 Executor 沒有修改、沒有 stage run record、decision records 或 SRC-3 的檔） |
| 高風險類別 | **H-3**（Runner 與結果的分類，判定 3.3 第 2 項）、**H-4**（停止與不停止的判定，判定 3.4 第 1 項） |
| 狀態 | cycle 1：**DONE_WITH_CONCERNS**（第 10 節；沒有阻擋，C-1 給 Reviewer／DA 知悉） |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `905bd75`。工作期間其他角色在同一 checkout 加了 `4f9a82f`～`20b8570`（SRC-3 的實作與 worklog、DA 的 `derivation-spec-src.md`、run record、W-PLN-LIVE-RUN 的 audit record；與本 Ticket 的檔不重疊）。實作 commit 的 parent 是 `20b8570`。`git status --short` 另有未追蹤的 `docs/review/ui-delta-review-20261120.zip` 與 `experiments/cwa_probe/`（都不是本 Executor 的，不 stage） |
| 受審 subject | 實作 commit **`ee0e70c`**；本 worklog 在之後的 record-only commit |
| 日期 | 2026-11-28（本機時間 `+08:00`） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-E2 v1 → Issue #58。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show 905bd75:<path> \| sha256sum`，LF） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| Spec | SPEC-E2 v1，`docs/governance/records/decisions/derivation-spec-e2.md`（最後修改 commit `047068b`，含 CL-E2-24；`905bd75`～`20b8570` 之間沒有變更） | `72b85ce504d1c57993901b822231aa208be28a323064b6a4e88352f0ef5ca5d5` |
| 背景 | `docs/governance/records/decisions/decision-20261128-w-pln-live.md` 第 12 節（F-L1～F-L5 與裁決） | `e166fd8fbab577de2e0c9600ca923834e8dccd4972a175e6f48554d811bf7902` |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8` |
| 前例 | E2-7（#53）worklog `issue-53.md`（第 13 節 K-1）、audit `issue-53-c1-r1.md` | `f0a4e3a0…2dad`、`187e5c21…cc32` |
| Ticket | GitHub Issue #58：SPEC-E2 §6.0＋CL-E2-24 (3)＋引用行 | Body UTF-8 SHA-256 `79fd3f8a1f032c46f9ba947b1a0eaf52b2fad610c5b0c527926c25bf184cf51d`（派工所記）。**本 Executor 沒有讀取 Issue**（派工禁止網路與 GitHub），以 SPEC-E2 §6.0 與第 14 節 CL-E2-24 的原文工作 |

適用的契約內容：CL-E2-24 (1)～(3)（(2) 是行為，(3) 是 Ticket：範圍、AC (i)～(iii)、排除、無依賴、H-3、H-4）；CL-E2-21（同一原則的前例）；CL-E2-11 (c)（`no_answer` 的欄位）；EA-3、RN-6（其他路線錯誤仍停止）；§6.0 的禁令、不得修改、FM-6、E-1～E-8。

**派工的追加限制**：只修改 `experiments/e2/runner.py`（只有 CL-E2-24 (2) 的區分）、`tests/test_e2_runner.py`（或新的 `tests/test_e2_runner_gazetteer.py`）與本 worklog；兩個 `prompts.py`、`run_e2.py`、`oracle.py`、`metrics.py`、`report.py`、`experiments/e2/` 的其他檔、`src/`、`app/`、FM-6、其他測試與 fixture、`DESIGN.md`、`README.md`、`docs/`（本 worklog 除外）位元不變；只用合成資料；沒有網路、API、LLM 呼叫與支出；以 `git commit --only` 只 commit 自己的檔；實作與 worklog 分開 commit；不 push。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `a34be6df5654aa7d1`（`agent-a34be6df5654aa7d1.meta.json`：`agentType` 是 `gov-executor`，`model` 是 `claude-opus-5-5`，description「Executor: E2-9 (#58)」）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，在寫本 worklog 時（實作 commit 之後）觀測到 {(`claude-opus-5-5`, `high`): 112 則}，只有一個元素，等於事件 125 的 mapping（`claude-opus-5-5`／`high`）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent。
- Escalation／替代：沒有。
- 工作中收到的指示：沒有。

## 3. 範圍與排除

**修改**：

- `experiments/e2/runner.py`：新增私有函式 `_un5_not_in_gazetteer`；`project_a3` 的 `route_error` 分支依它區分；模組說明的投影表、`GroupOutcome` 與 `project_a3` 的說明各加上 CL-E2-24。沒有其他行為的修改（第 8.4 節）。
- `tests/test_e2_runner.py`：只在檔尾新增一節（10 個測試函式，collect 為 **33 個測試**）；既有的 126 個測試沒有修改。選擇在原檔新增而不是新檔，是為了沿用同一個合成世界與腳本化的 transport（新檔需要匯入測試模組的 fixture）。

**沒有新增 fixture 檔**：測試沿用 E2-7 在 pytest 暫存目錄建立的合成世界（第 8.6 節）。

**排除（CL-E2-24 (3)）**：任何其他行為的修改。也沒有做：W-E2-BANK 的題庫條件（CL-E2-24 (1)，屬 W-E2-BANK）；TI-PLN-LIVE-DIAG（可選，DA）；`__all__` 的 R1-53-01（屬之後的維護，本 Ticket 沒有新增公開名稱）。

## 4. Work performed

1. 讀 root `CLAUDE.md`、`gov-executor` 的指示；Bindings m9 的第 3.6、7 節；SPEC-E2 §6.0、EA-3、RN-4～RN-6、第 14 節的 CL-E2-11、CL-E2-21、CL-E2-24；`decision-20261128-w-pln-live.md` 第 12 節；worklog `issue-53.md` 全文（格式與 K-1）；audit `issue-53-c1-r1.md` 的相關列；`decision-20261117-high-risk-categories.md` 第 3.3、3.4 節的標題。原始碼（唯讀）：`experiments/e2/runner.py` 的說明、`project_a3`、`run_a3`、`run`、`_FrozenResolver`；產品的 `planner/run.py`（`_resolve`、`_route_error_outcome`、`start_plan` 的 UN-5 分支）、`planner/understand.py` 的 `interpret`（UN-2 的引用、UN-5、UN-7）、`planner/assemble.py` 的 `route_error`、`plan_request`、`plan/texts.py` 的 `ROUTE_ERROR_CODES`、`plan/schema.py` 的 `ROUTE_ERROR`、`routing/source.py` 的 `RouteFailure`；測試（唯讀）：`tests/test_e2_runner.py` 的合成世界、腳本與 K-1 的測試。
2. 修改 `runner.py`（第 6、7 節）與新增測試；第一次執行 27 個新測試全數通過；為了殺死突變 H4-05 把 `test_e2_9_ac2_every_other_route_error_code_stops` 擴為兩種 UN-5 讀法（27 → 33 個）。
3. Self-verification（第 8 節）：新測試、10 個突變、FM-6、兩個 `prompts.py`、私有資料閘門、範圍、主 checkout 的完整 pytest。
4. 實作 commit `ee0e70c`；本 worklog 的 record-only commit。

## 5. AC 表（E-2）

測試都在 `tests/test_e2_runner.py` 的「E2-9 (Issue #58)」一節。`[n]` 是 parametrize 的案例數。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (i) | `not_in_gazetteer` 產生通過 `oracle.ea1_violations` 的 `no_answer`／`invalid_output`（欄位依 CL-E2-11 (c)），執行不停止，留存紀錄有實際的結果 | `test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[2]`（腳本化的 UNDERSTAND 對 Q02 回報詞彙表以外的名稱、或沒有目的地；產品自己經 UN-5 回傳 `route_error` `not_in_gazetteer`：答案通過 `ea1_violations` 且欄位全空，`product_outcome = a3_not_in_gazetteer`，resolver 沒有被呼叫，只送出 UNDERSTAND）；`test_e2_9_ac1_the_projection_of_not_in_gazetteer_keeps_the_real_outcome`（投影本身）；`test_e2_9_ac1_a_not_in_gazetteer_reading_does_not_stop_the_run`（完整的合成執行：不停止、完成 12 題、沒有停止檔，Q02 的 A3 紀錄 `product_outcome = a3_not_in_gazetteer`、`trace.outcome` 保留產品的 PlanResult（`route_error`、代碼 `not_in_gazetteer`），其他 35 個紀錄是 `null`，Q03 照常執行；`oracle` 與 `report` 步驟照常完成，N 是 12、沒有停止原因） | PASS |
| (ii) | 其他路線錯誤仍停止 | `test_e2_9_ac2_another_route_error_of_the_product_stops_the_run[7]`（Q02 的 UNDERSTAND 正常，路線解析回傳 `RouteFailure`，經產品自己的 `_resolve`：`routing_unavailable`、`highway_in_route`、`snapshot_missing`、`target_gpx_invalid`、`target_gpx_not_round_trip` 的兩種情形，以及 resolver 給的 `not_in_gazetteer`：都在 Q02 的 A3 停止，`detail = a3_route_error`、`reason = frozen_defect`、完成 1 題、停止檔保留送出的內容與實際的代碼、之後沒有任何呼叫）；`test_e2_9_ac2_every_other_route_error_code_stops[12]`（投影：兩種 UN-5 的 PlanResult 換成其他五個代碼的紀錄（保留 `unresolved`）都停止，`notes` 為空）；`test_e2_9_ac2_a_route_error_that_cannot_be_read_stops[6]`（紀錄是 `null`、沒有 `code`、`code` 是 `null`、`unresolved` 是 `null`、沒有 `destination` 鍵、沒有 `adopted_conditions`：停止）；`test_e2_9_ac2_a_not_in_gazetteer_that_is_not_un5_stops`（`not_in_gazetteer` 而沒有未解析的名稱、有目的地：停止）；`test_e2_9_ac2_the_product_route_error_of_a_resolver_exception_still_stops`（resolver 拋出 → 產品的 `routing_unavailable` → 停止）；`test_e2_9_the_other_route_error_codes_are_the_five_of_spec_001`（測試的代碼清單等於 `texts.ROUTE_ERROR_CODES` 去掉 `not_in_gazetteer`）；既有的 `test_ac13_none_or_a_non_empty_waypoint_list_stops[None-a3_route_error]` 照樣通過 | PASS |
| (iii) | pytest 全數通過、FM-6 不觸及、兩個 `prompts.py` 不變 | 完整 pytest（第 8.3 節）；FM-6：既有的 `tests/test_e2_analysis_plan_v2.py::test_ac6_fm6_code_fingerprint_equals_the_e1_manifest` 與第 8.2 節的核對；`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（兩個檔的 rule T SHA-256 等於派工所記的值） | PASS |

## 6. 修改的內容

`project_a3` 的 `route_error` 分支（原本一律 `raise _Stop("a3_route_error")`）：

```python
    if kind == "route_error":
        if _un5_not_in_gazetteer(result):                # CL-E2-24 (2): an unusable reading, kept as such
            notes["product_outcome"] = "a3_not_in_gazetteer"
            return _a3_answer(question_id, "no_answer", "invalid_output")
        raise _Stop("a3_route_error")                    # every other route error: a frozen defect
```

`_un5_not_in_gazetteer(result)`：`route_error.code` 是字串 `not_in_gazetteer`、`route_error.unresolved` 是 list，而且 `unresolved` 非空或 `adopted_conditions.route_request.destination` 是 `null` 時為真；讀不到任何一項時為假（停止）。`product_outcome` 經既有的 `GroupOutcome.product_outcome` 與留存紀錄的同名欄位記錄（K-1 的同一路徑；`run`、`read_run`、`run_e2.py` 不變）。答案由既有的 `_a3_answer` 產生，欄位依 CL-E2-11 (c)；`run` 在留存之前照舊以 `oracle.ea1_violations` 核對。

## 7. Decisions and assumptions

| ID | 決定 | 依據 |
| --- | --- | --- |
| D-58-1 | **K-1 的同一做法**：`outcome = no_answer`、`no_answer_kind = invalid_output`、欄位全空；留存紀錄的 `product_outcome = a3_not_in_gazetteer`；`trace.outcome` 照舊保留產品的 PlanResult（含 `route_error` 的代碼與 `unresolved`） | CL-E2-24 (2)；CL-E2-21 (2)；#53 K-1 |
| D-58-2 | **「UN-5 的 `not_in_gazetteer`」以 PlanResult 本身判定**：代碼是 `not_in_gazetteer`，而且紀錄列出未解析的名稱或採用的路線請求沒有目的地（UN-5 的兩個條件，CL-E2-24 (2) 括號內的文字）。代碼是 `not_in_gazetteer` 而兩者都不成立的紀錄只可能來自 resolver（產品的 `_resolve` 接受 resolver 給的六個代碼之一），停止。A3 的 `_FrozenResolver` 從不回傳 `RouteFailure`，所以在 E2 可以到達的輸入上，這與「只看代碼」的讀法結果相同；額外的條件只是 fail closed。見 C-1 | CL-E2-24 (2)「（UNDERSTAND 回報了詞彙表以外的名稱或沒有目的地，UN-5）」與「其他代碼的 `route_error`（resolver 的路線錯誤……）」；`planner/understand.py` 的 UN-5；`planner/run.py` 的 `_resolve`、`_route_error_outcome`（UN-5 之外的路線錯誤 `unresolved` 一律是空的） |
| D-58-3 | **讀不到的路線錯誤紀錄停止**（`a3_route_error`），不當作 `not_in_gazetteer` | H-4 的 fail closed；EA-3 |
| D-58-4 | **停止原因不變**：其他路線錯誤仍是 `a3_route_error`（`metrics` 的 `frozen_defect`），停止檔與 `run.json` 的格式不變 | CL-E2-24 (3) 的排除；EA-3、RN-6 |
| D-58-5 | 測試在 `tests/test_e2_runner.py` 新增，不另開新檔 | CL-E2-24 (3) 允許兩者；沿用同一合成世界 |

## 8. Verification（self-verification；不是 independent audit）

### 8.1 新測試與突變

- `tests/test_e2_runner.py`：**`159 passed`**（126 個既有＋33 個新增；主 checkout、既有的 `.venv`；約 35 秒）。新測試第一次執行全數通過（`27 passed`），擴充後 `33 passed`。
- **突變**（確認測試會抓到違反）：scratchpad 的腳本 `mut58bin/mutate.py`；每一個突變都在 **scratchpad 中重新建立的小樹**（`git archive HEAD` 的 `src`、`experiments/e2`、`experiments/freeze`、`tests/fixtures/e2`、`tests/fixtures/contract_v02`、`tests/conftest.py`、`pyproject.toml`，再放入工作目錄的 `runner.py`（改一處）與測試檔）中執行 `pytest -x -q tests/test_e2_runner.py -k "e2_9 or ac13 or cl_e2_21"`，另以 `-k e2_9` 再跑一輪。**repo 中的檔從未被改寫**（執行前後 `runner.py` `e691b6ac…8ac5`、測試檔 `38ab08df…555f` 的 SHA-256 相同）。未突變的對照在同一小樹中通過（`40 passed`、`33 passed`）。

| # | 類別 | 突變 | 結果（`-k e2_9` 時第一個失敗的測試） |
| --- | --- | --- | --- |
| H4-01 | H-4 | `not_in_gazetteer` 仍停止執行 | KILLED（`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[unresolved_name]`） |
| H4-02 | H-4 | 每一種路線錯誤都記為 `no_answer`（都不停止） | KILLED（`test_e2_9_ac2_every_other_route_error_code_stops[routing_unavailable-None-unresolved_name]`；較寬的一輪先被既有的 `test_ac13_none_or_a_non_empty_waypoint_list_stops[None-a3_route_error]` 抓到） |
| H3-01 | H-3 | 不保留實際的結果（沒有 `product_outcome`） | KILLED（`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[unresolved_name]`） |
| H3-02 | H-3 | 實際的結果以另一個名稱記錄（`a3_route_error`） | KILLED（同上） |
| H3-03 | H-3 | 記為 `evaluation_failure` | KILLED（同上） |
| H4-03 | H-4 | 不要求 UN-5 的讀法（只看代碼） | KILLED（`test_e2_9_ac2_a_not_in_gazetteer_that_is_not_un5_stops`） |
| H4-04 | H-4 | 沒有目的地不算 UN-5 | KILLED（`test_e2_9_ac1_a3_not_in_gazetteer_is_no_answer_invalid_output[no_destination]`） |
| H4-05 | H-4 | 不檢查代碼 | KILLED（`test_e2_9_ac2_every_other_route_error_code_stops[routing_unavailable-None-unresolved_name]`；這一個使測試擴為兩種 UN-5 讀法，第 4 節） |
| H4-06 | H-4 | 讀不到的紀錄當作 `not_in_gazetteer` | KILLED（`test_e2_9_ac2_a_route_error_that_cannot_be_read_stops[no_record]`） |
| H4-07 | H-4 | 不檢查 `unresolved` 的型別 | KILLED（`test_e2_9_ac2_a_route_error_that_cannot_be_read_stops[unresolved_null]`） |

10 個全部被抓到（兩輪都是）。突變腳本與小樹只在 scratchpad，小樹在每一個突變之後刪除。

### 8.2 FM-6、E1 凍結與兩個提示檔（§6.0「FM-6」；CL-E2-16 (2)）

以 `PYTHONPATH=src .venv/Scripts/python.exe` 呼叫 `moto_copilot.contracts.freeze_manifest`，只讀追蹤中的程式、計畫與凍結清單：

| 核對 | 結果 |
| --- | --- |
| `code_fingerprint(repo_root)` 與 `FM-20261120-01.json` 的 `code.files` | 16 個檔，**完全相同** |
| `rule_t_file_sha256(experiments/e1_lite/ANALYSIS_PLAN.md)` | 等於清單的 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256(experiments/freeze/FM-20261120-01.json)` | `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c` |
| `manifest_violations(FM-20261120-01)` | `[]` |
| `experiments/e2/prompts.py` | `d0224234602246a5f924b2d163d33f1fc4aeb25493898e381a3085d5cc5f5c7c`（工作目錄的 rule T 與 `git show ee0e70c:<path> \| sha256sum`），**與派工所記相同** |
| `src/moto_copilot/planner/llm/prompts.py` | `de316c502aa1362cf537c1d212bc6c8d86a501d7b50c353340a73bf429e2c1b3`，**與派工所記相同** |

TI-FRZ-1 的回答：不觸及。

### 8.3 E-1：主 checkout 的完整 pytest

- 主 checkout、既有的 `.venv`；指令 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（前景指令，工具在 180 秒後轉為背景，等到結束才讀結果，之後才 commit）：2026-11-28 04:18:50 開始、04:25:59 結束，**`13151 passed in 427.56s (0:07:07)`**，exit 0；輸出中沒有 failed、error、skipped 或 xfailed（`grep -cE "xfail|skipped|failed|error"` → 0）。
- 執行時 HEAD `20b8570`，工作目錄只有本 Ticket 的兩個修改（`runner.py`、測試檔）與兩個未追蹤的項目（zip、其他角色的 `experiments/cwa_probe/`，不在 `testpaths` 之內）；執行結束後另出現其他角色未追蹤的 `tests/test_cwa_probe.py`，它在收集時（開始時的 `git status`）不存在，不在這次的結果之內；`20b8570` 與實作 commit 之間只有這兩個檔不同。
- 沒有新增 xfail／skip；既有測試沒有修改（E-5；`git diff` 中測試檔只有新增的行）。

### 8.4 E-8：範圍

- `git diff --name-only 905bd75 ee0e70c -- ':!docs/governance/records' ':!src/moto_copilot/sources' ':!tests/test_sources_road_events.py' ':!tests/fixtures/sources'`：只有 `experiments/e2/runner.py`、`tests/test_e2_runner.py`；同一區間的其他檔都是其他角色的 commit（SRC-3 的實作與紀錄、DA 與 Orchestrator 的紀錄），本 Executor 的 commit 只含上述兩個檔。
- 不得修改的位置（兩個 `prompts.py`、`run_e2.py`、`oracle.py`、`metrics.py`、`report.py`、`src`、`app`、`DESIGN.md`、`README.md`、`docs`）：`git diff --stat HEAD` 在 commit 之前只有上述兩個檔。
- `runner.py` 的行為修改只有 `project_a3` 的 `route_error` 分支；其餘差異是說明文字與新的私有函式（`git diff` 共 +25／−4 行）。`__all__` 沒有變更（沒有新增公開名稱）。
- 換行：commit 中是 LF。

### 8.5 E-6：H-3、H-4 的 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）

**H-3（Runner 與結果的分類）**
- 分類：UN-5 的 `not_in_gazetteer` → `no_answer`／`invalid_output`，欄位全空，通過 `ea1_violations`（AC(i)；H3-03）；實際的結果記在 `product_outcome`（H3-01、H3-02），`trace.outcome` 保留產品的 PlanResult。W-E2-RUN 的 worklog 可以依 `product_outcome` 另列 CL-E2-24 的次數（與 CL-E2-21 相同）。
- 報告：`oracle` 與 `report` 步驟照常接受這個答案（AC(i) 的端到端測試）。
- 結果的陳述：測試、程式說明與本 worklog 沒有任何 E2 的結果；腳本化的回應只證明程式的行為。W-E2-PILOT、W-E2-RUN：**NOT RUN（BLOCKED）**。

**H-4（停止與不停止的判定）**
- 不停止只限 UN-5 的 `not_in_gazetteer`（H4-01、H4-03、H4-04、H4-05）；其他五個代碼（含 `target_gpx_not_round_trip` 的兩種情形）、resolver 給的 `not_in_gazetteer`、resolver 拋出、讀不到的紀錄都停止（AC(ii)；H4-02、H4-06、H4-07），停止原因與停止檔照舊。
- 其他停止條件（RN-5、RN-6 的基礎設施失敗、`privacy_block`、`FormBlocked`）沒有修改；既有的 126 個測試照樣通過。

### 8.6 E-3、E-4 與外部活動；私有資料

- **合成資料**：沒有新增 fixture 檔。沿用 E2-7 的合成世界（pytest 暫存目錄：佔位的程式樹、合成的 E1 凍結與研究用表（虛構的行程代號 T101～T103）、0°N 0°E 以東公海的兩份路線快照、E2-2 的 fixture、12 題與手算的標準答案、`freeze_e2.freeze` 寫出的合成 E2 清單）。UNDERSTAND 的回覆是測試檔中手寫的 JSON；未解析的名稱「這段路線」是合成題目文字的一部分（UN-2 要求它是題目文字的子字串）。路線錯誤以 `planner.run.route_error` 與 `RouteFailure` 產生。沒有 `trip_id`、真實的軌跡、騎乘時間、預報或地名。
- 留存：`not_in_gazetteer` 的 PlanResult 的 `message` 含被引用的題目文字片段；題目文字本來就在留存之中，沒有新的內容種類。
- **沒有網路請求，沒有 LLM 或 API 呼叫，沒有支出**：沿用 autouse 的 `no_network_no_llm`（socket 連線失敗、計數的假 `anthropic` 模組，每個測試之後計數為 0）；沒有建立 `SpendAuthorization`、`AnthropicTransport` 或任何 client。沒有呼叫 GitHub。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` → **0**。沒有讀取、列出或搜尋 `data/`、`.env`、任何 GPX 或保留行程；沒有對名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`；搜尋都指定 `src/`、`tests/`、`experiments/`、`docs/` 下的明確路徑。沒有執行 `experiments/` 下的既有腳本（只在測試中匯入 E2 的模組）。

## 9. Audit status

- **Required**：Formal Ticket 的 independent audit 一次（Bindings 第 5 節；治理 §4.1），由 Orchestrator 依 Bindings 第 3.7 節派工。**尚未進行。** H-3、H-4 的最低核對範圍見 `decision-20261117-high-risk-categories.md` 第 5 節。CL-E2-24 (3)：E2-9 必須在 SPEC-E2 的 SIA 之前結案。
- 本 worklog 第 8 節是 Executor 的 self-verification，不是 audit。

## 10. Concerns、routing signals 與 remaining work

| # | 事項 | Required authority |
| --- | --- | --- |
| C-1 | **D-58-2：除了代碼，另要求 UN-5 的讀法**（未解析的名稱非空，或沒有目的地）。CL-E2-24 (2) 以代碼區分，括號說明它是 UN-5；代碼是 `not_in_gazetteer` 而不是 UN-5 的紀錄只可能來自 resolver，A3 的 `_FrozenResolver` 從不回傳 `RouteFailure`，所以兩種讀法在 E2 可到達的輸入上結果相同；本 Ticket 對不可到達的情形 fail closed（停止）。不阻擋 | Reviewer；若要改為只看代碼，Design Authority |
| C-2 | `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 把兩個提示檔的 SHA-256 釘在測試中（AC(iii) 的證據）。CL-E2-16 (2) 之下它們在 12/5 之後不得改變；若 DA 在 12/5 之前核准修改提示，這個測試要同時更新 | Design Authority（資訊） |
| C-3 | **Issue #58 的內文沒有讀回**（派工禁止網路與 GitHub）；以 SPEC-E2 §6.0、CL-E2-24 (3) 與派工所記的內文雜湊工作 | Orchestrator（資訊） |

Remaining work（不屬本 Ticket）：W-E2-BANK 的 CL-E2-24 (1) 條件；W-E2-RUN 的 worklog 依 `product_outcome` 另列 CL-E2-24 的次數；TI-PLN-LIVE-DIAG（可選）；SPEC-E2 的 SIA 與 phase acceptance。

## 11. Artifacts、commit 與最終驗證

- 修改（SHA-256 是 `git show ee0e70c:<path> | sha256sum`，LF）：
  - `experiments/e2/runner.py`：`e691b6aca7693ffede861f28db350e42bcca84f3a166cd944cbde6b6083b8ac5`（之前 `c8cb1a60…4578`）
  - `tests/test_e2_runner.py`：`38ab08df600e61f7c4d244e66c3edfb64c7fe440ce128e18bc2110afa9cc555f`（之前 `4ce0323b…50c8`）
- 新增：本 worklog `docs/governance/records/worklog/issue-58.md`。
- Commit（topic branch `oc1-run7-e2`，本機，SA-1；不 push）：
  - 實作與測試：`ee0e70c`（`[Modify] – Record A3's not_in_gazetteer route error as no_answer invalid_output in the E2 Runner (E2-9, Issue #58)`）。
  - 本 worklog（record-only）：hash 由 return 記錄（本 worklog 在 commit 之內，無法自述）。
  - 每次都以 `git add -- <paths>` 與 `git commit --only -- <paths>` 只 commit 上列檔案；沒有 stage `docs/review/ui-delta-review-20261120.zip`、其他角色未追蹤的 `experiments/cwa_probe/` 與 `tests/test_cwa_probe.py`、run record、decision records、SRC-3 的檔或任何 `.env`、GPX、`data/` 的檔案。

## 12. 沒有做的事

- 沒有修改兩個 `prompts.py`、`run_e2.py`、`oracle.py`、`metrics.py`、`report.py`、`experiments/e2/` 的其他檔、`src/`、`app/`、其他測試與 fixture、`DESIGN.md`、`README.md`、FM-6 的任何檔或 `experiments/freeze/`。
- 沒有修改既有的測試（只新增）。
- 沒有發出任何 API 呼叫或網路請求；沒有支出；沒有讀 `.env`。
- 沒有以真實資料、真實 API 或真實路線執行任何子命令；沒有 E2 的任何結果。
- 沒有修改或讀取 GitHub Issue #58；沒有修改 run record 或 decision records。
- 沒有派工任何 subagent；沒有 push、PR 或合併。
- 沒有裁決任何契約語義：需要 authority 的事項列在第 10 節。

## 13. 結案（P8）

依 Orchestrator 的 P8 指示寫入；record-only，只修改本 worklog。

### 13.1 Audit 的結果

| 項目 | 內容 |
| --- | --- |
| Record | `docs/governance/records/audit/issue-58-c1-r1.md`（commit `cf5fb17`；`git show cf5fb17:<path> \| sha256sum` → `37822ca60d3d6fc8672de71381a1b0ef0394f952b93f8e130d03348944545263`） |
| Reviewer | `primary_reviewer`：agy `gemini-4-neon-medium`；fresh context，worktree `ag58r1`；派工是 run record 事件 130；binding 由派工者核對並記入 run record（record 的 NV-1）。本 Executor 不代寫、不改寫 Reviewer 的紀錄 |
| Subject | detached HEAD `544b148`；BASE `905bd75`；受審 commits `ee0e70c`（實作與測試）、`3bcc7b6`（worklog）。**最後的 audit subject：`ee0e70c`**（`ee0e70c` 到 `544b148` 之間 `src/`、`tests/`、`experiments/` 沒有變更；之後到 `cf5fb17` 的變更只有其他 Ticket（SRC-2）的 `experiments/cwa_probe/probe.py`、`tests/test_cwa_probe.py` 與紀錄，`experiments/e2/` 與 `tests/test_e2_runner.py` 沒有變更） |
| Verdict | **PASS**：0 blocking、0 non-blocking |
| Reviewer 的檢查 | AC (i)～(iii) 與排除項逐條 PASS；目標測試 `tests/test_e2_runner.py` 兩輪各 `159 passed`；獨立突變 7/7 KILLED；兩個 `prompts.py`、FM-6、匯入閉包、私有資料閘門都相符 |
| 完整套件 | Reviewer 沒有執行（record 的 NV-2）；派工者在 `cf5fb17` 的完整執行由派工者記入 run record（寫本段時進行中，本 worklog 不記它的結果）；本 Executor 在主 checkout 對 `ee0e70c` 的程式與測試的完整執行是 `13151 passed`（第 8.3 節） |
| NOT VERIFIED | NV-3：真實的私有資料、真實路線快照、真實預報與真實 Anthropic API 的行為（W-E2-PILOT、W-E2-RUN BLOCKED），required authority = **acceptor**（RB-3、RB-4、RB-7、OC-1 §4.2）；NV-1、NV-2 屬派工者 |

### 13.2 Concerns 的最後狀態

| # | 事項 | 最後狀態 |
| --- | --- | --- |
| C-1 | D-58-2：除了代碼，另要求 UN-5 的讀法 | **在契約內**（R1：與 `planner/understand.py` 的 UN-5 條件一致；可到達的輸入上與只看代碼相同，不可到達的情形 fail closed）；不需要 route 至 DA。結束 |
| C-2 | 提示檔的 SHA-256 釘在 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **在契約內**（R1：資訊項）；**tracked**（13.3） |
| C-3 | 沒有讀回 Issue #58 的內文 | **在契約內**（R1：內文雜湊與 run record 一致）。結束 |

### 13.3 交給之後 work items 的 tracked items

| 項目 | 內容 | 歸屬 |
| --- | --- | --- |
| CL-E2-24 (1) | 題庫的條件：每題 `text` 與 `route_text` 中出現的每一個地點與道路名稱，都必須是該題詞彙檔（BK-7）的名稱或別名；凍結腳本另以人工核對記錄於題庫紀錄。本 Ticket 的「不停止」以這個條件成立為前提 | **W-E2-BANK** |
| C-2 | `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 釘住 `experiments/e2/prompts.py`（`d0224234…5c7c`）與 `src/moto_copilot/planner/llm/prompts.py`（`de316c50…c1b3`）的 rule T SHA-256。若 DA 在 12/5 的第一階段凍結之前核准修改任一提示，該 work item 必須同時更新這個測試（CL-E2-16 (2)：12/5 之後不得改變） | 核准提示修改的 work item（DA 的 decision record） |
| W-E2-RUN | worklog 依留存紀錄的 `product_outcome` 另列 `a3_not_in_gazetteer` 的次數（與 CL-E2-21 的兩種結果相同） | W-E2-RUN |

### 13.4 仍然 BLOCKED 或 NOT RUN 的事（不屬本 Ticket）

W-E2-PILOT、W-E2-RUN：**NOT RUN（BLOCKED）**，需要 acceptor 的授權與執行指示；本 Ticket 沒有任何 API 呼叫、支出或 E2 的結果。SPEC-E2 的 SIA 與 phase acceptance：由 Orchestrator 依 run 推進（CL-E2-24 (3)：E2-9 須在 SIA 之前結案）。Push、PR、合併：acceptor（RB-1）。

### 13.5 Binding 與紀錄

- 本段由同一位 Executor（agentId `a34be6df5654aa7d1`，`gov-executor`）以續派寫成；binding 的正式核對由派工者進行。
- 只以 `git commit --only -- docs/governance/records/worklog/issue-58.md` commit 本 worklog；沒有 stage zip、SRC-3 修正中的 `src/moto_copilot/sources/road_events.py`、`tests/test_sources_road_events.py` 或其他檔；沒有網路、GitHub、API 或 LLM 呼叫；沒有讀取 `data/` 或 `.env`。
