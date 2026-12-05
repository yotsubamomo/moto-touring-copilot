# Worklog — Issue #86（CONF-5）：產品 Planner、設定檔與正式入口的接線

| 欄位 | 內容 |
| --- | --- |
| Work item | CONF-5（GitHub Issue #86），SPEC-CONF v1 的第五張 Ticket（§6.5），cycle 1 |
| Lane | Formal（`derivation-spec-conf.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（派工＝事件 370；並行度 2：工作期間同一 checkout 中有 W-ING-SEED-FIX 的 Executor，它 commit 了 `0e2b770`、`5a09dd9`、`4b81778`，只改 `history/`、`tests/test_history_*` 與 records。本 Executor 沒有修改、stage 或 revert 它的任何檔） |
| 高風險類別 | **H-1**、**H-2**、**H-4**（第 0 節） |
| 狀態 | **CLOSED（P8）**：R1 PASS（`docs/governance/records/audit/issue-86-c1-r1.md`，blocking 0；第 13 節）。cycle 1 的原狀態是 **BLOCKED**，已由 targeted correction 解除（第 12 節）。原狀態全文：**BLOCKED**（required authority＝Design Authority）：(1) C-3：`product/backend.py` 依 DD-CONF-1／DD-CONF-14 建立 `SpendAuthorization` 並匯入 `planner.llm`，與 `tests/test_planner_pln5.py` 的兩個既有守衛衝突，完整 pytest **2 failed**；因此實作**沒有 commit 到 `oc1-run7-e2`**，保存在本機分支 `conf5-impl-held`（第 11 節）。(2) C-1：`app/main.py` 的 `--config` 接線被 `tests/test_app_page.py` 的守衛擋下，AC(3) 的「經 `main.py --config`」與 AC(4)、AC(11) 中依賴 `main.py` 的部分 BLOCKED。其餘 AC 已實作並在工作樹中自我驗證。C-2、O-1 交 DA 判斷 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `091ddab`；保存 commit 的 parent 是 `0731ca9`（第 11 節） |
| 日期 | 2026-12-04（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **涉及** | `load_api_key` 只把 `ANTHROPIC_API_KEY` 放進環境；每個行程（process）一個 `SpendAuthorization`／`AnthropicTransport`／`LlmPlanner`；所有測試用 `tmp_path` 的合成 `.env` 與假金鑰 `sk-test-not-a-key`，注入腳本化的 client，在 `no_network_no_llm` 與 Anthropic 建構計數之下；沒有讀過 repo 根目錄的 `.env`，沒有真實 API 呼叫 |
| H-2 私有騎乘資料與位置 | **涉及** | 目標 GPX 依路徑讀取：只讀使用者輸入的那一個路徑、最多 `MAX_FILE_BYTES + 1` 位元組，位元組只在記憶體（`GpxHolder`）；畫面、session state 的結果、`SUBMITTED` 沒有路徑或檔名（C-2 的例外：欄位自己的值）。測試只用測試中產生的合成 GPX（10°N、20°E 附近） |
| H-3 實驗與宣稱的誠信 | 不涉及（掃描照做） | 新文字是 DD-CONF-18 逐字；全頁的禁用說法掃描依 CL-CONF-8 |
| H-4 決策關卡的 fail-closed 語義 | **涉及** | 設定檔損壞 → 全部不就緒；`planner` 建不起來 → `planner` 不就緒；配速表變了 → `new_context` raise；讀 GPX、`new_context`、進入端名稱、Snapshot Mode 說明的例外 → 只有 TX-APP-INTERNAL（AC(8)） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-CONF v1 → Issue #86（含 1 則 comment）→ D-43；DA 的 CL-CONF-1～9。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-CONF v1，`derivation-spec-conf.md`（§5 DD-CONF-1～19、§6.0、§6.5、§10、§12、§16～§20 的 CL-CONF-1～9） | `69010271fe2d26c99085e59aeffbb375b50cf9870e61d9e123d22601ee9f38ba`（`a3fbcae`） |
| DA 裁決 | `decision-20261203-issue82-qda.md`、`-issue84-qda.md`、`-issue85-qda.md`、`-issue85-qda-2.md` | `dff984e0…c291d210`（`fdf85a0`）；`79ccf40a…791fa187`（`2ff0770`）；`29571b70…312d60f4`（`ced08f1`）；`d6a81a93…24c61afc`（`a3fbcae`） |
| Q-CONF-1 | `decision-20261127-acceptor-authorizations.md`，D-43＝(A) | `e811829f6340fd4b0e0856b51004a0d0c0152f92878f90601d69ce97a21a0e71`（`04176c3`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b642…36d1eb`（`23d5524`） |
| Bindings | `docs/governance/project-bindings.md` | `301617da…a71a8`（`169cf9c`） |
| Ticket | GitHub Issue #86 | Body SHA-256 `ea6e0e2a4275f666d4d5fb775f392a46c14bf04b697fa8a5a320987bbc43d501`（與派工所記相同）；1 則 comment：D-43＝(A)、CL-CONF-7 (1)（凍結位元組的測試在 `tests/test_e2_runner.py`）、AC(14)、AC(15) 適用、掃描依 CL-CONF-8、修改 `tests/test_app_page.py` 需 CL-CONF-9 類的 DA 授權 |

**派工的檔案範圍**（§6.5 的檔案列）：新 `src/moto_copilot/product/keys.py`、`product/backend.py`；`app/main.py`；`app/mtc_app/backend.py`（BE-1 新方法與 v1 預設）、`form.py`、`page.py`、`session.py`（只限讀 GPX 的 ER-1 範圍與 `live_routing`）、`results.py`（只限進入端名稱與 `snapshot_missing` 的說明）、`texts.py`；`app/mtc_demo/backend.py`（只限 `live_routing` 與 `read_target_gpx`）；新 `tests/test_product_backend.py`、`tests/test_app_product_entry.py`；`tests/test_app_page.py`、`tests/app_support.py`（只限 BE-2／FI-6／FI-7／E-9 的斷言與測試後端）；本 worklog。其他檔或未列出的既有測試需要修改時停止並回報 CONCERN。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，fresh context；派工後經過一次 context compaction，之後依保存的摘要與檔案狀態續做。環境宣告的模型是 `claude-opus-5-5`；agentId 與觀測到的 model／effort 由派工者依 Bindings 第 3.6 節核對（agent 的 transcript 在 repo 之外，派工禁止讀 repo 外的資料夾）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 code-review 類 skill。讀了 built-in browser 的使用說明（skill `anthropic-skills:built-in-browser`，只為了操作瀏覽器）。
- Escalation／替代：沒有。
- 程序紀錄：Bash 工具在本機無法啟動，全部指令以 PowerShell 在 repo 根目錄執行；沒有 `cd` 進任何子資料夾；沒有讀、列出或搜尋 `data/` 或 `.env`。

## 3. 範圍與排除

**新增**

- `src/moto_copilot/product/keys.py`：`API_KEY_NAME`、`load_api_key(env_file)`（DD-CONF-14 (1)、D-43）。環境中已有金鑰 → True，不開檔；檔案不存在、讀不到、不是 UTF-8 → False；只有 `ANTHROPIC_API_KEY=` 那一行進入環境，值去掉前後空白與一層引號。
- `src/moto_copilot/product/backend.py`：`ConfiguredBackend`（BE-1、`live_routing = False`、`read_target_gpx`、`form_extras`、`place_name`、`profile_store`、`profile_summary() → None`、`new_context`、`usage`）、`load_backend(config_path, *, env_file, client_factory, clock)`、`ENTRY_ENV_FILE`、`GPX_LABEL`、product 側的 `FormExtras` 與 `GpxReadError`。`planner/llm` 只在 `_make_planner`／`usage` 內延遲匯入。
- `tests/test_product_backend.py`（43 個）、`tests/test_app_product_entry.py`（31 個）。

**修改**

- `app/mtc_app/texts.py`：`TX_CONF_SNAPSHOT_ONLY`、`TX_CONF_GPX_UNREADABLE`、`TX_CONF_GPX_LABEL`、`TX_CONF_MISSING`（`knowledge` → 「說明用的知識庫」）、`TX_CONF_ENTRY`（DD-CONF-18 逐字）。
- `app/mtc_app/backend.py`：v1 `ProductBackend` 加 `read_target_gpx` → `FormExtras(None, None)`、`place_name` → None；**沒有** `live_routing`（第 8 節第 2 點）。
- `app/mtc_demo/backend.py`：`live_routing = False`；`read_target_gpx` 回傳情境的 `form_extras()`。
- `app/mtc_app/form.py`：`snapshot_fixed`（示範或 `live_routing is False` → 開關固定開啟、`disabled`）、`TX_CONF_SNAPSHOT_ONLY` 的 caption；正式入口（`demo is None`）的出發油量欄沒有 `min_value`／`max_value`、`format="%g"`（R-42-CONF-1）；`FieldValues.gpx` 改為路徑文字的 SHA-256；`gpx_text()`。
- `app/mtc_app/session.py`：`_target_gpx(backend)` 在 ER-1 的 `try` 之內；回傳不是 `FormExtras` 時（`GpxReadError`）不規劃，在欄位顯示 TX-CONF-GPX-UNREADABLE。
- `app/mtc_app/page.py`：`snapshot_only(backend, demo)`；`render_outcome` 在 ER-1 範圍內傳入 `entry_name=backend.place_name` 與 `snapshot_only`；不就緒的名稱先查 `TX_APP_MISSING`，再查 `TX_CONF_MISSING`。
- `app/mtc_app/results.py`：`_place_name(place, entry_name)` 與其呼叫鏈的 `entry_name` 參數；`render_route_error` 在 `snapshot_only` 且 `code == "snapshot_missing"` 時於動作之後加 `st.caption(TX_CONF_SNAPSHOT_ONLY)`。

**沒有修改**：`app/main.py`（C-1）；`tests/test_app_page.py`、`tests/app_support.py` 與其他既有測試（**沒有修改任何既有斷言**）；凍結檔（D-39）、`experiments/`、`planner/llm/`、`history/`、`docs/requirement/`、`docs/ui/`、`prototype/`。

## 4. Work performed

1. 讀契約（第 1 節）、`product/`（`config.py`、`components.py`、`resolver.py`、`route_tools.py`）、`planner/run.py` 的 `PlanContext`、`planner/llm/transport.py`／`budget.py`／`steps.py`（只讀）、`app/` 的既有檔與 `tests/app_support.py`、`tests/test_app_page.py`、`tests/test_app_backend.py`、`tests/product_synthetic.py`、`tests/test_product_route_tools.py`。
2. 先寫 `product/keys.py`、`product/backend.py` 與 `tests/test_product_backend.py`（43 passed）。
3. 改 `app/`，每一步跑既有的 `tests/test_app_*.py`；一次失敗是我自己的 docstring 含 `.gpx` 字樣（`test_app_backend.py::test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter`），改寫 docstring。
4. 準備 `app/main.py` 的 `--config` 接線時發現 C-1（第 9 節），停止該部分。
5. 寫 `tests/test_app_product_entry.py`。第一次執行的失敗都是測試本身的錯：合成路線的道路名稱需要兩個、知識庫存在時 EXPLAIN 用 `EXPLAIN_KB_SYSTEM`、`st.table` 的儲存格不在 `page_strings` 中、Profile 上傳元件自己的 `type: ".gpx"`、session state 的走訪方式（改用 `tests/test_app_profile_upload.py` 的做法）；修正後 31 passed。
6. 突變（第 7.2 節）、瀏覽器紀錄（第 7.3 節）、目標測試與完整 pytest（第 7.4 節）、邊界檢查（第 7.5 節）。

## 5. AC 表

`E` = `tests/test_app_product_entry.py`，`BK` = `tests/test_product_backend.py`。

| AC | 結果 | 證據 |
| --- | --- | --- |
| (1) `load_api_key`：只有 `ANTHROPIC_API_KEY`；已設定 → 不開檔；不存在、空值、非 UTF-8 → False；假金鑰不出現在 repr、訊息、stdout／stderr、session state、AppTest 元素 | PASS | BK `test_ac1_only_the_key_line_enters_the_environment[3 種寫法]`、`test_ac1_a_key_already_set_opens_no_file`（攔 `open`、`io.open`、`Path.read_text`、`Path.is_file`）、`test_ac1_no_file_an_empty_value_or_not_utf8_is_false[…]`（不存在、空、空白、沒有該行、UTF-16、無效 UTF-8、資料夾）、`test_ac1_the_key_is_not_in_any_repr_message_or_output`；E `test_ac3_…`（頁面、session state、stdout／stderr）；瀏覽器的 DOM 沒有 `sk-test`（第 7.3 節） |
| (2) 兩次 `new_context`／兩次 AppTest 規劃共用同一個 `SpendAuthorization`、`AnthropicTransport`、`LlmPlanner`；`usage()`＝`ledger_for(…).totals()`；`planner` null 或沒有金鑰 → 不就緒、不建 transport | PASS | BK `test_ac2_two_contexts_share_one_authorization_transport_and_planner`、`test_ac2_no_planner_setting_or_no_key_is_not_ready_and_makes_no_transport`、`test_ac2_a_planner_that_cannot_be_made_is_not_ready`、`test_ac2_the_env_file_is_read_only_when_given`（以計數 `SpendAuthorization.__init__`、`AnthropicTransport.__init__` 證明各一次）；E `test_ac3_…`（兩次 `start_plan` 的 `ctx.planner` 是同一物件、`_transport._ledger is ledger_for(authorization)`、`usage().calls == client 收到的請求數`、`client_factory` 只被呼叫一次且參數為 transport 的固定值） |
| (3) AppTest 以 `--config` 執行 `app/main.py`，一條來回、一條單向 | **BLOCKED（經 `main.py --config` 的部分，C-1）**；同等內容 PASS | E `test_ac3_a_one_way_and_a_round_trip_plan_end_to_end`：頁面是 `page.render(load_backend(合成設定))`（`STUB`），不是 `main.py --config`。兩條都 `route_source == "routing"`、`data_mode == "snapshot"`、`CONDITIONAL`、規則 1～4 都有結果（規則 4 UNKNOWN、規則 3 PASS）；天氣表兩組、全部「低降雨機率」與規則 3 一致；路線區塊有 `:blue-badge[資料快照]` 與 TX-CONF-OSM；每一份 `user_text` 通過 `serialized_problem` 與 `outgoing_problem` |
| (4) 沒有 `--config` → 與 v1 相同；設定檔損壞 → 全部不就緒 | 損壞：PASS；沒有 `--config`：PASS（`main.py` 沒有改，v1 照舊，既有測試）但 `--config` 分支本身是 BLOCKED（C-1） | E `test_ac4_a_broken_configuration_lists_every_component_with_knowledge`（8 項名稱、`start_plan` 0 次）、`test_ac4_only_knowledge_missing_is_named_with_its_text`；BK 的損壞設定案例；既有 `tests/test_app_page.py`、`test_app_e2e.py` 的 v1 測試 |
| (5) FI-6：合成 GPX 路徑 → `target_gpx_ref`＝SHA-256、畫面沒有檔名或路徑；不存在、超過上限 → TX-CONF-GPX-UNREADABLE、`start_plan` 0 次；session state 沒有 bytes、路徑、檔名 | PASS（C-2：欄位自己的值） | E `test_ac5_a_target_gpx_path_reaches_the_plan_as_its_sha256_only`（`route_source == "target_gpx"`；全部元素與表格儲存格沒有資料夾名、檔名、`tmp_path`；結果 JSON 沒有檔名；session state 沒有 bytes／路徑／檔名，**`K_GPX` 欄位自己的值除外**；`SUBMITTED.gpx` 是路徑文字的 SHA-256）、`test_ac5_an_unreadable_path_shows_the_fixed_text_and_does_not_plan[missing/too-large/folder]`（摘要與欄位下方各一次、`start_plan` 與 client 0 次）；BK 的 `read_target_gpx` 測試（不展開 `~`、`$VAR`、`%VAR%`、萬用字元；NUL；型別） |
| (6) `live_routing` False → 開關 `disabled`、True、TX-CONF-SNAPSHOT-ONLY；`snapshot_missing` 之後有 TX-CONF-SNAPSHOT-ONLY | PASS | E `test_ac6_the_switch_is_fixed_on_with_the_snapshot_only_note`（改 session state 為 False 後下一次執行又是 True）、`test_ac6_snapshot_missing_is_followed_by_the_note_and_ac10_the_entry_is_named`（路線區塊最後一個元素、在動作之後）、`test_ac6_v1_and_the_demo_keep_their_switch`；瀏覽器（第 7.3 節） |
| (7) R-42-CONF-1：AppTest＋瀏覽器紀錄 | PASS | E `test_ac7_the_formal_fuel_field_has_no_range_and_shows_the_value_as_it_is`、`test_ac7_a_value_the_field_shows_but_fi2_refuses_is_not_planned[100.1/-0.1/12.34]`、`test_ac7_the_value_shown_is_the_value_planned[55.5/80/0/100]`；瀏覽器紀錄（第 7.3 節：(a)、(b) 都已消除）。O-1 另記 |
| (8) TI-APP-ERR-2：讀 GPX、`new_context`、進入端名稱、Snapshot Mode 說明各注入例外 → 只有 TX-APP-INTERNAL，沒有沒有過期提示的舊結果 | PASS | E `test_ac8_*`（4 個；三個先有一次成功的規劃，再注入；`RESULT_KEYS` 全部清除、沒有 metric、例外文字不出現） |
| (9) CL-APP-13：新元件沒有 `on_click`／`on_change`（AST） | PASS | E `test_ac9_cl_app13_no_new_element_has_a_callback`（變更的 7 個 `app/` 檔中只有 PG-4 既有的一個 `on_click`） |
| (10) 進入端：有名稱 → 「（進入端：{name}）」；沒有 → v1 | PASS | E `test_ac10_the_entry_name_and_its_v1_form`（單元）、`test_ac6_snapshot_missing_…`（頁面的「採用的條件」表：「合成公路（進入端：合成北口）」，沒有代號） |
| (11) E-9／DD-APP-5 | `app/` 與 `mtc_app.page` 的部分 PASS；`import main` 的部分 PASS 但不具意義（`main.py` 沒有改，C-1） | E `test_ac11_app_reads_no_file_no_environment_and_no_secret`（AST：`open`、`os.environ`、`os.getenv`、`st.secrets`、`dotenv`；`main.py` 以外沒有匯入 `moto_copilot.product`）、`test_ac11_e9_importing_mtc_app_page_loads_no_product_no_llm_no_anthropic`（子程序）、`test_ac11_e9_the_main_entry_imports_load_no_anthropic`、`test_ac11_e9_the_check_catches_what_it_must`；BK 的子程序檢查：`import moto_copilot.product.backend` 不載入 `anthropic`、`planner.llm`、`experiments`、`mtc_*` |
| (12) 示範入口的全部既有測試通過 | PASS | 第 7.4 節（沒有修改任何既有測試） |
| (13) 突變至少涵蓋四項 | PASS | 第 7.2 節 M1～M4（另 M5～M12） |
| (14) 解析器拿到 Profile 的 `start_anchor` | PASS | BK `test_ac14_the_resolver_has_the_profile_start_anchor`（`start_anchor=1`；起點錨點的請求 → `snapshot_missing`；沒有錨點 → 0）；M5 |
| (15) `profile_summary()` 是 None；頁面以 BE-4 讀 `profile_store()` | PASS | BK 的 AC(15)；E `test_ac15_the_profile_block_shows_the_store_summary`（metric 與 `summary_from_store` 相同、有上傳元件、沒有 TX-ING-NO-STORE） |

### D-43（Q-CONF-1 = (A)）的套用

- 金鑰只從**一個**本機檔案取得：`load_backend(..., env_file=...)`；正式入口要傳的是 `ENTRY_ENV_FILE`（repo 根目錄的 `.env`，以 `Path(__file__).resolve().parents[3]` 計算；測試只比對路徑，**沒有開啟**）。環境中已有 `ANTHROPIC_API_KEY` 時不開檔。
- 只讀 `ANTHROPIC_API_KEY=` 那一行；其他行（含其他變數）不進入環境（M2）。值不出現在任何 repr、訊息或輸出。
- 沒有 `python-dotenv`、沒有 `st.secrets`；`app/` 不讀環境變數（AC(11)）。
- 每個 process 一個 `SpendAuthorization(cap_usd, reference)`（設定檔的 `planner`）、一個 transport、一個 Planner；`usage()` 是 ledger 的總計。

## 6. 修改的既有斷言

**沒有**。`tests/test_app_page.py`、`tests/app_support.py` 與其他既有測試都沒有修改（C-1 正是因為不能修改 `tests/test_app_page.py` 而停下）。

## 7. Evidence

### 7.1 新測試

- `tests/test_product_backend.py`：43 passed。
- `tests/test_app_product_entry.py`：31 passed（約 25 秒）。
- 合成資料：`tests/product_synthetic.py` 與 `tests/test_product_route_tools.py` 的 CONF-1／CONF-3 世界（`tmp_path` 下；10°N、20°E 附近的虛構位置、2030 年的時刻、「合成…」名稱）；來回路線以合成引擎替身另外存一次快照；`tmp_path` 下的 `.env` 只有假金鑰；目標 GPX 在測試中產生、不 commit。Planner 的回覆是注入的腳本化 client 依步驟回傳的固定文字：它們證明程式怎麼處理這些回覆，不是語言模型的行為，也不是真實檔案、E1 Lite 或 E2 的結果。

### 7.2 突變（AC(13) 與其他 AC 的關鍵斷言）

做法：scratchpad 的腳本把一個檔就地改一處（每處先確認原文只出現一次），跑指定的測試（`-x`），再寫回原位元組並核對 SHA-256 相同。全部之後 `git status` 與 `git diff --stat HEAD` 與突變前相同。

| # | 突變 | 跑的測試 | 結果 |
| --- | --- | --- | --- |
| M1 | 每次 `new_context` 建新的 `SpendAuthorization`、transport 與 Planner（AC(13)） | E 的 AC(3)、BK | killed：`test_ac3_a_one_way_and_a_round_trip_plan_end_to_end` |
| M2 | `load_api_key` 把每一個變數都放進環境（AC(13)） | BK | killed：`test_ac1_only_the_key_line_enters_the_environment[…]` |
| M3 | 讀 GPX 移到 ER-1 的 `try` 之外（AC(13)） | E 的 AC(8) 讀 GPX | killed（例外未被攔下，`at.exception`） |
| M4 | 沒有 CONF-7 時開關可以切換（`snapshot_fixed` 只看示範；AC(13)） | E | killed：`test_ac3_…`（第一個失敗；`-x`） |
| M5 | 解析器沒有 `start_anchor`（AC(14)） | BK | killed：`test_ac14_the_resolver_has_the_profile_start_anchor` |
| M6 | 不使用進入端名稱（AC(10)） | E | killed：`test_ac6_snapshot_missing_is_followed_by_the_note_and_ac10_the_entry_is_named` |
| M7 | `snapshot_missing` 之後沒有說明（AC(6)） | E 的該測試 | killed |
| M8 | `SUBMITTED` 保存路徑文字（AC(5)） | E 的 AC(5) | killed |
| M9 | 環境中已有金鑰時仍讀檔（AC(1)） | BK | killed：`test_ac1_a_key_already_set_opens_no_file` |
| M10 | 讀 GPX 沒有大小上限（AC(5)） | E、BK | killed：`test_ac5_an_unreadable_path_…[too-large]` |
| M11 | 讀不到 GPX 仍然規劃（AC(5)） | E | killed：`test_ac5_an_unreadable_path_…[missing]` |
| M12 | 沒有 Planner 時仍算就緒（AC(2)） | BK | killed：`test_ac2_a_planner_that_cannot_be_made_is_not_ready` |

### 7.3 瀏覽器紀錄（R-42-CONF-1，AC(7)）

- 啟動：`streamlit run <scratchpad 的測試入口> --server.address 127.0.0.1 --server.port 8599 --server.headless true --browser.gatherUsageStats false --server.fileWatcherType none`（HT-1 的實際啟動，只聽 `127.0.0.1`）。測試入口在 scratchpad（不 commit）：在系統暫存資料夾建 E 的合成世界與合成 `.env`，以 `load_backend(..., client_factory=E 的腳本化 client)` 建後端，`mtc_app.page.render(backend)`。啟動前從該 shell 移除 `ANTHROPIC_API_KEY`、`ANTHROPIC_BASE_URL`。**不是 `main.py --config`**（C-1）。
- 瀏覽器：Claude 桌面 app 的內建瀏覽器。頁面載入的資源只有 `127.0.0.1:8599`；DOM 中沒有 `sk-test`。
- 開關：`input[role=switch]` 是 `checked=true`、`disabled=true`；點擊後仍是 true；下方顯示 TX-CONF-SNAPSHOT-ONLY。
- 出發油量欄：`input[type=number]` 的 `min`／`max` 是瀏覽器預設的 ±1.797…e308（沒有設定範圍）。

| 步驟 | 欄位顯示 | 頁面 |
| --- | --- | --- |
| 輸入行程描述、2030-05-02、06:00、17:00、`55.5`，按「規劃」 | `55.5` | 「規劃結束」；單向，合成地標甲 → 合成地標乙；資料快照、TX-CONF-OSM；`CONDITIONAL 有條件可行`（規則 4 需自行確認）；天氣表兩組。「採用的條件」的出發油量顯示 **56%**（O-1） |
| 改為 `100.1`，按「規劃」 | `100.1`（**(a) 消除**：沒有被改回或保留舊值） | FI-2 的摘要與欄位下方「出發油量請輸入整數或一位小數（0–100%）。」；**沒有新的規劃**；舊結果上方有「結果已過期。已修改的欄位：出發油量。…」 |
| 改為 `12.34`，按「規劃」 | `12.34`（**(b) 消除**：沒有顯示為一位小數） | 同上的 FI-2 錯誤，在顯示 `12.34` 的欄位下方；沒有新的規劃；過期提示 |
| 改為 `80`，按「規劃」 | `80` | 新的結果；沒有錯誤、沒有過期提示；「採用的條件」的出發油量 **80%** |

結束後關閉分頁並停止 server。

### 7.4 自我驗證的 pytest

- `tests/test_app_*.py`（全部）＋`tests/test_product_*.py`（全部）＋`tests/test_ing_integration.py`：**`1065 passed in 252.98s`**。
- 完整 pytest（`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`，工作樹＝`4b81778`＋本 Ticket 的修改；之後的 `2405ab4`、`0731ca9` 只改 records）：**`2 failed, 17218 passed in 979.22s (0:16:19)`**，exit 1：
  - `FAILED tests/test_planner_pln5.py::test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`
  - `FAILED tests/test_planner_pln5.py::test_e9_nothing_outside_planner_llm_imports_it`
  兩者都是 C-3（第 9 節）；沒有其他失敗。
- `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`：在上述完整 pytest 中**通過**（不在失敗清單中）。

### 7.5 §6.0 與邊界檢查

- `git diff --stat HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner src/moto_copilot/history docs/requirement docs/ui prototype app/main.py tests/test_app_page.py tests/app_support.py tests/test_app_results.py`：空。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數：0。
- 變更的 `app/` 檔與 `product/` 新檔沒有 `print`、`logging`（BK 的 AST 檢查；`app/` 以 Grep 確認）。`product` 不匯入 `experiments` 或 `app`（BK）。
- 新文字逐字等於 DD-CONF-18，並通過 CL-CONF-8 的禁用說法規則（E `test_the_new_texts_are_word_for_word_dd_conf18`）；全頁掃描在 E `test_ac3_…` 中逐行執行。
- 新檔是 LF（`assert_committed_lf`）。

## 8. Implementation decisions（契約內的 HOW）

1. **product 側的 `FormExtras`**：`product` 不能匯入 `app`（DD-CONF-1），所以 `product/backend.py` 有一個欄位、驗證與 repr 都照 BE-5 的 frozen dataclass；`session` 只看 `target_gpx_ref` 屬性（`hasattr`），`GpxReadError` 沒有這個屬性。
2. **v1 `ProductBackend` 沒有 `live_routing`**：`snapshot_fixed` 對沒有這個屬性的後端照 FI-1（開關可切換），使沒有 `--config` 的 v1 頁面與既有測試（`test_app_e2e` AC(2)、`test_app_page` 的 `test_ac1_main` 與 `test_ac11`）完全相同（AC(4)）。
3. **`knowledge` 的名稱在 `TX_CONF_MISSING`**：`COMPONENTS` 與 `TX_APP_MISSING` 必須維持 7 項（`tests/test_app_backend.py` 207–208 行、`tests/test_app_page.py` 365、1269 行的既有斷言），頁面先查前者再查後者；損壞的設定列出全部 8 項（`COMPONENT_CODES` 的順序）。
4. **GPX 位元組的生命期**：`read_target_gpx` 把位元組放在後端的暫存 holder；`new_context` 把它們移進該次規劃自己的 `GpxHolder` 並清空暫存，所以位元組只活在那個 `PlanContext` 期間（含 `continue_plan`）。
5. **`FieldValues.gpx` 是路徑文字的 SHA-256**：`SUBMITTED` 不保存路徑，但改路徑仍會使結果過期。
6. **`TX_CONF_GPX_LABEL` 頁面不顯示**：它是 `FormExtras.target_gpx_label` 的值（`product.GPX_LABEL` 等於它，測試核對），進入 PlanRequest；欄位本身已顯示路徑。
7. **Snapshot-only 的說明與 caption 只在正式入口**（`demo is None`），示範入口的既有測試不變。
8. **R-42-CONF-1 只改正式入口**（`demo is None`，含 v1 的 `main.py`）的出發油量欄：不換元件（仍是 `st.number_input`），去掉範圍、以 `%g` 顯示原值，FI-2 檢查欄位顯示的值。
9. **知識庫存在時 EXPLAIN 用 `EXPLAIN_KB_SYSTEM`**（KB-2 的既有行為）；E 的腳本化 client 為它回傳 `{"text", "cited_doc_ids": []}`。

## 9. Concerns

**C-1（BLOCKED；required authority＝Design Authority，boundary determination）— `app/main.py` 的 `--config` 接線。**
DD-CONF-15 (1) 要求 `app/main.py` 有 `--config` 時呼叫 `moto_copilot.product.backend.load_backend`。既有測試 `tests/test_app_page.py::test_e8_dd_app3_the_imports_of_the_app2_files` 以 `_allowed`／`APP_ALLOWED` 固定 APP-2 各檔可以匯入的模組，`main.py` 匯入 `moto_copilot.product.backend` 會使它失敗。修改這個測試需要 CL-CONF-9 類的授權：R-41-1 守衛（`tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`）的 `AUTHORIZED_LINES` 與起始行清單也要改，而 `tests/test_app_results.py` 不在本 Ticket 的檔案列。依派工，本 Executor 不修改、不弱化、不繞過任何守衛，`main.py` 維持不變。
- 影響：AC(3) 的「經 `main.py --config`」、AC(4) 的 `--config` 分支、AC(11) 的 `import main` 的意義 → BLOCKED；同等的行為已以 `STUB` 的頁面證明（第 5 節）。`planner.llm` 在 `product.backend` 中延遲匯入，所以授權之後 `test_e9_importing_mtc_app_page_and_the_main_entry…` 仍會通過（BK 的子程序檢查）。
- 準備好但**沒有套用**的修改：`argparse.ArgumentParser(add_help=False, allow_abbrev=False).parse_known_args()` 取 `--config`；有 → `st.cache_resource(load_backend)(path, env_file=ENTRY_ENV_FILE)`，沒有 → `ProductBackend()`。
- 建議（供 DA 判斷，不是本 Executor 的決定）：把 `tests/test_app_page.py` 的 `APP_ALLOWED`（`main.py` 增列 `moto_copilot.product.backend`）與 R-41-1 守衛的 `AUTHORIZED_LINES`／起始行列入 CONF-5 的檔案範圍（CL-CONF-9 的前例），之後以 targeted correction 套用 `main.py` 並以 `--config` 的 AppTest 與瀏覽器紀錄重做 AC(3)、(4)、(7)、(11)。

**C-3（BLOCKED；required authority＝Design Authority，boundary determination）— SPEC-PLN 的兩個守衛與 DD-CONF-1／DD-CONF-14。**
DD-CONF-1 允許 `product` 匯入 `planner.llm` 的 `budget`、`transport`、`steps`，DD-CONF-14 (2) 要求後端建立 `SpendAuthorization(cap_usd, reference)`、`AnthropicTransport`、`LlmPlanner`（AC(2)、AC(13)）。既有測試（不在本 Ticket 的檔案列）禁止這兩件事：
- `tests/test_planner_pln5.py::test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization`（SPLN-AC4、LM-4）：`src/moto_copilot` 中沒有任何呼叫名為 `SpendAuthorization`；`product/backend.py` 的 `_make_planner` 有一個。
- `tests/test_planner_pln5.py::test_e9_nothing_outside_planner_llm_imports_it`（DD-PLN-2）：`planner/llm/` 以外沒有模組匯入 `moto_copilot.planner.llm`；`product/backend.py` 在函式內延遲匯入 `budget`、`steps`、`transport`。
SPEC-CONF 沒有提到這兩個測試（`derivation-spec-conf.md` 中沒有 `test_planner_pln5`、SPLN-AC4、DD-PLN-2）。依派工，本 Executor 不修改、不弱化、不繞過它們（例如以字串或 `getattr` 間接建立以躲過 AST 掃描），也不把依賴這個衝突的程式 commit 到 run 分支。
- 建議（供 DA 判斷）：以 CL-CONF 裁決把這兩個守衛改為 DD-CONF-1 的規則（`product/backend.py` 是 `src/` 中唯一可以建立 `SpendAuthorization`、並只匯入 `budget`／`transport`／`steps` 的模組；`app/` 仍不得含 `planner.llm` 與 `SpendAuthorization`），並把 `tests/test_planner_pln5.py` 的這兩個函式列入 CONF-5 的檔案範圍。`tests/test_planner_pln5.py` 是否像 `tests/test_app_page.py` 一樣被其他守衛固定，本 Executor 沒有查證（NOT VERIFIED）。

**C-2（DA 判斷；不阻擋）— AC(5)「session state 中沒有路徑」與 FI-6 欄位自己的值。**
FI-6 的路徑欄是 `st.text_input(key=K_GPX)`，Streamlit 把使用者輸入的文字存在 session state 的該 key（以及 widget state）中；任何文字輸入欄都會如此。本實作不另外保存路徑（`SUBMITTED.gpx` 是 SHA-256、結果與 PlanRequest 只有 SHA-256），測試把 `K_GPX` 自己的值排除在掃描之外。若 AC(5) 的意思包含欄位自己的值，需要換元件或其他做法，屬 DA／acceptor 的判斷。

**O-1（觀察，交 DA；不阻擋）— 「採用的條件」的出發油量四捨五入為整數。**
瀏覽器中 `55.5` 的規劃，「採用的條件」顯示 56%（`moto_copilot.plan.fmt_pct`，RS-12 的既有格式），PlanResult 的 `start_fuel_pct` 是 55.5（E 的 AC(7) 測試）。CL-APP-18 寫「『採用的條件』顯示實際使用的值」；R-42-CONF-1 的 (a)、(b)（欄位與規劃的值）已消除。這個格式在 `results.py` 的本 Ticket 範圍（只限進入端名稱與 `snapshot_missing` 說明）與 `plan/` 之外，所以沒有修改。

## 10. NOT RUN／BLOCKED

- `app/main.py --config` 的 AppTest 與瀏覽器啟動：**BLOCKED**（C-1）。
- 實作 commit 到 `oc1-run7-e2` 與通過的完整 pytest：**BLOCKED**（C-3；實作在 `conf5-impl-held`）。
- `tests/test_planner_pln5.py` 是否被其他守衛固定：NOT VERIFIED（C-3）。
- 真實 `.env`、真實 API、真實私有檔案、真實預報與路線服務：**NOT RUN**（派工禁止；屬 W-LIVE-2 與 acceptor）。
- 沒有 commit 前的 R1；正式 audit 由派工者依 Bindings 第 3.7 節派工。

## 11. Commit 與最後的檢查

- **實作沒有 commit 到 `oc1-run7-e2`**（C-3：commit 會使完整 pytest 失敗；派工「不要 commit 依賴衝突的程式」）。為了不遺失，實作以暫時的 index（不碰工作分支的 index）建立一個 commit，放在新的本機分支 `conf5-impl-held`：
  - commit `820e22bf03bbc4811e55b709d8b81e2b8f48d5d2`，parent `0731ca9285a2c7d4eedf3230a5f6594670155016`（建立時的 `oc1-run7-e2` HEAD），tree `4f9b6e983cd24e6e771b6855b8107cfe959533d3`；訊息的第一行是派工指定的 `[Modify] – Implement CONF-5 product Planner, configuration and formal entry wiring (#86)`，沒有任何 Claude 標記。
  - 內容：第 3 節的 11 個檔（`app/mtc_app/` 6 個、`app/mtc_demo/backend.py`、`product/backend.py`、`product/keys.py`、兩個新測試檔）；`git diff --stat`：11 files changed, 1702 insertions(+), 57 deletions(-)。不含本 worklog、`docs/review/ui-delta-review-20261120.zip`、`app/main.py`。
  - 同內容的 patch 在 Executor 的 scratchpad（`conf5-impl.patch`，107126 bytes，SHA-256 `71862d1661a15cd98b3dcbf5f6638652b61ee7c956ef3d7536d1448553505c18`）；scratchpad 可能被清除，分支是主要的保存處。
  - 沒有 push；`main` 與 `oc1-run7-e2` 沒有被這個操作改變。
- 工作樹：這 11 個檔的修改**留在**共用 checkout 中（與 `conf5-impl-held` 的 tree 相同），供派工者檢查；派工者的完整 pytest 依事件 376 的做法在乾淨 worktree 執行，不受影響。若需要回到 HEAD：`git checkout HEAD -- <7 個 app 檔>` 並刪除 4 個新檔（都可由 `conf5-impl-held` 取回）。
- 本 worklog 單獨 commit 到 `oc1-run7-e2`（`git commit --only`）。
- 最後的檢查（保存 commit 時）：
  - `git diff --stat 091ddab..820e22b -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：**空**。加上 `history`、`docs/requirement`、`docs/ui`、`prototype` 時只出現 `history/ledger.py`、`history/store.py`，那是 W-ING-SEED-FIX 的 `4b81778`（CL-ING-12），不是本 Ticket。
  - `git diff --name-only 0731ca9 820e22b`：恰好第 3 節的 11 個檔。
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的行數 0；`820e22b` 的 tree 中同樣的樣式 0 個。

## 12. Targeted correction cycle 1（run record 事件 380）

### 12.1 Contract reference 與角色

- 契約：`docs/governance/records/decisions/decision-20261204-issue86-qda.md`（commit `91fd475`；SHA-256 `326182129b7e6ee7513b44f43dafff94576e9ce0f13761d60b9bd6ac8d33f106`，本 Executor 以 `Get-FileHash` 核對相同），全文，特別是 §6；`derivation-spec-conf.md` §21（CL-CONF-10、CL-CONF-11、CL-CONF-12、TI-CONF-FUEL-FMT）。
- 角色：Executor（`gov-executor`），同一個 subagent 續做（之間有 context compaction）；環境宣告的模型 `claude-opus-5-5`，agentId 與 effort 由派工者依 Bindings 第 3.6 節核對。沒有派工 bounded assignment 或其他 subagent；沒有 escalation 或替代。
- 處置：C-3 → CL-CONF-10；C-1 → CL-CONF-11；C-2 → CL-CONF-12（排除收緊）；O-1 → TI-CONF-FUEL-FMT，**不屬 CONF-5，本 correction 沒有修改**（`plan.fmt_pct` 與 `results.py` 未動）。

### 12.2 回到 run 分支（§6.5）

1. 核對：`git diff --name-only 0731ca9 820e22b` 恰好是 §11 的 11 個檔；對這 11 個檔，工作樹的 `git hash-object` 等於 `git rev-parse 820e22b:<path>`——**11 ok，0 不符**。
2. **Commit A** `a2da0a6`（parent `d67a514`，當時的 `oc1-run7-e2` HEAD；只 stage 這 11 個檔；訊息 `[Modify] – Implement CONF-5 product Planner, configuration and formal entry wiring (#86)`，沒有 Claude 標記）。`git diff 820e22b a2da0a6 -- <11 個檔>` **空**；之後再以 `git rev-parse a2da0a6:<path>` 對 `820e22b:<path>` 核對 11/11 相同。Commit A 是中間狀態（已知 C-3 的 2 個失敗），不是 audit 的 subject。
3. Commit A 之後，Orchestrator 的 W-ING-SEED 紀錄 commit（`493a7ee`、`c13d971`、`3a29e92`，只有 records）疊在其上；Commit B 以 `3a29e92` 為 parent。
4. `conf5-impl-held`（`820e22bf03bbc4811e55b709d8b81e2b8f48d5d2`）**保留**，沒有刪除或改寫。

### 12.3 既有測試的修改（§6.1；行號是 HEAD → 修改後）

| 檔 | 函式 | 行範圍 | 內容 |
| --- | --- | --- | --- |
| `tests/test_planner_pln5.py` | `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` | 643～654 → 643～669 | `def` 行不變。`src/moto_copilot` 中名為 `SpendAuthorization` 的呼叫（含屬性形式）收集為 (檔, 是否在 `FunctionDef`／`AsyncFunctionDef` 本體內)，必須恰好是 `[("product/backend.py", True)]`；該呼叫沒有 keyword、恰好 2 個位置引數、都是 `ast.Attribute`、屬性依序 `cap_usd`、`reference`。`app/*.py` 的檢查一字不變 |
| 同上 | `test_e9_nothing_outside_planner_llm_imports_it` | 1580～1594 → 1595～1616 | `def` 行不變。`planner/llm/` 以外，除了 `moto_copilot.product.backend` 之外的模組不得匯入 `moto_copilot.planner.llm`；`product.backend` 匯入的每一個 `planner.llm` 名稱都必須等於或以 `moto_copilot.planner.llm.{budget,transport,steps}` 加 `.` 開頭。`app/*.py` 的檢查一字不變 |
| `tests/test_app_page.py` | `_allowed` | 1338～1349 → 1338～1352 | 在 `return False` 之前插入 §3.2 的 3 行，逐字（工作樹是 CRLF、index 是 LF，與既有一致）；其他沒有變更 |
| `tests/test_app_results.py` | `AUTHORIZED_LINES`（第 1102 行起） | 追加第 8 對（新第 1141～1149 行） | 既有 7 對與 `APP2_PAGE_TEST_SHA256`（`7ffad655…ba98`）與 HEAD 位元相同 |
| 同上 | `test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` | 1144～1155 → 1153～1164 | 只有期望起始行清單加 1346 |
| `tests/test_app_weather.py` | `test_ac7_cl_conf_9_the_two_new_pairs_are_strictly_inside_their_function_bodies` | 588～610 → 588～611 | `[-2:]` → `[5:7]`、`== 7` → `== 8`；docstring 改為引用 CL-CONF-11、指明第 6～7 對（多 1 行）。其他一字不改 |

§3.3 第 3 項允許的「模組上方的註解追加一行」**沒有使用**（可選）。

**第 8 對**
- 原文（APP-2 版本 `_allowed` 的最後 3 行）：
  `    if path.name == "demo.py" and (module == "mtc_demo" or module.startswith("mtc_demo.")):` ／ `        return True` ／ `    return False`
- 新文：同樣的前 2 行，接 §3.2 的 3 行（`    if path == APP_DIR / "main.py" and module == "moto_copilot.product.backend":`、CL-CONF-11 的註解行、`        return names is not None and names <= {"ENTRY_ENV_FILE", "load_backend"}`），最後 `    return False`。

**difflib 的起始行**：以守衛同樣的計算（還原 `AUTHORIZED_LINES` 的各對、核對 APP-2 的 SHA-256、`difflib.SequenceMatcher` 的非 equal opcode 的 `i1 + 1`）得到 `[321, 511, 1045, 1160, 1307, 1310, 1346, 1448, 1496, 1499]`：原 9 個不變，新增的 **1346** 等於 DA 的推算值，落在 APP-2 版本 `_allowed`（`def` 第 1335 行）的本體之內。

### 12.4 `app/main.py`（§3.6）

`argparse.ArgumentParser(add_help=False, allow_abbrev=False)`，唯一的選項 `--config`，`parse_known_args()` 不傳 argv；沒有 `import sys`、`os`，不開檔、不讀環境變數。`config is None` → `backend.ProductBackend()`（v1）；否則 `st.cache_resource(load_backend)(config, env_file=ENTRY_ENV_FILE)`。兩者與 `page.render` 都在既有的 `try` 之內，例外只顯示 TX-APP-INTERNAL。從 `moto_copilot.product` 只匯入 `ENTRY_ENV_FILE, load_backend`。`mtc_app` 的匯入合併為 `from mtc_app import backend, page, texts`，因為既有的 `test_e8_the_entries_are_a_few_lines` 限制 `main()` 本體 ≤ 8 個節點。模組說明已改寫，並通過 E-7／CL-CONF-8 的用語掃描。沒有 `print` 或 `logging`。

### 12.5 測試的注入方式（H-1，§6.2）

- `tests/test_app_product_entry.py` 的 fixture `via_main`：
  - 以 `monkeypatch.setattr(B, "ENTRY_ENV_FILE", entry.env)` 把金鑰檔換成 `tmp_path` 之下的合成 `.env`，並以 `monkeypatch.setenv` 設定假金鑰；
  - 以 `monkeypatch.setattr(B, "load_backend", wrapper)` 換成包裝；包裝把設定路徑與 `env_file` 原樣轉交給真正的 `load_backend`，只加上腳本化的 `client_factory` 與合成時鐘，並記錄收到的 `config`、`env_file` 與回傳的後端；
  - 以 `monkeypatch.setattr(sys, "argv", …)` 設定參數，之後 `app_test("main.py")`（`AppTest.from_file`，每次執行都重新 `from … import`，所以替換有效）。
- 沒有建立真的 Anthropic client；`tests/app_support.py` 的網路守衛照舊。沒有任何測試開啟 repo 根目錄的 `.env`：每個經 `main.py --config` 的測試都替換 `ENTRY_ENV_FILE`；沒有 `--config` 的測試不呼叫 `load_backend`（斷言 `seen == []`）。
- 快取：`st.cache_resource.clear()` 在每個 `via_main` 測試之前與之後執行；每個測試另外使用自己的 `tmp_path` 設定。

### 12.6 AC 的重做與新增的檢查（`tests/test_app_product_entry.py`，共 40 個測試）

- **AC(3)、AC(2)、AC(1)**：`test_ac3_ac2_ac1_through_main_config`。經 `main.py --config <tmp_path 合成設定>` 規劃一條單向、一條來回，內容與 stub 版相同（共用的 `two_plans`：路線確認區塊、規則 1～4、天氣表、`user_text` 的 LM-6）。
  - AC(2)：兩次規劃共用同一個 Planner、授權與 ledger（`is`），`load_backend` 只被呼叫 1 次（快取）。
  - H-1：`env_file` 等於替換後的路徑。
  - AC(1)：畫面、session state、標準輸出／錯誤中都沒有假金鑰。
  - stub 版 `test_ac3_a_one_way_and_a_round_trip_plan_end_to_end` 保留。
- **AC(4)**：
  - `test_ac4_main_without_config_is_v1`，參數化 `["main.py"]`、`["main.py","--other","x"]`、`["main.py","--configx","y"]`：與 v1 相同（7 項名稱的 TX-APP-NOT-READY、`start_plan` 0 次、`load_backend` 0 次、FI-1 可用）。`--configx` 證明不接受縮寫。
  - `test_ac4_main_with_a_broken_configuration_lists_all_eight`：全部 8 項不就緒、`start_plan` 0 次、`env_file` 正確，路徑不在畫面上。
- **AC(5)（CL-CONF-12）**：`test_ac5_a_target_gpx_path_reaches_the_plan_as_its_sha256_only[stub|main]`。
  - 排除只限 `fi6_own_state`：使用者鍵 `K_GPX`，與 Streamlit 為同一元件保存的 `$$ID-<hex>-K_GPX`，含 `_old_state:`／`_new_session_state:` 內層。
  - 每個被排除的值都必須是 `str` 並等於輸入的路徑，而且 `K_GPX` 一定在被排除的鍵之中；其他每一個鍵照舊掃描。
  - `test_cl_conf_12_the_exclusion_is_only_the_fi6_element` 檢查判斷式本身（`K_GPX_copy`、`copy_K_GPX` 等不被排除）。
- **AC(11)**：`test_ac11_e9_the_main_entry_imports_load_no_anthropic` 改為斷言子程序中 `moto_copilot.product.backend` 與 `mtc_app` 確實被載入（`HAS_BACKEND True`），而且沒有 `anthropic`、`mtc_demo`、`ui0_*`、`experiments`。`tests/test_app_page.py` 既有的 E-9 照舊通過。
- **§3.5**：
  - `test_cl_conf_11_the_eighth_pair_is_strictly_inside_allowed`：新文在 `tests/test_app_page.py` 恰好出現一次，落在 `_allowed` 本體內；原文與新文的每一行以 4 個空格開頭且不是 `def`。
  - `test_cl_conf_11_allowed_lets_only_main_import_the_two_names`：§3.5 的 5 個反向檢查。
  - 模組說明已改為實際情形。
- **AC(7)**：§7.3 的瀏覽器紀錄依 §6.2 維持有效（`form.py` 位元不變，12.2 第 1 步）。**可選的 `streamlit run app/main.py -- --config` 實際啟動：NOT RUN**（MAY；不影響結案）。
- 其他 AC 的程式位元不變（11 個檔＝`820e22b`），證據依 §6.2 維持有效。

### 12.7 突變（§6.3；腳本在 Executor 的 scratchpad `mutate_conf5_n.py`）

每一項：暫時修改 → 跑指定的測試 → 還原原位元並以 SHA-256 核對；CRLF 檔（`tests/test_app_page.py`）以 CRLF 套用。全部之後 `git status --short` 與突變前**相同**（`git status unchanged: True`）。

| # | 突變 | 結果 | 失敗的測試 |
| --- | --- | --- | --- |
| N1 | `usage` 中第二個 `SpendAuthorization(...)` | KILLED | `test_ac3_spln_ac4_nothing_in_src_makes_a_spend_authorization` |
| N2 | `product/components.py` 中的呼叫 | KILLED | 同上 |
| N3 | 字面值引數 `SpendAuthorization(1.0, setting.reference)` | KILLED | 同上 |
| N4 | 呼叫移到模組層級 | KILLED | 同上 |
| N5 | `product/backend.py` 匯入 `planner.llm.privacy` | KILLED | `test_e9_nothing_outside_planner_llm_imports_it` |
| N6 | `product/components.py` 匯入 `planner.llm.budget` | KILLED | 同上 |
| N7 | `app/main.py` 另外匯入 `ConfiguredBackend` | KILLED | `test_e8_dd_app3_the_imports_of_the_app2_files` |
| N8 | `mtc_app/page.py` 匯入 `moto_copilot.product.backend` | KILLED（兩次分開跑） | `test_e8_dd_app3_the_imports_of_the_app2_files`；`test_ac11_e9_importing_mtc_app_page_loads_no_product_no_llm_no_anthropic` |
| N9 | `main.py` 忽略 `--config` | KILLED | `test_ac3_ac2_ac1_through_main_config` |
| N10 | `main.py` 不用 `st.cache_resource` | KILLED | 同上（AC(2)：`load_backend` 被呼叫超過 1 次） |
| N11 | `main.py` 不給 `env_file` | KILLED | 同上（記錄 `env_file` 的斷言） |
| N12 | `_allowed` 允許任何 `moto_copilot.product` 模組與任何名稱 | KILLED | `test_cl_conf_11_allowed_lets_only_main_import_the_two_names` |
| N13a | 應用程式把路徑另存到 `K_GPX + "_copy"`（`form.py`），排除用收緊後的規則 | KILLED | `test_ac5_…[stub]`、`test_ac5_…[main]` |
| N13b | 同 N13a，另把 AC(5) 的排除改回子字串 `F.K_GPX in key` | SURVIVED（預期） | —（證明收緊之前的排除放過這個缺陷） |
| M1 | 每次 `new_context` 建立新的 `SpendAuthorization`、transport 與 Planner | KILLED | `test_ac3_ac2_ac1_through_main_config`、`test_ac3_a_one_way_and_a_round_trip_plan_end_to_end` |

§6.3 的 N13 是「排除改回子字串，並使應用程式另存」的組合；它在收緊之前存活（N13b），收緊後的 AC(5) 抓到同一個應用程式缺陷（N13a）。

### 12.8 自我驗證的 pytest 與 §6.4 的檢查

- `tests/test_app_*.py`、`tests/test_product_*.py`、`tests/test_ing_integration.py`、`tests/test_planner_pln5.py`（工作樹，Commit B 之前）：**1591 passed in 266.52s**。
- 先前的子集（`tests/test_planner_pln5.py`、`test_app_page`、`test_app_results`、`test_app_weather`、`test_app_e2e`、`test_app_backend`、`test_app_profile_upload`）：1007 passed in 186.88s。
- 完整 pytest：依 §6.4 由派工者在位元等於最終 commit 的乾淨 worktree 執行，是權威的證據；本 Executor 的完整執行結果見 report（不是 audit 證據）。
- `git diff --stat 091ddab..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/planner/llm`：**空**。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'`：**0** 行。
- 修改的檔在 index 都是 LF（`app/main.py`、`tests/test_planner_pln5.py`、`tests/test_app_product_entry.py`、本 worklog 在工作樹也是 LF；`tests/test_app_page.py`、`test_app_results.py`、`test_app_weather.py` 在工作樹是 CRLF，由 `core.autocrlf` 轉換，與修改前相同）。
- `tests/test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 與 D-39 的凍結檔沒有修改。

### 12.9 Concerns 與狀態

- C-1、C-2、C-3 依 DA 裁決關閉（待 R1）。O-1 不在本 Ticket，去處是 TI-CONF-FUEL-FMT（DA，SPEC-DOC v3）。
- 沒有新的 CONCERN。
- NOT RUN：
  - `streamlit run app/main.py -- --config` 的實際啟動（MAY）；
  - 真實 `.env`、真實 API、私有檔案、真實預報與路線服務（派工禁止）。
- **Commit B**：§6.1 的修改與本節，在 `oc1-run7-e2` 作本機 commit（SA-1），沒有 push；不含 `docs/review/ui-delta-review-20261120.zip`。Commit B 是 R1 的 subject；正式 audit 由派工者依 Bindings 第 3.7 節派工。

### 12.10 更正（append-only）

- 12.2 第 3 項的 parent 寫錯：Commit B 是 **`cdc357e1c3cca28827d4a788d351b1df2939f6f6`**，parent 是 **`566c3a8`**，不是 `3a29e92`。核對與 commit 之間，Orchestrator 又 commit 了 3 個紀錄（`263592a`、`10931b9`、`566c3a8`），只改 `docs/governance/records/`（W-ING-SEED 的 audit、run record 事件 383／384）。`git diff a2da0a6 cdc357e --name-only` 中，CONF-5 以外的檔只有這些紀錄檔。
- Commit B 的 7 個檔就是 12.3、12.4 與本 worklog。本更正另作一個只含本 worklog 的 commit；程式與測試的位元與 `cdc357e` 相同。

## 13. Closure（P8；run record 事件 387、389）

### 13.1 R1

- 紀錄：`docs/governance/records/audit/issue-86-c1-r1.md`（commit `eaf8aba`，SHA-256 `f4a3eadd71f2153e0556083a234c29d5aefd7faf7aed10ff6cf7641df5ebfa21`）。
- Reviewer：agy，`gemini-4-neon-medium`；worktree HEAD `b99eee7`，BASE `0731ca9`。
- **Verdict：PASS**；blocking 0；routing signals 0。

### 13.2 派工者的核對（Reviewer 的 NV-1、NV-2）

- NV-1（git 的核對），派工者執行，全部通過：
  - Commit A `a2da0a6` 的 11 個檔與 `conf5-impl-held`（`820e22b`）的 blob 相同；
  - Commit B `cdc357e` 與 C `c39a039` 的檔案清單符合授權；
  - `0731ca9..HEAD` 中凍結檔與 FM-6 的路徑沒有變更；
  - 私有檔的數量 0。
- NV-2（AppTest 與完整 pytest）：派工者在乾淨 worktree、位元等於 `c39a039` 執行完整 pytest，**17229 passed**（事件 387）。這是 §6.4 的權威證據；12.8 中本 Executor 在共用 checkout 的執行（17229 passed in 1022.30s，報告中記錄）不是 audit 證據。

### 13.3 Finding R1-86-01（Low，non-blocking）

- 內容：`tests/test_app_product_entry.py` 的 fixture `via_main` 在 `entry is None` 時不包裝 `B.load_backend`，所以 `test_ac4_main_without_config_is_v1` 第 466 行的 `assert seen == []` 一定成立，沒有檢查作用（vacuous）。
- Disposition：**accept-as-is**，記為 **TI-86-VIA-MAIN**，在下一次經授權的測試維護時修正。本 Executor 沒有修改程式或測試。
- 對 12.5 的更正（12.5 本身不改）：「沒有 `--config` 時不呼叫 `load_backend`」這句的依據**不是**第 466 行，而是：
  - 同一測試第 462、467 行的斷言（7 項不就緒、FI-1 開關沒有停用）；
  - `app/main.py` 第 29～30 行（`config is None` → `backend.ProductBackend()`）。
- 12.6 對 AC(4) 寫的「`load_backend` 0 次」，同樣以上述依據為準。

### 13.4 剩餘的 tracked items

- **TI-86-VIA-MAIN**（13.3）。
- **TI-CONF-FUEL-FMT**：O-1，「採用的條件」中出發油量以整數顯示；去處是 SPEC-DOC v3，owner 是 DA。不屬 CONF-5。

### 13.5 狀態

- **CLOSED（P8）**。這次收尾只改本 worklog（檔首的狀態列與本節），沒有修改程式或測試；本機 commit，沒有 push。
