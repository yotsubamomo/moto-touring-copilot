# Decision record — #20 的 Q-DA-20-1（CL-E1-8：可計時路段的輸入 domain）與 Q-DA-20-2（E-DA/D2，不作裁決）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue20-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；有效 mapping 依 Bindings 第 3.1 節為預設 mapping；binding 由派工者依第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | Orchestrator，run `run-20261118-oc1-run3`，依 R1 record `docs/governance/records/audit/issue-20-c1-r1.md`（Codex，Verdict BLOCKING）第 5、7 節的 routing signals Q-DA-20-1、Q-DA-20-2（治理 §4.2） |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E1 v1（`derivation-spec-e1.md`）。Q-DA-20-1 的裁決是 clarification **CL-E1-8**（治理 §5.3 第 2 類），同日追加到 `derivation-spec-e1.md` 第 13 節；既有文字沒有改動。Q-DA-20-2 沒有裁決 |
| Subject 基準 | branch `oc1-run3-e1-rte`，HEAD `8e1910209bba63b61071d8a7892c6037e82f4f96`；#20 cycle 1 的受審 subject `36adce4`（實作 commit `9512c28`）；寫作前 `git status --short` 為空 |
| 依據的條文 | 治理 §1.2、§2.4、§2.5（capability escalation）、§3.4、§3.6、§4.2、§5.3；Bindings m3 第 2.4、2.6（RB-7）、3.1（F-DA\*）、3.2（E-DA：(D1)、(D2)）、7 節；Profile `default` v2.5 E-DA 列；`derivation-spec-e1.md` AP-3、AP-4、AP-7、AP-9、AP-12、AP-13、DD-E1-2、IS-4、第 6.0 節、第 6.4 節（E1-4，H-3）、第 6.5 節 RE-6／RE-7、第 6.7 節、第 13 節；CL-B1-12（`decision-20261118-issue10-pace-contract.md` 第 3.3 節）；`DESIGN.md` §5 契約 1（欄位表、不變條件 3、4）、契約 3（`margin_coeff`、`margin_basis`、不變條件 3、6）、§6.1「餘裕係數的規則」 |

## 0. 結論摘要

| 問題 | 本 record 的處置 | **#20 是否需要修改** |
| --- | --- | --- |
| **Q-DA-20-1**（`quality = ok`、`seg_category` 有值、`curvature_deg_per_km` 為 `null` 的列） | **E-DA 不成立（第 1.2 節）；裁決：CL-E1-8（第 1.3 節）**。這個形狀在 E1 接受的輸入 domain 之外，E1-4 以明確的錯誤拒絕，與 `pace.timed_rows` 相同；不略過，也不把責任交給上游。AC(4) 的「曲率為 `null` 的列同時不進預測與實際」，指的是不符合資格條件的列 | **行為不改**（維持 D-20-2）。**證據與紀錄要修改**：R-20-1～R-20-3（第 1.4 節），只涉及 `tests/test_e1_metrics.py` 與 worklog |
| **Q-DA-20-2**（AP-7 的「依建構方式最多兩趟不成立」對 `margin_basis = default` 的適用） | **不作裁決。E-DA/D2 成立（第 2.1 節）**：要以 escalated mapping（Bindings 第 3.2 節 E-DA：Fable 5.2／`xhigh`）重派這個問題 | **本 record 不判定**。R1-20-02 的修正內容由 escalated DA 的 decision record 寫明 |

**#20 的 targeted correction 什麼時候可以派工（治理 §3.4）。**
- R1-20-01 不是 DA 問題，本 record 不改變它，它的 required fix 依 R1 record 第 4 節。
- R-20-1～R-20-3 現在就可以實作。
- R1-20-02 要改成什麼說明文字、介面是否要多傳入 `margin_basis`，取決於 Q-DA-20-2 的裁決。這部分的必要設計刻意留給 escalated DA，所以在它的 record 存在之前，R1-20-02 的修正不是 implementation-ready。
- 本 DA 建議：等 escalated DA 的 record 存在之後，派**一次** targeted correction，同時處理 R1-20-01、R-20-1～R-20-3 與 escalated DA 的要求，讓 R2 只審一次完整的修正（與 `decision-20261119-issue18-qda.md` 第 0 節同一理由）。派工的時點由 Orchestrator 決定。

**Boundary 與 accepted 語義。**
- Q-DA-20-1：在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor（第 1.6 節）。
- Q-DA-20-2：本 record 不作 boundary determination，那屬於被 escalate 的問題本身。這是能力升級，不是「無法確立 boundary」的 fail-closed。若 escalated DA 也無法確立，屆時由該 record 依治理 §1.2 fail-closed 至 acceptor。

## 1. Q-DA-20-1：CL-E1-8

### 1.1 問題與已核對的事實

AP-3 列出可計時路段的五個條件：`quality = ok`、`seg_category` 不是 `null`、`curvature_deg_per_km` 不是 `null`、`length_m` > 0、`moving_time_s` > 0。同一列又寫「配速行程即 `pace.timed_rows`；保留行程用同一條件」。§6.4 AC(4) 寫「`suspect`、`invalid` 與 `curvature_deg_per_km` 為 `null` 的列同時不進預測與實際」。`pace.timed_rows` 對某一種形狀報錯，不是略過；AC(4) 能不能讀成「這種列也要排除、其他行程繼續比較」，就是本題。本 DA 核對了下列事實：

1. **`pace.timed_rows` 的行為**（`src/moto_copilot/pace/table.py` 第 71–96 行，SPEC-B1 已 phase-accepted）。
   - 先依契約 1 不變條件 4 取列：`trip_role = pace`、`quality = ok`、`seg_category` 不是 `null`。
   - 取到的列若曲率是 `null`，或 `length_m`、`moving_time_s`、`short_stop_time_s`、曲率不是合法的有限數（前兩者須 > 0），就拋出 `ValueError`。
   - 不取的列（`suspect`、`invalid`、`seg_category` 為 `null`，不論曲率有沒有值）被略過。
   - 這正是 CL-B1-12 第 3.3 節修訂後的 CL-B1-4 第 1 項。它的理由是：不一致（不符契約 1 語意）的輸入改為明確的錯誤，「不以略過掩蓋」（H-4）。
2. **`ingest` 的產出**（`ingest/segments.py` 第 201–203、319–335 行）。`_category` 只在曲率是 `null` 時回傳 `null`，所以 `ingest` 產出的列，曲率為 `null` 恰好等於類別為 `null`。在 `ingest` 的輸出上，AP-3 的五個條件與 `pace.timed_rows` 選到同一組列。
3. **契約 1 的 validator 不禁止這個形狀。** R1 的 P7 以 `seg_index = 0` 的合成列得到 `validate_derived_segments(...) == []`。`DESIGN.md` 契約 1 的欄位表把兩個欄位分別寫成可為 `null`，不變條件 1～6 都沒有把兩者綁在一起。CL-B1-12 也沒有主張 validator 會擋下它，只說真實的衍生表兩者一致。
4. **E1 的資料來源都經過會拒絕這個形狀的路徑。**
   - 配速行程的列是 E1-3 凍結時交給 `pace.create_pace_table` 的同一批列（DD-E1-5；FM-8 第 (2)、(4) 項由 `verify_freeze` 綁定）。這批列若含這個形狀，研究用配速表在凍結時就建不出來（`build_pace_table` → `timed_rows` 報錯）。
   - 保留行程的列由 E1-6 以凍結的 `IngestParams()` 經 `ingest.build_rows` 產生（IS-4），所以帶有第 2 項的性質。
   - 依規格的流程，這個形狀不會送到 E1-4。它只可能出現在手寫、竄改或非 `ingest` 產生的輸入中。
5. **#20 的現況**（`9512c28`）。
   - `loo_comparison` 經 `pace.loo_folds`／`timed_rows` 報錯。
   - `holdout_comparison` 以「`trip_role` 改為 `pace` 的複本」呼叫同一個 `timed_rows`，同樣報錯。
   - 兩者都在產生任何輸出之前拋出例外。
   - `tests/test_e1_metrics.py` 第 376–386 行的 `test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace` 對兩種資料集各有一例：配速的 T101 原有 `seg_index` 0–11，加入 12；保留的 T201 原有 0–7，加入 8。但測試沒有斷言整份輸入通過契約 1 的 validator。

### 1.2 E-DA 判定：不成立

- **(D2) 不成立。** 被提出的先前 DA 決定是 SPEC-E1 的 AP-3 與 SPEC-B1 的 CL-B1-12，但兩者都沒有被證據推翻或實質爭議。
  - R1 明確把 Q-DA-20-1 列為 contract ambiguity，「不列為 implementation blocking finding，不由本 reviewer 選讀法」，第 5 節對 AC(4) 的判定是「待 DA」。
  - P7 的證據是「validator 不禁止此形狀」。這與 CL-B1-12 的陳述一致：它只說 `ingest` 的輸出兩者一致，沒有說 validator 會擋。P7 沒有否定 CL-B1-12 的任何前提，也沒有否定 AP-3 所引用的 `pace.timed_rows` 的行為。
  - 這是解釋請求，與 `decision-20261119-issue18-qda.md` 第 2.2 節對 Q-DA-18-2 的判定同類。
- **(D1) 不成立。** 三種候選（報錯、略過、交給上游先拒絕）在 E1 實際會處理的每一種輸入上結果相同（第 1.1 節第 4 項）。只有在不經 `ingest`／凍結流程的不一致輸入上才有差別，而現有證據足以在那裡裁決（第 1.3 節「不採用的做法」）：AP-3 的括號、它所引用的 CL-B1-12、DD-E1-2、AC(1)(2) 與 H-4。後果沒有實質不同，證據也不是無法裁決。

### 1.3 裁決（CL-E1-8）

1. **可計時路段怎麼取列。** E1 的可計時路段就是 `pace.timed_rows` 取到、而且沒有報錯的列。保留行程以同一條件取列，只是 `trip_role` 是 `holdout`。AP-3 的五個條件分成兩類：
   - **資格條件**：`quality = ok`、`seg_category` 不是 `null`，加上角色。這是契約 1 不變條件 4 的條件。不符合的列（`suspect`、`invalid`、`seg_category` 為 `null`，不論曲率有沒有值）是被排除的路段，**同時不進預測與實際**，計入被排除的路段數與長度比例。
   - **值條件**：`curvature_deg_per_km` 不是 `null`、`length_m` > 0、`moving_time_s` > 0，以及 `pace.timed_rows` 對數值欄位的其他檢查。值條件不成立是**錯誤**，不是排除（CL-B1-12 第 3.3 節）。
2. **E1 接受的輸入 domain。** 符合契約 1 的列，而且每一個符合資格條件的列都滿足值條件。`ingest` 產出的衍生路段表一定在這個 domain 內（第 1.1 節第 2 項）。
3. **domain 外的形狀：拒絕。** `quality = ok`、`seg_category` 有值、`curvature_deg_per_km` 為 `null` 的列，或任何資格列的值條件不成立：
   - E1-4 拋出明確的錯誤，不產生任何部分結果。配速行程的留一趟與保留行程都一樣。
   - 不略過該列，不預先過濾，也不把它或它所在的行程改記為「未比較」。
   - 上游（`ingest`、E1-3 的 `create_pace_table`、`verify_freeze`）已經會擋下或不會產生這個形狀，但 E1-4 是純函式，不得以「上游已拒絕」為由不檢查。本裁決也不要求修改契約 1 的 validator（第 1.3 節末「不採用的做法」(c)）。
4. **AC(4) 的讀法。** 「`curvature_deg_per_km` 為 `null` 的列同時不進預測與實際」指的是不符合資格條件的、曲率為 `null` 的列。在 `ingest` 的輸出中，這就是每一個曲率為 `null` 的列（類別也是 `null`）。「只有這些列的行程記為未比較」不變。符合資格條件而曲率為 `null` 的列屬第 3 項，AC(4) 不要求排除它。
5. **AC(4) 的證據要求。**
   - (a) domain 內：`suspect`、`invalid`，以及 `ingest` 形狀（曲率與類別同為 `null`）的列，在配速行程與保留行程上都同時不進預測與實際，被排除的路段數與長度比例正確。只有這些列的行程記為未比較（`no_timed_segments`），而且不進其他折的訓練集。
   - (b) domain 外：配速行程與保留行程各至少一例。輸入**除了該形狀之外是合格的**，而且整份輸入通過契約 1（公開版）的 `validate_derived_segments`，回傳 `[]`。這樣才能證明被拒絕的原因是 E1 的輸入 domain，不是其他契約 1 的違反。呼叫以 `ValueError` 失敗，沒有回傳值。
   - (c) Reviewer 依本條判定 AC(4)。domain 外的形狀以「拒絕」為正確行為，不再是待 DA 的項目。

**不採用的做法**

| 做法 | 不採用的理由 |
| --- | --- |
| (a) 略過（排除該列，其他照常比較） | 會使 E1 的取列與 `pace.timed_rows` 不同。但 M1 必須是 `pace.build_pace_table`／`loo_folds` 的結果（DD-E1-2；AC(1)(2)），而這兩者在同一批列上會報錯，要略過就得在呼叫 `pace` 之前另寫一份過濾條件，這正是 AP-3 的括號與 DD-E1-2 要避免的「另寫一份」。研究用配速表在凍結時也會因同一批列報錯，所以略過只會在 E1 與產品之間製造不一致。它也違反 CL-B1-12 與 H-4 的「不以略過掩蓋不一致」 |
| (b) 由上游先拒絕，E1-4 不檢查 | E1-4 的 AC 是純函式的行為；它的正確性不能依賴呼叫者。上游的保證已經存在（第 1.1 節第 4 項），E1-4 仍以 `timed_rows` 報錯，兩者不衝突 |
| (c) 在契約 1 的 validator 新增「曲率與類別同為 `null`」的不變條件 | 是 SPEC-B1 的 `contracts` 變更（會改變 FM-6 的程式指紋範圍內的檔案），超出 #20 的範圍。E1 的正確性不需要它，因為 E1-4 已經 fail closed。本 record 不要求，也不排除日後由 SPEC-B1 的 owner 另案處理 |

### 1.4 對 #20 的要求

可以修改的檔案：`tests/test_e1_metrics.py`、`docs/governance/records/worklog/issue-20.md`。

本裁決不需要修改 `experiments/e1_lite/metrics.py`。若 Executor 為 R1-20-01 或 R1-20-02 修改它的模組說明，AP-3 一項的文字要與 CL-E1-8 一致，例如可以補一句「an eligible row without curvature is an error, as in `pace.timed_rows`」，但這不是必要的修改。

不得修改：`src/moto_copilot/pace/`、`src/moto_copilot/contracts/`、其他既有測試、`DESIGN.md`、`docs/spec/`、其他 records。

- **R-20-1（行為）。** 維持 D-20-2：
  - 配速行程與保留行程都經 `pace.timed_rows` 取列。domain 外的形狀以 `ValueError` 拒絕，沒有部分結果。
  - 不加入任何預先過濾，也不攔截這個錯誤並改成「未比較」。
  - R1-20-01 的修正（在沒有可計時路段的留出折也建表）不得改變這一點。
- **R-20-2（證據）。** 在 `test_ac4_an_ok_classified_row_without_curvature_is_an_error_as_in_pace`（或取代它的測試）中：
  - 對配速與保留兩份含有該形狀的輸入，各斷言 `validate_derived_segments(<整份輸入>) == []`。
  - 保留既有的 `pytest.raises(ValueError, match="curvature")`。
  - 其他 AC(4) 測試不需要修改，它們已滿足第 1.3 節第 5 項 (a)。
- **R-20-3（紀錄）。**
  - Worklog E-2 的 AC(4) 一列分成 domain 內（列出既有四個測試）與 domain 外（R-20-2 的測試）兩部分，並引用 CL-E1-8 與本 record。
  - D-20-2 的依據欄加入 CL-E1-8。
  - C-20-1 標為「已裁決（CL-E1-8）」。

### 1.5 對其他 Tickets 的影響

- **#21（E1-5）R-21-1。** RE-6 的「得到的列全部可計時（AP-3）」依 CL-E1-8 判定：
  - 子軌跡的列由 `ingest.build_rows` 產生，在 domain 內。不可計時的列（不符合資格條件）就是「未比較：子軌跡有不可計時的路段」。
  - 子軌跡的可計時判定與 RE-7 的 M1 預測，使用與 E1-4 相同的取列（E1-4 的函式，或同一個 `pace.timed_rows`），不另寫一份條件。
  - domain 外的形狀是錯誤，不記為「未比較」。
  - 不新增 AC。
- **#22（E1-6）。** 沒有新要求。保留行程的列由凍結的 `IngestParams()` 經 `ingest.build_rows` 產生，在 domain 內。契約 1 的驗證照 E1-6 AC(1)。
- **#23（E1-7）R-23-7。**
  - `report` 把 `verify_freeze` 回傳的列與封存資料的列交給 E1-4。E1-4 因 domain 外的形狀拋出錯誤時，`report` 在產生任何輸出之前停止，不攔截後改記為「未比較」，也不略過該趟。理由：AP-12 與 NFR4 要求未比較的原因如實。
  - 這是 E1-7 既有 fail-closed 行為的適用，不新增 AC。
- **#17、#18、#19：** 沒有影響。計畫的 AP-3 轉寫與 SPEC-E1 相同，CL-E1-8 只解釋它，計畫不需要改版。
- **SPEC-E1 SIA：** SE1-AC4 的 pack 加入本 record，SIA 不得記為「契約 1 的 validator 排除了這個形狀」。

### 1.6 是否改變 accepted 語義；boundary

**否。**
- CL-E1-8 只解釋 AP-3 與 AC(4)：它們是 DA 的 derived 設計，而且 AP-3 本身以括號指向 `pace.timed_rows`、以 CL-B1-12 為依據。CL-E1-8 使兩者與 CL-B1-12、`DESIGN.md` 契約 1 不變條件 4、契約 3 不變條件 3 一致。
- 它沒有新增 Must，沒有改變 OC-1 的 intent、scope、constraints 或 acceptance semantics，也沒有改變 `pace`。屬治理 §5.3 第 2 類，不需要 acceptor。
- **在 OC-1 boundary 內**：OC-1 §2.1 第 5 項的 E1 Lite 程式。不涉及私有資料、網路或付費。

## 2. Q-DA-20-2：E-DA/D2，不作裁決

### 2.1 Trigger

**`E-DA/D2`**：本 DA 對同一 design question 的先前決定，已被經 route 的 Reviewer finding 以證據推翻（就 `margin_basis = default` 的情形而言）。

- **先前的決定。**
  - `derivation-spec-e1.md` 第 4.1 節 AP-7 列寫：「配速行程的留一趟殘差就是 `margin_coeff` 的計算依據，所以這個計數**依建構方式最多兩趟不成立，不是獨立的檢查**，報告必須寫明」。性質欄寫「配速行程上的標示：DA 決定」。
  - 這句沒有區分 `margin_basis`，已轉寫進 `E1-AP-v1`（`experiments/e1_lite/ANALYSIS_PLAN.md` 第 60、143 行），也成為 E1-1 AC(1) 的核對項目「AP-7 的『依建構方式』標示」。
- **以證據推翻。**
  - R1 的 R1-20-02（Medium，blocking，H-3）與 routing signal Q-DA-20-2 依治理 §4.2 route 至 DA。
  - `DESIGN.md` §6.1「餘裕係數的規則」（第 593 行）與契約 3 的 `margin_basis`（第 473–474 行）寫明：計入的折少於 8 時用預設的 0.20，「不是由資料得出的」。`pace.margin_from_residuals`（`table.py` 第 186–187 行）照此實作。
  - R1 的 P6 以正式設定（16 趟、`min_segments = 30`）的合法合成研究表重現：五折計入，`margin_basis = default`、`margin_coeff = 0.2`，五趟中 0 趟成立。所以在 default 分支，AP-7 的兩個前提「留一趟殘差就是計算依據」與「最多兩趟不成立」都不成立。
  - P6 是 SYNTHETIC，不是 E1 Lite 的結果。這裡只作為反例使用。
- **為什麼是「同一問題」。** Q-DA-20-2 問的正是 AP-7 這句陳述的適用範圍，以及 #20、#23 的說明責任。這就是 AP-7 由 DA 寫定的「配速行程上的標示」本身，不是附帶事項。R1-20-02 指出的 `AP7_NOTE_PACE` 錯誤陳述，是 #20 忠實轉寫 AP-7 的前提而來（`metrics.py` 第 68–70 行）。

依 Bindings 第 3.2 節與本 definition 的 capability escalation 規則，D2 成立時，DA 寫明 trigger、問題與理由，**對該問題不作裁決**，回報需要 escalation。本 record 依此處理，不以「這題看起來可以直接改寫」略過 trigger。

### 2.2 需要 escalated DA 裁決的問題，與本 DA 已核對的事實

問題本身依 R1 record 第 5 節 Q-DA-20-2 與派工內容，不改寫：

1. 明定 AP-7 的敘述對 default 分支的適用限制。
2. #20（純函式的說明文字，R1-20-02）的說明責任。
3. #23（E1-7 報告）的說明責任。

約束：不得改變 `pace` 的餘裕算法，不得新增保證。

本 DA 另外核對了下列事實，供 escalated DA 使用。它們是事實，不是設計建議：

1. **文字的所在。**
   - SPEC-E1 AP-7。
   - AP-12：報告要寫明「AP-7 的標示」。
   - `E1-AP-v1` 第 60、143 行：#17 已結案。計畫依規則 T 的雜湊 `1465dbee…a79cf` 記在 CL-E1-1。
   - AP-13：讀取保留行程之前若必須修改計畫，只能發布新版本，並由 DA 以 decision record 寫明理由。計畫是否需要改版，屬 escalated DA 的判斷。
2. **`DESIGN.md` 的已接受語義。**
   - §6.1：計入的折少於 8 時用 0.20，「介面要說明這是預設值，不是由資料得出的」；「它是描述性的設定值，沒有覆蓋率的保證」。
   - 契約 3：`margin_basis` 只有 `loo_rule` 與 `default` 兩個值。default 時 `margin_coeff` 必為 0.20（不變條件 6）。`margin_basis` 是否正確由產生者的測試檢查。
3. **`loo_rule` 分支的實作細節**（`table.py` 第 188–190 行）。
   - `margin_coeff`＝`max(0.05, ceil(max(r₃, 0) / 0.05 − 1e-9) × 0.05)`，取到小數兩位，其中 r₃ 是第三大的 r。
   - 本 DA 以 stdin 探測（只用合成殘差，沒有寫檔）確認：`margin_from_residuals([0.10 + 4e-11, 0.5, 0.4, 0, 0, 0, 0, 0])` 得 `(0.1, "loo_rule")`，有 **3** 個 r 大於係數；`[0.10, 0.5, 0.4, 0×5]` 則是 2 個。
   - 所以即使在 `loo_rule` 分支，「最多兩趟」也只在 r₃ 沒有以小於捨入保護的差距超過 0.05 的倍數時成立。
   - 另外，#20 的計數以「實際 ≤ M1 騎乘預測 ×（1＋`margin_coeff`）」比較，`pace` 以 r＝實際 ÷ 預測 − 1 計算，兩者在數學上等價，在浮點的邊界上不一定相同。
4. **同一批資料。** 研究用配速表的 `margin_coeff` 以表頭 `trip_ids`（16 趟配速行程）與 `min_segments` 計算（FM-3 記錄 `min_segments`），E1 的留一趟用 `verify_freeze` 回傳的同一批列與同一個 `min_segments`。所以 E1 的計入折與 r 等於建表時所用的（AC(2)）。「依建構方式」的關係在 `loo_rule` 分支有這個基礎；在 default 分支，係數與這些殘差無關。
5. **介面。**
   - #20 的 `conservative_count(comparison, *, margin_coeff)` 不接收 `margin_basis`，說明文字只依資料集決定（`metrics.py` 第 367–369 行）。
   - 研究用配速表的表頭有 `margin_basis`，FM-3 的 `research_pace` 也記錄 `margin_basis`。E1-7 可以經 `verify_freeze` 取得它（CL-E1-4）。
6. **R1 的界線。** R1-20-02 只要求消除已知錯誤的來源斷言，明確寫「不授權改餘裕算法、放寬 H-3 或自行補一個最多兩趟保證」。worklog D-20-7 已承認 default 不是由殘差導出，因此說明文字沒有寫「最多兩趟」。
7. **其他約束。**
   - `pace` 的餘裕算法屬 SPEC-B1（已 phase-accepted），也是 `DESIGN.md` §6.1 已核准的規則（O-3），本題不得改變。
   - 真實資料會落在哪一個分支，**NOT VERIFIED**：需要 RB-7 的授權，required authority = acceptor。E1 Lite 的任何數字都是 **NOT RUN**。
   - 用語規則：不稱為 P90、百分位數或覆蓋率。

### 2.3 本 record 對 Q-DA-20-2 沒有做的事

本 record 沒有寫定下列事項：
- AP-7 在 default 或 `loo_rule` 分支的敘述；
- #20 的說明文字與介面是否要區分 `margin_basis`；
- #23 報告的說明責任；
- `E1-AP-v1` 是否需要改版；
- R1-20-02 的修正內容。

AP-7 照原文有效，它對 default 分支的適用以 escalated DA 的 record 為準（`derivation-spec-e1.md` 第 13 節本次追加的一段寫明這一點）。R1-20-02 是否成立仍依 R1 record 與之後的 R2 判定。

## 3. 受影響的 work items 與給 Orchestrator 的事項

| 項目 | 內容 | Owner |
| --- | --- | --- |
| Q-DA-20-2 的 escalation | 以 E-DA 的 escalated mapping（Bindings 第 3.2 節：`gov-design-authority`＋`model: fable`、`effort: xhigh`；Fable 5.2）派 fresh DA，只處理 Q-DA-20-2。Pack：R1 record（第 3 節 P4／P6、第 4 節 R1-20-02、第 5、7 節）、`derivation-spec-e1.md`（含第 13 節）、本 record（第 2 節的事實）、`DESIGN.md` §5 契約 3 與 §6.1、`src/moto_copilot/pace/table.py`、`experiments/e1_lite/metrics.py`、`experiments/e1_lite/ANALYSIS_PLAN.md`、worklog `issue-20.md`、受審 subject `36adce4`。Escalated mapping 當次不可用時，依 Bindings 第 3.1 節 F-DA\* 的替代規則 | Orchestrator |
| #20 的 targeted correction | R1-20-01（R1 record）、R-20-1～R-20-3（本 record）、escalated DA 對 R1-20-02 的要求；建議在 escalated DA 的 record 存在之後一次派工（第 0 節） | Orchestrator；#20 Executor |
| #21 | R-21-1 | #21 Executor |
| #22 | 沒有新要求 | — |
| #23 | R-23-7；Q-DA-20-2 的報告說明責任待 escalated DA | #23 Executor |
| SPEC-E1 SIA | 第 1.5 節末項 | Orchestrator |

既有 evidence：R1 對 AC(2)、(3)、(5)～(8) 的 PASS 判定與 P1～P7 不受本 record 影響。AC(4) 改依 CL-E1-8 判定，domain 外形狀的正確行為是拒絕。

## 4. 檔案與執行紀錄

| 檔案 | 變更 |
| --- | --- |
| `docs/governance/records/decisions/decision-20261119-issue20-qda.md` | 新檔（本 record） |
| `docs/governance/records/decisions/derivation-spec-e1.md` | 在第 13 節末追加「Clarifications（2026-11-19，續二）」：CL-E1-8 一列，以及「Q-DA-20-2 待 escalated DA」一句；既有文字沒有改動 |

讀過：
- Bindings m3 全文；
- 治理本文 §2.5 的 capability escalation 規則；
- Profile `default` v2.5 的 E-DA 列；
- R1 record 全文；
- `derivation-spec-e1.md` 全文（含第 13 節）；
- `decision-20261119-issue18-qda.md`（格式）；
- `decision-20261118-issue10-pace-contract.md`（CL-B1-12～14）全文；
- `DESIGN.md` §5 契約 1 欄位表與不變條件、契約 3 的 `margin_coeff`／`margin_basis`／不變條件 6、§6.1 的餘裕係數與門檻規則；
- `src/moto_copilot/pace/table.py` 全文；
- `ingest/segments.py` 的 `_category` 與 `build_rows` 的列產生段；
- `contracts/validate.py` 的 `pace_eligible`、`validate_derived_segments`；
- `experiments/e1_lite/metrics.py` 全文；
- `tests/test_e1_metrics.py` 的 helpers 與 AC(4)、AP-7 測試；
- worklog `issue-20.md` 全文；
- `experiments/e1_lite/ANALYSIS_PLAN.md` 中 AP-7 的兩行；
- run record 第 5 節 frontier；
- `docs/conventions/git-commit-rules.md`。

執行：
- `git rev-parse HEAD`（`8e19102`）、`git status --short`（空）；
- 第 2.2 節第 3 項的 stdin 探測（只用合成殘差，沒有寫入任何檔案）。

沒有讀取、列出或搜尋 `data/`，沒有使用 `git status --ignored`，沒有執行 `experiments/` 下任何腳本，沒有讀 `.env`，沒有網路請求，也沒有碰 GitHub。沒有修改實作、測試、worklog、audit／run record、`DESIGN.md`、`docs/spec/` 或 `docs/requirement/`，沒有派工任何 subagent。本機 commit 只含上表兩個檔案（SA-1），commit SHA 與兩個檔案的 SHA-256 由派工者記入 run record。

Decision: Q-DA-20-1——E-DA 不成立；CL-E1-8：E1 的可計時路段就是 `pace.timed_rows` 的取列，資格條件不符的列（含 `ingest` 形狀的曲率與類別同為 `null`）同時不進預測與實際，資格列的值條件不符（含 `ok`＋有類別＋曲率 `null`）是 domain 外的錯誤，不略過、不轉為未比較、不依賴上游；#20 行為不改，證據與紀錄要修改（R-20-1～R-20-3）；#21（R-21-1）、#23（R-23-7）；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。Q-DA-20-2——E-DA/D2，不作裁決，需要以 escalated mapping（Fable 5.2／`xhigh`）重派；R1-20-02 的修正內容由 escalated DA 寫明，建議 #20 的 targeted correction 在該 record 存在後一次派工。
