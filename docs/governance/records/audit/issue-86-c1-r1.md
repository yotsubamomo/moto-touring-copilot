# Independent Audit Record — Issue #86（SPEC-CONF v1 CONF-5），Cycle 1，R1

## 1. 審查基本資訊與 Assurance

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-CONF v1（`docs/governance/records/decisions/derivation-spec-conf.md` §4、§5 DD-CONF-1、DD-CONF-4、DD-CONF-5、DD-CONF-8、DD-CONF-9、DD-CONF-14、DD-CONF-15、DD-CONF-18、DD-CONF-19；§6.0、§6.5 AC (1)–(15)；§10；§16 CL-CONF-1（AC(14)）；§17 CL-CONF-4（AC(15)）；§18 CL-CONF-6／CL-CONF-7 (1)；§19 CL-CONF-8；§20 CL-CONF-9；§21 CL-CONF-10、CL-CONF-11、CL-CONF-12、TI-CONF-FUEL-FMT）→ DA 裁決 `docs/governance/records/decisions/decision-20261204-issue86-qda.md`（`91fd475`，§3、§6）→ acceptor **D-43**（Q-CONF-1 = (A)）與 **D-45**（`decision-20261127-acceptor-authorizations.md` §12）→ GitHub Issue #86（body UTF-8 SHA-256 `ea6e0e2a4275f666d4d5fb775f392a46c14bf04b697fa8a5a320987bbc43d501`；1 則 comment，Run 7 事件 370） |
| 受審 Subject | detached HEAD `b99eee79f5c0db7a686190b65a424a35df08a3d6`（dedicated worktree）；BASE `0731ca9`；受審 commits：Commit A `a2da0a6`（11 個實作與新測試檔，中間狀態、位元對照 `conf5-impl-held` `820e22b`）、Commit B `cdc357e`（CL-CONF-10／11／12 授權修正 7 個檔＋worklog §12）、Commit C `c39a039`（僅 worklog 12.10 parent 更正）、worklog `0c1282b`（§1–§11）。交錯之非受審 commits（W-ING-SEED-FIX、W-ING-SEED、W-KB-CONTENT、DA 與 run-record commits）不屬本受審範圍 |
| Audit 種類 | **Ticket independent audit，R1，cycle 1**（經一次 targeted correction 後之 R1；**不是** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8） |
| Run Record | `docs/governance/records/run/run-20261127-oc1-run7.md`（本派工＝事件 387；前置相關事件 30、370、377、379、380、385） |
| 參考 Worklog | `docs/governance/records/worklog/issue-86.md`（§1–§12；僅作 Executor 宣稱之輸入，已逐項獨立核對） |
| (a) Context Independence | (1) Fresh context：本次以全新 agy 對話啟動（`--new-project`），未承接 Executor 或 DA 的對話脈絡；(2) Dedicated worktree：於獨立 worktree 進行唯讀審查，不修改任何追蹤檔案，僅自寫本 audit record；(3) Role separation：依 Bindings m8（Run 7 事件 30），agy 為優先 `primary_reviewer`；(4) Binding evidence：本派工（事件 387）之 binding 證據由派工者於本審查結束後依 Bindings §3.3 (3) 與 §3.6 核對並記入 run record，本審查者不自述 binding（記為 NV-3） |
| (b) Model Diversity | Executor（依 Run 7 紀錄與 worklog §2、§12.1）：`claude-opus-5-5`（`high`）；Primary Reviewer（本審查）：agy **Gemini 4 Neon (Medium)**。依 Bindings 第 5 節，本專案未建立 model diversity 主張，本 record **不主張 model diversity**（no model diversity claim） |

## 2. 審查範圍與執行之檢查

本審查於沙箱內採純離線、合成資料方式進行（無網路、無 API／LLM 呼叫、無 GitHub 呼叫、未讀取或列出 `data/` 或 `.env`、未執行 `experiments/` 下任何腳本、未修改任何既有檔案）。

### 2.1 程式碼與規格逐項閱讀

已直接讀取並核對以下工作樹檔案：
- 契約與裁決：`derivation-spec-conf.md`（§1–§21）、`decision-20261204-issue86-qda.md`（全文）、`decision-20261127-acceptor-authorizations.md`（§10–§12，含 D-39、D-43、D-45）、`decision-20261117-high-risk-categories.md`（全文）、`run-20261127-oc1-run7.md`（事件 22–72、332–387）、`.claude/agents/gov-primary-reviewer.md`。
- 實作檔案：`src/moto_copilot/product/keys.py`、`src/moto_copilot/product/backend.py`、`app/main.py`、`app/mtc_app/backend.py`、`app/mtc_app/form.py`、`app/mtc_app/page.py`、`app/mtc_app/session.py`、`app/mtc_app/results.py`、`app/mtc_app/texts.py`、`app/mtc_demo/backend.py`、`experiments/pln_live/live_check.py`（唯讀對照 `load_api_key` 規則）。
- 測試與 worklog：`tests/test_product_backend.py`（全文）、`tests/test_app_product_entry.py`（全文）、`tests/test_planner_pln5.py`（第 635–680、1585–1625 行）、`tests/test_app_page.py`（第 1325–1365 行）、`tests/test_app_results.py`（第 1090–1175 行）、`tests/test_app_weather.py`（第 580–620 行）、`tests/test_app_e2e.py`（第 1095–1155 行）、`docs/governance/records/worklog/issue-86.md`（全文）。

### 2.2 親自執行的指令與測試結果

所有 pytest 皆於前景執行並加上 `-p no:cacheprovider --basetemp=<agy-scratch>`（避免 agy 沙箱對 `.venv/tmp` 的 `PermissionError`）。因 agy 沙箱封鎖 loopback（AppTest 無法執行）且完整套件在沙箱內曾停住，本審查依派工指示**不執行** `tests/test_app_*.py` 整檔、`tests/test_ing_integration.py` 或完整 pytest 套件，該部分由派工者於乾淨 worktree（`c39a039`，無 `data/`、無 `.env`）執行之完整套件結果（Run 7 事件 387：**`17229 passed`**，exit 0，628 秒）提供證據（見 §6.2 NV-2）。

| # | 檢查指令 / 項目 | 結果 |
| --- | --- | --- |
| C-1 | `python -m pytest -q -p no:cacheprovider --basetemp=<agy-scratch>/pt1 tests/test_product_backend.py tests/test_planner_pln5.py` | **553 passed, 7 failed in 12.39s**。唯 7 筆失敗全為 `tests/test_planner_pln5.py::test_lf_line_endings[*]`，原因是沙箱內 `git ls-files` 無法存取 worktree 外的父 `.git` 目錄（`returncode=128`, `fatal: not a git repository`）；`test_product_backend.py`（43 個）與 `test_planner_pln5.py`（含 CL-CONF-10 兩項修訂守衛）之其餘 553 個測試全數通過 |
| C-2 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt2 tests/test_product_backend.py tests/test_planner_pln5.py -k "not test_lf_line_endings"` | **553 passed, 7 deselected in 9.46s**（exit 0；無 xfail／xpass／skip 摘要） |
| C-3 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt3 tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **1 passed, 177 deselected in 1.38s**（exit 0；CL-CONF-7 (1) 凍結提示位元組檢查通過） |
| C-4 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt4 tests/test_app_page.py -k "test_e8_ or test_e9_ or test_e7_ or test_r40_2_"` | **23 passed, 89 deselected in 4.62s**（exit 0；含 E-8 匯入允許清單、`main()` 節點數上限、E-9 不載入 LLM／demo／skeleton、E-7／CL-CONF-8 用語掃描） |
| C-5 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt5 tests/test_app_results.py -k "test_r41_1_the_page_test_differs"` | **1 passed, 106 deselected in 0.91s**（exit 0；R-41-1 還原後 SHA-256 等於 `APP2_PAGE_TEST_SHA256` 且 difflib 起始行等於 10 個期望行號） |
| C-6 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt6 tests/test_app_weather.py -k "test_ac7_cl_conf_9"` | **1 passed, 41 deselected in 0.94s**（exit 0；CL-CONF-9／11 自我檢查 `[5:7]` 與 `== 8` 通過） |
| C-7 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt7 tests/test_app_product_entry.py -k "test_cl_conf_ or test_ac10_ or test_ac6_v1_ or test_ac9_ or test_ac11_ or test_the_new_texts_"` | **11 passed, 29 deselected in 4.33s**（exit 0；共收集 40 個測試，所有非 AppTest 單元、AST、E-9 子行程與 CL-CONF-11／12 測試皆通過） |
| C-8 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<agy-scratch>/pt8 tests/test_app_e2e.py -k "test_ht2_the_entries_do_not_change_sys_path"` | **1 passed, 61 deselected in 0.87s**（exit 0；`app/main.py` 不含 `import sys` 或 `sys.path`） |
| C-9 | `Select-String` 檢查 `xfail\|skip` 標記與 `not_ready_text` 呼叫點；Python 檢查 16 個受審檔之換行位元組 | `tests/test_product_backend.py`、`test_planner_pln5.py`、`test_app_product_entry.py` 皆 0 筆 `xfail`/`skip`/`skipif` 標記；16 個受審實作與測試檔在工作樹皆 `CRLF=0, lone CR=0`（純 LF） |
| C-10 | 獨立突變測試（於 `<agy-scratch>` 暫存複本執行，共 12 項，每項皆先確認基準 `rc=0`） | **12／12 KILLED**（皆 `rc=1` 實際斷言失敗；詳見 §2.3） |
| C-11 | Git 紀錄、commit 檔案清單、Commit A 與 `820e22b` 比對、凍結檔差異與私有資料 gate（`git ls-files`） | **NOT VERIFIED**（沙箱內 `git` 回報 `fatal: not a git repository: …/.git/worktrees/ag86r1`，因父 `.git` 在沙箱外；詳見 §6.2 NV-1） |

### 2.3 獨立突變測試結果（於 `<agy-scratch>` 暫存複本執行）

所有突變皆在 `<agy-scratch>` 下的暫存複本（複製 `src/`、`app/`、`tests/`、`docs/spec/`、`docs/governance/records/decisions/`、`pyproject.toml`、`DESIGN.md`）執行，未碰觸 worktree 任何檔案；每項突變皆於基準通過（`rc=0`）後植入並驗證以 `rc=1` 失敗。

| 編號 | 植入之突變 | 驗證測試 | 結果 |
| --- | --- | --- | --- |
| MU-1 | `product/keys.py`：環境已有 `ANTHROPIC_API_KEY` 時仍讀 `.env` | `test_product_backend.py -k test_ac1_a_key_already_set_opens_no_file` | **KILLED**（`rc=1`） |
| MU-2 | `product/keys.py`：在 `load_api_key` 中 `print(os.environ.get(API_KEY_NAME))` | `test_product_backend.py -k test_ac1_the_key_is_not_in_any_repr_message_or_output` | **KILLED**（`rc=1`） |
| MU-3 | `product/keys.py`：把 `.env` 的所有變數都寫入 `os.environ` | `test_product_backend.py -k test_ac1_only_the_key_line_enters_the_environment` | **KILLED**（`rc=1`） |
| MU-4 | `product/backend.py`：於 `usage()` 中建立第二個 `SpendAuthorization(...)` | `test_planner_pln5.py -k test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` | **KILLED**（`rc=1`） |
| MU-5 | `product/backend.py`：`cap_usd` 改取自 `float(os.environ['CAP'])` | `test_planner_pln5.py -k test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` | **KILLED**（`rc=1`） |
| MU-6 | `product/backend.py`：於 `_make_planner` 中 `from ..planner.llm import prompts` | `test_planner_pln5.py -k test_e9_nothing_outside_planner_llm_imports_it` | **KILLED**（`rc=1`） |
| MU-7 | `app/main.py`：加入 `import sys` | `test_app_e2e.py -k test_ht2_the_entries_do_not_change_sys_path` | **KILLED**（`rc=1`） |
| MU-8 | `app/main.py`：額外匯入 `ConfiguredBackend` | `test_app_page.py -k test_e8_dd_app3_the_imports_of_the_app2_files` | **KILLED**（`rc=1`） |
| MU-9 | `tests/test_app_product_entry.py`：`fi6_own_state` 放寬回子字串 `F.K_GPX in key` | `test_app_product_entry.py -k test_cl_conf_12_the_exclusion_is_only_the_fi6_element` | **KILLED**（`rc=1`） |
| MU-10 | `product/backend.py`：設定檔損壞時 `readiness()` 漏列 `knowledge`（`COMPONENT_CODES[:-1]`） | `test_product_backend.py -k test_ac4_a_broken_configuration_makes_every_component_not_ready` | **KILLED**（`rc=1`） |
| MU-11 | `product/backend.py`：每次 `new_context()` 建立新的 `SpendAuthorization`／`LlmPlanner` | `test_product_backend.py -k test_ac2_two_contexts_share_one_authorization_transport_and_planner` | **KILLED**（`rc=1`） |
| MU-12 | `product/backend.py`：`new_context()` 建構 `ProductResolver` 時不傳 `start_anchor` | `test_product_backend.py -k test_ac14_the_resolver_has_the_profile_start_anchor` | **KILLED**（`rc=1`） |

## 3. §6.5 AC (1)–(15) 逐項核對

| AC | 核對結果 | 證據（檔案：行號／檢查） |
| --- | --- | --- |
| AC(1) | **PASS** | `src/moto_copilot/product/keys.py:28-44` 與 `experiments/pln_live/live_check.py:226-244` 規則完全一致（環境已有則不開檔回傳 `True`；否則以 UTF-8 讀取，僅取 `ANTHROPIC_API_KEY=` 去空白與一層引號寫入 `os.environ`；缺檔／空值／非 UTF-8／資料夾回傳 `False`；不回傳、不印出、不記錄）。`tests/test_product_backend.py:96-156`（C-2 通過）、MU-1～MU-3 確認；AppTest 全文掃描（`test_app_product_entry.py:421-427`）由事件 387 完整套件佐證 |
| AC(2) | **PASS** | `src/moto_copilot/product/backend.py:246-280, 304-313`：在 `load_backend` 中僅於 `config.planner is not None` 且金鑰存在時建立唯一一次 `SpendAuthorization(setting.cap_usd, setting.reference)`、`AnthropicTransport(authorization, client_factory=client_factory)`、`LlmPlanner(transport)`，每次 `new_context` 共用同一物件；`usage()` 回傳 `ledger_for(self._authorization).totals()`；建立失敗或缺少設定／金鑰時 `planner` 列入 `readiness()` 且不建 transport。`app/main.py:32` 以 `st.cache_resource` 快取。`test_product_backend.py:161-223`（C-2 通過）、MU-4／MU-5／MU-11 確認；AppTest 兩次規劃共用（`test_app_product_entry.py:360-372, 408-413`）由事件 387 佐證 |
| AC(3) | **PASS**（AppTest 由事件 387 佐證） | `app/main.py:23-38`、`tests/test_app_product_entry.py:360-429`：`test_ac3_ac2_ac1_through_main_config` 以 `app/main.py --config <tmp_path>` 執行單向與來回各一筆合成規劃，驗證路線確認區塊含 `:blue-badge[資料快照]` 與 `TX_CONF_OSM`、規則 1–4 俱全（規則 4 `UNKNOWN`、`CONDITIONAL`、規則 3 `PASS` 與天氣表一致）、兩組天氣表與 `TX_CONF_HORIZON`、每份 `user_text` 通過 `serialized_problem` 與 `outgoing_problem`（LM-6）、全文用語掃描（CL-CONF-8）。AppTest 執行由事件 387 完整套件 `17229 passed` 佐證 |
| AC(4) | **PASS**（附 Low non-blocking **R1-86-01**） | `app/main.py:29-32`：無 `--config` 使用 `ProductBackend()`（v1 7 項不就緒、`start_plan` 0 次、FI-1 開關可切換）；有 `--config` 且設定檔損壞時 `_config_or_none` 回傳 `None`，`ConfiguredBackend.readiness()` 回傳全部 8 項 `COMPONENT_CODES`（含 `knowledge`「說明用的知識庫」），`page.py:329-333` 轉為 `TX_APP_NOT_READY`，`session.py:145-148` 提前返回不呼叫 `start_plan`。`test_product_backend.py:228-255`（C-2 通過）、MU-10 確認；`test_app_product_entry.py:434-480` 由事件 387 佐證（見 §6.1 R1-86-01） |
| AC(5) | **PASS** | `src/moto_copilot/product/backend.py:140-154, 216-243`：`read_target_gpx` 去前後空白，空字串回傳 `FormExtras(None, None)`，否則僅開啟該一原樣路徑（不展開 `~`／`$VAR`／`%VAR%`／`*`），上限 `MAX_FILE_BYTES + 1`（50 MB），位元組僅存記憶體 `GpxHolder` 並於 `new_context` 移交後清空；回傳 SHA-256 與固定 `GPX_LABEL`（`TX_CONF_GPX_LABEL`）。`form.py:171-185` 將 `FieldValues.gpx` 存為路徑文字之 SHA-256；`session.py:159-173` 在 ER-1 內讀取，失敗回傳 `TX_CONF_GPX_UNREADABLE`、`start_plan` 0 次。CL-CONF-12 排除收緊於 `test_app_product_entry.py:493-537`（僅限 `K_GPX` 與 `$$ID-<hex>-K_GPX` 且 `type(stored) is str and stored == str(path)`）。`test_product_backend.py:260-343`（C-2）、`test_cl_conf_12_the_exclusion_is_only_the_fi6_element`（C-7）與 MU-9 確認；AppTest 由事件 387 佐證 |
| AC(6) | **PASS** | `backend.py:164` 與 `app/mtc_demo/backend.py:54` 設 `live_routing = False`；`form.py:138-141, 164-165, 310-315` 於 `live_routing is False` 時將開關固定為 `True` 且 `disabled=True`，下方顯示 `TX_CONF_SNAPSHOT_ONLY`；`page.py:324-326, 345` 與 `results.py:272-281` 於正式入口 `snapshot_missing` 路線錯誤動作後顯示 `TX_CONF_SNAPSHOT_ONLY`。`test_ac6_v1_and_the_demo_keep_their_switch`（C-7 通過）；`test_app_product_entry.py:566-592` 由事件 387 佐證 |
| AC(7) | **PASS**（瀏覽器紀錄沿用 §7.3，待 NV-1 核對位元） | `app/mtc_app/form.py:58, 299-303`：正式入口（`demo is None`）保留 `st.number_input`，移除 `min_value`/`max_value` 並設 `format="%g"`（`FUEL_FORMAT_FORMAL`），使瀏覽器原樣保留並交由 FI-2 檢查；`test_app_product_entry.py:624-649` 由事件 387 佐證。依 `decision-20261204-issue86-qda.md` §6.2，`form.py` 位元不變時 worklog §7.3 之瀏覽器紀錄（(a)、(b) 已消除）維持有效（位元相同由派工者於 NV-1 補驗）；O-1 歸屬 TI-CONF-FUEL-FMT（不屬 CONF-5） |
| AC(8) | **PASS**（AppTest 由事件 387 佐證） | `session.py:157-170` 將 `read_target_gpx` 與 `new_context` 置於 ER-1 `try/except Exception` 內；`page.py:338-354` 將 `render_plan_result`（含 `backend.place_name` 與 `snapshot_only(backend, demo)`）置於 ER-1 `try/except Exception` 內，例外時清空 `route_area`、呼叫 `S.clear_result()`、僅顯示 `TX_APP_INTERNAL`。`test_app_product_entry.py:668-710` 涵蓋四處注入例外，由事件 387 佐證 |
| AC(9) | **PASS** | 變更之 `app/` 檔無新增任何 `on_click`／`on_change`／`on_submit`／`on_select` callback（僅保留 PG-4 原有 `page.py` 的 `on_click`）；`test_ac9_cl_app13_no_new_element_has_a_callback`（C-7 通過） |
| AC(10) | **PASS** | `app/mtc_app/results.py:165-177, 232-250, 381-391` 與 `texts.py:465`：詞彙表有進入端名稱時顯示 `{name}（進入端：{entry}）`，無名稱時沿用 v1 `TX_ENTRY`。`test_ac10_the_entry_name_and_its_v1_form`（C-7 通過）；頁面對照（`test_app_product_entry.py:580-592`）由事件 387 佐證 |
| AC(11) | **PASS** | `test_ac11_app_reads_no_file_no_environment_and_no_secret`、`test_ac11_e9_importing_mtc_app_page_loads_no_product_no_llm_no_anthropic`、`test_ac11_e9_the_main_entry_imports_load_no_anthropic`（斷言 `HAS_BACKEND True` 且無 `anthropic`/`mtc_demo`/`ui0_*`/`experiments`）、`test_ac11_e9_the_check_catches_what_it_must`（C-7 全部通過）；`test_product_backend.py:422-465`（C-2 通過）；`test_app_page.py` 既有 E-8／E-9（C-4 通過） |
| AC(12) | **PASS**（由事件 387 佐證） | `app/mtc_demo/backend.py:54, 115-117` 僅新增 `live_routing = False` 與 `read_target_gpx` 回傳 `self.form_extras()`；示範入口全部既有測試於事件 387 派工者乾淨 worktree 完整套件 `17229 passed` 通過 |
| AC(13) | **PASS** | Worklog §7.2（M1–M12）與 §12.7（N1–N13、M1）涵蓋全部要求項目；本審查於 §2.3 獨立執行 MU-1～MU-12，12／12 KILLED |
| AC(14) | **PASS** | `src/moto_copilot/product/backend.py:253-254` 以 `start_anchor=profile.start_anchor` 建構 `ProductResolver`（CL-CONF-1）；`test_product_backend.py:347-364`（C-2 通過）與 MU-12 確認 |
| AC(15) | **PASS** | `src/moto_copilot/product/backend.py:191-198`：`profile_summary()` 固定回傳 `None`，`profile_store()` 回傳 `c.store`，頁面依 BE-4 `summary_from_store` 顯示（CL-CONF-4 (3)）。`test_product_backend.py:366-370`（C-2 通過）；`test_app_product_entry.py:818-825` 由事件 387 佐證 |

## 4. `decision-20261204-issue86-qda.md` §6.6 七項核對

1. **`tests/test_planner_pln5.py`（CL-CONF-10）**：已逐行檢視第 643–669 行（`test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`）與第 1595–1616 行（`test_e9_nothing_outside_planner_llm_imports_it`）。新規則逐項符合 §2.4：全 `src/moto_copilot` 恰好一個 `SpendAuthorization` 呼叫、位在 `product/backend.py` 之 `FunctionDef`/`AsyncFunctionDef` 本體內、無 keyword 引數、恰好兩個 `ast.Attribute` 位置引數依序為 `cap_usd`、`reference`；`planner/llm/` 外僅 `moto_copilot.product.backend` 可匯入 `planner.llm`，且只限 `budget`、`transport`、`steps`；兩者對 `app/*.py` 的檢查一字未改；C-2 與 MU-4～MU-6 確認通過。（註：commit-level `git diff` 確認未觸及本檔其他行數列於 NV-1。）
2. **`tests/test_app_page.py`（CL-CONF-11）**：第 1349–1351 行於 `_allowed` 的 `return False` 前插入 3 行，與 §3.2 逐字、縮排（4／8 空白）完全一致。經 C-5 執行 R-41-1 守衛通過，以 `APP2_PAGE_TEST_SHA256` 密碼學證明本檔相對於 APP-2 沒有任何授權外變更。
3. **`tests/test_app_results.py`（CL-CONF-11）**：第 1101 行 `APP2_PAGE_TEST_SHA256` 仍為 `7ffad655527add0f7e905c7e44e9056f58f1c7b1a124f52909cd87670515ba98` 未改；`AUTHORIZED_LINES`（第 1102–1150 行）既有 7 對保留，第 8 對（第 1141–1149 行）與 §3.3 逐字相符；第 1164 行期望起始行清單為 `[321, 511, 1045, 1160, 1307, 1310, 1346, 1448, 1496, 1499]`（原 9 個加 `1346`，落在 APP-2 `_allowed` 本體內）。經 C-5 與 C-7（`test_cl_conf_11_the_eighth_pair_is_strictly_inside_allowed`）通過。（註：commit-level `git diff` 確認無其他變更列於 NV-1。）
4. **`tests/test_app_weather.py`（CL-CONF-11）**：第 588–611 行 `test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` 僅改 `[5:7]`（第 601 行）、`== 8`（第 602 行）與 docstring 引用 CL-CONF-11（第 589–593 行）；C-6 通過。（註：commit-level `git diff` 確認無其他變更列於 NV-1。）
5. **`app/main.py`（§3.6）、測試不開 repo 根目錄 `.env`、N1–N13**：`app/main.py:1-40` 使用 `argparse.ArgumentParser(add_help=False, allow_abbrev=False)` 與 `parse_known_args()`、無 `import sys`（C-8、MU-7）、無 `os`/`open`/`print`/`logging`、僅從 `moto_copilot.product.backend` 匯入 `ENTRY_ENV_FILE, load_backend`（C-4、MU-8）、以 `st.cache_resource(load_backend)(config, env_file=ENTRY_ENV_FILE)` 包於既有 `try` 內（PG-5）；`mtc_app` 匯入合併為一行以符合既有 8 節點限制（C-4 通過）。測試中 `test_product_backend.py` 全使用 `tmp_path` 之合成 `.env`（第 467–469 行僅比對 `ENTRY_ENV_FILE == ROOT / ".env"` 不開檔）；`test_app_product_entry.py` 之 `via_main` 於所有 `--config` 測試皆替換 `ENTRY_ENV_FILE` 為 `entry.env` 並設定假金鑰、包裝 `load_backend` 注入 `client_factory` 並清除 `st.cache_resource`（無 `--config` 案例見 R1-86-01）。Worklog §12.7 記錄 N1–N13 與 M1 結果；本審查另以 §2.3 MU-1～MU-12 獨立確認關鍵守衛有效。
6. **Commit A 與 `820e22b` 的 11 個檔位元相同**：因沙箱無法執行 `git`，列為 **NOT VERIFIED**（NV-1），由派工者於主環境補驗。
7. **H-1 審查**：見 §5。

## 5. 高風險類別最低核對範圍（`decision-20261117-high-risk-categories.md` §5）

- **H-1（憑證、機密與付費呼叫）**：已核對。`product/keys.py` 僅於環境未設 `ANTHROPIC_API_KEY` 時以 UTF-8 讀取呼叫者給定之 `env_file`，只載入該一變數，不回傳、不印出、不寫 log 或例外；`product/backend.py` 僅於 `_make_planner` 函式內建立唯一一個 `SpendAuthorization(setting.cap_usd, setting.reference)`（額度與出處皆來自設定檔，且 `transport.py` 固定端點未改）；`repr` 與例外訊息均無金鑰、路徑或設定值；`app/` 無 `os.environ`/`os.getenv`/`st.secrets`/`dotenv`/`open`；所有受審檔與測試中無真憑證值，測試全注入 `client_factory` 與假金鑰 `sk-test-not-a-key`。`git ls-files` 機密與私有資料 gate 列於 NV-1。
- **H-2（私有騎乘資料與位置）**：已核對。`read_target_gpx` 僅開啟單一原樣路徑（不展開 `~`/環境變數/萬用字元、不列目錄）、上限 50 MB、位元組僅存記憶體 `GpxHolder` 並於規劃後釋放；`target_gpx_ref` 為 SHA-256、`target_gpx_label` 為固定文字、`FieldValues.gpx` 為路徑文字之 SHA-256；CL-CONF-12 排除嚴格限於 FI-6 元件自身狀態且值等於輸入文字；送往 LLM 的每份 `user_text` 經 `planner.llm.privacy`（LM-6）檢查；測試資料全為合成（10°N、20°E、2030 年、`合成…`、`tmp_path`）。私有資料 `git ls-files` gate 列於 NV-1；真實資料行為列於 NV-4。
- **H-3（用語與宣稱誠信）**：已核對。`app/mtc_app/texts.py:460-465` 新增之 5 項常數與 DD-CONF-18 逐字相同，通過 `test_the_new_texts_are_word_for_word_dd_conf18`（C-7）及 `test_e7_no_forbidden_wording_in_the_page_texts`／`test_r40_2_no_forbidden_wording`（C-4）；worklog 未虛構任何測試或真實執行結果。
- **H-4（決策關卡的 fail-closed 語義）**：已核對。設定檔損壞 → 8 項全列不就緒、`start_plan` 0 次；`planner` 缺失／無金鑰／建立失敗 → `planner` 不就緒、`new_context` raise 固定訊息 `RuntimeError`；配速表版本中途變更 → `new_context` fail closed；目標 GPX 不可讀或超限 → `TX_CONF_GPX_UNREADABLE`、`start_plan` 0 次；`live_routing = False` 時 Snapshot Mode 固定開啟且每次重設、`snapshot_missing` 附 `TX_CONF_SNAPSHOT_ONLY`；讀 GPX、`new_context`、`place_name`、`snapshot_only` 例外皆由 ER-1 清空結果並僅顯示 `TX_APP_INTERNAL`。

## 6. Findings 與 NOT VERIFIED 項目

### 6.1 Findings

| ID | Severity / Blocking | 依據契約 | 證據 | 說明與處置 |
| --- | --- | --- | --- | --- |
| **R1-86-01** | **Low（non-blocking）** | `decision-20261204-issue86-qda.md` §6.2（H-1 條件與 AC(4)）、`worklog/issue-86.md` §12.5 | `tests/test_app_product_entry.py:215-227`（`via_main`）、`tests/test_app_product_entry.py:456-467`（`test_ac4_main_without_config_is_v1`） | `via_main` 僅在 `entry is not None` 時才 monkeypatch `B.ENTRY_ENV_FILE` 與 `B.load_backend`。`test_ac4_main_without_config_is_v1` 以 `run(None, argv)` 呼叫時未包裝 `load_backend`，導致第 466 行 `assert seen == []` 為空洞斷言（worklog §12.5 亦據此宣稱 `load_backend` 未被呼叫）。不構成 blocking 之理由：(1) `app/main.py:29-30` 在 `config is None` 時確實走 `ProductBackend()`，未呼叫 `load_backend` 亦未開啟 `.env`；(2) 若 `main.py` 誤建 `ConfiguredBackend`，同一測試第 462 行（7 項不就緒）與第 467 行（開關非 disabled）仍會失敗攔截。**建議修正**：於 `via_main` 中即使 `entry is None` 亦攔截 `B.load_backend`（記錄呼叫或直接失敗）並重導 `B.ENTRY_ENV_FILE`。**Disposition**：`accept-as-is`（列入後續已授權之測試維護）；**Owner**：`Executor / Orchestrator` |

（Blocking findings：0；Routing signals：0。）

### 6.2 NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態與原因 | Required Authority / 補充證據 |
| --- | --- | --- | --- |
| NV-1 | Git 歷史與範圍核對：Commit A（`a2da0a6`）與 `conf5-impl-held`（`820e22b`）之 11 檔位元相同；Commit A／B（`cdc357e`）／C（`c39a039`）之實際修改檔案清單；`tests/test_planner_pln5.py`、`test_app_results.py`、`test_app_weather.py` 無授權外變更；D-39 凍結檔與 `ingest/`、`pace/`、`contracts/`、`experiments/`、`planner/llm/` 差異為空；私有資料 gate（`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0） | **NOT VERIFIED by Reviewer**：agy 沙箱無法存取工作樹外之父 `.git` 目錄（`fatal: not a git repository: …/.git/worktrees/ag86r1`） | **Orchestrator / 派工者**於主環境補驗並記入 run record |
| NV-2 | AppTest 測試（`tests/test_app_product_entry.py` 中 29 個 AppTest 案例、`tests/test_app_page.py`、`tests/test_app_results.py`、`tests/test_app_weather.py`、`tests/test_app_e2e.py`、`tests/test_ing_integration.py`）與完整 pytest 套件（含 git 相關之 `test_lf_line_endings`） | **NOT RUN by Reviewer**：agy 沙箱封鎖 loopback（AppTest 無法執行）且完整套件在沙箱內曾停住 | 已由派工者於乾淨 worktree（`c39a039`，無 `data/`、無 `.env`）執行完整套件 **`17229 passed`**（Run 7 事件 387，exit 0，628 秒）提供證據 |
| NV-3 | 本次 R1 派工（Run 7 事件 387）之 binding 證據 | **NOT VERIFIED by Reviewer**：依 Bindings §3.3 (3) 與 §3.6 由派工者於本審查結束後核對並記入 run record | **Orchestrator / 派工者** |
| NV-4 | 真實 `.env`、真實 Anthropic API 呼叫、真實私有騎乘資料／設定檔與 `streamlit run app/main.py -- --config` 實機啟動 | **NOT VERIFIED**：CONF-5 僅涵蓋合成資料與腳本化 transport；憑證、付費與私有資料屬 RB-3、RB-4、RB-7 | **acceptor**（RB-3／RB-4／RB-7，W-LIVE-2） |

Verdict: PASS
