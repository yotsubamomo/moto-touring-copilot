# Issue #45 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md` §4、§5、§6.0、§6.3、§7–9、§14 CL-DOC-1～5）→ Issue #45；追加契約為 `decision-20261126-issue43-qda.md` 的 R-43-DOC3-1／2、`decision-20261126-issue44-qda.md` 的 R-44-DOC3-1～4 |
| BASE | `bd1976e09051170fb573803be9b928375f3cadb1` |
| 指定實作 subject | `222911eaeee353a1d6bc7a33b6418c58b9c27a8c`（來源 branch `oc1-run6-doc`） |
| 實際 checkout／受查 HEAD | detached `6778dd6ecfdfaab279c543bae55781b9b3f4992e`；與指定 subject 的差異只有 Orchestrator 的 Run 6 record，見 §2 |
| Audit kind | **Ticket independent audit，R1，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex |
| 日期 | 2026-11-27 |
| 高風險類別 | H-3、H-2；最低核對依 `decision-20261117-high-risk-categories.md` §5 |
| 自寫產物 | 僅本檔 `docs/governance/records/audit/issue-45-c1-r1.md`；沒有修改、stage 或 commit 其他檔案 |

Issue body 以本次 pack 的逐字副本為輸入；另以 `git show 055246d:docs/governance/records/decisions/derivation-spec-doc.md` 擷取 §6.0、§6.3，加上原引用末行，以兩個 LF 分隔、末尾不加換行重建，`python -` 重算 SHA-256 與 pack／Run 6 §4 相同： `4a037a775fb857a0ff4e8faff6ac3b2b6028237efb7a0390878cbf8cb9c5a4d2`。沒有向 GitHub 取得另一份副本。引用末行的「第 4 節」依 Run 6 §6 事件 10 與 issue43-qda C-7 解讀為 DA 決定所在的 **§5**，不改寫契約。

程序依 `.claude/agents/gov-primary-reviewer.md` 的 R1／紀錄規則、治理 v2.2 §2.3、§3.8、§4.1～4.7、impl-default v2 §6～7 與 orch-default v2.2 §6～7。Bindings m7 對 O-6 的引用另以 `git show 7bc8a5a:docs/governance/project-bindings.md` 核對 m3 §3.3。

## 1. Assurance、independence 與 binding

### (a) Context independence 四項 properties

| Property | 本次的滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，依 Run 6 §6 **事件 22** 的 R1 派工開始；沒有繼承 Executor 的對話或推理，沒有續接先前 Reviewer。worklog 與 pack 的 claims 都重新查檔、比對原始紀錄，不作結論前提 |
| Verifiable binding | Bindings m7 §3.3 的 11/30 前順序採 Codex（O-6）；`binding-verification.md` 第 17–18 列記錄 Codex qualification 通過。本次派工身分見事件 22；**本次全部 turn_context／model／effort 的實際 binding：NOT VERIFIED by this reviewer，待 dispatcher 在 return 後核對並記入 Run 6**。依派工者說明與 Bindings §3.3 (3)，不索取或存取 worktree 外的 transcript |
| Autonomous access | 自行讀取 worktree 內的 contract、來源 records、程式與測試，執行 `git log`、兩個 subject 的 diff、原始位元組與 SHA-256 比對、全文用語掃描及兩輪 pytest；pack 是入口，不限縮 coverage。私有資料限制照常適用 |
| Self-written record | 本 record 的證據判斷、routing questions 與 verdict 由本 Codex reviewer 自行撰寫並寫入指定新檔；沒有交給 Executor／其他 agent 代寫，沒有派 subagent。dispatcher 只能依 Bindings 原樣採用並核對 hash |

binding 的驗證機制已明定；本 record 不把尚未取得的本次全程觀測寫成已驗證。正式採用仍須 dispatcher 完成核對，這與下文內容／測試審查的 verdict 分開。

### (b) Models 與 model diversity

| Assignment | 有證據的 model／effort |
| --- | --- |
| Executor | Run 6 §6 **事件 21**：agentId `ac6d595d04707e052`，dispatcher 記錄全程觀測集合只有 `(claude-opus-5-5, high)`，197 則，符合。該記錄在實作 subject 之後的 record-only commit；本 reviewer 未存取外部 transcript |
| Primary Reviewer | 本 reviewer 是 **Codex**。事件 22 的宣告 mapping 為 `gpt-6.1-sol / high`；本次實際全程 model／effort 的觀測仍待 dispatcher，**NOT VERIFIED by me**，不以宣告 mapping 冒充觀測 |
| Diversity | **no model diversity claim**。Bindings §5 未宣告 D1–D4；本次 Primary 的實際 binding 尚待核對，也不主張已建立跨 model／vendor diversity |

## 2. Subject、範圍與保留文字

自行執行 `git rev-parse HEAD`、`git rev-parse bd1976e`、`git log --oneline -6`、`git log --oneline bd1976e..HEAD`、`git diff bd1976e..222911e -- DESIGN.md`、`git diff bd1976e..HEAD -- DESIGN.md`、`git diff --name-status bd1976e..HEAD`、`git diff --name-status bd1976e..222911e`、`git diff 222911e..HEAD -- docs/governance/records/run/run-20261126-oc1-run6.md`。

結果：

- BASE → `222911e`：只改 `DESIGN.md`、新增 `worklog/issue-45.md`。
- `222911e` → checkout HEAD `6778dd6`：只改 Run 6 record 的 frontier 與事件 20–22；沒有產品、契約、測試或 Executor worklog delta。符合 orch-default §7 P7 的 record-only coverage 處理。
- BASE → HEAD：只有上述 **三個檔案**。`git diff --check bd1976e..HEAD` exit 0。
- `DESIGN.md` 的 HEAD blob、`222911e` blob 與工作副本逐位元相同；SHA-256 均為 `e22be3e6e051d1c492394a44cc13d5f8523ea0d5f91082b8fdafa6d17feaf766`。
- Executor worklog SHA-256 是 `62d731719fa94aa00b03c5ef486552b6b8fa735b22bc5bcabf78aef4f79e5ca0`，與事件 21 的前後綴一致。
- `git diff --name-only 9cc4773..HEAD -- src app tests experiments` 空；程式基線仍是 `9cc4773`。

以 `git diff -U0 bd1976e..HEAD -- DESIGN.md` 逐一核對 **13 hunks**（46 行新增、18 行刪除）：

| Hunk | 新檔位置 | 契約範圍 |
| --- | --- | --- |
| 1 | 314 | CL-DOC-4：規則 2 第 1 項註記 |
| 2 | 345 | CL-DOC-4：Plan 的 MVP cell |
| 3–5 | 1349、1353–1354、1358–1370 | §11 |
| 6–12 | 1377、1380–1383、1385–1388、1390–1391、1393–1400、1410–1413、1418–1421 | §12 |
| 13 | 1469 | Change Log 表尾一列 |

沒有其他 section 的變更。原有 Change Log 列沒有改寫，新增列也記載兩個 CL-DOC-4 例外。

以下以 PowerShell here-string 傳入 **`python -` 的唯讀程式**重算：由 `git show <rev>:DESIGN.md` 取得原始 bytes；在 §8 內擷取 Algorithm 1 的第一個完整 `text` fenced block（含起迄 fence、不含 fence 後換行）；在 §3 擷取原架構圖的完整 `mermaid` block；從 `### 13.1` 到 EOF 取完整 bytes。BASE、`222911e`、HEAD 比對相同：

| 保留區塊 | SHA-256（前後相同） |
| --- | --- |
| Algorithm 1（34 行） | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §3 原 Mermaid 架構圖 | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` |
| §13.1 到 EOF（含 §13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |

另獨立比對：

- 第 314 行緊接「沒有提供時 Planner 追問」插入註記；取掉從「（2026-11-26 的現況註記：」至引用 `check_form` 後的閉括號，恢復行與 BASE 第 314 行 **byte-identical**。不含換行的 SHA-256 為 `94741f30053c10ce84d6bc76725d53d923dee3ad0cd5e5dfdd99d2f44b35f4ea`；含原換行也直接比對相同。規則 2 第 2–7 項（315–320）與所有 PASS／FAIL／UNKNOWN 條件不變。
- §4.3 只有第 345 行改變；Algorithm 1 第 05 行是 `CANDIDATE_DEPARTURES`、註解 `every 15 min`，第 08 行是 LLM plans tool calls。新 cell 正確區分兩者；其他五列與 DOC-2 現況說明均不變。`planner/run.py:585`–587、`planner/form.py:180`–184 與 SPEC-001 4.2 支持第 314 行註記。
- E3、E4 兩行與 Future Work 全行逐位元不變。
- §12 正確切到下一個二級標題後比對：31 列 → 46 列；**19 列原文不變、12 列更新、15 列新增、0 列刪除**。只有「油耗」列的標題擴寫；原來的限制均保留，沒有用 G-REG PASS 刪掉歷史 C2 限制。

### FM-6

讀取追蹤中的 `experiments/freeze/FM-20261120-01.json` 的 `code.files`，逐一以 `git show` 比對 BASE 與 HEAD；**16/16 完全不變**，且每檔 CRLF→LF 的 rule-T SHA-256 都等於 manifest 與 freeze-preparation §1.2 的參考值。分析計畫 `experiments/e1_lite/ANALYSIS_PLAN.md` 也 byte-identical，rule-T SHA-256 `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf` 等於 manifest 的 analysis_plans.e1。沒有在指定 pytest 之外另行啟動任何 `experiments/` 腳本，也沒有讀取 manifest 所指的私有表。

## 3. AC 與追加 requirements

| 條款 | 獨立核對與判定 |
| --- | --- |
| AC(1) | §11:1349–1370 明寫沒有實驗結果；E1 Lite 是程式與分析計畫已凍結 `FM-20261120-01`、正式執行 NOT RUN；E2 是尚未實作、NOT RUN。E3／E4 不變；七列技術檢查的結果、日期與逐字數字見 §4。沒有把 pytest、demo 或合成案例的數字列為 E1 Lite／E2 結果。C3 是契約明定的真實 API 技術檢查，工具與情境的 mock／合成性質明示。符合 |
| AC(2) | §5 的逐列矩陣涵蓋 SPEC-DOC §9 指派 DOC-3 的全部項目；worklog:74–91 有 18 項 mapping，原始來源自行另讀。R-32-DOC-1／2 的「與規則 5 的說明」涉及 section 分配的 ambiguity 保留為 RS45-01，不自行把它解讀為已裁決。§12 的內容已完整涵蓋相應限制 |
| AC(3) | 上述 31→46 列比對；停等寬放的已實作限定以合成資料測試，G-REG 的日期、數字與事後門檻限制都保留；歷史「偏樂觀」沒有冒充現行誤差，也沒有在缺乏 holdout evidence 下刪除。符合 |
| AC(4) | §12:1396 誤擋例為來源中的 `快速道路 1 號`；全文沒有「合成路十字口三號」。依 issue33-qda §2.2、§7.2、§8 與 PLN phase acceptance N-R2-33-01 核對。符合 |
| AC(5) | §12:1418 寫明 CL-APP-18 第 1 點限示範入口、正式入口目前不能規劃，W-APP-CONF 在能規劃前消除顯示值與採用值差異；:1419 明示 Streamlit rerun 與標準元件無法控制焦點。符合 issue42-qda §2.1、§2.3、R-42-DOC-1 |
| AC(6) | Future Work:1423 與 BASE 逐位元相同。符合 |
| AC(7) | WD-6：七列技術檢查的彙總只引用既有文字；§12 的新數字都有原始 record 或契約設定來源；沒有重新計算私有資料統計。見 §4、§5、§7。符合 |
| AC(8) | E-1～E-8：worklog 有逐項 AC、變更與來源表、完整用語分類、範圍與高風險 self-verification。另由本 reviewer 重跑測試、範圍、hash、用語與私有樣式掃描，見 §2、§6、§7。符合 |
| R-43-DOC3-1 | 全文掃描 208 occurrences；本票 18、第三類 190；第三類明寫未修正、保留原分類及負責位置，沒有越權改寫。符合 CL-DOC-2 |
| R-43-DOC3-2 | 新增 §12 現況依 §9.7、程式基線與 phase records；未把 §9.3／§9.4 日期性陳述當成現況。符合 CL-DOC-1 |
| R-44-DOC3-1 | 第 314 行的插入位置、註記、引用、原句 bytes 與第 2–7 項均獨立核對，見 §2。符合 |
| R-44-DOC3-2 | Plan cell 與 Algorithm 1 第 05／08 行一致；其他 §4.3 文字未改。符合 |
| R-44-DOC3-3 | worklog:99–100 逐字列舊文及新插入文／新 cell、來源；:213–231 的 13 hunks 與實際 diff 一致；Change Log:1469 記錄兩處。符合 |
| R-44-DOC3-4 | §12 的出發油量敘述是表單必填／欄位檢查，不是 Planner 追問；沒有把候選時間寫成由 Planner 決定。符合 |

CL-DOC-5 是 DOC-2 元件共列的 AC 讀法；本票 §3 bytes 不變，沒有重開已結案 DOC-2 的審查。這是 Ticket 層的 AC 核對；不把 SPEC-DOC 的 SDOC-AC1～8、AB-12 或 OC-1 整體宣告 PASS。

## 4. §11 七列技術檢查的逐字查證（H-3、H-2）

以下的 `checks_routing.md`、`checks_data.md` 均位於 `docs/cr/CR-01-appendix/`；W-C3／W-FREEZE 分別是 `docs/governance/records/worklog/20261120-c3-smoke.md`／`20261120-e1-freeze.md`。均自行開啟來源，沒有以 issue-45 worklog 的轉述替代。

| DESIGN 行／檢查 | 日期與結果／每個數字的來源 | 判定 |
| --- | --- | --- |
| 1362 C1 | 2026-11-15 由 checks_routing:3；§5:75–85 明載 4 段、+2.30%、+1.54%、+1.53%、−2.10%、未裁切 +6.49%，並保留共同範圍與只測山路的限制。整個結果 cell 逐字存在 BASE 的 §13.5 技術檢查紀錄 | 支持；不是 E1 Lite／產品驗證 |
| 1363 C2 | checks_data §3 表與判定明載 FAIL、20.2%、10.2%、5 個百分點、−4.7%、−19.1%。結果 cell 逐字取自 BASE Change Log「2026-11-15 CR-01 技術檢查」列；**checks_data 本文沒有日期**，日期由本列另明引的該 Change Log 與 §6.1 的「CR-01 檢查 C2 的發現（2026-11-15）」支持，沒有假稱原報告載日期 | 支持；沒有重算或把 FAIL 升格 |
| 1364 C3 | W-C3:140 的 2026-11-20 run，§11.2:247–253 的四段原文支持第一次認證失敗無 case、Sonnet 達門檻、Haiku dev P1 **8/9**、Opus 未測、估計 **US$0.257251（約 US$0.257）**與不是帳單。另讀追蹤中的 run2 JSON：run_at 同日、spent_usd 0.257251、Sonnet meets_bar true、Haiku false／P1 8/9、Opus not_tested。氣象署未申請、整體非 PASS 另由 PD-5 record §2 與 SPEC-DOC §4.1 支持 | 支持；mock 工具／合成情境明示；不宣稱 C3 整體 PASS |
| 1365 C4 | checks_routing:3、§4:38–48：2026-11-15、0/5、10 段、208，三種訊號不含國道仍因警告 FAIL；結果 cell 逐字存在 BASE §13.5 | 支持；保留失敗理由 |
| 1366 C4b | checks_routing §10:154–168：同執行日、use_highways: 0、5/5、10 段相同；結果 cell 逐字存在 BASE §13.5 | 支持；只宣告技術檢查 |
| 1367 G-REG | W-FREEZE §9.2:159 的整個判定 cell 逐字存在：PASS（−3.7%，在 ±10% 之內；16 折計入）。§9.3:237–242 支持每個數字及不是獨立檢查；§9.1、§9.2／§9.6 支持 2026-11-20、凍結之前執行 | 支持；事後門檻與非 E1 Lite 限制沒有省略 |
| 1368 AQ-1 | W-FREEZE §9.2:160 的整個判定 cell 逐字存在「完成（選項 A：描述性、只報告，不產生排除規則；不是 E1 Lite 的結果）」；§9.3:250–257 及 freeze-preparation §15 支持範圍、2026-11-20 與不作判定／排除依據 | 支持；契約不要求複製各類別數字，見 C-2 |

§11 的「結果 cell 逐字存在」另以 `python -` 的字串比對重驗：C1、C2、C4、C4b 在 BASE 的歷史紀錄均為 True；G-REG、AQ-1 在 W-FREEZE 均為 True；C3 的上述四段在 W-C3 均為 True。沒有從費用、percentages 或私人資料另算新數字。

§11 前言對 technical checks 的界線、保留行程未讀取及歷史 C3 狀態的說明，分別對照 checks_routing §1／§3／§5、checks_data 檔首、W-FREEZE §9.6、W-C3 §11.2 與原本 §13.4／§13.5。原始技術檢查的公開網路請求不是本次 audit 的動作。

## 5. §12 每個新增／更新列與 tracked-item coverage

來源縮寫：D＝`docs/governance/records/decisions/`；PA-X＝D 中對應 SPEC-X 的 `decision-*-phase-acceptance.md`；W-FREEZE、W-C3 同 §4。另以 `D/issue32-qda`、`D/issue33-qda`、`D/issue42-qda` 分別簡稱 `D/decision-20261121-issue32-qda.md`、`D/decision-20261121-issue33-qda.md`、`D/decision-20261126-issue42-qda.md`。下列各 cited record 均自行開啟相應段落。日期、數字、限制及狀態核對符合；「以合成資料測試」「NOT RUN」「NOT VERIFIED」保留。

| 行／新增或更新列 | tracked item／來源與具體核對 |
| --- | --- |
| 1377 詞彙表 | TI-PLN-DOC-1 的相關狀態；D/derivation-spec-pln §5、§9.1，D/derivation-spec-app §3.3～3.4、§5 與 §9.7。5–8 條是既有設計值，不是已建成數量；G-KB、W-PLN-KB、W-PLN-RREQ 尚未實作 |
| 1380 保留行程曾在 Spike 使用 | W-FREEZE §9.2 S2／S5、§9.6:276–278；16 趟、2026-11-20、research-01、版控外、保留行程未開啟均有記載。舊 4 趟與污染限制原文保留，沒有宣稱完全獨立 |
| 1381 留一趟非事前預測 | E1 freeze 的 G-REG 限制；W-FREEZE §9.3、freeze-preparation §5.2 的留一趟程序。checks_data §1／§3 的 16 趟與非獨立性；沒有把 G-REG 當新 holdout 評估 |
| 1382 抵達時間偏樂觀 | AC(3)、E1 freeze 的 G-REG；PA-B1 §5 I-2／I-3、§6 AB-4 支持停等寬放已實作（合成資料）；checks_data §3 支持 −19.1%、−16.2%；W-FREEZE §9.2 S3 的 −3.7%、±10%、16 折、日期逐字保留。C-1 在契約內 |
| 1383 stop_ratio | W-FREEZE §9.2 S5 的 16 趟、日期、research-01 與 FM-20261120-01；舊 326、23.4%、4.8%、0.7 個百分點沒有改算，D 以外的 `docs/cr/CR-01-appendix/review_1_resolution.md:39`–41 與 BASE §6.1 支持其試算與非 E1 Lite 性質 |
| 1385 不比較路線引擎時間 | E1 凍結準備交給 DOC-3：D/decision-20261120-e1-freeze-preparation G-10:84、§3 AQ-3:101；追蹤中的 freeze manifest 的 landmarks 為 null；「未比較：地標座標沒有在凍結時提供」逐字。沒有執行 E1 |
| 1386 AQ-1 只描述 | 同一 tracked item：W-FREEZE §9.2 S4／§9.3、freeze-preparation §5.3、§15。只報告、不排除、非 E1 Lite 的界線一致；不是新的資料範圍決策 |
| 1387 不保證斷電完整 | C-R2-22-01：PA-E1 §9:164；唯讀 `experiments/e1_lite/holdout_eval.py:503`–519 的暫存檔 flush／fsync。沒有目錄 fsync 或 crash durability 宣稱；故障處置仍交 acceptor |
| 1388 路權與偏好 | PA-R1 NV-1、§9.7；checks_routing §10:172–184 支持原 80 分鐘代價與偏好限制；D/issue32-qda §10.6～10.7 支持主要道路說明受限制。產品真實請求 NOT RUN／名稱 NOT VERIFIED |
| 1390 沿線加油站 | TI-RTE-DOC-1：D/derivation-spec-rte FP-3:100、FP-5:102、FP-7:104、NV-RTE-1／2:190–191；200 m、兩方向各一點、同 leg 只一點及保守少算的限制均一致 |
| 1391 路線幾何曲率未驗證 | TI-RTE-DOC-1：PA-RTE §6:145、derivation-spec-rte NV-RTE-2；checks_routing §5:75–86 的 4 段山路與類別比例不完全一致；沒有由 C1 推出分類已驗證 |
| 1393 折返點／CLI 現況 | 新註記以基線程式為準：`planner/form.py:156`–171 有欄位，`app/mtc_app/form.py:214` 傳 None；`git ls-files -- 'src/moto_copilot/**/__main__.py'` 只有 contracts、ingest；`pyproject.toml` 無 planner CLI entry point。100 m／50 m／90% 及未驗證限制保留。舊「CLI 指定」與 §4.1／§5 的同步範圍須 DA，見 RS45-02 |
| 1394 Profile 與重新分類 | PA-RTE、D/derivation-spec-rte §4.8 RI-1～3／CS-1～3；D/derivation-spec-app §3.4、§9.7 的 G-ING。只把重分類標為已實作（合成資料），Profile 更新仍未實作 |
| 1395 內容重複 | D/decision-20261118-issue9-qda1 §3 第 4 項:60、§4.1、§7 A-1、§8；複本／跨角色殘餘歸 G-ING，非 pace metadata／內容仍需 acceptor，不宣稱重建已能去重複 |
| 1396 輸入保護 | TI-APP-DOC-1、TI-PLN-DOC-1、TI-PLN-SB6-1、R-33-DOC-1：D/issue33-qda §2.2、§4.2、§7.2、§8；derivation-spec-pln CL-PLN-9、§9.2；SPEC-001 7.12(5)。誤擋、無「號」、括號標點、黏連／括號路徑、地名敘述、ASCII／帶重音相似字母均列出；模型真實呼叫 BLOCKED，不宣稱輸入必無私人位置；報告限制同寫 |
| 1397 規則 5 樣式 | R-32-DOC-1、R-32-DOC-2、R-32-DOC-3：D/issue32-qda §4.2:79、§10.4:351–355、§11.4:573–581。L1～5、L8～9 的範圍與 `1,5` 例逐字設定一致；六種是 P1～P6，不是由私人資料算出 |
| 1398 Planner 文字常被拒絕 | R-32-DOC-2、TI-PLN-DOC-1、C3 的狀態：同 record §10.4 L6:356、§10.6:485、§10.7；PA-PLN 的 mock-only、W-PLN-LIVE；W-C3 §11.2。這是規則限制及提示未經真實 API 驗證的說明，不是宣稱量測到產品拒絕率；道路不列與站名代號的行為一致 |
| 1399 固定模板論證 | INV-T、R-32-DOC-2 的 L7：同 record §10.4:342–357、PA-VAL §6／NV-ALT-32-04。A4 仍是前提；只有論證與有限執行，不冒充窮舉驗證 |
| 1400 ridden_share_pct | TI-RTE-DOC-2：D/decision-20261119-issue26-qda-escalated §3.2、§3.5:145–150、§3.6、§3.7、§7；derivation-spec-rte NV-RTE-2。50 m、100 m、3 點、不到 200 m、低於 95／0、相同 100 及反向的條件性都源自紀錄，沒有新保證；軌跡方向／順序與路線反向的區別正確 |
| 1410 加油站快照 | D/derivation-spec-val FU-6、derivation-spec-app §5、§9.7；資料取得 G-SRC 尚未實作，營業時段由呼叫者提供；沒有刪掉過期／缺台塑的舊限制 |
| 1411 單一油耗／折線長度 | TI-PLN-DOC-1、SPEC-VAL 已知行為：D/derivation-spec-val §4.5 FU-3:110、已知行為:117；距離取路段 length_m 總和，不是 RouteSummary distance_m。原 20% 設定與山路油耗限制保留 |
| 1412 起點加油站 | 同上 FU-4、已知行為:117、PA-VAL §6；抵達油量等於出發油量、低於保留量即 FAIL，沒有拿「加滿之後」取代抵達前檢查 |
| 1413 極小 reserve | SPEC-VAL 已知行為／R2-31-01：PA-VAL §4:95–101；`5e-324`、匯出 0、固定拒絕、產品 evaluation_failed、不產生錯誤 PASS 與 TI-VAL-RSV-1 的後續方向均相同 |
| 1418 示範出發油量 | TI-APP-DOC-1、R-42-DOC-1：D/issue42-qda §2.1:23–41、R-42-CONF-1；超出 0～100、兩位顯示一位、上次值與表單擋下等行為按來源寫，且只限模擬；W-APP-CONF 的正式入口前置條件沒有省略 |
| 1419 焦點 | 同上 §2.3 C-3:57、R-42-DOC-1:68；`docs/ui/UI_DESIGN.md` §8:157 支持標準元件無法控制焦點，不當成新的 UI 缺陷 |
| 1420 TLS 環境 | TI-C2R1F3-1：PA-R1 §7:127、`routing/http_transport.py:20`–26。SSL_CERT_FILE／SSL_CERT_DIR 影響信任來源，不改 host／port；OPENSSL_CONF 維持 NOT VERIFIED |
| 1421 平台 | NV-PY（R1、E1、RTE、CON、VAL、PLN、APP）：各 PA 的 NV-PY 列與 SPEC-DOC HR-1；Windows／Python 3.11.2 的紀錄範圍一致，>=3.11 不是其他版本的 evidence |

上述矩陣含所有 27 個新增／更新列；未變更的 19 列另與 BASE 原文逐一比對並讀取其既有章節來源。C-2／C-3 的共通隱私文字條件（SPEC-DOC §9.2、WD-2／WD-6）由 :1396、:1417 及 §7 的掃描涵蓋。Contributions、AR-22-5／CL-E1-9、SPEC-001 文字同步與 rule5.py 模組說明仍在排除範圍，沒有記為已處理。

## 6. 自行執行的測試與程式證據

所有指令均在此 worktree，由 PATH 的 `python` 執行，沒有使用另一個 checkout 或直接指定虛擬環境的 executable；沒有改動 PYTEST_DEBUG_TEMPROOT。

| 指令／檢查 | 實際結果 |
| --- | --- |
| `python --version` | Python 3.11.2 |
| `python -m pytest -q` | exit 0；**10542 passed in 487.25s (0:08:07)** |
| `python -m pytest -q -rxX` | exit 0；**10542 passed in 572.67s (0:09:32)**；沒有 skip／xfail／xpass |
| skip／xfail marker 掃描（下列原始指令） | 無 marker 命中；broad token scan 僅命中 `tests/test_planner_pln5.py:479,485,487` 的一般變數 `skip`，它略過 AST 節點，不是測試 marker |
| DESIGN.md／README.md 讀取掃描（下列原始指令） | 23 行命中；逐一讀取，為 docstring／註解、UI_DESIGN.md 的路徑、字串或暫存 repo 的 README.md；沒有測試讀取根目錄 DESIGN.md／README.md 內容 |
| `git ls-files --eol -- DESIGN.md tests/test_app_e2e.py tests/app_support.py` | 三檔均 i/lf、w/lf；雖 core.autocrlf=true，本工作副本為 LF |
| `python -`：git ls-files 限定 src／app／tests，每檔工作 bytes 對 HEAD blob | **127 個 tracked files，0 個不符**，符合 PA-APP-C1 的位元相同 checkout 前提 |
| `git diff --name-only 9cc4773..HEAD -- src app tests experiments` | 空；測試覆蓋同一程式基線，不受文件編修或 record-only delta 影響 |

上述掃描的原始指令（pipe 在 ERE 內是 alternation）：

```powershell
rg -n 'pytest\.(mark\.)?(skip|skipif|xfail)|@(unittest\.)?skip|skipTest|expectedFailure' tests
rg -n '\b(skip|skipif|xfail|skipTest|expectedFailure)\b' tests
git grep -n -E 'DESIGN\.md|README\.md' -- tests src app
```

以上 pytest 是程式 regression evidence，不是 E1 Lite／E2 的結果。本 reviewer 沒有另跑契約 CLI、瀏覽器、技術檢查或任何實驗；Executor 的 CLI claim 在 worklog 有紀錄，但本次不將它寫為自行重跑。

## 7. 用語、隱私與高風險最低檢查

### 用語掃描（E-4）

自行執行限定兩檔的 `git grep -n -E`，pattern 為：

```text
P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成
```

命中 **155 行、208 occurrences**。另以 `python -` 逐行逐詞計次，對照 worklog:243–260 與附錄 A 的位置、詞與重複次數；**208/208 分類對得上，missing=[]、extra=[]**。獨立讀取本票 18 筆內容：技術檢查的 PASS／AQ-1 完成、否定驗證／百分位說法、規則的字面值與 Future Work，沒有正面違規產品宣稱。第三類 190 筆依 CL-DOC-2／R-43-DOC3-1 記未修正；README:3、:20 的四筆正面過時說法確實仍在，交 DOC-4，沒有稱已修正。

五條用語規則的判斷：ETA_safe 未稱為 P90／百分位；PoP ≥70% 的規則明說是自訂、不是官方警特報；無本票新增的 Google Maps 優越宣稱；折返與 FP 門檻維持未經真實資料驗證；隱私沒有檔案永遠只留本機／只在記憶體／不寫磁碟的保證。§9.3／§9.4 的歷史句依 CL-DOC-1 處理；本票沒有改寫它們。

### H-2／E-6

- 僅以 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key'` 計數：**0**，不列出或探測私有路徑。
- 對 `git diff -U0 bd1976e..HEAD -- DESIGN.md` 的 46 個新增行，以 `python -` 掃描兩個並列的四位以上小數、磁碟絕對路徑、私有路徑字面與 key prefix：**各 0**。
- 同樣掃描新增 worklog 與 Orchestrator record：座標 0；worklog 的絕對路徑樣式 2、私有路徑字面 3、key prefix 2，逐一是描述掃描詞表或禁止的路徑類別，**沒有實際路徑、憑證值或私人位置**；Orchestrator 新增行各 0。
- 由私有資料得到的數字只核對已追蹤紀錄的逐字引用；沒有重新計算或開啟 GPX、holdout、私人表。輸入保護例子均來自 source record 的合成／通用文字。
- 檔案存放／外送限制照 WD-2／WD-3，沒有把樣式 guard 說成能保證無私人位置。既有「原始檔不進版控；裁掉頭尾」未升格為 files-stay-local 宣稱。

### H-3／E-7、E-8

- §4、§5 逐項支持結果、狀態與限制；未執行者仍 NOT RUN／BLOCKED。C3、G-REG、AQ-1 的 evidence 界線完整；沒有把 synthetic、demo、pytest 或 Spike 當正式實驗結果。
- FM-6 與分析計畫未變；保留行程未開啟的敘述是轉錄 W-FREEZE，不是假裝本 reviewer 重驗私人資料的存取歷史。
- 規則 5、輸入 guard、折返、國道檢查、ridden_share_pct 都保留來源限制；INV-T 不寫成全稱窮舉。
- 本次只做本機唯讀查詢、匿名 Python 檢查、pytest 與本 audit record 寫入；沒有網路、GitHub、API 請求或支出，沒有自行建立付費授權、Anthropic client／transport 或真實 routing client，沒有在指定 pytest 之外另行啟動 experiments 腳本，沒有讀取 worktree 以外的檔案或任何憑證。

## 8. Findings 與 concerns／routing dispositions

**Blocking findings：0。Non-blocking findings：0。** 沒有要求 Executor 作契約內 correction 的 finding，沒有 severity／disposition 待填項。以下明確區分契約內判斷與需要 DA 的設計問題；它們不冒充 Reviewer 的設計決定。

| ID | 分類與 evidence | 本 reviewer 的判斷、required action／owner |
| --- | --- | --- |
| RS45-01 | **DA routing signal；不是 blocking finding。** DESIGN:298 規則 5 的「每個數字」比 :1397–1399 的 L4 範圍寬；D/issue32-qda:79、:485 與 SPEC-DOC §9.1 同時說「§12 與規則 5 的說明」；DD-DOC-4 保護 §4.2，CL-DOC-4 只允許另兩處，不能推定本票已有第三處權限 | **精確問題：§12 三列已完整載明限制，是否足以滿足 R-32-DOC-1／2 的「規則 5 的說明」；若否，是否須在 §4.2 規則 5 列旁加入保持定義原文的現況註記，及由哪張 Ticket／哪個 subject 處理？** Required authority＝**Design Authority**；Orchestrator 傳遞並取得 decision record。不得據此擅自修改規則、程式或擴張 DOC-3 |
| RS45-02 | **DA routing signal；不是 blocking finding。** DESIGN:280、:559 仍稱折返位置先由 CLI 支援／指定；原 B2 裁決見 `docs/cr/CR-01-appendix/lead_dispositions_resolution.md:475`；:1393 一格同時保留舊句與明確現況。基線只有 contracts／ingest CLI；PlanForm 有欄位、UI compose 傳 None，與新增現況一致。這是 CL-DOC-4 指定其他同類不一致須停止 route 的情形 | **精確問題：§12 現況註記是否已足夠，或應同步 §4.1／§5 的兩句；若要同步，允許的文字、範圍與負責 Ticket 為何？舊 B2 裁決的「先由 CLI」是待完成工作還是必須另 derive 的實作缺口？** Required authority＝**Design Authority**；若會改變 acceptor 已裁決的語義，由 DA 再 route acceptor。本 R1 不要求新增 CLI |
| C-1 | **契約內。** :1382 已標歷史 C2、更新停等寬放與 G-REG；G-REG 只用配速行程且門檻在試算後訂定，holdout 實驗 NOT RUN | 保留「抵達時間偏樂觀」並說明沒有證明限制消失，符合 AC(3)，不要求改標題。Disposition＝無需修改；owner＝Reviewer 本次判定；後續真實結果由既有 W-DOC-FINAL 處理 |
| C-2 | **契約內。** C1／C2 的全文來源是未改的歷史紀錄，另核對原始檢查報告；AQ-1 的判定全文取自 W-FREEZE S4 | AC(1) 要結果／日期／紀錄，沒有要求列出 AQ-1 各類別數值。完成＋描述性範圍＋記錄路徑已足；不新增數字要求。Disposition＝無需修改；owner＝Reviewer 本次判定 |
| C-3 | **契約內／資訊。** 新增的章節指向是文字，沒有未驗證的 Markdown anchor | 不要求本票新增 anchor；DOC-4 依 R-43-DOC4-3 承接既有連結核對。Owner＝DOC-4；不延長本 cycle |
| C-4 | **契約內／資訊。** BASE→222911e 只含文件與 worklog；222911e→6778dd6 只有 Orchestrator record，已自行 diff 核對 | 沒有把 Orchestrator 的紀錄誤歸 Executor。Disposition＝保留來源歸屬；owner＝Orchestrator；無 correction |
| R-1 | audit 本次已執行 | Owner＝Orchestrator 採用自寫 record 後補本次 binding |
| R-2 | DOC-4 與後續 SIA／DA phase acceptance 仍待進行；README 四筆由 DOC-4 修正 | Owner＝Orchestrator／DA；本 R1 不是整個 SPEC-DOC 的完成紀錄 |
| R-3 | push、PR、合併 | Owner／required authority＝acceptor（RB-1）；本次未執行 |

RS45-01／02 的「未決契約適用問題」依治理 §4.2 不轉成 implementation blocking finding。**R1 沒有 blocking 不代表 Ticket 已結案**：兩個 routing signals 的 DA decision records 仍是 orch-default §7 P6 的後續條件；本次 binding 採用與 P8 worklog 更新也由派工者處理。

## 9. NOT VERIFIED、排除與交付邊界

| ID | 未驗證事項與原因 | Required authority／owner |
| --- | --- | --- |
| NV45-BIND | 本次 Codex 全程實際 model／effort／thread 與存取紀錄不在此 worktree；依 dispatcher note 不外查、不停止索取。事件 22 是派工記錄，不是 return 後的核對 | **dispatcher／Orchestrator**，依 Bindings §3.3 (3) 在採用前補證；不作 model diversity claim |
| NV45-PRIV | C1／C2／G-REG／AQ-1 與其他私人彙總是否能由原始私有資料重現、真實資料與 holdout 的實際歷史隔離、研究用表的私人內容 | **acceptor（RB-7）**；本次只驗逐字轉錄及 tracked evidence，不讀取或取得額外私人檔案 |
| NV45-LIVE | 真實道路名稱、FP／折返／ridden_share_pct 在真實資料上的表現、產品 LLM 提示的效果、真實 API／正式入口的可規劃能力 | 私有資料／支出／憑證／真實請求需要 **acceptor**；設計與未完成工作由 **DA** derive。現有 NOT RUN／NOT VERIFIED／BLOCKED 不變 |
| NV45-PLATFORM | 其他作業系統、Python 版本、GitHub Mermaid／anchor 實際顯示及瀏覽器操作 | DA／既有 owner；本次不連網、不跑瀏覽器，僅 Windows Python 3.11.2 本機 regression |
| NV45-EXTERNAL | Executor 的「沒有對外請求／沒有讀私人資料」全程 transcript，不在本 reviewer 可讀範圍 | dispatcher 採用前核對；本 reviewer 僅能就本次自身動作、diff 與工作樹證據作陳述 |
| NR45-EXP | E1 Lite／E2、技術檢查與 experiments 腳本的重新執行 | **未在指定 pytest 之外重新執行**；E1 Lite／E2 正式執行 NOT RUN；正式實驗 required authority＝acceptor |

沒有因以上未驗證事項把私人原始資料或產品實際能力寫成已驗證。審查結果僅涵蓋本 subject 的 DOC-3 契約與 regression evidence；不作 phase acceptance、Spec completion、OC-1 acceptance、release 或任何發布授權。

Verdict: PASS

