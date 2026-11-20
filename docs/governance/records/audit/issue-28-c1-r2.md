# Issue #28 — cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`；acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-CON v1（`derivation-spec-con.md` §3、§4、§6.0、§6.1、§7、§8，含 SPEC-VAL §4.3）及 SPEC-PLN 共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12）→ Issue #28（CON-1） |
| Subject BASE | `301cd50aa769229bc2802b27c7d8252153e4e913`（已含 R1 record） |
| Subject HEAD | detached HEAD `cbadc8108f79958e9b3adcada047fc6550fabf82`；correction `4038063`；`cbadc81` 僅更新 worklog |
| Audit kind | **R2 closure review，cycle 1**；不兼作 Spec Integration Audit |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期／工作位置 | 2026-11-20；本次專用 worktree `C:/Users/yotsu/AppData/Local/Temp/cx28r2` |
| R1 | `docs/governance/records/audit/issue-28-c1-r1.md`，R1 subject `052ebbc361266e489ed4e310ad3b29dc1ef072df`；R1-28-01：Medium／blocking |
| Run record | `docs/governance/records/run/run-20261120-oc1-run4.md`；Run 3 record 是前置脈絡，不是本次派工的 binding 證據 |

## 1. Assurance

### (a) 四項 independence properties

| Property | 本次滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次為 fresh Codex thread，未繼承 Executor 對話。第一個讀取的檔案是 R1 record；其後自行閱讀修正後原始碼、測試、契約、diff 與 git 歷史。Executor worklog 的結論只是待核對主張。 |
| Verifiable binding | 依 Bindings §3.3 O-6，由 **dispatcher** 核對本次 rollout 的全部 `turn_context`、model／effort／sandbox、session、turn 數、存取紀錄、唯一新增檔案及 record SHA-256；證據應記入 **Run 4 §6「#28 cycle 1 R2 dispatch／return」事件**，採用時引用該事件。**此 HEAD 的 Run 4 §6 只有事件 1～3；最後是 `run-20261120-oc1-run4.md:88` 的建立 Issues 事件，並無本次 R2 事件。不能捏造事件編號或宣稱核對已完成。** 見 NV-R2-28-BIND。 |
| Autonomous access | 自行在本 worktree 讀檔、以 `git show` 讀取 R1 subject、以 PATH 上的 `python` 執行兩輪完整 pytest 及獨立記憶體 probe。未存取 worktree 外路徑、私有資料或憑證；未呼叫 GitHub、網路服務或 LLM API；未另外執行 `experiments/` 腳本。 |
| Self-written record | 本 record 由本次 Codex 親自新增，沒有委派。實作、測試、契約與其他紀錄均未修改，未 stage／commit。Dispatcher 依 O-6 原樣回收並比對 SHA-256，不代寫或改寫結論。 |

四項 properties 的執行方式如上；可觀察 binding 核對仍須 dispatcher 回收後完成。本 record 的自述不能代替該核對，正式採用前仍須符合 Bindings §3.3、§3.6。

### (b) 實際模型與 model diversity

| Assignment | 實際模型的可用證據 |
| --- | --- |
| Executor | Run 4 快照沒有 #28 Executor dispatch／全程核對事件，因此 **實際模型的 dispatcher evidence：NOT VERIFIED**。Worklog §2（`:21`、`:23`）及 §11.1（`:301`）自述同一 `gov-executor`、agentId `a5055afc15f0c91a7`、`claude-opus-5-5`／`high`，correction 後自計 128 則；原文明說不是派工者核對，不能以此代替 run record 證據。 |
| Primary | 本次為 **Codex**。Bindings qualification 通過的固定 mapping 是 `gpt-6.1-sol`／`high`／`workspace-write`；mapping 不等於本次 runtime 已核對。實際 runtime 組合由上述本次 Run 4 R2 dispatch／return 事件承載；本 reviewer 未讀取 worktree 外的 rollout。 |

**no model diversity claim**。Bindings §5 未宣告 diversity 關係，也不以設定值或 Executor 自述推論實際模型差異。

## 2. Finding closure

### R1-28-01 — RESOLVED

- **原 severity／分類：Medium／blocking。** 契約依據為 SPEC-CON §4.2 DD-CON-2（`derivation-spec-con.md:91`）：錯誤訊息不回顯輸入值。
- **修正證據**：`src/moto_copilot/plan/tables.py:14` 的 `FixedTableKeyError` 繼承 `KeyError`；`:23` 的 `FixedTable` 實作唯讀 Mapping；`:37` 的查詢使用內部 mapping 的 `get` 與私有 sentinel，缺鍵時只以表名建立例外，沒有先捕捉含原鍵的 `KeyError` 再轉拋。15 個公開 mapping 都改用此類別；包含 `texts.py:77`、`:108`、`:133`、`:203`、`:224`、`:258`、`:285` 的文字表。
- **Reviewer 自行重現 R1 四個呼叫**（`python -`，只將本 worktree 的 `src` 加入 `sys.path`）：

  ```text
  reason_code_entry("SYNTHETIC_SENTINEL_7731")
    ValueError: reason_code is not in TB-2; context=None; cause=None
  REASON_CODES["SYNTHETIC_SENTINEL_7731"]
    FixedTableKeyError: 'the key is not in TB-2 REASON_CODES'; context=None; cause=None
  guidance(9, "SYNTHETIC_SENTINEL_7731")
    ValueError: (rule_id, reason_class) is not in TB-3; context=None; cause=None
  GUIDANCE[9, "SYNTHETIC_SENTINEL_7731"]
    FixedTableKeyError: 'the key is not in TB-3 GUIDANCE'; context=None; cause=None
  ```

- **獨立補充 probe**：掃描 `plan`、`plan.tables`、`plan.texts`、`plan.display` 的非私有容器，並遞迴檢查表內值；共 15 個 mapping、31 個序列（含 NamedTuple 列）、11 個不可變集合。使用自行選定的 `R2_CLOSURE_SYNTHETIC_a81f52`、`982451653`，以及含兩者的 tuple、float、bytes、frozenset、`None`、空 tuple 與 object 等 10 種缺鍵值。逐一檢查 `str`、`repr`、`args`、各 arg 的字串表示、`__context__`、`__cause__`；沒有 sentinel 或其識別片段，chain 均為 `None`。所有 mapping 的可雜湊缺鍵例外均為 `FixedTableKeyError`，同時為 `KeyError`／`LookupError`。另檢查三種不可雜湊鍵的 `TypeError`、序列的 `.index()` 與正負越界、容器寫入拒絕；合計 **632 個例外／不回顯檢查通過**。
- **唯讀與相容性**：逐表檢查 item assignment／deletion 皆為 `TypeError`，沒有 `clear/update/pop/popitem/setdefault/__ior__` 修改介面；現有鍵的索引、`get`、membership、items／keys／values、長度、dict equality 正常；缺鍵的 `get` 保留預設值語義。巢狀序列均不能 item assignment，集合為 frozenset。內容及順序與 R1 subject 的比較見第 3 節。
- **Required fix／owner**：原 finding 的必要修正已完成；無剩餘修正交付給 #28 Executor。

**新的 blocking findings：無。新的 non-blocking findings：無。** R1 對 C-1～C-5 的 dispositions 維持，不重新裁決、不增加本票 AC。

## 3. 實際執行的檢查與結果

所有命令均在本 worktree 執行；測試一律用 PATH 上的 `python`，未以虛擬環境 executable 路徑啟動，也未覆寫 `PYTEST_DEBUG_TEMPROOT`。環境 probe 斷言 `sys.executable` 與該暫存目錄都位於本 worktree。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse 301cd50`、`git log -5 --oneline` | 與檔首 SHAs 一致；順序是 R1 subject `052ebbc` → R1 record `301cd50` → correction `4038063` → worklog `cbadc81`。 |
| `git diff 301cd50..cbadc81`；另逐檔讀取 `src/moto_copilot/plan/`、新增測試及 worklog §11 | 完整 correction delta 僅涉及下列五檔；沒有無關功能或設計擴張。 |
| `git diff --stat 301cd50..cbadc81` | **5 files changed, 259 insertions(+), 16 deletions(-)**：worklog 80 行新增；`plan/__init__.py`、`tables.py`、`texts.py`；`tests/test_plan_con1.py` 113 行新增。 |
| `git show --stat --oneline cbadc81` | 只有 `docs/governance/records/worklog/issue-28.md`，80 行新增，record-only。 |
| `git diff --check 301cd50..HEAD` | exit 0。 |
| `git diff --name-only 301cd50..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments` | 空，exit 0；FM-6 的 16 檔、分析計畫及 experiments 全部未變更。 |
| `python -`：以 subprocess 取得 `git diff --name-only 301cd50..HEAD`，斷言檔名集合 | 恰為上述三個 plan 檔、本票測試及 worklog；其餘禁改路徑、既有其他測試與 `tests/conftest.py` 不在 diff。 |
| `git show 052ebbc:src/moto_copilot/plan/{tables,texts,display,__init__}.py`（由 `python -` 逐檔呼叫） | 在記憶體的獨立 module namespace 載入 R1 四檔，未建立或還原檔案。與目前四模組的 **105 個公開常數 binding** 逐一比較：mapping 的完整 items 順序、sequence 順序、集合內容、字串及 scalar 全部相同。15 個 mapping 的內容與順序均一致。 |
| `python -`：R1／HEAD 的 AST 定義比較 | R1 的 `tables.py` 3 個、`texts.py` 2 個、`display.py` 9 個 top-level 函式／類別，以及本票測試 70 個既有定義均完全相同；只新增 correction 的類別、helper、測試。`display.py` 全檔文字相同。 |
| `python -`：R1 sentinel 與公開容器獨立 probe | 第 2 節的四個呼叫、15 個 mapping、31 個序列及 11 個 frozenset 檢查通過；632 個例外檢查通過。 |
| `python -m pytest -q` | **5048 passed in 229.97s (0:03:49)**；exit 0。 |
| `python -m pytest -q -rxX` | **5048 passed in 227.69s (0:03:47)**；exit 0；沒有 xfail／xpass／skip 摘要。 |
| `rg -n 'xfail\|skipif\|pytest\.skip\|pytest\.mark\.skip\|importorskip\|unittest\.skip\|@skip' tests/`（以 regex alternatives 執行） | exit 1，零命中；另以 `python -` 對 tests 下 **32 個 Python 檔**作 AST Name／Attribute 掃描，`xfail/skip/skipif/importorskip` 零筆。 |
| `python -`：四個 plan 模組 AST import／call 檢查 | imports 僅自身模組及標準庫（新增 `collections.abc`）；無禁止 project／HTTP／LLM import、開檔、讀寫檔、動態 code 呼叫。另人工閱讀新類別，沒有 logging 或外部副作用。 |
| `python -`：四個 plan 檔 AST 字串、docstring 與 tokenize comments 的 E-7 掃描 | 七項禁詞全部零命中；人工閱讀新增程式／測試與 worklog delta，沒有新增產品表現或實驗宣稱，值均為合成 sentinel。 |
| `git diff --name-only 301cd50..HEAD -- docs/governance/records/audit/issue-28-c1-r1.md` | 空；R1 record 未改。 |
| `git diff --quiet`、`git diff --cached --quiet`、`git status --short`（寫 record 前） | 兩個 diff exit 0；status 空；沒有 stage／commit。 |

上述 `python -` 都是工具輸入的記憶體程式，沒有新增 probe／測試檔。初次 PowerShell 預設解碼與一次 Python stdout 編碼使中文顯示失真，均已以 UTF-8 重讀；失真輸出不作為契約閱讀證據，沒有修改來源檔。

閱讀依據包含 root `CLAUDE.md`、Bindings m3（O-6、qualification、§3.6／§3.7、assurance）、reviewer definition 的 R2 與紀錄要求、治理 §2.3／§3.8／§4.1～§4.7、Implementation Profile §6／§7、orch-default v2.2 §6／§7，以及檔首契約鏈的適用段落、高風險 decision §5、freeze preparation §1.2、PD-5 model decision。DESIGN／SPEC-001／SPEC-RESOLUTION 及既有測試只作本次 correction 的回歸脈絡，不重啟 R1 已接受範圍的全面審查。

## 4. CON-1 回歸與高風險核對

| 範圍 | R2 結論與證據 |
| --- | --- |
| AC(1)、AC(2)、AC(3)、TB-1～TB-7 | 全部公開常數與 R1 snapshot 的值及順序一致；原因代碼列、分類集合、指引與查表 helper 未變。原逐字比對、21 代碼、非法組合與唯讀測試全部隨兩輪 pytest 通過。 |
| AC(4)、AC(5) | 固定文字、format 欄位、RouteErrorText／ReasonCode 定義及格式化函式未變；原有測試未改，兩輪全數通過。 |
| AC(6)、AC(7)、DD-CON-1～3 | 新 import `collections.abc` 屬標準庫；AST／I/O／runtime import 與 E-7 測試均通過，獨立掃描亦通過；contracts 及版本常數未變。 |
| H-3 | 此次結果有實跑命令與 subject 對應；新增 sentinel 與結果不冒充 E1 Lite／E2 或真實騎乘表現。Correction 沒有新增取得保留行程、檔案 I/O 或外部服務的路徑；Executor mutation 主張的原始 evidence 不在本次可讀範圍，見下表。 |
| H-4 | 原因代碼、UNKNOWN／FAIL 語義、允許分類與 guidance 完整保留；表外直接索引仍是明確錯誤，沒有預設 PASS。唯讀 mapping 操作及巢狀不可變值已檢查。下游規則判定、組裝、Planner 與整合 gate 仍依 R1 boundary，未把本票測試解讀為其完成。 |

## 5. NOT VERIFIED／NOT RUN 與採用界線

| ID | 項目、原因與影響 | Required authority／owner |
| --- | --- | --- |
| NV-R2-28-BIND | 此 subject 的 Run 4 沒有 #28 Executor 全程核對、R1 回收或本次 R2 dispatch／return 事件；worklog 自述不是 dispatcher evidence。未越界取得 runtime logs。正式採用前須將本次實際 model／effort／sandbox、session／turn 數、存取核對、唯一新增檔及 SHA-256 記入對應事件，並核對 Executor 全程 binding。這是待完成的採用證據，沒有把它誤列為已驗證或新的 implementation defect。 | **dispatcher／Orchestrator**；Bindings §3.3、§3.6。本 reviewer 不代寫 run record。 |
| NV-R2-28-MUT | Worklog §7、§11.4 所稱 mutation 的原始 logs 不在本 worktree 的已提供證據內；未讀外部 scratchpad，未修改程式來重做 mutation。Closure 依獨立 probe、snapshot 比較與兩輪全套測試建立，沒有把 Executor 的 KILLED 自述當作本次實跑結果。 | **Executor**（如需採用該原始證據，由 dispatcher 回收）；本次不要求額外 mutation gate。 |
| NV-R2-28-REAL | 真實 GPX、私有位置、個人配速、天氣／加油站／路況的實際正確性與產品表現 **NOT VERIFIED**；不在 CON-1 targeted correction 的合成驗證範圍，且無私有資料授權。 | **acceptor**（RB-7；涉及外部資料另有 RB-3／RB-4）。 |
| NR-R2-28-LIVE | 真實 API／LLM、正式 E1 Lite／E2、下游產品整合 **NOT RUN／本次未涵蓋**；沒有相關呼叫或額外支出。W-CON-WX、W-VAL-R3、W-PLN-LIVE 等既有 boundary 不變。 | **acceptor**（真實資料、憑證、支出及正式執行）；**DA／相應 work item**（下游契約與整合）。 |

R1-28-01 已解決，沒有 correction 引入的新 blocking finding。R1 已接受的 AC 未發現回歸；C-1～C-5 維持 R1 處置。本 record 僅提供 #28 cycle 1 R2 的 closure 判斷，不宣告整份 SPEC-CON、OC-1 AB、phase acceptance 或 release gate 完成；dispatcher 完成上述 binding 核對後，才可依原樣 record 辦理正式採用。

最終交付僅新增本 audit record；受審 implementation／tests／worklog、index 與 HEAD 均保持原狀。最終狀態及本檔 SHA-256 另由 reviewer 寫入後的唯讀檢查與 dispatcher 回收核對承載。

Verdict: PASS
