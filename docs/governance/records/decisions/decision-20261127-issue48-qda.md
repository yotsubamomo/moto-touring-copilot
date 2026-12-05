# Decision record — Issue #48（E2-2）R1 的 routing signals RS-48-01～RS-48-04（CL-E2-6～CL-E2-8）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue48-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping，不是 escalation。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 23～24（HEAD `a43dcff`，branch `oc1-run7-e2`） |
| 處理的事項 | `docs/governance/records/audit/issue-48-c1-r1.md`（agy `gemini-4-neon-medium`，Verdict PASS，0 blocking，Low R1-48-01、R1-48-02）第 3 節的 RS-48-01～RS-48-04；以及 R1-48-02 是否併入修正。Executor 的 concerns：`docs/governance/records/worklog/issue-48.md` 的 C-1、C-2、C-3、C-6 |
| 受審 subject | commit `99786a5`（`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/` 13 個檔） |
| 所屬 Spec | SPEC-E2 v1（`derivation-spec-e2.md`；本 record 之前的 SHA-256 `e7b47103…f0cd`）。三項裁決是 clarification（治理 §5.3 第 2 類），追加為第 14 節的 CL-E2-6～CL-E2-8；一項是 tracked item |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |

## 0. 結論

| RS | 處置 | E2-2 是否需要修正 |
| --- | --- | --- |
| RS-48-01 | **CL-E2-6**：案例的內部結構與封閉鍵集合由 E2-4（`oracle.py`）定義並核對，DA 先寫定它必須滿足的約束；`bank.py` 維持只檢查容器 | 否 |
| RS-48-02 | **CL-E2-7**：(a) 現有形狀足以作為 OR-3／OR-4 的輸入，寫定四條讀法；(b) v1 **必須**能表示路段的部分對應失敗：每個路段新增必填的 `partially_unmapped` | **是**（新增鍵與檢查） |
| RS-48-03 | **CL-E2-8**：E2 的 Profile 禁止預設休息為 `null`（格式層） | **是** |
| RS-48-04 | **Tracked item TI-E2-TOWN-FMT**，owner DA，時點：W-E2-TOWN 的 derivation（SB-3 與 B-E2-5 之後、W-E2-BANK 之前）；現行語法與形狀在 v1 不變 | 否 |
| R1-48-02 | **併入同一次修正**（BK-5 的明文，成本小，與修正的檔案相同） | 是 |

沒有 E-DA/D1；不需要 acceptor 的決定（RS-48-03 的值本身仍是既有的 B-E2-11）。**E2-2 需要一個 correction cycle 與 R2**（範圍見第 5 節）。**E2-4 的設計問題已解除**；它依賴 E2-2，應在 E2-2 的修正經 R2 結案之後開始，因為 CL-E2-7 改變了它要讀的 `rule3_table`。

## 1. 自行核對的事實（HEAD `a43dcff`；只讀，沒有執行）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | `_confirmation_violations` 只核對：非空清單、每項是物件、`case_id` 符合 `OC[0-9]{2,3}` 且不重複、禁用鍵；docstring 寫明「The inner structure of a case is the Oracle's (E2-4)」 | `experiments/e2/bank.py` 第 592～611 行 |
| F-2 | DD-E2-5(1)：`oracle.py` 匯入 `bank.py`、`manifest.py`；`bank.py` 只匯入標準函式庫與 `moto_copilot.contracts`，所以 `bank.py` 不能匯入 `oracle.py` 的定義（會形成循環） | `derivation-spec-e2.md` DD-E2-5；`bank.py` 的匯入 |
| F-3 | E2-4 的範圍含「OR-8 的確認案例執行」，AC(1)「OR-8 的全部確認案例通過，預期值來自 `oracle_confirmation`」；E2-3 AC(6)「OR-8 的確認案例不符……在寫出任何檔案之前拒絕」 | `derivation-spec-e2.md` 第 6.3、6.4 節 |
| F-4 | `rule3_table` 的路段鍵是 `seg_index`、`cum_length_m`、`after_turnaround`、`towns`、`town_null_reason`；`towns` 是 `null` 或非空清單；`town_null_reason` ∈ {`outside_boundaries`, `no_forecast_location`}；`forecast` 中每個被引用的鄉鎮必須有非空的時段清單，時段有 `start`、`end`、`pop`（`null` 或 0～100 的整數），依序且不重疊 | `bank.py` 第 93～96、416～503 行 |
| F-5 | SPEC-001 7.13（草案）第 3 項：路段有任何一部分對應失敗、其餘部分沒有 `HIGH_ALERT` 時，路段沒有降雨機率，在範圍內時規則 3 是 UNKNOWN（`R3_AREA_UNMAPPED`）；其餘部分已有 `HIGH_ALERT` 時照常判定（FAIL 優先）。第 2 項：多個鄉鎮取最高；第 4 項：重疊的預報時段全部採用、取最高；第 5 項：抵達時段有任何部分不在涵蓋區間、已涵蓋部分沒有 `HIGH_ALERT` 時是 `null`（`OUT_OF_COVERAGE`） | `docs/spec/SPEC-001-plan-schema.md` 7.13 |
| F-6 | `DESIGN.md` §4.2：範圍內有任何高降雨機率路段是 FAIL；對不到鄉鎮時「不當成低降雨機率」；SPEC-RESOLUTION-001 §3.1 的原因代碼順序 `R3_ETA_UNKNOWN`、`R3_FORECAST_UNAVAILABLE`、`R3_OUT_OF_COVERAGE`、`R3_AREA_UNMAPPED` | `DESIGN.md` §4.2；`SPEC-RESOLUTION-001` §3.1 |
| F-7 | Profile 的 `default_break_interval_min`、`default_break_duration_min` 是 `None` 而 `rest_policy` 是 `default` 時，UNDERSTAND 之後加入 CQ-7 的追問（`d_duration`、`d_interval`），結果是 `Clarification`；EA-2 把 A3 的追問記為 `no_answer`，E2 不回覆追問 | `src/moto_copilot/planner/understand.py` 第 447～453 行；`planner/profile.py` 第 6 行；SPEC-E2 EA-2、EA-3 |
| F-8 | `bank.py` 現在允許兩個預設休息欄位是 `null`，並有測試 `test_bk7_profile_default_breaks_may_be_null` | `bank.py` 第 746～748 行；`tests/test_e2_bank.py` 第 871 行 |
| F-9 | `_road_events_violations` 在 `source_available = false` 時拒絕事件、Evidence 與模擬；`true` 時只拒絕 `origin = real`，不拒絕空的 `events`；整組的檢查另行擋下（R1 的探針 M10 與分析） | `bank.py` 第 967～997 行；R1 record R1-48-02 |
| F-10 | `_TOWN_CODE` 是 `[0-9A-Za-z][0-9A-Za-z-]{0,31}`；`town_record_ref` 是 `{file, sha256, manual_check}`，`manual_check` ∈ {`consistent`, `corrected`}；SB-3 未關閉，W-E2-TOWN 沒有 derive | `bank.py` 第 97～98、155 行；SPEC-E2 第 4.4、8.3 節 |

## 2. RS-48-01 → CL-E2-6

**裁決。** `oracle_confirmation` 案例的內部結構由 E2-4 在 `oracle.py` 定義並核對；`bank.py` 不改（F-1、F-2：`bank.py` 不能匯入 `oracle.py`，而案例的輸入就是 Oracle 各判定函式的輸入，由實作它們的 Ticket 定義最不會不一致）。BK-1 的「鍵集合封閉」由下列約束保證，E2-4 必須遵守：

1. 每個案例恰有 `case_id`、`kind`、`input`、`expected` 四個鍵。`kind` 是封閉列舉，至少涵蓋：`rule3_scheme_a`、`rule3_scheme_b`（OR-3）、`time_invariance`（OR-4）、`oracle_fact`（OF-1～OF-7）、`expected_status`（OR-5，含 CL-E2-4 取決於休息安排的案例）、`unknown_handling`（AP2-3）、`number_consistency`（CL-E2-2 的 NC-3）。
2. 每一種 `kind` 的 `input` 與 `expected` 有封閉的鍵集合與型別；`input` 中出現與題庫、標準答案、凍結資料檔、路線目錄、Profile、EA-1 相同的子結構時，**必須**以 `bank.py` 的對應檢查函式核對（例如 `rule3_table` 以 `_rule3_table_violations` 的同一規則），不另寫一套。
3. `expected` 是人工驗算的值（OR-8），程式不得由 Oracle 計算後寫回。
4. 案例只含合成值；`bank.py` 既有的禁用鍵檢查原樣適用。
5. `oracle.py` 提供公開函式 `confirmation_violations(cases)`（回傳違反清單，訊息不重複值）；E2-3 的凍結腳本在執行案例之前呼叫它與 `bank.py` 的容器檢查。

**對 AC 的改變。** E2-4 新增 **AC(11)**：「`confirmation_violations` 依 CL-E2-6：缺少或多出頂層鍵、`kind` 不在列舉、任一 `kind` 的 `input` 或 `expected` 缺鍵、多出鍵或型別錯誤時各被拒絕；`input` 中的子結構與 `bank.py` 的檢查結果相同（以同一組合成案例證明）；每一種 `kind` 至少一個合格案例。案例的鍵集合寫在 worklog 的表中。」E2-3 AC(6) 的「OR-8 的確認案例不符」讀作「OR-8 的確認案例結構不合格（`confirmation_violations`）或結果不符」。E2-2 不變。

## 3. RS-48-02 → CL-E2-7

**(a) 現有形狀足以作為 OR-3／OR-4 的輸入**，以下列讀法（皆由 F-5、F-6 推得）：

1. 路段 i 的起點是前一路段的 `cum_length_m`（第一段為 0）；單向與方案 B 的範圍以「路段的終點大於全長的 80%」判定跨入的路段。
2. 對一個鄉鎮與窗 W ＝ [`earliest_departure`, `latest_arrival`]：與 W 重疊的時段全部採用；`pop` 是 `null` 的時段是 `R3_FORECAST_UNAVAILABLE`；W 中沒有被任何時段涵蓋的部分是 `R3_OUT_OF_COVERAGE`（「真實來源本身缺漏」，例如日期超出預報涵蓋區間，就以時段不與 W 重疊表示；時段清單仍非空）。
3. 路段的分類：鄉鎮中任一有高降雨機率（PoP ≥ 70）就是高降雨機率；否則任一缺漏（上一項的兩種，或 `towns` 是 `null`，或 (b) 的部分對應失敗）就是沒有降雨機率；否則取最高的 PoP 分類。原因代碼依 SPEC-RESOLUTION-001 §3.1 的順序取最前面的一個；v1 的題目都能估計 ETA（OR-5 的前提），所以 `R3_ETA_UNKNOWN` 不會出現。
4. OR-4 的時間不變核對把 W 中沒有被涵蓋的部分當成 `null` 分類；一個路段的鄉鎮在 W 內同時有非 `null` 的分類與沒有涵蓋的部分，就不是時間不變題（凍結時拒絕）。

**(b) v1 必須表示部分對應失敗。** 理由：F-5 的 FAIL 優先規則與 F-6「範圍內有任何高降雨機率路段是 FAIL」是已接受的策略定義，OR-9 要求 Oracle 套用同一個定義；以 `towns: null` 表示會使有高降雨機率鄉鎮的路段變成 UNKNOWN，以只列對得到的鄉鎮表示會使其餘鄉鎮沒有提醒時變成 PASS，兩者都與定義不同，而且凍結時無法察覺。所以：

1. `rule3_table.segments[]` 新增必填的布林鍵 `partially_unmapped`：路段有一部分對不到鄉鎮（界線之外，或對應的鄉鎮在預報中沒有地點），而其餘部分對得到 `towns` 所列的鄉鎮時是 `true`。
2. `towns` 是 `null` 時 `partially_unmapped` 必須是 `false`；`partially_unmapped` 是 `true` 時 `towns` 必須是非空清單、`town_null_reason` 必須是 `null`。
3. 在預報中沒有地點的鄉鎮不列進 `towns`（`forecast` 的每個被引用鄉鎮都要有時段，F-4 不變）；只有這種鄉鎮時整個路段是 `towns: null`、`town_null_reason: no_forecast_location`。
4. OR-3：`partially_unmapped` 是 `true` 時，`towns` 中有高降雨機率就是高降雨機率；否則是沒有降雨機率（`R3_AREA_UNMAPPED`，與其他缺漏原因依 §3.1 的順序取捨）。
5. 對應失敗的門檻（7.13 第 3 項「門檻的數值待定」）屬 W-E2-TOWN，不在本條。

**對 AC 的改變。** E2-2 新增 **AC(9)**：「`rule3_table` 的路段缺 `partially_unmapped`、它不是布林、`towns` 是 `null` 而它是 `true`、它是 `true` 而 `town_null_reason` 不是 `null` 時，各被拒絕；`towns` 是非空清單而它是 `true` 時接受。fixture 的每一個路段都有這個鍵。」E2-4 AC(2) 增加：「(a) 的四條讀法與 (b) 的 OR-3 各有案例：部分對應失敗而其餘鄉鎮有高降雨機率是 FAIL、沒有是 UNKNOWN（`R3_AREA_UNMAPPED`）；時段的 `pop` 是 `null` 是 `R3_FORECAST_UNAVAILABLE`；窗有一部分沒有被涵蓋是 `R3_OUT_OF_COVERAGE`；多種缺漏依 §3.1 的順序」；E2-4 AC(3) 增加：「窗內有一部分沒有被涵蓋、另一部分有非 `null` 的分類時拒絕」。

## 4. RS-48-03 → CL-E2-8

**裁決。** E2 的 Profile 的 `default_break_interval_min`、`default_break_duration_min` **都不得是 `null`**，必須是大於 0 的整數；格式層拒絕。理由：依 F-7，`null` 會使 A3 在每一題（`rest_policy = default` 時）都追問而成為 `no_answer`，這是可以機械預先擋下的凍結缺陷，與 CL-E2-3 對油箱容量與平均油耗的處理相同；BK-4 的 `hand_values` 與 CL-E2-4 的「預設休息」上界也以有值的預設休息為前提。只在 W-E2-BANK 時要求，會把一個已知的系統性失敗留給人工流程（fail open）。值本身仍由 acceptor 提供（既有的 B-E2-11），不是新的 acceptor 事項。

**對 AC 的改變。** E2-2 新增 **AC(10)**：「Profile 的兩個預設休息欄位任一是 `null`、不是整數或不大於 0 時被拒絕。」既有測試 `test_bk7_profile_default_breaks_may_be_null` 改為證明拒絕（E-5 只約束其他 Spec 的既有測試，這是 E2-2 自己的測試）。BK-7 讀作「預設休息必須有值」。

## 5. E2-2 的 correction cycle（給 Orchestrator）

依治理 §4（契約內的 rework；R1 的 PASS 不因此被改寫，修正之後以 R2 核對修正）。只修改 `experiments/e2/bank.py`、`tests/test_e2_bank.py`、`tests/fixtures/e2/` 與 `docs/governance/records/worklog/issue-48.md`；§6.0 的禁令與「不得修改」原樣適用。

| # | 修正 | 依據 | 影響的 AC |
| --- | --- | --- | --- |
| K-1 | `RULE3_SEGMENT_KEYS` 加入 `partially_unmapped` 與 CL-E2-7 (b) 第 1、2 項的檢查；fixture 的每一個路段加上 `"partially_unmapped": false`；新增 AC(9) 的測試 | CL-E2-7 | 新 AC(9)；AC(1)（封閉鍵集合） |
| K-2 | Profile 的兩個預設休息欄位不得是 `null`；改寫 `test_bk7_profile_default_breaks_may_be_null` 為拒絕的測試 | CL-E2-8 | 新 AC(10) |
| K-3 | `_road_events_violations`：`source_available = true` 而 `events` 是空清單時報出違反（R1-48-02）；新增單檔的測試 | BK-5；R1-48-02 | AC(4) |
| K-4 | worklog 的 fixture 檔數由 14 更正為 13（R1-48-01，Executor 的 P8；不改寫既有 commit） | R1-48-01 | — |

不在修正範圍：R1 技術備註中的 `Fraction(value)` 與 `Fraction(str(value))`（不是 finding，沒有 AC，也沒有 routing；不改）；C-3 的語法（TI-E2-TOWN-FMT）；`oracle_confirmation` 的內部結構（CL-E2-6，屬 E2-4）。R2 的範圍：K-1～K-4 與它們沒有使其他 AC 退步（pytest 全數通過；FM-6 不觸及）。高風險類別不變（H-3、H-2）。

## 6. RS-48-04 → TI-E2-TOWN-FMT

| 欄位 | 內容 |
| --- | --- |
| 內容 | 核對 `_TOWN_CODE`（`[0-9A-Za-z][0-9A-Za-z-]{0,31}`）與 `town_record_ref`（`{file, sha256, manual_check}`）是否相容於 W-E2-TOWN 的輸出；W-E2-TOWN 必須以代碼（不是中文名稱）表示鄉鎮，並寫定對應失敗的門檻（CL-E2-7 (b) 第 5 項） |
| Owner | Design Authority（W-E2-TOWN 的 derivation） |
| 時點 | SB-3 與 B-E2-5（鄉鎮界線檔）之後、W-E2-BANK 之前；不相容時以 SPEC-E2 的新版本在題庫凍結之前修改 |
| 現在 | 不改；E2-4 只把鄉鎮代號當作 `segments` 與 `forecast` 之間的不透明鍵，不受影響 |

## 7. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-E2-6 是 BK-1 與 OR-8 在 Ticket 之間的分工；CL-E2-7 是 BK-4 的 `rule3_table` 依已接受的規則 3 定義（`DESIGN.md` §4.2、SPEC-001 7.13、SPEC-RESOLUTION-001 §3.1）補足；CL-E2-8 是 BK-7 的值域收窄，理由是已實作的產品行為。指標、Oracle 的範圍、H2 都不變；CL-E2-1～CL-E2-5 不變。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、AB-11）。
- **Acceptor：不需要決定**；沒有新的 acceptor 事項。
- **Escalation：沒有。** E-DA/D1 不成立：RS-48-01 由匯入邊界（F-2）裁決；RS-48-02 由已接受的策略定義（F-5、F-6）裁決；RS-48-03 由產品行為（F-7）裁決。E-DA/D2 不成立：Reviewer 沒有推翻本 DA 的決定，這些是 routing signals。
- **Implementation readiness**：E2-1～E2-7 仍是 implementation-ready。E2-4 的派工 pack 附 CL-E2-6、CL-E2-7；E2-3 附 CL-E2-6；E2-2 的修正附 CL-E2-7、CL-E2-8 與第 5 節。
- **受影響的 evidence**：`99786a5` 的 R1 PASS 保留；修正之後的 subject 由 R2 審。FM-6、`E1-AP-v1`、`FM-20261120-01` 沒有觸及。

## 8. 執行紀錄

讀過：`audit/issue-48-c1-r1.md` 第 2～3 節；`worklog/issue-48.md` 的 D-48-\*、C-1～C-9；`experiments/e2/bank.py` 的常數、`_hand_values_violations`、`_rule3_table_violations`、`_town_record_violations`、`_confirmation_violations`、`profile_violations`、`_road_events_violations`、`_exact`；`tests/test_e2_bank.py` 的 Profile 與路況測試；`tests/fixtures/e2/E2-KEY-v1.json` 的開頭；`docs/spec/SPEC-001-plan-schema.md` 7.13；`planner/understand.py` 第 440～460 行與 `planner/profile.py` 的檔首；`derivation-spec-e2.md` 第 5、6、14 節。執行：`git log`、`git status --short`、`git ls-files tests/fixtures/e2`、`sha256sum`。沒有執行 pytest 或任何腳本。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有執行 `experiments/`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只 stage 本 record 與 `derivation-spec-e2.md`，本機 commit，不 push。

Decision: RS-48-01 → CL-E2-6（案例結構由 E2-4 定義並核對，DA 寫定約束；E2-4 新 AC(11)）；RS-48-02 → CL-E2-7（(a) 形狀足夠，四條讀法；(b) 新增必填 `partially_unmapped`，E2-2 新 AC(9)，E2-4 AC(2)、(3) 增加）；RS-48-03 → CL-E2-8（預設休息不得是 `null`，E2-2 新 AC(10)）；RS-48-04 → TI-E2-TOWN-FMT（DA，W-E2-TOWN 的 derivation 時）；R1-48-02 併入修正（K-3）；E2-2 需要 correction cycle（K-1～K-4）與 R2；E2-4 在 E2-2 結案後開始；沒有 escalation，沒有新的 acceptor 事項。
