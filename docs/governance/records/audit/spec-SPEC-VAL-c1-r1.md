# SPEC-VAL — cycle 1 R1 Spec Integration Audit

| 欄位 | 內容 |
| --- | --- |
| Work Contract | OC-1，`docs/governance/records/outcome-contract.md`（acceptor 接受 `873e37ae98d701c076b1bc533c7993ca62c2dd6c`）→ SPEC-VAL v1，`decisions/derivation-spec-val.md` §1～§9、§13，連同 SPEC-CON 的共用 `plan/` 契約、SPEC-PLN 的共用 boundary 與 CL-PLN-4，以及本檔 §2 所列 DA records → Issues #30～#32 |
| Subject | 本 dedicated worktree，detached HEAD **`44183a0bb8a1a9c1c9bf54c3bb6a604602457884`** |
| BASE | **`0728af4400e9d91855c2daaeae7076c3d6fdc28b`**，VAL-1 實作之前；SPEC-CON 的 CON-1／CON-2 已在 BASE 前結案 |
| Audit kind | **Spec Integration Audit of SPEC-VAL，R1（full independent audit），cycle 1；不是 Ticket audit** |
| Role | **`primary_reviewer`（Codex；Bindings m3 O-6）** |
| 日期 | 2026-11-21（Asia/Taipei） |
| 結論 | 沒有新的 blocking 或 non-blocking integration finding。既有 **R2-31-01（Low／non-blocking）仍成立**，依既有 disposition 交 Orchestrator 保留並在 DA phase acceptance 提出。SVAL-AC1～AC5 的判定見 §5；本次 dispatch binding 的正式採用條件見 NV-SVAL-01 |

本次是對整合 subject 的獨立判斷，不把三張 Ticket 的 PASS 相加當成整合證據，也沒有重開已 closure 的 Ticket findings。本結論不等於 SPEC-CON 的 SIA、SPEC-VAL 的 DA phase acceptance、OC-1 acceptance 或 release authorization。

## 1. Assurance、independence 與 models

| Property | 滿足方式與證據界線 |
| --- | --- |
| Independent context | 本次是 fresh Codex thread，沒有繼承 Executor、先前 Primary 或 Alternate 的對話／推理。dispatch pack 與正式 worklogs／audits 是可查證的輸入；先直接閱讀契約與實作，再形成自己的合成候選、期望狀態、反向測試及 malformed probes。沒有派 subagent |
| Verifiable binding | 採 Bindings §3.3 O-6 的機制，由 **dispatcher／Orchestrator** 核對本次全部 rollout `turn_context`、實際 model／effort／sandbox、存取路徑、thread ID 與 record hash，再記入 `run/run-20261120-oc1-run4.md` §6 的本次 **「SPEC-VAL SIA R1，cycle 1」dispatch event**。此受審 snapshot 的 §6 最後是 **事件 43（line 133：#32 completion，SIA READY）**；§5 第 13 列（line 79）列出 SIA → phase acceptance。**尚無本次 SIA event，不能捏造編號或聲稱本次 binding 已核對**。正式採用本 record 前須由 dispatcher 補齊 NV-SVAL-01；不得挪用事件 19、26、30、35 或 40 作為本次 binding |
| Autonomous access | 在本 worktree 自行取得原始檔案、git objects／history／diff 與測試；親自執行兩輪完整 pytest、contracts CLI、AST、isolated subprocess 及 §4 的跨模組探測。未存取其他 checkout、外部 rollout、私有資料或憑證，未連網、呼叫 API 或執行 `experiments/` 的檔案 |
| Self-written record | 本檔由本 reviewer 自行撰寫；唯一新增交付檔即本檔。實作、測試、契約、worklog、run record 皆唯讀，沒有 stage／commit。dispatcher 應依 O-6 原樣搬移並核對 SHA-256，不改寫 findings／verdict；本次寫檔事件與最終 status 是作者及範圍證據 |

| Assignment | 本 subject 中可核對的實際 model evidence |
| --- | --- |
| VAL-1 Executor | Run 4 §6 事件 19：`a042af25a5e995642`，`claude-opus-5-5`／`high`，125 則，dispatcher 記錄集合單一且符合 |
| VAL-2 Executor | 事件 24、26：`a14bc7ccee1ed25bd`，最終 `claude-opus-5-5`／`high`，159 則，符合 |
| VAL-3 Executor | 事件 30、35、39、42：`a7d080129d8e6cd46`，最終 `claude-opus-5-5`／`high`，343 則，符合 |
| 本次 Primary | **Codex**。qualification 已在 `binding-verification.md` 第 17～18 列通過；其中 `gpt-6.1-sol`／`high` 是有效 mapping／既有 probe evidence，不能代替本次實際 model ID、effort 與 sandbox 的全程觀測。精確 runtime binding 由 NV-SVAL-01 補證。**no model diversity claim** |

以上既有 Executor binding 是引用 dispatcher 的 repository record，沒有越界重讀 transcript。本次技術結論與尚待 dispatcher 完成的正式採用條件分開陳述。

## 2. 材料、版本與範圍

閱讀 `CLAUDE.md`、Bindings m3、`.claude/agents/gov-primary-reviewer.md` 的「紀錄」及 reviewer 權限；治理本文 §2.3、§3.8、§4.1～§4.7、impl-default v2 §6～§7、orch-default v2.2 §6～§7／P1～P10。沒有使用一般 code-review skill 的雙 agent 流程替代本次治理派工。

契約核對包括 OC-1 的 acceptance／authority；SPEC-VAL 的 DD-VAL、RR-1、R1-*、R4-1、ST-1～6、FU-1～8、R2-1／2、R5-1～6、§6.0 E-1～9、§7 allocation、§8.1／8.2、§9、§13；SPEC-CON 的 DD-CON-2、TB／TX／DF／SC／V、§6.0、§7、CL-CON-1／2；SPEC-PLN §3、§4.10、§5、§7、§9.2、§12、CL-PLN-1～4。原始產品判準核對 `DESIGN.md` 的規則、油量、狀態、排序、NFR 及匯入限制，`SPEC-001-plan-schema.md` 的 RuleResult／FuelPlan／Rule5Attempt、7.1／7.3／7.5／7.7 與 S／D cases。

另核對下列 records，並以較新的 clarification／明文取代關係解讀，沒有把舊的被撤銷敘述當作現行契約：

- `decision-20261117-oc1-first-run-derivation.md` 的 AB 分配及 gaps。
- `decision-20261117-high-risk-categories.md` §3～§5。
- `decision-20261120-e1-freeze-preparation.md` §1.2 的 FM-6 範圍與分析計畫。
- `decision-20261120-pd5-model.md`：產品 Planner 選定 Sonnet 5.5；本 run 仍無開發／Demo API 支出授權。
- `decision-20261120-issue29-qda.md`：共用 plan 的 stop_reason／privacy 與 producer 分工。
- `decision-20261121-issue30-qda.md` 全文：CL-VAL-1，rank_key comparison-only。
- `decision-20261121-issue32-qda.md` 全部裁決及後續要求，特別是 §10.3～§10.8、§11，CL-VAL-2～15、INV-V／R／D／J／T、L1～L9、TI-VAL-U4、R-32-SIA-1／2。
- 三張 Ticket 的全部 audit records、最終 worklog closure／tracked／NOT VERIFIED 表，以及 Run 4 §5、§6、§8.1。

親自以 `git log --oneline 0728af4..HEAD`、`git diff --stat`／`--name-status` 及 `git diff 0728af4..44183a0 -- src tests` 核對 history。完整 code／test diff 由 subprocess 讀入為 **6,406 行**；直接閱讀所有受審產品模組，並核對新測試的 cases、fixtures、AC／DA 對照、輸入拒絕、imports 與 wording checks。BASE..HEAD 共 **25 個 changed paths**；非 `src/`／`tests/` 的變更全在 `docs/governance/records/**`。

code／test delta 是下列 **11 檔，6,332 additions／5 deletions**：

```text
src/moto_copilot/sources/{__init__.py,fuel.py}
src/moto_copilot/validator/{__init__.py,results.py,rules.py,status.py,rule2.py,rule5.py}
tests/test_validator_val1.py
tests/test_sources_fuel_val2.py
tests/test_validator_rule5_val3.py
```

`git ls-tree -r --name-only 0728af4 -- tests/` 與 changed paths 的交集為空：沒有修改 BASE 已有測試。`plan/`、`contracts/`、`ingest/`、`pace/`、`validator/rule3.py`、`tests/test_rule3.py`、`experiments/e1_lite/`（含分析計畫）無變更，亦無新增會進 FM-6 的 `.py`。`git diff --check 0728af4..44183a0` exit 0。

## 3. 治理 §4.7 的五個範圍

| Scope | 本次結論與證據 |
| --- | --- |
| 1. 跨 Ticket invariants | **PASS。** 四條規則的所有 RuleResult return paths 均經 `results.make_rule_result`，由共用 TB-2／guidance 決定結果並經 CON-2 自檢；VAL-2 的未取位判定、VAL-1 的 ST 與 VAL-3 的值來源相容。63 個 malformed probes、48 個完整 responses、23 個延後匯出的 identity／cold import 核對及 CL-VAL-1 精度探測均符合。固定訊息、TypeError／ValueError family（含 RuleResultInvalid）、無 echo／無 chain 一致，並不要求所有參數錯誤都用完全相同 subclass |
| 2. Spec-level AC coverage | **SVAL-AC1～5 PASS，詳 §5。** AC 組合涵蓋 §7 分配的油量計算、規則判定／狀態／排序、可追溯檢查與缺漏處理，以及本 Spec 的測試／SIA 部分。AB-13 的 **DA phase acceptance 仍未完成**，本 SIA 是其前置 evidence，不能把該程序性後置條件先標 PASS |
| 3. 整合行為 | **PASS（本 Spec 邊界）。** 自建 round-trip catalog／ETA → fuel → rule 2，與 rule 1／4、注入 rule 3 → ST → TX-EXPL／DF → rule 5 → RuleResult／Attempt → CON-2。覆蓋三種候選狀態、全部六種 rule-2 code、缺來源／缺 Profile／缺 ETA、FAIL 優先與推薦順序。正式 Planner／UI 組裝不在本次覆蓋 |
| 4. 最終 subject coverage | **PASS。** 最終 HEAD 完整 suite 兩輪各 8,403 passed；既有 Ticket 最終 audit subjects `5633e86`／`f7c46e0`／`998bf9a` 的對應產品與測試未再變動。共同 `validator/__init__.py` 是後續兩票授權的累積匯出變更，本次重新核對整合後全檔。`998bf9a..HEAD` 全部 record-only；§4 檢查直接在 HEAD 執行 |
| 5. Traceability／boundary | **PASS（SPEC-VAL allocation）。** §7 allocation 對應 OC-1 AB-6／7／10／13，與 CON 的結構／固定表、PLN 的接線／組裝／顯示分工一致，沒有造成歧義的重疊；詳 §6。SPEC-VAL 不是最後未結 Spec，**本次不執行 whole-boundary closure check，也不宣稱 OC-1 全部 AB 已覆蓋** |

## 4. 親自執行的 commands 與獨立 evidence

所有 command 的 cwd 是本 worktree。Python 一律用 PATH 的 **`python`**；以 `Path(sys.executable).resolve().is_relative_to(Path.cwd().resolve())` 確認 interpreter 在 worktree 內，結果 true。沒有以 `.venv` executable 路徑啟動，沒有改動 `PYTEST_DEBUG_TEMPROOT`。獨立 probes 以 PowerShell UTF-8 here-string `@'…'@ | python -` 在記憶體執行，未建立 probe script。

| Command／check | 實際結果 |
| --- | --- |
| `git status --short`、`git rev-parse HEAD`、`git log --oneline 0728af4..HEAD` | 初始乾淨、HEAD 符合；實作歷史為 `0d8ea9e`、`7eaa55c`／`2eafb02`、`97250a8`／`c7a79ac`／`a5c89c2`／`aa42756`，其他 commits 是 records |
| `git diff --stat/--name-status 0728af4..44183a0 -- src tests`；subprocess 讀完整 diff；`git diff --check 0728af4..44183a0` | §2 的範圍；whitespace check exit 0 |
| `git diff --quiet 0728af4..44183a0 -- <§2 明列 protected paths>`；BASE 既有 tests 集合交集 | exit 0；交集空；FM-6 的四組路徑及分析計畫無 delta |
| `python -m pytest -q` | **exit 0；8403 passed in 140.79s (0:02:20)** |
| `python -m pytest -q -rxX` | **exit 0；8403 passed in 130.81s (0:02:10)**；沒有 skip／xfail／xpass 摘要 |
| `rg -n -i 'xfail\|skipif\|pytest\.skip\|pytestmark\|mark\.skip\|unittest\.skip' tests/`；另跑 `rg -n 'skip\|xfail\|importorskip' tests/` | 前者無命中；後者只有 5 處一般名稱／敘述（例如 `empty_names_are_skipped`），不是 marker。AST 對 tests 的 skip／skipif／xfail／importorskip／SkipTest 檢查亦為 `[]` |
| `$env:PYTHONPATH='src'; python -m moto_copilot.contracts tests/fixtures/contract_v02/mock_dataset.json` | **exit 0**；data contracts v0.3；derived_segments、route_catalog、pace_table、eta_output 全部 **OK** |
| AST：`src/moto_copilot/validator/*.py`、`sources/*.py` | **7＋2 個模組 PASS**。解析 relative imports；validator 只用 stdlib、plan、自身；fuel 只用 stdlib、plan 及 `contracts.validate.checkpoint_arrival`。來源閱讀亦無 file／network／log 動作 |
| `python -I -c <cold import probe>`，分別 bare validator、全部 exports／star import、sources、rule3 | **4 個 fresh subprocess PASS**，isolated flag=1、source 指向本 worktree；無 planner／anthropic／HTTP client、http、socket、ssl；bare／rule3 不載入 plan |
| 另一個 `python -I -c <全部 _LAZY identity／transitive import probe>` | **23／23 names** 與定義模組的物件相同；無 sources／routing／routes／pace／ingest／planner／LLM／HTTP transitive imports。`__all__` 的五個既有 names＋23 個延後 names 一致 |
| 字面 `python -I -c "import moto_copilot.validator"` | **exit 1：ModuleNotFoundError: No module named 'moto_copilot'**。未安裝 package 且 `-I` 忽略 src 設定；不能把此命令記成成功。上述 isolated probes 僅加入本 worktree 的絕對 `src`，保留 `-I`、核對 module 檔案位置，證明受審 source 的 E-9 匯入限制，不證明 installed distribution packaging |
| `git ls-files -- 'data/*' '*.gpx' '.env' '**/.env' '*.key'` | **空清單**；只查 tracked path metadata，未讀／列出私有資料內容。這是本 run 的指定 gate，不等於整個 git history 的外洩鑑識 |
| Issue bodies 重建 SHA-256 | 以 SPEC-VAL §6.0＋相應 §6.1／6.2／6.3＋commit `284e33b` 引用句重建，UTF-8、兩個 LF 分隔、無尾 LF；#30 **c581fa19…4718**、#31 **a450d562…d8c8**、#32 **e89d8c96…1efe**，三者完整 hash 均與 pack／run §4 相同；無 GitHub 呼叫 |
| Audit record hash／subject 核對 | `git show HEAD:<audit path>` 的 blob SHA-256 與 run／worklog 紀錄相符：#30 R1 **e16c4ee1…ded5**；#31 R1 **28ad159d…f8c**、R2 **12c94b60…ce04**；#32 R1 **df9cc18d…a74**、R2 **a32ef049…fc57**、Alternate **f866154b…11aa**。`git ls-files --eol` 證明 index LF／worktree CRLF；直接 hash checkout bytes 會不同，LF-normalized／git blob 才與原 record 相符。沒有改寫檔案 |
| E-7 wording scan | 對 11 個 code／test delta 與三份 worklog 逐檔掃描並閱讀命中語境。產品唯一 percentile 命中是 `rules.py:4` 的 **not a percentile**；worklog 命中是禁令／否定句，無受禁止的正面宣稱。既有 wording tests 全通過 |

### 4.1 本 reviewer 的整合 probes

**P1：48 個完整 responses＋48 個 V-11 反向例。** 本 reviewer 定義合成 round-trip：四個 C1 路段各 10 km，依序 start、10 km 加油站、20 km turnaround、30 km 同站的第二次經過、40 km end。兩次加油使用不同 checkpoint_id、同一 `station_ref = SIA-A`；tank 20 L、consumption 5 L/100 km、reserve 20%、start 50%。使用既有合成 catalog／ETA builder（`test_sources_fuel_val2.catalog`／`eta_for`，後者呼叫真實 `pace.compute_eta`）只供契約形狀，狀態與組合期望由 reviewer 定義。

六個 fuel scenarios＝正常、start 0%、CLOSED、缺 tank、缺 hours、ETA unknown；各交叉 dusk 有／無、road source 有／無、注入的 rule 3 PASS／UNKNOWN，共 6×2×2×2＝48。候選的 rule 1 取 **fuel plan 最後一個 end checkpoint 的 ETA**；rule 2 消費真正的 FuelComputation；rule 4 無來源時 UNKNOWN；rule 3 僅注入 RR-1 結果，沒有假裝已實作 W-VAL-R3。全部 RuleResult 通過 `validate_rule_result`，三種 plan_status 與獨立期望一致。

使用 `test_plan_con2.plan_result()` 僅作外層 Schema shell，替換 candidates、fuel、evaluation、推薦、round summary、真正規則結果及 rule-5 result／attempts；有可建議候選時，以真實 TX-EXPL／DF 自行組成模板；全不可行時組成 infeasible response。**48 份完整 PlanResult 均通過 `validate_plan_response == []`**。逐一只竄改 plan_status，**48 份均被 V-11 拒絕**。這證明分配到 VAL 的相容性，不證明 PLN 的正式 assembly／ACQUIRE／replan 流程。

**P2：ranking／V-12。** 自建 08:00 FEASIBLE、08:15 CONDITIONAL（缺 road source）、08:30 FEASIBLE，遍歷六種輸入順序，全部推薦 08:30 且完整 response 通過 CON-2；改推薦 08:00，六次皆有 V-12 violation。INFEASIBLE、representative_failure、fail_counts、best_status、evaluation_record 同時在 P1 的不可行 responses 使用，既有 ST-1～ST-6／D cases 則由兩輪 suite 覆蓋。

**P3：CL-VAL-1。** 兩候選出發時間只在小數秒第 21 位不同（`.100000000000000000001`／`…002`），`rank_key(a) < rank_key(b)`、recommend 與完整 CON-2 response 一致；相同時刻加尾零後 keys 相等。只比較 keys，沒有拆解其內部形狀。AST 搜尋 in-package caller，唯一 `rank_key(...)` 呼叫在 `status.py:154`，只把整個 key 作排序／重複檢查；沒有將 key 元素當出發時間。

**P4：63 個 malformed 公開入口探測。** RR-1 的 rule／code／class；rule 1 的 status／time／dusk／trip／evidence；rule 4 的來源型別／事件數／日期／evidence；真正 FuelComputation 複本的 NaN／非數值／缺 fuel／非法 kind、station_status、arrival、ID／五種 computation flags／lists；全部 status functions；rule 5 的候選、路線、mask、text、從 fuel plan 傳入的 inf；兩個名稱判斷式；rule5_result 的矛盾 Rule5Check；rule5_attempt 的 attempt／time；fuel producer 的 catalog、ETA、Profile、reserve、出發油量、hours、refuel ID、evidence。**全部明確拒絕**：21 TypeError、40 ValueError、2 RuleResultInvalid（ValueError subclass）。每例均檢查 `str(exc)`／`repr(exc.args)` 不含人工 `SIA_SENTINEL`，`__cause__`／`__context__` 均為 None，沒有 PASS。

**P5：跨模組缺漏與既有 follow-up。** 缺 Profile／hours／ETA、below reserve、CLOSED 五個真實 producer scenarios 的 rule 2 均非 PASS；將其 fuel plan 交 rule 5，虛構的 `999.9 公升` 均 FAIL，產生的 rule-5 RuleResult 仍通過 CON-2。0% 出發的 start fuel 是 0.0、rule 2 FAIL，沒有假設滿油。另用 `reserve_pct=5e-324`、`1e-323` 親自重現 R2-31-01，詳 §7；沒有把這兩個拒絕當作一般 producer 相容性 PASS。

**P6：600 組有限名稱測試。** 種子 `2026112101`；道路 0～4 個、兩個 fuel checkpoints 的站名、另外 0～5 個 masks；從數字、道路字首、模板詞、單位、標點、NFKC 字元、格式字元／其他 Nd、`1,5 公里` 等片段組成。模板由 reviewer 依 CL-PLN-4，以兩個公開 predicates 決定 S3／S3r 與站名／代號標籤，使用真實 TX-EXPL／DF，沒有使用 VAL-3 測試檔的 template helper。**600 個模板 PASS**；每組 `check(T+P).untraceable == check(T).untraceable + check(P).untraceable`；反序 masks 結果相同；虛構 `777 公里`、`國道 7 號` 均 FAIL。這是 INV-T／J 與保護數值／道路的有限行為 evidence，**不是全稱或 Unicode A4 的窮舉證明**。

**P7：11 個 CL／L8／L9 定向 probes＋碼位格式。** `road_names=[61]` 不使「台61線」「61 meters」「61 h」通過，但「主要道路：61。」PASS；縣道118線不支持縣道11；台9線支持臺9線寫法；`999 公里` 不可用。`road_names=[1,5 公里]` 的「距離：1,5 公里。」PASS、一般「約 1,5 公里。」FAIL；已知 route_id 接 `-CP0.20` PASS、接 `-CP020.20` FAIL。全部符合現行契約／L8／L9；rule5_result 通過 CON-2。`٩٩٩ 公里` 的 fragments 恰為 `("U+0669 U+0669 U+0669", "\ufffc 公里")`，CL-VAL-14 已反映。

輔助探測的失敗亦如實記錄：初次 P1 用了不存在的 `texts.TX_EXPL` mapping 而 AttributeError，改以現有 `TX_EXPL_S*` 常數重跑後才取得上述成功結果；初次 wording／hash inventory 的輸出遇 cp950 UnicodeEncodeError，改 `sys.stdout.reconfigure(encoding='utf-8')` 重跑。初始 Get-Content 預設解碼產生亂碼後以 `-Encoding UTF8` 重讀。這些是 reviewer harness 問題，未改受審檔案，未計為產品 PASS／FAIL。

## 5. SVAL-AC1～SVAL-AC5 與澄清的逐項判定

| AC | 判定與依據 |
| --- | --- |
| SVAL-AC1 | **PASS。** Run §8.1 三個 P1～P9 block 與原始 audits／worklogs 相符，詳下表；依賴 CON-2、VAL-1 已結案。P9 的跨 Ticket evidence 由本次 P1～P7 補上；不是要求 Ticket 結案時先完成 Spec 的 P10。沒有未處置的 Ticket blocking finding或影響結案的未決 design question |
| SVAL-AC2 | **PASS。** `rules.py:129/149/174/177/179`、`rule2.py:273/280/283/287/292/296`、`rule5.py:711/713` 均呼叫 RR-1；`results.py:66` 只查共用 TB-2、`:104` 回傳前 validate。P1～P3 使 VAL-1／2／3 實際結果同時進同一 response，與 V-11／V-12 相符。FuelPlan UNKNOWN 後 null 亦通過 V-8；沒有建立第二份原因碼／guidance table |
| SVAL-AC3 | **PASS（已明定 operating boundary）。** 合法缺漏傳為 UNKNOWN、已知 FAIL 優先；malformed 是明確錯誤。`fuel.py:452` 從出發百分比計算，UNKNOWN 站後不恢復已知油量；`rule2.py:167` 檢查 computation 結構與 null 傳播；`rules.py:169` 起無來源不是 PASS。P1／P4／P5 直接核對跨模組路徑。Rule 5 是 DA 已明定的 pattern／value-source 邊界，L1～L9 不是本次自行豁免的新漏洞保證。FU-7 的未取位清單由 producer 提供，不由 consumer 從顯示數值重算；完整路線／ETA 契約與重算責任仍屬 PLN |
| SVAL-AC4 | **PASS（受審 source）。** §4 的 whole-package AST、四個 isolated imports、23-export identity／transitive check、protected diff、無既有測試變動、完整 suite 與 contracts CLI。rule3 與其既有 tests 未改。裸 `-I` 的 package-discovery 失敗與 source 限制的成功分開記載，不以延後載入隱藏 imports |
| SVAL-AC5 | **PASS。** E-7 掃描及語境閱讀：ETA_safe 無 percentile 正面宣稱；70% 僅專題設定／文字抽取 case；沒有官方警特報、已驗證折返、優於 Google Maps、檔案只留本機等不實說法；合成 tests／mutation／模板列舉未冒充 E1 Lite／E2 或真實產品表現 |

### 5.1 Ticket completion 與 final coverage

| Ticket | P1～P8／audit chain 核對；P9 由本次提供 |
| --- | --- |
| #30 VAL-1 | Run 事件 18～21；`issue-30-c1-r1.md` PASS，subject `5633e86`、實作 `0d8ea9e`；QDA-30-01 在 `decision-20261121-issue30-qda.md` 已裁決，無 code delta；worklog §11／`ab0a747` 反映 closure、concerns、NV 與後續 requirements。最終對應模組／測試與此 subject 相同；共同 init 的累積變更另由本次審查 |
| #31 VAL-2 | Run 事件 23～28；R1 subject `5783d22` BLOCKING（R1-31-01）→ `2eafb02` correction → R2 subject `f7c46e0` PASS；worklog §12／`a9a8b71` 記錄 resolved、R2-31-01 disposition 與 claims 更正。fuel／rule2／VAL-2 tests 自最終 subject 無 delta。P4／P5 亦重新確認缺 fuel 的反例現在被拒絕，沒有重開舊 finding |
| #32 VAL-3 | Run 事件 29～43；R1 PASS 不被誤當 post-DA 修改的 coverage；CL-VAL-2～9 修改後 R2 BLOCKING → E-DA/D2（§9 不作裁決、§10 寫定新契約）→ `aa42756` correction → **唯一一次 Alternate**，subject `998bf9a`，`VERDICT: CLOSURE`。R2-32-01 resolved；QDA-ALT-32-01／C-18 經 §11 處置，不要求 code delta；N-ALT-32-01 在 worklog §16.2 更正 64→63。worklog `88f9fdc`、Run `44183a0` 完成 P8／completion。`998bf9a..HEAD` 只改 records，原 blocking verdict 保留未被覆寫 |

P2 引用鏈與 Issue body hash 皆相符；P3 self-verification／AC mapping／H-4／範圍／完整 pytest 證據存在。本 reviewer 用自己的測試判定 sufficiency，沒有以 Executor mutation 總數代替。P6 的所有已 route 問題各有 DA record；後續 tracked items 不是未決的 Ticket 契約。

### 5.2 R-32-SIA-1／R-32-SIA-2 的覆蓋

| 現行條款 | 本次核對 |
| --- | --- |
| CL-VAL-1 | 精確時刻比較，rank_key comparison-only；P2／P3、唯一 caller 的 AST 與 source 相符 |
| CL-VAL-2／3／4 | 遮蔽後接單位 FAIL；NFKC 後記片段；道路有邊界、P3～P5 可省線；`rule5.py:405`、`:667`、`:674` 及 P7／現有 cases |
| CL-VAL-5／6／9 | 非法字元／其他 Nd 先 FAIL；正負號／千分位／小數及起始條件；剩餘數字只留規則1～5／0.20例外；caller masks 資格檢查。source、63 probes、完整 suite、P6／P7 相符 |
| CL-VAL-7／8 的取代 | 識別碼清單／樣式核對保留（`:490`／`:501`）；**CL-VAL-8 全域遮蔽已撤銷**，不是只要名稱非空就遮；由 CL-VAL-11／12 決定，P7 的台61線／suffix 反例符合 |
| CL-VAL-10 | `UNIT_TABLE`（`:144`）只有一份；R5-3、MASK_BEFORE_UNIT、名稱資格都由 `_unit_writing` 產生。中文數字六單位是 DA 明許的自有範圍，不誤報成第二份 table |
| CL-VAL-11／12／13 | U1～U4、caller mask 的不以 ASCII digit 開頭／結尾；protected spans、分隔邊界、W 上聯集 masking；次序符合新契約（`:435`、`:464`、`:519`、`:558`、`:574`、`:633`）。P6 對名稱順序、模板與拼接再核對 |
| CL-VAL-14／15 | 其他 Nd 以空白相接碼位；公開 predicates 的型別錯誤固定訊息；23-name lazy table 含兩個 predicates。P4／P7／isolated identity 相符 |
| CL-PLN-4／INV-T | 本 reviewer 依正式選擇規則自行組模板，600 組及 P1 均 PASS；suite 包含 DA 表 B 的 8,640 組與表 C 的產生測試。**全稱 INV-T 是 DA 的論證＋有限 evidence，沒有窮舉驗證**。正式 PLN-6 的 assembly／EXPLAIN inputs 仍待其 Ticket／SIA |
| L8／L9／TI-VAL-U4 | 均在 §7～§9 記錄，P7 重現；**QDA-ALT-32-01 是契約內行為，不是 VAL-3 contract violation**；不在本次要求改 rule5。L8／L9 的模組說明依 R-32-DOC-3 待下一次 rule5 修改時補，不因目前未補而重開 #32 |

## 6. SPEC-VAL allocation 與 OC-1 traceability

| Allocation | 上位 AB、分工與本次 coverage |
| --- | --- |
| AB-6 | OC-1 FR5 的逐段油量／出發油量，由 VAL-2 FU-1～8／R2-1 負責。CON 負責 FuelPlan 的結構與 null 檢查；PLN 負責加油停留安排／重新計算／接線；RTE 的 checkpoint 投影與 G-SRC 的資料取得仍各自承接。這些是不同層的責任，無矛盾重疊 |
| AB-7 | VAL-1 規則1／4、status／ranking／representative／evaluation record；VAL-2 rule2；VAL-3 rule5 與 imports。CON 負責表／Schema／一致性；PLN 負責候選迴圈、重新規劃、不可行報告組成、最終顯示關卡。既有 B1 rule3 range 不被重做；**W-VAL-R3 的預報→RuleResult／WeatherSegment 未納入** |
| AB-10 | 分配的是 NFR1 的 rule5 檢查與 NFR4 的 Profile／hours／ETA 缺漏傳遞；P1、P4、P5、P7 與 schema 證據相符。資料來源真實性、NFR2 的外送 pipeline、NFR5 的產品呈現不是此計算工具獨自承諾的全 AB coverage |
| AB-13 | 本 Spec 的 pytest、指定 tracked-path gate 與本 SIA evidence 已執行。SIA binding 正式採用仍依 NV-SVAL-01；DA phase acceptance 是下一個 authority 的工作；其他 Specs 的 SIA／phase acceptance／最終 release gate 仍未完成 |

first-run derivation §4 原本留下的 G-CON／G-VAL／G-PLN gaps，現由三份 derivation 在同一 OC-1 boundary 內分階段承接；SPEC-CON 的 SIA 尚待完成，不能由本次驗證其接口相容就宣告整份 SPEC-CON accepted。

**已知未覆蓋，維持原歸屬：** SPEC-VAL §8.2 的規則3判定、暮光終／加油站／路況取得、候選迴圈／重新規劃／結果組裝、真實資料表現；SPEC-PLN §5 的 W-PLN-LIVE／KB／ACQ／RREQ、W-CON-WX；G-APP／SRC／KB／ING／E2／DOC 等。這些是已有分配或待 derivation 的事實，不是本 SIA 新增 requirement。SPEC-VAL 不是 OC-1 最後未結 Spec，故不把全 boundary 的未結項目製造成當前 blocking gap，也不聲稱全 AB coverage。

## 7. Findings、disposition 與 limits

**新的 integration findings：0 blocking，0 non-blocking。沒有新的未決 DA routing signal。** 下項保留原 ID／分類，是要求在 SIA 提出的既有 follow-up，不是重開 Ticket finding 或新 cycle。

### R2-31-01 — 已有 Low／non-blocking，仍成立

- **Evidence：** `issue-31-c1-r2.md` §3；worklog #31 §12.2；Run §8.1 line 208。本 reviewer P5 以真實 producer 輸出重現：tank=20、consumption=5、start=100、reserve_pct=`5e-324` 或 `1e-323`，`reserve_l` 匯出成 `0.0`，rule2 拋出固定 `ValueError: computation plan reserve_l must be a finite number greater than 0`。
- **原因／位置：** `sources/fuel.py:451` 的 exact reserve 經 `:510`／`:388` 轉 float underflow；`validator/rule2.py:206` 要求輸出 reserve >0。producer 未經手改且其 FuelPlan 可通過 CON-2，consumer 仍拒絕。
- **Severity／風險：** 保留 **Low／non-blocking**。這是極小正數的相容性拒絕，不是缺漏／未知被判 PASS；沒有新的 integration-level evidence 足以升為 blocking。不能宣稱所有合法 producer 輸出均被 consumer 接受。
- **Required fix：** 後續獲授權時區分合法 exact 正數 underflow 與 malformed zero／negative reserve；保持 fail-closed、固定訊息與未取位清單判定，新增 untouched-producer regression。若要增訂輸入下限，須由 DA 明定；reviewer 不自行收窄 FU-8、不修改 code／契約。
- **Disposition／owner／authority：** **Tracked follow-up，不延長當前 cycle；owner = Orchestrator**（保存並路由）。**DA phase acceptance 必須明列本項**；修正由獲授權的 Executor 執行，數值 domain 的設計變更 required authority = **DA**，超出 OC-1 則 acceptor。本 record 不建立 Ticket、不授權額外 scope。

### 規則 5 的已明定限制（R-32-SIA-1／2）

| Limit | 如實保留的涵蓋界線 |
| --- | --- |
| L1 | 遮蔽只證明工具提供的逐字、有分隔名稱／識別碼出現；不證明語句把它當作該名稱使用。只有數字的道路名稱可作清單項 PASS |
| L2 | P1～P6 之外的道路寫法不保證被辨識，例如「縣道：61。」 |
| L3 | 可追溯道路後只攔表內單位；其他量詞／單位可能不被辨識 |
| L4 | 不加單位的中文數字、文字寫出的數不檢查 |
| L5 | 不可用／不合格名稱不遮蔽；模板按 CL-PLN-4 不顯示或改代號標籤 |
| L6 | digit-ended 名稱的分隔要求可能使 Planner 文字更常 rejected；提示效果未用真實 API 驗證 |
| L7 | INV-T 是論證與有限執行；Unicode 正規化 A4 與所有輸入的全稱性不是窮舉結果；真實道路名稱 NOT VERIFIED |
| L8 | U4 就是 R5-3 patterns 無 match，故 `1,5 公里`、`1.2.3 公里`、`123:45` 可作可用名稱；有分隔地引用工具所給名稱可能 PASS。DA §11 明定在契約內，不收緊 |
| L9 | 不驗證看似識別碼的整個字串是否為真實結構 ID；route_id 之後的其他部分若數字有來源或是例外仍可能 PASS。不是 CP020.20 被切開的舊反例 |

**TI-VAL-U4：owner／required authority = Design Authority。** U4′ 要求 NFKC／strip 後，名稱不含「ASCII digit＋可選空白＋CL-VAL-10 單位」。Trigger 任一成立才 derive 修訂 Ticket：(a) R-32-RTE-2 在真實引擎名稱發現可用但不滿足 U4′ 的名稱，須在用該名稱產生顯示文字前處理；(b) 之後 Ticket 修改 rule5 步驟3；(c) acceptor 要求。現在不執行。來源端的 R-32-KB-3／SRC-3 與 DOC-3 持續追蹤，不把合成 L8 probe 誤當真實引擎 trigger (a)。

## 8. H-2／H-3／H-4 整合核對

| 類別 | 本次核對與界線 |
| --- | --- |
| H-2 | 指定 `git ls-files` gate 空；新 fixtures 的 route IDs／station refs／時間明載合成，既有 builder 的座標是近原點的人工值，沒有引入私人行程。DD-CON-2／DD-VAL-3 的錯誤無 echo／chain；P4 以 synthetic sentinel 查驗。沒有外送工具／HTTP imports 或網路呼叫。**本次未驗證正式 Planner 的 privacy 裁切／錨點代換／LLM payload pipeline**，其責任依 PLN／G-APP；不能因 VAL 沒有外送就說整個產品 NFR2 已完成。沒有私有資料需求時不取用資料 |
| H-3 | 兩輪 pytest 與各 probe 的真實結果如 §4；沒有把 mutation 主張、設計原型、模板替身當產品表現；INV-T／全稱 invariants 非窮舉。E-7 合乎用語。FM-6／分析計畫未變，沒有讀取 holdout 或執行 E1 Lite／E2；保留行程／正式實驗仍 NOT RUN |
| H-4 | rule1／2／4 的缺漏走 UNKNOWN／FAIL／明確錯誤；0% 不預設滿油；FAIL 優先；status 消費者驗證 rule_results，改狀態的反向例被拒絕；LLM／Planner 不進 validator。rule5 失敗不能作 explanation.rule5，既有 CON-2／VAL-3 反向測試通過。**正式顯示鏈「rule5 不通過不顯示狀態」及路線訊號矛盾時不採用的產品接線仍屬 PLN／RTE／G-APP**，本次未宣告整個 end-to-end H-4 已完成。R2-31-01 保留拒絕而非 fail-open；L1～L9 如實揭露 |

Ticket 的 H-4 分類未被降級；本次額外核對使用共用 plan 時的 H-2／H-3，不自行變更既有 DA 類別標示。未發現需要按「已實際外洩」停止／升級的證據；這不是歷史私有資料的全面鑑識結論。

## 9. Tracked items、NOT VERIFIED／NOT RUN 的 owner 與 authority

### 9.1 三張 Ticket 的後續項目

下表補列 **owner 與 required authority**，以來源 record 的全文為準。Orchestrator 的傳遞責任不等於設計裁決；已知範圍內的實作由對應 Executor 承接，接口／設計後續由 DA 處理。

| Item | 現況／disposition | Owner；required authority |
| --- | --- | --- |
| #30 C-5 | VAL-2／3 延後載入的整合義務已在最終 init／23 exports 核對；本項已反映 | Orchestrator；現行 DD-VAL-2，變更須 DA |
| #30 C-6／C-7；R-30-PLN3-1／4-1／6-1 | end ETA、完整 candidates、只比較 rank_key／只用 recommendation functions 的接線，尚待正式 PLN | Orchestrator 傳遞，PLN-3／4／6 Executor；接口變更 DA |
| #30 C-4；#31 C-4 | DF-1 分鐘顯示與負油量／3.96 顯示4.0 的已知結果，保持判定與顯示分離 | DA（文字契約）；G-APP／G-DOC 知悉，改善須 DA |
| #31 C-1／C-2／C-10／C-12 | sources exports 分工、labels mapping、完整 catalog／ETA 上游 validation、重新規劃須重算而非手改 | Orchestrator／PLN Executor；接口設計 DA。C-1 的現行分工已核對，其餘正式接線待 PLN |
| #31 C-11／TI-RTE-SRC-1 | FU-6 正規化 hours／跨日／24h 的 producer 介面仍待 G-SRC；真實資料未驗證 | DA（G-SRC derivation）／Orchestrator；真實資料與執行 required authority = acceptor |
| R2-31-01 | §7 保留，DA phase acceptance 明列 | Orchestrator；修正依授權，domain 改變 DA |
| #32 C-7／C-10；R-32-PLN5-1／2 | 只檢查使用欄位、模板替身界線；EXPLAIN 的格式／分隔／名稱輸入尚待正式 PLN | Orchestrator 傳遞，PLN-5／6 Executor；接口 DA，真實 API acceptor |
| R-32-PLN6-1～5 | masks 來源、S3／S3r、S4 label fallback、log 不顯示不外送、rule5 output_validation_error／rejected／final_output gate；本次只驗證 VAL 接口相容 | Orchestrator／PLN-6 Executor；契約與接口 DA，後續 PLN SIA |
| R-32-KB-1～3 | KB-1 已由 KB-2 取代；U1～U4 加 U4′ 的來源建立要求未實作 | DA（G-KB derivation），Orchestrator 傳遞；資料內容選擇依既有 acceptor boundary |
| R-32-SRC-1～3 | SRC-1 由 SRC-2 修訂；不滿足 U4′ 的站名不能原樣保留，正規化政策待 G-SRC | DA（G-SRC derivation）；真實資料／執行 acceptor |
| R-32-RTE-1／2 | 真實名稱分類比例及「可用但不滿足 U4′」數量 NOT VERIFIED，不新增來源格式 gate | DA；第一次真實取得資料／服務 required authority = acceptor |
| R-32-DOC-1～3；L1～L9 | 文件須如實說明 pattern limits；DOC-3 另要求下一次修改 rule5 時補 L8／L9 模組說明 | Orchestrator／G-DOC Executor；文字契約 DA |
| R-32-SIA-1／2；#32 C-20 | 本次 VAL 的 CL／取代關係／limits／TI 核對已執行；INV-T 不冒稱窮舉。正式 CL-PLN-4 接線留 PLN SIA | 本次 primary_reviewer；PLN SIA／DA；G-DOC 保留限制 |
| TI-VAL-U4 | 只追蹤，trigger／內容見 §7，現在不執行 | DA |
| QDA-ALT-32-01；C-18／C-19；N-ALT-32-01 | DA §11 處置完成；前者是 L8／L9，C-18 以含17的清單為準，C-19 契約內；N-ALT 的案例數已在 worklog §16.2 更正 | DA／Executor／Orchestrator 的既有處置已完成；無待修 implementation requirement |

#30 C-1～3 已依 QDA-30 處置；#31 其他 C-3／5～9／13～14、#32 其他已結 concerns（含 C-15 的 ValueError、C-16 聯集、C-17 撤回無效 mutation evidence）依最終 worklog／audits 為契約內或已修正，沒有新增 pending work。若日後要求不同接口／語義，required authority = DA，不把「Reviewer 知悉」當成新工作授權。

### 9.2 NOT VERIFIED／NOT RUN 的逐組承接

| ID／承接來源 | 原因、現況與所需 authority |
| --- | --- |
| **NV-SVAL-01（本次）** | 本次 SIA dispatch／全程 binding、存取紀錄、原樣 record hash **NOT VERIFIED in this snapshot**。Owner／required authority = **dispatcher／Orchestrator**；在 Run 4 §6 補入本次 event 並完成 O-6 核對後，才可把本 record 作正式 closure evidence。不得由 reviewer 越界讀 rollout，不以 qualification 代證 |
| NV-30-01／02、NV-31-01、NV-R2-31-01、NV-32-01、NV-R2-32-01、NV-ALT-32-01 的既有 binding follow-ups | **repository evidence 已補齊**：Run 事件19、24／26、30／35／39／40／42 分別承接對應 assignment；hash 與 subjects 亦核對。Owner／required authority = dispatcher／Orchestrator。這只關閉既有派工的紀錄缺口，不關閉 NV-SVAL-01 |
| NV-30-03；NV-31-02／NV-R2-31-02；NV-32-02／NV-R2-32-02；NV-ALT-32-03 的真實資料部分 | 真實 GPX／holdout／Profile 分布／暮光終／天氣／路況／站名／station hours／引擎 road names 的表現 **NOT VERIFIED／NOT RUN**。本次沒有資料／服務授權，也不需要取得。Owner／required authority = **acceptor**（逐路徑資料、憑證、執行／費用）；來源／接口後續 owner = **DA／G-SRC／G-KB／RTE** |
| NV-31-04／NV-R2-31-03、NV-32-02 的真實 API／實驗部分 | 真實 Planner text／Sonnet API 行為、prompt 效果、Demo、正式 E1 Lite／E2 **NOT RUN**；既有 C3／PD-5 record 不是本次執行。Owner／required authority = **acceptor**（RB-3／4／7 與正式實驗指示）。不以本次合成模板或 mock 宣告覆蓋 |
| NV-32-03／NV-R2-32-03／NV-ALT-32-03 的正式整合部分 | PLN-5／6 的實際 assembly、mask source、EXPLAIN inputs、rejected／attached 顯示鏈、G-SRC／G-KB／G-APP **NOT VERIFIED**；owner = Orchestrator 傳遞／對應 Executor，**required authority = DA**（接口／derivation），正式 PLN／APP SIA。W-VAL-R3／W-CON-WX 仍 BLOCKED，先由 acceptor 解外部前提、再 DA derive |
| NR-30-01；NV-31-03／NV-R2-31-03 的 mutation 部分；NV-32-04／NV-R2-32-04／NV-ALT-32-02 | Executor 在 worktree 外的 mutation scripts／完整 logs／kill totals **NOT VERIFIED／NOT RUN by this reviewer**。Owner = Executor（原始 self-verification）／Orchestrator（保管）；另需補驗的 scope／接口由 **DA** 判斷。本次不依賴其統計作 gate，不取外部檔案 |
| NV-ALT-32-04 | INV-T／J／V／R 全稱及所有 Unicode A4 情形 **NOT VERIFIED by exhaustive execution**；本次有限 probes 增加 evidence，不能消除此限制。Owner = SIA／G-DOC，**required authority = DA** 對論證／assurance 的處置；R-32-SIA-1 不要求窮舉 |
| NV-ALT-32-05；本次 Issues #30～32 live state | GitHub 即時內容／open-close state **NOT VERIFIED**，無網路且明令不得呼叫。只使用 pack 全文、hash、repo completion records。Owner／required authority = **Orchestrator**；本次不把 GitHub 即時狀態當已查證 |
| SPEC-CON SIA、SPEC-VAL DA phase acceptance、其餘 OC-1 integration／release | **NOT RUN by this reviewer**；本次不是最後未結 Spec，無整個 OC-1 closure 宣告。Owner = Orchestrator 派工，**required authority = DA**（phase acceptance）；release／publish 保留 **acceptor** |

本 reviewer 沒有修改、stage 或 commit 任何受審檔案，也沒有新增本 record 以外的交付檔。後續採用、DA phase acceptance 與 run 推進由相應 authority 依原始 record 處理。

Verdict: PASS
