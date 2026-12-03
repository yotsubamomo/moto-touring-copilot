# Audit record — Issue #81（ING-3，cycle 1，R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-ING v1（`docs/governance/records/decisions/derivation-spec-ing.md` §5 DD-ING-1／9／12／13、§6.0、§6.3、§16～§18 CL-ING-1～10）→ `docs/governance/records/decisions/decision-20261203-issue81-qda.md`（含 §10 C-7 裁決）→ GitHub Issue #81（body UTF-8 SHA-256 `a769cc9275f2d39126dec90797b27eb35b77d9f8e43381253d5fe861e6d1997f`） |
| 受審 subject | Detached HEAD `69ef8dee5b71791de587e6a689486fabc4d686b6`；BASE `34aabe2`；受審實作 commits `340ea0e`（ING-3 實作與測試）＋`434ac3c`（R1 之前的 targeted correction，CL-ING-7～10）；worklog commits `10c5657`、`6c46131`（只改 `docs/governance/records/worklog/issue-81.md`） |
| Audit 種類 | Ticket independent audit，**R1**，cycle 1（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 派工來源 | Run 7 紀錄 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 348 |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 5 節）

- **(a) Context independence 四項性質**：
  1. **獨立對話與上下文**：以 `--new-project` 啟動全新 agy 對話，未繼承 Executor 或 Design Authority 的對話歷史。
  2. **獨立工作樹**：於專用 detached worktree 內檢視檔案，未修改任何受審程式、測試或契約（僅寫入本 audit record）。
  3. **獨立證據重建**：所有 AC、CL-ING-7～10、H-2／H-3 與突變皆由本 Reviewer 直接讀原始碼並自行執行測試與突變腳本驗證，未將 worklog（`docs/governance/records/worklog/issue-81.md`）的主張作為證據。
  4. **角色分離**：本會話僅任 `primary_reviewer`，不作實作、不作設計裁決、不作 promote。依 Bindings m8（Run 7 事件 30），agy 為首選 `primary_reviewer`。本次派工的 binding 證據由派工者於本會話結束後依 Bindings §3.3 (3) 核對並記入 run record（事件 348），本 Reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
- **(b) Model diversity**：
  - Executor（依 Run 7 事件 342、343、345、347 與 worklog 第 2、11.5 節）：Claude path `gov-executor`，`claude-opus-5-5`（`high`）。
  - Primary Independent Reviewer（本會話）：agy，**Gemini 4 Neon (Medium)**。
  - 兩者分屬不同模型家族（Claude vs. Gemini）；待派工者完成本次派工的 binding 核對（事件 348）後即確立 model diversity（在派工者核對前不自述已驗證 binding）。

## 2. 審查範圍與執行之檢查

### 2.1 閱讀之檔案

- 契約與治理：`docs/governance/records/decisions/derivation-spec-ing.md`（全文，含 §5、§6.0、§6.3、§16～§18）、`docs/governance/records/decisions/decision-20261203-issue81-qda.md`（全文，含 §10 C-7）、`docs/governance/records/decisions/decision-20261117-high-risk-categories.md`（§3～§5）、`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 30、342～347）、`.claude/agents/gov-primary-reviewer.md`。
- Worklog（僅作對照，不採信）：`docs/governance/records/worklog/issue-81.md`。
- 受審程式與測試：`app/mtc_app/backend.py`、`app/mtc_app/page.py`、`app/mtc_app/session.py`、`app/mtc_app/texts.py`、`app/mtc_demo/backend.py`、`tests/test_app_profile_upload.py`、`tests/app_support.py`、`tests/test_app_page.py`（第 310～335、500～525 行）、`tests/test_app_backend.py`（第 900～1120 行）、`tests/test_app_results.py`（第 1080～1160 行）。

### 2.2 執行之指令與結果

所有 pytest 均依派工指示於前景以 `-p no:cacheprovider --basetemp=<agy scratch 內的新目錄>` 執行，不跑完整套件，不啟動 Streamlit server，不執行 `experiments/` 腳本，無網路連線，未存取 worktree 以外之專案路徑、`data/` 或 `.env`。

| 檢查項目 | 指令摘要 | 結果 |
| --- | --- | --- |
| 非 AppTest 目標測試（`-rxX`） | `python -m pytest -v -rxX -p no:cacheprovider --basetemp=<scratch> tests/test_app_profile_upload.py -k "reasons_order or ac8 or ac9_the_new_texts or ac10 or dd_ing_13 or ac5_update_profile or ac5_read_profile or ac6_the_session_constants or ac3_update_profile or store_backend or committed_bytes"` | **21 passed**, 28 deselected (1.63s)；無 xfail／skip 標記（`Select-String -Pattern "xfail\|skip"` 僅命中欄位名 `skipped`） |
| AppTest 目標測試（`tests/test_app_profile_upload.py` 其餘 28 項） | 先執行整檔（300s 無輸出，終止），再單測 `test_ac1_the_product_entry_has_no_store_no_upload_and_opens_no_file`（30s 停在 `AppTest` 啟動，終止）；另以獨立腳本測試 `socket.socketpair` 模擬（`127.0.0.1` loopback connect/accept）得 `BLOCKED: TimeoutError: timed out` | **NOT RUN**（見 §6 NV-2：agy Windows 沙箱阻擋 loopback TCP socket，致 Streamlit `AppTest` 的 `asyncio` proactor event loop 永久等待） |
| CL-ING-7 (1)(2)（`tests/test_app_backend.py`） | `python -m pytest -v -p no:cacheprovider --basetemp=<scratch> tests/test_app_backend.py -k "e8 or ac7_dm1"` | **13 passed**, 105 deselected (2.11s) |
| CL-ING-7 (3)（`tests/test_app_results.py`） | `python -m pytest -v -p no:cacheprovider --basetemp=<scratch> tests/test_app_results.py -k "test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines"` | **1 passed**, 106 deselected (1.27s) |
| CL-ING-6 凍結 prompt 測試（`tests/test_e2_runner.py`） | `python -m pytest -v -p no:cacheprovider --basetemp=<scratch> tests/test_e2_runner.py -k "test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"` | **1 passed**, 177 deselected (1.65s) |
| 靜態隱私／禁用匯入掃描 | `Select-String -Path app\mtc_app\backend.py,app\mtc_app\page.py,app\mtc_app\session.py,app\mtc_app\texts.py,app\mtc_demo\backend.py,tests\test_app_profile_upload.py -Pattern "data/private\|data/bmw\|\.env\|logging\|anthropic\|requests\|httpx\|urllib\|C:\\\|D:\\"` | 僅 1 筆註解提及 `anthropic.Anthropic` 計數守衛（`tests/test_app_profile_upload.py:8`），其餘 0 命中 |
| Git 歷史／檔案範圍／私有閘門 | `git log`、`git show`、`git ls-files` | **NOT VERIFIED**（見 §6 NV-1：worktree `.git` 指向沙箱外主 repo，`fatal: not a git repository`） |
| 獨立無 socket 邏輯驗證與 13 項目標突變 | 於 `<agy scratch>/r1_verify.py` 複製 `app/`、`src/`、`tests/`、`pyproject.toml` 與 `derivation-spec-ing.md`，以記憶體內 fake `streamlit` harness 直接驅動真實 `page.py`／`session.py`／`backend.py`／`texts.py`，並針對 pytest 規則測試執行突變 | 基線 `HARNESS_PASS`；**13／13 突變全數 KILLED**（詳見 §4） |

## 3. 逐項核對結果

### 3.1 SPEC-ING §6.3 AC(1)～(12)

| AC | 核對結果 | 證據（檔案與行號／測試／獨立驗證） |
| --- | --- | --- |
| (1) `app/main.py` 無保存區、無上傳元件、無開檔 | 程式與測試邏輯符合；AppTest 實跑受沙箱限制（見 NV-2） | `app/mtc_app/backend.py:367-369`（`ProductBackend.profile_store()` 回傳 `None`）；`page.py:263-270`（`store is None` 時顯示 `TX_APP_PROFILE_NOT_SET` 與 `TX_ING_NO_STORE`，不建立 uploader 與按鈕）；`tests/test_app_profile_upload.py:273-296`（含 `builtins.open`/`io.open`/`os.open` monkeypatch 計數）；`tests/test_app_page.py:321` |
| (2) `app/demo.py` 無上傳元件、`TX-ING-DEMO-NO-UPLOAD`、摘要與模擬標籤不變 | 程式與測試邏輯符合；AppTest 實跑受沙箱限制（見 NV-2） | `app/mtc_demo/backend.py:96-98`（`DemoBackend.profile_store()` 回傳 `None`）；`page.py:268`（`backend.mode == "demo"` 顯示 `TX_ING_DEMO_NO_UPLOAD`）；`tests/test_app_profile_upload.py:301-316`；`tests/test_app_page.py:511` |
| (3) 多檔 `.gpx` 上傳、無選檔警告、三檔流程、`st.status`、結果文字、摘要等於 BE-4、清空元件、session 乾淨 | **PASS**（非 AppTest 測試＋獨立 harness＋程式碼審閱；AppTest 實跑見 NV-2） | `page.py:214-217`（`type=["gpx"]`, `accept_multiple_files=True`, key 含計數）；`page.py:224-226`（無選檔顯示 `TX_ING_NONE_SELECTED` 且回傳 `False` 不呼叫 `update`）；`page.py:227-244,247-257`（`st.status`、`TX_ING_STEPS`、`update_profile`、有不可讀時 `warning` 否則 `info`）；`page.py:281-285`（pop 舊 key、計數 +1、以新 key 重畫空元件、重讀摘要）；`backend.py:236-242`（`summary_from_store` 呼叫 `profile_summary_from`）；`test_ac3_the_result_text_follows_the_reasons_order_and_the_unchanged_sentence`、`test_ac3_update_profile_reports_counts_only` PASSED；獨立 harness 驗證清除舊 key、計數 +1、session 無 bytes／檔名 |
| (4) 有保存區無配速表 → 預設展開、`TX_U6_NO_GPX`、無 metric | 程式與測試邏輯符合；AppTest 實跑見 NV-2 | `page.py:274`（`expanded=view.summary is None`）；`page.py:195-196`（`elif has_store: st.info(T.TX_U6_NO_GPX)`，不繪製 metric）；`tests/test_app_profile_upload.py:408-421` |
| (5) `StoreBusy`、`StoreInconsistent` 與各 `UpdateRefused`（含 CL-ING-8 `invalid_rows`） | **PASS**（unit 測試＋獨立 harness；AppTest 實跑見 NV-2） | `backend.py:228-233,265-274,303-320`；`page.py:149-155,187-190,241-242,256-257`（5 種拒絕皆以 `st.warning` 顯示對應固定文字、`status` 標題 `TX_ING_STATUS_UNCHANGED`、`state="error"`、不清除結果、`invalid_rows` 使用 `TX_ING_INVALID_ROWS` 且不含 `TX_APP_INTERNAL`）；`test_ac5_update_profile_maps_each_refusal[5]`、`test_ac5_read_profile_maps_busy_and_inconsistent` PASSED；獨立 harness 驗證 `invalid_rows` 行為 |
| (6) CR-P6：更新後過期提示、保留舊結果、不呼叫規劃、取消追問（CL-ING-9／10／C-7）、只上傳重複檔無過期提示 | **PASS**（常數測試＋獨立 harness＋程式碼審閱；AppTest 實跑見 NV-2） | `session.py:50,52,57,81,99,179,237-275`；`page.py:356,362,367,377,381-382`：`RESULT_PACE` 列入 `RESULT_KEYS`；更新不呼叫任何規劃函式；版本不同時 `stale_reason` 以 `TX_ING_STALE_PROFILE`（或讀取不到時 `TX_ING_STALE_UNREADABLE`）置於欄位理由之前；追問先執行 `cancel_if_changed`（SS-7），未取消才由 `cancel_if_profile_changed` 取消並標記 `by_profile=True`，故表單與 Profile 同次修改只顯示 `TX_APP_CLARIFY_CANCELLED`；版本可讀且相同時不取消亦不過期；讀取不到時依 CL-ING-10 與 DA §10 C-7 裁決一律取消／過期。獨立 harness 全數驗證通過 |
| (7) TI-APP-ERR-2：`update`、摘要讀取、過期判定注入例外 → 只顯示 `TX_APP_INTERNAL` 且清除結果 | **PASS**（獨立 harness＋程式碼審閱；AppTest 實跑見 NV-2） | `page.py:201-211`（`_read`）、`232-240`（`_update`）、`294-305`（`_checked`）：各以獨立 `try/except Exception` 捕捉，`except` 僅設 `failed = True`（符合 ER-2），呼叫 `S.clear_result()`，僅顯示 `TX_APP_INTERNAL`，不輸出例外類別、訊息或 traceback，不寫 log；獨立 harness 對三處注入 `RuntimeError("SECRET-EXC-999")` 全數通過 |
| (8) CL-APP-13：「更新 Profile」按鈕無 `on_click`（AST） | **PASS** | `page.py:278`（僅 `key=K_PROFILE_UPDATE`）；`test_ac8_the_update_button_has_no_callback` PASSED；突變 M10 KILLED |
| (9) 合成檔名僅出現於上傳元件；`TX-ING-*` 與 `U-7` 無禁用隱私宣稱 | **PASS**（字串檢查 PASSED；AppTest 樹遍歷見 NV-2） | `test_ac9_the_new_texts_make_no_privacy_claim` PASSED（涵蓋全部 `TX_ING_*` 含 CL-ING-8～10 與 `TX_U7`）；`page.py`／`backend.py`／`session.py` 皆未讀取或輸出 `file.name` |
| (10) `app/` 中僅 `mtc_app/backend.py` 匯入 `moto_copilot.history` | **PASS** | `test_ac10_only_the_backend_imports_the_history_package` PASSED；`test_e8_dd_app3_the_imports_are_the_allowed_ones` PASSED；突變 M11 KILLED |
| (11) 完整 pytest 通過；修改之既有斷言列於 worklog | 完整套件 **NOT RUN**（見 NV-2，由派工者另補）；斷言清單核對符合 | `tests/test_app_page.py` 2 處、`tests/test_app_backend.py` 3 處、`tests/test_app_results.py` 1 處均列於 worklog §6、§11.3（另有 worklog 筆誤見 R1-81-01） |
| (12) 突變涵蓋要求項目 | **PASS** | 本 Reviewer 自行執行 13 項突變全數 KILLED（§4） |

### 3.2 CL-ING-7～10 與 DA 裁決（`decision-20261203-issue81-qda.md`）

- **CL-ING-7 (1)（`tests/test_app_backend.py:1073-1078,1115-1117`）**：`_allowed` 允許 `mtc_app/backend.py` 匯入 `moto_copilot.history` 與其子模組（排除 `moto_copilot.history.__main__`）；`test_e8_the_import_check_catches_what_it_must` 新增 3 項反例（`page.py` 匯入 `history.store`、`mtc_demo/backend.py` 匯入 `history`、`backend.py` 匯入 `history.__main__`）；`FORBIDDEN_MODULES` 與測試名稱未改。13/13 測試通過。
- **CL-ING-7 (2)（`tests/test_app_backend.py:931-954`）**：`NONE_SELECTED_TEXT = "還沒有選取任何 .gpx 檔。"` 且斷言等於 `TX_ING_NONE_SELECTED`；`.gpx` 僅豁免完全相等之字串；`_DRIVE` 與 `starts_like_path` 仍套用於每一個字串；`len(exempted) <= 1`；`test_ac7_dm1_the_checks_catch_what_they_must` 未改。突變 M12（新增其他含 `.gpx` 字串）被殺死。
- **CL-ING-7 (3)（`tests/test_app_results.py:1092-1135`）**：`APP2_PAGE_TEST_SHA256` 維持 `"7ffad655527add0f7e905c7e44e9056f58f1c7b1a124f52909cd87670515ba98"` 未重算；`AUTHORIZED_LINES` 新增第 321 與 511 行兩組 `(old, new)`；註解引用 `decision-20261203-issue81-qda` 與 `CL-ING-7`；`test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 執行通過，獨立證實還原 5 組行後 SHA-256 等於 `APP2_PAGE_TEST_SHA256` 且 `difflib` 算出 `[321, 511, 1045, 1160, 1448]`。測試名稱與 `test_r41_1_the_page_test_still_passes_in_full` 未改。
- **CL-ING-8～10（`app/mtc_app/texts.py:252-254`）**：
  - `TX_ING_INVALID_ROWS = "這次的檔案無法建立個人配速表，Profile 沒有變更。"` — 與 §18 CL-ING-8 逐字相同。
  - `TX_ING_CLARIFY_CANCELLED = "Profile 已更新或目前無法讀取，先前的追問已取消；請再按一次「規劃」。"` — 與 §18 CL-ING-9 逐字相同。
  - `TX_ING_STALE_UNREADABLE = "目前無法讀取 Profile，無法確認這個結果所用的配速表是否仍是目前的版本。"` — 與 §18 CL-ING-10 逐字相同。
  - `test_dd_ing_13_the_texts_are_word_for_word_the_record` PASSED（涵蓋 DD-ING-13 與 §18 CL-ING-8～10）。
- **C-7（`decision-20261203-issue81-qda.md` §10）**：DA 裁決為 (a) 在契約內。經獨立核對：(1) 版本可讀且相同時，追問不取消、結果不過期；(2) 讀取不到（`PACE_UNKNOWN`）時，一律取消追問並標記過期；(3) 表單同次修改時僅顯示 SS-7 文字。

### 3.3 高風險類別最低核對（`decision-20261117-high-risk-categories.md` §5）

- **H-2（私有騎乘資料與位置）**：
  - 上傳 GPX 位元組僅經 `[file.getvalue() for file in files]` 傳入 `BE.update_profile` → `ProfileStore.update`（`page.py:233`、`backend.py:309`）。
  - Session state 僅存 `ProfileUpdate`（計數與固定代碼）與上傳計數器，不存 `bytes`、`UploadedFile` 或檔名；更新後移除舊 uploader key 並遞增計數重畫空元件（`page.py:282-284`）。
  - 頁面上不顯示任何檔名、路徑或例外訊息（`page.py`、`backend.py`、`session.py` 核對與突變 M5、M6）。
  - `tests/test_app_profile_upload.py` 僅使用 `tmp_path` 與 `history_synthetic.py` 產生的合成 GPX（`synthetic-*.gpx`）。
  - `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 無法於沙箱內執行（記於 NV-1，由派工者核對）。
- **H-3（實驗與宣稱的誠信）**：
  - 所有 `TX_ING_*` 文字與 `TX_U7` 均經 `test_dd_ing_13_the_texts_are_word_for_word_the_record` 與 `test_ac9_the_new_texts_make_no_privacy_claim` 核對：不含「只在你的電腦」「不會離開」「不寫入磁碟」「只留在記憶體」「本機」「P90」「百分位」「已驗證」「警特報」等禁用宣稱；示範入口保留模擬標示與 `TX_ING_DEMO_NO_UPLOAD`。
  - 未修改 E1／E2 實驗程式與凍結 prompt（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` PASSED；完整 git diff 範圍見 NV-1）。

## 4. 獨立突變驗證結果（`<agy scratch>/r1_verify.py`）

| 編號 | 突變內容 | 執行對象 | 結果 |
| --- | --- | --- | --- |
| M0 | 控制組（未突變） | 獨立 harness | `HARNESS_PASS` |
| M1 | 更新後不清除舊 uploader key（移除 `ss.pop(...)`） | 獨立 harness | **KILLED**（`AssertionError: old uploader key not popped`） |
| M2 | `stale_reason` 略過 `pace_version` 比較 | 獨立 harness | **KILLED**（`AssertionError: bad stale updated: None`） |
| M3 | `cancel_if_profile_changed` 略過 `pace_version` 比較 | 獨立 harness | **KILLED**（`AssertionError`） |
| M4 | `_update` 發生例外時不呼叫 `S.clear_result()` | 獨立 harness | **KILLED**（`AssertionError: _update exception did not clear result`） |
| M5 | 更新後將 `files[0].name` 寫入 `session_state` | 獨立 harness | **KILLED**（`AssertionError: filename leaked`） |
| M6 | `_update` 發生例外時顯示例外訊息 `str(e)` | 獨立 harness | **KILLED**（`AssertionError`） |
| M7 | 讀取不到時過期理由改回 `TX_ING_STALE_PROFILE` | 獨立 harness | **KILLED**（`AssertionError: bad stale unreadable`） |
| M8 | Profile 取消追問時顯示 `TX_APP_CLARIFY_CANCELLED` | 獨立 harness | **KILLED**（`AssertionError: CL-ING-9 text missing`） |
| M9 | `invalid_rows` 改顯示 `TX_APP_INTERNAL` | 獨立 harness | **KILLED**（`AssertionError: CL-ING-8 missing`） |
| M10 | 「更新 Profile」按鈕加上 `on_click` | pytest `test_ac8` | **KILLED**（`1 failed`） |
| M11 | `page.py` 匯入 `moto_copilot.history.store` | pytest `test_ac10` + `test_e8_dd_app3` | **KILLED**（`2 failed`） |
| M12 | `texts.py` 新增另一含 `.gpx` 字串 | pytest `test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter` | **KILLED**（`1 failed`） |
| M13 | `test_app_results.py` 期望起始行改回 `[1045, 1160, 1448]` | pytest `test_r41_1_...` | **KILLED**（`1 failed`） |

## 5. Findings

**Blocking findings：0。**

**Non-blocking findings：1。**

| ID | Severity / Blocking | 證據 | 說明與修正要求 | Disposition & Owner |
| --- | --- | --- | --- | --- |
| R1-81-01 | Low / non-blocking | `docs/governance/records/worklog/issue-81.md:192,200`（3 處） | Worklog 第 11 節中常數名稱 `APP2_PAGE_TEST_SHA256` 誤寫為 ``APP2_PAGE_TEST_`434ac3c`56``（疑為替換 commit SHA 時誤觸 `SHA2`）。`tests/test_app_results.py:1096` 實際常數名稱與值皆正確，不影響程式與測試。修正要求：更正 worklog 筆誤。 | Disposition：於 P8 結案更新 worklog 時一併更正（不重開實作）。Owner：Executor。 |

## 6. NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- | --- |
| NV-1 | Git 歷史範圍與私有資料閘門（`git diff 34aabe2..69ef8de` 檔案清單、`history/`／`ingest/`／`pace/`／`contracts/`／`product/`／`planner/`／`experiments/`／FM-6／凍結檔與 `tests/test_e2_runner.py` 未變更、`tests/test_app_page.py` 與 `34aabe2` 僅差 2 行、`git show 635b077:tests/test_app_page.py` 直接比對、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0） | **NOT VERIFIED** | 本 worktree 的 `.git` 指向沙箱外主 repo，沙箱內執行 `git` 均回報 `fatal: not a git repository`。註：CL-ING-7 (3) 之還原雜湊與起始行已直接於工作樹檔案以 `test_r41_1_...` 獨立驗證通過，凍結 prompt 亦已由 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過。 | Dispatcher（於具 git 權限環境補做 `34aabe2..69ef8de` 範圍與 `git ls-files` 核對） |
| NV-2 | `tests/test_app_profile_upload.py` 中的 28 項 AppTest 測試與完整 pytest 套件 | **NOT RUN** | (1) 派工明確指示不跑完整套件；(2) agy Windows 沙箱阻擋 `127.0.0.1` loopback TCP socket（已以 `SOCKETPAIR_CHECK: BLOCKED: TimeoutError` 實測證實），導致 Streamlit `AppTest` 無法建立 `asyncio` event loop 而永久等待。非 AppTest 之 21 項新測試與 15 項相關既有測試皆已通過，且核心邏輯與 13 項突變已由獨立無 socket harness 與 pytest 驗證。 | Dispatcher（於沙箱外全新 LF worktree 執行完整 pytest 作為補充證據） |
| NV-3 | 本次派工之 binding 證據（Bindings §3.3 (3)） | **NOT VERIFIED** | 依派工說明由派工者於本會話結束後檢核並記入 run record（事件 348）。 | Dispatcher |
| NV-4 | 真實私有 GPX 檔案之上傳、去重複與配速重建行為 | **NOT VERIFIED** | 本 worktree 不含 `data/` 與 `.env`，且 ING-3 僅使用合成資料（RB-7）。 | Acceptor（另屬 W-ING-SEED／W-LIVE-2 範圍，非 ING-3 條件） |

Verdict: PASS
