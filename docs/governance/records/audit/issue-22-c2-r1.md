# Issue #22 — cycle 2 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-E1 v1（`derivation-spec-e1.md` §4、§5、§6.0、§6.6、§13）＋下述 DA requirements → Issue #22 |
| Subject | 專用 worktree，detached HEAD `6034aafcb9414ca1cfc153f23a3f17422a21921a`；BASE `46524b60fb2f8a69082875f034e003ddc52abffa` |
| Audit kind | **Ticket R1，cycle 2（full audit）；不是 Spec Integration Audit** |
| Role | `primary_reviewer`，Codex；依 Project Bindings m3 O-6／§3.3 派工 |
| 授權 | FA `ruling-20261119-issue22-c1.md` §3.2、§3.4 分支 (b)；DA `decision-20261119-issue22-qda3.md`（CL-E1-23）；run record §6 事件 55、56、57 |
| Cycle 1 subject／本次 delta | Cycle 1 `fdf027cc2d2d747be831dcdee3417ee45e187c61`；cycle 2 implementation `fd3cec9054e00d82984485ab25ff549e9802e69f`。完整 subject 一併涵蓋 `f81e7be`、`ebf86b2`、`5bca393` 的實作 |
| 日期 | 2026-11-19（Asia/Taipei） |

## 1. Assurance 與 independence

| Property | 本次滿足方式與可核對證據 |
| --- | --- |
| Independent context | Fresh Codex thread；沒有 Executor 或先前 Reviewer 的對話。從派工 pack 取得入口，自行核對原始碼、契約、歷史與測試；正式 records 中的 Executor／Reviewer 結論均為待驗證主張。未使用 subagent |
| Verifiable binding | 依 Bindings §3.3、§3.6，**由 dispatcher** 核對本 thread rollout 的全部 `turn_context`、當次可用性及存取紀錄，再記入 `run-20261118-oc1-run3.md` §6 的本次 cycle 2 R1 dispatch event。本 HEAD 的事件只到 **57**（Executor cycle 2 return），**尚無本次 R1 的事件編號或 binding 觀測**；不能把事件 49／53 的舊 Codex binding 當成本次證據，也不虛構事件 58。見 NV-1；正式採用本 record 前須完成此核對 |
| Autonomous access | 在本 worktree 自行讀取檔案、完整 base-to-HEAD／cycle 2 diff 與 git history；以 PATH 的 `python` 執行測試及記憶體內合成 probes／mutations。沒有存取 worktree 外的路徑、`data/`、`.env`、憑證；沒有網路或 GitHub 呼叫 |
| Self-written record | 本 record 由本 Reviewer 自行寫入，是唯一新增的非測試暫存檔；不修改實作、測試、契約、gates 或其他 records，不 stage、不 commit。Dispatcher 應依 Bindings §3.3 原樣回收並核對 SHA-256，不能改寫 verdict |

| Model assurance | 實際證據與限制 |
| --- | --- |
| Executor | Run record §6 **事件 57**：`gov-executor`，agentId `a8b81ab96546ec8aa`，dispatcher 觀測全部 266 則 assistant 訊息只有 (`claude-opus-5-5`, `high`)。本 Reviewer 引用該紀錄，未讀 worktree 外 transcript |
| Primary | 本次是 **Codex**。Bindings 的 qualified mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`；本次實際 model/version、effort、thread ID 與 rollout 的核對仍屬 dispatcher，未由本 record 自證，見 NV-1 |
| Diversity | **no model diversity claim**。Bindings §5 未宣告 diversity 關係；不同產品名稱或舊 dispatch 的觀測不能建立本次 diversity |

本 record 的技術 verdict 不取代 dispatcher 的 binding validity 核對；也不等於 Ticket 結案、Spec Integration Audit closure、DA phase acceptance、真實解封或 release 授權。

## 2. 契約、範圍與 subject identity

核對的契約：OC-1 AB-10、AB-11、AB-13、§4.2；SPEC-E1 §4 的 AP-8、RE-1～RE-3／RE-6、FM-1～FM-8、IS-1～IS-7；§5 G-10／G-13；§6.0 E-1～E-7、§6.6 AC(1)～(7)；§13 適用的 CL-E1-1～CL-E1-23。額外 requirements 逐項取自：

- `decision-20261118-issue17-c171.md`：R-22-1～3。
- `decision-20261118-issue18-c181.md`：R-22-4。
- `decision-20261119-issue18-qda.md`：R-22-5。
- `decision-20261119-issue18-qda1-escalated.md`：R-22-6／CL-E1-7。
- `decision-20261119-issue19-qda.md`、`decision-20261119-issue19-c196.md`：E1-3 的來源保證；未對 #22 加新要求。
- `decision-20261119-issue21-qda.md`：R-22-7／CL-E1-15～17。
- `decision-20261119-issue22-qda.md`：R-22-8～13、AR-22-1～5／CL-E1-18～21。
- `decision-20261119-issue22-qda2.md`：R-22-14～18／CL-E1-22。
- `decision-20261119-issue22-qda3.md`：R-22-19～21／CL-E1-23。
- FA `ruling-20261119-issue22-c1.md` §3.2 的結果與 closure evidence；cycle 1 R1、R2、Alternate records。

治理採用 `project-bindings.md` m3、Primary role definition；package 本文 §2.3、§3.8、§4.1～4.7，Implementation Profile `default-v2.md` §6～7、orch-default `references/orchestrator-contracts/default-v2.2.md` §6～7；高風險 decision §5。另閱讀 DESIGN §5、§6.2，以及 closed modules 的相關介面與資料流：E1-2 `freeze_manifest.py` 的 hash／grammar／strict parser／FM-8、E1-3 `freeze.py` 的合成 freeze 流程、E1-5 `geometry.py` 的 trimming／overlap／landmark passes／segment rows、E1-4 的 import／`timed_rows` 依賴，以及 ingest 的 GPX、`IngestParams`、`build_rows`／`to_public`、名稱與 link checks。這些依賴未修改。

Issue body 以使用者提供的全文為準；不呼叫 GitHub。其指定 SHA-256 `0ceb5ac5d71a4777ff54334aeb95a2e4943793a2c2c621512f007f3bddaa83f0` 與 run record §4／worklog 的識別一致；未取得外部原始 body file 重新核對 bytes。

`git log --oneline 46524b6..6034aaf` 有 25 個 commits。只有四個 implementation commits（`f81e7be`、`ebf86b2`、`5bca393`、`fd3cec9`）碰到兩個受審檔案；其他 commits 僅改 `docs/governance/records/**`。完整 diff 共 12 檔，4763 insertions、1 deletion；其中實作／測試為新增 754／1827 行。已取得完整 `git diff 46524b6..6034aafcb9414ca1cfc153f23a3f17422a21921a` 與 `git diff fdf027c..6034aafcb9414ca1cfc153f23a3f17422a21921a`，以 hunk／路徑擷取定位後閱讀原始內容與 cycle 2 code diff，未以 Executor 摘要代替。Cycle 2 僅增加相關 guard、stage safety net、地標字元檢查與新測試；既有測試斷言未刪弱。

`git diff --exit-code fd3cec9..6034aaf -- experiments tests src` 無輸出、exit 0。磁碟檔案經 CRLF→LF 正規化後等於 HEAD blob；規則 T SHA-256：

| 檔案 | SHA-256（規則 T） |
| --- | --- |
| `experiments/e1_lite/holdout_eval.py` | `3504e167a9ade3dca57ff57666c0608803966f73d4dc276a7034f7fd6b88c75d` |
| `tests/test_e1_holdout_eval.py` | `9e7b863b271bbfa657e66a8caefbf048b84f4b228213f70a42085a16a79f2761` |

FA／DA qda3 records 的規則 T hash 分別重算為 `de81f081c48958c9e400412986dbcd104f34bcfc0ba444fdb377b24603490223`、`da254ddf07628987e8dcdb3782cef1bfe9e9bd1bfc72cb46d3cb624a2a12b349`，與事件 55／56 相符。

## 3. 本 Reviewer 實際執行的檢查

所有命令在本 worktree。Interpreter 使用 PATH 的 **`python`**；未用 `.venv/Scripts/python.exe` 呼叫，未改 `PYTEST_DEBUG_TEMPROOT`。環境檢查顯示 `sys.executable` 位於本 worktree、既有 pytest temp root 位於本 worktree `.venv/tmp`。下列 tmp 路徑只用於派工明確允許的合成測試。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git status --short`、`git rev-parse HEAD`、`git rev-parse 46524b6` | 開始時乾淨；HEAD／BASE 與檔首一致 |
| `git log --oneline 46524b6..6034aaf`、完整兩個 `git diff`、`git diff --stat`／`--exit-code`、`git show --format=full --stat fd3cec9` | 範圍如 §2；implementation commit body 明寫 R2-22-01、FA ruling、R-22-19／CL-E1-23；worklog 在獨立 record commits；符合 FA 封閉清單 |
| `git diff --check 46524b6..6034aaf` | 無輸出，exit 0 |
| `python -m pytest -q` | **3594 passed in 89.72s (0:01:29)**，exit 0 |
| `python -m pytest -q -rxX` | **3594 passed in 77.86s (0:01:17)**，exit 0；沒有 skip／xfail／xpass 摘要 |
| `rg -n 'xfail\|skip' tests/` 及逐一解析 `tests/**/*.py` AST | rg 只有一般文字與測試名稱中的 skipped；AST 的 skip／skipif／xfail 屬性與 pytest 相關直接匯入均 **0**，沒有停用測試 |
| `git ls-files -z` 的結果在 Python 記憶體中比對禁止 pattern，只輸出計數 | `.env`、`*.key`、`*.gpx`、`*.fit`、`data/raw/`、`data/private/`、`data/bmw/` 合計 **0**；沒有輸出或存取這些路徑 |
| 明確路徑的 `Get-Content -Encoding UTF8`／`rg -n`／AST／hash 核對 | 覆蓋 §2 與以下 source／test 證據；最初 PowerShell 預設解碼不正確處以 UTF-8 重讀。探索時誤寫的 orch 檔名與 PowerShell wildcard 查詢失敗已改用實際檔名／`rg -g`，未用缺失輸出推論通過 |
| `@'…'@ \| python -`，記憶體 mutation harness，內部 `pytest.main(['-q','tests/test_e1_holdout_eval.py','-k', selector,'-p','no:cacheprovider'])` | 下述 **15 個 mutants 全部被既有測試偵測**；只對已載入 module 的函式 AST 作 `compile`／`exec`，每輪恢復原綁定，未改 source files |
| `@'…'@ \| python -`，額外合成 probes | 未使用的 surrogate 地標、兩個發布點的真實 `json.dumps` TypeError、兩個發布點的真正讀回 bytes mismatch；結果見 §5 |
| Source bytes hashes，mutation 前後比對 | 兩批 mutation 的 `source_bytes_unchanged=True`；檔案仍等於 §2 的 HEAD |
| `Path('experiments/freeze').exists()` | `False`；沒有建立該目錄 |

最初另啟動過一次 `python -m pytest -q`，工具只保留中途進度；未採其未知完成結果作 evidence。上表的 -q 是另一次取得明確 exit 0 與完整收尾的執行；不把未取得的結果補寫為 PASS。

合成 probes 透過 `test_e1_holdout_eval.base.__wrapped__`、E1-3 與 `Workspace` helper，在 `.venv/tmp/audit22c2-*` 產生捏造 GPX／freeze／archive，沒有額外 reviewer script file。以替身封鎖 `socket.socket` 與 `socket.create_connection`；同時計 `read_gpx` 呼叫與 Python audit hook 的 GPX open。沒有以任何真實資料路徑執行 `holdout_eval.py`，沒有執行 experiments 的 script entry point 或其他實驗腳本。這些數字只證明程式行為，**不是 E1 Lite 結果**。

## 4. 完整 AC 與 invariants 核對

下表測試均在本 Reviewer 的兩輪完整 pytest 中通過；檔名未另註者為 `tests/test_e1_holdout_eval.py`。

| 條款 | 獨立判定、source 與實際測試 evidence |
| --- | --- |
| AC(1)、IS-4／IS-5 | **PASS**。`holdout_eval.py:448` `_holdout_results`、`:424` `_check_rows`、`:655` archive 組合；`test_ac1_a_synthetic_run_writes_the_archive_with_every_is5_field`（`:379`）、`test_ac1_the_holdout_rows_pass_contract_1_private_public_and_pair`（`:399`）、`test_ac1_familiarity_and_segments_are_e1_5_results_against_the_pace_trips`（`:415`）。IS-5 全部欄位、manifest 規則 T hash、holdout count/hash、+08:00 created_at、familiarity／子軌跡／RE-6 列皆核對；私有、公開、成對 contract 1 驗證無違反，角色都是 holdout。無地標與 route_id 案例亦通過 |
| AC(2)、IS-2、FM-8 | **PASS**。`:601` 起在任何 `_points` 前呼叫 E1-2、地標、version、角色／count/hash、empty reference 與 entry checks。`test_ac2_a_manifest_or_freeze_check_that_fails_refuses_before_any_gpx`（`:525`）涵蓋格式／user-version／表檔 bytes 和換行／missing／plan／code scope 等；`:538` version；`:576` 角色、交集、count/hash；`:582` 只改 count；`:647`～`:756` 地標／strict JSON／empty references。全經 `refused()`（`:347`）同時斷言 **read_gpx=0、GPX audit open=0**。FM-8 的 header／contracts／pace rows／trip set／plan／code 保證來自讀過的 `freeze_manifest.verify_freeze:865`，未由另一 parser 繞過 |
| AC(2)、IS-3 檔案識別 | **PASS**。`:394` `_check_entries` 只 list 名稱，以 ingest 的 `source_key`、`pace_name_problem`、`pace_link_problem` 檢查；後者 lstat 拒絕 symlink、reparse、nonregular、nlink≠1。`:770`～`:839` 的 exact-name／subdir／missing／雙 hard link／link metadata／重複 source／非開啟角色 alias／short-name 測試皆拒絕、兩計數皆 0。真實 hard link 有實測；symlink／reparse metadata 以替身驗證，未聲稱已建立真實 symlink |
| AC(3)、IS-3 | **PASS**。`test_ac3_excluded_and_other_entries_are_never_opened_or_stat_ed`（`:844`）監測 `os.stat`、`os.lstat`、short-name 查詢、audit open 與 read_gpx；excluded、其他角色及不在 research table 的 pace entry 皆沒有被碰。讀取序列恰為表頭 pace trips 再 holdout，每檔一次。`:877` 另證明 references 只來自研究用表頭 |
| AC(4)、IS-5 | **PASS**。`:896`、`:909` 成功後同參數 API／CLI 再執行均在 GPX 開啟前拒絕，archive bytes 不變；`:588` 與 `:1036` 的檢查後同名檔出現案例也不覆寫。失敗後的重跑另見 §5 |
| AC(5)、IS-4、CL-E1-20 | **PASS**。`:1610` AST 檢查沒有四個建表函式、直接 pace／metrics imports 或替代 JSON parser；`:1631` 對 **所有已載入模組中綁到四個原函式物件的名稱**作 identity replacement，`:1647` 核對至少五處命名空間的綁定數並觀察無呼叫。合法間接 import chain E1-5→E1-4→pace 存在；未誤判為不許載入任何間接模組。`:1666` 全工作區快照證明只有兩個 archive-folder finals 新增、所有原 bytes 不變 |
| AC(6)、IS-5、H-2 | **PASS**。`:1676`／`:1688` CLI 正常執行，stdout **恰有兩個趟數與 archive SHA-256 三行**，hash 由 final 真正讀回；`:1713`、`:1730` 錯誤／argparse 不回顯值。發布／content-failure 測試檢查 stdout 為空或固定三行，stderr 不含 trip_id、座標、日期時間、檔名／路徑。archive／opened record 只寫 caller archive folder；location checks 拒絕 frozen folders。其版控外性依 CL-E1-21 是 caller 保證，沒有自行加入 git 判定 |
| AC(7)、DD-E1-6 | **PASS**。`:1778` 比較 verified manifest 的 data_origin 與 archive；synthetic 標題有明確標示。把合成副本改標 real 的案例只是 carry-through 測試，資料仍合成，不構成真實執行或結果 |
| IS-1、IS-6／IS-7、G-10／G-13 | **本 Ticket 範圍符合**。唯一 GPX 呼叫在 `holdout_eval.py:418` `_points`，由已核對 references／holdout 控制；不新增其他入口。說明明寫真實執行就是 acceptor 的解封、E2 archive 未定前不得真實執行。未新增 E2 部分、route engine acquisition 或報告，未宣告正式執行 ready；整個 Spec 的唯一入口整合核對仍屬後續 SIA |

FM-1～FM-8 的定義沒有被 #22 重寫；它只讀 E1-2 核對的清單與資料。AP-8 reference set 與 RE-1 地標來源按契約帶入 E1-5，沒有重新選閾值。CL-E1-23 的「開啟前可知、之後會寫出的值」已逐項盤點：manifest identity／origin／count/hash 有 E1-2 封閉 grammar；ingest_version 預先相等；trip_id／route_id 有 contract 1 ASCII patterns；format／title／created_at 是常數或程式產生；landmark name／source 新增 scalar check；其餘數值來自 holdout 或開啟後計算，失敗按階段回報。不需再補語義或變更 Must 範圍。

## 5. Cycle 1 findings closure 與 FA／DA 要求

### R1-22-01：RESOLVED；沒有復發

`_publish`（`holdout_eval.py:503`）只用 `xb` 開 `.partial`，完成 write、flush、file fsync、close 後才在 `:524` 用 `os.link` 建立 final；`:529` 只移除本次 staging，`:531` 讀回 final 核對規則 B。未成功建立 staging 的分支不清除任何既有檔；final 從不開啟寫入或刪改。這確實避免原 finding 的「最終名稱下先出現 128 bytes 部分 archive」。

`test_r22_16ab_*` 寫入 128 bytes 後真實 ENOSPC、以及 flush／fsync／close 失敗；`_16c` 不支援 link／同名檔競爭、`_16d` staging 清除失敗、`_16e` 成功但 staging 殘留、`_16f` opened publication 各失敗、`_16g` final readback mismatch 全部通過。Fault handle 委派實際檔案寫入，從真實 staging stat 取得大小，並非在 writer 前直接拋錯。`_rerun_is_refused:1210` 逐一驗證相關 holdout-opened 案例的同參數 **API／CLI 再執行都是 0 read_gpx、0 audit GPX open，opened bytes 不變**。

`test_r22_17a_*` 核對兩 finals 各 nlink=1、沒有 staging、fsync→link 順序與 final 規則 B hash；`_17b` 四個名稱各自單獨存在時都拒絕、既有 bytes 不變；`_17c` AST／runtime spies 核對只 unlink staging、final 僅 link 建立、沒有 rename／replace／move／truncate 或 final 寫入模式。CLI 正確區分未寫出、別人建立的 final、已寫但不符、staging 可能殘留；archive 僅 staging 移除失敗時 exit 0 加固定警告，opened 的同類失敗不開 holdout。

### R2-22-01：RESOLVED；沒有復發

兩個發布點（`:631`、`:664`）均在同一 try 裡先 `_encoded` 再 `_publish`，捕捉 `_PublishError` 與 CONTENT_ERRORS（ValueError 含 UnicodeEncodeError、TypeError、RecursionError、OverflowError）。Content failure 時還沒有 staging／final；opened 回 `pace_only/opened_record_failed`、archive 回 `holdout_opened/write_failed`，notes 與 CLI 符合 CL-E1-19／22。Fresh HoldoutRefused 在 except 外建立，不保留 content exception 的 `__context__`／`__cause__`。

| FA／DA closure evidence | 本次核對結果 |
| --- | --- |
| FA §3.2 closure (1)，經 DA qda3 §4 改為 preflight refusal | `test_r22_20_a_landmark_string_with_a_surrogate_is_refused_before_any_gpx:1417` 三個案例：name high／low surrogate、source surrogate；**純 ASCII JSON escape 經 E1-3 freeze**，strict parser 可解析，E1-5 證明地標會落在所選路段；API／CLI 在 0 GPX 時拒絕、原因 landmarks，沒有 opened／archive／staging 或值外洩。`:1445` paired escape＋中文名稱接受並真實進 archive |
| FA closure (2)：archive allow_nan=False 及 UTF-8 failure | `test_r2_22_01_an_archive_content_that_cannot_be_written_fails_with_the_holdout_stage:1479` 分別把 NaN 放入真正 overlap 結果、把 surrogate 放入真正 selected segment 結果。`_recording` 呼叫真正 json.dumps／_encoded 並觀測 **ValueError／UnicodeEncodeError**，不是 writer 呼叫點直接拋替身例外。API stage／reason／notes、無 context、final／staging 不存在、opened 保留及 API／CLI 重跑 0 GPX 全部通過；另一合成副本 CLI 的第一次失敗完整寫明 holdout 已開啟、無 archive、opened 留存 |
| FA closure (3)：opened content failure | `test_r2_22_01_an_opened_record_content_that_cannot_be_written_opens_no_holdout_gpx:1533` 只替換 read_manifest 的 hash 回傳值，把 inf／不可編碼字串放入內容；真正 dumps／encode 拋錯。API／CLI 均 pace_only，只開 9 pace GPX、0 holdout，archive folder 為空，沒有原 exception context |
| FA 結果 (4)：其他失敗仍有 stage | `evaluate:563` safety net 依 progress 包裝 unexpected_failure；`:1575` 三個階段的 RuntimeError probes 通過，訊息只保留型別，沒有路徑／代號／小數或 context。不是用這類注入來冒充上述真正 content failure evidence |
| FA closure (4)、(6)、(7) | Cycle 2 保留既有測試斷言；兩輪 full suite 全數通過；worklog §13.1 明確認錯並指出舊 subject 的「每個失敗都有階段」曾不成立，§13.2 更正目前行為。說明與目前 source 相符；E-1～7 見 §6 |
| FA closure (5)、R-22-21 mutation | 本 Reviewer 自行重現指定六種 mutation 全被抓到，見下表；未依賴 worktree 外 scratchpad |
| FA closure (8) | `fd3cec9` 只有 code／test，message body 引用 R2-22-01、FA 與 DA qda3；`e4621df`／`6034aaf` 為 record-only。E1-2／E1-3／geometry 等 closed modules 不變 |

額外 probes（本 Reviewer 自行執行，非新增測試檔）：

| Probe | API 實際觀測 |
| --- | --- |
| 把 surrogate 放在不會被選中、位置遠離軌跡的合成地標 | before_gpx／landmarks；read_gpx=0、audit open=0；證明拒絕不依是否被路段用到 |
| opened 內容的不可序列化 object | 真正 json.dumps TypeError → pace_only／opened_record_failed；9 GPX reads／9 audit opens，全為 pace，0 holdout；無 cause／context |
| archive 內容的不可序列化 object | 真正 json.dumps TypeError → holdout_opened／write_failed；12 reads／12 audit opens（3 holdout）；重跑 API 0 GPX、opened bytes 不變；無 cause／context |
| opened final 的 read_bytes 回傳原 bytes 加空白，hash 函式保持真實 | pace_only／opened_record_failed；9 pace、0 holdout，final 保留；重跑 API 0 GPX、opened bytes 不變 |
| archive final 同樣注入真正讀回 bytes 差異 | holdout_opened／archive_mismatch；12 GPX（3 holdout），兩 finals 保留；重跑 API 0 GPX、opened bytes 不變 |
| `_has_surrogate` 全範圍 | U+D800～U+DFFF **2048** 個碼位全拒；鄰界與 U+10000／U+10FFFF 等 scalar 值不誤拒 |

### 自行重現的 mutation evidence

下列均只在記憶體改函式，focused tests 的 **失敗是預期的偵測成功**，不是 HEAD 的失敗；結束兩個 harness 均 exit 0、source bytes 不變。

| Mutant | 抓到的測試／結果 |
| --- | --- |
| Archive guard 縮回只捕捉 _PublishError | `test_r2_22_01_an_archive_content*`：2 failed |
| Opened guard 縮回只捕捉 _PublishError | `test_r2_22_01_an_opened_record_content*`：2 failed |
| Archive content failure 錯標 pace_only | `test_r2_22_01_an_archive_content*`：2 failed |
| 移除 surrogate check | `test_r22_20_a_landmark_string*`：3 failed |
| 只檢查 name、不檢查 source | 同上：1 failed、2 passed |
| 把 >U+FFFF 的 paired scalar 也誤拒 | `test_r22_20_paired_escapes*`：1 failed |
| 直接寫 final | `test_r22_17c*`：1 failed |
| 以 os.replace 發布 | `test_r22_17c*`：1 failed |
| 以 os.rename 發布 | `test_r22_17c*`：1 failed |
| 不移除 staging | `test_r22_16ab*`：4 failed |
| IS-2 忽略兩個 partial names | `test_r22_17b*`：2 failed、2 passed |
| 隱藏 archive staging-left note | `test_r22_16d*`：1 failed |
| Opened 繞過 staging | `test_r22_17a*`：1 failed |
| 省略 file fsync | `test_r22_17a*`：1 failed |
| 省略 readback hash 不符檢查 | `test_r22_16g*`：1 failed |

### R-22-1～R-22-21 逐項結論

| ID | 判定與 evidence |
| --- | --- |
| R-22-1 | 符合；規則 T manifest hash、規則 B final archive hash、LF UTF-8、sort_keys／allow_nan=False；`test_r22_1_*`、AC(1)、§5 publication checks |
| R-22-2 | 符合；verify_landmarks_file＋同份 parsed bytes 再 hash；`:656`、`:660`、`:673` 及 null／hash tamper cases，全部 0 GPX |
| R-22-3 | 符合；`:475` CRLF manifest 同 hash、`:647` 地標 byte change、`:652` null manifest 卻提供檔皆拒 |
| R-22-4 | 符合；`:1795` manifest／兩 tables 各讀一次、`:1813` reference IDs 確取 VerifiedFreeze；沒有自行再 parse tables |
| R-22-5 | 符合；strict parser、1e999／duplicate／BOM cases，寫出 allow_nan=False／LF；AST 不另用 json.load(s) |
| R-22-6 | 符合；只經 E1-2 functions、helper 用 E1-3、檔名符合 FG-8（`:1826`）；CL-E1-7 封閉 grammar 自動承接 |
| R-22-7 | 符合；`:756` empty trip_ids 0 GPX、`:415` 每趟 familiar／unfamiliar；不另設 null 層 |
| R-22-8 | 符合；`:309` 拒絕 empty landmarks、說明引用 CL-E1-18，沒有 provisional 規則 |
| R-22-9 | 符合；LANDMARK_CONTENT 全部拒絕類別經 E1-3 freeze 後 0 GPX；`:740` 端點／整數座標與順序接受案例 |
| R-22-10 | 符合；opened 時點／精確鍵集合、兩 finals 加兩 partials 檢查、三 stages、final 不刪改；publication 現依 CL-E1-22 |
| R-22-11 | 符合；`:925`～`:1054` 成功、opened-only refusal、pace failure、三類 holdout failure＋rerun、opened write failure |
| R-22-12 | 符合；`:1631` 全 loaded namespace identity replacement、`:1647` 數量／呼叫斷言 |
| R-22-13 | 符合；worklog §10 的裁決／E-2／修改理由／self-verification；相關行為測試通過。原 scratchpad 的整批 mutation 執行未重新取得，見 NV-3 |
| R-22-14 | 符合；共用 publication function、順序／failure reporting／文字格式及 source 說明，見 §5 |
| R-22-15 | 符合；四名稱 lexists，任一單獨存在都在 0 GPX 拒絕 |
| R-22-16 | 符合；(a)～(g) 真正 handle／os 失敗路徑、殘留／競爭／mismatch／重跑 evidence，見 §5 |
| R-22-17 | 符合；成功兩 finals、nlink、LF／hash、四名稱、AST／runtime final 不改寫 |
| R-22-18 | 符合；worklog §12.2～12.6 有修正／E-2／完整 pytest／mutation 記載；本次另自行重現 publication mutants，見 §5／NV-3 |
| R-22-19 | 符合；`:281`／`:323` name、source 逐碼位 scalar check，開啟任何 GPX 前、reason landmarks、訊息固定；不是使用 codec 隱藏替代字元 |
| R-22-20 | 符合；三拒絕與 paired／中文接受案例，實際選到地標的證據；另外自行測未用地標與全 surrogate range |
| R-22-21 | 符合；worklog §13.1、§13.3～13.6 記載 CL-E1-23／分支 (b)、E-2、指定三個 mutations 與最終 pytest；本 Reviewer 也自行偵測指定三個 mutants |

CL-E1-18～23 皆按最新裁決核對，未把較舊描述凌駕新裁決；未發現新的 design ambiguity。

## 6. E-1～E-7 與 H-2／H-3 最低核對

| Evidence | 判定 |
| --- | --- |
| E-1 | Worklog §13.4 有完整 `3594 passed` progress／收尾輸出；§2 確認該 implementation 與本 HEAD 相同。Reviewer 兩輪實測均 3594 passed、無 skip／xfail／xpass、無 markers |
| E-2 | Worklog §6、§10.4、§12.3、§13.3 的逐 AC／R 對照存在；實際讀測試及 source 核對，包含 R2-22-01／FA／R-22-19～20。測試覆蓋沒有只依 summary 判定 |
| E-3 | `tests/test_e1_holdout_eval.py:151`～`:274` 是公式產生軌跡、2000 年佔位時間、捏造 trip codes／地標；來源清楚，不是真實軌跡。Diff／records 裡的 probes 也以同一類合成來源標示；沒有嘗試匹配真實 holdout hash。Reviewer probes 同樣如此 |
| E-4 | `no_network:93` autouse fixture 封鎖 sockets；source 沒有網路請求。Reviewer probes 也封鎖；沒有用網路 tools |
| E-5 | 新 Ticket 的初版沒有改其他既有測試；cycle 1 測試調整理由在 §10／§12，與 publication 規則修訂相符；cycle 2 只加新測試與說明，沒有弱化斷言。完整 suite 包含 B1／R1 integration tests，皆通過 |
| E-6 | Executor 在 §6、§10.6～10.7、§12.5～12.6、§13.5～13.6 有 H-2／H-3 self-verification；本 Reviewer 另外檢查以下 minimum checks、執行 fault tests／15 mutants，不把 Executor 自驗當 audit。未重現其全部 scratchpad mutations，明列 NV-3 |
| E-7 | Source／test／worklog 把 synthetic 與正式結果區分，heuristics 事前寫定而未宣稱 validated；沒有 P90／覆蓋率保證、優於 Google Maps 或 Spike 數字冒充結果；真實執行標 NOT RUN。舊 cycle 行為的問題在 §13.1 已明確更正 |

**H-2 逐項：**

- Tracked-file gate 的禁止 pattern 命中 0。Diff 中新增數值、軌跡與地標可追溯到公式／合成 probes，沒有新增公開真實 GPX fixture。
- 沒有向第三方傳送 GPX／derived location 的路徑；stdout／stderr／argparse 不帶私有值。私有 rows／points 依 IS-4 留在 caller 私有 archive；opened 不含 trip identity／位置，唯一日期時間是本次 created_at。
- 隱私裁切直接承接 frozen `IngestParams` 的 2 km trimming；`tests/test_ingest.py:41` 的 `test_trim_removes_the_requested_distance_from_both_ends`、`tests/test_e1_geometry.py:102` 的 trimmed-track 對照，以及本 Ticket AC(1) rows／subtrack 對照，在 full suite 皆通過。**錨點代換在本 Ticket 不適用**：沒有生成對外路線端點或公開路線，沒有發送位置；地標來源依凍結檔，不能把本 audit 寫成產品端錨點代換已完成。
- 真實路徑、真實資料與封存目錄需私有授權者 NOT VERIFIED；沒有為了 gate 去存取它們。

**H-3 逐項：**

- 未核對凍結清單之前沒有 GPX 入口；FM-8／IS-2 拒絕有兩種 0-open counters。Holdout 第一次嘗試前必有已發布且核對過的 opened record。
- R1-22-01、R2-22-01 的失敗狀態與 CLI 陳述均有本次實測；所有 holdout-opened failure 的既有 regression cases 皆拒絕同參數重跑。AR 保留事項未被錯寫為自動修復／重試授權。
- 程式沒有調整 pace／threshold 的路徑；來源 code／freeze bytes 維持不變。Synthetic outputs 有標示，技術檢查與 Spike 不當作 E1 Lite／E2 數字，沒有完成真實 freeze／實驗的宣稱。
- **E1 Lite 真實執行 NOT RUN**。G-10、G-13、W-E1-RUN 沒有被本 audit 的 PASS 解封。

## 7. Findings、concerns 與 disposition

**本次沒有新增 blocking finding；R1-22-01 與 R2-22-01 均 RESOLVED。沒有新增需修正的 non-blocking implementation finding。**

| 識別／分類 | 證據、判定與所需處理 |
| --- | --- |
| C-R2-22-01（沿用）；Low／non-blocking | `_publish:520` 只有 file fsync，`:524` link／`:529` staging unlink 沒有 directory fsync。FA §3.6 明確不納入 cycle 2 rework。**Disposition：tracked operational limitation**；本 Ticket 無 required code fix，不宣稱任意 crash／斷電後 opened record 的 durability PASS。Owner：Orchestrator 將此帶入 SIA／W-E1-RUN；DA 如需宣稱 crash operating envelope 時釐清；acceptor 決定真實目錄、驗證與故障後處置。未變成已接受的新工作，不延長 cycle |
| Executor §13.7 unexpected_failure concern；非 finding | `evaluate:563`～`:579` 同時帶 stage、fixed notes、reason 與 type name，CLI 用 `stage_text`；不是 cycle 1 的裸 `failed (<type>)`。三個 stage 的測試及真正 content-failure tests 都通過。**判定充分**：FA §3.2 結果 (4) 允許在封閉清單內補足此類 stage；契約未要求帶原訊息或 stack，而那會增加值外洩。無 required fix，owner 無新增 |
| C-22-6（既有介面交接）；non-blocking tracked item | Archive 結構符合模組說明／worklog D-22-8，opened 是另一 format；不能當作 report 已接受兩檔。Owner #23 Executor／Orchestrator 在後續整合以這個輸入契約承接；不增加 #22 範圍 |

**AR-22-1～AR-22-5 均未由 code 或 texts 代決定：**沒有授權任何真實執行或再執行（AR-1）；沒有允許 holdout 第二次讀取（AR-2）；沒有在真實開封後批准改 code／新 freeze（AR-3）；沒有刪改兩 finals、清除真實殘留或改用另一真實 archive folder（AR-4）；沒有替無 archive 的真實報告產生結果或決定後續處置（AR-5）。Only-this-run staging unlink 是 CL-E1-22 的明文範圍。合成副本測試使用獨立目錄與上述保留權限無關。

## 8. NOT VERIFIED 與後續 authority

| ID | 未驗證事項／原因 | Required authority／owner |
| --- | --- | --- |
| NV-1 | 本次 dispatch 的實際 model/version／effort／sandbox、fresh thread 身分與完整存取紀錄、record 回收 hash；HEAD 的 run record §6 只到事件 57，尚無本 R1 dispatch event。本 Reviewer 不讀 worktree 外 rollout，不能自行補其事件編號或保證觀測結果 | **Dispatcher／Orchestrator**，依 Bindings §3.3、§3.6 在採用前核對並寫入本次 event；不符則不得採用為 formal audit |
| NV-2 | 真實 GPX／角色／holdout 清單 hash、真實地標是否符合 CL-E1-23、真實裁切／檔名／short names、真實輸出目錄的版控外性及 hard link／fsync／crash 行為；無私有資料授權，沒有嘗試取得。真實 E1 Lite NOT RUN，G-10／G-13／W-E1-RUN 仍需各自條件 | **acceptor**（RB-7、OC-1 §4.2、AR-22-1～5）；G-E2 定義由相應 DA；不以合成測試替代 |
| NV-3 | Executor §13.5 所述 81 種 mutation、80 個被抓到及更早整批 mutation 的原始腳本／輸出在 worktree 外 scratchpad；本次未取得或重跑全部。已閱讀 self-verification 記載，本 Reviewer 自行重現 FA／DA 指定六種及 publication 九種，有獨立 evidence，未聲稱驗證整批 81 種或偽造 evidence mutant | Executor 原 self-verification 紀錄；若要額外原始 evidence 由 Orchestrator 取得，不需私有 ride data，也不是本次 blocking gap |
| NV-4 | 整個 SPEC-E1 最終整合、#23 對同一地標案例的接受／拒絕一致、report 的 archive 消費、Spec-level AB closure／phase acceptance | 後續 **Spec Integration Audit／DA**；本 record 是 Ticket R1，沒有作上述 verdict |
| NV-5 | 外部 Issue body 原始 bytes 與平台實際內容；此 audit 使用 pack 提供的全文和 run record 已記的識別，未呼叫 GitHub | Dispatcher 既有 Issue 建立／pack evidence；本次不需網路 |

交付限制：只新增本 audit record；測試與合成 probes 的 git-ignored 暫存資料位於 worktree 內。沒有修改／stage／commit 任何其他檔案。Audit closure 以本 record 與有效 binding 為依據；其他 completion predicates 仍由相應角色核對。

Verdict: PASS
