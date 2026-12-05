# Decision record — SPEC-ING 的 SING-AC2 整合測試由誰承擔

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-spec-ing-sing-ac2`（2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的派工者（事件 350）：派 SPEC-ING 的 SIA 之前，請 DA 決定 SING-AC2 的歸屬 |
| Spec | SPEC-ING v1（`derivation-spec-ing.md`，`b0e064c`；§16～§18 CL-ING-1～10） |
| 現況（派工者的陳述，待 SIA 核對） | ING-1（#79）、ING-2（#80）、ING-3（#81）都已結案，ING-3 在 `4cf5a58` 結案；派工者在 `d58c435` 執行完整 pytest，`16676 passed` |
| **結論** | SING-AC2 **需要在 SIA 之前新寫一個測試**，既有的測試沒有涵蓋它。這是本 DA 的 derivation gap：§9 寫了 Spec 層級的整合條件，§6 卻沒有任何 Ticket 承擔它。以 CL-ING-11 新增 Formal Ticket **ING-4**，只新增 `tests/test_ing_integration.py`，依 orch-default §7 結案，含自己的 R1；SIA 不取代 ING-4 的 R1。SING-AC3 的 `<SPEC-ING 基線>` 是 `b0e064c`。不改變 accepted 語義；沒有 escalation |

## 1. 讀過的證據

- `derivation-spec-ing.md`：§6.3、§7、§8、§9、§10、§16～§18。
- `tests/test_app_profile_upload.py`：以 Grep 列出測試函式名稱，以及 `user-02`、`seed_store`、`reserved` 出現的位置。
- `tests/app_support.py`：以 Grep 列出函式與 `StoreBackend` 的方法。
- Bindings 第 4 節（lane 的判定、Lightweight 不產生 Spec／Tickets）與第 5 節（Lightweight audit）。
- 治理 v2.2 §4.7 的單 Ticket fast path 段落。

派工者說 `tests/` 中搜尋 `SING-AC` 是 0 筆，本 record 引用這項陳述，沒有重做。沒有執行測試。

## 2. 問題 1：既有測試是否已涵蓋 SING-AC2

**不涵蓋，需要新測試。** SING-AC2 明定以 AppTest 經 `page.render` 與測試後端，**依序**執行 (a)～(f)。它要證明的是各部分在同一個保存區、同一個 session 中串起來時的行為：

- 狀態一路累積：`user-01` → 不變 → `user-02`；
- 代號在多次上傳之間保持不變；
- 規劃結果在更新後標為過期。

ING-3 的 AC(3)～(6) 與 ING-2 的 AC(2)(3)(10) 各自在獨立的情境中驗證了零件。以下用「部分」表示零件有測試、但串接沒有：

| 步驟 | 既有的最接近測試 | 缺的部分 |
| --- | --- | --- |
| (a) | `test_app_profile_upload.py::test_ac4_a_store_without_a_table_is_open_and_shows_u6_no_gpx` | 部分：它是單獨一個情境，不是序列的起點 |
| (b) | `test_ac3_three_files_one_duplicate_one_unreadable` | 部分：那批是一個接受、一個重複、一個不可讀取，不是 3 個都被接受；期望值是 `profile_summary_from(store.current())`，不是「直接以 `pace.build_pace_table` 計算」 |
| (c) | 介面層沒有；ING-2 AC(3) 在 `history` 層 | 沒有經由 `page.render` 的改名重新上傳 |
| (d) | `test_ac6_a_plan_after_an_update_stores_the_new_version_and_is_current`（出現 `user-02`） | 部分：沒有接續在 (c) 之後，也沒有核對代號接續 |
| (e) | ING-2 AC(10) 在 `history` 層；`test_app_profile_upload.py` 中沒有 `seed_store` | 沒有經由介面的保留項目略過 |
| (f) | `test_ac6_an_update_after_a_plan_makes_the_result_stale_and_plans_nothing` | 部分：不在同一個累積的序列中 |

把這些分散的測試拼成 SING-AC2 的 evidence，等於把「依序」改寫成「各自」。這會降低 §9 的條件，而 DA 不得降低。所以在 SIA 之前需要一個新的測試。

## 3. 問題 2：歸屬、檔案與 audit

**歸屬：新增 Formal Ticket ING-4（CL-ING-11）。不採 Lightweight 的 W-ING-INT。** 理由：

1. Bindings 第 4 節規定 Lightweight 不產生 Spec／Tickets，它的 Outcome Contract 是 acceptor 在對話中的直接指示。SING-AC2 是 SPEC-ING 這份 Formal Spec 的驗收條件，屬於已接受的 OC-1。由本 DA 在 Spec 內 derive 一張 Ticket，不需要 acceptor 另作指示，也不會把 Formal 的工作拆成 Lightweight（Bindings 第 4 節，治理 §3.3）。
2. W-ING-SEED 列為 Lightweight 的理由在這裡不成立：它是使用私有資料的資料作業，需要 RB-7。本項是 Spec 範圍內的測試程式。

**檔案**：只新增 `tests/test_ing_integration.py`。可以匯入、但不修改 `tests/app_support.py`（`StoreBackend`）、`tests/history_synthetic.py` 與既有的輔助；缺少的輔助寫在新檔內。不修改任何產品程式或既有測試。若需要修改既有檔才能寫成，Executor 停止並回報 DA。

**Audit**：ING-4 依 orch-default §7 結案，與 ING-1～3 相同，含自己的 R1。理由：

- Formal Ticket 的 independent audit 不在 DA 能豁免的範圍內；
- SPEC-ING 有四張 Ticket，不適用單 Ticket fast path（治理 §4.7）；
- Ticket 的 R1 與 SIA 是不同的 audit instance，不得互相取代或事後重新標示。

ING-4 只寫測試，R1 的範圍小。SIA 再以這個測試作為 SING-AC2 的 evidence，核對它的整合涵蓋。

**AC 的要點**（全文在 CL-ING-11）：

- (a)～(d) 與 (f) 在同一個保存區、同一個 AppTest session 中依序執行；(e) 以 `seed_store` 另建保存區。
- (b) 的期望值由同樣的合成檔直接以 `pace.build_pace_table` 計算，不得取自 `store.current()`。這是 SING-AC2 原文「直接以 `pace.build_pace_table` 計算的數字」的要求。
- 三個突變（不判定 `content` 重複、不判定 `reserved`、不存 `pace_version`）都必須使新測試失敗，以證明這個序列測試確實抓得到它要證明的行為。
- 完整 pytest 通過。

以上沒有超出 §9 SING-AC2 的條件；只把「依序」與「直接計算」寫成可以核對的形式。

## 4. 問題 3：SING-AC3 的基線

`<SPEC-ING 基線>` 是 **`b0e064c`**，也就是 SPEC-ING v1 derive 的 commit。ING-2 worklog 第 8.5 節也以它為基線。之後的 `cdc79ba`、`916f795` 等 commit 只追加 derivation 的 CL 與紀錄，不改變凍結範圍的判準。

`<最終 subject>` 是 SIA 派工時的整合 subject，也就是 ING-4 結案之後的 commit，由派工者在 SIA 的 dispatch pack 寫明。

SING-AC3 的指令是 `git diff --name-status b0e064c..<最終 subject>`，其中不得出現 FM-6 與凍結目錄的路徑。

## 5. 對排程與後續工作的影響

- **順序**：ING-4 → R1 → SPEC-ING 的 SIA → phase acceptance → AB-3 可以判定（W-OC1-JUDGE）。
- **規模**：ING-4 只有一個測試檔，預期在一個 execution unit 內完成。
- **時程**：`derivation-oc1-remaining.md` 第 3.2 節的 12/8 目標可能延後約一個 R1 的時間，但仍在 D-39 的 12/12 功能截止之前。若晚於截止，依該檔第 4 節 R-5 如實判定。
- **Issue**：ING-4 的 Issue 由 Orchestrator 依 OC-1 §4.1、D-3 建立。內文含 §6.0 全文（CL-ING-6 的正確路徑）與 CL-ING-11。
- **SING-AC1** 改為 ING-1～ING-4 依 orch-default §7 結案。

## 6. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** CL-ING-11 為 §9 已寫的 Spec 層級條件指定承擔的 Ticket，不新增要求：(a)～(f) 原樣不變，沒有新增 Must，也沒有改變 AB 的分配。這是 derived contract 的補充（治理 §5.3 第 2 類），由 DA 在已接受的 Outcome Contract 內 derive Ticket。
- **Boundary**：在 OC-1 boundary 內；不碰產品程式、FM-6、E1 與 E2 的凍結檔或私有資料。
- **Escalation：沒有。**
  - E-DA/D1 不成立：Lightweight 與 Formal 兩種歸屬由 Bindings 第 4 節的明文裁決，證據足夠。
  - E-DA/D2 不成立：這是 SIA 之前的派工者提問，不是 FA ruling 或 Reviewer finding。缺口是本 DA 在 derivation 中自己造成的，在此補上。

沒有讀取、列出或搜尋 `data/` 或 `.env`；搜尋都指定 `docs/`、`tests/` 下的路徑；沒有執行測試；沒有修改程式或測試；沒有 stage 或 commit（本 DA 沒有命令工具，由派工者核對後提交）。

Decision: SING-AC2 沒有被既有測試涵蓋，SIA 之前需要新測試。缺口由 CL-ING-11 補上：新增 Formal Ticket ING-4，只新增 `tests/test_ing_integration.py`，以一個 AppTest 序列依序實作 (a)～(f)，(b) 的期望值直接以 `pace.build_pace_table` 計算，並以三個突變證明測試有效。ING-4 依 orch-default §7 結案，含自己的 R1；SIA 不取代它。SING-AC1 改為 ING-1～ING-4；SING-AC3 的 `<SPEC-ING 基線>` 是 `b0e064c`。不改變 accepted 語義；沒有 escalation。
