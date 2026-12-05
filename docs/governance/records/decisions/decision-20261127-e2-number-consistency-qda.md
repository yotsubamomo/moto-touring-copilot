# Decision record — Q-E2-NC（E-DA escalated）：數字一致率的分子與分母的範圍（CL-E2-2）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-e2-number-consistency-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工）。**本次派工是 E-DA 的 escalated mapping**（Bindings 第 3.2 節：Fable 5.2／`xhigh`），trigger 是 `E-DA/D1`，由前一位 DA 在 `derivation-spec-e2.md` 第 11 節提出；fresh context，沒有繼承該 DA 的對話。實際的 (model, effort) 由派工者依 Bindings 第 3.6 節核對並記入 run record，本 record 不自述 binding。Escalation 不改變 authority（治理 §2.5 規則 3）：本 record 行使的仍是 Design Authority 的權限 |
| 派工來源 | OC-1 第七個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261127-oc1-run7.md` 第 6 節事件 4。範圍只有 **Q-E2-NC** 一個問題；SPEC-E2 的其他決定不重新裁決 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| 所屬 Spec | SPEC-E2 v1（`docs/governance/records/decisions/derivation-spec-e2.md`，commit `15e0064`；裁決前的 SHA-256 `fe8df1ec…b60d`）。本 record 的裁決是 clarification **CL-E2-2**（治理 §5.3 第 2 類），同日追加為該檔第 14 節；既有文字沒有改動 |
| 基準 | branch `oc1-run7-e2`，HEAD `f5ec15d`。`git diff --stat 222666a..HEAD -- src app tests experiments DESIGN.md README.md docs/spec pyproject.toml` 為空；`experiments/e2/` 不存在；`DESIGN.md` 的 HEAD blob SHA-256 `ffb4edf6…aebd`（與 SPEC-E2 derivation 所記相同） |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.3～§3.6、§5.3；Bindings m7 第 2.4、2.6、3.2、4、5、7 節；OC-1 §2.1 第 5 項、§2.3、§3.1（AB-10、AB-11）、§4.2、§7；`DESIGN.md` §2.2（NFR1）、§4.2（規則 5）、§6.3、§12；SPEC-E2 的 DD-E2-1～DD-E2-5、GR-4、EA-1～EA-3、BK-3～BK-5、OR-1、OR-2、OR-5、OR-9、AP2-1～AP2-9、第 6.1、6.4、6.5、6.7 節（E2-1、E2-4、E2-5、E2-7）、第 8.2、11 節；`decision-20261117-high-risk-categories.md` 第 3.3 節（H-3） |

## 0. 結論摘要

| 項目 | 結論 |
| --- | --- |
| 選擇 | **(a) 的有界變體。** 數字一致率只讀 EA-1 的結構化欄位，不讀說明文字，不從任何文字抽取數字；(b) 不採用 |
| 可以對照 Oracle 的數字（v1） | 只有一個欄位：**提出計畫的答案的 `civil_dusk_at`**，對照該題凍結資料檔的民用暮光終。`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不對照（第 4 節 R-6） |
| 分子／分母 | 分母＝提出計畫、`civil_dusk_at` 有值、而且 Oracle 有暮光終的答案數；分子＝其中與 Oracle 值相差不到 60 秒的答案數（第 3.2 節 NC-1～NC-7） |
| 抽取 | 不需要。沒有新 Ticket；E2-4 增加一項 AC（逐答案的判定），E2-5 的 AC(8) 改寫，E2-1 轉寫（第 5 節） |
| 報告必須揭露 | NC-D1～NC-D6（第 3.3 節）：指標只涵蓋民用暮光終；說明文字中的數字、出發與抵達時間的數值沒有被評估；原因；流程差異；與 Oracle 共用輸入；60 秒是沒有驗證的設定 |
| accepted 語義；boundary | 不改變 accepted 語義；在 OC-1 boundary 內；`DESIGN.md` §6.3 的指標定義不改 |
| `DESIGN.md` | 需要三處現況註記與 §12 的一列限制，列為 tracked item **TI-E2-NC-DOC**（W-DOC-FINAL）；本 record 不修改 `DESIGN.md` |
| Acceptor | **不需要 acceptor 的決定。** 一項只供知悉（A-13，不回覆即生效） |
| Escalation | 本 record 就是 E-DA/D1 的裁決；沒有其他 escalation |
| 不屬本問題、需要 DA 之後處理 | OBS-NC-1（EA-3 沒有寫定 A3 的 `civil_dusk_at` 的來源）、OBS-NC-2（`hand_values` 的預設休息前提）、OBS-NC-3（OF-3、OF-4 用的是答案自己寫的抵達時間）（第 7 節；本 record 不裁決） |

## 1. 問題

Q-E2-NC（`derivation-spec-e2.md` 第 11 節）：`DESIGN.md` §6.3 的指標表定義「數字一致率＝計畫中與 Oracle 一致的數字個數／計畫中可以對照 Oracle 的數字個數」，沒有定義哪些數字算「計畫中的數字」、哪些「可以對照 Oracle」。前一位 DA 提出兩個設計：(a) 只計 EA-1 的結構化數值欄位中有 Oracle 對照的項目；(b) 另外從說明文字抽取數字，依單位對到 Oracle 的事實。它認為後果實質不同、現有證據不能裁決，依 E-DA/D1 不作裁決。在裁決之前 AP2-4 寫「未定義（Q-E2-NC）」。

要裁決的是：分子與分母的確切定義；需要抽取時由誰實作；報告必須揭露什麼；對 E2-1、E2-4、E2-5 與 AP2-4 的後果；是否改變 accepted 語義。

## 2. 讀過的證據與自行核對的事實

前一位 DA 的敘述（含兩個候選設計的描述）當成待驗證主張；下列事實由本 DA 讀原始檔取得。行號是 HEAD `f5ec15d` 的行號。

**讀過。** Bindings m7 全文；治理本文 §1.1～§1.5、§2.1、§2.4、§2.5、§3.3～§3.6、§5.1～§5.4；root `CLAUDE.md`；OC-1 全文；`derivation-spec-e2.md` 全文；`derivation-spec-doc.md` 第 14 節（clarifications 的格式）；`decision-20261119-issue18-qda1-escalated.md` 第 0～2 節（escalated record 的格式）；`decision-20261121-issue32-qda.md` 的章節結構與第 10.4 節（規則 5 的不變條件與限制）；`decision-20261117-high-risk-categories.md` 第 3.3 節；run record `run-20261127-oc1-run7.md`；`DESIGN.md` §4.1、§4.2、§6.3、§12；`docs/spec/SPEC-001-plan-schema.md` 中提到 E2 的各行（7.9 節）；`docs/cr/CR-01-appendix/` 中提到數字一致率的各行（`review_1.md` 的 V-1、`review_1_post.md` 的 F-05、`review_1_resolution_r2.md` 的 R1b-11、`lead_dispositions_resolution.md` 的 G-5）；原始碼（只讀）：`src/moto_copilot/validator/rule5.py` 全文、`plan/schema.py` 全文、`plan/display.py` 全文、`plan/texts.py` 的 TX-EXPL 與 TX-CHG、`planner/assemble.py` 的模組說明、`planner/replan.py` 的模組說明與常數、`planner/breaks.py` 的模組說明與 `arrange_round0`、`planner/run.py` 第 470～540 行；另以搜尋讀了 `planner/understand.py` 中 `rest_policy` 的各行、`planner/types.py` 中 `DuskInput` 的各行、`validator/rules.py` 中暮光終的各行。`docs/spec/SPEC-001-plan-schema.md` 與 `docs/cr/CR-01-appendix/` 也是以搜尋讀取命中的各行，不是全文。搜尋都指定明確的路徑（`DESIGN.md`、`docs/`、`src/moto_copilot/`）。

| # | 事實 | 證據 |
| --- | --- | --- |
| F-1 | 指標的定義只有一列：分子「計畫中與 Oracle 一致的數字個數」，分母「計畫中可以對照 Oracle 的數字個數」。沒有數字的文法、單位、抽取或對應的規定 | `DESIGN.md` 第 874 行 |
| F-2 | 另有兩句提到它：(i)「說明文字中的數值在三組都要能追溯來源：A2、A3 追溯到工具輸出；A1 沒有工具輸出，它的數值只由 Oracle 的數字一致率評估」；(ii)「所以數字一致率與 UNKNOWN 處理正確率的差距包含模板的效果，報告時和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀」。(ii) 來自審查發現 F-05，該發現以「A3 的文字大部分是確定性的模板」為理由 | `DESIGN.md` 第 810、816 行；`review_1_post.md` 第 23 行 |
| F-3 | 模擬情境題的 Oracle 依據是情境設定的條件；「模擬情境題只檢查限制是否被滿足。模擬情境中的時間不是實測值，不得當成真實騎乘結果報告」。抵達時間的對照另有指標「抵達終點時間誤差」，只計時間定義相容的真實行程題 | `DESIGN.md` 第 827、859、875 行 |
| F-4 | SPEC-E2 v1 只有模擬情境題（DD-E2-3），沒有時間相依的 Oracle（DD-E2-2），抵達終點時間誤差記為不適用（AP2-5） | `derivation-spec-e2.md` 第 5.1、5.6 節 |
| F-5 | 三組的共同輸出 EA-1 中，數值欄位只有四個時刻：`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`、`civil_dusk_at`。沒有休息安排、里程或油量的數值欄位。`explanation` 是「文字，評分不讀」 | 同上第 5.2 節 EA-1 |
| F-6 | 標準答案的 `hand_values`（`safe_duration_s`、`typ_duration_s`）是「不加油、依 Profile 的預設休息時」自出發到終點的時間；OR-5 只在凍結時用它核對預期狀態 | 同上 BK-4、OR-5 |
| F-7 | 一份計畫的抵達時間取決於它排入的休息，而休息不是固定的：A3 的 `rest_policy`（`default`／`none`）來自 Planner 的 UNDERSTAND 步驟；預設休息只在第 0 輪排入；重新規劃可以新增、移除或改變來源為 `rider_profile` 或 `replan` 的休息。GR-4 的 T2 把休息列為 A2 的工具輸入，SPEC-E2 沒有規定 A1、A2 的休息必須等於 Profile 的預設 | `planner/understand.py` 第 400 行；`planner/run.py` 第 528～533 行；`planner/breaks.py` 模組說明與 `arrange_round0`（第 287 行起）；`planner/replan.py` 第 93 行與模組說明 RP-3；SPEC-E2 GR-4 |
| F-8 | PlanResult 的候選沒有暮光終的欄位：`time_limit` 是 min（暮光終, 期限），暮光終未知時是期限；暮光終的值只在規則 1 是 `R1_OVER_CIVIL_DUSK` 時寫進理由文字。EA-3 列出的複製項目不含 `civil_dusk_at` | `plan/schema.py` 第 242～254 行；`validator/rules.py` 第 15、124 行；`plan/texts.py` 第 295 行；SPEC-E2 EA-3 |
| F-9 | A3 的固定模板中的數字只有：出發時間、典型與保守抵達時間、時間限制、餘裕分鐘數、路線公里數、規則編號。沒有暮光終。其中的公里數取自路線摘要的 `distance_m`（各方向長度的總和），不是路線目錄的長度；Oracle 讀的是路線目錄的各段長度 | `plan/texts.py` 第 273～286 行；`planner/assemble.py` 模組說明 AS-2、AS-3；`DESIGN.md` §12「油耗以…路線目錄的折線長度計算」一列；SPEC-E2 OR-2 的 OF-5 |
| F-10 | 產品中「說明文字的數字」只有一個先例：規則 5。它以樣式比對把文字中的數字對到**工具輸出**的值集合，用途是關卡，不是評分。它的規格用了 R5-1～R5-6 與 CL-VAL-2～CL-VAL-15，經過一次 E-DA/D2 escalation 與一次 Alternate Review 之後的追加裁決，仍有 L1～L9 的界線；模組說明寫明「This is pattern matching; it does not claim to find every error in an explanation」 | `validator/rule5.py` 第 1～90 行；`decision-20261121-issue32-qda.md` 第 9～11 節；`DESIGN.md` §12「規則 5 只比對樣式」 |
| F-11 | Oracle 的匯入閉包不得含 `validator`（DD-E2-5(1)）；§6.3 規定「不以 Validator 的規則 1–5 評分」 | SPEC-E2 DD-E2-5；`DESIGN.md` 第 856 行 |
| F-12 | 沒有任何一組在 E2 格式下的真實輸出：`experiments/e2/` 不存在；Pilot 的支出沒有授權（G2-11）；產品中的真實 LLM 呼叫 BLOCKED（W-PLN-LIVE） | `git ls-files experiments`；SPEC-E2 第 4.4 節；`DESIGN.md` §12 |
| F-13 | 同一 Spec 中性質相近的指標「UNKNOWN 處理正確率」已定義在結構化欄位上（`unknown_items`、`rule_results`、`civil_dusk_at`），不讀文字 | SPEC-E2 AP2-3 |
| F-14 | 主要結果表的每個分母（含「可以對照的數字個數」）以 `N_weather_real` 的題目重新計數；「分母少於 5 題」的門檻對分母不是題數的指標怎麼用，§6.3 沒有寫 | `DESIGN.md` 第 864 行；`review_1_resolution_r2.md` 第 26 行；`lead_dispositions_resolution.md` 第 186 行 |

沒有執行任何探測腳本：本裁決不依賴程式的執行結果，只依賴上列檔案的內容。

## 3. 裁決：CL-E2-2

### 3.1 選擇

採 **(a) 的有界變體**：數字一致率只讀三組共同輸出 EA-1 的結構化欄位；可以對照的欄位是一份封閉清單，v1 只有 `civil_dusk_at`。不讀 `explanation`，不從任何文字抽取數字，不建立數字的文法或「單位對事實」的對應。(b) 不採用。

### 3.2 定義（AP2-4 的內容；E2-1 逐條轉寫）

| ID | 定義 |
| --- | --- |
| NC-1 讀什麼 | 只讀 EA-1 的結構化欄位。不讀 `explanation`，不從任何文字（說明、題目文字、留存的回應）抽取數字。EA-1 的「`explanation`（文字，評分不讀）」不變 |
| NC-2 可對照的欄位 | 封閉清單，v1 只有一項：`civil_dusk_at`。它的 Oracle 值 D(q)＝題目 q 的 `bundle_id` 所指凍結資料檔的 `dusk.civil_dusk`（通過 OR-1 的雜湊核對之後讀取）；它是 `null` 時（`dusk` 在 `missing_items`），題目 q 沒有 Oracle 值。`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at` 不在清單內，不對照。清單的增減只能由 DA 以 SPEC-E2 的新版本在題庫凍結之前作出 |
| NC-3 逐答案的判定 | 對一組在一題的答案，恰為下列之一。`not_plan`：`outcome` 不是 `plan`（拒答與 `no_answer`，不論欄位內容）。`no_answer_value`：`outcome = plan`，`civil_dusk_at` 是 `null`。`no_oracle_value`：`outcome = plan`，`civil_dusk_at` 不是 `null`，D(q) 是 `null`。`consistent`：`outcome = plan`，兩者都不是 `null`，而且兩個時刻相差**不到 60 秒**（以時刻比較，含日期與時區）。`inconsistent`：`outcome = plan`，兩者都不是 `null`，相差 60 秒以上 |
| NC-4 分子與分母 | 對 AP2-1 的每一張表 T（只含三組都跑完的題目，AP2-8）與每一組 g：分母 `nc_den`＝T 的題目中判定為 `consistent` 或 `inconsistent` 的答案數；分子 `nc_num`＝其中 `consistent` 的答案數。數字一致率＝`nc_num`／`nc_den`，以分數呈現。`nc_den = 0` 時記「不適用」，不記為 0% 或 100% |
| NC-5 另列的計數 | `nc_no_oracle_value`、`nc_no_answer_value`：T 的題目中該判定的答案數，與分子、分母列在同一列，不進分子與分母。`no_oracle_value` 的情形由 OF-7 與 UNKNOWN 處理正確率（AP2-3）評分，這裡只計數 |
| NC-6 證據有限與 H2 | v1 每個答案至多一個可對照的數字，所以 `nc_den` 同時是題數；`nc_den < 5` 時標「證據有限」（AP2-7 的門檻，原樣適用）。數字一致率不是 H2 所用的指標，它的值與標記都不影響 H2 的結論 |
| NC-7 呈現 | 欄名一律是「數字一致率（v1：民用暮光終）」，不單獨寫「數字一致率」。分子與分母是數字的個數；依 NC-6 在 v1 也是題數，所以 AP2-2「分子與分母都以題數呈現」成立。60 秒是 `experiments/e2/` 程式中的具名常數，隨 EF-6 凍結，不是凍結清單 `settings` 的欄位（EM-5 不變） |

### 3.3 報告必須揭露的內容（加入 AP2-9；分析計畫與每一份結果表都要有）

| ID | 文字的內容（可以調整排版，不得增刪意思） |
| --- | --- |
| NC-D1 範圍 | 數字一致率在 E2 v1 只對照一個數值：提出計畫的答案中的民用暮光終（`civil_dusk_at`），對照凍結資料檔的民用暮光終 |
| NC-D2 沒有評估的數字 | 說明文字中的數字、出發時間與抵達時間的數值都不在這個指標內。它們是否正確，在 E2 v1 沒有被任何指標評估；出發與抵達時間只受 Oracle 事實 OF-2～OF-4 的限制檢查，而這些檢查用的是答案自己寫的時間。A1 沒有工具輸出，它在說明文字與抵達時間中寫出的數值因此沒有被評估 |
| NC-D3 原因 | 抵達時間沒有可以對照的 Oracle 值：它取決於計畫排入的休息與加油停留，而共同輸出格式沒有記錄休息；模擬情境中的時間不是實測值，這個指標不是抵達時間的準確度，也不是真實行程的結果。說明文字沒有經過驗證的數字抽取與對應方法，所以不讀 |
| NC-D4 流程差異 | A3 的數值欄位由程式填入，不由語言模型填寫；A1、A2 的由語言模型寫出，A2 依工具輸出，A1 沒有工具。各組在這個指標上的差距包含這項流程差異，不歸因於 Validator，和決策指標（Valid Plan Yield、違規率、拒答率）分開解讀。固定模板只影響說明文字，這個指標不讀說明文字 |
| NC-D5 共用的輸入 | A2、A3 的工具與 Oracle 讀的是同一份凍結資料。這個指標量的是答案有沒有照實寫出該值，不是暮光終資料本身對不對（OR-9） |
| NC-D6 設定與另列的計數 | 相差不到 60 秒不計為不一致，用來容納分鐘精度的捨入；這是 MVP 的設定，沒有驗證。Oracle 沒有暮光終而答案給了值的題數另列，不計入分母，見 UNKNOWN 處理正確率與 Oracle 違規率 |

A3 的 `civil_dusk_at` 由 EA-3 的投影決定，而 EA-3 目前沒有寫定它的來源（第 7 節 OBS-NC-1）。A3 在某一張表上沒有任何可對照的數字時，依 NC-4 記「不適用」，報告不得把它寫成 0% 或 100%。

### 3.4 SPEC-E2 其他條目的讀法（只是 CL-E2-2 的後果，不重新裁決它們）

- **AP2-4**：內容改為「數字一致率依 CL-E2-2（NC-1～NC-7、NC-D1～NC-D6）」；「未定義（Q-E2-NC）」不再適用。
- **AP2-2、AP2-7、AP2-9**：依 NC-7、NC-6、第 3.3 節。其他指標不變。
- **DD-E2-1、第 2 節「不屬於本 Spec」、E2-4 的排除、第 8.2、8.3 節**中的「數字一致率的數字抽取（Q-E2-NC）」「數字一致率（Q-E2-NC）」，讀作「說明文字中的數字，以及出發與抵達時間的數值對照（CL-E2-2：不做）」。CL-E2-2 定義的數字一致率屬於本 Spec，由 E2-4、E2-5 涵蓋，SIA 照常審；SIA 仍不得把說明文字或抵達時間的數值記為已涵蓋。
- **EA-1、EA-2、EA-3、BK-\*、OR-\*、EM-\*、GR-\*、RN-\*** 不變。EA-2 的「`no_answer` 照常計入 N、N_F、N_I 的分母」指的是以題數為分母的指標；數字一致率的分母是可對照的數字，`no_answer` 沒有可對照的數字（NC-3），兩者不衝突。

## 4. 理由

- **R-1 定義本身已經把分母限定為「可以對照 Oracle 的數字」。** 要定的是 v1 哪些數字可以對照。一個數字可以對照，需要兩件事同時成立：Oracle 對它有一個值；而且能確定答案中的這個數字講的就是那個值。結構化欄位以欄位名稱保證第二件事；文字中的數字要靠語意。
- **R-2 文字中的數字在 v1 沒有可靠的機械做法。** 兩種做法都不成立。(1) 依單位分類、比對值集合（規則 5 的做法，F-10）：只有在 Oracle 對每一種單位的值集合是完整的時候，「不在集合內」才能判為不一致。v1 的 Oracle 沒有中間檢查點的抵達時間、餘裕、路線摘要的里程等值（F-4、F-9），正確的數字會被判為不一致；改成「不在集合內就不計」，比率恆為 100%，沒有資訊。(2) 以關鍵詞錨定某個事實：語言模型的寫法不固定，例如「暮光終之前（17:10）抵達」（虛構的例子）會被讀成暮光終是 17:10 而誤判為不一致。沒有任何一組的真實輸出可以用來檢查文法（F-12），Pilot 在凍結之前也沒有授權。這樣得到的數值主要反映沒有驗證過的文法，而報告會把它稱為「與 Oracle 一致的比率」，超出證據（H-3；root `CLAUDE.md`「實驗與陳述的誠信」）。
- **R-3 抽取對 A3 幾乎不增加可對照的事實，反而有誤判的來源。** A3 的固定模板只有計畫的時間、時間限制、餘裕、里程與規則編號，沒有暮光終；其中的時間已在結構化欄位中，公里數與 Oracle 讀的路線目錄長度不是同一個值（F-9）。
- **R-4 Oracle 不能沿用規則 5，另寫一套的代價與這個指標不相稱。** Oracle 不得匯入 `validator`，§6.3 也不以規則 1–5 評分（F-11）。規則 5 的經過（F-10）顯示，在本專案寫定並審完一套文字數字文法需要多次裁決與 escalation，結果仍只是關卡。數字一致率是描述性的指標，不進 H2，題數 12–15。
- **R-5 這與 SPEC-E2 已有的做法一致。** UNKNOWN 處理正確率已定義在結構化欄位上（F-13），EA-1 也已寫明 `explanation` 評分不讀（F-5）。§6.3 對 Oracle 沒有依據的量，一貫的處理是記為不適用並揭露，不勉強給值（時間相依的 Oracle、抵達終點時間誤差；F-3）。
- **R-6 結構化欄位中，只有 `civil_dusk_at` 有不取決於計畫內容的 Oracle 值。** `departure_at` 是計畫的選擇，Oracle 只有限制（OF-2），沒有值。`arrival_end_typ_at`、`arrival_end_safe_at` 的值取決於出發時間、加油停留與休息；EA-1 沒有休息的欄位，而休息在三組都可能不同於 Profile 的預設，連 A3 也是（F-7）。以 `hand_values`（預設休息的前提，F-6）推出的抵達時間來對照，會把合法排入或移除休息的計畫判為不一致；§6.3 也寫明模擬情境中的時間不是實測值，抵達時間的對照屬於另一個只計真實行程題的指標（F-3、F-4）。EA-1 沒有油量的數值欄位（F-5）。前一位 DA 對 (a) 的描述列了「出發、抵達、暮光終、油量相關的值」；本 DA 核對後，成立的只有暮光終。
- **R-7 不把「滿足限制」當成「一致」。** 以 OF-2～OF-4 是否成立來計出發與抵達時間，只是把 Oracle 違規率換一個名字重複計算。
- **R-8 60 秒。** EA-1 的時刻到分鐘，凍結資料檔的暮光終可能帶秒；捨去（產品的 DF-1）與四捨五入都是合理的寫法，SPEC-E2 沒有規定 A1、A2 用哪一種。「相差不到 60 秒」是使結果與捨入方式無關的最小容許差。它是設定，不是驗證過的門檻（NC-D6）。
- **R-9 只計提出計畫的答案。** 指標的文字是「計畫中」的數字；EA-2 已定義提出計畫＝`outcome = plan`。EA-3 對拒答的投影沒有列出欄位，計入拒答會使三組不對稱。
- **R-10 Oracle 沒有值時不進分母。** 沒有值就無從對照；這種情形已由 OF-7 與 AP2-3 評分，另列計數即可，避免同一件事算兩次。

**與 F-2 兩句話的關係。** 指標的定義（F-1）不變。(i) 仍然成立的部分：A1 的數值沒有工具輸出可以追溯，只由這個指標評估；v1 中這個指標涵蓋的只有暮光終，A1 其餘的數值沒有被評估，報告必須照實寫（NC-D2）。(ii) 的要求「和決策指標分開解讀」照做（NC-D4）；它的理由「包含模板的效果」在 v1 要寫得更準確：差距來自程式填值與語言模型寫值的流程差異，固定模板不進入這個指標。兩句都需要在 `DESIGN.md` 加現況註記（TI-E2-NC-DOC），原句不改。

### 4.1 不採用的方案

| 方案 | 不採用的理由 |
| --- | --- |
| (b) 從說明文字抽取數字、依單位對到 Oracle 事實 | R-2、R-3、R-4 |
| (b) 的縮小版：只對封閉清單的事實以關鍵詞錨定 | R-2 (2)：會把正確的句子判為不一致；A3 的固定句型與自由文字的涵蓋率不對稱；沒有真實輸出可以校準 |
| 在 Oracle 中重寫規則 5 式的值集合比對 | R-2 (1)、R-4 |
| (a) 原來的描述：出發、抵達、暮光終、油量相關的值都對照 | R-6、R-7：只有暮光終成立 |
| 以 `hand_values` 對照抵達時間（相等，或只檢查不早於某值） | R-6：前提是預設休息；`hand_values` 沒有不含休息的時間，所以「不早於某值」的單邊檢查也算不出來；與 F-3 的界線衝突 |
| 以語言模型判讀說明文字 | 需要支出（RB-4）、結果不可重現、§6.3 沒有這種評分者 |
| 由專題負責人人工編碼說明文字中的數字 | 需要 acceptor 的時間與決定，有評分者的主觀；不由 DA 加入。列在 TI-E2-NC-SCOPE |
| 在 EA-1 增加有 Oracle 對照的數值欄位（里程、剩餘油量、休息總長） | 重開 EA-1 與 E2-2、E2-6、E2-7 的設計，超出本問題；列在 TI-E2-NC-SCOPE |
| v1 把數字一致率整個記為不適用 | 有一個可以可靠對照的數值時，沒有理由把 §6.3 列出的指標整個拿掉 |

## 5. 各 Ticket 的後果

Issue 尚未建立（SPEC-E2 第 10 節 A-1）。下列要求是對應 Ticket 的 AC 的一部分；與 `derivation-spec-e2.md` 第 6 節衝突時以本節為準。

### 5.1 E2-1（分析計畫 `E2-AP-v1`）

- **R-NC-1-1**：AP2-4 的段落轉寫第 3.2 節 NC-1～NC-7 與第 3.3 節 NC-D1～NC-D6，條件與意思相同。
- **R-NC-1-2**：檔首「Q-E2-NC 的現況」寫「已由 CL-E2-2 裁決」並引用本 record 的路徑；計畫中不出現「數字一致率未定義」。
- **R-NC-1-3**：E2-1 AC(3) 的「數字一致率未定義（Q-E2-NC）」改為「數字一致率依 CL-E2-2：只對照民用暮光終；說明文字中的數字、出發與抵達時間的數值不評估」。AC(1) 的 AP2-4 以 CL-E2-2 為準；AC(6) 的對照表含 CL-E2-2。其他 AC 不變。

### 5.2 E2-4（Oracle）

範圍增加「數字一致的逐答案判定（NC-2、NC-3）」；排除中的「數字一致率的數字抽取（Q-E2-NC）」改為「任何文字的數字抽取（CL-E2-2：不做）」。新增 **AC(10)**：

- **R-NC-4-1**：判定函式對一個 EA-1 答案與該題的凍結資料回傳 NC-3 的五個值之一；`not_plan`、`no_answer_value`、`no_oracle_value`、`consistent`、`inconsistent` 各至少一個合成案例。
- **R-NC-4-2**：邊界。兩個時刻相等是 `consistent`；答案比 Oracle 值早恰 60 秒、晚恰 60 秒各是 `inconsistent`；Oracle 值帶秒時（例如某一分的第 30 秒），捨去到分鐘與進位到分鐘的兩個答案都是 `consistent`；日期不同而時、分相同是 `inconsistent`。BK-5 的格式若不容許秒，帶秒的案例以直接傳入時刻的方式證明，不修改 BK-5。
- **R-NC-4-3**：`outcome` 是 `refusal` 或 `no_answer` 時，不論欄位內容都是 `not_plan`。
- **R-NC-4-4**：判定只取決於 `outcome`、`civil_dusk_at` 與凍結資料檔的 `dusk.civil_dusk`。逐一改變同一個答案的 `explanation`、`departure_at`、`arrival_end_typ_at`、`arrival_end_safe_at`、`refuel_checkpoint_ids`、`refuel_station_names`、`rule_results`、`unknown_items`，結果都不變。
- **R-NC-4-5**：判定不讀 `hand_values`、Profile 與路線目錄；Oracle 值只來自通過 OR-1 雜湊核對的凍結資料檔。60 秒是具名常數。
- **R-NC-4-6**：AC(8) 的匯入閉包不變。

### 5.3 E2-5（指標與報告）

**AC(8) 改為**下列各項（原文「數字一致率一欄寫『未定義（Q-E2-NC）』，沒有數值；抵達時間誤差寫不適用」不再適用，後半句保留在 R-NC-5-8）：

- **R-NC-5-1**：每一組、每一張表的 `nc_num`、`nc_den`、`nc_no_oracle_value`、`nc_no_answer_value` 在一組手算的合成案例上相等；比率以分數（分子／分母）呈現。AC(1) 的「每一個指標」含本指標。
- **R-NC-5-2**：`nc_den = 0` 時寫「不適用」，不是 0%，也不是 100%。
- **R-NC-5-3**：`nc_den` 是 4 時標「證據有限」，5 時不標。
- **R-NC-5-4**：主要結果表只計 `weather_origin = real` 的題目，三張表各自計數；因預算或 RN-6 停止時只計三組都跑完的題目。
- **R-NC-5-5**：`refusal` 與 `no_answer` 的答案不進分子、分母與兩個另列的計數。
- **R-NC-5-6**：H2 的結論不讀這個指標：只改變數字一致率的輸入時，H2 的結論與 H2 的「證據有限」判定不變。
- **R-NC-5-7**：欄名是「數字一致率（v1：民用暮光終）」；NC-D1～NC-D6 出現在 Markdown 的結果表，JSON 的結果有對應的說明欄位。報告沒有任何句子把這個指標寫成涵蓋說明文字、出發時間或抵達時間，也不稱它為抵達時間的準確度。
- **R-NC-5-8**：抵達終點時間誤差仍寫不適用（AP2-5，不變）。

其他 AC 不變。

### 5.4 E2-7（Runner 與端到端的合成整合）

- **R-NC-7-1**：AC(1) 的結果表含三組的數字一致率列（R-NC-5-\*）與 NC-D1～NC-D6；不要求特定的值。其他 AC 不變。
- A3 的 `civil_dusk_at` 依 EA-3 的投影。EA-3 沒有寫定它的來源（OBS-NC-1）；E2-7 開始之前需要 DA 的 clarification，Executor 不自行補上。

### 5.5 E2-2、E2-3、E2-6

沒有影響。EA-1 的欄位與 JSON Schema、BK-4、BK-5、EM-\* 都不變；A1、A2 的提示不因本裁決修改。

### 5.6 Issue、派工 pack 與 SIA

- **R-NC-ORCH-1**：E2-1、E2-4、E2-5、E2-7 的 Issue 內文與派工 pack 附上 CL-E2-2 與對應的 R-NC-\*；SPEC-E2 §6.0 的引用行所寫的 commit 必須含 `derivation-spec-e2.md` 第 14 節。
- **R-NC-SIA-1**：SIA 核對數字一致率的實作等於 NC-1～NC-7、報告含 NC-D1～NC-D6；不得把說明文字中的數字或抵達時間的數值記為已由這個指標涵蓋。

## 6. Tracked items

| ID | 內容 | 歸屬 |
| --- | --- | --- |
| **TI-E2-NC-DOC**（新；併入 SPEC-E2 第 9 節的 TI-E2-DOC） | `DESIGN.md` 的同步，原句逐字保留，只加括號的現況註記（SPEC-DOC DD-DOC-4 的做法）：(1) §6.3「A1 沒有工具輸出，它的數值只由 Oracle 的數字一致率評估」之後；(2) §6.3「所以數字一致率與 UNKNOWN 處理正確率的差距包含模板的效果…」一句之後；(3) §6.3 指標表的數字一致率列。註記的內容：E2 v1 依 CL-E2-2 只對照提出計畫的答案中的民用暮光終，說明文字中的數字與出發、抵達時間的數值沒有被評估，差距來自程式填值與語言模型寫值的流程差異。另在 §12 加一列同樣內容的限制。**指標的定義文字不改。** 在那之前，由分析計畫與報告的 NC-D1～NC-D6 揭露 | W-DOC-FINAL（之後 derive 的 work item；本 record 不修改 `DESIGN.md`） |
| **TI-E2-NC-SCOPE**（新） | 擴大可對照的數字（例如在共同輸出格式增加有 Oracle 對照的數值欄位、人工編碼，或真實行程題加入之後的抵達時間）。需要 SPEC-E2 的新版本，在題庫凍結之前；沒有 acceptor 的指示就不做 | acceptor（指示）；之後 DA |
| **A-13**（新；只供知悉，**不需要回覆即生效**） | 給 acceptor：「數字一致率在 E2 v1 只對照提出計畫的答案中的民用暮光終一個欄位；說明文字中的數字、出發與抵達時間的數值不評估，報告會照實寫明（CL-E2-2）。若要評估更多的數字，須在題庫凍結之前指示；那會是 SPEC-E2 的新版本，會增加工作量。」 | acceptor |
| Q-E2-NC | 已裁決（CL-E2-2）；SPEC-E2 第 9 節該列的狀態由本 record 取代 | — |

## 7. 裁決過程中發現、不屬於本問題的事項（本 record 不裁決）

Escalation 只適用於指名的問題（治理 §2.5 規則 5）。下列三項是讀證據時看到的，寫在這裡供派工者 route 至 Design Authority；它們都是依規格與程式的閱讀所作的觀察，沒有執行驗證。

| ID | 觀察 | 影響 | 需要 |
| --- | --- | --- | --- |
| **OBS-NC-1** | EA-3 列出的 A3 複製項目沒有 `civil_dusk_at`，而 PlanResult 的候選沒有暮光終欄位（F-8）。A3 的 `civil_dusk_at` 從哪裡來沒有寫定 | AP2-3（`dusk` 的條件）、OF-7、CL-E2-2 都讀這個欄位。E2-4、E2-5 只讀 EA-1，不受影響；E2-7 的投影需要它 | DA 的 clarification，在 E2-7 開始之前 |
| **OBS-NC-2** | `hand_values` 與 OR-5 以 Profile 的預設休息為前提（F-6），而產品可以不排、移除或改變預設休息（F-7）。在時間接近期限或暮光終的題目上，標準答案的規則 1 與預期狀態，可能與產品合法產生的計畫不一致；這時 OF-1 會把該計畫記為違規 | 題庫與標準答案的撰寫（W-E2-BANK）、OR-5；不影響 E2-1～E2-7 以合成資料完成 | DA 的評估，在 W-E2-BANK 之前 |
| **OBS-NC-3** | OF-3、OF-4 以答案自己寫的 `arrival_end_safe_at` 判定（OR-2）；CL-E2-2 之後，v1 仍沒有任何指標核對這個時間本身。沒有工具的 A1 寫出偏早的抵達時間時，不會因此被記為違規 | Valid Plan Yield 與 Oracle 違規率在 A1（與 A2）上的讀法；AP2-9 是否需要多一句揭露。NC-D2 已寫明這些檢查用的是答案自己寫的時間 | DA 的評估，在 E2-1 寫定分析計畫之前較好；不影響本裁決 |

## 8. 是否改變 accepted 語義；boundary；acceptor；escalation

- **是否改變 accepted 語義：否。** `DESIGN.md` §6.3 的指標定義原樣保留；CL-E2-2 是在它留下的空間中，寫定 v1 哪些數字「可以對照 Oracle」（治理 §5.3 第 2 類；§3.6：契約有兩種以上會影響實作的合理解讀時由 DA 裁決）。沒有新增或移除指標，沒有新增 Must、沒有引入 Should、沒有恢復 Scope Reduction；AB-10、AB-11 的內容不變；H2 的判讀不受影響。依 OC-1 §7，只影響 derived contract 設計細節的事項由 Design Authority 處理。
- **Boundary：在 OC-1 boundary 內。** 依據：OC-1 §2.1 第 5 項與 AB-11（E2 的程式、Oracle 與分析計畫）；OC-1 §2.3 的誠信限制支持不報告沒有驗證過的量；§6.3 對 Oracle 沒有依據的量的既有處理是記為不適用並揭露（R-5）。本裁決縮小的是一個描述性指標在 v1 的涵蓋範圍，並以 NC-D1～NC-D6 明示，不是隱性的範圍縮減。
- **`DESIGN.md`：** 需要現況註記與一列限制（TI-E2-NC-DOC），不需要改指標的定義。本 record 沒有修改 `DESIGN.md`。
- **Acceptor：不需要決定。** A-13 只供知悉。acceptor 若要更大的涵蓋範圍，那是新的指示（TI-E2-NC-SCOPE），不是本裁決生效的條件。
- **Escalation：** 本 record 是 Q-E2-NC 的 E-DA/D1 裁決，依治理 §2.5 規則 5 不再升級。E-DA/D2 不成立。沒有需要 Final Adjudicator 的爭議。
- 沒有豁免任何 audit；E2-4、E2-5 的高風險標示（H-3）不變，NC-D1～NC-D6 屬於 H-3 判定 3.3 第 3、4 項的陳述，由各 Ticket 的 audit 與 SIA 照常核對。

## 9. 受影響的 work items 與 evidence

- **SPEC-E2 v1**：追加第 14 節（CL-E2-2）；第 1～13 節沒有改動。Tickets 仍是 E2-1～E2-7，沒有新 Ticket，仍然 implementation-ready（Issue 建立後）。
- **E2-1、E2-4、E2-5、E2-7**：第 5 節的 R-NC-\*。**E2-2、E2-3、E2-6**：沒有影響。
- **既有 evidence**：沒有影響。`src/`、`tests/`、`experiments/`、FM-6 的 16 個檔、`E1-AP-v1`、`FM-20261120-01` 都沒有觸及；`experiments/e2/` 尚不存在，沒有已完成的實作受影響。
- **W-DOC-FINAL**：承接 TI-E2-NC-DOC。
- **W-E2-BANK、E2-7、E2-1**：OBS-NC-2、OBS-NC-1、OBS-NC-3 待 DA 處理。

## 10. 執行紀錄

執行：`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）、`git log`、`git rev-parse HEAD`（`f5ec15d`）、`git branch --show-current`（`oc1-run7-e2`）；`git diff --stat 222666a..HEAD -- src app tests experiments DESIGN.md README.md docs/spec pyproject.toml`（空）；`git show HEAD:<path> | sha256sum`（`DESIGN.md`、OC-1）；`sha256sum` 與 `git ls-files --eol`（`derivation-spec-e2.md`）；`git ls-files -- 'data/*' '.env' | wc -l`（0）；`git ls-files experiments` 中 `experiments/e2/` 的數目（0）；`git ls-files`（`src/moto_copilot/validator`、`planner`、`plan`）；追加第 14 節之後，以 `head -c <追加前的長度> | sha256sum` 核對 `derivation-spec-e2.md` 的前段位元組與追加前相同（`fe8df1ec…b60d`），`git diff --numstat` 是 12 行新增、0 行刪除；兩個檔都沒有 CR 位元組。暫存檔只放在 repo 以外的 session 暫存目錄。沒有執行 pytest（本裁決沒有修改程式）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證；沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/spec/`、run record；`derivation-spec-e2.md` 只在檔尾追加第 14 節。沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-e2.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision: Q-E2-NC ruled as CL-E2-2 — 數字一致率只讀 EA-1 的結構化欄位，v1 可以對照 Oracle 的數字只有提出計畫的答案的 `civil_dusk_at`（對照凍結資料檔的民用暮光終，相差不到 60 秒為一致）；分母是提出計畫、`civil_dusk_at` 有值而且 Oracle 有暮光終的答案數，分子是其中一致的答案數，分母為 0 記不適用、少於 5 標證據有限，不進 H2；不讀說明文字、不抽取數字、不對照出發與抵達時間，沒有新 Ticket（E2-4 增 AC(10)、E2-5 的 AC(8) 改寫、E2-1 轉寫）；報告必須揭露 NC-D1～NC-D6；不改變 accepted 語義，在 OC-1 boundary 內，`DESIGN.md` 的現況註記列為 TI-E2-NC-DOC（W-DOC-FINAL）；不需要 acceptor 的決定（A-13 只供知悉）；沒有其他 escalation；OBS-NC-1～OBS-NC-3 不屬本問題，交 DA。
