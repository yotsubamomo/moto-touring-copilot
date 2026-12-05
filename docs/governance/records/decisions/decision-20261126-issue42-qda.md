# Decision record — Issue #42（APP-4）R1 的 routing signals RS-42-01、RS-42-02，與 F-1、OBS-1～OBS-4、C-3、C-4 的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-issue42-qda`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 續派；binding 由派工者核對，本 record 不自述） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator（`run-20261121-oc1-run5.md` 事件 35～39），#42 R1（`Verdict: PASS`）之後、#42 結案與 SPEC-APP 的 SIA 之前；HEAD `076cc01`。Bindings m5（`f1451c4`）只改 `primary_reviewer` 的 mapping 順序，與本 record 無關 |
| Outcome Contract | OC-1（acceptor 2026-11-17 針對 `873e37a` 接受） |
| 受影響的 Spec | SPEC-APP v1（`derivation-spec-app.md` FI-2、PG-4、SS-5、CL-APP-13、§8.2；TI-APP-CONF-1） |
| 讀過的證據 | `docs/governance/records/audit/issue-42-c1-r1.md` 全文（R1，Claude path，`Verdict: PASS`，SHA-256 `7e1eb594598ffe6f56cb3b9d8cf6a89e4111dfaab006f4003212917bf7793331`；第 3 節 AC(4)、R-39-APP4-1、R-40-APP4-1、R-40-APP4-4，第 5 節 F-1，第 6 節 RS-42-01、RS-42-02 與 OBS-1～OBS-4）；`docs/governance/records/worklog/issue-42.md` 第 6 節 AC(4) 列（第 65 行）、第 8.1～8.3 節（瀏覽器紀錄）、第 12 節 C-1～C-4、第 389 行；run record 事件 35～39；`derivation-spec-app.md` FI-1～FI-7、SS-5、CL-APP-13；`decision-20261121-issue40-qda.md` §2.5 的 C-4；`docs/ui/UI_DESIGN.md` §6 第 123 行與 `docs/ui/UI_CR01_DELTA.md` §4 第 116 行（出發油量的元件） |
| **結論** | **RS-42-01**：在 SPEC-APP v1 中**接受為已知限制**，只限示範入口（正式入口 v1 不能規劃），因為 FI-2 成立、「採用的條件」顯示實際使用的值、示範全程標示為模擬；**但它不是正式入口可以接受的行為**：出發油量直接進入規則 2 的油量判定，畫面顯示的值與規劃使用的值不同而沒有任何提示，是 H-4 的 fail-open 方向。所以選 **(iv)**：記為 W-APP-CONF 必須滿足的條件，正式入口能規劃之前完成；本 run 不修改 `app/`（CL-APP-18）。**RS-42-02**：CL-APP-13 的「`app/`」只指 SPEC-APP 的檔案；Skeleton 的 callback 屬已結案的 SPEC-UI0，不受 CL-APP-13 約束，不需要任何處置（CL-APP-19）。**F-1** 由 #42 的 Executor 以 record-only 的 worklog 更正處理（或由 Orchestrator 在 run record 註記，不改寫 Executor 的 worklog）；**OBS-1～OBS-4、C-3、C-4** 都在契約內。**#42 不需要程式或測試的修改，不需要 R2；不需要重做任何已結案的 Ticket**。不改變 accepted 語義、acceptor 已確認的文字或 G3；不需要 acceptor；不是 E-DA/D2 |

## 1. 不是 E-DA/D2

兩項都是 routing signal（R1 明寫不是缺陷）；F-1 是 Low、non-blocking 的 finding，關於 worklog 的陳述，不涉及本 DA 的決定。RS-42-01 是 `decision-20261121-issue40-qda.md` §2.5 C-4（「判定不依賴哪一層擋下」）沒有涵蓋的新觀察：那時本 DA 處理的是兩位小數由哪一層擋下，沒有判斷前端拒絕的值仍留在欄位中、伺服器沿用上一次的值；R1 沒有推翻那項裁決（它仍成立）。(D1) 不成立：各選項的取捨可以由 H-4 的 fail-closed 原則、v1 正式入口不能規劃的事實與 §6.4 的範圍裁決（第 2.1 節）。

## 2. 裁決

### 2.1 RS-42-01：出發油量欄位的顯示與實際使用的值

**事實（依 worklog §8.3 的瀏覽器紀錄與 R1 的核對）。**
- (a) 前端以 `min_value`／`max_value` 拒絕 `100.1`、`-0.1`：欄位保留那段文字並顯示 Streamlit 自己的範圍錯誤，**值不送出**；伺服器沿用上一次套用的值規劃（實測先套用 80 再輸入 `100.1`，以 80 規劃）。載入另一個情境後欄位仍顯示 `100.1`，規劃使用情境的 21.0。SS-5 比較的是伺服器端的值，所以不出現過期提示。
- (b) `12.34`：`format="%.1f"` 使欄位顯示 `12.3`，伺服器得到 12.34；按「規劃」時 FI-2 擋下，TX-APP-FE-FUEL-PRECISION 出現在顯示 `12.3` 的欄位旁。
- FI-2「不合格的值不到達 `PlanForm`」在兩種情形都成立；結果的「採用的條件」顯示實際使用的出發油量。

**判斷。**
- (b) 是 fail closed：沒有規劃，錯誤訊息的內容（「請輸入整數或一位小數」）說明了原因；欄位顯示 `12.3` 使訊息看起來不貼切，是可讀性的問題，不是判定的問題。
- (a) 不同：規劃**有進行**，用的是騎士沒有在欄位上看到的值。出發油量直接決定規則 2（油量）的判定（`derivation-spec-pln.md` FM-1、SPEC-VAL FU），DESIGN §4.1 要求「出發油量必填、不預設滿油」——它的意思是規劃不得使用騎士沒有確認的油量。畫面雖然有 Streamlit 的範圍錯誤與「採用的條件」，但騎士可能在看到範圍錯誤之前就按了「規劃」，也可能不看採用的條件。在正式入口，這是 H-4 判定 3.4 第 3 項所說「處理缺漏、失敗或預設值的程式」的 fail-open 方向，不能接受。
- 在 **v1** 中，它只可能發生在**示範入口**：正式入口 v1 在 readiness 停止（BE-2），任何輸入都不規劃（APP-4 AC(2) 證明）。示範的資料全部是合成的、全程標示為模擬，結果不是行程的建議；所以在 v1 它不造成騎士依錯誤油量做決定的風險。

**選項。**
- (i) 換元件或格式：G3 Frozen 的 `UI_DESIGN.md` §6 與 DELTA §4 都把出發油量對應到 `st.number_input`（「0–100；送出後程式再檢查一次」）。換成 `st.text_input` 會偏離 G3 的元件對照，屬 acceptor 的事項；不在 v1 採用。保留 `st.number_input` 而改變它的參數（例如不設 `min_value`／`max_value`，讓超出範圍的值送到伺服器，由 FM-2 的 `start_fuel_out_of_range` 擋下；或改變 `format`）不偏離 G3，但前端的實際行為必須在瀏覽器中驗證，而且會改變 APP-2 已結案的程式。
- (ii) 欄位下方的說明：不能消除 (a) 的 fail-open，只把責任轉給騎士。不採用。
- (iii) 載入情境時強制重設欄位（例如以新的元件 key）：只解決 (a) 的「載入情境後」那一半。
- (iv) 記為 W-APP-CONF 的條件：在正式入口能規劃之前，由那個 work item 的 derivation 選定 (i) 中不偏離 G3 的做法（或在需要偏離時交 acceptor），並以瀏覽器證明。

**裁決（CL-APP-18）。**
1. **SPEC-APP v1 接受 (a)、(b) 為示範入口的已知限制**，列入 §8.2（「已知不在本 Spec 涵蓋內」）：瀏覽器中，前端拒絕的出發油量仍顯示在欄位中，規劃沿用上一次套用的值；兩位小數顯示為一位。「採用的條件」顯示實際使用的值。本 run 不修改 `app/`（APP-2 已結案；§6.4 不允許 APP-4 修改 `app/`；為只在示範入口出現的限制另開 Ticket 會增加治理沒有要求的審查循環）。
2. **正式入口能規劃之前必須消除 (a)（W-APP-CONF 的條件，R-42-CONF-1）**：規劃使用的出發油量必須等於這次按「規劃」時欄位顯示的值；做不到時不規劃（顯示欄位錯誤）。做法由 W-APP-CONF 的 derivation 決定，優先採用不偏離 G3 元件對照的做法（例如由伺服器以 FM-2 檢查範圍、不依賴前端的拒絕；載入情境或其他重設時使欄位的顯示與值一致），並以瀏覽器的紀錄證明 (a)、(b) 兩種情形；需要換元件時交 acceptor。(b) 的顯示一併處理。TI-APP-CONF-1 增列這一項。
3. **文件**：G-DOC 在 `DESIGN.md` §12（Limitations）寫明第 1 點的限制與它只在示範入口（R-42-DOC-1；TI-APP-DOC-1 增列）。
4. **SIA**：SAPP-AC2、SAPP-AC9 的判定不受影響（FI-2 成立；R-40-APP4-1 的紀錄完整）；SIA 在 §8.2 的核對中把本項記為已知、不涵蓋（R-42-SIA-1）。

### 2.2 RS-42-02：CL-APP-13 的範圍

**裁決（CL-APP-19）。** CL-APP-13 的「`app/` 的 Streamlit callback」**只指 SPEC-APP 的檔案**：`app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/`。依據：CL-APP-13 的對象欄是 PG-5、ER-1（兩個入口的錯誤處理），來源是 APP-2 R1 對 `page.py` 的觀察；CL-APP-6 已把 `app/ui0_*.py` 劃為 SPEC-UI0 的範圍。Skeleton（`app/ui0_mock_app.py`）的 `on_plan`、`on_clarify_reply` 讀取它自己欄位的輸入，是已結案、已由 acceptor 在 UI Delta Review 接受的 SPEC-UI0 的設計：它們不呼叫任何後端、只顯示寫定的模擬情境（CL-UI0-5），也不在產品路徑（DD-APP-7；E-9 證明兩個入口不載入它）。**不需要任何處置**，§6.0 對 `app/ui0_*.py` 的禁止照舊。R-40-APP4-4 的完整清單（含 Skeleton 的四個 callback）是正確的紀錄；APP-4 不需要修改。

### 2.3 F-1、OBS-1～OBS-4、C-3、C-4

| ID | 處置 | Owner |
| --- | --- | --- |
| F-1（Low）：worklog 第 65 行把 AC(4) 的掃描範圍寫得比實際寬 | **陳述更正，不修改測試。** AC(4) 本身成立（R1 的 K-12 掃描了中間畫面）。worklog 是 Executor 的紀錄，所以更正由 #42 的 Executor 以 record-only 的更新進行，寫成實際範圍：「AC(1) 各情境回覆後的最終畫面、AC(2) 各輸入的畫面、AC(3) 第 (7) 步；追問畫面與 AC(3) 的中間畫面由 R1 的 K-12 另外掃描」（R-42-1）。Orchestrator 不另派 Executor 時，可改在 run record 的 P8 事件註記本 finding 與實際範圍，**不改寫 Executor 寫的 worklog 文字**（Orchestrator 不作 Executor 的工作；治理 §2.1）。兩者擇一 | #42 Executor（R-42-1），或 Orchestrator 的 run record 註記 |
| OBS-1：測試以元件 key 的字面片段找追問的 radio 與回覆按鈕 | **在契約內**（元件的 key 不是 SS-2 的 session state 鍵，CL-APP-11 不適用）。之後修改 `session.py` 的 work item 可以提供這兩個 key 的常數；併入 TI-APP-PAGEDOC-1 的同一類維護事項 | 下一個修改 `session.py` 的 work item |
| OBS-2：R-39-APP4-1 的 audit hook 在 import 之後才安裝 | **在契約內**；「沒有其他寫入」的陳述範圍是觀測窗（AppTest 載入與兩個入口的執行）。SIA 重述 R-39-APP4-1 時寫明觀測窗，並引用 R1 的 K-10（觀測窗之外的寫入只屬 Streamlit 測試工具與程式庫）（R-42-SIA-1） | SPEC-APP SIA |
| OBS-3：worklog 第 389 行再次寫出 `24.1234, 120.5678` | **同意 Orchestrator 的處理**：把這份 worklog 加入 Q-ACC-APP-2 的出現位置清單。TI-APP-SENTINEL-1 的範圍本來就包含 records（`decision-20261121-issue40-qda.md` §7.3 第 4 點）；acceptor 判定需要替換時，worklog 與其他 records 一併處理 | Orchestrator（彙整）；acceptor（Q-ACC-APP-2） |
| OBS-4：AC(1) 沒有逐情境核對路線來源標籤與 RS-5 | **在契約內**；APP-3 的測試涵蓋，R1 的 K-9 確認整合後的畫面。SIA 在跨 Ticket 的核對中知悉 | SPEC-APP SIA |
| C-3：回覆追問之後，Streamlit 重新執行使鍵盤焦點回到文件開頭 | **在契約內**；SAPP-AC9 與 DELTA §11.2 的要求是「操作都可以只用鍵盤完成」，它成立（worklog §8.2）。這是 Streamlit 的行為（UI_DESIGN §8：標準元件無法控制焦點）；G-DOC 在 Limitations 寫明（R-42-DOC-1） | G-DOC |
| C-4：「全部候選」的 `st.dataframe` 在瀏覽器中有工具列（含下載） | **既有的 C-7**，tracked，屬 acceptor（`derivation-spec-app.md` §9.2）；不新增處置 | acceptor（既有） |

## 3. 必要的 deltas

**#42（APP-4）：不需要程式或測試的修改，不需要 R2。已結案的 #39～#41 不需要重做。**

| ID | 要求 | 位置 |
| --- | --- | --- |
| R-42-1 | worklog：第 65 行（AC(4) 列）依第 2.3 節 F-1 列改為實際的掃描範圍；C-1、C-2、C-3、C-4 的處置引用本 record（CL-APP-18、CL-APP-19）。record-only（orch-default §7 P7）。Orchestrator 不另派 Executor 時，改以 run record 的註記代替這一項的第一句 | `docs/governance/records/worklog/issue-42.md`（或 run record） |
| R-42-CONF-1 | W-APP-CONF（tracked，加入 TI-APP-CONF-1）：正式入口能規劃之前，消除 CL-APP-18 第 1 點的 (a)、(b)——規劃使用的出發油量等於按「規劃」時欄位顯示的值，否則不規劃；優先採用不偏離 G3 元件對照的做法，需要換元件時交 acceptor；以瀏覽器的紀錄證明 | W-APP-CONF 的 derivation 與 Ticket |
| R-42-DOC-1 | G-DOC（tracked，加入 TI-APP-DOC-1）：`DESIGN.md` §12 寫明 CL-APP-18 第 1 點的限制（只在示範入口）與 C-3 的焦點行為 | G-DOC |
| R-42-SIA-1 | SPEC-APP 的 SIA：§8.2 的核對包含 CL-APP-18 第 1 點（已知、不涵蓋）；重述 R-39-APP4-1 時寫明觀測窗（OBS-2）；OBS-4 知悉 | SIA 的派工 pack |

## 4. Clarifications（追加在 `derivation-spec-app.md` 第 13 節）

CL-APP-18、CL-APP-19，內容如第 2.1、2.2 節。

## 5. 是否改變 accepted 語義；escalation；authority

- **不改變 accepted 語義**（OC-1 的 intent、scope、constraints、acceptance semantics 不變）。CL-APP-18 把一項瀏覽器中的行為記為示範入口的已知限制，並把正式入口必須滿足的條件交給 W-APP-CONF；它不放寬 FI-2，也不放寬「出發油量必填、不預設滿油」——相反地，它要求正式入口在能規劃之前比 v1 更嚴格。CL-APP-19 釐清本 DA 在 CL-APP-13 的用語。都屬治理 §5.3 第 2 類。
- **不改變 acceptor 已確認的文字或 G3 Frozen Baseline**；本 record 沒有選擇偏離 G3 元件對照的做法（第 2.1 節 (i)）。
- **不需要 acceptor。** 只有在 W-APP-CONF 的 derivation 認為必須換元件時，那一點才交 acceptor（R-42-CONF-1）。
- **不需要重做已結案的 Ticket**（#39～#41）；#42 只有 record-only 的 R-42-1。
- **Escalation：沒有**（第 1 節）。**不觸及 FM-6。**

## 6. 執行紀錄

讀過「讀過的證據」欄所列的檔案與段落。執行：`git rev-parse --short HEAD`（`076cc01`）；`git status --short`（只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`）；R1 record 的 SHA-256（與派工給的 `7e1eb594…3331` 相同）；限定在 `docs/` 的搜尋與閱讀。沒有執行 pytest，沒有啟動 Streamlit 或瀏覽器（本 record 沒有修改程式）。沒有讀取、列出或搜尋 `data/`，沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有網路、API 或 LLM 請求；沒有修改程式、測試、worklog、run record 或 FM-6 的檔案；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-app.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS-42-01, RS-42-02, F-1, OBS-1～4, C-3, C-4): 出發油量欄位的顯示與實際值不同，在 v1 接受為示範入口的已知限制（FI-2 成立、採用的條件顯示實際值、正式入口不能規劃），正式入口能規劃之前由 W-APP-CONF 消除（R-42-CONF-1），本 run 不修改 `app/`；CL-APP-13 只指 SPEC-APP 的檔案，Skeleton 不需要處置；F-1 以 record-only 的 worklog 更正或 run record 註記處理；其他項在契約內；#42 不需要程式修改與 R2，不重做已結案的 Ticket；不改變 accepted 語義、已確認的文字或 G3；不需要 acceptor；沒有 escalation。
