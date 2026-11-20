# Issue #32（SPEC-VAL VAL-3）cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`outcome-contract.md`，acceptor 接受版本 `873e37a`）→ SPEC-VAL v1（`derivation-spec-val.md` §3、§4、§6.0、§6.3、§7、§8、§13 CL-VAL-1～9）及 SPEC-CON 的 TX-EXPL／TX-CPLABEL／DF／§6.0、SPEC-PLN 共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12、CL-PLN-3）→ Issue #32；本次修改另受 `decision-20261121-issue32-qda.md` 全文 R-32-1～13 約束 |
| Subject | 本專用 worktree 的 detached HEAD；BASE `cacc759ece838d8c41dfe2a5293ef9bb3582d278`；HEAD `23ad31ae2bcc16c86ab3671c452aece2ae773069` |
| Audit kind | **R2 closure review，cycle 1，fresh independent review；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex，Bindings m3 O-6） |
| Assurance | Formal；H-4（規則 5 與說明的顯示關卡） |
| 日期 | 2026-11-21 |
| Issue evidence | 使用派工 pack 的逐字內文，SHA-256 `e89d8c96fe0e904f580085d164135ee57e607d09bcd9bdfd930e6f0022fb1efe`；未呼叫 GitHub |

**結論：一項 Medium／blocking finding：CL-VAL-5 (ii) 的數字沒有依 CL-VAL-3 以碼位記錄。** 另外有兩項 Design Authority routing signals：數字道路名稱的全域遮蔽會使合法固定模板 FAIL；同一遮蔽政策亦可吞掉外來道路寫法及特定數字。後兩項是明列操作規則與其保證之間的設計問題，不自行判定另一種遮蔽政策才是契約。全套測試兩次均通過，不能據此認定本次 deltas 已全部符合裁決。

## 1. Independence、binding 與實際 model evidence

| Property | 本次滿足方式／證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，未繼承 Executor 或 R1 reviewer 的對話。先讀 R1 record 與 DA record，再自行取得 source、tests、diff、history；完成判讀前再次重讀 R1 與 DA 全部 §1～8。正式 records 可以讀取，其結論不預設為真。 |
| Verifiable binding | 依 Bindings §3.3，由 dispatcher 核對本次全部 `turn_context`、有效 mapping、sandbox、存取紀錄、thread ID 及原樣 record hash。**受審 HEAD 的 Run 4 §6 只有事件 34「#32 依 BLOCKED-32-1 裁決修改」且仍記「進行中」；沒有本次 R2 dispatch／binding event。** 不能把事件 30（R1）或 34 冒稱為本次 R2 event；本次 event 與全部 binding 核對待 dispatcher 補記，見 NV-R2-32-01。 |
| Autonomous access | 自行讀取本 worktree 的原始檔與 git 物件，執行兩次完整 pytest、isolated imports、AST checks、自建模板、adversarial／sentinel probes，以及記憶體內的 N01 mutation。範圍不受 Executor 摘要限制。 |
| Self-written record | 本 reviewer 自行建立本檔；未委派 subagent，未由 Executor 代寫。Dispatcher 須依 Bindings §3.3(4) 原樣取用並核對 SHA-256；本 reviewer 不存取 worktree 外的 rollout 或 checkout。 |

**Model diversity（獨立於上表）。** Run 4 §6 事件 29、30 記載 Executor `a7d080129d8e6cd46` 的實際 model／effort 為 `claude-opus-5-5`／`high`，dispatcher 核對 140 則。這是 R1 前的 evidence，不能冒充涵蓋後續修改。worklog §13.7 的 196 則與 §14.7 的 255 則明寫是 Executor 自我觀測，受審 Run record 尚未有本次修改的完整 dispatcher 核對。本次 Primary 是 **Codex**；沒有本次 model ID／effort 的 dispatcher evidence，不能挪用事件 30 的 `gpt-6.1-sol`。因此 **no model diversity claim**。正式 binding 的證據缺口不被本檔虛構補齊。

## 2. Grounding、範圍與 subject identity

依 root `CLAUDE.md`、Bindings m3 O-6／qualification、`.claude/agents/gov-primary-reviewer.md`，以及治理 v2.2 §2.3、§3.8、§4.2～4.7、impl-default v2 §6～7、orch-default v2.2 的 routing／audit／completion 規定執行。本次 R1 沒有 implementation finding；R2 核對的是 DA 要求的 post-R1 deltas、其回歸及直接暴露的問題，未重開 #28～31 的 findings。

契約核對亦包含 OC-1 的授權／限制、AB-7／10／13；SPEC-VAL 的共通禁令、DD-VAL-*、R5-*、全部 VAL-3 AC；SPEC-CON 的 DD-CON-2、SC／DF 與真實文字常數；SPEC-PLN 的 AS-3／4／7、CL-PLN-3、FM-6 與未 ready 範圍；高風險 record §5、freeze preparation §1.2、PD-5、#29／#30 QDA。另查閱 DESIGN 的 NFR1／規則 5、SPEC-001 的 Rule5Attempt／設定值／7.7／S20 與 SPEC-RESOLUTION-001 的相關背景。沒有把未完成的真實 API、氣象、PLN／UI 整合納入本票完成主張。

實際執行 `git rev-parse HEAD`、`git rev-parse cacc759`、`git log --oneline cacc759..HEAD`、`git diff --stat cacc759..23ad31a`、`git diff cacc759..HEAD -- src`／`-- tests`、`git diff --name-only cacc759..HEAD`、兩個實作 commit 的 `git show --format=oneline --name-only`，並核對相應原始檔。

| Code／test delta | 實際變更 |
| --- | --- |
| `validator/rule5.py` | +255／-71；`c7a79ac` 與 `a5c89c2` |
| `validator/__init__.py` | +3／-2；只加 lazy 名稱 `is_mask_eligible` 並同步 docstring 名稱清單 |
| `tests/test_validator_rule5_val3.py` | +347／-12；只有 VAL-3 測試改動 |

`__all__` 由 `_LAZY` 產生。以 AST 去除兩版 init docstring，並從新版 `_LAZY` 移除新增的一個 key/value 後，兩版 AST 完全相同；沒有其他載入行為變更。全部 code／test changed paths 恰為上表三個檔。其他 delta 是 R1 audit、DA records／derivation、Run record 與 worklog，與列出的 record commits 相符；沒有把它們算作 Executor 擴大產品範圍。

FM-6：限定路徑 `git ls-files -- src/moto_copilot/ingest src/moto_copilot/pace experiments/e1_lite` 的 `.py` 加上 `contracts` 四個指定檔，共 16 個；再加 `experiments/e1_lite/ANALYSIS_PLAN.md`。逐一比較 `git rev-parse cacc759:<path>` 與 `git rev-parse HEAD:<path>`：**17 個 blob identities 全部相同**。未執行 experiments。BASE 的其他 tests 與 changed paths 的交集為空；`plan/`、`sources/`、其他 validator modules、`tests/test_rule3.py`、`tests/conftest.py` 均未變更。`git diff --check cacc759..HEAD` exit 0。

## 3. 實際執行的 commands 與結果

所有 commands 都在本 worktree；使用 PATH 上的 `python`，`Get-Command python` 確認位於本 worktree。未指定另一個 interpreter，未改 `PYTEST_DEBUG_TEMPROOT`。自訂 probes 使用 PowerShell here-string → `python -`；只在記憶體執行，未新增腳本。UTF-8 console／pipe 及 `PYTHONIOENCODING=utf-8` 只用於正確傳遞合成文字。第一次探索輸出因 cp950 無法寫出 U+FFFC 而 exit 1，該輪不作證據；修正 I/O 編碼後完整重跑，以下均為成功執行的結果。

| Check／command | 實際結果 |
| --- | --- |
| `python -m pytest -q` | exit 0；**8112 passed in 130.82s (0:02:10)** |
| `python -m pytest -q -rxX` | exit 0；**8112 passed in 122.30s (0:02:02)**；無 skip／xfail／xpass 結果 |
| `python -m pytest -q tests/test_rule3.py` | exit 0；**93 passed in 0.26s**；檔案未改 |
| `rg -n 'xfail\|skip\|skipif\|importorskip' tests`；另以 Python AST 掃描 tests/ 全部 `.py` 的相應 Name／Attribute | rg 只有普通名稱／docstring 命中；**AST markers = []**，無 skip／xfail markers |
| PROBE-R1：自行重建 R1 §5 的 20 組輸入 | 20 組全 FAIL；另以原樣 `999%`＋`[%]`、`999 L`＋`[L]` 及其他三組退化 masks 再核對，5 組全 FAIL |
| PROBE-REVERSE | DA 明列的 7 組 reverse cases 全 PASS |
| PROBE-STEPS | 28 組獨立選擇的 NFKC、字元、道路邊界、資格、數字／單位、兩個 leftover exceptions、lookbehind 正反例符合預期；不代表 CL-VAL-3 碼位輸出合格 |
| PROBE-LOG | NFKC 後混合文字記錄順序符合；`rule5_attempt` 保留順序。其他 script digits 的表示不符，見 R2-32-01 |
| OWN-TEMPLATE | 80 組自行用真實 TX-EXPL／DF／checkpoint_label 組成的模板全 PASS：S2a／S2b × 無道路／正常道路／`61`／混合道路 × 無 S4／命名站／未命名站／不合資格名稱 `101` 的 fallback／混合站 × 有無 S5 |
| TEMPLATE-EDGE | 道路名稱 `1`、`330`、`84.0`、`00` 的合法模板均 FAIL；`加油`、`台9線` PASS；見 QDA-R2-32-01。另以 `con2.plan_result()` 證明 `road_names=["330"]` 的完整合成 PlanResult 通過 `validate_plan_response`，其真實模板仍 FAIL |
| PROBE-ID-ERROR | 四種 ID 位置 × 7 種畸形值及缺鍵／null，共 **36 checks**；全部依 nullable 規則接受或固定 `ValueError` 拒絕，未回顯 sentinel、args 無值、`__cause__`／`__context__` 均空 |
| PROBE-ID-PREFIX | CP02／CP020／CP021、未知 CP09、已知 ID 接分鐘／km 等 6 組符合指定結果；另測 exception suffix、道路遮蔽與其他單位，見 QDA-R2-32-02 |
| PROBE-ELIGIBLE-ERROR | 6 種非 str（含 sentinel bytes／list／dict）全以固定 `TypeError("name must be a str")` 拒絕，無輸入值／例外鏈 |
| H-4／E-8 | 4 條自行選擇的 Planner-like／已知 ID／格式字元／非 ASCII digit 路徑均不修改 candidate／route；RuleResult 全通過 `validate_rule_result`。全套亦執行 rejected／attached／template FAIL／V-14 測試 |
| AST／isolated import | 新模組無 open／print／eval／exec，匯入符合 DD-VAL-2。由 PATH python 的 `sys.executable` 啟動 `-I -c` 子行程，只插入本 worktree src；bare／所有公開名稱兩次的完整 `sys.modules` 禁用命中均 `[]`，isolated=1，載入位置在本 worktree；bare 未載入 rule5，公開名稱載入後有 rule5 |
| R1 helpers 的 AST identity | `_value_sets`、`_checked`、`rule5_result`、`_checked_at`、`rule5_attempt` 與 BASE 的 AST 全相同；R5-1 值集合與輸出欄位未改 |
| PROBE-N01 | 記憶體內只把 `_masked(work, road_names + identifiers, masks)` 換成 `_masked(work, identifiers, masks)`；對 mutant 執行實際 `test_ac4_digits_inside_a_masked_road_name_are_not_values`，**AssertionError KILLED；不是 NameError**；未寫入 source |
| 測試保留核對 | BASE 的 **55 個 test functions 全保留**，新增 20 個；另逐 hunk 檢視原 parameter cases／斷言，無案例刪除。中途新增的 BLOCKED test 於下一修正改名、同案例仍保留 |

20 組 R1 probes 的涵蓋：兩種「縣道118 公里」、不完整「縣道 11」、999 接四種格式／替換字元、兩種 script digits、kM／Liters、三種負號數值、`1.30 天`、五種退化 caller masks。Reverse 為縣道136省略線、兩種 km 大寫、規則4、0.20、鄉道、caller 的台9線加油站。這是逐項重現，不只執行 Executor 的 case list。

PROBE-STEPS 另包含：Cf 藏在名稱仍 FAIL；全形 `１２．３ 千米` PASS、`１２．０` FAIL；`台9甲線` 不支持台9線；`縣道136` 不支持縣道13；合格兩字以上名稱與不合格單字／數字名稱；`規則\t5` PASS、05／第2站／+0.20／0.200 FAIL；中文數字不加單位 PASS、三分鐘 FAIL；200／150 meters 正反例；30天／70%；signed／千分位；`，12.3`／`，12`；數字前無數字的點與數字後的點；61分在道路遮蔽後 FAIL。

## 4. R-32-1～13 的 closure 判讀

| 要求 | 判讀與 evidence |
| --- | --- |
| R-32-1 | **未完整符合：R2-32-01。** 其餘順序符合：NFKC → Cf/Co/Cn/U+FFFC／其他 Nd → 名稱／ID 遮蔽 → P1～P6 → CL-VAL-2 → R5-3 (a)～(g) → leftover。樣式／單位／例外均是模組常數，值集合與 DF 未改。 |
| R-32-2 | 模組說明已改寫順序、兩種未檢查的中文數字／文字數字、pattern-matching 限制；CL-VAL-7／8 的說明也已同步。不能因此忽略實際 log 缺陷。 |
| R-32-3 | 明列 FAIL probes 與 reverse PASS 全符合；新的 script digit tests 的 FAIL 判定正確，期待的 log 內容錯誤（R2-32-01）。 |
| R-32-4 | 列舉的 1152 組及原 48＋35 組測試通過，本 reviewer 80 組亦通過；**不能宣稱所有固定模板 PASS**。數字名稱與 DF 數值碰撞的反例見 QDA-R2-32-01，交 DA 解決明列規則之衝突。 |
| R-32-5 | 既有 assertions 的每一項改動有對應 CL，無刪例；逐項見第 5 節。 |
| R-32-6 | worklog §13.6 已將 C-1～5 引至本 DA record；D-6／D-8 已更新。但 D-8 說 (ii) 以碼位記錄，與 source 不符，不能據 worklog 認定完成。 |
| R-32-7 | code／test 只在授權三檔（含 §8.5 追加的 init），worklog 是指定檔；其他 records 是 dispatcher／DA commits。FM-6、其他 modules／tests 未動。 |
| R-32-8 | ID 清單、樣式與 null／非字串／缺鍵核對符合；使用 `plan.schema` 的既有 anchored patterns，包含禁止結尾換行；沒有新增任意 ID 字串來源。ID 不受 caller 資格限制。 |
| R-32-9 | road_names 的 NFKC／strip 後非空名稱一律遮蔽，caller masks 才套資格；字面符合 CL-VAL-8，但其設計後果見兩項 DA signals。 |
| R-32-10 | `NUMBER` 的 `(?<![0-9])(?<![0-9][.,])` 符合 CL-VAL-9；逗號後正確數值 PASS、非集合數值／千分位／錯誤小數 FAIL。 |
| R-32-11 | 公開 `is_mask_eligible`、lazy／`__all__` 及 E-9 符合。反覆去除方式已被 DA §8.4 接受；非 str 固定錯誤。 |
| R-32-12 | 未命名站、數字道路兩維度及所列反例、public predicate 正反例均存在且通過；12 個舊組合與 BLOCKED test 已改回 PASS。但列舉不涵蓋 QDA-R2-32-01 的數值碰撞。 |
| R-32-13 | worklog §14 開頭明確 supersede §13 的 BLOCKED 狀態，逐一引用 DA §8 處置 BLOCKED-32-1、C-11～14；§14.2 列 assertions，無刪例。此 historical BLOCKED-32-1 的解決不等於本次 review 已通過。 |

## 5. R-32-5／後續 assertion changes 的逐項核對

以下以 `git diff cacc759..HEAD -- tests`、worklog §13.2／§14.2 與實際 assertions 對照，保留中間修改的理由，沒有把 tests 改成較容易通過當成 closure。

| 原案例／斷言變更 | 所依據 CL 與判讀 |
| --- | --- |
| 未命名站的原 12 組 PASS → 中間 FAIL → HEAD PASS | CL-VAL-5 (v) 曾揭露 ID 數字；DA §8／CL-VAL-7 明令恢復。原參數全在，HEAD 斷言 PASS 正當。 |
| `123:45`／`12:345` 從空清單改記 123、45、12、345 | CL-VAL-5 (v)；非法時間的剩餘數字不可忽略。 |
| `12LX` 從空清單改記 12 | CL-VAL-5 (iv)(v)；L 後接字母不算單位，數字仍要檢查。 |
| 規則1／4旁的第2站、3個檢查點、第12段改記 2、3、12 | CL-VAL-5 (v)；只豁免「規則」後的1～5。 |
| 規則2＋第2站＋12公里的 FAIL 清單加入 2 | 同上；原 FAIL 保留，診斷更完整。 |
| 已知 CP02＋0.20＋8趟從 PASS 改 FAIL；中間 ID digits 後由 HEAD 移除，只留下8 | CL-VAL-5 (v)＋CL-VAL-7；0.20 仍是例外，ID 來自 fuel plan。 |
| `投 71 線` 原 PASS 改記71；另增未加空白的投71線 PASS | CL-VAL-5 (v)；P6 未允許該空白，不刪舊輸入。 |
| 全形逗號後的12公里，中間只記12，HEAD 恢復記12公里 | CL-VAL-9；原案例保留，另增有空白案例。 |
| 負來源 -0.4 公升：原 FAIL 改 PASS，新增 U+2212 PASS、無 sign FAIL | CL-VAL-5 (iii) 明令完整 signed 字串比較；不是任意放寬數值等價。 |
| 原文 U+FFFC 的兩端新增碼位 fragments | CL-VAL-5 (i)／CL-VAL-3；原12公里 fragment 保留。 |
| SENTINEL7731＋7731公里新增裸7731 fragment | CL-VAL-5 (v)；reason 仍不回顯7731，內部輸出與錯誤訊息分開。 |
| 中間新增的 BLOCKED test 改名並由 FAIL 改 PASS | CL-VAL-7／R-32-12 明令；同一 unnamed-label 輸入仍在，並核對標籤含 CP02。 |
| 資格測試由內部 helper 改呼叫兩個 public exports | R-32-11；期待 bool 不變，增加 public interface coverage。 |

`test_r5_2_longest_name_first` 只是增加兩字名稱案例，原單字「路」的三個 assertions 保留。原 AC2 parameter inputs、S20 inputs 與 BASE 的所有 test functions 也都保留。**以上既有 assertions 的修改本身均有契約理由；新增 Nd 診斷 assertions 的問題另列 finding，不以「沒有刪例」掩蓋。**

## 6. Finding

### R2-32-01 — CL-VAL-5 (ii) 的 fragment 未按 CL-VAL-3 記成碼位

- **Severity：Medium；blocking。** 本次 closure 明確要求落實 CL-VAL-2～9 及 `untraceable_values` 的指定內容；這是可觀察的輸出契約違反，測試又把錯誤內容固定為期待值。不是因偏好另一種診斷格式而提出；雖然 FAIL 判定未變，仍不能把這項 required delta 標為完成。
- **Contract：** DA record `decision-20261121-issue32-qda.md:48` 明寫 CL-VAL-5 **(i)(ii)** 的片段以字元碼位記錄。§8.4 接受的 D-21（worklog `issue-32.md:360`）與更新的 D-8（`:368`）也重申此點。沒有只對 (i) 適用的例外。
- **Source evidence：** `rule5.py:490` 對 OTHER_SCRIPT_DIGITS 呼叫 `_scan` 時沒有 `record` 轉換；`_scan` 預設保存 `match.group(0)`，`rule5_attempt:563` 再原樣複製。相反地，(i) 已正確轉成 `U+....`。
- **獨立重現：** `check_traceability("٩", candidate=<合成候選>, route_summary=<合成摘要>, mask_names=[])` → `FAIL`、`untraceable=("٩",)`；`rule5_attempt(1,"planner",check,CHECKED)` → `untraceable_values=["٩"]`。單字元的要求無串接歧義：應是 `["U+0669"]`。`९` 同樣回傳原字元而非 `U+096F`；`٩٩٩ 公里` 回傳 `("٩٩٩", U+FFFC字元+" 公里")`。
- **Test evidence：** `tests/test_validator_rule5_val3.py:948`、`:1073` 的 expectations 正是原 script digits；因此 8112 passed 沒有證明 CL-VAL-3 成立。
- **Required fix／owner：** Executor 經 Orchestrator 執行 targeted correction：讓 (ii) 的單字元及連續 Nd run 以碼位內容記錄，仍維持每個 run 一個片段、出現順序與 FAIL 判定；加入單字元 `٩`／`९` 的明確正確 expectations，調整現有相關 expectations 並更新 worklog，不刪案例。若多字元 run 的碼位分隔格式需要裁決，將那個有限問題交 DA；不影響目前單字元違反已可確定。重跑相應 log／E-8 與回歸檢查。

本次沒有新增 non-blocking finding，故沒有以 non-blocking disposition 延長 cycle 的事項。

## 7. DA routing signals（不是自行新增 implementation requirements）

### QDA-R2-32-01 — CL-VAL-8 全域遮蔽與固定模板必須 PASS 直接衝突

**Evidence。** `rule5.py:430`、`:436`、`:437`、`:492` 對所有逐字出現的道路名稱先遮蔽；`:499` 再把接單位的 MASK 判為無來源。`road_names=["330"]` 是允許的非空字串名稱；以真實 TX-EXPL／DF 組成 S1＋S2a＋S3r，候選 `time_margin_s=19800`，正確文字為：

```text
計畫狀態：FEASIBLE。建議出發時間 08:00，典型抵達 11:00，保守抵達 11:30；時間限制 17:00，餘裕 330 分鐘。路線約 84.0 公里，主要道路：330。
```

實測 `Rule5Check(result='FAIL', untraceable=('\ufffc 分鐘',))`。來源是 `tests/test_plan_con2.py` 的 `plan_result()`，只替換 `route.road_names`；**`plan.validate_plan_response(result) == []`**，不是畸形輸入。自建完整模板（另含未命名站 S4、S5）也同樣失敗。名稱 `1` 使時間被拆開，回報 `00`、`30`、`7:00`；`84.0` 使正確公里被 CL-VAL-2 拒絕；`00` 同樣拆壞時間。這是 R1 之後收緊直接暴露的回歸界線，不是只有尚未實作的 PLN 組裝問題。

**Precise question／required authority = Design Authority。** R-32-4、DA §8 開頭／§8.6、CL-PLN-3 要求固定模板必須 PASS；CL-VAL-8 同時明令每一個非空道路名稱全域逐字遮蔽，CL-VAL-2 又明令上述 MASK＋單位 FAIL。數字名稱與模板的時間／分鐘／公里相同時，應如何同時成立？請 DA 明定遮蔽的上下文／優先序或其他合法契約修訂，以及對 PLN-6 的影響。不能由 Reviewer／Executor 擅自跳過 CL-VAL-2、拒絕合格道路名稱、修改 TX-EXPL，或限制成只有 `61` 才支援。

這個反例推翻「所有模板一律 PASS」的主張，但目前程式正是明列順序的字面結果；故依治理 §4.2 將規則衝突 route DA，**不把未經裁決的另一種算法列為 implementation blocking finding**。R-32-4 的 universal closure claim 不成立；P6 不得視為完成。

### QDA-R2-32-02 — 新遮蔽與道路模式、未列單位、例外 suffix 的互動

獨立實測（使用相同合成候選）：

| 結構／文字 | 實際結果與意義 |
| --- | --- |
| `road_names=["61"]`；`台61線`、`國道61號`、`縣道 61` | 三者 **PASS**；數字先被遮蔽，P1／P2／P3 已看不到完整道路寫法。來源只有裸61，沒有這三個完整名稱。 |
| 同一來源；`61 分鐘`、`61 minutes` | **FAIL**；指定的 MASK＋單位防護有效。 |
| 同一來源；`61 meters`、`61 h` | **PASS**；CL-VAL-2 的列舉沒有 meters／h，而 CL-VAL-5 (iv) 有；數字已不在 R5-3 的輸入。已知 ID 接這些單位亦受相同列舉界線影響，不能聲稱所有單位都受保護。 |
| 已知 CP02；未知 CP020／CP021、CP09 | **FAIL**；普通前綴不會吞掉 suffix digits。 |
| 已知 CP02；`RS-0a1b2c3d4e-CP020.20` | **PASS**；已知 ID 前綴先遮蔽，剩下0.20被裸設定值例外接受。這是文字中更長的 ID-like token，沒有先通過整段 ID-pattern 檢查；不是聲稱它本身是合法 checkpoint ID。 |
| `road_names=["999 公里"]`；`999 公里` | **PASS**；整段名稱及數值／單位一起被遮蔽，CL-VAL-2 沒有留下單位可抓。這是字面政策的涵蓋限制，不能說只要數值接單位就一定 FAIL。 |

**Precise question／required authority = Design Authority。** CL-VAL-7／8 所謂承認結構中的值，是承認任意位置的逐字子字串，還是必須區別完整 ID／完整道路名稱與另一個數值或道路 token 的一部分？若維持前者，請明定對 S20／AB-10 與「不放寬其他數字」主張的限制；若要禁止上述結果，請先定義邊界及 CL-VAL-2 的單位清單如何與 (iv) 對齊，再派實作，不能由 reviewer 自行加 regex／語義檢查。這些結果來自明列全域遮蔽及有限單位清單，故 route 設計涵蓋範圍，不假造已決的 implementation requirement。

上述問題由 Orchestrator 依 routing table 直接交 DA；若 DA 認定需要改 OC-1 accepted boundary，才依治理交 acceptor。這裡沒有自行替 DA 作 boundary change／capability escalation 判定，也沒有以 routing signals 取代 R2-32-01。

## 8. C-15～17、fail-closed 與 DD-CON-2

| Concern | 獨立判讀 |
| --- | --- |
| C-15 | **在契約內。** R-32-8 明令不合格 ID 用固定 ValueError，包括非 str／缺鍵；36 checks 亦確認 nullable／pattern／結尾換行。與其他欄位用 TypeError 的差異不是 defect。 |
| C-16 | **同長 tie 的給定順序本身在 HOW 範圍內**：契約只規定長至短，沒有指定 tie-break；source 使用 stable sort，確為道路、ID、caller 的順序。已補獨立 overlap probes：road=`ab1`、caller=`b12`、text=`ab12` → FAIL `2`；road=`b12`、caller=`ab1`、相同文字 → PASS；road=`61x`、caller=`x12`、text=`61x12` → FAIL `12`。不能聲稱 overlap 已有共同的追溯語義；若 DA 預期「任何來源覆蓋均可」，需在 QDA-R2-32-02 一併明定，Reviewer 不自行改成 union masking。 |
| C-17 | **更正方式在契約內，舊證據不得再採信。** §14.4 明確撤回 §13.4 N01 的 NameError kill；本次獨立在記憶體重建正確 N01，用實際 regression test 得到 AssertionError kill，確認真正測到道路遮蔽缺失。其他暫存 mutation 的整批數字未獨立重跑，見 NV。 |

Malformed 新 ID／public predicate 路徑均明確拒絕而非 PASS；sentinel 不在 exception 的訊息／args／cause／context。原 R5-1 數字與時間守門未變，完整 malformed-input tests 通過。CL-VAL-5 (i)(ii) 都會 FAIL，即使字元出現在待遮蔽名稱中也不能由後續 MASK 抹掉已記錄的 failure。QDA-R2-32-02 是明確需 DA 處置的 fail-open **涵蓋界線**，因此本檔沒有概括宣稱所有 traceability 路徑已 fail closed。

`rule5_result` 只產生 rule_id=5、固定 reason 或片段數，不回顯片段；`untraceable_values` 是內部輸出，不是 exception／UI 文字。E-8 證明 FAIL 可以留 log 而不能放到 explanation.rule5，template FAIL 可形成合法 output_validation_error；Planner-like text 不修改候選或狀態。真正 AS-4／AS-7／UI 不顯示整合仍屬 PLN-6／G-APP，未假造已完成。產品程式無 I/O／網路／LLM／logger，沒有 API timeout 後補 PASS 的新增分支。這些是合成檢查，不是 E1 Lite／E2 或真實 Planner 表現。

## 9. NOT VERIFIED／NOT RUN 與交付界線

| ID | 項目與原因 | Required authority／後續 |
| --- | --- | --- |
| NV-R2-32-01 | **NOT VERIFIED：本次 R2 dispatch／全程 binding，以及 Executor post-R1 全程 binding。** 受審 Run 4 無本次 event；只有既往 R1 核對與 Executor 後續自我觀測。 | **dispatcher／Orchestrator** 依 Bindings §3.3／§3.6 記錄本次 event、核對實際 model／effort／sandbox、全部 turns、存取範圍與原樣 record hash；不能把本檔自述當 rollout evidence。 |
| NV-R2-32-02 | **NOT VERIFIED／NOT RUN：真實騎乘／GPX／holdout／真實道路名稱與加油站／天氣／Planner API 表現。** 本次只准合成、mock、無網路。 | **acceptor**（私有資料逐路徑授權及任何 API 支出）；本 audit 不需要這些資料，亦不能代替其驗收。 |
| NV-R2-32-03 | **NOT VERIFIED：正式 PLN／G-SRC／G-KB／UI 整合。** 自建模板與 E-8 是 checker 相容證據，沒有正式 assemble／顯示鏈的完整執行。 | **Orchestrator／DA** 帶入 PLN-6、相關 producer 與 SIA；先處置 QDA-R2-32-01／02，不得把數字道路的安全性當已證明。 |
| NV-R2-32-04 | **NOT VERIFIED：Executor worktree 外的 mutation scripts／完整原始 logs 及其整批統計。** 禁止取得外部路徑；沒有依賴其 kill 數形成 verdict。 | **Orchestrator** 管理 self-verification evidence；本 reviewer 只獨立證明本檔記載的記憶體 N01。 |

未存取、列出或搜尋私有資料、憑證或 worktree 外路徑；未執行 experiments 腳本、網路／GitHub／LLM API，未派 subagents，未 stage／commit。唯一新增交付為本 audit record；tracked／staged source、tests、契約及其他 records 均未修改。交付時重新核對 HEAD、status、record UTF-8 與最後一行並計算 SHA-256，供 dispatcher 原樣採用。依治理，R2 的 unresolved blocking 走一次 Alternate Review；純設計問題直接 route DA，不新增 R3／R4。本檔不作 Ticket completion、phase acceptance 或 release authorization。

Verdict: BLOCKING
