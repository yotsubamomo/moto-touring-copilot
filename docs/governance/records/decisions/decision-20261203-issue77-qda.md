# Decision record — Issue #77（KB-1）的 DA concerns C-1（重疊字串的計分）與 C-2（控制字元的欄位範圍）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261203-issue77-qda`（v1） |
| 日期 | 2026-12-03 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 327；branch `oc1-run7-e2`，HEAD `492c00e`） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；AB-9、AB-10 |
| 受影響的 Spec | SPEC-KB v1（`derivation-spec-kb.md`，`db9c793`）：DD-KB-2、DD-KB-3、§6.1（KB-1）、§7（W-KB-CONTENT、W-KB-VOCAB） |
| 讀過的證據 | worklog `docs/governance/records/worklog/issue-77.md`（`492c00e`）第 6、7、10 節（D-5、D-6、D-8；C-1～C-4）；實作 `ade7051` 的 `src/moto_copilot/kb/store.py`（`_has_control`、`_check_title`、`_check_locator`、`_check_excerpt`、`KbSource`、`KbEntry`、`KbExcerpt`、`search`）、`src/moto_copilot/kb/vocabulary.py`（`VocabularySource`、`_vocabulary`）；`tests/test_kb_store.py` 的 `test_ac3_a_string_in_both_tags_and_road_names_counts_twice`；`src/moto_copilot/plan/schema.py` 的 `TEXT`、`CITATION`（不限制控制字元）；`app/mtc_app/results.py` 的 `md`（標點跳脫、換行改為空白）與出處的顯示（`title`、`locator`）；`src/moto_copilot/validator/`（結果端沒有控制字元的規則） |
| **結論** | **C-1：現行實作在契約內，維持**（字面讀法：依清單元素計數，重疊算 2），以 CL-KB-1 寫定。**C-2：現行實作在契約內，維持**；不在 KB-1 加新的拒絕規則，改以 L1、L2 的內容核對處理（CL-KB-2）。**KB-1 不需要 targeted correction**；R1 的 subject 仍是 `ade7051`，範圍不變，只多兩條 clarification 作為核對依據。KB-2 不因本 record 改變。不改變 accepted 語義；不需要 acceptor；沒有 escalation |

## 1. C-1：同一字串同時在 `tags` 與 `road_names` 時的分數

**判定：現行實作（D-6，算 2）在契約內，維持。**

1. DD-KB-3 的文字是「`tags` 與 `road_names` 中與 `terms` 完全相同的字串數」。`tags` 與 `road_names` 是兩個清單；「字串數」數的是兩個清單中符合的**元素**。同一個字串分別是兩個清單的元素時，是兩個元素，算 2。集合聯集（算 1）需要先把兩個清單合併去重，契約沒有寫這一步。Executor 的讀法是字面讀法，不是較寬或較窄的擴張。
2. 兩種讀法只在一個字串同時是合法的 tag（`^[A-Za-z0-9_]{1,64}$`）與道路名稱時才有差別。DD-KB-5 的道路名稱是路線摘要中的公路名稱（中文），tag 只能是 ASCII；L1 的內容依 §7 只用 `query_terms` 能產生的關鍵字作 tag。兩種讀法在本專題的內容上結果相同，所以不值得為它修改程式或測試。
3. 為了讓 L1 的結果不依賴這個讀法，CL-KB-2 第 3 點要求 L1 的內容核對同時確認沒有重疊（一行核對，不是新的載入規則）。

## 2. C-2：控制字元的規則只在 `title`、`excerpt`

**判定：現行實作（D-5）在契約內，維持；DD-KB-2 不加新的拒絕規則。**

1. DD-KB-2 只對 `title`、`excerpt` 寫了「沒有控制字元」；`locator`、`publisher`、`road_names`、DD-KB-4 的 `sources.name` 只寫了長度、非空或前綴。Executor 沒有在契約之外增加拒絕條件，符合 §6.1「依 DD-KB-2」。
2. 各欄位的去向（依 SPEC-KB 與現有程式）：
   - `title`、`locator`：KB-2 之後進入 PlanResult 的 Citation（DD-KB-6 (5)），由介面的 `md` 顯示（標點跳脫、換行改為空白）。`plan/schema.py` 的 `CITATION` 是 `TEXT`（`minLength: 1`），本來就不限制控制字元；結果端（`validator/`）也沒有控制字元的規則。**不送給語言模型**：DD-KB-6 (3) 送出的只有 `doc_id` 與 `excerpt`，兩者都已有控制字元的規則。
   - `road_names`：只用於與 `query_terms` 的完全比對（DD-KB-3），不輸出、不送出；含控制字元的名稱只會永遠不命中。
   - `publisher`、`sources.name`：KB-1、KB-2 都不輸出（Citation 沒有這兩個欄位）。是否在介面顯示出處的發布者或網址屬 TI-KB-CONF（SPEC-CONF）。
3. 所以控制字元在這些欄位中沒有隱私（H-2）或規則 5 的後果；最壞的情況是 L1 的作者誤把 tab 或換行寫進 `locator`，介面顯示時多一個空白或不可見字元。這是內容品質的問題，內容是人工撰寫、進 git、由 KB-1 讀回的單一檔，在 L1、L2 的核對中處理比在 KB-1 增加規則、重新開一個 Executor cycle 與 R1 更小，也不移動 12/16 之前的 KB-1 → KB-2 → L1 → SIA 的時程（`derivation-spec-kb.md` 第 10 節）。
4. 不採用的做法：(a) KB-1 的 targeted correction（`locator`、`road_names`、`publisher` 加 `Cc` 檢查）——程式改動小，但要在 R1 之前或之後多一個 cycle，而它擋下的情況已由 CL-KB-2 的內容核對涵蓋；(b) 併入 KB-2——KB-2 不得修改 `kb/store.py`（§6.0、§6.2 的檔案清單），在 KB-2 另寫一道過濾會使同一份資料有兩處規則。

## 3. Clarifications（追加在 `derivation-spec-kb.md` 第 15 節）

| ID | 對象 | Clarification（固定文字） |
| --- | --- | --- |
| CL-KB-1 | DD-KB-3；KB-1 AC(3) | 條目的分數是 `tags` 中等於某個 term 的元素數，加上 `road_names` 中等於某個 term 的元素數。同一個字串同時是 `tags` 與 `road_names` 的元素時，兩個清單各計一次（算 2）；兩個清單不先合併去重 |
| CL-KB-2 | DD-KB-2、DD-KB-4；KB-1；W-KB-CONTENT（L1）、W-KB-VOCAB（L2） | (1) 「沒有控制字元」的拒絕規則只適用於 DD-KB-2 寫明的 `title` 與 `excerpt`；`locator`、`source.publisher`、`source.url`、`road_names` 與 DD-KB-4 的 `sources[].name`、`sources[].url` 在載入時不核對控制字元，KB-1 與 KB-2 都不另加這條規則或過濾。(2) L1 的 worklog 記錄一次內容核對的結果：`kb-v1.json` 中每一個字串值（鍵名以外）都不含 Unicode 類別 `Cc` 的字元。L2 的 worklog 對 `vocabulary-v1.json` 的 `sources[].name`、`sources[].url` 記錄同樣的核對（options 的值由 `PlaceVocabulary` 核對）。核對不合格時改內容，不改載入器。(3) L1 的同一次核對另確認：沒有任何條目的 `tags` 與 `road_names` 含相同的字串 |

本節是 SPEC-KB v1 的 clarification（治理 §5.3 第 2 類），不改變 accepted 語義，SPEC-KB 的版本不變；`derivation-spec-kb.md` 第 1～14 節沒有改動。

## 4. 對進行中工作的指示

| 對象 | 指示 |
| --- | --- |
| **KB-1（#77）** | **不需要 targeted correction**；實作 `ade7051` 與它的測試不修改。worklog 的 C-1、C-2 由本 record 處置 |
| **KB-1 R1** | subject 仍是 `ade7051`；範圍與 §6.1 相同。核對的契約是 SPEC-KB v1 加上第 15 節（本 record 的 commit 之後的 `derivation-spec-kb.md`）：D-6 依 CL-KB-1 核對（`test_ac3_a_string_in_both_tags_and_road_names_counts_twice` 是對應的測試）；`locator`、`publisher`、`road_names`、`sources.name` 沒有控制字元的檢查依 CL-KB-2 (1) **不是** finding。C-4（較嚴格的讀法）照原來的安排由 R1 核對，本 record 不裁決 |
| **KB-2** | 不因本 record 改變：不另加控制字元的規則或過濾（CL-KB-2 (1)）。C-3（`dict(...)` 轉換）照 worklog 的安排寫進 KB-2 的派工，本 record 不裁決 |
| **W-KB-CONTENT（L1）、W-KB-VOCAB（L2）** | 依 CL-KB-2 (2)、(3) 在 worklog 記錄內容核對；派工時引用本節 |
| **SPEC-KB 的 SIA** | CL-KB-1、CL-KB-2 屬 SPEC-KB 的契約；SIA 以 L1、L2 的 worklog 核對 CL-KB-2 (2)、(3) |
| **SPEC-CONF（TI-KB-CONF）** | 若介面要顯示 `publisher` 或 `url`，由 SPEC-CONF 的 DA 決定顯示時的處理；本 record 不預先決定 |

## 5. 是否改變 accepted 語義；escalation

不改變：CL-KB-1 寫定 DD-KB-3 的字面讀法；CL-KB-2 確認 DD-KB-2 的既有範圍，並在 Lightweight 項目的核對中加一個內容層級的確認，不新增 requirement、AC 或 scope 到 OC-1。不需要 acceptor。**Escalation：沒有**（E-DA/D1：兩題的兩種做法在本專題的內容上後果相同或只差內容品質，現有證據足以裁決；E-DA/D2：本 DA 對這兩題沒有被推翻或爭議的先前決定）。

## 6. 受影響的 work items 與 evidence

- **Work items**：KB-1（#77）及其 R1；KB-2；W-KB-CONTENT；W-KB-VOCAB；SPEC-KB 的 SIA。
- **Evidence**：worklog `issue-77.md`（`492c00e`）的 D-5、D-6 與 C-1、C-2 維持有效；實作 commit `ade7051` 不需重做；既有的測試結果（worklog 第 8 節）不受影響。

Decision: C-1 維持現行實作——DD-KB-3 依清單元素計數，同一字串在 `tags` 與 `road_names` 各計一次（CL-KB-1）；C-2 維持現行實作——控制字元的拒絕規則只在 `title`、`excerpt`，不加到其他欄位，改由 L1、L2 的 worklog 記錄內容核對（CL-KB-2）；KB-1 不需要 targeted correction，R1 的 subject 仍是 `ade7051`、範圍不變並以第 15 節核對；KB-2 不變；不改變 accepted 語義；不需要 acceptor；沒有 escalation。
