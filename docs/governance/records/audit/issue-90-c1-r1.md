# Independent Audit Record — Issue #90（KB-3：SKB-AC2 整合測試）— Cycle 1 R1

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-KB v1（`docs/governance/records/decisions/derivation-spec-kb.md` §5 DD-KB-2～DD-KB-9、§6.0 共通規則、§9 SKB-AC2、§15 CL-KB-1～2、§16 CL-KB-3～4、§17 CL-KB-5～7、§18 CL-KB-8～9）→ DA record `docs/governance/records/decisions/decision-20261204-spec-kb-skb-ac2.md` → GitHub Issue #90（body UTF-8 SHA-256 `ff204e4c62c6249b55fd4c236d6e8e9f10d576a44b5e34f368265094db8690e6`，commit `af14556`；§18 CL-KB-8/9 於 `acc1513` 併入契約） |
| Subject | BASE `45e094f`；worktree detached HEAD `3654c2832d89498d1343240fdca98b97a69f63c0`；受審標的限於 commit `b26a53d`（新增 `tests/test_kb_integration.py` 與 `docs/governance/records/worklog/issue-90.md`；`45e094f` 之後交錯的 run-record commits `6ea2dd8`、`acc1513` 與其他並行 work item 不在審查範圍內） |
| Audit 種類 | Ticket independent audit，**R1**，**cycle 1**（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2，Bindings m8） |
| 派工來源 | OC-1 Run 7 Orchestrator，run record `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 393 |
| 高風險類別 | **H-3**（`decision-20261117-high-risk-categories.md` §3.3 第 3 項：驗收陳述的證據與其用語；H-1、H-2、H-4 不涉及，見 `decision-20261204-spec-kb-skb-ac2.md` §5） |
| 審查日期 | 2026-12-04（`+08:00`） |

---

## 1. Assurance（Bindings 第 5 節）

### (a) Context independence 四項 properties

1. **獨立對話與無共享推理脈絡**：本次 R1 以全新 agy 對話（`--new-project`）啟動，未承接 Executor 的對話歷史、中間草稿或內部推理。
2. **隔離工作區**：於專用 git worktree（`ag90r1`，不含 `data/` 與 `.env`）執行唯讀檢視與前景測試，未存取主 checkout 或 repo 外資料。
3. **不採信 Executor 結論為證據**：worklog `docs/governance/records/worklog/issue-90.md` 僅作待驗證陳述，所有檔案內容、雜湊、測試結果、匯入期開檔追蹤與突變測試皆由本審查者自行讀取與重跑驗證。
4. **角色與工具邊界**：agy 為 Bindings m8（run record 事件 30）之首選 `primary_reviewer`；本審查僅產出本份 audit record，未修改或提交任何程式碼、測試、內容檔或契約檔；不使用網路、GitHub API、瀏覽器或 web 工具。本次派工的 binding 證據（Bindings §3.3 (3)、§3.6）由派工者於本 session 返回後核對並記入 run record（事件 393），本審查者記為 NOT VERIFIED（見第 6 節 NV-3）。

### (b) Model diversity

- **Executor**：依 run record 事件 390、392 與 worklog §2 自我觀測為 `gov-executor`（`claude-opus-5-5`／`high`；正式 binding 由派工者核對）。
- **Primary Reviewer**：本 session 為 agy（Gemini 4 Neon Medium；dispatch pack 標示 `gemini-4-neon-medium`，正式 binding 由派工者於返回後核對並記入 run record）。
- 兩者分屬不同模型家族（Anthropic Claude Opus 5.5 vs. Google Gemini 4 Neon Medium）；因本派工之 binding 證據待派工者於返回後確認，在派工者核對完成前不作已最終驗證之 model diversity 宣稱（no verified model diversity claim pending dispatcher binding check）。

---

## 2. 審查範圍與執行之檢查

所有指令均在 worktree 根目錄以 PATH 上的 `.venv` `python` 於前景執行；依工具使用規則，pytest 一律加上 `-p no:cacheprovider --basetemp=<agy scratch 下的獨立目錄>`，且不執行完整套件與 AppTest 測試。突變測試全部在 agy scratch 目錄的獨立副本執行，未修改 worktree 內任何檔案。

### 2.1 檔案完整性、編碼、行尾與雜湊核對

指令：以 Python 讀取 `tests/test_kb_integration.py`、`docs/governance/records/worklog/issue-90.md`、`src/moto_copilot/kb/content/kb-v1.json`、`src/moto_copilot/kb/content/vocabulary-v1.json` 之位元組並計算 SHA-256、BOM、CR 與行數。

| 檔案 | SHA-256 | 位元組 | 行數 | BOM | CR（CRLF） | 核對結果 |
| --- | --- | --- | --- | --- | --- | --- |
| `tests/test_kb_integration.py` | `2fa8ad91ff91149fcc44259c3ff4b2aa19a3e29477675d42c28e763bba14c1ea` | 15,011 | 335 | 否 | 否（LF） | UTF-8、無 BOM、LF 符合 CL-KB-5；雜湊與事件 392 一致；worklog §3 誤記為 270 行（見 **R1-90-01**） |
| `docs/governance/records/worklog/issue-90.md` | `4a456fe9cb34b70e0cb38c7d214d824ff0e95774c8b5091f0bafea8ea2ee9c59` | 16,019 | 120 | 否 | 否（LF） | 與事件 392 雜湊一致 |
| `src/moto_copilot/kb/content/kb-v1.json` | `02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c` | 6,606 | 136 | 否 | 否（LF） | 與 DA record 及 worklog §8 一致 |
| `src/moto_copilot/kb/content/vocabulary-v1.json` | `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66` | 5,216 | 252 | 否 | 否（LF） | 與 DA record 及 worklog §8 一致 |

### 2.2 Git 範圍與私有資料 gate

指令：
`git rev-parse HEAD; git log --oneline 45e094f..HEAD; git show --name-status b26a53d; git diff --name-status 45e094f..b26a53d -- src experiments; git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`

結果：全部失敗（exit 128）：
`fatal: not a git repository: D:/nchu/2026/AIoT/git_repository/moto-touring-copilot/.git/worktrees/ag90r1`

原因：沙箱限制無法存取 worktree `.git` 所指向的外部主倉庫路徑。此項依派工指示記為 **NOT VERIFIED**（見第 6 節 NV-1，required authority = Dispatcher / Orchestrator）。

### 2.3 CL-KB-8 匯入期與收集期開檔路徑核對

指令：在獨立 Python 程序中掛鉤 `io.open`、`builtins.open`、`os.open`，匯入 `tests/conftest.py` 與 `tests/test_kb_integration.py`（含其匯入的 `test_integration_pln`、`test_plan_con1`、`test_routing_engine` 及間接匯入的測試輔助），列出所有非 `.py`/`.pyc`、非 `.venv` 的 repo 內開啟路徑，並檢查是否有 `data/` 或 `.env`。

結果：
- `tests/test_plan_con1.py`（L89、95、96、98）於匯入時讀取：
  - `docs/spec/SPEC-001-plan-schema.md`
  - `docs/governance/records/decisions/derivation-spec-con.md`
  - `docs/governance/records/decisions/derivation-spec-val.md`
  - `docs/governance/records/decisions/derivation-spec-wx.md`
- `tests/conftest.py`（L11）於收集時讀取：
  - `tests/fixtures/contract_v02/mock_dataset.json`（合成資料）
- 命中 `data/` 或 `.env` 之筆數：**0**（`DATA_OR_ENV: []`）。
- 結論：符合 CL-KB-8「不變的部分」。

### 2.4 目標 pytest 與 xfail／skip 標記核對

1. **xfail／skip／SpendAuthorization 掃描**：檢視 `tests/test_kb_integration.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py`、`tests/test_planner_kb.py` 全文：
   - 4 個檔案中均無任何 `xfail`、`skip`、`skipif` 標記。
   - `SpendAuthorization` 在 `tests/test_kb_integration.py` 僅出現於模組 docstring 第 18 行（「and no `SpendAuthorization` is made」），無任何建立或匯入。
2. **第一輪目標測試（`-q`）**：
   `python -m pytest -q -p no:cacheprovider --basetemp="...\scratch\pt1" tests/test_kb_integration.py tests/test_kb_store.py tests/test_kb_vocabulary.py tests/test_planner_kb.py`
   - 結果：`3 failed, 360 passed in 13.87s`。
   - `tests/test_kb_integration.py`、`tests/test_kb_store.py`、`tests/test_kb_vocabulary.py` 全數通過；3 個失敗皆為 `tests/test_planner_kb.py::test_lf_line_endings[...]`（L828 呼叫 `pln2._git("ls-files", "--error-unmatch", ...)`，於沙箱回傳 exit 128 `fatal: not a git repository`，同第 2.2 節沙箱限制；該 3 測試於派工者乾淨 worktree `fs90` 完整套件中皆通過，見事件 393）。
3. **第二輪目標測試（`-rxX`）**：
   `python -m pytest -q -rxX -p no:cacheprovider --basetemp="...\scratch\pt2" tests/test_kb_integration.py tests/test_kb_store.py tests/test_kb_vocabulary.py tests/test_planner_kb.py`
   - 結果：`3 failed, 360 passed in 13.97s`（同上 3 個 git 沙箱失敗；0 xfailed、0 xpassed、0 skipped）。
4. **新檔獨立執行**：
   `python -m pytest -q -rxX -p no:cacheprovider --basetemp="...\scratch\pt3" tests/test_kb_integration.py`
   - 結果：**`6 passed in 1.92s`**（exit 0）。
5. **CL-KB-9 凍結位元組測試**：
   `python -m pytest -q -rxX -p no:cacheprovider --basetemp="...\scratch\pt4" tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`
   - 結果：**`1 passed, 177 deselected in 1.44s`**（exit 0），確認兩個 `prompts.py` 維持凍結位元組。
6. **完整 pytest 與 AppTest**：依工具使用規則於 agy 沙箱 **NOT RUN**；以派工者於乾淨 worktree `fs90`（`b26a53d`，Python 3.11.2 全新 venv，無 `data/`、`.env`）執行之 `17235 passed`（671 秒，exit 0）為正式證據（run record 事件 393；見第 6 節 NV-2）。

---

## 3. CL-KB-5 AC(1)–(9)、CL-KB-6、CL-KB-7、CL-KB-8、CL-KB-9 與 H-3 逐項核對

| 項目 | 契約要求 | 證據（檔案與行號／執行結果） | 判定 |
| --- | --- | --- | --- |
| **AC(1)** 讀入與開檔／環境變數限制 | 以 `test_plan_con1.ROOT`＋repo 相對路徑 `Path.read_bytes()` 讀入兩檔並直交 `load_kb`、`load_vocabulary`；斷言 SHA-256、`KB-v1`／10 筆、`VOCAB-v1`／8 sources／19 options；依 CL-KB-8，新檔與情境執行期間不開其他 repo 檔、不讀環境變數 | `tests/test_kb_integration.py:55-57, 110-131`（`read_content`、`test_ac1_the_two_committed_content_files_are_read_by_kb1`）；`L187-257, 278-287`（`_record_opens` 攔截 `io.open`/`builtins.open`/`os.open`，`_RecordingEnviron` 繼承 `MutableMapping` 涵蓋 `[]`/`get`/`in`/迭代，涵蓋整個 `start_plan(form, ctx)` 期間；斷言 `in_repository == []`、非 `sys.prefix` 僅在 `tmp_path`、`environment == []`）；匯入期追蹤見 §2.3 | **符合** |
| **AC(2)** 情境 | `integ.context` 注入 committed `vocabulary`/`knowledge`、`LlmPlanner(Recorder)` 與 `VocabularyResolver`；`integ.form` 之 `free_text` 僅含三個 landmark 名稱與無數字固定中文句；恰好兩則腳本化回覆（UNDERSTAND 採 `LM-03`/`LM-04`/`LM-02`、`entry_ref_id=None`、`break_requests=[]`、`rest_policy="none"`；EXPLAIN 採指定 JSON）；resolver 核對代號、`target_gpx_ref=None`、`data_mode="snapshot"` 並用 `store_route`；`start_plan` 回傳 `PlanOutcome`、`result_kind="plan"` | `tests/test_kb_integration.py:60-63, 136-184, 187-206, 262-275`；`tests/test_integration_pln.py:337-378`（`plain_reply` 設 `trip_type="round_trip"`、`break_requests=[]`、`rest_policy="none"`）；`test_ac2_...` 另斷言規則 1～3 PASS、規則 4 UNKNOWN、`plan_status == "CONDITIONAL"` | **符合** |
| **AC(3)** 檢索與送出 | transport 呼叫 2 次；第 2 次 system 為 `EXPLAIN_KB_SYSTEM`；`kb_excerpts` 等於 `search(kb, query_terms(...))` 且代號依序字面斷言 `["KB-CWA-POP", "KB-CWA-ALTITUDE", "KB-CWA-SUNTIME"]`；第 1 次 `vocabulary` 的 `ref_id` 集合等於 19 個 option 代號；每次送出過 `outgoing_problem`、`serialized_problem` 且不含 kb-v1 任何 `source.url`；`kb_excerpts` 鍵僅 `["doc_id", "excerpt"]` | `tests/test_kb_integration.py:65, 292-311`（`test_ac3_...` 全數具名斷言並通過） | **符合** |
| **AC(4)** 出處 | `validate_plan_response(result) == []`；`planner_text_status == "attached"`；`citations` 非空且依 `kb_excerpts` 順序為 `KB-CWA-POP`、`KB-CWA-SUNTIME`，各等於 kb-v1 同代號條目之 `{doc_id, title, locator}`、在送出之 `kb_excerpts` 內且 `source.url` 以 `https://` 開頭；`rule5_log` 依序為 template／planner／final_output PASS | `tests/test_kb_integration.py:67, 316-335`（`test_ac4_...` 全數具名斷言並通過） | **符合** |
| **AC(5)** 隔離 | autouse fixture 封鎖 socket 與假 `anthropic` 模組，另有測試確認生效；不建立 `SpendAuthorization` | `tests/test_kb_integration.py:72-105`（`no_network_no_llm`、`test_ac5_the_guards_are_in_effect`）；全文掃描無建立 `SpendAuthorization` | **符合** |
| **AC(6)** 突變 | M1～M3 於 repo 外副本僅跑新檔皆須失敗 | 本審查者自行重跑 M1～M3 全數 KILLED（見第 4 節） | **符合** |
| **AC(7)** 不修改 | subject 只新增新檔與 worklog；`src/`、既有測試、`experiments/`、凍結檔不變 | `git` 檢查於沙箱 **NOT VERIFIED**（NV-1，交派工者核對）；`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 已執行通過（§2.4） | **NOT VERIFIED（git 範圍，見 NV-1）** |
| **AC(8)** 完整 pytest 與 worklog | 完整 pytest 通過（含 CL-KB-9 之 `tests/test_e2_runner.py` 凍結位元組測試）；worklog 列 AC → 測試名稱與兩內容檔 SHA-256 | 完整 pytest 於沙箱 **NOT RUN**，以事件 393 派工者 `fs90` `17235 passed` 為據（NV-2）；worklog §4、§8 已列 AC → 測試名稱與經核對相符之兩內容檔 SHA-256 | **符合（完整套件見 NV-2）** |
| **AC(9) & H-3** 用語與誠信 | 新檔 docstring 與 worklog 寫明：腳本化回覆非語言模型行為、非 AB-9 實跑或 E2 結果、AB-9 不因此記 PASS；路線幾何為合成；知識庫條目為公開出處摘要非本專題驗證事實（DD-KB-9）；CL-KB-7 不複製內容檔內容 | `tests/test_kb_integration.py:1-23` 與 `docs/governance/records/worklog/issue-90.md:90-95` 逐項涵蓋所有必要聲明；無違規用語（未稱 `ETA_safe` 為 P90、未稱降雨提醒為官方警特報、未宣稱配速較 Google Maps 準確）；測試檔除允許之 `doc_id`、詞彙代號與 `FREE_TEXT` 地標名外未複製內容檔文字；H-3 最低核對（`decision-20261117-high-risk-categories.md` §5）成立（惟 worklog §3 行數誤記 270 行，記為 **R1-90-01**） | **符合（除 R1-90-01）** |

---

## 4. 突變測試（獨立重跑 M1～M3 與審查者自訂突變）

本審查者於 agy scratch 目錄（`scratch/mut/`）建立獨立副本（含 `src/`、`tests/`、`pyproject.toml` 與 `test_plan_con1` 所需之 4 份 `docs/` 文件，不含 `data/` 與 `.env`），先驗證基線副本通過，再逐一植入突變並執行測試。

| 突變 ID | 來源 | 植入改動 | 執行目標 | 結果 | 失敗斷言／說明 |
| --- | --- | --- | --- | --- | --- |
| **baseline** | 對照組 | 無改動 | `tests/test_kb_integration.py` | **PASS**（`6 passed in 2.81s`） | 確認副本環境正常 |
| **M1** | CL-KB-5 AC(6) | `kb-v1.json` 全部 10 筆 `tags` 改為 `["unused_tag"]` | `tests/test_kb_integration.py` | **KILLED**（`2 failed, 4 passed in 2.90s`） | `test_ac3_...`（L298 `system_2 == XK.EXPLAIN_KB_SYSTEM`）；`test_ac4_...`（L321 `'not_generated' == 'attached'`） |
| **M2** | CL-KB-5 AC(6) | `vocabulary-v1.json` `"LM-03"` 改為 `"LM-93"` | `tests/test_kb_integration.py` | **KILLED**（`5 failed, 1 passed in 2.12s`） | `test_ac1_the_two_...`（L129 `KeyError: 'LM-03'`）；`test_ac2_...`（L264 `PlannerUnavailable is PlanOutcome`）；`test_ac1_only_...`（L283 同上）；`test_ac3_...`、`test_ac4_...`（`AttributeError`） |
| **M3** | CL-KB-5 AC(6) | `planner/run.py` `_plan` 移除 `if ctx.knowledge is not None:` 檢索區塊（`excerpts` 恆為 `()`） | `tests/test_kb_integration.py` | **KILLED**（`2 failed, 4 passed in 2.90s`） | `test_ac3_...`（L298 `system_2 == XK.EXPLAIN_KB_SYSTEM`）；`test_ac4_...`（L321 `'not_generated' == 'attached'`） |
| **R-M1** | 審查者自訂 | `planner/assemble.py:690` 將 `_citations` 輸出反轉（違反 DD-KB-6 (5) 依 `kb_excerpts` 順序） | `tests/test_kb_integration.py` | **KILLED**（`1 failed, 5 passed in 2.76s`） | `test_ac4_...`（L325 `['KB-CWA-SUNTIME', 'KB-CWA-POP'] == ['KB-CWA-POP', 'KB-CWA-SUNTIME']`） |
| **R-M2** | 審查者自訂 | `planner/kb_query.py:78` 移除 `terms.append(f"status_{status}")` | (a) `tests/test_kb_integration.py`<br>(b) `tests/test_planner_kb.py -k "not test_lf_line_endings"` | (a) SURVIVED（`6 passed in 2.78s`）<br>(b) **KILLED**（`5 failed, 81 passed`） | 非 finding：`kb-v1.json` 依設計不含 `status_*` tag（DA record §2、§4），CL-KB-5 未要求新檔測此項；既有 KB-2 測試 `test_planner_kb.py:281, 429` 確實攔截 |
| **R-M3a** | 審查者自訂 | `planner/llm/steps.py:236-238` 對 `explain_kb` 略過 `outgoing_problem` 與 `serialized_problem` 檢查 | (a) `tests/test_kb_integration.py`<br>(b) `tests/test_planner_kb.py -k "not test_lf_line_endings"` | (a) SURVIVED（`6 passed in 2.76s`）<br>(b) **KILLED**（`test_ac2_h2_lm6_still_checks_the_excerpts_and_nothing_is_sent` 失敗） | 非 finding：`kb-v1.json` 為乾淨公開文字，CL-KB-5 AC(3) 僅要求驗證本情境送出文字通過 LM-6；LM-6 負向阻擋由既有 KB-2 測試攔截 |
| **R-M3b** | 審查者自訂 | `planner/llm/steps.py:218` 於 `payload["kb_excerpts"]` 每項多送 `"title"` 鍵 | `tests/test_kb_integration.py` | **KILLED**（`2 failed, 4 passed in 2.81s`） | `test_ac3_...`、`test_ac4_...`（L321 `'not_generated' == 'attached'`，因 `EXPLAIN_KB_INPUT_SCHEMA` 拒絕多餘鍵並 fail closed） |

---

## 5. Findings

**Blocking findings：0**。
**Routing signals：0**（Executor worklog 的 C-1、C-4 已由 DA 透過 CL-KB-8、CL-KB-9 裁決；C-2、C-3 為說明性質）。

### Non-blocking findings（1 項）

| ID | Severity | Blocking | 證據 | 依據條款 | 所需修正 | Disposition 與 Owner |
| --- | --- | --- | --- | --- | --- | --- |
| **R1-90-01** | Low | Non-blocking | `docs/governance/records/worklog/issue-90.md:39` 記載 `tests/test_kb_integration.py（UTF-8、無 BOM、LF，270 行，6 個測試）`；實測受審檔案為 **335 行**（15,011 位元組，SHA-256 `2fa8ad91ff91149fcc44259c3ff4b2aa19a3e29477675d42c28e763bba14c1ea`，6 個測試） | H-3（紀錄陳述與實測證據一致） | 於 P8 worklog 結案更新時將 §3 的「270 行」更正為「335 行」（不需修改程式碼或測試檔，不延長 cycle） | **Fix in P8 worklog update**；Owner：Executor（由 Orchestrator 於 P8 派工） |

---

## 6. NOT VERIFIED 項目

| ID | 項目 | 原因 | Required Authority |
| --- | --- | --- | --- |
| **NV-1** | `git show --name-only b26a53d`、`git diff --name-status 45e094f..b26a53d -- src experiments`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0，以及 `tests/test_planner_kb.py::test_lf_line_endings`（3 項） | agy 沙箱無法存取 worktree `.git` 所指向之外部主倉庫目錄（`fatal: not a git repository`） | **Dispatcher / Orchestrator**（事件 392 已初核，事件 393 `fs90` 已通過 `test_lf_line_endings`，結案前由派工者確認最終 git gate） |
| **NV-2** | 完整 pytest 套件與 AppTest 測試 | agy 沙箱封鎖 loopback（AppTest 無法執行）且完整 pytest 存在停滯風險，依派工指示不執行；正式證據以事件 393 派工者乾淨 worktree `fs90`（`b26a53d`）之 `17235 passed`（671 秒，exit 0）為據 | **Dispatcher / Orchestrator** |
| **NV-3** | 本次 R1 派工之 binding 證據（Bindings §3.3 (3)、§3.6） | 依派工說明，本 session 的 binding 證據由派工者於返回後自執行紀錄核對並記入 run record | **Dispatcher / Orchestrator** |
| **NV-4** | 真實語言模型遵循 `EXPLAIN_KB_SYSTEM`、AB-9 實際執行、以及 `kb-v1.json` 出處頁面於 2026-12-04 取得後是否變動 | KB-3 僅使用腳本化回覆與合成路線（CL-KB-5 AC(9)、DD-KB-9）；AB-9 不因 KB-3 記為 PASS，真實 API 執行屬 W-LIVE-2 | **Acceptor**（RB-3／RB-4，W-LIVE-2） |

---

Verdict: PASS
