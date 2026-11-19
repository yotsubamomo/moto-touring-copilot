# Decision record — #26 的 Q-DA-26-3（C-26-9：呼叫者 `Mapping` 協定內部已處理的例外；CL-RTE-3）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261119-issue26-qda3`（v1） |
| 日期 | 2026-11-19 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；與寫定 SPEC-RTE 與 CL-RTE-1 的是同一 DA。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（事件 84～87；HEAD `8756914`） |
| Work item | Issue #26（RTE-3，`src/moto_copilot/routes/coverage.py`），cycle 2（FA ruling `ruling-20261119-issue26-c1.md` 授權） |
| 觸發的紀錄 | `docs/governance/records/audit/issue-26-c2-r1.md`（Codex，cycle 2 R1，`Verdict: BLOCKING`）第 3 節的 routing signal Q-DA-26-3（Executor concern C-26-9）。同一 record 第 2 節的 blocking 殘餘（§2.1 外層例外的 `__context__`、§2.2 `getattr` 預設值吞掉 `AttributeError`）由 Executor 依 R1 的 required fix 修正，**不在本 record 內** |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§3.6、§4.2、§4.5、§5.3；Bindings m3 第 3.2 節（E-DA：(D1)、(D2)）；`derivation-spec-rte.md` DD-RTE-3、RS-1、RS-2、FP-1、WP-1、CS-2、CS-3、第 13 節 CL-RTE-1；`decision-20261119-issue26-qda.md` 第 2 節；FA ruling `ruling-20261119-issue26-c1.md` 第 3.3～3.5 節（封閉檔案清單、分支、progress limit）；Python 資料模型中 `in` 運算子與 `collections.abc.Mapping.__contains__` 的語義 |

## 1. 問題

`coverage.py` 的 `_lookup`（第 221～225 行，經 `_call` 以 `INVALID_TRACKS` 的原因呼叫）對每一個列出的行程先求 `trip_id in tracks`，為真時再讀 `tracks[trip_id]`。繼承 `collections.abc.Mapping` 而沒有覆寫 `__contains__` 的物件，其預設 `__contains__` 會呼叫 `__getitem__`，把 `KeyError`（含任何子類別）解釋為 False。R1 以普通 `KeyError` 與 `class KeyCoverage(CoverageError, KeyError)` 實測：列出的鍵的 `__getitem__` 拋出含合成值的例外時，`in` 正常回傳 False，`compute_ridden_share` 回傳 `(None, None, 11)`（RS-2 的 `null`），沒有值外洩。

要裁決的界線：CL-RTE-1 第 2 項「`Mapping` 的查鍵與 `in` 拋出的任何 `Exception` 都轉為錯誤」與第 3 項「讀取失敗是錯誤，不是 `null`」，是否要求 `routes` 觀察**呼叫者協定內部已經處理掉的** `__getitem__` 例外；還是以公開 mapping 協定正常回傳的 False 作為 RS-2 的「沒有提供軌跡」。

## 2. E-DA 判定：不成立

- **(D2) 不成立。** 本 DA 對這個問題先前沒有寫定任何決定：CL-RTE-1 的文字是「由該物件的協定**拋出**的任何 `Exception`」，沒有討論協定內部已處理、沒有拋出的例外。R1 明確表示沒有爭議 CL-RTE-1 已寫定的內容（「Reviewer 不自行擴張……也不自行添加 KeyError exclusion」），FA ruling 也沒有就這個邊界作裁決。這是第一次請求解釋，不是先前的決定被推翻或爭議。
- **(D1) 不成立。** 候選有兩種：(A) 以公開協定的結果為準；(B) 要求觀察協定內部已處理的例外。證據足以裁決：
  - (B) 不能作為一般的保證。`in` 的語義由 Python 資料模型定義為呼叫者的 `__contains__` 回傳的真值；呼叫者的實作在內部捕捉了什麼，`routes` 依定義觀察不到。即使不用 `in` 而直接呼叫 `__getitem__`，`KeyError` 在 mapping 協定中就是「沒有這個鍵」的標準訊號，與 adapter 失敗無法區分（R1 第 3 節末段也這樣指出）；以例外的型別或子類別判定來源，正是 FA ruling 第 3.3 節結果 1 不允許的「憑 caller 能製造的性質決定來源」。所以 (B) 沒有可以實作、可以驗證的版本。
  - (A) 的後果是 fail-closed 的方向：協定回報「沒有」時結果是 `null`（4.12「無法比對時為 `null`」，介面顯示「系統無法算出」），不是一個數值的宣稱；被吞掉的例外從沒有進入 `routes`，沒有值外洩（DD-RTE-3 不受影響）。
  - 兩案中只有 (A) 可以實作，後果不構成「兩個以上合理設計的後果實質不同而無法裁決」。

## 3. 裁決（CL-RTE-3）

1. **觀察的範圍。** `routes` 只對呼叫者協定**向它呈現**的結果與例外負責：回傳值，以及從協定呼叫拋出到 `routes` 的例外。呼叫者自己的實作在內部捕捉、處理而沒有拋出的例外（例如 `collections.abc.Mapping.__contains__` 把 `__getitem__` 的 `KeyError` 轉為 False），不要求 `routes` 觀察，也不構成違反 CL-RTE-1。CL-RTE-1 第 2 項的「拋出的任何 `Exception`」照原文，指從協定呼叫拋出到 `routes` 的例外。
2. **RTE-3 的「有沒有提供軌跡」。** 對每一個列出的行程，`trip_id in tracks` 的結果就是 RS-2 的判定：
   - False → 「沒有提供軌跡」，`ridden_share_pct` 是 `null`（RS-2；RS-2 對損壞與缺漏同時存在時的既有處理不變）。
   - True → 讀 `tracks[trip_id]`；這次讀取拋出的任何 `Exception`（**包括 `KeyError` 與它的任何子類別，以及兼具 `CoverageError` 的子類別**）都是讀取失敗，依 CL-RTE-1 是錯誤（同一階段的固定原因），不回退成 `null`。
   - 求 `in` 本身拋出的任何 `Exception`，依 CL-RTE-1 是錯誤。
   - 不加入 `KeyError` 的排除；不以例外的型別或子類別判定它來自哪裡；不要求繞過 `in`（例如改為只呼叫 `__getitem__`、檢查 `type(tracks).__contains__` 是否被覆寫），也不禁止目前的做法。
3. **RTE-2、RTE-4 的同類輸入。** 同一原則：公開協定回報欄位或鍵「不存在」時，依各自的條文處理，**不是 `null`**——RTE-2 的加油站（FP-1）與途經點（WP-1）缺欄位是錯誤，整個建立失敗；RTE-4 的配速表表頭沒有 `category_scheme`，或它不符合 SG-5，是 RI-3 的錯誤（CS-3）。協定在讀取時拋出的例外依 CL-RTE-1 轉換；協定內部已處理而沒有拋出的例外不要求觀察（第 1 項）。
4. **用語。** 程式說明與 worklog 不得宣稱 `routes` 能偵測呼叫者協定內部吞掉的失敗；可以寫明「以呼叫者 mapping 的成員判定為準」。

**不採用的做法**

| 做法 | 不採用的理由 |
| --- | --- |
| 把 `in` 回傳 False 一律視為可疑而報錯 | 會把真正沒有提供的軌跡（RS-2 已裁決為 `null`）改成錯誤，改變 RS-2 的分支 |
| 依 `KeyError` 的子類別或是否兼具 `CoverageError` 區分「缺鍵」與「失敗」 | 憑呼叫者能製造的性質決定來源，FA ruling 第 3.3 節結果 1 不允許；`KeyError` 本身就是標準的缺鍵訊號 |
| 檢查 `__contains__` 是否被覆寫、或改以其他探測方式猜測 adapter 的內部行為 | 依賴實作細節而不是協定；仍不能涵蓋覆寫了 `__contains__` 並在內部吞掉例外的物件，不是可驗證的保證 |

## 4. 對 #26 的要求

**#26 的行為不需要修改**：目前的 `_lookup` 經 `_call` 求 `in`、為真時讀 `[]`，與第 3 節第 2 項一致。需要補上證據與紀錄，讓 C-26-9 與 CL-RTE-1 的這一部分可以被 R2 判定。可以修改的檔案依 FA ruling 第 3.3 節的封閉清單：`src/moto_copilot/routes/coverage.py`、`tests/test_routes_coverage.py`、`docs/governance/records/worklog/issue-26.md`；`routes/__init__.py` 不修改。

- **R-26-8（測試）。** 合成的 regression，固定 CL-RTE-3 第 2 項的四個分支：(a) 繼承 `Mapping`、沒有覆寫 `__contains__`，列出的鍵的 `__getitem__` 拋出含合成值的 `KeyError` → 結果是 `null`，回傳的計數與 `n_samples` 和空 mapping 的缺鍵對照相同，沒有任何例外向外；(b) 同 (a) 但拋出 `class KeyCoverage(CoverageError, KeyError)` → 同樣是 `null`；(c) 覆寫 `__contains__` 使它拋出含合成值的 `ValueError` → `CoverageError`，原因與 `tracks` 查鍵階段的固定原因相同，值與兩個 chain 欄位依 cycle 2 的既有斷言（`assert_clean_coverage_error` 與 R1 第 2.3 節的外層 `except` 對照）；(d) `__contains__` 回傳 True 而 `__getitem__` 拋出 `KeyError`（與 `KeyCoverage`）→ `CoverageError`，同一固定原因，不是 `null`。四例都放在一般呼叫與外層 `except` 中各執行一次。
- **R-26-9（說明，可選）。** 若修改 `coverage.py` 的說明文字，只可寫明「有沒有提供軌跡以 `trip_id in tracks` 的結果為準；呼叫者 mapping 內部處理掉的例外不可觀察（CL-RTE-3）」；不改變行為。說明文字的修改不是必要的。
- **R-26-10（紀錄）。** Worklog：C-26-9 標為「已裁決（CL-RTE-3）」，引用本 record；E-2 加入 R-26-8 的測試對照；E-1 的 pytest 完整輸出在 cycle 2 的最終 subject 上重跑。

**與 cycle 2 的關係。** 本 record 不是新的 finding，也不改變 R1-26-01 的 root cause；R-26-8～R-26-10 併入同一個 cycle 2 的 correction，與 R1 第 2.3 節的 required fix 一起交付，再依 FA ruling 派 cycle 2 R2。FA ruling 的 progress limit 照原文適用（R1-26-01 的 root cause 在 cycle 2 R2 後仍未解時不得以 rework 授權 cycle 3）；本 record 的要求不延長、不重設它。R-26-8～R-26-10 都在封閉清單內，不需要分支 (b)。

## 5. 對其他 work items 與 evidence 的影響

| 對象 | 影響 | Owner |
| --- | --- | --- |
| #26（RTE-3） | R-26-8～R-26-10；行為不變 | Orchestrator；Executor |
| #25（RTE-2） | 派工或審查 pack 加入本 record：FP-1、WP-1 的缺欄位是錯誤；呼叫者協定內部已處理的例外不要求觀察（CL-RTE-3 第 1、3 項）。若 #25 已在進行，Executor 在 self-verification 中確認與本列一致，不另增 AC | Orchestrator；Executor |
| #27（RTE-4） | 同上：配速表表頭的缺鍵是 RI-3 的錯誤（CS-3）。整合測試不需要新增案例 | Orchestrator；Executor |
| #24（RTE-1） | 不受影響（輸入是 `get_route` 的回傳值，SG-1） | — |
| SPEC-RTE SIA | pack 加入本 record；SRTE-AC3、SRTE-AC5 對呼叫者協定的核對依 CL-RTE-3，不把「偵測協定內部吞掉的失敗」列為要求 | Orchestrator；SIA reviewer |
| E1 | 沒有影響；`experiments/e1_lite/` 不修改 | — |
| `derivation-spec-rte.md` | 第 13 節末追加 CL-RTE-3 一列；既有文字不改 | 本 DA |

## 6. 是否改變 accepted 語義、boundary、是否需要 acceptor

**不改變 accepted 語義**：CL-RTE-3 寫明 CL-RTE-1、RS-2 對呼叫者協定的觀察範圍，RS-2 的 `null` 分支、CL-RTE-1 的轉換與 DD-RTE-3 的保證都不變（治理 §5.3 第 2 類）。**在 OC-1 boundary 內。不需要 acceptor。**

## 7. 執行紀錄

讀過：`audit/issue-26-c2-r1.md` 第 1～3 節；`ruling-20261119-issue26-c1.md` 中封閉檔案清單、分支 (b)／(c) 與 progress limit 的段落；`derivation-spec-rte.md` 第 13 節（CL-RTE-1、CL-RTE-2）；`src/moto_copilot/routes/coverage.py` 第 200～300 行與 `_lookup` 的呼叫點（第 394 行）。執行：`git rev-parse HEAD`（`8756914`）。沒有執行任何程式或測試。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試或其他 records（`derivation-spec-rte.md` 只在第 13 節末追加一列）；沒有派工任何 subagent。

Decision: Q-DA-26-3——E-DA 不成立（D2：CL-RTE-1 沒有就協定內部已處理的例外作過決定，沒有被爭議；D1：觀察呼叫者協定內部吞掉的例外沒有可實作的版本）；CL-RTE-3：`routes` 只對呼叫者協定向它呈現的結果與例外負責，`trip_id in tracks` 為 False 即 RS-2 的「沒有提供軌跡」（`null`），為 True 後讀取 `tracks[trip_id]` 拋出的任何 `Exception`（含 `KeyError` 及兼具 `CoverageError` 的子類別）是錯誤，求 `in` 拋出的例外是錯誤，不加 `KeyError` 排除；RTE-2／RTE-4 的缺欄位依各自條文是錯誤、不是 `null`；#26 行為不改，測試與紀錄要補（R-26-8～R-26-10，封閉清單內，併入 cycle 2，不影響 progress limit）；#25、#27 的 pack 加入本 record；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。
