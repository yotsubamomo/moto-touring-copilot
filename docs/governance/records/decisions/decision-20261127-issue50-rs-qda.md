# Decision record — Issue #50（E2-4）R1 的 RS-50-01 與 R1-50-01（CL-E2-11）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue50-rs-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；預設 mapping，不是 escalation。binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 41～42（HEAD `8012f6e`，branch `oc1-run7-e2`） |
| 處理的事項 | `docs/governance/records/audit/issue-50-c1-r1.md`（agy `gemini-4-neon-medium`，Verdict PASS，0 blocking，Low R1-50-01）第 3.2 節 C-2 列的 routing signal RS-50-01（EA-1 的正式形狀，E2-6 開始之前）；以及 R1-50-01 是否併入修正 |
| 受審 subject | `9b292d9`（#50 在 R1 之前的修正之後）的 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json` |
| 所屬 Spec | SPEC-E2 v1（`derivation-spec-e2.md`；本 record 之前的 SHA-256 `1617d466…a7e73`）。裁決是 clarification **CL-E2-11**（治理 §5.3 第 2 類），追加於第 14 節 |
| Outcome Contract | OC-1，acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |

## 0. 結論

| 事項 | 處置 |
| --- | --- |
| RS-50-01 (a) | **在契約內，照現行實作寫定**：`no_answer_kind` 承載兩種非計畫結果的子類；`refusal` 時只能是 `model_refusal` 或 `null`；`plan` 時是 `null` |
| RS-50-01 (b) | **在契約內，照現行實作寫定**：`rule_results` 一律是恰有 `"1"`～`"4"` 四個鍵的物件，值可以是 `null`；`rule_results` 本身不得是 `null` |
| RS-50-01 (c) | **CL-E2-11 寫定為必須，並要求 `oracle.py` 拒絕**：`no_answer` 與 `model_refusal` 的答案，`plan_status`、四個時刻、`explanation` 是 `null`，兩個加油清單與 `unknown_items` 是空清單，`rule_results` 四個值都是 `null` |
| R1-50-01 | **併入同一次修正**（`oracle.py` 本來就要改，成本小，且 E2-3 的凍結腳本會依賴這個函式） |
| #50 | **需要一次 correction 與 R2**（K-1、K-2，第 3 節） |
| E2-6、E2-7 | 各新增一項 AC（第 4 節） |

沒有 E-DA/D1；不需要 acceptor。

## 1. 自行核對的事實（HEAD `8012f6e`；只讀，沒有執行）

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | EA-1 有 15 個鍵，只有一個子類欄位 `no_answer_kind`（SPEC-E2 EA-1 寫「`no_answer` 時」）；EA-2 另寫 `refusal` 的子類 `model_refusal` | `derivation-spec-e2.md` EA-1、EA-2；`oracle.py` 第 110～120 行 |
| F-2 | `ea1_violations`：`no_answer` 時 `no_answer_kind` 必須在 `NO_ANSWER_KINDS`；`refusal` 時是 `null` 或 `model_refusal`；`plan` 時必須是 `null`。`rule_results` 必須是恰有四個鍵的物件，值是 PASS／FAIL／UNKNOWN 或 `null`。`plan` 的 `plan_status` 必須是 `FEASIBLE`／`CONDITIONAL`，`refusal` 是 `INFEASIBLE` 或 `null`；**`no_answer` 的 `plan_status` 與其他欄位沒有限制** | `oracle.py` 第 253～325 行 |
| F-3 | 評分只在 `outcome = plan` 時讀事實（OF-1～OF-7）與數字一致率；`no_answer` 不進任何分子（EA-2、CL-E2-2 的 NC-3）。AP2-3 對任何 `outcome` 都判定 UNKNOWN 處理：它讀 `unknown_items`、`rule_results`、`civil_dusk_at` | SPEC-E2 EA-2、AP2-3；CL-E2-2 |
| F-4 | EA-2 的 `no_answer` 子類 `invalid_output`、`truncated`、`turn_limit` 沒有合格的 LLM 輸出；`output_validation_error` 的產品規則是「沒通過時回報輸出驗證錯誤，不顯示計畫狀態」 | SPEC-E2 EA-2；`DESIGN.md` §4.2「計畫狀態」一段 |
| F-5 | E2-7 的端到端測試以 `oracle` 子命令評分 Runner 留存的答案（E2-7 AC(1)）；E2-3 的凍結腳本依 CL-E2-6 (3) 在執行確認案例之前核對它們 | SPEC-E2 第 6.7 節；CL-E2-6 |
| F-6 | `confirmation_coverage_gaps` 不要求 CL-E2-9 (3) 的 `OR5-DUSK-FAIL` 案例與 CL-E2-10 (iii) 的「兩個鄉鎮各自固定、預期接受」案例；fixture 已含 OC51～OC53，測試另外直接核對 | R1 record R1-50-01；`oracle.py` 第 1166 行起 |

## 2. 裁決：CL-E2-11（EA-1 的正式形狀）

**(a) 子類的位置。** `no_answer_kind` 是兩種非計畫結果共用的子類欄位：`outcome = no_answer` 時必須是 `NO_ANSWER_KINDS` 之一；`outcome = refusal` 時是 `model_refusal`（API 的 `refusal` 停止原因）或 `null`（語言模型以 JSON 宣告不可行或拒絕規劃、或 A3 的不可行報告）；`outcome = plan` 時是 `null`。依據：EA-1 只有這一個子類欄位（F-1），另加欄位會改變 15 個鍵的封閉集合與 E2-2、E2-4 的既有設計，沒有好處。欄位名稱不改，它的意思是「非計畫結果的子類」。**現行實作在契約內。**

**(b) `rule_results`。** 一律是恰有 `"1"`～`"4"` 四個鍵的物件，每個值是 `PASS`／`FAIL`／`UNKNOWN`／`null`；物件本身不得是 `null`。依據：EA-1 寫「規則 1–4 各為 PASS／FAIL／UNKNOWN／`null`」，`null` 屬於各規則的值；CL-E2-3 (2) 已寫「四項都是 `null`」。**現行實作在契約內。**

**(c) 沒有內容的答案的欄位。** `outcome = no_answer`，或 `outcome = refusal` 而 `no_answer_kind = model_refusal` 時：`plan_status`、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`、`civil_dusk_at`、`explanation` 都是 `null`；`refuel_checkpoint_ids`、`refuel_station_names`、`unknown_items` 都是空清單；`rule_results` 的四個值都是 `null`。**`oracle.py` 必須拒絕不符的答案**（修正 K-1）。依據：這些答案沒有合格的輸出可以取值（F-4）；`no_answer` 的 `plan_status` 有值會與「不顯示計畫狀態」矛盾，也會讓讀者把它當成某種狀態；AP2-3 對任何 `outcome` 都讀 `unknown_items`、`rule_results`、`civil_dusk_at`（F-3），所以從無效輸出帶出的值會改變 UNKNOWN 處理正確率的結果。把限制寫在 Oracle 的讀取檢查裡，E2-6、E2-7 產生的每一個答案就由同一個函式核對，不必各寫一套（F-5）。

**其他 `refusal`**（`no_answer_kind = null`）：`plan_status` 是 `INFEASIBLE` 或 `null`（現行，不變）；其他欄位照答案的內容，A3 的部分依 (d)。

**(d) A3 的不可行報告**（補足 EA-3、CL-E2-3）：`outcome = refusal`、`no_answer_kind = null`、`plan_status = INFEASIBLE`；`rule_results`、`unknown_items` 依 CL-E2-3 (2)、(3) 取自代表候選；`departure_at`、兩個抵達時刻、`civil_dusk_at` 是 `null`，兩個加油清單是空清單（不可行報告不是建議，沒有計畫的時刻與加油安排）；`explanation` 是不可行報告的 `summary`。

## 3. #50 的 correction（R1 PASS 之後；之後 R2）

只修改 `experiments/e2/oracle.py`、`tests/test_e2_oracle.py`、`tests/fixtures/e2/oracle-confirmation-v1.json`（只在需要時）與 `docs/governance/records/worklog/issue-50.md`；§6.0 的禁令與「不得修改」原樣適用。

| # | 修正 | 依據 | 影響的 AC |
| --- | --- | --- | --- |
| K-1 | `ea1_violations` 依 CL-E2-11 (c) 拒絕 `no_answer` 與 `model_refusal` 的答案中任一個非 `null` 的 `plan_status`、時刻或 `explanation`、非空的兩個加油清單或 `unknown_items`、非 `null` 的 `rule_results` 值；訊息不重複值。測試：每一個欄位各一例被拒絕；全部為 `null`／空時接受；`no_answer_kind = null` 的 `refusal` 不受影響；既有測試與確認案例中違反 (c) 的答案改為符合 (c) | CL-E2-11 (c) | 新增 E2-4 **AC(12)**：「`ea1_violations` 依 CL-E2-11：(a)、(b) 的現行檢查；(c) 的每一個欄位各有被拒絕的案例」。AC(4)（`refusal`／`no_answer` 不判定事實）不變 |
| K-2 | `confirmation_coverage_gaps` 另要求：至少一個 `expected_status` 案例的預期代碼含 `OR5-DUSK-FAIL`；至少一個 `time_invariance` 案例，範圍內有一個路段的兩個鄉鎮各自在窗內只有一種、而且彼此不同的分類，預期 `time_invariant = true`。測試：缺任一種時報出缺口（R1-50-01） | CL-E2-9 (3)、CL-E2-10 (iii)；R1-50-01 | E2-4 AC(1) 讀作「OR-8 的確認案例通過，而且 `confirmation_coverage_gaps` 涵蓋 CL-E2-4、CL-E2-9 (3)、CL-E2-10 (iii) 所要求的案例種類」 |

R2 的範圍：K-1、K-2，以及它們沒有使其他 AC 退步（pytest 全數通過；匯入閉包不變；FM-6 不觸及）。高風險類別不變（H-3）。不在修正範圍：R1 的技術備註 `Fraction(value)`（不是 finding，DA 先前已決定不改）；C-1、C-5～C-8（R1 判為在契約內）。

## 4. 對 E2-6、E2-7 的 AC

- **E2-6 新增 AC(10)**：「A1、A2 的路徑產生的每一個 EA-1（加上 Runner 填入的 `group`、`status_origin`）都通過 `oracle.ea1_violations`（CL-E2-11）。以合成的回應證明：API 的 `refusal` 停止原因是 `outcome = refusal`、`no_answer_kind = model_refusal`、其他欄位依 (c)；不合法的 JSON、schema 不符、`max_tokens`、`turn_limit` 是對應的 `no_answer`，欄位依 (c)，不從無效的輸出取任何值；語言模型以 JSON 宣告的拒答是 `refusal`、`no_answer_kind = null`。A1、A2 的 JSON Schema 的 `rule_results` 是四個鍵都必填的物件。」測試可以匯入 `oracle`；`groups.py` 不需要匯入它（DD-E2-5 的 A1 限制不變）。
- **E2-7 新增 AC(12)**：「A3 的每一個 EA-1 與 Runner 留存的每一個答案都通過 `oracle.ea1_violations`。以合成案例證明：A3 的追問、輸出驗證錯誤、評估失敗是對應的 `no_answer`，欄位依 CL-E2-11 (c)，不從 PlanResult 的候選取 `plan_status` 或時刻；不可行報告依 CL-E2-11 (d)。」E2-7 AC(7) 與 CL-E2-3 不變，本項是它們的補足。

## 5. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-E2-11 寫定 EA-1、EA-2、EA-3 留下的欄位細節；指標、Oracle 事實、H2 都不變；CL-E2-1～CL-E2-10 不變。
- **Boundary：在 OC-1 boundary 內**（OC-1 §2.1 第 5 項、AB-11）。
- **Acceptor：不需要決定**；沒有新的 acceptor 事項。
- **Escalation：沒有。** E-DA/D1 不成立：(a)、(b) 由 EA-1 的既有文字裁決，(c) 由 EA-2 的分類、產品的「不顯示計畫狀態」與 AP2-3 的讀法裁決。E-DA/D2 不成立。
- **派工 pack**：#50 的修正附 CL-E2-11 與第 3 節；E2-6、E2-7 附 CL-E2-11 與第 4 節。

## 6. 執行紀錄

讀過：`audit/issue-50-c1-r1.md` 第 2、3.2 節與 AC 對照表；`experiments/e2/oracle.py` 第 110～120、240～335 行與 `confirmation_coverage_gaps` 的位置；`derivation-spec-e2.md` 的 EA-1～EA-3、AP2-3、CL-E2-2、CL-E2-3、CL-E2-6、CL-E2-9、CL-E2-10 與第 6.6、6.7 節。執行：`git log`、`git status --short`、`sha256sum`。沒有執行 pytest、Oracle 或任何 `experiments/` 的腳本。

沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`；沒有網路、API、LLM 或 GitHub 呼叫；沒有修改程式、測試、run record；`derivation-spec-e2.md` 只在第 14 節的檔尾追加。只 stage 本 record 與 `derivation-spec-e2.md`，本機 commit，不 push。

Decision: RS-50-01 → CL-E2-11（(a)、(b) 照現行實作寫定；(c) 沒有內容的答案的欄位必須是 `null`／空，`oracle.py` 拒絕不符者；(d) A3 不可行報告的投影）；#50 需要 correction K-1（(c) 的拒絕）、K-2（R1-50-01 的涵蓋檢查）與 R2；E2-6 新 AC(10)、E2-7 新 AC(12)；沒有 escalation，沒有新的 acceptor 事項。
