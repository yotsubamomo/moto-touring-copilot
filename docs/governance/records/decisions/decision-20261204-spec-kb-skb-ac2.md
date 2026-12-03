# Decision record — SPEC-KB 的 SKB-AC2 整合證據由誰承擔

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261204-spec-kb-skb-ac2`（2026-12-04） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 388）：派 SPEC-KB 的 SIA 之前，請 DA 決定 SKB-AC2 的證據歸屬 |
| Spec | SPEC-KB v1（`derivation-spec-kb.md`；§15、§16 CL-KB-1～4） |
| 現況（派工者的陳述，待 SIA 核對） | KB-1（#77）、KB-2（#78）已結案；W-KB-CONTENT 在 `20b2002` 結案（`kb-v1.json` SHA-256 `02fff4a8…575a1c`）；W-KB-VOCAB 在 `5919ff0` 結案（`vocabulary-v1.json` SHA-256 `206d559a…ad66`）；`tests/` 中沒有任何測試讀入這兩個檔 |
| **結論** | SKB-AC2 **需要在 SIA 之前新寫一個測試**；KB-1、KB-2 的測試只用合成的知識庫與合成的詞彙表，不能作為 SKB-AC2 的證據。這是本 DA 的 derivation gap：§9 寫了 Spec 層級的整合條件，§6、§7 卻沒有任何 work item 承擔它。以 CL-KB-5 新增 Formal Ticket **KB-3**，只新增 `tests/test_kb_integration.py`，依 orch-default §7 結案，含自己的 R1；SIA 不取代 KB-3 的 R1。CL-KB-6 把 SKB-AC2 的「它們」「合成的路線」「情境」「通過 Schema」寫成可核對的形式，並把 SKB-AC1 改為 KB-1～KB-3；CL-KB-7 寫明 §6.0 的合成資料規則對 KB-3 的讀法。不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation |

## 1. 讀過的證據

- `derivation-spec-kb.md` 全文（§1～§16）。
- `decision-20261203-spec-ing-sing-ac2.md` 全文與 `derivation-spec-ing.md` §19 CL-ING-11（前例）。
- `src/moto_copilot/kb/content/kb-v1.json`、`vocabulary-v1.json`（全文）；`kb/store.py` 的 `search`（DD-KB-3、CL-KB-1 的計分與排序）；`kb/vocabulary.py` 的公開名稱。
- `planner/kb_query.py`（`query_terms`）、`planner/run.py`（`PlanContext`、`_check_context`、`_check_configuration`、`_plan` 中檢索與 AS-4 的位置、`start_plan`）、`planner/profile.py`（`PlaceVocabulary`、`check_vocabulary_for_profile`）、`planner/assemble.py`（`mask_names`）、`plan/tables.py`（`REASON_CODES`）。
- `tests/test_planner_kb.py` 第 1～310 行（KB-2 的合成知識庫、`Recorder`、`run_plan`、AC(1)(2) 的端到端測試）、`tests/test_integration_pln.py`（`store_route`、`Resolver`、`form`、`understand_reply`、`plain_reply`、`context`、`recommended`）、`tests/test_planner_pln3.py`（`profile`：`start_anchor` 是 None）、`tests/test_plan_con1.py`（`ROOT`）。
- worklog `20261204-kb-vocab.md`（D-50、D-52、AC-1～AC-8）；`20261204-kb-content.md` 中 `tags`、`query_terms`、C-1 的段落（Grep）。
- run record `run-20261127-oc1-run7.md` §4（Issues 到 #89）、§5、事件 370～372、385～388。
- `decision-20261117-high-risk-categories.md` §3.2～§3.4、§4、§5。
- Bindings 第 2.6、3.2、4、5、7 節。

沒有執行測試或任何指令（本 session 的命令工具無法啟動；讀取只用 Read／Grep／Glob）。兩個內容檔的 SHA-256 引用自 run record 事件 388 與 worklog，沒有重算。沒有讀取、列出或搜尋 `data/` 或 `.env`；搜尋都指定 `docs/`、`src/`、`tests/` 下的路徑。

## 2. 問題 1：既有測試是否已涵蓋 SKB-AC2

**不涵蓋。** SKB-AC2 要證明的是 L1、L2 的**實際內容檔**與 KB-1、KB-2 的程式串起來時的行為：

| SKB-AC2 的部分 | 既有最接近的證據 | 缺的部分 |
| --- | --- | --- |
| `kb-v1.json` 能被 `load_kb` 讀入 | W-KB-CONTENT worklog 的一次性讀回（不是測試，之後的修改不會被抓到） | 沒有測試讀入該檔 |
| `vocabulary-v1.json` 能被 `load_vocabulary` 讀入 | W-KB-VOCAB worklog AC-3 的一次性讀回 | 同上 |
| 以它們走 `start_plan` → `plan`，`citations` 非空 | `test_planner_kb.py::test_ac2_start_plan_to_plan_sends_the_excerpts_and_attaches_their_citations` | 知識庫是合成的 `KB-DEMO-*`，詞彙表是合成的 `SYN-*`；與實際內容檔無關 |
| 實際內容的 `tags` 對實際情境會命中 | W-KB-CONTENT worklog：每個 tag 都在 `query_terms` 的聯集中 | 「能被產生」不等於「在一個走完的情境中命中並成為出處」 |

`kb-v1.json` 的特性使這個缺口是實質的：10 筆條目的 `road_names` 全部是空的，`tags` 只有規則 1～3 的結果與 reason code，沒有 `status_*`、`trip_*` 或規則 4 的關鍵字（W-KB-CONTENT worklog D-5）。KB-2 的合成知識庫正好相反，它命中的是 `status_CONDITIONAL`、`rule_4_UNKNOWN`、`trip_round` 與道路名稱。所以 KB-2 的測試通過，不能說明實際內容會命中。把 KB-2 的測試與兩份 worklog 的讀回拼成 SKB-AC2 的證據，等於把「以它們走 `start_plan` → `plan`」改寫成「各自讀得進來」。這會降低 §9 的條件，而 DA 不得降低。

## 3. 問題 2：歸屬、lane 與 audit

**歸屬：新增 Formal Ticket KB-3（CL-KB-5），與 SPEC-ING 的 ING-4 同形式。** 考慮過的選項：

| 選項 | 判斷 |
| --- | --- |
| (a) SPEC-KB 內的 Formal Ticket KB-3 | **採用。** SKB-AC2 是 SPEC-KB 這份 Formal Spec 的驗收條件，屬已接受的 OC-1；由 DA 在 Spec 內 derive 一張 Ticket，不需要 acceptor 另作指示，也不會把 Formal 的工作拆成 Lightweight（Bindings 第 4 節，治理 §3.3） |
| (b) Lightweight work item（例如 W-KB-INT） | 不採用。Bindings 第 4 節：Lightweight 不產生 Spec／Tickets，它的 Outcome Contract 是 acceptor 在對話中的直接指示；L1、L2 列為 Lightweight 的理由（依格式產生內容檔、需要網路授權）在這裡不成立，本項是 Spec 範圍內的測試程式 |
| (c) 重開 KB-2 | 不採用。KB-2 已依 orch-default §7 結案；它的範圍與 AC 不含實際內容檔（內容是 L1、L2，§2「不屬於本 Spec」與 §7），重開會改寫已結案 Ticket 的契約 |
| (d) 由 SIA 的 Reviewer 寫測試 | 不可行。Reviewer 不實作（治理 §2.3），SIA 只核對既有證據 |

**檔案**：只新增 `tests/test_kb_integration.py`。可以匯入、但不修改既有的測試模組與輔助；缺少的輔助（例如接受 vocabulary-v1 代號的 resolver）寫在新檔內。不修改任何產品程式、兩個內容檔或既有測試。若需要修改既有檔才能寫成，Executor 停止並回報 DA。

**Audit**：KB-3 依 orch-default §7 結案，與 KB-1、KB-2 相同，含自己的 R1。理由與前例相同：Formal Ticket 的 independent audit 不在 DA 能豁免的範圍；SPEC-KB 有三張 Ticket，不適用單 Ticket fast path（治理 §4.7；Bindings 第 5 節）；Ticket 的 R1 與 SIA 是不同的 audit instance，不得互相取代或事後重新標示。

## 4. 問題 3：情境、命中的 `query_terms` 與 SKB-AC2 的讀法

**情境的選擇。** 沿用 `tests/test_integration_pln.py` 的合成世界（合成的路線快照、配速、加油站、暮光、規則 3 的 stub、Profile 的 `start_anchor` 是 None），只把三樣換成實際的東西：`PlanContext.vocabulary` 是 `vocabulary-v1.json` 讀入的 `PlaceVocabulary`，`PlanContext.knowledge` 是 `kb-v1.json` 讀入的 `KnowledgeBase`，腳本化的 UNDERSTAND 回覆以 vocabulary-v1 的三個 landmark 代號表示行程。選 landmark（不選 road）是因為所有 landmark 名稱都沒有數字，避免模板中的路線名稱與規則 5 的數字檢查互相干擾；road 的名稱與別名（台14 等）有數字，不是本 AC 要證明的部分。三個代號的建議是 LM-03（東勢區公所）、LM-04（谷關）、LM-02（武嶺），Executor 可以換成其他三個不同的 landmark，換的理由記入 worklog。`check_vocabulary_for_profile` 在 `start_anchor` 是 None 時只重新核對詞彙表本身，所以 vocabulary-v1 能直接用於這個 Profile。

**命中的 `query_terms`（DA 依檔案內容與 DD-KB-3、CL-KB-1 推得，Executor 以執行核對）。** 該情境是 `test_planner_kb.py` 所記的 CONDITIONAL 計畫：規則 1～3 PASS、規則 4 UNKNOWN、來回。依 `plan/tables.py` 的 TB-2，規則 1、2、3 的 PASS 只有一個代碼，規則 4 沒有來源時是 `R4_NO_SOURCE`。所以 `query_terms` 是 `rule_1_PASS`、`R1_WITHIN_LIMIT`、`rule_2_PASS`、`R2_FUEL_OK`、`rule_3_PASS`、`R3_NO_ALERT_IN_RANGE`、`rule_4_UNKNOWN`、`R4_NO_SOURCE`、`status_CONDITIONAL`、`trip_round`，加上合成路線的道路名稱。對 `kb-v1.json` 的計分：

| 條目（檔案順序） | 命中的 tag | 分數 |
| --- | --- | --- |
| `KB-CWA-POP` | `R3_NO_ALERT_IN_RANGE`、`rule_3_PASS` | 2 |
| `KB-CWA-ALTITUDE` | `R3_NO_ALERT_IN_RANGE`、`rule_3_PASS` | 2 |
| `KB-CWA-UPDATE` | `R3_NO_ALERT_IN_RANGE` | 1 |
| `KB-CWA-SUNTIME` | `R1_WITHIN_LIMIT`、`rule_1_PASS` | 2 |
| 其他 6 筆 | — | 0 |

依分數、同分依檔案順序、`limit` 3：`["KB-CWA-POP", "KB-CWA-ALTITUDE", "KB-CWA-SUNTIME"]`。`rule_2_PASS`、`R2_FUEL_OK`、規則 4、狀態、行程型態與道路名稱都沒有命中。KB-3 以字面清單斷言這個結果；執行結果不同時，Executor 停止並回報 DA，不得改字面值去配合，也不得改內容檔。

**SKB-AC2 需要 clarification（CL-KB-6），不改變條件：**

1. 「以它們」：vocabulary-v1 是 `PlanContext.vocabulary`（UNDERSTAND 的輸入與 AS-4 的遮罩來源），kb-v1 是 `PlanContext.knowledge`。兩者都以 KB-1 的函式從 committed 檔的位元組讀入，不經複製或改寫。
2. 「合成的路線」：`test_integration_pln.store_route` 的合成路線快照（Snapshot Mode，合成的道路名稱），resolver 核對路線請求的代號是 UNDERSTAND 回覆的 vocabulary-v1 代號。路線的幾何不是所寫地點之間的實際道路；SKB-AC2 不要求它是。
3. 「至少一個情境」：`start_plan` 直接得到 `PlanOutcome`，`result_kind` 是 `plan`，不經澄清問題。
4. 「`citations` 非空並通過 Schema」：`plan.validate_plan_response(result) == []`；`planner_text_status` 是 `attached`；`citations` 非空，每一筆等於 kb-v1 中同代號條目的 `{doc_id, title, locator}`，而且是 EXPLAIN 收到的 `kb_excerpts` 之一（AB-9 的證據要求：可追溯到被檢索的條目、它的出處，以及 Planner 輸出中引用的位置）。

## 5. 高風險類別

- **H-3 涉及**（判定 3.3 第 3 項）：KB-3 的測試是 SKB-AC2 這項驗收陳述的證據。新檔的 docstring 與 worklog 必須寫明腳本化回覆的結果不是語言模型的行為、不是 AB-9 的實際執行或 E2 的結果，AB-9 不因此記為 PASS；知識庫條目是公開出處的摘要，不是本專題驗證過的事實（DD-KB-9）。
- **H-2 不涉及**（判定 3.2「不涉及」）：只用合成資料與兩個已 commit 的公開內容檔，不碰該節列出的程式路徑。AC 仍核對送出的文字通過 LM-6、不含出處網址，以及不開啟這兩個檔與 `tmp_path` 以外的資料檔。
- **H-4 不涉及**（判定 3.4「不涉及」：只新增測試而不改產品程式）。
- **H-1 不涉及**：不呼叫 API、不讀 `.env` 或環境變數、不建立 client 或 `SpendAuthorization`。

依 Bindings 第 5 節，Formal Ticket 的 R1 本來就必要；上述標示只決定 R1 必須看到的內容。

## 6. Issue 內文

KB-3 的 Issue 由 Orchestrator 依 OC-1 §4.1、D-3 建立。內文必須含：

1. 引用行：Spec 是 SPEC-KB v1，`docs/governance/records/decisions/derivation-spec-kb.md`（建立 Issue 時該檔所在的 commit）；§15～§17 的 CL-KB-1～7 是契約的一部分；所屬 Outcome Contract 是 OC-1；worklog 路徑 `docs/governance/records/worklog/issue-<n>.md`。
2. `derivation-spec-kb.md` §6.0 全文。
3. §17 的 CL-KB-5、CL-KB-6、CL-KB-7 全文。

送出前掃描內文：不含座標、私有路徑或使用者名稱的絕對路徑。

## 7. 對排程與後續工作的影響

- **順序**：KB-3 → R1 → SPEC-KB 的 SIA（SKB-AC1～AC5）→ DA phase acceptance。
- **依賴**：KB-2、W-KB-CONTENT、W-KB-VOCAB 都已結案，KB-3 可以立即開始。KB-3 只新增一個測試檔，可以與不修改該檔的其他 work item 並行（Bindings 第 6 節，並行度 2）。
- **規模**：一個測試檔，預期一個 execution unit 內完成。
- **SKB-AC1** 改為 KB-1～KB-3 依 orch-default §7 結案；L1、L2 有 worklog，L2 有 acceptor 審核的紀錄（D-50）。
- **SIA 的 dispatch pack** 寫明：SKB-AC2 的證據是 KB-3 結案 subject 中的 `tests/test_kb_integration.py`；SIA 核對它的整合涵蓋與 CL-KB-6 的讀法，不另寫測試。
- AB-9 的實際執行仍屬 W-LIVE-2；本決定不使 AB-9 記為 PASS。

## 8. 是否改變 accepted 語義；boundary；acceptor；escalation

- **不改變 accepted 語義。** CL-KB-5 為 §9 已寫的 Spec 層級條件指定承擔的 Ticket；CL-KB-6 只把 SKB-AC2 的用詞寫成可以核對的形式，沒有放寬或新增條件；CL-KB-7 是 §6.0 的合成資料規則對一張以實際內容檔為驗收對象的 Ticket 的必然讀法（SKB-AC2 本身要求使用 L1、L2 的檔）。沒有新增 Must，沒有改變 AB 的分配。這是 derived contract 的補充（治理 §5.3 第 2 類），SPEC-KB 的版本不變。
- **Boundary**：在 OC-1 boundary 內；不碰產品程式、兩個內容檔、FM-6、E1 與 E2 的凍結檔或私有資料；不連網、不花費。
- **Acceptor**：沒有需要 acceptor 的問題。不涉及 RB-1～RB-7，不改變 accepted 語義，L2 的 acceptor 審核已在 D-50 完成。
- **Escalation：沒有。**
  - E-DA/D1 不成立：四個選項由 Bindings 第 4 節、治理 §2.3 與 KB-2 已結案的範圍明文裁決；預期的檢索結果由檔案內容與 DD-KB-3、CL-KB-1 確定地推得。
  - E-DA/D2 不成立：這是 SIA 之前的派工者提問，不是 FA ruling 或 Reviewer finding；缺口是本 DA 在 derivation 中自己造成的，在此補上。

沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有執行測試；沒有修改程式、測試或內容檔；沒有 stage 或 commit（由派工者核對後提交）。

Decision: SKB-AC2 沒有被既有測試涵蓋，SIA 之前需要新測試。缺口由 CL-KB-5 補上：新增 Formal Ticket KB-3，只新增 `tests/test_kb_integration.py`，以 committed 的 `kb-v1.json`、`vocabulary-v1.json`（KB-1 讀入）、合成路線與腳本化 transport 走一個 `start_plan` → `plan` 的情境，檢索結果以字面斷言為 `KB-CWA-POP`、`KB-CWA-ALTITUDE`、`KB-CWA-SUNTIME`，`citations` 非空、可追溯並通過 Schema，以三個突變證明測試有效。KB-3 依 orch-default §7 結案，含自己的 R1；SIA 不取代它。CL-KB-6 寫明 SKB-AC2 的讀法並把 SKB-AC1 改為 KB-1～KB-3；CL-KB-7 寫明 §6.0 對 KB-3 的讀法。高風險類別 H-3。不改變 accepted 語義；沒有 acceptor 問題；沒有 escalation。
