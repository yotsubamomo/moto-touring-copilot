# Issue #31 — cycle 1 R2 closure review

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1（`docs/governance/records/outcome-contract.md`，acceptor 接受 `873e37a`）→ SPEC-VAL v1（`derivation-spec-val.md` §3、§4、§6.0、§6.2、§7、§8、§13 CL-VAL-1），連同 SPEC-CON §6.0 與 SPEC-PLN 共用 Run 4 boundary（§3、§4.10、§5、§9.2、§12）→ Issue #31（VAL-2） |
| Subject | 本 dedicated worktree 的 detached HEAD `f7c46e004e0efde59525213e6d7a2eb6d7fdc2ab` |
| BASE | `f41b0b47c786290f2f912b6c4f4fd460c3c501c9` |
| Correction | `2eafb02ce835dda3b3998c6fc4911c189ca28571`；HEAD `f7c46e0` 只追加 worklog §11 |
| Audit kind / role | **R2 closure review，cycle 1；`primary_reviewer`（Codex）**；不是第二次全面 R1，也不是 Spec Integration Audit |
| R1 | `docs/governance/records/audit/issue-31-c1-r1.md`；subject `5783d22`，implementation `7eaa55c`；R1-31-01：Medium / blocking |
| 日期 / 高風險 | 2026-11-21（Asia/Taipei）；H-4 |
| 結果 | **R1-31-01 RESOLVED；沒有新的 blocking finding。** 新發現 R2-31-01：Low / non-blocking 的 subnormal reserve 回歸，詳見 §3。不能把本次結論轉述為「所有合法 producer 輸出均無回歸」 |

## 1. Assurance 與 binding evidence

| Independence property | 本次滿足方式與證據界限 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，沒有繼承 Executor 或先前 Reviewer 的對話／推理。第一個讀檔動作是讀 R1 record；初次 PowerShell 中文顯示有編碼問題，立即以 UTF-8 重讀，之後又重讀 finding 與 concerns。worklog 的完成／mutation 主張均視為待驗證輸入 |
| Verifiable binding | 依 Bindings m3 §3.3 O-6，由 dispatcher 核對本次 rollout 全部 model / effort / sandbox、存取紀錄及 self-written record hash，再記入 `run-20261120-oc1-run4.md` §6 的**本次 #31 R2 dispatch event**。**此 subject 尚無該 event**：最後是事件 25（targeted correction「進行中」，`:110`）；事件 24（`:109`）是 R1，不能冒充本次 R2 evidence。本次 designation 來自 dispatch pack；本次全程 binding 核對／event 編號仍須 dispatcher 補證，列 NV-R2-31-01。本 Reviewer 沒有讀取 worktree 外 rollout，也沒有捏造 dispatch event |
| Autonomous access | 自主讀取本 worktree 的契約、原始碼、git 歷史及完整 correction diff，自行執行兩輪 full pytest、定向測試、R1 reproduction、額外 malformed probes、producer differential matrix、AST 與 FM-6 核對；沒有只採信 Executor 選出的摘要 |
| Self-written record | 本 Reviewer 自行建立本檔並撰寫 findings / verdict。未修改實作、測試、worklog、契約或其他 records；沒有 stage、commit、派 subagent。dispatcher 依 O-6 核對唯一新增檔案與原樣複製後的 hash，不改寫本 record |

| Model evidence（與 independence 分開） | 證據 |
| --- | --- |
| Executor | run record §6 事件 23、24（`:108`～`:109`）記載 `gov-executor`，agentId `a14bc7ccee1ed25bd`，`claude-opus-5-5` / `high`，dispatcher 核對 122 則、集合單一且符合。事件 25 沿用同一 Executor；correction 的全程核對尚未記入此 snapshot。worklog §11.7 的 153 則是 Executor 自我觀測，不能取代 dispatcher evidence |
| Primary | 本次為 Codex。Bindings 的 qualification 已通過（§8.2 #7；`binding-verification.md` 第 17～18 列）；其中 `gpt-6.1-sol` / `high` 是既有 qualification／mapping 證據，不能直接當成本次實際 model ID / effort 的全程觀測。須引用 dispatcher 後續補入的本次 R2 event；**no model diversity claim** |

本 record 的獨立判斷與技術證據在下文；正式採用前的 binding 補證由 Orchestrator / dispatcher 負責，不以舊 event 或自我觀測補作已驗證。

## 2. R1-31-01 closure 與回歸核對

**R1-31-01：RESOLVED。** Required fix 的消費邊界已補齊：`rule2.py:107`～`:158` 檢查必要欄位、kind / station_status、抵達時間、finite non-bool fuel / percent、null 配對、非空且有序的 start / end 結構；`:194`～`:215` 檢查清單順序與 FU-4 / FU-5 的 null 傳播。原本會得到 PASS 的 R1 反例現在均明確拒絕。

| Required fix / regression item | 本次直接證據與結果 |
| --- | --- |
| R1 最小程式 | 相同 `t.fuel(t.single_leg(), [], tank=20, consumption=5, reserve=20, start=100)`；將終點兩個 fuel 欄位改為 None。Schema 仍回傳 `[]`，但 `t.r2` 現在拋出固定 `ValueError: computation plan fuel values must be null exactly where a missing profile value or an earlier UNKNOWN station makes them unknown`，不回傳 RuleResult |
| 六個 end 值 | None、NaN、inf、True、合成字串、dict：全部固定 ValueError。只有公升為 None 時是 `computation plan fuel litres and percent must be null together`；非有限值／bool／非數值是 `computation plan fuel values must be null or finite numbers` |
| R1 補充三例 | checkpoints 清空、未定義 station_status、list kind 均固定 ValueError；另對真正的 fuel_station 重做未定義 status 與 list kind，也拒絕 |
| 自訂 malformed probes | 總計 **56 個拒絕案例**（含上述 reproduction）：兩個 fuel 欄位各自的 bool、NaN、±inf、字串、list、dict；兩個方向的 null mismatch；缺鍵、非法 ID / arrival / refuel flag；反序、唯一 ID 的重複 start / end、端點位置錯誤；無法解釋的 null、UNKNOWN 本站過早 null、UNKNOWN 後仍有數值；reserve 0 / 0.0 / 負數 / bool / NaN / inf / 字串；below / closed / hours_unknown 三種 ID 清單反序。全部 TypeError / ValueError，沒有 PASS |
| 合法 float | 另將兩個 fuel 欄位分別設為 0.0、-0.0、3.25、-0.25，8 例皆接受且依原清單判定；finite float 並非應被拒絕的型別，負油量亦非 malformed |
| DD-CON-2 | 56 例均檢查 `__cause__ is None`、`__context__ is None`，並檢查自己的 synthetic sentinel 不出現在 `str(exc)` / `repr(exc.args)`。補充 sentinel 覆蓋站狀態、kind、percent、arrival、ID、refuel flag 等新路徑，全部無 echo／無 exception chain |
| FU-7 未取位判定 | `judge_rule2` 的 decision body AST 與 BASE 完全相同；仍讀 below / closed 等清單，沒有用顯示值重算 below-reserve。3.96 L 對 4.0 L 的 producer 測試與手組「顯示同為 4.0，清單決定 FAIL／PASS」測試均通過 |
| AC(5) CLOSED + ETA unknown | 原手組 `test_r2_closed_and_eta_unknown_together_is_fail` 的 AST 未改，實際單獨呼叫及 pytest 均通過，仍是 **FAIL / R2_STATION_CLOSED** |
| Consumer regression tests | correction 新增 R1 六值／結構／null 傳播／順序／fixed-error regression cases。既有 top-level functions 只有 `_error_cases` 增補案例；既有測試函式 AST 全部保留，沒有改期待值以配合檢查 |

**Producer differential matrix：1,584 例完整 RuleResult 與 `7eaa55c` 完全相同。** 用 `git show 7eaa55c:src/moto_copilot/validator/rule2.py` 將舊 consumer 載入記憶體內獨立 module；沒有 checkout 或覆寫檔案。使用現有合成 fixture 與 `pace.compute_eta`，交叉組合四種 catalog（single leg、one way、round trip、起點加油站）、11 種加油安排、六組時段資料（OPEN、CLOSED、缺鍵、None、前站已知／後站未知、前站未知／後站已知）、四種 Profile 完整性、兩種 C3 配速可用性及 0 / 50 / 100% 出發油量。

每份 FuelPlan 經 `validate_plan_response`、每份新 RuleResult 經 `validate_rule_result`；比較的是整個 dict（包括 reason、reason_class、guidance、evidence），並確認 computation 沒被修改。包含 S21 同站去回程 CP02 / CP05、UNKNOWN 後 OPEN 仍保持 null、ETA unknown 無計畫站時油量仍已知、缺一項／兩項 Profile，以及負油量。計數如下：

| Reason code | 例數 |
| --- | ---: |
| R2_BELOW_RESERVE | 173 |
| R2_FUEL_OK | 88 |
| R2_PROFILE_INCOMPLETE | 684 |
| R2_ETA_UNKNOWN | 510 |
| R2_STATION_CLOSED | 82 |
| R2_STATION_HOURS_UNKNOWN | 47 |

這是已執行的有限測試矩陣；數值極端邊界另發現下列回歸，故不作「每一合法輸出都接受」的全面宣稱。

## 3. 新 finding：R2-31-01 — 正的 subnormal reserve 在 float 匯出後為零，被新檢查拒絕

- **Severity：Low；non-blocking。** 這是 correction 直接引入的 producer / consumer 相容性回歸，並非另一輪全面審查。
- **契約依據：** SPEC-VAL FU-8（`derivation-spec-val.md:115`）只要求 `0 < reserve_pct < 100`、tank / consumption > 0，沒有較高的數值下限；FU-7（`:114`）與 R2-1 要求依 producer 結果及未取位清單判定。SPEC-PLN PD-PRO（`derivation-spec-pln.md:96`）同樣沒有較高下限。
- **位置／原因：** 新增的 `src/moto_copilot/validator/rule2.py:206`～`:207` 要求匯出後的 `reserve_l > 0`。producer 在 `sources/fuel.py:451` 以 Fraction 算正的 reserve，再在 `:510` 經 `_float`（`:388`～`:395`）匯出為 float；正的 exact reserve 可以 underflow 成 0.0。此時 computation 未經手改，且仍通過 PlanResult validation。
- **實際 evidence：** `tank=20`、`consumption=5`、`reserve=5e-324`、`start=100`；`0 < Fraction(reserve) < 100`、exact reserve > 0，但 `float(exact_reserve) == reserve_l == 0.0`。四個 producer 案例（無站、ETA unknown 無站、缺營業時間、有 CLOSED 站）在舊版分別為 R2_FUEL_OK、R2_ETA_UNKNOWN、R2_STATION_HOURS_UNKNOWN、R2_STATION_CLOSED；修正版四例都拋出 `ValueError: computation plan reserve_l must be a finite number greater than 0`。另以 `reserve_pct=1e-323` 重現；20.0 與 1e-320 的對照例接受且與舊版相同。
- **影響與分類理由：** 已證明的回歸只在這個極小 subnormal 數值邊界；1,584 個上述一般案例未受影響。它明確拒絕而不造成 UNKNOWN／缺漏被判為 PASS，也沒有恢復預設滿油，故按實際風險列 Low / non-blocking。不把它說成零回歸，也不藉此自行增訂輸入下限。
- **Required fix（follow-up）：** consumer 的 reserve 一致性檢查須能區別「原始合法正數相乘後的 float underflow」與手改的不合格 zero / negative reserve，保留固定訊息拒絕 malformed computation；新增未修改 producer 輸出的 regression case。不得藉修正從取位後油量重算 below_reserve，亦不得未經授權修改 `sources/fuel.py`、`plan/` 或契約。如果選擇收窄數值 operating domain，須先交 DA 明定，不能由 Executor 自行新增限制。
- **Disposition / owner：** **記為 tracked follow-up，不阻擋本 cycle closure，不延長 cycle。Owner = Orchestrator（保存並路由本項）；後續獲授權修正時由 Executor 處理。** 本 record 不新建 Ticket、不授權額外 scope。這不是 blocking deferral，也不把此一 regression check 標 PASS。

可重現的最小片段（本次實際使用相同 helper；只在記憶體內執行）：

```python
import sys
from pathlib import Path
sys.path[:0] = [str(Path("src").resolve()), str(Path("tests").resolve())]
import test_sources_fuel_val2 as t

c = t.fuel(t.single_leg(), [], tank=20, consumption=5,
           reserve=5e-324, start=100)  # helper 已驗證完整 PlanResult
assert 0 < c.plan["reserve_pct"] < 100
assert c.plan["reserve_l"] == 0.0
t.r2(c, t.single_leg())
# ValueError: computation plan reserve_l must be a finite number greater than 0
```

## 4. C-12～C-14 與 H-4 disposition

| Concern / 類別 | 獨立判斷 |
| --- | --- |
| C-12 | **介面分工在契約內。** `judge_rule2` 的輸入本就是該 candidate 的 FuelComputation；重新規劃應呼叫 producer 重算，而非手改 FuelPlan 與 check-only lists。結構檢查屬 R1 required fix，沒有引入新的 domain design。Orchestrator 在 PLN 派工傳遞；但 worklog「每個合法輸出都通過 K-1～K-9」有 §3 的反例，不能照抄成已證明的事實 |
| C-13 | **在契約內，沒有 DA routing signal。** FU-2 使 ETA unknown 的 arrivals 為 null；FU-4 透過 UNKNOWN station 使後續 fuel 為 null；沒有 station 時不會因此失去距離／油耗計算。合法 ETA unknown 無站 computation 已接受並保持舊判定；僅把其 fuel 改成 null 的自訂 probe 被固定拒絕。若將來要求 ETA 本身直接使 fuel null，才是需 DA 的具體新語義 |
| C-14 | **在契約內，沒有 DA routing signal。** FU-7 明定信任未取位清單；本次 R1 也明確禁止從 rounded numbers 重算 below-reserve。檢查型別／null／結構不等於另實作一次油量判定；caller 應保持 producer 結果一致。現有「只看清單」測試未改且通過 |
| H-4 缺漏路徑 | R1 fail-open 已消除；56 個 malformed probes 是明確錯誤。正常缺 Profile、缺時段、ETA unknown 仍按既定優先序 UNKNOWN／FAIL；不預設滿油。新增的 Low regression 為拒絕，沒有錯誤 PASS |
| H-4 決策 authority | 判定主體未改；無 Planner / LLM import，沒有讓 caller 改寫判定的新機制。規則 5 顯示 gate、路線採用與重規劃仍屬後續 Tickets，本次不冒稱已驗收那些範圍 |

## 5. 實際執行的命令、範圍與結果

全部命令 cwd 均是本 dedicated worktree；測試以 PATH 的 `python` 執行，沒有選用其他 checkout 的環境，未覆寫 `PYTEST_DEBUG_TEMPROOT`。stdin probes 只把本 worktree 的 `src`、`tests` 加入 sys.path；isolated imports 使用同一 Python 的 `sys.executable -I -c`。沒有網路／GitHub／API 呼叫，沒有執行任何 experiments script。

| 命令 / 檢查 | 實際結果 |
| --- | --- |
| `Get-Content -Encoding UTF8 -LiteralPath ...`；以 `python -` 在明確路徑讀行號／段落 | 先讀並重讀 R1；核對 `CLAUDE.md`、reviewer definition、Bindings m3 / qualification、治理 §2.3、§3.8、§4.1～§4.7、impl-default §6～§7、orch-default §6～§7。契約讀取涵蓋 OC-1、SPEC-VAL、SPEC-CON §6.0 / DD-CON-2、SPEC-PLN 指定共用 boundary、H-4 §5、freeze §1.2、PD-5、#29 / #30 QDA records；產品文字核對 DESIGN §4.2、SPEC-001 §4.7 及 resolution 的相關背景。逐檔讀 correction 與新增 tests，不把 worklog 當作測試結果 |
| `git rev-parse HEAD`、`git rev-parse f41b0b4`、`git log -9 --oneline`；`git show --format=fuller --stat 2eafb02` / `f7c46e0` | 身分符合檔首；code correction 與 record-only commit 分開。`dcd64a4`、`f41b0b4` 是本次 BASE 前的 Orchestrator records |
| `git diff --stat f41b0b4..HEAD`、`git diff --name-status f41b0b4..HEAD`、`git diff --numstat f41b0b4..HEAD`；完整 code / test diff 及 worklog §11 讀取 | 僅三檔：worklog +225/-0；rule2 +101/-28；VAL-2 test +181/-0；總計 **507 insertions、28 deletions** |
| `git diff --name-only f41b0b4..HEAD -- ...`（明列 plan、contracts、ingest、pace、sources、VAL-1 modules、rule3、validator init、experiments、rule3 test、conftest）；另以 `git ls-tree -r --name-only f41b0b4 -- tests` 與完整 changed paths 取交集 | protected paths 為空；其他既有測試變更 `[]`。`sources/fuel.py`、`plan/`、`rule3.py` 自 `7eaa55c` 以來亦無 delta；沒有 FM-6／分析計畫或授權外檔案變更 |
| `python -`：讀 freeze preparation §1.2 的路徑／hash，逐檔規則 T SHA-256 | **16/16 + 分析計畫吻合**；analysis plan hash `1465dbee84befbe847c450633f7c3239810ac0e7cd516541a9c63b2db71a79cf`。只讀檔案 bytes，未 import／執行 experiments |
| `python -m pytest -q` | exit 0；**6466 passed in 268.04s (0:04:28)** |
| `python -m pytest -q -rxX` | exit 0；**6466 passed in 253.04s (0:04:13)**；沒有 skip / xfail / xpass 摘要 |
| `python -m pytest -q tests/test_rule3.py tests/test_sources_fuel_val2.py tests/test_validator_val1.py` | exit 0；**872 passed in 3.32s**；`tests/test_rule3.py` 未改且通過 |
| `rg -n 'skip\|xfail\|importorskip' tests/`；`python -` AST 檢查 tests 下 35 個 Python 檔的 skip / skipif / xfail / importorskip / SkipTest 名稱 | rg 只有四處說明或測試名稱的 skipped / skip 用語；AST markers **`[]`** |
| `python -`：R1 reproduction、自訂 consumer matrix、supplemental probes | §2 的 **56 個拒絕案例**、8 個合法 finite-float 案例；全部符合記載；無 echo／無鏈 |
| `python -`：記憶體載入 `git show 7eaa55c:.../rule2.py`；1,584 組 producer matrix | 新舊完整 RuleResult 完全相同；FuelPlan / RuleResult validation 通過；輸入未改。另四種 subnormal reserve producer 路徑重現 §3 的回歸；不把該四例算成 matrix PASS |
| `python -`：AST 比較 BASE 與 HEAD 的既有 test functions / judge_rule2 | 既有 test functions 全部相同，只有 `_error_cases` 增補。AC(5)、3.96 與 lists-not-rounded 三個指定測試未改；judge_rule2 判定主體未改；並直接呼叫 AC(5) 與 lists-not-rounded tests 通過 |
| `python -`：rule2 / fuel AST import inventory；四個 `python -I -c` 子行程（bare validator、取用 judge_rule2 + import *、sources、rule3） | 直接 imports 均在 DD-VAL-2 允許範圍，新增的是 plan.schema.CHECKPOINT_ID。四種 isolated imports 全部無 anthropic / openai / planner / HTTP client / socket / ssl；bare validator / rule3 不載入 sources |
| `git diff --check f41b0b4..HEAD`、`git diff --quiet HEAD -- src tests docs experiments`、`git status --short`、目標 record `Test-Path` | 建立本檔前 diff checks exit 0、status 為空、record 不存在。建立後僅允許本 audit record 為新增，未 stage / commit |

補充執行界限：第一次 isolated-import probe 把所有 `urllib` 名稱也列入禁止集合，因此在 lazy import case 因 `urllib` / `urllib.parse` 失敗。另行檢視確認是 URL parsing 模組，沒有 `urllib.request` 或 HTTP client；按 DD-VAL-2 的實際限制重跑四種 imports 全部通過。沒有把第一次失敗當作成功 evidence，也沒有因此發出網路請求。Executor 的 64 mutation checks 未由本 Reviewer 重做。

## 6. NOT VERIFIED / NOT RUN 與後續 authority

| ID | 項目、原因與 required authority |
| --- | --- |
| NV-R2-31-01 | **NOT VERIFIED：本次 R2 的完整 binding 與 dispatch event，以及 correction 後 Executor 全程 binding。** 此 subject 的 run record 最後仍為事件 25；事件 24 只證明 R1。依 O-6，required authority = **Orchestrator / dispatcher**；採用本 record 前須核對本次 rollout、存取、唯一新增路徑、原樣複製 hash，補記本次 R2 event 與實際 model / effort。Reviewer 不讀 worktree 外 transcript，不以 qualification 或自述取代 |
| NV-R2-31-02 | **NOT VERIFIED：真實騎乘／加油站資料效果、實際 Profile 的分布與正式 API 整合。** 本次只有合成資料，沒有私有資料授權或真實服務的 evidence。required authority = **acceptor**（明確資料路徑／執行與支出授權）；後續規格歸 DA / G-SRC。沒有嘗試取得私有資料 |
| NV-R2-31-03 | **NOT RUN：Executor mutation 重做、真實 LLM、E1 Lite / E2 正式執行、Spec Integration Audit、phase acceptance。** 非本次 R2 closure scope；本次 pytest 不代表這些已完成。mutation 主張只作 Executor self-verification；真實執行依 acceptor boundary，SIA 與 phase acceptance 由後續既定派工處理 |

本次無未解 blocking finding，也沒有 C-12～C-14 的待裁決 design ambiguity。R2-31-01 由指定 owner 追蹤，不延長本 cycle；本 record 不宣告 Ticket completion、Spec acceptance 或 merge / release authorization。唯一新增產物是本 audit record。

Verdict: PASS
