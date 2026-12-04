# Decision record — OC-1 的 AB-1～AB-13 判定（W-OC1-JUDGE）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-oc1-judgement`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 440；branch `oc1-run7-e2`，HEAD `28bd04d`，未 push） |
| Work item | W-OC1-JUDGE（`derivation-oc1-remaining.md` §2.2 L4）：DA 依全部 phase acceptance 與 W-LIVE-2 的紀錄判定 AB-1～AB-13，交 acceptor。不是實作，不是 release authorization |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）§3.1、§3.2、§4.2、§5、§9.1 |
| 依據 | 18 份 phase acceptance（第 3 節列出）；`audit/spec-SPEC-DOC-v3-c1-r1.md` §4（AC9 的分配涵蓋，不是判定）；`derivation-oc1-remaining.md`；`derivation-w-live-2.md`；`decision-20261205-live2-phaseb-resume.md`；`worklog/20261204-live2.md` §14～§15；`audit/20261205-live2-c1-r1.md`、`-c1-r2.md`；`experiments/cwa_probe/results/probe-20261204-live2.json`、`probe-20261205-live2.json`；`decision-20261205-r1-disposition.md`；`decision-20261127-acceptor-authorizations.md`（D-1～D-61）；`decision-20261117-high-risk-categories.md`；`decision-20261120-ui-delta-gate.md`；`decision-20261126-app-eol-qda.md`（R-EOL-5）；`docs/governance/binding-verification.md` 第 21～23 列；Bindings m9 第 3.3 節；run record `run-20261127-oc1-run7.md` 事件 20～31、430～439 |
| **結論** | **OC-1 未完成。** **AB-9：未完成（FAIL）**——W-LIVE-2 四次以真實 API 規劃的 `explanation.citations` 都是空的，沒有「Planner 輸出中引用出處」的實際執行證據；授權都已到位，所以不是 BLOCKED。**其餘 12 項（AB-1～AB-8、AB-10～AB-13）的實質證據齊備**（含 AB-1、AB-5、AB-12 的實際執行證據），但本 DA 在核對時發現 **C-J1：agy 的 qualification 缺口**——run record 事件 439 記錄 agy 版本 1.5.24，而最後一次記錄的 qualification 是 `binding-verification.md` 第 23 列的 1.5.18，Run 7 的紀錄中沒有 1.5.19 以後的 probe，也沒有逐次派工時的版本。依 Bindings 第 3.3 節，版本改變而未重做 probe 時 agy 不是合格的 `primary_reviewer`；這 12 項都依賴 Run 7 中 agy 的 audit（第 2 節），所以依 OC-1 §3.2 fail closed，**目前記為「未完成（僅缺 C-J1）」**；C-J1 依第 2.4 節成立時即為 PASS，不需要新的判定紀錄。沒有任何 AB 是 BLOCKED。需要 acceptor：**Q-J0**（C-J1；Bindings 的適用例外，D-19 不適用）、**Q-J1**（AB-9 的重跑：支出次數 RB-4 與私有資料 RB-7，D-19 不適用）。不改變 accepted 語義；沒有 escalation |

## 1. 判定的方法與讀法

### 1.1 方法

- PASS：分配到的全部 derived Spec AC 依 orch-default §7 結案，OC-1 §3.1 的證據存在且可追溯；AB-1、AB-5、AB-9、AB-12 另須實際執行的證據（OC-1 §3.2）。scripted model 的結果不算實際執行（§9.1 C-1）。
- 未完成（FAIL）：任一 AC 未結案、證據缺漏，或需要真實執行而證據來自 mock／self-test。
- BLOCKED：只用於憑證、付費授權或私有資料授權未到位。
- 「依 orch-default §7 結案」包含由合格 reviewer 完成的 audit；reviewer 是否合格依 Bindings 第 3.3、3.6 節（第 2 節）。
- 分配以各 derivation 的 §7（或對應節）與 SIA AC9 的涵蓋表為準；AC9 表只證明沒有分配缺口，不是判定，本 DA 逐項以 phase acceptance 與紀錄核對。

### 1.2 本 DA 的讀法（治理 §3.6-A，在 accepted 語義之內；acceptor 可以推翻）

| # | 問題 | 讀法與依據 |
| --- | --- | --- |
| R-J1 | AB-1 以 Snapshot Mode 的路線執行，算不算實際執行 | **算，條件是照實標示。** AB-1 的完成條件本身寫「路線快照上的實際道路路線」；證據欄的「Snapshot Mode 的結果須標示為 snapshot，不得記為真實資料的執行」限制的是**陳述**：路線不得寫成即時的路線請求。W-LIVE-2 的 S-B1 是 Streamlit 正式入口、真實的 Planner API、騎士的配速表、當天以真實授權碼取得的預報快照；路線來自 W-E2-ROUTE 以路線服務真實回應建立的快照，畫面標「路線引擎／資料快照」，紀錄與文件都寫成快照（`DESIGN.md` §11、README）。`live` 模式的真實路線請求 NOT RUN（TI-CONF-LIVE-RUN），不是 AB-1 的條件（`derivation-oc1-remaining.md` §4 R-3 的讀法） |
| R-J2 | AB-1 的「①–⑧」是否要求同一次 Streamlit 執行中有可見的 ⑥ 知識庫引用 | **不要求；⑥ 的知識庫整合由 AB-9 判定。** AB-1 的冒號之後逐項列出端到端流程（輸入 → 路線 → ETA → 天氣、日照、加油、路況 → Validator → Planner 的建議與說明 → 介面的狀態與來源），沒有知識庫一項；知識庫的實際整合是 acceptor 在接受時另外加入的 AB-9（OC-1 §9 末段、§9.1 C-1 把 AB-1 與 AB-9 分開列）；全部分配（`derivation-oc1-remaining.md` §2、SIA AC9 表）把 SPEC-KB 只分給 AB-9。S-B1 的知識庫檢索 NOT VERIFIED、畫面沒有出處，這一事實照實記在 AB-9。若 acceptor 讀為 AB-1 也要求，AB-1 改記未完成，補救與 AB-9 相同（第 4.2 節的 W-LIVE-3 (b)） |
| R-J3 | AB-5 的「依抵達時間查氣象署預報」與產品不即時取得 | 產品依抵達時間讀當天取得的預報快照（規則 3 的 `R3_NO_ALERT_IN_RANGE`、EV-FORECAST、EV-DUSK），符合 AB-5 的條件；即時取得是 R-1，acceptor 已依 D-61 放掉並揭露，沒有任何 AB 以它為條件（`decision-20261205-r1-disposition.md` §2.1）。跨縣市（TI-SRC-MULTICOUNTY）是揭露的限制，NFR4 的 UNKNOWN |
| R-J4 | AB-9 的出處只顯示標題與位置（TI-CONF-CITE-DISPLAY）是否足夠 | **足夠作為可追溯的形式**：`explanation.citations` 的 `doc_id` 對應 KB-v1 條目的 `source.url`，畫面顯示標題與位置（`decision-20261204-spec-conf-phase-acceptance.md` §1.5）。本項只是形式；W-LIVE-2 的 `citations` 是空的，所以沒有可追溯的實例 |
| R-J5 | 知識庫深度（TI-KB-DEPTH，G-1～G-4）是否影響 AB-9 | 不是 AB-9 的 PASS 條件。OC-1 §5 把「最小知識庫的深度是否足夠」留給 acceptor 向老師確認，確認結果若改變範圍依 §4.2 處理；D-53 維持 KB-v1 並揭露。判定照此，不另外補條件 |

## 2. C-J1：agy 的 qualification 缺口（本 DA 核對時發現）

### 2.1 事實（以紀錄為準）

1. Bindings m9 第 3.3 節「Qualification」：「若 agy 的版本、呼叫形式或紀錄格式改變，須重做 probe。重做 probe 並記入 `binding-verification.md` 之前，agy 未完成 binding qualification（條件 3），不在上面的順序中……2026-12-01 起 `primary_reviewer` 解析為 Opus 5.5／`high`。」
2. 最後一次記錄的 qualification 是 `binding-verification.md` 第 23 列：agy **1.5.18**（2026-11-27，Run 6 事件 33）。Bindings m8 的變更紀錄也寫明「qualification（第 23 列，agy 1.5.18）……不變」。該檔沒有第 24 列以後的 probe。
3. Run 7 事件 22 記錄「agy 1.5.18（第 23 列，版本未變）」；之後到事件 439 之前，run record 中沒有任何 agy 版本的紀錄（本 DA 以 Grep 在 `docs/governance/records/` 搜尋 `1.5.` 的全部命中只有這兩處與更早的 run）。
4. 事件 439（C-1 的補記）記錄「agy 版本 1.5.24」。
5. 先例：Run 5（1.5.17，第 21～22 列）與 Run 6（1.5.18，第 23 列）都在版本改變後先重做 probe 再派工；SPEC-APP phase acceptance 第 186 行也依同一規則判斷。

### 2.2 判斷

- 版本在事件 22 與事件 439 之間由 1.5.18 變為 1.5.24，期間沒有記錄的 probe。**每一次 agy audit 當時的版本 NOT VERIFIED**；至少事件 439 核對的三次（事件 434 DOC-12 R1、435 DOC-13 R1、437 SPEC-DOC v3 SIA）很可能是 1.5.24，但事件 439 沒有寫明版本是由這三份 log 讀出，或是核對當下的版本。
- 依第 2.1 節第 1 項，在未 probe 的版本上執行的 agy audit 不是由合格的 `primary_reviewer` 完成。這不是紀錄格式的缺漏（事件 439 的 C-1 補記核對的是 session 層級的 binding 證據，沒有核對 qualification），而是 Bindings 的 resolution 條件。本 DA 不能豁免它（DA 不得豁免必要 audit；mapping 與 qualification 的 authority 是 acceptor，Bindings 第 3.1、3.3 節）。
- 本 record **不撤銷**任何 phase acceptance，也不判定任何 audit 不合格；它只指出：在 C-J1 解決之前，第 2.3 節所列 audit 作為「依 orch-default §7 結案」與「SIA closure」的證據**不能成立**（fail closed）。

### 2.3 受影響的 audit（Run 7 中 agy 擔任 `primary_reviewer` 者；版本逐次 NOT VERIFIED）

- **Spec Integration Audit**：SPEC-E2（`spec-SPEC-E2-c1-r1.md`、`-r2.md`）、SPEC-SRC、SPEC-WX、SPEC-DOC v2（`-r1`、`-r2`）、SPEC-ING、SPEC-KB、SPEC-CONF（`-r1`、`-r2`）、SPEC-DOC v3。
- **Lightweight 的 independent audit**：例如 `20261129-e2-freeze-c1-r1.md`（E2FM-20261129-01，AB-11）、`20261204-ing-seed-c1-r1.md`（W-ING-SEED），以及 `derivation-e2-stage2-data.md` 各項的 audit。
- **Ticket R1／R2**：Run 7 中由 agy 執行的全部 Ticket audit（run record 中提到 agy 的事件有 154 列；逐張清單由第 2.4 節步驟 1 產生）。
- **不受影響**：Codex 或 Claude path 的 audit（SPEC-B1、UI0、R1、E1、RTE、CON、VAL、PLN、APP、DOC v1 的 SIA；`20261120-e1-freeze-c1-r2.md`；W-LIVE-2 的兩份 audit 走 Claude path）；Run 7 事件 22～31 期間確認為 1.5.18 的 agy audit。

### 2.4 C-J1 的成立條件與最小的 work items

1. **（Orchestrator，不需要 acceptor；今天可以開始）** 從保留的 agy log（`--log-file` 與 stream）逐次讀出 Run 7 每一次 agy audit 的 agy 版本，列表記入 run record（事件號、audit record、版本、log 是否仍在）；不再派任何 agy 之前，先依第 3.3 節對目前的版本重做 probe，記入 `binding-verification.md` 第 24 列（Run 6 事件 33 的先例）。
2. **C-J1 成立的方式（擇一，由 Q-J0 決定）**：
   - (i) 步驟 1 顯示某次 audit 的版本是 1.5.18：該次 audit 合格，不需要其他動作。
   - (ii) 版本不是 1.5.18 或無法讀出：acceptor 依 Q-J0 (A) 接受為合格（條件見第 7 節），或依 Q-J0 (B)／(C) 在合格的路徑上重做。
3. 第 2.3 節所列的每一次 audit 都依 (i) 或 (ii) 處理完、記入 run record 之後，**C-J1 成立**；第 3 節中「未完成（僅缺 C-J1）」的 AB 即為 PASS，由 Orchestrator 在 run record 記一個事件，不需要新的 DA 判定紀錄。依 Q-J0 (B)／(C) 重做的 audit 若改變結論，受影響的 phase acceptance 與本判定送回 DA。

## 3. AB-1～AB-13 的判定

「PA」＝DA phase acceptance（`decision-*-phase-acceptance.md`），都引用已 closure 的 SIA；「C-J1」見第 2 節。commit：程式基線 B3＝`9fefbb7`；`git diff --quiet 9fefbb7 28bd04d -- src app tests experiments` exit 0（派工者證據），所以各證據在 HEAD `28bd04d` 的程式上仍成立。

| AB | 判定 | 分配的 Specs／work items | 證據（路徑；成立的 commit） | 實際執行的證據（AB-1、5、9、12） |
| --- | --- | --- | --- | --- |
| AB-1 | **未完成（僅缺 C-J1）**；C-J1 成立時 PASS | SPEC-R1、RTE、PLN、APP（PA-APP-C1／C2 已依 R-EOL-5 滿足）、ING（間接）、CONF、DOC v1、DOC v3；W-LIVE-2 | 各 PA；README 的啟動指令 `-- --config <設定檔路徑>`（DOC-12；HR-12：`git diff --quiet 2bc3ada 9fefbb7` 在 HR-12 路徑為空，事件 433、434） | **有**：W-LIVE-2 S-B1（`worklog/20261204-live2.md` §15.2 第 5 步、§15.3、§15.9；執行於 `2bc3ada`，其程式等於 B3）：Streamlit 正式入口、按規劃前開啟 Snapshot Mode、一次得到 PlanResult、CONDITIONAL（規則 1、2、3、5 PASS，規則 4 UNKNOWN）、Planner 的補充說明、來源證據表；畫面擷取與頁面文字在 repo 外 `../live2-data/evidence/b/`，SHA-256 在 §15.5；audit `20261205-live2-c1-r1.md`（讀過 evidence）＋`-c1-r2.md` CLOSURE（Claude path）。限制照實：路線是快照（R-J1）；(b) 的實際支出與 S-B1 的檢索 NOT VERIFIED；規則 4 沒有路況來源 |
| AB-2 | **未完成（僅缺 C-J1）** | SPEC-R1、CON、PLN、APP、KB（詞彙表 VOCAB-v1，D-50、D-52）、CONF | 各 PA 的 AC 與測試（合成資料） | 不要求 |
| AB-3 | **未完成（僅缺 C-J1）** | SPEC-B1、RTE、PLN、APP、ING | 各 PA；SPEC-ING PA §5：AB-3 只要求合成 GPX 的測試，W-ING-SEED 不是條件 | 不要求（以真實 GPX 經介面上傳 NOT RUN，已揭露） |
| AB-4 | **未完成（僅缺 C-J1）** | SPEC-B1、RTE、PLN、APP、DOC v1、DOC v3 | 各 PA；SIA DOC v3 的 E-4 用語掃描 0 違規（`ETA_safe` 不稱 P90 或百分位數） | 不要求 |
| AB-5 | **未完成（僅缺 C-J1）**；C-J1 成立時 PASS | SPEC-RTE、SRC、WX、CONF、DOC v3；W-LIVE-2 | 各 PA；規則 3 的範圍依 2026-11-15 定案（SPEC-B1、WX） | **有**：`experiments/cwa_probe/results/probe-20261205-live2.json`（F'＝2026-12-05，3 個請求各一次、`ok`，只有結構，不含授權碼與預報值；本 DA 讀過開頭）；產品以當天的預報快照依抵達時間判定規則 3、以暮光終表判定規則 1（worklog §15.2 第 2～5 步、§15.3：EV-FORECAST、EV-DUSK 的回應 SHA-256 等於 F' 的原始回應）；另有 `probe-20261204-live2.json`（被取代、未被任何規劃使用的真實回應，`decision-20261205-live2-phaseb-resume.md` §4 末段）。讀法見 R-J3 |
| AB-6 | **未完成（僅缺 C-J1）** | SPEC-RTE、CON、VAL、PLN、APP、SRC | 各 PA；第一次規劃的加油（R-1）依 D-61 放掉並揭露，不是 AB-6 的條件（`derivation-oc1-remaining.md` §2.3） | 不要求 |
| AB-7 | **未完成（僅缺 C-J1）** | SPEC-B1、CON、VAL、PLN、APP、WX | 各 PA；`validator` 的匯入限制測試（SPEC-VAL、WX） | 不要求 |
| AB-8 | **未完成（僅缺 C-J1）** | SPEC-UI0、SPEC-APP、ING、CONF；UI Delta Review | acceptor 的 UI Delta Review 紀錄 `decision-20261120-ui-delta-gate.md`（PASS／ACCEPTED，2026-11-20）；SPEC-APP 的 PA-APP-C1、C2 已滿足（`decision-20261126-app-eol-qda.md` R-EOL-5，`c578557`；Run 5 事件 50） | 不要求 |
| AB-9 | **未完成（FAIL）**：缺實際執行的證據（另受 C-J1） | SPEC-KB；W-LIVE-2；DOC v3（文件部分） | SPEC-KB PA（KB-1～KB-3 的 AC 與合成整合測試，scripted model）；KB-v1、VOCAB-v1 | **缺**：W-LIVE-2 的 S-A1～S-A3（真實 API）與 S-B1 的 `explanation.citations` 都是 `[]`；檢索每次有三個 KB-v1 條目（離線重算）；Planner 的文字沒有使用摘要（audit R1 §3.3）。依 `derivation-w-live-2.md` §4 與 SPEC-KB PA §6.1，`citations` 為空的執行不是 AB-9 的證據；SPEC-KB 的合成證據是 scripted model，不算實際執行（OC-1 §9.1 C-1）。授權都已到位，不是 BLOCKED |
| AB-10 | **未完成（僅缺 C-J1）** | 全部功能 Specs、DOC v1、DOC v3；release gate | 各 PA；私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` = 0（派工者證據，HEAD `28bd04d`）；SIA DOC v3 的 E-6 掃描 0 | 不要求 |
| AB-11 | **未完成（僅缺 C-J1）** | SPEC-B1、R1、E1、E2、WX、DOC v3；凍結清單 | `experiments/freeze/FM-20261120-01.json`（audit `20261120-e1-freeze-c1-r2.md`，Codex，PASS）；`experiments/e2/freeze/E2FM-20261129-01.json`（audit `20261129-e2-freeze-c1-r1.md`，agy，PASS）；SPEC-E2 PA（獨立 Oracle 與匯入隔離測試、分析計畫）；E2 的重現以凍結 commit `73a6bfc` 為準（RS-DOC3-2，已揭露）。正式執行的結果不是本項條件 | 不要求 |
| AB-12 | **未完成（僅缺 C-J1）**；C-J1 成立時 PASS（以 `4cacc83` 的三份文件為準）；W-LIVE-3 執行後須再判定（第 4.2 節） | SPEC-DOC v1、v2、v3 | `decision-20261205-spec-doc-v3-phase-acceptance.md` §4（AB-12 PASS，條件 C-1 已由事件 439 滿足）；SIA `spec-SPEC-DOC-v3-c1-r1.md`（agy，見 C-J1） | **有**：`worklog/issue-93.md` §4、`issue-94.md` §5.2：在 B3 的全新 checkout 與全新 `.venv` 執行文件列為已驗證的 11 個指令（含 `17377 passed`）；第 12 個（`-- --config`）以 W-LIVE-2 的實際執行與 HR-12 承載 |
| AB-13 | **未完成（僅缺 C-J1）** | 全部 18 份 Spec；release gate | pytest：`fs94p8` 在 `23dbe24` `17377 passed`（exit 0，全新 venv，派工者證據；之後只改 `docs/governance/records/`）；私有檔計數 0；18 份 SIA 最後一輪都是 PASS、18 份 PA 都已作成（SPEC-APP、SPEC-DOC v3 的條件都已滿足）；SPEC-ACQ 依 D-61 沒有 derive。Release 的 subject 是 acceptor 合併時的 commit，屆時 pytest 與私有資料檢查要在那個 commit 上再成立（Bindings 第 5 節） | 不要求 |

18 份 phase acceptance：`decision-20261118-spec-b1-`、`-spec-ui0-`、`-spec-r1-`、`20261119-spec-e1-`、`20261120-spec-rte-`、`20261121-spec-val-`、`-spec-con-`、`-spec-pln-`、`20261126-spec-app-`、`20261127-spec-doc-`、`20261128-spec-e2-`、`-spec-src-`、`-spec-wx-`、`20261203-spec-doc-v2-`、`-spec-ing-`、`20261204-spec-kb-`、`-spec-conf-`、`20261205-spec-doc-v3-phase-acceptance.md`。

## 4. 未 PASS 的 AB：缺什麼、最小的 work item

### 4.1 共通：C-J1（AB-1～AB-8、AB-10～AB-13，以及 AB-9 的 SPEC-KB 部分）

| 項目 | 內容 |
| --- | --- |
| 缺什麼 | Run 7 中 agy audit 的 reviewer qualification（第 2 節）。實質證據都已齊備 |
| 最小的 work item | 第 2.4 節步驟 1（版本清單＋目前版本的 re-probe）＋Q-J0 的決定；依 Q-J0 (A) 時沒有其他工作 |
| Owner、lane | 步驟 1：Orchestrator（控制面的 binding 核對，不是新的 work item）；Q-J0：acceptor |
| 需要 acceptor | **是**：在未 probe 的版本上完成的 audit 是否接受為合格，是對 Bindings 第 3.3 節的例外或重做的範圍（RB-5 的治理檔案、mapping 的 authority；D-19 §9 第 2 項排除 Bindings 的修改） |
| 12/16 之前 | **(A) 可以**（步驟 1 數小時；acceptor 回答之後即成立）。(B) 依受影響的 audit 數量，**很可能來不及**；(C) 介於兩者之間 |

### 4.2 AB-9

| 項目 | 內容 |
| --- | --- |
| 缺什麼 | 至少一個合成的示範情境中，真實的 Planner 使用知識庫的檢索結果、產生附出處的說明的執行紀錄：可追溯到被檢索的條目與出處，以及 Planner 輸出中引用的位置（OC-1 AB-9）。W-LIVE-2 有執行、沒有引用 |
| 最小的 work item | **W-LIVE-3（Lightweight，比照 W-LIVE-2）**：**不修改任何程式**，在 HEAD（程式等於 B3）以真實 API 再執行 (a)：DA 撰寫的合成示範情境（最多 3 個），PlanResult 留在 repo 外，worklog 記錄 `citations` 的 `doc_id`、KB-v1 的出處網址與說明中的位置；可以另加 (b) 一次 Streamlit 規劃，使畫面上出現「出處」（也照顧 R-J2 的另一種讀法）。需要新的一天的氣象署請求（形式同 D-55／D-59）。結束後 independent audit（H-1～H-3；evidence 在 repo 外，走 Claude path） |
| 成功的不確定性 | 真實模型是否引用是不可控的：EXPLAIN 的規則是「使用某筆摘要的內容時才放 `doc_id`」（`planner/llm/explain_kb.py` 第 40 行），W-LIVE-2 的四次都沒有使用。W-LIVE-3 可能再次得到空的 `citations`；如實記錄，不以腳本化的結果代替 |
| 若 W-LIVE-3 仍沒有引用 | 之後的決定點（本 record 不裁決）：(R-b) 修改 DD-KB-7 的 EXPLAIN 規則（`explain_kb.py` 不在 D-39 的凍結清單中；它會改變產品程式，使 W-LIVE-2 對 AB-1、AB-5 的證據不在交付的程式上（TI-LIVE2-SUPERSEDED）、B3 與 AB-12 都要重來，並需要子額度以外的支出），或 (R-c) 以 AB-9 未完成交付並揭露（acceptor 的 Final Handover 決定）。到時由 DA 另作 decision record，並判斷是否為 E-DA/D1 |
| 為什麼先做 W-LIVE-3 而不是直接改程式 | W-LIVE-3 不改程式，不影響已取得的 AB-1、AB-5、AB-12 證據與 B3；支出以 W-LIVE-2 的實測（(a) 三個情境約 US$0.044）推估很小。直接改程式的代價見上一列 |
| 之後的文件 | W-LIVE-3 的結果要寫進 `DESIGN.md` §11、§12 與 README（Results 只寫真實執行所得；目前 §12 的「W-LIVE-2 的 `citations` 都是空的 → W-OC1-JUDGE」一列在 W-LIVE-3 之後不再是完整的現況）。這是 SPEC-DOC 產物的變更，須 DA derive 一張 Ticket（單 Ticket fast path）、audit，之後 AB-12 再判定。agy 在第 2.4 節的 re-probe 之前不得擔任該 audit |
| Owner、lane | W-LIVE-3：DA derive（Lightweight，derivation record）→ `gov-executor` → Claude path 的 independent audit；文件：DA derive（Formal，單 Ticket）；AB-9、AB-12 的再判定：DA（本 record 的補充） |
| 需要 acceptor | **是**：(1) D-45 的 (a)「最多 3 個情境」已用完，再執行 (a) 是 RB-4 的範圍（D-19 §9 第 2 項：支出不代答）；(2) 產品讀 `data/private/profile/` 的明確路徑授權 D-57 只寫 W-LIVE-2，新的 work item 要 acceptor 確認（RB-7、D-4）。見 Q-J1。氣象署的新請求是 D-55／D-59 的形式，D-19 適用，由 W-LIVE-3 的 derivation 提出 |
| 支出 | W-LIVE-2 子額度 US$3.00 已計入 US$2.444166，剩 US$0.555834；整體已計入 US$5.224340（D-1 的 US$30 之內）。Q-J1 (A) 不需要新的金額 |
| 12/16 之前 | **可以，但沒有緩衝**：Q-J1 在 12/7 前回答 → W-LIVE-3 derive 與執行 12/7～12/8（同一天取得預報、規劃隔天）→ audit 12/8～12/9 → 文件 Ticket 12/9～12/11 → AB-9、AB-12 再判定 12/12～12/13。若 W-LIVE-3 沒有引用而改走 (R-b)，必須在 12/12 的功能截止（D-39）前完成程式修改，之後還要重跑 W-LIVE 與重建 B3，**很可能來不及** |

## 5. OC-1 的整體狀態

- **未完成。** 確定的缺口是 AB-9（實際執行的證據）；其餘 12 項的實質證據齊備，只缺 C-J1。
- 依目前的紀錄，OC-1 要全部 PASS 需要：C-J1 成立（Q-J0）、W-LIVE-3 產生至少一個附出處的說明（Q-J1；結果不可控）、文件同步與 AB-12 再判定。
- 本 record 是交給 acceptor 的判定，**不是 release authorization**。push、PR #71 的合併、Issues #77～#95 的關閉屬 RB-1；Final Handover 的繳交屬 RB-2；Final PPT／Video 不在 OC-1 範圍內（D-4）。是否以 AB-9 未完成交付，或延後 Final Handover，是 acceptor 的決定（`derivation-oc1-remaining.md` §4 R-5）；D-38 的 2026-12-16 是硬期限。

## 6. Tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| C-J1 | 第 2 節：agy 版本清單、目前版本的 re-probe（`binding-verification.md` 第 24 列）、Q-J0 | Orchestrator（步驟 1）；acceptor（Q-J0） |
| TI-AGY-VERSION | 今後每次派 agy 時，在 run record 的 binding 欄位記錄 `agy --version`；版本改變時先 re-probe（Bindings 第 3.3 節的既有規則，不是新要求） | Orchestrator |
| W-LIVE-3 | AB-9 的實際執行（第 4.2 節）；Q-J1 回答之後由 DA derive | DA；acceptor（Q-J1） |
| TI-J-DOC | W-LIVE-3 之後的 `DESIGN.md`、README 同步與 AB-12 再判定 | DA |
| TI-J-RB | 若 W-LIVE-3 沒有引用：(R-b)／(R-c) 的決定點 | DA；acceptor（R-c 與支出） |
| TI-KB-DEPTH | 知識庫深度是否足夠（G-1～G-4；D-53）；老師的回答若改變範圍，依 OC-1 §4.2 | acceptor（向老師確認） |
| R-J2 | 若 acceptor 讀 AB-1 須含可見的 ⑥：AB-1 改記未完成，由 W-LIVE-3 (b) 承接 | acceptor（可推翻本讀法） |
| TI-CONF-LIVE-RUN | `live` 模式的真實路線請求 NOT RUN；不是任何 AB 的條件 | 揭露（不變） |
| TI-CWA-LIMIT、TI-SRC-MULTICOUNTY、TI-PLN-BR5-1、TI-57-3 | 依 D-61 record 與 `derivation-oc1-remaining.md` §2.3 維持揭露 | 不變 |
| Release gate | 合併時的 commit 上重新確認 pytest 全數通過與私有檔計數 0（Bindings 第 5 節） | Orchestrator（紀錄）；acceptor（RB-1） |
| RB-1／RB-2 | push、PR #71、Issues #77～#95 的關閉、Final Handover 的繳交 | acceptor |
| NOT VERIFIED | API 的實際帳單；W-LIVE-2 (b) 的實際支出與 S-B1 的檢索；Run 7 每次 agy audit 的版本（C-J1 步驟 1） | acceptor（帳單）；Orchestrator（版本） |

## 7. 給 acceptor 的問題

**Q-J0（C-J1；D-19 不適用：涉及 Bindings 第 3.3 節的適用例外與 `primary_reviewer` mapping 的 authority，D-19 §9 第 2 項）**

> agy 自動更新到 1.5.24，但在 1.5.18 之後沒有重做 qualification probe；Run 7 中多次 Spec Integration Audit、Ticket audit 與 Lightweight audit 是由 agy 執行，執行時的版本沒有記錄。依 Bindings，未 probe 的版本不是合格的 reviewer。Orchestrator 會先從保留的 log 讀出每次的版本並對目前的版本重做 probe。版本不是 1.5.18（或讀不出）的 audit 要怎麼處理？
> - (A) 接受為合格的 audit，條件是：目前版本的 re-probe 通過並記為第 24 列；每一次受影響的 audit 在 run record 都有 Bindings 第 3.3 節的 session 層級證據（`init` 的 model、log 的 model 與 override 行、單一 conversation）與存取核對，沒有不符；這是一次性的例外，記入 acceptor 的決定紀錄，並在 Bindings 第 9 節留下紀錄。之後的 agy 派工照規則先 probe (Recommended)
> - (B) 不接受：全部受影響的 audit 在合格的路徑（Claude path，或 re-probe 之後的 agy）重做；相應的 phase acceptance 與本判定重新作成。12/16 之前很可能做不完
> - (C) 只重做 Spec Integration Audit（11 份 record 所屬的 8 份 Spec），Ticket 與 Lightweight 的 audit 依 (A) 接受

理由：(A) 的風險是有限的——每一次 audit 都已記錄 model 綁定在 `gemini-4-neon-medium`，re-probe 檢查的是同一組證據與存取限制在新版本上仍成立；但它仍是對既有規則的例外，只有 acceptor 能給。(B) 最嚴格，但工作量與 12/16 不相容。

**Q-J1（W-LIVE-3：AB-9 的重跑；RB-4、RB-7；D-19 不適用：支出與私有資料的明確路徑）**

> W-LIVE-2 的四次真實規劃都沒有附出處的說明，AB-9 判為未完成。最小的補救是不改程式、以真實 API 再執行合成的示範情境。真實模型是否會引用無法預先保證。要授權嗎？
> - (A) 授權 W-LIVE-3：(a) 最多 3 個合成情境、(b) 最多 1 次 Streamlit 規劃；支出只用 W-LIVE-2 子額度的剩餘 US$0.555834（不增加金額；計入方法同 `derivation-w-live-2.md` §8）；產品依 D-43 讀金鑰；確認產品再次讀取 `data/private/profile/`（與 D-57 相同的路徑與處理：Agent 不列出、不開啟，PlanResult、畫面與輸出留在 repo 外，git 只收計數、狀態、出處的 `doc_id` 與公開網址、金額與雜湊） (Recommended)
> - (B) 不擴充 (a) 的次數：只用 D-45 剩下的 (b) 一次 Streamlit 規劃（只有一次機會，證據只有畫面）；私有資料的確認同 (A)
> - (C) 不重跑：AB-9 以未完成交付並在文件揭露

**之後才提出（不是現在）**：W-LIVE-3 的氣象署請求（D-55／D-59 的形式，D-19 適用）由 W-LIVE-3 的 derivation 提出；若 W-LIVE-3 沒有引用，(R-b)／(R-c) 的決定點另行提出。

**D-19 代答：本 record 沒有可代答的問題**（Q-J0、Q-J1 都在 D-19 §9 第 2 項的例外內）。

## 8. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** 判定依 OC-1 §3.2 原文；第 1.2 節的讀法是對 AB 文字的澄清（治理 §3.6-A），不放寬也不新增條件，acceptor 可以推翻。C-J1 是 Bindings 既有規則的適用，不是新的要求。
- **Boundary**：在 OC-1 boundary 內；W-LIVE-3 是 `derivation-oc1-remaining.md` L3 同一目的的重做，不新增 Must、不恢復 Scope Reduction。需要 acceptor 的部分（Q-J0、Q-J1）已 fail closed 標出。
- **Escalation：沒有。** E-DA/D1 不成立：每一項 AB 的判定都能由 AB 的文字與紀錄裁決；R-J1、R-J2 有另一種讀法，但文字、OC-1 §9.1 與既有分配足以裁決。第 4.2 節的 (R-b)／(R-c) 是後果實質不同的設計問題，本 record 不裁決它；到決定點時另作 record 並判斷是否為 D1。E-DA/D2 不成立：本 DA 先前沒有對這些 AB 作過判定；SPEC-DOC v3 PA 對 AB-12 的 PASS 是另一個 DA 決定，沒有被 FA ruling 或 Reviewer finding 推翻，本 record 依新的事實（C-J1）把它在 OC-1 判定中的效力標為待 C-J1，不撤銷它。

## 9. 受影響的 work items 與 evidence

- **全部 18 份 phase acceptance**：不撤銷；其中引用 Run 7 agy audit 的（SPEC-E2、SRC、WX、DOC v2、ING、KB、CONF、DOC v3）的效力待 C-J1。
- **W-LIVE-2**：證據照舊有效（Claude path 的 audit）；AB-9 不成立的事實由本 record 判定。
- **新的**：W-LIVE-3（Q-J1 之後）；SPEC-DOC 的一張文件 Ticket（W-LIVE-3 之後）；本 record 的補充（C-J1 成立、W-LIVE-3 之後的 AB-9、AB-12 再判定）。
- **Run record**：事件 440 的結果；C-J1 步驟 1 的版本清單與第 24 列 probe；Q-J0、Q-J1 的回答。

## 10. 執行紀錄

- **Bash 無法執行**（嘗試一次，harness 回報 set-up 超過 Windows 的長度限制）。本 DA 只用 Read、Grep、Glob、Write；沒有執行 git、pytest、雜湊或任何程式。標為派工者證據的項目（HEAD、`git diff`、pytest、私有檔計數）沒有獨立重算。
- **讀過**：Bindings m9（第 1～3.7 節、第 7～9 節）；OC-1 全文；`derivation-oc1-remaining.md` 全文；`derivation-w-live-2.md` 全文；`decision-20261205-live2-phaseb-resume.md` 全文；`decision-20261205-r1-disposition.md` 全文；`decision-20261205-spec-doc-v3-phase-acceptance.md` 全文；`decision-20261204-spec-kb-phase-acceptance.md` 全文；`decision-20261203-spec-ing-phase-acceptance.md`（第 1～20、95～114 行）；`decision-20261204-spec-conf-phase-acceptance.md`（結論、第 1.5 節、TI-CONF-CITE-DISPLAY）；`decision-20261126-spec-app-phase-acceptance.md`（PA-APP-C1、C2）；`decision-20261126-app-eol-qda.md`（R-EOL-5）；`decision-20261118-spec-r1-phase-acceptance.md`（G01～G13）；其餘 phase acceptance 的結論列（Grep）；`decision-20261127-acceptor-authorizations.md`（D-1～D-61）；`decision-20261120-ui-delta-gate.md`（結論）；`audit/spec-SPEC-DOC-v3-c1-r1.md` 全文；`audit/20261205-live2-c1-r2.md` 全文與 `-c1-r1.md` 的第 3.3 節；全部 `audit/spec-*.md` 的角色列與 verdict 行（Grep）；`worklog/20261204-live2.md` §15；run record 事件 20～39、436～439；`binding-verification.md` 第 140～149 行；`experiments/cwa_probe/results/probe-20261205-live2.json` 開頭；`src/moto_copilot/planner/llm/explain_kb.py`；`planner/kb_query.py`（Grep）；`DESIGN.md` 中 ⑥ 的段落（Grep）。每一次搜尋都指定 `docs/`、`src/`、`experiments/` 或 `DESIGN.md` 下的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋；沒有讀 repo 外的任何路徑；沒有執行 `experiments/` 下的腳本、Streamlit、伺服器、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工任何 subagent。本檔不含由配速導出的數值、座標、行程代號或使用者路徑。

Decision: OC-1 未完成——AB-9 未完成（FAIL：W-LIVE-2 四次真實規劃的 `citations` 都是空的，沒有附出處說明的實際執行證據；授權都已到位，不是 BLOCKED）；AB-1～AB-8、AB-10～AB-13 的實質證據齊備（AB-1、AB-5、AB-12 有實際執行的證據），但因 C-J1（agy 由 qualification 的 1.5.18 變為 1.5.24、期間沒有 probe，Run 7 的 agy audit 依 Bindings 第 3.3 節不能確認為合格）依 OC-1 §3.2 fail closed 記為「未完成（僅缺 C-J1）」，C-J1 成立時即為 PASS；沒有 BLOCKED；最小的 work items：Orchestrator 讀出每次 agy audit 的版本並 re-probe（今天可做）＋acceptor 回答 Q-J0（建議 (A) 一次性例外，D-19 不適用），以及 W-LIVE-3（不改程式、以子額度剩餘 US$0.555834 重跑合成示範情境，Lightweight，Claude path audit）＋acceptor 回答 Q-J1（建議 (A)，RB-4／RB-7，D-19 不適用），之後文件同步與 AB-12 再判定；W-LIVE-3 的結果不可控，仍無引用時另有決定點；本 record 不是 release authorization；不改變 accepted 語義；沒有 escalation。
