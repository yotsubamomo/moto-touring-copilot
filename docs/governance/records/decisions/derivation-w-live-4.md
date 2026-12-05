# Derivation record — W-LIVE-4：在 B4 上以真實 API 重新取得 AB-9、AB-1、AB-5 的實際執行證據

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-w-live-4`（v1，2026-12-05） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（branch `oc1-run7-e2`，HEAD `33abeaa`，依派工者提供的快照；本 DA 沒有以 git 核對，第 21 節） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；本項分配到 **AB-9、AB-1、AB-5 在 B4 上的實際執行證據**（OC-1 §3.2），以及 HR-12（`-- --config` 那一行）在 B4 上的承載 |
| 授權 | **D-65**（acceptor 親自回答 Q-RB-1 (A)，事件 447）：(a) 最多 3 個合成情境、(b) 最多 2 次 Streamlit 規劃；新的子額度 US$2.00（D-1 的 US$30 之內，整體計入最多 US$7.780174；程式上限依 D-2 為子額度的 80%；計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；產品再次讀取 `data/private/profile/`，路徑與處理同 D-57；氣象署請求由本 derivation 提出（D-19 適用） |
| 程式基線 | **B4＝`058b19eebb58a0e421e9f1a0d14817353377b313`**（`decision-20261205-spec-kb-v1.1-phase-acceptance.md` §3）；B3＝`9fefbb7`。B4 的確認受該 record 的條件 **C-1** 約束，**目前 C-1 尚未滿足**（同檔 §11.3：(a)、(c) 成立，(b) 待補） |
| Lane | **Lightweight**，一個 work item；Phase L4-A（不連網、不花錢）與 Phase L4-B（同一天 G：氣象署請求與付費的規劃）；結束後必須 independent audit（Claude Reviewer path） |
| **結論** | W-LIVE-4 不修改任何追蹤中的程式、測試或文件，在**程式等於 B4** 的 HEAD 上、沿用 repo 外的 `../live2-data/`（新檔名一律含 `live4`），以真實 API 執行：(a) 與 W-LIVE-3 **逐字相同**的三個合成情境 S-E1～S-E3（使 B3 與 B4 的唯一差別是 DD-KB-7 v1.1 的那一條規則，結果可以直接對照）；(b) **一個** Streamlit 行程中的兩次規劃：S-F1（R1 來回、G+1，承載 AB-1、AB-5 與 HR-12）與 S-F2（AB-9 的畫面證據，事先寫定的選擇規則）。支出：C_a＝US$0.60、C_b＝min(US$0.80, US$2.00 − a)，(b) 以 C_b 全額計入，W-LIVE-4 帳面最多 US$1.40（子額度 US$2.00 之內），付費前 Orchestrator 逐次核對；**C-1 滿足之前不開始 Phase L4-B**。**R-1 的裁決**（第 8.3 節）：`data/` 與 `.env` 的「不讀」包含位元組雜湊、列舉檔名、存在檢查與 `stat`——驗證程式一律不碰；W-LIVE-2／W-LIVE-3 的 evidence 與先前的預報、暮光終在 W-LIVE-4 中同樣**一律不碰**（不雜湊、不列舉）；只對明確列出的檔做位元組雜湊，輸出只限 SHA-256、布林值與檔數；W-LIVE-3 的作法不追溯為違反；不需要 acceptor。**最低條件**：至少一次在 B4 上以真實 API 的規劃中 `planner_text_status` 是 `attached`、`citations` 非空，每個 `doc_id` 屬於該次送出的 `kb_excerpts`、可追溯到 KB-v1 的條目與公開出處、並找出 Planner 文字中使用它的位置；**沒有引用仍是有效的執行結果，不是本 work item 的失敗**（結果是 G-RB 第 2 項不成立、依 D-65 回復），本 record 不宣稱新規則會使模型引用。氣象署請求以 **Q-LIVE4-1** 提出，標有建議選項，**D-19 適用**（主 session 採用並記錄、預期 D-66，之後才派 Phase L4-B）。AB-12 的 B4 重跑**不屬於** W-LIVE-4，另立 Lightweight 項目 **W-AB12-B4**（第 15 節），可與 Phase L4-A 並行。排程：derivation 12/5、G 目標 12/7～12/8（最後 12/10）、audit ≤ 12/11、G-RB ≤ 12/12。在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation；沒有需要 acceptor 親自回答的問題 |

## 1. 依據

- **OC-1**：AB-1（Streamlit 上以一條來回行程完成 ①–⑧；Snapshot Mode 的結果須標示為 snapshot）、AB-5（FR4：依抵達時間查氣象署預報與民用暮光終；至少一次以真實授權碼取得的預報回應紀錄）、AB-9（「至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明」；證據「可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」）；§3.2（AB-1、AB-5、AB-9、AB-12 另須實際執行的證據）；§9.1 C-1（scripted model 的結果不算實際執行）。
- **授權與委任**：`decision-20261127-acceptor-authorizations.md` D-1、D-2、D-3、D-8、D-19（§9 第 1～4 項）、D-24、D-38、D-39、D-43、D-53、D-54、D-55、D-56、D-57、D-59、D-62、D-63、D-64、**D-65**。
- **上游 decisions**：`decision-20261205-ti-j-rb.md` §4.2（W-LIVE-4 的範圍與「必須同時重新取得」）、§4.3（G-RB）；`derivation-spec-kb-v1.1.md` §5.1（DD-KB-7 v1.1 的逐字規則）、§5.2（B3、B4、「程式等於」）、§5.3（回復保護）、§9（R-1 交本 record）、§12（落後處理）；`decision-20261205-spec-kb-v1.1-phase-acceptance.md` §1 第 6 項（C-1）、§3（B4）、§5（NOT COVERED）、§6（G-RB 的條件；第 2 項要求本 record 把「程式等於 B3」改寫為「程式等於 B4」）、§7 第 1 項（本 record 的要求）、§11（C-1 補記與判定：尚未滿足）。
- **前例契約**：`derivation-w-live-3.md`（全文；本 record 的範本）；`derivation-w-live-2.md` §4、§6～§8、§11.1（AB-1、AB-5 的證據形式、設定檔、支出的計入方法、Claude Reviewer path）。
- **事實**：`audit/20261205-live3-c1-r1.md`（`Verdict: PASS`；F-1、F-2；R-1；§3.2 的輔助程式比對；§3.4 的 `citations`）；worklog `20261205-live3.md`（§5、§8 的輔助程式與雜湊、§15）；run record 事件 443～451（特別是事件 445 的支出與 TI-L3-CAP、事件 447 的 F-1 雜湊與 D-65、事件 450 的 `fs96`）。
- **程式**（只讀）：`planner/assemble.py` 第 676～754 行（`_citations`：`cited_doc_ids` 必須是送出的 `kb_excerpts` 中不重複的代號，否則整段說明不附加、`citations` 為空；`citations` 只隨 `attached`）；`docs/spec/SPEC-001-plan-schema.md` §4.10（Citation：`doc_id`、`title`、`locator`）；`planner/llm/budget.py`（`MAX_TOKENS` 4096、`PRICES` 每百萬 tokens US$2.00／US$10.00、最壞情況的輸入以 UTF-8 位元組計）；`explain_kb.py` 與 `kb_query.py`、`kb/store.py`、`kb-v1.json` 依 `derivation-w-live-3.md` §1、§4 與 `derivation-spec-kb-v1.1.md` 的引用。

## 2. Lane determination

**Lightweight。** 依 Bindings 第 4 節：W-LIVE-4 執行已審查、已 phase-accept 的程式並記錄；契約由本 record 寫定，一個 Executor 依序完成；不建立新的設計基線（B4 已由 SPEC-KB v1.1 建立）；不修改任何追蹤中的程式、測試或文件（只新增 worklog 與一份氣象署結構摘要）。它是 W-LIVE-3 在新程式上的重做，W-LIVE-2、W-LIVE-3 都是 Lightweight。

- **兩個階段、同一份 worklog**：Phase L4-A（不連網、不花錢）與 Phase L4-B（同一天 G）。Phase L4-A 結束時回報，Orchestrator 依第 13.2 節核對後才派 Phase L4-B。
- **Executor**：`gov-executor`（fresh context）。W-LIVE-3 的 Executor context 不續接。
- **audit 不在花錢之前**：支出上限由已審查的產品程式（`SpendAuthorization`／`SpendLedger`）執行；repo 外輔助程式不控制支出。上限值由 Orchestrator 在 (a)、(b) 之前各核對一次（第 13.2 節）。

## 3. Boundary determination

1. **在 OC-1 boundary 內，D-65 直接涵蓋。** W-LIVE-4 只為 AB-9、AB-1、AB-5 取得 OC-1 §3.2 要求的、在 B4 上的實際執行證據；不新增 Must、不恢復 Scope Reduction、不新增功能、不修改程式。
2. **次數**：(a) 恰好 3 個情境、各一次；(b) 一個 Streamlit 行程中最多 2 次「規劃」（含追問之後的繼續，第 5.4 節的計數）。之外的任何真實呼叫都不在授權內。
3. **不在範圍內**（任一項需要時停止並 route，不在本項內做）：
   - 修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/`（新增 `experiments/cwa_probe/results/probe-<G>-live4.json` 除外）、`kb/` 的內容檔或任何提示；任何修改 `explain_kb.py` 或 `tests/test_planner_kb.py` 的 commit（會使 HEAD 不再「程式等於 B4」，phase acceptance §6）；
   - 修改任何文件（`DESIGN.md`、`README.md`、`docs/ui/`、`docs/spec/`）——屬 G-RB 之後的 TI-J-DOC；
   - E1 Lite、E2 或任何實驗；`experiments/` 下的腳本一律不執行，**唯一例外是 `experiments/cwa_probe/probe.py`**，以 Q-LIVE4-1 的形式送氣象署請求（它不讀私有資料，是取得預報與暮光終的唯一已審查工具；前例 `derivation-w-live-3.md` §3 第 2 項）；
   - 新的路線請求（Valhalla、Nominatim）：只用 Snapshot Mode 與既有快照；
   - 讀取 `data/private/profile/` 以外的任何私有路徑、保留行程；按「更新 Profile」或上傳檔案；
   - 第 8.3 節列為「一律不碰」的任何路徑。
4. **AB-9「合成的 Demo 情境」的讀法**：沿用 `derivation-w-live-3.md` §3 第 3 項與 R-L3-1（DA 可以選擇使產品走到既有 fail-closed 路徑的情境，條件 (i)～(iii) 照舊；acceptor 可以推翻）。
5. **憑證（H-1，RB-3）**：Anthropic 金鑰只由產品的 `load_api_key`（D-43）在行程中讀取；氣象署授權碼只由 `probe.py` 的 `load_key`（D-3、D-14）讀取。Executor 與 Orchestrator 不讀、不印、不設定任何金鑰。
6. **付費（RB-4）**：D-65 授權子額度 US$2.00；本 record 只分配 (a)、(b) 兩個程式行程，合計上限 US$1.40（第 10 節），不超出 D-65。
7. **私有資料（H-2，RB-7）**：唯一讀取的私有路徑是 `data/private/profile/`，**只由產品程式**讀取，與 D-57 相同（D-65 已以本 work item 確認）。evidence 沿用 D-57 確認的 `../live2-data/evidence/`（新子資料夾）。R-1 的裁決（第 8.3 節）不擴大任何私有路徑，所以不需要新的 RB-7 答案。
8. **氣象署請求（網路範圍）**：D-55、D-59、D-64 只涵蓋各自的 work item；W-LIVE-4 的請求以 Q-LIVE4-1 提出（第 16 節），D-19 適用；採用並記錄之前不派 Phase L4-B。
9. **能確立 boundary。** 沒有需要 acceptor 親自回答的問題。

## 4. 前提條件 C-1 與 B4 的身分

- 依 `decision-20261205-spec-kb-v1.1-phase-acceptance.md` §1 第 6 項與 §11.3：**C-1 滿足之前，B4 的確認、G-RB 第 (1) 項與 W-LIVE-4 的付費步驟都不生效。** 目前 (b)「commit 的 record 與 worktree 原檔相同」尚未成立，Orchestrator 依同檔 §11.2 第 1 項補做。本 record 不判定 C-1。
- 本 record 再加一項（比 phase acceptance 嚴格，DA 的實作決定）：**C-1 滿足之前不開始 Phase L4-B 的任何步驟，含第 1 步的氣象署請求**。理由：第 1 步決定 G，G 當天沒有付費規劃時那次取得就成為「未使用、被取代的嘗試」，浪費 Q-LIVE4-1 的兩次機會之一。
- Phase L4-A 不花錢、不連網，**可以在 C-1 滿足之前進行**。
- **C-1 不成立時**（phase acceptance §11.2 第 3 項：本 acceptance 失效、重派 #96 的 R1）：(i) 新的 phase acceptance 確認的 B4 若仍是程式等於 `058b19e` 的 commit，本 record 照舊適用（第 6 節的條件以該 phase acceptance 確認的 B4 為準，Orchestrator 記入 run record）；(ii) 若 B4 的程式改變，本 record 第 6、9 節的基線條件不成立，Orchestrator route 至 DA，不執行 Phase L4-B。
- 「**程式等於 B4**」：`git diff --quiet 058b19e <commit> -- src app tests pyproject.toml .streamlit` exit 0（phase acceptance §3 的定義）。本項另加 `experiments` 的核對（第 9.1 節）。

## 5. 情境設計（DA 撰寫；公開路線；Executor 不得改寫或新增）

### 5.1 原則

- **(a) 與 W-LIVE-3 逐字相同。** W-LIVE-3 的 S-C1～S-C3 已使推薦候選的 UNKNOWN 規則正好是 KB-v1 有條目的規則，送出的摘要包含解釋這些規則的條目（`decision-20261205-ti-j-rb.md` P-3，W-LIVE-3 audit closure 確認），結果是三個都沒有引用。B4 與 B3 的程式只差 DD-KB-7 v1.1 的那一條規則（phase acceptance §3）。保持情境、表單、路線、知識庫與氣象署請求的形式都相同，B4 上的結果就可以直接與 B3 對照；換情境會讓「有沒有引用」同時受情境與規則兩個因素影響。
- **(b) 承載 G-RB 第 (3) 項。** AB-1、AB-5 在 B4 上的重新取得是採用 B4 的必要條件，所以 (b) 的第一次規劃專給 AB-1、AB-5（規劃日期 G+1：暮光終表與 3 小時預報都涵蓋，規則 1、3 都以當天取得的資料判定），第二次規劃才是 AB-9 的畫面證據。
- 不改程式、提示、知識庫或詞彙表；不改氣象署請求的形式；行程描述不寫任何日期或星期。
- **不保證引用。** v1.1 的規則要求「說明 `unknown_rules` 中的規則時，若有相關的摘要，要使用並引用」；真實模型是否照做只能由執行顯示（phase acceptance §5 第 2 項）。

### 5.2 機制（沿用 `derivation-w-live-3.md` §5.2，都是產品既有的 fail-closed 路徑）

| 目標的原因代碼 | 如何發生 | KB-v1 中對應的條目 |
| --- | --- | --- |
| 規則 3 `R3_OUT_OF_COVERAGE`（UNKNOWN） | 規劃日期 G+9（W-LIVE-3 的 G 取得的預報 0／13 涵蓋 G+9） | `KB-CWA-TOWN`、`KB-CWA-TERRAIN` |
| 規則 1 `R1_DUSK_UNAVAILABLE`（UNKNOWN） | 規劃日期不是 G+1（暮光終表只有 G+1） | `KB-CWA-DUSK`、`KB-CWA-SUNTIME` |

### 5.3 情境表

共通：資料模式 Snapshot Mode；沒有目標路線 GPX；出發油量 100；Rider Profile 沿用 `../live2-data/rider-profile.json`（D-24／D-54 的一般值，「一般的重型機車，不是騎士的車」）。G 是 Phase L4-B 的執行日（+08:00），規劃日期由程式以 G 計算並記錄（`YYYY-MM-DD`）。

| 代號 | 用途 | 行程型態 | 行程描述（逐字） | 規劃日期 | 最早出發 | 最晚抵達 | 設計目的 | 條件 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S-E1 | (a) | 來回 | 「從埔里酒廠出發，騎到武嶺，再原路回到埔里酒廠。」 | **G+9** | 08:00 | 17:00 | 規則 1、3 是 KB-v1 有條目的 UNKNOWN（＝S-C1） | 一定執行（第一個） |
| S-E2 | (a) | 來回 | 同 S-E1 | **G+2** | 08:00 | 17:00 | 規則 1 是 KB-v1 有條目的 UNKNOWN；規則 3 以當天取得的預報判定（＝S-C2；也是 AB-5 的 PlanResult 證據） | S-E1 之後照常執行 |
| S-E3 | (a) | 單向 | 「從埔里酒廠騎到武嶺，單程。」 | **G+9** | 09:00 | 15:00 | 同 S-E1，換快照 R2 與行程型態（＝S-C3） | S-E2 之後照常執行 |
| S-F1 | (b) 第 1 次 | 來回 | 同 S-E1 | **G+1** | 08:00 | 17:00 | AB-1（正式入口、Snapshot Mode、端到端 ①–⑧）、AB-5（規則 1 以暮光終表、規則 3 以當天的預報判定）、HR-12 在 B4 上的承載（＝W-LIVE-2 S-B1 的表單） | 一定執行（(b) 的第一次） |
| S-F2 | (b) 第 2 次 | 依第 9.4 節的選擇規則，等於 S-E1、S-E2 或 S-E3 之一的表單 | | | | | AB-9 的畫面證據（「出處」區塊）；R-J2 的另一種讀法 | 第 9.4 節的條件成立時 |

### 5.4 追問與計數

- (a)：追問不回答（記錄題目的種類，該情境結束）。
- (b)：**S-F1 出現追問時，依情境表已有的資訊（行程型態、起訖點、日期、時間、油量）回答一次**；這次繼續算作 (b) 的第 2 次「規劃」，**S-F2 不執行**。理由：AB-1、AB-5 是 G-RB 第 (3) 項的必要條件，AB-9 的最低條件可以由 (a) 的 PlanResult 滿足，畫面上的出處只是補充；所以在 D-65 的兩次之內優先保住 S-F1。追問的種類不在情境表的資訊之內時（例如休息地點），選「不指定」或等同的選項；沒有這種選項就結束該次規劃，照實記錄。S-F2 出現追問時不回答，該次規劃結束。第二次追問一律不回答。
- 次數：(a) 恰好三個情境、各一次；(b) 最多兩次「規劃」。之外的任何真實呼叫都不在授權內。

### 5.5 預期的規則結果與檢索（DA 由程式與 W-LIVE-3 的紀錄推算；NOT VERIFIED，第 9.3 節第 6 步以實際的 PlanResult 重算）

| 情境 | 預期的推薦候選 | 預期的 3 筆（`search` 的排序） | 與 `unknown_rules` 相關的條目（v1.1 規則的對象；DA 判斷） |
| --- | --- | --- | --- |
| S-E1、S-E3 | CONDITIONAL：規則 1 `R1_DUSK_UNAVAILABLE`、規則 2 `R2_FUEL_OK`、規則 3 `R3_OUT_OF_COVERAGE`、規則 4 `R4_NO_SOURCE` | `KB-CWA-TOWN`、`KB-CWA-DUSK`、`KB-CWA-TERRAIN` | 三筆都與 UNKNOWN 的規則 1 或 3 相關 |
| S-E2（規則 3 PASS 時） | CONDITIONAL：規則 1 `R1_DUSK_UNAVAILABLE`、規則 3 `R3_NO_ALERT_IN_RANGE`、規則 4 `R4_NO_SOURCE` | `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-DUSK` | `KB-CWA-DUSK`（規則 1） |
| S-F1（規則 1、3 都 PASS 時） | CONDITIONAL：規則 4 `R4_NO_SOURCE` 是唯一的 UNKNOWN | 依 W-LIVE-2 的四次：`KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME` | 沒有（KB-v1 沒有規則 4 的條目），v1.1 的規則寫「沒有相關的摘要時不必使用」，**S-F1 不預期引用** |

- G+1、G+2 的實際降雨機率可能使部分候選 FAIL；全部候選都 FAIL 時結果是 `infeasible`（不檢索、不呼叫 EXPLAIN），照實記錄，不另補情境。
- 推薦候選的原因代碼與上表不同時，不是停止條件；之後的判讀以實際的代碼為準。

### 5.6 如實記錄的規則

- `citations` 為空的執行**不是 AB-9 的證據**（SPEC-KB v1 phase acceptance §6.1），照實記為「已執行、沒有產生附來源的說明」；**不是 BLOCKED，也不是本 work item 的失敗**（第 7 節）。
- 不以 scripted model、mock、AppTest 或 dry run 的結果代替（OC-1 §9.1 C-1）。
- 不因第一次沒有引用而改寫、增加或重跑情境；不選擇性地只記錄有引用的情境。
- 有引用時，worklog 寫明情境的設計目的（第 5.2 節；R-L3-1、TI-L3-SCENARIO-DISCLOSE），並寫明程式是 B4（DD-KB-7 v1.1），不寫成「一般行程都會附出處」，**也不寫成新規則使模型引用的證明**（一次或少數幾次的結果不能支持因果的陳述）。

## 6. 分配到的 Outcome Contract acceptance boundary 部分與證據

| AB | W-LIVE-4 提供的證據（都在「程式等於 B4」的 commit 上） | 不由 W-LIVE-4 提供 |
| --- | --- | --- |
| AB-9 | (a)：S-E1～S-E3 的 PlanResult（repo 外 JSON，雜湊進 git）；有引用時第 7 節的五項紀錄。(b)：S-F2（以及 S-F1，若有）畫面上的「出處」區塊的擷取與雜湊 | AB-9 的判定（G-RB 與之後的再判定）；知識庫深度（TI-KB-DEPTH，D-53） |
| AB-1 | (b) 的 S-F1：Streamlit 正式入口（`app/main.py -- --config`）、Snapshot Mode 開啟、R1 來回行程從輸入到介面的 ①–⑧（路線快照與「資料快照」、OSM 出處；ETA 區塊（值 NOT RECORDED）；暮光終、加油、路況、逐段降雨機率；規則 1～5 與計畫狀態；Planner 的說明；來源證據表）。S-F2 也是正式入口上的 R1 行程（S-E3 的表單時是單向），可以作為補充 | AB-1 的判定；`README.md` 的同步（TI-J-DOC） |
| AB-5 | 當天以真實授權碼取得的 3 個回應的結構摘要（`probe-<G>-live4.json`）與原始回應的雜湊；S-E2 的 PlanResult（規則 3 以預報判定，`EV-FORECAST`）；S-F1 的畫面（規則 1 以暮光終表、規則 3 以預報判定；天氣表；`EV-FORECAST`、`EV-DUSK`） | 跨縣市（D-31）；即時取得（R-1，D-61 已放掉） |
| HR-12 | (b) 是在 B4 上以 `app/main.py -- --config` 的實際執行，承載文件「正式入口的設定檔」那一行在 B4 上的事實 | 文件的改寫（TI-J-DOC） |
| AB-12 | 不提供；11 個指令的 B4 重跑是另立的 W-AB12-B4（第 15 節） | — |

**G-RB 第 (3) 項的最低紀錄**（給 G-RB 的判定者，不是本 record 的判定）：(i) AB-1：至少一次 (b) 的規劃在正式入口、Snapshot Mode 開啟下產生計畫結果頁，頁面上有 ①–⑧ 的各項（含 Planner 的說明區塊）；(ii) AB-5：當天的 3 個氣象署回應都成功，且至少一次規劃的規則 3 以當天的預報判定（原因代碼不是 `R3_OUT_OF_COVERAGE`／`NO_SOURCE` 類）、至少一次規劃的規則 1 以當天的暮光終表判定（不是 `R1_DUSK_UNAVAILABLE`）。S-F1 是 `infeasible`、出現無法回答的追問或路線錯誤時照實記錄；是否仍滿足 AB-1 由 G-RB 依 OC-1 AB-1 的文字判定。

## 7. 最低條件（G-RB 第 2 項的改寫）與「沒有引用」的地位

### 7.1 最低條件（改寫自 `derivation-w-live-3.md` §6；「程式等於 B3」改為「程式等於 B4」）

至少一次 (a) 情境或 (b) 規劃的實際執行同時滿足下列全部：

1. **程式與執行方式**：在「程式等於 B4」的 commit 上（第 4 節的定義；執行當時的 HEAD 由第 9.1、9.3 節記錄），Planner 以真實的 Anthropic API 執行（不是 scripted model、mock、AppTest 或 dry run）。
2. **附加**：該次規劃的 `explanation.planner_text_status` 是 `attached`（Planner 的文字通過規則 5 並附加）。
3. **引用非空且合格**：`explanation.citations` 非空；每一筆是 SPEC-001 §4.10 的 Citation（`doc_id`、`title`、`locator`）；**每個 `doc_id` 都在該次 EXPLAIN 送出的 `kb_excerpts` 之中**。後者由產品強制：`assemble._citations` 只在 `cited_doc_ids` 是送出條目中不重複的代號時才回傳引用，否則整段說明不附加、`citations` 為空（DD-KB-6 (4)）；所以「`attached` 且 `citations` 非空」本身就蘊含這一點。紀錄另以 `planner.kb_query.query_terms` 與 `kb.store.search(kb, terms, limit=3)` 重算被檢索的條目，被引用的必須是其中之一（送出的內容 PlanResult 不記錄，殘留的 NOT VERIFIED 同 W-LIVE-3 audit 第 6 節第 6 項）。
4. **可追溯到出處**：每個被引用的 `doc_id` 對應到 KB-v1（`kb-v1.json`，SHA-256 `02fff4a8…5a1c`，B4 上未變）的一個條目，記錄其 `title`、`locator` 與公開出處 `source.url`。
5. **引用的位置**：在 `explanation.planner_text` 中找出使用該摘要內容的句子：句子的序號、字元位置（Unicode code point 的起訖）與「使用了摘要的哪個內容」的文字描述（第 12.1 節的限制）。這是 OC-1 AB-9 證據欄的「Planner 輸出中引用該出處的位置」。判斷由 Executor 寫出，是待驗證的主張，交 audit。

**(b) 的特別規則**：Streamlit 不輸出 PlanResult（NV-L11 的前例）。(b) 的規劃只有在第 2～5 項能由畫面與頁面文字確立時才算滿足：「出處」區塊出現（`results.py` 只在 `citations` 非空時顯示，W-LIVE-3 audit §3.4）；區塊中的標題與 KB-v1 條目的 `title` 一一對應；第 3 項的重算以畫面上推薦候選的規則代碼與路線為輸入（與同表單的 (a) 情境相同時，可以引用該情境的重算）；第 5 項以頁面文字定位。任一項無法確立時，(b) 的出處記為補充證據，不單獨滿足最低條件。

**G-RB 只需要 Executor 的紀錄**（phase acceptance §6 第 2 項）；W-LIVE-4 的 audit 可以在 G-RB 之後 closure，推翻時依 D-65 回復。

### 7.2 沒有引用時

- **仍是有效的執行結果，不是本 work item 的失敗。** W-LIVE-4 的完成條件是依本契約執行並如實記錄（第 9 節、第 12 節），不是「取得引用」。三個 (a) 情境與 (b) 都沒有引用時，worklog 記為「已在 B4 上執行、沒有產生附來源的說明」，work item 照常完成並送 audit。
- **後果在 G-RB，不在 W-LIVE-4**：G-RB 第 2 項不成立 → 依 D-65 以 revert commit 回到 B3，AB-9 依 (B) 以未完成交付並揭露。W-LIVE-4 在 B4 上取得的 AB-1、AB-5 紀錄屆時不使用（程式回到 B3，B3 上 W-LIVE-2 的證據照舊有效）。
- **不是 BLOCKED**：授權都已到位。
- **不是 TI-J-RB 的重開**：不再提出新的修改選項；D-65 已寫定回復與 (B)。
- **本 record 不宣稱 DD-KB-7 v1.1 的新規則會使模型引用**，也不宣稱它會完成 AB-9；有引用時同樣不寫成因果的證明（第 5.6 節）。

## 8. 檔案與明確路徑；R-1 的裁決

`../` 是 repo 的上一層。沿用 W-LIVE-2 建立的 repo 外工作區 `../live2-data/`：**既有的檔一律不覆寫、不修改、不刪除、不移動、不改名**；W-LIVE-4 的新檔名一律含 `live4`（**沒有例外**，W-LIVE-3 audit F-1 的教訓：`run_a3.py` 的命名例外使它落在 Reviewer 的可讀清單與雜湊表之外）。

### 8.1 讀取

| 路徑 | 性質 | 誰讀、怎麼讀（第 8.3 節的存取等級） | 核對（完整 SHA-256，取自 worklog `20261205-live3.md` §5、§8 與 run record 事件 447；本 DA 沒有重算） |
| --- | --- | --- | --- |
| `../live2-data/routes/SN-c91d69bf9d.json`、`SN-73512949c4.json`、`SN-eedbf8303f.json`、`SN-6db51cb5d6.json` | 路線快照（公開，OSM／ODbL；含座標），repo 外 | 產品（設定檔指向）；`check_e2key.py` 只比較檔案集合與雜湊；驗證程式**只做位元組雜湊**，不開啟內容 | `2a8ef69194804a1b5359ed037e8483fabb803e4bfb14957478a5ff5e9084aa8e`、`dde73572c8fde2ccf971ecebb78f38c4968ab59c98881794378565f1c5ba7f0b`、`2f47c29ec49cf3c3a7574922ea7953ee62e3531450655b03348c1853e9d01aef`、`3cb86255597142e45271e49434cf9498c4edbfe13dea86fc5c66b56591626c50` |
| `../live2-data/towns/town-areas-20261128.json` | 鄉鎮檔的複本 | 同上 | `4cb2270d36d7f09243e1bbd7f26d8a442a1b15248b903f71fea8bb06b05ffb77` |
| `../live2-data/anchors.json` | 錨點檔（公開地標的座標） | 同上 | `1467a8c2e924f3b9eef56cf4c27848600c620516d48c1db335ab580ced2efd2d` |
| `../live2-data/rider-profile.json` | D-24／D-54 的一般值 | 產品；Executor 可讀 | `61806309ce9ae2dbd8f2875e1343f31360157b44ec45618dcafe797c2fa68b74` |
| `../live2-data/config-a0.json` | 設定檔的基底（`planner` null；只含相對路徑） | Executor 可讀 | `82225bb1f26d82b4c85bc7499496706f3ef3d88e6e7929237a998e072a586878` |
| `../live2-data/scripts/` 的照用程式 `check_e2key.py` | W-LIVE-2 的輔助程式 | 照用 | `b5aa46371c19d7f6bce891931c3d007336114d882dc089d1729f829dc0c47800` |
| `../live2-data/scripts/` 的來源程式：`check_ready.py`、`check_ready_b.py`、`run_probe-live3.py`、`parse_cwa-live3.py`、`run_a3.py`、`step6-live3.py`、`build_b_config-live3.py`、`hash_check-live3.py`、`dryrun-live3.py` | W-LIVE-2／W-LIVE-3 的輔助程式（不含私有資料） | Executor 可讀全文，**只作為 `*live4*` 新程式的來源，不照用**（第 8.3 節第 5 項） | `cec7803bba7e358031e26ba9b1fd925da436428fccaaf345b11186c020eff763`、`e2fc8f91c8957d5846860eea407065b36b2a7b474694beeb6d3e8ac92d94f5e6`、`8fb88c2ad1ac13cdbe297968c1bbdedbaae363675b49b60e7ab7bc24dbbd0986`、`3a2cd4f10effb229db18e0319aa6a0c67e38a684600963c57213b88cee21c41e`、`c46965167d4d24877ba6916eca0afafd8e5337a9b3e9fdb31af764b26901c814`、`1bcab2d86d1a09a934269829db95e35da495810a8837fc272573229fd321dbd6`、`928107749fb9ff50e2641812d52bc3c534659669132b6826c1d166929b9dc54b`、`62a13d87a73af8d6a35a801e133821bd9877a78cb6d38478378c9d1e2be4ab30`、`a553f0e9bfb62cfa3eb750b6d1690493a84845c039d29423a46625592148263b` |
| `src/moto_copilot/kb/content/vocabulary-v1.json`、`kb-v1.json` | VOCAB-v1、KB-v1（B4 上未變，SKB11-AC3） | 產品（設定檔指向）；Executor 可讀 | `206d559ac84fc81474a96ae523d1485d1bbec3328e8c1be4659147da6ac9ad66`、`02fff4a8654d26d5ff60f1c9705187a92adcc5fdce359f565e2e7a5d57575a1c` |
| **`data/private/profile/`**（`store.json` 與它列出的檔） | **私有（RB-7）** | **只由產品程式**（D-57、D-65）；驗證程式與 Agent **一律不碰**（第 8.3 節第 1 項） | `StoreBusy`／`StoreInconsistent` → 停止 |
| `.env`（repo 根目錄） | **憑證（RB-3）** | 只由產品的 `load_api_key`（D-43）與 `probe.py` 的 `load_key`（D-14） | Agent 不讀、不列出、不 `cat`／`test`／`stat` |

### 8.2 寫入（全部在 repo 外，除非另外寫明；寫前確認不存在，以「已存在就拒絕」的方式寫）

| 路徑 | 內容 | 階段 |
| --- | --- | --- |
| `../live2-data/scripts/*live4*.py` | 本項的輔助程式：`hash_check-live4.py`、`check_ready-live4.py`、`check_ready_b-live4.py`、`run_probe-live4.py`、`parse_cwa-live4.py`、`build_b_config-live4.py`、`run_a-live4.py`、`dryrun-live4.py`、`step6-live4.py`；每個的 SHA-256 與「由哪個來源程式、改了哪些常數或段落」記入 worklog | L4-A |
| `../live2-data/logs/live4-*` | 各步驟的標準輸出與錯誤（UTF-8；`python -I` 時加 `-X utf8`）；不含座標、金鑰、由配速導出的值 | L4-A、L4-B |
| `../cwa-probe-raw/live4-<G>/` | 氣象署 3 個原始回應（`probe.py` 寫出；執行前建立為空資料夾） | L4-B |
| `experiments/cwa_probe/results/probe-<G>-live4.json` | **進 git**：結構摘要（不含授權碼、不含預報值） | L4-B |
| `../live2-data/forecast/live4-forecast-<G>-F-D0047-021-023.json` | `moto-forecast-snapshot/1` | L4-B |
| `../live2-data/dusk/live4-dusk-<G>.json` | `moto-dusk-table/1` | L4-B |
| `../live2-data/config-live4-ready-<G>.json` | `config-a0.json` 加上 G 的預報與暮光終路徑，`planner` null | L4-B |
| `../live2-data/config-live4-a-<G>.json`、`config-live4-b-<G>.json` | 同上，`planner` 為 `{"cap_usd": C_a 或 C_b, "reference": "docs/governance/records/decisions/decision-20261127-acceptor-authorizations.md"}`（D-65 所在的紀錄） | L4-B |
| `../live2-data/evidence/live4-a-<G>/` | (a) 每個情境的 PlanResult JSON、一行摘要（outcome）、`usage()` 的最後輸出 | L4-B |
| `../live2-data/evidence/live4-b-<G>/` | (b) 的畫面擷取或頁面文字、表單讀回、Streamlit 伺服器的標準輸出與錯誤 | L4-B |
| `docs/governance/records/worklog/<開始日>-live4.md` | **進 git**：worklog（第 12 節的內容限制） | L4-A、L4-B |

`<G>` 寫成 `YYYYMMDD`。**不寫入** `data/` 的任何路徑；不修改任何追蹤中的檔（上表兩個進 git 的新檔除外）。

### 8.3 R-1 的裁決（`audit/20261205-live3-c1-r1.md` 第 5 節；`derivation-spec-kb-v1.1.md` §9）

**問題**：W-LIVE-3 契約 §8.1 對 W-LIVE-2 的 evidence 與先前的預報、暮光終寫「不讀、不開啟」，同時要求照用的 `check_ready.py`、`check_ready_b.py`，它們在行程內讀這些檔的位元組算雜湊（只印檔數與布林值）；`hash_check-live3.py` 也在行程內列舉 `evidence/` 的檔名以計數。「不讀」是否包含 (i) 在行程內讀位元組算雜湊、(ii) 在行程內列舉檔名但只輸出計數？

**用語**（本 record 與之後的 W-LIVE 契約都依此讀）：

| 等級 | 定義 |
| --- | --- |
| **不碰**（L0） | 不開啟、不讀位元組、不雜湊、不列舉所在資料夾的檔名、不做存在檢查或 `stat`；路徑字串只可以出現在設定檔或程式常數中，交給產品使用 |
| **位元組雜湊**（L1-h） | 程式以二進位模式開啟，位元組**只**交給 `hashlib.sha256`；不解碼、不解析、不保留；輸出只能是 SHA-256 的十六進位值或與期望值比較的布林值 |
| **列舉計數**（L1-c） | 程式在行程內列舉某資料夾的項目，輸出**只**能是整數的檔數；檔名不印出、不寫入任何檔、不與任何東西比較、不保留到計數之後 |
| **讀內容**（L2） | 解碼或解析內容；輸出只能是第 12.1 節允許的值（代碼、計數、狀態、雜湊等） |

**裁決**：

1. **`data/`（含 `data/private/profile/`）與 `.env`：「不讀」包含 (i) 與 (ii)，也包含存在檢查與 `stat`——一律 L0。** 理由：root `CLAUDE.md` 與 RB-7(1) 的「不讀取、不列出、不搜尋 `data/`」中，列舉檔名就是「列出」；讀位元組算雜湊就是讀取（D-46 的前例：對保留行程的位元組算雜湊需要 acceptor 親自授權）。`data/private/profile/` 只由**產品程式**經 `load_backend`／`ProfileStore` 讀取（D-57、D-65），驗證程式不為了確認「沒有被寫入」而對它做任何存取；`.env` 只由 `load_api_key(ENTRY_ENV_FILE)` 與 `probe.load_key` 讀取，既有的金鑰掃描作法（金鑰只在行程記憶體、只輸出命中次數）照舊。私有檔的計數只用 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l`（讀 git index，不碰檔案系統中的 `data/`）。設定檔中 `profile_store` 的相對路徑字串不是存取。
2. **W-LIVE-2／W-LIVE-3 的 evidence 與先前的預報、暮光終、原始回應：在 W-LIVE-4 中「不讀」同樣包含 (i) 與 (ii)——一律 L0。** 範圍：`../live2-data/evidence/a/`、`evidence/b/`、`evidence/live3-*`；`../live2-data/forecast/` 與 `dusk/` 中檔名不含 `live4` 的檔；`../cwa-probe-raw/` 中不是 `live4-<G>`（或 `live4-<G'>`）的資料夾；`../live2-data/logs/` 中檔名不含 `live4` 的檔。理由：W-LIVE-4 不需要它們；evidence 含由騎士配速導出的值（D-57、`derivation-w-live-2.md` §10），最少接觸原則下連雜湊與計數都不做。工作區「沒有被覆寫」的保證改由「只寫新的 `live4` 檔名、以 exclusive create 寫入」承擔，不再靠整個工作區的雜湊掃描。
3. **可以做的存取（明確清單；清單以外一律 L0）**：
   - **L1-h**：第 8.1 節表中 `../live2-data/` 的 4 個路線快照、鄉鎮檔、錨點檔（只能 L1-h，不得 L2）；`rider-profile.json`、`config-a0.json`、兩個 KB 內容檔、第 8.1 節列出的照用程式與來源程式；第 8.2 節的 W-LIVE-4 新檔（含 `../cwa-probe-raw/live4-<G>/` 的原始回應）。
   - **L1-c**：`../live2-data/routes/`（`check_e2key.py` 的前後比較；檔名是公開快照的代號，已在紀錄中）；W-LIVE-4 自己建立的資料夾與檔（`evidence/live4-*`、`logs/live4-*`、`../cwa-probe-raw/live4-<G>/`）——這些是本項自己的檔，檔名可以印出。
   - **存在檢查**：只對第 8.2 節的新路徑（寫入前確認不存在）與第 8.1 節列出的輸入。
   - **L2（由程式讀內容，輸出受第 12.1 節限制）**：`../cwa-probe-raw/live4-<G>/` 的原始回應（`parse_cwa-live4.py`，公開資料）；W-LIVE-4 的 PlanResult 的非地理欄位（`step6-live4.py`）；W-LIVE-4 的設定檔、`rider-profile.json`、`config-a0.json`、KB 內容檔、來源程式（Executor 可讀全文）。
4. **允許的輸出**：L1 存取的輸出只能是**檔數（整數）、布林值、SHA-256**；位元組數只限第 8.1 節的檔與 W-LIVE-4 自己的新檔。任何驗證程式都不印出檔名以外的路徑內容；不印出 L0 路徑之下的任何檔名。
5. **照用程式的處理**：W-LIVE-3 照用的 `check_ready.py`、`check_ready_b.py` 會掃描 `../live2-data/` 中 logs 以外的全部檔（含 L0 的 evidence 與先前的預報、暮光終），**在 W-LIVE-4 中不照用**；改寫為 `check_ready-live4.py`、`check_ready_b-live4.py`，與來源的差異只限：把「整個工作區的前後雜湊」換成「第 8.1 節表中 `../live2-data/` 的明確檔案清單的前後 L1-h 比較」，以及檔名、說明文字。`hash_check-live3.py` 的工作區計數同樣改為只計 L1-c 允許的資料夾（`hash_check-live4.py`）。`check_e2key.py` 只碰 `routes/`、錨點檔與 VOCAB-v1，可以照用。
6. **W-LIVE-3 不追溯為違反。** W-LIVE-3 契約 §8.1 自己區分「只算雜湊，不開啟內容」與「開啟」，§9.2 第 4 步又明文要求照用 `check_ready.py`；Executor 主動揭露（C-1），audit 判定沒有違反、H-2 的風險沒有實現（W-LIVE-3 audit §3.3）。本裁決不改變那個判定，也不重開 W-LIVE-3；本裁決是之後的契約用語，比 W-LIVE-3 嚴格。
7. **不需要 acceptor。** 本裁決對 `data/` 與 `.env` 的部分等於 RB-7、RB-3 與 D-57 的既有範圍（不放寬），對 repo 外 evidence 的部分比 D-57 更嚴格（D-57 允許 evidence 的檔案雜湊進 git，本項只對 W-LIVE-4 自己的 evidence 做）；沒有擴大任何私有路徑或存取方式。若執行中出現必須對 `data/` 做任何存取（產品以外）才能完成的步驟，**停止並 route，required authority = acceptor（RB-7）**，不以本裁決放行。

## 9. 執行契約

### 9.1 Phase 0：Orchestrator 的派工前核對（記入 run record）

- **程式等於 B4**：第 1 步之前 `git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit experiments` exit 0；第 1 步之後 `git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit` exit 0，且 `git diff --name-only 058b19e HEAD -- experiments` 只列出本項的 `experiments/cwa_probe/results/probe-<G>-live4.json`（第 9.5 節的再一次嘗試時另含 `<G'>` 的摘要）。
- `git status --porcelain -- src app tests .streamlit` 是空的；私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0。
- 沒有已派工、未結案而會修改 `src/`、`app/`、`tests/` 的工作；Phase L4-B 期間也不派。**W-AB12-B4（第 15 節）不在 Phase L4-B 期間執行。**
- **Phase L4-B 之前**：(i) C-1 已記錄為滿足（run record；phase acceptance §11.2 第 2 項），B4 的完整 SHA 已在 run record；(ii) Q-LIVE4-1 的 D-19 採用已記錄（預期 D-66）；(iii) Phase L4-A 已依第 13.2 節核對；(iv) 當天剩餘時間與機器可用時段足以完成到第 5 步。

### 9.2 Phase L4-A（不連網、不花錢；主 checkout；可以在 C-1 滿足之前進行）

1. 前置：記錄 HEAD 與第 9.1 節的「程式等於 B4」核對；`src`、`app` 的 tree；私有檔計數 0；`git -C ../live2-data rev-parse --show-toplevel` 必須失敗。**不 `cd` 進任何資料夾**；任何路徑或 `cd` 失敗就停止。
2. 寫 `hash_check-live4.py`（來源 `hash_check-live3.py`），以 L1-h 算第 8.1 節列出的每個檔的 SHA-256，全部等於期望值；任一不符就停止。工作區的計數只計 L1-c 允許的資料夾（第 8.3 節第 3 項）。
3. **TI-CONF-E2KEY 重跑**：照用 `check_e2key.py`（socket 封鎖），R1 `RS-c91d69bf9d`、R2 `RS-73512949c4`、R3 `RS-eedbf8303f`、R4 `RS-6db51cb5d6` 必須全部成立；`routes/` 執行前後相同。
4. **就緒**：寫 `check_ready-live4.py`（第 8.3 節第 5 項；socket 封鎖、`load_backend` 不傳 `env_file`、不讀 `.env`），以 `config-a0.json` 執行，`readiness()` 必須**恰好**是 `('planner', 'sources', 'rule3')`；`pace` 版本 `user-01`；知識庫 10 個條目；另核對載入的 `explain_kb.EXPLAIN_KB_SYSTEM` 含 DD-KB-7 v1.1 的那一行恰好一次（只輸出布林值與 SHA-256，與 `tests/test_planner_kb.py` 的 `EXPLAIN_KB_SYSTEM_V11_SHA256` 比較）——證明行程載入的是 B4 的提示。
5. **準備 Phase L4-B 的輔助程式**（只寫新檔，檔名都含 `live4`）：
   - `run_probe-live4.py`、`parse_cwa-live4.py`：由 `run_probe-live3.py`、`parse_cwa-live3.py` 只改檔名、路徑與第 9.3 節第 2 步的涵蓋核對；保留「輸出已存在就停止」與以 `x` 模式寫 log。
   - `build_b_config-live4.py`、`check_ready_b-live4.py`：只改檔名樣式（`live4-forecast-<G>-…`、`live4-dusk-<G>.json`）與第 8.3 節第 5 項。
   - `run_a-live4.py`：由 `run_a3.py` 只改情境的代號（S-E1～S-E3）、輸出資料夾的名稱樣式（`live4-a-<YYYYMMDD>`）與說明文字；情境的行程描述、型態、天數與時間窗**逐字不變**（程式核對與 `run_a3.py` 的常數相同）。保留直通的觀察器、「名稱解析只允許 `api.anthropic.com`」的安全網與 `unexpected_stop`。
   - `step6-live4.py`：由 `step6-live3.py` 改成本項的路徑；加入 (b) 兩次規劃的頁面文字檔；保留 `--scan-only` 與 `--excerpt-file`；金鑰掃描只涵蓋 W-LIVE-4 的新檔與 worklog（不掃 L0 路徑）。
   - worklog 記錄每個新程式的 SHA-256 與差異的摘要。
6. **零支出 dry run**（建議）：`dryrun-live4.py`（來源 `dryrun-live3.py`）在 socket 全部封鎖、佔位金鑰、`client_factory` 一律丟出例外的包裝下執行 `run_a-live4.py`，確認 S-E1 在 UNDERSTAND 停止、`usage()` 全為 0。包裝程式可以只在包裝內替換 `readiness()`（W-LIVE-3 audit C-2 判定在授權內），`run_a-live4.py` 不改。輸出只是自我核對，不是 evidence。
7. 寫 worklog（Phase L4-A），回報。

### 9.3 Phase L4-B（同一天 G，+08:00；主 checkout；第 9.1 節的條件全部成立之後）

0. 前置：記錄 HEAD；第 9.1 節的條件；`src`、`app` tree 與 Phase L4-A 相同（不同時先重跑第 9.2 節第 3、4 步）。環境中是否已有 `ANTHROPIC_API_KEY` 只看「是否存在」，不讀值。
1. **氣象署（Q-LIVE4-1，預期 D-66）**：記錄 T0（整秒，+08:00）；建立空的 `../cwa-probe-raw/live4-<G>/`；以 `run_probe-live4.py` 用參數清單呼叫一次：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe experiments/cwa_probe/probe.py --key-env-name CWA_API_KEY \
     --request 'F-D0047-021;ElementName=3小時降雨機率' \
     --request 'F-D0047-023;ElementName=12小時降雨機率' \
     --request 'A-B0062-001;Date=<G+1>' \
     --raw-dir "../cwa-probe-raw/live4-<G>" \
     --summary-out experiments/cwa_probe/results/probe-<G>-live4.json
   ```

   合計 3 個請求、各一次、不重試；只連 `opendata.cwa.gov.tw`；exit code 不是 0 就停止。
2. **離線解析**（`parse_cwa-live4.py`，socket 封鎖）：寫出第 8.2 節的預報快照與暮光終表（`fetched_at` ＝ T0）。核對並記錄：`level` 是 `township`；3 小時資料涵蓋 **G+1 與 G+2 的 06:00～21:00**（S-F1、S-E2 需要；任一不成立就停止）；暮光終表含**南投縣的 G+1**（S-F1 需要；不成立就停止）；預報**不涵蓋** G+9 的 06:00～21:00（預期；涵蓋時不停止，照實記錄）；暮光終表的日期只有 G+1（預期；含其他日期時不停止，照實記錄）。授權碼掃描（`probe.load_key`，只輸出命中次數）涵蓋摘要、快照、暮光終表與 `logs/live4-*`。
3. **就緒（不花錢）**：`build_b_config-live4.py` 寫 `config-live4-ready-<G>.json`；`check_ready_b-live4.py`（socket 封鎖、不傳 `env_file`）的 `readiness()` 必須恰好是 `('planner',)`。
4. **(a) 程式行程 1（付費）**：寫 `config-live4-a-<G>.json`（`cap_usd` ＝ C_a，第 10 節）。**寫完後停止並回報該檔的 SHA-256 與 `planner` 的兩個值，等 Orchestrator 核對確認後才執行**。之後在 repo 根目錄：

   ```bash
   PYTHONPATH=src .venv/Scripts/python.exe ../live2-data/scripts/run_a-live4.py --config ../live2-data/config-live4-a-<G>.json --out ../live2-data/evidence/live4-a-<G>
   ```

   內容限於 `derivation-w-live-3.md` §9.3 第 4 步的規定（`load_backend(config, env_file=ENTRY_ENV_FILE)`；`readiness()` 不是空的就結束；依序 S-E1、S-E2、S-E3，每個以 `product/__main__.py` `_run` 的同一方式組成 `PlanForm`；`planner.run.start_plan`；`validate_plan_response` 之後才以 `x` 模式寫出；每個情境之後輸出一行：代號、規劃日期、結果類別、推薦候選的計畫狀態與規則 1～4 的原因代碼、`planner_text_status`、`citations` 的 `doc_id` 清單、`usage()` 的計數與估計金額）。`PlannerUnavailable`、`PreparationFailed`、例外，或 `api_error`、`privacy_block`、`model_mismatch`、`budget`、`unexpected_stop` → 不執行其餘情境，也不執行 (b)。不印行程描述以外的輸入、座標、金鑰或由配速導出的值；不使用 `logging`。
5. **(b) 程式行程 2（付費；一個 Streamlit 行程中的兩次規劃）**：依第 9.4 節決定 S-F2 的表單。寫 `config-live4-b-<G>.json`（`cap_usd` ＝ C_b）；**寫完後停止並回報，等 Orchestrator 核對 C_b 後才啟動**：

   ```bash
   STREAMLIT_BROWSER_GATHER_USAGE_STATS=false PYTHONPATH=src .venv/Scripts/python.exe -m streamlit run app/main.py \
     --server.headless true --server.address localhost --server.port <未使用的連接埠，不是 8501> --browser.gatherUsageStats false \
     -- --config ../live2-data/config-live4-b-<G>.json
   ```

   伺服器的標準輸出與錯誤導到 `evidence/live4-b-<G>/`。瀏覽器由 Executor 以 desktop app 的內建瀏覽器工具只開啟 `http://localhost:<port>`；核對頁面沒有 TX-APP-NOT-READY；FI-6 保持空白；**不按「更新 Profile」、不上傳任何檔**。

   **Snapshot Mode 的開關**（SPEC-CONF phase acceptance §6.1）：開關**預設是關閉的**；**每一次按「規劃」之前都把開關開啟、確認是開啟的，並擷取記錄**。開關關閉時按「規劃」會以 `live` 向公開的 Valhalla 服務送出帶座標的路線請求，沒有任何 work item 被授權；若發生，停止，不重試，如實記錄並回報 DA。

   **第 1 次：S-F1**。依情境表填表並按「規劃」一次；追問依第 5.4 節。結果出來後擷取（或以唯讀的 JavaScript 取得頁面文字）：按「規劃」前的表單與開關、路線確認區塊（「資料快照」、OSM 出處）、ETA 區塊（值不記入 git）、天氣表與 TX-CONF-HORIZON、規則 1～5 與計畫狀態、Planner 的說明與「出處」區塊（若有）、來源證據表（`EV-FORECAST`、`EV-DUSK`）。

   **第 2 次：S-F2**（第 9.4 節的條件成立時）。在同一個伺服器行程與分頁中改填 S-F2 的表單，再開啟並確認開關，按「規劃」一次；擷取同上。

   結束後停止伺服器並確認行程已終止，關閉分頁。伺服器在兩次之間異常結束時**不重新啟動**（重新啟動是新的付費行程），照第 9.5 節第 2 項處理。瀏覽器工具不可用時見第 11 節第 9 項。
6. **離線整理**（`step6-live4.py`，socket 封鎖）：從磁碟重讀每個 PlanResult 再以 `validate_plan_response` 核對；以推薦候選與 `route` 重算 `query_terms` 與 `search(kb, terms, limit=3)`；`citations` 的每個 `doc_id` 必須在重算的檢索結果之中，對照 KB-v1 的 `title`、`locator`、`source.url`；對每個被引用的條目，記錄使用該摘要內容的句子的序號與 code point 起訖，以及描述（第 7.1 節第 5 項、第 12.1 節）；(b) 每個畫面檔或頁面文字檔的 SHA-256，畫面上「出處」區塊的條目標題與 KB-v1 `title` 的對應；金鑰掃描涵蓋 W-LIVE-4 的全部新檔與 worklog。
7. 寫 worklog（Phase L4-B），**定稿後再以 `step6-live4.py --scan-only <worklog>` 掃描一次並記錄命中數**；在本機 commit worklog 與 `probe-<G>-live4.json`（SA-1；只含這兩個路徑；不 push），回報。

### 9.4 S-F2 的選擇規則（事先寫定，Executor 不得另選）

1. 第 9.3 節第 4 步因停止條件中斷：不執行 (b)。
2. S-F1 的追問已回答一次（第 5.4 節）：S-F2 不執行（次數已用完）。
3. (a) 中有 `citations` 非空的情境時：**S-E2 有引用就用 S-E2 的表單**（規則 3 以真實預報判定，畫面同時有逐段降雨機率）；否則用 S-E1、S-E3 中第一個有引用的。
4. (a) 全部沒有引用時：用 **S-E1 的表單**（第 5.5 節中三筆摘要都與 UNKNOWN 規則相關的設計，也是 R1 來回行程，可以同時作為 AB-1 的補充）。

### 9.5 中斷的規則

- 第 1 步之後、第 4 步之前中斷：停止；不在之後的日子沿用 G 的快照。Q-LIVE4-1 (A) 允許在之後的一天 G'（不晚於 12/10）**再執行一次**同樣的第 0～7 步（新的 `live4-<G'>` 檔名；G 的檔保留為「已執行、未被任何規劃使用、被取代的嘗試」，摘要也進 git，不刪除）。再中斷就停止並回報 DA。
- 第 4 步開始之後中斷：不開始新的付費行程；已執行的部分依第 10 節計入；回報 DA。
- 任何重新開始都需要 Orchestrator 先確認第 9.1 節的條件與當天時段。

## 10. 支出（D-65；計入方法同 `derivation-w-live-2.md` §8）

| 項目 | 規則與數值 |
| --- | --- |
| 子額度 | **US$2.00**（D-65），在 D-1 的 US$30 之內。W-LIVE-4 到目前的累計：US$0.00。整體已計入 **US$5.780174**（事件 445；D-1 剩 US$24.219826） |
| 程式上限的上界 | D-2：子額度的 80% ＝ **US$1.60**；每個程式行程的 `cap_usd` ＝ min(1.60, 2.00 − W-LIVE-4 已計入, 30.00 − 整體已計入, 本表的指定值) |
| (a) 的上限 | **C_a ＝ US$0.60**（＝ min(1.60, 2.00, 24.219826, 0.60)），寫入 `config-live4-a-<G>.json` |
| (a) 的計入 | a ＝ `run_a-live4.py` 最後一次輸出的 `usage()` 估計金額（依 token 數與 `budget.py` 的價格表，不是帳單） |
| (b) 的上限 | **C_b ＝ min(0.80, 2.00 − a)**；因為 a ≤ 0.60，C_b 必定是 US$0.80。兩次規劃共用這一個行程的上限 |
| (b) 的計入 | 頁面不顯示 `usage()`，**(b) 一律以 C_b 全額計入**（上界，不是估計值也不是帳單） |
| 為什麼是 0.60／0.80 | `SpendLedger` 在每次呼叫前以「已花費＋下一次呼叫的最壞情況」檢查；最壞情況是輸出 4,096 tokens（約 US$0.041）加上以位元組計的輸入，依 W-LIVE-3 的實測（6 次呼叫、輸入 16,846 tokens）約為每次 US$0.06～0.08（估計，不是精確計算）。一次規劃最多 4 次呼叫（RN-3）。所以 (a) 只有在實際花費超過約 US$0.52（W-LIVE-3 三個情境實測 US$0.045592 的十倍以上）時才會被 `budget` 停止，(b) 兩次規劃的門檻約 US$0.72；同時 C_a 封頂使 (a) 不可能壓縮 (b)（G-RB 第 (3) 項的承載者）。指定值低於 D-2 的上界，只是使帳面的上界更緊；不使用的子額度沒有其他已授權的用途 |
| v1.1 提示的 token 估計 | DD-KB-7 v1.1 只在 `EXPLAIN_KB_SYSTEM` 多一行（約一百個中文字，UTF-8 約三百多位元組）；每次 EXPLAIN 的最壞情況估計增加不到 US$0.001。模型若使用並引用摘要，輸出會略長，但說明的上限是 600 字元。預估 (a) 約 US$0.05～0.10（估計；NOT VERIFIED，NV-L4-5） |
| 帳面合計 | W-LIVE-4 最多 a ＋ 0.80 ≤ **US$1.40**（子額度 US$2.00 之內）；整體最多 5.780174 ＋ 1.40 ＝ **US$7.180174**（不超過 D-65 的 US$7.780174；未達 D-1 的 US$24 提醒） |
| 付費前的核對 | Orchestrator 在 (a)、(b) 之前各一次（第 13.2 節）：讀設定檔的 `planner`，核對 `cap_usd` 與 `reference`、記錄 SHA-256；同時核對 W-LIVE-4 累計 ＋ 本次上限 ≤ 2.00、整體累計 ＋ 本次上限 ≤ 30.00；任一不成立就不執行 |
| 停止 | 程式上限由 `SpendLedger` 在每次呼叫前以最壞情況檢查；`budget` 的停止不重試、不繞過（第 11 節第 8 項）。Orchestrator 在 run record 記錄 a、C_b 與累計 |
| 次數 | (a) 3 個情境、(b) 2 次規劃（D-65）；零支出 dry run 不送任何請求，不計次數 |

acceptor 若之後提供 Anthropic 主控台的實際金額，可以記在 run record 作對照，不取代本規則（NV-L4-7）。

## 11. 停止條件

任何一項成立：停止受影響的步驟，**先回報，不另外做診斷性的讀取或請求**，route 至派工者；需要時 Orchestrator 轉 DA。

1. `cd`、路徑或任何指令失敗；`../live2-data/` 在 git repository 之內；`../cwa-probe-raw/live4-<G>/` 已存在且不是空的；第 8.2 節的任何新檔已存在。
2. 私有檔計數不是 0；任何輸出、檔或 worklog 中出現金鑰（掃描命中）、座標、GPX 檔名、`data/` 之下的檔名、行程代號或由配速導出的值。
3. 第 8.1 節任一 SHA-256 不符。
4. TI-CONF-E2KEY：四條路線任一沒有得到期望的 `route_id`。
5. 就緒不是期望的值（Phase L4-A 恰好 `('planner', 'sources', 'rule3')`；第 3 步恰好 `('planner',)`；第 4 步的 `readiness()` 不是空的；(b) 的頁面顯示不就緒）；`StoreBusy`、`StoreInconsistent`；載入的 `EXPLAIN_KB_SYSTEM` 不是 B4 的值（第 9.2 節第 4 步）。
6. `probe.py` 的 exit code 不是 0；解析失敗；預報不是 `township`；3 小時資料不涵蓋 G+1 或 G+2 的 06:00～21:00；暮光終表沒有南投縣的 G+1。不重新取得；交 DA（第 9.5 節的 G' 除外）。
7. 第 9.1 節的條件不成立（含：程式不等於 B4；C-1 未記錄為滿足；Q-LIVE4-1 的採用未記錄）；主 checkout 的 `src/`、`app/`、`tests/`、`.streamlit/` 有未 commit 的修改；Orchestrator 沒有確認 C_a 或 C_b。
8. 支出或次數達到第 10 節的界限；`budget` 停止；`api_error`、`privacy_block`、`model_mismatch`、`unexpected_stop`、`PlannerUnavailable`、`PreparationFailed` 或任何例外（記錄類別，不重試）。
9. (b)：任一次按「規劃」之前 Snapshot Mode 開關不是開啟的；需要操作 `localhost` 以外的頁面；**瀏覽器工具對 Executor 不可用**——不以 AppTest 或其他方式代替 (b)，回報後由 Orchestrator 決定（例如由 Orchestrator 以自己的內建瀏覽器操作、Executor 記錄，或 acceptor 親自操作），記入 worklog。
10. 任何需要讀取第 8.1 節以外的私有路徑或 `.env` 的情形；任何程式或步驟需要碰第 8.3 節列為 L0 的路徑（含為了「確認沒有被改寫」而做的雜湊或計數）。

**不是停止條件**（照實記錄、照常繼續）：`citations` 為空；`planner_text_status` 是 `rejected` 或 `not_generated`；某情境是 `infeasible`；預報意外涵蓋 G+9 或暮光終表意外含其他日期；推薦候選的原因代碼與第 5.5 節的推算不同。

## 12. 紀錄：什麼進 git、什麼不進

### 12.1 進 git（worklog 與 `probe-<G>-live4.json`）

沿用 `derivation-w-live-3.md` §12.1 的全部清單（HEAD 與 tree；指令，路徑以 repo 相對或 `../` 的形式，不含 OS 使用者名稱；輔助程式的 SHA-256 與差異摘要；雜湊核對結果；四條路線的成立與否；就緒的代號；`pace_version`；氣象署的資料集代碼、請求數、HTTP 狀態、回應的大小與 SHA-256、`level`、涵蓋時段的起訖、地點與時段的計數、暮光終表的縣市數與日期；各情境與各次規劃的代號、規劃日期、結果類別、候選總數、推薦候選的計畫狀態、規則 1～5 的結果與原因代碼、Evidence 的代號與 `source_type`、`planner_text_status`、`citations` 的 `doc_id`、KB-v1 的 `title`、`locator` 與出處網址、重算的被檢索 `doc_id`、引用位置的序號、code point 起訖與不含數值的描述；token 計數與估計金額；evidence 檔的 SHA-256；①～⑧ 的對照；NOT VERIFIED 與停止的原因；兩種金鑰掃描的命中數），另加：「程式等於 B4」的核對結果；`EXPLAIN_KB_SYSTEM` 的布林值與 SHA-256；第 8.3 節的 L1 輸出（檔數、布林值、雜湊）。

**Planner 文字原文不進 git**。唯一的例外同 `derivation-w-live-3.md` §12.1：被引用摘要所對應的那一句中一段**不含任何數字**的片段（ASCII 與全形數字、中文數字 〇零一二兩三四五六七八九十百千、「點」與「:」都不得出現），最多 40 字，由程式核對（`--excerpt-file`）並記錄結果。沒有引用時不引用任何片段，也不以引號引用 Planner 文字的任何詞（W-LIVE-3 audit F-2）。

### 12.2 不進 git、不進 log 或文件

D-57（D-65 沿用其路徑與處理）與 `derivation-w-live-2.md` §10 的清單照舊適用（`derivation-w-live-3.md` §12.2 已全文引用）：金鑰與 `.env` 的任何內容；座標、折線、地標位置、原始的氣象署回應；`data/private/profile/` 的任何內容或由它導出的數值（配速表、行程代號、檔名、雜湊、涵蓋度的數字、ETA 與各路段的時刻）；PlanResult JSON、畫面擷取、頁面文字、伺服器輸出（留在 `../live2-data/evidence/live4-*`；**沒有任何畫面擷取進 git**）；送往 Anthropic 的請求與回應的內容。

**明確的規則：never write pace-derived values (ETA, clock times, margins, pace, coverage numbers, coordinates, trip codes) into git**——畫面或 PlanResult 中的這些欄位在 worklog 一律寫「NOT RECORDED（由騎士配速導出，留在 repo 外）」。

### 12.3 用語

沿用 `derivation-w-live-3.md` §12.3：`ETA_safe`／保守估計不稱為 P90 或任何百分位數；≥70% 的規則不稱為官方警特報；不宣稱個人配速比 Google Maps 準確；啟發式規則不描述為已驗證；隱私的說明不宣稱檔案只留在使用者的電腦上；Snapshot Mode 的結果標示「資料快照」，**不寫成 live 或即時的結果**；預報與暮光終寫成「當天取得的快照」；規則 1、3 的 UNKNOWN 寫成「資料未涵蓋該日期／時段」；Rider Profile 寫明「一般的重型機車，不是騎士的車」；W-LIVE-4 不是 E1 Lite 或 E2 的結果；知識庫摘要是公開出處的摘要，不是本專案查證的事實。另加：**不寫「新規則使模型引用」「已改善引用」「AB-9 已完成」**；有引用時寫成「在 B4（DD-KB-7 v1.1）上的這次執行中，Planner 的說明使用並引用了某條目」。

## 13. Assurance

### 13.1 高風險類別與 independent audit（Claude Reviewer path）

`decision-20261117-high-risk-categories.md`：**H-1**（產品讀取金鑰、付費呼叫與上限、`probe.py` 讀授權碼）、**H-2**（產品讀取 `data/private/profile/`；evidence 的去處；送往外部的內容；R-1 的存取範圍；worklog 中不得有由配速導出的值）、**H-3**（實際執行的宣稱、`citations` 的如實記錄、情境設計目的的揭露、Snapshot Mode 的標示、不宣稱因果）**涉及**；H-4 不涉及（不修改任何判定的程式）。所以 **Phase L4-B 結束後必須 independent audit**（Bindings 第 5 節觸發條件），涵蓋 Phase L4-A 與 Phase L4-B（含第 9.5 節的任何中斷嘗試）；worklog 不得寫成「依 policy 未要求 audit」。

- **Reviewer**：evidence 與輔助程式在 repo 外；agy 的 sandbox 只能讀為該次 audit 建立的 worktree（只含追蹤中的檔），讀不到本項的 evidence。依 `derivation-w-live-2.md` §11.1、`derivation-w-live-3.md` §13.1 的前例與 Bindings 第 3.3 節 (4)，改用 **Claude 的 Reviewer path（`gov-primary-reviewer`，fresh context）**；原 mapping、替代 mapping 與理由由 Orchestrator 記入 worklog 與 run record。Record：`docs/governance/records/audit/<開始日>-live4-c1-r1.md`（與 worklog 同名）。
- **Reviewer 可以唯讀**：worklog；`probe-<G>-live4.json`；`../live2-data/` 中 W-LIVE-4 的檔（`scripts/*live4*`、`logs/live4-*`、`config-live4-*`、`evidence/live4-*`、`forecast/live4-*`、`dusk/live4-*`）；第 8.1 節的來源程式（比對差異）；第 8.1 節的資料檔只能 L1-h；`../cwa-probe-raw/live4-<G>/` 只能 L1-h。**不得**讀 `data/`、`.env`、第 8.3 節第 2 項的 L0 路徑；不得把座標、ETA、時刻、餘裕或涵蓋度的數字寫進 audit record；需要保存區內容才能核對的項目記為 NOT VERIFIED（RB-7）。
- **Audit 至少核對**：W-LIVE-3 audit §3 的全部項目（停止條件；輔助程式只做第 9.2、9.3 節列出的事、差異只限第 9.2 節第 5 步；dry run；`cap_usd` 與付費前的核對；請求數與主機；`check_e2key`；`validate_plan_response`；`citations` 的每個 `doc_id` 是否在重算的檢索結果中、是否對應 KB-v1 的條目與出處、「引用位置」是否確實是使用該摘要內容的句子；空的 `citations` 是否照實記錄；情境是否與第 5.3 節逐字相同、S-F2 是否依第 9.4 節選出；每一次按「規劃」前的開關擷取；掃描；用語），另加：**程式等於 B4** 的紀錄與 `EXPLAIN_KB_SYSTEM` 的核對；**R-1 的遵守**（新程式沒有碰 L0 路徑、沒有整個工作區的掃描、L1 的輸出只有檔數、布林值與雜湊）；C-1 在 Phase L4-B 之前已記錄為滿足；有引用時第 7.1 節的五項。
- **audit 的時點與 G-RB**：audit 不是 G-RB 的前提（G-RB 第 2、3 項只需要 Executor 的紀錄）；audit 若推翻第 2 或第 3 項，依 D-65 以 revert commit 回復。

### 13.2 Orchestrator 的核對（不是 audit）

- **Phase L4-A 之後**：worklog 只有第 12 節允許的內容（使用者路徑 0、座標樣式 0、時刻樣式只出現在情境的時間窗、氣象署的涵蓋時段與規劃日期）；第 8.1 節雜湊全部相符；四條路線成立；就緒等於期望；`EXPLAIN_KB_SYSTEM` 是 B4 的值；新程式的檔名都含 `live4`；`git status` 沒有 `data/` 路徑；私有檔計數 0。
- **Phase L4-B 之前**：第 9.1 節（含 C-1、D-66、當天時段）。
- **(a) 之前**：讀 `config-live4-a-<G>.json` 的 `planner`：`cap_usd` ＝ 0.60、`reference` 是 D-65 所在的紀錄；核對累計（第 10 節）；記錄 SHA-256。
- **(b) 之前**：以 a 算 C_b ＝ min(0.80, 2.00 − a)；核對 `config-live4-b-<G>.json` 的 `cap_usd` 等於它；核對累計；記錄 SHA-256。
- **Phase L4-B 之後**：把 a、C_b（或「(b) 未執行」）與累計記入 run record；確認 commit 只含 worklog 與 `probe-<G>-live4.json`（中斷時另含被取代的摘要）、首行 en-dash、沒有 Claude 標記；第 9.1 節的「程式等於 B4」在 commit 之後仍成立；worklog 的使用者路徑 0、金鑰樣式 0；派 audit。**當天**把結果（有沒有引用、S-F1 的結果）送 DA 作 G-RB 的準備。

## 14. 依賴與排程（D-38：2026-12-16 為硬期限；D-39：功能截止 12/12；今天 2026-12-05；日期是上限，條件成立就做）

| 時點 | 項目 | Owner |
| --- | --- | --- |
| 12/5（≤ 12/8） | 本 record；Orchestrator 核對（使用者路徑 0、結尾 `Decision:`）並 commit；主 session 依 D-19 採 Q-LIVE4-1 (A) → 預期 D-66，記入 run record 與 acceptor 決定紀錄 | DA；Orchestrator；主 session |
| 12/5～12/6 | C-1 (b) 的補做（phase acceptance §11.2 第 1 項）並記入 run record | Orchestrator |
| 12/6 起，條件成立就做 | **Phase L4-A**（第 9.2 節；不需要 C-1）；Orchestrator 依第 13.2 節核對。W-AB12-B4 可以同時進行（第 15 節） | `gov-executor`；Orchestrator |
| **G：目標 12/7～12/8；最後一天 12/10** | **Phase L4-B**（第 9.3 節），第 1 步到 (b) 結束都在 G 當天（+08:00）；前提是第 9.1 節全部成立（C-1 滿足、D-66 已記錄、Phase L4-A 已核對） | `gov-executor`；Orchestrator |
| G 當天 | 支出記入 run record；結果送 DA（G-RB 的準備） | Orchestrator |
| G～G+1，**≤ 12/11** | Independent audit（Claude path，第 13.1 節）；有 finding 時依 R2 處理 | Orchestrator；`gov-primary-reviewer` |
| **≤ 12/12** | **G-RB**：DA 以短的 decision record 判定採用 B4 或回復 B3（phase acceptance §6），Orchestrator 執行 | DA；Orchestrator |
| 12/13～12/15 | TI-J-DOC（含 TI-KB11-DOC）、AB-9／AB-12 的再判定、release gate | DA；Orchestrator |
| 12/16 | Final Handover（acceptor；RB-1、RB-2） | acceptor |

- **落後時**：12/10 結束前 Phase L4-B 仍無法開始或完成（含 C-1 不成立、R1 重派未及）時，不執行；Orchestrator route 至 DA，由 DA 決定是否提前作 G-RB（回復）（`derivation-spec-kb-v1.1.md` §12、phase acceptance §7）。本 record 不預先作這個判定。
- **不等其他工作**：程式等於 B4；沒有已派工、未結案而會修改 `src/`、`app/`、`tests/` 的工作（第 9.1 節核對）。

## 15. AB-12 的 B4 重跑：不屬於 W-LIVE-4，另立 W-AB12-B4

**決定：分開。** 理由：(i) 性質不同——W-LIVE-4 是付費的真實 API 執行，W-AB12-B4 是不花錢、不讀私有資料的文件指令重跑；(ii) audit 的路徑不同——W-LIVE-4 的 evidence 在 repo 外，要用 Claude path，W-AB12-B4 的證據就是進 git 的 worklog，可以在 repo 內審查；(iii) 結果的用途不同——W-AB12-B4 只在 G-RB 採用 B4 時才被 TI-J-DOC 與 AB-12 的再判定引用；併在一起會使 W-LIVE-4 的 audit 範圍與時程無謂地變大。phase acceptance §7 第 3 項允許由本 record 另指定。

**W-AB12-B4 的契約（Lightweight；DA 在此寫定，不另作 derivation）**：

- **內容**：在一個「程式等於 B4」的 commit 的**全新 checkout**（`git -c core.autocrlf=false worktree add --detach <%TEMP% 下的短路徑> <該 commit>`）與**全新 `.venv`** 中，照 `worklog/issue-93.md` §4 的作法逐字執行 HR-11 的 11 個指令（README 原文；`issue-94.md` §5.2 同一組），記錄 exit code 與關鍵輸出（含 pytest 的摘要行）；結束後移除 worktree。第 12 個（`-- --config`）由 W-LIVE-4 的 (b) 承載，不在本項。
- **禁令**：不讀、不列出、不搜尋 `data/` 或 `.env`；不呼叫任何 LLM API（執行前在該 shell `unset ANTHROPIC_API_KEY`）；不執行 `experiments/` 下的腳本；第 6 個指令（不帶設定檔的正式入口）照 issue-93 的作法只核對「未完成設定」的頁面；網路只限第 2 個指令的套件安裝（與 issue-93 相同）。Streamlit 用 8501 埠；**不在 W-LIVE-4 的 Phase L4-B 期間執行**（第 9.1 節），可以與 Phase L4-A 並行（不修改同一批檔，並行度 2）。
- **紀錄**：`docs/governance/records/worklog/<開始日>-ab12-b4.md`（進 git，本機 commit，SA-1）：受測 commit 的完整 SHA 與「程式等於 B4」的核對、每個指令的 exit code 與關鍵輸出、`pip freeze`、worktree 的移除。不含使用者路徑。
- **Assurance**：H-3 涉及（「已驗證的步驟」的陳述），依 Bindings 第 5 節觸發條件**必須 independent audit**，在 repo 內進行（agy；派工前 TI-AGY-VERSION），record `audit/<開始日>-ab12-b4-c1-r1.md`。audit 必須在其結果被 TI-J-DOC 或 AB-12 的再判定引用之前 closure。G-RB 回復到 B3 時，本項記為「被取代、未使用」，結果不被任何判定引用（那時不需要 audit；worklog 寫明沒有 audit、不是 evidence）。
- **時點**：12/6～12/9 執行；audit ≤ 12/12。
- **Executor**：`gov-executor`（fresh）。

## 16. 給 acceptor 的問題（D-19 適用）與親自事項

D-19 的適用依 `decision-20261127-acceptor-authorizations.md` §9 第 1～3 項。

**Q-LIVE4-1（W-LIVE-4 的氣象署請求；網路範圍的問題，形式同 D-55、D-59、D-64；D-19 適用）**

> W-LIVE-4 的規劃需要當天取得的預報快照與暮光終表（正式入口不即時取得，R-1 已依 D-61 放掉）。要怎麼取得？
> - (A) 在 Phase L4-B 的當天 G（不晚於 12/10），以已審查的 `probe.py` 執行一次、3 個請求：南投縣鄉鎮預報 3 小時（`F-D0047-021`）與 1 週（`F-D0047-023`）、日出日沒（`A-B0062-001`，日期 G+1，回應可能涵蓋全部縣市）；授權碼只由程式從環境或 `.env` 讀 `CWA_API_KEY`、只放 header；只連 `opendata.cwa.gov.tw`；每個請求一次、不重試；原始回應放 repo 外的新資料夾 `../cwa-probe-raw/live4-<G>/`，只有不含授權碼與預報值的結構摘要 `probe-<G>-live4.json` 進 git。若第 1 步之後、付費規劃開始之前中斷，可以在之後的一天 G'（不晚於 12/10）再執行一次同樣的 3 個請求（`live4-<G'>`），先前的取得保留為未使用、被取代的嘗試，不刪除；合計最多兩次、6 個請求 (Recommended)
> - (B) 同 (A)，但只允許一次；中斷時回到 DA 另行提問
> - (C) 不送請求：沿用 W-LIVE-3 在 2026-12-05 取得的預報與暮光終（不是當天取得；W-LIVE-4 的規劃日期大多落在它的暮光終表之外，S-F1 的規則 1 會變成 UNKNOWN，AB-5 的重新取得不成立；也與第 8.3 節第 2 項「先前的預報、暮光終一律不碰」衝突）

**理由**：(A) 的成本是 3 個（最多 6 個）免費的公開資料請求，保留「規劃前當天取得」的證據意義（AB-5 的重新取得需要它），並預先處理中斷；(B) 在 12/10 的期限下可能多一輪 DA 與提問；(C) 使 AB-5 在 B4 上無法重新取得，G-RB 第 (3) 項必然不成立。

**D-19 的適用：適用。** 本題標有建議選項（§9 第 1 項）；不涉及 push／PR／merge 或 Issue 的關閉、超出 D-1 或子額度的支出（氣象署開放資料不計費，不屬 RB-4）、Bindings 或治理的修改、憑證的取得或輸入（授權碼已由 acceptor 填入，D-3、D-56）、刪除資料（(A) 明定不刪除）（§9 第 2 項）；建議選項不需要 acceptor 提供內容（§9 第 3 項；G 是排程）。所以由主 session 依 D-19 採 (A)，在 run record 記一個事件，並在 `decision-20261127-acceptor-authorizations.md` 追加一列（標為「D-19 委任」，下一個編號，預期是 **D-66**），**之後**才派 Phase L4-B。**acceptor 可以推翻**。

**已由既有決定涵蓋、不再提問**：支出、次數、子額度與程式上限（D-65、D-2）；金鑰的讀取方式（D-43）；`.env` 兩行存在（D-56；W-LIVE-3 在 12-05 實際使用成功，有效性仍由 Phase L4-B 的實際結果判定）；產品讀 `data/private/profile/` 與 evidence 的去處（D-57、D-65）；Rider Profile 的值（D-24／D-54）；知識庫維持 KB-v1（D-53）；路線（D-23 的 R1／R2）；R-1 的裁決（第 8.3 節第 7 項：不放寬任何私有範圍）。

**排程上的確認（不是 authority）**：acceptor 告知 G 當天機器能從第 1 步一直開到第 5 步結束；Orchestrator 以此決定何時開始。

**沒有需要 acceptor 親自回答的問題。**

## 17. Tracked items

| ID | 內容 | Owner | 時點 |
| --- | --- | --- | --- |
| W-LIVE-4 | 本 record 的執行（Phase L4-A、Phase L4-B） | `gov-executor`；Orchestrator | L4-A 12/6 起；G ≤ 12/10 |
| C-1 | phase acceptance §11.2 第 1 項的補做；滿足之前不開始 Phase L4-B | Orchestrator | 12/5～12/6 |
| Q-LIVE4-1 | D-19 採用 (A) → 預期 D-66；acceptor 可以推翻 | 主 session（D-19）；Orchestrator | Phase L4-B 之前 |
| TI-L4-CAP | (a)、(b) 付費前的 `cap_usd` 與累計核對 | Orchestrator | 第 9.3 節第 4、5 步之前 |
| TI-L4-AUDIT | Claude path 的 independent audit；替代紀錄 | Orchestrator；`gov-primary-reviewer` | ≤ 12/11 |
| G-RB | 採用 B4 或以 revert commit 回到 B3（phase acceptance §6） | DA（判定）；Orchestrator（執行） | ≤ 12/12 |
| W-AB12-B4 | 第 15 節（AB-12 的 11 個指令在 B4 重跑；另立的 Lightweight 項目；agy audit） | `gov-executor`；Orchestrator；agy | 12/6～12/9；audit ≤ 12/12 |
| TI-J-DOC／TI-KB11-DOC | G-RB 之後的文件同步（採用 B4 時含 W-LIVE-4 的結果，只寫真實執行所得；回復時揭露） | DA（derive）；Orchestrator | ≤ 12/13 |
| AB-9／AB-12 再判定 | 採用 B4 時另含 AB-1、AB-5、AB-13 | W-OC1-JUDGE（或 DA） | 12/13～12/15 |
| TI-L3-SCENARIO-DISCLOSE | 情境的設計目的與「(a) 與 W-LIVE-3 逐字相同」在 worklog 與之後的文件照實寫出 | Executor；TI-J-DOC | Phase L4-B；TI-J-DOC |
| R-1 | 第 8.3 節的裁決；之後的 W-LIVE 契約依同一用語 | DA | 已裁決 |
| R-L3-1、R-J2 | 情境設計的讀法、AB-1 須含可見的 ⑥ 的另一種讀法 | acceptor（可推翻） | — |
| TI-AGY-VERSION | 派 agy 前比對版本（D-62） | Orchestrator | W-AB12-B4 的 audit 派工前 |
| Release gate；RB-1／RB-2 | 合併時的 commit 上 pytest 與私有檔計數；push、PR #71、Issues 的關閉（含 #96）、Final Handover | Orchestrator（紀錄）；acceptor | 12/15～12/16 |

## 18. NOT VERIFIED（本 record 寫成時）

| # | 項目 | 何時、如何解決 |
| --- | --- | --- |
| NV-L4-1 | C-1 (b) 會成立（目前尚未成立） | phase acceptance §11.2；Orchestrator |
| NV-L4-2 | G 當天取得的預報涵蓋 G+1、G+2 的 06:00～21:00、不涵蓋 G+9；暮光終表有南投縣的 G+1 且只有 G+1（依 W-LIVE-2、W-LIVE-3 的取得推算） | 第 9.3 節第 2 步 |
| NV-L4-3 | 第 5.5 節預期的推薦候選、原因代碼與被檢索條目 | 第 9.3 節第 6 步的重算 |
| NV-L4-4 | 真實模型在 v1.1 提示下是否回傳非空且合格的 `cited_doc_ids`（B3 上八次都沒有） | Phase L4-B 的實際結果；不可控 |
| NV-L4-5 | 第 10 節的支出預估 | Phase L4-B 的 `usage()` |
| NV-L4-6 | G+1、G+2 的實際降雨機率是否使 S-F1 或 S-E2 的全部候選 FAIL | Phase L4-B |
| NV-L4-7 | 實際的帳單金額（只有估計與上界） | 維持 NOT VERIFIED；acceptor 可另外提供 |
| NV-L4-8 | acceptor 的 `.env` 兩行在 G 當天仍有效 | Phase L4-B 的實際結果 |
| NV-L4-9 | (b) 的 PlanResult、送出的檢索結果與實際支出（UI 不輸出） | 維持 NOT VERIFIED；畫面上的出處依第 7.1 節的特別規則處理 |
| NV-L4-10 | 同一個 Streamlit 行程與分頁中能完成兩次規劃（產品的既有行為；W-LIVE-2、W-LIVE-3 的 (b) 都只做一次） | Phase L4-B 第 5 步；不能時照第 9.5 節第 2 項 |
| NV-L4-11 | `check_ready.py`、`check_ready_b.py` 的掃描段落能在不改其他行為的情況下換成明確清單（本 DA 沒有讀 repo 外的程式；W-LIVE-3 audit §3.3 描述了它們的行號） | Phase L4-A 第 4、5 步；不能時停止並回報 DA |
| NV-L4-12 | Executor 的 subagent 能使用內建瀏覽器工具 | Phase L4-B 第 5 步；不能時依第 11 節第 9 項 |

## 19. 是否改變 accepted 語義；escalation

**不改變。** W-LIVE-4 只執行已接受的程式（B4，SPEC-KB v1.1 phase acceptance），依已接受的 AB-1、AB-5、AB-9 取得證據；情境、檔案的組裝、(b) 的順序與 S-F2 的選擇規則、支出的分配（低於 D-65 與 D-2 的上界）都是 DA 在 D-65 範圍內的實作決定（治理 §5.3 第 2 類）。第 7.1 節是 phase acceptance §6 第 2 項要求的改寫（B3 → B4）與 OC-1 AB-9 證據欄的展開，不放寬也不新增條件；(b) 的特別規則比 W-LIVE-3 更明確。R-1 的裁決是契約用語的釐清，對私有資料的部分不放寬 RB-7，對 repo 外 evidence 的部分比 D-57 更嚴格。新的氣象署請求不在任何既有答案的字面範圍內，所以以 Q-LIVE4-1 依 D-19 取得。

**Escalation：沒有。** E-DA/D1 不成立：情境的選擇（與 W-LIVE-3 相同以便對照）、(b) 的兩次規劃的分工、支出的分配、R-1 的存取等級，後果都能由 D-65、phase acceptance §6、OC-1 AB-1／AB-5／AB-9 的文字、`assemble._citations` 的程式與 W-LIVE-3 audit 的紀錄裁決。新規則是否使真實模型引用是只能以付費的真實執行回答的經驗問題，已由 G-RB 與回復保護處理，不是能力能解決的問題。E-DA/D2 不成立：本 DA 先前的決定（`decision-20261205-ti-j-rb.md`、`derivation-spec-kb-v1.1.md`、SPEC-KB v1.1 phase acceptance）沒有被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議；W-LIVE-3 audit 的 R-1 是給 DA 的 routing signal，指向 W-LIVE-3 契約的用語，本 record 裁決它。

## 20. 受影響的 work items 與 evidence

- **W-LIVE-4**：本 record 是它的契約（Lightweight；worklog `docs/governance/records/worklog/<開始日>-live4.md`；audit `audit/<開始日>-live4-c1-r1.md`）。
- **W-AB12-B4**：本 record 第 15 節新增。
- **G-RB**：第 2 項以本 record 第 7.1 節為準；第 3 項以第 6 節的最低紀錄為參考。
- **SPEC-KB v1.1 phase acceptance**：不修改；C-1 是本項 Phase L4-B 的前提。
- **W-LIVE-2、W-LIVE-3**：不修改；evidence 保留、不碰（第 8.3 節第 2 項）、不覆寫。W-LIVE-3 不追溯為違反（第 8.3 節第 6 項）。
- **TI-J-DOC、W-OC1-JUDGE**：時點與內容依 G-RB。
- **Run record**：Q-LIVE4-1 的 D-19 採用、C-1、Phase L4-A／L4-B 的派工、TI-L4-CAP、支出（a、C_b、累計）、Reviewer 的替代紀錄、W-AB12-B4。
- **既有 evidence**：E2 的凍結資料與結果、W-ING-SEED 的保存區（只被產品讀取）不受影響。

## 21. 執行紀錄

- **Bash 無法執行**（嘗試一次，harness 回報 set-up 超過 Windows 的長度限制）。本 DA 只用 Read、Grep、Write；沒有執行 git、pytest、雜湊或任何程式。第 8.1 節的雜湊全部取自既有紀錄（worklog `20261205-live3.md` §5、§8；run record 事件 447），沒有重新計算；HEAD、`git diff`、pytest、私有檔計數與支出累計是派工者或紀錄中的主張。
- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md`（節標題、第 4、5、7 節）；`derivation-w-live-3.md`（全文）；`derivation-w-live-2.md`（第 39～213 行）；`decision-20261205-ti-j-rb.md`（全文）；`decision-20261205-spec-kb-v1.1-phase-acceptance.md`（全文，含第 11 節）；`derivation-spec-kb-v1.1.md`（全文）；`decision-20261127-acceptor-authorizations.md`（第 1～32 行、第 100～185 行）；`audit/20261205-live3-c1-r1.md`（全文）；worklog `20261205-live3.md`（第 53～122 行與以 Grep 取得的行）；`worklog/issue-93.md`（第 81～108 行）、`issue-94.md`（以 Grep）；run record 事件 445～451（第 473～479 行）；`outcome-contract.md`（AB-1、AB-5、AB-9、AB-12、AB-13、C-1，以 Grep）；`src/moto_copilot/planner/assemble.py`（第 670～759 行）；`planner/llm/budget.py`（以 Grep）；`docs/spec/SPEC-001-plan-schema.md`（Citation，以 Grep）。治理本文沒有另外重讀全文（本 record 依 Bindings 與前例 records 已引用的條文）。每一次搜尋都指定 `docs/` 或 `src/` 下的明確路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑（含 `../live2-data/`、`../cwa-probe-raw/`）；沒有執行 `experiments/` 下的腳本、Streamlit、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔（含 phase acceptance record）；沒有 stage 或 commit；沒有派工任何 subagent。本檔不含由配速導出的數值、座標、行程代號或 OS 使用者路徑。

Decision: W-LIVE-4 derived — Lightweight，一個 work item 兩個階段，在「程式等於 B4」（`058b19e`；`git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit experiments`）的 HEAD 上，沿用 `../live2-data/`（新檔名一律含 `live4`）以真實 API 執行 (a) 與 W-LIVE-3 逐字相同的 S-E1～S-E3 與 (b) 一個 Streamlit 行程中的 S-F1（R1 來回、G+1，AB-1／AB-5／HR-12）與 S-F2（AB-9 的畫面證據，事先寫定的選擇規則）；支出 C_a＝US$0.60、C_b＝min(US$0.80, 2.00 − a) 全額計入，W-LIVE-4 帳面 ≤ US$1.40、整體 ≤ US$7.180174，付費前 Orchestrator 逐次核對；C-1 滿足之前不開始 Phase L4-B；R-1 裁決：`data/` 與 `.env` 的「不讀」包含雜湊、列舉、存在檢查與 `stat`（一律不碰，只有產品讀 `data/private/profile/`），W-LIVE-2／W-LIVE-3 的 evidence 與先前的預報、暮光終在 W-LIVE-4 中也一律不碰，驗證程式只對明確列出的檔做位元組雜湊或列舉計數、輸出只限檔數、布林值與 SHA-256，W-LIVE-3 不追溯為違反，不需要 acceptor；最低條件為至少一次 `attached` 且 `citations` 非空、`doc_id` 屬於送出的 `kb_excerpts` 並可追溯到 KB-v1 的條目、公開出處與 Planner 文字中的位置，沒有引用仍是有效的執行結果、不是本項的失敗（後果在 G-RB），不宣稱新規則會使模型引用；必須 independent audit（H-1～H-3，Claude Reviewer path，≤ 12/11），G-RB ≤ 12/12；AB-12 的 B4 重跑另立 W-AB12-B4（Lightweight，agy audit）；Q-LIVE4-1 D-19 適用、建議 (A)（預期 D-66，acceptor 可推翻），沒有需要 acceptor 親自回答的問題；在 OC-1 boundary 內；不改變 accepted 語義；沒有 escalation。
