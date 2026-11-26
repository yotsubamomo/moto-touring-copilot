# Decision record — SPEC-APP v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261126-spec-app-phase-acceptance`（v1） |
| 日期 | 2026-11-26 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工，fresh context；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第五個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261121-oc1-run5.md`（第 5 節 frontier 第 6 列；第 6 節事件 44～47；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受。`DESIGN.md`、`docs/spec`、`docs/cr`、`docs/ui`、`docs/requirement`、`prototype` 自 `873e37a` 起沒有變更（`git diff --quiet 873e37a..HEAD -- …`，exit 0） |
| Spec | **SPEC-APP v1**：`derivation-spec-app.md`（HEAD 上的 SHA-256 `6c355a9a1cf2b676a32b7b5bdcf3c853526d7de3681257c38b77001e0f64bee7`；`726c32e..HEAD` 只有 60 行新增、0 行刪除，全部在第 13 節）＝第 2 節引用的段落＋第 4 節 DD-APP、BE、DM、PG、PF、FI、SS、RS、ER、TX、HT＋第 6 節 APP-1～APP-4 與 E-1～E-9＋第 7 節的分配＋第 8 節 SAPP-AC1～AC9 與 §8.2＋第 13 節 CL-APP-1～21。CL 的完整依據：`decision-20261121-issue39-qda.md`（`e3128eba…b32d`）、`-issue40-qda.md`（`214ec1ce…7b50`）、`-issue41-qda.md`（`ff3b8676…d5a1`）、`decision-20261126-issue42-qda.md`（`1c727b6c…dc25`）、`decision-20261126-spec-app-sia-qda.md`（`1828fb37…d398`）。上游：`decision-20261121-spec-pln-phase-acceptance.md` §6 的 G-APP 要求 |
| Tickets | #39（APP-1）、#40（APP-2）、#41（APP-3）、#42（APP-4）。Issue 原文的建立雜湊在 run record 第 4 節；本 DA 沒有 Issue 原文檔、沒有呼叫 GitHub，**沒有重算**（SIA 的 Work Contract 欄以派工 pack 的逐字副本核對，4/4 相同；第 9 節 NV-ISSUE-APP） |
| 受審狀態 | branch `oc1-run5-app`，HEAD `b6a2725be7dea07c03fe4e55ff95bd9830d49ba1`（`git rev-parse HEAD` 核對；工作目錄只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`，不屬本 run） |
| 依據的條文 | 治理 §1.2、§2.1、§2.3、§2.4、§2.5、§3.8、§4.4、§4.7、§5.1、§5.3；orch-default v2.2 §6、§7（P1～P10）；Bindings m6 第 2.5、2.6、3.1、3.2、3.3、5、7 節（m7 是未接受的草稿，不適用）；OC-1 §2.1、§3.1、§3.2、§4.1、§9.1；`decision-20261117-high-risk-categories.md` §3～§5 |
| **結論** | **附條件接受（ACCEPT with conditions）SPEC-APP v1 的 phase acceptance**，限第 5 節的分配範圍與第 6～9 節的限制。引用的 SIA closure 是 `audit/spec-SPEC-APP-c1-r1.md`（Claude path，`Verdict: PASS`）。SAPP-AC1～AC9 PASS（合成資料、腳本化 Planner、程式閱讀與離線測試的範圍；SAPP-AC3 依 CL-APP-20 判定；SAPP-AC9 以 APP-4 worklog 的瀏覽器紀錄判定）。**條件 PA-APP-C1、PA-APP-C2**（第 4.3 節）：本 DA 在主 checkout 重跑全套 pytest 得到 `1 failed, 10541 passed`，唯一的失敗是 `tests/test_app_e2e.py` 自己的 LF 檢查，原因是主 checkout 在 `core.autocrlf=true` 下把該檔寫成 CRLF（HEAD 的位元組是 LF，換行正規化後完全相同）；受審內容本身在位元相同的 checkout 中全數通過（SIA K-2）。所以接受成立，但 SPEC-APP 的 pytest gate 只能以位元等於 HEAD 的 checkout 記錄（C1），而且 APP 測試的 LF 檢查要在 release gate 之前改成不受 checkout 換行設定影響（C2，TI-APP-EOL-1）。**本 record 不把 AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-8、AB-10 中任何一項記為 PASS**。本 run 是 mock-only：真實 Planner、真實資料來源、詞彙表與 Profile 檔、GPX 上傳、正式入口的實際規劃、E2 與文件同步都**不在**本接受內。不改變 accepted 語義；在 OC-1 boundary 內；phase acceptance 本身不需要 acceptor；沒有 escalation。不觸及 FM-6。不是 run completion、OC-1 completion、release authorization，也不是 E1 Lite 或 E2 的結果 |

## 1. 問題

依治理 §3.8、§4.7 與 orch-default §7 P10：SPEC-APP 的四張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS`、SIA 的 routing signal RS-SIA-01 也已由 DA 裁決（`decision-20261126-spec-app-sia-qda.md`）之後，SPEC-APP 能否作 phase acceptance。要判斷的是：跨 Ticket 與跨 Spec 的 invariants、整合行為、累積 evidence 與未結 follow-ups 是否足以接受；接受的範圍與限制；本 run 全部 review 走 Claude path 是否影響接受；哪些項目仍是 BLOCKED、NOT VERIFIED 或 NOT RUN。

## 2. 裁決

**附條件接受。** 理由（依派工的八項）：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-APP-c1-r1.md` 是 SPEC-APP cycle 1 的 R1 Spec Integration Audit，最後一行 `Verdict: PASS`；blocking finding 0，F-1 是 Low、non-blocking；R1 PASS 即 Reviewer closure，不需要 R2（治理 §4.4）。它是獨立的 audit instance，不是任何 Ticket audit 的 R3；SPEC-APP 有四張 Ticket，單 Ticket fast path 不適用。執行者是 `gov-primary-reviewer`（Opus 5.5／`high`），依 R-PR 進入 Claude path（第 4.4 節）；fresh context、自寫 record、binding 由派工者在事件 46 補記（161 則，集合只有 (`claude-opus-5-5`, `high`)）。本 DA 重算的 SHA-256 等於事件 46 所記（第 3.1 節）。唯一的 routing signal RS-SIA-01 已由 `decision-20261126-spec-app-sia-qda.md` 裁決（CL-APP-20、CL-APP-21），本 record 依 R-SIA-1 引用它（第 4.2 節）。本 record 不豁免、不取代 SIA，也不以任何 Ticket audit record 代替它。
2. **四張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1）。本 DA 逐項與 audit records、decision records、worklog 與 git 歷史交叉核對（第 3.2 節）；P9 在 phase 層由 SIA 的整合探測與本 DA 的核對滿足（第 3.3、3.4 節）。
3. **跨 Ticket 與跨 Spec 的 invariants 成立**（第 3.3 節）。`090f29f..HEAD` 中修改 `app/`、`tests/` 的只有六個實作 commits。它們只觸及 `app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 與 APP 的測試，沒有觸及 `app/ui0_*`。既有測試的修改恰好是 CL-APP-6、CL-APP-14 授權的三行。`src/`、`experiments/`、FM-6 的 16 個檔與分析計畫、G3 Frozen Baseline 與上位文件都沒有變更；FM-6 的 17 個規則 T 雜湊等於參考值。
4. **SAPP-AC1～AC9 都有 evidence 且判為 PASS**，合起來涵蓋 `derivation-spec-app.md` §7 分配給本 Spec 的 AB 部分（第 5 節）。沒有任何 AB 以合成或 mock 的 evidence 記為 PASS。SAPP-AC3 依 CL-APP-20 判定（第 4.2 節）；SAPP-AC9 只證明「有具體的瀏覽器檢查紀錄」，瀏覽器中的行為沒有被 Reviewer 或本 DA 重新觀察（第 9 節）。本 DA 在 HEAD 重跑的 gate 有一項換行的環境差異，處理見第 4.3 節的兩個條件。
5. **沒有影響完成的未決 design ambiguity。** 四張 Ticket 的 routing signals 與 BLOCKED 都有 decision record：#39 RS-39-01～04；#40 C-0、RS-40-01；#41 C-0／Q-2／Q-3、RS-41-01；#42 RS-42-01、RS-42-02。SIA 的 RS-SIA-01 也已裁決。本 DA 的獨立核對另確認：RS-SIA-01 的情形在正式入口 v1 不可能出現（第 3.3 節 I-8）。
6. **未結 follow-ups 都有 owner 與 required authority**（第 6 節），包括派工點名的 TI-APP-ING-1、TI-APP-CONF-1、TI-APP-DOC-1、TI-APP-FUELNAME-1、TI-APP-SENTINEL-1（依 CL-APP-21 擴大）、TI-APP-TEST-1、TI-APP-PAGEDOC-1、TI-APP-ERR-2、R-39-CONF-1、R-42-CONF-1、R-42-DOC-1、Q-ACC-APP-1、Q-ACC-APP-2，以及第 5 節（derivation）的 BLOCKED 項目；本 record 新增 TI-APP-EOL-1。
7. **Reviewer path。** 本 run 的五次 independent review（#39～#42 的 R1 與 SIA）都走 Claude path，reviewer 是 `claude-opus-5-5`／`high`。四張 Ticket 的 Executor 也都是 `claude-opus-5-5`／`high`。所以本 run **沒有 model diversity**；本 record 不主張任何 diversity。依 Bindings 第 5 節，本專案沒有宣告 diversity 關係，diversity 不影響 independence 的判定，也沒有需要恢復 diversity 才能 audit 的類別。**這不影響接受**：五次 review 的四項 independence properties 都有紀錄（第 4.4 節）。
8. **不需要 escalation。** 本題的後果可由現有 evidence 裁決（E-DA/D1 不成立，第 10 節）。「SPEC-APP 能否 phase-accept」這一題本 DA 先前沒有作過決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。phase acceptance 本身不需要 acceptor；條件與 tracked items 中需要 acceptor 的部分見第 6、10 節。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-APP-c1-r1.md` — Spec Integration Audit of SPEC-APP，cycle 1，R1；`primary_reviewer`（Claude path，`gov-primary-reviewer`）以 Write 自寫；最後一行 `Verdict: PASS`；156 行 |
| Closure record 的 SHA-256 | `c7f75d35c7b55c9134fb8607b5add32ae05b7b625517ae4570cfb0d373ec5b28`（本 DA 以 `git show HEAD:<path> \| sha256sum` 與工作目錄的檔案核對，兩者相同，並等於事件 46、47 所記；只有建立它的 commit `2682733`，之後沒有修改） |
| **Subject** | BASE `726c32e`（SPEC-APP derivation commit），HEAD **`f3a6f15e0d955982f846974df406fc4f11253c8b`**（dedicated worktree `clsiaapp`，`core.autocrlf=false`） |
| 範圍 | 治理 §4.7 的五個範圍逐項判定（record §3.1～§3.5；第五範圍只核對本 Spec 的分配，因為 SPEC-APP 不是 OC-1 最後一份未結 Spec）；SAPP-AC1～AC9（§3.2）；§8.2 的核對含 CL-APP-18（R-42-SIA-1）；H-1～H-4 的最低核對（§3.1）；K-1～K-26 的檢查，含 53 個 AppTest probe、在任何 import 之前安裝的 audit hook 子行程與 HT-1 的實際啟動 |
| Flow | R1 PASS → closure。沒有 R2、Alternate 或 FA |
| Routing signal | RS-SIA-01 → `decision-20261126-spec-app-sia-qda.md`（CL-APP-20、CL-APP-21；第 4.2 節） |
| Subject 與目前 HEAD 的關係 | `git diff --name-status f3a6f15..HEAD` 只有六個檔：`audit/spec-SPEC-APP-c1-r1.md`（新增）、`decision-20261126-spec-app-sia-qda.md`（新增）、`derivation-spec-app.md`（§13 追加 CL-APP-20、21）、run record，以及 `project-bindings.md`、`binding-verification.md`（`a008311`：Bindings m7 草稿與 agy 1.5.17 的重新 probe）。前四個屬 Bindings 第 7 節的 record-only paths。後兩個不是 record-only path，但不涉及 `app/`、`tests/`、`src/` 或任何受審的實作與測試。m7 也沒有被接受，不改變本 run 適用的規則。本 DA 依 orch-default §7 P7 判定：這些 delta 不影響 SIA 的結論，不需要後續 audit |

### 3.2 Ticket closure（SAPP-AC1）

| Ticket | 最後有效 Ticket audit record | 受審 subject | 實作 commits | P8 |
| --- | --- | --- | --- | --- |
| #39 APP-1 | `audit/issue-39-c1-r1.md`（`Verdict: PASS`；Codex usage limit 後的 R-PR substitution，Claude path，事件 6～8；SHA-256 `464d4994…4056`，commit `93b5bdb`） | `6576b8e` | `7cb3701` | `8f3ec22` |
| #40 APP-2 | `audit/issue-40-c1-r1.md`（`Verdict: PASS`；Claude path，事件 17～18；`52153c84…1cd2`，`7678d91`） | `6a82c0b` | `f38aaae`、`d3a2ad1` | `bcdf57c` |
| #41 APP-3 | `audit/issue-41-c1-r1.md`（`Verdict: PASS`；Claude path，事件 26～27；`11e985b9…84fb`，`3a45ab9`） | `3a0ce12` | `14858e8`、`10d12da` | `0c2d87d` |
| #42 APP-4 | `audit/issue-42-c1-r1.md`（`Verdict: PASS`；Codex 當次 usage limit 後的 R-PR substitution，Claude path，事件 36～39；`7e1eb594…3331`，`076cc01`） | `c0717c9` | `20f2e97` | `76865a2` |

上表四份 audit record 與 SIA 的 SHA-256 都由本 DA 重算，等於 run record 各事件所記；每一份在 git 中只有建立它的那一個 commit，之後沒有修改；最後一行都是 `Verdict: PASS`。四份 worklog 的 SHA-256（`fec1c28c…7b1e`、`e95afbf4…b382`、`38880847…a8ed`、`9cc17d69…d34f`）等於事件 10、20、29、42 所記，最後的 commit 就是上表 P8 欄的 record-only commit。

逐項交叉核對（run record §8.1 對 audit／decision records 與 git）：

- **P1。** #39 依賴無，事件 4 派工、11 結案。#40 依賴 APP-1，事件 12 派工、21 結案。#41 依賴 APP-1、APP-2，事件 22 派工、30 結案。#42 依賴 APP-1～APP-3，事件 34 派工、43 結案。每一張都在依賴結案之後才派工；事件 31～33 的暫停與恢復依 acceptor 的指示（事件 13、32），沒有在暫停期間派工。
- **P2。** 引用鏈 OC-1 → `derivation-spec-app.md` §6.0／§6.x（含 §13 的對應 CL）→ Issue。Issue 內文的雜湊記在 run record 第 4 節，SIA 以派工 pack 的逐字副本核對，4/4 相同。Issue 建立後才寫定的要求（R-39-APP\*、R-40-APP\*、R-41-APP\*、Run 4 交給 G-APP 的 R-37-APP-1、R-38-APP-1、R-PLN-APP-2、R-PLN-APP-3、TI-PLN-UX-1）依 TI-CON-PLN-R29 的做法放在各 Ticket 的派工 pack，記在事件 12、22、34。
- **P3。** 四份 worklog 有 E-1～E-9 與突變紀錄。各 Ticket 的 pytest：#39 `10261 passed`、#40 `10373 passed`、#41 `10480 passed`、#42 `10542 passed`。#42 第一次全套有 4 個換行檢查失敗，原因是突變還原時以 `git checkout --` 在 `core.autocrlf=true` 下寫成 CRLF；Executor 寫回 commit 的位元組後重跑（worklog 第 10 節；同一機制見第 4.3 節）。突變腳本只在 Executor 的 scratchpad，Reviewer 與本 DA 沒有重做（第 9 節 NV-MUT-APP），結論不依賴它們。
- **P4、P5。** 四張都是 cycle 1 的 R1 PASS，沒有 R2、Alternate 或 FA，沒有任何 blocking finding。#40、#41 的 Executor BLOCKED（契約內部衝突）都先由 DA 裁決，再作 correction，之後才派 R1（事件 14～16、23～25）。Non-blocking 的處置與 owner：#39 OBS-1（CL-APP-5）、OBS-2（R-39-CONF-1）；#40 F-1（CL-APP-12、Q-ACC-APP-2）、OBS-1～3（CL-APP-11、CL-APP-13）；#41 F-1（TI-APP-TEST-1）、OBS-1～3（TI-APP-PAGEDOC-1）；#42 F-1（worklog §16.1 的更正）、OBS-1～4（在契約內或 Q-ACC-APP-2）。
- **P6。** 第 2 節第 5 點所列的 routing signals 與 BLOCKED 都有 decision record（表頭 Spec 欄）。
- **P7。** 各 Ticket 最終 subject 之後，自己產物的變更如下：
  - APP-1 的產物自 `6576b8e` 之後沒有 delta。
  - APP-3 的產物自 `3a0ce12` 之後沒有 delta。
  - APP-4 之後，`app`、`tests`、`src`、`experiments` 自 `c0717c9` 起都沒有 delta。
  - APP-2 的產物在 `6a82c0b` 之後只被 APP-3 以授權的方式修改：`page.py` 只把結果區的 placeholder 換成 `from .results import render_plan_result`（§6.3 的「只改那一處」）；`texts.py` 只新增常數（CL-APP-7；相對 `6a82c0b` 141 行新增、0 行刪除）；`tests/app_support.py` 只增補（27 行新增、0 行刪除，§6.0）；`tests/test_app_page.py` 只改第 1045、1160 兩行（CL-APP-14）。這些修改由 #41 R1 與 SIA 審查（#41 R1 的 `tests/test_app_page.py` diff 核對；SIA K-7）。
  - `10d12da` 在 `texts.py` 刪除的兩行是 APP-3 自己在 `14858e8` 新增的 `TX_BREAK_*`，依 CL-APP-16 改寫，不是 APP-2 的文字。
- **P8。** 四份 worklog 的結案節都在 P8 commit 中追加，之後沒有再變更。
- **祖先關係。** 四個最終 subject、SIA 的 BASE 與 subject、run 的 BASE `090f29f` 都是 HEAD 的祖先（`git merge-base --is-ancestor`）。

**SAPP-AC1：PASS。**

### 3.3 跨 Ticket 與跨 Spec 的 invariants、整合行為

| # | Invariant | Evidence | 判定與限制 |
| --- | --- | --- | --- |
| I-1 | APP 的 commits 只觸及 `app/`（不含 `app/ui0_*`）與自己的測試 | `090f29f..HEAD` 每個 commit 中 `docs/governance/` 以外的路徑：六個實作 commits（`7cb3701`、`f38aaae`、`d3a2ad1`、`14858e8`、`10d12da`、`20f2e97`）只有 `app/main.py`、`app/demo.py`、`app/mtc_app/*`、`app/mtc_demo/*`、`tests/app_support.py`、`tests/test_app_{backend,page,results,e2e}.py`，以及 `d3a2ad1` 的 `tests/test_ui0_skeleton.py` 一行。逐 commit 的 `git show --numstat` 都在該 Ticket 的範圍內（第 3.2 節 P7） | 成立 |
| I-2 | 既有測試的修改只有授權的三行（CL-APP-6、CL-APP-14） | `git diff --name-status --diff-filter=MDR 090f29f..HEAD -- tests` 只有 `tests/test_ui0_skeleton.py`，`-U0` 只有第 20 行 `glob("*.py")` → `glob("ui0_*.py")`。`git diff -U0 6a82c0b..HEAD -- tests/test_app_page.py` 只有第 1045、1160 行，與 CL-APP-14 相同。新增的測試檔只有五個（`app_support.py` 與四個 `test_app_*.py`） | 成立 |
| I-3 | 受保護的路徑沒有變更（§6.0「不得修改」） | `git diff --name-only 090f29f..HEAD` 對 `src`、`experiments`、`app/ui0_{guard,mock_app,scenarios,texts}.py`、`DESIGN.md`、`README.md`、`prototype`、`docs/ui`、`docs/spec`、`docs/requirement`、`docs/cr`、`pyproject.toml`、`.streamlit`、`.gitignore`、`tests/conftest.py`、`tests/routing_synthetic.py`、`CLAUDE.md`、`.claude`：**0 個路徑** | 成立 |
| I-4 | FM-6 與 E1 的凍結不受影響 | 第 3.4 節與第 7 節 | 成立 |
| I-5 | G3 Frozen Baseline 與上位文件不變 | `git diff --quiet 873e37a..HEAD -- DESIGN.md docs/spec docs/cr docs/ui docs/requirement prototype`：exit 0；I-3 | 成立 |
| I-6 | 本 run 中不屬 APP 的非 record commits 沒有觸及產品與測試 | `ace7ae2`（`docs/handoff/HANDOFF-2026-11-21.md`，CP-1；SIA OBS-1）；`e3ef178`（`AGENTS.md`，Bindings m4 草稿，acceptor 以 `e0cd664` 接受）；merge `f1451c4` 對第一個 parent 的 diff 只有 `AGENTS.md` 與 `project-bindings.md`；`a008311` 只有 Bindings 與 `binding-verification.md` | 成立 |
| I-7 | 隔離、匯入限制與用語（E-7、E-8、E-9；SAPP-AC4、AC5、AC7） | 本 DA 以 `python -I`（只加入 `src`、`app`）的探測：`import mtc_app.page` 之後 `sys.modules` 沒有 `anthropic`、`moto_copilot.planner.llm*`、`mtc_demo*`、`ui0_*`、`experiments*`；再 `import mtc_demo.backend` 之後沒有 `anthropic`、`ui0_*`、`experiments*`。搜尋 `app/`（排除 `ui0_*`）中 `SpendAuthorization`、`AnthropicTransport`、`ValhallaClient`、`import anthropic`、`os.environ`、`getenv`、`st.secrets`、`import logging`、`unsafe_allow_html`、`st.exception`：0 筆；E-7 的禁用說法：0 筆。SIA K-10～K-13、K-24 的 AST 與執行期計數結果相同 | 成立（受審 source 與合成情境） |
| I-8 | SAPP-AC3 的顯示鏈（含 RS-SIA-01 的範圍） | 本 DA 閱讀 `app/mtc_app/page.py` 第 165～242 行與 `app/main.py`。`render_outcome` 把 `render_plan_result` 包在 ER-1 的 `try`，失敗時清空路線區、`S.clear_result()`、TX-APP-INTERNAL，兩個分頁回到 TX-APP-IDLE。其後的 `stale_reason`、`show_errors`、`form_messages`、U-9 與 `data_mode_label` 在 ER-1 之外，只由入口的 PG-5 接住（SIA K-18）。它們只讀已通過 `validate_plan_response` 的欄位與元件的型別化值。`data_mode_label` 遇到未知的 `data_mode` 會拋出，但 schema 限定它是 enum。**正式入口 v1 不可能出現 RS-SIA-01 的畫面**：`ProductBackend.readiness()` 非空，所以 session state 中只有 `NotReady`，沒有任何 `PlanOutcome`，也就沒有計畫狀態可以留在畫面上。示範入口全頁都標示「模擬」 | 成立（依 CL-APP-20；第 4.2 節） |
| I-9 | 跨 Spec：已 phase-accepted 的後端只被呼叫、沒有被修改 | I-3：`src/` 沒有 delta。SPEC-PLN、SPEC-CON、SPEC-VAL、SPEC-RTE、SPEC-R1、SPEC-B1、SPEC-E1 的測試都在第 3.4 節的通過集合之內。SIA K-14、K-15 的每個 PlanResult 與 ClarificationRequest 都通過 `validate_plan_response`。這符合 SPEC-PLN phase acceptance §6「PLN 產物的變更控管」 | 成立 |
| I-10 | 私有資料與憑證沒有被追蹤（H-1、H-2） | `git ls-files -- 'data/*' '.env' \| wc -l`：0。`git ls-files` 中 `data/` 開頭、`.gpx`、`.fit`、`.env`（含子目錄）的路徑計數：0。SIA K-22 證明行程描述與例外的標記不在任何 log、stdout、stderr 或檔案 | 成立（只限追蹤狀態與合成情境；舊測試哨兵是否接近私人位置見 Q-ACC-APP-2） |

**整合行為。** 下列由 SIA §3.3 與 K-14～K-23 證明：
- 兩個入口共用同一份頁面程式。
- 示範入口經真實的後端程式（`run.start_plan`／`continue_plan`、`LlmPlanner`、`DemoTransport.send`、`validator`、`routes`、`routing` 的 Snapshot Mode、`pace`）走完 DM-4 的 17 項。
- 正式入口在 readiness 就停止，`start_plan` 與 transport 都是 0 次。
- ER-1 範圍內的例外 fail closed。
- 同一 session 的過期、追問取消與結果取代都符合 SS-\*。
- HT-1 的兩個指令在本機啟動並回應 health，只聽 `127.0.0.1`。

這些是介面與已接受後端之間的整合證據。它**不是**真實 Planner 的表現、真實資料來源、正式 resolver、詞彙表內容或 Profile 檔的證據，也不描述真實資料上的表現（第 8、9 節）。

### 3.4 本 DA 在 HEAD `b6a2725` 親自執行的 gates 與檢查

| 指令／檢查 | 結果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rxX -p no:cacheprovider`（主 checkout） | **`1 failed, 10541 passed in 295.64s`**，exit 1；沒有 xfailed／xpassed／skipped 的摘要行（Python 3.11.2）。失敗的是 `tests/test_app_e2e.py::test_e8_this_module_builds_no_paid_client_and_uses_the_session_constants` 第 1150 行：斷言磁碟上的 `tests/test_app_e2e.py` 不含 CRLF。原因與處置見第 4.3 節 |
| 失敗原因的核對 | `git config --get core.autocrlf`：`true`。`git ls-files --eol tests/test_app_e2e.py`：`i/lf w/crlf`。工作目錄的檔有 1185 個 CRLF，`git show HEAD:` 的 blob 有 0 個；把工作目錄的 CRLF 換成 LF 之後與 HEAD 的 blob 位元相同；`git diff --stat HEAD` 為空。`tests/app_support.py` 的 HEAD blob 也沒有 CRLF。`app/`、`tests/test_app_*.py` 中工作目錄是 CRLF 的只有 `tests/test_app_e2e.py`（`app/ui0_mock_app.py`、`app/ui0_scenarios.py` 與一些較早的 `src/`、`tests/` 檔也是 CRLF，但沒有 LF 斷言涉及它們） |
| 位元相同的 checkout 中的全套結果 | 本 DA 沒有取得：在 scratchpad 以 `git -c core.autocrlf=false worktree add --detach` 建立暫存 worktree 失敗（`Filename too long`，PKG 下的長路徑）。該 worktree 沒有被登記，本 DA 刪除了部分建立的目錄，依「`git worktree add` 失敗就停止」不再嘗試其他做法。可依賴的證據是 SIA K-2：在 `core.autocrlf=false` 的 worktree、subject `f3a6f15` 上 `10542 passed`；`f3a6f15..HEAD` 在 `app/`、`tests/`、`src/` 都沒有 delta（第 3.1 節）。#42 R1 的 K-6 在 `c0717c9` 上也是 `10542 passed` |
| `PYTHONPATH=src .venv/Scripts/python.exe -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | exit 0；`data contracts v0.3`；`derived_segments`、`route_catalog`、`pace_table`、`eta_output` 四項都 OK |
| `git ls-files -- 'data/*' '.env' \| wc -l`；`git ls-files` 路徑字串的私有資料樣式計數（只印數量） | 0；0 |
| `git rev-list 090f29f..HEAD` 與逐 commit 的 `git diff-tree --name-only -r`（`docs/governance/` 以外）；六個實作 commit 的 `git show --numstat` | 第 3.3 節 I-1、I-6 |
| `git diff --name-only`／`--name-status`／`-U0`／`--numstat`（第 3.2、3.3 節所列）；`git diff --quiet 873e37a..HEAD` 對上位文件；`git merge-base --is-ancestor` | 第 3.2 節 P7、祖先關係；第 3.3 節 I-2、I-3、I-5 |
| FM-6 的 16 個檔與 `experiments/e1_lite/ANALYSIS_PLAN.md` 的規則 T SHA-256（`git show HEAD:<path>`，CR LF 換成 LF） | 17 個值都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值；`ingest/`、`pace/`、`experiments/e1_lite/` 的追蹤 `.py` 仍是 12 個（加 `contracts/` 四個＝16）；`git diff --name-only 090f29f..HEAD` 對 `contracts`、`ingest`、`pace`、`experiments` 為 0 |
| `python -I` 的匯入探測；限定 `app/`、`tests/` 的搜尋 | 第 3.3 節 I-7；第 4.3 節 |
| SIA、四份 Ticket audit records、四份 worklog、`derivation-spec-app.md`、五份 DA records 與 OC-1 的 SHA-256 與 git 歷史 | 表頭、第 3.1、3.2 節；都與 run record 相符 |

## 4. Findings、routing signals 與其他事項的處置

### 4.1 Ticket 層

- 四張 Ticket 都沒有 blocking finding；non-blocking 的處置見第 3.2 節 P4、P5。SIA 沒有以新的 integration-level evidence 重開它們（治理 §4.7）。
- 各 Ticket 的 concerns（#39 C-1～C-8、#40 C-0～C-7、#41 C-0～C-5 與 Q-2、Q-3、#42 C-1～C-4）都已由 Reviewer 判為在契約內，或已由 DA 裁決並實作；最後的 owner 見各 worklog 的結案節（`issue-39.md` §14、`issue-40.md` §16、`issue-41.md` §16、`issue-42.md` §16），屬之後 work items 的事項列在第 6 節。
- 依治理 §1.2，下列 follow-ups 在 acceptor 接受並授權前只是 tracked items；已寫進既有 derivation 的，依該 derivation 的 boundary determination 執行。**本 phase acceptance 不授權任何程式或測試的修改。**

### 4.2 SIA 的 RS-SIA-01、F-1 與 OBS-1～4（R-SIA-1）

本 record 依 R-SIA-1 引用 **`decision-20261126-spec-app-sia-qda.md`**（SHA-256 `1828fb37eee8b1f34b30d4a1fae6e40b79629361569fb77dfda775494c32d398`，commit `d47e3cf`）與它寫定的 CL-APP-20、CL-APP-21。

**SAPP-AC3 依 CL-APP-20 判定：PASS。**
- SAPP-AC3 的「例外」是 ER-1 範圍內的例外：`backend.new_context`、`run.start_plan`、`run.continue_plan` 與結果區的呈現。它們由 ER-1 fail closed；SIA K-17 以注入例外證明，`outcome`、`pending`、`pending_ctx` 都被清除，已畫出一半的結果也被清掉。
- 結果區之後的輔助程式拋出的例外只在 PG-5 的範圍內，是 §8.2 的已知限制。
- 本 DA 獨立核對（第 3.3 節 I-8）後認為這個讀法成立，理由有三：(a) ER-1 原本就列舉了它的範圍，SAPP-AC3 防止的是「沒有有效結果卻顯示計畫狀態」；RS-SIA-01 中顯示的是已通過驗證、完整畫出的結果，旁邊同時有 TX-APP-INTERNAL。(b) 正式入口 v1 不可能到達這個情形，示範入口則全頁標示「模擬」。(c) v1 中只有注入例外能觸發，SIA 與本 DA 都沒有找到合法輸入能到達的路徑。
- 這個讀法**不是**「已證明任何例外都不會留下結果」。之後的 work item 一旦在那一段加入處理使用者輸入、檔案或外部資料的程式，這個限制就可能由合法輸入觸發，所以 TI-APP-ERR-2 是那些 work item 的前置條件（第 6 節）。

**§8.2 的已知、不涵蓋項目（依 CL-APP-21 第 1 點列出；本 record 不把任何一項記為已涵蓋）：**
1. §8.2 本文所列：
   - derivation 第 5 節的全部 work items；AB-1 的實際執行；
   - 真實資料、真實 Planner、真實路線服務在介面上的表現；
   - 歷史 GPX 的上傳、合併、去重複、Profile 更新與其後的過期（G-ING）；
   - 正式入口的任何設定與檔案讀取，含目標路線 GPX 依路徑讀取（W-APP-CONF）；
   - 一般模式（`live`）的實際路線取得，以及 RS-5 (b) 的整合路徑（只有單元測試）；
   - 逐段天氣與 DELTA §10、CR-C5、CR-C6（W-CON-WX）；知識庫的出處（W-PLN-KB）；
   - 選填的折返位置欄位與目標 GPX 的介面上傳（Should）；
   - `DESIGN.md`、`README.md` 的 How to Run 與文字同步（G-DOC）；
   - TI-PLN-UX-1 的文字（Q-ACC-APP-1）；
   - 作業系統原生檔案對話框、其他瀏覽器與實際手機。
2. **CL-APP-18 第 1 點**：示範入口中前端以範圍拒絕的出發油量仍顯示在欄位中，規劃沿用上一次套用的值，載入情境後亦然，SS-5 不提示；兩位小數顯示為一位。這只是示範入口的已知限制；正式入口能規劃之前由 W-APP-CONF 消除（R-42-CONF-1）。
3. **CL-APP-20 第 2 點**：PG-5 範圍的例外。畫面可能同時有 TX-APP-INTERNAL 與有效的結果，並可能缺少過期提示或資料模式標籤。
4. `tests/test_app_results.py:552` 不是任何 AC 的證據（TI-APP-TEST-1）；SIA（OBS-4）與本 record 都沒有引用它。

**F-1 與 TI-APP-SENTINEL-1。** 依 CL-APP-21 第 2 點，TI-APP-SENTINEL-1 的範圍是 push 時分支中含 Q-ACC-APP-2 所指字串的**每一個追蹤中的檔案**：測試檔、records、worklogs、`docs/handoff/` 與其他文件，不以目錄限定。本 record 不寫出那個字串。

**OBS-1～4。** 依該 record 第 2.4 節：OBS-1 在契約內（R-SIA-3 (ii)）；OBS-3 已由事件 46 補記；OBS-4 符合 TI-APP-TEST-1。本 DA 沒有不同意見。

### 4.3 新事項：主 checkout 的換行使 pytest gate 失敗一項（條件 PA-APP-C1、PA-APP-C2；TI-APP-EOL-1）

**事實（第 3.4 節）。**
- 四個 APP 測試檔各有一個以磁碟上的位元組斷言「沒有 CRLF」的檢查：`tests/test_app_backend.py:1172`、`tests/test_app_page.py:1449`、`tests/test_app_results.py:1401`、`tests/test_app_e2e.py:1150`。
- 這台機器的 Git 是 `core.autocrlf=true`（`issue-42.md` 第 10 節：系統層級設定）。在這個設定下，凡是由 git 寫出的工作目錄檔（checkout、`git checkout --`、clone）都會變成 CRLF，git 的內容比較仍是「沒有變更」。
- 目前主 checkout 中 `tests/test_app_e2e.py` 就是這樣，所以本 DA 的全套結果是 `1 failed, 10541 passed`。
- 是哪一個操作把它寫成 CRLF，本 DA 沒有核對（mtime 是 2026-11-26 11:16，晚於 `c0717c9`；NOT VERIFIED）。
- 同一機制在 #42 的第一次全套造成 4 項失敗（事件 35）。

**判斷。**
- 受審的內容（HEAD 的 blob）符合這些檢查的本意：新檔用 LF。在位元等於 HEAD 的 checkout 中，全套通過（SIA K-2：`10542 passed`；`f3a6f15..HEAD` 沒有程式或測試的 delta）。這次失敗的成因只有換行，正規化後位元相同；它不是 SPEC-APP 產物的缺陷，也不使任何 SAPP-AC 失敗。所以**它不阻擋 phase acceptance**。
- 但這些檢查會隨 checkout 的換行設定而失敗。在 acceptor 的主 checkout，或在 `core.autocrlf=true` 的 Windows 上重新 clone，release gate 的「`.venv/Scripts/python.exe -m pytest -q` 全數通過」（Bindings 第 5 節；OC-1 AB-13）會失敗；fresh clone 的結果是推論，NOT RUN。
- 本 DA 也不能把主 checkout 的結果記為 pass。所以附下列兩個條件。

| ID | 條件 | Owner | Required authority |
| --- | --- | --- | --- |
| **PA-APP-C1** | 在 TI-APP-EOL-1 解決之前，任何記錄 SPEC-APP 的全套 pytest gate 為通過的紀錄（run record、completion report、release gate），都必須在位元等於 HEAD 的 checkout 上執行，並寫明做法：`core.autocrlf=false` 的 dedicated worktree，或先以 `git cat-file blob HEAD:<path>` 寫回涉及的檔。本 record 在主 checkout 得到的 `1 failed, 10541 passed` 不得記為通過；本 record 對 gate 的判斷只依 SIA K-2 與第 3.4 節的位元核對 | Orchestrator（記錄）；acceptor（release gate，RB-1） | Orchestrator；acceptor |
| **PA-APP-C2** | **TI-APP-EOL-1** 要在 OC-1 的 release gate（合併進 `main`）之前解決：讓四個 APP 測試的 LF 檢查不受 checkout 換行設定的影響，並在 `core.autocrlf=true` 的 checkout 證明全套通過。做法屬該 work item 的設計，本 DA 不在此決定。可選的做法例如：改為核對 git 中的 blob；以 `.gitattributes` 對這些路徑指定 `eol=lf`；或比照 `tests/test_planner_pln2.py:1671` 先正規化。它修改已結案 Ticket 的測試，所以是新的 work item（Bindings 第 4 節「已結案工作之後的單點修正」）。承接方式有兩種：由之後獲准修改 APP 測試的 work item（例如 W-APP-CONF、G-ING）在其 derivation 中一併承接，或以 acceptor 的直接指示另開 Lightweight work item | DA（derive 時決定範圍與做法）；Orchestrator 傳遞 | DA；另開 Lightweight work item 時需 **acceptor** 的直接指示 |

這兩個條件不重開任何 Ticket，也不改變任何 SAPP-AC 的判定。

### 4.4 Reviewer path 與 independence

| Review | 嘗試的順序與當次證據 | 實際 reviewer | Independence 的紀錄 |
| --- | --- | --- | --- |
| #39 R1 | Codex 當次 usage limit（事件 7，錯誤原文含解除時間 2026-11-26 17:38）→ R-PR | Opus 5.5／`high`，86 則（事件 8） | fresh、dedicated worktree、自寫 record、binding 符合 |
| #40 R1、#41 R1 | 沒有先試 Codex，直接以事件 7 的錯誤原文走 Claude path（事件 17、26） | Opus 5.5／`high`，112 則、103 則（事件 18、27） | 同上 |
| #42 R1 | Codex 當次 usage limit（事件 36～37，live）→ R-PR | Opus 5.5／`high`，119 則（事件 39） | 同上 |
| SIA | Codex 當次 usage limit（事件 44，live）→ agy：長 pack 依 m6 第 3.3 節改走 `--input-format stream-json`，6 種訊息格式都沒有回應；m6 規定第一次失敗即依 R-PR 處理 → Claude path | Opus 5.5／`high`，161 則（事件 46） | 同上 |

- **Model diversity：** Executor 與 Primary 都是 `claude-opus-5-5`，五份 audit record 的 (b) 欄都記「無 model diversity」，本 record 也如此記載，不主張 diversity。依 Bindings 第 5 節，這不影響 independence 的判定，也不影響接受。
- **#40、#41 的程序差異：** 這兩次 R1 憑先前的錯誤原文走 Claude path，沒有以當次 live 證據判定 Codex，與 Bindings 第 3.3 節 (2) 不一致（事件 36 已自行更正）。本 DA 判定這**不使**這兩次 R1 失去 formal audit 的效力，理由有三：(a) 實際 reviewer 是 R-PR 列中宣告的 mapping，binding 已由派工者核對；(b) 四項 independence properties 都有紀錄；(c) 之後兩次 live 證據（事件 37、44，都是 2026-11-26 的當次錯誤原文，解除時間同為 5:38 PM）與事件 7 所述的不可用期間一致，所以當時若以 live 嘗試，結果應是同樣的 substitution。這是推論；2026-11-21 當時的 live 狀態 NOT VERIFIED。程序本身由 Orchestrator 自事件 36 起改正，不需要其他處置。
- **SIA 的 agy 嘗試：** 事件 45 的調查顯示 stream-json 的正確格式另有寫法，而且本機 agy 已自動更新為 1.5.17。依 m6，版本改變後在重做 probe 之前 agy 未完成 qualification。所以不論更新發生在事件 44 之前或之後（NOT VERIFIED），事件 44 走 Claude path 都符合 m6。

## 5. 分配到的 AB 部分與累積 evidence（`derivation-spec-app.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；AB-1、AB-5、AB-9、AB-12 另須實際執行的證據。SPEC-APP 單獨不能使任何 AB 整體 PASS。

**Spec 層級 AC（derivation §8.1）：**

| Spec AC | 狀態 | Evidence 與限制 |
| --- | --- | --- |
| SAPP-AC1 | **PASS** | 第 3.2 節；SIA §3.2 |
| SAPP-AC2 | **PASS（合成範圍）** | `tests/test_app_e2e.py` 的 AC(1)～(3) 在最終 subject 通過（SIA K-2、K-25）；SIA K-14、K-15 證明 17 項都由 `app/demo.py` 經真實的後端程式得到，Outcome 是後端回傳的同一個物件。本 DA 的全套重跑中這些測試都通過（失敗的只有第 4.3 節的換行檢查） |
| SAPP-AC3 | **PASS（依 CL-APP-20）** | SIA K-14、K-17、K-19、K-20；第 3.3 節 I-8；第 4.2 節。PG-5 範圍的例外是 §8.2 的已知限制，TI-APP-ERR-2 是之後 work items 的前置條件。結論只限測過的情境與程式閱讀，不是全稱的證明 |
| SAPP-AC4 | **PASS** | 第 3.3 節 I-7；SIA K-11～K-13、K-22（`anthropic.Anthropic`、`AnthropicTransport`、`SpendAuthorization`、`ValhallaClient` 的建立都是 0）；測試的網路 guard（E-4） |
| SAPP-AC5 | **PASS（以位元等於 HEAD 的內容）** | 第 3.3 節 I-1～I-5、I-7；SIA K-5、K-7、K-8、K-10；既有測試的全部通過由 SIA K-2 在 LF checkout 證明。本 DA 在主 checkout 的一項失敗是換行的環境差異（第 4.3 節，PA-APP-C1、C2） |
| SAPP-AC6 | **PASS（合成範圍）** | SIA K-22：在任何 import 之前安裝的 audit hook 證明產品入口不寫檔，app 只寫 DM-2 目錄與 CL-APP-5 的 `tempfile` 探測檔；標記不在 log、stdout、stderr 或檔案中。觀測窗是從任何 import 之前到最後彙整之前（SIA §3.1）。R-PLN-APP-2、R-PLN-APP-3 依 SIA SAPP-AC6、AC8 列。真實 GPX、真實檔名與住家附近位置的表現 NOT VERIFIED（RB-7） |
| SAPP-AC7 | **PASS** | SIA K-24：37 列 (DA) 文字、TX-APP-STOP、TX-APP-FE 逐字相符；(S) 沒有重複；`texts.py` 對 APP-2 的文字只有新增（第 3.2 節 P7）；第 3.3 節 I-7 的禁用說法 0 筆 |
| SAPP-AC8 | **PASS** | SIA SAPP-AC8 列逐項：R-37-APP-1（FI-2，瀏覽器中的顯示是 CL-APP-18 的已知限制）、R-38-APP-1（K-21）、R-PLN-APP-2、OBS-ALT38-2、OBS-ALT38-4、OBS-ALT-1～3 的 G-APP 部分、R-PLN-APP-3、R-33-DOC-1 的介面部分（U-3 逐字）、§2.4 選項 A（CQ-5）、Q-1 的標籤、Q-1b、Skeleton 不進產品路徑（K-10） |
| SAPP-AC9 | **PASS（有紀錄；行為本身沒有被重新觀察）** | AC 要求的是「有瀏覽器檢查的紀錄」：`worklog/issue-42.md` §8.1～§8.3 有工具、URL（只有 localhost）、viewport 375×812、四個畫面的 `scrollWidth`／`clientWidth` 都是 375／375、逐步的按鍵與觀察；#42 R1 與 SIA 都判定紀錄具體，且與頁面結構一致。Reviewer 與本 DA 都沒有瀏覽器，375 px 與鍵盤操作的行為本身 NOT VERIFIED（第 9 節）；其他瀏覽器、實際手機、日曆彈窗維持 NOT VERIFIED |

**分配的 AB 部分（derivation §7）：**

| AB | SPEC-APP 分配部分 | 分配部分的狀態 |
| --- | --- | --- |
| AB-1 | ①–⑧ 流程在 Streamlit 上的接線，以合成輸入與腳本化的 Planner 證明（示範入口） | **自本 record 起完成（合成範圍；SAPP-AC2、AC3）。** 實際執行的證據（W-PLN-LIVE、W-VAL-R3、G-SRC、G-KB、W-PLN-RREQ、W-APP-CONF、RB-7）不在本分配；OC-1 §3.2、§9.1 C-1 要求實際執行。**AB-1 不是 PASS** |
| AB-2 | 行程描述欄與 U-3、行程型態與期限的名稱、一次追問的呈現與回覆的組成、輸入保護與表單錯誤的顯示、衝突提示 | **自本 record 起完成（合成範圍；APP-2 AC(3)～(7)、SAPP-AC8）。** 詞彙表與提示的實際正確率不在本分配。**本 record 不記 AB-2 為 PASS** |
| AB-3 | Profile 區的涵蓋度摘要與白話說明、隱私說明、涵蓋比例的句子 | **自本 record 起完成（合成範圍；APP-2 AC(1)、(2)，APP-3 AC(3)，SIA K-15 (16)）。** 上傳、合併、去重複、Profile 更新（G-ING）不在本分配。**AB-3 不是 PASS** |
| AB-4 | 典型與保守估計的卡片與用語、抵達時間的固定句子、預設餘裕係數的句子 | **自本 record 起完成（合成範圍；APP-3 AC(3)、SIA K-15 (17)、K-24）。** 保守估計不稱為百分位數（E-7）。**本 record 不記 AB-4 為 PASS** |
| AB-6 | 加油安排（含去程／回程）、路線錯誤的呈現 | **自本 record 起完成（合成範圍；APP-3 AC(6)、(8)，SIA K-15 (3)、(7)、(8)）。** 站名（TI-APP-FUELNAME-1）與真實加油站資料（G-SRC）不在本分配。**AB-6 不是 PASS** |
| AB-7 | 逐條規則結果、計畫狀態、重新規劃紀錄、無可行解的報告、評估失敗、規則 5 的顯示鏈 | **自本 record 起完成（合成範圍；SAPP-AC3）。** 規則 3 的產品實作（W-VAL-R3，BLOCKED）不在本分配；規則 3 在示範中是 `mtc_demo` 內的合成輸入，不是規則 3 的實作。**AB-7 不是 PASS** |
| AB-8 | FR7 的正式介面整合：Profile 區與三個畫面接上真實後端程式、自己的 Spec 層級驗收（BD-APP-1） | **自本 record 起完成（SAPP-AC1～AC9 與本 phase acceptance）。** UI Delta Review 已由 acceptor 完成（另一項證據）。上傳（G-ING）與實際執行不在本分配。**AB-8 不是 PASS**（它的分配另含 G-ING 的 Profile 部分） |
| AB-10 | NFR1、NFR2、NFR4、NFR5 的介面部分 | **程式與合成 evidence 具備（SAPP-AC3、AC4、AC6、AC7）。** 輸入保護是樣式比對，不宣稱能擋下所有私人位置、檔名或路徑（R-33-DOC-1）；真實資料上的表現 NOT VERIFIED（RB-7）。**AB-10 不是 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance | **SIA closure 與 phase acceptance 自本 record 起完成；pytest 依 PA-APP-C1 只以位元等於 HEAD 的 checkout 記錄（SIA K-2），release gate 之前另須 PA-APP-C2。** Release gate（RB-1）與其他 Spec 的同類條件不在本分配 |

不分配：AB-5（W-VAL-R3、W-CON-WX，BLOCKED）；AB-9（W-PLN-KB，BLOCKED；RS-6 只提供 `citations` 的顯示）；AB-11（G-E2）；AB-12（G-DOC；HT-\* 交給它，TI-APP-DOC-1）。

## 6. 跨 Ticket 的 tracked items 與承接

下列都**不是已完成的項目**，也不是 SAPP-AC 的未完成部分。「Required authority」欄寫的是推進該項所需的權限。

| ID | 內容 | 來源 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| TI-APP-ING-1 | G-ING 的 derivation 必須承接下列事項：`decision-20261118-issue12-ui0.md` §3.3、§4.4 的保存與檔名條件；CR-P1、CR-P2、CR-P6；FR2 的以內容去重複與 `trip_id` 不變；PF-4 換成上傳元件；BE-4 的資料來源；R-39-CONF-1；TI-APP-ERR-2；TI-APP-PAGEDOC-1（若修改 `page.py`） | derivation §9.2；CL-APP-1；CL-APP-20 | DA（G-ING derivation） | DA；保留行程與被排除行程的內容或雜湊：**acceptor**（first-run A-4、RB-7）；需要改 FM-6 時 **acceptor**（TI-FRZ-1） |
| TI-APP-CONF-1 | W-APP-CONF 的 derivation 必須承接下列事項：BE-2 的固定值換成提供者；FI-6 的目標 GPX 讀取；Profile 與詞彙表檔的格式與位置；`readiness()` 的判定；道路進入端名稱的顯示（#41 C-3）；R-39-CONF-1；**R-42-CONF-1**（消除 CL-APP-18 的 (a)、(b)，以瀏覽器紀錄證明）；**TI-APP-ERR-2**；CL-APP-13 的 callback 規則；正式入口沒有結果時資料模式標籤的重新檢視（#40 OBS-3） | derivation §5、§9.2；CL-APP-13、18、20 | DA（derivation，在依賴有 Spec 之後） | DA；需要換元件時 **acceptor**；以騎士的真實檔案核對時 **acceptor**（RB-7） |
| TI-APP-DOC-1 | G-DOC：`DESIGN.md` §10 與 `README.md` 的安裝與執行依 HT-1～HT-3 更新並實際跑過；README 中與 root `CLAUDE.md` 用語規則及已接受的 Scope Reduction 不一致的說法依實際狀態改寫；`DESIGN.md` §9.1、§9.2、§12；R-33-DOC-1 的限制清單；**R-42-DOC-1**（CL-APP-18 第 1 點與回覆後的鍵盤焦點） | derivation §9.2；CL-APP-18 | DA（G-DOC） | DA；改到 reserved baseline 時 **acceptor**（RB-5） |
| TI-APP-FUELNAME-1 | 加油安排與休息安排的檢查點名稱與種類（需要修改已 phase-accepted 的 `plan/`、`sources/`、`planner/`）；不是完成 OC-1 所必需 | CL-APP-4、CL-APP-15 | DA | DA（需要時 derive 新 work item） |
| **TI-APP-SENTINEL-1**（依 CL-APP-21 擴大） | 範圍是 push 時分支中含 Q-ACC-APP-2 所指字串的每一個追蹤中的檔案（測試檔、records、worklogs、`docs/handoff/` 與其他文件）。Orchestrator 在請求 push 之前，以限定路徑的 `git grep -l -F` 重新產生出現位置清單，與 Q-ACC-APP-2 一起交 acceptor。acceptor 判定需要替換時，替換由一個 Lightweight work item 在 push 之前完成 | CL-APP-12、CL-APP-21；R-SIA-3 (i) | Orchestrator（彙整）；DA（範圍，已定） | **acceptor**（Q-ACC-APP-2；RB-1、RB-7） |
| TI-APP-TEST-1 | `tests/test_app_results.py:552` 幾乎恆真的斷言；不得作為任何 AC 的證據 | `decision-20261121-issue41-qda.md` §7 | 下一個獲准修改該檔的 work item；DA（derive 時寫入） | DA |
| TI-APP-PAGEDOC-1 | `page.py` 第 14～15 行過時的模組說明；追問元件 key 的常數（#42 OBS-1） | `decision-20261121-issue41-qda.md` §7；`issue-42.md` §16.3 | 下一個獲准修改 `page.py`／`session.py` 的 work item；DA（derive 時寫入） | DA |
| **TI-APP-ERR-2** | 任何 work item 在 `page.render` 的結果區之後加入程式，或加入處理使用者輸入、檔案或外部資料的程式（W-APP-CONF、G-ING 必然如此），都必須先把該段納入 ER-1 的範圍，或在 PG-5 中清除結果與已畫出的結果區，並以注入例外的測試證明過期的舊結果不會在沒有提示的情況下留在畫面上 | CL-APP-20；R-SIA-2 | DA（那些 work item 的 derivation） | DA |
| **TI-APP-EOL-1**（本 record 新增） | 四個 APP 測試的 LF 檢查不受 checkout 換行設定的影響（第 4.3 節 PA-APP-C2） | 第 4.3 節 | DA；Orchestrator 傳遞 | DA；另開 Lightweight work item 時 **acceptor** 的直接指示 |
| R-39-CONF-1 | 以真實配速表 header 核對 `category_scheme`（`curv-tercile-<N>-<N>`） | CL-APP-1 | W-APP-CONF／G-ING 的 derivation（DA） | DA；真實檔案：**acceptor**（RB-7） |
| R-42-CONF-1 | 正式入口能規劃之前消除 CL-APP-18 的 (a)、(b)；優先不偏離 G3 的 `st.number_input`；以瀏覽器紀錄證明 | CL-APP-18 | W-APP-CONF（DA） | DA；換元件：**acceptor** |
| R-42-DOC-1 | `DESIGN.md` §12 寫明 CL-APP-18 第 1 點與回覆後的焦點行為 | CL-APP-18 | G-DOC（DA） | DA |
| **Q-ACC-APP-1** | TI-PLN-UX-1：`not_in_gazetteer` 而 `unresolved` 為空時的文字；不回覆時維持 U-16 的現行文字（不擋任何工作）。截至本 record，run record 與各 records 中沒有 acceptor 的回覆 | derivation §9.1 | acceptor；之後 DA（實作位置） | **acceptor** |
| **Q-ACC-APP-2** | push 前：舊測試哨兵是否接近私人位置；出現位置清單依 TI-APP-SENTINEL-1 | CL-APP-12、CL-APP-21 | acceptor；Orchestrator（彙整） | **acceptor**（RB-1、RB-7） |
| C-7（#42 C-4） | 「全部候選」的 `st.dataframe` 下載工具列 | derivation §9.2 | acceptor（既有） | **acceptor** |
| W-CON-WX 的 fail closed | 非空的 `weather` 目前在結果區拋出（#41 C-4）；W-CON-WX 有資料時依 DELTA §10 另行實作 | `issue-41.md` §16 | W-CON-WX 的 derivation（DA） | DA；憑證與真實回應：**acceptor**（RB-3） |
| R-SIA-3 | Orchestrator：(i) push 前重新產生出現位置清單；(ii) 之後的審查 pack 列出 Ticket 以外、`docs/governance/` 以外被修改的檔案 | `decision-20261126-spec-app-sia-qda.md` §3 | Orchestrator | Orchestrator |
| TI-PLN-ERR-1 | 轉匯出的 `run` 類別的 constructor 硬化；G-APP 依 SS-4、ER-2 不觸發它 | SPEC-PLN phase acceptance §6 | DA | **acceptor** 的直接指示 |
| A-6（知悉） | 示範入口的畫面不是真實行程的執行，不得用作期末 Demo 或 Final Video 中「實際執行」的呈現 | derivation §9.1 | acceptor（只供知悉；Demo 與發布屬 RB-2） | acceptor |
| **SPEC-APP 產物的變更控管**（本 record 新增，重述既有規則） | SPEC-APP 自本 record 起是已 phase-accepted 的介面基線（`app/main.py`、`app/demo.py`、`app/mtc_app/`、`app/mtc_demo/` 與 APP 的測試）。之後任何修改它們的工作，須由 DA 在某份 derivation 內 derive，並經該工作的 audit。DD-APP-3 的匯入限制、DD-APP-5 的不寫檔與不記錄、DD-APP-7 的 Skeleton 不進產品路徑、E-9 的隔離與 CL-APP-1～21 持續有效 | 本 record；治理 §3.8、§5.3 | DA；Orchestrator 不派未經 derive 的 `app/` 修改 | DA；改變 OC-1 語義則 acceptor |

**derivation 第 5 節的 BLOCKED／未 ready 項目**（都不是 Ticket，本 record 不改變其狀態）：

| ID | 狀態 | Required authority |
| --- | --- | --- |
| W-PLN-LIVE（正式入口的真實 Planner；AB-1、AB-9 的實際執行；OBS-ALT-4、5、R-37-LIVE-1、Q-ACC-37-1） | **BLOCKED**：沒有開發與 Demo 的支出授權 | **acceptor**（RB-4、RB-3）；之後 DA |
| W-VAL-R3、W-CON-WX（規則 3 的產品實作；逐段天氣） | **BLOCKED**：需要氣象署的真實回應與授權碼 | **acceptor**（RB-3、C3）；之後 DA |
| G-SRC（暮光終、加油站、路況的產品來源） | 未 ready | **DA**（derivation）；**acceptor**（RB-3） |
| W-PLN-KB、G-KB（詞彙表內容、知識庫與 `citations`） | **BLOCKED** | **acceptor**（A-4、C-1）；DA |
| W-PLN-RREQ（正式的 `resolve_route`） | 未 ready | **acceptor**（A-4）；DA |
| G-ING（歷史 GPX 上傳與 Profile 更新） | 未 ready，部分需要 acceptor | **DA**（derivation）；**acceptor**（RB-7、TI-FRZ-1） |
| W-APP-CONF（正式入口的設定） | 未 ready（依賴上列各項） | **DA**；**acceptor**（RB-7） |
| NV-APP-REAL（真實 GPX、檔名、住家附近位置、真實 Profile 在介面上的表現） | NOT VERIFIED | **acceptor**（RB-7 的逐路徑授權） |
| AB-1 的實際執行 | BLOCKED（上列全部） | **acceptor**（RB-3、RB-4、A-4、RB-7）；之後 DA |

## 7. 對 E1 Lite 與 FM-6 的影響

**沒有影響。**
- FM-6 的 16 個檔與分析計畫 `experiments/e1_lite/ANALYSIS_PLAN.md` 在 HEAD 的規則 T SHA-256 都等於 `decision-20261120-e1-freeze-preparation.md` §1.2 的參考值（第 3.4 節）。這 16 個檔是 `ingest/`、`pace/` 下全部 `.py`、`contracts/` 的四個檔與 `experiments/e1_lite/` 下全部 `.py`。
- `git diff --name-only 090f29f..HEAD` 對 `contracts`、`ingest`、`pace`、`experiments` 為空，指紋目錄沒有新增 `.py`。
- `app/` 匯入 `pace` 的既有名稱，只在 `mtc_app/backend.py`（CL-APP-1）與 `mtc_demo`；反向不成立。
- E1 的凍結（FM-20261120-01）不因本 record 改變（TI-FRZ-1：不觸及）。本 DA 沒有執行任何 `experiments/` 腳本，也沒有讀凍結產物；計算雜湊時只讀 `git show` 的位元組。

## 8. Boundary 的事實陳述

- **在 OC-1 boundary 內**（`derivation-spec-app.md` 第 3 節）。SIA 第五範圍判定 traceability 與 allocation 符合，沒有 boundary finding。CL-APP-1～21 都由 DA 記為治理 §5.3 第 2 類，不改變 accepted 語義。
- **§8.2 的項目都不在本接受內、不記為已涵蓋**（第 4.2 節的完整清單，含 CL-APP-18 第 1 點與 CL-APP-20 第 2 點）。以合成資料與腳本化 Planner 得到的畫面只證明程式與介面的行為。
- **Run 5 是 mock-only，沒有任何 API 支出。** 下列都在 Run 5 的範圍之外，本 record 沒有把任何一項記為涵蓋：
  - 真實 Planner、真實資料來源；
  - 規則 3、詞彙表與 Profile 檔；
  - GPX 上傳、正式入口的實際規劃；
  - E2 與文件同步。
- 本 record 的每一項判定都只依合成資料、程式閱讀與離線測試。沒有讀取私有資料，沒有真實 API、真實路線請求、真實加油站或氣象資料。任何數字都不是 E1 Lite 或 E2 的結果。保守估計不是百分位數；降雨機率的提醒不是官方警特報；折返判斷的啟發式規則沒有被驗證；本 record 不宣稱個人配速比外部導航準確；隱私說明不宣稱檔案只留在使用者的電腦上。
- **全 boundary 的涵蓋核對未到期。** SPEC-APP **不是** OC-1 最後一份未結 Spec：G-SRC、G-KB、G-RREQ、G-ING、W-APP-CONF、G-E2、G-DOC 等都還沒有 derive，W-\* 如上。依治理 §4.7，全部 derived Specs 的分配涵蓋核對由同一 OC-1 最後一份未結 Spec 的 SIA 進行。本 record 不作這項核對，也不宣稱 OC-1 的 acceptance boundary 已被涵蓋。

## 9. BLOCKED、NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| 第 6 節第二表 | derivation 第 5 節的全部 work items 與 AB-1 的實際執行 | BLOCKED／未 ready／NOT VERIFIED，如該表 | 如該表 |
| NV-APP-BROWSER | 375 px、只用鍵盤的操作與 FI-2 在瀏覽器中的行為（SAPP-AC9）只有 APP-4 Executor 的紀錄；#42 R1、SIA 與本 DA 都沒有瀏覽器，沒有重新觀察。其他瀏覽器、實際手機、作業系統原生對話框、日曆彈窗的鍵盤操作 | **NOT VERIFIED by Reviewer／DA**；後者維持 UDR 的 NOT VERIFIED | acceptor（P-11、K9 的語義；需要時另作瀏覽器檢查） |
| NV-APP-EOL | `core.autocrlf=true` 的 fresh clone 中全套 pytest 的結果（第 4.3 節的推論）；主 checkout 的 `tests/test_app_e2e.py` 是由哪一個操作寫成 CRLF | **NOT RUN／NOT VERIFIED** | DA（TI-APP-EOL-1）；Orchestrator |
| NV-DA-LFRUN | 本 DA 自己在位元等於 HEAD 的 checkout 中的全套 pytest | **NOT RUN**（暫存 worktree 因 `Filename too long` 建立失敗，依規則停止）；改以 SIA K-2 與第 3.4 節的位元核對 | Orchestrator（PA-APP-C1） |
| NV-ISSUE-APP | GitHub 上 Issues #39～#42 的現況與原文位元組的雜湊 | **NOT VERIFIED by this DA**（沒有原文檔、沒有呼叫 GitHub）；SIA 以派工 pack 的逐字副本核對 | **Orchestrator** |
| NV-MUT-APP | 四張 Ticket 的突變腳本與完整輸出只在 Executor 的 scratchpad | 未由 Reviewer 或本 DA 重做 | Executor／Orchestrator（資訊）。SIA 與本 record 的判斷不依賴突變結果 |
| NV-APP-SENTINEL | 舊測試哨兵是否接近私人位置 | **NOT VERIFIED**（需要私有資料） | **acceptor**（Q-ACC-APP-2，push 前） |
| NV-APP-UNIVERSAL | 「畫面上不出現某字串」「沒有其他寫入」「沒有合法輸入能到達 PG-5 範圍的例外」只限 SIA 第 2 節與本 record 列出的情境、合成輸入、觀測窗與程式閱讀，不宣稱全稱性質 | 不宣稱 | DA（限制的說明） |
| NV-APP-R0521 | 2026-11-21 事件 17、26 當時 Codex 的 live 可用性 | **NOT VERIFIED**（第 4.4 節的推論） | Orchestrator（資訊） |
| NR-APP-LIVE | 一般模式（`live`）的實際路線取得；真實 Planner 與 LLM 呼叫 | **NOT RUN** | DA；**acceptor**（RB-3、RB-4） |
| NR-APP-EXP | 正式 E1 Lite、E2 | **NOT RUN** | **acceptor**（正式實驗只在使用者指示下執行） |
| NV-PY | evidence 只在 Python 3.11.2（Windows）上取得 | 其他版本與平台 **NOT RUN** | Orchestrator 追蹤；DA 在 G-DOC 決定文件寫法 |
| 已補齊 | 五次 review 與四位 Executor 的 binding（事件 5、8、10、14、16、18、20、23、25、27、29、35、39、42、46） | 由 dispatcher 補齊；本 DA 核對了 record 雜湊與事件內容，沒有取閱 transcript | — |

## 10. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-APP 的 phase acceptance。沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，也沒有修改 SPEC-APP 的 AC、invariant、gate 或 CL-APP-1～21。
- SAPP-AC3 依既有的 CL-APP-20 判定。§8.2 的增列依既有的 CL-APP-21 重述。
- PA-APP-C1、PA-APP-C2 與 TI-APP-EOL-1 只規定 gate 證據的取得方式，並把一個換行環境的弱點列為之後的 work item；它們不新增 Must、AC 或 gate，也不改變 release gate 的內容（Bindings 第 5 節原本就要求 pytest 全數通過）。
- 「SPEC-APP 產物的變更控管」重述既有規則。
- 沒有新增 Must 或 Should，沒有恢復已接受的 Scope Reduction，沒有修改 OC-1 的 acceptance boundary。
- 沒有豁免任何 audit 或 gate，沒有 defer 任何 blocking finding。
- 沒有改變高風險類別或 assurance 要求。各 Ticket 的類別標示維持：APP-1 是 H-3、H-2、H-4；APP-2 是 H-2、H-3、H-4、H-1；APP-3 是 H-4、H-3、H-2；APP-4 是 H-3、H-2、H-4、H-1。

**Boundary：在 OC-1 boundary 內**（第 8 節）。

**需要 acceptor：**
- phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。本 record 沒有新的 acceptor 問題。
- 既有的 Q-ACC-APP-1（不擋任何工作）與 Q-ACC-APP-2（push 前）維持。
- 條件中屬 acceptor 的是 release gate（RB-1）的執行；TI-APP-EOL-1 若另開 Lightweight work item，需要 acceptor 的直接指示。
- 之後路徑需要的 acceptor 動作見第 6 節的 BLOCKED 表：支出（RB-4）、憑證（RB-3）、詞彙表（A-4）、私有資料（RB-7）、換元件（R-42-CONF-1）、push 與合併（RB-1）。
- 本 record 不代行其中任何一項。

**Escalation：沒有。**
- E-DA/D1 不成立。後果實質不同的選擇有兩個，都能由現有 evidence 裁決：
  - (a) 主 checkout 的一項 pytest 失敗應使接受被拒，或附條件接受。evidence 顯示失敗只來自換行，正規化後位元相同；位元相同的 checkout 中全數通過（SIA K-2）；`f3a6f15..HEAD` 沒有程式或測試的 delta。所以由這些 evidence 裁決為附條件接受。
  - (b) #40、#41 的 R1 是否因程序差異失效。由 R-PR 的宣告、binding 紀錄與之後兩次 live 證據裁決（第 4.4 節）。
- E-DA/D2 不成立：本 DA 對「SPEC-APP 能否 phase-accept」沒有先前的決定。CL-APP-20 是另一個 DA context 的先前裁決，沒有被 FA ruling 或 Reviewer finding 推翻或爭議；本 DA 獨立核對後同意它（第 4.2 節）。

## 11. 狀態（分開陳述，治理 §3.8）

- **SPEC-APP phase acceptance**：**附條件接受**（本 record；條件 PA-APP-C1、PA-APP-C2）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-APP 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。run record 第 5 節 frontier 第 6 列（目前寫「SIA 執行中」）與第 8 節其餘各節由 Orchestrator 以 record-only 的方式更新。
- **G-APP**：SPEC-APP 涵蓋的介面整合（mock-only）完成。正式入口的實際規劃（W-APP-CONF 與其依賴）與 G-ING 未完成，所以 **G-APP 的產品功能整體不是完成**。
- **AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-8、AB-10**：本 record 不記為 PASS。**AB-5、AB-9**：BLOCKED。**AB-13**：只有 SPEC-APP 與先前已接受 Specs 的 SIA closure 與 phase acceptance 部分完成；SPEC-APP 的 pytest 依 PA-APP-C1 記錄。
- **E1 Lite、E2**：**NOT RUN**；E1 的凍結狀態不因本 record 改變。
- **Run completion**（`run-20261121-oc1-run5`）：本 record 不宣告；由 Orchestrator 依 terminus 判定。
- **OC-1 completion**：**未完成**。
- **Release authorization**：沒有。push 與合併進 `main` 由 acceptor 進行（RB-1）；之前須有 PA-APP-C2 與 Q-ACC-APP-2。
- **Issues #39～#42**：本 record 不變更，也沒有核對 GitHub 上的狀態。

## 12. 受影響的 work items 與 evidence

- run record §5 frontier 第 6 列、事件 44～47：本 record 是其 phase acceptance；PA-APP-C1、C2 與 TI-APP-EOL-1 交 Orchestrator 傳遞。
- 之後 derive 的 W-APP-CONF、G-ING：承接 TI-APP-CONF-1、TI-APP-ING-1、TI-APP-ERR-2、R-39-CONF-1、R-42-CONF-1；若修改 APP 測試，一併承接 TI-APP-EOL-1、TI-APP-TEST-1、TI-APP-PAGEDOC-1。
- G-DOC：TI-APP-DOC-1、R-42-DOC-1、R-33-DOC-1、TI-PLN-DOC-1。
- W-PLN-LIVE、W-VAL-R3、W-CON-WX、G-SRC、G-KB、W-PLN-RREQ：以 BE-1 的接縫接到正式入口；狀態如第 6 節。
- push 前（Orchestrator 與 acceptor）：TI-APP-SENTINEL-1／Q-ACC-APP-2 的出現位置清單（R-SIA-3 (i)）；PA-APP-C2。
- **Completion report（交 acceptor）**：第 9 節中 required authority 含 acceptor 的各項；第 10 節的 acceptor 動作；PA-APP-C1、PA-APP-C2。

## 13. 執行紀錄

**讀過的文件：**
- 角色與治理：`.claude/agents/gov-design-authority.md`（派工內容所載）；Bindings 的檔首與第 2.5、2.6、3.1～3.3、4、5、7 節，以及 m6 的第 3.3 節（`git show 2514636:docs/governance/project-bindings.md`）；治理 §3.8、§4.4、§4.7、§5.3；orch-default v2.2 §6、§7。
- Run record：第 1～8 節（事件 1～47、CP-1、§8.1）。
- Spec：`derivation-spec-app.md` 全文（含 §7、§8.1、§8.2、§9、§13 CL-APP-1～21）。
- SIA 與 DA records：`audit/spec-SPEC-APP-c1-r1.md` 全文；`decision-20261126-spec-app-sia-qda.md` 全文。
- Ticket records：四份 Ticket audit records 的表頭、(b) 欄、findings 與最後一行；`worklog/issue-42.md` 第 8、10、16 節；四份 worklog 的章節結構；`decision-20261121-issue39-qda.md`、`-issue40-qda.md`、`-issue41-qda.md`、`decision-20261126-issue42-qda.md` 中 TI-APP-\* 的列（其餘內容經 run record 事件 9、15、19、24、28、40 與 SIA 的引用）。
- 格式範本：`decision-20261121-spec-pln-phase-acceptance.md` 全文；`decision-20261121-spec-con-phase-acceptance.md` 的章節結構與結論行。
- 背景文件：`decision-20261117-high-risk-categories.md` 的章節結構與第 5 節；`decision-20261120-e1-freeze-preparation.md` §1.2；`decision-20261120-ui-delta-gate.md` 的表頭與章節結構；`decision-20261125-primary-reviewer-agy.md` 的表頭；`binding-verification.md` 第 19～22 列；OC-1 的 AB-1～AB-13 列與 §3.2。
- 程式與測試：`app/mtc_app/page.py` 第 155～242 行、`app/main.py` 全文、`app/mtc_app/session.py` 的 `stale_reason`、`form_messages`；`tests/test_app_e2e.py` 第 1140～1150 行；`pyproject.toml` 的 pytest 設定。

**執行的指令與檢查：**
- git 狀態與歷史：`git rev-parse HEAD`、`git status --short`；`git rev-list 090f29f..HEAD` 與逐 commit 的 `git diff-tree --name-only -r`；六個實作 commit 的 `git show --numstat`；merge `f1451c4` 對第一個 parent 的 `git diff --name-only`；第 3.2～3.4 節所列的 `git diff`；`git merge-base --is-ancestor`；`git config --get core.autocrlf`；`git ls-files --eol`。
- 雜湊：上列 records 的 SHA-256；`tests/test_app_e2e.py` 與 `tests/app_support.py` 的工作目錄位元組與 HEAD blob 的比對（`python -I`，只讀位元組）；FM-6 與分析計畫的規則 T 雜湊（`git show HEAD:<path>` 的位元組，只計算雜湊，不執行）。
- Gates：第 3.4 節的 pytest（輸出寫在 session scratchpad，沒有寫入 repo）、contracts CLI、`git ls-files` 路徑字串計數。
- 探測與搜尋：一次 `python -I` 的匯入探測（只加入 `src`、`app`，只檢查 `sys.modules`）；限定在 `app/`、`tests/`、`docs/governance/records/` 的搜尋。
- 失敗的嘗試：一次在 scratchpad 建立暫存 worktree 的嘗試失敗（`Filename too long`）。之後以 `git worktree list` 確認它沒有被登記，刪除 scratchpad 中部分建立的目錄，不再嘗試。

**沒有做的事：**
- 沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證。
- 沒有執行 `experiments/` 下的任何腳本。
- 沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出。
- 沒有修改程式、測試、FM-6 的檔案、worklog、Issue、run record、`DESIGN.md`、`README.md`、`docs/spec/`、`docs/requirement/`、`docs/ui/`、`prototype/` 或其他 record。
- 沒有派工任何 subagent。
- 依派工指示只 stage 本 record，並在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-APP v1 phase acceptance — ACCEPT with conditions（引用 SIA closure `audit/spec-SPEC-APP-c1-r1.md`，subject `f3a6f15`，Claude path，`Verdict: PASS`，SHA-256 `c7f75d35…5b28`；引用 `decision-20261126-spec-app-sia-qda.md`）。SAPP-AC1～AC9 PASS（合成、mock-only 範圍；SAPP-AC3 依 CL-APP-20；SAPP-AC9 以 APP-4 worklog 的紀錄）。四張 Ticket 的 P1～P8 與 audit records 相符。APP commits 只動 `app/`（不含 `ui0_*`）與 APP 的測試；既有測試只有授權的三行；`src/`、`experiments/`、FM-6（17 個雜湊等於參考值）與 G3 都沒有變更。HEAD `b6a2725` 的主 checkout 全套結果是 `1 failed, 10541 passed`，唯一的失敗是 `tests/test_app_e2e.py` 的 LF 檢查，原因是 `core.autocrlf=true` 的 CRLF 工作副本，正規化後與 HEAD 位元相同；位元相同的 checkout 中 `10542 passed`（SIA K-2）。條件 PA-APP-C1（gate 只以位元等於 HEAD 的 checkout 記錄）、PA-APP-C2（release gate 前解決 TI-APP-EOL-1）。contracts CLI OK；`data/`、`.env` 的追蹤計數 0。§8.2 依 CL-APP-21 列出（含 CL-APP-18 第 1 點與 CL-APP-20 第 2 點）；TI-APP-ERR-2 與擴大的 TI-APP-SENTINEL-1 列為 tracked。本 run 的 review 全部走 Claude path，沒有 model diversity，這不影響 independence 或接受。AB-1、AB-2、AB-3、AB-4、AB-6、AB-7、AB-8、AB-10 不記為 PASS；真實 Planner、真實來源、詞彙表與 Profile、GPX 上傳、正式入口的實際規劃、E2 與文件同步不在本接受內。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 run completion、OC-1 completion 或 release authorization。
