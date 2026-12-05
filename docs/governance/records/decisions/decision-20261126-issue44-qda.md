# Decision record — Issue #44（DOC-2）R1 的 routing signals RS44-01、RS44-02，與 C-4、F44-R1-01 的處置

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-issue44-qda`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 6 節事件 15～17；HEAD `3bcac1a`，branch `oc1-run6-doc`） |
| Spec | SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，含 §14 CL-DOC-1～3） |
| 受審 subject | DOC-2（Issue #44）：BASE `1e2f2ca`，實作 commit `b52525c`；worklog `docs/governance/records/worklog/issue-44.md` |
| 依據的 audit | `docs/governance/records/audit/issue-44-c1-r1.md`（Codex，cycle 1 R1，`Verdict: PASS`，blocking 0；本 DA 以 `git show HEAD:<path> \| sha256sum` 重算 SHA-256 `ed3599658fd8f8d79ffa01a5f69705af92fb7f524a0d3b8dea6bc3f14737c009`，與派工所記相同） |
| **結論** | **RS44-01**：`DESIGN.md` 第 314 行（§4.2 規則 2 第 1 項）的「沒有提供時 Planner 追問」要同步，以**緊接在該子句之後的現況註記**處理，原句逐字保留（CL-DOC-4）。**RS44-02**：第 345 行（§4.3 Plan 列）與已接受的 Algorithm 1 第 05 行不一致，要改寫該儲存格使它符合 Algorithm 1（CL-DOC-4）。兩處都**分配給 DOC-3（#45，尚未派工）**，作為 DOC-3 的增列範圍與 AC。**C-4** 在契約內（CL-DOC-5）。**F44-R1-01** 以 DOC-2 的 P8 worklog 附加更正處理。**DOC-2 不需要 correction，也不需要 R2；已結案的 DOC-1 不需要 rework。** 不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation |

## 1. 問題

DOC-2 的 R1 判 `Verdict: PASS`，沒有 blocking finding；新的對照表與 Flowchart 都依程式與 Algorithm 1 寫對了。R1 提出兩個文件設計與修訂歸屬的 routing signal（治理 §4.2、§2.4），required authority 是 Design Authority：

1. **RS44-01（C-2）。** `DESIGN.md` §4.2「規則 2 的油量檢查」第 1 項（HEAD 第 314 行）寫出發油量「沒有提供時 Planner 追問，不進入規劃，也不以滿油代替」。實作是表單檢查擋下：SPEC-PLN 的 FM-2 定 `start_fuel_missing`，`src/moto_copilot/planner/run.py` 第 585～587 行在 `check_form` 不通過時回傳 `FormBlocked`，不呼叫 Planner。§4.2 屬已結案的 DOC-1，而且是 DD-DOC-4 保留的規則文字。要不要改、由哪張票改、怎麼與 DD-DOC-4 相容。
2. **RS44-02（C-3）。** §4.3 的 Plan 列（HEAD 第 345 行）寫「Planner 決定工具呼叫順序與候選出發時間」；同節第 354 行的現況說明、`src/moto_copilot/planner/evaluate.py` 第 361 行與 SPEC-PLN 的 EV-5 都是確定性的規則。舊的設計列要不要澄清、由哪張票做。

另外處置 C-4（D／K／R／OUT 與 ④／⑥／⑦／⑧ 共用一列，是否符合 AC(2) 的「各一列」）與 Low finding F44-R1-01。

## 2. 裁決

### 2.1 RS44-01：§4.2 規則 2 第 1 項以現況註記同步

**要同步。** 理由：

1. **這是文件內部本來就有的不一致，不只是實作的差異。** `docs/spec/SPEC-001-plan-schema.md` 4.2（ClarificationRequest）末段明文寫：「出發油量缺少時由表單的檢查擋下，不走追問」（2026-11-15 依專題負責人的裁決同步）；追問的 `topic` 只有 `start_point`、`entry_side`、`trip_type`、`break_duration`、`other`，沒有出發油量。`DESIGN.md` 自己的 §2.1 FR1 只把「缺起點、從哪一端進入、來回或單向」列為追問的條件，並寫「會影響驗證的條件用表單欄位」；§8 的說明寫「出發油量是必填：沒有提供時不進入規劃，也不以滿油代替」，沒有說追問。§4.2 的「Planner 追問」是與這些來源相反的殘留說法；SPEC-PLN 的 FM-2 依 SPEC-001 4.2 實作，phase acceptance 已接受。
2. **改變的只是機制，規則的語義不變。** 規則 2 的語義是 PASS、FAIL、UNKNOWN 的條件，以及「出發油量必填、沒有提供時不進入規劃、不以滿油代替」這個前提（SPEC-PLN PLN-1 的 H-4 標示）。這些都不變；改的只是「誰告訴騎士缺了它」（Planner 的追問 → 表單的欄位錯誤）。所以這不是 OC-1 accepted 語義的變更，也不是 Must 範圍的變更（治理 §5.3 第 2 類）。
3. **不能不處理。** 留著「Planner 追問」會讓讀者以為缺出發油量時會出現一輪追問，這與畫面的實際行為（欄位錯誤、不呼叫 Planner）不同，屬 H-3 判定第 4 項「能力」的宣稱，AB-12 也要求文件與實作一致。DOC-2 的對照表與 Flowchart 已寫對，但它們在另一節，不能代替 §4.2 本身的文字。
4. **怎麼與 DD-DOC-4 相容：註記，不改原句。** DD-DOC-4 保留 §4.2 的規則文字，目的是不讓規則語義在文件同步中漂移。所以不刪改原句，在「沒有提供時 Planner 追問」之後緊接一段括號註記，寫明實作與 SPEC-001 4.2 的機制、規則的前提不變，並引用來源。這是 DD-DOC-4 既有例外（新增句子並引用來源、不刪改既有的定義句）的同類，由 CL-DOC-4 明定範圍，只限本 record 列出的兩處。

**由 DOC-3 做。** DOC-1 已結案，而且這不是 DOC-1 的缺陷：DOC-1 AC(1) 要求的是實作與執行**狀態**陳述的盤點，第 314 行描述的是設計的機制，DOC-1 依 DD-DOC-4 不得改寫它；這個差異要由 DOC-2 的逐行對照才會發現，DOC-2 也確實發現並 route 了。重開 DOC-1 會使一張已依 P1～P8 結案的 Ticket 為一處新的分配回頭 rework，沒有必要。DOC-2 已有 R1 PASS；把它加給 DOC-2 會使受審 subject 改變而需要 R2。DOC-3 尚未派工，它本來就要改 `DESIGN.md`，並有自己的 independent audit，所以分配給 DOC-3 不增加任何 audit。

### 2.2 RS44-02：§4.3 Plan 列改寫為符合 Algorithm 1

**要澄清，改寫該儲存格。** 理由：

1. **舊列與已接受的 Algorithm 1 不一致，不是分階段實作。** `DESIGN.md` §8 的 Algorithm 1 第 05 行 `D ← CANDIDATE_DEPARTURES(ctx)`（`▷ every 15 min, earliest departure .. last that can meet the deadline`）在 `873e37a` 就已是確定性的一行；同節的說明寫「LLM 出現在第 01、08、18、23 行（以及第 02 行的追問）」，第 05 行不在其中。所以「Planner 決定……候選出發時間」本身就和 OC-1 所引用的設計不一致；實作（`evaluate.py` 第 361 行、EV-5）依 Algorithm 1。Planner 規劃的只有第 08 行的工具呼叫（尚未實作，W-PLN-ACQ）。
2. **§4.3 不是 DD-DOC-4 保留的區段**，它是課程 Workflow 的對照表。依 AF-1，Algorithm 1 是已接受的設計；把對照表改成與它一致不改變任何設計語義。DOC-2 第 354 行的現況說明已寫對，但表列本身仍寫錯，讀者會看到前後矛盾。
3. **改寫，不是加註。** 因為表列不是規則定義、也不是保留文字，而且原文是錯的，所以直接把該儲存格改成與 Algorithm 1 相同的分工（見 CL-DOC-4 的文字），不保留錯誤的原句；舊內容由 git 歷史與 DOC-3 worklog 的變更表追溯。

**由 DOC-3 做**，理由同第 2.1 節：DOC-2 不需要為此 correction 與 R2；DOC-3 一次處理兩處、以同一個 audit 驗證。

### 2.3 C-4：D／K／R／OUT 與 ④／⑥／⑦／⑧ 共用一列

**在契約內，接受（CL-DOC-5）。** 在 §3 的 Mermaid 架構圖中，`D`、`K`、`R`、`OUT` 就是 ④、⑥、⑦、⑧ 的節點（節點文字以這些編號開頭），不是另外的元件。AC(2) 的「各一列」要求的是每一項都有可以找到的實作狀態與依據，不是重複相同的內容；同一個節點的兩個識別寫在同一列、兩者都出現在該列時，即滿足。R1 已逐列核對沒有漏項。

### 2.4 F44-R1-01（Low）

**同意 R1 的 disposition。** worklog 第 190 行之後的序數敘述（「前五個在 §3」等）與實際 `git diff -U0 1e2f2ca..b52525c -- DESIGN.md` 的 8 個 hunk 不符（實際是第 1～4 個在 §3／§3.1、第 5 個在 §4.3、第 6～7 個在 §8、第 8 個在 Change Log）。DOC-2 Executor 在 P8 的 worklog 結案中以附加的方式更正，不改寫既有內容；record-only（orch-default §7 P7），不改變受審 subject 的 identity，不需要 R2（R-44-1）。

C-1（Mermaid 的實際顯示）、C-5、C-6 是資訊，R1 判在契約內；C-6 由 DOC-4 依 R-43-DOC4-3 承接。

## 3. SPEC-DOC 的修訂（附加在 `derivation-spec-doc.md` §14）

- **CL-DOC-4**（新）：DOC-3 的範圍增加兩處——§4.2 規則 2 第 1 項的現況註記、§4.3 Plan 列的改寫，各自的文字條件見該列。DD-DOC-1 的區段分配對這兩處例外改為 DOC-3；DD-DOC-4 的保留對第 314 行只允許該註記。
- **CL-DOC-5**（新）：AC(2) 的「各一列」的讀法。

## 4. Requirements

| ID | 對象 | 要求 |
| --- | --- | --- |
| **R-44-1** | DOC-2 Executor（P8 的 worklog 結案；record-only） | `docs/governance/records/worklog/issue-44.md` 以附加的方式：(a) 更正 F44-R1-01 的 hunk 序數；(b) C-2、C-3、C-4 的處置引用本 record（CL-DOC-4、CL-DOC-5）；不改寫既有內容，不修改 `DESIGN.md`。Orchestrator 不另派 Executor 時，以 run record 的註記代替 |
| **R-44-ORCH-1** | Orchestrator | DOC-3（#45）的派工 pack 附上本 record 與 R-44-DOC3-\*；依 OC-1 D-3 在 Issue #45 加註（或更新內文並在 run record 第 4 節記錄新舊雜湊）：「範圍與 AC 另依 CL-DOC-4（`decision-20261126-issue44-qda.md`）」 |
| **R-44-DOC3-1** | DOC-3（#45） | §4.2「規則 2 的油量檢查」第 1 項：在「沒有提供時 Planner 追問」之後緊接插入括號註記，意思是「現況：依 SPEC-001 4.2 與 SPEC-PLN 的 FM-2，缺出發油量時由表單的檢查擋下（欄位錯誤），不經 Planner 追問；必填、不進入規劃、不以滿油代替的前提不變」，並引用 `docs/spec/SPEC-001-plan-schema.md` 4.2 與 `src/moto_copilot/planner/run.py`（`start_plan` 的 `check_form`）。第 1 項的原文逐字保留；第 2～7 項與 PASS／FAIL／UNKNOWN 的條件不改 |
| **R-44-DOC3-2** | DOC-3（#45） | §4.3 表的 Plan 列「本專題（MVP）」欄改寫為與 Algorithm 1 一致，意思是「Planner 規劃工具呼叫（Algorithm 1 第 08 行）；候選出發時間由主程式依第 05 行以固定規則產生（每 15 分鐘一個，不由 Planner 決定）」。其他列、§4.3 的現況說明（DOC-2 新增的部分）不改；必須改動其他列時停止並 route 至 Design Authority |
| **R-44-DOC3-3** | DOC-3（#45） | E-3 的變更表列出這兩處的舊文字（逐字）、新文字與依據；E-5 中這兩處的 hunk 是 CL-DOC-4 允許的例外，其餘 hunk 仍須在 §11、§12 與 Change Log；第 314 行的保留以「原句仍逐字存在」的核對證明。DOC-3 的 Change Log 列一併寫出這兩處 |
| **R-44-DOC3-4** | DOC-3（#45） | DOC-3 的 §12 若寫到出發油量或候選出發時間，用語與 R-44-DOC3-1、R-44-DOC3-2 一致 |
| **R-44-DOC4-1** | DOC-4（#46） | README 與 §10 若描述出發油量或候選出發時間：出發油量是表單的必填欄位，缺少時以欄位錯誤擋下；候選出發時間由程式依固定規則產生，不寫成 Planner 決定 |
| **R-44-SIA-1** | SPEC-DOC 的 SIA | 依 CL-DOC-4 核對 §4.2 第 1 項的註記與原句並存、§4.3 Plan 列與 Algorithm 1 第 05、08 行一致；依 CL-DOC-5 讀 DOC-2 AC(2) |

## 5. DOC-2 是否需要 correction 與 R2；DOC-1 是否需要 rework

- **DOC-2：不需要 correction，不需要 R2。** R1 沒有 blocking finding；RS44-01、RS44-02 的修改分配給 DOC-3，不在 DOC-2 的受審 subject；C-4 在契約內；F44-R1-01 是 record-only 的 worklog 附加（R-44-1）。本 record 是 orch-default §7 P6 所需的 routing signal determination；DOC-2 的結案由 Orchestrator 依 P1～P8 核對（含 R-44-1）。
- **DOC-1：不需要 rework。** 第 314 行不是 DOC-1 AC 範圍內的缺陷（第 2.1 節），DOC-1 的結案不受影響。

## 6. 是否改變 accepted 語義；boundary；escalation

**是否改變 accepted 語義：否。**
- R-44-DOC3-1 只說明機制，原句逐字保留；規則 2 的 PASS／FAIL／UNKNOWN 條件與「必填、不進入規劃、不以滿油代替」的前提不變；它使 §4.2 與 SPEC-001 4.2、FR1、§8 一致。R-44-DOC3-2 使 §4.3 與已接受的 Algorithm 1 一致。兩者都屬治理 §5.3 第 2 類；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有新增 Must 或 Should，沒有修改 Algorithm 1、架構圖、FR／NFR 或 Scope Matrix。
- CL-DOC-4 改變的是 SPEC-DOC 的區段分配與 DOC-3 的範圍，是 derived contract 的修訂；DD-DOC-4 的例外只限兩處。CL-DOC-5 是 AC(2) 的讀法，不放寬它。沒有豁免任何 audit、沒有 defer 任何 blocking finding、沒有改變高風險類別（DOC-3 仍是 H-3、H-2；兩處新增範圍屬 H-3 判定第 4 項）。

**Boundary：在 OC-1 boundary 內。**

**Acceptor：不需要。** SPEC-001 4.2 的機制已是專題負責人 2026-11-15 的裁決後同步的文字，本 record 只是讓 `DESIGN.md` 照它寫。

**Escalation：沒有。**
- E-DA/D1 不成立。兩個 signal 都有現有證據可裁決：RS44-01 由 SPEC-001 4.2 的明文、FR1 的追問清單、§8 的說明與 FM-2 的實作裁決；RS44-02 由 `873e37a` 的 Algorithm 1 第 05 行與 §8「LLM 出現在第 01、08、18、23 行」裁決。修訂的歸屬由 DOC-2 已有 R1 PASS、DOC-1 已結案、DOC-3 尚未派工的事實裁決。
- E-DA/D2 不成立。DD-DOC-1、DD-DOC-4 沒有被 FA ruling 推翻或被 Reviewer finding 爭議；R1 以 routing signal 請 DA 決定適用方式，本 record 以 CL-DOC-4 明定一個有界的例外。

## 7. 受影響的 work items 與 evidence

- **DOC-2（#44）**：實作 `b52525c` 不變；R-44-1 之後由 Orchestrator 依 P1～P8 判定結案。
- **DOC-1（#43）**：已結案，不受影響。
- **DOC-3（#45）**：範圍與 AC 增加 R-44-DOC3-1～4（CL-DOC-4）；仍依賴 DOC-1；仍是 H-3、H-2。
- **DOC-4（#46）**：R-44-DOC4-1。
- **SPEC-DOC 的 SIA**：R-44-SIA-1。
- **`derivation-spec-doc.md`**：§14 增列 CL-DOC-4、CL-DOC-5，以附加的方式寫入，上文不改。

## 8. 執行紀錄

讀過：`docs/governance/records/audit/issue-44-c1-r1.md` 全文；`docs/governance/records/worklog/issue-44.md` 第 10 節的 C-1～C-6；run record 第 6 節事件 15～17；`DESIGN.md` 第 305～318、338～356 行與 §8 的「LLM 出現在第……」一句（HEAD），以及 `873e37a` 的 Algorithm 1 第 05 行與同一句；`git show 9cc4773:src/moto_copilot/planner/run.py` 第 580～590 行；`derivation-spec-pln.md` 的 FM-2、EV-5、A-5 列與出發油量的相關列；`docs/spec/SPEC-001-plan-schema.md` 第 205～217 行（4.2 ClarificationRequest）；`docs/grill/g1-grill-input.md` 中出發油量的列（唯讀）。

執行：`git log --oneline -8`（HEAD `3bcac1a`）；`git show HEAD:docs/governance/records/audit/issue-44-c1-r1.md | sha256sum`（`ed359965…c009`）；限定在 `DESIGN.md`、`docs/` 的搜尋。沒有執行 pytest（本 record 沒有修改程式或文件）。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求；沒有修改程式、測試、FM-6、`DESIGN.md`、`README.md`、run record 或其他 records（`derivation-spec-doc.md` 只在檔尾附加）；沒有派工任何 subagent。只 stage 本 record 與 `derivation-spec-doc.md`，在 topic branch 作本機 commit（SA-1），不 push。

Decision (RS44-01, RS44-02, C-4, F44-R1-01): §4.2 規則 2 第 1 項保留原句、緊接加現況註記（缺出發油量由表單檢查擋下，依 SPEC-001 4.2 與 FM-2），§4.3 Plan 列改寫為與 Algorithm 1 第 05、08 行一致，兩處都由 DOC-3 處理（CL-DOC-4）；C-4 接受（CL-DOC-5）；F44-R1-01 以 record-only 的 worklog 附加處理；DOC-2 不需要 correction 與 R2，DOC-1 不需要 rework；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。
