# Derivation record — OC-1 剩餘的 work items、執行順序與第一項（SPEC-KB）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `derivation-oc1-remaining`（v1，2026-12-03） |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 323；HEAD `4f27ef3`，branch `oc1-run7-e2`），依 acceptor 的 D-37（`decision-20261127-acceptor-authorizations.md` §10 最後一列：「Continue the items」）。派工途中 Orchestrator 追加：acceptor 2026-12-03 口頭告知「系統必須在 2026-12-16 之前完成 Final Handover」 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；AB-1～AB-13 |
| 依據 | OC-1 §2、§3.1、§3.2、§4.2、§5；`DESIGN.md` §2.1、§2.3、§5、§7、§8（Algorithm 1）、§9.1、§9.3、§9.7；Bindings 第 2.4～2.6、4、5、6 節；各 phase acceptance 的「仍未完成／tracked items」（SPEC-PLN、SPEC-APP、SPEC-SRC、SPEC-WX、SPEC-E2、SPEC-DOC v1、SPEC-DOC v2）；`derivation-spec-app.md` §5；`derivation-spec-pln.md` §5；`decision-20261127-issue45-qda.md`（W-TGPX-TURN）；`decision-20261128-ti-src-horizon-ui-owner.md`；`decision-20261128-doc-lic2-qda.md`（TI-CWA-LIMIT）；first-run derivation §6（G-ING、G-RREQ、G-KB） |
| **結論** | 剩餘工作整理為 **4 份 Formal Spec（約 12～13 張 Ticket）＋4 個 Lightweight 項目**（第 2 節）。順序（第 3 節）：**SPEC-KB ∥ SPEC-ING → SPEC-CONF → W-LIVE-2 → SPEC-DOC v3（最後一份 SIA 作全 boundary 的涵蓋核對）→ OC-1 的 AB 判定**；W-PLN-ACQ 排在最後、只在有空檔時做。**第一項 SPEC-KB 已在本 record 的子檔 `derivation-spec-kb.md` derive**（KB-1、KB-2，implementation-ready）。在 OC-1 boundary 內；不新增 Must、不恢復 Scope Reduction；不改變 accepted 語義，**但有三個需要 acceptor 的時程與範圍問題**（第 5 節 Q-REM-1～3，其中 Q-REM-1 依前例可由 D-19 採用建議選項）與兩個屬 SPEC-KB 的問題。沒有 escalation |

## 1. 12/16 的期限與它在契約上的位置

1. OC-1 §5 寫「先以 2026-12-20 作為完成期限」，老師公布的期限若早於 12/20「依第 4.2 節處理」。Orchestrator 轉達 acceptor 2026-12-03 口頭告知 **2026-12-16 之前完成 Final Handover**。本 DA 以 12/16 為排程的終點。
2. **這句話目前只有 Orchestrator 的轉達**，不在任何 acceptor 紀錄中。依 Bindings 第 3.5 節，主 session 應把它轉錄進 `decision-20261127-acceptor-authorizations.md`（新列，標明是 acceptor 的口頭告知與日期），本 record 的排程以那一列為依據。12/16 比 12/20 早，是 acceptor 自己的時程決定；它本身不改變 AB，所以不需要另外的 contract change，但 `DESIGN.md` §9.3 的 M4／M5 期間與「12/5 之後不加功能」受影響（Q-REM-1）。
3. 期限縮短不放寬任何 AB 的 PASS 條件。做不完的項目依 OC-1 §3.2 記為未完成、BLOCKED 或依 acceptor 的決定以揭露處理（第 4 節），不得寫成 PASS。

## 2. 剩餘 work items 的完整清單

欄位：「結案的 AB」是該項完成後可以結案或推進判定的 AB；「acceptor 事項」列出 RB-3（憑證）、RB-4（支出）、RB-7（私有資料）與其他只有 acceptor 能回答的事項。

### 2.1 Formal（Spec＋Tickets）

| # | Work item（Spec） | 內容 | 結案的 AB | Lane 與依據 | 規模 | 依賴 | acceptor 事項 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | **SPEC-KB**（G-KB＋W-PLN-KB） | `src/moto_copilot/kb/`：知識庫的格式、讀取、關鍵字檢索與出處；產品詞彙表檔的格式與讀取（`PlaceVocabulary`）；Algorithm 1 第 23 行的 EXPLAIN 接上檢索結果與 `citations` | AB-9（程式與整合；實際執行在 W-LIVE-2）、AB-2（詞彙表）、AB-10（NFR1 的出處）、AB-13（本 Spec） | Formal：新的設計基線（知識庫格式、EXPLAIN 的輸出、`PlanContext` 的附加欄位），兩張 Ticket 有依賴（Bindings 第 4 節；治理 §3.6-B、C） | **2 張**（KB-1、KB-2）＋L1、L2 | 無 | 詞彙表清單的審核（D-5；Q-KB-1，D-19 不適用）；車款規格（Q-KB-3）；內容的網路取得（Q-KB-2，D-19 適用）。不需要 RB-3／RB-4／RB-7 |
| F2 | **SPEC-ING**（G-ING） | 歷史 GPX 多檔上傳、合併、以內容去重複、行程清單接續編號、重建 `user-` 配速表、涵蓋度摘要；Profile 區以上傳元件取代 PF-4（TI-APP-ING-1；CL-APP-20 的 ER-1 範圍） | **AB-3**（證據只需合成 GPX 的測試，OC-1 AB-3）、AB-8（Profile 部分）、AB-13 | Formal：多張 Ticket、新的資料基線（行程清單的去重鍵與上傳資料的保存契約） | **3 張**（暫定 ING-1 合併與去重、ING-2 Profile 重建與涵蓋度、ING-3 介面上傳） | 無（與 F1 檔案不重疊，可並行） | derive 時要定：保留行程與被排除行程的內容雜湊從哪裡來（first-run A-4；若需讀那些檔，RB-7，acceptor）。**程式不觸及 FM-6**：新程式放在 `ingest/`、`pace/` 以外（TI-FRZ-1 不觸發）。合成測試不需要任何 acceptor 授權 |
| F3 | **SPEC-CONF**（W-APP-CONF＋W-APP-WX＋W-PLN-RREQ＋產品的 Planner 提供者＋W-TGPX-TURN） | 正式入口的設定與元件提供者（Profile 檔、詞彙表、配速表、快照目錄、鄉鎮檔、目標 GPX 依路徑讀取；TI-APP-CONF-1、CL-APP-13、CL-APP-18、CL-APP-20）；`resolve_route`（詞彙表 → 錨點 → Snapshot Mode 的快照；TI-RTE-THROTTLE、TI-LIC-UA 在任何新的路線請求之前）；介面的逐段天氣與規則 3 的接線、TI-SRC-HORIZON 的固定文字、TI-OSM-ATTR（TI-WX-APP）；產品的 `LlmPlanner(AnthropicTransport(SpendAuthorization))` 與金鑰的提供方式；B2 的折返位置 CLI（W-TGPX-TURN） | **AB-1**（接線）、**AB-5**（產品端）、**AB-8**（天氣部分）、AB-2、AB-13 | Formal：多張 Ticket、`app/` 的設計基線改版。W-APP-WX 併入本 Spec：它與 W-APP-CONF 改的是同一批 `app/mtc_app/` 檔，分開會使兩份 Spec 的 SIA 重疊 | **4～5 張**（CONF-1 設定與提供者、CONF-2 路線解析、CONF-3 天氣顯示與規則 3、CONF-4 產品的 Planner、CONF-5 折返 CLI） | F1（詞彙表格式）、F2（配速表的提供） | 新的固定文字若需 acceptor 確認，依 D-19 附建議選項。真實檔案的核對屬 W-LIVE-2 |
| F4 | **SPEC-DOC v3**（W-DOC-FINAL 的最後部分） | `README.md`、`DESIGN.md` 依 F1～F3、W-LIVE-2 的實際狀態同步；How to Run 實際跑過；Results 只寫真實執行所得；TI-DOC-CODE-1 的殘項（若獲准修改的 Ticket 沒有順便處理） | **AB-12**（重新判定）、**AB-13**（本 Spec 的 SIA 是 OC-1 最後一份，依治理 §4.7 作全部 derived Specs 的分配涵蓋核對） | Formal：SPEC-DOC 的產物變更須經 derive 與 audit（SPEC-DOC v1 phase acceptance 第 6 節） | **2 張** | F1～F3、W-LIVE-2 | 無（push、發布屬 RB-1、RB-2） |
| F5 | **SPEC-ACQ**（W-PLN-ACQ） | Algorithm 1 第 08 行 PLANNER_ACQUIRE（LLM 規劃工具呼叫）；產品中預報與暮光終的即時取得（先取得 TI-CWA-LIMIT）；第一次規劃的加油（TI-PLN-BR5-1） | **沒有任何一項 AB 以它為完成條件**（第 4 節 R-1）；屬 `DESIGN.md` §9.1「Planner（LLM 與工具呼叫迴圈）」這一 Must 模組的設計 | Formal | 2～3 張 | F3 | 真實執行的支出（RB-4）；未完成時以揭露處理需要 acceptor（Q-REM-3） |

### 2.2 Lightweight

| # | Work item | 內容 | 結案的 AB | 依賴 | acceptor 事項 |
| --- | --- | --- | --- | --- | --- |
| L1 | **W-KB-CONTENT** | 依 `derivation-spec-kb.md` 的格式，草擬知識庫 v1 的條目（`DESIGN.md` §7 的最小集合），每條附公開出處；以 KB-1 的讀取函式核對；檔案進 git | AB-9 | KB-1 結案；Q-KB-2 | 網路：Q-KB-2（D-19 適用）；車款規格：Q-KB-3 |
| L2 | **W-KB-VOCAB** | 產品詞彙表 v1：D-23 已接受的 E2 公開地標與公路，加上 DA 草擬的 2～5 條公開公路，達到 FR1「先 5–8 條」；acceptor 逐項審核後才使用（D-5）；以 KB-1 的讀取函式核對；檔案進 git（不含座標，見 DD-KB-4） | AB-2、AB-1 | KB-1 結案；Q-KB-1 | **Q-KB-1（acceptor 審核，D-19 不適用）** |
| L3 | **W-LIVE-2** | (a) **AB-9 的實際執行**：至少一個合成的示範情境，以真實 API 執行 Planner 的三個步驟並接上知識庫，紀錄可追溯到被檢索的條目與出處、以及 EXPLAIN 輸出中引用它的位置（`cited_doc_ids` 與 `explanation.citations`）。(b) **AB-1、AB-5 的實際執行**：在 Streamlit 正式入口以一條來回行程完成 ①～⑧（路線：D-23 的公開路線與既有的路線快照，Snapshot Mode 並標示 snapshot；預報：當天以真實授權碼取得、存成快照；配速：由 F2 的程式從騎士的非保留行程重建）；畫面擷取或 log 不含私有資訊 | AB-1、AB-5、AB-9 | F1～F3 的 phase acceptance；L1、L2 | **RB-4**（Q-REM-4）；**RB-3**（金鑰的提供方式比照 D-35；氣象署請求的範圍）；**RB-7**（讀取的明確路徑、結果是否進 git，F2 derive 之後提出）；Rider Profile 的值（D-24 的一般值或騎士本人的值，acceptor 才能提供） |
| L4 | **W-OC1-JUDGE**（DA，不是實作） | F4 的 SIA closure 之後，DA 依全部 phase acceptance 與 W-LIVE-2 的紀錄判定 AB-1～AB-13（含既有證據已齊的 AB-11，與合成範圍已完成的 AB-2、4、6、7、10），寫成 OC-1 的判定紀錄交 acceptor | 全部 | F4 | 合併、發布屬 RB-1、RB-2 |

### 2.3 不是 OC-1 完成條件、以揭露或維持現狀處理的 tracked items

| ID | 處理 | 契約依據 |
| --- | --- | --- |
| TI-SRC-MULTICOUNTY | 揭露（已在 `DESIGN.md` §12）；W-LIVE-2 選單一縣市內的路線 | AB-5 只要求依抵達時間查預報；跨縣市時規則 3 是 UNKNOWN，符合 NFR4（不補值）；D-31 已揭露 |
| Q-PLN-FUEL-1（行程描述中指定加油；UN-7 fail closed）、TI-PLN-BR5-1（第一次規劃的加油） | 維持 UN-7 與現狀，揭露 | AB-6 的完成條件是「檢查點自動產生、依出發油量逐段檢查、封路情境標示來源」，已由 SPEC-RTE、VAL、PLN 的檢查點、規則 2 與重新規劃的 `add_refuel` 涵蓋；取消 UN-7 本來就要 acceptor 指示（`derivation-spec-pln.md` A-6） |
| TI-DOC-SPEC-1（SPEC-001 等的文字同步） | 不做，揭露 | OC-1 §8：不宣告 SPEC-001 Freeze；沒有任何 AB 以 SPEC-001 的文字為條件 |
| TI-WX-GIT、TI-LIC-PUBLIC | 鄉鎮檔、路線快照維持在 repo 外；README 寫明如何重新產生 | acceptor 事項，不是 AB 的條件；AB-12 的 How to Run 以文件說明處理 |
| TI-E2-TIME-SECONDS、TI-S2-SIM-NOTE、TI-WX-LAYER、TI-WX-PERF | 不做，維持紀錄 | E2 已正式執行；AB-11 不以它們為條件 |
| Q-ACC-DOC-1、NV-DOC-EXT、#44 C-1 | 維持 acceptor 事項，不擋任何工作 | SPEC-DOC v1 phase acceptance 第 6 節 |
| 最小知識庫的深度是否足夠（老師） | 維持「由 acceptor 向老師確認」 | OC-1 §5；不擋開始 |

## 3. 執行順序（目標：12/16 之前使 AB-1、3、5、8、9、13 都能判定）

### 3.1 理由

1. **最長的依賴鏈決定順序**：詞彙表（F1 + L2 的 acceptor 審核）→ 路線解析與正式入口（F3）→ 實際執行（L3）→ 文件與最後的 SIA（F4）。F1 在鏈的最前端，而且 L2 需要 acceptor 的審核時間，所以**最先開始**。
2. **F2 與 F1 不共用檔案、互不依賴**，並行度 2（Bindings 第 6 節）下同時進行。F2 單獨就能使 **AB-3 判定**（AB-3 的證據只要求合成 GPX 的測試）。
3. **F3 一份 Spec 收齊正式入口的全部缺口**（W-APP-CONF、W-APP-WX、W-PLN-RREQ、產品的 Planner、W-TGPX-TURN），因為它們都修改 `app/mtc_app/backend.py` 與結果區；分成多份 Spec 會增加 SIA 的次數而且檔案重疊。F3 完成後 **AB-8** 可以判定（AB-8 的證據是 UI Delta Review 紀錄與 derived Spec 的 AC，不要求實際執行）。
4. **一次 W-LIVE-2 同時提供 AB-1、AB-5、AB-9 的實際執行證據**，使支出與私有資料的授權只問一次。
5. **F4 是最後一份 Spec**：它的 SIA 依治理 §4.7 作全部 derived Specs 的分配涵蓋核對，之後 L4 判定 **AB-13** 與其他 AB。
6. **F5（W-PLN-ACQ）放在最後**：沒有任何 AB 以它為完成條件（第 4 節 R-1），而且它要改 Planner 的 LLM 流程並增加真實呼叫的支出；只在 F1～F3 都已結案而 12/11 之前還有空檔時才 derive。

### 3.2 時程（並行度 2；每一步都假設 R1 一次通過）

| 日期 | Slot A | Slot B | 備註 |
| --- | --- | --- | --- |
| 12/3 | 本 record；SPEC-KB derived | — | 主 session 轉錄 12/16 與 D-19 的採用；向 acceptor 提出 Q-REM-2～4、Q-KB-1、Q-KB-3 |
| 12/4 | KB-1 | SPEC-ING 的 derivation → ING-1 | L2 草擬（KB-1 的格式已固定即可開始） |
| 12/5 | KB-1（R1）→ KB-2 | ING-1（R1）→ ING-2 | L1（網路取得，Q-KB-2）；L2 交 acceptor 審核 |
| 12/6 | KB-2（R1） | ING-2（R1）→ ING-3 | SPEC-CONF 的 derivation（需要 KB-1 的詞彙表格式與 ING-2 的提供介面） |
| 12/7 | SPEC-KB 的 SIA → phase acceptance | ING-3（R1） | CONF-1 開始 |
| 12/8 | CONF-1 → CONF-2 | SPEC-ING 的 SIA → phase acceptance | **AB-3 可以判定**（SPEC-ING phase acceptance） |
| 12/9 | CONF-2（R1）→ CONF-4 | CONF-3 | |
| 12/10 | CONF-4（R1） | CONF-3（R1）→ CONF-5 | |
| 12/11 | SPEC-CONF 的 SIA → phase acceptance | CONF-5（R1） | **AB-8 可以判定**；W-LIVE-2 的 derivation（明確路徑、支出） |
| 12/12 | W-LIVE-2 (a)、(b) 的執行與 audit | SPEC-DOC v3 的 derivation | **功能截止**（Q-REM-1 (A)）；**AB-1、AB-5、AB-9 的實際執行證據** |
| 12/13 | DOC v3 第 1 張 | DOC v3 第 2 張 | |
| 12/14 | SPEC-DOC v3 的 SIA（全 boundary 的涵蓋核對） | release gate 的檢查（pytest、`git ls-files`） | |
| 12/15 | DOC v3 phase acceptance；L4 的 OC-1 判定 | — | **AB-12、AB-13 與全部 AB 的判定** |
| 12/16 | Final Handover（acceptor：push、合併、繳交，RB-1、RB-2） | — | 沒有緩衝；任何 correction cycle 都使用 12/15 的時間 |

**規模合計**：Formal 11～12 張 Ticket（KB 2、ING 3、CONF 4～5、DOC 2）＋4 次 SIA；Lightweight 3 項加 L4。F5 另 2～3 張，預期不做。

## 4. 時間不足時的處理（依序放掉；必須引用契約依據）

| 順序 | 放掉的項目 | 放掉之後的處理 | 契約依據 | 需要的 authority |
| --- | --- | --- | --- | --- |
| R-1 | F5（W-PLN-ACQ：第 08 行、即時取得、第一次規劃的加油） | 以揭露處理：`DESIGN.md` §8、§9.7 已寫「尚未實作」；W-LIVE-2 的預報以當天取得的快照提供並標示 snapshot | 沒有 AB 以它為完成條件（AB-1 列出的是資料步驟，不要求由 LLM 選擇工具）；AB-12 已以「與實作不同處以說明呈現」判為 PASS（SPEC-DOC v2）。但 `DESIGN.md` §9.1 把「工具呼叫迴圈」列在 Must 模組中，永久不做是放掉 Must 的一部分（OC-1 §4.2） | **acceptor**（Q-REM-3） |
| R-2 | CONF-5（W-TGPX-TURN，B2「折返位置先由 CLI 支援」） | 揭露：目標 GPX 依路徑讀取仍由 CONF-1 提供；沒有指定折返位置時依既有規則取離起點最遠的點 | 沒有 AB 以它為完成條件；改變 B2 屬 acceptor（`decision-20261127-issue45-qda.md` 第 3 節） | **acceptor**（Q-REM-3） |
| R-3 | 產品一般模式中新的路線請求（TI-RTE-THROTTLE、TI-LIC-UA） | 正式入口只用 Snapshot Mode 的既有快照；詞彙表以外或沒有快照的路線回報明確的錯誤 | AB-1 的證據要求明文允許 Snapshot Mode（須標示 snapshot）；FR1 的「由路線引擎產生實際道路路線」由既有快照的來源（W-E2-ROUTE）滿足，但產品中不能為新路線取得快照是功能的縮小 | **acceptor**（Q-REM-3） |
| R-4 | W-LIVE-2 不能執行（支出、金鑰或私有資料沒有授權，或真實執行失敗） | AB-1、AB-9 記為 **BLOCKED** 並寫明缺什麼；AB-5 在最後判定時另依既有證據評估（SPEC-SRC／WX 的 AC、W-SRC-PROBE 的真實回應、E2 的 A3 以產品的 `rule3_provider` 讀真實預報的執行），屆時由 DA 在 L4 寫明讀法，不預先宣告 | OC-1 §3.2：「因憑證、付費授權或私有資料授權未到位而無法完成的 AB，記為 BLOCKED」 | 不需要（如實判定） |
| R-5 | F1～F4 的任一張 Ticket 到 12/15 仍未結案 | 不放掉、不揭露成完成：L4 把受影響的 AB 記為未完成（FAIL），AB-13 不是 PASS | OC-1 §3.2 的 FAIL 語義；§3.2 末項只允許放掉 Should 與 §9.3 列出的項目 | 不需要（如實判定）；是否延後 Final Handover 屬 acceptor |

**不放掉**：F1（AB-9、詞彙表）、F2（AB-3）、F3 的 CONF-1～4（AB-1、AB-8）、F4（AB-12、AB-13）。它們是 AB 的直接條件，沒有契約依據可以改為揭露；`DESIGN.md` §9.3 的捨棄順序第 2～4 項（詞彙表改為下拉選取、LLM 說明只用模板、重新規劃減為 1 次）都不能使這些 AB 成立，而且第 2 項本身需要 acceptor 先裁決。

## 5. 給 acceptor 的問題

D-19 的適用依 `decision-20261127-acceptor-authorizations.md` §9 第 2、3 項與既有前例。

**Q-REM-1（時程與 12/5 之後的功能；D-19 適用，前例：`derivation-spec-wx.md` §11 的 Q-WX-1 是同類的時程 contract change，由 Orchestrator 依 D-19 採用）**

> `DESIGN.md` §9.3 的「12/5 之後不加功能」（OC-1 §2.3 引用）與 D-37「在 Final Handover 之前做完 OC-1 的未完成項目」、以及 12/16 的期限一起看，剩餘的 Must 只能在 12/5 之後實作。要怎麼處理？
> - (A) 12/5 之後可以為 OC-1 剩餘的 Must 加功能，**新的功能截止是 12/12**，12/13～12/15 只做文件、修錯與判定，12/16 交付；E1 的凍結檔（FM-6、`experiments/freeze/`、E1 的分析計畫）與 E2 的凍結檔（兩個 `prompts.py`、`budget.py`、`planner/llm/transport.py`、`experiments/e2/` 的程式與凍結清單）一律不修改，E2 的重現以凍結 commit 為準 (Recommended)
> - (B) 維持 12/5：12/5 之後不加功能，第 2 節的 F1～F3 只做到 12/4 為止，其餘以揭露處理，AB-1、3、8、9 記為未完成
> - (C) 其他做法（請說明）

**Q-REM-2（12/16 的確認與轉錄；不是選項題，只需主 session 轉錄）**：第 1 節第 2 項。主 session 把 acceptor 的口頭告知轉錄成紀錄之前，本 record 的時程是提案。

**Q-REM-3（時間不足時以揭露處理的範圍；D-19 不適用：R-1～R-3 都是放掉 Must 的一部分或改變 B2，OC-1 §4.2 明列須 acceptor 重新接受）**

> 若 12/11 結束時還沒做完，下列項目可以放掉並在文件中揭露嗎？(R-1) W-PLN-ACQ（Planner 規劃工具呼叫、產品中的即時取得、第一次規劃的加油）；(R-2) W-TGPX-TURN（目標 GPX 的折返位置 CLI）；(R-3) 產品中為新路線發出的路線請求（只用既有快照）。
> - (A) 同意三項都可以依序放掉並揭露；放掉的項目不寫成完成，§9.7 與 §12 寫明 (Recommended)
> - (B) 只同意 R-1、R-2；R-3 必須做（產品要能為新路線取得快照，須先完成節流與識別資訊）
> - (C) 都不同意：做不完時 Final Handover 延後

**Q-REM-4（W-LIVE-2 的支出；RB-4，D-19 不適用）**

> W-LIVE-2 以真實 API 執行：(a) AB-9 的合成示範情境（最多 3 個情境）、(b) AB-1 的 Streamlit 一條來回行程（最多 3 次規劃）。依 W-PLN-LIVE-1 的實測（17 個案例、三個步驟，估計 US$0.205356），每次規劃約 US$0.02 以下。要授權多少子額度？
> - (A) 子額度 US$3.00（D-1 的 US$30 之內；目前分配合計 US$21.00、估計已用 US$2.780174），每次執行的程式上限 US$2.40，跨次累計記於 run record；金鑰依 D-35 的方式提供 (Recommended)
> - (B) 子額度 US$1.00，程式上限 US$0.80
> - (C) 不授權：AB-1、AB-9 記為 BLOCKED

**之後才提出的 acceptor 事項（現在不問，列出以便預留時間）**：W-LIVE-2 讀取騎士非保留行程的明確路徑與結果是否進 git（RB-7，D-4 的範圍；F2 derive 之後由 DA 列出）；W-LIVE-2 的 Rider Profile 值（D-24 的一般值或騎士本人的值）；SPEC-ING 中保留行程與被排除行程的內容雜湊（若需要讀那些檔，RB-7）；W-LIVE-2 中氣象署請求的範圍（D-3 的形式）。

SPEC-KB 的三個問題（Q-KB-1～3）在 `derivation-spec-kb.md` 第 11 節。

## 6. 是否改變 accepted 語義；boundary；escalation

- **Boundary：在 OC-1 boundary 內。** 第 2 節的每一項都是 OC-1 §2.1 第 1 項的 Must 模組（`kb`、`ingest`、`app/`、`planner`）或 §2.1 第 6 項的文件；沒有 Should、沒有恢復 Scope Reduction（單一 Planner、不用 Google Maps、`ETA_safe` 不是 P90、21 趟資料）。
- **是否改變 accepted 語義：本 record 本身不改變。** Q-REM-1 (A) 若被採用是 §9.3 時程的 contract change（由該答覆承載）；Q-REM-3 (A) 若被採用是放掉 Must 的一部分（由 acceptor 的答覆承載）。第 2.3 節的揭露項目都依它們各自的契約依據，不改變 AB。
- **Escalation：沒有。** E-DA/D1 不成立：各排序選擇的後果都可以由 AB 的文字與依賴裁決；後果實質不同、證據無法裁決的只有「放掉哪些 Must」，那不是設計問題而是 acceptor 的範圍決定（Q-REM-3）。E-DA/D2 不成立：本 DA 先前對這些項目的歸屬（例如 W-APP-WX 屬 TI-WX-APP）沒有被 FA ruling 或 Reviewer finding 推翻；本 record 把 W-APP-WX 併入 SPEC-CONF 是 owner 不變的分組。

## 7. 受影響的 work items 與 evidence

- **新的 Spec**：SPEC-KB v1（`derivation-spec-kb.md`）；之後依第 3 節 derive SPEC-ING、SPEC-CONF、SPEC-DOC v3、（若有空檔）SPEC-ACQ。
- **承接的 tracked items**：SPEC-KB ← R-34-KB-1、NC-34-2、TI-E2-T8 的產品部分；SPEC-ING ← TI-APP-ING-1、CL-APP-20、first-run G-ING (1)～(3)；SPEC-CONF ← TI-APP-CONF-1、CL-APP-13、CL-APP-18、CL-APP-20、TI-WX-APP（含 TI-SRC-HORIZON 的介面部分）、TI-OSM-ATTR、TI-RTE-THROTTLE、TI-LIC-UA、W-TGPX-TURN、R-39-CONF-1、R-42-CONF-1、TI-DOC-CODE-1 中 `app/` 的項目；SPEC-DOC v3 ← W-DOC-FINAL、R1-75-01、R1-75-02、R1-76-01、TI-DOC-CODE-1 的殘項；SPEC-ACQ ← TI-CWA-LIMIT、TI-PLN-BR5-1、TI-57-3。
- **Run**：Run 7 的 run scope 是 G-E2；第 2 節的工作是否在 Run 7 內延續或另開 run，由 Orchestrator 依 orch-default 決定並記錄。

## 8. 執行紀錄

讀過：Bindings m9（全文）；OC-1 全文；`decision-20261127-acceptor-authorizations.md` 全文；`decision-20261203-spec-doc-v2-phase-acceptance.md`；`decision-20261127-spec-doc-phase-acceptance.md` 第 4～13 節；`derivation-spec-wx.md` 全文；`derivation-spec-app.md` 第 1～4.3 節與第 5 節；`decision-20261128-ti-src-horizon-ui-owner.md`；first-run derivation 的 G-ING、G-RREQ、G-KB 列；`DESIGN.md` §2.1～2.4、§5、§7、§8、§9.1、§9.3、§9.7；`docs/requirement/requirements_proposal.txt` 第 20～60 行與 ①～⑧ 的段落；SPEC-001 4.10；`src/moto_copilot/planner/profile.py`、`planner/run.py`（`PlanContext`、第 545～565 行）、`planner/assemble.py`（`evidence`、`rule5_gate`）、`planner/llm/prompts.py`（EXPLAIN 部分）、`planner/llm/steps.py`（`explain_payload`）、`planner/types.py`（`ExplainInput`）、`plan/schema.py`（CITATION、EXPLANATION）、`app/mtc_app/results.py`（citations 的顯示）、`experiments/e2/bank/E2-VOCAB-v1.json`。以 Grep 在 `docs/governance/records/`、`src/`、`app/`、`docs/spec/` 中搜尋（都指定路徑）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`，沒有讀 `.env`、GPX、保留行程或憑證；沒有執行 `experiments/` 下的腳本；沒有網路、API 或 LLM 請求，沒有支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、`docs/requirement/`、`docs/ui/`、`prototype/`、Issues 或其他 records；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-kb.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision: OC-1 剩餘工作整理為 SPEC-KB（2 張）、SPEC-ING（3 張）、SPEC-CONF（4～5 張）、SPEC-DOC v3（2 張）與 Lightweight 的 W-KB-CONTENT、W-KB-VOCAB、W-LIVE-2、W-OC1-JUDGE，W-PLN-ACQ 排最後；順序 SPEC-KB ∥ SPEC-ING → SPEC-CONF → W-LIVE-2（12/12）→ SPEC-DOC v3 的 SIA 作全 boundary 核對 → 12/15 判定 AB-1～AB-13 → 12/16 Final Handover；時間不足時依 R-1～R-5 處理（R-1～R-3 需 acceptor，Q-REM-3）；第一項 SPEC-KB 已 derive（`derivation-spec-kb.md`，KB-1、KB-2 implementation-ready）；acceptor 問題 Q-REM-1（D-19 適用，建議 A）、Q-REM-3、Q-REM-4（D-19 不適用）、12/16 須由主 session 轉錄；在 OC-1 boundary 內；本 record 不改變 accepted 語義；沒有 escalation。
