# Issue #31 — cycle 1 R1 independent audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-VAL v1（`derivation-spec-val.md` §3、§4、§6.0、§6.2、§7、§8、§13 CL-VAL-1）及 SPEC-PLN 的共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12）→ Issue #31（VAL-2） |
| Issue 來源 | 本次 dispatch pack 逐字附錄；宣告的 UTF-8 SHA-256 `a450d56256ce0ce9cde41ccf030613e6073f650a970b2736a855a60672bdd8c8` 與 run record §4 VAL-2 列相同；另直接核對 Spec §6.0、§6.2，沒有呼叫 GitHub |
| Subject | 本 worktree 的 detached HEAD `5783d22c279faad9dcfe119a08eb2cf3ef0f7fe5` |
| BASE | `d33a97b568e6909cf3cdfe64255ecd6c7975c41e` |
| Implementation | `7eaa55c0a13e43fc458d26c24b746b85c0444a40`；`5783d22` 只新增 worklog。`17585d0..d33a97b` 是 Orchestrator 的 run record 更新，不是本次實作 |
| Audit kind | **Ticket independent audit, R1, cycle 1；不是 Spec Integration Audit** |
| Role | `primary_reviewer`（Codex；Bindings m3 O-6） |
| 日期 | 2026-11-21（Asia/Taipei） |
| 高風險 | H-4；最低核對依 `decision-20261117-high-risk-categories.md` §5 |
| 結果 | 一項 Medium / blocking finding：R1-31-01。沒有 non-blocking finding；C-1～C-11 的介面與設計選擇均在目前契約內 |

## 1. Assurance：independence 與 model evidence

| Assurance | 滿足方式與證據界限 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，只收到本次 bounded pack，未繼承 Executor 對話、推理或既有 Reviewer context。worklog 是待查證主張；判斷來自磁碟上的契約、原始碼、git 歷史、實際測試與本 Reviewer 的探測 |
| Verifiable binding | 採 Bindings §3.3 O-6 的 dispatcher 核對機制，由派工者把全程 rollout 的 model / effort / sandbox、thread、工具路徑及 record hash 記入 run record。本 Reviewer 不讀 worktree 外的 rollout。**此 subject 中 run record §6 目前最後一列是事件 23（#31 Executor dispatch，`run-20261120-oc1-run4.md:108`），尚無本次 #31 R1 dispatch/binding event。** 本次派工文字是本 review 的 designation；不得把 #30 R1 的事件 19 當作本次證據。全程 binding 的最終核對仍待 dispatcher 補入，見 NV-31-01 |
| Autonomous access | 在此 worktree 自主讀取契約、完整變更檔、git diff / log / commit、測試及既有 plan / validator / contracts 介面；自行執行兩次 full pytest、定向測試及記憶體內 probes。沒有依 Executor 選出的測試摘要限制範圍 |
| Self-written record | 本 Reviewer 以自己的工具直接建立本檔，findings 與 verdict 均由本 Reviewer 撰寫。沒有修改實作、測試、契約、worklog 或其他 records；沒有 stage、commit、派 subagent。dispatcher 後續核對本檔 hash 與唯一新增路徑，依 O-6 保留原文 |
| Model evidence（與 independence 分開） | Executor：run record §6 事件 23 記載 `gov-executor`，Opus 5.5 / `high`，agentId `a14bc7ccee1ed25bd`；worklog §2 自述 `claude-opus-5-5` / `high` 116 則，但明言這不是 dispatcher 的全程核對。Primary：本次是 Codex；此 worktree 沒有本次 rollout 的實際 model ID / effort 全程證據。不以 qualification probe 的 `gpt-6.1-sol` 或先前 review 的 model 推定本次實際 model。**no model diversity claim**。兩方全程 binding evidence 的缺口交 Orchestrator 補證，不冒稱已核對，見 NV-31-01 |

Bindings 的 qualification 已記載於 §8.2 #7；它建立 O-6 的可用機制，不能取代每次 dispatch 的 binding 核對。上述待補證是 audit 可被正式採用前的 assurance follow-up，不是另外一項 implementation finding。

## 2. 審查範圍與契約依據

直接閱讀 `CLAUDE.md`、`.claude/agents/gov-primary-reviewer.md`、Bindings m3、治理本文 §2.3、§3.8、§4.1～§4.7、impl-default v2 §6～§7 與 orch-default v2.2 的 completion predicates。另核對 OC-1、SPEC-VAL、SPEC-CON 的 DD-CON-2 / DF / V / §6.0 E-1～E-7、SPEC-PLN 的共用 boundary、H-4 record §5、freeze preparation §1.2、PD-5 的支出限制、#29 與 #30 的 QDA records（含 CL-VAL-1）。

產品判準核對 `DESIGN.md` §4.1、§4.2、§9.2 與 SPEC-001 §2、§4.6、§4.7、§5.2、S9 / S21 / S81，並參照 SPEC-RESOLUTION-001、既有 `plan/`、`validator/results.py` / `rules.py` / `status.py` / `rule3.py`、`contracts.validate.checkpoint_arrival`。新增模組與新測試均從磁碟閱讀，不把 Executor 的 mutation report 當作 independent evidence。

BASE..HEAD 共六個檔：

```text
A docs/governance/records/worklog/issue-31.md  339 lines
A src/moto_copilot/sources/__init__.py         16 lines
A src/moto_copilot/sources/fuel.py            517 lines
M src/moto_copilot/validator/__init__.py        15 changed lines
A src/moto_copilot/validator/rule2.py          223 lines
A tests/test_sources_fuel_val2.py            1282 lines
6 files changed, 2387 insertions(+), 5 deletions(-)
```

既有 `validator/__init__.py` 的實際 delta 是說明文字、`judge_rule2` 的 `_LAZY` entry，以及 `__getattr__` 內的模組對照；沒有把 `sources` 放進 validator。其他實作都是新檔。

## 3. Finding

### R1-31-01 — `judge_rule2` 對缺漏／畸形的檢查點油量仍回傳 PASS

- Severity：**Medium；blocking**。
- 契約依據：SPEC-VAL §8.1 SVAL-AC3「沒有任何路徑把缺漏、失敗或未知判為 PASS」；§4.1 DD-VAL-3；H-4 record §5 的缺漏與失敗路徑必須 UNKNOWN 或明確錯誤；DESIGN §4.2 規則 2 的 PASS 前提是檢查點油量已知且均不低於 reserve。本次 dispatch 亦明確要求 fail-closed malformed-input probes。
- 位置：`src/moto_copilot/validator/rule2.py:112` 只檢查 row 的部分鍵存在；`:133` 起核對 reserve；`:144` 的 `_finite(fuel_on_arrival_l)` 只適用於 **已列在 `below_reserve`** 的 rows。沒有任何異常清單時，`:221`～`:223` 無條件建立 `R2_FUEL_OK`。
- 實際重現：從 `compute_fuel_plan` 的合法結果複製一份，只把終點的 `fuel_on_arrival_l` 依序改成 `None`、NaN、inf、`True`、合成字串、dict，維持空的 `below_reserve` / `closed` / `hours_unknown`、`eta_unknown=False`、`profile_missing=()`。六次都得到 `PASS / R2_FUEL_OK`，且回傳的 RuleResult 都通過 `plan.validate_rule_result`。`None` 案同時把百分比改成 `None` 時，嵌入 PlanResult 後，**`plan.validate_plan_response` 亦回傳 `[]`**。不能依賴下游 Schema 彌補這條缺漏路徑。
- 同一 root cause 的補充探測：把 checkpoints 清空、把站的 `station_status` 改成未定義字串、把終點 `kind` 改成 list，也都回傳 PASS。這些不是不同 findings。
- 影響界限：正常且未被改動的 `compute_fuel_plan` 輸出，在現有 AC 測試與本次算術探測中正確；本 finding 是公開 consumer 邊界接到缺漏／畸形 computation 時 fail open。`FuelComputation` 含可變 dict，型別本身不能保證這個邊界；目前 partial checks 與測試沒有涵蓋此類輸入。
- Required fix / owner：**Executor** 補齊 `judge_rule2` 實際消費之 computation 的一致性與型別檢查；在缺油量未由 Profile / ETA / UNKNOWN 傳播解釋、非有限值、bool / 非數值、無效 kind / status 或空的必要檢查點結構時，以固定訊息明確拒絕，不得回傳 PASS。保留 FU-7 的未取位清單作判定依據，不能從取位後數值重算低於 reserve；保留 AC(5) 手組 CLOSED + ETA unknown 的優先序測試。新增上述 consumer regression cases，再執行相關測試及 full pytest；不需要修改 `plan/` 或其他受保護模組。
- 分類理由：這是 accepted fail-closed contract 的具體違反，會把未知的終點油量描述成符合 reserve；不是文字偏好或新增需求。無證據顯示正常 producer 路徑已產生此壞資料，因此列 Medium；因 H-4 與明確契約影響列 blocking。

可在本 worktree 以 `python -` 重現的最小程式（先將 `src` 與 `tests` 的絕對路徑加入 `sys.path`；與 pytest 的本地 import 設定一致）：

```python
import copy
import sys
from pathlib import Path
sys.path[:0] = [str(Path("src").resolve()), str(Path("tests").resolve())]
import test_sources_fuel_val2 as t
from moto_copilot import plan

comp = t.fuel(t.single_leg(), [], tank=20, consumption=5, reserve=20, start=100)
bad = copy.deepcopy(comp)
bad.plan["checkpoints"][-1].update(fuel_on_arrival_l=None, fuel_on_arrival_pct=None)
rr = t.r2(bad, t.single_leg())
print(rr["result"], rr["reason_code"])
print(plan.validate_plan_response(t.embed(bad.plan, t.ONE, rr)))
# 實際輸出：PASS R2_FUEL_OK
#           []
```

Non-blocking findings：無，故無需另列 non-blocking disposition。R1-31-01 未解決；本次未進行修正或 R2。

## 4. Issue #31 AC 與 FU / R2 核對

下表的 PASS 限於該列明定的案例與合法 producer 輸出，不抵銷第 3 節 consumer fail-closed finding。

| AC / 規則 | 直接證據與本次結論 |
| --- | --- |
| AC(1)，FU-1 / FU-2，S81 / S21 | PASS。`fuel.py:454` 按 checkpoint number 的 travel order 只保留 start、已安排的站、turnaround、end；`:463` 經 `checkpoint_arrival` 取得休息前的抵達時間，start 為 null。新測試 `:217` 核對主要合成目錄與 `pace.compute_eta` 輸出符合契約 2 / 4；`:232`、`:251` 排除 waypoint / 未安排站；`:257` 同一 `station_ref` 的 CP02、CP05 分別列出；`:275`、`:286`、`:297` 涵蓋折返點、休息前抵達及輸入排列。沒有把 waypoint 當 station |
| AC(2)，FU-3 / FU-4 | PASS。距離使用兩個 listed checkpoints 的 `[previous_count, count)` 路段和；OPEN 抵達後才加滿，CLOSED 不加。除了 `test_fu3_fu4_fuel_use_equals_the_hand_computation`，Reviewer 自訂 12.5 / 37.5 / 5 / 45 km、tank 16 L、start 62.5%、consumption 4.8、reserve 25%：起始 10 L；三腿 12.5 / 37.5 / 50 km 用 0.6 / 1.8 / 2.4 L；第一站 OPEN、第二站 CLOSED，抵達值 10 / 9.4 / 14.2 / 11.8 L，reserve 4 L。與輸出差均小於 1e-9。確認不用 RouteSummary.distance_m |
| AC(3)，FU-4 / FU-6，S9 | PASS。`:368` 的完整包覆與等於邊界為 OPEN 並補油；safe 超過 close 1 秒為 CLOSED 且不補。空時段為 CLOSED；None / 缺鍵為 UNKNOWN；UNKNOWN 本站到站前油量仍已知，之後所有值 null；後續 OPEN 不恢復。ETA unknown 時各站 UNKNOWN、抵達時間 null。`:405`、`:437` 等案例通過。Reviewer 另用 Fraction oracle 比較 36 組到站小數秒與 datetime 營業邊界，含 7、30、60 位小數、相等與微秒邊界，均正確且原字串保留，未重現 #29 的精度截斷 |
| AC(4)，FU-5 / FU-8 | PASS（producer）。缺 tank、缺 consumption、兩者都缺：reserve_l / 全部油量 null，分別記錄缺項且 R2_PROFILE_INCOMPLETE；ETA unknown 同時存在時遵循較高優先序。0% 出發從 0 開始，10 km 後可為 -0.4 L，未預設滿油。`:513`～`:567` 有證據；Reviewer 另對數值參數的 bool / NaN / ±inf / 字串 / dict / list 逐一確認明確錯誤 |
| AC(5)，R2-1 / R2-2 | PASS（指定判定案例）。六種 reason_code 均經 RR-1 回傳並自檢；順序為 below → closed → ETA unknown → profile missing → hours unknown → OK，reason 使用第一個 ID。`:640` 低油量 + 另一站缺時段為 FAIL；`:657` 手組 CLOSED + ETA unknown 為 FAIL；`:672` ETA unknown + 缺 Profile 為 R2_ETA_UNKNOWN。其他優先序、無站的 OK 文字及 UNKNOWN reason_class / guidance 均有測試。畸形 computation 的額外路徑為 R1-31-01 |
| AC(6)，FU-7 / DF-4 / DF-6 | PASS。6 L − 40.8 km × 5 / 100 = 3.96 L，reserve 4 L，判定 FAIL，顯示兩者為 4.0 不改判定；正好 4 L 不在 below 中。5.25 → 5.3、-0.275 → -0.3、-2.75% → -2.8% 的 half-up 與負數方向正確。百分比從未取位公升計算，非從取位後公升計算 |
| AC(7)，起點計畫加油站 | PASS。start 本身不比較，但 `after_seg_count=0` 的 fuel_station 要比較；1.2 L < 2.4 L 時即使 OPEN 仍 FAIL，站的抵達時間是 departure，補油之後終點可為 10.8 L。`:766` 與 `fuel.py:484` 對應 |
| AC(8)，invalid refuel IDs | PASS。start / end / waypoint / turnaround、其他 route 的站、不存在或重複 ID、非字串 ID / 非序列容器皆明確拒絕（`:784`～`:808`；`fuel.py:299` 的 `_planned`）。不默默丟棄或改用其他站 |
| AC(9)，E-8 | PASS（已宣告的合法結果）。`fuel()` / `e8()` helpers 把各成功產生的 FuelPlan 嵌入合成 PlanResult，`r2()` 對每個 RuleResult 呼叫 `validate_rule_result`；`:1059`、`:1076` 的完整 plan / infeasible 整合結果亦通過。每個正常 return 都呼叫 `make_rule_result`，沿用 DD-VAL-4。反向提醒：E-8 不代表所有語義均由 Schema 捕捉，R1-31-01 的 null-end 反例亦通過 Schema |
| AC(9)，E-9 / DD-VAL-2 / AB-7 | PASS。新測試 `:1190`～`:1214` 以 AST 檢查來源與 validator imports，包含測試 checker 自身能抓到不允許 import 的負例。`fuel.py` 直接 imports 只有 stdlib、plan 子模組、恰好 contracts.validate.checkpoint_arrival；沒有 sources → validator 或 validator → sources。Reviewer 另以獨立 AST inventory 核對相同結論，並跑四種 `python -I -c` 子行程，詳見下一節 |

E-1～E-7：full tests 兩次通過；worklog §7 有 AC / test mapping、full pytest 與範圍證據及 H-4 self-verification；合成目錄明載來源為虛構資料，沒有真實騎乘資料需求；新增碼純計算、無 file / network / log / LLM；diff 與 AST 沒有擴大 import 或 protected scope；用語測試通過，沒有把合成驗證稱為 E1 Lite / E2 或產品表現。Executor 的「48 mutations 全部 KILLED」僅是其 self-verification 主張，本 Reviewer 沒有重做 mutation，也沒有把它當作本次獨立測試結果。

## 5. 實際執行的命令與結果

所有命令的 cwd 均為本 dedicated worktree；執行器一律是 PATH 的 `python`。未以 `.venv` 路徑啟動 Python，未覆寫 `PYTEST_DEBUG_TEMPROOT`。PowerShell 讀取文件使用 UTF-8；stdin Python 設定 `PYTHONIOENCODING=utf-8` 只為讓輸出正確呈現繁體中文。

| 命令 / 檢查 | 實際結果 |
| --- | --- |
| `git rev-parse HEAD`、`git rev-parse d33a97b`、`git log -8 --oneline`、`git show --format=fuller --stat 7eaa55c` / `5783d22` | 符合檔首 subject；implementation 與 record-only commit 分離 |
| `git diff --stat d33a97b..5783d22`、`git diff --name-status d33a97b..5783d22`；完整 `git diff d33a97b..5783d22` 另以 Python subprocess 讀入；逐檔閱讀新檔；直接查看既有 `validator/__init__.py` 的 diff | 六檔、2387 additions / 5 deletions。完整 diff 159994 bytes，SHA-256 `1cde3efe73a4607e795ce8d0da5d638eb32b9bc9c90f7f6f7dd24afc8b491aa3`（本次 git 輸出的原始 bytes） |
| `git diff --name-only d33a97b..5783d22 -- src/moto_copilot/plan src/moto_copilot/contracts src/moto_copilot/ingest src/moto_copilot/pace src/moto_copilot/routing src/moto_copilot/routes src/moto_copilot/validator/rule3.py src/moto_copilot/validator/results.py src/moto_copilot/validator/rules.py src/moto_copilot/validator/status.py experiments` | 空。FM-6、分析計畫、plan 與禁止修改的 validator 模組都未改 |
| `git ls-tree -r --name-only d33a97b -- tests` 與 changed paths 在記憶體內取交集 | 0 個既有測試被改；包含 `tests/test_rule3.py` 與 `tests/conftest.py` |
| 以 `python -` 讀 freeze preparation §1.2 的 16 個路徑 / 雜湊，逐一對本 worktree 檔案執行規則 T SHA-256；另核對分析計畫 | **16/16 + 分析計畫全部吻合**。計畫 hash `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`；只讀 bytes，沒有執行任何 experiments script |
| `python -m pytest -q` | exit 0；**6411 passed in 127.71s (0:02:07)** |
| `python -m pytest -q -rxX` | exit 0；**6411 passed in 122.18s (0:02:02)**；沒有 skip / xfail / xpass 摘要 |
| `rg -n 'skip\|xfail\|importorskip' tests/`；另以 `python -` AST 掃描 tests 下 35 個 Python 檔的 Name / Attribute：skip、skipif、xfail、importorskip、SkipTest | rg 命中只有自然語言或測試名稱中的 skipped，沒有標記；**AST markers `[]`** |
| `python -m pytest -q tests/test_rule3.py tests/test_sources_fuel_val2.py` | exit 0；**320 passed in 1.54s**；既有 rule3 regression / import constraints 通過 |
| `python -`：自訂 FU-3 / FU-4 手算 oracle、Fraction 時間 oracle、producer sentinel matrix | 手算油量與距離 / 油耗差 < 1e-9；36 組時間比較 PASS；38 組壞輸入都以 TypeError / ValueError 拒絕，自己的 sentinel `AUDIT31_VALUE_9e57` 沒有進 `str(exc)` / `repr(exc.args)`；`__cause__` 與 `__context__` 皆 None |
| `python -`：consumer / lazy lookup sentinel probes | 另 5 組 detail、evidence、below ID、missing ID、無效 lazy attribute 錯誤，自己的 sentinel `REVIEW31_SECRET_F9A6` 沒有進訊息或 args；cause / context 皆 None |
| `python -`：畸形 computation matrix，另對完整 PlanResult 自檢 | 缺漏 / NaN / inf / bool / 非數值終點油量六例皆意外 PASS；empty checkpoints / invalid status / non-string kind 亦 PASS。null-end 完整結果的 validation 為 `[]`。記為 R1-31-01，沒有把此輸出視為正確 |
| `python -`：直接 AST import inventory，及以 `subprocess([sys.executable, '-I', '-c', code])` 分別執行 bare validator、取用 judge_rule2 + import *、sources、rule3 | 四個 isolated 子行程都沒有 anthropic / openai / planner / HTTP client / socket / ssl；本 Reviewer 檢查**全部 `sys.modules`**。lazy 案已載入 rule2；bare 與 rule3 案只載入 validator 內的 moto_copilot 模組；validator 不載入 sources |
| `git diff --check d33a97b..5783d22`、`git diff --quiet HEAD -- src tests docs experiments` | 建立 record 前均 exit 0；建立 record 前 `git status --short` 為空、目標 record 不存在。建立後只允許本檔為新增，未 stage / commit |

補充 evidence 界限：第一次 stdin probe 只放入 tests 路徑，因 pytest 以外沒有 `src` import 設定而出現 `ModuleNotFoundError: moto_copilot`，未執行該 probe；隨即在同一 worktree 的記憶體內加入 src 與 tests 路徑後成功重跑。初次 PowerShell 讀檔的中文顯示有編碼問題，後續用明確 UTF-8 讀取；不把失敗的首次 probe 算入上述成功數量。

E-9 的證據強度：新測試 `_fresh()` 先載入 json / sys 才記錄 `before`，只查看新增模組；其中 bare-import 案只證明 delayed loading，而不是 rule2 的實際依賴。但 `:1229` 先取用 `v.judge_rule2`、核對其 `__module__`，再 `import *`，並斷言 rule2 確實新增，足以避免「只測到未載入規則」的空證明。sources 子行程同樣確認 fuel 與 contracts.validate 真正載入。本 Reviewer 另外檢查全部 sys.modules，補上 baseline 差集的盲點。這是目前環境與被執行 import 路徑的 runtime 證據，與 AST / 原始碼合用；不宣稱能證明任意未來環境或任意動態程式。

## 6. H-4 最低核對

| H-4 §5 要點 | 本 Ticket 的核對與界限 |
| --- | --- |
| 缺漏、失敗、逾時、超出涵蓋範圍不變成 PASS / 預設值 | producer 的缺 Profile、缺時段、空時段、ETA unknown、非法 refuel ID、型別錯誤、非有限值、壞時間、缺少 / 重複的已使用 ETA row 均有明確結果與測試。沒有滿油預設。consumer 的缺漏／畸形油量仍 PASS，**不符合**，見 R1-31-01。純計算介面沒有網路逾時作業；上游 unavailable 由 None / unknown 注入，本 Ticket 不實作 G-SRC |
| 規則結果 / 計畫狀態不能由 Planner 改寫 | 正常路徑的結果由工具清單與 R2-1 決定，labels / eta detail 只進文字，status 沿用 VAL-1；未新增 Planner 或 LLM 依賴。這不等於 Python dict 防竄改保證；consumer 邊界仍須 fail closed，finding 沒有要求增加不可變架構 |
| 規則 5 未通過不顯示狀態 | rule5 / 輸出組裝不在 VAL-2；本 Ticket 沒有 UI / 狀態顯示入口。相關守門仍分配 VAL-3 / SPEC-PLN；本次不宣稱已完成或已驗收 |
| 路線訊號矛盾 / 無法驗證時不採用 | route adoption 屬已閉合 RTE 與後續 PLN；本次沒有改採用程式或規則，也沒有把 FuelPlan 當 route adoption 證據。完整契約 2 / 4 validation 保留在上游；本工具只驗證自己使用的欄位，不擴大成另一套 catalog validator |

## 7. Executor concerns C-1～C-11

| Concern | Independent disposition / owner |
| --- | --- |
| C-1 | **契約內。** DD-VAL-1 要增加 validator 匯出、DD-VAL-2 明確禁止其 import sources；`judge_rule2` 進 delayed list、fuel 的兩個公開名稱由 sources 匯出正確。Spec 優先於派工中的不精確措辭。Orchestrator 後續派工應引用此分工；沒有待裁決問題。若有意改 DD-VAL-2，才是新的 DA 問題，不在本次推定該意圖 |
| C-2 | **契約內。** `checkpoint_labels` 解讀成 ID → `plan.checkpoint_label(name, kind, id)` 的 mapping，符合 TX-CPLABEL 與 FuelPlan 不含 name 的資料形狀。PLN caller 負責建立，Orchestrator 傳遞；本次不要求另一種未規定的公開型別 |
| C-3 | **契約內。** FU-7 的「公升 ÷ tank ×100」採未取位值，再以 DF-4 一次取位；沒有契約要求先取位公升。已驗證百分比與公升分別取位。worklog 的兩種算法差值敘述不作本次證據或一般誤差上界 |
| C-4 | **契約內。** FU-3 / FU-4 沒有 clamp；負值如實表示已在到站前耗盡，判定 FAIL。3.96 顯示 4.0 而與 reserve 4.0 比較仍 FAIL，是既定顯示精度與未取位比較的共同結果。G-APP / G-DOC 知悉；若想改模板才由 DA 另行決定，本次不新增文字需求 |
| C-5 | **契約內 HOW。** FU-7 規定必須提供的內容，未宣告 FuelComputation 必須是恰六元素的序列。三個 check-only 欄位不進 FuelPlan / Schema，rule2 不讀它們，使手算可核對未取位值。沒有發現現有 caller 依賴恰六元素解包；本次不據此新增禁止額外欄位的 requirement。之後 caller 不應把 check-only 欄位當 Plan Schema |
| C-6 | **契約內，且必須維持。** FU-4 與 V-8 明寫 UNKNOWN 站「之後每個檢查點」為 null，沒有後續 OPEN 可恢復的例外。`:405` 實際測到 UNKNOWN 之後另一站 OPEN 仍 null；不因物理上加滿而自行放寬契約。DA 無待決問題 |
| C-7 | **契約內。** ETA unknown 不抹去已取得時段的 evidence；FU-7 的條件是 planned station 且時段非 None，而不是 station 必須 OPEN。站狀態仍 UNKNOWN，結果不是 PASS |
| C-8 | **契約內。** 正常 producer 無法同時產生 CLOSED 與 ETA unknown，手組 computation 測 consumer 的明定優先序合理。修正 R1-31-01 不得以過度嚴格的檢查刪掉這個 AC |
| C-9 | **契約內。** AC(1) 的主要合成資料確由 compute_eta 產生並完整驗證；額外高精度 ETA 是 shape fixture，未宣稱其佔位數字滿足全部算術 invariants。用於直接驗證 SC-1 比較的補充測試合理；Reviewer 的長小數探測亦限定相同用途 |
| C-10 | **契約內。** 不 import 完整 route / ETA validators 符合 DD-VAL-2，兩個輸入契約的完整 validation 留給上游。Reviewer 亦確認未列入 checkpoint 的 ETA 時間不會被本工具驗證；這不等於此函式提供完整契約 4 驗證。Orchestrator 於 PLN 派工傳遞該前提。R1-31-01 是 consumer 已使用之 row 油量的缺漏 / 型別檢查，不能以本 concern 的上游 catalog 分工消解 |
| C-11 | **契約內與已知邊界。** G-SRC / PLN 準備 hours、planned IDs、labels、detail、evidence 是已定分工。真實資料效果尚無證據，不列 PASS；私有資料或正式 API 的執行需既定 authority，見 NV-31-02 |

這十一項目前均無需補充設計語義，因此沒有為它們另造 DA routing signal。若提出不同的介面或放寬 UNKNOWN 傳播，那是後續具體 DA 問題，不是本次 finding 的修正範圍。

## 8. NOT VERIFIED / NOT RUN 與後續 authority

| ID | 項目、原因與 required authority |
| --- | --- |
| NV-31-01 | **NOT VERIFIED：本次 Primary 與 #31 Executor 的全程 binding 核對、此 R1 dispatch event。** 此 snapshot 的 run record 最新仍為事件 23，沒有本次 R1 的 thread / model / effort / sandbox 核對，也沒有 #31 Executor 完成後的 dispatcher 全程核對。required authority = **Orchestrator / dispatcher**，依 Bindings §3.3、§3.6 把實際證據與本 record hash 記入 run record後才能採用；本 Reviewer 不讀取 worktree 外 transcript，也不以自述補成符合 |
| NV-31-02 | **NOT VERIFIED：真實站資料的欄位、營業時間解析、私有騎乘資料上的油量 / ETA、實際產品效果。** 不是本票的合成計算 AC，也沒有本次資料授權。required authority = **acceptor**（私有資料 / 付費與實際執行授權），資料介面另屬 DA 的 G-SRC。未試圖取得資料或憑證 |
| NV-31-03 | **NOT RUN：Executor 宣稱的 48 個 mutation 的獨立重跑。** 本次禁止修改實作 / 測試，未作 mutation；不採其 self-verification 作本次獨立 evidence。不影響已實際執行的兩次 full suite 與反例。沒有為這項額外要求新授權或新 gate |
| NV-31-04 | **NOT RUN：真實 API、Planner 實際 LLM、E1 Lite / E2 正式執行、端到端產品、Spec Integration Audit。** 不在本 R1 範圍；本次沒有網路或 API request，沒有執行 experiments，沒有把測試結果提升為上述狀態。前述實際執行依既有 acceptor / DA boundary；SIA 待 SPEC-VAL 全部 Tickets 結案後另派 |

後續：Executor targeted correction R1-31-01，提供 consumer fail-closed regression evidence；Orchestrator 補齊 binding evidence，再依同一 cycle 派 R2 scoped closure review。本 record 不決定 Ticket closure、phase acceptance、merge 或發布。

本次沒有讀取、列出或搜尋 `data/`，沒有讀 `.env`、憑證、保留行程或 worktree 外路徑；沒有網路、GitHub、API 或 experiments script 執行。唯一新增產物是本 audit record。

Verdict: BLOCKING
