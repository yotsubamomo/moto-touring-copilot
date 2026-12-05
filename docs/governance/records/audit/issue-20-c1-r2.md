# Issue #20 — cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，accepted commit `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-E1 v1（`docs/governance/records/decisions/derivation-spec-e1.md` §4 AP-3～AP-7、AP-9、AP-10、§6.0、§6.4、§13）＋CL-E1-8（`decision-20261119-issue20-qda.md`，R-20-1～R-20-3）＋CL-E1-9／10（`decision-20261119-issue20-qda2-escalated.md`，R-20-4～R-20-9）→ Issue #20／E1-4 |
| Subject | 本專用 worktree 的 detached HEAD `9e1ec85584ab7775710728de6b20aa25743a9c59`；BASE `4cc9a41f55d12d3afe60b7e97183c295ca375ace` |
| 修正基準 | R1 subject `36adce4d09363c3f93475c526ce309b99199edfa`；implementation commits `9512c28`、`86cac157a609fd1310b4f266d97ee703854f63d6`；worklog correction `53c3fb5` |
| Audit kind | Ticket independent audit，**R2 closure review，cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期／風險 | 2026-11-19；H-3（高風險 decision record §5） |

## 1. Assurance

| (a) Context independence 四項 properties | 本次滿足方式／核對限制 |
| --- | --- |
| Independent context | Fresh Codex thread；未參與實作，未繼承 Executor 或 R1 reviewer 對話。從磁碟重讀 `audit/issue-20-c1-r1.md` 全文、修正後 source、tests、diff、兩份 DA records 與 worklog。Executor 的結論只作待驗證主張。沒有派 subagent。 |
| Verifiable binding | 使用 Bindings §3.3 的 Codex dispatch 機制；由 **dispatcher／Orchestrator** 在 return 後核對整份 rollout 的 model／effort／sandbox、存取紀錄與自寫 record，並寫入 run record 的本次 R2 事件。**目前 subject 尚無該事件**：`run/run-20261118-oc1-run3.md:71` 只有「R2 進行中」；§6 最後是事件 26（第 108 行，Executor correction）。事件 23（第 105 行）是 R1 dispatch／binding，不能當作 R2 binding。見 NV-R2-1；不虛構 R2 事件編號，也不宣稱已完成本次 runtime 核對。 |
| Autonomous access | 自行讀取本 worktree 的契約、原始碼、git 歷史與 diff，執行指定的兩輪全套 pytest，並以合成資料作修正前後比對、直接算式核對及記憶體內突變。沒有網路、私有資料或 worktree 外的檔案存取。 |
| Self-written record | 本檔由本次 Codex reviewer 自行建立；唯一新增的非忽略檔案是本檔。不修改 implementation、tests、其他 records，不 stage／commit。Dispatcher 依 Bindings §3.3 原樣保存本檔並核對 SHA-256；本次寫入事件是作者證據。 |

| (b) Model diversity | 可引用的實際證據 |
| --- | --- |
| Executor | Run record §6 事件 22（第 104 行）：agentId `ae38be2b6270cb6aa`，`gov-executor`，全部 assistant 訊息觀測集合只有 (`claude-opus-5-5`, `high`)，76 則；事件 26（第 108 行）記同一 Executor correction 後全程 124 則，仍只有該組值且符合 mapping。 |
| Primary | 本次執行者為 **Codex**。Run record §1／第 30 行記錄派工慣例為 `gpt-6.1-sol`／`high`；這是指定 mapping，不能取代本次 runtime 觀測。本次精確 model／effort／sandbox 仍由 dispatcher 依 NV-R2-1 核對後記錄。未讀取 worktree 外 transcript。 |
| Diversity 結論 | **no model diversity claim**。本次 Primary runtime binding 尚無可引用的 dispatcher 完成紀錄，不由 mapping 或先前 qualification 推定 diversity。 |

本 record 的 verdict 是對指定 subject 的技術 closure 判斷。正式採用為 audit closure 之前，dispatcher 必須完成 NV-R2-1；本 record 不把尚待核對的第四方 evidence 寫成四項 properties 已全數核定。

## 2. 範圍與契約 grounding

本次限於：(1) R1-20-01、R1-20-02 的 required fixes；(2) 修正契約 R-20-1～R-20-9；(3) 修正直接產生或暴露的 blocking defects、C-20-6；(4) AC(1)～(8)、R1 已通過部分與 H-3 的直接回歸。沒有重做第二次無限制 full audit，也沒有執行 Spec Integration Audit 或 phase acceptance。

重讀 root `CLAUDE.md`、Bindings m3（尤其 §1、§3.3、§3.7、§4～§5）、`.claude/agents/gov-primary-reviewer.md`；生效 governance 本文 §2.3、§3.8、§4.1～§4.7、`impl-default v2` §6～§7、`orch-default v2.2` 的 authority、dispatch／closure 與 completion 條款。技術判準為檔首契約鏈、OC-1 AB-11／§4.2、`DESIGN.md` 契約 3／§6.1／§6.2，以及既有 `pace/table.py`、`pace/__init__.py` 的行為。兩份 DA records 與 SPEC-E1 §13 的 CL-E1-8～10 已互相對應；不重新裁決其設計。

完整 source 與 tests 已讀取；git 歷史確認 BASE 之後的 8 個 changed paths 僅為 6 個 governance records 及本票的兩個程式／測試檔。實作只有 `9512c28` 與 `86cac15`；R1 後的程式 delta 只有 `metrics.py`、`test_e1_metrics.py`，其餘 commits 為 records。AST 比對確認本次只改兩個函式 `loo_comparison`、`conservative_count`，另有必要的說明／常數／純函式 import。沒有修改 `src/`、既有 `pace`／`contracts`、其他既有測試、`DESIGN.md`、`README.md`、`docs/spec/`、課程規範或分析計畫。CL-E1-10 要求保留的 `ANALYSIS_PLAN.md` 與其測試均無 delta。

本票只涵蓋 AB-11／AB-13 的指定部分；本次不宣告 AB-11 整體、真實凍結、12/5 Gate、E1 Lite 成效或跨 Ticket 整合 PASS。

## 3. 實際執行的檢查

全部命令在此 worktree 執行。只用 PATH 的 `python`，沒有以 `.venv` 路徑啟動 Python，沒有覆寫 `PYTEST_DEBUG_TEMPROOT`。下列 `python -` 都是 stdin 檢查；沒有新增 probe 檔案，也沒有執行 experiments 腳本入口，只在記憶體中載入受審純函式及 tests 的合成 helpers。

| 命令／檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`；`git rev-parse 4cc9a41`；`git status --short` | SHAs 如檔首；開始及寫 record 前工作目錄乾淨。 |
| `git log --format='%h %s' --name-status 4cc9a41..HEAD`；`git diff --name-status 4cc9a41..HEAD` | 歷史與 8 個 changed paths 如 §2，無其他實作 delta。 |
| `git diff 36adce4..9e1ec85584ab7775710728de6b20aa25743a9c59 -- experiments tests`；逐檔 source／tests／records 閱讀 | 修正內容為折 metadata、AP-7 介面／分支／說明、相應 tests；沒有無關 scope expansion。修正程式／測試 diff 為 309 insertions、46 deletions。 |
| `git diff 4cc9a41..9e1ec85`（stdin 以 subprocess 擷取）；`git diff 4cc9a41..9e1ec85 -- docs/governance/records/decisions/derivation-spec-e1.md` | 完整 diff 254,556 bytes，SHA-256 `92bb8e0f4c9e6f112b390be03964e9d548d9807c10aa3e8bcdef63eb6f761a8e`；逐檔閱讀對應內容。Spec delta 只有 §13 的 15 行追加，CL-E1-8／9／10，不覆寫舊條文。 |
| `git diff --check 4cc9a41..HEAD` | exit 0，無輸出。 |
| `git diff --name-only <revision>..HEAD -- src DESIGN.md README.md docs/spec docs/requirement experiments/e1_lite/ANALYSIS_PLAN.md tests/test_e1_analysis_plan.py tests/test_integration_b1.py tests/test_integration_r1.py`，revision 分別為 BASE、R1 | 兩次均無輸出。整體 changed-path 檢查亦排除其他 tests 變更。 |
| `python -m pytest -q` | **exit 0；`3237 passed in 84.51s (0:01:24)`**。包含本票 124 cases、SPEC-B1／SPEC-R1 既有 integration tests。 |
| `python -m pytest -q -rxX` | **exit 0；`3237 passed in 78.86s (0:01:18)`**；無 xfail／xpass／skip 統計或額外報告。 |
| `rg -n 'xfail\|skip\|skipif\|importorskip' tests/`；`python -` AST 掃描 `tests/**/*.py` | 文字命中只有 `test_contracts.py:1157` 的說明與 `test_routing_store.py:330` 的普通測試名稱；**AST 的 skip／skipif／xfail／importorskip 使用為 `[]`**，沒有標記。 |
| `python -` 環境／source identity／AST 檢查；`git ls-files --eol -- experiments/e1_lite/metrics.py tests/test_e1_metrics.py` | Python 3.11.2；executable 與 pytest temp resolve 後都在本 worktree。兩檔 `i/lf w/crlf`，正規化 CRLF 後均完全等於 HEAD。函式 AST 差異只有前述兩個。 |
| `python -` notes 比對 | 兩段 pace note 均逐字出現在 R-20-7 與 worklog §10.4；`AP7_NOTE_HOLDOUT` 等於 R1 原值。人工依 DA §3.4 的 must／must-not 表逐項核對，見 §5。 |
| 明確路徑的 `Get-Content -Encoding UTF8`／`rg` | 讀取本 record 所引用的契約、治理、R1、worklog、run record、兩份 decision records、source 與 tests；核對 AC、E-1～E-7、用語、I/O／imports 與 concerns。初次未指定編碼的讀取顯示亂碼，後續均以 UTF-8 重讀，不依亂碼作判斷。 |
| `python -` targeted regression／P2／P6／CL-E1-8／boundary probes | 成功完成 §4 的 320 folds、修正前後結果比對、兩種實際建表分支、validator-qualified rejection 與浮點邊界。該次 stdin 最後對額外的手寫無限大分母作了過強的拒絕預期，exit 1；後續釐清並核對，見 §6。不是 pytest 失敗，不隱藏此執行狀態。 |
| `python -` 記憶體內 mutation probes | 初次 harness 在 threshold=9 的 mutant 被正確 `ValueError` 抓到後，因 harness 只列 assertion／pytest failure 等例外而 exit 1。修正 **stdin harness** 的分類後重跑，**exit 0，11／11 mutants killed**；每個 witness 在原模組上先通過。沒有改任何 source 或 tests，詳 §5。 |

HEAD blobs 的 SHA-256 與 worklog §10.9 相同：

| 檔案 | SHA-256（LF blob） |
| --- | --- |
| `experiments/e1_lite/metrics.py` | `358d29f5cdbf8e230113ee1896ca9f2000f359e6cab757ebf2246903ae227bed` |
| `tests/test_e1_metrics.py` | `a020e3ccc76e9dc4967e23d1fe5433121d71e0b3f48d21f88aa5da8824589e01` |

## 4. R1 findings 的 closure

以下 probes 全為 **SYNTHETIC — not an E1 Lite result**。載入所需模組與 evidence 後，將 `socket.socket`、`socket.create_connection`、`builtins.open`、`Path.open` 全部換成一律失敗的函式；behavioral probes 在封鎖下完成。

### R1-20-01 — RESOLVED

- 原 severity：**Medium／blocking**；原 owner：#20 Executor。Required fix：訓練折能建表時，即使留出行程無 timed row，仍保留真正的 M1 配速、停等與 `category_scheme`；該趟維持未比較，補 P2 regression、counted folds／residual／summary evidence。
- `experiments/e1_lite/metrics.py:217` 現在先依 training 是否存在建表，`:227`／`:228` 保留 scheme／pace，之後才在 `:229` 處理留出行程沒有 timed row。`loo_folds`／`timed_rows` 仍在任何輸出之前執行；沒有憑空建立無 training 的表。
- `tests/test_e1_metrics.py:250`、`:266` 各涵蓋兩種資料集及 8 個 `min_segments`；`:280` 重現 R1 P2，`:300` 核對 summary／H1／counted folds，`:314` 核對無 training 的 solo／pair。
- 自行重現 P2：validator 回傳 `[]`；T105 仍為 `compared=False`、`reason=no_timed_segments`、`groups={}`。scheme 是 `curv-tercile-50-205`；C1／C2／C3 速度為 76.86／66.26／36.88，各自 stop ratio 與直接建表完全相同（約 0.13495172／0.11612990／0.03527837）。不是 E1 Lite 結果。
- 額外以 seeds 7、20、每趟都有 timed rows／T105 全 untimed 兩種形狀、8 個 `min_segments` 比對 **32 組 comparison、320 folds**。每折 M1 完全等於直接 `build_pace_table`；計入折 residual 對 `loo_folds.r` 最大差 **0.0**。與 R1 模組逐欄比對，只有 16 個 untimed folds 的 `category_scheme`／`pace` 是預期新增；還原這兩欄後完整 comparison 相等。所有 counted folds／group predictions／actual／baseline／reason 不變；含 familiarity 分層的 summary 與 H1 完全相等，輸入 rows 不變。
- Worklog `issue-20.md:257`、`:290` 已補 AC(1) closure evidence。**沒有殘餘 required fix。**

### R1-20-02 — RESOLVED（依 CL-E1-9）

- 原 severity：**Medium／blocking，H-3**；原 owner：#20 Executor。Required fix：如實區分 residual rule 與 default 的來源／標記／說明，依 DA 裁決補介面、實際建表分支、邊界及 regression evidence，不改 pace 算法。
- `experiments/e1_lite/metrics.py:383` 的 `margin_coeff`、`margin_basis` 都是必要 keyword-only inputs，沒有 default；`:401`／`:403` 維持 coeff 檢查並明確拒絕未知 basis。`:406` 只取 compared 的全部組，`:409`～`:413` 以既有 `margin_from_residuals` 核對 pace counted-fold basis；不重算或比對傳入的 coefficient。`:414` 依輸入 basis 選 note，`:418` 的 mark 是 pace 且 loo_rule；`:420` 保留原始 `<=` 計數式，無 tolerance 或兩趟上限。
- 自行重現 R1 P6：16 趟／`min_segments=30`，契約 1／3 通過，研究表為 `(0.2, default)`；輸出 `n_trips=5`、`n_within=0`、`by_construction=False`，用 default note。五趟在外仍正常回傳，沒有錯誤的 residual-derived 肯定句。
- 實際 `loo_rule` 建表：10 趟各 40 段、`min_segments=30`，表與 rows 通過 validator；本次 generator 得 `(0.1, loo_rule)`，輸出 10 趟／9 趟 within、mark=True。另寫計數等於輸出；以這個 comparison 的 ride residuals 呼叫 `pace.margin_from_residuals` 等於表頭兩值。這些是合成測試值，不是正式結果。
- R-20-8(c) 的八趟邊界得到 `(0.1, loo_rule)`、5 趟 within，即 3 趟不成立，mark=True，無例外；符合 CL-E1-9，不能據此列 defect。
- 原 Q-DA-20-1／2 已由 CL-E1-8／9 解決；CL-E1-10 保留計畫舊句有明確依據，不是待改 bug。**沒有殘餘 required fix。**

## 5. R-20-1～R-20-9 與修正 evidence

下表 `M`＝`experiments/e1_lite/metrics.py`，`T`＝`tests/test_e1_metrics.py`，`W`＝`docs/governance/records/worklog/issue-20.md`；行號均為本 subject。

| 要求 | 獨立核對結果與 evidence |
| --- | --- |
| R-20-1 | **符合**。M:207／208、285／293 仍直接經 `pace.timed_rows`；無新的預過濾、catch 或轉為未比較。錯誤值在建表／產出 comparison 前拒絕。T:441 亦測在原本全 untimed 的 T105 加入該形狀後照樣拒絕。 |
| R-20-2 | **符合**。T:447、453、458／459 分別斷言整份 pace、untimed pace、holdout（及 pace＋holdout）輸入 `validate_derived_segments == []`，並保留 `ValueError, match="curvature"`。已自行執行此測試的全部斷言，無部分回傳。 |
| R-20-3 | **符合**。W:132、292／293 的 AC(4) 拆 domain 內／外，內含原四個測試、外含 qualified rejection 並引用 CL-E1-8；W:43 的 D-20-2 加依據；W:221 的 C-20-1 已裁決。 |
| R-20-4 | **符合**。M:383、401～404；T:813～826 涵蓋 None／空白／大小寫／未知字串／非字串及缺參數。`inspect.signature` 核對兩參數無 default；沒有由值、趟數、dataset 補 basis。W:274 有最終公開簽名供 #23 使用。 |
| R-20-5 | **符合**。M:417～420 一律帶 basis，mark iff pace_loo＋loo_rule；只算 compared／all，三趟門檻不變。T:869、880、891 保留等號、小格與排除未比較趟；T:788 驗超過兩趟不報錯。 |
| R-20-6 | **符合**。M:409～413 用 pace 原函式回傳 basis 比對，不另設門檻，不要求係數相等；holdout 不進此核對。T:796 測 7／8、0 趟、與 pace 對照及 holdout 3／9 趟。M:396～400 明寫前提 B 和純函式核對限制。 |
| R-20-7 | **符合**。M:77～91 的兩段 pace note 逐字等於 DA 參考文字；holdout note 不變。W:278／281／284 完整記錄。依 DA §3.4 的 must／must-not 清單人工核對如下。 |
| R-20-8(a)～(h) | **符合**。T:757 default 真實建表、773 loo_rule 建表與 residual oracle、788 rounding boundary、796 一致性、813／821 invalid／required input、829 同值不同 basis、837 holdout 兩分支、843 與 897 用語。以上全部包含在兩輪 pytest；(a)(b)(c) 另經本次 probes。 |
| R-20-8(i) | **符合**。修正 diff 與 W:304～310 一一對照。原 AP-7 測試調整呼叫或使用八趟支援 loo_rule，另保留原三趟 default 的計數斷言；等號、compared-only、兩趟小格、invalid coeff、無 trip ID 與無 I/O 的斷言未放寬。沒有改其他既有 tests。 |
| R-20-8(j) | **有 self-verification 紀錄，且最低錯誤類型已獨立核對**。W:322～343 列 Executor 的 44 種 mutation claim。Reviewer 另以記憶體內 11 種 mutants 核對所要求的全部類型，全部被現有測試抓到，詳下表；未宣稱取得／重現 scratchpad 全部 44 種，見 NV-R2-3。 |
| R-20-9 | **符合**。M:23～27／384～400 已依 basis 改寫，docstring 寫明同一研究表自己的 LOO 前提；W:268～284 保留舊 D-20-7 並新增更正、最終簽名／說明；W:290～294 的 E-2 與 316～320 的 H-3 evidence 對應兩分支。舊文 W:48 明標已被 §10.4 更正，不能讀成目前無條件來源宣稱。 |

R-20-7 的完整措辭核對：

| 分支 | 必須寫明／不得寫：本 subject 的判斷 |
| --- | --- |
| pace × loo_rule | 明寫研究表 basis、同批 ride-time LOO residuals 依規則計算、count 由建構方式產生且不是獨立檢查；「最多兩趟」只屬選取條件，同句明確否定對 count 的保證並揭露 rounding／浮點邊界可落任一側。只有描述性、否定 percentile／coverage guarantee。沒有 numeric tolerance，也沒有把兩趟寫成輸出上限。 |
| pace × default | 明寫少於八折、preset default、不是由 residuals 或任何資料計算；count 非依建構方式、無在外趟數上限；配速是 development numbers，非獨立檢查；描述性且否定 percentile／coverage guarantee。沒有 residual-derived／by-construction 肯定句或對係數的佐證。 |
| holdout × 兩種 basis | 相同 descriptive note，無建構標記；否定 percentile／coverage guarantee，輸出帶原 basis。 |
| 共通 | Notes 不重複傳入 coefficient 的數值，不含檔名、路徑或日期。loo_rule note 的 0.05 是 DA 明定的規則 step／floor，並非傳入係數或新 tolerance。 |

Reviewer 記憶體內 mutants（每列先核對原模組 witness 通過）：

| Mutant | 抓到它的現有測試（T） |
| --- | --- |
| pace 一律標記 | `test_r20_8a_default_basis_on_a_built_research_table` |
| pace 一律用 loo_rule note | 同上 |
| pace 兩段 note 對調 | 同上 |
| 移除 basis 一致性核對 | `test_r20_8d_margin_basis_must_match_the_compared_pace_trips` |
| 門檻改 7／改 9（各一個 mutant） | 同上；前者漏拒絕、後者誤拒絕，都被測試抓到 |
| 由 coefficient==0.2 推斷 note／mark（各一個 mutant） | `test_r20_8f_the_basis_is_not_inferred_from_the_coefficient` |
| 接受未知 basis | `test_r20_8e_a_bad_margin_basis_is_refused`（None，含 holdout） |
| 輸出遺漏 basis | `test_r20_8a_default_basis_on_a_built_research_table` |
| 回復無 held 就不建表的缺陷 | `test_r1_20_01_the_fold_of_a_trip_without_timed_segments_keeps_its_m1` |

## 6. 回歸、C-20-6、E-1～E-7 與 H-3

| AC／範圍 | 本次 R2 判斷 |
| --- | --- |
| AC(1) | **PASS（合成 evidence）**；R1-20-01 resolved，涵蓋全 timed、留出全 untimed 與無 training。 |
| AC(2) | **原 PASS 維持**；兩種資料集的參數化 tests 與 320-fold probe 的 counted flags／residual 核對通過，最大差 0.0。 |
| AC(3) | **原 PASS 維持**；手算 B0／B1／R、MAE／MAPE／signed error、B0 與 min_segments 無關的 tests 均通過。Baseline／group／summary 函式 AST 未變，修正前後 comparison／summary 相等。 |
| AC(4) | **依 CL-E1-8 PASS**；domain 內四個原排除／未比較 tests 不變且通過；domain 外 validator-qualified inputs 明確拒絕。R1 的 ambiguity 已有 DA record，不再列待裁決。 |
| AC(5) | **原 PASS 維持**；scheme 解析、research table、缺配速未比較、角色混入拒絕及 holdout tests 全通過；holdout／training functions AST 未變。 |
| AC(6) | **原 PASS 維持**；兩趟小格只有 count、三趟才有 errors、familiarity 與同趟集合 tests 通過；AP-7 少於三趟不出 n_within。 |
| AC(7) | **原 PASS 維持**；相等不支持、嚴格小於支持、兩趟不足、只用 pace／moving／C2+C3 的 tests 全通過；新舊 summary／H1 相等。 |
| AC(8)／排除 | **原 PASS 維持**；三個 no-I/O／AST tests 通過。唯一新增 import 是 pace 的純函式 `margin_from_residuals`；imports 沒有 GPX reader／routing／開檔函式。未增加 geometry、I/O、regression 或 LightGBM。 |

**C-20-6 的判斷：不構成 blocking finding；不要求修正。** M:409 對手寫的 `m1_ride_s=0` 會拋出 `ZeroDivisionError`，已直接重現；新核對不會把零值默默算入結果。產品 comparison 的 M1 ride 是正長度除以有效速度再加 stop allowance；既有 `loo_folds` 在回傳 counted fold 前也使用相同預測作分母（`pace/table.py:171`～174）。因此本次修正沒有新引入「原本可成功產生的零預測 comparison 被拒」的回歸；兩個實際建表 probes 的 compared M1 ride 亦均為正且有限。它的前提是 E1-4 comparison 來自指定產生流程，並非任意手寫 dict。

額外 malformed 探測的界線如實記錄：NaN 的預測造成非有限 residual，被 `margin_from_residuals` 以 `ValueError` 拒絕；無限大預測則得到有限 residual -1，手寫三趟 comparison 可回傳 n_within=3。第一個 stdin probe 錯誤地預期後者也會被拒絕，故在此 assert exit 1；後續 stdin 明確核對這三種實際結果並修正 reviewer 的預期。這不證明 API 對任意手寫 comparison 有完整數值 validator，也不是本票／R-20-6 所要求的性質；不把它升格成新的無限 audit。**C-20-6 disposition：知悉，無 follow-up；若 #23 接入，自身必須遵守前提 B，owner 為 #23 Executor（R-23-9）**。C-20-2～5 的 R1 disposition 未被本次修正改變。

| Evidence | 對 correction 的核對 |
| --- | --- |
| E-1 | W:354～407 有修正後完整 pytest output（3237 passed，82.04s）；本次兩輪獨立重跑均 3237 passed、exit 0。沒有 xfail／skip markers。不同執行的時間分別記錄，不互相冒充。 |
| E-2 | W:127～138 原逐 AC mapping 加 §10.5 的更正／追加，覆蓋 AC(1)～(8)、AP-7、熟悉度；已逐條核對對應測試與本次結果。 |
| E-3 | Tests 的新資料使用既有 `seg()`、固定 seeds、虛構 T1xx／T2xx，以及 R1 P2／P6 手算 pattern；無座標、軌跡、真實 ID 對應或真實騎乘時間。固定 NOW 是合成建表 timestamp，無 holdout hash preimage 嘗試；不需公開地標來源。W §6 E-3、§10.5 明示合成值不是 E1 Lite 結果。 |
| E-4 | T:38 的 autouse `no_network` 封鎖 socket／create_connection；新增測試仍受此 fixture 約束。Reviewer probes 在 imports 後另封鎖 file／network，沒有傳輸層呼叫。 |
| E-5 | 修改僅本票 tests，W:298～310 逐項給理由；原斷言嚴格度未降低。其他既有測試無 delta，兩輪全套包含 B1／R1 integration，均通過。 |
| E-6 | W:312～343 記 H-3 self-verification、兩分支各自的 source evidence、mutation 清單。Reviewer 的建表／regression／11 個 mutation checks 獨立取得，不用 Executor PASS 代替判斷。 |
| E-7 | Source、輸出 notes 與 correction worklog 不把保守估計稱 P90／percentile／coverage guarantee，不宣稱勝過 Google Maps／navigation，不稱 heuristic threshold 已驗證，不把 C2／Spike／試算／合成 probes 當 E1 Lite 結果。歷史 D-20-7 已明標更正，舊計畫依 CL-E1-10 保留。 |

H-3 §5 的四項最低核對：

1. **結果／狀態對應 evidence**：兩項 finding 的 resolution、AC regression 與 branch source statements 有上述執行／source evidence；真實執行仍 NOT RUN／NOT VERIFIED。兩次 stdin harness 的 exit 1 及修正原因也有記錄，沒有只呈現成功敘述。
2. **凍結前不開啟保留行程**：本模組為純函式，沒有開檔路徑；新 import 不新增 I/O。LOO 仍只選 pace；holdout copies 只用於 eligibility，沒有進入 build_pace_table／baseline training。沒有讀取真實 holdout。
3. **技術檢查／預覽／Spike 不冒充 E1 Lite**：本次未執行任何正式或既有 experiments 腳本；全部 probe／mutation 數字明示 synthetic；worklog 的正式執行維持 NOT RUN。
4. **用語與能力限制**：default 如實為預設、非由資料得出，無「最多兩趟」保證；loo_rule 亦明示該限制；無任何 percentile／coverage／threshold-validation／navigation-superiority claim。H1 的 development／污染揭露不變。

## 7. 新 findings、NOT VERIFIED 與 authority

**本次沒有新 blocking 或 non-blocking findings；R1-20-01、R1-20-02 均 RESOLVED。** 沒有 deferred blocking disposition，沒有新的設計裁決或 scope 擴張。前述 C-20-6 是對已提出 concern 的處置，不是新增 requirement。

| ID | NOT VERIFIED／原因 | Required authority／owner |
| --- | --- | --- |
| NV-R2-1 | 本次 R2 的全程 runtime binding／存取紀錄／record 作者與 SHA-256 的 dispatcher 核對，尚未記入本 subject。RUN:71 表示 R2 進行中，RUN:108 的事件 26 是 Executor correction；無本次 R2 event 可引用。不讀 worktree 外 rollout，不用 R1 事件 23 冒充。 | **dispatcher／Orchestrator**；依 Bindings §3.3 在本次 R2 dispatch／binding event 記 session、觀測集合及 record hash，原樣保存本檔。未完成前不得採用為正式 audit closure；不是要求再開一輪技術 review。 |
| NV-R2-2 | 真實資料會落在哪個 margin branch、真實 16／4 趟來源與角色、研究表／凍結 hash、保留隔離事實及正式成效，需私有資料或正式執行。本次未授權，不取得；正式 E1 Lite **NOT RUN**。 | **acceptor**（RB-7、OC-1 §4.2；W-E1-FREEZE／W-E1-RUN）。 |
| NV-R2-3 | Executor 聲稱的完整 44 種 mutations 之原始 scratchpad／log 不在本 worktree，未取得也未全部重現。Worklog 與 run event 26 有主張；本 reviewer 的獨立 evidence 是本 record 所列 11 種，涵蓋 R-20-8(j) 的最低類型。 | 原 evidence owner＝Executor；需引用完整 44 種時由 **Orchestrator** 取得可引用 evidence。本次不把 11 說成 44，不因未取外部 scratchpad 新增 AC。 |
| NV-R2-4 | Issue body 的聲明 SHA-256 `2185ea4e0ffb454ed6742e52dadf32fa4d6bd4dd614a71fac5f23abdc530194e` 與 RUN:59 一致，可見條款已核對；本次沒有建立時原始 body 檔作 byte-level 獨立重算，亦未連線。 | **dispatcher／Orchestrator** 保留離線原始 bytes 的責任；不據此推定 Issue 異動或列 implementation defect。 |
| NV-R2-5 | 前提 B 的完整正式接線與 #23 的 JSON／Markdown 報告、R-23-8～R-23-11、跨 Ticket invariants 尚非本票 R2 的產物。E1-4 的數量／basis 核對不能證明 caller 使用同一個表的 rows／trip_ids／min_segments。 | **#23 Executor**，後續 **SPEC-E1 SIA Reviewer／Design Authority**；本次只核對 E1-4 docstring 與測試／contract consistency，不代作整合 acceptance。 |

本次沒有 network／GitHub 呼叫，沒有讀取、列出或搜尋私有資料、憑證或 worktree 外路徑；沒有執行 experiments 腳本入口，沒有修改、stage 或 commit 受審內容。唯一建立的檔案是本 audit record。依治理 §4.4，本 subject 沒有未解 blocking finding；正式採用所需的 dispatcher evidence 依 NV-R2-1 辦理，其他 completion／integration predicates 仍由相應 authority 承擔。

Verdict: PASS
