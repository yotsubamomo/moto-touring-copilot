# Decision record — SPEC-ING v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-spec-ing-phase-acceptance`（v1） |
| 日期 | 2026-12-03 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 356 之後；HEAD `4353884`，branch `oc1-run7-e2`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 針對 `873e37a` 接受）；SPEC-ING 分配到的部分：AB-3、AB-8、AB-10、AB-1（間接）、AB-13（`derivation-spec-ing.md` §8） |
| Spec | **SPEC-ING v1**＝`derivation-spec-ing.md` §1～§15（`b0e064c`）＋ §16～§19 的 CL-ING-1～CL-ING-11（只附加） |
| Tickets | #79（ING-1）、#80（ING-2）、#81（ING-3）、#89（ING-4）；四張都依 run record §8.1 結案 |
| 受審 subject | SIA 的整合 subject `ad8c104`；SING-AC3 的基線 `b0e064c` |
| **結論** | **接受（ACCEPT）SPEC-ING v1 的 phase acceptance，沒有附加條件**，範圍是 subject `ad8c104` 中 SPEC-ING 的程式與測試（第 2 節）。§9 的已知不涵蓋項目照舊記為 NOT COVERED（第 3 節）。本 record **不判定 AB-3**，AB-3 由 W-OC1-JUDGE 判定（§8）。不改變 accepted 語義；沒有 escalation；不是 release authorization |

## 1. 裁決的依據

### 1.1 SIA 已 closure（治理 §4.7）

`docs/governance/records/audit/spec-SPEC-ING-c1-r1.md` 是 SPEC-ING v1 的 Spec Integration Audit：

- 於 `e60e5ad` commit；SHA-256 `ebae7ae60a1c197be21f8f1fa84bdb5c8e5df160d28584748944f4fd33aaac7c`，由派工者提供。本 DA 沒有命令工具，**沒有重算這個雜湊**，見第 6 節的指示 1。
- agy `primary_reviewer`，fresh context，cycle 1 的 R1，**`Verdict: PASS`**，0 blocking、0 non-blocking。
- 它是獨立的 audit instance，不是任何 Ticket 的 R1 或 R3。

這份 record 涵蓋了 §4.7 的五個範圍：跨 Ticket 的 invariants、SING-AC 與 AB 部分的 coverage、整合行為、最終 subject 的 verification、traceability 與 boundary。它也確認 SPEC-ING 不是 OC-1 最後一份未結的 Spec，所以「全部 Specs 合起來涵蓋整個 boundary」的核對這次不觸發。本 DA 同意這個判斷：SPEC-KB、SPEC-CONF、SPEC-DOC v3 仍未結。

### 1.2 SIA 的 NOT VERIFIED 項目都已處理

| 項目 | 處理 | 依據 |
| --- | --- | --- |
| NV-1 SING-AC3 的 `git diff --name-status b0e064c..ad8c104` | 派工者補驗：D-39 的凍結檔（`experiments/`、`ingest/`、`pace/`、`contracts/`、兩個 `prompts.py`、`budget.py`、`transport.py`）變更 0；區間內修改的 `src/` 檔只有 SPEC-KB 的 KB-2（`planner/assemble.py`、`run.py`、`types.py`、`llm/steps.py`），不屬本判定 | run record 事件 356 |
| NV-2 私有資料 gate | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 是 0 | 事件 356 |
| NV-3 AppTest 與完整套件 | 派工者在全新 worktree、全新 venv 執行：`d58c435` → `16676 passed`（事件 349）；`d86a494` → `16952 passed`（事件 354）。`d86a494` 已含 ING-4 的測試 `c598b74` | 事件 349、354 |
| NV-4 binding 證據 | 派工者核對 agy 的 session 紀錄：單一 conversation、model 一致、沒有 web 工具、pack 的位元組一致 | 事件 356 |
| NV-5 真實 GPX | 照舊記為 NOT VERIFIED（RB-7），屬 §9 的已知不涵蓋 | 第 3 節 |

### 1.3 SING-AC1～AC6 在 subject 上成立

| 編號 | 判定 | 依據 |
| --- | --- | --- |
| SING-AC1（依 CL-ING-11：ING-1～ING-4 依 orch-default §7 結案） | 成立 | SIA 範圍 2；run record §8.1 的四個結案區塊；結案事件 332、342、349、354 |
| SING-AC2（AppTest 依序執行 (a)～(f)） | 成立 | ING-4 的 `tests/test_ing_integration.py`（`c598b74`）。SIA 逐行對照 (a)～(f) 與 CL-ING-11，並確認 (b) 的期望值直接以 `pace.build_pace_table` 計算、不取自 `store.current()`。ING-4 R1 PASS，Executor 的突變都被殺死。實際執行由派工者的完整套件證明（`16952 passed`） |
| SING-AC3 凍結 | 成立 | 凍結檔與凍結目錄的部分見 NV-1（事件 356）；`test_e2_9_ac3_both_prompt_files_are_the_frozen_bytes` 由 SIA C7 執行並通過。EF-6 鍵集合的部分：依各 Ticket 的 diff，SPEC-ING 新增的非測試程式檔只在 `src/moto_copilot/history/`，ING-3 只修改既有的 `app/` 檔，ING-4 只新增測試。所以 SPEC-ING 對 EF-6 程式鍵集合的影響只來自新套件，符合 §4 第 3 項的預期。在 HEAD 上重新列出鍵集合的差異並寫入文件，屬 TI-ING-E2-VERIFY（SPEC-DOC v3），不是本判定的未完成部分 |
| SING-AC4 隱私 | 成立 | 私有資料 gate 是 0（NV-2）；SIA C9 確認 `history/` 與修改的 `app/` 檔沒有 `logging`、網路、LLM 或環境變數的匯入，測試只用合成座標與 2030 年的時間，保存區只在 `tmp_path` |
| SING-AC5 保留行程 | 成立 | SIA 範圍 2 的程式核對（`seed_store` 只開啟 `pace` 項目）；`test_history_seed.py`、`test_history_store.py` 在 SIA 中執行並通過 |
| SING-AC6 用語 | 成立 | SIA 逐字核對 `texts.py`：U-7 原文不變；TX-ING-* 與 DD-ING-13、§18 CL-ING-8～10 相同；沒有 DD-ING-14 與 root `CLAUDE.md` 禁止的宣稱 |

### 1.4 Ticket 的結案與 non-blocking findings

| Ticket | 最終 audit subject | R1 | 處置 |
| --- | --- | --- | --- |
| #79 ING-1 | `50c62a2`（CL-ING-1、CL-ING-2 的修正） | PASS | — |
| #80 ING-2 | `84044d1` | PASS | C-1～C-5 依 `decision-20261203-issue80-qda.md`；CL-ING-4～6 |
| #81 ING-3 | `340ea0e`＋`434ac3c` | PASS（R1-81-01 Low：worklog 中常數名稱的筆誤） | C-1～C-7 依 `decision-20261203-issue81-qda.md`；CL-ING-7～10 |
| #89 ING-4 | `c598b74` | PASS（R1-89-01 Low：測試第 72～73 行的註解，accept-as-is） | — |

R1-81-01 與 R1-89-01 都只是紀錄或註解的文字，不影響行為或任何 SING-AC，**本 DA accept-as-is**。

### 1.5 未決的 design ambiguity

**沒有。** C-1～C-7（ING-2、ING-3）與 SING-AC2 的歸屬都已由本 DA 裁決。尚未關閉的 tracked items 都有 owner（第 4 節），而且沒有一項是 SING-AC 的未完成部分。

## 2. 接受的範圍

範圍是 subject `ad8c104` 中 SPEC-ING 的程式與測試：

- `src/moto_copilot/history/`（`__init__.py`、`reading.py`、`ledger.py`、`store.py`、`__main__.py`）；
- ING-3 在 `app/mtc_app/backend.py`、`page.py`、`session.py`、`texts.py`、`app/mtc_demo/backend.py` 中的變更；
- `tests/history_synthetic.py`、`tests/test_history_reading.py`、`test_history_ledger.py`、`test_history_store.py`、`test_history_seed.py`、`tests/test_app_profile_upload.py`、`tests/test_ing_integration.py`；
- CL-ING-7 授權的 `tests/test_app_backend.py`、`tests/test_app_results.py`、`tests/test_app_page.py` 的修改，以及 `tests/app_support.py` 的 `StoreBackend`。

**不包括**：

- 正式入口的保存位置與 `ProductBackend` 的接線（TI-ING-CONF，屬 SPEC-CONF）；
- 以真實資料建立的保存區（W-ING-SEED）；
- 文件的同步（TI-ING-DOC、TI-ING-E2-VERIFY，屬 SPEC-DOC v3）；
- `ad8c104` 之後其他 Spec 對上列檔案的修改。這些修改由修改它的 Spec 的 audit 承擔，不在本次接受的範圍內，也不因此重開本判定（見第 6 節的指示 2）。

## 3. NOT COVERED（照原樣帶到之後，不得記為已涵蓋）

照 §9 的已知不涵蓋清單與 SIA 第 2 節 (C)：

1. 以騎士真實的 GPX 執行（W-ING-SEED、W-LIVE-2；RB-7，required authority = acceptor）。
2. 正式入口的保存位置與 `ProductBackend` 的接線（CONF-1，TI-ING-CONF）。
3. 真實檔案重新匯出時，位元組或軌跡點是否穩定（NOT VERIFIED，需要 RB-7）。
4. Streamlit 暫存檔的實際生命週期（沒有實測）。
5. 多個瀏覽器 session 同時更新時，除了鎖以外的行為。
6. 中途失敗留下的孤立檔的清理（手動；依 CL-ING-5 由 SPEC-DOC v3 寫明）。

去重複規則、軌跡雜湊與 50 MB 上限是 MVP 的設定，沒有以真實資料驗證（DD-ING-14）。

## 4. 帶到之後的 tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| TI-ING-DOC | `DESIGN.md` §5、§9.1、§9.7、§10、§12 與 README：保存區、`seed` 指令、CL-ING-5 的已知限制與手動處理步驟（含 ING-3 C-7：Profile 讀取不到的期間，結果標為過期，追問無法回覆）、刪除資料的方式、去重複的範圍、50 MB 上限 | DA（SPEC-DOC v3） |
| TI-ING-E2-VERIFY | 在 HEAD 上寫明 EF-6 鍵集合因 `history/` 而不同；E2 的重現以凍結 commit 為準 | DA（SPEC-DOC v3） |
| TI-ING-STORE-DOCSTRING | `store.py` 模組說明中過寬的恢復句（CL-ING-4） | DA（SPEC-DOC v3，或 `history/` 下一次修改時） |
| TI-ING-CONF | 正式入口的保存位置與接線 | SPEC-CONF（CONF-1 已結案為 #82；其餘接線依 SPEC-CONF 的 phase acceptance） |
| W-ING-SEED | 由 E1 的行程對照表建立正式的保存區 | 等待 acceptor 回答 Q-ING-1、Q-ING-2（RB-7），之後是 Lightweight 並需要 independent audit（§7） |
| R1-81-01、R1-89-01 | Low，accept-as-is | — |

## 5. 與 OC-1 的關係

- **AB-3**：§8 寫明「SPEC-ING phase acceptance 之後，AB-3 的全部分配都有 evidence」。本 record 確認 SPEC-ING 的部分已經接受，但**不判定 AB-3**，判定屬 W-OC1-JUDGE。AB-3 只要求合成 GPX 的測試（§7），所以 W-ING-SEED 不是 AB-3 的條件。
- **AB-8、AB-10**：SPEC-ING 分配到的部分有 evidence（SIA 範圍 2 (B)）。正式入口實際能上傳，要等 SPEC-CONF。
- **AB-1**：間接。`current()`、`tracks()` 提供配速表與軌跡，實際的端到端執行屬 W-LIVE-2。
- **AB-13**：SPEC-ING 的 SIA closure 與本 phase acceptance 已完成。OC-1 的 AB-13 仍要等其他 Spec。

## 6. 給 Orchestrator 的指示

1. 以 `git show HEAD:docs/governance/records/audit/spec-SPEC-ING-c1-r1.md | sha256sum` 重算 SIA record 的雜湊，並在 run record 中記錄它等於 `ebae7ae6…aac7c`。若不相等，本 record 不生效，回報 DA。
2. 在 run record 中記錄 `git diff --stat ad8c104 HEAD -- src/moto_copilot/history app/mtc_app app/mtc_demo/backend.py tests/history_synthetic.py tests/test_history_reading.py tests/test_history_ledger.py tests/test_history_store.py tests/test_history_seed.py tests/test_app_profile_upload.py tests/test_ing_integration.py` 的結果。
   - 若為空，什麼都不用做。
   - 若有變更（例如 SPEC-CONF 的 CONF-4 修改 `app/mtc_app/`），寫明是哪一個 Spec、哪一張 Ticket 修改的，由該 Ticket 的 audit 承擔。若修改了 `src/moto_copilot/history/`，先送 SPEC-ING 的 DA，因為那不在任何其他 Spec 的範圍內。
3. 把本 record 與 SPEC-ING 的 phase acceptance 記入 run record。AB-3 交給 W-OC1-JUDGE。TI-ING-DOC、TI-ING-E2-VERIFY、TI-ING-STORE-DOCSTRING 列入 SPEC-DOC v3 的輸入。
4. W-ING-SEED 仍等 acceptor 回答 Q-ING-1、Q-ING-2（RB-7，D-19 不適用）。若 acceptor 還沒有被問過，依 Bindings 由 Orchestrator 提出。
5. Issues #79、#80、#81、#89 的關閉，以及 push、PR，都屬 RB-1，保留給使用者。

## 7. 是否改變 accepted 語義；escalation

不改變。本 record 只依已接受的契約（§9、CL-ING-1～11）與 SIA 的證據作判定。**Escalation：沒有**：E-DA/D1、D2 都不成立，證據足以判定，也沒有被 FA ruling 或 Reviewer finding 推翻的先前決定。Phase acceptance 不需要 acceptor。

沒有讀取、列出或搜尋 `data/` 或 `.env`；搜尋都指定 `docs/` 下的路徑；沒有執行測試或任何 git 指令；沒有修改其他檔；沒有 stage 或 commit。

Decision: SPEC-ING v1 phase acceptance — ACCEPT（沒有附加條件；引用 SIA closure `audit/spec-SPEC-ING-c1-r1.md`，`e60e5ad`，agy，`Verdict: PASS`，0 blocking、0 non-blocking；SHA-256 由派工者提供為 `ebae7ae6…aac7c`，交 Orchestrator 重算核對）。四張 Ticket（#79、#80、#81、#89）都已結案；SING-AC1～AC6 在 `ad8c104` 上成立；§9 的已知不涵蓋項目照舊記為 NOT COVERED；R1-81-01、R1-89-01 accept-as-is；TI-ING-DOC、TI-ING-E2-VERIFY、TI-ING-STORE-DOCSTRING 交 SPEC-DOC v3，TI-ING-CONF 交 SPEC-CONF，W-ING-SEED 等 RB-7；AB-3 由 W-OC1-JUDGE 判定；不改變 accepted 語義；沒有 escalation。
