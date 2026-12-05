# Decision record — Issue #45（DOC-3）R1 的 routing signals RS45-01、RS45-02

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-issue45-qda`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 6 節事件 20～25；HEAD `27b5e6c`，branch `oc1-run6-doc`；orch-default §7 P6） |
| Spec | SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 CL-DOC-1～5） |
| 受審 subject | DOC-3（Issue #45）：BASE `bd1976e`，實作 commit `222911e`；worklog `docs/governance/records/worklog/issue-45.md` |
| 依據的 audit | `docs/governance/records/audit/issue-45-c1-r1.md`（Codex，cycle 1 R1，`Verdict: PASS`，blocking 0、non-blocking 0；本 DA 以 `git show HEAD:<path> \| sha256sum` 重算 SHA-256 `b97729840bf26422b1c0d362cff6e6c11eb0ac0415ba801eeabada66e07b609e`，與派工所記相同） |
| **結論** | **RS45-01**：只寫在 §12 **不足以**滿足 R-32-DOC-1、R-32-DOC-2 的「規則 5 的說明」；在 §4.2 規則 5 列的 PASS 條件之後加現況註記，定義原文逐字保留（CL-DOC-6）。**RS45-02**：§12 的註記**不足**；§4.1（第 280 行）與 §5（第 559 行）的「先由 CLI 支援／指定」各加現況註記、原句逐字保留，§9.7 第二表加一列（CL-DOC-6）。B2 的「先由 CLI 支援」是 acceptor 已批准、**尚未實作的待完成工作**（SPEC-R1 已把 CLI 的接線留給之後的整合），需要它自己的 derivation（新 tracked **W-TGPX-TURN**），不是本 Spec 的範圍；不改變 B2，所以**不需要 acceptor**。上述修改全部分配給 **DOC-4（#46，尚未派工）**。**DOC-3 不需要 correction，也不需要 R2**；DOC-1、DOC-2 不需要 rework。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation |

## 1. 問題

DOC-3 的 R1 判 `Verdict: PASS`，沒有任何 finding；§11、§12 的內容與 CL-DOC-4 的兩處修改都經獨立核對。R1 提出兩個 routing signal（治理 §4.2），required authority 是 Design Authority：

1. **RS45-01。** R-32-DOC-1、R-32-DOC-2（`decision-20261121-issue32-qda.md` 第 4.2、10.6 節）要求「`DESIGN.md` §12 **與規則 5 的說明**」寫明規則 5 的限制。DOC-3 只寫在 §12（第 1397～1399 行）。§4.2 規則 5 列（HEAD 第 298 行）的 PASS 條件寫「Planner 說明文字中的每個數字也都出現在工具輸出中」，比程式實際檢查的範圍寬（L4：不加單位的中文數字與以文字寫出的數不檢查）。§4.2 是 DOC-1 的區段、受 DD-DOC-4 保護，CL-DOC-4 只允許兩處修改。§12 是否足夠；若否，§4.2 是否要加現況註記，由哪張票、哪個 subject 做。
2. **RS45-02。** §4.1（第 280 行）寫「折返位置以距起點的公里數輸入，先由 CLI 支援」，§5（第 559 行）寫「折返位置先由 CLI 指定」。程式基線 `9cc4773` 沒有這樣的 CLI：`PlanForm.target_gpx_turnaround_km` 存在，介面 v1 傳入 `None`；追蹤中的 `__main__.py` 只有 `contracts` 與 `ingest`。DOC-3 只在 §12 第 1393 行加了現況註記。是否足夠；若要同步，文字、範圍與負責的票；B2 的「先由 CLI」是待完成的工作，還是需要另行 derive 的實作缺口；會改變 acceptor 已裁決的語義時 route 至 acceptor。

## 2. 裁決

### 2.1 RS45-01：§12 不足；§4.2 規則 5 列加現況註記

1. **R-32-DOC-1 的文字點名兩處。** 原文：「`DESIGN.md` §12 與規則 5 的說明寫明：規則 5 是樣式比對，涵蓋 ASCII 數字、列出的單位與道路寫法；不檢查不加單位的中文數字與以文字寫出的數；不得寫成『說明中的所有數字都已驗證』」。在 `DESIGN.md` 中描述規則 5 的地方就是 §4.2 的規則表（§8 的 Algorithm 1 只以 `TRACEABLE` 指稱它）；§12 是限制表。兩者並列，所以「規則 5 的說明」指 §4.2 的規則 5 列，不是 §12 的另一種說法。本 DA 在 SPEC-DOC §9.1 把 R-32-DOC-1、R-32-DOC-2 整項歸給 DOC-3，但 DD-DOC-1 只給 DOC-3 §11、§12；這是 SPEC-DOC 分配的缺口，不是 DOC-3 的缺陷。
2. **只寫 §12 會留下過寬的讀法。** 第 298 行的 PASS 條件是規則 5 的**定義**（要求），本身沒有錯；但讀者只讀 §4.2 時，會把 PASS 讀成「說明中的每個數字都已核對」。`decision-20261121-issue32-qda.md` 第 10.7 節把「規則 5 的 PASS 不表示說明中的所有數字都已驗證」定為必須寫出的限制；H-3 判定第 4 項（驗證狀態的宣稱）也要求在宣稱出現的位置就把範圍說清楚。
3. **與 DD-DOC-4 相容：定義原文不動，只加註記。** 與 CL-DOC-4 第 (1) 點同一個做法：在 PASS 條件的原句之後、同一個儲存格內，以括號加現況註記，說明程式以樣式比對實作這條定義、不檢查的寫法、PASS 的意義，並指向 §12。規則 5 的 PASS／FAIL 定義、規則 1～4 與表的其他儲存格不改。
4. **由 DOC-4 做。** DOC-3 的 R1 沒有任何 finding；把這處加給 DOC-3 會改變已審的 subject 而需要 R2。DOC-4 尚未派工，本來就要改 `DESIGN.md`（§10）並有自己的 independent audit。依 CL-DOC-4 的先例，分配給尚未派工的 Ticket，不增加 audit。

### 2.2 RS45-02：§4.1、§5 的兩句加現況註記；§9.7 加一列

1. **B2 是 acceptor 已批准的設計，而且尚未實作。** `docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 9.3 節（B2，批准）：「折返位置以『距起點的軌跡公里數』輸入，換算成公尺後使用。**先由 CLI 支援。** 目標 GPX 的介面上傳仍是 Should；介面上選填的折返欄位也是 Should……」。`derivation-spec-r1.md` R1-3 的排除欄寫「CLI 的接線（之後的整合 Ticket；本 Ticket 以函式參數接受 `target_gpx_turnaround_km`）」；SPEC-R1 phase acceptance 第 6 節把「CLI、介面、PlanResult、LLM 的整合」列為保留事項。之後的 SPEC-PLN 只把欄位放進 `PlanForm`，SPEC-APP 依 Should 不放介面欄位（FI-6 的目標 GPX 讀取屬 W-APP-CONF）。所以「先由 CLI 支援」從 SPEC-R1 起就是一項**已知、留給之後整合的待完成工作**；沒有任何 derivation 取消它，也沒有任何 Spec 實作它。
2. **它需要自己的 derivation，不屬 SPEC-DOC。** 要讓騎士實際指定折返位置，需要一個讀取目標 GPX 路徑與折返公里數、組成 `PlanForm` 並交給 `planner.run` 的入口；它依賴正式的元件提供者（Rider Profile、詞彙表、配速表、規則 3 等，W-APP-CONF 的依賴），在那之前和正式入口一樣不能規劃。這是產品程式的設計與實作，記為新的 tracked item **W-TGPX-TURN**（第 3 節），owner DA。G-DOC 只如實寫出它尚未實作。
3. **不改變 B2，所以不需要 acceptor。** 文件保留「先由 CLI 支援／指定」的原句，只加現況註記；B2 的設計（CLI 先行、介面欄位是 Should、介面沒有欄位時只得到 `target_gpx_not_round_trip`）不變。只有在之後的 derivation 想改變 B2（例如不做 CLI、改由介面欄位作為 Must 的輸入方式）時，才是 acceptor 的事項（W-TGPX-TURN 的條件）。
4. **§12 的註記不足。** 第 280、559 行是設計段落中的分階段說法，讀者會把「先由 CLI 支援」讀成目前可用的輸入方式；這是 H-3 判定第 4 項的能力宣稱。§12 第 1393 行已寫對，但不能代替這兩處本身。§9.7 是現況的總表（DD-DOC-5），沒有這一列時它的「未完成」清單不完整。
5. **與 DD-DOC-4 相容。** §4.1、§5 的這兩句是 acceptor 裁決 B2 的轉述；DD-DOC-4 要求 acceptor 已確認的內容不改寫。所以原句逐字保留，只在句後加括號註記；§9.7 第二表只新增一列，既有各列不改。
6. **由 DOC-4 做**，理由同第 2.1 節第 4 點。

### 2.3 DOC-3、DOC-1、DOC-2

- **DOC-3：不需要 correction，不需要 R2。** R1 沒有 finding；RS45-01 是 SPEC-DOC 分配的缺口，RS45-02 的修改在 DOC-3 區段以外，DOC-3 依 CL-DOC-4 的最後一句正確地停止並 route。R-32-DOC-1、R-32-DOC-2 的 §12 部分已由 DOC-3 完成；§4.2 部分依 CL-DOC-6 改由 DOC-4 完成。本 record 是 orch-default §7 P6 所需的 determination；DOC-3 的結案由 Orchestrator 依 P1～P8 核對（含 R-45-1）。
- **DOC-1：不需要 rework。** 第 298 行是 DD-DOC-4 保護的規則定義，第 280、559 行是 B2 的轉述；DOC-1 依 DD-DOC-4 不得改寫它們，DOC-1 AC(1) 盤點的是實作狀態陳述，這兩類差異要靠 DOC-2、DOC-3 的對照才浮現。DOC-1 的結案不受影響。
- **DOC-2：不需要 rework。** DOC-2 的對照表與 Flowchart 沒有宣稱折返位置的輸入或規則 5 的範圍超出程式（R1 #44 §5、§6）；CL-DOC-5 的讀法不受影響。

## 3. 新的 tracked item

| ID | 內容 | Owner | Required authority |
| --- | --- | --- | --- |
| **W-TGPX-TURN** | B2 的「折返位置先由 CLI 支援」：一個讀取目標 GPX 的檔案路徑與折返位置（距起點的公里數）、組成 `PlanForm`（`target_gpx_ref`、`target_gpx_turnaround_km`）並交給 `planner.run` 的入口。依賴 W-APP-CONF 的元件提供者（在那之前同樣不能規劃）；承接 TI-APP-CONF-1 中 FI-6 的目標 GPX 讀取條件（內容雜湊作為 `target_gpx_ref`、位元組只在規劃期間保存、路徑與檔名不進結果與紀錄）。以騎士真實檔案的任何核對需要 RB-7 的授權。若 derivation 想改變 B2（不做 CLI、或把介面欄位改為 Must 的輸入方式），屬 acceptor | DA（derivation，與 W-APP-CONF 一起或在它之後） | DA；改變 B2 或真實檔案：**acceptor**（RB-7） |

## 4. SPEC-DOC 的修訂（附加在 `derivation-spec-doc.md` §14）

- **CL-DOC-6**（新）：DOC-4 的範圍增加四處——§4.2 規則 5 列 PASS 條件的現況註記、§4.1 第 280 行與 §5 第 559 行的現況註記、§9.7 第二表新增一列；各自的條件見 R-45-DOC4-1～3。DD-DOC-1 對這四處改為分配給 DOC-4；DD-DOC-4 對它們只允許這些註記與新增列。SPEC-DOC §9.1 中 R-32-DOC-1、R-32-DOC-2 的歸屬改為「§12：DOC-3；§4.2 的規則 5 說明：DOC-4」。

## 5. Requirements

| ID | 對象 | 要求 |
| --- | --- | --- |
| **R-45-1** | DOC-3 Executor（P8 的 worklog 結案；record-only） | `docs/governance/records/worklog/issue-45.md` 以附加的方式寫明 RS45-01、RS45-02 的處置引用本 record（CL-DOC-6、W-TGPX-TURN），以及 R-32-DOC-1、R-32-DOC-2 的 §12 部分由 DOC-3 完成、§4.2 部分改由 DOC-4 處理；不改寫既有內容，不修改 `DESIGN.md`。Orchestrator 不另派 Executor 時，以 run record 的註記代替 |
| **R-45-ORCH-1** | Orchestrator | DOC-4（#46）的派工 pack 附上本 record、R-45-DOC4-\*，以及先前的 R-43-DOC4-\*、R-44-DOC4-1。Issue #46 不需要加註：依 acceptor 對 #45 的同類決定（事件 23「不用加註，繼續」）的做法，以派工 pack 與 SPEC-DOC §14 為契約的載體；acceptor 另有指示時從之 |
| **R-45-DOC4-1** | DOC-4（#46） | §4.2 規則表的規則 5 列：在 PASS 條件「計畫的數值欄位由主程式從工具輸出填入；Planner 說明文字中的每個數字也都出現在工具輸出中」之後、同一個儲存格內，緊接插入括號的現況註記，意思是「現況：程式以樣式比對實作這條定義，涵蓋 ASCII 數字、列出的單位與道路寫法，不檢查不加單位的中文數字與以文字寫出的數；PASS 不表示說明中的所有數字都已驗證；其他界線見 §12『規則 5 只比對樣式』」，並引用 `docs/governance/records/decisions/decision-20261121-issue32-qda.md` 第 4.2 節（R-32-DOC-1）。原句逐字保留；規則 5 列的其他儲存格、規則 1～4 各列不改 |
| **R-45-DOC4-2** | DOC-4（#46） | §4.1 第 280 行「折返位置以距起點的公里數輸入，先由 CLI 支援」與 §5 第 559 行「折返位置先由 CLI 指定」：各在該子句之後緊接插入括號的現況註記，意思是「現況：尚未實作。程式基線 `9cc4773` 沒有規劃用的 CLI；`PlanForm` 有 `target_gpx_turnaround_km` 欄位、`routing` 以函式參數接受它，介面 v1 傳入 `None`；見 §9.7、§12」。原句逐字保留，兩句的其他部分不改 |
| **R-45-DOC4-3** | DOC-4（#46） | §9.7 第二表新增一列：項目「目標 GPX 的折返位置輸入（B2：先由 CLI 支援）」、狀態「尚未實作」、缺什麼「讀取目標 GPX 路徑與折返位置的規劃入口；依賴正式入口的元件提供者（W-APP-CONF）」、由誰解決「設計（之後的 Spec，W-TGPX-TURN）」、影響的需求「FR1」。既有各列不改 |
| **R-45-DOC4-4** | DOC-4（#46） | E-3 的變更表逐字列出這四處的舊文字、新文字與依據；E-5 中這些 hunk 是 CL-DOC-6 允許的例外，以「去掉註記後原行逐位元相同」證明第 280、298、559 行的保留，並證明 §9.7 只新增一列；DOC-4 的 Change Log 列一併寫出 |
| **R-45-DOC4-5** | DOC-4（#46） | README 與 §10 不描述折返位置的輸入為可用（CLI 或介面）；寫到目標 GPX 時，依現況寫正式入口尚未讀取目標 GPX、示範入口只用合成資料。寫到規則 5 時，用語與 R-45-DOC4-1 一致 |
| **R-45-SIA-1** | SPEC-DOC 的 SIA | 核對 CL-DOC-6 的四處（原句並存、註記內容與來源、§9.7 只新增一列）；R-32-DOC-1、R-32-DOC-2 的兩個部分分別在 §12 與 §4.2；W-TGPX-TURN 不記為已涵蓋（SPEC-DOC §8.2） |

## 6. 是否改變 accepted 語義；boundary；escalation

**是否改變 accepted 語義：否。**
- R-45-DOC4-1 只說明規則 5 的實作範圍，規則 5 的定義原文逐字保留；它使 §4.2 與 `decision-20261121-issue32-qda.md` 已寫定的限制一致。R-45-DOC4-2、R-45-DOC4-3 只寫出 B2 尚未實作，B2 的原句與設計不變。三者都屬治理 §5.3 第 2 類；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有新增 Must 或 Should，沒有修改規則定義、FR／NFR、Scope Matrix、Algorithm 1 或架構圖。
- CL-DOC-6 改變的是 SPEC-DOC 的區段分配與 DOC-4 的範圍，是 derived contract 的修訂；DD-DOC-4 的例外只限四處。沒有豁免任何 audit，沒有 defer 任何 blocking finding，沒有改變高風險類別（DOC-4 仍是 H-3、H-2、H-1；新增範圍屬 H-3 判定第 4 項）。
- W-TGPX-TURN 只記錄既有的待完成工作，不授權任何程式修改。

**Boundary：在 OC-1 boundary 內。**

**Acceptor：不需要。** B2 不變；需要 acceptor 的只有之後的 derivation 若要改變 B2（W-TGPX-TURN 的條件）。

**Escalation：沒有。**
- E-DA/D1 不成立。兩個 signal 都能以現有證據裁決：RS45-01 由 R-32-DOC-1 點名的兩處、issue32-qda 第 10.7 節的必寫限制與 CL-DOC-4 的先例裁決；RS45-02 由 B2 的原文、SPEC-R1 R1-3 的排除欄與 phase acceptance 的保留事項、程式基線的入口清單裁決。分配給 DOC-4 由 DOC-3 已有 R1 PASS、DOC-4 尚未派工的事實裁決。
- E-DA/D2 不成立。SPEC-DOC §9.1 對 R-32-DOC-1、R-32-DOC-2 的歸屬由本 DA 自己以 CL-DOC-6 修訂；它沒有被 FA ruling 推翻，R1 以 routing signal 提出、沒有作 finding。

## 7. 受影響的 work items 與 evidence

- **DOC-3（#45）**：實作 `222911e` 不變；R-45-1 之後由 Orchestrator 依 P1～P8 判定結案。
- **DOC-1（#43）、DOC-2（#44）**：已結案，不受影響。
- **DOC-4（#46）**：範圍與 AC 增加 R-45-DOC4-1～5（CL-DOC-6），另有既有的 R-43-DOC4-1～3、R-44-DOC4-1；依賴不變（DOC-1、DOC-2、DOC-3）。
- **SPEC-DOC 的 SIA**：R-45-SIA-1。
- **`derivation-spec-doc.md`**：§14 增列 CL-DOC-6，以附加的方式寫入，上文不改。
- **W-TGPX-TURN**：新 tracked，owner DA；與 W-APP-CONF、TI-APP-CONF-1 相關。

## 8. 執行紀錄

讀過：`docs/governance/records/audit/issue-45-c1-r1.md` 的檔首、第 3、5、8、9 節；run record 第 6 節事件 20～25；`DESIGN.md` 第 280、298、559、1393、1397～1399 行（HEAD）與 §9.7 中目標 GPX、折返、CLI 的出現處；`docs/cr/CR-01-appendix/lead_dispositions_resolution.md` 第 360、465～485 行（B1、B2、B3）；`decision-20261121-issue32-qda.md` 第 76～82、345～357 行；`derivation-spec-r1.md`、`decision-20261118-spec-r1-phase-acceptance.md`、`derivation-spec-pln.md`、`derivation-spec-app.md` 中 CLI 的出現處；本 DA 先前的 `decision-20261126-issue44-qda.md`。

執行：`git log --oneline -6`（HEAD `27b5e6c`）；`git show HEAD:docs/governance/records/audit/issue-45-c1-r1.md | sha256sum`（`b9772984…609e`）；限定在 `DESIGN.md`、`docs/` 的搜尋。沒有執行 pytest（本 record 沒有修改程式或文件）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat`、`stat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求；沒有修改程式、測試、FM-6、`DESIGN.md`、`README.md`、Issues、run record 或其他 records（`derivation-spec-doc.md` 只在檔尾附加）；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-doc.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS45-01, RS45-02): §12 不足；§4.2 規則 5 列的 PASS 條件之後加現況註記（樣式比對、L4 的範圍、PASS 不表示所有數字已驗證），§4.1、§5 的「先由 CLI 支援／指定」各加現況註記（尚未實作），§9.7 第二表加一列，原句都逐字保留，全部由 DOC-4 處理（CL-DOC-6）；B2 是已批准、尚未實作的待完成工作，記為 W-TGPX-TURN（DA derivation），不改變 B2、不需要 acceptor；DOC-3 不需要 correction 與 R2，DOC-1、DOC-2 不需要 rework；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。
