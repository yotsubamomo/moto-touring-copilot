# Decision record — SPEC-DOC v1 的 Design Authority phase acceptance

| 欄位 | 內容 |
| --- | --- |
| Record ID | `decision-20261127-spec-doc-phase-acceptance`（v1） |
| 日期 | 2026-11-27 |
| 決定者 | Design Authority（`design_authority`，以 `gov-design-authority` 派工；binding 由派工者依 Bindings 第 3.6 節核對並記錄，本 record 不自述 binding） |
| 派工來源 | OC-1 第六個 Formal run 的 Orchestrator：`docs/governance/records/run/run-20261126-oc1-run6.md`（第 5 節 frontier 的 SIA → phase acceptance 列；第 6 節事件 40～41；第 8.1 節；orch-default v2.2 §6、§7 P10） |
| Outcome Contract | OC-1（`docs/governance/records/outcome-contract.md`，HEAD 上的 blob SHA-256 `f5119e48…c302416`），acceptor 2026-11-17 針對 `873e37ae98d701c076b1bc533c7993ca62c2dd6c` 接受 |
| Spec | **SPEC-DOC v1**：`derivation-spec-doc.md`（HEAD 上的 blob SHA-256 `076bc55c81b4715dc177ae5dc8d8804fb2922505fb9049cc4529af522196059e`）＝第 2 節引用的段落＋第 5 節 DD-DOC、ST、HR、WD、AF＋第 6 節 DOC-1～DOC-4 與 E-1～E-8＋第 7 節的分配＋第 8 節 SDOC-AC1～AC8 與 §8.2＋§14 CL-DOC-1～7。CL 的完整依據：`decision-20261126-issue43-qda.md`（`84367cbd…8917`）、`decision-20261126-issue44-qda.md`（`bb60cfc2…377f`）、`decision-20261127-issue45-qda.md`（`8f8681a6…41fa`）、`decision-20261127-issue46-qda.md`（`3dfb4c51…b0a2`） |
| Tickets | #43（DOC-1）、#44（DOC-2）、#45（DOC-3）、#46（DOC-4）。Issue 內文的建立雜湊在 run record 第 4 節；本 DA 沒有呼叫 GitHub，沒有重算 Issue 內文 |
| 受審狀態 | branch `oc1-run6-doc`，HEAD `0962c33`（`git log` 核對）；工作目錄只有未追蹤的 `docs/review/ui-delta-review-20261120.zip`，不屬本 run。最終文件：`DESIGN.md`（blob SHA-256 `ffb4edf6…aebd`）、`README.md`（blob SHA-256 `e767d499…8755`），自 DOC-4 的實作 commit `0a2118f` 起沒有變更 |
| 依據的條文 | 治理 §1.2、§2.1、§2.3、§2.4、§2.5、§3.8、§4.4、§4.7、§5.3；orch-default v2.2 §6、§7（P1～P10）；Bindings m7 第 2.5、2.6、3.3、3.6、5、7 節；OC-1 §2.1 第 6 項、§3.1 AB-12、§3.2、§4.2；`decision-20261117-high-risk-categories.md` §3、§5 |
| **結論** | **接受（ACCEPT）SPEC-DOC v1 的 phase acceptance**，限第 4 節的分配範圍與第 5～8 節的限制；**沒有附加條件**。引用的 SIA closure 是 `audit/spec-SPEC-DOC-c1-r1.md`（Codex，`Verdict: PASS`，blocking 0、non-blocking 0）。SDOC-AC1～AC8 PASS（文件與 mock-only 的範圍）。**AB-12、AB-1 都不記為 PASS**；AB-4、AB-10、AB-13 也不因本 record 記為 PASS。OC-1、E1 Lite、E2 不作任何宣稱。不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization |

## 1. 問題

依治理 §3.8、§4.7 與 orch-default §7 P10：SPEC-DOC 的四張 Ticket 都已結案、另外派工的 Spec Integration Audit 判 `Verdict: PASS` 之後，SPEC-DOC 能否作 phase acceptance。要判斷的是：跨 Ticket 的保留文字與區段分配、整合後文件的現況真實性、How to Run 的實際執行證據、Architecture／Flowchart／Pseudocode 的對照、用語與隱私，以及未結 follow-ups，是否足以接受；接受的範圍與限制；哪些項目仍是 BLOCKED、NOT VERIFIED 或 NOT RUN。

## 2. 裁決

**接受，沒有附加條件。** 理由：

1. **SIA 已 closure（P10 的前半）。** `audit/spec-SPEC-DOC-c1-r1.md` 是 SPEC-DOC cycle 1 的 R1 Spec Integration Audit，最後一行 `Verdict: PASS`；blocking 0、non-blocking 0；R1 PASS 即 Reviewer closure，不需要 R2（治理 §4.4）。它是獨立的 audit instance，不是任何 Ticket audit 的 R3；SPEC-DOC 有四張 Ticket，單 Ticket fast path 不適用。執行者是 Codex `gpt-6.1-sol`／`high`（2026-11-30 前 O-6 的 preferred mapping，Bindings m7 第 3.3 節）；fresh thread、自寫 record；派工者在事件 41 記錄 `turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)、存取路徑的逐筆檢視與 record 雜湊。本 DA 重算的 SHA-256 等於事件 41 所記（第 3.1 節）。治理 §4.7 的五個範圍都有判定（SIA 第 3 節）。本 record 不豁免、不取代 SIA，也不以任何 Ticket audit record 代替它。
2. **四張 Ticket 都依 orch-default §7 P1～P8 結案**（run record §8.1）。本 DA 與 audit records、decision records、worklog 與 git 歷史交叉核對（第 3.2 節）；P9 在 phase 層由 SIA 的整合核對滿足（SIA 第 3～6 節）。
3. **跨 Ticket 的不變條件成立。** 只有四個實作 commit（`b1249e9`、`b52525c`、`222911e`、`0a2118f`）修改產品文件，其餘 commit 只動 `docs/governance/**`。DD-DOC-4 的保留區塊（Algorithm 1、§3 架構圖、§13.1～§13.5、§1、§2.1、§2.2、§2.4、§6.1 公式、§9.3、§9.4、Future Work、舊的三段狀態、既有 Change Log 列）在 BASE 與 HEAD 位元相同；後票沒有覆寫前票的區段；CL-DOC-4、CL-DOC-6 的例外只有核准的註記、一個儲存格的改寫與一列新增（SIA 第 6 節）。`src/`、`app/`、`tests/`、`experiments/`、FM-6 的 16 個檔、分析計畫、G3 Frozen Baseline、上位文件、`docs/spec/`、`docs/cr/`、root `CLAUDE.md` 與 `AGENTS.md` 都沒有變更（第 3.3 節本 DA 的核對）。
4. **SDOC-AC1～AC8 都有 evidence 且判為 PASS**，合起來涵蓋 SPEC-DOC §7 分配給本 Spec 的 AB 部分（第 4 節）。沒有任何 AB 記為 PASS。
5. **沒有影響完成的未決 design ambiguity。** 四張 Ticket 的 routing signals 都有 decision record：RS43-01、RS43-02（CL-DOC-1～3）；RS44-01、RS44-02、C-4（CL-DOC-4、CL-DOC-5）；RS45-01、RS45-02（CL-DOC-6）；RS46-01（CL-DOC-7）。SIA 沒有提出新的 routing signal，並逐項判 R-43-SIA-1、R-44-SIA-1、R-45-SIA-1、R-46-SIA-1 為 PASS（SIA 第 4.1 節）。
6. **未結 follow-ups 都有 owner 與 required authority**（第 6 節），沒有任何一項是 SDOC-AC 的未完成部分；它們都是 SPEC-DOC §8.2 明列的不涵蓋範圍、本 Spec 以外的工作，或保留給 acceptor 的事項。所以不需要附加條件。
7. **Reviewer path。** 四次 Ticket R1 與 SIA 都由 Codex 完成；#46 的 R1 之前有 agy 的一次 timeout 與 Codex 的一次 usage limit，都沒有產生 record，不算審查（事件 31～36）。四張 Ticket 的 Executor 都是 `claude-opus-5-5`／`high`。本專案沒有宣告 diversity 關係（Bindings 第 5 節），本 record 不主張任何 model diversity；它不影響 independence 的判定。
8. **不需要 escalation。** 本題的後果可由現有 evidence 裁決（E-DA/D1 不成立）；本 DA 對「SPEC-DOC 能否 phase-accept」沒有先前的決定，也沒有 FA ruling 或 Reviewer finding 爭議它（E-DA/D2 不成立）。phase acceptance 本身不需要 acceptor。

## 3. P10 的核對

### 3.1 所引用的 Spec Integration Audit closure record

| 項目 | 內容 |
| --- | --- |
| **Closure record** | `docs/governance/records/audit/spec-SPEC-DOC-c1-r1.md` — Spec Integration Audit of SPEC-DOC，cycle 1，R1；`primary_reviewer`（Codex）自寫；459 行；最後一行 `Verdict: PASS` |
| Closure record 的 SHA-256 | `15e0a27c71e408af16903005f35dc69215463d1350d0237b7b3bb780651556c2`（本 DA 以 `git show HEAD:<path> \| sha256sum` 重算，等於事件 41 所記） |
| 受審 subject | HEAD `bd90a41`（BASE `055246d`，code baseline `9cc4773`）。`bd90a41..0962c33` 只新增該 record 與 run record 的事件，`DESIGN.md`、`README.md` 不變，所以 SIA 的 subject 就是最終整合產物 |
| Binding | 事件 41：Codex thread `01a21987-7838-79c2-8eee-ede40b07fee0`，`turn_context` 集合只有 (`gpt-6.1-sol`, `high`, `workspace-write`)；74 次工具呼叫，路徑樣式比對 9 筆逐一檢視；沒有讀取 `data/`、`.env` 或 worktree 外的路徑，沒有外部請求；worktree 只多出 record |

### 3.2 Ticket closure（SDOC-AC1）

| Ticket | 實作 commit／有效 R1 | P6 decision／P8 | 核對 |
| --- | --- | --- | --- |
| #43 DOC-1 | `b1249e9`；`audit/issue-43-c1-r1.md`（`3ab562c9…aacc`），PASS | `decision-20261126-issue43-qda.md`；worklog 更新 `b65434f`（F43-R1-01 更正） | P1～P8 成立（run record §8.1）；不需要 R2 |
| #44 DOC-2 | `b52525c`；`audit/issue-44-c1-r1.md`（`ed359965…c009`），PASS | `decision-20261126-issue44-qda.md`；worklog 更新 `c80dc9a`（F44-R1-01 更正） | P1～P8 成立；RS44-01／02 交 #45 處理，不需要 R2 |
| #45 DOC-3 | `222911e`；`audit/issue-45-c1-r1.md`（`b9772984…609e`），PASS | `decision-20261127-issue45-qda.md`；worklog 更新 `e20d7e0` | P1～P8 成立；RS45-01／02 交 #46 處理，不需要 R2 |
| #46 DOC-4 | `0a2118f`；`audit/issue-46-c1-r1.md`（`92ecc359…4465`），PASS | `decision-20261127-issue46-qda.md`；worklog 更新 `1423ac4`；CL-DOC-7 轉錄 `12cbe45` | P1～P8 成立；不需要 R2 |

### 3.3 本 DA 在 HEAD `0962c33` 親自執行的 gates 與檢查

| 檢查 | 結果 |
| --- | --- |
| `git diff --quiet 0a2118f..HEAD -- DESIGN.md README.md` | exit 0（最終文件自 DOC-4 起不變） |
| `git diff --quiet 9cc4773..HEAD -- src app tests experiments pyproject.toml .streamlit .gitignore docs/requirement docs/proposal docs/grill docs/ui prototype docs/spec docs/cr docs/ticket docs/figures CLAUDE.md AGENTS.md .claude` | exit 0（程式、測試、FM-6、G3、上位文件與治理檔案都沒有變更） |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' \| wc -l` | 0 |
| `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`（主 checkout，`core.autocrlf=true`；TI-APP-EOL-1 之後不受換行影響） | 見第 3.4 節 |
| 各 record 的 blob SHA-256 | 如本 record 檔首與第 3.1、3.2 節 |

### 3.4 pytest

本 DA 在 HEAD `0962c33` 的主 checkout（`core.autocrlf=true`）執行 `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`：**`10542 passed in 569.48s (0:09:29)`**，exit 0；沒有 failed、error、skipped 或 xfail。與 SIA 第 7 節的兩輪結果（各 `10542 passed`）及四張 Ticket 的 self-verification 相同。這只證明程式基線 `9cc4773` 的合成資料測試在最終 subject 上仍全部通過（SPEC-DOC 沒有修改程式或測試）；不是真實資料、真實 API 或 E1 Lite／E2 的證據。

## 4. 分配到的 AB 部分與累積 evidence（`derivation-spec-doc.md` §7、§8）

依 OC-1 §3.2，任何一項 AB 的 PASS 須所有分配到它的 derived Spec AC 都結案、證據都存在；AB-1、AB-5、AB-9、AB-12 另須實際執行的證據。SPEC-DOC 單獨不能使任何 AB 整體 PASS。

| AB | 本 Spec 分配到的部分 | 對應的 SDOC-AC 與 evidence | 狀態 |
| --- | --- | --- | --- |
| AB-12 | 兩份文件依 code baseline `9cc4773` 與紀錄的實際狀態更新；Installation、How to Run 在全新環境實際跑過；Architecture、Flowchart、行號 Pseudocode 與實作的對照；Results 只寫真實執行所得、未執行者標 NOT RUN | SDOC-AC2、AC3、AC4、AC5、AC8；SIA 第 5、9.1、9.2 節；#46 worklog 的 HR-10 紀錄 | **自本 record 起，SPEC-DOC 分配的部分完成（文件與 mock-only 的範圍）。AB-12 不記為 PASS**：W-DOC-FINAL（之後的工作完成時的再同步、Conclusion 的 Contributions、E1 Lite 與 E2 的結果）與 TI-DOC-SPEC-1 不在本 Spec |
| AB-4 | 文件中典型與保守估計的用語，保守估計不稱為 P90 或百分位數 | SDOC-AC2、AC5 | 文件部分完成；**本 record 不記 AB-4 為 PASS** |
| AB-10 | 文件中 NFR2、NFR4、NFR5 的陳述 | SDOC-AC5、AC6；§9.7、README 的隱私與模擬標示 | 文件部分完成；不接受真實資料的外送或介面上的實際效果；**不記為 PASS** |
| AB-1 | README 中依指令重現示範流程的步驟 | SDOC-AC3 | 步驟存在並實際跑過；示範入口是合成資料與腳本化的 Planner，不是 ①～⑧ 的實際執行。**AB-1 BLOCKED，不記為 PASS** |
| AB-13 | 本 Spec 的 pytest、SIA closure、DA phase acceptance、`git ls-files` 的私有資料檢查 | SIA 第 7 節的兩輪 pytest；第 3.3、3.4 節；本 record | 本 Spec 的部分自本 record 起完成；release gate 的其餘部分（全部 Spec 與合併前的檢查）不在本 record |

不分配：AB-2、AB-3、AB-5、AB-6、AB-7、AB-8、AB-9、AB-11；本 Spec 只描述它們的現況，沒有改變其分配或狀態。

**全 boundary 的涵蓋核對未到期。** SPEC-DOC 不是 OC-1 最後一份未結 Spec：G-SRC、G-KB、G-RREQ、G-ING、W-APP-CONF、G-E2、W-TGPX-TURN、W-DOC-FINAL 等都還沒有 derive，W-PLN-LIVE、W-VAL-R3、W-CON-WX、W-PLN-KB 是 BLOCKED。依治理 §4.7，全部 derived Specs 的分配涵蓋核對由同一 OC-1 最後一份未結 Spec 的 SIA 進行；本 record 不作這項核對，也不宣稱 OC-1 的 acceptance boundary 已被涵蓋。

## 5. 不宣稱的事項

- **AB-12、AB-1 不是 PASS**；AB-4、AB-10、AB-13 也不因本 record 記為 PASS（第 4 節）。
- **OC-1**：不宣稱任何 completion 或 acceptance；OC-1 未完成。
- **E1 Lite**：程式與分析計畫已凍結（`FM-20261120-01`）是既有紀錄的事實；正式執行 **NOT RUN**，本 record 不宣稱任何結果，也不改變凍結狀態。
- **E2**：尚未實作，**NOT RUN**；本 record 不宣稱任何結果。
- **產品**：正式入口 `app/main.py` 不能規劃；示範入口的畫面不是實際執行，也不是 LLM 的實際表現（SPEC-APP A-6）。真實 API、真實資料、產品中的真實路線請求都是 NOT RUN、BLOCKED 或 NOT VERIFIED，如 `DESIGN.md` §9.7。
- **技術檢查**（C1～C4、C4b、C3 的 LLM 半部、凍結前的 G-REG 與 AQ-1）只依既有紀錄轉錄，不是 E1 Lite／E2 的結果；C3 整體不是 PASS。
- **文件的顯示**：Mermaid 與 Markdown 錨點在 GitHub 上的實際顯示、README 兩個外部連結的可用性、課程架構圖 ①～⑩ 的原圖視覺核對，都是 NOT VERIFIED（第 7 節）。
- **Release**：本 record 不是 release authorization；push、PR 與合併進 `main` 由 acceptor 進行（RB-1）。

## 6. 交接的 tracked items

下列都**不是已完成的項目**，也不是 SDOC-AC 的未完成部分。「Required authority」欄寫的是推進該項所需的權限。

| ID | 內容 | 來源 | Owner | Required authority |
| --- | --- | --- | --- | --- |
| **Q-ACC-DOC-1** | root `CLAUDE.md` 的 Commands 一節是否加入示範入口與正式入口的啟動指令；**不擋任何工作**，不回覆時維持現狀 | `derivation-spec-doc.md` §10 | acceptor | **acceptor**（RB-5） |
| **NV-DOC-EXT** | `README.md` 兩個外部連結（Proposal 簡報影片的 YouTube、`yotsubamomo/aiot-classwork` 的 GitHub）的可用性與內容 NOT VERIFIED；只供知悉，不擋任何工作 | `decision-20261127-issue46-qda.md` 第 5 節；CL-DOC-7 | acceptor | **acceptor**（push 或發布時自行確認；RB-1、RB-2） |
| **W-TGPX-TURN** | B2「折返位置先由 CLI 支援」的規劃入口，尚未實作；依賴 W-APP-CONF 的元件提供者；承接 FI-6 的目標 GPX 讀取條件 | `decision-20261127-issue45-qda.md` 第 3 節 | DA（derivation，與 W-APP-CONF 一起或之後） | DA；改變 B2 或以真實檔案核對時 **acceptor**（RB-7） |
| **TI-DOC-CODE-1** | 程式中過時的模組說明與註解：`src/moto_copilot/__init__.py` 第 3 行、`routes/__init__.py` 第 1 行（F-SIA-RTE-02）、`routes/coverage.py` 第 53～55 行（TI-RTE-26-1）、`app/mtc_app/page.py` 第 14～15 行與追問元件 key（TI-APP-PAGEDOC-1）、`validator/rule5.py` 的 L8、L9（R-32-DOC-3 的程式部分） | `decision-20261126-issue43-qda.md` 第 3 節 | DA；下一個獲准修改該檔的 work item | DA（derivation）；提前的單點修正需要 **acceptor** 的直接指示 |
| **TI-DOC-SPEC-1** | SPEC-001、SPEC-RESOLUTION-001 與 `docs/ticket/` 的文字同步（RV-1、RV-2、RV-5、RV-6～RV-14、TI-PLN-DOC-1、TI-RTE-DOC-1、TI-RTE-DOC-2 的 SPEC-001 部分）；修改時依 #28 C-5、#29 C-7（`tests/test_plan_con1.py` 逐字讀取 SPEC-001，改到已接受的文字先由 DA 修訂 Spec，並重跑完整 pytest） | `derivation-spec-doc.md` §12 | DA | DA（derivation）；改到 reserved 或 acceptor 已確認的文字時 **acceptor** |
| **W-DOC-FINAL** | 之後的工作完成時的文件再同步；Conclusion 的 Contributions；E1 Lite 與 E2 的結果與報告寫法（AR-22-5、CL-E1-9）；AB-12 的最後 PASS 判定所需的實際執行證據 | `derivation-spec-doc.md` §7、§12 | DA（在那些工作之後 derive） | DA；E1 Lite、E2 的正式執行與保留行程：**acceptor**（OC-1 §4.2、RB-7、RB-4） |
| **#44 C-1（課程圖與 Mermaid 的顯示證據）** | `DESIGN.md` §3.1 的 Mermaid flowchart 與各 Mermaid 區塊在 GitHub 上的實際顯示 NOT VERIFIED；課程架構圖（`docs/requirement/期未計劃-架構圖建議.png`，本機、未追蹤）中 ①～⑩ 的原圖視覺核對只有 DOC-2 Executor 的紀錄，#44 R1 與 SIA 都沒有親見 | `docs/governance/records/worklog/issue-44.md` C-1；SIA 第 10.1、10.2 節 | Orchestrator（追蹤） | **acceptor**（push 後在 GitHub 上檢視顯示、或提供原圖的檢視證據）；需要另一個 work item 時由 DA 決定 |
| GitHub Markdown 錨點的實際生成 | README 與 `DESIGN.md` 以文字的章節編號指向，沒有使用未核對的錨點；錨點的實際生成 NOT VERIFIED | #43 C-5、#44 C-6、#45 C-3；R-43-DOC4-3 | Orchestrator（追蹤） | DA（之後若要加錨點連結）；acceptor 提供顯示證據 |
| #46 C-2：smoke `--self-test` | 依 HR-8 沒有執行，`DESIGN.md` §10 標 NOT RUN，README 沒有列入 | #46 worklog；SIA 第 10.1 節 | Orchestrator（知悉） | 之後要列入 README 時，由獲准執行 `experiments/` 腳本的 work item 先實際跑過 |
| NV-PY | evidence 只在 Windows、Git Bash、Python 3.11.2 上取得；文件已如此寫明（HR-1） | 各 phase acceptance；SPEC-DOC HR-1 | Orchestrator 追蹤 | DA（平台驗證的 work item）；需要變更環境權限時 acceptor |
| **SPEC-DOC 產物的變更控管**（重述既有規則） | `README.md` 與 `DESIGN.md` 自本 record 起是已 phase-accepted 的文件基線。之後修改它們的工作，須由 DA 在某份 derivation 內 derive（W-DOC-FINAL 或另一份），並經該工作的 audit；ST-\*、WD-\*、AF-\*、DD-DOC-4 的保留規則與 CL-DOC-1～7 持續有效 | 本 record；治理 §3.8、§5.3 | DA；Orchestrator 不派未經 derive 的文件修改 | DA；改變 OC-1 語義則 acceptor |

先前各 Spec 交給 G-DOC 的 tracked items 的最終位置，見 SIA 第 9.1 節與 `derivation-spec-doc.md` §9；判為「延後」者都已併入上表的 TI-DOC-SPEC-1、TI-DOC-CODE-1、W-DOC-FINAL 或 G-E2。

## 7. BLOCKED、NOT VERIFIED、NOT RUN

| ID | 事項 | 狀態 | Required authority |
| --- | --- | --- | --- |
| §9.7 的未完成項目 | W-PLN-LIVE、W-VAL-R3、W-CON-WX、G-SRC、G-KB／W-PLN-KB、W-PLN-RREQ、G-ING、W-APP-CONF、W-TGPX-TURN、AB-1 的實際執行 | BLOCKED／尚未實作，如 `DESIGN.md` §9.7 | 如 SPEC-APP phase acceptance §6 第二表與本 record 第 6 節 |
| NR-DOC-EXP | 正式 E1 Lite、E2 | **NOT RUN** | **acceptor**（正式實驗只在使用者指示下執行） |
| NR-DOC-LIVE | 真實 LLM 呼叫、產品中的真實路線請求、C3 的氣象署半部 | **NOT RUN**／BLOCKED | **acceptor**（RB-3、RB-4）；之後 DA |
| NV-DOC-RENDER | Mermaid 與 Markdown 錨點在 GitHub 上的實際顯示 | **NOT VERIFIED** | acceptor（顯示證據）；DA |
| NV-DOC-FIG | 課程架構圖 ①～⑩ 的原圖視覺核對（#44 C-1） | **NOT VERIFIED by Reviewer／DA** | acceptor |
| NV-DOC-EXT | README 兩個外部連結的可用性與內容 | **NOT VERIFIED** | acceptor（只供知悉） |
| NV-DOC-PRIV | 真實 GPX、保留行程、私有彙總（C1、C2、G-REG、AQ-1）的原始重現；真實資料上的隱私效果 | **NOT VERIFIED** | **acceptor**（RB-7） |
| NV-DOC-INSTALL | DOC-4 的全新 checkout、全新 `.venv` 與 PyPI 安裝只由 #46 Executor 在 HR-10 執行並記錄；SIA 與本 DA 沒有重做 pip 安裝（不需要也未授權連網） | Executor 的紀錄完整，經 R1 與 SIA 核對；本 DA 沒有重新觀察 | Orchestrator（保管原 evidence） |
| NV-PY | 其他作業系統與 Python 版本 | **NOT RUN** | 見第 6 節 |
| NV-ISSUE-DOC | GitHub 上 Issues #43～#46 的現況 | **NOT VERIFIED by this DA**（沒有呼叫 GitHub） | Orchestrator |

## 8. 對 E1 Lite 與 FM-6 的影響

- 本 Spec 不修改 FM-6 的 16 個檔、分析計畫與 `experiments/freeze/`（第 3.3 節；SIA 第 6 節以規則 T 的參考雜湊核對 16／16 相同）。`FM-20261120-01` 不受影響。
- 文件對 E1 的陳述只轉錄 W-FREEZE worklog 與凍結清單的既有事實，沒有任何 E1 Lite 的結果。

## 9. 是否改變 accepted 語義、boundary、authority、escalation

**是否改變 accepted 語義：否。**
- 本 record 只依既有 evidence 判定 SPEC-DOC 的 phase acceptance。沒有修改 OC-1 的 intent、scope、constraints 或 acceptance semantics，也沒有修改 SPEC-DOC 的 AC、invariant、gate 或 CL-DOC-1～7。
- 文件的修改沒有改變需求、Must／Should／Won't、規則定義、算式、Algorithm 1、架構圖或 acceptor 已確認的文字（DD-DOC-4；SIA 第 6 節）。README 刪除 P50／P90、Google Maps 比較與多 Agent 的說法，是使文件符合已接受的 Scope Reduction。
- 沒有新增 Must 或 Should，沒有恢復 Scope Reduction，沒有豁免任何 audit 或 gate，沒有 defer 任何 blocking finding，沒有改變高風險類別或 assurance 要求。各 Ticket 的類別標示維持：DOC-1 H-3、H-2；DOC-2 H-3；DOC-3 H-3、H-2；DOC-4 H-3、H-2、H-1。

**Boundary：在 OC-1 boundary 內。** SPEC-DOC 的範圍是 OC-1 §2.1 第 6 項；SIA 第 3 節範圍 5 判定 traceability 與 boundary 符合。

**需要 acceptor：**
- phase acceptance 本身不需要（治理 §2.1、§3.8 屬 DA）。
- 既有的 Q-ACC-DOC-1（不擋任何工作）維持；NV-DOC-EXT 與 #44 C-1 的顯示證據只供知悉。
- 之後路徑需要的 acceptor 動作見第 6、7 節：支出（RB-4）、憑證（RB-3）、詞彙表（A-4）、私有資料（RB-7）、正式實驗（OC-1 §4.2）、push 與合併（RB-1）、發布（RB-2）。本 record 不代行其中任何一項。

**Escalation：沒有。**
- E-DA/D1 不成立。唯一後果實質不同的選擇是「無條件接受」或「附條件接受」：SDOC-AC1～AC8 都有 evidence，未結項目全部是 §8.2 明列的不涵蓋範圍或本 Spec 以外的工作，沒有一項是 gate 的弱點（與 SPEC-APP 的 PA-APP-C1、C2 不同），所以由這些 evidence 裁決為無條件接受。
- E-DA/D2 不成立：本 DA 對「SPEC-DOC 能否 phase-accept」沒有先前的決定；CL-DOC-1～7 沒有被 FA ruling 推翻或被 Reviewer finding 爭議，SIA 判 R-43-SIA-1～R-46-SIA-1 都是 PASS。

## 10. 狀態（分開陳述，治理 §3.8）

- **SPEC-DOC phase acceptance**：**接受**（本 record；沒有附加條件）。orch-default §7 P10 的兩個條件（SIA closure、DA phase acceptance record 引用之）自本 record 起都存在。
- **SPEC-DOC 的 Spec completion**：Spec 層級的 completion predicates 由 Orchestrator 依 record 核對；本 record 不代為宣告 run 的狀態更新。
- **G-DOC**：SPEC-DOC 分配的文件同步（截至 code baseline `9cc4773`）完成；W-DOC-FINAL 未開始，所以 **G-DOC 整體與 AB-12 都不是完成**。
- **AB-1、AB-4、AB-10、AB-12、AB-13**：本 record 不記為 PASS。**AB-5、AB-9**：BLOCKED。
- **E1 Lite、E2**：**NOT RUN**。
- **Run completion**（`run-20261126-oc1-run6`）：本 record 不宣告；由 Orchestrator 依 terminus 判定。
- **OC-1 completion**：**未完成**。
- **Release authorization**：沒有。

## 11. 給 acceptor 的下一階段建議（不是授權，也不是裁決）

OC-1 中不需要 acceptor 授權就能由 Agents 推進的實作 Spec 已全部 phase-accepted；剩下的工作幾乎都卡在 acceptor 保留的決定上。依完成期限（OC-1 §5：先定 2026-12-20）與 12/5 的凍結（`DESIGN.md` §9.3），建議 acceptor 依序考慮：

1. **E2 的範圍與支出（最急）。** AB-11 要求 E2 的程式、題庫、Oracle、凍結清單在凍結日有 commit；G-E2 還沒有 derive。E2 的 derivation 本身不需要支出，但 Pilot 與正式執行需要 RB-4 的額度（D-5）。建議先指示 DA derive G-E2（只到程式與凍結，不含正式執行），並決定 Pilot 與正式 E2 的支出上限。
2. **Planner 的真實呼叫（W-PLN-LIVE）。** AB-1、AB-9 的實際執行都需要它（OC-1 §9.1 C-1）。需要 acceptor 決定開發與 Demo 的 API 額度（RB-4）。
3. **詞彙表的公路與地標（A-4）**，以及**氣象署授權碼（RB-3）**。前者解鎖 G-KB、W-PLN-RREQ、W-PLN-KB；後者解鎖 W-VAL-R3、W-CON-WX 與 G-SRC 的暮光終，也是 AB-5 的前提。
4. **G-ING 中保留行程與被排除行程的處理（RB-7）**，之後才能 derive 歷史 GPX 的上傳與 Profile 更新（AB-3、AB-8 的剩餘部分）。
5. **不擋任何工作、可隨時處理的事項**：Q-ACC-DOC-1（`CLAUDE.md` 的 Commands）；push 前檢視 README 的外部連結與 Mermaid 的顯示（NV-DOC-EXT、#44 C-1）；是否授權 push 與合併本 run 的分支（RB-1）。

在上述決定之前，Agents 仍可由 DA derive 不需要 acceptor 授權的部分（例如 G-SRC 中路況情境檔與加油站快照格式、G-E2 的程式與題庫格式、W-APP-CONF 與 W-TGPX-TURN 的設計），但它們的實際執行與正式入口能規劃，仍要等上面的決定。

## 12. 受影響的 work items 與 evidence

- run record §5 frontier 的 SIA → phase acceptance 列、事件 40～41：本 record 是其 phase acceptance。
- 之後 derive 的 W-DOC-FINAL：承接第 6 節的 W-DOC-FINAL、TI-DOC-SPEC-1 與「SPEC-DOC 產物的變更控管」。
- 之後 derive 的 W-APP-CONF、W-TGPX-TURN：承接 W-TGPX-TURN、TI-APP-CONF-1；修改 `app/` 或 `src/` 的檔案時一併承接 TI-DOC-CODE-1 中對應的項目。
- push 前（Orchestrator 與 acceptor）：NV-DOC-EXT、#44 C-1、Q-ACC-DOC-1。
- **Completion report（交 acceptor）**：第 6、7 節中 required authority 含 acceptor 的各項；第 11 節的建議。

## 13. 執行紀錄

讀過：`docs/governance/records/audit/spec-SPEC-DOC-c1-r1.md` 全文（附錄 A 只讀結構）；四份 Ticket R1 records（本 DA 在先前的 QDA 中讀過全文，本次核對其雜湊）；run record 第 6 節事件 34～41 與第 8.1 節；`derivation-spec-doc.md` 全文（本 DA 所寫，含 §14）；本 DA 的四份 QDA records；`decision-20261126-spec-app-phase-acceptance.md`（格式與第 6 節）；OC-1 全文；Bindings m7 的相關節。

執行：`git log --oneline -8`（HEAD `0962c33`）；`git status --short`；`git show HEAD:<path> | sha256sum`（SIA record、`derivation-spec-doc.md`、四份 QDA records、`DESIGN.md`、`README.md`）；第 3.3 節的兩個 `git diff --quiet` 與 `git ls-files` 計數；第 3.4 節的完整 pytest。限定在 `docs/governance/records/` 的搜尋。

沒有讀取、列出或搜尋 `data/`（含 `data/private/`），沒有對任何名為 `data` 或 `.env` 的路徑執行 `ls`、`test`、`find`、`cat` 或類似指令，沒有讀 `.env`、任何 GPX、保留行程或憑證，沒有執行 `experiments/` 下任何腳本；沒有呼叫 GitHub，沒有網路、API 或 LLM 請求，沒有任何支出；沒有修改程式、測試、`DESIGN.md`、`README.md`、Issues、run record 或其他 records；沒有派工任何 subagent。只 stage 本 record，在 topic branch 作本機 commit（SA-1），不 push。

Decision: SPEC-DOC v1 phase acceptance — ACCEPT（無附加條件；引用 SIA closure `audit/spec-SPEC-DOC-c1-r1.md`，subject `bd90a41`，Codex，`Verdict: PASS`，SHA-256 `15e0a27c…56c2`）。SDOC-AC1～AC8 PASS（文件與 mock-only 的範圍）；AB-12、AB-1 不是 PASS，AB-4、AB-10、AB-13 不因本 record 記為 PASS；OC-1、E1 Lite、E2 不作宣稱；Q-ACC-DOC-1（acceptor，不擋）、NV-DOC-EXT（acceptor 知悉）、W-TGPX-TURN、TI-DOC-CODE-1、TI-DOC-SPEC-1、W-DOC-FINAL（DA）、#44 C-1（acceptor 顯示證據）都有 owner；FM-6 與 E1 無影響；全 boundary 核對未到期；不改變 accepted 語義；在 OC-1 boundary 內；沒有 escalation；不是 release authorization。
