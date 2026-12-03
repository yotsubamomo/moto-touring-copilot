# Audit record — Issue #89（ING-4，cycle 1，R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-ING v1（`docs/governance/records/decisions/derivation-spec-ing.md` §6.0 共通規則、§9 SING-AC2、§17 CL-ING-6、§19 CL-ING-11）→ `docs/governance/records/decisions/decision-20261203-spec-ing-sing-ac2.md`（`e078a09`）→ GitHub Issue #89（body UTF-8 SHA-256 `910accd4a7de6e31599f9a492f79a953989b08cd5519bcfa0232c4021a23a175`，與 Run 7 §4 相同） |
| 受審 subject | Detached HEAD `66e29629f48463edc4963289a83c4e258a301592`；BASE `e078a09`；受審測試 commit `c598b74`（新增 `tests/test_ing_integration.py`）；worklog commit `66e2962`（新增 `docs/governance/records/worklog/issue-89.md`）；`e078a09..66e2962` 內其餘與 CONF-1、紀錄、run record、handoff 相關之 commits 非本案受審範圍 |
| Audit 種類 | Ticket independent audit，**R1**，cycle 1（**非** Spec Integration Audit） |
| 角色 | `primary_reviewer`（Minimal Operational Governance v2.2；Bindings m8／m9） |
| 派工來源 | Run 7 紀錄 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 353（前續裁決與建票見事件 350） |
| 日期 | 2026-12-03 |

## 1. Assurance（Bindings 第 5 節）

- **(a) Context independence 四項性質**：
  1. **Independent context**：本會話為以 `--new-project` 啟動之全新 agy 對話，未繼承 Executor 或 Design Authority 的對話歷史；派工 pack 僅提供契約、路徑與檢核入口，不含 Executor 結論。
  2. **Verifiable binding**：依 Bindings m8（Run 7 事件 30），agy 為首選 `primary_reviewer`。本次派工之 binding 證據由派工者於本會話結束後依 Bindings §3.3 (3) 核對並記入 run record（事件 353），本 Reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
  3. **Autonomous access**：本 Reviewer 於專用 detached worktree 內自行閱讀原始檔、契約與測試，並以非 AppTest 指令與獨立腳本重建證據，未將 Executor worklog（`docs/governance/records/worklog/issue-89.md`）的主張作為證據；未存取 worktree 以外之專案路徑、`data/` 或 `.env`。
  4. **Self-written record**：本 audit record 由本 Reviewer 親自寫入 `docs/governance/records/audit/issue-89-c1-r1.md`，未修改任何受審程式、測試、契約或既有檔案。
- **(b) Model diversity**：
  - Executor：Run 7 事件 350 記載派工 `gov-executor`（fresh, cycle 1, ING-4）；其正式 binding 核對依派工說明於本會話結束後由派工者補記於 run record（worklog 第 2 節自述觀測為 `claude-opus-5-5`／`high`，但非正式 binding 證據）。
  - Primary Independent Reviewer（本會話）：agy，**Gemini 4 Neon (Medium)**（正式 binding 證據待派工者記入 run record 事件 353）。
  - 因雙方正式 binding 證據於本 worktree 的 run record 尚未完備，本 record 記為 **no model diversity claim**（待派工者完成 run record 事件 353 之 binding 核對後另行確立）。

## 2. 審查範圍與執行之檢查

### 2.1 閱讀之檔案

- 契約與治理：`docs/governance/records/decisions/derivation-spec-ing.md`（§1～§10、§19 CL-ING-11）、`docs/governance/records/decisions/decision-20261203-spec-ing-sing-ac2.md`（全文）、`docs/governance/project-bindings.md`（§0～§3.6）、`docs/governance/records/run/run-20261127-oc1-run7.md`（事件 30、350～353 與 §4／§8.1）、`.claude/agents/gov-primary-reviewer.md`。
- Worklog（僅作對照，不採信）：`docs/governance/records/worklog/issue-89.md`。
- 受審檔案與相關產品／測試原始碼：`tests/test_ing_integration.py`（全文 378 行）、`tests/app_support.py`、`tests/history_synthetic.py`、`src/moto_copilot/history/ledger.py`、`src/moto_copilot/history/store.py`、`app/mtc_app/backend.py`、`app/mtc_app/page.py`、`app/mtc_app/session.py`、`app/mtc_app/texts.py`、`app/mtc_app/form.py`（key 查核）、`app/mtc_demo/backend.py`（時鐘查核）。

### 2.2 執行之指令與結果

所有 pytest 均依派工指示於前景以 `-p no:cacheprovider --basetemp=<agy scratch 內的新目錄>` 執行，不跑完整套件，不跑 AppTest 測試（`tests/test_ing_integration.py`、`tests/test_app_*.py`），不執行 `experiments/` 腳本，無網路連線，未存取 `data/`、`.env` 或 worktree 以外的 repo 路徑。

| 檢查項目 | 指令 | 結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pytest_1" tests/test_history_ledger.py` | **100 passed in 1.01s**，exit code 0 |
| 目標測試（`-rxX`）與 xfail／skip 檢查 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp="<scratch>\pytest_2" tests/test_history_ledger.py`；`Select-String -Path tests/test_history_ledger.py -Pattern "xfail\|skip"` | **100 passed in 0.93s**，無任何 `xfail`／`skip` 標記（`Select-String` 僅命中欄位名稱 `skipped`／`skipped_reserved`） |
| CL-ING-6 凍結 prompt 測試 | `python -m pytest -q -p no:cacheprovider --basetemp="<scratch>\pytest_3" tests/test_e2_runner.py -k "test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes"` | **1 passed, 177 deselected in 2.13s** |
| 新檔收集與測試數核對 | `python -m pytest --collect-only -q -p no:cacheprovider --basetemp="<scratch>\pytest_4" tests/test_ing_integration.py` | 僅收集 **1 個測試函式**：`tests/test_ing_integration.py::test_sing_ac2_the_upload_sequence_through_the_page` |
| 新檔靜態隱私／禁用項目／`store.current()` 掃描 | `Select-String -Path tests/test_ing_integration.py -Pattern "xfail\|skip\|data/private\|data/bmw\|\.env\|logging\|requests\|httpx\|urllib\|SpendAuthorization\|store\.current\|C:\\\\\|D:\\\\"` | 0 筆禁用匯入／路徑／`xfail`／`skip` 標記；`store.current()` 僅出現於第 19 行 docstring 說明不得使用，程式本體無呼叫 |
| 獨立非 AppTest 邏輯與合成資料驗證 | `python "<scratch>\verify_ing4.py"`（於暫存目錄匯入 `test_ing_integration`、檢查檔案 SHA-256 與 LF、解析全部 8 組合成 GPX 座標與年份、直接以 `ProfileStore`／`seed_store`／`BE.read_profile` 驗證 (a)～(f) 資料與 `expected_summary(FILES_B, "user-01")`） | `FILE_SHA256: 4c5bf4349afa00128f5285ffa65989eb23a18fecae37f354ddbaa14fae526e15`；`HAS_CR: False`（LF）；8 組合成 GPX 座標均在 `[9°, 11°] N, [19°, 21°] E`（遠離台灣）且年份皆為 `2030`；(b) `expected_summary` 與實算 `BE.read_profile(store).summary` 完全一致（`n_trips=3, n_segments=18, total_km=17.975, min_segments=30`）；(c)～(f) 保存區行為全數 `PASS`。**另發現 `FILES_B` 全部 18 段皆落於 `C3`，與第 72–73 行註解不符（見 R1-89-01）** |
| Git 範圍與私有資料閘門 | `git rev-parse HEAD`、`git log --oneline e078a09..66e2962`、`git show --stat c598b74`、`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | **NOT VERIFIED**（見 §5 NV-1：worktree `.git` 指向沙箱外主 repo，`fatal: not a git repository`） |
| AppTest 執行（`tests/test_ing_integration.py`）、AC(3) 突變實跑、AC(4) 完整套件 | 依派工指示不執行 | **NOT RUN**（見 §5 NV-2） |

## 3. 逐項核對結果

### 3.1 CL-ING-11 範圍與 AC(1)～AC(4) 逐行核對（`tests/test_ing_integration.py`）

| 契約項目 | 核對結果 | 證據（檔案與行號） |
| --- | --- | --- |
| 範圍：單一測試函式，依序實作 §9 SING-AC2 的 (a)～(f)，不增減步驟；只寫測試，不改產品程式 | **PASS**（git diff 範圍見 NV-1） | `tests/test_ing_integration.py:243-378`（僅 1 個測試函式 `test_sing_ac2_the_upload_sequence_through_the_page`，`pytest --collect-only` 確認為 1 項）；步驟依序為 (a) L246-258、(b) L260-277、(c) L279-294、(d) L296-312、(e) L314-358、(f) L360-378，無增減。匯入 `tests/app_support.py`、`tests/history_synthetic.py` 未修改；額外輔助（`CountingBackend`、`expected_summary`、`assert_summary_shown`、`upload_and_press`、`plan_calls`、`update_results`）均寫於本檔內（L99-238）。 |
| AC(1) AppTest 執行 `page.render`、後端 `StoreBackend`、保存區在 `tmp_path`；(a)～(d) 與 (f) 同保存區同 session 不重建；(e) `seed_store` 另建保存區與第二個 AppTest | **PASS**（實跑見 NV-2） | 主序列使用 `stub_test()`（`tests/app_support.py:91-95,104-107` 執行 `page.render(STUB['backend'], demo=STUB.get('demo'))`）、後端 `CountingBackend(StoreBackend)`（L99-108,250）、保存區 `tmp_path / "synthetic-store"`（L247-249）。同一個 `at`、`folder`、`store`、`backend` 自 (a) 沿用至 (b)(c)(d)(f)，中間無重建；(e) 結束後並於 L358 明確斷言 `STUB["backend"] is backend and trip_map(state_of(folder)) == trip_map(state_d)`。(e) 於 `tmp_path / "synthetic-e"` 下建立合成 GPX 資料夾、合成行程對照表（`E_TRIPS`：T001／T003 `pace`、T002 `holdout`）、`moto-reserved-hashes/1`（含 T002 合成雜湊），以 `seed_store(...)` 建 `synthetic-e-store`（L315-329），並以獨立 `E_SCRIPT` 與 `AppTest.from_string` 建立第二個 session `at_e`（L65-70,334-338）。 |
| AC(2)(a) 空的保存區 → `TX_U6_NO_GPX` | **PASS**（實跑見 NV-2） | L255-258：核對 `state_of(folder).pace_version is None` 與 `trips == ()`、Profile expander 預設展開（`expanded is True`）、`inside_profile(at, "Info")[:1] == [T.TX_U6_NO_GPX]`、無 metric（`len(at.metric) == 0`）。 |
| AC(2)(b) 3 個可讀取互不重複合成檔 → `user-01`；畫面摘要與類別表等於直接計算值（不得取自 `store.current()`） | **PASS**（實跑見 NV-2；直接計算已由獨立腳本驗證） | L74,261-277：3 檔 `FILES_B` 互不重複（L261）、上傳檔名 `synthetic-b-0..2.gpx`（L262）；spy 核對 `verdicts == ("accepted",) * 3`、`added == 3`、`skipped == 0`（L265）；核對 `TX-ING-RESULT`（L266-268）；`store.json` 版本 `user-01`（L269-270）與摘要版本 `BE.read_profile(store).pace_version == "user-01"`（L271）；`pace/` 僅 `user-01.json`（L272）。`expected_summary`（L187-205）直接依 `content_sha256` 排序給 `T001`～`T003`、呼叫 `read_gpx`、`build_rows(..., params=IngestParams())`、`to_public`、`build_pace_table(..., min_segments=30)` 與 `BE.profile_summary_from`，完全不呼叫 `store.current()`。`assert_summary_shown`（L169-184,277）比對三個 metric 與類別表全四欄（類別、路段數、來自幾趟、資料夠不夠）。 |
| AC(2)(c) 同位元組不同 `synthetic-` 檔名 → `TX-ING-RESULT` 新增 0、清單 `trip_id` 與雜湊對應不變、版本仍是 `user-01`、`pace/` 無新檔 | **PASS**（實跑見 NV-2） | L280-294：改以 `synthetic-renamed-0..2.gpx` 重傳 `FILES_B`（L281）；核對 `verdicts == ("content",) * 3`、`(added, skipped, skipped_reserved, pace_version) == (0, 3, 0, None)`（L284-285）；`TX-ING-RESULT`「處理結果：新增 0 個；略過 3 個內容重複的。個人配速表沒有變更。」出現於頁面 Info（L286-288）；`trip_map(state_c) == trip_map(state_b)`（含 `trip_id`、`trip_role`、`content_sha256`、`track_sha256`、`origin`，L119-120,290）；`pace_version == "user-01"`（L291）；`names_in(folder / "pace") == {"user-01.json"}`（L292）且保存區快照不變（L293）。 |
| AC(2)(d) 1 個新合成檔 → `user-02`、新代號是既有最大號加 1、既有代號不變 | **PASS**（實跑見 NV-2） | L297-312：確認 `FILE_D` 雜湊不在 `hashes_b`、上傳 `synthetic-d-0.gpx`（L297-298）；核對 `verdicts == ("accepted",)`、`pace_version == "user-02"`（L301,306）；`new_id` 計算為 `state_c` 最大號加 1（`T004`，L307-308）；`trip_map(state_d)[:-1] == trip_map(state_c)`（既有代號與欄位不變，L309）；新增項為 `(new_id, "pace", sha256(FILE_D))`（L310）；`pace/` 含 `user-01.json` 與 `user-02.json`（L311）。 |
| AC(2)(e) 上傳與保留項目同位元組之檔 → 判定 `reserved`、`TX-ING-RESULT` 略過 1、版本不變、代號不在表頭 `trip_ids`、摘要趟數不含它 | **PASS**（實跑見 NV-2） | L340-356：上傳 `E_HOLDOUT` 為 `synthetic-e-0.gpx`（L341）；spy 核對 `verdicts == ("reserved",)` 與 `(0, 1, 1, None)`（L344-345）；`TX-ING-RESULT`「處理結果：新增 0 個；略過 1 個內容重複的。個人配速表沒有變更。」出現於 `at_e` Info（L346-348）；版本仍是 `user-01`、`pace/` 僅 `user-01.json`、保存區快照不變（L349-351）；`load_pace_table` 讀取 `pace/user-01.json` 確認 `E_HOLDOUT_ID not in header_e["trip_ids"]` 且等於 `["T001", "T003"]`（L352-354）；畫面 metric 趟數與 `BE.read_profile(e_store).summary.n_trips` 均為 `2`（L355-356）。 |
| AC(2)(f) 測試後端完成一次規劃後上傳 1 新檔 → 過期提示含 `TX-ING-STALE-PROFILE`、舊結果仍顯示、`start_plan`／`continue_plan`／`new_context` 次數不變 | **PASS**（實跑見 NV-2） | L361-378：點擊 `K_DEMO_LOAD` 與 `"mtc-button-plan"`（`app/mtc_app/form.py:46`）完成規劃，確認 `OUTCOME` 為 `RUN.PlanOutcome`、`RESULT_PACE == "user-02"`、上傳前無過期提示、記錄 `counts = (start_plan, continue_plan, backend.contexts)`（`start_plan == 1`）與 `tabs_before`（L361-370）。上傳 `FILE_F` 為 `synthetic-f-0.gpx` 後確認 `user-03` 建立（L371-374）；三項計數等於 `counts`（L375）；`stale_warnings(at) == [T.TX_APP_STALE.format(reason=T.TX_ING_STALE_PROFILE)]`（L376）；`OUTCOME is result` 且 `at.tabs[0]` 內容等於 `tabs_before`（L377-378）。 |
| AC(3) 三項突變皆須使新測試失敗（不判定 `content`、不判定 `reserved`、存結果不存 `pace_version`） | **結構核對成立**（實跑見 NV-2） | 逐碼對應：(1) `ledger.py:305` 移除 `content` 判定時，(c) 落入 `track` 判定，觸發 L284 `result_c.verdicts == ("content",) * 3` 失敗；(2) `ledger.py:303` 移除 `reserved` 分支（或 L290-291 排除非 `pace` 項目）時，(e) 回傳 `("content",)` 且 `skipped_reserved == 0`（或寫入時因雜湊重複失敗），觸發 L344-345（或 L342）失敗；(3) `session.py:99` 不存 `pace_version`（改存 `None`）時，(f) 規劃後即觸發 L366 `RESULT_PACE == "user-02"` 與 L367 `stale_warnings(at) == []` 失敗。 |
| AC(4) 完整 pytest 通過 | **NOT RUN**（見 NV-2） | 派工指示不跑完整套件，由派工者於全新 worktree 提供完整執行證據。 |

### 3.2 高風險類別測試面核對（H-2、H-3；`decision-20261117-high-risk-categories.md` §3～§5）

- **H-2（私有騎乘資料與位置，測試面）**：所有 GPX 位元組皆於測試執行時由 `tests/history_synthetic.py` 在記憶體生成（座標 `[9°, 11°] N, [19°, 21°] E`、時間 `2030` 年，已由獨立腳本驗證）；所有檔名與上傳名皆以 `synthetic-` 開頭；所有保存區、GPX 資料夾、manifest、reserved-hashes 均位於 `tmp_path`；`guard` fixture（`autouse=True`，L88-94）啟用 `apptest_socketpair`（含 `no_network_no_llm` 與 `anthropic.Anthropic` 計數守衛）。追蹤中檔案計數（`git ls-files`）因沙箱限制記於 NV-1。
- **H-3（實驗與宣稱的誠信，測試面）**：保留項目（`T002`）與其雜湊完全由合成位元組 `E_HOLDOUT` 計算；(e) 核對保留項目被判為 `reserved` 且不進入配速表表頭與摘要；本測試不新增介面文字或宣稱；凍結 prompt 測試 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過（CL-ING-6）。

## 4. Findings

**Blocking findings：0。**

**Non-blocking findings：1。**

| ID | Severity / Blocking | 證據 | 說明與修正要求 | Disposition & Owner |
| --- | --- | --- | --- | --- |
| R1-89-01 | Low / non-blocking | `tests/test_ing_integration.py:72-74`；獨立腳本 `verify_ing4.py` 輸出：`CATS: (CategoryCoverage(category='C1', n_segments=0, n_trips=0, sufficient=False), CategoryCoverage(category='C2', n_segments=0, n_trips=0, sufficient=False), CategoryCoverage(category='C3', n_segments=18, n_trips=3, sufficient=False))` | 第 72–73 行註解宣稱 `FILES_B` 的不同長度與轉向率使三檔「fall into more than one category」，但因三檔中有兩檔（`curved_gpx(1, 9000.0)` 與 `curved_gpx(3, 12000.0)`）的 `turn_deg_per_km` 均為預設 `0.0`，使 `build_pace_table` 的三分位切點皆為 `0`，實際全部 18 段均歸類於 `C3`（僅 1 個類別）。CL-ING-11 AC(2)(b) 未要求三檔落入多於一個類別，故不違反契約，僅為註解與實際分類結果不符。修正要求：更正該註解（或調整其中一檔之 `turn_deg_per_km` 使確實跨多類別）。 | Disposition：accept-as-is（於日後已授權的測試維護時修正，不延長本 cycle）。Owner：Executor。 |

## 5. NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- | --- |
| NV-1 | Git 歷史範圍與私有資料閘門（確認 `c598b74` 只新增 `tests/test_ing_integration.py`、未修改任何產品程式／既有測試／FM-6／凍結目錄；確認 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0） | **NOT VERIFIED** | 本 worktree 之 `.git` 指向沙箱外主 repo，沙箱內所有 `git` 指令皆回報 `fatal: not a git repository`。 | Dispatcher（於具 git 存取權限的環境補核對 `git show --stat c598b74`、`git diff e078a09..66e2962` 與 `git ls-files` 計數） |
| NV-2 | `tests/test_ing_integration.py` 之 AppTest 實際執行、AC(3) 三項突變實跑、AC(4) 完整 pytest 套件 | **NOT RUN** | 依派工指示：(1) agy Windows 沙箱阻擋 loopback TCP socket，Streamlit `AppTest` 無法啟動；(2) 本沙箱不執行完整套件。本 Reviewer 已執行 `tests/test_history_ledger.py`（`100 passed`）、`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes`（`1 passed`）、`pytest --collect-only` 與非 AppTest 保存區邏輯驗證，並逐行核對 AC(1)～(3) 斷言。 | Dispatcher（以全新 worktree 執行完整 pytest 套件並檢視 Executor 突變紀錄作為執行證據） |
| NV-3 | 本次派工與 Executor 之正式 binding 證據（Bindings §3.3 (3)、§3.6） | **NOT VERIFIED** | 依派工說明由派工者於本會話結束後檢核並記入 run record（事件 353）。 | Dispatcher |
| NV-4 | 真實私有 GPX 資料之上傳、去重複與保留行程行為 | **NOT VERIFIED** | 本 worktree 不含 `data/` 與 `.env`，且 ING-4 僅使用合成資料（RB-7）。 | Acceptor（另屬 W-ING-SEED／W-LIVE-2 範圍，非 ING-4 條件） |

Verdict: PASS
