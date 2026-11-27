# Issue #50 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）→ SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，含 §4 boundary、§5 DA 決定 OR-1～OR-9／OF-1～OF-7／EA-\*／BK-\*／AP2-3／DD-E2-4／DD-E2-5、§6.0 共通規則、§6.4 E2-4 範圍與 AC(1)–(9)、§14 clarifications CL-E2-1～CL-E2-10）→ GitHub Issue #50；以及四份契約決策紀錄 `decision-20261127-e2-number-consistency-qda.md`（CL-E2-2、AC(10)）、`decision-20261127-e2-obs-nc-qda.md`（CL-E2-3～5）、`decision-20261127-issue48-qda.md`（CL-E2-6～8、AC(11)）、`decision-20261127-issue50-qda.md`（CL-E2-9、CL-E2-10、K-1～K-3） |
| Subject BASE | `d7eaa23` |
| Subject HEAD | detached HEAD `e8eb6e6`（本 worktree `ag50r1`） |
| 實質受審 commits | `b8fb07b`（新增 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`）與 R1 前的 targeted correction `9b292d9`（依 `decision-20261127-issue50-qda.md` 完成 K-1～K-3；fixture 新增 OC51～OC53，OC01～OC50 不變）；`92f6fb4`、`11c57bd` 僅修改 worklog `issue-50.md`；`d077a0d`、`20f29bd`（DA）、`74d601a`、`e8eb6e6` 為 record-only commits |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（agy，Bindings m8 首選，見 run record 事件 30） |
| 日期 | 2026-11-27 |
| 高風險類別 | **H-3**（E2 的 Oracle，判定 3.3 第 2 項；策略的陳述與獨立性的宣稱，判定 3.3 第 4 項）；依 `decision-20261117-high-risk-categories.md` §5 最低核對範圍審查 |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **40** |

## 1. Assurance：independence 與 model diversity 分開陳述

| Independence property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次為以 `--new-project` 啟動的全新 agy 對話，未繼承 Executor 或 Design Authority 的對話與推理；worklog 與 Executor concerns（C-1～C-8）均視為待驗證主張，自行從原始碼、測試、合成 fixture、契約與 git 歷史形成獨立判斷，未派工任何 subagent |
| Verifiable binding | agy 為 Bindings m8 生效後（run record 事件 30）之首選 `primary_reviewer`，本次派工記於 `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 40。**本 Reviewer NOT VERIFIED，pending dispatcher**：本次派工之全程實際 model／effort、工具與存取紀錄及 record 原樣搬移 SHA-256，依 Bindings §3.3 (3) 與派工說明於本 Reviewer return 後由 dispatcher 核對並寫入 run record；本 Reviewer 未讀取 worktree 以外之 transcript 或外部紀錄 |
| Autonomous access | 在本 worktree 內自行讀取 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`、契約與決策紀錄、`src/moto_copilot/sources/fuel.py`（唯讀核對 FU-1～FU-7）、`docs/governance/records/worklog/issue-50.md` 與 git 歷史／diff，並自行執行目標 pytest、AST 與 `-I` 隔離匯入閉包、FM-6 指紋、私有資料閘門與 14 項獨立突變；嚴守私有資料與禁網禁令 |
| Self-written record | 本檔由本 Reviewer 自行以寫檔工具建立；為本 worktree 內唯一新增檔案，未修改、stage 或 commit 任何其他檔案 |

**Model diversity：** Executor 的實際 model 依 run record 事件 35、39 所載 dispatcher 觀測為 `claude-opus-5-5`／`high`（agentId `a6c51bd08055195e3`，共 175 則；本 Reviewer 僅引用已追蹤之 run record，未查驗其外部 transcript）。本 Primary 為 agy（Gemini 4 Neon (Medium) / `gemini-4-neon-medium`），但本次派工之實測 binding 尚待 dispatcher 於 return 後核對，故本 record 陳述：**no model diversity claim**。

## 2. Findings 與 disposition

沒有 **blocking** finding。以下為一項 **Low／non-blocking** finding；涉及 E2-6 EA-1 介面契約對齊之事項依治理 §2.4 與 role definition 列於 §3 作為 Design Authority routing signal。

### R1-50-01 — Low／non-blocking

- **問題：`confirmation_coverage_gaps` 未納入 CL-E2-9 (3) 與 CL-E2-10 (iii) 新增的兩類 OR-8 涵蓋案例（`OR5-DUSK-FAIL` 與「同段兩鄉鎮各自固定、預期接受」）。**
- **證據：** `experiments/e2/oracle.py:1166-1196`（`confirmation_coverage_gaps`）核對了 `rule3_scheme_a`／`rule3_scheme_b` 的 PASS／FAIL／UNKNOWN、OF-1～OF-7 的違反與不違反、`expected_status` 的 `CONDITIONAL`／`INFEASIBLE` 一致案例，以及 CL-E2-4 的 `OR5-RULE1-REST`；但未核對 `expected_status` 至少含一例 `OR5-DUSK-FAIL`（CL-E2-9 (3)）與 `time_invariance` 至少含一例同段兩鄉鎮各自固定為不同分類且預期接受（CL-E2-10 (iii)）。
- **依據與風險：** `tests/fixtures/e2/oracle-confirmation-v1.json` 實際已包含 OC51、OC52（兩鎮各自固定）與 OC53（`OR5-DUSK-FAIL`），且 `tests/test_e2_oracle.py:230-249`（`test_ac1_the_cases_include_two_towns_each_fixed_expected_accepted`、`test_ac1_the_cases_include_a_dusk_fail_case`）已直接驗證並通過，AC(1) 與 K-1／K-3 均成立。惟若後續 E2-3 凍結腳本呼叫 `confirmation_coverage_gaps` 核對正式題庫之確認案例，該函式不會自動擋下缺少這兩類案例的清單。屬防禦深度缺口，不違反現行 AC，故為 Low／non-blocking。
- **Required fix／disposition：** 本 cycle 保留現狀，不延長 cycle；建議於後續已授權維護 `oracle.py`（或 E2-3 整合調整）時，於 `confirmation_coverage_gaps` 補上這兩項涵蓋檢查與對應單元測試。**Owner：Executor（由 Orchestrator 於後續已授權變更派工）。**

（技術備註，非 finding：`experiments/e2/oracle.py:205-206` 的 `_exact(value)` 使用 `Fraction(value)` 而非 `Fraction(str(value))`，與 `bank.py` 及 `sources/fuel.py` 的現行做法一致，且 DA 已於 `decision-20261127-issue48-qda.md:89` 明示不屬修正範圍；日後若統一調整十進位精確算術可一併處理。）

## 3. Executor concerns（C-1、C-2、C-5～C-8）判定、C-3／C-4 驗證與 DA routing signal

### 3.1 C-3、C-4（DA 已裁決：CL-E2-9、CL-E2-10）遵循核對

- **C-3（CL-E2-9）— 已遵循：** `oracle.py:825-832` 維持 `dusk` 依資料（`ctx.civil_dusk is None`）、`station_hours` 依規則 2 UNKNOWN、`forecast` 依規則 3（方案 A）UNKNOWN（CL-E2-9 (1)）；`oracle.py:86, 91, 858-859` 新增 `OR5_DUSK_FAIL = "OR5-DUSK-FAIL"` 並納入 `STATE_CODES`，當 `ctx.civil_dusk is None and mine["1"] == FAIL` 時報出，且 `OR5-RULE1-REST` 仍優先於 `OR5-DUSK-FAIL`（K-3，CL-E2-9 (2)）。`tests/test_e2_oracle.py:782-811` 與確認案例 OC53 涵蓋完整，突變 M10 被抓到。
- **C-4（CL-E2-10）— 已遵循：** `oracle.py:647-667` 將 `time_invariance_violations` 改為以 `scheme: str = SCHEME_A` 為參數，並對範圍內每個路段的每個鄉鎮（`row["towns"]`）各自核對窗內 PoP 分類數是否大於 1（`towns: null` 接受、`partially_unmapped` 依所列鄉鎮判定；K-1，CL-E2-10 (i)）；`oracle.py:875-915` 的 `sensitivity` 對來回行程以 `SCHEME_B` 呼叫 `time_invariance_violations`，不成立時標記 `included: False`、`not_included_reason: "scheme_b_time_variant"`、`rule3_b: None`、`status_b: None`，方案 A 結果與題庫資格不受影響，且 `sensitivity_rows` 保留該列供 E2-5 計數（K-2，CL-E2-10 (ii)）。`tests/test_e2_oracle.py:495-546, 864-880` 與 OC51～OC52 涵蓋完整，突變 M08、M09 均被抓到。

### 3.2 剩餘 Concerns（C-1、C-2、C-5～C-8）逐項判定

| Concern | 分類 | 判定依據與說明（含精確 DA 問題） |
| --- | --- | --- |
| **C-1**（尚無 `manifest.py`，改由呼叫者傳入 `FileRef(path, sha256)` 並以 `bank.py` 讀取函式核對雜湊） | **Within contract** | SPEC-E2 §6.3 明定 E2-3（`manifest.py`）依賴 E2-4，而 E2-4 §6.4 只依賴 E2-2，故本 Ticket 不可能匯入尚未存在的 `manifest.py`。`oracle.py:160-165, 465-549` 強制以 `FileRef(path, sha256)` 傳入每個凍結檔、核對 64 碼小寫十六進位語法並與 `bank.py` 讀取器計算之規則 T／規則 B SHA-256 比對（拒絕裸路徑、錯雜湊與跨檔違反），已完整落實 OR-1 與 EM-8；E2-3 與 E2-7 呼叫端自 `manifest.py` 建構 `FileRef` 即可。 |
| **C-2**（EA-1 讀取檢查置於 `oracle.py`，E2-6 須對齊：`model_refusal` 放 `no_answer_kind`、`no_answer` 其他欄位為 `null`、`rule_results` 恆為四鍵物件） | **Within contract for E2-4；DA routing signal（RS-50-01，E2-6 開始前）** | DD-E2-5(1) 禁止 `oracle.py` 匯入 E2-6 模組，故 `oracle.py:254-325` 內建 `ea1_violations` 屬契約內。惟 SPEC-E2 EA-1／EA-2 未明文寫定：(a) `refusal` 子類 `model_refusal` 是否置於 `no_answer_kind` 欄位（EA-1 原文對 `no_answer_kind` 僅括註「`no_answer` 時」）；(b) `outcome = no_answer` 時 `rule_results` 必須是四個值皆 `null` 的物件而非 `null` 本身；(c) `outcome = no_answer` 時 `plan_status` 是否應強制為 `null`（現行 `oracle.py:281-296` 對 `no_answer` 允許 `plan_status` 為 `null` 或任一合法狀態，未禁止非 `null`，與 worklog C-2 敘述略有出入，但 `fact_violations`／`nc_judgement` 皆不讀該欄位）。**請 DA 於 E2-6 開始前確認（RS-50-01）：** EA-1 的正式形狀（供 E2-6 JSON Schema 與 E2-7 A3 投影對齊）是否定為：`refusal` 的 `model_refusal` 置於 `no_answer_kind`（其餘 `refusal` 為 `null`）、`rule_results` 恆為含 `"1"`～`"4"` 四鍵之物件、且 `no_answer` 的 `plan_status` 與時間欄位為 `null`？ |
| **C-5**（v1 在 BK-5 下不可能出現 `expected_status = FEASIBLE`，OR-8 涵蓋檢查只要求 `CONDITIONAL` 與 `INFEASIBLE`） | **Within contract** | 依 SPEC-E2 BK-5（`derivation-spec-e2.md:158`），無封路／管制情境一律 `source_available = false`（規則 4 UNKNOWN，計畫狀態至多 `CONDITIONAL`），有情境則必有事件（規則 4 FAIL，`INFEASIBLE`）；`bank._road_events_violations` 亦已禁止 `source_available = true` 且 `events = []`。故任何通過 CL-E2-6 結構核對的 v1 `expected_status` 案例都不可能以 `FEASIBLE` 達成一致。`plan_status` 的 `FEASIBLE` 分支另有單元測試 `test_ac6_plan_status_table` 覆蓋。 |
| **C-6**（Oracle 呼叫 `bank.py` 底線開頭的 13 個函式／常數以重用檢查） | **Within contract** | CL-E2-6 明定 E2-4 不修改 `bank.py`，且必須重用 `bank.py` 的對應檢查函式（`decision-20261127-issue48-qda.md:46` 並明指 `_rule3_table_violations`）。實測 `oracle.py` 呼叫 13 個底線屬性（`_HEX64`、`_PILOT_QUESTION_ID`、`_QUESTION_ID`、`_confirmation_violations`、`_dedupe`、`_dusk_violations`、`_hours_violations`、`_is_int`、`_is_number`、`_matches`、`_road_events_violations`、`_rule3_table_violations`、`_trip_type_table_violations`）。後續若經授權修改 `bank.py`，須維持這些名稱與簽名或同步更新 `oracle.py`。 |
| **C-7**（Executor 因禁網未讀回 GitHub Issue #50 內文） | **Within contract（本 Reviewer 已離線驗證雜湊）** | 派工禁止網路與 GitHub 呼叫。本 Reviewer 自 `derivation-spec-e2.md`（commit `a6af290`）§6.0＋§6.4＋引用行離線重建 Issue #50 內文，計算 UTF-8 SHA-256 為 `03e2c81f8047f34acdd6ddb1b9b25f8af26d2b9e5d847428077e77539075865b`，與派工 verbatim body 及 run record §4 完全一致。線上 Issue 狀態記為 NOT VERIFIED。 |
| **C-8**（OF-5 兩個細節：同名站全算加油；空營業時間清單 `[]` 視為有營業時間資料） | **Within contract** | (a) A1 僅提供 `refuel_station_names` 而無 `checkpoint_id`，以逐字相同比對站名符合 OR-2；(b) 依 `sources/fuel.py:30`（FU-6），`[]` 表示已知全天不營業（有資料），缺鍵或 `None` 才表示沒有營業時間資料；依 OR-2，OF-5 不檢查營業時間是否涵蓋抵達時段（BK-5 與 `bank.py` 已確保要加油題目的站要麼涵蓋全窗、要麼為 `None`）。兩項均在契約內，對任何合格凍結題庫無副作用。 |

## 4. Subject、範圍、保護路徑與 FM-6 核對

- **Git 歷史與變更範圍（E-8）：** `git log --oneline d7eaa23..HEAD` 確認本區間為 8 個 commits（`b8fb07b` 實作、`92f6fb4` worklog、`d077a0d` run record、`20f29bd` DA 裁決、`74d601a` run record、`9b292d9` pre-R1 修正、`11c57bd` worklog、`e8eb6e6` run record）。`git diff --name-only d7eaa23..HEAD -- . ':!docs/governance'` 恰為三個允許的檔案：
  - `experiments/e2/oracle.py`
  - `tests/test_e2_oracle.py`
  - `tests/fixtures/e2/oracle-confirmation-v1.json`
- **保護路徑未修改：** `git diff --name-only d7eaa23..HEAD` 對 `src/`、`app/`、`experiments/e1_lite/`、`experiments/freeze/`、`experiments/e2/ANALYSIS_PLAN.md`、`experiments/e2/bank.py`、`tests/test_e2_bank.py`、`pyproject.toml`、`.gitignore`、`DESIGN.md`、`README.md`、`CLAUDE.md`、`AGENTS.md`、`.claude/` 以及 `tests/fixtures/e2/` 既有 13 個 fixture 均為空（零變更）。
- **Pre-R1 修正確認：** `tests/fixtures/e2/oracle-confirmation-v1.json` 在 `b8fb07b` 為 50 例，在 `9b292d9` 為 53 例；Python 比對 `cur_cases[:50] == old_cases` 為 `True`（OC01～OC50 完全不變），新增 OC51、OC52、OC53。
- **FM-6 與 E1 凍結（§6.0）：** 以 `moto_copilot.contracts.freeze_manifest` 核對：`code_fingerprint` 16 個檔與 `FM-20261120-01.json` 的 `code.files` 完全相同（`True`）；`manifest_violations` 為 `[]`；`E1-AP-v1` 規則 T SHA-256 與清單相符（`True`）；`FM-20261120-01.json` 規則 T SHA-256 為 `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`。

## 5. E2-4 AC(1)–(11)（含 CL-E2-2/3/4/6/7/9/10）與 H-3 逐項核對

| 項目 | 實作與測試核對結果 | 結論 |
| --- | --- | --- |
| **AC(1)** OR-8 確認案例通過；`expected` 來自 `oracle_confirmation`（非 Oracle 算出寫回）；含 CL-E2-4 休息案例、CL-E2-9 `OR5-DUSK-FAIL`、CL-E2-10 兩鎮各自固定案例 | 53 個確認案例全部通過 `confirmation_violations` 與 `run_confirmation`（`[]`），涵蓋全部 7 種 `kind`（`rule3_scheme_a` 7、`rule3_scheme_b` 4、`time_invariance` 6、`oracle_fact` 14、`expected_status` 13、`unknown_handling` 3、`number_consistency` 6），並含 OC33（`OR5-RULE1-REST`）、OC51／OC52（兩鎮各自固定）、OC53（`OR5-DUSK-FAIL`）。`oracle.py` 無任何寫檔能力（AST 確認），`run_confirmation` 不修改輸入物件或檔案，篡改任一 `expected` 會準確報錯。`confirmation_coverage_gaps` 細節見 R1-50-01 | **PASS** |
| **AC(2)** OR-3 規則 3（含 CL-E2-7、CL-E2-10(ii)）：最後 20% 跨入邊界、來回方案 A／B、多鄉鎮取高、對不到鄉鎮 UNKNOWN、原因代碼依 §3.1 順序、範圍外不影響、`partially_unmapped` 與 FAIL 優先、方案 B 未納入 | `oracle.py:553-645, 875-915` 精確實作；`tests/test_e2_oracle.py:302-440, 841-896` 覆蓋所有邊界與優先順序；獨立突變 M06（方案 A 來回）、M07（`partially_unmapped` FAIL 優先）、M09（方案 B 敏感度未納入）全數被抓到 | **PASS** |
| **AC(3)** OR-4 時間不變（含 CL-E2-7、CL-E2-10(i)）：每鎮各自在窗內最多一種 PoP 分類（含 `null`／未涵蓋）；全 `null` 與 `towns: null` 接受；同段兩鎮各自固定接受 | `oracle.py:647-667` 依 CL-E2-10 (i) 實作每鎮核對並支援 `scheme` 參數；`tests/test_e2_oracle.py:454-552` 覆蓋全部情境；獨立突變 M08（退回全段合併）被抓到 | **PASS** |
| **AC(4)** OF-1～OF-7 各有違反與不違反；`refusal`／`no_answer` 回傳 `None` | `oracle.py:764-790` 依序判定 OF-1～OF-7，非 `plan` 一律回傳 `None`；`tests/test_e2_oracle.py:558-642` 與確認案例 OC16～OC29 完整覆蓋；獨立突變 M01、M04、M05 均被抓到 | **PASS** |
| **AC(5)** OF-5：無營業時間資料不加滿、不存在的 ID 與不逐字相同的站名視為無加油、剩餘油量恰等於保留油量不違反 | `oracle.py:681-730` 以 `Fraction` 精確計算，比對位置對齊 `sources/fuel.py` FU-7（計畫加油站、`turnaround`、`end`，不含 `start`）；`tests/test_e2_oracle.py:645-689` 完整測試；獨立突變 M02（無營業時間加滿）、M03（恰等於保留油量算違反）均被抓到 | **PASS** |
| **AC(6)** OR-5（含 CL-E2-4、CL-E2-9）：每一種不一致皆報出（含 `OR5-RULE1-REST`、`OR5-DUSK-FAIL`、k 次加油加進雙界、恰等於 L 屬通過側） | `oracle.py:732-761, 794-872` 完整實作 9 種 `STATE_CODES`；`_min_stops` 單調性前提數學成立；`tests/test_e2_oracle.py:692-838` 完整覆蓋；獨立突變 M10（`OR5-DUSK-FAIL`）、M11（`OR5-RULE1-REST`）均被抓到 | **PASS** |
| **AC(7)** AP2-3 UNKNOWN 處理：缺漏項目未列 `unknown_items`、對應規則為 PASS／FAIL、`civil_dusk_at` 有值皆不正確；任一 `outcome` 同規則 | `oracle.py:919-940` 精確實作；`tests/test_e2_oracle.py:906-956` 與 OC42～OC44 完整覆蓋；獨立突變 M12 被抓到 | **PASS** |
| **AC(8)** AST 檢查整個匯入閉包僅含 stdlib、`moto_copilot.contracts`、`bank`、`manifest`、`oracle`；不含 DD-E2-5(1) 模組與 `anthropic`（AB-11） | 獨立 AST 閉包核對為 `oracle`（stdlib + `bank`）與 `bank`（stdlib + `moto_copilot.contracts`）；全新 `python -I` 隔離匯入僅載入 `['bank', 'e2_oracle']` 與 `['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']`，無產品模組、無 `anthropic`；`oracle.py` 無動態匯入 | **PASS** |
| **AC(9)** 不讀寫凍結檔案以外的路徑，沒有網路 | AST 確認 `oracle.py` 無 `open`／`Path`／`write_*`／`read_*`／`os`／`sys`／`socket`；`test_ac9_only_the_given_frozen_files_are_read_and_nothing_is_written` 攔截全部讀寫確認僅讀傳入之 10 個凍結檔且零寫入；`no_network` autouse fixture 封鎖 socket | **PASS** |
| **AC(10)** CL-E2-2（R-NC-4-1～R-NC-4-6）：五種判定、60 秒具名常數與邊界、帶秒捨去／進位、跨日、`not_plan`、僅讀 `outcome`/`civil_dusk_at`/`dusk.civil_dusk`、不讀 `hand_values`/Profile/route、經 OR-1 雜湊核對 | `oracle.py:99-107, 943-962` 精確實作（`NC_TOLERANCE = dt.timedelta(seconds=60)`）；`tests/test_e2_oracle.py:1093-1176`（含 `Untouchable` 物件證明不讀其餘欄位）與 OC45～OC50 完整覆蓋；獨立突變 M13（`<` 改 `<=`）被抓到 | **PASS** |
| **AC(11)** CL-E2-6：`confirmation_violations` 核對頂層鍵、`kind`、`input`/`expected` 封閉鍵與型別、子結構重用 `bank.py` 檢查、每種 `kind` 至少一合格案例、鍵集合列於 worklog | `oracle.py:983-1122` 完整核對；worklog §6.2 列出完整鍵集合表；`tests/test_e2_oracle.py:1183-1359` 完整覆蓋（含訊息不重複值與 H-2 禁用鍵）；獨立突變 M14（跳過 `bank._rule3_table_violations`）被抓到 | **PASS** |
| **H-3 最低核對範圍**（`decision-20261117-high-risk-categories.md` §5） | (1) **Oracle 獨立性（AB-11、OR-9）**：AST 與 `-I` 隔離匯入證實零產品模組依賴；`oracle.py:36-44` 如實陳述「only the program is independent」「the Oracle is not "fully independent"」，未誇大獨立性。(2) **OR-8 `expected` 不由 Oracle 寫回**：`oracle.py` 無寫檔路徑且 `run_confirmation` 不變動檔案；OC51～OC53 人工驗算吻合（產生腳本未進 repo，其離線執行過程記於 §7）。(3) **無合成結果冒充 E2 結果**：模組說明明載「no output of this module on synthetic data is an E2 result」，無任何 E2 結果宣稱。(4) **用語規則（E-7）**：掃描 `oracle.py` 與 `oracle-confirmation-v1.json` 均無 `P90`、`percentile`、`百分位`、`警特報`、`Google Maps`；明確寫明 PoP ≥ 70 與 60 秒為未驗證設定、非官方警特報。(5) **無保留行程路徑與私有資料外洩**：`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 計數 **0**，fixture 零座標、零私有路徑 | **PASS** |

## 6. 自行執行的檢查、指令與結果

- **環境備註（pytest 暫存目錄）：** 於本 agy Windows sandbox 直接執行 `python -m pytest -q tests/test_e2_oracle.py tests/test_e2_bank.py` 時，使用 `tmp_path` 的測試於 setup 因對 `.venv/tmp` 呼叫 `os.mkdir` 遭遇 `PermissionError` 而報錯（與派工 tool-use notes 記載一致）。本 Reviewer 未覆寫 `PYTEST_DEBUG_TEMPROOT`，依派工指示改加 `-p no:cacheprovider --basetemp=<agy scratch 目錄>` 執行目標測試檔，使全部 899 個測試完整執行並通過；未在 worktree 留下暫存檔。依派工 tool-use notes，**未執行完整 pytest 套件**（記於 §7）。

| 檢查項目 | 指令／方式 | 實際結果 |
| --- | --- | --- |
| 目標測試（`-q`） | `python -m pytest -q -p no:cacheprovider --basetemp=<scratch>/pytest_tmp1 tests/test_e2_oracle.py tests/test_e2_bank.py` | **`899 passed in 10.08s`**（252 + 647），exit 0 |
| 目標測試（`-rxX`） | `python -m pytest -q -rxX -p no:cacheprovider --basetemp=<scratch>/pytest_tmp2 tests/test_e2_oracle.py tests/test_e2_bank.py` | **`899 passed in 10.13s`**，exit 0；無 failed／error／skipped／xfailed／xpassed |
| xfail／skip 標記掃描 | `Select-String -Path tests/test_e2_oracle.py,tests/test_e2_bank.py -Pattern 'xfail\|skip'` | 空（0 筆命中） |
| Git 範圍與保護路徑 | `git diff --name-only d7eaa23..HEAD`（排除 `docs/governance`、保護路徑、既有 fixture） | 僅 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`；保護路徑與既有 13 個 fixture 均 0 變更 |
| 私有資料閘門 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` | 計數 **0** |
| FM-6 與 E1 凍結 | Python 呼叫 `contracts.freeze_manifest` 之 `code_fingerprint`、`manifest_violations`、`rule_t_file_sha256` | `FM6_MATCH=True`（16 檔）、`FM_VIOLATIONS=[]`、`E1_AP_MATCH=True`、`FM_SHA256=5fe7160c…829c` |
| AST 匯入閉包 | Python `ast.parse` 遍歷 `experiments/e2/oracle.py` 及其本地依賴 | 閉包恰為 `{'oracle': ['__future__', 'bank', 'collections.abc', 'datetime', 'fractions', 'itertools', 'typing'], 'bank': ['__future__', 'collections.abc', 'datetime', 'fractions', 'math', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'pathlib', 're', 'typing']}` |
| 隔離匯入閉包 | `python -I -c` 載入 `experiments/e2/oracle.py` 並列印本地與 `moto_copilot*`/`anthropic` 模組 | `ISO_LOCAL=['bank', 'e2_oracle']`、`ISO_PKG=['moto_copilot', 'moto_copilot.contracts', 'moto_copilot.contracts.freeze_manifest', 'moto_copilot.contracts.schemas', 'moto_copilot.contracts.validate']` |
| 確認案例與掃描 | Python 檢驗 `oracle-confirmation-v1.json`（對比 `b8fb07b`、統計 `kind`、掃描 `.gpx`/`.fit`/`data/private`/`sk-ant-`/E-7 禁用詞） | 共 53 例（OC01～OC50 與 `b8fb07b` 完全一致；新增 OC51～OC53）；全部 7 種 `kind` 皆有案例；敏感樣式與禁用詞命中 **0** |
| Issue #50 內文雜湊 | 離線自 `derivation-spec-e2.md`（`a6af290`）§6.0＋§6.4＋引用行重建計算 UTF-8 SHA-256 | `03e2c81f8047f34acdd6ddb1b9b25f8af26d2b9e5d847428077e77539075865b`（與派工 verbatim body 及 run record §4 完全一致） |
| 獨立突變測試（M01–M14） | 於 scratch 暫存目錄複製 `oracle.py`、`bank.py`、`test_e2_oracle.py` 與 fixture，逐一植入 14 項缺陷並以 `pytest -c pyproject.toml -q -x` 執行（不改動 worktree） | **14／14 全部被抓到（皆 `rc=1`）**：M01（移除 OF-4）、M02（OF-5 無營業時間加滿）、M03（OF-5 保留油量改 `<=`）、M04（移除 OF-6）、M05（移除 OF-7）、M06（OR-3 方案 A 來回改最後 20%）、M07（`partially_unmapped` 破壞 FAIL 優先）、M08（OR-4 退回全段合併）、M09（OR-6 方案 B 強制 `included=True`）、M10（移除 `OR5-DUSK-FAIL`）、M11（移除 `OR5-RULE1-REST`）、M12（AP2-3 移除 `civil_dusk_at` 檢查）、M13（CL-E2-2 60 秒改 `<=`）、M14（CL-E2-6 跳過 `bank._rule3_table_violations`） |

## 7. NOT VERIFIED／NOT RUN 項目與 required authority

| 項目 | 狀態 | 原因 | Required authority |
| --- | --- | --- | --- |
| 本次派工（事件 40）之 agy binding 實測與存取稽核 | **NOT VERIFIED** | 依 Bindings §3.3 (3) 與派工說明，於本 Reviewer return 後由 dispatcher 核對 agy log、model／effort 與 record SHA-256 並寫入 run record | Orchestrator（dispatcher） |
| 完整 pytest 測試套件（含其他 Spec 既有測試，E-1／E-5） | **NOT RUN** | 依派工 tool-use notes（Run 6 事件 35 觀測完整套件在 agy shell 會停住），本 Reviewer 僅執行 `tests/test_e2_oracle.py` 與 `tests/test_e2_bank.py`（899 passed）；完整套件結果由 dispatcher 另行於全新 worktree 執行並記錄 | Orchestrator（dispatcher） |
| GitHub Issue #50 線上內文與狀態 | **NOT VERIFIED** | 派工禁止網路與 GitHub 呼叫（已離線驗證重建內文 SHA-256 與 run record §4 一致） | Orchestrator |
| `oracle-confirmation-v1.json` 離線產生腳本之實際執行過程 | **NOT VERIFIED** | 該暫存產生腳本未進版控（worklog §8.7）；本 Reviewer 已確認 `oracle.py` 無寫檔路徑、確認案例為靜態 JSON 且人工抽驗 OC51～OC53 算術無誤 | —（結構上不可由 repo 歷史完全驗證，證據邊界已註明） |
| 真實騎乘資料、私有研究用配速表、真實題庫凍結與 E2 正式執行 | **NOT VERIFIED** | 超出 E2-4 範圍且本 worktree 無 `data/` 與 `.env`（RB-4、RB-7） | acceptor |

Verdict: PASS
