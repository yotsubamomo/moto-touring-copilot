# Independent Audit Record — Issue #87（CONF-6）R1（Cycle 1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md` §4、§5 DD-CONF-1／8／14／15／16／18／19、§6.0、§6.6、§10、§16～§22 CL-CONF-13～15）→ DA record `docs/governance/records/decisions/decision-20261204-issue87-qda.md`（§2.3、§3、§4.2、§5、§6）→ GitHub Issue #87（body UTF-8 SHA-256 `6d2512c98296c0f1862bbb586d67c7347b86b2012128afe0a5a21cffe837fe8b`）；高風險類別契約：`docs/governance/records/decisions/decision-20261117-high-risk-categories.md` §3～§5 |
| 受審 Subject | 獨立 worktree detached HEAD `7c61843`；BASE `6ea2dd8`；審查標的為實作 commit `ff18db9`（cycle 1：`src/moto_copilot/product/__main__.py`、`tests/test_product_cli.py`、`docs/governance/records/worklog/issue-87.md`）與 targeted correction commit `e0e69d4`（同三個檔；worklog §12）。其間交錯之其他 commits（SPEC-KB KB-3 #90、SIA、phase acceptance、W-LIVE-2 derivation、DA 與 run record commits）不在本次審查標的內 |
| Audit 種類 | Ticket independent audit，R1，cycle 1（經一次 targeted correction 後）。**非** Spec Integration Audit |
| 審查角色 | `primary_reviewer`（agy） |
| 派工來源 | OC-1 Run 7 Orchestrator（`docs/governance/records/run/run-20261127-oc1-run7.md` 事件 400） |
| 日期 | 2026-12-04（`+08:00`） |

## 1. Assurance（Bindings 第 5 節）

### (a) Context Independence 四項性質

1. **獨立 session（Fresh context）**：本審查以全新 agy 對話（`--new-project`）啟動，沒有繼承 Executor 或 Design Authority 的對話歷史。
2. **獨立讀取原始檔案**：所有判斷皆直接從工作樹內的原始碼、測試、契約與 DA 紀錄得出，不以 Executor 的 worklog 摘要取代查證。
3. **角色分離**：agy 依 Bindings m8（Run 7 事件 30）擔任偏好的 `primary_reviewer`，未參與本 Ticket 的實作或設計裁決。
4. **不可變更受審標的**：本次審查未修改任何實作、測試、契約或既有紀錄檔，只建立本份審查紀錄。
5. **Binding 證據**：本派工的 binding 核對依 Bindings §3.3 (3) 由派工者於本 session 返回後執行並記入 `run-20261127-oc1-run7.md`（事件 400 之後）；本 reviewer 記為 **NOT VERIFIED**（pending dispatcher）。

### (b) Model Diversity

- **Executor**：依 worklog `issue-87.md` §2、§12 與 run record，`claude-opus-5-5`（binding 由派工者核對）。
- **Primary Independent Reviewer**：agy，Gemini 4 Neon (Medium)（`gemini-4-neon-medium`；本派工之實際觀測 binding 由派工者依 Bindings §3.3 (3) 核對）。
- 因本 reviewer 未自行驗證雙方之執行期 binding 紀錄，於派工者完成 binding 核對前，本紀錄 **no model diversity claim**（待派工者於 run record 確認）。

---

## 2. 審查範圍與實際執行的檢查

### 2.1 受審檔案位元雜湊核對（工作樹）

指令：`python -c "import hashlib, pathlib; ..."`（僅讀取工作樹內三個標的檔案）

| 檔案 | 實測 SHA-256 | 與 worklog §12.6 / Run 7 事件 400 比對 |
| --- | --- | --- |
| `src/moto_copilot/product/__main__.py` | `06528044469351b4f54ca342cc635130892a001e51af129f8fc1eb30c206c321` | 一致 |
| `tests/test_product_cli.py` | `016c179aec5775f8e9b0c526846b21e31d1e8e106c9d93f95abd34f0f80ce32b` | 一致 |
| `docs/governance/records/worklog/issue-87.md` | `0233b2750723f466d8f209d2d01c872d6f5b1bbf1cf7bc126cbd4d653ed0e74c` | 一致 |

### 2.2 目標測試與標記檢查（工作樹內，前景等待完成）

因 agy 沙箱限制，所有 pytest 皆加上 `-p no:cacheprovider --basetemp=<agy-scratch>/...`，且不執行 `tests/test_app_*.py` 與完整套件（見第 7 節 NOT VERIFIED）。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| CONF-6 目標測試 | `python -m pytest -q -p no:cacheprovider --basetemp=<agy-scratch>/pt1 tests/test_product_cli.py` | **PASS**：`66 passed in 22.52s`（exit 0） |
| `-rxX` 詳查 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt2 tests/test_product_cli.py` | **PASS**：`66 passed in 21.17s`（exit 0，無 xfail/skip） |
| 靜態 xfail/skip 標記檢查 | `python -c "import re, pathlib; ..."` 掃描 `tests/test_product_cli.py` | **PASS**：`xfail/skip matches: []` |
| 凍結 prompt 位元組測試（CL-CONF-7 (1)） | `python -m pytest -q -p no:cacheprovider --basetemp=<agy-scratch>/pt_e2 tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **PASS**：`1 passed, 177 deselected in 1.13s`（exit 0） |

### 2.3 Reviewer 獨立情境與 AST 核對（`<agy-scratch>/verify_and_mutate.py`）

1. **獨立 T1 情境（不同合成哨兵）**：以全新合成哨兵 `「合成獨立審查哨兵乙-991」` 置入 `--text` 與腳本化 UNDERSTAND 的 `source_text`，呼叫 `CLI.main`（`--turnaround-km=3.3`、來回、`--json`）。結果：**PASS** — exit 3、stderr 為空、stdout 逐行等於遮蔽後的地點題、兩個選項（`折返點`、`不安排這段休息`）與長度題，哨兵與 `--text` 皆未出現於 stdout/stderr，且未寫出 JSON 檔。
2. **獨立 CL-CONF-14 核對（含哨兵 `messages`）**：對 `RefuelUnsupported(("合成訊息哨兵丙-882",))`、`BreakBlocked(("合成訊息哨兵丙-882",))`、`PlannerUnavailable(TX_PLANNER_UNAVAILABLE)`、`PreparationFailed(TX_EVALUATION_FAILED)` 呼叫 `CLI._outcome`。結果：**PASS** — exit code 依序為 `2, 2, 4, 4`，stdout 皆為空，stderr 逐字等於 `沒有產生 PlanResult：{kind}\n`，哨兵未出現於任何輸出。
3. **獨立 AST 與換行符核對**：`__main__.py` 與 `test_product_cli.py` 皆不含 `\r\n`（LF）；`TX_CLI_QUOTE_HIDDEN` 逐字等於 `「（這裡引用的行程描述不在命令列顯示）」`；`__main__.py` 全部以 `_` 開頭的 `ast.Attribute` 恰好只有 `[('_staged', 'Load', 321)]`。

### 2.4 Reviewer 獨立突變測試（於 `<agy-scratch>/mut_work` 副本執行）

先於未突變副本確認基準通過（`66 passed in 23.88s`，exit 0），再逐一突變副本中的 `src/moto_copilot/product/__main__.py` 並以 `pytest` 驗證（要求 `rc == 1` 測試失敗，且由對應功能測試抓到）：

| # | 突變內容 | 結果 | 抓到的代表性測試 |
| --- | --- | --- | --- |
| K1 | `_questions` 逐字輸出 `question["text"]`（繞過 `_question_text`） | **CAUGHT**（`rc=1`，5 failed） | `test_ac2_t1_the_quoted_trip_text_is_hidden_and_the_options_follow_their_question`、`test_t3_one_refused_question_means_no_question_is_shown`（2 params）、`test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location` |
| K3 | `_questions` 逐題直接 `_out`，遇拒才停 | **CAUGHT**（`rc=1`，2 failed） | `test_t3_one_refused_question_means_no_question_is_shown[TX_Q_BDUR]` |
| M_TWO | `_question_text` 接受同時符合兩個樣板的題目（`len(matched) == 0`） | **CAUGHT**（`rc=1`，2 failed） | `test_t2_two_matching_templates_are_refused` |
| M_MSG | `_outcome` 對 `_INPUT_OUTCOMES` 額外印出 `outcome.messages` | **CAUGHT**（`rc=1`，3 failed） | `test_outcomes_without_a_plan_result_show_only_their_kind[refuel-2-refuel_unsupported]`、`[break-2-break_blocked]` |
| K6 | `_held_bytes` 多讀一個私有屬性 `backend._staged_ref` | **CAUGHT**（`rc=1`，2 failed） | `test_t6_the_only_private_member_read_is_staged_in_held_bytes` |
| M3 | `_run` 將 `inputs.gpx` 路徑印到 stdout | **CAUGHT**（`rc=1`，41 failed） | `test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location` 及 AC(1) 諸測試 |
| M1 | `_run` 忽略 `--turnaround-km`（設 `km = None` 並跳過核對） | **CAUGHT**（`rc=1`，25 failed） | `test_ac1_a_legal_turnaround_position_cuts_the_loop_there`、`test_ac1_two_positions_give_two_routes`、`test_ac1_an_illegal_turnaround_position_is_the_form_error_exit_2` |

---

## 3. §6.6 AC 與 DA Record §6 六項核對

### 3.1 SPEC-CONF v1 §6.6 AC(1)～AC(5)

| AC | 核對證據（檔案與行號） | 結論 |
| --- | --- | --- |
| AC(1) | `product/__main__.py:324-363`；`test_product_cli.py:232-385`。歧義環狀軌跡不給 `--turnaround-km` → `target_gpx_not_round_trip`（`turnaround_unconfirmed`）、exit 0；合法值 → `PlanResult`，`adopted_conditions.route_request.target_gpx_turnaround_km` 與 `route.route_id`／`turnaround_m` 對應；13 個不合法值（≤0、≥總長、非數字、`nan`/`inf` 等）→ `表單錯誤：turnaround_invalid`、exit 2、不呼叫 Planner、不寫 JSON | **PASS** |
| AC(2) | `product/__main__.py:256-291`；`test_product_cli.py:389-472`。追問 → exit 3、stdout 僅有遮蔽後的題目與原樣選項（CL-CONF-13）、不寫 JSON | **PASS** |
| AC(3) | `product/__main__.py:229-253`；`test_product_cli.py:488-571`。`--json` 寫出前再經 `validate_plan_response`（不通過 → exit 4、無輸出、不寫檔）；stdout/stderr 掃描不含路徑、檔名、座標、行程描述、設定值或金鑰 | **PASS** |
| AC(4) | `product/__main__.py:335-336, 366-371`；`test_product_cli.py:61-67, 668-733`。經 CONF-5 的 `backend.load_backend(config, env_file=..., client_factory=..., clock=...)`（`main` 預設 `backend.ENTRY_ENV_FILE`）；所有測試在 `no_network_no_llm` 守衛下以假金鑰與注入 `client_factory` 執行，無網路、無真 Anthropic client | **PASS** |
| AC(5) | worklog §12.4 記錄 K1～K6 與 M1～M14 實際結果；本 reviewer 獨立重做 7 項突變（含 M1 忽略 `--turnaround-km`、M3 印出路徑、K1、K3、K6、M_TWO、M_MSG），全數被抓到 | **PASS** |

### 3.2 DA Record `decision-20261204-issue87-qda.md` §6 六項核對

| §6 項次 | 核對內容與證據 | 結論 |
| --- | --- | --- |
| 1. C-2／CL-CONF-13 | `_questions`（`__main__.py:277-291`）所有輸出先經 `_question_text`（`:256-274`）並累積至 `lines`，任一題為 `None` 即寫 `TX_CLI_PROGRAM` 至 stderr、回傳 exit 4 且 stdout 為空；五個引用樣板與三個固定題目自 `..plan.texts` 匯入（`:63-72, 118-125`），非字面複本（`test_t2_the_templates_are_imported_and_never_copied_as_literals`）；比對為 `prefix + suffix`、非空引用（`len(text) > len(prefix) + len(suffix)`）且恰好一個樣板（`len(matched) != 1` → `None`）；`TX_CLI_QUOTE_HIDDEN`（`:114`）逐字等於 §2.3 第 1 點；reviewer 獨立 T1 情境確認不同哨兵不外洩 | **PASS** |
| 2. C-1／CL-CONF-14 | `_INPUT_OUTCOMES`（`:130`：`refuel_unsupported`、`break_blocked` → exit 2）與 `_OTHER_OUTCOMES`（`:131`：`planner_unavailable`、`preparation_failed` → exit 4）於 `_outcome`（`:303-308`）只輸出 `TX_CLI_NO_RESULT`（`沒有產生 PlanResult：{kind}`），永不輸出 `messages`/`message`；reviewer 獨立驗證含哨兵 `messages` 不輸出且突變 `M_MSG` 被抓到 | **PASS** |
| 3. C-3／CL-CONF-15 | T5（`test_product_cli.py:635-642`）與 T6（`:645-654`）存在並通過；獨立 AST 核對確認 `__main__.py` 唯一底線開頭的 `ast.Attribute` 為 `_held_bytes`（`:315-321`）內的 `backend._staged`（`Load`，`:321`），docstring 引用 `CL-CONF-15`。`product/backend.py` 與 `ff18db9` 位元相同由 git 核對，沙箱內無法執行 git → 記 **NOT VERIFIED**（派工者已於 Run 7 事件 400 核對無差異） | **PASS**（git 位元相同部分 **NOT VERIFIED**，見第 7 節） |
| 4. 範圍 | `ff18db9..e0e69d4` 的 git diff 檔案清單在沙箱內無法執行 git → **NOT VERIFIED**（派工者於 Run 7 事件 400 確認只改 §5.1 三個檔）。worklog 刪除 1 行（Executor 自己的狀態列）見第 5 節與 **R1-87-01** | **PASS（附 Low non-blocking R1-87-01；git diff 部分 NOT VERIFIED）** |
| 5. 突變 | Worklog §12.4 載有 K1～K6 與 M1～M14 實際結果；reviewer 獨立重做 K1、K3 及另 5 項突變（含 K6、M1、M3、M_TWO、M_MSG），全數被測試抓到 | **PASS** |
| 6. H-2 與 H-3 | 見第 4 節高風險類別最低核對 | **PASS**（git 與私有資料項目 **NOT VERIFIED**） |

---

## 4. 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

§6.6 標示之高風險類別為 **H-2**（判定 3.2 第 1 項）與 **H-3**（判定 3.3 第 4 項）；§6.6 未標示 H-4。

### 4.1 H-2（私有騎乘資料與位置）

- **目標 GPX 讀取**：`product/__main__.py:341` 僅透過 `backend.read_target_gpx(inputs.gpx)`（DD-CONF-8）讀取單一路徑，未另行開檔或展開路徑；`_held_bytes` 只從後端記憶體 holder 取位元組。
- **輸出掃描**：stdout 與 stderr 不含路徑、檔名、座標、GPX 內容、引用之行程描述、設定值或金鑰（`test_ac3_the_json_file_passes_validate_and_the_outputs_have_no_location`、T1、T4 與 reviewer 獨立驗證）。
- **合成資料來源**：`tests/test_product_cli.py` 僅使用 `tests/product_synthetic.py` 的合成世界（緯度 ~10°N、經度 ~20°E、2030 年、`合成…` 名稱）與執行時於 `tmp_path` 產生的合成 GPX，不含任何私有資料或 repo 外路徑。
- **未驗證項目**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 沙箱無法執行 git（**NOT VERIFIED**，見第 7 節；Run 7 事件 400 派工者記錄為 0）；真實 GPX／騎乘資料之行為（**NOT VERIFIED**，required authority = acceptor，RB-7）。

### 4.2 H-3（實驗與宣稱的誠信）

- **折返判斷未描述為已驗證**：`product/__main__.py:22-23` 明確記載 `That out-and-back rule is a heuristic with conservative thresholds; it has not been validated with real rides.`；`test_product_cli.py:762-763` 固定 `validated` 只出現在 `has not been validated` 中。
- **受約束用語**：`TX_CLI_QUOTE_HIDDEN`、全部 CLI 固定常數與模組說明均通過 `test_the_module_texts_follow_the_wording_rules`（DD-CONF-19、CL-CONF-8）；未宣稱資料只留在使用者電腦上、未稱 `ETA_safe` 為百分位數或 P90、未稱降雨門檻為官方警特報、未與 Google Maps 比較。
- **結果誠信**：`tests/test_product_cli.py:9-11` 與 worklog §5 明確標示 Planner 回覆為腳本化測試，非語言模型真實行為，亦非 E1 Lite 或 E2 結果。

---

## 5. 對 Executor 兩項註記的判斷

1. **移除 `_UsageError.__init__`、改由 `error.args[0]` 讀取參數名稱**（`product/__main__.py:134-135, 377`）：
   - **判斷：在 §5.2 契約內，非 finding。** DA record §5.3 T6 明確要求 `__main__.py` 全檔以 `_` 開頭的 `ast.Attribute` 恰好一個（`_staged`）。原 `super().__init__(name)` 會產生第二個底線屬性 `__init__`。移除自訂 `__init__` 後，`__main__.py` 內所有 `raise _UsageError(...)`（`:143, 169, 173, 178, 182, 204`）皆傳入固定參數名稱字串，`error.args[0]` 行為、輸出文字與 exit code（2）完全不變，符合 §5.2 第 3 點「其他行為不變」。
2. **worklog 刪除 1 行（Executor 自己的狀態列）**（`docs/governance/records/worklog/issue-87.md:9`）：
   - **判斷：Low、non-blocking finding（`R1-87-01`）。** 見第 6 節。

---

## 6. Findings

| ID | Severity | Blocking | 證據 | 契約條款 | 說明與處置 |
| --- | --- | --- | --- | --- | --- |
| `R1-87-01` | Low | **non-blocking** | `docs/governance/records/worklog/issue-87.md:9`；Run 7 事件 400（「worklog 刪除 1 行（自己的狀態列）」） | `decision-20261204-issue87-qda.md` §5.1（append-only）、§6 第 4 項（「刪除行數 0」） | Targeted correction 在追加 §12 時，同步更新了表頭第 9 行的狀態列（由 `DONE_WITH_CONCERNS` 改為 `DONE`，並於同列括號內保留原本狀態），導致字面上的刪除行數為 1 而非 0。既有內容（§0～§11）與證據均未遺失，屬輕微程序偏差。**Disposition**：`accept-as-is`（無需修改，以免反而增加刪除行）；**Owner**：Orchestrator／Executor（於 P8 記錄即可）。 |

**Blocking findings**：0。
**Routing signals**：0（無契約語義不足或 boundary 疑義）。

---

## 7. NOT VERIFIED 項目

| # | 項目 | 原因 | Required Authority / 補驗來源 |
| --- | --- | --- | --- |
| NV-1 | Git 範圍與凍結檔核對（`git show --name-only ff18db9`、`e0e69d4`；`product/backend.py` 與 `plan/texts.py` 自 `ff18db9^` 起位元相同；FM-6 與凍結檔 diff 為空；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0） | agy 沙箱無法存取主 checkout 的 `.git/worktrees/ag87r1`（`fatal: not a git repository`） | **Dispatcher（Orchestrator）**（Run 7 事件 400 已記錄派工者核對結果：三檔範圍相符、`backend.py`/`texts.py` 無差異、凍結檔為空、私有檔計數 0） |
| NV-2 | 完整 pytest 套件與 `tests/test_app_*.py`（AppTest） | agy 沙箱封鎖 loopback（AppTest 無法執行）且先前 Run 6/7 完整套件在 agy 沙箱會逾時停滯；依派工指示不執行 | **Dispatcher（Orchestrator）**（Run 7 事件 400 已於乾淨 worktree `e0e69d4` 啟動 `fs87c`；Executor 自我驗證報告 `17301 passed`） |
| NV-3 | 本次 R1 派工與 Executor 的執行期 binding 核對 | Bindings §3.3 (3) 與 §3.6 規定由派工者於返回後依 session log 核對並記入 run record | **Dispatcher（Orchestrator）** |
| NV-4 | 真實設定檔、真實 `.env`／Anthropic API、真實 GPX／騎乘資料下之 CLI 行為 | 派工禁止連網、付費呼叫與存取 `data/`、`.env`；本 worktree 亦無該等檔案 | **acceptor**（RB-3、RB-4、RB-7；屬 W-LIVE-2 範圍） |

---

Verdict: PASS
