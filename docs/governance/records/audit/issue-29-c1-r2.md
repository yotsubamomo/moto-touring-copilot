# Issue #29 — cycle 1 R2 closure review

| 項目 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-CON v1（`derivation-spec-con.md` §3、§4、§6.0、§6.2、§7、§8、§13 CL-CON-1／2；Issue 引用版本 `284e33b`），連同 SPEC-PLN 共用 boundary（`derivation-spec-pln.md` §3、§4.10、§5、§9.2、§12）→ Issue #29；修正另依 `decision-20261120-issue29-qda.md` R-29-1～3 |
| Subject | 本專用 worktree 的 detached HEAD `a7f68f60f00000819a282d5d47e783d1f6e13660`；BASE `9370ce0bf5b6293d360f7f8e87cbef93051a0fff`。Correction `5341fad`；`c167da7` 只改 run record；`a7f68f6` 只改 worklog。R1 subject `854707a38af5c9de3bf6eb8b233e9559f80dfc1d` |
| Audit kind | **R2 closure review，cycle 1；不是第二次全面 R1，也不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期／高風險 | 2026-11-20；H-2、H-3、H-4 |

## 1. Assurance 與 independence

| Property | 本次滿足方式及證據邊界 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，未繼承 Executor 或 R1 reviewer 的對話、推理。首先讀取磁碟上的 R1 record 與 DA ruling，再以原始碼、diff、git 歷史、自己執行的測試及 probes 形成判斷。Worklog 的修正及 mutation 結論均視為待驗證主張。沒有派 subagent，沒有以 Executor-context review 代替本 audit |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 核對本次 rollout 的全部 `turn_context`、model／effort／sandbox、存取範圍、self-written record 與 SHA-256，記入 **`docs/governance/records/run/run-20261120-oc1-run4.md` §6 本次「派 #29 R2（Codex，fresh，cycle 1）」事件**。但受審 HEAD 的 §6 最後事件是 **13（line 98，correction 進行中）**，尚無本次 R2 dispatch／核對事件；不能虛構其編號，也不能拿事件 11 的 R1 binding 代替。此 property 的正式採用證據須由 dispatcher 補齊後才成立，見 NV-R2-29-01 |
| Autonomous access | 自行在本 worktree 讀取契約與產物、查 git、執行兩輪完整 pytest、比較舊版 V-9 並執行獨立 probes。沒有存取主 checkout、其他 worktree、外部 transcript、私有資料或憑證；沒有網路、GitHub、API 呼叫，沒有執行 `experiments/` 下的腳本 |
| Self-written record | 本 reviewer 自己寫入本檔；唯一新增交付檔為本檔。未修改實作、測試、契約、worklog、run record 或 gates，未 stage／commit。Dispatcher 應依 Bindings 原樣搬移及核對 hash，不改寫 reviewer 結論 |

**Model evidence 與 context independence 分開陳述。** Run 4 §6 事件 **10（line 95）** 記載 Executor `a61fe625e5a03b45b`，全程觀測至當時為 `claude-opus-5-5`／`high`、142 則，符合 mapping。事件 13 是同一 Executor 續派 correction；但本 subject 尚無 correction 完成後的 dispatcher 全程核對。Worklog §11.1 的 200 則是 Executor 自我觀測，不能代替 binding evidence。本 Primary 是 **Codex**；Bindings 的 qualified mapping 為 `gpt-6.1-sol`／`high`，本次實際 runtime 的採用證據仍須 dispatcher 核對。**no model diversity claim**。本 record 不以產品名稱或歷次 qualification 宣稱當次 runtime 已被驗證。

## 2. R1 blocking findings 的 closure

### R1-29-01 — RESOLVED

- 原 severity：**Medium／blocking**；本次無剩餘 blocking。
- 修正證據：`src/moto_copilot/plan/validate.py:167` 的 `_whole_seconds`、line 175 的 `_instant`、line 183 的 `_floor_seconds_between`，以及 line 568、689、707 的 V-12／V-15／V-16 呼叫點。整數秒與去除尾端零的小數字串分開比較；小數不轉成 float 或受位數限制的 int。V-1 仍由 SC-1 pattern 約束語法，再確認日期時間存在，沒有收窄小數位數。
- 親自重現 R1 probes：`17:00:00.0000001+08:00` 減 `17:00:00.0000002+08:00`，margin **−1 通過、0 得到 V-15**；同狀態 `08:00:00.0000001`／`.0000002` 推薦前者得到 **V-12**，推薦後者通過；期限由 `.0000001` 到 `.0000002` 通過，`.00000010` 與前者相等則被 **V-16** 拒絕。日期均為合成日 `2026-11-21`。
- 額外獨立 oracle：seed `2902`，5,000 組時間對，小數 1～149 位，跨午夜及 2024 閏日；以 `Fraction(sa-sb) + Fraction(int(fa), 10**len(fa)) - Fraction(int(fb), 10**len(fb))` 算期望值。5,000 組的 floor、嚴格順序及真實日期檢查全部吻合。另確認 SC-1 的西元 0001／9999 年邊界及 6,001 位小數仍通過。
- Regression tests：`tests/test_plan_con2.py:1475`、`:1512`、`:1520`、`:1536`，兩輪完整 suite 均通過。Worklog §11 開頭明確撤回 D-20／C-8 的錯誤精度主張，保留歷史原文並以 §11.2 取代，沒有把舊主張繼續當現況。
- Required fix：**無，已解決**；owner：Executor，closure 由本 reviewer 判定。

### R1-29-02 — RESOLVED

- 原 severity：**Medium／blocking**；本次無剩餘 blocking。
- `src/moto_copilot/plan/schema.py:202` 現為 `{"type": "integer", "const": CANDIDATE_STEP_MIN}`；嚴格 integer checker 未放寬。Schema 的唯一 delta 就是這個型別補足。
- 自己測 `15`、`15.0`、`"15"`、`True`、`None`、`30`，各做直接驗證及 JSON round-trip，共 12 例。只有 int 15 通過；其他均被拒。`15.0` 得到 `V-1: evaluation/step_min: wrong type, expected integer`。
- Regression tests：`tests/test_plan_con2.py:1558` 與 `test_step_min_15_0_after_a_json_round_trip`；既有 enumeration assertion 同步改成 type＋const，沒有更改其他型別政策。
- Required fix：**無，已解決**；owner：Executor。

### R1-29-03 — RESOLVED

- 原 severity：**Medium／blocking**；本次無剩餘 blocking。
- `src/moto_copilot/plan/validate.py:766` 定義固定 `UNCHECKABLE`；line 769 的 `_never_raises` 包住 line 782、798、807 的三個公開 validator。處理失敗時回傳非空 V-1 清單，沒有回傳原始 exception、args 或 chain，沒有調整 Python 的整數字串／遞迴限制，也沒有放寬 Schema。
- R1 原始三個 probes 均親自重跑：`10**5000` 分別置於 PlanResult.created_at、RuleResult.rule_id、Evidence.source。三者都回傳：`['V-1: (root): the object cannot be checked against the Schema']`，沒有拋出例外。
- R1 的另三個位置（result_kind、start_fuel_pct、大整數額外鍵）也全部安全拒絕。自己的 hostile-object／正負巨大整數／循環結構及 sentinel probes 見 §4，沒有值回顯。
- Regression tests：`tests/test_plan_con2.py:1623`、`:1633`、`:1650`、`:1658`；涵蓋深層 malformed 輸入及合法無界數值不被一律誤拒的情況，兩輪 suite 全通過。
- Required fix：**無，已解決**；owner：Executor。

## 3. R-29-1～3 與 C-9

| 要求 | 獨立核對與判定 |
| --- | --- |
| R-29-1(a) | `validate.py:642`：plan／output_validation_error 最後一輪只能 found。自己的 kind × 1／2／3 輪 × 五種 stop 值 matrix 包含兩種 kind 的全部正反例，符合 |
| R-29-1(b) | infeasible 最後一輪只接受三種失敗原因；max_replans 若且唯若 3 輪，其餘只在 1／2 輪。自己的 matrix 包含全部輪數與值的正反例，符合 |
| R-29-1(c) | evaluation_failed 最後一輪為 null，先前各輪由既有 V-13 null 規則守住。matrix 中所有非 null 值均拒絕；另親自驗證第一候選之前中止、保留第 0 輪、0 candidates／NO_CANDIDATES 的結果通過 |
| R-29-1(d) | found 需要最後一輪至少一個非 INFEASIBLE 候選。自己測全數不可行被拒、其中一個 CONDITIONAL 可滿足此條；另測「只有較早輪有可用候選」仍被拒。最後一輪加入可用候選後，此條不再拒絕，但 infeasible 的 V-12 與 kind／stop 一致性仍拒絕，沒有繞過原本守門 |
| R-29-1 evidence | (a)～(c) 共 **60 組**獨立 matrix probes 通過；另有 (d)、較早輪 null 與零候選 probes。新增 `test_r_29_1_v13_rejects`／`accepts`（`:1719`／`:1749`）對 (a)～(d) 各有正反案例，較早輪規則在 `:1759` 仍受測。訊息帶 V-13、不回顯值；worklog D-19／C-1 已附具名更新。**符合 R-29-1** |
| R-29-2 | `validate.py:311`、`:318`、`:323` 三個 public helpers 各自先經 NFKC；`:330` 的 `_privacy_problems` 依序呼叫它們。`plan/__init__.py` 同時 import 並列入 `__all__`；公開函式與 validate 模組函式物件相同。座標判斷本體未改，GPX casefold 與路徑 lstrip／開頭規則未改。新舊版 broad comparison 見 §4。**符合 R-29-2** |
| R-29-3 | `plan/texts.py:89` 的 TX_GUARD_FILE 與 DA record R-29-3 列引號內文字逐字相同。直接從 DA record 抽取文字核對；再將新檔 AST 移除這一個 assignment 及其緊接 docstring，與 BASE AST 完全相同。Diff 也只有這一個常數及說明字串，既有文字皆未改。`:1843`／`:1854` 的逐字及 E-7 測試均通過。**符合 R-29-3** |

### QDA-29-03 — C-9 的 DA routing signal

**判斷：需要 DA confirmation；不是新的 blocking implementation finding。**

`tests/test_plan_con1.py:511` 只在 `TEXT_CONSTANT_NAMES` 加一行 TX_GUARD_FILE；`:529` 的集合相等檢查仍在。自己以 AST 移除新增的 set element 後，整個測試檔與 BASE AST 完全相同。新文字的逐字檢查則在 CON-2 tests。就技術效果，它保留既有測試及 exact-set 守門，配合 R-29-3 的新增常數，沒有發現 gate 被削弱。

但 DA record **line 74** 明寫「CON-1（#28）的既有測試不得修改」，§5 又寫既有測試不變；worklog `:401` 記錄且本次派工確認 dispatcher 明確允許這種最小延伸。這不能由 reviewer 自行等同於 DA 已批准例外。依治理 §2.4、§4.2 與 orch-default 的 authority boundary，精確 routing 問題是：**R-29-3 的授權是否涵蓋這一行 exact-set 期待值同步，並將「既有測試不得修改」限於測試邏輯／既有文字驗證不變？**

Required authority／owner：**Design Authority**；dispatcher／Orchestrator 負責轉交及在 run record 引用 decision。Disposition：保留一行 diff 的技術驗證證據，交 DA 作正式 clarification；本 reviewer 不代作契約修訂，也不以 PASS 宣告 C-9 已獲 DA 接受。此處依 §4.2 記 design routing signal，沒有捏造程式缺陷或延長本 R2 cycle。Ticket completion 的 P6 應另核對 DA decision；若 DA 要求產物再改動，依 §3.8 核對相應 coverage，不增設 R3。

除此 routing signal 外，沒有新增 blocking 或 non-blocking implementation finding。

## 4. 親自執行的命令、probes 與結果

讀檔均用本 worktree 的 `Get-Content -Encoding UTF8`、指定檔案的 `rg -n` 或 Python `Path.read_text(encoding='utf-8')`；stdin probes 用 PowerShell here-string 管線給 **PATH 上的 `python -`**，沒有另建腳本。首次 PowerShell 讀檔編碼顯示不正確後，已以 UTF-8 重讀 R1 與 DA ruling；沒有以亂碼內容判斷。

閱讀範圍：root CLAUDE、reviewer definition、Bindings（尤其 §3.3、§5、§7）、治理 §2.3、§2.4、§3.8、§4.1～4.7、Implementation Profile §6～7、orch-default §6～7；OC-1；SPEC-CON 全文及 §13；SPEC-PLN 共用 boundary／tracked items；SPEC-VAL 的時間、狀態與排序規則；高風險 record §5；freeze preparation §1.2；PD-5 decision；Run 4 全文及 Run 3 交接段；worklog 的修正及 evidence；DESIGN 相關 NFR／模組依賴；SPEC-001 的相關欄位、時間／排序／stop_reason 定義與 SPEC-RESOLUTION 的相關範圍；修改後原始碼、完整程式／測試 diff、CON-1 exact-set 與 static checks、CON-2 舊及新增案例、tests/conftest.py、pyproject.toml。審查只針對 correction 及其回歸，沒有重開其他工作項目。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD 9370ce0`；`git log --oneline -9` | 與檔首 HEAD／BASE 相符，correction 及兩個 record-only commits 可追溯；未移動 HEAD |
| `git diff 9370ce0..a7f68f6`（另按程式、tests、records 分讀） | **983 行**；raw diff SHA-256 `e4936c0848883558b40a43bee2808b1440aeaa812ab9e1fad0d9c052b8b9509c` |
| `git diff --stat 9370ce0..a7f68f6`；`git diff --name-status 9370ce0..HEAD` | **8 檔，746 insertions、26 deletions**，見 §5；沒有其他修改路徑 |
| `git show --stat --oneline c167da7`／`a7f68f6`；另以 `git diff-tree --no-commit-id --name-only -r <commit>` 斷言 | c167da7 只改 Run 4 record；a7f68f6 只改 issue-29 worklog，均屬 Bindings record-only paths |
| `git diff 9370ce0..HEAD -- src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/contracts experiments` | **空**；包含全部 FM-6 範圍、分析計畫與 freeze 路徑，沒有新增受指紋掃描的 .py |
| `git diff --name-only 9370ce0..HEAD -- src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator app DESIGN.md README.md docs/spec docs/ui prototype pyproject.toml tests/conftest.py` | **空**；其餘禁止路徑未改 |
| `git diff --check 9370ce0..HEAD` | exit 0 |
| `python -c "from pathlib import Path; import sys; assert Path(sys.executable).resolve().is_relative_to(Path.cwd().resolve()); print('PATH python inside worktree: True')"` | `PATH python inside worktree: True`；未用另一個 Python 路徑啟動、未覆寫 PYTEST_DEBUG_TEMPROOT |
| tests/ 的 skip／xfail 文字掃描（完整命令見下） | 無命中，exit 1。另解析 tests 下 **33 個 .py** 的 AST，skip／skipif／xfail／importorskip／skipIf／skipUnless：**0 markers** |
| 新舊 V-9 broad comparison（`python -`） | 用 `git show 854707a:src/moto_copilot/plan/validate.py` 取得舊碼，在記憶體的獨立 ModuleType、相同 package context 載入；沒有 checkout、沒有寫入舊碼檔。seed 2902，18 個基底字串＋5,000 個空白／分隔／前後文組合＋5,000 個數值對組合，共 **10,018** 個字串。`_privacy_problems` 的名稱與順序、`_v9({'a':[text]})` 的完整訊息全部一致；每第 40 個字串另經兩版公開 validator，比較 **251** 份 PlanResult 的 V-9 訊息，完全一致。含全形、Unicode 空白、大小寫、座標邊界、磁碟／UNC／slash、句中路徑、公開道路名稱、空字串及多問題並存。三個 helper 對原文／NFKC 結果相同，exports identity 斷言通過 |
| R1 已接受案例 regression（`python -`） | 舊碼與新碼在 **129 個 VIOLATIONS** 上，原有訊息皆保留，V-13 之外逐字相同；僅新增 DA 授權的 V-13 訊息。**35 個 PASSES** 變體兩版皆回傳空清單 |
| DD-CON-2 新路徑 sentinels（`python -`） | sentinel `R2_PRIVATE_SENTINEL_290113`；**57 例**：三個 validators 的 hostile repr／str／equality／hash、正負大整數、額外鍵、循環結構，helpers 非字串 TypeError，時間／V-13 訊息路徑。均有預期拒絕且不回顯 sentinel；captured stdout／stderr 都空 |
| DD-CON-2 物件各層額外鍵（`python -`） | 五種 PlanResult＋ClarificationRequest 的 **175 個 dict 位置**各新增 sentinel 鍵／值；全部得到非空違反清單，沒有例外、沒有回顯 |
| 精度、step_min、大整數、V-13 matrix（`python -`） | §2、§3 列明的全部獨立 probes 通過；不是僅呼叫 Executor 所寫 assertions |
| texts／CON-1 AST comparison（`python -`） | texts 只新增常數及說明；CON-1 tests 只新增一個期待值 set element。C-9 的 authority 處置另見 §3 |

文字掃描的實際命令：

```text
rg -n 'xfail|pytest\.skip|mark\.skip|importorskip|skipif|unittest\.skip' tests/
```

完整 pytest 由本 reviewer 執行，subject 皆為檔首 HEAD，兩次 exit 0：

```text
python -m pytest -q
5687 passed in 225.78s (0:03:45)

python -m pytest -q -rxX
5687 passed in 154.49s (0:02:34)
```

兩次完整輸出均為全數通過，沒有 skipped、xfailed 或 xpassed summary；-rxX 與 AST／文字掃描相互核對。CON-1 static import／I-O／logging 檢查仍涵蓋全部 plan 模組；CON-2 的 wording、公開介面、V-9 舊案例及新 regression cases 均受本次 suite 覆蓋。沒有為取得 PASS 修改測試、mock gate 或 Python 限制。

## 5. Scope 與高風險核對

最終 diff 路徑只有：

```text
docs/governance/records/run/run-20261120-oc1-run4.md
docs/governance/records/worklog/issue-29.md
src/moto_copilot/plan/__init__.py
src/moto_copilot/plan/schema.py
src/moto_copilot/plan/texts.py
src/moto_copilot/plan/validate.py
tests/test_plan_con1.py
tests/test_plan_con2.py
```

四個 plan 檔與 CON-2 tests／worklog 分別對應三個 R1 findings 與 R-29-1～3；run record 為 Orchestrator 的獨立 record-only commit。唯一涉及明文 scope 衝突的是 CON-1 tests 的一行，已以 QDA-29-03 route，不能把整個 diff 無保留宣告為「DA 已批准全部檔案」。除此之外，沒有 scope expansion、FM-6 變更或無關重新設計。

| 高風險 | 本次 correction 的核對及限制 |
| --- | --- |
| H-2 | V-9 scope、問題順序及公開驗證結果與 R1 subject 相同；新增 helpers 各自 NFKC，沒有放寬回顯原文的掃描。新訊息與例外路徑無 sentinel 回顯。Diff 的座標例字可追溯至 AC／合成 probes，時間與 IDs 均為合成，沒有引入私有位置、真實 GPX 或新增外送。沒有修改裁切／錨點代換；不主張重新驗證了私有資料處理 |
| H-3 | TX_GUARD_FILE 逐字且 E-7 檢查通過；worklog 明確更正精度錯誤並區分 correction／R2 closure。兩輪 suite 結果由自己重現；沒有把合成測試寫成產品表現、E1 Lite 或 E2 結果。沒有開啟 holdout；Executor 的 mutation 數字不冒充獨立驗證 |
| H-4 | 時間比較／floor、step_min 嚴格型別、公開 validator 的 fail-closed 及 V-13 stop 規則均有正反例與獨立 probes；原有 V-2／3／8／11 等訊息及合格變體保留，沒有預設值補缺。這是結構守門證據；來源取得、真實 API 逾時、Planner／UI 的產品整合仍不在本 correction 驗收內 |

本次沒有新增高風險類別或豁免，沒有重新凍結，也沒有把本 R2 當成 SPEC-CON SIA、DA phase acceptance 或 OC-1 AB 完成證據。

## 6. NOT VERIFIED／NOT RUN 與後續責任

| ID | 未驗證項目與原因 | Required authority／owner |
| --- | --- | --- |
| NV-R2-29-01 | 本次 R2 dispatch、全程 model／effort／sandbox、thread／turn 數、存取核對及 record hash，在受審 run record 尚無事件；correction 的 Executor 最終 binding 也尚未補入。未讀取 worktree 外 transcript，不能自述替代核對。正式採用本 record 前須補齊 §1 所指事件 | **dispatcher／Orchestrator**，依 Bindings §3.3／§3.6 核對；不符則按既有 repair／replacement 規則處理 |
| NV-R2-29-02 | 私有 GPX、holdout、真實騎乘資料及私人凍結內容 **NOT VERIFIED**；未獲逐路徑授權，也非本合成資料 Ticket 的必要輸入。正式 E1 Lite／E2 **NOT RUN** | **acceptor**（RB-7、正式執行授權） |
| NV-R2-29-03 | Worklog 宣稱的 67 項 mutation self-verification 未自行重做；其暫時腳本不在本 worktree，未存取。本 audit 依自己的 suite、舊版比較、sentinels 及精度 oracle 判定，沒有把 KILLED 數量當獨立 evidence | **Executor**（self-verification 原始 evidence）；非新增 gate |
| NV-R2-29-04 | 未取得 GitHub Issue 的原始 bytes，未連網。內容依本次完整 pack 與磁碟 Spec；pack 宣告 hash `cc7c08a634d04160e48f0902ee55b7f84a2fceb9fcffab4b971359911c09d9df` 與 Run 4 §4 的 #29 記錄相同，但未宣稱獨立驗證 byte identity | **dispatcher／Orchestrator**，若需要 byte artifact 應在合法 worktree 內提供 |
| NV-R2-29-05 | GD-5／LM-6 等後續 PLN producer 整合、W-CON-WX、真實來源、LLM transport 與 UI **NOT VERIFIED／NOT RUN**；本 subject 的任務是提供共用 helpers、文字及 validators | **Design Authority／後續 Ticket 的 Executor**；真實資料／API 授權仍為 **acceptor** |

R1-29-01～03 已由本 reviewer 確認解決，R-29-1～3 已實作，沒有新 blocking implementation finding。C-9 的 QDA-29-03 仍須 DA decision；formal binding 尚須 dispatcher 完成核對。這兩項不得由本 audit 的程式結論代作完成宣告，Ticket completion 依 orch-default §7 分別核對。

交付前執行 `git status --short --untracked-files=all`，只有 `?? docs/governance/records/audit/issue-29-c1-r2.md`；`git diff --exit-code` 與 `git diff --cached --exit-code` 都是 exit 0。另讀本檔末尾及執行 `Get-FileHash -Algorithm SHA256 -LiteralPath docs/governance/records/audit/issue-29-c1-r2.md` 檢查交付檔；hash 由 dispatcher 在搬移時重新核對。唯一新增檔為本 audit record，tracked files 與 index 保持不變；未 stage、commit、push 或呼叫任何網路服務。

Verdict: PASS
