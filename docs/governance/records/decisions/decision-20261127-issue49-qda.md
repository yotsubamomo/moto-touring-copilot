# Decision record — Issue #49（E2-3）Executor 的 C-1、C-2、C-8（CL-E2-12～CL-E2-14）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue49-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping，不是 escalation。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 51～52（HEAD `a9e5173`，branch `oc1-run7-e2`）；在 R1 之前 route |
| 處理的事項 | `docs/governance/records/worklog/issue-49.md` 第 10 節的 C-1（Pilot 的凍結清單，BLOCKED）、C-2（BK-6 的 `waypoints=None`）、C-8（OR-6 的凍結時輸出）。同節其他項目沒有 route 給本次派工，本 record 不裁決 |
| 受審 subject | commit `f43682a`（`experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`、`tests/test_e2_manifest.py`、`tests/test_e2_freeze.py`） |
| 所屬 Spec | SPEC-E2 v1（`derivation-spec-e2.md`；本 record 之前的 SHA-256 `a4273283…734f`）。裁決是 clarification（治理 §5.3 第 2 類），追加為第 14 節的 CL-E2-12～CL-E2-14 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |

## 0. 結論

| 事項 | 處置 | `f43682a` 是否需要修正 |
| --- | --- | --- |
| C-1 | **CL-E2-12**：Pilot 的凍結清單在 v1 的範圍內，寫定它的內容與凍結方式；現行的拒絕不正確 | **是**（K-1） |
| C-2 | **CL-E2-13**：BK-6 的 `waypoints=None` 讀作「每個路段方向一個空清單」——**現行實作在契約內**；E2-7 必須以同一個值交給 A3 | 否 |
| C-8 | **CL-E2-14**：凍結清單不新增欄位（EM-2 不變）；但凍結腳本必須在凍結時以 Oracle 算出 OR-6 並在標準輸出印出它的計數，算不出就停止 | **是**（K-2） |

沒有 E-DA/D1；不需要 acceptor（Pilot 的執行仍是既有的 B-E2-1）。**#49 在 R1 之前需要 targeted correction K-1、K-2**（第 5 節）。E2-5、E2-7 各有新增或補足的 AC（第 6 節）。

## 1. 自行核對的事實（HEAD `a9e5173`；只讀，沒有執行）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | `DESIGN.md` §6.3：Pilot 使用 3 題獨立的開發測試案例，三組各跑一次；不屬於正式的 12–15 題，結果不計入 E2；可用於 Smoke Test、模型選型、成本估算與實作除錯，也可以據此調整提示、工具與設定；驗收標準 6：Pilot 在正式執行前完成，成本估算有紀錄 | `DESIGN.md` §6.3「時程、Pilot 與預算」、驗收標準 6 |
| F-2 | SPEC-E2：BK-1 有 `E2-PILOT-v<N>.json`（題目與答案同檔）；EM-2 的 `purpose` 有 `pilot`；RN-1 的 `run --set pilot` 要求清單的 `purpose` 相同；W-E2-PILOT 是 BLOCKED 的 work item（RB-4） | `derivation-spec-e2.md` BK-1、EM-2、RN-1、第 8.3 節 |
| F-3 | `bank.py` 的 `pilot_violations`、`pilot_data_violations`：Pilot 檔有 `pilot_id`、`questions`、`answers`，題號 `P[0-9]`，BK-3 的題數不適用；沒有 `oracle_confirmation`。`oracle.load_frozen_pilot` 以同一組檢查讀 Pilot 檔，回傳的 `Frozen` 沒有確認案例 | `bank.py` 第 722～734、1206～1211 行；`oracle.py` 第 562～580 行 |
| F-4 | `manifest.py`：`_FILE_ID` 把 `bank`、`answer_key` 對到正式的題庫與標準答案的檔名語法；`_counts_violations` 只在 `purpose = formal` 時套用 BK-3 的題數限制；`_run_order_violations` 只接受 `Q` 題號；`freeze_e2.py` 對 `purpose ≠ formal` 拒絕（`purpose_not_defined`） | `manifest.py` 第 65、113、385～419 行；`freeze_e2.py` 第 356～360 行 |
| F-5 | `routes.checkpoints._waypoints`（WP-1）：`target_gpx` 的路線必須是 `None`；`routing` 的路線必須是「每個路段方向 → 途經點清單」的對應，`None` 拒絕（`waypoints_do_not_match_legs`）；`planner.types.ResolvedRoute` 對 `routing` 也要求 `waypoints` 是 mapping | `src/moto_copilot/routes/checkpoints.py` 第 414～447 行；`src/moto_copilot/planner/types.py` 第 653～673 行 |
| F-6 | BK-3：v1 的題目沒有騎士指定的休息；BK-7 的詞彙檔含「途經點名稱」只供 A3 的 `PlaceVocabulary`；途經點檢查點只用來安排騎士指定的休息（`DESIGN.md` §4.1） | SPEC-E2 BK-3、BK-7；`DESIGN.md` §4.1 |
| F-7 | `freeze_e2.py` 在凍結時執行 `oracle.confirmation_violations`、`run_confirmation`、`confirmation_coverage_gaps`、`freeze_violations`，沒有執行 `sensitivity_rows`；EM-2 的鍵集合封閉，沒有 Oracle 輸出的位置；EM-9 的標準輸出只有計數與 SHA-256 | `freeze_e2.py` 第 33～47、402～447 行；SPEC-E2 EM-2、EM-9 |
| F-8 | OR-6：「由 Oracle 在題庫凍結時算出……寫進凍結時的 Oracle 輸出」；O-5 的同一句是 lead 依裁決寫定、待確認，本 Spec 以 DA 的設計採用（第 4 節第 3 點、A-12）；EF-6 涵蓋 `experiments/e2/oracle.py` | SPEC-E2 OR-6、EM-6；`lead_dispositions_resolution.md` §5.5 |

## 2. C-1 → CL-E2-12（Pilot 的凍結清單）

**範圍的判定。** Pilot 的凍結清單在 SPEC-E2 v1 的範圍內：Pilot 是 `DESIGN.md` §6.3 的 E2 程式的一部分（F-1），EM-2 與 RN-1 已為它保留 `purpose = pilot`（F-2）。若凍結腳本不能產生 Pilot 的清單，Runner 永遠無法以 `--set pilot` 執行，驗收標準 6 在支出授權之後仍無法達成；這是設計的缺口，不是 acceptor 的保留事項。所以現行的拒絕（D-49-14）不正確。

**內容與凍結方式。** 格式（EM-1～EM-8 的鍵集合與語法）不變，只依 `purpose` 區分：

1. **`bank` 與 `answer_key`**：`purpose = pilot` 時兩段都指向同一個 Pilot 檔 `E2-PILOT-v<N>.json`，`file` 與 `sha256`（規則 T）完全相同；`purpose = formal` 時照舊是 `E2-BANK-v<N>.json` 與 `E2-KEY-v<N>.json`。`manifest.py` 依 `purpose` 檢查對應的檔名語法，`pilot` 時另檢查兩段相等。
2. **`counts`**：由凍結腳本以與 `bank.counts` 相同的定義，從 Pilot 檔的題目與答案計算（不由呼叫者提供；不修改 `bank.py`）。BK-3 的題數限制（12–15、模擬預報不超過 3、預期可行與不可行都要有、來回行程的必備題）不適用；代之以 **`n_total = 3`**（F-1 的 3 題）。`n_total = n_weather_real + n_weather_sim` 等恆等式照舊。
3. **`run_order`**：Pilot 檔的題號（`P[0-9]`）依檔中的順序，等於全部題目、不重複；`manifest.py` 在 `pilot` 時接受 `P` 題號，`formal` 時照舊只接受 `Q`。
4. **檢查**：凍結腳本以 `oracle.load_frozen_pilot` 讀檔（OR-1，含 `pilot_data_violations`）；題目文字照樣通過 `planner.guard`、`outgoing_problem` 與長度限制（它們會送給語言模型，H-2）；OR-4、OR-5 以 `oracle.freeze_violations` 照樣核對（Pilot 的 Oracle 判定用來除錯，題目必須一致）。**OR-8 不適用**：Pilot 檔沒有確認案例（F-3），Oracle 的確認屬於正式的標準答案。
5. **其他段**（`e1_manifest`、`research_pace`、`analysis_plans`、`profile`、`vocabulary`、`settings`、`route_snapshots`、`route_catalogs`、`data_bundles`、`code`、`real_trip`）與正式清單相同的規則。Pilot 之後若調整提示、工具或設定（F-1），EF-6 改變，Pilot 的清單自然不能用於正式執行；正式清單在之後另行凍結。
6. **位置**：Pilot 的清單不是凍結日的紀錄。凍結腳本拒絕把 `purpose = pilot` 的清單（不論 `data_origin`）寫進 `experiments/e2/freeze/`（含子目錄）；真實 Pilot 清單的位置與是否 commit 屬 W-E2-PILOT（acceptor 的授權之後）。
7. **結果**：Pilot 的任何輸出都不是 E2 的結果（CL-E2-12 的報告規則見第 6 節）。

## 3. C-2 → CL-E2-13（沒有途經點的寫法）

**裁決。** BK-6 的 `waypoints=None` 是本 DA 的筆誤；它的意思是「沒有途經點」。依 F-5，`routing` 路線在 `build_catalog` 與 `ResolvedRoute` 上唯一的寫法是每個路段方向一個空清單（單向 `{"outbound": []}`，來回另加 `"return": []`，方向取自路線的 legs）。**D-49-6 的實作在契約內，不改。** 依 F-6，v1 沒有騎士指定的休息，所以不需要途經點檢查點；BK-7 詞彙檔中的途經點名稱只供 A3 的 `PlaceVocabulary`，不作為 `build_catalog` 的途經點。E2-7 的 `resolve_route`（RN-4）必須把**同一個**每方向空清單的對應交給 `ResolvedRoute.waypoints`，A3 建立的路線目錄才會與凍結的 `catalog_version` 相同（RN-5）。

## 4. C-8 → CL-E2-14（OR-6 的凍結時輸出）

**裁決。** (1) 凍結清單**不新增欄位**；EM-2 的封閉鍵集合不變。(2) OR-6 的「在題庫凍結時算出」讀作：凍結腳本在凍結時以 `oracle.sensitivity_rows` 從已核對雜湊的凍結檔算出敏感度分析；算不出（`OracleInputError`）就在寫出任何檔案之前停止；成功時在標準輸出印出 AP2-6 的計數——真實預報與模擬預報兩列各自的「額外的規則 3 FAIL」題數、「由可行轉為不可行」題數、分母，與未納入的題數（CL-E2-10 (ii)）。這些都是計數，符合 EM-9；W-E2-FREEZE 的 worklog 記下它們。(3)「寫進凍結時的 Oracle 輸出」不另寫檔：OR-6 是凍結檔與凍結的 Oracle 程式（EF-6）的確定函數，E2-5、E2-7 以同一個函式從同一份凍結檔重算，結果必定相同，而且與任何一組的執行結果無關——這正是 O-5 要求在凍結時算出的目的（F-8）。

## 5. #49 的 targeted correction（R1 之前）

只修改 `experiments/e2/manifest.py`、`experiments/e2/freeze_e2.py`、`tests/test_e2_manifest.py`、`tests/test_e2_freeze.py` 與 `docs/governance/records/worklog/issue-49.md`；§6.0 的禁令與「不得修改」原樣適用（不修改 `bank.py`、`oracle.py`）。

| # | 修正 | 依據 | 影響的 AC |
| --- | --- | --- | --- |
| K-1 | 依 CL-E2-12 接受 `purpose = pilot`：`manifest.py` 依 `purpose` 檢查 `bank`／`answer_key` 的檔名與（`pilot` 時）兩段相等、`pilot` 時 `n_total = 3`、`run_order` 的 `P` 題號；`freeze_e2.py` 以 Pilot 檔計算 `counts` 與 `run_order`，以 `oracle.load_frozen_pilot` 讀檔，執行第 2 節第 4 項的檢查（不執行 OR-8），拒絕把 `pilot` 清單寫進 `experiments/e2/freeze/`；`content_violations` 對 Pilot 清單以 Pilot 檔核對。測試：合成 Pilot（3 題）凍結成功並通過自我核對；2 題、4 題、`bank` 與 `answer_key` 不相等、`Q` 題號、寫進 `experiments/e2/freeze/` 各被拒絕；`formal` 的既有測試不變 | CL-E2-12 | 新增 E2-3 **AC(11)**：「`purpose = pilot` 的清單依 CL-E2-12 凍結與核對：以上每一種情形各有案例」；AC(6) 中「`synthetic` 的清單寫進 `experiments/e2/freeze/` 時拒絕」另含「`pilot` 的清單一律拒絕」 |
| K-2 | 依 CL-E2-14，`freeze_e2.py` 在 `freeze_violations` 之後執行 `oracle.sensitivity_rows`；`OracleInputError` 時在寫出任何檔案之前停止；標準輸出加印 AP2-6 的計數（兩列 × 兩個數與分母、未納入的題數）。測試：合成題庫的印出計數等於 `sensitivity_rows` 的彙總；使 `sensitivity_rows` 失敗的輸入使凍結停止、沒有寫出檔案 | CL-E2-14 | 新增 E2-3 **AC(12)**；AC(9)（標準輸出只有計數與 SHA-256）不變 |

C-2 不改（CL-E2-13）。修正之後的 subject 交 R1；pytest 全數通過，FM-6 不觸及。高風險類別不變（H-3、H-2）。

## 6. 對其他 Ticket 的 AC

- **E2-7 新增 AC(13)**（CL-E2-13）：「`resolve_route` 對每一條 `routing` 路線回傳的 `ResolvedRoute.waypoints` 是每個路段方向一個空清單的對應；端到端的合成測試中 A3 建立的路線目錄的 `catalog_version` 等於凍結清單的值；改成 `None` 或任一方向非空時，RN-5 停止（或 `ResolvedRoute` 拒絕），不記為 A3 的結果。」
- **E2-7 新增 AC(14)**（CL-E2-12）：「`run --set pilot` 以合成的 Pilot 清單執行 3 題 × 3 組；`--set formal` 對 Pilot 清單、`--set pilot` 對正式清單都在任何呼叫之前拒絕（AC(2) 的同一條件）；Pilot 的留存與輸出位置不在 `experiments/e2/freeze/`。」
- **E2-5 新增 AC(11)**（CL-E2-12）：「清單的 `purpose = pilot` 時，每一份輸出的標題都標明『PILOT — not an E2 result』（`synthetic` 時另加 SYNTHETIC 的標示），不產生 H2 的結論，也不產生主要結果表的 H2 判讀欄。」
- **E2-5 AC(6) 增加**（CL-E2-14）：「敏感度分析以 `oracle.sensitivity_rows` 從已核對的凍結檔重算，不另寫一套；在合成案例上與 `freeze_e2.py` 印出的計數相同。」

## 7. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-E2-12 落實 `DESIGN.md` §6.3 的 Pilot（3 題、不計入 E2）與 SPEC-E2 已保留的 `purpose = pilot`；CL-E2-13 更正 BK-6 的寫法，意思不變；CL-E2-14 是 OR-6 的讀法，EM-2 不變。指標、Oracle 事實、H2 都不變；CL-E2-1～CL-E2-11 不變。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、AB-11）。Pilot 的執行與它的支出仍屬 acceptor（B-E2-1、W-E2-PILOT），本 record 只定義凍結的程式。
- **Acceptor：不需要決定**；沒有新的 acceptor 事項。
- **Escalation：沒有。** E-DA/D1 不成立：C-1 由 `DESIGN.md` §6.3 的 Pilot 定義與 SPEC-E2 已保留的 `purpose` 裁決；C-2 由產品介面（F-5）裁決；C-8 由 OR-6 的目的與 EM-2、EM-9 裁決。E-DA/D2 不成立。
- **派工 pack**：#49 的修正附 CL-E2-12、CL-E2-14 與第 5 節；E2-5 附 CL-E2-12、CL-E2-14 與第 6 節；E2-7 附 CL-E2-12、CL-E2-13 與第 6 節。

## 8. 執行紀錄

讀過：`worklog/issue-49.md` 第 10 節與 D-49-6、D-49-14；`experiments/e2/freeze_e2.py` 的檔首、第 220～232、340～380 行與 Oracle 的呼叫；`experiments/e2/manifest.py` 的 `PURPOSES`、`_FILE_ID`、`_counts_violations`、`_run_order_violations`、`content_violations`；`experiments/e2/bank.py` 的 `pilot_violations`、`pilot_data_violations`、`counts`；`experiments/e2/oracle.py` 的 `load_frozen_pilot`；`src/moto_copilot/routes/checkpoints.py` 的 `_waypoints`；`src/moto_copilot/planner/types.py` 的 `ResolvedRoute`；`derivation-spec-e2.md` 的 BK-1、BK-3、BK-6、BK-7、OR-6、EM-1～EM-9、RN-1、RN-4、RN-5 與第 14 節；`DESIGN.md` §6.3。執行：`git log`、`git status --short`、`sha256sum`。沒有執行 pytest 或任何 `experiments/` 的腳本。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只 stage 本 record 與 `derivation-spec-e2.md`，本機 commit，不 push。

Decision: C-1 → CL-E2-12（Pilot 的凍結清單在 v1 範圍內：`bank`／`answer_key` 都指向同一個 Pilot 檔、`n_total = 3`、`P` 題號、OR-4／OR-5 照用、OR-8 不適用、不寫進 `experiments/e2/freeze/`；現行拒絕要改）；C-2 → CL-E2-13（每方向空清單是 `waypoints=None` 的正確寫法，在契約內；E2-7 必須相同）；C-8 → CL-E2-14（不新增欄位；凍結時以 `sensitivity_rows` 算出並印出計數，算不出就停止）；#49 在 R1 之前修正 K-1、K-2；E2-3 新 AC(11)、(12)，E2-5 新 AC(11) 與 AC(6) 補足，E2-7 新 AC(13)、(14)；沒有 escalation，沒有新的 acceptor 事項。
