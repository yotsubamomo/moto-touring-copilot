# SPEC-DOC — cycle 1 R1 Spec Integration Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-DOC v1（`derivation-spec-doc.md` §3～§11、§14 CL-DOC-1～7，及四份 issue43～46 QDA records）→ DOC-1～DOC-4／Issues #43～#46 |
| Subject | dedicated worktree，detached HEAD `bd90a417a28eeddaeab7a875839b8ba0fefa36f7`；BASE `055246d25b824ebebb981674358c3ac33f2b025c`（SPEC-DOC derivation）；code baseline `9cc4773`。整合產物為最終 `DESIGN.md`、`README.md` |
| Audit kind | **Spec Integration Audit of SPEC-DOC, R1, cycle 1（full independent audit；not a Ticket audit）** |
| Role | `primary_reviewer`（Codex） |
| Dispatch | `docs/governance/records/run/run-20261126-oc1-run6.md` §6 **事件 40**；2026-11-27 |
| Applicable governance | Minimal Operational Governance v2.2 §2.3、§3.8、§4.2～§4.7；Bindings m7 §3.3／§5／§7（2026-11-30 前 O-6）；impl-default v2 §6／§7；orch-default v2.2 §6／§7 |
| Boundary | 只審 SPEC-DOC 分配的文件部分。不是最後一份未結 Spec，不進行 whole-OC-1 boundary closure；AB-12、AB-1 **不記 PASS**；沒有 phase acceptance、release 或實驗接受 |

## 1. Assurance 與獨立性

| Property | 本次滿足方式與證據界線 |
| --- | --- |
| Independent context | 事件 40 的 fresh Codex thread；沒有繼承任何 Executor 的對話或推理。既有 worklogs、audits、DA records 都作為待核對輸入；自行讀契約、最終文件、原始碼、git blobs／history 並執行測試。不是沿用任何 Ticket R1 的 context。 |
| Verifiable binding | Bindings m7 §3.3 指定 11/30 前依 m3 O-6；已讀 `7bc8a5a:docs/governance/project-bindings.md` §3.3 及 `binding-verification.md:39`、`:40` 的 qualification。事件 40 宣告 Codex `gpt-6.1-sol`／`high`。**本次實際 model／effort／sandbox 全程 binding：NOT VERIFIED by reviewer，pending dispatcher**；依 dispatch note，由 dispatcher 在 return 後核對 rollout、存取及本 record 雜湊並記入 run record。不讀 worktree 外 rollout，也不把事件 40 的預期 mapping 冒充完成核對。 |
| Autonomous access | 自主取得本 worktree 的原始文件、code baseline、全部四張 Ticket 的結案證據、歷史與必要合成測試；pack 是入口而非 coverage 上限。沒有讀、列出或搜尋私有路徑、憑證或其他 checkout。 |
| Self-written record | 本 record 由本 Codex reviewer 自行寫入指定 audit 路徑；沒有委派 subagent，沒有由 Executor 代寫或篩選。只新增本檔，不 stage／commit／修改其他檔。 |

**Models。** Executor 四次 assignment 的觀測依 Run 6 §6 事件 6／12（#43）、15（#44）、21（#45）、30（#46）皆為 `claude-opus-5-5`／`high`；這是 dispatcher 的 durable evidence，並非本 reviewer 取閱外部 transcript 的結果。本 reviewer 是 **Codex**；事件 40 的宣告為 `gpt-6.1-sol`／`high`，本次實際 binding 仍待 dispatcher。**no model diversity claim**（Bindings §5 不宣告 diversity 關係）。這個內容 verdict 不代替 dispatcher 的 binding gate。

## 2. Findings

**Blocking：0；non-blocking：0。** 未發現新的 integration-level defect 或需要 DA determination 的新 ambiguity。沒有重開已 closure 的 Ticket finding。

F43-R1-01（hunk 計數）與 F44-R1-01（hunk 序數）是既有 Low／non-blocking，已分別在 `worklog/issue-43.md:353` 與 `worklog/issue-44.md:374` 附加更正；本次重算 54、8 個 DESIGN hunks 相符，處置已落地。原 owner 是對應 DOC Executor，authority／轉遞者是 Orchestrator；不延長 cycle、不另作 finding。

## 3. 治理 §4.7 五個範圍的判定

| 範圍 | 結論與 evidence |
| --- | --- |
| 1. 跨 Ticket invariants | **PASS（文件整合範圍）**。DD-DOC-4 的 retained text、Algorithm 1、架構圖、§13.1～§13.5 保留；CL-DOC-4／6 只增加核准的註記／列及改寫 Plan 儲存格。DOC-2 §3／§8、DOC-3 §11／§12、DOC-1 §6／§7／§9.1／§9.2 沒有被後票覆寫。具體 bytes 比對見 §6。 |
| 2. Spec-level AC coverage | **SDOC-AC1～AC8 的判定見 §5**；對 §7 的 AB-12、AB-4、AB-10、AB-1、AB-13 子範圍逐項映射見 §9。不以四張 Ticket PASS 自動推導整合 PASS。 |
| 3. 整合行為 | **PASS（mock-only／文件與本機入口範圍）**。README 摘要與 DESIGN §9.7 一致，§10 與 HR-10 七個 README commands 逐字對應；表單缺油量、確定性候選時間、規則 5 範圍、尚無折返輸入入口的說明沒有跨節矛盾。Flowchart 與 Algorithm 1 分支一致；原始碼與合成整合測試支持對照。health 不能證明正式入口能規劃，未作此推論。 |
| 4. 最終 subject coverage | HEAD 精確相符；`git diff --quiet 0a2118f..HEAD -- DESIGN.md README.md` exit 0。完整兩輪 pytest、CLI、全文 wording／privacy scans、保留區塊 hashes、README commands／links 在本次 HEAD 核對；四張票的已審區塊與最終 subject 的差異有逐區段比對，見 §4～§7。 |
| 5. Traceability 與 boundary | **PASS（SPEC-DOC 的 allocation consistency）**。OC-1 §2.1(6)、AB-12 → derivation §7／§8 → 四張 Issue 的 AC → implementation／audit／worklog／DA record 鏈完整。與 first-run allocation 及九份 phase acceptances 的文件缺口承接相容；未取代它們的程式／介面驗證。SPEC-DOC 不是最後未結 Spec，whole-boundary 合併覆蓋檢查未到期，不作已完成主張。 |

## 4. 四張 Ticket 的結案與 hand-overs（SDOC-AC1）

依 Run 6 §8.1 的 P1～P9，逐張對照原始 audit、DA record、P8 worklog 附加及 git history，而非只採信 frontier 的「結案」。

| Ticket | 最終 implementation／有效 R1 | P6 decision／P8 附加 | 核對結果 |
| --- | --- | --- | --- |
| #43 DOC-1 | `b1249e9`；`audit/issue-43-c1-r1.md`，PASS | `decision-20261126-issue43-qda.md`；`b65434f` 的 worklog §12 | P1 無依賴；P2 引用鏈有效；P3 有 self-verification／gates；P4／5 R1 closure、Low finding 已更正；P6 CL-DOC-1～3；P7 舊 subject 後的相關文檔 delta 由後票與本 SIA 覆蓋；P8 已更新；P9 本次整合核對。 |
| #44 DOC-2 | `b52525c`；`audit/issue-44-c1-r1.md`，PASS | `decision-20261126-issue44-qda.md`；`c80dc9a` 的 worklog §14 | P1 #43 已結；P2～P8 有效；Low finding 更正，RS44-01／02 經 CL-DOC-4 交 #45，C-4 經 CL-DOC-5；P9 在本次核對。 |
| #45 DOC-3 | `222911e`；`audit/issue-45-c1-r1.md`，PASS | `decision-20261127-issue45-qda.md`；`e20d7e0` 的 worklog §12 | P1 #43 已結；P2～P8 有效；RS45-01／02 經 CL-DOC-6 交 #46，無 finding／無 R2 要求；P9 在本次核對。 |
| #46 DOC-4 | `0a2118f`；`audit/issue-46-c1-r1.md`，PASS | `decision-20261127-issue46-qda.md`；`1423ac4` 的 worklog §12 | P1 #43～45 已結；P2～P8 有效；RS46-01 經 CL-DOC-7 裁決；先前未寫 record 的 Codex／agy 嘗試不算 audit；P9 在本次核對。 |

四份有效 R1 的 git blob SHA-256（自行重算，皆與結案鏈相符）：

| Record | SHA-256 |
| --- | --- |
| issue-43-c1-r1.md | `3ab562c9520eb6dee222449f5da8e606b64d853a31eff4d522c2ddfdc830aacc` |
| issue-44-c1-r1.md | `ed3599658fd8f8d79ffa01a5f69705af92fb7f524a0d3b8dea6bc3f14737c009` |
| issue-45-c1-r1.md | `b97729840bf26422b1c0d362cff6e6c11eb0ac0415ba801eeabada66e07b609e` |
| issue-46-c1-r1.md | `92ecc359174626a5ae45005a9fb999019bee8c59f7cc380e83d0bd2c3ccd4465` |

以 `055246d:derivation-spec-doc.md` 的 §6.0＋各 Ticket 節＋Issue 的原始引用行重建 body，四份 UTF-8 SHA-256 分別為 dispatch／Run 6 §4 所列 `d03eaa13…f45c`、`475241be…79ee`、`4a037a77…a4d2`、`2c2db5e2…0706`。#46 包含建議順序段。引用末行「第 4 節」的轉錄錯誤已由事件 10 明載實際為第 5 節；#45 不加註依事件 23 的 acceptor 指示，clarifications 由 §14 與派工 pack 承載。這只核對 supplied bodies／本機 records，GitHub live 狀態仍 NOT VERIFIED。

### 4.1 DA 指向本 SIA 的四項要求

| Requirement | 最終 subject 的核對與結果 |
| --- | --- |
| **R-43-SIA-1** | **PASS**。DESIGN:1117／1176 的節首標示自 DOC-1 後未被刪改；§9.3／§9.4 內日期性狀態按 CL-DOC-1 作歷史讀取，沒有把「仍依 v0.2」當現況。全文 E-4 第三類 0，README 舊四筆正面說法已刪。TI-DOC-CODE-1 **未涵蓋／未結束**。 |
| **R-44-SIA-1** | **PASS**。DESIGN:314 仍有原「沒有提供時 Planner 追問」，緊接 CL-DOC-4 註記，說明缺油量由表單擋下且不以滿油替代；去註記後原行相同。:345 的 Plan 列符合 Algorithm 1 第 05／08 行及 :354；:174～193 的 D/K/R/OUT 與 ④⑥⑦⑧ 雙識別同列，符合 CL-DOC-5。 |
| **R-45-SIA-1** | **PASS**。DESIGN:280／298／559 保留原句並緊接核准註記，來源明示；:1321 是 §9.7 第二表唯一新增列（15→16），舊列 bytes 不變。R-32-DOC-1／2 的樣式邊界在 :298 與 :1442～1444 共同呈現，沒有宣稱所有數字都已驗證。**W-TGPX-TURN 尚未實作、未涵蓋**；owner DA，改 B2／真實檔案需 acceptor。 |
| **R-46-SIA-1** | **PASS（CL-DOC-7 的檔案核對）**。README:26／103 兩個 external Markdown URL 與 BASE byte-identical，沒有新增外部 URL；10 個 repo 內 Markdown links 都對到 tracked file／tracked directory，README 無 anchor，§10 無 Markdown link。外部可用性／內容 **NOT VERIFIED（NV-DOC-EXT，acceptor）**；未發外部請求。 |

其他跨 Ticket 交接：

- R-43-DOC2-1／2、R-43-DOC3-1／2：worklog #44 §8.5／§14、#45 §8.5／§12 有分類與歷史讀法，最終 §3／§8／§12 以 §9.7 為現況；沒有改歷史計畫。
- R-43-DOC4-1～3：README:5～7／13～17／86 的單一 Planner、保守估計、自訂天氣提醒、模擬與不能規劃，修掉舊四筆；#46 §8.6 第三類 0；README 使用文件連結＋文字章節指向，未假造 §9.7 的 GitHub anchor。
- R-44-DOC3-1～4：DESIGN:314／345 兩處已落地，#45 worklog 的變更表逐字列舊／新內容，Change Log:1514 記錄，§12:1463 的油量欄位敘述相容。R-44-DOC4-1：README:5／DESIGN:345 明說候選由程式決定，沒有反向說法。
- R-45-DOC4-1～5：四處變更、原句保留、來源、單列新增、#46 worklog §7.3 與 Change Log:1515 齊全；README:86 不把 CLI 或介面折返輸入寫成可用。沒有把 W-TGPX-TURN 的文件註記算成它的實作。

## 5. SDOC-AC1～AC8

| AC | 判定 | 本次 evidence／界線 |
| --- | --- | --- |
| SDOC-AC1 | **PASS** | §4 的 P1～P9 原始 record／history 核對；不把 Ticket 結案當 Spec phase acceptance。 |
| SDOC-AC2 | **PASS（文件真實性）** | 抽查 §5.1；DESIGN §9.7 第一表 28 列包含 derivation §4.1 全部 16 列，另含 Profile／詞彙表檔、正式設定；第二表有缺項、owner 與 FR/NFR。ST-1 合成限定、ST-2 scripted 模擬、ST-3／4／5／6 區分成立；ST-7 僅規則字面／技術 gate，ST-8 未冒充產品或實驗完成。 |
| SDOC-AC3 | **PASS（HR-10 record＋本機抽驗）** | README 七個 shell commands 都逐字存在於 #46 worklog §8.1 HR-10 與 DESIGN §10，沒有未跑指令成為 README 步驟；fresh checkout SHA、autocrlf、fresh venv、pip exit／版本／快取與連線界線、pytest、CLI、health、停止及移除都有紀錄。本次不重跑 pip／venv；自身 localhost spot-check 見 §7。 |
| SDOC-AC4 | **PASS（內容／程式對照）** | 架構對照 16 列含所有 ①～⑧、PL、VA、T0～T4、PM、D/K/R/OUT；Algorithm 映射展開恰為 01～26（09～15 合併列），無缺號；Flowchart 分支見 §5.2；兩個原 fenced blocks 各自與 BASE byte-identical。原圖視覺與 GitHub renderer 未驗證。 |
| SDOC-AC5 | **PASS** | 自行 `git grep -n -E` 全文掃描及逐詞 occurrence 計數：158 行／212 次；逐行分類見附錄。WD-1～6 見 §8，未分類 0、第三類 0、正面違規 0。 |
| SDOC-AC6 | **PASS（E-6 的指定掃描範圍）** | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key'` 只計數，0；新增行及兩文件全文的座標對／私有絕對路徑／金鑰樣式 0；舊 `data/private` 字面只在 retained 歷史，不是檔案內容。未宣稱真實資料的隱私效果已驗證。 |
| SDOC-AC7 | **PASS** | §6 的保留文字／跨票 bytes／FM-6／禁止路徑與 git log 核對；完整 pytest 兩輪各 10542 passed，結果見 §7。binding-verification.md 是 dispatcher 的治理證據 delta，沒有產品變更；不把這個既知紀錄 delta 誤作功能修改。 |
| SDOC-AC8 | **PASS（分配的文件部分）** | §9.1 的每項納入位置；延後／結束項目依 §9.2 保留界線。文件同步不關閉對應實作 gap。 |

### 5.1 現況抽查：直接追到 DD-DOC-2 source

| 最終陳述 | 自主核對來源與結果 |
| --- | --- |
| README:13～16／DESIGN:5～7、1292～1301：mock-only、正式入口不能規劃 | `app/main.py:16` 建 ProductBackend；`app/mtc_app/backend.py:6`、COMPONENTS :47、ProductBackend 實作；`form.py:214` 傳 None。APP phase acceptance §5／§6 與 Run 6 檔首記 PA-APP-C1/C2 已解，未把舊附條件接受冒充無條件產品 PASS。 |
| DESIGN:314、980：缺出發油量由表單擋下 | `planner/run.py:585`～587 在 UNDERSTAND 之前回 FormBlocked；`planner/form.py:180`、231；SPEC-001 4.2、PLN FM-2。原定義與註記的機制區別符合 CL-DOC-4。 |
| README:5／DESIGN:345、983：候選每 15 分鐘確定性產生 | `planner/evaluate.py:361`～374，候選到 deadline 之前；:751 逐候選評估；PLN EV-5，Algorithm L05。 |
| DESIGN:181、986、1294：第 08 行尚未實作、由呼叫者注入 | `planner/run.py:333`～347 的 PlanContext 與 :534～539 的注入；PLN derivation 分階段決定及 phase acceptance §5／§6。沒有 ACQUIRE 或真實工具取得的完成宣稱。 |
| DESIGN:995、1296：EXPLAIN 介面有、citations 尚無 | `planner/assemble.py:674`～708：模板 gate、至多一次 explain、`citations: []`；G-KB／W-PLN-KB 保留未實作／BLOCKED。 |
| DESIGN:280、559、1321／README:86：沒有折返輸入入口 | 基線 tracked `__main__.py` 只有 contracts／ingest；PlanForm :171 有欄位、routing/target_gpx.py:116／127 接受參數，app form :214 固定 None。R-45 的文件註記吻合程式；沒有執行 GPX。 |
| DESIGN:412／1280、657／1283：v0.3、停等與配速 | B1／R1 phase acceptances 的分配與來源 `contracts/schemas.py`、`ingest/segments.py`、`pace/table.py`；CLI 自行四項 OK。只接受合成資料測試範圍。 |
| DESIGN:751、1303、1398：E1 凍結、正式 NOT RUN | E1 phase acceptance、W-FREEZE worklog §9／§11、tracked `FM-20261120-01.json`／analysis plan、freeze preparation §1.2；不執行任何 experiments script、不開私有 frozen tables。 |
| DESIGN:1056、1092、1305、1409：Sonnet、估計費用、C3 整體不是 PASS | PD-5 record :8、:14～26；C3 worklog §9／§11.2 :247～250 的第二 run／mock tools／US$0.257251（不是帳單）；未重新呼叫或查帳單。 |
| DESIGN:716、1412～1413、1427：G-REG／AQ-1 非 E1 | W-FREEZE §9.2／§9.3 :240～257 的 −3.7%、16 折及選項 A；閾值在試算之後、非獨立檢查的限制也保留。只核對轉錄，不重現私有數據。 |
| DESIGN:1441～1445、1463～1466：輸入保護／規則 5／真實 UI／TLS／平台限制 | issue32 QDA L1～L9、issue33 QDA R-33-DOC-1、issue42 QDA R-42-DOC-1、R1／RTE／VAL／APP phase acceptances；rule5.py 的樣式與有限邊界、form／assemble／run 路徑相容。沒有窮舉或真實效果主張。 |

§9.7 的來源列對應：contracts→1280、ingest→1281/1282、pace→1283、routing→1284、routes→1285/1286、sources→1287/1288、validator→1289/1290、plan→1291、planner→1292～1295、kb→1296/1297、app→1299～1302、E1→1303、E2→1304、C3→1305、PD-5→1306、AB→1307。所有 derivation §4.1 列均有位置；Rider Profile 檔→1298，正式設定→1301。

### 5.2 Algorithm、Flowchart 與 tests 的對照

逐邊閱讀 DESIGN:225～258：FC／FE 是已寫定的表單／輸入保護；L01→L02→ASK／L03（Human Interaction）；L04→RERR（route exception）；L05～L06 初始化；L07～L08→L09～L15 全候選評估；L16→EFAIL；L17 found／max 2→L21，否則 L18→L19，invalid／not different→L21，合法→L20→L08；L21 空→INF，非空→L22→L23→L24；ATT／DROP 同到 L25；FAIL→OVE，PASS→L26。追問、路線錯誤、評估失敗、replanning loop、不可行報告、附加與最終規則 5、output error 分支皆在，與保留的 Algorithm 1 一致。

Code spot-check：`run.py:469`～566 的 resolver／prepare／map／evaluate／assemble，`replan.py:434`～511 的 failure／found／MAX_REPLANS／proposal 差異／騎士休息保留，`assemble.py:674`～731 的 template→explain→final gate、最後一輪不可行報告，均符合狀態表的分階段說明。沒有把 caller injection 解讀為 LLM 已在取得工具資料。

#44 worklog §6.4 的 16 項測試規格共 39 個具名 test references，逐一 AST 核對函式存在（missing 0）。另讀具體 assertions：`test_integration_pln.py:458` 的追問→CONDITIONAL→拒絕說明與空 citations，:1031 的強制 final gate 失敗；`test_planner_pln3.py:489` 的 44 候選完整評估；`test_validator_val1.py:161` 的回到起點期限與 :632 的順序不變。完整套件包含它們。monkeypatch 強制失敗只支持關卡處理，不被提升為自然資料或全稱驗證。

## 6. 範圍、SHA-256 與跨 Ticket 保留

`git log --oneline 055246d..HEAD` 與逐 commit `git diff-tree --name-only -r`：只有 `b1249e9`、`b52525c`、`222911e`、`0a2118f` 修改產品文件；其餘只動 `docs/governance/**`。四票 DESIGN hunks 分別 54、8、13、12；DOC-4 README 13 個，合計 25。後票的 CL-DOC-4／6 例外均有 DA record，沒有無來源的跨區修改。

`git diff --name-only 9cc4773..HEAD` 共 17 個檔：DESIGN、README、`docs/governance/binding-verification.md` 及 14 個 `docs/governance/records/**`。後兩者是本次 dispatch 已明列的治理證據／records；不把字面「records」誤讀為這一已知 binding evidence 不得存在。`9cc4773..055246d` 只含 SPEC-DOC derivation 與 Run 6 record。程式基線未變。

從 `git show 055246d:DESIGN.md` 與 `git show HEAD:DESIGN.md` 直接取 bytes，**不正規化換行**；fence 含 opening／closing fence、不含 closing fence 後換行。以下 BASE＝HEAD：

| Retained block | SHA-256（兩者相同） |
| --- | --- |
| Algorithm 1 fence（2973 bytes） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §3 原 Mermaid architecture fence（1613 bytes） | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` |
| §13.1～§13.5（從 §13.1 至 EOF，52417 bytes） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| §1 完整章 | `25d5c3550edde28fae047fbbdd08c9faac4739227ef4aa9bf0f86cdfce31d853` |
| §2.1（含 FR 表） | `80a945d4dea3924e1d81be6bf6866b5b3edf2e8e1ebf19e9250e592807380a8a` |
| §2.2（NFR） | `4d17d80669c639675245660eb998179182c4281951e1fe751d48267333902df7` |
| §2.4 | `39760263b9b3eea26ebb720a94ac2963bc4a5ec24c8d27881d4091fabfb35220` |
| §6.1 公式 fence | `445974e6e00e113b11308db3c1d0fec8f679cc6f4f862693f2715d3d3728f731` |
| §9.3（僅移除新節首註記與空行） | `d95b4e9ebe82a7b8e9035ffc9918a068d7204b1191b776004a1a9ca1159b0b98` |
| §9.4（同上） | `696fb2913e797dc0455205c5d7f893b029a7681ec43899677ebec3690cbc4324` |
| Future Work（含原行換行） | `04e26013f51382309e0dfca1aaa3dbb65102c190aff5edd1e80197f1755ab22b` |
| 原三段狀態（取原三行、LF join） | `aac78231af0d61913f1a1c86e55876c6514893616add419ae6d1dac8ac168df4` |
| 舊 Change Log 表列（排除四條 DOC 新列、LF join） | `7303ae404ea2ad41dbbb2f7cc8ce93599088a3e99df2adfd924ba8efaaadcaae` |

其他保留核對：

- §2.3 只更新停等寬放括號狀態；§9.1 原 15 列「範圍」cells 依序相同，新 3 列為「—」。沒有新增 Must／Should。§6.1～§6.3 設計／算式／驗收標準只增加狀態與已核准來源，預算原條文保留、僅附估計值。
- DOC-2 的 §3／§8 自 `b52525c` 至 HEAD byte-identical；DOC-1 §9.1～§9.2 及 §6～§7 自 `b1249e9` 至 HEAD 相同；DOC-3 §11～§12 自 `222911e` 至 HEAD 相同；DOC-4 §10／README 自 `0a2118f` 至 HEAD 相同。
- §4.1／§4.2、§5 移除 CL-DOC-4／6 的「2026-11-26 的現況註記」後，與 DOC-1 相同；§9.7 移除唯一 W-TGPX-TURN 新列後，與 DOC-3 相同。§4.3 Plan 列是 CL-DOC-4 授權的儲存格改寫，其他 DOC-2 文字保留。
- `git diff --quiet 9cc4773..HEAD -- src app tests experiments pyproject.toml .streamlit .gitignore docs/requirement docs/proposal docs/grill docs/ui prototype docs/spec docs/cr docs/ticket docs/figures docs/review docs/handoff CLAUDE.md AGENTS.md .claude`：**exit 0**。
- 依 freeze preparation §1.2 的表解析 16 個 FM-6 paths，逐一 `git show 9cc4773:<path>`／`HEAD:<path>`：**16／16 bytes 相同，規則 T SHA-256 全部等於該表參考值**。`ANALYSIS_PLAN.md`、`experiments/freeze/` 與 G3 等在上述空 diff 內。沒有執行 experiments 腳本或改凍結物件。
- `git diff --check 055246d..HEAD -- DESIGN.md README.md` exit 0；開始及各檢查後 tracked status clean。最後只新增本 record。

## 7. 本次實際執行的 checks

所有 commands 均在此 worktree；Python 使用 PATH 的 `python`，沒有以 `.venv/Scripts/python.exe` 啟動。環境 probe：Python **3.11.2**，executable 位於本 worktree；pytest **9.2.0**、jsonschema **4.26.0**、Streamlit **1.67.0**；`PYTEST_DEBUG_TEMPROOT` 原值解析在 worktree 內，沒有覆寫。

| Check／command | 實際結果 |
| --- | --- |
| `python -m pytest -q` | exit 0；**10542 passed in 573.65s (0:09:33)**；沒有 failed／error／skipped／xfailed。 |
| `python -m pytest -q -rxX` | exit 0；**10542 passed in 552.46s (0:09:12)**；沒有 failed／error／skipped／xfailed／xpassed，沒有額外的 xfail/xpass 摘要。 |
| `rg -n 'xfail\|skip\|skipif\|importorskip' tests/` | 11 行命中，逐筆是一般 `skip` 變數、測試名稱、註解／docstring；不是 pytest skip／xfail。 |
| `rg -n 'pytest\.(skip\|xfail\|importorskip)\|mark\.(skip\|skipif\|xfail)\|unittest\.skip' tests/` | 0 筆（rg exit 1）；沒有新增或既有 skip／xfail markers。 |
| `git grep -n -E 'DESIGN\.md\|README\.md' -- tests src app` | 命中是來源說明、UI_DESIGN 路徑、E1 plan 預期文字及 synthetic repo 的 README 路徑。閱讀 `test_e1_freeze.py` 等 context，沒有測試讀取實際 DESIGN／README 內容作 gate。 |
| `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；data contracts v0.3；`derived_segments: OK`、`route_catalog: OK`、`pace_table: OK`、`eta_output: OK`。 |
| 全文 E-4 `git grep -n -E '<契約15詞>' -- DESIGN.md README.md`＋逐詞獨立計數 | git grep exit 0、158 行；DESIGN 209 次、README 3 次（包含重疊詞），共 212 次；分類附錄。 |
| E-6 tracked paths 計數與 diff-added／全文 regex scans | 禁止追蹤計數 0；新增行座標對、`C:/Users`、`data/private`、`sk-ant-` 各 0；全文座標對／本機絕對路徑／key pattern 各 0。 |
| git rev-parse／log／diff-tree／diff／git show byte comparisons | HEAD 符合派工；結果見 §4／§6。無 git 寫入動作。 |
| README command／relative-link／external-URL 比對 | 7／7 command 字面對上 HR-10／§10；10 個內部 Markdown destinations 有 tracked 目標；2 個 external URLs 與 BASE 相同；未請求任何外部 URL。 |
| Architecture／Algorithm mapping、具名測試 AST 檢查 | 16 個架構列；01～26 全部映射；39 個 test references missing 0；讀 assertions 的範圍見 §5.2。 |

### 7.1 localhost spot-check

以 PATH Python 的 `sys.executable`、`subprocess.Popen`（Windows 隱藏視窗）、repo root、子程序 `PYTHONPATH=src` 執行下列三個 Streamlit 入口，各只啟動一次；沿用 `.streamlit/config.toml` 的 `headless=true`、`gatherUsageStats=false`、`address=localhost`。只向 localhost／127.0.0.1 發 GET：

| 啟動 | 回應 | 停止／cleanup |
| --- | --- | --- |
| `python -m streamlit run app/demo.py` | `GET /_stcore/health` HTTP 200 `ok`；`GET /` 200 | terminate／wait 後 8501 closed |
| `python -m streamlit run app/main.py` | 同上 | terminate／wait 後 8501 closed |
| `python -m streamlit run app/ui0_mock_app.py` | 同上 | immediate socket probe 曾仍連得上，未重啟；隨後 `Get-NetTCPConnection -LocalPort 8501 -State Listen` 得 **listeners: 0**。是 shutdown 後確認時點，沒有把初次 probe 當成已關閉；沒有殘留 server。 |
| `python -m http.server 8765 --bind 127.0.0.1 --directory prototype` | `GET /index.html` HTTP 200，58429 bytes；SHA-256 與本 worktree `prototype/index.html` 相同 | terminate／wait 後 8765 closed |

本 worktree 的原型 bytes 為 LF，HR-10 的 fresh autocrlf checkout 是 CRLF；兩邊的傳輸長度不同不代表檔案變更，本次只比較本次回應與同一 worktree 的 bytes。沒有用瀏覽器、沒有執行 UI 互動，沒有宣稱 health 證明頁面流程或產品真實規劃。

**執行註記。** 起初 PowerShell 的 Get-Content 預設編碼使繁中顯示錯誤，已以 UTF-8 重讀；第一次 Python stdin wording scan 因 PowerShell pipe 編碼而 regex 失敗，已設定 `$OutputEncoding`／UTF-8 重跑成功。初次合併 alternation 的 Python occurrence 計數不計重疊字，正式數字改為逐詞獨立計數（212）。沒有以這些失敗／不完整 probe 作驗證結論。

## 8. H-1／H-2／H-3 與 WD-1～WD-6

- **H-1／WD-6**：新增文字、全文與紀錄沒有憑證值；key 字樣只描述未追蹤 `.env`、由專題負責人填入。未讀／測／列任何憑證路徑；除指定 pytest 的既有合成測試外，沒有自行建立 Anthropic client、AnthropicTransport、SpendAuthorization 或 ValhallaClient，也沒有執行真實 API／LLM 呼叫或產生支出。程式／端點／額度控制未改，其真實行為不在本 audit 覆蓋；不是以文件掃描取代付費路徑驗證。
- **H-2／WD-2／WD-3／WD-6**：全文隱私文字採 NFR2「不進版控／不送第三方／送給 LLM 的只有…」，沒有 only-on-user-machine、只在記憶體或不寫磁碟的承諾；DESIGN:1685 的「只留在版控外」是 retained 歷史對版控的描述。README:92／DESIGN:1441 明說樣式比對有漏擋與誤擋，沒有私人位置絕對保證。技術彙總只與已追蹤來源核對，不讀原始私有資料或重新計算；沒有新增 sentinel。
- **H-3／WD-1**：ETA_safe 不稱 percentile／P90，≥70% 不等於官方警特報、Google 優越性只有否定／Won’t／歷史，折返與 200 m 等啟發式沒有被寫成已驗證。正式 E1／E2 保持 NOT RUN，技術檢查／C3 mock tools／合成 tests 各自限縮，沒有任何 AB、OC-1 或產品完成宣稱。§11「過關條件事前寫定」是正式檢查前的時序；同表 G-REG 明說門檻在試算之後、非獨立檢查，未隱匿方法探索。
- **WD-4**：README:14／86 與 DESIGN:6／1299／1355 的模擬、合成、scripted Planner、不是實際執行與不是 LLM 表現都存在；沒有新增截圖。
- **WD-5**：README 移除 Proposal 圖的嵌入，指向 DESIGN 的 MVP 架構；DESIGN:159 仍明示五 Agent 圖不代表 MVP。
- H-4 的判定程式未變，沒有新增未標示的 H-4 實作範圍；本次不以文件同步宣告安全規則在真實資料上的正確性。

## 9. Allocation 與 tracked items

### 9.1 §9 每項「納入」的最終位置（SDOC-AC8）

| 納入項目 | 最終位置與核對 |
| --- | --- |
| TI-APP-DOC-1 | README 全文、DESIGN §9.1:1040、§9.2:1108、§10、§12:1441/1463/1464；HT-1～3 與模擬界線都在。 |
| R-42-DOC-1 | DESIGN:1463／1464；CL-APP-18 第 1 點限示範，正式入口前由 W-APP-CONF 消除，焦點回頁首是 Streamlit 行為。 |
| TI-PLN-DOC-1（DESIGN 部分） | :1035～1038、1056、1441、1443、1456／1457；主程式／plan／sources／PD-5 及已知行為都有位置；SPEC-001 部分仍延後。 |
| TI-PLN-SB6-1（文件部分） | :1441 的完整限制清單與期末報告限制；介面既有部分結束不等於 E2 題目已檢查。 |
| R-32-DOC-1 | :298 的現況註記＋:1442；ASCII 數、單位、道路、中文數字邊界與「不表示所有數字已驗證」。 |
| R-32-DOC-2 | :1443；L6、道路名不能安全顯示時不列主要道路、站名不合格以 checkpoint 指名；§4.2 指向限制。 |
| R-32-DOC-3（文件部分） | :1442／1444；L8／L9 及有限論證；rule5.py 模組說明未涵蓋。 |
| R-33-DOC-1 | :1441；含不寫號、括號／標點、黏連／括號路徑、描述地點、ASCII 邊界；例子非被禁止的「合成路十字口三號」。 |
| TI-RTE-DOC-1（DESIGN 部分） | :402、1033、1435／1436；FP-2～5、FP-7 與曲率限制；SPEC-001／模組說明仍延後。 |
| TI-RTE-DOC-2（DESIGN 部分） | :1445；CL-RTE-2 的 sparse tracks、短方向、斜交、反向取樣等限制，沒有無條件 95%／反向不變保證。 |
| RV-3、RV-4 | :527 的 target_gpx hash／DD-R1-1；:569、695 的 category_scheme 格式／CL-B1-4。 |
| RV-6～RV-14、TI-C14-5、TI-C15-1、TI-C16-2（DESIGN 部分） | §5:412/426/483/531～559，§9.1:1032/1044、§9.3:1117、§9.7；v0.3、ASCII IDs、快照／重用／取位／GPX 分界、圖磚最後修改日期等細節有來源；RV-6 歷史段依 CL-DOC-1。 |
| C-8-2、C-8-4、C-9-4、C-10-6、C-11-4（文件部分） | §5、§6.1:657、§9.1:1031/1034/1037/1044、§9.7；停等、配速、ETA、規則 3 範圍明說合成實作。 |
| issue9 QDA1 第 4 項 | :1440；重建不辨識內容重複，殘餘交 G-ING，未寫成有去重複。 |
| TI-C2R1F3-1 | :1465；SSL_CERT_FILE／DIR 可影響 trust roots，OPENSSL_CONF NOT VERIFIED。 |
| NV-PY（各 Spec） | README:32、DESIGN:1054/1334/1466；只確認 Windows／Git Bash／Python 3.11.2，其他未驗證。 |
| RV-E1-1～RV-E1-3 | :751/761/787、1042、1388；分析計畫／凍結／公開重現界線與授權執行小節。 |
| C-19-5 | :1383／1388；E1 指令明列 PYTHONPATH=src。 |
| C-R2-22-01 | :1432；只 fsync 暫存檔，不宣稱 crash durability。 |
| E1 freeze preparation 三項 | :447/751/787、1430／1431／1427、1412／1413；landmarks null、不進 git、G-REG／AQ-1 非 E1 的限制都在。 |
| INV-T | :1444；論證＋有限集合，不稱窮舉或已證明全 PASS。 |
| SPEC-VAL 已知行為 | :1456～1458；折線長度、起點油量、極小 reserve 在產品路徑是 evaluation_failed。 |
| NV-PLN-DOC（本 Spec 部分） | SDOC-AC2／3 的現況對照與實際 steps evidence；SPEC-001 文字不因此涵蓋。 |
| C3 狀態 | :1056/1092/1305/1409；LLM 半部歷史執行、估計費用、整體不是 PASS。 |
| PD-5 同步 | :1054／1056／1306、README:99；Sonnet 5.5，不含新支出授權。 |
| 課程 ①～⑩／AF-4 | :195～208 有十列對照；原圖不在本 worktree，獨立視覺核對仍 NOT VERIFIED，未擴張 Must。 |
| A-6／WD-4 | README:14/86、DESIGN:6/1299/1355；示範不等於實際執行。 |
| UI0 C-2／C-3 的文字條件 | DESIGN §5 與 README:90～93，全文 wording／privacy scan；沒有本機存留承諾或敏感新增值。 |

### 9.2 分配到的 AB 子範圍

| AB | SPEC-DOC §7 與 OC-1／先前 Specs 的一致性 |
| --- | --- |
| AB-12 | SDOC-AC2/3/4/5/8 涵蓋此刻文件、steps、對照、Results／Limitations。first-run §4／§6 G-DOC 及 B1／UI0／R1／E1／RTE／CON／VAL／PLN／APP 的 phase acceptances 都把這部分留給文件工作；沒有重複接受程式行為。**再同步／Contributions／SPEC-001／正式實驗不含，AB-12 不記 PASS**。 |
| AB-4 | SDOC-AC2/5 的文件用語；B1 的計算、PLN 的接線、APP 的卡片／介面是不同子範圍。沒有造成歧義的重疊。 |
| AB-10 | SDOC-AC5/6 與 §9.7／README 的 NFR2／4／5 文件陳述；不接受真實資料外送或實際 UI 效果。 |
| AB-1 | SDOC-AC3／README 只提供可重現示範步驟；APP 的合成接線與本次 health 都不是真實 ①～⑧ 執行。**AB-1 BLOCKED，不記 PASS**。 |
| AB-13 | 本次 pytest／E-6／SIA 內容核對；dispatcher binding 與 DA phase acceptance 仍按順序由相應 authority 完成。本 record 不自我宣告 DA acceptance 或全 repo release gate。 |

不分配的 AB-2/3/5/6/7/8/9/11 沒有藉文件同步改變。W-PLN-LIVE、W-VAL-R3、W-CON-WX、G-SRC、G-KB、W-PLN-RREQ、G-ING、W-APP-CONF、W-DOC-FINAL、G-E2 等仍 open／BLOCKED，故 whole-boundary check 不到期。

## 10. Concerns、未涵蓋與 NOT VERIFIED 的 owner／required authority

### 10.1 四張 Ticket 的 concerns 承接

| 來源 | 本次 disposition | Owner／required authority |
| --- | --- | --- |
| #43 C-1/C-4/C-6/C-8；#44 C-4 | 已由 CL-DOC-1／3／5 裁決；歷史讀法、範圍欄與共列在最終 subject 仍成立，無新動作。 | DA（既有 determination）；本 SIA 核對。 |
| #43 C-2 | TI-DOC-CODE-1，未涵蓋／未修正。 | DA derive；單點修改需 acceptor 直接指示。 |
| #43 C-3；#44 的 README 交接 | README 四筆過時正面用語已修正，全文分類成立。 | DOC-4 Executor 已處理；SIA 核對，不留未處理 wording 項。 |
| #43 C-5、#44 C-6、#45 C-3 | 最終 README 用文件連結＋文字 § 指向；沒有新增不明 anchor。GitHub anchor rendering 仍未驗證。 | Orchestrator 追蹤；DA 決定後續 work item，acceptor 提供顯示證據。 |
| #43 C-7 | Issue 末行差異由事件 10 明載；hash／Spec commit 唯一，不需要本 audit 修改 Issue。 | Orchestrator（原處置）；DA（語義無異議）。 |
| #44 C-1（Mermaid／課程原圖 evidence） | 圖的程式對照與內容已讀，GitHub 顯示及 ①～⑩ 原圖視覺核對仍 NOT VERIFIED，見下表。 | Orchestrator 追蹤；acceptor 原件／顯示 evidence；DA 決定必要性。 |
| #44 C-2/C-3；#45 RS45-01/02 | 依 CL-DOC-4／6 的有界交接已完成；無新設計 ambiguity。 | DA 已裁決；DOC-3／4 已處理；SIA 核對。 |
| #44 C-5 | monkeypatch final-gate 測試的證據界線保留，未提升為自然發生／窮舉。 | 無需修改；DA 維持有限 evidence 判準。 |
| #45 C-1/C-2 | 限制保留、AQ-1 不強加各類數字符合契約；真實結果後才再同步。 | 無需修改；W-DOC-FINAL owner／authority DA。 |
| #45 C-4；#46 C-7 | 他人的 run-record delta 不歸 Executor；本次以 commits／diff 證實產品邊界。 | Orchestrator；無 correction。 |
| #46 C-1 | 「已驗證的步驟」是 AC 指定 HR-10 名稱，不是產品驗證；分類 E。 | 已結束；若要改契約用語 authority DA。 |
| #46 C-2 | smoke --self-test 未跑，§10 NOT RUN，README 無此命令。 | Orchestrator 知悉；未授權本 SIA 執行，不列 covered。 |
| #46 C-3 | CL-DOC-7 的內容核對成立，外部可用性轉 NV-DOC-EXT。 | acceptor（只供知悉；發布／push 時可自行確認）。 |
| #46 C-4/C-5/C-6 | 全新 venv 使用 pip 快取、worklog 後續 record commit 均符合契約；頁面／renderer 的未驗證界線保留。 | 無需修改；顯示 evidence owner Orchestrator，authority DA／acceptor。 |

### 10.2 明列未涵蓋／未執行事項（包含 SPEC-DOC §8.2 全部）

| 項目 | 狀態／原因 | Owner | Required authority |
| --- | --- | --- | --- |
| 本次 precise binding、fresh-dispatch transcript、Executor 補充 binding | NOT VERIFIED by reviewer，派工者 return 後記錄；外部 rollout 不在本 subject。 | dispatcher／Orchestrator | dispatcher 依 Bindings §3.3；不由本 reviewer 自述完成。 |
| TI-DOC-SPEC-1（SPEC-001／SPEC-RESOLUTION-001／docs/ticket 同步；RV-1/2/5 及其他 SPEC 部分；#28 C-5／#29 C-7） | **未涵蓋／延後**，Spec／逐字 gates 未修改；不是文件工作的已完成項。 | DA | DA derive／必要 Spec 修訂；涉及 reserved／OC 語義則 acceptor。 |
| TI-DOC-CODE-1：TI-APP-PAGEDOC-1、F-SIA-RTE-02、TI-RTE-26-1、R-32-DOC-3 的 rule5.py、package __init__ 過時說明 | **未涵蓋／延後**，程式禁止修改。 | DA／下一個獲准修改該檔的 work item | DA derivation；提前單點修正需 acceptor。 |
| Q-ACC-DOC-1（root CLAUDE Commands）、AGENTS | **未涵蓋／未決**；RB-5，維持現狀，不擋本 audit。 | acceptor | acceptor。 |
| W-DOC-FINAL／Conclusion Contributions／後續狀態再同步 | **未涵蓋／尚未完成**；待其前置工作及實驗。 | DA | DA derive；實驗／發布動作 acceptor。 |
| E1 Lite／E2 的結果與報告（AR-22-5、CL-E1-9） | **NOT RUN／未涵蓋**，未執行 experiments；不是技術檢查結果。 | DA（後續文件／G-E2）；acceptor（正式實驗） | acceptor（OC-1 §4.2、保留行程、RB-4/7）；DA。 |
| E2 題目的輸入保護檢查（TI-PLN-SB6-1 第 7 項）／FrozenEntry 消費端 | **未涵蓋／延後至 G-E2**。 | DA（G-E2） | DA derivation；正式執行／支出 acceptor。 |
| W-TGPX-TURN | **尚未實作／未涵蓋**；只有文件現況與依賴，沒有規劃 CLI。 | DA（與 W-APP-CONF 一起或之後） | DA；改 B2 或真實檔案核對需 acceptor（RB-7）。 |
| docs/cr、docs/ticket 狀態、GitHub Issues 現況 | **NOT VERIFIED／未涵蓋**，保留記錄不改、無網路；supplied Issue bodies 已本機對應。 | Orchestrator（tracker）；DA（必要同步） | OC-1 D-3 授權內的 Orchestrator；改 #7～12 或公開動作 acceptor。 |
| 其他 OS、Python、browser／手機、無 GIL／真實 UI 執行緒 | **NOT VERIFIED／NOT RUN**；本次只有 Windows Python 3.11.2，沒有 browser。 | Orchestrator 追蹤；DA | DA derive 平台 work item；環境權限變更才交 acceptor。 |
| ①～⑩ 課程原圖視覺核對（#44 的 course-figure evidence） | **NOT VERIFIED by reviewer**；`rg --files docs/requirement` 只有 requirements_proposal.txt，不讀其他 checkout。Executor 看圖 record 不等於本 reviewer 親見。 | Orchestrator 追蹤；DA | acceptor（提供原件／授權）；DA 決定是否需再取原件 evidence。 |
| Mermaid／Markdown anchor 在 GitHub 的實際顯示 | **NOT VERIFIED**；只有語法／控制流程／標題內容核對，沒有 renderer 或外部請求。 | Orchestrator | DA 決定後續檢查；acceptor 提供實際顯示 evidence。 |
| NV-DOC-EXT（README 兩外部 URL 的可用性／內容） | **NOT VERIFIED**；只做 BASE bytes 核對。 | acceptor（只供知悉） | acceptor；不需 Agent 為本 Spec 取得外網範圍，不擋工作。 |
| Final PPT、Final Video、截圖、正式提交 | **未涵蓋／NOT RUN**；OC-1 scope 排除。 | acceptor | acceptor（RB-2）。 |
| 真實 GPX／holdout、私有表重現／匿名化／輸入保護／裁切／住家位置外送／真實檔案系統 | **NOT VERIFIED**；沒有逐路徑 RB-7 授權，未探測資料。含 C1/C2/G-REG/AQ-1 原始重現、FP-7、折返門檻、ridden_share_pct、curve classification 的真實表現。 | acceptor；DA（後續設計） | **acceptor（RB-7）**。 |
| W-PLN-LIVE／真實 LLM、產品路線請求／真實名稱、G-SRC／W-VAL-R3／W-CON-WX、G-KB／W-PLN-RREQ／G-ING／W-APP-CONF | **BLOCKED／尚未實作／NOT RUN／NOT VERIFIED** 按 §9.7；本 audit 只驗證如實描述，沒有接受這些能力。 | DA | acceptor（RB-3/4/7、地標內容、網路指示）；之後 DA derive。 |
| C3 氣象署半部、實際帳單／完整 C3 | 氣象署 **BLOCKED／NOT RUN**；帳單 **NOT VERIFIED**，歷史記錄只確認估計，整體不 PASS。 | acceptor | acceptor（RB-3／RB-4）。 |
| OPENSSL_CONF、真實斷電／crash durability、Unicode／任意名稱的全稱性質 | **NOT VERIFIED**；沒有跑新平台／故障或窮舉實驗。 | DA；真實檔案系統由 acceptor | DA（限制與後續 work item）；W-E1-RUN 真實資料／故障由 acceptor。 |
| smoke --self-test、ingest 真實 GPX、E1 正式、C3 真實 API 的本次執行；fresh venv／pip 由本 reviewer 重作 | **NOT RUN by reviewer**；README fresh-install evidence 依 #46 HR-10 判讀，本次禁止 PyPI／experiments／private/API。 | Orchestrator 追蹤；acceptor（實際執行） | 相應已授權 work item／acceptor；本 SIA 不擴張。 |
| Streamlit 封包層外送監測、實際 browser 互動 | **NOT VERIFIED by reviewer**；config／localhost health 與既有 AppTest 不是封包捕捉或 browser evidence。 | Orchestrator；DA | DA 後續 work item；真實資料／支出由 acceptor。 |

SPEC-DOC §9 的「結束」項（TI-PLN-UX-1、介面已處理的 R-33-DOC-1／TI-PLN-SB6-1 部分、#28/#30/#31 C-4）只是 G-DOC 沒有額外動作，不被寫成尚未實作的來源、E2 或其他 Specs 已完成。其歷史 disposition 維持原 owner／authority。SDOC-AC 的 PASS 不接受本表任何未涵蓋性質，也不構成新的授權。

## 附錄 A：本 reviewer 的完整 E-4 分類

分類按實際句意：A 歷史／計畫，B 否定或 Won’t，C 設計／規則字面（不是執行 PASS），D 已有來源的技術檢查／gate，E 已執行 steps 的指定名稱，F 未完成或一般程序／欄位定義。B/C 同行有兩種語意，均已逐次閱讀；不是 CL-DOC-2 的「其他 Ticket 尚待修正」。沒有未分類或交給下一張 Ticket 的命中。

| 位置 | 逐詞命中（同一詞重複亦計數） | Reviewer 分類 |
| --- | --- | --- |
| DESIGN.md:3 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:7 | PASS×2 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:11 | 完成×3 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:51 | Google×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:62 | 分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:63 | P90×2、P50×1、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:64 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:66 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:67 | Google×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:84 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:91 | Google×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:93 | P90×1、P50×1、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:96 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:100 | Google×2 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:101 | Google×2 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:104 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:113 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:129 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:186 | 百分位×1、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:189 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:217 | 驗證過×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:269 | 驗證過×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:276 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:280 | 驗證過×2 | B/C：否定限制＋規則值或合格快照的定義；保留 |
| DESIGN.md:288 | P90×1、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:292 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:297 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:298 | 已驗證×1、PASS×2 | B/C：否定限制＋規則值或合格快照的定義；保留 |
| DESIGN.md:304 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:310 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:317 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:331 | 警特報×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:333 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:334 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:338 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:367 | PASS×2 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:375 | 警特報×2 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:379 | Google×3 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:513 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:559 | 驗證過×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:625 | P90×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:672 | 分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:702 | P90×2、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:716 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:745 | P90×1、P50×1、分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:770 | Google×2 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:793 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:820 | 已驗證×2 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:835 | PASS×2 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:844 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:845 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:860 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:891 | 完成×2 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:893 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:896 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:902 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:905 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:906 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:907 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:921 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:941 | P90×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:943 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:944 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:966 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1019 | P90×1、P50×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:1021 | 分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1027 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1056 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1062 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1069 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1119 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1121 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1123 | 完成×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1124 | 完成×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1126 | 完成×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1128 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1129 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1130 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1134 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1198 | 警特報×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1204 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1224 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1228 | PASS×1、完成×3 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1236 | PASS×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:1238 | 警特報×1 | C：保留的設計、規則值、Should 或快照資格；非執行結果 |
| DESIGN.md:1250 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1251 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1255 | P90×1、警特報×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1266 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1272 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1274 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1302 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1305 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1307 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1309 | 完成×1 | F：未完成、程序、驗收條件或欄位定義；非完成宣稱 |
| DESIGN.md:1330 | 已驗證×1 | E：HR-10 已跑步驟的名稱／引用；非產品驗證 |
| DESIGN.md:1332 | 已驗證×1 | E：HR-10 已跑步驟的名稱／引用；非產品驗證 |
| DESIGN.md:1407 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1409 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1411 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1412 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1413 | 完成×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1423 | 分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1427 | PASS×1 | D：具來源的技術檢查／gate／AQ-1；非 E1/E2 |
| DESIGN.md:1435 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1438 | 驗證過×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1442 | 已驗證×1、PASS×1 | B/C：否定限制＋規則值或合格快照的定義；保留 |
| DESIGN.md:1444 | PASS×2 | B/C：否定限制＋規則值或合格快照的定義；保留 |
| DESIGN.md:1446 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1448 | 已驗證×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1458 | PASS×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1459 | 警特報×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1468 | 分位數×1 | B：否定句／Won’t／限制；保留 |
| DESIGN.md:1475 | P90×1、P50×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1480 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1485 | 分位數×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1492 | 完成×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1499 | PASS×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1505 | 已驗證×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1510 | 驗證過×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1512 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1515 | 已驗證×1 | E：HR-10 已跑步驟的名稱／引用；非產品驗證 |
| DESIGN.md:1540 | P90×2、P50×1、分位數×3 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1543 | Google×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1547 | 警特報×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1548 | P90×1、Google×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1553 | Google×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1560 | 分位數×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1569 | PASS×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1572 | 警特報×3 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1573 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1574 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1610 | 警特報×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1631 | 警特報×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1634 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1645 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1667 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1669 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1677 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1685 | 只留在×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1719 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1722 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1730 | 分位數×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1737 | 驗證過×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1738 | PASS×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1739 | Google×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1742 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1743 | PASS×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1749 | PASS×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1752 | PASS×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1754 | 完成×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1778 | 已驗證×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1799 | 警特報×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1838 | Google×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1842 | Google×1 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| DESIGN.md:1857 | 驗證過×1、PASS×2 | A：保留的歷史／計畫／Scope Reduction 紀錄 |
| README.md:6 | 百分位×1、分位數×1 | B：否定句（已修正 README 的過時說法） |
| README.md:7 | 警特報×1 | B：否定句（已修正 README 的過時說法） |

共 158 行、212 次命中；逐詞獨立計數，包含「百分位數」同時命中「百分位」「分位數」。未分類 0，CL-DOC-2 第三類 0，正面違規 0。

## 11. 結論

在上述 subject、mock-only、可得文件與合成測試的界線內，SPEC-DOC 整合內容沒有 blocking finding。未把 Ticket closure、SIA 內容判定、dispatcher binding、DA phase acceptance、AB／OC-1 completion、release 或真實實驗混為一談。後續由 dispatcher 核對本次 binding，再由 DA 依本 record 進行 phase acceptance；本 reviewer 不修改 run record 或其他產物。

Verdict: PASS

