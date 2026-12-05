# Decision record — SPEC-DOC v3.1 的 Design Authority phase acceptance（DOC-14，單 Ticket fast path）

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261205-spec-doc-v3.1-phase-acceptance`（v1） |
| 日期 | 2026-12-05 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 Run 7 的 Orchestrator（事件 467 的「下一步」；branch `oc1-run7-e2`，HEAD `5e18638`，依派工者提供的快照） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 2026-11-17 針對 `873e37a` 接受）。SPEC-DOC v3.1 分配到的部分：AB-12、AB-13，以及 AB-1、AB-5、AB-9、AB-4、AB-10、AB-11 的文件部分（`derivation-ti-j-doc.md` 第 7 節） |
| Spec | **SPEC-DOC v3.1**＝`docs/governance/records/decisions/derivation-ti-j-doc.md`（commit `cc06d0b`，SHA-256 `4ac184496c38e73f298c0519e3f004a4e2df287c21aaf51339061dedcff5c703`，事件 464）第 5～8 節，以及它沿用的 SPEC-DOC v3 第 5 節、v1 第 5 節、v2 第 15.2 節與 CL-DOC-10 (3)（本檔明文修改者除外） |
| Ticket | 唯一的 Ticket **DOC-14＝Issue #97**（事件 465）；依 orch-default §7 結案（事件 467）。Issue 的 GitHub 關閉屬 RB-1 |
| SIA | **`docs/governance/records/audit/issue-97-c1-r1.md`**（agy `gemini-4-neon-medium`，cycle 1 R1，SHA-256 `ae82b884b3b22b6a05fee19cf35fcc1fc0b04087f5e9c5b4044b1a7c20d213ec`，事件 467）；派工時就指定兼作 SPEC-DOC v3.1 的 Spec Integration Audit（事件 466） |
| 受審狀態 | BASE `2c2bc31`；受審 subject **`f64c74127c77890dcbf6c862253b4c378f7d63b9`**（單一 commit，只含 `DESIGN.md`、`README.md`、`docs/governance/records/worklog/issue-97.md`）；程式基線 B4 `058b19eebb58a0e421e9f1a0d14817353377b313`；`DESIGN.md` SHA-256 `b17c1572…6e889`、`README.md` SHA-256 `89ee7aeb…6aab3`（worklog 表頭；R1 §2.2 獨立重算相同） |
| **結論** | **ACCEPT with conditions：接受 SPEC-DOC v3.1 的 phase acceptance**，附一項紀錄完整性的條件 C-1（第 1 節第 7 項；不涉及文件內容）。保留區塊數 13／12 的差異**不影響接受**（第 3 節）。SPEC-DOC v3 的 phase acceptance 保留為歷史紀錄，它的條件 C-1 已於事件 439 滿足；文件的現況由 v3.1 取代（第 5 節）。**不判定 AB-1～AB-13 或 OC-1**（屬 W-OC1-JUDGE，`decision-20261205-g-rb.md` 第 3 節第 2 項）。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；沒有 acceptor 問題；不是 release authorization |

## 1. 裁決

1. **SIA 已 closure。** 本 DA 全文讀過 `audit/issue-97-c1-r1.md`：最後一行 `Verdict: PASS`；blocking 0、non-blocking 0、routing signal 0（§6）。§6.1 AC (1)～(12) 全部成立（§3）；SDOC31-AC1～AC10 全部成立（§5.2）；Executor 的 C-1～C-5 與 commit 操作都判為非 finding（§4）。record 由 separately bound 的 `primary_reviewer` 自寫，複製時先比對 SHA-256 相同、之後才移除 worktree（事件 467，派工者證據）。
2. **單 Ticket fast path 的條件都成立**（治理 §4.7；Bindings 第 5 節；`derivation-ti-j-doc.md` 第 3 節）：
   - **Spec 只有一張 Ticket**：DOC-14（`derivation-ti-j-doc.md` 第 3、6 節）。
   - **派工時就指定兼作 SIA，不是事後重新標示**：事件 466 的 R1 派工寫明 record「同時是 SPEC-DOC v3.1 的 SIA」，派工時點早於 record 的產生。
   - **record 明寫**：檔首第 3 行與 §5 開頭都有「本 record 同時是 SPEC-DOC v3.1 的 Spec Integration Audit」。
   - **五個範圍逐項記載**（§5.1）：(i) Ticket 的結案與 audit coverage；(ii) SDOC31-AC1～AC10 與第 7 節的分配，含第 8.2 節的已知不涵蓋項**不記為已涵蓋**；(iii) README 與 DESIGN、文件與 B4 程式、文件與已 closure 紀錄的一致性；(iv) 最終 subject `f64c741` 的 verification 與 audit coverage；(v) 全部 20 份 derived Specs 的分配涵蓋核對（§5.3，0 缺口，明寫不是 AB 判定）。
   - **subject 是最終整合 subject**：`f64c741` 涵蓋 DOC-14 的全部變更；之後的 `cf14ccd`、`5e18638` 依 commit 訊息與事件 466、467 是 record-only 的提交（Bindings 第 7 節的 record-only paths）；R1 檔首記錄審查 worktree（`cf14ccd`）的三個檔與 `f64c741` 相同、程式等於 B4（派工者證據）。
   - **SIA 沒有豁免**：本 acceptance 引用的就是這份完成五個範圍的 record。
3. **DOC-14 已結案。** 事件 467：R1 PASS、沒有 finding 需要 correction，依 orch-default §7 結案。run record §8.1 尚無 #97 的 P1～P9 結案區塊（#96 以前的 Ticket 都有）；這是紀錄形式的缺漏，結案所需的事實都已記在事件 465～467，列為 tracked item TI-97-CLOSE-BLOCK（第 7 節），不擋本 acceptance。
4. **pytest（release gate 的部分）**：派工者 `fs97`（`f64c741` 的全新 worktree、全新 Python 3.11.2 venv）`17382 passed in 1359.06s`，exit 0（事件 466）；Executor 在工作樹 `17382 passed in 1333.65s`（worklog §9.3）。E-9：`git diff --quiet 058b19e f64c741 -- src app tests pyproject.toml .streamlit` exit 0，`experiments` 的差異為空，HR-12 的 `058b19e`↔`12b30ad` exit 0（派工者證據，事件 466）。測試只以 `git show <固定 commit>:DESIGN.md` 讀文件的歷史版本，不讀工作樹（worklog §9.3；R1 §2.1 第 6 項），所以文件的修改不影響 pytest。
5. **私有資料與機密（release gate 的部分）**：私有檔計數 `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 為 0（事件 466）；R1 §2.7 第 3、4 項的 E-6 掃描在新增行中，座標樣式、時刻樣式、使用者路徑、私有資料夾名稱、金鑰樣式都是 0，寬鬆小數樣式的命中都是紀錄中的 US$ 金額；H-1、H-2、H-3 的最低核對成立（`decision-20261117-high-risk-categories.md` §5）。事件 467 說明 R1 record §2.7 第 5 項突變測試中的座標樣式是 agy 自行注入的合成值，不是私有資料；本 record 不轉錄該值。
6. **未決的 design ambiguity：沒有。** Executor 交 SIA／DA 的 C-2（RS-DOC31-1(5) 的位置）、C-3（§3 表既有的 `mtc_app/backend.py` 寫法）、C-4（README 兩句保留 W-LIVE-2 原句並標為 B3）、C-5（§10 連接埠的寫法）：本 DA 同意 SIA 的判斷，都不是 finding。C-2 的位置在 W-LIVE-2 小節的內容段之前，符合 RS-DOC31-1(5)「第一個段落之前」的目的，且保留區塊的雜湊不受影響；C-3 不屬 DD-DOC31-4 的修改原因，依規定不改（若之後要改，屬 SPEC-DOC 產物的變更，須經 DA derive 與 audit）；C-4 依第 5.2 節「紀錄沒有寫的保留原句」；C-5 有 `worklog/20261205-ab12-b4.md` §4 的依據且沒有寫埠號。C-1（派工包所附雜湊是 Issue 內文的雜湊）已由事件 466 釐清。
7. **條件 C-1（R1 的存取紀錄與 log 識別的紀錄完整性；owner：Orchestrator）。** Bindings 第 3.3 節要求：(1) 的三項 binding 證據；「同一份紀錄也是存取紀錄」——派工者核對 agy 執行過的指令與讀寫的路徑，確認沒有讀取 `data/`、`.env` 或 worktree 以外的 repo 檔案，違反即該次 audit 不合格；(3) 派工者把 conversation id、紀錄路徑、model、回合數與 record 的 SHA-256 寫進 run record。事件 467 記了 `init` model、單一 conversation id、log 的 model 只有 `gemini-4-neon-medium`、override 3、flash-lite 0、`promptLength` 30877 等於審查包的位元組數、沒有 web 工具、78 個 step、record 的 SHA-256 與 worktree 的 `git status`，但**沒有寫出存取掃描的結果，也沒有寫出 `--log-file` 的路徑與雜湊**（同一 run 的事件 455、461 都寫了「存取掃描命中 0」與 log 路徑）。這是紀錄的缺漏，不是已知的違反，所以不擋本 acceptance 的作成；處理如下：
   - Orchestrator 在下一個 run record 事件，從保留的 agy log 補記事件 466／467 那次 R1 的：存取掃描的結果（agy 執行的指令與讀寫的路徑中，`data`、`.env`、worktree 以外的 repo 路徑的命中數），以及 `--log-file` 與 stream 檔的路徑與 SHA-256。
   - 補記結果是命中 0：C-1 滿足，本 acceptance 不需要重新作成，也不需要新的 DA record。
   - 發現違反，或 log 已無法取得而無法補記：依 Bindings 第 3.3 節該次 audit 不是合格產出，**本 acceptance 失效**（fail closed）；Orchestrator 依 R-PR 重派 #97 的 R1 兼 SIA，再 route 至 DA。發現實際外洩時，依高風險類別 decision record 第 5 節停止並 route 至 acceptor。
   - C-1 滿足之前，W-OC1-JUDGE 不得把本 acceptance 當作 AB-12、AB-13 的證據。
8. **agy 的版本**：`agy --version` 1.5.24，等於 `binding-verification.md` 第 24 列，派工前比對、不需要重新 probe（事件 466，TI-AGY-VERSION；派工者證據，本 DA 沒有讀該檔）。
9. **Model diversity**：Executor `claude-opus-5-5`（事件 466），Reviewer agy `gemini-4-neon-medium`（事件 467）。Bindings 第 5 節沒有宣告 diversity 要求，所以這只是記錄，不影響 independence 或本 acceptance。
10. **不需要 escalation**；phase acceptance 本身不需要 acceptor。

## 2. SDOC31-AC1～SDOC31-AC10 的狀態（`derivation-ti-j-doc.md` §8.1；證據是 R1 兼 SIA）

| 編號 | 狀態 | 依據（R1 record 的節號） |
| --- | --- | --- |
| SDOC31-AC1 | 成立 | §5.2（R1 0 blocking；當時記「待 Orchestrator 結案」）；事件 467 依 orch-default §7 結案（第 1 節第 3 項） |
| SDOC31-AC2 | 成立 | §5.2、§2.7 第 1 項（E-10：B4 標記 DESIGN 75 次、README 1 次；非 B4 命中都是 B3 歸屬或歷史區塊）、§5.1 (iii) |
| SDOC31-AC3 | 成立 | §5.2、§2.6 第 1 項（34 組符號存在）、§2.4（兩個 Mermaid 與 Algorithm 1 位元相同）、§3 AC(3) |
| SDOC31-AC4 | 成立 | §5.2、§2.5（12 行指令字串 12／12 逐字相同，fenced blocks 不變；HR-11 不重跑的條件成立；HR-12 的條件成立） |
| SDOC31-AC5 | 成立 | §5.2、§3 AC(6)、§2.7 第 2 項（E-4 0 違規；沒有 live 的寫法、沒有 AB／OC-1 的 PASS、沒有因果陳述） |
| SDOC31-AC6 | 成立 | §5.2、§2.3（V-1～V-5、RS-DOC31-7、RS-DOC31-1(5) 逐碼位相同）；§9 的每個 tracked item 有位置或處置 |
| SDOC31-AC7 | 成立 | §5.2（Contribution 4 加一句事實、Future Work 加 V-3、指向 §11 的句子） |
| SDOC31-AC8 | 成立 | §5.2、§2.7 第 2～5 項（E-4／E-6 0 違規，突變 8／8 攔截）；私有檔計數 0 採派工者證據（NV-1） |
| SDOC31-AC9 | 成立 | §5.2、§5.3（20 份 derived Specs＋Lightweight work items 涵蓋 AB-1～AB-13，0 缺口；SPEC-ACQ 依 D-61 放掉並揭露；不是 AB 判定） |
| SDOC31-AC10 | 成立 | §5.2（`fs97` `17382 passed`、私有檔 0、E-9 exit 0；採派工者證據，NV-1／NV-2） |

本 DA 另以 R1 §3（AC (1)～(12)）與 worklog §5～§10 交叉核對：兩者對每一項 AC 的證據位置一致；R1 的結論都有它自己執行的檢查支持（雜湊重算、逐碼位比對、34 組符號、掃描與突變、10 檔目標測試），git 相關的事實採派工者證據並明列為 NV-1。

## 3. 保留區塊數：agy 記 13、Executor 記 12（派工者交 DA 注意）

**判定：不影響接受。差異來自計數範圍，不是不一致。**

1. **必要的集合兩邊都涵蓋。** `derivation-ti-j-doc.md` 第 5.2 節要求位元相同的區塊是：§3 的 Mermaid；§3.1 的 Mermaid；Algorithm 1；§13.1～§13.5；Change Log 既有的列；檔首既有的歷史區塊（同節檔首列另寫明既有的 B3 區塊位元相同）；§11 的 E1 Lite、E2 小節；§11 W-LIVE-2 小節的既有行；以及 12 行指令字串（另以逐字比對，不屬雜湊區塊）。這十個雜湊區塊在 worklog §9.1 與 R1 §2.4 都有，而且兩邊都判定 BASE 與 subject 位元相同。
2. **兩邊都多做了第 5.2 節沒有要求的區塊。** 兩邊都另外比對了 §1～§2 與 §9.3～§9.4（12＝10＋2）；agy 再多比對一個「§11 技術檢查區塊」（14 行），所以是 13。多出的一個區塊也是 MATCH，只增加覆蓋，不構成差異。
3. **雜湊值與行數不同是分界慣例的差異。** 兩邊的雜湊值多數不同（例如 §3 Mermaid：agy 記錄含尾端換行的值，並註明 worklog 的值不含尾端換行、內容同一）；§13.1 至檔尾的行數 347 與 348 不同，雜湊值卻相同（行數的計法不同）；W-LIVE-2 既有行兩邊的雜湊值完全相同。第 5.2 節要求的是「BASE 與 subject 位元相同」，不是特定的雜湊值；兩邊各自以同一個分界方式比對 BASE 與 subject，所以結論可以並存。
4. **同類的計數差異也不影響。** `README.md` 的 fenced blocks（Executor 13、agy 12）、hunk 數（Executor 89／16，agy 以 `-U3` 記 46／11）、新增行數（事件 466 與 worklog 176 行，agy 184 行，等於 `diff --stat` 的 insertions）：都是計數口徑不同，兩邊在各自的口徑下都判定逐字相同或 0 違規；agy 掃描的新增行集合比 176 行大，所以 E-6 的覆蓋沒有減少。

本 DA 沒有自行重算任何雜湊（第 9 節），以上是依兩份紀錄的內容判斷。

## 4. 接受的範圍

`f64c741` 的 `DESIGN.md` 與 `README.md`（SHA-256 見檔首），具體是：

- 單一現況標記「現況（2026-12-05，程式基線 `058b19e`）」下的全部現況陳述；B3（`9fefbb7`）的事實依 DD-DOC31-3 標明為 B3 上的紀錄；檔首既有的區塊標明是歷史（SDOC31-AC2）。
- §3、§8 對照表以 B4 與 `worklog/issue-97.md` 核對；Mermaid 與 Algorithm 1 位元相同（SDOC31-AC3）。
- §7 的 DD-KB-7 v1.1（RS-DOC31-4，不寫效果）。
- How to Run：12 行指令字串不變；「實際跑過」由 W-AB12-B4（11 個指令）與 W-LIVE-4（`--config`）承載，本 Spec 只引用（HR-11、HR-12 v3.1；SDOC31-AC4）。
- Results：§11 的 W-LIVE-3（B3）與 W-LIVE-4（B4），RS-DOC31-1～3 的必要元素、V-2；README 結果摘要（含 V-4）（SDOC31-AC5、AC6）。
- §12 的 V-1、V-5、E2 重現（RS-DOC31-8）、TI-CONF-CITE-DISPLAY 列；Conclusion 的 Contribution 4、V-3（SDOC31-AC6、AC7）。
- OC-1 的狀態只用 RS-DOC31-7 的句子；全文沒有 AB 或 OC-1 的 PASS／FAIL。

**不包括**：`derivation-ti-j-doc.md` 第 8.2 節的已知不涵蓋項（SPEC-DOC v3 §8.2 的全部項目；R-C 的修正；W-LIVE-4 以外的真實資料與真實 API 在產品中的表現；引用行為的一般性；(b) 的實際支出與 PlanResult；實際帳單；AB-1～AB-13 與 OC-1 的判定；最終合併 commit 上的 release gate）；任何沒有實作或沒有驗收證據的功能（文件照實寫成沒有實作、NOT RUN、BLOCKED 或 NOT VERIFIED）。

**適用的 commit**：本 acceptance 針對 `f64c741` 的兩份文件與程式等於 B4 的狀態。之後若 `DESIGN.md`、`README.md`，或 `src`、`app`、`tests`、`pyproject.toml`、`.streamlit` 有任何變更，本 acceptance 不自動涵蓋，須經 DA 判定（SPEC-DOC 產物的變更依 `decision-20261127-spec-doc-phase-acceptance.md` 第 6 節須經 DA derive 與 audit；程式凍結見 G-RB 第 3 節第 0 項）。

## 5. SPEC-DOC v3 在 v3.1 之後的狀態

- **v3.1 是 v3 的修訂，不是新的系列**（`derivation-ti-j-doc.md` 第 3 節）。v1～v3 的規則除 v3.1 明文修改者外繼續有效，現在是 SPEC-DOC v3.1 的一部分；v3.1 明文取代的是 DD-DOC3-1（B3→B4，DD-DOC31-1）、HR-11、HR-12（v3.1），以及 RS-DOC3-2 的更新（RS-DOC31-8）。
- **v3 的 phase acceptance（`decision-20261205-spec-doc-v3-phase-acceptance.md`）保留為歷史紀錄，不撤銷。** 它接受的是 `4cacc83` 的文件（程式基線 B3）；作為兩份文件**現況**的接受，由本 record（`f64c741`，B4）取代。v3 範圍內、v3.1 沒有修改的部分——`docs/ui/UI_CR01_DELTA.md` 第 14 節與 DOC-10 的模組說明——照 v3 的接受（DOC-14 的變更只有三個檔，事件 466；B3 到 B4 的程式差異由 SPEC-KB v1.1 承載）。
- **v3 的條件 C-1 已滿足**：事件 439 由保留的 agy log 補記事件 434、435、437 的 binding 欄位，三項都成立；依該 record 第 1 節第 6 項，那份 acceptance 不需要重新作成。R1 兼 SIA §5.3 表中 SPEC-DOC v3 的「PA-cond」，其條件已滿足，沒有未結的部分。
- **v3 對 AB-12 的判定（以 `4cacc83` 為準）**：該 record 第 4 節自己寫明「之後若這三個檔、或 `src`、`app`、`tests`、`experiments`、`pyproject.toml` 有任何變更，AB-12 需要再判定」；這個條件已發生（兩份文件與 B4 的程式都改變了）。所以它是歷史判定，**AB-12 的再判定屬 W-OC1-JUDGE**；本 record 不作判定。

## 6. NOT VERIFIED／NOT RUN（R1 的 NV-1～NV-4 的歸屬）

| ID | 內容 | 歸屬與處置 |
| --- | --- | --- |
| NV-1 | sandbox 內不能執行的 git 核對（name-status、E-9、`experiments`、HR-12、私有檔計數、worktree 與 subject 的對應） | **Orchestrator 的派工者證據承載**（事件 466、467），本 acceptance 採用；R1 另以 `.venv/review-base/` 的 BASE 複本與 `SHA256SUMS.txt` 獨立核對 diff 的內容。本 DA 沒有重算 |
| NV-2 | 完整套件、AppTest、依賴 `git show` 的 2 個測試檔與 1 個測試 | **Orchestrator 的 `fs97` 承載**（事件 466，`17382 passed`）。合併時 commit 上的 pytest 仍屬 release gate（Orchestrator，第 8 節） |
| NV-3 | 該次 agy 的 session-level binding 與 model diversity | **Orchestrator**：binding 三項已記於事件 467；存取掃描的結果與 log 識別見**條件 C-1**；model diversity 見第 1 節第 9 項 |
| NV-4 | 需要私有資料、憑證、repo 外 evidence 或外部確認的項目（實際帳單、氣象署請求上限、NV-PY、Mermaid 在 GitHub 上的顯示、NV-DOC-EXT、知識庫深度、GitHub Issues 的關閉、push、PR、Final Handover） | **acceptor**（RB-1～RB-4、RB-7、D-53）；與 AB 判定相關者由 **W-OC1-JUDGE（DA）** 引用；第 8.2 節的已知不涵蓋項照舊 NOT VERIFIED |

文件中標為 NOT RUN、BLOCKED 或 NOT VERIFIED 的項目照原樣帶到之後（例如 `live` 模式的真實路線請求、以真實 GPX 經介面上傳、真實 REPLAN 呼叫、(b) 的實際支出、實際帳單）。

## 7. Tracked items 的處置（`derivation-ti-j-doc.md` 第 9 節，以及本 record 新增者）

| 項目 | 處置 |
| --- | --- |
| TI-J-DOC | **完成**（DOC-14，本 acceptance） |
| TI-KB11-DOC | **完成**（`DESIGN.md` §7、§9.7、Change Log；R1 §5.2 SDOC31-AC6） |
| TI-L3-SCENARIO-DISCLOSE | **完成**（§11 的 W-LIVE-3／4、V-5） |
| TI-LIVE2-SUPERSEDED | **完成（文件部分）**：W-LIVE-2 只作為 B3 上的紀錄出現；W-LIVE-2 的 evidence 不碰 |
| R-C | **已揭露**（V-1～V-4）；產品不修改（G-RB 第 2.3 節）。若 acceptor 之後要求修正，那是新的契約 |
| TI-CONF-CITE-DISPLAY | **完成（文件部分）**：§12 那一列加入 W-LIVE-3／4 |
| RS-DOC3-2 → RS-DOC31-8 | **完成**（§6.3、§9.7、§10、§12）；W-OC1-JUDGE 判 AB-11 時引用 |
| AB-13 的全部分配涵蓋核對 | **完成**（R1 §5.3，0 缺口）；作為 W-OC1-JUDGE 的輸入，不是 AB 判定 |
| TI-KB-DEPTH（D-53） | acceptor（向老師確認）；文件照舊揭露 G-1～G-4 |
| R1-93-01 | 本次已遵守：派工內容附 Issue 原文，Executor 沒有呼叫 `gh`（worklog §1）。關閉 |
| R1-94-01、R1-94-02、O-1 | accept-as-is，照舊；不在本 Spec |
| TI-WLIVE-WORDING（R-A、R-B） | DA；與本 Spec 無關（沒有新的 W-LIVE） |
| TI-AGY-VERSION | 本次 R1 已滿足（第 1 節第 8 項）；之後每一次 agy 派工前照舊比對（Orchestrator） |
| W-OC1-JUDGE | DA，下一步（第 8、9 節） |
| Release gate、RB-1／RB-2 | Orchestrator（紀錄）；acceptor（動作） |
| **C-1（本 record）** | **Orchestrator**：W-OC1-JUDGE 引用本 acceptance 之前補記（第 1 節第 7 項）；不成立時本 acceptance 失效、route 至 DA |
| **TI-97-CLOSE-BLOCK（本 record）** | **Orchestrator**：在 run record §8.1 補上 #97 的結案區塊 P1～P9（依事件 465～467 的事實；P9 指向本 R1 兼 SIA），在 release gate 的「全部 Ticket 依 orch-default §7 結案」盤點之前。只是紀錄形式，不影響本 acceptance |
| DOC-14 C-3（`mtc_app/backend.py` 的寫法） | accept-as-is（SIA 與本 DA）；若要改，屬 SPEC-DOC 產物的變更，須經 DA derive 與 audit |

## 8. 本 phase acceptance 提供給 W-OC1-JUDGE 的輸入（不是任何 AB 或 OC-1 的判定）

- **AB-12**：SPEC-DOC v3.1 的 SIA closure 與本 phase acceptance（受 C-1 約束）；文件 subject `f64c741`；「實際跑過」由 W-AB12-B4（`audit/20261205-ab12-b4-c1-r1.md`，事件 461）與 W-LIVE-4 的 `--config`（`audit/20261205-live4-c1-r1.md`，事件 462）承載；HR-11 不重跑的條件由 SIA 判定成立（R1 §2.5）。SPEC-DOC v3 對 `4cacc83` 的 AB-12 判定是歷史（第 5 節）。
- **AB-13**：本 Spec 的 pytest `17382 passed`（`fs97`，`f64c741`）、私有檔計數 0；20 份 derived Specs 都已有 SIA closure 與 DA phase acceptance（R1 §5.3 列 19 份 PA／PA-cond，加上本 record 對第 20 份 SPEC-DOC v3.1 的 acceptance；SPEC-DOC v3 的條件已於事件 439 滿足，SPEC-APP 的條件 PA-APP-C1／C2 的狀態由 W-OC1-JUDGE 確認）；SPEC-ACQ 沒有 derive（D-61）。release 的 subject 是 acceptor 合併時的 commit，在那個 commit 上 pytest 與私有資料檢查仍要成立（Bindings 第 5 節）。
- **AB-1、AB-5、AB-9 的文件部分**：W-LIVE-4（B4）的陳述與 W-LIVE-2／3 改為 B3 的紀錄已依 RS-DOC31-1、2 寫入；AB-9 的文件部分另含 §7 的 DD-KB-7 v1.1、V-5 與 TI-KB-DEPTH 的揭露。這些只是文件的陳述，**不因本 Spec 記為 PASS**；實際執行的證據是否足夠由 W-OC1-JUDGE 依 G-RB 與各 audit 判定。
- **AB-4、AB-10、AB-11 的文件部分**：V-1 的「不是百分位數」；NFR1 的 fail closed（V-5、§7）、NFR2 的隱私、NFR4 的 UNKNOWN、NFR5 的資料快照標示；E2 的重現以凍結 commit 為準（RS-DOC31-8）。
- **使用時的前提**：(1) C-1 已滿足；(2) W-OC1-JUDGE 所依據的 commit 上，`DESIGN.md`、`README.md` 等於 `f64c741`，而且程式等於 B4（例如 `git diff --quiet f64c741 <commit> -- DESIGN.md README.md` 與 `git diff --quiet 058b19e <commit> -- src app tests pyproject.toml .streamlit` 都是 exit 0，由 Orchestrator 記錄）；不成立時本 acceptance 不涵蓋該 commit（第 4 節）。
- `decision-20261205-oc1-judgement.md` 第 2 節的 C-J1（agy 的 qualification）由 W-OC1-JUDGE 處理；本次 R1 在派工前比對了版本（第 1 節第 8 項）。

## 9. 下一步（日期是上限，條件成立即可開始；D-38 硬期限 12/16）

| 順序 | 項目 | Owner | 時點 |
| --- | --- | --- | --- |
| 0 | Commit 本 record；run record 記一個事件；補記 C-1；補上 TI-97-CLOSE-BLOCK | Orchestrator | 立即 |
| 1 | **W-OC1-JUDGE**：AB-1、AB-5、AB-9、AB-12、AB-13 的再判定，之後判定 OC-1（G-RB 第 3 節第 2 項）；前提：本 phase acceptance 已作成且 C-1 已滿足 | DA（新的 `gov-design-authority` 派工） | C-1 滿足後即開始；≤ 12/15 |
| 2 | **Release gate 與 Final Handover 的準備**：在 acceptor 預定合併的 commit 上依 Bindings 第 5 節執行全套 pytest、私有檔計數、diff 內沒有金鑰字串；全部 Ticket 依 orch-default §7 結案、每份 Spec 的 SIA closure 與 phase acceptance 的盤點，記入 run record。HR-11 沒有改任何指令字串，所以 README 的安裝與執行步驟沒有變動、不需要重跑（Bindings 第 5 節） | Orchestrator（紀錄） | ≤ 12/15 |
| 3 | Push、PR、合併、Issues 的關閉（含 #96、#97）；Final Handover 的繳交 | **acceptor**（RB-1、RB-2） | 12/16 |

## 10. 給 acceptor 的問題；D-19

- **給 acceptor 的問題：沒有。** 本 acceptance 不需要支出（RB-4）、憑證（RB-3）、私有資料（RB-7）的授權，也沒有 Bindings 變更、刪除、Must 的部分釋出或 history rewrite。
- **D-19 代答：沒有**（本次沒有帶 (Recommended) 選項的問題）。
- **保留給 acceptor 的動作**照舊，不能依 D-19 代答：關閉 GitHub Issues（含 #97）、push、PR 與合併（RB-1）；Final Handover 的繳交與發布（RB-2）；知識庫深度向老師確認（D-53）。

## 11. 是否改變 accepted 語義；boundary；escalation

- **不改變 accepted 語義。** 本 record 接受的是 SPEC-DOC v3.1 在已接受的 OC-1 與 derivation 之內的產出；13／12 的判定是證據的解讀，不改變第 5.2 節的要求；條件 C-1 是 Bindings 第 3.3 節既有規則的紀錄補記，不是新的要求。
- **Boundary**：在 OC-1 boundary 內（`derivation-ti-j-doc.md` 第 4 節）；不新增 Must，不恢復 Scope Reduction，不修改任何程式。
- **Escalation：沒有。** E-DA/D1 不成立：fast path 的條件、AC 的狀態與 13／12 的差異都能以紀錄裁決。E-DA/D2 不成立：本 DA 先前的決定（`derivation-ti-j-doc.md`、G-RB、SPEC-DOC v3 的 phase acceptance）沒有被 FA ruling 或經 route 的 Reviewer finding 推翻或爭議（SIA 0 finding）。D-65 的回復條款沒有觸發：SIA 中沒有推翻 G-RB 第 2 或第 3 項的 finding。

## 12. 執行紀錄

- **沒有使用 Bash**（依派工）。只用 Read、Grep、Write。git 的值、雜湊、pytest 結果、私有檔計數、binding 證據都引用 run record、worklog 或 audit record 中已記錄的值，**沒有獨立重算**。
- **讀過**：root `CLAUDE.md`；`docs/governance/project-bindings.md`（檔首、第 2、3.3、4、5、7 節）；治理本文 §3.8、§4.7；orch-default §6、§7；`outcome-contract.md`（AB-12、AB-13 與 AB 的 PASS 條件）；`derivation-ti-j-doc.md`（全文）；`audit/issue-97-c1-r1.md`（全文）；`worklog/issue-97.md`（全文）；`decision-20261205-spec-doc-v3-phase-acceptance.md`（全文）；`decision-20261205-g-rb.md`（全文）；`decision-20261205-spec-kb-v1.1-phase-acceptance-2.md`（第 1 節，格式先例）；`decision-20261205-oc1-judgement.md`（第 2 節與節標題）；`decision-20261127-acceptor-authorizations.md`（D-19 的列）；run record `run-20261127-oc1-run7.md`（事件 438、439、455～467，§8.1 的 #94、#96 結案區塊，並以 Grep 核對存取掃描與 log 路徑的記錄方式）。每一次搜尋都指定明確的路徑。
- **沒有做的事**：沒有讀取、列出或搜尋 `data/` 或 `.env`；沒有從 repo root 搜尋或列出；沒有讀 repo 外的任何路徑；沒有讀 `binding-verification.md`（不在可讀清單，第 1 節第 8 項採事件 466）；沒有執行程式、測試、網路或 API；沒有支出；沒有修改本檔以外的任何檔；沒有 stage、commit 或 push；沒有建立或修改 GitHub Issue；沒有派工 subagent；沒有判定任何 AB 或 OC-1。本檔不含由配速導出的數值、時刻、餘裕、涵蓋度數字、座標、行程代號、OS 使用者路徑或金鑰。

Decision: SPEC-DOC v3.1 phase acceptance — ACCEPT with conditions（引用已 closure 的 R1 兼 SIA `audit/issue-97-c1-r1.md`，agy，`Verdict: PASS`，SHA-256 `ae82b884…13ec`，0 finding；單 Ticket fast path 成立：派工時指定兼作 SIA、record 明寫並逐項記載治理 §4.7 的五個範圍、subject `f64c741` 是最終整合 subject、SIA 沒有豁免；SDOC31-AC1～AC10 全部成立，SDOC31-AC9 的 20 份 derived Specs 涵蓋 0 缺口；DOC-14（#97）已依 orch-default §7 結案）；條件 C-1：Orchestrator 補記該次 agy R1 的存取掃描結果與 log 的路徑及雜湊，違反或無法補記即本 acceptance 失效；保留區塊數 13／12 是計數範圍不同（agy 多比對 §11 技術檢查區塊，第 5.2 節要求的區塊兩邊都位元相同），不影響接受；SPEC-DOC v3 的 phase acceptance 保留為歷史、條件 C-1 已於事件 439 滿足，文件現況由 v3.1 取代，v3 對 `4cacc83` 的 AB-12 判定已觸發再判定的條件；不判定任何 AB 或 OC-1，只提供 W-OC1-JUDGE 輸入（≤ 12/15）；release gate 與 Final Handover 準備屬 Orchestrator（≤ 12/15），RB-1／RB-2 屬 acceptor（12/16）；新增 tracked item TI-97-CLOSE-BLOCK（Orchestrator）；D-19 代答：沒有；給 acceptor 的問題：沒有；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation。
