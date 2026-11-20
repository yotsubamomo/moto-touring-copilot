# Issue #32（SPEC-VAL VAL-3）cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`outcome-contract.md`，acceptor 接受版本 `873e37a`）→ SPEC-VAL v1（`derivation-spec-val.md` §3、§4、§6.0、§6.3、§7、§8、§13 CL-VAL-1）及 SPEC-PLN 共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12）→ Issue #32 |
| Subject | 本專用 worktree 的 detached HEAD；BASE `1e5be0c14f39527e0ba272df5a9145d6c180b784`；HEAD `cacc759ece838d8c41dfe2a5293ef9bb3582d278` |
| Implementation | `97250a8f4a335ec624fea4e299835da5cc3b4dcd`；其後 `cacc759` 只新增 Executor worklog |
| Audit kind | **Ticket independent audit, R1, cycle 1；not a Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| 日期 | 2026-11-21 |
| Assurance | Formal，H-4；依 `decision-20261117-high-risk-categories.md` §5 執行適用最低核對 |
| Issue evidence | 採本次 pack 所附完整內文，SHA-256 `e89d8c96fe0e904f580085d164135ee57e607d09bcd9bdfd930e6f0022fb1efe` 與 Run 4 §4 的 #32 列相同；未呼叫 GitHub |

本次未發現 implementation 的 blocking 或 non-blocking finding。第 5 節的五個問題是契約語義／涵蓋範圍的 **DA routing signals**，不是已裁定的實作缺陷；不得把本次 PASS 解讀成這些問題已獲接受、Ticket 已結案或 SPEC-VAL 已 phase-accepted。Bindings 的當次 binding 核對仍由 dispatcher 完成，限制見下節及 NV-32-01。

## 1. Independence 與 model evidence

| Property | 本次的滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread；沒有 Executor 對話、推理或前次 reviewer context。從本次 bounded pack 出發，自行閱讀 contract、source、tests、git 歷史；worklog 的結論只當待驗證主張。 |
| Verifiable binding | 機制依 Bindings §3.3、§3.6、§3.7；dispatcher 應核對本次 rollout 的全部 `turn_context`，再在 Run 4 補記實際 model／effort／sandbox、thread ID、存取核對與 record hash。**受審 HEAD 的 Run 4 尚無本次 #32 R1 dispatch／binding event，不能聲稱已看到或核對該 event。** 可引用的入口是 `run-20261120-oc1-run4.md` §6 **事件 29**（#32 Executor 派工；該列仍為「進行中」），不是本次 R1 的 event。此項正式證據待 dispatcher 補齊；本 reviewer 未存取 worktree 外的 rollout。 |
| Autonomous access | 在本 worktree 自行讀取原始檔、diff／history、執行兩次全套 pytest、AST／isolated import 與自訂 adversarial probes；未以 Executor 挑選的摘要限制範圍。 |
| Self-written record | 本 record 由本 reviewer 自行寫入指定路徑；唯一新增的交付檔案。Dispatcher 依 Bindings §3.3(4) 原樣取用、核對 SHA-256，不由 Executor 代寫或改寫。 |

Model evidence：Run 4 §6 事件 29 記載 Executor 為 `gov-executor`、Opus 5.5／`high`，agentId `a7d080129d8e6cd46`；該 HEAD 尚沒有這次 Executor 全程 binding 的 dispatcher 核對結果。`worklog/issue-32.md` §2 的 (`claude-opus-5-5`, `high`) 80 則明寫是 Executor **自我觀測**，不能代替核對。Primary 為本次 **Codex**；本 worktree 尚無本次實際 model ID／effort 的 dispatcher evidence，不能挪用 #28～#31 的 `gpt-6.1-sol` 紀錄作為本次證據。因此 **no model diversity claim**。以上是證據界線，不虛構已成立的 binding，也不據此重寫實作結論；正式採用前由 dispatcher 處理 NV-32-01。

## 2. Contract grounding、subject 與範圍

已閱讀 root `CLAUDE.md`、Bindings m3（O-6 與 qualification 紀錄）、`.claude/agents/gov-primary-reviewer.md`；治理 v2.2 §2.3、§3.8、§4.1～§4.7、impl-default v2 §6～§7、orch-default v2.2 的 routing／audit／completion 規定。契約語義不足依治理 §4.2 route DA，不自行新增 requirement，也不為此增加 audit round。

Work Contract 核對包括：OC-1 的 scope／AB-7、AB-10、AB-13／授權與限制；SPEC-VAL 的 R5-1～R5-6、DD-VAL-*、RR-1、§6.0 E-1～E-9、VAL-3 全部 AC、§7～§8、CL-VAL-1；SPEC-CON 的 TX-EXPL／DF／SC-1／DD-CON-2／共通禁令；SPEC-PLN 的共用 boundary、AS-3／AS-4／AS-7、FM-6、BLOCKED 與 tracked items。亦核對 PD-5、#29 QDA、#30 QDA、E1 freeze preparation §1.2、高風險 record §5，並閱讀 DESIGN 的規則 5／依賴、SPEC-001 §4.10、§5.4、§7.7、S20，以及 SPEC-RESOLUTION-001 的相關裁決背景。CL-VAL-1 沒有被本票改動，也沒有藉規則 5 改變排序語義。

自行讀取 `rule5.py` 全文、`validator/__init__.py` 的實際 diff、新測試全文、worklog；核對 `plan/display.py`、固定文字／Schema／validator 相關欄位與既有 `results.py`，以及 VAL-1 的 AST／runtime helpers、`tests/test_rule3.py`。未重開 #28～#31 的既有結案 finding。

`git log --oneline -8`、`git log --format='%h %s' 1e5be0c..cacc759`、`git show --format=fuller --stat cacc759`／`97250a8`、`git diff --stat`／`--name-status`／`--numstat 1e5be0c..cacc759` 的結果一致：

| 狀態 | 檔案 | Delta |
| --- | --- | --- |
| A | `src/moto_copilot/validator/rule5.py` | +396 |
| M | `src/moto_copilot/validator/__init__.py` | +13／-6 |
| A | `tests/test_validator_rule5_val3.py` | +904 |
| A | `docs/governance/records/worklog/issue-32.md` | +330 |

只有這四個檔案；BASE 前的 Orchestrator record-only commits 未混入實作範圍。`git diff --check 1e5be0c..cacc759` exit 0。

依 freeze preparation §1.2，以限定路徑的 `git ls-files` 建立 FM-6 清單：16 個檔；另加 `experiments/e1_lite/ANALYSIS_PLAN.md` 共 17 個檔，逐一比較 `git rev-parse 1e5be0c:<path>` 與 `git rev-parse cacc759:<path>`，**全部 blob identity 相等**。限定 `contracts/`、`ingest/`、`pace/`、`experiments/e1_lite/` 的 `git diff --name-only 1e5be0c..cacc759 -- ...` 為空，沒有新增 FM-6 `.py`。E1 凍結未受本票影響。

同一個 diff 對 `plan/`、`sources/`、`validator/rule2.py`、`rule3.py`、`results.py`、`rules.py`、`status.py` 為空。用 `git ls-tree -r --name-only 1e5be0c -- tests` 的 BASE 測試清單與 changed paths 取交集，結果空：**沒有任何既有測試變更**，包括 `tests/test_rule3.py` 與 `tests/conftest.py`。

## 3. 實際執行的 checks

所有命令都在本 worktree，使用 PATH 上的 `python`，未直接指定另一個 interpreter，未改動 `PYTEST_DEBUG_TEMPROOT`。`Get-Command python` 確認解析到本 worktree 的 interpreter。PowerShell 的 UTF-8 console／pipe 設定只供正確傳遞合成中文字串。

| Check／命令 | 實際結果 |
| --- | --- |
| `git status --short`、`git rev-parse HEAD`；寫 record 前再核對 | 初始及寫入前均乾淨；HEAD 為指定 `cacc759…`；指定 record 原先不存在 |
| 前節列出的 git history／diff／blob checks | scope 符合；17 個 freeze-related blobs 相同；既有測試交集為空；diff check exit 0 |
| `python -m pytest -q` | exit 0；**6804 passed in 129.05s (0:02:09)** |
| `python -m pytest -q -rxX` | exit 0；**6804 passed in 118.94s (0:01:58)**；沒有 xfail／xpass／skip 結果 |
| rg skip／xfail 文字搜尋，及 Python AST 掃描 tests/ 全部 `.py` 中的 `xfail`、`skip`、`skipif`、`importorskip` Name／Attribute | rg 只有測試名稱／docstring 中的普通英文命中；**AST markers = []**，沒有 skip／xfail markers |
| PROBE-A：PowerShell here-string → `python -`；自行建立合成 candidate／route，32 組 adversarial Planner-like strings | 正常不明數值 FAIL；format chars／其他文字系統數字／未列單位等結果逐項列於第 5 節；每次結果轉 RuleResult 通過 `validate_rule_result` |
| PROBE-B：同方式，對 16 個被讀取欄位逐一置換／刪除，再測 7 種非字串 text | **151 cases rejected**；`TypeError`／`ValueError`，無 PASS；sentinel 不在訊息或 args，`__cause__`／`__context__` 均 `None` |
| PROBE-C：4 個 candidate time 欄位 × 5 種非 SC-1 字串 | **20 cases rejected**；含結尾換行、不存在日期、24 時、只有 HH:MM、錯誤時區 |
| PROBE-D：`python -` 執行上述 AST、protected paths、BASE 測試交集與 17 blob checks | `skip/xfail AST: []`；`protected path or existing test delta: []`；`FM-6 tracked count: 16`；`17 BASE/HEAD blob identities equal` |
| PROBE-E：`python -` 以 `subprocess.run([sys.executable, '-I', '-c', code], ...)` 啟動新子行程；只插入本 worktree 的 src | `isolated = 1`；validator file 是本 worktree 的 `src/moto_copilot/validator/__init__.py`；bare／full **全部 sys.modules** 的 forbidden hits 都是 `[]`；bare 未載入 rule5，匯入全部公開名稱後 rule5 已載入 |
| PROBE-F：`python -`，逐一擾動 R5-1 的 16 個來源位置 | **19 組來源變更前 FAIL／變更後 PASS** 的成對案例全符；包含 21 位小數秒的合法 SC-1，沒有因精度超過 microseconds 而拒絕；所有 RuleResult 通過 schema |
| PROBE-G：`python -`，針對道路重疊、退化 masks、日期式 token 後綴、normalized log、負油量、空 explanation 與輸入不變性 | 結果見第 5～6 節；空 explanation 被 V-1 拒絕；兩種 Planner-like 文字均未修改 candidate／route |

上述 rg 的實際命令是 `rg -n 'xfail|skip|skipif|importorskip' tests`。

PROBE-B 的 16 個位置：candidate 四個時間欄位、`time_margin_s`；fuel 的 `reserve_pct`、`reserve_l`、`tank_capacity_l`、`consumption_l_per_100km`；一個 checkpoint 的 `arrival_typ`、`arrival_safe`、`fuel_on_arrival_pct`、`fuel_on_arrival_l`；route 的 `ridden_share_pct`、`leg_length_diff_pct`、`distance_m`。每個位置測 `True`、`False`、NaN、±inf、合成 sentinel 字串、`Decimal`、`Fraction`、缺鍵，共 144 例；另測 text 的 `None`、兩個 bool、int、bytes、list、dict 共 7 例。這些 probe 只在記憶體執行，未建立測試或腳本檔案。

PROBE-F 對六個時間來源分別換入不在原集合的 `21:07`；分鐘換成 547；涵蓋比例換成 77（只有 DF-3）；里程差、reserve_pct、checkpoint pct 分別換成 52.6（DF-3／DF-4 為 53／52.6）；距離換成 12345 m（12.3）；四個公升來源分別換成 8.26（8.3）。未把其他候選或 `engine_time_s` 納入來源。

沒有重跑或採信 Executor 的暫存 mutation script；其位於 worktree 外，未存取。其「54 KILLED＋1 equivalent」只是 Executor self-verification 主張，本 audit 的結論來自實際 source／tests 與上列獨立執行。

## 4. R5-*、Rule5Attempt 與逐項 AC

| 項目 | Code／tests evidence 與判讀 |
| --- | --- |
| R5-1 | `rule5.py:217`～`:270` 只從推薦 candidate／route 建立時間、分鐘、percent、km、litres 集合，重用 DF，null 不產生值；負 margin 不產生分鐘；ridden share 只有 DF-3，其餘指定 percent 有 DF-3／4。PROBE-F 的逐來源成對案例及新測試 `test_ac2_null_gives_no_value`、`test_ac2_only_the_recommended_candidate_and_the_route_are_sources` 等符合。 |
| R5-2 | `rule5.py:276`、`:314`～`:317` 對 text／names 做 NFKC，跳過空名稱，按長至短逐字替換 U+FFFC。`test_r5_2_longest_name_first`、`test_r5_2_empty_names_are_skipped`、`test_r5_2_mask_names_are_normalised_too` 與 checkpoint 遮蔽案例均通過。退化非空名稱問題見 QDA-32-05。 |
| R5-3 | `rule5.py:89`～`:114` 的 regex／設定值與契約 (a)～(g) 相同；`:324`～`:332` 依序抽取且遮蔽，時間補兩位、數字字串相等。不是任意數值等價比較；不含單位的數字不抽取。樣式未涵蓋的文字與 sign／token 邊界見 QDA-32-04。 |
| R5-4 | `rule5.py:79`～`:86` 為 P1～P6；`:280`～`:282`、`:320`～`:323` 去空白／臺→台，使用契約寫定的 substring 方向。P1～P6 正反例、NFKC、road_names 與 mask_names 都有證據。道路片段再遮蔽的歧義見 QDA-32-01；substring 的後果見 QDA-32-03。 |
| R5-5 | `rule5.py:334`～`:362` 以出現順序回報 fragments，無片段 PASS、有片段 FAIL；RR-1 建立 RuleResult，reason 只有數量、evidence_ids 空。`rule5_result` 也拒絕不一致的 Rule5Check。normalized「原文」問題見 QDA-32-02。 |
| R5-6 | 模組說明 `rule5.py:39`～`:42` 明確稱為 pattern matching，寫明只能檢查列出的寫法，沒有宣稱能抓出全部說明錯誤；`test_r5_6_the_module_docstring_states_the_limits` 通過。 |
| Rule5Attempt §4.10 | `rule5.py:365`～`:396` 輸出 `attempt`（1～3 的 int，排 bool）、`text_origin`（template／planner／final_output）、`result`、新的 `untraceable_values` list、SC-1 `checked_at`；順序與形狀相符。SC-1 字串原樣保存；有時區 datetime 轉 +08:00，naive／非法日期／錯誤 origin／不一致 check 都拒絕。`test_ac7_*`、E-8 完整結果案例通過。 |

| Issue #32 AC | 實際 evidence 與結論 |
| --- | --- |
| (1) TX-EXPL＋DF 文字 PASS | 新測試 `:126`～`:190` 確實匯入 CON-1 的 TX-EXPL 常數與 DF，不是自行複製文字常數；`test_ac1_template_text_passes` 還逐字核對預期文字。48 種模板形狀及 35 組距離／margin 邊界均通過。**足以證明本 AC**：本票要驗證由該常數與格式組成的文字可被 checker 接受；不要求使用尚未實作的 PLN 組成函式。不能因此宣稱 PLN AS-3／AS-4 已驗證。 |
| (2) 每種 R5-3 寫法與字串格式 | `AC2_CASES`（`:196`～`:263`）、`test_ac2_kilometres_12_3_against_12` 與 null／負 margin／zero margin 案例通過。11:30／11:31、330／331 分鐘、73%／73.0%、12.3／12 公里、7.4／7.5 公升具正反例；km／KM／Km、L 的後接字母限制也有案例。三種日期、小時／個小時、11 點、三點半、十五分鐘一律 FAIL。公尺／米、秒、天各有合格設定與不合格值；200 公尺、30 天、70% PASS，150 公尺 FAIL。永遠不合格類別不要求憑空製造 PASS；測試明確驗證即使對應數值存在也 FAIL。 |
| (3) 無單位數字忽略 | `test_ac3_rule_and_sequence_numbers_do_not_affect_the_result`；自行 probe「規則 1、第 2 站」PASS；同句加入不明公里值仍 FAIL。 |
| (4) 道路與遮蔽 | `test_ac4_*`（`:331`～`:385`）證明 road_names=[台9線] 時台 9 線／臺9線 PASS；台7甲線／國道 3 號／投71線／縣道 118 FAIL；P1～P6 都有正反例。名稱內數字被遮蔽，名稱外相同數值仍檢查；台9線加油站列在 mask_names 時不誤當道路。 |
| (5) S20 road 部分 | `test_ac5_s20_*`（`:412`～`:433`）以模板＋Planner 文字做最後全文檢查；外來道路 FAIL、無 road_names 的道路 FAIL。**按 R5-4 的 accepted substring／固定樣式語義成立**；不是所有自然語言道路名稱均正確的保證。後者的設計限制已 route。S20 數值固定句子的組裝不在本票。 |
| (6) 全形正規化 | `test_ac6_full_width_is_normalised_before_comparing`：１０：１５ PASS／１０：１６ FAIL；全形 %、小數點、L、km、數字、道路空白均通過指定判定。自行 probe 全形 ９９９ 公里仍 FAIL，沒有避開檢查。 |
| (7) Attempt 與出現順序 | `test_ac7_untraceable_values_are_in_order_of_appearance` 以公里→日期→道路→時間→中文百分比的輸入證明記錄順序不是處理階段順序；欄位、三種 origin／attempt、fresh list、SC-1 與 malformed cases 全通過。 |
| (8) E-8 | 測試 helper `:102`～`:114` 讓每次 check 的 RuleResult 經 `validate_rule_result`；`:775`～`:824` 的合成 PlanResult 驗證 rejected／attached／output_validation_error 與 rule5_log，FAIL 不能塞入 explanation.rule5。PROBE-A／F 另獨立檢查 RuleResult，皆通過。 |
| (8) E-9、AB-7 | `:830`～`:889` AST 檢查新模組與 init 的匯入／I/O；isolated subprocess 實際觸發 lazy export／import *，也測 bare import 與 rule3-only。`validator/__init__.py:37`～`:40` 四個名稱都在 delayed-load map，頂層仍只匯入 rule3。全套 pytest 包含未修改的 `tests/test_rule3.py`，全部通過。 |

E-9 證據的精確界線：測試 `_fresh` 先匯入 json／sys、插入本 worktree src，再記錄 module delta。這可證明本次動作**新增**的 modules 沒有被禁模組，但單看 delta 無法排除 baseline 早已含 forbidden module；isolated flag 也不應被當成此斷言的替代。因此本 reviewer 的 PROBE-E 直接對 bare／full 的**完整** `sys.modules` 檢查，兩者 forbidden hits 都空，且核對載入位置。允許的 `plan` 會載入 jsonschema 等依賴，並非 rule3-only；`urllib.parse` 等純解析模組也不等於 HTTP client。實際 source 沒有 dynamic import 或 HTTP 操作。合併 AST、既有未改的 rule3 tests、子行程及完整 module 檢查，足以支持本 subject 的 AB-7／E-9，未發現 import defect。

## 5. Findings 與 DA routing signals

**Implementation findings：無。Blocking：0；non-blocking：0。** 下列不是 finding 的 deferral，也沒有把缺口標成已修正；依治理 §4.2／§4.5 直接 route **Design Authority**，由 Orchestrator 派工並依 P6 追蹤。

| ID | 具體問題、實測 evidence 與 required authority |
| --- | --- |
| QDA-32-01（C-1） | **R5-4 找到道路後，是否要把其片段從 R5-3 的數值掃描排除？若要，與數值片段重疊時排除到哪裡？** `rule5.py:321`～`:323` 經 `_scan:294` 以等長 U+FFFC 替換所有找到的道路。自行測 road_names=[縣道118]、文字「縣道 118 公里。」→ PASS，118 公里沒有進數值抽取；逐字「縣道118 公里。」則在 R5-2 就被遮蔽，同樣 PASS。R5-4 說 roads 在數值前檢查，但未明寫 roads 的替換／重疊政策；R5-3 的替換要求與避免 P2／P6 重複計數也不能唯一決定「仍保留重疊數值檢查」的政策。請 DA 明定道路去重、遮蔽與重疊的順序／結果，並裁定現行行為是否就是所需語義。**不能自行把另一種順序新增為 AC。** |
| QDA-32-02（C-2） | **R5-5「片段的原文」指 NFKC 前的使用者原字串，還是 R5-2 處理後的字串？** 自行測「１２ 公里。」→ untraceable 為 `12 公里`；`:314`、`:292`、`:334` 及 `test_r5_5_fragments_are_recorded_as_they_stand_in_the_normalised_text` 可追溯此結果。R5-2 必須先 NFKC，R5-5 又用「原文」；請 DA 明定 log 的取樣階段及是否需要保留前處理前字元／位置 mapping。本次不把兩個合理讀法之一當成已決要求。 |
| QDA-32-03（C-3） | **請確認 R5-4 的 substring 是刻意允許不完整道路編號，還是 S20 要求道路識別相等？** 自行測 road_names=[縣道118線]、「經縣道 11。」→ PASS；含「鄉道」的 name 對單獨「鄉道」也 PASS。這是 `:323` 的**契約字面結果**，不是 substring 方向寫反。反例：name=縣道136、文字「縣道 136 線」→ FAIL。請 DA 確認「substring」與 S20／OC-1 可追溯主張的界線；若需完整號碼／token boundary，應先形成契約決定，不能讓 Executor 自行改成 equality。 |
| QDA-32-04（C-4；含 C-6 的 sign 後果） | **R5-6 所允許的未檢查文字，是否包含可見數值被格式字元拆開、其他 script digits、未列單位，以及同一數值 token 只匹配後綴／忽略 sign？** 自行測 `999\u200b公里`、`999\u00ad公里`、`999\u2060公里`、`999\ufffc公里`、阿拉伯-印度數字 `٩٩٩ 公里`、天城文數字 `९९९ 公里`、`999 kM`、`999 Liters` 均 PASS；正常 `999 公里` 與 NFKC 後的全形版本 FAIL。candidate 有正 330 分鐘／12.3 公里／7.4 公升時，`-330 分鐘`、`-12.3 公里`、`-7.4 公升` 仍 PASS；`1.30 天` 只抽到 `30 天` 而 PASS。R5-3 明列 `[0-9]`、單位、無 sign／無完整 token 邊界，R5-2 只有 NFKC，R5-6 明示只擋列出的樣式，因此目前**不是偏離 accepted regex 的 implementation defect**。請 DA 裁定是否保留此 operating envelope，或要求移除／拒絕 format chars、處理 U+FFFC、其他 script、單位與完整 signed numeric token；並界定對上位可追溯主張的說明。單純擴充 regex 不能由 reviewer 代作決定。 |
| QDA-32-05（C-5） | **哪些字串可當作可信遮蔽名稱，誰在什麼 gate 保證其合格？** 自行測 masks=[空白] 或 [公里] 時「999 公里」PASS；[%] 對「999%」、[L] 對「999 L」、[999] 對「999 公里」也 PASS。`:315`～`:317` 按 R5-2 遮蔽所有非空字串；空字串確實跳過。R5-2／AS-4 說名稱由工具而來，但沒有寫定純空白、單位、數字的最小資格或拒絕政策。請 DA 明定是否接受這些名稱的全域遮蔽，或指定 producer／caller／checker 的檢查責任及不合格時的結果。依現有 R5-2 不能直接把這些名稱擅自排除，也不能假定未實作的 producer 已保證其不會出現。 |

QDA-32-03～05 在現行明文下的結果可判定，route 的是設計涵蓋範圍／上位主張是否需進一步界定；QDA-32-01～02 涉及兩種合理操作讀法。以上 required authority 均為 **Design Authority**；若其判定影響 OC-1 accepted 語義，再依治理交 acceptor。本 record 不作該 boundary 變更的接受。

## 6. C-1～C-10 的逐項 disposition

| Concern | Reviewer 判讀／後續 |
| --- | --- |
| C-1 | **DA routing**：QDA-32-01；不是以「有寫在 worklog」就接受 D-6。 |
| C-2 | **DA routing**：QDA-32-02；輸出內容可獨立重現，但「原文」的規範讀法待定。 |
| C-3 | **現行 substring 契約內**；設計界線 route QDA-32-03。道路前綴 PASS 不能寫成已證明完整道路識別正確。 |
| C-4 | **現行列舉樣式／R5-6 內**；設計涵蓋範圍 route QDA-32-04。U+FFFC 不只是程式產生的遮蔽字元，原文字串也可帶入，已實測。 |
| C-5 | **現行非空逐字遮蔽契約內**；名稱的可信條件不足，route QDA-32-05，owner DA；Orchestrator 傳給 PLN／G-KB。 |
| C-6 | **契約內的 fail-closed 後果**：DF-6 的負值有 sign，R5-3 group 不含 sign，所以來源只有 -0.4 時「-0.4 公升」FAIL；新測試 `:668`～`:673` 及自訂 probe 均證實。相反的正來源／負文字可 PASS 已列 QDA-32-04，不把「負數總會 FAIL」作一般保證。 |
| C-7 | **契約內的責任分工**：checker 核對它依 R5-1 需要讀的欄位，不是整份 Plan Schema validator。讀取欄位缺鍵／錯型別確實拒絕，null 按 R5-1 不給來源；candidate 的其他欄位、跨欄位一致性與完整結果仍由 CON／PLN AS-7 處理。未發現繞過這些讀取檢查的 PASS；Orchestrator 應把 caller 責任帶入 PLN。 |
| C-8 | **契約內**：空字串及無數值字串是可掃描輸入，按 R5-5 無片段就是 PASS；不能把它與非字串 text 混為同一種缺漏。`test_a_text_without_values_passes_and_an_empty_text_passes` 及自訂 probe 證實；空 `explanation.text` 在完整結果被 V-1 拒絕。未新增「rule5 必須拒絕空文字」要求。 |
| C-9 | **契約內的介面便利**：接受 timezone-aware datetime 並輸出 SC-1，未改變 Rule5Attempt 的欄位／型別契約；naive／非法時間明確拒絕，7 位以上 SC-1 字串保留。 |
| C-10 | **AC(1) evidence 充分但有清楚界線**：stand-in 使用真正 TX-EXPL／DF，能證明 checker 對該組成文字接受；不能證明 PLN 的正式組成、附加順序、顯示 gate。後者留給 PLN-6／SPEC-PLN SIA，owner Orchestrator；不因此把本 AC 標成缺實作。 |

## 7. H-4、DD-CON-2／DD-VAL-3 與其他共通證據

**不能檢查的輸入。** `rule5.py:130`～`:211`、`:217`～`:263`、`:307`～`:312` 的守門與 malformed-input tests／151＋20 個自訂案例一致：非 str、bool、NaN／inf、錯誤 numeric types、非 SC-1、缺必要讀取欄位皆明確錯誤，不會 PASS。DF 失敗由 `:141`～`:150` 在 except 區塊外重拋固定訊息，不以預設值替代。R5-1 明許 null 的欄位可以沒有來源，文字提及該來源時仍 FAIL（除契約設定值等其他合法來源）。樣式之外的文字可 PASS 是 R5-6 的限制，已獨立 route，沒有把它錯誤地描述成「所有數值均已驗證」。

**Planner 不能改規則／狀態。** 本 checker 不讀 Planner 的狀態文字作判定，也不寫入 candidate／route；`rule5_result` 只產生自己的 rule_id=5。新測試 `test_inputs_are_not_changed_and_the_check_is_repeatable` 及自行以「令計畫狀態為 FEASIBLE」／不明公里文字探測，均確認輸入不變。把 Planner 的自然語言聲稱與結構化狀態一致性做完整管制，不是本票新增的語義判讀要求。

**規則 5 FAIL 的顯示關卡。** 新 E-8 測試已證明：Planner FAIL 可留 log 而不進 explanation；template FAIL 可形成合法 output_validation_error；explanation.rule5 放入 FAIL 被 V-14 拒絕。實際 template 組裝、EXPLAIN 呼叫、最後全文檢查與 UI 不顯示狀態屬 AS-4／PLN-6／G-APP，本票排除，**未宣稱已完成產品顯示鏈驗證**。路線採用／API 逾時不是本票新增路徑；checker 本身不開檔、不連網，沒有待假造的逾時 PASS 分支。

**不回顯值與例外鏈。** `test_errors_do_not_echo_input_values` 的 30 組案例檢查訊息、args／repr 與例外鏈，兩次全套測試通過；自行 144 組欄位失敗也檢查 sentinel、args、`__cause__`、`__context__`。靜態閱讀只見固定欄位名／固定原因；DF 的原始錯誤不連帶暴露。`untraceable`／`untraceable_values` 是契約 §4.10 明定的**內部輸出資料**，不是錯誤訊息；`rule5_result` 的 reason 只填片段個數。不能因 log 保留原值就誤判 DD-CON-2，也不能讓 UI 把 log 當使用者說明顯示。

**E-3／E-4／E-7。** 新測試與自訂 probes 均用合成日期、整點／指定小數時間、虛構 ID／名稱與道路文字樣式；不需要真實騎乘資料。新增產品程式只做記憶體轉換，AST 與 source 沒有 file／network／LLM／log 動作；沒有呼叫外部 API。固定 reason 重用已接受 TX_REASON；模組沒有新寫 P90、官方警特報、導航準確度、門檻已驗證或檔案只在本機等宣稱；用語測試通過。這些結果是合成技術檢查，不是 E1 Lite／E2 或產品表現。

## 8. NOT VERIFIED／NOT RUN 與所需 authority

| ID | 項目與原因 | Required authority／後續 |
| --- | --- | --- |
| NV-32-01 | **NOT VERIFIED：本次 Primary 與 Executor 全程 binding／dispatch evidence。** 受審 Run 4 只有事件 29 的 Executor 派工，沒有本次 R1 event、Primary rollout 核對、Executor 完整觀測結果。worklog 的 80 則是自我觀測；過去其他 audit 的 model 不能代用。未讀 worktree 外 transcript，也未虛構 event number。 | **dispatcher／Orchestrator** 依 Bindings §3.3、§3.6 補記並核對；採用本 record 前確認 qualification／有效 mapping／全部 turn_context／存取紀錄／原樣 record hash。這是獨立性正式證據的待補項，不宣稱已經滿足 formal gate。 |
| NV-32-02 | **NOT RUN：真實 GPX、位置資料、holdout、真實天氣／加油站與真實 Planner／API 的表現。** 本次沒有這些資料與執行授權；不需要它們即可完成本票合成驗證。 | **acceptor**（RB-7／RB-3／RB-4）；需要時另依既有 Work Contract 啟動，不能用本 audit 替代。 |
| NV-32-03 | **NOT VERIFIED：正式 PLN 組成／工具名稱 producer／UI 顯示整條鏈。** 本票排除這些實作；目前只驗證 checker、RuleResult／Attempt 與合成 PlanResult 的相容性。 | **Orchestrator** 帶入 PLN-6／G-KB／G-APP；**DA** 處置 QDA-32-01～05，SPEC-VAL／PLN 各自 SIA 另行驗證其整合範圍。 |
| NV-32-04 | **NOT VERIFIED：Executor 暫存 mutation script 的逐項原始執行。** 腳本及完整執行紀錄不在本 worktree，禁止向外取用；本次沒有重現其 55 項 mutation。 | **Orchestrator** 管理 self-verification evidence；本 audit 不依賴該 claim，已以本地 source、全部 tests、自訂 probes 形成獨立判斷。 |

未存取、列出或搜尋 `data/`、`.env`、credentials 或任何 worktree 外路徑；未直接執行 `experiments/` 下腳本；未發出網路請求、GitHub／LLM API 呼叫；未使用 subagents；未修改實作、測試、契約、其他 record、未 stage／commit。交付前以 `python -` 重讀本檔 UTF-8、核對最後一行、計算 SHA-256，並執行 `git rev-parse HEAD`、`git status --short`／`--porcelain`、`git diff --name-only`、`git diff --cached --name-only`：HEAD 未變，tracked／staged delta 均空，唯一新增交付為本檔。最終受審程式仍是指定 HEAD；記錄的 PASS 表示沒有 implementation blocking finding，DA routing 與 binding evidence 不因此視為已結案。

Verdict: PASS
