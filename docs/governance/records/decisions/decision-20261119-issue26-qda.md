# Decision record — #26 的 Q-DA-26-1（E-DA/D2，不作裁決）與 R1-26-01 對 RS-1 介面的處置（CL-RTE-1）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue26-qda`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；與寫定 SPEC-RTE RS-1～RS-8 的是同一 DA。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（事件 78、79；HEAD `a2ecb5d`） |
| Work item | Issue #26（RTE-3，`src/moto_copilot/routes/coverage.py`），SPEC-RTE v1（`derivation-spec-rte.md` §4.7、§6.3） |
| 觸發的紀錄 | `docs/governance/records/audit/issue-26-c1-r1.md`（Codex R1，`Verdict: BLOCKING`）：第 2 節 blocking R1-26-01；第 3 節 routing signal Q-DA-26-1；第 8 節 C-26-4 的處置 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 依據的條文 | 治理 §1.2、§2.4、§2.5（capability escalation）、§3.6、§4.2、§5.3；Bindings m3 第 2.6 節（RB-7）、第 3.1 節（F-DA\*）、第 3.2 節（E-DA：(D1)、(D2)）、第 7 節；Profile `default` v2.5 E-DA 列；`derivation-spec-rte.md` DD-RTE-3、RS-1～RS-8、§6.0、§6.3、§9.1 A-4、§10；SPEC-001 4.12、5.5、7.11 第 10 項、第 9 節 S42；SPEC-RESOLUTION-001 §2.7（SB8-T21～T25） |

## 摘要

| 問題 | E-DA 判定 | 裁決 | #26 |
| --- | --- | --- | --- |
| **Q-DA-26-1**（S42 的反向不變與「相同時 100」是全域要求還是有適用條件的案例；與 RS-3～RS-5 衝突時如何處理） | **E-DA/D2 成立**（第 1 節；D1 亦可能成立） | **不作裁決**：以 escalated mapping（Bindings 第 3.2 節 E-DA：Fable 5.2／`xhigh`）重派 | 是否要修改、修改哪些檔，由 escalated DA 的 record 寫明 |
| **R1-26-01 的介面面向**（是否限制 RS-1 的點介面、降低 DD-RTE-3 的保證） | 不成立（第 2.1 節） | **維持 RS-1 的泛用點介面與 DD-RTE-3 的保證，不限制點型別。** CL-RTE-1 寫明 DD-RTE-3 對呼叫者提供的物件在讀取時拋出的例外如何適用（第 2.2 節） | **需要修改**：R-26-1～R-26-3（第 2.3 節），依 R1 的 required fix |

## 1. Q-DA-26-1：E-DA/D2，不作裁決

### 1.1 Trigger

**`E-DA/D2`**：本 DA 對同一 design question 的先前決定，已被經 route 的 Reviewer 紀錄以證據實質爭議（就一般幾何而言可說已推翻）。

- **先前的決定。** 本 DA 在 SPEC-RTE（`derivation-spec-rte.md`，commit `457146d`）同時寫定：RS-3（每個 leg 從里程 0 起每 100 m 取樣）、RS-4（≤ 50 m 才接近，軌跡點不插值）、RS-5（連續至少 3 點的片段才計入），以及 §6.3 RTE-3 AC(1)：「路線與一趟列出的配速行程軌跡相同時是 100」「把路線反向後得到相同的值」（S42 / SB8-T21、SB8-T24 的落實），並在 §10 宣告這些決定沒有衝突、沒有 escalation。
- **證據。** R1（`issue-26-c1-r1.md` 第 3 節）以經 `get_route` 實際採用的合成路線證明，忠實依 RS-3～RS-5 實作時：(a) 1250.5 m 單向路線、軌跡 0～180 m：正向 23、反向 0；(b) 路線與軌跡的點完全相同但稀疏（0、600、1250.5 m）時是 0。本 DA 以算術核對（沒有執行任何程式）：(a) 正向的取樣在 0、100、200 m 三點都在軌跡 50 m 內（200 m 距軌跡端點 20 m），計入 3／13；反向的取樣落在原里程 1250.5 − 100k，只有 150.5、50.5 m 兩點接近，RS-5 不計，得 0。(b) 取樣在 0、600 m 接近軌跡點，1200 m 距 1250.5 m 的點 50.5 m 不接近，每個片段都只有 1 點，得 0。兩組結果都由 RS-3～RS-5 的字面直接推出，不是實作缺陷。
- **因此。** 本 DA 寫定的 RS-3～RS-5 與本 DA 寫定的 AC(1)（以及它所依據、acceptor 2026-11-15 隨 SB-8 裁決的 SB8-T21、SB8-T24）不能對所有允許的幾何同時成立；先前「沒有衝突」的判定被證據推翻。這是同一 design question（`ridden_share_pct` 的取樣與接近規則是否滿足 S42）的先前 DA decision，被經 route 的 Reviewer 紀錄以證據實質爭議，符合 Profile E-DA 的 (D2)。
- **(D1) 亦可能成立。** 可見的候選處理（使取樣對反向對稱、對軌跡插值或改為點到線段的距離、界定 S42／AC(1) 的適用條件、或其組合）的後果實質不同：有的改變 7.11 第 10 項已裁決的「軌跡點」「每 100 m 取一點」的字面或 E1 AP-8 引用的同一組參數的一致性；有的縮小 acceptor 已裁決的 SB8-T21／T24 的適用範圍。是否屬於 accepted 語義的改變，正是要裁決的內容之一。本 record 不就此作判斷，以 D2 為 trigger。

依 Bindings 第 3.2 節與 `gov-design-authority` definition 的 capability escalation 規則：trigger 成立時，DA 寫明 trigger、問題與理由，**對該問題不作裁決**，回報需要 escalation。本 record 依此處理，不以「看起來可以直接改寫取樣」略過 trigger。

### 1.2 交給 escalated DA 的問題（不是裁決，也不是建議的答案）

1. S42 的「反方向的路線得到相同的數值」（SB8-T24）與「和配速行程同一條路的路線 ≥ 95%」（SB8-T21），以及 SPEC-RTE §6.3 AC(1) 的「相同時是 100」，是對所有允許的路線與軌跡的全域要求，還是有適用條件（例如軌跡密度、路線長度、取樣相位）的驗收案例。
2. 與 RS-3～RS-5 衝突時的處理：修訂取樣規則使其對反向對稱、對軌跡插值（或改以點到線段量距離）、界定 AC 的適用條件，或其他；每一種對 7.11 第 10 項、SPEC-RESOLUTION-001 §2.7、5.5／U-15 的句子、RS-6（TI-E1-RTE-1）的一致性與 E1 AP-8（CL-E1-15，`experiments/e1_lite/` 不得修改）的影響。
3. 處理是否改變 acceptor 已裁決的 S42（SB8-T21～T25，2026-11-15 隨 SB-8 有條件批准）或 7.11 第 10 項的語義。若是，依治理 §1.2、§5.3 與 SPEC-RTE §9.1 A-4、§10 fail closed 交 acceptor，寫明需要 acceptor 的事項，不替 acceptor 決定。
4. #26 是否需要修改、可修改哪些檔（預期 `src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`、`docs/governance/records/worklog/issue-26.md`），以及對 RTE-4（#27 的整合測試使用 `ridden_share_pct`）、SPEC-RTE 的 SIA（SRTE-AC4 的「與 S42 一致」）與 E1 的影響；編號接續本 record 的 R-26-3（自 R-26-4 起）。

已核對、escalated DA 可以引用的事實：R1 第 3 節的兩組反例與本節 §1.1 的算術；R1 第 6 節對 RS-6 一致性（`pct == 0 ⇔ n == 0`、`pct == 100 ⇔ n == N`、整數門檻 T ≥ 2 時 `pct ≥ T ⇔ 100n ≥ TN`）成立的核對——**RS-6 本身不在本問題內**；RS-3 與 E1 `experiments/e1_lite/geometry.py` 的 `_samples`（從 0 起每 100 m、含起點）是同一種取樣；SB8-T21～T25 的原文在 SPEC-RESOLUTION-001 第 299 行。

### 1.3 在 escalated DA 的 record 存在之前

- RS-3～RS-5 與 §6.3 AC(1) 的既有文字不改；它們在一般幾何上對反向不變與「相同時 100」的適用**視為未定**（`derivation-spec-rte.md` 第 13 節）。#26 的 R1 已通過的其他 AC 不受影響。
- **派工的建議**（不是 gate）：#26 的 targeted correction 在 escalated DA 的 record 存在之後一次派工，把 R-26-1～R-26-3 與 escalated DA 的要求合併，避免兩次 cycle（與 #20 的 Q-DA-20-2 相同的處理）。
- RTE-2（#25）只依賴 RTE-1，可以照常推進；RTE-4（#27）依賴 RTE-3，等 #26 結案。

## 2. R1-26-01：RS-1 的點介面（CL-RTE-1）

### 2.1 問題與 E-DA 判定

R1-26-01（High／blocking，H-2）：`coverage.py` 讀取軌跡點的 `lat`、`lon` 時，若呼叫者提供的物件在屬性讀取中拋出含座標的例外，該例外原樣傳出 API，違反 DD-RTE-3「例外訊息不含任何座標值、軌跡點或檔案路徑」。R1 指明：在既有介面內修正；若改採「限制點型別、降低 DD-RTE-3 保證」，須先由 DA 裁決。派工者要求本 DA 寫明是否限制 RS-1 的點介面。

- **(D1) 不成立。** 候選有兩種：維持 RS-1 的泛用介面並在讀取時把呼叫者物件的例外轉為固定原因的錯誤；或限制點型別（例如只接受 `GeoPoint`／`TrackPoint`）。證據足以裁決：DD-RTE-3 的保證是 OC-1 AB-10（NFR2）在 `routes` 的落實，屬 H-2；R1 已確認修正可以在既有介面內完成；RS-1 寫「任何有 `lat`、`lon` 的點」是為了讓 G-ING 提供的裁切後軌跡（`TrackPoint`）與其他只有經緯度的點都能使用（TI-RTE-ING-1），限制型別並不能消除同類路徑（`tracks` 的 mapping 與序列本身也是呼叫者的物件）。後果不實質不同的兩案中，只有前者同時保留介面與保證。
- **(D2) 不成立。** RS-1 與 DD-RTE-3 沒有被推翻或爭議：R1 認定的是實作沒有滿足 DD-RTE-3（implementation defect），不是兩者互相衝突。

### 2.2 裁決（CL-RTE-1）

1. **維持 RS-1 的泛用點介面**：任何有 `lat`、`lon` 屬性的物件都可以作為軌跡點；不限制型別，不讀時間；不在 `trip_ids` 中的行程的軌跡永不讀取（RS-1 不變）。**DD-RTE-3 的保證不降低。**
2. **DD-RTE-3 的適用範圍。** 「例外訊息不含任何座標值、軌跡點或檔案路徑」涵蓋讀取或檢查**呼叫者提供的物件**時，由該物件的協定拋出的任何 `Exception`：屬性讀取（`lat`、`lon`）、`Mapping` 的查鍵與 `in`、序列的迭代與長度、數值的轉換與比較、鍵的雜湊與相等。這些例外一律轉為該模組的錯誤（`routes` 的專用例外，固定的原因與不含任何值的說明），而且向外拋出的錯誤 `__cause__` 與 `__context__` 都是 `None`：原例外的訊息、型別名稱以外的內容與 traceback 鏈都不帶出。不攔截 `BaseException` 中不屬於 `Exception` 的例外（`KeyboardInterrupt`、`SystemExit`）。
3. **錯誤，不是 `null`。** 列出的行程的軌跡或點讀取失敗是損壞的輸入，依 RS-2 是錯誤，不回傳 `null`，也不略過該點或該行程。
4. **適用的 Tickets。** 本列是 DD-RTE-3 的讀法，適用 SPEC-RTE 全部新程式中由呼叫者直接提供、而不是由 `get_route` 產生的物件：RTE-3 的 `trip_ids`、`tracks` 與軌跡點；RTE-2 的加油站（FP-1）與途經點（WP-1）的輸入；RTE-4 的配速表表頭。`AdoptedRoute` 依 SG-1 是 `get_route` 的回傳值（點是 `GeoPoint`），不在本列的要求內；**#24（RTE-1）的結案不受影響**。
5. **不是新的 requirement。** DD-RTE-3、RS-1、RS-2 的文字不改；本列只寫明它們對這條錯誤路徑的適用，屬治理 §5.3 第 2 類。

### 2.3 對 #26 的要求

可以修改的檔案：`src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`、`docs/governance/records/worklog/issue-26.md`。其他檔案依 SPEC-RTE §6.0 不得修改。

- **R-26-1（行為）。** 依 R1-26-01 的 required fix 與 CL-RTE-1 第 2 項：`trip_ids`、`tracks`、列出行程的軌跡序列與軌跡點的每一個讀取與檢查路徑，呼叫者物件拋出的 `Exception` 都轉為 `CoverageError`（固定原因，不含值），向外的錯誤 `__cause__ is None` 而且 `__context__ is None`。不限制點型別；`GeoPoint`、`TrackPoint` 與只有 `lat`、`lon` 的一般物件照常使用；不讀時間；不讀未列出的行程；模組說明中「所有失敗都是 `CoverageError`、訊息只有固定原因」的保證維持並成立（不刪除這一句）。
- **R-26-2（測試）。** 合成的 regression，每一例都斷言：拋出的是 `CoverageError`；`str(exc)`、`repr(exc)` 與 `traceback.format_exception` 的全文都不含合成的座標字串；`__cause__` 與 `__context__` 都是 `None`。至少涵蓋：`lat` 的 property 拋出含合成座標的 `ValueError`（R1 的重現）；`lon` 的 property 拋出；`tracks` 對列出的鍵查詢時拋出；軌跡序列在迭代中拋出；`trip_ids` 在迭代中拋出。另保留或新增對照：一般物件、`GeoPoint`、`TrackPoint` 得到相同結果；時間屬性被讀取時會失敗的點不被讀；未列出行程的物件不被碰觸。worklog 的突變表至少加入「把轉換拿掉（讓原例外傳出）」與「改成 `raise … from exc`」兩種，都被測試抓到。
- **R-26-3（紀錄）。** Worklog：R1-26-01 的修正、CL-RTE-1 的引用、R-26-2 的測試對照（E-2）、E-1 重跑 pytest 的完整輸出、E-6 的 H-2 self-verification；C-26-4 標為「已依 CL-RTE-1 處置」。Q-DA-26-1 標為「待 escalated DA」。

## 3. 對其他 work items 與 evidence 的影響

| 對象 | 影響 | Owner |
| --- | --- | --- |
| #26（RTE-3） | R-26-1～R-26-3（本 record）；Q-DA-26-1 的修改由 escalated DA 寫明。建議一次派工（§1.3） | Orchestrator；Executor |
| #25（RTE-2） | 派工 pack 附本 record 與 CL-RTE-1：FP-1、WP-1 的輸入讀取依 CL-RTE-1 第 2～4 項（R-25-1）。不依賴 Q-DA-26-1，可以照常推進 | Orchestrator；Executor |
| #27（RTE-4） | 派工 pack 附 CL-RTE-1：配速表表頭的讀取依 CL-RTE-1（R-27-1）。整合測試中 `ridden_share_pct` 的斷言依 escalated DA 的結果 | Orchestrator；Executor |
| #24（RTE-1） | 不受影響（CL-RTE-1 第 4 項） | — |
| SPEC-RTE SIA | pack 加入本 record 與 escalated DA 的 record。SRTE-AC5 的「例外訊息不含座標」包含 CL-RTE-1 的路徑；SIA 不得在 escalated DA 的 record 存在之前把 SRTE-AC4 的「與 S42 一致」記為成立 | Orchestrator；SIA reviewer |
| E1（SPEC-E1） | 本 record 沒有影響；`experiments/e1_lite/` 不得修改。Q-DA-26-1 對 E1 AP-8 的影響由 escalated DA 判斷（§1.2 第 2 項） | escalated DA |
| `derivation-spec-rte.md` | 第 13 節追加 CL-RTE-1 與 Q-DA-26-1 的未定註記；既有文字不改 | 本 DA |

## 4. 是否改變 accepted 語義、boundary、是否需要 acceptor

- **CL-RTE-1：不改變 accepted 語義**；在 OC-1 boundary 內；**不需要 acceptor**。它維持 RS-1 與 DD-RTE-3，並寫明 DD-RTE-3 對一條既有錯誤路徑的適用（治理 §5.3 第 2 類）。
- **Q-DA-26-1：本 record 不判定**是否改變 accepted 語義、是否需要 acceptor；由 escalated DA 依 §1.2 第 3 項判斷。在那之前，本 record 沒有把任何事項交給 acceptor，也沒有替 acceptor 作任何決定。

## 5. 執行紀錄

讀過：`audit/issue-26-c1-r1.md` 全文（含第 2、3、8 節）；`derivation-spec-rte.md`（本 DA 所寫）；run record 事件 72～79 與 frontier 第 11～16 列；`decision-20261119-issue20-qda.md` 與 `decision-20261119-issue18-qda.md` 中 E-DA/D2 的處理方式；Profile `default` v2.5 的 E-DA 列；Bindings m3 第 3.2 節；`src/moto_copilot/routes/coverage.py` 的函式與 `raise` 位置（`grep`）；SPEC-RESOLUTION-001 第 299 行（SB8-T21～T25）。執行：`git rev-parse HEAD`（`a2ecb5d`）。沒有執行任何程式或測試。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試、`DESIGN.md`、`docs/spec/` 或其他 records（`derivation-spec-rte.md` 只在末尾追加第 13 節）；沒有派工任何 subagent。

Decision: Q-DA-26-1——E-DA/D2 成立（本 DA 寫定的 RS-3～RS-5 與 RTE-3 AC(1)／S42 的反向不變及「相同時 100」，已被 R1 以合成證據證明不能對一般幾何同時成立；D1 亦可能成立），不作裁決，需要以 escalated mapping（Fable 5.2／`xhigh`）重派，#26 是否為它修改與是否涉及 acceptor 由 escalated DA 寫明。R1-26-01 的介面面向——E-DA 不成立；CL-RTE-1：維持 RS-1 的泛用點介面與 DD-RTE-3 的保證，呼叫者物件在讀取時拋出的例外一律轉為固定原因的錯誤、不帶原例外鏈；**#26 需要修改**（R-26-1～R-26-3）；#25（R-25-1）、#27（R-27-1）；#24 不受影響；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。
