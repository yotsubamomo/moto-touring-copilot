# Derivation：TI-J-DOC（含 TI-KB11-DOC）＝ SPEC-DOC v3.1

| 欄位 | 內容 |
| --- | --- |
| 日期 | 2026-12-05 |
| 作者 | Design Authority（`gov-design-authority`，fresh context；OC-1 Run 7 的 Orchestrator 在 G-RB（事件 463）之後派工） |
| 所屬 Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`） |
| 上游 record | `decision-20261205-g-rb.md` 第 2.3 節（R-C）、第 3 節第 1 項；`decision-20261205-ti-j-rb.md` 第 7 節；`derivation-spec-kb-v1.1.md` 第 3、9 節（TI-KB11-DOC）；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md` 第 5 節第 3 項；`decision-20261205-oc1-judgement.md` 第 4.2 節；`derivation-w-live-3.md` 第 14.1、17 節（TI-J-DOC、TI-L3-SCENARIO-DISCLOSE）；`derivation-w-live-4.md` 第 6、12、15、17 節 |
| 前版 | SPEC-DOC v3（`derivation-spec-doc-v3.md`，phase-accepted：`decision-20261205-spec-doc-v3-phase-acceptance.md`）；v1、v2（`derivation-spec-doc.md`）。v1～v3 的規則除本檔明文修改者外繼續有效 |
| 派工時的 HEAD | `eed4360`（依派工者提供的 git status 快照；本 DA 依派工不使用 Bash，沒有以 git 指令核對，見第 13 節） |
| 狀態 | Derived contract（DA 依已接受的 OC-1 derive）；Ticket 由 Orchestrator 依 D-3 建立 Issue |

## 1. 依據的 Outcome Contract 條款

- OC-1 §2.1(6)：`README.md`（專題介紹、Installation、How to Run、Demo）與 `DESIGN.md` 各章，含 Results、Limitations，以及 Conclusion 的 Contributions、Future Work（D-4）。OC-1 §2.2：不修改 `docs/requirement/`、`docs/proposal/`、G1 裁決紀錄、G3 Frozen Baseline。
- **AB-12**：兩份文件依實際狀態更新；Installation、How to Run 實際跑過；Architecture、Flowchart、行號 Pseudocode 與實作一致；Results 只寫真實執行所得，未執行者標 NOT RUN。SPEC-DOC v3 的 phase acceptance 記 AB-12 在 `4cacc83` 上的判定，並寫明文件或程式變更後須再判定；B4 的採用（G-RB）改變了程式基線，W-LIVE-3、W-LIVE-4、W-AB12-B4 產生了新的實際執行紀錄，所以文件必須同步。
- **AB-13**：pytest 全數通過；release gate 的私有資料檢查通過；**每份 Spec** 的 SIA 已 closure、DA phase acceptance 已完成。`derivation-spec-kb-v1.1.md` 第 3 節：之後若 TI-J-DOC 另 derive 新的 Spec 版本，該 Spec 的 SIA 再做一次全部分配的涵蓋核對。
- 文件部分相關的 AB：AB-1、AB-5（W-LIVE-4 在 B4 上的實際執行紀錄的陳述）、AB-9（知識庫的出處與實際執行的陳述；TI-KB-DEPTH）、AB-4（保守估計的用語）、AB-10（NFR1 出處、NFR2 隱私、NFR4 UNKNOWN、NFR5 模擬與快照的標示）、AB-11（E2 的重現以凍結 commit 為準）。
- OC-1 §3.2：AB-1、5、9、12 需要實際執行；未執行者 NOT RUN 或 BLOCKED，不得記為 PASS。OC-1 §5：知識庫深度是否足夠尚未確認（D-53）。
- 課程上位契約 `docs/requirement/requirements_proposal.txt`：①～⑧、System Architecture、Flowchart、行號 Pseudocode、Final Handover 表（README 的 intro、Installation、How to Run、Demo；DESIGN 的 Architecture～Results、Limitations；Conclusion 的 Contributions、Limitations、Future Work）。
- acceptor 的決定：D-19、D-38、D-39、D-44、D-53、D-54、D-57、D-61、D-63、D-65（`decision-20261127-acceptor-authorizations.md`）。

## 2. Spec 的內容

**SPEC-DOC v3.1** ＝ 本檔第 5～8 節＋SPEC-DOC v3 第 5 節（DD-DOC3-1～4、HR-11～HR-15、RS-DOC3-1～4、CC-DOC3-1～2；本檔明文修改者除外）＋v1 第 5 節（ST-1～ST-8、HR-1～HR-10、WD-1～WD-6、AF-1～AF-4）與 v2 第 15.2 節、CL-DOC-10 (3)。範圍：

1. 兩份文件的現況以 **B4**（`058b19eebb58a0e421e9f1a0d14817353377b313`，短 SHA `058b19e`）重新同步（DD-DOC31-1、DD-DOC31-2）。
2. TI-KB11-DOC：`DESIGN.md` §7 補上 DD-KB-7 v1.1（SPEC-KB v1.1）。
3. TI-J-DOC：§11 新增 W-LIVE-3（B3）與 W-LIVE-4（B4）的結果；§12 新增 R-C 與「引用不保證」的限制；HR-11 改引用 W-AB12-B4；HR-12 改由 W-LIVE-4 承載（TI-LIVE2-SUPERSEDED）；README 的「目前狀態」「結果摘要」與執行步驟的現況標記改為 B4。
4. 上面三項使其過時的既有陳述（§3、§8 對照表的表頭、§9.7、§10、§12、Conclusion、README 中引用 W-LIVE-2 作為現況的句子），以及 Change Log 表尾一列。

**不屬於本 Spec**（SIA 不得記為已涵蓋）：任何 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/` 的修改（程式凍結於 B4，第 5.1 節 DD-DOC31-5）；R-C 的產品修正（G-RB 第 2.3 節：不修改）；`docs/spec/`（TI-DOC-SPEC-1）；`docs/ui/` 的任何檔（本次沒有 UI 差異）；root `CLAUDE.md`、`AGENTS.md`；R1-94-01、R1-94-02、O-1（accept-as-is，SPEC-DOC v3 phase acceptance 第 5 節；本次不處理）；任何新的實際執行、API 呼叫、氣象署請求或支出；W-LIVE-2／3 舊 evidence 的讀取；AB-1～AB-13 與 OC-1 的判定（W-OC1-JUDGE）；Final PPT、Final Video、push、PR、合併、Issue 的關閉（RB-1、RB-2）。

## 3. Lane determination

**Formal**（治理 §3.6-C）。理由：

1. 修改的是 SPEC-DOC 的產物。`decision-20261127-spec-doc-phase-acceptance.md` 第 6 節規定這些產物的變更須經 DA derive 與 audit；`decision-20261205-oc1-judgement.md` 第 4.2 節與 `derivation-w-live-3.md` 第 7 節對文件同步採同一處置（DA derive 一張 Ticket、audit）。
2. AB-13 要求每份 Spec 都有 SIA 與 phase acceptance；`derivation-spec-kb-v1.1.md` 第 3 節已預定 TI-J-DOC 若 derive 新的 Spec 版本，要再做一次全部分配的涵蓋核對。以 Lightweight 處理就沒有 SIA，AB-13 的「每份 Spec」與全部分配的涵蓋核對都會缺一份。
3. 內容同時改變文件的設計基線（現況基線由 B3 改為 B4），不是單點修正。

**Spec 的形式：SPEC-DOC v3.1**（v3 的修訂，不是新的 Spec 系列）。v3 的規則（單一現況標記、全文一致性、HR、RS、CC、§6.0 的禁令與用語）全部沿用，只改基線與新增本檔的決定。

**Ticket：一張（DOC-14）。** 一個 execution unit 就能完成：兩個檔，沒有程式、沒有實際執行；README 與 §10 的指令字串一致、README 與 DESIGN 的現況一致，都在同一張 Ticket 內就能保證。分成兩張只會增加兩張之間的一致性核對，且兩張 Ticket 都要引用同一組紀錄。

**單 Ticket fast path：成立。** 依治理 §4.7 與 orch-default §6，Spec 只有一張 Ticket 時，該 Ticket 的 R1 audit 兼 Spec Integration Audit。條件：

- R1 record 必須明寫「**本 record 同時是 SPEC-DOC v3.1 的 Spec Integration Audit**」，並逐一記載治理 §4.7 的五個範圍：(i) Ticket 的結案與 audit coverage；(ii) Spec 層級 AC（第 8.1 節 SDOC31-AC1～AC10）與第 7 節的分配；(iii) 跨 Ticket 與跨 Spec 的一致性（README 與 DESIGN、文件與 B4 程式、文件與已 closure 的紀錄）；(iv) 最終 subject 的 verification 與 audit coverage；(v) 全部 derived Specs 的分配涵蓋核對（SDOC31-AC9）。
- **SIA 不豁免**：fast path 只是把 SIA 與 R1 合併在同一份 record，不是省略。R1 沒有完成這五個範圍時，Spec 不能 phase accept。
- 核對由 Orchestrator 依 orch-default §6 進行（Bindings 第 5 節）。

**Phase acceptance**：SIA（＝ R1）closure 之後，由 DA 寫 `docs/governance/records/decisions/decision-<日期>-spec-doc-v3.1-phase-acceptance.md`，MUST 引用已 closure 的 R1 兼 SIA record。Phase acceptance **不判定任何 AB**：AB-12 的再判定與 AB-1、AB-5、AB-9、AB-13 屬 W-OC1-JUDGE（`decision-20261205-g-rb.md` 第 3 節第 2 項），在本 Spec 的 phase acceptance 之後。

## 4. Boundary determination

**在 OC-1 boundary 內。** 依據：

1. 文件是 OC-1 §2.1(6)、AB-12、AB-13 明列的交付物；TI-J-DOC 的範圍由 `decision-20261205-ti-j-rb.md` 第 7 節、`decision-20261205-g-rb.md` 第 3 節第 1 項寫定，TI-KB11-DOC 由 `derivation-spec-kb-v1.1.md` 第 9 節寫定，owner 都是本 derivation。
2. R-C 的揭露位置與內容的要求由 G-RB 第 2.3 節寫定；本檔只寫定逐字文字，不新增 requirement，也不提出修正的契約。
3. 不修改任何程式、測試或凍結檔；不新增 Must；不恢復 Scope Reduction；不改變任何 AB 的語義。
4. 不需要新的支出（RB-4）、網路、憑證或私有資料的授權（RB-7）：Ticket 不重跑 How to Run（第 5.3 節 HR-11），也不以真實資料啟動任何入口。

## 5. DA 決定（SPEC-DOC v3.1 的一部分）

### 5.1 基線與凍結

| ID | 決定 |
| --- | --- |
| DD-DOC31-1 | **B4 是現況的程式基線**（取代 DD-DOC3-1 的 B3）：`058b19eebb58a0e421e9f1a0d14817353377b313`。依據：G-RB（`decision-20261205-g-rb.md`，事件 463）。「程式等於 B4」的定義：`git diff --quiet 058b19e <commit> -- src app tests pyproject.toml .streamlit` 的 exit code 是 0。B4 與 B3（`9fefbb7`）只差 `src/moto_copilot/planner/llm/explain_kb.py` 與 `tests/test_planner_kb.py`（SPEC-KB v1.1；`audit/issue-96-c1-r1b.md`） |
| DD-DOC31-2 | **單一的現況標記**（DD-DOC3-2 的形式不變）：「現況（<B4 的 commit 日期>，程式基線 `058b19e`）」。日期由 Executor 以 `git show -s --format=%cs 058b19e` 取得並記在 worklog（本 DA 依紀錄預期是 2026-12-05，NOT VERIFIED）。依據的優先順序沿用 DD-DOC-2；彼此不一致時寫 NOT VERIFIED，停止該項並 route 至 DA |
| DD-DOC31-3 | **B3 的歷史歸屬**：描述在 B3 上執行或核對過的事實時保留 `9fefbb7`，並寫明是 B3 上的紀錄。這些事實是：W-LIVE-2（commit `2bc3ada`）、W-LIVE-3（HEAD `9693339`，程式等於 B3）、issue-93／issue-94 的全新環境執行與對照核對、B3 的定義（run record 事件 432）、既有的歷史區塊。其餘的現況陳述一律改為 B4 的標記 |
| DD-DOC31-4 | **全文一致性**（DD-DOC3-4 擴大到兩個檔）：DOC-14 掃描 `DESIGN.md` 與 `README.md` 全文，修正因 B4、W-LIVE-3、W-LIVE-4、W-AB12-B4、SPEC-KB v1.1 而過時的陳述；每一處在變更表寫明依據。不屬上述原因的修改（文字潤飾、R1-94-01／02、O-1 等）不做 |
| DD-DOC31-5 | **程式凍結**（G-RB 第 3 節第 0 項）：DOC-14 不得修改 `src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/`。subject 必須「程式等於 B4」；`experiments/` 另以 `git diff --name-only <BASE> <subject> -- experiments` 為空核對（`experiments/cwa_probe/results/` 在 B4 之後新增了 W-LIVE-4 的摘要，所以 `experiments/` 不用 B4 比對）。需要修改這些位置才能讓文件正確時，停止並 route 至 DA |

### 5.2 區段分配（DOC-14 是唯一的 Ticket；位置依 HEAD `eed4360` 的行號，供定位，不是範圍的上限或下限）

| 檔 | 位置 | 內容 |
| --- | --- | --- |
| `DESIGN.md` | **檔首**（第 3～8 行附近） | 新的 B4 現況區塊放最前面（DD-DOC31-2；內容含 SPEC-KB v1.1、W-LIVE-3、W-LIVE-4、W-AB12-B4、支出的累計、RS-DOC31-7 的 OC-1 句）；既有的 B3 區塊前加「以下是 2026-12-05（程式基線 `9fefbb7`）的狀態紀錄（歷史，不是現況）。」（B3 與 B4 的日期可能相同，所以必須含短 SHA）。既有的歷史區塊位元相同 |
| `DESIGN.md` | §3 第 203 行的表頭與表中 ⑥ 列（第 220 行附近）、正式入口的設定列（第 223 行附近） | 表頭的基線改為 B4，核對紀錄改為 DOC-14 的 worklog（函式在 `058b19e` 上以 `git grep` 重新核對）；⑥ 列加入 DD-KB-7 v1.1 與 W-LIVE-4 的出處事實（RS-DOC31-2 的用語）；`--config` 改引用 W-LIVE-4（HR-12） |
| `DESIGN.md` | §3.1、§4、§5、§6、§8（Algorithm 1 區塊以外）中寫成現況的 `9fefbb7` | 依 DD-DOC31-2／3 分類處理；§8 對照表的表頭同 §3 |
| `DESIGN.md` | §7（第 984～1000 行附近） | TI-KB11-DOC：DD-KB-7 的條目之後新增 DD-KB-7 v1.1（RS-DOC31-4）；整合證據（第 1000 行附近）加入 W-LIVE-4 的引用事實並保留 W-LIVE-2／3 為 B3 上的紀錄 |
| `DESIGN.md` | §9（§9.1、§9.2、§9.5、§9.6 中的現況標記；§9.7 第 1367～1432 行） | §9.7 的標題與兩張表以 B4 更新：kb 列（第 1394 行附近）加 SPEC-KB v1.1；W-LIVE-2 列（第 1410 行附近）改為 B3 上的紀錄、已被取代（TI-LIVE2-SUPERSEDED），新增 W-LIVE-3、W-LIVE-4、W-AB12-B4 的列；支出列（第 1415 行附近）依 RS-DOC31-3；OC-1 的列（第 1416、1432 行附近）依 RS-DOC31-7；`citations` 為空的列（第 1429 行附近）依 RS-DOC31-2 改寫 |
| `DESIGN.md` | §10 全節（第 1434～1557 行） | 前言、「已驗證的步驟」的現況與 pytest 結果（第 1457 行附近）依 HR-11；`--config` 段（第 1505～1509 行附近）依 HR-12；E2 那一列依 RS-DOC31-8；其他引用 W-LIVE-2 作為現況的句子依 TI-LIVE2-SUPERSEDED。**指令字串一字不改** |
| `DESIGN.md` | §11（前言第 1561 行附近；W-LIVE-2 小節第 1748～1759 行之後） | 前言列出 W-LIVE-3、W-LIVE-4；W-LIVE-2 小節的第一個段落之前**新增一行**註記（RS-DOC31-1 第 5 項），既有文字不改；新增 W-LIVE-3 小節（RS-DOC31-1）與 W-LIVE-4 小節（RS-DOC31-2、RS-DOC31-3、V-2）。E1 Lite、E2 的小節不改 |
| `DESIGN.md` | §12（表中第 1859、1860 行附近；表尾新增；Conclusion 第 1866～1890 行） | E2 重現列依 RS-DOC31-8；TI-CONF-CITE-DISPLAY 列（只提 W-LIVE-2）加入 W-LIVE-3、W-LIVE-4 的事實；表尾新增 V-1（R-C）與 V-5（引用不保證）兩列；Conclusion 的 Contribution 4（第 1877 行附近）可加一句事實（不寫因果，RS-DOC31-2 的用語）；Future Work 條列（第 1884～1888 行附近）新增 V-3；W-LIVE-2 的句子（第 1890 行附近）改為涵蓋 W-LIVE-2～4、指向 §11 |
| `DESIGN.md` | §13 Change Log 表尾（第 1944 行之後、§13.1 之前） | 新增一列（DOC-14；SPEC-DOC v3.1；本檔路徑） |
| `README.md` | 第 13～20 行「目前狀態」 | 標題改為 B4 的標記；第 16 行的 W-LIVE-2 改為 W-LIVE-4；第 19 行加入 W-LIVE-3、W-LIVE-4、W-AB12-B4（都不是 E1 Lite 或 E2 的結果） |
| `README.md` | 第 22～44 行「結果摘要」 | 新增 W-LIVE-4 段（主要；RS-DOC31-2 的 README 摘要，含 V-4 逐字）；W-LIVE-2 段縮寫為 B3 上的紀錄並加 W-LIVE-3 一段或一句（RS-DOC31-1），都寫明已被 B4 上的 W-LIVE-4 取代作為現況的證據 |
| `README.md` | 第 68、74 行（安裝與「已驗證的步驟」的現況）；第 129 行（`--config`） | HR-11、HR-12 |
| `README.md` | 其餘提到 W-LIVE-2 的行（第 148、163、192、202、227、241、254、260 行附近） | 只在 W-LIVE-3／4 的紀錄支持時擴為「W-LIVE-2～4」或改為 W-LIVE-4；紀錄沒有寫的（例如錨點檔、Rider Profile 是否相同），保留原句（它作為 W-LIVE-2 的歷史事實仍然正確），在變更表記「仍然正確」 |
| worklog | `docs/governance/records/worklog/issue-<n>.md` | DOC-14 的 worklog（Bindings 第 7 節） |

**保留的文字（位元相同，以 SHA-256 前後比對）**：§3 的 Mermaid 架構圖區塊；§3.1 的 Mermaid flowchart 區塊；§8 的 Algorithm 1 區塊（第 01～26 行）；§13.1～§13.5；Change Log 既有的列；檔首既有的歷史區塊（2026-12-03 與更早）；§11 的 E1 Lite、E2 小節；§11 W-LIVE-2 小節的既有行（去掉 RS-DOC31-1 第 5 項新增的一行後比對）；README 與 §10 的 12 行指令字串（逐字，HR-11）。

### 5.3 How to Run（修改 HR-11、HR-12；HR-13～HR-15 照舊）

| ID | 決定 |
| --- | --- |
| HR-11（v3.1） | **不重跑，引用 W-AB12-B4。** README 的 11 個指令（README 第 64、65、79、85、91、97、103、111、117、118、124 行；與 §10「已驗證的步驟」同一組，`worklog/issue-94.md` 第 5.2 節）已在 B4 的全新 checkout 與全新 `.venv` 中照文字執行過：受測 commit `8ad5f8d`（程式等於 B4）、2026-12-05、exit code 都與 B3 的紀錄相同、pytest `17382 passed`（約 11 分鐘）、`pip freeze` 39 個套件與 issue-93 相同（`docs/governance/records/worklog/20261205-ab12-b4.md` 第 2、4、5 節；audit `docs/governance/records/audit/20261205-ab12-b4-c1-r1.md`，closure，事件 461）。文件寫成「2026-12-05 在程式基線 `058b19e` 的全新 checkout 與全新的 `.venv` 中照文字執行過（受測 commit `8ad5f8d`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-ab12-b4.md`）」；§10 的 pytest 那一行改為 `17382 passed`、時間依該 worklog。B3 的紀錄（issue-93、issue-94）可以保留為歷史。**不重跑的條件**：subject 程式等於 B4，而且 12 行指令字串與 `20261205-ab12-b4.md` 第 4 節、`issue-93.md` 第 6 節逐字相同（Bindings 第 5 節 release gate 只在安裝或執行步驟有變動時要求重跑）。條件不成立（必須改任何指令字串）時停止並 route 至 DA |
| HR-12（v3.1） | **`--config` 由 W-LIVE-4 承載**（TI-LIVE2-SUPERSEDED）。文件中的啟動形式不變（`-- --config <設定檔路徑>`，只用占位字）。「已實際執行」改寫為：已在 W-LIVE-4 實際執行（commit `12b30ad`，程式等於 `058b19e`；`docs/governance/records/worklog/20261205-live4.md` 第 21 節；Snapshot Mode；需要私有的設定與資料檔，不在上面的全新環境中執行）。**條件**：Executor 執行並記錄 `git diff --quiet 058b19e 12b30ad -- src app tests pyproject.toml .streamlit` exit 0；W-LIVE-4 的啟動是 `-m streamlit run app/main.py`＋Streamlit 的伺服器選項＋`-- --config`（worklog 第 21 節），核心形式與文件相同，伺服器選項不寫進文件。W-LIVE-2（commit `2bc3ada`）的那一句改寫為 B3 上的紀錄、已被取代。條件不成立時放回「需要授權、本次沒有執行」，並 route 至 DA |
| HR-13～HR-15 | 照 SPEC-DOC v3。文字只在引用 W-LIVE-2 作為現況時依 HR-12 改寫 |

### 5.4 Results 與揭露

| ID | 決定 |
| --- | --- |
| RS-DOC31-1 | **W-LIVE-3（B3 上的紀錄）**，只取自 `docs/governance/records/worklog/20261205-live3.md` 第 15 節、`audit/20261205-live3-c1-r1.md`、`experiments/cwa_probe/results/probe-20261205-live3.json`。必要元素：(1) 2026-12-05，程式等於 B3（HEAD `9693339`），Snapshot Mode；路線是資料快照，預報與暮光終是當天取得的快照；氣象署請求數照紀錄。(2) 以程式呼叫產品後端的三次規劃（S-C1～S-C3）：計畫狀態、規則 1～5 的三值結果照 worklog 第 15.5 節；三次的 Planner 說明都是 `attached`，`citations` 都是空的；重算的檢索結果中有與 UNKNOWN 規則相關的條目（`doc_id` 照紀錄）。(3) Streamlit 正式入口的一次規劃（S-D，S-C1 的表單；Snapshot Mode 開啟）：畫面沒有「出處」。(4) 情境的設計目的（TI-L3-SCENARIO-DISCLOSE，R-L3-1）：規劃日期刻意選在暮光終表或預報的涵蓋之外，使推薦候選有 KB-v1 有條目的 UNKNOWN 規則（規則 1、3 的 UNKNOWN 寫成「資料未涵蓋該日期／時段」），不代表一般行程。(5) §11 W-LIVE-2 小節的第一個段落之前新增一行：「以下是 B3（`9fefbb7`）上的紀錄；它作為 AB-1、AB-5 與 `--config` 的現況證據，已由 B4 上的 W-LIVE-4 取代（TI-LIVE2-SUPERSEDED）。」W-LIVE-3 小節的開頭也寫明是 B3 上的紀錄 |
| RS-DOC31-2 | **W-LIVE-4（B4 上的紀錄）**，只取自 `docs/governance/records/worklog/20261205-live4.md` 第 15～27 節、`audit/20261205-live4-c1-r1.md`、`experiments/cwa_probe/results/probe-20261205-live4.json`、`decision-20261205-g-rb.md` 第 1、2.3 節。必要元素：(1) 2026-12-05，程式等於 B4（HEAD `12b30ad`），Snapshot Mode；路線是資料快照，預報與暮光終是當天取得的快照；氣象署 3 個請求都成功。(2) 以程式呼叫後端的三次規劃（S-E1～S-E3）的行程描述、行程型態與時間窗**與 W-LIVE-3 的 S-C1～S-C3 逐字相同**，規劃日期是 G+9、G+2、G+9（G＝2026-12-05）（TI-L3-SCENARIO-DISCLOSE）；情境的設計目的同 RS-DOC31-1 第 4 項。(3) 三次都是 CONDITIONAL、`attached`、規則 5 PASS，規則 1～4 照 worklog 第 20 節；`citations`：S-E1 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`，S-E2 `KB-CWA-DUSK`，S-E3 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`；被引用的條目都在重算的檢索結果中；出處照 KB-v1 的 `source`（worklog 第 22 節）。(4) Streamlit 正式入口在同一個伺服器行程中的兩次規劃：S-F1（規劃日期 G+1；設計目的是以當天取得的暮光終表與預報判定規則 1、3）：規則 1、3 PASS，規則 4 UNKNOWN，CONDITIONAL，**沒有「出處」**——依 W-LIVE-4 契約的事前推算（`derivation-w-live-4.md` 第 5.5 節），S-F1 唯一的 UNKNOWN 是規則 4，KB-v1 沒有對應的條目（TI-KB-DEPTH 的 G-1），所以不預期引用；S-F2（S-E2 的表單，規劃日期 G+2）：規則 1 UNKNOWN、規則 3 PASS、規則 4 UNKNOWN，畫面的「出處」顯示 `KB-CWA-DUSK` 的標題與位置。(5) 用語（`derivation-w-live-4.md` 第 12.3 節）：有引用時寫成「在 B4（DD-KB-7 v1.1）上的這次執行中，Planner 的說明使用並引用了某條目」；**不寫**「新規則使模型引用」「已改善引用」「AB-9 已完成」，不寫因果，不寫成「一般行程都會附出處」；知識庫摘要是公開出處的摘要，不是本專案查證的事實；Rider Profile 照紀錄寫「一般的重型機車，不是騎士的車」（D-54）。(6) R-C 的一句事實陳述：V-2（逐字）。(7) **不引用 Planner 文字**：worklog 中經程式核對的片段也不進文件（`derivation-w-live-4.md` 第 12.1 節只允許它進 worklog）。(8) W-LIVE-4 不是 E1 Lite 或 E2 的結果，也不是產品的驗證 |
| RS-DOC31-3 | **支出的計入方法**（只取紀錄中的 US$ 金額，都寫成估計，不是帳單）：W-LIVE-3：(a) US$0.045592（`usage()` 的估計）＋(b) US$0.510242（上界）＝ US$0.555834，W-LIVE-2／3 的子額度 US$3.00（D-63）用完（worklog 第 15.9 節）。W-LIVE-4：(a) US$0.049108（估計）＋(b) US$0.80（該次的上限 C_b 全額計入，上界；介面不輸出 `usage()`，實際值 NOT VERIFIED）＝ US$0.849108，子額度 US$2.00（D-65）（worklog 第 23 節）。整體累計 US$6.629282（整體額度 US$30，D-1、D-2）。計入方法的文字照 worklog；實際帳單 NOT VERIFIED |
| RS-DOC31-4 | **DD-KB-7 v1.1**（TI-KB11-DOC）：§7 寫明 SPEC-KB v1.1 在 `explain_kb.py` 的 `_KB_RULES` 新增第六條（內容依 `git show 058b19e:src/moto_copilot/planner/llm/explain_kb.py`，可以逐字引用，也可以摘要：說明 `unknown_rules` 中的規則時，若檢索的摘要中有相關的，使用其內容、不加入摘要以外的內容，並把用到的 `doc_id` 放進 `cited_doc_ids`）；E2 凍結的 `prompts.py` 沒有修改；fail closed 的出處檢查不變（被引用的 `doc_id` 必須在該次送出的檢索結果中）。依據：`derivation-spec-kb-v1.1.md` 第 5.1 節、`audit/issue-96-c1-r1b.md`（兼 SIA）、`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`（phase-accepted 2026-12-05）。**不寫**新規則的效果；實際執行的觀察只在 §11 與 V-5 |
| RS-DOC31-5 | **知識庫的寫法**：RS-DOC3-4 照舊（G-1～G-4、D-52、D-53）。S-F1 沒有出處的說明引用 G-1，不寫成缺陷，也不寫成知識庫已足夠 |
| RS-DOC31-6 | **R-C 的揭露**：第 5.6 節的 V-1～V-4，逐字使用 |
| RS-DOC31-7 | **OC-1 的狀態句**（取代「Outcome Contract OC-1 的 acceptance boundary 沒有任何一項是 PASS」，逐字）：「Outcome Contract OC-1 的 acceptance boundary 的判定屬 W-OC1-JUDGE（`docs/governance/records/decisions/decision-20261205-oc1-judgement.md`）；B4 採用之後的再判定見 `docs/governance/records/decisions/decision-20261205-g-rb.md` 第 3 節。本文件不寫任何一項的判定結果。」README 若有同類句子，用同一段文字 |
| RS-DOC31-8 | **E2 的重現**（RS-DOC3-2 的更新）：E2 的重現以凍結 commit 為準（D-39）；HEAD（程式基線 `058b19e`）的 EF-6 指紋與凍結清單不同；SPEC-KB v1.1 沒有修改 D-39 的凍結檔（`audit/issue-96-c1-r1b.md` KB7-AC7）。不寫成「在 HEAD 上可重現」 |

### 5.5 Conclusion

CC-DOC3-1、CC-DOC3-2 照舊。另外：Contribution 4 可以加一句事實（例如「B4 上的 W-LIVE-4 中，Planner 的說明使用並引用了知識庫的條目，§11」），不寫因果、不寫已改善；Future Work 新增 V-3；第 1890 行附近的句子改為指向 §11 的 W-LIVE-2～4（B3 上兩項、B4 上一項）。

### 5.6 R-C 與引用不保證的逐字文字

**V-1（`DESIGN.md` §12 Limitations 表尾新增的一列；三欄：限制｜影響｜對策）：**

```
| Planner 的補充說明可能出現內部欄位名稱（W-LIVE-4 的觀察） | 由語言模型產生的「Planner 的補充說明」可能出現程式內部的欄位名稱，例如 `eta_typ`、`eta_safe`（SPEC-001 的欄位名稱）。W-LIVE-4 的實際執行中觀察到：以程式呼叫後端的三次規劃（S-E1～S-E3），說明都含 `eta_safe`；正式入口的第二次規劃（S-F2），畫面上的說明含 `eta_typ`（§11）。固定模板的說明、規則 1～5 的結果與計畫狀態不受影響；規則 5 不檢查這類識別字，含這些識別字的說明都通過規則 5 而附加 | 本專題沒有修正，在此揭露。理由：12/12 的功能截止（D-39）；EXPLAIN 的共通提示（`src/moto_copilot/planner/llm/prompts.py`）是 E2 的凍結檔；修改知識庫的附加規則（`explain_kb.py`）或介面會使程式不再等於 B4，B4 上的實際執行紀錄就不再適用於交付的程式（`docs/governance/records/decisions/decision-20261205-g-rb.md` 第 2.3 節）。`eta_safe` 是保守估計（`ETA_safe`），不是 P90，也不是任何百分位數 |
```

**V-2（`DESIGN.md` §11 W-LIVE-4 小節中的一句事實陳述）：**

```
W-LIVE-4 的 Planner 補充說明中出現了程式內部的欄位名稱：S-E1～S-E3 的說明含 `eta_safe`，S-F2 畫面上的說明含 `eta_typ`；這些說明的規則 5 都是 PASS，固定模板的說明沒有出現這些名稱。限制與處理見 §12。
```

**V-3（`DESIGN.md` Conclusion 的 Future Work 新增的條列）：**

```
- 把 Planner 說明中可能出現的內部欄位名稱（例如 `eta_typ`、`eta_safe`）換成使用者的用語（W-LIVE-4 的觀察，§12；不是 Must）。
```

**V-4（`README.md` 結果摘要 W-LIVE-4 段中說明出處的條列；README 提到 W-LIVE-4 的 Planner 說明，所以 G-RB 第 2.3 節的條件句成立，以本條列承載）：**

```
- 說明的出處：在 B4（DD-KB-7 v1.1）上的這次執行中，以程式呼叫後端的三次規劃，Planner 的說明都使用並引用了知識庫的條目（三次都有 `KB-CWA-DUSK`，其中兩次另有 `KB-CWA-TERRAIN`）；正式入口的第二次規劃在畫面的「出處」下顯示 `KB-CWA-DUSK`，第一次規劃沒有出處。少數幾次的結果不表示一般行程都會附出處；說明可能含內部欄位名稱，見 `DESIGN.md` §12。
```

README 中任何其他提到 W-LIVE-4 的 Planner 說明的句子，也必須在同句含子字串「說明可能含內部欄位名稱，見 `DESIGN.md` §12」。

**V-5（`DESIGN.md` §12 Limitations 表尾新增的另一列）：**

```
| Planner 的說明是否引用知識庫不保證 | 說明是否使用並引用知識庫的條目由語言模型決定。W-LIVE-2（4 次規劃）與 W-LIVE-3（4 次規劃）在 B3（`9fefbb7`）上都沒有引用。W-LIVE-4 在 B4（`058b19e`，DD-KB-7 v1.1）上，以程式呼叫後端的三次規劃都有引用；正式入口的第一次規劃沒有出處（唯一的 UNKNOWN 是規則 4，KB-v1 沒有對應的條目），第二次規劃顯示 `KB-CWA-DUSK`（§11）。W-LIVE-3 的情境與 W-LIVE-4 以程式呼叫後端的三次規劃（兩者逐字相同）刻意把規劃日期選在暮光終表或預報的涵蓋之外，使推薦候選有 KB-v1 有條目的 UNKNOWN 規則，不代表一般行程 | 次數很少，不能據以推論 DD-KB-7 v1.1 是引用的原因，本文件不作因果的陳述。產品保證的只有：被引用的 `doc_id` 必須在該次送出的檢索結果中，否則不附加出處（fail closed，§7） |
```

V-1～V-5 不得改寫；表格的欄數若與 §12 既有的表不同，停止並 route 至 DA，不自行調整欄位。

## 6. Ticket

### 6.0 共通規則（DOC-14 的 Issue 內文必須含本節全文）

**Issue 內文的組成**：本節全文、第 6.1 節全文，以及一行引用：「Spec：SPEC-DOC v3.1，`docs/governance/records/decisions/derivation-ti-j-doc.md`（commit <建立 Issue 時本檔所在的 commit>）第 5 節，以及它引用的 `derivation-spec-doc-v3.md` 第 5、6.0 節與 `derivation-spec-doc.md` 第 5 節、第 15.2 節；所屬 Outcome Contract：OC-1」。派工內容另外寫明 BASE（Executor 開始時的 HEAD）。派工內容附上 Issue 原文，並明寫不需要呼叫 `gh`（R1-93-01）。

**禁令。**
- **私有資料**：不讀取、不列出、不搜尋 `data/`（含 `data/private/`）、任何 GPX 或保留行程。**不得以 `ls`、`test`、`find`、`cat`、`stat` 或任何存在檢查探測名為 `data` 或 `.env` 的路徑**，不列出 repo root。需要核對追蹤狀態時，只用 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數。`cd`、`git worktree add` 或 `git clone` 失敗就立即停止。
- **repo 外的路徑**：不讀 `../live2-data/`、`../cwa-probe-raw/` 或任何 repo 外的資料夾（R-1：W-LIVE-2／3／4 的 repo 外 evidence 對本 Ticket 都是 L0）。W-LIVE-3、W-LIVE-4、W-AB12-B4 的內容只讀 git 中的 worklog、audit 與結構摘要。
- **憑證與 LLM**：不讀 `.env` 或任何憑證，不設定、不印出 `ANTHROPIC_API_KEY` 或氣象署授權碼。不呼叫任何 LLM API，不建立 `SpendAuthorization`、`AnthropicTransport` 或任何 Anthropic client。沒有支出。
- **執行**：不執行 `experiments/` 下的任何腳本；不啟動 Streamlit；不重跑 How to Run（HR-11 v3.1）。
- **網路**：不發出任何對外的網路請求（不需要 PyPI）。
- **搜尋**：一律指定明確的路徑（`DESIGN.md`、`README.md`、`docs/`、`src/`、`tests/`、`experiments/`、`app/`、`prototype/`），不從 repo root 搜尋。

**可以修改的只有 `DESIGN.md`、`README.md` 中第 5.2 節分配的位置，以及 `docs/governance/records/worklog/issue-<n>.md`。** 其他一律不改，特別是：`src/`、`app/`、`tests/`、`pyproject.toml`、`.streamlit/`、`experiments/`（程式凍結於 B4，DD-DOC31-5）、`docs/ui/`、`docs/spec/`、`docs/requirement/`、`docs/proposal/`、`docs/grill/`、`prototype/`、`docs/cr/`、`docs/ticket/`、`docs/review/`、`docs/handoff/`、`docs/governance/`（該 worklog 除外）、root `CLAUDE.md`、`AGENTS.md`、`.claude/`、`.gitignore`。不新增圖片、截圖、腳本或 tooling。必須修改其他位置時，停止並 route 至 Design Authority。

**寫法**（違反任一條就是 audit 的 blocking finding；適用於修改後的兩份文件全文）：
- 只寫真實執行所得，依第 5.4 節列出的紀錄；沒有紀錄的寫 NOT RUN、BLOCKED 或 NOT VERIFIED。設計寫定的功能不等於已完成，現況與預期分開寫。
- Snapshot Mode 的結果標示「資料快照」，預報與暮光終寫成「當天取得的快照」，**不寫成 live 或即時的結果**。
- **不寫**「新規則使模型引用」「已改善引用」「AB-9 已完成」或任何因果陳述；**不寫任何 AB、OC-1 的 PASS 或 FAIL**（判定屬 W-OC1-JUDGE，在本 Spec 的 phase acceptance 之後；OC-1 的狀態只用 RS-DOC31-7 的句子）。「PASS」只用於規則 1～5 的結果與 audit record 的結論，不用在 AB、OC-1、E1 Lite、E2 或產品。
- W-LIVE-3、W-LIVE-4、W-AB12-B4 與技術檢查都不寫成 E1 Lite 或 E2 的結果。
- `ETA_safe`（保守估計）不稱為 P90 或任何百分位數，也沒有涵蓋保證。降雨機率 ≥70% 的規則不稱為官方警特報。不宣稱個人配速比 Google Maps 或一般導航準確。折返判斷等啟發式規則不描述為已驗證。
- 隱私說明不宣稱檔案只留在使用者的電腦上（Planner 的輸入送往 Anthropic，氣象署請求送往氣象署，`live` 模式的座標送往路線服務）。
- **不引用 Planner 的文字**（含 worklog 中已核對的片段）；R-C 只以 V-1、V-2 的識別字陳述。
- ST-1～ST-8 的狀態用語照舊。

**隱私**：文件不含私有資料，也不含**任何由配速導出的值**：ETA、各路段或抵達的時刻、時間餘裕、配速或類別門檻、涵蓋度或路線涵蓋比例的數字、座標、行程代號、真實檔名、騎乘日期時間；也不含情境的時間窗、候選數、里程、預報涵蓋時段的起訖、快照的代號、Profile 或配速表的代號、使用者名稱、本機絕對路徑或金鑰。新文字中允許的數值只有：日期、規劃日期（G+n）、次數或計數（規劃次數、請求數、引用的條目數）、`doc_id`、原因代碼、規則編號、紀錄中的 US$ 金額、pytest 的通過數、commit SHA。E2 與 W-LIVE 的路線只寫公開地標的名稱（D-23）。

**充分證據要求**（沿用 v3 §6.0 的 E-1～E-8，修改如下）：
- E-1：在 subject 上執行完整的 `.venv/Scripts/python.exe -m pytest -q`，記錄摘要行；必須是 `17382 passed`，不新增 xfail 或 skip。數目不同時停止並 route 至 DA（程式凍結，數目不應改變）。另記錄 `git grep -n -E "DESIGN\.md|README\.md" -- tests src app` 的結果。
- E-2：逐條列出第 6.1 節每一項 AC 的證據與判定。
- E-3：變更表：位置、舊內容、新內容、依據（第 5.4 節的紀錄與節號）、分配的位置（第 5.2 節的哪一列）。
- E-4：用語掃描。以限定路徑的 `git grep -n -E` 掃描 `DESIGN.md`、`README.md` 全文。詞表是 v3 E-4 的詞再加 `P90`、`百分位`、`警特報`、`Google`、`驗證`、`live`、`改善`、`使模型`、`因果`、`PASS`、`FAIL`、`AB-9`、`eta_safe`、`eta_typ`、`引用`、`出處`。每一筆命中都要分類（既有且正確／新增且符合規則／已修正）。
- E-5：範圍。`git diff --name-only <BASE> <subject>` 只含 `DESIGN.md`、`README.md` 與該 worklog；每個 hunk 都對到第 5.2 節的一列；保留區塊以 SHA-256 前後比對；12 行指令字串與 `worklog/20261205-ab12-b4.md` 第 4 節、`worklog/issue-93.md` 第 6 節逐字相同（逐行列出比對結果）。
- E-6：私有資料與憑證。`git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' | wc -l` 是 0。以 `git diff -U0 <BASE> <subject> -- DESIGN.md README.md` 的新增行掃描：座標樣式（兩個帶四位以上小數的數字並列）、時刻樣式（`\b[0-2]?\d:[0-5]\d\b`，每一筆命中分類）、`C:/Users`、`data/private`、`live2-data`、`cwa-probe-raw`、`evidence/live`、`user-01`、`LIVE2-PROFILE`、`SN-[0-9a-f]{6,}`、`sk-ant-`、`CWA-`。
- E-7：對 H-3、H-2、H-1 作 self-verification（`decision-20261117-high-risk-categories.md` 第 5 節）。
- E-8：沒有 LLM 呼叫、沒有支出、沒有網路、沒有讀 repo 外的路徑。
- E-9（新增）：**程式凍結**。`git diff --quiet 058b19e <subject> -- src app tests pyproject.toml .streamlit` exit 0；`git diff --name-only <BASE> <subject> -- experiments` 為空。HR-12 的 `git diff --quiet 058b19e 12b30ad -- src app tests pyproject.toml .streamlit` exit 0。
- E-10（新增）：**舊標記掃描**。`git grep -n -E "9fefbb7|17377|2bc3ada|現況（2026-12-0" -- DESIGN.md README.md` 的每一筆命中判定為「已更新為 B4」「B3 的歷史歸屬（DD-DOC31-3，已標明）」或「歷史區塊」；另掃描「沒有任何一項是 PASS」「`citations` 都是空」「W-LIVE-2」，每一筆判定為「已更新」或「B3 上的紀錄（已標明）」。

規格沒有寫的事依治理 §2.4 route 至 Design Authority，不自行補上。

### 6.1 DOC-14 `DESIGN.md` 與 `README.md` 以 B4 同步（TI-J-DOC、TI-KB11-DOC）

| 欄位 | 內容 |
| --- | --- |
| 範圍 | 第 5.2 節的全部位置：(1) 兩份文件的現況以 B4 的單一標記同步（DD-DOC31-1～4）。(2) §3、§8 對照表的表頭與 B4 上的 `git grep` 核對。(3) §7 的 DD-KB-7 v1.1（RS-DOC31-4）。(4) §9.7（含支出 RS-DOC31-3、OC-1 句 RS-DOC31-7）。(5) §10 與 README 的 HR-11、HR-12（TI-LIVE2-SUPERSEDED）。(6) §11 的 W-LIVE-3、W-LIVE-4（RS-DOC31-1、2、3，V-2）。(7) §12 的 E2 重現（RS-DOC31-8）、TI-CONF-CITE-DISPLAY 列、V-1、V-5；Conclusion 的 Contribution 4、V-3、第 1890 行附近的句子。(8) README 的「目前狀態」「結果摘要」（含 V-4）與其餘因 W-LIVE-3／4 過時的句子。(9) Change Log 表尾一列。(10) DD-DOC31-4 的全文一致性檢查 |
| 檔 | `DESIGN.md`；`README.md`；`docs/governance/records/worklog/issue-<n>.md` |
| AC | (1) 範圍的每一項都已處理，worklog 的變更表逐項列出（E-3）。(2) **單一基線**：兩份文件的現況陳述都使用「現況（<`058b19e` 的 commit 日期>，程式基線 `058b19e`）」；E-10 的每一筆命中都已分類，沒有與 §9.7、§11 矛盾的陳述；README 與 DESIGN 的現況彼此一致。(3) **對照**：§3、§8 對照表引用的每個函式與類別在 `058b19e` 上以 `git grep` 存在，結果記在 worklog；表頭寫 B4 與本 worklog。(4) §7 含 DD-KB-7 v1.1 與 RS-DOC31-4 的依據 record，沒有效果的陳述。(5) **How to Run**：HR-11（v3.1）的不重跑條件成立（E-5 的逐字比對、E-9）；README 與 §10 引用 W-AB12-B4；pytest 的數字是 `17382 passed`。HR-12（v3.1）的條件成立並記錄；W-LIVE-2 只作為 B3 上的紀錄出現。(6) **Results**：§11 的 W-LIVE-3、W-LIVE-4 含 RS-DOC31-1、RS-DOC31-2 的全部必要元素，只用其中列出的紀錄；含 V-2 逐字；情境的設計目的與「與 W-LIVE-3 逐字相同」都寫出；S-F1 沒有出處的事實與 G-1 的說明都寫出；支出依 RS-DOC31-3。(7) **限制**：§12 含 V-1、V-5 逐字；Future Work 含 V-3 逐字；README 含 V-4 逐字，且其他提到 W-LIVE-4 Planner 說明的句子含規定的子字串。(8) RS-DOC31-7 的句子取代舊的 OC-1 句；全文沒有任何 AB 或 OC-1 的 PASS／FAIL。(9) 保留區塊位元相同（E-5）。(10) 第 6.0 節的寫法與隱私：E-4、E-6 的每一筆命中都已分類，沒有違反。(11) 程式凍結（E-9）；`git diff --name-only` 只含三個檔（E-5）。(12) 全套 pytest `17382 passed`（E-1）；私有檔計數 0（E-6） |
| 驗證 | Executor：E-1～E-10，結果記在 worklog。Orchestrator（不是 audit）：在 subject 的全新 worktree 執行完整 pytest 與私有檔計數，作為派工者證據交 Reviewer；依 orch-default §6 核對 fast path |
| 依賴 | 無（G-RB 已採用 B4；W-LIVE-3、W-LIVE-4、W-AB12-B4 的 audit 都已 closure；SPEC-KB v1.1 已 phase accept）。可以立即派工 |
| 高風險類別 | **H-3**（實際執行與狀態的陳述、`citations` 的如實記錄、情境設計目的的揭露、Snapshot Mode 的標示、不宣稱因果）、**H-2**（隱私說明、不得出現由配速導出的值）、**H-1**（憑證的說明，HR-15）。H-4 不涉及（不修改任何判定的程式）。所以 independent audit 是必要的（Bindings 第 5 節）；worklog 不得寫成「依 policy 未要求 audit」 |
| Reviewer | **agy（預設）**：evidence 全部在 repo 內、已追蹤，agy 為該次 audit 建立的 worktree（只含追蹤中的檔）讀得到。呼叫形式依 Bindings 第 3.3 節（stdin pack、`--input-format text`）；派工前比對 `agy --version` 與 `binding-verification.md` 最後一個通過的列，不同時先重新 probe（TI-AGY-VERSION）。agy 只執行有針對性的核對指令（`git diff`、`git grep`、SHA-256、計數），不執行完整 pytest；完整 pytest 用 Orchestrator 的派工者證據。agy 不可用、binding 不成立或 sandbox 讀不到所需的檔時，**立即**改用 Claude 的 Reviewer path（`gov-primary-reviewer`，fresh context；R-PR），原 mapping、替代 mapping 與理由由 Orchestrator 記入 worklog 與 run record；model diversity 的狀態依 Bindings 第 3.3、5 節記錄。Record：`docs/governance/records/audit/issue-<n>-c1-r1.md`，**同時是 SPEC-DOC v3.1 的 SIA**（第 3 節） |
| Pack 內明列的可讀範圍（R1b 的建議；行號依 `eed4360`，以節標題為準） | subject 與 BASE 的 `DESIGN.md`、`README.md` 全文；`docs/governance/records/worklog/issue-<n>.md` 全文；本檔全文；`derivation-spec-doc-v3.md` 第 5～8 節（第 54～231 行）；`decision-20261205-spec-doc-v3-phase-acceptance.md` 全文；`decision-20261205-g-rb.md` 全文；`derivation-spec-kb-v1.1.md` 第 3、5.1、7、8、9 節；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md` 全文；`audit/issue-96-c1-r1b.md` 第 5 節（第 101 行至檔尾，SKB11-AC6 的涵蓋表）；`derivation-w-live-3.md` 第 5、6、12、17 節；`derivation-w-live-4.md` 第 5、6、12、15、17 節；`worklog/20261205-live3.md` 第 15 節（第 192 行至檔尾）；`worklog/20261205-live4.md` 第 15～27 節（第 304 行至檔尾）；`worklog/20261205-ab12-b4.md` 全文；`worklog/issue-93.md` 第 6 節；`worklog/issue-94.md` 第 5.2 節；`audit/20261205-live3-c1-r1.md`、`audit/20261205-live4-c1-r1.md`、`audit/20261205-ab12-b4-c1-r1.md` 全文；`experiments/cwa_probe/results/probe-20261205-live3.json`、`probe-20261205-live4.json`；`decision-20261205-oc1-judgement.md` 第 3、4.2 節；`outcome-contract.md` 的 AB-1～AB-13；SDOC31-AC9 需要時，各 derivation 的「分配到的 acceptance boundary 部分」與各自的 phase acceptance 或 closure record；`src/`、`app/` 只以 `git grep` 核對對照表的函式，`src/moto_copilot/planner/llm/explain_kb.py` 可以讀（RS-DOC31-4）。**不得**讀 `data/`、`.env`、repo 外的任何路徑 |
| 時程 | 派工 12/6 起（條件成立即開始）；執行 ≤ 12/9；R1 兼 SIA ≤ 12/11；DA phase acceptance ≤ 12/13 |

## 7. 分配到的 acceptance boundary 部分

| AB | 分配給 SPEC-DOC v3.1 的部分 |
| --- | --- |
| AB-12 | **文件部分（B4）**：兩份文件依 B4 與既有紀錄的實際狀態更新；Installation、How to Run 的「實際跑過」由 W-AB12-B4（11 個指令）與 W-LIVE-4（`--config`）承載，本 Spec 只引用（HR-11、HR-12 v3.1）；Architecture、Flowchart、行號 Pseudocode 與 B4 實作的對照（表頭與 `git grep` 核對；Mermaid 與 Algorithm 1 不變）；Results 只寫真實執行所得（W-LIVE-3、W-LIVE-4）。**AB-12 的再判定不由本 Spec 的 phase acceptance 進行**，屬 W-OC1-JUDGE（G-RB 第 3 節第 2 項） |
| AB-13 | 本 Spec 的 pytest（`17382 passed`）、SIA closure（R1 兼 SIA）、DA phase acceptance；私有資料檢查。**另外**：本 Spec 的 SIA 依治理 §4.7 核對全部 derived Specs 與 Lightweight work items 的分配合起來涵蓋 AB-1～AB-13（SDOC31-AC9） |
| AB-1、AB-5 | 文件部分：W-LIVE-4 在 B4 上的實際執行紀錄的陳述；W-LIVE-2／3 改為 B3 上的紀錄。**不因本 Spec 記為 PASS** |
| AB-9 | 文件部分：DD-KB-7 v1.1（§7）；W-LIVE-3、W-LIVE-4 的出處紀錄（§11）；V-5；TI-KB-DEPTH 的揭露。**不因本 Spec 記為 PASS** |
| AB-4 | 文件部分：保守估計的用語（含 V-1 的 `eta_safe` 不是百分位數） |
| AB-10 | 文件部分：NFR1 的出處與 fail closed（V-5、§7）、NFR2 的隱私、NFR4 的 UNKNOWN（S-F1 的規則 4）、NFR5 的資料快照標示 |
| AB-11 | 文件部分：E2 的重現以凍結 commit 為準（RS-DOC31-8） |

## 8. Spec 層級的驗收與 implementation readiness

### 8.1 Spec 層級的 AC（SIA 的核對）

- SDOC31-AC1：DOC-14 已結案，R1 已 closure。
- SDOC31-AC2：兩份文件的現況全部使用同一個 B4 標記，彼此一致，也與 §9.7、§11 及 B4 的紀錄一致；B3 的事實都以 DD-DOC31-3 標明為 B3 上的紀錄。不得有不同基線的現況並存。
- SDOC31-AC3：對照表引用的函式在 subject 上存在；§3、§3.1 的 Mermaid 與 Algorithm 1 位元相同；第 01、08、23 行的寫法照 SPEC-DOC v3（DD-KB-8、TI-CONF-DOC、D-61）。
- SDOC31-AC4：How to Run：README 與 §10 的 12 行指令字串相同，也與 W-AB12-B4、issue-93 的紀錄逐字相同；subject 程式等於 B4，所以 W-AB12-B4 的執行適用（SIA 判斷是否需要重跑：本 DA 的判斷是不需要，HR-11 v3.1）。`--config` 的列 HR-12（v3.1）的條件成立。
- SDOC31-AC5：Results 只有真實執行所得；W-LIVE-3、W-LIVE-4 的段落含第 5.4 節的必要元素，沒有第 6.0 節禁止的內容（由配速導出的值、Planner 文字、因果陳述、AB 的 PASS），也沒有寫成 E1 Lite、E2 的結果或 live 的結果。
- SDOC31-AC6：V-1～V-5、RS-DOC31-7 都逐字出現在指定的位置；第 9 節的每一個 tracked item 都有位置或寫明的處置。
- SDOC31-AC7：Conclusion 的 Contributions 與 Future Work 符合 CC-DOC3-2 與第 5.5 節。
- SDOC31-AC8：用語、隱私與憑證：在 subject 上以 E-4、E-6 的詞表掃描兩份文件全文；私有檔計數 0。
- SDOC31-AC9（治理 §4.7；AB-13）：**全部分配的涵蓋核對**。以 `audit/issue-96-c1-r1b.md` 第 5.3 節的表（SKB11-AC6，0 缺口）為起點，核對並更新以下各列：W-LIVE-3（B3，AB-1、AB-5、AB-9 的實際執行，audit closure）；W-LIVE-4（B4，AB-1、AB-5、AB-9 的實際執行，原為 TBD，audit closure 事件 462）；W-AB12-B4（B4，AB-12 的 11 個指令，audit closure 事件 461）；SPEC-KB v1.1（phase acceptance-2，事件 456）；SPEC-DOC v3（phase-accepted）；SPEC-DOC v3.1（本 SIA）。derived Specs 共 20 份（R1b 表中的 19 份＋SPEC-DOC v3.1），SPEC-ACQ 沒有 derive（D-61 放掉並揭露）。核對三件事：每一項 AB 的每一個部分都有分配的 owner；沒有 AB 的部分落在所有分配之外；BLOCKED、NOT RUN 或放掉的部分都有揭露的位置。表格與結論寫在 R1 兼 SIA record。**這不是 AB 的判定**（屬 W-OC1-JUDGE）；發現缺口是 blocking finding。
- SDOC31-AC10：release gate 的部分：subject 上完整 pytest `17382 passed`（Executor 與 Orchestrator 的派工者證據），私有資料檢查通過，程式等於 B4。

### 8.2 已知不在本 Spec 涵蓋內、SIA 不得記為已涵蓋

SPEC-DOC v3 §8.2 的全部項目（TI-DOC-SPEC-1、root `CLAUDE.md` 的 Commands、NV-DOC-EXT、#44 C-1、NV-PY、Mermaid 在 GitHub 上的顯示、知識庫深度是否足夠、Final PPT／Video／截圖、GitHub Issues 的狀態、push 與發布）；R-C 的修正；W-LIVE-4 以外的真實資料與真實 API 在產品中的表現；引用行為的一般性（V-5）；(b) 的實際支出與 PlanResult（NOT VERIFIED）；實際帳單；AB-1～AB-13 與 OC-1 的判定；最終合併 commit 上的 release gate（G-RB 第 3 節第 3 項，Orchestrator）。

### 8.3 Implementation readiness

所需的依據都已 commit（G-RB `decision-20261205-g-rb.md`、W-LIVE-3／4 與 W-AB12-B4 的 worklog 與 audit、SPEC-KB v1.1 的 phase acceptance-2）。本檔 commit 後即可建立 Issue 並派工。

## 9. Tracked items 的歸屬

| 項目 | 來源 | 歸屬／處置 |
| --- | --- | --- |
| TI-J-DOC | `decision-20261205-ti-j-rb.md` §7；`decision-20261205-g-rb.md` §3 第 1 項；`derivation-w-live-3.md` §14.1 | DOC-14 |
| TI-KB11-DOC | `derivation-spec-kb-v1.1.md` §9；phase acceptance-2 §5 第 3 項 | DOC-14（RS-DOC31-4、現況標記） |
| TI-L3-SCENARIO-DISCLOSE | `derivation-w-live-3.md` §17；`derivation-w-live-4.md` §17 | DOC-14（RS-DOC31-1 第 4 項、RS-DOC31-2 第 2 項、V-5） |
| TI-LIVE2-SUPERSEDED | `derivation-w-live-2.md` §5.3；`decision-20261205-ti-j-rb.md` §10；G-RB §6 | DOC-14（HR-12 v3.1、RS-DOC31-1 第 5 項） |
| R-C | G-RB §2.3 | DOC-14（V-1～V-4）；產品不修改 |
| TI-CONF-CITE-DISPLAY | `derivation-spec-conf.md` | DOC-14（§12 那一列加入 W-LIVE-3／4） |
| RS-DOC3-2（E2 重現） | SPEC-DOC v3 | DOC-14（RS-DOC31-8） |
| AB-13 的全部分配涵蓋核對 | 治理 §4.7；`derivation-spec-kb-v1.1.md` §3 | DOC-14 的 R1 兼 SIA（SDOC31-AC9） |
| TI-KB-DEPTH（D-53） | — | acceptor（向老師確認）；文件照舊揭露 |
| R1-93-01 | SPEC-DOC v3 PA §5 | 派工內容附 Issue 原文並寫明不需呼叫 `gh`（第 6.0 節） |
| R1-94-01、R1-94-02、O-1 | SPEC-DOC v3 PA §5 | accept-as-is；不在本 Spec |
| TI-WLIVE-WORDING（R-A、R-B） | G-RB §2.1、§2.2 | DA；與本 Spec 無關（沒有新的 W-LIVE） |
| TI-AGY-VERSION | `derivation-w-live-4.md` §17 | Orchestrator（DOC-14 的 R1 派工前） |
| W-OC1-JUDGE | G-RB §3 第 2 項 | DA，在本 Spec 的 phase acceptance 之後；≤ 12/15 |
| Release gate、RB-1／RB-2 | G-RB §3 第 3、4 項 | Orchestrator（紀錄）；acceptor |

## 10. 需要 acceptor 或其他 authority 的事項

- **給 acceptor 的問題：沒有。** 本 derivation 不需要支出（RB-4）、網路、憑證、私有資料的授權（RB-7），也沒有 Bindings 變更、刪除、Must 的部分釋出或 history rewrite。
- **D-19**：沒有帶 (Recommended) 選項的待決問題。README 是否提到 W-LIVE-4 的 Planner 說明由本 DA 決定（提到，因為結果摘要必須寫出處的事實），所以 V-4 的條件句成立；這是 G-RB 第 2.3 節交給本 derivation 的寫法，不是 acceptor 的問題。
- **保留給 acceptor 的動作**照舊：push、PR #71、合併、Issue 的關閉（RB-1）；Final Handover 的繳交（RB-2）。
- acceptor 可以推翻的既有讀法照舊：R-L3-1（情境設計）、R-J2。若 acceptor 之後要求修正 R-C，那是新的契約（G-RB §2.3 第 4 項）。

## 11. 是否改變 accepted 語義；escalation

- **不改變 accepted 語義。** 本檔把已接受的 OC-1 AB-12、AB-13 與 G-RB 的裁決（採用 B4、R-C 只揭露）落實為文件的分配與逐字文字；HR-11、HR-12 的修改是改引用已 closure 的實際執行紀錄，不放寬「實際跑過」；不新增 requirement，不改變任何 AB（治理 §5.3 第 2 類的實作決定）。
- **Boundary**：在 OC-1 boundary 內（第 4 節）。
- **Escalation：沒有。** E-DA/D1 不成立：lane（Formal，由 AB-13 的「每份 Spec」與 SPEC-DOC 產物的變更控管決定）、張數（一個 execution unit）、HR-11 是否重跑（Bindings 第 5 節與程式凍結）、R-C 的文字（G-RB 第 2.3 節的要求）都能以紀錄裁決。E-DA/D2 不成立：本 DA 先前的決定（SPEC-DOC v3、SPEC-KB v1.1、W-LIVE-3／4 的 derivation、G-RB）沒有被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議。
- **D-65 的回復條款**照舊：DOC-14 的 R1 兼 SIA 中若有有效的 finding 推翻 G-RB 第 2 或第 3 項，route 至 DA。

## 12. 受影響的 work items、時程與 evidence

| 時點（上限；條件成立即開始） | 項目 | Owner |
| --- | --- | --- |
| 12/5～12/6 | 本檔 commit；建立 DOC-14 的 Issue；run record 記錄派工 | Orchestrator |
| ≤ 12/9 | DOC-14 執行（`gov-executor`），worklog commit | Executor；Orchestrator |
| ≤ 12/11 | 全新 worktree 的 pytest 與私有檔計數（派工者證據）；R1 兼 SIA（agy；不可用時 Claude path） | Orchestrator；Reviewer |
| ≤ 12/13 | SPEC-DOC v3.1 的 phase acceptance（引用已 closure 的 R1 兼 SIA） | DA |
| ≤ 12/15 | W-OC1-JUDGE（AB-1、5、9、12、13 的再判定與 OC-1）；release gate | DA；Orchestrator |
| 12/16 | RB-1／RB-2 | acceptor |

受影響的 evidence：`DESIGN.md`、`README.md`（被修改）；W-LIVE-2 的紀錄（改為 B3 上的歷史，evidence 不碰）；W-LIVE-3、W-LIVE-4、W-AB12-B4 的 worklog 與 audit（被引用，不修改）；SPEC-DOC v3 的 phase acceptance（AB-12 在 `4cacc83` 上的判定是歷史，再判定屬 W-OC1-JUDGE）。

## 13. 執行紀錄

- **沒有使用 Bash**（依派工；上一位 DA 的 Bash 被 harness 以長度拒絕）。只用 Read、Grep、Glob、Write。git 的結果（HEAD、各 commit 的「程式等於 B3／B4」、pytest 的數字、私有檔計數、B4 與 B3 的差異檔）都引用 run record、worklog 或 audit 中已記錄的值，**沒有獨立重算**；B4 的 commit 日期 NOT VERIFIED（DD-DOC31-2 由 Executor 取得）。
- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md`；治理本文的相關條文；`outcome-contract.md`；`decision-20261205-g-rb.md`；`decision-20261205-ti-j-rb.md`；`derivation-spec-kb-v1.1.md`；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`；`decision-20261205-oc1-judgement.md`；`derivation-spec-doc-v3.md`；`decision-20261205-spec-doc-v3-phase-acceptance.md`；`derivation-spec-doc.md`；`derivation-w-live-3.md`；`derivation-w-live-4.md`；`derivation-oc1-remaining.md`；`decision-20261127-acceptor-authorizations.md`；audit `20261205-live3-c1-r1.md`、`20261205-live4-c1-r1.md`、`20261205-ab12-b4-c1-r1.md`、`issue-96-c1-r1b.md`、`spec-SPEC-DOC-v3-c1-r1.md`；worklog `20261205-live3.md`、`20261205-live4.md`、`20261205-ab12-b4.md`；run record `run-20261127-oc1-run7.md`（事件 455～463）；`docs/ticket/` 的索引；`DESIGN.md`、`README.md`（節標題、相關段落與以 Grep 取得的行）；`tests/`、`src/moto_copilot/`（只以 Grep）；`experiments/cwa_probe/results/` 的檔名（Glob）。每一次搜尋都指定明確的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑；沒有執行程式、測試、網路或 API；沒有支出；沒有修改本檔以外的任何檔；沒有 stage、commit 或 push；沒有建立或修改 GitHub Issue；沒有派工 subagent。本檔不含由配速導出的數值、時刻、餘裕、涵蓋度數字、座標、行程代號、OS 使用者路徑或金鑰。

Decision: TI-J-DOC（含 TI-KB11-DOC）derive 為 SPEC-DOC v3.1（Formal；一張 Ticket DOC-14；單 Ticket fast path，agy R1 兼 SIA，含治理 §4.7 五個範圍與全部 20 份 derived Specs 的分配涵蓋核對，SIA 不豁免；之後 DA phase acceptance 引用已 closure 的 R1 兼 SIA，不判定任何 AB）；兩份文件以 B4 `058b19e` 的單一現況標記同步，B3 的事實標明為歷史；只改 `DESIGN.md`、`README.md` 與 worklog，程式凍結於 B4；HR-11 不重跑、引用 W-AB12-B4（`17382 passed`），HR-12 由 W-LIVE-4（`12b30ad`）承載、W-LIVE-2 改為已被取代的歷史；R-C 以 V-1（§12）、V-2（§11）、V-3（Future Work）、V-4（README）逐字揭露，引用不保證以 V-5（§12）揭露；不寫因果、不寫 AB／OC-1 的 PASS、不寫由配速導出的值；沒有 acceptor 問題；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。
