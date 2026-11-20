# Decision record — Issue #32（VAL-3，規則 5）的 routing signals QDA-32-01～05

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue32-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），轉交 Issue #32 R1 audit 的五個 routing signals |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-VAL v1（`derivation-spec-val.md` §4.7 R5-1～R5-6）；SPEC-PLN v1（LM-10、AS-4）；之後的 G-KB、G-DOC |
| 讀過的證據 | `docs/governance/records/audit/issue-32-c1-r1.md` 第 5、6、7 節（R1 `Verdict: PASS`，commit `65bb10b`）；`docs/governance/records/worklog/issue-32.md` D-6、D-8、D-9 與 C-1～C-5；`src/moto_copilot/validator/rule5.py` 全部的樣式常數、`_road_key`、`_scan`、`check_traceability`；`tests/test_validator_rule5_val3.py` 的測試清單；`derivation-spec-val.md` §4.7、§13；`derivation-spec-con.md` TX-EXPL、DF-1～DF-7；`derivation-spec-pln.md` AS-3、AS-4、LM-10；`DESIGN.md` §2.2 NFR1、§4.2 規則 5、§8 第 22～25 行；SPEC-001 5.4、7.7、第 9 節 S20；OC-1 AB-10；`git show 97250a8 --stat` |
| **結論** | 五項都由本 DA 以 SPEC-VAL 的 clarification **收緊**規則 5（CL-VAL-2～CL-VAL-6），方向一律 fail closed：**Executor 需要修改 `rule5.py` 與它的測試**（R-32-1～R-32-7）。固定模板不受影響（AS-3 的模板在所有新規則下仍是 PASS）。這些修改使規則 5 更接近 DESIGN §4.2 已接受的「Planner 說明文字中的每個數字也都出現在工具輸出中」，**不改變 accepted 語義**，不需要 acceptor 的接受；沒有 escalation |

## 1. 共同的判斷依據

1. **規則 5 的 accepted 語義**是 DESIGN §4.2 的 PASS 條件：「計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中」，加上 SPEC-001 7.7 的檢查方法與「規則編號與 5.4 的設定值不算在內」；它支撐 NFR1 與 OC-1 AB-10。R5-1～R5-6 的樣式、順序與「沒有單位的數字不抽取」都是本 DA 在 SPEC-VAL 寫的操作定義，不是 acceptor 的裁決。
2. **規則 5 是 H-4 的關卡**（判定 3.4 第 2 項）：它決定 Planner 的自由文字能否顯示。這裡的 fail-open（不能追溯的數字被顯示）在輸出上看起來正常；fail-closed（多擋）的代價只是 Planner 的說明不顯示，固定模板照常顯示（7.7 第 2 步、AS-4）。
3. 因此，五項中任何一項的兩種讀法，凡是一種會讓不能追溯的數字或道路通過，就採用另一種；只要固定模板（AS-3，全部數值都由 DF 格式產生）仍然通過，收緊就沒有產品成本以外的後果。這是現有證據可以裁決的選擇（不構成 E-DA/D1）。
4. Reviewer 指出的行為都是 R5-\* 字面的結果，不是實作缺陷；修改的來源是本 record 的 clarification，不是 R1 的 finding。

## 2. 裁決

### 2.1 QDA-32-01：道路寫法與數值的重疊（C-1）

**維持「道路寫法的片段換成 U+FFFC」（D-6，避免 P2／P6 重複計算），但加上一條：遮蔽或替換之後，緊接著單位的 U+FFFC 是找不到來源的片段。** 現行行為讓「縣道 118 公里。」在 `road_names = [縣道118]` 時 PASS：「118 公里」被當成道路編號吞掉，這是 fail open。新規則（CL-VAL-2）同樣涵蓋 R5-2 的逐字遮蔽（「縣道118 公里」）與 QDA-32-05 的數字名稱（`[999]` 對「999 公里」）。

### 2.2 QDA-32-02：「片段的原文」（C-2）

**維持現行讀法**：片段記錄的是 R5-2 正規化（NFKC）之後的文字中、樣式比對到的那一段（全形記為半形）；不要求保留 NFKC 之前的字元或位置對應。理由：`untraceable_values` 是只進 `rule5_log` 的內部診斷（4.10、R5-5），判定與顯示都不依賴它；保留對應表沒有任何 AC 需要。CL-VAL-3 把 R5-5 的「原文」寫定為這個意思，並規定新規則產生的片段怎麼記錄。

### 2.3 QDA-32-03：道路的子字串（C-3）

**收緊為「有邊界的子字串」**（CL-VAL-4）。「子字串」的用意是讓「台9線」對到「台9線（中橫公路）」這類較長的名稱，不是讓不完整的編號通過；「縣道 11」對到「縣道118線」使文字寫出一條不在路線上的道路，違反 S20。同時讓「縣道 136 線」對到「縣道136」（縣道、市道、鄉道的「線」字是可省略的寫法，P3～P5 已把它寫成可選）。單獨的「鄉道」維持：5.4 明列它是固定樣式，有含「鄉道」的名稱時可以追溯，它沒有寫出任何特定的道路。

### 2.4 QDA-32-04：樣式之外的寫法（C-4、C-6）

**不保留現在的範圍；改為「說明文字中的每一個阿拉伯數字都必須落在可追溯的片段、遮蔽的名稱或道路寫法之內，否則找不到來源」**（CL-VAL-5），另外直接擋下格式字元與其他文字系統的數字。理由：R5-3 的「沒有單位的數字不抽取」是本 DA 的寫法，比 DESIGN 的「每個數字」寬；把剩下的數字也算進來，使 reviewer 列出的每一種寫法（格式字元拆開、其他文字系統的數字、`kM`、`Liters`、帶正負號、只比對到後綴）都不能通過，而且不需要列舉所有單位。7.7 的兩個例外（規則編號、5.4 的設定值）照原樣保留。

### 2.5 QDA-32-05：可以當遮蔽名稱的字串（C-5）

**規則 5 自己決定哪些名稱有資格遮蔽；沒有資格的名稱不使用（不是錯誤），因此掃描只會更嚴**（CL-VAL-6）。名稱的來源仍由呼叫者負責（AS-4：只有詞彙表、出發錨點、路線目錄的檢查點名稱，不含 Planner 的任何文字）；名稱的內容由產生者（G-KB、G-SRC）負責，見第 4 節。

## 3. Clarifications（追加在 `derivation-spec-val.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| **CL-VAL-2** | **緊接單位的遮蔽。** R5-2 的遮蔽與 R5-4 的替換之後、R5-3 之前：每一段連續的 U+FFFC，若後面（可隔空白）緊接單位詞——`公里`、`千米`、`km`（不分大小寫）、`公升`、`升`、`L`／`l`、`liter(s)`、`litre(s)`（不分大小寫）、`分鐘`、`分`、`min`、`mins`、`minute(s)`、`小時`、`hr`、`hrs`、`hour(s)`、`%`、`公尺`、`米`、`m`、`秒`、`天`、`點`——就是一個找不到來源的片段；英文單位詞的後面不得緊接英文字母。片段記為「U+FFFC＋其間的空白＋單位詞」 |
| **CL-VAL-3** | **片段的記錄**（R5-5）：記錄的是 NFKC 之後的文字中比對到的那一段，依出現順序；不保留 NFKC 之前的字元或位置。CL-VAL-5 (i)(ii) 的片段記為該字元的碼位（例如 `U+200B`），其他片段照文字記錄 |
| **CL-VAL-4** | **道路的比對**（取代 R5-4 最後一句）：寫法 m 與名稱 r 都去掉空白、「臺」換成「台」；由 P3、P4、P5 找到的寫法與每一個名稱，結尾的一個「線」先去掉。m 可以追溯，若且唯若某個 r 中有一處 m 的出現，它前一個字元不是 ASCII 數字（或在開頭），後一個字元不是 ASCII 數字也不是「甲乙丙丁」（或在結尾）。例：`[縣道118線]` 時「縣道 11」FAIL、「縣道 118」「縣道118線」PASS；`[縣道136]` 時「縣道 136 線」PASS；`[台9甲線]` 時「台9線」FAIL；`[台9線（中橫公路）]` 時「台9線」PASS；`[台19線]` 時「台9線」FAIL；有含「鄉道」的名稱時單獨的「鄉道」PASS |
| **CL-VAL-5** | **字元與數字的全面檢查**，依序：(i) NFKC 之後含任何 Unicode 類別 `Cf`（格式字元：U+200B、U+00AD、U+2060 等）、`Co`、`Cn` 的字元，或原文本身含 U+FFFC：找不到來源（每個字元一個片段）。(ii) 含 ASCII 0–9 以外的 `Nd` 數字（例如 `٩`、`९`）：找不到來源（每一段連續的這類數字一個片段）。(iii) **數值片段的寫法**（R5-3 的 (b)、(d)～(g) 與 CL-VAL-2 都用同一個）：`[-+−]?[0-9]+(,[0-9]{3})*(\.[0-9]+)?`，前一個字元不是 ASCII 數字、`.`、`,`；比對以寫出的字串（「−」視為「-」）與值的集合或 5.4 的設定值相等，所以「-330」「+330」「1,200」「1.30」只要不在集合中就是 FAIL。(iv) **單位的寫法**：公里＝`公里`、`千米`、`km`（不分大小寫）；公升＝`公升`、`升`、`L`、`l`、`liter(s)`、`litre(s)`（不分大小寫）；分鐘＝`分鐘`、`分`（後面不是「鐘」）、`min`、`mins`、`minute(s)`；百分比＝`%`；公尺＝`公尺`、`米`、`m`、`meter(s)`、`metre(s)`；英文單位詞後面不得緊接英文字母；小時的英文寫法（`hr`、`hrs`、`hour(s)`、`h`）與中文同屬「永遠找不到來源」。(v) **剩下的數字**：R5-3 與 CL-VAL-2 都跑完之後，文字中每一段剩下的 ASCII 數字（含它前面的正負號與小數）都是找不到來源的片段，只有兩個例外：「規則」（可隔空白）後面的 1～5（規則編號），以及 5.4 的設定值以沒有單位的形式出現的 `0.20`（預設的餘裕係數）。沒有單位的其他數字（序號、次數）都是 FAIL。中文數字不加單位（例如「三個加油站」）不在檢查範圍內，R5-6 的說明改寫為這個範圍 |
| **CL-VAL-6** | **遮蔽名稱的資格**（R5-2）：`road_names` 與 `mask_names` 的每一個名稱，NFKC 並去掉前後空白之後，只有在長度至少 2，而且去掉其中所有的 ASCII 數字、空白、標點與 CL-VAL-2 的單位詞之後仍至少剩一個字母（Unicode 類別 `L*`，含漢字）時，才用來遮蔽；其他名稱不使用，也不是錯誤。名稱只能由呼叫者依 SPEC-PLN AS-4 提供 |

**順序**（取代 R5-2～R5-4 之間的順序說明）：NFKC → CL-VAL-5 (i)(ii) → CL-VAL-6 的遮蔽 → R5-4（CL-VAL-4 的比對）→ CL-VAL-2 → R5-3 的 (a)～(g)（以 CL-VAL-5 (iii)(iv) 的寫法）→ CL-VAL-5 (v)。每一步比對到的片段照舊換成 U+FFFC。結果：沒有任何找不到來源的片段時 PASS，否則 FAIL（R5-5 不變）。

## 4. 必要的 deltas

### 4.1 #32（VAL-3）的修改（Executor）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-32-1 | 依第 3 節的順序實作 CL-VAL-2～CL-VAL-6；常數（樣式、單位詞、例外）放在模組層級，名稱可讀；不改變 R5-1 的值的集合與 DF 格式，不改 `rule5_result`、`rule5_attempt` 的欄位 | `src/moto_copilot/validator/rule5.py` |
| R-32-2 | 模組說明改寫：步驟與順序；R5-6 改為「說明中的每一個 ASCII 數字都要落在可追溯的片段、合格的遮蔽名稱或道路寫法之內；不檢查不加單位的中文數字與以文字寫出的數；這是樣式比對，不宣稱能找出說明中的所有錯誤」 | 同上 |
| R-32-3 | 測試：reviewer 在 audit record 第 5 節列出的每一個探測各一個案例，結果都是 FAIL——「縣道 118 公里。」（`[縣道118]`，兩種寫法）、「經縣道 11。」（`[縣道118線]`）、`999​公里`、`999­公里`、`999⁠公里`、`999￼公里`、`٩٩٩ 公里`、`९९९ 公里`、`999 kM`、`999 Liters`（值不在集合中時）、`-330 分鐘`／`-12.3 公里`／`-7.4 公升`（來源是正值時）、`1.30 天`、masks 為 `[ ]`、`[公里]`、`[%]`、`[L]`、`[999]` 時的對應文字；以及反向的 PASS 案例：`[縣道136]` 對「縣道 136 線」、`12.3 km`／`12.3 KM`（12.3 在集合中）、「規則 4」、`0.20`、有含「鄉道」的名稱時單獨的「鄉道」、名稱「台9線加油站」在 `mask_names` 中 | `tests/test_validator_rule5_val3.py` |
| R-32-4 | 測試：以 SPEC-CON 的 TX-EXPL S1～S5（S2a 與 S2b、S3 與 S3r、有與沒有 S4、S5）與 DF 格式，以合成候選與路線摘要組成的固定模板，在新規則下全部 PASS（固定模板不得因收緊而失敗） | 同上 |
| R-32-5 | 測試：既有的 PASS 案例中，凡是含有沒有單位的數字而依 CL-VAL-5 (v) 應變為 FAIL 的，改為斷言 FAIL，並在 worklog 逐一列出改動的斷言與理由；不得刪除案例 | 同上 |
| R-32-6 | worklog：C-1～C-5 的處置改為引用本 record；D-6、D-8 依 CL-VAL-2、CL-VAL-3 更新 | `docs/governance/records/worklog/issue-32.md` |
| R-32-7 | 範圍：只改上列三個檔；不改 `plan/`、其他 `validator/` 模組或既有的其他測試；FM-6 不觸及 | — |

修改之後依治理需要一次 independent review（H-4；修改發生在 R1 之後）。循環的形式（R2 或新的 cycle）由 Orchestrator 依 orch-default 決定；本 record 不另加審查。

### 4.2 之後的 Tickets 與 gaps

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-32-PLN5-1 | PLN-5（LM-10） | EXPLAIN 的提示必須要求：所有數字以輸入中給的字串原樣寫出（時間 HH:MM、分鐘、公里、百分比照輸入的格式；ASCII 數字；不加正負號、不加千分位）；不寫輸入沒有的數字，包括序號與次數；道路名稱只照 `road_names` 原樣寫出；不使用零寬字元或其他文字系統的數字。提示的效果沒有以真實 API 驗證（W-PLN-LIVE） |
| R-32-PLN6-1 | PLN-6（AS-3、AS-4） | 固定模板只使用 TX-EXPL 與 DF；`mask_names` 只來自詞彙表的名稱與別名、出發錨點的名稱與路線目錄檢查點的名稱，不含 Planner 的任何文字；`untraceable_values` 不顯示、不送出；整合測試包含一個因 CL-VAL-5 (v) 被拒絕的 Planner 文字（`rejected`，模板照常顯示） |
| R-32-KB-1 | G-KB 的 derivation | 詞彙表的名稱與別名必須符合 CL-VAL-6 的資格，而且不得含「ASCII 數字＋CL-VAL-2 的單位詞」；由 G-KB 的資料檢查在建立詞彙表時保證，不合格時詞彙表的建立失敗 |
| R-32-SRC-1 | G-SRC 的 derivation | 加油站名稱（`station_ref` 對應的 `name`）同上；不合格的名稱以 `null` 處理或使建立失敗，由 G-SRC 決定並寫明 |
| R-32-DOC-1 | G-DOC | `DESIGN.md` §12 與規則 5 的說明寫明：規則 5 是樣式比對，涵蓋 ASCII 數字、列出的單位與道路寫法；不檢查不加單位的中文數字與以文字寫出的數；不得寫成「說明中的所有數字都已驗證」 |

## 5. 是否改變 accepted 語義；OC-1 的主張；escalation

**否。**
- CL-VAL-2～CL-VAL-6 只修改本 DA 在 SPEC-VAL 寫的操作定義，方向都是 fail closed；規則 5 的 PASS 條件（DESIGN §4.2）、7.7 的方法、兩個例外、固定模板優先與「沒通過就不顯示、不重新產生」都不變。CL-VAL-5 (v) 使實作更接近 DESIGN 的「每個數字」，不是放寬。
- **OC-1 的主張（AB-10 NFR1）**：NFR1 的主要保證來自設計——計畫的數值由主程式從工具輸出填入，顯示的固定模板只由結構化欄位組成；規則 5 是 Planner 附加文字的關卡。收緊之後，Planner 文字中剩下不檢查的只有不加單位的中文數字與以文字寫出的數（R-32-DOC-1 要如實寫出）。這不需要改變 OC-1 的任何條文，所以**不需要 acceptor**；acceptor 只供知悉（例如 Planner 的說明會更常被拒絕而只顯示固定模板）。若 acceptor 要求連中文數字也檢查，那是之後的 SPEC-VAL 修訂，不是 OC-1 的變更。
- **Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（E-DA/D1：每一項的兩種讀法中只有一種不會 fail open，而且固定模板不受影響，現有證據可以裁決；E-DA/D2：本 DA 的先前決定沒有被 FA ruling 或 finding 推翻或爭議，reviewer 只提出 routing signals，本 record 由本 DA 自己收緊）。

## 6. 受影響的 work items 與 evidence

- **#32**：R1 `PASS` 的結論（沒有 implementation finding）不變；本 record 要求依 R-32-1～R-32-7 修改，修改後的審查依第 4.1 節。Ticket completion 的 P6 引用本 record。
- **VAL-1（#30）、VAL-2**：不受影響。
- **SPEC-VAL 的 SIA**：核對 CL-VAL-1～CL-VAL-6。
- **PLN-5、PLN-6、G-KB、G-SRC、G-DOC**：第 4.2 節。

## 7. 執行紀錄

只讀了「讀過的證據」列的檔案與 `git show 97250a8 --stat`；搜尋都限定在上列路徑。沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (QDA-32-01～05): 規則 5 以 CL-VAL-2～CL-VAL-6 收緊（緊接單位的遮蔽是 FAIL；片段記錄 NFKC 後的文字；道路比對加邊界；格式字元與其他文字系統的數字直接 FAIL，帶正負號、千分位與小數的完整寫法，剩下的每一個 ASCII 數字除規則編號與 `0.20` 外都要有來源；遮蔽名稱要有資格）。Executor 修改 `rule5.py`、其測試與 worklog（R-32-1～R-32-7）；固定模板不受影響；不改變 accepted 語義；不需要 acceptor；沒有 escalation。

## 8. 追加裁決：BLOCKED-32-1、C-11、C-14 與 C-12、C-13（2026-11-21）

| 欄位 | 內容 |
| --- | --- |
| 來源 | `docs/governance/records/worklog/issue-32.md` 第 13 節（13.6 的 BLOCKED-32-1；C-11～C-14），修改 commit `c7a79ac`（`rule5.py`、`tests/test_validator_rule5_val3.py`，pytest `7433 passed`），worklog commit `24d2ce7`；`src/moto_copilot/plan/texts.py` 的 `checkpoint_label`、`TX_CPLABEL_FUEL_STATION_SUFFIX`、TX-EXPL S1～S5；`derivation-spec-pln.md` AS-3、AS-4 |
| 決定者 | Design Authority（以 `gov-design-authority` 續派；binding 由派工者核對） |

**本 DA 的錯誤。** 第 5 節與 R-32-4 寫「固定模板不受影響」，但本 DA 在寫 CL-VAL-5 (v) 時沒有核對 TX-CPLABEL 對沒有名稱的加油站產生的「加油站（{checkpoint_id}）」，也沒有考慮沒有字母的道路名稱。Executor 依字面實作並停下來是正確的。下列裁決恢復「固定模板在規則 5 下一律 PASS」，方式是讓規則 5 認得**它自己核對的結構中**的值，不放寬對 Planner 文字的檢查，也不修改已結案的 CON-1。

### 8.1 BLOCKED-32-1：採用 (a) 的變體

**裁決（CL-VAL-7）。** 規則 5 在 R5-2 的遮蔽中，自動加入它核對的兩個結構中的**識別碼**：候選 `fuel_plan.checkpoints[]` 的每一個 `checkpoint_id`，以及路線摘要的 `route_id`、`snapshot_id`、`turnaround_checkpoint_id`（非 `null` 時）。它們與名稱一起依長度由長到短逐字遮蔽，**不經 CL-VAL-6 的資格檢查**。不在這兩個結構中的識別碼（例如文字中出現別條路線的 `RS-…-CP09`）不遮蔽，它的數字依 CL-VAL-5 (v) 仍是 FAIL。

**理由。** 規則 5 的來源是推薦候選與路線摘要（R5-1、7.7）；這些識別碼就是那兩個結構的欄位，寫出它們就是寫出結構化的值，可以追溯。這與 R5-1 的值集合同一個原則，只是以遮蔽表示（識別碼不是時間、距離或機率，不需要格式比對）。

**不採用的選項。** (b) 把責任推給呼叫者，而規則 5 自己就有這些值；呼叫者漏放時固定模板仍會失敗。(c) 修改 TX-CPLABEL 或 AS-3 會重開已結案的 CON-1（#28），而且「沒有名稱的加油站以檢查點代號指名」是已接受的 TX-CPLABEL（SPEC-CON 第 4.4 節），沒有改它的理由。(d) 讓固定模板失敗，違反第 1 節第 3 點與 7.7 第 3 步的前提（固定模板是一定能顯示的部分）。

### 8.2 C-11：道路名稱不經資格檢查

**裁決（CL-VAL-8）。** CL-VAL-6 的資格只適用於呼叫者提供的 `mask_names`；`route_summary.road_names` 是規則 5 自己核對的結構，**它的每一個非空名稱（去掉前後空白後）都遮蔽**，不論是否有字母。理由同 8.1：S3r 中的道路名稱取自 `road_names`，可以追溯。安全性：遮蔽一個沒有字母的名稱（例如「61」）之後，文字中「61 分鐘」會成為「U+FFFC 分鐘」，依 CL-VAL-2 仍是 FAIL；不加單位的「61」可以追溯到 `road_names`，這是正確的結果。路線引擎的名稱因此**不需要**另外的資格保證；真實引擎的輸出仍 NOT VERIFIED（SPEC-R1 NV-1）。R-32-KB-1、R-32-SRC-1 維持（它們管的是 `mask_names` 的來源）。

### 8.3 C-14：全形逗號之後的數字

**裁決（CL-VAL-9，取代 CL-VAL-5 (iii) 中「前一個字元不是 ASCII 數字、`.`、`,`」）。** 數值片段的開頭不得緊接在 ASCII 數字之後，也不得緊接在「前面是 ASCII 數字的 `.` 或 `,`」之後。所以「，12 公里」（NFKC 後是「,12 公里」）的「12 公里」是數值片段；「1,200 公里」「1.30 天」仍是一個完整的片段（`1,200`、`1.30`），依集合比對而 FAIL。固定模板目前不會產生這種寫法（數字前面都有空白，數字之前的「，」「、」「：」後面接的是文字或名稱），但這是錯誤的抽取，不應讓 Planner 的正確文字因標點而被拒絕，所以一併修正；方向不放寬（片段仍要在集合中）。

### 8.4 C-12、C-13

- **C-12（同一個位置記兩個片段）**：在契約內。結果都是 FAIL，只影響內部的 `rule5_log`；不要求去重。
- **C-13（D-21、D-23、D-24 的三項解讀）**：在契約內，接受；都只影響片段的內容或使檢查更嚴。

### 8.5 對 #32 的要求（Executor；與 R-32-1～R-32-7 同一次修改）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-32-8 | 實作 CL-VAL-7：從候選與路線摘要取出列出的識別碼（各自先經既有的欄位核對：`checkpoint_id` 符合 `CHECKPOINT_ID_PATTERN`，`route_id`、`snapshot_id` 符合各自的樣式，不合格是固定訊息的 ValueError），與名稱一起遮蔽，不經 CL-VAL-6 | `src/moto_copilot/validator/rule5.py` |
| R-32-9 | 實作 CL-VAL-8：CL-VAL-6 只用在 `mask_names`；`road_names` 的非空名稱一律遮蔽 | 同上 |
| R-32-10 | 實作 CL-VAL-9 | 同上 |
| R-32-11 | 公開 CL-VAL-6 的判斷式 `is_mask_eligible(name) -> bool`，在 `validator/__init__.py` 的延後載入表與 `__all__` 中增加這一個名稱（只增加；延後載入的行為不變，E-9 的測試照舊通過） | `rule5.py`、`src/moto_copilot/validator/__init__.py` |
| R-32-12 | 測試：`test_blocked_32_1_…` 與 `test_ac1_every_tested_template_shape_passes` 中的 12 個組合改為斷言 PASS（在 worklog 寫明改回的理由是本節）；R-32-4 的列舉加入「沒有名稱的計畫加油站」與沒有字母的道路名稱（例如 `61`）兩個維度，全部 PASS；反例：文字中出現不在兩個結構中的檢查點代號 → FAIL；`road_names = ["61"]` 時「61 分鐘」→ FAIL；「，12.3 公里」（12.3 在集合中）→ PASS，「，12 公里」（不在集合中）→ FAIL；「1,200 公里」「1.30 天」仍 FAIL；`is_mask_eligible` 的正反例 | `tests/test_validator_rule5_val3.py` |
| R-32-13 | worklog 第 13 節：BLOCKED-32-1、C-11～C-14 的處置引用本節；狀態改為不再 BLOCKED | `docs/governance/records/worklog/issue-32.md` |

範圍：R-32-7 的檔案清單加入 `src/moto_copilot/validator/__init__.py`（只增加 R-32-11 的一個名稱）。不修改 `plan/`；CON-1 不重開。修改後的 independent review 依第 4.1 節（同一次審查涵蓋 R-32-1～R-32-13）。

### 8.6 之後的 Tickets

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-32-PLN6-2 | PLN-6（AS-3、CL-PLN-3） | S4 的名稱：計畫加油站的 `name` 是 `null`，**或** `validator.is_mask_eligible(name)` 不成立時，以 `plan.texts.checkpoint_label(None, "fuel_station", checkpoint_id)` 的標籤指名（不使用那個名稱）；`mask_names` 只放合格的名稱（不合格的名稱放不放都一樣，但不得因此改變 S4）。整合測試：一座沒有名稱、一座名稱不合格（例如 `101`）的計畫加油站，以及只有數字的道路名稱，固定模板都 PASS |
| R-32-PLN6-3 | PLN-6 | AS-7 之前，固定模板若因規則 5 失敗，是程式錯誤（違反本節的不變條件）：結果照 7.7 是 `output_validation_error`，整合測試必須證明在 R-32-PLN6-2 的組合下不會發生 |
| — | G-KB、G-SRC | R-32-KB-1、R-32-SRC-1 不變；路線引擎的 `road_names` 不需要資格保證（CL-VAL-8） |

### 8.7 是否改變 accepted 語義；escalation

**否。** CL-VAL-7、CL-VAL-8 只讓規則 5 承認它自己核對的結構中的值（R5-1、7.7 的來源），不放寬對 Planner 文字中其他數字的檢查；CL-VAL-9 修正一個抽取錯誤，比對仍須在集合中；TX-CPLABEL、AS-3 的文字與 CON-1 的產物都不變。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（E-DA/D1：四個選項中只有 (a) 同時保持固定模板必然 PASS、不放寬檢查、不重開 CON-1；E-DA/D2：Executor 的 BLOCKED 指出本 DA 的疏漏，本節由本 DA 自己修正，沒有 FA ruling 或 Reviewer finding 的爭議）。

本節由本 DA 追加，上文沒有刪除或改寫；與上文衝突時以本節為準（第 5 節「固定模板不受影響」自本節起依 CL-VAL-7～9 成立）。只讀了「來源」列的檔案；沒有讀取 `data/`、`.env`，沒有執行任何程式或測試，沒有修改程式或測試；依派工指示不由本 DA commit。

Decision (BLOCKED-32-1, C-11, C-14): 規則 5 自動遮蔽候選與路線摘要中的識別碼（CL-VAL-7）；`road_names` 不經資格檢查（CL-VAL-8）；數值片段可以接在非數字之後的標點後面（CL-VAL-9）；Executor 依 R-32-8～R-32-13 修改；PLN-6 依 R-32-PLN6-2、R-32-PLN6-3；C-12、C-13 在契約內；不改變 accepted 語義；沒有 escalation。

## 9. QDA-R2-32-01、QDA-R2-32-02（含 C-16）：**E-DA/D2，本 DA 不作裁決，需要 escalation**（2026-11-21）

| 欄位 | 內容 |
| --- | --- |
| 來源 | `docs/governance/records/audit/issue-32-c1-r2.md`（R2，`Verdict: BLOCKING`，commit `d2eb4fc`）第 4 節 R-32-4 列、第 6 節 R2-32-01、第 7 節 QDA-R2-32-01／02、第 8 節 C-16；`rule5.py` 的遮蔽與 CL-VAL-2 的實作（R2 所引行號）；本 record 第 3、8 節；`derivation-spec-val.md` §13 CL-VAL-2、CL-VAL-5～CL-VAL-9；`derivation-spec-pln.md` CL-PLN-3；`plan/texts.py` 的 TX-EXPL 與 `checkpoint_label` |
| 決定者 | Design Authority（以 `gov-design-authority` 續派；binding 由派工者核對） |
| **Trigger** | **E-DA/D2**（Bindings 第 3.2 節；Profile §3.1） |

### 9.1 為什麼是 D2

兩個問題問的都是本 DA 先前對**同一問題**的決定，而經 route 的 Reviewer 以可重現的證據實質推翻或爭議它們：

| 本 DA 先前的決定 | R2 的證據（第 7 節） |
| --- | --- |
| 第 8 節開頭與 8.7：「固定模板在規則 5 下一律 PASS」由 CL-VAL-7～9 成立；R-32-4、R-32-12、CL-PLN-3 以此為要求 | `road_names=["330"]`、`time_margin_s=19800` 時，以真實 TX-EXPL／DF 組成、通過 `plan.validate_plan_response` 的固定模板得到 `FAIL`（`'￼ 分鐘'`）；名稱 `1`、`00`、`84.0` 拆開時間或公里。**直接推翻**「一律 PASS」 |
| CL-VAL-8：`road_names` 的非空名稱一律、逐字遮蔽；CL-VAL-7：識別碼逐字遮蔽 | `["61"]` 使「台61線」「國道61號」「縣道 61」PASS；已知 `CP02` 使 `…CP020.20` PASS；`["999 公里"]` 使「999 公里」PASS。**實質爭議**第 8.2 節「安全性」的論證（本 DA 當時只考慮了「名稱＋單位」） |
| CL-VAL-2 的單位詞清單（第 3 節）與 CL-VAL-5 (iv) 的單位寫法是分開列的 | 遮蔽後「61 meters」「61 h」PASS，因為兩份清單不一致。**實質爭議** CL-VAL-2 的涵蓋範圍 |

這是本 DA 在 #32 上第二次修正自己的規則（第 8 節是第一次，起因是 Executor 的 BLOCKED）；這一次的反例出自依第 8 節實作後的獨立審查。依 E-DA 的規則，本 DA 對這兩個問題**不作裁決**，由派工者以 escalated mapping（F-DA\*：`gov-design-authority`＋`effort: xhigh`，Fable 5.2；fallback Opus 5.5／`xhigh`）fresh 重派。

### 9.2 交給 escalated DA 的問題（原樣）

1. **QDA-R2-32-01。** R-32-4、第 8 節、CL-PLN-3 要求固定模板必須 PASS；CL-VAL-8 要求每一個非空道路名稱全域逐字遮蔽；CL-VAL-2 要求「遮蔽＋單位」FAIL。道路名稱是數字、而且與模板中的時間、分鐘或公里相同時，三者如何同時成立？請明定遮蔽的上下文、優先順序，或其他合法的修訂，以及對 PLN-6（AS-3、AS-4、CL-PLN-3）的影響。限制（R2 原文）：不得擅自跳過 CL-VAL-2、拒絕合格的道路名稱、修改 TX-EXPL，或只支援特定名稱。
2. **QDA-R2-32-02。** CL-VAL-7／8 承認結構中的值，是承認任意位置的逐字子字串，還是必須是完整的識別碼或完整的道路名稱 token？若維持前者，請明定它對 S20、AB-10 與「不放寬其他數字」主張的限制；若要禁止 R2 第 7 節表中的結果，請定義邊界，並說明 CL-VAL-2 的單位清單如何與 CL-VAL-5 (iv) 對齊。一併決定 C-16（同長名稱的遮蔽順序是否另有語義，或維持「長到短、同長依來源順序」的 HOW）。

### 9.3 escalated DA 需要知道的限制與事實（不是裁決）

- **不變的部分。** DESIGN §4.2 規則 5 的 PASS 條件、SPEC-001 7.7 的方法與兩個例外、固定模板優先與「沒通過就不顯示、不重新產生」；7.7 第 3 步本身允許「固定模板沒通過時 `output_validation_error`」，「固定模板一律 PASS」是本 DA 在 SPEC-VAL／SPEC-PLN 加上的較強不變條件，不是 acceptor 的裁決，可以由 DA 改寫或附條件。TX-EXPL 與 `checkpoint_label` 是已結案 CON-1（#28）的產物；AS-3、AS-4、CL-PLN-3 是 SPEC-PLN（PLN-6 尚未實作）的內容。
- **路線引擎的 `road_names`** 由 SPEC-R1 的 CL-R1-6 定義，格式沒有限制；真實輸出 NOT VERIFIED（SPEC-R1 NV-1）。
- **R2-32-01**（CL-VAL-5 (ii) 的片段要記成碼位）是 implementation finding，不在本 escalation 內；Executor 可以照 R2 的要求修正，不需要等待。
- **時序。** 依治理 §4.4，#32 之後只有一次 Alternate Review。建議 Orchestrator 在 escalated DA 的裁決與其實作完成之前**不派**那一次 Alternate Review，使它一次涵蓋 R2-32-01 的修正與 escalated 裁決的實作。這是 routing 的建議，屬 Orchestrator 的決定。
- **本 DA 的分析（不是裁決，escalated DA 可以採用、修改或否決）。** 一個看起來能同時滿足 R2 限制的方向：(1) 遮蔽改為**有邊界的 token**：不含字母的名稱（例如 `330`、`1`、`84.0`）只在前後（略過空白）都不是字母、前後不是 ASCII 數字、不是「ASCII 數字旁的 `.`、`:`、`,`」、前面不是正負號時才遮蔽——「餘裕 330 分鐘」「約 84.0 公里」「11:30」中的出現因此不遮蔽、交給 R5-3 照常比對，而「主要道路：330。」中的出現被遮蔽；含字母的名稱與識別碼只在前後不是 ASCII 字母或數字、不是「ASCII 數字旁的 `.`、`:`、`,`」時遮蔽（`…CP020.20`、`ab12` 都不遮蔽）。(2) CL-VAL-2 的單位詞改為 R5-3 與 CL-VAL-5 (iv) 全部單位寫法的聯集，只維持一份清單。(3) 名稱本身含「ASCII 數字＋單位詞」或 CL-VAL-5 (i)(ii) 的字元時，任何來源都不用來遮蔽；PLN-6 的 S3r 只列出不含這兩種內容的道路名稱，S4 對這種站名改用 `checkpoint_label(None, …)`；「固定模板一律 PASS」改寫為「對這樣過濾後組成的固定模板一律 PASS」，並以一組刻意讓數字名稱與時間、分鐘、公里碰撞的模板集合測試（例如道路名稱 `330`、`1`、`0`、`00`、`84.0`、`08:00`、`61`、`61x`、`台9線`，餘裕 330 與 0 分鐘，距離 84.0 與 12.3 公里，沒有名稱與名稱含數字的加油站，有與沒有 S5）。本 DA 沒有完成這個方向在所有輸入上的證明，這正是需要 escalation 的原因之一。

### 9.4 不寫入的內容

本節**沒有**新增 clarification 列，也沒有修改 R-32-1～R-32-13 的要求；`derivation-spec-val.md`、`derivation-spec-pln.md` 不追加。第 8 節的 CL-VAL-7～9 與 CL-PLN-3 在 escalated DA 的裁決之前照舊有效，但「固定模板一律 PASS」的主張依 R2 的證據**目前不成立**，不得被引用為已完成；#32 的 P6 不得視為完成。

**是否改變 accepted 語義：** 本節不作裁決，所以不改變。**需要的 authority：** escalated Design Authority（E-DA/D2）。是否需要 acceptor，由 escalated DA 判定（本 DA 的看法：兩個問題都可在 SPEC-VAL／SPEC-PLN 內解決，不需要改變 OC-1）。

只讀了「來源」列的檔案；沒有讀取 `data/`、`.env`，沒有執行任何程式或測試，沒有修改程式或測試；依派工指示不由本 DA commit。

Escalation (QDA-R2-32-01, QDA-R2-32-02, C-16): E-DA/D2 — 本 DA 的 CL-VAL-7、CL-VAL-8、CL-VAL-2 的單位清單與「固定模板一律 PASS」被 #32 R2 的證據推翻或實質爭議；本 DA 不作裁決，需以 escalated mapping（Fable 5.2／`xhigh`）fresh 重派。R2-32-01 不受影響。
