# Decision record — OC-1 的 AB-1～AB-13 再判定（W-OC1-JUDGE，B4 採用之後）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-oc1-judgement-2`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 469 的「下一步」；branch `oc1-run7-e2`，HEAD `8371e3f`，依派工者提供的快照；本 DA 沒有以 git 核對，第 11 節） |
| Work item | W-OC1-JUDGE 的再判定（`decision-20261205-g-rb.md` 第 3 節第 2 項）。不是實作，**不是 release authorization** |
| 前一次判定 | `decision-20261205-oc1-judgement.md`（事件 440）：OC-1 未完成；C-J1 由 D-62 處理（事件 441、442）；AB-9 由 W-LIVE-3（B3，沒有引用，事件 445、447）、TI-J-RB（事件 446）、D-65（事件 447）、SPEC-KB v1.1（事件 448～456）、W-LIVE-4（事件 454～462）、G-RB（事件 463）處理。前一次判定保留為歷史，不修改 |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）§3.1、§3.2、§4.2、§5、§9.1 |
| 程式基線 | **B4＝`058b19eebb58a0e421e9f1a0d14817353377b313`**（G-RB 採用，程式凍結，事件 463）；B3＝`9fefbb7`（歷史） |
| 文件 subject | `f64c74127c77890dcbf6c862253b4c378f7d63b9`（DOC-14，SPEC-DOC v3.1，事件 466～469） |
| **結論** | **AB-1～AB-13 全部 PASS（DA 判定）；OC-1 的 acceptance boundary 依本判定已滿足。** AB-1、AB-5、AB-9、AB-12 都有實際執行的證據，且都在「程式等於 B4」的 commit 上取得（第 3 節）。**AB-9 由 FAIL 改判為 PASS**：W-LIVE-4 在 B4 上的 (a) 三個合成情境以真實 API 執行，`explanation.citations` 都不是空的，可追溯到被檢索的 KB-v1 條目與公開出處，以及 Planner 文字中使用該條目的句子與字元位置；independent audit（Claude Reviewer path）由 PlanResult 與 KB 自己核對、`Verdict: PASS`（事件 462）。照實記錄的限制：情境是刻意設計的（規劃日期落在暮光終表與預報的涵蓋之外）；正式入口的第一次規劃（S-F1）沒有出處、第二次（S-F2）有；全部是 Snapshot Mode（資料快照）的結果，不是 live；不是新規則使模型引用的證據。沒有 BLOCKED、沒有 FAIL。附一項紀錄條件 **C-J2**（Orchestrator 在本 record 的 commit 上記錄兩份文件等於 `f64c741`、程式等於 B4，第 2 節）。Release 的條件另見第 5 節：release subject 是 acceptor 合併時的 commit，Bindings 第 5 節的 release gate 要在那個 commit 上再成立。需要 acceptor：**Q-J2**（RB-1、RB-2 的動作；D-19 不適用）。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation |

## 1. 判定的方法與讀法

### 1.1 方法（沿用前一次判定第 1.1 節）

- **PASS**：分配到的全部 derived Spec AC 依 orch-default §7 結案（含由合格 reviewer 完成的 audit），OC-1 §3.1 的證據存在且可追溯；AB-1、AB-5、AB-9、AB-12 另須實際執行的證據（OC-1 §3.2）。scripted model、mock、AppTest、dry run 的結果不算實際執行（§9.1 C-1）。
- **未完成（FAIL）**：任一 AC 未結案、證據缺漏，或需要真實執行而證據來自 mock／self-test。
- **BLOCKED**：只用於憑證、付費授權或私有資料授權未到位。
- **reviewer 的合格性**：Run 7 中 agy 在 1.5.18 以外、第 24 列之前的版本完成的 audit，依 D-62（一次性例外，Bindings 第 9 節的例外紀錄）接受為合格；第 24 列（1.5.24）之後的每一次 agy 派工都在派工前比對版本（事件 449、453、460、466，TI-AGY-VERSION）。W-LIVE-3、W-LIVE-4 的 audit 走 Claude Reviewer path（依 Bindings 第 3.3 節 (4) 記錄的替代，事件 445、460）。
- **分配**以各 derivation 與 SDOC31-AC9 的涵蓋表（`audit/issue-97-c1-r1.md` §5.3，20 份 derived Specs，0 缺口）為準；該表只證明沒有分配缺口，不是判定，本 DA 逐項以 phase acceptance、audit 與紀錄核對。

### 1.2 本 DA 的讀法（治理 §3.6-A，在 accepted 語義之內；acceptor 可以推翻）

| # | 問題 | 讀法與依據 |
| --- | --- | --- |
| R-J1（沿用） | Snapshot Mode 的執行算不算實際執行 | **算，條件是照實標示為資料快照。** AB-1 的條件本身寫「路線快照上的實際道路路線」；證據欄「Snapshot Mode 的結果須標示為 snapshot，不得記為真實資料的執行」限制的是陳述。W-LIVE-4 的 (a)、(b) 都是 Snapshot Mode：路線來自既有的路線快照，預報與暮光終是當天以真實授權碼取得的快照；Planner 以真實的 Anthropic API 執行。worklog §26、audit §3.7 與文件（SIA §2.7 E-4：0 處把 Snapshot Mode 寫成 live）都照實標示。本 record 也一律寫成資料快照的結果 |
| R-J2（沿用） | AB-1 是否要求同一次執行中有可見的 ⑥ | 不要求；⑥ 由 AB-9 判定。若 acceptor 改採另一種讀法：同一個 Streamlit 行程中的 S-F2（正式入口、Snapshot Mode 開啟、R1 來回）有「出處」區塊（audit §3.6 末、§3.7），所以兩種讀法下 AB-1 的結論相同 |
| R-J3（沿用） | AB-5 的「依抵達時間查氣象署預報」與產品不即時取得 | 產品依抵達時間讀當天取得的預報快照；即時取得是 R-1，acceptor 依 D-61 放掉並揭露，沒有任何 AB 以它為條件 |
| R-J4（沿用） | 畫面只顯示出處的標題與位置 | 足以作為可追溯的形式：`doc_id` 對應 KB-v1 條目的 `source.url`（TI-CONF-CITE-DISPLAY） |
| R-J5（沿用） | 知識庫深度（TI-KB-DEPTH，G-1～G-4） | 不是 AB-9 的 PASS 條件；OC-1 §5 留給 acceptor 向老師確認，結果若改變範圍依 §4.2 處理 |
| R-L3-1（沿用 `derivation-w-live-3.md` §3 第 3 項） | 刻意設計使規則 1、3 成為 UNKNOWN 的情境，是否算 AB-9 的「合成的 Demo 情境」 | **算。** AB-9 只要求「至少一個合成的 Demo 情境」，沒有限定類型；三個條件都成立：(i) 沒有修改程式、提示或資料檔（W-LIVE-4 契約 §3 第 3 項；程式等於 B4）；(ii) 走到的是產品已接受的 fail-closed 路徑，畫面照實說明（S-F2 的規則 1 顯示取不到民用暮光終的資料）；(iii) 設計目的在 worklog §20、§22 與文件照實寫出（TI-L3-SCENARIO-DISCLOSE 完成，SPEC-DOC v3.1 PA 第 7 節）。選擇情境不決定 Planner 是否使用檢索結果，那仍由真實模型決定 |
| R-J6（新） | AB-9 證據欄「Planner 輸出中引用該出處的位置」的意義 | **Planner 的輸出（`explanation`）中，使用該條目內容的句子與其字元位置，加上同一輸出中列出該條目的 `citations`。** 產品的 Planner 文字不含行內引用標記；`citations` 是同一個 `explanation` 的欄位，只在 `attached` 時存在（`assemble._citations`，audit §3.6）。`derivation-w-live-4.md` §7.1 第 5 項在付費執行之前就寫定這個讀法並經 audit 採用，之前沒有爭議。畫面上，「出處」區塊緊接在 Planner 的補充說明之後（S-F2） |
| R-J7（新） | `DESIGN.md` §9.7 一句關於 SPEC-DOC v3.1 自身審查狀態的陳述 | `f64c741` 的 `DESIGN.md` 第 1428 行（與第 1308 行）寫 SPEC-DOC v3.1 的 SIA 與 phase acceptance「還沒有進行／之後有」。在該檔的現況標記（2026-12-05，程式基線 `058b19e`）下，這句在寫成時是真的，而且是 `derivation-ti-j-doc.md` 寫定、SIA 接受的內容；一份文件無法在同一個 subject 中記錄它自己之後的審查。它是治理紀錄的狀態句，不是 AB-12 所列的 Installation、How to Run、Architecture、Flowchart、Pseudocode 或 Results。**不因此把 AB-12 記為未完成**；第 6 節列為 tracked item TI-J2-DOC-LAG。若 acceptor 要求更新，最小的 work item 是一張單 Ticket 的 SPEC-DOC 修訂（DA derive、agy R1 兼 SIA、phase acceptance、AB-12 再確認；只改文件，不違反程式凍結；D-39 允許 12/13～12/15 修文件），本 record 不要求 |

## 2. 條件 C-J2（紀錄完整性；owner：Orchestrator）

AB-1、AB-5、AB-9、AB-12、AB-13 的判定依賴「判定所依據的 commit 上，程式等於 B4、兩份文件等於 `f64c741`」（SPEC-DOC v3.1 PA 第 8 節「使用時的前提」(2)）。

- 已有的派工者證據：程式等於 B4——E-9 在 `f64c741`（事件 466）；派工者聲明 HEAD `8371e3f` 的 `src app tests pyproject.toml .streamlit` 等於 B4（事件 466、467、469）。`f64c741` 之後的 `cf14ccd`、`5e18638`、`327b57f`、`86c1078`、`8371e3f`，依 commit 訊息與事件 466～469 都只改 `docs/governance/records/`；事件 467 記錄審查 worktree（`cf14ccd`）的三個檔與 `f64c741` 相同。
- **缺的紀錄**：在 `cf14ccd` 之後的 commit 上，`git diff --quiet f64c741 <commit> -- DESIGN.md README.md` 沒有寫進 run record。
- **C-J2**：Orchestrator 在記錄本 record 的 run record 事件中寫出，在本 record 的 commit 上：(1) `git diff --quiet f64c741 <commit> -- DESIGN.md README.md` exit 0；(2) `git diff --quiet 058b19e <commit> -- src app tests pyproject.toml .streamlit` exit 0；(3) 私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0。三項都成立即 C-J2 滿足，不需要新的 DA record。
- **任一項不成立**：本 record 的判定不涵蓋該 commit（fail closed）；Orchestrator route 至 DA，不把 OC-1 記為 acceptance boundary 已滿足。

## 3. AB-1～AB-13 的判定

「PA」＝DA phase acceptance（`decision-*-phase-acceptance*.md`），都引用已 closure 的 SIA。commit 與雜湊引用 run record、worklog、audit 中已記錄的值，本 DA 沒有獨立重算。

**B3→B4 對既有證據的影響**（AB-2～AB-8、AB-10、AB-11）：B4 相對 B3 只差 `src/moto_copilot/planner/llm/explain_kb.py` 的 `_KB_RULES` 一條規則與 `tests/test_planner_kb.py` 的 5 個新測試（PA-2 第 3 節）；`steps.py`、`assemble.py`、`run.py`、`types.py` 沒有差異，D-39 的凍結檔與 `experiments/` 沒有差異，H-4 的測試未改且通過（PA-2 SKB11-AC3、AC4）。全套 pytest 在 B4 上三次 `17382 passed`（`fs96` `058b19e`，事件 450；W-AB12-B4 `8ad5f8d`，事件 458；`fs97` `f64c741`，事件 466；都是全新 venv），等於 B3 的 `17377` 加 5。所以前一次判定中這些 AB 的 AC 與測試證據在 B4 上仍成立；C-J1 已依 D-62 成立（事件 442）。

| AB | 判定 | 分配的 Specs／work items | 證據（路徑；commit；事件） | 實際執行的證據（AB-1、5、9、12） |
| --- | --- | --- | --- | --- |
| AB-1 | **PASS** | SPEC-R1、RTE、PLN、APP（PA-APP-C1／C2 已依 R-EOL-5 滿足）、ING、CONF、DOC v1／v3／v3.1；W-LIVE-4（B4）。W-LIVE-2（B3）改為歷史紀錄（TI-LIVE2-SUPERSEDED） | 各 PA；README 的啟動指令 `-- --config <設定檔路徑>`（HR-12 v3.1，`058b19e`↔`12b30ad` 程式相同，事件 466）；SIA `issue-97-c1-r1.md` §2.5 | **有（B4，資料快照）**：W-LIVE-4 (b) 的 S-F1（`worklog/20261205-live4.md` §21、§25；執行於 HEAD `12b30ad`，程式等於 B4，§16）：以 README 那一行在正式入口啟動、一條 R1 來回、按「規劃」前讀回 Snapshot Mode 開啟並擷取、畫面標「資料快照」；一次規劃、沒有追問；結果頁有路線確認（路線引擎的資料快照、OSM 出處）、ETA 區塊（值 NOT RECORDED）、暮光終、加油、路況（規則 4 UNKNOWN：沒有路況事件來源）、天氣表、規則 1～5 與計畫狀態 CONDITIONAL、Planner 的補充說明、來源證據表。擷取與頁面文字在 repo 外，SHA-256 記在 worklog §21。audit `20261205-live4-c1-r1.md` §3.1 第 9 列、§3.7 由擷取、讀回檔、頁面文字獨立核對開關、規則結果、`EV-DUSK`／`EV-FORECAST`；S-F1 上 Planner 說明區塊的存在是 Executor 的紀錄（擷取 S-F1-05 的雜湊已記），同一 Streamlit 行程中 S-F2 的 Planner 補充說明由 reviewer 自己讀頁面文字確認（audit §3.6 末）。audit `Verdict: PASS`（事件 462）。讀法 R-J1、R-J2 |
| AB-2 | **PASS** | SPEC-R1、CON、PLN、APP、KB v1（VOCAB-v1）、KB v1.1（詞彙表未改）、CONF | 各 PA 的 AC 與測試（合成資料）；B4 上 `17382 passed` | 不要求 |
| AB-3 | **PASS** | SPEC-B1、RTE、PLN、APP、ING；W-ING-SEED | 各 PA；SPEC-ING PA §5：AB-3 只要求合成 GPX 的測試 | 不要求（以真實 GPX 經介面上傳 NOT RUN，已揭露） |
| AB-4 | **PASS** | SPEC-B1、RTE、PLN、APP、DOC v1／v3／v3.1 | 各 PA；SIA `issue-97-c1-r1.md` §2.7 E-4：新增行中 `P90`、`百分位` 只出現在 V-1 的否定句（`eta_safe` 是保守估計，不是 P90，也不是任何百分位數）。R-C：Planner 文字中出現欄位名稱 `eta_safe`、`eta_typ`，沒有把保守估計稱為百分位數（G-RB 第 2.3 節；文件以 V-1～V-4 揭露） | 不要求 |
| AB-5 | **PASS** | SPEC-RTE、SRC、WX、CONF、DOC v3／v3.1；W-LIVE-4（B4） | 各 PA；規則 3 的範圍依 2026-11-15 定案 | **有（B4，當天取得的快照）**：`experiments/cwa_probe/results/probe-20261205-live4.json`（G＝2026-12-05；3 planned、3 sent、3 個 `ok`、不重試；只有結構，不含授權碼與預報值；本 DA 讀過開頭；audit §3.4 讀過全文）。S-F1 的規則 3 以當天的預報快照判定為 PASS、規則 1 以當天的暮光終表判定為 PASS（`EV-FORECAST`、`EV-DUSK` 的回應 SHA-256 等於摘要；worklog §21；audit §3.7）；S-E2 的 PlanResult 規則 3 為 `R3_NO_ALERT_IN_RANGE`（worklog §20）。授權碼只由 `probe.py` 讀、只放 header，只連 `opendata.cwa.gov.tw`（audit §3.4，以程式結構判斷）。讀法 R-J3 |
| AB-6 | **PASS** | SPEC-RTE、CON、VAL、PLN、APP、SRC | 各 PA；第一次規劃的加油（R-1）依 D-61 放掉並揭露，不是 AB-6 的條件 | 不要求 |
| AB-7 | **PASS** | SPEC-B1、CON、VAL、PLN、APP、WX | 各 PA；`validator` 的匯入限制測試；B4 沒有改 `validator`（PA-2 SKB11-AC4） | 不要求 |
| AB-8 | **PASS** | SPEC-UI0、APP、ING、CONF；UI Delta Review | `decision-20261120-ui-delta-gate.md`（acceptor，PASS／ACCEPTED，2026-11-20）；PA-APP-C1、C2 已滿足（`decision-20261126-app-eol-qda.md` R-EOL-5） | 不要求 |
| AB-9 | **PASS**（前一次為 FAIL） | SPEC-KB v1（PA）＋v1.1（PA-2，事件 456）；W-LIVE-4（B4）；DOC v3／v3.1（文件部分）。W-LIVE-2、W-LIVE-3（B3，`citations` 都是空的）為歷史紀錄 | SPEC-KB v1 PA（KB-1～KB-3 的 AC 與合成整合測試）；SPEC-KB v1.1 PA-2（SKB11-AC1～AC7；SIA `issue-96-c1-r1b.md`）；KB-v1、VOCAB-v1；B4 由 G-RB 採用（事件 463） | **有（B4，真實 API，資料快照）**：見第 3.1 節 |
| AB-10 | **PASS** | 全部功能 Specs、DOC v1／v3／v3.1；release gate 的私有資料檢查 | 各 PA；私有檔計數 0（事件 466；派工者證據）；SIA `issue-97-c1-r1.md` §2.7 E-6 0 違規；B4 保留 DD-KB-6 (4) 的 fail closed（PA-2 第 2 節） | 不要求 |
| AB-11 | **PASS** | SPEC-B1、R1、E1、E2、WX、DOC v3／v3.1；凍結清單 | `experiments/freeze/FM-20261120-01.json`（audit `20261120-e1-freeze-c1-r2.md`）；`experiments/e2/freeze/E2FM-20261129-01.json`（audit `20261129-e2-freeze-c1-r1.md`）；SPEC-E2 PA；E2 的重現以凍結 commit `73a6bfc` 為準（RS-DOC31-8，已揭露）；D-39 的凍結檔在 B4 沒有變更（PA-2 SKB11-AC3）。正式執行的結果不是本項條件 | 不要求 |
| AB-12 | **PASS**（以 `f64c741` 的兩份文件為準；受 C-J2） | SPEC-DOC v1、v2、v3、v3.1；W-AB12-B4；W-LIVE-4（HR-12） | `decision-20261205-spec-doc-v3.1-phase-acceptance.md`（ACCEPT；條件 C-1 由事件 468 滿足；SPEC-DOC v3.1 結案，事件 469）；SIA `issue-97-c1-r1.md`（agy，`Verdict: PASS`）：Mermaid 兩張與 Algorithm 1 位元相同（§2.4），§3、§8 對照表的 34 組檔案與符號都存在於 B4（§2.6），§7 的 DD-KB-7 v1.1 與程式一致，Results 只寫已 closure 的真實執行、NOT RUN 照實標示、E-4／E-6 0 違規（§2.7）。SPEC-DOC v3 對 `4cacc83` 的判定是歷史（v3.1 PA 第 5 節）。讀法 R-J7 | **有（B4）**：(1) W-AB12-B4：在 `8ad5f8d`（程式等於 B4）的全新 checkout 與全新 `.venv` 照 README 原文執行 11 個指令，10 個 exit 0、第 10 個（缺參數）依設計 exit 2，pytest `17382 passed`（`worklog/20261205-ab12-b4.md`；audit `20261205-ab12-b4-c1-r1.md`，agy，reviewer 自己重跑第 4、9、10、11 個，`Verdict: PASS`，事件 461）。(2) 第 12 個（`-- --config`）由 W-LIVE-4 的 (b) 在程式等於 B4 的 `12b30ad` 上承載（事件 462）。(3) `f64c741` 的 README、DESIGN 中 12 行指令字串與 W-AB12-B4、issue-93 逐字相同、fenced blocks 不變（SIA §2.5），所以 HR-11 不重跑的條件成立 |
| AB-13 | **PASS**（受 C-J2；release gate 在合併 commit 上另行成立，第 5 節） | 全部 20 份 derived Specs；release gate | pytest：`fs97` 在 `f64c741` `17382 passed`、exit 0（全新 worktree、全新 venv，事件 466；派工者證據）；私有檔計數 0（事件 466）。SIA closure 與 PA：20 份 derived Specs 都有已 closure 的 SIA 與有效的 PA（下方清單）；附條件的 PA 都已滿足（SPEC-APP：R-EOL-5；SPEC-DOC v3：事件 439；SPEC-DOC v3.1：事件 468）；SPEC-KB v1.1 的第一次 PA 已失效（事件 452），以 PA-2 為準；SPEC-ACQ 依 D-61 沒有 derive。Ticket：#96、#97 的 §8.1 結案區塊已記（事件 451、456、469）。AB-13 證據欄的 `git ls-files` 檢查已有；Bindings 第 5 節「diff 內沒有金鑰字串」目前只有各 work item 的掃描（例如 SIA E-6、W-LIVE-4 的金鑰掃描），合併 diff 的整體掃描屬 release gate（第 5 節） | 不要求 |

20 份有效的 phase acceptance：`decision-20261118-spec-b1-`、`-spec-ui0-`、`-spec-r1-`、`20261119-spec-e1-`、`20261120-spec-rte-`、`20261121-spec-val-`、`-spec-con-`、`-spec-pln-`、`20261126-spec-app-`、`20261127-spec-doc-`、`20261128-spec-e2-`、`-spec-src-`、`-spec-wx-`、`20261203-spec-doc-v2-`、`-spec-ing-`、`20261204-spec-kb-`、`-spec-conf-`、`20261205-spec-doc-v3-`、`20261205-spec-kb-v1.1-phase-acceptance-2.md`、`20261205-spec-doc-v3.1-phase-acceptance.md`。`decision-20261205-spec-kb-v1.1-phase-acceptance.md` 已失效（事件 452），不計入。

### 3.1 AB-9 的逐項核對（OC-1 AB-9 的文字與 `derivation-w-live-4.md` §7.1）

OC-1 AB-9：「至少一個合成的 Demo 情境中，Planner 使用知識庫的檢索結果，產生附來源的說明。只有詞彙表或靜態知識庫檔案不算 PASS。範圍限於關鍵字檢索」；證據：「derived Spec 的 AC 與測試，加上該 Demo 情境的執行紀錄：可追溯到被檢索的知識庫條目與它的出處，以及 Planner 輸出中引用該出處的位置」。

| 要件 | 判定 | 證據 |
| --- | --- | --- |
| derived Spec 的 AC 與測試 | 成立 | SPEC-KB v1 PA 與 v1.1 PA-2；關鍵字檢索（`kb_query.query_terms`、`kb.store.search`），不是進階 RAG |
| 合成的 Demo 情境 | 成立（讀法 R-L3-1） | (a) S-E1～S-E3：DA 撰寫的情境（公開地標、行程描述逐字寫定，與 W-LIVE-3 逐字相同，audit §3.5）；Rider Profile 是一般的重型機車，不是騎士的車。(b) S-F2：正式入口上同一份表單（＝S-E2） |
| 實際執行（真實的 Planner） | 成立 | (a) `run_a-live4.py` 以產品的 `load_backend` 執行、沒有替換 `client_factory`；`usage()` 累計 6 次呼叫與實際 token 數；不是 scripted model、mock、AppTest 或 dry run（audit §3.6 第 1 列）；程式等於 B4（worklog §16、§24；派工者證據）。資料是 Snapshot Mode 的快照（R-J1），不是 live |
| Planner 使用知識庫的檢索結果、產生附來源的說明 | 成立 | 三個 (a) 情境的 `planner_text_status` 都是 `attached`（通過規則 5 並附加），`citations` 都非空、每筆恰好 `doc_id`／`title`／`locator`：S-E1、S-E3 為 `KB-CWA-DUSK`、`KB-CWA-TERRAIN`，S-E2 為 `KB-CWA-DUSK`（audit §3.6 由 PlanResult 自己核對）。S-F2 的畫面在 Planner 補充說明之後顯示「出處」區塊，條目是 `KB-CWA-DUSK` 的標題與位置（audit §3.6 末，由頁面文字與擷取核對；補充證據） |
| 可追溯到被檢索的條目 | 成立（殘留 NOT VERIFIED 見下） | 重算的檢索（`query_terms` 與 `search(kb, terms, limit=3)`）：S-E1、S-E3 為 TOWN、DUSK、TERRAIN；S-E2 為 POP、ALTITUDE、DUSK；被引用的每個 `doc_id` 都在其中（worklog §22；reviewer 依 `kb_query.py`、`store.py` 與 `kb-v1.json` 的 `tags` 手算相同，audit §3.6）。產品強制：`assemble._citations` 只在 `cited_doc_ids` 是送出的 `kb_excerpts` 中不重複的代號時才回傳引用，否則整段說明不附加，所以「`attached` 且 `citations` 非空」蘊含每個 `doc_id` 屬於送出的條目 |
| 可追溯到出處 | 成立 | `KB-CWA-DUSK` → `kb-v1.json` 條目的 `source.url` `https://www.cwa.gov.tw/Data/data_catalog/8-1-1.pdf`；`KB-CWA-TERRAIN` → `https://www.cwa.gov.tw/V8/C/K/CommonFaq/forecast-01.txt`；`title`、`locator` 與 citation 逐字相同（audit §3.6 第 4 列；worklog §22） |
| Planner 輸出中引用該出處的位置 | 成立（讀法 R-J6） | 句子序號與 code point 起訖（終點不含）：S-E1 第 4 句（共 4 句）[173, 296)；S-E2 第 5 句（共 6 句）[208, 261)；S-E3 第 4 句（共 5 句）[156, 284)；各句轉述了被引用條目摘要的內容（民用暮光終與日沒的定義；同一縣市內山區、平地、沿海天氣不同）。reviewer 依 `step6-live4.py` 的切分規則逐字計數，與 worklog 相同（audit §3.6 第 5 列）。S-F2 頁面文字中被引用句子的長度與內容已核對，絕對起點只有 `step6` log（audit NOT VERIFIED 第 6 項） |
| 只有詞彙表或靜態檔案不算 | 不適用 | 證據是 Planner 在執行中使用並引用檢索到的條目 |

**照實記錄的限制**（不改變判定，但交付時必須照此陳述；文件已依 V-2、V-5、TI-L3-SCENARIO-DISCLOSE 寫入）：

1. **情境是刻意設計的**：S-E1、S-E3 的規劃日期是 G+9、S-E2 是 G+2，落在暮光終表（只有 G+1）或預報的涵蓋之外，使規則 1、3 成為 KB-v1 有條目的 UNKNOWN（`derivation-w-live-4.md` §5.2）。結果**不代表一般行程都會附出處**。
2. **S-F1 沒有出處，S-F2 有**：S-F1（規劃日期 G+1，規則 1、3 都 PASS，唯一的 UNKNOWN 是規則 4，KB-v1 沒有規則 4 的條目）的畫面沒有「出處」區塊，照實記為「沒有產生附來源的說明」（worklog §21；`derivation-w-live-4.md` §5.5 事先就寫明不預期引用）；S-F2 的畫面顯示 `KB-CWA-DUSK` 的出處。
3. **不是因果的證據**：W-LIVE-3 在 B3 上以逐字相同的 (a) 情境得到空的 `citations`，W-LIVE-4 在 B4（DD-KB-7 v1.1）上得到非空的 `citations`；這只是兩次各三個情境的觀察，**不能**寫成新規則使模型引用（audit §3.6 判斷；G-RB 結論）。
4. **Snapshot Mode**：路線來自既有的路線快照，預報與暮光終是當天取得的快照；結果是**資料快照**的結果，不是 live 或即時的結果。
5. **殘留的 NOT VERIFIED**：EXPLAIN 實際收到的 `kb_excerpts`（PlanResult 不記錄，由重算與產品的強制推論，與 W-LIVE-3 相同）；(b) 的 PlanResult、送出的檢索結果與實際支出（Streamlit 不輸出 PlanResult；(b) 以子額度上限全額計入）；實際帳單。這些不影響 (a) 三個情境各自滿足的要件。
6. **R-C**：Planner 的補充說明出現內部欄位名稱 `eta_typ`／`eta_safe`；規則 5 都 PASS；只揭露，不修改產品（G-RB 第 2.3 節）。

## 4. OC-1 的整體狀態

- **AB-1～AB-13 全部 PASS（DA 判定，受 C-J2）。OC-1 的 acceptance boundary 依本判定已滿足。** 沒有 BLOCKED、沒有 FAIL、沒有未完成的 AB，所以不需要補救的 work item。
- 這是交給 acceptor 的判定，不是 acceptor 的接受，也不是 release authorization。依 OC-1 §4.2 與 Bindings 第 2.6 節，push、PR #71 的合併、Issues #77～#97 的關閉屬 RB-1，Final Handover 的繳交屬 RB-2；Final PPT／Video 不在 OC-1 範圍內（D-4）。
- **時程**（D-38 硬期限 12/16；D-39 功能截止 12/12；程式凍結於 B4）：剩下的工作都不需要修改程式——C-J2（今天，Orchestrator）、release gate 與 Final Handover 的準備（≤ 12/15，Orchestrator）、RB-1／RB-2 的動作（12/16，acceptor）。**12/16 之前可以完成**，前提是合併的 commit 上 release gate 成立（第 5 節）。
- **之後推翻的處理**：D-65 與 G-RB 第 3 節末段的回復條款照舊有效——若在合併之前出現有效的 finding 推翻 G-RB 第 2 或第 3 項（W-LIVE-4 的引用或 AB-1、AB-5 的紀錄），route 至 DA，依 D-65 回復並以 (B) 交付，本 record 的 AB-1、AB-5、AB-9 隨之再判定。目前沒有未決的觸發。

## 5. Release 的條件（本 record 不是 release authorization）

- **Release subject** 是 acceptor 合併進 `main` 時的 commit（Bindings 第 5 節：release 指合併進 `main`）。本 record 判定所依據的是 `f64c741`（文件）與 B4（程式），加上 C-J2 的 commit。
- **由 Orchestrator 在 Final Handover 準備時（≤ 12/15）在合併的 commit 上執行並記入 run record**：
  1. `.venv/Scripts/python.exe -m pytest -q` 全數通過（全新 worktree、全新 venv，同 `fs97` 的做法），輸出記錄。
  2. 沒有追蹤中的機密或私有資料：`git ls-files` 不含 `.env`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/`（Bindings 第 5 節的清單），並記錄 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 的計數為 0。
  3. **合併 diff 內沒有金鑰字串**（相對於合併目標的整個 diff；只輸出命中數，不輸出任何值）。
  4. 程式等於 B4、兩份文件等於 `f64c741`（與 C-J2 相同的兩個 `git diff --quiet`）；不成立時 route 至 DA，本 record 不涵蓋。
  5. README 的安裝與執行步驟：12 行指令字串沒有變（SIA §2.5），不需要重跑；若之後有任何改變，實際重跑並記錄。
  6. 盤點：全部 Ticket 依 orch-default §7 結案、20 份 Spec 的 SIA 已 closure、PA 已完成。
- **任一項不成立**：route 至 DA；AB-13（及受影響的 AB）回到未完成，OC-1 不記為已滿足。全部成立時不需要新的 DA record。
- Release gate 成立之後，push、PR #71 的合併、Issues 的關閉與 Final Handover 的繳交仍由 acceptor 決定（Q-J2）。

## 6. Tracked items

| ID | 內容 | Owner |
| --- | --- | --- |
| C-J2 | 第 2 節：本 record 的 commit 上兩份文件等於 `f64c741`、程式等於 B4、私有檔計數 0 | Orchestrator（今天） |
| Release gate | 第 5 節第 1～6 項，在合併的 commit 上 | Orchestrator（≤ 12/15） |
| Q-J2／RB-1／RB-2 | push、PR #71、合併、Issues #77～#97 的關閉；Final Handover 的繳交 | acceptor（12/16） |
| TI-J2-DOC-LAG | `DESIGN.md` 第 1308、1428 行關於 SPEC-DOC v3.1 自身審查「之後有／還沒有進行」的陳述（R-J7）；不要求修改 | DA（acceptor 要求時 derive） |
| R-J2、R-L3-1、R-J6、R-J7 | DA 的讀法，acceptor 可以推翻；推翻 R-L3-1 或 R-J6 時 AB-9 送回 DA 再判定 | acceptor |
| R-C | Planner 文字中的內部欄位名稱：只揭露（V-1～V-4），不修改；要修正是新的契約 | acceptor（是否需要） |
| TI-KB-DEPTH | 知識庫深度是否足夠（G-1～G-4；D-53）；老師的回答若改變範圍，依 OC-1 §4.2 | acceptor（向老師確認） |
| D-65 回復條款 | 合併前若有有效 finding 推翻 G-RB 第 2、3 項：route 至 DA | Orchestrator（routing）；DA |
| TI-AGY-VERSION | 之後任何 agy 派工前比對版本（若 release 前還有 agy audit） | Orchestrator |
| TI-WLIVE-WORDING | R-A、R-B 的用語；目前沒有新的 W-LIVE | DA |
| TI-CONF-LIVE-RUN、TI-CWA-LIMIT、TI-SRC-MULTICOUNTY、TI-PLN-BR5-1、TI-57-3、R-1（D-61） | 維持揭露；不是任何 AB 的條件 | 不變 |
| NOT VERIFIED | 實際帳單；(b) 的實際支出與 PlanResult；EXPLAIN 實際收到的 `kb_excerpts`；S-F1 上 Planner 說明區塊只有 Executor 的紀錄；本 DA 沒有重算任何 git 結果或雜湊 | acceptor（帳單）；照實揭露 |

## 7. 給 acceptor 的問題；D-19

**D-19 代答：本 record 沒有可代答的問題**（沒有在 D-19 範圍內、帶 (Recommended) 的問題；R-J6、R-J7 是 DA 依治理 §3.6-A 的讀法，不是問題）。

**Q-J2（RB-1、RB-2；D-19 不適用：push、PR、合併、Issue 的關閉與對外繳交保留給 acceptor，D-19 §9 第 2 項）**

> OC-1 的 AB-1～AB-13 依 DA 的再判定全部 PASS（AB-9 依 W-LIVE-4 在 B4 上的實際執行，限制照實揭露）。Orchestrator 會在 12/15 之前，在預定合併的 commit 上執行 release gate（全套 pytest、私有檔計數、合併 diff 的金鑰字串掃描、程式等於 B4 與文件等於 `f64c741`）並記入 run record。之後要怎麼處理？
> - (A) release gate 全部成立之後，acceptor push `oc1-run7-e2`、以該 commit 更新並合併 PR #71 進 `main`、關閉 Issues #77～#97，然後於 12/16 之前親自繳交 Final Handover (Recommended)
> - (B) 同 (A) 合併 PR #71，但 Issues #77～#97 暫不關閉（之後另行決定）
> - (C) 暫不合併：先檢視本 record 與 W-LIVE-4 的紀錄，或推翻 R-L3-1、R-J6 的讀法（推翻時 AB-9 送回 DA 再判定）

理由：(A) 是唯一在 D-38 的 12/16 之前完成 Final Handover、且不需要新的工作的路徑；release gate 若不成立，合併前就會 route 至 DA，不會以未成立的條件合併。這些動作只能由 acceptor 決定或執行，本 DA 與 Orchestrator 都不代行。

不需要 acceptor 的事項：本 record 沒有新的支出（RB-4）、憑證（RB-3）、私有資料（RB-7）、Bindings 變更、刪除、Must 的部分釋出或 history rewrite。

## 8. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** 判定依 OC-1 §3.1、§3.2 的原文；R-J6、R-J7 是對 AB 文字的澄清（治理 §3.6-A），不放寬也不新增條件，acceptor 可以推翻；C-J2 是既有前提（SPEC-DOC v3.1 PA 第 8 節）的紀錄補記，不是新的要求。
- **Boundary**：在 OC-1 boundary 內；不新增 Must，不恢復 Scope Reduction，不修改任何程式或文件。保留給 acceptor 的動作已在第 7 節標出（fail closed）。
- **Escalation：沒有。** E-DA/D1 不成立：每一項 AB 都能由 OC-1 的文字、已 closure 的 audit 與紀錄裁決；R-L3-1 與 R-J6 都在付費執行之前就由 derivation 寫定並經 audit 採用，另一種讀法沒有證據上的支持，也沒有被提出。E-DA/D2 不成立：前一次判定把 AB-9 記為 FAIL，是依當時的證據（W-LIVE-2 的 `citations` 都是空的）；本次改判是依新的證據（W-LIVE-4、G-RB），不是因為該決定被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議。

## 9. 受影響的 work items 與 evidence

- **前一次判定**（`decision-20261205-oc1-judgement.md`）：保留為歷史；其 AB-9 的 FAIL 與 AB-1、AB-5、AB-12 的 B3 證據由本 record 取代。
- **W-LIVE-4、W-AB12-B4**：結果被本判定引用（audit 都已 closure 且 PASS）。
- **W-LIVE-2、W-LIVE-3**：B3 上的歷史紀錄；evidence 保留、不碰。
- **SPEC-DOC v3.1、SPEC-KB v1.1**：phase acceptance 被 AB-12、AB-9、AB-13 引用。
- **Run record**：本 record 的事件、C-J2 的紀錄；之後的 release gate 與 Q-J2 的回答。
- **新的 work items**：沒有（TI-J2-DOC-LAG 只在 acceptor 要求時才 derive）。

## 10. 寫法的確認

本 record 不把 `ETA_safe` 稱為 P90 或任何百分位數；不把降雨機率 ≥70% 的規則稱為官方警特報；不宣稱個人配速比 Google Maps 準確；不把啟發式規則寫成已驗證；不把 Snapshot Mode 的結果寫成 live；不寫新規則使模型引用；不把技術檢查寫成 E1 Lite 或 E2 的結果；不含任何由配速導出的值、時刻、餘裕、涵蓋度數字、座標、行程代號、OS 使用者路徑或金鑰。

## 11. 執行紀錄

- **沒有使用 Bash**（依派工）。只用 Read、Grep、Glob、Write。git 的值、雜湊、pytest 結果、私有檔計數與 binding 證據都引用 run record、worklog 或 audit record 中已記錄的值，**沒有獨立重算**。
- **讀過**：root `CLAUDE.md`（派工內容附帶）；`docs/governance/project-bindings.md`（全文）；`outcome-contract.md`（全文）；`decision-20261205-oc1-judgement.md`（全文）；`decision-20261205-g-rb.md`（全文）；`decision-20261205-spec-doc-v3.1-phase-acceptance.md`（全文）；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`（第 1～70 行）；`derivation-w-live-4.md`（第 1～145 行與節標題）；`derivation-w-live-3.md`（R-L3-1 的行）；`derivation-oc1-remaining.md`（W-OC1-JUDGE、R-5 的行）；`derivation-ti-j-doc.md`（RS-DOC31-7 的行）；`decision-20261127-acceptor-authorizations.md`（§9、D-38、D-39、D-61～D-66）；`audit/20261205-live4-c1-r1.md`（全文）；`audit/20261205-ab12-b4-c1-r1.md`（全文）；`audit/issue-97-c1-r1.md`（第 84～233 行與節標題）；`worklog/20261205-live4.md`（第 304～556 行與節標題）；run record `run-20261127-oc1-run7.md`（事件 440～469）；`experiments/cwa_probe/results/probe-20261205-live4.json`（開頭）與該資料夾的檔名清單；phase acceptance 的檔名清單（Glob）；`DESIGN.md`、`README.md`（以 Grep：W-OC1-JUDGE、OC-1、v3.1）。每一次搜尋都指定 `docs/`、`experiments/`、`DESIGN.md` 或 `README.md` 下的明確路徑。
- **沒有讀**：`binding-verification.md`（第 24 列與版本比對採事件 441、449、453、460、466 的紀錄）；`src/`、`tests/`（程式的事實採 audit 與 PA 的核對）。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑（W-LIVE-2／3／4 的 evidence、PlanResult、擷取、log）；沒有執行程式、測試、網路、API 或 LLM 請求；沒有支出；沒有修改本檔以外的任何檔；沒有 stage、commit 或 push；沒有建立或修改 GitHub Issue；沒有派工 subagent。

Decision: OC-1 再判定——AB-1～AB-13 全部 PASS（DA 判定，受紀錄條件 C-J2：Orchestrator 在本 record 的 commit 上記錄兩份文件等於 `f64c741`、程式等於 B4 `058b19e`、私有檔計數 0），OC-1 的 acceptance boundary 依本判定已滿足；AB-1、AB-5 以 W-LIVE-4 在 B4 上的 S-F1（正式入口、Snapshot Mode、資料快照）與當天 3 個氣象署回應為準，AB-12 以 `f64c741` 的文件、W-AB12-B4 的 11 個指令與 W-LIVE-4 的 `--config` 為準，AB-13 以 `fs97` `17382 passed`、私有檔 0 與 20 份有效的 SIA／phase acceptance（含 SPEC-KB v1.1 PA-2、SPEC-DOC v3.1 PA）為準；AB-9 由 FAIL 改判 PASS：W-LIVE-4 (a) 三個合成情境以真實 API 執行、`attached`、`citations` 非空，可追溯到重算的檢索、KB-v1 條目與公開出處，以及 Planner 文字中的句子與字元位置，audit 獨立核對並 PASS，限制照實記錄（情境刻意設計、S-F1 沒有出處而 S-F2 有、資料快照不是 live、不是新規則使模型引用的證據、`kb_excerpts` 的實際內容 NOT VERIFIED）；沒有 BLOCKED 或 FAIL，不需要補救的 work item，12/16 之前可以完成；release subject 是 acceptor 合併時的 commit，Orchestrator ≤ 12/15 在該 commit 上執行 release gate（全套 pytest、私有檔計數、合併 diff 的金鑰字串掃描、程式與文件的一致），本 record 不是 release authorization；給 acceptor 的問題 Q-J2（RB-1、RB-2，建議 (A)：release gate 成立後 push、合併 PR #71、關閉 Issues #77～#97、繳交 Final Handover；D-19 不適用），D-19 代答：沒有；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。
