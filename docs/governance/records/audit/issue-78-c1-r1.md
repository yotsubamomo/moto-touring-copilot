# Independent Audit Record — Issue #78（SPEC-KB v1 KB-2）Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）→ SPEC-KB v1（`docs/governance/records/decisions/derivation-spec-kb.md`：§5 DD-KB-5、DD-KB-6 (1)–(6)、DD-KB-7；§6.0 共通規則；§6.2 KB-2 表；§9；§12；§15 CL-KB-1／CL-KB-2；§16 CL-KB-3／CL-KB-4；`decision-20261203-issue78-qda.md`；`decision-20261203-issue77-qda.md`；`decision-20261117-high-risk-categories.md` §3–§5）→ GitHub Issue #78（內文 UTF-8 SHA-256 `ca47dcf412ab8982f3b5ba43f3f2ebcc0f2b932af6d455376a1b9874f7bf0eb1`） |
| 受審 Subject | detached HEAD `a416df3`（BASE `aa2758e`）；受審實作與修正 commits：`dd01eb0`（新增 `src/moto_copilot/planner/kb_query.py`、`src/moto_copilot/planner/llm/explain_kb.py`、`tests/test_planner_kb.py`；修改 `src/moto_copilot/planner/types.py`、`src/moto_copilot/planner/llm/steps.py`、`src/moto_copilot/planner/assemble.py`、`src/moto_copilot/planner/run.py`）與 `e78db6b`（R1 前依 DA CL-KB-3 的 targeted correction，只修改 `tests/test_planner_pln5.py`、`tests/test_planner_pln2.py`、`tests/test_integration_pln.py`）；`c40a845` 與 `a416df3` 只動 worklog `docs/governance/records/worklog/issue-78.md` |
| Audit 種類與輪次 | Ticket independent audit，**R1，cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（agy，Project Bindings m8／m9 O-7） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` §6 事件 335（前置事件 329、333） |
| 高風險類別 | **H-4**（不合格的出處 fail closed、規則 5 關卡）、**H-3**（出處與宣稱）、**H-2**（送給語言模型的內容） |
| 日期 | 2026-12-03（+08:00） |

---

## 1. Assurance 欄位（Bindings 第 5 節、第 3.3 節）

### (a) Context Independence 四項 Properties（治理 §2.3）

1. **Independent context**：本審查以全新 agy 對話啟動（`--new-project`），不延續先前 session 的脈絡或記憶；bounded pack 只提供契約、受審 subject 識別、Issue #78 原文與 worklog 路徑，不含 Executor 結論。所有判斷均由本 Reviewer 直接讀取 worktree 內追蹤檔案並執行檢查形成。
2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30）與 m9，agy 為 preferred `primary_reviewer`（O-7）。本次派工（Run 7 事件 335）的 session 層級 binding 證據由派工者於本 Reviewer 返回後依 Bindings §3.3 (3) 核對並記入 Run 7 紀錄；本 Reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本 Reviewer 在專用 git worktree（`ag78r1`）內自行讀取原始碼、測試檔、契約與決定紀錄，並在 worktree 內執行目標 pytest，以及於 Reviewer 自有的 agy scratch 目錄內建立暫存複本執行獨立突變測試。未讀取 worktree 以外的 repo 路徑、未存取 `data/`、`.env` 或任何憑證、未呼叫網路或 GitHub、未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本 audit record 由本 Reviewer 自行以 Write 寫入 `docs/governance/records/audit/issue-78-c1-r1.md`，且為 worktree 內唯一新增的檔案，未修改任何既有檔案。

### (b) Model Diversity 與實際模型

- **Executor**：`claude-opus-5-5`／`high`（依 Run 7 事件 329、333 與 `docs/governance/records/worklog/issue-78.md` §2；Executor 的正式 binding 核對由派工者記入 run record，屬本審查 subject 之外）。
- **Primary Independent Reviewer（本審查）**：agy `Gemini 4 Neon (Medium)`（model id `gemini-4-neon-medium`，Medium；本次派工 Run 7 事件 335 的 session 層級 binding 證據待派工者核對並記入 run record）。
- **Model diversity 聲明**：雖兩者設計上分屬不同模型家族，但因本審查無法自行核對雙方的 binding transcript／log，本紀錄**不作 model diversity 宣稱（no model diversity claim）**，待派工者於 run record 補齊 binding 證據後判定。

---

## 2. 審查範圍與實際執行的檢查

### 2.1 讀取的契約與檔案

- 治理與契約：`.claude/agents/gov-primary-reviewer.md`、`docs/governance/project-bindings.md`、`docs/governance/records/decisions/derivation-spec-kb.md`（含 §5、§6.0、§6.2、§9、§12、§15、§16）、`docs/governance/records/decisions/decision-20261203-issue78-qda.md`、`docs/governance/records/decisions/decision-20261117-high-risk-categories.md`（§3–§5）、`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 30、322–334 與 §4、§8.1）、`docs/governance/records/worklog/issue-78.md`。
- 受審程式與上游唯讀檔：`src/moto_copilot/planner/kb_query.py`、`src/moto_copilot/planner/llm/explain_kb.py`、`src/moto_copilot/planner/types.py`、`src/moto_copilot/planner/llm/steps.py`、`src/moto_copilot/planner/assemble.py`、`src/moto_copilot/planner/run.py`、`src/moto_copilot/planner/llm/prompts.py`（唯讀）、`src/moto_copilot/kb/store.py`（唯讀）。
- 測試檔：`tests/test_planner_kb.py`（全文），以及 `tests/test_planner_pln5.py`、`tests/test_planner_pln2.py`、`tests/test_integration_pln.py` 中 CL-KB-3 與 E-9 檢查區塊。

### 2.2 執行的指令與結果

1. **目標 pytest 第一輪（前景，`-q`）**
   - 指令：`python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>/pt1 tests/test_planner_kb.py tests/test_planner_pln5.py tests/test_planner_pln2.py tests/test_integration_pln.py`
   - 結果：**`18 failed, 960 passed in 73.82s`**。
   - 失敗分析：全部 18 筆失敗皆為 `test_lf_line_endings[...]`（`test_planner_kb.py` 3 筆、`test_planner_pln5.py` 7 筆、`test_planner_pln2.py` 5 筆、`test_integration_pln.py` 3 筆），原因皆為 `pln2._git("ls-files", ...)` 在 sandbox 內回傳 exit 128（`fatal: not a git repository: D:/nchu/2026/AIoT/git_repository/moto-touring-copilot/.git/worktrees/ag78r1`），因 worktree 的 `.git` 指向 sandbox 外的主 checkout。所有 960 個功能、Schema、AST、隔離、H-2／H-3／H-4 與 CL-KB-3 測試皆 **PASSED**。
2. **目標 pytest 第二輪（前景，`-rxX`）**
   - 指令：`python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy scratch>/pt2 tests/test_planner_kb.py tests/test_planner_pln5.py tests/test_planner_pln2.py tests/test_integration_pln.py`
   - 結果：**`18 failed, 960 passed in 71.17s`**；0 skipped、0 xfailed、0 xpassed。
3. **xfail／skip 標記掃描**
   - 以 Python 掃描上述四個測試檔中 `\b(xfail|skip|skipif|importorskip)\b`：`tests/test_planner_kb.py`、`tests/test_planner_pln2.py`、`tests/test_integration_pln.py` 為 0 筆；`tests/test_planner_pln5.py` 命中 3 筆皆為區域變數 `skip = set()`（第 479、485、487 行），**無任何 pytest xfail／skip 標記**。
4. **完整 pytest 套件**：**NOT RUN**（依派工指示，因過去在 agy shell 執行完整套件曾卡住，見 Run 6 事件 35、Run 7 事件 23；完整套件結果由派工者另行於 run record 提供）。
5. **工作樹檔案 LF 換行與 SHA-256 獨立核對**
   - 受審 10 個檔（7 個 KB-2 檔＋3 個 CL-KB-3 既有測試檔）在工作樹中皆為純 LF（`b"\r"` 計數為 0），且 SHA-256 與 `worklog/issue-78.md` §11.1、§13.2 所列完全一致。
   - 5 個凍結檔（`src/moto_copilot/planner/llm/prompts.py`、`experiments/e2/prompts.py`、`src/moto_copilot/planner/llm/budget.py`、`src/moto_copilot/planner/llm/transport.py`、`src/moto_copilot/planner/llm/privacy.py`）皆為純 LF，且 SHA-256 與 `tests/test_planner_kb.py:658-664` 的凍結雜湊完全相符。
6. **AST 非頂層匯入檢查（CL-KB-3 禁止以動態匯入、`TYPE_CHECKING` 或函式內匯入規避檢查）**
   - 掃描 6 個 KB-2 原始碼檔：`kb_query.py`、`explain_kb.py`、`steps.py`、`assemble.py`、`run.py` 非頂層匯入皆為空清單；`types.py` 僅有既有的 PLN-2 項目（第 46、47、673 行 `AdoptedRoute`、`RouteFailure`、`PendingPlan`），**無任何 KB-2 相關的規避匯入**。
7. **Git 指令與私有資料閘門（sandbox 限制）**
   - 執行 `git rev-parse HEAD`、`git log`、`git diff`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 皆回報 `fatal: not a git repository: .../worktrees/ag78r1`，記為 **NOT VERIFIED**（見第 6 節）。
8. **獨立定向突變測試（12 項，於 `<agy scratch>/mut_audit/work` 執行 `tests/test_planner_kb.py -x -k "not test_lf_line_endings"`）**
   - 基準：`86 passed, 3 deselected in 23.00s`。
   - 結果：**11／12 KILLED、1 SURVIVED（等價突變）**：

| 編號 | 目標檔與突變 | 結果 | 第一個抓到的測試／說明 |
| --- | --- | --- | --- |
| MUT-1 | `steps.py:353` 略過 `cited_doc_ids` 是否在 `sent_ids` 的核對（改為 `ok = True`） | **KILLED** | `test_ac3_the_step_itself_gives_invalid_output_for_a_code_that_was_not_sent` |
| MUT-2 | `assemble.py:683` 略過 `len(set(cited)) == len(cited) and all(code in given for code in cited)`（改為 `ok = True`） | **SURVIVED（等價）** | 等價突變：`assemble.py:685-687` 僅由 `excerpts`（`doc_id` 不重複）過濾 `x.doc_id in cited`，並核對 `len(citations) == len(cited)`，已同時保證 `cited` 無重複且皆為 `excerpts` 子集合 |
| MUT-3 | `assemble.py:742` 規則 5 拒絕（`rejected`）時仍填入 `citations = cited` | **KILLED** | `test_ac4_a_planner_text_refused_by_rule_5_is_rejected_with_no_citation[cited0]` |
| MUT-4 | `steps.py:377` `kb_excerpts` 空時仍送 `EXPLAIN_KB_SYSTEM` | **KILLED** | `test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2[default]` |
| MUT-5 | `steps.py:217-218` `kb_excerpts` 空時仍於 payload 加入 `"kb_excerpts": []` | **KILLED** | `test_ac1_with_no_excerpt_the_payload_and_the_prompt_are_the_ones_before_kb2[default]` |
| MUT-6 | `kb_query.py:79` 在 `query_terms` 加入數值 `str(route_summary.get("distance_m", 0))` | **KILLED** | `test_ac5_each_kind_of_term` |
| MUT-7 | `explain_kb.py:79` 從 `EXPLAIN_KB_SYSTEM` 拿掉最後一條 `EXPLAIN_SYSTEM` 的「- 」規則 | **KILLED** | `test_ac6_every_rule_of_explain_system_is_in_explain_kb_system_word_for_word` |
| MUT-8 | `kb_query.py:24` 新增 `import logging` | **KILLED** | `test_ac7_kb_query_imports_only_plan_and_the_assembly_by_ast` |
| MUT-9 | `explain_kb.py:27` 新增 `import logging` | **KILLED** | `test_ac7_explain_kb_imports_only_the_llm_package_and_prompts_by_ast` |
| MUT-10 | `steps.py:218` 送出 `kb_excerpts` 時多帶 `title`（H-2） | **KILLED** | `test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations[False]` |
| MUT-11 | `assemble.py:685` `citations` 改依回覆的 `cited_doc_ids` 順序而非 `kb_excerpts` 順序 | **KILLED** | `test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations[False]` |
| MUT-12 | `explain_kb.py:43` 拿掉 DD-KB-7 的「- text 中不寫 doc_id。」 | **KILLED** | `test_ac6_the_dd_kb_7_rules_are_added_word_for_word` |

---

## 3. AC (1)–(8) 與 CL-KB-1／2／3／4 逐項核對

| 項目 | 核對結果 | 證據（file:line／測試） |
| --- | --- | --- |
| **AC (1)** 沒有知識庫時位元相同 | **PASS**（完整 pytest 屬 NOT RUN，由派工者補證） | `types.py:608`（`kb_excerpts=()`）、`types.py:640`（`cited_doc_ids=()`）、`run.py:365`（`PlanContext.knowledge: KnowledgeBase \| None = None` 位於最後欄）、`steps.py:217-219, 232-235, 377`；`test_planner_kb.py:216-265` 全部通過；MUT-4、MUT-5 KILLED |
| **AC (2)** 合成知識庫端到端 `start_plan`→`plan` | **PASS** | `run.py:569-578`、`assemble.py:566-592, 671-749`、`steps.py:217-219, 332-356`；`test_planner_kb.py:269-342` 通過（含直接與澄清兩流程、`citations` 依 `kb_excerpts` 順序且為一般 `dict`、`validate_plan_response == []`）；MUT-10、MUT-11 KILLED |
| **AC (3)** 引用不在 `kb_excerpts` 的代號 → `not_generated`、空 `citations` | **PASS** | 雙層防線：`steps.py:352-353`（`StepFailure("explain", "invalid_output")`）與 `assemble.py:671-690, 707-710`（對任意 `PlannerSteps` 再核對，失敗回傳 `None` → `not_generated`、`citations=[]`）；`test_planner_kb.py:346-436` 全數通過；MUT-1 KILLED |
| **AC (4)** 規則 5 拒絕 → `rejected`、空 `citations` | **PASS** | `assemble.py:736-749`（僅 `PASS` 時賦值 `citations = cited`，`rejected` 保持 `citations = []`）；`test_planner_kb.py:440-448` 通過；MUT-3 KILLED |
| **AC (5)** `query_terms` 五類關鍵字、不含數值／時間／行程描述 | **PASS** | `kb_query.py:33-81`（五類關鍵字、TB-2 規則與結果一致性核對、`assemble._road_list` 重用、`@_no_chain` 與固定錯誤訊息）；`test_planner_kb.py:471-584` 通過；MUT-6 KILLED |
| **AC (6)** `EXPLAIN_KB_SYSTEM` 逐字含 `EXPLAIN_SYSTEM` 全部「- 」規則＋DD-KB-7；兩份 `prompts.py` 位元不變 | **PASS**（git diff 跨 commit 核對屬 NOT VERIFIED，工作樹 SHA-256 已核對） | `explain_kb.py:38-44, 64-81`；獨立腳本確認 17 條 `EXPLAIN_SYSTEM`「- 」規則全數逐字包含（`missing: []`）、新增 5 句串接等於 DD-KB-7 原文（`True`）；`test_planner_kb.py:599-672` 通過；MUT-7、MUT-12 KILLED |
| **AC (7)** 匯入隔離：`kb_query.py`、`explain_kb.py` 不匯入 LLM／HTTP／`logging`；`validator` 不匯入 `planner` | **PASS** | `kb_query.py:24-29`、`explain_kb.py:27-29`；`test_planner_kb.py:683-746`（AST＋`python -I`＋DD-KB-1 `planner` 只匯入 `kb.store`）全數通過；MUT-8、MUT-9 KILLED |
| **AC (8)** 突變涵蓋指定三類 | **PASS** | 本 Reviewer 獨立執行 12 項突變（含未核對 `cited_doc_ids`、`rejected` 填出處、空 `kb_excerpts` 送新提示與加欄位等），11 KILLED＋1 等價突變 |
| **CL-KB-2** 不在 KB-2 新增控制字元過濾 | **PASS** | 檢視 6 個 KB-2 原始碼檔，皆未新增任何控制字元過濾邏輯 |
| **CL-KB-3** 三個既有測試檔四處修改、禁止清單與負面測試不變 | **PASS**（工作樹內容已核對；`git diff dd01eb0..e78db6b` 屬 NOT VERIFIED） | 工作樹核對四處精確符合：`test_planner_pln5.py:660`、`1516-1518`；`test_planner_pln2.py:1581`；`test_integration_pln.py:1984-1985`。`LLM_FILES`、`LLM_ALLOWED_OTHER`、兩個 `CL_PLN_11_FORBIDDEN`、`FORBIDDEN_STDLIB` 與三個負面測試皆完整存在且在 pytest 通過；AST 確認無規避匯入 |
| **CL-KB-4** 不另加額外數字規則句 | **PASS** | `EXPLAIN_KB_SYSTEM` 逐字包含 `prompts.py:264` 既有規則「- 不寫輸入沒有的數字，包括序號與次數。」，DD-KB-7 之外無多餘句子，非 finding |

---

## 4. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-4（決策關卡的 fail-closed 語義）**：
  - `cited_doc_ids` 不在 `kb_excerpts`、重複、超過 3 筆、格式不符（含尾端換行 `fullmatch` 拒絕，見 `types.py:650`）或物件遭 `object.__setattr__` 篡改：在 `steps.py:352-353` 與 `assemble.py:671-690` 兩處 fail closed 為 `invalid_output`／`not_generated` 與空 `citations`（`test_planner_kb.py:346-436` 通過；MUT-1 KILLED）。
  - 規則 5 拒絕 → `rejected`、`planner_text=None`、`citations=[]`，規則 5 核對邏輯本身未改動（`assemble.py:728-749`；`test_planner_kb.py:440-448` 通過；MUT-3 KILLED）。
  - `query_terms` 對規則數目／代碼不一致之候選以固定訊息拒絕，不猜測（`kb_query.py:39-81`；`test_planner_kb.py:549-584` 通過）。
- **H-3（實驗與宣稱的誠信）**：
  - `citations` 僅隨 `attached` 說明輸出，值為被檢索條目的 `{"doc_id", "title", "locator"}` 一般 `dict`，可追溯至條目與出處網址（`assemble.py:685-687`；`test_planner_kb.py:284-290` 通過）。
  - `EXPLAIN_KB_SYSTEM` 逐字保留 LM-10 否定規則與 DD-KB-7；新模組通過 E-7 用語檢查（`test_planner_kb.py:644-652, 748-755` 通過）；docstring 與 worklog 明確區分腳本化 transport 行為與真實語言模型行為，未將 AB-9 或 E2 標記為 PASS。
- **H-2（私有騎乘資料與位置／送給語言模型的內容）**：
  - 送往模型的 `kb_excerpts` 僅含 `doc_id` 與 `excerpt`（`steps.py:218`、`explain_kb.py:48-52`），不送 `title`、`locator`、`source`、`url`；無知識庫或無命中時不送任何知識庫欄位（`test_planner_kb.py:294-302` 通過；MUT-5、MUT-10 KILLED）。
  - 含 `kb_excerpts` 的 payload 仍經 LM-6（`outgoing_problem`、`serialized_problem`），摘要含路徑特徵時回傳 `privacy_block` 且不送出（`steps.py:236-238`；`test_planner_kb.py:327-341` 通過）。
  - 所有測試資料皆為合成代號（`KB-DEMO-*`）、合成地名（「示範…」）與 `https://example.invalid/...`。

---

## 5. 對 Executor Concerns（C-3、C-4）的判定

- **C-3（匯入私有名稱：`types.py:40` 匯入 `kb.store._DOC_ID`；`explain_kb.py:50, 56, 68, 80` 匯入 `prompts._ROLE`、`_COMMON_RULES`、`_schema_text`、`_object`）**：**Within contract，不構成 finding。**
  - 依據：`prompts.py` 依 D-39 與 SPEC-KB §6.0 凍結不得修改，且 DD-KB-7 明文規定 `EXPLAIN_KB_SYSTEM` 由 `prompts.py` 的 `_ROLE`、`_COMMON_RULES` 與 EXPLAIN 規則清單組成；`explain_kb._explain_parts()` 亦在結構不符時於匯入階段立即失敗（fail fast）。`kb/store.py` 屬已結案的 KB-1 且不在 KB-2 可改檔案範圍內，重用 `_DOC_ID` 維持 DD-KB-2 樣式的單一來源且符合 DD-KB-1（只匯入 `kb.store`）。
- **C-4（突變複本排除 `test_lf_line_endings`）**：**Within contract，不構成 finding。**
  - 依據：`test_lf_line_endings` 透過 `git ls-files` 檢查 git index，非 git repository 的暫存突變複本必然無法通過該測試（本 Reviewer 在 sandbox 內的 worktree 亦遭遇相同 git 限制）；排除該項不影響任何功能或安全突變的有效性。

---

## 6. Findings 與 NOT VERIFIED 項目

### 6.1 Findings

- **Blocking findings**：無（0 項）。
- **Non-blocking findings**：無（0 項）。

### 6.2 NOT VERIFIED 項目

| 項目 | 原因 | Required authority |
| --- | --- | --- |
| `git diff aa2758e..a416df3`、`git diff dd01eb0..e78db6b`（確認跨 commit 無其他檔案或凍結檔被修改，以及三個測試檔相對於 `dd01eb0` 的 diff 恰為 CL-KB-3 四處） | Worktree `.git` 指向 sandbox 外的主 checkout，sandbox 內 `git` 回傳 exit 128（`fatal: not a git repository`）；本 Reviewer 已核對工作樹中 10 個受審檔與 5 個凍結檔的 SHA-256 及 CL-KB-3 四處現況 | Orchestrator／dispatcher（於主 checkout 核對） |
| 私有資料閘門 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 | 同上（sandbox 內 `git` 無法存取主 `.git`） | Orchestrator／dispatcher |
| `test_lf_line_endings`（18 個案例）之 git index `i/lf` 檢查 | 同上；本 Reviewer 已以 Python 確認 10 個受審檔與 5 個凍結檔在工作樹中皆為純 LF（無 CR） | Orchestrator／dispatcher |
| 完整 pytest 套件（含 `tests/test_e2_groups.py`、`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 與示範入口測試） | 依派工指示 NOT RUN（過去在 agy shell 執行完整套件會卡住，Run 6 事件 35、Run 7 事件 23）；由派工者另行提供全新 worktree 之完整套件證據 | Orchestrator／dispatcher |
| 本次 agy R1 派工（Run 7 事件 335）之 session 層級 binding 證據 | 依 Bindings §3.3 (3)，由派工者於本 Reviewer 返回後核對 stream-json `init` 與 `--log-file` 並記入 run record | Orchestrator／dispatcher |
| 真實語言模型對 `EXPLAIN_KB_SYSTEM` 之遵循與 AB-9 實際執行（W-LIVE-2） | 超出 KB-2 範圍（KB-2 僅使用腳本化 transport；AB-9 不因本 Ticket 記為 PASS） | acceptor（RB-4）／W-LIVE-2 |

Verdict: PASS
