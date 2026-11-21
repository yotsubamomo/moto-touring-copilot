# Issue #34（SPEC-PLN PLN-2）— cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-PLN v1（`derivation-spec-pln.md` §3、§4、§6.0、§6.2、§7、§8；共用 Run 4 boundary §4.10、§5、§9.2、§12）→ Issue #34 |
| 補充契約 | `decision-20261121-issue34-r1-qda.md`，尤其 §2、§4.1 R-34-3～R-34-10；`derivation-spec-pln.md:485`–`:487` 的 CL-PLN-12～14；原有 R-29-PLN2-1、R-33-PLN2-1、CL-PLN-10／11 仍適用 |
| Subject | 本專用 worktree，detached HEAD；BASE `050f1e0bc22569058c7e100666988779d0847d8c`；HEAD `05ce69b6285368dbd257ab4e032c6c33f76af9aa`；產品修正 commit `8312b94392140662ae954b61e3ca2b775c47a338` |
| Audit kind | **Ticket independent audit，R2 closure review，cycle 1；前輪為 R1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-21 |
| 結論範圍 | R1-34-01～03 已解決；N-34-01 亦已修正。R-34-3～10 在本票的適用要求成立；未發現修正引入的 blocking defect。僅判定本次 R2 技術 closure，不代作 Ticket completion、phase acceptance、run completion 或 release authorization；當次 binding 證據限制見 NV-R2-34-01 |

## 1. Independence 與 model evidence

| Property | 本次滿足方式與證據限制 |
| --- | --- |
| Independent context | Fresh Codex thread，沒有繼承 Executor 或 R1 reviewer 的對話／推理，沒有派 subagent。先從磁碟重讀 R1 record，再讀 DA ruling、修正後原始碼與 diff；worklog、既有測試及 Executor 宣稱均視為待驗證主張 |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 核對本次 assignment 的完整 binding 與存取紀錄，並寫入 Run 4 run record。**此 HEAD 的 run record 最後是事件 66（`:169`，correction「進行中」），沒有本次 R2 dispatch 事件；因此目前不能引用一個現存的 R2 事件號或宣稱當次 binding 已核對。** 事件 64 是 R1，不拿它代替 R2。見 NV-R2-34-01 |
| Autonomous access | 在本 worktree 自主讀取契約、git 歷史、產品與測試，使用 PATH 上的 `python` 執行兩輪完整 pytest 及自行撰寫的記憶體內 probes。沒有取得 worktree 外的 repo 檔案，也沒有由 Executor 代跑或篩選 evidence |
| Self-written record | 本檔由 reviewer 自己以 `apply_patch` 建立，是唯一新增檔案；沒有修改產品、測試、既有 records、git index 或設定，沒有 stage／commit。Dispatcher 後續須原樣保存並核對 SHA-256，不能改寫本文；該後續核對尚未由 reviewer 證實 |

實際 model evidence：run record **事件 59**（`:153`）記錄 Executor `a9294f0e14b36be5f` 為 `claude-opus-5-5`／`high`，132 則；**事件 63**（`:157`）核對至 160 則；**事件 66** 指向同一 Executor 的 correction，但仍寫「進行中」。Worklog §16.10 的 238 則是 Executor 自我觀測，不能代替 dispatcher 的全程核對。Primary 身分是 **Codex**（本 runtime 說明為 GPT-6）；本 subject 未附本次精確 model ID／effort 的 dispatcher 核對。**no model diversity claim**。Qualification 或 R1 的 `gpt-6.1-sol` 不當成本次實際 model 證據。

以上如實區分獨立執行方式與尚待 dispatcher 補齊的驗證，不自行豁免 Bindings §3.3；採用為有效 formal closure 前仍須完成該 gate。

## 2. Scope、契約與 commit provenance

採用 root `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md`，治理 §2.3、§3.8、§4.1～§4.7，Implementation Profile §6～§7，orch-default v2.2 §6～§7。依 R2 範圍核對 R1 findings、DA ruling 與 CL-PLN-12～14、PLN-2／共用 boundary，以及 DD-CON-2、H-4 §3.4(5)／§5、freeze decision §1.2、SPEC-001 的休息規則與 SPEC-RESOLUTION-001 §2.6。相關 CON／VAL phase acceptance 只作依賴及 boundary 對照，不重開已結案的實作。

Issue #34 使用派工 pack 的逐字內文（pack 提供 UTF-8 SHA-256 `6d823a631cbb71a8b8208b682baa1a14b4d018e570cdfa91f538ce17b23ff421`），沒有 GitHub 或其他網路查詢。

`git log --format='%h %s' --name-status 050f1e0..05ce69b` 與逐 commit stat 顯示：

- `b55d0e3`：Orchestrator run record；`2f6be3b`：R1 record 與 run record。
- `2673206`：DA ruling、SPEC-PLN §13 及 run record。
- `8312b94`：只修改 `planner/types.py`、`profile.py`、`understand.py`、`breaks.py`、`tests/test_planner_pln2.py`；**5 files changed, 518 insertions(+), 115 deletions(-)**。
- `05ce69b`：只在 `worklog/issue-34.md` 新增 §16，410 行；`git diff --exit-code 8312b94..HEAD -- src tests` 為空、exit 0。

`git diff --stat 050f1e0..05ce69b` 合計 **10 files changed, 1270 insertions(+), 117 deletions(-)**。其中五個 records 的歷史歸屬如上，不能把整體 diff 的 record-only 變更誤判為 Executor 越界修改產品。

`git diff --name-only 050f1e0..HEAD -- src tests` 恰為上述五個授權檔案。FM-6 16 檔及分析計畫未變；沒有修改或新增受凍結範圍的程式。`plan/`、`validator/`、`sources/`、`routes/`、`routing/`、`planner/guard.py`、`form.py`、`__init__.py`、PLN-1 測試與其他既有測試均未變。沒有新增 Must、恢復 Scope Reduction 或實作 exclusions。

## 3. Reviewer 實際執行的命令與結果

全部命令在此 worktree 執行；Python 一律使用 PATH 上的 `python`，沒有自行指定虛擬環境路徑，也沒有改動 `PYTEST_DEBUG_TEMPROOT`。兩個完整 pytest **依序**執行。Inline probes 以 PowerShell here-string 傳入 `python -`，沒有建立 script；完整指令在本次工具紀錄中。

| ID | 命令／檢查 | 結果 |
| --- | --- | --- |
| G-1 | `git rev-parse HEAD`、`git rev-parse 050f1e0`、`git symbolic-ref -q HEAD`、`git status --short`／`--porcelain` | SHA 如檔首；HEAD detached；開始審查及寫檔前均無 tracked／untracked 變更 |
| G-2 | `git log --oneline -7`；`git log --format='%h %s' --name-status 050f1e0..05ce69b`；`git diff --stat 050f1e0..05ce69b`；`git diff 050f1e0..HEAD -- src tests`；逐一讀取四個產品 diff 及完整測試 diff；`git show --format=short --stat 8312b94`、`05ce69b` | 範圍、provenance 與統計如 §2；未以 worklog 代替 diff |
| G-3 | `git diff --exit-code 050f1e0..HEAD -- src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/plan src/moto_copilot/validator src/moto_copilot/sources src/moto_copilot/routes src/moto_copilot/routing src/moto_copilot/planner/guard.py src/moto_copilot/planner/form.py src/moto_copilot/planner/__init__.py experiments tests/test_planner_pln1.py tests/conftest.py` | 空輸出、exit 0；完整 name-only 另確認其他既有測試及分析計畫未變 |
| G-4 | `python -m pytest -q` | **exit 0；9223 passed in 145.65s (0:02:25)** |
| G-5 | `python -m pytest -q -rxX` | **exit 0；9223 passed in 136.72s (0:02:16)**；沒有 skip／xfail／xpass 摘要 |
| G-6 | `rg -n 'pytest\.mark\.(skip\|skipif\|xfail)\|pytest\.(skip\|xfail)\|unittest\.skip\|@skip\|importorskip' tests/`；inline AST 掃描 `tests/**/*.py` 的 `skip`、`skipif`、`xfail`、`importorskip` calls | rg 無命中（exit 1 表示無匹配）；AST **0**，沒有以 marker 隱藏失敗 |
| G-7 | `git config --get core.autocrlf`；`git ls-files --eol --` 四個 PLN-2 模組及本票測試 | 當前 config 是 **true**；五檔全部 **i/lf w/lf**。Pack 描述建立時用 false；本次不推測建立命令，也沒有變更設定。實際檔案與 gate 均如實核對 |
| G-8 | `git diff --check 050f1e0..HEAD` | 空輸出、exit 0；原 R1 提及的兩個 EOF blank lines 已移除 |
| P-A | Inline `python -`：P-6 保留代號、建構後 mutation、六個 TX_OPT 文字、名稱碰撞、檢查順序、duplicate via | 4 組 reserved mutation；33 次名稱檢查；8 條 duplicate-via 路徑；first-config spy 通過，詳 §4 |
| P-B | Inline：正常 constructors → clarification → answers → mapper；錯配的內部 BreakRequest | 4 條正常對應（去程 CP03／回程 CP05／折返 CP04／單向 CP03）；4 種錯配均固定 ValueError、無 sentinel／exception chain，沒有移位 |
| P-C | Inline：自有 sentinel `R2_34_SYNTHETIC_SENTINEL_OMEGA` 注入 PD-IO／相關型別；`dataclasses.replace` 逐欄注入；錯誤 args／cause／context 遞迴檢查 | **25 種型別、96 次欄位注入**；合法輸入 repr 不含 sentinel，非法欄位固定拒絕且錯誤不回顯；Clarification／PendingPlan／draft／question 亦不回顯；缺 step／reason 的 StepFailure 均 invalid_output |
| P-D | Inline：重複 alias、跨地點相同 alias、alias 等於固定取消選項 | 可建構與解讀；aliases 不成為追問選項；ClarificationRequest 通過 CON-2；沒有歧義選項 |
| P-E | Inline：3 trip types × 6 places × 3 directions × 3 lengths × 2 rest policies，遍歷全部題目選項／未答，分鐘題取 1／600／未答 | **324 組輸入、280 個合法 ClarificationRequest**；結果 872 placed（含 44 direct）、720 BreakBlocked、1000 明確取消、1608 固定 ValueError。未取消且可完成者恰有一筆休息，位置與長度逐筆核對；沒有默默省略或移位 |
| P-F | Inline：單向／來回各合併 1～5 筆，並以 unknown ETA 呼叫 arrange_round0 | **10 組**秒數相加守恆、free_text 優先、rider break 完整保留；不被預設休息取代 |
| P-G | Inline：以記憶體內 patch 替換 LF 測試的讀檔與 git 回應，再對五個實際檔案執行測試函式 | **8 個分支**：tracked LF、tracked CRLF checkout、lone CR、index blob 含 CR、錯誤 i/eol、untracked LF、untracked CRLF、Git failure；通過／拒絕皆符合目的。另 **5 個實際 index checks 通過**；沒有修改 checkout／index |
| P-H | Inline：R1 P-4 predicate identity／五欄 `/b` 引文；P-5 malformed outputs／缺 slots | 三個 predicate 仍是 `plan` 的原函式；五欄 `/b` 全 invalid_output；70 組 malformed 注入不回顯 sentinel，10 個 UnderstandOutput 缺 slot 皆 invalid_output |
| P-I | 五次 `python -I -c <code>`，分別匯入 package、types、profile、understand、breaks；code 只明確加入本 worktree 的 `src` | 每次 **isolated=1、forbidden_count=0**；實際 `__file__` 均在本 worktree。禁止清單含 anthropic、openai、planner.llm、HTTP clients、socket／ssl、experiments 及子模組 |
| P-J | Inline AST 比對 `git show 050f1e0:tests/test_planner_pln2.py` 與 HEAD | test functions **106 → 116**；唯一被替換的名稱是舊 duplicate-via test，已由四種情形的新參數化 test 承接；詳 §5 |
| P-K | Inline：waypoint 位置 0／n；詞彙建構後再改 place／entry code 為 reserved code | **2 個端點**均逐字 TX-BREAK-ENDPOINT 的 BreakBlocked；**2 個 reuse checks**均固定 CL-PLN-12 ValueError，無 chain |

P-A～P-H、P-K 在載入測試 helper 前即封鎖 `socket.socket.connect` 與 `socket.create_connection`，沒有建立真實 client。P-I 是新 isolation 子行程，以實際載入模組及 E-9 AST／測試證據核對隔離。Full pytest 的本票 autouse fixture 封鎖兩個 socket 入口，使用 fake Anthropic 計數器；計數器自我測試建的是 fake。沒有網路、LLM 或 API 呼叫，也沒有執行 `experiments/` 檔案。

## 4. R1 findings closure 與 R-34-3～10

| Finding | 原 severity／blocking | 獨立 closure evidence／判斷 | Required fix |
| --- | --- | --- | --- |
| R1-34-01 | High／blocking | **RESOLVED。** `profile.py:80`、`:120`、`:134`、`:169`、`:279`、`:286` 在 place／entry／anchor 建構及重查時拒絕 reserved code。P-6 原資料現在於 `PlaceOption('turnaround', 'landmark', ...)` 即固定 ValueError；`Turnaround` 仍合法。`understand.py:420`、`:444`、`:456`、`:545`–`:567` 保留類別，`breaks.py:164`–`:183` 依類別對應並拒絕不一致。P-B、P-E、P-K 證明 waypoint／turnaround 不混淆，沒有將錯配移到另一點 | 無剩餘修正要求 |
| R1-34-02 | Medium／blocking | **RESOLVED。** `types.py:107` 的 summary 配合各型別固定 repr；PlaceChoice `:256`、DestinationChoice `:272`、PlannerBreakRequest `:293`、UnderstandOutput `:342`、BreakRequest `:923` 不再顯示未驗證 payload。P-C 逐欄覆蓋 UNDERSTAND、REPLAN、EXPLAIN 的所有具體 PD-IO 型別（含 StepFailure／RuleCode），另含改動的工具輸入及結果；repr、str(error)、repr(error)、args 與 cause／context 不含自有 sentinel | 無剩餘修正要求 |
| R1-34-03 | Medium／blocking | **RESOLVED。** `tests/test_planner_pln2.py:1657`–`:1680` 保留 LF gate，改查 index eol 與 blob；untracked 仍檢查 working bytes，其他 Git failure 使測試失敗。P-G 證明目的未放寬；G-4／G-5 在本 subject 全數通過 | 無剩餘修正要求 |
| N-34-01 | Low／non-blocking | **RESOLVED。** `understand.py:375`–`:378` 加入 AttributeError 捕捉；P-C 及 `test_n34_01_a_step_failure_with_a_deleted_field_is_invalid_output` 證明缺 step／reason 都 invalid_output | disposition：已修正；owner PLN-2 Executor；無待辦 |

P-6 的實際固定訊息為 `PlaceOption.ref_id must not be the reserved code of the turnaround (CL-PLN-12)`；改變輸入名稱不改訊息。正常選途經點仍對到該方向的 waypoint，選折返點才對到 turnaround。Mapper 的錯配固定訊息只描述規則，不包含傳入的 place／source_text。

| DA delta | 判定與證據 |
| --- | --- |
| R-34-3 | **符合。** reserved code 的 place、road entry、start anchor 三處均有建構拒絕；`_rebuilt` 使建構後被破壞的物件在 vocabulary／Profile／共同檢查重查。P-A／P-K 與 r34_3 tests 覆蓋 |
| R-34-4 | **符合。** 中間 `BreakRequest.place_kind` 由 interpret／answers 傳至 mapper；constructor `types.py:910`–`:913` 與 mapper 各有一致性檢查。P-B／P-E 驗證正常與錯配，未猜測或改排 |
| R-34-5 | **符合。** `understand.py:259`–`:260` 在 UN-1 統一拒絕重複 via；P-A 有／無休息、指向重複點／其他點／未指地點，並各查有／無合成 GPX reference，八條皆 invalid_output。Mapper 的 `breaks.py:148` 是額外固定內部斷言 |
| R-34-6 | **符合。** `profile.py:163`–`:184` 查 place names、每條 road 的 entry names 與六個固定文字；`:286`–`:308` 公開檢查 vocabulary／Profile，列入 `__all__`。`interpret` 第一個動作 `_check_context` 先驗型別，再在 `understand.py:196` 呼叫共同檢查，早於 request_id、check_form 及 output 解讀。P-A spy／錯誤設定搭配壞 output、壞 request_id 證明順序；P-A／P-K 查建構後 mutation。不同道路可有同名入口，未擴張 DA 的唯一性範圍 |
| R-34-7 | **符合。** 固定 summaries 只顯示建構已驗證的 enums／數值／flags／counts；不列地點代號、文字、標籤、時間字串或任意巢狀 payload。P-C 與新 sentinel regression 通過；業務模板依契約仍可含指定引文，不把業務回覆誤作 diagnostic |
| R-34-8 | **符合。** 九類指定 correction evidence 均在本票測試：r34_3（reserved／anchor）、r34_4（四種正常 mapping 及錯配）、duplicate-via 四情形、r34_6（名稱／六固定字串／共同檢查）、既有 UN 順序與 unknown ETA tests 的 DA 引用、r34_7（sentinel）、LF 五檔。Full suite 通過；既有斷言改動詳 §5 |
| R-34-9 | **符合。** G-2／G-3 的五檔 allowlist；產品之外 Executor 只新增 worklog §16；__init__、PLN-1、FM-6 與其他禁止範圍未變 |
| R-34-10 | **符合。** Worklog §16.2／§16.3 記 findings 修正及 mapping，§16.4 逐列既有斷言變更，§16.6 記 E-1 輸出，§16.7 記範圍及 H-4，§16.8 C-1／2／3／5／9 正確引用 DA ruling。其測試宣稱另以本次 G-4／G-5 重跑驗證；mutation 宣稱未冒充本 reviewer 重跑結果 |

H-4 最低核對在本次修正適用範圍成立：有 placed break、逐筆明確取消、clarification、BreakBlocked、invalid_output 或固定明確錯誤；沒有錯配後的可用計畫、沒有默默搬移或縮短。P-E 的合法完成者逐筆檢查位置及長度；P-F 合併不縮短，unknown ETA 保留 rider breaks；P-K 端點不搬移。未由本票實作的候選排序、規則 5 顯示關卡、路線採用及 replanning 保留不在此宣稱為已完成。

## 5. Worklog §16.4 與既有 assertions 的核對

| 實際 diff | 是否有依據／是否保留原檢查目的 |
| --- | --- |
| `test_question_options_must_be_distinct` | 原來 interpret 建題才拒絕同名；現在於 PlaceVocabulary constructor 拒絕，另直接呼叫 `_question` 保留內部「not distinct」斷言。依 CL-PLN-13(3)，不是刪除拒絕案例 |
| 舊 `test_a_break_on_a_landmark_listed_twice_in_via_is_invalid_output` | 以 `test_a_via_code_listed_twice_is_invalid_output` 承接原「休息指向重複點」情形，新增其他點、無休息、未指定地點；把原來無休息時 Understood 的斷言改為 invalid_output，正是 CL-PLN-13(2)。另測 mapper 拒絕重複代號；沒有刪除原情形 |
| `test_lf_line_endings` | 同樣五個檔案，參數改為 repo 相對路徑。讀 index canonical bytes 是 DA §2.7 允許的修正；tracked CRLF checkout 不會誤判，index CR 仍失敗，untracked CRLF 仍失敗。沒有 skip、刪檔或取消 gate |
| `_requests` 與原 repr test 的 `BreakRequest(...)` | 增加必填 `place_kind`；helper 明確以測試輸入建立類別。這不是 mapper 用字串猜類別，符合 R-34-4 的測試接線變更 |
| `test_ac7_br1_trip_type_mismatch_and_bad_requests_raise` | 本體未變；helper 增加 kind 後，壞 place 仍明確拒絕，未減弱其斷言 |
| `test_un5_comes_before_un7_in_the_un_order`、`test_ac8_eta_unknown_places_no_accumulated_default_break` | 只新增 DA ruling／CL-PLN-13 的 docstring 引用，原 assertions 沒有變更 |

P-J 的 AST 比對與完整 diff 一致：沒有不知去向的既有測試；唯一換名案例有等價且更廣的參數化承接。各新增測試目的與 DA 九類要求相對應。

## 6. NC-34-2～4 的 disposition

| Concern | 獨立判定／owner |
| --- | --- |
| NC-34-2：aliases 不檢查唯一性或固定文字 | **在契約內，不需新 DA routing。** CL-PLN-13(3) 精確列 place／entry／anchor names；CQ-1／2／4 用的是 name，aliases 只提供 Planner 詞彙。P-D 證明重複 aliases 或等於 TX_OPT_NO_BREAK 不會成為同題的選項。增加 alias 限制會超出本次 DA 裁決。Disposition：按現有規則傳遞 G-KB；owner Orchestrator／G-KB，無本票修正要求 |
| NC-34-3：BreakRequest 必填 place_kind | **在契約內，屬 R-34-4 的實作方式。** 這是 interpretation 後的內部型別；未知 place 由 `_Draft` 表示，不改 LM-9 JSON、PlanResult／CON schema。全 repo 產品／測試 diff 沒有遺留的既有呼叫失敗。Disposition：之後 PLN-3～6 必須沿用型別並提供 kind；owner Orchestrator 傳遞、各後續 Executor 接線。不要求為未來票先改本票 exclusions |
| NC-34-4：LF test 需要 git／worktree | **在宣告 operating scope 內。** 任務與治理本來以 git subject、index、dedicated worktree 執行；DA §2.7 明確允許 Git bytes。缺 git 或 repo 時失敗，沒有跳過 gate。P-G 驗證一般 Git failure 不被當作 untracked 成功；本次 git 及工作目錄有效。Disposition：dispatcher 保留此測試環境前提；owner dispatcher，無本票修正要求 |

沒有新的 implementation finding 或 DA routing signal。NC-34-1 是派工明確交 Orchestrator 的 process incident，本次不裁決其事實、處置或 authority。

## 7. NOT VERIFIED／NOT RUN 與 required authority

| ID | 項目與理由 | Required authority／後續 |
| --- | --- | --- |
| NV-R2-34-01 | **當次 R2 dispatch／完整 binding／存取與 record 原樣保存尚未在受審 run record 有事件。** Run record 最後事件 66 也未完成 correction 的全程 binding 核對。不能以事件 64 的 R1 binding、qualification 或 Executor 自述替代 | **dispatcher／Orchestrator**：依 Bindings §3.3 核對完整 assignment，新增本次 R2 dispatch 事件、精確 model／effort／sandbox／turn 數、存取核對及 record SHA-256；核對 correction 全程 binding。這是採用 formal audit return 前的 gate，本文不宣稱已滿足，也不讀 worktree 外 rollout |
| NV-R2-34-02 | Executor §16.5 mutation campaign 與 §16.6 另一個 CRLF checkout 的宣稱未由 reviewer 在該環境重做。本次只採自己在此 HEAD 的兩輪 pytest、獨立 probes 及記憶體內 LF 分支驗證；沒有為重做宣稱建立第二個 worktree | **Orchestrator／Executor** 保留原 evidence；不把未重跑的 campaign 計入本 reviewer 結果，也不新增此項為 closure AC |
| NV-R2-34-03 | 真實騎乘／holdout、真實詞彙表／Profile、私人位置及凍結產物內容 **NOT VERIFIED**；本票使用合成資料，沒有所需明確路徑授權 | **acceptor**，依後續合法 work item 及明確路徑／用途授權；本次不嘗試取得 |
| NV-R2-34-04 | 真實 LLM、外部來源 API、E1 Lite／E2 **NOT RUN**；PLN-3 ETA 納入休息、PLN-4 replanning、PLN-5 prompt／transport、PLN-6 入口在 UNDERSTAND 前檢查及結果組裝不屬本票完成範圍 | 真實資料／支出為 **acceptor**；後續接線由相應 Ticket Executor 與 DA／SPEC-PLN SIA。R-34-PLN4-1、PLN6-2、PLN5-1、KB-1、TI-PLN-BR5-1 仍須依 DA record 傳遞 |

本次 PASS 僅表示指定 R1 blocking findings 與 correction 的技術 closure／回歸檢查通過；不把尚待 dispatcher 的 binding gate、後續 Ticket、AB-1／AB-9 真實執行或整個 SPEC-PLN 記為已完成。

Verdict: PASS
