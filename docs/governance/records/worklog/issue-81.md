# Worklog — Issue #81（ING-3）：Profile 區的上傳與更新（`app/`）

| 欄位 | 內容 |
| --- | --- |
| Work item | ING-3（GitHub Issue #81），SPEC-ING v1 的第三張 Ticket（§6.3），cycle 1；G-ING |
| Lane | Formal（`docs/governance/records/decisions/derivation-spec-ing.md` 第 3 節；OC-1 Run 7） |
| Run | `docs/governance/records/run/run-20261127-oc1-run7.md`（Run 7 Orchestrator 派工；並行度 2，同一 checkout 中有 CONF-2（#83）的 Executor。本 Executor 沒有修改、沒有 stage run record 或 CONF-2 的檔） |
| 高風險類別 | **H-2**、**H-3**（SPEC-ING §6.3 的標示；第 0 節逐項判定） |
| 狀態 | **CONCERNS**：AC(1)～(10)、(12) 的實作與測試完成且通過；**AC(11)「完整 pytest 通過」未達成**：3 個既有測試因契約要求的變更而失敗（C-1～C-3），依派工不修改這些測試、不繞過，交 Design Authority 裁決 |
| 起點 | branch `oc1-run7-e2`，派工時 HEAD `34aabe2`；工作期間 CONF-2 的 Executor 在同一 checkout 加了 `7014834`、`88b57ce`、`95b096f`（都不碰本 Ticket 的檔）。實作 commit 的 parent 是 `95b096f` |
| 受審 subject | **`340ea0e`**（實作與測試）；本 worklog 在之後的 record-only commit |
| 日期 | 2026-12-03（本機時間 `+08:00`） |

## 0. 高風險類別的涉及判定（`decision-20261117-high-risk-categories.md` §4）

Formal：DA 已在 SPEC-ING §6.3 標示 H-2、H-3，依 §4 第 3 項不自行降級。結案前以最終 diff 重新判定，結論不變。

| 類別 | 判定 | 依據 |
| --- | --- | --- |
| H-1 憑證、機密與付費呼叫 | **不涉及** | 沒有新的 client、端點、環境變數或 log；規劃仍是示範後端的腳本（所有 AppTest 在 `no_network_no_llm` 與 Anthropic 建構計數之下） |
| H-2 私有騎乘資料與位置 | **涉及**（DA 標示） | 判定 3.2 第 5 項：Streamlit 的 GPX 上傳、保存與顯示。上傳的位元組只以 `[f.getvalue() for f in files]` 交給 `ProfileStore.update`；更新後舊的上傳元件 key 自 session 移除、計數加 1，元件以新 key 重畫為空（AC(3)）；session 中沒有 `bytes`、`UploadedFile` 或檔名（掃描 public state 與 `_old_state`、`_new_session_state`；掃描器在檔案仍在元件中時會失敗，證明它看得到檔案）；頁面不列出檔名，合成檔名只出現在上傳元件本身（AC(9)）。正式入口與示範入口沒有保存區、沒有上傳元件、正式入口重跑時不開任何檔（AC(1)(2)）。測試只用 `tmp_path` 的保存區與測試時產生的合成 GPX；沒有 `.gpx` 進 git |
| H-3 實驗與宣稱的誠信 | **涉及**（DA 標示） | 判定 3.3 第 4 項：隱私說明與介面文字。新文字全部是 DD-ING-13 的原文（逐字測試）；TX-ING-* 與 U-7 不含「只在你的電腦」「不會離開」「不寫入磁碟」「只留在記憶體」「本機」「P90」「百分位」「已驗證」「警特報」（AC(9)）；示範入口說明摘要是示範用的模擬資料 |
| H-4 決策關卡的 fail-closed 語義 | 不在 §6.3 的標示內；相關處理記錄於此 | 摘要讀取不到（busy、inconsistent、內部錯誤）時，頁面以 `S.PACE_UNKNOWN` 視為「版本未知」，舊結果標為過期（C-6） |

## 1. Contract reference

契約鏈：OC-1 → SPEC-ING v1 → Issue #81。

| 層 | 檔案或位置 | 識別（SHA-256 是 `git show HEAD:<path>` 的位元組；最後的變更） |
| --- | --- | --- |
| Outcome Contract | OC-1，`docs/governance/records/outcome-contract.md` | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416`（`01f3ea4`） |
| Spec | SPEC-ING v1，`docs/governance/records/decisions/derivation-spec-ing.md`（§6.0、§6.3、§5 DD-ING-12～14、§16 CL-ING-1～3、§17 CL-ING-4～6） | `9e0e5f8375ecacc142c3166b23cb2ed9bd0796c73b88e5693298c2c563b42cb6`（`916f795`） |
| DA record | `docs/governance/records/decisions/decision-20261203-issue80-qda.md`（CL-ING-4～6） | `e9702ec037dd92493e255591bdf39c38a27d18e2934c22196e54923540216567`（`916f795`） |
| SPEC-APP | `docs/governance/records/decisions/derivation-spec-app.md`（BE-1、BE-4、PF-1～PF-5、SS-*、TI-APP-ERR-2、CL-APP-13） | `9c4de6c20baddf6742e815ccc1bffd5606cc5b83d9d927349f926d12c3d1d144`（`8712690`） |
| 高風險類別 | `decision-20261117-high-risk-categories.md` | `4c03b64257f40488fc6e24f34a325aa515ef1b547d1ad01c466a50455436d1eb`（`23d5524`） |
| Bindings | m9（`docs/governance/project-bindings.md`） | `301617da5d61cecef6b855a336d2bfe2624fae2e6fa5be3c19d6e19a8bff71a8`（`169cf9c`） |
| Ticket | GitHub Issue #81 | Body SHA-256 `a769cc9275f2d39126dec90797b27eb35b77d9f8e43381253d5fe861e6d1997f`（派工所記，已核對） |

**派工的追加限制**：只修改 `app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`、`app/mtc_demo/backend.py`；新增 `tests/test_app_profile_upload.py`；`tests/test_app_page.py` 只限 PF-3、PF-4 與 TX-APP-PROFILE-UPLOAD-PENDING 的斷言；`tests/app_support.py` 只限新增測試用的保存區後端；加上本 worklog。其他既有測試因契約變更而失敗時停止該部分、交 DA，不修改、不繞過。`history/` 原樣使用；CL-ING-6 的凍結 prompt 測試不變且通過；只用合成資料、不連網、不讀 `.env` 與 `data/`、不啟動 Streamlit server（只用 AppTest）；以 `git commit --only` 只提交自己的路徑；不 push；不 stage `docs/review/ui-delta-review-20261120.zip`；不碰 CONF-2 的檔。

## 2. Executing role and binding reference

- 角色：Executor（`gov-executor` definition），subagent，agentId `ad9cedfaa878d87ff`（`agent-ad9cedfaa878d87ff.meta.json` 的 `agentType` 是 `gov-executor`）。
- 自我觀測（不是派工者的正式核對）：以 Bindings 第 3.6 節的方式讀該 agent 的 `.jsonl`，寫本 worklog 時觀測到 `{('claude-opus-5-5', 'high'): 239}`，只有一個元素。本 session 中途曾因 context 用盡而自動壓縮後續接（同一 agentId、同一 transcript）。
- Bounded assignments：**沒有派工**任何 `gov-investigator` 或 `gov-bounded-worker`，也沒有其他 subagent 或 skill。
- Escalation／替代：沒有。

## 3. 範圍與排除

**修改**（§6.3 列出的檔）：

- `app/mtc_app/backend.py`：BE-1 的 `profile_store()`（Protocol 與 `ProductBackend`，後者回傳 `None`）；`summary_from_store(store)`（`current()` 加 BE-4 的 `profile_summary_from`）；`ProfileRead`／`read_profile`（`StoreBusy` → `busy`，`StoreInconsistent` → `inconsistent`）；`ProfileUpdate`／`update_profile`（只有計數；`StoreBusy`、`StoreInconsistent`、各 `UpdateRefused` → 拒絕代碼；其他例外不捕捉，交給頁面的 TI-APP-ERR-2）；`profile_store_of(backend)`；`PROFILE_PROBLEMS`、`UPDATE_REFUSALS`。`app/` 中只有本檔匯入 `moto_copilot.history`。
- `app/mtc_demo/backend.py`：`DemoBackend.profile_store()` 回傳 `None`。
- `app/mtc_app/texts.py`：DD-ING-13 的 TX-ING-* 文字與 `ing_result(added, skipped, unreadable)`；TX-APP-PROFILE-UPLOAD-PENDING 保留定義（SPEC-APP 的紀錄文字，`test_e7` 仍逐字比對），頁面不再使用。
- `app/mtc_app/session.py`：`RESULT_PACE`（列入 `RESULT_KEYS`，存結果時一併存下摘要的 `pace_version`）、`PROFILE_RESULT`（`mtc-profile-result`）、`PROFILE_UPLOAD_COUNT`、`PACE_UNKNOWN`；`cancel_if_profile_changed`（比照 SS-7 取消追問）；`stale_reason(values, pace_version)`（TX-ING-STALE-PROFILE 在欄位理由之前）；追問元件 key 的常數 `CLARIFY_KEY_PREFIX`、`CLARIFY_REPLY_SUFFIX` 與 `reply_key`（TI-APP-PAGEDOC-1）。
- `app/mtc_app/page.py`：模組說明（TI-APP-PAGEDOC-1）；PF-1～PF-5 依 DD-ING-12 改寫（`render_profile`、`_read`、`_update`、`_uploader`、`_render_update_result`、`_render_read`、`_render_summary`）；`render` 加上 `_checked` 包住的追問取消與過期判定。
- `tests/app_support.py`：檔尾新增 `StoreBackend`（只新增）。
- `tests/test_app_page.py`：2 個斷言（第 6 節）。

**新增**：`tests/test_app_profile_upload.py`（33 個測試函式，collect 47 個測試）。

**沒有修改**：其他所有既有檔，含 `src/`（`history/`、`ingest/`、`pace/`、`contracts/`、`planner/`、兩個 `prompts.py`、`budget.py`、`transport.py`）、`experiments/`、FM-6、`app/main.py`、`app/demo.py`、`mtc_app/form.py`、`results.py`、其他測試檔（含 `test_app_backend.py`、`test_app_results.py`、`test_e2_runner.py`）、`docs/`（本 worklog 除外）、`DESIGN.md`、`README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude/`、run record、GitHub Issue；CONF-2 的檔。

**排除**（§6.3 之外）：正式入口的保存位置與 `ProductBackend` 的接線（CONF-1）；文件同步（TI-ING-DOC）。

## 4. Work performed

1. 讀 Bindings m9、Implementation Profile §3～§5、§9、治理 §3.5、§3.7、§3.8；SPEC-ING §5（DD-ING-12～14）、§6.0、§6.3、§16、§17；UI_CR01_DELTA §3；`history/store.py`、`ledger.py`、`reading.py`；`tests/history_synthetic.py`、`tests/test_history_store.py` 的輔助函式；既有 app 測試中約束程式的檢查（`test_app_page.py`、`test_app_backend.py`、`test_app_e2e.py`）；worklog `issue-80.md`（格式）。
2. 以 AppTest 探針確認 Streamlit 1.67.0 的行為：`st.empty()` 中以新 key 重畫上傳元件時，舊 key 自 session 消失、新元件的值是 `[]`；正式入口重跑時沒有任何開檔。
3. 實作（第 3 節）與測試（第 5 節）。第一次執行既有 app 測試：`test_ac7_dm1` 發現頁面說明字串中的 `` `.gpx` ``，改寫為「GPX files」（本 Executor 的文字）；`TX-ING-NONE-SELECTED` 的 `.gpx` 是 DD-ING-13 原文，保留（C-2）。原先把 TX-APP-PROFILE-UPLOAD-PENDING 刪除並修改 `test_e7` 的清單，改為保留定義、撤回該斷言修改，以減少既有測試的變更。
4. Self-verification（第 7 節）：新測試、9 個突變（含控制組）、§6.0 檢查、完整 pytest。
5. 本機 commit（實作與測試）`340ea0e`，之後本 worklog 的 record-only commit。

## 5. AC 表

`[n]` 是 parametrize 的案例數。U＝`tests/test_app_profile_upload.py`。

| AC | 內容 | 測試 | 判定 |
| --- | --- | --- | --- |
| (1) | `app/main.py`：PF-3 文字與 TX-ING-NO-STORE，沒有上傳元件與「更新 Profile」，沒有開檔 | U `test_ac1_the_product_entry_has_no_store_no_upload_and_opens_no_file`（`ProductBackend().profile_store() is None`；第二次執行時 `builtins.open`、`io.open`、`os.open` 的呼叫數是 0；Profile 區的 TX-APP-PROFILE-NOT-SET、第一個 caption 是 TX-ING-NO-STORE；頁面上沒有 TX-APP-PROFILE-UPLOAD-PENDING、上傳元件、更新按鈕與 `st.status`）；既有 `test_app_page.py::test_ac1_main_profile_block_pf3_pf4_pf5`（修改後的斷言） | PASS |
| (2) | `app/demo.py`：TX-ING-DEMO-NO-UPLOAD、沒有上傳元件，示範摘要與「模擬」標籤不變 | U `test_ac2_the_demo_entry_has_no_upload_and_its_summary_is_unchanged[2]`（預設案例與 `coverage-zero`；三個 metric 與類別表等於 `DemoBackend(case).profile_summary()`；有 `:violet-badge[模擬]`）；既有 `test_app_page.py::test_ac2_profile_with_enough_data_pf2`（修改後的斷言）與其他 PF 測試 | PASS |
| (3) | 上傳元件接受多個 `.gpx` | U `test_ac3_the_upload_element_takes_several_gpx_files`（`accept_multiple_files`、`allowed_type == [".gpx"]`、label、key `mtc-profile-upload-0`、在 Profile 區內、按鈕與 U-7） | PASS |
| (3) | 沒有選檔就按 → TX-ING-NONE-SELECTED，`update` 0 次 | U `test_ac3_a_press_without_a_file_warns_and_does_not_update`（`ProfileStore.update` 計數 0；沒有 `st.status`；保存區位元組不變） | PASS |
| (3) | 三個合成檔（一個重複、一個不可讀取）→ `st.status` 與步驟、TX-ING-RESULT 逐字（`st.warning`）、摘要等於 `profile_summary_from(store.current())`、元件清空、session 中沒有 bytes／UploadedFile／檔名 | U `test_ac3_three_files_one_duplicate_one_unreadable`（`update` 1 次、3 筆、`now` 有時區；一個 `Status`，標題 TX-ING-STATUS-DONE、`complete`，子元素依序是 TX-ING-STEPS，位置在 Profile 區之後、Trip Planner 標題之前；`「處理結果：新增 1 個；略過 1 個內容重複的；1 個無法讀取（原因：不是可讀取的 GPX 檔）。」` 是 warning、不是 info；metric 與類別表等於 BE-4；上傳元件是 `("mtc-profile-upload-1", [])`、舊 key 不在 session；session 掃描在更新前失敗、更新後與下一次執行都通過）；U `test_ac3_a_result_without_an_unreadable_file_is_info`；U `test_ac3_the_result_text_follows_the_reasons_order_and_the_unchanged_sentence`；U `test_ac3_update_profile_reports_counts_only` | PASS |
| (4) | 有保存區而沒有配速表 → 預設展開、TX_U6_NO_GPX、沒有 metric | U `test_ac4_a_store_without_a_table_is_open_and_shows_u6_no_gpx`；U `test_ac4_a_store_with_a_table_is_closed` | PASS |
| (5) | `StoreBusy`、`StoreInconsistent`、各 `UpdateRefused` → 固定文字，保存區不變 | U `test_ac5_a_refused_update_shows_its_text_and_the_store_is_unchanged[4]`（busy：按下前建立 `store.lock`；inconsistent：竄改已保存的 GPX 後上傳新檔；no_timed_segment：每 20 秒一點的合成檔；trip_id_exhausted：`store.json` 加上 T998 保留項目後上傳兩個新檔；各自的文字是 warning、`st.status` 標題 TX-ING-STATUS-UNCHANGED、`error`；沒有 TX-ING-RESULT；保存區快照不變；元件清空；session 乾淨）；U `test_ac5_invalid_rows_shows_the_internal_error_and_the_store_is_unchanged`（注入；C-4）；U `test_ac5_a_busy_store_shows_busy_in_the_profile_block`；U `test_ac5_an_inconsistent_store_shows_its_text_and_no_summary`（竄改 `rows/`）；U `test_ac5_update_profile_maps_each_refusal[5]`；U `test_ac5_read_profile_maps_busy_and_inconsistent` | PASS |
| (6) | CR-P6：有結果時更新 → TX-ING-STALE-PROFILE、舊結果保留、`start_plan` 與 `new_context` 次數不變；有追問時更新 → 取消；只上傳重複檔 → 沒有過期提示 | U `test_ac6_an_update_after_a_plan_makes_the_result_stale_and_plans_nothing`（`start_plan`、`continue_plan`、`new_context` 計數不變；過期提示等於 `TX_APP_STALE.format(reason=TX_ING_STALE_PROFILE)`；同一個結果物件、Trip Result 分頁內容不變；再改欄位時 Profile 理由在前）；U `test_ac6_a_plan_after_an_update_stores_the_new_version_and_is_current`；U `test_ac6_only_duplicates_give_no_stale_notice`；U `test_ac6_an_update_cancels_a_pending_clarification`（`one-round-several-questions`；PENDING 消失、TX-APP-CLARIFY-CANCELLED、`continue_plan` 0 次；C-5）；U `test_ac6_a_store_that_cannot_be_read_counts_as_changed`（C-6）；U `test_ac6_the_session_constants` | PASS |
| (7) | TI-APP-ERR-2：`store.update`、更新後的摘要讀取、過期判定各注入例外 → 只有 TX_APP_INTERNAL、沒有「沒有過期提示的舊結果」 | U `test_ac7_an_exception_of_the_update_shows_the_internal_error_only`；U `test_ac7_an_exception_of_the_summary_after_an_update`（更新已寫入 `user-01`，之後讀取失敗；Profile 區的錯誤只有 TX_APP_INTERNAL、沒有 metric）；U `test_ac7_an_exception_of_the_stale_check`；U `test_ac7_an_exception_of_the_first_summary_read`。共同檢查：有 TX_APP_INTERNAL；頁面字串沒有例外訊息標記、`RuntimeError`、`Traceback`；`OUTCOME`、`SUBMITTED`、`RESULT_PACE` 都已清除；沒有過期提示；Trip Result 分頁是 TX_APP_IDLE | PASS |
| (8) | CL-APP-13：按鈕沒有 `on_click`（AST） | U `test_ac8_the_update_button_has_no_callback`（更新按鈕只有 `key`；上傳元件只有 `type`、`accept_multiple_files`、`key`；`page.py` 中唯一的 `on_*` 是 PG-4 的載入按鈕）；既有 `test_app_e2e.py` 的 callback 清單不變且通過 | PASS |
| (9) | 合成檔名只出現在上傳元件；新文字沒有隱私宣稱 | U `test_ac9_the_file_names_are_only_in_the_upload_element`（選檔後含 `synthetic-` 的葉節點只有 `FileUploader`；更新後頁面上沒有 `synthetic-`，上傳元件以外沒有 `.gpx`）；U `test_ac9_the_new_texts_make_no_privacy_claim`（TX-ING-* 全部與 U-7） | PASS |
| (10) | `app/` 中只有 `mtc_app/backend.py` 匯入 `moto_copilot.history` | U `test_ac10_only_the_backend_imports_the_history_package`（AST，含相對匯入） | PASS |
| (11) | 完整 pytest 通過；修改的既有斷言列在 worklog | 完整 pytest：`3 failed, 16671 passed`（第 7.3 節）；3 個失敗是 C-1～C-3。斷言：第 6 節 | **FAIL（待 DA）** |
| (12) | 突變 | 第 7.2 節：8 個突變全部被測試抓到，控制組通過 | PASS |
| DD-ING-13 | 文字逐字 | U `test_dd_ing_13_the_texts_are_word_for_word_the_record`（每段文字以「」出現在 DD-ING-13 列；`TX_ING_REASONS` 的順序等於 `REASONS`；`page.py` 不再引用 TX-APP-PROFILE-UPLOAD-PENDING） | PASS |
| TI-APP-EOL-1 | LF | U `test_the_committed_bytes_are_lf[7]`（修改的 5 個 app 檔、`app_support.py`、新測試檔） | PASS |

## 6. 修改的既有斷言（`tests/test_app_page.py`）

只有兩行，都屬 PF-4／TX-APP-PROFILE-UPLOAD-PENDING 的斷言（DD-ING-12 (3)：以 TX-ING-NO-STORE／TX-ING-DEMO-NO-UPLOAD 取代）：

| 行 | 測試 | 原斷言 | 新斷言 |
| --- | --- | --- | --- |
| 321 | `test_ac1_main_profile_block_pf3_pf4_pf5` | `assert T.TX_APP_PROFILE_NOT_SET in inside and T.TX_APP_PROFILE_UPLOAD_PENDING in inside` | `assert T.TX_APP_PROFILE_NOT_SET in inside and T.TX_ING_NO_STORE in inside       # PF-3, DD-ING-12 (3)` |
| 511 | `test_ac2_profile_with_enough_data_pf2` | `assert T.TX_APP_PROFILE_UPLOAD_PENDING in inside` | `assert T.TX_ING_DEMO_NO_UPLOAD in inside                                    # DD-ING-12 (3)` |

`test_e7_the_da_texts_are_word_for_word_the_record` 的清單沒有修改（TX-APP-PROFILE-UPLOAD-PENDING 保留定義）。

`tests/app_support.py` 只在檔尾新增 `StoreBackend` 一節（說明與類別），既有內容不變。

## 7. Evidence

### 7.1 新測試

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_app_profile_upload.py` → `47 passed`。

### 7.2 突變（AC(12)）

在 scratchpad 中的暫時副本（`app/`、`src/`、`tests/`、`pyproject.toml` 的複本，repository 之外）逐一套用，以 `python -I -m pytest --rootdir <副本> -c <副本>/pyproject.toml <副本>/tests/test_app_profile_upload.py -k "not word_for_word and not committed_bytes"` 執行（排除需要 `docs/` 與 Git 的兩組），並確認匯入的 `mtc_app`、`moto_copilot` 來自副本；每次執行後刪除副本，最後確認沒有殘留。

| 突變 | 結果 | 抓到的測試 |
| --- | --- | --- |
| M0 控制組（不變） | 39 passed | — |
| M1 更新後不清除上傳元件（不移除舊 key、不加計數、不重畫） | 6 failed | `test_ac3_three_files_…`、`test_ac5_a_refused_update_…`、`test_ac7_an_exception_of_the_update_…` |
| M2a 過期判定不比較 `pace_version` | 3 failed | `test_ac6_an_update_after_a_plan_…`、`test_ac6_a_plan_after_an_update_…`、`test_ac6_a_store_that_cannot_be_read_…` |
| M2b 追問取消不比較 `pace_version` | 1 failed | `test_ac6_an_update_cancels_a_pending_clarification` |
| M2c 存結果時不存 `pace_version` | 3 failed | `test_ac6_a_plan_after_an_update_…`、`test_ac6_only_duplicates_…`、`test_ac6_a_store_that_cannot_be_read_…` |
| M3a `update` 例外時不清除結果 | 1 failed | `test_ac7_an_exception_of_the_update_…` |
| M3b 摘要讀取例外時不清除結果 | 1 failed | `test_ac7_an_exception_of_the_summary_after_an_update` |
| M3c 過期判定例外時不清除結果 | 1 failed | `test_ac7_an_exception_of_the_stale_check` |
| M4 在 `on_click` 中處理更新 | 7 failed | `test_ac8_the_update_button_has_no_callback`、`test_ac3_three_files_…`、`test_ac5_a_refused_update_…`、`test_ac7_an_exception_of_the_update_…` |

### 7.3 完整 pytest

`.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider -rf`（repo 根目錄，最終程式碼，實作 commit 之前的 working tree，內容與 `340ea0e` 相同）：**`3 failed, 16671 passed in 530.31s`**。失敗的三個都是第 9 節的 C-1～C-3，都不是本 Executor 可修改的檔，也都不是 CONF-2 的並行工作造成的：

- `tests/test_app_backend.py::test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter`（C-2）
- `tests/test_app_backend.py::test_e8_dd_app3_the_imports_are_the_allowed_ones`（C-1）
- `tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines`（C-3）

`test_e2_runner.py::test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在此次執行中通過，另單獨執行一次：`1 passed`。

參考：派工後、修改程式碼之前開始的一次完整執行（執行期間程式碼被修改，結果不作 evidence）是 `16627 passed`。

### 7.4 §6.0 與邊界檢查

- `git diff --stat 34aabe2..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/history`：空（實作 commit 之後再執行一次，見第 7.5 節）。
- `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l`：0。
- 凍結檔：`git diff --stat 34aabe2 -- src/moto_copilot/planner/llm/prompts.py experiments/e2/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py`：空；`tests/test_e2_runner.py` 沒有變更，`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 在完整 pytest 中通過。
- 沒有讀取、列出或搜尋 `data/` 與 `.env`；所有搜尋都指定 `app/`、`src/`、`tests/`、`docs/` 下的路徑；沒有啟動 Streamlit server；沒有執行 `experiments/` 下的腳本；沒有網路、API、LLM 或付費呼叫。

### 7.5 結案前的重新檢查

實作 commit `340ea0e` 之後：`git diff --stat 34aabe2..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments src/moto_copilot/history src/moto_copilot/planner/llm/prompts.py src/moto_copilot/planner/llm/budget.py src/moto_copilot/planner/llm/transport.py tests/test_e2_runner.py` 是空的；`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0 行；8 個提交的檔在 index 中都是 `i/lf`；`tests/test_app_profile_upload.py` 與 `tests/test_app_page.py` 再執行一次：`159 passed`。`git status` 只剩本 worklog 與不屬於本 Ticket 的 `docs/review/ui-delta-review-20261120.zip`（未 stage）。

## 8. Implementation decisions（契約內的 HOW）

1. **追問元件 key 的常數放在 `session.py`**（`CLARIFY_KEY_PREFIX`、`CLARIFY_REPLY_SUFFIX`、`reply_key`）：`page.py` 匯入 `session.py`，反向匯入會循環；key 的字串不變（`mtc-clarify-…`、`…-reply`）。
2. **`profile_store_of(backend)`** 以 `getattr` 取 `profile_store`，沒有此方法的後端（既有測試的 `StubBackend` 等）視為沒有保存區，走 PF-3 的路徑。
3. **`StoreFormatError` 與其他非預期例外**不在 `read_profile`／`update_profile` 中轉換，由頁面的 TI-APP-ERR-2 處理（TX_APP_INTERNAL＋`clear_result`）。
4. **更新結果**（`ProfileUpdate`，只有計數與代碼）存在 `mtc-profile-result`，到下一次按下按鈕前都顯示；`st.status` 只出現在更新的那一次執行。
5. **`update` 例外時**移除 `st.status`，只顯示 TX_APP_INTERNAL；上傳元件同樣清空（已嘗試更新）。
6. **摘要讀取不到時的版本**：`S.PACE_UNKNOWN`（見 C-6）。

## 9. Concerns（交 Design Authority）

- **C-1（阻擋 AC(11)）**：`tests/test_app_backend.py::test_e8_dd_app3_the_imports_are_the_allowed_ones` 的允許清單不含 `moto_copilot.history`，而 DD-ING-1、DD-ING-12 與 AC(10) 要求 `mtc_app/backend.py` 匯入它（`from moto_copilot.history.reading import REASONS`、`from moto_copilot.history.store import …`）。該測試不在可修改清單內；依派工未修改、未繞過。需要 DA 授權更新該允許清單（或另行裁決）。
- **C-2（阻擋 AC(11)）**：`tests/test_app_backend.py::test_ac7_dm1_no_string_has_a_gpx_path_or_a_drive_letter` 禁止 `app/` 模組的任何字串含 `.gpx`；DD-ING-13 規定 TX-ING-NONE-SELECTED 是「還沒有選取任何 .gpx 檔。」（UI-0 原文），放在 `texts.py`。保留原文，沒有以拆字串等方式繞過。需要 DA 裁決（調整該檢查，例如排除 DA 文字，或修改文字）。
- **C-3（阻擋 AC(11)）**：`tests/test_app_results.py::test_r41_1_the_page_test_differs_from_app2_only_in_the_two_authorized_lines` 以 SHA-256 釘住 `tests/test_app_page.py` 的內容（還原兩行授權修改後必須等於 APP-2 版本）。§6.3 授權的 PF-3／PF-4 斷言修改（第 6 節）必然改變此雜湊。需要 DA 授權更新該釘選（新增授權行或新雜湊）。
- **C-4**：拒絕代碼 `invalid_rows` 在 DD-ING-13 沒有對應文字。實作以 `st.error(TX_APP_INTERNAL)` 顯示，保存區不變（`UpdateRefused` 時沒有寫入），所以不清除結果；`st.status` 標題是 TX-ING-STATUS-UNCHANGED。請 DA 確認或指定文字。
- **C-5**：Profile 更新取消待回覆的追問時，依「比照 SS-7」顯示 TX-APP-CLARIFY-CANCELLED「表單已修改，先前的追問已取消；請再按一次「規劃」。」，但此時表單並沒有修改。請 DA 確認沿用或指定新文字。
- **C-6**：摘要讀取不到（busy、inconsistent、內部錯誤）時，頁面把版本視為未知（`S.PACE_UNKNOWN`，fail closed）：已有的結果顯示過期提示，理由是 TX-ING-STALE-PROFILE「Profile 已更新。」，待回覆的追問被取消；保存區恢復可讀且版本與結果相同時，提示消失（`test_ac6_a_store_that_cannot_be_read_counts_as_changed`）。busy 時 Profile 多半正在更新，但 inconsistent 時這個理由的字面不精確。請 DA 確認此 fail-closed 行為與文字。

## 10. 剩餘工作

- DA 裁決 C-1～C-3 之後，依裁決修改那三個既有測試（或由 DA 指定的方式），再執行完整 pytest 以關閉 AC(11)。
- C-4～C-6 依 DA 裁決，必要時做 targeted correction。
- 正式 audit 由 Orchestrator 依 Bindings 第 3.7 節派工。
