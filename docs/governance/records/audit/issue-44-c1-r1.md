# Issue #44（SPEC-DOC DOC-2）— cycle 1 / R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`）§2.1(6)、AB-12、§3.2 → SPEC-DOC v1（`docs/governance/records/decisions/derivation-spec-doc.md`：boundary、§5、§6.0、§6.2、§7–9、§14 CL-DOC-1～3）→ Issue #44。Issue 內文使用本次 pack 的逐字副本，宣告 SHA-256 `475241be6d71f677e172aba21f8b50bb33caf5a413384cd29f0fc5e54c0e79ee`；未呼叫 GitHub |
| Subject | 本專用 worktree 的 detached HEAD `b52525c4b13fed9c7a5b80f8c8a94b9acbd086fb`；BASE `1e2f2ca321cbf07deffbee18a8d9e10e32346081`；程式基線 `9cc4773` |
| Audit kind | Ticket independent audit，R1，cycle 1；**不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；不是 Executor、Design Authority 或 Orchestrator |
| 適用治理 | Minimal Operational Governance v2.2 §2.3、§3.8、§4.1–4.7；impl-default v2 §6–7；orch-default v2.2 §7；H-3 minimum checks。現行 Bindings 檔首是 m7，其 §3.3 明確保留 2026-11-30 前 m3 O-6 的 Codex 機制；亦讀取 `7bc8a5a` 的 m3 §3.3 |
| Run | `docs/governance/records/run/run-20261126-oc1-run6.md`。Subject 上最後的派工事件是 §6 事件 14（Executor）；本次 R1 dispatch／return 的 binding 由 dispatcher 在本次 return 後補記，見下表 |

## 1. Assurance 與證據界線

| Context independence：四項 properties | Model diversity：實際 model 與 binding 的證據 |
| --- | --- |
| Independent context：本次是 fresh Codex thread，沒有繼承 Executor 對話或推理。Pack 與 worklog 只作待查主張；自行取得完整 diff、原始程式、契約與測試，獨立判定。沒有派 subagent | Executor：run §6 事件 14 記載 `gov-executor`、`claude-opus-5-5`／`high`、agentId `aaedf604f86f62465`。Worklog §2 的 176 則自我觀測不是 dispatcher 全程核對；subject 尚無該次 return 的正式核對，**NOT VERIFIED by reviewer，pending dispatcher** |
| Verifiable binding：依 m3 §3.3(1)、(3) 的 rollout 核對機制，由 dispatcher 核對本次所有 turn_context、存取紀錄與 self-written record；不讀 worktree 外的 rollout。`binding-verification.md` 第 17–18 列證明既有 qualification，不能代替這一次的 binding | Primary：本執行者是 Codex；qualification 的固定 mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`。本次實際精確 model、effort、sandbox 須由 dispatcher 的本次 rollout 證明，**NOT VERIFIED by reviewer，pending dispatcher**。不以角色名或舊 qualification 冒充本次實測 |
| Autonomous access：在此 worktree 自主讀取 subject、`git show 9cc4773:<path>`、歷史、契約與測試；沒有把 pack 列出的摘錄當作 coverage 上限。沒有讀取 worktree 外路徑、私有資料或憑證 | **no model diversity claim**：在本次兩個 assignments 的正式 binding 核對補入 run record 前，不宣稱已建立 model diversity |
| Self-written record：本 record 由 Reviewer 直接建立；只新增此檔，不修改其他檔、不 stage、不 commit。Dispatcher 應依 Bindings 原樣保存並比對 SHA-256 | 本次 dispatch 的事件編號尚未存在於受審 subject，不能虛構。請引用 run §6 事件 14 之後由 dispatcher 寫入的「#44 R1 dispatch／result」事件；不是把事件 14 誤認為本次 R1 派工 |

以上 binding 的驗證責任與 pending 狀態依 pack 的 Dispatcher note 記錄，不據此停止內容審查。Audit 內容結論不代替 dispatcher 的 binding 合格判定，也不代替 orch-default P1～P10 的 completion check。

## 2. 範圍、契約與原始證據

自行讀取 `CLAUDE.md`、Reviewer definition、Bindings 的適用段落、治理與 profiles、OC-1、SPEC-DOC（含 §14）、Issue 副本、#43 裁決與 worklog 結案脈絡、#44 worklog；`DESIGN.md` §3、§4.2–4.3、§8、§9.7 與 diff；`requirements_proposal.txt` 第四、六節。核對九份 phase acceptance 的接受範圍與限制，以及 run records 的 completion report；對程式對照所需的 SPEC-PLN §3.2、FM-2、PD-INJ、UN-5／7、EV-5、RP、AS-4／5 與 §5 deferred work 直接讀取原文。另核對 PD-5、E1 freeze preparation §1.2、高風險類別 §5、agy 決定與 binding qualification。

Issue 末行「第 4 節」與實際 DA decisions 所在的 §5 之差異，已有 run 事件 10 及 `decision-20261126-issue43-qda.md` 處置；沒有因此改寫契約。R-43-DOC2-1 依 CL-DOC-2 處理全文掃描；R-43-DOC2-2 以 §9.7 作現況，§9.3、§9.4 的歷史狀態不重作現況解讀。

`git log -6 --oneline` 確認 BASE → `4721145`（Orchestrator record-only）→ `b52525c`（實作）。`git diff --name-only 1e2f2ca..HEAD` 只有：

- `DESIGN.md`（117 additions／4 deletions）；
- `docs/governance/records/worklog/issue-44.md`（364 additions）；
- `docs/governance/records/run/run-20261126-oc1-run6.md`（2 additions／1 deletion，事件 14 與 frontier 狀態）。

已讀取 run record 的實際 diff；不是 Executor 修改其他治理檔。`git diff --name-only 9cc4773..HEAD -- src app tests experiments pyproject.toml .streamlit` 為空，因此此處讀取的程式與測試等於指定程式基線；引用行號另以 `git show 9cc4773:<path>` 核對。

## 3. Findings

### F44-R1-01 — worklog 對 hunk 章節歸屬的序數誤植

- Severity：**Low / non-blocking**。
- 證據：`docs/governance/records/worklog/issue-44.md:190` 正確列出 8 個 `-U0` hunks，後面的敘述卻說「前五個在 §3」「第六個在 §4.3」「第七、八個在 §8」，再另列最後一個 Change Log。實際 `git diff -U0 1e2f2ca..HEAD -- DESIGN.md` 是：第 1～4 個在 §3／§3.1，第 5 個在 §4.3，第 6～7 個在 §8，第 8 個是 Change Log。其前面的逐 hunk 位置與 E-3 變更表本身正確。
- 契約：E-3、E-5 的 evidence 精確性。這是紀錄中的序數誤植，實際 diff 沒有越界，也不影響產品狀態對照，故不 blocking。
- Required fix／disposition：下次更新此 worklog 時附加更正該段序數；保留歷史可追溯性，不改實作。Owner：DOC-2 Executor，由 Orchestrator 傳遞；不延長本 audit cycle。

沒有其他已證實的 implementation blocking finding。下列 DA routing questions 與 NOT VERIFIED 不冒充 finding，也不由 Reviewer 自行裁決設計。

## 4. 每項 AC 的獨立核對

| AC | Reviewer 核對與結論 |
| --- | --- |
| (1) 保留區塊 | 以 `git show` 的原始 bytes 擷取架構圖、Algorithm 1 與 §13.1 到檔尾；BASE／HEAD SHA-256 相同，見 §7。符合 |
| (2) ①～⑧、每一元件 | 表共 16 列，涵蓋全部 ①～⑧ 及 PL、VA、T0～T4、PM、D、K、R、OUT；逐列核對原始程式，見 §5。D/K/R/OUT 同一實體節點與其編號共列，沒有漏列能力；C-4 可接受，不要求重複相同資訊 |
| (3) 行號對照 | Input／Output 加 20 列；01～08、09–15、16～26 無缺號。01／18／23 的 scripted transport、真實呼叫 BLOCKED、08 的注入及未實作、23 的 KB／citations 未實作、03 的 W-PLN-RREQ 未 ready 均正確。逐行查核見 §6 |
| (4) Flowchart | 獨立逐邊閱讀，28 個定義、31 條邊，沒有未定義 ID、重複 ID 或未封閉標籤。必要分支、行號及設計／現況界線見 §6；Mermaid rendering 未驗證依 AF-3 明文保留，不當成已渲染 |
| (5) 16 項測試規格 | `DESIGN.md:1000` 只聲稱有對應測試並限定合成／scripted；worklog §6.4 逐項具名。自行檢查函式及 assertions，並執行其全部 35 個唯一函式、215 個參數化案例：`215 passed in 13.13s`。對應範圍見 §7，沒有把故障注入寫成真實產品發生 |
| (6) ①～⑩ | `DESIGN.md:195` 起有 10 列；與本 repo 可得的 ①～⑧ 課程文字及 §4.3 Workflow 的交叉對應合理，並明說不是擴張 MVP。課程原圖不在本 worktree，原圖編號與標題的獨立視覺核對 **NOT VERIFIED**，見 §9；不採信 Executor 的看圖敘述為 Reviewer 自己的驗證 |
| (7) AF-2 | 未修改 Algorithm 1、架構圖或程式。工具注入、resolver 注入、UN-5、EV-5、AS-4／5 都有既有 DA 操作定義，沒有證據顯示 Executor 自行改寫未裁決的 Algorithm 語義。§4.2／§4.3 舊文字是否同步仍交 DA，見 RS44-01／02 |
| (8) E-1～E-8 | 逐項結果見 §7–8；scope、hash、scan 由 Reviewer 重算；完整 pytest 結果在 §7。沒有把本 Ticket 的 audit 當成 AB-12、SPEC-DOC 或 OC-1 完成 |

## 5. Architecture：每列的行號與行為

下表的 `src/` 縮寫指 `src/moto_copilot/`；全部引用的程式行號以 `9cc4773` 核對。以 Python AST 及 `git show` 檢查 worklog §6.1、§6.2 的 **210 處明示檔案／行號或範圍，共 43 個檔案，越界或不存在 0 處**；另讀取相關函式內容確認行為，不以「定義存在」代替行為證據。

| 列 | 獨立證據與結論 |
| --- | --- |
| ① U | 非程式元件；使用者情境對應 §1，不虛構函式 |
| ② Q | `app/mtc_app/form.py:205` compose → PlanForm；`src/planner/form.py:231` 與 `guard.py:180` 檢查表單／樣式；`app/mtc_app/session.py:108` 先擋缺少元件。上傳未實作與正式入口不能規劃的說明成立 |
| ③ P | `src/planner/run.py:580`、`:608` 的兩個入口，`:469` _plan 組織確定性流程。沒有把主程式執行候選評估說成 LLM 自行計算 |
| PL | `src/planner/types.py:631` 三步 Protocol；`llm/steps.py:355` 委派 transport；`llm/transport.py:158`、`llm/budget.py:109` 是受授權保護的介面。`git grep` 在 src/app 的 `SpendAuthorization(` 只有 docstring、repr，沒有產品建立路徑；`app/mtc_demo/backend.py:110` 注入 DemoTransport。W-PLN-LIVE／ACQ 的界線正確 |
| VA | `src/validator/rules.py:88`、`:153`，`rule2.py:249`、`rule3.py:54`、`rule5.py:633`、`status.py:72`／`:133`／`:146`；主程式 evaluate／assemble 呼叫。檢查 import，沒有 planner／LLM client。規則 3 產品實作仍 BLOCKED，沒有將範圍判定當成預報取得 |
| ④ D | `src/ingest/gpx.py:13` 解析；`ingest/__main__.py:209` 先選 pace 清單才開檔；`routing/store.py:154`、`routes/checkpoints.py:524`、`pace/table.py:194` 處理相應資料。`planner/profile.py:189` 只有詞彙表型別，不是已備妥的詞彙表內容 |
| ⑤ T | 由 PL 注入的 PlanContext 與下列工具承擔；不是已實作的 Planner acquisition loop |
| T0 | `src/routing/source.py:127` get_route 的目標 GPX／快照／引擎分支；採用條件經 adoption 後才 store.put。`src/planner/run.py:430` 呼叫注入 resolver；`app/mtc_demo/fixtures.py:435` 只允許合成 snapshot／目標 GPX。正式解析未 ready、真實路線 NOT RUN 的區分成立 |
| T1 | `src/pace/table.py:194`、`:351` 建表及 ETA；`src/planner/evaluate.py:396` 先守 category scheme，再 compute_eta。ETA_safe 沒有 coverage／百分位保證；E1 Lite 仍 NOT RUN |
| T2 | `src/planner/types.py:716` DuskInput、`:857` Rule3Input；sources 只有 fuel 的計算，沒有預報／暮光取得。未實作與 W-VAL-R3 BLOCKED 的狀態成立 |
| T3 | `src/sources/fuel.py:412` 逐段油量與營業時間計算；`routes/checkpoints.py:524` 接受 stations 並建立投影；`planner/replan.py:278`／`:288` 新加油要求營業時間資料。沒有宣稱已有來源或第一次 acquisition |
| T4 | `src/planner/types.py:795` 注入事件；`validator/rules.py:153` 缺來源為 R4_NO_SOURCE／UNKNOWN。沒有取路況事件的產品程式 |
| PM | `src/ingest/__main__.py:209` 是既有清單重建；`pace/table.py:240` 建新表；`routes/rebuild.py:240`／`:259` 守門及重建；`app/mtc_app/backend.py:186` 算摘要，`:238` 正式入口回傳 None。沒有把它寫成上傳、合併或內容去重複已實作 |
| ⑥ K | 基線沒有 kb package；`src/planner/assemble.py:707` citations 明確為 []；對應 W-PLN-KB／G-KB，沒有宣稱檢索已接通 |
| ⑦ R | `src/planner/assemble.py:522` 模板、`:714` 最後一輪的不可行報告、`:761` PlanResult；`:727` 替代方案 verified／auto_executed 都是 False；`:782` status_origin 是 validator；`plan/validate.py:782` 驗證結果 |
| ⑧ OUT | `app/mtc_app/page.py:165`／`:195`、`results.py:612` 依 result_kind 顯示；`session.py:146` 追問。路線錯誤由 `src/planner/run.py:454` 等確定性程式產生。真實介面表現未驗證的限制正確 |

## 6. Algorithm 1 與 Flowchart

| Algorithm 行 | 獨立核對的程式／既有決定 |
| --- | --- |
| Input／Output | PlanContext `src/planner/run.py:333`、schema.py:47、form/profile/types；ProductBackend 的 new_context 拒絕建立，沒有把尚缺的來源寫成正式入口已供應 |
| 01 | run.py:580–604、understand.py:366；LlmPlanner.understand 在 steps.py:372。UN-5／7、StepFailure 的提前結果有說明；沒有 KB 的限制正確 |
| 02 | understand.py:491、run.py:608；一輪回覆後不再 UNDERSTAND。缺油量在 run.py:585–587 擋下，文件表與 Flowchart 均如實標示 |
| 03 | run.py:430–449、source.py:127；PD-INJ、W-PLN-RREQ 支持注入與正式解析未實作的說明 |
| 04 | run.py:454、:473–481、:594；準備路線目錄、map_rider_breaks、arrange_round0 的隱含步驟已說明 |
| 05 | evaluate.py:361–374；每 15 分鐘且 departure < latest_arrival，與 EV-5 相同，逾抵達期限的候選由規則 1 判斷 |
| 06 | replan.py:462–468 初始化，不誤稱 LLM |
| 07 | replan.py:469 的 while True |
| 08 | 沒有 PLANNER_ACQUIRE 程式；run.py:333–349、:534–539 注入相同工具輸入。SPEC-PLN §3.2(1)、§5 明定分階段實作 |
| 09–15 | evaluate.py:642–696、:751–761 逐候選，ETA、油量、規則及狀態由工具／Validator 決定。status.py:146 recommend 排除 INFEASIBLE；重複 rank 為錯誤。replan.py:400 保留各輪候選 |
| 16 | evaluate.py:751–760 的 failure；replan.py:475 stop=None；run.py:547–549 組 evaluation_failed。不是把部份評估當完整搜尋 |
| 17 | replan.py:478–483；found 或 MAX_REPLANS=2 結束 |
| 18 | replan.py:484–490、steps.py:378；只呼叫注入 replan，不夾帶座標；真實 LLM 呼叫 BLOCKED |
| 19 | replan.py:250、:288、:491–503；非法、無實質差異與保留騎士指定停留的檢查 |
| 20 | replan.py:504–507；採用新休息／加油安排，round_index 加一 |
| 21 | run.py:562–565、assemble.py:714–731；AS-5 明定最後一輪，全部輪次另存 candidates。替代方案非已驗證建議 |
| 22 | assemble.py:522 compose_template |
| 23 | assemble.py:661、:695、steps.py:384；一次 EXPLAIN、KB 尚缺、citations=[]，與 worklog／文件限制一致 |
| 24 | assemble.py:697–701、rule5.py:633；通過才附加，拒絕文字只保留內部 rule5_log |
| 25 | assemble.py:693–705 先驗模板再驗 final，run.py:558 回 output_validation_error；AS-4／CL-PLN-4 支持此操作順序，沒有改寫 Algorithm |
| 26 | run.py:558–566、assemble.py:785、results.py:612；CONDITIONAL 的 UNKNOWN 規則由模板與頁面呈現。只有示範入口接通，不冒充正式入口的執行 |

Flowchart 的節點／分支逐一核對：IN 對 Input；FC／FE 是已實作的 guard／form 檢查，標明不屬 Algorithm；L01 → L02／ASK → L03（回覆後接續）；L04 的錯誤回 RERR；L05 表示 05–06；L08 表示 07–08；L09 表示 09–15 的完整逐候選評估、狀態與 RANK；L16 失敗到 EFAIL；L17 的結束與 L19 的提前結束都到 L21；L18／L19 合法且有差異經 L20 回 L08；L21 無 best 到 INF，有 best 到 L22；L23 後 L24 分 ATT／DROP，兩者都到 L25；L25 失敗到 OVE、成功到 L26。這涵蓋 AC(4) 點名的全部外部結果與重新規劃分支；09–15 的迴圈與排序集中於一個已標範圍的處理節點，內容由上述逐行表補足。

Mermaid 只用既有矩形、菱形、雙引號標籤、帶字箭頭與 `<br/>` 語法；讀取沒有發現語法錯誤。圖前明寫「這張圖是設計」，因此 L08 的 acquisition、L23 的附出處說明不是已在產品執行的宣稱；未實作／BLOCKED 狀態緊接指向行號表。沒有新增原演算法以外的未說明檢查。實際 renderer 仍 NOT VERIFIED。

## 7. 自行執行的 checks 與結果

所有命令都在此 worktree，以 PATH 上的 `python` 執行；沒有直接使用其他 checkout 的環境、沒有更動 PYTEST_DEBUG_TEMPROOT。檢查用 Python 從 stdin 執行，只讀指定檔案及 git blobs，沒有新增檢查腳本。

| Check／命令 | 實際結果 |
| --- | --- |
| `python -m pytest -q` | `10542 passed in 550.53s (0:09:10)`，exit 0 |
| `python -m pytest -q -rxX` | `10542 passed in 519.26s (0:08:39)`，exit 0；無 skip、xfail、xpass 摘要 |
| 具名測試抽查 | 以 Python 從 worklog §6.4 擷取唯一 `test_*.py::test_*`，檢查原始 assertions，再以 `[sys.executable, '-m', 'pytest', '-q', *nodeids]` 執行；35 函式、`215 passed in 13.13s`，exit 0 |
| 偏移邊界補查 | `python -m pytest -q tests/test_routing_engine.py::test_cl_r1_19_an_offset_just_above_200_m_is_rejected_on_the_raw_value` → `3 passed in 0.30s`，exit 0；補核對第 15 項的 start／end／via 原始偏移大於 200 m 均拒絕，不只依 worklog 具名的 end_offset 案例推定起點行為 |
| xfail／skip | `git grep -n -E 'xfail\|pytest\.skip\|pytestmark\|mark\.skip\|skipif\|unittest\.skip' -- tests` 無命中（exit 1）；另 `rg -n 'skip\|xfail\|expectedFailure' tests/` 的命中都是普通變數、註解或測試名稱，沒有 skip／xfail marker |
| 文件讀取 | `git grep -n -E 'DESIGN\.md\|README\.md' -- tests src app` 的 23 行自行分類；`test_app_page.py:73` 是 UI_DESIGN，`test_e1_freeze.py:464` 是暫存測試 repo 的錯誤路徑，`test_e1_analysis_plan.py:223` 是比對 ANALYSIS_PLAN 的字串，其餘為章節註解。沒有測試讀 root DESIGN／README 的內容 |
| E-2／E-3 | worklog §5 逐項 AC、§6 逐列來源、§7 十項變更，對應實際 8 個 -U0 hunks；序數誤植列 F44-R1-01 |
| E-4 全文 | 實跑 `git grep -n -E`，詞表含契約全部 15 詞；另以逐詞 occurrence counter 重算：196 次、145 行。DOC-2 區段 12 次均為否定、規則值或歷史設計；其他 184 次與附錄 A 的位置／詞／重複次數完全相等，未分類 0、過量分類 0 |
| E-5 範圍 | `git diff 1e2f2ca..b52525c`、`git diff 1e2f2ca..HEAD -- DESIGN.md`、`git diff -U0 ...`、`git diff --numstat ...`；8 個 hunks 分別在 §3 四個、§4.3 一個、§8 兩個、Change Log 一個。`git diff --check 1e2f2ca..HEAD` exit 0 |
| E-6 追蹤狀態 | `git ls-files -- 'data/*' '.env' '*.gpx' '*.fit'` 只計數，0；未列出或開啟私有路徑。對 DESIGN 新增行掃描兩個四位以上小數並列、C:/Users／磁碟絕對路徑、data/private、sk-ant-，各 0；人工閱讀新增文字沒有私有數據或憑證值 |
| FM-6 | `git diff --name-only 1e2f2ca..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments/e1_lite experiments/freeze` 為空；另以 freeze preparation §1.2 的 16 個參考 SHA-256 對 BASE、HEAD 各重算規則 T，16/16 均相同。分析計畫兩端亦相同，見下 |
| 未修改既有檔 | 建立 record 前 `git diff --exit-code HEAD -- DESIGN.md README.md src app tests experiments docs/governance/project-bindings.md` exit 0、`git status --short` 為空；寫 record 後再核對唯一新增路徑 |

以 `python -c` 讀取版本：Python 3.11.2、pytest 9.2.0、jsonschema 4.26.0、Streamlit 1.67.0，與 pack 的環境相符。兩輪完整 suite 是本次 Reviewer 各自啟動的檢查；沒有用 Executor 的舊摘要代替。

輔助查詢的更正：最初以 `orch-default.md` 檔名定位未找到檔案，隨後用限定 `PKG/references/` 的 `rg --files` 找到並讀取 `orchestrator-contracts/default-v2.2.md`；一次來源擷取的 Python regex 因 PowerShell stdin 編碼失敗，設定 UTF-8 後重跑相同的限定路徑查詢。兩者均為唯讀擷取問題，沒有修改產物，不是測試或 gate 失敗。另以 `rg --files docs/ -g AGENTS.md -g CLAUDE.md` 核對，docs 下沒有額外的同名指示檔。

16 項測試規格的行為證據：1～4 是兩個候選與狀態優先／晚出發排序；5 是全不可行、合法 replan 後 found 與兩次後仍不可行；6 是排列次序不影響選擇；7 是 FAIL 優先於 UNKNOWN；8 是暮光未知仍因超期限 FAIL；9 確認 44 個候選全評估；10 有第 k 個候選失敗、completed=False、沒有推薦或最晚宣稱；11 非法／無差異不再評估；12 沒有第三次 replan；13 有 attached／rejected、一次 EXPLAIN 與 output_validation_error；14 拒絕文字不進 explanation 且有 rule5_log；15 包含引擎警告、矛盾／不可驗證國道訊號、偏移、過期快照不回退及 resolver 失敗不進候選；16 規則 1 以回到起點的時間判斷。對照的是測試 assertions，沒有將函式名稱本身當證據。第 13 項的 final-check failure 是 monkeypatch 的故障注入，不能推出自然發生率或窮舉驗證。

保留區塊的原始 bytes SHA-256（BASE 與 HEAD 各自計算，相等）：

| 區塊 | bytes | SHA-256 |
| --- | --- | --- |
| §3 架構 Mermaid fence | 1613 | `56181664a14a8e4afe12b3e1e7531e16c88ab3b3b695c318f1fd7bb45fcdc951` |
| §8 Algorithm 1 fence | 2973 | `698acddebff6343c1f8f28576cfe90be418709e4bd3f9aa59b09736f9a396f8c` |
| §13.1 標題至 EOF | 52417 | `e8d2e24c0099436eb05d6a5ea774fb4c632d3c693a6db5cba551c895a2ba6e49` |
| ANALYSIS_PLAN，規則 T | — | `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf` |

## 8. H-3 minimum checks 與 Executor concerns

H-3 §5 逐項結果：

1. **結果／狀態有證據**：每一架構列與行號列核對基線程式及接受範圍；ST-1 保留合成資料限制。真實 LLM 是 BLOCKED、真實路線與 E1 Lite 是 NOT RUN、KB／acquisition／正式 resolver 未實作、正式入口不能規劃。圖中的預期能力明確標設計，不寫成產品完成。
2. **保留行程**：本 diff 沒有新增或改動任何開檔程式；FM-6 及其拒絕非 pace 的程式不變。自行讀 ingest 主程式確認先選 manifest 中 pace 項目，沒有在本 audit 開啟任何行程。真實資料與過往實際存取行為不由本 audit 重新驗證。
3. **實驗誠信**：新增文字沒有 E1／E2 的實測數字，不把 scripted 測試、示範或技術檢查寫成正式實驗結果；沒有把 AB-12、產品或 OC-1 標為 PASS。
4. **受約束用語**：ETA_safe 不是百分位；沒有把 ≥70% 規則稱官方警特報、沒有 Google Maps 準確度優越宣稱、沒有把折返啟發式稱已驗證、沒有隱私「只留本機」承諾。README 既有正面違規的 4 次命中仍明確交 DOC-4、未修正，依 CL-DOC-2 不在此票越權修正。
5. **E-8／本次執行**：沒有網路工具、GitHub、API 或付費呼叫；沒有直接建立 Anthropic client、AnthropicTransport、SpendAuthorization、ValhallaClient；沒有執行 experiments 下的腳本。pytest 的 mock／scripted 測試不作真實 API 證據。Executor 歷史行為的全程核對由 dispatcher 依其執行紀錄確認，不從 worklog 自述推定。

| Concern | 判定、證據與處置 |
| --- | --- |
| C-1 | **契約內**：AF-3、§8.2 明許實際顯示 NOT VERIFIED；本次閱讀語法與逐邊查核未見問題。不是新增 renderer 或連網驗證的要求；owner Orchestrator 傳遞既有 NV，必要時 acceptor 提供顯示證據 |
| C-2 | **DA routing signal RS44-01**：FM-2 與 run.py:585–587 已定下缺油量即 FormBlocked；本票新表與 Flowchart 正確。舊 `DESIGN.md:314` 仍寫 Planner 追問，該處又屬 DOC-1 及 DD-DOC-4 保留的規則文字。精確問題：是否接受既有 §8 說明／新對照表已足以界定現況；若須同步 §4.2，是否可用新增現況註記而不改規則定義，應分配給哪個獲准 work item？Required authority：Design Authority；owner Orchestrator 派 DA；不得由本 Reviewer 修改 |
| C-3 | **DA routing signal RS44-02**：`DESIGN.md:345` 的 Plan 列仍稱 Planner 決定候選時間；同節新增 :354 正確寫確定性規則，evaluate.py:361／EV-5 也如此。精確問題：§4.3 舊設計列是否應澄清為主程式產生候選、第 08 行才由 Planner 規劃工具呼叫；這屬現票可做的狀態／對照修正，或須 DA 明定的設計文字修訂？Required authority：Design Authority；owner Orchestrator 派 DA。沒有以文件與實作差異自行修改 Algorithm |
| C-4 | **契約內**：D／K／R／OUT 在既有圖本來就分別標 ④／⑥／⑦／⑧，表以兩個識別共用該實體的一列；每個要求的編號及元件皆有獨立可尋的狀態／依據，沒有缺項。不要求無資訊增益的重複列，不需 DA 決定 |
| C-5 | **契約內**：test_integration_pln.py:1031 以第三次 check 強制 FAIL，:1052 以壞模板驗證停止流程；讀 assertions 並已執行，足以證明錯誤處理分支。不是自然資料或所有可能文字的驗證，不擴張 INV-J／INV-T 的證據主張 |
| C-6 | **契約內**：DD-DOC-3 允許文字章節引用；§9.7 與新增 §3.1 均存在。DOC-2 沒有新增可失效的 anchor 連結；GitHub anchor 命名仍未驗證，DOC-4 的 R-43-DOC4-3 按原分配承接 |

RS44-01／02 是文件設計語義與修訂歸屬問題，依治理 §4.2、§2.4 route，不冒充 blocking implementation finding。Audit closure 不代表這兩個問題已裁決；Orchestrator 仍須依 P6 取得 DA disposition 才能作相關 completion 判斷。

## 9. NOT VERIFIED 與 required authority

| 項目 | 理由與界線 | Required authority／owner |
| --- | --- | --- |
| 本次 Primary／Executor 的正式 binding、完整歷史存取／外部活動核對 | Subject 的 run record 只到事件 14；Dispatcher 明示 return 後核對。既有 qualification 與預設 mapping 不代替本次證據 | Dispatcher／Orchestrator，依 Bindings §3.3(3) 補 run 事件；不要求使用者另外提供 |
| ①～⑩ 原圖的獨立視覺核對 | `rg --files docs/requirement` 只有 requirements_proposal.txt；本 worktree 無原 PNG。不能讀其他 checkout、不能以 Executor 的轉述冒充自己讀圖；AF-4 容許缺原件時記 NOT VERIFIED | acceptor（若需提供原件／授權）；DA 判斷是否需要進一步原件 evidence。Reviewer 沒有自行擴充老師要求 |
| Mermaid 的 GitHub 實際顯示、GitHub 自動 anchor | 禁網、沒有執行 renderer；只完成閱讀語法檢查。AF-3／§8.2 明確允許此界線 | Orchestrator 追蹤；acceptor 若提供顯示證據；DOC-4 承接 anchor follow-up |
| 真實騎乘資料、保留行程、真實路線／天氣／加油站／LLM 與介面表現 | 沒有私有資料或付費／外部呼叫授權，本票只驗證狀態陳述、基線程式及合成測試，沒有以 mock 補成真實執行證據 | **acceptor**（RB-7、RB-3、RB-4；需要時逐路徑授權）。E1 Lite／E2 正式執行仍 NOT RUN，不在本 audit 執行 |

本 record 只覆蓋此 Ticket 的指定 subject。SPEC-DOC 最終全文的 E-4、DOC-3／DOC-4、Spec Integration Audit、phase acceptance、AB-12 以及 OC-1 completion 均不因此成立。

## 10. R1 結論與交付狀態

兩輪完整 pytest 均為 10542 passed；具名對照測試 215 passed，偏移邊界補查 3 passed。沒有 blocking finding；F44-R1-01 為 Low／non-blocking，按上述 owner 與 disposition 後續更正。RS44-01／02 交 Design Authority，不由本 record 作設計裁決；本次 binding 的全程驗證仍待 dispatcher 依約寫入 run record。

結束前核對：HEAD 仍為指定 `b52525c4b13fed9c7a5b80f8c8a94b9acbd086fb`，既有 tracked 檔案沒有修改，唯一新增檔案是本 record；沒有 stage 或 commit。

Verdict: PASS
