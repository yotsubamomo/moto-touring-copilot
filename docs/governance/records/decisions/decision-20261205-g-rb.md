# Decision record — G-RB：採用 B4（不回復 B3），以及 W-LIVE-4 audit 的 routing signals R-A、R-B、R-C

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-g-rb`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 462 的「下一步」；branch `oc1-run7-e2`，HEAD `2edd5bb`，依派工者提供的快照） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）；AB-1、AB-5、AB-9、AB-12、AB-13 受本決定影響（本 record 不判定任何 AB） |
| 授權與上游 | acceptor 的 **D-65**（`decision-20261127-acceptor-authorizations.md`，Q-RB-1 (A)，acceptor 親自回答，事件 447）；`derivation-spec-kb-v1.1.md` §5.2、§5.3；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md` §3、§6（取代已失效的第一次 phase acceptance）；`decision-20261205-ti-j-rb.md` §4.3、§7；`derivation-w-live-4.md` §6、§7.1 |
| 基線 | **B4＝`058b19eebb58a0e421e9f1a0d14817353377b313`**；B3＝`9fefbb7`；回復集合只有 `058b19e` |
| **結論** | **G-RB：採用 B4，不執行回復。** 四個條件都成立（第 1 節），D-65 列出的回復觸發（沒有附出處的說明；AB-1、AB-5 的重新取得、pytest 或 audit 任一未成立）都沒有發生。B4 自本 record commit 起不再是暫定的，是交付的程式基線。**不判定 AB-1、AB-5、AB-9、AB-12、AB-13 或 OC-1**（屬 TI-J-DOC 之後的再判定）。本 record 不宣稱 DD-KB-7 v1.1 的新規則使模型引用。R-A、R-B 採納為之後契約的用語；**R-C 只揭露，12/12 前不作產品修改**（第 2 節）。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；沒有 acceptor 問題 |

## 1. G-RB 的四個條件（`derivation-spec-kb-v1.1.md` §5.3；phase acceptance-2 §6；D-65）

| # | 條件 | 判定 | 依據 |
| --- | --- | --- | --- |
| 1 | SPEC-KB v1.1 的 SIA closure 與 phase acceptance 已完成 | **成立** | SIA＝`audit/issue-96-c1-r1b.md`（agy，`Verdict: PASS`，0 finding，兼作 SIA，事件 455）。Phase acceptance＝`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`，ACCEPT、沒有附加條件；它自己寫定的生效條件是「commit 且 K-1 記錄時沒有不符」——事件 456 記錄 K-1：conversation id 只有一個、log 的 model 只有 `gemini-4-neon-medium`、與事件 455 沒有不符。第一次 phase acceptance 已失效（事件 452），本 record 不引用它 |
| 2 | W-LIVE-4 在 B4 上至少一次規劃滿足 `derivation-w-live-4.md` §7.1 | **成立** | Executor 的紀錄（G-RB 只需要這一項）：worklog `20261205-live4.md` §20、§22——S-E1、S-E2、S-E3 都是 `attached`，`citations` 非空（S-E1、S-E3：`KB-CWA-DUSK`、`KB-CWA-TERRAIN`；S-E2：`KB-CWA-DUSK`），重算的檢索包含每個被引用的 `doc_id`，可追溯到 KB-v1 的條目與 `source.url`，並記錄句子序號與 code point 起訖。另有 independent audit 的獨立核對：`audit/20261205-live4-c1-r1.md` §3.6 由 PlanResult 與 `kb-v1.json` 自己核對，**三個情境各自滿足 §7.1 第 2～5 項**；第 1 項的「真實 API」由 `run_a-live4.py` 沒有替換 `client_factory`、`usage()` 的實際呼叫與 token 計數支持，「程式等於 B4」由 worklog §16、§24 與派工者的 git 證據支持；`Verdict: PASS`（事件 462）。殘留的 NOT VERIFIED（EXPLAIN 實際收到的 `kb_excerpts` 不記在 PlanResult，由 `assemble._citations` 的強制推論）與 W-LIVE-3 相同，不影響本項 |
| 3 | W-LIVE-4 已在 B4 上取得 AB-1 與 AB-5 的實際執行紀錄（最低紀錄見 `derivation-w-live-4.md` §6 末段；§6 把 AB-1 分給 (b) 的 S-F1） | **成立** | 逐項見第 1.1 節 |
| 4 | B4 上全套 pytest 通過、私有檔計數 0（G-RB 時 HEAD 仍須「程式等於 B4」） | **成立** | `fs96`：全新 worktree、全新 venv，在 `058b19e` 上 `17382 passed`、exit 0（事件 450）。W-AB12-B4：在 `8ad5f8d`（`git diff --quiet 058b19e 8ad5f8d -- src app tests pyproject.toml .streamlit experiments` exit 0）的全新 checkout 與全新 `.venv` 上 `17382 passed`（worklog `20261205-ab12-b4.md` 第 42 行；事件 458），audit `audit/20261205-ab12-b4-c1-r1.md` `Verdict: PASS`（事件 461）。HEAD `2edd5bb`：`git diff --quiet 058b19e HEAD -- src app tests pyproject.toml .streamlit` exit 0；`experiments` 只多 `experiments/cwa_probe/results/probe-20261205-live4.json`（W-LIVE-4 允許的唯一新增，phase acceptance-2 §3：`experiments/` 不在 B3／B4 的定義內；它是不含程式的結構摘要，與 B4 之前已追蹤的 `probe-*` 摘要同類）。私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（派工者證據，HEAD `2edd5bb`；各事件皆 0）。HEAD 上的全套 pytest 沒有重跑（NOT RUN）；release gate 仍要求在合併時的 commit 上重跑（Bindings 第 5 節，第 3 節第 4 項） |

**D-65 的回復觸發**另外逐項核對：附出處的說明——有（第 2 項）；AB-1、AB-5 的重新取得——成立（第 3 項）；pytest——成立（第 4 項）；audit——SIA R1b、W-LIVE-4 audit、W-AB12-B4 audit 都已 closure 且 PASS，沒有未決的 R2。所以 D-65 的條件式 (B) 不觸發。

### 1.1 第 3 項的逐項核對

**AB-1**（OC-1 AB-1：Streamlit 上以一條來回行程完成 ①–⑧；Snapshot Mode 的結果須標示為 snapshot。最低紀錄 (i)：至少一次 (b) 的規劃在正式入口、Snapshot Mode 開啟下產生計畫結果頁，頁面上有 ①–⑧ 的各項，含 Planner 的說明區塊）：

- **正式入口與設定檔**：worklog §21 的啟動指令是 `app/main.py … -- --config ../live2-data/config-live4-b-20261205.json`（HR-12 的那一行），在程式等於 B4 的 HEAD `12b30ad` 上（worklog §16）。
- **來回行程**：S-F1 是 R1 來回（`derivation-w-live-4.md` §5.3）。
- **Snapshot Mode 開啟與標示**：按「規劃」之前讀回 `snapshot_mode_checked` true 並擷取；頁面標示「資料快照」。audit §3.1 第 9 列、§3.7 由擷取與讀回檔獨立核對。
- **結果頁的各項**（worklog §21、§25；擷取 S-F1-02～09 與頁面文字的 SHA-256 在 worklog §21）：路線確認區塊（路線引擎的資料快照、OSM 出處）；ETA 區塊（值 NOT RECORDED，依 §12.2 不進 git）；暮光終、加油、路況（規則 4 UNKNOWN：沒有路況事件來源）、逐段降雨機率的天氣表；規則 1～5 與計畫狀態 CONDITIONAL；Planner 的補充說明區塊；來源證據表。沒有追問，「規劃結束」。
- audit §3.7 獨立確認了開關、S-F1 的規則結果與 `EV-DUSK`／`EV-FORECAST`；S-F1 頁面上 Planner 說明區塊的存在是 Executor 的紀錄（擷取 S-F1-05 的 SHA-256 已記錄）。G-RB 第 3 項只需要 Executor 的紀錄（phase acceptance-2 §6 第 2、3 項的同一讀法），所以成立。
- **⑥ 的讀法**：依 `decision-20261205-oc1-judgement.md` R-J2，AB-1 不要求同一次執行中有可見的 ⑥，S-F1 沒有「出處」不影響本項。若 acceptor 改採另一種讀法，同一個 Streamlit 行程中的 S-F2（同樣是正式入口上的 R1 來回、Snapshot Mode 開啟）顯示了 `KB-CWA-DUSK` 的「出處」區塊（audit §3.6 末、§3.7），所以兩種讀法下本項都有紀錄。這不是 AB-1 的判定。

**AB-5**（OC-1 AB-5：依抵達時間查氣象署預報與民用暮光終，至少一次以真實授權碼取得的預報回應紀錄。最低紀錄 (ii)：當天 3 個回應都成功；至少一次規則 3 以當天的預報判定；至少一次規則 1 以當天的暮光終表判定）：

- **3 個回應**：G＝2026-12-05 當天 `probe.py` exit 0，3 planned、3 sent、3 個 `ok`，不重試（worklog §17；D-66）；結構摘要 `probe-20261205-live4.json` 進 git，不含授權碼與預報值。audit §3.4 獨立核對請求數、單一主機、授權碼只在 header。
- **規則 3 以當天的預報判定**：S-F1 規則 3 PASS，`EV-FORECAST` 的兩個回應 SHA-256 等於摘要（worklog §21；audit §3.7）；S-E2 的 PlanResult 為 `R3_NO_ALERT_IN_RANGE`（worklog §20），不是 `R3_OUT_OF_COVERAGE` 或 NO_SOURCE 類。
- **規則 1 以當天的暮光終表判定**：S-F1 規則 1 PASS（不是 `R1_DUSK_UNAVAILABLE`，後者會是 UNKNOWN），`EV-DUSK` 為 `A-B0062-001` 回應、SHA-256 等於摘要、南投縣的 G+1（worklog §21；audit §3.7）。

預報與暮光終都是**當天取得的快照**，結果是**資料快照**的結果，不是 live 或即時的結果；產品中的即時取得已依 D-61 放掉。

## 2. Routing signals（`audit/20261205-live4-c1-r1.md` §5）

### 2.1 R-A：PlanResult `explanation` 的讀取者

**裁決：採納。** 之後凡是以真實 API 執行並需要寫出「Planner 文字中使用了摘要的哪個內容」的契約（W-LIVE 類），MUST 在檔案與存取等級的條款中明寫：**Executor 與 Reviewer 可以讀 PlanResult 的 `explanation` 欄位（`planner_text`、`planner_text_status`、`citations`）**，只在自己的 context 中使用，不寫成新檔、不進 git；寫進 git 的只限經程式核對、不含數字的片段（沿用 `derivation-w-live-4.md` §12.1）。理由：§7.1 第 5 項要求文字描述，而 §8.3 第 3 項只把 `step6-live4.py` 寫成讀取者，兩者不一致；audit C-8 已判定 W-LIVE-4 的讀取在 L2 的內容範圍內、不是 finding，本 DA 同意，**W-LIVE-4 不追溯為違反，也不需要修改**。

- 目前沒有已規劃的新 W-LIVE 項目；本條作為 DA 撰寫之後任何 W-LIVE 契約時的用語（tracked item TI-WLIVE-WORDING）。
- 不改變 accepted 語義（契約用語的釐清，治理 §5.3 第 2 類）；不擴大任何私有路徑（`explanation` 是非地理欄位；由配速導出的值照舊不得寫出）。

### 2.2 R-B：`live4` 的命名規則

**裁決：採納，並作為 `derivation-w-live-4.md` §8「新檔名一律含 `live4`」的讀法。** 該句的意思是：**每一個新路徑（檔案或資料夾）至少有一個路徑段含 `live4`**；由已審查的工具決定檔名的輸出（例如 `probe.py` 的原始回應、`run_a-live4.py` 的 PlanResult）放在這樣的資料夾內即符合。之後的契約直接寫成「每個新路徑都有一個含 `<代號>` 的路徑段」。理由：該規則的目的是讓新檔落在 Reviewer 的可讀清單與雜湊範圍內（W-LIVE-3 F-1），以資料夾指定已達成；§8.2 與 §9.2 第 5 步本來就把輸出配置在 `live4` 資料夾中。audit C-2 判為一致、不是 finding，本 DA 同意；W-LIVE-4 不追溯為違反。不改變 accepted 語義。

### 2.3 R-C：Planner 的補充說明出現內部欄位名稱 `eta_typ`／`eta_safe`

**事實**（audit C-10；worklog §26 C-10）：S-E1、S-E2、S-E3 的 `planner_text` 含 `eta_safe`；S-F2 的畫面另含 `eta_typ`。固定模板（決定性）的說明沒有；規則 5 都是 PASS；這兩個是 SPEC-001 §4 的欄位名稱；沒有把保守估計稱為百分位數。可能的原因（DA 由程式推論，NOT VERIFIED）：EXPLAIN 的輸入本身以 `eta_typ`、`eta_safe` 為鍵（`src/moto_copilot/planner/llm/steps.py` 第 206～207 行），凍結的 `EXPLAIN_SYSTEM` 也以 `eta_safe` 稱呼保守估計（`src/moto_copilot/planner/llm/prompts.py` 第 259 行）。

**裁決：12/12 的功能截止前不作產品修改，只揭露。** 理由：

1. **沒有違反任何已接受的條款。** OC-1 的 AB、NFR、SPEC-001、SPEC-KB 與 root `CLAUDE.md` 的用語規則都沒有「Planner 文字不得出現欄位名稱」的要求；`ETA_safe` 沒有被稱為百分位數；Planner 文字在介面上標為補充說明，與固定模板分開。所以它是說明品質的問題，不是缺陷，也不是 H-3 的超出證據的陳述。
2. **不是 Must，修改會擴大範圍。** D-39 只允許 12/5 之後為 OC-1 剩餘的 Must 加功能；`DESIGN.md` §9.1 沒有這一項。新增「使用者可見文字不得含內部欄位名稱」的要求是新的 requirement，不能在本 record 中加入。
3. **每一條修改路徑的代價都不成比例**：
   - 改 `prompts.py`：它是 E2 的凍結檔（D-39），不可改。
   - 改 `explain_kb.py` 的提示：會使 HEAD 不再「程式等於 B4」，W-LIVE-4 在 B4 上的 AB-1、AB-5、AB-9 證據與 W-AB12-B4 都不再適用於交付的程式；需要新的 Spec、SIA、phase acceptance，以及 D-65 次數之外的新付費執行（RB-4）。
   - 改規則 5（Validator，H-4）：可能使更多說明被拒絕、不附加，直接削弱 AB-9 的證據。
   - 在介面上改寫模型輸出：改變 `app/`，同樣使 B4 的證據失效，並使畫面文字與 PlanResult 不一致。
4. 若之後要處理，須以新的契約承載（acceptor 決定是否需要；屬 Should／Future Work，不得寫成老師的要求，也不得擴大 Must）。本 record 不提出這個契約。

**揭露的位置與寫法（交 TI-J-DOC 的 derivation 寫定逐字文字）**：

- **`DESIGN.md` §12 Limitations**：新增一項——Planner 由語言模型產生的補充說明可能出現內部欄位名稱（例如 `eta_typ`、`eta_safe`），W-LIVE-4 的實際執行中觀察到；固定模板的說明、規則結果與計畫狀態不受影響；規則 5 不檢查這類識別字；本專案沒有修正，理由是功能截止與 EXPLAIN 提示屬 E2 的凍結檔；`eta_safe` 是保守估計，不是任何百分位數。
- **`DESIGN.md` §11 Results** 的 W-LIVE-4 段：以一句事實陳述記錄這項觀察（哪些執行出現、規則 5 PASS），不引用 Planner 的其他文句，不寫任何由配速導出的值。
- **`DESIGN.md` §12 的 Future Work**：可列「把說明中的欄位名稱換成使用者用語」為之後的改進（不是 Must）。
- `README.md`：不要求；若 TI-J-DOC 在 README 的結果摘要提到 W-LIVE-4 的 Planner 說明，同句加上「說明可能含內部欄位名稱，見 `DESIGN.md` §12」。
- 寫法的限制：只寫觀察到的事實，不寫成已修正或之後一定會修正；不把它寫成模型理解錯誤的證據；不引用含數值的 Planner 文字。

不改變 accepted 語義；在 OC-1 boundary 內（揭露是 AB-12「Results 只寫真實執行所得」與 §12 的既有範圍）。

## 3. 下一步（日期是上限，條件成立即可開始；D-38 硬期限 12/16，D-39 功能截止 12/12）

| 順序 | 項目 | Owner | 時點 |
| --- | --- | --- | --- |
| 0 | Commit 本 record；在 run record 記錄 G-RB 的結果：**採用 B4，不執行 revert**；B4 的完整 SHA 是交付的程式基線。**程式凍結於 B4**：Final Handover 之前，任何修改 `src`、`app`、`tests`、`pyproject.toml`、`.streamlit` 的 commit 都使 HEAD 不再「程式等於 B4」，使 AB-1、AB-5、AB-9、AB-12 在 B4 上的證據不再適用，所以除非 DA 另行裁決，一律不做 | Orchestrator | 立即（12/5） |
| 1 | **TI-J-DOC 的 derivation（含 TI-KB11-DOC）：目前不存在，必須撰寫。** 既有的定義只是範圍與時點：`decision-20261205-ti-j-rb.md` §7（「延到 G-RB 之後 derive，一張 Ticket 涵蓋 W-LIVE-3、DD-KB-7 v1.1（採用時）與 W-LIVE-4 的結果」）、`derivation-spec-kb-v1.1.md` §9（TI-KB11-DOC：`DESIGN.md` §7 與 Change Log 補上 DD-KB-7 v1.1、現況標記改為 B4；owner＝「DA（TI-J-DOC 的 derivation）」）、phase acceptance-2 §5 第 3 項、`decision-20261205-oc1-judgement.md` 第 127 行。撰寫者：**Design Authority**（新的 `gov-design-authority` 派工）。lane、Spec 版本（例如 SPEC-DOC v3 的修訂、單 Ticket fast path、agy R1 兼 SIA、phase acceptance）由該 derivation 判定，SIA 不得豁免。範圍至少包含：`DESIGN.md` 檔首、§3 對照表、§7（DD-KB-7 v1.1）、§9.7、§10、§11（W-LIVE-3 在 B3 上的結果；W-LIVE-4 在 B4 上的結果、情境的設計目的與「(a) 與 W-LIVE-3 逐字相同」（TI-L3-SCENARIO-DISCLOSE）、S-F1 沒有出處、支出的計入方法）、§12（R-C 的揭露、引用行為不保證）、§13 Change Log；README 的「目前狀態」「結果摘要」與執行步驟的現況標記由 `9fefbb7` 改為 B4；HR-12 與 TI-LIVE2-SUPERSEDED（`--config` 那一行改由 W-LIVE-4 在 B4 上承載）；HR-11 的 11 個指令引用 W-AB12-B4（audit 已 closure，事件 461）。寫法：只寫真實執行所得；資料快照不寫成 live；不寫「新規則使模型引用」「已改善引用」「AB-9 已完成」；不寫任何由配速導出的值；`ETA_safe` 不是百分位數；≥70% 的規則不是官方警特報；沒有 Google Maps 準確度的陳述；啟發式規則不寫成已驗證 | DA（derivation）；之後 `gov-executor`、agy、DA（phase acceptance）；Orchestrator | derivation 12/6（上限 12/8）；執行、audit 與 phase acceptance ≤ 12/13 |
| 2 | **AB 的再判定**（W-OC1-JUDGE）：AB-1、AB-5 改以 W-LIVE-4 在 B4 上的證據為準；AB-9 依 W-LIVE-4 的紀錄與已 closure 的 audit；AB-12 以 TI-J-DOC 之後的文件 subject 與 W-AB12-B4 判定；AB-13 加上 SPEC-KB v1.1 的 SIA／phase acceptance、TI-J-DOC 的 SIA／phase acceptance；之後判定 OC-1。**前提：TI-J-DOC 的 phase acceptance 已完成**。本 record 不預先判定任何一項 | DA（W-OC1-JUDGE 的再判定 record）；Orchestrator | TI-J-DOC 之後即開始；≤ 12/15 |
| 3 | **Final Handover 的準備**：在 acceptor 預定合併的 commit 上依 Bindings 第 5 節執行 release gate——全套 pytest、私有檔計數、diff 內沒有金鑰字串；README 的安裝或執行步驟若在 TI-J-DOC 中改變，實際重跑並記錄；全部 Ticket 依 orch-default §7 結案、每份 Spec 的 SIA 已 closure、phase acceptance 已完成的盤點，記入 run record | Orchestrator（紀錄）；Executor（需要重跑時） | ≤ 12/15 |
| 4 | Push、PR #71、合併、Issues 的關閉（含 #96）；Final Handover 的繳交 | **acceptor**（RB-1、RB-2） | 12/16 |
| — | TI-WLIVE-WORDING：R-A、R-B 的用語用在之後任何 W-LIVE 契約 | DA | 有新的 W-LIVE 時 |

**G-RB 之後的回復條款**（D-65、`derivation-spec-kb-v1.1.md` §5.3 末段）照舊有效：若之後有有效的 finding 推翻第 2 或第 3 項（例如在 TI-J-DOC 的 SIA 中），route 至 DA，依 D-65 以新的 revert commit 回復並修正已寫入的文件（D-39 允許 12/13～12/15 修錯）。目前 W-LIVE-4 audit 已 closure 且 PASS，沒有未決的觸發。

## 4. 給 acceptor 的問題；D-19

- **給 acceptor 的問題：沒有。** 採用或回復由 D-65 授權、由 DA 依寫定的條件判定；R-A、R-B 是契約用語；R-C 的揭露不改變範圍。
- **D-19（`decision-20261127-acceptor-authorizations.md` §9）：不適用**，本 record 沒有帶建議選項的問題。
- **保留給 acceptor、不能依 D-19 代答的動作**（§9 第 2 項；Bindings 第 2.6 節）：push、PR、合併、Issue 的關閉（RB-1）；Final Handover 的繳交（RB-2）；任何新的支出（RB-4）。
- acceptor 可以推翻的既有讀法照舊：R-J2（AB-1 是否要求可見的 ⑥；第 1.1 節已說明兩種讀法下都有紀錄）、R-L3-1（情境設計的讀法）。若 acceptor 之後要求修正 R-C，那是新的契約（第 2.3 節第 4 項）。

## 5. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** G-RB 的條件、回復集合與判定者都由 D-65 與 `derivation-spec-kb-v1.1.md` §5.3 寫定，本 record 只依證據套用。R-A、R-B 是契約用語的釐清（治理 §5.3 第 2 類）；R-C 的裁決是不修改、只揭露，沒有新增 requirement。
- **Boundary**：在 OC-1 boundary 內（D-65 涵蓋 G-RB；揭露屬 AB-12 與 `DESIGN.md` §12 的既有範圍）。
- **Escalation：沒有。** E-DA/D1 不成立：四個條件都能以紀錄與 audit 裁決；R-C 的選項後果不同，但凍結檔（D-39）、功能截止、B4 證據的失效與 Must 的範圍足以裁決。E-DA/D2 不成立：本 DA 先前的決定（SPEC-KB v1.1 的 derivation 與 phase acceptance-2、`derivation-w-live-4.md`）沒有被 FA ruling 或經 route 的 Reviewer finding 推翻；W-LIVE-4 audit 的 R-A、R-B 是契約用語的建議，audit 本身判定 W-LIVE-4 符合契約。

## 6. 受影響的 work items 與 evidence

- **SPEC-KB v1.1**：B4 採用，DD-KB-7 v1.1 交付；SPEC-KB v1 phase acceptance 的範圍照舊。
- **W-LIVE-4**：結果被採用（屬交付的程式）；F-1 已補記、F-2 照現狀接受（事件 462）。
- **W-AB12-B4**：結果可被 TI-J-DOC 與 AB-12 的再判定引用（audit closure，事件 461）。
- **W-LIVE-2**：在 B3 上的 AB-1、AB-5、HR-12 證據改為歷史紀錄，由 W-LIVE-4 取代（TI-LIVE2-SUPERSEDED，`decision-20261205-ti-j-rb.md` §10）；evidence 保留、不碰。
- **TI-J-DOC／TI-KB11-DOC、W-OC1-JUDGE、release gate**：第 3 節。
- **Run record**：G-RB 的結果、程式凍結的指示、TI-J-DOC 的派工。

## 7. 執行紀錄

- **沒有使用 Bash**：唯一一次嘗試被 harness 拒絕（set-up 超過 Windows shell 的長度限制）；派工也要求不執行程式。只用 Read、Grep、Glob、Write。git 的結果、`fs96`、私有檔計數與雜湊都是派工者、Orchestrator 或 Executor 的證據，沒有獨立重算。
- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md`（全文）；治理本文 §3.6、§5.3 與節標題；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`（全文）；`derivation-spec-kb-v1.1.md`（節標題與 §5.3、§9 的相關行）；`derivation-w-live-4.md`（第 1～145 行、第 233～473 行）；`audit/20261205-live4-c1-r1.md`（全文）；worklog `20261205-live4.md`（第 304～556 行與節標題）；run record 事件 456～462；`decision-20261205-ti-j-rb.md`（第 55～162 行）；`decision-20261205-oc1-judgement.md`（R-J2、TI-J-DOC 的行）；`decision-20261205-spec-doc-v3-phase-acceptance.md`（以 Grep）；`decision-20261127-acceptor-authorizations.md`（§9、D-39、D-65、D-66）；`audit/20261205-ab12-b4-c1-r1.md`、worklog `20261205-ab12-b4.md`（以 Grep）；`outcome-contract.md`（AB-1、AB-5、AB-9～AB-13、C-1 的行）；`DESIGN.md`、`README.md`（節標題與以 Grep 取得的行）；`src/moto_copilot/planner/llm/`（以 Grep）；`tests/`（以 Grep：`cwa_probe`、`ls-files`）與 `tests/test_e2_freeze.py` 第 440～464 行。每一次搜尋都指定明確的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑；沒有執行程式、測試、網路或 API；沒有支出；沒有修改本檔以外的任何檔；沒有 stage 或 commit；沒有派工 subagent。本檔不含由配速導出的數值、時刻、餘裕、涵蓋度數字、座標、行程代號、OS 使用者路徑或金鑰。

Decision: G-RB — 採用 B4（`058b19eebb58a0e421e9f1a0d14817353377b313`），不回復 B3：(1) SPEC-KB v1.1 的 SIA（R1b PASS）與 phase acceptance-2（事件 456，K-1 無不符）成立；(2) W-LIVE-4 的 S-E1～S-E3 各自滿足 §7.1（Executor 紀錄，audit 獨立核對、PASS）；(3) S-F1 在正式入口、Snapshot Mode 下完成 R1 來回的結果頁（AB-1），3 個氣象署回應成功、S-F1 的規則 1 以當天暮光終表、規則 3 以當天預報判定（AB-5）；(4) `17382 passed`（`fs96` 與 W-AB12-B4）、HEAD `2edd5bb` 程式等於 B4、私有檔 0；D-65 的回復觸發都沒有發生；程式自此凍結於 B4；不判定任何 AB 或 OC-1，不宣稱新規則使模型引用；R-A、R-B 採納為之後契約的用語；R-C 只在 `DESIGN.md` §11、§12 揭露，12/12 前不作產品修改；TI-J-DOC（含 TI-KB11-DOC）的 derivation 尚不存在，由 DA 撰寫（12/6，上限 12/8），AB 再判定 ≤ 12/15，release gate ≤ 12/15，RB-1／RB-2 屬 acceptor；沒有 acceptor 問題、D-19 不適用；不改變 accepted 語義；沒有 escalation。
