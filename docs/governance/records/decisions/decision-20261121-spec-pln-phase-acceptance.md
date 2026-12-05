# Decision record — SPEC-PLN v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261121-spec-pln-phase-acceptance`（v1） |
| 日期 | 2026-11-21 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第四個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261120-oc1-run4.md`（第 5 節 frontier 第 13 列；第 6 節事件 111～113；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/requirement`、`docs/ui`、`prototype` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD -- …`，exit 0） |
| Spec | **SPEC-PLN v1**：`derivation-spec-pln.md`（HEAD 上的 SHA-256 `9b9af082ad7a0be619b0b8b8b86a1b954c047cc0ad2daa95e656f5f34322c5ac`；`284e33b..HEAD` 只有 96 行新增、0 行刪除，全部在第 13 節（第 432 行之後），14 個 commits 自 `9370ce0` 至 `a81723b`）＝第 2 節引用的段落＋第 4 節 DD-PLN-1～5、GD、FM、PD、TL、UN、CQ、BR、AR、EV、RP、LM、RT、AS、RN＋第 6 節 PLN-1～PLN-6 與 E-1～E-9＋第 7 節的分配＋第 8 節 SPLN-AC1～AC7＋第 13 節 CL-PLN-1～24。CL 的完整依據：`decision-20261120-issue29-qda.md`（`6da19f4a…f9d9`）、`decision-20261121-issue32-qda.md`（`c7a6e722…c2ee`）、`-issue33-qda.md`（`b7a663aa…b189`）、`-issue34-qda.md`（`d758f4d0…1eec`）、`-issue34-r1-qda.md`（`977df81d…b19b0f`）、`-issue35-qda.md`（`f4cd995d…f6af`）、`-issue36-qda.md`（`34a06b7e…7f3d`）、`-issue37-qda.md`（`f2d17bb3…4944`）、`-issue38-qda.md`（`bca5519f…91c2`）；PLN 的後續要求另見 `decision-20261121-issue30-qda.md`（`c6b97c47…cec3`）。已接受的上游：`decision-20261121-spec-con-phase-acceptance.md`（`933ec539…92bd`）、`decision-20261121-spec-val-phase-acceptance.md`（`629db3a0…6899`） |
| Tickets | #33（PLN-1）、#34（PLN-2）、#35（PLN-3）、#36（PLN-4）、#37（PLN-5）、#38（PLN-6）。Issue 原文的建立雜湊在 run record 第 4 節；本 DA 沒有 Issue 原文檔、沒有呼叫 GitHub，**沒有重算**（SIA C13 以重建的原文得到 6/6 相同；第 9 節 NV-ISSUE-PLN） |
| 受審狀態 | branch `oc1-run4-pln`，HEAD `a32a3499a67a00dee765f2790ecde4a6d918c07e`（`git rev-parse HEAD` 核對；工作目錄只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`，不屬本 run） |
| 依據的條文 | 治理 §1.2、§2.1、§2.4、§2.5、§3.8、§4.4、§4.7、§5.1、§5.3；orch-default v2.2 §6、§7（P1～P10）；Bindings m3 第 2.5、2.6、3.2、5、7 節；OC-1 §2.1、§3.1、§3.2、§4.1、§5；`decision-20261117-high-risk-categories.md` §3～§5 |
| **結論** | **接受（ACCEPT）SPEC-PLN v1 的 phase acceptance**，限第 5 節的分配範圍與第 6～9 節的限制；**沒有附加條件**，未結事項都是有 owner 與 required authority 的 tracked items（第 4、6 節）。引用的 SIA closure 是 `audit/spec-SPEC-PLN-c1-r1.md`（Codex，`Verdict: PASS`）。SPLN-AC1～AC7 PASS（合成資料、腳本化 Planner、程式閱讀與離線測試的範圍）。**本 record 不把 AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-10 中任何一項記為 PASS**（SPEC-PLN 只完成分配給它的部分）。本 run 是 mock-only：Planner 的真實呼叫與支出、真實來源、詞彙表與 Profile 檔、介面（G-APP）、E2 與文件同步都**不在**本接受內。不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 本身不需要 acceptor；沒有 escalation。不觸及 FM-6。不是 run completion、OC-1 completion、release authorization，也不是 E1 Lite 或 E2 的結果 |

## 1. 問題

依治理 §3.8、§4.7 與 orch-default §7 P10：SPEC-PLN 的六張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-PLN 能否作 phase acceptance——跨 Ticket 與跨 Spec 的 invariants、整合行為、累積 evidence 與未結 follow-ups 是否足以接受；接受的範圍與限制；Ticket audit 中點名由 DA 決定的 observations（OBS-ALT-1～5、OBS-ALT38-1～5）、TI-CON-PLN-R29 與事故 NC-34-1 如何處置；哪些項目仍是 BLOCKED、NOT VERIFIED 或 NOT RUN。

## 2. 裁決

**接受。** 理由：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-PLN-c1-r1.md` 是 SPEC-PLN cycle 1 的 R1 Spec Integration Audit，最後一行 `Verdict: PASS`；新的 blocking finding 0、新的 implementation non-blocking finding 0，R1 PASS 即 Reviewer closure，不需要 R2（治理 §4.4）。執行者是 Codex（O-6 的有效 `primary_reviewer`），fresh thread，subject `ddb92d1`。SIA 自列的 NV-SPLN-BIND（dispatcher 補錄 binding 之前不得採用）由 run record 事件 113 補上：`turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)、路徑樣式命中逐一檢視、worktree 只多出這一份 record、原樣複製後 SHA-256 相同。本 DA 重算的 SHA-256 等於事件 113 所記（第 3.1 節）。本 record 引用它，不豁免、不取代它，也**不**以任何 Ticket audit record 代替它。
2. **六張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1），本 DA 逐項與 audit records、decision records、worklog 與 git 歷史交叉核對（第 3.2 節）；P9 在 phase 層由 SIA 的整合探測與本 DA 的核對滿足（第 3.3、3.4 節）。
3. **跨 Ticket 與跨 Spec 的 invariants 成立**（第 3.3 節）：`planner/` 自 `5edf511` 只有 17 個 PLN commits，每一個只觸及該 Ticket 範圍內的 `planner/` 檔與它自己的新測試檔，沒有任何 PLN commit 修改前一張 PLN Ticket 的檔；`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`pace/`、`contracts/`、`ingest/`、`experiments/`、`app/` 與其他受保護路徑在 PLN 期間（`1dc2c91..HEAD`）沒有任何 delta，既有測試沒有被修改或刪除；FM-6 的 16 個檔與分析計畫的規則 T 雜湊都等於參考值。
4. **SPLN-AC1～AC7 都有 evidence 且判為 PASS**，合起來涵蓋 `derivation-spec-pln.md` §7 分配給本 Spec 的 AB 部分（第 5 節）。本 DA 在 HEAD `a32a349` 重跑的 gates 與 SIA 的結果一致（`10143 passed`；contracts CLI 四項 OK；第 3.4 節）。
5. **沒有影響完成的未決 design ambiguity。** 六張 Ticket 執行中 route 給 DA 的 routing signals（QDA-33-01～03、BLOCKED-33-1、C-10、QDA-R2-33-01、BLOCKED-34-1、C-13、R1-34-01 的型別、QDA-34-01～05、RS-35-01／02、RS-36-01／02、RS-37-01～03、#37 C-13、QDA-38-01、QDA-R2-38-01）都有 decision record；SIA 沒有新的 routing signal。Alternate Reviewer 點名「由 DA 決定」的 OBS-ALT38-1、OBS-ALT38-2、OBS-ALT38-4 與 OBS-ALT-1～5 的擴大問題，本 record 在第 4.2 節處置為已知限制或之後 work item 的 tracked 要求；它們都不是現行契約的違反（Alternate 的判定），也不是任何 SPLN-AC 的未完成部分。
6. **未結 follow-ups 都有 owner 與 required authority**（第 4、6 節），包括派工點名的 TI-VAL-U4、TI-VAL-RSV-1、TI-PLN-TL3-1、TI-PLN-BR5-1、Q-PLN-FUEL-1、TI-PLN-UX-1、TI-PLN-ERR-1、Q-ACC-37-1、R-37-LIVE-1、R-37-APP-1、R-38-APP-1、OBS-ALT-1～5、OBS-ALT38-1～5、外部 handoffs 與 NC-34-1。
7. **不需要 escalation，也不需要 acceptor。** 本題的後果可由現有 evidence 裁決（E-DA/D1 不成立）。「SPEC-PLN 能否 phase-accept」這一題本 DA 先前沒有作過決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。PLN 期間 DA 自己的兩處錯誤（BLOCKED-33-1 的案例表算術錯誤、#37 C-13 的措辭不一致）已分別以 CL-PLN-8、CL-PLN-22 更正，沒有被 Reviewer 爭議而留下未決；它們不是本題的 trigger。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-PLN-c1-r1.md` — Spec Integration Audit of SPEC-PLN，cycle 1，R1；`primary_reviewer`（Codex，O-6）自寫；最後一行 `Verdict: PASS`；559 行 |
| Closure record 的 SHA-256 | `439fdf50778a943b938df13207b4ea391d04f554490d3faf809c4c8861f8f566`（本 DA 以 `git show HEAD:<path> \| sha256sum` 與工作目錄檔案核對，兩者相同，且等於 run record 事件 113 所記；commit `a32a349`，此後沒有再修改） |
| **Subject** | BASE `5edf511be9a299fa665b78e2ac33db3da393e7ae`（CON-1 實作之前），HEAD **`ddb92d192c87ab89a2bfaed796c2afe6f87dd637`** |
| 範圍 | 治理 §4.7 的五個範圍逐項判定（record §5.1～§5.5；第五範圍只核對本 Spec 的分配，全 boundary 核對未到期，§5.5）；SPLN-AC1～AC7（§5.2）；§9.2 的 inherited items（§5.2 第二表）；H-1～H-4 的最低核對（§5.3）；六票 closure 的獨立交叉核對（§6）；26 個自行設計的整合與錯誤邊界 probes（§4）；交接清冊（§7～§9 附錄） |
| Flow | R1 PASS → closure。沒有 R2、Alternate 或 FA；獨立 audit instance，不是任何 Ticket audit 的 R3；SPEC-PLN 有六張 Ticket，單 Ticket fast path 不適用 |
| Subject 與目前 HEAD 的關係 | `git diff --name-status ddb92d1..a32a349` 只有 `audit/spec-SPEC-PLN-c1-r1.md`（新增）與 `run/run-20261120-oc1-run4.md`（修改），都是 Bindings 第 7 節的 record-only paths（orch-default §7 P7） |

### 3.2 Ticket closure（SPLN-AC1）

| Ticket | 最後有效 Ticket audit record | 受審 subject | 實作 commits | P8 |
| --- | --- | --- | --- | --- |
| #33 PLN-1 | `audit/issue-33-c1-r2.md`（`Verdict: PASS`；事件 55；SHA-256 `0e3f5426…f8ec`，commit `595c8bd`）；R1 `issue-33-c1-r1.md` 也是 PASS（`eeac4cbd…abb5`，`0c87cad`）；R1 之後 DA 要求修改（事件 51～54），R2 涵蓋 R-33-1～8 | `059185f` | `d4c0526`、`11713de`、`1cdaddb` | `b1f51a5` |
| #34 PLN-2 | `audit/issue-34-c1-r2.md`（`Verdict: PASS`；事件 68；`4d59f96b…f781`，`9b7165a`）；R1 `issue-34-c1-r1.md` 的 `Verdict: BLOCKING`（R1-34-01～03；`85a5e998…580e`，`2f6be3b`）保留不覆寫 | `05ce69b` | `694b2d1`、`70f22ef`、`8312b94` | `34a71b6` |
| #35 PLN-3 | `audit/issue-35-c1-r1.md`（`Verdict: PASS`；Codex usage limit 後的 R-PR substitution，Claude path，事件 72～74；`bb7bebed…de59`，`9abc62e`） | `005c141` | `286f084` | `8ac2e62` |
| #36 PLN-4 | `audit/issue-36-c1-r2.md`（`Verdict: PASS`；事件 82；`45657d95…bfbc`，`5f8d026`）；R1 `issue-36-c1-r1.md` 的 `Verdict: BLOCKING`（R1-36-01；`d6e8a152…5085`，`b302620`）保留不覆寫 | `af455a1` | `9a8a637`、`17c126c` | `6885846` |
| #37 PLN-5 | `audit/issue-37-c1-alt.md`（`VERDICT: CLOSURE`，唯一一次 Alternate Review；事件 94；`601d60c5…e478`，`dd4cd77`）；R1 `issue-37-c1-r1.md`（BLOCKING；`03536215…f5be`，`be05168`）、R2 `issue-37-c1-r2.md`（BLOCKING；`a324110f…ec38`，`d03194e`）保留不覆寫 | `46eca36` | `d2ee35b`、`d6b34ff`、`dd5f1fa`、`86fad88`、`911622a` | `939e74a` |
| #38 PLN-6 | `audit/issue-38-c1-alt.md`（`VERDICT: CLOSURE`，唯一一次 Alternate Review；事件 109；`a3130135…ae35`，`bb6bbce`）；R1 `issue-38-c1-r1.md`（BLOCKING；`3f9242b9…808d`，`26b90e9`）、R2 `issue-38-c1-r2.md`（BLOCKING；`6584bc19…c87f`，`a2395fd`）保留不覆寫 | `d253a75` | `1f938f2`、`29464ea`、`99ed2d4` | `b44f028` |

上表 13 份 audit record 的 SHA-256 都由本 DA 重算，等於 run record 各事件所記；每一份 record 在 git 中只有建立它的那一個 commit，之後沒有修改；最後一行都是上表所列的 verdict。

逐項交叉核對（run record §8.1 對 audit／decision records 與 git）：

- **P1。** 依賴與結案順序：#33（依賴 CON-1；SPEC-CON 已在事件 47 phase-accepted）事件 58 結案；#34（PLN-1、CON-2）事件 59 派工、70 結案；#35（PLN-2、VAL-1、VAL-2）事件 71 派工、77 結案；#36（PLN-3）事件 78 派工、84 結案；#37（PLN-1、PLN-2）事件 85 派工、96 結案；#38（PLN-3、PLN-4、PLN-5、VAL-3）事件 97 派工、111 結案。每一張都在依賴結案之後才派工。
- **P2。** 引用鏈 OC-1 → `derivation-spec-pln.md` §6.0／§6.x（含 §13 的對應 CL）→ Issue；Issue 內文的雜湊（run record 第 4 節）由 SIA C13 以 §6.0＋§6.x＋引用行重建，6/6 相同。建立 Issue 之後才寫定的後續要求（R-29-PLN\*、R-30-PLN\*、R-32-PLN\*、R-33-PLN\*、R-34-PLN\*、R-35-PLN\*、R-36-PLN\*、R-37-PLN6-1 與前票移交事項）依事件 48 的做法在每張 PLN Ticket 的派工 pack 中逐條附上，並記在事件 49、59、71、78、85、97；這是 `decision-20261121-spec-con-phase-acceptance.md` 第 6 節 TI-CON-PLN-R29 允許的做法（第 4.3 節）。
- **P3。** 六份 worklog 有 E-1～E-9 與突變紀錄；pytest：#33 `9006 passed`、#34 `9223 passed`（主 checkout 與 `core.autocrlf=true` 的 checkout）、#35 `9325 passed`、#36 `9471 passed`、#37 `9988 passed`、#38 `10143 passed`。突變的原始腳本只在 Executor 的 scratchpad，Reviewer 與本 DA 沒有重做（第 9 節 NV-MUT-PLN），結論不依賴它們。
- **P4、P5。** #33：R1 PASS → DA 要求修改 → R2 PASS。#34：DA（BLOCKED-34-1）→ R1 BLOCKING → DA → correction → R2 PASS，R1-34-01～03 與 N-34-01 RESOLVED。#35：R1 PASS。#36：R1 BLOCKING → DA → correction → R2 PASS，R1-36-01 RESOLVED。#37：R1 BLOCKING → DA（兩次）→ correction（兩次）→ R2 BLOCKING → correction → 唯一一次 Alternate CLOSURE，R1-37-01／02、R2-37-01 RESOLVED。#38：R1 BLOCKING → DA → correction → R2 BLOCKING → DA → correction → 唯一一次 Alternate CLOSURE，R1-38-01／02、R2-38-01 RESOLVED。沒有 R3／R4，沒有 Final Adjudication，沒有未經處置的 blocking finding。Non-blocking：N-R2-33-01（worklog §13.1 更正）、N-35-01（R-35-PLN6-4，#38 的整合測試）、OBS-ALT-1～5、OBS-ALT38-1～5（第 4.2 節）。
- **P6。** 第 2 節第 5 點所列的 routing signals 都有 decision record（第 1 節的 Spec 欄）。事件 62：Orchestrator 把「`tests/test_planner_pln2.py` 補上 CL-PLN-11 的逐模組測試」判為契約內的 HOW。本 DA 確認這個讀法與 CL-PLN-11 一致——CL-PLN-11 禁止的是修改 PLN-1、PLN-2 的**既有** E-9 測試；`70f22ef` 只在 #34 自己尚未受審的測試檔**新增**一個測試，既有案例不變，而且由 #34 R1 審查。
- **P7。** 每張 Ticket 自己的產物（#33：`planner/__init__.py`、`guard.py`、`form.py`、`test_planner_pln1.py`；#34：`types.py`、`profile.py`、`understand.py`、`breaks.py`、`test_planner_pln2.py`；#35：`evaluate.py`、`test_planner_pln3.py`；#36：`replan.py`、`test_planner_pln4.py`；#37：`planner/llm/`、`test_planner_pln5.py`；#38：`assemble.py`、`run.py`、`test_integration_pln.py`）從其最終 subject 到 HEAD 都沒有 delta（`git diff --name-only <subject>..HEAD -- <files>` 全部為空；#38 對整個 `src`、`tests` 也為空）。與 SPEC-CON 不同，**沒有任何後續 Ticket 修改前一張 Ticket 的檔**（第 3.3 節 I-1），所以不需要補充陳述。
- **P8。** 六份 worklog 的最後 commit 都是 P8 的 record-only commit（`b1f51a5`、`34a71b6`、`8ac2e62`、`6885846`、`939e74a`、`b44f028`），結案節之後沒有再變更；SHA-256 的前綴等於事件 57、69、76、83、95、110 所記。
- **祖先關係。** 六個最終 subject、SIA 的 BASE 與 HEAD、PLN 的起點 `1dc2c91`、`873e37a`、`284e33b` 都是 HEAD 的祖先（`git merge-base --is-ancestor`）。

**SPLN-AC1：PASS。**

### 3.3 跨 Ticket 與跨 Spec 的 invariants、整合行為

| # | Invariant | Evidence | 判定與限制 |
| --- | --- | --- | --- |
| I-1 | PLN commits 只觸及 `planner/` 與自己的測試；每張 Ticket 只動自己範圍內的檔 | `git log 5edf511..HEAD -- src/moto_copilot/planner <六份 PLN 測試>` 只有 17 個 commits；`1dc2c91..HEAD` 中所有非 record-only 的 commit 恰好就是這 17 個；本 DA 以 `git diff-tree --name-status -r` 逐一核對：每一個只觸及第 3.2 節 P7 所列、屬於同一張 Ticket 的檔（例如 #37 的五個 commits 只有 `planner/llm/*` 與 `test_planner_pln5.py`；#38 的三個只有 `assemble.py`、`run.py`、`test_integration_pln.py`）。沒有 `tests/pln_synthetic.py` | 成立 |
| I-2 | PLN 沒有修改受保護路徑（§6.0「不得修改」、FM-6） | `git diff --name-only 1dc2c91..HEAD` 對 `plan`、`validator`、`sources`、`routes`、`routing`、`pace`、`contracts`、`ingest`、`experiments`、`app`、`DESIGN.md`、`README.md`、`docs/spec`、`docs/ui`、`docs/requirement`、`docs/cr`、`prototype`、`pyproject.toml`、`tests/conftest.py`、`CLAUDE.md`、`AGENTS.md`、`.claude`、`.streamlit`、Bindings、`binding-verification.md`、`PKG/`：**0 個路徑**；`git diff --name-status --diff-filter=MDR 1dc2c91..HEAD -- tests`：空（只有六個新增的 PLN 測試檔）。`5edf511..1dc2c91` 之間對 `plan/`、`validator/`、`sources/` 的變更是 SPEC-CON、SPEC-VAL 的 commits，已由各自的 phase acceptance 接受 | 成立 |
| I-3 | CL-PLN-10：`planner/__init__.py` 維持 PLN-1 的內容；`import moto_copilot.planner` 只載入 `form`、`guard` 與 `plan` | `git diff d4c0526..HEAD -- src/moto_copilot/planner/__init__.py` 為空（SIA C11；本 DA 的 I-1 也看不到其他 commit 觸及它）；本 DA 的 `python -I`（只加入 `src`）：`moto_copilot.planner` 之後 `sys.modules` 中 `moto_copilot.planner*` 只有 3 個（package、`form`、`guard`） | 成立 |
| I-4 | DD-PLN-2、CL-PLN-11：確定性部分不載入 LLM 與 HTTP client；`planner/llm/` 匯入時不載入 `anthropic` | 本 DA 的 `python -I` 探測：`moto_copilot.planner`、`moto_copilot.planner.run`、`moto_copilot.planner.llm` 三者之後都沒有 `anthropic`、`openai`、`httpx`、`requests`、`urllib3`、`aiohttp`、`experiments`；`run` 不載入 `moto_copilot.planner.llm`。搜尋 `src/moto_copilot/planner/`：`import anthropic` 只在 `llm/transport.py:102` 的函式內；`llm/transport.py:57` 的 `urllib.parse.urlsplit` 是 LM-3 的端點比對，不是請求端；沒有 `logging`。SIA C09 的 17/17 逐模組隔離 | 成立（受審 source）。`routing.valhalla`、`ingest` 的傳遞載入依 #35 C-4、#36 C-11 的已裁決判讀，不是 `planner` 直接匯入 HTTP client |
| I-5 | SPLN-AC4：沒有支出路徑 | 搜尋 `src/`：`SpendAuthorization(` 只出現在 `planner/llm/budget.py` 的模組說明（第 4 行）與 `__repr__` 的字串（第 129 行），沒有任何建構呼叫；`app/` 中沒有 `SpendAuthorization` 或 `anthropic`。SIA C08 的 AST 結果相同；Orchestrator 在事件 94、109 的補查相同 | 成立 |
| I-6 | PLN-2 → PLN-3 → PLN-4 → PLN-6 的資料流（休息的類別與方向、ETA 含休息、RI 守門、`failure` 先於 `found`、最後一輪的安排進 AS-1） | SIA §5.1 的交界表與 §4 的 P01-01（逐步呼叫計數，`check_category_scheme`＝`compute_eta`）；`tests/test_integration_pln.py` 的 AC(1)（44 個候選，守門與 ETA 都是 45 次）。本 DA 沒有另做行為 probe；本 DA 重跑的 full pytest 包含該檔並全部通過 | 成立（合成範圍） |
| I-7 | CL-PLN-4（R-32-SIA-1 的 SPEC-PLN 部分）：模板的道路名稱與站名只由 `is_road_name_usable`、`is_mask_eligible` 決定 | 本 DA 閱讀 `planner/assemble.py` 的 `_road_list`（去前後空白、去空字串、依序去重；非空且全部可用才列，否則不列任何一個）與 `_station_names`（`name` 非 `null` 且合格才以名稱，否則 `checkpoint_label(None, "fuel_station", id)`），與 CL-PLN-4 第 1、2 點一致；`tests/test_integration_pln.py` 中 R-32-PLN6-5 的兩個測試（只有數字的道路名稱 `330`、`1`、`00`、`84.0` 與等於餘裕、里程、時間的名稱；不可用名稱改用 S3、EXPLAIN 的 `road_names` 為空）。SIA §7 把 R-32-PLN6-1～5 記為合成接線 coverage PASS，沒有逐字寫出「CL-PLN-4」，但 R-32-PLN6-4 就是「依 CL-PLN-4 第 1～5 點組成」，本 DA 判定 R-32-SIA-1 的 SPEC-PLN 部分已被涵蓋 | 成立。INV-T 仍是論證加有限的列舉與產生的測試，**不是窮舉** |
| I-8 | CL-PLN-23、CL-PLN-24：對外的 `Clarification` 是 `run.Clarification`＋不透明的 `PendingRun`；轉匯出的三個 Outcome 類別保持 class identity | SIA §5.1；#38 Alternate §3～§4；SIA P02-05～09（錯誤邊界在呼叫端例外待處理時沒有回顯、沒有 chain） | 成立。直接以錯誤參數建構轉匯出類別的回顯是 CL-PLN-24 記錄的已知限制（TI-PLN-ERR-1） |
| I-9 | 跨 Spec：SPEC-CON、SPEC-VAL 的產物只被消費、沒有被修改；TX-EXPL、TX-CPLABEL 不變 | I-2：`plan/`、`validator/`、`sources/` 在 PLN 期間沒有 delta；CON、VAL 的測試在 `10143 passed` 之內；SIA P01／P02 的每個 PlanResult 都通過 `validate_plan_response`（AS-7、E-8） | 成立。與 `decision-20261121-spec-con-phase-acceptance.md` 第 6 節「CON 產物的變更控管」一致 |
| I-10 | 用語（E-7、SPLN-AC7） | 本 DA 以 `P90`、`百分位`、`分位數`、`警特報`、`Google`、`驗證過`、`已驗證`、`只留在` 搜尋 `src/moto_copilot/planner/`（含註解與 docstring）：只命中 `llm/prompts.py:259～261` 三行，都是提示中的**禁止句**；SIA C15 對提示、固定文字與六份測試的人工核對 | 成立 |
| I-11 | FM-6 與 E1 的凍結不受影響 | 第 3.4 節與第 7 節 | 成立 |

**整合行為。** SIA §4 以 `LlmPlanner(ScriptedTransport)` 經 `start_plan` → `run.Clarification` → `continue_plan` → `plan`，以及 17＋9 個失敗與錯誤邊界情境（UNDERSTAND 拒答與不合格輸出、輸入保護、休息排不進去、守門拒絕、規則 3 拋出例外、模板無法追溯、Planner 寫入其他狀態、resolver 例外、詞彙與工具名稱觸發 LM-6 等）證明：失敗時不產生可作為建議的計畫，Planner 的文字不改變任何狀態或規則結果，沒有網路與 client 建構。這是 SPEC-PLN 的確定性部分與腳本化 Planner、SPEC-CON、SPEC-VAL、`routes`、`routing`（Snapshot Mode 的合成快照）、`pace` 之間的整合證據；**不是**真實 Planner 的表現、提示的正確率、真實資料來源、正式 resolver、詞彙表內容或介面顯示鏈的證據，也不描述真實資料上的表現（第 8、9 節）。

### 3.4 本 DA 在 HEAD `a32a349` 親自執行的 gates 與檢查

| 指令／檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider` | **10143 passed in 179.87s**，exit 0；沒有 xfailed／xpassed／skipped 的摘要行（Python 3.11.2）。等於 SIA 的兩輪與 #38 Alternate 的 `10143 passed` |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 四項都 OK |
| `git ls-files -- 'data/*' '.env' \| wc -l`；`git ls-files` 中 `data/` 開頭、`.gpx`、`.fit`、`.key`、`.env`（含子目錄）的路徑計數（只比對 index 的路徑字串，只印數量） | 0；0 |
| `git log 5edf511..HEAD` 對 `planner/` 與六份 PLN 測試；`1dc2c91..HEAD` 每個 commit 的非 record-only 路徑數；17 個 commit 的 `git diff-tree --name-status -r` | 第 3.3 節 I-1 |
| `git diff --name-only 1dc2c91..HEAD` 對受保護路徑；`--diff-filter=MDR` 對 `tests`；`--diff-filter=A` 對 `tests`、`src` | 第 3.3 節 I-2：受保護路徑 0；修改或刪除的測試 0；新增的只有 17 個 `planner/` 檔與 6 個 PLN 測試檔 |
| 六個最終 subject 到 HEAD 對各自產物的 `git diff --name-only`；`git diff --name-status ddb92d1..HEAD`；`git merge-base --is-ancestor` | 第 3.2 節 P7 與祖先關係；第 3.1 節 |
| `python -I`（只加入 `src`）匯入 `moto_copilot.planner`、`.planner.run`、`.planner.llm` 後檢查 `sys.modules` | 第 3.3 節 I-3、I-4 |
| 限定 `src/`、`app/`、`src/moto_copilot/planner/` 的搜尋（`SpendAuthorization(`、`anthropic`、HTTP 與 `logging` 匯入、E-7 用語） | 第 3.3 節 I-4、I-5、I-10 |
| FM-6 的 16 個檔與 `experiments/e1_lite/ANALYSIS_PLAN.md` 的規則 T SHA-256（`git show HEAD:<path>`，CR LF 換成 LF） | 17 個值都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值；`ingest/`、`pace/`、`experiments/e1_lite/` 的追蹤 `.py` 仍是 12 個（加 `contracts/` 四個＝16） |
| SIA、13 份 Ticket audit records、六份 worklog、SPEC-PLN 與各 DA records 的 SHA-256 與 git 歷史 | 第 3.1、3.2 節與表頭 |

## 4. Ticket findings、observations 與其他事項的處置

### 4.1 Findings

- **R1-34-01～03、N-34-01**：RESOLVED（#34 R2）。**R1-36-01**：RESOLVED（#36 R2）。**R1-37-01、R1-37-02、R2-37-01**：RESOLVED（#37 Alternate）。**R1-38-01、R1-38-02、R2-38-01**：RESOLVED（#38 Alternate）。SIA 的 P02-05～09 與 §5.3 沒有新的 integration-level evidence 推翻它們，SIA 沒有重開（治理 §4.7）。
- **N-R2-33-01**（Low）：#33 worklog §13.1 已更正；「合成路十字口三號」不得當作誤擋的例子，由 R-33-DOC-1 傳給 G-APP／G-DOC。**N-35-01**（Low）：由 R-35-PLN6-4 在 #38 的整合測試接手（SIA §6 #35 列）。
- 各 Ticket 的 concerns（#33 C-1～C-12、#34 C-1～C-15 與 NC-34-2～4、#35 C-1～C-11、#36 C-1～C-12、#37 C-1～C-20、#38 C-1～C-21）都已由 Reviewer 判為在契約內，或已由 DA 裁決並實作（例如 #33 C-10、#34 C-13、#37 C-13、#38 C-7）；它們的後續承接由 SIA §9 的附錄逐項保存（本 record 不重述），屬之後 work items 的事項列在第 6 節。
- 依治理 §1.2，下列 follow-ups 在 acceptor 接受並授權前只是 tracked items；已寫進既有 derivation 的，依該 derivation 的 boundary determination 執行。**本 phase acceptance 不授權任何程式或測試的修改。**

### 4.2 Reviewer 點名由 DA 決定的 observations（本 record 的處置）

Alternate Reviewer 都判定這些項目**不是現行契約的違反**；擴大錯誤邊界屬 DA 的新設計。本 DA 的處置如下，都不改變 accepted 語義，也不是任何 SPLN-AC 的未完成部分：

| ID | 內容（摘要） | DA 處置 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| OBS-ALT38-1（Low） | 呼叫者**直接**以錯誤型別建構 `Rule5Gate`、`FormBlocked` 時，`repr` 會顯示那個值 | **已知限制**，不在本 run 修正。產品路徑不會發生：這些物件只由 `planner` 自己的程式以已檢查的值建構，CL-PLN-24 第 3 點已規定呼叫者不得自行建構 Outcome 物件。列入 TI-PLN-ERR-1 的候選範圍 | DA（TI-PLN-ERR-1） | 開始硬化：**acceptor** 的直接指示（新 Lightweight work item）；範圍由 DA 決定 |
| OBS-ALT38-2（Low） | 6 個 property getter 不在錯誤邊界內；手寫的唯讀 class 沒有 `__delattr__` | **已知限制**（getter 不接受呼叫者的參數，讀屬性與 `del` 屬物件層級操作，與 OBS-ALT-2 同類）。列入 TI-PLN-ERR-1 的候選範圍；G-APP 不得以 `del` 或物件層級操作改動 `run` 回傳的物件 | DA；G-APP Executor 知悉 | 同上 |
| OBS-ALT38-3（Low） | 呼叫者刻意改寫 `PlanResultInvalid.args` 後被放行 | 不需要動作（需要刻意的呼叫者程式，沒有資料路徑） | — | 擴大時 DA |
| OBS-ALT38-4（資訊） | G-APP 建構前票的輸入型別（`DuskInput`、`StationInputs`、`RoadEventsInput`、`RiderProfile` 等）被拒時訊息固定，但保留呼叫端的 `__context__` | TI-PLN-ERR-1 的候選範圍**包含**這些輸入型別（是否真的納入，於 acceptor 指示該 work item 時由 DA 決定）。在那之前記為 G-APP 的要求 **R-PLN-APP-2**：G-APP 不在處理可能含私有資料的例外的 `except` 區塊內建構這些輸入（第 6 節） | DA（G-APP derivation 時寫入）；Orchestrator 傳遞 | DA；TI-PLN-ERR-1 本身需 acceptor |
| OBS-ALT38-5（資訊，H-2） | 被規則 5 拒絕的 Planner 文字若含座標樣式，`rule5_log[*].untraceable_values` 會留下分開的數字片段 | 維持 SPEC-VAL／SPEC-CON 的既定設計（S13、R-32-PLN6-1），本 run 不改留存內容；G-APP 不顯示、不記錄 `untraceable_values`（**R-PLN-APP-3**，第 6 節）。不寫成「結果中絕不可能有座標樣式的片段」 | G-APP Executor；Orchestrator 傳遞 | 改變留存內容：DA（SPEC-VAL／SPEC-CON 的修訂） |
| OBS-ALT-1～3 | 非 `Exception` 的 `BaseException`、物件層級操作、`capture_locals` 不在 PLN-5 公開 callable 的錯誤邊界內 | **已知限制**；G-APP 不開啟 traceback 的 locals 擷取、不以 `BaseException` 的處理作為隱私保證（併入 R-PLN-APP-2 的同一份 G-APP 要求） | G-APP Executor；Orchestrator 傳遞 | 擴大邊界：DA |
| OBS-ALT-4、5 | OBS-ALT-4：`messages.create` 拋出不是 `Exception` 的 `BaseException` 時預留被 release、入帳 0，而該次呼叫可能已經送出——**這個方向會少計支出**；OBS-ALT-5：不可能的超大 token 數使預留留在在途，方向是保守的 | **已知限制**，現在沒有任何支出路徑（I-5），所以不影響本 Spec。OBS-ALT-4 不是保守的方向：W-PLN-LIVE 的 derivation 在任何真實支出之前**必須**決定是否改為以最壞情況入帳（Alternate 的建議），並與 R-37-LIVE-1 的每次執行支出紀錄一起處理；OBS-ALT-5 一併判定 | DA（W-PLN-LIVE derivation）；W-PLN-LIVE 的 Executor | **acceptor**（RB-4 的支出授權）之後 DA |

### 4.3 其他事項

- **TI-CON-PLN-R29**（`decision-20261121-spec-con-phase-acceptance.md` 第 6 節）：**自本 record 起結束。** Orchestrator 採用該列允許的做法——不修改 GitHub Issues #33～#38 的內文，改在每張 PLN Ticket 的派工 pack 逐條附上後續要求並記在 run record（事件 48；派工事件 49、59、71、78、85、97）；各 Ticket 的 R1／R2／Alternate 以 pack 中的要求為契約的一部分審查，SIA §7 把 PLN 內部 handoff 記為合成接線 coverage PASS。GitHub 上 Issue 的現況不由本 DA 核對（第 9 節 NV-ISSUE-PLN）。
- **事故 NC-34-1**（run record 事件 67）：#34 的 Executor 在 worktree 建立失敗後，於主 checkout 執行了 `ls data`（輸出被 `head -0` 丟棄）與 `test -e data`，輸出只有 `data-dir-present: yes`。依事件 67 的紀錄，沒有任何檔名或內容出現在輸出、log、檔案或 commit 中；本 DA 沒有、也不能重新取得那次的 transcript 來核對（只依 run record 的陳述）。它違反了 root `CLAUDE.md`「不列出 `data/`」的規則，但**不是**`decision-20261117-high-risk-categories.md` 第 5 節所稱的「已實際外洩」（沒有私有資料進入 git 歷史、提交的紀錄或第三方），也不是 SPEC-PLN 產物的缺陷，所以**不影響本 phase acceptance**。事件 67 之後的派工都寫明兩條規則，事件 71、78、85 的 transcript 掃描沒有再發生。是否需要任何 RB-7 的後續處理（例如另作紀錄或調整派工規則）屬 **acceptor**；Owner：Orchestrator（已記錄並告知 acceptor）。本 DA 在本次工作中沒有以任何指令檢查 `data` 或 `.env` 的路徑。
- **Run record 第 5 節 frontier 的 audit 欄**：#34 列是「—」，#36 列只有 R1（BLOCKING），#37 列只有 R1（BLOCKING），與實際的 closure records 不一致（SIA §6 已指出）。第 6 節事件與 §8.1 正確，closure evidence 不受影響。記為 **TI-PLN-RUN-1**（Owner：Orchestrator；record-only 的索引同步；required authority：Orchestrator），不是條件。

## 5. 分配到的 AB 部分與累積 evidence（`derivation-spec-pln.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；AB-1、AB-5、AB-9、AB-12 另須實際執行的證據。SPEC-PLN 單獨不能使任何 AB 整體 PASS。

**Spec 層級 AC（derivation §8.1）：**

| Spec AC | 狀態 | Evidence 與限制 |
| --- | --- | --- |
| SPLN-AC1 | **PASS** | 第 3.2 節；SIA §5.2、§6 |
| SPLN-AC2 | **PASS（合成範圍）** | `tests/test_integration_pln.py` 的 AC(1)、AC(2) 在最終 subject 上通過（SIA C07 `155 passed`；本 DA 的 full pytest 含它）；SIA §4 的入口計數證明實際經過每一個環節（PLN-1～PLN-5、SPEC-VAL、`routes`）；第 3.3 節 I-6 |
| SPLN-AC3 | **PASS（有限的合成 evidence 加程式閱讀）** | SIA §4 的 P01-02～17、P02-01～04 與各 Ticket 的 fail-closed 測試；Planner 的輸出不代替路線或數值（P01-04、P01-16）。不是全稱的證明 |
| SPLN-AC4 | **PASS** | 第 3.3 節 I-5；E-4 的網路 guard 與 client 計數（SIA C05、§3）；SIA P01／P02 的網路嘗試 0、client 建構 0 |
| SPLN-AC5 | **PASS** | 第 3.3 節 I-2～I-4、I-11；第 3.4 節。SPEC-B1、SPEC-R1、SPEC-E1、SPEC-RTE、SPEC-CON、SPEC-VAL 的測試都在 `10143 passed` 之內 |
| SPLN-AC6 | **PASS** | SIA §5.2 第二表逐項（TI-RTE-PLN-1、TI-RTE-PLN-2、C-27-3、C-27-4、C-27-5、TI-RTE-SIA-01、C-24-2、C-25-1、CL-B1-5／RI-1～RI-3）；本 DA 抽查 `tests/test_planner_pln3.py` 的 EV-3 測試（每一次 ETA 之前守門、另一個 `category_scheme` 時沒有候選也沒有 ETA）。C-27-3 的殘餘（讀凍結路線目錄時的比對）屬 G-E2 |
| SPLN-AC7 | **PASS** | 第 3.3 節 I-10；SIA C15。腳本化的結果沒有寫成 LLM 的實際表現、AB-1／AB-9 的實際執行或 E2 的結果 |

**分配的 AB 部分（derivation §7）：**

| AB | SPEC-PLN 分配部分 | 分配部分的狀態 |
| --- | --- | --- |
| AB-1 | ①–⑧ 流程中主程式的確定性部分與 Planner 的介面，以合成輸入與腳本化的 Planner 證明 | **自本 record 起完成（合成範圍）。** 端到端的實際執行證據（W-PLN-LIVE、G-SRC、G-APP、W-PLN-RREQ）不在本分配，OC-1 §3.2 要求實際執行。**AB-1 不是 PASS** |
| AB-2 | 行程描述的解讀與驗證、一次追問與回覆的套用、來回與單向、期限的名稱、輸入保護、休息需求 | **自本 record 起完成（合成範圍）。** 詞彙表的內容（G-KB）與提示的實際正確率（W-PLN-LIVE）不在本分配；AB 整體的分配核對未到期。**本 record 不記 AB-2 為 PASS** |
| AB-3 | `ridden_share_pct` 填入 RouteSummary | **自本 record 起完成（合成範圍）。** GPX 上傳、Profile 更新、涵蓋度顯示（G-ING、G-APP）不在本分配。**AB-3 不是 PASS** |
| AB-4 | 每一次 ETA 之前的 RI 守門接線、每個候選的典型與保守估計 | **自本 record 起完成（合成範圍）。** ETA 的計算本身是凍結的 `pace`（SPEC-B1／E1），介面與文件的用語屬 G-APP、G-DOC。**本 record 不記 AB-4 為 PASS** |
| AB-6 | 加油停留與加油休息的安排、重新規劃的加油、規則 2 的接線 | **自本 record 起完成（合成範圍）。** 真實加油站資料（G-SRC）、第一次規劃的加油策略與行程描述中指定的加油（W-PLN-ACQ、Q-PLN-FUEL-1）不在本分配。**AB-6 不是 PASS** |
| AB-7 | 候選迴圈、重新規劃的合法性與停止、無可行解的報告、評估失敗、規則 5 的關卡、Planner 不能改寫狀態 | **自本 record 起完成（合成範圍）。** 規則 3（W-VAL-R3，BLOCKED，acceptor）與介面上「規則 5 不通過時不顯示狀態」的顯示鏈（G-APP）不在本分配。**AB-7 不是 PASS** |
| AB-10 | NFR1：數值與證據來自工具（AS-6、AS-7）；NFR2：輸入保護與送給 LLM 的內容（GD、LM-6）；NFR4：UNKNOWN 的傳遞與失敗不產生計畫；NFR5：注入證據的 `simulated` 原樣保留 | **程式與合成 evidence 具備。** GD 與 LM-6 是樣式比對，**不宣稱**能擋下所有私人位置、所有檔名或路徑（CL-PLN-9、R-33-DOC-1）；真實資料上的表現 **NOT VERIFIED**（acceptor，RB-7）；OBS-ALT38-5 的限制如第 4.2 節。**AB-10 不是 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | **自本 record 起完成。** Release gate（RB-1）與其他 Spec 的同類條件不在本分配 |

不分配：AB-5（W-VAL-R3、W-CON-WX，BLOCKED）；AB-8（G-APP）；AB-9（W-PLN-KB，BLOCKED）；AB-11（G-E2）；AB-12（G-DOC）。§9.2 的 TI-RTE-PLN-1、TI-RTE-PLN-2、C-27-4、C-27-5、TI-RTE-SIA-01、C-24-2、C-25-1、CL-B1-5 依 SPLN-AC6 的 evidence **作為 SPEC-PLN 承接的 tracked items 自本 record 起結束**；C-27-3 的殘餘轉 G-E2。

## 6. 跨 Ticket 的 tracked items 與承接

下列都**不是已完成的項目**，也不是 SPLN-AC 的未完成部分。「Required authority」欄寫的是推進該項所需的權限。

| ID | 內容 | 來源 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| TI-VAL-U4 | 規則 5 道路名稱判斷式 U4′ 的收緊方案（已寫定，trigger：真實引擎名稱出現 U4′ 排除的名稱、之後有 Ticket 改 `rule5.py` 步驟 3，或 acceptor 要求）；L8、L9 | `decision-20261121-issue32-qda.md` §11；SPEC-VAL phase acceptance §6 | DA；Orchestrator 傳遞 | DA（trigger 成立時 derive）；trigger 前單獨進行時 acceptor |
| TI-VAL-RSV-1 | subnormal 保留油量：producer 端 fail closed 的修正方向已寫定；SIA P02-04 確認目前產品 fail closed（`evaluation_failed`） | SPEC-VAL phase acceptance §4 | DA；Orchestrator 傳遞 | DA（既定 trigger）；提前進行時 acceptor |
| TI-PLN-TL3-1 | 是否在型別層收緊 `RoadEventsInput`（CL-PLN-16 第 3 點）；`start_plan` 的送出前檢查已接上 | `decision-20261121-issue35-qda.md` §3.2 | DA（G-SRC derivation） | DA |
| TI-PLN-BR5-1 | 第一次規劃的加油休息的 BreakArrangement `origin`；在那之前不得擴充列舉 | `decision-20261121-issue34-r1-qda.md` §2.7 | DA（W-PLN-ACQ derivation） | DA；W-PLN-ACQ 的前提含 acceptor（RB-3、RB-4） |
| Q-PLN-FUEL-1 | 行程描述中指定的加油與第一次規劃的加油策略；v1 以 UN-7 fail closed | `derivation-spec-pln.md` §9.1 A-6、§9.2 | DA（W-PLN-ACQ） | 取消 UN-7：**acceptor** 指示（A-6），之後 DA derive |
| TI-PLN-UX-1 | `not_in_gazetteer` 而 `unresolved` 為空時的顯示文字是否另訂；目前沿用 acceptor 已確認的 U-16 文字 | `decision-20261121-issue38-qda.md` §2.2、§3.2 | DA（G-APP、G-DOC 時提出） | DA；改動已確認的文字依提案流程由 acceptor 確認 |
| TI-PLN-ERR-1 | 轉匯出的 `BreakBlocked`、`RefuelUnsupported`、`PreparationFailed` 的 constructor 硬化；候選範圍另含 OBS-ALT38-1、2、4（第 4.2 節）。需要修改已結案的 `types.py`、`evaluate.py`，屬新的 Lightweight work item；本 DA 不認為它是完成 OC-1 所必需 | CL-PLN-24；`decision-20261121-issue38-qda.md` §7 | DA | **acceptor** 的直接指示；範圍由 DA 決定；修改後依治理 §3.8 作審後驗證 |
| Q-ACC-37-1 | 支出上限以估計值、在同一次程式執行中累計；跨次執行的累計與預留差額 | `decision-20261121-issue37-qda.md` §4 | **acceptor**；Orchestrator 在 W-PLN-LIVE 的授權請求中逐字轉達 | **acceptor**（RB-4） |
| R-37-LIVE-1 | 一個行程中只建立一份對應於一次授權的 `SpendAuthorization`；每次執行的估計支出記錄；跨次累計由該 work item 負責；另含 OBS-ALT-4、5 的重新判定（第 4.2 節） | 同上 §3.2 | W-PLN-LIVE 的 Executor；DA（derivation） | **acceptor**（RB-3、RB-4）之後 DA |
| R-37-APP-1 | 出發油量的輸入元件只接受整數或一位小數（0～100） | 同上 §3.2 | G-APP Executor；DA（G-APP derivation） | DA |
| R-38-APP-1 | 只以 `isinstance(outcome, run.Clarification)` 辨認追問；`pending` 存在同一行程的 session state、原樣交回 `continue_plan`，不讀取、不序列化；不自行建構 Outcome | `decision-20261121-issue38-qda.md` §3.2；CL-PLN-23、CL-PLN-24 | G-APP Executor；DA（G-APP derivation） | DA |
| **R-PLN-APP-2**（本 record 新增，傳遞事項） | G-APP 不在處理可能含私有資料的例外的 `except` 區塊內建構前票輸入型別；不開啟 traceback 的 locals 擷取；不以 `del` 或物件層級操作改動 `run` 回傳的物件；`PlanResultInvalid` 當成程式錯誤處理、替換後的錯誤不顯示原因（#38 C-14、C-17） | 第 4.2 節（OBS-ALT-1～3、OBS-ALT38-2、4）；#38 worklog §16.3 | DA（G-APP derivation 時寫入）；Orchestrator 傳遞 | DA |
| **R-PLN-APP-3**（本 record 新增，傳遞事項） | G-APP 不顯示、不記錄 `rule5_log[*].untraceable_values`；`output_validation_error` 與其他非 `plan` 結果不顯示計畫狀態（H-4 的顯示鏈） | 第 4.2 節（OBS-ALT38-5）；`decision-20261117-high-risk-categories.md` 第 5 節 H-4 | 同上 | DA；改變留存內容屬 SPEC-VAL／SPEC-CON 的修訂（DA） |
| R-33-KB-1、R-34-KB-1、NC-34-2、R-32-KB-1～3 | 詞彙表的公路名稱與別名不被 GD 擋下；`turnaround` 保留代號、名稱唯一；`aliases` 的現有邊界；規則 5 遮蔽名稱的資格 | 各 QDA record | DA（G-KB derivation） | DA；詞彙表選哪些公路與地標：**acceptor**（A-4） |
| R-33-DOC-1、R-32-DOC-1～3、TI-PLN-DOC-1、TI-PLN-SB6-1 | 輸入保護是樣式比對與其限制（含 CL-PLN-9）、U-3 說明、SPEC-001／`DESIGN.md` 的文字同步、E2 題目的檢查 | 各 QDA record；derivation §9.2 | DA（G-APP、G-DOC、G-E2） | DA；改到已接受或已凍結的文字時依 Bindings RB-5 與 acceptor |
| R-35-SRC-1、R-32-SRC-1～3、TI-RTE-SRC-1、C-8-1 | 路況來源可用時一定附 `EV-ROAD`；加油站欄位與 simulated 標記；規則 3 的 k 與 `in_range` | 各 QDA record；derivation §9.2 | DA（G-SRC、W-VAL-R3） | DA；憑證與真實資料：**acceptor**（RB-3） |
| R-32-RTE-1、2 | 路線引擎的道路名稱 | `decision-20261121-issue32-qda.md` | DA | DA |
| C-27-3 殘餘、TI-PLN-E2-1 | 讀凍結路線目錄時的比對；E2 的 A3 使用同一組提示與提示的凍結 | derivation §9.2 | DA（G-E2） | DA；正式實驗：**acceptor** |
| TI-C13-2、C-13-7、TI-FRZ-1 | `contracts/` 的樣式收緊；之後的 derivation 寫明是否觸及 FM-6（本 Spec 不觸及） | derivation §9.2 | DA | 觸及 FM-6 時 **acceptor** |
| **PLN 產物的變更控管**（本 record 新增，重述既有規則） | SPEC-PLN 自本 record 起是已 phase-accepted 的基線。之後任何修改 `planner/` 的工作須由 DA 在某份 derivation 內 derive 並經該工作的 audit；CL-PLN-10、CL-PLN-11 的永久不變條件（`planner/__init__.py` 的形狀、PLN-1／PLN-2 的既有 E-9 測試不得修改）持續有效；影響已接受介面（`run` 的 `__all__`、Outcome、`PlannerSteps`、TL-\*）時由 DA 依治理 §3.8 判定審後驗證 | 本 record；治理 §3.8、§5.3 | DA；Orchestrator 不派未經 derive 的 `planner/` 修改 | DA；改變 OC-1 語義則 acceptor |
| NC-34-1 | 私有資料規則的事故（第 4.3 節） | run record 事件 67 | Orchestrator（已記錄並告知 acceptor） | **acceptor**（RB-7 的後續，若有） |
| **TI-PLN-RUN-1**（本 record 新增） | run record 第 5 節 frontier 的 audit 欄同步（#34、#36、#37） | 第 4.3 節；SIA §6 | Orchestrator | Orchestrator（record-only） |
| TI-CON-PLN-R29 | — | 第 4.3 節 | — | **自本 record 起結束** |

## 7. 對 E1 Lite 與 FM-6 的影響

**沒有影響。** FM-6 的 16 個檔（`ingest/`、`pace/` 下全部 `.py`，`contracts/` 的四個檔，`experiments/e1_lite/` 下全部 `.py`）與分析計畫 `experiments/e1_lite/ANALYSIS_PLAN.md` 在 HEAD 的規則 T SHA-256 都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值（第 3.4 節）；`git diff --name-only 1dc2c91..HEAD` 對 `contracts`、`ingest`、`pace`、`experiments` 為空，指紋目錄沒有新增 `.py`。`planner/` 不在 FM-6 範圍內；`planner` 匯入 `pace`、`contracts.validate` 等既有名稱，反向不成立。E1 的凍結（FM-20261120-01）不因本 record 改變。本 DA 沒有執行任何 `experiments/` 腳本，也沒有讀凍結產物。

## 8. Boundary 的事實陳述

- **在 OC-1 boundary 內**（`derivation-spec-pln.md` 第 3 節）。SIA 第五範圍判定 traceability 與 allocation 符合，沒有 boundary finding；CL-PLN-1～24 都由 DA 記為治理 §5.3 第 2 類，不改變 accepted 語義。
- **§8.2 的項目都不在本接受內、不記為已涵蓋**：第 5 節的全部 work items（W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB 為 BLOCKED；W-PLN-ACQ、W-PLN-RREQ 未 ready）；真實資料與真實 API 上的表現（提示的正確率、拒答率、費用）；Rider Profile 與詞彙表的檔案；介面的顯示（G-APP）；E2；`DESIGN.md`、SPEC-001 的文字同步（G-DOC）。以合成資料與腳本化 Planner 得到的結果只證明程式的行為。
- **Run 4 是 mock-only，沒有任何 API 支出。** Planner 的支出、真實來源、詞彙表與 Profile 檔、介面、E2 與文件同步都在 Run 4 的範圍之外；本 record 沒有把任何一項記為涵蓋。本 record 的每一項判定都只依合成資料、程式閱讀與離線測試；沒有讀取私有資料，沒有真實 API、真實路線請求、真實加油站或氣象資料。任何數字都不是 E1 Lite 或 E2 的結果。
- **全 boundary 的涵蓋核對未到期。** SPEC-PLN 是本 run 的最後一份 Spec，但**不是** OC-1 最後一份未結 Spec（G-SRC、G-KB、G-RREQ、G-APP、G-ING、G-E2、G-DOC 等未 derive；W-\* 如上）。依治理 §4.7，全部 derived Specs 的分配涵蓋核對由同一 OC-1 最後一份未結 Spec 的 SIA 進行；本 record 不作這項核對，也不宣稱 OC-1 的 acceptance boundary 已被涵蓋。

## 9. BLOCKED、NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| W-PLN-LIVE | 以真實 API 執行 Planner 的三個步驟；提示的實際效果；Sonnet 5.5 對 LM-1 參數的實際回應；token 上界與 256 預留的有效性（CL-PLN-19）；AB-1、AB-9 的實際執行 | **BLOCKED／NOT RUN**（SIA NR-SPLN-LIVE） | **acceptor**（RB-3、RB-4；Q-ACC-37-1）；之後 DA |
| W-VAL-R3、W-CON-WX | 規則 3 的判定、WeatherSegment；規則 3 的 stub 與 `weather = []` 不是天氣的實作（SIA NR-SPLN-R3-WX） | **BLOCKED** | **acceptor**（RB-3、C3）；之後 DA |
| W-PLN-KB、W-PLN-ACQ、W-PLN-RREQ | 知識庫與 `citations`、PLANNER_ACQUIRE 與第一次規劃的加油、正式的 `resolve_route` 與詞彙表（SIA NV-SPLN-ACQ-KB、NV-SPLN-SOURCES） | W-PLN-KB **BLOCKED**；其他未 ready | **acceptor**（A-4、RB-3、RB-4）；DA（derivation） |
| NV-PLN-REAL | 真實 GPX、保留行程、住家附近的位置、真實騎乘分布上的輸入保護與 LM-6 表現（SIA NV-SPLN-PRIVATE；各 Ticket 的 NV-\*-PRIVATE／REAL） | **NOT VERIFIED** | **acceptor**（RB-7 的逐路徑授權） |
| NV-PLN-APP | 介面上的狀態、UNKNOWN、來源、內部紀錄不顯示、`pending` 的續接、欄位精度（SIA NV-SPLN-APP；NV-38-APP） | **NOT VERIFIED**（G-APP 未實作） | DA（G-APP derivation）；UI Delta Review 屬 **acceptor** |
| NR-PLN-EXP | 正式 E1 Lite、E2（SIA NR-SPLN-EXPERIMENT） | **NOT RUN** | **acceptor**（正式實驗、保留行程、支出）；DA derive |
| NV-PLN-DOC | `DESIGN.md`、SPEC-001、`README.md` 的文字同步與實際 How to Run（SIA NV-SPLN-DOC） | **NOT VERIFIED**（不是本 Spec 的 AC） | DA（G-DOC）；改動 reserved baseline 時 **acceptor** |
| NV-ISSUE-PLN | GitHub 上 Issues #33～#38 的現況與原文位元組的雜湊（SIA NV-SPLN-REMOTE；各 Ticket 的 NV-\*-ISSUE） | **NOT VERIFIED by this DA**（沒有原文檔、沒有呼叫 GitHub）；SIA C13 以重建的原文核對 | **Orchestrator** |
| NV-MUT-PLN | 六張 Ticket 的突變腳本與完整輸出只在 Executor 的 scratchpad；#37 C-19（移除鎖的突變存活，鎖的原子性只有程式閱讀與結構性 probe 的證據） | 未由 Reviewer 或本 DA 重做 | Executor／Orchestrator（資訊）。SIA 與本 record 的判斷不依賴突變結果 |
| NV-PLN-UNIVERSAL | 全部 Unicode、全部名稱、全部輸入與全部例外類別的全稱性質（INV-T、GD、LM-6、錯誤邊界） | 不宣稱；只限實際測過與論證的範圍 | DA（限制的說明） |
| NV-PY | evidence 只在 Python 3.11.2（Windows）上取得；其他平台、無 GIL 的 build、真實 UI 執行緒 | 其他版本與平台 **NOT RUN** | Orchestrator 追蹤；DA 在 G-DOC 決定文件寫法（同 SPEC-CON、SPEC-VAL） |
| 已補齊 | NV-SPLN-BIND（事件 113）；各 Ticket 的 R1／R2／Alternate 與 Executor binding（事件 50、55、64、66、68、74、79、81、82、86、91、93、94、98、100、102、104、107、109）；NV-ALT-APP 的 `src/`、`app/` 搜尋（SIA C08；事件 94、109；本 DA 第 3.3 節 I-5）；NV-36-C-01（事件 83） | 由 dispatcher 補齊，本 DA 核對了 record 雜湊與事件內容，沒有取閱外部 rollout | — |

## 10. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-PLN 的 phase acceptance；沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，沒有修改 SPEC-PLN 的 AC、invariant、gate 或 CL-PLN-1～24。
- 第 4.2 節對 OBS-ALT-1～5、OBS-ALT38-1～5 的處置把 Alternate 已判為「在契約內」的行為記為已知限制，並把對之後 work items 的要求記成 tracked items（R-PLN-APP-2、R-PLN-APP-3）；它們在 G-APP 的 derivation 中才成為契約，現在不授權、不要求任何工作。TI-CON-PLN-R29 的結束、TI-PLN-RUN-1 與「PLN 產物的變更控管」重述既有的規則或事實。
- 沒有新增 Must 或 Should，沒有恢復已接受的 Scope Reduction，沒有修改 OC-1 的 acceptance boundary。沒有豁免任何 audit 或 gate；沒有 defer 任何 blocking finding；沒有改變高風險類別（PLN-1：H-2、H-3、H-4；PLN-2：H-4；PLN-3：H-4、H-2；PLN-4：H-4；PLN-5：H-1、H-2、H-3；PLN-6：H-4、H-2、H-3 的標示維持）或 assurance 要求。

**Boundary：在 OC-1 boundary 內**（第 8 節）。

**需要 acceptor：** phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。本 record 沒有需要 acceptor 回答的問題。之後的路徑需要的 acceptor 動作是：Planner 的任何真實呼叫與支出，以及屆時一併決定的 Q-ACC-37-1（RB-4、RB-3）；氣象署授權碼與 C3（W-VAL-R3、W-CON-WX）；詞彙表的公路與地標（A-4）；取消 UN-7（A-6、Q-PLN-FUEL-1）；開始 TI-PLN-ERR-1；真實資料的任何讀取（RB-7）；NC-34-1 是否需要後續處理（RB-7）；push 與合併（RB-1）。只供知悉、不需要回覆的事項沿用 `derivation-spec-pln.md` §9.1 A-5 與各 QDA record 的知悉事項（例如輸入保護會擋下更多寫法、Planner 的說明會更常被拒絕而只顯示固定模板）。本 record 不代行其中任何一項。

**Escalation：沒有**（第 2 節第 7 點）。

## 11. 狀態（分開陳述，治理 §3.8）

- **SPEC-PLN phase acceptance**：**接受**（本 record）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-PLN 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。
- **SPEC-CON、SPEC-VAL**：已由各自的 phase acceptance 接受；本 record 不改變它們。Run 4 的三份 Spec 自本 record 起都已 phase-accepted。
- **G-PLN**：SPEC-PLN 涵蓋的確定性部分與 mock-only 的 LLM 介面完成；W-PLN-LIVE、W-PLN-ACQ、W-PLN-KB、W-PLN-RREQ 未完成，所以 **G-PLN 整體不是完成**。
- **AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-10**：本 record 不記為 PASS。**AB-5、AB-9**：BLOCKED。**AB-13**：只有 SPEC-CON、SPEC-VAL、SPEC-PLN 與先前已接受 Specs 的部分完成。
- **E1 Lite、E2**：**NOT RUN**；E1 的凍結狀態不因本 record 改變。
- **Run completion**（`run-20261120-oc1-run4`）：本 record 不宣告；由 Orchestrator 依 terminus 判定。
- **OC-1 completion**：**未完成**。
- **Release authorization**：沒有。push 與合併進 `main` 由 acceptor 進行（RB-1）。
- **Issues #33～#38**：本 record 不變更，也沒有核對 GitHub 上的狀態。

## 12. 受影響的 work items 與 evidence

- run record §5 frontier 第 13 列的 SPEC-PLN 部分、事件 111～113：本 record 是其 phase acceptance；TI-PLN-RUN-1 交 Orchestrator。
- 之後 derive 的 G-APP：承接 R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3、TI-PLN-UX-1、R-33-DOC-1 的介面部分；入口是 `moto_copilot.planner.run`（CL-PLN-10、CL-PLN-23、CL-PLN-24）。
- G-SRC、G-KB、G-RREQ（W-PLN-RREQ）、W-PLN-ACQ、W-PLN-KB、W-PLN-LIVE、G-E2、G-DOC：承接第 6 節的對應 tracked items。
- TI-PLN-ERR-1（若 acceptor 指示）：修改已結案的 `planner/types.py`、`planner/evaluate.py`，需要新的 Lightweight work item 與 audit。
- **Completion report（交 acceptor）**：第 9 節中 required authority 含 acceptor 的各項；第 10 節的 acceptor 動作與知悉事項；NC-34-1。

## 13. 執行紀錄

本 DA 讀了：root `CLAUDE.md`；`.claude/agents/gov-design-authority.md`；Bindings m3 的檔首與第 2.5、2.6、3.2、5、7 節；治理 §1.2、§3.8、§4.4、§4.7、§5.1～§5.3；orch-default v2.2 §6、§7；run record 全文；`derivation-spec-pln.md` 全文；`audit/spec-SPEC-PLN-c1-r1.md` 第 1～8、10 節與第 9 節附錄（#33、#34 全文，#35～#38 逐列的截斷閱讀）；13 份 PLN Ticket audit records 的表頭、subject 與最後一行；六份 worklog 的章節結構與 `issue-38.md` 第 16 節全文；`decision-20261121-issue33-qda.md`～`-issue38-qda.md` 的章節結構與結論行，以及 `-issue34-r1-qda.md` §2.7、§4.2，`-issue35-qda.md` §3.2，`-issue37-qda.md` §3.2、§4，`-issue38-qda.md` §2.2～§3.2、§7；`decision-20261120-issue29-qda.md`、`-issue30-qda.md`、`-issue32-qda.md` 中 R-\*-PLN\* 與 R-32-SIA-1 的列；`decision-20261121-spec-con-phase-acceptance.md` 全文（格式範本）；`decision-20261121-spec-val-phase-acceptance.md` 中 TI-VAL-U4、TI-VAL-RSV-1 的列；`decision-20261117-high-risk-categories.md` 的章節結構與第 5 節；`decision-20261120-e1-freeze-preparation.md` §1.2；OC-1 第 3.1 節的 AB 列與第 3.2 節；`src/moto_copilot/planner/assemble.py` 第 470～510 行；`tests/test_integration_pln.py` 第 1320～1375 行。`decision-20261120-pd5-model.md` 只經 derivation 與 run record 的引用（第 2 節：API 支出未授權），沒有另讀全文。

執行了：`git rev-parse HEAD`、`git status --short`、`git log`（`5edf511..HEAD` 對 `planner/` 與六份 PLN 測試；`284e33b..HEAD` 對 `derivation-spec-pln.md`；各 record 的 commit）、`git rev-list 1dc2c91..HEAD` 與逐 commit 的 `git diff-tree --name-only -r`（非 record-only 路徑計數）、17 個 PLN commit 的 `git diff-tree --name-status -r`、`git diff --name-only`／`--name-status`（第 3.4 節所列）、`git diff --numstat`／`-U0 284e33b..HEAD`（`derivation-spec-pln.md`）、`git diff --quiet 873e37a..HEAD`（上位文件）、`git merge-base --is-ancestor`；上列 records 的 SHA-256；第 3.4 節的 pytest（輸出寫在 session scratchpad，沒有寫入 repo）、contracts CLI、`git ls-files` 路徑字串計數、三次 `python -I` 的匯入探測（只加入 `src`，只檢查 `sys.modules`）、FM-6 與分析計畫的規則 T 雜湊（`git show HEAD:<path>` 的位元組，只計算雜湊，不執行）；限定在 `src/`、`app/`、`src/moto_copilot/planner/`、`tests/test_planner_pln3.py`、`tests/test_integration_pln.py` 與 `docs/governance/records/` 下明確檔案的搜尋。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下的任何腳本，沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改程式、測試、FM-6 的檔案、worklog、Issue、run record、`DESIGN.md`、`docs/spec/`、`docs/requirement/`、`docs/ui/`、`prototype/` 或其他 record；沒有派工任何 subagent。依派工指示只 stage 本 record 並在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-PLN v1 phase acceptance — ACCEPT（引用 SIA closure `audit/spec-SPEC-PLN-c1-r1.md`，subject `ddb92d1`，Codex，`Verdict: PASS`，SHA-256 `439fdf50…f566`）。SPLN-AC1～AC7 PASS（合成、mock-only 範圍）；沒有附加條件；六張 Ticket 的 P1～P8 與 audit records 相符；`planner/` 只有 17 個 PLN commits，每個只動自己 Ticket 的 `planner/` 檔與新測試，`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`pace/` 與 FM-6 未被 PLN 觸及；HEAD `a32a349` 重跑 `10143 passed`、contracts CLI OK、FM-6 與分析計畫 17 個雜湊等於參考值；OBS-ALT-1～5、OBS-ALT38-1～5 處置為已知限制或 G-APP／W-PLN-LIVE／TI-PLN-ERR-1 的 tracked 要求；TI-CON-PLN-R29 結束；NC-34-1 不影響接受（acceptor 知悉）；TI-PLN-RUN-1（Orchestrator，record-only）；W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB BLOCKED（acceptor）；AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-10 不記為 PASS；真實資料、真實 API、介面、E2 NOT VERIFIED／NOT RUN；FM-6 與 E1 無影響；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 run completion、OC-1 completion 或 release authorization。
