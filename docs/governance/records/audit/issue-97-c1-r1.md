# Independent Audit Record — Issue #97（DOC-14，R1 cycle 1）兼 SPEC-DOC v3.1 Spec Integration Audit

**本 record 同時是 SPEC-DOC v3.1 的 Spec Integration Audit**（單 Ticket fast path，治理 §4.4、§4.7，Bindings 第 5 節，`derivation-ti-j-doc.md` §3）。

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ **SPEC-DOC v3.1**（`docs/governance/records/decisions/derivation-ti-j-doc.md` commit `cc06d0b89db51e3b35eca1d7b0a1df9d68521099`：§2～§9，含 DD-DOC31-1～5、§5.2 區段分配、HR-11／HR-12 v3.1、RS-DOC31-1～8、§5.5 Conclusion、§5.6 逐字文字 V-1～V-5、§6.0、§6.1、§7、§8.1 SDOC31-AC1～AC10、§8.2 排除項、§9 Tracked items）及其修訂引用之 SPEC-DOC v3／v1／v2（`derivation-spec-doc-v3.md` §5～§8、`decision-20261205-spec-doc-v3-phase-acceptance.md`、`derivation-spec-doc.md` §5 與 §15.2）→ G-RB（`decision-20261205-g-rb.md` §2.3 R-C、§3 第 1 項）→ `decision-20261205-ti-j-rb.md` §7 → GitHub Issue #97（DOC-14；內文 UTF-8 SHA-256 `6e683ae579d3d0ef937a040471e155b84bef6593f0ff4a2a721b1c33818589a0`） |
| 受審 subject | BASE：`2c2bc31e7c784cff079edc16527adbd5bb2210b2`；受審 commit：**`f64c74127c77890dcbf6c862253b4c378f7d63b9`**（單一 commit，僅含 `DESIGN.md`、`README.md` 與 `docs/governance/records/worklog/issue-97.md`）。程式凍結於基線 **B4 `058b19eebb58a0e421e9f1a0d14817353377b313`**（B3＝`9fefbb7`）。本審查專用 worktree 的 detached HEAD 為 `cf14ccdb7c090f0dacfdb297a32a1cbbc85495be`（`f64c741` 之後的 record-only commit，不屬受審 subject；派工者證據確認本 worktree 之 `DESIGN.md`、`README.md`、`worklog/issue-97.md` 與 `f64c741` 相同，程式碼等於 B4 `058b19e`） |
| Audit 種類 | Formal work item #97（DOC-14）之 Ticket independent audit（**R1，cycle 1**），**同時作為 SPEC-DOC v3.1 之 Spec Integration Audit**（治理 §4.4、§4.7；`derivation-ti-j-doc.md` §3 指定） |
| 高風險類別 | **H-3**（實際執行與狀態陳述、`citations` 如實記錄、情境設計目的揭露、Snapshot Mode 標示、不宣稱因果）、**H-2**（隱私說明、不得出現由配速導出的值）、**H-1**（憑證說明 HR-15、支出估計值）。H-4 不涉及（程式凍結於 B4，未修改任何程式） |
| 角色 | `primary_reviewer`（agy，Bindings m8／m9 第 3.3 節 O-7） |
| 派工紀錄 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 466 |
| 日期 | 2026-12-05 |

> **範圍聲明**：本審查僅核對 DOC-14（#97）與 SPEC-DOC v3.1 是否符合契約與治理 §4.7 五項範圍。本 record **不判定、亦不將 AB-1～AB-13、OC-1、E1 Lite、E2 或產品標記為 PASS**（AB 與 OC-1 的判定屬 W-OC1-JUDGE，在本 Spec 的 phase acceptance 之後）。

---

## 1. Assurance

### (a) Context independence 四項 properties（治理 §2.3；Bindings 第 3.3、3.7 節）

1. **Independent context**：本審查以全新的 agy 對話（`--new-project`）啟動，未繼承 Executor 或 Orchestrator 的對話歷史。派工包與 worklog 僅作為核對入口，所有結論均由本 reviewer 直接讀取本 worktree 內的追蹤檔案、`.venv/review-base/` 基準複本並自行執行離線檢查與目標測試得出。
2. **Verifiable binding**：agy 自 Bindings m8 起為 preferred `primary_reviewer`（run record 事件 30；Bindings m9 第 3.3 節 O-7）。本次派工（run record 事件 466）之 agy session-level binding 證據由派工者於本 review 返回後依 Bindings 第 3.3 節 (1)、(3) 核對並記入 run record；本 reviewer 標記為 **NOT VERIFIED（pending dispatcher）**。Executor 的 binding 核對已由派工者記於事件 466，屬本審查範圍外。
3. **Autonomous access**：本 reviewer 僅於本專用 worktree 內自主讀取追蹤檔案及派工者置於 `.venv/review-base/` 之唯讀複本，並以本 worktree 的 `.venv` 執行 Python 驗證腳本與目標 pytest；未讀取、未列出、未搜尋 worktree 以外之任何路徑，未存取或探測 `data/` 或 `.env`（本 worktree 不含 `data/` 與 `.env`），無網路連線、無 GitHub 呼叫、未執行 `experiments/` 下任何腳本、未啟動 Streamlit。因專用 worktree 的 `.git` 指向沙箱外的主 checkout，`git` 指令在沙箱內無法執行，所有依賴 git 的核對皆採用派工者主 checkout 證據並記於第 8 節 NV-1。
4. **Self-written record**：本 record 由本 reviewer 自行寫入 `docs/governance/records/audit/issue-97-c1-r1.md`；除本檔外未修改、未 stage、未 commit 任何追蹤中檔案（僅於 agy scratch 目錄寫入暫存驗證腳本、突變測試副本與 pytest `--basetemp`）。

### (b) Model diversity

- **Executor**：依 run record 事件 466（派工者對 subagent transcript 的核對），`gov-executor`（`agent-a95e7a18167b9e00a`）觀測為 `('claude-opus-5-5', 'high')` 400 則、單一組合。
- **Primary Reviewer**：本 session 為 agy Gemini 4 Neon (Medium)（派工指定之 model id 由派工者於事件 466 返回後依 Bindings 第 3.3 節核對）。
- **判定**：在本次 session binding 尚待派工者核對前，**不作 model diversity 宣稱（no model diversity claim）**；Bindings 第 5 節亦未宣告 diversity 要求。

---

## 2. 審查範圍與執行的獨立檢查

### 2.1 測試執行（Targeted pytest；未執行完整套件之原因）

依派工說明與先例（Run 6 事件 35、Run 7 事件 23 與 41），本 reviewer **未執行完整 pytest 套件**，亦未執行 `tests/test_app_*.py`（AppTest 在 agy 沙箱因 loopback 封鎖與 `.venv/tmp` `PermissionError` 曾停滯）。完整套件由派工者於乾淨 worktree、全新 Python 3.11.2 venv 對 `f64c741` 執行 `fs97` 承載：**`17382 passed in 1359.06s`，exit 0**，私有檔計數 0（事件 466；Executor 於工作樹亦報告 `17382 passed in 1333.65s`）。

本 reviewer 於前景執行目標測試並加上 `-p no:cacheprovider --basetemp=<agy scratch>`：

1. **xfail／skip 靜態掃描**：以 Python 掃描全部 12 個目標測試檔（`tests/test_contracts.py`、`test_streamlit_theme.py`、`test_pace_table.py`、`test_sources_road_events.py`、`test_e1_analysis_plan.py`、`test_e1_freeze.py`、`test_e2_analysis_plan.py`、`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`、`test_e2_groups.py`、`test_e2_runner.py`、`test_pln_live.py`）之 `\b(xfail|skip|skipif)\b`，結果為 **0 筆**。
2. **12 檔完整收集嘗試**：
   - 指令：`python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>\pytest_tmp1 <12 files>`
   - 結果：exit 1，收集階段 2 errors：`tests/test_e2_analysis_plan_v2.py`（L62 `git show 4120a26:...`）與 `tests/test_e2_analysis_plan_v3.py`（L81 `git show 22daf32:...`）於模組載入時呼叫 `git show`，在沙箱回傳 `returncode=128`（無法讀取主儲存庫 `.git`）。此 2 檔記為 NOT RUN（NV-2），由派工者 `fs97` 承載。
3. **其餘 10 檔 targeted pytest（`-q`）**：
   - 指令：`python -m pytest -q -p no:cacheprovider --basetemp=<agy scratch>\pytest_tmp2 tests/test_contracts.py tests/test_streamlit_theme.py tests/test_pace_table.py tests/test_sources_road_events.py tests/test_e1_analysis_plan.py tests/test_e1_freeze.py tests/test_e2_analysis_plan.py tests/test_e2_groups.py tests/test_e2_runner.py tests/test_pln_live.py`
   - 結果：exit 1，**`1 failed, 1507 passed in 374.27s (0:06:14)`**。
4. **其餘 10 檔 targeted pytest（`-q -rxX`）**：
   - 指令：`python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy scratch>\pytest_tmp3 <same 10 files>`
   - 結果：exit 1，**`1 failed, 1507 passed in 385.66s (0:06:25)`**（0 xfailed、0 xpassed、0 skipped）。
5. **唯一失敗歸因**：兩次失敗皆為同一測試 `tests/test_e2_groups.py::test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes`（L429 `subprocess.run(["git", "show", "222666a:DESIGN.md"], ...)`，`returncode=128`），屬沙箱無 git 存取所致之已知環境限制，非程式或文件缺陷；其餘 1,507 項測試全數通過。
6. **E-1 引用核對**：以 Python 掃描 `tests/`、`src/`、`app/` 中 `DESIGN\.md|README\.md`（`tests` 27 筆、`src` 26 筆、`app` 0 筆）：唯一讀取 repo `DESIGN.md` 之測試為 `test_e2_analysis_plan_v2.py:74`、`test_e2_analysis_plan_v3.py:94` 與 `test_e2_groups.py:429`，三者皆以 `git show <固定 commit>:DESIGN.md` 讀取歷史版本，不讀工作樹；`README.md` 命中皆為合成暫存檔或註解。與 worklog §9.3 一致。

### 2.2 檔案雜湊、換行與 `.venv/review-base/` 基準驗證

以獨立 Python 腳本（`<agy scratch>\verify_doc14.py`）重算：

| 檔案 | SHA-256 | Bytes | BOM / CR | 核對結果 |
| --- | --- | --- | --- | --- |
| `DESIGN.md` | `b17c157243293456815fe9d0a662ed86fa957bc3ca15687182c7e0bcf37e6889` | 564,224（2,341 行） | False / 0 | 與 worklog 表頭一致（LF） |
| `README.md` | `89ee7aebd3fdb04e55060603eb3f212cdd14e9e1d7d6f24c6448ed8633d6aab3` | 36,332（268 行） | False / 0 | 與 worklog 表頭一致（LF） |
| `docs/governance/records/worklog/issue-97.md` | `1c1b07cf51e44c81e1a06e5629dc3c6d400e3e082dbc9ef5458426fb59e7e7c4` | 53,480（464 行） | False / 0 | 與 run record 事件 466 一致（LF） |
| `docs/governance/records/decisions/derivation-ti-j-doc.md` | `4ac184496c38e73f298c0519e3f004a4e2df287c21aaf51339061dedcff5c703` | 55,435 | False / 0 | 與派工包及事件 464 一致 |
| `.venv/review-base/*`（5 檔） | 逐一比對 `SHA256SUMS.txt` | — | — | **5／5 MATCH** |

### 2.3 逐字文字（V-1～V-5、RS-DOC31-7、RS-DOC31-1(5)）碼位比對

由 `derivation-ti-j-doc.md` §5.6 與 §5.4 程式化擷取基準字串，與 subject 逐碼位（`[ord(c) for c in ...]`）比對：

| 項目 | 目標檔與行號 | 字元長 | 碼位逐字比對 | 附帶條件核對 |
| --- | --- | --- | --- | --- |
| **V-1** | `DESIGN.md:1908`（§12 表尾） | 566 | **EXACT（整行完全相同）** | 3 欄，與 §12 表頭 L1822（3 欄）一致 |
| **V-2** | `DESIGN.md:1799`（§11 W-LIVE-4「- **內部欄位名稱。**」條列） | 131 | **EXACT（子字串逐碼位相同）** | 置於 §11 W-LIVE-4 小節 |
| **V-3** | `DESIGN.md:1936`（Conclusion Future Work 條列末） | 86 | **EXACT（整行完全相同）** | 置於 Future Work 條列 |
| **V-4** | `README.md:44`（結果摘要 W-LIVE-4 段） | 212 | **EXACT（整行完全相同）** | 置於 W-LIVE-4 說明出處條列 |
| **V-5** | `DESIGN.md:1909`（§12 表尾） | 442 | **EXACT（整行完全相同）** | 3 欄，與 §12 表頭一致 |
| **RS-DOC31-7** | `DESIGN.md:7, 1428, 1444` | 229 | **EXACT（三處皆逐碼位相同）** | README 無同類舊句（舊「沒有任何一項是 PASS」在 README 0 筆） |
| **RS-DOC31-1(5)** | `DESIGN.md:1762` | 97 | **EXACT（整行完全相同）** | 位置判斷見第 4 節 C-2 |
| **README 其他 W-LIVE-4 Planner 說明句** | `README.md:264`（AI 使用） | — | **含規定子字串**「說明可能含內部欄位名稱，見 `DESIGN.md` §12」 | L48 僅提 W-LIVE-2／3 之說明，非講 W-LIVE-4 Planner 說明 |

### 2.4 保留區塊 SHA-256 前後比對（AC(9)、E-5）

以 `.venv/review-base/DESIGN.base.md` 與 subject `DESIGN.md` 逐區塊獨立重算 SHA-256（全部 **13／13 位元相同**）：

| 區塊 | 行數（BASE／subject） | 位元相同 | 說明 |
| --- | --- | --- | --- |
| §3 Mermaid 架構圖 | 31／31 | **MATCH** | `baa9c213fd1923ed…`（含尾端 LF；worklog 無尾端 LF 為 `56181664…`，內容同一） |
| §3.1 Mermaid Flowchart | 34／34 | **MATCH** | `6bf381c75126d8c7…` |
| §8 Algorithm 1（第 01～26 行） | 34／34 | **MATCH** | `4d0f167cbdcf91fd…` |
| §13.1 至檔尾 | 347／347 | **MATCH** | `e8d2e24c0099436e…`（與 worklog §9.1 完全同值） |
| Change Log 既有列（表頭至 DOC-13） | 51／51 | **MATCH** | `6d287504330bfbb3…`（僅於表尾新增 L1993 DOC-14 一列） |
| 檔首 2026-12-03 與更早歷史區塊 | 34／34 | **MATCH** | `596a01b1c62d1398…` |
| 檔首 B3 區塊 | 6／6 | **MATCH** | `fbe06d3f92d19581…` |
| §11 E1 Lite 小節 | 106／106 | **MATCH** | `10cbfbffe3991c0b…` |
| §11 E2 小節 | 72／72 | **MATCH** | `70ee5d4f31da84e1…` |
| §11 W-LIVE-2 既有行（移除 L1762 後） | 12／12 | **MATCH** | `75dbccfec296ea66bf459556aa1bf9225a5a627c893593f7de8712a0217ae711`（與 worklog §9.1 完全同值） |
| §11 技術檢查區塊 | 14／14 | **MATCH** | `a3baf28f52fa9d4c…` |
| §1 與 §2 | 84／84 | **MATCH** | `5032c778ba68e067…` |
| §9.3 與 §9.4 | 87／87 | **MATCH** | `b26458beb89566c3…` |

### 2.5 HR-11 12 行指令字串與不重跑條件判斷（AC(5)、SDOC31-AC4）

1. 以程式從 `worklog/20261205-ab12-b4.md` §4（第 1～11 項）與 `worklog/issue-93.md` §6（第 1～12 項）擷取 12 行指令字串，與 `README.md`、`DESIGN.md`（BASE 與 subject）逐字比對：**12／12 完全相同**（第 1～11 項與 `20261205-ab12-b4.md` §4 完全相同；第 12 項 `PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py -- --config <設定檔路徑>` 與 `issue-93.md` §6 完全相同）。
2. BASE 與 subject 兩檔之全部 fenced code blocks 逐字比較：`DESIGN.md`（15 個）**identical=True**、`README.md`（12 個）**identical=True**。
3. 程式凍結條件（E-9）：派工者證據確認 `git diff --quiet 058b19e f64c741 -- src app tests pyproject.toml .streamlit` exit 0，且 W-AB12-B4 受測 commit `8ad5f8d` 程式等於 `058b19e`（`audit/20261205-ab12-b4-c1-r1.md` PASS，事件 461）。
4. **SIA 判斷（HR-11 v3.1 不重跑條件）**：12 行指令字串一字未改且 subject 程式等於 B4，**不重跑條件成立，不需要重跑 How to Run**，引用 W-AB12-B4 適用。HR-12 v3.1 條件（`058b19e` 與 `12b30ad` 在五個路徑 diff exit 0，派工者證據）亦成立，由 W-LIVE-4（`worklog/20261205-live4.md` §21）承載 `--config` 執行紀錄。

### 2.6 §3、§8 對照表函式抽查（34 組）與 Diff 範圍（E-5）

1. **對照表抽查**：於 `src/` 與 `app/` 直接核對 34 組具名檔案與符號（含新增之 `src/moto_copilot/planner/llm/explain_kb.py:38` `_KB_RULES`、`explain_kb.py:9` `EXPLAIN_KB_SYSTEM`、`prompts.py:5` `EXPLAIN_SYSTEM`、`planner/types.py:3` `PlannerSteps`、`planner/llm/steps.py:4` `LlmPlanner`、`budget.py:4` `SpendAuthorization`、`transport.py:8` `AnthropicTransport`、`run.py:4,5,27` `start_plan`／`continue_plan`／`PlanContext`、`guard.py:67` `check_free_text`、`assemble.py:24` `rule5_gate`、`replan.py:3` `plan_rounds`、`kb_query.py:3` `query_terms`、`weather.py:31` `dusk_for_route`、`rule3_provider.py:4` `build_rule3_input`、`kb/store.py:9,1` `load_kb`／`search`、`kb/vocabulary.py:16` `load_vocabulary`、`validator/rule3.py:54` `judge_rule3`、`rule5.py:4` `check_traceability`、`status.py:6` `recommend`、`results.py:3` `make_rule_result`、`sources/road_events.py:22,26,61` `parse_scenario`／`events_for`／`no_source`、`product/backend.py:3,5` `load_backend`／`ConfiguredBackend`、`resolver.py:3` `ProductResolver`、`route_tools.py:4` `ProductRouteTools`、`plan/validate.py:4` `validate_plan_response`、`app/mtc_app/backend.py:7` `ProductBackend`、`results.py:29` `render_weather`、`app/main.py:6` `load_backend`）：**34／34 全部存在**。
2. **Diff 範圍**：`.venv/review-base/name-status.txt` 僅 3 檔（`M DESIGN.md`、`M README.md`、`A docs/governance/records/worklog/issue-97.md`）。`.venv/review-base/subject.diff` 中 `DESIGN.md` 46 個 `-U3` hunks、`README.md` 11 個 `-U3` hunks 經程式逐一對映至所屬章節，全數落在 `derivation-ti-j-doc.md` §5.2 分配位置（原工具報告 §9.4 之 1 hunk 經逐行檢視確認為 §9.5 變更所附之 3 行前文 context，§9.3～§9.4 雜湊位元相同）。

### 2.7 E-10、E-4、E-6 獨立掃描與突變測試（H-1、H-2、H-3）

1. **E-10 舊標記掃描**：
   - B4 現況標記「現況（2026-12-05，程式基線 `058b19e`）」：`DESIGN.md` 75 次、`README.md` 1 次。
   - 非 B4 標記之 `9fefbb7|17377|2bc3ada|現況（2026-12-0`：`DESIGN.md` 26 行（L3, 5, 7, 9, 11, 20, 218, 228, 992, 1097, 1210, 1308, 1378, 1419, 1441, 1448, 1521, 1762, 1763, 1774, 1905, 1909, 1938, 1990, 1992, 1993）、`README.md` 5 行（L15, 48, 72, 78, 133）；全數均為「已更新為 B4（解釋與 B3 差異）」「B3 的歷史歸屬（DD-DOC31-3，已標明）」或「歷史區塊（位元相同）」，無不同基線現況並存。
   - 「沒有任何一項是 PASS」：僅存於 `DESIGN.md` L16, 26, 35, 44 檔首歷史區塊（位元相同），`README.md` 0 筆。
   - 「`citations` 都是空」：`DESIGN.md` L15（歷史）, 228, 992, 1092, 1781（均明標為 B3 上 W-LIVE-2／W-LIVE-3），`README.md` L48（B3 段）。
2. **E-4 用語掃描（全文與 184 行 diff 新增行）**：
   - 全文命中行數：`DESIGN.md` 613 行、`README.md` 40 行，所有詞的 BASE→subject 差額與 worklog §8.2 完全一致。
   - 新增行高風險詞逐筆分類：
     - `P90`（1 行）、`百分位`（1 行）：均為 `DESIGN.md:1908` V-1 逐字「`eta_safe` 是保守估計（`ETA_safe`），不是 P90，也不是任何百分位數」（否定句，符合）。
     - `警特報`（1 行）：`DESIGN.md:992` 既有設計句「氣象署預報與警特報說明」，因同段更新現況標記落於 diff（既有且正確）。
     - `Google`（0 筆新增）、`改善`（0 筆）、`使模型`（0 筆）、`只留在`（0 筆）、`不離開本機`（0 筆）、`FAIL`（0 筆新增）。
     - `因果`（2 行）：`DESIGN.md:1804`（「本文件不寫 DD-KB-7 v1.1 與引用之間的因果（§12）」）與 `DESIGN.md:1909`（V-5「本文件不作因果的陳述」），均為否定揭露，無因果宣稱。
     - `PASS`（20 行）：全數僅用於規則 1～5 三值結果或 audit record 結論（「Independent audit 的結論是 PASS」），**0 處用於 AB、OC-1、E1 Lite、E2 或產品**。
     - `AB-9`（1 行）：`DESIGN.md:1441`「AB-9 與 ⑥ 的證據是否足夠的判定」交 W-OC1-JUDGE，非判定。
     - `live`（25 行）：全數為 `live` 模式（標示 NOT RUN）或檔名／識別字（`20261205-live3.md`、`20261205-live4.md`、`pln_live`、`derivation-w-live-4.md`），**0 處將 Snapshot Mode 寫成 live 或即時結果**。
     - `eta_safe`、`eta_typ`：僅見於 V-1、V-2、V-3 逐字文字（識別字，非數值）；未引用任何 Planner 文字。
3. **E-6 私有資料與憑證掃描（`.venv/review-base/subject.diff` 中 184 行文件新增行）**：
   - 嚴格座標樣式（兩組四位以上小數並列）：**0 筆**。
   - 寬鬆小數樣式 `\b\d+\.\d{4,}\b`：10 行，逐一檢視全部為紀錄中的 US$ 金額（`0.044166`、`0.045592`、`0.049108`、`0.205356`、`0.46264`、`0.510242`、`0.555834`、`0.849108`、`2.112178`、`2.444166`、`5.224340`、`5.780174`、`6.629282`），均與 `worklog/20261205-live3.md` §15.9、`worklog/20261205-live4.md` §23、`derivation-ti-j-doc.md` RS-DOC31-3 相符，非座標。
   - 時刻樣式 `\b[0-2]?\d:[0-5]\d\b`：**0 筆**。
   - `C:/Users`、`C:\Users`、`data/private`、`live2-data`、`cwa-probe-raw`、`evidence/live`、`user-01`、`LIVE2-PROFILE`、`SN-[0-9a-f]{6,}`、`sk-ant-`、`AIza`：全數 **0 筆**。
   - `CWA-`：9 行，全數為知識庫 `doc_id`（`KB-CWA-DUSK`、`KB-CWA-TERRAIN`、`KB-CWA-TOWN`、`KB-CWA-POP`、`KB-CWA-ALTITUDE`）或 tracked item `TI-CWA-LIMIT`，非授權碼。
   - 私有檔計數（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`）：**0**（派工者證據，NV-1）。
4. **高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）**：
   - **H-1**：diff 與新檔無憑證值，`sk-ant-`／`AIza` 0 筆，`.env` 憑證段落未改（HR-15），所有 US$ 金額均明標為估計或上限計入、實際帳單 NOT VERIFIED，無付費 API 呼叫。
   - **H-2**：私有檔計數 0（派工者證據），新增行無座標、時刻、配速、餘裕、涵蓋度數字、行程代號、時間窗、候選數或里程，路線僅寫 D-23 公開地標（埔里酒廠、武嶺），隱私說明未宣稱檔案只留在使用者電腦上。
   - **H-3**：所有結果對應已 closure 之紀錄（W-LIVE-3、W-LIVE-4、W-AB12-B4），Snapshot Mode 明標「資料快照」與「當天取得的快照」，情境設計目的與「與 W-LIVE-3 逐字相同」均已揭露，S-F1 無出處與 G-1 均已寫出，無因果宣稱，無 AB／OC-1 PASS／FAIL，W-LIVE-3／4／W-AB12-B4 均明寫不是 E1 Lite 或 E2 的結果。
5. **掃描器突變測試（`<agy scratch>\mutations\`）**：以 `DESIGN.md` W-LIVE-4 小節為基準（baseline 0 命中），獨立建立 8 份突變檔注入違規內容（M1 `P90`、M2 `live 結果`、M3 時刻 `14:35`、M4 座標 `23.9688, 120.9642`、M5 `新規則使模型引用`、M6 `AB-9: PASS`、M7 `sk-ant-api03-...`、M8 `C:/Users/...`），掃描器攔截 **8／8（100% killed）**。

---

## 3. Ticket #97（DOC-14）§6.1 AC (1)–(12) 逐條核對

| AC | 條件摘要 | 核對證據 | 判定 |
| --- | --- | --- | --- |
| **(1)** | 範圍 (1)–(10) 皆已處理，worklog E-3 變更表逐項列出 | `worklog/issue-97.md` §6.1–§6.10 逐節對應 §5.2 全部位置，本 reviewer 逐節檢視 `DESIGN.md`、`README.md` 與 `subject.diff`（§2.6）吻合 | **成立** |
| **(2)** | 單一基線 B4 標記；E-10 全部分類；無矛盾；README 與 DESIGN 一致 | §2.7 E-10：B4 標記 DESIGN 75 次、README 1 次，非 B4 命中全為歷史歸屬或歷史區塊；`README.md:13-48` 與 `DESIGN.md:3-7, 1376-1444, 1774-1804` 事實與數字一致 | **成立** |
| **(3)** | §3、§8 對照表函式存在於 `058b19e`；表頭寫 B4 與本 worklog | `DESIGN.md:211, 1071` 表頭均寫 `058b19e` 與 `worklog/issue-97.md`；本 reviewer 抽查 34 組檔案／符號 34／34 存在（§2.6）；C-3 判斷見第 4 節 | **成立** |
| **(4)** | §7 含 DD-KB-7 v1.1 與 RS-DOC31-4 依據 record，無效果陳述 | `DESIGN.md:1007` 準確摘要 `explain_kb.py:38-45` 第六條、`prompts.py` 未改、fail closed 不變，列齊 3 份依據 record，明寫「實際執行的觀察只寫在 §11 與 §12」，無效果陳述 | **成立** |
| **(5)** | HR-11 不重跑條件成立、引用 W-AB12-B4、`17382 passed`；HR-12 條件成立；W-LIVE-2 僅為 B3 紀錄 | §2.5：12 行指令逐字相同、fenced blocks 不變、`DESIGN.md:1448, 1469, 1521` 與 `README.md:72, 78, 133` 引用 W-AB12-B4（`17382 passed`）與 W-LIVE-4（`12b30ad`）；W-LIVE-2 皆標為 B3 歷史 | **成立** |
| **(6)** | §11 W-LIVE-3、W-LIVE-4 含 RS-DOC31-1／2 必要元素、V-2 逐字、情境目的與逐字相同、S-F1／G-1、RS-DOC31-3 支出 | `DESIGN.md:1762, 1774-1804`：完整涵蓋 RS-DOC31-1(1)-(5)、RS-DOC31-2(1)-(8)、RS-DOC31-3 金額與計入法；L1799 含 V-2 逐碼位一致；S-F1 無出處與 G-1 見 L1796；未引用 Planner 文字 | **成立** |
| **(7)** | §12 含 V-1、V-5；Future Work 含 V-3；README 含 V-4 及其他句規定子字串 | §2.3：V-1（`DESIGN.md:1908`）、V-5（`DESIGN.md:1909`）、V-3（`DESIGN.md:1936`）、V-4（`README.md:44`）全數逐碼位相同；`README.md:264` 含規定子字串 | **成立** |
| **(8)** | RS-DOC31-7 取代舊 OC-1 句；全文無 AB／OC-1 之 PASS／FAIL | §2.3 & §2.7：RS-DOC31-7 逐碼位出現在 `DESIGN.md:7, 1428, 1444`；舊句僅留檔首歷史區塊（L16, 26, 35, 44）；全文 0 處將 AB 或 OC-1 記為 PASS／FAIL | **成立** |
| **(9)** | 保留區塊位元相同（E-5） | §2.4：全部 13 個保留區塊（含 W-LIVE-2 既有 12 行）BASE vs subject SHA-256 100% MATCH | **成立** |
| **(10)** | §6.0 寫法與隱私：E-4、E-6 命中全部分類、無違反 | §2.7：E-4、E-6 獨立掃描 0 違規，突變測試 8／8 攔截 | **成立** |
| **(11)** | 程式凍結（E-9）；`git diff --name-only` 僅三檔 | `.venv/review-base/name-status.txt` 僅 3 檔；派工者證據確認 E-9 exit 0、`experiments` diff 空、HR-12 diff exit 0（NV-1） | **成立**（git 採派工者證據） |
| **(12)** | 全套 pytest `17382 passed`；私有檔計數 0 | 派工者乾淨 worktree `fs97` on `f64c741`：`17382 passed in 1359.06s`、exit 0、私有檔計數 0（事件 466；NV-1／NV-2）；本 reviewer 10 檔目標測試 1,507 passed（唯一失敗為沙箱無 git） | **成立**（完整套件與 git 採派工者證據） |

---

## 4. Executor Concerns（C-1～C-5）與 Commit 操作之獨立判定

| 項目 | 事實與契約依據 | 獨立判定 |
| --- | --- | --- |
| **C-1**（派工 brief 雜湊值） | Brief 所附 `6e683ae5…` 為 Issue #97 內文 UTF-8 SHA-256（事件 465、466 確認），非 `derivation-ti-j-doc.md` 檔雜湊（`4ac18449…`）。Executor 以 commit `cc06d0b` 之檔案為準並主動記下 | **非 finding**（屬派工 brief 措辭，已由 Orchestrator 釐清，不影響契約與 subject） |
| **C-2**（RS-DOC31-1(5) 位置） | `DESIGN.md:1762` 置於 W-LIVE-2 粗體標題與來源導言段（L1760）及空行（L1761）之後、第一個條列（L1763）之前，與 L1763 無空行。既有 12 行區塊（L1760 與 L1763～L1772）與 E2 邊界保持完整位元相同，提醒語位於 W-LIVE-2 主體最前端，語義完全清楚 | **非 finding**（符合 RS-DOC31-1(5) 意旨，無須移動） |
| **C-3**（§3 L231 `mtc_app/backend.py`） | `DESIGN.md:231` 之 `mtc_app/backend.py`（指 `app/mtc_app/backend.py`，該檔存在）為 BASE 既有文字，與 B4／W-LIVE-3／4／SPEC-KB v1.1 無關。依 DD-DOC31-4「不屬上述原因的修改不做」保留不改 | **非 finding**（嚴格遵守 DD-DOC31-4） |
| **C-4**（README L167、L245） | `README.md:167`（錨點檔）與 `L245`（私有資料夾）保留 W-LIVE-2 原句並明確標示為 B3 紀錄（`W-LIVE-2（B3 上的紀錄）`／`這是 B3 上的紀錄`），因 W-LIVE-3／4 追蹤紀錄未記載該兩項。依 §5.2「紀錄沒有寫的……保留原句，在變更表記『仍然正確』」處理 | **非 finding**（符合 §5.2 規定） |
| **C-5**（§10 L1497 連接埠文字） | `DESIGN.md:1497` 由「以 `--server.port` 指定」改為「各以預設的連接埠依序啟動」，與 `worklog/20261205-ab12-b4.md` §4 #5–#7 一致，且未硬寫埠號 | **非 finding** |
| **Commit 操作**（`git add`＋`git commit --only`） | 因 git `--only` 不接受未追蹤檔案，Executor 先 `git add` 新 worklog 再以 `--only` 提交三檔（暫存區原空，事件 466）。`name-status.txt` 確認最終 commit `f64c741` 僅含該三檔，首行使用 en-dash 且無 Claude／Codex 標記 | **非 finding** |

---

## 5. Spec Integration Audit — SPEC-DOC v3.1（治理 §4.7 五個範圍與 SDOC31-AC1～AC10）

**本 record 同時是 SPEC-DOC v3.1 的 Spec Integration Audit**（單 Ticket fast path，治理 §4.7，`derivation-ti-j-doc.md` §3）。

### 5.1 治理 §4.7 五個範圍逐項結論

1. **範圍 (i) Ticket 的結案與 audit coverage**：SPEC-DOC v3.1 僅有一張 Ticket（DOC-14，Issue #97），符合單 Ticket fast path 條件（`derivation-ti-j-doc.md` §3）。DOC-14 之 §6.1 AC (1)–(12) 與 E-1～E-10 均已於本 R1（兼 SIA）獨立核對成立，無 blocking 或 non-blocking finding；待本 record 提交後由 Orchestrator 依 orch-default §7 完成 #97 結案區塊並交 DA 作 phase acceptance。
2. **範圍 (ii) Spec 層級 AC（SDOC31-AC1～AC10）與 §7 分配**：SDOC31-AC1～AC10 逐條核對見 §5.2（全部成立）。§7 分配給 SPEC-DOC v3.1 的文件部分（AB-12 文件部分、AB-13 pytest／本 SIA／全部 20 份 Spec 涵蓋核對、AB-1／AB-5／AB-9／AB-4／AB-10／AB-11 的文件部分）均有對應證據。`derivation-ti-j-doc.md` §8.2 明列之**已知不在本 Spec 涵蓋內項目**（SPEC-DOC v3 §8.2 全部項目：TI-DOC-SPEC-1、root `CLAUDE.md` Commands、NV-DOC-EXT、#44 C-1、NV-PY、Mermaid GitHub 顯示、知識庫深度是否足夠、Final PPT／Video／截圖、GitHub Issues 狀態、push 與發布；以及 R-C 修正、W-LIVE-4 以外之真實資料／API 表現、引用一般性 V-5、(b) 實際支出與 PlanResult、實際帳單、AB-1～AB-13 與 OC-1 判定、最終合併 commit release gate）**均不記為已涵蓋**。
3. **範圍 (iii) 跨 Ticket 與跨 Spec 的一致性**：
   - **`README.md` vs `DESIGN.md`**：兩份文件均採單一 B4 標記「現況（2026-12-05，程式基線 `058b19e`）」；W-LIVE-4（5 次規劃、citations、支出 US$0.849108、累計 US$6.629282）、W-LIVE-2／W-LIVE-3（B3 歷史紀錄、citations 為空）、W-AB12-B4（11 指令、`17382 passed`）、R-C 內部欄位名揭露與 12 行 How to Run 指令字串完全一致。
   - **文件 vs B4 程式（`058b19e`）**：§3／§8 對照表 34 組抽查符號全數存在於 B4 程式；§7 DD-KB-7 v1.1 與 `src/moto_copilot/planner/llm/explain_kb.py:38-45` 一致；程式凍結於 B4（派工者 E-9 exit 0）。
   - **文件 vs 已 closure 紀錄**：W-LIVE-3、W-LIVE-4、W-AB12-B4、SPEC-KB v1.1 phase acceptance-2、G-RB 及兩個 `probe-20261205-live*.json` 摘要之請求數、規則結果、`doc_id`、US$ 金額與 commit SHA 與文件逐項吻合。
4. **範圍 (iv) 最終 subject 的 verification 與 audit coverage**：受審最終 subject `f64c741` 涵蓋 DOC-14 全部變更；本 record 完成 R1 兼 SIA 獨立核對（檔案雜湊、13 個保留區塊 SHA-256、V-1～V-5／RS-DOC31-7／RS-DOC31-1(5) 逐碼位比對、12 行指令比對、34 組符號抽查、E-4／E-6／E-10 掃描、8 項突變測試、10 檔目標測試 1,507 passed），完整套件（`fs97` `17382 passed`）與 git 邊界／私有檔計數 0 由派工者主 checkout 證據承載（NV-1、NV-2）。
5. **範圍 (v) 全部 20 份 derived Specs 的分配涵蓋核對（SDOC31-AC9）**：詳見 **§5.3 完整涵蓋核對表**——AB-1～AB-13 每一部分均有分配的 owner，**0 缺口**；BLOCKED、NOT RUN 與放掉項目（R-1 依 D-61 放掉）均有明確揭露位置；本核對**不是 AB 判定**。

### 5.2 SDOC31-AC1～SDOC31-AC10 逐條核對

| 編號 | 條件摘要 | 核對證據 | 狀態 |
| --- | --- | --- | --- |
| **SDOC31-AC1** | DOC-14 已結案，R1 已 closure | 本 record 兼作 R1 與 SIA，0 blocking finding；待提交後由 Orchestrator 完成 #97 結案區塊 | **成立**（待 Orchestrator 結案） |
| **SDOC31-AC2** | 兩份文件全用單一 B4 標記，彼此一致並與 §9.7、§11、B4 紀錄一致；B3 事實依 DD-DOC31-3 標明 | §2.7 E-10（DESIGN 75 次、README 1 次；非 B4 命中皆屬歷史或 B3 歸屬）；§5.1(iii) | **成立** |
| **SDOC31-AC3** | 對照表函式存在於 subject；Mermaid 與 Algorithm 1 位元相同；第 01、08、23 行符合 SPEC-DOC v3 | §2.6（34／34 符號存在）；§2.4（Mermaid ×2、Algorithm 1 雜湊 MATCH）；`DESIGN.md:1076, 1083, 1092` 維持 DD-KB-8、TI-CONF-DOC、D-61 寫法 | **成立** |
| **SDOC31-AC4** | 12 行指令字串兩份文件一致且與 W-AB12-B4／issue-93 逐字相同；程式等於 B4（不重跑成立）；HR-12 成立 | §2.5（12／12 完全一致，fenced blocks 不變，不重跑條件成立；HR-12 `058b19e`↔`12b30ad` 派工者證據 exit 0） | **成立** |
| **SDOC31-AC5** | Results 僅含真實執行所得；W-LIVE-3／4 含 §5.4 必要元素，無 §6.0 禁用內容 | `DESIGN.md:1762, 1774-1804`、`README.md:38-48`；§2.7 E-4／E-6 掃描 0 違規 | **成立** |
| **SDOC31-AC6** | V-1～V-5、RS-DOC31-7 逐字出現在指定位置；§9 每個 tracked item 有位置或處置 | §2.3 逐碼位比對全數 EXACT；§9 Tracked items 逐項核對：TI-J-DOC、TI-KB11-DOC（§7 L1007、§9.7 L1403、Change Log L1993）、TI-L3-SCENARIO-DISCLOSE（§11 L1777, 1791、V-5）、TI-LIVE2-SUPERSEDED（L1521, 1762、README L48, 133）、R-C（V-1～V-4）、TI-CONF-CITE-DISPLAY（§12 L1905）、RS-DOC3-2／RS-DOC31-8（§6.3 L873、§9.7 L1411、§10 L1567、§12 L1904）、AB-13 覆蓋核對（本 §5.3）、其餘（TI-KB-DEPTH、R1-93-01、R1-94-01／02、O-1、TI-WLIVE-WORDING、TI-AGY-VERSION、W-OC1-JUDGE、Release gate／RB-1／RB-2）各有既有處置 | **成立** |
| **SDOC31-AC7** | Conclusion 的 Contributions 與 Future Work 符合 CC-DOC3-2 與 §5.5 | `DESIGN.md:1913-1938`：Contribution 4 加一句事實（L1924，無因果）、Future Work 加 V-3（L1936）、L1938 改指向 §11 的 W-LIVE-2～4（B3 兩項、B4 一項） | **成立** |
| **SDOC31-AC8** | 用語、隱私與憑證（E-4、E-6 全文掃描）；私有檔計數 0 | §2.7（0 違規，突變 8／8 攔截）；私有檔計數 0（派工者證據，NV-1） | **成立**（私有檔計數採派工者證據） |
| **SDOC31-AC9** | 全部 20 份 derived Specs 分配涵蓋核對（起自 `issue-96-c1-r1b.md` §5.3） | 見 **§5.3 完整涵蓋核對表**：20 份 derived Specs＋Lightweight work items 涵蓋 AB-1～AB-13，**0 缺口**；SPEC-ACQ 依 D-61 放掉並揭露；非 AB 判定 | **成立** |
| **SDOC31-AC10** | release gate 部分：完整 pytest `17382 passed`、私有資料檢查通過、程式等於 B4 | 派工者 `fs97` on `f64c741`：`17382 passed in 1359.06s`、exit 0、私有檔計數 0、E-9 exit 0（事件 466；NV-1／NV-2） | **成立**（採派工者證據） |

### 5.3 SDOC31-AC9 全部 20 份 Derived Specs 分配涵蓋核對表（治理 §4.7；AB-1～AB-13）

**說明**：以 `docs/governance/records/audit/issue-96-c1-r1b.md` §5.3 之 SKB11-AC6 表（19 份 derived Specs，0 缺口）為起點，依 `derivation-ti-j-doc.md` §8.1 更新以下各列：**W-LIVE-3**（B3，LW-C）、**W-LIVE-4**（原 TBD → B4，**LW-C**，`audit/20261205-live4-c1-r1.md` PASS，事件 462）、**W-AB12-B4**（B4，**LW-C**，`audit/20261205-ab12-b4-c1-r1.md` PASS，事件 461）、**SPEC-KB v1.1**（原 SIA → **PA**，`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md` ACCEPT，事件 456；B4 於 G-RB 事件 463 採用）、**SPEC-DOC v3**（PA-cond）、**SPEC-DOC v3.1**（第 20 份 derived Spec，**SIA**，本 record 審核中）。**SPEC-ACQ** 未 derive（依 D-61 放掉並揭露）。**本表不是 AB 的 PASS／FAIL 判定**（屬 W-OC1-JUDGE）。

狀態代碼：**PA**＝已 SIA closure 且 DA phase acceptance；**PA-cond**＝ACCEPT with conditions；**LW-C**＝Lightweight 已 independent audit closure；**SIA**＝本 Spec（SPEC-DOC v3.1，本次 SIA 審核中，尚待 DA phase acceptance）；**REL**＝放掉並揭露；**NR**＝NOT RUN 並揭露；**ACC**＝acceptor 直接紀錄。

| AB | 分配之 Derived Specs（20 份）與 Lightweight Work Items（證據狀態） | 涵蓋確認與 BLOCKED／NOT RUN／放掉項目之揭露位置 |
| --- | --- | --- |
| **AB-1**（端到端流程 ①–⑧） | **SPEC-R1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**SPEC-CONF**（PA）、**SPEC-DOC v1**（PA）／**v3**（PA-cond）／**v3.1**（**SIA**，文件部分：B4 W-LIVE-4 陳述）；B3 實際執行（歷史，已由 B4 取代）：**W-LIVE-2**（LW-C）、**W-LIVE-3**（LW-C）；B4 實際執行：**W-LIVE-4**（**LW-C**，`audit/20261205-live4-c1-r1.md` PASS，事件 462；B4 於 G-RB 事件 463 採用） | **涵蓋完整（0 缺口）**。R-1 依 D-61 放掉（**REL**），揭露於 `DESIGN.md` 檔首、§8、§9.7、§12 與 `README.md`；`live` 模式真實路線請求（**NR**）揭露於 `DESIGN.md` §9.7、§10、§12 與 `README.md`；Snapshot Mode 標示「資料快照」已寫明。**不因本 Spec 記為 PASS** |
| **AB-2**（FR1 行程描述、追問、來回／單向、期限） | **SPEC-R1**（PA）、**SPEC-CON**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-KB v1**（PA）＋**SPEC-KB v1.1**（**PA**，事件 456，沿用 v1 詞彙表未修改）、**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。僅六個地標有錨點（TI-KB-ANCHOR）與行程描述指定加油 UN-7 已揭露於 `DESIGN.md` §12 與 `README.md` |
| **AB-3**（FR2 歷史 GPX 上傳、合併去重複、Profile 更新、涵蓋度摘要） | **SPEC-B1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**W-ING-SEED**（LW-C） | **涵蓋完整（0 缺口）**。以真實 GPX 經介面上傳與 Profile 更新（**NR**）及手動刪除／恢復（TI-ING-DELETE、CL-ING-5）已揭露於 `DESIGN.md` §9.7、§12 與 `README.md` |
| **AB-4**（FR3 典型與保守 ETA、停等寬放、不稱 P90） | **SPEC-B1**（PA）、**SPEC-RTE**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-DOC v1**（PA）／**v3**（PA-cond）／**v3.1**（**SIA**，含 V-1 `eta_safe` 不是百分位數） | **涵蓋完整（0 缺口）**。保守估計非 P90／非百分位數於 `DESIGN.md` §6.1、§12（V-1）與 `README.md` 揭露 |
| **AB-5**（FR4 氣象署預報與民用暮光終、規則 3、真實預報回應紀錄） | **SPEC-RTE**（PA）、**SPEC-SRC**（PA，含 W-SRC-PROBE／2 LW-C）、**SPEC-WX**（PA）、**SPEC-CONF**（PA）、**SPEC-DOC v3**（PA-cond）／**v3.1**（**SIA**，文件部分：W-LIVE-4 陳述）；B3 實際執行（歷史）：**W-LIVE-2**（LW-C）、**W-LIVE-3**（LW-C）；B4 實際執行：**W-LIVE-4**（**LW-C**，事件 462，當天 3 個請求皆 ok，S-F1 規則 1、3 以當天快照判定） | **涵蓋完整（0 缺口）**。跨縣市限制（TI-SRC-MULTICOUNTY）、預報有效期間、R-1 放掉（**REL**）、氣象署請求上限（NOT VERIFIED，TI-CWA-LIMIT）已揭露於 `DESIGN.md` §9.7、§12 與 `README.md`。**不因本 Spec 記為 PASS** |
| **AB-6**（FR5 沿線加油站與檢查點、逐段油量檢查、封路模擬來源） | **SPEC-RTE**（PA）、**SPEC-CON**（PA）、**SPEC-VAL**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-SRC**（PA） | **涵蓋完整（0 缺口）**。無真實路況來源（規則 4 UNKNOWN）與 R-1 第一次規劃加油（**REL**）已揭露於 `DESIGN.md` §9.7、§12 與 `README.md` |
| **AB-7**（FR6 規則 1–5 三值判定、狀態、重規劃、無可行解、`validator` 匯入限制） | **SPEC-B1**（PA）、**SPEC-CON**（PA）、**SPEC-VAL**（PA）、**SPEC-PLN**（PA）、**SPEC-APP**（PA-cond）、**SPEC-WX**（PA） | **涵蓋完整（0 缺口）**。固定模板規則 5 論證（INV-T）、規則 5 限制 L1～L9、正式入口真實 REPLAN 呼叫（**NR**）已揭露於 `DESIGN.md` §8、§12 |
| **AB-8**（FR7 Profile 區與三畫面、UI-0 Skeleton 通過 UI Delta Review） | **SPEC-UI0**（PA）、**UI Delta Review**（ACC，2026-11-20 ACCEPTED）、**SPEC-APP**（PA-cond）、**SPEC-ING**（PA）、**SPEC-CONF**（PA） | **涵蓋完整（0 缺口）**。UI 實作紀錄（`docs/ui/UI_CR01_DELTA.md` §14）已揭露 |
| **AB-9**（最小領域知識庫與詞彙表＋實際整合） | **SPEC-KB v1**（PA）＋**SPEC-KB v1.1**（**PA**，事件 456，DD-KB-7 v1.1）；B3 實際執行（歷史）：**W-LIVE-2**（LW-C，citations 空）、**W-LIVE-3**（LW-C，`audit/20261205-live3-c1-r1.md` PASS，citations 空）；B4 實際執行：**W-LIVE-4**（**LW-C**，`audit/20261205-live4-c1-r1.md` PASS，事件 462，S-E1～S-E3 與 S-F2 附出處、S-F1 無出處符 G-1）；**SPEC-DOC v3**（PA-cond）／**v3.1**（**SIA**：§7 DD-KB-7 v1.1、§11 W-LIVE-3／4、§12 V-5、TI-KB-DEPTH） | **涵蓋完整（0 缺口）**。知識庫深度缺口 G-1～G-4（D-53，由 acceptor 向老師確認）、引用不保證（V-5）、情境設計目的（TI-L3-SCENARIO-DISCLOSE）與 R-C（V-1～V-4）均已揭露於 `DESIGN.md` §7、§11、§12 與 `README.md`。**不因本 Spec 記為 PASS** |
| **AB-10**（NFR1–NFR5 可追溯、隱私、UNKNOWN、模擬標示） | 全部功能 Specs（B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、ING、CONF、**KB v1**、**KB v1.1**，全數 PA／PA-cond）＋**SPEC-DOC v1**（PA）／**v3**（PA-cond）／**v3.1**（**SIA**：NFR1 fail closed V-5／§7、NFR2 隱私、NFR4 S-F1 規則 4 UNKNOWN、NFR5 資料快照標示）＋release gate 私有資料檢查 | **涵蓋完整（0 缺口）**。第三方外送（Anthropic、氣象署、Valhalla `live`）、不宣稱檔案只留本機、模擬與快照標示均已揭露 |
| **AB-11**（E1 Lite 與 E2 程式、題庫、Oracle、凍結清單與分析計畫） | **SPEC-B1**（PA）、**SPEC-R1**（PA）、**SPEC-E1**（PA）、**FM-20261120-01**（LW-C）、**SPEC-E2**（PA）、**SPEC-WX**（PA）、`derivation-e2-stage2-data.md`（LW-C）、**E2FM-20261129-01**（LW-C）、`derivation-e2-run.md`（LW-C）、**SPEC-DOC v3**（PA-cond）／**v3.1**（**SIA**：RS-DOC31-8） | **涵蓋完整（0 缺口）**。D-39 凍結檔於 SPEC-KB v1.1 未變更（KB7-AC7）；HEAD（`058b19e`）EF-6 指紋差異與重現基線 `73a6bfc` 已揭露於 `DESIGN.md` §6.3、§9.7、§10、§12 與 `README.md` |
| **AB-12**（`README.md` 與 `DESIGN.md` 依實際狀態更新、實際跑過、對照一致、Results 誠實） | **SPEC-DOC v1**（PA）、**SPEC-DOC v2**（PA）、**SPEC-DOC v3**（PA-cond，基線 B3）；B4 實際跑過：**W-AB12-B4**（**LW-C**，`audit/20261205-ab12-b4-c1-r1.md` PASS，事件 461，11 指令）＋**W-LIVE-4**（**LW-C**，事件 462，`--config` HR-12）；B4 文件同步：**SPEC-DOC v3.1**（**SIA**，本 record） | **涵蓋完整（0 缺口）**。已知不在涵蓋內項目（§8.2）與 NOT RUN／NOT VERIFIED 均已揭露；AB-12 在 B4 上之再判定屬 W-OC1-JUDGE（G-RB §3 第 2 項），**不由本 Spec 判定** |
| **AB-13**（整合條件：pytest 全通、release gate 私有檢查通過、每份 Spec SIA closure 與 DA phase acceptance） | 先前 19 份 derived Specs（B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、SRC、WX、E2、DOC v1、DOC v2、ING、KB v1、CONF、DOC v3、**KB v1.1**）均已 SIA closure 且 DA phase acceptance（19／19 PA／PA-cond）；第 20 份 **SPEC-DOC v3.1**（**SIA**，本 record 完成 §4.7 五範圍與全部分配覆蓋核對，待 DA phase acceptance）；**SPEC-ACQ** 未 derive（D-61 放掉並揭露） | **涵蓋完整（0 缺口）**。subject `f64c741`（程式等於 B4）完整 pytest `17382 passed`（派工者 `fs97`）與私有檔計數 0；最終合併 commit 之 release gate 與 OC-1 判定屬後續流程（G-RB §3 第 2、3 項） |

**SDOC31-AC9 核對結論**：全部 **20 份 derived Specs** 與相關 Lightweight work items 合起來完整涵蓋 AB-1～AB-13 每一項的每一個部分，**沒有任何 AB 部分落在所有分配之外（0 缺口）**，所有 BLOCKED、NOT RUN 與放掉項目（含 D-61 放掉之 R-1）均有明確揭露位置。本結論僅確認分配涵蓋，**不是任何 AB 或 OC-1 的 PASS／FAIL 判定**。

---

## 6. Findings

- **Blocking findings：0。**
- **Non-blocking findings：0。**
- **Routing signals：0。**

---

## 7. NOT VERIFIED／NOT RUN 項目

| ID | 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- | --- |
| NV-1 | `git` 相關核對（`git diff --name-status 2c2bc31 f64c741`、`git log 2c2bc31..f64c741`、E-9 `git diff --quiet 058b19e f64c741 -- src app tests pyproject.toml .streamlit`、`experiments` diff 空、HR-12 `058b19e`↔`12b30ad` diff exit 0、私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`＝0、worktree HEAD 與 `f64c741` 受改檔同一） | NOT VERIFIED（由本 reviewer） | 本專用 worktree 之 `.git` 指向沙箱外主儲存庫，依硬禁令不繞過沙箱或存取 worktree 外路徑；已採派工者主 checkout 證據（事件 466）並以 `.venv/review-base/` 基準複本與 `SHA256SUMS.txt` 獨立核對 diff 內容 | Orchestrator（派工者） |
| NV-2 | 完整 pytest 套件（`17382 passed`）、AppTest（`tests/test_app_*.py`）、以及目標測試中依賴 `git show` 之 2 檔（`test_e2_analysis_plan_v2.py`、`test_e2_analysis_plan_v3.py`）與 1 筆測試（`test_e2_groups.py::test_ac1_each_ti_passage_is_word_for_word_design_md_4_2_at_222666a_without_the_status_notes`） | NOT RUN | agy 沙箱封鎖 loopback 且無法執行 `git`，依 tool-use notes 不執行完整套件；由派工者於 `f64c741` 乾淨 worktree、全新 Python 3.11.2 venv 執行之 `fs97`（`17382 passed in 1359.06s`，exit 0，事件 466）承載 | Orchestrator（派工者） |
| NV-3 | 本次派工（run record 事件 466）之 agy session-level binding 證據與 model diversity 確立 | NOT VERIFIED | 依 Bindings 第 3.3 節 (1)、(3) 與派工說明，於本審查返回後由派工者自 stream-json 與 `--log-file` 核對並記入 run record | Orchestrator（派工者） |
| NV-4 | 需私有騎乘資料、憑證、repo 外 evidence 或外部確認之項目（`data/`、`.env`、W-LIVE-2／3／4 repo 外 L0 evidence、API 實際帳單、氣象署請求上限、其他 OS／Python 版本 NV-PY、Mermaid GitHub 顯示、外部連結 NV-DOC-EXT、知識庫深度 D-53、GitHub Issues 關閉與 push／PR／Final Handover） | NOT VERIFIED | 本 worktree 不含 `data/` 與 `.env`，無網路或 repo 外存取授權；均屬 `derivation-ti-j-doc.md` §8.2 已知不涵蓋項或 RB-1～RB-4／RB-7 保留範圍 | acceptor（RB-1～RB-4／RB-7、D-53）；W-OC1-JUDGE（DA） |

---

## 8. 結論

DOC-14（GitHub Issue #97，subject `f64c741`）完整且準確地依 SPEC-DOC v3.1（`derivation-ti-j-doc.md`）將 `DESIGN.md` 與 `README.md` 同步至已採用的程式基線 B4（`058b19e`）。§6.1 AC (1)–(12) 與 Spec 層級 SDOC31-AC1～SDOC31-AC10 全部成立；V-1～V-5、RS-DOC31-7、RS-DOC31-1(5) 逐碼位一致；13 個保留區塊位元相同；12 行 How to Run 指令逐字不變、HR-11 不重跑條件與 HR-12 條件均成立；E-4／E-6／E-10 掃描 0 違規且突變測試 8／8 攔截；治理 §4.7 五個範圍與全部 20 份 derived Specs 分配涵蓋核對（SDOC31-AC9）0 缺口。無 blocking 或 non-blocking finding。本 record 不將任何 AB、OC-1、E1 Lite、E2 或產品記為 PASS。

Verdict: PASS
