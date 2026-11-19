# Decision record — #25 的 Q-DA-25-01（AC(8)「任何一座沿線站不同」與 RC-3／RC-4 的關係）與 C-25-3（`builder` 的值；CL-RTE-5）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261120-issue25-qda`（v1） |
| 日期 | 2026-11-20 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；與寫定 SPEC-RTE RC-1～RC-4 與 RTE-2 AC 的是同一 DA。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第三個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261118-oc1-run3.md`（事件 95、96；HEAD `9441436`） |
| Work item | Issue #25（RTE-2，`src/moto_copilot/routes/checkpoints.py`），cycle 1 |
| 觸發的紀錄 | `docs/governance/records/audit/issue-25-c1-r1.md`（Codex R1，`Verdict: PASS`，沒有 implementation finding）第 3 節的 routing signal Q-DA-25-01，與第 8 節 C-25-2、C-25-3 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 依據的條文 | 治理 §1.2、§2.4、§2.5、§4.2、§5.3；Bindings m3 第 3.2 節（E-DA）、第 7 節（record-only paths）；orch-default v2.2 §7（P6）；`derivation-spec-rte.md` RC-1～RC-4、FP-1～FP-6、§6.2 AC(8)、§9.2 TI-RTE-SRC-1、TI-RTE-E2-1、§13 CL-RTE-1～CL-RTE-4 |

## 1. 問題

- **Q-DA-25-01。** §6.2 AC(8)：「`category_scheme`、`station_snapshot_version` 或任何一座沿線站不同時值不同」。RC-3 的雜湊範圍是 `{"builder", "route"（去掉 catalog_version）, "route_segments", "checkpoints", "station_snapshot_version"}`，不含加油站的原始輸入（座標、`on_freeway`）。R1 的探測 A4：同一座站沿線移動 10 m、仍對到同一個邊界，`station_ref`、`name`、`station_snapshot_version` 不變時，`checkpoints` 與 `catalog_version` 完全相同。R1 不把 AC(8) 的廣義文字無條件記為 PASS，請 DA 寫定「站不同」的適用範圍與 RC-3／RC-4 的關係。
- **C-25-3。** RC-3 寫 `"builder": "rte-1"`，Executor 依字面實作；R1 判沒有 implementation defect，但指出日後更改會改變所有 `catalog_version`。請在 RTE-4（#27）與 E2 使用路線目錄之前寫明是否維持。

## 2. E-DA 判定：不成立

- **(D2) 不成立。** 先前的決定是 RC-3（雜湊範圍、「相同的輸入得到相同的版本；分級門檻、檢查點或加油站快照的版本任何一項不同，版本不同」）與 AC(8)。R1 確認 RC-3 的實作與它明列的性質都成立（A3 獨立重算），也明寫「若指生成的 checkpoint 內容不同，現實作符合」。R1 指出的是 AC(8) 一個詞的歧義，不是以證據推翻 RC-3 或 AC(8)；兩者在 RC-3 自己的文字下沒有衝突。這與 Q-DA-26-1 不同：那裡的 AC 句子（「相同時是 100」「反向後相同」）是無條件的，而且所依據的 S42 是 acceptor 的裁決，RS-3～RS-5 對它不能成立；這裡 AC(8) 的文字容許一個與 RC-3 一致的讀法。
- **(D1) 不成立。** 候選有三種：(A)「站不同」指使生成的路線目錄紀錄不同的差異；(B) 要求站的原始座標變動時呼叫者必須更換 `station_snapshot_version`；(C) 把站的原始輸入加入 RC-3 的範圍。證據足以裁決：RC-3 自己寫明依據是「以內容決定版本，與 `snapshot_id` 的做法一致」，而且它列舉的性質是「檢查點……不同」；`catalog_version` 識別的是路線目錄的內容（ETA 表頭追回的是路線目錄，`DESIGN.md` §5 來源追溯列）。(C) 會讓內容完全相同的兩份路線目錄有不同的版本，與 RC-3 的依據相反；(B) 是對 G-SRC 快照版本的要求，`routes` 無法驗證，放在 #25 的 AC 中不能驗收。只有 (A) 與 RC-3 的文字和依據一致。三者的後果也不實質不同：站的座標與營業時間經 `station_ref` 與 `station_snapshot_version` 追溯到加油站快照（RC-4），不依賴 `catalog_version`。

## 3. 裁決（CL-RTE-5）

1. **AC(8)「任何一座沿線站不同」的範圍。** 指使 RC-3 範圍內的路線目錄紀錄不同的加油站差異：某座站在某個 leg 上是否建立 `fuel_station` 檢查點（含因 FP-2 的 `on_freeway`、FP-3 的 200 m 而改變）、它的 `after_seg_count`、`station_ref`、`name`，以及因此改變的順序與編號（CN-\*）。加上 RC-3 列出的 `category_scheme`（經路線紀錄與路段類別）與 `station_snapshot_version`。站的原始輸入（座標、`on_freeway`）只要沒有使任何路線目錄紀錄不同，`catalog_version` 就不變——**這是 RC-3 的設計，不是缺陷**：版本由內容決定。R1 的 A4 正是這種情形，符合 AC(8)。
2. **RC-3 不改。** 雜湊範圍維持 RC-3 的列舉，不加入站的原始輸入。
3. **RC-4 與加油站快照的追溯。** 站的座標、營業時間等加油站資料，以檢查點的 `station_ref` 與 `station_snapshot_version` 追溯到加油站快照；`catalog_version` 不承擔這項追溯。「快照內容不同時 `station_snapshot_version` 必須不同」是對加油站快照版本的要求，由 G-SRC 定義並保證（併入 TI-RTE-SRC-1）；`routes` 不檢查、也無法檢查版本字串與快照內容的對應，它**不是** #25 或 RTE-4 的 AC。
4. **C-25-3：`builder` 維持 `"rte-1"`。** `"rte-1"` 識別的是 SPEC-RTE v1 的路線目錄建立規則（SG、RC、FP、WP、CN），不是 Ticket 的名稱；RTE-2 依字面實作是正確的。CL-RTE-1～CL-RTE-5 都不改變路線目錄紀錄的內容，不需要更換。之後只有在 SPEC-RTE 的修訂使同一組輸入產生不同的路線目錄紀錄、或使相同的紀錄代表不同的意思時，才由 DA 以 decision record 更換這個值（例如 `"rte-2"`），並在同一份 record 寫明對已產生或已凍結的路線目錄（E2 的凍結清單、TI-RTE-E2-1）與依賴 `catalog_version` 的 ETA 表頭的影響。Executor 與 Reviewer 不得自行更改。
5. **不是新的 requirement。** RC-3、RC-4、AC(8) 的文字不改；本列寫明它們的適用範圍，屬治理 §5.3 第 2 類。

## 4. 對 #25 的處置

- **程式與測試不需要修改。** 既有的版本測試已涵蓋第 3 節第 1 項的範圍（R1 §6 對 AC(8)、RC-3 的列：格式與範圍雜湊、重複一致、`category_scheme`／`station_snapshot_version`／沿線站的增減、名稱、代號、對到另一個邊界時各異、站的排列不影響、沒有建立檢查點的站不在範圍內）；R1 的探測 A4 是第 3 節第 1 項「不變」一側的證據。本 record 沒有新的契約要求，不授權、也不需要任何 correction 或新的 cycle。#25 的結案由 Orchestrator 依 orch-default §7 判定；本 record 滿足 P6 對 Q-DA-25-01 的要求。
- **R-25-2（紀錄，record-only）。** `docs/governance/records/worklog/issue-25.md`（Bindings 第 7 節的 record-only path，不改變受審 subject 的 identity）：引用本 record 與 CL-RTE-5；Q-DA-25-01 標為「已裁決（CL-RTE-5）」；C-25-2 標為「依 CL-RTE-5 第 1～3 項處置」、C-25-3 標為「依 CL-RTE-5 第 4 項維持 `rte-1`」；E-2 的 AC(8) 一列寫明範圍依 CL-RTE-5，引用既有的版本測試與 R1 的 A4。只改 worklog；`checkpoints.py`、測試與其他檔案不改。

## 5. 對其他 work items 與 evidence 的影響

| 對象 | 影響 | Owner |
| --- | --- | --- |
| #25（RTE-2） | R-25-2（worklog，record-only）；程式、測試不改 | Orchestrator；Executor（record-only） |
| #27（RTE-4） | pack 加入本 record：RI-2 重建的 `catalog_version` 因 `category_scheme` 與路段類別改變而不同（RTE-4 AC(2)）；整合測試不得斷言站的原始座標變動（沒有改變檢查點時）會改變 `catalog_version`；`builder` 是 `"rte-1"`，RTE-4 不得更改 | Orchestrator；Executor；Reviewer |
| SPEC-RTE SIA | pack 加入本 record；SRTE-AC 對 `catalog_version` 的核對依 CL-RTE-5（以路線目錄的內容為準，`builder` 是 `"rte-1"`） | Orchestrator；SIA reviewer |
| G-SRC | TI-RTE-SRC-1 加入：快照內容不同時 `station_snapshot_version` 必須不同（CL-RTE-5 第 3 項） | DA（G-SRC derivation） |
| G-E2 | TI-RTE-E2-1 加入：凍結的路線目錄以 `catalog_version` 識別內容，`builder` 的更換規則依 CL-RTE-5 第 4 項 | DA（G-E2 derivation） |
| #24、#26、E1 | 不受影響 | — |
| `derivation-spec-rte.md` | 第 13 節末追加 CL-RTE-5 一列；既有文字不改 | 本 DA |

## 6. 是否改變 accepted 語義、boundary、是否需要 acceptor

**不改變 accepted 語義**：CL-RTE-5 寫明 AC(8) 的範圍與 RC-3、RC-4 的關係，RC-3 的雜湊範圍與 `builder` 的值不變（治理 §5.3 第 2 類）；它們都是 Design Authority 的 derived contract 設計，不是 acceptor 核准的內容。**在 OC-1 boundary 內。不需要 acceptor。**

## 7. 執行紀錄

讀過：`audit/issue-25-c1-r1.md` 第 2、3、8 節與第 5、6 節中 A3、A4、AC(8) 的列；`derivation-spec-rte.md` RC-3、RC-4、§6.2 AC(8)、§9.2、§13；`tests/test_routes_checkpoints.py` 中 AC(8) 與 RC-3 的測試名稱（`grep`）。執行：`git rev-parse HEAD`（`9441436`）。沒有執行任何程式或測試。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有讀 `.env` 或任何憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路請求；沒有修改程式、測試或其他 records（`derivation-spec-rte.md` 只在第 13 節末追加一列）；沒有派工任何 subagent。

Decision: Q-DA-25-01——E-DA 不成立（D2：R1 確認 RC-3 與它明列的性質成立，指出的是 AC(8) 一個詞的歧義，不是推翻；D1：只有「以路線目錄的內容為準」與 RC-3 的文字和依據一致）；CL-RTE-5：AC(8) 的「站不同」指使 RC-3 範圍內的路線目錄紀錄不同的差異，站的原始座標沒有改變任何紀錄時 `catalog_version` 不變，這是 RC-3 的設計；RC-3 不改；站資料以 `station_ref` 與 `station_snapshot_version` 追溯，快照內容不同時版本必須不同是 G-SRC 的要求（TI-RTE-SRC-1），不是 #25 的 AC。C-25-3——`builder` 維持 `"rte-1"`，只有 SPEC-RTE 修訂改變路線目錄紀錄的內容或意義時才由 DA 以 decision record 更換並寫明影響。#25 程式與測試不改，只更新 worklog（R-25-2，record-only），不授權新 cycle；#27、SIA、G-SRC、G-E2 的 pack 或 tracked items 加入本 record；在 OC-1 boundary 內，不改變 accepted 語義，不需要 acceptor。
