# Spec Integration Audit Record — SPEC-ING v1（Cycle 1, R1）

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，`873e37a`）→ **SPEC-ING v1**（`docs/governance/records/decisions/derivation-spec-ing.md` §3–§19，含 CL-ING-1～11）→ GitHub Issues #79（ING-1）、#80（ING-2）、#81（ING-3）、#89（ING-4） |
| 受審 Subject | detached HEAD `ad8c104b41c882c679993d0916e28d2a8e097d74`（專用 worktree）；BASE `b0e064c`（SPEC-ING v1 derivation commit，SING-AC3 基線）。各 Ticket 最終 audit subject（run record §8.1）：#79 `50c62a2`、#80 `84044d1`、#81 `340ea0e`＋`434ac3c`、#89 `c598b74` |
| Audit 種類 | **Spec Integration Audit of SPEC-ING v1, R1（full independent audit）, cycle 1**（治理 §4.7；獨立 audit instance，**不是**任何 Ticket audit，亦非任何 Ticket 的 R3） |
| 角色 | `primary_reviewer`（agy，Minimal Operational Governance v2.2，Bindings m8／m9 O-7） |
| Run Record 引用 | `docs/governance/records/run/run-20261127-oc1-run7.md`（事件 355 為本次派工；事件 30 為 Bindings m8 生效；事件 326～354 與 §8.1 為四張 Ticket 的執行、R1、派工者完整套件與結案紀錄） |
| 審查日期 | 2026-12-03 |

---

## 1. Assurance（Independence 與 Model Diversity）

### (a) Context Independence 四項 Properties（治理 §2.3）

1. **Independent context**：本審查以全新 agy conversation 搭配 `--new-project` 啟動，未繼承 Executor、Design Authority 或前次審查之對話脈絡；僅以 dispatch pack 作為檔案入口，自行讀取契約、原始碼、測試與紀錄以獨立形成判斷。
2. **Verifiable binding**：依 Project Bindings m8（run record 事件 30）與 m9 O-7，agy 為 preferred `primary_reviewer`。本次派工（run record 事件 355）與各 Ticket Executor 之正式 binding 證據，依 Bindings §3.3 (3) 與 §3.6 由派工者於本對話結束後核對並記入 run record；本 Reviewer 記為 **NOT VERIFIED（pending dispatcher）**。
3. **Autonomous access**：本 Reviewer 僅在專用 git worktree 內自行讀取追蹤中的檔案、執行非 AppTest 的目標 pytest，並於自身 agy scratch 目錄下的暫存複本執行整合介面驗證與突變測試。未讀取或搜尋 worktree 以外之任何 repo 路徑，未接觸 `data/`、`.env`、任何憑證或網路服務，未執行 `experiments/` 下任何腳本。
4. **Self-written record**：本檔 `docs/governance/records/audit/spec-SPEC-ING-c1-r1.md` 由本 Reviewer 親自寫入，為本 worktree 內唯一新增的檔案；未修改、未 stage 亦未 commit 任何其他檔案。

### (b) Model Diversity

- **Executors（#79、#80、#81、#89）**：依 run record 事件 326、328、330、334、337、342、347、350、353 記載，均以 `gov-executor`（`claude-opus-5-5`／`high`）派工（正式 binding 證據由派工者記於 run record）。
- **Primary Independent Reviewer（本 SIA）**：agy，**Gemini 4 Neon (Medium)**（session 層級 binding 證據待派工者於 run record 事件 355 核對記錄）。
- **判定**：因本次派工之正式 binding 證據尚未由本 Reviewer 驗證（待派工者核對），依規定記為 **no model diversity claim**。

---

## 2. 審查範圍與執行之檢查

### 2.1 讀過的契約、紀錄、原始碼與測試

- 治理與契約：`.claude/agents/gov-primary-reviewer.md`、`docs/governance/project-bindings.md`、`Minimal_Operational_Governance_v2.2_Candidate.md`（§3.4–§5.4，含 §4.7）、`docs/governance/records/outcome-contract.md`、`docs/governance/records/decisions/derivation-spec-ing.md`（全文 §1–§19）、`decision-20261203-issue79-qda.md`、`decision-20261203-issue80-qda.md`、`decision-20261203-issue81-qda.md`（含 §10 C-7）、`decision-20261203-spec-ing-sing-ac2.md`、`decision-20261117-high-risk-categories.md`（§3–§5）、`derivation-spec-conf.md`（§17 CL-CONF-4，context only）。
- Run record 與 Ticket 紀錄：`docs/governance/records/run/run-20261127-oc1-run7.md`（§4、§6 事件 322–355、§8.1）、`docs/governance/records/audit/issue-{79,80,81,89}-c1-r1.md`（標題、assurance 與 verdict）。
- 產品程式碼：`src/moto_copilot/history/__init__.py`、`reading.py`、`ledger.py`、`store.py`、`__main__.py`；`app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`；`app/mtc_demo/backend.py`。
- 測試程式碼：`tests/history_synthetic.py`、`tests/test_ing_integration.py`、`tests/test_app_backend.py`（CL-ING-7 區段）、`tests/test_app_results.py`（CL-ING-7 區段）、`tests/test_product_components.py`（CL-CONF-4 常設比對測試）。

### 2.2 自行執行的指令與結果

所有 pytest 均於前景執行，並依工具規範加上 `-p no:cacheprovider --basetemp=<agy scratch 子目錄>`。未執行 AppTest 類測試（`tests/test_app_*.py`、`tests/test_ing_integration.py`）與完整 pytest 套件（理由見第 5 節）。

| # | 指令 / 檢查 | 結果 |
| --- | --- | --- |
| C1 | `git rev-parse HEAD; git status --short; git diff --name-status b0e064c..HEAD; git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 失敗（exit 1：`fatal: not a git repository: .../worktrees/agsiaing`；worktree `.git` 指向沙箱外）→ 相關 git 項目記為 **NOT VERIFIED（pending dispatcher）** |
| C2 | `python -m pytest -q -p no:cacheprovider --basetemp=... tests/test_history_reading.py` | **PASS**：`53 passed in 0.90s` |
| C3 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_history_reading.py` | **PASS**：`53 passed in 0.85s`（0 xfail / 0 skip） |
| C4 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_history_ledger.py` | **PASS**：`100 passed in 1.04s`（0 xfail / 0 skip） |
| C5 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_history_store.py` | **PASS**：`59 passed in 4.20s`（0 xfail / 0 skip） |
| C6 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_history_seed.py` | **PASS**：`44 passed in 2.97s`（0 xfail / 0 skip） |
| C7 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_e2_runner.py -k test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` | **PASS**：`1 passed, 177 deselected in 2.57s` |
| C8 | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=... tests/test_product_components.py -k "test_ac5_the_summary_equals_profile_summary_from or test_ac5_the_rules_are_those_of_profile_summary_from"` | **PASS**：`2 passed, 88 deselected in 0.74s`（CL-CONF-4 常設比對測試） |
| C9 | 靜態掃描（`Select-String`）：(i) `src/moto_copilot/history/*.py` 與 ING-3 修改之 `app/` 檔是否含 `logging`/`urllib`/`requests`/`httpx`/`http.client`/`socket`/`anthropic`/`environ`；(ii) SPEC-ING 測試檔是否含 `xfail`/`skipif`/`pytest.skip`；(iii) `app/mtc_app/texts.py` 是否含禁止宣稱（`只在你的電腦`、`不會離開`、`不寫入磁碟`、`只留在記憶體`、`P90`、`百分位`、`Google Maps`、`官方警特報`）；(iv) SPEC-ING 測試檔是否含 `data/private`、`data/bmw`、`data/raw`、`.env` | **PASS**：四項掃描均 0 筆命中 |
| C10 | 獨立跨 Ticket 整合驗證與突變測試（於 agy scratch 暫存複本執行 `run_sia_mutations.py`，非 AppTest）：(i) **CONTROL**（`ProfileStore.create` → `backend.read_profile` → `backend.update_profile` 3 檔 → 重複上傳 → `seed_store` 大寫保留雜湊 CL-ING-3 轉小寫並略過保留檔 → `no_timed_segment` 拒絕映射 → 孤立 `user-99.json` 觸發 `inconsistent`）；(ii) **M-SIA-1** 移除 `ledger.py:303` `RESERVED_ROLES` 判定（以 `sys.path` 覆寫執行 `test_history_ledger.py -k reserved`）；(iii) **M-SIA-2** 移除 `store.py:600` `.lower()`（CL-ING-3）；(iv) **M-SIA-3** 移除 `store.py:349` `latest.name != f"{version}.json"`；(v) **M-SIA-4** 移除 `backend.py:314-315` `except UpdateRefused` | **CONTROL**：`SEAM_OK`（exit 0）；**M-SIA-1**：KILLED（5 failed）；**M-SIA-2**：KILLED（exit 1）；**M-SIA-4**：KILLED（exit 1）；**M-SIA-3**：縱深防禦（`pace.load_pace_table` 與 `store.py:356` 仍攔截不一致版本，exit 0） |

---

## 3. 治理 §4.7 五個審查範圍之逐項結論

### 範圍 1：跨 Ticket Invariants（Cross-Ticket Seams & High-Risk Classes）— **PASS**

1. **ING-1 → ING-2 接縫（`reading.py`、`ledger.py` → `store.py`、`__main__.py`）**：
   - `ProfileStore.update`（`src/moto_copilot/history/store.py:427-449`）依序呼叫 `read_upload` 與 `plan_merge`，將 `MergeRefused` 轉譯為 `UpdateRefused("trip_id_exhausted") from None`（L438-441）；無新增時不寫檔且 `pace_version=None`（L444-445）；有新增時以 `plan.trip_ids` 對應原始位元組，經 `_prepare`（重算既有與新增全部 `pace` 行程之公開列、核對既有 GPX SHA-256、驗證資料契約與 `build_pace_table`）後依 DD-ING-7 順序寫入（`gpx/` → `rows/` → `pace/` → `store.json` 原子取代）。
   - `seed_store`（`store.py:606-673`）在開啟任何檔之前完成 `load_manifest`、`role_status == "confirmed"`、`_load_reserved_hashes`（L600 依 CL-ING-3 轉小寫）與 `select_pace_trips`/`check_pace_entries`；將組裝的項目交由 ING-1 `seed_state` 驗證（L664），`duplicate_hash` 轉為 `SeedRefused("pace_duplicate")`（L666）。
   - `ProfileStore.tracks`（`store.py:407-424`）先檢查鎖與 `_current_of` 一致性，只允許目前配速表表頭的 `trip_ids`，並以 ING-1 `trimmed_track` 回傳未抽稀的清理裁切軌跡。
2. **ING-2 → ING-3 接縫（`store.py` → `app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`）**：
   - `backend.py:228-233` 定義 `PROFILE_PROBLEMS = ("busy", "inconsistent", "internal")` 與 `UPDATE_REFUSALS = ("busy", "inconsistent") + REFUSALS`（完整對應 `StoreBusy`、`StoreInconsistent`、`UpdateRefused` 三個原因 `no_timed_segment`、`trip_id_exhausted`、`invalid_rows`）。
   - `page.py:149-155` `_REFUSAL_TEXTS` 與 `UPDATE_REFUSALS` 一對一對應（含 CL-ING-8 `TX_ING_INVALID_ROWS`），全部以 `st.warning` 呈現、`st.status` 標為 `TX_ING_STATUS_UNCHANGED`、不清除舊規劃結果；非預期例外由 `page.py:201-211`（`_read`）、`232-240`（`_update`）、`294-305`（`_checked`）各自捕捉，呼叫 `S.clear_result()` 且僅顯示 `TX_APP_INTERNAL`（TI-APP-ERR-2）。
   - `backend.py:318` 依 `REASONS` 固定順序整理 `unreadable`，`texts.py:237-242` `TX_ING_REASONS` 與 `REASONS` 一對一對應。
3. **`pace_version` 跨層流動與過期／取消追問邏輯**：
   - `page.py:260-291` `render_profile` 回傳目前顯示摘要之 `pace_version`（無表為 `None`、讀不到為 `S.PACE_UNKNOWN`）。
   - `page.py:356` 先執行 `S.cancel_if_changed`（SS-7），再於 L362 渲染 Profile 區，接著 L367 `_checked(progress, S.cancel_if_profile_changed, pace_version, notes)`；表單與 Profile 同時變動時僅顯示 `TX_APP_CLARIFY_CANCELLED`，僅 Profile 變動或不可讀時顯示 `TX_ING_CLARIFY_CANCELLED`（`session.py:178-180,244-255`，CL-ING-9）。
   - `session.py:50,52,94-99,129-156,213-232` 將 `RESULT_PACE` 納入 `RESULT_KEYS`，規劃與追問回覆皆正確保存與傳遞 `pace_version`。
   - `session.py:257-275` `stale_reason` 於 `PACE_UNKNOWN` 時給 `TX_ING_STALE_UNREADABLE`（CL-ING-10），於版本可讀但不同時給 `TX_ING_STALE_PROFILE`，且均置於表單欄位變更理由之前。
4. **BE-4 與 CONF-1 `pace_summary_from` 等價性（CL-CONF-4，context only）**：
   - 核對 `tests/test_product_components.py:417-501` 存在常設逐案比對測試，且於 C8 執行通過（`2 passed`），`app/mtc_app/backend.py:profile_summary_from` 未與 `product` 偏離。
5. **匯入邊界（DD-ING-1、CL-ING-7）與高風險類別（H-2、H-3、H-4）**：
   - `history/__init__.py` 為空 `__all__ = []`、不匯入子模組；`app/` 中僅 `app/mtc_app/backend.py` 匯入 `moto_copilot.history`（排除 `__main__`），並由 `tests/test_app_backend.py:1075-1078,1115-1117` 強制檢查。
   - **H-2（上傳 GPX 與衍生資料）**：保存區無預設路徑；`history/` 不寫 log、不連網、不存檔名；`page.py:282-284` 更新後移除舊 upload widget key 並遞增計數；錯誤與 `repr` 不含值、路徑、座標或雜湊。
   - **H-3（保留行程與用語）**：非 `pace` 項目絕不開檔／stat／雜湊；保留雜湊在 `plan_merge` 與 `seed_store` 不分大小寫比對且 `seed` 轉小寫寫出；`TX_U7` 維持原文且無違規宣稱。
   - **H-4（fail closed）**：`StoreBusy`、`StoreInconsistent`、`UpdateRefused`、`PACE_UNKNOWN` 均 fail closed，絕不回傳混合狀態或省略過期提示。

### 範圍 2：Spec-level AC Coverage（SING-AC1～AC6、分配之 AB 部分與已知不涵蓋清單）

#### (A) SING-AC1～AC6 逐項判定

| 編號 | 狀態 | 證據 |
| --- | --- | --- |
| **SING-AC1** | **COVERED（PASS）** | 依 CL-ING-11 為 ING-1～ING-4 依 orch-default §7 結案。Run record §8.1（L988-1000、1016-1028、1044-1056、1072-1084）確認四張 Ticket 皆滿足 P1–P8：#79（`50c62a2`，R1 PASS `1074393`）、#80（`84044d1`，R1 PASS `916f795`）、#81（`340ea0e`＋`434ac3c`，R1 PASS `eec7cdd`）、#89（`c598b74`，R1 PASS `cf6b5fd`）。 |
| **SING-AC2** | **COVERED（程式核對 PASS；AppTest 實跑 NOT RUN，由派工者完整套件佐證）** | 逐行核對 `tests/test_ing_integration.py:243-378`（ING-4）與 §9 (a)–(f) 及 CL-ING-11：(a) L247-258 空保存區 → `TX_U6_NO_GPX`；(b) L261-277 3 個合成檔 → `user-01`，`expected_summary`（L187-205）直接以 `read_gpx`＋`build_rows`＋`to_public`＋`build_pace_table(..., min_segments=30)`＋`profile_summary_from` 計算期望值（未取自 `store.current()`）並比對三指標與類別表；(c) L280-294 改名重傳同位元組 → 新增 0、`verdicts=("content",)*3`、清單與檔案快照不變、版本仍 `user-01`；(d) L297-312 1 個新檔 → `user-02`、`T004` 接續且既有代號不變；(e) L315-358 `seed_store` 含合成保留項目 `T002`（有雜湊），另起 AppTest 上傳同位元組 → `verdicts=("reserved",)`、略過 1、`T002` 不在表頭與摘要中；(f) L361-378 同一 session 規劃後再上傳 1 新檔 → `user-03`、過期提示含 `TX_ING_STALE_PROFILE`、舊結果保留、`start_plan`/`continue_plan`/`new_context` 計數不變。本沙箱不執行 AppTest（loopback 被擋），執行證據見 run record 事件 354（`16952 passed`）。 |
| **SING-AC3** | **NOT VERIFIED（pending dispatcher）** | 本沙箱 git 失敗（C1），無法自行執行 `git diff --name-status b0e064c..ad8c104b41c882c679993d0916e28d2a8e097d74`。已自行驗證 `test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 通過（C7，`1 passed`）；run record 事件 331、340、348、353 亦已逐票確認不碰 FM-6 與凍結檔。整體區間 `b0e064c..ad8c104b41c882c679993d0916e28d2a8e097d74` 之 `git diff --name-status`（不含評斷 SPEC-KB／SPEC-CONF／records 檔案）須由派工者補驗。 |
| **SING-AC4** | **PARTIALLY COVERED；git gate NOT VERIFIED（pending dispatcher）** | 已自行驗證：(1) `history/` 與修改之 `app/` 檔無 `logging`、網路、LLM 或環境變數匯入（C9）；(2) `tests/history_synthetic.py:18-19` 座標為合成值（10°N, 20°E）、時間為 2030 年，且 SPEC-ING 測試檔均使用 `tmp_path`、無私有路徑（C9）。(3) `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0 因沙箱 git 失敗記為 **NOT VERIFIED（pending dispatcher）**。 |
| **SING-AC5** | **COVERED（PASS）** | 原始碼核對確認：`history/reading.py` 與 `history/ledger.py` 不開檔；`history/store.py:634-662` `seed_store` 僅開啟 `select_pace_trips` 選出之 `pace` 項目，非 `pace` 項目絕不開啟、stat 或雜湊；`store.py:418-424` `tracks()` 拒絕非 `pace` 代號。`tests/test_history_seed.py`（C6，`44 passed`）與 `tests/test_history_store.py`（C5，`59 passed`）全數通過。 |
| **SING-AC6** | **COVERED（PASS）** | 逐字核對 `app/mtc_app/texts.py`：L42 `TX_U7` 與原文完全一致；L223-255 全部 `TX_ING_*` 常數與 DD-ING-13 及 §18 CL-ING-8～10 逐字相符；C9 掃描確認無 DD-ING-14 禁止用語。 |

#### (B) 分配到的 OC-1 Acceptance Boundary 部分（derivation §8）

- **AB-3**：SPEC-ING 負責之多檔上傳、合併去重複、保留代號接續、保留／排除行程略過、Profile 重建與保存、涵蓋度摘要與不足時 UNKNOWN 說明均已由 ING-1～ING-4 與 SING-AC1～AC6 覆蓋（合成資料）；最終 AB-3 判定屬 W-OC1-JUDGE。
- **AB-8**：Profile 區上傳元件、「更新 Profile」與更新後舊結果標示過期（CR-P1、CR-P2、CR-P6）已覆蓋；正式入口實際接上保存區屬 SPEC-CONF（CONF-1，TI-ING-CONF）。
- **AB-10**：NFR2（無預設路徑、不寫 log、不送第三方、不列檔名；git gate 待派工者補驗）與 NFR4（不可讀回報原因、無法建表不變更、不足類別 UNKNOWN）已覆蓋。
- **AB-1（間接）**：`ProfileStore.current()` 與 `tracks()` 提供配速表與裁切軌跡；實際端到端執行屬 W-LIVE-2。
- **AB-13**：派工者完整 pytest（事件 354 `16952 passed`）、本 SIA record 與後續 DA phase acceptance 對應此分配（git gate 待派工者補驗）。

#### (C) §9 已知不涵蓋清單（以下項目皆 **NOT COVERED / NOT VERIFIED**，本 SIA 絕不記為已涵蓋）

1. 以騎士真實 GPX 執行（屬 W-ING-SEED、W-LIVE-2；RB-7，required authority = acceptor）。
2. 正式入口的保存區位置設定與 `ProductBackend` 接線（屬 SPEC-CONF CONF-1，TI-ING-CONF）。
3. 真實 GPX 重新匯出時位元組或軌跡點是否穩定（NOT VERIFIED，需 RB-7）。
4. Streamlit 上傳元件大於 1 MiB 時暫存檔的實際生命週期（未重測）。
5. 多個瀏覽器 session 同時更新時，除 `store.lock` 外的行為。
6. 中途失敗留下之孤立檔清理（手動處理，依 CL-ING-5 由 SPEC-DOC v3 寫入 README 與 `DESIGN.md`）。

### 範圍 3：整合行為（Integrated Behaviour）— **PASS**

- 非 AppTest 層：`test_history_reading.py`（53）、`test_history_ledger.py`（100）、`test_history_store.py`（59）、`test_history_seed.py`（44）共 256 個測試全數通過（0 xfail / 0 skip）。
- 跨 Ticket 實測與突變（C10）：於 agy scratch 複本成功驗證 `ING-1 → ING-2 → ING-3 backend` 全鏈條（CONTROL `SEAM_OK`），且三項跨層突變（M-SIA-1、M-SIA-2、M-SIA-4）全數被殺死，M-SIA-3 確認具縱深防禦。
- AppTest 層整合行為：`tests/test_app_profile_upload.py` 與 `tests/test_ing_integration.py` 經程式碼逐行審查符合契約；實際執行在本沙箱記為 **NOT RUN**，由派工者於全新 worktree 執行之完整套件（run record 事件 349 `16676 passed`、事件 354 `16952 passed`）佐證。

### 範圍 4：最終 Subject 之 Verification / Audit Coverage（治理 §3.8）— **PASS**

- 四張 Ticket（#79、#80、#81、#89）均已通過各自之 R1（均 `Verdict: PASS`）、完成 P8 worklog 更新，並於 run record §8.1 滿足 P1–P8；最終整合套件於 `d86a494` 通過 `16952 passed`（事件 354）。
- 既有已追蹤項目 `TI-ING-STORE-DOCSTRING`、`TI-ING-DOC`（含 CL-ING-5 已知限制與 C-7）與 `R1-89-01`（`test_ing_integration.py:72-73` 註解）均已記錄且屬已知事項，不重複列為本 SIA 之 finding。
- SPEC-ING 測試檔經 C9 確認不含任何 `xfail` 或 `skip` 標記。

### 範圍 5：Traceability 與 Boundary 符合性（治理 §1.2）— **PASS**

- **Traceability 完整**：OC-1（AB-3、AB-8、AB-10、AB-1、AB-13）→ `derivation-spec-ing.md`（§3–§19，含 CL-ING-1～11 及四份 DA decision records）→ Issues #79/#80/#81/#89（run record §4 記錄建立與讀回 SHA-256 一致）→ 各 Ticket worklogs 與 R1 audit records → 最終整合 subject `ad8c104b41c882c679993d0916e28d2a8e097d74`。
- **Boundary 符合性**：全程位於 OC-1 boundary 內（FR2 Must）；未恢復 Scope Reduction、未新增 Must、未改寫 accepted 語義；所有測試僅使用合成資料且未觸及 RB-1～RB-7。
- **註記**：SPEC-ING 非 OC-1 最後一份未結 Spec（尚有 SPEC-KB、SPEC-CONF、SPEC-DOC v3），故治理 §4.7「同一 Outcome Contract 最後一份未結 Spec 須另核對全部 derived Specs 合計涵蓋整個 acceptance boundary」之條款於本次不觸發。

---

## 4. Findings

本 Spec Integration Audit 未發現任何 blocking 或 non-blocking finding（**0 blocking、0 non-blocking**）。

---

## 5. NOT VERIFIED / NOT RUN 項目

| 編號 | 項目 | 狀態 | 原因 | Required Authority |
| --- | --- | --- | --- | --- |
| NV-1 | `git diff --name-status b0e064c..ad8c104b41c882c679993d0916e28d2a8e097d74`（SING-AC3 凍結檔與全區間變更核對） | **NOT VERIFIED** | 專用 worktree `.git` 指向沙箱外目錄，本沙箱內 `git` 指令回報 `fatal: not a git repository`（C1）。（`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 已於 C7 實測通過。） | Dispatcher（Orchestrator） |
| NV-2 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數為 0（SING-AC4 私有資料 gate） | **NOT VERIFIED** | 同 NV-1，沙箱內 `git` 指令不可用（C1）。 | Dispatcher（Orchestrator） |
| NV-3 | `tests/test_app_*.py`、`tests/test_ing_integration.py`（AppTest）與完整 pytest 套件 | **NOT RUN** | agy 沙箱封鎖 loopback TCP（AppTest 無法啟動），且依派工規範本審查不執行完整套件。執行證據由派工者全新 worktree 完整套件提供（run record 事件 349 `16676 passed`、事件 354 `16952 passed`）。 | Dispatcher（已於事件 349、354 提供） |
| NV-4 | 本次派工（run record 事件 355）與各 Ticket Executor 之正式 binding 證據 | **NOT VERIFIED** | 依 Bindings §3.3 (3) 與 §3.6 由派工者於本對話結束後核對並記入 run record。 | Dispatcher（Orchestrator） |
| NV-5 | §9 已知不涵蓋清單中之真實 GPX 相關項目（W-ING-SEED、W-LIVE-2、真實檔重新匯出穩定性） | **NOT VERIFIED** | 涉及私有騎乘資料（RB-7），不在 SPEC-ING 測試與本 SIA 範圍內。 | Acceptor（RB-7） |

---

Verdict: PASS
