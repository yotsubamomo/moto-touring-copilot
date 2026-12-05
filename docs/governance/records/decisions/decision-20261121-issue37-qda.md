# Decision record — Issue #37（PLN-5，Planner 的 LLM 介面）R1 的 routing signals RS-37-01～03

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-issue37-qda`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator（`run-20261120-oc1-run4.md`），在 #37 的 targeted correction 之前 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受）；§2.3 付費、§9.1 C-1、D-5 |
| 受影響的 Spec | SPEC-PLN v1（`derivation-spec-pln.md` LM-3～LM-6、LM-9、W-PLN-LIVE；CL-PLN-7、CL-PLN-8 的兩種看法） |
| 讀過的證據 | `docs/governance/records/audit/issue-37-c1-r1.md` 第 8 節（C-1～C-12、RS-37-01～03；R1 `Verdict: BLOCKING`，commit `be05168`）；`docs/governance/records/worklog/issue-37.md`；`src/moto_copilot/planner/llm/` 全部（`budget.py` 的模組說明、`worst_case_usd`、`SpendAuthorization`、`SpendLedger`、`UsageTotals`；`transport.py` 的建構與 usage 讀取；`privacy.py` 的 `_views`、`text_problem`、`outgoing_problem`；`steps.py` 的 `_outgoing_text`）；`decision-20261120-pd5-model.md`；Bindings 第 2.6 節 RB-4；`decision-20261117-high-risk-categories.md` §3.1、§5 的 H-1 最低核對（「付費呼叫有額度上限並在超出前停止」）；`DESIGN.md` §9.1 的 LLM API 預算 |
| **結論** | **RS-37-01：**LM-4 的估計必須是**保守上界**；輸入改以 UTF-8 位元組數加固定的保留量計算（CL-PLN-19）。**RS-37-02：**上限的範圍是**一份 `SpendAuthorization` 物件**在**一個程式行程**中的總支出，同一份授權建立的全部 transport 共用一個累計（CL-PLN-20）；跨行程的累計不由程式保證，交 acceptor 在授權時決定（Q-ACC-37-1）。**RS-37-03：**送出前的檢查也套用到序列化之後的整份 JSON 文字，所以數值欄位也受座標樣式的檢查；不取整（CL-PLN-21）。R1-37-02：建構時的例外依 LM-5 是 `api_error`，不另設例外。#37 依 R-37-1～R-37-6 修改。**本 run 沒有任何 API 支出授權，本 record 不授權、不擴大、不解讀任何支出**；不改變 accepted 語義；沒有 escalation |

## 1. 不是 E-DA/D2；與 RB-4 的關係

三項都是 R1 明示「不是 implementation blocking finding」的契約不足（LM-4 沒有寫定估計是否必須是上界、累計的範圍；LM-6 沒有寫定數值欄位），本 DA 先前沒有作過被推翻的決定。

RB-4 保留給 acceptor 的是**任何付費動作的授權與它的額度**。本 record 只決定程式**如何執行**一份已經存在的授權（守門的計算方式與範圍），方向都是比現行更保守；它不建立、不擴大、不解讀任何授權，也不使任何程式路徑可以在沒有 `SpendAuthorization` 的情況下呼叫 API。這些程式語義是否符合 acceptor 之後給的某一份授權，由 acceptor 在授權時決定（第 4 節）。

## 2. 裁決

### 2.1 RS-37-01：最壞情況的估計必須是上界（CL-PLN-19）

**依據。** 高風險類別 H-1 的最低核對是「付費呼叫有額度上限並在超出前停止」；LM-4 的守門若可能低估，「超出前停止」就不成立。「字元數」不是 input tokens 的上界：繁體中文與其他非 ASCII 字元可能一個字元多於一個 token。

**規則。**

1. 每次呼叫前的最壞情況：輸入 token 的上界 ＝ `system` 的 UTF-8 位元組數 ＋ 輸入文字（送出的 JSON 文字）的 UTF-8 位元組數 ＋ 固定的保留量 **256**（訊息框架與特殊 token）；輸出 ＝ `max_tokens`（4096；依 Anthropic API，思考的 token 計入 `max_tokens`）。價格依 `PRICES`。理由：位元組層級的 tokenizer 每一個 token 至少涵蓋一個位元組，所以 token 數不超過位元組數；這不需要呼叫任何付費 API 或 tokenizer。**這個性質沒有以 Claude 的 tokenizer 實測（NOT VERIFIED，W-PLN-LIVE）**；保留量 256 是 MVP 的設定，沒有以真實呼叫驗證。
2. 呼叫之後：照現行以回應的 `usage` 累加；`usage` 讀不到或不合格時，以該次的最壞情況累加（現行，C-3）。累加的值若小於事前的最壞情況，照實記錄；若 `usage` 顯示的費用大於事前的最壞情況（代表上界的假設不成立），照實累加，並使之後的呼叫一律拒絕（`budget`），直到建立新的授權——不能讓一次不成立的上界繼續被信任。
3. 用語：費用是依 token 數與價格表的**估計**，不是帳單；價格表的日期寫在模組說明（現行）。

### 2.2 RS-37-02：上限的範圍（CL-PLN-20）

1. **範圍是一份 `SpendAuthorization` 物件。** 同一份授權物件建立的所有 transport（含重建）共用同一個累計；第二個 transport 不會重新從 0 開始。實作：在 `budget.py` 內以授權物件的識別（identity）對應到唯一的 `SpendLedger`，在程式行程的生命週期內保存（不寫檔、不讀環境變數，DD-PLN-4）。
2. **範圍不跨行程。** 程式不得寫檔（DD-PLN-4、LM-7），所以重新啟動之後，新的 `SpendAuthorization` 物件從 0 開始；跨次執行的總支出不由程式保證。
3. **授權物件只能由明確的呼叫建立**（LM-4，不變）。v1 沒有任何產品入口建立它；之後建立它的入口（W-PLN-LIVE 的接線）必須在同一個行程中只建立一份對應於 acceptor 的一次授權的物件，並在 worklog 或 run record 記錄每一次執行的估計支出（R-37-LIVE-1）。

### 2.3 RS-37-03：數值欄位（CL-PLN-21）

**LM-6 的檢查也套用到序列化之後的整份輸入文字**：`json.dumps(payload, ensure_ascii=False, allow_nan=False)` 的結果，在送出前以與字串相同的檢查（`plan.has_coordinate_pair`、`guard.has_high_precision_decimal`，兩種看法，CL-PLN-7、CL-PLN-8）判定；成立時 `privacy_block`，不送出。所以數值欄位（`start_fuel_pct` 等）以它序列化之後的寫法受檢查：例如 `start_fuel_pct = 12.345678` 有 6 位小數而且絕對值 ≤ 180，序列化後符合 `has_high_precision_decimal`，不送出。**不取整、不修改任何數值。** 理由：S22 寫「送給語言模型的內容沒有座標樣式的數值」，數值欄位與字串同樣是送出的內容；在序列化的文字上檢查，涵蓋任何欄位，不需要逐欄列舉範圍。誤擋的情形（騎士以 5 位以上的小數輸入出發油量）由 G-APP 的輸入元件避免（R-37-APP-1）；擋下時是 `PlannerUnavailable`（LM-8），是 fail closed。

### 2.4 R1-37-02：建構時的例外

**不設例外。** LM-5 的「SDK 或 client 拋出的任何 `Exception` → `api_error`」包括建構 client 時的例外；`not_configured` 只用於 LM-3 的兩個情形：`ANTHROPIC_BASE_URL` 指向其他主機（不建立 client），與建立後核對 `client.base_url` 的主機不符。Executor 依 R1 的要求修正。

## 3. 必要的 deltas

### 3.1 #37（PLN-5）的 targeted correction（與 R1-37-01、R1-37-02 一起）

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-37-1 | CL-PLN-19 第 1、2 點：`worst_case_usd` 改為 UTF-8 位元組數加 256；`usage` 的費用大於事前最壞情況時，該 ledger 之後一律拒絕；模組說明同步（估計、不是帳單；位元組上界的假設 NOT VERIFIED） | `planner/llm/budget.py`、`planner/llm/transport.py` |
| R-37-2 | CL-PLN-20：同一份 `SpendAuthorization` 物件只對應一個 `SpendLedger`（以物件識別對應，行程內保存）；以它建立的每一個 `AnthropicTransport` 共用這個 ledger；`usage()` 回傳該 ledger 的累計 | `planner/llm/budget.py`、`planner/llm/transport.py` |
| R-37-3 | CL-PLN-21：送出前對序列化之後的 JSON 文字套用 `text_problem`（兩種看法）；不取整 | `planner/llm/steps.py`、`planner/llm/privacy.py` |
| R-37-4 | 測試：(i) 中文為主的輸入，最壞情況以位元組計（例如 100 個中文字 → 300 位元組＋256）；(ii) 同一份授權建立兩個 transport，第一個用掉的額度使第二個在超出前拒絕（R1 的 probe 反轉）；兩份不同的授權各自獨立；(iii) `usage` 大於事前估計之後，下一次呼叫是 `budget`，工廠的呼叫次數不增加；(iv) `start_fuel_pct = 12.345678` → `privacy_block`，transport 的呼叫次數是 0；`50`、`50.5`、`12.3456`（4 位小數）照常送出；(v) R1-37-01、R1-37-02 的 regression | `tests/test_planner_pln5.py` |
| R-37-5 | 範圍：只改 `src/moto_copilot/planner/llm/`、`tests/test_planner_pln5.py` 與 worklog；不建立任何 `SpendAuthorization` 的產品入口；不呼叫任何 API；FM-6 不觸及 | — |
| R-37-6 | worklog：C-1、C-2、C-7 的處置引用本 record | `docs/governance/records/worklog/issue-37.md` |

修正後進行 R2（H-1、H-2）。

### 3.2 之後的 Tickets 與 work items

| ID | 對象 | Requirement |
| --- | --- | --- |
| R-37-PLN6-1 | PLN-6 | 不建立 `SpendAuthorization`；`ctx.planner` 由呼叫者注入（RN-1），整合測試只用 `ScriptedTransport`；`privacy_block` 依 LM-8 成為 `PlannerUnavailable`（UNDERSTAND）、`no_valid_change`（REPLAN）或 `not_generated`（EXPLAIN） |
| R-37-APP-1 | G-APP | 出發油量的輸入元件只接受整數或一位小數（0～100），使 CL-PLN-21 不會誤擋 |
| R-37-LIVE-1 | W-PLN-LIVE（acceptor 授權之後） | 建立 `SpendAuthorization` 的入口在一個行程中只建立一份對應於一次授權的物件；每一次執行的估計支出記在 worklog 或 run record；跨次執行的累計由該 work item 的紀錄負責 |

## 4. 需要 acceptor 的事項（只供之後授權時決定；現在不需要回覆）

本 record 沒有任何事項需要 acceptor 才能繼續 #37。下列問題在 acceptor 之後授權開發、Demo 或 E2 的 API 支出時（W-PLN-LIVE；RB-4）一併決定，由 Orchestrator 在授權請求中原樣轉達：

- **Q-ACC-37-1（上限的執行方式）：** 「程式對一份支出授權的上限，是以**估計的費用**（依 token 數上界與 2026-11-03 的價格表）在**同一次程式執行中**累計並在超出前停止；它不讀帳單，重新啟動之後不記得先前的支出。請在授權時決定：(a) 是否接受以估計值執行上限，以及要不要在授權金額內預留差額；(b) 這份授權涵蓋一次執行還是多次執行——若是多次，跨次的總支出由執行的 session 在 worklog 或 run record 累計，超過時停止，是否接受這種做法？」

## 5. Clarifications（追加在 `derivation-spec-pln.md` 第 13 節）

| ID | 內容 |
| --- | --- |
| CL-PLN-19 | LM-4：最壞情況是保守上界：輸入 token ＝ `system` 與輸入文字的 UTF-8 位元組數＋256，輸出 ＝ `max_tokens`；`usage` 讀不到時以最壞情況累加；`usage` 的費用大於事前最壞情況時，該授權之後的呼叫一律拒絕；位元組上界的假設與 256 的保留量 NOT VERIFIED |
| CL-PLN-20 | LM-4：上限的範圍是一份 `SpendAuthorization` 物件在一個程式行程中的總支出；同一份授權建立的 transport 共用一個累計；跨行程的累計不由程式保證（Q-ACC-37-1） |
| CL-PLN-21 | LM-6、S22：送出前的檢查也套用到序列化之後的整份 JSON 文字（兩種看法），數值欄位因此受座標樣式的檢查；不取整 |

## 6. 是否改變 accepted 語義；escalation；authority

**否。** RB-4、OC-1 §2.3、D-5 都不變：沒有新增支出授權，沒有任何程式路徑可以不經 `SpendAuthorization` 呼叫 API。CL-PLN-19、CL-PLN-20 使守門比現行更保守（H-1 的「超出前停止」）；CL-PLN-21 是 S22 的直接適用。**需要 acceptor：** 現在不需要；Q-ACC-37-1 在 W-PLN-LIVE 的授權時決定（RB-4 保留給 acceptor，本 DA 不代決）。**Boundary：在 OC-1 boundary 內。** **Escalation：沒有**（第 1 節；三項的替代做法中，一種會使守門低估或放過數值，現有證據足以裁決）。

## 7. 執行紀錄

只讀了「讀過的證據」列的檔案；搜尋都限定在上列路徑；沒有 `cd` 進 `docs/` 的子資料夾。沒有讀取、列出、搜尋或檢查 `data/` 或 `.env`，沒有執行任何程式或測試，沒有網路或 API 請求，沒有修改程式或測試，沒有派工任何 subagent。依派工指示不由本 DA commit。

Decision (RS-37-01～03): LM-4 的估計是保守上界（UTF-8 位元組數＋256；`usage` 超過估計後停止，CL-PLN-19）；上限的範圍是一份授權物件在一個行程中的總支出，transport 共用累計（CL-PLN-20）；序列化後的整份輸入也受 LM-6 檢查，不取整（CL-PLN-21）；建構時的例外是 `api_error`；#37 依 R-37-1～R-37-6；跨行程的上限語義交 acceptor 在授權時決定（Q-ACC-37-1）；不改變 accepted 語義；沒有 escalation。

## 8. 追加裁決：C-13（CL-PLN-21 的檢查範圍；2026-11-21）

| 欄位 | 內容 |
| --- | --- |
| 來源 | `docs/governance/records/worklog/issue-37.md` 第 15 節（15.8 的 C-13～C-16），修正 commit `dd5f1fa`、worklog commit `c8741cb`（pytest `9894 passed`）；`src/moto_copilot/planner/llm/steps.py` 的 `_outgoing_text`（第 206 行）與 `privacy.py` 的 `text_problem`、`outgoing_problem`；本 record 第 2.3 節、R-37-3、CL-PLN-21 |
| 決定者 | Design Authority（以 `gov-design-authority` 續派；binding 由派工者核對） |

**問題。** 第 2.3 節的本文與 R-37-3 寫「與字串相同的檢查」「套用 `text_problem`」，括號中卻只列 `has_coordinate_pair` 與 `has_high_precision_decimal`。對序列化之後的整份 JSON 文字套用完整的 `text_problem` 時，JSON 的跳脫（`\"`、`\n`）在空白之後被 `starts_like_path` 當成路徑的開頭，含引號或換行的一般行程描述被擋成 `privacy_block`。

**裁決：只做兩個數值的判斷式（CL-PLN-22，取代 CL-PLN-21 的「與字串相同的檢查」）。** 對序列化之後的整份文字，只以 `plan.has_coordinate_pair` 與 `guard.has_high_precision_decimal` 判定（兩種看法，CL-PLN-7、CL-PLN-8）；不在序列化文字上套用 `has_gpx_name`、`starts_like_path` 或 `text_problem` 的其他部分。理由：

1. 第 2.3 節的目的寫明是「數值欄位也受座標樣式的檢查」（S22 的「座標樣式的數值」）；序列化只是為了讓數值以它送出的寫法受檢查。本 DA 在本文寫「與字串相同的檢查」是措辭錯誤，括號中的兩個函式才是本意。
2. 字串的完整檢查（`.gpx`、路徑、座標、兩種看法）原本就在 `outgoing_problem` 中逐一套用到每一個字串欄位，沒有放寬；序列化文字上的路徑檢查不增加保護，只會因為 JSON 的跳脫產生誤擋，使騎士看到沒有原因的 `PlannerUnavailable`。
3. 兩個數值判斷式在序列化文字上不受跳脫影響（它們只看數字、小數點與分隔字元）。

**C-14～C-16（知悉）。** C-14：`json.dumps` 只對極小或極大的浮點數使用指數寫法，`start_fuel_pct`（0～100，R-37-APP-1 限為整數或一位小數）與其他數值欄位不會以這種寫法呈現座標；維持，記為樣式的邊界。C-15：lone surrogate 以 3 位元組計，使上界更大，方向保守；維持。C-16：`ledger_for` 在行程內保留授權物件，是 CL-PLN-20「行程內保存」的直接結果；維持。

**對 #37 的要求（Executor）。**

| ID | 要求 | 檔 |
| --- | --- | --- |
| R-37-7 | `_outgoing_text` 對序列化之後的整份文字，只以 `has_coordinate_pair` 與 `has_high_precision_decimal`（兩種看法）判定；`outgoing_problem` 的逐欄字串檢查不變；模組說明（`steps.py`、`privacy.py`）同步 | `src/moto_copilot/planner/llm/steps.py`、`src/moto_copilot/planner/llm/privacy.py` |
| R-37-8 | 測試：行程描述含 `"`、換行、空白後接引號或反斜線（例如 `去 "合成湖" 休息`、`第一段\n第二段`）時照常送出；`start_fuel_pct = 12.345678` 仍是 `privacy_block`；字串欄位中的 `ride.gpx`、`/home/x`、座標對仍由逐欄檢查擋下（既有案例）；原本記錄誤擋的測試依本節改寫，並在 worklog 列出改動的斷言 | `tests/test_planner_pln5.py`、worklog |

範圍不變（`planner/llm/`、`tests/test_planner_pln5.py`、worklog）；R2 涵蓋 R1-37-01、R1-37-02、R-37-1～R-37-8。

**是否改變 accepted 語義：否。** 本節更正本 DA 自己的措辭，S22 與逐欄的字串檢查不變；不涉及任何支出（RB-4）。**Escalation：沒有**（措辭錯誤，原意由第 2.3 節的目的與括號中的函式確定；不是 E-DA/D2）。

本節由本 DA 追加，上文沒有刪除；與第 2.3 節本文、R-37-3、CL-PLN-21 的「與字串相同的檢查」衝突時以本節為準。只讀了「來源」列的檔案；沒有讀取 `data/` 或 `.env`，沒有執行任何程式或測試，沒有修改程式或測試；依派工指示不由本 DA commit。

Decision (C-13): 序列化文字只以 `has_coordinate_pair` 與 `has_high_precision_decimal` 檢查（CL-PLN-22），字串的完整檢查仍逐欄進行；Executor 依 R-37-7、R-37-8 修改；C-14～C-16 維持；不改變 accepted 語義；沒有 escalation。
