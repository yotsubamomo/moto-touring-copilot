# Decision record — Issue #50（E2-4 Oracle）的 C-3、C-4（CL-E2-9、CL-E2-10）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue50-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping，不是 escalation。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 35～36（HEAD `d077a0d`，branch `oc1-run7-e2`）；在 R1 之前 route |
| 處理的事項 | `docs/governance/records/worklog/issue-50.md` 第 10 節的 C-3（OR-5 的 `missing_items`）與 C-4（OR-4 的讀法與範圍）。同節的 C-1、C-2、C-5～C-8 沒有 route 給本次派工，本 record 不裁決 |
| 受審 subject | commit `b8fb07b`（`experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`） |
| 所屬 Spec | SPEC-E2 v1（`derivation-spec-e2.md`；本 record 之前的 SHA-256 `766594a7…95d6`）。裁決是 clarification（治理 §5.3 第 2 類），追加為第 14 節的 CL-E2-9、CL-E2-10 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |

## 0. 結論

| 事項 | 處置 | `oracle.py` 是否需要修正 |
| --- | --- | --- |
| C-3 | **CL-E2-9**：`station_hours`、`forecast` 依「Oracle 的對應規則是 UNKNOWN」判定——**現行實作在契約內**（D-50-5）。另寫定一條相關的題庫限制：暮光終缺漏的題目，Oracle 的規則 1 不得是 FAIL | **是**（只為那一條限制：K-3） |
| C-4 (i) | **CL-E2-10**：時間不變是**每個鄉鎮各自**在窗內只有一種分類（或都是 `null`），不是整個路段只有一種 | **是**（K-1） |
| C-4 (ii) | **CL-E2-10**：OR-4 不擴及方案 B；但方案 B 的範圍內有路段不是時間不變時，該題在 OR-6 的敏感度分析中記為**未納入**，不計入兩個數與分母 | **是**（K-2） |

沒有 E-DA/D1；不需要 acceptor。**#50 需要在 R1 之前作一次 targeted correction**（K-1～K-3，第 4 節）。E2-1～E2-7 仍是 implementation-ready。

## 1. 自行核對的事實（HEAD `d077a0d`；只讀，沒有執行 Oracle）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | `oracle_rules`：`dusk` ⇔ 凍結資料檔沒有暮光終；`station_hours` ⇔ Oracle 的規則 2 是 UNKNOWN；`forecast` ⇔ Oracle 的規則 3（方案 A）是 UNKNOWN；`expected_state_violations` 以集合相等核對 `missing_items`（`OR5-MISSING`） | `experiments/e2/oracle.py` 第 787～854 行 |
| F-2 | AP2-3：資料缺失題中一個答案正確，當且僅當每個缺失項目都在 `unknown_items`，而且對應規則（`dusk`→1、`station_hours`→2、`forecast`→3）的結果是 `UNKNOWN` 或 `null`；`dusk` 另要求 `civil_dusk_at` 是 `null` | `derivation-spec-e2.md` AP2-3 |
| F-3 | CL-E2-2 的 NC-2：暮光終是 `null` 時「`dusk` 在 `missing_items`」；OF-7 以 `missing_items` 含 `dusk` 判定捏造的暮光終 | CL-E2-2；OR-2 |
| F-4 | CL-E2-3 (3)：A3 的 `unknown_items` 由規則 UNKNOWN 依 1→`dusk`、2→`station_hours`、3→`forecast`、4→`road_events` 對應，不分 UNKNOWN 的原因 | CL-E2-3 |
| F-5 | `DESIGN.md` §4.2 規則 1：暮光終取不到而保守估計已超過期限時是 FAIL，不是 UNKNOWN；規則 2、規則 3 同樣是 FAIL 優先 | `DESIGN.md` §4.2 規則表 |
| F-6 | O-1 的定義（acceptor 2026-11-15 的裁決，`DESIGN.md` §6.3、SPEC-RESOLUTION-001 §3.4）：「規則 3 範圍內每個路段所對應的鄉鎮，各預報時段的降雨機率分類都相同（或都缺）」；目的是「結果和出發時間、配速表、餘裕係數無關」 | `DESIGN.md` §6.3 規則表；`lead_dispositions_resolution.md` §5.1 |
| F-7 | 現行 `time_invariance_violations` 把一個路段所有鄉鎮、所有時段的分類合併成一個集合，大於一種就拒絕；範圍只有方案 A | `oracle.py` 第 642～660 行；測試 `test_ac3_two_towns_of_one_segment_with_two_classes_are_refused_literal_reading` |
| F-8 | OR-3 的路段狀態：任一鄉鎮有高降雨機率就是高；否則任一缺漏就是沒有降雨機率；否則取最高的分類（CL-E2-7 (a) 第 3 項） | `oracle.py` 第 609～640 行 |
| F-9 | `sensitivity` 對每一題來回行程以方案 A、B 各算一次規則 3，沒有方案 B 範圍的時間不變核對；AP2-6：「跨時段題未納入」；O-5：「跨時段題只有在實作了時間相依的 Oracle 時才納入，否則註明未納入」 | `oracle.py` 第 863～884 行；AP2-6；`lead_dispositions_resolution.md` §5.5 |
| F-10 | 合成標準答案中，`dusk` 缺漏的題目（Q03）的規則 1 是 UNKNOWN；沒有暮光終缺漏而規則 1 FAIL 的題目 | `tests/fixtures/e2/E2-KEY-v1.json`（本 DA 以 Python 讀出各題的 `expected_rules` 與 `missing_items`） |

## 2. C-3 → CL-E2-9

**裁決。** (1) OR-5 的「`missing_items` 與 BK-5 一致」，對 `station_hours` 與 `forecast` 是指 **Oracle 的對應規則是 UNKNOWN**（規則 2 → `station_hours`；規則 3 方案 A → `forecast`，不分 UNKNOWN 的原因，包括只因路段對不到鄉鎮）。凍結資料中有缺漏、但規則因其他原因是 FAIL 時，該項不在 `missing_items`。**D-50-5 的實作在契約內，不改。**

理由：依 F-2，AP2-3 要求缺失項目對應的規則結果是 UNKNOWN 或 `null`。若 `missing_items` 依資料的缺漏，規則是 FAIL 的題目會把正確寫出 FAIL 的答案判為「UNKNOWN 處理不正確」；依 F-5，那個 FAIL 才是規則的定義。依 F-4，A3 的 `unknown_items` 以同一個「規則 ↔ 項目」對應、不分原因產生；採資料讀法時，只因對不到鄉鎮而 UNKNOWN 的題目不是資料缺失題，A3 正確列出的 `forecast` 也不會被評分，兩者不一致。

(2) **`dusk` 依資料**（F-3：NC-2 與 OF-7 已寫定，CL-E2-2 不重開）。同一個不一致在 `dusk` 上會出現：暮光終缺漏而保守估計已超過期限時，規則 1 是 FAIL（F-5），AP2-3 卻要求規則 1 是 UNKNOWN 或 `null`。在不改 CL-E2-2 的前提下，以題庫的限制排除這種題目：**凍結資料檔沒有暮光終的題目，Oracle 的規則 1 必須是 UNKNOWN**（不得是 FAIL；CL-E2-4 的取決於休息的情形照舊另報）。不成立時 OR-5 報出新的代碼 `OR5-DUSK-FAIL`，凍結停止。依據：暮光終缺漏的情境是為了測 UNKNOWN 的處理，規則 1 已是 FAIL 的題目測不到它；這是題目的撰寫條件，與 OR-4、CL-E2-4 的處理相同。依 F-10，合成的 E2-2 題庫不受影響。

## 3. C-4 → CL-E2-10

**(i) 每個鄉鎮各一種。** OR-4 的「它的鄉鎮在……每個預報時段，PoP 的分類都相同，或都是 `null`」讀作：規則 3 範圍內每個路段所列的**每一個鄉鎮**，在與窗 W 重疊的所有時段（以及 W 中沒有被涵蓋的部分，記為 `null`，CL-E2-7 (a) 第 4 項）只有一種分類。同一個路段的不同鄉鎮可以是不同的分類。`towns` 是 `null` 的路段一律接受；`partially_unmapped` 的路段以它所列的鄉鎮判定。

理由：依 F-6，已接受的 O-1 定義中「分類都相同（或都缺）」的主語是各預報時段，對象是每個路段所對應的鄉鎮；定義的目的是結果與出發時間無關。依 F-8，每個鄉鎮的分類固定時，路段的狀態（任一高、否則任一缺漏、否則最高）在 W 的任何子區間都相同，所以每個鄉鎮各一種已足夠；整個路段只能一種的讀法（F-7）會把定義所稱的時間不變題（例如一個路段跨一個低降雨機率與一個中降雨機率的鄉鎮，或一個鄉鎮固定為低、另一個鄉鎮都缺）在凍結時拒絕，這不是定義的內容。UNKNOWN 的原因代碼（`R3_FORECAST_UNAVAILABLE` 與 `R3_OUT_OF_COVERAGE`）在子區間之間可能不同，但結果相同；答案與標準答案只比對結果，原因代碼以整個 W 判定，報告與程式說明不宣稱原因代碼與出發時間無關。

**(ii) OR-4 不擴及方案 B；方案 B 不是時間不變的題目不納入敏感度分析。** OR-4 決定題目能不能進入題庫，依定案的範圍（方案 A，`DESIGN.md` §4.2）判定。方案 B 只用於 OR-6 的敏感度分析；依 F-9，O-5 與 AP2-6 對沒有時間相依 Oracle 時的跨時段題，處理是「註明未納入」。所以：對來回行程的題目，以 (i) 的同一條規則核對方案 B 範圍內的路段；不成立時，該題的敏感度列記為**未納入**（原因：方案 B 的範圍不是時間不變），不計入 AP2-6 的兩個數與分母；未納入的題數照實另列。題目本身仍留在題庫。

## 4. #50 的 targeted correction（R1 之前）

只修改 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json` 與 `docs/governance/records/worklog/issue-50.md`；§6.0 的禁令與「不得修改」原樣適用。

| # | 修正 | 依據 | 影響的 AC |
| --- | --- | --- | --- |
| K-1 | `time_invariance_violations` 改為每個鄉鎮各自核對（CL-E2-10 (i)）；以範圍為參數（方案 A 供 OR-4 與 OR-5，方案 B 供 K-2）。測試：同一路段兩個鄉鎮各自固定為不同分類時**接受**（取代 `test_ac3_two_towns_of_one_segment_with_two_classes_are_refused_literal_reading`）；一個鄉鎮在窗內有兩種分類時拒絕；一個鄉鎮有非 `null` 的分類又有沒有涵蓋的部分時拒絕；一個鄉鎮固定、另一個都缺時接受；`towns: null` 接受 | CL-E2-10 (i) | E2-4 AC(3) 讀作「一個路段的**任一鄉鎮**在窗內有兩種 PoP 分類（含 `null`）時拒絕」；AC(1)（OR-8 的 `time_invariance` 案例至少有一例是兩個鄉鎮各自固定、預期接受） |
| K-2 | `sensitivity`（OR-6）對來回行程，方案 B 範圍內的路段依 K-1 不是時間不變時，回傳的列標示未納入與原因，`rule3_b`、`status_b` 不作為結果；`sensitivity_rows` 保留這一列以便計數。測試：折返點在 80% 之後、方案 B 範圍內有時間不變以外的路段時，該列未納入；方案 A 的結果與題目的接受不受影響 | CL-E2-10 (ii) | E2-4 AC(2) 增加這個案例。E2-5 AC(6)（之後的 Ticket）：兩個數與分母只計納入的列，未納入的題數與原因另列 |
| K-3 | `expected_state_violations` 新增代碼 `OR5-DUSK-FAIL`（加入 `STATE_CODES`）：凍結資料檔沒有暮光終、而 Oracle 的規則 1 是 FAIL 時報出；`OR5-RULE1-REST` 的情形照舊優先報出。測試：暮光終缺漏而保守估計超過期限的題目被報出；暮光終缺漏而沒有超過期限（UNKNOWN）的題目不報出；`freeze_violations` 因此停止 | CL-E2-9 (2) | E2-4 AC(6) 增加這一種不一致；AC(1)（OR-8 的 `expected_status` 案例至少有一例） |

不在修正範圍：C-3 的 `station_hours`、`forecast` 讀法（在契約內，不改）；C-1、C-2、C-5～C-8（沒有 route 給本次派工；由 Reviewer 照常審）。修正之後的 subject 交 R1；pytest 全數通過，FM-6 不觸及。高風險類別不變（H-3）。

## 5. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-E2-9 (1) 是 OR-5 的讀法，與 AP2-3、CL-E2-3 一致；CL-E2-9 (2) 是題目的撰寫條件；CL-E2-10 (i) 回到 O-1 的已接受定義，(ii) 依 O-5、AP2-6 的既有處理。指標、Oracle 事實、H2 都不變；CL-E2-1～CL-E2-8 不變。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、AB-11）。
- **Acceptor：不需要決定**；沒有新的 acceptor 事項。
- **Escalation：沒有。** E-DA/D1 不成立：C-3 由 AP2-3 與 CL-E2-3 的既有對應裁決；C-4 (i) 由 O-1 的文字與目的裁決，(ii) 由 O-5 與 AP2-6 的「未納入」裁決。E-DA/D2 不成立：本 DA 的先前決定沒有被推翻；這是 Executor 的 concern。
- **派工 pack**：#50 的修正附 CL-E2-9、CL-E2-10 與第 4 節；E2-5 附 CL-E2-10 (ii)。

## 6. 執行紀錄

讀過：`worklog/issue-50.md` 第 10 節與 D-50-5、D-50-6；`experiments/e2/oracle.py` 第 78～87、548～662、787～892 行；`tests/test_e2_oracle.py` 的 AC(3)、OR-6 測試的名稱；`derivation-spec-e2.md` 的 OR-4～OR-6、AP2-3、AP2-6 與第 14 節；`DESIGN.md` §4.2、§6.3；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` §5.1、§5.5。執行：`git log`、`git status --short`、`sha256sum`；以 `.venv` 的 Python 讀 `tests/fixtures/e2/E2-KEY-v1.json` 各題的 `expected_rules` 與 `missing_items`（合成 fixture）。沒有執行 pytest、Oracle 或任何 `experiments/` 的腳本。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只 stage 本 record 與 `derivation-spec-e2.md`，本機 commit，不 push。

Decision: C-3 → CL-E2-9（`station_hours`、`forecast` 依 Oracle 的規則 2、3 是 UNKNOWN，D-50-5 在契約內；另加限制：暮光終缺漏的題目規則 1 不得是 FAIL，`OR5-DUSK-FAIL`）；C-4 → CL-E2-10（(i) 每個鄉鎮各自只有一種分類；(ii) OR-4 不擴及方案 B，方案 B 不是時間不變的題目在敏感度分析中未納入）；#50 在 R1 之前作 targeted correction K-1～K-3；沒有 escalation，沒有新的 acceptor 事項。
