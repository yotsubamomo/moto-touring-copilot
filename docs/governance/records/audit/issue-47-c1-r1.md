# Issue #47 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-E2 v1（`a6af290`，含 §14 CL-E2-1～CL-E2-5）→ Issue #47；兩份 `decision-20261127-e2-number-consistency-qda.md`、`decision-20261127-e2-obs-nc-qda.md` 同屬契約 |
| Subject BASE | `442c42009132e7af169418bbd13d65f139bc5a41` |
| Subject HEAD | detached HEAD `9de1ed19c20123c5f32c4a43a275e8812fe521d5`；本 worktree `cx47r1` |
| 實質受審 commits | `59c1eee`（計畫）＋`2eb0caf`（測試）；其他四個 commits 只有 worklog／run record |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex），依 Bindings m7 在 2026-11-30 前保留的 O-6 機制 |
| 日期 | 2026-11-27 |
| 高風險 | H-3；依 `decision-20261117-high-risk-categories.md` §5 核對 |
| 派工事件 | `docs/governance/records/run/run-20261127-oc1-run7.md` 事件 **14**。事件 5～14 實際排在該檔 §2 的表內；§6 的事件表目前只到 4，本 record 以事件 ID 識別 |

## 1. Assurance：independence 與 model diversity 分開陳述

| Independence property | 本次滿足方式與證據邊界 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread；沒有繼承 Executor 的對話或推理。Pack 的 concerns、worklog、Executor finding 全部視為待驗證主張，自行從 subject 檔案、契約、diff 與測試形成判斷；沒有委派 subagent |
| Verifiable binding | 機制依 Bindings §3.3（O-6 引用 m3）及事件 14。**本 Reviewer NOT VERIFIED**：本次全程 rollout、model／effort／sandbox、存取紀錄及原樣搬移雜湊，依派工說明由 dispatcher 在 return 後核對並追加 run record；沒有讀取 worktree 外的 rollout。正式採用本 record 前仍須完成該 dispatcher gate，並非要求新增使用者批准 |
| Autonomous access | 在此 worktree 自行讀取原始計畫、測試、治理與契約、Git 歷史及 diff，自行執行指定 pytest、指紋及突變檢查；pack 沒有限制內容審查範圍。所有明確檔案存取均在 worktree 內；私有資料禁令仍適用 |
| Self-written record | 本檔由此 Reviewer 自行寫入；沒有請 Executor 代寫或改寫。只新增本檔，未 stage／commit；dispatcher 應依 Bindings 原樣搬移並核對 SHA-256 |

Executor 的實際 model 依 run record 事件 13 所載 dispatcher 觀測為 `claude-opus-5-5`／`high`，130 則；該 observation 是可引用的正式紀錄，本次未重新取得其外部 transcript。Primary 為 **Codex**；事件 14 宣告的 dispatch mapping 是 `gpt-6.1-sol`／`high`，但宣告不是實測 binding。本 Reviewer 沒有可獨立核對的全程 model-version evidence，留待 dispatcher：**no model diversity claim**。Independence 的內容審查與 binding 採用條件不互相替代。

## 2. Findings 與 disposition

### R1-47-01（對應 Executor F-47-1）— Low／non-blocking

**問題：轉寫編輯說明及 traceability 不完全一致。** 計畫 `experiments/e2/ANALYSIS_PLAN.md:14` 宣告「只作下列編輯處理」，但 §7 的三個狀態格還有未列入的編輯：`:256` G2-2 的「—」變成「本檔」；`:259` G2-5 省略「A-4 的」；`:260` G2-6 省略「（SPEC-R1 NV-1）」。來源為 SPEC-E2 `derivation-spec-e2.md:105`、`:108`、`:109`。Worklog `issue-47.md:117` 及 `:178` 的「逐字」描述也須連同 §10 的 F-47-1 才能完整理解。

**判定依據及風險：** §6.1 要求只轉寫，適用治理 §4.3 的 evidence traceability。這三處屬文件一致性缺陷，但未改變任何 gate 條件、BLOCKED 原因、acceptor authority 或分析判定；G2-2 也沒有寫成 accepted／PASS。計畫 `:251` 清楚界定為來源的歷史狀態，完整來源可由 §7 標題及 G2 ID 找到；測試 `tests/test_e2_analysis_plan.py:44`～`:58` 公開列出這些差異，並未隱藏。沒有足以阻擋本 Ticket 的實質契約影響，故為 Low／non-blocking，並非對分析方法變更的豁免。

**Required fix／disposition：** 本 cycle 保留現狀並以本 finding 明確限定「逐字」主張，不延長 cycle。後續若有已授權的計畫編修，應還原來源文字，或使 §0 的編輯清單與實際轉寫及 worklog 一致；同時調整對應封閉替換清單。**Owner：Design Authority（依 AP2-10 決定版本處理），Executor（獲派後執行）**。本 record 不授權直接改動 `E2-AP-v1`，也不自行判定任何新版本已接受。

### R1-47-02 — Low／non-blocking

**問題：部分自動檢查只確認 token，不能支持完整語義一致性的推論。** 測試 `tests/test_e2_analysis_plan.py:355` 檢查 OR-5 的規則 1 等文字，未檢查規則 2 整句；`:405` 的 GR-3 檢查未確認三組 TI 一致性整句；`:169` 只要求同一行存在否定詞，會放過同一行另加的肯定 P90 宣稱。

**自行重現：** 在 worktree 內的暫存複本，分別刪去計畫 `:93` 的 OR-5 規則 2、把 `:237` 的「同一段任務說明 TI」改成「不同的任務說明 TI」、另加同一行的否定與肯定 P90 句；重播全部 115 個非突變測試案例，三者皆未失敗。細節見 §6。這說明檢查的上限，不表示 subject 含這些違反。

**判定依據及風險：** 治理 §4.4 的完整 acceptance evidence 審查不能只接受綠燈。原計畫這些句子經本次人工對照均符合契約；E-2 所列具名檢查存在，文件 AC(6) 亦有實體對照表。契約未要求測試能捕捉一切可能文字變造。本次內容證據充分，故屬 Low／non-blocking 的回歸保護限制，而非現存計畫的 blocking defect。

**Required fix／disposition：** 建議後續已授權的測試維護時補上 OR-5 規則 2、GR-3 完整句的來源比較，以及同一行相反宣稱的突變案例；**owner：Executor，由 Orchestrator 在合法後續範圍派工**。本 cycle 以人工核對補足，保留此限制，不延長 cycle，不建立新 gate。

沒有 blocking finding；沒有需要本 Reviewer 自行補寫契約才能判定的 design ambiguity。

## 3. Subject、契約與範圍核對

執行 `git rev-parse --show-toplevel`、`git rev-parse HEAD`、`git rev-parse 442c420`、`git branch --show-current`、`git status --short`、`git log --oneline 442c420..9de1ed1`、`git log --format='%h %aI %s' 442c420..9de1ed1`。起始狀態乾淨、detached HEAD；BASE／HEAD 如檔首。`59c1eee` 日期為 **2026-11-27 09:15:20 +0800**，與計畫寫定日期相同。

`git diff 442c420..9de1ed1` 共 100824 bytes；自行讀取新增檔全文並以 inline Python／`subprocess.check_output` 核對 diff 新增行恰等於已讀的工作檔：計畫 288 行、測試 560 行、worklog 246 行。Run record 的既有檔 diff 亦逐段讀取。`git diff --name-only`／`--numstat` 為：

| 路徑 | 變更 | 歸屬 |
| --- | --- | --- |
| `experiments/e2/ANALYSIS_PLAN.md` | +288 | E2-1 交付物 |
| `tests/test_e2_analysis_plan.py` | +560 | §6.0 DD-E2-4、E-2 允許的測試 |
| `docs/governance/records/worklog/issue-47.md` | +246 | Executor worklog |
| `docs/governance/records/run/run-20261127-oc1-run7.md` | +5／−1 | Orchestrator record-only |

因此 **`docs/governance/` 外恰為計畫及測試兩個檔案**。逐 commit 執行 `git diff-tree --no-commit-id --name-only -r <commit>`：`59c1eee` 只有計畫、`2eb0caf` 只有測試、`e1e3df8`／`a944bd5` 只有 worklog、`0ac0490`／`9de1ed1` 只有 run record。後二者並非 Executor 越界修改。

以下 `git diff --exit-code` 均沒有 delta、exit 0：

```text
git diff --exit-code 442c420..9de1ed1 -- src app experiments/e1_lite experiments/freeze DESIGN.md README.md pyproject.toml .gitignore CLAUDE.md AGENTS.md .claude
git diff --exit-code a6af290..9de1ed1 -- docs/governance/records/decisions/derivation-spec-e2.md
git diff --exit-code 59c1eee..9de1ed1 -- experiments/e2/ANALYSIS_PLAN.md
git diff --exit-code 2eb0caf..9de1ed1 -- tests/test_e2_analysis_plan.py
```

`git diff --check 442c420..9de1ed1` 無輸出、exit 0。沒有改動 FM-6、E1 計畫、凍結清單、production 或指定唯讀文件。

以 inline Python 的 `hashlib.sha256`／`rule_t_file_sha256` 自行重算：

| 產物 | SHA-256（LF／規則 T；工作檔與 HEAD blob 相同） |
| --- | --- |
| E2 計畫 | `aa5f6d20152c38cb6090368359561dc6067ff90b7a1e309fee138a8109040f7a` |
| 新測試 | `7688942e2729cb2f3ebeeb62d13569cb133ad9c6b6e1a466621a315c077ba113` |
| OC-1 | `f5119e4855dce72fca6497df16841191a05bdf9c47b405856dc49b991c302416` |
| SPEC-E2 | `e7b471037f338b0c074b51bb3a1773fb16424e2064a45449dd5a5e40b090f0cd` |
| CL-E2-2 完整 decision record | `a5f15a4770f3c86e09f16772c717a7f705697ac44337451b805ed479b7dfe124` |
| CL-E2-3～5 完整 decision record | `9952cfc80c66e97c1410e5b92799ed3058b94ac9d4bdd4db8f4cc881fa9f3873` |

**Issue #47／C-4：** 以 SPEC-E2 §6.0、§6.1 各自去掉首尾空白後，用兩個 LF 連接，再以兩個 LF 接上 pack 提供的完整引用行；無開頭或結尾 LF，UTF-8 雜湊為 **`3144a0aced9d8eb2f06c0e98f75e548604ac631da84b443ebcea652ff2ba91f3`**，與 pack 的 verbatim body 及 run record §4 相同。初次重建因 PowerShell stdin 字元編碼未固定而未得到有效比較；設定 `$OutputEncoding=[System.Text.UTF8Encoding]::new($false)` 後重跑成功。全程在記憶體操作，未連網，未儲存 Issue 複本。這驗證的是提供的內文及紀錄一致性，不是 GitHub 的目前狀態。

讀取依據包括 root `CLAUDE.md`、Reviewer definition、Bindings m7 及其引用的 m3 O-6（`git show 7bc8a5a:docs/governance/project-bindings.md`）、治理 §2.3、§2.4、§3.8、§4.1～§4.7、Implementation Profile §6～§7、orch-default §7；OC-1 適用條款；SPEC-E2 §4、§5、§6.0、§6.1、§8、§10、§14；兩份 E2 decision records 的裁決與 AC；H-3 definition／最低核對範圍。另讀 `DESIGN.md` §6.2、§6.3、§9.1、requirements proposal 的課程架構與誠信要求、SPEC-RESOLUTION-001 §3.1／§3.4；SPEC-E1 derivation §6.1、phase acceptance §2 與 E1 計畫／測試的格式先例、freeze-preparation §1.2、first-run derivation §6 的 G-E2。這些引用沒有被用來擴張本 Ticket 的 Must。

## 4. 計畫本體逐項核對

下表的行號均指 `experiments/e2/ANALYSIS_PLAN.md`。結論限於文件轉寫，不是實驗或產品驗證。

| 契約項目 | 原始檔證據與獨立核對 | 結論 |
| --- | --- | --- |
| Scope／檔首 | :3 恰一次有效 `plan_id: E2-AP-v1`；:4 日期；:5 不變性與凍結前新版本；:6～:7 Spec／OC-1；:25～:28 Q-E2-NC 已裁決、AQ-E2-1～3 待 acceptor | 符合 |
| DD-E2-1～3 | :34～:44 的 v1 範圍、時間不變題、跨時段不出題、真實行程不在 v1，符合 §5 及 CL-E2-2 的讀法；不把 AQ-E2-1 未答解讀為 G-13 解決 | 符合 |
| AC(1)：AP2-1 | :108～:116 三張表與 N、N_F、N_I／三個 N；主要表在 `N_weather_real` 題目上重新計數，只有它用於 H2 | 符合 |
| AC(1)：AP2-2 | :118～:131 八項指標、FEASIBLE／CONDITIONAL 拆分、違規率零分母不適用、狀態分布含 no_answer、分數與題數、聯合呈現及 VP-D1 交叉引用 | 符合 |
| AC(1)：AP2-3 | :133～:135 缺項集合、三項規則映射、unknown_items、UNKNOWN 或 null、暮光終必須 null、適用任何 outcome | 符合 |
| AC(1)：AP2-4／CL-E2-2 | :137～:153 NC-1～NC-7 與 decision record §3.2 儲存格逐字一致；只讀結構化 civil_dusk_at、Oracle 雜湊前提、五類互斥判定、含日期時區的不到 60 秒、逐表逐組分數、零分母、另列兩個計數、門檻 5、H2 排除、欄名及常數凍結位置。A3 一律 null／不適用，不寫 0% 或 100% | 符合 |
| AC(1)：AP2-5 | :155～:157 只計時間相容的真實行程，v1 不適用 | 符合 |
| AC(1)：AP2-6／OR-6 | :159～:166 來回題的兩個數、各附分母、真實與模擬兩列、刻意差異揭露、不是 Over-refusal、跨時段未納入；:98～:100 凍結時由 Oracle 計算 | 符合 |
| AC(1)：AP2-7 | :168～:176 少於 5 題證據有限；A3 對 A1、A2 同時嚴格比較兩指標；支持／不支持／有限不下結論三種情形；精確分數比較；Over-refusal 只列題數；沒有顯著性宣稱；NC 不影響 H2 | 符合 |
| AC(1)：AP2-8 | :178～:180 逐題 A1→A2→A3、run_order、80% 提醒、下一次將超額時停止；US$30 未核准；因預算或 RN-6 停止只計三組全完成題目；原訂與實際題數及 P-10 不降標 | 符合 |
| AC(1)、AC(4)：AP2-9 | :182～:208 E2 ID／雜湊及 E1 ID；CR-01／GR-3／GR-4／KB 揭露；模擬預報與封路標示；凍結路線的主張範圍；跨時段未驗證；雨門檻、百分位與 OR-9 限制；合成輸出標題。NC-D1～6 與 decision record §3.3 逐字相同，D-A3-1／VP-D1 有交叉引用 | 符合 |
| AC(1)：AP2-10 | :210～:212 版本、寫定日期、題庫凍結前由 DA 以新版本／decision record 改動、正式執行開始後不改 | 符合 |
| AC(2)：EA-2 | :46～:56 三類及全部子類，no_answer 不進分子、照常進 N／N_F／N_I 並另列分布；NC 分母例外有明確說明，符合 CL-E2-2 §3.4 | 符合 |
| AC(2)：OR-2／OF-1～7 | :60～:72 逐項對照來源；期望不可行、出發／抵達限制、暮光終、油量與站名、UNKNOWN、dusk null 條件未改。拒答／無答案不判事實；揭露營業時間與自己宣告時間的限制 | 符合 |
| AC(2)：OR-3、OR-5、OR-9 | :74～:96 方案 A／B、跨入路段、最高 PoP、無鄉鎮不當低風險；OR-5 狀態表及規則 2／3／4／missing_items／不符停止均在。規則 1 依 CL-E2-4 有預設及無休息兩組時長、L／k／R、已知與未知暮光終、等號界線、依賴休息的題目拒收；:102～:104 只獨立程式碼、共用輸入、檢查策略遵守而非策略正確性 | 符合 |
| AC(3) | :214～:225 明列跨預報時段未驗證、未測到的兩種規則 3 情況（單向 FAIL 保留真實預報沒有時的條件）、無真實行程／抵達誤差不適用、數字一致率依 CL-E2-2。:222 D-A3-1、:223 VP-D1 引號內全文與 decision record 及 SPEC-E2 §14 相同；沒有剩餘「數字一致率未定義」用語 | 符合 |
| AC(3)：整體流程 | :227～:247 CR-01 三項、GR-3 三組相同 TI／位置與 A3 三步注入、GR-4 A1／A2／A3、主程式工具注入／非第 08 行迴圈、KB 現況、程式與模型填值差異；未把差距全部歸因於 Validator | 符合 |
| AC(5) | 全文人工閱讀及 pattern checks：沒有行程代號值、座標、私有檔名／路徑、憑證；只有寫定日期，無具體時刻。公開的程式／契約文件引用不是私有路徑 | 符合 |
| AC(6) | `worklog/issue-47.md:87`～`:117` 的對照表涵蓋檔首、§0～§8、各 AP2／OR／DD 與 CL-E2-2／3／4／5。這是文件證據，由本 Reviewer 直接核對；worklog :74 如實註明此項沒有自動測試 | 符合；逐字主張的三處例外見 R1-47-01 |
| G2-1～18 | :249～:274 的 18 列條件及「能否只以合成完成」與來源逐列相同。狀態不同者恰 G2-2／5／6／12；G2-12 去除私有路徑符合 AC(5)，前三處見 R1-47-01。沒有轉寫 acceptor 的決定 | 內容符合；Low 編輯差異已處置 |

## 5. Executor concerns 的逐項處置

| 項目 | 分類與理由 |
| --- | --- |
| C-1 | 已解決：事件 12 的 dispatch error 由 `2eb0caf` 補上 repo 測試。§6.0 明確允許此檔，不能用原 brief 的錯誤限制否定測試；本次按實際程式與執行結果判斷 |
| C-2 | **Within contract**：§6.1 範圍要求 OR-5，而 §14 明定衝突以 clarification 為準；CL-E2-4 的對象包含 OR-5。即使摘要只列 CL-E2-2／3／5，照有效 OR-5 轉寫是必要的，沒有新增設計 |
| C-3 | **Within contract**：計畫 :251 明示來源寫定時的歷史狀態及日後查 run record；G2-1 的待 Issues 原文不是目前 frontier 的宣稱。§6.1 沒有要求計畫成為即時 tracker，也不應擅自把建立 Issue 的 acceptor 指示寫成計畫決定。G2-2 的額外編輯另見 R1-47-01 |
| C-4 | **此次已離線核對**：內文重建雜湊與 pack／run record 相同，見 §3；不聲稱已讀取目前 GitHub Issue |
| C-5 | **Within contract**：§5 的 Oracle 較寬與自由文字範圍、§6 的 CR-01／GR-3／GR-4／KB、§8 的用語與啟發式限制，都可追溯 SPEC-E2 OR-2／OR-9／RN-4／RN-6／§4.1／E-7 及引用的 DESIGN §6.3。AC 是最低驗收列舉，並未禁止忠實重述適用契約；沒有改變數值、條件、AC 或 Must。E1 先例只佐證文件做法，不取代此判斷 |
| C-6 | **Within contract 的 HOW**：交付內容與可改位置、UTF-8／LF／雜湊均正確；契約未指定必須用某一寫檔工具。Heredoc 本身不是內容缺陷。本次未取得原始工具拒絕紀錄，不能驗證拒絕原因或其當時執行細節；這部分是 dispatcher 的執行紀錄核對事項，不從 worklog 的自述認定工具拒絕已驗證 |
| F-47-1 | **Defect，Low／non-blocking**：獨立確認並保留，見 R1-47-01；不照單接受 Executor 的 severity 或 Orchestrator 摘要 |

上述項目沒有尚待 DA 裁決才可完成本次內容審查的具體契約問題。R1-47-01 的日後版本處理仍歸 DA，不能由 Reviewer 或 Orchestrator 自行改寫 AP2-10。

## 6. 自行執行的檢查與 verify-the-verification

所有命令工作目錄都是此 worktree；使用 PATH 上的 `python`，沒有直接指定虛擬環境執行檔，未更改 `PYTEST_DEBUG_TEMPROOT`。先以 `python -c` 讀取 `sys.executable` 與既有 temp root，只檢查解析後是否位於 `Path.cwd()` 內，兩者皆 **True**；Python **3.11.2**。完整套件兩次執行使用 pytest 各自的暫存目錄；新增測試亦沒有網路／API／LLM client 路徑。

| Command／檢查 | 實際結果 |
| --- | --- |
| `python -m pytest -q` | **10664 passed in 559.03s (0:09:19)**，exit 0；沒有 failed／error／skipped／xfailed／xpassed |
| `python -m pytest -q tests/test_e2_analysis_plan.py -v` | **122 passed in 0.21s**，exit 0；pytest 9.2.0，collected 122 |
| `python -m pytest -q -rxX` | **10664 passed in 539.49s (0:08:59)**，exit 0；沒有 failed／error／skipped／xfailed／xpassed，沒有 xfail／XPASS 摘要 |
| `rg` marker／字詞掃描（精確命令如下） | 無 skip／skipif／xfail marker 或呼叫（marker regex 無命中、exit 1；字詞掃描 exit 0）。以 AST 再查相關 Attribute／Name，僅命中 `tests/test_planner_pln5.py:479`、`:485`、`:487`，讀原文確認是排除 docstring 的區域集合 `skip`；其餘文字命中是註解／測試名稱 |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 僅計數 | **0**；沒有列出或探測該等實體路徑 |
| inline Python：`code_fingerprint(Path.cwd())` 與凍結清單比較 | **16 個檔，完全相同**；只讀追蹤中的程式位元組，沒有執行 experiments 檔案 |
| inline Python：`manifest_violations(manifest)` | **[]** |
| `rule_t_file_sha256`：E1 分析計畫 | **`1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`**，等於凍結清單 `analysis_plans.e1.sha256` |
| `rule_t_file_sha256`：`experiments/freeze/FM-20261120-01.json` | **`5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`**，與契約／worklog 記錄一致 |
| `git ls-files --eol -- experiments/e2/ANALYSIS_PLAN.md tests/test_e2_analysis_plan.py` | 兩檔均 **i/lf w/lf**；嚴格 UTF-8／無 BOM／結尾換行另由新測試通過 |
| inline Python：呼叫新測試的八個 `check_*` | plan_id、行程代號、座標、私有樣式、日期時刻、未定義措辭、受限用語及已驗證／僅本機宣稱的違反清單皆 **[]**；人工閱讀補足其 pattern 上限 |

```text
rg -n 'pytest\.mark\.(skip|skipif|xfail)|pytest\.(skip|xfail)\s*\(|unittest\.(skip|skipIf|skipUnless)|@(skip|skipif|xfail)\b' tests
rg -n 'skip|xfail' tests
```

**AC→test 表的實際涵蓋。** 已閱讀全部新測試，核對 worklog §5 的測試名稱及 parametrize 數：AC(1) 的 40 個條件、7 個 NC 儲存格，AC(2) 的 7 個 EA 子類／7 個 OF 儲存格及 OR 檢查，AC(3) 的 5 個限制句／6 個 NC-D 儲存格／兩個固定揭露，AC(4) 的 13 個用語，以及檔首／status／隱私／G2／E-7／7 個突變，均確實執行所列斷言，合計 122。來源比較確實讀 tracked spec／QDA，並非僅以測試內另一份同文自證。G2 測試有四項封閉替換，故它通過不代表所有狀態逐字相同；AC(6) 是人工文件證據，不能稱已自動測試。OR-5、GR-3、E-7 的語義上限見 R1-47-02。

**本 Reviewer 的獨立突變。** 以 PowerShell UTF-8 here-string 傳給 `python -`（不建立腳本檔），`runpy.run_path('tests/test_e2_analysis_plan.py')` 載入測試；用原有 `PYTEST_DEBUG_TEMPROOT` 之下的 `TemporaryDirectory` 各寫一份計畫複本，再把測試函式的 `PLAN` 全域值指向該複本的讀入文字，展開 parametrize 並呼叫全部 **115 個非突變案例**。沒有重跑其 7 個既有突變案例來充作獨立證據；正式 pytest 已涵蓋那 7 個。原本 115／115 通過，恢復原文後仍 115／115 通過；追蹤中的計畫與測試均未改動。我的座標 sentinel 僅使用明確虛構、接近零的 **0.1234, 0.5678**。

| 暫存突變 | 結果（失敗的原測試） |
| --- | --- |
| M1 新增接近零的座標 | 抓到：`test_ac5_no_coordinates` |
| M2 NC-3 不到 60 秒改成不到 61 秒 | 抓到：`test_ap2_4_nc_definitions_are_cl_e2_2_verbatim` |
| M3 刪除 NC-D6 | 抓到：`test_ac3_nc_disclosures_are_cl_e2_2_verbatim` |
| M4 刪除 VP-D1 全段 | 抓到：`test_ac3_vp_d1_is_verbatim` |
| M5 H2 嚴格高於改成高於或等於 | 抓到：`test_ac1_conditions_are_in_their_ap2_item` |
| M6 OR-5 已知暮光終的 PASS 界線 ≤ 改成 < | 抓到：`test_or5_rule_1_follows_cl_e2_4` |
| M7 G2-4 刪去 FAIL／UNKNOWN 確認要求 | 抓到：`test_freeze_conditions_g2_1_to_g2_18_match_spec_section_4_4` |
| M8 刪除 OR-5 規則 2 整句 | 未抓到，115／115 仍通過；R1-47-02 |
| M9 GR-3 同一段 TI 改成不同 TI | 未抓到，115／115 仍通過；R1-47-02 |
| M10 同一行混入否定及肯定 P90 宣稱 | 未抓到，115／115 仍通過；R1-47-02 |

以上計數全部是文件／測試的技術檢查，**不是 E2 的結果**。暫存複本已隨 context manager 清除。

## 7. H-3 與共通規則的結論

| 必核項目 | 證據與判斷 |
| --- | --- |
| 結果／狀態可追溯 | 計畫沒有 E2 執行結果、觀測數字、驗收 PASS 或已驗證能力的主張。PASS／FAIL 出現於預先定義的 Oracle 規則、題型及凍結條件，並非實驗結果。AQ／BLOCKED 的來源為 SPEC-E2 §4.4／§10／§14，run record 事件 9 未回答 AQ；歷史狀態及三處編輯差異的限制已明示。Worklog 的通過數是 self-verification，不能取代本次結果 |
| 保留行程 gate | 無新產品執行路徑；計畫 :26、:42～:44、:270 明列 v1 無真實行程、G-13 未解、解封需 acceptor；未嘗試取得資料 |
| 合成／技術結果與正式結果分離 | 計畫 :197、:251、:288 有合成標示／不得冒充規則；新測試只讀四份 tracked 文件，唯一寫入是 tmp_path 的合成突變。沒有資料 fixture、正式題庫、E2 凍結或結果產物 |
| 受限宣稱 | :191～:193、:280～:288：保守估計不是 P90／百分位；≥70% 不是官方警特報；沒有配速勝過 Google Maps 的主張；GR-1／BK-5／60 秒／門檻 5 均沒有驗證；沒有折返啟發式已驗證或檔案只留本機的宣稱。OR-9、D-A3-1、VP-D1、NC-D1～6 均保留限制 |
| E-1～E-8／FM-6 | E-1 的本次完整執行摘要見 §6；E-2 具名測試及 AC(6) 文件對照如實區分；E-3 全部新增值為合成技術 sentinel；E-4 新測試無網路／LLM／client；E-5 既有測試未修改；E-6／E-7 如本節；E-8 的兩個實質檔及 record-only 歸屬見 §3；FM-6、E1 計畫與凍結清單核對一致 |

本 audit 僅覆蓋 AB-11 中 E2-1 的分析計畫寫定與日期部分；沒有宣稱 AB-11 整體完成、SPEC-E2 SIA closure、DA phase acceptance、真實凍結或正式 E2 完成。

## 8. NOT VERIFIED／NOT RUN 與 required authority

| 項目 | 原因與 required authority |
| --- | --- |
| 本次 Reviewer 的 binding、全程實際 model／effort／sandbox 及存取紀錄、record 原樣搬移 | **NOT VERIFIED by Reviewer，pending dispatcher**。證據在本 worktree 外，明令不得取得；dispatcher 依 Bindings §3.3(3)、事件 14 在 return 後核對／記錄。未通過該 gate 不得把本 record 當成有效 formal closure |
| Executor 外部 transcript、舊暫存 verify47 腳本及 C-6 原工具拒絕細節 | 本次 **NOT VERIFIED**；只引用已追蹤的 dispatcher 事件 13，不讀外部路徑。required authority／執行者＝dispatcher（執行紀錄核對）；目前 subject 的內容及測試已自行檢查，不依賴舊腳本結果 |
| 真實騎乘、研究用配速表內容及由其導出的人工值、保留行程／holdout | **NOT VERIFIED**；沒有明確路徑授權，且不屬 #47。required authority＝**acceptor（RB-7）**；不取得資料 |
| 目前 GitHub Issue 的線上狀態 | **NOT VERIFIED**；本派工禁止網路，只核對提供的 verbatim body 及 hash。需要線上重查時由 dispatcher 在其授權範圍處理 |
| Pilot、正式 E2、真實預報／路線／資料快照與真實凍結、門檻有效性 | **NOT RUN／NOT VERIFIED**；不屬本 Ticket，支出、網路、資料及執行仍需 **acceptor**；依賴的 derivation 由 DA 處理。合成測試不能證明這些事項 |

## 9. 最終 coverage 與回報

指定的三個 pytest 命令均完成、exit 0：兩次完整套件各 10664 passed，新檔單獨執行 122 passed。H-3 的必核範圍及 E2-1 AC(1)～(6) 已完成本次文件審查；兩項 Low／non-blocking findings 的 disposition 與 owner 如 §2，不延長本 cycle。

最後以 inline Python 讀取本 record，核對 subject、兩個 finding、assurance、執行摘要及唯一末行 verdict；`git diff --exit-code HEAD --` 為空／exit 0，`git status --short` 只有 `?? docs/governance/records/audit/issue-47-c1-r1.md`。沒有修改、stage 或 commit 任何其他檔案；沒有網路／API／LLM 呼叫，沒有直接執行 experiments 腳本，沒有取得私有資料。原 subject 的計畫及測試雜湊未變。正式採用仍以 §1／§8 的 dispatcher binding gate 完成為前提。

Verdict: PASS
