# Issue #43 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1 → SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`，`055246d`；§4、§5、§6.0、§6.1、§7、§8、§9）→ Issue #43（DOC-1） |
| Subject BASE | `0ccae48cbc4e8c3bed50a9cb88ff6a2e1851226f` |
| Subject HEAD | `b1249e906872b32f145c53662b48c06dcbd8d9fd`，implementation commit；detached worktree |
| 實際 checkout HEAD | `e6aaae2c3781a4f4c9adcdd55a32befda3cdae8b`；相對受審 HEAD 只改 Run 6 record，產品 subject 不變 |
| 程式基線 | `9cc4773b9e436f997ec2006cf8c9bd9c033d36cc` |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | `primary_reviewer`；Codex；2026-11-26 |
| 高風險類別 | H-3、H-2；依 `decision-20261117-high-risk-categories.md` §5 核對 |
| Issue 來源 | 本次 pack 的逐字內文與 Run 6 §4 的 SHA-256 `d03eaa13b6f39e6e718a01443f3612e0c5d5775e2c93d85be13a38b521f0f45c`；沒有呼叫 GitHub |

## 1. Assurance 與 independence

| Assurance | 本次證據與限制 |
| --- | --- |
| (a) Independent context | 本次是 fresh Codex thread，沒有 Executor 的對話或推理。自行讀原檔、Git blobs、diff、契約與紀錄；worklog 的結論只當待驗證主張。沒有派 subagent。 |
| (a) Verifiable binding | `project-bindings.md` 實際是 m7；§3.3 仍在 2026-11-30 前沿用 m3 O-6 的 Codex 機制。已讀 `7bc8a5a:docs/governance/project-bindings.md` §3.3 與 `binding-verification.md` 的 qualification 紀錄。Run 6 §6 事件 7 記載 R1 dispatch，預期 `gpt-6.1-sol`／`high`。**本次 re-dispatch 的完整 binding NOT VERIFIED by this reviewer，pending dispatcher**：依派工補充，dispatcher 在 return 後核對全部 turn_context、存取紀錄、record hash，再把本次事件寫進同一 Run 6 record。本 reviewer 不讀 worktree 外 rollout，事件 7 也不被當作本次已核對完成的證明。 |
| (a) Autonomous access | 在本 worktree 自行讀取必要的 tracked files、Git 歷史、基線程式與測試，執行兩輪完整 pytest。Pack 是入口，沒有以 Executor 選取的證據代替原始材料。沒有存取私有資料或憑證。 |
| (a) Self-written record | 本檔由 reviewer 自行以 apply_patch 寫入指定位置；不修改其他檔、不 stage、不 commit。dispatcher 應原樣保存並核對 hash。 |
| (b) 實際 models 與 diversity | Executor：Run 6 §6 事件 6（`e6aaae2`）記載 agent `a27a070d484b5b6e5`，全程 (`claude-opus-5-5`, `high`) 282 則，dispatcher 判符合。Primary：本次為 Codex；精確 model／effort 的全程 binding 由 dispatcher 待查，不能把預期 mapping 當成實測。**no model diversity claim（不主張 model diversity）**，Bindings 亦未宣告 diversity 關係。 |

本檔的內容 verdict 不代替尚待 dispatcher 完成的 binding verification、orch-default P6、P8 或 Spec-level P10，也不接受任何 AB 或 OC-1。

## 2. Finding

### F43-R1-01 — worklog 的 diff hunk 計數不符

- Severity：**Low / non-blocking**（H-3，驗證敘述的精確性）。
- 證據：`docs/governance/records/worklog/issue-43.md:34` 寫「`git diff -U0 0ccae48 -- DESIGN.md` 的 60 個 hunk」。在固定 subject 自行執行 `git diff -U0 0ccae48..b1249e9 -- DESIGN.md`，以 `^@@ ` 計數為 **54**；`0ccae48..HEAD` 同為 54。變更表的 68 項是不同的分類單位，不等於 diff hunks。
- 依據：SPEC-DOC E-3、E-5 與 H-3。這個數字不影響範圍判斷：54 個 hunks 都在 DOC-1 分配範圍，保留區塊的獨立雜湊核對亦成立，故不列 blocking。
- Required fix／disposition：**下次獲授權更新此 worklog 時附加更正為 54，或說明可重現的不同計數定義**；不改寫既有歷史證據。不延長本 audit cycle。Owner：DOC-1 Executor；Orchestrator 傳遞。

**Blocking findings：0。** 契約內部的兩個適用性問題列為下文 RS43-01、RS43-02，不以 reviewer 自創 requirement 作 implementation finding。

## 3. Scope、原始材料與實際執行的檢查

已讀 root `CLAUDE.md`、reviewer definition、Bindings（含 O-6／O-7 時點與 §5、§7）、治理 §2.3、§3.8、§4.1–§4.7、impl-default §6–§7、orch-default §6–§8。契約方面讀 OC-1、SPEC-DOC 的 boundary／全部 DA 決定與 DOC-1 AC／tracked-item dispositions，以及課程 `requirements_proposal.txt` 的架構與交付要求。沒有從 Proposal 恢復已接受的 Scope Reduction，也沒有新增 Must。

現況來源包括九份 `decision-*-phase-acceptance.md` 的接受結論、AB／狀態／未完成部分，相關 `derivation-spec-*.md`，各 `run-*.md` §8 的適用完成紀錄，R1 c131／c141／qalt1／c151／c161、PD-5、UI Delta Gate、E1 freeze preparation §1.2、W-FREEZE §9／§11、C3 §9／§11，以及 APP EOL decision §7。只讀追蹤中的 Freeze Manifest 與 C3 結果 JSON；沒有執行 experiments 腳本。

| 實際 command／檢查 | 結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 0ccae48 b1249e9 9cc4773 HEAD`；`git status --short` | SHAs 如檔首；開始時 worktree 乾淨。 |
| `git log --oneline -15`；`git log --format='%h %s' --name-only 0ccae48..HEAD` | `01194a3` 與 `e6aaae2` 只改 Run 6 record；`b1249e9` 只改 DESIGN.md 與本票 worklog。 |
| `git diff 0ccae48..b1249e9 -- DESIGN.md`；`git diff -U0 0ccae48..HEAD -- DESIGN.md` | 逐處檢閱，54 個 U0 hunks；檔首、§2.3、§4.1／4.2、§5、§6、§7、§9 分配範圍、Change Log 新列。 |
| `git diff --name-only 0ccae48..HEAD` | 只有 DESIGN.md、issue-43 worklog、Run 6 record。README.md 未改。 |
| `git diff --exit-code 9cc4773..HEAD -- src app tests experiments pyproject.toml .streamlit` | exit 0，無差異。FM-6、分析計畫與凍結清單未改。 |
| `git diff --check 0ccae48..b1249e9` | exit 0。 |
| PATH 的 `python`：檢查 `sys.executable` 是否在 cwd 內 | True；Python 3.11.2。未以其他 checkout 的 Python 執行；沒有覆寫 PYTEST_DEBUG_TEMPROOT。 |
| **`python -m pytest -q`** | exit 0；**`10542 passed in 286.24s (0:04:46)`**。 |
| **`python -m pytest -q -rxX`** | exit 0；**`10542 passed in 265.33s (0:04:25)`**；沒有 skipped、xfail、xpass 摘要。 |
| `git grep -n -i -E 'xfail\|skip' -- tests`（實際 alternation 為 `xfail|skip`）及逐一 AST 掃描所有 tracked tests/*.py | 沒有 xfail；skip 的命中是一般變數、型別清單、測試名稱與註解。AST 的 skip、skipif、xfail、skipIf、skipUnless、expectedFailure attributes 為空，沒有停用測試的 marker。 |
| `git grep -n -E 'DESIGN\.md|README\.md' HEAD -- tests src app` | 逐項看命中。沒有測試讀取兩份 root 文件內容；`UI_DESIGN.md` 是另一份文件，E1 analysis-plan 測試比對的是引用文字，freeze 測試的 README.md 是合成 repo 的拒絕路徑（`tests/test_e1_freeze.py:464`）。其餘為 docstrings／註解。 |
| `git ls-tree -r --name-only 9cc4773 -- src app experiments tests` | 151 個 tracked files。逐列核對位置；kb/ 與 experiments/e2/ 各 0 個檔，文件標「尚未建立」。 |
| `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit' '*.key'`（只取計數） | 0。沒有列出或探測私有路徑。 |
| `git grep -n -E 'P90|P50|百分位|分位數|警特報|Google|已驗證|驗證過|只留在|不離開本機|只在記憶體|不寫入磁碟|多個 Agent|PASS|完成' -- DESIGN.md README.md` | exit 0，144 個命中行、194 個詞次。以記憶體中的 Counter 對 worklog 附錄逐詞逐行核對：194 對 194，missing／extra 均空。分類語義與 README 殘餘見 RS43-02。 |
| `git diff -U0 0ccae48..b1249e9 -- DESIGN.md docs/governance/records/worklog/issue-43.md` 的新增行掃描 | 成對四位以上小數座標 0、實際使用者絕對路徑 0、具體私有資料子路徑 0、金鑰值樣式 0；掃描規則的字面提及不是外洩值。 |
| 記憶體 Python：直接 `git show <rev>:<path>`、hashlib、difflib、AST、regex；不 import 產品 modules | 完成下列 SHA-256、狀態 inventory、欄位／匯入／來源核對；未建立任何 client 或授權物件。 |

過程中有讀取工具的輸出編碼、regex 與區塊邊界擷取失敗；修正後重跑。沒有把失敗的 probe 記為通過，也沒有因此修改 tracked files 或另建腳本。

## 4. DOC-1 AC 的逐項判定

| AC | 獨立核對與判定 |
| --- | --- |
| (1) 狀態清單 | 對 BASE 的 DOC-1 區段重新找指定關鍵字；55 個命中行都在 worklog §7 的逐行／範圍清單內，missing 0。另讀沒有指定關鍵字的改句及新增 §9.7。歷史狀態、未確認文字、未實作能力沒有被當作已接受／已執行；ST 範圍見下表。符合可執行範圍；C-1 的契約衝突另 route。 |
| (2) 檔首 | DESIGN.md:3–10 先寫日期／9cc4773、合成測試範圍、兩入口差異、BLOCKED／NOT RUN／未實作並引用 §9.7。沒有正面的 AB 或 OC-1 PASS；舊三段逐字保留且標歷史。C-6 的共同括號限制整串能力，符合 ST-1。 |
| (3) §9.1 | 18 列逐列對基線清單、程式與紀錄；下表列明。原有 15 個範圍欄位 byte-identical，新 3 列均「—」，沒有新增 Must／Should。plan、planner 主程式、兩入口／示範後端／UI-0、freeze_manifest.py、freeze／e1_prep 都有。技術選擇符合 pyproject；PD-5 正確；預算只附加 C3 估計，原條文不變。 |
| (4) §9.2 | 全部列均檢視；實際 imports 由 9cc4773 AST 讀取，不執行產品。app 的 DD-APP-3／CL-APP-1／CL-APP-11、兩入口與示範後端分界相符；其他改列有基線依據。未改的列是資料輸入依賴，不誤當 import 清單。 |
| (5) §9.7 | 第一表 28 列涵蓋 SPEC-DOC §4.1 全部項目，另含 Profile 檔、詞彙表檔、正式入口設定；第二表 13 列涵蓋 DD-DOC-5 必列項，且有缺項／owner／FR、NFR。逐列狀態有來源，見下表。 |
| (6) tracked items | TI-APP-DOC-1、TI-PLN-DOC-1、TI-RTE-DOC-1；RV-3／4／6–14；TI-C14-5／TI-C15-1／TI-C16-2 的 DESIGN 部分；C-8-2／4、C-9-4、C-10-6、C-11-4；RV-E1 的 DOC-1 部分；E1 公開重現範圍、C3、PD-5、WD-2／6，均對照 worklog §6.2 與 diff。對應位置為 §5、§6.1／6.2、§9.1／9.2／9.7。**RV-6 的 §9.3 句未改，不能宣稱整項 RV-6 已結束**（RS43-01）。SPEC-001、FrozenEntry／G-E2、程式 docstrings 的延後處置沒有被寫成已完成。 |
| (7) WD-2 | DESIGN.md:282 改成「不進版控，也不送到第三方」，維持 NFR2；沒有「只留本機」或等義新宣稱。 |
| (8) DD-DOC-4 | SHA-256 結果見 §7。規則定義、FR、公式、Algorithm、架構圖、歷史 Change Log 與排除章節皆保留；derived 細節以補句及紀錄引用加入。 |
| (9) E-1～E-8 | E-1 兩輪 reviewer 全套測試通過、worklog 有 Executor 摘要；E-2 AC 表與 E-3 變更／來源表存在且已獨立核對（hunk 計數有 F43-R1-01）；E-5 範圍與 hashes 成立；E-6 私有資料掃描成立；E-7 H-3／H-2 已核對；E-8 本 review 無網路／API／支出。E-4 無漏列命中，但 README 四筆仍未修，**不把整體 E-4 的處置要求逕記為已滿足**；其與禁止修改 README 的張力交 DA（RS43-02）。 |

## 5. 改動狀態的 claim-to-source 核對

本節來源皆直接讀原檔或 9cc4773 blobs；不是引用 Executor 判定作證。下文 `decisions/`、`worklog/` 都在 `docs/governance/records/`；程式路徑相對 repo。日期／phase-acceptance 以九份對應 record 的結論與狀態節核對；既有 record 的舊狀態不覆蓋後來記錄。

| DESIGN.md 位置／變更 | 獨立來源與結論 |
| --- | --- |
| 5–7、93、201、203、205、209（模組能力、入口、LLM／規則 3 殘餘） | B1／R1／CON／VAL／PLN／APP phase acceptance；`ingest/segments.py:209`、`pace/table.py:194`、`planner/run.py:580`、`profile.py:189`／241、`guard.py:180`、`breaks.py:123`／287、`validator/rule3.py:54`。已有程式限合成與 scripted transport；資料取得、正式解析、KB、真實 LLM 沒有被寫成已執行。ProductBackend 的 readiness 固定缺全部元件（`app/mtc_app/backend.py:235` 起）；app/main.py 與 demo.py 的程式相符。 |
| 282–297、307–320（資料、停等、上傳、投影、AQ-2） | WD-2／NFR2；B1 #9／#10；RTE FP-2～FP-7（`derivation-spec-rte.md:99` 起），`routes/checkpoints.py:450`／460；freeze preparation §0 AQ-2。分清計算能力與資料取得；上傳去重未作、鄉鎮 BLOCKED，200 m 未以真實資料驗證。 |
| 326、426、436–439（v0.3、ID、turnaround／checkpoints／breaks） | B1／R1／RTE／PLN phase acceptance；`contracts/validate.py:187`／209（不變條件 4、5）、schemas 的 ID patterns；c131 CL-R1-13；fixture 的 pace_version 為 user-01。RTE checkpoint 產生與 PLN 指定休息有獨立實作，沒有沿用 c131 當時 routes 尚為 Spike 的舊狀態。 |
| 361、701（公開資料的重現範圍） | freeze preparation G-11、W-FREEZE §9／11、tracked Manifest 的 derived_segments 引用。依 acceptor 決定未納入公開衍生表；只記版控外可重現，未聲稱公開 repo 可重現真實數字。私有檔存在性／內容未讀。 |
| 441（target_gpx 不新增欄位） | `derivation-spec-r1.md:55` DD-R1-1；`routing/target_gpx.py:138` 確實以內容 hash、trip_type、實際 turnaround 生成 RG ID。 |
| 443、445、458、461（重分類、快照與路線規則） | RTE RTE-4／RI-1～3，`routes/rebuild.py:240`／259；R1 R1-2，snapshot／store；c161 CL-R1-26，`routing/source.py:237` 從 tileset_last_modified 取 +08:00 日期，取不到為 None。coverage.py 與 breaks.py 的能力均有 phase acceptance。 |
| 465、467、468、473（clarifications） | c141 RV-8／9、qalt1 RV-10、c151 RV-11、c161 RV-12；`canonical.py:44` 向零取位；store 選取失敗停止；target_gpx.py:157／171 half-up、270 取最近可用點而不內插；adoption 的警告路徑。只補 derived 細節，未把啟發式說成已驗證。 |
| 483、571、609（配速格式與實作） | B1 CL-B1-4、issue10 pace-contract；`pace/table.py:100`／117／126／144／178／194／351；ingest 固定 category_scheme。定義／公式保留；v0.3 停等、餘裕、版本已有合成測試。真實正式 E1 NOT RUN。 |
| 629–633（停等、修正、G-REG、research-01） | W-FREEZE §9.2／9.3：16 counted folds、-3.7%、±10%、PASS；§11 仍稱非 E1 Lite 結果。DESIGN 明標「凍結前的技術檢查，不是 E1 Lite 的結果」。ingest 假停留修正由 #9 與程式的 false-stop 分類支持；research-01 與 Manifest 相符。沒有新計算私有數字。 |
| 665、676、695、703（E1 凍結、計畫、角色核對、AQ-1） | Manifest ID FM-20261120-01、plan_id E1-AP-v1、landmarks null、code.files 16；ANALYSIS_PLAN 檔首；freeze preparation AQ-1／2／3；W-FREEZE §9 的實際步驟與 §11 結案。角色核對通過與 AQ-1 僅描述有紀錄；不是保留行程解封／正式 E1 結果。 |
| 716、835（E2、KB／詞彙表／citations） | 基線無 e2/、kb/；PLN derivation §5 W-PLN-KB／RREQ、APP phase acceptance §6；PlaceVocabulary 只是型別。NOT RUN、尚未實作／BLOCKED 正確；沒有新增來源或假結果。 |
| 942、944、980（環境、PD-5、C3、預算） | pyproject.toml 的依賴、NV-PY；PD-5 record §1／2；C3 worklog §9.3／11.2 與結果 JSON：Sonnet 達門檻、Haiku P1 8/9、Opus 未測，估計合計 0.257251。保留「估計，不是帳單」、C3 整體不是 PASS、無開發／Demo／E2 額度。pandas 未被程式使用。 |
| 1005、1064、1092、1112、1116、1154、1328 | §9.3／9.4 只加指向說明；SPEC-001 檔首仍 Draft v0.2；Issues 由 phase records 與 Run 6 §4 支持，沒有查 GitHub 狀態；UI Delta Gate record §2 的 acceptor 原文支持 PASS／ACCEPTED；APP 只描述 mock／不能規劃。交付與 Contributions 沒有冒稱完成。Change Log 新列忠實描述 diff，舊列未改。 |

### 5.1 §9.1：每列位置與狀態

| 列（HEAD 行） | 獨立核對 |
| --- | --- |
| ingest（919） | gpx、segments、geometry、__main__ 都在基線。CLI:187–244 先用清單選 pace，再開啟所選檔；停等已實作，上傳合併去重未作。 |
| routing（920） | 所列九個模組均存在，source.get_route／真實傳輸層位置正確。R1 phase acceptance 只接受能力，真實產品請求 NOT RUN。 |
| routes（921） | segmenting、checkpoints、coverage、rebuild、catalog 均存在；前四個為 RTE，catalog 是既有 M1-B；鄉鎮仍 BLOCKED。 |
| pace（922） | table.py 包含表、停等／margin／版本與 ETA，B1 #10／11。 |
| sources（923） | package 只有 fuel 計算；預報／暮光終／站資料／事件取得未實作。 |
| planner（924） | 主程式及所列十個檔／llm 五檔存在；PLN 接受 mock-only，W-PLN-LIVE 與 W-PLN-ACQ 沒有被誤記完成。 |
| validator（925） | rules、rule2／3／5、status、results 存在；rule3 吃呼叫者提供的分類，並非產品預報取得／分類已作。 |
| plan（926） | schema、validate、tables、texts、display 存在，CON 接受範圍正確。 |
| kb（927） | 基線清單沒有此目錄，Profile 只有型別，標示尚未建立。 |
| app（928） | main／demo、mtc_app 六個主要檔與 mtc_demo 四個主要檔均存在；ProductBackend 不能規劃，DemoBackend 使用合成輸入，歷史上傳未接。 |
| UI-0（929） | 四個 ui0_* 檔均存在，屬 mock Skeleton，不進新產品路徑。 |
| E1（930） | 五個程式、分析計畫、Manifest、prefreeze_checks 均存在；凍結有 W-FREEZE 紀錄，正式執行 NOT RUN。 |
| E2（931） | 基線無目錄，尚未建立。 |
| contracts（932） | schemas、validate、CLI、freeze_manifest 均存在；v0.3／凍結格式符合 B1、R1、E1。保留原範圍欄，不藉文件另改產品分類。 |
| tests（933） | 基線所有測試與合成 fixture 存在，兩輪全套通過；「不讀 GPX」按本段與 E-1 的合成資料語境理解為不讀私人騎乘 GPX，測試確有合成 GPX bytes／暫存檔。 |
| Smoke（934） | smoke_test.py 與三份 results JSON 都存在，C3 的兩次執行有紀錄。沒有把 smoke 當產品或 E1／E2。 |
| CR-01（935） | 11 個檢查腳本已追蹤；本 audit 沒有執行。 |
| M1-B（936） | run_m1b.py 存在；只補位置，非新增功能承諾。 |

### 5.2 §9.2 與 §9.7：逐列核對範圍

§9.2 的 ingest、routes、pace、sources、validator 原列未改，分別描述原始輸入／幾何／衍生表／ETA／結構化計畫。新增／更新的 routing、planner、kb、plan、app、e1_lite、e1_prep 列逐一核對：AST 的跨 package 依賴為 ingest→contracts；routing→contracts、ingest；routes→contracts、ingest、routing；pace→contracts；sources→contracts、plan；validator→plan；plan→contracts；planner→contracts、pace、plan、routes、routing、sources、validator。app 的每個直接 import 都符合文件的允許清單；UI-0 另有自己的 ui0_* 模組，不依賴產品後端。E1 scripts 的 imports 只靜態閱讀。e2 的 Oracle 禁令是保留的設計，沒有冒稱已實作。

| §9.7 第一表的列（逐列涵蓋） | 判定來源 |
| --- | --- |
| contracts；ingest；pace；routing；routes；sources 油量；validator 規則與排序；plan；planner 主列 | 各對應基線程式、§5.1 位置及 B1／R1／RTE／CON／VAL／PLN phase acceptance；均只接受合成範圍。ingest 真實重建只引用 W-FREEZE；routing 真實名稱維持 NOT VERIFIED。 |
| 歷史 GPX 上傳；sources 資料取得；規則 3 產品判定；真實 LLM；第 08 行 acquisition；正式 resolve_route | APP phase acceptance §6 第二表、PLN derivation §5、RTE W-RTE-TOWN；未作或 BLOCKED，沒有實驗／API 成功宣稱。 |
| 路段對應鄉鎮；kb；詞彙表檔；Rider Profile 檔；正式入口設定 | SB-3／W-RTE-TOWN、W-PLN-KB／G-KB、W-APP-CONF；基線型別與 ProductBackend 固定缺項支持，所需 authority 未被代為行使。 |
| 示範入口；正式入口；UI-0 | app/main.py、demo.py、兩個 backend 與 UI0 source；UI Delta Gate record。APP 附條件接受的 C1／C2 另由 app-eol-qda §7.2／7.3 解決；本 HEAD 的五個 APP 測試 blobs 均與 c578557 相同。 |
| E1 Lite；E2；C3；PD-5；OC-1 acceptance boundary | W-FREEZE／Manifest、無 E2 程式、C3 真實結果與 worklog、PD-5 原始決定、九份 phase acceptance 的狀態節；沒有把個別 Spec／gate 的 PASS 推成 AB PASS。 |
| 第二表：真實 Planner 支出；規則 3／天氣；G-SRC；acquisition；KB／詞彙表；正式路線解析；GPX／Profile 更新；入口設定 | 對應上述未完成列與 APP／PLN／RTE work items；逐列的缺項與專題負責人／之後設計歸屬有紀錄，沒有替它們承諾日期或新增 Must。 |
| 第二表：真實路線；E1；E2；C3 氣象署；真實介面資料表現 | R1 NV-1、W-FREEZE §11、PD-5 §2、APP NR-APP-LIVE／NR-APP-EXP／NV-APP-REAL；NOT RUN／NOT VERIFIED／BLOCKED 保留，私有驗證仍需 acceptor。 |

## 6. H-3、H-2 與用語判斷

**H-3。** 已獨立核對所有新增或改動的狀態、每處正面的 PASS／完成／已驗證類用法，以及 §9.1／9.2／9.7 全部列。新的正面 PASS 只有 G-REG 與 UI Delta Gate，分別有 W-FREEZE 實際輸出與 acceptor 裁決；其餘新 PASS 是否定。G2「完成」等歷史字句是原文保留。ETA_safe 不被稱為 P90／百分位；≥70% 雨量規則未稱官方警特報；折返與投影門檻明示未以真實資料驗證；沒有個人配速優於 Google Maps 的新宣稱；E1 Lite／E2 仍 NOT RUN。C3 真實 API 紀錄只作 smoke 技術檢查，產品與實驗沒有被寫成已驗證。

E-4 的 DESIGN 190 詞次分布與原文已核對：歷史／Won't／否定句、設計條件與資料型別字面、技術 gate、未完成表述等。不能只憑命中 PASS 就判成違規，也不能把 README 的 4 詞次當已修正（RS43-02）。

**H-2。** §5 的改寫符合 NFR2／WD-2。新增文字沒有私有座標、軌跡、實際檔名、使用者名稱、絕對路徑或憑證值。真實彙總只轉錄已追蹤紀錄的 16／4／1、G-REG -3.7% 等，不重新計算。保留行程未開啟；CLI 先選 pace 再讀檔的隔離路徑已閱讀，合成隔離／裁切／錨點與輸出隱私測試由完整測試涵蓋。這不是對真實資料的隱私保證，相關性質列 NOT VERIFIED。FM-6 不觸及，沒有新增 H-4 判定程式或付費路徑。

## 7. 保留文字：獨立 SHA-256

直接取 `git show 0ccae48:DESIGN.md` 與 `git show b1249e9:DESIGN.md` 的 bytes 比較，**不正規化換行**。fence 從 opening fence 到 closing fence；章節從標題至下一個同級／上級標題前；不同擷取邊界的 hash 不要求與 worklog 相同，但 BASE／HEAD 必須相等。

| 區塊 | BASE SHA-256 = HEAD SHA-256 |
| --- | --- |
| Algorithm 1 完整 fenced block | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §3 Mermaid fenced block | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` |
| §13.1 至檔尾（含 §13.1～§13.5） | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| §1 完整章節（含其後分隔） | `25d5c3550edde28fae047fbbdd08c9faac4739227ef4aa9bf0f86cdfce31d853` |
| FR 表的八個資料列 | `1f2989b67b1fd36447cdf02feb871a9ba82264a1070d53427790f8bec33ed821` |
| §6.1 公式 fenced block | `445974e6e00e113b11308db3c1d0fec8f679cc6f4f862693f2715d3d3728f731` |
| Change Log 既有表列（40 列，含表頭，保留換行） | `2624ea11600bd66521f4d11397bb71d826345a562cb32771ef444a074f621dab` |
| §3 全章 | `b6852794964d1c647bbba4b97a4bc9c3d1df187b55f0f05b670e6a47f4cda6b1` |
| §4.3 | `c20ed456f4f3fc46bf012a5c249e0349548fc1417af16876322e9aa22264c238` |
| §8 全章 | `6b216edba9919196ea78f15af6628db85a0cf18030cc97bc893df5efd72a990e` |
| §10 | `6a7c3a6379de2db79f21ef3935afe2d7f4500e05cc57c61f867acd757030852f` |
| §11 | `cafffbb8f6cc9aaad07ca8aad4c91260fe768dde19912c9390c8f01ab1a6640c` |
| §12 | `1f5e47e7b287752221dc8337698d537052efd9cc67ef1980d2cb7b0a52ad663b` |

§2.1 全節、§2.2、§2.4 另作同樣 byte 比較均相同。§2.3 只有配速括號狀態更新；§4.2 只加現況段；§9.3／9.4 去掉各自新增的一行說明及其空行後，剩餘 bytes 與 BASE 相同。§9.1 原有 15 列的範圍 cells 逐一 byte 相同，新 3 列是「—」。預算原文保留，只附加估計支出 bullet。

FM-6：從 freeze preparation §1.2 讀取 16 個明列 paths，逐一以 `git show` 比對 9cc4773／HEAD，並對照 record 的規則 T 參考 hash，16／16 相同；ANALYSIS_PLAN 與 experiments/freeze/ 的 diff 為空。沒有執行 freeze 或任何 experiments 腳本。

## 8. Executor concerns 與 DA routing

| Concern | 獨立判斷／disposition／owner |
| --- | --- |
| C-1 | **RS43-01，required authority = Design Authority。** c131:100 的 RV-6 點名 §9.3；SPEC-DOC §9.2 納入 RV-6，但 DD-DOC-1／DD-DOC-4 明定 §9.3 只能加節首指向。DESIGN.md:1036 的「仍依 v0.2」確實仍在，1005 已標整節為歷史。精確問題：**將此節標為歷史並指向 §9.7，是否已滿足 RV-6 的 §9.3 部分；若否，是否修訂 DOC-1 分配，允許只改該句？** 不要求 Executor 違反明確保留規則，不自行決定 RV-6 結束。Owner DA；Orchestrator route，P6 待 determination。 |
| C-2 | 在契約內：`src/moto_copilot/__init__.py:3` 的過時 docstring 確實存在；§6.0 禁止改程式，SPEC-DOC §2／§8.2 排除此類說明。DESIGN 的 C-8-2 部分已處理。交 DA 作後續 tracked-item 知悉，非本票必修；若要單獨修，仍須適用工作授權。 |
| C-3 | **RS43-02，required authority = Design Authority。** README.md:3 的多 Agent、:20 的 P50／P90／Google 比較四詞次仍為正面過時說法；附錄 G 有完整列出但不是 E-4 指定的「保留」或「已修正」。DD-DOC-1／§6.1 同時禁止 DOC-1 改 README。精確問題：**DOC-1 的 E-4 是否只要求全文掃描、如實列明並交 DOC-4 修正，還是這四筆在 DOC-1 結案前亦須修正；若後者，如何修訂區段／相依以免違反禁止修改？** 本 reviewer 不把 G 類冒充已修正，也不以衝突自行加需求。Owner DA；Orchestrator 把四筆交 DOC-4 並取得 determination。最終 SIA 的 SDOC-AC5 仍須處理。 |
| C-4 | 在契約內。DD-DOC-4 要求原範圍欄不變，已逐 cell 證明；§6.1 又明確要求加入 plan／UI-0 等位置。新增列的「—」與表下說明只記現有位置，未新增 Must／Should；不需為另一種表格偏好另建 design requirement。 |
| C-5 | 在契約內。DD-DOC-3 明確允許以章節或路徑引用，文字 §9.7 可定位。DOC-1 沒有要求新增 Markdown anchor 或連結可點性；DOC-4 的連結 AC 與實際 GitHub rendering 不在本票。Owner DOC-4 知悉。 |
| C-6 | 符合 ST-1。DESIGN.md:5／201 的共同括號清楚限制全部並列能力，且緊接 LLM mock-only 與正式入口不能規劃的限制；不要求逐模組重複相同括號。 |
| C-7 | 引用末行「第 4 節」與 §6.0「第 5 節」確有差異，但同一 Spec 路徑／commit 唯一、派工明列 §5，實際查證也讀了 §4、§5、§6.1，沒有引入另一個契約。屬 non-blocking 行政處置：Orchestrator 依 D-3 在可操作 Issue 時更正引用／記錄，必要時交 DA 知悉；本 reviewer 不連網或改 Issue。 |
| C-8 | 在契約內。§9.3／§13 歷史狀態未被當現況；檔首、PD-5 段與 §9.7 已區分。§9.3 的精確衝突仍由 RS43-01 承載。 |

兩個 routing signals 是治理 §4.2 的契約適用性問題，**不是 blocking implementation findings**。Audit 無 blocking 不代表 P6 的 determination 已存在，也不代表可直接把 DOC-1／SPEC-DOC／AB-12 宣告結案。

## 9. NOT VERIFIED／NOT RUN 與必要 authority

| 項目 | 原因／required authority |
| --- | --- |
| 本次 reviewer 的精確 model／effort／sandbox 全程 binding 與 fresh-dispatch transcript 證據 | **NOT VERIFIED by reviewer，pending dispatcher**；依檔首 assurance，dispatcher 回傳後核對及記錄，不能由本 reviewer 讀外部 rollout。 |
| 真實 GPX／保留行程、真實資料隔離與匿名化效果、住家或私人位置的外送／畫面表現、私人衍生表的實際可重現性 | **NOT VERIFIED**；本次無逐路徑私有資料授權，未讀未探測。required authority = **acceptor（RB-7）**。只驗證既有 record 被如實引用，不聲稱重現真實實驗。 |
| 產品真實路線、真實 LLM、預報、暮光終、站資料／路況的取得與效果 | **NOT RUN／NOT VERIFIED**；無網路／API／支出或憑證存取，現有文件正確保留限制。required authority = acceptor（RB-3／4／7、真實請求指示），後續設計由 DA。 |
| 正式 E1 Lite／E2 | **NOT RUN**，沒有執行任何 experiments 腳本；required authority = acceptor（OC-1 §4.2）。 |
| 實際帳單、其他平台／Python 版本、Mermaid／anchor 的 GitHub 顯示、瀏覽器與手機上的真實行為 | **NOT VERIFIED**；本次只查文件內容與本環境測試，帳單由 acceptor，其他驗證由對應授權 work item／DOC-2／DOC-4 承接。本票未以這些性質作 PASS 依據。 |
| Executor 歷史工具活動的逐筆重播 | 沒有讀 worktree 外 transcript；其 binding 引用 dispatcher Run 6 事件 6，E-8 只核對 worklog／record／diff 一致性。本 reviewer 自己沒有任何 network request、API 呼叫或支出。 |

本次只新增本 audit record；未修改、stage 或 commit 其他檔案。內容審查無 blocking，Low finding 已有 disposition／owner；RS43-01、RS43-02 交 DA，binding 交 dispatcher。本結論只涵蓋檔首受審 Ticket subject。

Verdict: PASS
