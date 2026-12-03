# Worklog — Issue #89（ING-4）：SING-AC2 的整合測試（`tests/test_ing_integration.py`）

| 欄位 | 內容 |
| --- | --- |
| Work item | ING-4（GitHub Issue #89），SPEC-ING v1 的第四張 Ticket（§19 CL-ING-11），cycle 1；G-ING |
| Lane | Formal（`derivation-spec-ing.md` §19 CL-ING-11；`decision-20261203-spec-ing-sing-ac2.md` 第 3 節；OC-1 Run 7，事件 350） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（Run 7 Orchestrator 派工；並行度 2，同一 checkout 中有 CONF-1（#82）的 Executor。本 Executor 沒有修改、沒有 stage run record 或 CONF-1 的檔） |
| 高風險類別 | 測試面的 **H-2**、**H-3**（CL-ING-11 的標示；第 0 節） |
| 狀態 | **R1 PASS，待派工者的完整 pytest**（R1：agy，事件 353，0 blocking、1 non-blocking R1-89-01 列為 tracked item；第 11 節）。AC(1)～AC(4) 在本 Executor 的驗證中都通過（第 5、7 節）；沒有未解的 concern |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `763b8e9`。工作期間 Orchestrator 與 CONF-1 在同一 checkout 加了 `4b25b12`～`71b193f` 等 commit，都不碰本 Ticket 的檔。測試 commit 的 parent 是 `71b193f` |
| 受審 subject | 測試 commit **`c598b74`**（parent `71b193f`；只新增 `tests/test_ing_integration.py`）；worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

CL-ING-11 標示「不修改產品程式；測試涉及上傳與保留項目的路徑，只用合成資料（H-2、H-3 的測試面，判定同 ING-2、ING-3 的測試部分）」。依 §4 第 3 項不自行降級；以最終 diff 重新判定，結論不變。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 測試在 `no_network_no_llm` 與 Anthropic 建構計數之下執行（`apptest_socketpair`）；規劃是示範後端的腳本；不讀環境變數，沒有新的 client 或 log |
| H-2 私有騎乘資料與位置 | **涉及（測試面）** | 兩個保存區、GPX 資料夾、行程對照表與保留雜湊檔都在 `tmp_path` 之下；GPX 由 `tests/history_synthetic.py` 在測試執行時產生（緯度 10、經度 20 附近，2030 年）；上傳名稱與檔名都以 `synthetic-` 開頭；沒有 `.gpx` 進 git；沒有讀取 `data/` 或 repository 內的任何保存區 |
| H-3 實驗與宣稱的誠信 | **涉及（測試面）** | 保留項目只用合成值，其雜湊由合成位元組計算；(e) 證明與保留項目位元組相同的檔被判為 `reserved`、不進配速表與摘要。本測試不新增介面文字或宣稱 |
| H-4 決策關卡的 fail-closed 語義 | 不涉及 | 不修改產品程式 |

## 1. Contract reference

契約鏈：OC-1 → SPEC-ING v1（§6.0、§9 SING-AC2、§17 CL-ING-6、§19 CL-ING-11）→ DA record → Issue #89。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組，HEAD `9f79433`；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-ING v1，`docs/governance/records/decisions/derivation-spec-ing.md` | `78640d3fe59b96515d56c98d7086884aa2b6a41e9e5fa150dde544c2ca2c695b`（`e078a09`） |
| DA record | `docs/governance/records/decisions/decision-20261203-spec-ing-sing-ac2.md` | `748b7ce7bdb820089beb49c91a5260f61656957937b9c7b617c2641c458b2f69`（`e078a09`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #89 | Body SHA-256 `910accd4a7de6e31599f9a492f79a953989b08cd5519bcfa0232c4021a23a175`：以 `gh issue view 89 --json body`（`PYTHONUTF8=1`，經 Python subprocess）取得 body，以 UTF-8 位元組計算，等於派工所記的值 |

**派工的追加限制**：只新增 `tests/test_ing_integration.py` 與本 worklog；可以匯入、不得修改既有的測試輔助與產品程式；需要修改既有檔時停止並回報；(b) 的期望值直接計算、不得取自 `store.current()`；突變在 repository 外的副本進行、只執行新檔、先跑未突變的控制組、結束後刪除副本；完整 pytest；以 `git commit --only` 只提交自己的路徑，先提交測試、再提交 worklog；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰 CONF-1 的檔（`src/moto_copilot/product/*`、`tests/product_synthetic.py`、`tests/test_product_*.py`、`issue-82.md`）。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `ab5bdf87601b5bca7`（`agent-ab5bdf87601b5bca7.meta.json` 的 `agentType` 是 `gov-executor`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 `{('claude-opus-5-5', 'high'): 106}`，只有一個元素。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**新增**：`tests/test_ing_integration.py`（1 個測試函式 `test_sing_ac2_the_upload_sequence_through_the_page`，collect 1 個測試）。缺少的輔助都寫在這個檔內：`CountingBackend`（`StoreBackend` 的子類別，只計數 `new_context`）、`plan_calls`（`start_plan`、`continue_plan` 的計數）、`update_results`（只記錄 `ProfileStore.update` 回傳的 `UpdateResult` 的 spy）、`expected_summary`（(b) 的直接計算）、`assert_summary_shown`、`upload_and_press` 等。

**匯入、不修改**：`tests/app_support.py`（`StoreBackend`、`STUB`、`stub_test`、`walk`、`APP_TIMEOUT`、`PLUS8`、`no_network_no_llm`、`apptest_socketpair`）、`tests/history_synthetic.py`（`curved_gpx`、`snapshot`）、`moto_copilot.history`、`moto_copilot.ingest`、`moto_copilot.pace`、`mtc_app`、`mtc_demo`。

**沒有修改**：其他所有既有檔，含 `src/`（`history/`、`ingest/`、`pace/`、`contracts/`、`planner/`、`product/`）、`app/`、`experiments/`、所有既有測試（含 `tests/test_e2_runner.py`、`tests/app_support.py`、`tests/history_synthetic.py`、`tests/test_app_profile_upload.py`）、`docs/`（本 worklog 除外）、`DESIGN.md`、`README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；CONF-1 的檔。

## 4. Work performed

1. 讀 Bindings m9（全文）、Implementation Profile §3～§5、§9；SPEC-ING §5、§6.0、§9、§16～§19；DA record；Issue #89 的 body（雜湊核對）；`history/store.py`、`ledger.py`；`app/mtc_app/page.py`、`session.py`、`backend.py` 中與 Profile 區有關的部分；`tests/app_support.py`、`tests/history_synthetic.py`、`tests/test_app_profile_upload.py`、`tests/test_history_seed.py` 的輔助；worklog `issue-81.md`（格式）。
2. 寫測試（第 5 節）。突變的設計（第 7.2 節）：
   - `content` 與 `track` 兩種重複在畫面上都只計入「略過 N 個內容重複的」。所以 (c) 由 spy 核對判定是 `content`，不只核對計數。
   - `reserved` 與 `content` 在畫面上也相同，所以 (e) 同樣核對判定是 `reserved`。
   - (f) 在規劃之後、上傳之前，核對結果存下的版本是 `user-02`、沒有過期提示。這樣「存結果時不存 `pace_version`」會被抓到。
3. Self-verification（第 7 節）：新測試、控制組與 4 個突變、§6.0 檢查、完整 pytest。
4. 本機 commit：先提交測試，再提交本 worklog（record-only）。

## 5. AC 表

I＝`tests/test_ing_integration.py::test_sing_ac2_the_upload_sequence_through_the_page`（唯一的測試函式，依序執行 (a)～(f)）。

| AC | 內容 | 測試中的核對 | 判定 |
| --- | --- | --- | --- |
| (1) | AppTest 執行 `page.render`，後端是 `StoreBackend`，保存區在 `tmp_path`；(a)～(d) 與 (f) 同一個保存區、同一個 AppTest session，中間不重建；(e) 以 `seed_store` 另建保存區、另一個 AppTest | I：主序列以 `app_support.stub_test()`（腳本 `page.render(STUB['backend'], …)`）執行，後端是 `CountingBackend(StoreBackend)`，保存區是 `tmp_path/synthetic-store`；同一個 `at` 物件與同一個 `ProfileStore` 從 (a) 用到 (f)，中間沒有重新建立。(e) 以 `seed_store` 建 `tmp_path/synthetic-e/synthetic-e-store`：合成的行程對照表（T001、T003 `pace`，T002 `holdout`）、`tmp_path` 的 GPX 資料夾、`moto-reserved-hashes/1` 檔中有 T002 的合成雜湊。之後以本檔自己的腳本開第二個 `AppTest.from_string`（`STUB` 的另一個 key），不動主序列的 `STUB["backend"]`；(e) 結束時核對主序列的後端與保存區沒有被動到 | PASS |
| (2)(a) | 空的保存區 → TX_U6_NO_GPX | I：`store.json` 的版本是 `null`、沒有行程；Profile 區預設展開，第一個 info 是 TX_U6_NO_GPX；沒有 metric | PASS |
| (2)(b) | 3 個可讀取、互不重複的合成檔 → `user-01`；畫面上的摘要數字與類別表等於直接計算的值（不取自 `store.current()`） | I：判定是 `accepted`×3；TX-ING-RESULT「處理結果：新增 3 個；略過 0 個內容重複的。」是 info；`store.json` 與 `read_profile` 的版本是 `user-01`，`pace/` 只有 `user-01.json`。期望值：依 DD-ING-5 以 `content_sha256` 排序給 T001～T003，以 `ingest.read_gpx`、`build_rows(..., params=IngestParams())`、`to_public` 建立公開列，再以 `pace.build_pace_table(..., min_segments=30)` 與 `profile_summary_from` 計算；清單的「代號 → 雜湊」等於該對應；三個 metric 與類別表（類別、路段數、趟數、是否足夠）等於期望值 | PASS |
| (2)(c) | 同樣位元組、不同的 `synthetic-` 檔名 → 新增 0 個、`trip_id` 與雜湊對應不變、仍是 `user-01`、`pace/` 沒有新檔 | I：檔名改為 `synthetic-renamed-*`；判定是 `content`×3，`added` 0、`skipped` 3、`skipped_reserved` 0、沒有新版本；TX-ING-RESULT「處理結果：新增 0 個；略過 3 個內容重複的。個人配速表沒有變更。」；清單（代號、角色、兩個雜湊、來源）與 (b) 相同；版本 `user-01`；`pace/` 只有 `user-01.json`；整個保存區的位元組快照不變；摘要仍等於 (b) 的期望值 | PASS |
| (2)(d) | 1 個新的合成檔 → `user-02`、新代號是既有最大號加 1、既有代號不變 | I：判定 `accepted`；TX-ING-RESULT「處理結果：新增 1 個；略過 0 個內容重複的。」；版本 `user-02`；新代號等於 (c) 的清單最大號加 1（`T004`），雜湊是新檔的雜湊；前三個項目與 (c) 相同；`pace/` 是 `user-01.json`、`user-02.json`；趟數 metric 是 4 | PASS |
| (2)(e) | 上傳與保留項目位元組相同的檔 → `reserved`、略過 1 個、版本不變、代號不在表頭 `trip_ids`、摘要的趟數不含它 | I：`seed_store` 後清單的非 `pace` 項目只有 `(T002, holdout, <合成雜湊>)`、版本 `user-01`；上傳 `synthetic-e-0.gpx`（保留項目的合成位元組）→ 判定 `reserved`，`skipped` 1、`skipped_reserved` 1、沒有新版本；TX-ING-RESULT「處理結果：新增 0 個；略過 1 個內容重複的。個人配速表沒有變更。」；版本仍是 `user-01`、`pace/` 不變、保存區快照不變；`pace/user-01.json` 表頭的 `trip_ids` 是 `["T001", "T003"]`、不含 T002；畫面與 `read_profile` 的趟數都是 2 | PASS |
| (2)(f) | 規劃之後上傳 1 個新檔 → 過期提示含 TX-ING-STALE-PROFILE、舊結果仍顯示、`start_plan`、`continue_plan`、`new_context` 次數不變 | I：回到主序列，載入示範案例、按「規劃」→ `run.PlanOutcome`；結果存下的版本是 `user-02`、沒有過期提示；`start_plan` 1 次。上傳新檔並更新 → 判定 `accepted`、`user-03`；三個計數不變；過期提示等於 `TX_APP_STALE.format(reason=TX_ING_STALE_PROFILE)`；`OUTCOME` 是同一個物件；Trip Result 分頁內容不變 | PASS |
| (3) | 突變至少三個（`content`、`reserved`、`pace_version`），都使新測試失敗 | 第 7.2 節：控制組通過；4 個突變都失敗 | PASS |
| (4) | 完整 pytest 通過 | 第 7.3 節：`16952 passed`，0 failed | PASS |
| §6.0 | 凍結 diff、凍結 prompt 測試、私有資料閘門 | 第 7.4 節 | PASS |

## 6. 修改的既有斷言

沒有。沒有修改任何既有檔。

## 7. Evidence

### 7.1 新測試

`.venv/Scripts/python.exe -I -m pytest -q -p no:cacheprovider tests/test_ing_integration.py`（repo 根目錄，`PYTHONUTF8=1`）→ `1 passed`。

### 7.2 突變（AC(3)）

方法：
- 在 scratchpad 中建立暫時副本（`app/`、`src/`、`tests/`、`pyproject.toml` 的複本，排除 `__pycache__`；位置在 repository 之外），每個突變各用一份新副本。
- 以字串替換套用一處突變；替換前斷言目標字串恰好出現一次。
- 執行 `python -I -m pytest -q -s -p no:cacheprovider --rootdir <副本> -c <副本>/pyproject.toml <副本>/tests/test_ing_integration.py`，只執行新檔。
- 副本根目錄另放一個只用於核對的 `conftest.py`，在 session 結束時印出 `moto_copilot.history.ledger`、`mtc_app.session`、`app_support` 是否從副本匯入。每次執行三者都是 `True`。
- 每次執行後刪除副本，最後確認沒有殘留。沒有提交任何突變。

| 突變 | 修改 | 結果 | 失敗處 |
| --- | --- | --- | --- |
| M0 控制組 | 不變 | **1 passed** | — |
| M1 `plan_merge` 不判定 `content` 重複 | `ledger.py`：`elif content in known_content or content in seen_content:` → `elif False:` | **1 failed** | (c)：`result_c.verdicts` 是 `('track', 'track', 'track')`，不是 `content`×3（畫面上的計數相同，只有判定不同） |
| M2a 不判定 `reserved`（拿掉該分支） | `ledger.py`：`if known_content.get(content) in RESERVED_ROLES:` → `if False:` | **1 failed** | (e)：`result_e.verdicts` 是 `('content',)`，不是 `('reserved',)` |
| M2b 不判定 `reserved`（保留項目的雜湊完全不比對） | `ledger.py`：`known_content` 只收 `pace` 項目 | **1 failed** | (e)：`update` 沒有回傳結果（保留檔被接受後，清單的雜湊重複使更新失敗，頁面顯示內部錯誤），`len(update_results)` 是 3，不是 4 |
| M3 存結果時不存 `pace_version` | `session.py` 的 `_store`：`st.session_state[RESULT_PACE] = pace_version` → `= None` | **1 failed** | (f)：規劃之後 `RESULT_PACE` 是 `None`，不是 `user-02` |

### 7.3 完整 pytest（AC(4)）

- 指令：`.venv/Scripts/python.exe -I -m pytest -q -p no:cacheprovider -rf`（repo 根目錄，`PYTHONUTF8=1`）。
- 執行時的 working tree：HEAD `9f79433`，加上未追蹤的本測試檔，內容與 `c598b74` 提交的檔相同。執行開始時 `git status` 只有本測試檔與 `docs/review/ui-delta-review-20261120.zip`，沒有 CONF-1 未提交的修改。
- 結果：**`16952 passed in 931.45s`**，0 failed，exit code 0。
- `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在此次執行中通過；另單獨執行一次，結果 `1 passed`。
- 執行期間 Orchestrator 與 CONF-1 在本 checkout 只提交了紀錄類的 commit（`9d1d894`、`5cae3ac`、`71b193f`）。

### 7.4 §6.0 與邊界檢查

- `git diff --stat b0e064c..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments`：空（HEAD `9f79433` 時；測試 commit 之後再執行一次，見第 7.5 節）。
- 凍結檔：`git diff --stat b0e064c..HEAD -- tests/test_e2_runner.py src/moto_copilot/planner/llm/prompts.py experiments/e2/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py`：空。`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 的結果見第 7.3 節。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- 新測試檔是 LF（工作目錄的位元組沒有 CR）；工作目錄位元組的 SHA-256 是 `4c5bf4349afa00128f5285ffa65989eb23a18fecae37f354ddbaa14fae526e15`。
- 沒有讀取、列出或搜尋 `data/` 與 `.env`。搜尋都指定 `docs/`、`src/`、`app/`、`tests/` 下的路徑。沒有啟動 Streamlit server，只用 AppTest。沒有執行 `experiments/` 下的腳本。沒有網路、API、LLM 或付費呼叫；唯一的對外呼叫是以 `gh` 讀取 Issue #89 的 body。

### 7.5 提交後的重新檢查

測試 commit `c598b74` 之後：
- `git show --name-status c598b74` 只有 `A tests/test_ing_integration.py`。
- `git diff --stat b0e064c..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments`：空。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- `git ls-files --eol`：新測試檔是 `i/lf`。
- `git status` 只剩本 worklog，以及不屬於本 Ticket、未 stage 的 `docs/review/ui-delta-review-20261120.zip`。

## 8. Implementation decisions（契約內的 HOW）

1. **判定由 spy 取得**：`update_results` 只包住 `ProfileStore.update`，把它回傳的 `UpdateResult` 記下後原樣回傳，不改變行為。這是為了核對 `content`、`reserved` 的判定（第 4 節第 2 項）。所有更新仍經由頁面的「更新 Profile」觸發。
2. **(e) 的第二個 AppTest** 用本檔自己的腳本字串（與 `app_support.STUB_SCRIPT` 相同的形式，但讀 `STUB` 的另一個 key）。這樣主序列的 `STUB["backend"]` 從頭到尾不被替換。
3. **時刻**：兩個後端都用 `StoreBackend` 預設的測試時鐘（2026-11-21 20:00 起，每次呼叫加 1 分鐘）；`seed_store` 的 `now` 是同一個起點 20:00，早於 (e) 後端的任何時刻。GPX 內的時刻是 2030 年（`history_synthetic`）。
4. **(b) 的 `built_at`** 只影響表頭，不影響摘要，期望值的計算用固定時刻。
5. **(d) 的摘要**：AC 只要求版本與代號。測試另外只核對趟數 metric 是 4，沒有以 `store.current()` 作期望值。

## 9. Concerns

沒有。

## 10. 剩餘工作

- R1 由 Orchestrator 依 Bindings 第 3.7 節派工，受審 subject 是測試 commit。
- SING-AC2 的 evidence 是 ING-4 結案的 subject 中的這個測試，由 SPEC-ING 的 SIA 核對（CL-ING-11）。

## 11. R1 結果與結案（P8；cycle 1，Run 7 事件 353）

本節取代檔首表格的「狀態」列與第 10 節的第一項（原文保留作為紀錄）。

### 11.1 R1

| 項目 | 內容 |
| --- | --- |
| Reviewer | agy（`primary_reviewer`），cycle 1，Run 7 事件 353 |
| Subject | `c598b74`，base `e078a09`（派工者所記） |
| Verdict | **PASS**：0 blocking、1 non-blocking（R1-89-01） |
| Record | `docs/governance/records/audit/issue-89-c1-r1.md`，commit `cf6b5fd`。SHA-256 `95f4f188fe54a3ee640bc3884576cd85b850f835aa8d0fb85697cf72050c47a0`，以 `git show cf6b5fd:<path>` 計算；本 Executor 已核對，與派工所記的 `95f4f188…47a0` 相符。record 最後一行是 `Verdict: PASS`；`cf6b5fd` 只新增這個檔 |
| 未在 R1 中執行的項目 | agy 的 sandbox 封鎖 loopback，所以 AppTest、突變與完整 pytest 在 R1 中都是 **NOT RUN**。本 Executor 的執行結果在第 7 節。派工者會在本 worklog 的 commit 之後，於新的 worktree 執行完整 pytest |

本 Executor 沒有改寫、篩選或摘要 R1 record 的判斷；以上只是派工者提供的事實與 record 的識別。

### 11.2 派工者補做的核對（派工者回報通過）

以下由派工者執行，本 Executor 只轉錄派工者回報的結果：

- `c598b74` 只新增 `tests/test_ing_integration.py`。
- 私有資料閘門的計數是 0。

### 11.3 Tracked item：R1-89-01（non-blocking，accept-as-is）

| 項目 | 內容 |
| --- | --- |
| ID | **R1-89-01**（R1 record 的 finding ID；本 worklog 不另取 tracked item 代號） |
| 位置 | `tests/test_ing_integration.py` 第 72～73 行的註解 |
| 內容（依 R1 record 與派工） | 註解說 `FILES_B` 的三個檔「fall into more than one category」。但其中兩個的 `turn_deg_per_km` 是 0.0，18 個路段都落在 C3。CL-ING-11 沒有要求多於一個類別，所以只是註解不正確，測試的核對不受影響 |
| 處置 | 派工者決定 accept-as-is。改動測試會改變受審 subject，所以本次**不修改**測試檔；在下一次經授權維護該測試時修正註解 |
| 狀態 | 開啟（tracked），不阻擋 ING-4 結案 |

### 11.4 狀態

- **R1 PASS，待派工者的完整 pytest。** AC(1)～AC(4) 在本 Executor 的驗證中都通過（第 5、7 節）：新測試 `1 passed`；控制組通過，4 個突變都失敗；完整 pytest `16952 passed`。派工者在新 worktree 執行的完整 pytest 結果記在 run record，本 Executor 不預先記錄。
- 沒有未解的 concern。R1-89-01 是第 11.3 節的 tracked item。
- 本次只修改本 worklog，沒有修改測試或其他檔，也沒有 stage `docs/review/ui-delta-review-20261120.zip`。
